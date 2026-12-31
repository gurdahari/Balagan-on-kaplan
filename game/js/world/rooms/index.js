// Rooms behind the shop fronts. Near the player every shop gets its real room: built from its kind and number in slices of a millisecond or two, then the painted room of the front
// is taken out, the wall opens and one walks in through the door. A few exist at a time; behind the player they go again. docs/ROOMS.md
import { THREE, U } from '../../render/shared.js';
import { level } from './shape.js';
import { damp, clamp, dist2, hash, smooth } from '../../core/util.js';
import { GR } from '../../phys/world.js';
import { Signs } from '../signs.js';
import { finish, brand, kindOf } from './brand.js';
import { Plan, FRONT, out, into, hull, painted, reaches } from './plan.js';
import { Make, Ways } from './make.js';
import { roomMaterials, haloMaterial, goodsReady, LAMPS, FEET } from './mat.js';
import { KIND } from './kinds.js';
import { tiny } from './tiny.js';
import { programme } from './kinds_town.js';
import { Folk } from './folk.js';
import { Acts } from './act.js';
import { Lifts } from './lift.js';
import { work } from './firms.js';
import { HOURS, SHABBAT, PLACE, MOOD } from '../../../data/rooms.js';
import { WORK } from '../../../data/citylogic.js';
import { isOpen } from '../../../data/town.js';
import { Hours } from './hours.js';
import { Noise } from './noise.js';
import { EVENTS } from '../../../data/hours.js';
/** far, m = distance and number of the rooms one sees from the street; r, n = those with people, doors that open and things to touch; q = how fine the goods are, ms = time to build per frame */
const LEVEL = { low:{ far:38, m:14, r:18, n:5, q:.6, ms:1.6 }, medium:{ far:46, m:20, r:22, n:6, q:.8, ms:1.8 }, high:{ far:58, m:28, r:28, n:8, q:1, ms:2 }, ultra:{ far:72, m:40, r:36, n:12, q:1, ms:2.5 } };
const SP = new THREE.Sphere(), V = new THREE.Vector3();
export const EYE = [.178, .25, 1.7];
/** 0 by day, 1 in the evening and at night */
const dusk = h => h < 5 ? 1 : smooth(16.6, 18.4, h);
export class Rooms {
  constructor(g) {
    this.g = g; this.lv = LEVEL[g.R.preset] || LEVEL.medium; this.plan = new Plan(g.buildings); this.list = []; /* rooms one can walk into */ this.show = []; /* rooms one only sees through their panes */ this.pool = []; this.group = new THREE.Group(); this.group.name = 'rooms'; g.R.scene.add(this.group); this.t = 0; this.job = null; this.at = null; this.folk = new Folk(this); this.acts = new Acts(this); this.lifts = new Lifts(this); this.hours = new Hours(this); this.noise = new Noise(this); this.ready = false; goodsReady.then(() => { this.ready = true; }); this.stats = { up:0, built:0, ms:0, max:0 };
    g.on('quarter', (q, there, name) => { if (name !== 'houses') return; if (there) return this.plan.put(q.built.gates, q.built.units); const S = new Set(q.houses.map(B => B.id)); for (const R of [this.job?.R, ...this.list, ...this.show]) if (R && S.has(R.B.id)) this.down(R); this.plan.drop(S); });
  }
  /** where somebody who is inside would step out into the street (for the saved game): { x, z }, or null outside */
  door() { const R = this.at, p = R && (R.n ? this.plan.list.find(e => e.lobby && e.B === R.B)?.plan : R.p); if (!p) return null; const q = out(p, R.n ? 0 : R.gate(0), 0, 1.4); return { x:q[0], z:q[2] }; }
  // ------------------------------------------------------------------ which rooms
  /** every quarter of a second: the nearest shops get a room, far ones lose it */
  /** the crown of a tree beside the house must not hang into the room: plants.js draws no leaf inside this box */
  shear() { const U = this.g.plants?.u?.uRoom?.value, R = this.at, id = R ? R.id : 0; if (!U || this.cutId === id) return; this.cutId = id; if (!R) { U[1].x = 0; return; } const p = R.p; U[0].set(p.x, p.z, Math.cos(p.yaw), Math.sin(p.yaw)); U[1].set(p.w/2+.1, p.d+.1, 1, 0); }
  /** where somebody is (a person or the player), for whoever chooses words: null = in the street, else { kind, work, he, en, name, n }. kind = 'cafe', 'synagogue', 'lobby', 'floor' ...; on a floor work = kind of work ('office_tech', 'law' ...), elsewhere the same as kind; he, en = plain name of the place or the work; name = [he, en] on the sign; n = floor. Who works here has p.job */
  where(p) { const R = !p || p === this.g.player || p === 'player' ? this.at : p.home?.R; if (!R?.kind) return null; const E = this.hours.of(R), on = E ? E.D : null; if (R.about && R.about.on === on) return R.about; const k = R.n ? R.firm?.kind : R.kind, w = R.n ? [WORK[k]?.he, WORK[k]?.en] : PLACE[k] || ['חנות', 'shop']; return R.about = { kind:R.kind, work:k, he:w[0], en:w[1], name:R.n ? R.firm?.firm : R.names, n:R.n, on }; }
  scan() {
    const P = this.g.player.pos, v = this.lv, L = this.near ||= [], N = []; L.length = 0;
    const add = e => { if (!this.plan.of(e)) return; const p = e.plan, a = into(p, P.x, P.y, P.z), dx = Math.max(Math.abs(a[0])-p.w/2, 0), dz = a[2] > 0 ? a[2] : a[2] < -p.d ? -p.d-a[2]+6 : 0; e.dist = Math.hypot(dx, dz)+(a[2] > 0 || a[2] < -p.d || dx > 0 ? 0 : -50); L.push(e); };
    this.plan.near(P.x, P.z, v.far+8, (e, d) => { if (e.mall ? !e.mall.live(e, P) : Math.abs(e.unit.y-P.y) > 6) return; if (!KIND[e.kind] || e.bad || e.later > this.g.time) return; if (e.plan || e.house?.done || d < (v.r+8)**2) add(e); else N.push([d, e]); });
    if (N.length) { N.sort((a, b) => a[0]-b[0]); const t0 = performance.now(); for (const q of N) { if (performance.now()-t0 > 1.5 && !this.fast) break; add(q[1]); } }   // houses seen for the first time: a few at a time, the nearest first
    L.sort((a, b) => a.dist-b.dist); let miss = false, lack = false; L.forEach((e, i) => { e.want = i < v.n && e.dist < v.r ? 2 : i < v.m && e.dist < v.far ? 1 : 0; if (e.want === 2 && !e.room?.up) miss = true; if (e.want && !e.room) lack = true; });
    for (const R of [...this.list]) { const e = R.e; if (!L.includes(e)) e.dist = 99, e.want = 0; if (R !== this.at && !R.hold && (e.dist > v.r+5 || e.want < 2 && miss && this.list.length >= v.n)) R.n ? this.down(R) : this.sleep(R); }
    for (const R of [...this.show]) { const e = R.e; if (!L.includes(e)) e.dist = 99, e.want = 0; if (!R.hold && R !== this.job?.R && (e.dist > v.far+6 || !e.want && lack && this.list.length+this.show.length >= v.m)) this.down(R); }
    const J = this.job?.R; if (J && !J.hold && !L.includes(J.e)) this.down(J);
    if (this.show.length) { const R = this.show[this.turn = (this.turn+1 || 0)%this.show.length]; if (R !== this.job?.R) { this.hour(R, true); this.lamps(R); } }
    if (!this.job && this.ready) for (const e of L) { if (!e.want) break; if (e.want === 2 && e.room && !e.room.up) { if (this.list.length < v.n) { this.job = { R:e.room, it:this.wake(e.room) }; break; } } else if (!e.room && this.list.length+this.show.length < v.m && e.plan.holes.every(h => h.G.mall || this.g.facades.front(h.G))) { this.start(e, true); break; } }
  }
  /** peek = as far as it is only looked at, it gets neither people nor things to touch */
  start(e, peek) { const on = this.hours.now(e); e.bare = !!on && EVENTS[on.key].set === 'bare'; e.board = this.hours.board(e); const p = e.plan, R = { id:e.id, e, p, kind:kindOf(e), br:brand(e), n:e.n || 0, firm:e.work, unit:e.u, B:e.B, x:p.x, z:p.z, y:p.y, w:p.w, d:p.d, h:p.h, yaw:p.yaw, q:this.lv.q, up:false, peek:!!peek, open:true, locked:false, lit:1, arm:clamp(Math.min(p.w, p.d)*.62, 1.75, 2.6), pick:{}, tables:[], bar:[], doors:[], names:[e.u.he || e.u.en, e.u.en || e.u.he], at:(u, v, y = 0) => out(p, u, y, -v), in:(x, y, z) => { const a = into(p, x, y, z); return a[2] < -.12 && a[2] > -p.d && Math.abs(a[0]) < p.w/2 && a[1] > -.3 && a[1] < p.h; }, gate:u => { let b = R.m.entry[0], d = 1e9; for (const g of R.m.gaps) { const c = (g[0]+g[1])/2, f = Math.abs(c-u); if (f < d) { d = f; b = c; } } return b; }, walk:(a, b) => this.walk(R, a, b) }; e.room = R; this.job = { R, it:this.build(R) }; }
  /** makes the room in slices */
  *build(R) {
    const { g } = this, { e, p } = R, L0 = e.try === undefined ? [0,1,2] : [e.try], own = e.lobby || e.kind === 'floor'; let m, best = 1e9, pick = 0;   // e.try = the attempt that fits this room, found the first time
    for (const k of L0) { m = new Make(p, e, R.q, k); yield* (k === 9 ? tiny : KIND[R.kind])(m); finish(m); if (k !== 9) programme(m, e.board); yield; const f = m.flaws(); if (f < best) { best = f; pick = k; } if (!f || L0.length < 2) { best = 0; pick = k; break; } yield; } if (best) { pick = !own && best >= (p.d < 3.6 ? 5 : 8) ? 9 : pick; m = new Make(p, e, R.q, pick); yield* (pick === 9 ? tiny : KIND[R.kind])(m); finish(m); if (pick !== 9) programme(m, e.board); yield; m.flaws(); } e.try = pick; R.m = m; R.ways = new Ways(m); yield;
    const G = m.g, L = m.l, n = G.n; for (let i = 0; i < n; i += 1500) { G.light(i, Math.min(n, i+1500), m.lamps, m.wins, m.amb); yield; } L.light(0, L.n, m.lamps, m.wins, m.amb); yield;
    const M = R.mat = this.pool.pop() || roomMaterials(g), u = M.u, o = R.o = new THREE.Group(); o.position.set(p.x, p.y, p.z); o.rotation.y = p.yaw; o.updateMatrixWorld(true); o.matrixWorldAutoUpdate = o.matrixAutoUpdate = false; const add = (geo, mat, order, T = THREE.Mesh) => { const q = new T(geo, mat); q.matrixAutoUpdate = false; q.matrixWorld.copy(o.matrixWorld); q.matrixWorldAutoUpdate = false; q.renderOrder = order; geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, p.h/2, -p.d/2), Math.hypot(p.w, p.h, p.d)/2+.3); o.add(q); return q; };
    const S0 = yield* G.build(); R.solid = add(S0.geo, M.solid, 0); R.fix = S0.fix; R.all = G.m; yield; if (L.m) R.glass = add((yield* L.build()).geo, M.glass, 900); R.tris = (G.m+L.m)/3; if (m.halos.length && this.mood(R)) { const H = m.halos, k = H.length/7, a = new Float32Array(k*3), b = new Float32Array(k*4), q = new THREE.BufferGeometry(); for (let i = 0; i < k; i++) { a.set(H.slice(i*7, i*7+3), i*3); b.set([H[i*7+4], H[i*7+5], H[i*7+6], H[i*7+3]], i*4); } q.setAttribute('position', new THREE.BufferAttribute(a, 3)); q.setAttribute('aC', new THREE.BufferAttribute(b, 4)); R.halo = add(q, M.halo ||= haloMaterial(), 902, THREE.Points); } yield;
    if (m.words.length && Signs.ok) { const T = new Signs(); for (const [x, y, z, yaw, s, font, H, max, col, st, flat] of m.words) { const q = out(p, x, y, z), P = [q[0], q[1], q[2], yaw+p.yaw, 0]; if (font === null) { T.logo(P, s, 0, 0, H, max, st, col, flat); R.tris += 2; } else { T.text(P, font, s, 0, 0, H, max, col, st); R.tris += s.length*2; } } R.letters = T.build(1).filter(Boolean); for (const q of R.letters) { q.renderOrder = 901; } } yield;
    u.uR.value.set(p.w/2, p.h, p.d, 1); u.uRW.value.setRGB(...m.uRW); u.uRF.value.setRGB(...m.uRF); u.uRC.value.setRGB(...m.uRC); u.uLc.value.setRGB(...m.lampCol); u.uMo.value.y = 1/level(m); const W = m.wins, X = [0, 4, 8].filter(i => i < W.length); u.uWin.value.set(Math.min(...X.map(i => W[i])), Math.max(...X.map(i => W[i+2])), Math.min(...X.map(i => W[i+1])), Math.max(...X.map(i => W[i+3]))); for (let i = 0; i < LAMPS; i++) { const k = i*5; u.uLp.value[i].set(m.lamps[k] || 0, m.lamps[k+2] || 0, i*5 < m.lamps.length ? Math.min(1, m.lamps[k+3]) : 0); } for (const f of u.uFt.value) f.z = 0; R.doors = m.doors; for (let i = 0; i < 10; i++) { const d = m.doors[i]; u.uDoor.value[i].set(d ? d.x : 0, d ? d.z : 0, 0, 0); }
    yield; for (const t = g.time; !p.holes.every(h => h.G.mall || g.facades.front(h.G));) { if (g.time > t+4) { e.later = g.time+6; this.down(R); return; } yield 'wait'; }
    if (e.mall) e.mall.swap(e, R); else for (const h of p.holes) { h.G.room = R; this.veil(h.G); } R.by = (this.plan.gates.get(e.B.id) || []).filter(G => !p.holes.some(h => h.G === G) && painted(G.o.name) && reaches(p, G)); for (const G of R.by) G.by = (G.by || 0)+1, this.veil(G); this.group.add(o); if (R.letters) for (const q of R.letters) this.group.add(q); this.show.push(R); this.hour(R, true); this.lamps(R); g.emit('room', R, 'seen'); if (!R.peek || R.hold || e.want === 2) { yield; yield* this.wake(R); }
  }
  /** a room one saw through the panes gets walls to touch, seats, doors and people */
  *wake(R) { const { g } = this; R.peek = false; this.solid(R); yield; this.seats(R); yield; if (!R.e.mall) for (const h of R.p.holes) g.buildings.gate(h.G, true); const i = this.show.indexOf(R); if (i >= 0) this.show.splice(i, 1); R.up = true; this.list.push(R); this.lifts.up(R); this.zone(R); this.hour(R, true); this.folk.up(R); g.emit('room', R, 'up'); }
  /** the hero has gone on: people and colliders go, the room stays to be seen */
  sleep(R) { const { g } = this, i = this.list.indexOf(R); if (i >= 0) this.list.splice(i, 1); this.still(R); if (!R.e.mall) for (const h of R.p.holes) g.buildings.gate(h.G, false); g.emit('room', R, 'down'); this.folk.down(R); this.rest(R); R.peek = true; R.tables = []; R.bar = []; this.show.push(R); this.hour(R, true); this.lamps(R); }
  /** what a room leaves behind in the world when nobody can walk into it any more */
  rest(R) { if (R.zone) { const Z = this.g.landmarks.zones, k = Z.indexOf(R.zone); if (k >= 0) Z.splice(k, 1); R.zone = null; } R.up = false; for (const c of R.cols || []) this.g.phys.w.removeCollider(c, false); R.cols = null; R.bolts = []; }
  /** doors shut, no feet on the floor */
  still(R) { const u = R.mat?.u; if (!u) return; u.uMe.value.z = 0; for (const f of u.uFt.value) f.z = 0; for (const d of R.doors) { d.want = 0; d.ang = 0; } R.doors.forEach((d, i) => { if (d.out) return; const v = u.uDoor.value[i]; v.z = v.w = 0; }); }
  /** the lamps of a room as bright and as warm as its hour asks for */
  lamps(R) { const u = R.mat.u; u.uR.value.w = .05+.95*R.lit; if (R.dusk || R.mood) { const o = R.mood; u.uMo.value.x = o; if (R.halo) { const h = R.halo.material.uniforms; h.uMo.value = o; h.uOn.value = R.lit; } if (Math.abs(o-R.tint) > .01) { R.tint = o; const c = R.m.lampCol; u.uLc.value.setRGB(c[0]+(.90-c[0])*o, c[1]+(.68-c[1])*o, c[2]+(.46-c[2])*o); } } }
  /** hides what the kit painted behind a front: all of it for a room of ours, only the room itself when a neighbour's room lies there */
  veil(G) { const f = this.g.facades.front(G), F = FRONT[G.o.name]; if (f) this.g.facades.mask(G.B, f[0], f[1], G.room ? F.out : G.by ? hull(G.o.name) : 0); else if (!G.room) G.B.mask?.clear(); }
  /** light, sound and name of the place for everything else (inside.js, camera, voices) */
  zone(R) { const p = R.p, X = [[-1,0],[1,0],[-1,1],[1,1]].map(([a, b]) => out(p, a*p.w/2, 0, -b*p.d)), x = X.map(q => q[0]), z = X.map(q => q[2]); R.zone = { name:'room', indoor:true, room:R, sound:'lobby room', L:{ id:'room', names:R.names, h:p.y, x:p.x, z:p.z }, box:[Math.min(...x), p.y-.3, Math.min(...z), Math.max(...x), p.y+p.h, Math.max(...z)], in:R.in }; this.g.landmarks.zones.unshift(R.zone); }
  /** tables and seats in the world, as in dining.js: { x, y, z, yaw, h, top, occ, tb } */
  seats(R) {
    const p = R.p, W = (s, o) => { const q = out(p, s.x, 0, s.z); return { x:q[0], y:p.y, z:q[2], yaw:p.yaw+s.yaw, h:s.h, top:p.y+s.h, occ:0, r:s, ...o }; }, m = R.m; m.tables.forEach((t, i) => { const q = out(p, t.x, 0, t.z), tb = { id:R.id*64+i, x:q[0], y:p.y, z:q[2], yaw:p.yaw+t.yaw, top:t.top, rx:t.rx, rz:t.rz, kind:R.kind, unit:R.unit, u:hash(R.id*64+i, 11), inside:true, room:R, shut:0 }; tb.seats = t.seats.map(s => W(s, { tb })); R.tables.push(tb); }); for (const s of m.bar) R.bar.push(W(s, { bar:true, counter:s.counter, depth:s.depth, room:R }));
    const by = n => { const s = m.spots.find(s => s.name === n); if (!s) return null; const q = out(p, s.x, 0, s.z); return { x:q[0], y:p.y, z:q[2], yaw:p.yaw+s.yaw }; }; R.till = by('till'); R.kitchen = by('kitchen') || by('hide') || R.till; R.counter = by('keep'); const d = R.at(R.gate(0), 0); R.door = { x:d[0], y:p.y, z:d[2], yaw:p.yaw }; R.spots = m.spots;
  }
  /** way in world points; from, to = [x, z] | table | 'door' | 'kitchen' | 'bar' | 'till' | 'wc'; a way out ends .8 m in front of the door */
  walk(R, a, b) { const P = q => { if (q === 'door') return [R.gate(0), -.4, 1]; if (typeof q === 'string') { const s = R.m.spots.find(s => s.name === q) || R.m.spots.find(s => s.name === 'till'); return s ? [s.x, s.z] : [R.gate(0), -.6]; } const w = into(R.p, q.x ?? q[0], R.y, q.z ?? q[1]); return q.seats ? this.beside(R, q, w) : [w[0], w[2]]; }, A = P(a), B = P(b), L = R.ways.find(A[0], A[1], B[0], B[1]); if (!L) return null; if (B[2]) L.push([B[0], .8]); return L.map(q => { const c = out(R.p, q[0], 0, q[1]); return [c[0], c[2]]; }); }
  /** free place .45 m beside a table */
  beside(R, t, w) { let b = [w[0], w[2]], d = 1e9; const r = Math.max(t.rx, t.rz)+.45; for (let i = 0; i < 12; i++) { const a = i*Math.PI/6, x = w[0]+Math.sin(a)*r, z = w[2]+Math.cos(a)*r; if (!R.ways.open(x, z)) continue; let e = Math.abs(z); for (const s of t.seats) { const q = into(R.p, s.x, R.y, s.z); e += 2/(.2+Math.hypot(q[0]-x, q[2]-z)); } if (e < d) { d = e; b = [x, z]; } } return b; }
  // ------------------------------------------------------------------ opening hours
  /** open now? Friday until 15 as every day, then only the kinds of SHABBAT until Saturday evening */
  opens(kind, e) { return this.always ? true : e?.mall ? e.mall.opens(e) : !!e && this.hours.open(e) || this.openAt(kind, this.g.life?.day ?? 4, this.g.sky.hours); }
  openAt(kind, day, h) { const town = isOpen(kind, day, h); if (town !== undefined) return town; const H = HOURS[kind] || [9, 20], on = h >= H[0] && h < H[1] || H[1] > 24 && h < H[1]-24; return on && (SHABBAT.includes(kind) || !(day === 5 && h > 15 || day === 6 && h < 19.5)); }
  /** when a closed place opens again: { d: days from now, day, h } */
  again(e) { const d0 = this.g.life?.day ?? 4, h0 = Math.ceil(this.g.sky.hours*4)/4; for (let k = 0; k < 680; k++) { const t = h0+k/4, d = Math.floor(t/24), day = (d0+d)%7; if (this.openAt(e.kind, day, t%24) || this.hours.open(e, day, t%24)) return { d, day, h:t%24 }; } return { d:0, day:d0, h:9 }; }
  hour(R, now) { const o = R.kind === 'floor' || R.e.lobby && work(R.B).guard || this.opens(R.e.kind, R.e), k = R !== this.at && (R.e.scare > 0 /* shots in the street: the shutter is down, combat/alarm.js */ || !o && !R.home?.list.some(p => p.alive && !p.rag)); if (o !== R.open || k !== R.locked || now) { if (R.open && !o && !now) this.folk.close(R); R.open = o; R.locked = k; (R.bolts || []).forEach((b, i) => { if (!R.doors[i].lift && !R.doors[i].flap) b.setEnabled(k); }); if (now) R.lit = o ? 1 : 0; } R.dusk = this.mood(R)*(.42+.58*dusk(this.g.sky.hours)); if (now) { R.mood = R.dusk; R.tint = -1; } }
  /** how far the lamps go down in the evening: what the recipe of the place says, else its trade; chains stay bright */
  mood(R) { const I = R.m?.in; return I?.mood ?? (!I && R.br && !R.br.one ? 0 : MOOD[R.kind] || 0); }
  /** colliders: walls, floor and ceiling stop the camera, furniture only bodies */
  solid(R) { const { phys } = this.g, p = R.p; R.cols = []; for (const q of R.m.hits) { const c = out(p, q.x, q.y, q.z), b = phys.box(c[0], c[1], c[2], q.hx, q.hy, q.hz, p.yaw+q.yaw, { groups:q.shell || q.cam ? GR.static : GR.thin, tag:'room' }); b.room = R; b.mat = q.mat; if (q.shell) b.shell = true; R.cols.push(b); } R.bolts = R.m.doors.map(d => { const c = out(p, (d.a+d.b)/2, d.h/2, d.z), b = phys.box(c[0], c[1], c[2], (d.b-d.a)/2, d.h/2, .03, p.yaw, { groups:GR.thin, tag:'room' }); b.room = R; b.mat = 'glass'; b.setEnabled(false); R.cols.push(b); return b; }); }
  /** takes a room away again */
  down(R) {
    const { g } = this, i = this.list.indexOf(R), k = this.show.indexOf(R); if (i >= 0) this.list.splice(i, 1); if (k >= 0) this.show.splice(k, 1); if (this.job?.R === R) this.job = null;
    if (i >= 0 || k >= 0) { if (R.e.mall) R.e.mall.swap(R.e, null); else for (const h of R.p.holes) { h.G.room = null; g.buildings.gate(h.G, false); this.veil(h.G); } for (const G of R.by) G.by--, this.veil(G); } if (R.up) { g.emit('room', R, 'down'); this.folk.down(R); }
    this.rest(R); if (R.o) { this.group.remove(R.o); R.solid?.geometry.dispose(); R.glass?.geometry.dispose(); R.halo?.geometry.dispose(); } if (R.mat) { R.mat.u.uMo.value.x = 0; R.mat.u.uCr.value.set(0, 0, 0, 0); } for (const q of R.letters || []) { this.group.remove(q); const h = q.geometry; for (const k of ['position','normal','uv']) h.deleteAttribute(k); h.setIndex(null); h.dispose(); } if (R.mat) this.pool.push(R.mat); R.mat = null; R.e.room = null;
  }
  /** room that contains a point */
  of(x, y, z) { for (const R of this.list) if (R.in(x, y, z)) return R; return null; }
  // ------------------------------------------------------------------ every frame
  /** the eye inside a room: the same at noon and at night, a white table top stays below white (sky.js sets the values for the street every frame, just before) */
  sight(dt) { const E = this.g.R.eye, k = this.glow = damp(this.glow || 0, this.at ? 1 : 0, 2.4, dt || 0), x = 1/(this.g.R.exposure || 1); if (!E || k < .004) return; const o = this.hush || 0; E.x += (EYE[0]*(1-.60*o)*x-E.x)*k; E.y += (EYE[1]*x-E.y)*k; E.z += (EYE[2]*(1-.12*o)*x-E.z)*k; // the eye does not make a dim bar bright again
    E.w += (1-E.w)*k; }
  update(dt) {
    const g = this.g; if (!g.player || !g.facades?.K) return; if (!this.joined && g.life?.first) { this.joined = true; g.life.first.push({ acts:() => this.acts.acts() }); } if ((this.t -= dt || .016) <= 0) { this.t = .25; this.scan(); for (const R of this.list) this.hour(R); }
    if (this.job) try { const t0 = performance.now(), lim = this.fast ? 1e9 : this.lifts.ride ? 7 : this.lv.ms; let r; do { const a = performance.now(); r = this.job.it.next(); const b = performance.now()-a; if (b > this.stats.max) this.stats.max = b; } while (!r.done && r.value !== 'wait' && performance.now()-t0 < lim); this.stats.ms = performance.now()-t0; if (r.done) { this.stats.built++; this.job = null; } } catch (x) { this.fail(this.job.R, x); }
    const P = g.player.pos, c = g.R.cam.position, was = this.at; this.at = null; for (const R of this.show) { const a = into(R.p, c.x, c.y, c.z); R.o.visible = a[2] > -.3; if (R.letters) for (const q of R.letters) q.visible = R.o.visible && dist2(c.x, c.z, R.x, R.z) < 20*20; } for (const R of this.list) { const a = into(R.p, c.x, c.y, c.z); R.o.visible = a[2] > -.3 || R.by.length > 0 || Math.abs(a[0]) < R.w/2+.1 && a[2] > -R.d-.1; if (R.letters) for (const q of R.letters) q.visible = R.o.visible && dist2(c.x, c.z, R.x, R.z) < 26*26; if (R.in(P.x, P.y+.5, P.z)) this.at = R; this.life(R, dt, P); } if (was !== this.at) { if (was) { was.met = false; g.emit('room', was, 'out'); } if (this.at) { this.at.since = g.people.time; g.sound?.play('shop_bell', { vol:.25 }); g.emit('room', this.at, 'in'); } } this.sight(dt); { const q = this.at || this.folk.next; const o = this.hush = damp(this.hush || 0, q?.mood || 0, 2.4, dt || 0); this.glim = 1-.54*o; U.uIndoorCol.value.set(1, .93-.09*o, .82-.18*o); } this.shear(); if (dt > 0) try { this.lifts.update(dt); this.hours.update(dt); this.folk.update(dt); this.acts.update(dt); this.noise.update(dt); } catch (x) { if (this.told !== x.message) console.error('rooms:', x); this.told = x.message; }
  }
  /** an error in one shop closes that shop and nothing else */
  fail(R, x) { console.error(`rooms: ${R.kind} ${R.id}`, x); this.job = null; R.e.bad = true; R.cols ||= []; R.by ||= []; this.down(R); }
  /** doors that swing open for whoever comes, shadows under feet */
  life(R, dt, P) {
    const u = R.mat.u, L = this.g.people.near; let n = 0; R.lit = damp(R.lit, R.dark > this.g.time ? .04 : R.open ? 1 : 0, R.dark > this.g.time ? 9 : 2.2, dt || .016); if (R.dusk || R.mood) R.mood = damp(R.mood || 0, R.dusk, 1.2, dt || 0); this.lamps(R); const F = u.uFt.value, foot = (x, y, z) => { const a = into(R.p, x, y, z); if (a[2] < .3 && a[2] > -R.d && Math.abs(a[0]) < R.w/2 && Math.abs(a[1]) < .5) { if (n < FEET) F[n++].set(a[0], a[2], 1); } for (const d of R.doors) if (Math.abs(a[0]-(d.a+d.b)/2) < (d.b-d.a)/2+(d.run ? .9 : .55) && Math.abs(a[2]) < (d.run ? 1.7 : 1.05) && Math.abs(a[1]) < 1) d.want = 1; };
    for (const d of R.doors) d.want = 0; { const a = into(R.p, P.x, P.y, P.z); u.uMe.value.set(a[0], a[2], !this.g.player.car && a[2] < .6 && a[2] > -R.d && Math.abs(a[0]) < R.w/2 ? 1 : 0); } if (!this.g.player.car) foot(P.x, P.y, P.z); for (const p of L) if (dist2(p.x, p.z, R.x, R.z) < 150) foot(p.x, p.y ?? R.y, p.z); for (; n < FEET; n++) F[n].z = 0; R.doors.forEach((d, i) => { if (d.out) { u.uDoor.value[i].set(d.x, d.z, 0, 9e3); return; } if (d.lift) d.want = R.lift?.want || 0; else if (d.flap) d.want = R.m.lanes[d.flap-1].want; d.ang = damp(d.ang, d.want && !R.locked ? d.run ? 1 : 1.45 : 0, d.want ? 6 : 2.6, dt || .016); const v = u.uDoor.value[i]; if (d.run) { v.z = 0; v.w = d.ang*d.run; } else v.z = d.ang*d.dir; });
  }
}
