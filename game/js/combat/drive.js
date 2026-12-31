// Vehicles on duty: ambulance and patrol cars. Far away they slide along the lanes without physics, near the player they are real cars with somebody at the wheel who overtakes, brakes and reverses out of a jam.
import { THREE } from '../render/shared.js';
import { Car } from '../actors/cars.js';
import { GR } from '../phys/world.js';
import { clamp, damp, dampAngle, wrap, dist2, lerp, smooth } from '../core/util.js';
const FR = new THREE.Frustum(), M4 = new THREE.Matrix4(), SP = new THREE.Sphere(), A = {}, D = {}, road = c => c < 2 || c === 35, SIDES = [0, -2.9, 2.9, -5.4];
/** can the camera see a point on the street? */
export const seen = (g, x, z, far = 130) => { const c = g.R.cam; if (dist2(x, z, c.position.x, c.position.z) > far*far) return false; FR.setFromProjectionMatrix(M4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); SP.center.set(x, g.city.T(x, z)+1, z); SP.radius = 2.5; return FR.intersectsSphere(SP); };
/** a free place on a lane between r0 and r1 metres from a point that the camera does not show */
export function lane(g, x, z, r0, r1, big) {
  const G = g.graph, P = g.player.pos; for (let k = 0; k < 26; k++) { const a = Math.random()*6.283, d = r0+Math.random()*(r1-r0), n = G.nearest(x+Math.cos(a)*d, z+Math.sin(a)*d, undefined, 40, l => l.go && !l.low && l.len > 14 && l.cls !== 'service' && l.cls !== 'motorway' && (!big || k > 14 || /primary|secondary|tertiary/.test(l.cls))); if (!n || n.d > 34) continue; const q = G.at(n.l, clamp(n.s, 5, n.l.len-5), n.l.off[0]), e = dist2(q.x, q.z, P.x, P.z); if (e < r0*r0*.6 || Math.abs(q.y-g.city.T(q.x, q.z)) > .6 || seen(g, q.x, q.z)) continue; if (g.cars.traffic.some(c => dist2(c.x, c.z, q.x, q.z) < 81) || g.cars.active.some(c => dist2(c.x, c.z, q.x, q.z) < 64)) continue; return { x:q.x, y:q.y, z:q.z, yaw:q.yaw }; } return null;
}
/** the one of several free places from which the way to a point is shortest */
export function start(g, x, z, r0, r1, big) { let b = null, bl = 1e9; for (let k = 0; k < 6; k++) { const q = lane(g, x, z, r0, r1, big && k < 4); if (!q) continue; const r = g.graph.route(q.x, q.z, x, z, undefined, { x:Math.sin(q.yaw), z:Math.cos(q.yaw) }); if (!r) continue; let l = 0; for (let i = 1; i < r.pts.length; i++) l += Math.hypot(r.pts[i][0]-r.pts[i-1][0], r.pts[i][2]-r.pts[i-1][2]); if (l < bl) { bl = l; b = q; if (l < r1*1.25) break; } } return b; }
export class Driver {
  /** at = place from lane(); o: top speed, drv and mate = people seen inside, siren */
  constructor(g, type, at, o = {}) {
    this.g = g; const c = this.c = new Car(type, { x:at.x, y:at.y, z:at.z, yaw:at.yaw, c1:[.94,.94,.94], dirt:.05, siren:o.siren ?? 1, siren0:Math.random()*9, lights:1, duty:this, drv:o.drv || null, mate:o.mate || null }), m = g.look.model(type); g.cars.loose.push(c); this.top = o.top || 15; this.hw = m.wid/2; this.hl = m.len/2; this.speed = 8; this.path = null; this.s = this.i = this.off = this.offT = this.lat = 0; this.goal = null; this.stop = 7; this.there = false; this.jam = this.back = this.tries = this.at = 0; this.scan = 0; this.free = 1e9; this.fv = 0; this.hunt = null; this.stuck = false;
  }
  get x() { return this.c.v ? this.c.v.x : this.c.x; }
  get z() { return this.c.v ? this.c.v.z : this.c.z; }
  get gone() { return this.c.gone; }
  /** stolen, turned over or burnt: nobody drives it any more */
  get lost() { const c = this.c; return c.gone || !!c.mine || c.owned || c.v && (c.v.up < .3 || c.v.health < .1); }
  /** drive to a point; stop = distance in metres at which it is close enough */
  go(x, z, stop = 7) { const G = this.goal ||= { x:1e9, z:1e9 }; this.stop = stop; if (this.path && dist2(G.x, G.z, x, z) < 16) return; G.x = x; G.z = z; this.there = false; this.plan(); }
  plan() {
    const g = this.g, c = this.c, G = this.goal, y = c.v ? Math.atan2(c.v.fx, c.v.fz) : c.yaw, r = g.graph.route(this.x, this.z, G.x, G.z, undefined, { x:Math.sin(y), z:Math.cos(y) }), E = g.cars.eyes, W = r ? E.path(r, this.x, this.z, E.K.extra(c) > 1.2, this.hw) : [], P = [[this.x, c.y, this.z]], S = [0]; this.ok = 0; for (const p of W) { const q = P[P.length-1], d = Math.hypot(p[0]-q[0], p[2]-q[2]); if (d > 1.2) { P.push(p); S.push(S[S.length-1]+d); } if (W.ok && p === W[W.ok-1]) this.ok = W.ok === W.length ? 1e9 : S[S.length-1]; } if (P.length < 2) { P.push([G.x, g.city.T(G.x, G.z), G.z]); S.push(Math.max(.1, Math.hypot(G.x-this.x, G.z-this.z))); } this.path = P; this.S = S; this.s = this.i = 0; this.at = g.time;
  }
  /** point on the way at s metres from its start */
  pt(s, o) { const P = this.path, S = this.S; let i = Math.min(this.i, P.length-2); while (i < P.length-2 && S[i+1] < s) i++; while (i > 0 && S[i] > s) i--; const p = P[i], q = P[i+1], d = S[i+1]-S[i] || 1, t = clamp((s-S[i])/d); o.dx = (q[0]-p[0])/d; o.dz = (q[2]-p[2])/d; o.x = p[0]+(q[0]-p[0])*t; o.y = p[1]+(q[1]-p[1])*t; o.z = p[2]+(q[2]-p[2])*t; return o; }
  /** speed that fits the bends in front and the end of the way */
  pace() { const L = this.S[this.S.length-1], s = this.s; let v = this.top; this.pt(s+1, A); const a = Math.atan2(A.dx, A.dz); for (let k = 5; k < 44; k += 6) { if (s+k > L) break; this.pt(s+k, D); const b = Math.abs(wrap(Math.atan2(D.dx, D.dz)-a)); if (b > .22) v = Math.min(v, Math.sqrt(lerp(11, 5, clamp(b/1.3))**2+9*Math.max(0, k-5))); } return Math.min(v, Math.sqrt(9*Math.max(0, L-s-this.stop*.6))+.4); }
  step(dt) {
    const g = this.g, c = this.c; if (this.lost || dt <= 0) return; const P = g.player.pos, d2 = dist2(this.x, this.z, P.x, P.z), v = c.v; if (!this.path) return; const end = () => { const L = this.S[this.S.length-1]; return L-this.s < this.stop || dist2(this.x, this.z, this.goal.x, this.goal.z) < this.stop**2; };
    if (!v) { // on rails
      if (d2 < 76*76 && !this.wait) { g.cars.clear(c, .6); c.q = null; if (g.cars.wake(c)) { c.v.setSpeed(this.speed); return; } } const w = end() ? 0 : this.pace()*(d2 > 130*130 ? 1.7 : 1); this.speed += clamp(w-this.speed, -9*dt, 5*dt); // nobody sees how fast it comes from far away
      if (this.speed < .3 && !w) { this.there = true; return; } this.s = Math.min(this.S[this.S.length-1], this.s+this.speed*dt); const p = this.pt(this.s, A); while (this.i < this.path.length-2 && this.S[this.i+1] < this.s) this.i++; c.x = p.x; c.y = p.y; c.z = p.z; c.yaw = dampAngle(c.yaw, Math.atan2(p.dx, p.dz), 7, dt); c.nx = undefined; c.q = null; c.spin = (c.spin || 0)+this.speed*dt/.32; return;
    }
    this.wheel(v, dt, end());
  }
  /** how far the line `o` metres to the right of the way is free: vehicles, people, posts and walls on it. H = drives straight at somebody */
  room(v, o, R, H) {
    this.rv = 0; if (this.free0) return 1e9; const g = this.g, c = this.c, E = g.cars.eyes, W = c.way ||= new Float32Array(30), n = c.wn = Math.min(15, 4+Math.ceil(R/2.4)), F = E.hit; F.d = 1e9; F.v = 0; c.x = v.x; c.z = v.z; W[0] = v.x; W[1] = v.z; const hx = H ? H.x-v.x : 0, hz = H ? H.z-v.z : 0, hd = Math.hypot(hx, hz) || 1;
    if (H) for (let i = 1; i < n; i++) { const k = Math.min(i*2.4, hd)/hd; W[i*2] = v.x+hx*k; W[i*2+1] = v.z+hz*k; }
    else { const sp = Math.max(3, v.vlong), lk = this.look(v.vlong), wb = v.wb, lim = v.lim || .5; let x = v.x, z = v.z, y = Math.atan2(v.fx, v.fz), d = 0; for (let i = 1; i < n; i++) { for (let j = 0; j < 3; j++) { const q = this.pt(this.s+d+lk, D), f = o+(this.off-o)*Math.exp(-2.6*d/sp), dx = q.x-q.dz*f-x, dz = q.z+q.dx*f-z; y += Math.tan(clamp(Math.atan2(2*wb*Math.sin(wrap(Math.atan2(dx, dz)-y)), Math.hypot(dx, dz) || 1), -lim, lim))/wb*.8; x += Math.sin(y)*.8; z += Math.cos(y)*.8; d += .8; } W[i*2] = x; W[i*2+1] = z; } } // the line the car will really drive, corners cut as it cuts them
    for (const a of g.cars.active) if (a !== c && !a.gone && a.v && a !== this.prey && Math.abs(a.v.y-v.y) < 2 && dist2(a.v.x, a.v.z, v.x, v.z) < 1800) E.body(c, a, a.v);
    for (const p of g.people.near) if (!p.gone && !p.inCar && p !== this.prey && Math.abs((p.y ?? v.y)-v.y) < 2) E.see(c, p.x, p.z, 0, 0, .5); const P = g.player; if (!P.car && P !== this.prey && !this.hunt) E.see(c, P.pos.x, P.pos.z, 0, 0, .5);
    if (!(this.pt0 > g.time)) { this.pt0 = g.time+.5; this.posts = E.posts(v.x+v.fx*14, v.z+v.fz*14, 24, v.y); } for (let i = 0, L = this.posts; i < L.length; i += 3) E.see(c, L[i], L[i+1], 0, 0, L[i+2]+.08);
    const y = v.y+.6; for (let i = 0; i < n-1 && i*2.4-this.hl < F.d; i++) { const x = W[i*2], z = W[i*2+1], dx = W[i*2+2]-x, dz = W[i*2+3]-z, L = Math.hypot(dx, dz); if (L < .2) break; let b = 1e9; for (let e = -1; e < 2; e += 2) { const k = e*this.hw*.94/L, t = g.phys.cast(x-dz*k, y, z+dx*k, dx/L, 0, dz/L, L, GR.ray); if (t < b) b = t; } if (b <= L) { const d = Math.max(.05, i*2.4+b-this.hl); if (d < F.d) { F.d = d; F.v = 0; } break; } }
    this.rv = F.v; return F.d;
  }
  /** how far ahead he looks when he steers */
  look(sp) { return 4+Math.max(0, sp)*.44; }
  wheel(v, dt, end) {
    const g = this.g, I = v.input, sp = v.vlong, yaw = Math.atan2(v.fx, v.fz), c = this.c; c.brake = 0; v.engineOn = true; v.parked = false; v.simple = false;
    if (this.back > 0) { this.back -= dt; if (g.phys.cast(v.x-v.fx*this.hl, v.y+.7, v.z-v.fz*this.hl, -v.fx, 0, -v.fz, 1.3, GR.rag, v.body) < 1.2 || v.vlong < -.5 && g.cars.eyes.behind(c) < .7) this.back = 0; v.drive(0, this.back > 0 && v.vlong > -2.4 ? .75 : 0, this.bs, 0); if (this.back <= 0) { this.plan(); I.brake = 1; } return; }
    // where on the way am I?
    { const P = this.path; let b = 1e9, bi = this.i, bs = this.s; for (let i = Math.max(0, this.i-1); i < Math.min(P.length-1, this.i+5); i++) { const p = P[i], q = P[i+1], l = this.S[i+1]-this.S[i], dx = (q[0]-p[0])/l, dz = (q[2]-p[2])/l, t = clamp((v.x-p[0])*dx+(v.z-p[2])*dz, 0, l), ex = v.x-p[0]-dx*t, ez = v.z-p[2]-dz*t, e = ex*ex+ez*ez; if (e < b-.01) { b = e; bi = i; bs = this.S[i]+t; this.lat = -ex*dz+ez*dx; } } this.i = bi; this.s = Math.max(this.s-3, bs); if (b > 14*14 && g.time > this.at+2) this.plan(); }
    if (this.s > this.ok-45 && this.ok < 1e9 && g.time > this.at+3) this.plan(); const p = this.pt(this.s+this.look(sp), A); let tx = p.x-p.dz*this.off, tz = p.z+p.dx*this.off, vt = end ? 0 : this.pace();
    const H = this.hunt; if (H) { const dx = H.x-v.x, dz = H.z-v.z, d = Math.hypot(dx, dz); if (d < 30 && g.phys.cast(v.x, v.y+1.1, v.z, dx/d, 0, dz/d, d) === Infinity) { const t = Math.min(1.1, d/22); tx = H.x+(H.vx || 0)*t; tz = H.z+(H.vz || 0)*t; vt = H.car ? Math.min(this.top, Math.hypot(H.vx || 0, H.vz || 0)+4+d*.35) : Math.sqrt(8*Math.max(0, d-this.stop))+.2; this.direct = true; } else this.direct = false; }
    // overtaking: the line with the most room
    if ((this.scan -= dt) <= 0) { this.scan = .12; const R = 9+Math.max(0, sp)*1.5; let bs = -1e9, bo = 0, bf = 1e9, bv = 0; if (this.direct) { bf = this.room(v, 0, R, H); bv = this.rv; } else for (const o of this.offT ? [this.offT, 0, -2.9, 2.9, -5.4] : SIDES) { if (o) { const q = this.pt(this.s+8, D), S = g.ground.surface(q.x-q.dz*o, q.z+q.dx*o); if (!road(S)) continue; } const f = this.room(v, o, R), s = Math.min(f, R)-Math.abs(o)*1.1-(o === this.offT ? 0 : 2); if (s > bs) { bs = s; bo = o; bf = f; bv = this.rv; } if (!bo && bf > R*.9) break; } this.gd = g.cars.eyes.guard(c); this.offT = bo; this.free = bf; this.fv = bv; }
    this.off = damp(this.off, this.offT, 2.6, dt); this.free -= Math.max(0, sp-this.fv)*dt; if (this.free < 60) vt = Math.min(vt, Math.max(0, this.fv)+Math.sqrt(8*Math.max(0, this.free-1.5))); if (this.gd < 1e9 && !this.hunt) { this.gd -= Math.max(0, sp)*dt; vt = Math.min(vt, Math.sqrt(11*Math.max(0, this.gd-.4))); }
    const dx = tx-v.x, dz = tz-v.z, e = wrap(Math.atan2(dx, dz)-yaw), L = Math.hypot(dx, dz) || 1, st = clamp(Math.atan2(2*v.wb*Math.sin(e), L)/(v.lim || .5), -1, 1); if (Math.abs(e) > .45 && !end) vt = Math.min(vt, lerp(7, 2.6, clamp((Math.abs(e)-.45)/1.1)));
    if (Math.abs(e) > 1.9 && sp < 4 && !end) { this.back = 1.1; this.bs = -Math.sign(e); return; } // the way lies behind: reverse with the wheel turned over
    I.steer = damp(I.steer, st, 11, dt); I.hand = 0; const over = sp-vt; I.throttle = over < 0 ? clamp(-over*.34+.05) : 0; I.brake = over > .8 ? clamp(over*.42) : vt < .3 ? 1 : 0; if (I.brake > .05) c.brake = 1; if (v.dirn < 0) { v.dirn = 1; v.gear = 1; }
    if (vt < .3 && sp < .5) this.there = true; else if (vt > 1.5) this.there = false; this.jam = vt > 1.5 && Math.abs(sp) < .6 ? this.jam+dt : Math.max(0, this.jam-dt*.5); if (this.jam > 2.2) { this.jam = 0; this.back = 1.2; this.bs = Math.random() < .5 ? -.8 : .8; if (++this.tries > 3) this.stuck = true; }
  }
  /** place next to a door (0 left, 1 right) or behind the vehicle (2) */
  door(k, out = {}) { const c = this.c, v = c.v, y = v ? Math.atan2(v.fx, v.fz) : c.yaw, m = this.g.look.model(c.type), X = k === 2 ? 0 : (k ? -1 : 1)*(this.hw+.5), Z = k === 2 ? -this.hl-1.1 : m.doors?.[0]?.z || .4; out.x = this.x+X*Math.cos(y)+Z*Math.sin(y); out.z = this.z-X*Math.sin(y)+Z*Math.cos(y); out.yaw = y; return out; }
  /** hold still with the hand brake */
  park() { const v = this.c.v; if (!v) return; v.input.throttle = 0; v.input.brake = 1; v.input.hand = 1; v.input.steer = 0; }
  remove() { const C = this.g.cars, c = this.c, i = C.loose.indexOf(c); if (c.gone) return; if (c.owned || c.mine) { c.duty = null; return; } C.remove(c); if (i >= 0) C.loose.splice(i, 1); }
}
