// What stands in Charles Clore park: rows of stones, sails over the lawns, gym, playground, the round basins, trees (places in data/park.js, ground in park.js, sources in docs/handover/sea.md).
import { Geo } from '../render/shared.js';
import { hash } from '../core/util.js';
import { stones, UV } from './park.js';
const UP = .14;
/** a quarried block, half lengths 1: a cube with round edges, pushed in here and there; n = pieces of an edge */
export function block(s, n) {
  const g = new Geo(), W = (x, y, z) => { const a = Math.sin(x*2.1+s*5.3+y*1.3)*Math.sin(z*2.7+s*3.1)+.6*Math.sin(x*4.3-z*3.7+s*9.7+y*2.9); return a; }, at = (a, b, f) => { const p = [[1,b,-a],[-1,b,a],[a,1,-b],[a,-1,b],[a,b,1],[-a,b,-1]][f], r = Math.pow(Math.abs(p[0])**7+Math.abs(p[1])**7+Math.abs(p[2])**7, -1/7), k = r*(1+.05*W(...p)); return [p[0]*k, p[1]*k, p[2]*k]; };
  for (let f = 0; f < 6; f++) { const o = [], e = .02; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const a = i/n*2-1, b = j/n*2-1, p = at(a, b, f), q = at(a+e, b, f), r = at(a, b+e, f), x = q.map((c, k) => c-p[k]), y = r.map((c, k) => c-p[k]), N = [x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]], L = Math.hypot(...N) || 1, c = .55+.45*Math.min(1, Math.max(0, (p[1]+.9)/1.2)); o.push(g.v(...p, N[0]/L, N[1]/L, N[2]/L, 0, 0, [c, c, c], 0)); } for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = o[j*(n+1)+i], b = o[j*(n+1)+i+1], c = o[(j+1)*(n+1)+i+1], d = o[(j+1)*(n+1)+i]; g.i.push(a, b, c, a, c, d); } }
  return g.build();
}
const BLOCKS = 4;
/** the stones of a quarter as fields of world/field.js */
export function* rows(g, q, own, solid) {
  const mat = g.sea?.rocks?.mat; if (!mat) return; const low = g.R.preset === 'low', kinds = g.blocks ||= Array.from({ length:BLOCKS }, (_, v) => [[low ? 14 : 30, low ? 2 : 4], [low ? 50 : 110, 2], [620, 1]].map(([far, n], i) => ({ far, parts:[{ geo:block(v+1, n), mat, cast:i < 2 }] })));
  const C = [[q.x0,q.z0],[q.x1,q.z0],[q.x1,q.z1],[q.x0,q.z1]].map(p => UV(...p)), A = i => [Math.min(...C.map(c => c[i])), Math.max(...C.map(c => c[i]))], [u0, u1] = A(0), [v0, v1] = A(1), L = Array.from({ length:BLOCKS }, () => []), T = g.city, { edge } = T.lift;
  for (const _ of stones(u0, u1, v0, v1, (u, v, a, l, h, d, course, r) => {
    const x = -2166+.95186*u+.30650*v, z = .30650*u-.95186*v; if (x < q.x0 || x >= q.x1 || z < q.z0 || z >= q.z1) return; let y; if (course >= 0) { const [t, f] = edge(v), s = (t-f)/4; h = s*.56; y = t-course*s-s*.47+(course ? 0 : .02); } else y = T.T(x, z)+h*.45; const w = .80+.24*hash(r*999, 3), k = hash(r*777, 5), yaw = a-.31151+Math.PI/2;
    L[Math.floor(r*BLOCKS*.999)].push({ x, y:y+UP, z, yaw, sx:l*1.02, sy:h, sz:d, v:r, c:[w*(.50+.03*k), w*(.455+.01*k), w*(.375-.02*k)] }); if (course < 0) solid('box', [x, y+UP, z, l*.9, h*.9, d*.9], yaw);
  })) yield;
  for (let v = 0; v < BLOCKS; v++) if (L[v].length) { own.K.push(g.fields.add('blocks', L[v], kinds[v], { rad:1.6, top:.9 })); yield; }
}
