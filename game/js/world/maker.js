// Makes everything of a quarter that takes long: ground, kerbs, markings, houses, signs, colliders. Runs in a worker (qworker.js); tests run it on the page itself.
// Knows the terrain and the tables of the base pack and nothing of the quarters next door.
import { City } from './city.js';
import { Ground } from './ground.js';
import { Buildings } from './buildings.js';
import { farBlocks } from './afar.js';
import { Q } from '../render/shared.js';
export const SIDE = 256;
/** corners of a quarter; z runs south, j runs north */
export const frame = (i, j) => ({ key:i+'_'+j, i, j, x0:i*SIDE, x1:(i+1)*SIDE, z0:-(j+1)*SIDE, z1:-j*SIDE, x:(i+.5)*SIDE, z:-(j+.5)*SIDE });
/** positions that count from the corner of the quarter (1/20 m) count from the middle of the city again */
export function whole(q) { const b = q.buf, X = q.i*SIDE*20, Y = q.j*SIDE*20; for (const k of ['bv', 'cv', 'ov', 'pp']) if (b[k] instanceof Int16Array) { const a = b[k], o = new Float32Array(a.length); for (let i = 0; i < a.length; i += 2) { o[i] = a[i]+X; o[i+1] = a[i+1]+Y; } b[k] = o; } return q; }
/** triangles cut into pieces of 64 m, each with its own corners: a collider of this size is ready within a millisecond */
function cut(P, I, out, tag, friction) {
  const cell = new Map(); for (let t = 0; t < I.length; t += 3) { const a = I[t]*3, b = I[t+1]*3, c = I[t+2]*3, k = Math.floor((P[a]+P[b]+P[c])/192)*4096+Math.floor((P[a+2]+P[b+2]+P[c+2])/192); (cell.get(k) || cell.set(k, []).get(k)).push(I[t], I[t+1], I[t+2]); }
  for (const L of cell.values()) { const m = new Map(), V = [], J = new Uint32Array(L.length); L.forEach((v, i) => { let n = m.get(v); if (n === undefined) { m.set(v, n = m.size); V.push(P[v*3], P[v*3+1], P[v*3+2]); } J[i] = n; }); out.push({ P:Float32Array.from(V), I:J, tag, friction }); }
}
const DROP = ['gt', 'gv', 'gh', 'gl', 'gi', 'walls', 'wallk', 'cv', 'cn', 'ck', 'cs', 'marks', 'ml', 'ar', 'al', 'fn', 'fk', 'hf'];   // used up here, the page does not need them
export class Maker {
  /** base: base pack; info: the list of ground materials (tex/mat.json); quality: the shared switches of the preset (Q) */
  constructor(base, info, quality) { Object.assign(Q, quality); this.sb = base.buf; this.city = new City({ meta:base.meta, buf:{ tg:base.buf.tg } }, true); this.list = base.meta.quarters; const tex = { info }; this.ground = new Ground(this.city, tex, null, true); this.houses = new Buildings(this.city, tex, null, null, true); }
  static ready() { return Buildings.load(); }
  /** the far view of the whole city (world/afar.js) */
  far() { return farBlocks({ T:(x, z) => this.city.T(x, z), buf:this.sb }, this.list); }
  /** q: { i, j, meta, buf } straight out of the pack */
  make(q) {
    whole(q); const G = this.ground, g = G.make(q), h = this.houses.make(q), solid = [], quads = L => { const P = new Float32Array(L.length*12), I = new Uint32Array(L.length*6); L.forEach((q, n) => { q.forEach((p, i) => P.set(p, n*12+i*3)); I.set([0,1,2,0,2,3].map(v => v+n*4), n*6); }); return [P, I]; };
    for (const t of G.tiles) if (t.ix.length) cut(t.P, t.ix, solid, 'ground', .8); cut(...quads([...G.wallTris, ...G.fenceTris]), solid, undefined, .4); for (const c of h.solid) solid.push({ ...c, tag:'building', friction:.45 }); delete h.solid; G.tiles = G.wallTris = G.fenceTris = null; for (const k of DROP) delete q.buf[k]; return { key:q.key, meta:q.meta, buf:q.buf, ground:g, houses:h, solid };
  }
}
/** the arrays of a result, to hand them over without a copy */
export function arrays(o, out = new Set()) { if (ArrayBuffer.isView(o)) out.add(o.buffer); else if (Array.isArray(o)) { if (typeof o[0] === 'object') for (const v of o) arrays(v, out); } else if (o && typeof o === 'object') for (const k in o) arrays(o[k], out); return out; }
