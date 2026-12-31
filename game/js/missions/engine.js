// The story system: what can be played now, who waits where, starting, winning, losing, trying again, saving, messages, money.
// main.js calls: early (keys, before the player), pre (physics step), update (last system), late (camera), hint, blips, done (after drawing).
import { t } from '../core/i18n.js';
import { clamp, dist2, dampAngle } from '../core/util.js';
import { TEXT } from '../../data/text.js';
import { MT } from '../../data/missions/text.js';
import { PLACES, SETS } from '../../data/missions/places.js';
import { CAST } from '../../data/missions/cast.js';
import { CHAPTER1, DRAFT } from '../../data/missions/chapter1.js';
import { CITY } from '../../data/missions/city.js';
import { JOBS } from '../../data/missions/jobs.js';
import { AFTER, CALL, LAST } from '../../data/missions/after.js';
import { LETTERS } from '../../data/home.js';
import { TWISTS } from '../../data/company.js';
import { TICKER } from '../../data/tv.js';
import { Save } from './save.js';
import { gender } from '../audio/lines.js';
import { Marks, Trail, COL } from './marks.js';
import { Panel, clock } from './panel.js';
import { Talk } from './scene.js';
import { Camera } from './photo.js';
import { Actor, Ride } from './actors.js';
import { Run, Thing } from './run.js';
import { KIND } from './steps.js';
import './city.js';
import { app } from './shift.js';
import { Feed } from './feed.js';
import { BENCH } from './outing.js';
import './town.js';
import './street.js';
import { gear } from './props.js';
import { walk, show, closed } from './nav.js';
import { Phone } from '../ui/phone.js';
Object.assign(TEXT, MT); for (const k in AFTER) { LETTERS['ms_'+k] = { k:'card', t:AFTER[k].t, s:[AFTER[k].s] }; TWISTS.push(...AFTER[k].twist); } const RUNNING = TICKER.any.slice();
const css = c => '#'+c.map(v => Math.round(Math.min(1, v)*255).toString(16).padStart(2, '0')).join('');
export class Missions {
  constructor(g) {
    this.g = g; closed(g); this.save = new Save(g); gear(g.bodies); this.marks = new Marks(g); this.trail = new Trail(g); this.panel = new Panel(this); this.talk = new Talk(this); this.camera = new Camera(this); this.phone = new Phone(this); this.phone.add(app(this)); this.feed = new Feed(this); this.run = null; this.scene = null; this.busy = false; this.hold = false; this.old = []; this.sets = new Map(); this.wait4 = null; this.doors = []; this.roamT = 0; this.loneT = 0; this.B = []; this.moment = { kind:null, n:0, t:99, phase:null }; this.nav = null;
    this.me = { get x() { return g.player.pos.x; }, get y() { return g.player.pos.y; }, get z() { return g.player.pos.z; }, get speed() { const P = g.player; return P.car ? P.car.v.speed : P.speed || 0; } };
    g.on('rally', e => { if (e?.step) Object.assign(this.moment, { kind:e.step, n:this.moment.n+1, t:0, phase:e.phase, text:e.text, who:e.who }); });
    g.on('spawn', () => { this.going = !!this.save.d.run; }); g.on('crash', (c, e) => this.bang(c, e)); g.on('wasted', () => { if (!g.heat) g.after(2.6, () => this.onDown('wasted')); }); addEventListener('pagehide', () => this.auto()); document.addEventListener('visibilitychange', () => { if (document.hidden) this.auto(); });
  }
  // ------------------------------------------------------------------ what is open
  /** nobody has shown this player anything yet: he gets arrows on the road and a goal line in free play too */
  get fresh() { return !Object.keys(this.save.d.done).length; }
  /** the first three missions: the painted arrows are always there, and the way to the next mission comes back by itself */
  get green() { return Object.keys(this.save.d.done).length < 3; }
  get story() { return CHAPTER1.find(M => !this.save.d.done[M.id]) || null; }
  /** the second strand, beside the main story: things that happen in this city every day */
  get city() { const D = this.save.d.done, S = this.story; return CITY.find(M => !M.draft && !D[M.id] && (!M.after || D[M.after]) && M.who !== S?.who) || null; }
  get jobs() { const D = this.save.d.done; return JOBS.filter(J => !J.after || D[J.after]); }
  get all() { return [...CHAPTER1, ...CITY]; }
  mission(id) { return this.all.find(M => M.id === id) || DRAFT.find(M => M.id === id) || JOBS.find(J => J.id === id) || (id === BENCH.id ? BENCH : undefined); }
  place(at) { const p = typeof at === 'string' ? PLACES[at] : at; return { x:p[0], z:p[1], yaw:p[2] || 0, y:p[3] }; }
  /** the open world: who waits where. Called after every change */
  refresh() {
    this.ticker();
    for (const d of this.doors) this.unhost(d); const L = [this.story, this.city].filter(Boolean); this.doors = [...L, ...this.jobs].filter(M => M.at).map(M => ({ M, ...this.place(M.at), who:M.who, A:null, job:!!M.job }));
    for (const [who, M] of this.pals) { const a = this.staying?.[who], q = { M:{ id:'f_'+M.id, src:M.id, who, at:M.at, host:M.host, later:M.later }, ...this.place(M.at), who, A:null, pal:true }; if (a?.p && !a.p.gone) { q.A = { [who]:a }; q.here = true; } this.doors.push(q); } this.staying = null;
  }
  /** whoever has a finished mission behind him stays in the city as a friend: who -> mission with `later` (nobody who waits with the next mission) */
  get pals() { const d = this.save.d, out = new Map(); for (const M of this.all) if (M.later && d.done[M.id] && M.who !== this.story?.who && M.who !== this.city?.who) out.set(M.who, M); return out; }
  /** a few words with a friend, now and then something on the house (at most every seven minutes) */
  greet(q) { if (this.talk.busy) return; const L = q.M.later, d = this.save.d, B = d.pals ||= {}, b = B[q.M.src] ||= { n:0, t:-999 }, gift = L.gift && d.stats.time-b.t > 420; this.talk.say(L.say[b.n++%L.say.length], () => { if (gift && this.treat(L.gift, q)) b.t = d.stats.time; this.save.write(false); }); }
  treat(k, q) {
    const g = this.g, P = g.player; if (k === 'repair') { let c = null, bd = 28*28; for (const o of new Set([...g.cars.active, ...g.cars.loose])) { const v = o.v, e = v && !o.mission && !o.ai && !v.bike ? dist2(v.x, v.z, q.x, q.z) : 1e9; if (e < bd && v.health < .97) { bd = e; c = o; } } if (!c) return false; c.v.health = c.v.power = 1; c.view?.repair?.(); }
    else { if (P.health > 96) return false; P.health = Math.min(100, P.health+(k === 'heal' ? 100 : 45)); } g.sound.play('ui_confirm', { vol:.6 }); g.hud.toast(t('m_treat_'+k), 3600); return true;
  }
  host(d) { const M = d.M; d.A = {}; const F = Run.prototype.spawn, m = { ms:this, g:this.g, A:d.A, at:r => typeof r === 'string' ? d.A[r] || this.place(r) : Array.isArray(r) ? { x:r[0], z:r[1], yaw:r[2] || 0, y:r[3] } : r, drop() {} }; if (M.who) F.call(m, { [M.who]:{ at:M.at, ...M.host } }); if (M.around) F.call(m, M.around); }
  unhost(d) { if (!d.A) return; for (const k in d.A) { const a = d.A[k]; if (a instanceof Ride && a.mine) this.old.push(a); else a.gone(); } d.A = null; this.marks.wipe('d:'+d.M.id); }
  // ------------------------------------------------------------------ playing
  start(M, o = {}) {
    if (typeof M === 'string') M = this.mission(M); if (this.run || !M) return false; const g = this.g; if (M.make) M = { ...M, ...M.make(this, o) }; this.phone.close(); this.camera.close(); this.panel.over(); this.busy = true; g.hud.hint(null);
    const go = () => { this.tidy(); const H = g.player.hero.an; for (const s of ['arms','gest','join']) H.layer(s, null); /* no gesture of the street stays on */ for (const d of this.doors) this.unhost(d); this.nav = null; g.route = null; this.firstK = null; this.marks.clear('road'); this.marks.clear('home'); this.run = new Run(this, M); this.bodies(M); this.start0(M); this.named = !M.title || M.quiet; g.sound.play('ui_confirm', { vol:.6 }); const r = this.run; if (!o.cp) return r.start(o.from || 0); r.T = o.T || 0; r.tries = o.n || 0; r.restore(o.cp); r.start(o.cp); };
    if (o.cp) { const r = new Run(this, M), e = M.steps.slice(0, o.cp).findLast(s => s.k === 'evening'), at = e && r.at(e.at), f = () => this.cover(go, r.spot(o.cp)); if (e) { this.dark = true; this.evening(e.year, { at:[at.x, at.z, at.yaw || 0], phase:e.phase, hours:e.at0, quiet:true, keep:e.keep, tag:e.keep && M.id }).then(() => { this.dark = false; f(); }); } else f(); return true; }
    const R = g.rally; if (R?.on && M.rally !== R.R.era && M.rally !== true) this.cover(() => { R.stop(); go(); }); else go(); return true;
  }
  /** bodies of everybody who will appear are fetched at once, so that nobody enters the picture late */
  bodies(M) { const N = new Set([CAST[M.who]?.av]), add = S => { for (const k in S) if (!S[k].car && !S[k].thing) N.add(S[k].av || (CAST[S[k].who || k] || CAST.extra).av); }; for (const s of M.steps) if (s.spawn && typeof s.spawn !== 'function') add(s.spawn); for (const k of M.cast || []) N.add(CAST[k]?.av || k); this.g.bodies.need([...N].filter(k => k && this.g.bodies.av[k] && !this.g.bodies.av[k].state)); }
  start0(M) { const g = this.g; if (M.hours !== undefined || M.weather) g.sky.set(M.hours, M.weather); if (this.cars0 === undefined) this.cars0 = g.cars.density; g.cars.density = M.cars ?? this.cars0; if (g.heat?.clear) g.heat.clear(); this.music(null); }
  /** curtain: black, f(), open again */
  /** f under a black screen; at = where the player will be: its quarter has to be there first */
  cover(f, at) { const I = this.g.inside, Q = this.g.quarters, go = () => { f(); this.dark = false; }; this.dark = true; I.fade(() => at && !Q.packs && Q.missing(at.x, at.z, 90) ? Q.need(at.x, at.z, 140).then(go, go) : go()); }
  /** at every checkpoint: which mission and which step, so that it goes on from there when the page is loaded again */
  saved() { const r = this.run; if (r && !r.M.job && r.cp) this.save.d.run = { id:r.M.id, i:r.cp, T:Math.round(r.T), n:r.tries }; this.save.write(false); }
  goOn() { const q = this.save.d.run, M = q && this.all.find(M => M.id === q.id); delete this.save.d.run; if (!M?.steps[q.i]?.cp || this.run || this.dark) return; this.start(M, { cp:q.i, T:q.T, n:q.n }); this.g.hud.toast(t('m_goon', { job:t(M.title) }), 5200); }
  win() {
    if (this.run.M.soft) { this.run.over = true; this.leave(this.run); this.quiet = Math.max(this.quiet || 0, 6); this.save.write(); return; } // an outing: nothing was won, nothing is counted
    const g = this.g, m = this.run, M = m.M, d = this.save.d, book = M.job ? d.jobs : d.done; M.rest?.(m); const old = book[M.id], T = m.T; m.over = true; const medals = (M.bonus || []).map(b => [b.t, !!b.ok(m)]), n = medals.filter(q => q[1]).length, pay = Math.round(m.bonus+n*(M.star || 60)), rec = M.score ? M.score(m) : null, best = rec !== null && (old?.s === undefined || (M.low ? rec < old.s : rec > old.s));
    book[M.id] = { n:(old?.n || 0)+1, t:Math.round(Math.min(old?.t || 1e9, T)), m:Math.max(old?.m || 0, n), s:rec === null ? old?.s : best ? rec : old.s }; d.stats.passed++; if (pay) this.pay(pay, M.title); this.music(null); g.sound.play('music_success', { vol:.8, bus:'music' });
    this.panel.result({ ok:true, title:M.job ? 'm_done' : 'm_passed', sub:M.title, rows:[...(pay ? [['m_pay', '₪'+pay]] : []), ['m_took', clock(T)], ...m.rows, ...(best && old && M.job ? [['m_record', '★']] : [])], medals, ms:8.5 }); this.leave(m); if (M.end) for (const q of M.end) if (!q.if || q.if(m)) g.after(q.after || 7, () => this.sms(q.who, q.t, q)); this.quiet = M.job ? 6 : 26; if (M.fame) { d.fame = { id:M.id, i:0 }; this.fameT = 40; } this.tale(M); if (!old) this.home(M); if (!old && M.id === 'first') this.callT = 12; if (!old && !this.story && CHAPTER1.includes(M)) g.after(18, () => this.sms('mazal', LAST)); this.save.write(); g.emit('mission', { id:M.id, ok:true });
  }
  lost(why) { const g = this.g; this.wait4 = { why, t:0 }; this.scene = null; this.panel.bars(false); this.panel.shut(); this.talk.stop(); this.camera.close(); this.save.d.stats.failed++; this.music(null); g.sound.play('music_fail', { vol:.7, bus:'music' }); this.panel.result({ ok:false, title:'m_failed', sub:why, ms:1e6 }); g.route = null; g.emit('mission', { id:this.run.M.id, ok:false }); }
  retry() { const m = this.run; if (!m || this.dark) return; this.wait4 = null; this.cover(() => { this.panel.over(); m.tries++; const i = m.again; m.restore(i); m.start(i); }, m.spot()); }
  /** to the last good place, without counting it as a failure */
  again() { const m = this.run; if (!m || this.dark) return; m.offer = false; this.cover(() => { this.panel.over(); const i = m.again; m.restore(i); m.start(i); }, m.spot()); }
  /** the street hears of a mission: strangers tell it on, each time a little wrong (life/overheard.js) */
  /** a friend calls after the first mission (CALL) */
  friend() { const H = this.g.home?.at, d = H?.d; if (!d || d.hello || d.been || this.g.rally?.on) return; d.hello = 1; this.quiet = Math.max(this.quiet, 24); this.talk.say(CALL.say, () => { if (this.run || this.panel.P) return; this.panel.choose(CALL.pick.map(o => t(o.t)), i => { const o = CALL.pick[i < 0 ? 1 : i]; this.quiet = 7; this.talk.say(o.lines); if (o.way) this.lead({ x:H.door.x, z:H.door.z }, 'home'); }, '', { time:12, free:true }); }); }
  /** at the hero's home: a letter the next morning, a line in the running text of the television */
  home(M) { const q = AFTER[M.id], d = this.g.home?.at?.d; if (q && d?.q && ![...d.q, ...d.box, ...d.mail].some(e => e.k === 'ms_'+M.id)) d.q.push({ k:'ms_'+M.id }); this.ticker(); }
  ticker() { const L = Object.keys(this.save.d.done).filter(k => AFTER[k]).slice(-4).map(k => AFTER[k].tick); TICKER.any.splice(0, 1e3, ...RUNNING, ...L); }
  tale(M) { const O = this.g.overheard, me = this.g.scape?.talk?.me; if (!M.tale || !O?.pool || !me) return; M.tale.forEach(([he, en], i) => O.pool.push({ id:'ms_'+M.id+i, he:gender(he, me.sex, 'm'), en, t:O.T-30, C:-1, m:[], about:me, me:true, good:1, heard:true, n:0 })); while (O.pool.length > 24) O.pool.shift(); }
  /** after a mission somebody who comes towards the player in the street knows about it and says so, a few times, minutes apart */
  fame(dt) {
    const f = this.save.d.fame; if (!f || (this.fameT = (this.fameT ?? 60)-dt) > 0) return; this.fameT = 1; const g = this.g, P = g.player, W = g.present, L = f.L || this.mission(f.id)?.fame; if (!L || !(f.i < L.length)) { delete this.save.d.fame; return; } if (!W?.text || P.car || !P.alive || P.seq || P.sit || P.hero.rag || this.talk.busy || this.phone.on || g.life?.reach_?.q || g.rally?.busy || g.inside?.zone) return;
    for (const p of g.people.near) { if (p.d2 > 36 || p.d2 < 1.2 || p.brain || p.rag || p.alive === false || p.gone || p.scene || p.mission || p.own || p.crowd !== undefined || p.co?.conv || !/^(walk|watch|stand|chat)$/.test(p.state) || W.face(p, W.me) > 1.7) continue; const [he, en] = L[f.i]; if (!W.text(p, t({ he, en }))) continue; f.i++; this.fameT = 150; W.bind?.(p, 5, false); g.life?.like?.(p, .3); this.save.write(false); return; }
  }
  giveup() { const m = this.run; if (!m || this.dark) return; this.wait4 = null; this.cover(() => { this.panel.over(); const P = this.g.player, at = P.pos, x = at.x, z = at.z; this.alive(); m.clear(); this.leave(m); if (!P.car) this.stand(x, z, P.yaw); this.quiet = 8; this.save.write(false); }); }
  leave(m) { const g = this.g; delete this.save.d.run; m.s && KIND[m.s.k].stop?.(m, m.s); m.s = null; const pals = this.pals; for (const k in m.A) { const a = m.A[k], M = pals.get(k); if (M && a instanceof Actor && a.p && !a.car && !a.p.gone && !a.p.rag && a.p.state !== 'sit' && !a.p.home) { (this.staying ||= {})[k] = a; a.stay(M.host?.pose || 'idle_neutral_1'); } else this.part(a); } m.A = {}; m.clear(); this.run = null; if (this.scene) this.panel.bars(false); this.scene = null; this.busy = this.hold = false; g.hud.objective(''); if (this.cars0 !== undefined) { g.cars.density = this.cars0; this.cars0 = undefined; } this.refresh(); }
  /** things of the last mission disappear when nobody is near them any more */
  /** somebody or something is no longer needed but still in sight: people walk on, vehicles and things stay until the player is far away */
  part(a) { if (a instanceof Actor && !a.car) { const p = a.p; if (p.home || p.state === 'sit') this.old.push(a); else { p.mission = p.keep = false; p.own = p.brain = null; p.state = 'walk'; } } else this.old.push(a); if (a instanceof Ride && !a.mine && a.pilot) a.stop(); }
  /** in the dark: the traffic round a place where somebody begins again goes away, or he starts in the same jam */
  road(x, z, r = 60) { const C = this.g.cars; for (const c of [...C.traffic]) if (!c.mission && c !== this.g.player.car && dist2(c.x, c.z, x, z) < r*r) C.remove(c); for (const c of [...C.loose]) if (!c.mission && c !== this.g.player.car && dist2(c.x, c.z, x, z) < 100) C.remove(c); C.redo = true; }
  tidy(all = true) { const p = this.g.player.pos; this.old = this.old.filter(a => { if (a instanceof Ride && a.mine) return true; if (!all && dist2(a.x, a.z, p.x, p.z) < 85*85) return true; a.gone(); return false; }); }
  onDown(why) { if (this.run && !this.wait4) { this.run.fail(why === 'busted' ? 'm_busted' : 'm_dead'); return true; } if (this.run) return true; if (this.g.heat) return false; this.cover(() => { this.alive(); }); return true; }
  /** the player stands there on foot, whatever he did before */
  stand(x, z, yaw = 0, y) { const P = this.g.player; if (P.car) P.leaveNow(); if (P.sit) P.standUp(); P.seq = P.getOut = P.getIn = null; P.place(x, z, yaw, y); P.hero.an.loco(0); this.g.rig.yaw = yaw; this.g.rig.cut(); }
  /** no traffic in the picture: cars inside disappear before the first picture, others wait outside */
  /** missions forgive: a blow costs less than in the open game */
  get mercy() { const m = this.run; return !m ? 1 : m.s?.k === 'fight' ? .7 : .38; }
  /** the vehicle the player should get into: it wins over others that stand next to it */
  get wants() { const m = this.run; return !m?.s ? null : m.home ? m.A[m.home]?.c : m.s.k === 'enter' ? m.A[m.s.car]?.c : m.own ? m.A[m.own]?.c : null; }
  /** drivers wait for somebody who lies on the road; a machine that slid away is brought back by a passer-by */
  care(dt) {
    const m = this.run, g = this.g, P = g.player; if (!m?.s || m.over || this.scene || this.dark) { this.offT = 0; return; } const r = m.s.in && m.A[m.s.in], off = r && !r.mine, down = P.hero.rag || P.hero.lying || P.up > 0; if (!off && !down) { this.offT = 0; m.fell = false; return; } if (down) m.fell = true;
    const p = P.pos; if ((this.careT = (this.careT || 0)-dt) <= 0) { this.careT = .25; const T = g.time+.7; for (const c of g.cars.traffic) if (dist2(c.x, c.z, p.x, p.z) < 30*30 || off && dist2(c.x, c.z, r.x, r.z) < 24*24) c.held = T; }
    if (!off || down || !P.alive || P.car || P.seq || P.getIn || P.getOut || !P.ground) return; this.offT = (this.offT || 0)+dt; const v = r.c.v, D = Math.hypot(r.x-p.x, r.z-p.z), lies = v && (v.fallen || v.up < .5); if (this.offT > 6 && D > 15 && D < 160 && m.fell || this.offT > (v?.bike ? 17 : 5) && lies) { this.offT = 0; m.fell = false; this.cover(() => { r.stand(p.x, p.z, P.yaw); g.hud.toast(t('m_helped', { car:t(r.name || 'm_car') }), 3200); }); }
  }
  /** the vehicle has had enough, but it still runs */
  cough(a) { const g = this.g; g.particles.emit('smoke', a.x, a.y+1, a.z, 16, [0,1.4,0], .9, { w:.7 }); g.sound.play('engine_start', { vol:.5, rate:.8 }); g.hud.toast(t('m_cough', { car:t(a.name || 'm_car') }), 3200); }
  zone(dt) { const q = this.run?.zone; if (!q || (q.t = (q.t || 0)-dt) > 0) return; q.t = .2; const C = this.g.cars; if (!q.on) for (const c of [...C.loose]) if (!c.mission && c !== this.g.player.car && dist2(c.x, c.z, q.x, q.z) < 484) C.remove(c); for (const c of [...C.traffic]) { const d = Math.hypot(c.x-q.x, c.z-q.z); if (d > q.r) continue; if (!q.on || d < q.r-16) C.remove(c); else c.held = this.g.time+1; } q.on = 1; }
  /** on the feet again */
  alive() { const P = this.g.player; if (P.alive && !P.hero.rag && !P.hero.lying) { P.health = Math.max(P.health, 60); return; } if (P.revive) { P.revive(100); return; } P.alive = true; P.health = 100; if (P.hero.rag) { P.stand(); P.up = 0; P.hero.an.loco(0); } }
  bang(c, e) { const m = this.run, P = this.g.player; if (!m || m.over || !P.car) return; if (c === P.car && e?.dv > 2.2) { m.dents++; m.s && m.s.bump?.(m, e.dv); m.M.bump?.(m, e.dv); } const s = m.s; if (s?.k === 'chase') { const a = m.A[s.car]; if ((c === a.c || c === P.car) && e?.dv > 1.4 && dist2(a.x, a.z, P.car.v.x, P.car.v.z) < 64 && this.g.time > (m.hitT || 0)) { m.hitT = this.g.time+1.3; m.hits++; this.g.sound.play('metal_clang', { vol:.5 }); s.on?.(m, m.hits); } } }
  shot(C) { const m = this.run; if (m?.s?.k === 'photo') KIND.photo.shot(m, m.s, C); m?.M.photo?.(m, C); }
  keep(cap) { this.camera.cap = cap ? t(cap) : this.where(); }
  /** a rally evening for a mission; one that is on already is used when it fits (o.keep = places without crowd: only an evening of the same mission has them) */
  evening(year, o) { const R = this.g.rally; if (R.on && R.R.era === year && (!o.tag || R.tag === o.tag) && R.phase === (o.phase || 'stage') && R.seg < R.R.program.length-2) { if (o.hours !== undefined) this.g.sky.set(o.hours); return Promise.resolve(); } return this.g.evening(year, o); }
  /** lifts a car onto the bed of the truck */
  hoist(T, a) { const g = this.g, c = a.c, v = g.look.make(c.type), S = { x:0, y:0, z:0, q:{ x:0, y:0, z:0, w:1 }, lights:0, brake:0, blink:0, dirt:c.dirt || .2, c1:c.c1, c2:c.c2 || [.05,.05,.05], siren:c.siren || 0, wheels:null, doorT:[0,0] }; v.sync(S, 0); const m = g.look.model(T.c.type), t2 = /pickup/.test(T.c.type), q = T.put(v.obj, 0, t2 ? .77 : 1.17, t2 ? -1.35 : -1.5); q.view = v; q.car = a; const M0 = g.look.model(c.type); a.seats.forEach((w, i) => { const s = w && M0.seats?.[i]; if (s) T.seats[10+i] = { ...w, clip:w.clip || 'sit_relaxed', at:{ x:s.x, y:s.y+(t2 ? .77 : 1.17), z:s.z-(t2 ? 1.35 : 1.5) } }; }); g.sound.play('metal_clang', { vol:.8 }); T.towed = q; const L = g.cars.loose, i = L.indexOf(c); if (i >= 0) L.splice(i, 1); g.cars.remove(c); c.view?.dispose(); c.view = null; g.cars.redo = true; T.model = m; }
  /** a question or a wheel of the street closes when a mission needs the player */
  noask() { const R = this.g.life?.reach_; if (!R) return; if (R.q) R.answer(-1); if (R.w) R.close(); R.said = null; R.k = null; }
  // ------------------------------------------------------------------ money, messages, music
  pay(v, text, quiet) { this.g.player.money += v; this.cash = this.g.player.money; const d = this.save.d; if (v > 0) d.stats.earned += v; d.bank.unshift({ t:text, v, h:+this.g.sky.hours.toFixed(2) }); d.bank.length = Math.min(d.bank.length, 40); if (!quiet) { this.g.sound.play(v > 0 ? 'cash_register' : 'coins', { vol:.5, delay:.5 }); } }
  sms(who, text, o = {}) { const d = this.save.d; d.msgs.unshift({ w:who, t:text, r:0, m:o.m, h:+this.g.sky.hours.toFixed(2) }); d.msgs.length = Math.min(d.msgs.length, 40); this.phone.note(who, text); this.save.write(false); }
  music(name, vol = .55) { if (this.mus?.name === name) return; this.mus?.h?.stop(1.2); this.mus = name ? { name, h:this.g.sound.loop(name, { vol, bus:'music' }) } : null; }
  actor(who) { let a = this.run?.A[who]; if (!this.run) for (const d of this.doors) if (d.pal && d.A?.[who]) a = d.A[who]; return a instanceof Actor ? a : null; }
  where() { const p = this.g.player.pos, n = this.g.inside?.name() || this.g.graph.streetAt(p.x, p.z), H = this.g.sky.hours; return (n?.[0] || '')+' '+String(Math.floor(H)).padStart(2, '0')+':'+String(Math.floor(H%1*60)).padStart(2, '0'); }
  /** the way on the small map leads there: a mission, a shop, the player's own mark */
  lead(at, key = 'mark') { this.nav = at ? { ...at, key, t:0 } : null; if (!at) this.g.route = null; }
  auto() { if (this.g.started && this.g.state !== 'load' && this.g.state !== 'home') this.save.write(!this.run); }
  // ------------------------------------------------------------------ frame
  /** keys, before the player reads them; everything that must not reach the player is taken away here */
  early(dt, play) {
    const I = this.g.input, P = this.g.player; if (!play) { this.g.map?.view?.tick(dt); return; } if (this.dark) { this.block(); return; } const f = this.wait4; if (f) { f.t += dt; if (f.t > .8) { if (I.press('use') || I.key('Enter') || I.ph?.jump) this.retry(); else if (I.press('next') || I.ph?.talk) this.giveup(); } this.block(); return; }
    if (this.panel.P) { const free = this.panel.P.free; this.panel.input(I, dt); if (!free) { this.block(); return; } for (let i = 1; i < 6; i++) I.hit.delete('Digit'+i); }
    if (this.scene) { if (I.key('KeyN') || I.press('use') || I.key('Enter') || I.key('Space') || I.mbHit[0] || I.ph?.jump) this.scene?.skip(); this.block(); return; }
    if (this.talk.busy && I.key('KeyN') && !(P.car && /police/.test(P.car.type))) { this.talk.skip(); I.hit.delete('KeyN'); } if (this.camera.on) this.camera.input(I, dt); if (this.phone.on) { this.phone.input(I, dt); return; } if (this.phone.early(I)) return;
    if (I.press('phone')) { this.phone.open(); I.hit.delete('KeyT'); return; } if (I.press('map')) { this.g.map.show?.(); return; } if (I.press('photo') && (this.camera.on || !P.car)) { this.camera.toggle(); I.hit.delete('KeyV'); }
    const m = this.run; if (m?.s?.k === 'beat') { m.keys = [0, I.press('act1') || I.ph?.cam, I.press('act2') || I.ph?.lights, I.press('act3') || I.ph?.radio, I.press('act4') || I.ph?.phone].map(Boolean); for (let i = 1; i < 5; i++) I.hit.delete('Digit'+i); }
    if (m?.s?.k === 'sitby' && P.sit) { m.key = I.press('use') ? 'E' : I.press('enter') ? 'F' : ''; I.hit.delete('KeyE'); I.hit.delete('KeyF'); if (I.ph) I.ph.use = I.ph.enter = 0; } // on the bench E is a sunflower seed, not getting up
    if (m?.offer && !m.tip?.length && I.press('use')) { this.again(); this.block(); return; }
    const d = this.door; if (!m && d && I.press('use')) { I.hit.delete('KeyE'); if (I.ph) I.ph.use = 0; if (d.pal) this.greet(d); else this.start(d.M); }
  }
  /** the player keeps still in this frame */
  block() { const I = this.g.input; I.enabled = false; I.pb = {}; I.ph = {}; I.ax = [0,0,0,0]; I.trig = [0,0]; Object.assign(I.touch, { x:0, y:0, gas:0, brake:0, hand:0 }); I.tb = {}; I.mbHit = [0,0,0]; I.mb = [0,0,0]; I.mx = I.my = 0; I.wheel = 0; this.mine = true; }
  /** something is open that Escape should close first */
  back() { if (this.phone.on) { this.phone.back(); return true; } if (this.camera.on) { this.camera.close(); return true; } return false; }
  pre(h) { const c = this.g.player.car; if (c && (this.scene || this.hold || this.wait4 || this.dark)) { const i = c.v.input; i.throttle = 0; i.brake = 1; i.hand = 1; if (c.v.speed < .4) i.steer = 0; } const m = this.run; if (m) for (const k in m.A) { const a = m.A[k]; if (a instanceof Ride) a.pre(h); } }
  update(dt) {
    if (this.going && this.g.started && this.g.state === 'play') { this.going = false; this.goOn(); }
    const g = this.g, m = this.run; if (dt > 0 && g.started && g.state === 'play') { const s = this.save.d.stats, P = g.player; s.time += dt; if (P.car) s.km += P.car.v.speed*dt/1000; this.moment.t += dt; this.talk.update(dt); this.scene?.update(dt); this.phone.update(dt); this.zone(dt); this.care(dt); if (m) { m.tip = null; m.tick(dt); if (!this.named && !this.scene && this.run === m && !m.over) { this.named = true; g.hud.title(t(m.M.title), m.M.sub ? t(m.M.sub) : '', 3600); } } else this.roam(dt); this.stage(dt); if (this.panel.resT && g.time > this.panel.resT) this.panel.over(); if (this.cash !== undefined && P.money !== this.cash) { const v = P.money-this.cash; this.cash = P.money; const d = this.save.d; d.bank.unshift({ t:v < 0 ? 'm_spent' : 'm_got', v, h:+g.sky.hours.toFixed(2) }); d.bank.length = Math.min(40, d.bank.length); } }
    if (m) for (const k in m.A) if (m.A[k] instanceof Ride) m.A[k].update(dt); for (const a of this.old) if (a instanceof Ride) a.update(dt); for (const d of this.doors) if (d.A) for (const k in d.A) if (d.A[k] instanceof Ride) d.A[k].update(dt); this.marks.update(dt); this.trail.update(dt, this.green, this.scene || this.dark || this.wait4 || this.camera.on || g.map?.on);
  }
  /** scenery that belongs to the story, wherever the player comes near */
  stage(dt) { if ((this.setT = (this.setT || 0)-dt) > 0) return; this.setT = .8; const p = this.g.player.pos; SETS.forEach((S, i) => { const d = Math.hypot(S.at[0]-p.x, S.at[1]-p.z), on = this.sets.get(i), ok = !S.need || this.save.d.done[S.need] && this.run?.M.id !== S.need; if (!on && ok && d < S.r && (!S.need || d > 90 || !this.set0)) this.sets.set(i, S.things.map(q => new Thing(this, { ...q, x:q.at[0], z:q.at[1], yaw:q.at[2] || 0 }))); else if (on && (!ok || d > S.r+40)) { for (const q of on) q.gone(); this.sets.delete(i); } if (S.bench) { const L = this.g.people.benches, k = L.indexOf(S.bench), o = this.sets.get(i); if (o) { S.bench.y = o[0].y+.1; if (k < 0) L.push(S.bench); } else if (k >= 0) { L.splice(k, 1); S.bench.occ = 0; } } }); this.set0 = true; if (this.old.length) this.tidy(false); }
  /** free play: people wait for the player, invitations arrive */
  roam(dt) {
    const g = this.g, P = g.player, p = P.pos, d = this.save.d; if (!this.doors.length) this.refresh(); this.door = null; let bd = 1e9; const busy = this.dark || !P.alive || g.rally?.busy;
    for (const q of this.doors) { const D = Math.hypot(q.x-p.x, q.z-p.z), M = q.M; if (q.x !== undefined && !q.A && D < 95 && (!q.pal || D > 38 && D < 75 && !g.rally?.on)) this.host(q); else if (q.A && D > 130) { this.unhost(q); if (q.pal) { q.here = false; Object.assign(q, this.place(M.at)); } } if (!q.A) continue; const a = q.A[q.who], col = q.job ? COL.job : COL.goal; if (q.pal) { if (!a?.p || a.p.gone || a.p.rag || a.p.alive === false) { if (a?.p?.gone) q.A = null; continue; } if (q.here) { q.x = a.x; q.z = a.z; } if (!busy && D < 2.7 && D < bd && !P.car && !P.seq && !P.hero.rag && !this.talk.busy) { bd = D; this.door = q; } continue; } if (a) this.marks.set('d:'+M.id+'a', { shape:'arrow', x:a.x, y:a.head+.12, z:a.z, col }); this.marks.set('d:'+M.id, { shape:'ring', x:q.x, z:q.z, r:1.25, h:1.2, col }); if (!busy && D < 2.7 && D < bd && !P.car && !P.seq && !P.hero.rag) { bd = D; this.door = q; } }
    if (!this.door && P.car && !busy) for (const M of this.jobs) if (M.car && M.car.includes(P.car.type) && (P.car.v.speed < 3)) this.door = { M, car:true };
    // an invitation for the next mission, the way to the first one is shown without asking
    if (this.callT > 0 && !this.run && (this.callT -= dt) <= 0) this.friend(); const S = this.story; if (this.quiet > 0) this.quiet -= dt; else if (S && !d.seen[S.id] && !g.rally?.on) { d.seen[S.id] = 1; const v = S.invite; if (v) this.sms(S.who, v, { m:S.id }); if (!this.nav) this.lead(this.place(S.at), S.id); this.cityT = 45; }
    const C = this.city; if (C && !d.seen[C.id] && !(this.quiet > 0) && !g.rally?.on && !this.fresh && (this.cityT = (this.cityT ?? 45)-dt) <= 0) { d.seen[C.id] = 1; this.sms(C.from || C.who, C.invite, { m:C.id }); this.cityT = 45; }
    this.first(S, dt); this.fame(dt); this.feed.update(dt);
    const n = this.nav, calm = !this.run && n && n.key !== 'mark' && this.g.rally?.around; if (calm) { n.t = 0; g.route = null; } else if (n) { const D = Math.hypot(n.x-p.x, n.z-p.z); if ((n.t -= dt) <= 0) { n.t = 1.6; const v = P.car?.v, pts = D < 13 ? null : v ? show(g, v, n.x, n.z) : walk(g, p.x, p.z, n.x, n.z); g.route = pts ? { pts:v ? pts : [...pts, [n.x, 0, n.z]], col:n.key === 'mark' ? '#c76bff' : '#ffb52e' } : null; } if (D < 9 && n.key === 'mark') { d.mark = null; this.lead(null); } if (n.key === 'home') { if (D < 3 || g.inside?.zone && D < 25) { this.marks.clear('home'); this.lead(null); } else if (D < 90) this.marks.set('home', { shape:'ring', x:n.x, z:n.z, r:1.2, h:1.6, col:COL.home }); } else this.marks.clear('home'); }
    if (n || !S || !this.green || g.inside?.zone || g.rally?.on) this.loneT = 0; else if ((this.loneT += dt) > 20) this.lead(this.place(S.at), S.id);
    if ((this.saveT = (this.saveT ?? 40)-dt) < 0) { this.saveT = 40; if (P.alive && !P.hero.rag) this.save.write(); }
  }
  /** the very first way, in one sentence: where to, how, and which key when he is there */
  first(S, dt) { const P = this.g.player, p = P.pos; let k = null, n = this.nav; if (S && this.fresh && !this.g.rally?.on && !(this.quiet > 0)) { const at = this.place(S.at), R = P.car && S.road ? this.place(S.road) : at; if (!n || n.key === S.id && (n.x !== R.x || n.z !== R.z)) { this.lead(R, S.id); n = this.nav; } if (n.key === S.id) { const D = Math.hypot(n.x-p.x, n.z-p.z); if (D < 420) k = P.car ? D < 7.5+P.car.v.speed*1.1 || Math.hypot(at.x-p.x, at.z-p.z) < 17 ? 'm_first_stop' : 'm_first_go' : this.door ? 'm_first_talk' : 'm_first_walk'; if (R !== at) this.marks.set('road', { shape:'ring', x:R.x, z:R.z, r:3.2, h:2.6, col:COL.goal }); } } if (!P.car || !k) this.marks.clear('road'); if (k === 'm_first_walk' && this.firstK !== k && this.firstK) this.lookT = 1.6; if (this.lookT > 0 && !P.car && !P.seq) { this.lookT -= dt; const r = this.g.rig, w = this.place(S.at); r.yaw = dampAngle(r.yaw, Math.atan2(w.x-p.x, w.z-p.z), 3.2, dt); } /* out of the car: there she is */ if (k !== this.firstK) { this.firstK = k; const c = S && t(CAST[S.who]); this.g.hud.objective(k ? t(k, { who:c }) : ''); } }
  /** the last word about the picture of this frame */
  late(dt) { const c = this.g.R.cam; if (this.scene) this.scene.cam(c, dt); else if (this.camera.on) this.camera.cam(c, dt); }
  hint() { if (this.scene || this.dark) return []; if (this.wait4) return this.wait4.t > .8 ? [['E', t('m_retry')], ['N', t('m_giveup')]] : []; if (this.panel.P || this.camera.on) return []; const m = this.run; if (m) return m.offer && !m.tip?.length ? [['E', t('m_offer')]] : m.tip; const d = this.door; if (!d && this.firstK === 'm_first_stop' && this.g.player.car?.v.speed < 6) return [['F', t('m_first_out')]]; return d ? [['E', d.car || !d.who ? t('m_begin', { job:t(d.M.title) }) : t('m_talk', { who:t(CAST[d.who]) })]] : null; }
  letter(d) { return d.M.ch || t(CAST[d.who] || d.M.title)[0]; }
  blips() { const B = this.B; B.length = 0; const m = this.run; if (m) { if (m.to) B.push({ x:m.to.x, z:m.to.z, r:9, col:css(m.tc || COL.goal), edge:1 }); for (const [k, q] of this.marks.L) if (k.startsWith('a:') && q.shape === 'arrow') B.push({ x:q.x, z:q.z, r:8, col:css([q.u.c.value.r, q.u.c.value.g, q.u.c.value.b]), edge:1 }); else if (k.startsWith('r:it') || k === 'r:next') B.push({ x:q.x, z:q.z, r:6, col:'#ffb52e' }); } else for (const d of this.doors) B.push({ x:d.x, z:d.z, r:11, col:d.job ? '#4fd36b' : '#ffb52e', ch:this.letter(d), ink:'#14110d', edge:!d.job }); const H = !m && (this.H0 ||= this.g.home?.at?.door); if (H) B.push({ x:H.x, z:H.z, r:10, col:'#5ad1b4', ch:'⌂', ink:'#14110d', edge:this.nav?.key === 'home' ? 1 : 0 }); const k = this.save.d.mark; if (k) B.push({ x:k.x, z:k.z, r:9, col:'#c76bff', edge:1 }); return B; }
  /** after drawing: photo album, keys back to the player */
  done() { this.camera.grab(); this.feed.draw(); if (this.mine) { this.mine = false; this.g.input.enabled = true; } }
  /** places where physics must exist although the player is somewhere else */
  focus(L) { const m = this.run; if (m) for (const k in m.A) { const a = m.A[k]; if (a instanceof Ride && a.pilot && a.c.v) L.push(a.c.v); } return L; }
}
