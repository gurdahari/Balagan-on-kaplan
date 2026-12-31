// What a driver of the traffic knows: the line he is going to drive, what stands or moves on it, who goes first where two lines cross, and the way through a crossing that keeps the whole vehicle on the road and off the posts.
// cars.js asks: turn (once per crossing), point (where to steer to), ahead (gap and speed of what is on the line), first (gap to the crossing where he has to wait).
import { clamp, wrap, smooth } from '../core/util.js';
import { GR } from '../phys/world.js';
const STEP = 2.4, MAX = 15, NEED = ['ground', 'props', 'trunks', 'masts', 'signals', 'parked', 'solid'], { hypot, abs, sin, cos, atan2, min, max, tan } = Math, RANK = { trunk:6, primary:5, secondary:4, tertiary:3, unclassified:2, residential:2, living_street:1, service:0 }, rank = l => RANK[l.cls.replace('_link', '')] ?? 2;
export class Drivers {
  constructor(K) { this.K = K; this.g = K.g; this.turns = new Map(); this.a = {}; this.b = {}; this.hit = { d:0, v:0, o:null }; this.who = null; }
  /** streets that lead nowhere: at their end one could only turn round on the spot. Traffic keeps out of them */
  dead(l) { if (!this.ends) { const G = this.g.graph, E = this.ends = new Set(), L = G.links.filter(l => l.go).map(l => [l, l.next.filter(n => n.go && abs(wrap(G.at(n, 0, 0, this.a).yaw-G.at(l, l.len, 0, this.b).yaw)) < 2.7)]); for (let more = true; more;) { more = false; for (const [l, N] of L) if (!E.has(l) && N.every(n => E.has(n))) { E.add(l); more = true; } } } return this.ends.has(l); }
  // ------------------------------------------------------------------ the way through a turn
  /** the curve from lane i of l to lane m of n for a car or a long vehicle: { P [x, z ...] every half metre, len, a = metres on l, b = metres on n }. Several curves are driven in thought, the one that touches least is kept */
  turn(l, i, n, m, big) {
    const k = ((l.id*4096+n.id)*8+i)*16+m*2+(big ? 1 : 0); let T = this.turns.get(k); if (T !== undefined) return T; const G = this.g.graph, a = min(big ? 13 : 9, l.len*.5), b = min(big ? 13 : 9, n.len*.5), hw = big ? 1.27 : .92, A = G.at(l, l.len-a, l.off[i]+this.swerve(l, i, l.len-a, hw), {}), B = G.at(n, b, n.off[m]+this.swerve(n, m, b, hw), {}), D = A.dx*B.dz-A.dz*B.dx, t = wrap(B.yaw-A.yaw); let u = abs(D) > .2 ? ((B.x-A.x)*B.dz-(B.z-A.z)*B.dx)/D : -1, w = abs(D) > .2 ? ((B.x-A.x)*A.dz-(B.z-A.z)*A.dx)/D : 1; const ch = hypot(B.x-A.x, B.z-A.z); if (u < 1 || w > -1 || u > ch*1.6 || -w > ch*1.6) { u = ch*.55; w = -u; } // corner where the two lanes would meet
    const cx = (A.x+A.dx*u+B.x+B.dx*w)/2, cz = (A.z+A.dz*u+B.z+B.dz*w)/2, mx = (A.x+B.x)/2, mz = (A.z+B.z)/2, q = hypot(cx-mx, cz-mz), ox = q > .3 ? (cx-mx)/q : -A.dz*Math.sign(t), oz = q > .3 ? (cz-mz)/q : A.dx*Math.sign(t), here = this.there(cx, cz), posts = here ? this.posts(cx, cz, ch/2+9, A.y ?? 0) : []; T = null; // a quarter that is not there yet: the plain curve, asked again later
    for (const cut of big ? [0, 1.2, 2.4, 3.6, -1] : [0, .7, -.7, 1.4, -1.4, 2.1, 2.8]) {
      const P = []; let px = A.x, pz = A.z, L = 0, over = 0; P.push(px, pz); for (let j = 1; j <= 60; j++) { const e = j/60, f = 1-e, c0 = f*f*f, c1 = 3*f*f*e, c2 = 3*f*e*e, c3 = e*e*e, s = sin(e*Math.PI)**2*cut, x = c0*A.x+c1*(A.x+A.dx*u*.66)+c2*(B.x+B.dx*w*.66)+c3*B.x+ox*s, z = c0*A.z+c1*(A.z+A.dz*u*.66)+c2*(B.z+B.dz*w*.66)+c3*B.z+oz*s, d = hypot(x-px, z-pz); let at = .5-over; while (at <= d) { P.push(px+(x-px)*at/d, pz+(z-pz)*at/d); at += .5; } over = (over+d)%.5; L += d; px = x; pz = z; }
      const W = { l, n, i, m, a, b, P:new Float32Array(P), len:P.length/4-.5, cut, big, v:(abs(t) > 1 ? 5.2 : abs(t) > .5 ? 6.4 : abs(t) > .3 ? 8.5 : 11)*(big ? .8 : 1), c:0 }; W.c = here ? this.drive(W, A, posts) : 0; if (!T || W.c < T.c-.05) T = W; if (T.c === 0) break;
    }
    if (here) this.turns.set(k, T); return T;
  }
  /** can he take this turn without touching anything? */
  fits(c, l, n, t) { if (this.K.extra(c) > 1.2 && this.slow(n).pin) return false; const i = min(c.lane, l.off.length-1), k = l.off.length, q = n.off.length, m = t < -.6 ? q-1 : t > .6 ? 0 : min(q-1, Math.round(i/max(1, k-1)*(q-1))); if (abs(t) < .3) { const G = this.g.graph, A = G.at(l, l.len, l.off[i], this.a), B = G.at(n, 0, n.off[m], this.b); if (abs((B.x-A.x)*-A.dz+(B.z-A.z)*A.dx) < .8) return true; } return this.turn(l, i, n, m, this.K.extra(c) > 1.2).c < 3; }
  /** has everything arrived that stands at this place? */
  there(x, z) { const Q = this.g.quarters, q = Q?.map.get(Math.floor(x/256)*4096+Math.floor(-z/256)); return !!q && NEED.every(n => q.on.has(n)); }
  /** posts, trunks, benches, parked cars near a place: [x, z, radius] */
  posts(x, z, r, y) { const L = [], S = this.g.phys.scells; for (let i = Math.floor((x-r)/64); i <= Math.floor((x+r)/64); i++) for (let j = Math.floor((z-r)/64); j <= Math.floor((z+r)/64); j++) for (const e of S.get(i*4096+j)?.l || []) if (!e.off && abs(e.a[0]-x) < r && abs(e.a[2]-z) < r && e.a[1]-e.a[4] < y+1.6 && e.a[1]+e.a[4] > y+.25) {
      if (e.kind === 'cyl') { L.push(e.a[0], e.a[2], e.a[3]); continue; } const X = e.a[3] > e.a[5], b = max(e.a[3], e.a[5]), w = max(.12, min(e.a[3], e.a[5])), n = min(3, Math.ceil((b-w)/w/1.4)), dx = X ? cos(e.yaw || 0) : sin(e.yaw || 0), dz = X ? -sin(e.yaw || 0) : cos(e.yaw || 0); for (let k = -n; k <= n; k++) { const f = n ? (b-w)*k/n : 0; L.push(e.a[0]+dx*f, e.a[2]+dz*f, w); } // a bench is a row of circles
    }
    const K = this.K.cell; for (let i = Math.floor((x-r)/64); i <= Math.floor((x+r)/64); i++) for (let j = Math.floor((z-r)/64); j <= Math.floor((z+r)/64); j++) for (const c of K.get(i*4096+j) || []) { if (abs(c.x-x) > r || abs(c.z-z) > r || abs(c.y-y) > 2) continue; const m = this.K.L.model(c.type), w = m.wid/2, b = m.len/2-w, s = sin(c.yaw), k = cos(c.yaw); for (const f of [-b, 0, b]) L.push(c.x+s*f, c.z+k*f, w); } return L; }
  /** drives the curve in thought with the same steering as in the street: 3 for every post in the way, 2 for a wall, a little for every wheel on the pavement */
  drive(W, A, posts) {
    const S = this.g.ground, P = this.g.phys, big = W.big, wb = big ? 6 : 2.7, hl = big ? 6 : 2.25, hw = big ? 1.27 : .92, o = this.a, road = c => c < 2 || c === 35; let yaw = A.yaw, rx = A.x-sin(yaw)*wb/2, rz = A.z-cos(yaw)*wb/2, u = 0, c = 0; const y = this.g.city.T(A.x, A.z)+.9;
    for (let n = 0; n < 90 && u < W.len-1; n++) { const x = rx+sin(yaw)*wb/2, z = rz+cos(yaw)*wb/2; u = this.along(W, u, x, z); this.on(W, u+(big ? 4.6 : 4.2), o); const dx = o.x-x, dz = o.z-z, D = hypot(dx, dz) || 1, st = clamp(atan2(2*wb*sin(wrap(atan2(dx, dz)-yaw)), D), -.62, .62); yaw += tan(st)/wb*.5; const s = sin(yaw), k = cos(yaw); rx += s*.5; rz += k*.5; const X = rx+s*wb/2, Z = rz+k*wb/2;
      for (let i = 0; i < posts.length; i += 3) { const ex = posts[i]-X, ez = posts[i+1]-Z, f = abs(ex*s+ez*k)-hl, q = abs(ex*k-ez*s)-hw, r = posts[i+2]; if (f < r+.05 && q < r+.28) c += 3; else if (f < r+.1 && q < r+(big ? .5 : .35)) c += .4; }
      for (let f = -hl+.3; f <= hl; f += (hl*2-.6)/4) for (const e of [-hw, hw]) if (!road(S.surface(X+s*f+k*e, Z+k*f-s*e))) c += .06; if (n%2) for (const e of [1, -1]) if (P.cast(X, y, Z, k*e, 0, -s*e, hw+.12, GR.static) < hw+.12) c += 2;
    } return c;
  }
  on(T, u, out) { const P = T.P, n = P.length/2-1, q = clamp(u*2, 0, n), i = min(n-1, q|0), f = q-i; out.x = P[i*2]+(P[i*2+2]-P[i*2])*f; out.z = P[i*2+1]+(P[i*2+3]-P[i*2+1])*f; return out; }
  /** how far along the curve somebody at (x, z) is, searched forward from u */
  along(T, u, x, z) { const P = T.P, n = P.length/2-1; let i = max(0, u*2-2|0), b = 1e9, at = i; for (const e = min(n, i+14); i <= e; i++) { const d = (P[i*2]-x)**2+(P[i*2+1]-z)**2; if (d < b) { b = d; at = i; } } return at/2; }
  // ------------------------------------------------------------------ the line
  /** once per tick: takes up the curve of the next crossing (and of the one right behind it), notes how far he is on it */
  track(c) {
    const l = c.link, n = c.nextLink, m = n ? min(c.nextLane, n.off.length-1) : 0; let T = c.tw; if (T && T.n === l) { c.tu = this.along(T, max(0, c.tu), c.x, c.z); if (c.tu > T.len-.6) { T = c.tw = c.t2w; c.t2w = null; c.tu = -1; } } else if (T && T.l !== l) T = c.tw = c.t2w = null;
    const N = T && T.n === l ? c.t2w : T; if (N && (N.l !== l || N.n !== n || N.i !== c.lane || N.m !== m)) { if (N === T) T = c.tw = null; else c.t2w = null; } if (n && !(T && T.n === l ? c.t2w : T) && l.len-c.s < 32 && (c.rider || this.bent(c, l, n))) { const K = c.rider ? this.g.town.riders.curve(l, n) : this.turn(l, c.lane, n, m, this.K.extra(c) > 1.2); if (T) c.t2w = K; else { T = c.tw = K; c.tu = -1; } }
    if (T && T.l === l) c.tu = c.s > l.len-T.a ? this.along(T, max(0, c.tu), c.x, c.z) : -1;
  }
  /** does the way bend, or does the lane go on somewhere to the side? asked once per street and lane */
  bent(c, l, n) { if (abs(c.turn) > .3) return true; if (c.bl === l && c.bi === c.lane && c.bn === n) return c.bb; const G = this.g.graph, A = G.at(l, l.len, l.off[c.lane], this.a), B = G.at(n, 0, n.off[min(c.nextLane, n.off.length-1)], this.b); c.bl = l; c.bi = c.lane; c.bn = n; return c.bb = abs((B.x-A.x)*-A.dz+(B.z-A.z)*A.dx) > .8; }
  /** the point d metres ahead on the line he drives */
  point(c, d, out) {
    let T = c.tw, l = c.link, s = c.s+d, k = c.lane; if (T && c.tu >= 0) { const u = c.tu+d; if (u < T.len) return this.on(T, u, out); s = T.b+u-T.len; l = T.n; k = T.m; T = c.t2w && c.t2w.l === l ? c.t2w : null; }
    if (T && s > l.len-T.a) { const u = s-l.len+T.a; if (u < T.len) return this.on(T, u, out); s = T.b+u-T.len; l = T.n; k = T.m; } else if (s > l.len && l === c.link && c.nextLink) { s -= l.len; l = c.nextLink; k = min(c.nextLane, l.off.length-1); }
    s = min(s, l.len); return this.g.graph.at(l, s, c.rider ? this.g.town.riders.side(l, s)+(c.rider.out || 0) : l.off[k]+(c.dodge || 0)+(c.lat || 0)+this.swerve(l, k, s, this.wide(c)), out);
  }
  /** bends inside a street: [s, speed there ...]; pin = nothing for a bus */
  slow(l) {
    if (l.slow) return l.slow; const L = l.slow = [], P = l.P, S = l.S, B = P.map((p, i) => i && i < P.length-1 ? wrap(atan2(P[i+1][0]-p[0], P[i+1][2]-p[2])-atan2(p[0]-P[i-1][0], p[2]-P[i-1][2])) : 0);
    for (let i = 1; i < P.length-1; i++) { let t = 0; for (let j = 1; j < P.length-1; j++) if (abs(S[j]-S[i]) < 5) t += B[j]; t = abs(t); if (t > .35) { const v = max(2.6, Math.sqrt(2.6*10/t)); L.push(S[i], v); if (v < 3.6) L.pin = true; } } return L;
  }
  /** how fast he may be here because of the bends ahead */
  bend(c, v) { const f = (L, s) => { for (let i = 0; i < L.length; i += 2) { const d = L[i]-s; if (d > -5 && d < 45) v = min(v, Math.sqrt(L[i+1]**2+4*max(0, d-3))); } }; f(this.slow(c.link), c.s); if (c.nextLink && c.link.len-c.s < 40) f(this.slow(c.nextLink), c.s-c.link.len); return v; }
  /** a post or a trunk stands in the lane: a little to the side while passing it */
  swerve(l, k, s, hw = 1) { const L = l.posts ||= this.inLane(l); if (!L) return 0; const F = (l.fit ||= this.asphalt(l))[k]; let on = 0; if (F) { const f = clamp(s/3, 0, F.length-1.001), i = f|0; on = F[i]+(F[i+1]-F[i])*(f-i); } const big = hw > 1.15 ? 1 : 0, r = big ? 9 : 6; let a = 0, b = 0; for (let i = 0; i < L.length; i += 5) if (L[i] === k) { const n = hw+.5-L[i+3+big], d = abs(s-L[i+1]); if (n > 0 && d < r+11) { const w = n*(1-smooth(r, r+11, d)); if (L[i+2] > 0) a = max(a, w); else b = max(b, w); } } return on+clamp(a && b ? (a-b)/2 : a-b, -1.6, 1.6); }
  /** the map is never exact: where a lane lies half on the pavement, how far over the street really is, every 3 m; null = nowhere */
  asphalt(l) { const G = this.g.graph, S = this.g.ground, q = this.b, road = (s, o) => { G.at(l, s, o, q); const c = S.surface(q.x, q.z); return c < 2 || c === 35; }; return l.off.map(o => { const n = Math.ceil(l.len/3)+1, F = new Float32Array(n); let any = false; for (let i = 0; i < n; i++) { const s = min(l.len, i*3); for (let k = 0; k < 29; k++) { const d = (k%2 ? 1 : -1)*Math.ceil(k/2)*.3; if (road(s, o+d-1) && road(s, o+d+1) && road(s, o+d)) { F[i] = d; if (d) any = true; break; } } } if (!any) return null; const M = F.map((v, i) => { let b = v; for (const j of [i-1, i+1]) if (j >= 0 && j < n && abs(F[j]) > abs(b)) b = F[j]; return b; }); return M.map((v, i) => (M[max(0, i-1)]+v*2+M[min(n-1, i+1)])/4); }); }
  inLane(l) { const L = [], G = this.g.graph, e = l.P[l.P.length-1], m = G.at(l, l.len/2, 0, this.a); if (!this.there(m.x, m.z) || !this.there(l.P[0][0], l.P[0][2]) || !this.there(e[0], e[2])) return null; const P = this.posts(m.x, m.z, l.len/2+3, m.y); for (let j = 0; j < P.length; j += 3) { const q = G.project(l, P[j], P[j+1]); if (q.d > 14 || q.s < .5 || q.s > l.len-.5) continue;
      l.off.forEach((o, k) => { if (abs(q.o-o) > 3.2) return; const N = [9, 9]; let side = 1; [2.3, 6].forEach((h, b) => { for (let s = max(0, q.s-h-1); s <= min(l.len, q.s+h+1); s += .4) { const e = G.at(l, s, o, this.b), ex = P[j]-e.x, ez = P[j+1]-e.z; if (abs(ex*e.dx+ez*e.dz) > h+P[j+2]) continue; const r = ez*e.dx-ex*e.dz, n = abs(r)-P[j+2]; if (n < N[b]) { N[b] = n; if (!b || N[0] > 8) side = r > 0 ? -1 : 1; } } }); if (min(N[0], N[1]) < 1.8) L.push(k, q.s, side, N[0], N[1]); }); // a car and a bus are pushed along the lane: how near does the post come to its axis?
    } return L; }
  /** a whole route as points [x, y, z]: the lanes, clear of posts, and the checked curves of the crossings; at = place where it starts. ok = how far the curves are checked, in metres */
  path(R, x, z, big, hw) {
    const G = this.g.graph, P = [], L = R.links, o = {}, q0 = G.project(L[0], x, z), near = L[0].off.reduce((b, f, k) => abs(f-q0.o) < abs(L[0].off[b]-q0.o) ? k : b, 0); let s = min(L[0].len, q0.s+3), i = near, m = near, ok = 0, n = 0;
    for (let k = 0; k < L.length; k++) {
      const l = L[k], q = L[k+1], t = q ? wrap(G.at(q, 0, 0, this.a).yaw-G.at(l, l.len, 0, this.b).yaw) : 0, c = l.off.length; i = t < -.6 ? c-1 : t > .6 ? 0 : min(m, c-1); if (!l.open[i] && l.open.some(Boolean)) i = l.open.findIndex(Boolean); const u = q ? t < -.6 ? q.off.length-1 : t > .6 ? 0 : min(i, q.off.length-1) : 0, T = q ? n < 5 ? this.turn(l, i, q, u, big) : null : null, e = q ? l.len-(T ? T.a : min(8, l.len/2)) : min(R.end.s, l.len), s0 = s;
      for (; s < e; s += 2.5) { const f = smooth(4, 34, s-s0), w = l.off[min(m, c-1)]*(1-f)+l.off[i]*f; G.at(l, s, w+this.swerve(l, f > .5 ? i : min(m, c-1), s, hw), o); P.push([o.x, o.y, o.z]); } if (T) { const y0 = G.at(l, l.len, 0, o).y, y1 = G.at(q, 0, 0, o).y; for (let d = 0; d < T.len; d += 1.5) { this.on(T, d, o); P.push([o.x, y0+(y1-y0)*d/T.len, o.z]); } n++; ok = P.length; } s = T ? T.b : min(8, (q?.len || 0)/2); m = u;
    } if (n >= L.length-1) ok = P.length; P.ok = ok; return P;
  }
  half(c) { return c.hl_ ??= this.K.L.model(c.type).len/2; }
  wide(c) { return c.hw_ ??= this.K.L.model(c.type).wid/2; }
  /** the line as points every STEP metres, as far as he has to look */
  way(c) { const W = c.way ||= new Float32Array(MAX*2), n = c.wn = min(MAX, 4+Math.ceil((c.speed*1.9+this.half(c))/STEP)), o = this.b; W[0] = c.x; W[1] = c.z; for (let i = 1; i < n; i++) { this.point(c, i*STEP, o); W[i*2] = o.x; W[i*2+1] = o.z; } return W; }
  // ------------------------------------------------------------------ what is on it
  /** something round at (x, z): is it on the line? Keeps the nearest */
  see(c, x, z, vx, vz, r) {
    const W = c.way, n = c.wn, lim = (n*STEP+3)**2, H = this.hit; if ((x-c.x)**2+(z-c.z)**2 > lim) return; const w = r+this.wide(c)+(vx*vx+vz*vz > .6 ? .22 : .06)+(c.tu >= 0 && c.long > 1.2 ? .45 : 0); for (let i = 0; i < n-1; i++) { const ax = W[i*2], az = W[i*2+1], bx = W[i*2+2]-ax, bz = W[i*2+3]-az, L = bx*bx+bz*bz || 1e-6, t = ((x-ax)*bx+(z-az)*bz)/L; if (t < 0 && !i || t > 1.3) continue; const q = clamp(t, 0, 1), dx = x-ax-bx*q, dz = z-az-bz*q; if (dx*dx+dz*dz > w*w) continue; const d = max(.1, (i+q)*STEP-this.half(c)-r*.9); if (d < H.d) { const l = Math.sqrt(L); H.d = d; H.v = max(0, (vx*bx+vz*bz)/l); H.o = this.who; } return; }
  }
  /** the nearest thing on the line that is not in the list of the own lane: { d gap, v its speed } or null. Where two lanes come close to each other whoever is in front goes, the other one waits for him */
  ahead(c) {
    const H = this.hit, g = this.g, p = g.player; H.d = 1e9; H.v = 0; H.o = this.who = null; this.way(c); if (p) { const v = p.car?.v; if (p.car !== c) { if (v) this.body(c, p.car, v); else this.see(c, p.x, p.z, 0, 0, .3); } }
    for (const o of this.K.active) { if (o === c || o.gone || o === p?.car || o.link === c.link && o.lane === c.lane && o.ai || o.slot !== undefined && !o.moved) continue; const v = o.v; if (!v) continue; if ((v.x-c.x)**2+(v.z-c.z)**2 > 2200) continue; if (o.ai && o.link === c.link) { const f = c.s+this.half(c)-o.s-this.half(o); if (f > .3 || f > -.3 && c.id < o.id) continue; } this.body(c, o, v); if (o.piled && !c.whim) this.see(c, v.x-sin(c.yaw)*5, v.z-cos(c.yaw)*5, 0, 0, .85); }
    const b = c.bump; if (b) { if (!b.v || b.gone || g.time > c.bumpT+6) c.bump = null; else { const d = this.face(c, b); if (d < 3 && d-.5 < H.d) { H.d = max(.1, d-.5); H.v = max(0, b.v.vx*c.v.fx+b.v.vz*c.v.fz); H.o = b; } } } // he has touched this one, he does not trust the lanes any more
    g.town?.riders.see(c, this); if (!c.rider) this.zip(c, H); this.who = null; g.people?.block?.(c, this.man ||= (x, z, v, r) => this.see(this.now, x, z, 0, 0, r), this.now = c); return H.d < 1e9 ? H : null;
  }
  /** two lanes become one: whoever is behind lets the other in, the nearer the place the bigger the gap */
  zip(c, H) { const l = c.link, n = c.nextLink, left = l.len-c.s; if (!n || l.off.length < 2 || left > 50) return; const m = min(c.nextLane, n.off.length-1); for (let i = 0; i < l.off.length; i++) if (i !== c.lane) for (const o of l.cars[i]) { if (o.nextLink !== n || min(o.nextLane, n.off.length-1) !== m || o.s < c.s-.01 || abs(o.s-c.s) <= .01 && o.id < c.id) continue; const d = max(.4, o.s-c.s-this.half(o)-this.half(c)+max(0, left-10)*.4); if (d < H.d) { H.d = d; H.v = o.speed || 0; H.o = o; } } }
  /** a vehicle is a row of circles */
  body(c, o, v) { this.who = o; const w = this.wide(o), e = max(0, this.half(o)-w), n = Math.ceil(e/w); for (let i = -n; i <= n; i++) { const f = n ? e*i/n : 0; this.see(c, v.x+v.fx*f, v.z+v.fz*f, v.vx, v.vz, w); } }
  /** where somebody is after s metres on his line (the points of way), with his direction there */
  after(c, s, out) { const W = c.way, i = min(c.wn-2, s/STEP|0), f = s/STEP-i, dx = W[i*2+2]-W[i*2], dz = W[i*2+3]-W[i*2+1], m = hypot(dx, dz) || 1; out.x = W[i*2]+dx*f; out.z = W[i*2+1]+dz*f; if (s < 1) { out.fx = c.v.fx; out.fz = c.v.fz; } else { out.fx = dx/m; out.fz = dz/m; } return out; }
  /** the last look before it is too late: where he and the others will be within the next second and a half, each on his own line. Metres until they would touch, or 1e9. Who is planned to have an accident does not look (combat/whims.js) */
  guard(c) {
    const v = c.v, sp = v.vlong, N = this.g.combat?.crash?.whims.now; if (sp < .6 || c.whim || v.bike && c.rider || N && (N.c === c || N.o === c)) return 1e9; const hl = this.half(c), hw = this.wide(c), P = this.p1 ||= {}, Q = this.p2 ||= {}; let b = 1e9;
    for (const o of this.K.active) { const q = o.v; if (o === c || !q || o.slot !== undefined && !o.moved || o.whim) continue; const ol = this.half(o), ow = this.wide(o), sq = q.vlong, r = hl+ol+(sp+abs(sq))*1.5; if ((q.x-v.x)**2+(q.z-v.z)**2 > r*r || abs(q.y-v.y) > 2) continue; const line = o.ai && o.way && o.wn > 2 && sq > .3;
      for (let t = .2; t < 1.6; t += .2) { const s = sp*t; if (s > b) break; this.after(c, s, P); if (line) this.after(o, sq*t, Q); else { Q.x = q.x+q.vx*t; Q.z = q.z+q.vz*t; Q.fx = q.fx; Q.fz = q.fz; } const dx = Q.x-P.x, dz = Q.z-P.z, f = dx*P.fx+dz*P.fz; if (f < 0) continue; const e = dx*-P.fz+dz*P.fx, k = abs(P.fx*Q.fx+P.fz*Q.fz), n = abs(P.fx*Q.fz-P.fz*Q.fx); if (f > hl+ol*k+ow*n+.25 || abs(e) > hw+ow*k+ol*n+.08) continue; const e2 = abs(dx*-Q.fz+dz*Q.fx), f2 = abs(dx*Q.fx+dz*Q.fz); if (e2 > ow+hw*k+hl*n+.08 || f2 > ol+hl*k+hw*n+.1) continue; b = s; this.hit.g = o; break; }
    } if (b < 1e9) { const o = this.hit.g; this.hit.q = o.ai && o.link && c.link && !this.gives(c, o, false) ? 4.4 : 2.4; } return b; // who goes first trusts the other one a little longer
  }
  /** metres straight ahead to the outline of o, whatever the lanes say; 1e9 if he gets past it */
  face(c, o) { const v = c.v, q = o.v, dx = q.x-v.x, dz = q.z-v.z, f = dx*v.fx+dz*v.fz, k = abs(q.fx*v.fx+q.fz*v.fz), n = abs(q.fx*v.rx+q.fz*v.rz), a = this.half(o), b = this.wide(o); return f <= 0 || abs(dx*v.rx+dz*v.rz) > a*n+b*k+this.wide(c)-.05 ? 1e9 : f-a*k-b*n-this.half(c); }
  /** free metres behind him, up to 6 */
  behind(c) {
    const v = c.v, hl = this.half(c), w = this.wide(c)+.12, g = this.g; this.bk = null; if (v.bike) return 0; let b = 6; const f = (x, z, r, o) => { const dx = x-v.x, dz = z-v.z, a = -(dx*v.fx+dz*v.fz)-hl-r; if (a > -1.2 && a < b && abs(dx*v.rx+dz*v.rz) < w+r) { b = a; this.bk = o || null; } }; for (const o of this.K.active) { if (o === c || !o.v || (o.v.x-v.x)**2+(o.v.z-v.z)**2 > 300) continue; const q = this.wide(o), e = max(0, this.half(o)-q), n = Math.ceil(e/q); for (let i = -n; i <= n; i++) f(o.v.x+o.v.fx*(n ? e*i/n : 0), o.v.z+o.v.fz*(n ? e*i/n : 0), q, o); }
    for (const q of g.people?.near || []) if (q.alive && q.d2 < 2500) f(q.x, q.z, .4); const p = g.player; if (p && !p.car) f(p.pos.x, p.pos.z, .5); for (const e of [-.8, .8]) b = min(b, g.phys.cast(v.x+v.rx*w*e, v.y+.65, v.z+v.rz*w*e, -v.fx, 0, -v.fz, hl+3, GR.static)-hl); return b;
  }
  /** goes back a little, and if somebody stands right behind him that one first */
  room(c, n = 0) { const T = this.g.time; if (c.back > T) return true; if (!c.ai || c.piled || c.whim || c.stopAt || c.speed > .6) return false; if (this.behind(c) > 1.7) { c.back = T+1.5; c.held = T+4.5+c.id%3*.5; c.tries = (c.tries || 0)+1; c.knot = 0; return true; } const b = this.bk; return n < 5 && !!b?.v && this.room(b, n+1); }
  /** nobody stands for ever. Two in each other's way: the one who has to give way goes back a little and lets the other through; round an empty car one drives; who hangs on a kerb goes back and tries again; who gets nowhere at all is gone as soon as nobody looks */
  knot(c, a, dt) {
    const T = this.g.time, w = c.why, o = c.by; c.calm = w === 'light' || w === 'stop' || w === 'halt' || w === 'full' || w === 'row' && !!(o?.calm || o?.piled) || w === 'way' && !!o?.piled; if (c.speed > .4 || c.calm || c.held > T || c.on > T || c.back > T || c.whim || c.piled || c.escort || c.duty || c.guest) { if (c.speed > .4 && !c.on) c.tries = 0; c.knot = 0; return; }
    const k = c.knot = (c.knot || 0)+dt, l = c.link; if (k < 2.4 || (c.kt = (c.kt || 0)-dt) > 0) return; c.kt = .8;
    if (k > 30 && !this.g.town?.seen(c.x, c.y, c.z, 3, k > 80 ? 45 : 130)) { c.gone2 = true; return; }
    if (a > .3 || !w) { if (k > 4 && this.room(c)) c.held = 0; return; }
    if (w === 'way' && o?.v && o.ai) { let q = o; for (let i = 0; q && q !== c && i < 8; i++) q = q.by; if (q !== c && c.bump !== o) return; const x = o.link && !this.gives(c, o, false); this.room(x ? o : c) || this.room(x ? c : o); return; } // a ring: he waits for the next one, the last one waits for him
    if (w === 'way' && o?.v && !o.ai && !o.piled && o !== this.g.player?.car && abs(o.v.vlong) < .3 && (!c.pas || c.pas.l !== l)) this.pass(c, l, o);
  }
  /** the way past an empty car that stands in the lane: another lane, else beside it as far as the street is wide */
  pass(c, l, o) {
    const G = this.g.graph, q = G.project(l, o.v.x, o.v.z), e = G.at(l, q.s, 0, this.a), n = abs(o.v.fx*-e.dz+o.v.fz*e.dx), k = abs(o.v.fx*e.dx+o.v.fz*e.dz), hw = this.half(o)*n+this.wide(o)*k, hl = this.half(o)*k+this.wide(o)*n, W = this.wide(c), o0 = l.off[c.lane], L = l.mid-l.w/2-(l.two ? 3 : 0)+W+.1, X = l.mid+l.w/2-W-.1; if (q.s < c.s-3 || q.s+hl+8 > l.len) return; let b = null, bd = 9;
    for (const t of [q.o-hw-W-.45, q.o+hw+W+.45]) { const d = abs(t-o0); if (t < L || t > X || d > bd) continue; let ok = true; for (const p of this.K.active) { if (p === c || p === o || !p.v || (p.v.x-o.v.x)**2+(p.v.z-o.v.z)**2 > 40*40) continue; const u = G.project(l, p.v.x, p.v.z), r = this.half(p); if (abs(u.o-t) > W+this.wide(p)+.15 || u.d > 12) continue; if (abs(u.s-q.s) < hl+r+4 || p.ai && p.v.fx*e.dx+p.v.fz*e.dz < 0 && u.s > q.s && u.s < q.s+38 && p.v.vlong > .5) { ok = false; break; } } if (ok) { bd = d; b = t; } }
    if (b !== null) c.pas = { l, o, s:q.s+hl+this.half(c)+2, lat:b-o0 };
  }
  // ------------------------------------------------------------------ who goes first
  /** has c to let o pass? sides and classes as on the road: who is already in the crossing, green before red, straight before turning, the bigger street, then who comes from the right */
  gives(c, o, inO) {
    const l = c.link, k = o.link, G = this.g.graph; if (inO) return true; if (k.sig >= 0 && G.light(k) === 2 && !o.nolight) return false; const tc = c.nextLink ? c.turn : 0, to = o.nextLink ? o.turn : 0, left = tc > .3, lo = to > .3; if (l.sig >= 0 && k.sig >= 0) { if (left !== lo) return left; return c.id > o.id; }
    const a = rank(l), b = rank(k); if (a !== b) return a < b; const face = abs(wrap(o.yaw-c.yaw)); if (face > 2.3) { if (left !== lo) return left; return c.id > o.id; } const side = (o.x-c.x)*-cos(c.yaw)+(o.z-c.z)*sin(c.yaw); return side > 0;
  }
  /** metres until he has to stand because somebody else goes first, or 1e9 */
  first(c, dt) {
    const l = c.link, left = l.len-c.s, hl = this.half(c); if (c.whim || !c.nextLink || left > 24 || left < .6 && !c.tw) { c.wait = 0; return 1e9; } const bold = c.bold > this.g.time, inC = c.tw && (c.tu >= 0 && c.s > l.len-3 && c.tw.l === l || c.tw.n === l && l.len > 22); if (inC) return 1e9; const W = c.way, n = c.wn; let best = 1e9;
    for (const o of this.K.active) { if (o === c || !o.ai || !o.v || o.whim || !o.way || o.link === l && o.lane === c.lane || !o.link || (o.x-c.x)**2+(o.z-c.z)**2 > 1700) continue; const inO = o.tw && o.tw.n === o.link || o.link.a === l.b && o.s < 7, V = o.way, m = o.wn; if (!inO && (o.link.b !== l.b || o.link === l)) continue; let di = -1, dj = 0; for (let i = max(1, (left-2)/STEP|0); i < n && di < 0; i++) for (let j = 0; j < m; j++) if ((W[i*2]-V[j*2])**2+(W[i*2+1]-V[j*2+1])**2 < 5.8) { di = i*STEP; dj = j*STEP; break; } if (di < 0) continue;
      if (inO && dj < 1 && o.link === c.nextLink) continue; const tc = di/max(3, c.speed), to = dj/max(1.2, o.speed); if (to > tc+2.6 && !inO || to < tc-3.4) continue; if (bold && (o.speed < 2 || abs(to-tc) > 1.4)) continue; if (!this.gives(c, o, inO)) continue; const d = min(di-hl-2.3, max(left-hl*.5, .1)); if (d < c.speed*c.speed/13) continue; if (d < best) best = d; }
    if (best < 1e9 && c.speed < .5) { c.wait = (c.wait || 0)+dt; if (c.wait > 6+c.id%5) { c.bold = this.g.time+5; c.wait = 0; } } else if (best === 1e9) c.wait = 0; return best;
  }
}
