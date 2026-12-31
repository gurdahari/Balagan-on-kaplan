// How the people of a crowd move: to their place, along a route, away from danger, aside for a car. Everybody who is on the way gets a new direction about twice a second; in between the
// position is place + speed x time, worked out alike here and on the graphics card, so thousands can walk at once. Nothing is allocated while they do.
import { clamp } from '../core/util.js';
import { FS } from './far.js';
import { MV } from './moves.js';
/** what somebody is doing: stands in the own place, runs away, walks to the own place, walks along a route, is not there (yet), makes room for a car, stands still somewhere for a while */
export const AT = 0, RUN = 1, GO = 2, PATH = 3, OFF = 4, ASIDE = 5, HOLD = 6;
const STEP = .55, FAST = .2, WAVE = 8.5, TURN = [0, .87, -.87, 1.75, -1.75, 3.14159], TC = TURN.map(Math.cos), TS = TURN.map(Math.sin), rnd = Math.random;
export class Flow {
  constructor(c) { this.c = c; this.qn = 0; this.wv = Array.from({ length:8 }, () => ({ on:false, x:0, z:0, t:0, R:0, k:0, r:0, n:0 })); this.dz = Array.from({ length:8 }, () => ({ x:0, z:0, r:0, t:-1 })); this.routes = []; this.vx = this.vz = this.tx = this.tz = this.ty = this.tw = 0; }
  reset(N) { this.lost = new Uint8Array(N); this.QF ||= { i:new Int32Array(160), d:new Float32Array(160) }; this.q = new Int32Array(N); this.qi = new Int32Array(N).fill(-1); this.qn = 0; this.k = this.cur = 0; this.wt = 0; this.rt = new Uint8Array(N); this.rs = new Float32Array(N); this.rl = new Float32Array(N); this.ro = new Float32Array(N); this.rv = new Float32Array(N).fill(1); this.ax = new Float32Array(N); this.az = new Float32Array(N); this.aw = new Float32Array(N); this.ar = new Uint8Array(N); this.as = new Float32Array(N); this.fast = new Uint8Array(N); this.rz = new Float32Array(N).fill(1e9); this.then = new Uint8Array(N); this.slow = new Float32Array(N).fill(1); /* share of the walking speed on the way home */ this.nxt = new Uint8Array(N); this.routes.length = 0; for (const w of this.wv) w.on = false; for (const d of this.dz) d.t = -1; this.moving = 0; }
  /** those who need a new direction more often than the walkers */
  quick(a, on) { const i = this.qi[a]; if (on) { if (i < 0) { this.qi[a] = this.qn; this.q[this.qn++] = a; } } else if (i >= 0) { const b = this.q[--this.qn]; this.q[i] = b; this.qi[b] = i; this.qi[a] = -1; } }
  state(a, s) { this.c.st[a] = s; this.quick(a, s === RUN); }
  /** walking speed at which the feet of this person do not slide (metres per second) */
  pace(a, m = MV.walk) { return this.c.at.mv[m].v*this.own(a); }
  /** how fast somebody walks by nature, about 1; friends divide by it and keep step */
  own(a) { const F = this.c.F, o = a*FS; return (.92+F[o+10]*.16)*F[o+9]; }
  gait(a) { const r = this.c.role[a]; return (r === MV.flag+1 ? MV.walkflag : r === MV.sign+1 ? MV.walksign : r === MV.bar+1 ? MV.walkbar : MV.walk)+1; }
  // ------------------------------------------------------------------ orders
  /** off to the own place; whoever was on a route goes on along it */
  home(a) { const c = this.c; if (c.st[a] === OFF) return; const r = this.then[a]; if (r) { const R = this.routes[r-1], s = this.metre(R, c.px(a), c.pz(a)); if (s < Math.min(R.len, this.rz[a])-4) { this.path(a, r-1, s, this.rl[a], this.rv[a] || 1, this.rz[a]); return; } this.then[a] = 0; } this.ax[a] = c.hx[a]; this.az[a] = c.hz[a]; this.as[a] = -1; this.fast[a] = 0; this.state(a, GO); this.tick(a); }
  /** go (or run) to x, z, turn to yaw and do something there for some seconds, then back home. Whoever has such an order is not frightened by anything */
  send(a, x, z, yaw, role = 0, secs = 10, run = false) { const c = this.c; if (c.st[a] === OFF) return; this.ax[a] = x; this.az[a] = z; this.aw[a] = yaw; this.ar[a] = role; this.as[a] = secs; this.fast[a] = +run; c.busy[a] = c.t+secs+30; this.state(a, GO); this.quick(a, run); this.tick(a); }
  /** stand still for some seconds, turned towards a point */
  hold(a, s, x, z, role = 0) { const c = this.c, X = c.px(a), Z = c.pz(a); this.state(a, HOLD); c.tm[a] = c.t+s; c.steer(a, X, Z, 0, 0, role, x === undefined ? c.F[a*FS+3] : Math.atan2(x-X, z-Z)); }
  /** run away from a point; dx, dz = a direction that is better than straight away from it */
  run(a, x, z, s, dx, dz, even) {
    const c = this.c, X = c.px(a), Z = c.pz(a), v = even ? c.at.mv[MV.run].v : this.pace(a, MV.run); if (dx === undefined) { dx = X-x; dz = Z-z; const d = Math.hypot(dx, dz) || 1; dx = dx/d+(rnd()-.5)*.5+(dx > 0 ? .3 : -.3); dz = dz/d*.8+(rnd()-.5)*.5; } const l = Math.hypot(dx, dz) || 1; c.drop(a); c.tm[a] = c.t+s; this.state(a, RUN); if (this.probe(X, Z, dx/l*v, dz/l*v)) c.steer(a, X, Z, this.vx, this.vz, MV.run+1); else this.hold(a, 2, x, z);
  }
  /** walk along route r from metre s on, beside its middle by lat (-1..1), up to metre e; v = share of the usual walking speed, 0 = stand still there (with the motion ar) */
  path(a, r, s = 0, lat = 0, v = 1, e = 1e9) { this.rt[a] = r; this.rs[a] = s; this.rl[a] = lat; this.rv[a] = v; this.rz[a] = e; this.ar[a] = 0; this.then[a] = r+1; this.state(a, PATH); const c = this.c; c.F[a*FS+6] = c.t; this.tick(a); }
  /** L = [[x, z, half width, (height above sea level)], ...]; end(a) = what happens to somebody who has reached the end */
  route(L, end) { const n = L.length, R = { n, x:new Float32Array(n), z:new Float32Array(n), w:new Float32Array(n), y:L[0].length > 3 ? new Float32Array(n) : null, s:new Float32Array(n), end, len:0 }; L.forEach((q, i) => { R.x[i] = q[0]; R.z[i] = q[1]; R.w[i] = q[2]; if (R.y) R.y[i] = q[3]; if (i) R.s[i] = R.s[i-1]+Math.hypot(q[0]-L[i-1][0], q[1]-L[i-1][1]); }); R.len = R.s[n-1]; this.routes.push(R); return this.routes.length-1; }
  /** the metre of a route next to a point */
  metre(R, x, z) { let b = 0, bd = 1e18; for (let i = 1; i < R.n; i++) { const X = R.x[i]-R.x[i-1], Z = R.z[i]-R.z[i-1], l = X*X+Z*Z || 1, k = clamp(((x-R.x[i-1])*X+(z-R.z[i-1])*Z)/l), d = (R.x[i-1]+X*k-x)**2+(R.z[i-1]+Z*k-z)**2; if (d < bd) { bd = d; b = R.s[i-1]+(R.s[i]-R.s[i-1])*k; } } return b; }
  /** point of a route: tx, tz, ty; off = metres to the left of that */
  point(R, s, lat, off = 0) { let i = 1; while (i < R.n-1 && R.s[i] < s) i++; const a = i-1, l = R.s[i]-R.s[a] || 1, k = clamp((s-R.s[a])/l, 0, 1.2), dx = (R.x[i]-R.x[a])/l, dz = (R.z[i]-R.z[a])/l, w = (R.w[a]+(R.w[i]-R.w[a])*Math.min(1, k))*lat+off; this.tx = R.x[a]+dx*l*k+dz*w; this.tz = R.z[a]+dz*l*k-dx*w; if (R.y) this.ty = R.y[a]+(R.y[i]-R.y[a])*Math.min(1, k); }
  // ------------------------------------------------------------------ one step of one person
  /** whoever came together runs together: one direction, one pace. Now and then somebody is torn away from the others; they look for each other afterwards (seek, found) */
  bolt(a, x, z, s) {
    const c = this.c, g = c.grp[a], S = g >= 0 ? c.sets[g] : null; if (!S || S.n < 2 || S.big) { this.run(a, x, z, s); return; } const Q = this.QF, X = c.px(a), Z = c.pz(a), n = c.find(X, Z, 4.5, Q); let dx = X-x, dz = Z-z; const d = Math.hypot(dx, dz) || 1; dx = dx/d+(rnd()-.5)*.5+(dx > 0 ? .3 : -.3); dz = dz/d*.8+(rnd()-.5)*.5; let torn = false; this.run(a, x, z, s, dx, dz, true);
    for (let i = 0; i < n; i++) { const b = Q.i[i]; if (b === a || c.grp[b] !== g || c.st[b] === RUN || c.st[b] === OFF || c.busy[b] > c.t) continue; if (!torn && rnd() < .14) { torn = true; this.run(b, x, z, s+.6+rnd()*1.6); this.lost[b] = 1; } else this.run(b, x, z, s, dx, dz, true); }
  }
  /** alone all of a sudden: stops, looks round or phones, then goes to where the others are */
  seek(a, x, z) { const c = this.c, u = rnd(); this.lost[a] = 2; this.hold(a, 2.5+rnd()*3.5, x, z, u < .5 ? MV.text+1 : 0); c.g.emit('lostmate', { c, a, x:c.px(a), z:c.pz(a) }); }
  /** back with the others: they turn to each other, and for a while nobody lets go */
  found(a) { const c = this.c, Q = this.QF, g = c.grp[a], n = c.find(c.px(a), c.pz(a), 3.2, Q); this.lost[a] = 0; let b = -1, bd = 1e9; for (let i = 0; i < n; i++) { const q = Q.i[i]; if (q !== a && c.grp[q] === g && Q.d[i] < bd && (c.st[q] === AT || c.st[q] === HOLD) && !(c.busy[q] > c.t)) { bd = Q.d[i]; b = q; } } if (b < 0) return; const s = 4+rnd()*3; this.hold(a, s, c.px(b), c.pz(b), MV.talk+1); this.hold(b, s, c.px(a), c.pz(a), MV.talk+1); c.g.emit('foundmate', { c, a, b, x:c.px(a), z:c.pz(a) }); }
  /** the wanted direction or the nearest one that is free for the next metre -> vx, vz */
  probe(x, z, vx, vz) { const c = this.c; for (let i = 0; i < 6; i++) { const X = vx*TC[i]-vz*TS[i], Z = vx*TS[i]+vz*TC[i]; if (c.open(x+X*.35, z+Z*.35) && c.open(x+X*.8, z+Z*.8)) { this.vx = X; this.vz = Z; return true; } } return false; }
  tick(a) {
    const c = this.c, F = c.F, o = a*FS, s = c.st[a], x = c.px(a), z = c.pz(a);
    if (s === GO) {
      const run = this.fast[a], e = run ? FAST : STEP, dx = this.ax[a]-x, dz = this.az[a]-z, d = Math.hypot(dx, dz); if (d < .12) { const s = this.as[a]; if (s < 0) { this.slow[a] = 1; const n = this.nxt[a]; if (n) { this.nxt[a] = 0; this.path(a, n-1, this.metre(this.routes[n-1], x, z), this.rl[a], this.rv[a] || 1); } else { c.sit(a); if (this.lost[a]) this.found(a); } } else { this.fast[a] = 0; this.state(a, HOLD); c.tm[a] = c.t+s; c.busy[a] = c.t+s; c.steer(a, x, z, 0, 0, this.ar[a], this.aw[a]); } return; } let v = run ? this.pace(a, MV.run)*(run > 1 ? 1.22 : 1) : this.pace(a)*this.slow[a]; const r = run && d > 1.2 ? MV.run+1 : this.gait(a); if (d < v*e) v = d/e; F[o+1] += (c.level(x, z)-F[o+1])*.6;
      if (d < 1.3 || !this.probe(x, z, dx/d*v, dz/d*v)) c.steer(a, x, z, dx/d*v, dz/d*v, r); else c.steer(a, x, z, this.vx, this.vz, r);
    } else if (s === PATH) {
      const R = this.routes[this.rt[a]], k = this.rv[a], fast = k > 2, v = fast ? this.pace(a, MV.run)*(k-2) : this.pace(a)*k, q = this.rs[a] += Math.hypot(F[o+4], F[o+5])*clamp(c.t-F[o+6], 0, 2); if (q >= Math.min(R.len-.3, this.rz[a])) { this.then[a] = 0; R.end(a); return; } if (k < .05) { this.point(R, q+1, this.rl[a]); const dx = this.tx, dz = this.tz; this.point(R, q, this.rl[a]); c.steer(a, x, z, 0, 0, this.ar[a], Math.atan2(dx-this.tx, dz-this.tz)); return; } this.point(R, q+v*.9, this.rl[a], this.ro[a]); const dx = this.tx-x, dz = this.tz-z, d = Math.hypot(dx, dz) || 1; F[o+1] = R.y ? this.ty : F[o+1]+(c.level(x, z)-F[o+1])*.6;
      c.steer(a, x, z, dx/d*v, dz/d*v, fast ? MV.run+1 : this.ar[a] && k < .8 && this.ar[a] !== MV.bar+1 ? MV.pushline+1 : this.gait(a));
    } else if (s === RUN) {
      const v = F[o+4], w = F[o+5]; F[o+1] += (c.level(x, z)-F[o+1])*.5; if (c.t > c.tm[a] || !v && !w) { if (this.lost[a]) { this.seek(a, x-v, z-w); return; } const S = c.grp[a] >= 0 ? c.sets[c.grp[a]] : null, mate = S && S.n > 1 && !S.big, u = (c.tm[a]*7.31)%1; this.hold(a, 3+(mate ? u : rnd())*9, x-v, z-w, mate && u < .5 ? MV.link+1 : rnd() < .16 ? MV.film+1 : 0); return; } if (this.probe(x, z, v, w)) { if (this.vx !== v || c.t-F[o+6] > 1.2) c.steer(a, x, z, this.vx, this.vz, MV.run+1); } else this.hold(a, 2+rnd()*3, x-v, z-w);
    } else if (s === HOLD && c.t > c.tm[a]) { if (this.danger(c.hx[a], c.hz[a])) { c.tm[a] = c.t+2+rnd()*4; return; } if (Math.abs(c.hx[a]-x)+Math.abs(c.hz[a]-z) < .2) c.sit(a); else this.home(a); }
  }
  // ------------------------------------------------------------------ fright
  /** a place where nobody goes back to for some seconds */
  avoid(x, z, r, s) { const T = this.c.t; let b = this.dz[0]; for (const d of this.dz) { if (d.t > T && Math.abs(d.x-x)+Math.abs(d.z-z) < r*.7) { b = d; break; } if (d.t < b.t) b = d; } b.x = x; b.z = z; b.r = r; b.t = T+s; }
  danger(x, z) { const T = this.c.t; for (const d of this.dz) if (d.t > T && (d.x-x)**2+(d.z-z)**2 < d.r*d.r) return true; return false; }
  /** fright that runs outwards from a point like a wave: close by nearly everybody runs, further away people turn round and stare. k = how bad */
  wave(x, z, R, k = .9) { let w = this.wv[0]; for (const q of this.wv) { if (!q.on) { w = q; break; } if (q.r > w.r) w = q; } w.on = true; w.x = x; w.z = z; w.t = this.c.t; w.R = R; w.k = k; w.r = 0; w.n = 0; this.sweep(w, Math.min(R, 2.6)); }
  sweep(w, r1) {
    const c = this.c, r0 = w.r, F = c.F, C = c.CELL, i0 = c.ci(w.x-r1-1), i1 = c.ci(w.x+r1+1), j0 = c.cj(w.z-r1-1), j1 = c.cj(w.z+r1+1); w.r = r1;
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const X = c.cx(i)-w.x, Z = c.cz(j)-w.z, D = Math.sqrt(X*X+Z*Z); if (D < r0-C || D > r1+C) continue; for (let a = c.head[i*c.GZ+j]; a >= 0;) { const n = c.next[a], dx = c.px(a)-w.x, dz = c.pz(a)-w.z, d = Math.sqrt(dx*dx+dz*dz); if (d >= r0 && d < r1) this.startle(a, d, w); a = n; } }
  }
  startle(a, d, w) {
    const c = this.c, s = c.st[a], q = 1-d/w.R, u = rnd(); if (s === RUN || s === OFF || c.camp[a] > 1 || c.busy[a] > c.t) return; if (u < w.k*q*1.2) { this.bolt(a, w.x, w.z, 2.2+rnd()*4+q*3); w.n++; } else if (s !== PATH && u < w.k*(q*1.2+.3)) this.hold(a, 1.5+rnd()*4, w.x, w.z, rnd() < .22 ? MV.film+1 : 0);
  }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const c = this.c, n = c.n, st = c.st; if (!n) return; let m = 0;
    for (let k = Math.min(n, Math.ceil(n*dt/STEP)); k > 0; k--) { const a = this.cur = this.cur+1 < n ? this.cur+1 : 0, s = st[a]; if (!a) { this.moving = this.mv0 || 0; this.mv0 = 0; } if (s === GO && !this.fast[a] || s === PATH || s === HOLD) { this.tick(a); m++; } } this.mv0 = (this.mv0 || 0)+m;
    for (let k = Math.min(this.qn, Math.ceil(this.qn*dt/FAST)); k > 0 && this.qn; k--) { this.k = this.k+1 < this.qn ? this.k+1 : 0; this.tick(this.q[this.k]); }
    if ((this.wt -= dt) > 0) return; this.wt = .1; for (const w of this.wv) if (w.on) { if (w.r >= w.R) { w.on = false; if (w.n > 12) { c.fear = Math.min(1, c.fear+w.n/160); c.g.emit('panic', { x:w.x, z:w.z, n:w.n }); } } else this.sweep(w, Math.min(w.R, (c.t-w.t)*WAVE+2.6)); }
  }
}
