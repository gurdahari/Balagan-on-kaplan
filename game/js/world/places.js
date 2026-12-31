// Fronts of shops and restaurants made from recipes: data/places/*.js = real places. One front is one part like those of the facade kit (facades.js bakes it into
// the mesh of its house, so it costs no draw call), made in both threads from its name alone: shop_pl_<key>_<width cm>_<height cm>_<depth of the painted room dm>.
// The worker (buildings.js) adds what is seen from afar too: skin of the wall, boards, letters, awnings. Tables, chairs and parasols of `out` belong to dining.js.
// Local metres: x to the right seen from the street, y up from the doorstep, z towards the street, wall of the house at z = 0. y of an opening, a sign, a menu = its lower edge.
//   skin  [material, colour, { s:size of a tile, dir:'h' boards lying }]: plaster paint tile brick wood smooth metal steel concrete stone rough marble mosaic ribbed glass
//   open  door { x, w, h, leaf:glass wood metal none, double:1, grid:[columns, rows] } · window { x, w, y, h, grid, arch:rise in metres, film:colour, fold:1 } · hatch { x, w, y, h, bar:[material, depth, colour] }
//   sign  { t:box letters halo panel neon painted none, x, y, w, h, board:null = letters on the wall, ink, logo, text or [lines], font, repeat }; left out = the sign the business has anyway
//   blade { x, y, w, h, board, logo, text } · awning { t:drop box round, x, w, y, d, c, stripes, text, ink } · deck { w, d, c } · base [colour, height]
//   lamps [string x0 y x1] [goose x y] [globe x y] [spot x y] [tube x y length] [lantern x y] [paper x y height colour] · wall [menu poster mirror shelf clock pipe vine tiles bottles, x, y, w, h, colour]
//   out   [thing, x, metres from the wall, turn, colour]: table hightable chair stool umbrella heater menu planter (dining.js) · bench sofa crate barrel fridge rack rope tree chalk (here)
import { PLACES } from '../../data/places/index.js';
import { hash, clamp } from '../core/util.js';
import { Signs } from './signs.js';
const ZS = .018, ZF = -.055, ZB = -.13, ZP = -.10, GL = [204, 121, 143, 138], LAMP = [205, 255, 236, 196];
const lin = s => { const v = parseInt(s.slice(1), 16); return [v>>16&255, v>>8&255, v&255].map(c => Math.pow(c/255, 2.2)); };
// 64+i = texture i of the city in any colour, 210.. = joints drawn by the shader (facades.js)
const LAY = { plaster:9, paint:201, smooth:94, metal:202, steel:203, concrete:72, stone:68, rough:82, marble:78, brick:92, deck:76, terrazzo:77, canvas:87, ribbed:216, glass:202, mosaic:212 };
const mat = (k, hex = '#888888', o = {}) => { const s = o.s || .10; return [k === 'tile' ? s < .05 ? 212 : s < .13 ? 210 : s < .3 ? 211 : 215 : k === 'wood' ? o.dir === 'h' ? 214 : 213 : LAY[k] ?? 201, ...lin(hex).map(v => Math.round(v*255))]; };
/** rectangles that remain of [x0, x1] x [y0, y1] without the holes [x0, y0, x1, y1] */
const cells = (x0, x1, y0, y1, H) => { const X = [x0, x1, ...H.flatMap(h => [clamp(h[0], x0, x1), clamp(h[2], x0, x1)])].sort((a, b) => a-b), out = []; for (let i = 0; i+1 < X.length; i++) { const a = X[i], b = X[i+1], m = (a+b)/2; if (b-a < .003) continue; let y = y0; for (const h of H.filter(h => h[0] < m && h[2] > m).sort((p, q) => p[1]-q[1])) { if (h[1] > y+.003) out.push([a, b, y, Math.min(h[1], y1)]); y = Math.max(y, h[3]); } if (y < y1-.003) out.push([a, b, y, y1]); } return out; };

// ---------------------------------------------------------------------------------------------- the recipe in the place it gets
const made = new Map(), NAME = /^shop_pl_(.+)_(\d+)_(\d+)_(\d+)$/;
export const isPlace = n => NAME.test(n);
export const nameOf = (key, W, T, D) => `shop_pl_${key}_${Math.round(W*100)}_${Math.round(T*100)}_${D}`;
/** everything about a front by its name: { R recipe, W, T, D, H = height of the hole in the wall, open, sign, F = entry for the rooms (rooms/plan.js) or undefined, door:[x0, x1] } */
export function front(name) {
  if (typeof name !== 'string' || !name.startsWith('shop_pl_')) return undefined; let q = made.get(name); if (q) return q; const m = NAME.exec(name), R = m && PLACES.list[m[1]]; if (!R) return undefined;
  q = fit(R, m[2]/100, m[3]/100, m[4]/10); made.set(name, q); return q;
}
function fit(R, W, T, D) {
  const k = W/R.w, X = W/2, all = R.open || [], sg = [].concat(R.sign || []).filter(s => s && s.t !== 'none'), top = Math.max(.1, ...sg.map(s => s.y+s.h), ...all.map(o => (o.y || 0)+o.h+.08)), ky = top > T-.03 ? (T-1.13)/(top-1.1) : 1, Y = v => v <= 1.1 ? v : 1.1+(v-1.1)*ky;
  const open = all.map(o => { const y0 = o.y ?? (o.t === 'window' ? .5 : o.t === 'hatch' ? 1 : 0), w = o.t === 'door' ? Math.min(o.w, W*.6) : 0, x0 = o.t === 'door' ? o.x*k-w/2 : (o.x-o.w/2)*k, x1 = o.t === 'door' ? o.x*k+w/2 : (o.x+o.w/2)*k; return { ...o, x0:Math.max(-X+.03, x0), x1:Math.min(X-.03, x1), y0, y1:Math.max(o.t === 'door' ? 2.04 : y0+.3, Y((o.y || (o.t === 'door' ? 0 : y0))+o.h)) }; });
  // what stood close to a door in the recipe stands as close to it now
  for (let i = 0; i < all.length; i++) if (all[i].t !== 'door') for (let j = 0; j < all.length; j++) if (all[j].t === 'door') { const a = all[i], d = all[j], g0 = (d.x-d.w/2)-(a.x+a.w/2), g1 = (a.x-a.w/2)-(d.x+d.w/2); if (g0 > -.02 && g0 < .5) open[i].x1 = open[j].x0-Math.max(0, g0); if (g1 > -.02 && g1 < .5) open[i].x0 = open[j].x1+Math.max(0, g1); }
  const q = { R, W, T, D, k, Y, H:Math.min(T-.02, Math.max(2.2, ...open.map(o => o.y1))+.04), open:open.filter(o => o.x1-o.x0 > .25), sign:sg.map(s => ({ ...s, x:(s.x || 0)*k, w:Math.min(W-.04, s.w*(k < 1 ? k : 1+(k-1)*(s.w > R.w*.7 ? 1 : 0))), y:Y(s.y), h:s.h*Math.min(1, Math.max(.6, ky)) })) };
  for (const o of q.open) { o.fw = o.fw || (o.t === 'door' ? .05 : .045); o.top = o.t === 'door' ? Math.min(o.y1-o.fw, 2.24) : 0; } const doors = q.open.filter(o => o.t === 'door'); q.holes = q.open.map(o => [o.x0, o.y0, o.x1, o.y1]); if (doors.length) { q.door = [Math.min(...doors.map(o => o.x0)), Math.max(...doors.map(o => o.x1))]; q.F = room(q, doors); } return q;
}
/** the same front seen from inside, in the words of rooms/plan.js: leaves, panes, frames, and walls = solid pieces between the openings */
function room(q, doors) {
  const { W, H } = q, o0 = doors[0], c = o0.frame || '#2a2c2e', F = { place:true, z:ZB, H, W, col:c, wood:o0.leaf === 'wood', free:doors.every(o => o.leaf === 'none'), pull:o0.leaf === 'none' ? 0 : .085, doors:[], panes:[], bars:[], walls:cells(-W/2, W/2, 0, H, q.holes).map(([a, b, u, v]) => [a, u, b, v]), out:[-W/2-.4,-.3,-6, W/2+.4,T9,ZB-.004] };
  for (const o of q.open) {
    const { x0, x1, y0, y1, fw } = o; F.bars.push([x0, y0, x0+fw, y1], [x1-fw, y0, x1, y1], [x0+fw, y1-fw, x1-fw, y1]);
    if (o.t === 'door') { const a = x0+fw+.003, b = x1-fw-.003, z = -.112, m = (a+b)/2; if (o.double) F.doors.push([a, m-.003, o.top, z], [b, m+.003, o.top, z]); else F.doors.push(o.x > 0 ? [b, a, o.top, z] : [a, b, o.top, z]); if (y1-fw-o.top > .12) { F.bars.push([x0+fw, o.top+.004, x1-fw, o.top+.05]); F.panes.push([x0+fw, o.top+.05, x1-fw, y1-fw]); } F.out.push(a-.006, .02, -.17, b+.006, o.top+.012, .03); }
    else { F.bars.push([x0+fw, y0, x1-fw, y0+fw]); if (o.t === 'window' && !o.fold) F.panes.push([x0+fw, y0+fw, x1-fw, y1-fw]); }
  }
  if (!F.panes.length) F.panes.push([-.01, H-.02, .01, H-.01]); return F;
}
const T9 = 9;

// ---------------------------------------------------------------------------------------------- geometry
class Part {
  constructor() { this.V = []; this.I = []; this.J = []; this.n = 0; }
  v(p, n, m, a) { this.V.push(p[0], p[1], p[2], n[0], n[1], n[2], m[1], m[2], m[3], m[0], a); return this.n++; }
  /** counter-clockwise from the front; a0, a1 = ambient light at the first and the last two corners */
  quad(a, b, c, d, m, a0 = 255, a1 = a0) { const u = [b[0]-a[0], b[1]-a[1], b[2]-a[2]], w = d === a ? [c[0]-a[0], c[1]-a[1], c[2]-a[2]] : [d[0]-a[0], d[1]-a[1], d[2]-a[2]], n = [u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0]], l = Math.hypot(...n); if (l < 1e-9) return; for (let i = 0; i < 3; i++) n[i] /= l; const o = this.v(a, n, m, a0); this.v(b, n, m, a0); this.v(c, n, m, a1); this.v(d, n, m, a1); (m[0] === 204 ? this.J : this.I).push(o, o+1, o+2, o, o+2, o+3); }
  /** upright rectangle that looks to the street */
  face(x0, y0, x1, y1, z, m, a0, a1) { this.quad([x0,y0,z], [x1,y0,z], [x1,y1,z], [x0,y1,z], m, a0, a1); }
  box(x0, y0, z0, x1, y1, z1, m, skip = 'z', a = 255) {
    const s = c => !skip.includes(c); if (s('Z')) this.face(x0, y0, x1, y1, z1, m, a); if (s('z')) this.quad([x1,y0,z0], [x0,y0,z0], [x0,y1,z0], [x1,y1,z0], m, a); if (s('X')) this.quad([x1,y0,z1], [x1,y0,z0], [x1,y1,z0], [x1,y1,z1], m, a);
    if (s('x')) this.quad([x0,y0,z0], [x0,y0,z1], [x0,y1,z1], [x0,y1,z0], m, a); if (s('Y')) this.quad([x0,y1,z1], [x1,y1,z1], [x1,y1,z0], [x0,y1,z0], m, a); if (s('y')) this.quad([x0,y0,z0], [x1,y0,z0], [x1,y0,z1], [x0,y0,z1], m, a*.7);
  }
  /** round bar from p to q */
  rod(p, q, r, m, n = 6) { const d = [q[0]-p[0], q[1]-p[1], q[2]-p[2]], l = Math.hypot(...d) || 1, t = d.map(v => v/l), u = Math.abs(t[1]) > .9 ? [1,0,0] : [0,1,0], a = [t[1]*u[2]-t[2]*u[1], t[2]*u[0]-t[0]*u[2], t[0]*u[1]-t[1]*u[0]], al = Math.hypot(...a), A = a.map(v => v/al), B = [t[1]*A[2]-t[2]*A[1], t[2]*A[0]-t[0]*A[2], t[0]*A[1]-t[1]*A[0]], o = this.n; for (let i = 0; i <= n; i++) { const w = i/n*6.28318, c = Math.cos(w), s = Math.sin(w), e = [A[0]*c+B[0]*s, A[1]*c+B[1]*s, A[2]*c+B[2]*s]; for (const g of [p, q]) this.v([g[0]+e[0]*r, g[1]+e[1]*r, g[2]+e[2]*r], e, m, 235); } for (let i = 0; i < n; i++) { const k = o+i*2; this.I.push(k, k+2, k+1, k+2, k+3, k+1); } }
  ball(x, y, z, r, m, n = 7, k = 1) { const o = this.n, h = Math.ceil(n/2)+1; for (let j = 0; j <= h; j++) for (let i = 0; i <= n; i++) { const a = i/n*6.28318, b = (j/h-.5)*3.14159, e = [Math.cos(a)*Math.cos(b), Math.sin(b), Math.sin(a)*Math.cos(b)]; this.v([x+e[0]*r, y+e[1]*r*k, z+e[2]*r], e, m, 240); } for (let j = 0; j < h; j++) for (let i = 0; i < n; i++) { const p = o+j*(n+1)+i, q = p+n+1; this.I.push(p, q, p+1, p+1, q, q+1); } }
  /** arrays in the format of the kit; first the solid triangles, then the clear ones */
  done() { const n = this.n, V = this.V, K = { p:new Int16Array(n*3), n:new Int8Array(n*3), c:new Uint8Array(n*3), l:new Uint8Array(n), t:new Uint8Array(n), a:new Uint8Array(n), ix:Uint32Array.from(this.I.concat(this.J)) }; for (let i = 0; i < n; i++) { const o = i*11; for (let j = 0; j < 3; j++) { K.p[i*3+j] = clamp(Math.round(V[o+j]*1000), -32767, 32767); K.n[i*3+j] = Math.round(V[o+3+j]*127); K.c[i*3+j] = clamp(V[o+6+j], 0, 255); } K.l[i] = V[o+9]; K.a[i] = clamp(V[o+10], 0, 255); } return { K, v0:0, v:n, i0:0, i:K.ix.length, g:this.I.length, clear:this.J.length > 0, cast:true, small:false }; }
}
/** both levels of a front for facades.js */
export const part = name => { const q = front(name); return q ? [build(q, 0), build(q, 1)] : null; };
function build(q, far) {
  const g = new Part(), { R, W, T, H, D, open, holes } = q, X = W/2, S = R.skin || ['plaster', '#d8d0c0'], M = mat(...S), b = R.base && R.base[1] > 0 ? R.base : null, hb = b ? b[1] : 0, r = i => hash(R.w*97+(R.he?.[0] || '').length*13, i);
  for (const [a, e, u, v] of cells(-X, X, hb, T, holes)) g.face(a, u, e, v, ZS, M, u < .4 ? 215 : 255, 255);
  if (b) for (const [a, e, u, v] of cells(-X, X, -.05, hb, holes)) g.box(a, u, 0, e, v, ZS+.012, mat(b[2] || 'concrete', b[0]), 'zy');
  g.quad([-X,T,ZS], [X,T,ZS], [X,T,0], [-X,T,0], M); g.quad([-X,0,0], [-X,0,ZS], [-X,T,ZS], [-X,T,0], M); g.quad([X,0,ZS], [X,0,0], [X,T,0], [X,T,ZS], M);
  for (const o of open) opening(g, o, M, S, far);
  inside(g, q, far, r); for (const l of R.lamps || []) lamp(g, l, q, far); if (R.deck) { const d = R.deck, w = d.w*q.k; g.box(-w/2, -.10, .02, w/2, .032, d.d, mat('deck', d.c || '#7a5a3c'), 'zy'); }
  if (R.awning) for (const a of [].concat(R.awning)) if (a.t && a.t !== 'drop') awning(g, a, q); for (const w of R.wall || []) onWall(g, w, q, far); for (const t of R.out || []) thing(g, t, q, far, r); return g.done();
}
/** a frame bar: far away only its front */
const bar = (g, x0, y0, x1, y1, m, far, z0 = ZB, z1 = ZF) => g.box(x0, y0, z0, x1, y1, z1, m, far ? 'zxyY' : 'z', 240);
const grid = (g, x0, y0, x1, y1, G, w, m, far) => { if (!G) return; const [c, r] = G, z1 = ZF-.012; for (let i = 1; i < c; i++) { const x = x0+(x1-x0)*i/c; bar(g, x-w/2, y0, x+w/2, y1, m, far, -.118, z1); } for (let i = 1; i < r; i++) { const y = y0+(y1-y0)*i/r; bar(g, x0, y-w/2, x1, y+w/2, m, far, -.118, z1+.002); } };
function opening(g, o, M, S, far) {
  const { x0, x1, y0, y1, fw } = o, c = o.frame || '#2a2c2e', F = mat(o.fm || 'paint', c), rise = Math.min(o.arch || 0, (y1-y0)*.6), n = far ? 8 : 14, xc = (x0+x1)/2, hw = (x1-x0)/2, arc = x => y1-rise+rise*Math.sqrt(Math.max(0, 1-((x-xc)/hw)**2)), xs = Array.from({ length:n+1 }, (_, i) => xc-hw*Math.cos(i/n*Math.PI)), yt = y1-rise;
  // sides of the hole in the wall
  g.quad([x0,y0,ZS], [x0,y0,ZB], [x0,yt,ZB], [x0,yt,ZS], M, 190, 220); g.quad([x1,y0,ZB], [x1,y0,ZS], [x1,yt,ZS], [x1,yt,ZB], M, 190, 220); if (y0 > .05) g.quad([x0,y0,ZS+.03], [x1,y0,ZS+.03], [x1,y0,ZB], [x0,y0,ZB], M, 235);
  if (!rise) g.quad([x0,y1,ZB], [x1,y1,ZB], [x1,y1,ZS], [x0,y1,ZS], M, 150); else for (let i = 0; i < n; i++) { const a = xs[i], b = xs[i+1], u = arc(a), v = arc(b); g.quad([a,u,ZS], [b,v,ZS], [b,y1,ZS], [a,y1,ZS], M); g.quad([a,u,ZB], [b,v,ZB], [b,v,ZS], [a,u,ZS], M, 170); g.quad([a,Math.max(y0,u-fw*1.4),ZF], [b,Math.max(y0,v-fw*1.4),ZF], [b,v,ZF], [a,u,ZF], F, 235); }
  bar(g, x0, y0, x0+fw, yt, F, far); bar(g, x1-fw, y0, x1, yt, F, far); if (!rise) bar(g, x0+fw, y1-fw, x1-fw, y1, F, far); const a = x0+fw, b = x1-fw, t = y1-(rise ? .01 : fw);
  if (o.t === 'door') {
    const top = o.top, z = ZP, leaf = o.leaf || 'glass'; g.box(x0, -.02, ZB, x1, .028, ZS, mat('steel', '#8d8f8e'), 'zxX', 230); if (y1-fw-top > .12) { bar(g, a, top+.004, b, top+.05, F, far); g.face(a, top+.05, b, t, ZP, GL, 2); }
    if (leaf === 'none') return; const L = o.double ? [[a+.003, (a+b)/2-.003], [(a+b)/2+.003, b-.003]] : [[a+.003, b-.003]], lc = o.lc ? mat(leaf === 'wood' ? 'smooth' : 'paint', o.lc) : leaf === 'wood' ? mat('smooth', o.frame || '#6a4428') : F, Z = z-.004;
    for (const [u, v] of L) {
      if (leaf === 'glass') { const s = .06, lo = .12; g.box(u, .03, z-.03, u+s, top, z+.012, lc, 'z'); g.box(v-s, .03, z-.03, v, top, z+.012, lc, 'z'); g.box(u+s, top-s, z-.03, v-s, top, z+.012, lc, 'zxX'); g.box(u+s, .03, z-.03, v-s, lo, z+.012, lc, 'zxX'); if (o.grid) { const [cn, rn] = o.grid; for (let i = 1; i < cn; i++) { const x = u+s+(v-u-2*s)*i/cn; g.box(x-.012, lo, z-.02, x+.012, top-s, z+.008, lc, 'zyY'); } for (let i = 1; i < rn; i++) { const y = lo+(top-s-lo)*i/rn; g.box(u+s, y-.012, z-.02, v-s, y+.012, z+.009, lc, 'zxX'); } } g.face(u+s, lo, v-s, top-s, Z, GL, 2); }
      else { g.box(u, .03, z-.03, v, top, z+.012, lc, 'z'); if (!far) for (const [p, k] of [[.10, .42], [.47, .93]]) { const y = top*p, h = top*k; g.box(u+.09, y, z, v-.09, h, z+.022, lc, 'z', 225); } }
      const hx = L.length > 1 ? (u < (a+b)/2-.05 ? v-.10 : u+.10) : o.x > 0 ? u+.10 : v-.10; if (!far) { const s = mat('steel', '#c9cbcc'); g.rod([hx,.92,z+.055], [hx,1.32,z+.055], .011, s, 5); for (const y of [.96, 1.28]) g.rod([hx,y,z], [hx,y,z+.055], .008, s, 4); }
    } return;
  }
  bar(g, a, y0, b, y0+fw, F, far); if (o.t === 'window' && !o.fold) { const p = y0+fw; g.face(a, p, b, t, ZP, GL, 2); grid(g, a, p, b, rise ? t-.02 : t, o.grid, o.grid && o.grid[0]*o.grid[1] > 11 ? .024 : .036, F, far); if (o.film) { const f = [].concat(o.film), u = f[1] ?? 0, v = f[2] ?? .34; g.face(a, p+(t-p)*u, b, p+(t-p)*v, ZP+.002, mat('paint', f[0])); } }
  if (o.fold) { const nl = Math.max(2, Math.round((x1-x0)/.75)), m = Math.ceil(nl/2); for (const s of [-1, 1]) for (let i = 0; i < (s < 0 ? m : nl-m); i++) { const x = (s < 0 ? a : b)-s*(.03+i*.055), d = .34; g.box(x-.018, y0+fw, ZB+.02, x+.018, t, ZB+.02+d, F, 'zyY', 235); } }
  if (o.t === 'hatch' || o.bar) { const [k, d = .35, hc] = o.bar || ['steel', .35], m = mat(k === 'wood' ? 'smooth' : k, hc || { steel:'#d2d4d4', wood:'#8a6238', marble:'#e8e4dc', stone:'#cfc6b4', concrete:'#a5a29a', tile:'#eeeae0' }[k] || '#444444'); g.box(x0-.04, y0-.045, ZB-.30, x1+.04, y0+.012, d, m, 'z'); if (!far && d > .2) for (const x of [x0+.12, x1-.12]) g.rod([x,y0-.05,d-.06], [x,y0-.34,ZS], .012, F, 5); }
}
/** the room painted behind the panes: what one sees until the real one stands there (facades.mask takes it away) */
function inside(g, q, far, r) {
  const { R, W, H, D, open } = q; if (!open.length) return; const X = W/2-.02, I = R.in || {}, P = (h, k) => { const c = lin(h); return [206, ...c.map(v => Math.round(Math.min(1, v*k)*255))]; }, wall = P(I.wall || '#8f8778', .5), floor = P(I.floor?.[1] || '#77736b', .5), z0 = -Math.max(.32, D), z1 = ZB-.012, h = Math.min(q.T-.05, H+.25);
  g.quad([-X,.0,z0], [X,0,z0], [X,h,z0], [-X,h,z0], wall, 90, 70); g.quad([-X,.0,z1], [X,0,z1], [X,0,z0], [-X,0,z0], floor, 190, 80); g.quad([-X,h,z0], [X,h,z0], [X,h,z1], [-X,h,z1], P('#d8d4cc', .4), 60, 110); g.quad([-X,0,z1], [-X,0,z0], [-X,h,z0], [-X,h,z1], wall, 130, 80); g.quad([X,0,z0], [X,0,z1], [X,h,z1], [X,h,z0], wall, 90, 120);
  if (D < 1) return; const zc = z0*.62, cw = Math.min(X*1.3, 3.4), cx = -X*.18, C = P({ steel:'#aeb2b4', wood:'#8a6238', marble:'#dcd6ca', tile:'#e6e2d8', stone:'#b9ae9a', concrete:'#8f8c85' }[I.counter] || (I.counter?.[0] === '#' ? I.counter : '#6d5038'), .6);
  g.box(cx-cw/2, 0, zc-.6, cx+cw/2, 1.02, zc, C, 'zy', 120); for (let y = 0; y < 3; y++) { const Y = 1.3+y*.42; g.box(-X*.86, Y, z0+.01, X*.86, Y+.03, z0+.28, P('#6b5a48', .5), 'zxX', 90); for (let x = -X*.84, i = 0; x < X*.8; i++) { const w = .07+r(y*50+i)*(far ? .5 : .2), t = .10+r(y*50+i+20)*.2, e = r(y*50+i+7); if (e < .78) g.box(x, Y+.03, z0+.05, x+w*.86, Y+.03+t, z0+.22, P(['#c9b48a','#8d3b2a','#d9d4c6','#3f5a4a','#b9822e','#5a6f86'][Math.floor(e*7.6)%6], .6), 'zyxX', 110); x += w; } }
  for (let i = 0, n = Math.max(1, Math.round(W/2.2)); i < n; i++) { const x = (i+.5)/n*W-W/2; g.box(x-.09, h-.52, z0*.5-.09, x+.09, h-.36, z0*.5+.09, LAMP, 'zY', 255); }
}
function lamp(g, l, q, far) {
  const k = q.k, B = mat('paint', '#1b1c1d'), x = l[1]*k, y = q.Y(l[2]); if (l[0] === 'string') { const x1 = l[3]*k, n = Math.max(3, Math.round((x1-x)/.34)), z = l[4] ?? .25, P = i => { const t = i/n; return [x+(x1-x)*t, y-Math.sin(t*Math.PI)*.10*Math.min(3, x1-x)/3, z]; }; for (let i = 0; i < n; i++) if (!far || i%2 === 0) g.rod(P(i), P(Math.min(n, far ? i+2 : i+1)), .006, B, 3); for (let i = 0; i <= n; i++) { const p = P(i); g.ball(p[0], p[1]-.055, p[2], .032, LAMP, far ? 4 : 6); } return; }
  if (l[0] === 'tube') { const w = (l[3] || 1.2)*k/2; g.box(x-w, y, ZS, x+w, y+.05, ZS+.06, B, 'z'); g.box(x-w+.02, y-.02, ZS+.01, x+w-.02, y, ZS+.05, LAMP, 'zY'); return; }
  if (l[0] === 'goose') { const c = l[3]?.[0] === '#' ? mat('paint', l[3]) : B; g.rod([x,y,ZS], [x,y+.16,.22], .010, c, 5); g.rod([x,y+.16,.22], [x,y+.06,.40], .010, c, 5); g.box(x-.07, y-.05, .34, x+.07, y+.06, .48, c, 'zy'); g.box(x-.06, y-.055, .35, x+.06, y-.045, .47, LAMP, 'zY'); return; }
  if (l[0] === 'globe') { g.box(x-.05, y, ZS, x+.05, y+.10, ZS+.03, B, 'z'); g.rod([x,y+.05,ZS], [x,y+.05,.14], .010, B, 5); g.ball(x, y+.05, .22, .09, LAMP, far ? 6 : 9); return; }
  if (l[0] === 'paper') { const s = l[3] || .34, z = .30, c = [205, ...lin(l[4] || '#fff0cf').map(v => Math.round(v*255))]; g.rod([x,y+s,z], [x,y+s+.10,z], .006, B, 3); for (const [a, b, r] of [[0,.16,.30],[.16,.34,.38],[.34,.66,.42],[.66,.84,.38],[.84,1,.30]]) g.rod([x,y+a*s,z], [x,y+b*s,z], r*s, c, far ? 6 : 10); for (const v of [-.05, .98]) g.rod([x,y+v*s,z], [x,y+(v+.07)*s,z], .24*s, B, far ? 5 : 8); return; }   // paper lantern on a string
  if (l[0] === 'spot') { g.rod([x,y,ZS], [x,y-.02,.16], .008, B, 4); g.rod([x,y+.02,.14], [x,y-.08,.22], .032, B, 6); g.ball(x, y-.085, .222, .026, LAMP, 5); return; }
  g.box(x-.07, y, ZS+.02, x+.07, y+.03, .17, B, 'z'); g.box(x-.055, y+.03, ZS+.035, x+.055, y+.22, .155, LAMP, 'z'); g.box(x-.08, y+.22, ZS+.01, x+.08, y+.26, .18, B, 'z');   // lantern
}
function awning(g, a, q) {
  const w = a.w*q.k/2, x = (a.x || 0)*q.k, y = Math.min(q.T-.05, q.Y(a.y)), d = a.d || 1.1, m = mat(a.t === 'box' ? a.m || 'metal' : 'canvas', a.c || '#333333'); if (a.t === 'box') { g.box(x-w, y, ZS, x+w, y+(a.h || .16), d, m, 'z'); return; }
  const n = 8, h = a.h || d*.8; for (let i = 0; i < n; i++) { const p = i/n*1.5708, t = (i+1)/n*1.5708, A = [Math.cos(p)*d, y+Math.sin(p)*h], B = [Math.cos(t)*d, y+Math.sin(t)*h]; g.quad([x-w,A[1],A[0]], [x+w,A[1],A[0]], [x+w,B[1],B[0]], [x-w,B[1],B[0]], m); g.quad([x+w,A[1],A[0]], [x-w,A[1],A[0]], [x-w,B[1],B[0]], [x+w,B[1],B[0]], m, 150); for (const s of [-1, 1]) { const c = [x+s*w, y, ZS], e = [x+s*w, A[1], A[0]], f = [x+s*w, B[1], B[0]]; if (s > 0) g.quad(c, f, e, c, m); else g.quad(c, e, f, c, m); } }
}
function onWall(g, [t, x0, y0, w = .5, h = .7, c = '#222222'], q, far) {
  const x = x0*q.k, y = q.Y(y0), m = mat('paint', c), z = ZS; if (t === 'mirror') g.box(x-w/2, y, z, x+w/2, y+h, z+.02, mat('steel', '#dfe3e4')); else if (t === 'tiles') g.box(x-w/2, y, z, x+w/2, y+h, z+.012, mat('tile', c)); else if (t === 'pipe') g.rod([x,y,z+.05], [x,y+h,z+.05], Math.max(.02, w/2), mat('steel', c), 7);
  else if (t === 'clock') { g.rod([x,y+w/2,z], [x,y+w/2,z+.05], w/2, m, 14); g.box(x-w*.33, y+w*.17, z+.05, x+w*.33, y+w*.83, z+.054, mat('paint', '#f3f1ea'), 'z'); } else if (t === 'shelf' || t === 'bottles') { const n = t === 'shelf' ? Math.max(1, Math.round(h/.36)) : 1; for (let i = 0; i < n; i++) { const Y = y+i*h/n; g.box(x-w/2, Y, z, x+w/2, Y+.03, z+.20, mat('smooth', '#7a5a3c'), 'z'); for (let u = -w/2+.05, k = 0; u < w/2-.05; u += .09, k++) { const v = hash(k+i*31, 5), C = mat('paint', ['#7a2b22','#d9c48a','#2f5a40','#e8e4d8','#a86a1e','#36506e'][Math.floor(v*6)]); g.box(x+u, Y+.03, z+.05, x+u+.065, Y+.10+v*.16, z+.13, C, 'zy'); } } }
  else if (t === 'vine') { for (let i = 0, n = Math.round(w*h*(far ? 14 : 34)); i < n; i++) { const u = x-w/2+hash(i, 11)*w, v = y+hash(i, 12)*h, s = .10+hash(i, 13)*.10, d = .03+hash(i, 14)*.12; g.box(u-s/2, v-s/2, z, u+s/2, v+s/2, z+d, mat('paint', ['#2f4a22','#3d5c2b','#4a6b33','#28401f'][i&3]), 'z', 170+hash(i, 15)*85); } } else { g.box(x-w/2, y, z, x+w/2, y+h, z+.03, m); if (!far) g.box(x-w/2+.03, y+.03, z, x+w/2-.03, y+h-.03, z+.034, mat('paint', t === 'menu' ? '#efe9da' : c), 'zxXyY'); }
}
/** what stands before the shop and is nobody's seat */
function thing(g, [t, x0, d = .4, turn = 0, c], q, far, r) {
  const x = x0*q.k, W = (h, o) => mat('smooth', c || h, o), S = mat('steel', '#b9bcbd'), P = h => mat('paint', c || h);
  if (t === 'bench') { g.box(x-.7, .40, d-.2, x+.7, .45, d+.2, W('#8a6238'), ''); for (const s of [-.58, .58]) g.box(x+s-.03, 0, d-.17, x+s+.03, .40, d+.17, P('#222222'), 'yY'); } else if (t === 'sofa') { g.box(x-.8, .10, d-.38, x+.8, .42, d+.38, P('#5a5046'), ''); g.box(x-.8, .42, d-.38, x+.8, .82, d-.18, P('#5a5046'), 'y'); }
  else if (t === 'crate') { const n = 1+Math.floor(r(Math.round(x0*10)+3)*2.4); for (let i = 0; i < n; i++) { const y = i*.27; g.box(x-.29, y, d-.2, x+.29, y+.25, d+.2, c ? P(c) : W('#b08a58'), 'y'); if (i === n-1) for (let k = 0; k < (far ? 6 : 15); k++) g.ball(x-.22+(k%5)*.11, y+.26, d-.12+Math.floor(k/5)*.12, .055, mat('paint', ['#c8321e','#e0912a','#d8c23a','#5f8f2f','#7a2f56','#e9d9b0'][Math.floor(r(Math.round(x0*10)+9)*6)]), 5); } }
  else if (t === 'barrel') { g.rod([x,0,d], [x,.88,d], .28, W('#7a5232'), far ? 8 : 12); g.rod([x,.86,d], [x,.90,d], .30, W('#5a3b22'), far ? 8 : 12); g.box(x-.24, .90, d-.24, x+.24, .905, d+.24, W('#7a5232'), 'y'); } else if (t === 'fridge') { g.box(x-.32, .05, d-.28, x+.32, 1.95, d+.28, P('#c8202a'), ''); g.box(x-.27, .25, d+.28, x+.27, 1.62, d+.285, mat('paint', '#cfe0e4'), 'z'); g.box(x-.30, 1.66, d+.28, x+.30, 1.92, d+.29, LAMP, 'z'); }
  else if (t === 'rack') { for (const s of [-.55, .55]) { g.rod([x+s,0,d], [x+s,1.45,d], .014, S, 5); g.rod([x+s,.02,d-.2], [x+s,.02,d+.2], .014, S, 4); } g.rod([x-.55,1.45,d], [x+.55,1.45,d], .014, S, 5); for (let i = 0; i < 11; i++) { const h = r(i+40); g.box(x-.49+i*.092, .62+h*.2, d-.19, x-.47+i*.092, 1.40, d+.19, mat('paint', ['#d9d4c8','#26282c','#8d3b2a','#4a6078','#c9a45a','#6d7a55','#e8e4da'][Math.floor(h*7)]), ''); } }
  else if (t === 'rope') { for (const s of [-.6, .6]) { g.rod([x+s,0,d], [x+s,.96,d], .022, mat('steel', c || '#c9a45a'), 7); g.ball(x+s, .99, d, .038, mat('steel', c || '#c9a45a'), 6); } for (let i = 0; i < 8; i++) { const a = i/8, b = (i+1)/8, y = u => .90-Math.sin(u*Math.PI)*.26; g.rod([x-.6+1.2*a,y(a),d], [x-.6+1.2*b,y(b),d], .017, mat('paint', '#7a1620'), 5); } }
  else if (t === 'tree') { g.box(x-.22, 0, d-.22, x+.22, .46, d+.22, P('#4a4c4e'), 'y'); g.rod([x,.4,d], [x,1.35,d], .022, mat('smooth', '#5a4430'), 5); for (let i = 0; i < (far ? 9 : 22); i++) { const a = hash(i, 21)*6.283, b = hash(i, 22), s = .13+hash(i, 23)*.10, e = .32*Math.sqrt(hash(i, 24)); g.box(x+Math.cos(a)*e-s/2, 1.15+b*.75, d+Math.sin(a)*e-s/2, x+Math.cos(a)*e+s/2, 1.15+b*.75+s*.8, d+Math.sin(a)*e+s/2, mat('paint', ['#33502a','#3f6132','#2a4522'][i%3]), '', 180+b*75); } }
  else if (t === 'chalk') { g.quad([x-.28,0,d+.16], [x+.28,0,d+.16], [x+.24,.92,d+.02], [x-.24,.92,d+.02], P('#1d2220')); g.quad([x+.28,0,d-.12], [x-.28,0,d-.12], [x-.24,.92,d+.02], [x+.24,.92,d+.02], P('#1d2220')); }
}

// ---------------------------------------------------------------------------------------------- the worker: what is always drawn
const ST = { box:[0, 0, .16], letters:[2, 4, .07], halo:[2, 5, .06], panel:[1, 1, .05], neon:[2, 3, .07], painted:[2, 1, .015] };
/** c = containers of the quarter, o = entry of Buildings.fronts, P = [x, z, nx, nz] of its middle, br = look of the business, seen from afar: skin as quads that go away when the kit stands there */
export function dress(c, B, f, u, o, P, br) {
  const q = front(o.name), { R, W, T, H } = q, y0 = B.y0+o.dy, yaw = Math.atan2(P[2], P[3]), at = (x, z = 0) => [P[0]+x*P[3]+z*P[2], P[1]-x*P[2]+z*P[3]], D = c.D, sk = lin(R.skin?.[1] || '#d8d0c0'), Z = .02;
  D.own = f.bent ? 0 : B.slot+1; if (!f.bent) for (const [a, b, u0, v] of cells(-W/2, W/2, 0, T, q.holes)) { const p = at(a, Z), r = at(b, Z); D.quad([p[0],o.dy+u0,p[1]], [r[0],o.dy+u0,r[1]], [r[0],o.dy+v,r[1]], [p[0],o.dy+v,p[1]], sk, 9|128); }
  for (const a of [].concat(R.awning || [])) { const x = (a.x || 0)*q.k, w = a.w*q.k, y = Math.min(T-.05, q.Y(a.y)), p = at(x), d = a.d || 1.2; if (!a.t || a.t === 'drop') c.awn.push({ x:p[0], z:p[1], nx:P[2], nz:P[3], yaw, w, y:y0+y, col:0, rgb:lin(a.c || '#333333'), d, st:a.stripes ? 1 : 0 }); if (Signs.ok && (a.text || a.logo)) { const box = a.t === 'box', t = at(x, d+(box ? .012 : .045)), S = [t[0], y0+y-(box ? 0 : .415), t[1], yaw, .012]; if (!a.logo || !c.signs.logo(S, a.logo, 0, .02, .14, w*.8, 1)) c.signs.text(S, a.font || 'heebo', a.text || '', 0, .035, .10, w*.8, lin(a.ink || '#ffffff'), 1); } }
  if (!Signs.ok) return; const g = c.signs; for (const s of q.sign) sign(g, s, R, y0, yaw, at);
  if (R.sign === undefined) { const h = clamp(T-H-.05, .28, br ? .9 : .62), p = at(0, .03); g.shop({ x:p[0], y:y0+Math.min(H+.03, T-h), z:p[1], yaw, br, w:Math.min(13, W*.985), h, z1:.16, u, off:!u.open, blade:null }); }
  if (R.blade) { const b = R.blade, w = b.w || .6, h = b.h || .6, p = at((b.x || 0)*q.k, .40-.3+w/2), y = y0+q.Y(b.y || 2.5), A = yaw+Math.PI/2, col = lin(b.board || '#141414'), ink = lin(b.ink || '#ffffff'); g.board(p[0], y, p[1], A, w, h, .09, col, 8); for (const [a, z] of [[A, .092], [A+Math.PI, .002]]) { const S = [p[0], y, p[1], a, z]; if (!b.logo || !g.logo(S, b.logo, 0, h*.14, h*.72, w*.84, 0, b.mono ? ink : [1,1,1])) g.text(S, b.font || 'heebo', b.text || R.en?.[0] || R.he[0], 0, h*.36, Math.min(h*.34, .2), w*.84, ink, 0); } }
  for (const w of R.wall || []) if (w[6]) { const p = at(w[1]*q.k, ZS+.02), L = [].concat(w[6]), h = w[4]/(L.length+.6); L.forEach((s, i) => g.text([p[0], y0+q.Y(w[2]), p[1], yaw, .03], 'gveret', s, 0, w[4]-h*(i+1), h*.6, w[3]*.86, lin(w[0] === 'menu' ? '#2a2622' : '#ffffff'), 1)); }
}
function sign(g, s, R, y0, yaw, at) {
  const [st, lt, d] = ST[s.t] || ST.panel, ink = lin(s.ink || '#ffffff'), p = at(s.x, .022), D = s.board ? d : .02, P = [p[0], y0+s.y, p[1], yaw, D+.012], L = Array.isArray(s.text) ? s.text : null, i = g.t.length;
  if (s.board) g.board(p[0], y0+s.y, p[1], yaw, s.w, s.h, D, lin(s.board), st, s.t === 'neon' ? ink : s.t === 'halo' ? [1,.78,.48] : [0,0,0]);
  if (s.repeat) { const n = Math.max(1, Math.round(s.h/.17)), h = s.h/n; for (let j = 0; j < n; j++) { const m = Math.max(1, Math.round(s.w/(h*.62*(s.text.length*.55+1)))); for (let k = 0; k < m; k++) g.text(P, s.font || 'gveret', s.text, (k+.5)/m*s.w-s.w/2, j*h+h*.26, h*.62, s.w/m*.94, ink, lt); } return; }
  if (L) { const h = s.h/L.length; L.forEach((t, j) => g.text(P, s.font || 'heebo', t, 0, s.h-(j+1)*h+h*.24, h*.6, s.w*.92, ink, lt)); return; }
  g.mark(P, { logo:s.logo, word:s.text || R.he?.[0] || R.en[0], sub:!!(s.logo && s.text && s.both), font:s.font, mono:s.mono, word2:s.text2, ink2:s.ink2, icon:s.icon }, s.h, s.w-.12, lt, ink); g.grow(P, i, s.w-.10, s.h);
}
