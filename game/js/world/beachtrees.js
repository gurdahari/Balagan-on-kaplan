// Which trees stand on the strip: the palms of the aerial view and the trees of the municipal register in the place of those the map guesses.
// Asked by the plants (page) and by the ground (worker), which opens the paving and the lawn around their trunks (world/feet.js).
import { PALMS, NOTREE } from '../../data/beach.js';
import { PARK, TREES } from '../../data/park.js';
import { kind, UV, XZ } from './park.js';
import { pit } from './feet.js';
import { hash } from '../core/util.js';
const ALONG = 1.2593, ROW = PALMS.filter(p => p[1] < 990);   // direction of the coast on the map; the long row between Aviv beach and Frishman
let L = null;
/** [x, z, name of the plant, size, kind of tree of the map] */
export const trees = () => L ||= [...PALMS.map(([u, v], i) => [...XZ(u, v), 'washi', .92+.2*hash(i, 3), 5]), ...TREES.washi.map(([u, v], i) => [...XZ(u, v), 'washi', .80+.42*hash(i, 3), 5]), ...TREES.tamarisk.map(([u, v], i) => [...XZ(u, v), 'olive', 1.0+.45*hash(i, 4), 6])];
/** true where the map has a tree that does not stand there */
export function bare(x, z) {
  const [u, v] = UV(x, z); if (u < -80 || u > 150 || v < PARK.v[0] || v > 1410) return false; if (v < PARK.v[1]) return !!kind(u, v); if (u < 70 || u > 140 || v < -480) return false;
  if (v < 984) { let i = 1; while (i < ROW.length-1 && ROW[i][1] < v) i++; const a = ROW[i-1], b = ROW[i], r = a[0]+(b[0]-a[0])*Math.min(1, Math.max(0, (v-a[1])/(b[1]-a[1]))); if (Math.abs(u-r) < 7.5) return true; }
  return NOTREE.some(b => Math.abs(u-b[0]) < b[2] && Math.abs(v-b[1]) < b[3]);
}
/** the openings in the ground around those that stand in this tile (ground.js) */
export function feet(t) {
  const x0 = t.i*128, z1 = -t.j*128, M = trees().filter(([x, z]) => x > x0+.3 && x < x0+127.7 && z < z1-.3 && z > z1-127.7), out = []; if (!M.length) return out; const { P, H, L, ix } = t;
  for (const [x, z, , s, k] of M) {
    let u = -1, h = 0; for (let i = 0; i < ix.length; i += 3) { const a = ix[i]*3, b = ix[i+1]*3, c = ix[i+2]*3, d = (P[b]-P[a])*(z-P[a+2])-(P[b+2]-P[a+2])*(x-P[a]), e = (P[c]-P[b])*(z-P[b+2])-(P[c+2]-P[b+2])*(x-P[b]), f = (P[a]-P[c])*(z-P[c+2])-(P[a+2]-P[c+2])*(x-P[c]); if (d >= 0 && e >= 0 && f >= 0 || d <= 0 && e <= 0 && f <= 0) { u = L[ix[i]]; h = H[ix[i]]; break; } }
    if (u < 0 || h < 0) continue; let near = 2*Math.min(9, x-x0, x0+128-x, z1-z, z-z1+128)-.1; for (const o of M) if (o[0] !== x || o[1] !== z) near = Math.min(near, Math.hypot(o[0]-x, o[1]-z)); const p = pit({ x, z, k, s, u, h, a:ALONG, d:9, near }); if (p) out.push(p);
  }
  return out;
}
