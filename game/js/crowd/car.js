// A vehicle among people. Slowly: they step aside, look at it, bang on the bonnet and shout. Fast: they leap away, fright runs outwards like a wave, whoever is hit falls. Nothing of it is ever rewarded.
import { clamp } from '../core/util.js';
import { CARS } from '../../data/rally.js';
import { lang } from '../core/i18n.js';
import { FS } from './far.js';
import { AT, RUN, GO, OFF, ASIDE } from './flow.js';
import { MV } from './moves.js';
const fr = v => v-Math.floor(v), RATE = 1/12, ROOM = 2.7, rnd = Math.random, any = L => L[Math.floor(rnd()*L.length)][lang() === 'en' ? 1 : 0];
export class CarIn {
  constructor(r) {
    this.r = r; this.g = r.g; this.t = 0; this.k = 0; this.n = 0; this.guests = []; this.Q = { i:new Int32Array(1024), d:new Float32Array(1024) }; this.L = new Int32Array(2048); this.hurt = 0; this.bn = 0; this.calm = 0; this.say = 0;
    this.g.on('harm', e => { if (r.on && e.how === 'car' && r.crowd.near2(e.p.x, e.p.z)) this.struck(e); }); this.g.on('horn', c => { if (c === this.g.player.car) this.horn = r.crowd.t+5; });
  }
  reset(N) { this.seen = new Int32Array(N).fill(-1); this.n = 0; this.k = 0; this.hurt = -99; this.horn = -99; this.age = 0; this.say = this.wt = this.bt = 0; this.guests.length = 0; }
  // ------------------------------------------------------------------ people make room
  /** one car, h seconds since the last look; returns how many people stand close to it */
  part(c, h) {
    const C = this.r.crowd, W = C.flow, F = C.F, T = C.t, v = c.v, m = v.model, Q = this.Q, hl = m.len/2, hw = m.wid/2, sp = Math.hypot(v.vx, v.vz), k = v.vlong < -.4 ? -1 : 1, l = Math.hypot(v.fx, v.fz) || 1, fx = v.fx/l*k, fz = v.fz/l*k;
    const ahead = sp < .35 ? .3 : Math.min(8.5, .8+sp*1.35), half = hw+.40, n = C.find(v.x+fx*ahead/2, v.z+fz*ahead/2, Math.hypot(hl+ahead/2+1, half+ROOM), Q); let close = 0;
    for (let i = 0; i < n; i++) {
      const a = Q.i[i], s = C.st[a], o = a*FS, seed = F[o+10]; if (s === OFF) continue; const px = C.px(a), pz = C.pz(a), dx = px-v.x, dz = pz-v.z, f = dx*fx+dz*fz, q = dx*fz-dz*fx;
      if (!c.soft && Math.abs(q) < hw+.2 && f < hl+.12+sp*h && f > -hl-.1 && sp > 2.6) { if (C.up[a]) continue; if (this.fresh < 5) { this.fresh++; this.g.people.hit(C.raise(a), c); continue; } }
      if (s === RUN || c.soft && (C.camp[a] > 1 || C.busy[a] > T) || C.busy[a] > T && C.camp[a] > 1 && sp < 2.6) continue; let rx = px, rz = pz; if ((s === AT || s === ASIDE || s === GO) && (C.hx[a]-px)**2+(C.hz[a]-pz)**2 < 12) { rx = C.hx[a]; rz = C.hz[a]; } const ex = rx-v.x, ez = rz-v.z, f0 = ex*fx+ez*fz, q0 = ex*fz-ez*fx; if (f0 > hl+ahead || f0 < -hl-.9 || Math.abs(q0) > half+ROOM) continue; close++;
      if (!c.soft && sp > 4.4 && f0 > hl-.5 && Math.abs(q0) < half+.7 && f0-hl < sp*1.4) { const e = q0 > 0 ? 1 : q0 < 0 ? -1 : 1; W.run(a, v.x, v.z, 1.5+rnd()*3, fz*e+fx*.35+(rnd()-.5)*.3, -fx*e+fz*.35+(rnd()-.5)*.3); continue; }
      let e = C.sid[a]; if (!e || Math.abs(q0) > .6 && q0*e < 0) e = Math.abs(q0) > .15 ? Math.sign(q0) : seed < .5 ? 1 : -1; let u = half+.05+fr(seed*7.3)*.12+(q0*e > 0 ? Math.abs(q0)/(half+ROOM) : 0)*(ROOM-.1), tx = v.x+fx*f0+fz*u*e, tz = v.z+fz*f0-fx*u*e; if (!C.open(tx, tz)) { u = half+.1; tx = v.x+fx*f0+fz*u*e; tz = v.z+fz*f0-fx*u*e; if (!C.open(tx, tz)) { e = -e; tx = v.x+fx*f0+fz*u*e; tz = v.z+fz*f0-fx*u*e; } } C.sid[a] = e; this.keep(a);
      const gx = tx-px, gz = tz-pz, d = Math.hypot(gx, gz), look = Math.atan2(v.x+fx*hl*.4-px, v.z+fz*hl*.4-pz);
      if (d > .07) { const ta = f0 > hl ? Math.max(.2, (f0-hl)/Math.max(sp, .4)) : .35; let w = clamp(d/ta, .35, 1.5+Math.min(2.6, sp*.4)); if (w*h*1.4 > d) w = d/(h*1.4); F[o+1] += (C.level(px, pz)-F[o+1])*.4; C.steer(a, px, pz, gx/d*w, gz/d*w, w > 2.2 ? MV.run+1 : w > .55 ? W.gait(a) : 0, w > .9 ? undefined : look); }
      else { const by = u < hw+.95 && f0 > -hl*.3, x = fr(seed*31.7), role = C.role[a] > .5 && x < .6 ? C.role[a] : c.soft ? x > .76 ? MV.film+1 : !c.mood ? 0 : x > .44 ? MV.boo+1 : x > .30 ? MV.shout+1 : 0 : by && sp < 1.5 && this.age > .7 ? x > .60 ? MV.bang+1 : x > .48 ? MV.shout+1 : x < .10 ? MV.film+1 : 0 : 0, was = C.up[a] ? -1-F[o+7] : F[o+7]; if (role === MV.bang+1) { this.bn++; if (rnd()*this.bn < 1) { this.bx = px; this.bz = pz; this.by = F[o+1]+1; } } if (role !== was || F[o+4] || F[o+5] || Math.abs(F[o+3]-look) > .2) C.steer(a, px, pz, 0, 0, role, look); }
    }
    return close;
  }
  /** a person who is standing aside; those who are not needed any more go back after a moment */
  keep(a) { const C = this.r.crowd; if (this.seen[a] < 0) { if (this.n >= this.L.length) return; this.L[this.n++] = a; } this.seen[a] = this.k; if (C.st[a] !== ASIDE) C.flow.state(a, ASIDE); }
  release(x, z) { const C = this.r.crowd, L = this.L; for (let i = this.n-1; i >= 0; i--) { const a = L[i]; if (this.seen[a] === this.k) continue; L[i] = L[--this.n]; this.seen[a] = -1; C.sid[a] = 0; if (C.st[a] === ASIDE) C.flow.hold(a, .3+C.F[a*FS+10]*1.8, x, z); } }
  // ------------------------------------------------------------------ what it does to them
  /** somebody was run over */
  struck(e) {
    const g = this.g, C = this.r.crowd, c = e.by === 'player' ? g.player.car : e.by, v = c?.v; this.hurt = C.t; C.flow.wave(e.p.x, e.p.z, 46, 1); C.flow.avoid(e.p.x, e.p.z, 7, 40); if (v) { const l = v.body.linvel(), k = clamp(1-150/(v.mass || 1400), .8, .97); v.body.setLinvel({ x:l.x*k, y:l.y, z:l.z*k }, true); } if (e.by === 'player') { this.r.trouble('car', e.p.x, e.p.z, 1); }
  }
  /** those who stand next to it tell the driver what they think */
  words(sp, close) { const g = this.g, C = this.r.crowd; if (close < 3 || this.say > C.t) return; let b = null; for (const p of C.full) if (p.state === 'crowd' && p.side < 2 && p.say < g.people.time && !(p.busy > g.people.time) && (!b || rnd() < .3)) b = p; if (!b) return; const v = g.player.car.v; this.say = C.t+1.4+rnd()*2; b.mood = 1; b.lookAt(v.x, v.y+1, v.z, 3); const L = C.t-this.hurt < 25 ? CARS.after : C.t < (this.horn || 0) ? CARS.horn : sp > .5 ? CARS.slow : CARS.stand; b.speak(any(L)); }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const g = this.g, C = this.r.crowd; if (!(dt > 0) || !C.n) return; if ((this.t -= dt) > 0) return; const h = RATE-this.t; this.t = RATE; this.k++; this.bn = 0; this.fresh = 0; const c = g.player.car, v = c?.v; let near = 0;
    if (v) { this.age = (this.age || 0)+h; near = this.part(c, h); const sp = Math.hypot(v.vx, v.vz); if (!near) this.age = 0;
      if (near > 5 && sp > 4.4 && (this.wt || 0) < C.t) { this.wt = C.t+.45; const e = v.vlong < 0 ? -1 : 1; C.flow.wave(v.x+v.fx*e*3, v.z+v.fz*e*3, 9+sp*1.7, .95); C.flow.avoid(v.x, v.z, 9, 9); this.r.trouble('car', v.x, v.z, .4); }
      if (near) this.words(sp, near); if (this.bn && (this.bt || 0) < C.t) { this.bt = C.t+.9/Math.min(5, this.bn)*(.6+rnd()*.8); g.emit('bang', { x:this.bx, y:this.by, z:this.bz }); if (!g.sound.crowd) g.sound.play('barrier_hit', { x:this.bx, y:this.by, z:this.bz, vol:.3, ref:4, rate:1.3+rnd()*.4 }); if (rnd() < .5) g.rig.kick(.025); } } else this.age = 0;
    for (let i = this.guests.length-1; i >= 0; i--) { const q = this.guests[i]; if (q.gone || !q.v) this.guests.splice(i, 1); else this.part(q, h); } if (this.n) this.release(v ? v.x : g.player.pos.x, v ? v.z : g.player.pos.z);
  }
}
