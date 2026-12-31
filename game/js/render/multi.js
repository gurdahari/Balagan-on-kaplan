// Many pieces with one draw call. `sight` knows what the camera can see in this frame: the edges of the picture and the houses that stand in front.
// A Pool is geometry of one material that never moves, sorted by place and direction; every pass (picture, sun shadow maps) draws only the pieces it needs.
// Its geometry comes and goes in blocks, one per quarter of the city (world/quarters.js): sorted by a worker, then put() and drop().
import { THREE } from './shared.js';
export const LR = 4;                                                         // rows per pass in the lists of a swarm (swarm.js)
const N = 256, ROWS = 32, Z0 = 3, EDGE = Float32Array.from({ length:ROWS }, (_, i) => Z0*1.16**i), FAR = EDGE[ROWS-1], UP = new Uint8Array(FAR*4+3).fill(ROWS), DN = new Int8Array(FAR*4+3).fill(-1);
for (let i = 0; i < UP.length; i++) { for (let r = ROWS-1; r >= 0; r--) if (EDGE[r] >= i/4) UP[i] = r; for (let r = 0; r < ROWS; r++) if (EDGE[r] <= i/4) DN[i] = r; }
/** What the eye sees. The picture is cut into 256 upright strips; for every strip and distance the height of the skyline made by nearer houses is kept, so
 *  a box is hidden when it stays below that line in all of its strips. Works from the street, from windows and from the air. */
class Sight {
  constructor() { this.P = new Float64Array(24); this.H = new Float32Array(N*ROWS); this.near = new Float32Array(N+1).fill(1e9); this.old = new Float64Array(32); this.M = new THREE.Matrix4(); this.x = this.y = this.z = this.fx = this.fz = 0; this.um = this.k = 1; this.on = false; this.off = false; this.part = new Map(); this.stale = false; }
  /** the houses of one quarter that hide what is behind them; rings run so that a wall which faces the eye goes from left to right */
  put(key, list) {
    const L = list.filter(B => !B.skip && !B.pil && !B.on && B.mh <= .5 && B.h > 2.5), at = B => Math.floor(B.x/64)*4096+Math.floor(B.z/64); L.sort((a, b) => at(a)-at(b)); let n = 0; for (const B of L) n += (B.arc?.core || B.rings[0]).length;
    const V = new Float32Array(n*2), S = new Uint32Array(L.length+1), T = new Float32Array(L.length), C = new Float32Array(L.length*3), Q = []; let v = 0, last = null;
    L.forEach((B, i) => { const R = B.arc?.core || B.rings[0]; let A = 0; for (let k = 0; k < R.length; k++) { const a = R[k], b = R[(k+1)%R.length]; A += a[0]*b[1]-b[0]*a[1]; } S[i] = v/2; for (let k = 0; k < R.length; k++) { const p = R[A > 0 ? R.length-1-k : k]; V[v++] = p[0]; V[v++] = p[1]; } T[i] = B.y0+B.h-.12; C[i*3] = B.x; C[i*3+1] = B.z; C[i*3+2] = Math.hypot(B.bb[2]-B.bb[0], B.bb[3]-B.bb[1])/2;
      const k = at(B); if (!last || last.k !== k) Q.push(last = { k, a:i, b:i, x0:1e9, z0:1e9, x1:-1e9, z1:-1e9 }); last.b = i+1; last.x0 = Math.min(last.x0, B.bb[0]); last.z0 = Math.min(last.z0, B.bb[1]); last.x1 = Math.max(last.x1, B.bb[2]); last.z1 = Math.max(last.z1, B.bb[3]); }); S[L.length] = v/2; this.part.set(key, { V, S, T, C, Q, n:L.length }); this.stale = true;
  }
  drop(key) { if (this.part.delete(key)) this.stale = true; }
  /** all quarters in one table */
  join() {
    this.stale = false; let nv = 0, n = 0; for (const p of this.part.values()) { nv += p.V.length; n += p.n; } const V = this.V = new Float32Array(nv), S = this.S = new Uint32Array(n+1), T = this.T = new Float32Array(n), C = this.C = new Float32Array(n*3), Q = this.Q = []; let v = 0, i = 0;
    for (const p of this.part.values()) { V.set(p.V, v*2); T.set(p.T, i); C.set(p.C, i*3); for (let k = 0; k < p.n; k++) S[i+k] = p.S[k]+v; for (const q of p.Q) Q.push({ ...q, a:q.a+i, b:q.b+i }); v += p.V.length/2; i += p.n; } S[n] = v; this.old[0] = NaN;
  }
  /** new frame or new camera; free when nothing has changed */
  look(cam) {
    if (this.stale) this.join(); const a = cam.matrixWorld.elements, b = cam.projectionMatrix.elements, o = this.old; let same = this.was === this.off; for (let i = 0; i < 16 && same; i++) if (o[i] !== a[i] || o[i+16] !== b[i] && i !== 8 && i !== 9) same = false; if (same) return; for (let i = 0; i < 16; i++) { o[i] = a[i]; o[i+16] = b[i]; } this.was = this.off;
    const m = this.M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements, P = this.P; for (let i = 0; i < 6; i++) { const s = i&1 ? -1 : 1, r = i>>1, q = i*4; for (let j = 0; j < 4; j++) P[q+j] = m[j*4+3]+s*m[j*4+r]; const l = 1/Math.hypot(P[q], P[q+1], P[q+2]); for (let j = 0; j < 4; j++) P[q+j] *= l; }
    this.x = a[12]; this.y = a[13]; this.z = a[14]; const h = Math.hypot(a[8], a[10]), sp = Math.abs(a[9]); this.on = false; if (h < .05 || !this.Q || this.off) return; this.fx = -a[8]/h; this.fz = -a[10]/h; const sx = 1/b[0], sy = 1/b[5]; this.um = Math.min(5, sx/Math.max(.1, h-sp*sy))*1.01; this.k = N/(2*this.um); this.on = true; this.H.fill(-1e9); this.raise();
  }
  /** draws the skyline */
  raise() {
    const { V, S, T, C, Q, H, near, P, x:ex, y:ey, z:ez, fx, fz, um, k } = this;
    for (const q of Q) { const dx = Math.max(q.x0-ex, 0, ex-q.x1), dz = Math.max(q.z0-ez, 0, ez-q.z1); if (dx*dx+dz*dz > FAR*FAR) continue; let out = false; for (let j = 0; j < 8 && !out; j += 4) { const X = P[j], Y = P[j+1], Z = P[j+2]; if (X*(X > 0 ? q.x1 : q.x0)+Z*(Z > 0 ? q.z1 : q.z0)+(Y > 0 ? Y*320 : -Y*20)+P[j+3] < 0) out = true; } if (out) continue;
      for (let i = q.a; i < q.b; i++) { const cx = C[i*3]-ex, cz = C[i*3+1]-ez, R = C[i*3+2], f = cx*fx+cz*fz; if (f < -R || f-R > FAR || R*2*k < f*1.2) continue; const s = S[i], e = S[i+1], top = T[i]-ey; let r0 = N+1, r1 = -1, px = V[e*2-2]-ex, pz = V[e*2-1]-ez, pl = pz*fx-px*fz, pf = px*fx+pz*fz;
        for (let j = s; j < e; j++) { const qx = V[j*2]-ex, qz = V[j*2+1]-ez, ql = qz*fx-qx*fz, qf = qx*fx+qz*fz, al = pl, af = pf; pl = ql; pf = qf; if (al*qf-af*ql >= 0 || af < .3 && qf < .3) continue; let l0 = al, f0 = af, l1 = ql, f1 = qf; if (f0 < .3) { l0 += (l1-l0)*(.3-f0)/(f1-f0); f0 = .3; } else if (f1 < .3) { l1 = l0+(l1-l0)*(.3-f0)/(f1-f0); f1 = .3; }
          const u0 = (l0/f0+um)*k, u1 = (l1/f1+um)*k; if (u1 < 0 || u0 > N || u1-u0 < 1e-6) continue; const a = Math.max(0, Math.ceil(u0-1e-4)), b = Math.min(N, Math.floor(u1+1e-4)), g = (1/f1-1/f0)/(u1-u0); let w = 1/f0+(a-u0)*g; for (let c = a; c <= b; c++, w += g) { const z = 1/w; if (z < near[c]) near[c] = z; } if (a <= b) { if (a < r0) r0 = a; if (b > r1) r1 = b; } }
        for (let c = r0; c < r1; c++) { const a = near[c], b = near[c+1], z = a > b ? a : b; if (z >= FAR) continue; const o = UP[Math.ceil(z*4)]*N+c, t = top > 0 ? top/z : top/(a < b ? a : b); if (t > H[o]) H[o] = t; } for (let c = r0; c <= r1; c++) near[c] = 1e9; } }
    for (let i = N; i < N*ROWS; i++) if (H[i-N] > H[i]) H[i] = H[i-N];
  }
  /** is this box behind houses? */
  hid(x0, y0, z0, x1, y1, z1) {
    if (!this.on) return false; const { fx, fz, H } = this, ax = x0-this.x, bx = x1-this.x, az = z0-this.z, bz = z1-this.z, f0 = ax*fx+az*fz, f1 = bx*fx+az*fz, f2 = bx*fx+bz*fz, f3 = ax*fx+bz*fz, zn = Math.min(f0, f1, f2, f3); if (zn < Z0) return false;
    const u0 = (az*fx-ax*fz)/f0, u1 = (az*fx-bx*fz)/f1, u2 = (bz*fx-bx*fz)/f2, u3 = (bz*fx-ax*fz)/f3, a = Math.max(0, Math.floor((Math.min(u0, u1, u2, u3)+this.um)*this.k)), b = Math.min(N-1, Math.floor((Math.max(u0, u1, u2, u3)+this.um)*this.k)), t = y1-this.y, e = t > 0 ? t/zn : t/Math.max(f0, f1, f2, f3), o = (zn >= FAR ? ROWS-1 : DN[Math.floor(zn*4)])*N; for (let c = a; c <= b; c++) if (H[o+c] < e) return false; return true;
  }
  /** can any of the box b[i..i+5] be seen? */
  box(b, i) { const P = this.P, x0 = b[i], y0 = b[i+1], z0 = b[i+2], x1 = b[i+3], y1 = b[i+4], z1 = b[i+5]; for (let j = 0; j < 24; j += 4) { const X = P[j], Y = P[j+1], Z = P[j+2]; if (X*(X > 0 ? x1 : x0)+Y*(Y > 0 ? y1 : y0)+Z*(Z > 0 ? z1 : z0)+P[j+3] < 0) return false; } return !this.hid(x0, y0, z0, x1, y1, z1); }
  ball(x, y, z, r) { const P = this.P; for (let j = 0; j < 24; j += 4) if (P[j]*x+P[j+1]*y+P[j+2]*z+P[j+3] < -r) return false; return !this.hid(x-r, y-r, z-r, x+r, y+r, z+r); }
}
export const sight = new Sight();
const MAX = 6000, ST = new Int32Array(MAX), CN = new Int32Array(MAX), GAP = 72;   // byte offsets and lengths of the pieces of one call; small holes are drawn over
const CELL = 32, SIDE = 4, BIG = CELL*SIDE, DIR = 20;   // directions: 0..7 walls, 8 roofs, 9 undersides, 10 from every side, 11 only seen from above, 12..19 walls without an inner side of their own
const NX = new Float64Array(16), NZ = new Float64Array(16); for (let i = 0; i < 16; i++) { const a = ((i>>1)+(i&1)-.5)*Math.PI/4; NX[i] = Math.cos(a); NZ[i] = Math.sin(a); }
/** one more piece for the list of this call: first index, number of indices, pieces so far; returns their number. The caller answers with it to pick() */
export function piece(s, c, n) { if (n && s-ST[n-1]-CN[n-1] <= GAP && s >= ST[n-1] || n >= MAX) { CN[n-1] = Math.max(CN[n-1], s+c-ST[n-1]); return n; } ST[n] = s; CN[n] = c; return n+1; }
/** does the box b[i..i+5] touch the square of a sun map? */
export function lies(cam, b, i) { const m = cam.matrixWorldInverse.elements, h = cam.right, A = Math.abs, x = (b[i]+b[i+3])/2, y = (b[i+1]+b[i+4])/2, z = (b[i+2]+b[i+5])/2, u = b[i+3]-x, v = b[i+4]-y, w = b[i+5]-z; return A(m[0]*x+m[4]*y+m[8]*z+m[12]) < h+A(m[0])*u+A(m[4])*v+A(m[8])*w && A(m[1]*x+m[5]*y+m[9]*z+m[13]) < h+A(m[1])*u+A(m[5])*v+A(m[9])*w; }
/** writes a rectangle of a texture in place, through the last slot: the material in use keeps its own */
export function sub(r, t, x, y, w, h, f, ty, a) { const gl = r.getContext(), slot = gl.TEXTURE0+r.capabilities.maxTextures-1; r.state.activeTexture(slot); r.state.bindTexture(gl.TEXTURE_2D, r.properties.get(t).__webglTexture, slot); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage2D(gl.TEXTURE_2D, 0, x, y, w, h, f, ty, a); }
/** hands out stretches of a long row, for example of a buffer on the graphics card */
export class Rack {
  constructor(n) { this.n = n; this.f = [[0, n]]; }
  take(n) { let b = -1; for (let i = 0; i < this.f.length; i++) if (this.f[i][1] >= n && (b < 0 || this.f[i][1] < this.f[b][1])) b = i; if (b < 0) return -1; const q = this.f[b], s = q[0]; q[0] += n; q[1] -= n; if (!q[1]) this.f.splice(b, 1); return s; }
  give(s, n) { if (!n) return; const F = this.f; let i = 0; while (i < F.length && F[i][0] < s) i++; F.splice(i, 0, [s, n]); if (i+1 < F.length && s+n === F[i+1][0]) { F[i][1] += F[i+1][1]; F.splice(i+1, 1); } if (i && F[i-1][0]+F[i-1][1] === s) { F[i-1][1] += F[i][1]; F.splice(i, 1); } }
  grow(n) { const o = this.n; this.n = n; this.give(o, n-o); }
  /** how long the row must be so that n more fit at its end: an eighth longer, or just what is missing */
  room(n) { const e = this.f[this.f.length-1]; return Math.ceil(Math.max(this.n*1.125, this.n-(e && e[0]+e[1] === this.n ? e[1] : 0)+n)); }
}
const GT = new Map([[Float32Array, 5126], [Int8Array, 5120], [Uint8Array, 5121], [Int16Array, 5122], [Uint16Array, 5123]]), SLICE = 1 << 19;
export class Pool {
  /** spec: { name:[Type, size, normalized] }, o.cls: per class { far: metres, sun:[a,b,c] } what the three sun maps take: 0 nothing, 1 faces towards the sun, 2 faces away from it, 3 undersides; nv, ni: room at the start; without them the pool gives all its memory back whenever it is empty */
  constructor(R, name, mat, spec, o = {}) {
    this.r = R.r; this.ctx = R.r.getContext(); this.spec = spec; const cls = this.cls = o.cls || [{ far:1e9, sun:[0,0,0] }]; this.V = new Rack(0); this.I = new Rack(0); this.B = {}; this.blocks = []; this.nc = this.ng = this.nl = 0; this.stale = false; this.back = !!o.back; this.reach = 1; this.bytes = 0;
    const geo = this.geo = new THREE.BufferGeometry(); geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); const m = this.mesh = new THREE.Mesh(geo, mat); m.name = name; m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = cls.some(c => c.sun[0]|c.sun[1]|c.sun[2]); m.receiveShadow = true; m.multi = this; if (o.depth) m.customDepthMaterial = o.depth; if (o.order) m.renderOrder = o.order; this.bare = !o.nv; this.busy = 0; this.size(o.nv || 0, o.ni || 0);
  }
  /** room for nv corners and ni indices on the graphics card; what is there already is copied over */
  size(nv, ni) {
    const gl = this.ctx, S = this.spec, make = (to, bytes, old, n) => { const b = gl.createBuffer(); if (to === gl.ELEMENT_ARRAY_BUFFER) gl.bindVertexArray(null); gl.bindBuffer(to, b); gl.bufferData(to, bytes, gl.STATIC_DRAW); if (old) { gl.bindBuffer(gl.COPY_READ_BUFFER, old); gl.copyBufferSubData(gl.COPY_READ_BUFFER, to, 0, 0, n); gl.bindBuffer(gl.COPY_READ_BUFFER, null); gl.deleteBuffer(old); } return b; };
    if (nv > this.V.n) { for (const k in S) { const [T, s, n] = S[k], w = T.BYTES_PER_ELEMENT; this.B[k] = make(gl.ARRAY_BUFFER, nv*s*w, this.B[k], this.V.n*s*w); this.geo.setAttribute(k, new THREE.GLBufferAttribute(this.B[k], GT.get(T), s, w, nv, !!n)); } this.V.grow(nv); gl.bindBuffer(gl.ARRAY_BUFFER, null); }
    if (ni > this.I.n) { this.X = make(gl.ELEMENT_ARRAY_BUFFER, ni*4, this.X, this.I.n*4); this.geo.setIndex(new THREE.GLBufferAttribute(this.X, gl.UNSIGNED_INT, 1, 4, ni)); this.I.grow(ni); }
    this.r.resetState(); this.bytes = 0; for (const k in S) this.bytes += this.V.n*S[k][1]*S[k][0].BYTES_PER_ELEMENT; this.bytes += this.I.n*4;
  }
  /** sorts geometry into a block, may run in a worker. A: { name:array } as in the spec, I: index, tag: one number per triangle or null: 0 seen from its front, 1 from both sides, 2 only by an eye above it, 3 front, both sides for an eye above it; +4 per class; nk: number of classes */
  static sort(A, I, tag, nk = 1) {
    const P = A.position, nt = I.length/3; let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (let i = 0; i < I.length; i++) { const p = I[i]*3, x = P[p], z = P[p+2]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; } x0 = Math.floor(x0/BIG)*BIG; z0 = Math.floor(z0/BIG)*BIG;
    const W = Math.floor((x1-x0)/BIG)+1, D = Math.floor((z1-z0)/BIG)+1, LN = SIDE*SIDE, NB = DIR*nk, key = new Uint32Array(nt), cnt = new Uint32Array(W*D*NB*LN+1), dir = new Uint8Array(nt), box = new Float32Array(nt*6);
    for (let t = 0; t < nt; t++) {
      const a = I[t*3]*3, b = I[t*3+1]*3, c = I[t*3+2]*3, ax = P[a], ay = P[a+1], az = P[a+2], bx = P[b], by = P[b+1], bz = P[b+2], cx = P[c], cy = P[c+1], cz = P[c+2], ux = bx-ax, uy = by-ay, uz = bz-az, vx = cx-ax, vy = cy-ay, vz = cz-az, nx = uy*vz-uz*vy, ny = uz*vx-ux*vz, nz = ux*vy-uy*vx, l = Math.hypot(nx, ny, nz) || 1, g = tag ? tag[t] : 0, q = g&3, o = t*6;
      const X0 = box[o] = Math.min(ax, bx, cx), Z0 = box[o+2] = Math.min(az, bz, cz), X1 = box[o+3] = Math.max(ax, bx, cx), Z1 = box[o+5] = Math.max(az, bz, cz); box[o+1] = Math.min(ay, by, cy); box[o+4] = Math.max(ay, by, cy);
      const d = q === 1 ? 10 : q === 2 ? 11 : ny > .9995*l ? 8 : ny < -.9995*l ? 9 : Math.abs(ny) > .02*l ? 10 : (Math.round(Math.atan2(nz, nx)*4/Math.PI)&7)+(q === 3 ? 12 : 0), i = Math.floor(((X0+X1)/2-x0)/CELL), j = Math.floor(((Z0+Z1)/2-z0)/CELL); dir[t] = d;
      cnt[key[t] = ((Math.floor(j/SIDE)*W+Math.floor(i/SIDE))*NB+(g>>2)*DIR+d)*LN+(j%SIDE)*SIDE+i%SIDE]++;
    }
    // groups (one square of 32 m, one direction, one class) in the order of the key; their squares; big squares of 128 m
    let ng = 0, nl = 0; const id = new Int32Array(cnt.length), leaf = new Int32Array(W*D*LN).fill(-1); for (let k = 0; k < cnt.length; k++) if (cnt[k]) ng++; const gs = new Uint32Array(ng), gc = new Uint32Array(ng), gl = new Uint32Array(ng), gb = new Uint8Array(ng), gk = new Uint8Array(ng), ga = new Float32Array(ng*2).fill(1e9), cg = [], cl = [], lb = [], cb = []; let g = 0, at = 0, C = -1;
    for (let k = 0; k < cnt.length; k++) { if (!cnt[k]) continue; const c = Math.floor(k/(NB*LN)), b = Math.floor(k/LN)%NB, L = c*LN+k%LN; if (c !== C) { cg.push(g); cl.push(nl); C = c; cb.push(1e9,1e9,1e9,-1e9,-1e9,-1e9); } if (leaf[L] < 0) { leaf[L] = nl++; lb.push(1e9,1e9,1e9,-1e9,-1e9,-1e9); } id[k] = g; gs[g] = at; gc[g] = cnt[k]*3; at += cnt[k]*3; gl[g] = leaf[L]; gb[g] = b%DIR; gk[g] = Math.floor(b/DIR); g++; } const nc = cg.length; cg.push(g); cl.push(nl);
    const LB = Float32Array.from(lb), CB = Float32Array.from(cb), J = new Uint32Array(I.length), pos = gs.slice(), top = new Float32Array(ng).fill(1e9);
    for (let t = 0; t < nt; t++) { const g = id[key[t]], d = dir[t], o = t*6, q = pos[g]; pos[g] += 3; J[q] = I[t*3]; J[q+1] = I[t*3+1]; J[q+2] = I[t*3+2]; const l = gl[g]*6; for (let j = 0; j < 3; j++) { if (box[o+j] < LB[l+j]) LB[l+j] = box[o+j]; if (box[o+j+3] > LB[l+j+3]) LB[l+j+3] = box[o+j+3]; } if (d > 11) top[g] = Math.min(top[g], box[o+4]);
      if (d === 8 || d === 11) ga[g*2] = Math.min(ga[g*2], box[o+1]); else if (d === 9) ga[g*2] = Math.min(ga[g*2], -box[o+4]); else if (d !== 10) { const w = (d > 11 ? d-12 : d)*2; for (let s = 0; s < 2; s++) for (let v = 0; v < 3; v++) { const p = I[t*3+v]*3, m = P[p]*NX[w+s]+P[p+2]*NZ[w+s]; if (m < ga[g*2+s]) ga[g*2+s] = m; } } }
    for (let c = 0; c < nc; c++) for (let l = cl[c]; l < cl[c+1]; l++) for (let j = 0; j < 3; j++) { CB[c*6+j] = Math.min(CB[c*6+j], LB[l*6+j]); CB[c*6+j+3] = Math.max(CB[c*6+j+3], LB[l*6+j+3]); }
    return { A, J, nv:P.length/3, ni:I.length, gs, gc, gl, gb, gk, ga, top, lb:LB, cb:CB, cg:Uint32Array.from(cg), cl:Uint32Array.from(cl) };
  }
  /** one block out of finished meshes: spec = { name:[Type, size, normalized] }; cl(mesh) gives the tag of its triangles */
  static gather(list, spec, cl = null, nk = 1) {
    let nv = 0, ni = 0; for (const m of list) { nv += m.geometry.attributes.position.count; ni += m.geometry.index.count; } if (!ni) return null; const A = {}, I = new Uint32Array(ni), tag = new Uint8Array(ni/3), unit = a => a instanceof Int16Array ? 32767 : a instanceof Int8Array ? 127 : 255; for (const k in spec) A[k] = new spec[k][0](nv*spec[k][1]); let v = 0, i = 0;
    for (const m of list) { const g = m.geometry, n = g.attributes.position.count, X = g.index.array; for (const k in spec) { const a = A[k], [, s, nm] = spec[k], q = g.attributes[k], S = q?.itemSize, b = q?.array, z = nm && b ? unit(a)/(q.normalized ? unit(b) : 1) : 1; if (q && s === S && a.constructor === b.constructor) a.set(b.subarray(0, n*S), v*s); else for (let j = 0; j < n; j++) for (let c = 0; c < s; c++) a[(v+j)*s+c] = q && c < S ? b[j*S+c]*z : k === 'color' ? unit(a) : 0; }
      for (let j = 0; j < X.length; j++) I[i+j] = X[j]+v; tag.fill(cl ? cl(m) : 0, i/3, (i+X.length)/3); v += n; i += X.length; }
    return Pool.sort(A, I, tag, nk);
  }
  /** a class for a block that brings its own ones; the caller switches it with `on`. Its number goes into `gk` of the block */
  add(c) { let i = this.cls.findIndex(c => c.idle); if (i < 0) i = this.cls.push(null)-1; this.cls[i] = c; if (c.sun[0]|c.sun[1]|c.sun[2]) this.mesh.castShadow = true; return i; }
  /** brings a block to the graphics card, a slice at a time, and shows it. Its arrays are let go afterwards, only the tables stay */
  *put(b) {
    const gl = this.ctx; let v0 = this.V.take(b.nv), i0 = this.I.take(b.ni); this.busy++; if (v0 < 0 || i0 < 0) { if (v0 >= 0) this.V.give(v0, b.nv); if (i0 >= 0) this.I.give(i0, b.ni); this.size(v0 < 0 ? this.V.room(b.nv) : this.V.n, i0 < 0 ? this.I.room(b.ni) : this.I.n); v0 = this.V.take(b.nv); i0 = this.I.take(b.ni); }
    const h = { v0, i0, nv:b.nv, ni:b.ni, gs:b.gs, gc:b.gc, gl:b.gl, gb:b.gb, gk:b.gk, ga:b.ga, top:b.top, lb:b.lb, cb:b.cb, cg:b.cg, cl:b.cl }, send = function* (to, buf, a, at) { const w = a.BYTES_PER_ELEMENT, n = SLICE/w; for (let o = 0; o < a.length; o += n) { gl.bindBuffer(to, buf); gl.bufferSubData(to, (at+o)*w, a, o, Math.min(n, a.length-o)); gl.bindBuffer(to, null); yield; } };
    for (const k in this.spec) yield* send(gl.ARRAY_BUFFER, this.B[k], b.A[k], v0*this.spec[k][1]); const J = b.J; for (let i = 0; i < J.length; i++) J[i] += v0; yield; yield* send(gl.COPY_WRITE_BUFFER, this.X, J, i0); b.A = b.J = null; this.blocks.push(h); this.busy--; this.stale = true; return h;
  }
  drop(h) { const i = this.blocks.indexOf(h); if (i < 0) return; this.blocks.splice(i, 1); this.V.give(h.v0, h.nv); this.I.give(h.i0, h.ni); this.stale = true; if (this.bare && !this.blocks.length && !this.busy) { for (const k in this.B) this.ctx.deleteBuffer(this.B[k]); this.ctx.deleteBuffer(this.X); this.B = {}; this.X = null; this.V = new Rack(0); this.I = new Rack(0); this.bytes = 0; } }
  /** leaves a block out for a while, or takes it in again */
  show(h, on) { const i = this.blocks.indexOf(h); if (on === i >= 0) return; if (on) this.blocks.push(h); else this.blocks.splice(i, 1); this.stale = true; }
  /** the tables of all blocks in one, as pick() reads them */
  join() {
    this.stale = false; let ng = 0, nl = 0, nc = 0; for (const h of this.blocks) { ng += h.gs.length; nl += h.lb.length/6; nc += h.cg.length-1; } this.ng = ng; this.nl = nl; this.nc = nc;
    if (!this.gs || this.gs.length < ng) { const n = Math.ceil(ng*1.3); this.gs = new Uint32Array(n); this.gc = new Uint32Array(n); this.gl = new Uint32Array(n); this.gb = new Uint8Array(n); this.gk = new Uint8Array(n); this.ga = new Float32Array(n*2); this.top = new Float32Array(n); } if (!this.lb || this.lb.length < nl*6) { const n = Math.ceil(nl*1.3); this.lb = new Float32Array(n*6); this.see = new Uint8Array(n); } if (!this.cb || this.cb.length < nc*6) { const n = Math.ceil(nc*1.3); this.cb = new Float32Array(n*6); this.cg = new Uint32Array(n+1); this.cl = new Uint32Array(n+1); this.ord = new Uint32Array(n); this.d = new Float32Array(n); }
    let g = 0, l = 0, c = 0; for (const h of this.blocks) { const G = h.gs.length, C = h.cg.length-1; this.gc.set(h.gc, g); this.gb.set(h.gb, g); this.gk.set(h.gk, g); this.ga.set(h.ga, g*2); this.top.set(h.top, g); this.lb.set(h.lb, l*6); this.cb.set(h.cb, c*6); for (let i = 0; i < G; i++) { this.gs[g+i] = h.gs[i]+h.i0; this.gl[g+i] = h.gl[i]+l; } for (let i = 0; i < C; i++) { this.cg[c+i] = h.cg[i]+g; this.cl[c+i] = h.cl[i]+l; } g += G; l += h.lb.length/6; c += C; } if (nc) { this.cg[nc] = ng; this.cl[nc] = nl; } for (let i = 0; i < nc; i++) this.ord[i] = i;
  }
  /** fills the list of pieces for pass k: 0 picture, 1..3 sun maps, -1 everything */
  pick(k, cam) { if (this.stale) this.join(); if (k < 0 && cam.down) return this.below(cam); if (k < 0) { let n = 0; for (const h of this.blocks) n = piece(h.i0, h.ni, n); return n; } return k ? this.sun(k-1, cam) : this.view(cam); }
  /** a sun map: everything that stands in its square and throws a shadow */
  sun(k, cam) {
    const { cls, cb, lb, cg, cl, gs, gc, gl, gb, gk, see, nc } = this; let n = 0, any = 0; for (const c of cls) any |= c.sun[k]; if (!any) return 0; const e = cam.matrixWorld.elements, sx = e[8], sz = e[10];
    for (let c = 0; c < nc; c++) { if (!lies(cam, cb, c*6)) continue; for (let l = cl[c]; l < cl[c+1]; l++) see[l] = lies(cam, lb, l*6) ? 1 : 0;
      for (let g = cg[c]; g < cg[c+1]; g++) { const o = cls[gk[g]], w = o.sun[k]; if (!w || o.on === false || !see[gl[g]]) continue; const b = gb[g]; if (b < 8 || b > 11) { if (w === 3) continue; const q = (b > 11 ? b-12 : b)*2, s = w === 1 ? 1 : -1; if (s*(sx*NX[q]+sz*NZ[q]) <= 0 && s*(sx*NX[q+1]+sz*NZ[q+1]) <= 0) continue; } else if (b === 9 ? w === 1 : b === 10 ? w === 3 : w !== 1) continue; n = piece(gs[g], gc[g], n); } }
    return n;
  }
  /** for a camera with `down` that looks straight down (world/grass.js): everything in its square but the walls */
  below(cam) {
    const { cls, cb, lb, cg, cl, gs, gc, gl, gb, gk, see, nc } = this; let n = 0; for (let c = 0; c < nc; c++) { if (!lies(cam, cb, c*6)) continue; for (let l = cl[c]; l < cl[c+1]; l++) see[l] = lies(cam, lb, l*6) ? 1 : 0; for (let g = cg[c]; g < cg[c+1]; g++) if (see[gl[g]] && cls[gk[g]].on !== false && (gb[g] === 8 || gb[g] === 10 || gb[g] === 11)) n = piece(gs[g], gc[g], n); } return n;
  }
  view(cam) {
    const { cls, cb, lb, cg, cl, gs, gc, gl, gb, gk, ga, top, see, ord, d, nc } = this, s = sight; s.look(cam); const { x, y, z } = s; let n = 0, mf = 0; for (const c of cls) mf = Math.max(mf, c.far*this.reach);
    for (let c = 0; c < nc; c++) { const i = c*6, a = Math.max(cb[i]-x, 0, x-cb[i+3]), b = Math.max(cb[i+2]-z, 0, z-cb[i+5]); d[c] = a*a+b*b; } for (let i = 1; i < nc; i++) { const c = ord[i], v = d[c]; let j = i-1; while (j >= 0 && d[ord[j]] > v) { ord[j+1] = ord[j]; j--; } ord[j+1] = c; }
    for (let o = 0; o < nc; o++) { const c = ord[this.back ? nc-1-o : o]; if (d[c] > mf*mf || !s.box(cb, c*6)) continue; let any = false; for (let l = cl[c]; l < cl[c+1]; l++) if (see[l] = s.box(lb, l*6) ? 1 : 0) any = true; if (!any) continue;
      for (let g = cg[c]; g < cg[c+1]; g++) { const l = gl[g], t = cls[gk[g]]; if (!see[l] || t.on === false) continue; const f = t.far*this.reach; if (f < 5000) { const i = l*6, a = Math.max(lb[i]-x, 0, x-lb[i+3]), b = Math.max(lb[i+2]-z, 0, z-lb[i+5]); if (a*a+b*b > f*f) continue; }
        const b = gb[g]; if (b === 8 || b === 11) { if (y <= ga[g*2]) continue; } else if (b === 9) { if (-y <= ga[g*2]) continue; } else if (b !== 10 && (b < 8 || y <= top[g])) { const q = (b > 11 ? b-12 : b)*2; if (x*NX[q]+z*NZ[q] <= ga[g*2] && x*NX[q+1]+z*NZ[q+1] <= ga[g*2+1]) continue; } n = piece(gs[g], gc[g], n); } }
    return n;
  }
}
/** lets the renderer draw objects that carry a `multi` */
export function multi(R) {
  const r = R.r, gl = r.getContext(); if (/[?&]multi=0/.test(location.search)) { const get = gl.getExtension.bind(gl); gl.getExtension = n => n === 'WEBGL_multi_draw' ? null : get(n); }     // test: a graphics card without it
  const ext = gl.getExtension('WEBGL_multi_draw'), draw = r.renderBufferDirect, info = r.info; R.pieces = 0;
  r.renderBufferDirect = (cam, scene, geo, mat, o, group) => {
    const M = o.multi; if (!M) { draw(cam, scene, geo, mat, o, group); return; } let k = -1; if (cam === R.cam) k = 0; else for (let i = 0; i < R.sun.length; i++) if (R.sun[i].shadow.camera === cam) k = i+1;
    if (M.S) { const S = M.S, p = S.pass(k, cam, R), n = M.n[p]; if (!n) return; geo.drawRange.count = 0; draw(cam, scene, geo, mat, o, group); geo.drawRange.count = Infinity; info.render.calls--; const u = r.properties.get(mat).currentProgram.getUniforms(), a = M.CN[p], b = M.ST[p], c = M.IN[p]; M.at[0] = p*LR; M.at[1] = M.h0[p]; u.setValue(gl, 'uSw', M.at); let t = 0; for (let i = 0; i < n; i++) t += a[i]*c[i]; R.pieces += n;
      if (ext) ext.multiDrawElementsInstancedWEBGL(gl.TRIANGLES, a, 0, gl.UNSIGNED_INT, b, 0, c, 0, n); else for (let i = 0; i < n; i++) { u.setValue(gl, '_gl_DrawID', i); gl.drawElementsInstanced(gl.TRIANGLES, a[i], gl.UNSIGNED_INT, b[i], c[i]); } info.update(t, gl.TRIANGLES, 1); return; }
    const n = M.pick(k, cam); if (!n) return; geo.drawRange.count = 0; draw(cam, scene, geo, mat, o, group); geo.drawRange.count = Infinity; info.render.calls--; r.properties.get(mat).currentProgram.getUniforms().setValue(gl, 'uPass', k); const w = M.w || 4, ty = w === 2 ? gl.UNSIGNED_SHORT : gl.UNSIGNED_INT; let t = 0; for (let i = 0; i < n; i++) { t += CN[i]; ST[i] *= w; } R.pieces += n;
    if (ext) ext.multiDrawElementsWEBGL(gl.TRIANGLES, CN, 0, ty, ST, 0, n); else for (let i = 0; i < n; i++) gl.drawElements(gl.TRIANGLES, CN[i], ty, ST[i]); info.update(t, gl.TRIANGLES, 1);
  };
}
