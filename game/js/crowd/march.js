// A small gathering on the move: behind a long banner along the streets to another place, four abreast in the lane of the cars, which wait behind the last row. Used by small.js;
// from where to where: MARCHES in data/calendar.js. While nobody is near only the metre goes on. docs/handover/protest.md
import { THREE, std } from '../render/shared.js';
import { clamp, dist2, wrap } from '../core/util.js';
import { FS } from './far.js';
import { PATH, OFF } from './flow.js';
import { MV } from './moves.js';
import { say2 } from '../life/engine.js';
import { DEEDS } from '../../data/groups.js';
import { Car } from '../actors/cars.js';
const rnd = Math.random, any = L => L[Math.floor(rnd()*L.length)], HALF = 1.5, WIDE = 3.7, HIGH = .78, NO = /service|motorway|track/;
/** how fast they walk (share of the natural pace, and metres per second for the clock), metres between two rows */
const PACE = .82, MPS = 1.05, ROW = 1.35;
/** the way of the cars from a to b ([x, z]): [[x, z, half width], ...] from the point of the streets that is closest to a, or null */
export function streets(G, a, b) {
  const ok = l => !l.low && !NO.test(l.cls) && l.len > 4, q = {}, A = [], B = new Map(), D = new Map(), P = new Map(), Q = []; let best = 1e9, end = null;
  for (const l of G.links) { if (!ok(l)) continue; const n0 = G.nodes[l.a], r = l.len+62; if (Math.hypot(n0.x-a[0], n0.z-a[1]) > r && Math.hypot(n0.x-b[0], n0.z-b[1]) > r) continue; let da = 1e9, sa = 0, db = 1e9, sb = 0; const n = Math.max(1, Math.ceil(l.len/5)); for (let i = 0; i <= n; i++) { const s = l.len*i/n; G.at(l, s, l.mid, q); let d = Math.hypot(q.x-a[0], q.z-a[1]); if (d < da) { da = d; sa = s; } d = Math.hypot(q.x-b[0], q.z-b[1]); if (d < db) { db = d; sb = s; } } if (da < 62) A.push([l, sa, da]); if (db < 62) B.set(l, [sb, db]); }
  const go = (l, s0, c, from) => { const e = B.get(l); if (e && e[0] >= s0 && c+e[0]-s0+e[1]*1.6 < best) { best = c+e[0]-s0+e[1]*1.6; end = { l, a:s0, b:e[0], from }; } const d = c+l.len-s0; if (d < (D.get(l) ?? 1e9)) { D.set(l, d); P.set(l, { from, a:s0 }); if (!Q.includes(l)) Q.push(l); } };
  for (const [l, s, d] of A) go(l, s, d*1.6, null);
  while (Q.length) { let i = 0; for (let k = 1; k < Q.length; k++) if (D.get(Q[k]) < D.get(Q[i])) i = k; const l = Q.splice(i, 1)[0], d = D.get(l); if (d > best) break; for (const n of l.next) if (ok(n)) go(n, 0, d, l); }
  if (!end) return null; const L = [end], W = []; for (let f = end.from; f;) { const p = P.get(f); L.unshift({ l:f, a:p.a, b:f.len }); f = p.from; }
  lanes(G, L); for (const e of L) { const { l, a:s0, b:s1 } = e, n = Math.max(1, Math.round((s1-s0)/7)); for (let i = 0; i <= n; i++) { G.at(l, s0+(s1-s0)*i/n, l.off[e.k], q); const w = W[W.length-1]; if (!w || dist2(w[0], w[1], q.x, q.z) > 12) W.push([q.x, q.z, HALF]); } e.m1 = long(W); } L.forEach((e, i) => e.m0 = i ? L[i-1].m1 : 0); W.links = L; return W;
}
/** one lane for each street of the way, so that it goes on from street to street without a step to the side: e.k */
function lanes(G, L) {
  const at = (l, s, k) => { const p = G.at(l, s, l.off[k], {}); return [p.x, p.z]; }; let was = null;
  for (const e of L) { const { l } = e; e.T = l.off.map((o, k) => { const own = (l.open[k] ? 0 : 60)+Math.abs(o-l.mid)*Math.min(1, l.len/60)*.5; if (!was) return { c:own, from:-1 }; const p = at(l, 0, k); let b = { c:1e9, from:0 }; was.T.forEach((t, j) => { const q = at(was.l, was.l.len, j), c = t.c+Math.hypot(p[0]-q[0], p[1]-q[1]); if (c < b.c) b = { c, from:j }; }); return { c:b.c+own, from:b.from }; }); was = e; }
  let k = 0; was.T.forEach((t, j) => { if (t.c < was.T[k].c) k = j; }); for (let i = L.length-1; i >= 0; i--) { const e = L[i], f = e.T[k].from; e.k = k; e.T = null; k = f; }
}
/** where a march is at metre s of its streets, for the clock and the page on the phone */
export function spotAt(W, s) { for (let i = 1; i < W.length; i++) { const d = Math.hypot(W[i][0]-W[i-1][0], W[i][1]-W[i-1][1]); if (s < d || i === W.length-1) { const k = clamp(s/d); return [W[i-1][0]+(W[i][0]-W[i-1][0])*k, W[i-1][1]+(W[i][1]-W[i-1][1])*k]; } s -= d; } return W[0]; }
export const long = W => { let s = 0; for (let i = 1; i < W.length; i++) s += Math.hypot(W[i][0]-W[i-1][0], W[i][1]-W[i-1][1]); return s; };
export class March {
  constructor(S) { this.S = S; this.on = false; this.pt = Array.from({ length:14 }, () => [0, 0]); this.np = 0; }
  /** they set off; s > 0 = they are already that many metres on their way (the player comes near while they walk) */
  begin(M, s = 0) {
    const S = this.S, C = S.crowd, W = C.flow, me = S.id, G = S.group, tr = s > 0 ? { L:[], i:0 } : S.trace(M.way), L = [...tr.L, ...M.way.slice(tr.i)]; this.M = M; this.on = true; this.home = false; this.t = 0; this.k = 0; this.sing = 9; this.was = new Map(); this.hi = this.lo = s; this.me = null; if (L.length < 2) { this.on = false; return; }
    this.pre = long(L.slice(0, tr.L.length+1))-long(M.way.slice(0, tr.i+1)); this.r = W.route(L, a => this.land(a)); const R = W.routes[this.r], X = L[Math.min(L.length-1, 2)];
    for (let a = 0; a < C.n; a++) { this.was.set(a, C.role[a]); if (C.fig[a]) S.cast.goes(a); if (C.role[a] === MV.seat+1 || C.role[a] === MV.drum+1 || C.role[a] === MV.mega+1) C.role[a] = 0; }
    // the order: whoever leads, the first row with the banner, then row after row, four abreast; off = metres behind the one in front. Everybody keeps his place in the column by walking a little faster or slower
    const lead = S.first >= 0 ? C.grp[S.first] : -1, all = g => G[g].filter(a => a < C.n0 && C.st[a] !== OFF), order = G.map((_, g) => g).filter(g => g !== lead && all(g).length).sort((p, q) => dist2(C.px(G[p][0]), C.pz(G[p][0]), X[0], X[1])-dist2(C.px(G[q][0]), C.pz(G[q][0]), X[0], X[1]));
    this.front = []; this.off = new Float32Array(C.N); this.cx = undefined; if (s > 0) this.move(...spotAt(M.way, s)); this.ref = s || (S.first >= 0 ? W.metre(R, C.px(S.first), C.pz(S.first)) : 0)+.4;
    const T = [0, 0], put = (a, off, lat) => { this.off[a] = off; C.busy[a] = 0; W.lost[a] = 0; let m = Math.max(.1, W.metre(R, C.px(a), C.pz(a))); if (s > 0) { m = Math.max(.1, s-off); W.point(R, m, lat, W.ro[a]); C.back(a, W.tx, W.tz); } W.path(a, this.r, m, lat, s > 0 ? PACE/W.own(a) : 0, R.len); };
    const bare = a => C.bi[a] < 0 && !C.fig[a], pairs = order.filter(g => all(g).length > 1), two = [...pairs.filter(g => all(g).filter(bare).length > 1), ...pairs.filter(g => all(g).filter(bare).length < 2)].slice(0, 2), first = S.first >= 0 && C.st[S.first] !== OFF ? S.first : -1; if (first >= 0) put(first, 0, 0);
    for (const g of [...two, ...(lead >= 0 ? [lead] : []), ...order.filter(g => !two.includes(g))]) { const K = all(g).filter(a => a !== first).sort((a, b) => bare(b)-bare(a)), bar = two.includes(g), side = T[0] <= T[1] ? 0 : 1, o = T[side], duo = !bar && K.length === 2 ? C.bond(K[0], K[1]) : 0; if (!K.length) continue; if (duo) C.pair(K[0], K[1], duo); T[side] += Math.ceil(K.length/2)*ROW+.2; K.forEach((a, i) => { const f = bar && i < 2; if (f) { this.front.push(a); C.role[a] = MV.bar+1; } put(a, o+(i>>1)*ROW, duo ? (side ? .5 : -.5) : (side ? 1 : -1)*(f ? .47+.52*i : .25+.5*(i&1))); if (f) W.ar[a] = MV.bar+1; }); }
    this.car = null; this.gap = 99; this.still = 0; this.ct = S.q.n > 24 ? .5 : 1e9; this.board(s); S.g.after(s > 0 ? .5 : 5, () => { if (S.id === me && this.on && !S.o.quiet) S.voice(S.first, 's_off', true); });
  }
  /** the long banner in front, carried by the first row */
  board(s) {
    const S = this.S, g = S.g, o = S.o, q = o.signs?.[0]; if (!q || this.front.length < 2) return; if (!this.cv) { this.cv = document.createElement('canvas'); this.cv.width = 1024; this.cv.height = 216; const T = this.tex = new THREE.CanvasTexture(this.cv); T.colorSpace = THREE.SRGBColorSpace; T.anisotropy = 8; const G = new THREE.PlaneGeometry(WIDE, HIGH, 16, 2), m = this.mesh = new THREE.Mesh(G, std({ map:T, side:THREE.DoubleSide, roughness:.9 }, { key:'marchboard' })); m.castShadow = true; m.frustumCulled = false; }
    const x = this.cv.getContext('2d'), w = 1024, h = 216, text = q.look.lines.join(' '); x.fillStyle = q.look.bg; x.fillRect(0, 0, w, h); x.fillStyle = q.look.fg; x.textAlign = 'center'; x.textBaseline = 'middle'; let f = 150; x.font = `800 ${f}px Heebo`; const l = x.measureText(text).width; if (l > w*.93) { f *= w*.93/l; x.font = `800 ${f}px Heebo`; } x.fillText(text, w/2, h*.53); this.tex.needsUpdate = true; this.mesh.visible = s > 0; g.R.scene.add(this.mesh);
  }
  /** the small map and the cells move along */
  move(x, z) { const S = this.S, C = S.crowd; this.cx = x; this.cz = z; S.y = S.g.city.T(x, z); C.recentre(x, z); }
  /** the new place: everybody gets the same spot in the formation there */
  base(to) {
    const S = this.S, C = S.crowd, [x, z, yaw] = to, A = [S.bx, S.bz, S.co, S.si, S.yaw], put = [], own = a => { const dx = C.hx[a]-A[0], dz = C.hz[a]-A[1]; return [-dx*A[2]+dz*A[3], dx*A[3]+dz*A[2]]; }; this.home = true; this.move(x, z); S.settle(x, z, yaw);
    const form = this.M.shape ? S.form(this.M.shape, C.fig.indexOf(1) < 0 ? C.n0 : C.fig.indexOf(1)) : [];
    for (let a = 0; a < C.n0; a++) { const f = form[a], [u, v] = f || own(a); let X = x, Z = z; for (let k = 0; k < 40; k++) { const w = k*2.4, R = .32*Math.sqrt(k); [X, Z] = S.P(u+Math.sin(w)*R, v+Math.cos(w)*R); if (C.free(X, Z) === 1 && !put.some(p => dist2(p[0], p[1], X, Z) < .3)) break; } put.push([X, Z]); C.hx[a] = X; C.hz[a] = Z; C.hy[a] = C.level(X, Z); C.hw[a] = f ? yaw-f[2]+(rnd()-.5)*.4 : C.hw[a]+yaw-A[4]; }
    for (const F of S.cast.L) { const dx = F.x-A[0], dz = F.z-A[1]; [F.x, F.z] = S.P(-dx*A[2]+dz*A[3], dx*A[3]+dz*A[2]); F.f += yaw-A[4]; F.y = C.level(F.x, F.z); F.t = 6; } S.ways();
  }
  land(a) { const C = this.S.crowd; this.free(a); if (!this.home) { C.flow.hold(a, 3); return; } C.flow.home(a); }
  update(dt) {
    if (!this.on || !(dt > 0)) return; const S = this.S, C = S.crowd, W = C.flow, R = W.routes[this.r], M = this.M; this.t += dt; if ((this.sing -= dt) < 0) { if (S.act === 'chant' || S.act === 'sing') { C.song = null; C.set('calm'); S.act = 'chat'; this.sing = 7+rnd()*9; } else { const H = S.o.quiet ? [] : S.heard(); if (!H.length) { this.sing = 30; } else if (rnd() < .72) S.chant(any(H), 2); else { S.act = 'sing'; C.song = 'chant_oh'; C.set('sing'); } this.sing = 14+rnd()*6; } }
    this.wave(R); if ((this.k -= dt) > 0) return; const h = .3-this.k; this.k = .3; this.drive(R, h); let hi = -1e9, lo = 1e9, n = 0, sum = 0, lag = 0, late = 0;
    for (let a = 0; a < C.n0; a++) if (C.st[a] === PATH && W.rt[a] === this.r) { const m = Math.max(.1, W.metre(R, C.px(a), C.pz(a))), e = this.ref-this.off[a]-m; W.rs[a] = m-Math.hypot(C.F[a*FS+4], C.F[a*FS+5])*clamp(C.t-C.F[a*FS+6], 0, 2); W.rv[a] = e < -.45 ? 0 : clamp(1+e*.32, .3, 1.7)*PACE/W.own(a); n++; sum += m; lag += Math.max(0, e); if (e > 1.2 && this.front.includes(a)) late++; if (m > hi) hi = m; if (m < lo) lo = m; }
    const go = n && this.gap > 6 ? MPS*h*clamp(1.5-lag/n*.5, .2, 1)*(late ? .5 : 1) : 0, me = this.me, p = S.g.player; this.ref += go; if (me && !p.car && dist2(p.pos.x, p.pos.z, S.x, S.z) < (S.r+4)**2) me.d += go;
    if (n) { const m = sum/n; this.hi = hi; this.lo = Math.max(lo, m-30); W.point(R, (this.hi+this.lo)/2, 0); S.x = W.tx; S.z = W.tz; S.r = (this.hi-this.lo)/2+3; S.y = S.g.city.T(S.x, S.z); M.s = Math.max(0, hi-this.pre); S.q.x = S.x; S.q.z = S.z; const len = this.hi-this.lo; this.np = Math.min(this.pt.length, Math.ceil(len/3)+2); for (let i = 0; i < this.np; i++) { W.point(R, this.lo-1+(len+2)*i/Math.max(1, this.np-1), 0); this.pt[i][0] = W.tx; this.pt[i][1] = W.tz; } }
    if (!this.home) { if (hi > R.len-36) this.base(M.to); else if (n && dist2(S.x, S.z, this.cx ?? S.bx, this.cz ?? S.bz) > 24*24) this.move(S.x, S.z); } if (this.t > 6 && !n || this.t > R.len/MPS*1.4+90) { if (!this.home) this.base(M.to); for (let a = 0; a < C.n0; a++) if (C.st[a] === PATH && W.rt[a] === this.r) this.land(a); this.stop(); [S.x, S.z] = [S.bx, S.bz]; S.size(); S.q.arrive(); if (me?.d > 25) { S.g.hud?.toast(say2(any(DEEDS.walked.say)).replace('{n}', Math.round(me.d)), 4200); if (!me.p.gone) S.g.life?.like(me.p, .3); S.g.after(2, () => S.on && S.voice(S.first, 's_thanks')); } }
    else if (S.o.honk !== false && this.stuck() && rnd() < .05) S.honk(true);
  }
  /** is somebody at the wheel waiting behind them? */
  stuck() { const [x, z] = this.pt[0]; for (const c of this.S.g.cars.traffic) if (c.ai && !c.gone && Math.abs(c.speed || 0) < 1 && dist2(c.x, c.z, x, z) < 20*20) return true; return false; }
  /** the cloth moves with the first row */
  wave(R) {
    const m = this.mesh, C = this.S.crowd, W = C.flow; if (!m?.parent) return; let s = 0, n = 0; for (const a of this.front) if (C.st[a] === PATH && W.rt[a] === this.r) { const q = W.rs[a]+Math.hypot(C.F[a*FS+4], C.F[a*FS+5])*clamp(C.t-C.F[a*FS+6], 0, 2); if (Math.abs(q-this.ref) < 1.2) { s += q; n++; } } m.visible = n > 0 && n >= this.front.length-1; if (!m.visible) return; s = s/n+.40; W.point(R, s+.6, 0); const x = W.tx, z = W.tz; W.point(R, s, 0); m.position.set(W.tx, C.F[this.front[0]*FS+1]+.70, W.tz); m.rotation.y = Math.atan2(x-W.tx, z-W.tz); const p = m.geometry.attributes.position, t = C.t; for (let i = 0; i < p.count; i++) { const u = p.getX(i), v = p.getY(i); p.setZ(i, .05*Math.sin(u*2.1+t*3.1)+.03*Math.sin(u*4.7-t*4.3+v*3)-.04*Math.abs(u)); } p.needsUpdate = true;
  }
  /** a patrol car with blue light drives ahead of them, one of the cars of the street with its way and its pace given; it joins them while nobody looks, and at the end it drives on */
  drive(R, h) {
    const S = this.S, g = S.g, C = g.cars, G = g.graph, K = this.M.way.links, m = Math.max(0, this.ref-this.pre); let c = this.car; this.gap = 99;
    if (!c) { if ((this.ct -= h) > 0 || !C || !g.look?.has('police') || this.ref > R.len-50) return; this.ct = 1; const q = K.find(q => m+14 < q.m1), l = q?.l, s = q && q.a+(m+14-q.m0)/Math.max(1, q.m1-q.m0)*(q.b-q.a); if (!q || s > l.len-3) return; const k = q.k; if (l.cars.some(A => A.some(o => Math.abs(o.s-s) < 13))) return; const p = G.at(l, s, l.off[k]); if (S.course.seen(p.x, p.z, 110)) return; c = this.car = new Car('police', { x:p.x, y:p.y, z:p.z, yaw:p.yaw, c1:[.94,.94,.94], dirt:.05, ai:true, link:l, lane:k, s, speed:1, mood:.1, blink:0 }); c.siren = 1; c.escort = true; C.plan(c); l.cars[k].push(c); C.traffic.push(c); }
    const i = K.findIndex(q => q.l === c.link); if (c.gone || c.gone2 || !c.ai || c === g.player.car || i < 0) { this.part(); return; } const q = K[i], e = K[i+1], n = e?.l, at = q.m0+(c.s-q.a)/Math.max(1, q.b-q.a)*(q.m1-q.m0); this.gap = at-m;
    if (n && c.nextLink !== n && c.link.next.includes(n)) { c.nextLink = n; c.nextLane = e.k; c.turn = wrap(G.at(n, 0, 0).yaw-G.at(c.link, c.link.len, 0).yaw); } if (this.gap > 17) c.held = g.time+.6; c.mood = clamp(MPS+(13-this.gap)*.3, .4, 3.4)/c.link.v;
    if (this.gap < 9 && c.v && c.speed < .2 && !(c.blocked > 0)) { if ((this.still += h) > 4) { this.still = 0; C.sleep(c); const p = G.at(c.link, c.s, c.link.off[c.lane]); c.x = p.x; c.y = p.y; c.z = p.z; c.yaw = p.yaw; c.q = null; } } else this.still = 0; // caught on a kerb or a post: back to the middle of its lane
  }
  part() { const c = this.car; this.car = null; if (!c) return; c.siren = 0; c.escort = false; c.mood = .9; }
  /** cars see the column as a row of points in their lane */
  block(c, t) { if (!this.on || !this.np || dist2(c.x, c.z, this.S.x, this.S.z) > (this.S.r+55)**2) return; for (let i = 0; i < this.np; i++) t(this.pt[i][0], this.pt[i][1], 0, 1.5); }
  /** something has gone wrong (fright, rain): from here everybody goes his own way */
  halt() { const S = this.S, x = S.x, z = S.z, C = S.crowd; if (!this.on) return; this.stop(); this.move(x, z); S.settle(x, z, S.yaw); S.ways(); for (let a = 0; a < C.n0; a++) if (C.st[a] !== OFF) { C.hx[a] = C.px(a); C.hz[a] = C.pz(a); C.hy[a] = C.level(C.hx[a], C.hz[a]); C.hw[a] = C.F[a*FS+3]; this.free(a); if (C.st[a] === PATH && C.flow.rt[a] === this.r) C.flow.hold(a, 1+rnd()*2); } }
  /** no longer part of the column: own role, empty hands */
  free(a) { const C = this.S.crowd, r = this.was?.get(a), p = C.up[a] && C.full.find(p => p.crowd === a); if (r !== undefined) C.role[a] = r; C.busy[a] = 0; C.flow.then[a] = C.flow.ar[a] = 0; if (p?.arms === 'carry_walk') p.hold(null); }
  stop() { this.on = false; this.np = 0; this.part(); this.mesh?.removeFromParent(); }
}
