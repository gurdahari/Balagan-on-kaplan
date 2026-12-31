// Takes a piece out of what never moves: walls, slabs and roofs in the pools (render/multi.js) and the colliders under them.
// The triangles near by are read back from the graphics card (a few frames later, without stopping it), cut along convex pieces; what is left of them goes into one small mesh per pool with the same material, so nobody else has to know that a wall has a hole.
//   const C = new Cut(g, q, slot, tag);  C.pieces = [band(...), box(...)];  yield* C.apply();   (it yields 1 when the graphics card is not ready: come back in the next frame) again after pieces have changed; C.free() puts everything back
//     a piece with `bend(x, y, z) -> [x, y, z]` does not vanish, its corners are moved; with `skin` it takes only the picture, the collider stays. C.more = quads { p:[4 points], c, l } that are added (broken edges)
import { THREE } from '../render/shared.js';
import { piece } from '../render/multi.js';
const FLAT = new Set(['aB', 'aO', 'aLI', 'aL']);   // these are the same on a whole triangle: the last corner says it
/** convex piece: planes [nx, ny, nz, d], inside is n.p <= d; b = its box */
export const convex = (planes, b) => ({ L:planes, b });
/** one more plane for a piece: above the slanted ground y = y0+k*(U-U0) along (ux, uz) */
export function above(c, ux, uz, U0, y0, k) { const l = 1/Math.hypot(1, k); c.L.push([k*ux*l, -l, k*uz*l, (k*U0-y0)*l]); return c; }
/** upright box around (x, z): half length a along (ux, uz), half depth c across it, from y0 to y1 */
export function box(x, z, ux, uz, a, c, y0, y1) { const nx = -uz, nz = ux, u = ux*x+uz*z, n = nx*x+nz*z, X = Math.abs(ux)*a+Math.abs(nx)*c, Z = Math.abs(uz)*a+Math.abs(nz)*c; return convex([[ux,0,uz,u+a], [-ux,0,-uz,a-u], [nx,0,nz,n+c], [-nx,0,-nz,c-n], [0,1,0,y1], [0,-1,0,-y0]], [x-X, y0, z-Z, x+X, y1, z+Z]); }
/** a band of a ragged hole in a wall: o = [x, z] on the wall, (ux, uz) along it, (nx, nz) out of it; between y0 and y1 it reaches from l0..r0 (below) to l1..r1 (above) metres along the wall, from `out` metres before it to `deep` metres behind it */
export function band(o, ux, uz, nx, nz, y0, y1, l0, r0, l1, r1, out, deep) {
  const U = o[0]*ux+o[1]*uz, N = o[0]*nx+o[1]*nz, h = y1-y0, side = (a, b, s) => { const k = (b-a)/h, l = 1/Math.hypot(1, k); return [ux*s*l, -k*s*l, uz*s*l, (U+a-k*y0)*s*l]; }, a = Math.min(l0, l1), b = Math.max(r0, r1), X = [], Z = []; for (const t of [a, b]) for (const d of [out, -deep]) { X.push(o[0]+ux*t+nx*d); Z.push(o[1]+uz*t+nz*d); }
  return convex([side(r0, r1, 1), side(l0, l1, -1), [nx,0,nz,N+out], [-nx,0,-nz,deep-N], [0,1,0,y1], [0,-1,0,-y0]], [Math.min(...X), y0, Math.min(...Z), Math.max(...X), y1, Math.max(...Z)]);
}
const E = 1e-4, meet = (a, b) => a[0] < b[3] && a[3] > b[0] && a[1] < b[4] && a[4] > b[1] && a[2] < b[5] && a[5] > b[2];
/** corners are [x, y, z, u, v], u and v = where in the old triangle. Splits a polygon at a plane into [outside, inside] */
function split(P, q) {
  const D = P.map(p => q[0]*p[0]+q[1]*p[1]+q[2]*p[2]-q[3]); if (D.every(d => d <= E)) return [null, P]; if (D.every(d => d >= -E)) return [P, null]; const O = [], I = []; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i+1)%P.length], da = D[i], db = D[(i+1)%P.length]; if (da >= -E) O.push(a); if (da <= E) I.push(a); if (da > E && db < -E || da < -E && db > E) { const t = da/(da-db), m = a.map((v, k) => v+(b[k]-v)*t); O.push(m); I.push(m); } } return [O.length > 2 ? O : null, I.length > 2 ? I : null];
}
/** what is left of a polygon without the convex pieces C, and in `cut` what was taken out; null when nothing touches it */
export function minus(tri, C, cut) {
  let L = [tri], hit = false; for (const c of C) { const N = []; for (const P of L) { const b = [1e9,1e9,1e9,-1e9,-1e9,-1e9]; for (const p of P) for (let k = 0; k < 3; k++) { if (p[k] < b[k]) b[k] = p[k]; if (p[k] > b[k+3]) b[k+3] = p[k]; } if (b[0] > c.b[3] || b[3] < c.b[0] || b[1] > c.b[4] || b[4] < c.b[1] || b[2] > c.b[5] || b[5] < c.b[2]) { N.push(P); continue; }
    const out = []; let I = P; for (const q of c.L) { const [o, i] = split(I, q); if (o) out.push(o); I = i; if (!I) break; } if (!I) { N.push(P); continue; } hit = true; N.push(...out); cut?.push([I, c]); } L = N; } return hit ? L : null;
}
/** direction of a face, as the pools keep it (-127..127) */
const flat = (a, b, c) => { const u = [b[0]-a[0], b[1]-a[1], b[2]-a[2]], v = [c[0]-a[0], c[1]-a[1], c[2]-a[2]], x = u[1]*v[2]-u[2]*v[1], y = u[2]*v[0]-u[0]*v[2], z = u[0]*v[1]-u[1]*v[0], l = 127/(Math.hypot(x, y, z) || 1); return [x*l, y*l, z*l]; };
/** what is left of the triangles, drawn as far away and into the same shadows as their neighbours: L = [class of the pool, first corner, corners], b = box of the squares they came from */
class Rest {
  constructor(pool, L, n, w, b) { this.pool = pool; this.L = L; this.n = n; this.w = w; this.b = b; }
  pick(k, cam) { if (k < 0) return piece(0, this.n, 0); const { pool, b } = this, e = cam.matrixWorld.elements, x = Math.max(b[0]-e[12], 0, e[12]-b[3]), z = Math.max(b[2]-e[14], 0, e[14]-b[5]), d = Math.sqrt(x*x+z*z)/pool.reach; let n = 0; for (const [c, at, m] of this.L) { const t = pool.cls[c]; if (t.on === false || (k ? !pool.mesh.castShadow || !t.sun[k-1] : d > t.far)) continue; n = piece(at, m, n); } return n; }
}
export class Cut {
  /** q = quarter, slot = place of the house in the textures of the buildings (-1: the ground, with fences and garden walls); tag = name of the colliders that are cut */
  constructor(g, q, slot, tag) { this.g = g; this.q = q; this.slot = slot; this.tag = tag; this.pieces = []; this.runs = []; this.mesh = []; this.more = []; this.solids = new Set(); this.group = new THREE.Group(); this.group.name = 'cut'; g.R.scene.add(this.group); }
  bounds() { const b = [1e9,1e9,1e9,-1e9,-1e9,-1e9]; for (const c of this.pieces) for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], c.b[k]); b[k+3] = Math.max(b[k+3], c.b[k+3]); } return b; }
  /** the blocks this place is made of */
  blocks() { const b = this.g.buildings, o = this.slot < 0 ? this.q.ground : this.q.built, P = this.slot < 0 ? { ground:this.g.ground.pools.ground } : b.pools, L = []; if (o) for (const k in P) if (o[k]) L.push([k, P[k], o[k]]); return L; }
  /** done: the colliders are cut already */
  *apply(done) {
    const g = this.g, B = this.bounds(), job = this.job = (this.job || 0)+1, off = () => this.job !== job || this.dead; if (!done) this.solid(); const L = this.blocks(), T = yield* this.read(L, B); if (off()) return; const made = []; for (let i = 0; i < L.length; i++) if (T[i]) { const [k, pool, h] = L[i]; made.push([k, pool, h, yield* this.trim(k, pool, h, T[i], B)]); yield; if (off()) return; }
    for (const o of this.mesh) this.lose(o); this.mesh = []; this.runs = []; for (const [k, pool, h, r] of made) if (r) { this.write(pool, h, r.runs, 1); this.runs.push([pool, h, r.runs]); if (r.n) this.show(k, pool, r); } this.done = true;
  }
  /** index and corners of all triangles in the squares that touch the box, for every pool. What an earlier hole took out is there again. The graphics card is asked twice: first which triangles, then where their corners are */
  *read(L, B) {
    const gl = L[0]?.[1].ctx, R = []; if (!gl) return R;
    // the browser's quick way back (STREAM_READ) cannot hold index buffers: it warns and takes the slow one
    const copy = (pool, list, src, out, ix) => { const S = gl.createBuffer(), w = out.BYTES_PER_ELEMENT; if (ix) { gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, S); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, null); pool.r.resetState(); } gl.bindBuffer(gl.COPY_WRITE_BUFFER, S); gl.bufferData(gl.COPY_WRITE_BUFFER, out.byteLength, ix ? gl.STREAM_COPY : gl.STREAM_READ); gl.bindBuffer(gl.COPY_READ_BUFFER, src); for (const [from, c, to] of list) gl.copyBufferSubData(gl.COPY_READ_BUFFER, gl.COPY_WRITE_BUFFER, from*w, to*w, c*w); gl.bindBuffer(gl.COPY_WRITE_BUFFER, null); gl.bindBuffer(gl.COPY_READ_BUFFER, null); return [S, out]; };
    const fetch = function* (Q) { const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); for (let i = 0; i < 30 && gl.clientWaitSync(f, 0, 0) === gl.TIMEOUT_EXPIRED; i++) yield 1; gl.deleteSync(f); for (const [S, out] of Q) { gl.bindBuffer(gl.COPY_READ_BUFFER, S); gl.getBufferSubData(gl.COPY_READ_BUFFER, 0, out); gl.bindBuffer(gl.COPY_READ_BUFFER, null); gl.deleteBuffer(S); } };
    let Q = []; L.forEach(([, pool, h], i) => {
      const G = [], box = [1e9,1e9,1e9,-1e9,-1e9,-1e9]; let n = 0; for (let g = 0; g < h.gs.length; g++) { const l = h.gl[g]*6, b = h.lb; if (b[l] > B[3] || b[l+3] < B[0] || b[l+1] > B[4] || b[l+4] < B[1] || b[l+2] > B[5] || b[l+5] < B[2]) continue; G.push([h.gs[g], h.gc[g], n, h.gk[g]]); n += h.gc[g]; for (let k = 0; k < 3; k++) { box[k] = Math.min(box[k], b[l+k]); box[k+3] = Math.max(box[k+3], b[l+k+3]); } } if (!n) return; G.sort((a, b) => a[3]-b[3]);
      const q = copy(pool, G.map(([s, c, o]) => [s+h.i0, c, o]), pool.X, new Uint32Array(n), true); Q.push(q); R[i] = { J:q[1], A:{}, G, v0:0, box }; }); if (!Q.length) return R; yield* fetch(Q); Q = [];
    L.forEach(([, pool, h], i) => { const T = R[i]; if (!T) return; const { J, A, G } = T; for (const [p, H, r] of this.runs) if (H === h) for (const [at, a] of r) for (const [s, c, o] of G) if (at < s+c && at+a.length > s) for (let i = 0; i < a.length; i++) { const k = at+i-s; if (k >= 0 && k < c) J[o+k] = a[i]; }
      let v0 = 1e9, v1 = -1; for (let i = 0; i < J.length; i++) { if (J[i] < v0) v0 = J[i]; if (J[i] > v1) v1 = J[i]; } T.v0 = v0; for (const k in pool.spec) { const [Y, s] = pool.spec[k], q = copy(pool, [[v0*s, (v1-v0+1)*s, 0]], pool.B[k], new Y((v1-v0+1)*s)); A[k] = q[1]; Q.push(q); } }); yield* fetch(Q); return R;
  }
  /** cuts them; answers with the corners of what is left and the places in the index that go dark */
  *trim(k, pool, h, T, B) {
    const { J, A, G, v0 } = T, P = A.position, id = k === 'walls' ? 'aO' : k === 'ground' ? null : 'aLI', S = this.slot+(k === 'walls' ? 0 : 1), names = Object.keys(pool.spec), out = {}, runs = [], bent = [], parts = []; let n = 0; for (const a of names) out[a] = []; const p3 = v => [P[v*3], P[v*3+1], P[v*3+2]];
    // a polygon as a fan; f = moves its corners
    const put = (Q, a, b, e, f) => { let N = null, W = Q; if (f) { W = Q.map(w => { const p = f(w[0], w[1], w[2]); p.push(w[3], w[4]); return p; }); N = flat(W[0], W[1], W[2]); } for (let t = 1; t < W.length-1; t++) for (const w of [W[0], W[t], W[t+1]]) { n++; for (const nm of names) { const sz = pool.spec[nm][1], X = A[nm], F = FLAT.has(nm); for (let j = 0; j < sz; j++) out[nm].push(F ? X[e*sz+j] : nm === 'position' ? w[j] : N && nm === 'normal' && j < 3 ? N[j] : X[a*sz+j]*(1-w[3]-w[4])+X[b*sz+j]*w[3]+X[e*sz+j]*w[4]); } } };
    let step = 0; for (const [s, c, o, cl] of G) { let run = null; if (parts.at(-1)?.[0] !== cl) parts.push([cl, n, 0]); for (let i = 0; i < c; i += 3) { if (++step%2500 === 0) yield; const a = J[o+i]-v0, b = J[o+i+1]-v0, e = J[o+i+2]-v0; if (a === b && b === e || id && A[id][e*2+1] !== S) continue; const pa = p3(a), pb = p3(b), pe = p3(e); let far = false; for (let q = 0; q < 3; q++) if (Math.min(pa[q], pb[q], pe[q]) > B[q+3] || Math.max(pa[q], pb[q], pe[q]) < B[q]) { far = true; break; } if (far || this.skip?.(pa, pb, pe)) continue;
      bent.length = 0; const L = minus([[...pa, 0, 0], [...pb, 1, 0], [...pe, 0, 1]], this.pieces, bent); if (!L) continue; if (run && run[0]+run[1].length === s+i) run[1].push(J[o+i], J[o+i+1], J[o+i+2]); else runs.push(run = [s+i, [J[o+i], J[o+i+1], J[o+i+2]]]); for (const Q of L) put(Q, a, b, e); for (const [Q, c] of bent) if (c.bend) put(Q, a, b, e, c.bend); } }
    if (runs.length && !id) for (const q of this.more) { const N = flat(q.p[0], q.p[1], q.p[2]); for (const i of [0,1,2,0,2,3]) { n++; for (const nm of names) { const sz = pool.spec[nm][1]; for (let j = 0; j < sz; j++) out[nm].push(nm === 'position' ? q.p[i][j] : nm === 'normal' ? j < 3 ? N[j] : 0 : nm === 'color' ? j < 3 ? Math.min(255, q.c[j]*255) : 255 : q.l); } } }
    for (let i = 0; i < parts.length; i++) parts[i][2] = (parts[i+1]?.[1] ?? n)-parts[i][1]; return { out, runs, n, parts:parts.filter(p => p[2]), box:T.box };
  }
  /** on = 1: these triangles vanish (all corners in one place), 0: they are back */
  write(pool, h, runs, on) { const gl = pool.ctx; if (!pool.blocks.includes(h) || !pool.X) return; gl.bindBuffer(gl.COPY_WRITE_BUFFER, pool.X); for (const [at, a] of runs) gl.bufferSubData(gl.COPY_WRITE_BUFFER, (h.i0+at)*4, on ? new Uint32Array(a.length).fill(a[0]) : Uint32Array.from(a)); gl.bindBuffer(gl.COPY_WRITE_BUFFER, null); }
  show(k, pool, r) {
    const geo = new THREE.BufferGeometry(), I = r.n > 65535 ? new Uint32Array(r.n) : new Uint16Array(r.n); for (let i = 0; i < r.n; i++) I[i] = i; for (const nm in r.out) { const [T, s, nm1] = pool.spec[nm], b = new THREE.BufferAttribute(T.from(r.out[nm]), s, !!nm1); geo.setAttribute(nm, b); } geo.setIndex(new THREE.BufferAttribute(I, 1)); geo.computeBoundingSphere();
    const o = new THREE.Mesh(geo, pool.mesh.material); o.name = 'cut '+k; o.multi = new Rest(pool, r.parts, r.n, I.BYTES_PER_ELEMENT, r.box); o.matrixAutoUpdate = false; o.castShadow = pool.mesh.castShadow; o.receiveShadow = true; o.renderOrder = pool.mesh.renderOrder; if (pool.mesh.customDepthMaterial) o.customDepthMaterial = pool.mesh.customDepthMaterial; this.group.add(o); this.mesh.push(o);
  }
  lose(o) { this.group.remove(o); o.geometry.dispose(); }
  // ------------------------------------------------------------------ colliders
  /** the pieces of 64 m of the quarter that touch the box, cut anew from what the quarter brought; several cuts of one quarter share them (q.cuts). Called again when the solid part of the quarter has come back */
  solid() { const q = this.q, L = q.own?.solid; (q.cuts ||= new Set()).add(this); if (!L || !q.solid || !this.pieces.length) return; const B = this.bounds(); q.solid.forEach((s, i) => { if ((s.tag || undefined) !== this.tag) return; if (meet(s.box ||= edge(s.P), B) || this.solids.has(i)) { this.solids.add(i); this.recut(L, i); } }); }
  recut(L, i) {
    const P0 = this.g.phys, O = this.q.solid[i], C = [...this.q.cuts].filter(k => k.solids.has(i) && !k.dead).flatMap(k => k.pieces).filter(c => !c.skin), V = [], J = [], p3 = v => [O.P[v*3], O.P[v*3+1], O.P[v*3+2], 0, 0];
    for (let t = 0; t < O.I.length; t += 3) { const T = [p3(O.I[t]), p3(O.I[t+1]), p3(O.I[t+2])], M = C.length ? minus(T, C) : null; for (const Q of M || [T]) { const o = V.length/3; for (const p of Q) V.push(p[0], p[1], p[2]); for (let k = 1; k < Q.length-1; k++) J.push(o, o+k, o+k+1); } }
    P0.w.removeCollider(L[i], false); const c = L[i] = J.length ? P0.mesh(Float32Array.from(V), Uint32Array.from(J), O) : P0.box(0, -900, 0, .1, .1, .1); c.tag = O.tag; c.box = O.box;
  }
  /** everything is as it was; gone: the quarter has left, nothing there to repair */
  free(gone) { this.dead = true; for (const o of this.mesh) this.lose(o); this.mesh = []; this.g.R.scene.remove(this.group); this.q.cuts?.delete(this); if (gone) return; for (const [pool, h, r] of this.runs) this.write(pool, h, r, 0); this.runs = []; const L = this.q.own?.solid; if (L && this.q.solid) for (const i of this.solids) this.recut(L, i); this.solids.clear(); }
}
const edge = P => { const b = [1e9,1e9,1e9,-1e9,-1e9,-1e9]; for (let i = 0; i < P.length; i++) { const k = i%3; if (P[i] < b[k]) b[k] = P[i]; if (P[i] > b[k+3]) b[k+3] = P[i]; } return b; };
