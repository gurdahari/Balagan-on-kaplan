// What is true here and now for somebody who is about to open his mouth: where he stands, what hour it is, what has just happened, who he is and who stands in front of him.
// A situation is a set of facts (their ids: tools/brain/atoms.mjs) with a weight of 0..1 each: near and new weighs most. It is worked out when somebody speaks, never for each picture.
import { DEEDS } from './fame.js';
import { dist2 } from '../core/util.js';
import { KINDS, DIMS } from '../../data/minds.js';

const IX = new Map(); export const MAX = 900, DONE = new Uint8Array(MAX); // DONE: facts that have just happened
/** the number of a fact; a new word gets the next one */
export const fact = s => { let i = IX.get(s); if (i === undefined) { IX.set(s, i = IX.size); if (s.startsWith('e:')) DONE[i] = 1; } return i; };
export class Situation {
  constructor() { this.on = new Uint8Array(MAX); this.w = new Float32Array(MAX); this.L = []; }
  clear() { for (const i of this.L) { this.on[i] = 0; this.w[i] = 0; } this.L.length = 0; return this; }
  set(s, w = 1) { const i = typeof s === 'number' ? s : fact(s); if (!this.on[i]) { this.on[i] = 1; this.L.push(i); this.w[i] = w; } else if (w > this.w[i]) this.w[i] = w; return this; }
  off(s) { const i = fact(s); if (this.on[i]) { this.on[i] = 0; this.w[i] = 0; this.L.splice(this.L.indexOf(i), 1); } return this; }
  has(s) { const i = IX.get(s); return i !== undefined && this.on[i] === 1; }
  /** as text, for the test: { bakery:.8, ... } */
  get plain() { const N = [...IX.keys()], o = {}; for (const i of this.L) o[N[i]] = Math.round(this.w[i]*100)/100; return o; }
}

// ------------------------------------------------------------------ words of the game -> facts
const map = s => { const M = {}; for (const q of s.split(/;\s*/)) { const [a, b] = q.split(': '); for (const k of b.trim().split(' ')) M[k] = a.trim(); } return M; };
/** kinds of shops, as the houses and the rooms name them */
const SHOP = map(`falafel: falafel shawarma hummus humus street; burger: burger grill; restaurant: rest italian asian fish sushi restaurant; sweet: sweet gelato ice; bar: bar wine; market: market deli butcher super; kiosk: kiosk nuts; clothes: clothes sport bags; bikeshop: bikes bike; homeware: home; musicshop: music; forrent: rent;
  cafe: cafe; bakery: bakery; pizza: pizza; juice: juice; greens: greens; wineshop: wineshop; shoes: shoes; jewels: jewels; pharm: pharm; flowers: flowers; electro: electro; books: books; pets: pets; optic: optic; toys: toys; gallery: gallery; bank: bank; cosmetics: cosmetics; gym: gym; print: print; hair: hair barber; laundry: laundry; estate: estate; locks: locks; tailor: tailor; office: office; clinic: clinic dentist healthfund; health: health`);
const FOOD = new Set('cafe bakery pizza falafel burger restaurant sweet juice bar market greens kiosk'.split(' '));
/** street furniture: what it is, and from how far it counts */
const PROP = map(`bench: bench; bin: bin greenbin recycling cage; pole: lamp lamp2 lampH pole sign; stop: busstop busflag; bikes: bikerack bikeshare ebike escooters; motos: motopark moto; board: board; atm: atm; wc: wc; shelter: shelter; outgym: gym; playground: playground; fountain: fountain; flowerbed: planter; hydrant: hydrant; art: artwork; lights: siglight sigmast; table: tblR tblS tblL tblH`);
const REACH = { stop:7, lights:8, art:7, playground:12, outgym:8, motos:5, bikes:4.5 };
const STREET = [[/קפלן/, 'kaplan'], [/^דיזנגוף|כיכר דיזנגוף/, 'dizengoff'], [/אבן גבירול/, 'ibngabirol'], [/רוטשילד/, 'rothschild'], [/איילון/, 'ayalon'], [/הבימה/, 'habima']], BIG = /primary|secondary/, SMALL = /residential|living_street|service/;
/** round places: x, z, metres */
const ROUND = [['azrieli', 540, 185, 150], ['habima', -628, 10, 85], ['sarona', 104, 20, 170], ['dizengoff', -1121, -566, 75], ['crane', 593, 330, 300], ['square', -601, 0, 60], ['square', -1121, -566, 45], ['square', -529, -880, 75]];
/** professions (data/citylogic.js) */
const JOB = map(`techie: coder product designer; officejob: sales hr boss intern desk secretary freelancer coach accountant teller adviser clerk creative caller_ broker editor; student: student; courier: courier postie dispatcher; waiter: waiter host barista barkeeper cook dish; keeper: seller cashier baker florist kiosk greengrocer gallerist launderer tailor printer barber pharmacist stocker; builder: builder foreman crane mechanic; nurse: nurse orderly carer; soldier: soldier; cop: police; guard: guard bouncer;
  cleaner: cleaner sweeper chambermaid; doctor: doctor dentist; teacher: teacher lecturer instructor; lawyer: lawyer judge; taxidriver: taxi; busdriver: busman; truckdriver: trucker`);
/** what somebody carries or wears (js/actors/things.js) */
const WEAR = [[/coffee|cup$/, 'coffee'], [/beer|wine|juice|bottle|tumbler/, 'drink'], [/^bag|shop|sack|crate|parcel/, 'bag'], [/umbrella/, 'umbrella'], [/^sign|placard|^banner/, 'sign'], [/flag/, 'flag'], [/guitar|drum|sax|trumpet|violin|darbuka/, 'instrument'], [/pita|sandwich|bun|burekas|cone|corn|pizza/, 'eating'], [/^phone/, 'phone']];
const TWO = /scooter|motor|bike|bicycle/, num = s => { const o = {}, w = s.split(' '); for (let i = 0; i+1 < w.length; i += 2) o[w[i]] = +w[i+1]; return o; };
/** how much a happening stays in the air, and whether it was a good or a bad deed */
const DEED = {}; for (const k in KINDS) { const v = num(KINDS[k][0]), g = n => v[n] || 0; DEED[k] = { i:fact('e:'+k), w:Math.min(1, .18+Math.max(g('show'), g('pain'), g('loss'), g('risk')*.9, g('noise')*.6, g('fun')*.8, g('warm')*.7, g('mess')*.8)), bad:g('pain')+g('loss')+g('rude')*.7+g('mess')*.4+g('law')*.3, good:g('good')+g('warm')*.5 }; }
/** so ordinary that nobody would talk about it a minute later */
for (const k of 'greet talk ask thanks sell call arrive queue compliment advice complain bark pee accept close found'.split(' ')) if (DEED[k]) DEED[k].w *= .35;
const LAST = 120, FAR = 40;
/** rooms that are no shops, and what an office floor is about */
const ROOM = new Set('lobby synagogue post library theatre museum school youth community bureau'.split(' ')), FLOOR = map(`techfloor: office_tech startup cowork; lawfloor: law court; adfloor: agency architects newsroom; cityfloor: ministry cityhall licensing welfare; callfloor: callcentre insurance`);

export class Senses {
  constructor(g) { this.g = g; this.S = new Situation(); this.ev = []; this.cells = new Map(); this.now = []; this.nowT = -9; this.nowK = ''; /* what the hero has written: life/talkback.js */ this.typed = null; g.on('event', e => this.heard(e)); }
  get T() { return this.g.people?.time ?? 0; }
  /** the last 48 happenings are remembered */
  heard(e) { const d = DEED[e.kind]; if (!d || e.x === undefined) return; const o = this.ev.length < 48 ? {} : this.ev.shift(); o.d = d; o.x = e.x; o.z = e.z; o.t = this.T; o.k = e.k || .4; o.who = e.who; o.to = e.to; o.c = e.who === 'player' || e.who === this.g.player ? DEEDS[e.verb] || DEEDS[e.kind] : undefined; this.ev.push(o); }
  /** has the player done something in the last minute that people remember? */
  deeds(T) { for (const e of this.ev) if (T-e.t < 60 && (e.d.bad > .3 || e.d.good > .3) && (e.who === 'player' || e.who === this.g.player)) return true; return false; }
  /** everything that is true for p now. to = who is meant ('player', a person or null), C = what the caller knows (mood, role) */
  of(p, to, C) {
    const S = this.S.clear(), g = this.g, x = p.x, z = p.z, y = p.y ?? g.player.pos.y; for (const q of this.when(C)) S.set(q[0], q[1]);
    const zone = g.landmarks?.zone?.(x, y+1, z); if (zone?.indoor) { S.set('indoors', .5); if (zone.sound === 'mall' || zone.sound === 'market') S.set('hall'); if (zone.room) { const k = SHOP[zone.room.kind ?? zone.room.p?.kind]; if (k) { S.set(k); S.set('shop'); if (FOOD.has(k)) S.set('food'); } } else if (SHOP[zone.sound]) S.set(SHOP[zone.sound]); }
    const W = g.rooms?.where?.(p.role === 'hero' ? 'player' : p); if (W) { S.set('indoors', .5); const k = W.n ? 'floor' : ROOM.has(W.kind) ? W.kind : null; if (k) S.set(k, .8); if (W.n && FLOOR[W.work]) S.set(FLOOR[W.work], .7); }
    for (const q of this.cell(x, z)) { if (q.u) { if (zone?.room) continue; const open = g.life ? g.life.open(q.u) : true; S.set(q.i, q.w); if (q.u.kind !== 'rent') { S.set('shop', q.w); if (!open) S.set('shopshut', q.w); } if (FOOD.has(q.n)) S.set('food', q.w); } else if (!zone?.indoor || q.wide) S.set(q.i, q.w); }
    this.round(S, p, x, y, z, !!zone?.indoor); if (p.c) this.driver(S, p.c, to); else if (p.role === 'hero') this.hero(S, C); else this.self(S, p, C); if (to) this.other(S, p, to); this.past(S, p, to, x, z); const Y = this.typed; S.typed = Y && Y.p === p && to && this.T < Y.until ? Y : null; if (S.typed) for (const q of Y.f) S.set(q[0], q[1]); return S;
  }
  // ------------------------------------------------------------------ when, and what falls from the sky
  when(C) {
    const g = this.g, T = this.T, k = g.rally?.on ? g.rally.R?.era : 0; if (T-this.nowT < .5 && T >= this.nowT && k === this.nowK) return this.now; this.nowT = T; this.nowK = k; const Y = g.sky; return this.now = when(Y.hours, g.life?.day ?? 4, Y, k === 2023);
  }
  // ------------------------------------------------------------------ what stands here; does not change much, so it is kept for a while
  cell(x, z) {
    const k = Math.floor(x/2)*100003+Math.floor(z/2), T = this.T; let c = this.cells.get(k); if (c && T-c.T < 25 && T >= c.T) return c.L; if (this.cells.size > 300) this.cells.clear(); const L = [], g = this.g, F = g.life?.find, best = {}; this.cells.set(k, c = { T, L }); x = Math.floor(x/2)*2+1; z = Math.floor(z/2)*2+1;
    const put = (n, w, u, wide) => { const o = best[n]; if (o && !(u && o.u && g.life.open(u) && !g.life.open(o.u))) { if (o.w < w) { o.w = w; if (u) o.u = u; } return; } if (o) { o.w = w; o.u = u; return; } L.push(best[n] = { i:fact(n), n, w, u, wide }); };
    if (F) {
      F.units(x, z, 8, t => { const q = t.o, dx = x-q.x, dz = z-q.z, across = dx*q.nx+dz*q.nz, along = Math.max(0, Math.abs(dx*q.nz-dz*q.nx)-Math.abs((q.b ?? 2)-(q.a ?? -2))/2), d = Math.hypot(along, Math.max(0, across)), n = SHOP[q.u.kind]; if (n && across > -1.5 && d < 7.5) put(n, d < 3 ? 1 : 1-(d-3)*.15, q.u); });
      F.props(x, z, 12, t => { const d = Math.hypot(t.x-x, t.z-z); if (t.k === 'tree') { if (t.base.includes('bush')) { if (d < 3.5 && t.base.includes('flower')) put('flowerbed', .7); return; } if (d < 6) { put('tree', 1-d*.08); if (t.base.includes('palm')) put('palm', 1-d*.08); } return; } const kind = t.o.kind, n = PROP[kind]; if (!n || d > (REACH[n] || 4)) return; if (t.mk?.has('fallen') && /scooter|bike|moto/.test(kind)) { put('scooterlying', 1); return; } put(n, 1-d/(REACH[n] || 4)*.5); });
      let door = 9; F.entrances?.(x, z, 3.2, t => { door = Math.min(door, Math.hypot(t.x-x, t.z-z)); }); if (door < 3.4) put('door', .8);
    }
    const G = g.graph, n = G?.nearest?.(x, z, undefined, 40, l => G.names[l.name][0]); if (n && n.d < 45) { const name = G.names[n.l.name][0]; for (const [re, s] of STREET) if (re.test(name)) put(s, 1, null, true); if (/^שדרות/.test(name)) put('boulevard', .8); if (BIG.test(n.l.cls)) put('bigroad', .8); else if (SMALL.test(n.l.cls)) put('sidestreet', .8); }
    for (const [s, X, Z, r] of ROUND) if (dist2(x, z, X, Z) < r*r) put(s, 1, null, true); for (const q of this.works ||= sites(g)) if (dist2(x, z, q[0], q[1]) < q[2]*q[2]) { put('works', 1); break; }
    for (const e of G?.xw || []) if (dist2(x, z, e.x, e.z) < 49) { put('crossing', 1); break; } let parked = 0; g.cars?.nearParked?.(x, z, 7, () => { parked++; }); if (parked) put('parked', Math.min(1, .5+parked*.15)); let top = 0; const C = g.buildings?.cells; if (C) for (let i = Math.floor((x-40)/64); i <= Math.floor((x+40)/64); i++) for (let j = Math.floor((z-40)/64); j <= Math.floor((z+40)/64); j++) for (const B of C.get(i*4096+j) || []) if (B.h > 70 && x > B.bb[0]-60 && x < B.bb[2]+60 && z > B.bb[1]-60 && z < B.bb[3]+60) top = Math.max(top, B.h); if (top) put('tower', 1, null, true); return L;
  }
  // ------------------------------------------------------------------ what moves around here
  round(S, p, x, y, z, inside) {
    const g = this.g, own = p.co?.m || p.group?.m; let n8 = 0, n15 = 0; for (const q of g.people?.near || []) {
      if (q === p || q.gone || Math.abs((q.y ?? y)-y) > 3.5) continue; const d = dist2(q.x, q.z, x, z); if (d > 400) continue; const id = q.av?.id || ''; if (id.startsWith('police') && q.alive) S.set('police', d < 100 ? 1 : .6); if (d > 225 || own?.includes(q)) continue; n15++; if (d < 64) n8++;
      if (q.arms === 'film' && d < 120) S.set('filming', .8); else if (q.wear?.length && d < 196) for (const w of q.wear) if (/^guitar|^sax|^violin/.test(w[0])) S.set('busker'); if (q.v > 2.3 && q.state === 'walk') S.set('runner', .7); if (d < 81 && q.co && /^couple/.test(q.co.tie) && /kiss|hug/.test(q.pose || '')) S.set('couple'); if (q.goal === 'pay' && d < 36) S.set('queue', .7);
    }
    for (const c of g.cars?.active || []) { if (c.gone || c === p.c) continue; const d = dist2(c.x, c.z, x, z); if (d > 2500) continue; const t = c.type, v = Math.abs(c.v?.speed ?? c.speed ?? 0); if (c.siren) { const k = /ambulance/.test(t) ? 'ambulance' : /police/.test(t) ? 'policecar' : null; if (k) { S.set(k); S.set('siren'); } } else if (d < 400 && /police/.test(t)) S.set('policecar', .5); if (d < 170 && v > 1.5) { if (/escooter/.test(t)) S.set('scooterriding'); else if (/bicycle/.test(t)) S.set('bikeriding'); } if (d < 400 && /bus$/.test(t)) S.set('bus', .7); if (d < 900) { this.cn = (this.cn || 0)+1; if (v < .6 && (c.blocked || 0) > 4 && !c.parked) this.cj = (this.cj || 0)+1; } }
    const cars = this.cn || 0, jam = this.cj || 0; this.cn = this.cj = 0; if (jam >= 4) S.set('jam', .8); else S.set('nojam', 0); const hot = p.state === 'crowd'; if (n8 > 8 || hot) S.set('crowd', hot ? .7 : .8); if (n15 >= 3 || hot) S.set('people', 0); if (!n15 && !inside && !hot && cars < 3) S.set('empty', .8);
    for (const a of g.life?.animals || []) { const d = dist2(a.x, a.z, x, z); if (d > 80 || a.gone) continue; if (a.owner === p) S.set('mydog'); else S.set(a.animal === 'cat' ? 'cat' : a.animal === 'dog' ? 'dog' : 'birds', 1-Math.sqrt(d)*.06); } if (!inside && !S.has('dark') && !S.has('rain')) S.set('birds', .3);
    const R = g.rally; if (R?.on && !R.bare) { const C = R.crowd, on = C?.inside?.(x, z, 12); if (on) { S.set('rally'); S.set('drums', .4); S.set('crowd', .5); if (R.course?.fire?.on && dist2(x, z, R.course.fx, R.course.fz) < 900) S.set('smoke'); } else if (C?.inside?.(x, z, 330)) S.set('rallynear', .9); }
    for (const s of R?.small?.stands || []) { const d = dist2(s.x, s.z, x, z), k = s.q?.o?.type || ''; if (k === 'party') { if (d < 3600) S.set('party', .8); continue; } if (k === 'candles') { if (d < 1600) S.set('vigil', .9); continue; } if (d < (s.r+10)**2) { S.set('rally', .8); break; } else if (d < 110*110) S.set('rallynear', .6); }
  }
  // ------------------------------------------------------------------ who I am
  self(S, p, C) {
    const g = this.g, st = p.state, m = p.av && g.minds?.of ? g.minds.of(p) : null, t = this.T; S.set('alone', 0); const act = st === 'sit' ? 'sitting' : st === 'walk' ? p.v > 2.3 ? 'running' : p.v > .2 ? 'walking' : 'standing' : st === 'flee' ? 'running' : 'standing'; S.set(act, act === 'running' ? .8 : 1); if (st === 'walk' && p.wait > .5 && !p.go) { S.set('waiting', .6); S.set('crossing', .9); if (p.nxE?.src?.s >= 0) S.set('lights'); } if (st === 'walk' && p.edge?.t) S.set('oncrossing', 0);
    const a = p.arms; if (/^phone|^film/.test(a || '')) S.set('phone', .8); else if (a === 'eat') S.set('eating'); for (const w of p.wear || []) for (const [re, k] of WEAR) if (re.test(w[0])) { S.set(k, .8); break; } if (a === 'drink' && !S.has('coffee')) S.set('drink', .8); if (p.hp < 60 || p.limp) S.set('hurt', p.hp < 60 ? .9 : .5);
    const tb = st === 'sit' ? p.group?.tb || p.spot?.tb : null; if (tb && tb.kind !== 'mall') { S.set('attable', 0); const k = SHOP[tb.kind]; if (k) { S.set(k); if (FOOD.has(k)) S.set('food'); S.set('shop'); S.off('shopshut'); } }
    const camp = p.camp || C?.camp; S.set(camp === 'for' ? 'pro' : camp === 'against' ? 'contra' : 'fedup', 0); const old = p.av?.tags?.includes('older'); S.set(old ? 'old' : 'young', old ? 1 : .5); if (!m) return; const L = m.life || (p.d2 < 600 && g.minds.live ? g.minds.live(p) : null), E = m.E, N = m.N, M = g.minds.M; if (m.wet > (M?.t ?? t)) S.set('wet'); if (m.role === 'busker') S.set('instrument'); if (m.role === 'tourist') S.set('tourist');
    if (E) { m.settle?.(M?.t ?? 0); if (E[0] > .42 || (C?.mood ?? p.mood) > .8) S.set('angry', .7); if (E[1] > .4) S.set('afraid', E[1]); if (E[2] > .4) S.set('happy', E[2]); if (E[3] > .4) S.set('sad', E[3]); if (E[4] > .4) S.set('ashamed', E[4]); if (E[5] > .5) S.set('inlove', E[5]); if (E[6] > .4) S.set('curious', E[6]); }
    if (N) { if (N[0] > .55) S.set('hurry', N[0]); if (N[1] > .6) S.set('hungry', N[1]); if (N[2] > .62) S.set('tired', N[2]); if (N[3] > .7) S.set('lonely', N[3]); if (N[4] > .6) S.set('broke', N[4]); }
    const tie = p.co?.tie || ''; if (/^couple|^date/.test(tie)) S.set('partner'); else if (p.co || p.group) S.set('friends', .5); if (p.co?.m.length > 1 || p.group?.m?.length > 1) S.off('alone'); if (/tourist/.test(tie)) S.set('tourist'); if (/flatmates/.test(tie)) S.set('flatmates'); if (m.tags.has('single')) S.set('single', 0);
    if (L) { const j = JOB[L.job]; if (j && !(j === 'cop')) S.set(j, .8); if (/flat|shared/.test(L.home?.live || '')) S.set('renter', .5); if (L.home?.live === 'shared') S.set('flatmates', .4); if (L.tags?.has?.('parent')) S.set('kids', .5); const w = L.now; if (w?.id === 'towork' || w?.to === 'work') S.set('towork', .7); else if (w?.id === 'homeward' && w.from === 'work') S.set('fromwork', .7); if (w?.id === 'meeting') S.set('hurry', .6); }
    if (/^police/.test(p.av?.id || '')) { S.set('cop'); S.off('police'); }
  }
  /** somebody at the wheel (audio/talk.js Driver, life/live.js) */
  driver(S, c, to) {
    const t = c.type, g = this.g, v = Math.abs(c.v?.speed ?? c.speed ?? 0); S.set(TWO.test(t) ? 'riding' : 'wheel', TWO.test(t) ? .8 : 0); S.set(to ? 'outside' : 'inside', 0); const k = /taxi/.test(t) ? 'taxidriver' : /bus$/.test(t) ? 'busdriver' : /sherut/.test(t) ? 'sherutdriver' : /truck/.test(t) ? 'truckdriver' : /van/.test(t) ? 'courier' : null; if (k) S.set(k);
    if (/scooter|motorbike/.test(t)) S.set('scooterer', 0); S.off('parked'); const l = c.link; if (l?.sig >= 0 && g.graph.light) { const q = g.graph.light(l); S.set(q === 2 ? 'redlight' : 'greenlight', .8); } if (v > 14) S.set('speeding'); if (v < .6 && (c.blocked || 0) > 6) S.set('jam', .8);
  }
  hero(S, C) { const g = this.g, P = g.player, c = P.car, M = g.minds; S.set('young', .3); if (c) this.driver(S, c, null); else S.set(P.sit ? 'sitting' : Math.hypot(P.vx || 0, P.vz || 0) > 3 ? 'running' : 'walking'); if (c?.mine) S.set('mycar', 0); if (P.health < 50) S.set('hurt'); if (M?.me?.wet > M.M.t) S.set('wet'); const h = g.life?.held.get(P); if (h) for (const [re, k] of WEAR) if (re.test(h.id || '')) { S.set(k, .8); break; } if (S.has('dog') && g.life.animals.some(a => a.owner === P)) S.set('mydog'); }
  // ------------------------------------------------------------------ who the other one is
  other(S, p, to) {
    const g = this.g, P = g.player, me = to === 'player' || to === P || to.role === 'hero' || to === g.life?.me?.o, M = g.minds, o = me ? P.pos : to; S.set('you', 0); const X = me ? P.car?.x ?? o.x : o.x, Z = me ? P.car?.z ?? o.z : o.z; if (dist2(p.x, p.z, X, Z) < 1.3) S.set('youclose', .6);
    const Y = me ? M?.me : to.av && M?.of ? M.of(to) : null, I = p.av && M?.of ? M.of(p) : null, tie = I && Y ? I.tie(Y) : 0; if (Y?.wet > (M?.M?.t ?? 0)) S.set('youwet'); if (tie > .5) S.set('youfriend'); if (I && Y && I.partner === Y) S.set('youpartner'); if (I && Y && I.ties?.has(Y.id)) S.set('youknown', .8);
    if (me) {
      S.set('youhero', 0); const c = P.car, v = Math.hypot(P.vx || 0, P.vz || 0); if (c) { S.set(TWO.test(c.type) ? 'youscooter' : 'youwheel', .8); S.set('youcar', 0); if (/bus$/.test(c.type)) S.set('youbus', 0); if (/taxi/.test(c.type)) S.set('youtaxi', 0); if (/police/.test(c.type)) S.set('youpolicecar', 0); } else if (v > 3.4) S.set('yourunning'); else S.set(v > .4 ? 'youwalk' : 'youstand', 0);
      if (P.health < 45) S.set('youhurt'); const w = g.combat?.arms?.cur; if (w && (w.D?.gun || w.D?.slot === 'melee')) S.set('youarmed'); const h = g.life?.held.get(P); if (h) { S.set('youcarry', .6); if (h.base?.includes('sign') || /sign/.test(h.id || '')) S.set('yousign'); if (/phone/.test(h.id || '')) S.set('youphone'); } if (g.life?.animals.some(a => a.owner === P)) S.set('youdog'); if (g.focus?.p === p) S.set('youstare', .4);
    } else { if (to.arms && /^phone/.test(to.arms)) S.set('youphone'); if (to.av?.tags?.includes('older')) S.set('youold', .6); if (/^police/.test(to.av?.id || '')) S.set('youpolice'); if (to.hp < 45) S.set('youhurt'); if (to.c || to.type) S.set('youwheel', 0); else S.set(to.v > .4 ? 'youwalk' : 'youstand', 0); if (Y?.tags?.has('shop')) S.set('youkeeper', 0); if (Y?.E?.[0] > .5) S.set('youangry', .6); if (Y?.E?.[3] > .5) S.set('yousad', .6); if (Y?.tags?.has('owner')) S.set('youdog', .6); }
  }
  // ------------------------------------------------------------------ what has just happened here
  past(S, p, to, x, z) {
    const T = this.T, me = to && (to === 'player' || to === this.g.player || to.role === 'hero' || to === this.g.life?.me?.o); let bad = 0, good = 0; for (const e of this.ev) { const dt = T-e.t; if (dt > LAST || dt < 0) continue; const d = Math.sqrt(dist2(e.x, e.z, x, z)); if (d > FAR) continue; const w = e.d.w*(1-.65*dt/LAST)*(1-.5*d/FAR)*(.6+.4*Math.min(1, e.k)); S.set(e.d.i, w); const o = e.to?.p || e.to, a = e.who?.p || e.who; if (o === p) S.set('mine', 0); if (a === 'player' || a === this.g.player) { S.set('his', 0); if (e.c) S.set('now_'+e.c, w); if (d < 25) { bad = Math.max(bad, e.d.bad*(1-dt/LAST)); good = Math.max(good, e.d.good*(1-dt/LAST)); } } }
    if (me) { this.g.fame?.facts(S, p); if (bad > .3) S.set('youbad', Math.min(1, bad)); else if (good > .3) S.set('youkind', Math.min(1, good)); } if (p.robbed) { const t = p.robbed.type || ''; S.set(/taxi/.test(t) ? 'mytaxi' : /bus/.test(t) ? 'mybus' : TWO.test(t) ? 'myscooter' : 'mycar', 0); }
  }
}
/** building sites of the city: x, z, how far they are heard */
function sites(g) { return (g.city?.meta.constr || []).map(P => { let x = 0, z = 0, r = 0; for (const p of P) { x += p[0]; z -= p[1]; } x /= P.length; z /= P.length; for (const p of P) r = Math.max(r, Math.hypot(p[0]-x, -p[1]-z)); return [x, z, Math.min(60, r+16)]; }); }
/** the clock, the calendar and the weather as facts: h = hour, d = day of the week (0 = Sunday), Y = sky { cloud, rain, wet, isNight }, y23 = a day of 2023 */
export function when(h, d, Y, y23) {
  const L = [], put = (s, w) => L.push([fact(s), w]), work = d < 5, dark = Y.isNight ?? (h < 6.3 || h > 17.2), sab = d === 5 && h >= 16.3 || d === 6 && h < 17.6, bump = (a, b, c) => Math.max(.4, 1-Math.abs(h-b)/(h < b ? b-a : c-b)*.6);
  if (h >= 4.6 && h < 6.2) put('dawn', 1); if (h >= 6 && h < 11) put('morning', bump(6, 8, 11)); if (h >= 11.6 && h < 14.4) put('noon', bump(11.6, 13, 14.4)); if (h >= 14.4 && h < 17.4) put('afternoon', .8); if (h >= 17.2 && h < 22) put('evening', bump(17.2, 19.8, 22)); if (h >= 21.5 || h < 4.8) put('night', 1); if (h >= .6 && h < 4.8) put('late', 1); put(dark ? 'dark' : 'day', 0);
  if (work && h >= 5) { put('weekday', 0); if (h >= 8.5 && h < 18) put('work', .7); } if (d === 0 && h >= 5 && h < 20) put('sunday', h < 12 ? 1 : .4); if ((d === 2 || d === 3) && h >= 5) put('midweek', .8); if (d === 2) put('tuesday', 0); if (d === 3) put('wednesday', 0); if (d === 4 && h >= 16 || d === 5 && h < 4) put('thursday', h < 4 ? .6 : 1); if (d === 5 && h >= 7 && h < 16.3) put('friday', h > 10 ? 1 : .7); if (d === 5 && h >= 16.3 || d === 6 && h < 2) put('fridayeve', 1); if (sab) put('shabbat', d === 6 ? 1 : .5); if (d === 6 && h >= 17.6 || d === 0 && h < 3) put('satnight', 1); if (d === 5 && h > 13 || d === 6) put('weekend', 0);
  const rain = Y.rain || 0, wet = Y.wet || 0, cloud = Y.cloud ?? .3; if (y23) put('y2023', 0); else { put('y2026', 0); put('december', 0); put('winter', .5); if (h < 9 || h >= 18 || rain > .3) put('cold', h < 7 || h > 22 ? .8 : .55); }
  if (rain > .15) { put('rain', Math.min(1, .55+rain*.6)); if (rain > .75) put('wind', .7); } if (wet > .25 || rain > .15) put('wetground', rain > .15 ? .5 : .9); if (rain < .1) { if (!dark && cloud < .42) put('sunny', .8); if (dark && cloud < .42) put('clearnight', .7); if (cloud > .6) put('cloudy', .8); } return L;
}
