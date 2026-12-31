// People and vehicles that belong to the story. People stand, walk, follow, sit in cars, talk; vehicles wait or are driven along the streets by a computer driver.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, wrap, dist2 } from '../core/util.js';
import { Car } from '../actors/cars.js';
import { CAST } from '../../data/missions/cast.js';
import { walk, drive, track, along, ahead } from './nav.js';
import { lookOf } from '../actors/looks.js';
import { setRider } from '../phys/bike.js';
import { make } from './props.js';
const Q = new THREE.Quaternion(), V = new THREE.Vector3(), V2 = new THREE.Vector3(), M4 = new THREE.Matrix4(), ONE = new THREE.Vector3(1,1,1), UP = new THREE.Vector3(0,1,0);
const TALK = ['talk_neutral_1','talk_neutral_2','talk_excited'];
export class Actor {
  constructor(ms, id, o = {}) { this.ms = ms; this.id = id; this.o = o; this.C = CAST[o.who || id] || CAST.extra; this.car = null; this.mode = 'stand'; this.path = null; this.v = 0; this.born(o.x, o.z, o.yaw || 0, o.y); }
  get x() { return this.car ? this.car.c.x : this.p.x; } get z() { return this.car ? this.car.c.z : this.p.z; } get y() { return this.car ? this.car.c.y+1 : this.p.y ?? this.ms.g.city.T(this.p.x, this.p.z); } get yaw() { return this.p?.yaw || 0; } get head() { return this.y+(this.o.eye || (this.p?.state === 'sit' ? 1.22 : 1.75))*.93; } get out() { return !this.p || this.p.gone || !this.p.alive || this.p.hp < 32 || !!this.p.ko; }
  born(x, z, yaw, y) {
    const g = this.ms.g, C = this.C, o = this.o, av = g.bodies.av[o.av || C.av] || g.bodies.ready[0]; if (!av.state) g.bodies.need([av.id]); const p = this.p = g.people.add(av, { state:'stand', keep:true, mission:true, courage:1, curious:0, temper:o.temper ?? .9, jay:false }); p.x = x; p.z = z; p.yaw = yaw; p.s = C.s || .97; p.k = { ...(C === CAST.extra ? p.k : null), girth:C.girth || 0, tone:C.tone || 1, tint:o.tint || C.tint || null, seed:.4 }; this.L = o.look || !o.av && C.look || null; this.dress(); p.wear = (o.wear || C.wear || []).map(w => [...w]); p.hp = o.hp || 100; p.mood = .2; p.name = C.he; p.own = 'mission'; if (o.ground) y = g.city.T(x, z)+o.ground; if (y !== undefined) { p.y = y; p.home = { flee() {}, id:'mission' }; this.fix = y; } p.brain = (q, dt, near) => this.think(q, dt, near); this.base = this.clip(o.pose === undefined ? C.pose : o.pose); p.act(this.base); if (this.clip(o.hold || C.hold)) p.hold(o.hold || C.hold, 'upper'); if (o.sit) this.sitOn(o.sit);
  }
  /** a motion that exists for this body, otherwise plain standing */
  clip(n) { return n && this.ms.g.people.lib.get(n, this.p.av.sex) ? n : null; }
  sitOn(s) { const p = this.p; p.state = 'sit'; p.x = s.x; p.z = s.z; p.y = s.y; p.yaw = s.yaw; this.base = 'sit_chair'; p.act('sit_chair'); }
  gone() { if (this.p && !this.p.gone) this.ms.g.people.remove(this.p); this.p.gone = true; if (this.car) this.leave(true); }
  /** one motion of the whole body, then back to standing */
  act(clip, o = {}) { const p = this.p; if (!p || p.rag || this.car) return 0; if (!(clip = this.clip(clip))) return 0; const d = p.act(clip, { once:!o.loop, next:'loco', fade:.25, ...o }); if (!o.loop) { this.till = this.ms.g.time+Math.max(.4, d-.25); } else this.base = clip; return d; }
  pose(clip) { this.base = clip = this.clip(clip); this.till = 0; if (this.p && !this.car) this.p.act(clip, { fade:.35 }); }
  talk(s) { const p = this.p; if (this.car || p.rag || p.state === 'down') return; p.gesture(this.C.fury ? 'talk_angry' : TALK[(this.n = (this.n || 0)+1)%3], { w:.85, fade:.25 }); }
  look(o, s = 3) { this.p.lookAt(o.x, (o.head ?? (o.y ?? 0)+1.6), o.z, s); }
  face(o) { this.turn = Math.atan2(o.x-this.p.x, o.z-this.p.z); }
  // ---- moving
  go(x, z, o = {}) { const g = this.ms.g; this.mode = 'go'; this.o2 = o; this.path = o.direct ? [[x, 0, z]] : walk(g, this.p.x, this.p.z, x, z).slice(1); this.top = o.run ? o.run === true ? 4.4 : o.run : o.v || 1.55; this.then = o.then; this.p.act(o.back ? 'walk_back' : null, { fade:.25, loop:true }); if (this.p.state === 'sit') this.p.state = 'stand'; return this; }
  follow(who, gap = 1.8, top = 5.4) { this.mode = 'follow'; this.who = who; this.gap = gap; this.top = top; this.p.act(null, { fade:.25 }); return this; }
  stay(pose) { this.mode = 'stand'; this.path = null; if (pose !== undefined) this.pose(pose); }
  /** hair, beard, age (look in cast.js): only when the figure has loaded is it known what can be changed */
  dress() { const L = this.L, p = this.p; if (!L || p.av.hair === undefined) return; this.L = null; Object.assign(p.k, lookOf(this.ms.g.bodies, p.av, L)); p.old = L.age > .55 ? 2 : L.age > .25 ? 1 : 0; }
  think(p, dt) { if (this.L) this.dress();
    const g = this.ms.g; if (this.till && g.time > this.till) { this.till = 0; if (this.mode === 'stand') p.act(this.base, { fade:.35 }); } if (this.fix !== undefined) p.y = this.fix; if (this.mode === 'led') { p.v = 0; return; } /* somebody else moves him: the other end of a sofa */
    let tx, tz, want = 0; if (this.mode === 'follow') { const w = this.who, d = Math.hypot(w.x-p.x, w.z-p.z); if (d > 26 && (this.rt = (this.rt || 0)-dt) <= 0) { this.rt = 2.5; this.path = walk(g, p.x, p.z, w.x, w.z).slice(1, -1); } else if (d < 18) this.path = null; if (!this.path?.length) { tx = w.x; tz = w.z; want = d > this.gap ? clamp((d-this.gap)*1.5+.5, .6, this.top) : 0; } else want = this.top; }
    if (this.path?.length) { const q = this.path[0], d = Math.hypot(q[0]-p.x, q[2]-p.z), last = this.path.length === 1; if (d < (last ? .25 : .9)) { this.path.shift(); if (!this.path.length && this.mode === 'go') { this.mode = 'stand'; p.act(this.base, { fade:.35 }); if (this.o2?.yaw !== undefined) this.turn = this.o2.yaw; const f = this.then; this.then = null; f?.(this); } } else { tx = q[0]; tz = q[2]; want = last ? Math.min(this.top, .5+d*2) : this.top; } }
    if (tx !== undefined && want > 0) { const bk = this.mode === 'go' && this.o2?.back ? -1 : 1 /* walks backwards */, a = Math.atan2(bk*(tx-p.x), bk*(tz-p.z)); this.turn = undefined; p.yaw = dampAngle(p.yaw, a, 8, dt); this.v = damp(this.v, want, 5, dt); let sx = 0, sz = 0; for (const q of g.people.near) if (q !== p && !q.rag) { const dx = p.x-q.x, dz = p.z-q.z, d = dx*dx+dz*dz; if (d < .8 && d > .0001) { sx += dx/d*.22; sz += dz/d*.22; } } p.x += (bk*Math.sin(p.yaw)*this.v+sx)*dt; p.z += (bk*Math.cos(p.yaw)*this.v+sz)*dt; p.v = bk < 0 ? 0 : this.v; }
    else { this.v = damp(this.v, 0, 9, dt); p.v = this.v < .12 ? 0 : this.v; const P = g.player; if (this.turn !== undefined) { p.yaw = dampAngle(p.yaw, this.turn, 7, dt); if (Math.abs(wrap(p.yaw-this.turn)) < .03) this.turn = undefined; } else if (!P.car && this.mode === 'stand' && !this.o.fixed && dist2(P.x, P.z, p.x, p.z) < 16 && this.base !== 'sleep_side') { const a = Math.atan2(P.x-p.x, P.z-p.z); if (Math.abs(wrap(a-p.yaw)) > .5) this.turn = a; p.lookAt(P.x, P.y+1.6, P.z, .6); } }
  }
  // ---- vehicles
  /** gets in. o.at = place of the hips when it is not one of the seats (the back of a pickup), o.clip = how he sits there */
  board(ride, seat = 1, o = {}) { this.car = ride; ride.seats[seat] = { av:this.p.av, k:this.p.k, t:Math.random()*4, at:o.at, clip:o.clip || (seat ? 'sit_chair' : null) }; this.seat = seat; this.kept = { yaw:this.p.yaw, wear:this.p.wear, hp:this.p.hp }; this.ms.g.people.remove(this.p); }
  leave(quiet) { const r = this.car; if (!r) return; this.car = null; r.seats[this.seat] = null; if (quiet) return; const c = r.c, v = c.v, m = this.ms.g.look.model(c.type), yaw = v ? Math.atan2(v.fx, v.fz) : c.yaw, s = this.seat%2 ? -1 : 1, w = m.wid/2+.55, dz = m.doors?.[0]?.z || 0, k = this.kept, f = this.ms.g.phys; let sd = s; const at = q => [c.x+Math.cos(yaw)*q*w+Math.sin(yaw)*dz, c.z-Math.sin(yaw)*q*w+Math.cos(yaw)*dz]; let [x, z] = at(sd); if (f.cast(c.x, c.y+1, c.z, Math.cos(yaw)*sd, 0, -Math.sin(yaw)*sd, w+.3) !== Infinity) [x, z] = at(-sd); this.o = { ...this.o, sit:null, pose:null }; this.born(x, z, yaw-sd*Math.PI/2); this.p.wear = k.wear; this.mode = 'stand'; this.ms.g.sound.play('car_door_close', { x, y:c.y+1, z, vol:.7 }); }
}
/** a vehicle of the story */
export class Ride {
  constructor(ms, id, o) {
    const g = ms.g, C = g.cars; this.ms = ms; this.id = id; this.o = o; this.name = o.name; this.seats = []; this.load = []; this.pilot = null; const c = this.c = new Car(g.look.has(o.car) ? o.car : 'sedan', { x:o.x, z:o.z, yaw:o.yaw || 0, c1:o.c1 || [.55,.56,.58], c2:o.c2 || [.05,.05,.055], dirt:o.dirt ?? .1, firm:o.firm, mission:true, keep:true, siren:o.siren || 0 }); C.ground(c); c.y += o.lift || 0; this.room(); if (o.drive) C.wake(c, false); else C.loose.push(c); this.hp = 1;
  }
  get x() { return this.c.x; } get y() { return this.c.y; } get z() { return this.c.z; } get speed() { return this.c.v?.speed || 0; } get yaw() { const v = this.c.v; return v ? Math.atan2(v.fx, v.fz) : this.c.yaw; } get head() { return this.c.y+(this.ms.g.look.model(this.c.type).hei || 1.5)+.35; } get health() { return this.c.v ? this.hp = this.c.v.health : this.hp; } get mine() { return this.ms.g.player.car === this.c; }
  /** whatever stands or drives on this spot has to go */
  room() { const C = this.ms.g.cars, c = this.c; C.clear(c, 1); for (const o of [...C.loose, ...C.traffic]) if (o !== c && !o.gone && !o.mission && o !== this.ms.g.player.car && C.overlap(c, o, .4)) C.remove(o); C.nearParked(c.x, c.z, 12, o => { if (o !== c && C.overlap(c, o, .4)) C.remove(o); }); C.redo = true; }
  /** cargo that rides on the vehicle: kind of props.js or a finished object */
  put(what, x, y, z, yaw = 0, s = 1) { const o = typeof what === 'string' ? make(this.ms.g, what) : what; this.ms.g.R.scene.add(o); o.matrixAutoUpdate = false; const q = { o, m:new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, yaw), new THREE.Vector3(s, s, s)), what }; this.load.push(q); return q; }
  drop(q) { const i = this.load.indexOf(q); if (i >= 0) this.load.splice(i, 1); q.o.removeFromParent(); }
  wake() { if (!this.c.v) this.ms.g.cars.wake(this.c, false); const v = this.c.v; if (v) { this.upright(v); v.parked = false; v.engineOn = true; v.body.wakeUp(); } const L = this.ms.g.cars.loose, i = L.indexOf(this.c); if (i >= 0) L.splice(i, 1); return v; }
  /** a two-wheeler that lies there gets up, with somebody in the saddle who holds it */
  upright(v = this.c.v) { if (!v?.bike) return; if (v.fallen) this.ms.g.bikes.stand(this.c); setRider(v, true); v.parked = false; v.engineOn = true; }
  /** hands the wheel to the computer; o: { v, wild, end, keep:{near,far}, then } */
  drive(pts, o = {}) { const v = this.wake(); if (!v) return null; v.help = o.wild ? v.assist.help : 0; const c = this.c; const P = Array.isArray(pts[0]) ? pts : [pts]; this.pilot = new Pilot(this, [[c.x, c.z], ...P], o); return this.pilot; }
  stop() { this.pilot = null; const c = this.c, v = c.v; if (v) { Object.assign(v.input, { throttle:0, brake:1, steer:0, hand:1 }); v.parked = true; } const L = this.ms.g.cars.loose; if (!L.includes(c)) L.push(c); }
  place(x, z, yaw, speed = 0) { const c = this.c, C = this.ms.g.cars; c.x = x; c.z = z; c.yaw = yaw; C.ground(c); if (c.v) { c.v.setPose(x, c.y+.25, z, yaw); c.v.setSpeed(speed); c.v.read(); C.snap(c, true); } this.room(); }
  /** runs again after a breakdown */
  mend(h) { const v = this.c.v; this.hp = this.last = h; this.safe = this.ms.g.time+5; if (v) { v.health = h; v.power = h < .3 ? .6 : 1; } }
  /** back on its wheels, at the kerb next to a point */
  stand(x, z, yaw = 0) { const g = this.ms.g, c = this.c, n = g.graph.nearest(x, z, undefined, 26); if (c.v?.fallen) g.bikes.stand(c); let X = x+Math.sin(yaw)*1.6, Z = z+Math.cos(yaw)*1.6; if (n) { const q = g.graph.at(n.l, n.s, Math.max(...n.l.off)+(c.v?.bike ? 1.1 : 0)); if (dist2(q.x, q.z, x, z) < 121) { X = q.x; Z = q.z; yaw = Math.atan2(q.dx, q.dz); } } this.place(X, Z, yaw); }
  gone() { const g = this.ms.g, c = this.c; for (const q of [...this.load]) this.drop(q); if (g.player.car === c) g.player.leaveNow(); const L = g.cars.loose, i = L.indexOf(c); if (i >= 0) L.splice(i, 1); g.cars.remove(c); c.view?.dispose(); c.view = null; g.cars.redo = true; }
  pre(h) { if (this.pilot && this.c.v && !this.mine) this.pilot.step(h); }
  /** after the vehicles have been drawn: people and things on board follow the same picture */
  /** vehicles of a mission forgive ordinary bumps: a third of the damage, none while nobody sits in them or just after a breakdown. Called before anybody looks at the health */
  forgive() { if (this.c.v && this.o.need) { const v = this.c.v, h = v.health; v.soft = 1.4; if (this.last > h) { v.health = h+(this.last-h)*(this.mine && this.ms.g.time > (this.safe || 0) ? .67 : 1); v.power = v.health < .3 ? .6 : 1; } this.last = v.health; } }
  update(dt) {
    this.forgive();
    // a car that waits stays where it is, whoever leans against it
    const w = this.c.v; if (w && !w.bike) { this.restT = !this.mine && !this.pilot && w.speed < .4 ? (this.restT || 0)+dt : 0; const k = this.restT > .8; if (k !== !!w.locked) { w.locked = k; if (k) { const q = w.body.linvel(); w.body.setLinvel({ x:0, y:q.y, z:0 }, true); w.body.setAngvel({ x:0, y:0, z:0 }, true); /* a locked axis keeps the speed it has */ } w.body.setEnabledTranslations(!k, true, !k, true); w.body.setEnabledRotations(true, !k, true, true); } }
    const g = this.ms.g, c = this.c; let x = c.ix ?? c.x, y = c.iy ?? c.y, z = c.iz ?? c.z; if (c.v) Q.copy(c.q); else if (c.q) Q.set(c.q.x, c.q.y, c.q.z, c.q.w); else { Q.setFromAxisAngle(UP, c.yaw); x = c.x; y = c.y; z = c.z; } if (!c.v) { x = c.x; y = c.y; z = c.z; }
    if (this.load.length) { M4.compose(V.set(x, y, z), Q, ONE); for (const q of this.load) { q.o.matrix.multiplyMatrices(M4, q.m); q.o.matrixWorldNeedsUpdate = true; } }
    const cam = g.R.cam.position, D = dist2(x, z, cam.x, cam.z); if (D > 60*60 || !this.seats.length) return; const P = g.people, S = g.look.model(c.type).seats || [], d = this.d ||= {}; d.x = x; d.y = y; d.z = z; d.q = Q; this.seats.forEach((w, i) => { if (!w || !w.av.slots) return; if (!i) { if (!this.mine) { c.drv = w; P.driver(c, d); } return; } const s = w.at || S[i]; if (!s) return; const cl = P.lib.get(w.clip || 'sit_chair', w.av.sex), t = (P.time+w.t)%cl.dur, f = t*cl.fps, n = Math.min(f|0, cl.frames-2); P.seat(w, d, s, cl, cl.start+n, cl.start+n+1, f-n, D < 100 ? 1 : 2, .93); });
  }
}
/** computer driver: follows a smooth line through the streets, brakes for bends, steers around others, gets itself free again */
export class Pilot {
  constructor(ride, pts, o = {}) { this.r = ride; this.g = ride.ms.g; this.o = o; this.v = o.v || 13; this.i = 0; this.t = 0; this.off = 0; this.stuck = 0; this.back = 0; this.done = false; this.pts = pts; const v = ride.c.v, P = o.raw ? pts.map(p => [p[0], this.g.city.T(p[0], p[1]), p[1]]) : drive(this.g, pts, v?.y, v && { x:v.fx, z:v.fz }); this.K = P && track([[ride.c.x, ride.c.y, ride.c.z], ...P], { top:this.v*1.25, lat:o.wild ? 7.5 : 4, brake:o.wild ? 6.5 : 3.5, end:o.end || 0 }); if (!this.K) this.done = true; }
  get left() { return this.K ? this.K.len-this.K.S[this.i] : 0; }
  /** is somebody already further on along the line? */
  passed(p) { const K = this.K, i = this.i; if (!K) return false; let b = 1e9, j = i; for (let k = i, s = 1; s > -2; s -= 2) for (k = i; k >= 0 && k < K.n && Math.abs(K.S[k]-K.S[i]) < 260; k += s) { const d = (K.P[k][0]-p.x)**2+(K.P[k][2]-p.z)**2; if (d < b) { b = d; j = k; } } return b < 900 && K.S[j]-K.S[i] > 12; }
  /** follow somebody: a new line every now and then */
  chase(t) { this.goal = t; }
  step(h) {
    const c = this.r.c, v = c.v, g = this.g; if (!v) return; if (v.fallen) { if ((this.down = (this.down || 0)+h) > 1.5) { this.down = 0; this.r.upright(v); this.i = 0; } return; } v.engineOn = true; v.parked = false; if (v.health < .4) { v.health = .4; v.power = 1; } /* a fall or many bumps from behind must not end a chase for ever */ v.body.wakeUp(); if (v.dirn < 0 && !this.back) { v.dirn = 1; v.gear = 1; } if ((this.t -= h) <= 0) { this.t = .05; this.plan(v); } v.input.throttle = this.gas || 0; v.input.brake = this.brk || 0; v.input.steer = damp(v.input.steer, this.st || 0, this.o.wild ? 12 : 9, h); v.input.hand = this.hand || 0; if (this.back) { v.drive(0, 1, -(this.st || 0), 0); }
  }
  plan(v) {
    const g = this.g, c = this.r.c, o = this.o, K = this.K, G = this.goal, T = g.time; this.hand = 0; if (this.back && T > this.back) { this.back = 0; v.dirn = 1; v.gear = 1; } if (o.hold?.()) { this.gas = 0; this.brk = 1; c.brake = 1; return; }
    if (G && (T > (this.re || 0)) ) { this.re = T+1.1; const d = Math.hypot(G.x-v.x, G.z-v.z); if (d > 26) { const P = drive(g, [[v.x, v.z], [G.x, G.z]], v.y, { x:v.fx, z:v.fz }); const k = P && track([[v.x, v.y, v.z], ...P], { top:this.v*1.25, lat:7.5, brake:6.5, end:6 }); if (k) { this.K = k; this.i = 0; } this.near = false; } else this.near = true; }
    let tx, tz, lim, L = 4.5+v.speed*(o.wild ? .46 : .55); if (G && this.near) { const d = Math.hypot(G.x-v.x, G.z-v.z); tx = G.x; tz = G.z; lim = d < 9 ? Math.max(0, (G.speed || 0)+(d-6)*.8) : this.v; } else { if (!this.K) return; const [i, d] = along(this.K, v.x, v.z, this.i); this.i = i; this.lost = d; const j = ahead(this.K, i, L), p = this.K.P[j], q = this.K.P[Math.min(j+1, this.K.n-1)]; lim = 1e9; for (let k = i, e = ahead(this.K, i, 5+v.speed*.7); k <= e; k++) lim = Math.min(lim, this.K.V[k]); if (this.K.S[this.K.n-1]-this.K.S[i] < 2.5 && !G) { if (!this.done) { this.done = true; o.then?.(this.r); } if (!o.end) { this.gas = 0; this.brk = 1; c.brake = 1; return; } } const dx = q[0]-p[0], dz = q[2]-p[2], m = Math.hypot(dx, dz) || 1; this.avoid(v, dx/m, dz/m); tx = p[0]-dz/m*this.off; tz = p[2]+dx/m*this.off; }
    // keeps an interesting distance to the player
    let top = this.v; const B = o.keep; if (B) { const p = g.player.pos, d = Math.hypot(p.x-v.x, p.z-v.z); if (T > (this.lk || 0)) { this.lk = T+.5; this.front = d > B.near && this.passed(p); } top *= B.go ? 1 : d < B.near ? 1.12 : this.front ? .8 : d > B.far ? Math.max(.09, .62-1.1*(d-B.far)/B.far) : 1.12-.42*(d-B.near)/(B.far-B.near); if (B.off?.()) top = Math.min(top, this.v*.3); this.idle = !B.go && !this.front && d > B.far*1.3; } lim = Math.min(lim, top); if (this.slow !== undefined) lim = Math.min(lim, this.slow); if (!(G && this.near)) lim = Math.min(lim, this.cap ?? 1e9);
    const D = Math.hypot(tx-v.x, tz-v.z) || 1, a = wrap(Math.atan2(tx-v.x, tz-v.z)-Math.atan2(v.fx, v.fz)); this.st = clamp(Math.atan2(2*v.wb*Math.sin(a), D)/(v.lim || .5), -1, 1); if (Math.abs(a) > 1.9 && v.speed < 6) this.st = Math.sign(a); const e = lim-v.vlong; this.gas = e > 0 ? clamp(e*.32+.10+v.speed*.012, 0, 1) : 0; this.brk = e < -.8 ? clamp(-e*.16, 0, 1) : 0; c.brake = this.brk > .05 ? 1 : 0;
    // free itself: back up, and when nobody looks, jump ahead on the line
    if (v.speed < .8 && lim > 2 && !this.back) this.stuck += .05; else this.stuck = Math.max(0, this.stuck-.1); if (this.stuck > 1.6) { this.stuck = 0; const p = g.player.pos, far = Math.hypot(p.x-v.x, p.z-v.z) > 60; if (far || (this.tries = (this.tries || 0)+1) > 3) { this.tries = 0; this.jump(far ? 14 : 9); } else this.back = T+1.7; } if ((this.lost > 16 || v.up < .3) && !G) this.jump(6);
  }
  /** lateral shift around whatever stands or creeps in the way (metres to the right of the line): of all free gaps the nearest one */
  avoid(v, dx, dz) {
    const look = 9+v.speed*1.8, me = v.model.wid/2, off = this.off, N = this.N ||= []; let n = 0; this.cap = 1e9; const add = (a, b) => { const q = N[n] ||= [0, 0]; q[0] = a; q[1] = b; n++; };
    for (const o of this.g.cars.active) { if (o === this.r.c || !o.v) continue; const x = o.v.x-v.x, z = o.v.z-v.z, f = x*dx+z*dz; if (f < -.5 || f > look) continue; const s = z*dx-x*dz+off, w = me+o.v.model.wid/2+(me < .6 ? .28 : .45)+(Math.abs(o.v.fx*dz-o.v.fz*dx) > .5 ? o.v.model.len*.36 : 0), u = o.v.vx*dx+o.v.vz*dz; if (Math.abs(s-off) > w+5 || v.vlong-u < .8 && f > 9) continue; add(s-w, s+w); if (Math.abs(s-off) < w*.86 && f > 0) this.cap = Math.min(this.cap, Math.max(this.o.wild ? 3 : 0, u)+Math.max(0, f-v.model.len/2-o.v.model.len/2-1.5)*(this.o.wild ? 1.1 : .8)); }
    if (this.o.wild) { const P = this.g.phys, L = Math.min(look, 16), c = P.cast(v.x+dx, v.y+.75, v.z+dz, dx, 0, dz, L, undefined, v.body); if (c < L && !n) { add(off-me-.7, off+me+.7); this.cap = Math.min(this.cap, 3.5+c*.7); } }
    let want = 0; if (n) { let best = 1e9; for (let i = -1; i < n*2; i++) { const c = i < 0 ? 0 : N[i>>1][i&1]+(i&1 ? .02 : -.02); if (Math.abs(c) > 6) continue; let ok = true; for (let k = 0; k < n && ok; k++) ok = c <= N[k][0] || c >= N[k][1]; if (!ok) continue; const e = Math.abs(c-off)+Math.abs(c)*.35; if (e < best) { best = e; want = c; } } if (best === 1e9) want = off; }
    this.off = damp(off, want, n ? 5 : 1.4, .05);
  }
  jump(d) { const K = this.K, r = this.r; if (!K) return; const i = ahead(K, this.i, d), p = K.P[i], q = K.P[Math.min(i+2, K.n-1)]; if (i >= K.n-2) { this.done = true; return; } this.i = i; r.place(p[0], p[2], Math.atan2(q[0]-p[0], q[2]-p[2]), Math.min(6, K.V[i])); this.back = 0; this.stuck = 0; }
}
