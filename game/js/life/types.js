// The types of Tel Aviv among the people in the streets (data/types.js): the snob with the iced coffee, the kids of the Center, the courier who cannot find the entrance. No second crowd: TypeTown is js/town/town.js, only that some of its companies are types; they walk, stand, sit and turn into whole persons like everybody else.
// Types (g.types): who is one (by place, hour, day, weather; what one has just seen comes seldom), look, things in the hand, places of those who stand, silent habits, and what they do when the player goes by. Words stay rare (audio/talk.js), it all has to work with the sound off.
import { Town } from '../town/town.js';
import { MV } from '../crowd/moves.js';
import { AREAS, PLAIN } from '../../data/rhythm.js';
import { TIES } from '../../data/company.js';
import { ROLES, TYPES, TOPS, PART, SPOTS, LAY, MANNER, LITTER } from '../../data/types.js';
import { dressAs, Faces, HAIR, BEARD, PATTERN } from '../actors/looks.js';
import { gear } from './gear.js';
import { LIST, KINDS as INST } from '../../data/institutions.js';
import { THREE } from '../render/shared.js';
const YQ = new THREE.Quaternion(), R = Math.random, PI = Math.PI, words = s => s ? s.split(' ').filter(Boolean) : [], one = L => L[Math.floor(R()*L.length)], pick = L => { let s = 0; for (const q of L) s += q[1]; s *= R(); for (const q of L) if ((s -= q[1]) <= 0) return q[0]; return L[0]?.[0]; };
const list = s => words(s).map(q => { const [a, b] = q.split(':'); return [a, b === undefined ? 1 : +b]; }), FIG = { f:'female_adult_', m:'male_adult_', bf:'business_female_', bm:'business_male_', sp:'sports_male_', dl:'delivery_male_', cw:'construction_male_' };
/** the tables in a form that is quick to use */
export const ROLE = Object.fromEntries(Object.entries(ROLES).map(([k, r]) => [k, { ...r, k, id:k === 'driver' ? 'neutral' : 'ty_'+k.replace(/_[fmg]$/, ''), who:words(r.who).map(s => s.replace(/^([a-z]+)(\d+)$/, (_, a, n) => FIG[a]+n)), hair:words(r.hair), top:words(r.top), pants:words(r.pants), look:r.look || {}, way:list(r.way), wear:words(r.wear).map(s => s.split(':')), pose:words(r.pose), cycle:words(r.cycle), sit:words(r.sit), pass:list(r.pass), K:{ id:'ty_'+k, age:[1,0,0], dye:0, pants:r.pants, legs:r.legs, shoes:r.shoes, cut:r.cut, vest:r.vest, print:r.print, pat:r.pat && words(r.pat[1]).every(p => p in PATTERN) ? r.pat : null, ink:r.ink, tank:r.tank, card:r.card, wig:r.wig, beard:r.look?.beard ? Array.from({ length:7 }, (_, i) => i === BEARD[r.look.beard] ? 1 : 0) : r.age === 0 ? [.5,.3,0,.02,.14,.04,0] : null }, does:words(r.does).map(s => { const [a, w] = s.split(':'), m = a.match(/^(\w+)\*(\d+)-(\d+)$/); return [m ? [m[1], +m[2], +m[3]] : [a], +w || 1]; }) }]));
export const TYPE = Object.fromEntries(Object.entries(TYPES).map(([k, y]) => [k, { ...y, k, is:new Map(list(y.is)), at:new Map(list(y.at)), h:words(y.h).map(s => { const [a, w] = s.split(':'), [x, z] = a.split('-').map(Number); return [x, z, +w || 1]; }), d:y.d ? words(y.d).map(Number) : null, co:y.co.map(c => [c.slice(1), c[0]]) }]));
/** the fixed places (three.js axes), ready for use */
const DAYS = [1,1,1,1,1,1,1], GATE = q => { const k = INST[q.k], l = Math.hypot(q.g[2], q.g[3]) || 1, on = (i, h) => k.who[i]?.includes('guard') ? h && h.length ? [[h[0]-.3, h[1]+.3, .9]] : i ? [[8, 20, .5]] : [] : []; return { id:'gate_'+q.k, type:'guard', x:q.g[0], z:-q.g[1], nx:q.g[2]/l, nz:-q.g[3]/l, u0:1.5, u:[1.5,2.1,2.8], n:[1,1], days:[on(0, k.d), on(1, k.f), on(2, k.s)], ds:DAYS, who:['guard','guard','guard_o'], c:null, t:0 }; };
/** fixed places: the groups at the Center, a guard at each of its gates, and one at every institution that has a guard, while it is open */
const SPOT = [...SPOTS.map(S => ({ ...S, x:S.at[0], z:-S.at[1], nx:S.out[0], nz:-S.out[1], hs:words(S.h).map(q => { const [a, w] = q.split(':'), [x, z] = a.split('-').map(Number); return [x, z, +w || 1]; }), ds:words(S.d).map(Number), c:null, t:0 })), ...SPOTS.map(S => ({ id:S.id+'_guard', type:'guard', x:S.at[0], z:-S.at[1], nx:S.out[0], nz:-S.out[1], u0:1.5, u:[1.5,2.1,2.8], n:[1,1], days:[[[7.5,23.5,.95]], [[7.5,16.5,.95]], [[19,24,.9]]], ds:DAYS, who:['guard','guard','guard_o'], c:null, t:0 })), ...LIST.filter(q => q.g && (q.g[2] || q.g[3]) && INST[q.k]?.who?.some(w => w.includes('guard'))).map(GATE)], MAN = Object.fromEntries(Object.entries(MANNER).map(([k, m]) => [k, { ...m, pose:words(m.pose), arms:list(m.arms || '') }])), ROAD = new Set([0,1,32]);
/** what is in the right hand in these motions; a cup only shows when the arm holds it, everything else stays in the hand */
const PHONE = /^(phone_text|phone_talk|phone_listen|walk_texting|walk_call|sit_phone)$/, SIP = /^(drink|drink_idle|walk_coffee|sit_coffee)$/, CUP = /^(iced_coffee|coffee_cup|mug)$/, FARPOSE = { phone_text:'text', phone_talk:'text', film:'text', smoke:'smoke', talk_neutral_1:'talk', listen:'arms', arms_crossed:'arms' };
/** things nobody has made yet; space of js/life/gear.js: grip of the right hand, +Y thumb, +Z fingers; worn at the hip: x to the left, y up, z ahead */
const OWN = {
  surfboard(p) { const W = [.95,.94,.90], B = [.16,.46,.62]; p.dome(0, 0, 0, .034, .245, .98, 0, 3.14, W, 0, 22, 9); p.dome(0, .0, 0, .0355, .035, .95, 0, 3.14, B, 0, 18, 5); p.dome(0, .15, .1, .0345, .05, .55, 0, 3.14, [.93,.62,.20], 0, 14, 5); for (const y of [-.09, 0, .09]) p.box(-.075, y, -.74, .10, .006, .09, [.12,.13,.15]); },
  leaf_blower(p) { const O = [.90,.42,.10], K = [.12,.12,.13]; p.box(.0, -.10, -.02, .17, .24, .20, O); p.box(.0, .03, -.02, .19, .03, .22, K); p.tube([0,0,-.05], [0,0,.09], .018, .018, K, 0, 8); p.tube([0,-.06,.06], [.0,.26,.52], .040, .036, K, 0, 10); p.tube([.0,.26,.52], [.0,.40,.72], .036, .050, [.20,.20,.22], 0, 10); },
};
/** on wheels: they stand on the ground, +Z is ahead */
const ring = (p, x, y, z, r, w, c, n = 16) => { for (let i = 0; i < n; i++) { const a = i/n*6.283, b = (i+1)/n*6.283; p.tube([x,y+Math.sin(a)*r,z+Math.cos(a)*r], [x,y+Math.sin(b)*r,z+Math.cos(b)*r], w, w, c, 0, 6, false); } };
Object.assign(OWN, {
  pram(p) {
    const K = [.13,.14,.16], F = [.62,.63,.65], C = [.30,.36,.40], D = [.70,.46,.24], E = [.40,.24,.13]; for (const x of [-.25,.25]) { for (const [z, r] of [[-.28,.13],[.30,.10]]) { ring(p, x, r+.02, z, r, .019, K); p.tube([x-.012,r+.02,z], [x+.012,r+.02,z], r*.55, r*.55, F, 0, 10); } p.tube([x,.14,-.28], [x*.92,.60,.08], .012, .012, F, 0, 7); p.tube([x,.12,.30], [x*.92,.62,-.06], .012, .012, F, 0, 7); p.tube([x*.92,.60,.08], [x*.92,1.02,-.52], .012, .012, F, 0, 7); } p.tube([-.24,1.03,-.53], [.24,1.03,-.53], .017, .017, K, 0, 8);
    p.box(0, .54, .05, .42, .05, .62, C); p.box(0, .66, -.22, .42, .26, .05, C); p.box(0, .64, .34, .42, .20, .05, C); for (const x of [-.20,.20]) p.box(x, .64, .05, .04, .20, .60, C); p.dome(0, .74, -.18, .235, .30, .26, 0, 1.57, [.22,.27,.31], 0, 16, 6); p.box(0, .24, .02, .36, .03, .44, K); p.box(.02, .30, .0, .26, .10, .30, [.86,.82,.72]);
    p.dome(0, .66, .16, .13, .16, .20, 0, 3.14, D, 0, 12, 7); p.dome(0, .90, .22, .092, .088, .095, 0, 3.14, D, 0, 14, 8); p.dome(0, .872, .315, .045, .038, .055, 0, 3.14, [.93,.84,.70], 0, 10, 6); p.dome(0, .886, .366, .017, .013, .012, 0, 3.14, [.08,.07,.07], 0, 8, 5); for (const x of [-1,1]) { p.dome(x*.088, .895, .20, .024, .072, .040, 0, 3.14, E, 0, 8, 6); p.dome(x*.036, .918, .300, .011, .012, .010, 0, 3.14, [.06,.05,.05], 0, 7, 5); } p.box(0, .80, .215, .15, .025, .17, [.80,.16,.18]);
  },
  cart(p) {
    const W = [.60,.44,.28], K = [.14,.14,.15], G = [.50,.52,.54]; p.box(0, .36, 0, .84, .04, 1.34, W); for (const x of [-.42,.42]) { p.box(x, .42, 0, .03, .10, 1.34, W); for (const z of [-.46,.46]) { ring(p, x*1.07, .17, z, .15, .026, K); p.tube([x*1.02,.17,z], [x*1.10,.17,z], .05, .05, G, 0, 8); } p.tube([x*.92,.38,-.66], [x*.92,1.02,-.94], .017, .017, G, 0, 7); } p.tube([-.40,1.02,-.94], [.40,1.02,-.94], .019, .019, G, 0, 8);
    p.box(-.16, .63, .30, .44, .50, .44, [.52,.34,.20]); for (const y of [.50,.66,.80]) p.box(-.16, y, .525, .38, .13, .015, [.60,.41,.25]); p.box(.22, .52, .36, .28, .28, .34, [.76,.60,.42]); p.box(.20, .72, .34, .30, .12, .26, [.30,.32,.35]); p.tube([-.34,.44,-.28], [.36,.44,-.32], .09, .09, [.55,.18,.16], 0, 12); p.tube([-.32,.60,-.24], [.34,.60,-.30], .075, .075, [.24,.30,.42], 0, 12); p.tube([.10,.40,-.50], [.16,1.30,-.36], .014, .012, [.70,.62,.36], 0, 7); p.tube([.155,1.22,-.375], [.17,1.42,-.345], .17, .09, [.90,.84,.68], 0, 14, false);
    p.tube([-.20,.92,.30], [-.20,.98,.30], .15, .15, G, 0, 12); ring(p, -.20, 1.12, .30, .15, .010, G); p.tube([-.215,1.12,.30], [-.185,1.12,.30], .035, .035, K, 0, 8); for (let i = 0; i < 4; i++) { const a = i*1.571; p.box(-.20, 1.12+Math.sin(a)*.075, .30+Math.cos(a)*.075, .01, .09, .09, [.35,.55,.62]); } p.box(.30, .50, -.05, .22, .20, .28, [.88,.86,.80]);
  },
  wheelchair(p) {
    const K = [.12,.12,.14], F = [.66,.67,.70], C = [.16,.20,.28]; for (const x of [-.29,.29]) { ring(p, x, .305, -.10, .285, .019, K, 22); ring(p, x*1.09, .305, -.10, .245, .008, F, 18); p.tube([x-.02,.305,-.10], [x+.02,.305,-.10], .035, .035, F, 0, 8); for (let i = 0; i < 6; i++) { const a = i*1.047; p.tube([x,.305,-.10], [x,.305+Math.sin(a)*.27,-.10+Math.cos(a)*.27], .0035, .0035, F, 0, 4, false); } ring(p, x*.86, .09, .34, .075, .015, K, 10); p.tube([x*.86,.09,.34], [x*.86,.30,.31], .012, .012, F, 0, 6); p.tube([x*.82,.12,-.24], [x*.82,.95,-.30], .012, .012, F, 0, 7); p.tube([x*.82,.95,-.30], [x*.82,.97,-.42], .016, .016, K, 0, 7); p.tube([x*.82,.30,-.24], [x*.82,.30,.33], .012, .012, F, 0, 6); p.tube([x*.82,.72,-.26], [x*.82,.72,.16], .014, .014, F, 0, 6); p.box(x*.82, .735, -.04, .05, .03, .30, K); p.tube([x*.82,.72,.16], [x*.82,.48,.20], .011, .011, F, 0, 6); p.tube([x*.70,.46,.22], [x*.62,.12,.48], .011, .011, F, 0, 6); p.box(x*.48, .11, .52, .16, .02, .13, K); }
    p.box(0, .47, .0, .46, .05, .44, C); p.box(0, .72, -.265, .46, .46, .03, C); p.box(0, .52, -.33, .34, .26, .10, [.42,.30,.22]);
  },
});
// ------------------------------------------------------------------ the city
export class TypeTown extends Town {
  begin() { if (!super.begin()) return false; const ry = this.rhythm, pick = ry.pick; ry.pick = (i, r) => { this.ar = i; return pick.call(ry, i, r); }; return true; }
  come(cell, s, P) { this.mode = s ? 1 : 0; return super.come(cell, s, P); }
  sitDown(s) { this.mode = 2; this.ar = s.a; return super.sitDown(s); }
  company(kind, max = 9) { const Y = this.g.types, y = Y?.draw(this, this.ar ?? 0, this.mode || 0, max), c = super.company(y ? y.T.like : kind, y ? 1 : max); return c && y ? Y.dress(this, c, y) : c; }
  stand(c, t, s) { super.stand(c, t, s); if (c.ty) this.g.types.stand(this, c); }
  /** those with a fixed place are not sent away because the street is full, and are new when everybody is new */
  census(P) { this.cs = true; super.census(P); this.cs = false; }
  drop(c) { if (this.cs && c.fix && c.d2 < 240*240) return; super.drop(c); }
  fresh() { super.fresh(); this.g.types.anew = 5; }
  back(c, force) { if (!(c.fix && c.scene && this.g.types.fold(this, c))) super.back(c, force); }
  up(c, t) { if (c.fix) this.g.types.leave(this, c); c.scene = false; super.up(c, t); if (c.ty && !c.off) for (const q of c.m) this.g.types.hands(q.p, q.p.walk?.name); }
  /** a scene of types keeps its places when it becomes whole: no talking circle */
  wake(c) { const Y = c.ty && this.g.types, sc = Y && c.st === 'stand' && c.scene, st = c.st, n = c.n; if (sc) c.n = 1; super.wake(c); c.n = n; if (Y) Y.whole(this, c, st, sc); }
}
// ------------------------------------------------------------------ who is one, and what one does
export class Types {
  constructor(g) { this.g = g; this.on = true; this.t = 0; this.n = 0; this.k = 1; this.ms = 0; }
  /** weight of a type at a place; mode 0 on the way, 1 standing, 2 sitting */
  w(y, i, mode, h, d, wet) {
    const a = AREAS[i], k = a ? a.is : PLAIN[i-AREAS.length]?.[0]; let w = (y.is.get(k) || 0)*(a && y.at.get(a.id) || 1); if (!w && a) w = (y.at.get(a.id) || 0)*.6; w *= y.w*(y.go[mode] || 0); if (!w) return 0; if (y.d) w *= y.d[h < 4 ? (d+6)%7 : d] ?? 1; let u = 0; for (const [x, z, q] of y.h) if (h >= x && h < z || h+24 >= x && h+24 < z) u = Math.max(u, q); w *= u; if (wet) w *= y.rain ?? .6; return w;
  }
  /** a type that belongs here and now, with those who come along; null = ordinary people. How many there are of each kind already decides which one is next */
  draw(T, i, mode, max) {
    if (this.want) return this.want; if (!this.on || !T.rhythm) return null; const a = AREAS[i], k = a ? a.is : PLAIN[i-AREAS.length]?.[0], part = (PART[k] || PART.home)[mode]*this.k; if (R() > part) return null; const g = this.g, h = g.sky.hours, d = T.rhythm.day, wet = g.sky.rain > .3, W = this.W ||= [], C = this.C ||= {}; if (this.ct !== T.t || T.first) { this.ct = T.t; for (const id in TYPE) C[id] = 0; for (const c of T.list) if (c.ty && c.d2 < 9e9) C[c.ty]++; }
    let s = 0, n = 0; for (const id in TYPE) { const y = TYPE[id], w = this.w(y, i, mode, h, d, wet)/(1+2.2*C[id])**1.4; W[n++] = w; s += w; } if (s < .05) return null; let r = R()*s; n = 0; for (const id in TYPE) if ((r -= W[n++]) <= 0) { const y = TYPE[id]; let L = y.co.filter(c => c[0].length <= Math.max(1, max)); if (mode === 2 && L.some(c => c[0].length === max)) L = L.filter(c => c[0].length === max); if (!L.length) return null; C[id]++; return { T:y, who:pick(L) }; } return null;
  }
  /** the company c of one becomes the type: persons, looks, things */
  dress(T, c, { T:y, who }) {
    const B = this.g.bodies, m = []; if (T.free.length < who.length) return c; for (const k of who) { const r = ROLE[k], A = r.who.filter(id => T.can.has(id) && B.av[id]?.slots), F = A.filter(id => !m.some(p => p.av.id === id)), L = F.length || !this.want ? F : A; if (!L.length) return c; m.push(this.person(T, y, r, B.av[one(L)])); }
    const q0 = c.m[0]; q0.p.tw = null; c.m = m.map((p, i) => ({ ...q0, p, row:i ? T.free.pop() : q0.row, bag:p.wear.some(w => /shopping|tote|suitcase|yoga_mat/.test(w[0]) && w[1] !== 'back') })); c.n = m.length; c.ty = y.k; c.y = y; c.type = y.like; c.run = false; c.tie = c.n > 1 ? TIES[y.tie] ? y.tie : 'friends' : null; let v = 9; for (const p of m) v = Math.min(v, p.v0); c.v = v*(c.tie ? TIES[c.tie].v : 1); const d = c.tie && /couple|date/.test(c.tie) ? .56 : .74;
    c.m.forEach((q, i) => { q.p.tw = c; q.lat = c.n > 3 ? ((i%2)-.5)*d : (i-(c.n-1)/2)*d; q.lon = c.n > 3 ? -Math.floor(i/2)*.95 : 0; T.row(q); }); this.n++; return c;
  }
  person(T, y, r, av) {
    const g = this.g, D = g.dress; g.dress = p => { p.age = r.age === 1 && R() < .12 ? 2 : r.age; this.clothes(p, r); }; let p; try { p = T.person({ k:'ty', way:r.way, v:1, run:0 }, av); } finally { g.dress = D; } p.life = null; p.ty = y.k; p.role = r.id; p.tr = r;
    p.cart = null; if (r.bare) p.wear = p.wear.filter(w => !w.way); for (const [ns, at, col] of r.wear) { const n = one(ns.split('/')); if (n === '-') continue; p.wear = p.wear.filter(w => w[1] !== at); const e = [n === 'sunglasses_up' ? 'sunglasses' : n, at, OFF[n] || null, col ? TOPS[col] : null]; e.ty = 1; p.wear.push(e); } this.hands(p, p.walk?.name); return p;
  }
  /** clothes, hair and body with the wardrobe of the street (js/actors/looks.js); the colours are those of the type */
  clothes(p, r) {
    const g = this.g, av = p.av, k = p.k, c = TOPS[one(r.top)] || TOPS.grey, q = .9+R()*.16; if (av.tintable) k.tint = [c[0]*q, c[1]*q, c[2]*q, 1]; dressAs(g, p, r.K, this.F ||= new Faces()); p.wear.length = 0; if (!k.look) return; if (av.hair && r.hair.length && !(p.old === 2 && r.age < 2)) k.hair = HAIR[one(r.hair)] ?? k.hair;
    const L = k.look, o = r.look, set = (at, v) => { L[1] = L[1]-(Math.floor(L[1]/at)%16)*at+Math.round(Math.min(1, v)*15)*at; }; if (o.belly !== undefined) set(16, o.belly); if (o.muscle !== undefined) set(256, o.muscle); if (o.stoop !== undefined) set(4096, o.stoop);
  }
  /** what is in the hands while this motion plays */
  hands(p, clip) {
    const r = p.tr, W = p.wear; if (!r) return; for (let i = W.length-1; i >= 0; i--) if (W[i].hand || W[i].way && W[i][1] === 'handR' && CUP.test(W[i][0]) && r.hand) W.splice(i, 1); const put = (n, at) => { if (W.some(w => w[1] === at)) return; const e = [n, at, null, null]; e.hand = 1; W.push(e); };
    if (PHONE.test(clip)) put('phone', 'handR'); else if (clip === 'film') put('phone_film', 'handR'); else if (clip === 'smoke') put('cigarette', 'handR'); else if (SIP.test(clip)) put(r.hand && /cup|coffee|mug|glass/.test(r.hand) ? r.hand : 'coffee_cup', 'handR'); else if (r.hand && !CUP.test(r.hand) && r.hand !== 'phone') put(r.hand, 'handR'); if (r.left && !p.down_) put(r.left, 'handL');
  }
  /** those who stand: a scene has its places along the pavement, others a circle; what they do is theirs */
  stand(T, c) {
    const S = c.y.set, set = S && c.n > 1 && c.n <= S.length ? S : null, lib = this.g.people.lib, n = c.n; c.scene = !!set || n === 1; if (set) { const f = c.face ?? c.m[0].yaw; let cx = 0, cz = 0; for (const q of c.m) { cx += q.x0/n; cz += q.z0/n; } const fx = Math.sin(f), fz = Math.cos(f); c.m.forEach((q, i) => { const [r, w, a] = set[i]; q.x0 = cx-fz*r+fx*w; q.z0 = cz+fx*r+fz*w; q.yaw = f-a*PI/180; if (q.p.tr?.low) q.y0 -= q.p.tr.low; }); }
    c.m.forEach(q => { const p = q.p, r = p.tr; if (!r) return; if (set || n === 1 || R() < .45) { const k = one(set && r.cycle.length ? r.cycle : r.pose); if (lib.get(k, p.sex)) p.pose = k; } this.hands(p, p.pose); q.role = (MV[FARPOSE[p.pose]] ?? MV.idle)+1; T.put(q); }); c.cyc = T.t+3+R()*4;
  }
  /** they are whole persons now */
  whole(T, c, st, sc) {
    const K = this.g.people; for (const q of c.m) { const p = q.p; p.hab = K.time+2+R()*8; if (p.tr?.arms && K.lib.get(p.tr.arms, p.sex)) { p.hold(p.tr.arms, 'arms'); p.armsEnd = 1e9; } if (sc && q.man) this.seat(q, c); if (st === 'sit' && p.tr?.sit.length) { p.pose = one(p.tr.sit); } } if (!sc) return; for (const q of c.m) { const p = q.p; p.state = q.man?.low ? 'sit' : 'stand'; p.leave = false; p.until = 0; p.edge = null; p.scn = c; } c.cyc = K.time+2+R()*4; c.end = K.time+Math.max(25, c.until-T.t);
  }
  // ------------------------------------------------------------------ frame
  update(dt) {
    const g = this.g, T = g.town; if (!T?.L || dt <= 0) return; if (!this.ready) { if (!g.things?.items) return; gear(g.things, OWN); this.ready = true; } const t0 = performance.now(); if ((this.tn = (this.tn || 0)-dt) <= 0) { this.tn = .2; this.slow(T, g.player.pos); } for (const c of this.dogs || []) this.lead(T, c); for (const c of this.wheels || []) this.roll(T, c); for (const S of SPOT) if (S.c?.litter && S.c.d2 < 75*75) for (const [n, x, y, z, q] of S.c.litter) g.things.put(n, x, y, z, q); this.ms = this.ms*.96+(performance.now()-t0)*.04;
  }
  /** five times a second: habits, scenes, those who pass the player */
  slow(T, P) {
    const g = this.g, K = g.people, now = K.time, D = this.dogs ||= []; const V = this.wheels ||= []; V.length = 0; this.settle(T, P); for (let i = D.length-1; i >= 0; i--) if (D[i].off || D[i].d2 > 60*60 || !D[i].m[0]?.p.pets) { this.drop(D[i]); D.splice(i, 1); }
    for (const c of T.list) {
      if (!c.ty) continue; if (c.d2 < 90*90) for (const q of c.m) if (q.p.tr?.roll) { V.push(c); break; } if (c.d2 > 62*62) continue; const sc = c.scene && c.n > 1; if (c.st !== 'whole') { if (c.st === 'stand' && sc && T.t > c.cyc) { c.cyc = T.t+3+R()*4; const q = one(c.m), r = q.p.tr; if (r?.cycle.length) { const k = one(r.cycle); if (K.lib.get(k, q.p.sex)) { q.p.pose = k; q.p.t = 0; this.hands(q.p, k); } } } }
      else { if (c.fix) this.camp(T, c, now); else if (sc && c.end && c.m[0].p.scn === c) this.play(T, c, now); for (const q of c.m) if (q.p.d2 < 34*34) this.live(q.p, c, now, P); } if (c.m[0]?.p.tr?.dogs && !D.includes(c) && c.st !== 'sit' && g.life?.pets?.up) { this.pets(T, c); D.push(c); }
    }
  }
  free(p, now) { return p.alive && !p.gone && !p.rag && !p.foe && !p.own && !p.brain && !p.keep && !p.inCar && !(p.busy > now) && /^(walk|stand|chat|sit)$/.test(p.state); }
  /** a scene plays in turns; when it is over, or when somebody is no longer free, all of them walk on together */
  play(T, c, now) {
    const K = this.g.people, ps = c.m.map(q => q.p); if (ps.some(p => p.state !== 'stand' || !this.free(p, now))) { for (const p of ps) { p.scn = null; if (p.state === 'stand') { p.leave = true; p.until = now+2; } } c.scene = false; return; }
    if (now > c.end) { c.scene = false; const x = ps.reduce((s, p) => s+p.x, 0)/ps.length, z = ps.reduce((s, p) => s+p.z, 0)/ps.length; for (const p of ps) { p.scn = null; p.pose = null; p.act(null); this.hands(p, p.walk?.name); } const C = c.C = this.g.companies.make(ps, c.tie || 'friends', { state:'stand', at:[x, z] }); C.go(true); C.walkOn(); return; }
    if (now > c.cyc) { c.cyc = now+2.6+R()*3.4; const p = one(ps), r = p.tr; if (r?.cycle.length) { const k = one(r.cycle); if (K.lib.get(k, p.sex)) { p.act(k, { fade:.45 }); this.hands(p, k); } } }
  }
  live(p, c, now, P) {
    const r = p.tr; if (!r || !this.free(p, now)) return; const dx = P.x-p.x, dz = P.z-p.z, d = dx*dx+dz*dz; if (d < 11 && !(p.pt > now) && (dx*Math.sin(p.yaw)+dz*Math.cos(p.yaw)) > .25*Math.sqrt(d) && r.pass.length) { p.pt = now+45; this.pass(p, pick(r.pass), P, dx, dz, Math.sqrt(d) || 1); return; } if (!(p.hab < now) || p.say > now || p.co?.conv?.on && p.state !== 'walk') return; p.hab = now+6+R()*8; if (p.scn) { if (c.fix && d < 80 && R() < .2) this.say(p, 'ty_own', one(c.m).p); return; } if (!r.does.length) return; const [k, a, b] = pick(r.does), lib = this.g.people.lib; if (!lib.get(k, p.sex)) return;
    if (a) { if (p.arms) return; p.hold(k, 'arms'); p.armsEnd = now+a+R()*(b-a); } else if (p.state !== 'sit') p.gesture(k, { w:.92, fade:.3 }); if (d < 100 && R() < .4) this.say(p, 'ty_own', c.n > 1 ? c.m.find(q => q.p !== p)?.p : undefined);
  }
  /** a line of his own, rarely: the whole street has one rest between two lines (audio/talk.js) */
  say(p, kind, to) { const K = this.g.scape?.talk; if (!K?.L || K.T < K.rest || p.say > this.g.people.time || !K.tells(p)) return; const l = K.L.pick([kind], p, K.ctx(p, to), K.V); if (!l) return; K.line(p, l, this.g.player.sex || 'm', to); K.calm(); }
  /** what somebody does when the player goes by: gesture first, no word needed */
  pass(p, how, P, dx, dz, d) {
    if (R() < .3) this.say(p, 'ty_you', 'player');
    const y = P.y+1.62, later = (s, f) => this.g.after?.(s, f); if (how === 'through') p.lookAt(P.x+dx/d*9, y+.25, P.z+dz/d*9, 2.2); else if (how === 'scan') { p.lookAt(P.x, P.y+.08, P.z, 1.5); p.scan = this.g.people.time+.85; later(.85, () => { if (!p.gone) p.lookAt(P.x, P.y+1.62, P.z, 1.6); }); } else if (how === 'finger') p.gesture('rega', { w:.95, fade:.2 }); else if (how === 'nod') { p.lookAt(P.x, y, P.z, 1.5); p.gesture('g_nod', { w:.9, fade:.2 }); } else if (how === 'smile') p.lookAt(P.x, y, P.z, 2.6); else if (how === 'turn') p.lookAt(P.x, y, P.z, 4.2);
  }
  /** the pram, the cart, the wheelchair: on the ground ahead of whoever they belong to, however far away he is */
  roll(T, c) { const g = this.g; for (const q of c.m) { const p = q.p, r = p.tr; if (!r?.roll || p.rag || p.gone && c.st === 'whole') continue; const w = c.st === 'whole', d = T.t-q.t0, a = w ? p.yaw : q.dyaw ?? q.yaw, x = w ? p.x : q.x0+q.vx*d, y = (w ? p.y : q.y0+q.vy*d)+(r.low || 0), z = w ? p.z : q.z0+q.vz*d; YQ.set(0, Math.sin(a/2), 0, Math.cos(a/2)); g.things.put(r.roll, x+Math.sin(a)*r.ahead, y, z+Math.cos(a)*r.ahead, YQ); } }
  // ------------------------------------------------------------------ fixed places
  /** whoever always sits there is there before the player comes round the corner; how many, who and how is drawn anew */
  settle(T, P) {
    const g = this.g, h = g.sky.hours, d = T.rhythm?.day ?? 4, now = T.t, fresh = this.anew > 0; if (fresh) this.anew--; if (!this.on || T.first) return;
    for (const S of SPOT) {
      if (S.c && (S.c.off || S.c.fix !== S)) { S.c = null; S.t = now+45+R()*90; } if (fresh && this.anew === 4) S.t = 0; if (S.c || S.t > now) continue; const D = Math.hypot(S.x-P.x, S.z-P.z); if (D > 230 || !fresh && D < 150 && T.seen(S.x, g.city.T(S.x, S.z), S.z, 6, 150)) continue;
      let u = 0; for (const [a, b, w] of S.days ? S.days[d === 5 ? 1 : d === 6 ? 2 : 0] : S.hs) if (h >= a && h < b || h+24 >= a && h+24 < b) u = Math.max(u, w); if (!u) continue; S.t = now+20+R()*20; if (R() > u*(S.ds[h < 4 ? (d+6)%7 : d] ?? 1)*(g.sky.rain > .3 ? .35 : 1)) { S.t = now+150+R()*150; continue; } this.camping(T, S);
    }
  }
  /** a group at its place: the wall is looked for, whatever house stands there; not in a door, not on a table, not on the road */
  camping(T, S) {
    const g = this.g, G = g.phys, y = TYPE[S.type], ux = S.nz, uz = -S.nx, near = []; for (const C of T.cells.values()) for (const d of C.doors) if ((d[0]-S.x)**2+(d[1]-S.z)**2 < 26*26) near.push(d);
    const at = (side, [a, w, turn, how], u0) => { const o = side*(u0+a), bx = S.x+ux*o, bz = S.z+uz*o, y0 = g.city.T(bx+S.nx*2, bz+S.nz*2), hit = G.cast(bx+S.nx*5, y0+1.3, bz+S.nz*5, -S.nx, 0, -S.nz, 9), k = (hit < 9 ? 5-hit : 0)+w, x = bx+S.nx*k, z = bz+S.nz*k; if (hit < 1.2 || ROAD.has(g.ground.surface(x, z)) || g.dining?.solid(x, z, .3) || near.some(d => (d[0]-x)**2+(d[1]-z)**2 < 1.25**2)) return null; return { x, z, y:g.city.T(x, z)+(g.props.level ? g.props.level(x, z) : .14), yaw:Math.atan2(S.nx, S.nz)+side*turn*PI/180, how:how === 'lean' && hit > 9 ? 'stand' : how, wall:hit < 9 ? 5-hit : null }; };
    let L = null, side = 1, u0 = S.u0, top = -1; for (const s of [1,-1]) for (const u of S.u || [2.6,3.6,4.8,6,7.5,9]) { const Q = LAY[S.type].map(q => at(s, q, u)).filter(Boolean), W = Q.filter(q => q.wall !== null).map(q => q.wall), m = W.length ? W.reduce((a, b) => a+b)/W.length : 0, k = Q.length+W.filter(w => Math.abs(w-m) < .3).length*1.2-Math.abs(u-S.u0)*.35+R(); if (Q.length > Math.min(2, LAY[S.type].length-1) && k > top) { top = k; L = Q; side = s; u0 = u; } } if (!L) return; const low = g.R.preset === 'low', n = Math.min(low ? 4 : 99, S.n[0]+Math.floor(R()*(S.n[1]-S.n[0]+1))); while (L.length > n) L.splice(2+Math.floor(R()*(L.length-2)), 1);
    let freak = 0; const deck = ['kid_f','kid_m','kid_f','kid_g'].sort(() => R()-.5), who = L.map((q, i) => { if (S.who) return one(S.who); if (q.how === 'tune') return 'kid_g'; if (!freak && i > 2 && R() < .10) { freak = 1; return 'exkid'; } return deck[i%4]; }); this.want = { T:y, who }; let c; try { c = T.company(y.like, 1); } finally { this.want = null; } if (!c) return; if (!c.ty || c.n !== L.length) { T.drop(c); return; }
    c.fix = S; S.c = c; c.scene = true; c.st = 'stand'; c.t1 = T.t+4; c.until = T.t+500+R()*900; c.d2 = (S.x-g.player.pos.x)**2+(S.z-g.player.pos.z)**2; c.m.forEach((q, i) => { const s = L[i], m = MAN[s.how], p = q.p; q.fx = s; q.man = m; for (const b of words(m.bring)) { const [a, w] = b.split(':'); p.wear = p.wear.filter(e => e[1] !== w && e[1] !== 'handL'); p.wear.push([a, w, null, null]); } if (m.low) { p.down_ = true; p.wear = p.wear.filter(e => e[1] !== 'back' && e[1] !== 'handL'); } this.there(T, q); });
    c.litter = (LITTER[S.type] || []).filter(() => R() < .7).map(([k, a, w, turn, h, flat]) => { const q = at(side, [a, w, 0, ''], u0); if (!q) return null; const f = q.yaw+turn*PI/180, X = new THREE.Vector3(0, flat || 1, 0), Y = new THREE.Vector3(Math.sin(f), 0, Math.cos(f)); return [k, q.x, q.y+h, q.z, flat ? new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, X.clone().cross(Y))) : new THREE.Quaternion(0, Math.sin(f/2), 0, Math.cos(f/2))]; }).filter(Boolean); this.camps = (this.camps || 0)+1;
  }
  /** back at one's place, as a light figure */
  there(T, q) { const s = q.fx, p = q.p, lib = this.g.people.lib, k = one(q.man.pose.filter(k => lib.get(k, p.sex))); q.x0 = s.x; q.z0 = s.z; q.y0 = s.y; q.yaw = q.dyaw = s.yaw; q.vx = q.vy = q.vz = 0; q.t0 = T.t; p.pose = k; p.t = R()*6; this.hands(p, k); q.role = (q.man.low ? MV.sit : MV[FARPOSE[k]] ?? MV.idle)+1; T.put(q); }
  /** a whole person sits on the ground now and stays there */
  seat(q, c) { const p = q.p, s = q.fx; p.x = s.x; p.z = s.z; p.y = p.yT = s.y; p.yaw = s.yaw; if (q.man.low) { p.spot = { occ:1 }; this.arms(q); } }
  arms(q) { const p = q.p, k = q.man.arms.length ? pick(q.man.arms) : '-'; if (k === '-' || !this.g.people.lib.get(k, p.sex)) { p.hold(null); p.arms = null; this.hands(p, p.pose); } else { p.hold(k, 'arms'); this.hands(p, k); } }
  camp(T, c, now) {
    const lost = q => { const p = q.p; return p.gone || p.scn !== c || !p.alive || p.rag || p.foe || !/^(sit|stand)$/.test(p.state) && !(p.busy > now); }; if (now > c.end || c.m.some(lost)) { this.leave(T, c); return; } if (now > c.cyc) { c.cyc = now+2+R()*3.5; const q = one(c.m); if (this.free(q.p, now) && q.man.arms.length) this.arms(q); }
  }
  /** they get up, all together, and walk on: it is late, or somebody did not leave them alone */
  leave(T, c) {
    const g = this.g, now = g.people.time, S = c.fix, ok = []; if (!S) return; S.c = null; S.t = T.t+60+R()*120; c.fix = null; c.scene = false; c.litter = null; for (const q of c.m) { const p = q.p; q.man = null; p.down_ = false; p.wear = p.wear.filter(e => e[0] !== 'guitar_play'); if (c.st !== 'whole' || p.gone || p.scn !== c) continue; p.scn = null; p.hold(null); p.arms = null; if (p.alive && !p.rag && !p.foe && /^(sit|stand)$/.test(p.state)) { p.spot = null; p.pose = null; p.act(null); p.state = 'stand'; p.leave = true; p.until = now+1+R()*2; ok.push(p); } }
    if (ok.length > 1 && ok.length === c.n) { const x = ok.reduce((s, p) => s+p.x, 0)/ok.length, z = ok.reduce((s, p) => s+p.z, 0)/ok.length, C = c.C = g.companies.make(ok, 'friends', { state:'stand', at:[x, z] }); C.go(true); C.walkOn(); }
  }
  /** the player is far away again: they stay where they are, as light figures */
  fold(T, c) {
    const K = this.g.people, now = K.time; if (c.m.some(q => { const p = q.p; return p.gone || p.tw !== c || p.scn !== c || !p.alive || p.rag || p.foe || p.co || p.busy > now || !/^(sit|stand)$/.test(p.state); })) return false;
    for (const q of c.m) { const p = q.p, i = K.list.indexOf(p); if (i >= 0) K.list.splice(i, 1); if (p.an) K.drop(p); p.an = null; p.hold(null); p.arms = null; p.spot = null; p.scn = null; p.group = null; p.nxE = null; p.state = 'stand'; this.there(T, q); } T.stats.down += c.n; c.st = 'stand'; c.t1 = T.t+4; c.until = T.t+Math.max(60, c.end-now); return true;
  }
  // ------------------------------------------------------------------ the dog walker
  pets(T, c) { const p = c.m[0].p, n = p.tr.dogs, L = this.g.life.pets, q = c.m[0], s = q.yaw; p.pets = c.pets = []; for (let i = 0; i < n; i++) { const a = L.put('dog', q.x0, q.z0, { owner:p, yaw:s, y:q.y0, keep:true, who:Math.floor(R()*997) }); a.trust = .5; a.side = n > 1 ? [.55,-.35,1.0,.1,-.8][i%5] : .6; a.lead = n > 1 ? [.9,1.25,.55,1.7,.7][i%5] : undefined; p.pets.push(a); } p.dog = p.pets[0]; }
  /** those far away are light and only know where they set out from; their dogs want to know where they are */
  lead(T, c) { if (c.st === 'whole') return; const q = c.m[0], p = q.p, d = T.t-q.t0; p.x = q.x0+q.vx*d; p.z = q.z0+q.vz*d; p.y = q.y0+q.vy*d; p.yaw = q.dyaw; p.v = Math.hypot(q.vx, q.vz); }
  drop(c) { const L = this.g.life?.pets; for (const a of c.pets || []) { if (a.owner) a.owner.pets = a.owner.dog = null; if (!a.gone) L.drop(a); } c.pets = null; }
  /** for tests: the scenes of types, and how many of each there are within r metres */
  tell(r = 60) { const o = {}; for (const c of this.g.town?.list || []) if (c.ty && c.d2 < r*r) o[c.ty] = (o[c.ty] || 0)+1; return o; }
}
/** where a worn thing sits: metres to the left, up, ahead */
const OFF = { sunglasses_up:[0, .080, -.034], surfboard:[-.27, .10, .12], wedding_dress:[0, .02, .02] };
