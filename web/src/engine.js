// Lõi Việt hoá PUKEY: chọn câu theo preset + đóng gói mod IoStore ngay trong trình duyệt.
// Phải cho ra file y hệt bản Python (scripts/preset.py, scripts/iostore_patch.py).
(function (root) {
  'use strict';

  // ---------- BLAKE3 (chỉ cần băm, không cần khoá) ----------
  const IV = new Uint32Array([0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]);
  const PERM = [2, 6, 3, 10, 7, 0, 4, 13, 1, 11, 12, 5, 9, 14, 15, 8];
  const CHUNK_START = 1, CHUNK_END = 2, PARENT = 4, ROOT = 8;
  const S = new Uint32Array(16), M = new Uint32Array(16), T = new Uint32Array(16);
  function G(a, b, c, d, x, y) {
    S[a] = S[a] + S[b] + x; S[d] = S[d] ^ S[a]; S[d] = (S[d] >>> 16) | (S[d] << 16);
    S[c] = S[c] + S[d]; S[b] = S[b] ^ S[c]; S[b] = (S[b] >>> 12) | (S[b] << 20);
    S[a] = S[a] + S[b] + y; S[d] = S[d] ^ S[a]; S[d] = (S[d] >>> 8) | (S[d] << 24);
    S[c] = S[c] + S[d]; S[b] = S[b] ^ S[c]; S[b] = (S[b] >>> 7) | (S[b] << 25);
  }
  function compress(cv, block, counter, blen, flags) {
    for (let i = 0; i < 16; i++) M[i] = block[i];
    for (let i = 0; i < 8; i++) S[i] = cv[i];
    S[8] = IV[0]; S[9] = IV[1]; S[10] = IV[2]; S[11] = IV[3];
    S[12] = counter % 0x100000000; S[13] = Math.floor(counter / 0x100000000); S[14] = blen; S[15] = flags;
    for (let r = 0; r < 7; r++) {
      G(0, 4, 8, 12, M[0], M[1]); G(1, 5, 9, 13, M[2], M[3]); G(2, 6, 10, 14, M[4], M[5]); G(3, 7, 11, 15, M[6], M[7]);
      G(0, 5, 10, 15, M[8], M[9]); G(1, 6, 11, 12, M[10], M[11]); G(2, 7, 8, 13, M[12], M[13]); G(3, 4, 9, 14, M[14], M[15]);
      if (r < 6) { for (let i = 0; i < 16; i++) T[i] = M[PERM[i]]; M.set(T); }
    }
    const out = new Uint32Array(8);
    for (let i = 0; i < 8; i++) out[i] = S[i] ^ S[i + 8];
    return out;
  }
  function words(bytes, off, len) {
    const w = new Uint32Array(16), tmp = new Uint8Array(64);
    tmp.set(bytes.subarray(off, off + len));
    const dv = new DataView(tmp.buffer);
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(i * 4, true);
    return w;
  }
  function chunkCV(data, start, end, counter, root) {
    let cv = IV;
    const n = Math.max(1, Math.ceil((end - start) / 64));
    for (let i = 0; i < n; i++) {
      const off = start + i * 64, len = Math.min(64, end - off);
      let flags = (i === 0 ? CHUNK_START : 0) | (i === n - 1 ? CHUNK_END : 0);
      if (root && i === n - 1) flags |= ROOT;
      cv = compress(cv, words(data, off, Math.max(0, len)), counter, Math.max(0, len), flags);
    }
    return cv;
  }
  function parentCV(l, r, flags) {
    const b = new Uint32Array(16); b.set(l, 0); b.set(r, 8);
    return compress(IV, b, 0, 64, PARENT | flags);
  }
  function blake3(data) {
    const nChunks = Math.max(1, Math.ceil(data.length / 1024));
    let cv;
    if (nChunks === 1) cv = chunkCV(data, 0, data.length, 0, true);
    else {
      const stack = [];
      for (let idx = 0; idx < nChunks - 1; idx++) {
        let c = chunkCV(data, idx * 1024, idx * 1024 + 1024, idx, false), total = idx + 1;
        while ((total & 1) === 0) { c = parentCV(stack.pop(), c, 0); total >>= 1; }
        stack.push(c);
      }
      cv = chunkCV(data, (nChunks - 1) * 1024, data.length, nChunks - 1, false);
      while (stack.length) { const l = stack.pop(); cv = parentCV(l, cv, stack.length ? 0 : ROOT); }
    }
    const out = new Uint8Array(32), dv = new DataView(out.buffer);
    for (let i = 0; i < 8; i++) dv.setUint32(i * 4, cv[i], true);
    return out;
  }

  // ---------- tiện ích byte ----------
  function concat(parts) {
    let n = 0; for (const p of parts) n += p.length;
    const out = new Uint8Array(n); let o = 0;
    for (const p of parts) { out.set(p, o); o += p.length; }
    return out;
  }
  function uintBytes(v, n, big) {
    const b = new Uint8Array(n);
    for (let i = 0; i < n; i++) { const byte = Math.floor(v / 2 ** (8 * i)) % 256; b[big ? n - 1 - i : i] = byte; }
    return b;
  }
  function readUint(b, off, n, big) {
    let v = 0;
    for (let i = 0; i < n; i++) v += b[off + (big ? i : n - 1 - i)] * 2 ** (8 * (n - 1 - i));
    return v;
  }

  // ---------- container IoStore (không nén) ----------
  const BLOCK = 65536;
  function readContainer(utoc, ucas) {
    const dv = new DataView(utoc.buffer, utoc.byteOffset, utoc.byteLength);
    const u32 = (o) => dv.getUint32(o, true);
    const hs = u32(20), n = u32(24), nb = u32(28), bes = u32(32), cmnc = u32(36), bsz = u32(44), dsz = u32(48);
    if (hs !== 144 || bes !== 12 || cmnc !== 0 || bsz !== BLOCK || (utoc[80] & 2)) throw new Error('Container không hỗ trợ');
    if (u32(84) !== 0 || u32(96) !== 0) throw new Error('Container có perfect hash, chưa hỗ trợ');
    let o = 144;
    const ids = []; for (let i = 0; i < n; i++) ids.push(utoc.slice(o + 12 * i, o + 12 * i + 12)); o += 12 * n;
    const offlen = []; for (let i = 0; i < n; i++) offlen.push([readUint(utoc, o + 10 * i, 5, true), readUint(utoc, o + 10 * i + 5, 5, true)]); o += 10 * n;
    const blocks = []; for (let i = 0; i < nb; i++) blocks.push([readUint(utoc, o + 12 * i, 5, false), readUint(utoc, o + 12 * i + 5, 3, false)]); o += 12 * nb;
    const dirindex = utoc.slice(o, o + dsz);
    const chunks = offlen.map(([off, ln]) => {
      const out = new Uint8Array(ln); let got = 0, b = Math.floor(off / BLOCK);
      while (got < ln) { const [po, cs] = blocks[b++]; const part = ucas.subarray(po, po + Math.min(cs, ln - got)); out.set(part, got); got += part.length; }
      return out;
    });
    return { header: utoc.slice(0, 144), ids, dirindex, chunks };
  }
  function writeContainer(c) {
    const offlen = [], blocks = [], ucasParts = [], metas = [];
    let logical = 0, phys = 0;
    for (const data of c.chunks) {
      offlen.push(concat([uintBytes(logical, 5, true), uintBytes(data.length, 5, true)]));
      for (let i = 0; i < Math.max(data.length, 1); i += BLOCK) {
        const part = data.subarray(i, i + BLOCK);
        blocks.push(concat([uintBytes(phys, 5, false), uintBytes(part.length, 3, false), uintBytes(part.length, 3, false), new Uint8Array(1)]));
        ucasParts.push(part); phys += part.length;
      }
      logical += Math.ceil(Math.max(data.length, 1) / BLOCK) * BLOCK;
      metas.push(concat([blake3(data).subarray(0, 20), new Uint8Array(4)]));
    }
    const h = c.header.slice(); new DataView(h.buffer).setUint32(28, blocks.length, true);
    return { utoc: concat([h, ...c.ids, ...offlen, ...blocks, c.dirindex, ...metas]), ucas: concat(ucasParts) };
  }
  function zenSplit(chunk) {
    const dv = new DataView(chunk.buffer, chunk.byteOffset, chunk.byteLength);
    const hsize = dv.getUint32(4, true), exportMap = dv.getInt32(32, true);
    return { header: chunk.slice(0, hsize), exp: chunk.subarray(hsize), sizePos: exportMap + 8 };
  }
  function zenJoin(z, exp) {
    const h = z.header.slice(), dv = new DataView(h.buffer);
    const v = exp.length - 4; dv.setUint32(z.sizePos, v % 0x100000000, true); dv.setUint32(z.sizePos + 4, Math.floor(v / 0x100000000), true);
    return concat([h, exp]);
  }

  // ---------- dữ liệu chữ của game (DA_LocalizeTextData) ----------
  const latin1 = new TextDecoder('latin1'), utf16 = new TextDecoder('utf-16le');
  function parseLoc(b) {
    const dv = new DataView(b.buffer, b.byteOffset, b.byteLength); let o = 0;
    const u16 = () => { const v = dv.getUint16(o, true); o += 2; return v; };
    const i32 = () => { const v = dv.getInt32(o, true); o += 4; return v; };
    const fstr = () => {
      const n = i32();
      if (n === 0) return null;
      if (n > 0) { const s = latin1.decode(b.subarray(o, o + n - 1)); o += n; return s; }
      const s = utf16.decode(b.subarray(o, o + 2 * (-n - 1))); o += -2 * n; return s;
    };
    const h0 = u16(); const cultures = []; for (let i = i32(); i > 0; i--) cultures.push(fstr());
    const entries = [];
    for (let k = i32(); k > 0; k--) {
      const h = u16(), key = fstr(), texts = []; for (let i = i32(); i > 0; i--) texts.push(fstr());
      entries.push({ h, key, texts });
    }
    return { h0, cultures, entries, tail: b.slice(o) };
  }
  function i32b(v) { const b = new Uint8Array(4); new DataView(b.buffer).setInt32(0, v, true); return b; }
  function u16b(v) { const b = new Uint8Array(2); new DataView(b.buffer).setUint16(0, v, true); return b; }
  function fstrBytes(s) {
    if (s === null || s === undefined) return i32b(0);
    let ascii = true; for (let i = 0; i < s.length; i++) if (s.charCodeAt(i) > 127) { ascii = false; break; }
    if (ascii) { const b = new Uint8Array(s.length + 1); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i); return concat([i32b(s.length + 1), b]); }
    const b = new Uint8Array(2 * s.length + 2), dv = new DataView(b.buffer);
    for (let i = 0; i < s.length; i++) dv.setUint16(2 * i, s.charCodeAt(i), true);
    return concat([i32b(-(s.length + 1)), b]);
  }
  function buildLoc(d) {
    const p = [u16b(d.h0), i32b(d.cultures.length), ...d.cultures.map(fstrBytes), i32b(d.entries.length)];
    for (const e of d.entries) { p.push(u16b(e.h), fstrBytes(e.key), i32b(e.texts.length)); for (const t of e.texts) p.push(fstrBytes(t)); }
    p.push(d.tail); return concat(p);
  }

  // ---------- preset ----------
  const FIELDS = new Set(['ja', 'en', 'vi', 'ghi_chu', 'nguoi_noi']);
  const TOKEN = /\{\{\s*([^{}\s]+)\s*\}\}/g;
  const W = '[\\p{L}\\p{N}_]';
  const norm = (s) => s.normalize('NFC').replace(/\s+/g, '').toLowerCase();
  const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const parseRule = (key) => key.split('|').map((alt) => alt.split('+').filter((t) => t.trim()).map(norm));
  const cmp = (a, b) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return a[i] > b[i] ? 1 : -1; return 0; };
  const isUpper = (ch) => ch !== ch.toLowerCase() && ch === ch.toUpperCase();
  const cap = (v) => v.charAt(0).toUpperCase() + v.slice(1);

  class Config {
    constructor(data) {
      this.groups = data.groups;           // [{id, ten, presets:[name,...]}]
      this.index = {};                     // norm(name) -> preset
      for (const p of data.presets) this.index[norm(p.name)] = p;
      this.varRules = data.varRules;       // [[terms(norm)], {var: value}, key]
    }
    chain(name) {
      const out = []; let cur = this.index[norm(name)];
      while (cur && !out.includes(cur.name) && out.length < 10) { out.push(cur.name); cur = cur.parent ? this.index[cur.parent] : null; }
      return out;
    }
  }
  class Ctx {
    constructor(cfg, combo, ten, building) {
      this.cfg = cfg; this.combo = combo; this.ten = ten; this.depth = {}; this.thay = [];
      for (const [g, name] of Object.entries(combo)) {
        const ch = cfg.chain(name);
        ch.forEach((n, d) => { this.depth[norm(n)] = [g, d, ch.length > 1]; });
        for (const n of ch) { const p = cfg.index[norm(n)]; if (p.thay_tu && Object.keys(p.thay_tu).length) this.thay.push([norm(n), p.thay_tu]); }
      }
      this.vars = {};
      const names = new Set(); for (const [, v] of cfg.varRules) for (const k of Object.keys(v)) names.add(k);
      for (const name of names) {
        let best = null;
        cfg.varRules.forEach(([terms, vars], i) => {
          if (!(name in vars)) return;
          const s = this.score(terms);
          if (s && (!best || cmp(s, best[0]) > 0)) best = [s, i, vars[name]];
        });
        if (best) this.vars[name] = best[2];
      }
      if (ten) this.vars.ten = ten;
      this.fb = null;
      if (!building) for (const [g, name] of Object.entries(combo)) {
        const p = cfg.index[norm(name)];
        if (p && p.tranh_lap && p.parent) { const alt = { ...combo }; alt[g] = cfg.index[p.parent].name; this.fb = new Ctx(cfg, alt, ten, true); }
      }
    }
    score(terms) {
      if (!terms.length) return null;
      const groups = new Set(); let direct = 0;
      for (const t of terms) {
        const d = this.depth[t]; if (!d) return null;
        if (groups.has(d[0])) return null; groups.add(d[0]);
        if (d[1] === 0 && d[2]) direct++;
      }
      return [direct, terms.length];
    }
    pick(row) {
      let best = null;
      (row.rules || []).forEach(([k, v], i) => {
        for (const alt of parseRule(k)) {
          const s = this.score(alt);
          if (s && (!best || cmp(s, best[0]) > 0)) best = [s, v, k];
        }
      });
      return best ? [best[1], best[2]] : [row.vi || '', null];
    }
    value(name, depth = 0) {
      const low = name.toLowerCase();
      if (!(low in this.vars)) throw new Error('Thiếu biến ' + name);
      const v = depth < 5 ? this.expand(this.vars[low], depth + 1) : this.vars[low];
      return isUpper(name.charAt(0)) ? cap(v) : v;
    }
    expand(text, depth = 0) {
      if (depth || !this.fb) return text.replace(TOKEN, (m, n) => this.value(n, depth));
      let out = '', pos = 0; // cả câu tính chung: đã gọi rồi thì lần sau dùng giá trị của preset cha
      for (const m of text.matchAll(TOKEN)) {
        out += text.slice(pos, m.index); pos = m.index + m[0].length;
        let v = this.value(m[1]);
        if (v && this.ten && v.toLowerCase() === this.ten.toLowerCase() && new RegExp(`(?<!${W})${reEsc(v)}(?!${W})`, 'iu').test(out)) { try { v = this.fb.value(m[1]); } catch (e) { /* giữ nguyên */ } }
        out += v;
      }
      return out + text.slice(pos);
    }
    resolve(row) {
      let [text, rule] = this.pick(row);
      if (!text.trim()) return null;
      text = text.replace(/\r\n/g, '\n');
      const who = (row.who || '').trim().toLowerCase();
      if (this.thay.length && (!who || who.includes('femme'))) {
        const direct = new Set(rule ? parseRule(rule).flat() : []);
        for (const [owner, table] of this.thay) {
          if (direct.has(owner)) continue;
          for (const [a, b] of Object.entries(table)) text = text.replace(new RegExp(`(?<!${W})${reEsc(a)}(?!${W})`, 'gu'), b);
        }
      }
      return this.expand(text);
    }
  }

  // ---------- đóng gói mod ----------
  const LNG_KEY = { en: 'SYS_05BTN_LNG_000', ja: 'SYS_05BTN_LNG_010', 'zh-hans': 'SYS_05BTN_LNG_020', 'zh-hant': 'SYS_05BTN_LNG_030',
    ko: 'SYS_05BTN_LNG_040', ru: 'SYS_05BTN_LNG_050', fr: 'SYS_05BTN_LNG_060', de: 'SYS_05BTN_LNG_070', es: 'SYS_05BTN_LNG_080',
    'es-419': 'SYS_05BTN_LNG_090', it: 'SYS_05BTN_LNG_100', 'pt-br': 'SYS_05BTN_LNG_110', pl: 'SYS_05BTN_LNG_120', tr: 'SYS_05BTN_LNG_130', th: 'SYS_05BTN_LNG_140' };
  const SLOTS = ['fr', 'de', 'it', 'es', 'es-419', 'pt-br', 'pl', 'ru'];

  // menu: [{slot, label, combo:{femme, player}, ten}]
  function buildMod(template, cfg, rows, menu) {
    const c = readContainer(template.utoc, template.ucas);
    const ctxs = menu.map((m) => new Ctx(cfg, m.combo, m.ten || null));
    c.chunks = c.chunks.map((chunk, i) => {
      if (c.ids[i][11] !== 1) return chunk;
      const z = zenSplit(chunk), d = parseLoc(z.exp), C = d.cultures.map((x) => x.toLowerCase());
      for (const e of d.entries) {
        const row = rows[e.key] || {}, en = e.texts[C.indexOf('en')];
        menu.forEach((m, k) => {
          const t = ctxs[k].resolve(row);
          e.texts[C.indexOf(m.slot)] = t === null ? en : t;
          if (e.key === LNG_KEY[m.slot]) e.texts = e.texts.map(() => m.label);
        });
      }
      return zenJoin(z, buildLoc(d));
    });
    const out = writeContainer(c);
    return { utoc: out.utoc, ucas: out.ucas, pak: template.pak };
  }

  // ---------- zip (không nén) ----------
  const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(b) { let c = 0xFFFFFFFF; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  function zip(files) { // [{name, data}]
    const enc = new TextEncoder(), local = [], central = []; let off = 0;
    for (const f of files) {
      const name = enc.encode(f.name), crc = crc32(f.data), n = f.data.length;
      const h = new DataView(new ArrayBuffer(30));
      h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true); h.setUint32(14, crc, true);
      h.setUint32(18, n, true); h.setUint32(22, n, true); h.setUint16(26, name.length, true);
      const cd = new DataView(new ArrayBuffer(46));
      cd.setUint32(0, 0x02014b50, true); cd.setUint16(4, 20, true); cd.setUint16(6, 20, true); cd.setUint16(8, 0x0800, true);
      cd.setUint32(16, crc, true); cd.setUint32(20, n, true); cd.setUint32(24, n, true); cd.setUint16(28, name.length, true); cd.setUint32(42, off, true);
      local.push(new Uint8Array(h.buffer), name, f.data); central.push(new Uint8Array(cd.buffer), name);
      off += 30 + name.length + n;
    }
    const cdBytes = concat(central), end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true);
    end.setUint32(12, cdBytes.length, true); end.setUint32(16, off, true);
    return concat([...local, cdBytes, new Uint8Array(end.buffer)]);
  }

  async function gunzipB64(b64) {
    const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const stream = new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  root.VHEngine = { blake3, readContainer, writeContainer, parseLoc, buildLoc, Config, Ctx, buildMod, zip, gunzipB64, SLOTS, LNG_KEY, norm };
})(typeof window !== 'undefined' ? window : globalThis);
