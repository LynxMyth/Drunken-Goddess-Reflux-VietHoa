// Lõi Việt hoá PUKEY (C#): chọn câu theo preset + đóng gói mod IoStore.
// Phải cho ra file y hệt bản Python (scripts/preset.py, scripts/iostore_patch.py) và bản web (web/src/engine.js).
// C# 5 (csc của .NET Framework 4), không dùng thư viện ngoài.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.RegularExpressions;

namespace VietHoa
{
    // ---------------- BLAKE3 (chỉ băm) ----------------
    static class Blake3
    {
        static readonly uint[] IV = { 0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19 };
        static readonly int[] PERM = { 2, 6, 3, 10, 7, 0, 4, 13, 1, 11, 12, 5, 9, 14, 15, 8 };
        const uint CHUNK_START = 1, CHUNK_END = 2, PARENT = 4, ROOT = 8;

        static uint Rotr(uint x, int n) { return (x >> n) | (x << (32 - n)); }
        static void G(uint[] s, int a, int b, int c, int d, uint x, uint y)
        {
            s[a] = s[a] + s[b] + x; s[d] = Rotr(s[d] ^ s[a], 16);
            s[c] = s[c] + s[d]; s[b] = Rotr(s[b] ^ s[c], 12);
            s[a] = s[a] + s[b] + y; s[d] = Rotr(s[d] ^ s[a], 8);
            s[c] = s[c] + s[d]; s[b] = Rotr(s[b] ^ s[c], 7);
        }
        static uint[] Compress(uint[] cv, uint[] block, ulong counter, uint blen, uint flags)
        {
            var m = (uint[])block.Clone();
            var s = new uint[16];
            Array.Copy(cv, s, 8); s[8] = IV[0]; s[9] = IV[1]; s[10] = IV[2]; s[11] = IV[3];
            s[12] = (uint)counter; s[13] = (uint)(counter >> 32); s[14] = blen; s[15] = flags;
            var t = new uint[16];
            for (int r = 0; r < 7; r++)
            {
                G(s, 0, 4, 8, 12, m[0], m[1]); G(s, 1, 5, 9, 13, m[2], m[3]); G(s, 2, 6, 10, 14, m[4], m[5]); G(s, 3, 7, 11, 15, m[6], m[7]);
                G(s, 0, 5, 10, 15, m[8], m[9]); G(s, 1, 6, 11, 12, m[10], m[11]); G(s, 2, 7, 8, 13, m[12], m[13]); G(s, 3, 4, 9, 14, m[14], m[15]);
                if (r < 6) { for (int i = 0; i < 16; i++) t[i] = m[PERM[i]]; var x = m; m = t; t = x; }
            }
            var o = new uint[8];
            for (int i = 0; i < 8; i++) o[i] = s[i] ^ s[i + 8];
            return o;
        }
        static uint[] Words(byte[] d, int off, int len)
        {
            var tmp = new byte[64]; if (len > 0) Buffer.BlockCopy(d, off, tmp, 0, len);
            var w = new uint[16]; for (int i = 0; i < 16; i++) w[i] = BitConverter.ToUInt32(tmp, i * 4);
            return w;
        }
        static uint[] ChunkCV(byte[] d, int start, int end, ulong counter, bool root)
        {
            var cv = IV; int n = Math.Max(1, (end - start + 63) / 64);
            for (int i = 0; i < n; i++)
            {
                int off = start + i * 64, len = Math.Max(0, Math.Min(64, end - off));
                uint flags = (i == 0 ? CHUNK_START : 0) | (i == n - 1 ? CHUNK_END : 0);
                if (root && i == n - 1) flags |= ROOT;
                cv = Compress(cv, Words(d, off, len), counter, (uint)len, flags);
            }
            return cv;
        }
        static uint[] Parent(uint[] l, uint[] r, uint flags)
        {
            var b = new uint[16]; Array.Copy(l, 0, b, 0, 8); Array.Copy(r, 0, b, 8, 8);
            return Compress(IV, b, 0, 64, PARENT | flags);
        }
        public static byte[] Hash(byte[] d)
        {
            int n = Math.Max(1, (d.Length + 1023) / 1024);
            uint[] cv;
            if (n == 1) cv = ChunkCV(d, 0, d.Length, 0, true);
            else
            {
                var stack = new Stack<uint[]>();
                for (int idx = 0; idx < n - 1; idx++)
                {
                    var c = ChunkCV(d, idx * 1024, idx * 1024 + 1024, (ulong)idx, false); int total = idx + 1;
                    while ((total & 1) == 0) { c = Parent(stack.Pop(), c, 0); total >>= 1; }
                    stack.Push(c);
                }
                cv = ChunkCV(d, (n - 1) * 1024, d.Length, (ulong)(n - 1), false);
                while (stack.Count > 0) { var l = stack.Pop(); cv = Parent(l, cv, stack.Count > 0 ? 0 : ROOT); }
            }
            var o = new byte[32]; for (int i = 0; i < 8; i++) BitConverter.GetBytes(cv[i]).CopyTo(o, i * 4);
            return o;
        }
    }

    // ---------------- container IoStore (không nén) ----------------
    class Container
    {
        const int BLOCK = 65536;
        public byte[] Header; public List<byte[]> Ids = new List<byte[]>(); public byte[] DirIndex; public List<byte[]> Chunks = new List<byte[]>();

        static long Uint(byte[] b, int off, int n, bool big)
        {
            long v = 0;
            for (int i = 0; i < n; i++) v = (v << 8) | b[off + (big ? i : n - 1 - i)];
            return v;
        }
        static byte[] UintBytes(long v, int n, bool big)
        {
            var b = new byte[n];
            for (int i = 0; i < n; i++) b[big ? n - 1 - i : i] = (byte)((v >> (8 * i)) & 0xFF);
            return b;
        }
        public static Container Read(byte[] utoc, byte[] ucas)
        {
            var c = new Container();
            int hs = BitConverter.ToInt32(utoc, 20), n = BitConverter.ToInt32(utoc, 24), nb = BitConverter.ToInt32(utoc, 28);
            int bes = BitConverter.ToInt32(utoc, 32), cmnc = BitConverter.ToInt32(utoc, 36), bsz = BitConverter.ToInt32(utoc, 44), dsz = BitConverter.ToInt32(utoc, 48);
            if (hs != 144 || bes != 12 || cmnc != 0 || bsz != BLOCK || (utoc[80] & 2) != 0) throw new Exception("Container không hỗ trợ");
            c.Header = utoc.Take(144).ToArray();
            int o = 144;
            for (int i = 0; i < n; i++) c.Ids.Add(utoc.Skip(o + 12 * i).Take(12).ToArray()); o += 12 * n;
            var offlen = new List<long[]>();
            for (int i = 0; i < n; i++) offlen.Add(new[] { Uint(utoc, o + 10 * i, 5, true), Uint(utoc, o + 10 * i + 5, 5, true) }); o += 10 * n;
            var blocks = new List<long[]>();
            for (int i = 0; i < nb; i++) blocks.Add(new[] { Uint(utoc, o + 12 * i, 5, false), Uint(utoc, o + 12 * i + 5, 3, false) }); o += 12 * nb;
            c.DirIndex = utoc.Skip(o).Take(dsz).ToArray();
            foreach (var ol in offlen)
            {
                var data = new byte[ol[1]]; long got = 0; int b = (int)(ol[0] / BLOCK);
                while (got < ol[1]) { var bl = blocks[b++]; int take = (int)Math.Min(bl[1], ol[1] - got); Buffer.BlockCopy(ucas, (int)bl[0], data, (int)got, take); got += take; }
                c.Chunks.Add(data);
            }
            return c;
        }
        public void Write(out byte[] utoc, out byte[] ucas)
        {
            var offlen = new MemoryStream(); var blocks = new MemoryStream(); var u = new MemoryStream(); var metas = new MemoryStream();
            long logical = 0; int nblocks = 0;
            foreach (var data in Chunks)
            {
                offlen.Write(UintBytes(logical, 5, true), 0, 5); offlen.Write(UintBytes(data.Length, 5, true), 0, 5);
                for (int i = 0; i < Math.Max(data.Length, 1); i += BLOCK)
                {
                    int len = Math.Min(BLOCK, data.Length - i); if (len < 0) len = 0;
                    blocks.Write(UintBytes(u.Length, 5, false), 0, 5); blocks.Write(UintBytes(len, 3, false), 0, 3);
                    blocks.Write(UintBytes(len, 3, false), 0, 3); blocks.WriteByte(0);
                    u.Write(data, i, len); nblocks++;
                }
                logical += (long)((Math.Max(data.Length, 1) + BLOCK - 1) / BLOCK) * BLOCK;
                metas.Write(Blake3.Hash(data), 0, 20); metas.Write(new byte[4], 0, 4);
            }
            var h = (byte[])Header.Clone(); BitConverter.GetBytes(nblocks).CopyTo(h, 28);
            var t = new MemoryStream();
            t.Write(h, 0, h.Length); foreach (var id in Ids) t.Write(id, 0, 12);
            offlen.WriteTo(t); blocks.WriteTo(t); t.Write(DirIndex, 0, DirIndex.Length); metas.WriteTo(t);
            utoc = t.ToArray(); ucas = u.ToArray();
        }
    }

    // ---------------- dữ liệu chữ (DA_LocalizeTextData) ----------------
    class LocEntry { public ushort H; public string Key; public List<string> Texts; }
    class LocData
    {
        public ushort H0; public List<string> Cultures = new List<string>(); public List<LocEntry> Entries = new List<LocEntry>(); public byte[] Tail;
        static readonly Encoding Latin1 = Encoding.GetEncoding(28591);

        public static LocData Parse(byte[] b, int start)
        {
            int o = start; var d = new LocData();
            Func<int> i32 = () => { int v = BitConverter.ToInt32(b, o); o += 4; return v; };
            Func<ushort> u16 = () => { ushort v = BitConverter.ToUInt16(b, o); o += 2; return v; };
            Func<string> fstr = () =>
            {
                int n = i32();
                if (n == 0) return null;
                if (n > 0) { var s = Latin1.GetString(b, o, n - 1); o += n; return s; }
                var u = Encoding.Unicode.GetString(b, o, 2 * (-n - 1)); o += -2 * n; return u;
            };
            d.H0 = u16();
            for (int i = i32(); i > 0; i--) d.Cultures.Add(fstr());
            for (int k = i32(); k > 0; k--)
            {
                var e = new LocEntry { H = u16(), Key = fstr(), Texts = new List<string>() };
                for (int i = i32(); i > 0; i--) e.Texts.Add(fstr());
                d.Entries.Add(e);
            }
            d.Tail = new byte[b.Length - o]; Buffer.BlockCopy(b, o, d.Tail, 0, d.Tail.Length);
            return d;
        }
        static void FStr(BinaryWriter w, string s)
        {
            if (s == null) { w.Write(0); return; }
            bool ascii = s.All(ch => ch <= 127);
            if (ascii) { w.Write(s.Length + 1); foreach (var ch in s) w.Write((byte)ch); w.Write((byte)0); }
            else { w.Write(-(s.Length + 1)); foreach (var ch in s) w.Write((ushort)ch); w.Write((ushort)0); }
        }
        public byte[] Build()
        {
            var ms = new MemoryStream(); var w = new BinaryWriter(ms);
            w.Write(H0); w.Write(Cultures.Count); foreach (var c in Cultures) FStr(w, c);
            w.Write(Entries.Count);
            foreach (var e in Entries) { w.Write(e.H); FStr(w, e.Key); w.Write(e.Texts.Count); foreach (var t in e.Texts) FStr(w, t); }
            w.Write(Tail); w.Flush(); return ms.ToArray();
        }
    }

    // ---------------- preset ----------------
    class Preset { public string Name, Group, Parent, Short, Hint, Desc; public bool TranhLap; public List<KeyValuePair<string, string>> ThayTu = new List<KeyValuePair<string, string>>(); }
    class VarRule { public List<string> Terms; public Dictionary<string, string> Vars; }
    class Row { public string Vi = "", Who = ""; public List<KeyValuePair<string, string>> Rules = new List<KeyValuePair<string, string>>(); }
    class Group { public string Id, Ten; public List<string> Presets = new List<string>(); }

    class Config
    {
        public List<Group> Groups = new List<Group>();
        public Dictionary<string, Preset> Index = new Dictionary<string, Preset>();   // norm(name) -> preset
        public Dictionary<string, Preset> ByName = new Dictionary<string, Preset>();
        public List<VarRule> VarRules = new List<VarRule>();

        public static string Norm(string s) { return Regex.Replace(s.Normalize(NormalizationForm.FormC), @"\s+", "").ToLowerInvariant(); }

        public List<string> Chain(string name)
        {
            var o = new List<string>(); Preset cur; Index.TryGetValue(Norm(name), out cur);
            while (cur != null && !o.Contains(cur.Name) && o.Count < 10) { o.Add(cur.Name); Preset nx = null; if (cur.Parent != null) Index.TryGetValue(cur.Parent, out nx); cur = nx; }
            return o;
        }
    }

    class Ctx
    {
        static readonly Regex TOKEN = new Regex(@"\{\{\s*([^{}\s]+)\s*\}\}");
        const string W = @"[\p{L}\p{N}_]";
        readonly Config cfg;
        readonly Dictionary<string, Tuple<string, int, bool>> depth = new Dictionary<string, Tuple<string, int, bool>>();
        readonly List<KeyValuePair<string, List<KeyValuePair<string, string>>>> thay = new List<KeyValuePair<string, List<KeyValuePair<string, string>>>>();
        public readonly Dictionary<string, string> Vars = new Dictionary<string, string>();
        readonly Ctx fb; readonly string ten;

        public Ctx(Config cfg, Dictionary<string, string> combo, string ten) : this(cfg, combo, ten, false) { }
        Ctx(Config cfg, Dictionary<string, string> combo, string ten, bool building)
        {
            this.cfg = cfg; this.ten = ten;
            foreach (var kv in combo)
            {
                var ch = cfg.Chain(kv.Value);
                for (int d = 0; d < ch.Count; d++) depth[Config.Norm(ch[d])] = Tuple.Create(kv.Key, d, ch.Count > 1);
                foreach (var n in ch) { var p = cfg.Index[Config.Norm(n)]; if (p.ThayTu.Count > 0) thay.Add(new KeyValuePair<string, List<KeyValuePair<string, string>>>(Config.Norm(n), p.ThayTu)); }
            }
            var names = new List<string>();
            foreach (var r in cfg.VarRules) foreach (var k in r.Vars.Keys) if (!names.Contains(k)) names.Add(k);
            foreach (var name in names)
            {
                int[] best = null; string val = null;
                foreach (var r in cfg.VarRules)
                {
                    if (!r.Vars.ContainsKey(name)) continue;
                    var s = Score(r.Terms);
                    if (s != null && (best == null || Cmp(s, best) > 0)) { best = s; val = r.Vars[name]; }
                }
                if (best != null) Vars[name] = val;
            }
            if (!string.IsNullOrEmpty(ten)) Vars["ten"] = ten;
            if (!building)
                foreach (var kv in combo)
                {
                    Preset p; cfg.Index.TryGetValue(Config.Norm(kv.Value), out p);
                    if (p != null && p.TranhLap && p.Parent != null)
                    {
                        var alt = new Dictionary<string, string>(combo); alt[kv.Key] = cfg.Index[p.Parent].Name;
                        fb = new Ctx(cfg, alt, ten, true);
                    }
                }
        }
        static int Cmp(int[] a, int[] b) { for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return a[i] > b[i] ? 1 : -1; return 0; }
        int[] Score(List<string> terms)
        {
            if (terms.Count == 0) return null;
            var groups = new HashSet<string>(); int direct = 0;
            foreach (var t in terms)
            {
                Tuple<string, int, bool> d; if (!depth.TryGetValue(t, out d)) return null;
                if (!groups.Add(d.Item1)) return null;
                if (d.Item2 == 0 && d.Item3) direct++;
            }
            return new[] { direct, terms.Count };
        }
        public static List<List<string>> ParseRule(string key)
        {
            return key.Split('|').Select(alt => alt.Split('+').Where(t => t.Trim().Length > 0).Select(Config.Norm).ToList()).ToList();
        }
        public KeyValuePair<string, string> Pick(Row row)
        {
            int[] best = null; string text = null, rule = null;
            foreach (var kv in row.Rules)
                foreach (var alt in ParseRule(kv.Key))
                {
                    var s = Score(alt);
                    if (s != null && (best == null || Cmp(s, best) > 0)) { best = s; text = kv.Value; rule = kv.Key; }
                }
            return best != null ? new KeyValuePair<string, string>(text, rule) : new KeyValuePair<string, string>(row.Vi ?? "", null);
        }
        static string Cap(string v) { return v.Length == 0 ? v : char.ToUpper(v[0]) + v.Substring(1); }
        public string Value(string name, int dep = 0)
        {
            var low = name.ToLowerInvariant(); string v;
            if (!Vars.TryGetValue(low, out v)) throw new KeyNotFoundException("Thiếu biến " + name);
            v = dep < 5 ? Expand(v, dep + 1) : v;
            return char.IsUpper(name[0]) ? Cap(v) : v;
        }
        public string Expand(string text, int dep = 0)
        {
            if (dep > 0 || fb == null) return TOKEN.Replace(text, m => Value(m.Groups[1].Value, dep));
            var sb = new StringBuilder(); int pos = 0;
            foreach (Match m in TOKEN.Matches(text))
            {
                sb.Append(text, pos, m.Index - pos); pos = m.Index + m.Length;
                var v = Value(m.Groups[1].Value);
                if (v.Length > 0 && !string.IsNullOrEmpty(ten) && string.Equals(v, ten, StringComparison.OrdinalIgnoreCase) && Regex.IsMatch(sb.ToString(), "(?<!" + W + ")" + Regex.Escape(v) + "(?!" + W + ")", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant))
                    try { v = fb.Value(m.Groups[1].Value); } catch (KeyNotFoundException) { }
                sb.Append(v);
            }
            sb.Append(text, pos, text.Length - pos);
            return sb.ToString();
        }
        public string Resolve(Row row)
        {
            var pr = Pick(row); var text = pr.Key;
            if (text.Trim().Length == 0) return null;
            text = text.Replace("\r\n", "\n");
            var who = (row.Who ?? "").Trim().ToLowerInvariant();
            if (thay.Count > 0 && (who.Length == 0 || who.Contains("femme")))
            {
                var direct = new HashSet<string>(pr.Value != null ? ParseRule(pr.Value).SelectMany(a => a) : Enumerable.Empty<string>());
                foreach (var t in thay)
                {
                    if (direct.Contains(t.Key)) continue;
                    foreach (var ab in t.Value) text = Regex.Replace(text, "(?<!" + W + ")" + Regex.Escape(ab.Key) + "(?!" + W + ")", ab.Value);
                }
            }
            return Expand(text);
        }
    }

    // ---------------- đóng gói mod ----------------
    class MenuItem { public string Slot, Label, Ten; public Dictionary<string, string> Combo; }

    static class ModBuilder
    {
        public static readonly string[] Slots = { "fr", "de", "it", "es", "es-419", "pt-br", "pl", "ru" };
        public static readonly Dictionary<string, string> LngKey = new Dictionary<string, string> {
            { "en", "SYS_05BTN_LNG_000" }, { "ja", "SYS_05BTN_LNG_010" }, { "zh-hans", "SYS_05BTN_LNG_020" }, { "zh-hant", "SYS_05BTN_LNG_030" },
            { "ko", "SYS_05BTN_LNG_040" }, { "ru", "SYS_05BTN_LNG_050" }, { "fr", "SYS_05BTN_LNG_060" }, { "de", "SYS_05BTN_LNG_070" },
            { "es", "SYS_05BTN_LNG_080" }, { "es-419", "SYS_05BTN_LNG_090" }, { "it", "SYS_05BTN_LNG_100" }, { "pt-br", "SYS_05BTN_LNG_110" },
            { "pl", "SYS_05BTN_LNG_120" }, { "tr", "SYS_05BTN_LNG_130" }, { "th", "SYS_05BTN_LNG_140" } };

        // trả về (utoc, ucas, pak)
        public static byte[][] Build(byte[] tplUtoc, byte[] tplUcas, byte[] tplPak, Config cfg, Dictionary<string, Row> rows, List<MenuItem> menu)
        {
            var c = Container.Read(tplUtoc, tplUcas);
            var ctxs = menu.Select(m => new Ctx(cfg, m.Combo, m.Ten)).ToList();
            var empty = new Row();
            for (int i = 0; i < c.Chunks.Count; i++)
            {
                if (c.Ids[i][11] != 1) continue;
                var chunk = c.Chunks[i];
                int hsize = BitConverter.ToInt32(chunk, 4), sizePos = BitConverter.ToInt32(chunk, 32) + 8;
                var d = LocData.Parse(chunk, hsize);
                var C = d.Cultures.Select(x => x.ToLowerInvariant()).ToList();
                foreach (var e in d.Entries)
                {
                    Row row; if (!rows.TryGetValue(e.Key, out row)) row = empty;
                    var en = e.Texts[C.IndexOf("en")];
                    for (int k = 0; k < menu.Count; k++)
                    {
                        var t = ctxs[k].Resolve(row);
                        e.Texts[C.IndexOf(menu[k].Slot)] = t ?? en;
                        if (e.Key == LngKey[menu[k].Slot]) e.Texts = e.Texts.Select(_ => menu[k].Label).ToList();
                    }
                }
                var exp = d.Build();
                var h = new byte[hsize]; Buffer.BlockCopy(chunk, 0, h, 0, hsize);
                BitConverter.GetBytes((long)(exp.Length - 4)).CopyTo(h, sizePos);
                var nc = new byte[hsize + exp.Length]; Buffer.BlockCopy(h, 0, nc, 0, hsize); Buffer.BlockCopy(exp, 0, nc, hsize, exp.Length);
                c.Chunks[i] = nc;
            }
            byte[] utoc, ucas; c.Write(out utoc, out ucas);
            return new[] { utoc, ucas, tplPak };
        }
    }
}
