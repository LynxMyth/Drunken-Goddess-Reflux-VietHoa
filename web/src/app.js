// Giao diện: chọn preset, xem câu mẫu, tạo và cài mod.
(async function () {
  'use strict';
  const E = window.VHEngine, D = VH_DATA, $ = (id) => document.getElementById(id);
  const EXE = window.VH_HOST === 'exe';
  const cfg = new E.Config(D.cfg);
  const P = Object.fromEntries(D.cfg.presets.map((p) => [p.name, p]));
  const FEMME = D.cfg.groups.find((g) => g.id === 'femme').presets;
  const PLAYER = D.cfg.groups.find((g) => g.id === 'player').presets;
  const NAMED = new Set(['P-Neu/Custom', 'P-Neu/Custom-D']), named = (p) => NAMED.has(p);
  const toNamed = (p) => (p.endsWith('-D') ? 'P-Neu/Custom-D' : 'P-Neu/Custom');
  const TONE = { yeu: 'Đùa vui', tan: 'Tán tỉnh', nghiem: 'Nghiêm túc' };
  const icon = (d) => `<svg class="i" viewBox="0 0 24 24"><path d="${d}"/></svg>`;
  const I = {
    down: 'M12 4v11m0 0l-4.5-4.5M12 15l4.5-4.5M5 20h14', bolt: 'M13 3L5 13.5h6L10 21l8-10.5h-6z',
    trash: 'M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13', folder: 'M3 7.5A1.5 1.5 0 014.5 6H9l2 2h8.5A1.5 1.5 0 0121 9.5v8A1.5 1.5 0 0119.5 19h-15A1.5 1.5 0 013 17.5z',
    x: 'M6 6l12 12M18 6L6 18', plus: 'M12 5v14M5 12h14',
  };

  let rows = {}, tpl = null;
  const state = { entries: [{ combo: { femme: 'Tôi', player: 'P-Fem' }, ten: '' }], active: 0, sample: 0 };
  const cur = () => state.entries[state.active];

  // ---------- nhãn ----------
  const short = (n) => (P[n] ? P[n].short : n);
  function label(e) {
    const who = named(e.combo.player) ? (e.ten.trim() || 'Tên') + (e.combo.player.endsWith('-D') ? ' (Darling)' : '') : short(e.combo.player);
    return `Tiếng Việt · ${short(e.combo.femme)} / ${who}`;
  }

  // ---------- nút chọn ----------
  function options(box, list, group) {
    box.innerHTML = '';
    for (const name of list) {
      const b = document.createElement('button');
      b.className = 'opt'; b.type = 'button';
      b.innerHTML = `<b>${P[name].short}</b><span>${P[name].hint}</span>`;
      b.onclick = () => { cur().combo[group] = name; if (group === 'player' && named(name)) $('name').focus(); render(true); };
      b.dataset.name = name; box.appendChild(b);
    }
  }
  options($('femmeOpts'), FEMME, 'femme');
  options($('playerOpts'), PLAYER, 'player');

  $('name').addEventListener('input', () => {
    cur().ten = $('name').value;
    if (cur().ten.trim() && !named(cur().combo.player)) cur().combo.player = toNamed(cur().combo.player);
    render(false);
  });

  // ---------- câu mẫu ----------
  function sampleText() {
    const e = cur(), s = D.samples[state.sample];
    const ctx = new E.Ctx(cfg, e.combo, e.ten.trim() || 'bạn');
    try { return ctx.resolve(rows[s.key] || {}) || ''; } catch (err) { return '…'; }
  }
  function showSample(animate) {
    const s = D.samples[state.sample], line = $('line');
    line.textContent = sampleText(); $('ja').textContent = s.ja.replace(/\n/g, ' ');
    $('tone').textContent = TONE[s.tone];
    $('dots').innerHTML = D.samples.map((_, i) => `<i class="${i === state.sample ? 'on' : ''}"></i>`).join('');
    if (animate) { line.classList.remove('pour'); void line.offsetWidth; line.classList.add('pour'); }
  }
  const step = (d) => { state.sample = (state.sample + d + D.samples.length) % D.samples.length; showSample(true); };
  $('prev').onclick = () => { step(-1); restart(); }; $('next').onclick = () => { step(1); restart(); };
  let timer = null, paused = false;
  const restart = () => { clearInterval(timer); timer = setInterval(() => { if (!paused && !document.hidden) step(1); }, 7000); };
  document.querySelector('.bubble').addEventListener('mouseenter', () => { paused = true; });
  document.querySelector('.bubble').addEventListener('mouseleave', () => { paused = false; });

  // ---------- danh sách bản ----------
  function renderSlots() {
    const box = $('slots'); box.innerHTML = '';
    state.entries.forEach((e, i) => {
      const el = document.createElement('div');
      el.className = 'slot' + (i === state.active ? ' on' : '');
      el.innerHTML = `<span class="n">${i + 1}</span><span class="t"></span>`;
      el.querySelector('.t').textContent = label(e).replace('Tiếng Việt · ', '');
      el.tabIndex = 0; el.setAttribute('role', 'button'); el.setAttribute('aria-pressed', i === state.active);
      el.onclick = () => { state.active = i; render(true); };
      el.onkeydown = (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); el.click(); } };
      if (state.entries.length > 1) {
        const x = document.createElement('button'); x.className = 'x'; x.innerHTML = icon(I.x); x.setAttribute('aria-label', 'Bỏ bản này');
        x.onclick = (ev) => { ev.stopPropagation(); state.entries.splice(i, 1); state.active = Math.min(state.active, state.entries.length - 1); render(true); };
        el.appendChild(x);
      }
      box.appendChild(el);
    });
    const add = document.createElement('button');
    add.className = 'slot add'; add.innerHTML = `${icon(I.plus)} Thêm bản khác`; add.disabled = state.entries.length >= E.SLOTS.length;
    add.onclick = () => { const c = cur(); state.entries.push({ combo: { ...c.combo }, ten: c.ten }); state.active = state.entries.length - 1; render(true); };
    box.appendChild(add);
  }

  function render(animate) {
    const e = cur();
    for (const [box, group] of [[$('femmeOpts'), 'femme'], [$('playerOpts'), 'player']])
      for (const b of box.children) b.setAttribute('aria-pressed', b.dataset.name === e.combo[group]);
    $('femmeDesc').textContent = P[e.combo.femme].desc;
    const ctx = new E.Ctx(cfg, e.combo, e.ten.trim() || 'tên bạn'), v = (n) => { try { return ctx.value(n); } catch (err) { return '…'; } };
    const yeu = [v('yeu'), v('yeu_tan'), v('yeu_nghiem')];
    const calls = yeu[0] !== yeu[1] ? `lúc đùa “${yeu[0]}”, lúc tán tỉnh “${yeu[1]}”` : `thân mật thì “${yeu[0]}”`;
    $('playerDesc').innerHTML = `${P[e.combo.player].desc ? P[e.combo.player].desc + ' ' : ''}Femme gọi bạn là <b>“${v('goi')}”</b>, ${calls}.`;
    // dòng nhỏ dưới mỗi nút "Femme gọi bạn": từ gọi thật theo cách Femme đang xưng
    for (const b of $('playerOpts').children) {
      const c2 = new E.Ctx(cfg, { femme: e.combo.femme, player: b.dataset.name }, e.ten.trim() || 'tên bạn');
      let hint = '…'; try { const g = c2.value('goi'), y = c2.value('yeu'); hint = g === y ? `“${g}”` : `“${g}” · “${y}”`; } catch (err) { /* bỏ qua */ }
      b.querySelector('span').textContent = hint;
    }
    if ($('name').value !== e.ten) $('name').value = e.ten;
    const isNamed = named(e.combo.player);
    $('plate').classList.toggle('off', !isNamed);
    $('nameHint').textContent = isNamed ? (e.ten.trim() ? `Femme sẽ gọi bạn là “${e.ten.trim()}”.` : 'Nhập tên để Femme gọi bạn bằng tên.')
      : 'Gõ tên vào đây nếu muốn Femme gọi bạn bằng tên.';
    renderSlots(); showSample(animate);
  }

  // ---------- tạo mod ----------
  function menu() {
    return state.entries.map((e, i) => ({ slot: E.SLOTS[i], label: label(e), combo: e.combo, ten: e.ten.trim() || null }));
  }
  function check() {
    const bad = state.entries.findIndex((e) => named(e.combo.player) && !e.ten.trim());
    if (bad >= 0) { state.active = bad; render(false); $('name').focus(); throw new Error(`Bản ${bad + 1} chọn “Gọi tên” nhưng chưa có tên.`); }
  }
  function build() { check(); return E.buildMod(tpl, cfg, rows, menu()); }
  const files = (m) => [[`${D.modName}.pak`, m.pak], [`${D.modName}.utoc`, m.utoc], [`${D.modName}.ucas`, m.ucas]];

  function status(kind, html) { const s = $('status'); s.className = `status show ${kind}`; s.innerHTML = html; s.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
  const pickedNames = () => menu().map((m) => `<li><b>${m.label}</b></li>`).join('');
  const done = (where) => status('ok', `<h3>Xong rồi, cạn ly thôi!</h3>${where}<p>Vào game → <b>Cài đặt → Ngôn ngữ</b>, chọn:</p><ol>${pickedNames()}</ol>`);
  async function busy(btn, fn) {
    const all = document.querySelectorAll('.actions .btn'); all.forEach((b) => (b.disabled = true));
    const old = btn.innerHTML; btn.lastChild.textContent = ' Đang rót…';
    try { await new Promise((r) => setTimeout(r, 30)); await fn(); } catch (err) { status('err', `<h3>Chưa được</h3><p>${err.message}</p>`); }
    finally { btn.innerHTML = old; all.forEach((b) => (b.disabled = false)); }
  }
  function button(cls, ic, text, fn) {
    const b = document.createElement('button'); b.className = `btn ${cls}`; b.type = 'button';
    b.innerHTML = `${icon(ic)}<span>${text}</span>`; b.onclick = () => busy(b, fn); $('actions').appendChild(b); return b;
  }

  // ---------- bản web ----------
  function webMode() {
    $('host').innerHTML = 'Bản web · tạo file ngay trên trình duyệt, không gửi gì đi đâu';
    button('primary', I.down, 'Tải bản Việt hoá (.zip)', async () => {
      const m = build();
      const guide = [
        'CÁCH CÀI BẢN VIỆT HOÁ DRUNKEN GODDESS REFLUX', '',
        '1. Thoát game.',
        '2. Steam → chuột phải vào game → Quản lý (Manage) → Duyệt tệp cục bộ (Browse local files).',
        '3. Mở PUKEY_GODDESS_SHOT_TRICK\\Content\\Paks',
        '4. Chép cả thư mục ~mods trong file zip này vào đó (nếu đã có ~mods thì chép đè 3 file).',
        '5. Vào game → Cài đặt → Ngôn ngữ, chọn:', ...menu().map((x) => '   - ' + x.label), '',
        'Gỡ: xoá 3 file zzz_VietHoaXungHo_P.* trong ~mods.',
      ].join('\r\n');
      const z = E.zip([...files(m).map(([n, d]) => ({ name: '~mods/' + n, data: d })), { name: 'HUONG-DAN-CAI.txt', data: new TextEncoder().encode('﻿' + guide) }]);
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([z], { type: 'application/zip' }));
      a.download = 'VietHoa-DrunkenGoddess.zip'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 20000);
      status('ok', `<h3>Đã tải <code>VietHoa-DrunkenGoddess.zip</code></h3><ol>
        <li>Steam → chuột phải vào game → <b>Quản lý → Duyệt tệp cục bộ</b>.</li>
        <li>Mở <code>PUKEY_GODDESS_SHOT_TRICK\\Content\\Paks</code>.</li>
        <li>Chép thư mục <code>~mods</code> trong file zip vào đó.</li>
        <li>Vào game → <b>Cài đặt → Ngôn ngữ</b>, chọn bản của bạn: <b>${menu().map((x) => x.label).join('</b>, <b>')}</b>.</li></ol>`);
    });
    if (window.showDirectoryPicker) button('ghost', I.folder, 'Chọn thư mục game và cài thẳng', async () => {
      const m = build();
      let dir;
      try { dir = await window.showDirectoryPicker({ id: 'pukey', mode: 'readwrite' }); } catch (err) {
        if (err.name === 'AbortError') return;
        throw new Error('Trình duyệt không cho mở thư mục này (thường gặp với Program Files). Hãy dùng nút tải .zip.');
      }
      let mods = null;
      const sub = async (d, n) => { try { return await d.getDirectoryHandle(n); } catch (e) { return null; } };
      if (dir.name === '~mods') mods = dir;
      else {
        let paks = dir.name === 'Paks' ? dir : null;
        if (!paks) { let g = (await sub(dir, 'PUKEY_GODDESS_SHOT_TRICK')) || dir; const c = await sub(g, 'Content'); paks = c && (await sub(c, 'Paks')); }
        if (!paks) { const inner = await sub(dir, 'PUKEY_GODDESS_SHOT_TRICK'); const g2 = inner && (await sub(inner, 'PUKEY_GODDESS_SHOT_TRICK')); const c2 = g2 && (await sub(g2, 'Content')); paks = c2 && (await sub(c2, 'Paks')); }
        if (!paks) throw new Error('Không thấy thư mục Content\\Paks của game ở đây. Hãy chọn thư mục PUKEY_GODDESS_SHOT_TRICK trong steamapps\\common.');
        mods = await paks.getDirectoryHandle('~mods', { create: true });
      }
      for (const [n, d] of files(m)) { const w = await (await mods.getFileHandle(n, { create: true })).createWritable(); await w.write(d); await w.close(); }
      done('<p>Đã chép 3 file vào thư mục <code>~mods</code> của game.</p>');
    });
  }

  // ---------- bản exe ----------
  async function api(path, opts) {
    const r = await fetch(path, opts); const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || `Lỗi ${r.status}`); return j;
  }
  async function exeMode() {
    const show = (info) => { $('host').innerHTML = info.game ? `Game: <b>${info.game}</b>${info.installed ? ' · đang có bản Việt hoá' : ''}` : '<b>Chưa tìm thấy game</b> · bấm “Đổi thư mục game”'; };
    let info = await api('/api/info'); show(info);
    button('primary', I.bolt, 'Cài vào game', async () => {
      if (!info.game) throw new Error('Chưa biết game nằm ở đâu. Bấm “Đổi thư mục game” để chọn.');
      const m = build();
      await api('/api/uninstall', { method: 'POST' });
      for (const [n, d] of files(m)) await api('/api/write?name=' + encodeURIComponent(n), { method: 'POST', body: d });
      info = await api('/api/info'); show(info);
      done(`<p>Đã cài vào <code>${info.mods}</code>.</p>`);
    });
    button('ghost', I.folder, 'Đổi thư mục game', async () => { info = await api('/api/pick', { method: 'POST' }); show(info); });
    button('ghost', I.trash, 'Gỡ bản Việt hoá', async () => {
      const r = await api('/api/uninstall', { method: 'POST' }); info = await api('/api/info'); show(info);
      status('ok', r.removed ? '<h3>Đã gỡ bản Việt hoá</h3><p>Game trở về như cũ.</p>' : '<h3>Game chưa cài bản Việt hoá nào</h3>');
    });
    setInterval(() => fetch('/api/ping').catch(() => {}), 3000);
  }

  // ---------- khởi động ----------
  try {
    rows = JSON.parse(new TextDecoder().decode(await E.gunzipB64(D.rows)));
    tpl = { utoc: await E.gunzipB64(D.tpl.utoc), ucas: await E.gunzipB64(D.tpl.ucas), pak: await E.gunzipB64(D.tpl.pak) };
  } catch (err) {
    status('err', `<h3>Trình duyệt này quá cũ</h3><p>Hãy mở bằng Chrome, Edge hoặc Firefox bản mới. (${err.message})</p>`); return;
  }
  render(false); restart();
  if (EXE) await exeMode().catch((err) => status('err', `<h3>Lỗi trình cài</h3><p>${err.message}</p>`)); else webMode();
})();
