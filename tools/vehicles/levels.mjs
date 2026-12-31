// Adds the coarser levels to vehicles.pack.json: index lists (buffer lx, counted from the first vertex of the type) over the vertices that are already there.
// usage: node tools/vehicles/levels.mjs [older pack]   (after pack_vehicles.py; running it again replaces the levels; types whose meshes are the same as in the older pack take their levels from there: a second instead of minutes)
// meta.types[t].lv = { v:first vertex, n:vertices, near:[{ err, hull|fork|glass|<wheel>: [start, count] }...], far:[[start, count, error]...] (made of the mesh lod) }
import fs from 'fs'; import { createHash } from 'crypto'; import { simplify } from '../simplify.mjs';
const F = new URL('../../game/assets/vehicles/vehicles.pack.json', import.meta.url), DT = { i16:Int16Array, u16:Uint16Array, i8:Int8Array, u8:Uint8Array };
const read = f => { const d = JSON.parse(fs.readFileSync(f)), B = {}; for (const k in d.buffers) { const b = d.buffers[k], u = Buffer.from(b.b64, 'base64'); B[k] = new DT[b.dtype](u.buffer.slice(u.byteOffset, u.byteOffset+u.byteLength)); } return { d, B }; };
const { d, B } = read(F), old = process.argv[2] ? read(process.argv[2]) : null;
/** meshes of one type as text of numbers: same text = same levels */
const print = ({ d, B }, t) => { const A = d.meta.types[t]?.meshes; if (!A) return ''; const lo = Math.min(...Object.values(A).map(m => m.v0)); return JSON.stringify(Object.entries(A).map(([n, m]) => [n, m.v0-lo, m.v, m.i, m.spin, ...[[B.p, 3], [B.n, 3], [B.m, 1]].map(([b, k]) => createHash('sha1').update(Buffer.from(b.slice(m.v0*k, (m.v0+m.v)*k).buffer)).digest('hex')), createHash('sha1').update(Buffer.from(B.ix.slice(m.i0, m.i0+m.i).buffer)).digest('hex')])); };
const out = [], KW = { 2:1.5, 3:1.5, 5:2.5, 6:2.5, 7:2.5, 8:2.5, 9:2.5, 11:2.5 }; let sum = 0;   // lamps and plates are layers a few millimetres above the body
for (const t in d.meta.types) {
  const T = d.meta.types[t], A = T.meshes; let lo = 1e9, hi = 0; for (const n in A) { lo = Math.min(lo, A[n].v0); hi = Math.max(hi, A[n].v0+A[n].v); }
  const P = Float32Array.from(B.p.subarray(lo*3, hi*3), v => v/1000), N = B.n.subarray(lo*3, hi*3), G = B.m.subarray(lo, hi), bike = T.wheels.length === 2;
  const set = f => { const I = []; for (const n in A) if (f(n)) for (let i = 0; i < A[n].i; i++) I.push(B.ix[A[n].i0+i]+A[n].v0-lo); return I; }, put = I => { const r = [out.length, I.length]; for (const i of I) out.push(i); sum += I.length/3; return r; };
  const was = old?.d.meta.types[t]?.lv; if (was && print(old, t) === print({ d, B }, t)) { const re = ([s, n]) => put(old.B.lx.subarray(s, s+n)); T.lv = { v:lo, n:hi-lo, near:was.near.map(q => Object.fromEntries(Object.entries(q).map(([k, v]) => [k, k === 'err' ? v : re(v)]))), far:was.far.map(f => [...re(f), f[2]]) }; console.log(t.padEnd(12), 'as before'); continue; }
  const glass = n => /glass/.test(n), wheel = n => /^wheel/.test(n), fork = n => /^steer/.test(n) && bike, rest = n => n === 'lod' || n === 'stand' || /rotor/.test(n) || A[n].spin && !bike, st = bike ? [.008, .02] : [.012, .032], near = st.map(err => ({ err })), log = [];
  for (const [k, f] of [['hull', n => !glass(n) && !wheel(n) && !fork(n) && !rest(n)], ['fork', fork], ['glass', n => glass(n) && !fork(n)], ...Object.keys(A).filter(wheel).map(w => [w, n => n === w])]) { const I = set(f); if (!I.length) continue; simplify(P, N, G, I, wheel(k) && !bike ? [.012, .045] : st, { kw:KW }).forEach((J, i) => near[i][k] = put(J)); log.push(k+' '+I.length/3+'>'+near.map(q => q[k][1]/3).join('>')); }
  const far = [], L = set(n => n === 'lod'), sf = bike ? [.03, .07] : [.06, .15]; simplify(P, N, G, L, sf).forEach((J, i) => { far.push([...put(J), sf[i]]); log.push('far '+J.length/3); });
  T.lv = { v:lo, n:hi-lo, near, far }; console.log(t.padEnd(12), log.join('  '));
}
const a = Uint16Array.from(out); d.buffers.lx = { dtype:'u16', shape:[a.length], b64:Buffer.from(a.buffer).toString('base64') }; fs.writeFileSync(F, JSON.stringify(d)); console.log(Math.round(sum), 'triangles,', Math.round(a.byteLength/1024), 'KB');
