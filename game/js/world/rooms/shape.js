// Geometry of rooms: one growing buffer that every room is built in and then copied from, with a stack of positions, colours as #rrggbb,
// surfaces by number and light baked into the corners. Room space: x to the right seen from the street, y up, z towards the street (the room lies at z < 0), metres.
import { THREE } from '../../render/shared.js';
/** surfaces: 0..31 = layers of assets/tex/mat.json used as detail over the vertex colour, from 40 on plain ones, 60.. pictures of assets/tex/goods.webp */
export const S = { pavers:2, stone:4, concrete:8, plaster:9, deck:12, terrazzo:13, marble:14, parquet:15, carpet:16, panels:17, rough:18, hedge:21, canvas:23, tilesP:24, rubber:25, steel:26, black:27, brick:28, tiles:29, veneer:30, card:31,
  sq:32, metro:33, mosaic:34, slab:35, planks:36, ribs:37, flower:38,   // drawn by the shader: white square tiles, tiles like bricks, mosaic, floor tiles, boards that stand, corrugated metal, tiles with a flower
  matt:40, satin:41, gloss:42, metal:43, chrome:44, cloth:45, skin:46, mirror:47, glow:50, on:51, pic:60, picGlow:61, picGloss:62 };
const SIDE = { x:1, X:2, y:4, Y:8, z:16, Z:32 }, masks = new Map(), mask = s => { let m = masks.get(s); if (m === undefined) { m = 0; for (const c of s) m |= SIDE[c]; masks.set(s, m); } return m; };
const cols = new Map(), hex = s => { let c = cols.get(s); if (!c) { const v = parseInt(s.slice(1), 16); cols.set(s, c = [v>>16&255, v>>8&255, v&255]); } return c; };
export { hex };
const CS = [], ring = n => CS[n] ||= Array.from({ length:n+1 }, (_, i) => [Math.cos(i/n*Math.PI*2), Math.sin(i/n*Math.PI*2)]);
/** triangles of the soft box: [side it belongs to (0 = edge or corner), three corners]; corner = axis of its normal*8 + x*4 + y*2 + z */
const SOFT = (() => {
  const out = [], b = .2, P = q => { const a = q >> 3, c = [q >> 2 & 1, q >> 1 & 1, q & 1]; return c.map((v, i) => i === a ? v : v ? 1-b : b); }, V = (a, i, j, k) => a*8+i*4+j*2+k, tri = (g, a, c, d) => { const A = P(a), C = P(c), D = P(d), u = C.map((v, i) => v-A[i]), w = D.map((v, i) => v-A[i]), n = [u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0]], o = A.reduce((s, v, i) => s+(v+C[i]+D[i]-1.5)*n[i], 0); out.push(g, a, ...(o > 0 ? [c, d] : [d, c])); }, quad = (g, a, c, d, e) => { tri(g, a, c, d); tri(g, a, d, e); };
  for (let i = 0; i < 2; i++) { quad(i ? 2 : 1, V(0,i,0,0), V(0,i,1,0), V(0,i,1,1), V(0,i,0,1)); quad(i ? 8 : 4, V(1,0,i,0), V(1,1,i,0), V(1,1,i,1), V(1,0,i,1)); quad(i ? 32 : 16, V(2,0,0,i), V(2,1,0,i), V(2,1,1,i), V(2,0,1,i)); for (let j = 0; j < 2; j++) { quad(0, V(1,0,i,j), V(1,1,i,j), V(2,1,i,j), V(2,0,i,j)); quad(0, V(0,i,0,j), V(0,i,1,j), V(2,i,1,j), V(2,i,0,j)); quad(0, V(0,i,j,0), V(0,i,j,1), V(1,i,j,1), V(1,i,j,0)); for (let k = 0; k < 2; k++) tri(0, V(0,i,j,k), V(1,i,j,k), V(2,i,j,k)); } }
  return new Uint8Array(out);
})();
/** light of the lamps on one point: lamps = x, y, z, strength, how narrow, .. */
export function lux(lamps, amb, x, y, z, nx, ny, nz) {
  let e = amb*(ny < -.5 ? 1.35 : .74+.26*ny); for (let l = 0; l < lamps.length; l += 5) { const dx = lamps[l]-x, dy = lamps[l+1]-y, dz = lamps[l+2]-z, r2 = dx*dx+dy*dy+dz*dz, r = Math.sqrt(r2)+1e-4, c = (dx*nx+dy*ny+dz*nz)/r, s = c > -.2 ? (c+.2)/1.2 : 0; if (s <= 0) continue; const t = dy/r, k = lamps[l+4], f = k > 0 ? t <= 0 ? .10 : .10+.90*(k > 1 ? t*t*t*t : t*t) : 1; e += lamps[l+3]*s*f/(.55+r2*.42); } return e;
}
/** how bright a room is on the whole: floor and side walls */
export function level(m) { let s = 0; for (let j = 0; j < 5; j++) { const z = m.z0*(j+.5)/5; for (let i = 0; i < 4; i++) s += lux(m.lamps, m.amb, m.x0+(i+.5)*(m.x1-m.x0)/4, 0, z, 0, 1, 0); s += lux(m.lamps, m.amb, m.x0, 1.4, z, 1, 0, 0)+lux(m.lamps, m.amb, m.x1, 1.4, z, -1, 0, 0); } return s/30; }
export class Shape {
  constructor(v = 48000, i = 110000) { this.P = new Float32Array(v*3); this.N = new Int8Array(v*4); this.C = new Uint8Array(v*4); this.K = new Uint8Array(v*4); this.U = new Uint16Array(v*2); this.I = new Uint32Array(i); this.T = new Uint8Array(Math.ceil(i/3)); this.X = new Float64Array(12*24); this.reset(); }
  reset() { this.n = this.m = 0; this.c = 0; this.d = 0; this.X.fill(0, 0, 12); this.X[0] = this.X[4] = this.X[8] = 1; this.r = this.g = this.b = 255; this.l = S.matt; this.e = 0; this.a = 255; this.u0 = this.v0 = this.u1 = this.v1 = 0; return this; }
  room(v, i) { if (this.n+v > this.P.length/3) { const k = Math.ceil(this.P.length/3*1.6)+v, up = (a, n) => { const q = new a.constructor(n); q.set(a); return q; }; this.P = up(this.P, k*3); this.N = up(this.N, k*4); this.C = up(this.C, k*4); this.K = up(this.K, k*4); this.U = up(this.U, k*2); } if (this.m+i > this.I.length) { const q = new Uint32Array(Math.ceil(this.I.length*1.6)+i); q.set(this.I); this.I = q; const t = new Uint8Array(Math.ceil(q.length/3)); t.set(this.T); this.T = t; } }
  // ------------------------------------------------------------------ state
  /** colour, surface, strength of light (glow, on: 0..1 = 0..8 times) */
  use(c, l, e = 0) { if (c) { const q = typeof c === 'string' ? hex(c) : c; this.r = q[0]; this.g = q[1]; this.b = q[2]; } if (l !== undefined) { this.l = l; this.e = Math.round(e*255); } return this; }
  /** the same colour lighter or darker */
  tone(k) { this.r = Math.min(255, this.r*k); this.g = Math.min(255, this.g*k); this.b = Math.min(255, this.b*k); return this; }
  /** how much light reaches this place, 1 = open */
  dim(a) { this.a = Math.round(a*255); return this; }
  /** enters a place of its own: position, turn around y, tilt around x, lean around z, size */
  at(x, y, z, yaw = 0, tilt = 0, lean = 0, k = 1) {
    const X = this.X, o = this.d*12, q = o+12, cy = Math.cos(yaw), sy = Math.sin(yaw), cx = Math.cos(tilt), sx = Math.sin(tilt), cz = Math.cos(lean), sz = Math.sin(lean); if (q+12 > X.length) throw new Error('rooms: too deep');
    const a = cy*cz+sy*sx*sz, b = -cy*sz+sy*sx*cz, c = sy*cx, d = cx*sz, e = cx*cz, f = -sx, g = -sy*cz+cy*sx*sz, h = sy*sz+cy*sx*cz, i = cy*cx;
    for (let r = 0; r < 3; r++) { const A = X[o+r*3], B = X[o+r*3+1], C = X[o+r*3+2]; X[q+r*3] = (A*a+B*d+C*g)*k; X[q+r*3+1] = (A*b+B*e+C*h)*k; X[q+r*3+2] = (A*c+B*f+C*i)*k; X[q+9+r] = A*x+B*y+C*z+X[o+9+r]; } this.d++; return this;
  }
  up() { this.d--; return this; }
  /** a point of the present place in room space */
  world(x, y, z) { const X = this.X, o = this.d*12; return [X[o]*x+X[o+1]*y+X[o+2]*z+X[o+9], X[o+3]*x+X[o+4]*y+X[o+5]*z+X[o+10], X[o+6]*x+X[o+7]*y+X[o+8]*z+X[o+11]]; }
  /** picture of the atlas for the next faces: cell = [x, y, w, h] in 1/4096 of the picture */
  cell(c) { this.u0 = c[0]*16; this.v0 = c[1]*16; this.u1 = Math.min(65535, (c[0]+c[2])*16); this.v1 = Math.min(65535, (c[1]+c[3])*16); return this; }
  // ------------------------------------------------------------------ corners and faces
  v(x, y, z, nx, ny, nz, u = 0, w = 0) {
    const X = this.X, o = this.d*12, n = this.n, p = n*3, q = n*4, a = X[o]*nx+X[o+1]*ny+X[o+2]*nz, b = X[o+3]*nx+X[o+4]*ny+X[o+5]*nz, c = X[o+6]*nx+X[o+7]*ny+X[o+8]*nz, k = 127/(Math.sqrt(a*a+b*b+c*c) || 1);
    this.P[p] = X[o]*x+X[o+1]*y+X[o+2]*z+X[o+9]; this.P[p+1] = X[o+3]*x+X[o+4]*y+X[o+5]*z+X[o+10]; this.P[p+2] = X[o+6]*x+X[o+7]*y+X[o+8]*z+X[o+11]; this.N[q] = a*k; this.N[q+1] = b*k; this.N[q+2] = c*k;
    this.C[q] = this.r; this.C[q+1] = this.g; this.C[q+2] = this.b; this.C[q+3] = this.a; this.K[q] = this.l; this.K[q+1] = this.K[q+2] = 0; this.K[q+3] = this.e; this.U[n*2] = u; this.U[n*2+1] = w; return this.n++;
  }
  t(a, b, c) { const I = this.I, m = this.m; I[m] = a; I[m+1] = b; I[m+2] = c; this.T[m/3] = this.c; this.m = m+3; }
  /** what follows is goods (1): drawn last, sorted from the window to the back, so that a room seen from the street can leave the rest out */
  goods(on) { this.c = on ? 1 : 0; return this; }
  /** four corners counter-clockwise seen from the front, normal, corners of the picture (lower left first) */
  face(ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz, nx, ny, nz) {
    this.room(4, 6); if (nx === undefined) { const ux = bx-ax, uy = by-ay, uz = bz-az, vx = dx-ax, vy = dy-ay, vz = dz-az; nx = uy*vz-uz*vy; ny = uz*vx-ux*vz; nz = ux*vy-uy*vx; }
    const o = this.v(ax, ay, az, nx, ny, nz, this.u0, this.v1); this.v(bx, by, bz, nx, ny, nz, this.u1, this.v1); this.v(cx, cy, cz, nx, ny, nz, this.u1, this.v0); this.v(dx, dy, dz, nx, ny, nz, this.u0, this.v0); this.t(o, o+1, o+2); this.t(o, o+2, o+3); return this;
  }
  /** box between two corners; skip = sides left out: x X y Y z Z = left right bottom top back front */
  box(x0, y0, z0, x1, y1, z1, skip = '') {
    const s = skip ? mask(skip) : 0; if (!(s & 32)) this.face(x0,y0,z1, x1,y0,z1, x1,y1,z1, x0,y1,z1, 0,0,1); if (!(s & 16)) this.face(x1,y0,z0, x0,y0,z0, x0,y1,z0, x1,y1,z0, 0,0,-1); if (!(s & 2)) this.face(x1,y0,z1, x1,y0,z0, x1,y1,z0, x1,y1,z1, 1,0,0); if (!(s & 1)) this.face(x0,y0,z0, x0,y0,z1, x0,y1,z1, x0,y1,z0, -1,0,0);
    if (!(s & 8)) this.face(x0,y1,z1, x1,y1,z1, x1,y1,z0, x0,y1,z0, 0,1,0); if (!(s & 4)) this.face(x0,y0,z0, x1,y0,z0, x1,y0,z1, x0,y0,z1, 0,-1,0); return this;
  }
  /** box with soft edges: 24 corners, 44 triangles */
  soft(x0, y0, z0, x1, y1, z1, b = .01, skip = '') {
    this.room(24, 132); const s = skip ? mask(skip) : 0, o = this.n; for (let q = 0; q < 24; q++) { const a = q >> 3, i = q >> 2 & 1, j = q >> 1 & 1, k = q & 1, x = i ? x1 : x0, y = j ? y1 : y0, z = k ? z1 : z0, u = i ? -b : b, w = j ? -b : b, t = k ? -b : b; if (a === 0) this.v(x, y+w, z+t, i ? 1 : -1, 0, 0); else if (a === 1) this.v(x+u, y, z+t, 0, j ? 1 : -1, 0); else this.v(x+u, y+w, z, 0, 0, k ? 1 : -1); }
    for (let t = 0; t < SOFT.length; t += 4) if (!(s & SOFT[t])) this.t(o+SOFT[t+1], o+SOFT[t+2], o+SOFT[t+3]); return this;
  }
  /** turned part around the y axis: list of [radius, height] from below; sharp = no smooth shading between the rings */
  lathe(x, y, z, prof, n = 8, sharp = false) {
    const c = ring(n), m = prof.length, F = (r0, y0, r1, y1) => { const a = y1-y0, b = r0-r1, l = Math.hypot(a, b) || 1; return [a/l, b/l]; };
    if (sharp) { for (let j = 0; j < m-1; j++) { const [r0, y0] = prof[j], [r1, y1] = prof[j+1], [a, b] = F(r0, y0, r1, y1); this.room(2*(n+1), 6*n); const o = this.n; for (let i = 0; i <= n; i++) { const [C, Z] = c[i]; this.v(x+C*r0, y+y0, z+Z*r0, C*a, b, Z*a); this.v(x+C*r1, y+y1, z+Z*r1, C*a, b, Z*a); } for (let i = 0; i < n; i++) { const q = o+i*2; if (r1 > 1e-4) this.t(q, q+1, q+3); if (r0 > 1e-4) this.t(q, q+3, q+2); } } return this; }
    this.room(m*(n+1), 6*n*(m-1)); const o = this.n; for (let j = 0; j < m; j++) { const p = prof[Math.max(0, j-1)], q = prof[Math.min(m-1, j+1)], [a, b] = F(p[0], p[1], q[0], q[1]); for (let i = 0; i <= n; i++) { const [C, Z] = c[i]; this.v(x+C*prof[j][0], y+prof[j][1], z+Z*prof[j][0], C*a, b, Z*a); } }
    for (let j = 0; j < m-1; j++) for (let i = 0; i < n; i++) { const q = o+j*(n+1)+i, r = q+n+1; if (prof[j+1][0] > 1e-4) this.t(q, r, r+1); if (prof[j][0] > 1e-4) this.t(q, r+1, q+1); } return this;
  }
  disc(x, y, z, r, n = 10, down = false) { this.room(n+1, 3*n); const c = ring(n), o = this.v(x, y, z, 0, down ? -1 : 1, 0), s = down ? -1 : 1; for (let i = 0; i < n; i++) this.v(x+c[i][0]*r, y, z+c[i][1]*r, 0, s, 0); for (let i = 0; i < n; i++) { const a = o+1+i, b = o+1+(i+1)%n; down ? this.t(o, a, b) : this.t(o, b, a); } return this; }
  /** round post with a lid */
  post(x, y0, z, r, y1, n = 8, top = true, r1 = r) { this.lathe(x, y0, z, [[r, 0], [r1, y1-y0]], n); if (top) this.disc(x, y1, z, r1, n); return this; }
  /** thin rod between two points */
  rod(ax, ay, az, bx, by, bz, r, n = 5) {
    let dx = bx-ax, dy = by-ay, dz = bz-az; const L = Math.hypot(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L; let sx, sy, sz; if (Math.abs(dy) > .9) { sx = 0; sy = dz; sz = -dy; } else { sx = dz; sy = 0; sz = -dx; } const m = Math.hypot(sx, sy, sz); sx /= m; sy /= m; sz /= m; const tx = sy*dz-sz*dy, ty = sz*dx-sx*dz, tz = sx*dy-sy*dx, c = ring(n);
    this.room(2*(n+1), 6*n); const o = this.n; for (let i = 0; i <= n; i++) { const [C, Z] = c[i], nx = sx*C+tx*Z, ny = sy*C+ty*Z, nz = sz*C+tz*Z; this.v(ax+nx*r, ay+ny*r, az+nz*r, nx, ny, nz); this.v(bx+nx*r, by+ny*r, bz+nz*r, nx, ny, nz); } for (let i = 0; i < n; i++) { const q = o+i*2; this.t(q, q+1, q+3); this.t(q, q+3, q+2); } return this;
  }
  /** upright picture or plain sheet that looks to +z; two = also from behind */
  sheet(x0, y0, x1, y1, z, two = false) { this.face(x0,y0,z, x1,y0,z, x1,y1,z, x0,y1,z, 0,0,1); if (two) this.face(x1,y0,z, x0,y0,z, x0,y1,z, x1,y1,z, 0,0,-1); return this; }
  /** large flat surface in cells of about c metres, so that the light of the lamps lies on it: origin, two edges */
  field(ox, oy, oz, ux, uy, uz, vx, vy, vz, c = .7) {
    const L = Math.hypot(ux, uy, uz), W = Math.hypot(vx, vy, vz), a = Math.max(1, Math.round(L/c)), b = Math.max(1, Math.round(W/c)), nx = uy*vz-uz*vy, ny = uz*vx-ux*vz, nz = ux*vy-uy*vx; this.room((a+1)*(b+1), a*b*6); const o = this.n;
    for (let j = 0; j <= b; j++) for (let i = 0; i <= a; i++) { const s = i/a, t = j/b; this.v(ox+ux*s+vx*t, oy+uy*s+vy*t, oz+uz*s+vz*t, nx, ny, nz); } for (let j = 0; j < b; j++) for (let i = 0; i < a; i++) { const q = o+j*(a+1)+i; this.t(q, q+1, q+a+2); this.t(q, q+a+2, q+a+1); } return this;
  }
  // ------------------------------------------------------------------ light
  /** lamps = [x, y, z, strength, narrow] ..., wins = [x0, y0, x1, y1] ... openings to the street in the plane z = 0. Fills K.y (lamps, 128 = 1) and K.z (daylight) from corner i0 to i1 */
  light(i0, i1, lamps, wins, amb) {
    const { P, N, C, K } = this, W = wins.length;
    for (let i = i0; i < i1; i++) {
      const p = i*3, q = i*4, x = P[p], y = P[p+1], z = P[p+2], nx = N[q]/127, ny = N[q+1]/127, nz = N[q+2]/127; const e = lux(lamps, amb, x, y, z, nx, ny, nz); let d = .012;
      for (let w = 0; w < W; w += 4) { const h = wins[w+3]-wins[w+1], b = wins[w+2]-wins[w], y1 = wins[w+1]+h*.55; for (let s = 0; s < 2; s++) { const dx = wins[w]+b*(.25+.5*s)-x, dy = y1-y, dz = .05-z; if (dz <= 0) continue; const r2 = dx*dx+dy*dy+dz*dz, r = Math.sqrt(r2), c = (dx*nx+dy*ny+dz*nz)/r; d += (c > -.35 ? (c+.35)/1.35 : 0)*(.25+.75*dz/r)*b*h*.5/(2.2+r2*1.15); } }
      const a = C[q+3]/255; K[q+1] = Math.min(255, e*a*128); K[q+2] = Math.min(255, d*a*255);
    }
  }
  /** the finished geometry in steps; returns { geo, fix } with fix = indices without goods */
  *build() {
    const { n, m, I, T, P } = this, geo = new THREE.BufferGeometry(), at = (k, a, s, nm) => { const b = new THREE.BufferAttribute(a, s, nm); b.onUpload(drop); k ? geo.setAttribute(k, b) : geo.setIndex(b); };
    at('position', P.slice(0, n*3), 3, false); at('normal', this.N.slice(0, n*4), 4, true); yield; at('color', this.C.slice(0, n*4), 4, true); at('aK', this.K.slice(0, n*4), 4, false); at('uv', this.U.slice(0, n*2), 2, true); yield;
    const O = new Uint32Array(26), J = n > 65535 ? new Uint32Array(m) : new Uint16Array(m), key = t => T[t] ? 1+Math.min(23, Math.max(0, Math.floor(-P[I[t*3]*3+2]*2))) : 0; for (let t = 0; t < m/3; t++) O[key(t)+1] += 3; for (let i = 1; i < 26; i++) O[i] += O[i-1]; const fix = O[1]; yield;
    for (let t = 0; t < m/3; t++) { const k = key(t), o = O[k]; O[k] = o+3; J[o] = I[t*3]; J[o+1] = I[t*3+1]; J[o+2] = I[t*3+2]; if (t%9000 === 8999) yield; } at('', J, 1, false); return { geo, fix };
  }
}
function drop() { this.array = null; }
