// Shops whose goods are known one by one (data/ware.js): walls, window and tables with the sets of that shop, LEGO at LEGO, comics at Comikaza. Behind the till hangs the real logo on its own ground.
import { S } from './shape.js';
import * as K from './kits.js';
import { PI } from './lay.js';
import { retail } from './kinds_shop.js';
import { GOODS } from './mat.js';
import { face } from '../signs.js';
import { wareOf } from '../../../data/ware.js';
const W = '#ffffff', PRINT = /^(filmposter|flash|iris)$/, HOOK = /^(tcg|case)$/, PILE = /^(tshirt|linen|under|kidwear)$/, list = k => GOODS.sets[k] || [], see = k => GOODS.row?.[k]?.[1], tall = k => list(k).reduce((a, it) => Math.max(a, it[2]/100), .1);
const lum = c => { const n = parseInt(String(c).slice(1), 16); return ((n >> 16)*.3+(n >> 8 & 255)*.59+(n & 255)*.11)/255; }, grey = c => { const n = parseInt(String(c).slice(1), 16), q = [n >> 16, n >> 8 & 255, n & 255]; return Math.max(...q)-Math.min(...q) < 40; };
/** a row of pictures side by side from x0 to x1, standing on y */
function stand(m, k, x0, x1, y, z, gap = .012, miss = .05) { const L = list(k), r = m.r; let a = x0; while (L.length) { const it = L[Math.floor(r()*L.length)], w = it[1]/100, h = it[2]/100; if (a+w > x1) break; if (r() > miss) K.pic(m, it[0], a+w/2, y+h/2, z, w, h); a += w+gap; } }
/** white back wall: the same white as the ground of the pictures, so that only the thing itself is seen */
const white = (m, x0, y0, x1, y1, z) => m.g.use(W, S.pic).cell(K.cell('blank0')).sheet(x0, y0, x1, y1, z);
/** boxes, comics, games: every board as high as its goods */
function boxes(m, len, ks, C, top = 1.98) { const B = [], G = []; let y = .13; for (let i = 0; y+tall(ks[i%ks.length]) < top; i++) { const k = ks[i%ks.length]; B.push(y); G.push([k]); y += tall(k)+.055; } K.shelf(m, len, { goods:G, boards:B, h:y+.02, col:C.col, of:C.of, run:3, gap:.02, d:C.d || .36, even:C.d < .3 }); }
/** things on boards in front of a white back, a cupboard below */
function niche(m, len, ks, C, top = 2.12, y0 = .36, D = .34) {
  const g = m.g, x = len/2, Y = []; let y = y0; for (let i = 0; i < 12; i++) { const k = ks[i%ks.length], h = Math.max(.19, tall(k)+.06); if (y+h > top) break; Y.push([y, k]); y += h; } if (!Y.length) return;
  g.use(C.base || C.acc, S.satin).box(-x, 0, 0, x, y0-.02, D-.02, 'zy'); white(m, -x, y0, x, y, .022); g.use(C.col, S.satin).box(-x, y0, 0, -x+.02, y, D, 'z').box(x-.02, y0, 0, x, y, D, 'z').box(-x, y, 0, x, y+.05, D, 'z'); g.goods(true);
  for (const [q, k] of Y) { g.use(C.col, S.satin).box(-x+.02, q-.022, .022, x-.02, q, D-.02, 'xXz'); stand(m, k, -x+.05, x-.04, q, D*.42); } g.goods(false); if (C.light !== 0) g.use('#fff4e0', S.on, .10).box(-x+.04, y-.012, D-.06, x-.04, y, D-.04, 'Y'); m.hit(-x, 0, 0, x, y, D, 'wood'); m.browse.push(m.spot('look', (m.r()-.5)*len*.5, D+.44, PI, { of:C.of }));
}
/** posters, sheets of a studio, pictures of eyes: hung in rows with a thin frame */
function prints(m, len, k, C) { const L = list(k), g = m.g; if (!L.length) return; const w = L[0][1]/100, h = L[0][2]/100, n = Math.max(1, Math.floor((len-.04)/(w+.07))), rows = Math.max(1, Math.floor(1.95/(h+.08))), y0 = 1.42-(rows-1)*(h+.08)/2; for (let j = 0; j < rows; j++) for (let i = 0; i < n; i++) { const it = L[(i*3+j*2+Math.floor(m.r()*L.length))%L.length], x = (i-(n-1)/2)*(w+.07), y = y0+j*(h+.08); g.use('#1b1c1e', S.satin).box(x-w/2-.014, y-h/2-.014, 0, x+w/2+.014, y+h/2+.014, .016, 'z'); K.pic(m, it[0], x, y, .018, w, h); } m.browse.push(m.spot('look', 0, .75, PI, { of:C.of })); }
const wall = (k, C) => (m, l) => PRINT.test(k) ? prints(m, l, k, C) : HOOK.test(k) ? K.hooks(m, l, { goods:[k], of:C.of, col:C.col }) : see(k) ? niche(m, l, [k], C) : boxes(m, l, [k], C);
/** in the middle: a low shelf from both sides, folded things on a table, or a table with a white stand on it */
function middle(m, len, k, C) {
  if (PILE.test(k)) return K.island(m, len, .8, { of:C.of }); if (!see(k) && !PRINT.test(k) && !HOOK.test(k)) { for (const s of [0, PI]) { m.at(0, 0, 0, s); boxes(m, len, [k], { ...C, d:.34 }, 1.3); m.up(); } return; }
  K.island(m, len, .76, { of:C.of, h:.80, col:C.col, put:(m, h) => { const q = PRINT.test(k) ? 'gift' : k, H = Math.min(.62, tall(q)+.05); m.g.use(C.acc, S.satin).box(-len/2+.06, h, -.03, len/2-.06, h+H+.02, .03, 'zZy'); for (const s of [0, PI]) { m.at(0, h, 0, s); white(m, -len/2+.07, .005, len/2-.07, H, .032); stand(m, q, -len/2+.09, len/2-.08, 0, .16, .02, .02); m.up(); } } });
}
/** the window: a step with the best pieces before a low white back */
const window = (ks, C) => (m, len) => { const g = m.g, x = len/2, k = ks.find(k => !PRINT.test(k) && !HOOK.test(k)); g.use(C.acc, S.satin).box(-x, 0, .02, x, .28, .60, 'z'); m.hit(-x, 0, 0, x, .28, .60, 'wood'); g.goods(true); if (!k) { const L = list(ks[0]), w = L[0][1]/100, h = L[0][2]/100, n = Math.max(1, Math.floor((len-.1)/(w+.12))); if (h > .3) for (let i = 0; i < n; i++) { const it = L[(i*2+m.e.id)%L.length], X = (i-(n-1)/2)*(w+.12); g.use('#1b1c1e', S.satin).box(X-w/2-.012, .34, .24, X+w/2+.012, .364+h, .255, 'z'); K.pic(m, it[0], X, .352+h/2, .257, w, h); } else K.stock(m, [ks[0]], -x+.06, x-.06, .28, .3, .3, { run:2, gap:.1, deep:0, up:0 }); }
  else if (see(k)) { const h = Math.min(1.0, tall(k)*(tall(k) < .3 ? 2 : 1)+.16); g.use(C.acc, S.satin).box(-x+.05, .28, .06, x-.05, .32+h, .10, 'x'); white(m, -x+.06, .29, x-.06, .31+h, .102); stand(m, k, -x+.10, x-.08, .28, .34, .05, 0); if (tall(k) < .3) { g.use(C.col, S.satin).box(-x+.05, .30+h/2, .10, x-.05, .32+h/2, .28, 'z'); stand(m, k, -x+.10, x-.08, .32+h/2, .24, .05, 0); } }
  else { K.stock(m, [k], -x+.06, x-.06, .28, .50, .7, { run:1, gap:.06, deep:0, up:0 }); g.use(C.col, S.satin).box(-x+.08, .28, .10, x-.08, .33+tall(k), .30, 'z'); K.stock(m, [ks.find(q => q !== k && !see(q) && !PRINT.test(q)) || k], -x+.12, x-.12, .33+tall(k), .29, .6, { run:2, gap:.12, deep:0, up:0 }); } g.goods(false); };
/** colours of the shop out of its own logo: the ground or the strongest colour for tables and window, dark shelves when the ground is dark */
function colours(u, of) { const f = u.item ? face('c'+u.item) : null, night = !!f && lum(f.board) < .22, acc = f && !grey(f.board) ? f.board : f?.ink && !grey(f.ink) ? f.ink : night ? '#1f2022' : '#3a3e42'; return { night, acc, col:night ? '#3a3b3f' : '#f1efea', of }; }
/** wall behind the till: the logo of the shop on its own ground, once in every room */
export function logowall(m, len, u) { const f = u?.item && !m.logoed ? face('c'+u.item) : null; if (!f) return false; m.logoed = true; const g = m.g, x = len/2, H = Math.min(m.h, 2.6); g.use(f.board, S.satin).box(-x, 0, 0, x, H, .02, 'z'); m.logo(f.logo, 0, 1.92, .026, Math.min(.52, len*.34), { max:len-.24, col:f.ink }); return true; }
/** boards over the counter of a very small shop with goods of its own; false = its kind says enough */
export function over(m, len) { const w = m.e.m && wareOf(m.e.m), k = w?.a; if (!k || !list(k).length) return false; const C = colours(m.e.m, m.e.kind); if (see(k)) niche(m, len, [k, w.b && see(w.b) ? w.b : k], C, 2.3, 1.12, .24); else if (PRINT.test(k)) prints(m, len, k, C); else K.backshelf(m, len, { goods:[k], d:.2, Y:tall(k) > .29 ? [1.14,1.56,1.98] : [1.14,1.46,1.78,2.10], col:C.col }); return true; }
/** the room of a shop with goods of its own, or null */
export function ware(m) {
  const u = m.e.m || m.e.u, w = wareOf(u); if (!w.room || !list(w.a).length) return null; const ks = [w.a, w.b, ...w.more].filter((k, i, L) => k && list(k).length && L.indexOf(k) === i), C = colours(u, m.e.kind), night = C.night, ink = C.acc;
  return retail(m, { styles:night ? ['grey','dark'] : ['white','clean','grey'], shell:{ accent:ink }, light:'track', of:m.e.kind, window:window(ks, C), front:[S.satin, ink], top:[S.satin, night ? '#4a4b50' : '#ece8df'], deco:0, midD:.8, midLen:1.6, mid:(m, l, i) => middle(m, l, ks[i%ks.length], C),
    behind:(m, len) => logowall(m, len, u) || wall(ks[0], C)(m, len), rear:wall(ks[1] || ks[0], C), wall:() => ks.map((k, i) => [PRINT.test(k) ? 1.75 : 1.3, wall(k, C), i ? 3-Math.min(2, i) : 4, true]) });
}
