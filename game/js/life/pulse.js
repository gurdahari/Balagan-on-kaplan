// The pulse of the city: what people do together in parks, on squares and boulevards, in front of doors - a class on mats, a queue, a milonga, rummy on folding chairs, a quarrel of neighbours. Rows and texts: data/pulse.js.
// No crowd of its own: a row becomes a small gathering (crowd/small.js, g.rally.small) with a leader, people with habits, things on the ground, a wheel and something to join (pulse_game.js). Groups stand up where the player
// does not look, go home on foot when their hours are over, and are gone when he is far away. g.pulse.show(id) puts a row near the player at any hour (tests), g.pulse.L = what is there now. docs/handover/pulse.md
import { clamp, dist2 } from '../core/util.js';
import { store, t } from '../core/i18n.js';
import { HABIT } from '../../data/figures.js';
import { ROWS, ROW, DO, LEADS, FIT, LIVE, PLAY, SAY, UI } from '../../data/pulse.js';
import { FS } from '../crowd/far.js';
import { gear } from './gear.js';
import { Play } from './pulse_game.js';
const R = Math.random, any = L => L[Math.floor(R()*L.length)], PI = Math.PI, TAU = PI*2;
for (const k in DO) HABIT['pu_'+k] = { base:DO[k].base, L:DO[k].L };
/** groups near the player at once, people in one of them */
const WANT = { low:2, medium:2, high:3, ultra:4 }, MANY = { low:9, medium:14, high:20, ultra:26 };
/** they begin between r0 and r1 metres away and are forgotten beyond `far` */
const NEAR = 42, OUT = 125, AROUND = 190, GONE = 270;
const ROAD = new Set([0,1]), GREEN = new Set([5,6,7]), PAVED = new Set([2,3,4,8,12]), OPEN = new Set([2,3,4,5,6,7,8,12,25]);
/** what stands behind a front: kinds of shops and institutions (world/buildings.js, world/rooms/inst.js) */
const FRONT = { cafe:/^(cafe|bakery|sweet|juice|deli|gelato)$/, bar:/^(bar|wine)$/, food:/^(rest|italian|pizza|burger|grill|fish|asian|street|falafel|hummus|shawarma)$/, studio:/^(gym|studio|yoga|dance|pilates)$/, hall:/^(school|community|library|theatre|museum|scouts|synagogue|youth|gallery|cinema)$/ };
/** loudspeakers and drums: [sound, volume, speed] */
const SND = { salsa:['radio_med_2',.55,1.05], jazz:['radio_jazz_1',.5,1], folk:['radio_med_1',.55,.97], med:['radio_med_2',.55,1], techno:['radio_techno_1',.5,1], drums:['drums_protest_2',.45,1] }, BPM = { salsa:112, jazz:92, folk:118, med:108, techno:126, drums:125 };
/** things nobody else has: a bowl fresh from the wheel, a racket with holes */
const OWN = {
  clay_bowl(p) { const C = [.62,.40,.27], D = [.46,.28,.18]; p.tube([0,-.02,.05], [0,.045,.05], .045, .085, C, 0, 14, false); p.tube([0,-.02,.05], [0,-.018,.05], .045, .045, D, 0, 14); p.tube([0,.040,.05], [0,.046,.05], .088, .088, C, 0, 14, false); p.tube([0,.012,.05], [0,.013,.05], .066, .066, D, 0, 14); },
  paddle(p) { const K = [.10,.10,.12], F = [.86,.24,.16]; p.tube([0,0,-.06], [0,0,.10], .016, .016, K, 0, 8); p.tube([0,0,.10], [0,0,.16], .016, .05, K, 0, 8, false); p.tube([0,-.018,.28], [0,.018,.28], .13, .13, F, 0, 20); p.tube([0,-.019,.28], [0,.019,.28], .10, .10, [.94,.92,.86], 0, 20); for (let i = 0; i < 7; i++) { const a = i*.898, r = i ? .062 : 0; p.tube([Math.sin(a)*r,-.0195,.28+Math.cos(a)*r], [Math.sin(a)*r,.0195,.28+Math.cos(a)*r], .008, .008, K, 0, 6); } },
};
/** places of n people: [right, front, turn], in metres; the leader stands at `lead` and looks at them */
const FORM = {
  grid(n, d) { const w = Math.min(n, Math.max(2, Math.round(Math.sqrt(n*1.5)))), L = []; for (let i = 0; i < n; i++) { const r = Math.floor(i/w), m = Math.min(w, n-r*w); L.push([(i%w-(m-1)/2)*d+(r&1 ? .18 : -.08), -r*d*1.45, 0]); } return { L, lead:[0, d*1.35, PI] }; },
  circle(n, d) { const m = n+1, r = Math.max(1.35, m*d*.82/TAU), L = []; for (let i = 1; i < m; i++) { const w = i*TAU/m; L.push([Math.sin(w)*r, Math.cos(w)*r, w+PI]); } return { L, lead:[0, r, PI], r }; },
  arc(n, d) { const L = []; for (let k = 0; L.length < n; k++) { const q = 2.1+k*d*.95, m = Math.min(n-L.length, Math.floor(q*2.3/(d*.85))+1); for (let i = 0; i < m; i++) { const a = m > 1 ? (i/(m-1)-.5)*Math.min(2.3, m*d*.9/q) : 0; L.push([Math.sin(a)*q, 1.5-Math.cos(a)*q, -a]); } } return { L, lead:[0, 1.5, PI] }; },
  cluster(n) { const L = []; let k = 0; while (L.length < n) { const m = Math.min(n-L.length, 2+(k*5+1)%3), a = k*2.4+.6, r = k ? .7+1.25*Math.sqrt(k) : 0, X = Math.sin(a)*r*1.35, Z = Math.cos(a)*r-.3, q = m === 1 ? 0 : m === 2 ? .42 : .36+.1*m; for (let i = 0; i < m; i++) { const w = i*TAU/m+k; L.push([X+Math.sin(w)*q, Z+Math.cos(w)*q, w+PI]); } k++; } return { L, lead:[0, 1.55, PI] }; },
  row(n, d) { return { L:Array.from({ length:n }, (_, i) => [(i-(n-1)/2)*d*.85, 0, 0]), lead:[0, 1.7, PI] }; },
  line(n) { return { L:Array.from({ length:n }, (_, i) => [.95+i*.74+(i%3)*.06, (i%2)*.16-.08, -PI/2+(i%4 === 2 ? 2.6 : 0)]), lead:[0, 0, PI/2] }; },
};
/** hours of a row as numbers; today, or since yesterday evening */
const HRS = new Map(); for (const r of ROWS) HRS.set(r, (r.h || '0-24').split(' ').map(s => s.split('-').map(Number)));
const left = (r, d, h) => { let m = -1; for (const [a, b] of HRS.get(r)) { if (r.d.includes(d) && h >= a && h < b) m = Math.max(m, b-h); if (b > 24 && r.d.includes((d+6)%7) && h+24 >= a && h+24 < b) m = Math.max(m, b-h-24); } return m; };
export class Pulse {
  constructor(g) {
    this.g = g; this.L = []; this.t = 3; this.on = !/[?&]manual\b/.test(location.search); this.play = new Play(g); this.spots = []; this.ki = 0; this.last = new Map(); this.fields = []; this.bad = 0; this.log = []; this.S = store.get('pulse', null) || { w:1, d:-1, known:{} }; this.dir = [0, 0]; this.only = null; this.busy = 0;
    g.life?.first?.push({ hint:() => this.play.on ? [['', t(PLAY[this.play.on.kind])]] : null });
  }
  save() { store.set('pulse', this.S); }
  /** the date: two weeks around the end of 2026 in turn, Sunday 20 December to Saturday 2 January; the game begins on Thursday the 31st */
  get date() { const d = 20+this.S.w*7+(this.g.life?.day ?? 4); return d > 31 ? [1, d-31] : [12, d]; }
  // ------------------------------------------------------------------ what is on
  /** hours that are left of this row now; < 0 = not today, not now, not in this weather */
  due(r) {
    const s = this.g.sky, w = r.wx || 'dry'; if (w === 'dry' && (s.rain > .12 || s.target?.rain > .12) || w === 'rain' && s.rain < .2) return -1; if (r.dates) { const [m, d] = this.date, v = m*100+d+(m < 6 ? 1200 : 0), [a, b] = r.dates.map(([m, d]) => m*100+d+(m < 6 ? 1200 : 0)); if (v < a || v > b) return -1; } return left(r, this.g.life?.day ?? 4, s.hours);
  }
  /** everything that could begin now, for the phone and for tests */
  today(all) { return ROWS.filter(r => (all || LIVE.has(r.id)) && this.due(r) > .5); }
  /** may this row stand at this place? */
  fits(r, P) { if (r.unit ? !(P.unit && r.unit.test(P.unit)) : 0) return false; return r.at.split(' ').some(a => P.kinds.includes(a)); }
  // ------------------------------------------------------------------ where there is room
  /** ground that is free and flat for r metres round about; ok = what one may stand on */
  room(x, z, r, ok, share = 1) { const G = this.g.ground, C = this.g.city, y = C.T(x, z); let n = 0; for (let i = 0; i < 12; i++) { const a = i*TAU/12, k = i%3 ? r : r*.55, X = x+Math.sin(a)*k, Z = z+Math.cos(a)*k, s = G.surface(X, Z); if (ok.has(s)) n++; else if (!OPEN.has(s)) return false; if (Math.abs(C.T(X, Z)-y) > .45) return false; } return n >= 12*share; }
  /** the first metre of roadway in this direction */
  road(x, z, a, max) { const G = this.g.ground, s = Math.sin(a), c = Math.cos(a); for (let d = 2; d < max; d += 1.5) if (ROAD.has(G.surface(x+s*d, z+c*d))) return d; return 0; }
  /** a point r0 to r1 metres away, rather where the player is heading */
  around() { const p = this.g.player.pos, d = NEAR+(OUT-NEAR)*Math.sqrt(R()); let a = R()*TAU; if (this.dir[0] || this.dir[1]) { const h = Math.atan2(this.dir[0], this.dir[1]); a = h+(R()+R()-1)*(R() < .7 ? 1.3 : PI); } return [p.x+Math.sin(a)*d, p.z+Math.cos(a)*d]; }
  level(x, z) { return Math.abs(this.g.graph.levelAt?.(x, z) || 0) < .4; }
  park() { for (let i = 0; i < 9; i++) { const [x, z] = this.around(); if (!GREEN.has(this.g.ground.surface(x, z)) || !this.room(x, z, 4.2, GREEN, .7) || !this.free(x, z, 1.6)) continue; return { kinds:['park'], x, z, yaw:R()*TAU, r:4.2 }; } return null; }
  square() { for (let i = 0; i < 9; i++) { const [x, z] = this.around(); if (!PAVED.has(this.g.ground.surface(x, z)) || !this.room(x, z, 5.6, PAVED, .9) || !this.free(x, z, 3)) continue; let n = 0; for (let k = 0; k < 4; k++) if (this.road(x, z, k*PI/2, 9)) n++; if (n) continue; return { kinds:['square'], x, z, yaw:R()*TAU, r:5.6 }; } return null; }
  /** the strip in the middle of a street: a roadway on both sides, none along it */
  boulevard() { for (let i = 0; i < 9; i++) { const [x, z] = this.around(), s = this.g.ground.surface(x, z); if (!OPEN.has(s) || !this.room(x, z, 2.4, OPEN)) continue; for (let k = 0; k < 6; k++) { const a = k*PI/6, p = this.road(x, z, a, 17), q = p && this.road(x, z, a+PI, 17); if (!q || p+q < 7 || this.road(x, z, a+PI/2, 12) || this.road(x, z, a-PI/2, 12) || !this.free(x, z, 1.5)) continue; return { kinds:['boulevard'], x, z, yaw:a+(R() < .5 ? PI/2 : -PI/2), r:Math.min(4, (p+q)/2-1) }; } } return null; }
  street() { const P = this.stage?.find(['pavement'], { r0:NEAR, r1:OUT, room:1.3 }); if (!P) return null; const S = this.stage, d = S.depth(P.x, P.z, -P.nx, -P.nz, 5)+S.depth(P.x, P.z, P.nx, P.nz, 4); return d < 3.2 ? null : { kinds:['street'], x:P.x, z:P.z, yaw:P.yaw, r:d/2 }; }
  stop() { const P = this.stage?.find(['stop'], { r0:NEAR, r1:OUT }); return P && { kinds:['stop'], x:P.x-P.nx*.4+P.ux*1.7, z:P.z-P.nz*.4+P.uz*1.7, yaw:P.yaw, r:2 }; }
  door() { const P = this.stage?.find(['door'], { r0:NEAR, r1:OUT, room:1.4 }); return P && this.wall(P, ['door'], null); }
  /** shops, bars, institutions: the pavement in front of them */
  shop() {
    const S = this.stage; if (!S) return null; if (S.rev !== this.g.buildings.rev) { S.rev = this.g.buildings.rev; S.units = S.index(); } for (let i = 0; i < 8; i++) { const [x, z] = this.around(), L = S.units.get(Math.floor(x/32)*8192+Math.floor(z/32)); if (!L?.length) continue; const u = any(L), k = u.u.kind, hour = this.g.life?.open ? this.g.life.open(u.u) : u.u.open; if (/^(rent|bank|clinic)$/.test(k)) continue; const kinds = ['shop']; for (const f in FRONT) if (FRONT[f].test(k)) kinds.push(f); if (hour === false && !kinds.includes('hall') && !kinds.includes('studio')) continue; const P = S.frame('shop', u.x, u.z, u.nx, u.nz, { unit:u }); return this.wall(P, kinds, k); } return null;
  }
  /** beside a door, not in it: a little to one side, away from the wall */
  wall(P, kinds, unit) { const S = this.stage, d = S.depth(P.x, P.z, P.nx, P.nz, 9); if (d < 2) return null; for (const s of R() < .5 ? [1, -1] : [-1, 1]) { const o = Math.min(d/2+.2, 2.5), x = P.x+P.ux*s*2+P.nx*o, z = P.z+P.uz*s*2+P.nz*o; if (!OPEN.has(this.g.ground.surface(x, z)) || !this.free(x, z, .9)) continue; return { kinds, unit, x, z, yaw:P.yaw, r:d/2, side:s, door:P, wall:o }; } return null; }
  free(x, z, r) { return this.stage ? this.stage.free(x, z, r) : true; }
  get stage() { return this.g.scenes?.stage; }
  /** one more place, a different kind every time; old ones are forgotten */
  scan() { const K = ['park','square','shop','boulevard','street','shop','square','door','boulevard','shop','stop'], T = this.g.time, k = K[this.ki = (this.ki+1)%K.length], P = this[k](), S = this.spots; if (P) { P.t = T; S.push(P); } const p = this.g.player.pos; for (let i = S.length-1; i >= 0; i--) { const d = dist2(S[i].x, S[i].z, p.x, p.z); if (T-S[i].t > 26 || d < NEAR*NEAR || d > OUT*OUT*1.3) S.splice(i, 1); } if (S.length > 12) S.shift(); }
  // ------------------------------------------------------------------ one group
  /** who stands at which place: one figure per person, two for a pair; f = women, y = up to 25, o = from 55 on */
  cast(r, n, P) {
    const D = DO[r.do] || DO.chat, w = r.who || {}, F = w.f ?? .5, Y = w.y ?? .3, O = w.o ?? .12, body = () => { const a = R(); return (R() < F ? 'f' : 'm')+(a < Y ? 0 : a < Y+O ? 2 : 1); }, held = new Set(D.L.flatMap(l => (l[2] || []).map(h => h[1]))), has = (r.has || []).map(s => s.split('/')).filter(h => !held.has(h[1])), me = [r.he, r.en], hab = 'pu_'+(r.do in DO ? r.do : 'chat'), say = r.say ? 'pu_'+r.say : null, C = [], twos = r.form === 'pairs', mat = r.mat, d = mat ? 1.45 : /idle|sway|sit|lie/.test(D.base) ? 1.25 : 1.0;
    const f = (FORM[r.form] || (twos ? FORM.grid : FORM.cluster))(twos ? Math.max(1, Math.round(n/2)) : n, twos ? r.seat ? 2.5 : 2.0 : r.seat ? Math.max(d, 1.1) : d), carry = () => has.length && R() < .7 ? has : null, own = k => ({ kip:R() < (w.k ?? .02), ...(D.base === 'lie' || k ? { mute:R() < .5 } : null) }), id = i => 'pu'+i;
    // what stands on the ground belongs to whoever leads; without a leader to the first one. In a circle it stands in the middle; whatever is far away stands by itself
    const lead = r.lead && LEADS[r.lead], [lu, lv, lt] = f.lead, mid = r.form === 'circle' ? f.r : 0, mine = [], far = []; for (const [k, u, v, a = 0, h = 0] of r.set || []) if (!twos || !r.seat) (Math.abs(u) > 1.15 ? far : mine).push([k, u, v+mid, a, h]); const ext = L => [Math.max(.42, ...L.map(q => Math.abs(q[1])+.28)), Math.max(.42, ...L.map(q => Math.abs(q[2])+.28))];
    if (lead) { const [hx, hz] = mid ? [.42, .42] : ext(mine); C.push({ id:'pu_lead', lead:true, name:[lead.he, lead.en], at:[lu, lv, lt, hx, hz], say:'pl_'+r.lead, set:mine.length ? mine : undefined, sync:undefined, who:[[lead.who, 0, 0, 0, 'pu_'+(lead.do in DO ? lead.do : 'teach'), lead.has || null, { tint:lead.tint, hair:lead.hair, girth:lead.girth, kip:lead.kip }]] }); }
    f.L.forEach(([u, v, a], i) => {
      if (twos) { const q = r.seat ? .66 : .36, T = r.seat ? [[r.set?.[0]?.[0] === 'crate' ? 'crate' : 'table_round', 0, .1, 0, 0], ...(r.boards || r.set?.some(s => s[0] === 'backgammon') ? [[r.boards ? 'chessboard' : 'backgammon', 0, .1, PI/2, .715]] : []), [r.seat, -q, .1, PI/2, 0], [r.seat, q, .1, -PI/2, 0]] : undefined, turn = r.seat ? (R()-.5)*.5 : (i*2.1)%1.2-.6, odd = !r.seat && R() < .16; const b = body(), c = odd || r.seat ? body() : (b[0] === 'f' ? 'm' : 'f')+b[1]; C.push({ id:id(i), name:me, at:[u, v, turn, r.seat ? 1.0 : .7, .55], say, set:T, who:[[b, -q, .1, PI/2, hab, carry(), own()], [c, q, .1, -PI/2, hab, carry(), own(1)]] }); return; }
      C.push({ id:id(i), name:me, at:[u, v, a+(R()-.5)*(D.sync ? .06 : .3), mat ? .36 : r.seat ? .34 : .24, mat ? .9 : r.seat ? .36 : .24], say, sync:D.sync, set:mat ? [[mat, 0, 0, 0, 0]] : r.seat ? [[r.seat, 0, .12, 0, 0]] : !lead && !i && mine.length ? mine : undefined, who:[[body(), 0, 0, 0, hab, carry(), own(i&1)]] });
    });
    if (r.guitar) C.push({ id:'pu_guitar', name:me, at:[lead ? .95 : 0, lv-.1, PI-.3, .4, .4], say, who:[[body(), 0, 0, 0, 'pu_guitar', null, {}]] }); if (r.drums) for (let i = 0; i < r.drums; i++) C.push({ id:'pu_drum'+i, name:me, at:[(i&1 ? -1 : 1)*(.95+i*.3), lv+.1, PI, .36, .36], say, who:[['m1', 0, 0, 0, 'pu_drums', null, {}]] });
    for (const q of far) C.push({ id:'pu_thing'+C.length, name:me, at:[lu-q[1], lv-q[2]+mid, PI, .45, .4], set:[[q[0], 0, 0, q[3], q[4]]], alone:true, who:[] }); return C;
  }
  /** a row at a place -> what g.rally.small.put understands */
  make(r, P, n, now) {
    const w = r.who || {}, me = this, lead = r.lead && LEADS[r.lead], wall = !!P.door, line = r.form === 'line', say = r.say ? 'pu_'+r.say : 'pu_any'; let { x, z, yaw } = P; if (wall) { const D = P.door; if (line) { x = D.x+D.ux*P.side*.2+D.nx*Math.min(1.0, P.r); z = D.z+D.uz*P.side*.2+D.nz*Math.min(1.0, P.r); yaw = D.yaw+(P.side > 0 ? PI : 0); /* the queue runs along the wall, away from the door */ } }
    return { type:'pulse', id:'pulse', soft:true, least:0, at:[x, z, yaw], n:0, shape:r.form === 'circle' ? 'circle' : r.form === 'line' || r.form === 'row' ? 'row' : 'arc', secs:1e6, now, signs:[], hold:0, fly:0, flyer:false, chants:[], camp:undefined, stay:/any|rain/.test(r.wx || ''), quiet:!!r.quiet,
      name:[r.he, r.en], leader:lead ? [lead.he, lead.en] : [r.he, r.en], member:[r.he, r.en], look:{ age:{ young:w.y ?? .3, old:w.o ?? .12 }, women:w.f ?? .5, kippa:w.k ?? .02, hat:.01, own:.86, shirts:FIT[r.fit] || FIT.warm },
      say, what:say, speech:lead ? 'pl_'+r.lead : say, come:'pu_come', bye:'pu_bye', end:lead ? 'pl_'+r.lead+'_end pu_end' : 'pu_end', acts:{ chat:4, speak:lead ? 3 : 0, meet:this.meets(r) ? 1.4 : 0 }, meet:this.meets(r) || [], cast:this.cast(r, n, P), deeds:S => me.deeds(S, r) };
  }
  meets(r) { const L = this.talks?.[r.meet]; return L?.length ? L : null; }
  /** puts a row there; null when there is no room */
  start(r, P, o = {}) {
    const g = this.g, all = g.rally?.small; if (!all) return null; const k = g.R.preset, top = MANY[k] || 14, [a, b] = Array.isArray(r.n) ? r.n : [r.n, r.n], n = Math.round(clamp(a+R()*(b-a), 3, Math.max(top, 3))*(P.r < 2.4 ? .8 : 1)), now = o.now ?? (r.mat || r.seat || r.set || R() < .72), s = all.put(this.make(r, P, Math.max(n, 3), !!now)); if (!s) return null;
    const q = { r, s, P, x:s.x, z:s.z, n, t:0, end:o.secs ?? 200+R()*220, pets:[], loop:null, hi:false, left:o.left }; if (r.pin) this.pin(q, r, P); this.L.push(q); this.last.set(r.id, g.time); this.fields.push(r.f); if (this.fields.length > 6) this.fields.shift(); this.log.push([r.id, P.kinds.join('+'), Math.round(s.x), Math.round(s.z), +(g.sky.hours).toFixed(1), g.life?.day]); return q;
  }
  /** for tests and for the phone: this row near the player, at any hour */
  show(id, o = {}) { this.shown = true; const r = ROW[id]; if (!r) return null; for (let i = 0; i < (o.tries ?? 400); i++) { this.scan(); const P = this.spots.find(P => (o.anywhere || this.fits(r, P)) && !P.used); if (!P) continue; P.used = true; const q = this.start(r, P, { now:true, ...o }); if (q) return q; } return null; }
  /** which row begins next, and where: hours, weekday, weather, kind of place, not the same again, another field than before */
  choose() {
    const T = this.g.time, Q = []; let all = 0; for (const r of ROWS) { if (!LIVE.has(r.id) || this.only && !this.only.has(r.id)) continue; const h = this.due(r); if (h < .7) continue; const l = this.last.get(r.id); if (l !== undefined && T-l < 900) continue; for (const P of this.spots) { if (P.used || !this.fits(r, P)) continue; const w = (r.w ?? 3)*(this.fields.includes(r.f) ? .3 : 1)*(l !== undefined ? .4 : 1)*(r.dates ? 1.5 : 1)/(1+.25*(r.at.split(' ').indexOf(P.kinds.find(k => r.at.includes(k))))); all += w; Q.push([w, r, P, h]); } }
    let u = R()*all; for (const q of Q) if ((u -= q[0]) <= 0) return q; return null;
  }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    if (!LIVE.size && !this.shown) return; /* asleep: nothing of this has a place in the streets yet */ this.play.update(); if (!(dt > 0) || !this.g.started) return; for (let i = this.L.length-1; i >= 0; i--) this.tend(this.L[i], dt, i); if ((this.t -= dt) > 0) return; this.t = .45; const g = this.g, p = g.player.pos, day = g.life?.day ?? 4;
    if (!this.ready) { const T = g.things; if (T?.items) { gear(T, OWN); this.ready = true; } } if (this.S.d !== day) { if (day === 0 && this.S.d === 6) this.S.w ^= 1; this.S.d = day; this.save(); } const vx = p.x-(this.px ?? p.x), vz = p.z-(this.pz ?? p.z), v = Math.hypot(vx, vz); this.px = p.x; this.pz = p.z; if (v > .3 && v < 30) { this.dir[0] = vx/v; this.dir[1] = vz/v; }
    if (!this.on || g.state !== 'play' || g.missions?.run || g.player.indoors || !g.rally?.small || !this.stage || g.quarters?.busy) return; this.scan(); let near = 0; for (const q of this.L) if (dist2(q.x, q.z, p.x, p.z) < AROUND*AROUND) near++; if (near >= (WANT[g.R.preset] || 2) || (this.rest = (this.rest ?? 2)-.45) > 0) return;
    const c = this.choose(); if (!c) return; const [, r, P, h] = c; if (this.stage.seen(P.x, g.city.T(P.x, P.z), P.z, 95)) return; P.used = true; if (g.rally.small.near(P.x, P.z, 27)) return; const q = this.start(r, P, { left:h }); this.rest = q ? 5+R()*9 : 1;
  }
  /** a group while it is there */
  tend(q, dt, i) {
    const g = this.g, s = q.s, p = g.player.pos, S = s.live, d = Math.sqrt(dist2(q.x, q.z, p.x, p.z)); q.t += dt; q.d = d; if (s.phase === 'over') { this.drop(q); this.L.splice(i, 1); return; }
    if (d > GONE && !this.play.on) { s.clear(); return; } const C = S?.on ? S.crowd : null; if (C && !q.up) { q.up = true; q.got = S.cast.L.reduce((n, F) => n+F.ids.length, 0); this.awake(q, S); if (q.got < Math.min(3, q.n)) { this.bad++; s.clear(); return; } } if (!C && q.up) { q.up = false; this.drop(q); }
    if (/come|stand/.test(s.phase) && (q.t > q.end && d > 26 || this.due(q.r) < 0 && q.left !== undefined && q.t > 60) && this.play.q !== q) s.end(); if (s.phase === 'pack' || s.phase === 'go') this.pack(q, S, dt); if (C && q.loop) { const v = d < 62 && s.phase !== 'go' ? 1 : 0; if (v !== q.lv) { q.lv = v; q.loop.vol(v ? q.lw : 0, .4); } }
    if (C && !q.hi && d < 9 && s.phase === 'stand' && this.S.known[q.r.id] && !g.player.car) { q.hi = true; if (S.first >= 0) S.voice(S.first, 'pu_again'); }
  }
  /** they are there for real now: music, dogs, cats */
  awake(q, S) {
    if (q.r.pin && !q.pins) this.pin(q, q.r, q.P); const g = this.g, r = q.r, n = r.snd ? SND[r.snd] : r.drums ? SND.drums : null, C = S.crowd, L = g.life?.pets; if (n && !q.loop) { const [x, z] = S.P(0, 1.2); q.lw = n[1]; q.lv = 1; q.loop = g.sound.loop(n[0], { x, y:g.city.T(x, z)+1.1, z, vol:n[1], rate:n[2], ref:5 }); } if (!L?.up) return;
    const who = S.cast.all.filter(H => !H.F.d.alone); if (r.dogs) for (let i = 0; i < Math.min(r.dogs, L.cap.dog, who.length); i++) { const a = who[(i*2+1)%who.length].a, own = { get x() { return C.px(a); }, get z() { return C.pz(a); }, get yaw() { return C.F[a*FS+3] ?? 0; }, get y() { return C.F[a*FS+1] ?? S.y; }, get gone() { return !S.on || C.st[a] === undefined; }, alive:true, state:'crowd', dog:null }; const w = L.put('dog', own.x+.5, own.z+.3, { owner:own, yaw:R()*TAU, y:own.y }); own.dog = w; w.keep = true; w.trust = .7; q.pets.push(w); }
    if (r.cats) for (let i = 0; i < Math.min(r.cats, 3); i++) { const [x, z] = S.P((i-1)*.7, .9+R()*.5); const w = L.put('cat', x, z, { yaw:R()*TAU, st:'sit' }); w.keep = true; w.trust = .75; q.pets.push(w); }
  }
  /** mats are rolled up, chairs folded, one thing after the other; the last ones carry them away */
  pack(q, S, dt) { if (!S?.on || (q.pk = (q.pk ?? 2.5)-dt) > 0) return; q.pk = .8+R()*.7; q.loop?.vol(0, .6); const L = S.cast.L.filter(F => F.put?.length); if (!L.length) return; const F = any(L), a = F.ids[0]; F.put.pop(); if (F.put.length && F.d.set?.length > 2) F.put.pop(); if (a !== undefined) { const p = S.crowd.up[a] && S.crowd.full.find(p => p.crowd === a); if (p && !p.gone) this.g.life?.move(p, 'pickup'); } }
  /** sheets on the wall beside the door: the wall is looked for */
  pin(q, r, P) { const g = this.g, D = P.door, L = []; if (!D || !g.lying?.pin) return; r.pin.forEach(([k, u, h, w, both], i) => { const o = (both ? -1 : 1)*P.side*-u, X = D.x+D.ux*o+D.nx*1.6, Z = D.z+D.uz*o+D.nz*1.6, y = g.city.T(X, Z)+.14+h, d = g.phys.cast(X, y, Z, -D.nx, 0, -D.nz, 3.2); if (!(d < 3)) return; const K = g.lying.pin(k, X-D.nx*(d-.012), y, Z-D.nz*(d-.012), Math.atan2(D.nx, D.nz)+(i%2 ? .05 : -.04), w); if (K) L.push(K); }); q.pins = L; }
  drop(q) { if (q.pins) { this.g.lying.unpin(q.pins); q.pins = null; } q.loop?.stop(.4); q.loop = null; for (const a of q.pets) if (!a.gone) { a.keep = false; a.owner = null; if (a.d2 > 30*30) this.g.life?.pets?.drop(a); } q.pets.length = 0; if (this.play.q === q) this.play.end(-1); }
  // ------------------------------------------------------------------ joining
  /** what the wheel offers with one of them */
  deeds(S, r) {
    const me = this, on = () => S.on && S.q.phase === 'stand', L = [], put = (id, [he, en], best, kind, k, run, ok) => L.push({ id:'pulse_'+id, he, en, best, kind, k, if:() => on() && (!ok || ok()), run });
    if (r.act) put('join', [r.act.he, r.act.en], 93, 'help', .2, (E, t) => me.join(S, r, t.o), () => me.play.free && S.act !== 'meet'); put('ask', UI.ask, 77, 'ask', .1, (E, t) => { S.voice(t.o.crowd, r.lead && S.first === t.o.crowd ? 'pl_'+r.lead : 'pu_'+(r.say || 'any')); E.like(t.o, .06); return 1.2; });
    const M = this.meets(r)?.filter(m => m.me); if (M?.length) put('argue', UI.argue, 72, 'talk', .3, (E, t) => { const m = any(M); S.act = 'meet'; S.wait = 60; S.talk(m.L, 'me', t.o, () => { S.wait = 1; E.like(t.o, .1); }); return 2; }, () => S.act !== 'meet' && S.act !== 'speak'); return L;
  }
  join(S, r, p) {
    const A = r.act, D = DO[r.do], q = this.L.find(q => q.s === S.q), clip = A.g === 'say' ? null : D?.L?.[0]?.[0], ok = this.play.run(A.g, { q:A.q, title:{ he:A.he, en:A.en }, bpm:BPM[r.snd] || (r.drums ? BPM.drums : 104), clip, at:p }, (v, said) => { this.play.q = null; this.done(S, q, r, p, v, said); }); if (!ok) return 0; if (this.play.on) this.play.q = q; const a = S.first; if (a >= 0 && a !== p.crowd) S.person(a)?.lookAt?.(this.g.player.pos.x, 0, this.g.player.pos.z, 8); return .4;
  }
  /** how it went: what the others say, what comes of it, and that they know one from now on */
  done(S, q, r, p, v, said) {
    if (v < 0) return; const g = this.g, L = g.life, A = r.act, good = v > .68, mid = v > .38, K = this.S.known, first = !K[r.id], say = (a, k, s) => g.after(s, () => { if (S.on && a !== undefined) S.voice(a, k); }), a = p && !p.gone ? p.crowd : S.first, o = S.cast.all.map(H => H.a).filter(b => b !== a), P = g.player.pos;
    /* the hero says only the answer the player has chosen, and only if it is speech (in quotes), not a deed; the text of the row quotes the best answer, so whoever chose another one reads another text */
    const speech = s => /^"([^"]+)"/.exec(s || '')?.[1], he = said && speech(said[0]), top = A.g !== 'say' || v > Math.max(...(SAY[A.q] || [0, [0, 0, 1]]).slice(1).map(a => a[2]))-.001; if (he) L.say('player', [he, speech(said[1]) || said[1]]); const w = he ? 1.7 : .2; say(a, good ? 'pu_good' : mid ? 'pu_ok' : 'pu_bad', w); if (o.length) say(any(o), good ? 'pu_good' : mid ? 'pu_ok' : 'pu_bad', w+3.2);
    g.after(w+.4, () => { g.hud?.toast(t(good && top ? { he:A.win[0], en:A.win[1] } : any(mid ? PLAY.ok : PLAY.fail)), 5600); g.sound.play(good ? 'music_success' : 'ui_notify', { vol:good ? .35 : .3 }); if (good && S.on) g.sound.play(any(['clap_group_1','clap_group_2']), { x:P.x, y:P.y+1.4, z:P.z, vol:.5, ref:6 }); });
    L.event(good ? A.ev || 'applause' : mid ? 'talk' : 'laugh', P.x, P.z, { who:'player', to:p && !p.gone ? p : null, k:good ? .3 : .16, r:12, tags:'pulse '+r.f }); if (p && !p.gone) L.like(p, good ? .32 : mid ? .14 : .05); if (good && A.give) g.after(w+1.2, () => { const th = L.thing(A.give); if (th && p && !p.gone) { L.move(p, 'give', { arms:1 }); L.hands.take(L.me, th); } });
    const k = K[r.id] ||= { n:0, best:0 }; k.n++; k.best = Math.max(k.best, +v.toFixed(2)); k.d = L.day; this.save(); g.emit('pulse', { row:r, v, good, first, x:P.x, z:P.z });
  }
}
