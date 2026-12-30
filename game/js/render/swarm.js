// Many copies of many things with few draw calls: one call per material, whatever the number of kinds, levels and copies. Every pass (picture, sun maps)
// gets a list of its own: only the copies that can be seen there (`sight`), each in the level that its distance asks for. Matrix and data of the copies lie in a texture.
import { THREE } from './shared.js';
import { Rack, sight, LR } from './multi.js';
const DW = 1024, LW = 2048, HEAD = 512, PASS = 5, CELL = 64;
const ROOM = LW*LR-HEAD, tI = new Int32Array(ROOM), tL = new Uint16Array(ROOM), LEV = 640, cnt = new Int32Array(LEV), base = new Int32Array(LEV), pos = new Int32Array(LEV);
/** a material like `mat` for the copies: attributes of a copy (S.at) and its matrix come out of the texture */
function member(mat, S) {
  const m = mat.clone(), key = mat.customProgramCacheKey(), o = S.o; m.defines = { ...mat.defines, USE_INSTANCING:'' }; m.extensions = { multiDraw:true }; m.customProgramCacheKey = () => key+'|swarm '+S.name;
  m.onBeforeCompile = (sh, r) => {
    mat.onBeforeCompile(sh, r); Object.assign(sh.uniforms, S.u); let v = sh.vertexShader, decl = '', get = ''; for (const k in S.at) { const [t, i] = S.at[k]; v = v.replace(new RegExp('attribute\\s+'+t+'\\s+'+k+'\\s*;', 'g'), ''); decl += t+' '+k+'; '; get += k+'=swT('+i+'); '; }
    if (o.nrm) v = v.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n'+o.nrm); if (o.pos) v = v.replace('#include <begin_vertex>', '#include <begin_vertex>\n'+o.pos); if (o.fix) v = o.fix(v);
    sh.vertexShader = v.replace('void main() {', `
#ifndef GL_ANGLE_multi_draw
uniform int _gl_DrawID;
#define gl_DrawID _gl_DrawID
#endif
uniform highp sampler2D uSD; uniform highp usampler2D uSL; uniform ivec2 uSw; mat4 swM; ivec2 swQ; int swP; ${decl}
#define instanceMatrix swM
vec4 swT(int i){ return texelFetch(uSD,swQ+ivec2(i,0),0); } ${o.vs || ''}
void swGet(){ int h=int(texelFetch(uSL,ivec2(uSw.y+gl_DrawID,uSw.x),0).r), i=(h&0xffff)+gl_InstanceID; swP=h>>16; int s=int(texelFetch(uSL,ivec2(i&${LW-1},uSw.x+(i>>${Math.log2(LW)})),0).r); swQ=ivec2((s&${S.per-1})<<${S.sh},s>>${Math.log2(S.per)});
 vec4 a=swT(0), b=swT(1), c=swT(2); swM=mat4(a.x,b.x,c.x,0.,a.y,b.y,c.y,0.,a.z,b.z,c.z,0.,a.w,b.w,c.w,1.); ${get} ${o.main || ''} }
void main() { swGet();`);
  };
  return m;
}
/** several geometries in one, all with the attributes of the first; 8 bit values are filled up to 4 bytes (not colours: three takes a fourth value for opacity) */
function join(L) {
  const g = new THREE.BufferGeometry(); let nv = 0, ni = 0; for (const q of L) { nv += q.attributes.position.count; ni += q.index.count; } const I = new Uint32Array(ni), A0 = L[0].attributes;
  for (const k in A0) { const a = A0[k]; if (a.isInstancedBufferAttribute) continue; const T = a.array.constructor, s = T.BYTES_PER_ELEMENT === 1 && k !== 'color' ? 4 : a.itemSize, D = new T(nv*s); let v = 0; for (const q of L) { const b = q.attributes[k], n = q.attributes.position.count; if (b) { const S = b.itemSize, B = b.array, z = T === B.constructor || !a.normalized ? 1 : (T === Int8Array ? 127 : 255)/(b.normalized ? B.constructor === Int8Array ? 127 : 255 : 1); for (let i = 0; i < n; i++) for (let c = 0; c < S && c < s; c++) D[(v+i)*s+c] = B[i*S+c]*z; } v += n; } g.setAttribute(k, new THREE.BufferAttribute(D, s, a.normalized)); }
  let v = 0, i = 0; for (const q of L) { const B = q.index.array; for (let j = 0; j < B.length; j++) I[i+j] = B[j]+v; v += q.attributes.position.count; i += B.length; } g.setIndex(new THREE.BufferAttribute(I, 1)); return g;
}
/** one material of a swarm = one mesh */
class Layer {
  constructor(S, mat, o) { this.S = S; this.mat = mat; this.list = []; this.ni = 0; this.rg = []; this.n = new Int32Array(PASS); this.h0 = new Int32Array(PASS); this.at = new Int32Array(2); this.ST = []; this.CN = []; this.IN = []; for (let p = 0; p < PASS; p++) { this.ST.push(new Int32Array(HEAD)); this.CN.push(new Int32Array(HEAD)); this.IN.push(new Int32Array(HEAD)); }
    const m = this.mesh = new THREE.Mesh(o.geo || new THREE.BufferGeometry(), member(mat, S)); m.multi = this; m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = false; m.receiveShadow = o.recv ?? true; m.renderOrder = o.order || 0; m.name = o.name || S.name; m.customDepthMaterial = o.depth ? member(o.depth, S) : S.depth ||= member(new THREE.MeshDepthMaterial(), S); S.group.add(m); }
  /** takes a geometry in, returns [first index, number] */
  push(g) { const r = [this.ni, g.index.count]; this.list.push(g); this.ni += r[1]; this.fresh = true; return r; }
}
export class Swarm {
  /** o.tx: texels per copy (4 or 8; 0..2 = matrix), o.dyn: room for copies that are written anew in every frame, o.at: { attribute:[type, texel] }, o.err: levels are chosen by their error in metres,
   *  o.scale(R, cam): factor on all distances (o.err: metres of distance per metre of error), GLSL: o.vs declarations, o.main after the data is there, o.nrm, o.pos after three's own normal and position */
  constructor(group, name, o) {
    this.group = group; this.name = name; this.o = o; this.sh = Math.log2(o.tx); this.per = DW >> this.sh; this.at = o.at || {}; this.err = !!o.err; this.layers = []; this.r = []; this.h = []; this.k0 = []; this.kn = []; this.km = []; this.s0 = []; this.sn = []; this.lf = []; this.le = []; this.lc = []; this.lw = []; this.cells = new Map(); this.C = []; this.own = []; this.rack = null; this.stale = false;
    this.dyn = Math.ceil((o.dyn || 0)/this.per)*this.per; this.m = 0; this.cap = 0; this.key = new Float64Array(PASS).fill(-1); this.used = new Int32Array(PASS); this.lo = 1e9; this.hi = -1; this.old = true; this.ex = this.ey = this.ez = 0; this.kd = 1; this.sl = null;
    const L = this.list = new Uint32Array(LW*LR*PASS), t = new THREE.DataTexture(L, LW, LR*PASS, THREE.RedIntegerFormat, THREE.UnsignedIntType); t.needsUpdate = true; this.u = { uSD:{ value:null }, uSL:{ value:t }, ...(o.uniforms || {}) }; this.size(o.cap || 1024); this.rack = new Rack(this.cap-this.dyn);
  }
  size(cap) { cap = Math.ceil(cap/this.per)*this.per; const o = this, g = (a, T, s) => { const b = new T(cap*s); if (a) b.set(a); return b; }; this.D = g(o.D, Float32Array, this.o.tx*4); for (const k of ['X', 'Y', 'Z']) this[k] = g(o[k], Float32Array, 1); this.K = g(o.K, Uint16Array, 1); this.ON = g(o.ON, Uint8Array, 1); this.cap = cap; this.u.uSD.value?.dispose(); const t = this.u.uSD.value = new THREE.DataTexture(this.D, DW, cap/this.per, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; this.lo = 1e9; this.hi = -1; this.dirt = new Uint8Array(cap/this.per); }
  layer(mat, o = {}) { let y = this.layers.find(q => q.mat === mat); if (!y) { this.layers.push(y = new Layer(this, mat, o)); this.old = true; } return y; }
  /** a new kind: radius, height of its centre, levels [{ far (or err), cast, wide: how broad its shadow is, parts:[[layer, first, number, part]] }], nearest first; max: metres after which it is never drawn;
   *  sun: levels of its own for the sun maps, finest first (o.err only: the coarsest whose error a texel hides is taken) */
  kind(r, h, levels, max = 1e9, sun = null) {
    const q = this.r.length; this.r.push(r); this.h.push(h); this.k0.push(this.lf.length); this.kn.push(levels.length); this.km.push(max*max); this.s0.push(sun ? this.lf.length+levels.length : this.lf.length); this.sn.push((sun || levels).length); (sun ? [...levels, ...sun] : levels).forEach((L, i) => { const l = this.lf.length; this.lf.push(this.err ? (levels[i+1]?.err ?? 1e9)**2 : L.far*L.far); this.le.push(L.err || 0); this.lc.push(L.cast ? 1 : 0); this.lw.push(L.wide ?? 1e9); for (const [y, s, n, part = 0, cast = 1] of L.parts) (y.rg[l] ||= []).push(s, n, part, cast); if (L.cast) for (const [y, , , , c = 1] of L.parts) if (c) y.mesh.castShadow = true; }); this.old = true; return q;
  }
  /** room for n standing copies side by side, returns the number of the first; free() gives it back */
  room(n) { let i = this.rack.take(n); while (i < 0) { this.size(Math.max(this.cap*1.5, this.cap+n)); this.rack.grow(this.cap-this.dyn); i = this.rack.take(n); } return i+this.dyn; }
  free(i0, n) { const S = new Set(); for (let i = i0; i < i0+n; i++) { const c = this.own[i]; if (c) S.add(c); this.own[i] = null; this.ON[i] = 0; } for (const c of S) { c.i = c.i.filter(i => this.own[i] === c); c.old = true; if (!c.i.length) { this.cells.delete(c.k); this.C.splice(this.C.indexOf(c), 1); } } this.rack.give(i0-this.dyn, n); this.stale = true; }
  /** a standing copy; the caller writes its data to D[i*tx*4...] and calls touch(i) */
  add(q, x, y, z, i = this.room(1)) { this.ON[i] = 1; this.K[i] = q; this.X[i] = x; this.Y[i] = y+this.h[q]; this.Z[i] = z; const k = Math.floor(x/CELL)*4096+Math.floor(z/CELL); let c = this.cells.get(k); if (!c) { this.cells.set(k, c = { k, i:[], b:new Float32Array([1e9,1e9,1e9,-1e9,-1e9,-1e9]), far:0, old:true }); this.C.push(c); } c.i.push(i); c.old = true; this.own[i] = c; this.grow(c, i); this.stale = true; return i; }
  grow(c, i) { const b = c.b, r = this.r[this.K[i]], x = this.X[i], y = this.Y[i], z = this.Z[i]; if (x-r < b[0]) b[0] = x-r; if (y-r < b[1]) b[1] = y-r; if (z-r < b[2]) b[2] = z-r; if (x+r > b[3]) b[3] = x+r; if (y+r > b[4]) b[4] = y+r; if (z+r > b[5]) b[5] = z+r; }
  /** a standing copy at a new place (it stays in its square, the square grows) */
  move(i, x, y, z) { this.X[i] = x; this.Y[i] = y+this.h[this.K[i]]; this.Z[i] = z; if (this.own[i]) this.grow(this.own[i], i); }
  touch(i) { const r = Math.floor(i/this.per); this.dirt[r] = 1; if (r < this.lo) this.lo = r; if (r > this.hi) this.hi = r; }
  /** copies of this frame only: begin(), then next() for each; returns the number of the copy or -1 */
  begin() { this.m = 0; }
  next(q, x, y, z) { if (this.m >= this.dyn) return -1; const i = this.m++; this.K[i] = q; this.X[i] = x; this.Y[i] = y+this.h[q]; this.Z[i] = z; return i; }
  /** once per frame before anything is drawn: when kinds or copies are new, the tables and buffers are made anew */
  update() {
    if (this.old) this.tables(); if (!this.stale) return; this.stale = false; const far = i => Math.min(this.end[this.K[i]], this.km[this.K[i]]); for (const c of this.C) if (c.old) { c.i.sort((a, b) => far(b)-far(a) || a-b); c.a = Int32Array.from(c.i); c.old = false; }
  }
  tables() {
    this.old = false; this.stale = true; for (const c of this.C) c.old = true; const n = this.lf.length, rank = []; for (let q = 0; q < this.k0.length; q++) { for (let j = 0; j < this.kn[q]; j++) rank[this.k0[q]+j] = j; for (let j = 0; j < this.sn[q]; j++) rank[this.s0[q]+j] = j; } this.order = Uint16Array.from([...Array(n).keys()].sort((a, b) => rank[a]-rank[b] || a-b)); const F = (a, T = Float32Array) => T.from(a); this.fr = F(this.r); this.f0 = F(this.k0, Int32Array); this.fn = F(this.kn, Int32Array); this.fm = F(this.km); this.ff = F(this.lf); this.fc = F(this.lc, Uint8Array); this.fw = F(this.lw); this.fe = F(this.le); this.end = Float32Array.from(this.k0, (k, q) => this.lf[k+this.kn[q]-1]); this.sl = null;
    for (const y of this.layers) if (y.fresh) { y.fresh = false; y.mesh.geometry.dispose(); y.mesh.geometry = join(y.list); }
  }
  /** level of copy i for the eye; -1: too far */
  level(i) { const q = this.K[i], x = this.X[i]-this.ex, y = this.Y[i]-this.ey, z = this.Z[i]-this.ez, d = x*x+y*y+z*z; if (d > this.fm[q]) return -1; const e = d*this.kd, f = this.ff; let l = this.f0[q]; const n = l+this.fn[q]; while (l < n && e >= f[l]) l++; return l < n ? l : -1; }
  /** makes the list of pass k (0 picture, 1..3 sun maps, -1 any other camera) once per frame */
  pass(k, cam, R) {
    const p = k < 0 ? 4 : k; if (k >= 0 && this.key[p] === R.tick) return p; this.key[p] = R.tick; if (!this.order) return p; const e = (k < 0 ? cam : R.cam).matrixWorld.elements, s = this.o.scale(R, k < 0 ? cam : R.cam); this.ex = e[12]; this.ey = e[13]; this.ez = e[14]; this.kd = 1/(s*s); cnt.fill(0); this.lay(p, k > 0 ? this.sun(k-1, cam, R) : this.view(k, cam), k > 0); this.send(R, p); return p;
  }
  view(k, cam) {
    const { ex, ez, kd, end, fm, fr, K, X, Y, Z, ON, C } = this, see = k === 0, s = sight; if (see) s.look(cam); let n = 0;
    for (let j = 0; j < C.length; j++) { const c = C[j], b = c.b, x = Math.max(b[0]-ex, 0, ex-b[3]), z = Math.max(b[2]-ez, 0, ez-b[5]), d = x*x+z*z, A = c.a; if (!A) continue; const e = d*kd, q0 = K[A[0]]; if (d > fm[q0] || e > end[q0] || see && !s.box(b, 0)) continue; for (let o = 0; o < A.length; o++) { const i = A[o], q = K[i]; if (d > fm[q] || e > end[q]) break; if (!ON[i]) continue; const l = this.level(i); if (l < 0 || see && !s.ball(X[i], Y[i], Z[i], fr[q]) || n === ROOM) continue; tI[n] = i; tL[n++] = l; cnt[l]++; } }
    for (let i = 0; i < this.m; i++) { const l = this.level(i); if (l < 0 || see && !s.ball(X[i], Y[i], Z[i], fr[K[i]]) || n === ROOM) continue; tI[n] = i; tL[n++] = l; cnt[l]++; } return n;
  }
  /** a sun map: what stands in its square; in the wider maps only things that are broad enough to leave a mark there */
  sun(k, cam, R) {
    const { ON, C, fc, f0, fe } = this, m = cam.matrixWorldInverse.elements, h = cam.right, t = 2*h/R.sun[k].shadow.mapSize.x*.6, A = Math.abs; let n = 0; if (this.err) { const S = this.sl ||= [null, null, null]; if (S[k]?.t !== t) { const a = S[k] = new Int32Array(f0.length); a.t = t; for (let q = 0; q < a.length; q++) { a[q] = -1; for (let l = this.s0[q]; l < this.s0[q]+this.sn[q]; l++) if (fc[l] && (fe[l] <= t || a[q] < 0)) a[q] = l; } } }
    for (let j = 0; j < C.length; j++) { const b = C[j].b, x = (b[0]+b[3])/2, y = (b[1]+b[4])/2, z = (b[2]+b[5])/2, u = b[3]-x, v = b[4]-y, w = b[5]-z; if (A(m[0]*x+m[4]*y+m[8]*z+m[12]) > h+A(m[0])*u+A(m[4])*v+A(m[8])*w || A(m[1]*x+m[5]*y+m[9]*z+m[13]) > h+A(m[1])*u+A(m[5])*v+A(m[9])*w) continue; const I = C[j].a; if (I) for (let o = 0; o < I.length; o++) if (ON[I[o]]) n = this.sunOne(I[o], k, m, h, t, n); }
    for (let i = 0; i < this.m; i++) n = this.sunOne(i, k, m, h, t, n); return n;
  }
  sunOne(i, k, m, h, t, n) { const x = this.X[i], y = this.Y[i], z = this.Z[i], q = this.K[i], r = h+this.fr[q]; let a = m[0]*x+m[4]*y+m[8]*z+m[12]; if (a > r || a < -r) return n; a = m[1]*x+m[5]*y+m[9]*z+m[13]; if (a > r || a < -r) return n; const l = this.err ? this.sl[k][q] : this.level(i); if (l < 0 || !this.fc[l] || k && this.fw[l] < t || n === ROOM) return n; tI[n] = i; tL[n] = l; cnt[l]++; return n+1; }
  /** sorts the copies by level and writes the draws of all layers */
  lay(p, n, sun) {
    const L = this.list, o0 = p*LW*LR, O = this.order; let at = HEAD, h = 0; for (let j = 0; j < O.length; j++) { const l = O[j]; base[l] = pos[l] = at; at += cnt[l]; } for (let j = 0; j < n; j++) L[o0+pos[tL[j]]++] = tI[j];
    for (let a = 0; a < this.layers.length; a++) { const y = this.layers[a], S = y.ST[p], N = y.CN[p], I = y.IN[p]; let c = 0; y.h0[p] = h; if (!sun || y.mesh.castShadow) for (let j = 0; j < O.length; j++) { const l = O[j], m = cnt[l], G = m ? y.rg[l] : null; if (G) for (let g = 0; g < G.length && h+c < HEAD; g += 4) { if (sun && !G[g+3]) continue; S[c] = G[g]*4; N[c] = G[g+1]; I[c] = m; L[o0+h+c] = base[l]|G[g+2]<<16; c++; } } y.n[p] = c; h += c; } this.used[p] = Math.ceil(at/LW);
  }
  /** what is new goes to the graphics card */
  send(R, p) {
    const r = R.r, gl = r.getContext(), d = this.u.uSD.value, l = this.u.uSL.value, P = r.properties; if (!P.get(l).__webglTexture) r.initTexture(l); if (P.get(d).__version !== d.version) { r.initTexture(d); this.lo = 1e9; this.hi = -1; this.dirt.fill(0); }
    const T = P.get(d).__webglTexture; if (this.m && this.sent !== R.tick) { this.sent = R.tick; this.sub(r, gl, T, 0, Math.ceil(this.m/this.per), DW, gl.RGBA, gl.FLOAT, this.D, 4); } if (this.hi >= this.lo) { for (let a = this.lo; a <= this.hi; a++) if (this.dirt[a]) { let b = a; while (this.dirt[b]) this.dirt[b++] = 0; this.sub(r, gl, T, a, b-a, DW, gl.RGBA, gl.FLOAT, this.D, 4); a = b; } this.lo = 1e9; this.hi = -1; } this.sub(r, gl, P.get(l).__webglTexture, p*LR, this.used[p], LW, gl.RED_INTEGER, gl.UNSIGNED_INT, this.list, 1);
  }
  sub(r, gl, t, y, h, w, f, ty, a, s) { const slot = gl.TEXTURE0+r.capabilities.maxTextures-1; r.state.activeTexture(slot); r.state.bindTexture(gl.TEXTURE_2D, t, slot); /* the last slot: the material in use keeps its own; active first, because bindTexture does nothing when the slot holds this texture already */ gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, w, h, f, ty, a, y*w*s); }
}
