// Weight on two feet. A push does not play a clip of staggering: it sets the weight in motion and the feet have to get to where the weight is going to be. (An upside-down
// pendulum: the place that stops it lies ahead of the weight by its speed / OM.) Kerbs, walls, cars, tables and other people are in the way, hands catch hold of what they can
// reach, and whoever does not get a foot there in time falls with the speed he had. The same for the player and for everybody on the street.
import { B, NB } from '../actors/anim.js';
import { clamp, damp, smooth, wrap } from '../core/util.js';
import { G as K, groups } from '../phys/world.js';
import { reach, rot, turn } from './body.js';
const HARD = groups(0xffff, K.STATIC|K.THIN|K.CAR|K.PROP|K.KIN), foot = m => ({ m, x:0, y:0, z:0, yaw:0, t:1, T:.25, x0:0, y0:0, z0:0, a0:0, x1:0, y1:0, z1:0, a1:0, h:.07, on:true }), LEG = [[B.thighL, B.calfL, B.footL], [B.thighR, B.calfR, B.footR]], ARM = [[B.armL, B.foreL, B.handL], [B.armR, B.foreR, B.handR]], P2 = [0,0], SOLE = .06;
export class Balance {
  constructor(f) { this.f = f; this.C = f.C; this.on = false; this.w = 0; this.vx = this.vz = 0; this.F = [foot(1), foot(-1)]; this.tone = 1; this.wait = 0; this.steps = 0; this.last = -1; this.out = 0; this.lx = this.lz = 0; this.fl = 0; this.ph = 0; this.drop = 0; this.tw = 0; this.age = 9; this.hold = null; this.ground = 0; this.ux = this.uz = 0; this.fx = this.fz = 0; this.stuck = 0; this.reach = .9; this.pace = .25; this.slam = 0; this.hw = [0,0]; this.see = 0; }
  /** still fighting for the balance? */
  get wild() { return this.on && !this.easy && (this.out > .02 || !this.F[0].on || !this.F[1].on || Math.hypot(this.vx, this.vz) > .3); }
  /** how sure-footed somebody is: metres he can step to save himself, seconds a step takes */
  able() {
    const f = this.f, o = f.o, A = o.ail, old = o.old || 0, tired = 1-f.stam, drunk = o.drunk || 0; let r = .70, t = .20; r -= old*.13+tired*.20+drunk*.12; t += old*.045+tired*.06+drunk*.05; if (A) { r *= 1-.35*Math.min(1, Math.abs(A.limp || 0)); t += .04*Math.abs(A.limp || 0); } const w = 1-this.tone; this.reach = Math.max(.30, r*(1-.5*w)); this.pace = t*(1+.55*w);
  }
  /** feet as they are drawn now become feet of the world */
  begin() {
    const f = this.f, a = f.an, A = f.at, s = f.s, c = Math.cos(A.yaw), n = Math.sin(A.yaw), o = f.o; if (!a.G[B.head*7+5]) a.solve(); const G = a.G, y = this.C.g.phys.floor(o.x, o.z, o.y+.7, 1.6); this.ground = y === null ? o.y : Math.abs(y-o.y) < .45 ? y : o.y;
    for (let i = 0; i < 2; i++) { const q = this.F[i], k = LEG[i][2]*7+4, x = G[k]*s, z = G[k+2]*s; q.x = q.x0 = q.x1 = A.x+x*c+(z+SOLE*s)*n; q.z = q.z0 = q.z1 = A.z-x*n+(z+SOLE*s)*c; q.y = this.ground; q.yaw = q.a1 = A.yaw; q.on = true; q.t = 1; q.lift = Math.max(0, (G[k+1]-a.sk.bind[k+1])*s); }
    a.bal = this; this.on = true; this.easy = false; this.steps = 0; this.last = -1; this.age = 0; this.hold = null; this.stuck = 0; this.lx = this.lz = 0; if (this.w < .05) this.drop = 0; this.able();
  }
  /** a push that changes the speed of the body by x z metres per second; o.tone = how much strength is left in the legs (1 all, 0 none), o.wait = seconds before the first step, o.twist = turn */
  push(x, z, o = {}) {
    const f = this.f, m = f.me ? f.o : null; if (!this.on) { this.vx = m ? m.vx*.6 : f.vx*.6; this.vz = m ? m.vz*.6 : f.vz*.6; this.begin(); } this.easy = false; this.vx += x; this.vz += z; const v = Math.hypot(this.vx, this.vz); if (v > 4.4) { this.vx *= 4.4/v; this.vz *= 4.4/v; } if (o.tone !== undefined) this.tone = Math.min(this.tone, o.tone); this.wait = Math.max(this.wait, o.wait ?? .07); this.tw += o.twist || 0; this.age = 0; this.able(); this.see = 0;
  }
  /** a leg is kicked away: the foot flies in the direction of the kick and has to be put down again */
  swept(i, dx, dz, d) { const q = this.F[i]; if (!q.on || !this.F[1-i].on) return; q.x0 = q.x; q.z0 = q.z; q.y0 = q.y; q.a0 = q.yaw; q.x1 = q.x+dx*d*1.7; q.z1 = q.z+dz*d*1.7; q.y1 = q.y; q.a1 = q.yaw; q.t = 0; q.T = .30; q.h = .12; q.on = false; this.last = i; }
  /** a force for one step (somebody pulls): metres per second squared */
  pull(ax, az) { this.fx += ax; this.fz += az; if (Math.hypot(ax, az) > 2.5) this.easy = false; }
  stop() { this.on = this.easy = false; this.fx = this.fz = 0; this.hold = null; }
  /** where the feet carry: writes the nearest point under the feet into P2, returns how far away it is */
  under(x, z) { const [a, b] = this.F; let k; if (a.on && b.on) { const dx = b.x-a.x, dz = b.z-a.z, l = dx*dx+dz*dz; k = l > 1e-6 ? clamp(((x-a.x)*dx+(z-a.z)*dz)/l) : 0; } else k = a.on ? 0 : 1; P2[0] = a.x+(b.x-a.x)*k; P2[1] = a.z+(b.z-a.z)*k; return Math.hypot(x-P2[0], z-P2[1]); }
  step(dt) {
    const f = this.f, o = f.o, s = f.s, OM = 3.25/Math.sqrt(s), n = Math.max(1, Math.ceil(dt/.011)), h = dt/n, X = o.x, Z = o.z; let x = X, z = Z; this.age += dt; this.tone = Math.min(1, this.tone+dt*(.55-.3*(1-f.stam))); this.slam = Math.max(0, this.slam-dt); this.able(); this.wall(x, z); this.apart(x, z, dt);
    for (let i = 0; i < n; i++) {
      for (const q of this.F) if (!q.on) { q.t += h/q.T; if (q.t >= 1) this.land(q); }
      if (this.wait > 0) this.wait -= h; if (this.stuck > 0) this.stuck -= h; const kx = x+this.vx/OM, kz = z+this.vz/OM, d = this.under(kx, kz), r = .105*s*(.5+.5*this.tone); this.out = d-r; const sx = P2[0], sz = P2[1];
      // the feet press where it helps most, as far as they reach
      const [a, b] = this.F, mx = (a.x1+b.x1)/2, mz = (a.z1+b.z1)/2; let cx = kx+(kx-mx)*.8, cz = kz+(kz-mz)*.8; const e = this.under(cx, cz); if (e > r) { cx = P2[0]+(cx-P2[0])*r/e; cz = P2[1]+(cz-P2[1])*r/e; }
      const calm = this.easy; let ax = calm ? (mx-x)*14-this.vx*8+this.fx : OM*OM*(x-cx)+this.fx, az = calm ? (mz-z)*14-this.vz*8+this.fz : OM*OM*(z-cz)+this.fz; const H = this.hold; if (H) { const v = this.vx*H.nx+this.vz*H.nz, g = H.d-(H.back ? .27 : .34); if (v < 0 && g < .34) { const k = Math.min(-v/h*.5, (H.back ? 9 : 16)*(.4+.6*this.tone)*smooth(.34, .02, g)); ax += H.nx*k; az += H.nz*k; } }
      this.vx += ax*h; this.vz += az*h; const D = 1-1.1*h; this.vx *= D; this.vz *= D;
      if (H) { const v = this.vx*H.nx+this.vz*H.nz; H.d += v*h; if (H.d < H.min && v < 0) { this.crash(H, -v); if (!this.on) return; this.vx -= H.nx*v*1.16; this.vz -= H.nz*v*1.16; H.d = H.min; } }
      x += this.vx*h; z += this.vz*h; if (!calm && this.out > .012 && this.wait <= 0 && a.on && b.on && this.stuck <= 0) this.go(kx, kz, sx, sz, OM, r, x, z); else if (a.on && b.on && (calm || this.out < -.01 && this.age > .25 && Math.hypot(this.vx, this.vz) < .22)) { this.easy = true; this.settle(x, z); }
      const q = Math.min(a.on ? Math.hypot(x-a.x, z-a.z) : 9, b.on ? Math.hypot(x-b.x, z-b.z) : 9), away = (x-P2[0])*this.vx+(z-P2[1])*this.vz > 0; if (!calm && q > (.80-.26*(1-this.tone))*s && away) { this.fall(); return; }
    }
    this.ux = (x-X)/dt; this.uz = (z-Z)/dt; this.fx = this.fz = 0; if (Math.abs(this.tw) > .02) { o.yaw += this.tw*dt; this.tw *= Math.exp(-5*dt); }
    if (this.easy && this.age > .4 && this.tone > .8 && this.F[0].on && this.F[1].on && Math.hypot(this.vx, this.vz) < .06 && !this.f.grip) { this.vx = this.vz = 0; this.stop(); }
  }
  /** a foot goes where the weight will be when it arrives */
  go(kx, kz, sx, sz, OM, r, x, z) {
    const f = this.f, o = f.o, s = f.s, l = Math.hypot(kx-sx, kz-sz) || 1, ex = (kx-sx)/l, ez = (kz-sz)/l, c = Math.cos(o.yaw), n = Math.sin(o.yaw), lat = ex*c-ez*n, T = this.pace*(1+.25*clamp(1-this.out*4)); let best = 0, bs = -9;
    for (let i = 0; i < 2; i++) { const q = this.F[i], p = this.F[1-i], g = this.aim(q, p, kx, kz, ex, ez, OM, r, T, c, n), k = Math.hypot(g[0]-q.x, g[1]-q.z)-(i === this.last ? .22 : 0)+(Math.abs(lat) > .75 && q.m*lat > 0 ? .16 : 0); if (k > bs) { bs = k; best = i; } }
    const q = this.F[best], p = this.F[1-best], g = this.aim(q, p, kx, kz, ex, ez, OM, r, T, c, n); this.lift(q, p, g[0], g[1], T, best);
  }
  aim(q, p, kx, kz, ex, ez, OM, r, T, c, n) {
    const s = this.f.s, px = p.x+ex*r, pz = p.z+ez*r, E = Math.exp(OM*T); let tx = px+(kx-px)*E+ex*.03, tz = pz+(kz-pz)*E+ez*.03; tx += c*q.m*.085*s; tz -= n*q.m*.085*s; let dx = tx-p.x, dz = tz-p.z; const side = (dx*c-dz*n)*q.m, min = .13*s; if (side < min) { dx += c*q.m*(min-side); dz -= n*q.m*(min-side); } const d = Math.hypot(dx, dz), R = this.reach*s; if (d > R) { dx *= R/d; dz *= R/d; } return this.T2 = [p.x+dx, p.z+dz];
  }
  /** the foot leaves the ground: looks for a wall, a kerb or a step on its way */
  lift(q, p, tx, tz, T, i) {
    const f = this.f, g = this.C.g, P = g.phys, s = f.s, o = f.o; let dx = tx-q.x, dz = tz-q.z, d = Math.hypot(dx, dz); if (d < .03) { this.wait = .05; return; } const ux = dx/d, uz = dz/d, w = P.cast(q.x, this.ground+.32, q.z, ux, 0, uz, d+.14, HARD, f.me ? o.body : undefined); if (w < d+.14) { d = Math.max(.02, w-.14); tx = q.x+ux*d; tz = q.z+uz*d; }
    const y = P.floor(tx, tz, this.ground+.55, 1.5), y1 = y === null ? this.ground : y, up = y1-this.ground, blind = ux*Math.sin(o.yaw)+uz*Math.cos(o.yaw) < .35, v = Math.hypot(this.vx, this.vz);
    q.h = .05+Math.min(.09, d*.10)*(.5+.5*this.tone); if (up > q.h+.02 && blind && v > .75 && f.C.rand() < .30+.35*v) { // the heel hits the kerb
      let k = .5; for (let a = 0, b = 1, j = 0; j < 4; j++) { k = (a+b)/2; const e = P.floor(q.x+(tx-q.x)*k, q.z+(tz-q.z)*k, this.ground+.55, 1.5); if (e !== null && e-this.ground > .05) b = k; else a = k; } tx = q.x+(tx-q.x)*Math.max(.05, k-.12); tz = q.z+(tz-q.z)*Math.max(.05, k-.12); this.stuck = .34; this.trip = true; } else if (up < -.5) { this.trip = true; this.stuck = .5; return; }
    q.x0 = q.x; q.z0 = q.z; q.y0 = q.y; q.a0 = q.yaw; q.x1 = tx; q.z1 = tz; q.y1 = Math.abs(up) < .5 && !(this.stuck > 0) ? y1 : q.y; q.a1 = o.yaw+q.m*.16; q.t = 0; q.T = Math.max(.15, T*(.72+.4*Math.min(1, d))); q.on = false; q.w = false; this.last = i; this.steps++;
  }
  land(q) { const f = this.f, v = Math.hypot(this.vx, this.vz); q.on = true; q.t = 1; q.x = q.x1; q.z = q.z1; q.y = q.y1; q.yaw = q.a1; q.lift = 0; this.ground = q.y; const k = this.easy ? 1 : 1-.12*this.tone; this.vx *= k; this.vz *= k; this.drop = Math.min(.2, this.drop+.018*v); f.stam = Math.max(0, f.stam-.01*v); this.C.g.sound.ev?.step?.(q.x, q.y, q.z, v > 1.2 ? 1 : 0, f.me); }
  /** stable again: the feet come back under the hips with small steps */
  settle(x, z) {
    const f = this.f, o = f.o, s = f.s, c = Math.cos(o.yaw), n = Math.sin(o.yaw); let b = -1, bd = .13; for (let i = 0; i < 2; i++) { const q = this.F[i], lx = q.m*.11*s, lz = (q.m > 0 ? .10 : -.12)*s, tx = x+lx*c+lz*n, tz = z-lx*n+lz*c, d = Math.hypot(tx-q.x, tz-q.z)-(i === this.last ? .03 : 0); if (d > bd) { bd = d; b = i; this.sx = tx; this.sz = tz; } } if (b >= 0) this.lift(this.F[b], this.F[1-b], this.sx, this.sz, this.pace*1.15, b);
  }
  // ------------------------------------------------------------------ what stands around
  /** what is in the way of the body: a wall to lean on, a car, a table that is too low to hold anybody */
  wall(x, z) {
    const f = this.f, o = f.o, v = Math.hypot(this.vx, this.vz), H = this.hold; if (v < .22) { if (H && H.d > .6) this.hold = null; return; } if (H && H.t > this.C.g.time && this.vx*H.nx+this.vz*H.nz < 0) return; const P = this.C.g.phys, ux = this.vx/v, uz = this.vz/v, me = f.me ? o.body : undefined, y = o.y ?? 0, R = .95; let q = P.castN(x, y+1.12, z, ux, 0, uz, R, HARD, me), low = false; if (!q) { q = P.castN(x, y+.62, z, ux, 0, uz, R, HARD, me); low = !!q; } if (!q) { this.hold = null; return this.crowd(x, z, ux, uz, v); }
    let nx = q.normal.x, nz = q.normal.z; const l = Math.hypot(nx, nz); if (l < .4) { this.hold = null; return; } nx /= l; nz /= l; if (nx*ux+nz*uz > -.15) return; const col = q.collider, t = q.timeOfImpact, d = -(ux*nx+uz*nz)*t, back = -(nx*Math.sin(o.yaw)+nz*Math.cos(o.yaw)); this.hold = { x:x+ux*t, y:y+(low ? .62 : 1.12), z:z+uz*t, nx, nz, d, back:back < -.2, side:nx*Math.cos(o.yaw)-nz*Math.sin(o.yaw), low, col, car:col.parent()?.userData?.car || null, it:col.item || null, min:back < -.2 ? .20 : .24, t:this.C.g.time+.12 };
  }
  /** somebody else stands there: he gets a part of the push, and gives a part of his hold */
  crowd(x, z, ux, uz, v) {
    const C = this.C, me = this.f, T = C.g.time; if (v < .8 || this.see > T) return; const hit = (q, V) => { const dx = q.x-x, dz = q.z-z, a = dx*ux+dz*uz, d = Math.hypot(dx, dz); if (d > .52 || a < .1 || Math.abs((q.y ?? 0)-(me.o.y ?? 0)) > 1) return false; this.see = T+.5; const F = C.of(V); if (!F.up || F === me || F.grip) return false; const k = clamp(v*.42, .3, 1.5); F.bal.push(ux*k, uz*k, { wait:.09 }); if (!F.me) { F.o.busy = Math.max(F.o.busy || 0, T+.5); F.stun = Math.max(F.stun, .25); F.o.mood = 1; } this.vx *= .6; this.vz *= .6; C.play('grab', F, .5); C.leaned?.(me, F, v); return true; };
    if (!me.me && C.me.up && hit(C.g.player, 'player')) return; for (const p of C.g.people.near) if (p !== me.o && !p.gone && !p.rag && !p.frozen && !p.inCar && hit(p, p)) return;
  }
  /** two bodies are never in the same place */
  apart(x, z, dt) { const C = this.C, me = this.f; if (me.grip) return; if (!me.me && C.me.up) this.away(C.g.player, x, z, dt); for (const p of C.g.people.near) if (p !== me.o && !p.gone && !p.rag && !p.frozen && !p.inCar) this.away(p, x, z, dt); }
  away(q, x, z, dt) { const dx = x-q.x, dz = z-q.z, d2 = dx*dx+dz*dz; if (d2 > .194 || d2 < 1e-6) return; const d = Math.sqrt(d2), k = (.44-d)*34*dt/d; this.vx += dx*k; this.vz += dz*k; }
  /** the body meets something hard with v metres per second */
  crash(H, v) { if (v < .55 || this.slam > 0) return; this.slam = .35; if (this.C.slammed(this.f, H, v)) this.stop(); }
  fall() { const v = this.trip; this.trip = false; this.stop(); this.C.tumble(this.f, this.vx, this.vz, { trip:v, tone:this.tone }); }
  // ------------------------------------------------------------------ the picture
  /** the clip keeps trunk and arms, the feet stand where they really are */
  pose(G, dt) {
    this.w = this.on ? Math.min(1, this.w+dt*16) : Math.max(0, this.w-dt*5); if (this.w <= 0) return; const f = this.f, A = f.at, s = f.s, c = Math.cos(A.yaw), n = Math.sin(A.yaw), w = smooth(0, 1, this.w), a = f.an, I = a.sk.bind; let sx = 0, sz = 0, sw = 0; for (const q of this.F) { const k = q.on ? 1 : .35; sx += q.x*k; sz += q.z*k; sw += k; } sx = sx/sw-A.x; sz = sz/sw-A.z;
    // the trunk leans the way the weight has gone, a little late, and the arms swing against it
    const tx = -(sx*c-sz*n)/(.98*s), tz = -(sx*n+sz*c)/(.98*s); this.lx = damp(this.lx, clamp(tx, -.5, .5), 11, dt); this.lz = damp(this.lz, clamp(tz, -.55, .5), 11, dt); const L = Math.hypot(this.lx, this.lz), wild = this.on ? clamp((this.out+.02)*5+(this.steps > 1 ? .2 : 0)+L*.7)*smooth(.06, .22, this.age) : 0; this.fl = damp(this.fl, wild, wild > this.fl ? 12 : 4, dt); this.ph += dt*(7+5*this.fl);
    if (L > .01) { rot(G, B.pelvis, this.lz*.55*w, 0, -this.lx*.55*w); rot(G, B.spine1, this.lz*.30*w, 0, -this.lx*.30*w); rot(G, B.neck, -this.lz*.35*w, 0, this.lx*.35*w); }
    // hips as low as the feet ask for; weak knees sink
    let low = .03*this.fl+(1-this.tone)*(.10+.03*Math.sin(this.ph*1.3)); const M = this.M ||= [[0,0,0,0],[0,0,0,0]], len = this.len ||= Math.hypot(I[B.calfL*7+4]-I[B.thighL*7+4], I[B.calfL*7+5]-I[B.thighL*7+5], I[B.calfL*7+6]-I[B.thighL*7+6])+Math.hypot(I[B.footL*7+4]-I[B.calfL*7+4], I[B.footL*7+5]-I[B.calfL*7+5], I[B.footL*7+6]-I[B.calfL*7+6]);
    for (let i = 0; i < 2; i++) { const q = this.F[i], m = M[i]; let x = q.x, z = q.z, y = q.y+(q.lift || 0)*Math.max(0, 1-this.age*8), yaw = q.yaw, up = 0; if (!q.on) { const k = smooth(0, 1, q.t); x = q.x0+(q.x1-q.x0)*k; z = q.z0+(q.z1-q.z0)*k; y = q.y0+(q.y1-q.y0)*smooth(0, .7, q.t); up = Math.sin(Math.PI*Math.min(1, q.t*1.04))*q.h; yaw = q.a0+wrap(q.a1-q.a0)*k; } const dx = x-SOLE*s*Math.sin(yaw)-A.x, dz = z-SOLE*s*Math.cos(yaw)-A.z; m[0] = (dx*c-dz*n)/s; m[2] = (dx*n+dz*c)/s; m[1] = (y+up-A.y)/s+I[LEG[i][2]*7+5]; m[3] = wrap(yaw-A.yaw); const T = LEG[i][0]*7+4, h = Math.hypot(m[0]-G[T], m[2]-G[T+2]), lim = len*.985, v = h < lim ? Math.sqrt(lim*lim-h*h) : .2; low = Math.max(low, G[T+1]-m[1]-v); }
    this.drop = damp(this.drop, low, low > this.drop ? 24 : 7, dt); const dy = Math.max(this.drop, low*.8)*w; for (let b = 0; b < NB; b++) G[b*7+5] -= dy;
    for (let i = 0; i < 2; i++) {
      const [t, k, e] = LEG[i], m = M[i], q = this.F[i], E = e*7, q0 = G[E], q1 = G[E+1], q2 = G[E+2], q3 = G[E+3], T = t*7+4, far = Math.hypot(m[0]-G[T], m[2]-G[T+2]), heel = q.on ? smooth(.34, .62, far)*.5 : .35*Math.sin(Math.PI*q.t), y = m[3], px = Math.sin(y)+q.m*.12, pz = Math.cos(y); reach(G, t, k, e, m[0], m[1]+heel*.10, m[2], px, .12, pz, w);
      const X = -G[E], Y = -G[E+1], Z = -G[E+2], W = G[E+3]; turn(G, e, q3*X+q0*W+q1*Z-q2*Y, q3*Y-q0*Z+q1*W+q2*X, q3*Z+q0*Y-q1*X+q2*W, q3*W-q0*X-q1*Y-q2*Z); const h = y*w/2; turn(G, e, 0, Math.sin(h), 0, Math.cos(h)); if (heel > .02) rot(G, e, Math.cos(y)*heel*w, 0, -Math.sin(y)*heel*w);
    }
    const u = this.fl*w; if (u > .02 && !f.item && !f.grip) { const z = this.lz, x = this.lx, back = clamp(-z*3+.2), fwd = clamp(z*3); for (let i = 0; i < 2; i++) { const m = i ? -1 : 1, j = this.ph+i*2.2, far = clamp(.5-m*x*2.2, .1, 1.2); rot(G, ARM[i][0], (-.85*back-.95*fwd+.38*Math.sin(j)*(1-fwd))*u, 0, m*(.25+.85*far+.22*Math.cos(j))*u); rot(G, ARM[i][1], -.25*u, 0, 0); } }
    // hands on what stands there
    const H = this.hold; for (let i = 0; i < 2; i++) { const m = i ? -1 : 1, on = H && !H.low && this.on && H.d < .66 && !(f.item && i) && (H.back ? H.d < .42 : true) && (Math.abs(H.side) < .55 || H.side*m < 0); this.hw[i] = damp(this.hw[i], on ? 1 : 0, on ? 15 : 7, dt); const k = this.hw[i]*w; if (k < .03 || !H) continue; const X = H.x-A.x-H.nz*m*.24*(H.back ? 1 : -1), Z = H.z-A.z+H.nx*m*.24*(H.back ? 1 : -1), gx = (X+H.nx*.03)*c-(Z+H.nz*.03)*n, gz = (X+H.nx*.03)*n+(Z+H.nz*.03)*c, y = (H.y-A.y)/s+(H.back ? -.22 : .22+H.d*.2); reach(G, ...ARM[i], gx, y, gz, m*.8, -.7, H.back ? -.5 : -.2, k); }
  }
}
