// Boats of the marina, hulls drawn through a few frames, and what stands on the piers. boat(g, q, v): the bow along +z, water line at y 0, metres; q 2 near, 1 middle, 0 far.
// The layer of a corner is its gloss here: 0..99 = roughness in hundredths, +100 = takes the colour of the covers of this boat (material `boat` below).
import { std } from '../render/shared.js';
import { ell } from './beachkit.js';
const W = [.84,.85,.84], DK = [.70,.71,.69], TEAK = [.44,.34,.23], GLAS = [.018,.022,.028], ALU = [.58,.60,.62], INK = [.03,.03,.035], GREY = [.36,.37,.38], NET = [.09,.09,.10], ONE = [1,1,1], ROPE = [.50,.47,.40], CREAM = [.74,.69,.58], WOOD = [.30,.15,.07], ORANGE = [.80,.17,.03], ANTI = [[.04,.06,.15],[.30,.035,.03],[.05,.05,.055]];
const HU = 20, DE = 66, GL = 5, CL = 192, ME = 32, TX = 85;
/** the material of the boats: gloss out of the layer, colour of the covers out of the copy (aI), and they roll a little on the water (aI.w 1 = stands on land) */
export const boatMat = () => std({ vertexColors:true }, { key:'boat', vs:'attribute vec4 aI; attribute float aL; uniform float uTime; varying float vG;', vmain:`{ float l=aL; if(l>99.5){ vColor.rgb*=aI.rgb; l-=100.; } vG=l*.01; if(aI.w<.5){ vec4 o=instanceMatrix[3]; float p=o.x*.37+o.z*.23,a=.013*sin(uTime*.83+p)+.007*sin(uTime*1.71+p*2.3),b=.004*sin(uTime*.61+p*1.7); transformed=vec3(transformed.x+transformed.y*a,transformed.y-transformed.x*a+transformed.z*b+.035*sin(uTime*.72+p*1.3),transformed.z-transformed.y*b); } }`, fs:'varying float vG;', rough:'roughnessFactor=vG;' });
/** surface through the points P[along][up], on the side x*s, smooth light */
function skin(g, P, col, l, s = 1) {
  const n = P.length, m = P[0].length, o = g.count; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const p = P[i][j], a = P[Math.min(n-1, i+1)][j], b = P[Math.max(0, i-1)][j], c = P[i][Math.min(m-1, j+1)], d = P[i][Math.max(0, j-1)], ax = a[0]-b[0], ay = a[1]-b[1], az = a[2]-b[2], cx = c[0]-d[0], cy = c[1]-d[1], cz = c[2]-d[2]; const x = cy*az-cz*ay, y = cz*ax-cx*az, z = cx*ay-cy*ax, k = Math.hypot(x, y, z) || 1; g.v(p[0]*s, p[1], p[2], x/k*s, y/k, z/k, i/n, j/m, col, l); }
  for (let i = 0; i+1 < n; i++) for (let j = 0; j+1 < m; j++) { const A = o+i*m+j, B = A+m, C = B+1, D = A+1; s > 0 ? g.i.push(A, D, B, B, D, C) : g.i.push(A, B, D, B, C, D); }
}
const both = (g, P, col, l) => { skin(g, P, col, l, 1); skin(g, P, col, l, -1); };
/** frames [z, half beam, height of the deck, half beam at the water, z at the water] at n places from stern to bow */
const mid = (F, z) => { let i = 1; while (i < F.length-1 && F[i][0] < z) i++; const a = F[i-1], b = F[i], t = Math.max(0, Math.min(1, (z-a[0])/(b[0]-a[0]))); return [z, ...[1,2,3].map(k => a[k]+(b[k]-a[k])*t), (a[4] ?? a[0])+((b[4] ?? b[0])-(a[4] ?? a[0]))*t]; };
const frames = (F, n) => { const a = F[0][0], b = F.at(-1)[0], L = []; for (let i = 0; i < n; i++) { const t = i/(n-1); L.push(mid(F, a+(b-a)*(1-Math.pow(1-t, 1.25)))); } return L; };
/** the hull with its paint under water, a line below the edge and the deck; o = { col, anti, line, deck, dl, cx: middle of this hull } */
function hull(g, F, n, q, o = {}) {
  const S = frames(F, n), X = o.cx || 0, sh = P => P.map(r => r.map(p => [p[0]+X, p[1], p[2]])), side = (rows, col, l) => { for (const s of [1, -1]) { const o0 = g.count; skin(g, S.map(f => rows.map(r => r(f))), col, l, s); if (X) for (let i = o0; i < g.count; i++) g.p[i*3] += X; } };
  const at = (t, h) => f => { const y = f[2]*t+h, k = Math.max(0, Math.min(1, y/f[2])), e = Math.pow(k, .7); return [f[3]+(f[1]-f[3])*e, y, f[4]+(f[0]-f[4])*k]; };
  side([f => [f[3]*.74, -.42, f[4]-.10], f => [f[3]*.97, 0, f[4]], at(0, .10)], o.anti || ANTI[0], 60); side([at(0, .10), at(.55, 0), at(1, 0)], o.col || W, o.gl ?? HU); if (q && o.line) side([f => { const p = at(.80, 0)(f); return [p[0]+.012, p[1], p[2]]; }, f => { const p = at(.88, 0)(f); return [p[0]+.012, p[1], p[2]]; }], o.line === 1 ? ONE : o.line, o.line === 1 ? 130 : 30);
  const f = S[0], t = at(0, .10)(f), u = at(1, 0)(f); g.quad([X-u[0], u[1], u[2]], [X+u[0], u[1], u[2]], [X+t[0], t[1], t[2]], [X-t[0], t[1], t[2]], o.col || W, HU); g.quad([X-t[0], t[1], t[2]], [X+t[0], t[1], t[2]], [X+f[3]*.74, -.42, f[4]], [X-f[3]*.74, -.42, f[4]], o.anti || ANTI[0], 60);
  for (let i = 0; i+1 < S.length; i++) { const a = S[i], b = S[i+1]; if (o.open && a[0] < o.open) { const w = o.rim || .2; for (const s of [-1, 1]) { const A = [X+s*a[1],a[2],a[0]], B = [X+s*b[1],b[2],b[0]], C = [X+s*Math.max(0, b[1]-w),b[2],b[0]], D = [X+s*Math.max(0, a[1]-w),a[2],a[0]]; s < 0 ? g.quad(A, B, C, D, o.deck || DK, DE) : g.quad(D, C, B, A, o.deck || DK, DE); const c = [C[0],.22,C[2]], d = [D[0],.22,D[2]]; s < 0 ? g.quad(D, C, c, d, o.inn || DK, DE) : g.quad(d, c, C, D, o.inn || DK, DE); } g.quad([X-b[1]+w,.24,b[0]], [X+b[1]-w,.24,b[0]], [X+a[1]-w,.24,a[0]], [X-a[1]+w,.24,a[0]], o.floor || GREY, 80); continue; } g.quad([X-b[1],b[2],b[0]], [X+b[1],b[2],b[0]], [X+a[1],a[2],a[0]], [X-a[1],a[2],a[0]], o.deck || DK, o.dl || DE); }
  return z => mid(F, z);
}
/** a house on the deck: S = [[z, half width below, y below, half width above, y above], ...] from aft to fore */
function house(g, S, col, l = 30, roof = col) {
  both(g, S.map(s => [[s[1],s[2],s[0]], [s[1]*.35+s[3]*.65,s[2]*.35+s[4]*.65,s[0]], [s[3],s[4],s[0]]]), col, l); for (let i = 0; i+1 < S.length; i++) { const a = S[i], b = S[i+1]; for (const s of [-1, 1]) { const A = [s*a[3],a[4],a[0]], B = [s*b[3],b[4],b[0]], C = [0,b[4]+.05,b[0]], D = [0,a[4]+.05,a[0]]; s < 0 ? g.quad(B, C, D, A, roof, l) : g.quad(C, B, A, D, roof, l); } }
  const a = S[0], b = S.at(-1); g.quad([-a[1],a[2],a[0]], [-a[3],a[4],a[0]], [a[3],a[4],a[0]], [a[1],a[2],a[0]], col, l); g.quad([-b[1],b[2],b[0]], [b[1],b[2],b[0]], [b[3],b[4],b[0]], [-b[3],b[4],b[0]], col, l);
}
/** a dark band of windows in the side of a house between z0 and z1, from f0 to f1 of its height */
function panes(g, S, z0, z1, f0, f1, n = 4) { const at = z => { let i = 1; while (i < S.length-1 && S[i][0] < z) i++; const a = S[i-1], b = S[i], t = (z-a[0])/(b[0]-a[0]); return a.map((v, k) => v+(b[k]-v)*t); }, P = []; for (let i = 0; i <= n; i++) { const s = at(z0+(z1-z0)*i/n), c = f => [s[1]+(s[3]-s[1])*f+.02, s[2]+(s[4]-s[2])*f, s[0]], e = i === 0 || i === n ? .18 : 0; P.push([c(f0+(f1-f0)*e), c(f1-(f1-f0)*e)]); } both(g, P, GLAS, GL); }
/** cloth over hoops [[z, y at the edge, half width, rise], ...], seen from both sides */
function cloth(g, R, n, col = ONE, l = CL) { const P = R.map(([z, y, w, h]) => Array.from({ length:n+1 }, (_, i) => { const a = Math.PI*i/n; return [w*Math.cos(a), y+h*Math.sin(a), z]; })); skin(g, P, col, l, 1); const o = g.count, i0 = g.i.length; skin(g, P, col.map(c => c*.55), l, 1); for (let i = i0; i < g.i.length; i += 3) { const t = g.i[i]; g.i[i] = g.i[i+1]; g.i[i+1] = t; } for (let i = o; i < g.count; i++) { for (let k = 0; k < 3; k++) g.n[i*3+k] *= -1; g.p[i*3+1] -= .012; } }
const ring = (g, x, y, z, r, n, t, col, l) => { for (let i = 0; i < n; i++) { const a = i/n*6.2832, b = (i+1)/n*6.2832; g.bar([x+Math.cos(a)*r, y+Math.sin(a)*r, z], [x+Math.cos(b)*r, y+Math.sin(b)*r, z-.0001], t, col, l, 3); } };
/** posts and two wires along both edges of the deck */
function wires(g, at, z0, z1, n) { for (const s of [-1, 1]) for (let i = 0; i <= n; i++) { const z = z0+(z1-z0)*i/n, a = at(z), p = [s*(a[1]-.05), a[2], z]; g.bar(p, [p[0], p[1]+.62, z], .013, ALU, ME, 4); if (i === n) continue; const y = z0+(z1-z0)*(i+1)/n, b = at(y); for (const h of [.33,.62]) g.bar([p[0], p[1]+h, z], [s*(b[1]-.05), b[2]+h, y], .006, ALU, ME, 3); } }
const fenders = (g, at, Z, col = INK) => { for (const s of [-1, 1]) for (const z of Z) { const a = at(z), x = s*(a[1]+.06); g.cyl(x, .28, z, .11, .11, .52, 7, col, 45); g.bar([x, .80, z], [x-s*.08, a[2]+.02, z], .008, ROPE, TX, 3); } };
/** mast with its boom, sail in a bag, rolled jib and wires; t = top, d = height of the foot */
function rig(g, q, { z, d, t, bow, by, stern, sy, w, boom, bh }) {
  g.cyl(0, d, z, .10, .075, t-d, q > 1 ? 8 : q ? 5 : 3, ALU, ME); g.bar([0,by+.05,bow], [0,t*.93,z+.16], .055, W, 70, q > 1 ? 6 : 3); g.bar([0,bh,z-.08], [0,bh+.12,z-boom], .07, ALU, ME, q > 1 ? 6 : 3); ell(g, 0, bh+.18, z-.15-boom*.47, .16, .30, boom*.50, q > 1 ? 9 : 5, q > 1 ? 5 : 2, ONE, CL, -.9); if (!q) return;
  g.bar([0,t,z], [0,sy,stern], .011, ALU, ME, 3); for (const s of [-1, 1]) { const h = d+(t-d)*.40, i = d+(t-d)*.70; g.bar([0,h,z], [s*w*.58,h,z-.12], .022, ALU, ME, 3); g.bar([0,i,z], [s*w*.42,i,z-.10], .02, ALU, ME, 3); g.bar([s*w,sy,z-.2], [s*w*.58,h,z-.12], .010, ALU, ME, 3); g.bar([s*w*.58,h,z-.12], [s*w*.42,i,z-.10], .010, ALU, ME, 3); g.bar([s*w*.42,i,z-.10], [0,t*.985,z], .010, ALU, ME, 3); }
  if (q > 1) { g.box(0, t-.02, z, .05, .30, .05, INK, 50); g.bar([0,t+.12,z], [0,t+.12,z+.5], .012, ALU, ME, 3); }
}
const YF = [[-6,1.46,1.02,1.16],[-4.4,1.80,1.00,1.46],[-2,1.95,1.00,1.66],[.5,1.88,1.05,1.50],[3,1.40,1.13,.98],[4.8,.74,1.21,.40],[6,.03,1.30,0,5.45]], WF = [[-6,1.0,1.75,.50,-5.2],[-4.6,1.70,1.45,1.35],[-2,2.05,1.22,1.85],[.8,2.0,1.22,1.72],[3.2,1.45,1.42,1.0],[5,.70,1.72,.36],[6,.05,1.95,0,5.1]], MF = [[-6.5,1.80,1.12,1.62],[-3,2.05,1.18,1.86],[.5,2.05,1.38,1.76],[3.5,1.52,1.64,1.04],[5.3,.78,1.85,.38],[6.5,.04,2.0,0,5.55]], SF = [[-3.1,.98,.70,.86],[-1,1.13,.74,.98],[1,1.02,.88,.76],[2.3,.60,1.0,.32],[3.1,.03,1.08,0,2.62]], KF = [[-6.25,.52,.46,.44],[-5.2,.68,.95,.50],[-3.4,.74,1.42,.52],[0,.74,1.46,.52],[3.5,.60,1.52,.38],[6.25,.03,1.62,0,5.9]], OF = [[-3.75,.03,.92,0,-3.2],[-2.6,.62,.70,.38],[-.8,.98,.58,.76],[.8,.98,.58,.76],[2.6,.62,.72,.38],[3.75,.03,.98,0,3.2]];
const KINDS = [
  /** sailing yacht, 12 x 3.9 m */
  (g, q) => {
    const at = hull(g, YF, [5,8,13][q], q, { line:1 }), S = [[-1.25,1.12,1.0,.94,1.54],[.6,1.12,1.03,.92,1.50],[2.4,.86,1.08,.64,1.40],[3.9,.46,1.15,.26,1.19]]; house(g, S, W, 32); if (q) { panes(g, S, -.9, 2.7, .30, .74); g.quad([-.36,1.06,-1.262], [-.36,1.50,-1.262], [.36,1.50,-1.262], [.36,1.06,-1.262], GLAS, GL); }
    for (const s of [-1, 1]) { g.box(s*1.22, 1.0, -3.1, .30, .36, 3.7, W, 40); g.box(s*.84, 1.0, -3.0, .46, .20, 3.3, TEAK, TX, 0, 31); } g.box(0, 1.0, -3.4, 1.24, .015, 4.2, TEAK, TX, 0, 16); g.box(0, 1.0, -5.55, 2.5, .02, .8, TEAK, TX, 0, 16);
    rig(g, q, { z:1.15, d:1.5, t:17.2, bow:5.72, by:1.32, stern:-5.85, sy:1.05, w:1.72, boom:4.9, bh:2.55 }); if (!q) { g.box(0, 2.72, -3.9, 2.3, .06, 2.2, ONE, CL); return; }
    cloth(g, [[-.72,1.50,1.06,.10],[-1.15,1.52,1.10,.50],[-1.75,1.52,1.14,.62]], q > 1 ? 9 : 5); cloth(g, [[-2.75,2.72,1.24,.14],[-3.9,2.78,1.28,.18],[-5.05,2.72,1.24,.14]], q > 1 ? 7 : 4); for (const s of [-1, 1]) for (const z of [-2.8,-5.0]) g.bar([s*1.22,1.36,-3.9], [s*1.24,2.72,z], .014, ALU, ME, 3);
    if (q < 2) return; wires(g, at, -5.6, 4.7, 6); { const a = at(4.7); for (const s of [-1, 1]) for (const h of [.33,.62]) g.bar([s*(a[1]-.05), a[2]+h, 4.7], [s*.06, 1.30+h, 6.0], .014, ALU, ME, 4); g.bar([0,1.28,5.98], [0,1.93,6.02], .014, ALU, ME, 4); } for (const s of [-1, 1]) { ring(g, s*.74, 1.82, -4.35, .42, 12, .014, INK, 40); g.box(s*.74, 1.0, -4.28, .20, .86, .16, W, 35); } g.box(0, 1.0, -2.9, .42, .62, .9, TEAK, TX); for (const [x, z] of [[0,3.0],[.42,1.9],[-.42,1.9],[0,.35]]) g.box(x, z > 2.5 ? 1.37 : 1.50, z, .46, .05, .46, GLAS, GL); g.box(0, 1.2, 4.9, .5, .03, .5, GLAS, 12);
    fenders(g, at, [-3.8,-1.2,1.6]); for (const s of [-1, 1]) for (const z of [-5.5,4.6]) g.box(s*(at(z)[1]-.16), at(z)[2], z, .05, .06, .22, ALU, ME); g.bar([-1.45,1.05,-5.9], [-1.7,.95,-7.4], .014, ROPE, TX, 3); g.bar([1.45,1.05,-5.9], [1.7,.95,-7.4], .014, ROPE, TX, 3);
  },
  /** motor yacht with a flying bridge, 13 x 4.2 m */
  (g, q) => {
    const at = hull(g, MF, [5,8,13][q], q, { anti:ANTI[2] }), S = [[-3.6,1.62,1.16,1.50,2.56],[-1,1.66,1.24,1.52,2.60],[1.2,1.56,1.40,1.36,2.58],[2.9,1.20,1.58,1.05,1.75]]; house(g, S, W, 24); both(g, [[-.2,.98],[.6,.98],[1.6,1.02],[2.7,1.08]].map(([z, y], i) => { const a = at(z), x = a[3]+(a[1]-a[3])*Math.pow(y/a[2], .7)+.012, e = i === 0 || i === 3 ? .06 : 0; return [[x,y+e,z],[x,y+.20-e,z]]; }), GLAS, GL);
    panes(g, S, -3.2, 1.9, .34, .80, q ? 5 : 2); g.quad([-1.12,1.80,2.66], [1.12,1.80,2.66], [1.26,2.50,1.34], [-1.26,2.50,1.34], GLAS, GL); g.quad([-1.2,1.24,-3.62], [-1.2,2.42,-3.62], [1.2,2.42,-3.62], [1.2,1.24,-3.62], GLAS, GL);
    const B = [[-5.3,1.40,2.58,1.44,3.02],[-2,1.44,2.60,1.40,3.08],[.4,1.24,2.60,1.05,3.05]]; house(g, B, W, 26, DK); g.quad([-.95,3.04,.32], [.95,3.04,.32], [.85,3.40,-.02], [-.85,3.40,-.02], GLAS, GL); g.quad([.95,3.04,.30], [-.95,3.04,.30], [-.85,3.40,-.04], [.85,3.40,-.04], GLAS, GL); g.box(0, 1.14, -5.0, 3.2, .015, 2.7, TEAK, TX, 0, 16); g.box(0, 1.14, -6.1, 2.6, .46, .55, CREAM, 70); g.box(0, .34, -6.85, 3.0, .10, .8, TEAK, TX);
    if (!q) return; for (const s of [-1, 1]) { g.bar([s*1.36,2.6,-4.6], [s*1.1,4.3,-4.0], .06, W, 30, 5); g.bar([s*1.36,1.14,-5.2], [s*1.36,2.6,-5.2], .04, ALU, ME, 4); } g.box(0, 4.26, -3.6, 2.5, .08, 2.6, ONE, CL); g.cyl(0, 4.34, -3.8, .30, .30, .18, 9, W, 30); g.bar([.6,4.3,-4.2], [.6,6.2,-4.5], .012, W, 40, 3);
    if (q < 2) return; g.box(0, 3.06, -1.0, 1.0, .5, .6, CREAM, 70); g.box(0, 3.04, -3.2, 2.0, .42, .55, CREAM, 70); { let p = null; for (const s of [-1, 1]) { p = null; for (const z of [.8,2.2,3.6,4.9,5.9,6.4]) { const a = at(z), r = [s*Math.max(.05, a[1]-.10), a[2]+.62, z]; g.bar([r[0],a[2],z], r, .014, ALU, ME, 4); if (p) g.bar(p, r, .018, ALU, ME, 4); p = r; } } } fenders(g, at, [-4,-1,1.8], W); for (const s of [-1, 1]) g.bar([s*1.7,1.12,-6.4], [s*1.9,.95,-8.0], .016, ROPE, TX, 3);
  },
  /** sailing catamaran, 12.5 x 7 m */
  (g, q) => {
    for (const s of [-1, 1]) hull(g, KF, [5,7,12][q], q, { cx:s*2.76, line:1 }); g.box(0, .78, -1.5, 4.9, .68, 6.2, W, 32); { const N = [[-2.7,1.36,5.0],[2.7,1.36,5.0],[2.7,1.36,1.6],[-2.7,1.36,1.6]]; g.quad(...N, NET, 90); g.quad(...[...N].reverse(), NET, 90); } g.bar([-2.76,1.42,5.0], [2.76,1.42,5.0], .08, ALU, ME, 5);
    const S = [[-2.5,2.15,1.45,1.95,2.72],[.2,2.10,1.45,1.75,2.76],[1.5,1.75,1.45,1.25,2.55],[2.2,1.20,1.45,.85,1.75]]; house(g, S, W, 26); panes(g, S, -2.3, 1.85, .30, .82, q ? 6 : 2); g.quad([-.98,1.80,2.13], [.98,1.80,2.13], [1.22,2.48,1.54], [-1.22,2.48,1.54], GLAS, GL); g.quad([-1.9,1.5,-2.52], [-1.9,2.6,-2.52], [1.9,2.6,-2.52], [1.9,1.5,-2.52], GLAS, GL);
    g.box(0, 3.0, -3.6, 4.1, .12, 3.4, ONE, CL); for (const s of [-1, 1]) { for (const z of [-2.4,-5.0]) g.bar([s*1.9,1.4,z], [s*1.9,3.0,z], .04, W, 35, 4); g.box(s*2.76, .74, -5.45, .95, .24, .5, DK, DE); g.box(s*2.76, .98, -5.0, 1.05, .24, .5, DK, DE); } g.box(0, 1.46, -4.6, 3.4, .42, .6, CREAM, 70);
    rig(g, q, { z:.9, d:2.7, t:19, bow:5.0, by:1.45, stern:-4.6, sy:1.5, w:2.75, boom:5.4, bh:3.55 }); if (q > 1) for (const s of [-1, 1]) { let p = null; for (const z of [-3.2,-1,1.2,3.4,5.6]) { const r = [s*3.42*(z > 5 ? .9 : 1), 2.10, z]; g.bar([r[0],1.5,z], r, .013, ALU, ME, 4); if (p) for (const h of [0,-.3]) g.bar([p[0],p[1]+h,p[2]], [r[0],r[1]+h,r[2]], .006, ALU, ME, 3); p = r; } }
  },
  /** small motor boat, 6.2 x 2.3 m */
  (g, q) => {
    hull(g, SF, [5,7,10][q], q, { open:.5, rim:.20, inn:W, floor:DK, line:1, anti:ANTI[2] }); const w = [[-.82,.86,.95],[.82,.86,.95],[.68,1.38,.42],[-.68,1.38,.42]]; g.quad(...w, GLAS, GL); g.quad(...[...w].reverse(), GLAS, GL); g.box(0, .24, -.35, 1.5, .62, .5, W, 40); g.box(0, .24, -2.4, 1.7, .40, .55, ONE, CL); for (const s of [-1, 1]) g.box(s*.42, .24, -1.0, .46, .74, .46, ONE, CL); g.box(0, .32, -3.32, .40, .80, .46, INK, 25); g.box(0, -.4, -3.36, .14, .8, .22, INK, 30);
    if (q < 2) return; for (const s of [-1, 1]) { g.bar([s*.86,.86,.9], [s*.84,2.05,-.1], .018, ALU, ME, 4); g.bar([s*.98,.72,-1.9], [s*.84,2.05,-.9], .018, ALU, ME, 4); g.bar([s*.52,1.02,2.3], [0,1.34,3.05], .014, ALU, ME, 4); } g.box(0, 2.04, -.75, 1.75, .04, 1.7, ONE, CL); ring(g, -.42, 1.08, -.66, .18, 9, .014, INK, 40);
  },
  /** inflatable boat with an outboard engine, 4.2 x 1.9 m */
  (g, q) => {
    const P = [[.72,.36,-2.0],[.72,.36,.6],[.60,.42,1.4],[.30,.52,1.95],[0,.56,2.1]], n = q > 1 ? 9 : 5; for (const s of [-1, 1]) for (let i = 0; i+1 < P.length; i++) g.bar([P[i][0]*s,P[i][1],P[i][2]], [P[i+1][0]*s,P[i+1][1],P[i+1][2]], .22, ONE, 175, n); g.box(0, .10, -.4, 1.2, .08, 3.0, GREY, 80); g.quad([-.3,.2,1.9], [.3,.2,1.9], [.62,.12,1.0], [-.62,.12,1.0], GREY, 80); g.box(0, .18, -1.95, 1.1, .5, .06, INK, 50); g.box(0, .40, -2.2, .36, .62, .40, INK, 28); g.box(0, .18, -.1, .5, .72, .4, W, 40); g.box(0, .18, -.95, .8, .42, .4, INK, 70);
  },
  /** small boat under a cover, 6.2 x 2.3 m */
  (g, q) => { hull(g, SF, [5,7,10][q], q, { anti:ANTI[2] }); const R = [[-3.15,.60,.98,.16],[-1.6,.62,1.18,.52],[.2,.72,1.14,.60],[1.7,.86,.86,.36],[3.05,1.02,.08,.04]]; cloth(g, R, q > 1 ? 9 : 5); g.box(0, .32, -3.32, .40, .80, .46, INK, 25); },
  /** open rowing boat, pointed at both ends, 7.5 x 2 m */
  (g, q) => { hull(g, OF, [5,8,11][q], q, { open:9, rim:.12, inn:[.62,.64,.62], floor:[.30,.36,.42], col:ORANGE, deck:ORANGE, gl:35, anti:ANTI[2] }); for (const z of [-2.1,-1.05,0,1.05,2.1]) g.box(0, .42, z, 1.55*Math.cos(z*.42), .04, .26, [.66,.64,.58], 70); },
  /** old sailing ship of wood, 12 x 4.1 m */
  (g, q) => {
    const at = hull(g, WF, [6,9,14][q], q, { col:WOOD, gl:28, deck:TEAK, dl:TX, line:W, anti:ANTI[1] }), S = [[-2.6,1.25,1.22,1.15,2.10],[.2,1.25,1.22,1.12,2.05]]; house(g, S, WOOD, 28, W); panes(g, S, -2.3, -.1, .42, .84, 3); g.box(0, 1.28, 2.2, 1.5, .32, 1.5, WOOD, 30); rig(g, q, { z:.9, d:1.3, t:14.5, bow:6.6, by:2.1, stern:-5.8, sy:1.75, w:1.9, boom:4.4, bh:2.75 }); g.bar([0,1.9,5.6], [0,2.25,7.4], .08, WOOD, 30, q ? 6 : 3); g.cyl(0, 1.4, -3.5, .08, .06, 9.0, q ? 6 : 3, ALU, ME); if (q) cloth(g, [[-2.9,2.62,1.3,.12],[-5.2,2.62,1.3,.12]], 5); if (q > 1) { wires(g, at, -5.4, 4.8, 6); fenders(g, at, [-3,0,2.4], W); }
  },
];
/** measures in which the shapes are drawn: length, beam */
export const DRAWN = [[12,3.9],[13,4.2],[12.5,7],[6.2,2.3],[4.2,1.9],[6.2,2.3],[7.5,2],[12,4.1]];
export const KIT = {
  boat(g, q, v) { KINDS[v](g, q); },
  /** post on a pier with water, current and a lamp */
  post(g, q, v, lm) { g.box(0, 0, 0, .22, .92, .16, W, 45); g.box(0, .92, 0, .26, .10, .20, [.04,.12,.30], 50); if (!q) return; g.box(0, .52, .085, .14, .16, .02, INK, 40); g.cyl(.14, .30, .02, .07, .07, .05, 7, [.05,.18,.42], 60); lm.box(0, 1.02, 0, .20, .06, .14, [1,.94,.80], 0); },
  /** stand of steel for a boat on land, 1 x 1 x 1 m under its keel */
  cradle(g, q) { for (const z of [-.30,.28]) { g.box(0, 0, z, .92, .10, .025, [.05,.16,.36], 45); g.box(0, .08, z, .16, .84, .022, TEAK, TX); for (const s of [-1, 1]) { g.bar([s*.42,.05,z], [s*.36,1.25,z], .022, [.05,.16,.36], 45, q ? 5 : 3); g.box(s*.345, 1.22, z, .08, .16, .03, INK, 70); } } g.box(0, .02, 0, .05, .08, .6, [.05,.16,.36], 45); },
  /** iron post for the ropes at the edge of the quay */
  bollard(g, q) { g.cyl(0, 0, 0, .13, .10, .30, q ? 9 : 5, INK, 55); g.cyl(0, .30, 0, .17, .17, .09, q ? 9 : 5, INK, 50); },
  /** rack with boards and canoes, three high */
  boards(g, q) { for (const z of [-1.5,1.5]) { for (const s of [-1, 1]) g.box(s*.55, 0, z, .06, 1.95, .06, ALU, ME, 0, 15); for (const h of [.45,1.05,1.65]) g.bar([-.6,h,z], [.6,h,z], .025, ALU, ME, 4); } for (let i = 0; i < 6; i++) { const s = i%2 ? 1 : -1, y = .53+Math.floor(i/2)*.60; ell(g, s*.29, y, (i%3-1)*.12, .25, .09, 2.0, q ? 10 : 6, q ? 4 : 2, [[.84,.85,.84],[.72,.05,.04],[.05,.24,.50],[.84,.85,.84],[.86,.55,.04],[.10,.42,.50]][i], 35, -.9); } },
  /** small sailing boat on a trolley under its cover, mast up: 4.2 m */
  dinghy(g, q) { const F = [[-2.1,.66,.36,.56],[0,.74,.38,.60],[1.3,.50,.42,.30],[2.1,.03,.46,0,1.9]], o = g.count; hull(g, F, q ? 7 : 4, q, {}); for (let i = o; i < g.count; i++) g.p[i*3+1] += .38; cloth(g, [[-2.12,.72,.66,.05],[0,.74,.75,.26],[1.2,.80,.52,.16],[2.05,.84,.05,.02]], q ? 7 : 4); g.cyl(0, .9, .65, .035, .025, 5.3, q ? 6 : 3, ALU, ME); if (q) { for (const s of [-1, 1]) g.bar([s*.70,.78,.4], [0,4.8,.65], .006, ALU, ME, 3); g.bar([0,.86,2.0], [0,4.8,.65], .006, ALU, ME, 3); g.bar([-.7,.22,-.2], [.7,.22,-.2], .025, ALU, ME, 4); g.bar([0,.30,-1.8], [0,.24,2.7], .025, ALU, ME, 4); } },
};
export const SHAPES = { boat:8 }, REACH = { cradle:[40,200], boat:[30,105,315], post:[24,150], bollard:[20,110], boards:[28,190], dinghy:[28,260] }, SOLID = { post:[.13,.5,.1], bollard:[.17,.2], boards:[.62,1,1.6], dinghy:[.7,.55,2.1] };
