// Things that stand and lie about, roll, fly and break. A thing at rest costs nothing: it has a place and a turn, but no body in the physics.
import { THREE } from '../render/shared.js';
import { GR, G, groups } from '../phys/world.js';
import { clamp, dist2, hash } from '../core/util.js';
import { ITEMS, AS, LITTER } from '../../data/weapons.js';
import { CAPS, gap } from './body.js';
const UP = new THREE.Vector3(0,1,0), AX = new THREE.Vector3(1,0,0), Q = new THREE.Quaternion(), Q1 = new THREE.Quaternion(), V = new THREE.Vector3(), H = new Float32Array(6), FLY = groups(G.PROP, G.STATIC|G.THIN|G.CAR|G.PROP|G.RAG), HARD = groups(0xffff, G.STATIC|G.THIN|G.CAR|G.PROP), DROP = { wood:'drop.wood', metal:'drop.metal', plastic:'drop.plastic', glass:'drop.glass', stone:'drop.wood', gun:'drop.gun' };
export class Loose {
  constructor(C) { this.C = C; this.g = C.g; this.list = []; this.max = this.g.R.q.detail < .7 ? 40 : 80; this.known = new Map(); this.t = 0; this.n = 0; }
  item(n) { return this.g.things?.item(n); }
  /** height of the origin above the ground for a thing turned by q */
  lift(I, q) { const b = I.box; let m = 1e9; for (let i = 0; i < 8; i++) { V.set(b[i&1 ? 3 : 0], b[i&2 ? 4 : 1], b[i&4 ? 5 : 2]).applyQuaternion(q); if (V.y < m) m = V.y; } return -m; }
  /** what somebody else may use: puts a thing on the ground the way it rests; o: y = height of the ground, lie = on its side, place = key of the place it belongs to */
  lay(w, x, z, yaw = 0, o = {}) { if (typeof w === 'string') w = this.C.arms.thing(w); const I = this.item(w.n); if (!I) return null; const r = I.rest || [0,0,0,1,0]; Q.setFromAxisAngle(UP, yaw); if (o.lie) Q.multiply(Q1.setFromAxisAngle(AX, Math.PI/2)); Q.multiply(Q1.set(r[0], r[1], r[2], r[3])); const y = o.y ?? this.g.phys.floor(x, z, this.g.city.T(x, z)+1.2, 3); if (y === null) return null; return this.add(w, x, y+this.lift(I, Q)+.004, z, Q, o); }
  add(w, x, y, z, q, o) { if (this.list.length >= this.max) { const c = this.g.R.cam.position; let b = -1, bd = 0; this.list.forEach((e, i) => { const d = dist2(e.x, e.z, c.x, c.z)*(e.place ? 1 : .6); if (d > bd && !e.fly) { bd = d; b = i; } }); if (b >= 0) this.gone(this.list[b], b); } const e = { w, x, y, z, q:q.clone(), b:null, col:null, fly:null, still:0, t:0, px:x, py:y, pz:z, vx:0, vy:0, vz:0, ...o }; this.list.push(e); return e; }
  gone(e, i = this.list.indexOf(e)) { this.sleep(e); e.off = true; if (i >= 0) this.list.splice(i, 1); }
  /** a thing begins to move */
  wake(e, v, a) {
    const P = this.g.phys, R = P.R, I = this.item(e.w.n), b = I.box; if (!e.b) { const hx = (b[3]-b[0])/2, hy = (b[4]-b[1])/2, hz = (b[5]-b[2])/2, t = I.col?.t, d = t === 'ball' ? R.ColliderDesc.ball(I.col.h[0]) : t === 'cyl' && hy > hx*1.05 && Math.abs(hx-hz) < .03 ? R.ColliderDesc.cylinder(hy, hx) : R.ColliderDesc.cuboid(Math.max(.012, hx), Math.max(.012, hy), Math.max(.012, hz));
      e.b = P.w.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(e.x, e.y, e.z).setRotation({ x:e.q.x, y:e.q.y, z:e.q.z, w:e.q.w }).setLinearDamping(.06).setAngularDamping(.7).setCcdEnabled(true).setDominanceGroup(-1)); e.col = P.w.createCollider(d.setTranslation((b[3]+b[0])/2, (b[4]+b[1])/2, (b[5]+b[2])/2).setMass(Math.min(24, I.mass || 1)).setFriction(.6).setRestitution(e.w.D?.mat === 'plastic' ? .34 : .18).setCollisionGroups(FLY), e.b); }
    e.still = 0; if (v) { e.b.setLinvel({ x:v[0], y:v[1], z:v[2] }, true); e.vx = v[0]; e.vy = v[1]; e.vz = v[2]; } if (a) e.b.setAngvel({ x:a[0], y:a[1], z:a[2] }, true); return e;
  }
  sleep(e) { if (e.b) { this.g.phys.w.removeRigidBody(e.b); e.b = e.col = null; } e.fly = null; }
  /** thrown or let go: by = who did it ('player' or a person), how hard it can hit */
  toss(w, x, y, z, q, v, a, by, o) { const e = this.add(w, x, y, z, q, o); if (!e) return null; this.wake(e, v, a); if (by) e.fly = { by, t:0 }; return e; }
  // ------------------------------------------------------------------ frame by frame
  update(dt) {
    const g = this.g, L = this.list, P = g.player.pos; if (!g.things?.buf) return; if (dt > 0) { this.n++; if ((this.t -= dt) <= 0) { this.t = .5; this.litter(P); for (let i = L.length-1; i >= 0; i--) { const e = L[i]; if (!e.b && dist2(e.x, e.z, P.x, P.z) > 85*85) { if (e.place) this.known.delete(e.place); this.gone(e, i); } } } for (let i = L.length-1; i >= 0; i--) if (L[i].b) this.move(L[i], dt); if (this.n%4 === 0) this.cars(); }
    for (const e of L) if (!e.hide) g.things.put(e.w.n, e.x, e.y, e.z, e.q, 1, e.w.tint, e.w.cell);
  }
  move(e, dt) {
    const b = e.b, t = b.translation(), r = b.rotation(), v = b.linvel(); e.t += dt; e.px = e.x; e.py = e.y; e.pz = e.z; e.x = t.x; e.y = t.y; e.z = t.z; e.q.set(r.x, r.y, r.z, r.w); const jx = v.x-e.vx, jy = v.y-e.vy+9.81*dt, jz = v.z-e.vz, j = Math.hypot(jx, jy, jz), sp = Math.hypot(v.x, v.y, v.z); if (e.y < -60) { this.gone(e); return; }
    if (e.fly) { e.fly.t += dt; if (e.fly.to) this.steer(e, b, v, sp, dt); if (this.meet(e, sp)) return; if (e.fly.t > 4 || sp < 2.2 && e.fly.t > .4) e.fly = null; }
    if (j > 1.4) this.bang(e, j, jx, jy, jz); if (e.off) return; e.vx = v.x; e.vy = v.y; e.vz = v.z; if (sp < .09 && Math.abs(b.angvel().y) < .3) { if ((e.still += dt) > .5) this.sleep(e); } else e.still = Math.max(0, e.still-dt);
  }
  /** the player's throw at somebody who starts to run: a little of the way he makes is made up in flight, too little to be seen */
  steer(e, b, v, sp, dt) {
    const F = e.fly, p = F.to, h = Math.hypot(v.x, v.z); if (p.gone || p.rag || F.t > .9 || h < 3 || e.hits) { F.to = null; return; } const dx = p.x-e.x, dz = p.z-e.z, d = Math.hypot(dx, dz), t = d/h; if (dx*v.x+dz*v.z < 0) { F.to = null; return; } const X = dx+(p.vx ?? Math.sin(p.yaw)*(p.v || 0))*t, Z = dz+(p.vz ?? Math.cos(p.yaw)*(p.v || 0))*t, ux = v.x/h, uz = v.z/h, off = X*uz-Z*ux, want = clamp(off/Math.max(.08, t), -5, 5)*this.C.lv.power, k = Math.min(1, dt*9); b.setLinvel({ x:v.x+uz*want*k, y:v.y, z:v.z-ux*want*k }, true); v.x += uz*want*k; v.z -= ux*want*k;
  }
  /** something flying meets somebody: the way of this frame is tested against the bodies */
  meet(e, sp) {
    const C = this.C, F = e.fly, I = this.item(e.w.n), b = I.box, R = Math.min(.24, Math.max(.05, (b[3]-b[0]+b[4]-b[1]+b[5]-b[2])/9)); V.set((b[0]+b[3])/2, (b[1]+b[4])/2, (b[2]+b[5])/2).applyQuaternion(e.q); const x1 = e.x+V.x, y1 = e.y+V.y, z1 = e.z+V.z, x0 = x1-e.x+e.px, y0 = y1-e.y+e.py, z0 = z1-e.z+e.pz; if (sp < 3) return false;
    const me = C.me, test = f => { const A = f.at; if ((A.x-x1)**2+(A.z-z1)**2 > 5) return false; const K = f.caps(); let bk = -1, bd = 0; for (let k = 0; k < CAPS.length; k++) { const r = R+K[k*7+6], d2 = gap(x0, y0, z0, x1, y1, z1, K, k*7, H); if (d2 < r*r && r*r-d2 > bd) { bd = r*r-d2; bk = k; } } if (bk < 0) return false; gap(x0, y0, z0, x1, y1, z1, K, bk*7, H); C.thrown(e, f, bk, H, sp); return true; };
    if (F.by !== 'player' && me.alive && !me.o.car && test(me)) return true; for (const p of this.g.people.near) if (p !== F.by && !p.inCar && !p.gone && !(F.t < .12 && p === F.by) && test(C.of(p))) return true; const q = F.by === 'player' && this.g.crowd?.strike && sp > 5 && !F.ask ? this.g.crowd.strike(e.x-e.vx/sp*.5, e.z-e.vz/sp*.5, e.vx/sp, e.vz/sp, .5, 1, e.y, e.vy/sp) : null; if (q) { F.ask = true; const f = C.of(q), K = f.caps(); gap(x0, y0, z0, x1, y1, z1, K, 7, H); C.thrown(e, f, 1, H, sp); return true; } return false;
  }
  /** it struck something hard: sound, splinters, broken glass; the street is told */
  bang(e, j, jx, jy, jz) {
    const C = this.C, D = e.w.D || {}, n = 1/(Math.hypot(jx, jy, jz) || 1), nx = jx*n, ny = jy*n, nz = jz*n, I = this.item(e.w.n), v = Math.hypot(e.vx, e.vy, e.vz) || 1; if (e.fly || j > 5) { const h = this.g.phys.castN(e.px, e.py+.02, e.pz, e.vx/v, e.vy/v, e.vz/v, .9, HARD, e.col), K = h?.collider; if (h) { const s = h.timeOfImpact; this.g.damage?.hit({ x:e.px+e.vx/v*s, y:e.py+.02+e.vy/v*s, z:e.pz+e.vz/v*s, nx:h.normal.x, ny:h.normal.y, nz:h.normal.z, dx:e.vx/v, dy:e.vy/v, dz:e.vz/v, e:.5*(I.mass || 1)*Math.min(v*v, j*j*1.4), kind:'throw', by:e.fly?.by, thing:e.w.n, col:K }); if (K?.item) C.knock(K.item, e.vx/v, e.vz/v, v*.5, I.mass || 1); } }
    if (D.mat === 'glass' && j > 3.6 || D.wet && j > 7) { this.shatter(e); return; } C.play(DROP[D.gun ? 'gun' : D.mat] || 'drop.plastic', e, clamp(.12+j*.07)); if (e.fly && j > 3) { this.g.people.stim('fight', e.x, e.z, 7, null, .5); if (D.mat === 'stone') this.g.particles.emit('dust', e.x, e.y, e.z, 2, [nx*.6, .3, nz*.6], .4, { size:.4, life:.6 }); } if (j > 9 && D.life) { e.w.life -= 1; if (e.w.life <= 0) this.shatter(e); }
  }
  shatter(e) { const w = e.w, D = w.D, F = this.g.particles, t = w.tint || D.c; if (D.mat === 'glass') { F.emit('glass', e.x, e.y+.04, e.z, 20, [e.vx*.12, 1.3, e.vz*.12], 2.1, { c:t, size:.42, w:.12, h:.08, fall:.12 }); this.C.play('break.bottle', e, .8); if (e.b) this.C.remark('fight_bottle', e.x, e.z, 10, null, 25); } else F.emit('splinter', e.x, e.y+.05, e.z, 12, [e.vx*.15, 1.4, e.vz*.15], 1.6, { fall:.2, c:w.tint }); if (D.wet) F.emit('water', e.x, e.y+.05, e.z, 8, [e.vx*.1, 1, e.vz*.1], 1.2, { size:.5, fall:.1 }); this.gone(e); }
  /** wheels roll over what lies on the road */
  cars() { const A = this.g.cars.active; if (!A.length) return; for (let i = this.list.length-1; i >= 0; i--) { const e = this.list[i]; if (e.b && !e.still) continue; for (const c of A) { const v = c.v; if (!v || v.speed < 1.2) continue; const dx = e.x-v.x, dz = e.z-v.z; if (dx*dx+dz*dz > 14 || Math.abs(e.y-v.y) > 1.5) continue; const m = v.model, f = dx*v.fx+dz*v.fz, s = dx*v.rx+dz*v.rz; if (Math.abs(f) > m.len/2+.05 || Math.abs(s) > m.wid/2) continue; if (e.w.D?.mat === 'glass') { this.shatter(e); break; } this.wake(e, [v.vx*.8, 1.1+Math.random(), v.vz*.8], [Math.random()*8-4, 3, Math.random()*8-4]); break; } } }
  // ------------------------------------------------------------------ what lies about in the city
  pick(L, h) { let s = 0; for (const q of L) s += q[1]; s *= h; for (const q of L) if ((s -= q[1]) <= 0) return q[0]; return L[0][0]; }
  /** bottles next to bins and benches, bricks and planks along the fences of building sites; always the same ones at the same place */
  litter(P) {
    const g = this.g, C = g.phys.scells, R = 44; if (this.list.length > this.max*.8) return; const a = Math.floor(P.x/64), b = Math.floor(P.z/64); for (let i = a-1; i <= a+1; i++) for (let j = b-1; j <= b+1; j++) { const c = C.get(i*4096+j); if (!c) continue; for (const e of c.l) { const L = LITTER[e.o.brk]; if (!L || e.off || this.known.has(e)) continue; const x = e.a[0], z = e.a[2], d = dist2(x, z, P.x, P.z); if (d > R*R) continue; const h = hash(Math.round(x*7), Math.round(z*7)); this.known.set(e, 1); if (h > (e.o.brk === 'greenbin' ? .5 : e.o.brk === 'bin' ? .34 : .2)) continue; this.put(L, x, z, h*37%1, e, e.a[1]-(e.kind === 'cyl' ? e.a[4] : e.a[4]), .55+(e.kind === 'cyl' ? e.a[3] : Math.max(e.a[3], e.a[5]))); } }
    const S = g.city.meta.constr || []; for (let s = 0; s < S.length; s++) { const r = S[s]; if (dist2(r[0][0], -r[0][1], P.x, P.z) > 190*190) continue; for (let k = 0; k < r.length-1; k++) { const x0 = r[k][0], z0 = -r[k][1], x1 = r[k+1][0], z1 = -r[k+1][1], l = Math.hypot(x1-x0, z1-z0); for (let q = 0, n = Math.floor(l/8); q < n; q++) { const key = s*1e4+k*100+q; if (this.known.has(key)) continue; const h = hash(s*31+k, q*7+3), t = (q+.3+h*.4)/n, x = x0+(x1-x0)*t, z = z0+(z1-z0)*t; if (dist2(x, z, P.x, P.z) > R*R) continue; this.known.set(key, 1); if (h > .42) continue; const nx = -(z1-z0)/l, nz = (x1-x0)/l; let o = .75; if (this.within(r, x+nx*.7, -(z+nz*.7))) o = -.75; this.put(LITTER.site, x+nx*o, z+nz*o, h*53%1, key, undefined, .1); } } }
  }
  within(r, x, y) { let c = false; for (let i = 0, j = r.length-1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < (r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0]) c = !c; return c; }
  put(L, x, z, h, key, y0, r) { const g = this.g, n = 1+(h*7%1 < .35 ? 1 : 0); for (let i = 0; i < n; i++) { const u = (h*91+i*.37)%1, a = u*6.283, X = x+Math.cos(a)*r*(1+i*.4), Z = z+Math.sin(a)*r*(1+i*.4), y = g.phys.floor(X, Z, (y0 ?? g.city.T(X, Z))+.9, 1.6); if (y === null || g.ground.surface(X, Z) < 2 && r > .2) continue; const n0 = this.pick(L, (h*17+i*.61)%1), w = this.C.arms.thing(AS[n0] || n0), I = this.item(w.n); if (!I) continue; const b = I.box, tall = b[4]-b[1] > (b[3]-b[0])*1.6 && I.rest?.[4] > .08; this.lay(w, X, Z, u*40, { y, lie:tall && /bottle|can|cup/.test(n0) && (h*29+i*.5)%1 < .6, place:key }); } }
}
