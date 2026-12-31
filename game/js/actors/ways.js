// Who walks how: everybody on the street gets a way of being (game/data/gaits.js, WAYS) by age, body, clothes, hour, weather and character, and small differences of his own on top, so that no two walk alike.
import { WAYS, MOODS, FIGURES } from '../../data/gaits.js';
import { BRANDS } from '../../data/brands.js';
import { B } from './anim.js';
import { hash } from '../core/util.js';
const words = s => (s || '').split(' ').filter(Boolean), W = {}; for (const k in WAYS) { const o = WAYS[k]; W[k] = { ...o, walk:words(o.walk), idle:words(o.idle), run:words(o.run), sit:words(o.sit), has:words(o.has).map(s => s.split(':')), x:o.x || {} }; }
const NAMES = Object.keys(W), TINT = [[.16,.42,.45],[.55,.12,.14],[.10,.12,.18],[.62,.56,.46],[.20,.30,.20],[.72,.70,.66],[.35,.22,.42],[.80,.52,.14]], COLOURED = /tote|suitcase|market_trolley|umbrella|backpack|sling_bag/;
/** which shop a paper bag comes from: cells 201-211 of the label sheet, 0 = Zara (tools/things/labels.py BAGS) */
export const bagOf = v => BRANDS.real === false ? 200 : v < .1 ? 0 : 201+Math.floor((v-.1)/.9001*11);
/** what is true of a person now */
export const facts = (g, p) => { const F = new Set(p.av.tags), h = g.sky.hours, a = p.old ?? (F.has('older') ? 1 : 0), L = p.k.look; F.add('age'+a); F.add(p.sex); if (FIGURES.heels.includes(p.av.id)) F.add('heels'); if (L && (Math.floor(L[1]/16)%16 > 7)) F.add('belly'); if (h > 5 && h < 10) F.add('early'); if (h > 7 && h < 9.5 || h > 16 && h < 19) F.add('rush'); if (h > 18.5 && h < 23) F.add('eve'); if (h >= 22 || h < 5) F.add('night'); if (g.sky.rain > .25) F.add('rain'); const warm = g.rally?.year === 2023; if (!warm && (h < 8 || h > 18.5)) F.add('cold'); if (h > 11 && h < 17 && warm) F.add('hot'); if (p.temper > .85) F.add('wild'); else if (p.temper < .25) F.add('calm'); if (p.courage < .16) F.add('timid'); if (p.v0 > 2.2) F.add('running'); if (p.kind) F.add(p.kind); if (p.wear.some(w => /headphones/.test(w[0]))) F.add('music'); return F; };
/** name of a way of being for this person; r = random numbers */
export function pickWay(g, p, r = Math.random) {
  const F = facts(g, p), w = []; let sum = 0; for (const k of NAMES) { const o = W[k]; let v = o.if && !F.has(o.if) ? 0 : o.w; if (o.plus) for (const f in o.plus) if (F.has(f)) v += o.plus[f]; if (v) for (const f in o.x) if (F.has(f)) v *= o.x[f]; if (v && (o.has.length && p.wear.some(q => o.has.some(h => h[1] === q[1])) || o.push && (p.inco || p.co || p.wear.some(q => /^(hand|belly|chest)/.test(q[1]))))) v = 0; w.push(v); sum += v; }
  let t = r()*sum; for (let i = 0; i < w.length; i++) if ((t -= w[i]) <= 0 && w[i]) return NAMES[i]; return 'plain';
}
/** p walks, stands, runs and sits in this way from now on: a name of WAYS or a mood of MOODS; things of the way before go, new ones come if the place is free (o.bare = without things) */
export function setWay(g, p, name, o = {}) {
  const k = W[name] ? name : MOODS[name], w = W[k], lib = g.people.lib; if (!w || !lib) return false; const r = o.r || Math.random, one = (L, was) => { const n = L[Math.floor(r()*L.length)]; return lib.get(n, p.sex) || was; };
  p.gait = k; p.cart = o.bare || o.seat ? null : w.push || null; p.walk = one(w.walk, p.walk); p.idle = one(w.idle, p.idle); p.run = one(w.run, p.run); p.sits = w.sit; p.v0 = (p.walk.speed || 1.2)*(.92+r()*.16)*p.s*(w.v || 1); for (let i = p.wear.length-1; i >= 0; i--) if (p.wear[i].way) p.wear.splice(i, 1);
  if (!o.bare && !(o.seat && /suitcase|market|shopping|tote|umbrella/.test(w.has[0]?.[0]))) for (const [n, at] of w.has) if (!p.wear.some(q => q[1] === at)) { const e = [n, at, null, COLOURED.test(n) ? TINT[Math.floor(r()*TINT.length)] : null]; e.way = 1; if (n === 'shopping_bag') e[4] = bagOf(r()); p.wear.push(e); }
  const a = p.an; if (a) { a.base = { walk:p.walk.name, idle:p.idle.name, run:p.run?.name }; if (!a.legs) { a.cut(.35); a.setLoco(a.base); } } return true;
}
/** lets go of what belongs to the way (a trolley, an open umbrella): it falls if the fight has the means for it */
export const freeHands = (g, p) => { if (!p.wear.some(q => q.way && q[1] !== 'back')) return; if (g.combat?.arms) g.combat.arms.empty(p); for (let i = p.wear.length-1; i >= 0; i--) if (p.wear[i].way && p.wear[i][1] !== 'back') p.wear.splice(i, 1); };
/** a new passer-by; g.way(p, name) changes it later */
export const ways = g => (p, name, o) => { if (name) return setWay(g, p, name, o); if (p.state === 'crowd' || p.gait || !g.people.lib) return false; const r = g.people.r; return setWay(g, p, pickWay(g, p, r), { r, ...o }); };
/** the small differences: [bone, turn] pairs in the frame of the parent, and how far each arm swings (share of the clip) */
export function manner(sk, id, old = 0) {
  const u = (k, s) => (hash(id, k)-.5)*2*s, I = sk.bind, L = [], add = (b, x, y, z) => { const D = Math.PI/360, q = [x*D, y*D, z*D, 1], l = 1/Math.hypot(...q), o = sk.par[b]*7, [px,py,pz,pw] = [I[o], I[o+1], I[o+2], I[o+3]], m = (a, c) => [a[3]*c[0]+a[0]*c[3]+a[1]*c[2]-a[2]*c[1], a[3]*c[1]-a[0]*c[2]+a[1]*c[3]+a[2]*c[0], a[3]*c[2]+a[0]*c[1]-a[1]*c[0]+a[2]*c[3], a[3]*c[3]-a[0]*c[0]-a[1]*c[1]-a[2]*c[2]]; L.push([b, m(m([-px,-py,-pz,pw], q.map(v => v*l)), [px,py,pz,pw])]); };
  const lean = u(1, 3.2)+old*1.5, side = u(2, 1.6), sh = u(3, 4.5), ab = u(4, 4)+1, el = 3+u(5, 6), hd = u(6, 5); add(B.spine1, lean, 0, side); add(B.neck, -lean*.5+hd*.5, u(7, 3), -side*.6+u(8, 2)); add(B.head, -lean*.3+hd*.5, 0, u(9, 2.5)); add(B.clavL, 0, 0, sh+u(10, 1.6)); add(B.clavR, 0, 0, -sh+u(11, 1.6)); add(B.armL, u(12, 3), 0, ab); add(B.armR, u(13, 3), 0, -ab); add(B.foreL, -el, 0, 0); add(B.foreR, -el+u(14, 3), 0, 0);
  const k = .72+hash(id, 15)*.6; L.arm = [k*(.9+hash(id, 16)*.2), k*(.9+hash(id, 17)*.2)]; return L;
}
