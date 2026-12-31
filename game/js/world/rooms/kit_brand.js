// What only chains have: lit pictures of the things they sell, the row of screens over the counter, the column one orders at. Food is drawn flat, from few coloured shapes, on the plane z of the present place.
import { S } from './shape.js';
import { GOODS } from '../../../data/rooms.js';
import { strong, over, mark, lum } from './brand.js';
const PI = Math.PI;
/** part of an ellipse, from angle a to b */
const oval = (g, x, y, rx, ry, z, a = 0, b = PI*2, n = 12) => { g.room(n+2, n*3); const c = g.v(x+Math.cos((a+b)/2)*rx*.02, y, z, 0, 0, 1); let p = -1; for (let i = 0; i <= n; i++) { const w = a+(b-a)*i/n, q = g.v(x+Math.cos(w)*rx, y+Math.sin(w)*ry, z, 0, 0, 1); if (i) g.t(c, p, q); p = q; } };
const quad = (g, x0, y0, x1, y1, x2, y2, x3, y3, z) => g.face(x0, y0, z, x1, y1, z, x2, y2, z, x3, y3, z, 0, 0, 1);
/** drawings in a square from -1 to 1: d = [oval | quad] with the size and the place built in; b = strong colour of the brand */
const DRAW = {
  burger(o, q) { q('#e0a04c', -.86,-.62, .86,-.62, .94,-.36, -.94,-.36); q('#5a2f1a', -.98,-.38, .98,-.38, .98,-.10, -.98,-.10); q('#f6b92c', -.98,-.10, .98,-.10, .94,0, -.94,0); q('#f6b92c', -.10,-.34, .02,-.34, .42,-.08, -.44,-.08); for (let i = 0; i < 7; i++) o(i%2 ? '#6fae3a' : '#86c04a', -.84+i*.28, .05, .19, .11, 0, PI*2, 8); q('#d63a2a', -.88,.08, .88,.08, .86,.19, -.86,.19); o('#d98b3a', 0, .17, .96, .66, 0, PI); o('#eab066', -.12, .42, .52, .26, 0, PI, 8); for (const [x, y] of [[-.42,.48],[-.12,.62],[.20,.56],[.46,.42],[.04,.38]]) o('#fbeccb', x, y, .05, .032, 0, PI*2, 6); },
  fries(o, q, b) { for (let i = 0; i < 9; i++) { const x = -.52+i*.13, h = .42+((i*37)%5)*.09, l = (i-4)*.05; q(i%2 ? '#f7c948' : '#ffdc74', x,-.1, x+.11,-.1, x+.11+l,h, x+l,h); } q(b, -.52,-.86, .52,-.86, .70,.06, -.70,.06); o('#ffffff', 0, .08, .44, .16, PI, PI*2, 8); },
  nuggets(o, q, b) { q(b, -.80,-.80, .80,-.80, .92,-.18, -.92,-.18); for (const [x, y] of [[-.55,-.02],[0,.04],[.52,-.02],[-.28,.30],[.26,.32]]) { o('#c9812c', x, y, .30, .22); o('#e2a24a', x-.04, y+.04, .22, .14, 0, PI*2, 9); } },
  cup(o, q, b) { q(b, -.40,-.90, .40,-.90, .56,.46, -.56,.46); q('#ffffff', -.50,-.30, .50,-.30, .53,.02, -.53,.02); q('#e9eef0', -.62,.46, .62,.46, .58,.60, -.58,.60); q('#d63a2a', .04,.58, .14,.58, .40,1.0, .30,1.0); },
  coffee(o, q, b) { q('#ffffff', -.42,-.86, .42,-.86, .56,.44, -.56,.44); q(b, -.49,-.42, .49,-.42, .53,.06, -.53,.06); q('#3a2a22', -.64,.44, .64,.44, .58,.62, -.58,.62); },
  cone(o, q) { q('#d59a50', -.06,-.95, .06,-.95, .42,.02, -.42,.02); o('#f6e3c0', -.24, .16, .36, .32); o('#5a3018', .26, .18, .36, .32); o('#e98aa0', 0, .50, .37, .34); o('#ffffff', -.12, .62, .10, .06, 0, PI*2, 7); },
  slice(o, q) { q('#f1c04e', 0,-.92, .01,-.92, .74,.42, -.74,.42); o('#c98238', 0, .42, .80, .24, 0, PI, 8); for (const [x, y] of [[-.26,.18],[.28,.14],[.02,-.26]]) o('#b8302a', x, y, .17, .15, 0, PI*2, 9); for (const [x, y] of [[.02,.26],[-.1,-.02],[.16,-.1]]) o('#3f7a2f', x, y, .07, .045, 0, PI*2, 6); },
  bowl(o, q) { o('#ffffff', 0, -.05, .98, .84); o('#e6d2a4', 0, -.02, .78, .64); o('#c9a24a', 0, .02, .34, .26); for (let i = 0; i < 6; i++) o(i%2 ? '#8a5a24' : '#4f7a3a', Math.cos(i*1.05)*.52, .0+Math.sin(i*1.05)*.40, .09, .07, 0, PI*2, 6); },
  plate(o, q) { o('#ffffff', 0, 0, .98, .80); o('#eef0ee', 0, 0, .78, .62); o('#ffffff', -.28, .10, .34, .26); o('#f3a81c', -.28, .10, .15, .12); q('#c98a45', .08,-.36, .62,-.30, .60,.02, .06,-.06); for (let i = 0; i < 5; i++) o(i%2 ? '#6fae3a' : '#d63a2a', .16+i*.11, .28-(i%2)*.08, .10, .08, 0, PI*2, 7); },
  sandwich(o, q) { q('#c98a45', -.94,-.46, .94,-.46, .90,-.16, -.90,-.16); q('#6fae3a', -1.0,-.18, 1.0,-.18, .98,-.04, -.98,-.04); q('#d63a2a', -.90,-.05, .90,-.05, .88,.06, -.88,.06); q('#fbeccb', -.92,.05, .92,.05, .90,.16, -.90,.16); o('#d79a52', 0, .15, .95, .46, 0, PI); for (let i = 0; i < 3; i++) q('#eabf80', -.5+i*.42,.32, -.42+i*.42,.32, -.28+i*.42,.52, -.36+i*.42,.52); },
  croissant(o) { for (const [x, y, r] of [[-.80,-.32,.20],[.80,-.32,.20],[-.55,-.08,.30],[.55,-.08,.30],[-.24,.12,.38],[.24,.12,.38],[0,.16,.36]]) { o('#b9722c', x, y, r, r*.92); o('#dc9c4c', x-.02, y+.06, r*.72, r*.60, 0, PI*2, 9); } },
  doughnut(o) { o('#a8642a', 0, -.10, .92, .66); o('#dc9a50', 0, .02, .88, .58); o('#ffffff', 0, .22, .66, .32); o('#c8202a', 0, .34, .16, .11, 0, PI*2, 9); },
  loaf(o, q) { o('#8a5228', 0, -.06, .96, .52); o('#c98a45', 0, .02, .90, .46); for (let i = 0; i < 4; i++) q('#f0d8a8', -.56+i*.34,-.10, -.48+i*.34,-.10, -.30+i*.34,.36, -.38+i*.34,.36); },
};
/** which drawing fits a thing on the card */
const WHICH = [[/meal|mini royal|combo/i, 'meal'], [/burger|big mac|mcroyal|schnitzel sandwich/i, 'burger'], [/fries/i, 'fries'], [/nugget/i, 'nuggets'], [/mcflurry|shake|drink|juice|ice aroma|iced|cola/i, 'cup'], [/cappuccino|coffee|^tea/i, 'coffee'], [/golda|gelato|taste|scoop/i, 'cone'], [/pizza|slice|dish of/i, 'slice'], [/croissant|burekas/i, 'croissant'], [/doughnut/i, 'doughnut'], [/loaf|challah/i, 'loaf'], [/hummus|msabbaha|pasta/i, 'bowl'], [/sandwich|toastie|pastrami/i, 'sandwich'], [/breakfast|shakshuka|schnitzel|biscuit|cheesecake/i, 'plate']];
export const drawing = q => WHICH.find(w => w[0].test(q.en))?.[1] || null;
/** the drawing `what` around x, y, k = half its size, in the plane z */
export function food(g, what, x, y, z, k, b, st = S.on, e = .13) {
  if (what === 'meal') { food(g, 'fries', x-k*.62, y+k*.12, z, k*.62, b, st, e); food(g, 'cup', x+k*.68, y+k*.16, z+.0012, k*.64, b, st, e); food(g, 'burger', x, y-k*.34, z+.0024, k*.66, b, st, e); return; } let n = 0; const Z = () => z+(++n)*.00035;
  DRAW[what](((c, u, v, rx, ry, a0, a1, s) => { g.use(c, st, e); oval(g, x+u*k, y+v*k, rx*k, ry*k, Z(), a0, a1, s); }), (c, ...p) => { g.use(c, st, e); quad(g, ...p.map((q, i) => (i%2 ? y : x)+q*k), Z()); }, b);
}
/** what a chain is proud of: the things with a drawing, the filling ones first */
export const stars = b => (GOODS[b.id] || []).filter(q => q.nis && drawing(q)).sort((p, q) => (q.hp || 0)-(p.hp || 0));
const price = q => '₪'+(q.nis%1 ? q.nis.toFixed(2) : q.nis);
/** lit picture on the wall: one thing, its name, its price, the mark; i = which thing. false = this brand has nothing to show */
export function promo(m, i, x = 0, y = 1.68, k = 1) {
  const b = m.br, L = stars(b); if (!L.length) return false; const q = L[i%L.length], c = i%2 ? strong(b) : lum(strong(b)) > .45 ? '#1c1c1e' : '#f6f1e6', t = over(c), g = m.g, w = .60*k, h = .86*k; g.use('#1c1d1f', S.satin).box(x-w/2-.018, y-h/2-.018, 0, x+w/2+.018, y+h/2+.018, .03, 'z'); g.use(c, S.on, .10).sheet(x-w/2, y-h/2, x+w/2, y+h/2, .031); food(g, drawing(q), x, y+h*.10, .032, w*.36, strong(b)); m.text(q.he, x, y-h*.27, .038, .058*k, { col:t, font:'rubik', max:w*.88 }); m.text(price(q), x, y-h*.42, .038, .080*k, { col:c === strong(b) && lum(c) > .3 ? t : lum(b.in.accent) > .28 && lum(c) < .5 ? b.in.accent : t, font:'rubik', max:w*.6 }); if (b.logo) mark(m, x, y+h*.37, w*.7, .085*k, { z:.031, bare:true, k:1, col:t }); g.use('#ffffff', S.satin, 0); return true;
}
/** row of screens over a counter: lists of the card and pictures in turn */
export function screens(m, x, y, w, h, L) {
  const b = m.br, g = m.g, n = Math.max(1, Math.round(w/(h*1.30))), W = w/n, P = stars(b), c = strong(b), per = n < 3 ? 4 : 3, acc = lum(b.in.accent) > .28 ? b.in.accent : '#ffffff'; let k = 0, p = 0;
  for (let i = 0; i < n; i++) { const X = x+w/2-(i+.5)*W, a = X-W/2+.012, e = X+W/2-.012, pic = P.length && (n > 1 ? i%2 === 1 : false) || k >= L.length; g.use('#0f1012', S.satin).box(a, y-h/2, .02, e, y+h/2, .055, 'z'); g.use(pic ? c : '#17181b', S.on, pic ? .10 : .05).sheet(a+.012, y-h/2+.012, e-.012, y+h/2-.012, .0555);
    if (pic && P.length) { const q = P[p++%P.length], t = over(c); food(g, drawing(q), X+W*.20, y+h*.04, .0565, h*.30, lum(c) > .45 ? '#c8202a' : '#ffc72c'); m.text(q.he, X-W*.20, y+h*.10, .0605, .058, { col:t, font:'rubik', max:W*.50 }); m.text(price(q), X-W*.20, y-h*.16, .0605, .095, { col:t, font:'rubik', max:W*.4 }); }
    else { mark(m, X, y+h/2-.115, W*.8, .085, { z:.0555, bare:true, k:1, col:b.mono || lum(b.board) > .8 ? '#ffffff' : undefined }); for (let j = 0; j < per && k < L.length; j++, k++) { const q = L[k], Y = y+h/2-.20-j*(h-.24)/per; m.text(q.he, X+W*.09, Y, .0605, .044, { col:'#f6f4ee', font:'heebo', max:W*.62 }); m.text(String(q.nis), X-W*.37, Y, .0605, .046, { col:acc, font:'heebo', max:W*.17 }); } } }
  g.use('#ffffff', S.satin, 0); m.lamp(x, y-.1, .5, .35, 0);
}
/** column with a screen to order at; the number is called at the counter (act.js) */
export function kiosk(m, x, z, yaw = 0) {
  const g = m.g, b = m.br, c = strong(b), P = stars(b); m.at(x, 0, z, yaw); g.use('#2a2c2f', S.satin).box(-.24, 0, -.16, .24, .03, .16, 'yY').box(-.21, .03, -.06, .21, 1.92, .04, 'Y'); g.use('#e9ebec', S.satin).box(-.235, .92, -.075, .235, 1.86, .055, 'Y'); g.use('#0f1012', S.gloss).sheet(-.215, 1.02, .215, 1.84, .0555); g.use('#f7f6f2', S.on, .085).sheet(-.205, 1.03, .205, 1.83, .056); g.use(c, S.on, .09).sheet(-.205, 1.70, .205, 1.83, .0564);
  mark(m, 0, 1.715, .36, .10, { z:.0564, bare:true, k:1, col:over(c) }); P.slice(0, 6).forEach((q, i) => { const X = .102*(i%2 ? -1 : 1), Y = 1.60-(i/2|0)*.185; g.use(i%3 === 1 ? '#ffffff' : '#efece4', S.on, .10).sheet(X-.092, Y-.082, X+.092, Y+.082, .0564); food(g, drawing(q), X, Y+.016, .0568, .055, c, S.on, .12); m.text(price(q), X, Y-.072, .0625, .026, { col:'#1c1c1e', font:'heebo', max:.12 }); }); g.use('#2f9a4a', S.on, .09).sheet(-.19, 1.045, .19, 1.10, .0566); m.text('להזמין כאן', 0, 1.055, .0625, .034, { col:'#ffffff', font:'rubik', max:.3 });
  g.use('#1b1c1e', S.satin).soft(-.05, .94, .05, .05, 1.0, .105, .008); g.use('#7fd0a0', S.on, .08).sheet(-.034, .965, .034, .99, .1055); g.use('#ffffff', S.satin, 0); m.hit(-.24, 0, -.16, .24, 1.9, .12, 'metal'); m.browse.push(m.spot('kiosk', 0, .62, PI, { of:b.id, r:.9, folk:true, clips:['use','phone_text','think'] })); m.lamp(0, 1.5, .35, .10, 0); m.up();
}
/** chains where one orders at a column */
export const COLUMN = /^(mcdonalds|burgerking|kfc|burgerranch|aroma|dominos|japanika)$/;
