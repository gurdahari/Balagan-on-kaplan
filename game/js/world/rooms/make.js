// Builds one room: shell, inside of the shop front, door leaves, letters, lamps, colliders, a grid to walk on. The furniture comes from kit.js, what stands where from kinds.js.
import { Shape, S } from './shape.js';
import { GOODS, lin } from './mat.js';
import { rng, clamp } from '../../core/util.js';
import { brand, walls, chain } from './brand.js';
export const FT = .16, CELL = .25;
const G0 = new Shape(52000, 120000), L0 = new Shape(6000, 12000);
export class Make {
  /** n = which attempt: another number gives another layout of the same shop */
  constructor(p, e, q = 1, n = 0) {
    this.p = p; this.e = e; this.q = q; this.br = brand(e); this.g = G0.reset(); this.l = L0.reset(); this.w = p.w; this.h = p.h; this.d = p.d; this.x0 = -p.w/2; this.x1 = p.w/2; this.ft = Math.max(FT, ...p.holes.map(k => k.F.ft || 0)); this.z1 = -this.ft; this.z0 = -p.d; this.r = rng(e.id*13+5+n*7919);
    this.yaw = 0; this.ys = []; this.hits = []; this.lamps = []; this.halos = []; this.wins = []; this.words = []; this.spots = []; this.tables = []; this.bar = []; this.doors = []; this.panes = []; this.browse = []; this.amb = .30; this.lampCol = [.80,.735,.63]; this.marks = {}; const D = p.holes.map(k => { const a = (k.F.gap || k.F.doors.flatMap(d => [d[0], d[1]])).map(v => k.x+v*k.sx); return [Math.min(...a)-.12, Math.max(...a)+.12]; }); this.gaps = D; this.entry = D.length ? [(D[0][0]+D[0][1])/2, -.5] : null;
  }
  pick(a) { return a[Math.floor(this.r()*a.length)]; }
  range(a, b) { return a+(b-a)*this.r(); }
  at(x, y, z, yaw = 0, tilt = 0, lean = 0, k = 1) { this.g.at(x, y, z, yaw, tilt, lean, k); this.l.at(x, y, z, yaw, tilt, lean, k); this.ys.push(this.yaw); this.yaw += yaw; return this; }
  up() { this.g.up(); this.l.up(); this.yaw = this.ys.pop(); return this; }
  /** a piece of furniture with its back to a wall: side L R B F, c = middle of the piece along the wall (z for L and R, x for B and F), out = away from the wall */
  on(side, c, out = 0, y = 0) { return side === 'L' ? this.at(this.x0+out, y, c, Math.PI/2) : side === 'R' ? this.at(this.x1-out, y, c, -Math.PI/2) : side === 'B' ? this.at(c, y, this.z0+out, 0) : this.at(c, y, this.z1-out, Math.PI); }
  /** solid box in the present place; mat for damage and steps; thin = the camera looks through */
  hit(x0, y0, z0, x1, y1, z1, mat = 'wood', o = {}) { const c = this.g.world((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); this.hits.push({ x:c[0], y:c[1], z:c[2], hx:(x1-x0)/2, hy:(y1-y0)/2, hz:(z1-z0)/2, yaw:this.yaw, mat, ...o }); return this; }
  /** soft light around a lamp: size in metres, colour, strength */
  halo(x, y, z, size, col, k) { const c = this.g.world(x, y, z), q = lin(col); this.halos.push(c[0], c[1], c[2], size, q[0]*k, q[1]*k, q[2]*k); return this; }
  lamp(x, y, z, k = 1, narrow = 1) { const c = this.g.world(x, y, z); this.lamps.push(c[0], c[1], c[2], k, narrow); return this; }
  /** place where somebody stands or does something, seen in the present place; yaw 0 = looks along +z */
  spot(name, x, z, yaw = 0, o = {}) { const c = this.g.world(x, o.y || 0, z), s = { name, x:c[0], y:c[1], z:c[2], yaw:this.yaw+yaw, ...o }; this.spots.push(s); return s; }
  /** letters: x y = middle of the line, z = in front of the surface, H = height of the letters */
  text(s, x, y, z, H, o = {}) { const c = this.g.world(x, y, z); this.words.push([c[0], c[1]-H/2, c[2], this.yaw, s, o.font || 'heebo', H, o.max || 9, lin(o.col || '#222222'), o.st ?? 1]); return this; }
  /** the mark of a brand, like text(): H = its height, o.max = widest, o.flat = only its shape in the colour o.col */
  logo(id, x, y, z, H, o = {}) { const c = this.g.world(x, y, z); this.words.push([c[0], c[1]-H/2, c[2], this.yaw, id, null, H, o.max || 9, lin(o.col || '#ffffff'), o.st ?? 1, !!o.flat]); return this; }
  // ------------------------------------------------------------------ trying out
  /** builds a piece and keeps it only when it stands in nothing else and everything stays within reach of the doors (pay: and the player, who is broader, still gets to the till); returns whether it stayed */
  put(f, pay) {
    const { g, l } = this, L = [this.hits, this.spots, this.lamps, this.halos, this.words, this.tables, this.bar, this.browse], n = L.map(a => a.length), k = [g.n, g.m, l.n, l.m], d = g.d; this.lost ??= this.unreached(); f(); if (g.d !== d) throw new Error('rooms: a piece leaves its place open'); let ok = !this.crash(n[0]), q = 0; if (ok) { q = this.unreached(); ok = q <= this.lost && (!pay || this.pays()); }
    if (ok) { this.lost = q; return true; } L.forEach((a, i) => { a.length = n[i]; }); g.n = k[0]; g.m = k[1]; l.n = k[2]; l.m = k[3]; return false;
  }
  /** does something from number k on stand in something that was there before? */
  crash(k) {
    const H = this.hits, box = h => h.bb ||= (() => { const c = Math.abs(Math.cos(h.yaw)), s = Math.abs(Math.sin(h.yaw)), a = h.hx*c+h.hz*s, b = h.hx*s+h.hz*c; return [h.x-a, h.y-h.hy, h.z-b, h.x+a, h.y+h.hy, h.z+b]; })();
    for (let i = k; i < H.length; i++) { if (H[i].shell || H[i].front) continue; const a = box(H[i]); if (a[0] < this.x0-.07 || a[3] > this.x1+.07 || a[2] < this.z0-.07 || a[5] > .02) return true; for (const [u, v] of this.gaps) if (a[5] > -.95 && a[1] < 1.9 && Math.min(a[3], v-.08)-Math.max(a[0], u+.08) > .02) return true; for (let j = 0; j < k; j++) { const q = H[j]; if (q.shell || q.front || q.soft && H[i].soft) continue; const b = box(q); if (Math.min(a[3], b[3])-Math.max(a[0], b[0]) > .10 && Math.min(a[4], b[4])-Math.max(a[1], b[1]) > .10 && Math.min(a[5], b[5])-Math.max(a[2], b[2]) > .10) return true; } } return false;
  }
  /** number of doors, places and tables that nobody can walk to */
  unreached() {
    this.grid(); const { nx, nz, cells:a } = this, W = this.ways2 ||= new Ways(this); W.a = a; const seen = this.seen?.length === a.length ? this.seen.fill(0) : this.seen = new Uint8Array(a.length), Q = this.queue ||= new Int32Array(a.length); let h = 0, n = 0; const s = W.free(this.entry[0], this.entry[1]); if (s < 0) return 999; Q[n++] = s; seen[s] = 1;
    while (h < n) { const k = Q[h++], i = k%nx, j = (k-i)/nx; if (i > 0 && !a[k-1] && !seen[k-1]) { seen[k-1] = 1; Q[n++] = k-1; } if (i < nx-1 && !a[k+1] && !seen[k+1]) { seen[k+1] = 1; Q[n++] = k+1; } if (j > 0 && !a[k-nx] && !seen[k-nx]) { seen[k-nx] = 1; Q[n++] = k-nx; } if (j < nz-1 && !a[k+nx] && !seen[k+nx]) { seen[k+nx] = 1; Q[n++] = k+nx; } }
    const ok = (x, z, R) => { const [i, j] = W.cell(x, z), k = Math.ceil(R/CELL); for (let v = -k; v <= k; v++) for (let u = -k; u <= k; u++) { const I = i+u, J = j+v; if (I < 0 || J < 0 || I >= nx || J >= nz || !seen[J*nx+I]) continue; const p = W.pos(J*nx+I); if ((p[0]-x)**2+(p[1]-z)**2 < R*R) return true; } return false; };
    let c = 0; for (const q of this.gaps) if (!ok((q[0]+q[1])/2, -.5, .5)) c++; for (const q of this.spots) if (q.name !== 'staff' && !q.seat && !ok(q.x, q.z, q.name === 'do' || q.name === 'look' ? .7 : .5)) c++; for (const q of this.tables) if (!ok(q.x, q.z, 1.0)) c++; for (const q of this.bar) if (!ok(q.x, q.z, .75)) c++; return c;
  }
  /** the player is broader than the grid of the others: is the till within his reach too? */
  pays() {
    const T = this.spots.find(q => q.name === 'till'); if (!T) return true; const w = new Ways({ x0:this.x0, w:this.w, nx:Math.ceil(this.w/CELL), nz:Math.ceil(this.d/CELL)+4, cells:this.grid(.33) }), P = w.find(this.entry[0], this.entry[1], T.x, T.z), e = P && P[P.length-2] || P?.[0]; return !!P && Math.hypot(e[0]-T.x, e[1]-T.z) <= 9 && !!w.near(T.x, T.z, .55);
  }
  /** how wrong the finished room is: 0 = everything can be reached and nothing stands in a door; closes pockets of the grid that nobody can walk to */
  flaws() {
    let c = this.pays() ? 0 : 9;
    c += this.unreached(); const { cells:a, seen, d } = this, W = new Ways(this); for (const n of ['keep','till']) { const q = this.spots.find(q => q.name === n); if (!q) continue; const [i, j] = W.cell(q.x, q.z); let near = false; for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) if (i+u >= 0 && i+u < this.nx && j+v >= 0 && j+v < this.nz && seen[(j+v)*this.nx+i+u]) near = true; if (!near || q.z < this.z0) c += 20; }
    // customers do not have to walk through the place of the person behind the counter
    const K0 = this.spots.find(q => q.name === 'keep'), T0 = this.spots.find(q => q.name === 'till'); if (K0 && T0) { const P = W.find(this.entry[0], this.entry[1], T0.x, T0.z); if (P) for (let i = 1, a = P[0]; i < P.length; a = P[i++]) for (let k = 0; k <= 8; k++) if (Math.hypot(a[0]+(P[i][0]-a[0])*k/8-K0.x, a[1]+(P[i][1]-a[1])*k/8-K0.z) < .42) { c += 8; i = 99; break; } }
    for (const h of this.hits) { if (h.shell || h.front || h.floor || h.y+h.hy < .2 || h.y-h.hy > 1.6) continue; const k = Math.abs(Math.cos(h.yaw)), s = Math.abs(Math.sin(h.yaw)), X = h.hx*k+h.hz*s, Z = h.hx*s+h.hz*k; if (h.z+Z > (d > 3 ? -.92 : -.74)) for (const [u, v] of this.gaps) if (Math.min(h.x+X, v-.1)-Math.max(h.x-X, u+.1) > .03) c += 5; if (h.x-X < this.x0-.12 || h.x+X > this.x1+.12 || h.z-Z < this.z0-.12) c += 3; }
    for (let k = 0; k < a.length; k++) if (!seen[k]) a[k] = 1; return c;
  }
  // ------------------------------------------------------------------ shell
  /** o = { floor, wall, ceil:[surface, colour], skirt:colour, dado:[height, surface, colour], sides:{ L|R|B:[surface, colour] } } */
  shell(o) {
    if (chain(this)) o = walls(this.br, o);
    const { g, x0, x1, z0, h, d, w } = this, C = .6, wall = (s, f) => { const q = o.sides?.[s] || o.wall, D = o.dado && !o.sides?.[s] ? o.dado : null, y = D ? D[0] : 0; g.use(q[1], q[0]); f(y, h); if (D) { g.use(D[2], D[1]); f(0, y); } };
    g.use(o.floor[1], o.floor[0]).field(x0, 0, 0, w, 0, 0, 0, 0, -d, C); g.use(o.ceil[1], o.ceil[0]).field(x0, h, -d, w, 0, 0, 0, 0, d, C*1.25);
    wall('L', (a, b) => g.field(x0, a, 0, 0, 0, -d, 0, b-a, 0, C)); wall('R', (a, b) => g.field(x1, a, -d, 0, 0, d, 0, b-a, 0, C)); wall('B', (a, b) => g.field(x0, a, -d, w, 0, 0, 0, b-a, 0, C));
    if (o.skirt) { g.use(o.skirt, S.satin); g.box(x0, 0, z0, x0+.012, .085, 0, 'xyzZ').box(x1-.012, 0, z0, x1, .085, 0, 'XyzZ').box(x0, 0, z0, x1, .085, z0+.012, 'xXyz'); }
    this.uRW = lin(o.wall[1]); this.uRF = lin(o.floor[1]); this.uRC = lin(o.ceil[1]); this.front(o); const T = .3; /* the side walls are thin: the next shop begins 14 cm further */ this.hit(x0-T, -T, z0-T, x1+T, 0, 0, 'stone', { shell:true, floor:true }).hit(x0-T, h, z0-T, x1+T, h+T, 0, 'stone', { shell:true }).hit(x0-.08, 0, z0-T, x0, h, 0, 'stone', { shell:true }).hit(x1, 0, z0-T, x1+.08, h, 0, 'stone', { shell:true }).hit(x0-T, 0, z0-T, x1+T, h, z0, 'stone', { shell:true }); return this;
  }
  /** the shop front from inside: wall around the openings, back of the frame, door leaves with panes and handles, colliders of the panes */
  front(o) {
    const { g, l, h, x0, x1, ft:FT } = this, H = [...this.p.holes].sort((a, b) => a.x-b.x), q = o.wall; if (!H.length) return this.band(o); let x = x0; const pier = (a, b, y0, y1) => { if (b-a < .004) return; g.use(q[1], q[0]).box(a, y0, -FT, b, y1, -.02, y0 > .1 ? 'ZY' : 'Zy'); this.hit(a, y0, -FT, b, y1, -.01, 'stone', { shell:true }); };
    for (const k of H) {
      const F = k.F, W2 = F.W ? F.W/2*k.sx : 1.5*k.sx, a = k.x-W2, b = k.x+W2, top = F.H*k.sy, X = v => k.x+v*k.sx, Y = v => v*k.sy; pier(x, Math.max(x0, a), 0, h); pier(Math.max(a, x0), Math.min(b, x1), top, h); x = Math.min(b, x1);
      for (const [p, r] of [[a, x0], [x1, b]]) if (r-p > .01) { g.use(q[1], q[0]).box(p, 0, -FT-.02, r, top, -FT, 'xXyY'); this.hit(p, 0, -FT-.05, r, top, -FT, 'stone', { shell:true }); }
      g.use(F.col, F.wood ? S.veneer : S.satin); for (const [u, v, s, t] of F.bars) g.box(X(u), Y(v), F.z-.034, X(s), Y(t), F.z+.004, F.gap ? '' : 'Z'); this.wins.push(Math.max(a, x0), .5*k.sy, Math.min(b, x1), top-.1);
      for (const [u, v, s, t] of F.walls || []) { g.use(q[1], q[0]).box(X(u), Y(v), -FT, X(s), Y(t), -.03, 'Z'); this.hit(X(u), Y(v), -FT, X(s), Y(t), -.01, 'stone', { shell:true }); } if (F.gap) { this.open(k, F, X, Y, top); continue; } for (const [u, v, s, t] of F.panes) this.panes.push({ hole:k, x:X((u+s)/2), y:Y((v+t)/2), z:F.wood ? -.085 : F.hz ? -.18 : -.10, w:(s-u)*k.sx, h:(t-v)*k.sy }); const D = (F.free ? [F.free] : F.doors).flatMap(d => [X(d[0]), X(d[1])]), da = Math.min(...D), db = Math.max(...D);
      const [z8, z9] = F.hz || [-.14, -.06]; this.hit(Math.max(a, x0-.3), 0, z8, da-.01, top, z9, 'glass', { thin:true, front:k }).hit(db+.01, 0, z8, Math.min(b, x1+.3), top, z9, 'glass', { thin:true, front:k }).hit(da, Y(F.doors[0][2])+.03, z8, db, top, z9, 'glass', { thin:true, front:k });
      for (const [u, v, t, z] of F.doors) {
        const i = this.doors.length, A = X(u), B = X(v), a0 = Math.min(A, B), b0 = Math.max(A, B), y1 = Y(t), dir = Math.sign(B-A), W = F.wood ? .09 : F.slide ? .036 : .052, bare = F.free, th = F.slide ? .015 : .021, lo = F.wood ? .52*k.sy : F.slide ? .10 : .11, e = (i+1)/255, P = B-dir*(F.pull || 0)*k.sx; if (i > 3 || bare) continue;
        g.use(F.col, F.wood ? S.veneer : S.satin, e); g.box(a0, .03, z-th, a0+W, y1, z+th).box(b0-W, .03, z-th, b0, y1, z+th).box(a0+W, y1-W-.01, z-th, b0-W, y1, z+th, 'xX').box(a0+W, .03, z-th, b0-W, lo, z+th, 'xX'); if (F.wood) g.tone(.86).box(a0+W+.03, .10, z-th-.006, b0-W-.03, lo-.05, z+th+.006); 
        if (F.pull) g.use(F.wood ? '#b08a48' : '#c9cbcc', S.metal, e); if (F.pull) for (const s of [-1, 1]) { const zz = z+s*.062; g.box(P-.011, .84*k.sy, zz-.011, P+.011, 1.42*k.sy, zz+.011).box(P-.008, .90*k.sy, Math.min(z, zz), P+.008, .916*k.sy, Math.max(z, zz), 'zZ').box(P-.008, 1.35*k.sy, Math.min(z, zz), P+.008, 1.366*k.sy, Math.max(z, zz), 'zZ'); } g.use(F.col, S.satin, 0);
        l.use('#aebcb8', S.matt, e).dim(.045); l.box(a0+W-.005, lo, z-.004, b0-W+.005, y1-W, z+.004, 'xXyY'); l.use('#aebcb8', S.matt, 0).dim(1); this.doors.push({ x:A, z, dir, a:a0, b:b0, h:y1, ang:0, hole:k, run:F.slide ? -dir*F.slide*k.sx : 0 }); this.panes.push({ hole:k, x:(a0+b0)/2, y:(lo+y1)/2, z, w:b0-a0-2*W, h:y1-lo-W, door:i });
      }
    }
    pier(x, x1, 0, h);
  }
  /** front of a shop in a mall: no door, glass on both sides of the opening */
  open(k, F, X, Y, top) {
    const { l } = this, [p, q] = F.gap; l.use('#aebcb8', S.matt, 0).dim(.05); for (const [u, v, s, t] of F.panes) l.box(X(u), Y(v), F.z-.018, X(s), Y(t), F.z-.010, 'xXyY'); l.dim(1); const w = F.W/2;
    for (const [u, s] of [[-w, p], [q, w]]) if (s-u > .03) this.hit(X(u), 0, -.09, X(s), top, .03, 'glass', { thin:true, front:k });
  }
  /** outer wall of an upper floor: windows from wall to wall. The house itself is not drawn meanwhile (B.hollow), so what one sees is the city */
  band(o) {
    const { g, l, h, x0, x1, w, r } = this, q = o.wall, c = o.frame || '#2b2d30', y0 = o.sill ?? .42, y1 = h-.22, n = Math.max(2, Math.round(w/1.45)); g.use(q[1], q[0]).box(x0, 0, -.16, x1, y0, -.02, 'xXyZ').box(x0, y1, -.16, x1, h, -.02, 'xXYZ'); g.use(c, S.satin).box(x0, y0, -.13, x1, y0+.05, -.05, 'xXy').box(x0, y1-.05, -.13, x1, y1, -.05, 'xXY'); for (let i = 0; i <= n; i++) { const x = x0+i*w/n; g.box(Math.max(x0, x-.028), y0+.05, -.13, Math.min(x1, x+.028), y1-.05, -.05, 'yY'); }
    l.use('#a8c0c6', S.gloss).dim(.05).box(x0+.02, y0+.05, -.092, x1-.02, y1-.05, -.088, 'xXyY'); l.dim(1); for (let i = 0; i < n; i++) { const u = r(), k = u < .45 ? 0 : u < .8 ? .25+r()*.3 : .6+r()*.7; if (!k) continue; g.use(o.blind || '#e4e1d8', S.matt).box(x0+i*w/n+.04, y1-.05-k, -.150, x0+(i+1)*w/n-.04, y1-.03, -.145, 'xXY').box(x0+i*w/n+.04, y1-.07-k, -.155, x0+(i+1)*w/n-.04, y1-.05-k, -.14); }
    this.wins.push(x0+.04, y0, x1-.04, y1); this.hit(x0-.3, 0, -.16, x1+.3, h, .1, 'glass', { shell:true });
  }
  /** x range in front of the doors that has to stay free, for one opening or for all */
  way(i) { return i === undefined ? [Math.min(...this.gaps.map(d => d[0])), Math.max(...this.gaps.map(d => d[1]))] : this.gaps[i]; }
  // ------------------------------------------------------------------ at the end
  /** grid of cells of .25 m where people can walk: 1 = blocked */
  /** R = how wide a walker is: .19 for the people of the shop, .31 for the player */
  grid(R = .19) {
    const nx = this.nx = Math.ceil(this.w/CELL), nz = this.nz = Math.ceil(this.d/CELL)+4, a = new Uint8Array(nx*nz); for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const x = this.x0+(i+.5)*this.w/nx, z = .75-(j+.5)*CELL; if (R > .25 && z > 0 || !this.gaps.length && z > -.16-R || x < this.x0+R-.03 || x > this.x1-R+.03 || z < this.z0+R-.03) a[j*nx+i] = 1; }
    for (const q of this.hits) { if (q.shell && !(q.y-q.hy < .1 && q.z+q.hz > -.05 && q.hx < 2) || q.floor || q.y-q.hy > (R > .25 ? 1.8 : 1.5) || q.y+q.hy < .12) continue; const c = Math.cos(q.yaw), s = Math.sin(q.yaw), B = Math.hypot(q.hx, q.hz)+R, X = v => Math.floor((v-this.x0)/this.w*nx), Z = v => Math.floor((.75-v)/CELL); for (let j = Math.max(0, Z(q.z+B)); j <= Math.min(nz-1, Z(q.z-B)); j++) for (let i = Math.max(0, X(q.x-B)); i <= Math.min(nx-1, X(q.x+B)); i++) { const x = this.x0+(i+.5)*this.w/nx-q.x, z = .75-(j+.5)*CELL-q.z, u = Math.abs(x*c-z*s)-q.hx, v = Math.abs(x*s+z*c)-q.hz; if (Math.max(u, v, 0) === 0 || Math.hypot(Math.max(u, 0), Math.max(v, 0)) < R) a[j*nx+i] = 1; } }
    return this.cells = a;
  }
}
/** short ways through a room on its grid; points in room space */
export class Ways {
  constructor(m) { this.x0 = m.x0; this.w = m.w; this.nx = m.nx; this.nz = m.nz; this.a = m.cells; }
  cell(x, z) { return [clamp(Math.floor((x-this.x0)/this.w*this.nx), 0, this.nx-1), clamp(Math.floor((.75-z)/CELL), 0, this.nz-1)]; }
  pos(k) { return [this.x0+(k%this.nx+.5)*this.w/this.nx, .75-(Math.floor(k/this.nx)+.5)*CELL]; }
  open(x, z) { const [i, j] = this.cell(x, z); return !this.a[j*this.nx+i]; }
  /** is there a free cell within r metres? */
  near(x, z, r) { const k = this.free(x, z); if (k < 0) return false; const q = this.pos(k); return Math.hypot(q[0]-x, q[1]-z) < r; }
  /** nearest cell that is free */
  free(x, z) { const [i, j] = this.cell(x, z); let b = -1, d = 1e9; for (let r = 0; r < 7 && b < 0; r++) for (let v = -r; v <= r; v++) for (let u = -r; u <= r; u++) { if (Math.max(Math.abs(u), Math.abs(v)) !== r) continue; const I = i+u, J = j+v; if (I < 0 || J < 0 || I >= this.nx || J >= this.nz || this.a[J*this.nx+I]) continue; const p = this.pos(J*this.nx+I), q = (p[0]-x)**2+(p[1]-z)**2; if (q < d) { d = q; b = J*this.nx+I; } } return b; }
  /** [[x, z], ...] from one point to the other, null when there is no way */
  find(x0, z0, x1, z1) {
    const { nx, nz, a } = this, s = this.free(x0, z0), t = this.free(x1, z1); if (s < 0 || t < 0) return null; const n = nx*nz, D = new Float32Array(n).fill(1e9), P = new Int32Array(n).fill(-1), Q = [t]; D[t] = 0;
    for (let h = 0; h < Q.length; h++) { const k = Q[h], i = k%nx, j = (k-i)/nx; if (k === s) break; for (let v = -1; v < 2; v++) for (let u = -1; u < 2; u++) { if (!u && !v) continue; const I = i+u, J = j+v; if (I < 0 || J < 0 || I >= nx || J >= nz) continue; const m = J*nx+I; if (a[m] || u && v && (a[j*nx+I] || a[J*nx+i])) continue; const c = D[k]+(u && v ? 1.42 : 1); if (c < D[m]-.01) { D[m] = c; P[m] = k; Q.push(m); } } }
    if (P[s] < 0 && s !== t) return null; const L = []; for (let k = s; k >= 0; k = k === t ? -1 : P[k]) L.push(this.pos(k)); const out = []; let i = 0; while (i < L.length-1) { let j = L.length-1; while (j > i+1 && !this.sees(L[i], L[j])) j--; out.push(L[j]); i = j; } out.push([x1, z1]); return out;
  }
  sees(a, b) { const n = Math.ceil(Math.hypot(b[0]-a[0], b[1]-a[1])/.12); for (let i = 1; i < n; i++) if (!this.open(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n)) return false; return true; }
}
