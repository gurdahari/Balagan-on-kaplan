// Habits of the street: people sit down on the kerb or on a low wall, lean on a car, tie a shoe, climb over a fence instead of going round it, step over the sleeping dog, hold the rail, pull the suitcase up the kerb. Rows and how often: data/habits.js.
// A habit takes somebody who walks (p.brain, p.own = 'life'), brings him to the place, plays the motions there and gives him back to his way. The places are measured from the colliders. Whoever is hit, frightened or called is free at once.
import { HABITS, ABLE, BODY } from '../../data/habits.js';
import { measure, plan, Way } from './over.js';
import { facts } from './ways.js';
import { WAYS } from '../../data/company.js';
import { Puddles } from './puddles.js';
import { THREE } from '../render/shared.js';
import { groups, G } from '../phys/world.js';
import { clamp, damp, dampAngle, wrap, smooth, hash, dist2 } from '../core/util.js';
const words = s => (s || '').split(' ').filter(Boolean), R = Math.random, one = L => L[R()*L.length|0], { sin, cos, atan2, abs, hypot, max, min, PI } = Math, SOLID = groups(0xffff, G.STATIC|G.THIN|G.CAR);
/** 'a|b:3-9 c' -> [{ c:[a, b], a:3, b:9 }, { c:[c] }] */
const motions = s => words(s).map(m => { const [c, t] = m.split(':'), [a, b] = (t || '').split('-').map(Number); return { c:c.split('|'), a, b }; });
export const ROWS = Object.entries(HABITS).map(([id, o]) => ({ id, ...o, need:words(o.need), say:o.say ? [o.say.split(':')[0], +o.say.split(':')[1]] : null, steps:motions(o.do), hands:words(o.hands).map(h => { const [n, w] = h.split(':'); return [n, +w]; }) })), AT = {}; for (const r of ROWS) (AT[r.at] ||= []).push(r);
const DICE = ROWS.filter(r => r.w > 0 && !r.on), PASSING = ROWS.filter(r => r.on), NOSEAT = words('bikerack bikeshare ebike escooters moto motopark greenbin recycling cage bin news board atm cooler cabinet fountain hydrant shelter'), NO = new Set(), KINDS = BODY.map(([k, w]) => [k, words(w)]), LEAN = /^(sedan|hatch|suv|ev|taxi|van|pickup)$/, OVER = /^(step_over|vault|vault_both|climb_over|climb_over_2)$/, REST = 'rest', Q = new THREE.Quaternion(), TURN = new THREE.Euler(), CLOTH = [[.60,.42,.16],[.16,.30,.28],[.42,.15,.13],[.34,.36,.40],[.58,.51,.41],[.17,.21,.38]];
/** how well a row fits somebody: 0 = never */
const fit = (r, F) => { if (r.need.length && !r.need.some(k => F.has(k))) return 0; let v = 1; for (const k in r.x) if (F.has(k)) v *= r.x[k]; return v; };
const draw = L => { let s = 0; for (const q of L) s += q[1]; let t = R()*s; for (const q of L) if ((t -= q[1]) <= 0) return q[0]; return null; };

export class Habits {
  constructor(g) { this.g = g; this.run = []; this.i = 0; this.on = true; this.T = 0; this.rate = 1; this.count = {}; this.dogs = []; this.dogT = 1; this.o = {}; this.spots = new Map(); this.seen = new Set(); this.todo = []; this.edge = null; this.es = 0; this.rests = []; this.small = []; this.boost = 1; this.wet = new Puddles(g); }
  /** what is true of him, as words for the rows; kept for some seconds */
  who(p) { if (p.hF && p.hFT > this.T) return p.hF; p.hFT = this.T+9+R()*4; const F = p.hF = facts(this.g, p); if (p.gait) F.add(p.gait); if (p.limp) F.add('limp'); return F; }
  /** what his body can do: a row of ABLE */
  able(p) { const F = this.who(p); for (const [k, w] of KINDS) if (w.some(x => F.has(x))) return ABLE[k]; return ABLE.plain; }
  free(p) { return !p.own && !p.brain && !p.duty && !p.keep && !p.mission && !p.home && !p.join && !p.rag && !p.foe && !p.leap && !p.job && !p.lead && !p.inside && p.crowd === undefined && p.edge && p.y !== undefined && !(p.busy > this.g.people.time) && !(p.f && (p.f.busy || p.f.tense > 0)) && !p.co?.visit && !p.co?.care; }
  clip(p, n) { return this.g.people.lib.get(n, p.sex); }
  floor(x, z, y) { return this.g.phys.floor(x, z, y+.9, 2.4); }
  clear(x, y, z, X, Z, h = .45) { const dx = X-x, dz = Z-z, d = hypot(dx, dz); return d < .05 || this.g.phys.cast(x, y+h, z, dx/d, 0, dz/d, d+.2, SOLID) === Infinity; }
  /** does somebody stand or sit there already */
  taken(x, z, r, p) { for (const h of this.run) if (h.p !== p && h.x !== undefined && !(p.co && h.p.co === p.co) && dist2(h.x, h.z, x, z) < r*r) return true; for (const q of this.g.people.near) if (q !== p && q.v < .2 && dist2(q.x, q.z, x, z) < r*r && !(p.co && q.co === p.co)) return true; return dist2(this.g.player.pos.x, this.g.player.pos.z, x, z) < 1; }
  update(dt) {
    this.carry(); if (!(dt > 0) || !this.on) return; this.T += dt; const L = this.g.people.near, cap = this.g.R.q.detail < .7 ? 5 : 10; this.boost = this.rate*clamp(1+(min(cap, 1.6+L.length*.12)-this.run.length-this.rests.length*.5)*1.3, .3, 8); this.wet.update(dt); for (let i = this.small.length-1; i >= 0; i--) { const q = this.small[i], p = q.p; if ((q.t -= dt) > 0 && !p.gone && !p.rag && p.arms === q.c && p.state === 'walk') continue; if (p.arms === q.c && !p.gone) p.hold(null); this.small.splice(i, 1); }
    for (let n = min(4, L.length); n--;) { const p = L[this.i = (this.i+1)%L.length], el = min(2, this.T-(p.hT ?? this.T)); p.hT = this.T; if (p.d2 > 46*46 || !this.free(p)) continue; if (p.state === 'walk') this.look(p, el, cap); else if (p.state === 'flee' && !p.co && !p.edge.t) this.beside(p, p.edge, NO); }
    for (const e of [...this.rests]) if (e.p.gone || e.p.rag) this.raise(e); else if (e.p.state !== 'sit') this.raise(e, 0); for (let i = this.run.length-1; i >= 0; i--) { const h = this.run[i], p = h.p; if (h.wait) { if (p.go || p.state !== 'walk' || p.brain || p.pose !== h.c || p.nxE !== h.E || p.gone) { if (p.pose === h.c) p.act(null, { fade:.3 }); this.run.splice(i, 1); } } else if (p.brain !== h.b || p.gone || p.rag) this.lost(h); }
    if ((this.dogT -= dt) <= 0) { this.dogT = 2.5; this.strays(); if (!this.edge) this.nextEdge(); } this.scan();
  }
  // ------------------------------------------------------------------ low walls and fences beside the ways, looked for once, one place a frame
  /** the nearest stretch of pavement that was not looked at yet */
  nextEdge() { const g = this.g, N = g.graph, P = g.player.pos; let b = null, bd = 50*50; if (g.player.indoors) return; for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) for (const n of N.pcell.get(N.key(P.x+i*32, P.z+j*32)) || []) { const d = dist2(N.pn[n].x, N.pn[n].z, P.x, P.z); if (d < bd) for (const e of N.pn[n].e) if (!e.t && !this.seen.has(n < e.to ? n*16384+e.to : e.to*16384+n)) { bd = d; b = [n, e]; break; } } if (b) { const [n, e] = b; this.seen.add(n < e.to ? n*16384+e.to : e.to*16384+n); this.edge = g.people.edge(n, e.to, e); this.es = 1; } }
  scan() {
    const E = this.edge; if (!E) return; if (this.es > E.len-1) { this.edge = null; this.nextEdge(); return; } const s = this.es, g = this.g, x = E.x+E.dx*s, z = E.z+E.dz*s, y = this.floor(x, z, g.city.T(x, z)+.14); this.es += 1.7; if (y === null || abs(y-g.city.T(x, z)-.14) > .3) return;
    for (const k of [1, -1]) { const o = measure(g, x, y, z, atan2(E.nx*k, E.nz*k), 3.4, {}); if (!o || o.car) continue; const add = (at, q) => { if (NOSEAT.some(k => g.props.all(k).some(e => dist2(e.x, e.z, o.x, o.z) < 1.9*1.9))) return; const c = Math.floor(o.x/4)*8192+Math.floor(o.z/4), L = this.spots.get(c) || []; if (L.some(e => e.at === at && dist2(e.o.x, e.o.z, o.x, o.z) < 1.4)) return; L.push({ at, o, E, y, px:x, pz:z, F:atan2(E.nx*k, E.nz*k), ...q }); this.spots.set(c, L); };
      if (!o.under && !o.sheet && o.h > .60 && o.h < .98 && min(o.depth, o.rise || 9) > .28 && o.room > 1.15) { const w = g.phys, h = d => w.cast(o.x+o.fs*.15+o.fc*d, y+o.h+.3, o.z+o.fc*.15-o.fs*d, 0, -1, 0, .6, SOLID); if (abs(h(.32)-.3) < .06 && abs(h(-.32)-.3) < .06) add('seat'); }
      if (o.pass && !o.rise && abs(o.ground) < .45 && OVER.test(plan(o, ABLE.slim, 1.3))) { const X = o.x+o.fs*(o.depth+1.1), Z = o.z+o.fc*(o.depth+1.1), f = this.floor(X, Z, y+o.ground), t = f !== null && abs(f-y) < .5 && this.other(X, Z, f, E); if (t) add('wall', { to:t.E, X:t.x, Z:t.z }); } }
  }
  /** a wall or a fence some steps ahead that he has not thought about yet */
  beside(p, E, F) {
    const i = Math.floor((p.x+E.dx*2)/4), j = Math.floor((p.z+E.dz*2)/4), flee = p.state === 'flee'; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const q of this.spots.get((i+a)*8192+j+b) || []) {
      if (p.hS === q) continue; const dx = q.o.x-p.x, dz = q.o.z-p.z, f = dx*E.dx+dz*E.dz, o = dx*E.nx+dz*E.nz; if (f < (flee ? 1.5 : .3) || f > 3.4 || abs(o) > 3.6) continue; p.hS = q; const r = AT[q.at][0]; if (R() < (flee ? q.at === 'wall' ? .8 : 0 : r.c*fit(r, F)*min(2.5, this.boost)) && this.real(q) && this.start(p, r, q)) return true; } return false;
  }
  /** is it still there? stands of a demonstration and doors come and go */
  real(q) { const o = measure(this.g, q.px, q.y, q.pz, q.F, 3.4, {}); if (o && !o.car && abs(o.h-q.o.h) < .06 && dist2(o.x, o.z, q.o.x, q.o.z) < .04) return true; for (const [k, L] of this.spots) { const i = L.indexOf(q); if (i >= 0) { L.splice(i, 1); if (!L.length) this.spots.delete(k); break; } } return false; }
  /** what the way asks of somebody who walks, and what comes to his mind */
  look(p, el, cap) {
    const E = p.edge, F = this.who(p); if (p.pose || p.cart) return;
    if (p.wait > 1.2 && !p.go && p.nxE) { if (p.hW === p.nxE) return; p.hW = p.nxE; const r = R() < .8 && draw(AT.light.map(r => [r, fit(r, F)*(r.need.length ? 3 : 1)])), c = r && this.clip(p, one(r.steps[0].c)); if (!c) return; if (c.loop) { p.act(c.name, { fade:.45 }); this.run.push({ p, wait:true, c:c.name, E:p.nxE, row:r }); } else p.gesture(c.name, { mask:'upper', fade:.25 }); this.tally(r); return; }
    if (this.wet.L.length && p.v > .4) { const q = this.wet.ahead(p, E); if (q && p.hP !== q[0]) { const r = AT.puddle[0]; if (q[1] < .75) { p.hP = q[0]; if (R() < fit(r, F) && this.begin(p, r, q)) return; if (!q[0].gutter) p.side = clamp(p.side+(q[2] > 0 ? q[2]-q[0].rx-.35 : q[2]+q[0].rx+.35), -1.5, 1.5); } } }
    if (E.t) { if (p.hU !== E) { const s = (p.x-E.x)*E.dx+(p.z-E.z)*E.dz; if (E.len-s < 2.6) { p.hU = E; if (fit(AT.up[0], F)) this.begin(p, AT.up[0]); } } return; }
    for (const a of this.dogs) if (p.hD !== a && a.st === 'sleep') { const dx = a.x-p.x, dz = a.z-p.z, f = dx*E.dx+dz*E.dz, o = dx*E.nx+dz*E.nz; if (f < 1.1 || f > 3 || abs(o) > .8) continue; p.hD = a; const r = AT.dog[0]; if (abs(o) < .5 && R() < fit(r, F)*.75 && this.begin(p, r, a)) return; p.side = clamp(p.side+(o > 0 ? o-.8 : o+.8), -1.5, 1.5); }
    if ((p.hR || 0) < this.T && !p.co && fit(AT.rail[0], F)) { p.hR = this.T+1.5+R(); if (this.begin(p, AT.rail[0])) return; }
    const C = p.co, lead = !C || C.m[0] === p && this.group(C); if (p.v > .3 && this.tight(p, E)) return; if (lead && this.run.length < cap && !p.wear.some(w => /^hand/.test(w[1]) && !/phone/.test(w[0])) && this.beside(p, E, F)) return; if (p.v < .3) return; if (!C && p.d2 < 30*30 && !p.arms && !p.cart && !p.load) { let q = R(); for (const r of PASSING) if ((q -= r.w*el/3600*fit(r, F)*this.rate) < 0) { if (!p.wear.some(w => w[1] === 'handR')) this.passing(p, r); return; } }
    if (this.run.length >= cap || p.cart) return; let q = R(), hands; for (const r of DICE) if ((q -= r.w*el/3600*fit(r, F)*this.boost) < 0) { hands = p.wear.some(w => /^hand/.test(w[1]) && !/phone/.test(w[0])); if ((!C || r.duo || r.all && lead) && (r.full || !hands)) this.start(p, r); return; }
  }
  /** something small without stopping: a sip, a look at the watch, a yawn */
  passing(p, r) { const m = r.steps[0], c = one(m.c); if (!this.clip(p, c)) return; if (m.a) { p.hold(c, 'arms'); this.small.push({ p, c, t:m.a+R()*(m.b-m.a) }); } else p.gesture(c, { mask:'upper', fade:.3 }); this.tally(r); }
  /** may this company sit down somewhere together */
  group(C) { return C.state === 'walk' && !C.out && !C.visit && !C.care && !C.going && !WAYS[C.way]?.load && C.D.v < 1.5 && C.tie !== 'carer' && C.m.every(p => this.free(p) && !p.pose && !p.wear.some(w => /^hand/.test(w[1]) && !/phone/.test(w[0]))); }
  /** one person, or all of a company side by side */
  start(p, r, q) {
    const C = p.co; if (!C || !r.all) return this.begin(p, r, q); const at = this[r.at](p, r, q); if (!at) return false; const P = [at], m = C.m, gap = r.at === 'car' ? .66 : .74; for (let i = 1; i < m.length; i++) { const a = this.shift(m[i], at, r, gap*(i+1 >> 1)*(i%2 ? 1 : -1)); if (!a) return false; P.push(a); }
    if (m.some(a => fit(r, this.who(a)) < .02)) return false; const G = { C, n:0, s:22+R()*60 }, o = m.map((a, i) => (a.x-at.x)*cos(at.F)-(a.z-at.z)*sin(at.F)), t = P.map(a => (a.x-at.x)*cos(at.F)-(a.z-at.z)*sin(at.F)), by = L => L.map((v, i) => i).sort((a, b) => L[a]-L[b]), A = by(o), B = by(t); A.forEach((a, i) => { this.begin(m[a], r, P[B[i]], 0, P[B[i]]); const h = this.run[this.run.length-1]; h.G = G; h.late = i*.35; }); return true;
  }
  /** the same place d metres further along, if it is as good there */
  shift(p, a, r, d) {
    const s = sin(a.F), c = cos(a.F), x = a.x+c*d, z = a.z-s*d, y0 = a.y0 ?? a.y, y = this.floor(x, z, y0), P = this.g.phys; if (y === null || abs(y-y0) > .05 || this.taken(x, z, .55, p) || !this.clear(p.x, p.y, p.z, x, z)) return null;
    if (r.at === 'kerb') { const f = this.floor(x+s*.5, z+c*.5, y0); if (f === null || y0-f < .08 || y0-f > .21 || !this.clear(x, f, z, x+s*1.2, z+c*1.2, .5)) return null; } else if (r.at === 'seat') { if (abs(P.cast(x-s*.45, y0+a.seat+.3, z-c*.45, 0, -1, 0, .6, SOLID)-.3) > .06) return null; } else if (abs(a.u+d*a.k) > a.len*.36) return null; return { ...a, x, z, y:a.y+(y-y0), y0:a.y0 === undefined ? undefined : y };
  }
  /** all sit: from now on the company talks as on a bench (life/converse.js) */
  settled(h) {
    const G = h.G, C = G.C, m = C.m; if (++G.n < m.length || C.over || m.some(p => p.brain !== this.run.find(q => q.p === p)?.b)) return; for (const p of m) { const q = this.run.find(e => e.p === p); this.off(q); p.fixed = true; p.state = 'sit'; p.group = { m:[...m], t:1e9, k:0 }; p.until = 0; this.rests.push({ p, C, c:q.c, up:q.steps[q.steps.length-1].c, r:q.row }); } C.state = 'sit'; C.tb = null; C.bench = true; C.rest = this.g.people.time+G.s; C.seats = () => this.stand(C);
  }
  /** they get up one after the other and walk on */
  stand(C) { C.seats = null; let i = 0; for (const e of [...this.rests]) if (e.C === C) this.raise(e, i++*.4, 1); C.walkOn(); }
  raise(e, late, rate) { const p = e.p, i = this.rests.indexOf(e); if (i >= 0) this.rests.splice(i, 1); p.group = null; if (p.gone || p.rag || !p.alive) { p.fixed = false; return; } p.hold(null); p.arms = null; const flee = p.state === 'flee', c = this.clip(p, e.up), h = { p, row:e.r, st:flee ? 'flee' : REST, k:1, t:0, T:late, c:e.c, steps:[{ c:e.c }, { c:e.c }, { c:e.up }], rush:flee }; p.state = h.st; h.b = (q, dt) => this.step(h, dt); p.brain = h.b; p.own = 'life'; p.fixed = true; this.run.push(h); if (flee) { h.k = 2; h.c = e.up; h.T = c.dur/2.2-.1; p.act(e.up, { once:true, next:'loco', fade:.12, rate:2.2 }); } else p.act(e.c, { fade:.2 }); }
  tally(r) { this.count[r.id] = (this.count[r.id] || 0)+1; }
  /** finds the place and takes the person; false = there is none */
  begin(p, r, o, v, at = this[r.at](p, r, o)) {
    if (!at) return false; const h = { p, row:r, st:p.state, k:-1, t:0, T:0, steps:r.steps.map(m => ({ ...m, c:one(m.c) })), ...at }; h.b = (q, dt) => this.step(h, dt); p.brain = h.b; p.own = 'life'; if (!h.along) { p.hold(null); p.arms = null; } this.run.push(h); this.tally(r); return true;
  }
  /** lets go of the person, whatever happened */
  off(h) { const i = this.run.indexOf(h), p = h.p, a = p.an; if (i >= 0) this.run.splice(i, 1); p.fixed = false; if (p.brain === h.b) p.brain = null; if (p.own === 'life' && !p.brain) p.own = null; p.yT = p.y; p.fy = 0; if (a) a.nudge = null; if (h.walk) { p.walk = h.walk; p.sag = undefined; if (a?.base) { a.base = { ...a.base, walk:h.walk.name }; if (!a.legs) a.setLoco(a.base); } } }
  /** done: back to the way he was on */
  end(h) { const p = h.p; this.off(h); p.hold(null); p.arms = null; if (p.state === REST) p.state = 'walk'; if (h.to) { p.edge = h.to; p.nxE = null; } p.hT = this.T; if (p.co) p.co.again(p); }
  /** somebody else has taken him (a talk, a scene): if he sits he gets up for it */
  lost(h) { const p = h.p, c = h.c; this.off(h); if (!p.gone && c && p.pose === c && !p.rag) { const up = h.k >= 0 && h.k < h.steps.length-1 && h.steps[h.steps.length-1].c; p.act(up || null, up ? { once:true, next:'loco', fade:.15 } : { fade:.3 }); } if (p.state === REST) p.state = 'walk'; }
  /** a fright or a blow: whoever sits gets up first, quickly; everything else ends where it is */
  broken(h) { const p = h.p, n = h.steps.length-1, up = h.k >= 0 && h.k < n && /_(up|down|out)$/.test(h.steps[n].c) && h.steps[n].c; if (p.state !== 'flee' || !up || !p.an) { this.lost(h); return; } const c = this.clip(p, up); h.st = 'flee'; h.k = n; h.rush = true; h.t = 0; h.T = c.dur/2.2-.1; h.c = up; p.act(up, { once:true, next:'loco', fade:.12, rate:2.2 }); }
  step(h, dt) {
    const p = h.p; if (p.state !== h.st) { this.broken(h); return; } if (h.late > 0) { h.late -= dt; p.v = damp(p.v, 0, 6, dt); return; } h.t += dt; if (h.over) this.pass(h, dt); else if (h.along) this.hold(h, dt); else if (h.k < 0) this.come(h, dt); else {
      p.v = 0; if (h.side) { const c = this.clip(p, h.c), v = (c?.side || .4)/(c?.dur || 1.1)*p.s*1.45; if (!h.side.on) { h.side.on = 1; p.an?.play(h.c, { fade:.2, rate:1.45 }); } p.x += sin(h.side.D)*abs(v)*dt; p.z += cos(h.side.D)*abs(v)*dt; if ((h.side.s += abs(v)*dt) > h.side.L) h.T = 0; } if (h.run) this.move(h); if (h.seat) p.y = h.y0+(h.y-h.y0)*(h.k ? h.k > 1 ? 1-smooth(.15, .6, h.t) : 1 : smooth(.6, 1.1, h.t)); else if (h.y !== undefined) p.y = damp(p.y, h.y, 7, dt); if (h.car && (h.car.gone || abs(h.car.x-h.cx)+abs(h.car.z-h.cz) > .12)) { h.car = null; this.end(h); p.act('stumble', { once:true, next:'loco', fade:.12 }); p.leap = { x:sin(p.yaw)*.9, z:cos(p.yaw)*.9, t:.5 }; p.yawT = p.yaw; p.bark('bump', .9); return; }
      if (h.t >= h.T) { if (h.rush) { p.pose = null; this.off(h); } else this.next(h); }
    }
  }
  /** to the place; there he turns the way he needs */
  come(h, dt) {
    const p = h.p, dx = h.x-p.x, dz = h.z-p.z, d = hypot(dx, dz); if (h.t > 9) { this.end(h); return; } if (d > .03 && !h.there) { p.v = damp(p.v, min(p.v0, .24+d*1.7), 6, dt); const k = min(1, p.v*dt/d); p.x += dx*k; p.z += dz*k; p.yaw = dampAngle(p.yaw, d > .3 ? atan2(dx, dz) : h.F, d > .3 ? 7 : 4, dt); return; }
    h.there = true; p.v = 0; p.yaw = dampAngle(p.yaw, h.F, 7, dt); if (abs(wrap(p.yaw-h.F)) > .05 || p.an && abs(wrap(p.an.yd-h.F)) > .08) return; p.yaw = h.F; if (h.back !== undefined) { h.back = undefined; h.there = false; this.end(h); return; } if (h.fixed) { p.fixed = true; p.state = h.st = REST; } this.next(h);
  }
  /** the next motion of the row; after the last one he turns back to where he was going */
  next(h) {
    const p = h.p, m = h.steps[++h.k], n = h.steps[h.k+1]; h.t = 0; h.run = null; if (!m) { h.c = null; p.act(null, { fade:.25 }); if (h.ran) p.v = .8; const E = p.edge; if (E && abs(wrap(atan2(E.dx, E.dz)-p.yaw)) > .6) { h.k = -1; h.back = 1; h.x = p.x; h.z = p.z; h.there = true; h.F = p.yaw+clamp(wrap(atan2(E.dx, E.dz)-p.yaw), -9, 9)*.75; h.y = undefined; p.fixed = false; p.state = h.st = 'walk'; return; } this.end(h); return; }
    const c = this.clip(p, m.c), say = h.row.say; if (!c) { h.T = 0; return; } h.c = m.c; if (say && h.k === (h.steps.length > 1 ? 1 : 0)) p.bark(say[0], say[1]); if (m.a) { p.act(m.c, { fade:h.k ? .2 : .45 }); h.T = h.G ? h.G.s : m.a+R()*(m.b-m.a); if (h.G) this.settled(h); const a = !h.row.hands.length || m.c === 'look_up' ? '-' : p.wear.some(w => /phone/.test(w[0])) ? 'phone_text' : draw(h.row.hands); if (a !== '-') p.hold(a, 'arms'); return; }
    if (h.k) { p.hold(null); p.arms = null; } const loop = n?.a; p.act(m.c, { once:true, next:loop ? n.c : 'loco', fade:.2 }); h.T = c.dur-(loop || n ? .03 : .2); if (c.move) { h.run = [p.x, p.z, c.move, c.dur]; h.ran = 1; }
  }
  /** the way of the body in a clip that goes somewhere */
  move(h) { const p = h.p, [x, z, m, d] = h.run, k = min(1, h.t/d)*p.s, s = sin(p.yaw), c = cos(p.yaw); p.x = x+(m[0]*c+m[2]*s)*k; p.z = z+(m[2]*c-m[0]*s)*k; }
  // ------------------------------------------------------------------ over something and on along the way behind it
  pass(h, dt) {
    const p = h.p, W = h.over, w = W.way; if (w) {
      w.t = min(w.end, w.t+dt*w.rate); const q = w.at(w.t); p.v = 0; p.x = q[0]; p.y = q[1]; p.z = q[2]; p.yaw = w.yaw(w.t);
      if (W.slip && w.t > W.slip) { const g = this.g, o = W.o; this.off(h); p.state = 'walk'; g.people.down(p, [-o.fs*1.3, .4, -o.fc*1.3], [o.fc*-1.5, 0, o.fs*1.5]); g.sound.play('body_fall', { x:p.x, y:p.y, z:p.z, vol:.5 }); g.after(3.4, () => p.gone || p.state === 'down' || p.bark('slipped', .7)); g.emit('event', { kind:'fall', x:p.x, z:p.z, k:.45, r:14, who:p, to:null, what:null, tags:'climb' }); this.count.slip = (this.count.slip || 0)+1; return; }
      if (w.t < w.end) return; W.way = null; W.done = true; p.fixed = false; p.state = h.st = W.st; h.t = 0; p.yT = p.y; p.fy = 0; p.v = W.v > 2 ? 2.6 : .8; p.act(null, { fade:.16 }); return;
    }
    const x = W.done ? W.x : h.x, z = W.done ? W.z : h.z, dx = x-p.x, dz = z-p.z, d = hypot(dx, dz), run = W.v > 2, far = !W.done; if (h.t > 9 || W.done && d < .35) { this.end(h); if (p.state === 'flee') p.v = 3; return; }
    if (d > (far ? run ? .4 : .04 : 0) && !h.there) { p.v = damp(p.v, run ? W.v : far ? min(p.v0, .3+d*1.8) : p.v0, 5, dt); const k = min(1, p.v*dt/d); p.x += dx*k; p.z += dz*k; p.yaw = dampAngle(p.yaw, d > .3 ? atan2(dx, dz) : W.o.F, 8, dt); return; }
    if (!run) { h.there = true; p.v = 0; p.yaw = dampAngle(p.yaw, W.o.F, 7, dt); if (abs(wrap(p.yaw-W.o.F)) > .06 || p.an && abs(wrap(p.an.yd-W.o.F)) > .1) return; }
    const o = measure(this.g, p.x, p.y, p.z, W.o.F, 2.2, W.o), m = o && !o.car && o.pass && plan(o, W.A, W.v), c = m && OVER.test(m) && o.ground > -.5 && this.clip(p, m); if (!c) { this.end(h); return; } h.there = false; const w1 = W.way = new Way(m, c, o, p, W.v, W.A.rate); W.st = p.state; p.state = h.st = REST; p.fixed = true; p.v = 0; if (R() < W.A.slip*(o.h > .8 ? 1 : .3)) W.slip = c.dur*(.42+R()*.16); h.c = m; p.act(m, { once:true, next:'loco', fade:.12+w1.tb*.3, at:w1.t, rate:w1.rate }); this.g.emit('event', { kind:'climb', x:o.x, z:o.z, k:h.row.k, who:p, to:null, what:o.sheet ? 'fence' : 'wall', tags:'weird' }); if (W.v < 3) p.bark('shortcut', .3);
  }
  /** along a rail, one hand on it */
  hold(h, dt) {
    const p = h.p, A = h.along, c = this.clip(p, A.k > 0 ? 'walk_rail_r' : 'walk_rail'); if (!c || h.t > 30) { this.end(h); return; } if (!h.walk) { h.walk = p.walk; p.walk = c; if (p.an?.base) { p.an.base = { ...p.an.base, walk:c.name }; if (!p.an.legs) p.an.setLoco(p.an.base); } h.nd = [A.k > 0 ? 1 : 0, 0, 0, 0]; }
    const off = .385*p.s, X = A.x-A.nx*off, Z = A.z-A.nz*off, e = (p.x-X)*A.nx+(p.z-Z)*A.nz; let s = (p.x-X)*A.dx+(p.z-Z)*A.dz; p.v = damp(p.v, c.speed*p.s*.96, 4, dt); s += p.v*dt; const l = e-clamp(e, -.32*dt, .32*dt), w = p.x, u = p.z; p.x = X+A.dx*s+A.nx*l; p.z = Z+A.dz*s+A.nz*l; p.yaw = dampAngle(p.yaw, atan2(p.x-w, p.z-u), 6, dt); h.nd[1] = (.385*p.s-off+l)/p.s; h.nd[2] = A.H/p.s-.975; h.nd[3] = clamp(1.4-abs(l)*9); if (p.an) p.an.nudge = h.nd; if (s > A.L) this.end(h);
  }
  // ------------------------------------------------------------------ what two carry between them
  carry() {
    const g = this.g, L = g.companies?.L, T = g.bodies.things; if (!L || !T) return; for (const C of L) { const W = WAYS[C.way], n = W?.load && (C.thing ||= one([].concat(W.load))); if (!n || C.over) continue; const [a, b] = C.m; if (!a || a.d2 > 120*120 || a.y === undefined || b && b.y === undefined) continue;
      const loose = q => !q || q.gone || q.rag || !q.alive || q.foe || /^(flee|down|up|fight)$/.test(q.state), dx = b ? a.x-b.x : sin(a.yaw), dz = b ? a.z-b.z : cos(a.yaw), l = hypot(dx, dz) || 1, bad = loose(a) || loose(b), o = b || a, s = (a.s+o.s)/2, h = atan2(dx, dz), [u, v] = W.at || [.335, .672], x = (a.x+o.x)/2-dz/l*u*s, z = (a.z+o.z)/2+dx/l*u*s, y = (a.y+o.y)/2+v*s; TURN.set(-clamp(atan2(a.y-o.y, l), -.5, .5), h, 0, 'YXZ'); Q.setFromEuler(TURN);
      if (bad || l > 2.8) { g.combat.arms.loose.toss(g.combat.arms.thing(n), x, y, z, Q, [0, .2, 0], [cos(h)*.9, 0, -sin(h)*.9]); C.way = 'side'; C.gait(); g.sound.play('body_fall', { x, y, z, vol:.35 }); g.emit('event', { kind:'spill', x, z, k:.35, who:a, to:null, what:n, tags:'heavy' }); continue; } T.put(n, x, y, z, Q, 1, n === 'sofa_two' ? CLOTH[C.id%CLOTH.length] : undefined);
    }
    for (const p of g.people.list) if (p.cart) this.pram(p, T);
  }
  /** what somebody pushes in front of him; it stands where it is while he does something else */
  pram(p, T) {
    if (p.y === undefined || p.d2 > 110*110) return; const g = this.g, n = p.cart, s = p.s; let q = p.pram; if (!p.alive || p.rag || p.foe || /^(flee|down|fight)$/.test(p.state) || p.co) { p.cart = p.pram = null; if (q && !p.co) { g.combat.arms.loose.toss(g.combat.arms.thing(n), q[0], q[1]+.02, q[2], Q.setFromEuler(TURN.set(0, q[3], 0, 'YXZ')), [sin(q[3])*.9, 0, cos(q[3])*.9], [0, .4, 0]); g.emit('event', { kind:'spill', x:q[0], z:q[2], k:.3, who:p, to:null, what:n, tags:'heavy' }); } g.way(p, 'plain'); return; }
    if (!q || p.state === 'walk' && !p.fixed || p.state === 'stand') { const a = p.an?.yd ?? p.yaw, x = p.x+sin(a)*1.02*s, z = p.z+cos(a)*1.02*s, c = p.d2 < 30*30, f = c ? this.floor(x+sin(a)*.32*s, z+cos(a)*.32*s, p.y) : null, b = c ? this.floor(x-sin(a)*.30*s, z-cos(a)*.30*s, p.y) : null, y = f === null || b === null ? p.y : (f+b)/2, t = f === null || b === null ? 0 : clamp(atan2(b-f, .62*s), -.4, .4); if (!q) q = p.pram = [x, y, z, a, t]; q[0] = x; q[1] += (y-q[1])*.35; q[2] = z; q[3] = a; q[4] += (t-q[4])*.3; }
    T.put(n, q[0], q[1], q[2], Q.setFromEuler(TURN.set(q[4], q[3], 0, 'YXZ')), s, CLOTH[p.id%CLOTH.length]);
  }
  // ------------------------------------------------------------------ dogs of the street, asleep in the middle of the pavement
  strays() {
    const g = this.g, S = g.life?.pets, P = g.player.pos, N = g.graph, L = this.dogs; if (!S?.up) return; for (let i = L.length-1; i >= 0; i--) { const a = L[i]; if (!a.gone && a.st === 'sleep' && dist2(a.x, a.z, P.x, P.z) < 64*64) continue; if (!a.gone) { a.keep = false; if (a.st === 'sleep') S.drop(a); } L.splice(i, 1); }
    if (L.length > 1 || g.sky.rain > .2 || g.player.indoors) return; for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) for (const n of N.pcell.get(N.key(P.x+i*32, P.z+j*32)) || []) for (const e of N.pn[n].e) {
      if (e.t || e.to < n || hash(n*131+7, e.to) > .035) continue; const E = g.people.edge(n, e.to, e), s = E.len*(.35+hash(n, 3)*.3), o = (hash(n, 5)-.5)*.5, x = E.x+E.dx*s+E.nx*o, z = E.z+E.dz*s+E.nz*o, d = dist2(x, z, P.x, P.z); if (E.len < 9 || d > 60*60 || d < 27*27 && this.fed || L.some(a => dist2(a.x, a.z, x, z) < 30*30) || E.obs.some(q => s > q[0]-1 && s < q[1]+1)) continue; const y = this.floor(x, z, g.city.T(x, z)+.14); if (y === null || abs(y-g.city.T(x, z)-.14) > .25 || !S.stand(x, z)) continue;
      const a = S.put('dog', x, z, { who:Math.floor(hash(n, 13)*997), yaw:atan2(E.dx, E.dz)+PI/2+(hash(n, 9)-.5)*.5, st:'sleep', y, keep:true }); a.T = 1e9; L.push(a); if (L.length > 1) { this.fed = true; return; } } this.fed = true;
  }
  // ------------------------------------------------------------------ places
  /** a fence or a low wall beside the way with another way behind it; it is measured again when he stands in front of it */
  wall(p, r, q) { const A = this.able(p), o = q.o, v = p.state === 'flee' ? 4.4 : A.run && R() < .3 ? 2.6 : 1.3, m = A.over && plan(o, A, v), c = m && OVER.test(m) && this.clip(p, m); if (!c || this.taken(o.x, o.z, 1.2, p)) return null; const d = c.obstacle.near+(v > 2 ? .5 : .12), x = o.x-o.fs*d, z = o.z-o.fc*d; return this.clear(p.x, p.y, p.z, x, z) ? { x, z, F:o.F, to:q.to, over:{ o:{ ...o }, A, v, x:q.X, z:q.Z } } : null; }
  /** the nearest other way one can walk to from here */
  other(x, z, y, E) {
    const g = this.g, N = g.graph, P = g.people; let b = null, bd = 10; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const n of N.pcell.get(N.key(x+i*32, z+j*32)) || []) for (const e of N.pn[n].e) {
      if (e.t || n === E.a && e.to === E.b || n === E.b && e.to === E.a) continue; const F = P.edge(n, e.to, e), s = clamp((x-F.x)*F.dx+(z-F.z)*F.dz, .5, max(.5, F.len-.5)), X = F.x+F.dx*s, Z = F.z+F.dz*s, d = hypot(X-x, Z-z), u = d-(F.dx*E.dx+F.dz*E.dz)*.3; if (d > 9 || u > bd || abs(g.city.T(X, Z)+.14-y) > .7 || (X-E.x)*E.nx+(Z-E.z)*E.nz > -1 && (X-E.x)*E.nx+(Z-E.z)*E.nz < 1) continue;
      if (!this.clear(x, y, z, X, Z, .4) || !this.clear(x, y, z, X, Z, 1.2)) continue; let ok = true; for (let q = 0; q < d && ok; q += .8) { const k = g.ground.surface(x+(X-x)*q/d, z+(Z-z)*q/d); if (k === 255 || k < 2) ok = false; } if (ok) { bd = u; b = { E:F, x:X, z:Z }; }
    } return b;
  }
  /** where he is, if nobody walks right behind him */
  here(p, r) { const s = sin(p.yaw), c = cos(p.yaw); for (const q of this.g.people.cell(p)) if (q !== p && q.co !== p.co && q.v > .3) { const f = (q.x-p.x)*s+(q.z-p.z)*c; if (f < 0 && f > -2 && abs((q.x-p.x)*c-(q.z-p.z)*s) < .6) return null; } const d = r.id === 'tile' ? 0 : .3+p.v*.25; return d && !this.clear(p.x, p.y, p.z, p.x+s*d, p.z+c*d) ? null : { x:p.x+s*d, z:p.z+c*d, F:p.yaw, there:!d }; }
  /** a point of the way some steps ahead, not near its ends (corners, crossings) */
  ahead(p, a, b, end = 2) { const E = p.edge, s = (p.x-E.x)*E.dx+(p.z-E.z)*E.dz, o = (p.x-E.x)*E.nx+(p.z-E.z)*E.nz, t = s+a+R()*(b-a); return t < end || t > E.len-end ? null : { E, x:E.x+E.dx*t+E.nx*o, z:E.z+E.dz*t+E.nz*o }; }
  /** the step down to the road */
  kerb(p) {
    const q = this.ahead(p, 1.2, 3.4, 3); if (!q) return null; const E = q.E, C = this.g.cars, edge = (x, z, k) => { let y = this.floor(x, z, p.y), a = 0; if (y === null || abs(y-p.y) > .3) return null; const y0 = y; for (let d = .25; d < 3.8; d += .25) { const f = this.floor(x+E.nx*k*d, z+E.nz*k*d, y); if (f === null || f > y+.07) return null; if (y-f > .08) { if (y-f > .21) return null; let b = d; for (let i = 0; i < 5; i++) { const m = (a+b)/2, v = this.floor(x+E.nx*k*m, z+E.nz*k*m, y); if (v !== null && y-v < .05) a = m; else b = m; } return [b, y, f]; } y = f; a = d; } return null; };
    for (const k of R() < .5 ? [1, -1] : [-1, 1]) { const m = edge(q.x, q.z, k); if (!m) continue; const u = edge(q.x+E.dx*.35, q.z+E.dz*.35, k), v = edge(q.x-E.dx*.35, q.z-E.dz*.35, k); if (!u || !v || abs(u[0]-v[0]) > .3) continue; const w = u[0]-v[0], F = atan2(E.nx*k*.7-E.dx*w, E.nz*k*.7-E.dz*w), s = sin(F), c = cos(F), X = q.x+E.nx*k*m[0], Z = q.z+E.nz*k*m[0], x = X-s*.20*p.s, z = Z-c*.20*p.s; if (this.g.ground.surface(X+s*.7, Z+c*.7) > 1 || this.taken(x, z, .95, p) || !this.clear(p.x, p.y, p.z, x, z) || !this.clear(x, m[2], z, X+s*1.2, Z+c*1.2, .5)) continue; let bad = false; C.nearParked(X+s*.8, Z+c*.8, 4, o => { if (C.inside(o, X+s*.55, Z+c*.55, .25)) bad = true; }); if (!bad) return { x, z, F, fixed:true, y:m[1] }; } return null;
  }
  /** the side of a parked car, turned to the pavement */
  car(p) {
    const C = this.g.cars, L = this.g.look, E = p.edge, V = []; C.nearParked(p.x, p.z, 7, c => { if (LEAN.test(c.type) && !c.fell && !(c.v && c.v.speed > .1) && (c.x-p.x)*E.dx+(c.z-p.z)*E.dz > .4) V.push(c); });
    while (V.length) { const c = V.splice(R()*V.length|0, 1)[0], m = L.model(c.type), a = c.v ? atan2(c.v.fx, c.v.fz) : c.yaw, s = sin(a), q = cos(a), k = (p.x-c.x)*q-(p.z-c.z)*s > 0 ? 1 : -1, F = atan2(q*k, -s*k), u = (R()-.45)*min(1.5, m.len*.3), w = m.wid/2-.02+.315*p.s, x = c.x+q*k*w+s*u, z = c.z-s*k*w+q*u; if (hypot(x-p.x, z-p.z) > 5 || this.taken(x, z, .8, p) || !this.clear(p.x, p.y, p.z, x+sin(F)*.25, z+cos(F)*.25, .5) || !this.clear(x, p.y, z, x+sin(F)*.8, z+cos(F)*.8, .6)) continue; const y = this.floor(x+sin(F)*.12, z+cos(F)*.12, p.y); if (y === null || abs(y-p.y) > .2) continue; return { x, z, F, fixed:true, y, car:c, cx:c.x, cz:c.z, u, k, len:m.len }; } return null;
  }
  /** in front of the side window of a parked car */
  glass(p) { const a = this.car(p); if (!a) return null; const d = (.315+.52-.02)*p.s, x = a.x+sin(a.F)*d, z = a.z+cos(a.F)*d, y = this.floor(x, z, p.y); return y === null || abs(y-p.y) > .2 || this.taken(x, z, .7, p) || !this.clear(p.x, p.y, p.z, x, z) ? null : { x, z, F:a.F+PI, car:a.car, cx:a.cx, cz:a.cz }; }
  /** the edge of the pavement, standing: somebody wants a taxi */
  road(p) { const a = this.kerb(p); return a && { x:a.x-sin(a.F)*.16, z:a.z-cos(a.F)*.16, F:a.F }; }
  /** a shop window near by, beside its door */
  shop(p) { const E = p.edge; for (const e of this.g.rooms?.list || []) { const w = e.w, g0 = e.gate?.(0) ?? 0; if (!w || w < 2.2 || e.n || e.lobby) continue; const u = g0 > 0 ? -w*.27 : w*.27, F = e.yaw, s = sin(F), c = cos(F), d = .44*p.s, x = e.x+c*u+s*d, z = e.z-s*u+c*d, f = (x-p.x)*E.dx+(z-p.z)*E.dz; if (f < .5 || hypot(x-p.x, z-p.z) > 7) continue; const y = this.floor(x, z, p.y); if (y === null || abs(y-p.y) > .25 || this.taken(x, z, .8, p) || !this.clear(p.x, p.y, p.z, x, z)) continue; if (this.g.phys.cast(x, y+1.35, z, -s, 0, -c, .9, SOLID) > .8) continue; return { x, z, F:F+PI }; } return null; }
  /** over the puddle: from its near edge to the ground behind it */
  puddle(p, r, [q, e]) { const E = p.edge, D = atan2(E.dx, E.dz), d = max(0, e-.24*p.s), x = p.x+E.dx*d, z = p.z+E.dz*d, y = this.floor(x+E.dx*1.62*p.s, z+E.dz*1.62*p.s, p.y); return q.rz*2 > 1.14*p.s || y === null || abs(y-p.y) > .26 || !this.clear(p.x, p.y+.1, p.z, p.x+E.dx*(d+1.9), p.z+E.dz*(d+1.9), .5) ? null : { x, z, F:D }; }
  /** a low wall one can sit on */
  seat(p, r, q) { const o = q.o; if (o.h < .66*p.s || o.h > .95*p.s) return null; const x = o.x-o.fs*.30*p.s, z = o.z-o.fc*.30*p.s, y = this.floor(x, z, p.y); if (y === null || abs(y-p.y) > .25 || this.taken(x, z, .9, p) || !this.clear(p.x, p.y, p.z, x, z)) return null; return { x, z, F:o.F+PI, fixed:true, y:q.y+o.h-.80*p.s, y0:y, seat:o.h }; }
  /** the kerb at the end of a crossing, with something on wheels behind him */
  up(p) { const E = p.edge; let a = 0, y = p.y; for (let d = .15; d < 3.2; d += .15) { const x = p.x+E.dx*d, z = p.z+E.dz*d, f = this.floor(x, z, y); if (f === null) return null; if (f-y > .07) { if (f-y > .22) return null; let b = d; for (let i = 0; i < 4; i++) { const m = (a+b)/2, v = this.floor(p.x+E.dx*m, p.z+E.dz*m, y); if (v !== null && v-y > .05) b = m; else a = m; } b += .62*p.s; return { x:p.x+E.dx*b, z:p.z+E.dz*b, F:atan2(E.dx, E.dz) }; } y = f; a = d; } return null; }
  /** the dog that sleeps in the way */
  dog(p, r, a) { const E = p.edge, F = atan2(a.x-p.x, a.z-p.z); if (abs(wrap(F-atan2(E.dx, E.dz))) > .5) return null; const d = .45*p.s; return { x:a.x-sin(F)*d, z:a.z-cos(F)*d, F }; }
  /** people or things on both sides and no room to walk straight on: which way through is the widest. true = he goes sideways */
  tight(p, E) {
    let q = null, f = 9; const T = this.T; for (const o of this.g.people.cell(p)) { if (o === p || o.v > .15 || o.co && o.co === p.co) continue; const a = (o.x-p.x)*E.dx+(o.z-p.z)*E.dz, b = (o.x-p.x)*E.nx+(o.z-p.z)*E.nz; if (a > .7 && a < 2 && abs(b) < .7 && a < f) { q = o; f = a; } } if (!q || p.hG === q && p.hGT > T) return false; p.hG = q; p.hGT = T+6;
    const X = p.x+E.dx*f, Z = p.z+E.dz*f, y = p.y, G0 = this.g.phys, L = [], N = []; for (const o of this.g.people.near) if (o !== p && o.v < .3 && abs(o.x-X)+abs(o.z-Z) < 4.5) { const a = (o.x-X)*E.dx+(o.z-Z)*E.dz, b = (o.x-X)*E.nx+(o.z-Z)*E.nz; if (abs(a) < .55 && abs(b) < 2.4) N.push([b, o]); } const wall = k => { let d = 2.2; for (const h of [.4, 1.1]) d = min(d, G0.cast(p.x+E.dx*(f-.6), y+h, p.z+E.dz*(f-.6), E.nx*k, 0, E.nz*k, 2.2, SOLID), G0.cast(p.x+E.dx*(f-.3), y+h, p.z+E.dz*(f-.3), E.nx*k, 0, E.nz*k, 2.2, SOLID)); return d*k; }, a = wall(-1), b = wall(1);
    let best = null, bw = 0; for (let o = -1.5; o <= 1.5; o += .1) { let w = min(o-a, b-o); for (const [c] of N) w = min(w, abs(c-o)-.23); if (w > bw) { bw = w; best = o; } } if (best === null || bw > .34 || bw < .19) return false; const g = this.floor(X+E.nx*best, Z+E.nz*best, y); if (g === null || abs(g-y) > .1) return false;
    const r = AT.gap[0]; if (!fit(r, this.who(p))) return false; for (const [, o] of N) if (!o.pose || o.state === 'watch') o.lookAt?.(p.x, p.y+1.6, p.z, 2); return this.begin(p, r, { x:X+E.nx*best, z:Z+E.nz*best, D:atan2(E.dx, E.dz) });
  }
  gap(p, r, o) { const k = R() < .5 ? 1 : -1, d = .72; return { x:o.x-sin(o.D)*d, z:o.z-cos(o.D)*d, F:o.D-k*PI/2, side:{ k, D:o.D, L:d*2+.1, s:0 }, steps:[{ c:k > 0 ? 'squeeze_l' : 'squeeze_r', a:9, b:9 }] }; }
  /** a rail beside the way: how long it goes on, at which height and how far away */
  rail(p) {
    const E = p.edge, P = this.g.phys, s0 = (p.x-E.x)*E.dx+(p.z-E.z)*E.dz; for (const k of [1, -1]) {
      const nx = E.nx*k, nz = E.nz*k; let d0 = 0, h0 = 0, sl = 0, n = 0; for (; n < 14; n++) {
        const i = .4+n*.8, X = p.x+E.dx*i, Z = p.z+E.dz*i; if (s0+i > E.len-.4) break; let d = Infinity, t = 0; for (let h = 1.14; h > .74; h -= .07) if ((d = P.cast(X, p.y+h, Z, nx, 0, nz, 1.5, SOLID)) < 1.5) { t = h; break; } if (!(d < 1.5) || P.cast(X+nx*(d+.03), p.y+1.5, Z+nz*(d+.03), 0, -1, 0, .3, SOLID) < .3) break;
        if (!n) { d0 = d; h0 = t; } else if (n === 1) { if (abs(d-d0) > .22 || abs(t-h0) > .09) break; sl = d-d0; } else if (abs(d-d0-sl*n) > .14 || abs(t-h0) > .09) break;
      }
      if (n < 4) continue; const H = 1.5-P.cast(p.x+E.dx*.4+nx*(d0+.03), p.y+1.5, p.z+E.dz*.4+nz*(d0+.03), 0, -1, 0, 1, SOLID); if (H < .78 || H > 1.16) continue; const D = atan2(E.dx*.8+nx*sl, E.dz*.8+nz*sl), dx = sin(D), dz = cos(D); return { along:{ x:p.x+E.dx*.4+nx*d0, z:p.z+E.dz*.4+nz*d0, dx, dz, nx:-dz*k, nz:dx*k, L:(n-1)*.8, H, k } };
    } return null;
  }
}
