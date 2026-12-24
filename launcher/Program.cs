using System.Diagnostics;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Text;

namespace RadicalHost;

internal static class Native
{
    [DllImport("kernel32", SetLastError = true)] public static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
    [DllImport("kernel32", SetLastError = true)] public static extern bool ReadProcessMemory(IntPtr h, IntPtr addr, byte[] buf, nint size, out nint read);
    [DllImport("kernel32", SetLastError = true)] public static extern bool WriteProcessMemory(IntPtr h, IntPtr addr, byte[] buf, nint size, out nint written);
    [DllImport("kernel32", SetLastError = true)] public static extern IntPtr VirtualAllocEx(IntPtr h, IntPtr addr, nint size, uint type, uint protect);
    [DllImport("kernel32", SetLastError = true)] public static extern IntPtr CreateRemoteThread(IntPtr h, IntPtr attr, nint stack, IntPtr start, IntPtr param, uint flags, IntPtr id);
    [DllImport("kernel32", CharSet = CharSet.Unicode)] public static extern IntPtr GetModuleHandleW(string name);
    [DllImport("kernel32", CharSet = CharSet.Ansi)] public static extern IntPtr GetProcAddress(IntPtr module, string name);
    [DllImport("kernel32")] public static extern uint WaitForSingleObject(IntPtr h, uint ms);
    [DllImport("kernel32")] public static extern bool CloseHandle(IntPtr h);
    [DllImport("kernel32", CharSet = CharSet.Unicode)] public static extern uint GetPrivateProfileStringW(string section, string key, string def, StringBuilder ret, uint size, string file);
    [DllImport("kernel32", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool WritePrivateProfileStringW(string section, string key, string? value, string file);
}

/// <summary>Reads just enough of the running game to know when the match world is up, then loads the mod.</summary>
internal sealed class GameProcess : IDisposable
{
    private const long GWorld = 0x3dac1f8, GNames = 0x3c9f658;
    private readonly IntPtr _h;
    private readonly long _base;
    public Process Process { get; }

    public GameProcess(Process p)
    {
        Process = p;
        _base = p.MainModule!.BaseAddress.ToInt64();
        _h = Native.OpenProcess(0x0002 | 0x0008 | 0x0010 | 0x0020 | 0x0400, false, p.Id); // thread, vm op/read/write, query
        if (_h == IntPtr.Zero) throw new InvalidOperationException("Windows refused access to the game process.");
    }

    private long Q(long addr)
    {
        var b = new byte[8];
        return addr > 0xFFFF && Native.ReadProcessMemory(_h, (IntPtr)addr, b, 8, out _) ? BitConverter.ToInt64(b) : 0;
    }

    private string Name(long obj)
    {
        if (obj == 0) return "";
        int id = (int)(Q(obj + 0x18) & 0xFFFFFFFF);
        long chunk = Q(Q(_base + GNames) + 8L * (id >> 14)), entry = Q(chunk + 8L * (id & 0x3FFF));
        var b = new byte[96];
        if (entry == 0 || !Native.ReadProcessMemory(_h, (IntPtr)(entry + 16), b, b.Length, out _)) return "";
        int n = Array.IndexOf(b, (byte)0);
        return Encoding.Latin1.GetString(b, 0, n < 0 ? b.Length : n);
    }

    /// <summary>True once the map is loaded with the battle royale rules running.</summary>
    public bool MatchWorldReady()
    {
        long world = Q(_base + GWorld), mode = world == 0 ? 0 : Q(world + 0xF8);
        return mode != 0 && Name(Q(mode + 0x10)).StartsWith("GameMode_LMS", StringComparison.Ordinal);
    }

    public void LoadMod(string dll)
    {
        byte[] path = Encoding.Unicode.GetBytes(dll + '\0');
        IntPtr mem = Native.VirtualAllocEx(_h, IntPtr.Zero, path.Length, 0x3000, 4);
        if (mem == IntPtr.Zero || !Native.WriteProcessMemory(_h, mem, path, path.Length, out _))
            throw new InvalidOperationException("Could not write to the game's memory.");
        IntPtr load = Native.GetProcAddress(Native.GetModuleHandleW("kernel32.dll"), "LoadLibraryW");
        IntPtr t = Native.CreateRemoteThread(_h, IntPtr.Zero, 0, load, mem, 0, IntPtr.Zero);
        if (t == IntPtr.Zero) throw new InvalidOperationException("Could not start the mod loader in the game.");
        Native.WaitForSingleObject(t, 15000);
        Native.CloseHandle(t);
        string file = Path.GetFileName(dll);
        Process.Refresh();
        if (!Process.Modules.Cast<ProcessModule>().Any(m => string.Equals(m.ModuleName, file, StringComparison.OrdinalIgnoreCase)))
            throw new InvalidOperationException("The game did not accept the mod file. An antivirus may have blocked it.");
    }

    public void Dispose() => Native.CloseHandle(_h);
}

internal sealed record Settings(int Players, int Lobby, int Accuracy, int ZoneSpeed, string? Join);

internal static class Launcher
{
    public static readonly string Here = AppContext.BaseDirectory.TrimEnd('\\');
    public static readonly string GameRoot = FindGame();
    public static string Ini => Path.Combine(Here, "rhhost.ini");
    private static string BinDir => Path.Combine(GameRoot, @"ShooterGame\Binaries\Win64");

    private static string FindGame()
    {
        for (DirectoryInfo? d = new(Here); d != null; d = d.Parent)
            if (File.Exists(Path.Combine(d.FullName, @"ShooterGame\Binaries\Win64\RadicalHeights.exe"))) return d.FullName;
        return @"C:\Program Files (x86)\Steam\steamapps\common\RNR";
    }

    public static string Get(string key, string def)
    {
        var sb = new StringBuilder(200);
        Native.GetPrivateProfileStringW("Host", key, def, sb, 200, Ini);
        return sb.ToString();
    }

    public static void Save(Settings s)
    {
        void Put(string k, string? v) { if (!Native.WritePrivateProfileStringW("Host", k, v, Ini)) throw new IOException("Cannot save settings to " + Ini); }
        Put("JoinAddress", s.Join ?? "-");
        if (s.Join != null) { Put("LastJoin", s.Join); return; }
        Put("TotalPlayers", s.Players.ToString()); Put("LobbySeconds", s.Lobby.ToString());
        Put("BotAccuracy", s.Accuracy.ToString()); Put("ZoneSpeedPercent", s.ZoneSpeed.ToString());
    }

    /// <summary>The game only boots into the match map if its own config points there.</summary>
    private static void CheckGameConfig(Action<string> say)
    {
        string f = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"RadicalHeights\Saved\Config\WindowsClient\Game.ini");
        const string sec = "/Script/ShooterGame.ShooterGameInstance", map = "/Game/Maps/WorldMap/worldmap";
        var sb = new StringBuilder(200);
        Native.GetPrivateProfileStringW(sec, "MainMenuMap", "", sb, 200, f);
        if (sb.ToString() == map) return;
        Directory.CreateDirectory(Path.GetDirectoryName(f)!);
        if (File.Exists(f) && !File.Exists(f + ".before-radicalhost")) File.Copy(f, f + ".before-radicalhost");
        foreach (string k in new[] { "WelcomeScreenMap", "MainMenuMap" }) Native.WritePrivateProfileStringW(sec, k, map, f);
        say("Set the game to start in the match map (old config kept as Game.ini.before-radicalhost).");
    }

    private static bool PortOpen(int port) =>
        IPGlobalProperties.GetIPGlobalProperties().GetActiveTcpListeners().Any(e => e.Port == port);

    public static async Task RunAsync(Settings s, Action<string> say, CancellationToken ct)
    {
        string exe = Path.Combine(BinDir, "RadicalHeights.exe"), dll = Path.Combine(Here, "rhmod.dll");
        if (!File.Exists(exe)) throw new FileNotFoundException("Radical Heights was not found at " + exe);
        if (!File.Exists(dll)) throw new FileNotFoundException("The mod file is missing: " + dll);
        Save(s);
        CheckGameConfig(say);

        Process? backend = null;
        if (Process.GetProcessesByName("RNRServer").Length == 0)
        {
            string dir = Path.Combine(GameRoot, "RNRServer"), srv = Path.Combine(dir, @"bin\Release\net8.0\RNRServer.exe");
            if (!File.Exists(srv)) throw new FileNotFoundException("The offline login server is missing: " + srv);
            say("Starting the offline login server...");
            backend = Process.Start(new ProcessStartInfo(srv) { WorkingDirectory = dir, UseShellExecute = false, CreateNoWindow = true });
            for (int i = 0; i < 40 && !PortOpen(443); i++) await Task.Delay(250, ct);
            if (backend!.HasExited || !PortOpen(443)) throw new InvalidOperationException("The offline login server did not start (is something else using port 443?).");
        }

        try
        {
            say("Starting Radical Heights...");
            string args = "-LoadGameDataOnBoot -game -log" + (Environment.GetCommandLineArgs().Contains("--windowed") ? " -windowed -ResX=960 -ResY=540" : "");
            using Process p = Process.Start(new ProcessStartInfo(exe, args) { WorkingDirectory = BinDir, UseShellExecute = false })!;
            using GameProcess g = await AttachAsync(p, ct);
            say("Loading the map (about half a minute)...");
            var sw = Stopwatch.StartNew();
            while (!g.MatchWorldReady())
            {
                if (p.HasExited) throw new InvalidOperationException("The game closed while loading.");
                if (sw.Elapsed.TotalSeconds > 180) throw new TimeoutException("The game never reached the match map.");
                await Task.Delay(500, ct);
            }
            await Task.Delay(4000, ct);
            g.LoadMod(dll);
            say(s.Join == null ? $"Hosting. Friends join at: {Addresses()}" : $"Connecting to {s.Join}. It keeps retrying until the host is up.");
            await p.WaitForExitAsync(ct);
            say("Game closed.");
        }
        finally
        {
            for (int i = 0; i < 20 && !ct.IsCancellationRequested && Process.GetProcessesByName("RadicalHeights").Length > 0; i++) Thread.Sleep(250);
            if (backend is { HasExited: false } &&Process.GetProcessesByName("RadicalHeights").Length == 0) backend.Kill(true);
        }
    }

    private static async Task<GameProcess> AttachAsync(Process p, CancellationToken ct)
    {
        for (int i = 0; ; i++)
        {
            await Task.Delay(500, ct);
            if (p.HasExited) throw new InvalidOperationException("The game closed right after starting.");
            try { return new GameProcess(p); }
            catch when (i < 40) { }
        }
    }

    public static string Addresses()
    {
        var found = from n in NetworkInterface.GetAllNetworkInterfaces()
                    where n.OperationalStatus == OperationalStatus.Up && n.NetworkInterfaceType != NetworkInterfaceType.Loopback
                    let ip = n.GetIPProperties()
                    where n.Name.Contains("Tailscale") || ip.GatewayAddresses.Count > 0 // skip virtual machine adapters friends cannot reach
                    from a in ip.UnicastAddresses
                    where a.Address.AddressFamily == AddressFamily.InterNetwork && !a.Address.ToString().StartsWith("169.254.")
                    select $"{a.Address} ({(n.Name.Contains("Tailscale") ? "Tailscale" : n.Name)})";
        return string.Join("  or  ", found);
    }
}

internal sealed class MainForm : Form
{
    private readonly NumericUpDown _players = Num(2, 100, "TotalPlayers", 50), _lobby = Num(5, 600, "LobbySeconds", 45),
        _acc = Num(1, 100, "BotAccuracy", 35), _zone = Num(25, 500, "ZoneSpeedPercent", 150);
    private readonly TextBox _addr = new() { Width = 200, Text = Launcher.Get("LastJoin", "") };
    private readonly Button _host = new() { Text = "Host a match", Width = 200, Height = 44 }, _join = new() { Text = "Join", Width = 90, Height = 27 };
    private readonly Label _status = new() { AutoSize = true, MaximumSize = new Size(380, 0), Text = "Ready." };
    private readonly CancellationTokenSource _cts = new();

    private static NumericUpDown Num(int min, int max, string key, int def)
    {
        int v = int.TryParse(Launcher.Get(key, def.ToString()), out int x) ? x : def;
        return new NumericUpDown { Minimum = min, Maximum = max, Value = Math.Clamp(v, min, max), Width = 80 };
    }

    public MainForm()
    {
        Text = "Radical Heights - host or join"; AutoSize = true; AutoSizeMode = AutoSizeMode.GrowAndShrink; Padding = new Padding(16);
        FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen; Font = new Font("Segoe UI", 10);
        var t = new TableLayoutPanel { AutoSize = true, ColumnCount = 2, Dock = DockStyle.Fill };
        void Row(string text, Control c) { t.Controls.Add(new Label { Text = text, AutoSize = true, Margin = new Padding(3, 7, 12, 3) }); t.Controls.Add(c); }
        Row("Total players (bots fill the rest)", _players); Row("Lobby wait for friends (seconds)", _lobby);
        Row("Bot accuracy %", _acc); Row("Zone speed %", _zone);
        t.Controls.Add(new Label()); t.Controls.Add(_host);
        Row("Friend's address", _addr); t.Controls.Add(new Label()); t.Controls.Add(_join);
        t.Controls.Add(_status); t.SetColumnSpan(_status, 2);
        Controls.Add(t);
        _host.Click += async (_, _) => await Go(null);
        _join.Click += async (_, _) =>
        {
            string a = _addr.Text.Trim();
            if (a.Length == 0 || a.Any(ch => !(char.IsLetterOrDigit(ch) || ch is '.' or ':' or '-'))) { _status.Text = "Type the host's address, like 100.64.0.5"; return; }
            await Go(a.Contains(':') ? a : a + ":7777");
        };
        FormClosing += (_, _) => _cts.Cancel();
    }

    private async Task Go(string? join)
    {
        _host.Enabled = _join.Enabled = false;
        try { await Launcher.RunAsync(new((int)_players.Value, (int)_lobby.Value, (int)_acc.Value, (int)_zone.Value, join), m => _status.Text = m, _cts.Token); }
        catch (OperationCanceledException) { }
        catch (Exception e) { _status.Text = "Problem: " + e.Message; }
        if (!IsDisposed) _host.Enabled = _join.Enabled = true;
    }
}

internal static class Program
{
    [STAThread]
    private static int Main(string[] args)
    {
        // Command line: --host, or --join <address>. No window; progress goes to launcher.log.
        int j = Array.IndexOf(args, "--join");
        if (j >= 0 || args.Contains("--host"))
        {
            string log = Path.Combine(Launcher.Here, "launcher.log");
            void Say(string m) => File.AppendAllText(log, $"{DateTime.Now:HH:mm:ss} {m}{Environment.NewLine}");
            string? to = j >= 0 && j + 1 < args.Length ? args[j + 1] : null;
            if (j >= 0 && to == null) { Say("--join needs an address"); return 2; }
            int I(string k, int d) => int.TryParse(Launcher.Get(k, d.ToString()), out int v) ? v : d;
            try { Launcher.RunAsync(new(I("TotalPlayers", 50), I("LobbySeconds", 45), I("BotAccuracy", 35), I("ZoneSpeedPercent", 150), to), Say, default).GetAwaiter().GetResult(); return 0; }
            catch (Exception e) { Say("Problem: " + e.Message); return 1; }
        }
        ApplicationConfiguration.Initialize();
        Application.Run(new MainForm());
        return 0;
    }
}
