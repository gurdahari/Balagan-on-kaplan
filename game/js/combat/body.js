// The body in a fight: a fighting stance for the legs, blows that are aimed at a point, springs that give way when something hits, and capsules around the bones that can be hit.
import { Animator, B, NB, NQ, PN } from '../actors/anim.js';
import { clamp, smooth } from '../core/util.js';
import { PART } from '../../data/injuries.js';
/** bones that hang on a bone, itself included */
let KIDS = null; const kids = par => { KIDS = []; for (let b = 0; b < NB; b++) { const L = KIDS[b] = []; for (let c = b; c < NB; c++) { let q = c; while (q > b) q = par[q]; if (q === b) L.push(c); } } };
/** turn a bone and everything on it about the joint of that bone; G = globals, x y z w = turn in model space */
export function turn(G, b, x, y, z, w) {
  const o = b*7, X = G[o+4], Y = G[o+5], Z = G[o+6]; for (const c of KIDS[b]) {
    const k = c*7, a = G[k], d = G[k+1], e = G[k+2], f = G[k+3], px = G[k+4]-X, py = G[k+5]-Y, pz = G[k+6]-Z, ux = 2*(y*pz-z*py), uy = 2*(z*px-x*pz), uz = 2*(x*py-y*px);
    G[k] = w*a+x*f+y*e-z*d; G[k+1] = w*d-x*e+y*f+z*a; G[k+2] = w*e+x*d-y*a+z*f; G[k+3] = w*f-x*a-y*d-z*e; G[k+4] = X+px+w*ux+y*uz-z*uy; G[k+5] = Y+py+w*uy+z*ux-x*uz; G[k+6] = Z+pz+w*uz+x*uy-y*ux;
  }
}
// ---------------------------------------------------------------------- hurt bodies
/** turns a bone so that direction u becomes direction v (both of length L), w = how much of it */
function swing(G, b, ux, uy, uz, vx, vy, vz) { const l = Math.sqrt((ux*ux+uy*uy+uz*uz)*(vx*vx+vy*vy+vz*vz)) || 1, w = 1+(ux*vx+uy*vy+uz*vz)/l; if (w < 1e-4) return; const x = (uy*vz-uz*vy)/l, y = (uz*vx-ux*vz)/l, z = (ux*vy-uy*vx)/l, n = 1/Math.sqrt(x*x+y*y+z*z+w*w); turn(G, b, x*n, y*n, z*n, w*n); }
/** puts hand c of the arm a-b-c at a point; the elbow points towards (px,py,pz); w = 0..1 */
export function reach(G, a, b, c, tx, ty, tz, px, py, pz, w = 1) {
  const A = a*7+4, E = b*7+4, H = c*7+4, sx = G[A], sy = G[A+1], sz = G[A+2]; let ex = G[E]-sx, ey = G[E+1]-sy, ez = G[E+2]-sz; const hx = G[H]-G[E], hy = G[H+1]-G[E+1], hz = G[H+2]-G[E+2], l1 = Math.hypot(ex, ey, ez), l2 = Math.hypot(hx, hy, hz); tx = G[H]+(tx-G[H])*w-sx; ty = G[H+1]+(ty-G[H+1])*w-sy; tz = G[H+2]+(tz-G[H+2])*w-sz;
  let d = Math.hypot(tx, ty, tz) || 1; const D = clamp(d, Math.abs(l1-l2)+.02, l1+l2-.004); tx /= d; ty /= d; tz /= d; d = D; const x = (l1*l1-l2*l2+d*d)/(2*d), h = Math.sqrt(Math.max(0, l1*l1-x*x)); let n = Math.hypot(ex, ey, ez) || 1; px = ex/n+(px-ex/n)*w; py = ey/n+(py-ey/n)*w; pz = ez/n+(pz-ez/n)*w; const q = px*tx+py*ty+pz*tz; px -= q*tx; py -= q*ty; pz -= q*tz; n = Math.hypot(px, py, pz) || 1; const Ex = tx*x+px/n*h, Ey = ty*x+py/n*h, Ez = tz*x+pz/n*h;
  swing(G, a, ex, ey, ez, Ex, Ey, Ez); swing(G, b, G[H]-G[E], G[H+1]-G[E+1], G[H+2]-G[E+2], tx*d-Ex, ty*d-Ey, tz*d-Ez);
}
export const BONE = { L:{ arm:B.armL, fore:B.foreL, hand:B.handL, thigh:B.thighL, calf:B.calfL, foot:B.footL, toe:B.toeL }, R:{ arm:B.armR, fore:B.foreR, hand:B.handR, thigh:B.thighR, calf:B.calfR, foot:B.footR, toe:B.toeR } }, bone = (n, s) => B[n] ?? BONE[s][n], SPOTS = {};
/** where a part of the body is in the rest pose, side = 'l' | 'r' (their own left is +x): point, axis of the limb, bone it hangs on */
export function spot(sk, part, side) {
  const s = side === 'r' ? 'R' : 'L', key = part+s, M = sk.spots ||= {}; if (M[key]) return M[key]; const P = PART[part] || PART.belly, a = bone(P.a, s), b = bone(P.b, s), I = sk.bind, k = P.k, m = s === 'R' ? -1 : 1, A = a*7+4, C = b*7+4, p = [0,1,2].map(i => I[A+i]+(I[C+i]-I[A+i])*k); let ax = [0,1,2].map(i => I[C+i]-I[A+i]), l = Math.hypot(...ax); if (l < .02) { ax = [0,1,0]; l = 1; }
  p[0] += P.o[0]*m; p[1] += P.o[1]; p[2] += P.o[2]; const x = -I[a*7], y = -I[a*7+1], z = -I[a*7+2], w = I[a*7+3], dx = p[0]-I[A], dy = p[1]-I[A+1], dz = p[2]-I[A+2], ux = 2*(y*dz-z*dy), uy = 2*(z*dx-x*dz), uz = 2*(x*dy-y*dx); return M[key] = { p, ax:ax.map(v => v/l), bone:a, l:[dx+w*ux+y*uz-z*uy, dy+w*uy+z*ux-x*uz, dz+w*uz+x*uy-y*ux], r:P.r };
}
/** the same place in a pose */
export function place(G, S, out) { const o = S.bone*7, x = G[o], y = G[o+1], z = G[o+2], w = G[o+3], [a, b, c] = S.l, ux = 2*(y*c-z*b), uy = 2*(z*a-x*c), uz = 2*(x*b-y*a); out[0] = G[o+4]+a+w*ux+y*uz-z*uy; out[1] = G[o+5]+b+w*uy+z*ux-x*uz; out[2] = G[o+6]+c+w*uz+x*uy-y*ux; return out; }
export const rot = (G, b, x, y, z) => { const a = Math.hypot(x, y, z); if (a < .002) return; const k = Math.sin(a/2)/a; turn(G, b, x*k, y*k, z*k, Math.cos(a/2)); }; const AT3 = [0,0,0], LAID = /get_up|lie|crawl|sit|hold_arm|dizzy|cower|carry|carried|drag|pickup|cpr|kneel|knees|ladder|climb|vault|swim|cycle|ride|drive|bandage|check|help|cry|wipe|knock|land|roll|slide/;
/** turns a limb so that it points to its next joint at angle a, forwards from straight down; k = how much */
const point = (G, b, c, a, k) => { const o = b*7+4, q = c*7+4, x = G[q]-G[o], y = G[q+1]-G[o+1], z = G[q+2]-G[o+2], l = Math.hypot(x, y, z) || 1, m = 1-k; swing(G, b, x, y, z, x/l*(m+k*.35), y/l*m-Math.cos(a)*k, z/l*m+Math.sin(a)*k); };
/** on one leg: the healthy one springs under the body, the other one is held up behind, and the whole body stands on the healthy foot */
function hopping(an, G, A, go, k) {
  const L = A.limp > 0, T1 = L ? B.thighR : B.thighL, C1 = L ? B.calfR : B.calfL, F1 = L ? B.footR : B.footL, O1 = L ? B.toeR : B.toeL, T2 = L ? B.thighL : B.thighR, C2 = L ? B.calfL : B.calfR, F2 = L ? B.footL : B.footR, u = an.p*2%1, air = u < .45 ? u/.45 : -1, st = air < 0 ? (u-.45)/.55 : 0, fly = air < 0 ? 0 : Math.sin(Math.PI*air), h = fly*.07*go;
  const a = go*(air < 0 ? .30-.56*st : -.26+.56*smooth(0, 1, air)), f = .12+go*(air < 0 ? .40*Math.sin(Math.PI*st) : .50*fly); rot(G, B.spine, .10*k+.05*go*k, 0, (L ? .07 : -.07)*k); rot(G, B.armL, 0, 0, .34*k); rot(G, B.armR, 0, 0, -.34*k);
  point(G, T1, C1, a+f*.55, k); point(G, C1, F1, a-f*.45, k); point(G, T2, C2, .28-.10*go*fly, k); point(G, C2, F2, -.98+.12*go*fly, k); const I = an.sk.bind, o = F1*7+4, t = O1*7+4; swing(G, F1, G[t]-G[o], G[t+1]-G[o+1], G[t+2]-G[o+2], I[t]-I[o], I[t+1]-I[o+1]-.09*fly*go, I[t+2]-I[o+2]);
  const dy = (I[o+1]+h+.05*fly*go-G[o+1])*k, dx = -G[o]*.72*k; for (let b = 0; b < NB; b++) { G[b*7+4] += dx; G[b*7+5] += dy; }
}
/** the feet are `up` metres higher than in the clip, everything else stays: hip and knee bend, the soles stay as they were */
export function bend(G, up) {
  if (Math.abs(up) < .004) return; for (let i = 0; i < 2; i++) {
    const T = (i ? B.thighR : B.thighL)*7+4, C = (i ? B.calfR : B.calfL)*7+4, F = (i ? B.footR : B.footL)*7+4, hx = G[T], hy = G[T+1], hz = G[T+2], kx = G[C]-hx, ky = G[C+1]-hy, kz = G[C+2]-hz, ax = G[F]-hx, ay = G[F+1]-hy, az = G[F+2]-hz, q0 = G[F-4], q1 = G[F-3], q2 = G[F-2], q3 = G[F-1], a = Math.hypot(kx, ky, kz), b = Math.hypot(ax-kx, ay-ky, az-kz), ty = ay+up, D = Math.hypot(ax, ty, az) || 1, d = clamp(D, Math.abs(a-b)+.02, a+b-.004), ux = ax/D, uy = ty/D, uz = az/D;
    let e = kx*ux+ky*uy+kz*uz, px = kx-ux*e, py = ky-uy*e, pz = kz-uz*e, l = Math.hypot(px, py, pz); if (l < .02) { e = uz; px = -ux*e; py = -uy*e; pz = 1-uz*e; l = Math.hypot(px, py, pz) || 1; } const c = clamp((a*a+d*d-b*b)/(2*a*d), -1, 1), s = Math.sqrt(1-c*c); swing(G, i ? B.thighR : B.thighL, kx, ky, kz, ux*c+px/l*s, uy*c+py/l*s, uz*c+pz/l*s);
    swing(G, i ? B.calfR : B.calfL, G[F]-G[C], G[F+1]-G[C+1], G[F+2]-G[C+2], hx+ux*d-G[C], hy+uy*d-G[C+1], hz+uz*d-G[C+2]); const x = -G[F-4], y = -G[F-3], z = -G[F-2], w = G[F-1]; turn(G, i ? B.footR : B.footL, q3*x+q0*w+q1*z-q2*y, q3*y-q0*z+q1*w+q2*x, q3*z+q0*y-q1*x+q2*w, q3*w-q0*x-q1*y-q2*z);
  }
}
/** what pain does to a pose: limping, bending over, a hand on the sore place, an arm that hangs or lies in a sling. A = effects from injury.js */
export function ail(an, G) {
  const A = an.ail, loco = an.mode === 'loco', v = an.v, clip = !loco && an.clip ? an.clip.name : '', up = loco || !LAID.test(clip); if (!up) return; const t = an.at0, go = loco ? smooth(.12, .5, v) : 0, run = smooth(2.6, 4, v);
  if (A.limp && go > 0 && !(A.hop > .5)) { // the sore leg is stood on for a moment only: the trunk swings over it, the knee stays stiff, the healthy leg hurries
    const L = A.limp > 0, k = Math.min(1, Math.abs(A.limp))*go, p = L ? an.p : (an.p+.5)%1, st = Math.max(0, Math.sin((p+.06)*Math.PI/.56)*(p < .5 || p > .94 ? 1 : 0)), sw = p > .5 ? Math.sin((p-.5)*2*Math.PI) : 0, m = L ? 1 : -1, T = L ? B.thighL : B.thighR, C = L ? B.calfL : B.calfR, F = L ? B.footL : B.footR; rot(G, B.spine, .10*k+.05*k*st, 0, -m*(.20*st-.04)*k); rot(G, B.neck, -.05*k, 0, m*.10*st*k);
    if (sw > .02) { const o = T*7+4, c = C*7+4, f = F*7+4, ux = G[f]-G[c], uy = G[f+1]-G[c+1], uz = G[f+2]-G[c+2], l = Math.hypot(ux, uy, uz) || 1, tx = G[c]-G[o], ty = G[c+1]-G[o+1], tz = G[c+2]-G[o+2], n = Math.hypot(tx, ty, tz) || 1, q = .62*k*sw; swing(G, C, ux, uy, uz, ux/l+(tx/n-ux/l)*q, uy/l+(ty/n-uy/l)*q, uz/l+(tz/n-uz/l)*q); rot(G, T, 0, 0, m*.16*sw*k); }
  }
  if (A.hop > .02 && loco) hopping(an, G, A, go, Math.min(1, A.hop));
  const bend = A.bend*(1-.5*run); if (bend > .01) { rot(G, B.spine, bend*.45, 0, 0); rot(G, B.spine1, bend*.35, 0, 0); rot(G, B.neck, -bend*.35, 0, 0); } if (A.sway > .02) rot(G, B.spine, Math.sin(t*1.25)*.07*A.sway, 0, Math.sin(t*.83+1)*.09*A.sway); if (A.shake > .02) { const q = A.shake*.012; rot(G, B.spine2, Math.sin(t*47)*q, 0, Math.sin(t*41)*q); }
  const free = an.lw < .35 ? 1 : 0; an.hw += (free-an.hw)*Math.min(1, an.ldt*7);
  for (const s of ['L','R']) { // arms: useless ones first, then the hand that holds
    const Q = BONE[s], m = s === 'L' ? 1 : -1, dead = s === 'L' ? A.armL : A.armR, sh = Q.arm*7+4; if (A.sling === s) { const c = B.spine2*7+4; reach(G, Q.arm, Q.fore, Q.hand, G[c]-m*.03, G[c+1]-.10, G[c+2]+.235, m*.5, -1, -.25); continue; }
    if (A.eyes && up) { place(G, spot(an.sk, 'eye', s.toLowerCase()), AT3); reach(G, Q.arm, Q.fore, Q.hand, AT3[0]+m*.03, AT3[1]-.07+Math.sin(t*9)*.012, AT3[2]+.05, m*.8, -1, .1, .95*an.hw); continue; }
    if (dead > .6 && !A.sling) { const l = .985*(Math.hypot(G[Q.fore*7+4]-G[sh], G[Q.fore*7+5]-G[sh+1], G[Q.fore*7+6]-G[sh+2])+.24); reach(G, Q.arm, Q.fore, Q.hand, G[sh]+m*.05, G[sh+1]-l, G[sh+2]+.05, m*.3, 0, -1, .85*an.hw); }
  }
  const H = A.hold; if (H && an.hw > .02 && !A.eyes) { const s = H.hand, Q = BONE[s], m = s === 'L' ? 1 : -1; place(G, spot(an.sk, H.part, H.side), AT3); const o = Q.arm*7+4, dx = G[o]-AT3[0], dy = G[o+1]-AT3[1], dz = G[o+2]-AT3[2], l = Math.hypot(dx, dy, dz) || 1, low = AT3[1] < G[B.pelvis*7+5]-.12; if (!low || v < .3 && !clip) { if (low) { rot(G, B.spine, .42*an.hw, 0, 0); rot(G, B.spine1, .3*an.hw, 0, 0); rot(G, B.neck, -.2*an.hw, 0, 0); place(G, spot(an.sk, H.part, H.side), AT3); } reach(G, Q.arm, Q.fore, Q.hand, AT3[0]+dx/l*.045, AT3[1]+dy/l*.045, AT3[2]+dz/l*.045+.012, m*.9, -.8, .15, Math.min(1, H.k)*an.hw); } }
}
/** out of breath: hands on the knees, the back goes up and down. k = how much */
export function pant(G, k, t) {
  const y = Math.sin(t*5.2); bend(G, .09*k); for (let b = 0; b < NB; b++) G[b*7+5] -= .09*k; rot(G, B.pelvis, .12*k, 0, 0); { const x = -Math.sin(.06*k), w = Math.cos(.06*k); turn(G, B.thighL, x, 0, 0, w); turn(G, B.thighR, x, 0, 0, w); } rot(G, B.spine, (.50+.03*y)*k, 0, 0); rot(G, B.spine1, (.30+.03*y)*k, 0, 0); rot(G, B.neck, -(.40+.05*y)*k, 0, 0);
  for (let i = 0; i < 2; i++) { const Q = i ? BONE.R : BONE.L, o = Q.calf*7+4, m = i ? -1 : 1; reach(G, Q.arm, Q.fore, Q.hand, G[o]+m*.02, G[o+1]+.075, G[o+2]+.045, m, .1, -.35, k); }
}
/** legs in the stance: the same step for slow and fast, only the direction changes */
const S = (n, m) => ({ idle:'guard_idle', walk:n, run:m, sprint:m }), LOW = n => ({ idle:'crouch_idle', walk:n, run:n, sprint:n }), LEGS = { f:S('walk_neutral_1', 'run_neutral_1'), b:S('walk_back', 'jog_back'), l:S('strafe_l', 'jog_strafe_l'), r:S('strafe_r', 'jog_strafe_r'), low:LOW('crouch_walk'), lowb:LOW('crouch_back'), lowl:LOW('crouch_strafe_l'), lowr:LOW('crouch_strafe_r') };
// springs: bone, stiffness, damping, how much of a blow to head, chest, belly, leg gets there
const SPR = [[B.spine1, 150, 15, .10, .45, .80, .15], [B.spine2, 170, 15, .22, .80, .35, .05], [B.neck, 190, 13, .75, .35, .20, 0], [B.head, 210, 12, 1.05, .30, .20, 0], [B.armL, 90, 9, .30, .55, .40, .1], [B.armR, 90, 9, .30, .55, .40, .1], [B.pelvis, 160, 16, .05, .20, .45, .35]], AT = { head:3, chest:4, back:4, arm:4, belly:5, leg:6 };
const T1 = new Float32Array(PN), OFF = [0,0,0];
export class Puppet extends Animator {
  constructor(lib, sex, loco) { super(lib, sex, loco); this.base = loco; this.legs = null; this.spr = null; this.aim = null; this.ail = null; this.beat = 1; this.hw = 0; this.at0 = 0; this.ldt = 0; if (!KIDS) kids(this.sk.par); }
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
    const A = this.ail, p0 = this.p; super.update(dt); this.pdt = Math.min(.05, (this.pdt || 0)+dt); if (A) { this.at0 += dt; this.ldt = dt; let k = 1; if (A.hop > .5 && this.mode === 'loco' && this.v > .15) k = this.p*2%1 < .45 ? 1.34 : .72; else if (A.limp && this.mode === 'loco' && this.v > .15) { const q = A.limp > 0 ? p0 : (p0+.5)%1, l = Math.min(1, Math.abs(A.limp)); k = q < .5 ? 1+.42*l : 1-.23*l; let d = this.p-p0; if (d < 0) d += 1; this.p = (p0+d*k)%1; } this.beat = k; } else this.beat = 1; if (!this.sprung || dt <= 0) return; const s = this.spr, n = dt > .017 ? Math.ceil(dt/.0125) : 1, h = dt/n; let e = 0; for (let i = 0; i < SPR.length; i++) { const K = SPR[i][1], D = SPR[i][2], o = i*6; for (let q = 0; q < 3; q++) { let a = s[o+q], v = s[o+3+q]; for (let j = 0; j < n; j++) { v += (-K*a-D*v)*h; a += v*h; } s[o+q] = clamp(a, -.75, .75); s[o+3+q] = v; e = Math.max(e, Math.abs(a), Math.abs(v)*.05); } } if (e < .003) { s.fill(0); this.sprung = false; }
  }
  solve() {
    const G = super.solve(); if (this.aim) { if (this.mode === 'clip' && this.clip.name === this.aim.clip) this.aimed(G, this.t); else this.aim = null; } if (this.fix) this.fix(G); if (this.ail) ail(this, G); if (this.puff > .02) pant(G, this.puff, this.pt); if (this.sprung) { const s = this.spr; for (let i = SPR.length-1; i >= 0; i--) { const o = i*6, x = s[o], y = s[o+1], z = s[o+2], a = Math.hypot(x, y, z); if (a < .002) continue; const k = Math.sin(a/2)/a; turn(G, SPR[i][0], x*k, y*k, z*k, Math.cos(a/2)); } } if (this.grab) this.grab(G); if (this.gunarm) this.gunarm(G); const F = this.bal; if (F && (F.on || F.w > 0)) { F.pose(G, this.pdt || 0); this.pdt = 0; } return G;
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
