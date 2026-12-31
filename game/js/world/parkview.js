// What stands in Charles Clore park: rows of stones, sails over the lawns, gym, playground, the round basins, trees (places in data/park.js, ground in park.js, sources in docs/handover/sea.md).
import { Geo } from '../render/shared.js';
import { hash } from '../core/util.js';
import { stones, UV } from './park.js';
import { SHADES, FLOORS, MACHINES, BENCHES, ROUND } from '../../data/park.js';
const UP = .14;
/** a quarried block, half lengths 1: a cube with round edges, pushed in here and there; n = pieces of an edge */
export function block(s, n) {
  const g = new Geo(), W = (x, y, z) => { const a = Math.sin(x*2.1+s*5.3+y*1.3)*Math.sin(z*2.7+s*3.1)+.6*Math.sin(x*4.3-z*3.7+s*9.7+y*2.9); return a; }, at = (a, b, f) => { const p = [[1,b,-a],[-1,b,a],[a,1,-b],[a,-1,b],[a,b,1],[-a,b,-1]][f], r = Math.pow(Math.abs(p[0])**11+Math.abs(p[1])**11+Math.abs(p[2])**11, -1/11), k = r*(1+.065*W(...p)); return [p[0]*k, p[1]*k, p[2]*k]; };
  for (let f = 0; f < 6; f++) { const o = [], e = .02; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const a = i/n*2-1, b = j/n*2-1, p = at(a, b, f), q = at(a+e, b, f), r = at(a, b+e, f), x = q.map((c, k) => c-p[k]), y = r.map((c, k) => c-p[k]), N = [x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]], L = Math.hypot(...N) || 1, c = .55+.45*Math.min(1, Math.max(0, (p[1]+.9)/1.2)); o.push(g.v(...p, N[0]/L, N[1]/L, N[2]/L, 0, 0, [c, c, c], 0)); } for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = o[j*(n+1)+i], b = o[j*(n+1)+i+1], c = o[(j+1)*(n+1)+i+1], d = o[(j+1)*(n+1)+i]; g.i.push(a, b, c, a, c, d); } }
  return g.build();
}
const BLOCKS = 4;
/** the footpaths of the map in the park, by rows of 8 m: where one of them crosses a row of stones, or runs along inside it, the stones are left out */
function paths(g) {
  if (g.graph.park) return g.graph.park; const M = g.graph.park = new Map(), N = g.graph.pn; for (const p of N) { if (p.x > -2210 || p.z < 560) continue; const [u, v] = UV(p.x, p.z); for (const e of p.e) { const q = N[e.to], [u1, v1] = UV(q.x, q.z), L = Math.hypot(u1-u, v1-v); if (e.t || L < .05) continue; const s = [u, v, (u1-u)/L, (v1-v)/L, L]; for (let r = Math.floor((Math.min(v, v1)-2)/8), z = Math.floor((Math.max(v, v1)+2)/8); r <= z; r++) (M.get(r) || M.set(r, []).get(r)).push(s); } } return M;
}
const walked = (M, u, v, a, l, d) => { const L = M.get(Math.floor(v/8)); if (L) for (const [x, y, dx, dy, n] of L) { const s = (u-x)*dx+(v-y)*dy; if (s < -.5 || s > n+.5) continue; const c = Math.abs(Math.sin(a)*dy-Math.cos(a)*dx); if (Math.abs((u-x)*dy-(v-y)*dx) < .42+l*c+d*(1-c)) return true; } return false; };
/** the stones of a quarter as fields of world/field.js */
export function* rows(g, q, own, solid) {
  const mat = g.sea?.rocks?.mat; if (!mat) return; const low = g.R.preset === 'low', kinds = g.blocks ||= Array.from({ length:BLOCKS }, (_, v) => [[low ? 14 : 30, low ? 2 : 4], [low ? 50 : 110, 2], [620, 1]].map(([far, n], i) => ({ far, parts:[{ geo:block(v+1, n), mat, cast:i < 2 }] })));
  const C = [[q.x0,q.z0],[q.x1,q.z0],[q.x1,q.z1],[q.x0,q.z1]].map(p => UV(...p)), A = i => [Math.min(...C.map(c => c[i])), Math.max(...C.map(c => c[i]))], [u0, u1] = A(0), [v0, v1] = A(1), W = paths(g), L = Array.from({ length:BLOCKS }, () => []), T = g.city, { edge } = T.lift;
  for (const _ of stones(u0, u1, v0, v1, (u, v, a, l, h, d, course, r) => {
    const x = -2166+.95186*u+.30650*v, z = .30650*u-.95186*v; if (x < q.x0 || x >= q.x1 || z < q.z0 || z >= q.z1 || course < 0 && walked(W, u, v, a, l, d)) return; let y; if (course >= 0) { const [t, f] = edge(v), s = (t-f)/4; h = s*.56; y = t-course*s-s*.47+(course ? 0 : .02); } else y = T.T(x, z)+h*.45; const w = .80+.24*hash(r*999, 3), k = hash(r*777, 5), yaw = a-.31151+Math.PI/2;
    L[Math.floor(r*BLOCKS*.999)].push({ x, y:y+UP, z, yaw, sx:l*1.02, sy:h, sz:d, v:r, c:[w*(.66+.04*k), w*(.60+.01*k), w*(.50-.03*k)] }); if (course < 0) solid('box', [x, y+UP, z, l*.9, h*.9, d*.9], yaw);
  })) yield;
  for (let v = 0; v < BLOCKS; v++) if (L[v].length) { own.K.push(g.fields.add('blocks', L[v], kinds[v], { rad:1.6, top:.9 })); yield; }
}

const TAU = Math.PI*2, PL = 62, CO = 8, WD = 12, ME = 26, RU = 25, GREY = [.46,.48,.49], BAND = [.72,.50,.16];
/** a sail between any number of posts: its edges are ropes that hang inwards, the cloth sinks a little towards the middle */
export function shade(B, [c, h, p]) {
  const n = p.length, m = 5, K = 3, G = B.G, u0 = p.reduce((s, a) => s+a[0], 0)/n, v0 = p.reduce((s, a) => s+a[1], 0)/n, g = Math.max(...p.map(a => B.y(a[0], a[1])[1])), at = (u, v, y) => { const q = B.y(u, v); q[1] = y; return q; }, H = a => g+h+(a[2] || 0), mid = p.reduce((s, a) => s+H(a), 0)/n-.10;
  const E = (i, t) => { const a = p[i], b = p[(i+1)%n], s = 4*t*(1-t), L = Math.hypot(b[0]-a[0], b[1]-a[1]), mu = (a[0]+b[0])/2, mv = (a[1]+b[1])/2, d = Math.hypot(u0-mu, v0-mv) || 1, f = Math.min(.45, L*.085)*s+.0, pull = .32*(1-s)/Math.max(1, Math.hypot(u0-a[0]-(b[0]-a[0])*t, v0-a[1]-(b[1]-a[1])*t)), u = a[0]+(b[0]-a[0])*t+(u0-mu)/d*f, v = a[1]+(b[1]-a[1])*t+(v0-mv)/d*f; return [u+(u0-u)*pull, v+(v0-v)*pull, H(a)+(H(b)-H(a))*t-.14*s]; };
  const P = (i, t, r) => { const e = E(i, t), k = r/K; return at(u0+(e[0]-u0)*k, v0+(e[1]-v0)*k, mid+(e[2]-mid)*k*k*(1.6-.6*k)); }, face = q => { const a = [q[1][0]-q[0][0], q[1][2]-q[0][2]], b = [q[2][0]-q[0][0], q[2][2]-q[0][2]], up = a[1]*b[0]-a[0]*b[1] > 0; if (!up) q.reverse(); const f = (L, col) => L.length === 4 ? G.quad(...L, col, PL) : G.quad(L[0], L[1], L[2], L[2], col, PL); f(q, c); f(q.map(e => [e[0], e[1]-.02, e[2]]).reverse(), c.map(w => w*.72)); };
  for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) for (let r = 0; r < K; r++) { const a = k/m, b = (k+1)/m; if (r) face([P(i, a, r), P(i, a, r+1), P(i, b, r+1), P(i, b, r)]); else face([P(i, a, 0), P(i, a, 1), P(i, b, 1)]); }
  for (const [u, v, w = 0] of p) { const k = Math.round(u*2)+','+Math.round(v*2), S = B.poles ||= new Set(); if ([...S].some(q => { const [a, b] = q.split(',').map(Number); return Math.abs(a-u*2)+Math.abs(b-v*2) < 1.6; })) continue; S.add(k); post(B, u, v, g+h+w); }
}
/** round grey post with two bands of yellow wood and a cap like a hat */
function post(B, u, v, top) { const [x, y, z] = B.y(u, v, -.2), G = B.G; G.cyl(x, y, z, .10, .09, top-y+.12, 8, GREY, PL, false); G.cyl(x, top-.02, z, .15, .13, .20, 8, GREY, PL); for (const h of [1.55, 1.85]) G.cyl(x, y+h, z, .115, .115, .13, 8, BAND, PL, false); B.solid.push(['cyl', [x, y+1.7, z, .11, 1.6], 0]); }
const circle = (B, u, v, r0, r1, col, l, h, a0 = 0, a1 = 1) => { const n = Math.max(10, Math.round(r1*5*(a1-a0))), P = r => Array.from({ length:n+1 }, (_, i) => { const a = (a0+(a1-a0)*i/n)*TAU; return [u+Math.cos(a)*r, v+Math.sin(a)*r]; }), R = Math.max(1, Math.ceil((r1-r0)/3)); r0 = Math.max(.04, r0); for (let k = 0; k < R; k++) B.band(P(r0+(r1-r0)*k/R), P(r0+(r1-r0)*(k+1)/R), col, l, h); }, rim = (B, u, v, r, w, h, col, a0 = 0, a1 = 1) => { const n = Math.max(8, Math.round(r*2.6*(a1-a0))), at = (r, i, h) => { const a = (a0+(a1-a0)*i/n)*TAU; return B.y(u+Math.cos(a)*r, v+Math.sin(a)*r, h); }; for (let i = 0; i < n; i++) { const q = (a, b, c, d) => B.G.quad(a, b, c, d, col, CO); q(at(r+w, i, h), at(r+w, i+1, h), at(r, i+1, h), at(r, i, h)); q(at(r+w, i, -.2), at(r+w, i+1, -.2), at(r+w, i+1, h), at(r+w, i, h)); q(at(r, i+1, -.2), at(r, i, -.2), at(r, i, h), at(r, i+1, h)); } };
/** the round floors: gym, playground, circle of stone, the two basins, the arena with its rows of seats */
const MADE = {
  gym(B, [u, v, r]) { circle(B, u, v, 0, r, [.60,.44,.17], RU, .02); circle(B, u, v, .1, r*.62, [.40,.10,.09], RU, .026, .1, .72); circle(B, u, v, r*.55, r-.2, [.10,.30,.36], RU, .026, .30, .62); circle(B, u, v, r*.3, r-.4, [.42,.11,.10], RU, .026, .93, 1.12); },
  play(B, [u, v, r]) { circle(B, u, v, 0, r, [.09,.26,.40], RU, .02); circle(B, u, v, .1, r*.55, [.42,.11,.10], RU, .026, .25, .8); circle(B, u, v, r*.4, r-.3, [.45,.12,.10], RU, .026, .36, .55); circle(B, u, v, r*.45, r-.2, [.62,.44,.15], RU, .026, .72, .98); circle(B, u, v, r*.5, r-.3, [.44,.12,.11], RU, .026, .06, .2); },
  rings(B, [u, v, r]) { for (const q of [3.2, 5.6, 8.4, 11.6]) circle(B, u, v, q-.16, q+.16, [.52,.44,.34], CO, .02); circle(B, u, v, 0, .8, [.55,.47,.37], CO, .02); },
  basin(B, [u, v, r]) {
    circle(B, u, v, 0, r, [.44,.80,.76], CO, .02); const y = (a, b) => B.band(a, b, [.17,.46,.66], CO, .026), L = []; for (let i = 0; i <= 24; i++) { const q = v-r+i*r/12, w = Math.sqrt(Math.max(0, r*r-(q-v)**2))-.05; L.push([[u-w, q], [Math.max(u-w, Math.min(u+w, u-3.4-(q-v+r)*.11)), q]]); } y(L.map(p => p[0]), L.map(p => p[1]));
    const t = (a, b) => B.band(a, b, [.40,.33,.27], PL, .032); for (const s of [-1, 1]) t([[u-9.6+s*2.2-.55, v-10],[u-9.2+s*2.2-.55-1.2, v+9]], [[u-9.6+s*2.2+.55, v-10],[u-9.2+s*2.2+.55-1.2, v+9]]); circle(B, u-9.6, v-10, 1.65, 2.75, [.40,.33,.27], PL, .032, .5, 1); rim(B, u, v, r, .55, .32, [.84,.82,.76]);
  },
  round(B, [u, v, r]) { circle(B, u, v, 0, r, [.44,.62,.86], CO, .02); circle(B, u, v, 1.2, 1.7, [.70,.82,.94], CO, .026); rim(B, u, v, r, .4, .25, [.84,.82,.76]); },
  arena(B, [u, v, r]) { circle(B, u, v, 0, r, [.78,.63,.49], 5, .02); circle(B, u, v, r-4.6, r, [.50,.50,.48], CO, .026, .42, .66); for (let k = 0; k < 3; k++) rim(B, u, v, r+.6+k*.95, .9, .35+k*.38, [.88,.86,.80], .52, .845); rim(B, u, v, r, .35, .45, [.86,.84,.78], .36, .52); },
};
/** the round house without guests: white wall, white ring for a roof on thin posts, wooden rows towards the sea */
function manta(B, [u, v, r, R, a0, a1]) {
  const G = B.G, W = [.84,.83,.79], n = 36, y = B.y(u, v)[1], at = (q, i, h) => { const a = i/n*TAU, p = B.y(u+Math.cos(a)*q, v+Math.sin(a)*q); p[1] = y+h; return p; };
  for (let i = 0; i < n; i++) { const j = i+1, w = i%6 === 3 ? [.16,.17,.18] : W; G.quad(at(r, i, -.3), at(r, j, -.3), at(r, j, 3.1), at(r, i, 3.1), w, PL); G.quad(at(R, i, 3.1), at(R, j, 3.1), at(R, j, 3.45), at(R, i, 3.45), W, PL); G.quad(at(R, i, 3.45), at(R, j, 3.45), at(r-.4, j, 3.45), at(r-.4, i, 3.45), W, CO); G.quad(at(R, j, 3.1), at(R, i, 3.1), at(r, i, 3.1), at(r, j, 3.1), W.map(c => c*.8), PL); G.tri(at(r-.4, i, 3.2), at(r-.4, j, 3.2), at(0, 0, 3.2), [.17,.17,.18], PL); if (i%3 === 0) { const p = at(R-.35, i, -.2); G.cyl(p[0], p[1], p[2], .09, .09, 3.3, 8, W, PL, false); } }
  for (let i = 0; i < 12; i++) { const a = i/12*TAU, c = Math.cos(a)*r*.8, s = Math.sin(a)*r*.8, p = B.y(u+c, v+s), q = B.y(u-c, v-s); p[1] = q[1] = y+3.32; if (i < 6) G.bar(p, q, .06, [.30,.29,.27], PL, 4); } const [X, , Z] = B.y(u, v); B.solid.push(['cyl', [X, y+1.6, Z, r, 1.7], 0]);
  const m = 22; for (const [q, h, d] of [[17.4,.42,.55],[19.4,.42,.55],[21.4,.42,.55],[23.35,1.05,.08]]) for (let k = 0; k < m; k++) { const b = (a0+(a1-a0)*(k+.5)/m)/57.2958, l = (a1-a0)/m/57.2958*q, p = B.y(u+Math.cos(b)*q, v+Math.sin(b)*q), yaw = Math.atan2(-.30650, .95186)+b; if (h > 1) { const e = B.y(u+Math.cos(b)*q, v+Math.sin(b)*q, h); G.box(e[0], e[1]-.05, e[2], .12, .05, l, [.50,.36,.24], WD, yaw); for (const g of [.35,.7]) G.box(p[0], p[1]+g, p[2], .03, .03, l, GREY, ME, yaw); G.box(p[0], p[1]-.1, p[2], .07, h, .07, GREY, PL, yaw); B.box([p[0], p[1]+.55, p[2]], .06, .6, l/2, yaw); } else if (k%6 !== 5) { G.box(p[0], p[1]+h-.07, p[2], d, .07, l*.98, [.48,.35,.24], WD, yaw); G.box(p[0], p[1]-.05, p[2], d*.7, h-.02, l*.9, [.34,.25,.18], WD, yaw); B.box([p[0], p[1]+h/2, p[2]], d/2, h/2, l/2, yaw); } }
}
/** everything of the park that is one mesh per quarter: job(u, v, f) */
export function parkJobs(job) { for (const s of SHADES) job(s[2][0][0], s[2][0][1], B => shade(B, s)); for (const k in FLOORS) job(FLOORS[k][0], FLOORS[k][1], B => MADE[k](B, FLOORS[k])); job(ROUND[0], ROUND[1], B => manta(B, ROUND)); }
/** what stands alone: put(kind, u, v, turn, shape, colour) */
export function parkThings(put) { for (const [u, v, a, q] of MACHINES) put('machine', u, v, a, q, [.20,.20,.21]); for (const [u, v, a] of BENCHES) put('bench', u, v, a, 0, [.17,.15,.13]); }
