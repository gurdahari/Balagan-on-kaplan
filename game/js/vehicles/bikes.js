// Everything about two wheels that is not physics (that is phys/bike.js): keys and breath, hops, riders who are thrown off,
// the machine that slides with sparks and is picked up again, wet roads, squeaks and rattles.
import { THREE } from '../render/shared.js';
import { clamp, damp, smooth, dist2 } from '../core/util.js';
import { hop, pickUp, drop } from '../phys/bike.js';
import { G as MEM, groups } from '../phys/world.js';
const V = new THREE.Vector3(), Q = new THREE.Quaternion(), QA = new THREE.Quaternion(), QB = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), FW = new THREE.Vector3(0, 0, 1);
const HOLD = .17;                                                 // Space shorter than this is a hop, longer locks the rear wheel
const LOOSE = groups(MEM.CAR, 0xffff & ~(MEM.RAG|MEM.CHAR|MEM.KIN)), SOLID = groups(MEM.CAR, MEM.STATIC|MEM.THIN|MEM.CAR|MEM.PROP|MEM.RAG|MEM.KIN);
export const twoWheels = c => !!(c?.v ? c.v.bike : c && /^(scooter|motorbike|policebike|escooter|ebike|bicycle)$/.test(c.type));
export class Bikes {
  constructor(g) {
    this.g = g; this.breath = 1; this.out = false; this.space = 0; this.lie = new Set();
    g.on('crash', (c, e) => { const o = e.o?.parent?.()?.userData?.car; if (o && o !== c) { c.hitBy = o; c.hitAt = g.time; } });
  }
  // ------------------------------------------------------------------ the player in the saddle
  /** after v.drive(): what the extra keys mean on two wheels */
  keys(P, v, hand, dt) {
    const g = this.g, I = v.input, run = g.input.is('run'), legs = v.s.man, light = v.s.mass < 60; v.wet = g.sky.wet || 0;
    if (legs) { const go = run && I.throttle > .2 && !this.out && v.vlong > -.5; this.breath = clamp(this.breath+(go ? -dt/11 : dt/(I.throttle > .2 ? 16 : 8)), 0, 1); if (this.breath <= 0) this.out = true; else if (this.breath > .3) this.out = false; I.sprint = go ? 1 : 0; I.trick = 0; }
    else { I.trick = run ? 1 : 0; I.sprint = 0; this.breath = Math.min(1, this.breath+dt/10); }
    if (light) { if (hand) { this.space += dt; if (this.space < HOLD) I.hand = 0; } else { if (this.space > 0 && this.space < HOLD && hop(v, clamp(.45+v.speed/9, 0, 1))) g.sound.event('bike.kerb', { x:v.x, y:v.y+.4, z:v.z, k:.5 }); this.space = 0; } }
  }
  // ------------------------------------------------------------------ falling off
  /** the rider flies on, the machine slides away under him */
  thrown(c) {
    const g = this.g, v = c.v, f = v.fallen, P = g.player, sp = Math.hypot(f.vx, f.vz), over = f.why === 'hit' && f.dv > 3 ? clamp(f.dv/12, .3, 1) : 0, up = .5+Math.min(1, sp/14)*(over ? 2.1 : .5), k = over ? .78 : .9; c.fell = true; this.lie.add(c);
    const s = Math.sign(v.lean) || 1, lx = v.fz, lz = -v.fx, vel = [f.vx*k+(over ? 0 : lx*s*.6), up+Math.max(0, f.vy)*.5, f.vz*k+(over ? 0 : lz*s*.6)], pitch = over ? 1.4+sp*.22 : .3, roll = over ? .3 : -(1.2+sp*.10)*s, spin = [lx*pitch+v.fx*roll, 0, lz*pitch+v.fz*roll], light = v.s.mass < 60;
    const hurt = f.why === 'tip' || sp < 2 ? 0 : clamp((over ? Math.max(0, f.dv-3)*3.1 : Math.max(0, sp-3)*1.5)*(light ? 1.15 : 1), 0, 88); for (const q of v.colliders) q.setCollisionGroups(LOOSE); c.freeT = g.time+.7;
    g.sound.event(light ? 'bike.fall' : 'moto.fall', { x:v.x, y:v.y+.4, z:v.z, k:clamp(sp/12, .25, 1) });
    if (P.car === c) { P.fall(vel, hurt, spin); P.leaveNow(); v.parked = false; v.input.hand = 0; g.rig.kick(clamp(sp*.03, .1, .7)); return; }
    const w = c.drv, av = w?.av; if (!c.ai && !c.duty || !av?.slots) { if (c.ai) g.cars.release(c, true); return; } const m = g.look.model(c.type), clip = g.people.lib.get('ride', av.sex), h = m.rider.hip; V.set(h[0]-clip.hip[0], h[1]-clip.hip[1], h[2]-clip.hip[2]).applyQuaternion(Q.set(v.qx, v.qy, v.qz, v.qw)); g.cars.release(c, true); v.parked = false; v.input.hand = 0;
    const p = g.people.add(av, { state:'watch' }); p.k = w.k; p.x = v.x+V.x; p.y = v.y+V.y; p.z = v.z+V.z; p.yaw = Math.atan2(v.fx, v.fz); p.pose = 'ride'; p.wear.push(...(w.wear || [])); g.people.down(p, vel, spin); if (!p.rag) return; const by = g.time-(c.hitAt ?? -9) < 1 ? c.hitBy : null; p.struck = by; p.mount = c; if (hurt > 2) g.people.harm(p, hurt*.8, by === P.car && by ? 'player' : by || c, 'car');
  }
  /** a machine that already lies on the ground gets its body back (cars.js wake) */
  lay(c) { const v = c.v; if (!c.q) return; v.body.setRotation({ x:c.q.x, y:c.q.y, z:c.q.z, w:c.q.w }, false); v.body.setTranslation({ x:c.x, y:c.y, z:c.z }, false); v.read(); drop(v, 'rest'); v.fallen.rest = true; this.lie.add(c); }
  /** F next to a machine that lies there: bend down, lift, stand. Returns true while it takes its time */
  lift(c, S, dt) {
    const v = c.v, g = this.g; if (!v?.fallen) return false; const D = v.s.mass > 60 ? 1.25 : .85; if (!S.up) { S.up = { t:0, q:new THREE.Quaternion(v.qx, v.qy, v.qz, v.qw), y:v.y, yaw:Math.atan2(v.fx, v.fz) }; g.player.hero.an.play('pickup', { fade:.16, rate:1.1, next:'loco' }); g.sound.event('voice.effort', { sex:'m', id:3, k:v.s.mass > 60 ? .8 : .3 }); }
    const U = S.up, k = smooth(.28, 1, (U.t += dt)/D), y = g.phys.floor(v.x, v.z, v.y+1, 2.5) ?? v.y; QA.setFromAxisAngle(UP, U.yaw).multiply(QB.setFromAxisAngle(FW, -(v.model.parkLean || .03))); Q.copy(U.q).slerp(QA, k); v.body.setRotation(Q, true); v.body.setTranslation({ x:v.x, y:U.y+(y-U.y)*k, z:v.z }, true); v.body.setLinvel({ x:0, y:0, z:0 }, true); v.body.setAngvel({ x:0, y:0, z:0 }, true); v.read();
    if (U.t < D) return true; this.stand(c); g.sound.event('bike.stand', { x:v.x, y:v.y+.3, z:v.z }); S.t = .3; S.up = null; return true;
  }
  stand(c) { pickUp(c.v, true); for (const q of c.v.colliders) q.setCollisionGroups(SOLID); c.fell = false; this.lie.delete(c); }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    const g = this.g, cam = g.R.cam.position; for (const c of g.cars.active) { const v = c.v; if (!v.bike) continue; v.wet = g.sky.wet || 0; if (v.fallen && !c.fell && !v.fallen.rest) this.thrown(c); }
    for (const c of this.lie) { const v = c.v; if (c.gone || !v?.fallen) { if (c.gone || v) this.lie.delete(c); continue; } if (c.freeT && g.time > c.freeT) { c.freeT = 0; for (const q of v.colliders) q.setCollisionGroups(SOLID); }
      const k = v.scrape || 0, id = c; if (k > 1 && dt > 0 && dist2(v.x, v.z, cam.x, cam.z) < 80*80) { const s = v.ry > 0 ? -1 : 1, m = v.model, h = m.hands?.[0] || [.3, 1, .2]; for (const [x, y, z] of [[Math.abs(h[0])*s, h[1], h[2]], [.2*s, m.wheels[0].r+.05, -.05]]) { const X = v.x+v.rx*x+v.ux*y+v.fx*z, Y = v.y+v.ry*x+v.uy*y+v.fy*z, Z = v.z+v.rz*x+v.uz*y+v.fz*z; if (Y-g.city.T(X, Z) < .24 && Math.random() < dt*k*3.2) g.particles.emit('spark', X, Y, Z, 2+Math.min(5, k*.4|0), [v.vx*.55, 1.1, v.vz*.55], 1.5); } g.sound.event('bike.scrape', { key:c.id, on:true, x:v.x, y:v.y+.2, z:v.z, k:clamp(k/12) }); c.scr = true; } else if (c.scr) { c.scr = false; g.sound.event('bike.scrape', { key:c.id, on:false }); } }
  }
}
