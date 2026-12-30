// Where a scene can happen: free tables, benches, stops, entrances, shop doors, kerbs, parked cars, squares near the player; what the camera can see of it; who passes by.
// A place is a small frame: `side` along the wall or kerb (to the left of somebody who looks out), `out` away from it, yaw 0 looks out.
import { clamp, dist2 } from '../core/util.js';
import { GR } from '../phys/world.js';
import { Buildings } from '../world/buildings.js';
import { Dining } from '../world/dining.js';
const PAVED = new Set([2,3,4,8,12,34,35]), ROAD = new Set([0,1,32]), GREEN = new Set([5,6,7]), R = Math.random;
const FOOD = { cafe:/^(cafe|bakery|sweet|juice|deli|gelato)$/, bar:/^(bar|wine)$/, food:/^(rest|italian|pizza|burger|grill|fish|asian|street|falafel|hummus|shawarma)$/ };
export const KINDS = ['cafe','bar','food','bench','stop','door','shop','kerb','car','pavement','square','park','balcony','rally'];
export class Stage {
  constructor(g) { this.g = g; this.doors = new Map(); this.units = null; }
  // ------------------------------------------------------------------ the eye
  /** could the player see somebody who stands there? */
  seen(x, y, z, far = 90) { const e = this.g.R.cam.matrixWorld.elements, dx = x-e[12], dy = y+1.2-e[13], dz = z-e[14], d = Math.hypot(dx, dy, dz) || 1; if (d > far) return false; const f = -(dx*e[8]+dy*e[9]+dz*e[10]); if (f < d*.40 && d > 2.5) return false; return this.g.phys.cast(e[12], e[13], e[14], dx/d, dy/d, dz/d, d-.5, GR.cam) === Infinity; }
  y(x, z) { return this.g.city.T(x, z)+.14; }
  /** nothing stands within r of this point: eight feelers at the height of the knees and the chest */
  free(x, z, r) { const y = this.y(x, z); for (let i = 0; i < 8; i++) { const a = i*.7854, s = Math.sin(a), c = Math.cos(a); if (this.g.phys.cast(x, y+.45, z, s, 0, c, r) !== Infinity || i%2 && this.g.phys.cast(x, y+1.2, z, s, 0, c, r) !== Infinity) return false; } return true; }
  /** a straight way for a person from a to b */
  clear(x0, z0, x1, z1) { const d = Math.hypot(x1-x0, z1-z0); return d < .2 || this.g.phys.cast(x0, this.y(x0, z0)+.5, z0, (x1-x0)/d, 0, (z1-z0)/d, d) === Infinity; }
  // ------------------------------------------------------------------ places
  frame(kind, x, z, nx, nz, o = {}) { const P = { kind, x, z, nx, nz, ux:nz, uz:-nx, yaw:Math.atan2(nx, nz), y:this.y(x, z), seats:[], ...o }; return P; }
  /** a mark [side, out, yaw] of a place in the world */
  at(P, m) { return [P.x+P.ux*m[0]+P.nx*(m[1] || 0), P.z+P.uz*m[0]+P.nz*(m[1] || 0), m[2] === undefined ? undefined : P.yaw+m[2]]; }
  /** the best place of one of these kinds around the player. o: { r0, r1, seats, unit, room, hidden, dir:[x,z] }; null = none now */
  find(kinds, o) {
    const g = this.g, p = g.player.pos, L = this.L = []; this.o = o; this.px = p.x; this.pz = p.z; for (const k of kinds) this[k]?.(o);
    L.sort((a, b) => b.w-a.w); let n = 0; for (const q of L) { if (++n > 14) break; const P = q.f(); if (!P) continue; if (o.hidden && this.seen(P.x, P.y, P.z)) continue; if (Math.abs(P.y-g.player.pos.y) > 7) continue; return P; } return null;
  }
  /** a candidate: near the wanted distance, rather where the player is heading */
  put(x, z, f, k = 0) { const o = this.o, dx = x-this.px, dz = z-this.pz, d = Math.hypot(dx, dz); if (d < o.r0 || d > o.r1) return; const m = (o.r0+o.r1)*.45; this.L.push({ w:k+R()*.7-Math.abs(d-m)/(o.r1-o.r0)+(o.dir ? (dx*o.dir[0]+dz*o.dir[1])/d*.9 : 0), f }); }
  dine(kind, o) { const g = this.g, T = g.people.time, h = g.sky.hours, re = FOOD[kind]; g.dining.near(this.px, this.pz, o.r1, t => { if (!re.test(t.kind) || t.shut > T || t.held > T || t.seats.length < (o.seats || 1) || Dining.busy(t.kind, h) < .04 || t.seats.some(s => s.occ > 0) || o.unit && !o.unit.test(t.kind)) return; this.put(t.x, t.z, () => this.frame(kind, t.x, t.z, t.unit.nx, t.unit.nz, { y:t.y, tb:t, seats:t.seats, unit:t.unit })); }); }
  cafe(o) { this.dine('cafe', o); } bar(o) { this.dine('bar', o); } food(o) { this.dine('food', o); }
  bench(o) { for (const b of this.g.people.benches) { if (b.occ > 0 || Math.abs(b.x-this.px) > o.r1 || Math.abs(b.z-this.pz) > o.r1) continue; this.put(b.x, b.z, () => { const s = Math.sin(b.yaw), c = Math.cos(b.yaw); if (!this.clear(b.x+s*.6, b.z+c*.6, b.x+s*2.2, b.z+c*2.2)) return null; const P = this.frame('bench', b.x, b.z, s, c, { bench:b }); P.seats = [.44, -.44].map(q => ({ x:b.x+P.ux*q+s*.02, z:b.z+P.uz*q+c*.02, y:b.y-.08, yaw:b.yaw, h:0, occ:0, bench:b })); return P; }); } }
  stop(o) { for (const b of this.g.people.stops) if (Math.abs(b.x-this.px) < o.r1 && Math.abs(b.z-this.pz) < o.r1) this.put(b.x, b.z, () => (b.occ || 0) > 1 ? null : this.frame('stop', b.x+Math.sin(b.yaw)*.5, b.z+Math.cos(b.yaw)*.5, Math.sin(b.yaw), Math.cos(b.yaw), { stop:b })); }
  /** entrance of a house: computed once per house */
  entry(B) { let d = this.doors.get(B); if (d !== undefined) return d; d = null; if (!B.skip && !B.lm && !B.site && (B.play || B.house)) { const D = this.g.buildings.design(B).door; if (D) { const p = Buildings.on(D.f, D.t, 0); d = { B, x:p[0], z:p[1], nx:p[2], nz:p[3] }; } } this.doors.set(B, d); return d; }
  houses(r, f) { const C = this.g.buildings.cells, x = this.px, z = this.pz, done = new Set(); for (let i = Math.floor((x-r)/64); i <= Math.floor((x+r)/64); i++) for (let j = Math.floor((z-r)/64); j <= Math.floor((z+r)/64); j++) for (const B of C.get(i*4096+j) || []) if (!done.has(B)) { done.add(B); f(B); } }
  /** how far the paved ground reaches in front of a wall */
  depth(x, z, nx, nz, max = 6) { const G = this.g.ground, y = this.g.city.T(x+nx*.6, z+nz*.6); let d = .5; for (; d < max; d += .4) if (!PAVED.has(G.surface(x+nx*d, z+nz*d)) || Math.abs(this.g.city.T(x+nx*d, z+nz*d)-y) > .35) break; return d; }
  open(P, need) { return this.depth(P.x, P.z, P.nx, P.nz) > need && this.free(P.x+P.nx*(this.o.room || 1.1), P.z+P.nz*(this.o.room || 1.1), Math.min(1, this.o.room || .85)); }
  door(o) { this.houses(o.r1, B => { if (Math.abs(B.x-this.px) > o.r1+30 || Math.abs(B.z-this.pz) > o.r1+30) return; const d = this.entry(B); if (d) this.put(d.x, d.z, () => { const P = this.frame('door', d.x, d.z, d.nx, d.nz, { B }); return this.open(P, 1.9) ? P : null; }); }); }
  shop(o) { this.units ||= this.index(); const c = q => this.units.get(q) || []; for (let i = Math.floor((this.px-o.r1)/32); i <= Math.floor((this.px+o.r1)/32); i++) for (let j = Math.floor((this.pz-o.r1)/32); j <= Math.floor((this.pz+o.r1)/32); j++) for (const u of c(i*8192+j)) { if (!u.u.open || (o.unit ? !o.unit.test(u.u.kind) : /^(rent|office|clinic|bank)$/.test(u.u.kind))) continue; this.put(u.x, u.z, () => { const P = this.frame('shop', u.x, u.z, u.nx, u.nz, { unit:u }); return this.open(P, 1.9) ? P : null; }); } }
  index() { const M = new Map(); for (const u of this.g.buildings.units) { const k = Math.floor(u.x/32)*8192+Math.floor(u.z/32); (M.get(k) || M.set(k, []).get(k)).push(u); } return M; }
  /** stretches of pavement: f(edge, metres along it) */
  walks(r, n, f) { const G = this.g.graph, L = []; for (let i = Math.floor((this.px-r)/32); i <= Math.floor((this.px+r)/32); i++) for (let j = Math.floor((this.pz-r)/32); j <= Math.floor((this.pz+r)/32); j++) { const q = G.pcell.get(G.key(i*32+16, j*32+16)); if (q) L.push(...q); } for (let k = 0; k < n && L.length; k++) { const a = L[Math.floor(R()*L.length)], N = G.pn[a]; if (!N.e.length || Math.abs(G.levelAt(N.x, N.z)) > .4) continue; const e = N.e[Math.floor(R()*N.e.length)]; if (e.t) continue; const E = this.g.people.edge(a, e.to, e); if (E.len < 4) continue; f(E, E.len*(.25+R()*.5)); } }
  /** which side the road is on: 1 | -1 | 0, and how far */
  road(x, z, nx, nz, max = 6) { const G = this.g.ground; for (let d = .8; d < max; d += .5) for (const s of [1, -1]) if (ROAD.has(G.surface(x+nx*d*s, z+nz*d*s))) return [s, d]; return [0, max]; }
  pavement(o) { this.walks(o.r1, 26, (E, s) => { const x = E.x+E.dx*s, z = E.z+E.dz*s; this.put(x, z, () => { const [q, d] = this.road(x, z, E.nx, E.nz), k = q || 1, nx = E.nx*k, nz = E.nz*k; for (const m of [-.9, .7, -.3, 1.3]) { if (m > d-1) continue; const X = x+nx*m, Z = z+nz*m; if (PAVED.has(this.g.ground.surface(X, Z)) && this.free(X, Z, o.room || 1.05)) return this.frame('pavement', X, Z, nx, nz, { edge:E }); } return null; }); }); }
  kerb(o) { this.walks(o.r1, 30, (E, s) => { const x = E.x+E.dx*s, z = E.z+E.dz*s; this.put(x, z, () => { const [q, d] = this.road(x, z, E.nx, E.nz, 4.5); if (!q || d < 1.1) return null; const nx = E.nx*q, nz = E.nz*q, X = x+nx*(d-.9), Z = z+nz*(d-.9); return PAVED.has(this.g.ground.surface(X, Z)) && this.free(X, Z, o.room || .95) ? this.frame('kerb', X, Z, nx, nz, { edge:E, road:.9 }) : null; }); }); }
  /** beside a parked car: looks at the car from the pavement */
  car(o) { const C = this.g.cars; C.nearParked(this.px, this.pz, o.r1, c => { if (c.gone || c.v || !/sedan|hatch|suv|mini|taxi|van|coupe|city/.test(c.type) && !this.g.look.model(c.type)?.doors?.length) return; if (R() > .35) return; this.put(c.x, c.z, () => { const G = this.g.ground, w = this.g.look.model(c.type).wid/2+.75, lx = Math.cos(c.yaw), lz = -Math.sin(c.yaw); for (const s of [1, -1]) { const X = c.x+lx*w*s, Z = c.z+lz*w*s; if (PAVED.has(G.surface(X, Z)) && PAVED.has(G.surface(X+lx*s, Z+lz*s)) && this.free(X+lx*s*.55, Z+lz*s*.55, .8)) return this.frame('car', X+lx*s*.35, Z+lz*s*.35, -lx*s, -lz*s, { car:c }); } return null; }); }); }
  /** room on every side, no road close by */
  square(o) { this.walks(o.r1, 30, (E, s) => { const x = E.x+E.dx*s, z = E.z+E.dz*s; this.put(x, z, () => this.around(x, z, 5.5, PAVED) && this.free(x, z, o.room || 2) ? this.frame('square', x, z, E.nx, E.nz, { edge:E }) : null); }); }
  park(o) { this.walks(o.r1, 34, (E, s) => { const x = E.x+E.dx*s, z = E.z+E.dz*s; this.put(x, z, () => { const G = this.g.ground; let n = 0; for (let i = 0; i < 8; i++) if (GREEN.has(G.surface(x+Math.sin(i*.785)*4, z+Math.cos(i*.785)*4))) n++; return n > 2 && this.free(x+E.nx*.9, z+E.nz*.9, o.room || .9) ? this.frame('park', x+E.nx*.9, z+E.nz*.9, -E.nx, -E.nz, { edge:E }) : null; }); }); }
  around(x, z, r, S) { const G = this.g.ground, y = this.g.city.T(x, z); for (let i = 0; i < 8; i++) for (const k of [.55, 1]) { const X = x+Math.sin(i*.785)*r*k, Z = z+Math.cos(i*.785)*r*k; if (!S.has(G.surface(X, Z)) || Math.abs(this.g.city.T(X, Z)-y) > .5) return false; } return true; }
  /** at the edge of the rally, where there is still room */
  rally(o) { const C = this.g.rally; if (!C?.on) return; this.walks(o.r1, 40, (E, s) => { const x = E.x+E.dx*s, z = E.z+E.dz*s, c = C.crowd; if (c.inside(x, z)) return; let near = false; for (let i = 0; i < 8 && !near; i++) near = c.inside(x+Math.sin(i*.785)*13, z+Math.cos(i*.785)*13); if (near) this.put(x, z, () => { const [q] = this.road(x, z, E.nx, E.nz), k = q || 1; for (const m of [-.8, .8, 0]) if (this.free(x+E.nx*k*m, z+E.nz*k*m, o.room || 1)) return this.frame('rally', x+E.nx*k*m, z+E.nz*k*m, E.nx*k, E.nz*k, { edge:E }); return null; }); }); }
  // ------------------------------------------------------------------ people
  /** a point of the pavement near (x, z) that nobody can see: round the corner */
  /** a point of the pavement about r metres away, rather away from the player */
  away(x, z, r) { const G = this.g.graph, P = this.g.player.pos, L = []; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (const n of G.pcell.get(G.key(x+i*32, z+j*32)) || []) { const N = G.pn[n], d = Math.hypot(N.x-x, N.z-z); if (d > r*.9 && d < r*1.7 && N.e.length && Math.abs(G.levelAt(N.x, N.z)) < .4) L.push([Math.abs(d-r)-.4*Math.hypot(N.x-P.x, N.z-P.z), N]); } return L.sort((a, b) => a[0]-b[0])[0]?.[1] || null; }
  corner(x, z, r0 = 11, r1 = 58) { const G = this.g.graph, L = []; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (const n of G.pcell.get(G.key(x+i*32, z+j*32)) || []) { const N = G.pn[n], d = dist2(N.x, N.z, x, z); if (d > r0*r0 && d < r1*r1 && N.e.length) L.push([d*(.6+R()*.8), N]); } L.sort((a, b) => a[0]-b[0]); let n = 0; for (const [, N] of L) { if (Math.abs(G.levelAt(N.x, N.z)) > .4) continue; if (++n > 22) break; if (!this.seen(N.x, this.y(N.x, N.z), N.z)) return N; } return null; }
  /** which avatars fit a role: sex 'm'|'f'|null, age 'young'|'adult'|'old'|null, look = tags that must be there, 'a|b' = one of them */
  fits(av, q, sex) { const T = av.tags || [], has = t => T.includes(t); if (sex && av.sex !== sex) return false; if (q.av) return q.av.split('|').some(n => av.id.includes(n)); const old = has('older'); if (q.age === 'old' && !old || q.age === 'young' && !has('young') || q.age === 'adult' && old) return false; if (!/police|medic|helmet/.test(q.look || '') && (has('police') || has('medic') || has('riot'))) return false; if (!q.look && (has('worker') && has('hivis') || has('modest') && q.plain)) return false; return !q.look || q.look.split(' ').every(w => w.split('|').some(has)); }
  /** somebody who walks by anyway and could take this role */
  passer(q, sex, x, z, r, used) { let b = null, bd = r*r; const g = this.g, T = g.people.time; for (const p of g.people.near) { if (p.state !== 'walk' || p.keep || p.own || p.brain || p.scene || p.crowd !== undefined || p.edge?.t || p.busy > T || !p.alive || used.has(p) || p.d2 < 9 || p.arms || !this.fits(p.av, q, sex)) continue; const d = dist2(p.x, p.z, x, z); if (d < bd) { bd = d; b = p; } } return b; }
  avatar(q, sex, not) { const L = this.g.bodies.ready.filter(a => this.fits(a, q, sex)), M = L.filter(a => !not.has(a)), K = M.length ? M : L; return K.length ? K[Math.floor(R()*K.length)] : null; }
}
