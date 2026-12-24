using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using Microsoft.Win32;

namespace RadicalHost;

/// <summary>Finds the game, copies the mod next to it, and can take it all away again. Never changes a game file.</summary>
internal static class Setup
{
    public const string BinDir = @"ShooterGame\Binaries\Win64", ExeName = "RadicalHeights.exe", FolderName = "RadicalHost", AppExe = "RadicalHost.exe";
    private const string KnownHash = "5D412CA16634C4FC115753D8006FB29D76DEABD80B259587960B6429A7ECE018";
    private const string KeyPath = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\RadicalHeightsHost";
    private static readonly string[] Files = { "rhmod.dll", "README.txt", "Engine.ini", "Game.ini", "rhhost.ini", "rhhost.log", "launcher.log" };
    private static readonly string[] OldFiles = { "RadicalHost.dll", "RadicalHost.deps.json", "RadicalHost.runtimeconfig.json" }; // from before 1.0

    public static string Version => Assembly.GetExecutingAssembly().GetName().Version!.ToString(3);
    private static string Shortcut => Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "Radical Heights Host.lnk");
    private static string Self => Assembly.GetExecutingAssembly().Location;

    /// <summary>The installed copy has its settings beside it; the downloaded setup file does not.</summary>
    public static bool IsInstalledCopy => File.Exists(Path.Combine(Launcher.Here, "rhhost.ini"));

    public static bool IsGame(string? root) => !string.IsNullOrWhiteSpace(root) && File.Exists(Path.Combine(root!, BinDir, ExeName));

    /// <summary>Accepts the game folder, any folder inside it, or the path of the exe.</summary>
    public static string? RootFrom(string? path)
    {
        try
        {
            for (var d = string.IsNullOrWhiteSpace(path) ? null : new DirectoryInfo(path!.Trim().Trim('"')); d != null; d = d.Parent)
                if (IsGame(d.FullName)) return d.FullName;
        }
        catch (Exception e) when (e is ArgumentException or NotSupportedException or IOException) { }
        return null;
    }

    public static string? FindGame()
    {
        if (RootFrom(Launcher.Here) is { } here) return here;
        var libs = new List<string>();
        foreach (string? steam in new[]
        {
            Registry.GetValue(@"HKEY_CURRENT_USER\Software\Valve\Steam", "SteamPath", null) as string,
            Registry.GetValue(@"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath", null) as string,
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "Steam"),
        })
        {
            if (string.IsNullOrEmpty(steam)) continue;
            libs.Add(steam!.Replace('/', '\\'));
            string vdf = Path.Combine(steam, @"steamapps\libraryfolders.vdf");
            if (File.Exists(vdf)) libs.AddRange(Regex.Matches(File.ReadAllText(vdf), "\"path\"\\s+\"([^\"]+)\"").Cast<Match>().Select(m => m.Groups[1].Value.Replace(@"\\", @"\")));
        }
        foreach (string lib in libs.Distinct(StringComparer.OrdinalIgnoreCase))
        {
            string common = Path.Combine(lib, @"steamapps\common");
            if (!Directory.Exists(common)) continue;
            try { if (Directory.GetDirectories(common).FirstOrDefault(IsGame) is { } hit) return hit; }
            catch (UnauthorizedAccessException) { }
        }
        return null;
    }

    public static void CheckVersion(string root)
    {
        using var sha = SHA256.Create();
        using var f = File.OpenRead(Path.Combine(root, BinDir, ExeName));
        if (BitConverter.ToString(sha.ComputeHash(f)).Replace("-", "") != KnownHash)
            throw new InvalidOperationException("This is a different build of Radical Heights than the one this mod was made for. It would crash, so nothing was started.");
    }

    public static void Extract(string resource, string to)
    {
        using Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(resource) ?? throw new FileNotFoundException("Missing from the setup file: " + resource);
        using var f = File.Create(to);
        s.CopyTo(f);
    }

    /// <summary>Installs or updates. Returns the installed launcher's path. Settings from an earlier install are kept.</summary>
    public static string Install(string root, bool shortcut, Action<string> say)
    {
        if (!IsGame(root)) throw new DirectoryNotFoundException("Radical Heights is not in that folder.");
        CheckVersion(root);
        if (Process.GetProcessesByName("RadicalHeights").Length > 0) throw new InvalidOperationException("Close Radical Heights first, then try again.");
        string dir = Path.Combine(root, FolderName);
        try { Copy(dir, root); }
        catch (UnauthorizedAccessException)
        {
            dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "RadicalHeightsHost");
            Copy(dir, root);
        }
        string exe = Path.Combine(dir, AppExe);
        if (shortcut) MakeShortcut(exe, dir);
        using (RegistryKey k = Registry.CurrentUser.CreateSubKey(KeyPath))
        {
            k.SetValue("DisplayName", "Radical Heights Host"); k.SetValue("DisplayVersion", Version); k.SetValue("Publisher", "RaccoonFacts");
            k.SetValue("DisplayIcon", exe); k.SetValue("InstallLocation", dir); k.SetValue("UninstallString", $"\"{exe}\" --uninstall");
            k.SetValue("NoModify", 1); k.SetValue("NoRepair", 1);
        }
        say("Installed. Press PLAY, or use the desktop shortcut next time.");
        return exe;
    }

    private static void Copy(string dir, string root)
    {
        Directory.CreateDirectory(dir);
        Extract("rhmod.dll", Path.Combine(dir, "rhmod.dll"));
        Extract("README.txt", Path.Combine(dir, "README.txt"));
        string ini = Path.Combine(dir, "rhhost.ini");
        if (!File.Exists(ini)) Extract("rhhost.ini", ini);
        Settings.Put("GamePath", root, ini);
        string exe = Path.Combine(dir, AppExe);
        if (!string.Equals(Self, exe, StringComparison.OrdinalIgnoreCase)) File.Copy(Self, exe, true);
        foreach (string f in OldFiles) File.Delete(Path.Combine(dir, f));
    }

    private static void MakeShortcut(string exe, string dir)
    {
        dynamic shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell")!)!;
        dynamic link = shell.CreateShortcut(Shortcut);
        link.TargetPath = exe; link.WorkingDirectory = dir; link.Description = "Host or join a Radical Heights match";
        link.Save();
    }

    /// <summary>Deletes only the files this program put there. The game itself is left exactly as it was.</summary>
    public static void Uninstall()
    {
        foreach (string f in Files) File.Delete(Path.Combine(Launcher.Here, f));
        File.Delete(Shortcut);
        Registry.CurrentUser.DeleteSubKeyTree(KeyPath, false);
        // A running program cannot delete itself, so a hidden command prompt does it a moment later. rmdir only removes an empty folder.
        Process.Start(new ProcessStartInfo("cmd.exe", $"/c \"ping -n 3 127.0.0.1 >nul & del \"{Self}\" & rmdir \"{Launcher.Here}\"\"") { CreateNoWindow = true, UseShellExecute = false, WorkingDirectory = Path.GetTempPath() });
    }
}
