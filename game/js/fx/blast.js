// A pressure wave: E joules set free at one point (the tank of a burning car, a gas bottle). It runs out at the speed of sound and gets weaker with the square of the distance; a wall in between takes
// it first, only an eighth comes round it. Glass goes first, then shutters and fronts, plaster and blocks only close by. Numbers: WAVE in data/materials.js. Nobody is torn to pieces by it: whoever
// stands too near is thrown over and hurt. Belongs to damage.js (g.damage.blast); every wave is a small script that works at most 2 ms in one frame.
import { Buildings } from '../world/buildings.js';
import { clamp } from '../core/util.js';
import { GR } from '../phys/world.js';
import { GLASS, PARTS, WAVE } from '../../data/materials.js';
import { MK, LAYER } from './marks.js';
const on = Buildings.on, least = G => G.hard*(G.how === 2 ? .2 : Math.min(G.crack, .9)), R = Math.random, rnd = (a, b) => a+(b-a)*R(), S9 = 10, SPEED = 340, TRY = [0, .6, -.6, 1.2, -1.2, 1.8, -1.8, 2.4, -2.4, 3, -3, 3.6, -3.6, 4.4, -4.4];
export class Waves {
  constructor(d) { this.d = d; this.g = d.g; this.L = []; }
  /** o = { by, not: the car it comes from, fire: 0 = no flame } */
  start(x, y, z, E, o = {}) { const w = { x, y, z, E, by:o.by ?? null, not:o.not || null, fire:o.fire ?? 1, t:this.g.time, n:0 }; this.L.push(this.run(w)); return w; }
  /** joules per square metre l metres away, and how far it still has q of them */
  at(w, l) { return w.E*.2/(12.566*(l*l+1)); }
  reach(w, q) { return Math.sqrt(Math.max(0, w.E*.2/(12.566*q)-1)); }
  /** 1 when nothing stands between it and a point, else the share that comes round */
  free(w, x, y, z, short = .35) { const dx = x-w.x, dy = y-w.y, dz = z-w.z, l = Math.hypot(dx, dy, dz) || 1; return l < short+.05 || this.g.phys.cast(w.x, w.y, w.z, dx/l, dy/l, dz/l, l-short, GR.cam) >= l-short ? 1 : WAVE.behind; }
  update() { for (let i = 0; i < this.L.length; i++) { const t = performance.now(), it = this.L[i]; let r; do r = it.next(); while (!r.done && r.value !== 1 && performance.now()-t < 2); if (r.done) this.L.splice(i--, 1); } }
  // ------------------------------------------------------------------ in this order: what stands beside it, people and cars, fronts, then pane after pane as the wave gets there
  *run(w) {
    const { g, d } = this, L = [], max = WAVE.max[d.low ? 1 : 0]; this.show(w); yield; yield* this.folk(w); for (const q of this.walls(w)) { d.hit(q.x, q.y, q.z, q.nx, 0, q.nz, { E:q.q*10.8, r:.9, how:'blast', by:w.by, dx:-q.nx, dy:0, dz:-q.nz }); yield; }
    yield* this.fronts(w, L); yield* this.panes(w, L); L.sort((a, b) => a.l-b.l); yield* this.cars(w); yield;
    for (const q of L) { if (w.n >= max) break; while (q.l/SPEED > g.time-w.t) yield 1; const p = q.p, G = GLASS[p.g], E = q.E*this.free(w, p.x+p.nx*.12, p.y, p.z+p.nz*.12, q.G ? .75 : .3); if (E < least(G)) continue; const l = q.l || 1, u = rnd(-.6, .6)*p.w; w.n++; d.glass(p, { x:p.x+p.nz*u, y:p.y+rnd(-.5, .5)*p.h, z:p.z-p.nx*u, dx:(p.x-w.x)/l, dy:0, dz:(p.z-w.z)/l, E, how:'blast', by:w.by }); yield; }
  }
  /** flash, smoke, thud, soot */
  show(w) {
    const { g, d } = this, { x, y, z } = w, F = g.particles, k = clamp(Math.sqrt(w.E/2e7), .15, 1.2), low = g.phys.floor(x, z, y+.3, 6) ?? y-1, c = g.R.cam.position;
    if (w.fire) { F.emit('fire', x, y+.3, z, 8+24*k|0, [0, 2.2, 0], 2+4*k, { size:1.2+2.2*k, w:.6+1.4*k, h:.5 }); F.emit('spark', x, y+.3, z, 8+20*k|0, [0, 3.4, 0], 4+5*k, { life:1.6 }); F.emit('dark', x, y+.8, z, 5+12*k|0, [0, 2.6, 0], 1.4+2*k, { size:1.2+1.6*k, w:.8+1.4*k, life:1.3 }); const f = g.combat?.guns; if (f) f.flash = { x, y:y+.6, z, dx:0, dz:1, at:g.time }; }
    F.emit('dust', x, low+.2, z, 6+16*k|0, [0, .5, 0], 3+5*k, { size:.9+.9*k, w:1.5+2*k, life:1.4 }); g.sound.event(k > .6 ? 'boom.big' : 'boom.small', { x, y, z, k:clamp(.35+.65*k) }); g.rig?.kick(clamp(1.1*k+.1-Math.hypot(c.x-x, c.z-z)/80)); g.people?.stim('gun', x, z, 20+55*k);
    if (w.fire && y-low < 2.5) d.marks.add(MK.soot, { x, y:low+.012, z, nx:0, ny:1, nz:0, w:.9+1.9*k, h:.9+1.9*k, roll:R()*6.28, level:.85, layer:LAYER.soot });
  }
  /** people around it: ringing ears, nearer ones are thrown over */
  *folk(w) {
    const { g } = this, C = g.combat, P = g.player, far = this.reach(w, WAVE.ears), one = (o, me) => {
      const X = me ? P.x : o.x, Y = (me ? P.y : o.y ?? g.city.T(o.x, o.z))+1, Z = me ? P.z : o.z, dx = X-w.x, dz = Z-w.z, h = Math.hypot(dx, dz), l = Math.hypot(h, Y-w.y); if (l > far) return; const q = this.at(w, l)*this.free(w, X, Y, Z, .3); if (q < WAVE.ears) return; C.injury?.dose(me ? P : o, 'noise', clamp(q/WAVE.ears, 1, 3)); if (q < WAVE.knock) return;
      const v = clamp(Math.sqrt(2*q*.07/75), 1.2, 6), ux = h > .1 ? dx/h : 0, uz = h > .1 ? dz/h : 1, vel = [ux*v, .9+v*.3, uz*v], spin = [uz*2.5, 0, -ux*2.5], hurt = clamp((q-WAVE.knock)/900, 3, 60);
      if (me) { P.hurt(hurt*1.3, { how:'blast', fight:true }); if (P.alive) P.fall(vel, 0, spin); return; } g.people.harm(o, Math.min(hurt, Math.max(0, o.hp-4)), w.by?.v ? null : w.by, 'blast'); if (o.gone || o.rag) return; if (o.spot) C.unseat(o); g.people.down(o, vel, spin); };
    if (P.alive && !P.car && !P.hero.rag) one(P, true); for (const p of [...g.people.near]) if (!p.inCar && !p.gone && !p.rag && !p.frozen) { one(p); yield; } if (g.crowd?.on) g.crowd.scare?.(w.x, w.z, 60, 1);
    const near = this.reach(w, WAVE.thing), a = Math.floor(w.x/64), b = Math.floor(w.z/64); for (let i = a-1; i <= a+1; i++) for (let j = b-1; j <= b+1; j++) for (const e of g.phys.scells.get(i*4096+j)?.l || []) { if (e.off || !e.o.brk) continue; const dx = e.a[0]-w.x, dz = e.a[2]-w.z, l = Math.hypot(dx, dz) || 1; if (l < near && C.knock(e, dx/l, dz/l, Math.sqrt(this.at(w, l)*.004), 60)) yield; }
    for (const e of [...C.arms.loose.list]) { const dx = e.x-w.x, dz = e.z-w.z, l = Math.hypot(dx, dz) || 1; if (l < near && !e.b) { const v = clamp(Math.sqrt(this.at(w, l)*.004), 1, 8); C.arms.loose.wake(e, [dx/l*v, v*.5, dz/l*v], [rnd(-4, 4), rnd(-4, 4), 2]); } }
  }
  /** cars: a push, a dent, windows; parked ones cry */
  *cars(w) {
    const { g } = this, C = g.combat, near = this.reach(w, WAVE.car), L = [], dist = c => Math.hypot(c.x-w.x, c.z-w.z); g.cars.nearParked(w.x, w.z, Math.min(near, 9), c => { if (!c.v) L.push(c); }); L.sort((a, b) => dist(a)-dist(b)); for (const c of L.slice(0, 4)) { g.cars.wake(c, true); yield 1; }
    let bell = 0, open = 0; for (const c of [...g.cars.active].sort((a, b) => dist(a)-dist(b))) { const v = c.v; if (!v || c === w.not || c.gone) continue; const dx = v.x-w.x, dz = v.z-w.z, h = Math.hypot(dx, dz) || 1, l = Math.max(0, h-1.2); if (l > near) break; const q = this.at(w, l)*this.free(w, v.x, v.y+.8, v.z, 1); if (q < WAVE.car*.4) continue; const m = v.mass, dv = Math.min(4.5, Math.sqrt(q*.8/m)); c.push = Math.max(c.push || 0, dv); c.u0 = Math.max(c.u0 || 0, dv*.4); v.body.applyImpulse({ x:dx/h*dv*m, y:dv*.3*m, z:dz/h*dv*m }, true); v.health = Math.max(.08, v.health-q/9e4);
      if (!c.ai && c !== g.player.car && bell < 2 && !(c.alarmT > g.time)) { bell++; g.sound.ev?.alarm?.(c); } if (open > 2 || v.bike) continue; open++; const V = c.view || C.crash.view(c); if (!V) continue; const s = (w.x-v.x)*v.rx+(w.z-v.z)*v.rz > 0 ? 1 : -1, M = v.model; let n = 0; for (const f of [-.22, .08]) if (V.smash?.([s*M.wid/2, M.hei*.76, f*M.len]) === 1) n++; V.dent?.([s*M.wid/2, M.hei*.4, 0], dv*.5); if (n) { const X = v.x+v.rx*s*M.wid/2, Z = v.z+v.rz*s*M.wid/2; g.sound.event('glass.break', { x:X, y:v.y+1, z:Z, k:.7 }); g.particles.emit('glass', X, v.y+1, Z, 22, [v.rx*s, .7, v.rz*s], 1.6, { fall:1 }); } yield 1; }
  }
  // ------------------------------------------------------------------ houses
  /** places on the walls close by that get so much that the plaster comes off: { x y z nx nz q } */
  walls(w) {
    const P = this.g.phys, d = this.d, b = this.g.buildings, far = Math.min(12, this.reach(w, WAVE.wall)), L = [], out = []; if (far < .3) return out; const y = w.y; for (let i = 0; i < 16; i++) {
      const a = i*.3927+.2, dx = Math.sin(a), dz = Math.cos(a), h = P.castN(w.x, y, w.z, dx, 0, dz, far, GR.cam), n = h?.normal; if (!h || Math.abs(n.y) > .3 || h.collider.tag !== 'building' || h.collider.gate) continue; const t = h.timeOfImpact, k = -(dx*n.x+dz*n.z)*t; if (L.some(q => q.nx*n.x+q.nz*n.z > .97 && Math.abs(q.k-k) < .3)) continue; L.push({ nx:n.x, nz:n.z, k }); const X = w.x-n.x*k, Z = w.z-n.z*k, Y = Math.max(y, (P.floor(w.x, w.z, y+.3, 6) ?? y-1)+1), s0 = out.length;
      for (const s of TRY) { const l = Math.hypot(k, s), q = this.at(w, l)*k/(l || 1); if (q < WAVE.wall || out.length-s0 > 2) break; const x = X+n.z*s, z = Z-n.x*s; if (out.some(p => (p.x-x)**2+(p.z-z)**2 < 2.9)) continue; const B = b.at(x-n.x*.3, z-n.z*.3); if (!B || !d.bare(B, x, Y, z, n.x, n.z) || this.free(w, x, Y, z, .3) < 1) continue; out.push({ x, y:Y, z, nx:n.x, nz:n.z, q }); } }
    const S = out.reduce((a, q) => !a || q.q > a.q ? q : a, null); if (S && w.fire && Math.hypot(S.x-w.x, S.z-w.z) < 2.4) d.marks.add(MK.soot, { x:S.x+S.nx*.004, y:S.y+.3, z:S.z+S.nz*.004, nx:S.nx, nz:S.nz, w:1.3, h:1.5, level:.7, layer:LAYER.soot, house:b.at(S.x-S.nx*.3, S.z-S.nz*.3) }); return out;
  }
  /** shop fronts, entrances, shutters: blown in, or out when it happens behind them. Panes that may break go to L */
  *fronts(w, L) {
    const { g, d } = this, b = g.buildings, far = this.reach(w, 300), S = d.spot; for (let i = Math.floor((w.x-far)/64); i <= Math.floor((w.x+far)/64); i++) for (let j = Math.floor((w.z-far)/64); j <= Math.floor((w.z+far)/64); j++) for (const G of b.gc?.get(i*4096+j)?.l || []) {
      const dx = w.x-G.x, dz = w.z-G.z; if (dx*dx+dz*dz > (far+G.w)**2 || G.open && !G.room || G.hurt) continue; const out = dx*G.nx+dz*G.nz, u0 = dx*G.nz-dz*G.nx, u = clamp(u0, -G.w/2, G.w/2), l = Math.hypot(u0-u, out, w.y-G.y-1.2), in_ = out < 0 && out > -7 && Math.abs(u0) < G.w/2+3 && b.at(w.x, w.z) === G.B; if (out < .05 && !in_ || l > far) continue;
      const X = G.x+G.nz*u, Z = G.z-G.nx*u, q = this.at(w, l)*(.4+.6*Math.min(1, Math.abs(out)/(l || 1)))*this.free(w, X, G.y+1.2, Z, .75), E = q*G.w*G.h, shut = /shutter|garage/.test(G.o.name); if (E >= d.need(G)) { const h = Math.hypot(X-w.x, Z-w.z) || 1, v = clamp(Math.sqrt(q*.004), 2, 7); d.burst(G, u, G.w/2, { E, how:'blast', by:w.by, vx:(X-w.x)/h*v, vz:(Z-w.z)/h*v, deep:1.4 }); yield; continue; }
      if (shut) { if (E > PARTS.shutter[0]*2) { d.dentFront(G, 2.5, E, { x:X, y:G.y+1.2, z:Z, r:G.w/2, how:'blast', by:w.by }); yield; } continue; } const e = g.facades.E.get(G.B.id), at = e?.D && g.facades.front(G); if (at && !S.mesh(e.D.G[at[0]].a[at[1]*S9])) yield* g.facades.need(e.D, 0); if (at) S.glassOf(e.D.G[at[0]].a[at[1]*S9]).forEach((c, k) => { const p = S.partPane(e, at[0], at[1], k), l = Math.hypot(p.x-w.x, p.y-w.y, p.z-w.z), E = this.at(w, l)*4*p.w*p.h*WAVE.glass*rnd(.7, 1.4); if (E > least(GLASS[p.g])) L.push({ l, p, G, E }); }); yield; }
  }
  /** windows that look at it */
  *panes(w, L) {
    const { d } = this, S = d.spot, b = this.g.buildings, far = Math.min(90, this.reach(w, GLASS.old.hard*GLASS.old.crack/(3*WAVE.glass))), seen = new Set(), { x, y, z } = w; for (let i = Math.floor((x-far)/64); i <= Math.floor((x+far)/64); i++) for (let j = Math.floor((z-far)/64); j <= Math.floor((z+far)/64); j++) for (const B of b.cells.get(i*4096+j) || []) {
      if (seen.has(B.id) || B.skip || B.lm || !B.edges || !b.stands(B)) continue; seen.add(B.id); if (Math.hypot(Math.max(B.bb[0]-x, 0, x-B.bb[2]), Math.max(B.bb[1]-z, 0, z-B.bb[3])) > far) continue; const D = S.plan(B), o = { B };
      for (const f of D.F) { if (!f.cols) continue; const rows = f.cells.length/4/f.cols; for (let c = 0; c < f.cols; c++) { const p = on(f, (c+.5)*f.W), dx = x-p[0], dz = z-p[1], out = dx*p[2]+dz*p[3], h = dx*dx+dz*dz; if (out < .05 || h > far*far) continue; for (let k = 0; k < rows; k++) {
        o.f = f; o.t = (c+.5)*f.W; o.y = (k ? B.gf+(k-1)*B.fh : 0)+1.4; const dy = B.y0+o.y-y, l = Math.sqrt(h+dy*dy); if (l > far) { if (dy > 0) break; continue; } if (!S.stands(D, f, o.t, o.y)) continue; S.bay(o); if (o.tile < 0 || !k && d.gateOf(o)) continue; const q = this.at(w, l)*4*WAVE.glass*(.35+.65*out/l); S.rects(o).slice().forEach((r, n) => { if (r[3]-r[1] < .1) return; const p = S.paneOf(o, r, n), G = GLASS[p.g], E = q*p.w*p.h*rnd(.6, 1.5); if (E > least(G)) L.push({ l, p, E }); }); } } yield; } }
  }
}
