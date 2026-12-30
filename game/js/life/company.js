// People who belong together stay together: one path, one pace, one decision at the kerb; if one stops the others stop, if one is hurt the others kneel, nobody disappears alone and nobody parts without a goodbye.
// p.co = the company of a person. people.js asks it where to go, how fast and on which side; js/life/converse.js lets them talk. Rows: data/company.js. The rule: docs/SENSE.md, explained in docs/MINDS.md
import { goTo } from '../combat/brains.js';
import { TIES, WAYS, SHARE, DUETS, PLANNED } from '../../data/company.js';
import { find, flow, plan, Visit, ways } from './visit.js';
import { Lost } from './lost.js';
import { freeHands } from '../actors/ways.js';
import { clamp, damp, dampAngle, dist2 } from '../core/util.js';
const R = Math.random, words = s => s ? s.split(' ') : [], one = L => L[R()*L.length|0], old = av => !!av.tags?.includes?.('older'), PLAIN = /^(police|medical|construction|delivery)/, half = (s, f) => { const [a, b = a] = s.split('|'); return f ? b : a; };
/** what a thread may ask for: the tie itself and what it counts as */
export const counts = (tie, L) => !L || L.includes(tie) || words(TIES[tie]?.is).some(k => L.includes(k));
const OFF = [0, 0, 0, 0], WIDE = [-1.35, 1.45];
/** of the couples and dates so many are two women or two men */
const SAME = 1/7;
/** places that are only a direction: home, work, the sea, the rally */
const FAR = { home:(C, p) => spot(C.K.g.minds?.of(p)?.life?.home, p), work:(C, p) => spot(C.K.g.minds?.of(p)?.life?.work, p), beach:(C, p) => ({ x:p.x-700, z:p.z-60 }), rally:C => C.K.g.rally?.on && C.K.g.rally.stage ? { x:C.K.g.rally.stage.x, z:C.K.g.rally.stage.z } : null, corner:(C, p) => C.K.goal(p) }, spot = (h, p) => h && h.x != null && dist2(h.x, h.z, p.x, p.z) > 900 ? { x:h.x, z:h.z } : null;

export class Company {
  constructor(K, m, tie, o = {}) {
    this.K = K; this.m = m; this.tie = tie; this.D = TIES[tie]; this.id = K.n = (K.n || 0)+1; this.state = o.state || 'walk'; this.way = one(words(this.D.way)); this.side = o.side ?? .08+R()*.2; this.at = o.at || null; this.tb = o.tb || null; this.turn = new Map(); this.path = []; this.goal = o.goal || null; this.plan = o.plan || null; this.v = 0; this.ref = 0; this.row = 0; this.goE = null; this.goT = 0; this.tc = R()*.2; this.out = null; this.t0 = K.T; this.conv = null; this.known = new Set(); this.done = new Set(); this.going = false; this.halt = 0; this.care = null; this.met = this.D.met; this.visit = null; this.want = null; this.eye = null; this.rest = K.T+130+R()*420;
    const [a, b] = this.D.far; this.until = K.T+60*(a+R()*(b-a)); this.next = K.T+45+R()*110; this.v0 = 9; const low = tie === 'carer' || m.some(p => old(p.av)) ? .66 : .96; if (this.state === 'walk') for (const p of m) if (p.v0 < low) { K.g.way?.(p, 'plain'); p.walk0 = null; p.v0 = Math.max(p.v0, low); } /* nobody creeps because one of them has a slow way of walking */ for (const p of m) { this.v0 = Math.min(this.v0, p.v0); p.co = this; p.along = 0; p.join = false; } this.v0 *= this.D.v; this.flip = tie !== 'carer' && m.length === 2 && (m[0].sex !== m[1].sex ? m[0].sex === 'm' : R() < .5); this.gait();
  }
  get T() { return this.K.T; }
  get near() { let d = 1e9; for (const p of this.m) if (p.d2 < d) d = p.d2; return d; }
  /** hand in hand, arm in arm, arm round the shoulder have walks of their own; flip = the two change roles */
  gait(on = true) { const W = WAYS[this.way], lib = this.K.g.people.lib; if (W.load && on) for (const [k, p] of this.m.entries()) { p.load = W.load; for (let i = p.wear.length-1; i >= 0; i--) if (/^hand/.test(p.wear[i][1])) p.wear.splice(i, 1); p.idle0 ||= p.idle; p.idle = lib.get([].concat(W.idle)[k] || [].concat(W.idle)[0], p.sex) || p.idle; if (p.an?.base) p.an.base = { ...p.an.base, idle:p.idle.name }; } else for (const p of this.m) if (p.idle0) { p.load = null; p.idle = p.idle0; p.idle0 = null; if (p.an?.base) p.an.base = { ...p.an.base, idle:p.idle.name }; } const c = on && this.state !== 'crowd' && this.m.length === 2 && (this.flip && W.alt || W.clip); this.m.forEach((p, i) => { const n = c ? c[i] : p.limp && p.walk0 ? p.limp > .7 ? 'walk_bruised' : 'walk_injured' : p.walk0 || null; if (!n || p.walk?.name === n) return; p.walk0 ||= p.walk.name; const w = this.K.g.people.lib.get(n, p.sex); if (!w) return; p.walk = w; const a = p.an; if (a?.base) { a.base = { ...a.base, walk:n }; if (!a.legs) a.setLoco(a.base); } }); }
  /** the place of somebody in the company: how far ahead and how far to the side */
  slot(i) { const W = WAYS[this.way], n = this.m.length, row = this.row > this.T; OFF[0] = row ? WAYS.row.f[i] ?? -i : W.f?.[i] ?? (n > 3 ? (i > 1 ? -.9 : 0) : 0); OFF[1] = row ? 0 : n > 3 ? ((i%2)-.5)*W.d : (i-(n-1)/2)*W.d; return OFF; }
  // ------------------------------------------------------------------ what people.js asks while they walk
  /** the next stretch: chosen once for all */
  step(p, E, away) { let F = this.turn.get(E); if (F === undefined) { F = !away && this.visit?.k === 'way' && this.toward(E) || this.K.g.people.next(p, E, away); this.turn.set(E, F); this.path.push(E); if (this.path.length > 5) { const o = this.path.shift(); if (!this.m.some(q => q.edge === o)) this.turn.delete(o); } } return F; }
  /** somebody has reached the end of a stretch */
  past(p, E) { p.along += E.len; for (const q of this.m) if (q !== p && !q.join && (q.edge === E || q.along < p.along-.02)) return; this.turn.delete(E); } /* on short stretches somebody can still be on the one before: he must find the same turning */
  /** one decision at the kerb: they go when all have arrived and the way is free */
  cross(p, F) { const T = this.T; if (this.goE === F && this.goT > T) return true; for (const q of this.m) if (q !== p && q.state === 'walk' && !q.brain && Math.abs(q.along+q.cs-p.along-p.cs) > 2.4) return false; if (!this.K.g.people.mayCross(p, F)) return false; this.goE = F; this.goT = T+4; return true; }
  /** speed that keeps everybody in his place */
  pace(p, s) { p.cs = s; if (p.edge.t) return Math.max(this.v, this.v0); /* nobody waits in the middle of the road */ const i = this.m.indexOf(p), f = this.slot(i)[0], d = this.ref+f-(p.along+s); return clamp(this.v+d*1.2, 0, this.v+1.2); }
  /** the side somebody walks on; the free strip of the pavement is looked for three times a second */
  lane(p, E, s, near) {
    const T = this.T, i = this.m.indexOf(p); if (near && !E.t && (this.laneT || 0) < T) { this.laneT = T+.33; const L = WAYS[this.way], need = (Math.min(this.m.length, 3)-1)*L.d+.62; let lo = -1.35, hi = 1.45; const c = this.side; for (const q of E.obs) { if (s < q[0]-2.4 || s > q[1]+.6) continue; const a = q[2]-.05, b = q[3]+.05; if (b < c || (a <= c && c-a > b-c)) lo = Math.max(lo, b); else hi = Math.min(hi, a); } const m = this.mid ?? c, at = clamp(m, lo+.2, Math.max(lo+.2, hi-.2)); for (let k = 0; k < 2; k++) { const W = this.K.strip(E, k ? s+1.5 : s-.2, at, p.y); lo = Math.max(lo, W[0]); hi = Math.min(hi, W[1]); } this.lo = lo; this.hi = hi; if (hi-lo < need) { this.row = Math.max(this.row, T+1.3); this.mid = hi-lo < .5 ? (lo+hi)/2 : clamp(m, lo+.25, hi-.25); } else if (this.row < T) this.mid = clamp(c, lo+need/2, hi-need/2); }
    if (this.shift && this.shift.t < T) this.shift = null; const o = this.slot(i)[1]; return (this.shift ? this.shift.o : this.mid ?? this.side)+o*(E.t ? 1.15 : 1);
  }
  /** nobody of them is pushed on to a wall or off the kerb, whoever comes towards them */
  keep(o) { return this.laneT > this.T && this.hi > this.lo ? clamp(o, Math.min(this.lo+.24, this.mid ?? 0), Math.max(this.hi-.24, this.mid ?? 0)) : o; }
  /** somebody comes towards them: in a row and to one side */
  meet(o) { const T = this.T; this.row = Math.max(this.row, T+1.5); if (!this.shift) this.shift = { o:clamp(o, -1.3, 1.4), t:T+1.5 }; }
  /** nobody of them is in the way of the others */
  has(q) { return q.co === this; }
  // ------------------------------------------------------------------ what holds them up
  /** has something else to do just now */
  busy(p) { if (this.state === 'crowd') return p.state !== 'crowd' || p.rag || p.foe || p.busy > this.T; return !!(p.brain || p.rag || p.foe || p.leap || p.inCar || p.own && p.own !== 'co' || p.busy > this.T || !/^(walk|watch|chat|sit)$/.test(p.state)); }
  /** everything that keeps the company together; five times a second */
  check() {
    const T = this.T, m = this.m, K = this.K; for (let i = m.length-1; i >= 0; i--) { const p = m[i]; if (p.gone || p.co !== this) { m.splice(i, 1); if (p.gone && !this.going) K.stats.lost++; if (p.co === this) p.co = null; } } if (m.length < 2) { this.end(); return; }
    if (this.state === 'crowd') { if (m.some(p => p.state !== 'crowd' || !p.alive)) this.end(); else if (K.talk?.loud === this && this.near < 25) for (const p of m) p.kept = T+1.5; return; } // two in the crowd of the rally: they stay where they are
    if (this.visit) { if (this.care) this.visit.abort(); else if (this.visit.check(T)) { this.out = null; return; } }
    if (this.lost) this.lost.check(T); let out = null, stop = 0, back = null; for (const p of m) { if (!p.alive && p.state === 'down' && !p.rag) p.over = (p.over || T); if (this.busy(p)) out = p; else if (p.state === 'watch' && !p.held_) { if (p.edge?.t && !this.care) p.until = Math.min(p.until, T); stop = Math.max(stop, p.until || 0); } if (p.join && p.state === 'walk') back = p; }
    if (this.state === 'walk' && !out && !back) this.near_();
    if (this.care) this.nurse(T); this.out = out; if (this.state === 'sit') { if (!m.every(p => p.state === 'sit')) { if (!out) this.walkOn(); } else if (T > this.rest && !out) { const V = this.K.talk; if (V?.loud === this && this.conv?.on) this.rest = T+6; else this.rise(); } return; }
    if (out || back || this.halt > T || stop > T+.2) { // the others wait and look
      const at = out || back; for (const p of m) { if (p === at || this.busy(p) || p.join && p !== at || !at && p.state === 'walk' && p.edge?.t) continue; /* nobody stops to chat in the middle of the road */ if (this.state === 'stand' && p.state === 'chat') { if (at && at !== p) p.lookAt(at.x, (at.y ?? 0)+1.55, at.z, .8); continue; } if (p.state === 'walk') { if (!p.lag) { p.lag = T+.1+R()*(this.halt > T ? .15 : .75); continue; } if (p.lag > T) continue; p.state = 'watch'; p.held_ = true; } if (p.held_) { p.until = T+.6; const f = this.eye?.t > T ? this.eye : this.halt > T && this.talks ? this.other(p) : at; if (f && !K.g.present?.holds(p)) p.face = [f.x, f.z]; } }
      if (out && (out.d2 < 900) && dist2(out.x, out.z, m[0] === out ? m[1].x : m[0].x, m[0] === out ? m[1].z : m[0].z) > 42) this.after(out);
    } else for (const p of m) { p.lag = 0; if (p.held_) { p.held_ = false; if (p.state === 'watch') p.until = T-1; } }
    if (this.state === 'walk') this.line(); else if (this.state === 'stand' && T > this.next && !out && !(this.conv?.busy) && !K.quiet) { if (T > this.until && this.near > 900) this.part(); else this.walkOn(); return; }
    if (T > this.until && !out && this.state === 'walk') { if (this.near < 25*25 && T < this.until+240) return; this.part(); }
  }
  /** whoever walks together stays together: somebody who has got away from the others, for whatever reason, comes back to them and they wait */
  near_() { const m = this.m, a = m[0], lim = 2.7+m.length*.35; let b = null, bd = lim*lim; for (const p of m) { if (p.state !== 'walk' || p.edge?.t) return; const d = p === a ? 0 : dist2(p.x, p.z, a.x, a.z); if (d > bd && (p.edge !== a.edge || d > bd*2)) { bd = d; b = p; } } if (!b) return; const x = m.length === 2 && a.along+(a.cs || 0) < b.along+(b.cs || 0) ? a : b; x.join = true; x.joinT = 0; x.nxE = null; this.K.stats.strays = (this.K.stats.strays || 0)+1; }
  /** the one who looks at somebody while they stand */
  other(p) { const s = this.talks; return s && s !== p ? s : this.m.find(q => q !== p); }
  /** the common front line and how fast it moves: whoever is behind makes the others slower */
  line() { let a = 0, n = 0, lag = 0; const m = this.m; for (let i = 0; i < m.length; i++) { const p = m[i]; if (p.join || p.cs === undefined || !p.edge) continue; const d = p.along+p.cs-this.slot(i)[0]; a += d; n++; } if (n) { a /= n; if (Math.abs(a-this.ref) > 8) this.ref = a; for (let i = 0; i < m.length; i++) { const p = m[i]; if (!p.join && p.cs !== undefined) lag = Math.max(lag, a-(p.along+p.cs-this.slot(i)[0])); } } this.ref0 = a; this.vT = this.v0*(this.slow || 1)*clamp(1-(lag-.7)/2, .12, 1); if (lag > 3.4 && this.near < 300 && (this.callT || 0) < this.T) { this.callT = this.T+14; const p = m.reduce((b, q) => q.along+(q.cs || 0) < b.along+(b.cs || 0) ? q : b); this.K.say(p, 'wait_up', m.find(q => q !== p)); } }
  /** every frame: the line moves */
  move(dt) { if (this.state !== 'walk') return; let n = 0; for (const p of this.m) if (p.state === 'walk' && !p.join && !p.brain) n++; const on = n === this.m.length; this.v = damp(this.v, on ? this.vT || this.v0 : 0, 4, dt); if (on) { this.ref += this.v*dt; if (this.ref0 !== undefined) this.ref += (this.ref0-this.ref)*Math.min(1, dt*2.2); } else if (this.ref0 !== undefined) this.ref = this.ref0; }
  /** back to the others in a straight line; true = done for this frame, false = he walks as usual */
  come(p, dt) {
    const T = this.T, m = this.m; if (this.state === 'stand') { const i = m.indexOf(p), a = this.at, w = i/m.length*6.283+(this.a0 || 0); return this.to(p, a[0]+Math.sin(w)*.55, a[1]+Math.cos(w)*.55, dt, () => { p.state = 'chat'; p.join = false; p.act('listen', { fade:.3 }); p.yaw = w+Math.PI; }); }
    const u = this.out; if (u && u !== p && !u.gone && !u.inCar && u.d2 < 3600) { const dx = p.x-u.x, dz = p.z-u.z, D = Math.hypot(dx, dz) || 1, r = u.foe ? 4.6 : 2.3; if (D > r+1) return this.to(p, u.x+dx/D*r, u.z+dz/D*r, dt, () => {}); p.join = false; p.state = 'watch'; p.held_ = true; p.until = T+.8; p.face = [u.x, u.z]; return true; } /* beside the one who is busy */
    let l = null; for (const q of m) if (q !== p && !q.join && q.edge && q.alive && !q.rag && (q.state === 'walk' || q.state === 'watch' || q.state === 'flee')) { l = q; break; } if (!l) { p.join = false; if (p.edge && !this.keeps(p)) p.edge = null; if (!p.edge) this.K.g.people.attach(p); this.ref = p.along+(p.cs || 0); return !p.edge; }
    const E = l.edge, i = m.indexOf(p), j = m.indexOf(l), f = this.slot(i)[0], o = this.slot(i)[1], g = this.slot(j)[0], h = this.slot(j)[1], X = l.x+E.dx*(f-g)+E.nx*(o-h), Z = l.z+E.dz*(f-g)+E.nz*(o-h); return this.to(p, X, Z, dt, () => { p.join = false; p.edge = E; p.nxE = l.nxE; p.go = l.go; p.along = l.along; p.cs = (p.x-E.x)*E.dx+(p.z-E.z)*E.dz; });
  }
  to(p, x, z, dt, done) { const dx = x-p.x, dz = z-p.z, D = Math.hypot(dx, dz); if (D < .32) { done(); return false; } const v = p.state === 'flee' ? 4.4 : D > 6 ? 3 : D > 2 ? 1.9 : .7+D*.6; if (p.d2 < 1600) goTo(this.K.g.combat, p, x, z, v, dt, .3); /* round walls, tables and cars */ else { p.v = damp(p.v, v, 6, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 8, dt); p.x += dx/D*p.v*dt; p.z += dz/D*p.v*dt; } if ((p.joinT = (p.joinT || 0)+dt) > 14) { p.joinT = 0; if (p.d2 > 900) { p.x = x; p.z = z; } } return true; }
  /** is he still on the pavement he left? */
  keeps(p) { const E = p.edge; if (!E) return false; const s = (p.x-E.x)*E.dx+(p.z-E.z)*E.dz, o = (p.x-E.x)*E.nx+(p.z-E.z)*E.nz; return Math.abs(o) < 2.6 && s > -1.6 && s < E.len+1.6; }
  /** somebody walks again after a stop, a deed or a fright: on his old stretch if he stands beside it, else back to the others */
  again(p) { p.held_ = false; if (p.join) return; const o = this.m.find(q => q !== p && q.edge && !q.join); if (this.state === 'stand' || !this.keeps(p) || o && dist2(o.x, o.z, p.x, p.z) > 9) { p.join = true; p.joinT = 0; p.nxE = null; } }
  /** the one who runs after a thief, helps somebody or looks at something further on is followed: see come() */
  after(q) { for (const p of this.m) if (p !== q && !this.busy(p) && (!p.join || p.state === 'watch') && this.state === 'walk') { p.join = true; p.held_ = false; p.state = 'walk'; } }
  // ------------------------------------------------------------------ together
  /** everybody stands still for s seconds and faces the others; firm = the talk does not set them going before that */
  stand(s, firm) { this.halt = Math.max(this.halt, this.T+s); if (firm) this.firm = this.T+s; }
  go(now) { if (now) this.firm = 0; this.halt = this.firm > this.T ? this.firm : 0; }
  /** the standing circle dissolves into walkers */
  walkOn(goal) { if (this.state === 'crowd') return; goal ||= this.K.goal(this.m[0]); const P = this.K.g.people, m = this.m, T = this.T; let l = null; for (const p of m) { if (this.busy(p)) { p.join = true; continue; } if (p.spot) { p.spot.occ--; p.spot = null; } p.act(null); p.hold(null); p.arms = null; p.group = null; p.state = 'walk'; p.edge = null; p.nxE = null; p.cs = undefined; if (!l && P.attach(p)) { l = p; p.edge = this.K.facing(p, goal); p.along = 0; p.join = false; } else { p.join = true; p.joinT = 0; } } this.state = 'walk'; this.tb = null; this.ref = 0; this.ref0 = undefined; this.turn.clear(); this.path.length = 0; this.next = T+60+R()*120; this.goal = goal; this.K.stats.on++; }
  /** they want to go there (a key of PLACES): the nearest one with room, or just the direction; o.who = one of them goes in, the others wait. true = there is one */
  head(kind, o) { const p = this.m[0]; if (this.over || this.state === 'crowd' || this.visit && this.visit.k !== 'way') return false; const to = FAR[kind], G = to ? to(this, p) : find(this.K, p, kind, this.m.length, o?.r); if (!G) return false; if (this.state === 'sit') { this.want = [kind, o]; this.rise(); return true; } this.visit?.drop(); if (this.state === 'stand') this.walkOn(); const W = to ? 1 : this.lead(G); if (!W) return false; this.go(true); this.goal = G; this.plan = kind; if (!to) { this.visit = new Visit(this, G, o); this.visit.flow = W; } return true; }
  /** a point they walk up to: G = { kind, x, z, verb, t = who or what the verb is for, eye }; whoever is meant (o.who) does it, the others look on */
  to_(G, o) { if (this.over || this.state !== 'walk') return false; this.visit?.drop(); const W = this.lead(G, 14); this.go(true); this.goal = G; this.plan = G.kind; this.visit = new Visit(this, G, o); this.visit.flow = W; return true; }
  /** the next stretch on the way to the place of the visit */
  toward(E) { const W = this.visit.flow, n = W?.N.get(E.b); if (n === undefined) return null; const e = this.K.g.graph.pn[E.b].e.find(e => e.to === n); return e ? this.K.g.people.edge(E.b, n, e) : null; }
  /** the way there on foot; they turn round when that is shorter; false = too far or none */
  lead(G, off) { const W = flow(this.K.g, G.x, G.z, 260, off), m = this.m; if (!W) return null; let p = m[0]; for (const q of m) if (q.edge && q.along+(q.cs || 0) > p.along+(p.cs || 0)) p = q; const E = p.edge; if (!E || p.cs === undefined) return W; const [a, b] = ways(W, E, p.cs); if (Math.min(a, b) > 330) return null; if (b < a) this.back(); else if (m.every(q => q.edge === E && !q.nxE)) this.turn.delete(E); return W; }
  /** something was forgotten: they turn round */
  back() { if (this.state !== 'walk') return; const p = this.m[0], s = Math.sin(p.yaw), c = Math.cos(p.yaw); this.visit?.drop(); this.go(true); p.from = { x:p.x+s*30, z:p.z+c*30 }; this.walkOn({ x:p.x-s*260, z:p.z-c*260 }); p.from = null; }
  /** those who sit get up and go on */
  rise() { if (this.seats) { this.seats(); return; } if (this.state !== 'sit' || this.visit) return; Visit.rise(this); if (R() < .3) { const p = this.m[R()*this.m.length|0], x = p.x, y = p.y, z = p.z; this.K.g.after(2.6, () => { if (!this.over && !p.gone) Lost.drop(this, p, x, y, z); }); } }
  /** they stop here for s seconds and stand in a circle */
  round(x, z, s) { if (this.state === 'crowd') return; this.state = 'stand'; this.at = [x, z]; this.a0 = R()*6.283; this.tb = null; this.next = this.T+s; for (const p of this.m) if (!this.busy(p)) { p.state = 'walk'; p.join = true; p.joinT = 0; p.held_ = false; } }
  /** they flee as one */
  run(p, from, s) { if (this.fleeing) return; this.fleeing = true; this.visit?.abort(); for (const q of this.m) if (q !== p && q.alive && !q.rag && !q.foe && q.state !== 'flee') { this.K.g.people.flee(q, from, s+R()*.6); if (!q.edge || p.edge && q.edge !== p.edge && !this.path.includes(q.edge)) { q.join = true; q.joinT = 0; } } this.fleeing = false; this.state = 'walk'; }
  /** somebody lies on the ground: the others come, kneel and call for help */
  hurt(p) { if (this.state === 'crowd') return; this.care = { p, t:this.T+1.3, end:this.T+75, n:0 }; for (const q of this.m) if (q !== p && !this.busy(q)) { q.lookAt(p.x, (p.y ?? 0)+.4, p.z, 6); q.mood = 1; } }
  nurse(T) {
    const c = this.care, p = c.p; if (p.gone || !p.alive && T > c.t+45 || T > c.end || p.alive && !/^(down|up)$/.test(p.state) && T > c.t) { this.care = null; for (const q of this.m) if (q.brain === this.kneel_) { q.brain = null; q.own = null; q.act(null); q.arms = null; q.state = 'walk'; this.again(q); } if (!p.gone && p.alive) { this.K.g.combat.help.slow(p); this.K.after(p, this); } return; }
    if (T < c.t) return; this.kneel_ ||= (q, dt) => this.kneel(q, dt); this.m.forEach((q, i) => { if (q === p || this.busy(q) || q.state === 'sit') return; q.state = 'watch'; q.until = 1e9; q.own = 'co'; q.brain = this.kneel_; q.kn = 0; q.ang = c.n++*2.4+1; });
  }
  kneel(q, dt) { const c = this.care, p = c?.p; if (!p || p.gone) { q.brain = null; q.own = null; q.state = 'walk'; this.again(q); return; } const X = p.x+Math.sin(q.ang)*.8, Z = p.z+Math.cos(q.ang)*.8; if (!q.kn) { if (this.to(q, X, Z, dt, () => {})) { if ((q.joinT || 0) > 9) q.kn = 1; return; } q.kn = 1; q.v = 0; q.joinT = 0; const first = c.n > 0 && !c.by; if (first) c.by = q; q.act(first ? 'kneel_help' : 'phone_talk', { fade:.35 }); this.K.say(q, first ? 'co_hurt' : 'co_call', p); } q.v = 0; q.yaw = dampAngle(q.yaw, Math.atan2(p.x-q.x, p.z-q.z), 7, dt); }
  /** a hurt knee limps the whole evening, and the others walk as slowly as he does; of two the other one lends his shoulder */
  limp(p) { if (this.m.length === 2 && p.limp > .7 && this.m.every(q => q.alive && !q.rag)) { this.way = 'support'; this.flip = this.m[1] === p; for (const q of this.m) freeHands(this.K.g, q); p.v0 = Math.min(p.v0, .62); this.v0 = Math.min(this.v0, p.v0); this.gait(); return; }
    const w = this.K.g.people.lib.get(p.limp > .7 ? 'walk_bruised' : 'walk_injured', p.sex) || p.walk; p.walk0 ||= p.walk.name; p.walk = w; p.v0 = Math.min(p.v0, p.limp > .7 ? .62 : .85); if (p.an?.base) { p.an.base = { ...p.an.base, walk:w.name }; p.an.setLoco(p.an.base); } this.v0 = Math.min(this.v0, p.v0); this.way = 'side'; }
  /** two motions that fit into each other; seconds */
  duet(p, q, k) { const D = DUETS[k], K = this.K; if (!D || this.state === 'crowd' || p.state === 'sit' || q.state === 'sit' || this.busy(p) || this.busy(q)) return 0; const dx = q.x-p.x, dz = q.z-p.z, l = Math.hypot(dx, dz) || 1, a = Math.atan2(dx, dz), h = (l-D[2])/2, G = K.g.life; if (l > 2.6) return 0; for (const [o, s, c, y] of [[p, 1, D[0], a], [q, -1, D[1], a+Math.PI]]) { o.state = 'watch'; o.held_ = true; o.until = this.T+D[3]+.6; o.face = null; G.glide = (G.glide || []).filter(g => g.p !== o); G.glide.push({ p:o, x:o.x+dx/l*h*s, z:o.z+dz/l*h*s, yaw:y, t:.4 }); K.g.after(.3, () => { if (!o.gone && !o.rag && o.state === 'watch') { o.act(c, { fade:.25 }); K.g.after(D[3], () => { if (!o.gone && !o.rag && o.pose === c) o.act(null, { fade:.35 }); }); } }); } this.halt = Math.max(this.halt, this.T+D[3]+.7); return D[3]+.4; }
  /** they part: the reason and the goodbye first (converse.js), then everybody goes his way and looks back */
  part() { if (this.parting) return; this.parting = true; this.until = 1e9; if (!this.K.talk?.bye(this)) this.split(); }
  split() {
    const T = this.T, m = [...this.m], P = this.K.g.people; this.K.stats.parted++; this.end(); m.forEach((p, i) => { p.bye = T; if (this.busy(p)) return; if (p.state === 'chat' || p.state === 'watch') p.act(null); p.state = 'walk'; p.group = null; p.goal = this.K.goal(p, i ? (this.K.dir || 0)+Math.PI*(.6+R()*.8) : this.K.dir = R()*6.283); p.edge = null; p.nxE = null; if (P.attach(p)) { p.edge = this.K.facing(p, p.goal); const E = p.edge, F = m[0].edge; if (i && E === F && i%2) { p.edge = this.K.facing(p, { x:p.x-E.dx*50, z:p.z-E.dz*50 }); p.goal = this.K.goal(p, Math.atan2(p.edge.dx, p.edge.dz)); } } /* not side by side again after a goodbye */ const o = m[(i+1)%m.length]; this.K.g.after(2.2+R()*2, () => { if (p.gone || o.gone || p.rag || p.state !== 'walk') return; p.lookAt(o.x, (o.y ?? 0)+1.55, o.z, 1.6); if (R() < .5) p.gesture('wave_2', { mask:'armR', fade:.25 }); }); });
  }
  end() { this.over = true; this.visit?.abort(); this.gait(false); for (const p of this.m) if (p.co === this) { p.co = null; p.held_ = p.join = false; if (p.own === 'co') { p.own = null; p.brain = null; p.state = 'walk'; p.edge = null; p.act(null); } } this.conv = null; }
  /** they leave the world together or not at all */
  leave(p) { if (this.going) return true; for (const q of this.m) if (q !== p && (q.d2 < 88*88 || q.keep || q.brain || q.shown && q.d2 < 130*130)) return false; return this.going = true; }
  /** how others see them */
  name(en) { const f = this.m.every(p => p.sex === 'f'); return en ? this.D.en : half(this.D.he, f); }
}

export class Companies {
  constructor(g) { this.g = g; this.L = []; this.ms = 0; this.slip = 90; this.stats = { made:0, on:0, parted:0, lost:0 }; g.companies = this; }
  get T() { return this.g.people.time; }
  say(p, kind, to) { return this.g.life?.say(p, kind, 0, to) || 0; }
  /** the strip one can walk on beside the line of a pavement, s metres along E, seen from the offset c: up to a wall, a step, the kerb, the top of a low wall; [from, to].
      Felt once for every metre and a half and then remembered: pavements do not move. */
  strip(E, s, c, y) {
    const i = Math.max(0, s/1.5|0), q = Math.round(clamp(c, -1.5, 1.5)*2), M = E.strip ||= new Map(), key = i*8+q+4; let W = M.get(key); if (W) return W;
    const F = this.g.phys, t = Math.min(E.len, i*1.5+.75), X = E.x+E.dx*t+E.nx*q/2, Z = E.z+E.dz*t+E.nz*q/2, me = this.g.player.pos; if (dist2(X, Z, me.x, me.z) > 48*48) return WIDE; /* walls far away are not there yet */ const y0 = F.floor(X, Z, (y ?? this.g.city.T(X, Z)+.14)+1.1, 2.4); if (y0 === null) return WIDE; W = [0, 0];
    for (let k = 0; k < 2; k++) { const a = k ? 1 : -1; let L = Math.min(1.9, F.cast(X, y0+.34, Z, E.nx*a, 0, E.nz*a, 1.9)-.04), h = y0; for (let o = .3; o <= L; o += .3) { const f = F.floor(X+E.nx*a*o, Z+E.nz*a*o, h+.9, 2.2); if (f === null || Math.abs(f-h) > .11) { L = o-.3; break; } h = f; } W[k] = q/2+a*Math.max(0, L); } M.set(key, W); return W;
  }
  /** the same for somebody who walks alone */
  fit(E, s, o, y) { const W = this.strip(E, s+.9, clamp(o, -1, 1)*.5, y); return W[1]-W[0] < .5 ? (W[0]+W[1])/2 : clamp(o, W[0]+.24, W[1]-.24); }
  /** half of those who walk want to go somewhere */
  plan(C) { if (WAYS[C.way].load || R() > PLANNED || this.g.rally?.on && R() < .7) return; const k = plan(this, C, counts); if (k) C.head(k); }
  after(p, C) { this.talk?.after(p, C); }
  /** how often a new arrival on foot is a company, so that SHARE of all people on foot are not alone (a company brings 2.2 of them) */
  share() { const h = this.g.sky.hours, d = this.g.life?.day ?? 4, f = Math.min(.92, h < 5 ? .5 : (h < 9.5 ? SHARE.morning : h < 17.5 ? SHARE.day : SHARE.evening)+(d > 3 ? SHARE.weekend : 0)); return f/(f+2.2*(1-f)); }
  make(m, tie, o) { const C = new Company(this, m, tie || this.guess(m), o); this.L.push(C); this.stats.made++; this.bind(C); return C; }
  /** the minds know who belongs to whom */
  bind(C) { this.g.minds?.join?.(C); }
  fits(D, m) { if (!m.every((p, i) => { const a = D.sex?.[i], b = D.age?.[i], f = m[0].sex, s = p.sex; return (!a || (a === '=' ? s === f : a === 'x' ? !i || s !== f : a === s)) && (!b || (b === 'old') === old(p.av)); })) return false; return D.n.includes(m.length) && (D.age || m.every(p => old(p.av) === old(m[0].av)) || D.is === 'work'); }
  /** what they could be to each other, by how they look */
  guess(m) { let n = 0; const L = []; for (const k in TIES) { const D = TIES[k]; if (!D.w || k === 'running') continue; const w = this.fits(D, m) ? D.w : D.sex?.[1] === 'x' && this.fits({ ...D, sex:['=', '='] }, m) ? D.w*SAME : 0; if (w) { L.push([k, w]); n += w; } } n *= R(); for (const q of L) if ((n -= q[1]) <= 0) return q[0]; return 'friends'; }
  /** a tie that this first person can have, and the others who fit */
  cast(av) {
    const P = this.g.people, B = P.B.ready, sport = /^sports/.test(av.id); if (PLAIN.test(av.id)) return null; let n = 0; const L = []; for (const k in TIES) { const D = TIES[k], a = D.sex?.[0], b = D.age?.[0]; if (!D.w || sport !== (k === 'running') || D.hours && (this.g.sky.hours < D.hours[0] || this.g.sky.hours > D.hours[1]) || a && a !== '=' && a !== 'x' && a !== av.sex || b && (b === 'old') !== old(av)) continue; L.push([k, D.w]); n += D.w; } if (!L.length) return null; n *= R(); let t = L[0][0]; for (const q of L) if ((n -= q[1]) <= 0) { t = q[0]; break; }
    const D = TIES[t], c = one(D.n), m = [av], alike = D.sex?.[1] === 'x' && t !== 'sibs' && R() < SAME; for (let i = 1; i < c; i++) { const s = alike ? '=' : D.sex?.[i], a = D.age?.[i], sx = s === '=' ? av.sex : s === 'x' ? (av.sex === 'f' ? 'm' : 'f') : s, same = D.is === 'work' ? null : old(av); let q = null; for (let k = 0; k < 26 && !q; k++) { const o = P.pick(); if (!o || PLAIN.test(o.id) || sx && o.sex !== sx || (a ? (a === 'old') !== old(o) : same !== null && old(o) !== same) || t === 'running' && !/young/.test(o.tags.join())) continue; if (m.some(x => x.id === o.id) && k < 20) continue; q = o; } if (!q) return null; m.push(q); } return [t, m];
  }
  /** people who stand in a circle and talk */
  circle(gr, x, z, a0) { gr.t = 1e9; const C = this.make([...gr.m], null, { state:'stand', at:[x, z] }); C.a0 = a0; C.next = this.T+50+R()*170; return C; }
  /** people.js wants somebody on foot at position s of a stretch: a whole company comes, or null */
  walkers(av, E, s) { const Q = this.cast(av); if (!Q) return null; const P = this.g.people, [t, A] = Q, m = A.map(a => { const p = P.add(a, { edge:E }); p.inco = 1; this.g.way?.(p); return p; }), C = this.make(m, t, { goal:this.goal(m[0], Math.atan2(E.dx, E.dz)) }); if (WAYS[C.way].clip) for (const p of m) if (p.wear.some(q => q.way && q[1] !== 'back')) { this.g.way(p, 'plain'); p.walk0 = null; C.gait(); } m.forEach((p, i) => { const [f, o] = C.slot(i), q = clamp(s+f, .05, E.len-.05); p.x = E.x+E.dx*q+E.nx*(C.side+o); p.z = E.z+E.dz*q+E.nz*(C.side+o); p.yaw = Math.atan2(E.dx, E.dz); p.cs = q; p.v = C.v0; if (i) p.arms = null; }); C.v = C.v0; C.ref = s; this.plan(C); return C; }
  /** in the crowd of the rally: two who stand side by side near the player know each other and talk in the breaks */
  mob() {
    const M = this.g.rally?.on && this.g.rally.crowd, T = this.T; if (!M || this.g.player.car || this.L.some(C => C.state === 'crowd')) return; const L = M.full, ok = p => p.state === 'crowd' && !p.co && !p.scene && !(p.crole > .5) && /* hands free: no sign, no flag */ p.side < 2 && p.v < .1 && p.say < T && !(p.busy > T) && M.st[p.crowd] === 0 && !M.fig[p.crowd] && !this.g.present?.holds(p); let A = null, B = null, bd = 1.35*1.35;
    for (const p of L) { if (!ok(p)) continue; for (const q of L) { if (q.id <= p.id || q.side !== p.side || !ok(q)) continue; const d = dist2(p.x, p.z, q.x, q.z); if (d < bd) { bd = d; A = p; B = q; } } } if (!A) return; let t = 'friends'; for (let k = 0; k < 6; k++) { t = this.guess([A, B]); if (!/tourists|boss|date|carer/.test(t)) break; t = 'friends'; } this.make([A, B], t, { state:'crowd' });
  }
  /** where somebody is going: a point a few streets away, roughly in the direction he already has */
  goal(p, yaw = p.yaw) { const G = this.g.graph; for (let k = 0; k < 6; k++) { const a = yaw+(R()-.5)*1.7, d = 160+R()*330, x = p.x+Math.sin(a)*d, z = p.z+Math.cos(a)*d, L = G.pcell.get(G.key(x, z)); if (L?.length) { const n = G.pn[one(L)]; if (n.e.length) return { x:n.x, z:n.z }; } } return { x:p.x+Math.sin(yaw)*300, z:p.z+Math.cos(yaw)*300 }; }
  /** the stretch somebody stands on, in the direction of his goal */
  facing(p, G) { const E = p.edge; if (!E || !G || E.t || (G.x-p.x)*E.dx+(G.z-p.z)*E.dz >= 0) return E; const e = this.g.graph.pn[E.b].e.find(e => e.to === E.a && !e.t); return e ? this.g.people.edge(E.b, E.a, e) : E; }
  /** how good a next stretch is for whoever has somewhere to go; called by people.next */
  /** the way on foot to a point for many (visit.js) */
  flow(x, z, r, off) { return flow(this.g, x, z, r, off); }
  bias(p, E, F, N, to) { const o = p.co || p, G = o.goal ||= this.goal(p, Math.atan2(E.dx, E.dz)); if (G.flow) return G.flow.N.get(E.b) === F.b ? 3 : 0; const d = Math.hypot(N.x-G.x, N.z-G.z); if (d < 28 && !o.visit && !G.on) { o.goal = null; return 0; } const V = o.seen ||= []; if (V[V.length-1] !== E.b) { V.push(E.b); if (V.length > 9) V.shift(); } return (d-Math.hypot(to.x-G.x, to.z-G.z))/Math.max(9, F.len)*1.6-(V.includes(F.b) ? 1.4 : 0); }
  update(dt) {
    if (!(dt > 0)) return; const t0 = performance.now(), L = this.L; for (let i = L.length-1; i >= 0; i--) { const C = L[i]; if (C.over) { L.splice(i, 1); continue; } if ((C.tc -= dt) <= 0) { C.tc = .18+R()*.05; C.check(); if (C.over) { L.splice(i, 1); continue; } } C.move(dt); } if ((this.slip -= dt) < 0) this.slips(); if ((this.mt = (this.mt || 0)-dt) < 0) { this.mt = 2.4; this.mob(); } this.ms = this.ms*.97+(performance.now()-t0)*.03;
  }
  /** now and then something falls out of a pocket, where the player can see it */
  slips() { this.slip = 60+R()*90; const L = this.L.filter(C => C.state === 'walk' && !C.over && !C.out && !C.visit && !C.lost && C.near > 6 && C.near < 150 && C.m.every(p => p.state === 'walk' && !p.join && !p.edge?.t)); if (!L.length || this.g.player.car) return; const C = L[R()*L.length|0], p = C.m[R()*C.m.length|0]; Lost.drop(C, p, p.x-Math.sin(p.yaw)*.35, p.y, p.z-Math.cos(p.yaw)*.35); }
}
