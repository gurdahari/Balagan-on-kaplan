// The body in a fight: a fighting stance for the legs, blows that are aimed at a point, springs that give way when something hits, and capsules around the bones that can be hit.
import { Animator, B, NB, NQ, PN } from '../actors/anim.js';
import { clamp, smooth } from '../core/util.js';
/** bones that hang on a bone, itself included */
let KIDS = null; const kids = par => { KIDS = []; for (let b = 0; b < NB; b++) { const L = KIDS[b] = []; for (let c = b; c < NB; c++) { let q = c; while (q > b) q = par[q]; if (q === b) L.push(c); } } };
/** turn a bone and everything on it about the joint of that bone; G = globals, x y z w = turn in model space */
export function turn(G, b, x, y, z, w) {
  const o = b*7, X = G[o+4], Y = G[o+5], Z = G[o+6]; for (const c of KIDS[b]) {
    const k = c*7, a = G[k], d = G[k+1], e = G[k+2], f = G[k+3], px = G[k+4]-X, py = G[k+5]-Y, pz = G[k+6]-Z, ux = 2*(y*pz-z*py), uy = 2*(z*px-x*pz), uz = 2*(x*py-y*px);
    G[k] = w*a+x*f+y*e-z*d; G[k+1] = w*d-x*e+y*f+z*a; G[k+2] = w*e+x*d-y*a+z*f; G[k+3] = w*f-x*a-y*d-z*e; G[k+4] = X+px+w*ux+y*uz-z*uy; G[k+5] = Y+py+w*uy+z*ux-x*uz; G[k+6] = Z+pz+w*uz+x*uy-y*ux;
  }
}
/** legs in the stance: the same step for slow and fast, only the direction changes */
const S = (n, m) => ({ idle:'guard_idle', walk:n, run:m, sprint:m }), LEGS = { f:S('walk_neutral_1', 'run_neutral_1'), b:S('walk_back', 'jog_back'), l:S('strafe_l', 'jog_strafe_l'), r:S('strafe_r', 'jog_strafe_r'), low:{ idle:'crouch_idle', walk:'crouch_walk', run:'crouch_walk', sprint:'crouch_walk' } };
// springs: bone, stiffness, damping, how much of a blow to head, chest, belly, leg gets there
const SPR = [[B.spine1, 150, 15, .10, .45, .80, .15], [B.spine2, 170, 15, .22, .80, .35, .05], [B.neck, 190, 13, .75, .35, .20, 0], [B.head, 210, 12, 1.05, .30, .20, 0], [B.armL, 90, 9, .30, .55, .40, .1], [B.armR, 90, 9, .30, .55, .40, .1], [B.pelvis, 160, 16, .05, .20, .45, .35]], AT = { head:3, chest:4, back:4, arm:4, belly:5, leg:6 };
const T1 = new Float32Array(PN), OFF = [0,0,0];
export class Puppet extends Animator {
  constructor(lib, sex, loco) { super(lib, sex, loco); this.base = loco; this.legs = null; this.spr = null; this.aim = null; if (!KIDS) kids(this.sk.par); }
  // ------------------------------------------------------------------ legs and arms of the stance
  /** null = everyday walk; else the direction of the steps */
  stance(d) { if (this.legs === d) return; this.legs = d; this.setLoco(d ? LEGS[d] : this.base); if (this.mode === 'loco') this.cut(.18); }
  /** fists stay up while the feet move; the block lies on top */
  arms(moving, block) {
    const g = this.layer2('guard', this.legs && moving && !block && this.mode === 'loco' ? 'guard_idle' : null, .12), b = this.layer2('block', block ? 'block_hit' : null, .07); if (b && b.rate > .9 && b.t >= b.c.dur-.02) { b.t = .05; b.rate = 1e-4; } return g || b;
  }
  layer2(slot, name, fade) { let l = this.layers.find(q => q.slot === slot); if (!name) { if (l) l.to = 0; return null; } if (!l) { this.layer(slot, name, { mask:'upper', fade, once:false }); l = this.layers.find(q => q.slot === slot); if (l && slot === 'block') { l.t = .05; l.rate = 1e-4; } } if (l) l.to = 1; return l; }
  /** the forearms take a blow */
  parry() { const l = this.layers.find(q => q.slot === 'block'); if (l) { l.t = 0; l.rate = 1; l.w = Math.max(l.w, .8); } }
  /** a motion of the whole body that must start at once: arm layers let go, the old pose only blends out */
  strike(name, o) { for (let i = this.layers.length-1; i >= 0; i--) if (/^(guard|block|gest)$/.test(this.layers[i].slot)) this.layers.splice(i, 1); this.aim = null; return this.play(name, { fade:.06, restart:true, next:'loco', ...o }); }
  // ------------------------------------------------------------------ what comes on top of the clips
  /** b = shoulder or hip, p = up (-) or down (+), y = to the left (+) or right, h0 h1 end = when the blow lands and when it is over */
  setAim(clip, b, p, y, h0, h1, end) { this.aim = { clip, b, p, y, h0, h1, end }; }
  aimed(G, t) {
    const A = this.aim; if (!A) return; const w = smooth(0, A.h0*.9, t)*(1-smooth(A.h1, A.end, t)); if (w < .01) return; const s = B.spine2, k = A.b === s ? 0 : .34, f = (b, q) => { const p = A.p*q*w/2, y = A.y*q*w/2, sp = Math.sin(p), cp = Math.cos(p), sy = Math.sin(y), cy = Math.cos(y); turn(G, b, cy*sp, sy*cp, -sy*sp, cy*cp); }; if (A.b === B.armL || A.b === B.armR) { f(s, k); f(A.b, 1-k); } else f(A.b, 1);
  }
  /** a push from outside: at = zone, x z = direction in model space, J = strength in radians per second, turn = about the upright axis */
  jolt(at, x, z, J, twist = 0) { const s = this.spr ||= new Float32Array(SPR.length*6), k = AT[at] ?? 4; for (let i = 0; i < SPR.length; i++) { const m = SPR[i][k]*J, o = i*6; s[o+3] += z*m; s[o+4] += (x*.55+twist)*m*(i === 3 || i === 2 ? 1 : .4); s[o+5] -= x*m; } this.sprung = true; }
  update(dt) {
    super.update(dt); if (!this.sprung || dt <= 0) return; const s = this.spr, n = dt > .017 ? Math.ceil(dt/.0125) : 1, h = dt/n; let e = 0; for (let i = 0; i < SPR.length; i++) { const K = SPR[i][1], D = SPR[i][2], o = i*6; for (let q = 0; q < 3; q++) { let a = s[o+q], v = s[o+3+q]; for (let j = 0; j < n; j++) { v += (-K*a-D*v)*h; a += v*h; } s[o+q] = clamp(a, -.75, .75); s[o+3+q] = v; e = Math.max(e, Math.abs(a), Math.abs(v)*.05); } } if (e < .003) { s.fill(0); this.sprung = false; }
  }
  solve() {
    const G = super.solve(); if (this.aim) { if (this.mode === 'clip' && this.clip.name === this.aim.clip) this.aimed(G, this.t); else this.aim = null; } if (this.sprung) { const s = this.spr; for (let i = SPR.length-1; i >= 0; i--) { const o = i*6, x = s[o], y = s[o+1], z = s[o+2], a = Math.hypot(x, y, z); if (a < .002) continue; const k = Math.sin(a/2)/a; turn(G, SPR[i][0], x*k, y*k, z*k, Math.cos(a/2)); } } return G;
  }
  /** globals of a clip at a moment, aimed like the blow that is running */
  at(clip, t, G) { this.lib.sample(clip, t, T1); OFF[0] = T1[NQ]; OFF[1] = T1[NQ+1]; OFF[2] = T1[NQ+2]; this.sk.fk(T1, OFF, null, G); if (this.aim) this.aimed(G, t); return G; }
}
// ---------------------------------------------------------------------- capsules
/** what can be hit: zone, from bone, to bone, radius, stretch beyond the end */
export const CAPS = [['head',B.neck,B.head,.105,.11], ['chest',B.spine1,B.neck,.15,-.09], ['belly',B.pelvis,B.spine1,.15,0], ['arm',B.armL,B.foreL,.05,0], ['arm',B.foreL,B.handL,.045,.06], ['arm',B.armR,B.foreR,.05,0], ['arm',B.foreR,B.handR,.045,.06], ['leg',B.thighL,B.calfL,.08,0], ['leg',B.calfL,B.footL,.055,.03], ['leg',B.thighR,B.calfR,.08,0], ['leg',B.calfR,B.footR,.055,.03]];
/** writes the capsules of a pose into out: 7 numbers each (two ends and the radius) */
export function capsules(G, x, y, z, yaw, s, out) {
  const c = Math.cos(yaw), n = Math.sin(yaw); for (let i = 0, k = 0; i < CAPS.length; i++, k += 7) { const [, a, b, r, e] = CAPS[i], A = a*7+4, C = b*7+4, ax = G[A], ay = G[A+1], az = G[A+2]; let bx = G[C], by = G[C+1], bz = G[C+2]; if (e) { const l = Math.hypot(bx-ax, by-ay, bz-az) || 1; bx += (bx-ax)/l*e; by += (by-ay)/l*e; bz += (bz-az)/l*e; }
    out[k] = x+(ax*c+az*n)*s; out[k+1] = y+ay*s; out[k+2] = z+(-ax*n+az*c)*s; out[k+3] = x+(bx*c+bz*n)*s; out[k+4] = y+by*s; out[k+5] = z+(-bx*n+bz*c)*s; out[k+6] = r*s; } return out;
}
/** squared distance between two stretches p-q and capsule k of C; H gets the nearest point on the capsule's axis */
export function gap(px, py, pz, qx, qy, qz, C, k, H) {
  const ux = qx-px, uy = qy-py, uz = qz-pz, ax = C[k], ay = C[k+1], az = C[k+2], vx = C[k+3]-ax, vy = C[k+4]-ay, vz = C[k+5]-az, wx = px-ax, wy = py-ay, wz = pz-az, a = ux*ux+uy*uy+uz*uz, b = ux*vx+uy*vy+uz*vz, c = vx*vx+vy*vy+vz*vz, d = ux*wx+uy*wy+uz*wz, e = vx*wx+vy*wy+vz*wz, D = a*c-b*b; let s, t;
  if (a < 1e-9) { s = 0; t = c > 1e-9 ? clamp(e/c) : 0; } else { s = D > 1e-9 ? clamp((b*e-c*d)/D) : 0; t = c > 1e-9 ? (b*s+e)/c : 0; if (t < 0) { t = 0; s = clamp(-d/a); } else if (t > 1) { t = 1; s = clamp((b-d)/a); } }
  const hx = ax+vx*t, hy = ay+vy*t, hz = az+vz*t, x = px+ux*s-hx, y = py+uy*s-hy, z = pz+uz*s-hz; if (H) { H[0] = hx; H[1] = hy; H[2] = hz; H[3] = px+ux*s; H[4] = py+uy*s; H[5] = pz+uz*s; } return x*x+y*y+z*z;
}
/** the part that strikes, as two ends and a radius in model space: fist, elbow, knee, foot, head, both hands */
export function striker(part, G, out) {
  const P = (b, i) => { out[i] = G[b*7+4]; out[i+1] = G[b*7+5]; out[i+2] = G[b*7+6]; }, ext = (a, b, i, l) => { const x = G[b*7+4]-G[a*7+4], y = G[b*7+5]-G[a*7+5], z = G[b*7+6]-G[a*7+6], n = l/(Math.hypot(x, y, z) || 1); out[i] = G[b*7+4]+x*n; out[i+1] = G[b*7+5]+y*n; out[i+2] = G[b*7+6]+z*n; };
  switch (part) {
    case 'handL': P(B.handL, 0); ext(B.foreL, B.handL, 3, .075); out[6] = .055; break; case 'handR': P(B.handR, 0); ext(B.foreR, B.handR, 3, .075); out[6] = .055; break;
    case 'elbowR': P(B.foreR, 0); ext(B.armR, B.foreR, 3, .03); out[6] = .06; break; case 'kneeR': P(B.calfR, 0); ext(B.thighR, B.calfR, 3, .03); out[6] = .075; break;
    case 'footR': P(B.footR, 0); ext(B.footR, B.toeR, 3, .06); out[6] = .06; break; case 'head': P(B.neck, 0); ext(B.neck, B.head, 3, .10); out[6] = .10; break;
    default: for (let i = 0; i < 3; i++) out[i] = out[i+3] = (G[B.handL*7+4+i]+G[B.handR*7+4+i])/2; out[5] += .05; out[6] = .13;
  } return out;
}
/** joint a blow turns in, for aiming it */
export const HINGE = { handL:B.armL, handR:B.armR, elbowR:B.armR, kneeR:B.thighR, footR:B.thighR, head:B.spine1, both:B.spine2 };
