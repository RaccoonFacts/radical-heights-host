using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Threading.Tasks;

namespace RadicalHost;

internal static class Native
{
    [DllImport("kernel32", SetLastError = true)] public static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
    [DllImport("kernel32", SetLastError = true)] public static extern bool ReadProcessMemory(IntPtr h, IntPtr addr, byte[] buf, IntPtr size, out IntPtr read);
    [DllImport("kernel32", SetLastError = true)] public static extern bool WriteProcessMemory(IntPtr h, IntPtr addr, byte[] buf, IntPtr size, out IntPtr written);
    [DllImport("kernel32", SetLastError = true)] public static extern IntPtr VirtualAllocEx(IntPtr h, IntPtr addr, IntPtr size, uint type, uint protect);
    [DllImport("kernel32", SetLastError = true)] public static extern IntPtr CreateRemoteThread(IntPtr h, IntPtr attr, IntPtr stack, IntPtr start, IntPtr param, uint flags, IntPtr id);
    [DllImport("kernel32", CharSet = CharSet.Unicode)] public static extern IntPtr GetModuleHandleW(string name);
    [DllImport("kernel32", CharSet = CharSet.Ansi, BestFitMapping = false)] public static extern IntPtr GetProcAddress(IntPtr module, string name);
    [DllImport("kernel32")] public static extern uint WaitForSingleObject(IntPtr h, uint ms);
    [DllImport("kernel32")] public static extern bool CloseHandle(IntPtr h);
    [DllImport("kernel32", CharSet = CharSet.Unicode)] public static extern uint GetPrivateProfileStringW(string section, string key, string def, StringBuilder ret, uint size, string file);
    [DllImport("kernel32", CharSet = CharSet.Unicode, SetLastError = true)] public static extern bool WritePrivateProfileStringW(string section, string key, string? value, string file);
}

/// <summary>Reads just enough of the running game to know when the match map is up, then loads the mod into it.</summary>
internal sealed class GameProcess : IDisposable
{
    private const long GWorld = 0x3dac1f8, GNames = 0x3c9f658;
    private readonly IntPtr _h;
    private readonly long _base;
    private readonly Process _process;

    public GameProcess(Process p)
    {
        _process = p;
        _base = p.MainModule!.BaseAddress.ToInt64();
        _h = Native.OpenProcess(0x0002 | 0x0008 | 0x0010 | 0x0020 | 0x0400, false, p.Id); // thread, vm op/read/write, query
        if (_h == IntPtr.Zero) throw new InvalidOperationException("Windows refused access to the game process.");
    }

    private long Q(long addr)
    {
        var b = new byte[8];
        return addr > 0xFFFF && Native.ReadProcessMemory(_h, (IntPtr)addr, b, (IntPtr)8, out _) ? BitConverter.ToInt64(b, 0) : 0;
    }

    private string Name(long obj)
    {
        if (obj == 0) return "";
        int id = (int)(Q(obj + 0x18) & 0xFFFFFFFF);
        long chunk = Q(Q(_base + GNames) + 8L * (id >> 14)), entry = Q(chunk + 8L * (id & 0x3FFF));
        var b = new byte[96];
        if (entry == 0 || !Native.ReadProcessMemory(_h, (IntPtr)(entry + 16), b, (IntPtr)b.Length, out _)) return "";
        int n = Array.IndexOf(b, (byte)0);
        return Encoding.ASCII.GetString(b, 0, n < 0 ? b.Length : n);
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
        IntPtr mem = Native.VirtualAllocEx(_h, IntPtr.Zero, (IntPtr)path.Length, 0x3000, 4);
        if (mem == IntPtr.Zero || !Native.WriteProcessMemory(_h, mem, path, (IntPtr)path.Length, out _))
            throw new InvalidOperationException("Could not write to the game's memory.");
        IntPtr load = Native.GetProcAddress(Native.GetModuleHandleW("kernel32.dll"), "LoadLibraryW");
        IntPtr t = Native.CreateRemoteThread(_h, IntPtr.Zero, IntPtr.Zero, load, mem, 0, IntPtr.Zero);
        if (t == IntPtr.Zero) throw new InvalidOperationException("Could not start the mod inside the game.");
        Native.WaitForSingleObject(t, 15000);
        Native.CloseHandle(t);
        string file = Path.GetFileName(dll);
        _process.Refresh();
        if (!_process.Modules.Cast<ProcessModule>().Any(m => string.Equals(m.ModuleName, file, StringComparison.OrdinalIgnoreCase)))
            throw new InvalidOperationException("The game did not accept the mod file. An antivirus may have blocked it.");
    }

    public void Dispose() => Native.CloseHandle(_h);
}

/// <summary>Everything the launcher window can set. Kept in rhhost.ini, which the mod reads too.</summary>
internal sealed class Settings
{
    public int Players = 50, Lobby = 45, Accuracy = 35, ZoneSpeed = 150;
    public string PlayerName = "", LastJoin = "";
    public string? Join;

    private static string Ini => Path.Combine(Launcher.Here, "rhhost.ini");

    public static string Get(string key, string def)
    {
        var sb = new StringBuilder(400);
        Native.GetPrivateProfileStringW("Host", key, def, sb, 400, Ini);
        return sb.ToString();
    }

    public static void Put(string key, string? value, string? file = null)
    {
        if (!Native.WritePrivateProfileStringW("Host", key, value, file ?? Ini)) throw new IOException("Cannot save settings to " + (file ?? Ini));
    }

    public static string CleanName(string s) => new(s.Where(c => c < 128 && (char.IsLetterOrDigit(c) || c is '_' or '-')).Take(20).ToArray());

    /// <summary>A made-up name, so nobody shows their Windows user name to other players by accident.</summary>
    private static string RandomName()
    {
        string[] a = { "Rad", "Neon", "Turbo", "Cosmic", "Pixel", "Gnarly", "Disco" }, b = { "Raccoon", "Falcon", "Tiger", "Skater", "Cobra", "Wizard", "Mullet" };
        var r = new Random();
        return a[r.Next(a.Length)] + b[r.Next(b.Length)] + r.Next(10, 100);
    }

    public static Settings Load()
    {
        static int I(string k, int d) => int.TryParse(Get(k, d.ToString()), out int v) ? v : d;
        string name = CleanName(Get("PlayerName", ""));
        return new Settings
        {
            Players = I("TotalPlayers", 50), Lobby = I("LobbySeconds", 45), Accuracy = I("BotAccuracy", 35), ZoneSpeed = I("ZoneSpeedPercent", 150),
            LastJoin = Get("LastJoin", ""), PlayerName = name.Length > 0 ? name : RandomName(),
        };
    }

    public void Save()
    {
        Put("PlayerName", PlayerName);
        Put("JoinAddress", Join ?? "-");
        if (Join != null) { Put("LastJoin", Join); return; }
        Put("TotalPlayers", Players.ToString()); Put("LobbySeconds", Lobby.ToString());
        Put("BotAccuracy", Accuracy.ToString()); Put("ZoneSpeedPercent", ZoneSpeed.ToString());
    }
}

internal static class Launcher
{
    public static readonly string Here = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
    public const int Port = 7777;

    /// <summary>"203.0.113.5" or "name.example:7777" in, "address:port" out. Null when it is not an address.</summary>
    public static string? ParseAddress(string text)
    {
        string a = text.Trim();
        if (a.Length is 0 or > 100 || a.Any(c => c > 127 || !(char.IsLetterOrDigit(c) || c is '.' or ':' or '-'))) return null;
        string[] p = a.Split(':');
        if (p.Length > 2 || p[0].Length == 0) return null;
        if (p.Length == 1) return a + ":" + Port;
        return ushort.TryParse(p[1], out ushort port) && port > 0 ? a : null;
    }

    public static async Task RunAsync(Settings s, bool windowed, Action<string> say, CancellationToken ct)
    {
        string? root = Settings.Get("GamePath", "");
        if (!Setup.IsGame(root)) root = Setup.FindGame();
        if (root == null) throw new FileNotFoundException("Radical Heights was not found. Run the setup file again and pick the game folder.");
        Setup.CheckVersion(root);
        string bin = Path.Combine(root, Setup.BinDir), exe = Path.Combine(bin, Setup.ExeName), dll = Path.Combine(Here, "rhmod.dll");
        if (!File.Exists(dll)) throw new FileNotFoundException("rhmod.dll is missing (an antivirus may have removed it). Run the setup file again.");
        if (s.Join == null && Process.GetProcessesByName("RadicalHeights").Length > 0) throw new InvalidOperationException("Radical Heights is already running. Close it first.");
        s.Save();

        // The game gets its own private settings files, so the player's normal ones are never touched.
        string eng = Path.Combine(Here, "Engine.ini"), game = Path.Combine(Here, "Game.ini");
        Setup.Extract("Engine.ini", eng); Setup.Extract("Game.ini", game);
        string args = $"-LoadGameDataOnBoot -game -log EngineINI=\"{eng}\" GameINI=\"{game}\"" + (windowed ? " -windowed -ResX=1280 -ResY=720" : "");

        say("Starting Radical Heights...");
        using Process p = Process.Start(new ProcessStartInfo(exe, args) { WorkingDirectory = bin, UseShellExecute = false })!;
        using GameProcess g = await AttachAsync(p, ct);
        say("Loading the map. This can take a minute...");
        var sw = Stopwatch.StartNew();
        while (!g.MatchWorldReady())
        {
            if (p.HasExited) throw new InvalidOperationException("The game closed while loading.");
            if (sw.Elapsed.TotalSeconds > 240) throw new TimeoutException("The game never reached the match map.");
            await Task.Delay(500, ct);
        }
        await Task.Delay(4000, ct);
        g.LoadMod(dll);
        StopCrashReporter(root);
        say(s.Join == null ? "You are hosting. Friends join at:\r\n" + string.Join("\r\n", Addresses()) : $"Connecting to {s.Join}. It keeps trying until the host is up.");
        while (!p.HasExited) await Task.Delay(500, ct);
        say("Game closed. Ready for another round.");
    }

    /// <summary>The game starts a helper that uploads crashes to a studio that no longer exists.</summary>
    private static void StopCrashReporter(string root)
    {
        foreach (Process p in Process.GetProcessesByName("BossFault"))
            try { if (p.MainModule!.FileName.StartsWith(root, StringComparison.OrdinalIgnoreCase)) p.Kill(); } catch { /* already gone */ }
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

    public static List<string> Addresses()
    {
        static bool Vpn(NetworkInterface n) => new[] { "Tailscale", "ZeroTier", "Radmin", "Hamachi" }.Any(v => (n.Name + n.Description).IndexOf(v, StringComparison.OrdinalIgnoreCase) >= 0);
        var found = from n in NetworkInterface.GetAllNetworkInterfaces()
                    where n.OperationalStatus == OperationalStatus.Up && n.NetworkInterfaceType != NetworkInterfaceType.Loopback
                    let ip = n.GetIPProperties()
                    where Vpn(n) || ip.GatewayAddresses.Count > 0 // skip virtual machine adapters friends cannot reach
                    from a in ip.UnicastAddresses
                    where a.Address.AddressFamily == AddressFamily.InterNetwork && !a.Address.ToString().StartsWith("169.254.")
                    select $"{a.Address}   ({(Vpn(n) ? n.Name : "same house, same Wi-Fi")})";
        return found.Distinct().ToList();
    }
}
