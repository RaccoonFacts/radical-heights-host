using System.Text;

namespace RNRServer;

/// <summary>
/// File-backed responses. Drop a file in responses/ and it is served on the next
/// request — no rebuild, no restart. Lookup order for
/// POST https://login.prod.radicalheights.com/api/v1/login :
///
///   responses/login.prod.radicalheights.com/post_api_v1_login.json
///   responses/login.prod.radicalheights.com/api_v1_login.json
///   responses/login/post_api_v1_login.json
///   responses/login/api_v1_login.json
///   responses/post_api_v1_login.json
///   responses/api_v1_login.json
///   responses/_default.json
///
/// (.xml and .txt work the same way.) Anything still unmatched is answered with
/// 200 {} and the exact filename to create is written to logs/unmatched.log.
/// </summary>
public static class Responses
{
    private static readonly string[] Extensions = { ".json", ".xml", ".txt" };
    private static readonly HashSet<string> Reported = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    private static readonly object Gate = new object();

    private static string _dir;

    public static void Init(string dir)
    {
        _dir = dir;
        Directory.CreateDirectory(_dir);
    }

    /// <summary>Turns a request path into a flat, filesystem-safe name.</summary>
    public static string Slug(string path)
    {
        if (string.IsNullOrWhiteSpace(path))
            return "_root";

        string trimmed = path.Trim('/');
        if (trimmed.Length == 0)
            return "_root";

        var sb = new StringBuilder(trimmed.Length);
        foreach (char c in trimmed.ToLowerInvariant())
        {
            if (char.IsLetterOrDigit(c) || c == '-' || c == '.')
                sb.Append(c);
            else
                sb.Append('_');
        }

        // collapse runs of underscores
        string slug = sb.ToString();
        while (slug.Contains("__"))
            slug = slug.Replace("__", "_");

        slug = slug.Trim('_');
        return slug.Length == 0 ? "_root" : slug;
    }

    public static List<string> Candidates(string host, string method, string path)
    {
        string slug = Slug(path);
        string verb = (method ?? "GET").ToLowerInvariant();

        host = (host ?? string.Empty).ToLowerInvariant();
        string service = host.Length > 0 ? host.Split('.')[0] : string.Empty;

        var folders = new List<string>();
        if (host.Length > 0) folders.Add(host);
        if (service.Length > 0 && service != host) folders.Add(service);
        folders.Add(string.Empty);

        var result = new List<string>();
        foreach (string folder in folders)
        {
            foreach (string ext in Extensions)
            {
                result.Add(Join(folder, verb + "_" + slug + ext));
                result.Add(Join(folder, slug + ext));
            }
        }

        return result.Distinct(StringComparer.OrdinalIgnoreCase).ToList();
    }

    /// <summary>
    /// responses/_default.json, if present: the catch-all body for anything with
    /// no specific stub. Checked only after the unmatched endpoint is recorded,
    /// so discovery keeps working.
    /// </summary>
    public static string DefaultFile()
    {
        string relative = "_default.json";
        return File.Exists(FullPath(relative)) ? relative : null;
    }

    private static string Join(string folder, string file)
    {
        return folder.Length == 0 ? file : folder + "/" + file;
    }

    /// <summary>Returns the relative name of the first candidate that exists, or null.</summary>
    public static string Find(string host, string method, string path)
    {
        foreach (string candidate in Candidates(host, method, path))
        {
            string full = Path.Combine(_dir, candidate.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(full))
                return candidate;
        }
        return null;
    }

    /// <summary>
    /// Pattern fallback, tried only after every exact name has missed, so an
    /// exact stub always wins.
    ///
    /// Windows filenames cannot contain '*', so the wildcard token is braces:
    ///
    ///   get_stats_v1_get_player_stats_{steamid}.json   {name} = one slug segment
    ///   get_commerce_v1_open_crate_{*}.json            {*}    = anything at all
    ///
    /// The name inside the braces is yours to pick and is only documentation.
    /// When several patterns match, the most specific wins: fewest wildcards
    /// first, then the longest name.
    /// </summary>
    public static string FindPattern(string host, string method, string path)
    {
        string slug = Slug(path);
        string verb = (method ?? "GET").ToLowerInvariant();

        host = (host ?? string.Empty).ToLowerInvariant();
        string service = host.Length > 0 ? host.Split('.')[0] : string.Empty;

        var folders = new List<string>();
        if (host.Length > 0) folders.Add(host);
        if (service.Length > 0 && service != host) folders.Add(service);
        folders.Add(string.Empty);

        foreach (string folder in folders)
        {
            string dirPath = folder.Length == 0
                ? _dir
                : Path.Combine(_dir, folder.Replace('/', Path.DirectorySeparatorChar));

            if (!Directory.Exists(dirPath))
                continue;

            var hits = new List<string>();

            foreach (string full in Directory.GetFiles(dirPath))
            {
                string name = Path.GetFileName(full);

                if (name.IndexOf('{') < 0)
                    continue;

                string ext = Path.GetExtension(name);
                if (!Extensions.Contains(ext, StringComparer.OrdinalIgnoreCase))
                    continue;

                string stem = Path.GetFileNameWithoutExtension(name);

                if (PatternMatches(stem, verb + "_" + slug) || PatternMatches(stem, slug))
                    hits.Add(Join(folder, name));
            }

            if (hits.Count > 0)
            {
                hits.Sort(CompareSpecificity);
                return hits[0];
            }
        }

        return null;
    }

    /// <summary>
    /// Rewrites id-looking runs in a suggested filename as {id}, so the unmatched
    /// report can show a ready-made pattern alongside the exact name.
    /// </summary>
    private static string WildcardHint(string relative)
    {
        return System.Text.RegularExpressions.Regex.Replace(
            relative,
            @"(?<![0-9a-z])(?:[0-9]{6,}|[0-9a-f]{12,})(?![0-9a-z])",
            "{id}",
            System.Text.RegularExpressions.RegexOptions.IgnoreCase);
    }

    private static int CompareSpecificity(string a, string b)
    {
        int wildA = CountWildcards(a);
        int wildB = CountWildcards(b);

        if (wildA != wildB)
            return wildA - wildB;          // fewer wildcards is more specific

        return b.Length - a.Length;        // then more literal text
    }

    private static int CountWildcards(string name)
    {
        int n = 0;
        foreach (char c in name)
        {
            if (c == '{')
                n++;
        }
        return n;
    }

    /// <summary>Anchored, case-insensitive match of a {}-pattern against a slug.</summary>
    private static bool PatternMatches(string pattern, string text)
    {
        var rx = new StringBuilder("^");

        int i = 0;
        while (i < pattern.Length)
        {
            char c = pattern[i];

            if (c == '{')
            {
                int close = pattern.IndexOf('}', i + 1);
                if (close < 0)
                {
                    // unterminated brace: treat it literally
                    rx.Append(System.Text.RegularExpressions.Regex.Escape("{"));
                    i++;
                    continue;
                }

                string inner = pattern.Substring(i + 1, close - i - 1);
                rx.Append(inner.Trim() == "*" ? ".*" : "[^_]+");
                i = close + 1;
                continue;
            }

            rx.Append(System.Text.RegularExpressions.Regex.Escape(c.ToString()));
            i++;
        }

        rx.Append('$');

        return System.Text.RegularExpressions.Regex.IsMatch(
            text, rx.ToString(), System.Text.RegularExpressions.RegexOptions.IgnoreCase);
    }

    public static string FullPath(string relative)
    {
        return Path.Combine(_dir, relative.Replace('/', Path.DirectorySeparatorChar));
    }

    public static string ContentTypeFor(string relative)
    {
        string ext = Path.GetExtension(relative).ToLowerInvariant();
        switch (ext)
        {
            case ".json": return "application/json; charset=utf-8";
            case ".xml":  return "application/xml; charset=utf-8";
            default:      return "text/plain; charset=utf-8";
        }
    }

    /// <summary>
    /// Records an unmatched endpoint once, with the filename to create to answer it.
    /// </summary>
    public static void ReportUnmatched(string host, string method, string path, string body)
    {
        string key = method + " " + host + path;

        lock (Gate)
        {
            if (!Reported.Add(key))
                return;
        }

        var candidates = Candidates(host, method, path);
        string suggestion = candidates.Count > 0 ? candidates[0] : "(none)";

        var sb = new StringBuilder();
        sb.AppendLine("=====================================================================");
        sb.AppendLine("UNMATCHED  " + method + " https://" + host + path);
        sb.AppendLine("first seen " + DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss"));
        sb.AppendLine();
        sb.AppendLine("Create this file to answer it:");
        sb.AppendLine("  responses/" + suggestion);
        sb.AppendLine();
        sb.AppendLine("Any of these names also work (first match wins):");
        foreach (string c in candidates)
            sb.AppendLine("  responses/" + c);

        sb.AppendLine();
        sb.AppendLine("If part of this path varies between runs (an id, a token), replace");
        sb.AppendLine("that part with a {name} wildcard so one file covers every value:");
        sb.AppendLine("  responses/" + WildcardHint(suggestion));

        if (!string.IsNullOrWhiteSpace(body))
        {
            sb.AppendLine();
            sb.AppendLine("Request body was:");
            sb.AppendLine(body);
        }

        sb.AppendLine();
        Log.Unmatched(sb.ToString());
        Log.Line("     !! no stub for " + method + " " + host + path +
                 "   -> create responses/" + suggestion);
    }
}
