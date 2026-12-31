// What the player does in the rooms: take goods from a shelf, pay or walk out without paying, order at a counter, sit down, use whatever stands there. E = the first thing, 1 2 3 = the others.
// Offers come from the places a kind puts down (kinds.js) and the lists in data/rooms.js. inside.js asks offer(), strip() and use(); acts() is the same for the engine of actions.
import { lang } from '../../core/i18n.js';
import { GOODS, DO, TEXTS as X, SAY, MUTE } from '../../../data/rooms.js';
import { hash } from '../../core/util.js';
import { PURSE } from '../../../data/mall.js';
import { DESK } from '../../../data/desk.js';
import { lines } from './folk.js';
import { into } from './plan.js';
const any = L => L[Math.random()*L.length|0], tr = o => o[lang() === 'en' ? 'en' : 'he'], nis = v => v ? `₪${Number.isInteger(v) ? v : v.toFixed(2)}` : tr(X.free), clock = h => `${Math.floor(h%24)}:${h%1 ? '30' : '00'}`, cents = v => Math.round(v*100)/100;
const COLOURS = [[.78,.77,.73,1],[.10,.16,.30,1],[.42,.08,.08,1],[.09,.22,.14,1],[.62,.42,.10,1],[.07,.07,.08,1],[.30,.44,.50,1],[.52,.20,.34,1]];
/** what some deeds do beyond motion and words: (A, R, s, D) */
const FX = {
  /** the tenth man: whoever stands rises and falls with the prayer, the gabbai thanks */
  minyan(A, R) { A.g.after(1.2, () => { if (!R.up) return; for (const p of R.home?.list || []) if (!p.job && p.alive && !p.rag && p.state === 'stay' && !p.at?.sit) p.act(Math.random() < .7 ? 'pray_sway' : 'pray_bow', { fade:.5 }); }); A.g.after(9, () => A.answer(R.keeper, R, SAY.synagogue.tenth)); },
  parcel(A, R) { if (Math.random() < .3) A.g.after(8, () => { A.me.money = A.cash+100; A.g.sound.play('coins', { vol:.5 }); A.toast({ he:'בתוך החבילה: 100 ₪ מסבתא מזל, ופתק: ״לאכול משהו״.', en:'In the parcel: ₪100 from Savta Mazal and a note: eat something.' }); }); },
  dress(A) { A.i = ((A.i ?? Math.floor(Math.random()*8))+1)%COLOURS.length; const k = A.me.hero.k; if (!A.tried) A.old = k.tint || null; k.tint = A.tried = COLOURS[A.i]; },
  lotto(A) { const u = Math.random(), v = u < .68 ? 0 : u < .9 ? 10 : u < .985 ? 50 : u < .999 ? 500 : 10000; A.g.after(1.9, () => { A.me.money = A.cash+v; A.g.sound.play(v ? 'coins' : 'ui_back', { vol:.6 }); A.toast(v > 400 ? { he:`זכית! ₪${v}. לא לספר לאף אחד.`, en:`You won ₪${v}. Tell nobody.` } : v ? { he:`זכית ב־₪${v}. עוד כרטיס? לא. לא.`, en:`You won ₪${v}. Another one? No. No.` } : { he:'שלושה לימונים כמעט זהים. כמעט.', en:'Three almost identical lemons. Almost.' }); }); },
  coffee(A) { A.g.after(1.5, () => A.g.inside.take({ how:'drink', hold:'cup', hp:10 })); }, can(A) { A.g.after(1.5, () => A.g.inside.take({ how:'drink', hold:'can', hp:8 })); },
  cash(A, R) { A.g.after(2, () => { A.me.money = cents(A.cash+200-6.9); A.toast({ he:'200 ₪, ועמלה של 6.90 על ההתרגשות.', en:'₪200, and a fee of 6.90 for the excitement.' }); }); if (R.keeper) A.hand(R); },
  loan(A) { const ok = !A.owed && Math.random() < .5; A.g.after(3.6, () => { if (ok) { A.owed = true; A.me.money = A.cash+1000; A.g.sound.play('cash_register', { vol:.6 }); } A.toast(ok ? { he:'אושר: 1,000 ₪. ההחזר: 1,480. ה״תודה״ חינם.', en:'Approved: ₪1,000. To pay back: 1,480. The "thank you" is free.' } : { he:'המחשב חשב. המחשב צחק.', en:'The computer thought about it. The computer laughed.' }); }); },
  yoghurt(A, R, s, D) { A.g.after(1.2, () => A.g.inside.take({ how:'eat', hold:'cup', hp:6 })); A.crime(R, D); const p = A.near(R, 9); if (p) A.g.after(4.5, () => A.answer(p, R, SAY.floor.yoghurt, 12)); },
  outage(A, R, s, D) { A.g.after(1, () => { if (!R.up) return; R.dark = A.g.time+9; A.g.sound.play('gasp_crowd_1', { vol:.35 }); for (const p of R.home?.list || []) if (p.alive && !p.rag && p.state === 'post' && Math.random() < .7) { p.swap = A.g.people.time+8; p.act(p.post.seat ? 'sit_look' : 'g_what', { fade:.3 }); } const p = A.near(R, 14); if (p) A.say(p, SAY.floor.outage, 'self'); A.crime(R, D); }); },
  meeting(A, R) { const p = A.near(R, 3.2); if (p) A.g.after(2.6, () => A.answer(p, R, SAY.floor.meeting, 4)); },
  alarm(A, R, s, D) { A.g.sound.play('hit_glass_1', { vol:.5 }); for (let i = 0; i < 9; i++) A.g.after(.4+i*.9, () => { if (R.up) A.g.sound.play('car_alarm_loop_1', { vol:.22, dur:.45 }); }); A.g.after(.9, () => { if (!R.up) return; const P = A.me; for (const p of R.home?.list || []) if (p.alive && !p.rag && !p.foe) A.g.people.flee(p, { x:P.x, z:P.z }, 9); const p = A.near(R, 14); if (p) A.say(p, SAY.floor.alarm, 'self'); A.crime(R, D, 'fire_alarm'); }); },
  boss(A, R) { const p = A.near(R, 8); if (p) A.g.after(2.4, () => A.answer(p, R, SAY.floor.boss, 9)); },
  strum(A) { [[196,247,294,392],[262,330,392,523],[294,370,440,587],[196,247,294,392]].forEach((N, b) => { for (const k of [0, 1]) N.forEach((f, i) => A.g.after(.5+(b*2+k)*.95+i*.035, () => A.now && A.pluck(f, .5))); }); },
  keys(A) { [330,294,330,294,330,247,294,262,220,262,330,220].forEach((f, i) => A.g.after(.5+i*.42, () => A.now && A.pluck(f, .5))); },
};
/** deeds of lobbies and lifts that are more than a motion and a sentence: [when it is offered, what happens] */
const OWN = {
  call:[(A, R) => R.lift && !R.lift.want && !R.lift.due && !A.Q.lifts.ride && !R.lift.at, (A, R) => { A.me.hero.an.play('use', { fade:.12, next:'loco' }); A.Q.lifts.call(R); }],
  floors:[(A, R) => R.lift?.at && !A.Q.lifts.ride && !A.g.life?.reach_?.q, (A, R) => { A.me.hero.an.play('use', { fade:.12, next:'loco' }); A.Q.lifts.choose(R); }],
  gate:[(A, R) => !A.g.life?.reach_?.q, (A, R) => A.Q.lifts.gate(R)], reception:[(A, R) => !A.g.life?.reach_?.q, (A, R) => A.Q.lifts.reception(R)],
  hop:[(A, R, s) => { const l = R.m.lanes?.[s.lane], a = l && into(R.p, A.me.x, R.y, A.me.z); return l && !l.want && a[2] > l.z+.3 && !(A.Q.lifts.cards.get(R.B.id) > A.g.time); }, (A, R, s) => A.Q.lifts.hop(R, s)],
};
export class Acts {
  constructor(Q) { this.Q = Q; this.g = Q.g; this.basket = []; this.of = null; this.now = null; this.last = null; this.busy = 0; }
  get me() { return this.g.player; }
  get cash() { return this.me.money ?? PURSE; }
  say(p, L, how) { if (p && !p.gone && p.alive && !p.rag) this.Q.folk.say(p, L, 3, how); }
  /** an answer that comes a moment later is only said when the player still stands there, and with the face turned to them */
  answer(p, R, L, far = 4.5) { const P = this.me; if (!p || p.gone || !p.alive || p.rag || this.Q.at !== R || (p.x-P.x)**2+(p.z-P.z)**2 > far*far) return false; p.lookAt?.(P.x, P.y+1.6, P.z, 1); this.say(p, L); return true; }
  /** somebody of the house near the player */
  near(R, far = 6) { let b = null, d = far*far; for (const p of R.home?.list || []) if (p.alive && !p.rag && p.job) { const e = (p.x-this.me.x)**2+(p.z-this.me.z)**2; if (e < d) { d = e; b = p; } } return b; }
  /** a deed that somebody in the room would call a crime */
  crime(R, D, kind = 'theft') { if (D.crime) this.event(kind, R, D.crime, tr(D), this.near(R, 12), ['law']); }
  toast(o, ms) { this.g.hud.toast(typeof o === 'string' ? o : tr(o), ms); }
  sum() { let s = 0; for (const G of this.basket) s += G.nis; return cents(s*(this.of?.deal || 1)); }
  // ------------------------------------------------------------------ what is offered
  /** see(x, y, z, r, k, o, text) of inside.js chooses the nearest one in front of the player */
  offer(see) {
    if (this.now) return; const Q = this.Q, R = Q.at; if (!R) { for (const q of Q.list) if (!q.open) { const d = q.at(q.gate(0), .5); see(d[0], this.me.y, d[2], 1.5, 'room', q.shutSpot ||= { shut:q }, this.shut(q)); } this.mute(see); return; }
    for (const s of R.m.spots) { const L = this.list(R, s); if (!L.length) continue; const q = s.w ||= R.at(s.x, -s.z); see(q[0], R.y, q[2], s.r || 1.05, 'room', s, L[0].text); }
    for (const tb of R.tables) for (const s of tb.seats) if (!s.occ) see(s.x, R.y, s.z, .85, 'sit', s, tr(DO.sit)); for (const s of R.bar) if (!s.occ) see(s.x, R.y, s.z, .85, 'sit', s, tr(DO.stool));
  }
  /** a front without a room behind it is never silent: a note, a shutter, a sentence */
  mute(see) {
    const P = this.me, G = P.car ? null : this.g.buildings.gateAt(P.x, P.z, 1.9); if (!G || G.room || !/^shop_|^door_office/.test(G.o.name)) return; const q = G.mute ||= (() => { const u = G.f.units?.[G.f.unit[G.o.c]], L = MUTE[G.o.name === 'door_office' ? 'office' : u?.kind === 'rent' ? 'rent' : G.o.name === 'shop_shutter' ? 'shutter' : 'full']; return { mute:L[Math.floor(hash(G.n, 71)*L.length)] }; })(); if (this.Q.plan.list.length && this.Q.job?.R.p.holes.some(h => h.G === G)) return; see(G.x+G.nx*.4, P.y, G.z+G.nz*.4, 1.3, 'room', q, tr(X.knock));
  }
  /** everything that can be done at a place: [{ id, he, en, text, do }] */
  list(R, s) {
    const L = [], add = (id, o, f, more = '') => L.push({ id, he:o.he+more, en:o.en+more, text:tr(o)+more, do:f }), G = s.of && GOODS[s.of], n = G && (R.pick[s.of] ??= Math.floor(R.m.w*97%G.length)), k = R.keeper && R.keeper.state === 'post' && R.keeper.alive ? R.keeper : null, next = () => { if (G.length > 1) add('other', X.other, () => { R.pick[s.of] = n+1; this.g.sound.play('ui_click', { vol:.35 }); }); };
    if (s.do && OWN[s.do]) { if (OWN[s.do][0](this, R, s)) add(s.do, DESK[s.do], () => OWN[s.do][1](this, R, s)); if (s.name === 'till' && k) add('hello', DO.hello, () => this.talk(R)); return L; }
    if (s.name === 'kiosk') { if (G && !R.order) { const q = G[n%G.length]; add('order', { he:X.column.he+q.he, en:X.column.en+q.en }, () => this.order(R, q), ` · ${nis(q.nis)}`); next(); } return L; }
    if (s.name === 'till' && R.order?.ready) add('fetch', { he:X.fetch.he+R.order.no, en:X.fetch.en+R.order.no }, () => this.fetch(R));
    if (s.name === 'till') { if (this.basket.length && this.of === R) { add('pay', X.pay, () => this.pay(R), ` · ${nis(this.sum())}`); if (!R.asked) add('deal', X.deal, () => this.deal(R)); add('back', X.back, () => { this.basket.length = 0; this.g.sound.play('plastic_drop_1', { vol:.4 }); }); } else if (k) { if (G) { const q = G[n%G.length]; add('buy', { he:X.buy.he+q.he, en:X.buy.en+q.en }, () => this.buy(R, q), ` · ${nis(cents(q.nis*(R.deal || 1)))}`); next(); } if (!R.asked && G) add('deal', X.deal, () => this.deal(R)); else add('hello', DO.hello, () => this.talk(R)); } return L; }
    if (s.do) { const D = s.deed || DO[s.do] || DESK[s.do]; if (D && !(s.occ && D.sit)) add(s.do, D, () => this.start(R, s, D), D.nis ? ` · ${nis(D.nis)}` : ''); }
    if (s.name === 'look' && G) { const q = G[n%G.length]; add('take', { he:X.take.he+q.he, en:X.take.en+q.en }, () => this.take(R, q), ` · ${nis(q.nis)}`); next(); } return L;
  }
  /** the strip on the screen; the same object as long as nothing changes */
  strip(o) { if (o.mute) return o.s ||= [['E', tr(X.knock)]]; const R = this.Q.at; if (!R || o.shut) return null; const L = this.list(R, o), key = L.map(q => q.text).join('|'); if (this.last?.key === key) return this.last.strip; return (this.last = { key, strip:L.slice(0, 4).map((q, i) => [i ? String(i) : 'E', q.text]) }).strip; }
  /** 'closed, opens tomorrow at 8:00' */
  shut(R) { const h = Math.floor(this.g.sky.hours); if (R.shutH === h && R.shutL === lang()) return R.shutS; const q = this.Q.again(R.e), d = X.days[q.day]; R.shutH = h; R.shutL = lang(); return R.shutS = (q.d ? q.d === 1 ? tr(X.tomorrow) : tr(X.later).replace('%', d[lang() === 'en' ? 1 : 0]) : tr(X.shut))+clock(q.h); }
  acts() { const A = this.g.inside?.at, R = this.Q.at; return A?.k === 'room' && R && !A.o.shut && !A.o.mute ? this.list(R, A.o) : []; }
  use(o, i = 0) { const T = this.g.time, R = this.Q.at; if (this.busy > T) return true; this.busy = T+.25; if (o.mute) { this.busy = T+1.2; for (const t of [0, .16, .34]) this.g.after(t, () => this.g.sound.play('hit_glass_1', { vol:.16 })); this.toast(o.mute, 4800); return true; } if (o.shut) { this.g.sound.play('hit_glass_1', { vol:.25 }); this.toast(this.shut(o.shut)); return true; } if (!R) return false; const A = this.list(R, o)[i]; if (!A) return false; A.do(); this.g.inside.t = 0; return true; }
  // ------------------------------------------------------------------ buying
  event(kind, R, k, what, to = R.keeper, tags = []) { this.g.emit('event', { kind, x:this.me.x, z:this.me.z, k, who:'player', to:to || null, what, tags:['room', R.kind, ...tags], r:7 }); }
  take(R, G) { if (this.of !== R) { this.basket.length = 0; this.of = R; } if (this.basket.length >= 8) { this.toast(X.full); return; } this.basket.push(G); this.me.hero.an.play('use', { fade:.12, next:'loco' }); this.g.sound.play(any(['pickup_1','cardboard_1','plastic_drop_1']), { vol:.4 }); this.toast(`${tr(X.basket)}: ${tr(G)}${this.basket.length > 1 ? ` (${this.basket.length})` : ''} · ${nis(this.sum())}`, 2200); }
  face(p) { this.me.yaw = Math.atan2(p.x-this.me.x, p.z-this.me.z); }
  hand(R, text = 'sell') { const p = R.keeper; if (!p || p.gone) return; const T = this.g.people.time; p.with = T+5; p.swap = T+3; p.home?.hand(p); this.g.after(.6, () => this.say(p, lines(R.kind, text))); }
  poor(R, v) { if (this.cash >= v) return false; if (R.keeper) this.say(R.keeper, SAY.any.poor, 'must'); else this.toast(X.poor); return true; }
  pay(R) {
    const v = this.sum(), P = this.me; if (this.poor(R, v)) return; P.money = cents(this.cash-v); let hp = 0; const fix = this.basket.filter(G => G.fix); for (const G of this.basket) hp += G.hp || 0; const names = this.basket.map(tr); if (R.keeper) this.face(R.keeper); P.hero.an.play('use', { fade:.15, next:'loco' }); this.g.sound.play('cash_register', { vol:.6 }); this.hand(R); this.g.after(.6, () => { this.g.inside.take({ how:'bag' }); P.health = Math.min(100, P.health+Math.min(40, hp)); for (const G of fix) this.g.combat?.injury.bought(G); }); this.event('buy', R, .1, names[0]); this.toast(`${tr(X.bag)}: ${names.slice(0, 3).join(', ')}${names.length > 3 ? '...' : ''}`); this.dress(this.basket); this.basket.length = 0;
  }
  buy(R, G) { const v = cents(G.nis*(R.deal || 1)), P = this.me; if (this.poor(R, v)) return; this.busy = this.g.time+1; P.money = cents(this.cash-v); if (R.keeper) this.face(R.keeper); P.hero.an.play('use', { fade:.15, next:'loco' }); this.g.sound.play(G.snd || (v ? 'cash_register' : 'pickup_1'), { vol:.6 }); this.hand(R); this.g.after(.7, () => { this.g.inside.take(G); if (G.how === 'bag' && G.hp) P.health = Math.min(100, P.health+G.hp); if (G.fix) this.g.combat?.injury.bought(G); if (G.drunk) this.g.eat?.drink?.(G.drunk); }); this.event('buy', R, .1, tr(G)); this.dress([G]); }
  /** ordered and paid at a column with a screen; the number comes up at the counter a little later */
  order(R, G) { const P = this.me, g = this.g; if (this.poor(R, G.nis)) return; const o = R.order = { G, no:30+Math.floor(Math.random()*60), ready:false }, no = q => ({ he:q.he.replace('%', o.no), en:q.en.replace('%', o.no) }); P.money = cents(this.cash-G.nis); P.hero.an.play('use', { fade:.15, next:'loco' }); g.sound.play('ui_notify', { vol:.4 }); this.toast(no(X.wait)); g.after(6+Math.random()*6, () => { o.ready = true; if (!R.up || this.Q.at !== R) return; g.sound.play('elevator_ding', { vol:.35 }); this.toast(no(X.called)); }); this.event('buy', R, .1, tr(G)); }
  fetch(R) { const G = R.order.G, P = this.me; R.order = null; this.busy = this.g.time+1; if (R.keeper) this.face(R.keeper); P.hero.an.play('use', { fade:.15, next:'loco' }); this.hand(R); this.g.after(.6, () => { this.g.inside.take(G); if (G.how === 'bag' && G.hp) P.health = Math.min(100, P.health+G.hp); }); }
  deal(R) { R.asked = true; const ok = Math.random() < .4, p = R.keeper; this.me.hero.an.play('talk_neutral_1', { fade:.2, next:'loco' }); if (p) { p.with = this.g.people.time+6; this.g.after(.8, () => { if (ok) R.deal = .9; this.say(p, ok ? SAY.any.deal : SAY.any.nodeal); }); } this.event('ask', R, .1, tr(X.deal)); }
  talk(R) { const p = R.keeper; if (!p) return; this.face(p); p.with = this.g.people.time+6; this.busy = this.g.time+1.5; this.me.hero.an.play('talk_neutral_1', { fade:.2, next:'loco' }); this.g.after(.9, () => this.answer(p, R, lines(R.kind, Math.random() < .5 ? 'hi' : 'idle'))); this.event('talk', R, .05, ''); }
  /** what was tried on stays on once it is paid */
  dress(L) { if (this.tried && L.some(G => GOODS.clothes.includes(G) || GOODS.sport.includes(G))) this.tried = null; }
  // ------------------------------------------------------------------ things that take a while
  start(R, s, D) {
    const g = this.g, P = this.me; if (D.nis && this.poor(R, D.nis)) return; if (D.nis) { P.money = cents(this.cash-D.nis); g.sound.play('coins', { vol:.5 }); } if (D.snd) g.sound.play(D.snd, { vol:.6, delay:.3 }); const q = R.at(s.x, -s.z), seat = { x:q[0], y:R.y, z:q[2], yaw:R.yaw+s.yaw+(s.turn || 0), top:R.y+(D.sit ? s.h || .47 : (s.up ?? D.up ?? 0)+.55) }; P.sitDown(seat); if (!D.sit) P.hero.an.play(D.clip || 'use', { fade:.3 }); s.occ = (s.occ || 0)+1; this.now = { R, s, D, seat, t:D.s ?? 1e9, d:0 }; const w = R.m.spots.find(q => q.serve && q.serve === s.id && q.p); if (w) { w.p.with = w.p.swap = g.people.time+(D.s || 5); if (!w.seat) w.p.act('work_mid', { fade:.3 }); } if (D.kind) this.event(D.kind, R, .15, tr(D)); FX[D.fx]?.(this, R, s, D); g.inside.at = null;
  }
  update(dt) {
    const g = this.g, P = this.me, N = this.now; if (N) { N.d += dt; if (P.sit?.s !== N.seat) this.end(false); else if (N.d > N.t) this.end(true); else if (N.d > 1.2 && !N.said && N.t > 1e8) this.tell(N); }
    const A = g.inside?.at, I = g.input; if (A?.k === 'room' && !g.life?.reach_?.w && !(g.missions?.run?.s?.k === 'beat')) for (let i = 1; i < 4; i++) if (I.press(`act${i}`)) this.use(A.o, i);
    if (this.basket.length && this.of) { const R = this.of, a = into(R.p, P.x, R.y, P.z); if (!R.up || a[2] > .35) this.steal(R); } if (this.tried && this.Q.at === null) { this.me.hero.k.tint = this.old; this.tried = null; }
  }
  tell(N) { N.said = true; if (N.D.say) this.toast(any(N.D.say)[lang() === 'en' ? 1 : 0], 5200); }
  end(done) { const N = this.now, P = this.me; this.now = null; N.s.occ = Math.max(0, (N.s.occ || 1)-1); if (done) { if (!N.said) this.tell(N); if (N.D.hp) P.health = Math.min(100, Math.max(5, P.health+N.D.hp)); if (P.sit?.s === N.seat) P.standUp(); } this.g.inside.t = 0; }
  // ------------------------------------------------------------------ without paying
  steal(R) {
    const g = this.g, L = this.basket.splice(0), v = L.reduce((s, G) => s+G.nis, 0), P = this.me, p = R.keeper; let hp = 0; for (const G of L) { hp += G.hp || 0; if (G.fix) g.combat?.injury.bought(G); } this.toast(X.stolen); g.inside.take({ how:'bag' }); P.health = Math.min(100, P.health+Math.min(40, hp)); this.event('theft', R, Math.min(.6, .25+v/800), tr(L[0]), p, ['law']); if (!p || !p.alive || p.rag) return; g.after(.4, () => { this.say(p, SAY.any.thief, 'loud'); if (p.home && p.state === 'post' && p.courage > .35 && R.up) p.home.chase(p, v); });
  }
  /** caught by the shop keeper: pay or quarrel */
  caught(p, v) { if (p.out) { this.Q.lifts.thrown(p, p.home.R); return; } const P = this.me; p.act('stop_hand', { once:true, fade:.15 }); if (this.cash >= v) { P.money = cents(this.cash-v); this.g.sound.play('coins', { vol:.6 }); this.say(p, SAY.any.caught); this.toast(`-${nis(v)}`); } else { this.say(p, SAY.any.thief, 'loud'); this.g.people.fight(p); } }
  /** a plucked string, made on the spot */
  pluck(f, soft) { const S = this.g.sound, C = S.ctx; if (!S.ready || !C) return; const n = Math.floor(C.sampleRate*1.4), b = C.createBuffer(1, n, C.sampleRate), d = b.getChannelData(0), p = Math.round(C.sampleRate/f); for (let i = 0; i < p; i++) d[i] = Math.random()*2-1; for (let i = p+1; i < n; i++) d[i] = (d[i-p]*soft+d[i-p-1]*(1-soft))*.997; const s = C.createBufferSource(), v = C.createGain(); s.buffer = b; v.gain.value = .16; s.connect(v).connect(S.bus?.sfx || S.master || C.destination); s.start(); }
}
