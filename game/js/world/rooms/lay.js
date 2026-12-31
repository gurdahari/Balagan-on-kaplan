// Building blocks of a layout, used by the kinds: where the doors leave room, styles, rows of lamps, stretches of wall, counters with till.
import { S } from './shape.js';
import * as K from './kits.js';
import { GOODS } from '../../../data/rooms.js';
import { styles, colours, crest, sells, bench, walls, chain } from './brand.js';
export const PI = Math.PI;
/** wall that is farther from the doors, for the till; the other one */
export const calm = m => { const [a, b] = m.way(); return a-m.x0 > m.x1-b+.05 ? 'L' : m.x1-b > a-m.x0+.05 ? 'R' : m.r() < .5 ? 'L' : 'R'; }, other = s => s === 'L' ? 'R' : 'L', back = s => s === 'L' ? 1 : -1;
/** first z at which something `d` deep on this side does not stand in the way of a door */
export const from = (m, side, d) => { const [a, b] = m.way(); return (side === 'L' ? a-m.x0 : m.x1-b) > d+.10 ? -.24 : -1.28; };
/** free stretches along the shop front, left and right of the doors: [from, to] in x */
export const bays = (m, min = .5) => { const L = []; let x = m.x0+.06; for (const [a, b] of [...m.gaps].sort((p, q) => p[0]-q[0])) { if (a-.05-x > min) L.push([x, a-.05]); x = b+.05; } if (m.x1-.06-x > min) L.push([x, m.x1-.06]); return L; };
/** rows of ceiling lamps over the whole room: f(x, z) puts one */
export const rows = (m, dx, dz, f, d = m.d) => { const nx = Math.max(1, Math.round(m.w/dx)), nz = Math.max(1, Math.round((d-.4)/dz)); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) f(m.x0+(i+.5)*m.w/nx, -.3-(j+.5)*(d-.4)/nz, i, j); };
/** fills a stretch of a wall with pieces: [[length, build, weight, stretch], ...], build(m, length); what would stand in the way is left out */
export function *run(m, side, from, to, L) {
  let a = Math.min(from, to), miss = 0; const b = Math.max(from, to), set = (q, len) => m.put(() => { m.on(side, a+len/2, 0); q[1](m, len-.02); m.up(); }); let last = -1; while (b-a > .5) {
    const fit = L.map((q, i) => [q, i]).filter(([q, i]) => q[0] <= b-a+.02 && (i !== last || L.length < 2)); if (!fit.length) { const q = L.find(q => q[3]); if (q && b-a > .6) set(q, b-a); break; }
    let t = m.r()*fit.reduce((s, q) => s+(q[0][2] || 1), 0), k = fit[0]; for (const q of fit) if ((t -= q[0][2] || 1) <= 0) { k = q; break; } let len = k[0][0]; if (k[0][3] && b-a-len < .7) len = b-a; if (set(k[0], len)) { a += len; miss = 0; } else if (++miss > 2) { a += .35; miss = 0; } last = k[1]; yield;
  }
}
/** counter with till along a side wall; returns z at which the way behind it opens */
export function till(m, side, z, len, o = {}) { const D = .54, keep = o.keep || .74, s = back(side), h = o.h || .98; m.on(side, z-len/2, keep+D/2); K.counter(m, len, { d:D, ...o }); K.register(m, s*(len/2-.42), h, -.04, { side:.33 }); m.spot('keep', s*(len/2-.42), -D/2-.34, 0, { clips:o.clips }); m.spot('till', s*(len/2-.42), D/2+.42, PI, { of:sells(m, o.of) }); o.more?.(m, len, D, s); m.up(); crest(m, side, z-len/2, len+.3); return z-len-.62; }
/** counter near the back wall that looks to the street; returns z of its front */
export function backtill(m, x, len, o = {}) { const D = .54, keep = o.keep || .78, h = o.h || .98; m.on('B', x, keep+D/2); K.counter(m, len, { d:D, ...o }); K.register(m, -len/2+.40, h, -.04, { side:-.33 }); m.spot('keep', -len/2+.40, -D/2-.34, 0, { clips:o.clips }); m.spot('till', -len/2+.40, D/2+.42, PI, { of:sells(m, o.of) }); o.more?.(m, len, D); m.up(); crest(m, 'B', x, len+.3); return m.z0+keep+D; }
/** counter of a cafe or food shop along a side: glass case at the street end, then the till, then machines */
export function foodbar(m, side, z, len, o = {}) {
  const s = back(side), keep = o.keep || 1.0, D = .60, cl = Math.min(o.case ?? 1.3, len-.9), rest = len-cl; m.on(side, z-len/2, keep+D/2); if (cl > .5) { m.at(-s*(len/2-cl/2), 0, -D/2-.08); K.vitrine(m, cl-.01, { kind:'food', col:o.front?.[1], l:o.front?.[0], put:o.put, step:o.step || .32, look:false }); m.up(); } m.at(s*(len/2-rest/2), 0, 0); K.counter(m, rest, { d:D, front:o.front, top:o.top }); K.register(m, -s*(rest/2-.36), .98, -.05, { side:s*-.02+.33 }); if (o.machine !== 0 && rest > 1.35) (o.machine || ((m, x) => K.espresso(m, x, .98, -.02, o.steel)))(m, s*(rest/2-.72), rest); m.spot('keep', -s*(rest/2-.36), -D/2-.36, 0, { clips:o.clips }); m.spot('till', -s*(rest/2-.36), D/2+.42, PI, { of:sells(m, o.of) }); if (len > 3.0 && m.w > 3.2) m.spot('staff', s*(rest/2-.7), -D/2-.36, 0, { clips:['work_mid','work_counter','work_mid'] }); m.up(); m.up(); return z-len-.66;
}
/** wall behind such a counter: board with the menu, shelves */
export function behind(m, side, z, len, o = {}) { m.on(side, z-len/2, 0); if (o.tiles) m.g.use(o.tiles[1], o.tiles[0]).box(-len/2, .0, 0, len/2, o.tiles[2] || 2.1, .012, 'z'); if (o.menu) K.menu(m, 0, 2.32, Math.min(len-.1, o.wide || 2.2), Math.min(1.0, m.h-1.95), o.title || 'תפריט', o.menu.map(q => [q.he, q.nis]), { font:o.font, two:o.menu.length > 5, lit:o.lit, col:o.board, accent:o.accent, text:o.boardText }); o.put?.(m, len); m.up(); }
/** the boards of a menu from data/rooms.js */
export const card = (k, n = 8) => (GOODS[k] || []).filter(q => q.nis).slice(0, n);
/** door in the back wall in the corner away from `side`; returns the free stretch of the back wall */
export function yard(m, side, what = 'staff', o = {}) { const x = side === 'L' ? m.x1-.58 : m.x0+.58; m.on('B', x, 0); K.backdoor(m, 0, what, o); m.up(); return side === 'L' ? [m.x0+.02, x-.52] : [x+.52, m.x1-.02]; }
/** pictures, posters and other things on a wall that is free: x along the wall between a and b */
export function hang(m, side, a, b, o = {}) { const n = Math.floor((b-a)/(o.step || 1.1)); for (let i = 0; i < n; i++) { const x = a+(i+.5)*(b-a)/n; m.on(side, x, 0); if (o.put && o.put(m, 0, i) !== false); else if (o.posters) K.poster(m, Math.floor(m.r()*12), 0, 1.68+(m.r()-.5)*.1, .9+m.r()*.3, o.framed ?? m.r() < .6); else K.art(m, Math.floor(m.r()*10), 0, 1.62, .46+m.r()*.2, .40+m.r()*.24, { spot:false, tag:false, col:o.col }); m.up(); } }
/** everything a style fixes: floor, wall, ceiling, wood, colour, warm or cold light */
export const STYLE = {
  white:{ floor:[S.terrazzo,'#cfcabf'], wall:[S.plaster,'#f2efe8'], ceil:[S.plaster,'#f1eee8'], skirt:'#d8d4ca', wood:'#c9a878', dark:'#8a6a48', accent:'#2f6a5a', light:[.80,.745,.66] },
  wood:{ floor:[S.parquet,'#b08a5e'], wall:[S.plaster,'#e9e0d0'], ceil:[S.plaster,'#efe9de'], skirt:'#8a6a48', wood:'#8a5a34', dark:'#5a3a24', accent:'#a8482a', light:[.82,.71,.56] },
  tiles:{ floor:[S.marble,'#cfc9bd'], wall:[S.plaster,'#efeae0'], ceil:[S.plaster,'#f1ece2'], skirt:'#5a5a52', wood:'#9a6a42', dark:'#3f2c1e', accent:'#1f5a4a', dado:[1.32,S.tiles,'#3f7a66'], light:[.80,.73,.61] },
  grey:{ floor:[S.concrete,'#a5a29b'], wall:[S.concrete,'#c4c0b8'], ceil:[S.concrete,'#a9a69f'], skirt:null, wood:'#b89468', dark:'#2a2c2e', accent:'#e0a02c', light:[.80,.72,.60] },
  dark:{ floor:[S.parquet,'#6a4a32'], wall:[S.plaster,'#3a3f42'], ceil:[S.plaster,'#2a2c2e'], skirt:'#1c1c1e', wood:'#6a4226', dark:'#241a14', accent:'#d8a03a', light:[.78,.60,.40] },
  brick:{ floor:[S.deck,'#8a6a4c'], wall:[S.brick,'#6f574d'], ceil:[S.plaster,'#d8d0c2'], skirt:null, wood:'#6a4226', dark:'#2a1d14', accent:'#c8502a', light:[.80,.66,.47] },
  pink:{ floor:[S.terrazzo,'#e2d0c8'], wall:[S.plaster,'#f0d9d0'], ceil:[S.plaster,'#f6ece6'], skirt:'#d8b4a8', wood:'#d8b48a', dark:'#7a3a3a', accent:'#c84a5a', light:[.82,.73,.66] },
  green:{ floor:[S.parquet,'#a8825a'], wall:[S.plaster,'#5a7a68'], ceil:[S.plaster,'#eae6da'], skirt:'#3a5244', wood:'#a87a4a', dark:'#2a3a30', accent:'#e8c25a', light:[.82,.71,.56] },
  clean:{ floor:[S.tiles,'#dcdcd8'], wall:[S.plaster,'#f4f5f4'], ceil:[S.panels,'#f0f1f0'], skirt:'#c4c8ca', wood:'#d8c8b0', dark:'#5a6a74', accent:'#1f7aa8', light:[.755,.765,.755] },
};
/** picks one of these styles, builds the shell and sets the light; returns the style */
export function dress(m, names, o = {}) { const b = chain(m), n = m.pick(b ? styles(b) : names), s = { ...STYLE[n], ...o, name:n, ...(b ? colours(b, STYLE[n]) : m.br && { accent:m.br.in.accent }) }; if (!b && s.wall[0] === S.brick && m.r() < .85) { s.sides = { [m.pick(['B','B','L','R'])]:s.wall, ...s.sides }; s.wall = [S.plaster, m.pick(['#e9e2d4','#d8cfc0','#f0ece2','#c9bfae'])]; }   // bare brick on one wall is enough
  if (b) Object.assign(s, walls(b, s)); m.shell(s); m.lampCol = s.light; if (n === 'dark') m.amb = .20; return s; }
// ------------------------------------------------------------------ lamps, walls, doors
/** lamps over the whole room by name */
export function lights(m, kind, o = {}) {
  const y = o.y || Math.min(m.h-.78, 2.42), c = o.col, d = o.d || m.d; if (kind === 'tube') rows(m, 3.0, 2.1, (x, z) => K.tube(m, x, z, 1.25, { yaw:PI/2 }), d); else if (kind === 'panel') rows(m, 2.4, 2.3, (x, z) => K.panel(m, x, z, .6), d); else if (kind === 'track') for (const x of m.w > 3.4 ? [-m.w*.23, m.w*.23] : [0]) K.track(m, x, -d/2-.1, d-1.1, Math.max(3, Math.round(d/1.1)), { yaw:PI/2, two:true, col:c });
  else if (kind === 'bulb') rows(m, 1.7, 1.8, (x, z) => K.pendant(m, x, y+(m.r()-.5)*.24, z, { kind:2 }), d); else rows(m, 2.1, 2.1, (x, z) => K.pendant(m, x, y, z, { kind:{ shade:0, globe:1, plate:3 }[kind] || 0, col:c, r:o.r }), d);
}
/** a string of small lamps from wall to wall */
export function strings(m, z0, z1, y = 2.45) { const g = m.g, n = Math.max(2, Math.round((z0-z1)/1.5)); for (let i = 0; i < n; i++) { const za = z0-i*(z0-z1)/n, zb = za-(z0-z1)/n, k = 8, s = i%2 ? 1 : -1; let p = null; for (let j = 0; j <= k; j++) { const t = j/k, q = [s*(m.x0+.02+(m.w-.04)*t), y-.30*4*t*(1-t), za+(zb-za)*t]; g.use('#1a1a1a', S.matt); if (p) g.rod(...p, ...q, .004, 3); if (j && j < k) { g.use('#ffcf80', S.glow, .55); K.ball(g, q[0], q[1]-.035, q[2], .022, 6, 3); m.halo(q[0], q[1]-.035, q[2], .34, '#ffb050', .26); } p = q; } m.lamp(0, y-.3, (za+zb)/2, .35, 0); } }
/** neon letters on a wall */
export const neon = (m, side, c, y, t, col = '#ff5a8a', H = .24) => { m.on(side, c, 0); m.text(t, 0, y, .03, H, { col, font:'dorian', max:2.4, st:4 }); m.lamp(0, y, .5, .3, 0); const w = Math.min(2.4, t.length*H*.5), n = Math.max(2, Math.round(w/.4)); for (let i = 0; i < n; i++) m.halo(-w/2+(i+.5)*w/n, y, .06, 1.25, col, .10); m.up(); };
/** toilet and staff doors in the back wall: x of the middle of the free lane, room for two or one */
export function exits(m, x, o = {}) { const put = (a, w) => m.put(() => { m.on('B', a, 0); K.backdoor(m, 0, w, { col:o.col }); m.up(); }); if (o.two) { put(x-.54, 'staff'); put(x+.54, 'wc'); } else put(x, o.what || 'staff'); }
/** things every shop has: mat, camera, cooler, clock, extinguisher */
export function usual(m, opp, o = {}) { const [a, b] = m.way(); if (o.mat !== 0) K.mat(m, (a+b)/2, -.60, Math.min(1.4, b-a), .6, o.mat || '#3b3a38'); if (o.cam !== 0) K.camera(m, opp === 'R' ? m.x1-.16 : m.x0+.16, m.h, m.z0+.4); if (o.cool !== 0) { m.on(opp, Math.max(m.z0+.6, -1.9), 0); K.cooler(m, 0, m.h-.40); m.up(); } }
/** a narrow deep room without seats gets a wall across it at z: what lies behind is the store */
export function shorten(m, s, z) { if (m.z0 > z-.8) return; m.g.use(...s.wall.slice().reverse()).box(m.x0, 0, z-.08, m.x1, m.h, z, 'z'); m.hit(m.x0, 0, z-.10, m.x1, m.h, z, 'stone'); m.z0 = z; }
/** benches with tables along a side wall */
export function *benches(m, side, za, zb, o = {}) { const L = za-zb; if (L < .86) return; const n0 = m.tables.length; if (!m.put(() => { m.on(side, (za+zb)/2, 0); K.booths(m, L, { step:.94, ...o }); m.up(); })) { if (L > 2.7) { yield* benches(m, side, za, (za+zb)/2+.05, o); yield* benches(m, side, (za+zb)/2-.05, zb, o); } return; } yield; if (o.lamp) for (let i = n0; i < m.tables.length; i += o.every || 2) { const t = m.tables[i]; K.pendant(m, t.x, o.lampY || 1.78, t.z, { kind:o.lamp-1, col:o.lampCol, r:.13 }); } }
/** tables that stand free between xa, xb and za, zb; o.table goes to kit_eat.js */
export function *free(m, xa, xb, za, zb, o = {}) {
  const W = xb-xa, L = za-zb, four = W >= 1.25 && !o.small, w = four ? 1.2 : .66, nx = Math.floor((W+.72)/(w+.72)), nz = Math.floor((L+.25)/1.62); if (nx < 1 || nz < 1 || W < .66) return; for (let j = 0; j < nz; j++) { for (let i = 0; i < nx; i++) { const x = xa+(i+.5)*W/nx, z = za-(j+.5)*L/nz; if (o.skip?.(x, z)) continue; const T = o.table || {}; if (!m.put(() => { if (four) table(m, x, z, { ...T, kind:'long', w:1.2, d:.70 }); else table(m, x, z, { ...T, kind:T.kind === 'round' ? 'round' : 'square', n:2 }); }) && !(four && m.put(() => table(m, x, z, { ...T, kind:'square', n:2 })))) continue; if (o.lamp) K.pendant(m, x, o.lampY || 1.80, z, { kind:o.lamp-1, col:o.lampCol, r:.16 }); } yield; }
}
const table = (m, x, z, o) => K.table(m, x, z, 0, o);
/** boards with stools behind the window panes; returns the bays that were used */
export function windowbar(m, o = {}) { const L = bays(m, .75).filter(q => !o.not || q[1] <= o.not[0]+.02 || q[0] >= o.not[1]-.02); return L.filter(([a, b]) => m.put(() => { m.on('F', (a+b)/2, 0); K.ledge(m, b-a, o); m.up(); })); }
// ------------------------------------------------------------------ counters of food shops and bars, along a side wall ('L' 'R', c = z) or the back wall ('B', c = x); s = 1 when the free end lies at +x of the piece
/** chains with a row of screens over the counter */
export const QUICK = /^(burger|pizza|street|asian|juice|gelato|hummus|italian)$/;
export function servery(m, side, c, len, s, o = {}) {
  const b = m.br; if (chain(m)) o = { ...o, front:bench(b), tiles:o.tiles && [S.tilesP, b.in.wall, 2.0], lit:true };
  const keep = o.keep || 1.0, D = .60, cl = Math.min(o.case ?? 1.3, len-.95), rest = len-cl; m.on(side, c, keep+D/2); if (cl > .5) { m.at(-s*(len/2-cl/2), 0, -D/2-.08); K.vitrine(m, cl-.01, { kind:'food', col:o.front?.[1], l:o.front?.[0], put:o.put, step:o.step || .32, look:false }); m.up(); }
  m.at(s*(len/2-rest/2), 0, 0); K.counter(m, rest, { d:D, front:o.front, top:o.top }); K.register(m, -s*(rest/2-.36), .98, -.05, { side:.33 }); if (o.machine && rest > 1.3) o.machine(m, s*(rest/2-.70), rest); m.spot('keep', -s*(rest/2-.36), -D/2-.38, 0, { clips:o.clips }); m.spot('till', -s*(rest/2-.36), D/2+.42, PI, { of:sells(m, o.of) }); if (len > 2.9 && m.w > 3.2) m.spot('staff', s*(rest/2-.6), -D/2-.38, 0, { clips:o.work || ['work_mid','work_counter','work_mid'] }); m.up(); m.up();
  m.on(side, c, 0); if (o.tiles) m.g.use(o.tiles[1], o.tiles[0]).box(-len/2, 0, 0, len/2, o.tiles[2] || 2.0, .012, 'z'); const F = chain(m) && QUICK.test(m.br.kind) && len > 1.5; if (o.menu && F) K.screens(m, 0, Math.min(m.h-.40, 2.36), Math.min(len-.05, 3.6), Math.min(.62, m.h-2.1), o.menu); else if (o.menu) K.menu(m, 0, Math.min(m.h-.55, 2.42), Math.min(len-.1, o.wide || 2.3), Math.min(.98, m.h-2.02), o.title || 'תפריט', o.menu.map(q => [q.he, q.nis]), { font:o.font, two:o.menu.length > 4, lit:o.lit, col:o.board, accent:o.accent, text:o.boardText }); o.behind?.(m, len, s); m.up(); if (b && !o.menu) crest(m, side, c, len); else if (b) (m.crests ||= []).push(side);
}
export function barside(m, side, c, len, s, o = {}) {
  m.on(side, c, 0); K.backbar(m, len-.06, o.backbar); K.bottles(m, len-.06, { wine:o.wine, bright:true, Y:m.h > 3 ? undefined : [1.12,1.46], ...o.bottles }); m.up(); const H = 1.06, e = len/2-.40; m.on(side, c, .55+.86+.29); K.barline(m, len, { free:[Math.min(-s*len/2, -s*(len/2-.75)), Math.max(-s*len/2, -s*(len/2-.75))], ...o }); const T = o.taps || ['goldstar','maccabee','heineken'], tw = T.length*.056+.12, tx = s*Math.min(len/2-.22-tw, .55+tw-e); K.taps(m, tx, H, -.02, T); K.register(m, -s*e, H, -.08, { side:.30 }); m.g.goods(true); for (let i = 0; i < 6; i++) K.glass(m.g, tx+s*(tw+.14+i*.085), H, -.2+(i%2)*.07); if (o.pints) for (const q of m.bar) if (q.row === m.bars && m.r() < .34) K.pint(m.g, q.u+.13, H, .12, .15+m.r()*.85, m.r() < .25); m.g.goods(false);
  m.spot('keep', -s*e, -.29-.44, 0, { clips:o.clips || ['work_counter','work_mid','lean_wall'] }); m.spot('till', -s*e, .29+.44, PI, { of:sells(m, o.of || 'bar') }); if (len > 2.6) m.spot('staff', Math.abs(tx+s*e) > .75 ? tx : s*len*.2, -.29-.44, 0, { clips:['work_mid','work_counter','work_mid','talk_relaxed'] }); m.up(); return 2.5;
}
/** wall with a hatch, the kitchen behind it; returns the z in front of it */
export function pass(m, side, depth, s, o = {}) {
  const { g } = m, zb = m.z0, zp = zb+depth, X = side === 'L' ? 1 : -1, free = side === 'L' ? m.x1-.62 : m.x0+.62, a = Math.min(free-.45, free+.45), b = a+.90, [h0, h1] = side === 'L' ? [m.x0+.42, a-.32] : [b+.32, m.x1-.42], w = s.wall, y0 = 1.04, y1 = 1.92, T = .06, wall = (x0, ya, x1, yb) => { if (x1-x0 < .01) return; g.use(w[1], w[0]).box(x0, ya, zp-T, x1, yb, zp+T, ya < .01 ? 'yY' : 'Y'); if (ya < 1.4) m.hit(x0, ya, zp-T, x1, Math.min(yb, m.h), zp+T, 'stone'); };
  const [d0, d1] = side === 'L' ? [h1, a] : [b, h0]; if (side === 'L') { wall(m.x0, 0, h0, m.h); wall(b, 0, m.x1, m.h); } else { wall(m.x0, 0, a, m.h); wall(h1, 0, m.x1, m.h); } wall(Math.min(d0, d1), 0, Math.max(d0, d1), m.h); wall(h0, 0, h1, y0); wall(h0, y1, h1, m.h); wall(a, 2.06, b, m.h);
  g.use('#b9bcbe', S.metal).box(h0, y0, zp-.16, h1, y0+.03, zp+.22).box(h0, y1-.10, zp+T, h1, y1-.07, zp+.10); for (let i = 0; i < 5; i++) g.use('#fbfaf4', S.matt).sheet(h0+.12+i*(h1-h0-.2)/5, y1-.30+m.r()*.05, h0+.20+i*(h1-h0-.2)/5, y1-.09, zp+.095); for (const x of [h0+(h1-h0)*.3, h0+(h1-h0)*.7]) K.pendant(m, x, y1-.32, zp-.06, { kind:0, col:'#c9ccce', r:.11 }); m.hit(h0, y0, zp-.16, h1, y0+.03, zp+.22, 'metal');
  if (o.tiles !== 0) for (const [q, len, c] of [['B', m.w, 0], ['L', depth, zb+depth/2], ['R', depth, zb+depth/2]]) { m.on(q, c, 0); g.use(o.tileCol || '#eef0ee', S.tiles).box(-len/2, 0, 0, len/2, 2.0, .008, 'z'); m.up(); }
  const [k0, k1] = yard(m, side); m.on('B', (k0+k1)/2, 0); K.kitchen(m, k1-k0-.1, o.kitchen); m.up(); K.tube(m, 0, zb+depth*.62, 1.2, { k:.9 }); m.spot('staff', (k0+k1)/2-X*.2, zb+1.12, PI, { clips:['work_mid','work_table','use'], wear:'cook' }); if (m.w > 4) m.spot('staff', (h0+h1)/2+.3, zp-.55, 0, { clips:['work_counter','work_mid'], wear:'cook' }); m.spot('kitchen', (h0+h1)/2, zp+.62, PI); m.wall = zp+T; return zp+T;
}
