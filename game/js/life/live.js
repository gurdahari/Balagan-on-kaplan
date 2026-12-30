// The minds in the running game (g.minds). Whoever is near the player gets a mind when it is first needed; this file is the street for the rules in minds.js:
// who is near, how somebody walks there, moves and speaks, what becomes of the things. The physical deeds are done by the engine of all actions (engine.js). Explained in docs/MINDS.md.
import { Mind, Minds, KIND, kindOf, tie } from './minds.js';
import { Street, stuff } from './street.js';
import { story } from './tell.js';
import { answer as plain } from './react.js';
import { Ears } from './ears.js';
import { cityOf, put } from './citylogic.js';
import { Companies } from './company.js';
import { Converse } from './converse.js';
import { Overheard } from './overheard.js';
import { Again } from './again.js';
import { FITS } from '../../data/citylogic.js';
import { Square } from './kaplan.js';
import { STARTS, GOODS, FURNITURE, PLACES } from '../../data/minds.js';
import { MOVES, OOPS, REAL, HOLDS, CARRY, STANDS, FACES, PARTS, PACE, OFFERS, WHEELS } from '../../data/mindmoves.js';
import { NOT, MOVES as M2, OOPS as O2 } from '../../data/kaplan.js';
import { clamp, damp, dampAngle, dist2, hash, rng } from '../core/util.js';
Object.assign(MOVES, M2); Object.assign(OOPS, O2);
/** beginnings that can be acted out in the street: 1 = needs legs, 0 = also from a chair */
const OPEN = { badnews:0, goodnews:0, funnynews:0, phonerow:0, seekhelp:0, spill:1, bump:1, fall:1, lost:1, theft:1, topple:1, compliment:0, insult:0, music:0, propose:1, roll:1, flagface:0, foot:1, block:0, drumming:0, lostone:0, battery:0, offbeat:0, shells:0, flagfall:1, argue:0, photobomb:1, misplaced:0, shout:0, litter:1, gift:0, flirt:0, cry:0, weird:1 };
/** done to somebody without his noticing at first */
const SNEAK = new Set(['theft','steal','pocket','bump','film','chase','snatch','report','callin','tell','gossip','laugh']);
/** carried by the crowd itself, not by a hand of life/ */
const HELD = new Set(['flag','sign','drum','mega']);
/** what an animal does when the street begins something with it */
const PAWS = { loose:'bolt', snatch:'grabfood', bark:'barks', lick:'licks', pee:'pees' };
/** what one can do from behind the wheel */
const WHEEL = new Set(['honk','getout','insult','shout','complain','apology','blame','threat','accuse','laugh','warn','refuse','forgive','compliment','thanks','joke','vent']);
const words = s => s ? s.split(' ') : [], R = Math.random, IN = { greet:-.35, five:-.05, shake:-.2, hug:.34, dance:.2, selfie:.1, photo:-.1, film:.05, flirt:.3, chat:-.1, way:-.4, politics:.02, compliment:-.3, joke:-.3, give:-.4, coin:-.2, calm:-.1, apologise:-.05, beg:.3, wake:0 };
/** colours of clothes as people call them: hue in degrees up to, Hebrew for a masculine and a feminine word, English */
const HUES = [[18,'האדום','האדומה','red'],[42,'הכתום','הכתומה','orange'],[68,'הצהוב','הצהובה','yellow'],[165,'הירוק','הירוקה','green'],[200,'הטורקיז','הטורקיז','turquoise'],[255,'הכחול','הכחולה','blue'],[290,'הסגול','הסגולה','purple'],[340,'הוורוד','הוורודה','pink'],[361,'האדום','האדומה','red']], DARK = [0,'השחור','השחורה','black'], PALE = [0,'הלבן','הלבנה','white'], GREY = [0,'האפור','האפורה','grey'], BROWN = [0,'החום','החומה','brown'], SAND = [0,'הבז׳','הבז׳','beige'];
function colour(c) { if (!c) return null; const a = Math.max(c[0], c[1], c[2]), b = Math.min(c[0], c[1], c[2]), s = a ? (a-b)/a : 0; if (a < .17) return DARK; if (s < .2) return a > .72 ? PALE : GREY; let h = a === c[0] ? (c[1]-c[2])/(a-b)*60 : a === c[1] ? 120+(c[2]-c[0])/(a-b)*60 : 240+(c[0]-c[1])/(a-b)*60; if (h < 0) h += 360; if (h > 12 && h < 55) { if (a < .5) return BROWN; if (s < .45) return SAND; } for (const q of HUES) if (h < q[0]) return q; return null; }

const clock = h => `${Math.floor(h)}:${String(Math.floor(h%1*60)).padStart(2, '0')}`;
/** strangers are called by what one sees */
function faceOf(p) { const f = FACES[p.av.id]; if (!f) return null; const c = f[2] && colour(p.k?.tint); return c ? [f[0].replace('%', c[f[2] === 'f' ? 2 : 1]), f[1].replace('%', c[3])] : [f[0].replace(' %', ''), f[1].replace('% ', '')]; }

/** deeds in which a witness may speak of what the hero did just now, place by place (data/dialogue/fame.js) */
const MIND_IT = /^(laugh|joke|film|cheer|ask|complain|shout|tell|gossip|calm|warn|tease|advice|mimic|insult|report|defend|compliment|settle)$/;
export class LiveMinds {
  constructor(g) {
    this.g = g; this.L = g.life; this.minds = new WeakMap(); this.held = []; this.afoot = []; this.low = []; this.props = new WeakMap(); this.stories = []; this.tales = []; this.t = 0; this.ms = 0; this.coming = []; this.lastKinds = []; this.next = 14; this.farT = 30; this.on = true; this.step = (p, dt) => this.move(p, dt);
    const P = g.player, me = this.me = new Mind('me', 'm'); me.tags = new Set(['me','single']); me.has = ['phone','wallet']; me.into = 'mf'; me.p = { get x() { return P.pos.x; }, get y() { return P.pos.y; }, get z() { return P.pos.z; }, sex:'m', me:true }; me.name = ['השחקן','you'];
    this.M = new Minds(this); this.K = new Square(this); this.co = new Companies(g); this.talk = new Converse(g, this.co); this.eaves = new Overheard(g); this.again = new Again(g); g.on('event', e => this.hear(e)); this.ears = new Ears(this);
  }
  get max() { return PACE.live[this.g.R.preset] || 3; }
  // ------------------------------------------------------------------ for others
  /** the mind of a person, an animal, a car (its driver) or 'player': traits 0..1, feelings, needs, ties, memory */
  of(o) {
    if (!o) return null; if (o === 'player' || o === this.g.player || o.me) return this.me; if (o.mind === true) return o; let m = this.minds.get(o); if (m) return m; m = o.crowd !== undefined && this.K.C ? this.K.mind(o, () => this.person(o)) : o.av && o.sex ? this.person(o) : o.animal ? this.animal(o) : o.type ? this.driver(o) : null; if (!m) return null; this.minds.set(o, m); this.bind(o, m); if (o.av && o.sex) this.live(o); return m;
  }
  /** what somebody thinks of somebody else, -1..1; 0 = nothing yet */
  knows(p, q) { const a = this.minds.get(p); return a ? a.tie(this.of(q)) : 0; }
  feel(p, n, v) { const m = this.of(p); if (m) { m.settle(this.M.t); m.feel(n, v); } }
  tie(p, q, k, v) { const a = this.of(p), b = this.of(q); if (a && b) tie(a, b, k, v); }
  ties(p) { const m = this.of(p); return m ? [...m.ties.values()].filter(q => q.o.p) : []; }
  /** can this person be taken for something now? */
  free(p, e) { const m = p.mind === true ? p : this.of(p); return !!m && this.able(m) && !(e && this.deep(m.p) && e.to !== m && !((e.k ?? .4) > .75 || /hurt|crash|help|fight/.test(e.kind))); }
  /** in the middle of a conversation that the player hears: small things around do not count */
  deep(p) { return !!p?.co && p.co === this.talk.loud && !!p.co.conv?.on; }
  /** the person near a place with the highest score: f(mind, person) */
  best(f, x, z, r = 20) { let b = null, bs = -1e9; for (const p of this.g.people.near) { if (dist2(p.x, p.z, x, z) > r*r) continue; const m = this.of(p); if (!m || !this.able(m)) continue; const s = f(m, p); if (s > bs) { bs = s; b = p; } } return b; }
  /** asked before two do something together; undefined = no opinion */
  will(p, id, who) { const need = IN[id], m = this.of(p), w = this.of(who); if (need === undefined || !m || !w) return undefined; m.settle(this.M.t); const s = m.tie(w)*1.1+m.joy*.4+m.love*.5+(m.kind-.5)*.35+(m.funny-.5)*.2-m.anger*.9-m.fear*.3-(m.shy-.5)*.4-m.hurry*.15+(/hug|give|calm/.test(id) ? m.sad*.35 : 0)+(hash(m.id, id.length*7+w.id)-.5)*.5; return s > need-.12; }
  // ------------------------------------------------------------------ who is who
  part(p) {
    const id = p.av.id || '', T = p.av.tags || [], h = hash(p.id, 77), old = T.includes('older'); if (p.crowd !== undefined) { const q = this.K.role(p); if (q) return q; } if (/^police/.test(id)) return 'police'; if (/^medical/.test(id)) return 'nurse'; if (/^construction/.test(id)) return 'builder'; if (/^delivery/.test(id)) return 'courier'; if (/^sports/.test(id)) return 'runner'; if (/^business/.test(id)) return h < .5 ? 'techie' : 'lawyer'; if (p.life?.part) return p.life.part;
    if ((p.wear || []).some(w => /^guitar/.test(w[0]))) return 'busker'; if (old) return p.sex === 'f' ? h < .55 ? 'grandma' : h < .85 ? 'neighbour' : 'board' : h < .55 ? 'grandpa' : h < .85 ? 'neighbour' : 'board'; let n = 0; for (const q of PARTS) n += q[1]; n *= h; for (const q of PARTS) if ((n -= q[1]) <= 0) return q[0]; return 'passer';
  }
  person(p) {
    const at = p.crowd !== undefined, r = rng(at ? Math.floor(p.sd*1e7)+p.crowd*31 : p.id*7919+101), m = new Mind(this.part(p), p.sex, r, { p }), T = m.T, own = at ? m.has.filter(g => g !== 'phone' && g !== 'sign') : []; T[0] = clamp(p.courage-.5+(m.tags.has('police') ? .25 : 0), -.5, .5); T[2] = clamp((T[2]+p.temper-.5)*.7, -.5, .5); T[3] = clamp((T[3]+p.curious-.5)*.7, -.5, .5); m.E[0] = p.mood > .7 ? .18 : 0; m.has.length = 0; m.pid = p.id;
    for (const w of p.wear || []) { const g = HOLDS[w[0]]; if (g) m.has.push(g); } m.has.push('phone'); if (r() < .6) m.has.push('wallet'); if (r() < .35) m.has.push('keys'); if (r() < .3) m.has.push('tissue'); if (r() < .07) m.has.push('seeds'); if (r() < .12) m.has.push('umbrella'); m.has.push(...own); m.name = m.tags.has('fig') ? null : at && this.K.name(p) || faceOf(p); Object.defineProperty(m, 'out', { get() { return !!p.gone || !p.alive; }, set() {} }); return m;
  }
  /** a place of work, a home, a purse and a day for this person, always the same ones; o: { at:{ key, kind, x, z }, job } for somebody who works in a room */
  live(p, o = null) {
    const g = this.g, m = this.of(p), C = this.city ||= cityOf(g); if (!C || !m || m.life && !o) return m?.life || null; const crowd = p.crowd !== undefined, wd = g.rally?.on ? 6 : g.life?.day ?? 4; if (wd < (this.wd ?? wd)) this.week = (this.week || 0)+1; this.wd = wd; const f = FITS[m.role], G = p.co, L0 = G && G.m.map(q => q !== p && this.minds.get(q)?.life).find(Boolean), W0 = L0 && G.D.is === 'work' && L0.work, L = C.life(crowd ? Math.floor(p.sd*1e6)*17+p.crowd : (p.cid ?? p.id)*7919+101, { sex:p.sex, old:m.tags.has('old'), job:W0 ? null : f, at:W0 ? { key:W0.key, kind:W0.kind, x:W0.x, z:W0.z, firm:W0.firm, floor:W0.floor, tower:W0.tower, shop:W0.shop } : null, x:p.x, z:p.z, day:1400+wd+(this.week || 0)*7, h:g.sky.hours, out:!o?.at, rally:crowd, ...o }); if (L0) { if (/^(couple|flatmates)/.test(G.tie)) L.home = L0.home; if (/^couple/.test(G.tie)) L.love = 'couple'; L.now = L0.now; } put(m, L, g.sky.hours); return L;
  }
  animal(a) { const m = new Mind(a.animal === 'dog' ? 'dog' : 'cat', a.sex || 'm', rng(Math.floor((a.seed ?? a.id ?? 1)*97)+7), { p:a }); if (Array.isArray(a.name)) m.name = a.name; if (!a.owner) m.tags.delete('leash'); return m; }
  driver(c) { const m = new Mind(/taxi/.test(c.type) ? 'taxi' : 'driver', c.drv?.av?.sex || 'm', rng((c.id || hash(c.x|0, c.z|0)*9999|0)*13+5)); m.has = ['phone','wallet']; m.car = c; const q = WHEELS[c.type === 'hatch' ? 'sedan' : c.type]; if (q) { const u = q[2] && colour(c.c1), he = q[0].split('|')[m.sex === 'f' ? 1 : 0]; m.name = u ? [he.replace('%', u[q[2] === 'f' ? 2 : 1]), q[1].replace('%', u[3])] : [he.replace(' %', ''), q[1].replace('% ', '')]; } m.p = { get x() { return c.v?.x ?? c.x; }, get y() { return c.v?.y ?? c.y ?? 0; }, get z() { return c.v?.z ?? c.z; }, sex:m.sex, car:c }; return m; }
  /** those who stand or sit together belong together; the dog to its owner */
  bind(o, m) { const C = o.co, G = C ? null : o.group?.m; if (C) for (const q of C.m) if (q !== o && q.av) { const n = this.of(q); if (!n || m.ties.has(n.id)) continue; const [k, v] = C.D.mind; tie(m, n, k, v); if (k === 'couple') { m.tags.delete('single'); n.tags.delete('single'); } } if (G && G.length < 6) for (const q of G) if (q !== o && q.av) { const n = this.of(q); if (n && !m.ties.has(n.id)) { const pair = G.length === 2 && q.sex !== o.sex && hash(Math.min(o.id, q.id), 5) < .5; tie(m, n, pair ? 'couple' : 'friend'); if (pair) { m.tags.delete('single'); n.tags.delete('single'); } } } if (o.owner?.av) { const n = this.of(o.owner); m.owner = n; if (!m.ties.has(n.id)) tie(n, m, 'pet'); } }
  // ------------------------------------------------------------------ what the rules ask of the street
  all(x, z, r, f) {
    const r2 = r*r, y = this.y ?? this.g.player.pos.y; for (const p of this.g.people.near) { if (!p.alive || p.gone || p.inCar || p.asleep) continue; const d = dist2(p.x, p.z, x, z); if (d < r2 && Math.abs((p.y ?? y)-y) < 3.2) f(this.of(p), Math.sqrt(d)); }
    for (const a of this.L?.animals || []) { const d = dist2(a.x, a.z, x, z); if (d < r2) f(this.of(a), Math.sqrt(d)); } if (r > 9) for (const c of this.g.cars.active) { if (!c.ai || c.out) continue; const d = dist2(c.x, c.z, x, z); if (d < r2) f(this.of(c), Math.sqrt(d)); } const P = this.g.player.pos, d = dist2(P.x, P.z, x, z); if (d < r2) f(this.me, Math.sqrt(d));
  }
  /** something that lies or stands here */
  thing(x, z, r, m, tag) {
    let b = null, bd = r; for (let i = this.low.length-1; i >= 0; i--) { const s = this.low[i]; if (s.gone || !this.L.loose.includes(s.L)) { if (!s.gone && !s.L.held) s.gone = true; if (s.gone) this.low.splice(i, 1); continue; } if (tag && !s.tags.has(tag) || s.owner === m && !tag) continue; const d = Math.hypot(s.x-x, s.z-z); if (d < bd) { bd = d; b = s; } } if (b || tag === 'loot' || tag === 'dropped') return b;
    this.L.find.props(x, z, Math.min(r, 9), t => { const k = STANDS[t.o.kind]; if (!k) return; let s = this.props.get(t); if (!s) { s = stuff(k, t.x, t.z, { t }); this.props.set(t, s); } s.fallen = this.L.tags(this.L.place(t)).has('fallen'); if (s.fallen || tag && !s.tags.has(tag)) return; const d = Math.hypot(t.x-x, t.z-z); if (d < bd) { bd = d; b = s; } }); return b;
  }
  road(x, z) { return this.g.cars.active.some(c => c.ai && dist2(c.x, c.z, x, z) < 30*30); }
  able(m) { const p = m.p; if (m === this.me || !p) return false; if (m.car) return m.car.ai && !!m.car.v; if (p.crowd !== undefined && p.life?.heat) return false; if (p.animal) { if (m.role === 'dog' && !!p.owner !== m.tags.has('leash')) p.owner ? m.tags.add('leash') : m.tags.delete('leash'); return !p.gone && !p.busy && p.st !== 'flee' && p.d2 < 1600; } return p.alive && !p.gone && !p.inCar && !p.rag && !p.frozen && !p.foe && !p.leap && !(p.busy > p.P.time) && !p.asleep && !p.mission && !p.job && !p.duty && /^(walk|watch|stand|chat|sit|crowd|post)$/.test(p.state) && (!p.own || p.own === 'mind') && (!p.brain || p.brain === this.step || p.state === 'crowd' || !!p.home); }
  /** those who sit or stand in the crowd act from their place */
  fixed(p) { return p.state === 'crowd' ? this.K.tied(p) : !p.animal && (p.state === 'sit' || p.state === 'crowd' || p.state === 'post' || !!p.home || !!p.keep && p.own !== 'mind'); }
  heatAt(x, z) { return this.K.heatAt(x, z); }
  can(m, d, t) { if (t === this.me && (this.g.player.car || !this.g.player.alive || d.id === 'kiss')) return false; if (m.car && (!WHEEL.has(d.id) || d.id === 'getout' && !this.door(m.car))) return false; if (!t || t === m) return true; const D = Math.hypot(t.x-m.x, t.z-m.z); if (m.car) return D < Math.max(d.far, 8)+3; if (t.car && /shove|blow|hug|comfort|kiss|five|dance|help|heal|truce/.test(d.id)) return false; if (this.fixed(m.p) && !/flee|leave/.test(d.id)) return D <= Math.max(1.3, d.far)+.6; return D < (m.p.state === 'crowd' ? d.far > 4 ? 14 : 4.4 : 26); }
  // ------------------------------------------------------------------ doing it
  go(A) {
    const { m, d } = A, p = m.p; A.q = MOVES[d.id] || ['','talk_neutral_1','g']; A.T = this.M.t; A.f = 0; A.stuck = A.side = A.tries = 0; if (m.car) return this.wheel(A); if (m.tags.has('animal')) return this.beast(A);
    if (d.id === 'flee') { const f = A.e.who?.mind && A.e.who !== m ? A.e.who : A.e; this.let(m); if (p.state === 'crowd') { this.say(A); this.K.run(p, f); return .7; } p.P.flee(p, { x:f.x, z:f.z }, 6+R()*7); this.say(A); return .7; }
    if (this.fixed(p)) return this.seated(A); this.take(m); return -1;
  }
  /** from a chair, from behind a counter, out of the crowd: without walking */
  seated(A) { this.perform(A); const s = Math.max(.6, A.end-this.M.t); if (A.arms) this.g.after(s, () => { if (!A.m.p.gone) { A.m.p.hold(null); A.m.p.arms = null; } }); return s; }
  take(m) { const p = m.p; m.wait = 0; if (p.brain === this.step) return; if (p.state === 'crowd') { this.K.take(p); p.own = 'mind'; p.brain = this.step; p.mindOf = m; this.held.push(p); return; } const G = p.co ? null : p.group; if (G && p.state === 'chat') { const i = G.m.indexOf(p); if (i >= 0) G.m.splice(i, 1); p.group = null; if (G.m.length < 2) for (const q of G.m) { q.group = null; q.state = 'watch'; q.until = p.P.time+3+R()*3; q.face = [p.x, p.z]; q.act(null); } else G.k %= G.m.length; } p.act(null); p.hold(null); p.arms = null; p.own = 'mind'; p.brain = this.step; p.state = 'watch'; p.onRoad = true; p.mindOf = m; this.held.push(p); }
  let(m) { const p = m.p; m.follow = null; if (!p || p.brain !== this.step) return; if (p.state === 'crowd') { this.K.back(p); const i = this.held.indexOf(p); if (i >= 0) this.held.splice(i, 1); return; } p.brain = null; p.own = null; p.onRoad = false; if (p.state === 'watch') { p.state = 'walk'; p.edge = null; p.until = 0; p.act(null); p.hold(null); p.arms = null; p.co?.again(p); } const i = this.held.indexOf(p); if (i >= 0) this.held.splice(i, 1); }
  /** one step of somebody who does what he has decided; called by people.js */
  move(p, dt) {
    const m = p.mindOf, A = m.act, T = this.M.t; if (p.state !== 'watch' && p.state !== 'crowd') { if (A && !A.over) this.M.finish(A, false); this.let(m); return; } if (!A || A.over) { if (m.follow) { this.beside(p, m, dt); return; } if (m.foot) { this.back(p, m, dt); return; } p.v = damp(p.v, 0, 8, dt); if (m.face) this.turn(p, m.face.x, m.face.z, dt); if (T > m.wait) this.let(m); return; }
    const t = A.to && A.to !== m ? A.to : null; if (A.f) { p.v = damp(p.v, 0, 9, dt); if (t && A.q[2] !== 'x') this.turn(p, t.x, t.z, dt); if (T >= A.end && !A.live) this.close(A); else if (T > A.end+3) { A.live = false; this.close(A, false); } return; } if (!t) { this.perform(A); return; }
    const near = clamp(Math.min(A.d.far, A.q[0] ? 1.25 : 3.4), .95, 9), dx = t.x-p.x, dz = t.z-p.z, D = Math.hypot(dx, dz) || 1; if (D <= near) { this.perform(A); return; } const run = A.d.run === 1 || D > 9 && m.anger > .5, tv = t.p?.v || 0, sp = Math.max(run ? 3.5 : 1.45+m.anger*.5+m.fear*.4, tv > .4 && tv < 3 ? tv+1 : 0); if (D < 6 && !SNEAK.has(A.d.id)) this.wait(t, 1.2, p); let a = Math.atan2(dx, dz); if (A.side > 0) { A.side -= dt; a += A.sgn*1.25; }
    const x = p.x, z = p.z; p.v = damp(p.v, sp, 7, dt); this.g.combat.slide(p, Math.sin(a)*p.v, Math.cos(a)*p.v, dt); p.yaw = dampAngle(p.yaw, a, 8, dt); if (p.state === 'crowd') this.K.part(p, t.p, dt); if (dt > 0 && Math.hypot(p.x-x, p.z-z) < p.v*dt*.35) { if ((A.stuck += dt) > .3) { A.stuck = 0; A.side = .5+R()*.5; A.sgn = R() < .5 ? -1 : 1; A.tries++; } } if (T-A.T > (run ? 11 : 9) || A.tries > 6) { if (D < near+2.5) this.perform(A); else this.close(A, false); }
  }
  /** somebody who is spoken to stands still and looks */
  wait(t, s, at) { const q = t.p; if (q?.state === 'crowd' && q.brain !== this.step) { q.mood = Math.max(q.mood, .62); q.lookAt(at.x, (at.y ?? 0)+1.6, at.z, s+.6); return; } if (!q?.P || t === this.me || q.brain || q.state !== 'walk' && q.state !== 'watch') return; if (q.state === 'walk' || (q.until || 0) < q.P.time+s*.5) q.P.stop(q, s, at.x, at.z); q.lookAt(at.x, (at.y ?? 0)+1.6, at.z, s); }
  turn(p, x, z, dt) { const dx = x-p.x, dz = z-p.z; if (dx*dx+dz*dz > .02) p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 7, dt); }
  /** the motion, the words, the thing */
  perform(A) {
    if (A.got) { this.close(A); return; } A.f = 1; const { m, d, to, q } = A, p = m.p, T = this.M.t, tp = to?.mind && to !== m ? to : null, thing = to?.thing ? to : null; if (tp) p.lookAt(tp.x, (tp.p.y ?? p.y)+1.55, tp.z, 4); m.face = tp || thing; if (tp && Math.hypot(tp.x-p.x, tp.z-p.z) < 6 && !SNEAK.has(d.id)) this.wait(tp, 3, p);
    if (q[0] && !A.start && !(q[2] === 'd' && tp === this.me)) { const t = tp ? tp === this.me ? 'player' : tp.car || tp.p : thing ? thing.t || thing.L : null; if (t) { A.verb = q[0]; A.live = true; this.busy = A; const s = this.L.act(p, q[0], t, { by:A.e.raw || null }); this.busy = null; if (s > 0) { A.end = T+s; m.wait = A.end+1.5+R()*2; return; } A.live = false; } }
    const said = this.say(A), s = Math.max(1.1, said, Math.min(d.s, 7)); A.end = T+s; m.wait = A.end+1.5+R()*2.5; const c = q[1]; if (!c) return; if (q[2] === 'g' || tp === this.me && q[2] === 'd') p.gesture(q[2] === 'd' ? 'give' : c, { fade:.25 }); else if (q[2] === 'h') { p.hold(c, 'upper'); A.arms = true; } else if (q[2] === 'd') { if (tp && tp !== this.me && !this.fixed(tp.p)) { this.L.meet(this.L.target(p), this.L.target(tp.p), .55); this.L.move(tp.p, c, { s:Math.min(s, 3) }); } this.L.move(p, c, { s:Math.min(s, 3) }); } else this.L.move(p, c, { s:q[2] === 'l' ? s : undefined, arms:this.fixed(p) }); this.show(A);
  }
  /** words to the player are an answer when he had a part in the chain; otherwise the gate for unasked words decides (life/present.js) */
  due(m, c) { if (c ? c.log.some(l => l.who === this.me) : this.M.chains.some(c => c.who.has(m) && c.log.some(l => l.who === this.me))) this.g.present?.due(m.p); }
  /** what one says while doing it; seconds */
  say(A) { const { m, d, to } = A, q = A.q || MOVES[d.id] || ['','','','']; if (!m.p?.speak) return 0; if (to === this.me && A.c) this.due(m, A.c); m.p.mood = clamp(.12+m.anger*.9); const k = `do_${d.id} dm_${d.id} do_${d.say} dm_${d.say} ${q[3] || ''}${A.e?.who === this.me && MIND_IT.test(d.id) ? ' you_did' : ''}`; return this.L.say(m.p, k, 0, to?.mind && to !== m ? to === this.me ? 'player' : to.p : null) || 0; }
  words(m, kinds, to) { if (to === this.me && m?.p && m.p.d2 < 400) this.due(m); return m?.p?.speak && kinds ? this.L.say(m.p, kinds, 0, to === this.me ? 'player' : to?.p) : 0; }
  /** things change hands where one can see it */
  show(A) { const g = A.what, m = A.m, t = A.to; if (!g || g.thing || !REAL[g]) return; if (/gift|lend|share|returnit/.test(A.d.id) && t?.p && t !== this.me && t.p.wear) this.g.after(.7, () => { if (!t.p.gone && t.p.alive) { this.bare(m, g); this.L.take(t.p, REAL[g]); } }); else if (A.d.id === 'splash' || A.d.id === 'hurl') this.fling(m, g, t); }
  /** out of the hand */
  bare(m, g) { if (!m.p || m.car) return; const h = this.L.hand(m === this.me ? 'player' : m.p); if (h && HOLDS[h.model] === g) { this.L.hands.lose(h); return; } const W = m.p.wear, i = W ? W.findIndex(w => HOLDS[w[0]] === g) : -1; if (i >= 0) W.splice(i, 1); }
  fling(m, g, t) { this.bare(m, g); const p = m.p, s = .45, q = this.L.thing(REAL[g] || 'cup'); if (!q || !t) return; this.L.hands.drop(q, p.x, (p.y || 0)+1.4, p.z, [(t.x-p.x)/s, 1.4, (t.z-p.z)/s], h => { if (GOODS[g]?.set.has('drink')) { this.wet(t, g); this.L.hands.lose(h); this.L.drop('cup', h.x, h.y, h.z); } }); }
  wet(t, g) { const F = this.g.particles, y = (t.p.y ?? 0)+1.15; F?.emit('water', t.x, y, t.z, 10, [0, .8, 0], 1.3, { size:.4 }); this.g.sound.event?.('impact.plastic', { x:t.x, y, z:t.z, k:.4 }); t.p.gesture?.('hit_react', { mask:'upper', fade:.12 }); }
  close(A, ok = true) { const p = A.m.p; if (A.got) { A.over = true; A.m.act = null; A.m.wait = this.M.t+6; A.got(ok ? A.m : null); return; } if (A.arms) { p.hold?.(null); p.arms = null; } if (A.m.foot) A.m.foot.till = this.t+3+R()*3; this.M.finish(A, ok); }
  // ------------------------------------------------------------------ somebody at the wheel
  wheel(A) { const { m, d } = A, c = m.car; if (d.kind === 'horn') { this.hoot(c); c.mood = 1; return .8; } if (d.id === 'getout' && this.out(m)) { this.say(A); m.p.gesture('talk_what', { mask:'upper', fade:.2 }); return 2.4; } c.held = Math.max(c.held || 0, this.g.time+(d.id === 'getout' ? 7+R()*5 : 2.5)); if (d.id !== 'getout' && c.drv) { const k = `do_${d.id} dm_${d.id} ${(A.q[3] || '')}${/insult|shout|threat|accuse|blame|demand|complain|mimic|tease|boo/.test(d.id) ? ' retort' : ''}`, T = this.g.scape?.talk, p = c.ghost ||= { id:9e5+(c.id || 0)*2, c, sex:m.sex, av:c.drv.av, mood:.8, height:1.5, get x() { return c.x; }, get y() { return (c.v?.y ?? c.y ?? 0)-.2; }, get z() { return c.z; } }, l = T?.L.pick(k.split(' '), p, T.ctx(p, A.to), T.V); if (l) T.line(p, l, A.to?.sex, null); } return Math.min(3, d.s); }
  /** the place beside the driver's door, null = nobody can get out of this one */
  door(c) { const v = c.v; if (!v?.model || !c.drv && !c.out || c.duty || c.mission || /bus|bike|scooter|police|ambulance|sherut/.test(c.type)) return null; const k = v.model.wid/2+.55, f = v.model.seats?.[0]?.z ?? .3; return [v.x+v.rx*k+v.fx*f, v.z+v.rz*k+v.fz*f]; }
  /** the driver gets out in the middle of the road; the car waits until he is back, and so does everybody behind it */
  out(m) {
    const c = m.car, q = c && !c.out && this.door(c), w = c?.drv; if (!q || !w?.av || Math.abs(c.v.speed || 0) > 2) return false;
    const P = this.g.people, p = P.add(w.av, { state:'watch' }); p.k = w.k; p.x = q[0]; p.z = q[1]; p.yaw = Math.atan2(c.v.rx, c.v.rz); p.y = this.g.phys.floor(p.x, p.z, (c.v.y || 0)+1.5, 4) ?? c.v.y; p.until = 1e9; m.foot = { c, w, was:m.p, till:this.t+4, k:0 }; c.out = p; c.drv = null; m.car = null; m.p = p; this.minds.set(p, m); this.afoot.push(m); this.take(m); return true;
  }
  /** nothing more to say: back to the car */
  back(p, m, dt) {
    const F = m.foot, q = this.door(F.c); if (!q || !F.c.ai) { this.robbed(m); return; } if (this.t < F.till || this.M.t < m.wait) { p.v = damp(p.v, 0, 8, dt); if (m.face) this.turn(p, m.face.x, m.face.z, dt); return; }
    const dx = q[0]-p.x, dz = q[1]-p.z, D = Math.hypot(dx, dz) || 1e-6; if (D < .4 || (F.k += dt) > 14) { this.enter(m); return; } p.v = damp(p.v, 1.9, 6, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 7, dt); this.g.combat.slide(p, dx/D*p.v, dz/D*p.v, dt);
  }
  enter(m) { const F = m.foot, p = m.p, c = F.c; m.foot = null; const i = this.held.indexOf(p); if (i >= 0) this.held.splice(i, 1); p.brain = null; if (!p.gone) this.g.people.remove(p); c.out = null; c.drv = F.w; c.held = 0; m.p = F.was; m.car = c; }
  /** the car is gone: he stays in the street */
  robbed(m) { m.foot.c.out = null; m.foot = null; m.wait = 0; }
  /** the cars of all who have got out stand still; whoever ran away comes back later, whoever is far from the player is simply back at the wheel */
  waiting() {
    for (let i = this.afoot.length-1; i >= 0; i--) { const m = this.afoot[i], F = m.foot, p = m.p; if (!F) { this.afoot.splice(i, 1); continue; } const c = F.c; if (c.gone || !c.ai || !c.v) { this.robbed(m); continue; } if (p.gone) { this.enter(m); continue; } c.held = this.g.time+3; if (p.brain !== this.step && p.alive && !p.rag && p.state === 'walk') { F.till = 0; this.take(m); } }
  }
  hoot(c) { this.g.sound.event?.(/bus|truck/.test(c.type) ? 'horn.big' : /scooter|motor|bike/.test(c.type) ? 'horn.small' : 'horn.car', { x:c.x, y:(c.y || 0)+.8, z:c.z, id:c.id, vol:.95 }); }
  // ------------------------------------------------------------------ cats and dogs: their own motions (life/animals.js)
  beast(A) { const id = PAWS[A.d.id] || A.d.id, t = A.to && A.to !== A.m ? A.to : A.e, s = this.L.animalDo(A.m.p, id, null, { to:t }); if (s > 0 && id === 'grabfood' && A.to?.p) this.g.after(Math.max(.2, s-1.4), () => { if (!A.to.p.gone) this.bare(A.to, A.what); }); return s; }
  /** somebody has caught the dog: back to whoever holds the leash */
  caught(m, M) { const a = M.p, o = M.owner?.p; if (!a?.go || !o || o.gone) return; const back = () => { if (a.gone || o.gone || a.owner) return; a.owner = o; o.dog = a; a.home = null; a.st = 'follow'; a.pose = 'stand'; a.v = 0; }; if (dist2(a.x, a.z, o.x, o.z) < 9) back(); else a.go(o.x, o.z, 4, back); }
  // ------------------------------------------------------------------ what the rules tell the street
  /** something has happened: what one sees of it besides the deed itself */
  told(e) {
    const w = e.who, t = e.to; e.at = this.M.t; if (!e.step) e.h = this.g.sky.hours; this.K.spread(e); if (e.raw) return; const k = e.kind, on = t || w; this.g.emit('event', { kind:k, x:e.x, y:on?.p?.y ?? this.g.player.pos.y, z:e.z, k:e.k, r:e.r, who:this.body(w), to:this.body(t), what:e.what?.what || e.what || null, tags:e.tags ? [...e.tags].join(' ') : '', by:e.by?.raw || null, verb:null, t:null, ok:true, n:1, seen:true, taken:true, mine:e }); if (k === 'spill' && !e.start) { if (t) this.wet(t, e.what); const c = REAL[e.what]; if (c && on) this.L.drop('cup', on.x+(R()-.5), on.p.y, on.z+(R()-.5)); } else if (k === 'roll' && on) { this.bare(on, e.what); const id = REAL[e.what] || 'orange', n = id === 'orange' ? 7 : 4; for (let i = 0; i < n; i++) { const q = this.L.thing(id); if (q) this.L.hands.drop(q, on.x, (on.p.y || 0)+1.1, on.z, [(R()-.5)*4.4, 1+R()*1.6, (R()-.5)*4.4]); } } else if (k === 'topple' && e.what?.t && w?.p && !w.car && w !== this.me) { const s = e.what; if (!this.L.tags(this.L.place(s.t)).has('fallen')) { this.echo = { p:w.p, x:s.x ?? w.x, z:s.z ?? w.z, till:this.t+3 }; this.L.act(w.p, 'kick', s.t, { force:true }); } } else if (k === 'broken' && on) this.g.sound.event?.('break.glass', { x:on.x, y:1, z:on.z, k:.5 });
    if (w?.car) { if (k === 'jam' || k === 'brake') w.car.held = this.g.time+(k === 'jam' ? 8 : 2.5); else if (k === 'horn' && !e.deed) this.hoot(w.car); } if (t === this.me && w && w !== this.me) this.offer(e); if (k === 'arrive' && w?.p?.speak) this.words(w, w.role === 'mum' ? 'dm_mum' : w.role === 'cousin' ? 'dm_cousin' : w.role === 'police' ? 'pol_plain' : '', e.by?.who); const o = OOPS[k]; if (o?.[0] === '>') { if (t?.p?.speak) this.words(t, o.slice(1), w); } else if (o && !e.deed) { const v = k === 'fall' || k === 'loose' ? w?.owner || w : e.acc && w && w !== this.me ? w : t; if (v?.p?.speak) this.words(v, o, v === t ? w : t); }
  }
  body(m) { return !m ? null : m === this.me ? 'player' : m.car || m.p; }
  /** somebody wants something from the player: he decides, and his answer goes through the same rules as everybody's */
  offer(e) {
    const q = OFFERS[e.deed || e.kind], K = this.L.reach_, c = e.chain, P = this.g.player, p = e.who?.p; if (!q || !p?.P || K.q || P.car || !P.alive || this.asked > this.t || this.g.combat.me.tense > 0 || dist2(p.x, p.z, P.pos.x, P.pos.z) > 36) return; this.asked = this.t+18; c.open++; const end = f => () => { c.open--; f?.(); };
    K.ask(q[0], q[1].filter(a => !(a[2] > P.money)).map(([t, id, n]) => ({ he:t[0], en:t[1], run:end(() => { if (n) P.money = Math.max(0, P.money-n); this.mine(e, id); }) })), { s:9, at:p, no:end() });
  }
  mine(e, id) {
    const t = e.who, p = t.p; if (p.gone || !p.alive) return; if (id[0] === '+') { this.L.act('player', id.slice(1), p, { by:e, force:true }); return; }
    const d = this.M.by[id], q = MOVES[id], A = { m:this.me, d, to:t, e, c:e.chain, k:d.k, what:this.M.tool(d, this.me, t, e), s:0 }; this.L.move('player', q[1] || 'talk_neutral_1', { arms:1 }); this.L.say('player', `dm_${id} do_${id} ${q[3] || ''}`, 0, p); this.wait(t, 3, this.me); if (e.chain.end) A.e = { ...e, chain:null }; this.M.done(A);
  }
  silent(m, e) { const q = e.raw; if (q?.who === 'player' && q.to === m.p && q.t && q.verb) { const v = this.L.verb(q.verb, q.t, this.L.me); if (v?.ans) plain(this.L, q, v, q.t, this.L.me, 0); } }
  ended(c) { const g = this.g, n = c.log.length; if (n < 2) return; const e = c.first, S = this.street(e.x, e.z), h = clock(e.h ?? g.sky.hours); this.stories.push({ n, who:c.who.size, x:Math.round(e.x), y:Math.round(-e.z), hour:h, place:S || null, he:story(c, 0), en:story(c, 1), kinds:c.log.map(q => q.deed || q.kind), end:c.end }); if (this.stories.length > 40) this.stories.shift(); }
  /** heads turn, the curious stop */
  street(x, z) { const G = this.g.graph, S = G.streetAt(x, z); if (S) return S; const n = G.nearest(x, z, undefined, 140, l => G.names[l.name][0]); return n ? G.names[n.l.name] : null; }
  look(m, e, s) { const p = m.p; if (p?.state === 'crowd' && p.brain !== this.step) { if (s > .1) { p.mood = Math.max(p.mood, .6); p.lookAt(e.x, (e.to?.p?.y ?? p.y ?? 0)+1.35, e.z, 1.6+s*2); } return; } if (!p?.lookAt || m === this.me || p.brain && p.brain !== this.step) return; if (s > .1) p.lookAt(e.x, (e.to?.p?.y ?? p.y ?? 0)+1.35, e.z, 1.4+s*2); if (s > .28 && p.state === 'walk' && !p.brain && p.curious > .5 && R() < s*.8) p.P.stop(p, 2+s*4, e.x, e.z); }
  fell(m, A) { const p = m.p, P = p.P; if (!P || p.rag || p.state === 'down' || m === this.me) return; const v = Math.max(.8, p.v || 0), y = p.yaw; if (this.g.player.car && p.d2 > 3600) return; P.down(p, [Math.sin(y)*v, .35, Math.cos(y)*v], [Math.cos(y)*1.1, 0, -Math.sin(y)*1.1]); }
  spent(m, g) { if (!this.busy) this.bare(m, g); }
  drop(m, g) { if (!REAL[g]) return null; const p = m.p, L = this.L.drop(REAL[g], p.x-Math.sin(p.yaw || 0)*.5, p.y, p.z-Math.cos(p.yaw || 0)*.5, { owner:p }); if (!L) return null; m.lose(g); this.bare(m, g); L.keep = true; const s = stuff(g, L.x, L.z, { owner:m, own:true, tags:new Set([...GOODS[g].set, 'dropped']), L }); this.low.push(s); return s; }
  gone(s) { s.gone = true; if (s.L && !s.L.held) this.L.hands.lose(s.L); }
  /** two who go on together: they stand and talk for a while, then walk off side by side; neither begins anything new soon */
  pair(a, b) {
    a.began = b.began = this.t+60; const p = a.p, q = b.p, ok = () => !p.gone && !q.gone && !p.rag && !q.rag && !a.act && !b.act && this.able(a) && this.able(b); if (p?.state === 'crowd' || q?.state === 'crowd') { this.g.after(.1, () => { if (this.K.C && ok()) { this.let(a); this.let(b); this.K.chat(p, q); } }); return; } if (!p?.P || !q?.P || this.fixed(p) || this.fixed(q) || p.co || q.co) return;
    this.g.after(.1, () => { if (!ok() || p.co || q.co) return; for (const m of [a, b]) { this.let(m); m.p.act(null); m.p.hold(null); m.p.arms = null; m.p.state = 'chat'; m.p.edge = null; } p.yaw = Math.atan2(q.x-p.x, q.z-p.z); q.yaw = p.yaw+Math.PI; const C = this.co.make([p, q], 'met', { state:'stand', at:[(p.x+q.x)/2, (p.z+q.z)/2] }); C.a0 = Math.atan2(p.x-q.x, p.z-q.z); C.next = p.P.time+12+R()*14; });
  }
  /** m walks beside o for some seconds */
  follow(m, o, s, side = R() < .5 ? .62 : -.62) { this.take(m); m.follow = { o, until:this.M.t+s, side }; m.wait = this.M.t+s; }
  beside(p, m, dt) {
    const F = m.follow, o = F.o.p; if (this.M.t > F.until || o.gone || !o.alive || o.rag || o.state !== 'walk' && o.state !== 'watch') { m.follow = null; m.wait = 0; return; } const s = Math.sin(o.yaw), c = Math.cos(o.yaw), dx = o.x+c*F.side-p.x, dz = o.z-s*F.side-p.z, D = Math.hypot(dx, dz) || 1e-6, v = Math.min(3.4, (o.v || 0)+(D-.12)*1.5); p.v = damp(p.v, D < .12 && !(o.v > .1) ? 0 : Math.max(0, v), 7, dt);
    if (p.v > .05) this.g.combat.slide(p, (D > .5 ? dx/D : s*.75+dx*.8)*p.v, (D > .5 ? dz/D : c*.75+dz*.8)*p.v, dt); p.yaw = dampAngle(p.yaw, D > .6 ? Math.atan2(dx, dz) : o.yaw, 6, dt);
  }
  /** the police lead somebody away */
  did(A) { if (A.m.p?.state === 'crowd') { if (A.d.id === 'escort') this.K.escort(A); else if (A.d.id === 'leave') { const m = A.m, x = A.e.x, z = A.e.z; this.g.after(.5, () => { if (m.p.gone || m.act) return; this.let(m); this.K.away(m.p, x, z); }); } } if (A.d.id === 'arrest' && A.to?.p?.state === 'crowd') { const p = A.to.p, k = this.g.rally?.cops; this.g.after(1.4, () => { if (!p.gone && p.state === 'crowd') { this.let(A.to); k?.lead?.(p); } }); return; } if (A.d.id !== 'arrest' || !A.to?.p?.P || A.to === this.me) return; const cop = A.m, m = A.to; this.g.after(1.2, () => { if (cop.p.gone || !this.able(m) || !this.able(cop)) return; this.let(cop); this.follow(m, cop, 90); m.p.hold('cuffed', 'arms'); m.p.arms = 'cuffed'; }); }
  exit(m) { if (m.p?.P && !m.car) { m.wait = 0; m.face = null; } }
  money(A) { if (A.to === this.me) this.L.earn(A.d.kind === 'pay' ? 50 : 0); }
  cleaned(m) { let n = 0; for (const t of [...this.L.loose]) if (!t.keep && !t.held && !t.owner && dist2(t.x, t.z, m.x, m.z) < 16 && n++ < 8) this.L.hands.lose(t); }
  /** somebody was called: he comes on foot from where the player does not look */
  come(role, m, f) {
    if (m.p?.crowd !== undefined && this.K.C && !this.K.C.small) return this.K.come(role, m, f);
    const g = this.g, P = g.people, cop = role === 'police', L = P.B.ready.filter(a => cop ? /^police/.test(a.id) : role === 'mum' ? a.sex === 'f' && a.tags.includes('older') : !/^(police|medical|construction|delivery)/.test(a.id) && !a.tags.includes('older')); if (!L.length || !g.city) { f(null); return null; } const cam = g.R.cam.position; let x = 0, z = 0, ok = false; for (let i = 0; i < 14 && !ok; i++) { const a = R()*6.283, d = 20+R()*9; x = m.x+Math.sin(a)*d; z = m.z+Math.cos(a)*d; const y = g.phys.floor(x, z, g.city.T(x, z)+1.4, 2.6); ok = y !== null && Math.abs(y-g.city.T(x, z)) < .5 && dist2(x, z, cam.x, cam.z) > 12*12 && g.phys.clear?.(x, y+1, z, m.x, (m.p.y || 0)+1, m.z) !== false; }
    if (!ok) { f(null); return null; } const p = P.add(L[R()*L.length|0], { state:'watch', until:1e9 }); p.x = x; p.z = z; p.yaw = Math.atan2(m.x-x, m.z-z); const n = this.of(p); n.role = role; if (!cop) n.name = null; for (const t of role === 'mum' ? ['old'] : []) n.tags.add(t); this.take(n); const A = n.act = { m:n, d:{ id:'come', far:2.2, s:1, run:cop ? 0 : 1, does:[] }, q:['','','x'], to:m, f:0, T:this.M.t, stuck:0, side:0, tries:0, got:f, e:{} }; this.coming.push(A); return null;
  }
  // ------------------------------------------------------------------ what happens in the game
  /** nothing special between him and the player: neither anger nor friendship, and he is not in the middle of something */
  plain(p) { const m = p && this.of(p); return !!m && !m.act && Math.abs(m.tie(this.me)) < .3; }
  /** a message of the bus: a deed of the player, of life, of a scene, or the end of a deed of my own */
  hear(e) {
    if (e.mine || !this.on) return; const k = kindOf(e.kind); if (!k) return; if (e.pass || k === 'greet' && e.who === 'player' && e.verb === 'greet' && this.plain(e.to)) { const m = this.of(e.to), ev = { kind:k, x:e.x, z:e.z, k:.2, r:3, who:this.me, to:m, v:KIND[k].v }; if (m) this.M.touch(m, 1, ev); return; } /* a hello in passing: felt, and already answered */ const who = this.of(e.who), to = this.of(e.to); this.y = e.y; const E = this.echo; if (E && this.t < E.till && (e.who === E.p || !e.who && dist2(e.x, e.z, E.x, E.z) < 30) && /topple|broken/.test(k)) { e.seen = e.taken = true; return; } // the sound of what the rules have already told
    const A = who?.act || (this.busy?.m === who ? this.busy : null); if (A?.live && A.verb === e.verb && e.who !== 'player') { e.seen = e.taken = true; A.live = false; A.raw = e; if (typeof e.what === 'string') { const g = Object.keys(REAL).find(q => REAL[q] === e.what); if (g) A.what = g; } const no = e.ok === false && to && /hug|five|shake|dance|calm/.test(e.verb); A.d.does && this.M.finish(A, !no); if (no) { (who.no ||= new Set()).add(to.id); const tr = { kind:'try'+/hug|five|shake|dance|calm/.exec(e.verb)[0], x:e.x, z:e.z, k:.2, who, to, by:A.e }; this.M.event(tr); this.M.event({ kind:'refuse', x:e.x, z:e.z, k:.3, who:to, to:who, by:tr.chain ? tr : A.e }); this.words(to, 'do_refuse', who); } return; }
    const ev = { kind:k, x:e.x, z:e.z, k:e.k, r:e.r, who, to, what:typeof e.what === 'string' ? Object.keys(REAL).find(q => REAL[q] === e.what) || e.what : e.what?.L ? e.what : null, tags:null, by:e.by?.mine || (e.by?.chain ? e.by : null), acc:!!e.acc, raw:e }; e.mine = ev; if (e.what === 'wallet' && e.kind === 'lost') ev.what = e.what;
    if (!ev.by && !/^(rain|panic|death|weapon)$/.test(k)) for (const c of this.M.chains) if (to && c.who.has(to) || who && who !== this.me && c.who.has(who)) { for (let i = c.log.length-1; i >= 0; i--) { const l = c.log[i]; if (l.who === to || l.to === to || l.who === who || l.to === who) { ev.by = l; break; } } if (ev.by) break; }
    const M = this.M, t = this.last ||= {}, soft = (e.k ?? .4) < .3, far = dist2(ev.x, ev.z, this.g.player.pos.x, this.g.player.pos.z) > 45*45; if (far && !ev.by || e.seen && e.taken || (t[k] || -99)+(soft ? 9 : 2.5) > M.t && e.who !== 'player' && !ev.by || M.chains.length >= this.max+(soft ? 0 : 1) && !ev.by) { ev.v = KIND[k].v; ev.r ??= KIND[k].r; this.all(ev.x, ev.z, ev.r, (m, d) => M.touch(m, d, ev)); return; }
    t[k] = M.t; if (e.who === 'player') ev.wait = Math.max(0, this.L.me.busy-this.L.time)*.85-(e.verb === 'greet' ? .35 : 0); if (to && to !== this.me && this.able(to)) e.taken = true; e.seen = true; M.event(ev);
  }
  // ------------------------------------------------------------------ beginnings by chance
  /** the street is alive: now and then something happens to somebody near the player */
  begin(kind) {
    const P = this.g.player.pos, E = this.g.R.cam.matrixWorld.elements, N = [], Q = [], rally = this.K.here(); if (rally) { if (kind === 'strayed' || !kind && R() < .09 && !this.lastKinds.includes('strayed')) { if (this.K.stray(STARTS.find(s => s.kind === 'strayed'))) { this.lastKinds.push('strayed'); return true; } if (kind) return false; } for (const p of this.K.crew()) { const m = this.of(p); if (m && !m.act && this.able(m) && !this.M.chains.some(c => c.who.has(m))) N.push(m); } } else for (const p of this.g.people.near) if (p.d2 > 6 && p.d2 < 1100 && !this.deep(p) && Math.abs((p.y ?? P.y)-P.y) < 2.5) { const m = this.of(p); if (m && !m.act && this.able(m) && !this.M.chains.some(c => c.who.has(m))) N.push(m); } if (!rally) for (const a of this.L.animals) if (a.d2 < 700) { const m = this.of(a); if (!m.act && this.able(m) && !this.M.chains.some(c => c.who.has(m))) N.push(m); } if (N.length < 2) return false; // whoever began something lately does not begin again
    for (const m of N) { let n = 0; for (const q of N) if (q !== m && dist2(q.x, q.z, m.x, m.z) < 90) n++; const dx = m.x-P.x, dz = m.z-P.z, d = Math.hypot(dx, dz); Q.push(Math.min(n, 4)*.24+(-(dx*E[8]+dz*E[10])/d > .4 ? .5 : 0)-Math.abs(d-9)*.03+R()*.5); } // where others are around and the player can see it
    const L = STARTS.filter(s => OPEN[s.kind] !== undefined && (rally ? s.at === 'rally' || !NOT.has(s.kind) : !s.at) && (kind ? s.kind === kind : !this.lastKinds.includes(s.kind))); if (!L.length) return false; const wt = s => s.w*(s.to ? 2 : 1)*(rally && !s.at ? .3 : 1); let n = 0; for (const s of L) n += wt(s); for (let k = 0; k < 8; k++) { // done to somebody: he will answer
      let h = R()*n, s = L[0]; for (const q of L) if ((h -= wt(q)) <= 0) { s = q; break; } const legs = OPEN[s.kind], W = words(s.who), T = words(s.to); let a = null, as = -9, b = null, bd = 9; N.forEach((m, i) => { if (Q[i] > as && !(m.began > this.t-150) && !(legs && this.fixed(m.p)) && this.suits(m, W, null, s)) { as = Q[i]; a = m; } }); if (!a) continue;
      if (s.to) { if (rally) bd = this.fixed(a.p) ? 2 : 3.6; for (const m of N) { const d = Math.hypot(m.x-a.x, m.z-a.z)+R()*(rally ? .8 : 2); if (m !== a && d < bd && this.suits(m, T, a) && !(this.fixed(a.p) && d > 4)) { bd = d; b = m; } } if (!b) continue; }
      const H = /has:(\w+)/.exec(s.to || '') || /has:(\w+)/.exec(s.who || ''), own = H && /has:/.test(s.to || '') ? b : a; let what = H ? own.holds(H[1]) : s.kind === 'music' ? a.holds('music') : s.thing ? this.thing(a.x, a.z, 8, null, s.thing) : null; if ((H || s.thing || s.kind === 'music') && !what || H && !REAL[what] && !HELD.has(what) || what && what === s.not) continue; this.start(s, a, b, what); return true; }
    return false;
  }
  suits(m, L, o, s) { if (s?.news !== undefined && !(m.news && (!s.news || m.news.k === s.news))) return false; for (const s of L) { const no = s[0] === '!', w = no ? s.slice(1) : s, y = w === 'person' ? !m.tags.has('animal') : w === 'couple' ? m.partner === o : w === 'date' ? !!m.partner : w.startsWith('has:') ? !!m.holds(w.slice(4)) : m.tags.has(w); if (y === no) return false; } return true; }
  start(s, a, b, what) {
    const k = s.kind, ev = { kind:k, x:a.x, z:a.z, k:(s.k || .5)*(.85+R()*.4), who:a, to:b, what, acc:!!s.acc, by:null }; if (s.news !== undefined) { const n = ev.news = a.news; ev.k = .45+Math.min(.25, n.w*.2); a.tags.delete('news'); let q = null, bd = 25; for (const p of this.g.people.near) { const d = dist2(p.x, p.z, a.x, a.z); if (p !== a.p && d < bd && p.alive && !p.gone && (p.group === a.p.group && p.group ? true : k !== 'phonerow')) { bd = d; q = p; } } a.face = q ? this.of(q) : null; } if (/unseen/.test(s.does || '')) ev.tags = new Set(['unseen']); this.y = a.p.y; const d = this.M.by[k] || { id:k, kind:k, at:'who', far:b ? 1.1 : 3, s:k === 'weird' || k === 'cry' ? 4 : 1.2, does:[], say:k, run:0 }; const go = ev.go = () => { ev.x = a.x; ev.z = a.z; for (const f of (s.does || '').split(' ')) switch (f) { case 'spend': (b?.holds && b.has.includes(what) ? b : a).lose(what); this.bare(b && b.has.includes(what) ? b : a, what); break; case 'wet': b.wet = this.M.t+90; break; case 'mydown': a.down = this.M.t+3; this.fell(a); break; case 'give': a.lose(what); b.has.push(what); break; case 'dropit': ev.what = this.drop(a, what); break; case 'take': b.lose(what); a.has.push(what); a.found = { thing:true, what, owner:b, own:true, tags:GOODS[what].set, id:'g'+a.id }; break; } };
    if (k === 'fall' || k === 'lost' || k === 'misplaced') { go(); if (k !== 'fall' && !ev.what) return; if (k === 'misplaced') this.words(a, 'dm_misplaced', null); this.M.event(ev); return; } const A = { m:a, d, to:b || (what?.thing ? what : null), q:ev.news ? ['', k === 'goodnews' ? 'talk_excited' : k === 'phonerow' ? 'phone_talk' : k === 'badnews' ? 'facepalm' : 'talk_neutral_1', k === 'phonerow' ? 'h' : 'g', 'cl_'+ev.news.id] : MOVES[d.id] || (k === 'weird' ? ['', ['dance_cool','hora_l','drum','fid_stretch'][R()*4|0], 'l'] : k === 'cry' ? ['','facepalm','l'] : k === 'litter' ? ['','throw_low','a'] : ['','stumble','a']), f:0, T:this.M.t, stuck:0, side:0, tries:0, what, start:ev, c:null, e:{} }; a.began = this.t; this.lastKinds.push(k); if (this.lastKinds.length > 6) this.lastKinds.shift(); a.act = A; if (a.p.animal) { const s = this.beast(A); if (s > 0) this.g.after(s, () => A.over || this.close(A, a.act === A)); else if (s === -2) this.close(A, false); return; } if (this.fixed(a.p)) { const s = this.seated(A); this.g.after(s*.6, () => this.M.finish(A, a.act === A)); } else this.take(a);
  }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    if (dt <= 0 || !this.on) return; const t0 = performance.now(), T = this.t += dt, M = this.M; this.y = this.g.player.pos.y; if ((this.cnt = (this.cnt || 0)+1)%40 === 0) { let n = 0; for (const p of this.g.people.near) if (p.d2 < 625) n++; this.wide = clamp(18/(n+1), 1, 1.8); } this.g.sky.night !== undefined && (M.night = this.g.sky.night > .5 ? 1 : 0); this.ears.update(dt);
for (let i = this.coming.length-1; i >= 0; i--) { const A = this.coming[i]; if (A.over || A.m.p.gone) { this.coming.splice(i, 1); if (!A.over) { A.over = true; A.got(null); } } } M.update(T);
    this.co.update(dt); this.talk.update(dt); this.eaves.update(dt); this.again.update(dt); this.K.update(dt); for (let i = this.held.length-1; i >= 0; i--) { const p = this.held[i]; if (p.gone || !p.alive || p.brain !== this.step) { this.held.splice(i, 1); const A = p.mindOf?.act; if (A && !A.over) this.close(A, false); } } // taken away by a car, a fight or a scene
    if (this.afoot.length) this.waiting(); this.kit(); if ((this.next -= dt) <= 0) { const [a, b] = PACE.every; this.next = a+R()*(b-a); if (M.chains.length < this.max && !this.g.player.car && !this.g.missions?.busy && !this.g.life.reach_.q && !(this.g.combat.me.tense > 0)) { if (!this.begin()) this.next = 5; } }
    this.far(); this.ms = this.ms*.98+(performance.now()-t0)*.02;
  }
  /** what people carry in their hands: given while they are far away */
  kit() {
    const V = this.g.people.near; if (V.length) this.of(V[this.vi = ((this.vi || 0)+1)%V.length]); const N = this.g.people.list; // minds are made one by one, before they are needed
    if (!N.length || !this.g.things.items) return; const p = N[this.ki = ((this.ki || 0)+1)%N.length]; if (p.kit || p.state !== 'walk' || p.arms || p.brain || p.keep) return; if (p.d2 < 900 && p.d2 > 0) return; p.kit = 1; if ((p.wear || []).some(w => /^hand/.test(w[1]))) return;
    const h = hash(p.id, 91), e = this.g.sky.hours > 18 || this.g.sky.hours < 4; let n = 0; for (const q of CARRY) if (h < (n += e ? q[2] : q[1])) { this.L.take(p, q[0]); return; }
  }
  /** somewhere else in the city, as numbers only, a little every frame: one story more for the gossip and the news */
  far() {
    let Q = this.away; if (!Q) { if (this.t < this.farT) return; const [a, b] = PACE.far; this.farT = this.t+a+R()*(b-a); const r = rng(Math.floor(R()*1e9)), P = Object.keys(PLACES), S = new Street(P[r()*P.length|0], r); Q = this.away = { S, F:new Minds(S, r), t:0, k:0 }; S.ended = c => { if (c.log.length > 3) { this.tales.push({ he:story(c, 0, S.P), en:story(c, 1, S.P), n:c.log.length, t:this.t }); if (this.tales.length > 12) this.tales.shift(); } }; }
    if (Q.k >= 0) { if (Q.S.start(Q.F)) Q.k = -1; else if (++Q.k > 6) this.away = null; return; } Q.t += .4; Q.S.update(Q.t); Q.F.update(Q.t); if (!Q.F.chains.length || Q.t > 240) this.away = null;
  }
}
