// Third-person camera on foot and behind vehicles: spring arm, wall avoidance, speed effects, bumper and hood views.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, lerp, wrap, smooth } from '../core/util.js';
import { GR } from '../phys/world.js';
/** how large things are on the screen: the same angle shows everything smaller in a small window, so the angle follows the height of the window.
 *  zoom comes from the settings (1 = normal, more = closer). Numbers and reasons: docs/VIEW.md */
const TAN = d => Math.tan(d*Math.PI/360), angle = (h, z) => 2*Math.atan(TAN(clamp(37+(h-400)*.015, 37, 48))/z)*180/Math.PI;
/** part of the screen height that the walking hero fills */
const SIZE = .57;
/** how far the view looks down while walking: nearly level, so that streets and faces fill the picture and not the paving stones */
const LEVEL = .07;
export class CameraRig {
  constructor(R, phys) { this.zoom = 1; this.follow = true; this.near = 0; this.R = R; this.cam = R.cam; this.phys = phys; this.yaw = 0; this.pitch = LEVEL; this.dist = 4; this.pos = new THREE.Vector3(); this.look = new THREE.Vector3(); this.tgt = new THREE.Vector3(); this.shake = 0; this.fov = 60; this.mode = 0; this.free = 0; this.t = 0; this.arm = 4; this.side = .42; this.roll = 0; this.vy = 0; this.baseFov = 50; this.fit(); }
  /** once a frame: the window may have changed, and the setting */
  fit() { this.baseFov = angle(globalThis.innerHeight || 800, this.zoom); }
  kick(k) { this.shake = Math.min(1.2, this.shake + k); }
  /** a blow: the view gives way in its direction and swings back */
  hit(x, z, k) { const h = this.jolt ||= [0,0,0,0]; h[2] += x*k*1.5; h[3] += z*k*1.5; this.shake = Math.min(1.2, this.shake+k*.16); }
  // behind a vehicle
  vehicle(v, dt, input) {
    // the camera hangs on the direction of the car; the mouse adds an angle that fades away again, so a bend never leaves the view behind
    const [lx, ly] = input.look(dt), s = v.speed; this.t += dt; const vel = Math.atan2(v.vx, v.vz), head = Math.atan2(v.fx, v.fz), look = input.is('lookBack'); if (Math.abs(lx)+Math.abs(ly) > .0015) this.quiet = 0; else this.quiet = (this.quiet ?? 9)+dt; const idle = this.quiet > .9;
    if (this.base === undefined || this.cutNow) { this.base = this.cutNow ? head : this.yaw; this.off = wrap(this.yaw-this.base); this.cy = undefined; this.cutNow = false; } this.off = wrap(this.off-lx); this.pitch = clamp(this.pitch+ly, -.25, 1.15);
    const want = s > 3 && v.vlong > 0 ? head+clamp(wrap(vel-head), -.8, .8)*.5 : head; this.base = dampAngle(this.base, want, 3.4+Math.min(5.2, s*.36), dt); if (idle && (s > 1.5 || this.quiet > 4)) { this.off = damp(this.off, 0, 2.6, dt); this.pitch = damp(this.pitch, v.bike ? .125 : .175-v.fy*.35, 2.2, dt); } this.back = damp(this.back || 0, look ? 1 : 0, 16, dt); this.yaw = this.base+this.off+(this.back > .5 ? Math.PI : 0);
    const L = v.model.len, Hh = v.model.hei, c = this.cam; const ix = v.ix ?? v.x, iy = v.iy ?? v.y, iz = v.iz ?? v.z;
    this.fit(); const f0 = this.baseFov+4; this.fov = damp(this.fov, f0 + smooth(12, 58, s)*16 + (v.boost||0)*6, 3.5, dt); const rough = this.shake*.06 + smooth(25, 75, s)*.006;
    if (this.mode === 1 || this.mode === 2) { // hood / inside
      const m = v.obj ? v.obj.matrixWorld : null, p = this.mode === 1 ? [0, Hh*.73, L*.12] : [.36, Hh*.80, -L*.02]; if (v.bike) { p[0] = 0; p[1] = Hh+.55; p[2] = 0; } const P = new THREE.Vector3(...p); if (m) P.applyMatrix4(m); else P.set(ix, iy+p[1], iz); this.pos.copy(P); const f = new THREE.Vector3(v.fx, v.fy, v.fz), a = this.off; f.applyAxisAngle(new THREE.Vector3(0,1,0), a); if (look) f.negate(); this.look.copy(P).addScaledVector(f, 10); c.up.set(v.ux*.55, .45+v.uy*.55, v.uz*.55).normalize(); this.arm = 3;
    } else {
      const base = v.bike ? L*.5 + 2.05 + Hh*.3 : L*.62 + 2.3 + Hh*.35, D = (this.mode === 3 ? 1.7 : 1) * base * (.55+.45*TAN(60)/TAN(f0)) + smooth(8, 55, s)*1.15, H = v.bike ? 1.14 : Hh*.78 + .28; this.cy = this.cy === undefined || Math.abs(this.cy-iy) > 1.6 ? iy : damp(this.cy, iy, 13, dt); this.tgt.set(ix, this.cy + H, iz); const cp = Math.cos(this.pitch), d = new THREE.Vector3(-Math.sin(this.yaw)*cp, Math.sin(this.pitch), -Math.cos(this.yaw)*cp);
      const hit = this.clear(this.tgt, d, D, v.body); this.arm = hit < this.arm ? hit : damp(this.arm, hit, 3, dt); this.pos.copy(this.tgt).addScaledVector(d, this.arm); this.look.copy(this.tgt).add(new THREE.Vector3(v.fx, 0, v.fz).multiplyScalar(1.2)); this.roll = damp(this.roll, v.bike ? clamp(v.lean*.13, -.11, .11) : clamp(-v.gy*.018, -.03, .03), v.bike ? 6 : 4, dt); c.up.set(Math.sin(this.roll)*Math.cos(this.yaw), 1, -Math.sin(this.roll)*Math.sin(this.yaw));
    }
    this.apply(dt, rough);
  }
  clear(o, d, D, body) { let m = D; const r = this.phys.cast(o.x, o.y, o.z, d.x, d.y, d.z, D+.35, GR.cam, body); if (r < m+.35) m = Math.max(.6, r-.35); return m; }
  /** in a fight the view goes over the right shoulder, turned a little so that both can be seen; the mouse always comes first */
  duel(p, dt, f, moved) {
    const F = f?.foe, on = !!F && F.alive && (f.guard || f.tense > 0), k = this.fk = damp(this.fk || 0, on ? 1 : 0, on ? 5 : 3, dt); this.still = moved ? 0 : (this.still ?? 9)+dt; if (!on) return k; const dx = F.at.x-p.x, dz = F.at.z-p.z, d = Math.hypot(dx, dz) || 1; this.fd = damp(this.fd || d, d, 4, dt); this.fx = dx/d; this.fz = dz/d;
    if (this.still > .45) { const to = Math.atan2(dx, dz)+clamp(.98-d*.17, .34, .80); this.yaw = dampAngle(this.yaw, to, (f.guard ? 4.2 : 2.6)*Math.min(1, (this.still-.45)*3), dt); this.pitch = damp(this.pitch, .15, 1.6, dt); } return k;
  }
  /** bound to somebody in a conversation (g.focus): the view comes nearer over the shoulder until both are in the picture, he on the left, the other one right of the middle. Mouse and legs come first */
  chat(p, dt, q, moved, go = 0) {
    const d = q ? Math.hypot(q.x-p.x, q.z-p.z) : 9, on = d > .4 && d < 4.5 && go < 1 && (this.calm ?? 9) > .5, k = this.ck = damp(this.ck || 0, on ? 1 : 0, on ? 2.2 : 3.5, dt); if (!on) return k;
    this.yaw = dampAngle(this.yaw, Math.atan2(q.x-p.x, q.z-p.z)+clamp(.74-d*.12, .3, .6), 2.2*Math.min(1, (this.calm-.5)*1.5), dt); this.pitch = damp(this.pitch, LEVEL, 1.5, dt); return k;
  }
  /** how far the view looks down by itself: a little more in a crowd, down with stairs and moving stairs that go down, up with those that go up */
  level() { const s = this.sl || 0; return LEVEL+(this.crowd || 0)*.09-s*(s < 0 ? .75 : .3); }
  slope(p, dt) { const q = this.sp ||= { x:p.x, y:p.y, z:p.z, h:0, v:0 }, h = Math.hypot(p.x-q.x, p.z-q.z), v = p.y-q.y, k = Math.exp(-2*dt); q.x = p.x; q.y = p.y; q.z = p.z; if (h > 1 || Math.abs(v) > 6*dt+.02) { q.h = q.v = 0; return; } q.h = q.h*k+h; q.v = q.v*k+v; this.sl = damp(this.sl || 0, q.h > .2 ? clamp(q.v/q.h, -.62, .62) : 0, 4, dt); }
  /** walking without touching the mouse: the view swings behind the walker by itself, slowly, and never when he comes towards it */
  trail(dt, o, moved, fk) {
    this.calm = moved ? 0 : (this.calm ?? 9)+dt; if (moved) this.back2 = false; const go = o.go ?? 0; if (o.yaw === undefined) return; const d = wrap(o.yaw-this.yaw), a = Math.abs(d);
    if (this.back2) { this.yaw = dampAngle(this.yaw, o.yaw, 8, dt); this.pitch = damp(this.pitch, this.level(), 5, dt); if (a < .03) this.back2 = false; return; }
    const on = this.follow && go > .5 && this.calm > .9 && fk < .05; this.tk = damp(this.tk || 0, on ? 1 : 0, on ? 2.4 : 10, dt); if (this.tk < .01) return;
    this.yaw += Math.sign(d)*Math.min(a, Math.sin(a)*(.55+go*.13)*this.tk*dt); if (this.calm > 1.6) this.pitch = damp(this.pitch, this.level(), (.9+Math.abs(this.sl || 0)*2.4)*this.tk, dt);
  }
  /** the view goes behind the hero now */
  behind() { this.back2 = true; this.calm = 9; }
  /** aim = 0..1: how close the view is over the shoulder (1 = the gun is aimed, .5 = shots from the hip). o.cov = behind a cover (combat/cover.js): which shoulder, how high */
  foot(p, dt, input, aim, o = {}) {
    const near = this.nk = damp(this.nk || 0, +aim || 0, aim ? 13 : 9, dt), V = o.cov; if (o.turn !== undefined) this.yaw = dampAngle(this.yaw, o.turn, 8, dt);
    const [lx, ly] = input.look(dt), moved = Math.abs(lx)+Math.abs(ly) > .0015; this.t += dt; this.fit(); const fk = aim ? 0 : this.duel(p, dt, o.f, moved); this.base = undefined; const slow = aim ? .6*(this.grip || 1) : 1; this.yaw -= lx*slow; this.pitch = clamp(this.pitch + ly*slow, -1.0, 1.25); this.slope(p, dt); if (!aim) this.trail(dt, o, moved, fk); const ck = aim ? 0 : this.chat(p, dt, fk > .1 ? null : o.talk, moved, o.go), c = this.cam; c.up.set(0,1,0); const f0 = o.fov || this.baseFov+(o.dist ? 6 : 0); this.fov = damp(this.fov, lerp(f0 + (o.run ? 4 : 0) - fk*3 - ck*4, Math.min(40, f0*.8), near), near > .02 ? 14 : 8, dt) - (this.punch || 0); this.punch = 0;
    const cr = this.crowd || 0, h = this.hh = damp(this.hh ?? 1.5, V ? V.h : (o.h ?? 1.62)-.18*(1-near)+cr*.42, V ? 11 : 30, dt), full = clamp(1.8/(2*TAN(f0)*SIZE), 2.9, 4.1)*[1, .7, 1.5][this.near]; const hand = V?.side || this.hand || 1, want = lerp(Math.min(o.dist ?? 9, full)*(1-ck*.2)-cr*.35-fk*(.25-Math.min(.6, (this.fd || 0)*.12))-(V ? .5 : 0), V?.arm || 1.75, near); this.side = damp(this.side, V ? hand*(V.out ? .56 : .46+.55*V.k) : near > .3 ? .52*hand : .36+fk*.26+ck*.12+clamp(2.6-this.arm, 0, 1.2)*.15, V || near > .3 ? 10 : 8, dt);
    this.vy = damp(this.vy || p.y, p.y, 14, dt); if (Math.abs(this.vy-p.y) > 2) this.vy = p.y; const cp = Math.cos(this.pitch), sx = -Math.cos(this.yaw), sz = Math.sin(this.yaw); this.tgt.set(p.x, this.vy + h - fk*.14, p.z); if (fk > .01) { const q = Math.min(.5, (this.fd || 0)*.22)*fk; this.tgt.x += (this.fx || 0)*q; this.tgt.z += (this.fz || 0)*q; } const sg = this.side < 0 ? -1 : 1, sl = Math.abs(this.side), sd = sg*Math.min(sl, this.clear(this.tgt, new THREE.Vector3(sx*sg,0,sz*sg), sl+.2, p.body)); this.tgt.x += sx*sd; this.tgt.z += sz*sd;
    const d = new THREE.Vector3(-Math.sin(this.yaw)*cp, Math.sin(this.pitch), -Math.cos(this.yaw)*cp), hit = this.clear(this.tgt, d, o.front ? this.inside(o.front, d, want) : want, p.body); this.arm = hit < this.arm ? hit : damp(this.arm, hit, 6, dt); this.pos.copy(this.tgt).addScaledVector(d, this.arm); this.look.copy(this.tgt).addScaledVector(d, -4); this.apply(dt, this.shake*.05);
  }
  /** in a room behind a shop front the view stays on this side of the window as far as it can: F = the plan of the room (a point of the front, outward normal) */
  inside(F, d, want) { const n = d.x*F.nx+d.z*F.nz; if (n < .05) return want; return Math.min(want, Math.max(1.45, -((this.tgt.x-F.x)*F.nx+(this.tgt.z-F.z)*F.nz)/n-.3)); }
  apply(dt, rough) { const c = this.cam; this.shake = Math.max(0, this.shake - dt*2.2); const t = this.t*31; c.position.copy(this.pos); if (rough > 0) { c.position.x += Math.sin(t*1.3)*rough; c.position.y += Math.sin(t*1.7+1)*rough; c.position.z += Math.cos(t*1.1)*rough; } const h = this.jolt; if (h && Math.abs(h[0])+Math.abs(h[1])+Math.abs(h[2])+Math.abs(h[3]) > 1e-3) { const n = Math.max(1, Math.ceil(dt/.01)), e = dt/n; for (let i = 0; i < n; i++) for (const q of [0, 1]) { h[q+2] += (-260*h[q]-22*h[q+2])*e; h[q] += h[q+2]*e; } c.position.x += h[0]; c.position.z += h[1]; this.look.x += h[0]*2.2; this.look.z += h[1]*2.2; } c.lookAt(this.look); if (Math.abs(c.fov-this.fov) > .01) { c.fov = this.fov; c.updateProjectionMatrix(); } this.R.zk = clamp(TAN(60)/TAN(c.fov), 1, 1.5); this.R.blurK = this.base === undefined ? .2 : .6; }
  cut() { this.R.first = true; this.cutNow = true; }
}
