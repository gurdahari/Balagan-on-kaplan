// Skeletons, motion clips and poses. 23 bones; everybody of one sex shares one skeleton, so a single table of baked frames animates a whole crowd,
// while people close to the camera get their own blended pose (locomotion mix, arm layers, head turning, ragdolls).
import { THREE } from '../render/shared.js';
import { loadPack, clamp, smooth, wrap } from '../core/util.js';
import { plan, make, middle } from './gait.js';
export const B = { root:0, pelvis:1, spine:2, spine1:3, spine2:4, neck:5, head:6, clavL:7, armL:8, foreL:9, handL:10, clavR:11, armR:12, foreR:13, handR:14, thighL:15, calfL:16, footL:17, toeL:18, thighR:19, calfR:20, footR:21, toeR:22 };
export const NB = 23, NQ = NB*4, PN = NQ+3;                      // a pose = 23 local quaternions + pelvis offset in metres
const mask = f => { const m = new Float32Array(NB); for (const k in B) m[B[k]] = f[k] ?? 0; return m; };
export const MASK = {
  upper: mask({ spine:.35, spine1:.7, spine2:1, neck:1, head:1, clavL:1, armL:1, foreL:1, handL:1, clavR:1, armR:1, foreR:1, handR:1 }),
  head:  mask({ spine2:.12, neck:1, head:1 }), arms:  mask({ spine2:.25, clavL:1, armL:1, foreL:1, handL:1, clavR:1, armR:1, foreR:1, handR:1 }),
  armR:  mask({ clavR:1, armR:1, foreR:1, handR:1 }), armL: mask({ clavL:1, armL:1, foreL:1, handL:1 }), full: mask(Object.fromEntries(Object.keys(B).map(k => [k, 1]))),
};
export class Skel {
  constructor(m, parents) {
    this.par = parents; this.scale = m.posScale; this.T = new Float32Array(m.restT.flat()); this.R = new Float32Array(m.restR.flat()); this.g = new Float32Array(NB*7); this.top = m.height;
    this.bind = new Float32Array(NB*7); this.inv = null; this.fk(this.R, [0,0,0]); this.bind.set(this.g);
  }
  /** global transforms (quaternion + position, 7 floats per bone) of a pose; `ex` = extra model-space turns {bone:[x,y,z,w]} */
  fk(q, p, ex, G = this.g) {
    const T = this.T, par = this.par; for (let b = 0; b < NB; b++) {
      const i = b*4, o = b*7, t = b*3; let x = q[i], y = q[i+1], z = q[i+2], w = q[i+3], tx = T[t], ty = T[t+1], tz = T[t+2]; if (b === 1) { tx += p[0]; ty += p[1]; tz += p[2]; }
      if (b) { const a = par[b]*7, ax = G[a], ay = G[a+1], az = G[a+2], aw = G[a+3], ux = 2*(ay*tz-az*ty), uy = 2*(az*tx-ax*tz), uz = 2*(ax*ty-ay*tx); G[o+4] = G[a+4]+tx+aw*ux+ay*uz-az*uy; G[o+5] = G[a+5]+ty+aw*uy+az*ux-ax*uz; G[o+6] = G[a+6]+tz+aw*uz+ax*uy-ay*ux; const nx = aw*x+ax*w+ay*z-az*y, ny = aw*y-ax*z+ay*w+az*x, nz = aw*z+ax*y-ay*x+az*w; w = aw*w-ax*x-ay*y-az*z; x = nx; y = ny; z = nz; } else { G[o+4] = tx; G[o+5] = ty; G[o+6] = tz; }
      const e = ex && ex[b]; if (e) { const [ax, ay, az, aw] = e, nx = aw*x+ax*w+ay*z-az*y, ny = aw*y-ax*z+ay*w+az*x, nz = aw*z+ax*y-ay*x+az*w; w = aw*w-ax*x-ay*y-az*z; x = nx; y = ny; z = nz; }
      G[o] = x; G[o+1] = y; G[o+2] = z; G[o+3] = w;
    } return G;
  }
  /** globals -> what the shader needs: turn and shift relative to the bind pose, 8 floats per bone */
  skin(out, o, G = this.g) { const I = this.bind; for (let b = 0; b < NB; b++, o += 8) { const k = b*7, x = G[k], y = G[k+1], z = G[k+2], w = G[k+3], a = -I[k], c = -I[k+1], d = -I[k+2], e = I[k+3], X = w*a+x*e+y*d-z*c, Y = w*c-x*d+y*e+z*a, Z = w*d+x*c-y*a+z*e, W = w*e-x*a-y*c-z*d, px = I[k+4], py = I[k+5], pz = I[k+6], ux = 2*(Y*pz-Z*py), uy = 2*(Z*px-X*pz), uz = 2*(X*py-Y*px); out[o] = X; out[o+1] = Y; out[o+2] = Z; out[o+3] = W; out[o+4] = G[k+4]-(px+W*ux+Y*uz-Z*uy); out[o+5] = G[k+5]-(py+W*uy+Z*ux-X*uz); out[o+6] = G[k+6]-(pz+W*uz+X*uy-Y*ux); out[o+7] = 0; } }
}
/** rotations come as the three smaller numbers of each quaternion (15 bits; the lowest bits of the first two words tell which one is missing), without the root -> 23 whole quaternions a frame */
const unpack = A => {
  const n = A.length/(NB-1)/3, R = new Int16Array(n*NQ), K = 32767*Math.SQRT1_2/16383; for (let f = 0, a = 0, o = 0; f < n; f++) { R[o+3] = 32767; o += 4; for (let b = 1; b < NB; b++, a += 3, o += 4) { const m = A[a]&1|(A[a+1]&1)<<1; let s = 32767*32767; for (let i = 0, k = 0; i < 4; i++) if (i !== m) { const v = ((A[a+k++]>>1)-16384)*K; s -= v*v; R[o+i] = Math.round(v); } R[o+m] = Math.round(Math.sqrt(Math.max(0, s))); } } return R;
};
const Q0 = new Float32Array(NQ), O8 = new Float32Array(NB*8);
export const FRAMES_PER_ROW = 22, TW = FRAMES_PER_ROW*NB*2;    // layout of the frame table: 2 texels per bone
const SPARE = 2200;                                              // frames kept free for packs that come later (Clips.more)
export class Clips {
  static async load(hero, some) { const p = await loadPack('assets/chars/clips.pack.json'); return new Clips(p, hero, some); }
  /** m, f = meta records with the rest pose of a man and a woman */
  constructor(p, m, f) {
    const M = p.meta; this.R = unpack(p.buf.rot3); this.P = p.buf.pos; this.skel = { m:new Skel(m, M.parents), f:new Skel(f, M.parents) }; this.by = {}; this.list = M.clips; const R = this.R;
    for (const c of M.clips) this.own(c);
    const g = { m:m.grip, f:f.grip }; this.grip = (s, j) => g[s][j ? 'R' : 'L'].axis; const n = this.P.length/3, N = (this.room = plan(this, n))+SPARE, R1 = new Int16Array(N*NQ), P1 = new Int16Array(N*3); R1.set(R); P1.set(this.P); this.R = R1; this.P = P1; // room for the motions that grow here
    this.bake();
  }
  /** one motion of a pack: its length, its body, no jumps of sign between two frames */
  own(c) {
    const R = this.R; c.dur = (c.frames-1)/c.fps; c.sk = c.sex === 'f' ? this.skel.f : this.skel.m; (this.by[c.name] ||= {})[c.sex] = c; for (let i = c.start+1; i < c.start+c.frames; i++) for (let b = 0; b < NB; b++) { const k = (i*NB+b)*4, j = k-NQ; if (R[k]*R[j]+R[k+1]*R[j+1]+R[k+2]*R[j+2]+R[k+3]*R[j+3] < 0) for (let n = 0; n < 4; n++) R[k+n] = Math.max(-32767, -R[k+n]); }
  }
  /** a further pack of motions, fetched when its place comes near (the beach): it goes into the spare frames, each clip reaches the graphics card when it is asked for; false = no room */
  more(p) { const at = this.room, n = p.buf.pos.length/3; if (at+n > this.P.length/3) return false; this.R.set(unpack(p.buf.rot3), at*NQ); this.P.set(p.buf.pos, at*3); this.room += n; for (const c of p.meta.clips) { c.start += at; c.late = true; this.own(c); } return true; }
  get(name, sex) { const e = this.by[name], c = e ? e[sex] || e.a || e.m || e.f : null; if (c && (c.row || c.late) && !c.ready) this.grow(c); return c; }
  has(name) { return !!this.by[name]; }
  /** table of all frames for the vertex shader + facts per clip: foot phase, hip height, lowest point */
  bake() {
    const n = this.P.length/3, W = TW, H = Math.ceil(n/FRAMES_PER_ROW), D = this.D = new Uint16Array(W*H*4); for (const c of this.list) if (!c.row) this.write(c);
    const t = this.tex = new THREE.DataTexture(D, W, H, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; t.onUpdate = () => { this.up = true; };
  }
  write(c) {
    const D = this.D, q = Q0, out = O8, h = THREE.DataUtils.toHalfFloat, s = c.sk.scale/1000; let best = -9; for (let i = 0; i < c.frames; i++) { const f = c.start+i; for (let k = 0; k < NQ; k++) q[k] = this.R[f*NQ+k]/32767; const G = c.sk.fk(q, [this.P[f*3]*s, this.P[f*3+1]*s, this.P[f*3+2]*s]); if (!i) c.hip = [G[11], G[12], G[13]]; const lf = G[B.footL*7+6]-G[B.footR*7+6]; if (i < c.frames-1 && lf > best) { best = lf; c.ph = i/(c.frames-1); } c.sk.skin(out, 0); let o = ((f/FRAMES_PER_ROW|0)*TW+(f%FRAMES_PER_ROW)*NB*2)*4; for (let k = 0; k < NB*8; k++) D[o+k] = h(out[k]); }
  }
  /** a motion that grows out of another one is made when somebody asks for it for the first time (a few milliseconds); only its part of the table goes to the graphics card */
  grow(c) {
    c.ready = true; if (c.row) { if (c.base.row && !c.base.ready) this.grow(c.base); make(this, c); } this.write(c); if (!this.up) return; const F = FRAMES_PER_ROW, w = NB*8; for (let f = c.start, e = c.start+c.frames; f < e;) { const m = Math.min(e, (Math.floor(f/F)+1)*F); this.tex.addUpdateRange(((f/F|0)*TW+(f%F)*NB*2)*4, (m-f)*w); f = m; } this.tex.needsUpdate = true;
  }
  /** local pose of a clip at time t (seconds) */
  sample(c, t, out) {
    const n = c.frames-1; let f = t*c.fps; if (c.loop) { f %= n; if (f < 0) f += n; } else f = clamp(f, 0, n); const i = Math.min(f|0, n), k = f-i, j = i < n ? NQ : 0, a = (c.start+i)*NQ, R = this.R, s0 = (1-k)/32767, s1 = k/32767; for (let q = 0; q < NQ; q++) out[q] = R[a+q]*s0+R[a+q+j]*s1; const p = (c.start+i)*3, e = i < n ? 3 : 0, s = c.sk.scale/1000, P = this.P; out[NQ] = (P[p]*(1-k)+P[p+e]*k)*s; out[NQ+1] = (P[p+1]*(1-k)+P[p+1+e]*k)*s; out[NQ+2] = (P[p+2]*(1-k)+P[p+2+e]*k)*s; return out;
  }
  /** p = pairs of steps; a motion may hold several (cyc) before it repeats */
  phase(c, p, out) { return this.sample(c, ((p/(c.cyc || 1)+c.ph)%1)*c.dur, out); }
}
/** a := a*(1-w) + b*w, optionally with a weight per bone */
/** somebody on the ground (G = world rotations and places of the bones): how far the front of the chest looks up, 1 = on the back, -1 = on the belly */
export function chestUp(sk, G) { const i = B.spine2*7, b = sk.bind, x = G[i], y = G[i+1], z = G[i+2], w = G[i+3], X = -b[i], Y = -b[i+1], Z = -b[i+2], W = b[i+3]; return 2*((w*Y-x*Z+y*W+z*X)*(w*Z+x*Y-y*X+z*W)-(w*W-x*X-y*Y-z*Z)*(w*X+x*W+y*Z-z*Y)); }
/** the clip that brings somebody back to the feet from the way he lies */
export const upClip = (sk, G, weak) => chestUp(sk, G) < -.2 ? 'get_up_belly' : weak ? 'get_up_hurt' : 'get_up';
export function mix(a, b, w, m) { if (w <= 0) return a; for (let i = 0; i < NB; i++) { const k = i*4, v = m ? w*m[i] : w; if (v <= 0) continue; const s = a[k]*b[k]+a[k+1]*b[k+1]+a[k+2]*b[k+2]+a[k+3]*b[k+3] < 0 ? -v : v, u = 1-v; a[k] = a[k]*u+b[k]*s; a[k+1] = a[k+1]*u+b[k+1]*s; a[k+2] = a[k+2]*u+b[k+2]*s; a[k+3] = a[k+3]*u+b[k+3]*s; } const v = m ? w*m[1] : w; for (let k = NQ; k < PN; k++) a[k] += (b[k]-a[k])*v; return a; }
export function unit(a) { for (let k = 0; k < NQ; k += 4) { const l = 1/(Math.hypot(a[k], a[k+1], a[k+2], a[k+3]) || 1); a[k] *= l; a[k+1] *= l; a[k+2] *= l; a[k+3] *= l; } return a; }
const T1 = new Float32Array(PN), T2 = new Float32Array(PN), T3 = new Float32Array(PN), Q1 = new Float32Array(4), OFF = [0,0,0], X = Array.from({ length:NB }, () => [0,0,0,1]), BACK = [B.spine, B.spine1, B.spine2];
const mul = (o, ax, ay, az, aw, x, y, z, w) => { o[0] = aw*x+ax*w+ay*z-az*y; o[1] = aw*y-ax*z+ay*w+az*x; o[2] = aw*z+ax*y-ay*x+az*w; o[3] = aw*w-ax*x-ay*y-az*z; };
const turnYX = (o, y, x) => { const a = Math.sin(y/2), b = Math.cos(y/2), c = Math.sin(x/2), d = Math.cos(x/2); o[0] = b*c; o[1] = a*d; o[2] = -a*c; o[3] = b*d; };       // first down (x), then to the left (y)
/** direction of the chest in model space, from the local turns of a pose */
const chest = (q, o) => { o[0] = q[0]; o[1] = q[1]; o[2] = q[2]; o[3] = q[3]; for (let b = 1; b <= B.spine2; b++) mul(o, o[0], o[1], o[2], o[3], q[b*4], q[b*4+1], q[b*4+2], q[b*4+3]); };
const nlerp = (a, b, t) => { const s = a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3] < 0 && t < 1 ? -t : t, u = 1-t; let l = 0; for (let i = 0; i < 4; i++) { a[i] = a[i]*u+b[i]*s; l += a[i]*a[i]; } l = 1/(Math.sqrt(l) || 1); for (let i = 0; i < 4; i++) a[i] *= l; };
const LOCO = { idle:'idle_neutral_1', walk:'walk_neutral_1', run:'run_neutral_1', sprint:'run_fast' };
/** which hand of a clip has something to do and must stay where the clip has it */
const hands = c => { const o = c.row, p = [].concat(c.prop || [], c.props || []).map(q => q.bone), h = o ? hands(c.base) : [0,0]; return [0,1].map(j => h[j] || o?.arms || o?.hands?.[j] || p.includes(j ? 'handR' : 'handL') ? 1 : 0); };
/** a motion in which both feet stay where they are (talks, listens, waits; no dance, no step): found out once per clip */
const stands = (L, c) => c.stands ??= !(c.speed > .05) && !c.move && !c.path && !c.turn && !c.side && (() => { const P = [], n = 12, k = c.sk.bind; for (let i = 0; i < n; i++) { L.sample(c, c.dur*(i+.5)/n, T3); const G = c.sk.fk(T3, [T3[NQ], T3[NQ+1], T3[NQ+2]]); if (G[B.pelvis*7+5] < k[B.pelvis*7+5]*.86) return false; for (const [, , f] of FEET) { const o = f*7; if (G[o+5] > k[o+5]+.035) return false; (P[f] ||= []).push([G[o+4], G[o+6]]); } } return FEET.every(([, , f]) => P[f].every(q => Math.hypot(q[0]-P[f][0][0], q[1]-P[f][0][1]) < .035)); })();
export const FEET = [[B.thighL, B.calfL, B.footL, B.toeL], [B.thighR, B.calfR, B.footR, B.toeR]], ARMS = [[B.armL, B.foreL, B.handL, B.handL], [B.armR, B.foreR, B.handR, B.handR]], V = [0,0,0], W = [0,0,0], spinY = (G, o, s, c) => { const x = G[o], y = G[o+1], z = G[o+2], w = G[o+3]; G[o] = c*x+s*z; G[o+1] = c*y+s*w; G[o+2] = c*z-s*x; G[o+3] = c*w-s*y; };
/** turns a bone (world rotation at G[o]) by the shortest way from direction a to direction b */
const lead = (G, o, a, b) => { let x = a[1]*b[2]-a[2]*b[1], y = a[2]*b[0]-a[0]*b[2], z = a[0]*b[1]-a[1]*b[0], w = Math.hypot(a[0], a[1], a[2])*Math.hypot(b[0], b[1], b[2])+a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; const l = 1/(Math.hypot(x, y, z, w) || 1); x *= l; y *= l; z *= l; w *= l; const X = G[o], Y = G[o+1], Z = G[o+2], U = G[o+3]; G[o] = w*X+x*U+y*Z-z*Y; G[o+1] = w*Y-x*Z+y*U+z*X; G[o+2] = w*Z+x*Y-y*X+z*U; G[o+3] = w*U-x*X-y*Y-z*Z; };
/** brings a foot of the finished pose to (x, y, z), turned by f round the vertical, the toes down by d; the knee goes along */
function leg(G, [th, kn, an, to], x, y, z, f, d) {
  const h = th*7, k = kn*7, a = an*7, t = to*7, hx = G[h+4], hy = G[h+5], hz = G[h+6], ax = G[k+4]-hx, ay = G[k+5]-hy, az = G[k+6]-hz, bx = G[a+4]-G[k+4], by = G[a+5]-G[k+5], bz = G[a+6]-G[k+6], l1 = Math.hypot(ax, ay, az), l2 = Math.hypot(bx, by, bz); let ux = x-hx, uy = y-hy, uz = z-hz; const D = Math.hypot(ux, uy, uz) || 1, e = Math.min(D, l1+l2-.0015); ux /= D; uy /= D; uz /= D;
  const g = f*.6, cg = Math.cos(g), sg = Math.sin(g); let px = ax*cg+az*sg, py = ay, pz = -ax*sg+az*cg; const w = px*ux+py*uy+pz*uz; px -= ux*w; py -= uy*w; pz -= uz*w; let l = Math.hypot(px, py, pz); if (l < .004) { px = Math.sin(g); py = 0; pz = cg; l = 1; } const q = (l1*l1-l2*l2+e*e)/(2*e), n = Math.sqrt(Math.max(0, l1*l1-q*q))/l;
  const X = hx+ux*q+px*n, Y = hy+uy*q+py*n, Z = hz+uz*q+pz*n, s2 = Math.sin(g/2), c2 = Math.cos(g/2); spinY(G, h, s2, c2); V[0] = ax*cg+az*sg; V[1] = ay; V[2] = -ax*sg+az*cg; W[0] = X-hx; W[1] = Y-hy; W[2] = Z-hz; lead(G, h, V, W); spinY(G, k, s2, c2); V[0] = bx*cg+bz*sg; V[1] = by; V[2] = -bx*sg+bz*cg; const tx = hx+ux*e, ty = hy+uy*e, tz = hz+uz*e; W[0] = tx-X; W[1] = ty-Y; W[2] = tz-Z; lead(G, k, V, W); G[k+4] = X; G[k+5] = Y; G[k+6] = Z;
  const cf = Math.cos(f), sf = Math.sin(f); let ox = G[t+4]-G[a+4], oy = G[t+5]-G[a+5], oz = G[t+6]-G[a+6]; const vx = ox*cf+oz*sf, vz = -ox*sf+oz*cf; spinY(G, a, Math.sin(f/2), Math.cos(f/2)); spinY(G, t, Math.sin(f/2), Math.cos(f/2)); if (d) { V[0] = vx; V[1] = oy; V[2] = vz; const r = Math.hypot(vx, vz) || 1, cd = Math.cos(d), sd = Math.sin(d); W[0] = vx*cd; W[1] = oy-r*sd; W[2] = vz*cd; lead(G, a, V, W); ox = W[0]; oy = W[1]; oz = W[2]; } else { ox = vx; oz = vz; } G[a+4] = tx; G[a+5] = ty; G[a+6] = tz; G[t+4] = tx+ox; G[t+5] = ty+oy; G[t+6] = tz+oz;
}
/** one individually animated person */
export class Animator {
  constructor(lib, sex, loco) { this.lib = lib; this.sex = sex; this.sk = lib.skel[sex]; this.pose = new Float32Array(PN); this.from = new Float32Array(PN); this.fade = 1; this.ft = .22; this.mode = 'loco'; this.clip = null; this.t = Math.random()*4; this.rate = 1; this.p = Math.random(); this.v = 0; this.layers = []; this.ex = new Array(NB).fill(null); this.sight = [0,0,0]; this.lq = new Float32Array(4); this.lw = 0; this.yawL = 0; this.pitchL = 0; this.lean = [0,0]; this.setLoco(loco); this.G = new Float32Array(NB*7); this.done = false; this.yd = null; this.w = 0; this.X = this.Z = 0; this.S = 1; this.dt = 0; this.still = false; this.feet = null; this.pw = 0; this.nudge = null; }
  setLoco(o) { this.L = {}; for (const k in LOCO) this.L[k] = this.lib.get(o?.[k] || LOCO[k], this.sex) || this.lib.get(LOCO[k], this.sex); }
  cut(t = .22) { this.from.set(this.pose); this.fade = this.fresh === undefined ? 1 : 0; this.ft = t; }
  /** full-body clip; returns its length in seconds */
  play(name, o = {}) { const c = this.lib.get(name, this.sex); if (!c) return 0; if (this.mode === 'clip' && this.clip === c && !o.restart) return c.dur; this.cut(o.fade ?? .2); this.mode = 'clip'; this.clip = c; this.t = o.at || 0; this.rate = o.rate || 1; this.done = false; this.next = o.next; this.hold = o.hold; return c.dur/this.rate; }
  /** back to walking and standing */
  loco(fade = .25) { if (this.mode === 'loco') return; this.cut(fade); this.mode = 'loco'; this.clip = null; }
  /** arm or upper-body clip on top of the rest, later slots above earlier ones; name null = fade out. Another clip in the same slot fades in over the old one.
   *  level: the chest keeps the direction it has in the clip, whatever hips and legs do, turned by `sight` = [to the left, down, to the right side] in radians: a gun stays on its target */
  layer(slot, name, o = {}) {
    const A = this.layers, i = A.findIndex(x => x.slot === slot), l = A[i]; if (!name) { if (l) l.to = 0; return 0; } const c = this.lib.get(name, this.sex); if (!c) return 0; if (l && l.c === c && !o.restart) { l.to = o.w ?? 1; return c.dur; }
    const n = { slot, c, t:o.at || 0, w:0, to:o.w ?? 1, m:MASK[o.mask || 'upper'], in:o.fade || .16, rate:o.rate || 1, once:o.once ?? !c.loop, level:!!o.level, nx:null }; if (l) { l.slot = ''; l.nx = n; l.to = l.w; A.splice(i+1, 0, n); } else A.push(n); return c.dur/n.rate;
  }
  /** place, direction and size of the body, once a frame before update. Returns the direction to draw: who stands turns no faster than his feet can follow, everybody else at once */
  stand(x, z, yaw, s, dt) {
    const y = this.yd ?? yaw, e = wrap(yaw-y), far = Math.hypot(x-this.X, z-this.Z) > .4*dt+.002; this.still = dt > 0 && dt < .2 && !far && !this.bal?.on && (this.mode === 'loco' ? this.v < .16 : this.mode === 'clip' && stands(this.lib, this.clip)); const m = Math.min(2.7, 1.2+1.6*Math.abs(e))*dt;
    this.yd = this.still && Math.abs(e) > m ? y+Math.sign(e)*m : yaw; this.w = dt > 0 ? wrap(this.yd-y)/dt : 0; this.X = x; this.Z = z; this.S = s; this.dt = dt; return this.yd;
  }
  /** who stands keeps both feet on their spot. If the body turns, is pushed or takes another stance, the feet follow with a step, one after the other */
  plant(G) {
    const dt = this.dt, on = this.still; this.dt = 0; this.pw = clamp(this.pw+(on ? 8 : -7)*dt, 0, 1); if (!this.pw) { this.feet = null; return; } const F = this.feet ||= [{ t:-1 }, { t:-1 }], c = Math.cos(this.yd), s = Math.sin(this.yd), S = this.S; let step = 0, worst = 1, who = null;
    for (let j = 0; j < 2; j++) { const f = F[j], o = FEET[j][2]*7, lx = f.lx = G[o+4], lz = f.lz = G[o+6], x = G[o], y = G[o+1], z = G[o+2], w = G[o+3], h = f.a = this.yd+Math.atan2(2*(x*y-w*z), 2*(y*z+w*x)), X = this.X+(lx*c+lz*s)*S, Z = this.Z+(lz*c-lx*s)*S; if (f.t < 0) { f.x = X; f.z = Z; f.h = h; f.t = 1; } if (f.t < 1) step = 1; else { const k = Math.hypot(X-f.x, Z-f.z)/.05+Math.abs(wrap(h-f.h))/.27; if (k > worst) { worst = k; who = f; } } }
    if (!step && who && on) { who.t = 0; who.x0 = who.x; who.z0 = who.z; who.h0 = who.h; who.up = clamp(worst*.022, .022, .055); }
    for (let j = 0; j < 2; j++) {
      const f = F[j]; let up = 0, d = 0; if (f.t < 1) { f.t = Math.min(1, f.t+dt/.27); const k = clamp(this.w*.24, -.55, .55), a = this.yd+k, u = f.t*f.t*(3-2*f.t), ca = Math.cos(a), sa = Math.sin(a); f.x = f.x0+(this.X+(f.lx*ca+f.lz*sa)*S-f.x0)*u; f.z = f.z0+(this.Z+(f.lz*ca-f.lx*sa)*S-f.z0)*u; f.h = f.h0+wrap(f.a+k-f.h0)*u; up = Math.sin(Math.PI*f.t)*f.up; d = Math.sin(Math.PI*Math.min(1, f.t*1.5))*f.up*5; }
      const X = (f.x-this.X)/S, Z = (f.z-this.Z)/S, x = X*c-Z*s-f.lx, z = X*s+Z*c-f.lz, h = wrap(f.h-f.a); if (Math.abs(x)+Math.abs(z)+Math.abs(h)*.1+up > 5e-4) leg(G, FEET[j], f.lx+x*this.pw, G[FEET[j][2]*7+5]+up*this.pw, f.lz+z*this.pw, h*this.pw, d*this.pw);
    }
  }
  update(dt) {
    const L = this.lib, P = this.pose; this.t += dt*this.rate;
    if (this.mode === 'loco') {
      const v = this.v, S = this.L, a = S.walk, b = S.run, c = S.sprint; let A, Bc = null, w = 0, str; const len = x => x.speed*x.dur/(x.cyc || 1);
      if (v < a.speed) { A = a; str = len(a)*clamp(v/a.speed, .55, 1); } else if (v < b.speed) { A = a; Bc = b; w = smooth(a.speed*1.12, b.speed*.92, v); str = len(a)*(1-w)+len(b)*w; } else { A = b; Bc = c; w = smooth(b.speed*1.04, c.speed*.97, v); str = len(b)*(1-w)+len(c)*w; }
      this.p = (this.p+dt*Math.max(v, .1)/str) % 12; const k = smooth(.04, .62, v); if (k < 1) L.sample(S.idle, this.t, P); if (k > 0) { const D = k < 1 ? T1 : P; L.phase(A, this.p, D); if (Bc && w > 0) mix(D, L.phase(Bc, this.p, T2), w); if (k < 1) mix(P, T1, k); }
      if (this.me) this.own(P, A, k);
    } else if (this.mode === 'clip') { const c = this.clip; L.sample(c, this.t, P); if (!c.loop && this.t >= c.dur && !this.done) { this.done = true; if (this.next) { const n = this.next; this.next = null; if (n === 'loco') { unit(P); this.loco(.25); } else { unit(P); this.play(n, { fade:.25 }); } } } }
    const A = this.layers; this.lw = 0; for (let i = 0; i < A.length; i++) {
      const l = A[i]; l.t += dt*l.rate; if (l.nx && (l.nx.w >= l.nx.to || !A.includes(l.nx))) { l.nx = null; l.to = 0; } if (l.once && !l.nx && l.t > l.c.dur-l.in) l.to = 0; l.w += clamp(l.to-l.w, -dt/l.in, dt/l.in); if (l.w <= 0 && l.to <= 0) { A.splice(i--, 1); continue; }
      const w = l.w*l.w*(3-2*l.w), k = w*l.m[B.spine2]; mix(P, L.sample(l.c, l.t, T3), w, l.m); if (!l.level) { this.lw *= 1-k; continue; } chest(T3, Q1); const v = 1-(1-this.lw)*(1-w); nlerp(this.lq, Q1, this.lw ? w/v : 1); this.lw = v;
    }
    if (this.fade < 1) { this.fade = Math.min(1, this.fade+dt/this.ft); const f = this.fade; mix(P, this.from, 1-f*f*(3-2*f)); } unit(P); this.fresh = 1;
  }
  /** the small differences of one person (ways.js, manner): arms swing more or less around the middle of the walk A, back, head and shoulders are held a little differently */
  own(P, A, k) {
    const c = k < .5 ? this.L.idle : A, H = c.busy ||= hands(c), M = middle(this.lib, A), E = this.me; if (k > 0) for (let j = 0; j < 2; j++) { if (H[j]) continue; const u = 1+(E.arm[j]-1)*k; for (let b = B.armL+j*4; b < B.handL+j*4; b++) { const i = b*4, s = P[i]*M[i]+P[i+1]*M[i+1]+P[i+2]*M[i+2]+P[i+3]*M[i+3] < 0 ? u-1 : 1-u; for (let n = i; n < i+4; n++) P[n] = P[n]*u+M[n]*s; } }
    for (const [b, q] of E) { if (b > 6 && H[b < 11 ? 0 : 1]) continue; const i = b*4, x = P[i], y = P[i+1], z = P[i+2], w = P[i+3], a = q[0], c = q[1], d = q[2], e = q[3]; P[i] = e*x+a*w+c*z-d*y; P[i+1] = e*y-a*z+c*w+d*x; P[i+2] = e*z+a*y-c*x+d*w; P[i+3] = e*w-a*x-c*y-d*z; }
  }
  /** turn head and chest towards a direction relative to the body (radians) */
  gaze(yaw, pitch, dt) { const k = 1-Math.exp(-7*dt); this.yawL += (clamp(yaw, -1.25, 1.25)-this.yawL)*k; this.pitchL += (clamp(pitch, -.6, .7)-this.pitchL)*k; }
  /** globals of the final pose (model space, metres) */
  solve() {
    const E = this.ex.fill(null), q = this.pose, lw = this.lw, y = this.yawL*(1-lw), p = this.pitchL*(1-lw), l = this.lean; OFF[0] = q[NQ]; OFF[1] = q[NQ+1]; OFF[2] = q[NQ+2];
    if (Math.abs(y)+Math.abs(p) > .004) { turnYX(E[B.spine2] = X[B.spine2], y*.22, p*.1); turnYX(E[B.neck] = X[B.neck], y*.28, p*.3); turnYX(E[B.head] = X[B.head], y*.42, p*.5); }
    if (l[0] || l[1]) { const a = l[0]/2, c = l[1]/2, e = E[B.pelvis] = X[B.pelvis]; e[0] = Math.sin(a); e[1] = 0; e[2] = Math.sin(c); e[3] = Math.cos(a)*Math.cos(c); }
    if (lw > .002) { // what is missing between the chest as it is and the chest of the clip goes in equal parts to the three joints of the back
      const G = this.sk.fk(q, OFF, E, this.G), o = B.spine2*7, S = this.sight; turnYX(Q1, S[0], S[1]); const c = Math.sin(S[2]/2), d = Math.cos(S[2]/2); mul(Q1, Q1[0]*d+Q1[1]*c, Q1[1]*d-Q1[0]*c, Q1[2]*d+Q1[3]*c, Q1[3]*d-Q1[2]*c, this.lq[0], this.lq[1], this.lq[2], this.lq[3]);
      mul(Q1, Q1[0], Q1[1], Q1[2], Q1[3], -G[o], -G[o+1], -G[o+2], G[o+3]); const g = Q1[3] < 0 ? -1 : 1, h = Math.acos(Math.min(1, Q1[3]*g)), n = Math.sin(h), k = n < 1e-5 ? 0 : Math.sin(h*lw/3)/n*g, w = Math.cos(h*lw/3);
      for (const b of BACK) { const e = X[b], f = E[b]; if (f) mul(e, Q1[0]*k, Q1[1]*k, Q1[2]*k, w, f[0], f[1], f[2], f[3]); else { e[0] = Q1[0]*k; e[1] = Q1[1]*k; e[2] = Q1[2]*k; e[3] = w; E[b] = e; } }
    }
    const G = this.sk.fk(q, OFF, E, this.G); if (this.dt && (this.still || this.pw)) this.plant(G); const n = this.nudge; if (n && n[3] > .01) { const A = ARMS[n[0]], o = A[2]*7, k = n[3]; leg(G, A, G[o+4]+n[1]*k, G[o+5]+n[2]*k, G[o+6], 0, 0); } return G;
  }
}
