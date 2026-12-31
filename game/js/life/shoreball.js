// Ball games of the beach: a football that must not fall (Circle), two against two over the net with hands or with feet (Volley), matkot (Matkot).
// Every flight is a real parabola; the motion of a player starts so early that hand, foot or paddle is there when the ball arrives. The player can join the circle and take over a paddle: two rings close, press when they meet.
import { clamp, damp, dampAngle } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { el } from '../ui/hud.js';
import { WORDS, COUNT } from '../../data/beach_people.js';
import { THREE } from '../render/shared.js';
import { Group } from './shorebase.js';
const tr = a => lang() === 'he' ? a[0] : a[1];
const R = Math.random, PI = Math.PI, TAU = PI*2, G = 9.81, AX = new THREE.Vector3(), QS = new THREE.Quaternion();
/** motion: [moment of the hit, length, where the ball is then: left, up, ahead (metres of a person of size 1)] */
export const HIT = {
  ball_foot:[.30, .72, -.11, .60, .62], ball_inside:[.30, .72, -.12, .68, .22], ball_knee:[.30, .72, .02, 1.19, .26], ball_chest:[.34, .85, .02, 1.36, .17], ball_head:[.36, .80, .02, 1.87, .20],
  vol_bump:[.36, .85, .02, 1.03, .48], vol_set:[.38, .90, .02, 1.88, .20], vol_spike:[.66, 1.30, -.06, 2.36, .55], vol_serve:[.94, 1.60, -.07, 2.08, .55], mat_fore:[.20, .52, -.15, 1.28, .64], mat_back:[.20, .52, -.13, 1.28, .58], mat_low:[.22, .60, -.20, .80, .52],
};
/** which part of the body: the lower the ball comes, the lower */
const TOUCH = [['ball_chest', .22], ['ball_head', .16], ['ball_knee', .25], ['ball_foot', .27], ['ball_inside', .10]], pick = L => { let t = R(); for (const [k, w] of L) if ((t -= w) <= 0) return k; return L[0][0]; };
export class Ball {
  constructor(S, name, r, off = 0) { this.S = S; this.name = name; this.r = r; this.off = off; this.x = this.y = this.z = 0; this.f = null; this.v = null; this.q = new THREE.Quaternion(); this.w = [R(), R(), R()]; this.late = 0; this.show = true; }
  at(x, y, z) { this.x = x; this.y = y; this.z = z; this.f = this.v = null; }
  /** from where it is to a point in T seconds */
  fly(x, y, z, T) { this.f = { a:this.x, b:this.y, c:this.z, x, y, z, T, t:Math.min(this.late, T*.5) }; this.v = null; this.late = 0; this.w = [R()*6-3, R()*4-2, R()*6-3]; }
  /** true = it has arrived */
  step(dt) {
    const f = this.f, S = this.S; let came = false; if (f) { f.t += dt; const t = Math.min(f.t, f.T), k = t/f.T; this.x = f.a+(f.x-f.a)*k; this.z = f.c+(f.z-f.c)*k; this.y = f.b+(f.y-f.b)*k+.5*G*t*(f.T-t); if (f.t >= f.T) { this.late = f.t-f.T; this.f = null; this.v = [(f.x-f.a)/f.T, (f.y-f.b)/f.T-.5*G*f.T, (f.z-f.c)/f.T]; came = true; } }
    else if (this.v) { const v = this.v, y0 = S.floor(this.x, this.z)+this.r; v[1] -= G*dt; this.x += v[0]*dt; this.y += v[1]*dt; this.z += v[2]*dt; if (this.y < y0) { this.y = y0; if (v[1] < -1.2) { v[1] *= -.34; v[0] *= .55; v[2] *= .55; } else { v[1] = 0; const k = Math.max(0, 1-3.2*dt); v[0] *= k; v[2] *= k; if (Math.hypot(v[0], v[2]) < .05) v[0] = v[2] = 0; } } }
    const w = this.w, n = Math.hypot(...w)*(f || this.v && Math.hypot(this.v[0], this.v[2]) > .1 ? 1 : 0); if (n > .1 && dt) this.q.premultiply(QS.setFromAxisAngle(AX.set(w[0], w[1], w[2]).normalize(), n*dt)); return came;
  }
  /** the player runs into a ball that lies or rolls there: it flies off */
  kicked(g) { const P = g.player, v = this.v; if (!v || P.car || P.held || this.y > P.y+.7 || Math.hypot(this.x-P.x, this.z-P.z) > .48) return false; const s = Math.hypot(P.vx, P.vz); if (s < .8) return false; v[0] = P.vx*1.7; v[1] = 1.4+s*.55; v[2] = P.vz*1.7; this.S.sound('kick_1', this.x, this.y, this.z, .5); return true; }
  draw() { if (!this.show) return; const o = this.off; if (o) { AX.set(o, 0, 0).applyQuaternion(this.q); this.S.put(this.name, this.x-AX.x, this.y-AX.y, this.z-AX.z, this.q); } else this.S.put(this.name, this.x, this.y, this.z, this.q); }
}
/** the player as one of them */
class Me {
  constructor(g) { this.g = g; this.isMe = true; this.sex = 'm'; this.s = g.player.hero.s || 1; this.sh = { end:0 }; this.alive = true; }
  get x() { return this.g.player.x; } get y() { return this.g.player.y; } get z() { return this.g.player.z; } get yaw() { return this.g.player.yaw; } set yaw(v) { this.g.player.yaw = v; } get d2() { return 0; }
}
/** what football circle, volleyball and matkot have in common */
export class Game extends Group {
  constructor(S, d, ball) { super(S, d); this.ball = ball; this.who = null; this.wait = 1.2; this.ph = 'rest'; this.row = 0; this.v = [0, 0]; }
  /** o will meet the ball with this motion at the point (x, z) of the ground, T seconds from now, looking towards fx, fz */
  send(o, clip, x, z, T, fx, fz, wild = 0) {
    const h = HIT[clip], yaw = Math.atan2(fx-x, fz-z), c = Math.cos(yaw), s = Math.sin(yaw), q = o.s || 1, H = o.sh; H.clip = clip; H.yaw = yaw; H.x = x-(h[2]*c+h[4]*s)*q; H.z = z-(-h[2]*s+h[4]*c)*q; H.due = this.t+T; H.hit = false; H.wild = wild; this.who = o; this.ball.fly(x, this.S.floor(H.x, H.z)+h[3]*q, z, T);
  }
  /** the ball goes where nobody is */
  lose(x, z, T) { this.who = null; this.ph = 'dead'; this.ball.fly(x, this.S.floor(x, z)+this.ball.r, z, T); }
  play(o, clip, next, fade = .12, at = 0) { if (!o.isMe) return this.S.play(o, clip, next, fade, at); const P = this.g.player, c = this.g.people.lib.get(clip, 'm'); if (!c || !P.hero) return 0; P.hero.an.play(clip, { fade:.09, next:'loco', at }); o.sh.end = this.t+c.dur-at; return c.dur; }
  /** one player for one frame: runs to his place, starts his motion in time, looks at the ball */
  step(p, dt) {
    const h = p.sh, b = this.ball; if (p.d2 < 900) this.S.look(p, b.x, b.y, b.z); if (this.fetch === p) { this.bring(p, dt); return; }
    if (this.who === p && h.due !== undefined) { const left = h.due-this.t, lead = HIT[h.clip][0], dx = h.x-p.x, dz = h.z-p.z, d = Math.hypot(dx, dz); if (!h.hit && left <= lead) { h.hit = true; h.run = false; this.play(p, h.clip, this.ready, .1, Math.max(0, lead-left)); }
      if (!h.hit && (d > .55 || h.run && d > .15) && left-lead > .1) { h.run = true; if (p.pose) p.act(null, { fade:.15 }); const v = Math.min(5.4, d/Math.max(.12, left-lead)); p.v = damp(p.v, v, 12, dt); const k = Math.min(1, v*dt/d); p.x += dx*k; p.z += dz*k; p.yaw = dampAngle(p.yaw, d > .8 ? Math.atan2(dx, dz) : h.yaw, 11, dt); return; }
      if (h.run) { h.run = false; p.act(this.ready, { fade:.15 }); } p.v = 0; const k = left > dt ? dt/left : 1; p.x += dx*k; p.z += dz*k; p.yaw = dampAngle(p.yaw, h.yaw, 13, dt); return; }
    const [x, z, yaw] = this.home(p), dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz); if (h.end > this.S.time && !h.run) { p.v = 0; const k = Math.min(1, dt*.9); p.x += dx*k*.4; p.z += dz*k*.4; return; }
    if (d > (h.run ? .2 : 1.1)) { h.run = true; if (p.pose) p.act(null, { fade:.2 }); const v = Math.min(2.6, d*1.6+.5); p.v = damp(p.v, v, 7, dt); const k = Math.min(1, p.v*dt/d); p.x += dx*k; p.z += dz*k; p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt); return; }
    if (h.run || !p.pose) { h.run = false; p.act(p === this.rest ? 'idle_look_around' : this.ready, { fade:.25, at:R() }); } p.v = 0; if (d > .02) { const k = Math.min(1, .75*dt/d); p.x += dx*k; p.z += dz*k; } const f = this.v.length && Math.hypot(b.x-p.x, b.z-p.z) > 1 ? Math.atan2(b.x-p.x, b.z-p.z) : yaw; p.yaw = dampAngle(p.yaw, yaw === null ? f : yaw, 5, dt);
  }
  /** goes for the ball, picks it up and brings it into play again */
  bring(p, dt) {
    const h = p.sh, b = this.ball; if (h.got) { if (this.t < h.until) { p.v = 0; if (h.got === 1 && this.t > h.until-.45) { h.got = 2; } if (h.got === 2) this.carry(p, dt); return; } this.carry(p, dt); this.back(p, dt); return; }
    const d = this.S.to(p, dt, b.x, b.z, 3.4); h.t = (h.t || 0)+dt; if (d < .42 || h.t > 14) { if (h.t > 14) b.at(p.x, p.y, p.z); h.t = 0; h.got = 1; h.until = this.t+this.play(p, 'pickup', this.ready, .15)*.82; }
  }
  /** the ball in both hands before the chest */
  carry(p, dt) { const b = this.ball, s = Math.sin(p.yaw), c = Math.cos(p.yaw), k = Math.min(1, dt*12), y = (p.y ?? this.S.floor(p.x, p.z))+1.02*p.s; b.v = b.f = null; b.x += (p.x+s*.34-b.x)*k; b.z += (p.z+c*.34-b.z)*k; b.y += (y-b.y)*k; }
  /** who is nearest to the ball */
  nearest(L = this.m) { const b = this.ball; let q = null, bd = 1e9; for (const p of L) { if (p.isMe) continue; const d = (p.x-b.x)**2+(p.z-b.z)**2; if (d < bd) { bd = d; q = p; } } return q; }
  left(p) { if (this.fetch === p) this.fetch = null; if (this.who === p) { this.who = null; this.ph = 'dead'; } }
  /** the game stops: the ball falls where it is */
  hurt(p, by) { if (this.over || this.halt) return; super.hurt(p, by); const b = this.ball, f = b.f; if (f) { b.v = [(f.x-f.a)/f.T, (f.y-f.b)/f.T+.5*G*(f.T-2*f.t), (f.z-f.c)/f.T]; b.f = null; } else b.v ||= [0, 0, 0]; this.who = this.fetch = null; this.ph = 'dead'; this.row = 0; this.wait = 0; for (const q of this.m) { q.sh.got = 0; q.sh.due = undefined; } if (this.S.join?.group === this && by !== 'player') this.S.join.down(0); }
  on() { this.wait = .5; }
  update(dt) {
    const b = this.ball, came = b.step(dt); if (this.halt) { if (this.near) b.draw(); return; } if (came) this.arrive(); else if (b.kicked(this.g)) { this.S.g.life?.event('kick', b.x, b.z, { who:'player', what:'ball', tags:'beach play', k:.2 }); this.say(this.nearest(), 'sea_ball_kicked', .7, 'player'); }
    if (this.wait > 0 && (this.wait -= dt) <= 0 && this.m.length) this.start(); if (this.near) b.draw();
    if (b.f || this.fetch || this.wait > 0) this.idle = 0; else if ((this.idle = (this.idle || 0)+dt) > 2.5) { this.idle = 0; this.who = null; this.ph = 'dead'; this.start(); }     // nobody has the ball: somebody begins again
  }
}
/** a football in the air; whoever lets it fall fetches it */
export class Circle extends Game {
  constructor(S, d) { super(S, d, new Ball(S, 'football', .11, .114)); this.ready = 'ball_ready'; this.least = 3; this.a0 = R()*TAU; const n = d.want; for (let i = 0; i < n; i++) { const [x, z] = this.spot(i, n), p = this.man(x, z, Math.atan2(this.x-x, this.z-z)); if (!p) break; p.act('ball_ready', { at:R() }); } this.all = [...this.m]; const p = this.m[0]; if (p) { this.ball.at(p.x, S.floor(p.x, p.z)+1, p.z); this.fetch = p; p.sh.got = 2; p.sh.until = 0; } this.best = 0; this.offer(); }
  get r() { return 1.55+.2*this.all.length; }
  spot(i, n) { const a = this.a0+i/n*TAU, r = 1.55+.2*n; return [this.x+Math.sin(a)*r, this.z+Math.cos(a)*r]; }
  home(p) { const L = this.all, [x, z] = this.spot(L.indexOf(p), L.length); return [x, z, Math.atan2(this.x-x, this.z-z)]; }
  /** the ball to somebody; T = time of the flight */
  pass(o, T) {
    const [x, z] = this.home(o), b = this.ball, clip = pick(TOUCH), m = o.isMe ? .25 : .5, ax = x+(this.x-x)*.18+(R()-.5)*2*m, az = z+(this.z-z)*.18+(R()-.5)*2*m, d = Math.hypot(ax-b.x, az-b.z); T ||= 1+Math.min(.45, d*.06)+R()*.12; if (o.isMe) T = Math.max(T, 1.25);
    if (!o.isMe && R() < .055) { const s = R() < .5 ? .55 : -.55; this.lose(ax+(az-this.z)*s*.5+(ax-this.x)*.3, az-(ax-this.x)*s*.5+(az-this.z)*.3, T); this.missed = o; return; } this.send(o, clip, ax, az, T, b.x, b.z); if (o.isMe) this.S.join?.ring(T-HIT[clip][0]);
  }
  /** the same one again: a small one straight up */
  again(o) { const clip = pick([['ball_knee', .4], ['ball_foot', .4], ['ball_inside', .1], ['ball_head', .1]]), b = this.ball; const T = o.isMe ? 1.08 : .82+R()*.2; this.send(o, clip, b.x+(R()-.5)*.16, b.z+(R()-.5)*.16, T, this.x, this.z); if (o.isMe) this.S.join?.ring(T-HIT[clip][0]); }
  arrive() {
    const o = this.who, b = this.ball; if (!o) { this.S.sound('hit_dirt_1', b.x, b.y, b.z, .16); if (this.ph === 'dead') this.fell(); return; } if (o.isMe && !this.S.join?.met()) { this.who = null; b.v[1] *= .3; b.v[0] = (R()-.5)*3; b.v[2] = (R()-.5)*3; this.fell(true); return; }
    this.row++; o.sh.due = undefined; this.S.sound(R() < .5 ? 'kick_1' : 'kick_2', b.x, b.y, b.z, .30, 1.25); const c = COUNT.find(q => q[0] === this.row); if (c) this.count(c); else if (o.isMe && this.row > 2 && R() < .12) this.say(this.other(o), 'sea_good', 1, 'player');
    if (o.isMe ? this.S.join?.fine && R() < .5 && (o.sh.n = (o.sh.n || 0)+1) < 3 : R() < (this.S.join?.group === this ? .16 : .34) && (o.sh.n = (o.sh.n || 0)+1) < 4) { this.again(o); return; } o.sh.n = 0; const L = this.all.filter(q => q !== o && !q.gone), w = this.S.join?.group === this && !o.isMe && R() < .6 ? L.find(q => q.isMe) : null; this.pass(w || L[R()*L.length|0]);
  }
  other(o) { const L = this.m.filter(q => q !== o); return L[R()*L.length|0]; }
  count([n, he, en]) { const p = this.other(this.who); if (p && (this.near || this.S.join?.group === this) && p.d2 < 30*30) { this.g.life?.say(p, [he, en]); if (n > 9) for (const q of this.m) if (q !== this.who && R() < .4) q.gesture?.('clap_high', { mask:'upper' }); } }
  /** it lies in the sand */
  fell(mine) { if (this.S.join?.group === this) this.S.join.down(this.row); this.best = Math.max(this.best, this.row); if (this.row > 7) this.say(this.nearest(), 'sea_drop', mine ? .9 : .5, mine ? 'player' : undefined); this.row = 0; this.ph = 'dead'; this.who = null; this.fetch = this.nearest(); if (this.fetch) { this.fetch.sh.got = 0; this.fetch.sh.t = -.5; } }
  /** with the ball back to his place, then it starts again */
  back(p, dt) { const [x, z, yaw] = this.home(p); if (Math.hypot(p.x-x, p.z-z) > .5) { this.S.to(p, dt, x, z, 2); return; } p.v = 0; if (p.pose !== this.ready) p.act(this.ready, { fade:.2 }); p.yaw = dampAngle(p.yaw, yaw, 8, dt); if ((p.sh.ok = (p.sh.ok || 0)+dt) < .7) return; p.sh.ok = 0; p.sh.got = 0; this.fetch = null; this.ph = 'play'; const L = this.all.filter(q => q !== p); this.pass(L[R()*L.length|0], 1.3); }
  start() { if (!this.fetch && !this.who && !this.ball.f) this.fell(); }
  left(p) { super.left(p); const i = this.all.indexOf(p); if (i >= 0) this.all.splice(i, 1); if (this.ph === 'dead' && !this.fetch) this.wait = 1; }
  offer() { if (this.g.life) this.door = this.g.life.spot({ x:this.x, z:this.z, y:this.S.floor(this.x, this.z), r:this.r+.6, name:WORDS.circle, tags:'play', on:null, pull:1, acts:[{ id:'join', he:WORDS.join_circle[0], en:WORDS.join_circle[1], best:70, kind:'play', k:.2, if:() => this.S.join === null || !this.S.join, run:() => { this.S.enter(this); return 1; } }] }); }
  /** the player steps in */
  enter(me) { let at = 0, bd = 1e9; const n = this.all.length+1; for (let i = 0; i < n; i++) { const [x, z] = this.spot(i, n), d = (x-me.x)**2+(z-me.z)**2; if (d < bd) { bd = d; at = i; } } this.all.splice(at, 0, me); this.say(this.nearest(), 'sea_join', 1, 'player'); }
  leave(me) { const i = this.all.indexOf(me); if (i >= 0) this.all.splice(i, 1); if (this.who === me) { this.who = null; this.ph = 'dead'; this.fell(); } this.say(this.nearest(), 'sea_left', 1, 'player'); }
  done() { this.door?.end(); this.S.quit(this); }
}
/** two at the water line and one small hard ball */
export class Matkot extends Game {
  constructor(S, d) {
    super(S, d, new Ball(S, 'matball', .024)); this.ready = 'mat_ready'; this.least = 2; const a = S.yawOf(90)+(R()-.5)*.3; this.dir = [Math.sin(a), Math.cos(a)]; this.D = 3.3+R()*.5; this.T = .50; this.tint = [[[.93,.93,.90],[.20,.45,.70]], [[.85,.30,.22],[.95,.85,.40]], [[.25,.55,.35],[.93,.93,.90]]][R()*3|0]; const f = R() < .5 ? 0 : undefined;
    for (let i = 0; i < 2; i++) { const [x, z, yaw] = this.home(i), p = this.man(x, z, yaw, { f }); if (!p) break; p.wear.push(['matkot', 'handR', null, this.tint[i]]); p.act('mat_ready', { at:R() }); } this.pair = [...this.m]; const p = this.m[0]; if (p) { this.ball.at(p.x, S.floor(p.x, p.z)+1, p.z); } this.wait = .8+R(); this.offer(); this.n = 0;
  }
  home(p) { const i = typeof p === 'number' ? p : this.pair.indexOf(p), s = i ? -1 : 1; if (i < 0) { const h = p.sh; return [h.side?.[0] ?? p.x, h.side?.[1] ?? p.z, Math.atan2(this.x-p.x, this.z-p.z)]; } return [this.x+this.dir[0]*this.D*s, this.z+this.dir[1]*this.D*s, Math.atan2(-this.dir[0]*s, -this.dir[1]*s)]; }
  hit(o, T = this.T) {
    const [x, z, yaw] = this.home(o), s = Math.sin(yaw), c = Math.cos(yaw), k = R(), clip = k < .55 ? 'mat_fore' : k < .85 ? 'mat_back' : 'mat_low', m = HIT[clip], q = (R()-.5)*(o.isMe ? .3 : .75), b = this.ball, X = x+s*m[4]+c*(m[2]+q), Z = z+c*m[4]-s*(m[2]+q);
    if (!o.isMe && R() < 1/(this.S.join?.group === this ? 40 : 26)) { this.lose(x-s*(1.5+R()*3)+c*q*3, z-c*(1.5+R()*3)-s*q*3, T*1.5); return; } this.send(o, clip, X, Z, T, X+s, Z+c); if (o.isMe) this.S.join?.ring(T-m[0]);
  }
  arrive() {
    const o = this.who, b = this.ball; if (!o) { this.S.sound('hit_dirt_1', b.x, b.y, b.z, .10, 1.4); if (this.ph === 'dead') this.fell(); return; } if (o.isMe && !this.S.join?.met()) { this.who = null; this.fell(true); return; }
    this.row++; o.sh.due = undefined; this.S.sound(R() < .5 ? 'hit_wood_1' : 'hit_wood_2', b.x, b.y, b.z, .42, 1.62); const c = this.S.join?.group === this && COUNT.find(q => q[0] === this.row); if (c) this.count(c); else if (!this.S.join && this.row%31 === 9) this.say(o, 'sea_matkot', .6); this.hit(this.pair[o === this.pair[0] ? 1 : 0], this.S.join?.group === this ? Math.max(.52, .80-this.row*.012) : undefined);
  }
  count([n, he, en]) { const p = this.pair.find(q => !q.isMe); if (p) this.g.life?.say(p, [he, en]); }
  fell(mine) { if (this.S.join?.group === this) this.S.join.down(this.row); if (this.row > 12) this.say(this.nearest(), mine ? 'sea_drop' : 'sea_matkot', .5, mine ? 'player' : undefined); this.row = 0; this.ph = 'dead'; this.who = null; this.fetch = this.nearest(this.pair); if (this.fetch) { this.fetch.sh.got = 0; this.fetch.sh.t = -.3; } }
  carry(p, dt) { const b = this.ball, q = this.S.bone(p, p.pose || 'mat_ready', 0, 'handL', AX); b.v = b.f = null; if (q) { const k = Math.min(1, dt*14); b.x += (q.x-b.x)*k; b.y += (q.y-b.y)*k; b.z += (q.z-b.z)*k; } }
  back(p, dt) { const [x, z, yaw] = this.home(p); if (Math.hypot(p.x-x, p.z-z) > .4) { this.S.to(p, dt, x, z, 2); return; } p.v = 0; if (p.pose !== this.ready) p.act(this.ready, { fade:.2 }); p.yaw = dampAngle(p.yaw, yaw, 8, dt); if ((p.sh.ok = (p.sh.ok || 0)+dt) < .6) return; p.sh.ok = 0; p.sh.got = 0; this.fetch = null; this.serve(p); }
  /** a small drop, then the first stroke */
  serve(p) { const [x, z, yaw] = this.home(p), s = Math.sin(yaw), c = Math.cos(yaw), m = HIT.mat_fore; this.ph = 'play'; this.send(p, 'mat_fore', x+s*m[4]+c*m[2], z+c*m[4]-s*m[2], .42, x+s*9, z+c*9); if (p.isMe) this.S.join?.ring(.42-m[0]); }
  start() { const p = this.pair.find(q => !q.isMe); if (p && !this.fetch && !this.who && !this.ball.f) this.serve(p); }
  left(p) { super.left(p); this.end(); }
  offer() { if (this.g.life) this.door = this.g.life.spot({ x:this.x, z:this.z, y:this.S.floor(this.x, this.z), r:3.9, name:WORDS.matkot, tags:'play', pull:1, acts:[{ id:'join', he:WORDS.join_matkot[0], en:WORDS.join_matkot[1], best:70, kind:'play', k:.2, if:() => !this.S.join, run:() => { this.S.enter(this); return 1; } }] }); }
  /** the nearer of the two hands his paddle over and watches */
  enter(me) { const i = Math.hypot(this.pair[0].x-me.x, this.pair[0].z-me.z) < Math.hypot(this.pair[1].x-me.x, this.pair[1].z-me.z) ? 0 : 1, p = this.pair[i], [x, z] = this.home(i); this.rest = p; p.sh.side = [x+this.dir[1]*2.4+this.dir[0]*(i ? .8 : -.8), z-this.dir[0]*2.4+this.dir[1]*(i ? .8 : -.8)]; p.wear = p.wear.filter(w => w[0] !== 'matkot'); if (this.fetch === p) this.fetch = this.pair[1-i]; this.pair[i] = me; this.who = null; this.ball.at(this.pair[1-i].x, this.S.floor(this.x, this.z)+1, this.pair[1-i].z); this.row = 0; this.wait = 2.6; this.fetch = null; this.say(p, 'sea_mat_join', 1, 'player'); this.paddle = ['matkot', 'handR', null, this.tint[i]]; }
  leave(me) { const i = this.pair.indexOf(me), p = this.rest; if (i >= 0 && p && !p.gone) { this.pair[i] = p; p.sh.side = null; p.wear.push(['matkot', 'handR', null, this.tint[i]]); this.rest = null; this.who = null; this.ball.at(this.pair[1-i].x, this.S.floor(this.x, this.z)+1, this.pair[1-i].z); this.row = 0; this.wait = 2.4; this.say(p, 'sea_left', 1, 'player'); } }
  done() { this.door?.end(); this.S.quit(this); }
}
/** two against two; foot = the ball goes over the net with feet, chest and head */
export class Volley extends Game {
  constructor(S, d) {
    super(S, d, d.foot ? new Ball(S, 'football', .11, .114) : new Ball(S, 'volleyball', .105)); this.ready = d.foot ? 'ball_ready' : 'vol_ready'; this.least = 4; this.foot = d.foot; const c = Math.cos(d.yaw), s = Math.sin(d.yaw); this.cs = [c, s]; this.pts = [R()*14|0, R()*14|0]; this.sv = R() < .5 ? 0 : 1; this.on = [0, 0];
    for (let i = 0; i < 4; i++) { const [x, z] = this.L(...this.base(i)), p = this.man(x, z, 0); if (!p) break; p.act(this.ready, { at:R() }); } if (this.m[0]) this.dead(0); this.wait = 0; this.ball.at(...this.at0());
  }
  at0() { const p = this.m[this.sv*2] || this; return [p.x, this.S.floor(p.x, p.z)+1, p.z]; }
  /** field -> world: across along the net, away from it */
  L(a, b) { const [c, s] = this.cs; return [this.x+a*c+b*s, this.z-a*s+b*c]; }
  base(i) { const s = i > 1 ? -1 : 1; return this.spots?.[i] || [(i%2 ? -1.9 : 1.9)*s, 4.5*s]; }
  home(p) { const i = p.sh.i, [a, b] = this.base(i), [x, z] = this.L(a, b), [fx, fz] = this.L(a*.4, 0); return [x, z, Math.atan2(fx-x, fz-z)]; }
  to(i, clip, a, b, T, fa, fb) { const [x, z] = this.L(a, b), [fx, fz] = this.L(fa, fb); this.send(this.m[i], clip, x, z, T, fx, fz); }
  out(a, b, T) { const [x, z] = this.L(a, b); this.lose(x, z, T); }
  low() { return this.foot ? pick([['ball_chest', .45], ['ball_foot', .2], ['ball_knee', .25], ['ball_inside', .1]]) : 'vol_bump'; }
  /** a rally is over; w = team that made the point (left out: the very beginning) */
  dead(w) {
    this.spots = null; if (w !== undefined) this.sv = w; this.on[this.sv] ^= 1; const i = this.sv*2+this.on[this.sv], s = this.sv ? -1 : 1, L = this.spots = [0,1,2,3].map(k => { const q = k > 1 ? -1 : 1; return [(k%2 ? -1.9 : 1.9)*q, (this.sv === (k > 1 ? 1 : 0) ? 3.4 : 5)*q]; }); L[i] = [(R()-.5)*4, 8.35*s]; this.server = i; this.ph = 'fetch'; const p = this.nearest(); this.fetch = p; if (p) { p.sh.got = 0; p.sh.t = -.9; }
  }
  /** whoever has the ball: the server walks to his line, anybody else throws it to him */
  back(p, dt) {
    const i = p.sh.i, sv = this.m[this.server]; if (!sv) return; if (p !== sv) { p.v = 0; const dx = sv.x-p.x, dz = sv.z-p.z; p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt); if ((p.sh.ok = (p.sh.ok || 0)+dt) < .5) return; p.sh.ok = 0; p.sh.got = 0; const [x, z, yaw] = this.home(sv); this.fetch = null; this.ph = 'throw'; this.catcher = sv; this.play(p, 'throw_low', this.ready, .15); this.who = null; this.ball.fly(sv.x+Math.sin(sv.yaw)*.34, this.S.floor(sv.x, sv.z)+1.05, sv.z+Math.cos(sv.yaw)*.34, .8+Math.hypot(dx, dz)*.05); return; }
    const [x, z, yaw] = this.home(p); if (Math.hypot(p.x-x, p.z-z) > .35) { this.S.to(p, dt, x, z, 1.9); return; } p.v = 0; p.yaw = dampAngle(p.yaw, yaw, 7, dt); if (p.pose !== this.ready && !(p.sh.end > this.S.time)) p.act(this.ready, { fade:.25 }); if ((p.sh.ok = (p.sh.ok || 0)+dt) < 1.1) return; p.sh.ok = 0; p.sh.got = 0; this.fetch = null; this.serve(i, yaw);
  }
  serve(i, yaw) {
    const p = this.m[i], s = i > 1 ? -1 : 1, clip = this.foot ? 'ball_foot' : 'vol_serve', m = HIT[clip], S = Math.sin(yaw), C = Math.cos(yaw), q = p.s; p.sh.clip = clip; p.sh.due = undefined; this.who = null; this.ph = 'toss'; this.play(p, clip, this.ready, .12); const T = this.foot ? m[0] : .44; this.held = this.foot ? 0 : m[0]-T; this.tossT = T; this.sp = p; this.st = this.t; this.spots = null; if (p.d2 < 16*16 && R() < .5) { const a = this.pts[this.sv], b = this.pts[1-this.sv]; this.g.bubbles?.say(p, `${a} : ${b}`, 1400); } this.hitAt = [p.x+(m[2]*C+m[4]*S)*q, this.S.floor(p.x, p.z)+m[3]*q, p.z+(-m[2]*S+m[4]*C)*q]; if (!this.held) { this.ball.fly(...this.hitAt, T); }
  }
  update(dt) {
    if (!this.halt && this.ph === 'toss' && this.held && this.sp) { const u = this.t-this.st, b = this.ball; if (u < this.held) { const q = this.S.bone(this.sp, 'vol_serve', u, 'handL', AX); if (q) { b.at(q.x, q.y+.12, q.z); } } else if (!b.f) { b.fly(...this.hitAt, this.tossT); this.held = 0; } } super.update(dt); if (this.near && this.ph === 'rest') this.wait ||= .5;
  }
  knock(p, hard) { const b = this.ball; this.S.sound(this.foot ? 'kick_2' : hard ? 'punch_1' : 'kick_1', b.x, b.y, b.z, hard ? .5 : .26, hard ? 1.35 : 1.5); }
  arrive() {
    const b = this.ball, F = this.foot; if (this.ph === 'throw') { const p = this.catcher; this.fetch = p; p.sh.got = 2; p.sh.until = 0; return; } if (this.ph === 'dead') { this.S.sound('hit_dirt_1', b.x, b.y, b.z, .22); this.point(); return; }
    if (this.ph === 'toss') { const s = this.sv ? -1 : 1, k = R(), T = F ? 1.45 : 1.2+R()*.15; this.knock(this.sp, true); this.last = this.sv; if (k < .05) { this.out((R()-.5)*3, .3*s, .55); this.win = 1-this.sv; return; } if (k < .11) { this.out((R()-.5)*9, -(8.8+R()*1.5)*s, T+.1); this.win = 1-this.sv; return; } this.cross(1-this.sv, (R()-.5)*5, -(4.6+R()*2.2)*s, T, .06); return; }
    const p = this.who; if (!p) { this.point(); return; } const i = p.sh.i, tm = i >> 1, s = tm ? -1 : 1, mate = i^1; p.sh.due = undefined; this.last = tm; const side = [0,1,2,3].filter(k => k >> 1 !== tm);
    if (this.ph === 'recv') { this.knock(p); if (R() < .05) { this.win = 1-tm; this.out((R()-.5)*9, s*(6+R()*5), 1.1); return; } this.ph = 'set'; this.first = i; const a = clamp(this.base(mate)[0]*.35+(R()-.5)*1.6, -2.2, 2.2); (this.spots ||= [0,1,2,3].map(k => this.base(k)))[i] = [clamp(this.base(i)[0]*1.1, -2.6, 2.6), s*2.7]; this.to(mate, F ? pick([['ball_chest', .3], ['ball_head', .3], ['ball_knee', .4]]) : R() < .82 ? 'vol_set' : 'vol_bump', a, s*1.9, 1.28+R()*.25, this.spots[i][0], s*1.6); }
    else if (this.ph === 'set') { this.knock(p); this.ph = 'hit'; const a = clamp((this.spots?.[this.first]?.[0] ?? 1.5)+(R()-.5)*.8, -2.9, 2.9); this.soft = F || R() < .28; this.to(this.first, F ? 'ball_head' : this.soft ? R() < .5 ? 'vol_set' : 'vol_spike' : 'vol_spike', a, s*(F ? 1.9 : 1.05), F ? 1.25 : 1.22+R()*.12, a*.5, -s*5); }
    else if (this.ph === 'hit') { this.spots = null; const soft = this.soft; this.knock(p, !soft); const k = R(); if (k < .07) { this.win = 1-tm; this.out(clamp(p.x*0+(R()-.5)*3, -3, 3), s*.35, .5); return; } if (k < .16) { this.win = 1-tm; this.out((R()-.5)*7, -s*(8.6+R()*2), soft ? 1.2 : .62); return; } this.cross(1-tm, (R()-.5)*6, -s*(soft ? 2.6+R()*4 : 4.4+R()*2.8), soft ? 1.12+R()*.15 : .52+R()*.1, soft ? .22 : .42); }
  }
  /** over the net to a point of the other field; miss = how often nobody gets there */
  cross(tm, a, b, T, miss) {
    const near = [tm*2, tm*2+1].sort((p, q) => { const d = k => { const [x, z] = this.L(a, b); return (this.m[k].x-x)**2+(this.m[k].z-z)**2; }; return d(p)-d(q); })[0], p = this.m[near], [x, z] = this.L(a, b), d = Math.hypot(p.x-x, p.z-z), most = Math.max(.5, (T-.36)*4.6); if (R() < miss) { this.win = 1-tm; this.out(a, b, T+.08); return; }
    let u = a, w = b; if (d > most) { const [c, s] = this.cs, dx = p.x-this.x, dz = p.z-this.z, pa = dx*c-dz*s, pb = dx*s+dz*c, k = most/d; u = pa+(a-pa)*k; w = pb+(b-pb)*k; } this.ph = 'recv'; this.to(near, this.low(), u, w, T, u*.5, tm ? 2 : -2);
  }
  point() {
    const w = this.win ?? 1-(this.last ?? 0); this.win = undefined; this.who = null; this.pts[w]++; const a = this.pts[w], b = this.pts[1-w], won = this.m.filter(p => p.sh.i >> 1 === w), lost = this.m.filter(p => p.sh.i >> 1 !== w); this.say(R() < .5 ? won[0] : lost[0], 'sea_volley', .35); for (const p of won) if (p !== this.nearest() && R() < .6) this.play(p, ['cheer_1','clap_high','cheer_3'][R()*3|0], this.ready, .2);
    if (a >= 21 && a-b > 1) { this.pts = [0, 0]; this.S.sound('whistle_1', this.x, this.S.floor(this.x, this.z)+1.6, this.z, .3); } this.dead(w);
  }
  start() { if (!this.fetch && !this.who && !this.ball.f) this.dead(this.sv); }
  left(p) { super.left(p); this.end(); }
}
/** the player in a game: two rings that meet, a press at the right moment, a number that grows */
export class Join {
  constructor(S, group) {
    const g = this.g = S.g, P = g.player; this.S = S; this.group = group; this.me = new Me(g); this.best = S.best?.[group.d.kind] || 0; this.r = null; this.ok = false; this.walk = 0; this.t = 0; P.vx = P.vz = 0; P.held = dt => this.held(dt); group.enter(this.me); if (group.paddle) (P.hero.wear ||= []).push(this.paddle = group.paddle);
    const b = this.box = el('shring', document.getElementById('hud')); b.innerHTML = '<i></i><b></b>'; b.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;pointer-events:none;z-index:6'; const [i, k] = [b.children?.[0], b.children?.[1]]; this.a = i; this.b = k; if (i?.style) { i.style.cssText = 'position:absolute;box-sizing:border-box;width:46px;height:46px;margin:-23px;border:4px solid #f6b93b;border-radius:50%;opacity:0'; k.style.cssText = 'position:absolute;box-sizing:border-box;width:46px;height:46px;margin:-23px;border:3px solid #f4ead8;border-radius:50%;opacity:0'; }
    const n = this.num = el('shnum', document.getElementById('hud')); n.dir = lang() === 'he' ? 'rtl' : 'ltr'; n.style.cssText = 'position:absolute;left:50%;bottom:13%;transform:translateX(-50%);text-align:center;font:700 clamp(20px,3.2vh,32px) Karantina,sans-serif;color:#f4ead8;text-shadow:0 1px 5px rgba(0,0,0,.75);pointer-events:none;white-space:nowrap'; this.text(g.touch?.on ? tr(WORDS.touch) : tr(WORDS.how).replace('E', (g.input.map?.use?.[0] || 'KeyE').replace(/^Key|^Digit/, ''))); g.life?.event('join', P.x, P.z, { who:'player', what:group.d.kind, tags:'beach play friendly', k:.3 });
  }
  text(s) { this.num.textContent = s; }
  /** the ball comes: the rings meet in T seconds */
  ring(T) { this.r = { t:0, T:Math.max(.12, T), hit:null }; this.ok = false; }
  /** did he press in time? asked when the ball arrives */
  met() { this.fine = this.r?.hit === 2; return this.ok; }
  down(row) { this.r = null; if (row > this.best) { this.best = row; (this.S.best ||= {})[this.group.d.kind] = row; } this.text(`${row} ${tr(WORDS.row)} · ${tr(WORDS.best)} ${this.best}`); }
  /** one frame of the player in the game */
  held(dt) {
    const g = this.g, P = g.player, I = g.input, G = this.group, me = this.me, h = me.sh; this.t += dt; const m = I.move(); this.walk = Math.hypot(m[0], m[1]) > .5 ? this.walk+dt : 0; if (this.t > .5 && (this.walk > .28 || I.press('enter') || I.mbHit?.[2]) || G.over || !P.alive || P.hero.rag || g.missions?.scene) { this.S.quit(G); return; }
    const mine = G.who === me && h.due !== undefined, [x, z, yaw] = mine ? [h.x, h.z, h.yaw] : G.home(me), left = mine ? Math.max(.12, h.due-G.t) : .45, dx = x-P.x, dz = z-P.z, d = Math.hypot(dx, dz), v = Math.min(d > 1.2 ? 2.6 : 3.4, d/left); P.vx = d > .03 ? dx/d*v : 0; P.vz = d > .03 ? dz/d*v : 0; P.yaw = dampAngle(P.yaw, yaw, 9, dt); if (this.t < 1.4) { g.rig.yaw = dampAngle(g.rig.yaw, yaw+.34, 5, dt); g.rig.pitch = damp(g.rig.pitch, .16, 4, dt); }
    if (h.end < G.t) { const an = P.hero.an, on = an.mode === 'clip' && an.clip?.name === G.ready, run = Math.hypot(P.vx, P.vz) > .7; if (run && on) an.loco(.18); else if (!run && !on && (this.pt = (this.pt || 0)-dt) <= 0) { this.pt = .4; an.play(G.ready, { fade:.22 }); } }
    const r = this.r; if (!r) return; r.t += dt; const e = r.t-r.T; if (r.hit === null && (I.press('use') || I.press('jump') || I.mbHit?.[0]) && this.t > .3) { const q = Math.abs(e); if (q < .24) { r.hit = q < .11 ? 2 : 1; this.ok = true; g.sound.play('ui_click', { vol:.25, rate:r.hit > 1 ? 1.3 : .95 }); G.play(me, h.clip, 'loco', .08, clamp(HIT[h.clip][0]-(h.due-G.t), 0, .2)); } else if (e < 0 && q < .6) r.hit = -1; } if (r.hit === null && e > .24) r.hit = -1;
  }
  /** the rings on the screen, over the place where the ball will be met */
  frame() {
    const g = this.g, r = this.r, h = this.me.sh, c = g.R.cam, G = this.group; if (!this.a?.style) return; if (!r || h.clip === undefined || G.who !== this.me && r.t > r.T+.3) { this.a.style.opacity = this.b.style.opacity = 0; return; } const f = G.ball.f; AX.set(f ? f.x : G.ball.x, f ? f.y : G.ball.y, f ? f.z : G.ball.z).project(c); const W = innerWidth, H = innerHeight, x = (AX.x*.5+.5)*W, y = (.5-AX.y*.5)*H, k = clamp((r.T-r.t)/Math.max(.4, r.T), -.2, 1), s = Math.max(.6, 1+k*2.6);
    this.a.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; this.b.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${s.toFixed(3)})`; this.a.style.opacity = .95; this.b.style.opacity = r.hit ? 0 : .9; this.a.style.borderColor = r.hit > 1 ? '#8fd16a' : r.hit === 1 ? '#f6b93b' : r.hit < 0 ? '#e2603f' : '#f6b93b'; if (G.row > 1) this.text(`${G.row} ${tr(WORDS.row)}`);
  }
  end() { const P = this.g.player; if (P.held) P.held = null; if (this.paddle) { const L = P.hero.wear, i = L?.indexOf(this.paddle) ?? -1; if (i >= 0) L.splice(i, 1); } this.box.remove(); this.num.remove(); if (P.alive && !P.hero.rag && P.hero.an.mode === 'clip') P.hero.an.loco(.25); this.group.leave(this.me); }
}
