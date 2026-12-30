// Random scenes in the street. Everything that happens stands in data/scenes; the director looks for a place near the player, finds the people, plays the steps,
// lets the player take part (life engine: E and wheel) and remembers how it ended. How to write a scene: docs/SCENES.md
import { THREE } from '../render/shared.js';
import { clamp, dist2 } from '../core/util.js';
import { store, lang } from '../core/i18n.js';
import { KO } from '../../data/weapons.js';
import { SCENES } from '../../data/scenes/index.js';
import { compile, sexOf } from './script.js';
import { Stage } from './stage.js';
import { Actor } from './actor.js';
const R = Math.random, any = L => L[Math.floor(R()*L.length)], NONE = [], UP = new THREE.Vector3(0, 1, 0), Q = new THREE.Quaternion(), NOQ = new THREE.Quaternion(), V = new THREE.Vector3(), E3 = new THREE.Euler();
/** how many scenes may run at once: dramatic ones | everyday ones; bystanders of one scene */
const CAP = { low:[1, 1, 3], medium:[2, 2, 5], high:[2, 3, 7], ultra:[3, 4, 8] };
const LOOKS = { watch:['arms_crossed','listen','idle_neutral_2',null], film:['film'], laugh:['laugh','laugh_low'], clap:['clap_1','clap_2'], talk:['talk_neutral_1','talk_relaxed'], side:['talk_excited','talk_angry'], shock:['hands_mouth','idle_neutral_1'], dance:['dance_neutral'], phone:['phone_text'], police:['phone_talk'], off:[null], bark:[null] };
/** what the player does in general to somebody of a scene, in groups: on:{ kind:'block', mean:'block', film:'block', police:'block' } or a single verb of data/life.js */
const GROUP = {}; for (const [g, L] of Object.entries({ kind:'hug compliment coin give thank five shake apologise joke greet dance comfort', mean:'insult tease mimic threaten complain shove trip hit pocket throwat', film:'photo selfie film', police:'police' })) for (const v of L.split(' ')) GROUP[v] = g;
/** models that are loose things of life: everybody can pick them up, keep them or bring them back */
const LOOSE = { bouquet:'bouquet', rose:'flower', phone:'phone', wallet:'wallet', keys:'keys', handbag:'bag', tote:'bag', umbrella_closed:'umbrella', coffee_cup:'coffee', iced_coffee:'icecoffee', water_bottle:'water', beer_bottle:'beer', book:'book', letter:'paper' };
/** somebody who is only heard: a phone on speaker (voice:'a' = near this role), a neighbour upstairs (voice:[side, height]) */
class Off {
  constructor(S, id, q, sex) { this.S = S; this.id = id; this.q = q; this.off = true; this.over = false; this.moving = false; const o = this, v = q.voice, m = typeof v === 'string' ? null : S.D.stage.at(S.P, [v[0], .2]); this.p = { id:9000+Math.floor(R()*900), sex, mood:q.mood ?? .4, temper:.5, role:q.who || 'neutral', say:0, height:m ? .3 : 1.72, gone:false, av:null, get x() { return m ? m[0] : S.A[v]?.x ?? S.x; }, get y() { return m ? S.y+v[1] : (S.A[v]?.y ?? S.y)+.3; }, get z() { return m ? m[1] : S.A[v]?.z ?? S.z; }, get d2() { const P = S.g.player.pos; return dist2(this.x, this.z, P.x, P.z); } }; }
  get x() { return this.p.x; } get y() { return this.p.y; } get z() { return this.p.z; } get sex() { return this.p.sex; } get head() { return this.p.y+this.p.height; }
  say(q, o = {}, you) { this.p.mood = o.shout ? .9 : o.mood ?? this.q.mood ?? .4; this.p.say = 0; const to = you || this.S.who(o.to || this.q.to || Object.keys(this.S.A)[0]); const l = this.S.g.scape.talk.line(this.p, o.shout ? [q[0], q[1], q[2], { ...q[3], shout:true }] : q, to?.sex || 'm', null); this.S.hush(l); return l; }
  look() {} hear() {} face() {} act() { return 0; } pose() {} arms() {} halt() {} free() { this.over = true; this.p.gone = true; }
}
class Scene {
  constructor(D, def, P) { this.D = D; this.g = D.g; this.def = def; this.C = compile(def); this.P = P; this.x = P.x; this.z = P.z; this.y = P.y; this.A = {}; this.by = []; this.phase = 'gather'; this.t0 = this.T; this.next = 0; this.cond = null; this.open = true; this.used = new Set(); this.b = ''; this.seen = false; this.touched = false; this.sex = {}; this.left = {}; }
  get T() { return this.g.people.time; } get me() { return this.g.scape.talk.me; }
  who(id) { return id === 'me' ? this.me : id === '*' ? this.by[0] || null : this.A[id] || null; }
  // ------------------------------------------------------------------ casting
  sexes() { const c = this.def.cast; for (const r in c) this.sex[r] = sexOf(this.def, r); for (let k = 0; k < 4; k++) for (const r in c) if (!this.sex[r]) { const s = c[r].sex, o = s && /^[!=]/.test(s) ? this.sex[s.slice(1)] : null; if (o) this.sex[r] = s[0] === '=' ? o : o === 'm' ? 'f' : 'm'; else if (!s || s === 'any') this.sex[r] = this.g.scape?.voices?.sexOf(this.C.lines.filter(l => l.w === r).map(l => l.q[0])) ?? (R() < .5 ? 'm' : 'f'); } }
  /** everybody who is there from the beginning; false = not possible here */
  cast() { this.sexes(); this.avs = new Set(); this.took = new Set(); for (const r in this.def.cast) if (!this.def.cast[r].far && !this.join(r)) { for (const k in this.A) this.drop(this.A[k]); return false; } return true; }
  /** set: { thing: [side, out, yaw, height] }: stands there from the beginning, still for some minutes afterwards */
  dress() { this.set = []; for (const n in this.def.set || {}) { const [a, b, yaw = 0, h] = this.def.set[n], q = this.D.stage.at(this.P, [a, b]), o = this.D.lay(n.replace(/\d$/, ''), q[0], h === undefined ? null : this.y+h, q[1], this.P.yaw+yaw, null, 60, true); if (o) { o.k = n.replace(/\d$/, ''); o.keep = true; o.yaw = this.P.yaw+yaw; this.set.push(o); } } const R = this.def.rope, o = R && this.prop(R.on); if (o) { const y = this.y+(this.P.B?.h || 12)+.12; this.rope = { ...R, x:o.x, y, z:o.z }; const b = this.D.lay('hoist_beam', o.x, y, o.z, this.P.yaw, null, 60, true); if (b) { b.y = y; b.keep = true; this.set.push(b); } } }
  drop(A) { if (!A) return; const p = A.p; A.free({ things:false }); if (A.off) return; if (A.made && !this.D.stage.seen(p.x, p.y ?? 0, p.z)) this.g.people.remove(p); }
  /** where a role stands: [x, z, yaw] or a seat */
  mark(r, deep) { const q = this.def.cast[r], P = this.P, St = this.D.stage; if (q.sit !== undefined) { const s = P.seats[q.sit]; return s ? { x:s.x, z:s.z, seat:s } : null; } const m = St.at(P, q.at || [0, .9]), t = deep ? null : this.def.cast[q.to], o = t && !t.far && t.voice === undefined ? this.mark(q.to, true) : null; return { x:m[0], z:m[1], yaw:o ? Math.atan2(o.x-m[0], o.z-m[1]) : m[2] ?? P.yaw }; }
  /** a role gets a body: put there unseen, or somebody who passes by, or somebody from round the corner */
  join(r) {
    const q = this.def.cast[r], D = this.D, St = D.stage, g = this.g, pe = g.people, s = this.sex[r], door = q.inside && this.P.kind === 'door' && St.at(this.P, [0, -.6]); if (q.voice !== undefined) { this.A[r] = new Off(this, r, q, s); return true; } const m = q.far ? null : this.mark(r); if (!q.far && !m) return false; const tx = m ? m.x : this.x, tz = m ? m.z : this.z, y = St.y(tx, tz), hid = m && !St.seen(tx, y, tz) && (!q.beside || true); let p = null, made = false, at = null;
    if (!hid && !q.hand && !q.known && !door) p = St.passer(q, s, tx, tz, q.far ? 34 : 28, this.took); if (!p) { if (door) at = { x:door[0], z:door[1] }; else if (!hid) { const w = q.with && this.A[q.with]; at = w && !St.seen(w.x, w.y, w.z) ? { x:w.x+.6, z:w.z+.3 } : St.corner(tx, tz, q.far ? 15 : 9, 60); if (!at) return false; } const av = q.known ? g.bodies.av[q.known.av] : St.avatar(q, s, this.avs); if (!av?.slots) return false; p = pe.add(av, { state:'scene' }); made = true; if (q.known) { p.k = { ...p.k, ...q.known.k }; p.s = q.known.s; p.name = q.known.name; } if (!hid) { p.x = at.x; p.z = at.z; } else { p.x = m.x; p.z = m.z; p.yaw = m.yaw ?? 0; } p.y = St.y(p.x, p.z); }
    this.took.add(p); this.avs.add(p.av); const A = this.A[r] = new Actor(this, r, q, p); A.made = made; A.home = m; if (door) { A.ghost = this.T+3; g.sound.event?.('door.shop', { x:p.x, y:p.y+1, z:p.z, vol:.6 }); } if (q.tint && p.av.tintable) p.k = { ...p.k, tint:[...q.tint, 1] }; if (q.hand) A.take(q.hand, q.lh ? 'handL' : 'handR'); if (q.wear) A.dress(q.wear); A.base = A.clip(q.pose);
    if (m) { if (hid) { if (m.seat) A.sit(m.seat, true); else { p.yaw = m.yaw; A.rest(0); } } else this.toMark(A); } this.offer(r); return true;
  }
  toMark(A, o = {}) { const m = A.home; if (!m) return 0; if (m.seat) { if (A.seat === m.seat) return 0; const s = A.side(m.seat); return A.go(s[0], s[1], { ...o, sit:m.seat }); } return A.go(m.x, m.z, { ...o, yaw:m.yaw }); }
  /** what E and the wheel show on this person */
  offer(r) { const d = this.def, L = d.can?.some(q => q[0].split(' ').includes(r)); if (!L && !d.on) return; const A = this.A[r], c = d.cast[r]; A.p.life = { name:c.name, tags:'scene', acts:() => this.menu(r), on:(verb, _, t, a, e) => this.verb(r, verb, a, e) }; }
  menu(r) { if (this.done || this.phase !== 'play' || !this.open || !this.def.can) return NONE; const h = this.holds(), key = this.b+this.used.size+(h?.id || '')+(this.nCame || 0), M = this.M ||= {}; if (M.key !== key) this.M = { key }; return this.M[r] ||= this.def.can.map((q, i) => [q, i]).filter(([q]) => q[0].split(' ').includes(r) && !this.used.has(q[1]) && (!q[4]?.has || q[4].has === h?.id) && this.ready(q[1]) && (!q[4]?.in || q[4].in.split(' ').includes(this.b))).map(([q, i]) => ({ id:q[1], he:this.label(q[2], r), en:q[3], best:q[4]?.best ?? 82-i*5, run:() => this.choose(q, r) })); }
  roles(b) { const M = this.C.roles ||= {}; return M[b] ||= [...new Set(this.C.B[b].flatMap(s => s.who || (s.w ? [s.w] : [])))]; }
  /** who comes later sets out early enough and waits some steps away for the cue */
  cues(b, deep = 0) { const M = this.C.cues ||= {}, L = this.C.B[b]; if (M[b+deep]) return M[b+deep]; const own = M[b+deep] = this.roles(b).filter(r => this.def.cast[r]?.far && !this.def.cast[r].inside && this.def.cast[r].voice === undefined).map(r => [r, L.findIndex(s => (s.who || [s.w]).includes(r))]); if (deep < 2) { const K = Object.keys(this.C.B), l = L[L.length-1], nb = l?.op === 'jump' ? l.to : l?.op === 'end' ? null : K[K.indexOf(b)+1]; if (nb && nb !== b) for (const [r, k] of this.cues(nb, deep+1)) if (!own.some(q => q[0] === r)) own.push([r, k+L.length]); } return own; }
  scout(T) { if (T < (this.scT || 0)) return; this.scT = T+.7; for (const [r, k] of this.cues(this.b || 'start')) if (!this.A[r] && !this.left[r] && k >= this.i && k-this.i <= 6 && this.join(r)) this.A[r].near(this.x, this.z, 10); }
  /** nobody is asked to take part who is still on the way */
  ready(b) { for (const r of this.roles(b)) { const c = this.def.cast[r]; if (c?.far && !c.inside && c.voice === undefined && !this.left[r] && !this.A[r]?.came && this.roles('start').includes(r)) return false; } return true; }
  /** the loose thing in the hand of the player */
  holds() { const L = this.g.life; return L?.held.get(L.me.o); }
  label(s, r) { const f = this.sex[r] === 'f'; return s.replace(/<([^|<>]*)\|([^<>]*)>/g, (_, a, b) => f ? b : a); }
  /** something general was done to a person of the scene (photo, hug, shove ...) */
  verb(r, verb, a, e) { const o = this.def.on, L = this.g.life, id = verb.id ?? verb, to = o && (e?.kind === 'return' && o.back || o[id] || id !== 'greet' && o[GROUP[id]]); if (!to || !this.ready(to) || this.done || this.phase !== 'play' || a && a !== 'player' && a !== L?.me || this.used.has('on:'+to)) return false; this.used.add('on:'+to); this.g.after(.7, () => { if (!this.done) { this.open = false; this.touched = true; this.asked = null; this.jump(to, .1); } }); return true; }
  /** the player takes part */
  choose(q, r) { if (this.done || this.used.has(q[1])) return 0; this.used.add(q[1]); this.touched = true; if (!q[4]?.stay) this.open = false; const A = this.A[r || q[0].split(' ')[0]]; let s = .2; if (A) A.look(this.me, 4); if (q.q) s = this.mine(q.q, A)+.25; if (q[4]?.do) this.hero(q[4].do); this.jump(q[1], s); return s; }
  /** the talk of others close by waits while somebody speaks in a scene */
  hush(s = 2) { const K = this.g.scape.talk, T = this.T+(s > 0 ? s : 2); if (this.d > 24) return; K.quiet = Math.max(K.quiet, T+2.5); for (const c of K.S) { const p = c.m[0]; if (p && dist2(p.x, p.z, this.x, this.z) < 144) c.t = Math.max(c.t, T+.8); } }
  mine(q, A) { const t = this.g.scape.talk, P = this.g.player; t.me.say = 0; const s = t.line(t.me, q, A?.sex || 'm', A?.p || null, { must:true }); if (!P.car && !P.sit && !P.f?.busy) P.hero.an.layer?.('gest', 'talk_neutral_1', { once:true, mask:'upper', w:.8, fade:.25 }); return s; }
  hero(clip) { const P = this.g.player, L = this.g.life; if (L?.move) L.move('player', clip); else if (!P.car && !P.sit && !P.f?.busy && !P.seq) { const c = this.g.people.lib.get(clip, 'm'); if (c) P.hero.an.play(clip, { once:!c.loop, next:'loco', fade:.25 }); } }
  // ------------------------------------------------------------------ the clock
  jump(b, wait = 0) { this.b = b; this.L = this.C.B[b]; this.i = 0; this.cond = null; this.next = this.T+wait; }
  update(dt) {
    const T = this.T, P = this.g.player.pos, d = this.d = Math.hypot(P.x-this.x, P.z-this.z); if (this.done) return; for (let i = this.by.length-1; i >= 0; i--) { const A = this.by[i]; if (A.over) { this.by.splice(i, 1); continue; } if (T > A.byT) { A.free(); this.by.splice(i, 1); } else if (!A.moving && !A.set) { A.set = true; A.face(this); A.pose(A.show); } }
    if (d > (this.def.stay ? 74 : 66)) { if ((this.away = (this.away || 0)+dt) > 2.5) return this.break('left'); } else this.away = 0;
    if (this.phase === 'gather') { let all = true; for (const r in this.A) if (this.A[r].moving) all = false; if (all) { this.phase = 'hold'; this.holdT = T+(this.def.stay ? 1 : 70); } else { if (T-this.t0 > 55) this.break('late'); return; } }
    if (this.phase === 'hold') { this.i = 0; if (!this.def.stay) this.scout(T); this.dm = Math.min(this.dm ?? d, d); if (!this.def.stay && (d > 48 || d > 25 && d > this.dm+11)) return this.break('left'); if (!this.def.stay && T < this.holdT && this.cues('start').some(([r, k]) => k < 3 && !this.left[r] && (!this.A[r] || this.A[r].moving))) return; if (this.def.stay || d < 7 || T > this.holdT || d < (this.def.near ?? 21) && T > (this.lookT || 0) && (this.lookT = T+.3, this.D.stage.seen(this.x, this.y, this.z))) { this.began = true; this.phase = 'play'; this.jump('start', .1); this.D.on(this); } return; }
    for (const r in this.A) { const A = this.A[r]; if (!A.came && !A.off && dist2(A.x, A.z, this.x, this.z) < 25) { A.came = true; this.nCame = (this.nCame || 0)+1; } }
    if (this.phase !== 'play') return; if (d < 13) this.seen = true; this.scout(T); let n = 0; while (!this.done && T >= this.next && n++ < 40) { if (this.cond) { if (!this.cond() && T < this.condT) return; this.cond = null; } const s = this.L[this.i++]; if (s) this.exec(s, T); else { const K = Object.keys(this.C.B), nb = K[K.indexOf(this.b)+1]; if (nb) this.jump(nb); else this.finish('done'); } }
  }
  until(f, max) { this.cond = f; this.condT = this.T+max; }
  exec(s, T) {
    if (s.op === 'say') { if (s.w === 'me') { this.next = T+this.mine(s.q, this.who(s.o.to || Object.keys(this.A)[0]))+.25; return; } let A = this.who(s.w); if (s.w === '*') A = this.voice(); else if (!A && !this.left[s.w]) { if (!this.call(s.w)) { this.i--; this.next = T+.8; } else { this.i--; this.next = T+.05; } return; } if (!A) return; const l = A.say(s.q, s.o, s.o.to && this.who(s.o.to)); this.last = A; for (const r in this.A) if (this.A[r] !== A && !this.A[r].moving) this.A[r].hear?.(A, l); this.next = T+l*(s.o.over ? .55 : 1)+(s.o.w ?? .12+R()*.32); return; }
    if (s.op === 'jump') return this.jump(s.to); if (s.op === 'maybe') { if (this.is(s.c)) this.jump(s.to); return; } if (s.op === 'code') { this.next = T+(s.f(this) || 0); return; }
    if (s.op === 'ask') return this.ask(s, T); if (s.op === 'crowd') return this.crowd(s.v, s.a); if (s.op !== 'act') return this[s.op](s.a, T);
    let w = 0; const L = []; for (const r of s.who) { if (r === 'me') { if (s.v === 'do') this.hero(s.a[0]); continue; } if (r === '*') continue; let A = this.A[r]; if (!A) { if (this.left[r] || !this.def.cast[r]) continue; if (!this.call(r)) { this.i--; this.next = T+.8; return; } A = this.A[r]; } if (A.over || A.off) continue; L.push(A); w = Math.max(w, this['v_'+s.v](A, s.a, s) || 0); }
    if (!s.go) return; if (L.some(A => A.moving)) this.until(() => !L.some(A => A.moving && !A.over && !A.keepUp), Math.max(3, ...L.map(A => A.limit-T+3))); else this.next = T+w;
  }
  /** somebody who comes later is called for the first time; false = no way in just now */
  call(r) { if (this.join(r)) { this.tryT = 0; return true; } this.tryT ||= this.T; if (this.T-this.tryT > 12) this.break('nobody'); return false; }
  is(c) { const g = this.g; if (typeof c === 'number') return R() < c; const n = c[0] === '!', k = n ? c.slice(1) : c, v = k === 'rain' ? g.sky.rain > .3 : k === 'night' ? g.sky.isNight : k === 'rally' ? !!g.rally?.on : k === 'seen' ? this.d < 14 && this.D.stage.seen(this.x, this.y, this.z) : k === 'close' ? this.d < 7.2 : k === 'car' ? !!g.player.car : k === 'friday' ? this.D.day === 5 : k === 'bin' ? !!this.bin() : false; return n ? !v : v; }
  // ------------------------------------------------------------------ stage directions
  /** 'b' | 'me' | '1.2,.5' | 'seat1' | 'bin' | 'car' | 'home' -> a person or a point */
  spot(a) { if (a === 'me' || this.A[a] || a === '*') return this.who(a); if (/^seat\d/.test(a)) return { seat:this.P.seats[+a.slice(4)] }; if (this.dropped?.[a]) return this.dropped[a]; if (a === 'bin') return this.bin(); if (a === 'car' && this.P.car) return this.P.car; const m = a.split(',').map(Number), q = this.D.stage.at(this.P, m); return { x:q[0], z:q[1], yaw:m[2] === undefined ? undefined : q[2], mark:true }; }
  bin() { if (this.binAt === undefined) { let b = null, bd = 13*13; for (const F of this.g.props.k.bin || []) for (const q of F.items) { const d = dist2(q.x, q.z, this.x, this.z); if (d < bd) { bd = d; b = q; } } this.binAt = b && { x:b.x, z:b.z, y:b.y ?? this.y, it:b }; } return this.binAt; }
  v_do(A, a) { return A.act(a[0], a[1] ? +a[1] : undefined); }
  v_pose(A, a) { return A.pose(a[0]); }
  /** 'a freeze cheer_1 .8': keeps this moment of a motion */
  v_freeze(A, a) { const n = A.clip(a[0]); if (n && !A.seat && !A.down) { A.till = 0; A.base = null; A.p.act(n, { at:+(a[1] || .5), rate:1e-4, fade:.4 }); } }
  v_arms(A, a) { A.arms(a[0], A.seat ? 'arms' : 'upper'); }
  v_go(A, a, s, run) { const t = this.spot(a[0]), o = { run, v:A.q.far && !A.came ? 1.85 : 0 }; if (!t) return 0; if (t.seat) { if (t.seat.occ) return 0; const p = A.side(t.seat); return A.go(p[0], p[1], { ...o, sit:t.seat }); } if (t.mark) return A.go(t.x, t.z, { ...o, yaw:t.yaw }); return A.to(t, +(a[1] || 1.05), o); }
  /** runs along the pavement to a place about so many metres from here */
  v_flee(A, a) { const N = this.D.stage.away(this.x, this.z, +(a[0] || 28)); return N ? A.go(N.x, N.z, { run:true }) : this.v_leave(A, ['run']); }
  v_run(A, a, s) { return this.v_go(A, a, s, true); }
  v_back(A) { return this.toMark(A); }
  v_sit(A, a) { const s = a[0] !== undefined ? this.P.seats[+a[0]] : this.P.seats.filter(q => !q.occ).sort((p, q) => dist2(p.x, p.z, A.x, A.z)-dist2(q.x, q.z, A.x, A.z))[0]; if (!s || s.occ || A.seat) return 0; const p = A.side(s); return dist2(p[0], p[1], A.x, A.z) < .5 ? A.sit(s) : A.go(p[0], p[1], { sit:s }); }
  v_stand(A) { return A.rise(); }
  v_look(A, a) { A.look(this.spot(a[0]), +(a[1] || 4)); }
  v_face(A, a) { A.face(this.spot(a[0])); return .5; }
  v_hold(A, a) { A.take(a[0], a[1] === 'l' ? 'handL' : 'handR'); }
  v_lose(A, a) { A.lose(a[0]); }
  v_mood(A, a) { A.p.mood = A.q.mood = +a[0]; }
  v_stop(A) { A.halt(); }
  v_call(A, a) { return A.act('phone_talk', +(a[0] || 5)); }
  v_bark(A, a) { A.p.say = 0; A.p.bark(a[0], 1); return 2; }
  v_follow(A, a) { const t = this.spot(a[0]); if (t) A.to(t, +(a[1] || .95), { keep:true }); }
  v_leave(A, a) { const run = a[0] === 'run'; if (run) A.q = { ...A.q, run:true }; this.left[A.id] = true; (this.gone ||= {})[A.id] = A.p; A.p.from = { x:this.x, z:this.z }; const d = A.seat ? A.rise() : 0; if (d) { this.g.after(d+.1, () => { A.free(); }); } else A.free(); delete this.A[A.id]; return .2; }
  /** goes into the house (scenes at a door), otherwise walks off */
  v_in(A) { if (this.P.kind !== 'door') return this.v_leave(A, []); this.left[A.id] = true; delete this.A[A.id]; const at = k => this.D.stage.at(this.P, [0, k]), q = at(.6), w = at(-.7); A.go(q[0], q[1], { then:() => { A.ghost = A.T+6; A.limit = A.T+9; A.go(w[0], w[1], { v:.9, then:() => { A.free(); this.g.people.remove(A.p); } }); A.ghost = A.T+6; } }); return .3; }
  v_vanish(A) { this.left[A.id] = true; const p = A.p; if (!this.D.stage.seen(p.x, p.y, p.z)) { A.free(); this.g.people.remove(p); } else A.free(); delete this.A[A.id]; }
  /** hands something to somebody: the thing changes hands in the middle of the motion */
  v_give(A, a) { const t = this.spot(a[1]), n = a[0]; if (!t) return 0; A.look(t, 3); if (!A.has(n)) A.take(n); if (t === this.me) this.hero('give'); else { t.face?.(A); t.look(A, 3); t.act('give'); } A.face(t); const d = A.act('give'); this.g.after(.65, () => { const w = A.lose(n), L = this.g.life; if (!w) return; if (t !== this.me) { if (!t.over) t.take(n); } else if (LOOSE[n] && L?.take) L.take('player', L.thing(LOOSE[n], { tint:w[3] })); }); return d; }
  v_drop(A, a) { const w = A.lose(a[0]); if (w) (this.dropped ||= {})[w.n] = this.D.loose(w.n, A.x+Math.sin(A.p.yaw)*.35, A.y+.9, A.z+Math.cos(A.p.yaw)*.35, [Math.sin(A.p.yaw)*.4, .2, Math.cos(A.p.yaw)*.4], A.p, w[3]); return .4; }
  /** 'b pick handbag else': takes what lies there (walk up to it before); gone or in the hands of the player = go on at that block */
  v_pick(A, a) { const t = this.dropped?.[a[0]], L = this.g.life; if (!t || t.held || L && !L.loose.includes(t)) { if (a[1]) this.jump(a[1]); return .1; } A.face(t); const d = A.act('pickup'); this.g.after(.55, () => { if (A.over || t.held) return; L.hands.lose(t); A.take(a[0]); }); return d; }
  /** 't grab handbag a': tears it out of somebody's hand */
  v_grab(A, a) { const B = this.spot(a[1]), n = a[0]; if (!B || B === this.me || !B.has?.(n)) return 0; A.face(B); A.act('give'); this.g.after(.35, () => { if (A.over || B.over || !B.lose(n)) return; A.take(n); if (!B.seat) B.act('stagger_back'); this.D.event(this, 'snatch', .8, A.p, B.p, n); }); return .75; }
  v_throw(A, a) { const w = A.held(a[0]), t = a[1] ? this.spot(a[1]) : null; if (!w) return .3; if (t) A.face(t); const d = A.act('throw_low'); this.g.after(.38, () => { const w2 = A.lose(a[0]); if (!w2) return; const y = t ? Math.atan2(t.x-A.x, t.z-A.z) : A.p.yaw, v = t ? clamp(Math.hypot(t.x-A.x, t.z-A.z)*1.7, 1.5, 7) : 5; this.D.loose(w2.n, A.x+Math.sin(y)*.4, A.y+1.25, A.z+Math.cos(y)*.4, [Math.sin(y)*v, 2.1, Math.cos(y)*v], A.p, w2[3]); }); return Math.max(.9, d); }
  /** goes to the next bin and puts it on top */
  v_bin(A, a) { const b = this.bin(); if (!b) return this.v_drop(A, a); const d = A.to(b, .62); this.until(() => !A.moving || A.over, 14); const me = this.i; A.after = true; this.g.after(d+.2, () => this.toBin(A, b, a[0], 0)); return d+1.2; }
  toBin(A, b, n, k) { if (A.over || this.done) return; if (A.moving && k < 40) { this.g.after(.3, () => this.toBin(A, b, n, k+1)); return; } A.face(b); A.sign('give'); this.g.after(.6, () => { const w = A.lose(n); if (w) this.D.loose(w.n, b.x+(R()-.5)*.1, (b.y ?? this.y)+1.15, b.z+(R()-.5)*.1, [0, -.1, 0], null, w[3]); }); }
  v_fall(A) { const p = A.p; if (A.seat) A.leaveSeat(); A.down = true; p.hp = KO.hp; this.g.people.down(p, [Math.sin(p.yaw)*.2, .05, Math.cos(p.yaw)*.2], [0, 0, 0]); this.D.event(this, 'fall', .5, p); return 1.6; }
  v_rise(A) { const p = A.p; p.hp = 100; p.wound = false; if (p.state === 'down') { this.g.people.rise(p); this.until(() => p.state !== 'up', 5); } return 2.4; }
  v_shove(A, a) { const t = this.spot(a[0]); if (!t || t === this.me) return 0; A.face(t); A.act('push', .9); this.g.after(.35, () => { if (!t.over && !t.seat) t.act('stagger_back'); }); this.D.event(this, 'shove', .4, A.p, t.p); return 1.3; }
  /** real blows until one has had enough or somebody steps in */
  v_fight(A, a) { const t = this.spot(a[0]); if (!t || t === this.me || t.over) return 0; A.down = t.down = true; if (A.seat) A.leaveSeat(); if (t.seat) t.leaveSeat(); this.g.people.fight(A.p, t.p); this.g.people.fight(t.p, A.p); this.until(() => !A.p.foe && !t.p.foe, +(a[1] || 7)); this.after = () => { this.g.people.calm(A.p); this.g.people.calm(t.p); }; return 0; }
  calm() { const f = this.after; this.after = null; f?.(); for (const r in this.A) { const p = this.A[r].p; if (p.foe) this.g.people.calm(p); } this.next = this.T+.6; }
  /** two people in one motion: the clip says where the other one stands (at) and what she or he does (mate) */
  v_pair(A, a) {
    const n = A.clip(a[1]), B = this.spot(a[0]), sec = a[2] ? +a[2] : 0; if (!n || !B || B === this.me || B.over || B.off) return 0; const c = A.info(n), g = this.g, w = c.at || [0, c.partner || .5, 180], r = w[2]*Math.PI/180; if (A.seat && B.seat) { A.act(n, sec || 4); A.look(B, sec || 4); return sec || 4; }
    const d0 = Math.max(A.seat ? A.rise() : 0, B.seat ? B.rise() : 0), len = n === 'hug_long' ? (sec || 4)+1.8 : c.loop ? sec || 4 : c.dur; if (B.path || B.goal) B.halt(); if (A.path || A.goal) A.halt(); let go = false;
    const spot = () => { const yb = Math.abs(r) > 1 ? Math.atan2(A.x-B.x, A.z-B.z) : B.p.yaw, ya = yb-r, s = Math.sin(ya), k = Math.cos(ya); return [B.x-(k*w[0]+s*w[1]), B.z-(k*w[1]-s*w[0]), ya, yb]; };
    const play = i => { if (A.over || B.over || this.done) return; const [x, z, ya, yb] = spot(), d = Math.hypot(A.x-x, A.z-z); if ((A.moving || B.moving) && i < 60) { g.after(.1, () => play(i+1)); return; } if (d > .7 && !go) { go = true; A.go(x, z); g.after(.1, () => play(i+1)); return; }
      const t = Math.max(.22, d/1.2); B.shift([B.x, B.y, B.z], yb, t, null); A.shift([x, A.y, z], ya, t, () => { if (B.over || this.done) return; A.p.yaw = ya; B.p.yaw = yb; const m = c.mate === undefined ? c.loop && !c.at ? n : n === 'hug' ? n : null : c.mate || null; if (n === 'hug_long') { A.act('hug'); B.act('hug'); A.till = B.till = A.T+len; g.after(.78, () => { if (A.ok && B.ok) { A.p.act(n, { fade:.2 }); B.p.act(n, { fade:.2, at:(c.phase || 0)*c.dur }); } }); g.after(len-.95, () => { if (A.ok && B.ok) for (const X of [A, B]) X.p.act('hug', { once:true, next:'loco', fade:.25, at:1.9 }); }); return; } A.act(n, len); if (m && B.clip(m)) { B.act(m, len); if (c.phase) B.p.act(m, { fade:.3, at:c.phase*c.dur }); } }, d > .25 ? d/t : 0); };
    g.after(d0+.02, () => play(0)); return d0+.4+Math.max(0, Math.hypot(A.x-B.x, A.z-B.z)-.8)/1.2+len;
  }
  // ------------------------------------------------------------------ directions without a person
  wait(a, T) { this.next = T+(+a[0])*(.85+R()*.3); }
  near(a) { this.until(() => this.d < +a[0], +(a[1] || 40)); }
  end(a) { this.finish(a[0]); }
  event(a) { this.D.event(this, a[0], +(a[1] || .4), this.A[a[2]]?.p || (a[2] === 'me' ? 'player' : null), this.A[a[3]]?.p || (a[3] === 'me' ? 'player' : null), a[4]); }
  sound(a) { const A = this.A[a[1]] || this; this.g.sound.event(a[0], { x:A.x, y:(A.y ?? this.y)+1.2, z:A.z, ...(a[2] ? { vol:+a[2] } : {}) }); }
  pay(a) { const n = +a[0], L = this.g.life, P = this.g.player; const ok = L?.pay ? L.pay(n) : P.money >= n && (P.money -= n, true); if (!ok && a[1]) this.jump(a[1]); }
  earn(a) { const n = +a[0], L = this.g.life; if (L?.earn) L.earn(n); else this.g.player.money += n; }
  like(a) { const A = this.A[a[0]]; if (A) this.D.like(A.p, +a[1]); }
  /** a stage object glides: 'slide piano_sling 0,1.8,6 5' = to side, out, height in so many seconds */
  slide(a) { const m = a[1].split(',').map(Number), q = this.D.stage.at(this.P, m), sec = +(a[2] || 2); for (const n of a[0].split('+')) { const o = this.prop(n); if (o) o.go = { a:[o.x, o.y, o.z], b:[q[0], this.y+(m[2] ?? 0)+this.D.upright(o.n), q[1]], t:0, d:sec, drop:a[3] === 'drop' }; } if (a[3] !== '&') this.next = this.T+sec; }
  prop(n) { return this.set?.find(o => o.k === n); }
  /** 'swap piano_sling piano_wreck' */
  swap(a) { const o = this.prop(a[0]), n = this.D.item(a[1]); if (!o || !n) return; const y = o.y-this.D.upright(o.n); o.n = n; o.k = a[1]; o.y = y+this.D.upright(n); o.q.setFromAxisAngle(UP, o.yaw); }
  /** 'down keys .3,1.6 6' = falls there from so many metres */
  down(a) { const q = this.D.stage.at(this.P, a[1].split(',').map(Number)); (this.dropped ||= {})[a[0]] = this.D.loose(a[0], q[0], this.y+(+a[2]), q[1], [0, -.1, 0], null); this.next = this.T+Math.sqrt(+a[2]/4.9)+.2; }
  gone(a) { const o = this.prop(a[0]); if (o) o.t = 0; }
  /** 'hand wallet a': the player gives back what he holds */
  hand(a) { const h = this.holds(), A = this.A[a[1]]; if (!A) return; if (h && h.id === LOOSE[a[0]]) { this.g.life.hands.lose(h); this.hero('give'); } if (A.off || A.has(a[0])) return; A.face(this.me); A.act('give'); this.g.after(.5, () => { if (!A.over) A.take(a[0]); }); this.next = this.T+.7; }
  /** the player is asked: the answers stand on the wheel for some seconds */
  ask(s, T) {
    const A = this.who(s.w); if (!A) return; const o = s.o || {}, l = s.w === 'me' ? 0 : A.say(s.q, { ...o, to:'me' }, this.me), L = this.g.life, no = () => { this.asked = null; if (o.no) this.jump(o.no); }, near = Math.hypot(this.me.x-A.x, this.me.z-A.z) < 8 && !this.g.player.car; A.look(this.me, l+4);
    const got = q => { if (this.done || !this.asked) return; this.asked = null; this.touched = true; this.jump(q.to, q.q ? this.mine(q.q, A)+.3 : .15); }; this.asked = { L:s.L, got }; this.until(() => !this.asked, l+(o.s || 9)+1); this.g.after(l+.1, () => { if (!this.asked || this.done) return; if (near && L?.ask) L.ask(null, s.L.map(q => ({ he:this.label(q.he, s.w), en:q.en, run:() => got(q) })), { s:o.s || 9, no, at:A.p }); else this.g.after(o.s ? Math.min(o.s, 3) : 2.2, () => { if (this.asked && !this.D.testing) no(); }); });
  }
  /** passers-by take notice: they stop in a loose ring, and go on after a while */
  crowd(v, a) {
    const g = this.g, n = Math.min(+a[0] || 2, this.D.cap[2]), s = +(a[1] || 9), T = this.T, L = LOOKS[v]; if (v === 'off') { for (const A of this.by) A.byT = Math.min(A.byT, T+R()*2.5); return; } if (v === 'bark') { const A = this.voice(); if (A) { A.p.say = 0; A.p.bark(a[0], 1); this.next = T+2; } return; }
    const near = []; for (const p of g.people.near) { if (p.state !== 'walk' || p.co || p.keep || p.own || p.brain || p.scene || p.crowd !== undefined || p.edge?.t || !p.alive || p.busy > T) continue; const d = dist2(p.x, p.z, this.x, this.z); if (d < 15*15) near.push([d, p]); } near.sort((x, y) => x[0]-y[0]);
    for (const A of this.by) { A.show = any(L); A.set = false; A.byT = Math.max(A.byT, T+s*(.8+R()*.5)); } for (const [, p] of near) { if (this.by.length >= n) break; const A = new Actor(this, '*', { mood:.4 }, p), b = Math.atan2(p.x-this.x, p.z-this.z)+(R()-.5)*.5, r = (this.def.ring || 2.7)+R()*1.5, x = this.x+Math.sin(b)*r, z = this.z+Math.cos(b)*r; A.show = any(L); A.byT = T+s*(.8+R()*.6); this.by.push(A); if (dist2(p.x, p.z, this.x, this.z) > r*r && this.D.stage.free(x, z, .3)) A.go(x, z); }
    if (v === 'police' && this.by[0]) { this.by[0].show = 'phone_talk'; this.D.event(this, 'police', .5, this.by[0].p); } if (v === 'clap' && this.by.length) this.g.sound.event('crowd.clap', { x:this.x, y:this.y+1.4, z:this.z, vol:.35+.12*this.by.length });
  }
  /** a bystander who can say something; somebody who passes if nobody has stopped */
  voice() { const T = this.T; let b = null; for (const A of this.by) if (!A.over && A.p.say < T+1.6 && (!b || A.p.say < b.p.say)) b = A; if (b) return b; this.crowd('watch', [1, 7]); return this.by[0] || null; }
  // ------------------------------------------------------------------ the end
  finish(name) {
    if (this.done) return; const E = this.def.ends?.[name] || {}; if (!this.told) { const L = Object.values(this.A).filter(A => !A.off); this.D.event(this, this.def.kind || 'talk', this.def.k || .35, L[0]?.p, L[1]?.p); } this.done = true; this.ended = name; for (const r in E.like || {}) if (this.A[r]) this.D.like(this.A[r].p, E.like[r]); if (this.seen || this.touched) for (const r in E.later || {}) { const p = this.gone?.[r] || this.A[r]?.p; if (p?.av) this.D.know(this, r, p, E.later[r], E.like?.[r] ?? 0); }
    for (const r in this.A) this.A[r].free(); for (const A of this.by) A.byT > this.T+3 ? this.g.after(1+R()*3, () => A.free()) : A.free(); this.D.over(this);
  }
  /** the scene is torn apart: a shot, a car, a fight, the player is gone */
  break(why, at) {
    if (this.done) return; this.done = true; this.ended = '!'+why; this.after?.(); this.after = null; const bad = /gun|hit|harm|crash/.test(why), L = this.def.lost, P = this.g.people; if (bad && L && this.touched !== null) { const A = this.A[L[0]]; if (A && !A.over && A.p.state === A.st) A.say(L.q, { ...L[3], stay:true }, this.me); }
    for (const A of [...Object.values(this.A), ...this.by]) { if (A.over) continue; A.free(); if (A.off) continue; const p = A.p; if (bad && at && !p.gone && p.alive && !/down|up|fight/.test(p.state) && dist2(p.x, p.z, at.x, at.z) < 22*22) { if (why === 'gun' || p.courage < .55) P.flee(p, { x:at.x, z:at.z }, 6+R()*7); else P.stop(p, 5+R()*5, at.x, at.z); } } this.D.over(this);
  }
  /** a person was taken away by something stronger than the scene (knocked down, in a fight, running) */
  lost(A) { if (this.A[A.id] !== A && A.id !== '*') return A.free(); if (A.over) return; const p = A.p; A.over = true; p.brain = null; p.own = null; p.scene = null; p.life = undefined; p.keep = false; if (A.id === '*') return; const to = this.def.felled?.[A.id]; if (to && !this.used.has('felled') && /down|up/.test(p.state)) { this.used.add('felled'); this.touched = true; this.asked = null; for (const w of [...p.wear]) if (w.sc) { p.wear.splice(p.wear.indexOf(w), 1); this.D.loose(w.n, p.x+.3, (p.y ?? this.y)+.5, p.z+.2, [.5, .8, .3], null, w[3]); } this.left[A.id] = true; delete this.A[A.id]; this.jump(to, .9); return; } this.break(/down|fight/.test(p.state) ? 'hit' : 'fled', p); }
}
export class Director {
  constructor(g) {
    this.g = g; g.scenes = this; this.stage = new Stage(g); this.run = []; this.t = 22; this.lying = []; this.air = []; this.log = []; this.cap = CAP[g.R.preset] || CAP.medium; this.mem = store.get('scenes', null) || { n:0, seen:{}, known:[] }; this.all = SCENES; this.by = Object.fromEntries(SCENES.map(d => [d.id, d])); this.quiet = 0;
    g.on('harm', e => { if (e?.p) this.alarm(e.p.x, e.p.z, 9, e.how === 'gun' || e.how === 'shot' ? 'gun' : 'harm', e.p); }); g.on('crash', (c, e) => { if (e.dv > 3) this.alarm(e.x, e.z, 7, 'crash'); }); g.on('crime', e => { if (/gun|shot|shoot|weapon/.test(e?.kind || '')) this.alarm(e.x, e.z, 45, 'gun'); }); g.on('panic', e => this.alarm(e.x, e.z, 40, 'gun')); g.on('event', e => this.hear(e));
  }
  /** people who are on the stage and not guests at a table (people.js keeps the street as full as before) */
  get n() { let n = 0; for (const S of this.run) { for (const r in S.A) if (!S.A[r].off && !S.A[r].p.spot?.tb) n++; } return n; }
  get day() { return this.g.life?.day ?? (this.g.rally?.on ? 6 : new Date().getDay()); }
  get era() { return this.g.rally?.on ? this.g.rally.R.era : 2026; }
  /** something loud or bad happened: scenes close to it break off */
  alarm(x, z, r, why, src) { for (const S of [...this.run]) if (!S.done && dist2(x, z, S.x, S.z) < r*r) { if (src && src.scene === S && src.own !== 'scene') continue; if (why === 'harm' && src && Object.keys(S.def.felled || {}).some(k => S.A[k]?.p === src)) continue; if (why === 'harm' && src?.scene === S && S.after) continue; S.break(why, { x, z }); } }
  hear(e) { if (!e || e.scene || !(e.k > .7)) return; if (/^(shot|gun|explosion|death)$/.test(e.kind)) this.alarm(e.x, e.z, 40, 'gun'); }
  // ------------------------------------------------------------------ what is told to the others
  event(S, kind, k, who, to, what) { S.told = true; const g = this.g, o = { kind, x:who?.x ?? S.x, y:S.y, z:who?.z ?? S.z, k, who:who || null, to:to || null, what:what || null, tags:'scene', scene:S.def.id, seen:S.by.length > 0, taken:true }; g.emit('event', o); return o; }
  like(p, v) { const L = this.g.life; if (L?.like) L.like(p, v); else p.likes = clamp((p.likes || 0)+v, -1, 1); }
  on(S) { this.mem.seen[S.def.id] = ++this.mem.n; (this.mem.at ||= {})[S.def.id] = Date.now(); if (S.def.ties) for (const [a, b, k, v = .7] of S.def.ties) { const A = S.A[a], B = S.A[b]; if (A && B) this.g.minds?.tie?.(A.p, B.p, k, v); } }
  over(S) { const i = this.run.indexOf(S); if (i >= 0) this.run.splice(i, 1); for (const o of S.set || []) { o.keep = false; o.t = this.g.time+150; } this.log.push([S.def.id, S.ended, +(S.T-S.t0).toFixed(1)]); if (this.log.length > 60) this.log.shift(); if (S.def.stay) this.t = Math.max(this.t, 5); else this.t = S.began ? Math.max(this.t, 24+R()*34) : 3; this.g.emit('scene', { id:S.def.id, end:S.ended, x:S.x, z:S.z, touched:S.touched }); this.save(); }
  save() { if (!this.testing) store.set('scenes', this.mem); }
  // ------------------------------------------------------------------ people who remember
  know(S, r, p, line, like) { const K = this.mem.known, e = { id:S.def.id+'_'+r, av:p.av.id, k:{ girth:p.k.girth, tone:p.k.tone, tint:p.k.tint, seed:p.k.seed }, s:p.s, name:p.name, sex:p.sex, like, he:line[0], en:line[1], t:this.mem.n+2+Math.floor(R()*4) }; this.mem.known = [...K.filter(q => q.id !== e.id), e].slice(-14); }
  /** somebody from an earlier scene comes along, recognises the player and says so */
  again() { const K = this.mem.known, i = K.findIndex(e => e.t <= this.mem.n && this.g.bodies.av[e.av]?.slots); if (i < 0) return false; const e = K[i], up = e.like >= 0, def = { id:'again_'+e.id, at:'pavement', dist:[9, 26], near:26, cast:{ a:{ sex:e.sex, known:e, far:true, mood:up ? .3 : .8 } }, play:{ start:['a go me 2.4', 'a look me 5', ['a', e.he, e.en, { do:up ? 'wave_1' : 'wave_off', to:'me' }], 'wait .6', 'end gone'] }, ends:{ gone:{} } }; if (!this.start(def)) return false; K.splice(i, 1); return true; }
  // ------------------------------------------------------------------ choosing
  hours(L) { const h = this.g.sky.hours; if (!L) return true; const [a, b] = L; return b > 24 ? h >= a || h < b-24 : a > b ? h >= a || h < b : h >= a && h < b; }
  fits(d) { const w = d.when || {}, g = this.g, r = !!g.rally?.on; if (!this.hours(w.hours) || w.days && !w.days.includes(this.day) || w.era && w.era !== this.era || w.rain !== undefined && w.rain !== g.sky.rain > .3 || (w.rally ? !r || !this.nearRally() : r && !w.anywhere && this.nearRally())) return false; return true; }
  nearRally() { const c = this.g.rally.crowd, p = this.g.player.pos; if (c.inside(p.x, p.z)) return true; for (let i = 0; i < 8; i++) if (c.inside(p.x+Math.sin(i*.785)*45, p.z+Math.cos(i*.785)*45)) return true; return false; }
  /** how much a scene wants to happen now: rare ones less, seen ones not for a long time */
  want(d) { const s = this.mem.seen[d.id]; if (s === undefined) return (d.w ?? 2)*1.6; if (!d.stay && Date.now()-(this.mem.at?.[d.id] || 0) < 36e5) return 0; const ago = this.mem.n-s, all = this.all.length; return ago < Math.min(30, all*.55) ? 0 : (d.w ?? 2)*clamp(ago/(all*1.2)); }
  may() { const g = this.g, P = g.player; return g.started && P.alive !== false && !g.inside?.zone && !g.missions?.run && !(P.car && (P.car.v?.speed || 0) > 3.2) && !P.hero.rag && this.quiet < g.time && !(P.f?.tense > 0) && !(g.scape?.talk?.air > .25); }
  tick() {
    let a = 0, b = 0; for (const S of this.run) S.def.stay ? b++ : a++; const L = []; let sum = 0; if (a < this.cap[0] && R() < .16 && this.again()) return true;
    for (const d of this.all) { if (d.stay ? b >= this.cap[1] : a >= this.cap[0]) continue; if (this.run.some(S => S.def === d) || !this.fits(d)) continue; const w = this.want(d); if (w > 0) { L.push([w, d]); sum += w; } } for (let k = 0; k < 1 && L.length; k++) { let t = R()*sum, i = 0; while (i < L.length-1 && (t -= L[i][0]) > 0) i++; const [w, d] = L.splice(i, 1)[0]; sum -= w; if (this.start(d)) return true; } return false;
  }
  /** where people and things stand: none of it may be on the road or behind a wall */
  spots(d) { return d.C.spots ||= [...Object.values(d.cast).filter(q => !q.far && q.sit === undefined && q.voice === undefined).map(q => q.at || [0, .9]), ...Object.values(d.set || {}).filter(q => q.length < 4)]; }
  /** o: place = fixed frame, r = [near, far] */
  start(d, o = {}) {
    if (!this.g.people.ok) { this.why = 'people not loaded'; return null; } const g = this.g, P = g.player, C = compile(d); if (C.bad.length && !C.told) { C.told = true; console.warn('scene', C.bad.join(' | ')); } const c = Object.values(d.cast), seats = c.reduce((n, q) => Math.max(n, q.sit === undefined ? 0 : q.sit+1), d.seats || 0), stand = c.filter(q => q.sit === undefined && !q.far).length, v = Math.hypot(P.vx || 0, P.vz || 0), e = g.R.cam.matrixWorld.elements, f = Math.hypot(e[8], e[10]) || 1, r = o.r || d.dist || [9, 38];
    const pl = o.place || this.stage.find((d.at || 'pavement').split(' '), { r0:r[0], r1:r[1], seats, unit:d.unit ? new RegExp(`^(${d.unit.split(' ').join('|')})$`) : null, room:d.room || (stand > 2 ? 1.5 : 1.05), high:d.high, spots:this.spots(d), hidden:o.hidden ?? (d.hidden || d.stay || !!d.set), dir:v > .6 ? [P.vx/v, P.vz/v] : [-e[8]/f, -e[10]/f] }); this.why = pl ? 'cast' : 'place'; if (!pl) return null; if (this.run.some(S => dist2(S.x, S.z, pl.x, pl.z) < (S.def.stay || d.stay ? 15*15 : 34*34))) { this.why = 'close to another'; return null; }
    const S = new Scene(this, d, pl); if (!S.cast()) return null; if (d.set) S.dress(); if (pl.tb) pl.tb.held = S.T+240; this.run.push(S); return S;
  }
  /** for tests and missions: this scene, here and now */
  force(id, o = {}) { const d = this.by[id]; for (const r of o.r ? [o.r] : [[6, 26], [6, 45], [6, 70]]) { const S = this.start(d, { ...o, r }); if (S) return S; } return null; }
  update(dt) {
    if (this.lying.length || this.air.length) this.things(dt); if (!(dt > 0) || !this.g.people.ok) return; for (let i = this.run.length-1; i >= 0; i--) this.run[i]?.update(dt); if (this.testing || (this.t -= dt) > 0) return; if (!this.may()) { this.t = 2; return; } this.t = this.tick() ? 30+R()*30 : 1.6+R();
  }
  // ------------------------------------------------------------------ things that stay
  /** the name under which a thing can be drawn now, null = there is none */
  item(n) { const g = this.g; return g.things?.has(n) ? n : g.bodies.props['sc_'+n] ? 'sc_'+n : g.bodies.props[n] ? n : null; }
  grip() { return null; }
  /** flattest side down: turn and height above the ground */
  flat(n) { const F = this.F ||= {}; if (F[n]) return F[n]; const it = this.g.things?.item?.(n), w = it?.rest, b = it?.box; if (w) return F[n] = { q:new THREE.Quaternion(w[0], w[1], w[2], w[3]), y:w[4] }; if (!b) return F[n] = { q:new THREE.Quaternion(), y:.03 }; const d = [b[3]-b[0], b[4]-b[1], b[5]-b[2]], k = d.indexOf(Math.min(...d)), q = new THREE.Quaternion().setFromEuler(k === 0 ? E3.set(0, 0, Math.PI/2) : k === 2 ? E3.set(Math.PI/2, 0, 0) : E3.set(0, 0, 0)); return F[n] = { q, y:k === 0 ? -b[0] : k === 1 ? -b[1] : b[5] }; }
  /** stands as it was made: height of its origin over the ground */
  upright(n) { const b = this.g.things?.item?.(n)?.box; return b ? -b[1] : 0; }
  lay(n, x, y, z, yaw = 0, tint, min = 5, up) { n = this.item(n); if (!n) return null; const f = up ? { q:NOQ, y:this.upright(n) } : this.flat(n); if (y === null || y === undefined) y = this.g.phys.floor(x, z, this.g.city.T(x, z)+1.2, 2.5) ?? this.g.city.T(x, z)+.14; this.lying.push({ n, x, y:y+f.y, z, q:new THREE.Quaternion().setFromAxisAngle(UP, yaw).multiply(f.q), tint, t:this.g.time+min*60 }); if (this.lying.length > 40) { const i = this.lying.findIndex(q => !q.keep); this.lying.splice(Math.max(0, i), 1); } return this.lying[this.lying.length-1]; }
  /** falls or flies and stays there; owner = who misses it */
  loose(n, x, y, z, v, owner, tint) { const L = this.g.life, id = LOOSE[n]; if (id && L?.drop) return L.drop(L.thing(id, { owner, tint }), x, y, z, v, () => this.g.sound.event(/phone|cup/.test(n) ? 'drop.plastic' : /bottle/.test(n) ? 'drop.glass' : 'cloth', { x, y, z, vol:.7 })); this.fly(n, x, y, z, v, tint); return null; }
  fly(n, x, y, z, v, tint) { n = this.item(n); if (!n) return; this.air.push({ n, x, y, z, v, tint, a:R()*6, w:5+R()*5 }); }
  /** one metre pieces from a to b */
  line(n, ax, ay, az, bx, by, bz) { const T = this.g.things; if (!T.has(n)) return; V.set(bx-ax, by-ay, bz-az); const L = V.length(); if (L < .05) return; V.divideScalar(L); Q.setFromUnitVectors(UP, V); for (let i = 0; i < L; i++) { const d = Math.max(0, Math.min(i, L-1)); T.put(n, ax+V.x*d, ay+V.y*d, az+V.z*d, Q, 1); } }
  things(dt) {
    for (const S of this.run) { const r = S.rope, o = r && S.prop(r.on), A = r && S.A[r.hand]; if (!r || S.d > 60) continue; if (o) this.line('rope_piece', o.x, o.y+r.h, o.z, r.x, r.y, r.z); if (A && !A.over) this.line('rope_piece', A.x+Math.sin(A.p.yaw)*.42, A.y+1.12, A.z+Math.cos(A.p.yaw)*.42, r.x, r.y+.04, r.z); }
    const g = this.g, c = g.R.cam.position, T = g.time; for (let i = this.air.length-1; i >= 0; i--) { const q = this.air[i]; q.v[1] -= 9.8*dt; q.x += q.v[0]*dt; q.y += q.v[1]*dt; q.z += q.v[2]*dt; q.a += q.w*dt; const y = g.city.T(q.x, q.z)+.16; if (q.y < y && q.v[1] < 0) { this.air.splice(i, 1); this.lay(q.n, q.x, null, q.z, q.a, q.tint); g.sound.event(/phone|laptop|glass|bottle|cup/.test(q.n) ? 'drop.plastic' : 'cloth', { x:q.x, y, z:q.z, vol:.7 }); continue; } if (g.things.has(q.n)) g.things.put(q.n, q.x, q.y, q.z, Q.setFromEuler(E3.set(q.a, q.a*.6, 0)), 1, q.tint); }
    for (let i = this.lying.length-1; i >= 0; i--) { const q = this.lying[i], w = q.go; if (T > q.t && (q.t === 0 || !this.stage.seen(q.x, q.y, q.z))) { this.lying.splice(i, 1); continue; } if (w) { w.t += dt; const u = clamp(w.t/w.d), f = w.drop ? u*u : u*u*(3-2*u); q.x = w.a[0]+(w.b[0]-w.a[0])*f; q.y = w.a[1]+(w.b[1]-w.a[1])*f; q.z = w.a[2]+(w.b[2]-w.a[2])*f; if (u >= 1) q.go = null; } if (dist2(q.x, q.z, c.x, c.z) < 45*45 && g.things.has(q.n)) g.things.put(q.n, q.x, q.y, q.z, q.q, 1, q.tint); }
  }
}
