using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace RadicalHost;

internal static class Look
{
    public static readonly Color Back = Color.FromArgb(27, 16, 48), Panel = Color.FromArgb(43, 27, 74), Pink = Color.FromArgb(255, 45, 149),
        Cyan = Color.FromArgb(60, 226, 255), White = Color.White, Dim = Color.FromArgb(200, 190, 222);

    public static Button Big(string text, Color back)
    {
        var b = new Button
        {
            Text = text, Height = 46, FlatStyle = FlatStyle.Flat, BackColor = back, ForeColor = back == Pink ? White : Back,
            Font = new Font("Segoe UI", 12, FontStyle.Bold), Cursor = Cursors.Hand, Margin = new Padding(3, 10, 3, 3), Dock = DockStyle.Fill,
        };
        b.FlatAppearance.BorderSize = 0;
        return b;
    }

    public static Label Label(string text, float size = 10, FontStyle style = FontStyle.Regular, Color? color = null) =>
        new() { Text = text, AutoSize = true, Font = new Font("Segoe UI", size, style), ForeColor = color ?? White, Margin = new Padding(3, 7, 12, 3) };

    public static void Style(Form f, string title)
    {
        f.Text = title; f.AutoSize = true; f.AutoSizeMode = AutoSizeMode.GrowAndShrink; f.Padding = new Padding(18);
        f.FormBorderStyle = FormBorderStyle.FixedSingle; f.MaximizeBox = false; f.StartPosition = FormStartPosition.CenterScreen;
        f.Font = new Font("Segoe UI", 10); f.BackColor = Back; f.ForeColor = White;
        try { f.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (ArgumentException) { /* network folder: keep the plain icon */ }
    }

    /// <summary>A one-column stack in which every row is as wide as the widest one.</summary>
    public static TableLayoutPanel Stack() => new() { AutoSize = true, ColumnCount = 1, Dock = DockStyle.Fill };

    public static TableLayoutPanel Box(string heading, Color color)
    {
        var t = new TableLayoutPanel { AutoSize = true, ColumnCount = 2, BackColor = Panel, Padding = new Padding(14, 8, 14, 14), Margin = new Padding(0, 10, 0, 0), Dock = DockStyle.Fill };
        Wide(t, Label(heading, 12, FontStyle.Bold, color));
        return t;
    }

    public static void Wide(TableLayoutPanel t, Control c) { t.Controls.Add(c); t.SetColumnSpan(c, 2); }
    public static void Row(TableLayoutPanel t, string label, Control c) { t.Controls.Add(Label(label)); t.Controls.Add(c); }
}

internal sealed class MainForm : Form
{
    private readonly Settings _s = Settings.Load();
    private readonly NumericUpDown _players, _lobby, _acc, _zone;
    private readonly TextBox _name, _addr;
    private readonly Button _host = Look.Big("HOST A MATCH", Look.Pink), _join = Look.Big("JOIN", Look.Cyan);
    private readonly TextBox _status = new() { ReadOnly = true, Multiline = true, BorderStyle = BorderStyle.None, BackColor = Look.Back, ForeColor = Look.Dim, Height = 88, Margin = new Padding(3, 12, 3, 0), TabStop = false, Dock = DockStyle.Fill };
    private readonly CancellationTokenSource _cts = new();

    private static NumericUpDown Num(int min, int max, int v) => new() { Minimum = min, Maximum = max, Value = Math.Max(min, Math.Min(max, v)), Width = 80 };

    public MainForm()
    {
        Look.Style(this, "Radical Heights Host " + Setup.Version);
        _players = Num(2, 100, _s.Players); _lobby = Num(5, 600, _s.Lobby); _acc = Num(1, 100, _s.Accuracy); _zone = Num(25, 500, _s.ZoneSpeed);
        _name = new TextBox { Width = 200, MaxLength = 20, Text = _s.PlayerName }; _addr = new TextBox { Width = 200, MaxLength = 100, Text = _s.LastJoin };
        TableLayoutPanel all = Look.Stack(), me = Look.Box("You", Look.White), h = Look.Box("Host: you play, bots fill the rest", Look.Pink), j = Look.Box("Join a friend", Look.Cyan);
        all.Controls.Add(Look.Label("RADICAL HEIGHTS HOST", 18, FontStyle.Bold, Look.Pink));
        Look.Row(me, "Your name in the match", _name);
        Look.Row(h, "Players in total", _players); Look.Row(h, "Seconds to wait for friends", _lobby);
        Look.Row(h, "Bot aim (1 to 100)", _acc); Look.Row(h, "Zone speed (100 = original)", _zone); Look.Wide(h, _host);
        Look.Row(j, "Your friend's address", _addr); Look.Wide(j, _join);
        var help = new LinkLabel { Text = "Help and updates", AutoSize = true, LinkColor = Look.Cyan, ActiveLinkColor = Look.Pink, Margin = new Padding(3, 6, 3, 0) };
        help.LinkClicked += (_, _) => Process.Start(new ProcessStartInfo("https://github.com/RaccoonFacts/radical-heights-host") { UseShellExecute = true });
        all.Controls.AddRange(new Control[] { me, h, j, _status, help });
        Controls.Add(all);
        _status.Text = "Ready. Press HOST A MATCH to play against bots right now.";
        _host.Click += async (_, _) => await Go(null);
        _join.Click += async (_, _) =>
        {
            if (Launcher.ParseAddress(_addr.Text) is not { } a) { _status.Text = "Type the address your friend sees after pressing HOST A MATCH, like 192.168.1.20"; return; }
            await Go(a);
        };
        FormClosing += (_, _) => _cts.Cancel();
        Shown += (_, _) => _host.Focus();
    }

    private async Task Go(string? join)
    {
        _name.Text = Settings.CleanName(_name.Text);
        if (_name.Text.Length == 0) { _status.Text = "Type a name first: letters and numbers, no spaces."; return; }
        _s.PlayerName = _name.Text; _s.Join = join; _s.Players = (int)_players.Value; _s.Lobby = (int)_lobby.Value; _s.Accuracy = (int)_acc.Value; _s.ZoneSpeed = (int)_zone.Value;
        _host.Enabled = _join.Enabled = false;
        try { await Launcher.RunAsync(_s, false, m => _status.Text = m, _cts.Token); }
        catch (OperationCanceledException) { }
        catch (Exception e) { _status.Text = "Problem: " + e.Message; }
        if (!IsDisposed) _host.Enabled = _join.Enabled = true;
    }
}

internal sealed class SetupForm : Form
{
    public SetupForm()
    {
        Look.Style(this, "Radical Heights Host " + Setup.Version + " setup");
        TableLayoutPanel all = Look.Stack(), t = Look.Box("Where the game is", Look.Cyan);
        all.Controls.Add(Look.Label("RADICAL HEIGHTS HOST", 18, FontStyle.Bold, Look.Pink));
        all.Controls.Add(Look.Label("Play Radical Heights again: against bots, or with friends in a match you host.\r\nNo game files are changed. You need the game already on this PC.", 10, FontStyle.Regular, Look.Dim));
        var path = new TextBox { Width = 440, Text = Setup.FindGame() ?? "", Margin = new Padding(3, 8, 3, 3) };
        var browse = new Button { Text = "Browse...", AutoSize = true, FlatStyle = FlatStyle.Flat, ForeColor = Look.White };
        t.Controls.Add(path); t.Controls.Add(browse);
        var link = new CheckBox { Text = "Put a shortcut on the desktop", Checked = true, AutoSize = true, Margin = new Padding(3, 8, 3, 3) };
        Look.Wide(t, link);
        Button go = Look.Big("INSTALL", Look.Pink);
        Label status = Look.Label(path.Text.Length > 0 ? "Found the game. Press INSTALL." : "Could not find the game by itself. Press Browse and pick RadicalHeights.exe.", 10, FontStyle.Regular, Look.Dim);
        status.MaximumSize = new Size(540, 0);
        all.Controls.AddRange(new Control[] { t, go, status });
        Controls.Add(all);

        browse.Click += (_, _) =>
        {
            using var d = new OpenFileDialog { Filter = "Radical Heights|RadicalHeights.exe", Title = @"Pick RadicalHeights.exe (in ShooterGame\Binaries\Win64)" };
            if (d.ShowDialog(this) == DialogResult.OK) path.Text = Setup.RootFrom(d.FileName) ?? d.FileName;
        };
        string? installed = null;
        go.Click += (_, _) =>
        {
            if (installed != null) { Process.Start(new ProcessStartInfo(installed) { UseShellExecute = true }); Close(); return; }
            try
            {
                Cursor = Cursors.WaitCursor;
                string root = Setup.RootFrom(path.Text) ?? throw new DirectoryNotFoundException("Radical Heights is not in that folder. Press Browse and pick RadicalHeights.exe.");
                installed = Setup.Install(root, link.Checked, m => status.Text = m);
                go.Text = "PLAY"; browse.Enabled = path.Enabled = link.Enabled = false;
            }
            catch (Exception e) { status.Text = "Problem: " + e.Message; }
            finally { Cursor = Cursors.Default; }
        };
        Shown += (_, _) => go.Focus();
    }
}

internal static class Program
{
    // Without a window: --install [--game folder] [--no-shortcut], --host, --join address, --uninstall --quiet. Add --windowed for a small game window.
    [STAThread]
    private static int Main(string[] args)
    {
        string? After(string flag) { int i = Array.IndexOf(args, flag); return i >= 0 && i + 1 < args.Length ? args[i + 1] : null; }
        bool Has(string flag) => args.Contains(flag);
        if (Has("--install") || Has("--host") || Has("--join"))
        {
            string log = Path.Combine(Launcher.Here, "launcher.log");
            void Say(string m) => File.AppendAllText(log, $"{DateTime.Now:HH:mm:ss} {m}{Environment.NewLine}");
            try
            {
                if (Has("--install"))
                {
                    Setup.Install(Setup.RootFrom(After("--game") ?? Setup.FindGame()) ?? throw new DirectoryNotFoundException("Radical Heights was not found."), !Has("--no-shortcut"), Say);
                    return 0;
                }
                Settings s = Settings.Load();
                if (Has("--join")) s.Join = Launcher.ParseAddress(After("--join") ?? "") ?? throw new ArgumentException("--join needs an address");
                Launcher.RunAsync(s, Has("--windowed"), Say, CancellationToken.None).GetAwaiter().GetResult();
                return 0;
            }
            catch (Exception e) { Say("Problem: " + e.Message); return 1; }
        }
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        if (Has("--uninstall"))
        {
            if (!Setup.IsInstalledCopy) return 1;
            if (!Has("--quiet") && MessageBox.Show("Remove Radical Heights Host? The game itself stays as it is.", "Radical Heights Host", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes) return 0;
            try { Setup.Uninstall(); return 0; }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException) { MessageBox.Show("Close the game first, then try again.\r\n" + e.Message, "Radical Heights Host"); return 1; }
        }
        Application.Run(Setup.IsInstalledCopy ? new MainForm() : new SetupForm());
        return 0;
    }
}
