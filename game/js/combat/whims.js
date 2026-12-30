// What goes wrong before an accident. For a few seconds somebody does not look, does not brake, opens a door or mixes up the pedals; the rest is physics.
// A plan = { k: cause (data/crash.js), c: who does it, o: the other one, by: whose fault it is told as, s: seconds until it is given up }.
// A car with `whim` asks it for its speed wish (cars.js steerAI): f(c, a) gets the ordinary wish and returns another one; drive(v) takes the pedals away altogether.
import { Car } from '../actors/cars.js';
import { GR } from '../phys/world.js';
import { clamp, dist2, wrap } from '../core/util.js';
import { Driver, seen } from './drive.js';
import { CAUSES } from '../../data/crash.js';
import { goTo } from './brains.js';
const R = Math.random, any = L => L[R()*L.length|0], BIG = /bus|truck|sherut|water/;
export class Whims {
  constructor(K) { this.K = K; this.g = K.g; this.now = null; this.try_ = 0; }
  // ------------------------------------------------------------------ looking around
  /** cars with an ordinary driver near the player */
  cars(bike) { const g = this.g, P = g.player.pos, L = []; for (const c of g.cars.active) { if (!c.ai || !c.v || c.whim || c.rider || !!c.v.bike !== !!bike || c.duty || c.mission || c.piled || !c.link || c.v.uy < .8) continue; const d = dist2(c.x, c.z, P.x, P.z); if (d < 76*76 && d > 10*10) L.push(c); } return L.sort(() => R()-.5); }
  hl(c) { return this.g.look.model(c.type).len/2; }
  /** the next one in the same lane: free distance between the bumpers */
  lead(c) { const l = c.link; let b = null, gap = 1e9; for (const o of l.cars[c.lane]) if (o !== c && o.s > c.s && o.s-c.s < gap) { gap = o.s-c.s; b = o; } if (!b && c.nextLink) { const left = l.len-c.s; for (const o of c.nextLink.cars[c.nextLane] || []) if (o.s+left < gap) { gap = o.s+left; b = o; } } return b ? { o:b, gap:gap-this.hl(c)-this.hl(b) } : null; }
  /** will this one brake soon by itself? */
  slows(o, v) { const l = o.link, G = this.g.graph; return (o.speed || 0) < v-3 || l?.sig >= 0 && G.light(l) === 2 && (l.stop || l.len-3)-o.s < 26 && o.speed > 2.5; }
  visible(c, far = 85) { return this.wide || seen(this.g, c.x ?? c.v.x, c.z ?? c.v.z, far); }
  // ------------------------------------------------------------------ causes
  /** eyes somewhere else: sees what is in front only when it is `see` seconds away */
  blind(c, o, see, top = 99) { const w = c.whim = { k:'blind', o, see, blind:true, v:Math.min(top, Math.max(c.speed, 7)) }; w.f = (q, a) => { if (!w.blind) return a; const L = this.lead(q); let gap = 1e9, vo = 0; if (L) { gap = L.gap; vo = L.o.speed || 0; } if (o && o.x !== undefined && (!L || L.o !== o)) { const v = q.v, dx = (o.v?.x ?? o.x)-v.x, dz = (o.v?.z ?? o.z)-v.z, f = dx*v.fx+dz*v.fz; if (f > 0) { const d = f-this.hl(q)-(o.type ? .9 : .3); if (d < gap) { gap = d; vo = o.v ? Math.max(-9, o.v.vx*v.fx+o.v.vz*v.fz) : 0; } } } if (gap < .8+(q.speed-vo)*w.see) { w.blind = false; return Math.min(a, -7); } return clamp((w.v-q.speed)*.8, -1.5, 2); }; return w; }
  /** stands on the brake after `wait` seconds, looks around, drives on */
  halt(c, wait, hold = 2.6) { const w = c.whim = { k:'halt', t:wait }; w.f = (q, a) => { w.t -= .05; if (w.t > 0) return a; if (w.t < -hold) { c.whim = null; return a; } return -8.5; }; return w; }
  phone(L) { for (const c of L) { if (c.speed < 5.5) continue; const q = this.lead(c); if (!q || q.gap < 4 || q.gap > 34 || !this.slows(q.o, c.speed) || !this.visible(c)) continue; this.blind(c, q.o, .14+R()*.26); return { c, o:q.o, by:c }; } }
  taxi(L) { return this.sudden(L, o => o.type === 'taxi', .12+R()*.2); }
  cat(L) { const p = this.sudden(L, o => !BIG.test(o.type), .10+R()*.18); if (p) this.kitten(p.o); return p; }
  /** the one in front stops dead, the one behind is too close and too slow */
  sudden(L, fit, see) { for (const c of L) { if (c.speed < 6) continue; const q = this.lead(c); if (!q || q.gap < 2 || q.gap > 13 || q.o.speed < 5 || !q.o.ai || !q.o.v || q.o.v.bike || !fit(q.o) || !this.visible(q.o)) continue; this.blind(c, q.o, see); this.halt(q.o, .25); return { c, o:q.o, by:q.o }; } }
  kitten(o) { const A = this.g.life?.animals, v = o.v; if (!A?.put || !v) return; const s = R() < .5 ? 1 : -1, d = this.hl(o)+7.5, x = v.x+v.fx*d+v.rx*s*2.6, z = v.z+v.fz*d+v.rz*s*2.6; try { const a = A.put('cat', x, z, { yaw:Math.atan2(-v.rx*s, -v.rz*s) }); a.keep = true; a.go(x-v.rx*s*8.5, z-v.rz*s*8.5, 5.2, () => { a.keep = false; a.flee(o.x, o.z, 1); }); } catch (e) { /* no cat, he only thought so */ } }
  wet(L) { if (this.g.sky.rain < .25 && !(this.wide || R() < .3)) return; for (const c of L) { if (c.speed < 7) continue; const q = this.lead(c); if (!q || q.gap < 5 || q.gap > c.speed*c.speed/5 || !this.slows(q.o, c.speed) || !this.visible(c)) continue; const w = c.whim = { k:'wet', f:(k, a) => { if (k.v) k.v.muScale = a < -1 ? .20 : 1; return a; } }; w.o = q.o; return { c, o:q.o, by:c }; } }
  /** over the red light: so fast that he meets one of those who have green */
  red(L) {
    const G = this.g.graph; for (const c of L) { const l = c.link; if (!(l.sig >= 0) || G.light(l) !== 2 || c.speed < 4.5 || Math.abs(c.turn || 0) > .5) continue; const line = (l.stop || l.len-3)-c.s, q = this.lead(c); if (line < 7 || line > 48 || q && q.gap < line+4) continue; const cx = Math.sin(c.yaw), cz = Math.cos(c.yaw);
      for (const o of L) { if (o === c || o.link === l || o.speed < 4 || BIG.test(o.type) || Math.abs(o.turn || 0) > .5) continue; const m = this.meet(c, o, cx, cz); if (!m || m.a < line || m.a > 64 || m.b < 5 || m.b > 60 || m.v < 7 || m.v > 15) continue; if (o.link.sig >= 0 && G.light(o.link) !== 0 && o.s < (o.link.stop || o.link.len-3)) continue; if (!this.visible(o)) continue; c.nolight = true;
        c.whim = { k:'red', o, f:(k, a) => { const n = this.meet(k, o, Math.sin(k.yaw), Math.cos(k.yaw)); return n && n.a > 0 && n.b > -2 ? clamp((clamp(n.v, 6, 15.5)-k.speed)*1.5, -4, 3.6) : a; } }; return { c, o, by:c }; } }
  }
  /** where two straight ways cross: distances and the speed that brings both there at once */
  meet(c, o, cx, cz) { const ox = Math.sin(o.yaw), oz = Math.cos(o.yaw), dx = o.x-c.x, dz = o.z-c.z, D = cz*ox-cx*oz; if (Math.abs(D) < .6) return null; const a = (dz*ox-dx*oz)/D, b = (cx*dz-cz*dx)/D; return { a, b, v:a/Math.max(.2, b/Math.max(3, o.speed)) }; }
  lane(L) { for (const c of L) { if (c.speed < 4.5 || BIG.test(c.type)) continue; const l = c.link; if (l.len-c.s < 22) continue; for (const o of L) { if (o === c || o.link !== l || Math.abs(o.lane-c.lane) !== 1 || Math.abs(o.s-c.s) > 3.4 || o.speed < 3.5 || !this.visible(c)) continue; const d = (l.off[o.lane]-l.off[c.lane])*.95; c.dodge = 0; c.whim = { k:'lane', o, f:(k, a) => { k.dodge += clamp(d-k.dodge, -.13, .13); k.blink = Math.floor(this.g.time*2.9)%2; return clamp((o.speed-k.speed)*1.2+(o.s-k.s)*.35, -3, 2.2); } }; return { c, o, by:c }; } } }
  /** a rider passes the queue so close that it cannot go well, or somebody opens a door in front of him */
  squeeze(L) { return this.filter(L, false); }
  door(L) { return this.filter(L, true) || this.parked(L); }
  rider(l, lane, s, type) { const g = this.g, K = g.cars, q = g.graph.at(l, s, l.off[lane]); if (seen(g, q.x, q.z, 70) && !this.wide || K.near(q.x, q.z, 4).length) return null; const c = new Car(type, { x:q.x, y:q.y, z:q.z, yaw:q.yaw, c1:any([[.85,.12,.08],[.10,.10,.11],[.92,.92,.90],[.10,.35,.70]]), dirt:.2, ai:true, link:l, lane, s, speed:5.5, mood:.95, blink:0 }); K.plan(c); l.cars[lane].push(c); K.traffic.push(c); c.guest = true; return c; }
  filter(L, door) {
    const bikes = this.cars(true); for (const o of L) { if (o.speed > (door ? 2.5 : 4.5) || o.s < 34 || !this.visible(o, 60) || o.link.len-o.s < 5) continue; let c = bikes.find(b => b.link === o.link && b.lane === o.lane && b.s < o.s-9 && b.s > o.s-55); if (!c && R() < .5) c = this.rider(o.link, o.lane, Math.max(2, o.s-46), any(['scooter', 'scooter', 'escooter', 'bicycle'])); if (!c) continue; const w = this.g.look.model(o.type).wid/2, k = R() < .7 ? 1 : -1, d = (w+(door ? .62 : .24))*k; // l.off grows to the right side of the way
      c.dodge = 0; c.whim = { k:'squeeze', o, f:(b, a) => { const gap = o.s-b.s-this.hl(o); b.dodge += clamp((gap < 26 ? d : 0)-b.dodge, -.09, .09); if (door && gap < Math.max(2.4, b.speed*.62) && gap > 0) this.swing(o, k > 0 ? 1 : 0); return clamp((6.4-b.speed)*1.2, -3, 2.2); } }; return { c, o, by:door ? o : c }; }
  }
  /** a parked car at the side of the road and a rider who passes it */
  parked() {
    const g = this.g; for (const o of g.cars.active) { if (o.slot === undefined || !o.v || o.v.bike || o.piled || BIG.test(o.type) || !this.visible(o, 60)) continue; const n = g.graph.nearest(o.v.x, o.v.z, o.v.y, 8, l => l.go && l.cls !== 'service'); if (!n || n.s < 40 || n.s > n.l.len-4) continue; const p = g.graph.at(n.l, n.s, 0), al = Math.abs(wrap(p.yaw-Math.atan2(o.v.fx, o.v.fz))); let lane = -1, bd = 9; n.l.off.forEach((q, i) => { if (n.l.open[i] !== false && Math.abs(q-n.o) < bd) { bd = Math.abs(q-n.o); lane = i; } }); if (lane < 0 || bd > 4 || bd < 1.2 || al > .5 && al < 2.64) continue; const c = this.cars(true).find(b => b.link === n.l && b.lane === lane && b.s < n.s-9 && b.s > n.s-60) || this.rider(n.l, lane, Math.max(2, n.s-48), any(['scooter', 'escooter', 'bicycle'])); if (!c) continue;
      const w = g.look.model(o.type).wid/2, sg = Math.sign(n.l.off[lane]-n.o), d = n.o+sg*(w+.55)-n.l.off[lane], k = al < 1 ? sg > 0 ? 1 : 0 : sg > 0 ? 0 : 1; c.dodge = 0; c.whim = { k:'door', o, f:(b, a) => { const gap = n.s-b.s; b.dodge += clamp((gap < 24 && gap > -3 ? d : 0)-b.dodge, -.10, .10); if (gap < Math.max(2.6, b.speed*.7) && gap > 0) this.swing(o, k); return Math.min(a, clamp((6.2-b.speed)*1.2, -3, 2.2)); } }; return { c, o, by:o }; }
  }
  /** a door flies open: for four seconds it is a solid thing in the way. k: 0 = left, 1 = right */
  swing(o, k) { if (o.swung || !o.v) return; o.swung = true; const g = this.g, v = o.v, m = g.look.model(o.type), P = g.phys, D = m.doors?.[0], z0 = D?.z ?? .5; this.K.view(o); o.doorT[k] = 1; g.sound?.event?.('car.door.open', { x:v.x, y:v.y+.8, z:v.z, k:.7 }); const s = k ? -1 : 1, X = s*(m.wid/2+.40), Z = z0+.42, col = P.w.createCollider(P.R.ColliderDesc.cuboid(.38, .46, .045).setTranslation(X, .85, Z).setDensity(0).setCollisionGroups(v.colliders?.[0]?.collisionGroups() ?? GR.ray), v.body); o.fold = { col, t:g.time+4.2, k }; (this.folds ||= []).push(o); if (!o.drv) o.drv = g.people.newDriver(o); }
  /** an electric scooter comes against the traffic */
  wrong(L) {
    const g = this.g; for (const c of L) { if (c.speed < 4 || BIG.test(c.type) || !this.visible(c)) continue; const l = c.link, s1 = c.s+34+R()*16; if (s1 > l.len-3) continue; const o = l.off[c.lane]+(R()-.5)*.5, P = [], S = [0], tmp = {}; for (let s = s1; s > Math.max(1, c.s-30); s -= 3) { g.graph.at(l, s, o, tmp); P.push([tmp.x, tmp.y, tmp.z]); if (P.length > 1) { const a = P[P.length-2], b = P[P.length-1]; S.push(S[S.length-1]+Math.hypot(b[0]-a[0], b[2]-a[2])); } } if (P.length < 8 || seen(g, P[0][0], P[0][2], 60) && !this.wide || g.cars.near(P[0][0], P[0][2], 5).length) continue;
      const D = new Driver(g, 'escooter', { x:P[0][0], y:P[0][1], z:P[0][2], yaw:Math.atan2(P[1][0]-P[0][0], P[1][2]-P[0][2]) }, { top:6.2, siren:0, drv:g.people.newDriver({}) }); if (!D.c.drv) return; D.c.c1 = [.1,.1,.11]; D.path = P; D.S = S; D.s = D.i = 0; D.goal = { x:P[P.length-1][0], z:P[P.length-1][2] }; D.stop = 1; D.speed = 5; D.free0 = true; D.at = 1e9; this.blind(c, D.c, .16+R()*.22, 8.5); return { c, o:D.c, by:D.c, D }; }
  }
  /** eyes on the telephone, feet on the road */
  walk(L) {
    const g = this.g; for (const c of L) { if (c.speed < 4 || c.speed > 12 || !this.visible(c)) continue; const v = c.v, h = this.hl(c); for (const p of g.people.near) { if (p.state !== 'walk' || p.own || p.mission || p.duty || p.group || p.home || p.brain || p.crowd !== undefined || !p.alive || p.av.tags.includes('older')) continue; const dx = p.x-v.x, dz = p.z-v.z, f = dx*v.fx+dz*v.fz-h, s = dx*v.rx+dz*v.rz, q = Math.abs(s); if (f < 6 || f > 30 || q < 2 || q > 7.5) continue; const sp = Math.min(c.speed, 8.2), t1 = (q-.5)/1.55, t2 = f/sp; if (Math.abs(t1-t2) > .32) continue; const k = -Math.sign(s), tx = p.x+v.rx*k*(q+5), tz = p.z+v.rz*k*(q+5);
        p.own = 'scene'; p.hold('phone_text', 'upper'); p.brain = (w, dt) => { p.v = 1.55; p.yaw = Math.atan2(tx-p.x, tz-p.z); g.combat.slide(p, Math.sin(p.yaw)*p.v, Math.cos(p.yaw)*p.v, dt); }; this.blind(c, p, .22+R()*.22, 8.2); return { c, o:p, by:c, p }; } }
  }
  /** the wrong pedal: full throttle to where the wheels happen to point, over the pavement into the next wall */
  pedals(L) {
    const g = this.g, P = g.phys, M = g.player.pos; for (const c of L) { if (c.speed > 5 || BIG.test(c.type) || !this.visible(c, 70)) continue; const v = c.v, wb = v.wb || 2.6; let best = null; for (const st of [-1, 1, -.7, .7, -.45, .45, -.25, .25]) { let x = v.x+v.fx*this.hl(c)*.4, z = v.z+v.fz*this.hl(c)*.4, y = Math.atan2(v.fx, v.fz), ok = true, d = 0; const n = 5+R()*5; for (; d < 25 && ok; d += 1) { const sx = Math.sin(y), sz = Math.cos(y), h = P.cast(x+sx*1.9, v.y+.75, z+sz*1.9, sx, 0, sz, 1.4, GR.rag, v.body); if (h < 1.4) { const u = P.last?.collider?.parent()?.userData; ok = d > 6 && !u?.car && P.cast(x+sx*1.2, v.y+1.9, z+sz*1.2, sx, 0, sz, 3) < 3; if (ok) best = { st, n, d }; break; } if (dist2(x+sx*2, z+sz*2, M.x, M.z) < 25) ok = false; for (const p of g.people.near) if (dist2(p.x, p.z, x+sx*2, z+sz*2) < 2.6) { ok = false; break; } x += sx; z += sz; if (d < n) y += Math.tan(-st*.52)/wb; } if (best) break; } if (!best) continue;
      let t = 0; const x0 = v.x, z0 = v.z; c.whim = { k:'pedals', drive:(w, k, dt) => { t += dt; const d = Math.hypot(w.x-x0, w.z-z0); if (k.bang || t > 5) { w.drive(0, 1, 0, 0); return true; } w.drive(w.speed < 7.6 ? 1 : .15, 0, d < best.n ? best.st : 0, 0); return true; } }; return { c, o:null, by:c }; }
  }
  // ------------------------------------------------------------------ the plan
  start(kind = this.only) {
    if (this.now) return this.now; const L = this.cars(), O = kind ? [kind] : Object.keys(CAUSES).filter(k => CAUSES[k].w).map(k => [k, R()**(1/CAUSES[k].w)]).sort((a, b) => b[1]-a[1]).map(q => q[0]); for (const k of O) { const p = this[k]?.(L); if (!p) continue; p.k = k; p.t = 0; p.s = CAUSES[k].s; this.now = p; return p; } return null;
  }
  /** nothing came of it, or it has happened: everybody drives like before */
  stop() { const N = this.now; if (!N) return; this.now = null; for (const c of [N.c, N.o]) if (c?.type) { c.whim = null; c.nolight = false; if (!c.piled) c.dodge = 0; if (c.v) c.v.muScale = 1; } const p = N.p; if (p && !p.gone && !p.rag && p.own === 'scene' && p.state === 'walk') { p.own = null; p.brain = null; p.hold(null); p.arms = null; p.edge = null; } if (N.D && !N.hit) { N.D.top = 5; this.loose = N.D; } }
  update(dt) {
    const g = this.g, N = this.now; for (const o of this.folds || []) if (o.fold && (g.time > o.fold.t || !o.v)) { if (o.v) g.phys.w.removeCollider(o.fold.col, false); o.fold = null; o.swung = false; if (!o.piled) o.doorT[0] = o.doorT[1] = 0; } if (this.folds?.length) this.folds = this.folds.filter(o => o.fold); for (const D of [N?.D, this.loose]) if (D && !D.lost && !D.c.v?.fallen) D.step(dt);
    if (this.loose && (this.loose.lost || this.loose.there || dist2(this.loose.x, this.loose.z, g.player.pos.x, g.player.pos.z) > 100*100) && !seen(g, this.loose.x, this.loose.z)) { this.loose.remove(); this.loose = null; }
    if (!N) return; N.t += dt; const c = N.c; if (N.hit ? N.t > N.hit+1.5 : N.t > N.s || c.gone || !c.v || c.mine || N.o?.gone || N.o?.mine) this.stop();
  }
}
