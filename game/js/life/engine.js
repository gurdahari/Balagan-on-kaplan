// Everything can be done to everything, by everybody: targets with tags, verbs as plain data (data/life.js), one event for every deed. The interface is explained in docs/INTERACTIONS.md.
import { clamp, dampAngle } from '../core/util.js';
import { lang, store } from '../core/i18n.js';
import { gendered } from '../actors/people.js';
import { VERBS, ITEMS, WHO, CARS, GOODS } from '../../data/life.js';
import { Target, Thing } from './target.js';
import { Finder } from './find.js';
import { DO } from './verbs.js';
import { answer, witness, will } from './react.js';
import { Hands } from './hands.js';
import { Reach } from './reach.js';
import { Present } from './present.js';
import { Animals } from './animals.js';
const ALL = Object.values(VERBS), NONE = [], GROUP = /older|business|delivery|construction|medical|sports|police/;
/** words for the player: [he, en] or {he, en}; {a|b} = a man | a woman speaks, <a|b> = to a man | to a woman */
export const say2 = (q, me = 'm', you = 'm') => { const s = Array.isArray(q) ? q[lang() === 'en' ? 1 : 0] : q?.[lang()] ?? String(q ?? ''); return gendered(s, me).replace(/<([^<>|]*)\|([^<>]*)>/g, (_, a, b) => you === 'f' ? b : a); };
/** kinds of people by the words of their avatar */
const KIND = [['old','older'], ['business','business'], ['courier','delivery'], ['builder','construction'], ['medic','medical'], ['sporty','sports'], ['police','police']];
/** nothing mean is ever done to somebody who has no home */
const MEAN = new Set(['pocket','shove','trip','hit','insult','tease','threaten','mimic','film','police','throwat','complain','photo']);
export class Life {
  constructor(g) {
    this.g = g; this.n = 0; this.first = []; this.spots = new Set(); this.loose = []; this.animals = []; this.tg = new WeakMap(); this.held = new Map(); this.heard = {}; this.focus = null; this.last = null; this.me = new Target('person', g.player, WHO.me, ['person','me','man','self']); this.find = new Finder(this); this.hands = new Hands(this); this.reach_ = new Reach(this); this.pets = new Animals(this); this.present = new Present(this);
    this.day = store.get('day', 6); this.h0 = g.sky.hours; g.on('event', e => { this.last = e; for (const f of this.heard[e.verb] || NONE) f(e); });
  }
  get time() { return this.g.time; }
  get hour() { return this.g.sky.hours; }
  // ------------------------------------------------------------------ targets
  /** the target of a person, car, animal, 'player' */
  target(o) {
    if (!o) return null; if (o instanceof Target) return this.place(o); if (o === 'player' || o === this.g.player) return this.place(this.me); let t = this.tg.get(o); if (t) return this.place(t);
    t = o.av && o.sex ? this.person(o) : o.animal ? new Target('animal', o, o.name || WHO[o.animal], ['animal', o.animal]) : o.type ? this.vehicle(o) : null; if (!t) return null; this.tg.set(o, t); return this.place(t);
  }
  person(p) { const A = [...(p.av.tags || []), ...p.av.id.split('_')], T = ['person', p.sex === 'f' ? 'woman' : 'man']; let n = T[1]; if (GROUP.test(A.join())) for (const [k, w] of KIND) if (A.includes(w)) { T.push(k); n = k; } if (T.includes('police') || T.includes('medic')) T.push('uniform', 'busy'); return new Target('person', p, WHO[n], T); }
  vehicle(c) { const m = this.g.look.model(c.type), T = ['vehicle', c.type, m.wheels?.length === 2 || !m.doors?.length ? 'bike' : 'car']; if (/police|ambulance|water/.test(c.type)) T.push('uniform'); if (/truck|bus|sherut|water/.test(c.type)) T.push('truck'); const t = new Target('vehicle', c, CARS[c.type] || CARS.sedan, T); t.best = T.includes('bike') ? 'look' : 'peek'; return t; }
  place(t) {
    const o = t.o; if (t.k === 'person') { const q = t === this.me ? this.g.player.pos : o; t.x = q.x; t.y = q.y ?? o.y0 ?? 0; t.z = q.z; t.yaw = o.yaw; } else if (t.k === 'vehicle') { const v = o.v; t.x = v?.x ?? o.x; t.y = v?.y ?? o.y; t.z = v?.z ?? o.z; t.yaw = v ? Math.atan2(v.fx, v.fz) : o.yaw; } else if (t.k === 'animal') { t.x = o.x; t.y = o.y; t.z = o.z; t.yaw = o.yaw; } else if (t.held) { const h = t.held; t.x = h.x; t.y = h.y; t.z = h.z; } return t;
  }
  /** metres between somebody and the surface of a target; 99 = on another floor */
  gap(a, t) {
    const dx = a.x-t.x, dz = a.z-t.z; if (Math.abs((a.y || 0)-(t.y || 0)) > 2.4) return 99; const m = t.k === 'vehicle' ? this.g.look.model(t.o.type) : null; if (!m && !t.box) return Math.max(0, Math.hypot(dx, dz)-t.r);
    const q = m ? t.yaw : t.box[2], c = Math.cos(q), s = Math.sin(q), lx = Math.abs(dx*c-dz*s)-(m ? m.wid/2 : t.box[0]), lz = Math.abs(dx*s+dz*c)-(m ? m.len/2 : t.box[1]); return Math.hypot(Math.max(0, lx), Math.max(0, lz));
  }
  /** what is true about it now */
  tags(t) {
    const T = this.time, S = t.T; if (T < t.due && T >= t.due-.3) return S; t.due = T+.3; S.clear(); for (const b of t.base) S.add(b); if (t.mk) for (const [k, u] of t.mk) if (u > T) S.add(k); else t.mk.delete(k);
    if (t.k === 'person') this.state(t, S); else if (t.k === 'vehicle') { const c = t.o, v = c.v ? c.v.speed : c.speed || 0; if (v > 1.2) S.add('moving'); if (c === this.g.player.car || c.mine) S.add('mine'); else if (c.ai || c.drv && !c.left) S.add('driver'); else S.add('empty'); if ((c.dirt || 0) > .3 && S.has('car') && !t.no?.has('clean')) S.add('dusty'); } else if (t.k === 'shop') { S.add(this.open(t.o.u) ? 'open' : 'shut'); if (GOODS[t.o.u.kind]) S.add('sells'); } else if (t.k === 'animal') for (const w of t.o.tags || NONE) S.add(w); return S;
  }
  state(t, S) {
    const p = t.o, T = p.P?.time ?? this.time; if (t === this.me) { const P = this.g.player; if (P.sit) S.add('sit'); if (P.hero.rag || P.hero.lying) S.add('down'); if (this.held.has(P)) S.add('holds'); return; }
    if (!p.alive) S.add('dead'); if (p.state === 'down') S.add('down'); if (p.wound || p.hp < 45) S.add('hurt'); if (p.foe) S.add('fight'); S.add(p.state === 'post' ? 'stand' : p.state); if (p.asleep) S.add('asleep'); if ((p.crossT || 0) > T) S.add('angry'); if ((p.helped || 0) > T) S.add('helped'); if (p.arms === 'phone_talk' || p.arms === 'phone_text') S.add('phone');
    if (p.mission || p.state === 'crowd' || p.job) S.add('busy'); if (this.like(p) > .5) S.add('friend'); if (t.did) S.add('known'); if (this.held.has(p)) S.add('holds'); const w = p.life?.tags; if (w) for (const k of w.split(' ')) S.add(k);
  }
  /** changes the world: a tag for some seconds (left out = until it is taken away) */
  mark(o, tag, s = Infinity) { const t = this.target(o); if (!t) return; (t.mk ||= new Map()).set(tag, this.time+s); t.due = -1; }
  unmark(o, tag) { const t = this.target(o); t?.mk?.delete(tag); if (t) t.due = -1; }
  /** is a shop open at this hour? Friday afternoon to Saturday evening only what serves food */
  open(u) { const h = this.hour, d = this.day, eat = /cafe|rest|pizza|burger|falafel|grill|bar|wine|humus|sushi|ice|bakery|kiosk|juice|italian|asian/.test(u.kind); if (d === 5 && h > 15 || d === 6 && h < 19.5) return eat; return eat ? h >= 7 || h < 1.5 : h >= 9 && h < 20.5; }
  name(t) { const o = t.o; if (t.k === 'person' && t !== this.me) { const n = o.life?.name || (t.did && o.name); if (n) return say2(n, o.sex); const s = say2(t.name).split('|'); return s[o.sex === 'f' && s[1] ? 1 : 0]; } return say2(o?.life?.name || t.name).split('|')[o?.sex === 'f' ? 1 : 0] || say2(t.name).split('|')[0]; }
  // ------------------------------------------------------------------ what is possible
  /** own actions of a person or a place: life.acts = [...] or (L, t, a) => [...] */
  own(t, a) { const l = t.k === 'spot' ? t : t.o?.life; let A = l?.acts; if (!A) return NONE; if (typeof A === 'function') A = A(this, t, a); return A.filter(q => (a === this.me || q.any) && (!q.if || q.if(this, t, a))); }
  verb(id, t, a) { return typeof id === 'object' ? id : this.own(t, a).find(q => q.id === id) || VERBS[id]; }
  fits(a, v, t) {
    if (!v.on) return true; const T = this.tags(t); if (a === t ? !v.on.includes('self') : v.on.includes('self')) return false; if (v.who === 'me' && a !== this.me) return false; if (a !== t && !v.on.some(k => T.has(k)) || v.not.some(k => T.has(k)) || t.no?.has(v.id+a.o?.id)) return false; if (T.has('rough') && MEAN.has(v.id)) return false;
    const n = v.need; if (!n) return true; if (n.startsWith('nis:')) return a !== this.me || (this.g.player.money || 0) >= +n.slice(4); const h = this.held.get(a.o); return !!h && (n === 'hand' || h.base.includes(n)) && !(v.id === 'give' && h.gift === t);
  }
  /** how far somebody can be to do this */
  span(a, v, t) { return (v.d ?? (t.k === 'spot' ? .6 : 2.4))+(a === this.me ? .35 : .5); }
  can(who, verb, target) { const a = this.target(who), t = target === undefined ? a : this.target(target); if (!a || !t) return false; t.due = -1; const v = this.verb(verb, t, a); return !!v && this.fits(a, v, t) && this.gap(a, t) <= this.span(a, v, t); }
  /** everything that is possible now, the most sensible first; every = also what is too far away */
  options(who, target, every) {
    const a = this.target(who), t = target === undefined ? a : this.target(target), out = []; if (!a || !t) return out; const d = this.gap(a, t), O = this.own(t, a); for (const q of O) if (every || d <= this.span(a, q, t)) out.push(q);
    if (t.k !== 'spot' || t.on) for (const v of ALL) if (this.fits(a, v, t) && (every || d <= this.span(a, v, t)) && !O.some(q => q.id === v.id)) out.push(v); for (const q of out) q.w = this.rank(q, t, a); return out.sort((p, q) => q.w-p.w);
  }
  rank(v, t, a) { if (!v.on) return v.best ?? 50; let w = t.best === v.id ? 62 : v.rank; if (v.hot) for (const k in v.hot) if (t.T.has(k)) w = Math.max(w, v.hot[k]); const n = a === this.me ? t.did?.get(v.id) || 0 : 0; if (n) w -= Math.min(24, n*(t.best === v.id ? 4 : 9)); if (a === this.me && this.reach_.reply(t) === v.id) w = 88; return w; }
  near(who, r, f) { const a = this.target(who); if (a) this.find.near(a, r, f); }
  /** from how far the player can start something with it */
  reach(t) { return t.k === 'person' ? 2.9 : t.k === 'animal' ? 2.6 : t.k === 'vehicle' ? 1.15 : t.k === 'spot' ? t.r+.5 : t.k === 'door' ? 1.6 : t.k === 'shop' ? 1.9 : t.k === 'thing' ? 1.7 : t.o.kind === 'gym' ? 2.4 : t.k === 'tree' ? 1.05 : 1.35; }
  /** how much something draws the attention of the player */
  pull(t) { const T = this.tags(t); return t.k === 'person' ? T.has('down') ? 1.6 : t.o.life ? 1.35 : T.has('walk') ? .62 : .95 : t.k === 'animal' ? 1.15 : t.k === 'spot' ? t.pull ?? 1.1 : t.k === 'thing' ? 1.2 : t.k === 'door' ? .5 : t.k === 'shop' ? .45 : t.k === 'vehicle' ? .5 : t.k === 'tree' ? .42 : T.has('fallen') ? .9 : .66; }
  // ------------------------------------------------------------------ doing it
  /** seconds it takes, 0 = not possible. o.by = the event that led to it */
  act(who, verb, target, o = {}) {
    const a = this.target(who), t = target === undefined ? a : this.target(target), T = this.time; if (!a || !t || a.busy > T && !o.force) return 0; t.due = -1; const v = this.verb(verb, t, a), me = a === this.me; if (!v || !this.fits(a, v, t) || this.gap(a, t) > this.span(a, v, t)+.4) return 0;
    if (me) { const D = t.did ||= new Map(); D.set(v.id, (D.get(v.id) || 0)+1); } const e = { kind:v.kind || null, verb:v.id, t, who:me ? 'player' : a.o, to:t.k === 'person' && t !== a ? t === this.me ? 'player' : t.o : t.k === 'animal' ? t.o : null, what:null, k:v.k ?? .15, r:v.r ?? 8, x:t.x, y:t.y, z:t.z, tags:'', ok:true, n:me ? t.did.get(v.id) : 1, by:o.by || null };
    const p = t.k === 'person' && t !== a ? t : null; if (p && v.ans) e.ok = will(this, t, v, a, e); let s = v.s ?? 1.2; const G = this.present;
    if (me && p && v.id === 'greet' && !t.o.life?.on && G.passing(t.o)) { e.pass = e.taken = true; s = G.hello(t, e); a.busy = T+s*.8; a.deed = e; this.send(e, v, t, a, s); return s; } /* a hello in passing */
    if (t !== a) this.face(a, t); if (p && p !== this.me && v.s) this.stay(t.o, Math.max(2.2, s+1.2), a); if (me && p && (v.say || v.ans)) G.bind(t.o, s+6, true);
    if (v.run) { const q = v.run(this, t, a, e); if (q === false) return 0; if (q > 0) s = q; a.busy = T+s; this.send(e, v, t, a); return s; }
    const said = o.said ? o.said : v.say ? me && v.id === 'greet' ? G.brief(a, t, v.say) : this.say(a.o, v.say, 0, t) : 0; /* a cat on the roof of a car */ const up = t.k === 'animal' && t.y-a.y > .6 && (v.clip === 'pet' || v.clip === 'pickup'); if (v.clip && !(v.duo && !e.ok)) this.move(a.o, up ? 'give' : v.clip, { arms:up ? 1 : v.arms, s:v.s }); if (v.duo && !e.ok) this.move(a.o, 'give', { arms:1 }); if (v.duo && e.ok && p && p !== this.me) { this.meet(a, t, v.duo); this.move(t.o, v.clip, { arms:v.arms, s:v.s }); } s = Math.max(s, said*.8); a.busy = T+s; a.deed = e;
    const go = () => { if (e.off) return; if (v.snd) this.sound(v.snd, t); const q = DO[v.id]?.(this, a, t, e, v); if (q === false) e.ok = false; else if (q > 0) a.busy = Math.max(a.busy, this.time+q); if (t.o?.life?.on || t.on) e.taken = !!(t.on || t.o.life.on)(v.id, this, t, a, e) || e.taken; this.send(e, v, t, a, said); }; v.at ? this.g.after(v.at, go) : go(); return s;
  }
  /** the event of a deed goes out once; who does not answer for himself gets a simple answer */
  send(e, v, t, a, said = 0) { this.place(t); e.x = t.x; e.y = t.y; e.z = t.z; e.tags = [...this.tags(t)].join(' '); if (e.kind && !e.none) this.g.emit('event', e); if (e.to === 'player' && e.kind) this.reach_.offer(a.o, e.kind, said); if (e.to && e.to !== 'player' && t.k === 'person' && !e.taken && v.ans) answer(this, e, v, t, a, said); if (a === this.me && e.kind) { if (v.like && t.k === 'person') this.like(t.o, e.ok ? v.like : v.like*(v.like < 0 ? 1.2 : -.3)); } if (e.kind && !e.none && !e.seen) witness(this, e, t, a); }
  /** an event without a verb, for things a scene does by itself */
  event(kind, x, z, o = {}) { const e = { kind, x, y:o.y ?? this.g.city.T(x, z), z, k:.3, r:10, who:null, to:null, what:null, tags:'', by:null, verb:null, t:null, ok:true, n:1, ...o }; this.g.emit('event', e); if (!e.seen) witness(this, e, null, null); return e; }
  /** f(event) for every deed with this verb, whoever does it */
  on(verb, f) { (this.heard[verb] ||= []).push(f); return () => { this.heard[verb] = this.heard[verb].filter(q => q !== f); }; }
  // ------------------------------------------------------------------ people
  /** says a line: kinds of lines in data/dialogue ("l_pet h_animal", best first), [he, en] or {he, en}; to = who is meant; returns seconds */
  say(who, q, ms, to) {
    const K = this.g.scape?.talk, me = who === 'player' || who === this.g.player || who === this.me, p = me ? K?.me : who instanceof Target ? who.o : who; if (!p || p.gone || !me && p.alive === false) return 0; const o = to instanceof Target ? to === this.me ? 'player' : to.o : to, you = o?.sex || (o === 'player' ? 'm' : 'm');
    if (typeof q === 'string') { const l = K?.L.pick(q.split(' '), p, K.ctx(p, o), K.V); return l ? K.line(p, l, you, o || null) : 0; } const text = say2(q, p.sex, you), s = Math.max(1.3, .7+text.length*.062), d = ms || s*1000+500; if (me) this.saidT = this.time+s;
    return this.present.word(p, o, s, () => { if (p.speak) p.speak(text, d, { you, me:o === 'player' }); else { me ? K?.under(p, text, d) : this.g.bubbles?.say(p, text, d); this.g.scape?.say(p, text, { you }); } });
  }
  /** a conversation: [[who, he, en, { clip, wait }], ...]; ends by itself when somebody leaves; o.then, o.stop */
  talk(L, o = {}) {
    let i = 0; const step = () => { const q = L[i++]; if (!q) { o.then?.(this); return; } const [w, he, en, x = {}] = q, p = w === 'me' || w === 'player' ? 'player' : w; if (L.some(l => typeof l[0] === 'object' && (l[0].gone || !l[0].alive || /flee|down|fight/.test(l[0].state)))) { o.stop?.(this); return; } const n = L[i]?.[0] ?? L[i-2]?.[0], s = this.say(p, [he, en], 0, n === 'me' ? 'player' : n); if (x.clip) this.move(p, x.clip, { arms:1 }); this.g.after(s+(x.wait ?? .25), step); }; step();
  }
  /** motion of a person or the player; arms = only the upper body; next = what follows */
  move(who, clip, o = {}) {
    const p = who === 'player' || who === this.me ? this.g.player : who instanceof Target ? who.o : who, B = this.g.bodies; if (!p || !B.lib.get(clip, p === this.g.player ? 'm' : p.sex)) return 0; if (p === this.g.player) { const an = p.hero.an; if (p.car || p.hero.rag) return 0; const d = B.lib.get(clip, 'm').dur; if (o.arms || p.sit) { an.layer('gest', clip, { mask:'upper', once:true, fade:.22 }); return d; } an.play(clip, { fade:.22, next:'loco', once:true }); this.still = this.time+Math.max(.3, (o.s ?? d)); this.full = clip; if (o.s && o.s > d+.2 && B.lib.get(clip, 'm').loop !== false) an.play(clip, { fade:.22 }); return o.s ?? d; }
    if (p.rag || p.inCar || !p.act) return 0; if (o.arms || p.state === 'sit' || p.state === 'crowd') { p.gesture?.(clip, { mask:'upper', fade:.25 }); return B.lib.get(clip, p.sex).dur; } const was = p.pose, d = o.s ?? B.lib.get(clip, p.sex).dur; p.act(clip, { fade:.25 }); const n = p.mvN = (p.mvN || 0)+1; this.g.after(d, () => { if (!p.gone && !p.rag && p.mvN === n && p.pose === clip) p.act(o.next === undefined ? (p.state === 'walk' || p.state === 'watch' ? null : was) : o.next, { fade:.3 }); }); return d;
  }
  /** turns somebody towards a target */
  face(a, t) { const q = this.find.point(a, t), x = q[0], z = q[1]; if (a === this.me) { if (Math.hypot(x-a.x, z-a.z) > .12) this.turn = { y:Math.atan2(x-a.x, z-a.z), t:this.time+.6 }; } else { if (/^(walk|watch)$/.test(a.o.state)) a.o.P.stop(a.o, 1.5, x, z); a.o.lookAt?.(t.x, t.y+(t.k === 'person' ? 1.6 : .8), t.z, 2.5); } }
  /** stops somebody who walks; they look at `at` (default: the player) */
  stay(p, s, at) { const q = at ? at instanceof Target ? at : this.target(at) : this.target('player'); if (!p?.P || p.gone || p.rag || p.brain) return; p.lookAt?.(q.x, q.y+1.6, q.z, s); if (/^(walk|watch|flee)$/.test(p.state)) p.P.stop(p, s, q.x, q.z); }
  /** both step into the right distance and look at each other */
  meet(a, b, d = .7) { const m = a === this.me ? b : b === this.me ? a : b, o = m === a ? b : a, p = m.o; if (!p || p.state === 'sit' || p.brain) return; const dx = m.x-o.x, dz = m.z-o.z, l = Math.hypot(dx, dz) || 1, X = o.x+dx/l*d, Z = o.z+dz/l*d; this.glide = (this.glide || []).filter(q => q.p !== p); this.glide.push({ p, x:X, z:Z, yaw:Math.atan2(-dx, -dz), t:.45 }); }
  /** what a person thinks of the player, -1..1; with d it changes */
  like(o, d) { const p = o instanceof Target ? o.o : o; if (!p || p === this.g.player) return 0; if (d) { p.likes = clamp((p.likes || 0)+d, -1, 1); if (d < -.3) p.crossT = (p.P?.time || 0)+25*-d+10; else if (d > .3) p.crossT = 0; const t = this.tg.get(p); if (t) t.due = -1; } const M = this.g.minds?.knows?.(p, 'player') || 0; return clamp((p.likes || 0)+M, -1, 1); }
  // ------------------------------------------------------------------ places, things, money
  /** a place or thing with its own actions: { x, y, z, r, name, tags, acts, on, o }; x y z may change, end() removes it */
  spot(o) { const s = new Target('spot', o.o ?? null, o.name || ['', ''], ['spot', ...(o.tags || '').split(' ').filter(Boolean)]); s.r = o.r ?? 1.2; s.acts = o.acts; s.on = o.on; s.pull = o.pull; s.x = o.x; s.z = o.z; s.y = o.y ?? this.g.city.T(o.x, o.z); s.end = () => { this.spots.delete(s); if (this.focus === s) this.focus = null; }; this.spots.add(s); return s; }
  /** a mind lets a cat or a dog do something (see minds: barks bolt licks pees grabfood) */
  animalDo(p, id, _, A) { return p.deed?.(id, A?.to) ?? -2; }
  thing(id, o) { const D = ITEMS[id]; return D ? new Thing(id, D, o) : null; }
  /** puts something on the ground: name of ITEMS or a Thing */
  drop(q, x, y, z, o) { return this.hands.drop(typeof q === 'string' ? this.thing(q, o) : Object.assign(q, o), x, y, z); }
  take(who, q) { return this.hands.take(this.target(who), typeof q === 'string' ? this.thing(q) : q); }
  hand(who) { const a = this.target(who); return a ? this.held.get(a.o) || null : null; }
  pay(n) { const P = this.g.player; if ((P.money || 0) < n) { this.g.hud.toast(this.ui('poor')); return false; } this.earn(-n); return true; }
  earn(n) { const P = this.g.player; P.money = Math.max(0, (P.money || 0)+n); if (n > 0) this.g.sound.play('coins', { vol:.5 }); }
  ui(k) { return this.reach_.text(k); }
  ask(q, A, o) { return this.reach_.ask(q, A, o); }
  sound(n, t) { const S = this.g.sound, o = { x:t.x, y:(t.y || 0)+1, z:t.z }, L = { clap:['crowd.clap'], coins:['coins'], knock:['impact.wood', .5], kick:['hit.kick.body', .6], paper:['impact.paper'], water:['fountain'], buzz:['ui.vibrate'], thud:['impact.plastic'], whistle:['crowd.whistle'], cash_register:['cash'], camera_shutter:['camera.shutter'], ui_click:['ui.click'] }[n]; if (L && S.event) S.event(L[0], { ...o, k:L[1] ?? .7 }); else S.play(n, o); }
  // ------------------------------------------------------------------ every frame
  hint() { return this.reach_.hint(); }
  input(dt, sits) { return this.reach_.input(dt, sits && this.first.some(p => p.sits?.())); } // sits: only where a table or the sofa owns the key
  /** somebody has slept: n midnights have gone by, now it is h */
  leap(n, h) { if (n) { this.day = (this.day+n)%7; store.set('day', this.day); } this.h0 = h; }
  update(dt) {
    const T = this.time, h = this.hour; if (h < this.h0-12) { this.day = (this.day+1)%7; store.set('day', this.day); } this.h0 = h; if (dt <= 0) { this.hands.draw(); return; } this.g.fame?.update(dt); this.g.typed?.update(); this.g.whims?.update(dt); const P = this.g.player, G = this.glide;
    if (G?.length) for (let i = G.length-1; i >= 0; i--) { const q = G[i], p = q.p; q.t -= dt; if (q.t <= 0 || p.gone || p.rag) { G.splice(i, 1); continue; } const k = Math.min(1, dt*7); p.x += (q.x-p.x)*k; p.z += (q.z-p.z)*k; p.yaw = dampAngle(p.yaw, q.yaw, 9, dt); }
    if (this.turn && this.turn.t > T && !P.car && !P.sit) P.yaw = dampAngle(P.yaw, this.turn.y, 10, dt); this.reach_.update(dt); this.present.update(dt); this.hands.update(dt); this.pets.update(dt); this.hands.draw();
  }
}
