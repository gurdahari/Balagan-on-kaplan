// What the game needs of all landmarks from the start: assets/landmarks/far.pack.json = every meta, and the parts that are seen from far away.
// usage: node tools/landmarks/far.mjs      after a landmark pack was built anew (the game says so in the console when it was forgotten); tools/publish/stage.sh runs it, too
import fs from 'fs';
const R = new URL('../../game/assets/landmarks/', import.meta.url), DT = { i16:Int16Array, u16:Uint16Array, i8:Int8Array, u8:Uint8Array, u32:Uint32Array, i32:Int32Array, f32:Float32Array }, always = p => (p.near || 0) > 0 || (p.far || 5000) >= 5000;   // the same rule as in world/maker.js
const out = { p:[], n:[], c:[], l:[], f:[], ix:[] }, W = { p:[3, 'i16'], n:[3, 'i8'], c:[3, 'u8'], l:[1, 'u8'], f:[2, 'i16'], ix:[1, 'u32'] }, list = []; let v0 = 0, i0 = 0, all = 0;
for (const id of JSON.parse(fs.readFileSync(new URL('index.json', R)))) {
  const d = JSON.parse(fs.readFileSync(new URL(id+'.pack.json', R))), m = d.meta, B = {}; for (const k in d.buffers) { const b = d.buffers[k], u = Buffer.from(b.b64, 'base64'); B[k] = new DT[b.dtype](u.buffer.slice(u.byteOffset, u.byteOffset+u.byteLength)); }
  const parts = []; for (const p of m.parts) { if (!always(p)) { parts.push({ ...p, v0:0, i0:0 }); continue; } parts.push({ ...p, v0, i0 }); for (const k of ['p', 'n', 'c', 'l']) out[k].push(B[k].subarray(p.v0*W[k][0], (p.v0+p.v)*W[k][0])); const f = new Int16Array(p.v*2); if (B.f) f.set(B.f.subarray(p.v0*2, (p.v0+p.v)*2)); out.f.push(f);   // the table of the façades ends with the last façade
    out.ix.push(B.ix.subarray(p.i0, p.i0+p.i)); v0 += p.v; i0 += p.i; }
  let far2 = 0; for (let i = 0; i < B.p.length; i += 3) far2 = Math.max(far2, B.p[i]**2+B.p[i+2]**2);
  list.push({ ...m, parts, size:Math.ceil(Math.sqrt(far2)/100), n:m.parts.reduce((s, p) => s+p.v, 0), reach:[...new Set(m.parts.filter(p => !always(p)).map(p => p.far))] }); all += m.parts.reduce((s, p) => s+p.i/3, 0);
}
const buffers = {}; for (const k in out) { const T = DT[W[k][1]], n = out[k].reduce((s, a) => s+a.length, 0), a = new T(n); let o = 0; for (const q of out[k]) { a.set(q, o); o += q.length; } buffers[k] = { dtype:W[k][1], shape:[n/W[k][0], W[k][0]], b64:Buffer.from(a.buffer).toString('base64') }; }
const s = JSON.stringify({ format:'balagan-pack-1', meta:{ list }, buffers }); fs.writeFileSync(new URL('far.pack.json', R), s); console.log(list.length, 'places,', i0/3, 'of', all, 'triangles,', Math.round(s.length/1024), 'kB, tables', Math.round(JSON.stringify(list).length/1024), 'kB');
