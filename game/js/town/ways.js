// The pavements as tables of numbers: every stretch in both directions, the lanes on it that are free of trees, tables and walls, and the shortest way from everywhere to a goal.
import { clamp } from '../core/util.js';
const PAVED = new Set([2,3,4,8,12,34,35]), GREEN = new Set([5,6,7]), NL = 9, STEP = .4, DONE = 1 << 15, ALL = (1 << NL)-1;
export const laneAt = k => (k-4)*STEP;                                       // metres to the right of the middle of the stretch
export class Ways {
  constructor(g) {
    this.g = g; const N = g.graph.pn, n = this.n = N.length; let m = 0; for (const p of N) m += p.e.length; this.m = m;
    this.X = new Float32Array(n); this.Z = new Float32Array(n); this.Y = new Float32Array(n).fill(NaN); this.o = new Int32Array(n+1); this.a = new Int32Array(m); this.b = new Int32Array(m); this.rev = new Int32Array(m).fill(-1); this.len = new Float32Array(m); this.dx = new Float32Array(m); this.dz = new Float32Array(m); this.t = new Uint8Array(m); this.s = new Int16Array(m); this.src = new Array(m); this.lane = new Uint16Array(m); this.wait = new Uint8Array(n); this.part = new Int32Array(n).fill(-1);
    const at = new Map(); let h = 0; for (let i = 0; i < n; i++) { this.o[i] = h; this.X[i] = N[i].x; this.Z[i] = N[i].z; for (const e of N[i].e) { const q = N[e.to], dx = q.x-N[i].x, dz = q.z-N[i].z, l = Math.hypot(dx, dz) || .01; this.a[h] = i; this.b[h] = e.to; this.len[h] = l; this.dx[h] = dx/l; this.dz[h] = dz/l; this.t[h] = e.t; this.s[h] = e.s; this.src[h] = e; const k = e.to*65536+i, r = at.get(k); if (r !== undefined) { this.rev[h] = r; this.rev[r] = h; at.delete(k); } else at.set(i*65536+e.to, h); h++; } } this.o[n] = h;
    // connected parts: nobody is sent to an island
    const Q = new Int32Array(n), size = []; for (let i = 0; i < n; i++) { if (this.part[i] >= 0) continue; const c = size.length; let q = 0, e = 0; Q[e++] = i; this.part[i] = c; while (q < e) { const u = Q[q++]; for (let k = this.o[u]; k < this.o[u+1]; k++) { const v = this.b[k]; if (this.part[v] < 0) { this.part[v] = c; Q[e++] = v; } } } size.push(e); } this.main = size.indexOf(Math.max(...size)); this.size = size;
    this.H = new Float32Array(4096); this.I = new Int32Array(4096); this.hn = 0; this.D = new Float32Array(n); this.jobs = [];
  }
  /** height of the pavement at a node */
  y(n) { let y = this.Y[n]; if (y === y) return y; const g = this.g, x = this.X[n], z = this.Z[n], l = g.graph.levelAt(x, z); return this.Y[n] = g.city.T(x, z)+.14+(l > .4 ? l : 0); }
  /** nearest node of the big net within r metres, or -1 */
  near(x, z, r = 60, main = true) { const G = this.g.graph, k = Math.ceil(r/32), a = Math.floor(x/32), b = Math.floor(z/32); let best = -1, bd = r*r; for (let i = a-k; i <= a+k; i++) for (let j = b-k; j <= b+k; j++) { const L = G.pcell.get(i*8192+j); if (L) for (const n of L) { if (main && this.part[n] !== this.main) continue; const dx = this.X[n]-x, dz = this.Z[n]-z, d = dx*dx+dz*dz; if (d < bd) { bd = d; best = n; } } } return best; }
  // ------------------------------------------------------------------ free lanes
  clear() { this.lane.fill(0); }
  /** nine lanes from 1.6 m left to 1.6 m right of the middle, one bit each: free from the beginning to the end */
  lanes(h) {
    const v = this.lane[h]; if (v) return v & ALL; const r = this.rev[h], g = this.g; let M = ALL;
    if (!this.t[h]) {
      const x = this.X[this.a[h]], z = this.Z[this.a[h]], dx = this.dx[h], dz = this.dz[h], nx = -dz, nz = dx, L = this.len[h], S = (X, Z) => g.ground.surface(X, Z), mid = S(x+dx*L/2, z+dz*L/2), soft = GREEN.has(mid);
      for (let k = 0; k < NL; k++) { if (k === 4) continue; const o = laneAt(k); for (let s = Math.min(1, L/2); s < L; s += 2) { const c = S(x+dx*s+nx*o, z+dz*s+nz*o); if (c === 255 ? Math.abs(o) > .9 : !(PAVED.has(c) || soft && GREEN.has(c))) { M &= ~(1 << k); break; } } }
      const C = g.phys.scells, i0 = Math.floor((x+dx*L/2-L/2-2)/64), i1 = Math.floor((x+dx*L/2+L/2+2)/64), j0 = Math.floor((z+dz*L/2-L/2-2)/64), j1 = Math.floor((z+dz*L/2+L/2+2)/64);
      for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) for (const it of C.get(i*4096+j)?.l || []) { if (it.off) continue; const [X, , Z, hx, , hz] = it.a, rx = X-x, rz = Z-z, s = rx*dx+rz*dz, R = it.kind === 'cyl' ? hx : Math.max(hx, hz); if (s < -R-.3 || s > L+R+.3) continue; const o = rx*nx+rz*nz; if (Math.abs(o) > 2+R) continue; let w = hx; if (it.kind !== 'cyl') { const c = Math.cos(it.yaw), q = Math.sin(it.yaw); w = Math.abs(c*nx-q*nz)*hx+Math.abs(q*nx+c*nz)*hz; } for (let k = 0; k < NL; k++) if (Math.abs(laneAt(k)-o) < w+.27) M &= ~(1 << k); }
    } else M = 0b011111110;
    this.lane[h] = DONE|M; if (r >= 0) { let q = 0; for (let k = 0; k < NL; k++) if (M & 1 << k) q |= 1 << (NL-1-k); this.lane[r] = DONE|q; } return M;
  }
  /** the free lane next to a wished one: metres to the right */
  free(h, o) { const M = this.lanes(h); if (!M) return clamp(o, -.4, .4); let b = 9, w = 0; for (let k = 0; k < NL; k++) if (M & 1 << k) { const d = Math.abs(laneAt(k)-o); if (d < b) { b = d; w = laneAt(k); } } return b < STEP*.51 ? o : w; }
  /** how many can walk side by side there */
  wide(h) { const M = this.lanes(h); let n = 0, b = 0; for (let k = 0; k < NL; k++) { n = M & 1 << k ? n+1 : 0; if (n > b) b = n; } return 1+Math.max(0, b-1)*STEP/.72|0; }
  // ------------------------------------------------------------------ shortest ways
  push(d, n) { let i = this.hn++; if (i >= this.H.length) { const H = new Float32Array(i*2), I = new Int32Array(i*2); H.set(this.H); I.set(this.I); this.H = H; this.I = I; } const H = this.H, I = this.I; while (i) { const p = i-1 >> 1; if (H[p] <= d) break; H[i] = H[p]; I[i] = I[p]; i = p; } H[i] = d; I[i] = n; }
  pop() { const H = this.H, I = this.I, r = I[0], n = --this.hn; this.top = H[0]; if (n) { const d = H[n], v = I[n]; let i = 0; for (;;) { let c = i*2+1; if (c >= n) break; if (c+1 < n && H[c+1] < H[c]) c++; if (H[c] >= d) break; H[i] = H[c]; I[i] = I[c]; i = c; } H[i] = d; I[i] = v; } return r; }
  /** orders the ways to a node, up to r metres; the result fills up while the frames go by. nx[n] = stretch to take at node n (-1 = goal, -2 = unknown), d = metres */
  tree(node, r = 1300) { const T = { node, r, nx:new Int32Array(this.n).fill(-2), d:new Uint16Array(this.n).fill(65535), done:false }; this.jobs.push(T); return T; }
  /** works on the ordered ways, about k nodes per call */
  work(k = 900) {
    const D = this.D; while (k > 0 && this.jobs.length) { const T = this.jobs[0]; if (T.off) { this.jobs.shift(); this.cur = null; continue; } if (this.cur !== T) { this.cur = T; D.fill(1e9); this.hn = 0; D[T.node] = 0; T.nx[T.node] = -1; this.push(0, T.node); }
      while (k > 0 && this.hn) { const n = this.pop(), d = this.top; if (d > D[n]+.01) continue; k--; T.d[n] = Math.min(65000, d); if (d > T.r) { this.hn = 0; break; } for (let h = this.o[n]; h < this.o[n+1]; h++) { const m = this.b[h], t = this.t[h], c = d+this.len[h]+(t ? this.s[h] >= 0 ? 12 : 5 : 0); if (c < D[m]) { D[m] = c; T.nx[m] = this.rev[h]; this.push(c, m); } } }
      if (!this.hn) { T.done = true; this.jobs.shift(); this.cur = null; } }
  }
}
