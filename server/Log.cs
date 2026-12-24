using System.Text;

namespace RNRServer;

/// <summary>
/// Console + file logging. Everything the game sends lands in
/// logs/requests-yyyy-MM-dd.log; unmatched endpoints are also collected in
/// logs/unmatched.log with the exact response filename to create.
/// </summary>
public static class Log
{
    private static readonly object Gate = new object();
    private static string _dir;

    public static void Init(string logDir)
    {
        _dir = logDir;
        Directory.CreateDirectory(_dir);
    }

    private static string RequestLogPath =>
        Path.Combine(_dir, "requests-" + DateTime.Now.ToString("yyyy-MM-dd") + ".log");

    private static string UnmatchedLogPath =>
        Path.Combine(_dir, "unmatched.log");

    public static void Line(string text)
    {
        string stamped = DateTime.Now.ToString("HH:mm:ss.fff") + "  " + text;

        lock (Gate)
        {
            Console.WriteLine(stamped);
            if (_dir != null)
            {
                try
                {
                    File.AppendAllText(RequestLogPath, stamped + Environment.NewLine, new UTF8Encoding(false));
                }
                catch
                {
                    // never let logging take the server down
                }
            }
        }
    }

    /// <summary>Writes a block to the request log, but only a clipped form to the console.</summary>
    public static void Block(string consoleText, string fileText)
    {
        lock (Gate)
        {
            Console.WriteLine(DateTime.Now.ToString("HH:mm:ss.fff") + "  " + consoleText);
            if (_dir != null)
            {
                try
                {
                    File.AppendAllText(
                        RequestLogPath,
                        DateTime.Now.ToString("HH:mm:ss.fff") + "  " + fileText + Environment.NewLine,
                        new UTF8Encoding(false));
                }
                catch
                {
                }
            }
        }
    }

    public static void Unmatched(string text)
    {
        lock (Gate)
        {
            if (_dir == null)
                return;

            try
            {
                File.AppendAllText(UnmatchedLogPath, text + Environment.NewLine, new UTF8Encoding(false));
            }
            catch
            {
            }
        }
    }

    public static string Clip(string text, int max)
    {
        if (string.IsNullOrEmpty(text))
            return string.Empty;

        text = text.Replace("\r", string.Empty);

        if (text.Length <= max)
            return text;

        return text.Substring(0, max) + "  ...[" + (text.Length - max) + " more chars, see log file]";
    }
}
