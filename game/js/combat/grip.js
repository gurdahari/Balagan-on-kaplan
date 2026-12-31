// Two who have hold of each other: grabbing the collar, dragging, knees, throwing over the hip or over the own leg, a wall in the back, an arm on the back, breaking loose, and the
// tackle from a run. Nothing here is a fixed duet except the hip throw and the arm lock: hands pull with a force, the other one's feet have to follow (balance.js), and what a
// wall, a car or a kerb does to somebody who is dragged against it follows from there.
import { B } from '../actors/anim.js';
import { clamp, damp, dampAngle, smooth, wrap } from '../core/util.js';
import { reach } from './body.js';
const ARM = [[B.armL, B.foreL, B.handL], [B.armR, B.foreR, B.handR]], COLLAR = 7*1+3, D0 = .60, Q3 = [0,0,0], NEAR = ['knee_r','elbow_r','knee_r'];
export class Grips {
  constructor(C) { this.C = C; this.g = C.g; this.L = []; }
  /** how strong somebody is right now */
  power(f) { const o = f.o, A = o.ail, arm = A ? Math.max(A.armL || 0, A.armR || 0) : 0; return this.C.mass(f)*(.45+.55*f.stam)*(f.me ? 1.15*this.C.lv.grip : .75+.4*(o.courage ?? .5))*(1-.5*arm)*(1-.18*(o.old || 0))*(f.me ? 1 : .55+.45*clamp(o.hp/100)); }
  /** A gets hold of V. Somebody quick may slip away */
  take(A, V) {
    const C = this.C; if (!A.up || !V.up || A.grip || V.grip || V.inv > 0) return null; if (!V.me && V.o.foe === A && V.stun <= 0 && C.rand() < .10*C.lv.skill && V.free(true)) { const y = Math.atan2(V.at.x-A.at.x, V.at.z-A.at.z); V.dodge(Math.sin(y), Math.cos(y)); A.act('swing_miss', { rate:1.4 }); return null; }
    A.mv = A.rush = null; V.mv = V.rush = null; V.wish = A.wish = null; const G = { A, V, t:0, k:'hold', esc:0, n:0, w:0, wx:0, wz:0, seen:0, d:D0*(A.s+V.s)/2, next:C.g.time+.7+C.rand()*.5, plan:null }; A.grip = V.grip = G; this.L.push(G); A.foe = V; if (V.me) V.foe = A; for (const f of [A, V]) { f.guard = false; f.tense = 4; f.an.arms(false, false); f.legs(0, 0, true); if (f.an.mode !== 'loco') f.an.loco(.15); }
    if (!V.me) V.o.busy = V.o.P.time+.5; V.bal.push((A.at.x-V.at.x)*.5, (A.at.z-V.at.z)*.5, { wait:.1 }); C.play('grab', V, .9); C.g.people.stim('fight', V.at.x, V.at.z, 14, V.me ? A.o : V.o); if (!V.me) C.held(V.o, A); if (V.me) C.g.rig.hit(V.at.x-A.at.x, V.at.z-A.at.z, .3); return G;
  }
  /** lets go; push = metres per second the other one gets on his way */
  off(G, push = 0, by = G.A) { const { A, V } = G, o = by === A ? V : A; G.over = true; if (G.gave && !V.me) V.o.P.flee(V.o, { x:A.at.x, z:A.at.z }, 8); A.grip = V.grip = null; A.an.grab = V.an.grab = null; const i = this.L.indexOf(G); if (i >= 0) this.L.splice(i, 1); if (push && o.up) { const dx = o.at.x-by.at.x, dz = o.at.z-by.at.z, l = Math.hypot(dx, dz) || 1; if (o.an.mode === 'clip' && /arm_locked/.test(o.an.clip.name)) o.an.loco(.2); o.bal.push(dx/l*push, dz/l*push, { wait:.05 }); o.stun = Math.max(o.stun, .3); } for (const f of [A, V]) { if (f.an.mode === 'clip' && /arm_lock/.test(f.an.clip.name)) f.an.loco(.25); f.rest = 9; if (!f.me && f.o.fi) { f.o.fi.L = null; f.o.fi.next = Math.max(f.o.fi.next, this.g.time+.8); } } }
  /** every pair, once a frame before the bodies move */
  step(dt) {
    for (let i = this.L.length-1; i >= 0; i--) {
      const G = this.L[i], { A, V } = G, a = A.at, v = V.at, C = this.C; if (!A.up || !V.up || !A.alive || !V.alive) { this.off(G); continue; } const dx = v.x-a.x, dz = v.z-a.z, d = Math.hypot(dx, dz) || .01, ux = dx/d, uz = dz/d; if (d > 1.45 || Math.abs((v.y ?? 0)-(a.y ?? 0)) > .7) { this.off(G); continue; } G.t += dt; G.w = Math.min(1, G.w+dt*7); G.slow = Math.max(0, (G.slow || 0)-dt); A.tense = V.tense = 3.5; if (!V.me) V.o.busy = V.o.P.time+.3; if (!A.me) A.o.busy = A.o.P.time+.3;
      A.caps(); V.caps(); if (G.k === 'throw') { this.thrown(G, dt); continue; } const q = clamp(this.power(A)/this.power(V), .5, 2); if (V.stun <= 0) G.esc += dt*(G.k === 'lock' ? .09 : .20)/q*(V.me ? 1.5*C.lv.grip : 1); else G.esc = Math.max(0, G.esc-dt*.3); if (G.esc >= 1) { C.voice('effort', V, .8); this.off(G, 1.5, V); if (!V.me && V.o.foe) V.o.fi.next = this.g.time+.4; continue; }
      if (G.k === 'lock') { const y = A.o.yaw, s = .34*(A.s+V.s)/2, tx = a.x+Math.sin(y)*s, tz = a.z+Math.cos(y)*s, k = 1-Math.exp(-12*dt); if (V.bal.on) V.bal.stop(); G.lx = (tx-v.x)*k/dt; G.lz = (tz-v.z)*k/dt; V.o.yaw = dampAngle(V.o.yaw, y, 14, dt); if (!V.me) { if (G.t > 1.2 && !G.said) { G.said = true; V.o.bark?.('beg', 1); } if (G.t > 2.6 && V.o.foe) { V.o.P.calm(V.o); V.o.mood = 1; G.gave = true; } } continue; }
      // the collar is held at arm's length: a strong spring between the two, the feet of the other one have to follow
      const tx = a.x+Math.sin(A.o.yaw)*G.d, tz = a.z+Math.cos(A.o.yaw)*G.d, ex = tx-v.x, ez = tz-v.z, Q = V.bal; if (!Q.on) Q.push(0, 0, {}); Q.easy = Q.easy && Math.hypot(ex, ez) < .12; const f = clamp(.6+.5*q, .8, 1.5), kx = clamp(ex*46, -15*f, 15*f)+(G.wx-Q.vx)*5.5, kz = clamp(ez*46, -15*f, 15*f)+(G.wz-Q.vz)*5.5; Q.pull(kx, kz); if (!A.mv) A.o.yaw = dampAngle(A.o.yaw, G.face ?? Math.atan2(dx, dz), G.face === undefined ? 10 : 7, dt); if (V.stun <= 0 && !V.mv) V.o.yaw = dampAngle(V.o.yaw, Math.atan2(-dx, -dz), 9, dt); A.an.grab ||= M => this.arms(G, A, M); V.an.grab ||= M => this.arms(G, V, M);
      if (!A.me) this.mind(G, dt, ux, uz);
    }
  }
  /** the hands: A at the collar of V, V at the forearms of A */
  arms(G, f, M) {
    if (G.over || G.k !== 'hold') return; const o = f === G.A ? G.V : G.A, a = f.at, s = f.s, c = Math.cos(a.yaw), n = Math.sin(a.yaw), C = o.C7, busy = f.mv?.c?.part; for (let i = 0; i < 2; i++) {
      const m = i ? -1 : 1; if (busy && (/R$|both|head/.test(busy) && i && busy !== 'kneeR' && busy !== 'footR')) continue; if (f === G.V && f.stun > 0 && i) continue; let x, y, z; if (f === G.A) { x = C[COLLAR]; y = C[COLLAR+1]-.10*o.s; z = C[COLLAR+2]; } else { const k = (i ? 4 : 6)*7; x = (C[k]+C[k+3])/2; y = (C[k+1]+C[k+4])/2; z = (C[k+2]+C[k+5])/2; if (f.stun > 0) { x = (x+a.x)/2; z = (z+a.z)/2; y -= .2; } } const X = x-a.x, Z = z-a.z, gx = (X*c-Z*n)/s+(f === G.A ? m*.085 : 0), gz = (X*n+Z*c)/s-(f === G.A ? .13 : .02), gy = (y-(a.y ?? 0))/s; reach(M, ...ARM[i], gx, gy, gz, m*.75, -.75, -.1, G.w*(f === G.A ? 1 : .85));
    }
  }
  // ------------------------------------------------------------------ what one can do with it
  /** knee, elbow, or the forehead (heavy); the grip stays */
  strike(G, heavy) { const A = G.A; if (G.k !== 'hold' || !A.free()) return false; const n = heavy ? 'headbutt' : NEAR[G.n++%NEAR.length]; if (!A.go(n, G.V, { rate:1.1 })) return false; G.slow = .5; return true; }
  /** something hard behind the other one within r metres? */
  back(G, r) { const v = G.V.at, a = G.A.at, dx = v.x-a.x, dz = v.z-a.z, d = Math.hypot(dx, dz) || 1, h = this.g.phys.cast(v.x, (v.y ?? 0)+1, v.z, dx/d, 0, dz/d, r, undefined, G.V.me ? G.V.o.body : undefined); return h < r ? h : 0; }
  /** to the ground: against a wall if there is one, over the hip if the other one is tired or one is much stronger, else over the own leg. dir = where to */
  fling(G, dir) {
    const C = this.C, { A, V } = G; if (G.k === 'throw' || !A.free()) return false; const a = A.at, v = V.at, y = dir ?? Math.atan2(v.x-a.x, v.z-a.z), ahead = Math.abs(wrap(y-Math.atan2(v.x-a.x, v.z-a.z))) < .9; if (G.k === 'lock') { const q = Math.atan2(v.x-a.x, v.z-a.z); this.off(G); A.go('shove', V, { rate:1.2 }); V.bal.push(Math.sin(q)*2.4, Math.cos(q)*2.4, { tone:.5 }); return true; }
    if (ahead && this.back(G, 1.7)) { const q = Math.atan2(v.x-a.x, v.z-a.z); G.w = .3; V.by = A.o; A.go('shove', V, { rate:1.15 }); this.g.after(.17, () => { if (!V.up || G.over) return; V.bal.push(Math.sin(q)*2.9, Math.cos(q)*2.9, { tone:.8, wait:.12 }); C.voice('effort', A, .6); }); G.slow = .7; return true; }
    const q = this.power(A)/this.power(V), hip = !ahead && (V.stam < .55 || q > 1.1 || V.o.hp < 75) && A.an.lib.has('hip_throw') && V.an.lib.has('hip_thrown') && C.g.phys.cast(a.x, (a.y ?? 0)+.8, a.z, Math.sin(y), 0, Math.cos(y), 1.9, undefined, A.me ? A.o.body : undefined) > 1.8; G.k = 'throw'; G.dir = y; G.hip = hip; G.p = 0; G.t0 = 0; A.mv = null; V.mv = null; return true;
  }
  thrown(G, dt) {
    const C = this.C, { A, V } = G, a = A.at, v = V.at, y = G.dir; G.t0 += dt; if (!G.hip) { // the own leg behind his, and the collar goes over it
      if (!G.p) { G.p = 1; A.go('trip', V, { rate:1.1 }) || A.act('trip_kick', { rate:1.15 }); C.play('swing.heavy', A, .5); } const Q = V.bal; if (!Q.on) Q.push(0, 0, {}); if (G.t0 > .20 && G.p === 1) { G.p = 2; V.by = A.o; Q.stuck = .6; Q.trip = true; Q.push(Math.sin(y)*2.5, Math.cos(y)*2.5, { tone:.55, wait:.5, twist:C.rand()-.5 }); C.voice('effort', A, .6); this.credit(G, 9); } if (G.p === 2 && (G.t0 > .62 || !V.up)) this.off(G); return;
    }
    if (G.p === 0) { G.p = 1; G.face = wrap(y+Math.PI); } if (G.p === 1) { // first round him, so that the throw goes where it is meant to
      A.o.yaw = dampAngle(A.o.yaw, G.face, 16, dt); const s = .62*(A.s+V.s)/2, tx = a.x+Math.sin(A.o.yaw)*s, tz = a.z+Math.cos(A.o.yaw)*s, Q = V.bal; if (!Q.on) Q.push(0, 0, {}); Q.pull(clamp((tx-v.x)*60, -22, 22)-Q.vx*7, clamp((tz-v.z)*60, -22, 22)-Q.vz*7); V.o.yaw = dampAngle(V.o.yaw, A.o.yaw+Math.PI, 16, dt); if (G.t0 < .30 && Math.abs(wrap(A.o.yaw-G.face)) > .12) return; G.p = 2; G.t0 = 0; A.o.yaw = G.face; V.o.yaw = wrap(G.face+Math.PI); Q.stop(); Q.w = 0; A.an.grab = V.an.grab = null; A.act('hip_throw', { rate:1.12, cancel:1.2, end:1.5 }); V.act('hip_thrown', { rate:1.12, end:9, cancel:9 }); V.inv = 1; V.by = A.o; C.voice('effort', A, .8); return; }
    if (G.t0*1.12 > .92) { V.inv = 0; const d = y; this.off(G); C.tumble(V, Math.sin(d)*1.7, Math.cos(d)*1.7, { tone:.55, flat:true }); this.credit(G, 15); C.play('hit.slam', V, 1); if (A.me || V.me) this.g.rig.hit(Math.sin(d), Math.cos(d), .6); }
  }
  /** a throw hurts, and counts as the deed of the one who threw */
  credit(G, d) { const { A, V } = G; this.C.hurt(V, d*(A.me ? this.C.lv.power : 1), A, 'back', 'fist'); if (!V.me) this.C.provoked(V.o, A); }
  /** round behind him, the arm on the back */
  lock(G) { const { A, V } = G; if (G.k !== 'hold' || !A.free() || !A.an.lib.has('arm_lock')) return false; if (V.me || this.power(A)/this.power(V) < .85 && V.stun <= 0) { V.bal.push(0, 0, {}); G.esc += .3; return false; } G.k = 'lock'; G.t = 0; G.esc *= .4; V.bal.stop(); V.bal.w = 0; A.an.grab = V.an.grab = null; A.an.play('arm_lock', { fade:.22 }); V.an.play('arm_locked', { fade:.22 }); V.stun = 0; V.mv = null; this.C.play('grab', V, 1); this.C.injury.hit(V.o, 'shoulder', 'r', 'twist', 6, { by:A.o }); return true; }
  /** out of a run at the hips of somebody: both go down */
  tackle(A, V) {
    const C = this.C, a = A.at, v = V?.at, y = v ? Math.atan2(v.x-a.x, v.z-a.z) : A.o.yaw, sp = Math.max(3, A.me ? A.o.speed : A.o.v || 3); A.o.yaw = y; A.bal.stop(); if (!A.act('tackle', { rate:1.25, cancel:1.9, end:A.me ? 1.9 : 2.4 })) return false; C.play('swing.heavy', A, .7); C.voice('effort', A, .8); if (!V) return true;
    this.g.after(.20, () => { if (!V.up || !A.alive || V.inv > 0 || Math.hypot(V.at.x-A.at.x, V.at.z-A.at.z) > 1.35) return; const k = clamp(C.mass(A)/C.mass(V), .6, 1.6), s = clamp(sp*.62*k, 1.8, 4.2); V.by = A.o; V.sore = 'belly'; C.play('hit.kick.body', V, 1); C.tumble(V, Math.sin(y)*s, Math.cos(y)*s, { tone:.7, trip:true }); const r = V.me ? V.o.hero.rag : V.o.rag; r?.push(Math.sin(y)*60, 20, Math.cos(y)*60, 'pelvis'); C.hurt(V, 11*(A.me ? C.lv.power : 1), A, 'belly', 'fist'); if (!V.me) C.provoked(V.o, A); if (A.me || V.me) C.g.rig.hit(Math.sin(y), Math.cos(y), .7); }); return true;
  }
  // ------------------------------------------------------------------ somebody of the street who holds
  mind(G, dt, ux, uz) {
    const { A, V } = G, C = this.C, T = C.g.time, o = A.o; if (G.t > 5 || !o.foe || o.hp < 25) { this.off(G, .8); return; } G.wx = damp(G.wx, ux*.55, 3, dt); G.wz = damp(G.wz, uz*.55, 3, dt); if (T < G.next || A.stun > 0 || A.mv) return; const n = G.plan = (G.plan || 0)+1, r = C.rand(); if (n > 1+(o.temper || .5)*2 || r < .22) { if (r < .5 && this.power(A) > this.power(V)*.8) this.fling(G); else this.off(G, 1.7); } else this.strike(G, r > .86); G.next = T+(.9+C.rand()*.8)*(V.me ? C.lv.pause*.7 : 1);
  }
  // ------------------------------------------------------------------ the player
  /** one frame of the player in a grip, as the one who holds or the one who is held */
  control(dt, l, dir) {
    const C = this.C, I = this.g.input, f = C.me, P = f.o, G = f.grip, hit = I.press('hit'), kick = I.press('kick'), use = I.press('use') || I.press('grab'), away = I.press('dodge') || I.press('jump'), guard = I.press('guard'); if (use && this.g.life?.reach_) this.g.life.reach_.k = null;
    if (G.V === f) { if (l > .3) G.esc += dt*.8*C.lv.grip; /* whoever simply walks on tears himself away too */ if (hit || kick || use || away || guard) { G.esc += .17*C.lv.grip*(1+.3*(1-G.A.stam)); G.A.stam = Math.max(0, G.A.stam-.06); f.an.jolt('chest', C.rand()-.5, .4, 2.4); C.play('grab', f, .35); } return; }
    if (G.k === 'throw') return; if (hit) { this.hold = 1e-4; if (G.k === 'lock') this.fling(G); else if (!this.strike(G)) this.again = .3; } else if (this.hold && I.is('hit')) { if ((this.hold += dt) > .3 && G.A.free()) { this.hold = 0; this.strike(G, true); } } else this.hold = 0; if (this.again > 0 && !G.over && G.k === 'hold') { this.again -= dt; if (this.strike(G)) this.again = 0; }
    if (kick) this.fling(G, l > .05 ? dir : undefined); else if (guard && G.k === 'hold') this.lock(G); else if (use || away) this.off(G, away ? 1.6 : .5); if (G.over || G.k === 'throw') return; const v = (G.k === 'lock' ? 1.0 : 1.35)*(l > .05 ? Math.min(1, l) : 0)*(G.slow > 0 ? .3 : 1); G.wx = damp(G.wx, l > .05 ? Math.sin(dir)*v : 0, 7, dt); G.wz = damp(G.wz, l > .05 ? Math.cos(dir)*v : 0, 7, dt); if (G.k === 'lock' && l > .05) P.yaw = dampAngle(P.yaw, dir, 4, dt);
  }
}
export { Q3, smooth };
