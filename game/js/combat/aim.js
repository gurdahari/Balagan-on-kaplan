// The line through the middle of the picture: what it meets, who stands near it. Used by throwing and by guns.
import { GR, G, groups } from '../phys/world.js';
import { clamp, wrap } from '../core/util.js';
import { CAPS, gap } from './body.js';
const H = new Float32Array(6), K = new Float32Array(7);
/** what stops a look, a stone or a bullet: everything but bodies of people */
export const HARD = groups(0xffff, G.STATIC|G.THIN|G.CAR|G.PROP|G.KIN);
export class Aim {
  constructor(C) { this.C = C; this.g = C.g; this.ox = this.oy = this.oz = this.dx = this.dy = 0; this.dz = 1; this.at = { x:0, y:0, z:0, far:false }; this.hit = { V:null, k:0, t:0, x:0, y:0, z:0 }; }
  /** the line as it was seen last; it begins next to the player, not behind him */
  line() {
    const g = this.g, c = g.R.cam.position, q = g.R.cam.quaternion, P = g.player; this.dx = -2*(q.x*q.z+q.w*q.y); this.dy = -2*(q.y*q.z-q.w*q.x); this.dz = 2*(q.x*q.x+q.y*q.y)-1; const n = Math.max(.1, (P.x-c.x)*this.dx+(P.y+1.35-c.y)*this.dy+(P.z-c.z)*this.dz+.2); this.ox = c.x+this.dx*n; this.oy = c.y+this.dy*n; this.oz = c.z+this.dz*n; return this;
  }
  /** the point of the world the line ends at */
  point(max = 60) { this.line(); const h = this.g.phys.cast(this.ox, this.oy, this.oz, this.dx, this.dy, this.dz, max, HARD), s = Math.min(max, h), A = this.at; A.x = this.ox+this.dx*s; A.y = this.oy+this.dy*s; A.z = this.oz+this.dz*s; A.far = !(h < max); return A; }
  /** somebody on the feet who stands next to the line: within a metres plus b per metre of distance, in free view */
  near(max, a, b) {
    const g = this.g, x1 = this.ox+this.dx*max, y1 = this.oy+this.dy*max, z1 = this.oz+this.dz*max; let F = null, bs = 1; for (const p of g.people.list) {
      if (p.gone || !p.alive || p.inCar || p.rag || p.frozen) continue; const X = p.x-this.ox, Z = p.z-this.oz, f = X*this.dx+Z*this.dz; if (f < .4 || f > max) continue; const y = p.y ?? p.y0 ?? 0; K[0] = K[3] = p.x; K[2] = K[5] = p.z; K[1] = y+.35; K[4] = y+1.55*p.s; const d = Math.sqrt(gap(this.ox, this.oy, this.oz, x1, y1, z1, K, 0, H)), s = d/(a+b*f)-(p.foe === this.C.me ? .25 : 0); if (s >= bs) continue; const l = Math.hypot(X, y+1.2-this.oy, Z); if (g.phys.cast(this.ox, this.oy, this.oz, X/l, (y+1.2-this.oy)/l, Z/l, l-.3, GR.ray) < l-.3) continue; bs = s; F = p; } return F && this.C.of(F);
  }
  /** the first body a straight way meets; skip = whose own shot it is */
  body(x, y, z, dx, dy, dz, max, skip) {
    const R = this.hit; R.V = null; R.t = max; const test = V => { const A = V.at, X = A.x-x, Z = A.z-z, f = X*dx+Z*dz, h = Math.hypot(dx, dz) || 1e-6, o = Math.abs(X*dz-Z*dx)/h; if (o > 1.5 || f/h < -1.5 || f/h > max*h+1.5) return; const C = V.caps(); let bk = -1, bt = R.t; for (let k = 0; k < CAPS.length; k++) { const r = C[k*7+6]; if (gap(x, y, z, x+dx*R.t, y+dy*R.t, z+dz*R.t, C, k*7, H) > r*r) continue; const t = (H[0]-x)*dx+(H[1]-y)*dy+(H[2]-z)*dz-r*.6; if (t < bt) { bt = t; bk = k; } } if (bk >= 0) { R.V = V; R.k = bk; R.t = Math.max(0, bt); } };
    const me = this.C.me; if (skip !== me && me.alive && !me.o.car) test(me); for (const p of this.g.people.list) if (!p.gone && !p.inCar && p.f !== skip) test(this.C.of(p)); if (!R.V) return null; R.x = x+dx*R.t; R.y = y+dy*R.t; R.z = z+dz*R.t; return R;
  }
  /** is the view steered by nobody (keys only)? A finger on a mouse button is a hand on the mouse */
  get blind() { const I = this.g.input; return !this.thumb && !(I.aims && (I.mb[0] || I.mb[2])) && performance.now()-(I.lastMove || -9e9) > 1600; }
  /** glass or gamepad: a thumb is not a mouse, it gets some help */
  get thumb() { const I = this.g.input; return !!I.glass || I.device === 'pad'; }
  /** keys only: the arm goes to somebody in front, the view follows him; a movement key pressed towards somebody else changes over to that one. gun: nobody gets into the line by himself, only who means harm or stands right in front when the arm goes up */
  lock(dt, max, start, l = 0, dir = 0, gun = false) {
    const g = this.g, P = g.player, ok = p => p && !p.gone && p.alive && !p.inCar && !p.rag && !p.frozen && Math.hypot(p.x-P.x, p.z-P.z) < max+3, turn = l > .5 && !(this.was > .5); this.was = l; if (start || !ok(this.who) || turn) {
      const y = turn ? dir : start ? this.C.face() : g.rig.yaw, old = this.who; let b = null, bs = start && !turn ? 1.7 : 1.1; for (const p of g.people.near) { if (!ok(p) || turn && p === old) continue; const X = p.x-P.x, Z = p.z-P.z, d = Math.hypot(X, Z), a = Math.abs(wrap(Math.atan2(X, Z)-y)), s = a+d*.02-(p.foe === this.C.me ? gun ? 1.6 : .5 : 0); if (d < .5 || d > max || a > 1.4 || s >= bs || gun && !turn && p.foe !== this.C.me && !(start && a < .22 && d < 25)) continue; const Y = (p.y ?? 0)+1.2-P.y-1.4, r = Math.hypot(d, Y); if (g.phys.cast(P.x, P.y+1.4, P.z, X/r, Y/r, Z/r, r-.3, GR.ray) < r-.3) continue; bs = s; b = p; }
      if (b) this.who = b; else if (!ok(old) || start) this.who = null; }
    const b = this.who; if (!b) return null; const d = Math.hypot(b.x-P.x, b.z-P.z), k = start ? 1 : 1-Math.exp(-9*dt); g.rig.yaw += wrap(Math.atan2(b.x-P.x, b.z-P.z)+Math.atan2(.42, d+2)*.6-g.rig.yaw)*k; g.rig.pitch += (clamp(Math.atan2(P.y+1.5-(b.y ?? 0)-1.2, d+1.5), -.4, .5)-g.rig.pitch)*k; return this.C.of(b);
  }
  /** without a mouse: raising the arm turns the view to whom it is probably meant for */
  snap(max = 40, gun = false) {
    const g = this.g, P = g.player, y = g.rig.yaw; let b = null, bs = .62; for (const p of g.people.list) { if (p.gone || !p.alive || p.inCar || p.rag || p.frozen) continue; const X = p.x-P.x, Z = p.z-P.z, d = Math.hypot(X, Z); if (d > max || d < .5) continue; const a = Math.abs(wrap(Math.atan2(X, Z)-y)), s = a+d*.006-(p.foe === this.C.me ? .35 : 0); if (a < .6 && s < bs && !(gun && p.foe !== this.C.me && a > .25)) { const Y = (p.y ?? 0)+1.2-P.y-1.4, l = Math.hypot(d, Y); if (g.phys.cast(P.x, P.y+1.4, P.z, X/l, Y/l, Z/l, l-.3, GR.ray) < l-.3) continue; bs = s; b = p; } } if (!b) return null; const d = Math.hypot(b.x-P.x, b.z-P.z); g.rig.yaw = Math.atan2(b.x-P.x, b.z-P.z)+Math.atan2(.42, d+2)*.6; g.rig.pitch = clamp(Math.atan2(P.y+1.5-(b.y ?? 0)-1.2, d+1.5), -.4, .5); return this.C.of(b);
  }
}
