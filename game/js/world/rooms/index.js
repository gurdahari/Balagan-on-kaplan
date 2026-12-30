// Rooms behind the shop fronts. Near the player every shop gets its real room: built from its kind and number in slices of a millisecond or two, then the painted room of the front
// is taken out, the wall opens and one walks in through the door. A few exist at a time; behind the player they go again. docs/ROOMS.md
import { THREE, U } from '../../render/shared.js';
import { damp, clamp, dist2 } from '../../core/util.js';
import { GR } from '../../phys/world.js';
import { Signs } from '../signs.js';
import { Plan, out, into } from './plan.js';
import { Make, Ways } from './make.js';
import { roomMaterials, goodsReady, LAMPS, FEET } from './mat.js';
import { KIND } from './kinds.js';
/** r = distance of the first and last room, n = at once, q = how fine the goods are, ms = time to build per frame */
const LEVEL = { low:{ r:17, n:4, q:.6, ms:1.6 }, medium:{ r:22, n:6, q:.8, ms:1.8 }, high:{ r:28, n:8, q:1, ms:2 }, ultra:{ r:36, n:12, q:1, ms:2.5 } };
const SP = new THREE.Sphere(), V = new THREE.Vector3();
export class Rooms {
  constructor(g) {
    this.g = g; this.lv = LEVEL[g.R.preset] || LEVEL.medium; this.plan = new Plan(g.buildings); this.list = []; this.pool = []; this.group = new THREE.Group(); this.group.name = 'rooms'; g.R.scene.add(this.group); this.t = 0; this.job = null; this.ready = false; goodsReady.then(() => { this.ready = true; }); this.stats = { up:0, built:0, ms:0, max:0 };
  }
  // ------------------------------------------------------------------ which rooms
  /** every quarter of a second: the nearest shops get a room, far ones lose it */
  scan() {
    const P = this.g.player.pos, c = this.g.R.cam.position, r = this.lv.r, L = this.near ||= []; L.length = 0; this.plan.near(P.x, P.z, r+8, (e, d) => { if (Math.abs(e.unit.y-P.y) > 6 || !KIND[e.kind] || !this.plan.of(e)) return; const p = e.plan, a = into(p, P.x, P.y, P.z), dx = Math.max(Math.abs(a[0])-p.w/2, 0), dz = a[2] > 0 ? a[2] : a[2] < -p.d ? -p.d-a[2]+6 : 0; e.dist = Math.hypot(dx, dz)+(a[2] > 0 || a[2] < -p.d || dx > 0 ? 0 : -50); L.push(e); });
    L.sort((a, b) => a.dist-b.dist); const n = Math.min(L.length, this.lv.n); for (let i = 0; i < n; i++) L[i].want = L[i].dist < r; for (const e of L.slice(n)) e.want = false;
    for (let i = this.list.length-1; i >= 0; i--) { const R = this.list[i], e = R.e; if (!L.includes(e)) e.dist = 99; if (R !== this.at && (e.dist > r+5 || !e.want && this.list.length >= this.lv.n && L[n-1]?.want && !L[n-1].room)) this.down(R); }
    if (!this.job && this.ready) for (let i = 0; i < n; i++) if (L[i].want && !L[i].room && this.list.length < this.lv.n) { this.start(L[i]); break; }
  }
  start(e) { const p = e.plan, R = { id:e.id, e, p, kind:e.kind, unit:e.u, B:e.B, x:p.x, z:p.z, y:p.y, w:p.w, d:p.d, h:p.h, yaw:p.yaw, q:this.lv.q, up:false, doors:[], names:[e.u.he || e.u.en, e.u.en || e.u.he], at:(u, v, y = 0) => out(p, u, y, -v), in:(x, y, z) => { const a = into(p, x, y, z); return a[2] < -.12 && a[2] > -p.d && Math.abs(a[0]) < p.w/2 && a[1] > -.3 && a[1] < p.h; } }; e.room = R; this.job = { R, it:this.build(R) }; }
  /** makes the room in slices */
  *build(R) {
    const { g } = this, { e, p } = R, m = R.m = new Make(p, e, R.q); yield* KIND[e.kind](m); yield; m.grid(); R.ways = new Ways(m); yield;
    const G = m.g, L = m.l, n = G.n; for (let i = 0; i < n; i += 1500) { G.light(i, Math.min(n, i+1500), m.lamps, m.wins, m.amb); yield; } L.light(0, L.n, m.lamps, m.wins, m.amb); yield;
    const M = R.mat = this.pool.pop() || roomMaterials(g), u = M.u, o = R.o = new THREE.Group(); o.position.set(p.x, p.y, p.z); o.rotation.y = p.yaw; o.updateMatrixWorld(true); o.matrixWorldAutoUpdate = o.matrixAutoUpdate = false; const add = (geo, mat, order) => { const q = new THREE.Mesh(geo, mat); q.matrixAutoUpdate = false; q.matrixWorld.copy(o.matrixWorld); q.matrixWorldAutoUpdate = false; q.renderOrder = order; geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, p.h/2, -p.d/2), Math.hypot(p.w, p.h, p.d)/2+.3); o.add(q); return q; };
    const S0 = yield* G.build(); R.solid = add(S0.geo, M.solid, 0); R.fix = S0.fix; R.all = G.m; yield; if (L.m) R.glass = add((yield* L.build()).geo, M.glass, 900); R.tris = (G.m+L.m)/3; yield;
    if (m.words.length && Signs.ok) { const T = new Signs(); for (const [x, y, z, yaw, s, font, H, max, col, st] of m.words) { const q = out(p, x, y, z); T.text([q[0], q[1], q[2], yaw+p.yaw, 0], font, s, 0, 0, H, max, col, st); R.tris += s.length*2; } R.letters = T.build(1).filter(Boolean); for (const q of R.letters) { q.renderOrder = 901; } } yield;
    u.uR.value.set(p.w/2, p.h, p.d, 1); u.uRW.value.setRGB(...m.uRW); u.uRF.value.setRGB(...m.uRF); u.uRC.value.setRGB(...m.uRC); u.uLc.value.setRGB(...m.lampCol); const W = m.wins, X = [0, 4, 8].filter(i => i < W.length); u.uWin.value.set(Math.min(...X.map(i => W[i])), Math.max(...X.map(i => W[i+2])), Math.min(...X.map(i => W[i+1])), Math.max(...X.map(i => W[i+3]))); for (let i = 0; i < LAMPS; i++) { const k = i*5; u.uLp.value[i].set(m.lamps[k] || 0, m.lamps[k+2] || 0, i*5 < m.lamps.length ? Math.min(1, m.lamps[k+3]) : 0); } for (const f of u.uFt.value) f.z = 0; R.doors = m.doors; for (let i = 0; i < 4; i++) { const d = m.doors[i]; u.uDoor.value[i].set(d ? d.x : 0, d ? d.z : 0, 0, 0); }
    yield; this.solid(R); yield; for (;;) { if (p.holes.every(h => g.facades.front(h.G))) break; yield 'wait'; }
    for (const h of p.holes) { const [a, i] = g.facades.front(h.G); g.facades.mask(e.B, a, i, h.F.out); g.buildings.gate(h.G, true); h.G.room = R; } this.group.add(o); if (R.letters) for (const q of R.letters) this.group.add(q); R.up = true; this.list.push(R); this.zone(R); this.g.emit('room', R, 'up');
  }
  /** light, sound and name of the place for everything else (inside.js, camera, voices) */
  zone(R) { const p = R.p, X = [[-1,0],[1,0],[-1,1],[1,1]].map(([a, b]) => out(p, a*p.w/2, 0, -b*p.d)), x = X.map(q => q[0]), z = X.map(q => q[2]); R.zone = { name:'room', indoor:true, room:R, sound:'lobby room', L:{ id:'room', names:R.names, h:p.y, x:p.x, z:p.z }, box:[Math.min(...x), p.y-.3, Math.min(...z), Math.max(...x), p.y+p.h, Math.max(...z)], in:R.in }; this.g.landmarks.zones.unshift(R.zone); }
  /** colliders: walls, floor and ceiling stop the camera, furniture only bodies */
  solid(R) { const { phys } = this.g, p = R.p; R.cols = []; for (const q of R.m.hits) { const c = out(p, q.x, q.y, q.z), b = phys.box(c[0], c[1], c[2], q.hx, q.hy, q.hz, p.yaw+q.yaw, { groups:q.shell ? GR.static : GR.thin, tag:'room' }); b.room = R; b.mat = q.mat; if (q.shell) b.shell = true; R.cols.push(b); } }
  /** takes a room away again */
  down(R) {
    const { g } = this, i = this.list.indexOf(R); if (i >= 0) this.list.splice(i, 1); if (this.job?.R === R) this.job = null; if (R.up) { for (const h of R.p.holes) { const f = g.facades.front(h.G), k = f && f[0]*4096+f[1]; if (f) g.facades.mask(R.B, f[0], f[1], 0); else R.B.mask?.clear(); g.buildings.gate(h.G, false); h.G.room = null; } this.g.emit('room', R, 'down'); }
    if (R.zone) { const Z = g.landmarks.zones, k = Z.indexOf(R.zone); if (k >= 0) Z.splice(k, 1); R.zone = null; }
    R.up = false; for (const c of R.cols || []) g.phys.w.removeCollider(c, false); R.cols = null; if (R.o) { this.group.remove(R.o); R.solid?.geometry.dispose(); R.glass?.geometry.dispose(); } for (const q of R.letters || []) { this.group.remove(q); const h = q.geometry; for (const k of ['position','normal','uv']) h.deleteAttribute(k); h.setIndex(null); h.dispose(); } if (R.mat) this.pool.push(R.mat); R.mat = null; R.e.room = null;
  }
  /** room that contains a point */
  of(x, y, z) { for (const R of this.list) if (R.in(x, y, z)) return R; return null; }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    const g = this.g; if (!g.player || !g.facades?.K) return; if ((this.t -= dt || .016) <= 0) { this.t = .25; this.scan(); }
    if (this.job) { const t0 = performance.now(), lim = this.fast ? 1e9 : this.lv.ms; let r; do { const a = performance.now(); r = this.job.it.next(); const b = performance.now()-a; if (b > this.stats.max) this.stats.max = b; } while (!r.done && r.value !== 'wait' && performance.now()-t0 < lim); this.stats.ms = performance.now()-t0; if (r.done) { this.stats.built++; this.job = null; } }
    const P = g.player.pos, c = g.R.cam.position; this.at = null; for (const R of this.list) { const a = into(R.p, c.x, c.y, c.z); R.o.visible = a[2] > -.3 || Math.abs(a[0]) < R.w/2+.1 && a[2] > -R.d-.1; if (R.letters) for (const q of R.letters) q.visible = R.o.visible && dist2(c.x, c.z, R.x, R.z) < 26*26; if (R.in(P.x, P.y+.5, P.z)) this.at = R; this.life(R, dt, P); }
  }
  /** doors that swing open for whoever comes, shadows under feet */
  life(R, dt, P) {
    const u = R.mat.u, L = this.g.people.near; let n = 0; const F = u.uFt.value, foot = (x, y, z) => { const a = into(R.p, x, y, z); if (a[2] < .3 && a[2] > -R.d && Math.abs(a[0]) < R.w/2 && Math.abs(a[1]) < .5) { if (n < FEET) F[n++].set(a[0], a[2], 1); } for (const d of R.doors) if (Math.abs(a[0]-(d.a+d.b)/2) < (d.b-d.a)/2+.55 && Math.abs(a[2]) < 1.05 && Math.abs(a[1]) < 1) d.want = 1; };
    for (const d of R.doors) d.want = 0; if (!this.g.player.car) foot(P.x, P.y, P.z); for (const p of L) if (dist2(p.x, p.z, R.x, R.z) < 150) foot(p.x, p.y ?? R.y, p.z); for (; n < FEET; n++) F[n].z = 0; R.doors.forEach((d, i) => { d.ang = damp(d.ang, d.want && !R.locked ? 1.45 : 0, d.want ? 6 : 2.6, dt || .016); u.uDoor.value[i].z = d.ang*d.dir; });
  }
}
