// A body that has lost its footing: eleven rigid pieces with joints, started from the pose the person was in. It has muscles (tone 0 = out cold .. 1 = wide awake): arms go
// to where the ground will be, the head is held away from it, hips and knees give; on the ground a hand goes to the sore place and a knee is drawn up.
import { THREE } from '../render/shared.js';
import { GR } from './world.js';
import { B, NB, NQ } from '../actors/anim.js';
// piece: [first bone, bones that move with it, end point bone, radius, mass]
const PARTS = [
  ['pelvis', [B.root, B.pelvis, B.spine], B.pelvis, .125, 15], ['chest', [B.spine1, B.spine2, B.clavL, B.clavR], B.spine2, .15, 24], ['head', [B.neck, B.head], B.head, .105, 5],
  ['armL', [B.armL], B.armL, .046, 2.6, B.foreL], ['foreL', [B.foreL, B.handL], B.foreL, .04, 2.1, B.handL], ['armR', [B.armR], B.armR, .046, 2.6, B.foreR], ['foreR', [B.foreR, B.handR], B.foreR, .04, 2.1, B.handR],
  ['thighL', [B.thighL], B.thighL, .072, 9, B.calfL], ['calfL', [B.calfL, B.footL, B.toeL], B.calfL, .05, 5, B.footL], ['thighR', [B.thighR], B.thighR, .072, 9, B.calfR], ['calfR', [B.calfR, B.footR, B.toeR], B.calfR, .05, 5, B.footR],
];
const JOINTS = [['pelvis','chest',B.spine1,.55], ['chest','head',B.neck,.7], ['chest','armL',B.armL,1.5], ['armL','foreL',B.foreL,1.9], ['chest','armR',B.armR,1.5], ['armR','foreR',B.foreR,1.9], ['pelvis','thighL',B.thighL,1.35], ['thighL','calfL',B.calfL,'knee'], ['pelvis','thighR',B.thighR,1.35], ['thighR','calfR',B.calfR,'knee']];
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), q3 = new THREE.Quaternion(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), v3 = new THREE.Vector3(), AX = new THREE.Vector3(1,0,0), T3 = { x:0, y:0, z:0 };
/** weight that small pieces get on top against turning, so that muscles can hold them without trembling */
const EXTRA = { head:.02, arm:.03, fore:.02, thigh:.08, calf:.05, chest:.15, pelvis:.12 };
export class Ragdoll {
  /** G = globals of the pose in model space, (x,y,z) + Q + s = where the person stands, vel = starting speed, sk = skeleton */
  constructor(phys, sk, G, x, y, z, Q, s, vel, spin = [0,0,0]) {
    const R = phys.R, w = this.w = phys.w; this.phys = phys; this.sk = sk; this.s = s; this.t = 0; this.still = 0; this.v0x = vel[0]; this.v0z = vel[2]; this.p = {}; const W = this.W = new Float32Array(NB*7); // world transforms of all bones at the start
    for (let b = 0; b < NB; b++) { const o = b*7; v1.set(G[o+4]*s, G[o+5]*s, G[o+6]*s).applyQuaternion(Q); q1.set(G[o], G[o+1], G[o+2], G[o+3]).premultiply(Q); W[o] = q1.x; W[o+1] = q1.y; W[o+2] = q1.z; W[o+3] = q1.w; W[o+4] = v1.x+x; W[o+5] = v1.y+y; W[o+6] = v1.z+z; }
    const P = b => new THREE.Vector3(W[b*7+4], W[b*7+5], W[b*7+6]), up = new THREE.Vector3(0,1,0); this.pieces = [];
    for (const [name, bones, b0, r, m, end] of PARTS) {
      const a = P(b0), e = end !== undefined ? P(end) : name === 'pelvis' ? P(B.spine) : name === 'chest' ? P(B.neck) : null; let c, hh = 0, dir = up.clone();
      if (name === 'head') { dir.copy(P(B.head)).sub(P(B.neck)).normalize(); c = a.clone().addScaledVector(dir, .085*s); } else { dir.copy(e).sub(a); const L = dir.length(); dir.normalize(); c = a.clone().addScaledVector(dir, L/2); hh = Math.max(.01, L/2-(name === 'pelvis' || name === 'chest' ? .02 : r*.5)); if (/^calf/.test(name)) { c.addScaledVector(dir, .035); hh += .03; } }
      const bd = R.RigidBodyDesc.dynamic().setTranslation(c.x, c.y, c.z).setLinvel(vel[0], vel[1], vel[2]).setAngvel({ x:spin[0], y:spin[1], z:spin[2] }).setLinearDamping(.08).setAngularDamping(name === 'head' ? 3 : 1.6).setCcdEnabled(true), body = w.createRigidBody(bd); { const p0 = this.c0 ||= c.clone(), X = c.x-p0.x, Y = c.y-p0.y, Z = c.z-p0.z, e = EXTRA[name.replace(/[LR]$/, '')]; T3.x = vel[0]+spin[1]*Z-spin[2]*Y; T3.y = vel[1]+spin[2]*X-spin[0]*Z; T3.z = vel[2]+spin[0]*Y-spin[1]*X; body.setLinvel(T3, true); body.setAdditionalMassProperties(1e-3, { x:0, y:0, z:0 }, { x:e, y:e, z:e }, { x:0, y:0, z:0, w:1 }, true); } q1.setFromUnitVectors(up, dir);
      const cd = (name === 'head' ? R.ColliderDesc.ball(r*s) : R.ColliderDesc.capsule(hh, r*s)).setRotation({ x:q1.x, y:q1.y, z:q1.z, w:q1.w }).setMass(m).setFriction(.85).setRestitution(.05).setCollisionGroups(GR.rag); cd.setActiveEvents(R.ActiveEvents.CONTACT_FORCE_EVENTS).setContactForceEventThreshold(m*110); w.createCollider(cd, body); body.userData = { rag:this, part:name };
      this.p[name] = body; this.pieces.push({ name, body, bones, c, b0, dir:dir.clone() });
    }
    this.j = []; for (const [a, b, at, lim] of JOINTS) { const A = this.pieces.find(p => p.name === a), C = this.pieces.find(p => p.name === b), p = P(at), l1 = p.clone().sub(A.c), l2 = p.clone().sub(C.c); let d;
      if (lim === 'knee') { const o = A.b0*7, I = sk.bind; q1.set(W[o], W[o+1], W[o+2], W[o+3]); q2.set(-I[o], -I[o+1], -I[o+2], I[o+3]); const ax = v1.copy(AX).applyQuaternion(q2).applyQuaternion(q1).normalize(); d = R.JointData.revolute(l1, l2, { x:ax.x, y:ax.y, z:ax.z }); const u = P(at).sub(P(A.b0)).normalize(), e = P(at === B.calfL ? B.footL : B.footR).sub(P(at)).normalize(), f = Math.acos(Math.min(1, Math.max(-1, u.dot(e)))); d.limitsEnabled = true; d.limits = [-Math.max(.02, f)-.02, Math.max(.1, 2.35-f)]; } else d = R.JointData.spherical(l1, l2);
      const j = w.createImpulseJoint(d, A.body, C.body, true); j.setContactsEnabled?.(false); this.j.push({ j, A:A.body, C:C.body, lim }); }
    this.tone = 0; this.shock = 0; this.sore = null; this.gy = y; this.gt = 0; this.seed = (Math.abs(x*7.3+z*3.1)%1)*6; this.q = Object.fromEntries(this.pieces.map(p => [p.name, p])); this.down = 0;
  }
  /** keep shoulders, hips and neck within reach: a spring pushes back when the angle to the starting pose gets too wide */
  step(h) {
    this.t += h; if (this.tone > .03 && this.t > this.shock) this.muscles(h); for (const e of this.j) { if (e.lim === 'knee') continue; const a = e.A.rotation(), c = e.C.rotation(); q1.set(-a.x, -a.y, -a.z, a.w); q2.set(c.x, c.y, c.z, c.w); q1.multiply(q2); if (q1.w < 0) { q1.x = -q1.x; q1.y = -q1.y; q1.z = -q1.z; q1.w = -q1.w; } const s = Math.hypot(q1.x, q1.y, q1.z), ang = 2*Math.atan2(s, q1.w); if (ang < e.lim || s < 1e-5) continue; const k = Math.min(1.2, ang-e.lim)*26*h*Math.min(e.C.mass(), 6)*.12; v1.set(q1.x/s, q1.y/s, q1.z/s).applyQuaternion(q2.set(a.x, a.y, a.z, a.w)); e.C.applyTorqueImpulse({ x:-v1.x*k, y:-v1.y*k, z:-v1.z*k }, true); e.A.applyTorqueImpulse({ x:v1.x*k, y:v1.y*k, z:v1.z*k }, true); }
  }
  /** a muscle: turns a limb of the body `par` until it points along (x,y,z). I = what it moves, om = how quickly, max = newton metres */
  pullTo(n, par, x, y, z, I, om, max) {
    const p = this.q[n], b = p.body, r = b.rotation(), l = Math.hypot(x, y, z) || 1; v1.copy(p.dir).applyQuaternion(q1.set(r.x, r.y, r.z, r.w)); x /= l; y /= l; z /= l; let ex = v1.y*z-v1.z*y, ey = v1.z*x-v1.x*z, ez = v1.x*y-v1.y*x; const sn = Math.hypot(ex, ey, ez), a = Math.atan2(sn, v1.x*x+v1.y*y+v1.z*z), k = sn > 1e-4 ? a/sn : 0, w = b.angvel(), W = this.p[par].angvel(), K = I*om*om, D = I*1.7*om; ex = ex*k*K-(w.x-W.x)*D; ey = ey*k*K-(w.y-W.y)*D; ez = ez*k*K-(w.z-W.z)*D;
    const m = Math.hypot(ex, ey, ez), q = (m > max ? max/m : 1)*this.dt; T3.x = ex*q; T3.y = ey*q; T3.z = ez*q; b.applyTorqueImpulse(T3, true); T3.x = -T3.x; T3.y = -T3.y; T3.z = -T3.z; this.p[par].applyTorqueImpulse(T3, true);
  }
  /** the end of a limb in the world (shoulder or hip: end = 0, elbow, hand, knee, foot: end = 1) */
  tip(n, end, out) { const p = this.q[n], t = p.body.translation(), r = p.body.rotation(), L = p.len ||= end !== undefined ? this.long(p) : 0; q1.set(r.x, r.y, r.z, r.w); out.copy(end ? p.e1 : p.e0).applyQuaternion(q1); out.x += t.x; out.y += t.y; out.z += t.z; return out; }
  long(p) { const W = this.W, a = p.b0*7+4; p.e0 = new THREE.Vector3(W[a]-p.c.x, W[a+1]-p.c.y, W[a+2]-p.c.z); const E = { armL:B.foreL, armR:B.foreR, foreL:B.handL, foreR:B.handR, thighL:B.calfL, thighR:B.calfR, calfL:B.footL, calfR:B.footR, chest:B.neck, pelvis:B.spine, head:B.head }[p.name], e = E*7+4; p.e1 = new THREE.Vector3(W[e]-p.c.x, W[e+1]-p.c.y, W[e+2]-p.c.z); return 1; }
  /** what the nerves do while the body falls, and when it lies there */
  muscles(h) {
    this.dt = h; const T = this.tone, C = this.p.chest, P = this.p.pelvis, c = C.translation(), p = P.translation(), v = C.linvel(), t = this.t+this.seed; if ((this.gt -= h) <= 0) { this.gt = .12; const y = this.phys.floor(c.x, c.z, Math.min(c.y, p.y)+.35, 6); this.gy = y === null ? c.y-5 : y; }
    const H = c.y-this.gy, hv = Math.hypot(v.x, v.z), air = v.y < -.5 && H > .34 || H > .62; this.down = air ? 0 : this.down+h; const r = C.rotation(); q2.set(r.x, r.y, r.z, r.w); // chest as it lies: up along the spine, left
    const u = this.up ||= new THREE.Vector3(), L = this.lf ||= new THREE.Vector3(), F = this.fr ||= new THREE.Vector3(), o = this.q.chest.b0*7, I = this.sk.bind; q3.set(this.W[o], this.W[o+1], this.W[o+2], this.W[o+3]).multiply(q1.set(-I[o], -I[o+1], -I[o+2], I[o+3])).premultiply(q2); u.set(0,1,0).applyQuaternion(q3); L.set(1,0,0).applyQuaternion(q3); F.set(0,0,1).applyQuaternion(q3); const w = C.angvel(), W = P.angvel();
    // the back is not a rope
    { const q = Math.min(1, T*1.2)*2.2, a = P.rotation(); q1.set(-a.x, -a.y, -a.z, a.w).premultiply(q2); if (q1.w < 0) { q1.x = -q1.x; q1.y = -q1.y; q1.z = -q1.z; } const k = 70*T, X = -q1.x*2*k-(w.x-W.x)*q, Y = -q1.y*2*k-(w.y-W.y)*q, Z = -q1.z*2*k-(w.z-W.z)*q, m = Math.hypot(X, Y, Z), z = (m > 90*T ? 90*T/m : 1)*h; T3.x = X*z; T3.y = Y*z; T3.z = Z*z; C.applyTorqueImpulse(T3, true); T3.x = -T3.x; T3.y = -T3.y; T3.z = -T3.z; P.applyTorqueImpulse(T3, true); }
    if (air || this.down < .16) {
      const k = hv > .2 ? 1/hv : 0, fx = k ? v.x*k : -F.x*Math.sign(F.y || 1), fz = k ? v.z*k : -F.z*Math.sign(F.y || 1), late = Math.min(1, this.t/.10)*T; // which way it goes
      this.pullTo('head', 'chest', u.x*.8, u.y*.8+.8, u.z*.8, .10, 13, 16*T); if (H > .22) for (let i = 0; i < 2; i++) { const n = i ? 'R' : 'L', m = i ? -1 : 1, S = this.tip('arm'+n, 0, v2), ax = fx*.42+L.x*m*.34, az = fz*.42+L.z*m*.34, down = Math.max(.18, S.y-this.gy); this.pullTo('arm'+n, 'chest', ax, -down, az, .20, 15, 34*late); this.pullTo('fore'+n, 'arm'+n, ax*.8, -down, az*.8, .07, 17, 24*late); }
      const s = (p.x-c.x)*fx+(p.z-c.z)*fz; for (let i = 0; i < 2; i++) { const n = i ? 'R' : 'L', lead = (i === 0) === (this.seed < 3) ? .85 : .10, g = u.y > .3 ? 1 : .35; this.pullTo('thigh'+n, 'pelvis', fx*lead*g-u.x*(1-g), -g-u.y*(1-g), fz*lead*g-u.z*(1-g), 1.0, 7, 60*T); this.pullTo('calf'+n, 'thigh'+n, fx*(lead-.55)*g-u.x*(1-g), -g-u.y*(1-g), fz*(lead-.55)*g-u.z*(1-g), .35, 8, 36*T); } return;
    }
    // on the ground: breath, the hand on the sore place, a knee that comes up, slowly and not all the time
    const a = Math.min(1, (this.down-.16)/.5)*T, face = F.y, b = Math.sin(t*1.9), q = Math.sin(t*.9+1)*.5+.5; this.pullTo('head', 'chest', u.x+F.x*.25+L.x*.5*Math.sin(t*.8), u.y+F.y*.25+.35*q, u.z+F.z*.25+L.z*.5*Math.sin(t*.8), .10, 6, 7*a);
    const sore = this.sore || 'belly', near = this.seed < 3 ? 'L' : 'R', far = near === 'L' ? 'R' : 'L', Q = v3; if (/L$|R$/.test(sore)) this.tip(sore, /^(calf|fore)/.test(sore) ? 0 : 1, Q); else { const t0 = (sore === 'belly' || sore === 'pelvis' ? P : sore === 'head' ? this.p.head : C).translation(), e = sore === 'head' ? .10 : .15; Q.set(t0.x+F.x*e, t0.y+F.y*e, t0.z+F.z*e); }
    const hand = /L$/.test(sore) ? 'R' : /R$/.test(sore) ? 'L' : near, m = hand === 'L' ? 1 : -1, S = this.tip('arm'+hand, 0, v2), dx = Q.x-S.x, dy = Q.y-S.y, dz = Q.z-S.z, d = Math.hypot(dx, dy, dz) || 1, bend = Math.sqrt(Math.max(0, .085-(Math.min(d, .54)/2)**2)); this.pullTo('arm'+hand, 'chest', dx/2+(L.x*m*.7+F.x*.3)*bend*1.4, dy/2+(L.y*m*.7+F.y*.3)*bend*1.4, dz/2+(L.z*m*.7+F.z*.3)*bend*1.4, .16, 7, 16*a); const E = this.tip('fore'+hand, 0, v2); this.pullTo('fore'+hand, 'arm'+hand, Q.x-E.x, Q.y-E.y, Q.z-E.z, .06, 8, 10*a);
    const n = far, z = .35+.45*q; if (face > .1) { this.pullTo('thigh'+n, 'pelvis', -u.x*(1-z*.6)+F.x*z, -u.y+F.y*z+.25*z, -u.z*(1-z*.6)+F.z*z, .8, 4.5, 34*a); this.pullTo('calf'+n, 'thigh'+n, -u.x*.8-F.x*z, -u.y-F.y*z-.2, -u.z*.8-F.z*z, .3, 5, 18*a); } else if (H < .5) { this.pullTo('thigh'+n, 'pelvis', -u.x+L.x*(n === 'L' ? 1 : -1)*z*.7, -u.y, -u.z+L.z*(n === 'L' ? 1 : -1)*z*.7, .8, 4, 26*a); } if (b > .6) { T3.x = F.x*4*h*a; T3.y = Math.abs(F.y)*6*h*a; T3.z = F.z*4*h*a; C.applyImpulse(T3, true); }
  }
  push(x, y, z, at = 'chest') { this.p[at].applyImpulse({ x, y, z }, true); }
  /** bone globals relative to the pelvis position, in the scale of the skeleton (model space without any turn) */
  read(G) {
    const s = this.s, W = this.W, o0 = this.p.pelvis.translation(); this.x = o0.x; this.y = o0.y; this.z = o0.z; let mv = 0;
    for (const p of this.pieces) { const t = p.body.translation(), r = p.body.rotation(), v = p.body.linvel(); if (this.tone < .03 || p.name === 'chest' || p.name === 'pelvis') mv = Math.max(mv, Math.hypot(v.x, v.y, v.z)); q1.set(r.x, r.y, r.z, r.w); for (const b of p.bones) { const o = b*7; v1.set(W[o+4]-p.c.x, W[o+5]-p.c.y, W[o+6]-p.c.z).applyQuaternion(q1); q2.set(W[o], W[o+1], W[o+2], W[o+3]).premultiply(q1); G[o] = q2.x; G[o+1] = q2.y; G[o+2] = q2.z; G[o+3] = q2.w; G[o+4] = (v1.x+t.x-o0.x)/s; G[o+5] = (v1.y+t.y-o0.y)/s; G[o+6] = (v1.z+t.z-o0.z)/s; } } this.speed = mv; return G;
  }
  /** a direction of the world as this piece feels it in its rest pose: x to their left, y up along the body, z to the front */
  local(n, x, y, z, out) { const p = this.pieces.find(q => q.name === n), o = p.b0*7, W = this.W, I = this.sk.bind, r = p.body.rotation(); q1.set(r.x, r.y, r.z, r.w).multiply(q2.set(W[o], W[o+1], W[o+2], W[o+3])).multiply(q3.set(-I[o], -I[o+1], -I[o+2], I[o+3])).invert(); v1.set(x, y, z).applyQuaternion(q1); out[0] = v1.x; out[1] = v1.y; out[2] = v1.z; return out; }
  /** which end of a limb is lower: 'start' (shoulder, hip), 'end' (hand, foot) or '' when it lies flat */
  lower(n) { const p = this.pieces.find(q => q.name === n), r = p.body.rotation(); const y = v1.copy(p.dir).applyQuaternion(q1.set(r.x, r.y, r.z, r.w)).y; return y < -.32 ? 'end' : y > .32 ? 'start' : ''; }
  /** seconds without movement */
  rest(dt) { this.still = this.speed < .22 ? this.still+dt : 0; return this.still; }
  dispose() { for (const p of this.pieces) this.w.removeRigidBody(p.body); this.pieces = []; this.j = []; }
}
/** bone globals (no turn, origin at the pelvis) -> local pose for the animator, for a body standing at yaw 0 of its own frame Q */
/** Who lies with the back or the head against a wall gets up in front of it, not in it: how far the body has to move so that the places L = [dx, dz, ...] seen from the pelvis at x y z are free */
const SHIFT = [0, 0];
export function room(phys, x, y, z, L, r = .22) {
  let sx = 0, sz = 0; for (let n = 0; n < 2; n++) for (let i = 0; i < L.length; i += 2) { const d = Math.hypot(L[i], L[i+1]); if (d < .05) continue; const ux = L[i]/d, uz = L[i+1]/d, q = phys.castN(x+sx, y, z+sz, ux, 0, uz, d+r, GR.rag); if (!q) continue; let nx = q.normal.x, nz = q.normal.z; const l = Math.hypot(nx, nz); if (l < .5) continue; nx /= l; nz /= l; let c = nx*ux+nz*uz; if (c > 0) { nx = -nx; nz = -nz; c = -c; } const k = (d+r-q.timeOfImpact)*-c+.02; sx += nx*k; sz += nz*k; }
  const d = Math.hypot(sx, sz); if (d > .01) { const f = phys.cast(x, y, z, sx/d, 0, sz/d, d+r, GR.rag)-r, k = f < d ? Math.max(0, f)/d : 1; sx *= k; sz *= k; } SHIFT[0] = sx; SHIFT[1] = sz; return SHIFT;
}
/** head, feet and root of a clip that starts lying down (joints S, turned by yaw, size s), seen from its pelvis, for room() */
const PL = [0, 0, 0, 0, 0, 0, 0, 0];
export function places(S, yaw, s = 1) { const c = Math.cos(yaw), t = Math.sin(yaw), w = B.pelvis*7; let i = 0; const put = (x, z) => { PL[i++] = (x*c+z*t)*s; PL[i++] = (-x*t+z*c)*s; }; for (const b of [B.head, B.footL, B.footR]) put(S[b*7+4]-S[w+4], S[b*7+6]-S[w+6]); put(-S[w+4], -S[w+6]); return PL; }
export function toPose(sk, G, Q, out) { const I = q2.copy(Q).invert(), L = new Float32Array(NB*4); for (let b = 0; b < NB; b++) { const o = b*7; q1.set(G[o], G[o+1], G[o+2], G[o+3]).premultiply(I); L[b*4] = q1.x; L[b*4+1] = q1.y; L[b*4+2] = q1.z; L[b*4+3] = q1.w; } for (let b = 0; b < NB; b++) { const k = b*4; if (!b) { out[0] = L[0]; out[1] = L[1]; out[2] = L[2]; out[3] = L[3]; continue; } const p = sk.par[b]*4, ax = -L[p], ay = -L[p+1], az = -L[p+2], aw = L[p+3], x = L[k], y = L[k+1], z = L[k+2], w = L[k+3]; out[k] = aw*x+ax*w+ay*z-az*y; out[k+1] = aw*y-ax*z+ay*w+az*x; out[k+2] = aw*z+ax*y-ay*x+az*w; out[k+3] = aw*w-ax*x-ay*y-az*z; } return out; }
export { NQ };
