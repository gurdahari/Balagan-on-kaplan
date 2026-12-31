// Cover. One key: the hero runs the last metres to the wall, pillar, car or low wall he looks at and leans on it. Along it he slides, at its end he peeps, he comes out to aim and goes back when the button is let go.
// Nothing is placed by hand: rays against the physics world find the face of a thing, its height and its ends. Whoever else shoots uses the same finder (find, window).
import { G, groups } from '../phys/world.js';
import { clamp, damp, dampAngle, wrap } from '../core/util.js';
import { COVER as K } from '../../data/weapons.js';
import { B, NB } from '../actors/anim.js';
import { bend, rot } from './body.js';
import { HARD } from './aim.js';
/** what one can hide behind: houses, posts, walls, cars; nothing that rolls away */
const HIDE = groups(0xffff, G.STATIC|G.THIN|G.CAR|G.KIN), STEP = [.2, .42, .66, .95], LOW = [1.02, 1.16, 1.3, 1.42, 1.5], TALL = [1.48];
export class Cover {
  constructor(C) { this.C = C; this.g = C.g; this.now = null; this.hot = 0; this.foe = null; this.foeT = -9; this.near = null; this.nt = 0; this.stats = { n:0, in:0 }; }
  // ------------------------------------------------------------------ finding
  ray(x, y, z, dx, dz, max) { return this.g.phys.cast(x, y, z, dx, 0, dz, max, HIDE); }
  /** is something in the way from here against the normal n, within r metres? */
  hit(x, y, z, nx, nz, r) { return this.g.phys.cast(x, y, z, -nx, 0, -nz, r, HIDE) < r; }
  /** how high the thing goes, 9 = higher than a man, 0 = nothing that hides anybody */
  height(x, y, z, nx, nz, r) { const H = [K.min, .85, 1.1, 1.35, K.high, 1.8], n = H.length; let i = 0; while (i < n && this.hit(x, y+H[i], z, nx, nz, r)) i++; if (!i) return 0; if (i === n) return 9; let a = H[i-1], b = H[i]; for (let q = 0; q < 3; q++) { const m = (a+b)/2; if (this.hit(x, y+m, z, nx, nz, r)) a = m; else b = m; } return (a+b)/2; }
  /** a face at p with the normal n: the place to stand there, or null when it hides nobody */
  spot(px, y, pz, nx, nz, car) {
    const cx = px+nx*.46, cz = pz+nz*.46, f = this.g.phys.cast(cx, y+1, cz, 0, -1, 0, 1.7, HIDE); if (f === Infinity || f < .5) return null; const fy = y+1-f, tx = nz*.17, tz = -nx*.17; if (!this.hit(cx+tx, fy+.55, cz+tz, nx, nz, .8) || !this.hit(cx-tx, fy+.55, cz-tz, nx, nz, .8)) return null;
    const top = this.height(cx, fy, cz, nx, nz, .82); if (!top) return null; const low = top < K.high, off = K.off[low ? 0 : 1]; return { x:px+nx*off, y:fy, z:pz+nz*off, nx, nz, top, low, over:top <= K.over, off, car };
  }
  /** the best place to hide within `reach` metres, looking along `dir` over an angle of `wide` to both sides. from = { x, z } of somebody it has to hide from; not = a place that does not count. Returns a place or null */
  find(x, y, z, dir, reach, from = null, wide = 1.15, n = 13, not = null) {
    const P = this.g.phys; let b = null, bs = 1e9; for (let i = 0; i < n; i++) {
      const k = i%2 ? -(i+1)/2 : i/2, a = dir+k*wide*2/(n-1), s = Math.sin(a), c = Math.cos(a), h = P.castN(x, y+.6, z, s, 0, c, reach+.3, HIDE); if (!h) continue; const N = h.normal, t = h.timeOfImpact, l = Math.hypot(N.x, N.z); if (l < .8) continue; const q = N.x*s+N.z*c > 0 ? -1/l : 1/l, nx = N.x*q, nz = N.z*q, car = h.collider.parent()?.userData?.car || null; if (car?.v && car.v.speed > .8) continue;
      const S = this.spot(x+s*t, y, z+c*t, nx, nz, car); if (!S || Math.abs(S.y-y) > .5 || not && (S.x-not.x)**2+(S.z-not.z)**2 < 2.2) continue; const dx = S.x-x, dz = S.z-z, d = Math.hypot(dx, dz); if (d > reach || d > .35 && P.cast(x, y+.5, z, dx/d, 0, dz/d, d, HARD) < d-.05) continue;
      let r = d*.2+(d > .6 ? Math.abs(wrap(Math.atan2(dx, dz)-dir))*.5 : 0)+(S.over ? 0 : .15); if (from) { const X = from.x-S.x, Z = from.z-S.z, e = -(X*nx+Z*nz)/(Math.hypot(X, Z) || 1); if (e < .2) continue; r += (1-e)*1.4; } else r += (1+nx*Math.sin(dir)+nz*Math.cos(dir))*.45; if (r < bs) { bs = r; b = S; }
    } return b;
  }
  /** from where along the thing can one shoot at T? { u = metres along it (left of somebody who looks at it is +), h = height of the gun } or null; over it as low as possible, else beside it */
  window(N, T, y, low = N.low) {
    const L0 = -N.nz, L1 = N.nx, P = this.g.phys, H = low ? LOW : TALL, free = (u, h) => { const x = N.x+L0*u, z = N.z+L1*u, X = T.x-x, Y = T.y-y-h, Z = T.z-z, l = Math.hypot(X, Y, Z) || 1, m = Math.min(2.6, l-.3); return m < .3 || P.cast(x, y+h, z, X/l, Y/l, Z/l, m, HARD) >= m; }; let b = null, bs = 9;
    for (const h of H) if (free(0, h)) { b = { u:0, h }; bs = h > 1.05 ? .12+(h-1.02)*.45 : 0; break; } for (const s of [1, -1]) { const e = Math.min(1.35, this.ray(N.x, y+.6, N.z, L0*s, L1*s, 1.7)-.3); for (let u = .15; u <= e && u < bs; u += .15) { const h = free(u*s, H[0]) ? H[0] : low && free(u*s, 1.48) ? 1.48 : 0; if (!h) continue; const c = u+(h > 1.05 && low ? .2 : 0); if (c < bs) { bs = c; b = { u:s*Math.min(e, u+.1), h }; } break; } } return b;
  }
  /** who has to be hidden from: the one who shot last, or the one who is being fought */
  peril() { const g = this.g, F = this.foe; if (F && !F.gone && F.alive && g.time-this.foeT < 9) return F; const f = this.C.me.foe; return f?.alive && !f.me ? f.at : null; }
  /** a bullet has come from p */
  shotBy(p) { if (!p) return; this.foe = p; this.foeT = this.g.time; this.hot = this.g.time+20; }
  // ------------------------------------------------------------------ the key
  /** before anything else looks at the buttons */
  keys(dt, l, run, dir) {
    const g = this.g, I = g.input, C = this.C, P = g.player, f = C.me, N = this.now, hot = !!C.arms.cur?.D.gun || this.hot > g.time; if (N && (!P.alive || P.hero.rag || P.car || f.grip || g.missions?.busy)) { this.leave(); return; } if (!N && !hot) { this.near = null; return; }
    if (!N && (this.nt -= dt) <= 0) { this.nt = .3; this.near = P.aiming || f.busy ? null : this.find(P.x, P.y, P.z, l > .05 ? dir : g.rig.yaw, K.reach, null, .8, 5); }
    // pressed in the middle of a roll or lying on the side: it counts as soon as he can
    let ask = I.press('cover') && !C.arms.wheel.open; if (ask) { I.eat('cover', 'kick', 'grab'); if (f.stun > .15 || f.mv && !f.free(true)) { this.wait = g.time+.8; if (f.mv?.q === 'dive') f.mv.held = 99; return; } } else if (this.wait > g.time && f.stun <= .15 && !(f.mv && !f.free(true))) ask = true; if (!ask) return; this.wait = 0; if (f.lying) return;
    const r = K.reach+P.speed*K.run; if (N) { const S = N.k !== 'go' && l > .3 ? this.find(P.x, P.y, P.z, dir, K.far, null, .7, 11, P) : null; if (S) this.take(S); else this.leave(); return; }
    const way = l > .05 && !P.aiming ? dir : g.rig.yaw, F = this.peril(), S = this.find(P.x, P.y, P.z, way, r, F) || F && this.find(P.x, P.y, P.z, way, Math.min(r, 4.5), F, 3.14, 24) || this.find(P.x, P.y, P.z, way, r) || this.find(P.x, P.y, P.z, way, 2.6, null, 3.14, 20); if (S) this.take(S);
  }
  take(S) {
    const P = this.g.player, f = this.C.me; if (P.flat) P.climb.up(); if (f.mv) f.mv = null; f.guard = false; this.stats.n++; if (this.now) this.loose(); this.now = Object.assign(S, { k:'go', t:0, side:1, eL:9, eR:9, aL:false, aR:false, gap:S.off, off_:0, e:0, d:0, bl:0, ba:0, pe:0, miss:0, w:null, wt:0, pt:0, slid:false, duck:false, v0:Math.max(K.go, P.speed), sx:P.x, sz:P.z, st:0, L0:-S.nz, L1:S.nx }); if (this.C.guns.on) this.C.guns.off(f);
  }
  loose() { const N = this.now, P = this.g.player, an = P.hero.an; if (an.fix === N?.fix) an.fix = null; an.layer('cov', null, { fade:.12 }); if (this.C.guns.free) this.C.guns.free(this.C.me); }
  /** away from it; the body stands up unless something is above it */
  leave(soft) { const N = this.now, P = this.g.player, f = this.C.me, an = P.hero.an; if (!N) return; this.loose(); this.now = null; P.crouch = false; this.left = this.g.time; if (!soft && !P.hero.rag && P.alive) { f.legs(0, 0, false); an.loco(.13); } }
  // ------------------------------------------------------------------ one step
  /** true = the cover decides how the body moves */
  step(dt, l, run, dir) {
    const N = this.now, g = this.g, P = g.player, C = this.C, f = C.me, an = P.hero.an, I = g.input; N.t += dt; if (f.step(dt)) { P.vx = f.vx; P.vz = f.vz; if (f.mv?.dodge) this.leave(true); else if (f.stun <= 0 && !f.mv) this.leave(true); return true; }
    P.climb.size(N.low || N.duck ? 1 : 0); if (N.k === 'go') { this.going(N, dt); return true; } const w0 = -N.nx, w1 = -N.nz, s = Math.sin(dir), c = Math.cos(dir), keys = l > .15 && !C.guns.turns, a = keys ? (s*N.L0+c*N.L1)*l : 0, b = keys ? (s*w0+c*w1)*l : 0, yw = Math.atan2(w0, w1), low = N.low || N.duck;
    if (I.press('jump') || I.press('dodge')) { const y = l > .15 ? dir : yw, ahead = Math.abs(wrap(y-yw)) < 1.05; if (N.low && ahead && I.press('jump')) { this.leave(); P.vx = P.vz = 0; if (P.climb.jump(yw, 1, true)) return true; } this.leave(true); f.dodge(Math.sin(y), Math.cos(y)); return true; }
    if (run && l > .3 && !P.aiming && N.t > .12) { this.leave(); return false; } N.off_ = b < -.7 ? N.off_+dt : 0; if (N.off_ > K.let) { this.leave(); return P.aiming; } if (I.press('crouch') && !N.low) N.duck = !N.duck;
    const out = P.aiming && C.guns.on, move = Math.abs(a) > .3 ? a : 0, dirn = Math.sign(move); if (dirn) N.side = dirn; let v = 0; if (!out || N.w?.u === 0 && N.over) { v = move*(out ? 1.3 : K.v[low ? 0 : 1]); if (N.pull) { v = N.pull*K.v[1]*1.3; N.side = N.pull; } } this.feel(N, dt, v !== 0); if (this.now !== N) return true; const end = v > 0 ? N.eL : N.eR; if (v) v = Math.sign(v)*Math.min(Math.abs(v), Math.max(0, end-.17)*11);
    if (out) this.out(N, dt, v, a); else { // against it
      if (N.k === 'out') { N.k = 'in'; N.w = null; N.home = { x:N.x, z:N.z }; } const q0 = N.gap-N.off, q = Math.abs(q0) < .06 ? 0 : clamp(q0*11, -2.4, 2.4); let hx = 0, hz = 0; if (N.home) { hx = (N.home.x-P.x)*16; hz = (N.home.z-P.z)*16; const m = Math.hypot(hx, hz); if (m < 1 || N.t0 > .4) N.home = null; else if (m > K.out) { hx *= K.out/m; hz *= K.out/m; } N.t0 = N.home ? (N.t0 || 0)+dt : 0; }
      if (N.home) { P.vx = hx; P.vz = hz; } else { P.vx = damp(P.vx, N.L0*v+w0*q, 18, dt); P.vz = damp(P.vz, N.L1*v+w1*q, 18, dt); N.x = P.x; N.z = P.z; }
      const moving = Math.abs(v) > .12 || !!N.home, e = N.side > 0 ? N.eL : N.eR, open = e < .34 && !(N.side > 0 ? N.aL : N.aR); N.pe = damp(N.pe, open && dirn ? 1 : 0, 12, dt); N.edge = open ? N.side : 0; const ph = low ? .5 : .42, k0 = low ? w0 : N.nx, k1 = low ? w1 : N.nz, cs = Math.cos(ph), sn = Math.sin(ph)*N.side; P.yaw = dampAngle(P.yaw, N.bl > 0 && N.by !== undefined ? N.by : Math.atan2(k0*cs+N.L0*sn, k1*cs+N.L1*sn), 20, dt); P.crouch = low; this.pose(N, dt, moving, low);
    } if (N.pop > 0) N.pop -= dt; N.d = damp(N.d, N.k === 'out' ? !P.crouch && N.w ? clamp(1.5-N.w.h, 0, .5) : 0 : N.bl > 0 && Math.abs(v) < .12 ? -(N.up || 0) : 0, 18, dt); an.fix = N.fix ||= G => this.shape(G); return true;
  }
  /** runs to the place; with some speed the last metre is a slide on the knees */
  going(N, dt) {
    const P = this.g.player, f = this.C.me, an = P.hero.an, dx = N.x-P.x, dz = N.z-P.z, d = Math.hypot(dx, dz) || 1e-3, v = Math.min(N.v0, 1.6+d*9), k = d < .5 ? 60 : 17, yw = Math.atan2(-N.nx, -N.nz); P.vx = damp(P.vx, dx/d*v, k, dt); P.vz = damp(P.vz, dz/d*v, k, dt); if (N.low && !N.slid && d < 1.7 && d > .7 && P.speed > 4.4) { N.slid = true; an.strike('slide_knees', { fade:.09, next:null }); this.C.play('cloth', f, .7); } P.yaw = dampAngle(P.yaw, d > 1 && !N.slid ? Math.atan2(dx, dz) : N.low ? yw : yw+Math.PI, N.slid ? 12 : 20, dt); if (!N.slid) { f.legs(0, 0, false); if (an.mode !== 'loco') an.loco(.1); } P.crouch = N.slid;
    if ((N.st += dt) > .22) { const go = Math.hypot(P.x-N.sx, P.z-N.sz); N.st = 0; N.sx = P.x; N.sz = P.z; if (go < .1) { if (d < .5 && this.hit(P.x, P.y+.55, P.z, N.nx, N.nz, .9)) { N.x = P.x; N.z = P.z; } else { this.leave(); return; } } } if (N.t > 2.4) { this.leave(); return; }
    if (d < .09 || N.x === P.x) { this.stats.in = N.t; N.k = 'in'; N.t = 0; N.pt = 0; this.feel(N, 1, true); this.face(N); if (this.now === N) { const e = Math.min(N.eL, N.eR); if (e < .9) N.side = N.eL < N.eR ? 1 : -1; this.C.play(N.car ? 'body.hand' : 'cloth', f, .5); this.g.rig.shake = Math.min(.3, this.g.rig.shake+.12); } }
  }
  /** who does not steer the view with a hand gets it turned: over a low thing, along a high one to its nearer end, or to the opponent */
  face(N) { const g = this.g, A = this.C.aim, F = this.peril(), yw = Math.atan2(-N.nx, -N.nz); if (performance.now()-(g.input.lastMove || -9e9) < 700 && !A.thumb) { N.view = undefined; return; } const e = N.eL < N.eR ? 1 : -1; N.view = F ? Math.atan2(F.x-N.x, F.z-N.z) : N.over ? yw : yw+e*.62; N.vt = .55; }
  /** follows the face of the thing: how far away, which way it looks, how high it is here, how far it goes on to both sides (eL eR; aL aR = a wall closes that side) */
  feel(N, dt, moving) {
    const P = this.g.player, y = P.y+.6, out = N.k === 'out', x = out ? N.x : P.x, z = out ? N.z : P.z; if (N.car && (N.car.gone || N.car.v?.speed > 1.1)) { this.leave(); return; } if (moving || (N.pt -= dt) <= 0) {
      const h = this.g.phys.castN(x, y, z, -N.nx, 0, -N.nz, N.off+.55, HIDE); if (h) { N.miss = 0; N.gap = h.timeOfImpact; const Q = h.normal, l = Math.hypot(Q.x, Q.z), q = Q.x*N.nx+Q.z*N.nz < 0 ? -1 : 1; if (l > .8 && Math.abs(Q.x*N.nx+Q.z*N.nz)/l > .75) { const k = 1-Math.exp(-14*Math.min(.1, dt)); N.nx += (Q.x/l*q-N.nx)*k; N.nz += (Q.z/l*q-N.nz)*k; const m = Math.hypot(N.nx, N.nz); N.nx /= m; N.nz /= m; N.L0 = -N.nz; N.L1 = N.nx; } } else { N.gap = N.off; if ((N.miss += Math.max(dt, .016)) > .35) { this.leave(); return; } }
    } if (moving && (N.pt -= dt) > 0) return; N.pt = moving ? .035 : .16; const r = N.off+.5; if (moving && !out) { const t = this.height(x, P.y, z, N.nx, N.nz, r); if (t) { N.top = t; const low = t < (N.low ? K.high+.12 : K.high); if (low !== N.low) { N.low = low; N.off = K.off[low ? 0 : 1]; } N.over = t <= K.over; } }
    for (let s = 1; s > -2; s -= 2) { const wall = this.ray(x, y, z, N.L0*s, N.L1*s, 1.15); let e = 9, ok = 0; for (const q of STEP) { if (q > wall-.2 || !this.hit(x+N.L0*s*q, y, z+N.L1*s*q, N.nx, N.nz, r)) { e = q; break; } ok = q; } if (e < 9 && e <= wall-.2) for (let i = 0; i < 3; i++) { const m = (ok+e)/2; if (this.hit(x+N.L0*s*m, y, z+N.L1*s*m, N.nx, N.nz, r)) ok = m; else e = m; } const shut = wall < 1.15 && e > wall-.45; if (shut) e = Math.max(0, wall-.18); if (s > 0) { N.eL = e; N.aL = shut; } else { N.eR = e; N.aR = shut; } }
  }
  /** out of it to aim: over the thing as low as possible, or beside it */
  out(N, dt, v, a) {
    const g = this.g, P = g.player, f = this.C.me, T = this.C.guns.T, low = N.low || N.duck; if (N.k !== 'out') { N.k = 'out'; N.e = 0; N.home = null; N.wt = 0; f.legs(0, 0, true); P.hero.an.loco(.12); } if ((N.wt -= dt) <= 0 && T) { N.wt = .11; const W = N.w; N.w = this.window(N, T, P.y, low) || W || { u:0, h:low ? 1.02 : 1.48, no:true }; if (W && Math.abs(W.u-N.w.u) < .12 && Math.sign(W.u) === Math.sign(N.w.u) && W.h >= N.w.h-.02) N.w = W; if (!N.w.no && N.w.u) N.side = Math.sign(N.w.u); }
    if (v) { N.x += N.L0*v*dt; N.z += N.L1*v*dt; } const W = N.w || { u:0, h:1.02 }; if (W.u && a*W.u > 0 && Math.abs(a) > .7) { if ((N.pull0 = (N.pull0 || 0)+dt) > .28) { this.leave(); return; } } else N.pull0 = 0; const tx = N.x+N.L0*W.u-P.x, tz = N.z+N.L1*W.u-P.z, d = Math.hypot(tx, tz), q = Math.min(K.out, d*20)/(d || 1); P.vx = tx*q; P.vz = tz*q; N.e = damp(N.e, 1, 22, dt); N.ready = d < .13 && N.e > .75; P.crouch = W.h < 1.1; P.yaw = dampAngle(P.yaw, g.rig.yaw, 24, dt); f.tense = Math.max(f.tense, .3); f.legs(P.vx, P.vz, true); P.hero.an.arms(false, false); N.edge = W.u ? Math.sign(W.u) : 0; N.pe = damp(N.pe, 0, 12, dt); const S = this.C.guns.st(f); S.lean = damp(S.lean || 0, W.u ? -Math.sign(W.u)*.16 : 0, 14, dt);
  }
  /** still: the clip of the cover; on the way along it: steps, the gun at the chest */
  pose(N, dt, moving, low) {
    const P = this.g.player, f = this.C.me, an = P.hero.an, w = this.C.arms.cur, long = w?.D.hand === 2; if (moving) { f.legs(P.vx, P.vz, true); an.arms(false, false); if (an.mode !== 'loco') an.loco(.11); an.layer('cov', w?.D.gun ? long ? 'ready_rifle' : 'ready_pistol' : null, { mask:'arms', once:false, fade:.1 }); } else { const n = low ? 'cover_low' : 'cover_high'; if (an.mode !== 'clip' || an.clip.name !== n) an.play(n, { fade:.13 }); an.layer('cov', long ? 'ready_rifle' : null, { mask:'arms', once:false, fade:.14 }); }
  }
  /** legs give way as far as the gun has to stay down; the back leans out to look round the corner */
  shape(G) { const N = this.now; if (!N) return; if (N.d > .01 || N.d < -.01) { bend(G, N.d); for (let b = 0; b < NB; b++) G[b*7+5] -= N.d; } if (N.pe > .02 && !(N.low || N.duck)) { const a = this.g.player.yaw, x = N.L0*Math.cos(a)-N.L1*Math.sin(a), s = Math.sign(x)*N.side; rot(G, B.spine, 0, 0, -s*.17*N.pe); rot(G, B.spine1, 0, 0, -s*.15*N.pe); rot(G, B.neck, 0, s*.5*N.pe, 0); } }
  // ------------------------------------------------------------------ blind shots
  /** the hand goes over the thing or round its end, the head stays down. Gives the place of the gun or null; from the middle of a high wall he hurries to the nearer end first, and where the hand reaches nothing he looks out for a moment instead (N.pop) */
  blind(N, w) {
    const P = this.g.player, o = this.at ||= { x:0, y:0, z:0 }; N.pull = 0; N.up = 0; if (N.low && N.top < 1.42) { N.up = clamp(N.top-1.17, 0, .24); o.x = P.x-N.nx*(N.off-.14); o.z = P.z-N.nz*(N.off-.14); o.y = P.y+N.top+.13; return o; } const L = N.aL ? 9 : N.eL, R = N.aR ? 9 : N.eR, e = Math.min(L, R), s = L < R ? 1 : -1; if (e > 1.2) { N.pop = .5; return null; } if (e > .42) { N.pull = s; return null; } N.side = s; o.x = P.x+N.L0*s*(e+.13)-N.nx*.08; o.z = P.z+N.L1*s*(e+.13)-N.nz*.08; o.y = P.y+(N.low || N.duck ? .82 : 1.36); return o;
  }
  // ------------------------------------------------------------------ what others want to know
  /** for the camera: which shoulder and how far, how high; it goes down with him in a dive, a roll and on a slide */
  view(o) { const N = this.now, q = this.C.me.mv?.q; if (q && this.C.arms.cur?.D.gun) { const M = this.C.me.mv; o.cov = q === 'dive' ? { side:M.name === 'dive_side' ? -1 : 1, k:0, h:1.02, out:true, arm:3.1 } : { side:0, k:0, h:1.14, out:true, arm:2.2 }; return o; } if (!N || N.k === 'go') return o; const e = N.k === 'out' ? N.edge : N.edge || 0; o.cov = { side:e ? -e : 0, k:N.pe, h:N.k === 'out' ? N.w ? N.w.h+.16 : 1.4 : N.low || N.duck ? Math.max(1.3, Math.min(1.62, N.top+.3)) : 1.62, out:N.k === 'out' }; if (N.vt > 0) { o.turn = N.view; } return o; }
}
