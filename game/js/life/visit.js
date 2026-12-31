// Where people go together and what they do there: a free table, a bench, a shop, the bus stop. The wish comes out of a conversation ("let's sit down") or is the plan of a company on foot.
// Rows: PLACES and PLANS in data/company.js. C.visit belongs to a company (company.js); this file finds the place and moves the bodies. Explained in docs/MINDS.md
import { PLACES, PLANS } from '../../data/company.js';
import { Dining } from '../world/dining.js';
import { GR } from '../phys/world.js';
import { clamp, dampAngle, dist2 } from '../core/util.js';
const R = Math.random, wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), one = L => L[R()*L.length|0], ease = u => u*u*(3-2*u), KIND = {}, EAT = /^(cafe|bar|food)$/, SIT = 1.35;
for (const k in PLACES) KIND[k] = new Set(PLACES[k][0].split(' ').filter(Boolean));
/** beside a chair (to the left, ahead) and in front of a bench: from there one sits down */
const SIDE = [[.62, -.08], [-.62, -.08], [0, -.72], [.55, -.6], [-.55, -.6]], FRONT = [[0, .6], [.12, .8]];

/** the nearest place of a kind with room for n people, rather ahead than behind; null = there is none within r metres. { kind, x, z, tb | bench | stop | unit } */
export function find(K, p, kind, n = 2, r = 150) {
  const g = K.g, P = g.people, T = P.time, h = g.sky.hours, S = KIND[kind]; let b = null, bs = 1e9; if (!S) return null; const put = (G, d) => { const s = d*(1+Math.abs(wrap(Math.atan2(G.x-p.x, G.z-p.z)-p.yaw))*.25)+R()*12; if (d > 7 && s < bs) { bs = s; b = G; } };
  if (EAT.test(kind) && P.guests < P.guestCap*1.15) g.dining?.near(p.x, p.z, r, (t, d2) => { if (S.has(t.kind) && t.seats.length >= n && !(t.shut > T) && !(t.held > T) && Dining.busy(t.kind, h) > .04 && !(g.sky.rain > .4) && !t.seats.some(s => s.occ > 0)) put({ kind, x:t.x, z:t.z, tb:t }, Math.sqrt(d2)); });
  if (kind === 'bench' && n < 3) for (const q of P.benches) { const d = Math.hypot(q.x-p.x, q.z-p.z); if (d < r && !q.occ && !(q.held > T)) put({ kind, x:q.x, z:q.z, bench:q }, d); } if (kind === 'bus') for (const q of P.stops) { const d = Math.hypot(q.x-p.x, q.z-p.z); if (d < r*1.6 && (q.occ || 0) < 3) put({ kind, x:q.x+Math.sin(q.yaw)*1.3, z:q.z+Math.cos(q.yaw)*1.3, stop:q }, d); }
  if (!b && S.size) g.life?.find.units(p.x, p.z, Math.min(r, 110), t => { const q = t.o; if (q.u && S.has(q.u.kind)) put({ kind, x:q.x+q.nx*1.5, z:q.z+q.nz*1.5, unit:q }, Math.hypot(q.x-p.x, q.z-p.z)); }); return b;
}
/** the way on foot to a point: for every corner within r metres the next one towards it, a crossing counts eight metres more; null = no pavement near it */
export function flow(g, x, z, r = 260, off = 9) {
  const G = g.graph, P = G.pn; let u = -1, v = -1, bd = off*off, su = 0, sv = 0; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const n of G.pcell.get(G.key(x+i*32, z+j*32)) || []) for (const e of P[n].e) { if (e.t) continue; const A = P[n], B = P[e.to], dx = B.x-A.x, dz = B.z-A.z, l = Math.hypot(dx, dz) || .1, s = clamp(((x-A.x)*dx+(z-A.z)*dz)/l, 0, l), d = dist2(A.x+dx/l*s, A.z+dz/l*s, x, z); if (d < bd) { bd = d; u = n; v = e.to; su = s; sv = l-s; } }
  if (u < 0) return null; const D = new Map([[u, su], [v, sv]]), N = new Map([[u, v], [v, u]]), Q = [u, v], had = new Set(); while (Q.length) { let k = 0; for (let i = 1; i < Q.length; i++) if (D.get(Q[i]) < D.get(Q[k])) k = i; const n = Q.splice(k, 1)[0], dn = D.get(n); if (had.has(n)) continue; had.add(n); if (dn > r) break; for (const e of P[n].e) { const m = e.to, c = dn+Math.sqrt(dist2(P[n].x, P[n].z, P[m].x, P[m].z))+(e.t ? 8 : 0); if (c < (D.get(m) ?? 1e9)) { D.set(m, c); N.set(m, n); Q.push(m); } } }
  return { D, N, u, v, su, sv };
}
/** how far it is from here on this stretch: [straight on, turning round] */
export function ways(W, E, s) { if (E.a === W.u && E.b === W.v || E.a === W.v && E.b === W.u) { const t = E.a === W.u ? W.su : W.sv; return t > s-2 ? [Math.max(0, t-s), 1e9] : [1e9, s-t]; } return [E.len-s+(W.D.get(E.b) ?? 1e9), s+(W.D.get(E.a) ?? 1e9)+6]; }
/** what a company on foot has in mind, by who they are and the hour; null = they just walk */
export function plan(K, C, counts) { const h = K.g.sky.hours, L = []; let n = 0; for (const q of PLANS) { const [a, b] = q[2]; if (!counts(C.tie, q[1]) || (a < b ? h < a || h > b : h < a && h > b)) continue; L.push(q); n += q[3]; } n *= R(); for (const q of L) if ((n -= q[3]) <= 0) return q[0]; return null; }

export class Visit {
  /** o.who = one who goes in alone (the others wait), o.s = seconds in front of it */
  constructor(C, G, o = {}) { this.C = C; this.G = G; this.o = o; this.k = 'way'; this.t = C.T; const d = Math.hypot(G.x-C.m[0].x, G.z-C.m[0].z); this.end = C.T+45+d*2.4; this.r2 = (G.verb ? 3.4 : G.unit ? 5 : G.stop ? 6 : 10)**2; if (G.verb) this.end = C.T+14; if (G.tb) G.tb.held = this.end+30; if (G.bench) G.bench.held = this.end+30; this.step_ = (p, dt) => this.step(p, dt); }
  get L() { return this.C.K.g; }
  /** nothing between him and the place */
  sees(p) { const G = this.G, dx = G.x-p.x, dz = G.z-p.z, D = Math.hypot(dx, dz); return D < 2.5 || this.L.phys.cast(p.x, (p.y ?? 0)+1.1, p.z, dx/D, 0, dz/D, D-1.2, GR.ray) > D-1.3; }
  // ------------------------------------------------------------------ five times a second; true = the company has nothing to decide now
  check(T) {
    const C = this.C, m = C.m, G = this.G; switch (this.k) {
      case 'way': { if (T > this.end || G.tb?.seats.some(s => s.occ > 0) || G.bench?.occ) { this.drop(); return false; } let ok = false; for (const p of m) { if (C.busy(p) || p.join || p.state !== 'walk') return false; const d = dist2(p.x, p.z, G.x, G.z); if (d < this.r2 && (d < 5 || !p.edge?.t && this.sees(p))) ok = true; } if (ok) this.arrive(T); return this.k !== 'way'; }
      case 'sit': case 'up': for (const p of m) if (p.vs && p.vs.k !== 3 && p.brain !== this.step_) { this.abort(); return false; } if (m.every(p => !p.vs || p.vs.k === 3)) this.k === 'sit' ? this.settle(T) : this.off(); return true;
      case 'in': { let all = true; for (const p of m) { if (!p.vs) { all = false; continue; } if (p.brain !== this.step_) { this.abort(); return false; } if (p.vs.k !== 6) all = false; } if (all && !this.gone) this.gone = T+(R() < .55 ? 1.2 : 1e9); if (this.gone < T) C.going = true; if (!m.some(p => p.vs)) { this.drop(); C.goal = C.K.goal(m[0]); } return m.every(p => p.vs); }
      case 'front': if (T > this.t && !m.some(p => p.vs)) this.drop(); return false; }
    return false;
  }
  arrive(T) {
    const C = this.C, G = this.G, m = C.m; if (G.tb || G.bench) { this.k = 'sit'; this.seats(); return; } if (G.stop) { this.drop(); C.round(G.x, G.z, 60+R()*100); return; }
    if (G.verb) { const p = this.o.who && m.includes(this.o.who) ? this.o.who : m[0]; this.k = 'front'; this.t = T+6; C.eye = { x:G.eye.x, z:G.eye.z, t:T+6 }; C.stand(6); if (G.walk) { const dx = G.x-p.x, dz = G.z-p.z, d = Math.hypot(dx, dz) || 1, w = Math.max(0, d-.45)/d; this.take(p); p.vs = { k:10, t:0, x:p.x+dx*w, z:p.z+dz*w }; if (d > 2.6) m.forEach((q, i) => { if (q === p || C.busy(q)) return; const e = i%2 ? .55 : -.55; this.take(q); q.vs = { k:11, t:-.3-R()*.5, x:p.x+dx/d*(d-1.5)+dz/d*e, z:p.z+dz/d*(d-1.5)-dx/d*e }; }); /* the others come along and look over his shoulder */ return; } this.L.after(.7, () => { if (!p.gone && !p.rag && p.alive && !G.t.gone && dist2(p.x, p.z, G.t.x, G.t.z) < 16) this.L.life?.act(p, G.verb, G.t); }); return; }
    const w = this.o.who, s = this.o.s || 5+R()*7; this.t = T+s; C.eye = { x:G.unit.x, z:G.unit.z, t:T+s }; if (!w && G.kind === 'shop' && R() < .5) { this.k = 'front'; C.stand(s); return; } // they look at the window and go on
    this.k = w || m.length > 2 || R() < .5 ? 'front' : 'in'; const L = this.k === 'in' ? m : [w && m.includes(w) ? w : one(m)]; if (this.k === 'front') { this.t = T+4; C.stand(3); } L.forEach((p, i) => this.enter(p, i*.9+.2));
  }
  // ------------------------------------------------------------------ into a shop and out again
  enter(p, wait) { const q = this.G.unit; this.take(p); p.vs = { k:4, t:-wait, x:q.x+q.nx*.55, z:q.z+q.nz*.55, s:this.k === 'in' ? 14+R()*16 : 7+R()*8 }; }
  take(p) { if (p.spot) { p.spot.occ--; p.spot = null; } p.state = 'watch'; p.until = 1e9; p.held_ = false; p.join = false; p.own = 'co'; p.brain = this.step_; p.group = null; p.v = 0; if (p.arms) { p.hold(null); p.arms = null; } }
  give(p) { p.brain = null; p.own = null; p.vs = null; p.inside = p.inCar = false; p.until = 0; if (p.state === 'watch' || p.state === 'sit') { p.state = 'walk'; p.act(null, { fade:.3 }); } }
  // ------------------------------------------------------------------ chairs and benches
  /** who sits where, and from which side he comes */
  seats() {
    const C = this.C, G = this.G, m = C.m, S = this.L.scenes?.stage, L = G.tb ? G.tb.seats.slice(0, m.length).map(s => ({ o:s, x:s.x+Math.sin(s.yaw)*.03, z:s.z+Math.cos(s.yaw)*.03, y:s.y+s.h-.55, yaw:s.yaw, f:.2, pose:s.h > .6 || R() < .35 ? 'sit_chair' : 'sit_table' })) : m.map((p, i) => { const b = G.bench, a = m.length > 1 ? (i ? -.42 : .42) : 0; return { o:b, x:b.x+Math.cos(b.yaw)*a+Math.sin(b.yaw)*.02, z:b.z-Math.sin(b.yaw)*a+Math.cos(b.yaw)*.02, y:b.y-.08, yaw:b.yaw, f:.4, pose:'sit_chair' }; });
    if (G.tb) for (const s of L) s.o.occ = 1; else G.bench.occ = m.length; const left = [...L]; for (const p of m) { let b = 0; left.forEach((s, i) => { if (dist2(s.x, s.z, p.x, p.z) < dist2(left[b].x, left[b].z, p.x, p.z)) b = i; }); const s = left.splice(b, 1)[0], [x, z] = this.side(s, S); this.take(p); p.vs = { k:0, t:0, s, x, z, fx:s.x+Math.sin(s.yaw)*s.f, fz:s.z+Math.cos(s.yaw)*s.f }; }
  }
  side(s, S) { const f = Math.sin(s.yaw), c = Math.cos(s.yaw); let q = null; for (const [a, b] of s.f > .3 ? FRONT : SIDE) { const x = s.x+c*a+f*b, z = s.z-f*a+c*b; q ||= [x, z]; if (!S || S.free(x, z, .24)) return [x, z]; } return q; }
  /** everybody sits: now they are guests like all others */
  settle(T) { const C = this.C, G = this.G, gr = { m:[...C.m], t:1e9, k:0, tb:G.tb || null }; for (const p of C.m) { p.vs = null; p.group = gr; p.until = 0; } C.state = 'sit'; C.tb = G.tb || null; C.bench = !!G.bench; C.rest = T+110+R()*260; if (G.tb) G.tb.held = 0; C.K.stats.sat = (C.K.stats.sat || 0)+1; C.visit = null; C.plan = null; C.goal = null; }
  /** they get up, one a little after the other */
  static rise(C) { const V = new Visit(C, { x:C.m[0].x, z:C.m[0].z, kind:'up' }), S = C.K.g.scenes?.stage; V.k = 'up'; C.visit = V; C.m.forEach((p, i) => { const s = { x:p.x, z:p.z, y:p.y, yaw:p.yaw, f:C.tb ? .2 : .4 }, [x, z] = V.side(s, S); V.take(p); p.state = 'sit'; p.vs = { k:7, t:-.2-i*(.5+R()*.6), s, x, z, fx:s.x+Math.sin(s.yaw)*s.f, fz:s.z+Math.cos(s.yaw)*s.f }; }); }
  /** all stand: on they go */
  off() { const C = this.C; for (const p of C.m) this.give(p); C.visit = null; C.walkOn(); if (C.want) { const w = C.want; C.want = null; C.head(...w); } }
  // ------------------------------------------------------------------ the body of one of them, every frame
  step(p, dt) {
    const v = p.vs, C = this.C, s = v?.s; if (!v) { this.give(p); return; } v.t += dt; const A = this.L.people;
    switch (v.k) {
      case 0: if (C.to(p, v.x, v.z, dt, () => {}) && v.t < 9) return; v.k = 1; v.t = 0; v.ax = p.x; v.az = p.z; v.d = clamp(Math.hypot(v.fx-p.x, v.fz-p.z)/1.05, .3, 1.6); p.joinT = 0; return;
      case 1: { const u = Math.min(1, v.t/v.d); p.x = v.ax+(v.fx-v.ax)*u; p.z = v.az+(v.fz-v.az)*u; p.yaw = dampAngle(p.yaw, s.yaw, 9, dt); p.v = u < 1 ? .55 : 0; if (u < 1) return; v.k = 2; v.t = 0; v.y0 = p.y ?? s.y; p.yaw = s.yaw; p.state = 'sit'; p.spot = s.o; p.act(A.lib.get('sit_down', p.sex) ? 'sit_down' : s.pose, { once:true, next:s.pose, fade:.16 }); return; }
      case 2: { const u = ease(clamp((v.t-.2)/.75, 0, 1)); p.v = 0; p.x = v.fx+(s.x-v.fx)*u; p.z = v.fz+(s.z-v.fz)*u; p.y = v.y0+(s.y-v.y0)*u; p.yaw = s.yaw; if (v.t < SIT) return; v.k = 3; p.x = s.x; p.z = s.z; p.y = s.y; p.act(s.pose, { fade:.3 }); p.brain = null; p.own = null; return; }
      case 4: if (v.t < 0) { p.v = 0; p.yaw = dampAngle(p.yaw, Math.atan2(v.x-p.x, v.z-p.z), 6, dt); return; } if (C.to(p, v.x, v.z, dt, () => {}) && v.t < 12) return; v.k = 5; v.t = 0; p.v = 0; p.joinT = 0; p.act(A.lib.get('door_open', p.sex) ? 'door_open' : null, { once:true, fade:.2 }); return;
      case 5: p.v = 0; p.yaw = dampAngle(p.yaw, Math.atan2(this.G.unit.x-p.x, this.G.unit.z-p.z), 9, dt); if (v.t < .75) return; v.k = 6; v.t = 0; p.act(null); p.inside = p.inCar = true; return;
      case 6: p.v = 0; if (v.t < v.s || C.going) return; { const L = PLACES[this.G.kind]?.[2], n = L && one(L.split(' ')), q = this.G.unit; if (n && R() < .8 && !p.wear.some(w => w[1] === 'handR')) p.wear.push([n, 'handR', null, null]); p.yaw = Math.atan2(q.nx, q.nz); this.give(p); C.again(p); } return;
      case 7: if (v.t < 0) { p.v = 0; return; } p.act('stand_up', { once:true, next:'loco', fade:.15 }); v.k = 8; v.t = 0; p.hold(null); p.arms = null; v.y1 = this.L.city.T(v.fx, v.fz)+.14; return;
      case 8: { const u = ease(clamp((v.t-.32)/.73, 0, 1)); p.x = s.x+(v.fx-s.x)*u; p.z = s.z+(v.fz-s.z)*u; p.y = s.y+(v.y1-s.y)*u; if (v.t < SIT) return; v.k = 9; v.t = 0; p.state = 'watch'; p.act(null, { fade:.2 }); v.d = clamp(Math.hypot(v.x-p.x, v.z-p.z)/1.1, .25, 1.4); return; }
      case 9: { const u = Math.min(1, v.t/v.d); p.x = v.fx+(v.x-v.fx)*u; p.z = v.fz+(v.z-v.fz)*u; p.v = .55; p.yaw = dampAngle(p.yaw, Math.atan2(v.x-v.fx, v.z-v.fz), 7, dt); if (u < 1) return; p.v = 0; v.k = 3; return; }
      case 10: if (C.to(p, v.x, v.z, dt, () => {}) && v.t < 8) return; p.joinT = 0; this.give(p); p.state = 'watch'; p.held_ = true; p.until = C.T+4; p.v = 0; this.G.done?.(p); return;
      case 11: if (v.t < 0) { p.v = 0; return; } if (C.to(p, v.x, v.z, dt, () => {}) && v.t < 8) return; p.joinT = 0; this.give(p); p.state = 'watch'; p.held_ = true; p.until = C.T+4; p.v = 0; p.face = [this.G.x, this.G.z]; return;
      case 3: p.v = 0;
    }
  }
  // ------------------------------------------------------------------ when nothing comes of it
  /** the place is given back and the company walks on */
  drop() { const C = this.C, G = this.G; if (G.tb) G.tb.held = 0; if (G.bench) G.bench.held = 0; if (C.visit === this) C.visit = null; if (C.goal === G) C.goal = null; C.plan = null; }
  /** a fright, a fall, a fight: whoever was on the way to his chair stands again */
  abort() { const C = this.C, k = this.k; this.drop(); for (const p of C.m) { const v = p.vs; if (!v) continue; if (v.k < 3 && v.s?.o) { if (p.spot === v.s.o) p.spot = null; v.s.o.occ = Math.max(0, (v.s.o.occ || 1)-1); } if (p.brain === this.step_) this.give(p); else p.vs = null; p.inside = p.inCar = false; if (p.state === 'walk') p.edge = null; } if (k === 'way' || k === 'front') return; C.state = 'walk'; if (!C.over && !C.m.some(p => p.state === 'flee')) C.walkOn(); }
}
