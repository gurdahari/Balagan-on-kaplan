// People of the street over walls, fences, chains and sleeping dogs. What stands in the way is measured from the colliders (how high, how deep, room above and behind), never taken from a list; what somebody can do is ABLE in data/habits.js.
// measure = what stands there, plan = the motion that fits, Way = where the body is while it plays. The player has a module of his own (js/player/climb.js).
import { groups, G } from '../phys/world.js';
import { clamp, damp, dampAngle, wrap, smooth } from '../core/util.js';
import { MOVES } from '../../data/habits.js';
const SOLID = groups(0xffff, G.STATIC|G.THIN|G.CAR), STEPS = [.38,.45,.53,.61,.69,.77,.85,.93,1.01,1.09,1.17,1.25,1.33,1.41,1.5,1.6,1.7,1.85,2,2.2,2.4,2.6,2.8,3], N = STEPS.length, D = new Float32Array(N), { sin, cos, atan2, abs, min, max, hypot, PI } = Math;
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
  if (o.under > 1.7) return null; if (o.under > .5 && (h > A.over || o.depth > .8 || !over)) return o.under > 1 ? 'duck_under' : 'crawl'; if (h < .36) return null;
  if (h < .85) { if (over && deep < (h < .76 ? .26 : .45)) return v > 2.8 ? null : h < .76 ? 'step_over' : A.over ? 'vault_both' : null; return top && h <= A.top ? 'step_up' : null; }
  if (over && deep < .8 && h <= A.over && (v > 2.4 || deep < .55)) return v > 2.4 && A.run ? 'vault' : 'vault_both'; if (over && o.car && v > 3 && A.run && deep > 1.1 && deep < 2.3 && h < 1.2) return 'slide_bonnet';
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
