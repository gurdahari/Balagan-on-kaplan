// What a driver of the traffic knows: the line he is going to drive, what stands or moves on it, who goes first where two lines cross, and the way through a crossing that keeps the whole vehicle on the road and off the posts.
// cars.js asks: turn (once per crossing), point (where to steer to), ahead (gap and speed of what is on the line), first (gap to the crossing where he has to wait).
import { clamp, wrap, smooth } from '../core/util.js';
import { GR } from '../phys/world.js';
const STEP = 2.4, MAX = 15, { hypot, abs, sin, cos, atan2, min, max, tan } = Math, RANK = { trunk:6, primary:5, secondary:4, tertiary:3, unclassified:2, residential:2, living_street:1, service:0 }, rank = l => RANK[l.cls.replace('_link', '')] ?? 2;
export class Drivers {
  constructor(K) { this.K = K; this.g = K.g; this.turns = new Map(); this.a = {}; this.b = {}; this.hit = { d:0, v:0 }; }
  // ------------------------------------------------------------------ the way through a turn
  /** the curve from lane i of l to lane m of n for a car or a long vehicle: { P [x, z ...] every half metre, len, a = metres on l, b = metres on n }. Several curves are driven in thought, the one that touches least is kept */
  turn(l, i, n, m, big) {
    const k = ((l.id*4096+n.id)*8+i)*16+m*2+(big ? 1 : 0); let T = this.turns.get(k); if (T !== undefined) return T; const G = this.g.graph, a = min(big ? 13 : 9, l.len*.5), b = min(big ? 13 : 9, n.len*.5), A = G.at(l, l.len-a, l.off[i], {}), B = G.at(n, b, n.off[m], {}), D = A.dx*B.dz-A.dz*B.dx, t = wrap(B.yaw-A.yaw); let u = abs(D) > .2 ? ((B.x-A.x)*B.dz-(B.z-A.z)*B.dx)/D : -1, w = abs(D) > .2 ? ((B.x-A.x)*A.dz-(B.z-A.z)*A.dx)/D : 1; const ch = hypot(B.x-A.x, B.z-A.z); if (u < 1 || w > -1 || u > ch*1.6 || -w > ch*1.6) { u = ch*.55; w = -u; } // corner where the two lanes would meet
    const cx = (A.x+A.dx*u+B.x+B.dx*w)/2, cz = (A.z+A.dz*u+B.z+B.dz*w)/2, mx = (A.x+B.x)/2, mz = (A.z+B.z)/2, q = hypot(cx-mx, cz-mz), ox = q > .3 ? (cx-mx)/q : -A.dz*Math.sign(t), oz = q > .3 ? (cz-mz)/q : A.dx*Math.sign(t), here = this.g.ground.surface(cx, cz) !== 255, posts = here ? this.posts(cx, cz, ch/2+9, A.y ?? 0) : []; T = null; // a quarter that is not there yet: the plain curve, asked again later
    for (const cut of big ? [0, 1.2, 2.4, 3.6, -1] : [0, .7, -.7, 1.4, -1.4, 2.1, 2.8]) {
      const P = []; let px = A.x, pz = A.z, L = 0, over = 0; P.push(px, pz); for (let j = 1; j <= 60; j++) { const e = j/60, f = 1-e, c0 = f*f*f, c1 = 3*f*f*e, c2 = 3*f*e*e, c3 = e*e*e, s = sin(e*Math.PI)**2*cut, x = c0*A.x+c1*(A.x+A.dx*u*.66)+c2*(B.x+B.dx*w*.66)+c3*B.x+ox*s, z = c0*A.z+c1*(A.z+A.dz*u*.66)+c2*(B.z+B.dz*w*.66)+c3*B.z+oz*s, d = hypot(x-px, z-pz); let at = .5-over; while (at <= d) { P.push(px+(x-px)*at/d, pz+(z-pz)*at/d); at += .5; } over = (over+d)%.5; L += d; px = x; pz = z; }
      const W = { l, n, i, m, a, b, P:new Float32Array(P), len:P.length/4-.5, cut, big, v:(abs(t) > 1 ? 5.2 : abs(t) > .5 ? 6.4 : abs(t) > .3 ? 8.5 : 11)*(big ? .8 : 1), c:0 }; W.c = here ? this.drive(W, A, posts) : 0; if (!T || W.c < T.c-.05) T = W; if (T.c === 0) break;
    }
    if (here) this.turns.set(k, T); return T;
  }
  /** can he take this turn without touching anything? */
fits(c, l, n, t) { const i = min(c.lane, l.off.length-1), k = l.off.length, q = n.off.length, m = t < -.6 ? q-1 : t > .6 ? 0 : min(q-1, Math.round(i/max(1, k-1)*(q-1))); if (abs(t) < .3) { const G = this.g.graph, A = G.at(l, l.len, l.off[i], this.a), B = G.at(n, 0, n.off[m], this.b); if (abs((B.x-A.x)*-A.dz+(B.z-A.z)*A.dx) < .8) return true; } return this.turn(l, i, n, m, this.K.extra(c) > 1.2).c < 3; }
  /** posts, trunks, benches near a crossing: [x, z, radius] */
  posts(x, z, r, y) { const L = [], S = this.g.phys.scells; for (let i = Math.floor((x-r)/64); i <= Math.floor((x+r)/64); i++) for (let j = Math.floor((z-r)/64); j <= Math.floor((z+r)/64); j++) for (const e of S.get(i*4096+j)?.l || []) if (!e.off && abs(e.a[0]-x) < r && abs(e.a[2]-z) < r && e.a[1]-e.a[4] < y+1.6 && e.a[1]+e.a[4] > y+.25) L.push(e.a[0], e.a[2], e.kind === 'cyl' ? e.a[3] : min(.7, hypot(e.a[3], e.a[5])*.8)); return L; }
  /** drives the curve in thought with the same steering as in the street: 3 for every post in the way, 2 for a wall, a little for every wheel on the pavement */
  drive(W, A, posts) {
    const S = this.g.ground, P = this.g.phys, big = W.big, wb = big ? 6 : 2.7, hl = big ? 6 : 2.25, hw = big ? 1.27 : .92, o = this.a, road = c => c < 2 || c === 35; let yaw = A.yaw, rx = A.x-sin(yaw)*wb/2, rz = A.z-cos(yaw)*wb/2, u = 0, c = 0; const y = this.g.city.T(A.x, A.z)+.9;
    for (let n = 0; n < 90 && u < W.len-1; n++) { const x = rx+sin(yaw)*wb/2, z = rz+cos(yaw)*wb/2; u = this.along(W, u, x, z); this.on(W, u+(big ? 4.6 : 4.2), o); const dx = o.x-x, dz = o.z-z, D = hypot(dx, dz) || 1, st = clamp(atan2(2*wb*sin(wrap(atan2(dx, dz)-yaw)), D), -.62, .62); yaw += tan(st)/wb*.5; const s = sin(yaw), k = cos(yaw); rx += s*.5; rz += k*.5; const X = rx+s*wb/2, Z = rz+k*wb/2;
      for (let i = 0; i < posts.length; i += 3) { const ex = posts[i]-X, ez = posts[i+1]-Z, f = abs(ex*s+ez*k)-hl, q = abs(ex*k-ez*s)-hw, r = posts[i+2]; if (f < r+.05 && q < r+.10) c += 3; else if (f < r+.1 && q < r+.35) c += .4; }
      for (let f = -hl+.3; f <= hl; f += (hl*2-.6)/4) for (const e of [-hw, hw]) if (!road(S.surface(X+s*f+k*e, Z+k*f-s*e))) c += .06; if (n%2) for (const e of [1, -1]) if (P.cast(X, y, Z, k*e, 0, -s*e, hw+.12, GR.static) < hw+.12) c += 2;
    } return c;
  }
  on(T, u, out) { const P = T.P, n = P.length/2-1, q = clamp(u*2, 0, n), i = min(n-1, q|0), f = q-i; out.x = P[i*2]+(P[i*2+2]-P[i*2])*f; out.z = P[i*2+1]+(P[i*2+3]-P[i*2+1])*f; return out; }
  /** how far along the curve somebody at (x, z) is, searched forward from u */
  along(T, u, x, z) { const P = T.P, n = P.length/2-1; let i = max(0, u*2-2|0), b = 1e9, at = i; for (const e = min(n, i+14); i <= e; i++) { const d = (P[i*2]-x)**2+(P[i*2+1]-z)**2; if (d < b) { b = d; at = i; } } return at/2; }
  // ------------------------------------------------------------------ the line
  /** once per tick: takes up the curve of the next crossing, notes how far he is on it */
  track(c) { const l = c.link, n = c.nextLink; let T = c.tw; if (T) { if (T.l === l) { if (T.n !== n || T.i !== c.lane || T.m !== min(c.nextLane, n.off.length-1)) T = c.tw = null; else c.tu = c.s > l.len-T.a ? this.along(T, max(0, c.tu), c.x, c.z) : -1; } else if (T.n !== l || (c.tu = this.along(T, max(0, c.tu), c.x, c.z)) > T.len-.6) T = c.tw = null; } if (!T && n && l.len-c.s < 32 && this.bent(c, l, n)) { c.tw = this.turn(l, c.lane, n, min(c.nextLane, n.off.length-1), this.K.extra(c) > 1.2); c.tu = c.s > l.len-c.tw.a ? this.along(c.tw, 0, c.x, c.z) : -1; } }
  /** does the way bend, or does the lane go on somewhere to the side? asked once per street and lane */
  bent(c, l, n) { if (abs(c.turn) > .3) return true; if (c.bl === l && c.bi === c.lane && c.bn === n) return c.bb; const G = this.g.graph, A = G.at(l, l.len, l.off[c.lane], this.a), B = G.at(n, 0, n.off[min(c.nextLane, n.off.length-1)], this.b); c.bl = l; c.bi = c.lane; c.bn = n; return c.bb = abs((B.x-A.x)*-A.dz+(B.z-A.z)*A.dx) > .8; }
  /** the point d metres ahead on the line he drives */
  point(c, d, out) {
    const G = this.g.graph, T = c.tw; let l = c.link, s = c.s+d, k = c.lane; if (T) { if (c.tu >= 0) { if (c.tu+d < T.len) return this.on(T, c.tu+d, out); s = T.b+c.tu+d-T.len; l = T.n; k = T.m; } else if (s > l.len-T.a) { const u = s-l.len+T.a; if (u < T.len) return this.on(T, u, out); s = T.b+u-T.len; l = T.n; k = T.m; } } else if (s > l.len && c.nextLink) { s -= l.len; l = c.nextLink; k = min(c.nextLane, l.off.length-1); }
    s = min(s, l.len); return G.at(l, s, l.off[k]+(c.dodge || 0)+this.swerve(l, k, s), out);
  }
  /** a post or a trunk stands in the lane: a little to the side while passing it */
  swerve(l, k, s) { const L = l.posts ||= this.inLane(l); if (!L) return 0; let o = 0; for (let i = 0; i < L.length; i += 3) if (L[i] === k) { const d = abs(s-L[i+1]); if (d < 16) o += L[i+2]*(1-smooth(5, 16, d)); } return o; }
  inLane(l) { const L = [], G = this.g.graph, S = this.g.ground, e = l.P[l.P.length-1], m = G.at(l, l.len/2, 0, this.a); if (S.surface(m.x, m.z) === 255 || S.surface(l.P[0][0], l.P[0][2]) === 255 || S.surface(e[0], e[2]) === 255) return null; const P = this.posts(m.x, m.z, l.len/2+3, m.y); for (let j = 0; j < P.length; j += 3) { const q = G.project(l, P[j], P[j+1]); if (q.d > 14 || q.s < 4 || q.s > l.len-4) continue; l.off.forEach((o, k) => { const e = q.o-o, n = 1.12+P[j+2]-abs(e); if (n > .1) L.push(k, q.s, (e > 0 ? -1 : 1)*n); }); } return L; }
  half(c) { return c.hl_ ??= this.K.L.model(c.type).len/2; }
  wide(c) { return c.hw_ ??= this.K.L.model(c.type).wid/2; }
  /** the line as points every STEP metres, as far as he has to look */
  way(c) { const W = c.way ||= new Float32Array(MAX*2), n = c.wn = min(MAX, 4+Math.ceil((c.speed*1.9+this.half(c))/STEP)), o = this.b; W[0] = c.x; W[1] = c.z; for (let i = 1; i < n; i++) { this.point(c, i*STEP, o); W[i*2] = o.x; W[i*2+1] = o.z; } return W; }
  // ------------------------------------------------------------------ what is on it
  /** something round at (x, z): is it on the line? Keeps the nearest */
  see(c, x, z, vx, vz, r) {
    const W = c.way, n = c.wn, lim = (n*STEP+3)**2, H = this.hit; if ((x-c.x)**2+(z-c.z)**2 > lim) return; const w = r+this.wide(c)+(vx*vx+vz*vz > .6 ? .22 : .06); for (let i = 0; i < n-1; i++) { const ax = W[i*2], az = W[i*2+1], bx = W[i*2+2]-ax, bz = W[i*2+3]-az, L = bx*bx+bz*bz || 1e-6, t = ((x-ax)*bx+(z-az)*bz)/L; if (t < 0 && !i || t > 1.3) continue; const q = clamp(t, 0, 1), dx = x-ax-bx*q, dz = z-az-bz*q; if (dx*dx+dz*dz > w*w) continue; const d = max(.1, (i+q)*STEP-this.half(c)-r*.9); if (d < H.d) { const l = Math.sqrt(L); H.d = d; H.v = max(0, (vx*bx+vz*bz)/l); } return; }
  }
  /** the nearest thing on the line that is not in the list of the own lane: { d gap, v its speed } or null */
  ahead(c) {
    const H = this.hit, g = this.g, p = g.player; H.d = 1e9; H.v = 0; this.way(c); if (p) { const v = p.car?.v; if (p.car !== c) { if (v) this.body(c, p.car, v); else this.see(c, p.x, p.z, 0, 0, .3); } }
    for (const o of this.K.active) { if (o === c || o.gone || o === p?.car || o.link === c.link && o.lane === c.lane && o.ai || o.slot !== undefined && !o.moved) continue; const v = o.v; if (!v) continue; if ((v.x-c.x)**2+(v.z-c.z)**2 > 2200) continue; this.body(c, o, v); if (o.piled && !c.whim) this.see(c, v.x-sin(c.yaw)*5, v.z-cos(c.yaw)*5, 0, 0, .85); }
    this.zip(c, H); g.people?.block?.(c, this.man ||= (x, z, v, r) => this.see(this.now, x, z, 0, 0, r), this.now = c); return H.d < 1e9 ? H : null;
  }
  /** two lanes become one: whoever is behind lets the other in, the nearer the place the bigger the gap */
  zip(c, H) { const l = c.link, n = c.nextLink, left = l.len-c.s; if (!n || l.off.length < 2 || left > 50) return; const m = min(c.nextLane, n.off.length-1); for (let i = 0; i < l.off.length; i++) if (i !== c.lane) for (const o of l.cars[i]) { if (o.nextLink !== n || min(o.nextLane, n.off.length-1) !== m || o.s < c.s-.01 || abs(o.s-c.s) <= .01 && o.id < c.id) continue; const d = max(.4, o.s-c.s-this.half(o)-this.half(c)+max(0, left-10)*.4); if (d < H.d) { H.d = d; H.v = o.speed || 0; } } }
  /** a vehicle is a row of circles */
  body(c, o, v) { const w = this.wide(o), e = max(0, this.half(o)-w), n = Math.ceil(e/w); for (let i = -n; i <= n; i++) { const f = n ? e*i/n : 0; this.see(c, v.x+v.fx*f, v.z+v.fz*f, v.vx, v.vz, w); } }
  // ------------------------------------------------------------------ who goes first
  /** has c to let o pass? sides and classes as on the road: who is already in the crossing, green before red, straight before turning, the bigger street, then who comes from the right */
  gives(c, o, inO) {
    const l = c.link, k = o.link, G = this.g.graph; if (inO) return true; if (k.sig >= 0 && G.light(k) === 2 && !o.nolight) return false; const tc = c.nextLink ? c.turn : 0, to = o.nextLink ? o.turn : 0, left = tc > .3, lo = to > .3; if (l.sig >= 0 && k.sig >= 0) { if (left !== lo) return left; return c.id > o.id; }
    const a = rank(l), b = rank(k); if (a !== b) return a < b; const face = abs(wrap(o.yaw-c.yaw)); if (face > 2.3) { if (left !== lo) return left; return c.id > o.id; } const side = (o.x-c.x)*-cos(c.yaw)+(o.z-c.z)*sin(c.yaw); return side > 0;
  }
  /** metres until he has to stand because somebody else goes first, or 1e9 */
  first(c, dt) {
    const l = c.link, left = l.len-c.s, hl = this.half(c); if (c.whim || !c.nextLink || left > 24 || left < .6 && !c.tw || c.bold > this.g.time) { c.wait = 0; return 1e9; } const inC = c.tu >= 0 && c.s > l.len-3 || c.tw && c.tw.n === l; if (inC) return 1e9; const W = c.way, n = c.wn; let best = 1e9;
    for (const o of this.K.active) { if (o === c || !o.ai || !o.v || o.whim || !o.way || o.link === l && o.lane === c.lane || !o.link || (o.x-c.x)**2+(o.z-c.z)**2 > 1700) continue; const inO = o.tw && o.tw.n === o.link || o.link.a === l.b && o.s < 7, V = o.way, m = o.wn; if (!inO && (o.link.b !== l.b || o.link === l)) continue; let di = -1, dj = 0; for (let i = max(1, (left-2)/STEP|0); i < n && di < 0; i++) for (let j = 0; j < m; j++) if ((W[i*2]-V[j*2])**2+(W[i*2+1]-V[j*2+1])**2 < 5.8) { di = i*STEP; dj = j*STEP; break; } if (di < 0) continue;
      if (inO && dj < 1 && o.link === c.nextLink) continue; const tc = di/max(3, c.speed), to = dj/max(1.2, o.speed); if (to > tc+2.6 && !inO || to < tc-3.4) continue; if (!this.gives(c, o, inO)) continue; const d = min(di-hl-2.3, max(left-hl*.5, .1)); if (d < c.speed*c.speed/13) continue; if (d < best) best = d; }
    if (best < 1e9 && c.speed < .5) { c.wait = (c.wait || 0)+dt; if (c.wait > 6+c.id%5) { c.bold = this.g.time+5; c.wait = 0; } } else if (best === 1e9) c.wait = 0; return best;
  }
}
