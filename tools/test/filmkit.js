// Browser side of film.mjs: game time instead of real time, the sound of the game computed exactly, and an automatic player who only uses the normal controls.
(() => {
  const F = window.F = { t:0, fps:30, len:20, rec:false, timers:[], id:1e6, log:[] }, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a)); F.clamp = clamp; F.wrap = wrap;
  // ---- sound: the same graph of nodes, but on the clock of the film
  const OA = window.OfflineAudioContext, D = Object.getOwnPropertyDescriptor(AudioParam.prototype, 'value'), last = new WeakMap();
  window.AudioContext = window.webkitAudioContext = function () { const c = new OA(2, Math.ceil(48000*(F.len+.4)), 48000); Object.defineProperty(c, 'currentTime', { get:() => F.t }); return F.ctx = c; };
  Object.defineProperty(AudioParam.prototype, 'value', { configurable:true, get() { return D.get.call(this); }, set(v) { if (!F.rec) { D.set.call(this, v); last.set(this, v); return; } const p = last.get(this); last.set(this, v); if (p === undefined) this.setValueAtTime(v, F.t); else if (p !== v) { this.setValueAtTime(p, F.t); this.linearRampToValueAtTime(v, F.t+1/F.fps); } } });
  const play = AudioBufferSourceNode.prototype.start; AudioBufferSourceNode.prototype.start = function (when = 0, ...a) { return play.call(this, F.rec ? Math.max(when, F.t) : when, ...a); };   // a sound made at 14 s must not play from the start
  // ---- time
  const ST = window.setTimeout.bind(window), CT = window.clearTimeout.bind(window); F.wait = ms => new Promise(r => ST(r, ms));
  F.clock = () => { window.setTimeout = (f, ms = 0, ...a) => { F.timers.push({ id:++F.id, at:F.gt+ms/1000, f:() => f(...a) }); return F.id; }; window.clearTimeout = id => { const i = F.timers.findIndex(q => q.id === id); if (i >= 0) F.timers.splice(i, 1); else CT(id); }; }; F.gt = 0;
  const seen = new WeakMap(), css = () => { for (const a of document.getAnimations()) { let s = seen.get(a); if (s === undefined) { a.pause(); seen.set(a, s = F.gt); } a.currentTime = (F.gt-s)*1000; } };
  /** one picture of the film; draw = false only runs the game */
  F.step = draw => {
    const g = window.game, dt = 1/F.fps; F.gt += dt; if (F.rec) F.t += dt; if (F.rec && F.t < .5 && !F.scene.guide) g.hud.toastBox.innerHTML = '';   // no phone message from the start of the game in the first pictures
    for (const q of F.timers.filter(q => q.at <= F.gt)) { F.timers.splice(F.timers.indexOf(q), 1); q.f(); }
    F.act?.(dt); g.R.render = draw ? F.render : () => {}; if (draw && !F.drawn) g.R.first = true; F.drawn = draw; g.frame(dt); css(); if (draw) { const gl = g.R.r.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4)); }
  };
  F.start = async scene => {
    const g = window.game; F.scene = scene; F.len = scene.len; F.render = g.R.render.bind(g.R); g.input.lock = () => {}; g.input.free = true; g.saved = null; g.sound.vol.music = 0; for (let i = 0; i < 400 && !g.people.ok; i++) await F.wait(50); F.seed(scene.seed || 7); g.begin(); g.hints = 0; if (!scene.guide) { const M = g.missions; Object.defineProperty(M, 'fresh', { configurable:true, get:() => false, set() {} }); M.lead = () => {}; } if (!scene.mishap && g.combat.crash) { const K = g.combat.crash; K.next = 1e9; K.whims.next = 1e9; K.whims.now = null; } /* no arrows to the first story in a film */ g.hud.big.classList.remove('on');
    for (let i = 0; i < 400 && !g.sound.ready; i++) await F.wait(25); const A = g.sound; await Promise.all(Object.keys(A.idx).filter(n => !/^(radio|music|chant|drums|dj_en)/.test(n) || scene.music?.includes(n)).map(n => A.get(n))); A.ready = false; F.clock(); g.player.eng?.stop(); g.player.eng = null; await scene.setup?.(g, F);
    F.act = dt => scene.warmUp?.(dt, g, F); for (let i = 0; i < (scene.warm ?? 8)*F.fps; i++) { if (i%15 === 0) await F.near(); F.step(false); } A.ready = true; g.player.eng = null; g.hud.toastBox.innerHTML = ''; g.bubbles.clear(); F.rec = true; F.t = 0; F.seed((scene.seed || 7)*31); await scene.begin?.(g, F); F.act = dt => scene.play(F.t, dt, g, F); return Math.round(scene.len*F.fps);
  };
  /** the finished sound as 16-bit stereo */
  F.sound = async () => { F.rec = false; const b = await OA.prototype.startRendering.call(F.ctx), n = Math.round(F.len*48000), L = b.getChannelData(0), R = b.getChannelData(1), o = new Int16Array(n*2); let pk = 0; for (let i = 0; i < n; i++) { pk = Math.max(pk, Math.abs(L[i]), Math.abs(R[i])); o[i*2] = clamp(L[i], -1, 1)*32767; o[i*2+1] = clamp(R[i], -1, 1)*32767; } F.pcm = new Uint8Array(o.buffer); return { bytes:F.pcm.length, peak:+pk.toFixed(3) }; };
  F.piece = (a, n) => { let s = ''; const u = F.pcm.subarray(a, a+n); for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i+8192)); return btoa(s); };
  /** the same chance in every run: a quick look shows what the finished scene will be */
  let sd = 1; const rnd = () => { sd = sd+0x6D2B79F5|0; let t = Math.imul(sd^sd>>>15, 1|sd); t = t+Math.imul(t^t>>>7, 61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; F.seed = n => { sd = n; Math.random = rnd; };
  /** room for a scene: whoever strolls within r metres goes on r+2..r+6 metres away */
  F.clear = (x, z, r, keep = []) => { for (const p of window.game.people.list) { if (keep.includes(p) || p.keep || p.own || p.room || p.inCar) continue; const dx = p.x-x, dz = p.z-z, d = Math.hypot(dx, dz) || 1; if (d > r) continue; const e = r+2+4*Math.random(); p.x = x+dx/d*e; p.z = z+dz/d*e; } };
  // ---- the automatic player
  F.key = (c, on) => { const D = window.game.input.down; if (on) { if (!D.has(c)) window.game.input.hit.add(c); D.add(c); } else D.delete(c); };
  F.tap = c => window.game.input.hit.add(c);
  F.click = () => { const I = window.game.input; I.drag = true; I.mbHit[0] = 1; };
  /** turn the view like a hand on the mouse: soft start and stop */
  F.view = (yaw, pitch, dt, w = 3) => { const g = window.game, R = g.rig, S = g.input.sens; F.cy ??= 0; F.cp ??= 0; F.cy += (wrap(yaw-R.yaw)*w*w-2*w*F.cy)*dt; F.cp += ((pitch-R.pitch)*w*w-2*w*F.cp)*dt; g.input.mx -= F.cy*dt/(.0022*S); g.input.my += F.cp*dt/(.0020*S); };
  /** walk towards a point; returns the distance left */
  F.walk = (x, z, run) => { const g = window.game, P = g.player, I = g.input, dx = x-P.x, dz = z-P.z, d = Math.hypot(dx, dz), a = wrap(Math.atan2(dx, dz)-g.rig.yaw), k = d < .25 ? 0 : 1; I.touch.x = -Math.sin(a)*k; I.touch.y = Math.cos(a)*k; F.key('ShiftLeft', !!run && k > 0); return d; };
  /** walk along points [x, z, run?]; the view turns softly with it (o.turn = added to the direction, o.pitch, o.w = speed of the hand, o.free = leave the view alone). returns true at the end */
  F.go = (L, dt, o = {}) => { const P = window.game.player; L.i ??= 0; const p = L[Math.min(L.i, L.length-1)], d = F.walk(p[0], p[1], p[2]); if (d < (L.i < L.length-1 ? .55 : .3)) { if (L.i < L.length-1) L.i++; else { F.stand(); L.end = true; } } if (!o.free) { let k = Math.min(L.i, L.length-1), x = L[k][0], z = L[k][1], q = Math.hypot(x-P.x, z-P.z); while (q < 2.6 && k < L.length-1) { k++; q += Math.hypot(L[k][0]-x, L[k][1]-z); x = L[k][0]; z = L[k][1]; } if (Math.hypot(x-P.x, z-P.z) > .8) L.yaw = Math.atan2(x-P.x, z-P.z); F.view((L.yaw ?? window.game.rig.yaw)+(o.turn || 0), o.pitch ?? .06, dt, o.w ?? 2.4); } return !!L.end; };
  /** put the player into a place one can enter: local coordinates of its pack */
  F.in = (id, x, y, z, yaw) => { const g = window.game, o = g.landmarks.list.find(l => l.id === id); g.player.place(o.x+x, o.z+z, yaw, o.h+y+.02); g.rig.yaw = yaw; g.rig.cut(); return o; };
  /** the film runs faster or slower than the clock, the worker that builds the quarters does not: waits until everything within r metres is there */
  F.near = async (r = 170) => { const g = window.game, Q = g.quarters, P = g.player.pos; for (let i = 0; i < 6000; i++) { Q.look(Q.focus()); if (!Q.missing(P.x, P.z, r)) break; if (!Q.step(80) || i%6 === 5) await F.wait(Q.asked ? 12 : 0); } Q.settle(); };
  /** the hero on foot at a place of the large map; waits until its quarters are there and the street has filled */
  F.there = async (x, z, yaw, hour, weather = 'clear', n = 60) => { const g = window.game; g.sky.set(hour, weather); await F.put(null, x, z, yaw); F.step(false); await F.near(430); await F.put(null, x, z, yaw); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) F.step(false); await F.wait(8); } await F.put(null, x, z, yaw); for (let i = 0; i < 12; i++) F.step(false); };
  F.way = (o, P) => P.map(p => [o.x+p[0], o.z+p[1], p[2]]);
  F.stand = () => { const I = window.game.input; I.touch.x = I.touch.y = 0; F.key('ShiftLeft', false); };
  F.path = P => { const S = [0]; for (let i = 1; i < P.length; i++) S.push(S[i-1]+Math.hypot(P[i][0]-P[i-1][0], P[i][1]-P[i-1][1])); return { P, S, len:S[S.length-1], i:0 }; };
  F.at = (L, s, o = 0) => { let i = 0; while (i < L.P.length-2 && s > L.S[i+1]) i++; const p = L.P[i], q = L.P[i+1], d = L.S[i+1]-L.S[i] || 1, t = (s-L.S[i])/d, dx = (q[0]-p[0])/d, dz = (q[1]-p[1])/d; return { x:p[0]+(q[0]-p[0])*t-dz*o, z:p[1]+(q[1]-p[1])*t+dx*o, dx, dz }; };
  F.proj = (L, x, z, s0 = -1e9, s1 = 1e9) => { let b = 1e9, r = null; for (let i = 0; i < L.P.length-1; i++) { if (L.S[i+1] < s0 || L.S[i] > s1) continue; const p = L.P[i], q = L.P[i+1], d = L.S[i+1]-L.S[i] || 1e-6, dx = (q[0]-p[0])/d, dz = (q[1]-p[1])/d, t = clamp((x-p[0])*dx+(z-p[1])*dz, 0, d), ex = x-p[0]-dx*t, ez = z-p[1]-dz*t, e = ex*ex+ez*ez; if (e < b) { b = e; r = { s:L.S[i]+t, o:-ex*dz+ez*dx, dx, dz, d:Math.sqrt(e) }; } } return r; };
  /** drive along a path: o = { speed(s) in m/s, lat:[left, right], want(s) = wished offset } ; keeps away from other vehicles by changing lanes */
  F.drive = (L, o, dt) => {
    const g = window.game, c = g.player.car, v = c?.v, I = g.input; if (!v) return null; const q = F.proj(L, v.x, v.z, (L.s ?? 0)-10, (L.s ?? 0)+60) || F.proj(L, v.x, v.z); L.s = q.s; const sp = Math.max(0, v.vlong), [a, b] = typeof o.lat === 'function' ? o.lat(q.s) : o.lat || [-3, 3], want = o.want ? o.want(q.s) : 0; L.o ??= q.o; let vt = o.speed(q.s);
    const O = []; for (const M of [g.cars.active, g.cars.traffic]) for (const k of M) { if (k === c || k.gone || Math.abs(k.x-v.x)+Math.abs(k.z-v.z) > 130) continue; const r = F.proj(L, k.x, k.z, q.s-14, q.s+100); if (!r || r.d > 11) continue; const len = g.look.model(k.type).len, vv = k.v ? k.v.vx*r.dx+k.v.vz*r.dz : (k.speed || 0)*(Math.sin(k.yaw)*r.dx+Math.cos(k.yaw)*r.dz); O.push([r.s-q.s, r.o, vv, len/2, g.look.model(k.type).wid/2]); }
    if ((L.tt = (L.tt || 0)-dt) <= 0) { L.tt = .1; let best = 1e9, bo = L.o; for (let x = a; x <= b+.01; x += .35) { let k = Math.abs(x-want)*.35+Math.abs(x-L.o)*.8; for (const [ds, oo, vv, hl, hw] of O) { const gap = ds-hl-2.3, close = sp-vv; if (gap < -hl*2-2.5) continue; const t = close > .5 ? gap/close : gap > 0 ? 9 : 0; if (t > 3.6) continue; const lat = Math.abs(oo-x)-hw-1.05; if (lat < .55) k += (3.8-Math.max(0, t))*9*(lat < .1 ? 1 : .35); } if (k < best) { best = k; bo = x; } } L.o = bo; L.k = best; }
    for (const [ds, oo, vv, hl, hw] of O) { const gap = ds-hl-2.6; if (gap < -1 || Math.abs(oo-q.o)-hw-.95 > .15) continue; vt = Math.min(vt, Math.max(0, vv+Math.sqrt(Math.max(0, 2*6.5*(gap-1.2))))); }
    L.of = (L.of ?? q.o)+clamp(L.o-(L.of ?? q.o), -dt*(2.2+sp*.16), dt*(2.2+sp*.16)); const look = 4.2+sp*.50, p = F.at(L, Math.min(L.len, q.s+look), L.of), dx = p.x-v.x, dz = p.z-v.z, yaw = Math.atan2(v.fx, v.fz), an = wrap(Math.atan2(dx, dz)-yaw), st = clamp(Math.atan2(2*v.wb*Math.sin(an), Math.hypot(dx, dz) || 1)/(v.lim || .5)*(o.sharp || 1.15), -1, 1); F.st = (F.st || 0)+(st-(F.st || 0))*Math.min(1, dt*12);
    I.touch.x = -F.st; I.touch.gas = sp < vt-.3 ? clamp((vt-sp)*.45, .18, 1) : 0; I.touch.brake = sp > vt+1.2 ? clamp((sp-vt)*.22) : 0; return { ...q, sp, vt, n:O.length };
  };
  /** put the player into a vehicle of this type at a place, or on foot when there is no type */
  F.put = async (type, x, z, yaw, o = {}) => { const g = window.game, P = g.player, old = P.car, { Car } = await import('./js/actors/cars.js'); if (old) { P.eng?.stop(); P.eng = null; P.car = null; old.view?.dispose(); old.view = null; g.cars.remove(old); } if (!type) { P.mode = 'foot'; P.place(x, z, yaw); P.hero.an.loco(0); g.rig.yaw = yaw; g.rig.cut(); return null; } const c = new Car(type, { x, y:g.city.T(x, z)+.05, z, yaw, dirt:.03, ...o }); P.enter(c, true); P.applyAssist(); g.cars.clear(c, 3); return c; };
  /** the same vehicle again at the start, already rolling */
  F.roll = (c, x, z, yaw, speed) => { const g = window.game, v = c.v; g.cars.clear(c, 6); v.setPose(x, g.city.T(x, z)+.12, z, yaw); v.read(); g.cars.snap(c, true); v.setSpeed(speed); g.rig.yaw = yaw; g.rig.cut(); };
  F.free = () => { const m = window.game.input.touch; m.x = m.y = 0; m.gas = m.brake = m.hand = 0; };
  /** lane graph route as a path of points [x, z] */
  F.route = (x0, z0, x1, z1, lane = 0) => { const G = window.game.graph, r = G.route(x0, z0, x1, z1); if (!r) return null; const o = []; r.links.forEach((l, i) => { const A = i ? 0 : G.project(l, x0, z0).s, B = i === r.links.length-1 ? G.project(l, x1, z1).s : l.len, k = l.off[Math.min(l.off.length-1, lane)]; for (let s = A+(i ? 4 : 0); s < B-(i === r.links.length-1 ? 0 : 4); s += 3) { const p = G.at(l, s, k); o.push([p.x, p.z]); } }); return { P:o, links:r.links }; };
  /** the traffic light of a lane: 0 = green, 2 = red */
  F.light = (l, want) => { const G = window.game.graph, s = G.sig[l.sig]; if (!s) return; s.dark = s.fault = 0; s.off = s.nt = false; const [A, B] = s.G, cyc = A+B+12, t = (((G.time+s.t)%cyc)+cyc)%cyc, W = l.ph ? [.5, A+2] : [A+6, cyc-3], red = t >= W[0] && t < W[1]; if (want === 2) { if (!red) s.t += W[0]+.1-t; } else if (red) s.t += (l.ph ? A+4.4 : cyc-1.6)-t; };   // red as long as wanted, then red and amber, then green; a junction that went dark after a crash works again
})();
