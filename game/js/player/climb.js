// Up, over, under: one key finds the motion that fits what stands in the way. What stands there is measured from the colliders (how high, how deep, room above and behind), never taken from a list.
// Climb = the player (key, hanging, crouching, crawling, rolling); measure, plan and Way also serve the people of the street (actors/over.js). Who can do what: data/climb.js.
import { groups, G } from '../phys/world.js';
import { clamp, damp, dampAngle, wrap, smooth } from '../core/util.js';
import { MOVES, ABLE } from '../../data/climb.js';
const SOLID = groups(0xffff, G.STATIC|G.THIN|G.CAR), STEPS = [.38,.45,.53,.61,.69,.77,.85,.93,1.01,1.09,1.17,1.25,1.33,1.41,1.5,1.6,1.7,1.85,2,2.2,2.4,2.6,2.8,3], N = STEPS.length, D = new Float32Array(N), { sin, cos, atan2, abs, min, max, hypot, PI } = Math;
/** half height of the capsule: standing, crouching, on hands and knees, flat; and how fast one is */
export const HH = [.60, .34, .12, .02], PACE = [0, 1.4, .95, .5];
/** what stands in front of somebody at (x, y, z) who looks in direction yaw, or null. d = way to it, F = direction straight at it, h = height, depth, ground = height of the ground behind, rise = after how much depth it goes on upwards,
 *  under = free height below it, room = free height on top, head = over the own head, pass = the way over it is free, car */
export function measure(g, x, y, z, yaw, reach, o = {}) {
  const P = g.phys, s = sin(yaw), c = cos(yaw), at = h => P.cast(x, y+h, z, s, 0, c, reach, SOLID); let d = Infinity, k = 0; for (let i = 0; i < N; i++) { D[i] = at(STEPS[i]); if (D[i] < d) { d = D[i]; k = i; } } if (d === Infinity) return null;
  let a = 0; while (D[a] > d+.3) a++; let b = a; while (b < N-1 && D[b+1] < d+.6) b++; if (b === N-1) return null; // one piece without a gap from a to b
  const edge = (lo, hi, top) => { for (let i = 0; i < 4; i++) { const m = (lo+hi)/2; if ((at(m) < d+.6) === top) lo = m; else hi = m; } return (lo+hi)/2; }; let h = edge(STEPS[b], STEPS[b+1], true); o.under = a ? edge(STEPS[a-1], STEPS[a], false) : 0;
  const q = P.castN(x, y+STEPS[k], z, s, 0, c, reach, SOLID), n = q?.normal; let nx = -s, nz = -c; if (n && hypot(n.x, n.z) > .35) { const l = hypot(n.x, n.z)*(n.x*s+n.z*c > 0 ? -1 : 1); nx = n.x/l; nz = n.z/l; } const F = o.F = atan2(-nx, -nz), turn = wrap(F-yaw); if (abs(turn) > 1.05) return null;
  const car = o.car = q?.collider.parent()?.userData?.car || null; if (car && (car.v?.speed || 0) > 1.2) return null; o.d = d*cos(turn); const fs = o.fs = sin(F), fc = o.fc = cos(F), X = x+fs*o.d, Z = z+fc*o.d, down = (e, hh, m) => P.cast(X+fs*e, y+hh, Z+fc*e, 0, -1, 0, m, SOLID);
  { const t = down(.07, h+.25, .7); o.sheet = t === Infinity || t < .01; if (!o.sheet) h += .25-t; } o.depth = 2.9; o.rise = 0; let e0 = 0; for (let e = .15; e < 2.9; e += .15) { const t = down(e, h+.28, h+7), v = t === Infinity ? -7 : h+.28-t; if (t < .02 || v > h+.2) { o.rise = e; break; } if (v < h-.34) { o.depth = e-(e-e0)/2; break; } e0 = e; }
  { const t = down(min(o.depth, 2.9)+.55, h+.28, h+7); o.ground = t === Infinity ? -7 : h+.28-t; } o.h = h; o.head = 1.5+min(4, P.cast(x, y+1.5, z, 0, 1, 0, 4, SOLID)); { const e = min(o.rise || 9, o.depth)*.5, w = min(.36, e); o.room = .1+min(4, P.cast(X+fs*w, y+h+.1, Z+fc*w, 0, 1, 0, 4, SOLID)); }
  o.pass = !o.rise && P.cast(x, y+h+.45, z, fs, 0, fc, o.d+o.depth+.6, SOLID) === Infinity; o.x = X; o.z = Z; o.y = y; return o;
}
/** the motion that fits: name of MOVES, 'hang', 'crawl' or null. A = row of ABLE, v = how fast he comes */
export function plan(o, A, v) {
  const h = o.h, deep = min(o.depth, o.rise || 9), over = !o.rise && o.pass && o.ground > -5, top = deep >= .3 && o.room > 1.15; if (o.head < min(h, 1.9)+.7 && h > 1.5) return null;
  if (o.under > .5 && (h > A.over || o.depth > .8 || !over)) return o.under > 1 ? 'duck_under' : 'crawl'; if (h < .36) return null;
  if (h < .85) { if (over && deep < (h < .76 ? .26 : .45)) return v > 2.8 ? null : h < .76 ? 'step_over' : A.over ? 'vault_both' : null; return top && h <= A.top ? 'step_up' : null; }
  if (over && deep < .8 && h <= A.over && (v > 2.4 || deep < .55)) return v > 2.4 && A.run ? 'vault' : 'vault_both'; if (over && v > 3 && A.run && deep > 1.1 && deep < 2.3 && h < 1.2) return 'slide_bonnet';
  if (top && h <= A.top) { if (h <= 1.4) return 'climb_low'; if (h <= 1.92) return 'climb_mid'; if (h <= 2.36) return 'climb_up'; return A.hang && h <= 2.9 ? 'hang' : null; }
  if (over && deep < .8 && h <= A.thin) return h <= 1.66 ? 'climb_over' : 'climb_over_2'; return null;
}
const O3 = [0,0,0], S = [0,0,0];
/** one motion over something: where the root is at every moment. w = who ({ x, y, z, yaw }) */
export class Way {
  constructor(name, c, o, w, v, rate = 1) {
    const R = MOVES[name], B = c.obstacle || { height:0, near:0 }, T = this.T = c.dur, m = c.move, back = R.back || 0, near = B.near+back; this.name = name; this.c = c; this.R = R; this.F = o.F; this.fs = o.fs; this.fc = o.fc; this.my = m[1]; this.mz = m[2]; this.y = w.y; this.over = B.far !== undefined; this.under = !!B.under; const down = m[1] < 0;
    this.dh = this.under || name === 'step_over' ? 0 : down ? 0 : o.h-B.height; this.rate = clamp(this.over ? v/max(.6, m[2]/T) : 1+v*.06, 1, R.rate)*rate; let e = o.d-near, t0 = 0; if (e < 0 && this.over && !this.under) { t0 = min(.3*T, -e/m[2]*T); e = 0; }
    this.sx = o.x-o.fs*near; this.sz = o.z-o.fc*near; this.t = this.t0 = t0; const q = m[2]*t0/T; this.ox = w.x-this.sx-o.fs*q; this.oz = w.z-this.sz-o.fc*q; this.tb = clamp(hypot(this.ox, this.oz)/max(v, 2.2)*this.rate, .12, .5); this.w0 = wrap(w.yaw-o.F); this.b = hypot(this.ox, this.oz);
    this.ex = this.over ? this.under ? 0 : max(0, o.depth-(B.far-B.near))+back : down ? 0 : min(0, min(o.depth, o.rise || 9)*.5-(m[2]-near)); this.yE = this.over ? o.ground : 0; this.falls = this.over && !this.under && o.ground < -.55; this.end = this.falls ? R.off : T; this.o = o;
  }
  /** the root at clip time t */
  at(t, out = O3) {
    const T = this.T, k = t/T, R = this.R, u = 1-smooth(0, this.tb, t-this.t0), r = smooth(0, R.g, t); let y = this.my*k; if (this.over) { const z = this.falls ? 0 : smooth(R.off*.9, min(T, R.off*1.35), t); y += this.dh*r*(1-z)+(this.falls ? 0 : this.yE*(this.under ? smooth(0, T, t) : z)); } else y += this.dh*r;
    const f = this.mz*k+this.ex*(this.over ? smooth(R.g, R.off, t) : smooth(T*.45, T*.9, t)); out[0] = this.sx+this.fs*f+this.ox*u; out[1] = this.y+y; out[2] = this.sz+this.fc*f+this.oz*u; return out;
  }
  yaw(t) { return this.F+this.w0*(1-smooth(0, max(.16, this.tb), t-this.t0)); }
}
export class Climb {
  constructor(P) { this.P = P; this.g = P.g; this.m = null; this.h = null; this.o = {}; this.o2 = {}; this.low = 0; this.hold = 0; this.key_ = false; this.fresh = false; this.rt = 0; this.room = 9; this.r = null; this.at = 0; this.free = 1; this.narrow = false; }
  get busy() { return !!(this.m || this.h); }
  /** no fight: on the ground, rolling, or under something too low to stand */
  get tight() { return this.low > 1 || !!this.r || this.low > 0 && this.room < 1.8; }
  /** lets go of everything (a fall, a car, another place) */
  off() { this.m = this.h = this.r = null; this.low = 0; this.key_ = false; this.size(0); if (this.narrow) this.slim(false); }
  size(i) { const P = this.P, hh = HH[i]; if (P.hh === hh) return; P.hh = hh; P.col.setHalfHeight(hh); if (P.col.isEnabled()) P.place2(); }
  /** the key (Space) in direction dir at speed v: true = it is a motion over something */
  key(dir, v) {
    const P = this.P; if (this.r) return true; const o = measure(this.g, P.x, P.y, P.z, dir, .95+clamp(v*.16, 0, .95), this.o), n = o && plan(o, ABLE.hero, v); if (!n) return this.low || P.crouch ? this.roll(dir, v) : false;
    if (n === 'crawl') { P.crouch = true; this.low = 2; this.stay = this.g.time+1.6; return true; } if (n === 'hang') { this.reach(o); return true; } return this.go(n, o, v);
  }
  go(n, o, v) {
    const P = this.P, an = P.hero.an, c = an.lib.get(n, 'm'); if (!c) return false; const M = this.m = new Way(n, c, o, P, v); this.h = this.r = null; this.low = 0; this.size(0); P.crouch = false; P.col.setEnabled(false); P.vx = P.vz = P.vy = 0; P.f.end(); an.play(n, { fade:.1+M.b*.05, at:M.t, rate:M.rate, restart:true });
    this.v = v; this.g.sound.play('jump', { vol:.22 }); this.g.emit('climb', o.car || null, n); if (o.car || o.h > 1) this.g.emit('event', { kind:'climb', x:o.x, z:o.z, k:o.car ? .35 : .12, who:'player', to:o.car, what:o.car ? 'car' : o.sheet ? 'fence' : 'wall', tags:'weird' }); return true;
  }
  /** jumps to the edge and hangs from it */
  reach(o) { const P = this.P, an = P.hero.an; this.m = null; P.crouch = false; this.low = 0; this.size(0); P.col.setEnabled(false); P.vx = P.vz = P.vy = 0; P.f.end(); this.h = { F:o.F, fs:o.fs, fc:o.fc, x:o.x-o.fs*.38, z:o.z-o.fc*.38, y:o.y+o.h-2.0, t:0, fx:P.x, fy:P.y, fz:P.z, w0:wrap(P.yaw-o.F), d:clamp(.18+max(0, o.y+o.h-2-P.y)*.32, .16, .5), up:o.room > 1.15 && min(o.depth, o.rise || 9) >= .25, thin:o.depth < .3, o:{ ...o } }; an.play(P.ground ? 'jump_start' : 'hang', { fade:.1 }); this.g.sound.play('jump', { vol:.4 }); }
  // ------------------------------------------------------------------ every frame; true = the body is taken
  step(dt) {
    const P = this.P, M = this.m; if (M) {
      M.t = min(M.end, M.t+dt*M.rate); const q = M.at(M.t, S), v = hypot(q[0]-P.x, q[2]-P.z)/max(dt, 1e-3); P.x = q[0]; P.y = q[1]; P.z = q[2]; P.yaw = M.yaw(M.t); P.vx = P.vz = 0; P.speed = min(v, 2.9); P.air = 0; P.ground = true; P.land = 0; P.place2(); if (M.t >= M.end) this.done(M); return true;
    }
    return this.h ? this.hang(dt) : false;
  }
  done(M) {
    const P = this.P, an = P.hero.an, out = M.over ? min(M.R.out, max(.6, this.v || 0)) : 0; this.m = null; P.col.setEnabled(true); P.place2(); P.vx = M.fs*out; P.vz = M.fc*out; P.vy = M.falls ? -1 : -.6; if (M.falls) { P.ground = false; P.air = .1; an.play('fall_loop', { fade:.22 }); return; } P.ground = true; if (!M.over && M.o.room < 1.8) P.crouch = true; an.loco(.2); this.g.sound.event('body.land', { k:M.over ? .35 : .12 });
  }
  hang(dt) {
    const H = this.h, P = this.P, g = this.g, I = g.input, an = P.hero.an, m = I.move(), l = hypot(m[0], m[1]), rel = wrap(atan2(-m[0], m[1])+g.rig.yaw-H.F), f = l*cos(rel), s = l*sin(rel); H.t += dt; const k = smooth(0, H.d, H.t); P.vx = P.vz = P.speed = 0; P.air = 0; P.ground = true;
    if (H.t < H.d+.12) { P.x = H.fx+(H.x-H.fx)*k; P.z = H.fz+(H.z-H.fz)*k; P.y = H.fy+(H.y-H.fy)*k; P.yaw = H.F+H.w0*(1-k); if (H.t > H.d*.55) an.play('hang', { fade:.14 }); if (I.press('jump') || I.is('jump') && f > .3) H.go = true; P.place2(); return true; }
    if ((I.press('jump') || H.go || f > .75 && H.t > H.d+.5) && f > -.4) { H.go = false; if (H.up || H.thin) { const o = { ...H.o, d:.38, h:2, y:H.y, ground:H.o.ground-(H.y-H.o.y), x:H.x+H.fs*.38, z:H.z+H.fc*.38 }; this.h = null; P.y = H.y; if (H.up) this.go('pull_up', o, 0); else { o.d = .4; this.go('climb_over_2', o, 0); this.m.t = this.m.t0 = .36; an.t = .36; } return true; } }
    if (I.press('crouch') || f < -.75 && H.t > H.d+.35) { this.h = null; P.col.setEnabled(true); P.place2(); P.vy = -.5; P.ground = false; P.air = .3; an.play('fall_loop', { fade:.2 }); this.at = g.time+.7; return true; }
    let v = abs(s) > .5 ? Math.sign(s)*.5 : 0; if (v) { const e = v > 0 ? .34 : -.34, X = H.x+H.fc*e+H.fs*.46, Z = H.z-H.fs*e+H.fc*.46, t = g.phys.cast(X, H.y+2.3, Z, 0, -1, 0, .6, SOLID), y = t < .02 || t === Infinity ? null : H.y+.3-t; if (y === null || abs(y-H.y) > .14 || g.phys.cast(H.x, H.y+1.4, H.z, Math.sign(v)*H.fc, 0, -Math.sign(v)*H.fs, .5, SOLID) < Infinity) v = 0; else H.y = damp(H.y, y, 8, dt); }
    H.x += H.fc*v*dt; H.z -= H.fs*v*dt; an.play(v > 0 ? 'hang_l' : v < 0 ? 'hang_r' : 'hang', { fade:.2 }); an.rate = v ? 1.25 : 1; P.x = H.x; P.y = H.y; P.z = H.z; P.yaw = H.F; P.place2(); return true;
  }
  /** in the air with the key held: takes hold of an edge that comes within reach */
  grab(dir) { const P = this.P, T = this.g.time; if (T < this.at || P.vy > 2.2) return false; this.at = T+.05; const o = measure(this.g, P.x, P.y, P.z, dir, .8, this.o2); if (!o || o.h < 1.45 || o.h > 2.35 || o.d > .75 || o.sheet && o.depth < .1 && !o.pass) return false; this.reach(o); return true; }
  // ------------------------------------------------------------------ low down
  /** crouch: a short press. Held: down on hands and knees, flat where it is lower still. Up again only where there is room */
  posture(dt, l, run) {
    const P = this.P, g = this.g, I = g.input, an = P.hero.an, d = I.is('crouch'), R = this.r; if (R) return;
    if (I.press('crouch')) { this.key_ = true; this.hold = 0; this.fresh = !P.crouch && this.low < 2; if (this.fresh) P.crouch = true; } if (this.key_) { this.hold += dt; if (!d) { this.key_ = false; if (this.hold < .3 && !this.fresh) P.crouch = false; } }
    if (P.crouch && (run && l > .05 && this.low < 2)) P.crouch = false; if (!P.crouch && this.low === 0 && !this.key_) { if (this.rt !== 0) { this.size(0); this.rt = 0; this.room = 9; } return; }
    if ((this.rt -= dt) <= 0) { this.rt = .1; const up = e => .15+P.g.phys.cast(P.x+sin(P.yaw)*e, P.y+.15, P.z+cos(P.yaw)*e, 0, 1, 0, 2.2, SOLID); this.room = up(0); this.front = this.low > 1 && l > .05 ? min(up(.4), up(.75)) : 9; this.free = this.low > 1 ? smooth(.62, .85, P.g.phys.cast(P.x, P.y+.3, P.z, sin(P.yaw), 0, cos(P.yaw), 1.2, SOLID)) : 1; }
    const want = d && this.hold > .3 || g.time < (this.stay || 0) ? 2 : P.crouch ? 1 : 0, need = this.room < .84 ? 3 : this.room < 1.26 ? 2 : this.room < 1.8 ? 1 : 0; let n = max(want, need); if (n === 2 && min(this.front, this.room) < .86) n = 3; if (n < 2 && this.low > 1 && this.front < 1.26) n = 2; if (!P.ground && P.air > .2) n = 0; if (n === 1) P.crouch = true;
    if (n !== this.low) { const was = this.low; this.low = n; this.size(n); if (n < 2 && was > 1) an.loco(.32); } if (n > 1) { const c = n === 2 ? 'crawl_knees' : 'crawl_flat'; P.crouch = true; an.play(c, { fade:.3 }); an.rate = P.speed < .06 ? 0 : clamp(P.speed/(an.clip?.speed || .5), .3, 1.8); }
  }
  /** head over heels: along the ground, or out of a fall (v = how hard he came down) */
  roll(dir, v, name = 'roll') { const P = this.P, an = P.hero.an, c = an.lib.get(name, 'm'); if (!c?.path || v < .5 && name === 'roll') { P.crouch = false; return !(this.room > 1.8) || this.low > 1; } this.r = { c, t:0, k:name === 'roll' ? 1.15 : 1.1 }; P.yaw = dir; this.low = 0; this.size(2); an.play(name, { fade:.07, next:'loco', rate:this.r.k, restart:true }); this.g.sound.event('body.land', { k:.3 }); return true; }
  /** the way of the roll as a speed; true = still rolling */
  rolls(dt) { const R = this.r, P = this.P; if (!R) return false; const p = R.c.path, q = t => { let i = 0; while (i < p.length-2 && p[i+1][0] < t) i++; const a = p[i], b = p[i+1]; return a[2]+(b[2]-a[2])*clamp((t-a[0])/(b[0]-a[0] || 1)); }, a = q(R.t); R.t += dt*R.k; const v = (q(min(R.t, R.c.dur))-a)/max(dt, 1e-3); P.vx = sin(P.yaw)*v; P.vz = cos(P.yaw)*v; P.speed = v; if (R.t >= R.c.dur*.96) { this.r = null; P.crouch = !this.g.input.is('run'); this.low = P.crouch ? 1 : 0; this.size(this.low); } return true; }
  /** comes down with the speed v: true = he rolls */
  landed(v) { const P = this.P; if (v < 6.9 || v > 12.6 || P.speed < 2.2 || this.busy) return false; if (v > 10.4) P.hurt((v-10)*5, { how:'fall' }); this.roll(P.yaw, 3, 'land_roll'); return true; }
  // ------------------------------------------------------------------ narrow tops
  slim(on) { const an = this.P.hero.an; this.narrow = on; if (on) an.setLoco({ ...(an.base || {}), walk:'walk_balance', run:'walk_balance', sprint:'walk_balance' }); else if (!an.legs) an.setLoco(an.base); an.cut(.25); }
  /** a wall not wider than a hand or two: arms out, one foot before the other */
  balance(dt) { const P = this.P; if ((this.bt = (this.bt || 0)-dt) > 0) return; this.bt = .12; let on = false; if (P.ground && !P.crouch && !this.busy) { const c = cos(P.yaw), s = sin(P.yaw), q = e => P.g.phys.cast(P.x+c*e, P.y+.3, P.z-s*e, 0, -1, 0, .85, SOLID) === Infinity; on = q(.3) && q(-.3); } if (on !== this.narrow && !P.f.tense) this.slim(on); }
}
