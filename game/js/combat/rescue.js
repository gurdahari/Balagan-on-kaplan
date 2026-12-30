// After the fight: the ambulance and its crew for people who cannot get up, the hospital and its bill for the player, candles for those who died.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, dist2, lerp, smooth, wrap } from '../core/util.js';
import { Driver, start, seen } from './drive.js';
import { goTo } from './brains.js';
import { tr } from './status.js';
import { WORDS, BILL, BILLS, BROKE, PLACES, CREW } from '../../data/law.js';
const any = L => L[Math.random()*L.length|0], UP = new THREE.Vector3(0,1,0), Q = new THREE.Quaternion(), FLAT = new THREE.Quaternion(Math.SQRT1_2, 0, 0, Math.SQRT1_2), at = {}, CARRY = .76;
export class Rescue {
  constructor(C) { this.C = C; const g = this.g = C.g; this.job = null; this.t = 0; this.graves = []; g.on('wasted', () => this.over('wasted')); }
  // ------------------------------------------------------------------ the player
  /** the end of the road for now: slow picture, black, hospital or station */
  over(why, o = {}) { if (this.end) return; const g = this.g; this.end = { why, t:0, ...o }; if (why === 'wasted') { g.rate = .42; g.hud.title(tr(WORDS.wasted), '', 3400); this.C.play('heart', null, .8, { key:'me', on:true }); } for (const p of [...g.people.list]) if (p.foe === g.player.f) g.people.calm(p); }
  finish(E) {
    const g = this.g, P = g.player, own = g.missions?.onDown?.(E.why); P.revive(100); this.C.play('heart', null, 0, { key:'me', on:false }); g.heat?.clear?.(); this.C.arms?.lose?.(E.why); if (!own && !E.stay) { const S = E.place || PLACES.hospital; P.place(S[0], S[1], S[2]); g.rig.yaw = S[2]; g.rig.pitch = .06; g.rig.cut(); g.phys.focus([P.pos]); if (!g.rally?.on) g.sky.set((g.sky.hours+(E.hours ?? 3))%24, g.sky.weather); if (E.why === 'wasted') { const m = P.money ?? 0, n = Math.round(clamp(m*BILL.share, BILL.min, BILL.max)/10)*10; P.money = Math.max(0, m-n); g.hud.title(tr(WORDS.icu), '', 3000); g.after(1.6, () => g.hud.toast(tr(m >= n ? any(BILLS) : BROKE, { n:n.toLocaleString('en-US') }), 7000)); } } g.emit('respawn', { why:E.why });
  }
  // ------------------------------------------------------------------ victims
  /** somebody who needs help and has not got it yet */
  next(x, z, r) { let b = null, bd = r*r; for (const p of this.g.people.near) { if (!p.frozen || p.aid || p.mission || p.gone || !(p.wound || !p.alive) || p.home) continue; const d = dist2(p.x, p.z, x, z); if (d < bd) { bd = d; b = p; } } return b; }
  medic(at, i) { const g = this.g, P = g.people, av = g.bodies.av.medical_male_02 || P.pick(), p = P.add(av, { state:'duty', keep:true, duty:true }); p.x = at.x; p.z = at.z; p.yaw = at.yaw; p.y = g.phys.floor(at.x, at.z, g.city.T(at.x, at.z)+1.5, 4) ?? g.city.T(at.x, at.z); p.courage = .1; p.s = .955+i*.03; p.brain = () => {}; return p; }
  /** both carriers and the stretcher between them; S = its middle, yaw, height */
  start(v) { v.aid = true; this.job = { v, k:'call', t:0, wait:6+Math.random()*6, m:[], S:null }; }
  drop(J) { for (const p of J.m) if (!p.gone) { p.keep = false; p.brain = null; p.state = 'walk'; p.edge = null; p.hold(null); p.arms = null; p.act(null); } if (J.v && !J.v.gone) J.v.aid = false; if (J.S?.on) { const p = J.S.on; p.y = this.g.city.T(p.x, p.z)+.14; } J.k = 'over'; if (!J.van || J.van.lost) this.job = null; else this.leave(J); }
  leave(J) { const D = J.van, c = D.c, a = Math.random()*6.283; for (const p of J.m) this.g.people.remove(p); J.m = []; J.k = 'leave'; J.t = 0; if (J.crew) { c.drv = J.crew[0]; c.mate = J.crew[1]; } D.go(c.x+Math.cos(a)*420, c.z+Math.sin(a)*420, 12); }
  say(p, L) { if (p && !p.gone) p.speak(tr(any(L))); }
  step(J, dt) {
    const g = this.g, P = g.people, C = this.C, v = J.v, me = g.player.pos; J.t += dt; const D = J.van; if (J.k === 'over') { this.job = null; return; } if (D && J.k !== 'leave' && D.lost || J.m.some(p => p.gone || !p.alive || p.rag || p.foe || p.state !== 'duty')) { this.drop(J); return; }
    if (v && v.gone && J.k !== 'leave' && J.k !== 'load') { if (D) this.leave(J); else this.job = null; return; }
    switch (J.k) {
      case 'call': if ((J.wait -= dt) > 0) return; { const q = g.look.has('ambulance') && start(g, v.x, v.z, 95, 170, true); if (!q) { J.wait = 2; if (J.t > 60) { v.aid = false; this.job = null; } return; } const cr = () => ({ av:g.bodies.av.medical_male_02, t:Math.random()*4, k:{ tone:.9+Math.random()*.2, girth:0, tint:null, seed:Math.random() } }); J.crew = [cr(), cr()]; J.van = new Driver(g, 'ambulance', q, { top:16.5, drv:J.crew[0], mate:J.crew[1] }); J.van.go(v.x, v.z, 8); J.k = 'drive'; J.t = 0; } return;
      case 'drive': { D.step(dt); const d = dist2(D.x, D.z, v.x, v.z); if (D.there && (D.c.v ? D.c.v.speed < .6 : true) || D.stuck && d < 60*60 || d < 11*11 && D.c.v && D.c.v.speed < 1) { if (d > 75*75) { D.plan(); D.there = false; if (J.t > 70) this.drop(J); return; } D.park(); J.k = 'out'; J.t = 0; } else if (J.t > 75) this.drop(J); return; }
      case 'out': D.park(); if (J.t < .7) return; { D.c.drv = D.c.mate = null; const q = D.door(2, at); J.S = { x:q.x, z:q.z, yaw:q.yaw+Math.PI, h:CARRY, on:null }; for (const i of [0, 1]) { const o = i ? -1.0 : 1.0, p = this.medic({ x:q.x+Math.sin(J.S.yaw)*o, z:q.z+Math.cos(J.S.yaw)*o, yaw:J.S.yaw }, i); p.hold('idle_neutral_1', 'arms'); J.m.push(p); } C.play('drop.metal', J.m[0], .5); J.k = 'come'; J.t = 0; this.say(J.m[0], CREW.come); } return;
      case 'come': { const S = J.S, yaw = this.axis(v), side = J.side ??= g.phys.cast(v.x, (v.y0 ?? v.y ?? 0)+.6, v.z, -Math.cos(yaw), 0, Math.sin(yaw), 1.3) < 1.3 ? -1 : 1, X = v.x+Math.cos(yaw)*side*.66, Z = v.z-Math.sin(yaw)*side*.66; if (this.tandem(J, X, Z, 2.6, dt) || J.t > 40) { J.k = 'down'; J.t = 0; J.y0 = S.yaw; J.y1 = yaw+(Math.abs(wrap(yaw-S.yaw)) > 1.57 ? Math.PI : 0); J.x = X; J.z = Z; for (const p of J.m) { p.hold(null); p.arms = null; p.act('pickup', { once:true, fade:.2 }); } } return; }
      case 'down': { const S = J.S, k = smooth(0, .9, J.t); S.h = lerp(CARRY, 0, k); S.yaw = J.y0+wrap(J.y1-J.y0)*k; S.x = damp(S.x, J.x, 5, dt); S.z = damp(S.z, J.z, 5, dt); if (J.t > 1.1) { // one kneels at the chest, the other one at the hip, the head lies to their right
          J.k = 'aid'; J.t = 0; const G = v.G, a = this.axis(v), y = a+Math.PI/2*J.side, fx = Math.sin(y), fz = Math.cos(y); J.m.forEach((p, i) => { const b = (i ? 1 : 4)*7, X = v.x+G[b+4]*v.s-(i ? Math.sin(a)*.18 : 0), Z = v.z+G[b+6]*v.s-(i ? Math.cos(a)*.18 : 0); p.kx = X-fx*.5; p.kz = Z-fz*.5; p.ky = y; p.kn = 0; p.act(null); }); } return; }
      case 'aid': { let n = 0; J.m.forEach((p, i) => { if (!p.kn) { if (goTo(C, p, p.kx, p.kz, 1.6, dt, .16) || J.t > 4) { p.kn = 1; p.v = 0; p.act(i ? 'bandage' : 'check_pulse', { fade:.35 }); } } else { n++; p.v = 0; p.yaw = dampAngle(p.yaw, p.ky, 8, dt); } }); if (n === 2 && !J.told) { J.told = J.t; this.say(J.m[0], CREW.aid); } const w = J.told && J.t-J.told; if (!v.alive && w > 1.8 && !J.cpr) { J.cpr = true; J.m[0].act('cpr', { fade:.25 }); } if (J.told && w > (v.alive ? 5.6 : 8.5)) { J.k = 'over2'; J.t = 0; J.told = 0; J.cpr = false; J.v0 = [v.x, v.z]; for (const p of J.m) p.act(null); this.lay(v, J.S); this.say(J.m[1], v.alive ? CREW.go : CREW.dead); } return; }
      case 'over2': { const k = smooth(0, .9, J.t), S = J.S; this.bed(v, S, k, J.v0); if (J.t > 1) { for (const p of J.m) { p.act(null); } J.k = 'grip'; J.t = 0; } return; }
      case 'grip': { const S = J.S; this.bed(v, S, 1); let n = 0; J.m.forEach((p, i) => { const o = i ? -1.0 : 1.0; if (goTo(C, p, S.x+Math.sin(S.yaw)*o, S.z+Math.cos(S.yaw)*o, 1.5, dt, .12)) { n++; p.yaw = dampAngle(p.yaw, S.yaw, 9, dt); } }); if (n === 2 && J.t > .8 || J.t > 5) { J.k = 'lift'; J.t = 0; for (const p of J.m) p.act('pickup', { once:true, fade:.15, next:'loco' }); } return; }
      case 'lift': { const S = J.S; S.h = lerp(0, CARRY, smooth(.55, 1.4, J.t)); this.bed(v, S, 1); if (J.t > 1.4) { for (const p of J.m) { p.act(null); p.hold('idle_neutral_1', 'arms'); } J.k = 'back'; J.t = 0; } return; }
      case 'back': { const q = D.door(2, at); if (this.tandem(J, q.x, q.z, 1.9, dt) || J.t > 40) { J.k = 'load'; J.t = 0; } this.bed(v, J.S, 1); return; }
      case 'load': { const S = J.S, y = D.door(2, at).yaw; S.yaw = dampAngle(S.yaw, y, 7, dt); if (J.t > .7) { S.x += Math.sin(y)*dt*1.9; S.z += Math.cos(y)*dt*1.9; } if (!v.gone) this.bed(v, S, 1); if (J.t > 1.7) { if (!v.alive) this.grave(J.v0[0], J.v0[1], v); P.remove(v); J.S = null; J.v = null; const m = this.next(D.x, D.z, 32); if (m && !J.more) { J.more = true; m.aid = true; J.v = m; J.k = 'out'; J.t = 0; for (const p of J.m) P.remove(p); J.m = []; J.side = undefined; return; } J.m.forEach((p, i) => { const e = D.door(i, {}); p.hold(null); p.arms = null; p.kx = e.x; p.kz = e.z; }); J.k = 'in'; J.t = 0; } return; }
      case 'in': { let n = 0; J.m.forEach((p, i) => { if (goTo(C, p, p.kx, p.kz, 2.2, dt, .5)) { n++; D.c.doorT[i] = 1; } }); if (n === 2 && J.t > 1 || J.t > 9) { const c = D.c; g.after(.5, () => { c.doorT[0] = c.doorT[1] = 0; }); C.play('door', J.m[0], .5); this.leave(J); } return; }
      case 'leave': D.step(dt); if (D.lost) { this.job = null; D.c.duty = null; return; } if (J.t > 6 && (dist2(D.x, D.z, me.x, me.z) > 130*130 || J.t > 45 && !seen(g, D.x, D.z))) { D.remove(); this.job = null; } return;
    }
  }
  /** direction in which somebody lies: from the hips to the head */
  axis(p) { const G = p.G; return Math.atan2(G[6*7+4]-G[7+4], G[6*7+6]-G[7+6]); }
  /** two people with a stretcher walk as one; true = arrived */
  tandem(J, x, z, v, dt) { const S = J.S, p = J.lead ||= { x:S.x, z:S.z, yaw:S.yaw, y:0, P:this.g.people, v:0 }; p.x = S.x; p.z = S.z; p.y = J.m[0].y; const there = goTo(this.C, p, x, z, v, dt, .35); S.x = p.x; S.z = p.z; if (!there) S.yaw = dampAngle(S.yaw, p.yaw, 3.4, dt); J.m.forEach((m, i) => { const o = i ? -1.0 : 1.0, X = S.x+Math.sin(S.yaw)*o, Z = S.z+Math.cos(S.yaw)*o; m.v = damp(m.v, there ? 0 : Math.hypot(X-m.x, Z-m.z)/Math.max(dt, .004), 8, dt); m.x = X; m.z = Z; m.yaw = dampAngle(m.yaw, S.yaw, 10, dt); }); if (there) J.lead = null; return there; }
  /** from the ground on to the stretcher */
  lay(v, S) { this.g.people.rise(v, 'lie_back'); v.by = v.yaw; v.state = 'carried'; v.pose = 'lie_back'; v.keep = true; v.busy = 0; S.on = v; v.bx = v.bz = undefined; v.brain = () => { v.v = 0; }; }
  bed(v, S, k, from) { const o = .5*v.s, X = S.x+Math.sin(S.yaw)*o, Z = S.z+Math.cos(S.yaw)*o; v.yaw = v.by === undefined || k >= 1 ? S.yaw : v.by+wrap(S.yaw-v.by)*k; const y = this.floor(S)+S.h+.08; if (k < 1 && from) { v.x = lerp(v.bx ??= v.x, X, k); v.z = lerp(v.bz ??= v.z, Z, k); v.y = lerp(v.y, y, k); } else { v.x = X; v.z = Z; v.y = y; } }
  floor(S) { if (S.fx === undefined || dist2(S.fx, S.fz, S.x, S.z) > .04) { S.fx = S.x; S.fz = S.z; S.y = this.g.phys.floor(S.x, S.z, (S.y ?? this.g.city.T(S.x, S.z)+.3)+1, 3) ?? this.g.city.T(S.x, S.z); } S.ys = S.ys === undefined ? S.y : damp(S.ys, S.y, 12, .016); return S.ys; }
  /** candles and flowers where somebody died */
  grave(x, z, p) { this.graves.push({ x, z, t:this.g.time, p:p.name }); this.g.emit('grave', { x, z, name:p.name }); }
  update(dt) {
    const g = this.g, E = this.end; if (E) { E.t += dt/(g.rate || 1); if (E.t > 1.9 && g.rate) g.rate = 0; if (!E.black && E.t > (E.why === 'wasted' ? 3 : .1)) { E.black = true; g.inside.fade(() => { this.end = null; this.finish(E); }); } }
    if (dt > 0) { if ((this.t -= dt) <= 0) { this.t = .6; if (!this.job && g.people.ok) { const P = g.player.pos, v = this.next(P.x, P.z, 58); if (v) this.start(v); } } if (this.job) this.step(this.job, dt); }
    const S = this.job?.S; if (S && g.things?.has('stretcher')) { Q.setFromAxisAngle(UP, S.yaw).multiply(FLAT); const c = Math.cos(S.yaw), s = Math.sin(S.yaw), X = -.265, Z = -.985; g.things.put('stretcher', S.x+X*c+Z*s, this.floor(S)+S.h+.1, S.z-X*s+Z*c, Q); }
  }
}
