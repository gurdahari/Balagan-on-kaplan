// What people in a crowd do besides listening: friends stand together and talk, a queue waits for corn, some sit and stand on benches and concrete blocks to see more, others squeeze through.
import { clamp, hash, dist2 } from '../core/util.js';
import { PropGeo } from '../actors/bodies.js';
import { FS } from './far.js';
import { CORNERS } from '../../data/rally.js';
import { AT, GO, OFF } from './flow.js';
import { MV } from './moves.js';
const rnd = Math.random, CIRCLE = [.05, .10, .17, .30];   // share of the people who stand in circles: front, middle, back, pavement
const HOLDS = { corn:[['corn','handR']], drinks:[['water_bottle','handR']] };
export class Folk {
  constructor(c) { this.c = c; this.g = c.g; this.hold = new Map(); }
  /** somebody moves to another place; only before begin() */
  put(a, x, z, yaw) { const c = this.c, k = a*FS, F = c.F; c.hx[a] = F[k] = x; c.hz[a] = F[k+2] = z; if (yaw !== undefined) c.hw[a] = F[k+3] = yaw; c.link(a, x, z); const i = c.bi[a]; if (i >= 0) { const b = c.bans[i]; b.x = x; b.z = z; if (yaw !== undefined) b.yaw = yaw; } }
  role(a, m) { const c = this.c; c.role[a] = c.F[a*FS+7] = m+1; }
  /** before begin(): some of those who have a place do something of their own. S = stands and blocks (edge.js) */
  settle(S, r) { this.hold.clear(); this.about = new Map(); this.used = new Uint8Array(this.c.N); this.gear(); for (const q of S) if (q.kind === 'corn' || q.kind === 'drinks' || q.kind === 'flags') this.queue(q, r); const w = S.filter(q => q.kind === 'toilet'); if (w.length) this.queue(w[w.length>>1], r, 14); this.circles(r); this.perch(S, r); if (w.length || S.some(q => q.kind === 'corn')) this.corners(r); this.t = 3; this.wl = []; }
  gear() { const B = this.g.bodies; if (B.props.corn) return; const p = new PropGeo(); p.tube([0,-.05,0], [0,.06,0], .019, .026, [.93,.92,.88], 0, 9); p.tube([0,.05,0], [0,.13,0], .024, .023, [.95,.70,.16], 0, 9, false); p.tube([0,.13,0], [0,.17,0], .023, .009, [.95,.70,.16], 0, 9); B.prop('corn', p, false); }
  /** two to five people who came together face each other */
  circles(r) {
    const c = this.c, n = c.n0 ?? c.n, F = c.F, Q = c.QC, U = this.used, M = [], P = [], G = c.grp;
    for (let a = 0; a < n; a++) {
      const zn = c.zone[a]; if (U[a] || c.role[a] > .5 || zn > 3 || c.bi[a] >= 0) continue; const g = G[a], want = g < 0 ? 0 : Math.min(c.sets[g].n-1, 1+Math.floor(r()*4)); if (!want || r() > CIRCLE[zn]/(want+1)*1.7) continue;
      const x = c.hx[a], z = c.hz[a], m = c.find(x, z, 1.55, Q); M.length = 0; M.push(a); for (let k = 0; k < want; k++) { let b = -1, bd = 9; for (let i = 0; i < m; i++) { const q = Q.i[i]; if (Q.d[i] < bd && G[q] === g && !U[q] && c.role[q] < .5 && c.bi[q] < 0 && !M.includes(q)) { bd = Q.d[i]; b = q; } } if (b < 0) break; M.push(b); } if (M.length < 2) continue;
      let X = 0, Z = 0; for (const q of M) { X += c.hx[q]; Z += c.hz[q]; } X /= M.length; Z /= M.length; const k = M.length, R = k === 2 ? .40 : .33+.095*k, w0 = Math.atan2(x-X, z-Z); M.sort((p, q) => Math.atan2(c.hx[p]-X, c.hz[p]-Z)-Math.atan2(c.hx[q]-X, c.hz[q]-Z)); const i0 = M.indexOf(a); let ok = true; P.length = 0;
      for (let i = 0; i < k && ok; i++) { const w = w0+(i-i0)*6.2832/k+(r()-.5)*.3, px = X+Math.sin(w)*R, pz = Z+Math.cos(w)*R; if (!c.free(px, pz)) ok = false; for (let j = 0; j < m && ok; j++) { const q = Q.i[j]; if (!M.includes(q) && dist2(c.hx[q], c.hz[q], px, pz) < .40*.40) ok = false; } P.push(px, pz, w+Math.PI+(r()-.5)*.6); } if (!ok) continue;
      const talks = Math.floor(r()*k); for (let i = 0; i < k; i++) { const q = M[i]; U[q] = 1; this.put(q, P[i*3], P[i*3+1], P[i*3+2]); if (i === talks || r() < .22) this.role(q, MV.talk); else if (r() < .3) this.role(q, MV.arms); else if (r() < .10) this.role(q, MV.text); }
    }
  }
  /** circles of friends outside the barriers, each a company of its own */
  corners(r) {
    const c = this.c, one = (x, z, yaw, g, i, k) => { const av = c.pick(r()), a = c.add(av, x, z, yaw, { zone:3, camp:0, seed:r(), role:i === k ? MV.talk+1 : r() < .25 ? MV.arms+1 : r() < .15 ? MV.text+1 : 0, tint:c.cloth(av, true), tone:.8+r()*.34, girth:0 }); if (a < 0) return; this.used[a] = 1; c.grp[a] = g; c.sets[g].n++; if (c.sets[g].a === undefined) c.sets[g].a = a; this.about.set(a, 'p_corner'); };
    for (const [x, z, n] of CORNERS) { const g = c.sets.length, k = Math.floor(r()*n), R = .34+.095*n, w0 = r()*6.28; c.sets.push({ n:0, a:undefined, big:false, rel:0 }); for (let i = 0; i < n; i++) { const w = w0+i*6.2832/n+(r()-.5)*.3; one(x+Math.sin(w)*R, z+Math.cos(w)*R, w+Math.PI+(r()-.5)*.5, g, i, k); } }
  }
  /** the nearest who is free walks up to x, z before anybody looks */
  call(x, z, yaw, reach = 5) { const c = this.c, Q = c.QC, m = c.find(x, z, reach, Q); let b = -1, bd = 1e9; for (let i = 0; i < m; i++) { const q = Q.i[i]; if (Q.d[i] < bd && !this.used[q] && c.role[q] < .5 && c.bi[q] < 0 && c.camp[q] === 0) { bd = Q.d[i]; b = q; } } if (b < 0) return -1; this.used[b] = 1; this.put(b, x, z, yaw); for (let i = 0; i < m; i++) { const q = Q.i[i], X = c.hx[q]-x, Z = c.hz[q]-z, d = Math.hypot(X, Z); if (q !== b && !this.used[q] && d < .46) this.put(q, x+X/(d || 1)*.52+.01, z+Z/(d || 1)*.52); } return b; }
  /** a stand: one pays, some wait in a line, some eat next to it */
  queue(q, r, reach = 5) {
    const co = Math.cos(q.yaw), s = Math.sin(q.yaw), W = (a, b) => [q.x+a*co+b*s, q.z-a*s+b*co], n = q.kind === 'flags' ? 2 : 4+Math.floor(r()*3), wc = q.kind === 'toilet'; let a = (r()-.5)*.5, b = 1.02, w = (r()-.5)*.5;
    for (let i = 0; i < n; i++) { const [x, z] = W(a, b); if (this.c.free(x, z)) { const p = this.call(x, z, q.yaw+Math.PI+(r()-.5)*.4+(i ? w : 0), reach); if (wc && p >= 0) { this.about.set(p, 'p_toilet'); this.role(p, r() < .4 ? MV.arms : r() < .4 ? MV.text : MV.idle); } } w += (r()-.5)*.35+(a > 0 ? .1 : -.1); a += Math.sin(w)*.66; b += Math.cos(w)*.66; }
    if (HOLDS[q.kind]) for (let i = 0; i < 6; i++) { const v = (i&1 ? 1 : -1)*(1.15+r()*.9), d = .5+r()*2.4, [x, z] = W(v+(v > 0 ? .8 : -.8), d); if (!this.c.free(x, z)) continue; const p = this.call(x, z, q.yaw+Math.PI*.5*(v > 0 ? -1 : 1)+(r()-.5)*1.4, 4); if (p >= 0) { this.role(p, MV.eat); this.hold.set(p, HOLDS[q.kind]); } }
  }
  /** benches, planters, electric cabinets and concrete blocks: up there one sees more */
  perch(S, r) {
    const c = this.c, K = this.g.props.k, T = PL => { const L = []; for (const k in PL) for (const F of K[k] || []) for (const t of F.items) if (c.inside(t.x, t.z, 8)) L.push([t, ...PL[k]]); return L; }, st = c.stage;
    const up = (x, z, y, yaw, sit) => { const av = c.pick(r()), t = c.cloth(av, true), a = c.add(av, x, z, yaw, { zone:3, camp:0, y, seed:r(), role:sit ? MV.seat+1 : r() < .3 ? MV.film+1 : 0, tint:t, tone:.8+r()*.34, girth:0 }); if (a >= 0) this.used[a] = 1; };
    // [height of the seat, places next to each other, distance, share that sits]
    for (const [t, h, n, d, sit] of T({ bench:[.44, 3, .52, .3], planter:[.72, 2, .7, .7] })) { const y = (t.y0 ?? this.g.city.T(t.x, t.z))+.13+h, face = Math.atan2(st.x-t.x, st.z-t.z), k0 = r() < .8 ? 0 : 1; for (let i = k0; i < n; i++) { const o = (i-(n-1)/2)*d, s = r() < sit; up(t.x+Math.cos(t.yaw)*o, t.z-Math.sin(t.yaw)*o, s ? y-.45 : y, s ? t.yaw : face+(r()-.5)*.5, s); } }
    for (const q of S) if (q.kind === 'block') { const y = q.y+.80, n = 1+Math.floor(r()*2.6), face = Math.atan2(st.x-q.x, st.z-q.z); let o = -(n-1)*.36; for (let i = 0; i < n; i++, o += .72) { const s = r() < .6; up(q.x+Math.cos(q.yaw)*o, q.z-Math.sin(q.yaw)*o, s ? y-.45 : y, s ? q.yaw+(Math.abs(Math.sin(q.yaw-face)) > .9 || Math.cos(q.yaw-face) > 0 ? 0 : Math.PI) : face, s); } }
  }
  /** two people change places, both walk through the crowd; the feet slow down where it is dense */
  swap(a, b, k = .72) { const c = this.c, x = c.hx[a], z = c.hz[a], w = c.hw[a], y = c.hy[a]; c.seat(a, c.hx[b], c.hz[b], c.hw[b]); c.seat(b, x, z, w); c.hy[b] = y; c.flow.slow[a] = c.flow.slow[b] = k; c.flow.home(a); c.flow.home(b); }
  still(a) { const c = this.c; return c.st[a] === AT && c.role[a] < .5 && !this.used[a] && c.camp[a] === 0 && !(c.busy[a] > c.t); }
  /** along the two lanes that the crowd leaves free people walk up and down all evening: two who stand near the same lane change places */
  stroll(dt) {
    const c = this.c, g = this.g, W = this.ways, L = this.wl ||= []; if (!W || (this.ts = (this.ts || 0)-dt) > 0) return; this.ts = .22; for (let i = L.length-1; i >= 0; i--) if (c.st[L[i]] === AT || c.st[L[i]] === OFF) { L[i] = L[L.length-1]; L.pop(); } if (L.length > 44 || c.fear > .3 || g.rally.phase !== 'stage') return;
    const e = g.R.cam.position, Q = c.QA, X = e.x+(rnd()-.5)*190, F = c.flow, k = rnd() < .5 ? 0 : 2, R = F.routes[W[k]], get = x => { F.point(R, F.metre(R, x, k ? -47 : -79), 0); const n = c.find(F.tx, F.tz, 6, Q); for (let i = 0; i < 6 && n; i++) { const q = Q.i[Math.floor(rnd()*n)]; if (this.still(q) && c.hx[q] < 330) return q; } return -1; };
    const a = get(X), b = get(X+(rnd() < .5 ? 1 : -1)*(26+rnd()*70)); if (a < 0 || b < 0 || Math.abs(c.hx[a]-c.hx[b]) < 12) return; const go = (p, x0, z0, x1, z1) => { const i = W[k+(x1 > x0 ? 0 : 1)], r = F.routes[i]; F.path(p, i, F.metre(r, x0, z0), -.15-rnd()*.8, .94+rnd()*.3, F.metre(r, x1, z1)); L.push(p); }, xa = c.hx[a], za = c.hz[a], ya = c.hy[a], wa = c.hw[a], xb = c.hx[b], zb = c.hz[b]; c.seat(a, xb, zb, c.hw[b]); c.seat(b, xa, za, wa); c.hy[b] = ya; go(a, xa, za, xb, zb); go(b, xb, zb, xa, za);
  }
  /** near the player somebody always squeezes past: one from the left and one from the right change places, now and then a friend holds on to them */
  update(dt) {
    const c = this.c, g = this.g; if (!c.on || !this.used) return; this.stroll(dt); if ((this.t -= dt) > 0) return; this.t = 2.2+rnd()*3.4; if (c.fear > .3 || !g.started || g.player.car) return; const cam = g.R.cam, e = cam.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, fx = -e[8]/l, fz = -e[10]/l, P = g.player.pos; if (!c.inside(P.x, P.z)) return; const Q = c.QA, side = rnd() < .5 ? 1 : -1, ahead = 2.6+rnd()*5, X = P.x+fx*ahead, Z = P.z+fz*ahead, get = s => { const x = X-fz*s*(8+rnd()*4)+fx*(rnd()-.5)*4, z = Z+fx*s*(8+rnd()*4)+fz*(rnd()-.5)*4, n = c.find(x, z, 1.6, Q); let b = -1, bd = 9; for (let i = 0; i < n; i++) if (Q.d[i] < bd && this.still(Q.i[i])) { bd = Q.d[i]; b = Q.i[i]; } return b; };
    const a = get(side), b = get(-side); if (a < 0 || b < 0 || a === b) return; this.swap(a, b); if (rnd() < .4) { const mate = p => { const n = c.find(c.px(p), c.pz(p), 1.3, Q); for (let i = 0; i < n; i++) if (Q.i[i] !== p && this.still(Q.i[i])) return Q.i[i]; return -1; }, a2 = mate(a), b2 = mate(b); if (a2 >= 0 && b2 >= 0 && a2 !== b2) this.swap(a2, b2, .70); }
  }
}
