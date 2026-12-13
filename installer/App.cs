// Trình cài Việt hoá Drunken Goddess Reflux — giao diện WinForms gốc (không webview).
// Tự tìm game qua Steam, cho chọn kiểu xưng hô + tên, xem câu mẫu, dựng mod ngay trên máy và cài vào ~mods.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Cai Viet hoa Drunken Goddess Reflux")]
[assembly: AssemblyProduct("Viet hoa Drunken Goddess Reflux (ban cong dong)")]
[assembly: AssemblyDescription("Trinh cai ban Viet hoa cong dong")]
[assembly: AssemblyVersion("1.1.0.0")]
[assembly: AssemblyFileVersion("1.1.0.0")]

namespace VietHoa
{
    static class Theme
    {
        public static readonly Color Ink = Color.FromArgb(20, 10, 22), Room = Color.FromArgb(34, 16, 40), Plum = Color.FromArgb(43, 20, 51);
        public static readonly Color Rose = Color.FromArgb(255, 95, 158), RoseDeep = Color.FromArgb(214, 61, 127), Blush = Color.FromArgb(255, 211, 228);
        public static readonly Color Cream = Color.FromArgb(255, 243, 247), Brass = Color.FromArgb(201, 164, 106), BrassDim = Color.FromArgb(138, 108, 67);
        public static readonly Color Text = Color.FromArgb(247, 232, 240), Muted = Color.FromArgb(196, 163, 182), BubbleInk = Color.FromArgb(42, 15, 34);
        public static readonly Color Card = Color.FromArgb(40, 20, 46), CardEdge = Color.FromArgb(70, 44, 74);
        public static float Scale = 1f;
        public static int S(float v) { return (int)Math.Round(v * Scale); }
        public static GraphicsPath Round(RectangleF r, float rad)
        {
            var p = new GraphicsPath(); float d = Math.Min(rad * 2, Math.Min(r.Width, r.Height));
            if (d <= 0) { p.AddRectangle(r); return p; }
            p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            p.CloseFigure(); return p;
        }
        public static Font F(float pt, FontStyle st = FontStyle.Regular, string fam = "Segoe UI") { return new Font(fam, pt, st, GraphicsUnit.Point); }
    }

    // Nút vẽ riêng: tiêu đề + dòng phụ, trạng thái chọn / hover / chính / viền
    class Btn : Control
    {
        public string Title = "", Hint = ""; public bool Selected, Primary, Ghost, Small, Light; bool hover, down;
        public Font TitleFont = Theme.F(12f, FontStyle.Bold), HintFont = Theme.F(8.5f);
        public Btn()
        {
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.SupportsTransparentBackColor | ControlStyles.ResizeRedraw, true);
            BackColor = Color.Transparent; Cursor = Cursors.Hand; TabStop = true;
        }
        protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); base.OnMouseEnter(e); }
        protected override void OnMouseLeave(EventArgs e) { hover = down = false; Invalidate(); base.OnMouseLeave(e); }
        protected override void OnMouseDown(MouseEventArgs e) { down = true; Invalidate(); base.OnMouseDown(e); }
        protected override void OnMouseUp(MouseEventArgs e) { down = false; Invalidate(); base.OnMouseUp(e); }
        protected override void OnGotFocus(EventArgs e) { Invalidate(); base.OnGotFocus(e); }
        protected override void OnLostFocus(EventArgs e) { Invalidate(); base.OnLostFocus(e); }
        protected override void OnKeyDown(KeyEventArgs e) { if (e.KeyCode == Keys.Enter || e.KeyCode == Keys.Space) OnClick(EventArgs.Empty); base.OnKeyDown(e); }
        protected override void OnEnabledChanged(EventArgs e) { Invalidate(); base.OnEnabledChanged(e); }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            var r = new RectangleF(1, down ? 2 : 1, Width - 3, Height - 4);
            float rad = Small ? Height / 2f : Theme.S(12);
            using (var path = Theme.Round(r, rad))
            {
                bool lit = Selected || Primary;
                if (lit)
                {
                    using (var sh = Theme.Round(new RectangleF(r.X + 2, r.Y + 4, r.Width - 4, r.Height), rad))
                    using (var sb = new SolidBrush(Color.FromArgb(hover ? 110 : 80, 120, 20, 60))) g.FillPath(sb, sh);
                    using (var br = new LinearGradientBrush(r, Theme.Rose, Theme.RoseDeep, 90f)) g.FillPath(br, path);
                    using (var pen = new Pen(Color.FromArgb(Selected ? 230 : 0, Theme.Blush), 1.4f)) g.DrawPath(pen, path);
                }
                else if (Light)
                {
                    using (var br = new SolidBrush(hover ? Color.FromArgb(40, 214, 61, 127) : Color.FromArgb(18, 42, 15, 34))) g.FillPath(br, path);
                }
                else if (Ghost)
                {
                    using (var pen = new Pen(hover ? Theme.Rose : Theme.CardEdge, 1.3f)) g.DrawPath(pen, path);
                }
                else
                {
                    using (var br = new LinearGradientBrush(r, Color.FromArgb(46, 22, 52), Color.FromArgb(34, 16, 42), 90f)) g.FillPath(br, path);
                    using (var pen = new Pen(hover ? Color.FromArgb(200, Theme.Rose) : Theme.CardEdge, 1.2f)) g.DrawPath(pen, path);
                }
                if (Focused) using (var pen = new Pen(Theme.Blush, 1.6f) { DashStyle = DashStyle.Dot }) g.DrawPath(pen, path);
            }
            var fg = (Selected || Primary) ? Color.White : Light ? (hover ? Theme.RoseDeep : Color.FromArgb(92, 42, 71)) : (Ghost ? Theme.Blush : Theme.Cream);
            if (!Enabled) fg = Color.FromArgb(140, fg);
            int pad = Theme.S(Small ? 12 : 14);
            if (string.IsNullOrEmpty(Hint))
                TextRenderer.DrawText(g, Title, TitleFont, new Rectangle(0, down ? 1 : 0, Width, Height - 2), fg,
                    TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis);
            else
            {
                var hc = (Selected || Primary) ? Color.FromArgb(255, 226, 238) : Theme.Muted;
                int th = TextRenderer.MeasureText(Title, TitleFont).Height, hh = TextRenderer.MeasureText(Hint, HintFont).Height;
                int y = (Height - th - hh) / 2 + (down ? 1 : 0);
                TextRenderer.DrawText(g, Title, TitleFont, new Rectangle(pad, y, Width - pad * 2, th), fg, TextFormatFlags.Left | TextFormatFlags.EndEllipsis);
                TextRenderer.DrawText(g, Hint, HintFont, new Rectangle(pad, y + th, Width - pad * 2, hh), hc, TextFormatFlags.Left | TextFormatFlags.EndEllipsis);
            }
        }
    }

    // Bong bóng thoại: nhãn sắc thái, câu mẫu, dòng tiếng Nhật, chấm chỉ vị trí
    class Bubble : Control
    {
        public string Tone = "", Line = "", Ja = ""; public int Count, Index;
        public Bubble() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.SupportsTransparentBackColor | ControlStyles.ResizeRedraw, true); BackColor = Color.Transparent; }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            int tail = Theme.S(26);
            var body = new RectangleF(tail, 4, Width - tail - 6, Height - 14);
            using (var sh = Theme.Round(new RectangleF(body.X + 4, body.Y + 10, body.Width, body.Height), Theme.S(26)))
            using (var sb = new SolidBrush(Color.FromArgb(90, 0, 0, 0))) g.FillPath(sb, sh);
            using (var path = Theme.Round(body, Theme.S(26)))
            {
                var tp = new GraphicsPath();
                float ty = body.Bottom - Theme.S(52);
                tp.AddBezier(tail + 4, ty, tail - 8, ty + 8, Theme.S(8), ty + Theme.S(22), 0, ty + Theme.S(34));
                tp.AddBezier(0, ty + Theme.S(34), Theme.S(14), ty + Theme.S(28), tail - 2, ty + Theme.S(26), tail + 6, ty + Theme.S(28));
                tp.CloseFigure();
                using (var br = new SolidBrush(Theme.Cream)) { g.FillPath(br, path); g.FillPath(br, tp); }
            }
            int x = (int)body.X + Theme.S(24), w = (int)body.Width - Theme.S(48), y = (int)body.Y + Theme.S(18);
            using (var chipF = Theme.F(8f, FontStyle.Bold))
            {
                var t = Tone.ToUpperInvariant(); var sz = TextRenderer.MeasureText(t, chipF);
                var cr = new RectangleF(x, y, sz.Width + Theme.S(14), sz.Height + Theme.S(4));
                using (var cp = Theme.Round(cr, cr.Height / 2)) using (var cb = new SolidBrush(Color.FromArgb(30, 214, 61, 127))) g.FillPath(cb, cp);
                TextRenderer.DrawText(g, t, chipF, Rectangle.Round(cr), Color.FromArgb(163, 33, 95), TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter);
                y += (int)cr.Height + Theme.S(10);
            }
            using (var lf = Theme.F(15.5f, FontStyle.Bold))
            {
                var flags = TextFormatFlags.WordBreak | TextFormatFlags.Left | TextFormatFlags.TextBoxControl;
                var h = TextRenderer.MeasureText(g, Line, lf, new Size(w, 2000), flags).Height;
                TextRenderer.DrawText(g, Line, lf, new Rectangle(x, y, w, h + 4), Theme.BubbleInk, flags);
                y += h + Theme.S(8);
            }
            using (var jf = Theme.F(8.5f, FontStyle.Regular, "Yu Gothic UI"))
                TextRenderer.DrawText(g, Ja.Replace("\n", " "), jf, new Rectangle(x, y, w, Theme.S(36)), Color.FromArgb(139, 96, 119), TextFormatFlags.WordBreak | TextFormatFlags.Left);
            int dy = (int)body.Bottom - Theme.S(24), dx = x + Theme.S(84);
            for (int i = 0; i < Count; i++)
                using (var db = new SolidBrush(i == Index ? Theme.RoseDeep : Color.FromArgb(55, 92, 42, 71))) g.FillEllipse(db, dx + i * Theme.S(11), dy, Theme.S(6), Theme.S(6));
        }
    }

    // Thẻ một bản trong menu Ngôn ngữ
    class Chip : Control
    {
        public string Num = "", Label = ""; public bool On, Removable; bool hover; public event EventHandler Remove;
        public Chip() { SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.SupportsTransparentBackColor, true); BackColor = Color.Transparent; Cursor = Cursors.Hand; }
        Rectangle XRect { get { return new Rectangle(Width - Theme.S(34), (Height - Theme.S(26)) / 2, Theme.S(26), Theme.S(26)); } }
        protected override void OnMouseEnter(EventArgs e) { hover = true; Invalidate(); }
        protected override void OnMouseLeave(EventArgs e) { hover = false; Invalidate(); }
        protected override void OnMouseClick(MouseEventArgs e) { if (Removable && XRect.Contains(e.Location) && Remove != null) Remove(this, e); else base.OnMouseClick(e); }
        public void Fit() { using (var f = Theme.F(10f, FontStyle.Bold)) Width = Theme.S(46) + TextRenderer.MeasureText(Label, f).Width + (Removable ? Theme.S(30) : Theme.S(8)); Height = Theme.S(34); }
        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias;
            var r = new RectangleF(1, 1, Width - 3, Height - 3);
            using (var p = Theme.Round(r, r.Height / 2))
            {
                using (var b = new SolidBrush(On ? Color.FromArgb(48, 18, 52) : Color.FromArgb(32, 15, 37))) g.FillPath(b, p);
                using (var pen = new Pen(On ? Theme.Rose : (hover ? Theme.BrassDim : Theme.CardEdge), On ? 1.6f : 1.1f)) g.DrawPath(pen, p);
            }
            using (var nf = Theme.F(13f, FontStyle.Bold | FontStyle.Italic, "Palatino Linotype"))
                TextRenderer.DrawText(g, Num, nf, new Rectangle(Theme.S(12), 0, Theme.S(26), Height), Theme.Brass, TextFormatFlags.VerticalCenter | TextFormatFlags.HorizontalCenter);
            using (var tf = Theme.F(10f, FontStyle.Bold))
                TextRenderer.DrawText(g, Label, tf, new Rectangle(Theme.S(40), 0, Width - Theme.S(40), Height), Theme.Text, TextFormatFlags.VerticalCenter | TextFormatFlags.Left);
            if (Removable)
            {
                var x = XRect; int m = Theme.S(9);
                using (var pen = new Pen(Theme.Muted, 1.6f)) { g.DrawLine(pen, x.X + m, x.Y + m, x.Right - m, x.Bottom - m); g.DrawLine(pen, x.Right - m, x.Y + m, x.X + m, x.Bottom - m); }
            }
        }
    }

    class Entry { public string Femme = "Tôi", Player = "P-Fem", Ten = ""; }

    class MainForm : Form
    {
        static bool Named(string p) { return p == "P-Neu/Custom" || p == "P-Neu/Custom-D"; }
        static string ToNamed(string p) { return p.EndsWith("-D") ? "P-Neu/Custom-D" : "P-Neu/Custom"; }
        readonly Config cfg; readonly Dictionary<string, Row> rows; readonly List<Dictionary<string, object>> samples;
        readonly byte[] tplUtoc, tplUcas, tplPak;
        readonly List<Entry> entries = new List<Entry> { new Entry() }; int active, sample;
        string gamePath;
        PictureBox femme; Bubble bubble; TextBox nameBox; Label nameHint, femmeDesc, playerDesc, status, hostLabel;
        readonly List<Btn> femmeBtns = new List<Btn>(), playerBtns = new List<Btn>();
        FlowLayoutPanel slots; Btn install, uninstall, changeDir, prevBtn, nextBtn;
        System.Windows.Forms.Timer rotate;
        int yCounter, yFront, yBottom;

        Entry Cur { get { return entries[active]; } }

        public MainForm(Config cfg, Dictionary<string, Row> rows, List<Dictionary<string, object>> samples, byte[] u, byte[] c, byte[] p, Image gif, Icon icon)
        {
            this.cfg = cfg; this.rows = rows; this.samples = samples; tplUtoc = u; tplUcas = c; tplPak = p;
            Text = "Việt hoá Drunken Goddess Reflux"; if (icon != null) Icon = icon;
            AutoScaleMode = AutoScaleMode.None; FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.CenterScreen;
            ClientSize = new Size(Theme.S(1080), Theme.S(790)); BackColor = Theme.Ink; ForeColor = Theme.Text; Font = Theme.F(10f);
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint, true);
            DoubleBuffered = true;
            yCounter = Theme.S(334); yFront = Theme.S(412); yBottom = Theme.S(668);

            hostLabel = new Label { AutoSize = false, AutoEllipsis = true, TextAlign = ContentAlignment.TopRight, ForeColor = Theme.Muted, BackColor = Color.Transparent, Font = Theme.F(9f),
                Bounds = new Rectangle(Theme.S(520), Theme.S(18), Theme.S(410), Theme.S(40)) };
            changeDir = new Btn { Title = "Đổi thư mục", Ghost = true, Small = true, TitleFont = Theme.F(9f, FontStyle.Bold), Bounds = new Rectangle(Theme.S(940), Theme.S(18), Theme.S(110), Theme.S(32)) };
            changeDir.Click += delegate { PickGame(); };

            femme = new PictureBox { Image = gif, SizeMode = PictureBoxSizeMode.Zoom, BackColor = Theme.Room, Bounds = new Rectangle(Theme.S(48), Theme.S(74), Theme.S(274), Theme.S(260)) };
            var arch = new GraphicsPath(); int fw = femme.Width, fh = femme.Height;
            arch.AddArc(0, 0, fw, fw, 180, 180); arch.AddLine(fw, fw / 2, fw, fh); arch.AddLine(fw, fh, 0, fh); arch.CloseFigure();
            femme.Region = new Region(arch);

            bubble = new Bubble { Bounds = new Rectangle(Theme.S(342), Theme.S(84), Theme.S(704), Theme.S(226)) };
            prevBtn = new Btn { Title = "‹", Small = true, Light = true, TitleFont = Theme.F(13f, FontStyle.Bold), Bounds = new Rectangle(Theme.S(50), Theme.S(172), Theme.S(34), Theme.S(30)) };
            nextBtn = new Btn { Title = "›", Small = true, Light = true, TitleFont = Theme.F(13f, FontStyle.Bold), Bounds = new Rectangle(Theme.S(88), Theme.S(172), Theme.S(34), Theme.S(30)) };
            prevBtn.Click += delegate { Step(-1); }; nextBtn.Click += delegate { Step(1); };

            var nameLbl = MkLabel("TÊN CỦA BẠN (CHO “GỌI TÊN”)", Theme.F(8.5f, FontStyle.Bold), Theme.Brass, new Rectangle(0, yCounter + Theme.S(10), Theme.S(1080), Theme.S(18)), ContentAlignment.MiddleCenter);
            nameBox = new TextBox { BorderStyle = BorderStyle.None, BackColor = Color.FromArgb(22, 10, 25), ForeColor = Theme.Cream, Font = Theme.F(16f, FontStyle.Bold),
                TextAlign = HorizontalAlignment.Center, MaxLength = 24, Bounds = new Rectangle(Theme.S(350), yCounter + Theme.S(34), Theme.S(380), Theme.S(32)) };
            SetCue(nameBox, "Tên của bạn");
            nameBox.TextChanged += delegate { Cur.Ten = nameBox.Text; if (Cur.Ten.Trim().Length > 0 && !Named(Cur.Player)) Cur.Player = ToNamed(Cur.Player); Refresh2(false); };
            nameHint = MkLabel("", Theme.F(8.5f), Theme.Muted, new Rectangle(0, yCounter + Theme.S(80) - Theme.S(4), Theme.S(1080), Theme.S(18)), ContentAlignment.MiddleCenter);
            nameHint.Visible = false;

            MkLabel("FEMME XƯNG", Theme.F(9f, FontStyle.Bold), Theme.Brass, new Rectangle(Theme.S(44), yFront + Theme.S(28), Theme.S(140), Theme.S(20)), ContentAlignment.MiddleLeft);
            var femmes = cfg.Groups.First(gp => gp.Id == "femme").Presets;
            for (int i = 0; i < femmes.Count; i++)
            {
                var name = femmes[i]; var pr = cfg.ByName[name];
                var b = new Btn { Title = pr.Short, Hint = pr.Hint, Tag = name, Bounds = new Rectangle(Theme.S(196 + i * 170), yFront + Theme.S(16), Theme.S(160), Theme.S(56)) };
                b.Click += delegate { Cur.Femme = name; Refresh2(true); };
                femmeBtns.Add(b);
            }
            femmeDesc = MkLabel("", Theme.F(9f), Theme.Muted, new Rectangle(Theme.S(196), yFront + Theme.S(78), Theme.S(840), Theme.S(20)), ContentAlignment.MiddleLeft);
            MkLabel("FEMME GỌI BẠN", Theme.F(9f, FontStyle.Bold), Theme.Brass, new Rectangle(Theme.S(44), yFront + Theme.S(122), Theme.S(150), Theme.S(20)), ContentAlignment.MiddleLeft);
            var players = cfg.Groups.First(gp => gp.Id == "player").Presets;
            for (int i = 0; i < players.Count; i++)
            {
                var name = players[i]; var pr = cfg.ByName[name];
                var b = new Btn { Title = pr.Short, Hint = "", Tag = name, Bounds = new Rectangle(Theme.S(196 + (i % 4) * 212.5f), yFront + Theme.S(110 + (i / 4) * 58), Theme.S(202), Theme.S(52)) };
                b.Click += delegate { Cur.Player = name; if (Named(name)) nameBox.Focus(); Refresh2(true); };
                playerBtns.Add(b);
            }
            playerDesc = MkLabel("", Theme.F(9f), Theme.Muted, new Rectangle(Theme.S(196), yFront + Theme.S(226), Theme.S(840), Theme.S(20)), ContentAlignment.MiddleLeft);

            MkLabel("Các bản trong menu Ngôn ngữ", Theme.F(14f, FontStyle.Bold | FontStyle.Italic, "Palatino Linotype"), Theme.Blush, new Rectangle(Theme.S(44), yBottom + Theme.S(4), Theme.S(420), Theme.S(28)), ContentAlignment.MiddleLeft);
            MkLabel("Mỗi bản là một mục trong Cài đặt → Ngôn ngữ của game. Tối đa 8.", Theme.F(8.5f), Theme.Muted, new Rectangle(Theme.S(44), yBottom + Theme.S(30), Theme.S(560), Theme.S(18)), ContentAlignment.MiddleLeft);
            slots = new FlowLayoutPanel { BackColor = Color.Transparent, Bounds = new Rectangle(Theme.S(40), yBottom + Theme.S(52), Theme.S(660), Theme.S(72)), WrapContents = true, AutoScroll = false };
            install = new Btn { Title = "Cài vào game", Primary = true, TitleFont = Theme.F(13f, FontStyle.Bold), Bounds = new Rectangle(Theme.S(726), yBottom + Theme.S(10), Theme.S(200), Theme.S(54)) };
            uninstall = new Btn { Title = "Gỡ", Ghost = true, TitleFont = Theme.F(11f, FontStyle.Bold), Bounds = new Rectangle(Theme.S(936), yBottom + Theme.S(10), Theme.S(110), Theme.S(54)) };
            install.Click += delegate { Install(); }; uninstall.Click += delegate { Uninstall(); };
            status = MkLabel("", Theme.F(9f, FontStyle.Bold), Theme.Blush, new Rectangle(Theme.S(712), yBottom + Theme.S(72), Theme.S(336), Theme.S(48)), ContentAlignment.TopRight);

            bubble.Controls.Add(prevBtn); bubble.Controls.Add(nextBtn);
            Controls.AddRange(new Control[] { hostLabel, changeDir, femme, bubble, nameBox, slots, install, uninstall });
            Controls.AddRange(femmeBtns.ToArray()); Controls.AddRange(playerBtns.ToArray());

            rotate = new System.Windows.Forms.Timer { Interval = 7000 };
            rotate.Tick += delegate { if (!bubble.ClientRectangle.Contains(bubble.PointToClient(Cursor.Position))) Step(1); };
            rotate.Start();

            gamePath = Game.Saved() ?? Game.Find();
            ShowHost(); Refresh2(false);
        }

        Label MkLabel(string t, Font f, Color c, Rectangle b, ContentAlignment a)
        {
            var l = new Label { Text = t, Font = f, ForeColor = c, BackColor = Color.Transparent, AutoSize = false, Bounds = b, TextAlign = a, UseMnemonic = false };
            Controls.Add(l); return l;
        }

        [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern IntPtr SendMessage(IntPtr h, int msg, IntPtr w, string l);
        static void SetCue(TextBox t, string cue) { t.HandleCreated += delegate { SendMessage(t.Handle, 0x1501, (IntPtr)1, cue); }; }
        [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int attr, ref int v, int size);
        protected override void OnHandleCreated(EventArgs e)
        {
            base.OnHandleCreated(e);
            int on = 1; if (DwmSetWindowAttribute(Handle, 20, ref on, 4) != 0) DwmSetWindowAttribute(Handle, 19, ref on, 4);
        }

        // ---------- nền: phòng, khung vòm, quầy bar, mặt quầy ----------
        protected override void OnPaintBackground(PaintEventArgs e)
        {
            var g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias;
            var all = ClientRectangle;
            using (var br = new LinearGradientBrush(all, Theme.Room, Theme.Ink, 90f)) g.FillRectangle(br, all);
            using (var glow = new GraphicsPath())
            {
                glow.AddEllipse(-Theme.S(200), -Theme.S(320), Theme.S(900), Theme.S(620));
                using (var pb = new PathGradientBrush(glow) { CenterColor = Color.FromArgb(70, 214, 61, 127), SurroundColors = new[] { Color.FromArgb(0, 214, 61, 127) } }) g.FillPath(pb, glow);
            }
            using (var tf = Theme.F(22f, FontStyle.Bold | FontStyle.Italic, "Palatino Linotype"))
                TextRenderer.DrawText(g, "Việt hoá Drunken Goddess Reflux", tf, new Point(Theme.S(40), Theme.S(14)), Theme.Blush);
            using (var sf = Theme.F(8.5f, FontStyle.Bold))
                TextRenderer.DrawText(g, "BẢN DỊCH CỘNG ĐỒNG · CÓ CHỌN XƯNG HÔ", sf, new Point(Theme.S(44), Theme.S(52)), Theme.Muted);
            var fr = femme.Bounds; fr.Inflate(Theme.S(3), Theme.S(3)); fr.Height -= Theme.S(3);
            using (var arch = new GraphicsPath())
            {
                arch.AddArc(fr.X, fr.Y, fr.Width, fr.Width, 180, 180); arch.AddLine(fr.Right, fr.Y + fr.Width / 2, fr.Right, fr.Bottom);
                arch.AddLine(fr.X, fr.Bottom, fr.X, fr.Y + fr.Width / 2);
                using (var pen = new Pen(Color.FromArgb(150, Theme.Brass), Theme.S(3))) g.DrawPath(pen, arch);
            }
            var counter = new Rectangle(Theme.S(30), yCounter, Theme.S(1020), yFront - yCounter);
            using (var br = new LinearGradientBrush(counter, Color.FromArgb(58, 26, 53), Color.FromArgb(28, 12, 32), 90f)) g.FillRectangle(br, counter);
            using (var pen = new Pen(Theme.Brass, Theme.S(3))) g.DrawLine(pen, counter.X, counter.Y, counter.Right, counter.Y);
            using (var pen = new Pen(Color.FromArgb(240, 211, 159), 1)) g.DrawLine(pen, counter.X, counter.Y + Theme.S(2), counter.Right, counter.Y + Theme.S(2));
            var plate = nameBox.Bounds; plate.Inflate(Theme.S(14), Theme.S(9));
            using (var pp = Theme.Round(plate, Theme.S(10)))
            {
                using (var b = new SolidBrush(Color.FromArgb(22, 10, 25))) g.FillPath(b, pp);
                using (var pen = new Pen(nameBox.Focused ? Theme.Rose : Theme.BrassDim, 1.5f)) g.DrawPath(pen, pp);
            }
            var front = new Rectangle(Theme.S(30), yFront, Theme.S(1020), Theme.S(252));
            using (var fp = Theme.Round(new RectangleF(front.X, front.Y - Theme.S(20), front.Width, front.Height + Theme.S(20)), Theme.S(18)))
            using (var br = new LinearGradientBrush(front, Color.FromArgb(28, 12, 32), Color.FromArgb(21, 9, 24), 90f))
            {
                var clip = g.Clip; g.SetClip(front); g.FillPath(br, fp);
                using (var pen = new Pen(Color.FromArgb(36, 255, 211, 228))) g.DrawPath(pen, fp);
                g.Clip = clip;
            }
            using (var pen = new Pen(Color.FromArgb(36, 255, 211, 228)) { DashStyle = DashStyle.Dash })
                g.DrawLine(pen, Theme.S(44), yFront + Theme.S(102), Theme.S(1036), yFront + Theme.S(102));
        }

        // ---------- dữ liệu ----------
        string EntryLabel(Entry e)
        {
            var who = Named(e.Player) ? (e.Ten.Trim().Length > 0 ? e.Ten.Trim() : "Tên") + (e.Player.EndsWith("-D") ? " (Darling)" : "") : cfg.ByName[e.Player].Short;
            return "Tiếng Việt · " + cfg.ByName[e.Femme].Short + " / " + who;
        }
        Dictionary<string, string> Combo(Entry e) { return new Dictionary<string, string> { { "femme", e.Femme }, { "player", e.Player } }; }
        string V(Ctx c, string n) { try { return c.Value(n); } catch (KeyNotFoundException) { return "…"; } }

        void Step(int d) { sample = (sample + d + samples.Count) % samples.Count; ShowSample(); }
        void ShowSample()
        {
            var s = samples[sample]; var ctx = new Ctx(cfg, Combo(Cur), Cur.Ten.Trim().Length > 0 ? Cur.Ten.Trim() : "bạn");
            Row row; rows.TryGetValue((string)s["key"], out row);
            string line; try { line = ctx.Resolve(row ?? new Row()) ?? ""; } catch (KeyNotFoundException) { line = "…"; }
            var tone = (string)s["tone"];
            bubble.Tone = tone == "tan" ? "Tán tỉnh" : tone == "nghiem" ? "Nghiêm túc" : "Đùa vui";
            bubble.Line = line; bubble.Ja = (string)s["ja"]; bubble.Count = samples.Count; bubble.Index = sample; bubble.Invalidate();
        }

        void Refresh2(bool resetRotate)
        {
            var e = Cur;
            foreach (var b in femmeBtns) { b.Selected = (string)b.Tag == e.Femme; b.Invalidate(); }
            foreach (var b in playerBtns)
            {
                b.Selected = (string)b.Tag == e.Player;
                var c2 = new Ctx(cfg, new Dictionary<string, string> { { "femme", e.Femme }, { "player", (string)b.Tag } }, e.Ten.Trim().Length > 0 ? e.Ten.Trim() : "tên bạn");
                string g1 = V(c2, "goi"), y1 = V(c2, "yeu"); b.Hint = g1 == y1 ? "“" + g1 + "”" : "“" + g1 + "” · “" + y1 + "”"; b.Invalidate();
            }
            femmeDesc.Text = cfg.ByName[e.Femme].Desc;
            var ctx = new Ctx(cfg, Combo(e), e.Ten.Trim().Length > 0 ? e.Ten.Trim() : "tên bạn");
            string yeu = V(ctx, "yeu"), tan = V(ctx, "yeu_tan");
            var pd = cfg.ByName[e.Player].Desc; pd = string.IsNullOrEmpty(pd) ? "" : pd + " ";
            playerDesc.Text = pd + "Femme gọi bạn là “" + V(ctx, "goi") + "”, " + (yeu != tan ? "lúc đùa “" + yeu + "”, lúc tán tỉnh “" + tan + "”." : "thân mật thì “" + yeu + "”.");
            if (nameBox.Text != e.Ten) nameBox.Text = e.Ten;
            nameBox.ForeColor = Named(e.Player) ? Theme.Cream : Color.FromArgb(170, 150, 165);
            RenderSlots(); ShowSample();
            if (resetRotate) { rotate.Stop(); rotate.Start(); }
            Invalidate(new Rectangle(0, yCounter, ClientSize.Width, yFront - yCounter));
        }

        void RenderSlots()
        {
            slots.SuspendLayout(); slots.Controls.Clear();
            for (int i = 0; i < entries.Count; i++)
            {
                int idx = i;
                var c = new Chip { Num = (i + 1).ToString(), Label = EntryLabel(entries[i]).Replace("Tiếng Việt · ", ""), On = i == active, Removable = entries.Count > 1, Margin = new Padding(0, 0, Theme.S(8), Theme.S(4)) };
                c.Fit(); c.Click += delegate { active = idx; Refresh2(true); };
                c.Remove += delegate { entries.RemoveAt(idx); active = Math.Min(active, entries.Count - 1); Refresh2(true); };
                slots.Controls.Add(c);
            }
            if (entries.Count < ModBuilder.Slots.Length)
            {
                var add = new Btn { Title = "+  Thêm bản khác", Ghost = true, Small = true, TitleFont = Theme.F(9.5f, FontStyle.Bold), Size = new Size(Theme.S(150), Theme.S(34)), Margin = new Padding(0, 0, 0, Theme.S(4)) };
                add.Click += delegate { entries.Add(new Entry { Femme = Cur.Femme, Player = Cur.Player, Ten = Cur.Ten }); active = entries.Count - 1; Refresh2(true); };
                slots.Controls.Add(add);
            }
            slots.ResumeLayout();
        }

        void ShowHost()
        {
            var shown = gamePath == null ? "" : (gamePath.Length > 52 ? "…" + gamePath.Substring(gamePath.Length - 50) : gamePath);
            hostLabel.Text = gamePath != null ? "Đã tìm thấy game" + (Game.Installed(gamePath) ? " · đang có bản Việt hoá" : "") + "\n" + shown
                                              : "Chưa tìm thấy game\nBấm “Đổi thư mục” để chọn";
            hostLabel.ForeColor = gamePath != null ? Theme.Muted : Theme.Rose;
            install.Title = gamePath != null ? "Cài vào game" : "Chọn thư mục game"; install.Invalidate();
            uninstall.Enabled = gamePath != null && Game.Installed(gamePath);
        }

        public void Report(Exception ex) { try { Say("Có lỗi: " + ex.Message + " — chọn lại kiểu xưng hô hoặc mở lại trình cài.", true); } catch { } }
        void Say(string t, bool err) { status.ForeColor = err ? Color.FromArgb(255, 130, 130) : Theme.Blush; status.Text = t; }

        void PickGame()
        {
            using (var dlg = new FolderBrowserDialog { Description = "Chọn thư mục PUKEY_GODDESS_SHOT_TRICK (trong steamapps\\common)", ShowNewFolderButton = false })
            {
                if (gamePath != null) dlg.SelectedPath = gamePath;
                if (dlg.ShowDialog(this) != DialogResult.OK) return;
                var g = Game.FromPicked(dlg.SelectedPath);
                if (g == null) { Say("Thư mục này không phải thư mục game.", true); return; }
                gamePath = g; Game.Save(g); ShowHost(); Say("", false);
            }
        }

        void Install()
        {
            if (gamePath == null) { PickGame(); if (gamePath == null) return; }
            int bad = entries.FindIndex(x => Named(x.Player) && x.Ten.Trim().Length == 0);
            if (bad >= 0) { active = bad; Refresh2(false); nameBox.Focus(); Say("Bản " + (bad + 1) + " chọn “Gọi tên” nhưng chưa có tên.", true); return; }
            var menu = entries.Select((x, i) => new MenuItem { Slot = ModBuilder.Slots[i], Label = EntryLabel(x), Combo = Combo(x), Ten = x.Ten.Trim().Length > 0 ? x.Ten.Trim() : null }).ToList();
            install.Enabled = uninstall.Enabled = false; install.Title = "Đang rót…"; install.Invalidate(); Say("", false);
            var target = gamePath;
            var t = new Thread(() =>
            {
                string err = null;
                try { var files = ModBuilder.Build(tplUtoc, tplUcas, tplPak, cfg, rows, menu); Game.Write(target, files); }
                catch (UnauthorizedAccessException) { err = "Windows không cho ghi vào thư mục game. Đóng game rồi chạy lại bằng “Run as administrator”."; }
                catch (IOException ex) { err = "Không ghi được file (game đang mở?) " + ex.Message; }
                catch (Exception ex) { err = ex.Message; }
                BeginInvoke((Action)(() =>
                {
                    install.Enabled = true; ShowHost();
                    if (err != null) Say(err, true);
                    else Say("Xong, cạn ly thôi! Vào game → Cài đặt → Ngôn ngữ → chọn “" + menu[0].Label + "”" + (menu.Count > 1 ? " (hoặc bản khác)." : "."), false);
                }));
            }) { IsBackground = true };
            t.Start();
        }

        void Uninstall()
        {
            try { int n = Game.Remove(gamePath); ShowHost(); Say(n > 0 ? "Đã gỡ bản Việt hoá. Game trở về như cũ." : "Game chưa cài bản Việt hoá nào.", false); }
            catch (Exception ex) { Say(ex.Message, true); }
        }
    }

    // ---------- tìm và ghi vào thư mục game ----------
    static class Game
    {
        public const string Mod = "zzz_VietHoaXungHo_P", Dir = "PUKEY_GODDESS_SHOT_TRICK";
        static readonly string[] Exts = { ".pak", ".utoc", ".ucas" };
        static readonly string AppData = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "VietHoaPukey");
        public static string Paks(string g) { return Path.Combine(g, Dir, "Content", "Paks"); }
        public static string Mods(string g) { return Path.Combine(Paks(g), "~mods"); }
        static bool Is(string g) { return g != null && Directory.Exists(Paks(g)); }
        public static bool Installed(string g) { return File.Exists(Path.Combine(Mods(g), Mod + ".utoc")); }
        public static string Saved()
        {
            try { var f = Path.Combine(AppData, "game.txt"); if (!File.Exists(f)) return null; var g = File.ReadAllText(f).Trim(); return Is(g) ? g : null; } catch { return null; }
        }
        public static void Save(string g) { try { Directory.CreateDirectory(AppData); File.WriteAllText(Path.Combine(AppData, "game.txt"), g); } catch { } }
        public static string Find()
        {
            var libs = new List<string>();
            foreach (var key in new[] { @"HKEY_CURRENT_USER\Software\Valve\Steam", @"HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam", @"HKEY_LOCAL_MACHINE\SOFTWARE\Valve\Steam" })
                foreach (var name in new[] { "SteamPath", "InstallPath" })
                {
                    try { var v = Registry.GetValue(key, name, null) as string; if (!string.IsNullOrEmpty(v)) libs.Add(v.Replace('/', '\\')); } catch { }
                }
            libs.Add(@"C:\Program Files (x86)\Steam");
            foreach (var steam in libs.ToArray())
            {
                try
                {
                    var vdf = Path.Combine(steam, "steamapps", "libraryfolders.vdf"); if (!File.Exists(vdf)) continue;
                    foreach (Match m in Regex.Matches(File.ReadAllText(vdf), "\"path\"\\s+\"([^\"]+)\"")) libs.Add(m.Groups[1].Value.Replace(@"\\", @"\"));
                } catch { }
            }
            foreach (var lib in libs) { var g = Path.Combine(lib, "steamapps", "common", Dir); if (Is(g)) return g; }
            foreach (var d in DriveInfo.GetDrives())
            {
                if (d.DriveType != DriveType.Fixed) continue;
                foreach (var guess in new[] { @"SteamLibrary\steamapps\common", @"Steam\steamapps\common", @"Games\SteamLibrary\steamapps\common" })
                { var g = Path.Combine(d.RootDirectory.FullName, guess, Dir); if (Is(g)) return g; }
            }
            return null;
        }
        public static string FromPicked(string picked)
        {
            var cur = picked;
            for (int i = 0; i < 5 && cur != null; i++) { if (Is(cur)) return cur; cur = Path.GetDirectoryName(cur); }
            return null;
        }
        public static void Write(string g, byte[][] files)
        {
            var mods = Mods(g); Directory.CreateDirectory(mods); Remove(g);
            var names = new[] { ".utoc", ".ucas", ".pak" };
            for (int i = 0; i < 3; i++)
            {
                var dst = Path.Combine(mods, Mod + names[i]); var tmp = dst + ".tmp";
                File.WriteAllBytes(tmp, files[i]); if (File.Exists(dst)) File.Delete(dst); File.Move(tmp, dst);
            }
        }
        public static int Remove(string g)
        {
            int n = 0; foreach (var e in Exts) { var f = Path.Combine(Mods(g), Mod + e); if (File.Exists(f)) { File.Delete(f); n++; } }
            return n;
        }
    }

    static class Program
    {
        static byte[] Res(string name)
        {
            using (var s = Assembly.GetExecutingAssembly().GetManifestResourceStream(name))
            {
                if (s == null) return null;
                var ms = new MemoryStream();
                if (name.EndsWith(".gz")) using (var gz = new GZipStream(s, CompressionMode.Decompress)) gz.CopyTo(ms); else s.CopyTo(ms);
                return ms.ToArray();
            }
        }
        static string Str(object o) { return o as string; }

        static void LoadData(out Config cfg, out Dictionary<string, Row> rows, out List<Dictionary<string, object>> samples)
        {
            var js = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
            var root = (Dictionary<string, object>)js.DeserializeObject(Encoding.UTF8.GetString(Res("data.json.gz")));
            var c = (Dictionary<string, object>)root["cfg"]; cfg = new Config();
            foreach (Dictionary<string, object> g in (object[])c["groups"])
            {
                var gp = new Group { Id = Str(g["id"]), Ten = Str(g["ten"]) };
                foreach (var n in (object[])g["presets"]) gp.Presets.Add(Str(n)); cfg.Groups.Add(gp);
            }
            foreach (Dictionary<string, object> p in (object[])c["presets"])
            {
                var pr = new Preset { Name = Str(p["name"]), Group = Str(p["group"]), Parent = p["parent"] as string, Short = Str(p["short"]), Hint = Str(p["hint"]), Desc = Str(p["desc"]), TranhLap = p["tranh_lap"] is bool && (bool)p["tranh_lap"] };
                var tt = p["thay_tu"] as Dictionary<string, object>;
                if (tt != null) foreach (var kv in tt) pr.ThayTu.Add(new KeyValuePair<string, string>(kv.Key, Str(kv.Value)));
                cfg.Index[Config.Norm(pr.Name)] = pr; cfg.ByName[pr.Name] = pr;
            }
            foreach (object[] r in (object[])c["varRules"])
            {
                var vr = new VarRule { Terms = ((object[])r[0]).Select(Str).ToList(), Vars = new Dictionary<string, string>() };
                foreach (var kv in (Dictionary<string, object>)r[1]) vr.Vars[kv.Key] = Str(kv.Value);
                cfg.VarRules.Add(vr);
            }
            rows = new Dictionary<string, Row>();
            foreach (var kv in (Dictionary<string, object>)root["rows"])
            {
                var o = (Dictionary<string, object>)kv.Value; var row = new Row();
                object v; if (o.TryGetValue("vi", out v)) row.Vi = Str(v); if (o.TryGetValue("who", out v)) row.Who = Str(v);
                if (o.TryGetValue("rules", out v)) foreach (object[] pr in (object[])v) row.Rules.Add(new KeyValuePair<string, string>(Str(pr[0]), Str(pr[1])));
                rows[kv.Key] = row;
            }
            samples = ((object[])root["samples"]).Cast<Dictionary<string, object>>().ToList();
        }

        [DllImport("user32.dll")] static extern bool SetProcessDPIAware();

        [STAThread]
        static int Main(string[] args)
        {
            try
            {
                Config cfg; Dictionary<string, Row> rows; List<Dictionary<string, object>> samples;
                LoadData(out cfg, out rows, out samples);
                byte[] u = Res("tpl.utoc"), c = Res("tpl.ucas.gz"), p = Res("tpl.pak");
                if (args.Length >= 2 && args[0] == "--test-all")   // kiểm thử: mọi tổ hợp × mọi câu, có/không có tên
                {
                    var log = new StringBuilder(); int bad = 0;
                    var fem = cfg.Groups.First(x => x.Id == "femme").Presets; var pla = cfg.Groups.First(x => x.Id == "player").Presets;
                    foreach (var f in fem) foreach (var pl in pla) foreach (var ten in new[] { null, "", "bạn", "Lynx" })
                    {
                        Ctx ctx;
                        try { ctx = new Ctx(cfg, new Dictionary<string, string> { { "femme", f }, { "player", pl } }, ten); }
                        catch (Exception ex) { log.AppendLine("CTX " + f + "+" + pl + " ten=" + ten + ": " + ex.Message); bad++; continue; }
                        foreach (var kv in rows)
                            try { ctx.Resolve(kv.Value); }
                            catch (Exception ex) { if (string.IsNullOrEmpty(ten) && ex.Message == "Thiếu biến ten") continue; if (bad++ < 60) log.AppendLine(f + "+" + pl + " ten=" + (ten ?? "null") + " [" + kv.Key + "]: " + ex.Message); }
                    }
                    log.AppendLine("loi: " + bad); File.WriteAllText(args[1], log.ToString(), Encoding.UTF8); return 0;
                }
                if (args.Length >= 3 && args[0] == "--test-build")   // kiểm thử: dựng mod theo menu.json rồi ghi ra thư mục
                {
                    var js = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
                    var root = (Dictionary<string, object>)js.DeserializeObject(File.ReadAllText(args[1], Encoding.UTF8));
                    var menu = new List<MenuItem>();
                    foreach (Dictionary<string, object> m in (object[])root["menu"])
                    {
                        var combo = ((Dictionary<string, object>)m["combo"]).ToDictionary(kv => kv.Key, kv => Str(kv.Value));
                        menu.Add(new MenuItem { Slot = Str(m["slot"]), Label = Str(m["label"]), Ten = m["ten"] as string, Combo = combo });
                    }
                    var files = ModBuilder.Build(u, c, p, cfg, rows, menu);
                    Directory.CreateDirectory(args[2]);
                    File.WriteAllBytes(Path.Combine(args[2], "out.utoc"), files[0]); File.WriteAllBytes(Path.Combine(args[2], "out.ucas"), files[1]);
                    return 0;
                }
                SetProcessDPIAware();
                using (var gr = Graphics.FromHwnd(IntPtr.Zero)) Theme.Scale = gr.DpiX / 96f;
                Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
                Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
                Image gif = null; var gb = Res("femme.gif"); if (gb != null) gif = Image.FromStream(new MemoryStream(gb));
                Icon icon = null; try { icon = Icon.ExtractAssociatedIcon(Assembly.GetExecutingAssembly().Location); } catch { }
                var form = new MainForm(cfg, rows, samples, u, c, p, gif, icon);
                if (args.Length >= 2 && args[0] == "--chup")   // kiểm thử: chụp giao diện ra ảnh
                {
                    if (args.Length >= 3) form.Shown += delegate { };
                    form.Show(); Application.DoEvents();
                    if (args.Length >= 3) { var tb = form.Controls.OfType<TextBox>().First(); tb.Text = args[2]; Application.DoEvents(); }
                    Thread.Sleep(300); Application.DoEvents();
                    form.TopMost = true; form.Activate(); Application.DoEvents(); Thread.Sleep(500); Application.DoEvents();
                    var b = form.Bounds;   // chụp đúng điểm ảnh trên màn hình (gồm vùng vòm, thứ tự lớp, thanh tiêu đề)
                    using (var bmp = new Bitmap(b.Width, b.Height)) { using (var gg = Graphics.FromImage(bmp)) gg.CopyFromScreen(b.Location, Point.Empty, b.Size); bmp.Save(args[1]); }
                    return 0;
                }
                // lỗi trong lúc dùng: báo trong cửa sổ, không văng chương trình
                Application.ThreadException += (s2, ev) => form.Report(ev.Exception);
                Application.Run(form);
                return 0;
            }
            catch (Exception e)
            {
                MessageBox.Show("Trình cài gặp lỗi:\n" + e.Message, "Việt hoá Drunken Goddess Reflux", MessageBoxButtons.OK, MessageBoxIcon.Error);
                return 1;
            }
        }
    }
}
