// The gate for every word that is meant for somebody: he must be near enough to hear it, the speaker turns to him first, and it must still be in time. Whoever is left standing notices it.
// Used by life.say, the answers (react.js), Talk.line, converse.js and the scenes. Rule, numbers and test: docs/MINDS.md "Presence", tools/test/sense.js hello()
import { clamp, dampAngle, dist2 } from '../core/util.js';
import { GR } from '../phys/world.js';
import { Target } from './target.js';
const R = Math.random, UNASKED = [120, 210], wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), LOOSE = /^(flee|fight|down|up|dive)$/, STAND = /^(chat|stand|post)$/, FOOT = /^(walk|watch)$/, can = p => STAND.test(p.state) || (p.state === 'scene' || p.state === 'watch' && !!p.brain) && !(p.v > .25);
/** how far words carry (metres); how far the face may be off while somebody speaks (50 degrees); from where on the body turns too (60 degrees); how long he may take to turn; beyond this distance a line that has begun ends */
export const FAR = { quiet:3, normal:4.5, loud:12 }, FACE = .87, BODY = 1.05, TURN = 1.3, LOST = 5;

export class Present {
  constructor(L) { this.L = L; this.g = L.g; L.g.present = this; this.W = []; this.T0 = []; this.b = null; this.noise = 1; this.nt = 0; this.wt = 0; this.shoutT = 0; this.deed = -99; this.next = 45; this.sgT = 0; this.close = { p:null, t:0, n:0 }; this.stats = { said:0, late:0, cut:0, far:0, turned:0, unseen:0, called:0, bye:0, near:0, listen:0, follow:0 }; this.log = null; L.g.on('event', e => { if (e.who === 'player') this.deed = this.T; }); }
  get T() { return this.g.people.time; } get K() { return this.g.scape?.talk; } get me() { return this.g.scape?.talk?.me || null; }
  /** the one who is meant: a person, a driver, or the hero as talk.js knows him */
  who(o) { if (!o) return null; if (o === 'player' || o === this.g.player || o === this.L.me || o === this.me) return this.me; return o instanceof Target ? o.o : o.x !== undefined ? o : null; }
  gap(p, q) { return Math.hypot(q.x-p.x, q.z-p.z); }
  /** how far the face of p is off somebody, radians: body and head as they are at this moment */
  face(p, to) { const a = wrap(Math.atan2(to.x-p.x, to.z-p.z)-(p === this.me ? this.g.player.yaw : p.yaw ?? 0)); return Math.abs(wrap(a-(p.an?.yawL || 0))); }
  /** metres per second at which `to` gets away from p */
  leaves(to, p) { const P = this.g.player; let vx = 0, vz = 0; if (to === this.me) { if (P.car) return 9; vx = P.vx; vz = P.vz; } else if (to.v > .3 && to.yaw !== undefined) { vx = Math.sin(to.yaw)*to.v; vz = Math.cos(to.yaw)*to.v; } if (p !== this.me && p.v > .3 && p.yaw !== undefined) { vx -= Math.sin(p.yaw)*p.v; vz -= Math.cos(p.yaw)*p.v; } const dx = to.x-p.x, dz = to.z-p.z; return (vx*dx+vz*dz)/(Math.hypot(dx, dz) || 1); }
  /** does `to` hear it when p says something from where he is: distance by loudness and noise, no wall between */
  hears(to, p, loud = 'normal') { const dx = to.x-p.x, dz = to.z-p.z, D = Math.hypot(dx, dz), y = to.y ?? 0; if (D > FAR[loud]*(loud === 'loud' ? Math.max(.75, this.noise) : this.noise) || Math.abs(y-(p.y ?? y)) > 2.4) return false; if (D < 1.1) return true; const h = (p.y ?? 0)+(p.state === 'sit' ? 1.25 : 1.55); return this.g.phys.cast(p.x, h, p.z, dx/D, (y+1.5-h)/D, dz/D, D-.35, GR.ray) > D-.4; }
  /** looks at somebody; what the neck cannot do the body does, and who walks stands still for it. walk = he goes on walking, only the head */
  turn(p, to, s = 2, walk) {
    if (!p.lookAt || p.rag) return; p.lookAt(to.x, (to.y ?? 0)+(to.state === 'sit' ? 1.25 : 1.6), to.z, s); if (p.state === 'crowd') { p.mood = Math.max(p.mood || 0, .55); return; } if (walk || Math.abs(wrap(Math.atan2(to.x-p.x, to.z-p.z)-p.yaw)) < BODY) return;
    if (FOOT.test(p.state) && !p.brain) p.P?.stop(p, s, to.x, to.z); else if (can(p)) { let q = this.T0.find(q => q.p === p); if (!q) this.T0.push(q = { p, to, y:p.yaw, t:0, back:STAND.test(p.state) }); q.to = to; q.t = this.T+s; }
  }
  // ------------------------------------------------------------------ the gate
  /** p says something to `to`: speak() makes him say it, it lasts s seconds. Returns the seconds until it is over, 0 = it is not said. o.loud quiet|normal|loud, o.walk = both walk, only the head turns, o.side = they walk side by side, o.must = a written scene: said in the end, o.hello = answer to a hello, o.on = when he begins */
  word(p, to, s, speak, o = {}) {
    to = this.who(to); const me = this.me, T = this.T; if (!to || to === p || !me) { speak(); return s; } if (to === me && p !== me && p.lookAt && !this.asked(p, o)) { if (T < this.next || this.gap(p, me) > 5 || this.face(p, me) > 1.3) { this.stats.kept = (this.stats.kept || 0)+1; return 0; } this.next = T+UNASKED[0]+R()*(UNASKED[1]-UNASKED[0]); } const loud = o.loud || 'normal', w = { p, to, s, speak, loud, o, on:false, t0:T, end:T+TURN+s, D:this.gap(p, to), k:0, bad:0 }; for (let i = this.W.length-1; i >= 0; i--) if (this.W[i].p === p) this.W.splice(i, 1);
    if (p === me || !p.lookAt) { this.W.push(w); this.start(w); return s; } if (!this.hears(to, p, loud) && !o.must) { this.stats.far++; return this.late(p, to, o); }
    if (to === me && !o.walk && !o.must && !o.loose) this.bind(p, s+6); this.turn(p, to, s+1.2, o.walk || o.side); this.W.push(w); const f = o.side ? 0 : this.face(p, to); if (f <= FACE) { this.start(w); return s; } this.stats.turned++; return s+.25+(f-FACE)/3.4;
  }
  /** has the player given him a reason to speak to him: a deed a moment ago, a talk that is going on, somebody who serves him or belongs to a scene. All others keep it to themselves, but for one in two or three minutes */
  asked(p, o = {}) { const T = this.T; return !!(o.must || o.asked || o.hello !== undefined || this.b?.p === p || p.duty || p.home || p.mission || p.scene || p.helper || p.foe && (p.foe === this.g.player || p.foe.me) || T < this.deed+7 || p.meT > T-20); }
  /** may somebody come up to the player of his own accord now? Then the turn is his. early = seconds he may be too early, because he has a reason */
  may(p, early = 60) { if (this.T < this.next-early) return false; this.next = this.T+UNASKED[0]+R()*(UNASKED[1]-UNASKED[0]); p.meT = this.T+40; return true; }
  /** the player began it: what p says to him now is an answer */
  due(p) { if (p) p.meT = this.T; }
  // ------------------------------------------------------------------ without a word
  /** who comes near and sees the player looks at him for a moment, nods, looks away, takes the phone or the watch; everybody once in a while, and many not at all */
  signs() {
    const g = this.g, P = g.player, T = this.T, me = this.me; if (!me || P.car || !P.alive || g.missions?.scene) return; const bad = P.hp < 45; for (const p of g.people.near) {
      if (p.d2 > 34 || p.d2 < .4 || p.sgn > T || !p.alive || p.gone || p.rag || p.brain || p.keep || p.say > T || !/^(walk|watch|chat|sit|wait|stand)$/.test(p.state) || this.b?.p === p) continue; const dx = P.x-p.x, dz = P.z-p.z, D = Math.sqrt(p.d2); if ((Math.sin(p.yaw)*dx+Math.cos(p.yaw)*dz)/D < .3 || Math.abs((p.y ?? P.y)-P.y) > 1.5) continue;
      p.sgn = T+20+R()*55; const m = g.minds?.of(p), r = R(), c = m?.curious ?? .5, k = m?.kind ?? .5, shy = m?.shy ?? .4; if (bad) { p.lookAt(P.x, P.y+1.3, P.z, 1.8+R()*1.4); if (r < .25) this.sign(p, 'hands_mouth'); continue; } if (p.arms ? r < .8 : r > .34+c*.42) { if (!p.arms && !p.co && p.state === 'walk' && r > .93) { p.hold?.('phone_text', 'upper'); p.armsEnd = T+3+R()*5; } else if (r > .9) this.sign(p, 'look_watch'); continue; }
      if (r < shy*.12) p.lookAt(P.x, P.y+.2, P.z, .7); else p.lookAt(P.x, P.y+1.6, P.z, .6+R()*.9); this.stats.signs = (this.stats.signs || 0)+1; if (r < .05+k*.09) g.after(.2, () => this.sign(p, 'g_nod')); else if (r < .05+k*.09+c*.05) { const q = this.friend(p); if (q && !q.arms) g.after(.7, () => { if (!q.gone && !q.rag && !P.car) q.lookAt(P.x, P.y+1.6, P.z, 1); }); }
    }
  }
  /** plain text that is no row of the dialogue data: g.present.text(p, 'טקסט') instead of p.speak('טקסט'). to = the player or a person; seconds, 0 = nobody was there. o.loud = 'loud' for a call, o.must = a line of a mission that has to be said */
  text(p, text, to = 'player', o) { const w = this.who(to), s = Math.max(.8, .5+text.length*.064); return this.word(p, w, s, () => p.speak(text, s*1000+500, { secs:s, you:w?.sex || 'm', me:w === this.me }), { loose:true, ...o }); }
  start(w) { w.on = true; w.t0 = this.T; if (w.p === this.me && w.to?.lookAt) w.to.meT = this.T; w.end = this.T+w.s; w.D = this.gap(w.p, w.to); this.stats.said++; if (this.log && w.p !== this.me) this.log.push({ t:this.T, p:w.p, hero:w.to === this.me, D:w.D, f:Math.round((w.o.side ? 0 : this.face(w.p, w.to))*57.3), loud:w.loud, s:w.s, k:w.o.why || '' }); w.speak(); w.o.on?.(); }
  /** stops in the middle of a line because the other one goes away */
  cut(w) { const p = w.p; this.stats.cut++; if (this.log) this.log.push({ t:this.T, p, cut:true, D:this.gap(p, w.to), hero:w.to === this.me }); this.g.scape?.hush(p, .35); this.g.bubbles?.clear(p); p.say = this.T; p.an?.layer?.('gest', null); if (p === this.me) this.g.hud?.subtitle?.('', '', 1); else this.left(p, w.to); }
  /** the answer has nobody any more: no words after somebody who is gone. A look, a shrug, a word to the friend, and one in seven calls after him */
  late(p, to, o = {}) {
    this.stats.late++; if (to !== this.me || !p.lookAt || p.rag || LOOSE.test(p.state)) return 0; const T = this.T, m = this.g.minds?.of(p), D = this.gap(p, to), r = R(), q = this.friend(p); if (this.b?.p === p) this.free(); this.turn(p, to, 1.6, p.state === 'walk'); if (T < this.shoutT) return 0;
    if (r < .07+.05*(m?.hot ?? .4)+.04*(m?.funny ?? .4) && D < 10 && o.hello !== undefined) { this.shoutT = T+14; this.stats.called++; this.g.after(.35, () => this.call(p, to, 'pr_late')); } else if (q && r < .42) { this.shoutT = T+9; this.g.after(.9, () => this.tell(p, q, 'pr_late_us')); } else if (r < .7 && D < 14) this.g.after(.6, () => this.sign(p, 'fid_shrug')); return 0;
  }
  /** left standing in the middle of his sentence */
  left(p, to) { const T = this.T, m = this.g.minds?.of(p); if (this.b?.p === p) this.free(); if (!p.lookAt || p.rag || LOOSE.test(p.state)) return; this.turn(p, to, 2.2, p.state === 'walk'); if (to !== this.me) return; this.L.like(p, -.04); const r = R(), q = this.friend(p); this.g.after(.45+R()*.4, () => { if (p.gone || p.rag || !p.alive || p.say > this.T) return; if (r < .2+.2*(m?.hot ?? .4) && this.gap(p, to) < 10 && T > this.shoutT) { this.shoutT = T+12; this.stats.called++; this.call(p, to, 'pr_left'); } else if (r < .55) { this.sign(p, 'fid_shrug'); if (q) this.tell(p, q, 'pr_left_low'); else this.K && this.low(p, 'pr_left_low'); } else this.sign(p, r < .8 ? 'shake_head' : 'fid_shrug'); }); }
  /** one short loud line after somebody's back */
  call(p, to, kind) { if (p.gone || p.rag || !p.alive) return 0; const K = this.K, l = K?.L.pick([kind], p, K.ctx(p, to), K.V); return l ? K.line(p, [l[0], l[1], l[2], { ...l[3], shout:true }], 'm', to, { loud:'loud', walk:p.state === 'walk', why:kind }) : 0; }
  tell(p, q, kind) { if (p.gone || q.gone || p.rag) return 0; return this.L.say(p, kind, 0, q); }
  /** to himself */
  low(p, kind) { const K = this.K, l = K?.L.pick([kind], p, K.ctx(p), K.V); if (l) K.line(p, l, 'm', null); }
  sign(p, clip) { if (!p.gone && !p.rag && p.alive && p.gesture) p.gesture(clip, { mask:'upper', fade:.22, once:true }); }
  /** whoever belongs to him and stands beside him */
  friend(p) { const L = p.co?.m || p.group?.m || p.scene?.m; if (L) for (const q of L) if (q !== p && !q.gone && !q.rag && dist2(q.x, q.z, p.x, p.z) < 9) return q; return null; }
  // ------------------------------------------------------------------ bound to each other while they talk
  /** stands, looks, waits for the next word of the player: s seconds. both = the player has turned to him himself: then g.focus tells the camera (player/camera.js) */
  bind(p, s = 6, both) { if (!p?.lookAt || p === this.me) return; const T = this.T; let b = this.b; if (b?.p !== p) { if (b) this.free(); b = this.b = { p, t0:T, until:0, n:0, asked:false, k:0, seat:!FOOT.test(p.state) }; } b.n++; b.until = Math.max(b.until, T+s); if (both && !b.both) { b.both = true; this.g.focus = { p, t:this.g.time }; } }
  bound(p) { return this.b?.p === p; }
  /** somebody of a company speaks with one who does not belong to it: the others wait with their own talk */
  talking(C) { if (this.b && C.m.includes(this.b.p)) return true; for (const w of this.W) if (w.to === this.me && C.m.includes(w.p)) return true; return false; }
  /** he is turned to somebody by the gate: his company does not turn him away */
  holds(p) { if (this.b?.p === p) return true; for (const w of this.W) if (w.p === p && !w.o.side) return true; return false; }
  free() { const b = this.b; this.b = null; this.g.focus = null; if (!b) return; const p = b.p; if (!p.gone && p.state === 'watch' && !p.brain && !p.held_) p.until = Math.min(p.until, this.T+.4); }
  held(dt) {
    const b = this.b, p = b.p, P = this.g.player, T = this.T, me = this.me; if ((b.k -= dt) > 0) return; b.k = .2; if (p.gone || !p.alive || p.rag || LOOSE.test(p.state) || P.car || !P.alive || p.brain && p.own !== 'mind' && p.state !== 'crowd') { this.free(); return; }
    const D = this.gap(p, me), Q = this.L.reach_, talks = this.W.some(w => (w.p === p || w.p === me) && (w.to === p || w.to === me) && w.end > T); if (Q.w && Q.w.t?.o === p || Q.q?.o?.at === p) b.until = Math.max(b.until, T+2.5); if (talks) b.until = Math.max(b.until, T+(b.asked ? 3 : 5));
    if (D > 4.4 || D > 2.8 && this.leaves(me, p) > .6) { if (talks) return; const said = b.n > 1 || T-b.t0 > 5; this.free(); if (said && D < 4.6 && R() < .45) this.L.say(p, 'pr_bye_back', 0, 'player'); else if (p.lookAt) this.turn(p, me, 1.4, true); return; }
    if (FOOT.test(p.state) && !p.brain) p.P.stop(p, .7, me.x, me.z); this.turn(p, me, .7); if (!b.asked && !talks && T > b.until-2.4 && b.n < 3 && R() < .5) { b.asked = true; if (D < 3.4 && this.L.say(p, 'pr_wait', 0, 'player')) b.until = T+3.5; } else if (T > b.until) { b.asked = true; if (!b.seat && D < 4) { this.stats.bye++; const s = this.L.say(p, 'pr_bye', 0, 'player'); this.b = null; this.g.focus = null; if (!p.brain) p.until = T+s*.8; } else this.free(); }
  }
  // ------------------------------------------------------------------ a hello
  /** does it happen in passing: the player moves, or the other one walks */
  passing(p) { const P = this.g.player, m = this.g.input.move?.() || [0, 0]; return P.speed > .6 || Math.hypot(m[0], m[1]) > .3 || p.state === 'walk' && !this.bound(p); }
  hour() { const h = this.g.sky.hours; return h > 4.5 && h < 11 ? 'morning' : h > 17.5 || h < 4 ? 'evening' : ''; }
  /** a short line: under a second, whatever the recording says */
  short(p, kinds, to, o) { const K = this.K; if (!K) return 0; const C = { ...K.ctx(p, to), short:1 }, h = this.hour(); let l = null; for (let i = 0; i < 4 && (!l || K.V.lasts(l[0]) > 1.05); i++) l = K.L.pick(R() < .5 && h ? [`${kinds}_${h}`, kinds] : [kinds], p, C, K.V); return l ? K.line(p, l, 'm', to, { ...o, s:K.V.lasts(l[0]) || .25+l[1].length*.06 }) : 0; }
  /** the player says hello to somebody who stands: not a speech, rather one of the shorter lines; seconds */
  brief(a, t, kinds, max = 2.4) { const K = this.K, me = this.me; if (!K) return 0; const C = { ...K.ctx(me, t.o), short:1.6 }; let l = null; for (let i = 0; i < 6; i++) { const q = K.L.pick(R() < .3 ? ['pr_hi', kinds] : [kinds], me, C, K.V); if (!q) break; if (!l || K.V.length(q[1], q[0], me) < K.V.length(l[1], l[0], me)) l = q; if (K.V.length(l[1], l[0], me) <= max) break; } return l ? K.line(me, l, t.o.sex || 'm', t.o) : 0; }
  /** the player says hello in passing: a short word, a look, a short word back while both go on. The one who walks past a player who stands may stop */
  hello(t, e) {
    const p = t.o, g = this.g, P = g.player, s = this.short(this.me, 'pr_hi', p, {}) || .6, T = this.T, still = P.speed < .4 && Math.hypot(...(g.input.move?.() || [0, 0])) < .3, m = g.minds?.of(p); if (P.speed < 2.4) this.L.move('player', 'wave_1', { arms:1 });
    g.after(.12+R()*.1, () => { if (!p.gone && !p.rag && this.hears(p, this.me, 'loud')) p.lookAt?.(this.me.x, this.me.y+1.6, this.me.z, 2); }); const stops = still && e.ok && !p.co && (m?.hurry ?? .3) < .55 && R() < .45+.5*Math.max(0, this.L.like(p)); if (p.state === 'walk') p.slow = T+2.2;
    g.after(Math.min(.95, Math.max(s*.85, .4)+R()*.2), () => { if (p.gone || p.rag || !p.alive || LOOSE.test(p.state)) return; if (!this.hears(this.me, p)) { this.late(p, this.me, { hello:true }); return; } if (stops) { this.bind(p, 5, true); this.L.reach_.offer(p, 'greet', 1, true); p.P?.stop(p, 1.2, this.me.x, this.me.z); } const back = Math.abs(wrap(Math.atan2(this.me.x-p.x, this.me.z-p.z)-p.yaw)); if (p.arms === 'phone_talk' || !stops && back > 1.9) { this.sign(p, 'wave_2'); return; } // on the phone, or already past him: a hand
      this.short(p, e.ok ? 'pr_hi_back' : 'pr_busy', this.me, { walk:!stops, hello:true, why:'pass' }); if (e.ok && R() < .3) this.sign(p, 'g_nod'); }); return s;
  }
  // ------------------------------------------------------------------ too close, listening, walking behind somebody
  watch(dt) {
    const g = this.g, P = g.player, T = this.T, me = this.me, C = this.close; this.noise = g.rally?.on && g.rally.crowd?.inside?.(P.x, P.z) ? /cheer|chant|boo|sing|panic/.test(g.crowd?.hear?.mode) ? .65 : .85 : g.sky.rain > .4 ? .85 : 1; if (!me || P.car || P.sit || !P.alive || P.f?.busy || g.missions?.scene || g.missions?.busy) { C.p = null; return; }
    let c = null, cd = .5, F = null, fd = 1e9; const sp = P.speed; for (const p of g.people.near) { if (p.d2 > 90 || !p.alive || p.gone || p.rag || p.keep || p.mission || p.brain || p.duty || p.home || p.crowd !== undefined || LOOSE.test(p.state)) continue; const d = dist2(p.x, p.z, P.x, P.z); if (d < cd && Math.abs((p.y ?? P.y)-P.y) < 1.5) { cd = d; c = p; }
      if (p.state === 'walk') { const dx = p.x-P.x, dz = p.z-P.z, D = Math.sqrt(d); if (sp > .5 && D < 9 && D > 1 && (P.vx*dx+P.vz*dz)/(sp*D) > .78 && (Math.sin(p.yaw)*dx+Math.cos(p.yaw)*dz)/D > .6) { p.tail = (p.tail || 0)+dt; if (D < fd && !p.co) { fd = D; F = p; } } else if (p.tail) p.tail = Math.max(0, p.tail-dt*.7); } }
    if (c && sp < .5 && !(this.b?.p === c && this.b.n > 2) && c.say < T) { if (C.p !== c) { C.p = c; C.t = 0; C.n = 0; } C.t += dt; if (C.t > 1.1 && C.n === 0) { C.n = 1; this.turn(c, me, 1.5); } else if (C.t > 2.2 && C.n === 1) { C.n = 2; this.stats.near++; this.crowded(c, 0); } else if (C.t > 7 && C.n === 2) { C.n = 3; this.crowded(c, 1); } } else if (C.p) { C.t -= dt*2; if (C.t < 0) C.p = null; }
    if (F && F.tail > 7 && !(F.tailN > 0)) { F.tailN = 1; F.lookAt(P.x, P.y+1.6, P.z, 1.3); } else if (F && F.tail > 12 && F.tailN === 1) { F.tailN = 2; this.deed = T; this.stats.follow++; F.P.stop(F, 3.5, P.x, P.z); this.L.say(F, 'pr_follow', 0, 'player'); this.L.like(F, -.1); } else if (F && F.tail > 20 && F.tailN === 2) { F.tailN = 3; this.L.like(F, -.25); this.call(F, me, 'pr_follow_hot'); if (F.courage < .55) g.after(1, () => { if (!F.gone && F.alive && !F.rag) F.P.flee(F, P, 9); }); else F.P.stop(F, 4, P.x, P.z); }
    this.ear(dt, sp); if ((this.sgT -= dt) <= 0) { this.sgT = .35; this.signs(); }
  }
  /** somebody stands on his toes */
  crowded(p, n) { this.deed = this.T; const hot = (this.g.minds?.of(p)?.hot ?? p.temper) > .6, P = this.g.player; this.L.say(p, n && hot ? 'pr_close_hot' : 'pr_close', 0, 'player'); this.L.like(p, n ? -.2 : -.06); this.g.after(1.2, () => { if (p.gone || p.rag || !p.alive || dist2(p.x, p.z, P.x, P.z) > 2) return; if (n && hot && p.courage > .5) { this.L.act(p, 'shove', 'player'); return; } if (this.b?.p === p) this.free(); if (FOOT.test(p.state) && !p.brain) { if (p.co) p.co.go?.(); p.until = 0; p.state = 'walk'; } else if (p.co?.state === 'stand') p.co.walkOn(); }); }
  /** the player stands with his nose in the talk of others; from a good metre on he may listen as long as he likes */
  ear(dt, sp) {
    const V = this.g.converse, C = V?.loud, P = this.g.player; if (!C || C.over || !C.conv?.on || sp > .4 || C.m.includes(this.b?.p)) { if (this.lis) this.lis.t = Math.max(0, this.lis.t-dt); return; } let b = null, bd = 1.6; for (const p of C.m) { const d = dist2(p.x, p.z, P.x, P.z); if (d < bd) { bd = d; b = p; } } const S = this.lis?.C === C ? this.lis : this.lis = { C, t:0, n:0 }; if (!b) { S.t = Math.max(0, S.t-dt); return; } S.t += dt;
    if (S.t > 8 && S.n === 0) { S.n = 1; b.lookAt(P.x, P.y+1.6, P.z, 1.4); } else if (S.t > 16 && S.n === 1) { S.n = 2; this.stats.listen++; V.aside_(C, b, 'pr_listen_us'); } else if (S.t > 32 && S.n === 2) { S.n = 3; this.deed = T; const q = C.m.find(q => q !== b) || b; this.L.say(q, 'pr_listen', 0, 'player'); this.L.like(q, -.05); this.g.after(2.6, () => { if (!C.over) V.away(C); }); }
  }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    if (!(dt > 0) || !this.g.people.list) return; const T = this.T, me = this.me; if (!me) return; for (let i = this.T0.length-1; i >= 0; i--) { const q = this.T0[i], p = q.p; if (p.gone || p.rag || !p.alive || !can(p) || q.to.gone) { this.T0.splice(i, 1); continue; } const on = T < q.t, y = on ? Math.atan2(q.to.x-p.x, q.to.z-p.z) : q.y; if (!on && (!q.back || Math.abs(wrap(p.yaw-y)) < .06)) { this.T0.splice(i, 1); continue; } p.yaw = dampAngle(p.yaw, y, on ? 6 : 3, dt); }
    for (let i = this.W.length-1; i >= 0; i--) {
      const w = this.W[i], p = w.p, to = w.to; if (p.gone || p.rag || p.alive === false || p.state === 'down' || w.on && T > w.end) { this.W.splice(i, 1); continue; }
      if (!w.on) { if (to.gone || !w.o.must && !this.hears(to, p, w.loud)) { this.W.splice(i, 1); this.late(p, to, w.o); continue; } this.turn(p, to, w.s+1, w.o.walk); if (this.face(p, to) <= FACE) this.start(w); else if (T-w.t0 > TURN) { if (w.o.must) this.start(w); else { this.W.splice(i, 1); this.stats.unseen++; this.K?.breath?.(p, 'mhm', 0); } } continue; }
      if ((w.k -= dt) > 0) continue; w.k = .12; const D = this.gap(p, to), far = to.gone || D > (w.loud === 'loud' ? 13 : w.o.must ? 9 : LOST) || !w.o.must && w.loud !== 'loud' && D > 2.2 && D > w.D+.9 && this.leaves(to, p) > .7; if (far && w.end-T > .3 && !(w.o.walk && w.end-T < .9)) { this.W.splice(i, 1); this.cut(w); continue; } if (p !== me && p.lookAt && to === me) { p.lookAt(to.x, to.y+1.6, to.z, .6); if (!w.o.walk && !w.o.must && this.face(p, to) > FACE && (w.bad += .12) > .3) { w.bad = 0; this.turn(p, to, w.end-T+.5); } }
    }
    if (this.b) this.held(dt); if ((this.wt -= dt) <= 0) { this.wt = .25; this.watch(.25); }
  }
}
