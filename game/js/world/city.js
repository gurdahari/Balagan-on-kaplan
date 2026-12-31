// What stays whole of the city (assets/city/base.pack.json: terrain, street graph, tables) plus everything that needs the terrain: heights, draping lines and quads over the terrain triangles.
import { THREE, U } from '../render/shared.js';
import { lifter } from './park.js';
export class City {
  /** bare: without textures, for the maker of quarters (world/maker.js) */
  constructor(pack, bare) {
    this.buf = pack.buf; this.meta = pack.meta; this.tx = pack.buf.tx; this.tf = pack.buf.tf; const t = this.t = pack.meta.terrain, n = t.nx * t.ny, g = this.tg = new Float32Array(n); for (let i = 0; i < n; i++) g[i] = pack.buf.tg[i] / 100;
    this.lift = lifter((x, z) => this.T0(x, z));   // the promenade of Charles Clore lies level on its wall
    if (bare) return;
    // smooth copy for shaders (height above ground for ambient light, fog and lamps)
    const h = new Uint16Array(n); for (let i = 0; i < n; i++) h[i] = THREE.DataUtils.toHalfFloat(g[i]); const tx = new THREE.DataTexture(h, t.nx, t.ny, THREE.RedFormat, THREE.HalfFloatType); tx.minFilter = tx.magFilter = THREE.LinearFilter; tx.needsUpdate = true; U.uTer.value = tx; U.uTerM.value.set(t.x0 - t.cell/2, t.y0 - t.cell/2, 1/(t.cell*t.nx), 1/(t.cell*t.ny));
  }
  /** does the place lie in the part of the city that can be played, or at most m metres outside? */
  inPlay(x, z, m = 0) { for (const a of this.meta.areas) if (x > a[0]-m && x < a[2]+m && -z > a[1]-m && -z < a[3]+m) return true; return false; }
  /** terrain height; exactly the height of the ground mesh (triangles split along the falling diagonal) */
  /** height of the ground: a raster of 32 m; where that is too coarse (steps to the beach, walls of the promenade) a block of 9 x 9 corrections lies on top of a cell */
  T(x, z) { const y = this.T0(x, z); return x < -2225 && z > 560 ? this.lift(x, z, y) : y; }
  /** the same as the map has it, without the wall of the promenade at Charles Clore (world/park.js) */
  T0(x, z) { const t = this.t, g = this.tg; let u = (x-t.x0)/t.cell, v = (-z-t.y0)/t.cell; u = u < 0 ? 0 : u > t.nx-1.001 ? t.nx-1.001 : u; v = v < 0 ? 0 : v > t.ny-1.001 ? t.ny-1.001 : v; const i = u|0, j = v|0, k = j*t.nx+i, fx = u-i, fy = v-j, a = g[k], b = g[k+1], c = g[k+t.nx], d = g[k+t.nx+1], h = fx+fy < 1 ? a+fx*(b-a)+fy*(c-a) : d+(1-fx)*(c-d)+(1-fy)*(b-d); return this.tx && this.tx[k] ? h+this.fine(this.tx[k]-1, fx*8, fy*8) : h; }
  fine(n, u, v) { const g = this.tf, i = u|0, j = v|0, o = n*81+j*9+i, p = u-i, q = v-j, a = g[o], b = g[o+1], c = g[o+9], d = g[o+10]; return (p+q < 1 ? a+p*(b-a)+q*(c-a) : d+(1-p)*(c-d)+(1-q)*(b-d))/100; }
  normal(x, z, o = [0,1,0]) { const e = 9, a = (this.T(x-e,z)-this.T(x+e,z))/(2*e), b = (this.T(x,z-e)-this.T(x,z+e))/(2*e), m = Math.hypot(a,1,b); o[0] = a/m; o[1] = 1/m; o[2] = b/m; return o; }
  /** parameters 0..1 where the line crosses terrain creases, including both ends */
  crease(x0, z0, x1, z1) { const C = this.t.cell, ts = [0]; for (const [a, b] of [[x0,x1],[z0,z1],[x0-z0,x1-z1]]) { const d = b-a; if (Math.abs(d) < 1e-6) continue; let k = Math.floor(Math.min(a,b)/C)+1; for (; k*C < Math.max(a,b); k++) { const t = (k*C-a)/d; if (t > .002 && t < .998) ts.push(t); } } ts.push(1); return ts.length > 3 ? ts.sort((p, q) => p-q) : ts; }
  /** cuts a flat polygon [[x,z,...attributes]] along the terrain creases so that it can lie exactly on the ground */
  split(poly) {
    const C = this.t.cell; let out = [poly]; const cut = (f) => { const nx = []; for (const p of out) { let lo = 1e9, hi = -1e9; for (const q of p) { const s = f(q); lo = Math.min(lo, s); hi = Math.max(hi, s); } let cur = p; for (let k = Math.floor(lo/C+1e-6)+1; k*C < hi-1e-4; k++) { const L = [], H = []; for (let i = 0; i < cur.length; i++) { const a = cur[i], b = cur[(i+1)%cur.length], sa = f(a)-k*C, sb = f(b)-k*C; (sa <= 0 ? L : H).push(a); if (sa*sb < 0) { const t = sa/(sa-sb), m = a.map((v, j) => v+(b[j]-v)*t); L.push(m); H.push(m); } } if (L.length > 2) nx.push(L); cur = H; if (cur.length < 3) break; } if (cur.length > 2) nx.push(cur); } out = nx; };
    cut(p => p[0]); cut(p => p[1]); cut(p => p[0]-p[1]); return out;
  }
}
