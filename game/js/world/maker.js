// Makes everything of a quarter that takes long: ground, kerbs, markings, houses, signs, colliders. Runs in a worker (qworker.js); tests run it on the page itself.
// Knows the terrain and the tables of the base pack and nothing of the quarters next door.
import { City } from './city.js';
import { Ground } from './ground.js';
import { Buildings } from './buildings.js';
import { farBlocks } from './afar.js';
import { Pool } from '../render/multi.js';
import { Q } from '../render/shared.js';
import { LANES } from '../../data/home.js';
export const SIDE = 256;
/** which file holds the pack of a quarter (2 x 2 in one, by key) and which its piece of the map (4 x 4 in one): tools/map/quarters.py */
export const packFile = (i, j) => `assets/city/q/b${i>>1}_${j>>1}.pack.json`, mapFile = (i, j) => `assets/city/q/m${i>>2}_${j>>2}.json`;
/** corners of a quarter; z runs south, j runs north */
export const frame = (i, j) => ({ key:i+'_'+j, i, j, x0:i*SIDE, x1:(i+1)*SIDE, z0:-(j+1)*SIDE, z1:-j*SIDE, x:(i+.5)*SIDE, z:-(j+.5)*SIDE });
/** positions that count from the corner of the quarter (1/20 m) count from the middle of the city again */
export function whole(q) { const b = q.buf, X = q.i*SIDE*20, Y = q.j*SIDE*20; for (const k of ['bv', 'cv', 'ov', 'pp']) if (b[k] instanceof Int16Array) { const a = b[k], o = new Float32Array(a.length); for (let i = 0; i < a.length; i += 2) { o[i] = a[i]+X; o[i+1] = a[i+1]+Y; } b[k] = o; } return q; }
/** triangles cut into pieces of `size` metres, each with its own corners: a collider of this size is ready within a millisecond */
function cut(P, I, out, tag, friction, size = 64) {
  const cell = new Map(); for (let t = 0; t < I.length; t += 3) { const a = I[t]*3, b = I[t+1]*3, c = I[t+2]*3, k = Math.floor((P[a]+P[b]+P[c])/size/3)*4096+Math.floor((P[a+2]+P[b+2]+P[c+2])/size/3); (cell.get(k) || cell.set(k, []).get(k)).push(I[t], I[t+1], I[t+2]); }
  for (const L of cell.values()) { const m = new Map(), V = [], J = new Uint32Array(L.length); L.forEach((v, i) => { let n = m.get(v); if (n === undefined) { m.set(v, n = m.size); V.push(P[v*3], P[v*3+1], P[v*3+2]); } J[i] = n; }); out.push({ P:Float32Array.from(V), I:J, tag, friction }); }
}
const DROP = ['gt', 'gv', 'gh', 'gl', 'gi', 'walls', 'wallk', 'cv', 'cn', 'ck', 'cs', 'marks', 'ml', 'ar', 'al', 'fk'];   // used up here, the page does not need them (fx/fence.js keeps the lines of the fences: fn, hf)
export class Maker {
  /** base: base pack; info: the list of ground materials (tex/mat.json); quality: the shared switches of the preset (Q) */
  constructor(base, info, quality) { Object.assign(Q, quality); this.sb = base.buf; this.city = new City({ meta:base.meta, buf:{ tg:base.buf.tg, tx:base.buf.tx, tf:base.buf.tf } }, true); this.list = base.meta.quarters; const tex = { info }; this.ground = new Ground(this.city, tex, null, true); this.houses = new Buildings(this.city, tex, null, null, true); this.houses.trees = this.ground.trees = { list:this.list, b:base.buf }; }
  static ready() { return Buildings.load(); }
  /** the far view of the whole city (world/afar.js) */
  far() { return farBlocks({ T:(x, z) => this.city.T(x, z), buf:this.sb, meta:this.city.meta }, this.list); }
  /** q: { i, j, meta, buf } straight out of the pack */
  make(q) {
    whole(q); const G = this.ground, H = this.houses, h = H.make(q); G.lanes = [...LANES, ...H.units.filter(o => o.u.inst).flatMap(o => H.gates.filter(e => e.f === o.f && e.o.c >= o.u.a && e.o.c < o.u.b && /^(shop|door)_/.test(e.o.name)).map(e => [e.x, e.z, e.nx, e.nz]))]; G.shops = H.units.filter(o => o.u.open && !o.u.inst).map(o => [o.x, o.z, o.nx, o.nz, (o.b-o.a)/2+.15]); const g = G.make(q), solid = [], quads = L => { const P = new Float32Array(L.length*12), I = new Uint32Array(L.length*6); L.forEach((q, n) => { q.forEach((p, i) => P.set(p, n*12+i*3)); I.set([0,1,2,0,2,3].map(v => v+n*4), n*6); }); return [P, I]; };
    for (const t of G.tiles) if (t.ix.length) cut(t.P, t.ix, solid, 'ground', .8); cut(...quads([...G.wallTris, ...G.fenceTris]), solid, undefined, .4); for (const c of h.solid) solid.push({ ...c, tag:'building', friction:.45 }); delete h.solid; G.tiles = G.wallTris = G.fenceTris = null; for (const k of DROP) delete q.buf[k]; return { key:q.key, meta:q.meta, buf:q.buf, ground:g, houses:h, solid };
  }
}
/** the parts of a landmark that are there from the start: what is seen from far away */
export const always = p => (p.near || 0) > 0 || (p.far || 5000) >= 5000;
const F3 = Float32Array, BASE = { position:[F3, 3], normal:[Int8Array, 4, true], color:[Uint8Array, 4, true] };
/** what the corners of a landmark carry, by kind */
export const LOOKS = { other:{ ...BASE, aL:[Uint8Array, 4] }, facade:{ ...BASE, aF:[F3, 2], aB:[Uint8Array, 4] } };
/** geometry of a landmark for the pools of world/landmarks.js: one block per material, each combination of distances is a class of its own. pick(part): which parts; what turns stays by itself */
export function parts(pack, pick = () => true) {
  const { meta:m, buf:b } = pack, [ox, oy, h] = m.origin, M = new Map(), sets = [], spin = [], solid = [];
  for (const p of m.parts) { if (!pick(p)) continue; if (p.spin) { spin.push({ p, P:Float32Array.from(b.p.subarray(p.v0*3, (p.v0+p.v)*3), v => v/100), N:b.n.slice(p.v0*3, (p.v0+p.v)*3), C:b.c.slice(p.v0*3, (p.v0+p.v)*3), L:b.l.slice(p.v0, p.v0+p.v), I:Uint32Array.from(b.ix.subarray(p.i0, p.i0+p.i)) }); continue; } const k = p.kind+(p.indoor || ''); (M.get(k) || M.set(k, []).get(k)).push(p); }
  for (const [key, L] of M) {
    let nv = 0, ni = 0, v = 0, i = 0; for (const p of L) { nv += p.v; ni += p.i; } const { kind, indoor } = L[0], S = LOOKS[kind] || LOOKS.other, A = {}, I = new Uint32Array(ni), tag = new Uint8Array(ni/3), cls = [], at = new Map(); for (const k in S) A[k] = new S[k][0](nv*S[k][1]);
    for (const p of L) {
      const far = p.far || 5000, near = p.near || 0, cast = p.cast ?? (kind !== 'glass' && kind !== 'glow' && !p.indoor), c = near+' '+far+' '+cast; if (!at.has(c)) { at.set(c, cls.length); cls.push({ near, to:far, far:1e9, on:false, sun:cast ? [1,1,1] : [0,0,0] }); }
      for (let j = 0; j < p.v; j++) { const s = p.v0+j, o = v+j; A.position[o*3] = b.p[s*3]/100+ox; A.position[o*3+1] = b.p[s*3+1]/100+h; A.position[o*3+2] = b.p[s*3+2]/100-oy; for (let k = 0; k < 3; k++) { A.normal[o*4+k] = b.n[s*3+k]; A.color[o*4+k] = b.c[s*3+k]; } A.color[o*4+3] = 255; if (A.aF) { A.aF[o*2] = b.f[s*2]/256; A.aF[o*2+1] = b.f[s*2+1]/256; A.aB[o*4+1] = b.l[s]; A.aB[o*4+2] = p.seed ?? 7; A.aB[o*4+3] = 1; } else A.aL[o*4] = b.l[s]; }
      for (let j = 0; j < p.i; j++) I[i+j] = b.ix[p.i0+j]+v; tag.fill(at.get(c)*4+(kind === 'glow' ? 0 : 1), i/3, (i+p.i)/3); v += p.v; i += p.i;
    }
    sets.push({ key, kind, indoor, cls, block:Pool.sort(A, I, tag, cls.length) });
  }
  if (b.cp && pick !== always) { const P = new Float32Array(b.cp.length); for (let i = 0; i < P.length; i += 3) { P[i] = b.cp[i]+ox; P[i+1] = b.cp[i+1]+h; P[i+2] = b.cp[i+2]-oy; } cut(P, b.ci, solid, 'building', .7, 32); }
  return { id:m.id, n:m.parts.reduce((s, p) => s+p.v, 0), sets, spin, solid };
}
/** the arrays of a result, to hand them over without a copy */
export function arrays(o, out = new Set()) { if (ArrayBuffer.isView(o)) out.add(o.buffer); else if (Array.isArray(o)) { if (typeof o[0] === 'object') for (const v of o) arrays(v, out); } else if (o && typeof o === 'object') for (const k in o) arrays(o[k], out); return out; }
