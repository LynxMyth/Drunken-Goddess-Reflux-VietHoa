import fs from 'fs';
await import('../src/engine.js');
const E = globalThis.VHEngine;
const z = E.zip([{ name: '~mods/a.bin', data: new Uint8Array([1,2,3]) }, { name: 'HUONG-DAN-CAI.txt', data: new TextEncoder().encode('﻿xin chào') }]);
fs.writeFileSync('web/_work/t.zip', z);
