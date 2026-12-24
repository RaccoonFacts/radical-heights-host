using System.Net;
using System.Net.Sockets;
using System.Security.Authentication;
using System.Security.Cryptography.X509Certificates;
using System.Text;
using Microsoft.AspNetCore.Server.Kestrel.Core;
using Microsoft.Extensions.Logging;

namespace RNRServer;

public static class Program
{
    private static int _requestCount;

    public static int Main(string[] args)
    {
        string rootDir      = FindRootDir();
        string responsesDir = Path.Combine(rootDir, "responses");
        string logDir       = Path.Combine(rootDir, "logs");
        string certDir      = Path.Combine(rootDir, "certs");

        Log.Init(logDir);
        Responses.Init(responsesDir);

        bool certsOnly = HasFlag(args, "--certs-only");
        bool anyIp     = HasFlag(args, "--any");
        int httpPort   = IntArg(args, "--http", 80);
        int httpsPort  = IntArg(args, "--https", 443);

        string caPemPath;
        X509Certificate2 leaf;
        try
        {
            leaf = CertAuthority.EnsureCertificates(certDir, KnownHosts.CertNames(), out caPemPath);
        }
        catch (Exception ex)
        {
            Console.WriteLine("Certificate generation failed: " + ex.Message);
            return 2;
        }

        Console.WriteLine();
        Console.WriteLine("RNR offline backend");
        Console.WriteLine("  root      : " + rootDir);
        Console.WriteLine("  responses : " + responsesDir);
        Console.WriteLine("  logs      : " + logDir);
        Console.WriteLine("  CA (PEM)  : " + caPemPath);
        Console.WriteLine("  leaf      : " + leaf.Subject + "  thumbprint " + leaf.Thumbprint);
        Console.WriteLine();

        if (certsOnly)
        {
            Console.WriteLine("Certificates ready. Next: run setup.ps1 as Administrator.");
            return 0;
        }

        var builder = WebApplication.CreateBuilder();
        builder.Logging.ClearProviders();

        builder.WebHost.ConfigureKestrel(options =>
        {
            options.AddServerHeader = false;

            Action<ListenOptions> plain = listen =>
            {
                listen.Protocols = HttpProtocols.Http1;
            };

            Action<ListenOptions> secure = listen =>
            {
                // HTTP/1.1 only: the game links OpenSSL 1.0.2 and will not do h2,
                // and WebSockets need HTTP/1.1 anyway.
                listen.Protocols = HttpProtocols.Http1;
                listen.UseHttps(leaf, https =>
                {
                    https.SslProtocols = SslProtocols.Tls12 | SslProtocols.Tls13;
                    https.CheckCertificateRevocation = false;
                });
            };

            bool httpFree = PortFree(httpPort, anyIp);
            if (!httpFree)
            {
                Console.WriteLine("NOTE: port " + httpPort + " is in use by another program - skipping plain HTTP.");
                Console.WriteLine("      The game only needs HTTPS, so this is almost always harmless.");
                Console.WriteLine();
            }

            if (anyIp)
            {
                if (httpFree) options.ListenAnyIP(httpPort, plain);
                options.ListenAnyIP(httpsPort, secure);
            }
            else
            {
                if (httpFree) options.ListenLocalhost(httpPort, plain);
                options.ListenLocalhost(httpsPort, secure);
            }
        });

        WebApplication app = builder.Build();

        app.UseWebSockets(new WebSocketOptions
        {
            KeepAliveInterval = TimeSpan.FromSeconds(30)
        });

        app.Use(async (ctx, next) =>
        {
            int n = Interlocked.Increment(ref _requestCount);
            string host   = ctx.Request.Host.Host ?? "?";
            string method = ctx.Request.Method ?? "GET";
            string path   = ctx.Request.Path.HasValue ? ctx.Request.Path.Value : "/";
            string query  = ctx.Request.QueryString.HasValue ? ctx.Request.QueryString.Value : string.Empty;

            string body = await ReadBodyAsync(ctx);
            ctx.Items["rnr.body"] = body;

            var headers = new StringBuilder();
            foreach (var h in ctx.Request.Headers)
                headers.Append("\n        ").Append(h.Key).Append(": ").Append(h.Value.ToString());

            string head = "#" + n + "  " + method + " " + host + path + query;

            Log.Block(
                head,
                head + headers +
                (string.IsNullOrEmpty(body) ? string.Empty : "\n        body(" + body.Length + "): " + body));

            if (!string.IsNullOrEmpty(body))
                Console.WriteLine("        body: " + Log.Clip(body, 1000));

            await next();
        });

        app.Run(async ctx =>
        {
            if (ctx.WebSockets.IsWebSocketRequest)
            {
                string wsPath = ctx.Request.Path.HasValue ? ctx.Request.Path.Value : string.Empty;

                if (SocketIoSession.IsWebSocketPath(wsPath))
                    await SocketIoSession.HandleAsync(ctx);
                else
                    await XmppSession.HandleAsync(ctx);

                return;
            }

            await HandleHttpAsync(ctx);
        });

        Console.WriteLine("listening on " + (anyIp ? "0.0.0.0" : "127.0.0.1") +
                          "  http:" + httpPort + "  https:" + httpsPort);
        Console.WriteLine("Ctrl+C to stop. Every request is logged here and to logs/.");
        Console.WriteLine();

        try
        {
            app.Run();
        }
        catch (IOException ex)
        {
            Console.WriteLine();
            Console.WriteLine("Could not bind a port: " + ex.Message);
            Console.WriteLine("Something else is already on " + httpPort + " or " + httpsPort + ".");
            Console.WriteLine("Find it with:   netstat -ano | findstr \":" + httpsPort + "\"");
            Console.WriteLine("Common causes: IIS, Windows 'World Wide Web Publishing Service', Docker Desktop, Vmware.");
            return 3;
        }

        return 0;
    }

    private static int RegionLatencyMs(string host)
    {
        string h = host.ToLowerInvariant();
        if (h.Contains("us-east"))      return 24;
        if (h.Contains("us-west"))      return 58;
        if (h.Contains("eu-"))          return 112;
        if (h.Contains("sa-east"))      return 141;
        if (h.Contains("ap-northeast")) return 173;
        if (h.Contains("ap-southeast")) return 206;
        return 95;
    }

    private static bool PortFree(int port, bool anyIp)
    {
        TcpListener probe = null;
        try
        {
            probe = new TcpListener(anyIp ? IPAddress.Any : IPAddress.Loopback, port);
            probe.Start();
            return true;
        }
        catch (SocketException)
        {
            return false;
        }
        finally
        {
            if (probe != null) { try { probe.Stop(); } catch { } }
        }
    }

    private static async Task HandleHttpAsync(HttpContext ctx)
    {
        string host   = (ctx.Request.Host.Host ?? string.Empty).ToLowerInvariant();
        string method = (ctx.Request.Method ?? "GET").ToUpperInvariant();
        string path   = ctx.Request.Path.HasValue ? ctx.Request.Path.Value : "/";
        string body   = ctx.Items.TryGetValue("rnr.body", out var b) && b != null ? b.ToString() : string.Empty;

        ctx.Response.Headers["Access-Control-Allow-Origin"]  = "*";
        ctx.Response.Headers["Access-Control-Allow-Headers"] = "*";
        ctx.Response.Headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS";

        if (method == "OPTIONS")
        {
            ctx.Response.StatusCode = 204;
            Log.Line("     <- 204 (CORS preflight)");
            return;
        }

        if (path.StartsWith("/__rnr/", StringComparison.OrdinalIgnoreCase))
        {
            await WriteStatusAsync(ctx);
            return;
        }

        // socket.io 0.9 handshake. Must be plain text in a fixed format, so it is
        // handled before the stub lookup - a JSON stub here breaks matchmaking.
        if (SocketIoSession.IsHandshake(path))
        {
            string handshake = SocketIoSession.BuildHandshake();
            ctx.Response.StatusCode = 200;
            ctx.Response.ContentType = "text/plain; charset=UTF-8";
            await ctx.Response.WriteAsync(handshake);
            Log.Line("     <- 200  socket.io handshake  " + handshake);
            return;
        }

        string match = Responses.Find(host, method, path);
        if (match != null)
        {
            await ServeFileAsync(ctx, match);
            return;
        }

        // Pattern stubs, for paths with a variable segment such as a Steam ID.
        string pattern = Responses.FindPattern(host, method, path);
        if (pattern != null)
        {
            await ServeFileAsync(ctx, pattern);
            return;
        }

        // The AWS SDK probes every region for latency on startup. Answering all
        // of them instantly from localhost gives 15 identical ~0ms regions, which
        // leaves datacenter selection with no winner and stalls boot. Give each
        // region a stable, plausible RTT instead so the ranking resolves.
        if (host.EndsWith(".amazonaws.com", StringComparison.OrdinalIgnoreCase) ||
            host.Equals("amazonaws.com", StringComparison.OrdinalIgnoreCase))
        {
            await Task.Delay(RegionLatencyMs(host));
            ctx.Response.StatusCode = 200;
            ctx.Response.ContentType = "application/json; charset=utf-8";
            await ctx.Response.WriteAsync("{}");
            return;
        }

        // Telemetry is fire-and-forget and the path carries the event name, so it
        // would otherwise flood unmatched.log with one entry per event type.
        if (host.StartsWith("telemetry.", StringComparison.OrdinalIgnoreCase) ||
            path.StartsWith("/telemetry/", StringComparison.OrdinalIgnoreCase))
        {
            ctx.Response.StatusCode = 200;
            ctx.Response.ContentType = "application/json; charset=utf-8";
            await ctx.Response.WriteAsync("{}");
            Log.Line("     <- 200 {}  (telemetry sink)");
            return;
        }

        Responses.ReportUnmatched(host, method, path, body);

        string fallback = Responses.DefaultFile();
        if (fallback != null)
        {
            await ServeFileAsync(ctx, fallback);
            return;
        }

        // Neutral default, in the frontend's envelope. BaseApi.fetch pipes every
        // response through checkResponse:
        //     t.success ? resolve(t.response) : reject(new Error(... "FAILED_REQUEST"))
        // so a bare payload is rejected no matter how correct its contents are.
        ctx.Response.StatusCode = 200;
        ctx.Response.ContentType = "application/json; charset=utf-8";
        await ctx.Response.WriteAsync("{\"success\":true,\"response\":{}}");
        Log.Line("     <- 200  (built-in default, empty envelope)");
    }

    private static async Task ServeFileAsync(HttpContext ctx, string relative)
    {
        string full = Responses.FullPath(relative);
        byte[] payload;

        try
        {
            payload = await File.ReadAllBytesAsync(full);
        }
        catch (Exception ex)
        {
            ctx.Response.StatusCode = 500;
            Log.Line("     <- 500  could not read responses/" + relative + ": " + ex.Message);
            return;
        }

        ctx.Response.StatusCode = 200;
        ctx.Response.ContentType = Responses.ContentTypeFor(relative);
        ctx.Response.ContentLength = payload.Length;
        await ctx.Response.Body.WriteAsync(payload, 0, payload.Length);

        Log.Line("     <- 200  responses/" + relative + "  (" + payload.Length + " bytes)");
    }

    private static async Task WriteStatusAsync(HttpContext ctx)
    {
        var sb = new StringBuilder();
        sb.AppendLine("RNR offline backend is up.");
        sb.AppendLine("requests served: " + _requestCount);
        sb.AppendLine("responses dir  : " + Responses.FullPath(string.Empty));
        sb.AppendLine();
        sb.AppendLine("stub files present:");

        string dir = Responses.FullPath(string.Empty);
        if (Directory.Exists(dir))
        {
            foreach (string f in Directory.GetFiles(dir, "*", SearchOption.AllDirectories).OrderBy(x => x))
                sb.AppendLine("  " + f.Substring(dir.Length).TrimStart(Path.DirectorySeparatorChar));
        }

        ctx.Response.StatusCode = 200;
        ctx.Response.ContentType = "text/plain; charset=utf-8";
        await ctx.Response.WriteAsync(sb.ToString());
    }

    private static async Task<string> ReadBodyAsync(HttpContext ctx)
    {
        if (ctx.Request.ContentLength == null && !ctx.Request.Headers.ContainsKey("Transfer-Encoding"))
            return string.Empty;

        try
        {
            ctx.Request.EnableBuffering();

            using var reader = new StreamReader(
                ctx.Request.Body,
                Encoding.UTF8,
                detectEncodingFromByteOrderMarks: false,
                bufferSize: 8192,
                leaveOpen: true);

            string text = await reader.ReadToEndAsync();
            ctx.Request.Body.Position = 0;
            return text;
        }
        catch (Exception ex)
        {
            return "(could not read body: " + ex.Message + ")";
        }
    }

    private static string FindRootDir()
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null)
        {
            if (File.Exists(Path.Combine(dir.FullName, "RNRServer.csproj")))
                return dir.FullName;
            dir = dir.Parent;
        }
        return AppContext.BaseDirectory;
    }

    private static bool HasFlag(string[] args, string name)
    {
        return args.Any(a => string.Equals(a, name, StringComparison.OrdinalIgnoreCase));
    }

    private static int IntArg(string[] args, string name, int fallback)
    {
        for (int i = 0; i < args.Length - 1; i++)
        {
            if (string.Equals(args[i], name, StringComparison.OrdinalIgnoreCase) &&
                int.TryParse(args[i + 1], out int value))
            {
                return value;
            }
        }
        return fallback;
    }
}
