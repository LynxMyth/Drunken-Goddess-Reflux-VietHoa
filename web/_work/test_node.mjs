import fs from 'fs';
await import('../src/engine.js');
const E = globalThis.VHEngine;
const inp = JSON.parse(fs.readFileSync('web/_work/test_in.json', 'utf8'));
const cfg = new E.Config(inp.cfg);
const tpl = { utoc: new Uint8Array(fs.readFileSync('web/_work/zzz_VietHoaXungHo_P.utoc')), ucas: new Uint8Array(fs.readFileSync('web/_work/zzz_VietHoaXungHo_P.ucas')), pak: new Uint8Array(fs.readFileSync('web/_work/zzz_VietHoaXungHo_P.pak')) };
// blake3 tu kiem
const hex = (b) => Buffer.from(b).toString('hex');
console.log('blake3("") ok:', hex(E.blake3(new Uint8Array(0))) === 'af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262');
const t0 = Date.now();
const out = E.buildMod(tpl, cfg, inp.rows, inp.menu);
console.log('build ms', Date.now() - t0);
const rt = fs.readFileSync('web/_work/ref.utoc'), ru = fs.readFileSync('web/_work/ref.ucas');
console.log('utoc giong:', Buffer.compare(Buffer.from(out.utoc), rt) === 0, out.utoc.length, rt.length);
console.log('ucas giong:', Buffer.compare(Buffer.from(out.ucas), ru) === 0, out.ucas.length, ru.length);
if (Buffer.compare(Buffer.from(out.ucas), ru) !== 0) { const a = out.ucas; for (let i = 0; i < a.length; i++) if (a[i] !== ru[i]) { console.log('khac tai', i, Buffer.from(a.slice(i-40,i+40)).toString('latin1'), '|||', ru.slice(i-40,i+40).toString('latin1')); break; } }
