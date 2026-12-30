// When it is over: volunteers who pile up the signs and flags of those who go home, technicians who carry the loudspeakers from the stage to a lorry.
import { THREE, Geo } from '../render/shared.js';
import { damp, dampAngle, dist2, hash } from '../core/util.js';
import { gear } from '../missions/props.js';
import { Car } from '../actors/cars.js';
const N = 30, LOAD = [['mi_speaker','chest',[0,-.12,.34]]], SIGNS = [['mi_signs','chest',[0,-.10,.34]]], COL = [[.92,.92,.90],[.90,.90,.88],[.09,.22,.56],[.70,.09,.08],[.94,.80,.16],[.10,.10,.11]], rnd = Math.random;
export class After {
  constructor(r) { this.r = r; this.g = r.g; this.P = []; this.H = []; this.car = null; this.on = false; this.t = 0; }
  /** a heap of signs that grows board by board */
  heap(x, z) {
    const g = this.g, y = this.r.crowd.level(x, z), G = new Geo(); for (let i = 0; i < N; i++) { const h = i < 22 ? .012+i*.016 : .30, w = hash(i, 1)*6.28, c = Math.cos(w), s = Math.sin(w), X = (hash(i, 2)-.5)*.34, Z = (hash(i, 3)-.5)*.30, a = .36+hash(i, 4)*.10, b = .25+hash(i, 5)*.06, q = (u, v) => [X+u*c+v*s, h+(i < 22 ? 0 : u*.5), Z-u*s+v*c], k = COL[Math.floor(hash(i, 6)*COL.length)]; G.quad(q(-a, b), q(a, b), q(a, -b), q(-a, -b), k, 0); G.quad(q(-a, -b), q(a, -b), q(a, b), q(-a, b), k, 0); G.bar(q(-.1, -b), q(.1, b+.85), .011, [.72,.58,.38], 0, 4); }
    const m = new THREE.Mesh(G.build(), g.landmarks.mat('plain')); m.position.set(x, y, z); m.castShadow = true; g.R.scene.add(m); return { m, x, y, z, n:0, k:(m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count)/N };
  }
  one(id, x, z, yaw, o = {}) { const g = this.g, B = g.bodies, av = B.av[id]?.slots ? B.av[id] : B.ready.find(a => a.sex === (o.sex || 'm') && a.tintable) || B.ready[0]; if (!av) return null; const p = g.people.add(av, { state:'sit' }); p.x = x; p.z = z; p.y = this.r.crowd.level(x, z); p.yaw = yaw; p.keep = true; p.wear = [...(o.wear || [])]; if (o.tint) p.k = { ...p.k, tint:o.tint }; p.next = g.people.time+2+rnd()*6; p.brain = (q, dt) => { if (q.state !== 'sit') { q.brain = null; q.keep = false; q.wear = []; return; } o.brain(q, dt); }; this.P.push(p); return p; }
  /** people start to leave: two heaps near the screens that are nearest to the player, each beside one of the lanes along which they walk away */
  begin() {
    if (this.on || this.r.bare) return; this.on = true; gear(this.g.bodies); const r = this.r, C = r.crowd, c = this.g.player.pos, ok = (x, z) => { for (let a = -1; a <= 1; a += .5) for (let b = -1; b <= 1; b += .5) if (C.free(x+a, z+b) !== 1 && C.free(x+a, z+b) !== 2) return false; return true; };
    for (const [i, q] of [...r.mastL].filter(q => q.f > 0).sort((a, b) => Math.abs(a.x-c.x)-Math.abs(b.x-c.x)).slice(0, 2).entries()) { let s = null; for (const z of i ? [-50.2,-76.4] : [-76.4,-50.2]) { for (const dx of [3, -3, 6, -6, 9, -9, 12, -12]) if (ok(q.x+dx, z)) { s = [q.x+dx, z]; break; } if (s) break; } if (!s) continue; const h = this.heap(...s); this.H.push(h); h.n = 3; this.grow(h);
      this.one('female_adult_13', h.x+.95, h.z+.35, Math.PI*.4, { sex:'f', brain:(p, dt) => this.call(p, dt, h) })?.act('wave_1'); this.one('male_adult_20', h.x-.72, h.z-.30, 1.1, { brain:(p, dt) => this.pack(p, dt, h) })?.act('crouch_idle'); }
  }
  grow(h) { h.m.geometry.setDrawRange(0, Math.min(N, h.n)*h.k); }
  /** she calls out to those who pass by */
  call(p, dt, h) { p.v = 0; const T = this.g.people.time; if (p.d2 < 13*13 && T > p.next && p.say < T) { p.next = T+6+rnd()*8; p.act(rnd() < .5 ? 'talk_excited' : 'wave_1', { fade:.3 }); p.bark('p_signs'); const c = this.g.player.pos; if (rnd() < .5) p.yaw0 = Math.atan2(c.x-p.x, c.z-p.z); } if (p.yaw0 !== undefined) p.yaw = dampAngle(p.yaw, p.yaw0, 3, dt); }
  /** he sorts them, gets up now and then with a bundle in his arms */
  pack(p, dt, h) { p.v = 0; const T = this.g.people.time; if (T > (p.turn || 0)) { p.turn = T+5+rnd()*7; p.up = !p.up; p.wear = p.up && h.n > 5 ? [...SIGNS] : []; p.act(p.up ? (h.n > 5 ? 'carry' : 'idle_look_around') : 'crouch_idle', { fade:.4 }); } if (p.d2 < 13*13 && T > p.next && p.say < T) { p.next = T+11+rnd()*12; p.bark('p_signs'); } }
  /** the lorry stands behind the stage, out of the way of those who go to the station; three men carry */
  crew() {
    const g = this.g, r = this.r, S = r.stage, C = g.cars, at = (x, z) => { const q = S.at(x, 0, z); return [q[0], q[2]]; }, [x, z] = at(-6, -27); if (r.course.seen(x, z, 110) || r.mastL.some(q => dist2(q.x, q.z, x, z) < 40) || !g.look.has('truck')) return; const c = new Car('truck', { x, z, yaw:Math.PI/2, c1:[.93,.93,.92], dirt:.1 }); C.ground(c); C.loose.push(c); r.edge.cars.push(c); this.car = c; const A = at(-6.05, -9.4), B = at(-6.05, -22.6);
    for (let i = 0; i < 3; i++) { const o = (i-1)*.95; this.one(['construction_male_07','male_adult_18','male_adult_11'][i], A[0]+(B[0]-A[0])*i/3, A[1]+o, Math.PI/2, { tint:[.04,.04,.045,1], brain:(p, dt) => this.carry(p, dt, [A[0], A[1]+o], [B[0], B[1]+o]) }); }
  }
  carry(p, dt, A, B) {
    const T = this.g.people.time, w = p.load ? B : A, dx = w[0]-p.x, dz = w[1]-p.z, d = Math.hypot(dx, dz); if (p.till > T) { p.v = 0; return; } if (p.till) { p.till = 0; p.load = !p.load; p.wear = p.load ? [...LOAD] : []; p.act(null, { fade:.25 }); if (p.load) p.hold('carry_walk', 'arms'); else p.hold(null); return; }
    if (d < .25) { p.v = 0; p.till = T+(p.load ? 1.1 : 1.7)+rnd(); p.act(p.load ? 'carry' : 'crouch_idle', { fade:.25 }); return; } const v = p.load ? .95 : 1.3, k = Math.min(1, v*dt/d); p.x += dx*k; p.z += dz*k; p.y = damp(p.y, this.r.crowd.level(p.x, p.z), 8, dt); p.v = damp(p.v, v, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 6, dt);
  }
  /** those who pass a heap put down what they carry */
  update(dt) {
    if (!this.on || (this.t -= dt) > 0) return; this.t = .35; const C = this.r.crowd, Q = C.QC; for (const h of this.H) { const m = C.find(h.x, h.z, 3.4, Q); for (let i = 0; i < m; i++) { const a = Q.i[i]; if (C.bi[a] < 0 || C.st[a] !== 3 || rnd() > .3) continue; C.drop(a); h.n++; this.grow(h); } }
    if (this.r.phase === 'after' && !this.car && (this.ct = (this.ct || 0)-.35) < 0) { this.ct = 2; this.crew(); }
  }
  clear() { for (const p of this.P) if (!p.gone) this.g.people.remove(p); this.P = []; for (const h of this.H) { h.m.removeFromParent(); h.m.geometry.dispose(); } this.H = []; this.car = null; this.on = false; }
}
