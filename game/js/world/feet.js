// Trees grow out of the ground instead of standing on it. Where a trunk comes out of paving there is a pit: the stones are cut open along the street, a frame holds them, soil, leaves,
// red tuff or pebbles lie in it a little lower. In yards and on car parks a low border goes around a bed, in lawns the grass gives way to bare earth.
// Made with the ground of a quarter (world/ground.js, in the worker). What stands where comes from tools/map/feet.py: tu kind of ground, th its height, ta direction of the kerb, td distance to it.
import { hash } from '../core/util.js';
const PAVED = new Set([2, 3, 4, 8, 12, 13, 25, 32, 33]), HARD = new Set([...PAVED, 5, 7, 34, 35]), GRASS = new Set([6]);
/** half width of a trunk of size 1 at the ground, roots included (plants.js, MIX); 7 and 8 are shrubs: share of the crown */
const TRUNK = [.62, .38, .46, .36, .50, .42, .33, 0, 0, .24, .33, .36], SHRUB = [0, 0, 0, 0, 0, 0, 0, .74, .86];
/** kinds of ground that only occur here: leaves, dark earth, red tuff, pebbles. [picture, colour], read by Ground.meshes */
export const SOIL = { 41:[7, [232,212,186]], 42:[7, [150,126,102]], 43:[19, [206,112,84]], 44:[5, [236,226,206]], 45:[65, [216,212,204]], 46:[65, [120,120,122]], 47:[65, [200,197,190]] };
const LEAVES = 41, EARTH = 42, TUFF = 43, PEBBLE = 44, STONE = 45, GRANITE = 46, BORDER = 47;
/** what is made of the ground around a plant: 'pit' paving, 'bed' yard, 'island' car park, 'lawn', or nothing */
const sort = (u, shrub) => PAVED.has(u) ? shrub ? 'bed' : 'pit' : u === 34 ? 'bed' : u === 35 ? 'island' : u === 6 ? 'lawn' : null;
/** height of the earth over the terrain where a plant comes out of it */
export function footing(u, th, shrub) { const h = u === undefined ? .14 : th/100, k = u === undefined || u === 255 ? null : sort(u, shrub); return k === 'bed' ? h+.05 : k === 'island' ? h+.09 : k ? h-.01 : h-.03; }
/** the plants of a quarter and of the rim of its neighbours. list: quarters of the base pack [i, j, ...], b: its buffers */
export function around(list, b, q) {
  const L = [], M = 2.2; if (!b?.tu) return L;
  for (let k = 0, t = 0; k < list.length; t += b.tn[k++]) { const [i, j] = list[k]; if (Math.abs(i-q.i) > 1 || Math.abs(j-q.j) > 1) continue; const X = i*256, Z = -j*256; for (let e = t; e < t+b.tn[k]; e++) { const x = X+b.tp[e*2]/20, z = Z-b.tp[e*2+1]/20; if (x > q.x0-M && x < q.x1+M && z > q.z0-M && z < q.z1+M) L.push({ x, z, k:b.tk[e], s:b.ts[e]/1000, u:b.tu[e], h:b.th[e]/100, a:b.ta[e]/256*Math.PI/2, d:b.td[e]/100 }); } }
  const cell = new Map(); for (const t of L) { const k = Math.floor(t.x/4)*8192+Math.floor(t.z/4); (cell.get(k) || cell.set(k, []).get(k)).push(t); }
  for (const t of L) { t.near = 9; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const o of cell.get((Math.floor(t.x/4)+i)*8192+Math.floor(t.z/4)+j) || []) if (o !== t) t.near = Math.min(t.near, Math.hypot(o.x-t.x, o.z-t.z)); }
  return L.map(pit).filter(p => p);
}
export function pit(t) {
  const shrub = t.k === 7 || t.k === 8, w = sort(t.u, shrub); if (!w) return null; const r = shrub ? SHRUB[t.k]*Math.min(1.5, Math.max(.5, t.s)) : (TRUNK[t.k] ?? .36)*Math.min(1.45, Math.max(.55, t.s)), h = hash(Math.floor(t.x/70), Math.floor(t.z/70)), h1 = hash(Math.round(t.x*7), Math.round(t.z*7)), half = t.near/2;
  if (w === 'lawn') { const R = Math.min(shrub ? r : r+.42+.35*h1, half, t.d < 2.5 ? (t.d-.17)/1.05 : 9); if (R < .28) return null; const p = []; for (let i = 0; i < 9; i++) { const a = i/9*6.28318+h1*6, f = R*(.82+.36*hash(i*13+Math.round(t.x*5), Math.round(t.z*5))); p.push(t.x+Math.cos(a)*f, t.z+Math.sin(a)*f); } return box({ w, x:t.x, z:t.z, h:t.h, p, ok:GRASS, soil:shrub ? 150 : 255 }); }
  // the street runs along c, s; the kerb lies on the side of -n or +n: a pit keeps clear of it on both
  const c = Math.cos(t.a), s = -Math.sin(t.a), f = w === 'pit' ? h < .3 ? .035 : .085 : w === 'bed' ? .10 : .12; let a = w === 'pit' ? Math.max(.46, r+.13) : w === 'bed' ? Math.max(.55, r+(shrub ? .05 : .30+.25*h1)) : Math.max(.55, r+.20); a = Math.min(a, half/1.42-f); if (t.d < 2.5) a = Math.min(a, Math.max(r*.8, t.d-.18-f)); if (a < .22) return null;
  const sq = e => [-e, -e, e, -e, e, e, -e, e].map((_, i, q) => i & 1 ? t.z+q[i-1]*s+q[i]*c : t.x+q[i]*c-q[i+1]*s), low = h < .3 ? 0 : -.035, kind = w === 'pit' ? h < .3 ? PEBBLE : h < .55 ? TUFF : h1 < .25 ? EARTH : LEAVES : h1 < .3 ? TUFF : h1 < .62 ? EARTH : LEAVES;
  return box({ w, x:t.x, z:t.z, h:t.h, p:sq(a+f), in:sq(a), ok:HARD, kind, frame:w === 'pit' ? h < .55 ? GRANITE : STONE : BORDER, up:w === 'pit' ? 0 : w === 'bed' ? .10 : .14, soil:w === 'pit' ? low : w === 'bed' ? .04 : .08 });
}
const box = o => { const X = o.p.filter((_, i) => !(i & 1)), Z = o.p.filter((_, i) => i & 1); o.x0 = Math.min(...X); o.x1 = Math.max(...X); o.z0 = Math.min(...Z); o.z1 = Math.max(...Z); let s = 0; for (let i = 0, n = X.length; i < n; i++) s += X[i]*Z[(i+1)%n]-X[(i+1)%n]*Z[i]; if (s > 0) { o.p = turn(o.p); if (o.in) o.in = turn(o.in); } return o; }, turn = p => { const q = []; for (let i = p.length-2; i >= 0; i -= 2) q.push(p[i], p[i+1]); return q; };
/** what lies in the pits of a tile, added to its corners: frame, sides, earth. T = height of the terrain; soil (t.S): share of bare earth, or how deep in the shade of the trunk */
export function fill(t, pits, T) {
  const V = [], I = [], n = t.L.length, put = (x, z, h, l, s = 0) => (V.push([x, T(x, z)+h, z, h, l, s]), n+V.length-1), tri = (a, b, c) => I.push(a, b, c);
  for (const o of pits) {
    if (Math.floor(o.x/128) !== t.i || Math.floor(-o.z/128) !== t.j) continue; const N = o.p.length/2;
    if (o.w === 'lawn') { const c = put(o.x, o.z, o.h+.015, 6, o.soil), R = []; for (let i = 0; i < N; i++) R.push(put(o.p[i*2], o.p[i*2+1], o.h, 6)); for (let i = 0; i < N; i++) tri(c, R[i], R[(i+1)%N]); continue; }
    const top = o.h+o.up, low = o.h+o.soil, p = o.p, q = o.in, ring = i => { const j = (i+1)%N, A = put(p[i*2], p[i*2+1], top, o.frame), B = put(p[j*2], p[j*2+1], top, o.frame), C = put(q[j*2], q[j*2+1], top, o.frame), D = put(q[i*2], q[i*2+1], top, o.frame); tri(A, B, C); tri(A, C, D);
      const wall = (x0, z0, x1, z1, u, d) => { const A = put(x0, z0, u, o.frame), B = put(x1, z1, u, o.frame), C = put(x1, z1, d, o.frame), D = put(x0, z0, d, o.frame); tri(A, D, C); tri(A, C, B); }; if (top > low+.004) wall(q[j*2], q[j*2+1], q[i*2], q[i*2+1], top, low-.02); if (o.up) wall(p[i*2], p[i*2+1], p[j*2], p[j*2+1], top, o.h-.02); };
    for (let i = 0; i < N; i++) ring(i); const c = put(o.x, o.z, low+(o.soil ? .03 : .004), o.kind, 255), R = []; for (let i = 0; i < N; i++) R.push(put(q[i*2], q[i*2+1], low, o.kind)); for (let i = 0; i < N; i++) tri(c, R[i], R[(i+1)%N]);
  }
  if (!I.length) return t; const m = n+V.length, P = new Float32Array(m*3), H = new Float32Array(m), L = new Uint8Array(m), S = new Uint8Array(m), ix = new Uint32Array(t.ix.length+I.length); P.set(t.P); H.set(t.H); L.set(t.L); if (t.S) S.set(t.S); V.forEach((v, i) => { P.set([v[0], v[1], v[2]], (n+i)*3); H[n+i] = v[3]; L[n+i] = v[4]; S[n+i] = v[5]; }); ix.set(t.ix); ix.set(I, t.ix.length); return { ...t, P, H, L, S, ix };
}
