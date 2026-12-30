// Grows the trees and shrubs of the game: node tools/textures/trees.mjs [names..]   -> game/assets/tex/trees.pack.json
// A crown grows towards points scattered in its outline (space colonisation), wood gets thicker with everything it carries, sprays of leaves hang on the thin twigs.
// Every model has the same number of faces per distance level, so the game draws all kinds of trees with one call per level:
//   W0 near wood | S sprays | M small branches | K dark core of the crown | W1 wood of the middle distance | W2 its coarse part | L boughs, only for shadows
// How much leaf lies towards every direction is worked out here on a coarse grid and shipped with the model; the game shades the crowns with it.
import { writeFileSync, readFileSync } from 'fs';
const OUT = process.env.OUT || new URL('../../game/assets/tex/trees.pack.json', import.meta.url), CARD = JSON.parse(readFileSync(process.env.CARDS || new URL('../../game/assets/tex/leaves.json', import.meta.url)));
export const BUDGET = { tree:{ W0:560, S:1200, M:320, K:40, W1:90, W2:30, L:60 }, shrub:{ W0:40, S:200, M:70, K:12, W1:8, W2:0, L:14 } };
const TAU = Math.PI*2, GA = 2.399963, clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a+(b-a)*t, mixv = (a, b, t) => [lerp(a[0],b[0],t), lerp(a[1],b[1],t), lerp(a[2],b[2],t)];
const rng = seed => { let s = seed>>>0 || 1; const f = () => { s = (s+0x6D2B79F5)|0; let t = Math.imul(s^(s>>>15), 1|s); t = (t+Math.imul(t^(t>>>7), 61|t))^t; return ((t^(t>>>14))>>>0)/4294967296; }; f.range = (a, b) => a+(b-a)*f(); f.n = () => (f()+f()+f()-1.5)*1.155; return f; };
const add = (a, b, k = 1) => [a[0]+b[0]*k, a[1]+b[1]*k, a[2]+b[2]*k], dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], len = a => Math.hypot(a[0], a[1], a[2]), nz = a => { const m = len(a) || 1; return [a[0]/m, a[1]/m, a[2]/m]; }, cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const perp = t => nz(cross(t, Math.abs(t[1]) > .9 ? [1,0,0] : [0,1,0])), bez = (a, b, c, t) => { const u = 1-t; return [0,1,2].map(k => u*u*a[k]+2*u*t*b[k]+t*t*c[k]); }, flat = (N, D) => nz(add(N, D, -dot(N, D)));
// crown outlines: radius (0..1) over the height of the crown (0..1)
const ROOF = v => v < .20 ? lerp(.84, 1, Math.sqrt(v/.20)) : Math.sqrt(Math.max(0, 1-((v-.20)/.80)**2.5));
const BALL = v => Math.sqrt(Math.max(0, 1-(2*v-1)**2)), DOME = v => v < .32 ? lerp(.80, 1, Math.sqrt(v/.32)) : Math.sqrt(Math.max(0, 1-((v-.32)/.68)**2.1)), OVAL = v => Math.sin(Math.PI*clamp(.10+.86*v))**.72, VASE = v => v < .62 ? .42+.58*(v/.62)**.8 : Math.sqrt(Math.max(0, 1-((v-.62)/.38)**2));
const FLAT = v => v < .48 ? .50+.50*(v/.48)**.6 : Math.sqrt(Math.max(0, 1-((v-.48)/.52)**2.4)), CONE = v => (v < .16 ? .62+.38*v/.16 : 1-.80*((v-.16)/.84)**1.25), PINE = v => v < .30 ? .46+.54*Math.sqrt(v/.30) : Math.sqrt(Math.max(0, 1-((v-.30)/.70)**2.0));
// ---------------------------------------------------------------- species. R crown radius, y0..H crown from..to; trunk { r radius, h fork height, stems, lean, flute }; limbs { n, el degrees from..to, len share of R, along = all the way up the trunk }
// pts points that call the twigs, hollow empty middle, rough lumps in the outline, n sprays, size of a spray, out/up where sprays point, face how far they lie flat, droop, floor nothing hangs lower, bark layer of the bark picture, core how closed the dark inside is
export const SPECIES = {
  ficus:     { cards:'ficus', bark:0, R:5.2, y0:3.2, H:10.2, prof:ROOF, trunk:{ r:.40, h:2.3, stems:3, flute:.30 }, limbs:{ n:7, el:[32,64], len:.66 }, pts:1150, hollow:.30, rough:.22, n:1200, size:1.02, out:.45, up:.30, face:.50, droop:.12, floor:2.9, core:1, seeds:[11,12,13] },
  ficus_y:   { cards:'ficus', bark:0, R:3.0, y0:2.3, H:6.2, prof:ROOF, trunk:{ r:.14, h:2.1, stems:1, flute:.08 }, limbs:{ n:5, el:[38,66], len:.55 }, pts:620, hollow:.30, rough:.20, n:760, size:.80, out:.45, up:.32, face:.55, droop:.10, floor:2.1, core:1, seeds:[21,22] },
  sissoo:    { cards:'sissoo', bark:1, R:4.6, y0:2.9, H:10.6, prof:OVAL, trunk:{ r:.24, h:2.8, stems:1, lean:.35 }, limbs:{ n:5, el:[46,74], len:.66 }, pts:760, hollow:.30, rough:.36, n:1060, size:.94, out:.40, up:.25, face:.45, droop:.30, floor:2.2, core:.6, seeds:[31,32] },
  sissoo_y:  { cards:'sissoo', bark:1, R:2.7, y0:2.2, H:6.4, prof:OVAL, trunk:{ r:.10, h:2.2, stems:1, lean:.25 }, limbs:{ n:4, el:[46,74], len:.6 }, pts:430, hollow:.25, rough:.36, n:520, size:.80, out:.40, up:.25, face:.45, droop:.25, floor:1.9, core:.5, seeds:[41] },
  tipuana:   { cards:'tipuana', bark:2, R:5.4, y0:3.1, H:9.8, prof:FLAT, trunk:{ r:.30, h:2.6, stems:1, lean:.3, flute:.05 }, limbs:{ n:5, el:[34,60], len:.72 }, pts:780, hollow:.42, rough:.32, n:1200, size:1.02, out:.48, up:.30, face:.60, droop:.22, floor:2.2, core:.7, seeds:[51,52] },
  pine:      { cards:'pine', bark:3, R:3.5, y0:4.7, H:12.6, prof:PINE, trunk:{ r:.24, h:11.2, stems:1, lean:1.3 }, limbs:{ n:8, el:[14,46], len:.74, along:1, low:.40 }, pts:620, hollow:.30, rough:.46, n:1180, size:.95, out:.50, up:.50, face:.62, droop:0, clump:34, core:.35, seeds:[61,62] },
  olive:     { cards:'olive', bark:4, R:2.4, y0:1.35, H:4.7, prof:DOME, trunk:{ r:.21, h:.95, stems:2, lean:.35, flute:.22 }, limbs:{ n:5, el:[40,72], len:.6 }, pts:520, hollow:.20, rough:.30, n:900, size:.70, out:.45, up:.35, face:.35, droop:.05, floor:1.2, core:.8, seeds:[71,72] },
  citrus:    { cards:'citrus', bark:0, R:2.1, y0:.95, H:3.9, prof:DOME, trunk:{ r:.09, h:.85, stems:1 }, limbs:{ n:5, el:[36,66], len:.55 }, pts:480, hollow:.40, rough:.14, n:680, size:.70, out:.55, up:.20, face:.50, droop:.10, floor:.7, core:1, seeds:[81] },
  bauhinia:  { cards:'bauhinia', bark:1, R:2.7, y0:1.95, H:5.6, prof:FLAT, trunk:{ r:.11, h:1.9, stems:2, lean:.3 }, limbs:{ n:5, el:[36,64], len:.66 }, pts:400, hollow:.35, rough:.34, n:600, size:.80, out:.50, up:.25, face:.55, droop:.18, floor:1.8, core:.8, seeds:[91,92] },
  cypress:   { column:1, cards:'cypress', bark:4, R:1.15, y0:.25, H:12.0, trunk:{ r:.17, h:1.0 }, n:1080, size:.96, core:1, seeds:[101,102] },
  jacaranda: { cards:'jacaranda', bark:1, R:4.2, y0:3.0, H:9.0, prof:VASE, trunk:{ r:.21, h:2.5, stems:1, lean:.5 }, limbs:{ n:4, el:[44,70], len:.74 }, pts:560, hollow:.38, rough:.42, n:820, size:1.02, out:.55, up:.30, face:.60, droop:.16, floor:2.1, core:.6, seeds:[111,112] },
  poinciana: { cards:'poinciana', bark:0, R:4.6, y0:2.8, H:6.7, prof:FLAT, trunk:{ r:.27, h:1.9, stems:1, lean:.3, flute:.12 }, limbs:{ n:5, el:[24,48], len:.78 }, pts:540, hollow:.40, rough:.32, n:800, size:1.04, out:.60, up:.26, face:.62, droop:.14, floor:2.1, core:.6, seeds:[121,122] },
  poin_y:    { cards:'poinciana', bark:0, R:2.5, y0:2.0, H:4.6, prof:FLAT, trunk:{ r:.10, h:1.8, stems:1, lean:.25 }, limbs:{ n:4, el:[28,54], len:.7 }, pts:260, hollow:.35, rough:.30, n:360, size:.90, out:.60, up:.26, face:.62, droop:.12, floor:1.8, core:.5, seeds:[131] },
  brachy:    { cards:'brachy', bark:5, R:3.5, y0:1.9, H:10.2, prof:CONE, trunk:{ r:.24, h:9.0, stems:1, bottle:1 }, limbs:{ n:15, el:[18,52], len:.62, along:1 }, pts:700, hollow:.35, rough:.26, n:1080, size:.90, out:.55, up:.12, face:.50, droop:.28, floor:2.0, core:1, seeds:[141,142] },
  brachy_y:  { cards:'brachy', bark:5, R:2.0, y0:1.8, H:6.4, prof:CONE, trunk:{ r:.11, h:5.4, stems:1, bottle:1 }, limbs:{ n:10, el:[18,52], len:.6, along:1 }, pts:420, hollow:.3, rough:.26, n:560, size:.78, out:.55, up:.12, face:.50, droop:.25, floor:1.8, core:1, seeds:[151] },
  eucalypt:  { cards:'eucalypt', bark:6, R:3.6, y0:4.6, H:13.2, prof:OVAL, trunk:{ r:.27, h:5.0, stems:1, lean:.8 }, limbs:{ n:5, el:[48,74], len:.75 }, pts:420, hollow:.30, rough:.55, n:1040, size:1.02, out:.25, up:-.75, face:.10, droop:.9, floor:2.6, core:.25, seeds:[161] },
  date:      { palm:'date', bark:7, R:3.4, H:9.5, trunk:{ r:.27 }, seeds:[171,172] },
  washi:     { palm:'fan', bark:8, R:1.9, H:15.0, trunk:{ r:.19 }, seeds:[181,182] },
  bush:      { shrub:1, cards:'ficus', bark:1, R:1.0, y0:.05, H:1.15, prof:DOME, size:.50, stems:7, dull:1, core:1, seeds:[201,202] },
  hibiscus:  { shrub:1, cards:'hibiscus', bark:1, R:1.05, y0:.1, H:1.7, prof:OVAL, size:.62, stems:7, core:1, seeds:[211] },
  bougain:   { shrub:1, cards:'bougain', bark:1, R:1.3, y0:.05, H:1.7, prof:DOME, size:.70, stems:9, arch:1, core:1, seeds:[221,222] },
  // in pots: std = radius of a single stem; the origin is the soil in the pot
  pot_ball:  { shrub:1, cards:'ficus', bark:1, R:.36, y0:.46, H:1.14, prof:BALL, size:.30, stems:0, std:.013, core:1, seeds:[241] },
  pot_tree:  { shrub:1, cards:'ficus', bark:1, R:.50, y0:.42, H:1.50, prof:OVAL, size:.44, stems:0, std:.015, core:.9, seeds:[251,252] },
  pot_bush:  { shrub:1, cards:'ficus', bark:1, R:.38, y0:.02, H:.62, prof:DOME, size:.34, stems:6, core:1, seeds:[261] },
  pot_flow:  { shrub:1, cards:'hibiscus', bark:1, R:.36, y0:.02, H:.46, prof:DOME, size:.32, stems:6, core:1, seeds:[271] },
  oleander:  { shrub:1, cards:'oleander', bark:1, R:1.15, y0:.15, H:2.3, prof:VASE, size:.80, stems:10, steep:1, core:1, seeds:[231,232] },
};
const tile = n => { const i = CARD.findIndex(c => c.name === n); if (i < 0) throw new Error('no picture '+n); return i; }, has = n => CARD.some(c => c.name === n), wide = t => CARD[t].metres[0];
/** smooth lumps on the crown outline */
function lumps(r, k) { const d = []; for (let i = 0; i < 9; i++) d.push([nz([r.n(), r.n()*.8, r.n()]), r.range(.5, 1)*(i%3 ? 1 : -1)]); return n => { let s = 0; for (const [q, w] of d) s += w*Math.max(0, dot(n, q)-.35)**1.5*3; return 1+k*(s-.30); }; }
// ---------------------------------------------------------------- wood: nodes with a parent and a radius
class Wood { constructor() { this.p = []; this.up = []; this.kids = []; this.r = []; }
  node(p, parent, r = 0) { this.p.push(p); this.up.push(parent); this.kids.push([]); this.r.push(r); const i = this.p.length-1; if (parent >= 0) this.kids[parent].push(i); return i; }
  line(from, pts, rad) { let q = from; pts.forEach((p, i) => q = this.node(p, q, rad ? rad[i] : 0)); return q; } }
function grow(S, r) {
  const W = new Wood(), T = S.trunk, L = S.limbs, step = .27, lump = lumps(r, S.rough), hh = S.H-S.y0;
  const rad = (y, az) => { const v = (y-S.y0)/hh; return v < 0 || v > 1 ? 0 : S.R*S.prof(v)*clamp(lump(nz([Math.cos(az), (v-.5)*1.4, Math.sin(az)])), .5, 1.28); };
  const stems = T.stems || 1, tops = [], a00 = r()*TAU;
  for (let s = 0; s < stems; s++) {
    const a = a00+s/stems*TAU+r.n()*.35, q = stems > 1 ? T.r*r.range(.55, 1.0) : 0, b0 = [Math.cos(a)*q, -.25, Math.sin(a)*q], lean = (T.lean || .15)*r.range(.6, 1.2)+(stems > 1 ? .28 : 0), top = [b0[0]+Math.cos(a)*lean, T.h*r.range(.92, 1.08), b0[2]+Math.sin(a)*lean], side = r() < .5 ? 1.2 : -1.2, mid = [b0[0]+Math.cos(a+side)*lean*.30, T.h*.5, b0[2]+Math.sin(a+side)*lean*.30], n = Math.max(3, Math.round(T.h/step)), pts = [];
    for (let i = 0; i <= n; i++) pts.push(bez(b0, mid, top, i/n)); const i0 = W.p.length; W.line(-1, pts); tops.push({ top:W.p.length-1, i0, n, a });
  }
  // main limbs give the habit of the species, everything finer finds its own way
  for (let i = 0; i < L.n; i++) {
    const q = tops[i%tops.length], t = L.along ? (L.low || .26)+(.98-(L.low || .26))*(i+.5)/L.n : 1, from = L.along ? q.i0+Math.round(q.n*t) : i < tops.length*2 || r() < .6 ? q.top : q.top-1-Math.floor(r()*2), p0 = W.p[from];
    const a = L.along ? i*GA+r.n()*.3 : tops.length > 1 ? q.a+(Math.floor(i/tops.length)-(L.n/tops.length-1)/2)*1.25+r.n()*.2 : i/L.n*TAU+r.n()*.28, el = r.range(...L.el)*Math.PI/180*(L.along ? .7+.6*t : 1), R1 = Math.max(.5, L.along ? rad(p0[1]+.6, a)*L.len : S.R*L.len*r.range(.80, 1.08)), ln = R1/Math.max(.35, Math.cos(el));
    const e = add(p0, [Math.cos(a)*Math.cos(el), Math.sin(el), Math.sin(a)*Math.cos(el)], ln*.62), e2 = [p0[0]+Math.cos(a)*R1, Math.min(S.H-.8, p0[1]+Math.sin(el)*ln*(S.prof === FLAT ? .72 : .92)), p0[2]+Math.sin(a)*R1], n = Math.max(3, Math.round(ln/step)), pts = [];
    for (let j = 1; j <= n; j++) { const c = bez(p0, e, e2, j/n), w = .07*Math.sin(j/n*Math.PI); pts.push([c[0]+r.n()*w, c[1]+r.n()*w, c[2]+r.n()*w]); } W.line(from, pts);
  }
  // points that call the twigs, more of them near the outside; pines in clumps
  const A = []; for (let g = 0; A.length < S.pts && g < S.pts*40; g++) { const y = r.range(S.y0, S.H), a = r()*TAU, R = rad(y, a), q = Math.cbrt(lerp(S.hollow**3, 1, r())); if (R < .2 || r() > R/S.R*1.15+.1) continue; let p = [Math.cos(a)*R*q, y, Math.sin(a)*R*q]; if (S.clump && A.length > S.clump && r() < .85) { const c = A[Math.floor(r()*S.clump)]; p = [c[0]+r.n()*.62, c[1]+r.n()*.30, c[2]+r.n()*.62]; } A.push(p); }
  const di = 2.6, dk = .46, live = A.map(() => true), near = new Int32Array(A.length).fill(-1), nd = new Float32Array(A.length).fill(1e9); let seen = 0;
  for (let it = 0; it < 70; it++) {
    for (let n = seen; n < W.p.length; n++) { const p = W.p[n]; if (p[1] < S.y0*.75) continue; for (let i = 0; i < A.length; i++) if (live[i]) { const q = A[i], d = (p[0]-q[0])**2+(p[1]-q[1])**2+(p[2]-q[2])**2; if (d < nd[i]) { nd[i] = d; near[i] = n; } } } seen = W.p.length;
    const pull = new Map(); let left = 0; for (let i = 0; i < A.length; i++) { if (!live[i]) continue; if (nd[i] < dk*dk) { live[i] = false; continue; } left++; if (near[i] < 0 || nd[i] > (it < 6 ? 36 : di*di)) continue; const n = near[i], d = nz(add(A[i], W.p[n], -1)), g = pull.get(n); if (g) { g[0] += d[0]; g[1] += d[1]; g[2] += d[2]; } else pull.set(n, d.slice()); } if (!left || !pull.size) break;
    for (const [n, d] of pull) {
      const stuck = () => { for (let i = 0; i < A.length; i++) if (near[i] === n && live[i] && r() < .6) live[i] = false; }; if (W.kids[n].length > 2) { stuck(); continue; }
      const u = W.up[n] >= 0 ? nz(add(W.p[n], W.p[W.up[n]], -1)) : [0,1,0], g = nz(add(add(nz(d), u, .45), [r.n()*.24, r.n()*.20+.05-(S.droop || 0)*.25, r.n()*.24])), p = add(W.p[n], g, step*r.range(.85, 1.1)); if (W.kids[n].some(c => len(add(W.p[c], p, -1)) < .12)) { stuck(); continue; } W.node(p, n);
    }
  }
  thicken(W, S, tops.map(t => t.i0)); return W;
}
/** radius of every node from the number of tips it carries */
function thicken(W, S, roots) {
  const n = W.p.length, m = new Float32Array(n); for (let i = n-1; i >= 0; i--) { if (!W.kids[i].length) m[i] = 1; if (W.up[i] >= 0) m[W.up[i]] += m[i]; } const tip = .0095, R = S.trunk.r;
  const mr = Math.max(...roots.map(i => m[i])), e = Math.log(R/tip)/Math.log(Math.max(4, mr)); for (let i = 0; i < n; i++) W.r[i] = tip*m[i]**e;
  for (let k = 0; k < 3; k++) for (let i = 0; i < n; i++) { const u = W.up[i]; if (u < 0 || !W.kids[i].length) continue; const c = W.kids[i].reduce((a, b) => W.r[b] > W.r[a] ? b : a); W.r[i] = W.r[i]*.5+W.r[u]*.22+W.r[c]*.28; }
  for (let k = 0; k < 2; k++) { const q = W.p.map(v => v.slice()); for (let i = 0; i < n; i++) if (W.up[i] >= 0 && W.kids[i].length === 1) { const a = q[W.up[i]], b = q[W.kids[i][0]]; W.p[i] = [0,1,2].map(j => q[i][j]*.5+(a[j]+b[j])*.25); } }
}
/** cuts the nodes into branches: the thickest child goes on, the others start new ones; thickest first */
function branches(W) { const out = [], todo = []; for (let i = 0; i < W.p.length; i++) if (W.up[i] < 0) todo.push([i, -1]); while (todo.length) { const [s, from] = todo.pop(), b = { n:[], from }; if (from >= 0) b.n.push(from); let i = s; while (i >= 0) { b.n.push(i); let c = -1; for (const q of W.kids[i]) if (c < 0 || W.r[q] > W.r[c]) c = q; for (const q of W.kids[i]) if (q !== c) todo.push([q, i]); i = c; } b.r = W.r[s]; out.push(b); } return out.sort((a, b) => b.r-a.r); }
/** wood of one level: tubes with `segs(r)` sides, or ribbons that turn to the viewer (0 sides); as much as the budget allows */
function wood(W, B, max, tol, segs, rmin) {
  const out = []; let left = max; for (const b of B) { if (b.r < rmin) continue; const seg = segs(b.r), P = b.n.map(i => W.p[i]), R = b.n.map((i, k) => b.from >= 0 && k === 0 ? Math.min(W.r[i], b.r*1.25) : W.r[i]), per = seg || 1; let keep = simplify(P, R, tol*(b.r > .06 ? 1 : 1.5)), need = (keep.length-1)*per; if (need > left) { keep = [0, P.length-1]; need = per; if (need > left) continue; } left -= need; out.push({ pts:keep.map(i => P[i]), rad:keep.map(i => R[i]), seg, root:b.from < 0 }); }
  return out;
}
function simplify(P, R, tol) { const keep = new Set([0, P.length-1]), go = (a, b) => { if (b-a < 2) return; const d = nz(add(P[b], P[a], -1)), l = len(add(P[b], P[a], -1)) || 1; let m = 0, k = -1; for (let i = a+1; i < b; i++) { const v = add(P[i], P[a], -1), t = dot(v, d), e = len(add(v, d, -t))+Math.abs(R[i]-lerp(R[a], R[b], clamp(t/l)))*1.5; if (e > m) { m = e; k = i; } } if (m > tol*(1+R[a]*2)) { keep.add(k); go(a, k); go(k, b); } }; go(0, P.length-1); return [...keep].sort((a, b) => a-b); }
const W0 = r => r > .15 ? 10 : r > .07 ? 7 : r > .036 ? 5 : 0;
// ---------------------------------------------------------------- leaves
function sprays(S, W, r) {
  const leafy = [], cy = (S.y0+S.H)*.5, thin = has(`${S.cards}_c`) ? tile(`${S.cards}_c`) : -1; let Lt = 0; for (let i = 0; i < W.p.length; i++) { const u = W.up[i]; if (u < 0 || W.r[i] > .034) continue; const l = len(add(W.p[i], W.p[u], -1))*(W.kids[i].length ? 1 : 1.9); leafy.push([i, u, l]); Lt += l; }
  const out = [], T = [`${S.cards}_a`, has(`${S.cards}_b`) && S.cards !== 'poinciana' ? `${S.cards}_b` : `${S.cards}_a`].map(tile), red = S.cards === 'poinciana' && S.seed%10 === 2 ? tile('poinciana_b') : -1, st = Lt/S.n; let s = 0, j = 0;
  for (let c = 0; c < S.n; c++) {
    const at = (c+.5+r.range(-.4, .4))*st; while (j < leafy.length-1 && s+leafy[j][2] < at) s += leafy[j++][2]; const [i, u, l] = leafy[j], t = clamp((at-s)/l), end = !W.kids[i].length, p = mixv(W.p[u], W.p[i], end ? Math.min(1, t*1.9) : t), d = nz(add(W.p[i], W.p[u], -1)), tip = end && t > .6;
    const e1 = perp(d), e2 = cross(d, e1), a = c*GA+r.n()*.5, side = [0,1,2].map(k => e1[k]*Math.cos(a)+e2[k]*Math.sin(a)), o = nz([p[0], (p[1]-cy)*.9+.3, p[2]]), k = tip ? 1.1 : .5, D = nz(add(add(add(add(d.map(v => v*k), side, tip ? .25 : .72), o, S.out), [0,1,0], S.up-(S.droop || 0)*r()), [r.n(), r.n(), r.n()], .14));
    const N = flat([o[0]*(1-S.face*.75)+r.n()*.46, S.face+.22+r.n()*.34, o[2]*(1-S.face*.75)+r.n()*.46], D), rim = Math.hypot(p[0]/S.R, p[2]/S.R, (p[1]-cy)/(S.H-S.y0)*2) > .84, ti = red >= 0 && rim && o[1] > .25 ? red : thin >= 0 && end && t > .5 && rim && r() < .45 ? thin : T[r() < .5 ? 0 : 1], w = wide(ti)*S.size*r.range(.80, 1.16); if (S.floor && p[1]+Math.min(0, D[1])*w < S.floor-.1) continue;
    out.push({ p, D, N, w, t:ti, tint:clamp(.5+r.n()*.30+(o[1] > .3 ? .12 : -.06)), ph:Math.floor(r()*256), bend:r.range(-.10, .16)+(S.droop || 0)*.10, flip:r() < .5 });
  }
  return out;
}
/** groups sprays that lie together and puts one larger picture in the place of each group */
function cluster(C, n, size, t, r, it = 7) {
  const X = C.map(c => add(c.p, c.D, c.w*.5)), own = new Int32Array(C.length); let K = []; for (let i = 0; i < n; i++) K.push(X[Math.floor((i+.5)*C.length/n)].slice());
  for (let q = 0; q < it; q++) { for (let i = 0; i < C.length; i++) { let b = 1e9; for (let k = 0; k < n; k++) { const d = (X[i][0]-K[k][0])**2+(X[i][1]-K[k][1])**2+(X[i][2]-K[k][2])**2; if (d < b) { b = d; own[i] = k; } } } const s = K.map(() => [0,0,0,0]); for (let i = 0; i < C.length; i++) { const g = s[own[i]]; g[0] += X[i][0]; g[1] += X[i][1]; g[2] += X[i][2]; g[3]++; } K = K.map((k, i) => s[i][3] ? [s[i][0]/s[i][3], s[i][1]/s[i][3], s[i][2]/s[i][3]] : k); }
  const red = CARD.findIndex(c => c.name === 'poinciana_b'), G = K.map(() => ({ D:[0,0,0], N:[0,0,0], n:0, a:0, tint:0, red:0 })); C.forEach((c, i) => { const g = G[own[i]]; g.D = add(g.D, c.D); g.N = add(g.N, c.N); g.n++; g.tint += c.tint; if (c.t === red) g.red++; g.a += c.w*c.w*CARD[c.t].cover; }); const cov = CARD[t].cover;
  const out = [], map = []; G.forEach((g, k) => { if (!g.n) return; map[k] = out.length; const c = K[k], o = nz([c[0], .4, c[2]]), D = nz(add(add(nz(g.D), o, .35), [r.n(), r.n(), r.n()], .16)), N = flat(add(nz(g.N), [r.n(), r.n(), r.n()], .22), D), w = clamp(Math.sqrt(g.a/cov)*1.04, size*.62, size*1.30); out.push({ p:add(c, D, -w*.52), D, N, w, t:g.red > g.n*.5 ? red : t, tint:g.tint/g.n, ph:Math.floor(r()*256), bend:r.range(-.05, .15), flip:r() < .5, thr:Math.floor(r()*256) }); });
  C.forEach((c, i) => c.own = map[own[i]]); return out;
}
/** boughs for the middle distance and larger ones that only throw shadows; a group and what replaces it change at the same distance */
function levels(S, C, b, r) {
  const mt = tile(S.cards+'_m'), k = S.n ? clamp(S.n/b.S*1.12, .42, 1) : 1, m = cluster(C, Math.round(b.M*k), wide(mt)*S.size, mt, r), l = cluster(m, Math.round(b.L*Math.max(.55, k)), wide(mt)*S.size*1.75, mt, r);
  for (const c of C) c.thr = m[c.own].thr; for (const c of m) c.thr2 = l[c.own].thr; for (const c of l) c.thr2 = c.thr; return [m, l];
}
/** the inside of a dense crown: large dark cards that face outwards, so nobody looks through a tree onto bare branches */
function core(S, C, b, r) {
  if (!S.core) return []; const t = tile(S.cards+'_m'), c = [0,0,0], lo = [1e9,1e9,1e9], hi = [-1e9,-1e9,-1e9]; for (const q of C) for (let k = 0; k < 3; k++) { c[k] += q.p[k]/C.length; lo[k] = Math.min(lo[k], q.p[k]); hi[k] = Math.max(hi[k], q.p[k]); }
  const n = Math.round(b.K*clamp(.4+S.core*.6)), h = [0,1,2].map(k => (hi[k]-lo[k])*.5), out = [], area = 4*Math.PI*((h[0]*h[1]*.27)**1.6+(h[0]*h[2]*.27)**1.6+(h[1]*h[2]*.27)**1.6)/3, w = clamp(Math.sqrt(area**(1/1.6)*3**(1-1/1.6)/n/CARD[t].cover)*S.core**.5*1.15, .25, 3.4);
  for (let i = 0; i < n; i++) { const y = 1-(i+.5)*2/n, q = Math.sqrt(1-y*y), a = i*GA, d = [Math.cos(a)*q, y, Math.sin(a)*q]; let R = 0; for (const s of C) { const v = [(s.p[0]-c[0])/h[0], (s.p[1]-c[1])/h[1], (s.p[2]-c[2])/h[2]], l = len(v); if (l > .2 && dot(v, d)/l > .88) R = Math.max(R, l); } if (R < .35) continue;
    const u = R*r.range(.40, .60), p = [c[0]+d[0]*h[0]*u, c[1]+d[1]*h[1]*u, c[2]+d[2]*h[2]*u], N = nz(add(nz([d[0]/h[0], d[1]/h[1], d[2]/h[2]]), [r.n(), r.n(), r.n()], .30)), D = flat([r.n(), r.n()+.4, r.n()], N), e = w*Math.min(1, R*1.05)*r.range(.85, 1.15); out.push({ p:add(p, D, -e*.5), D, N, w:e, t, tint:.30, ph:Math.floor(r()*256), bend:0, flip:r() < .5, thr:Math.floor(r()*256) }); }
  return out;
}
// ---------------------------------------------------------------- light inside the crown
const DIRS = Array.from({ length:44 }, (_, i) => { const y = 1-(i+.5)*2/44, q = Math.sqrt(1-y*y), a = i*GA; return [Math.cos(a)*q, y, Math.sin(a)*q]; }), GRID = [10, 11, 10];
/** per grid point: optical depth t(d) = c0 + c.d, share of sky and of ground that is seen, direction towards the open */
function lightField(C, box) {
  const cs = .32, n = [0,1,2].map(k => Math.ceil((box[k+3]-box[k])/cs)+1), V = new Float32Array(n[0]*n[1]*n[2]), id = (x, y, z) => { const a = Math.floor((x-box[0])/cs), b = Math.floor((y-box[1])/cs), c = Math.floor((z-box[2])/cs); return a < 0 || b < 0 || c < 0 || a >= n[0] || b >= n[1] || c >= n[2] ? -1 : (b*n[2]+c)*n[0]+a; };
  for (const c of C) { const X = nz(cross(c.N, c.D)), h = c.h || c.w, k = h*c.w*CARD[c.t].cover/16; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const p = add(add(c.p, c.D, h*(i+.5)/4), X, c.w*((j+.5)/4-.5)*.9), q = id(...p); if (q >= 0) V[q] += k; } } const kx = .55/(cs*cs*cs), ds = .26, F = new Uint8Array(GRID[0]*GRID[1]*GRID[2]*8), q8 = v => Math.round(clamp(v*.5+.5)*255); let o = 0, top = 0;
  for (let b = 0; b < GRID[1]; b++) for (let c = 0; c < GRID[2]; c++) for (let a = 0; a < GRID[0]; a++, o += 8) {
    const P = [lerp(box[0], box[3], a/(GRID[0]-1)), lerp(box[1], box[4], b/(GRID[1]-1)), lerp(box[2], box[5], c/(GRID[2]-1))], Tn = [0,.10,0], M = Array.from({ length:4 }, () => new Float64Array(5)); let sky = 0, ws = 0, gnd = 0, wg = 0;
    for (const d of DIRS) { let t = 0; for (let s = .16; s < 9; s += ds) { const x = P[0]+d[0]*s, y = P[1]+d[1]*s, z = P[2]+d[2]*s; if (x < box[0]-.2 || y < box[1]-.2 || z < box[2]-.2 || x > box[3]+.2 || y > box[4]+.2 || z > box[5]+.2) { if (s > 1.2) break; continue; } const q = id(x, y, z); if (q >= 0) t += V[q]*kx*ds; if (t > 7) break; }
      const e = Math.exp(-t), w = e+.12, f = [1, d[0], d[1], d[2]]; for (let i = 0; i < 4; i++) { for (let j = 0; j < 4; j++) M[i][j] += w*f[i]*f[j]; M[i][4] += w*f[i]*Math.min(t, 6); } Tn[0] += d[0]*e; Tn[1] += d[1]*e; Tn[2] += d[2]*e; if (d[1] > -.12) { const k = .35+Math.max(0, d[1]); sky += e*k; ws += k; } if (d[1] < 0) { gnd += e; wg++; } if (t > top) top = t; }
    for (let i = 0; i < 4; i++) { let m = i; for (let j = i+1; j < 4; j++) if (Math.abs(M[j][i]) > Math.abs(M[m][i])) m = j; [M[i], M[m]] = [M[m], M[i]]; for (let j = i+1; j < 4; j++) { const k = M[j][i]/M[i][i]; for (let q = i; q < 5; q++) M[j][q] -= k*M[i][q]; } } const x = [0,0,0,0]; for (let i = 3; i >= 0; i--) { let s = M[i][4]; for (let j = i+1; j < 4; j++) s -= M[i][j]*x[j]; x[i] = s/M[i][i]; }
    const N = nz(Tn), e = Math.abs(N[0])+Math.abs(N[1])+Math.abs(N[2]); let u = N[0]/e, v = N[2]/e; if (N[1] < 0) [u, v] = [(1-Math.abs(v))*(u < 0 ? -1 : 1), (1-Math.abs(u))*(v < 0 ? -1 : 1)]; F.set([Math.round(clamp(x[0]/6)*255), q8(x[1]/6), q8(x[2]/6), q8(x[3]/6), Math.round(sky/ws*255), Math.round(gnd/wg*255), q8(u), q8(v)], o);
  }
  return { F, top };
}
// ---------------------------------------------------------------- whole plants
function tree(S, r, b) { const W = grow(S, r), B = branches(W), C = sprays(S, W, r), [m, l] = levels(S, C, b, r); return { C, m, l, k:core(S, C, b, r), w0:wood(W, B, b.W0, .022, W0, .0092), w1:wood(W, B, b.W1, .06, () => 0, .018), w2:wood(W, B, b.W2, .16, () => 0, .05), stat:[W.p.length, B.length] }; }
function shrub(S, r, b) {
  const W = new Wood(), C = [], t = tile(S.cards+'_a'); for (let i = 0; i < S.stems; i++) { const a = i*GA+r.n()*.4, q = Math.sqrt((i+.5)/S.stems), H = S.H*(1-.42*q*q)*r.range(.82, 1.04), R = S.R*q*r.range(.8, 1.05)*(S.steep ? .8 : .72), n = 4, pts = [], rad = []; for (let j = 0; j <= n; j++) { pts.push(bez([Math.cos(a)*q*S.R*.22, -.05, Math.sin(a)*q*S.R*.22], [Math.cos(a)*R*(S.arch ? .45 : .5), H*(S.arch ? 1.0 : .62), Math.sin(a)*R*(S.arch ? .45 : .5)], [Math.cos(a)*R, H*(S.arch ? .62 : .86), Math.sin(a)*R], j/n)); rad.push(lerp(.016, .005, j/n)); } W.line(-1, pts, rad); }
  if (S.std) { const h = S.H-S.y0, top = W.line(-1, [[0,-.04,0],[.012,S.y0*.5,-.008],[0,S.y0,.01],[.01,S.y0+h*.45,0]], [1.25,1,.95,.6].map(v => v*S.std)); for (let i = 0; i < 6; i++) { const a = i*GA+r.n()*.4; W.line(top-(i%2), [[Math.cos(a)*S.R*.55, S.y0+h*r.range(.35, .8), Math.sin(a)*S.R*.55]], [S.std*.3]); } }
  for (let g = 0; C.length < b.S && g < 9000; g++) { const y = r.range(S.y0, S.H*.95), a = r()*TAU, v = (y-S.y0)/(S.H-S.y0), R = S.R*S.prof(clamp(v))*r.range(.86, 1.08), q = Math.cbrt(lerp(.10, 1, r())), p = [Math.cos(a)*R*q*.80, S.std ? y : y*.86, Math.sin(a)*R*q*.80], o = nz([p[0], (y-(S.std ? (S.y0+S.H)*.5 : S.H*.35))*.8, p[2]]), D = nz(add(add(o, [0,1,0], S.steep ? .95 : .45), [r.n(), r.n(), r.n()], .30)), N = flat([o[0]*.7+r.n()*.5, .45+r.n()*.35, o[2]*.7+r.n()*.5], D), w = wide(t)*S.size*r.range(.75, 1.15); if (p[1]+D[1]*w*.9 > S.H*1.04) continue; p[1] = Math.max(.02, p[1]-w*.35); C.push({ p, D, N, w, t, tint:clamp(.5+r.n()*.3+v*.15), ph:Math.floor(r()*256), bend:r.range(-.1, .2), flip:r() < .5 }); }
  const [m, l] = levels(S, C, b, r), B = branches(W); return { C, m, l, k:core(S, C, b, r), w0:wood(W, B, b.W0, .05, () => 0, .004), w1:wood(W, B, b.W1, .5, () => 0, .004), w2:[], stat:[] };
}
function column(S, r, b) { // cypress: a flame of upright sprays round a hidden trunk
  const W = new Wood(), n = 14, C = [], t = tile(S.cards+'_a'), lump = lumps(r, .22), pts = [], rad = []; for (let i = 0; i <= n; i++) { pts.push([Math.sin(i*.4)*.03, lerp(-.25, S.H*.93, i/n), Math.cos(i*.5)*.03]); rad.push(S.trunk.r*(1-.94*i/n)); } W.line(-1, pts, rad);
  for (let i = 0; i < S.n; i++) { const v = (i+r())/S.n, y = lerp(.30, S.H-.55, v**.94), a = i*GA+r.n()*.4, R = S.R*(Math.min(1, .45+v*3.2)*Math.pow(1-v, .52)*1.02+.10)*clamp(lump(nz([Math.cos(a), (v-.5)*2.4, Math.sin(a)])), .72, 1.2), q = r() < .25 ? r.range(.35, .7) : r.range(.74, 1.0), w = wide(t)*S.size*lerp(1.05, .62, v)*r.range(.8, 1.12), D = nz([Math.cos(a)*.30+r.n()*.13, 1, Math.sin(a)*.30+r.n()*.13]); C.push({ p:[Math.cos(a)*R*q*.72, y-w*.30, Math.sin(a)*R*q*.72], D, N:flat([Math.cos(a)+r.n()*.45, .1, Math.sin(a)+r.n()*.45], D), w, t, tint:clamp(.45+r.n()*.28), ph:Math.floor(r()*256), bend:r.range(0, .10), flip:r() < .5 }); }
  const [m, l] = levels(S, C, b, r), B = branches(W); for (const q of [...m, ...l]) { const o = nz([q.p[0], 0, q.p[2]]), c = add(q.p, q.D, q.w*.5); q.D = nz([o[0]*.16, 1, o[2]*.16]); q.N = flat([o[0]+r.n()*.35, .1, o[2]+r.n()*.35], q.D); q.p = add(c, q.D, -q.w*.5); } return { C, m, l, k:core(S, C, b, r), w0:wood(W, B, b.W0, .02, () => 8, .01), w1:wood(W, B, b.W1, .08, () => 0, .01), w2:wood(W, B, b.W2, .3, () => 0, .01), stat:[] };
}
function palm(S, r, b) {
  const fan = S.palm === 'fan', W = new Wood(), n = fan ? 26 : 24, H = S.H, bend = fan ? r.range(.25, .7) : r.range(.05, .3), a0 = r()*TAU, P = t => [Math.cos(a0)*Math.sin(t*1.3)*bend, t*H-(t === 0 ? .25 : 0), Math.sin(a0)*Math.sin(t*1.3)*bend], pts = [], rad = [], strips = [], t = tile(fan ? 'palm_fan' : 'palm_date'), old = S.seed%2;
  for (let i = 0; i <= n; i++) { const t = i/n; pts.push(P(t)); rad.push(S.trunk.r*(fan ? 1.05-.28*t+.75*Math.exp(-t*26)+.10*Math.exp(-(((t-1)*18)**2)) : 1.02-.10*t+.45*Math.exp(-t*24)+.42*Math.exp(-(((t-.985)*20)**2)))); } W.line(-1, pts, rad); const top = P(1);
  // a leaf: midrib that sags along its way, cut into a few pieces per level; w half width, v where the midrib lies in the picture
  const leaf = (from, el, az, L, w, sag, seg, tint, dry, big) => { const d = [Math.cos(az), 0, Math.sin(az)], s = [-d[2], 0, d[0]], q = [], U = [], m = 24, thr = Math.floor(r()*256), ph = Math.floor(r()*256); let p = from, e = el; for (let i = 0; i <= m; i++) { q.push(p); U.push(e); p = add(p, [d[0]*Math.cos(e), Math.sin(e), d[2]*Math.cos(e)], L/m); e -= sag/m*(.35+1.3*i/m); }
    ['S','M','L'].forEach((lv, k) => { if (k === 2 && !big) return; const nodes = []; for (let i = 0; i <= seg[k]; i++) { const j = Math.round(i/seg[k]*m), ee = U[j]; nodes.push({ p:q[j], s, n:[-d[0]*Math.sin(ee), Math.cos(ee), -d[2]*Math.sin(ee)], u:j/m }); } strips.push({ nodes, w:w*(k === 2 ? 1.18 : 1), t, lv, thr, tint, ph, dry, fan }); }); };
  if (!fan) { const N = 46; for (let i = 0; i < N; i++) { const v = i/N, az = i*GA+r.n()*.12, el = 1.36-v*1.86+r.n()*.08; leaf(add([top[0], top[1]+.02+.35*Math.max(0, Math.sin(el)), top[2]], [Math.cos(az), 0, Math.sin(az)], S.trunk.r*.5), el, az, S.R*(.92+.20*Math.sin(v*2.6))*r.range(.93, 1.06), .40, lerp(.75, 1.25, v)*r.range(.85, 1.15), [7,2,1], clamp(.62-v*.34+r.n()*.1), 0, i%3 !== 2 && strips.filter(s => s.lv === 'L').length < 30); }
    for (let i = 0; i < 46; i++) { const a = i*GA, y = top[1]-.06-i*.020; W.line(-1, [[top[0]+Math.cos(a)*.20, y, top[2]+Math.sin(a)*.20], [top[0]+Math.cos(a)*.42, y+.18, top[2]+Math.sin(a)*.42]], [.05, .022]); } }   // stumps of cut fronds under the crown
  else { const N = 40; for (let i = 0; i < N; i++) { const v = i/N, az = i*GA+r.n()*.15, el = 1.42-v*2.05+r.n()*.1, st = r.range(.85, 1.15), p1 = add([top[0], top[1]+.05, top[2]], [Math.cos(az)*Math.cos(el), Math.sin(el), Math.sin(az)*Math.cos(el)], st); p1[1] -= .12*Math.cos(el); W.line(-1, [add(top, nz(add(p1, top, -1)), .10), p1], [.018, .012]); const e1 = el-.30-.25*v; leaf(add(p1, [Math.cos(az)*Math.cos(e1), Math.sin(e1), Math.sin(az)*Math.cos(e1)], -.40), e1, az, 1.42*r.range(.92, 1.08), .71, .55+.6*v, [3,1,1], clamp(.62-v*.3+r.n()*.1), 0, i%2 === 0); }
    const sk = old ? 24 : 10; for (let i = 0; i < sk; i++) { const az = i*GA; leaf([top[0]+Math.cos(az)*.16, top[1]-.15-i/sk*(old ? 1.5 : .5), top[2]+Math.sin(az)*.16], -1.22+r.n()*.08, az, r.range(1.0, 1.25), .56, .2, [2,1,1], 0, 1, i%3 === 0); } }   // dry leaves hang down as a skirt
  const B = branches(W); return { C:[], m:[], l:[], k:[], w0:wood(W, B, b.W0, .008, q => q > .08 ? 10 : 0, .004), w1:wood(W, B, b.W1, .05, () => 0, .03), w2:wood(W, B, b.W2, .10, () => 0, .10), strips, stat:[strips.length] };
}
// ---------------------------------------------------------------- pack
const TY = { ci:Int16Array, cb:Uint8Array, wi:Int16Array, wk:Uint8Array, si:Int16Array, sb:Uint8Array, sk:Uint8Array, lf:Uint8Array }, NAME = { ci:'i16', cb:'u8', wi:'i16', wk:'u8', si:'i16', sb:'u8', sk:'u8', lf:'u8' }, WD = { ci:3, cb:14, wi:4, wk:3, si:3, sb:7, sk:6, lf:8 };
function pack(list) {
  const buf = Object.fromEntries(Object.keys(TY).map(k => [k, []])), meta = { budget:BUDGET, grid:GRID, models:[] }, i16 = v => clamp(Math.round(v), -32767, 32767), i8 = v => clamp(Math.round(v*127), -127, 127)&255;
  for (const [name, S0, seed] of list) {
    const t0 = performance.now(), S = { ...S0, seed }, r = rng(seed*7919+13), b = S.shrub ? BUDGET.shrub : BUDGET.tree, T = (S.palm ? palm : S.shrub ? shrub : S.column ? column : tree)(S, r, b), strips = T.strips || [], box = [1e9,1e9,1e9,-1e9,-1e9,-1e9], fit = p => { for (let k = 0; k < 3; k++) { box[k] = Math.min(box[k], p[k]-.1); box[k+3] = Math.max(box[k+3], p[k]+.1); } }; for (const c of T.C) { fit(c.p); fit(add(c.p, c.D, c.w)); } for (const s of strips) for (const n of s.nodes) fit(n.p);
    const LC = strips.length ? strips.filter(s => s.lv === 'S').flatMap(s => s.nodes.slice(0, -1).map((n, i) => { const d = add(s.nodes[i+1].p, n.p, -1); return { p:n.p, D:nz(d), N:n.n, w:s.w*2, h:len(d), t:s.t }; })) : [...T.C, ...T.k], F = lightField(LC, box), M = { name, kind:S.shrub ? 'shrub' : 'tree', bark:S.bark, R:S.R, H:S.H, flute:S.trunk?.flute || 0, bottle:S.trunk?.bottle || 0, dull:S.dull || 0, box:box.map(v => +v.toFixed(3)), cards:[], wood:[], strips:[], lf:buf.lf.length/8 }; for (const v of F.F) buf.lf.push(v);
    M.solid = T.w0.filter(t => t.root && t.rad[0] > .06).map(t => { for (let i = 1; i < t.pts.length; i++) if (t.pts[i][1] > 1) { const k = (1-t.pts[i-1][1])/(t.pts[i][1]-t.pts[i-1][1]), p = mixv(t.pts[i-1], t.pts[i], k); return [p[0], p[2], lerp(t.rad[i-1], t.rad[i], k)].map(v => +v.toFixed(3)); } return null; }).filter(Boolean).slice(0, 3);
    for (const [k, L] of [['S', T.C], ['M', T.m], ['L', T.l], ['K', T.k]]) { if (L.length > b[k]) throw new Error(`${name}: ${L.length} ${k} cards`); M.cards.push([buf.cb.length/14, L.length]); for (const c of L) { buf.ci.push(...c.p.map(v => i16(v*1000))); buf.cb.push(...c.D.map(i8), ...c.N.map(i8), Math.round(clamp(c.w/4)*255), c.t, Math.round(c.tint*255), c.thr, c.thr2 ?? 0, c.ph, i8(c.bend), c.flip ? 1 : 0); } }
    const faces = L => L.reduce((a, t) => a+(t.pts.length-1)*(t.seg || 1), 0); [T.w0, T.w1, T.w2].forEach((L, i) => { const k = ['W0','W1','W2'][i]; if (faces(L) > b[k]) throw new Error(`${name}: ${faces(L)} ${k}`); M.wood.push([buf.wk.length/3, L.length]); for (const t of L) { buf.wk.push(t.pts.length, t.seg, t.root ? 1 : 0); t.pts.forEach((p, i) => buf.wi.push(...p.map(v => i16(v*1000)), i16(t.rad[i]*20000))); } });
    const sf = k => strips.filter(s => s.lv === k).reduce((a, s) => a+(s.nodes.length-1)*2, 0); for (const k of ['S','M','L']) { const L = strips.filter(s => s.lv === k); if (sf(k) > b[k]) throw new Error(`${name}: ${sf(k)} strip faces ${k}`); M.strips.push([buf.sk.length/6, L.length]); for (const s of L) { buf.sk.push(s.nodes.length, s.t, Math.round(s.w*100), s.thr, s.dry ? 0 : Math.max(1, Math.round(s.tint*255)), s.ph); for (const n of s.nodes) { buf.si.push(...n.p.map(v => i16(v*1000))); buf.sb.push(...n.s.map(i8), ...n.n.map(i8), Math.round(n.u*255)); } } }
    console.log(name.padEnd(12), 'wood', faces(T.w0), faces(T.w1), faces(T.w2), '| leaves', T.C.length, T.m.length, T.l.length, T.k.length, strips.length ? 'strips '+['S','M','L'].map(sf) : '', '| depth', F.top.toFixed(1), '| box', box.map(v => v.toFixed(1)).join(' '), T.stat.length ? 'nodes '+T.stat : '', 'trunks', M.solid.length, Math.round(performance.now()-t0)+' ms'); meta.models.push(M);
  }
  const out = { meta, buffers:{} }; for (const k in buf) { const a = new TY[k](buf[k]); out.buffers[k] = { dtype:NAME[k], shape:[a.length/WD[k], WD[k]], b64:Buffer.from(a.buffer).toString('base64') }; } return out;
}
const want = process.argv.slice(2), list = []; for (const n in SPECIES) if (!want.length || want.includes(n)) SPECIES[n].seeds.forEach((s, i) => list.push([n+(i ? i+1 : ''), SPECIES[n], s]));
const s = JSON.stringify(pack(list)); writeFileSync(OUT, s); console.log(list.length, 'plants,', Math.round(s.length/1024), 'kB');
