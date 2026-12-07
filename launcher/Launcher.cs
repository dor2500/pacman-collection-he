// Pac-Man Collection in Hebrew - launcher.
// Applies the Hebrew IPS patch to the user's own ROM, configures the bundled mGBA
// (full screen 4K with an upscaling shader) and starts the game.
// Build: launcher\build.ps1 (uses the .NET Framework compiler that ships with Windows).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Text;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyTitle("Pac-Man Collection - Hebrew")]
[assembly: System.Reflection.AssemblyVersion("1.0.0.0")]

static class Program
{
    [System.Runtime.InteropServices.DllImport("user32.dll")]
    static extern bool SetProcessDPIAware();

    [STAThread]
    static void Main()
    {
        string[] args = Environment.GetCommandLineArgs();
        if (args.Length >= 3 && args[1] == "--apply")
        {   // headless: PacMan-Collection-HE.exe --apply original.gba  -> game\pacman-collection-he.gba
            Environment.ExitCode = LauncherForm.PatchFile(args[2]) ? 0 : 1;
            return;
        }
        try { SetProcessDPIAware(); } catch { }
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new LauncherForm());
    }
}

class LauncherForm : Form
{
    const uint OriginalCrc = 0x6E5C16F4;
    const string GameFile = "pacman-collection-he.gba";

    readonly string root = AppDomain.CurrentDomain.BaseDirectory;
    string GamePath { get { return Path.Combine(root, "game", GameFile); } }
    string PatchPath { get { return Path.Combine(root, "patch", "pacman-collection-he.ips"); } }
    string EmuDir { get { return Path.Combine(root, "emulator"); } }
    string SettingsPath { get { return Path.Combine(root, "launcher.ini"); } }

    Label status;
    Button pickRom, play;
    RadioButton fullscreen, window;
    ComboBox filter;
    CheckBox blend;

    static readonly string[][] Filters = {
        new[] { "xBR חד – מומלץ למסך 4K", "xbr-lv3.shader" },
        new[] { "xBR רך", "xbr-lv2.shader" },
        new[] { "פיקסלים מקוריים (חד)", "" },
        new[] { "החלקה רכה", "@smooth" },
        new[] { "מסך GBA מקורי", "agb001.shader" },
        new[] { "מסך LCD", "lcd.shader" },
        new[] { "טלוויזיה ישנה", "tv-mode.shader" },
    };

    public LauncherForm()
    {
        Text = "פקמן קולקשן – בעברית";
        RightToLeft = RightToLeft.Yes;
        RightToLeftLayout = true;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        BackColor = Color.FromArgb(18, 18, 40);
        ForeColor = Color.White;
        Font = new Font("Segoe UI", 10f);
        AutoScaleMode = AutoScaleMode.None;
        ClientSize = new Size(640, 640);
        try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }

        var banner = new PictureBox { Left = 0, Top = 0, Width = 640, Height = 260, SizeMode = PictureBoxSizeMode.Zoom, BackColor = Color.Black };
        string bannerPath = Path.Combine(root, "assets", "banner.png");
        if (File.Exists(bannerPath)) banner.Image = Image.FromFile(bannerPath);
        Controls.Add(banner);

        var title = new Label { Text = "פקמן קולקשן – בעברית", Left = 20, Top = 270, Width = 600, Height = 36, Font = new Font("Segoe UI", 18f, FontStyle.Bold), ForeColor = Color.Gold, TextAlign = ContentAlignment.MiddleCenter };
        Controls.Add(title);

        status = new Label { Left = 20, Top = 310, Width = 600, Height = 24, TextAlign = ContentAlignment.MiddleCenter };
        Controls.Add(status);

        pickRom = new Button { Text = "בחירת קובץ ROM מקורי…", Left = 200, Top = 338, Width = 240, Height = 32, FlatStyle = FlatStyle.Flat, BackColor = Color.FromArgb(60, 60, 110) };
        pickRom.Click += delegate { PickRom(); };
        Controls.Add(pickRom);

        var display = new GroupBox { Text = "תצוגה", Left = 20, Top = 378, Width = 600, Height = 130, ForeColor = Color.White };
        fullscreen = new RadioButton { Text = "מסך מלא (4K)", Left = 400, Top = 26, Width = 180, Checked = true };
        window = new RadioButton { Text = "חלון", Left = 250, Top = 26, Width = 140 };
        var flabel = new Label { Text = "פילטר תמונה:", Left = 470, Top = 62, Width = 110 };
        filter = new ComboBox { Left = 150, Top = 58, Width = 310, DropDownStyle = ComboBoxStyle.DropDownList };
        foreach (var f in Filters) filter.Items.Add(f[0]);
        filter.SelectedIndex = 0;
        blend = new CheckBox { Text = "החלקת תנועה (מונע הבהובים)", Left = 300, Top = 94, Width = 280 };
        display.Controls.AddRange(new Control[] { fullscreen, window, flabel, filter, blend });
        Controls.Add(display);

        play = new Button { Text = "▶  שחק", Left = 220, Top = 518, Width = 200, Height = 48, Font = new Font("Segoe UI", 16f, FontStyle.Bold), FlatStyle = FlatStyle.Flat, BackColor = Color.FromArgb(230, 180, 0), ForeColor = Color.Black };
        play.Click += delegate { Play(); };
        Controls.Add(play);

        var keys = new Label
        {
            Left = 20, Top = 574, Width = 600, Height = 60, ForeColor = Color.Silver, Font = new Font("Segoe UI", 9f),
            Text = "מקשים: חצים = תזוזה · X = A · Z = B · Enter = Start · Backspace = Select · A/S = L/R\n" +
                   "Tab = הרצה מהירה · Shift+F1..F9 = שמירת מצב · F1..F9 = טעינת מצב · Ctrl+F = מסך מלא/חלון",
            TextAlign = ContentAlignment.TopCenter
        };
        Controls.Add(keys);

        LoadSettings();
        Refresh2();
        float dpi;
        using (var g = CreateGraphics()) dpi = g.DpiX / 96f;
        if (dpi > 1.01f) Scale(new SizeF(dpi, dpi));
    }

    void Refresh2()
    {
        bool ready = File.Exists(GamePath);
        status.Text = ready ? "המשחק בעברית מוכן לשחק." : "כדי להתחיל, בחרו את קובץ ה-ROM המקורי: Pac-Man Collection (USA).gba";
        status.ForeColor = ready ? Color.LightGreen : Color.Orange;
        pickRom.Visible = !ready;
        play.Enabled = ready;
    }

    public static bool PatchFile(string romPath)
    {
        string root = AppDomain.CurrentDomain.BaseDirectory;
        byte[] rom = File.ReadAllBytes(romPath);
        if (Crc32(rom) != OriginalCrc) return false;
        byte[] patched = ApplyIps(rom, File.ReadAllBytes(Path.Combine(root, "patch", "pacman-collection-he.ips")));
        Directory.CreateDirectory(Path.Combine(root, "game"));
        File.WriteAllBytes(Path.Combine(root, "game", GameFile), patched);
        return true;
    }

    void PickRom()
    {
        using (var dlg = new OpenFileDialog { Filter = "GBA ROM (*.gba)|*.gba|All files|*.*", Title = "Pac-Man Collection (USA).gba" })
        {
            if (dlg.ShowDialog(this) != DialogResult.OK) return;
            try
            {
                byte[] rom = File.ReadAllBytes(dlg.FileName);
                uint crc = Crc32(rom);
                if (crc != OriginalCrc &&
                    MessageBox.Show(this, string.Format("הקובץ לא תואם לגרסה המקורית (CRC {0:X8}). להמשיך בכל זאת?", crc), Text,
                        MessageBoxButtons.YesNo, MessageBoxIcon.Warning, MessageBoxDefaultButton.Button2,
                        MessageBoxOptions.RightAlign | MessageBoxOptions.RtlReading) != DialogResult.Yes)
                    return;
                byte[] patched = ApplyIps(rom, File.ReadAllBytes(PatchPath));
                Directory.CreateDirectory(Path.GetDirectoryName(GamePath));
                File.WriteAllBytes(GamePath, patched);
            }
            catch (Exception ex)
            {
                MessageBox.Show(this, "שגיאה: " + ex.Message, Text, MessageBoxButtons.OK, MessageBoxIcon.Error,
                    MessageBoxDefaultButton.Button1, MessageBoxOptions.RightAlign | MessageBoxOptions.RtlReading);
            }
        }
        Refresh2();
    }

    void Play()
    {
        SaveSettings();
        string cfg = Path.Combine(EmuDir, "config.ini");
        var ini = new Ini(cfg);
        string shader = Filters[filter.SelectedIndex][1];
        ini.Set("ports.qt", "fullscreen", fullscreen.Checked ? "1" : "0");
        ini.Set("ports.qt", "displayDriver", "1");
        ini.Set("ports.qt", "shader", shader.EndsWith(".shader") ? Path.Combine(EmuDir, "shaders", shader).Replace('\\', '/') : "");
        ini.Set("ports.qt", "resampleVideo", shader == "@smooth" ? "1" : "0");
        ini.Set("ports.qt", "lockAspectRatio", "1");
        ini.Set("ports.qt", "lockIntegerScaling", "0");
        ini.Set("ports.qt", "interframeBlending", blend.Checked ? "1" : "0");
        ini.Set("ports.qt", "videoScale", "6");
        if (!fullscreen.Checked) { ini.Set("ports.qt", "width", "1440"); ini.Set("ports.qt", "height", "960"); }
        ini.Set("ports.qt", "showOSD", "1");
        ini.Set("ports.qt", "pauseOnFocusLost", "0");
        ini.Set("ports.qt", "updateAutoCheck", "0");
        ini.Set("ports.qt", "showLibrary", "0");
        ini.Save();
        try
        {
            Process.Start(new ProcessStartInfo(Path.Combine(EmuDir, "mGBA.exe"), "\"" + GamePath + "\"") { WorkingDirectory = EmuDir });
            WindowState = FormWindowState.Minimized;
        }
        catch (Exception ex)
        {
            MessageBox.Show(this, "לא ניתן להפעיל את האמולטור: " + ex.Message, Text);
        }
    }

    void LoadSettings()
    {
        if (!File.Exists(SettingsPath)) return;
        var ini = new Ini(SettingsPath);
        fullscreen.Checked = ini.Get("launcher", "fullscreen", "1") == "1";
        window.Checked = !fullscreen.Checked;
        int f; if (int.TryParse(ini.Get("launcher", "filter", "0"), out f) && f >= 0 && f < Filters.Length) filter.SelectedIndex = f;
        blend.Checked = ini.Get("launcher", "blend", "0") == "1";
    }

    void SaveSettings()
    {
        var ini = new Ini(SettingsPath);
        ini.Set("launcher", "fullscreen", fullscreen.Checked ? "1" : "0");
        ini.Set("launcher", "filter", filter.SelectedIndex.ToString());
        ini.Set("launcher", "blend", blend.Checked ? "1" : "0");
        try { ini.Save(); } catch { }
    }

    static uint Crc32(byte[] data)
    {
        var table = new uint[256];
        for (uint i = 0; i < 256; i++) { uint c = i; for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1; table[i] = c; }
        uint crc = 0xFFFFFFFF;
        foreach (byte b in data) crc = table[(crc ^ b) & 0xFF] ^ (crc >> 8);
        return ~crc;
    }

    static byte[] ApplyIps(byte[] rom, byte[] p)
    {
        if (Encoding.ASCII.GetString(p, 0, 5) != "PATCH") throw new InvalidDataException("bad patch");
        var outp = new List<byte>(rom);
        int i = 5;
        while (!(p[i] == 'E' && p[i + 1] == 'O' && p[i + 2] == 'F'))
        {
            int off = (p[i] << 16) | (p[i + 1] << 8) | p[i + 2];
            int size = (p[i + 3] << 8) | p[i + 4];
            i += 5;
            byte[] data;
            if (size == 0) { int rl = (p[i] << 8) | p[i + 1]; data = new byte[rl]; for (int k = 0; k < rl; k++) data[k] = p[i + 2]; i += 3; }
            else { data = new byte[size]; Array.Copy(p, i, data, 0, size); i += size; }
            while (outp.Count < off + data.Length) outp.Add(0);
            for (int k = 0; k < data.Length; k++) outp[off + k] = data[k];
        }
        i += 3;
        if (p.Length >= i + 3)
        {
            int trunc = (p[i] << 16) | (p[i + 1] << 8) | p[i + 2];
            if (trunc < outp.Count) outp.RemoveRange(trunc, outp.Count - trunc);
        }
        return outp.ToArray();
    }
}

class Ini
{
    readonly string path;
    readonly List<string> lines;
    public Ini(string path)
    {
        this.path = path;
        lines = File.Exists(path) ? new List<string>(File.ReadAllLines(path)) : new List<string>();
    }
    int SectionStart(string section)
    {
        for (int i = 0; i < lines.Count; i++) if (lines[i].Trim() == "[" + section + "]") return i;
        return -1;
    }
    public string Get(string section, string key, string def)
    {
        int s = SectionStart(section); if (s < 0) return def;
        for (int i = s + 1; i < lines.Count && !lines[i].StartsWith("["); i++)
            if (lines[i].StartsWith(key + "=")) return lines[i].Substring(key.Length + 1);
        return def;
    }
    public void Set(string section, string key, string value)
    {
        int s = SectionStart(section);
        if (s < 0) { if (lines.Count > 0) lines.Add(""); lines.Add("[" + section + "]"); lines.Add(key + "=" + value); return; }
        int i = s + 1;
        for (; i < lines.Count && !lines[i].StartsWith("["); i++)
            if (lines[i].StartsWith(key + "=")) { lines[i] = key + "=" + value; return; }
        int insert = i;
        while (insert > s + 1 && lines[insert - 1].Trim() == "") insert--;
        lines.Insert(insert, key + "=" + value);
    }
    public void Save() { File.WriteAllLines(path, lines.ToArray(), new UTF8Encoding(false)); }
}
