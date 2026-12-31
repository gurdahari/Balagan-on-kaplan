// dusk on Kaplan towards the Azrieli towers with the police behind: sirens, traffic, a hard turn
({ len:12, warm:8, seed:9, music:[],
  async setup(g, F) {
    g.cars.density0 = g.cars.density; g.cars.density = .3; await F.there(-150, -62, Math.PI/2, 16.6, 'fair', 60); const { Car } = await import('./js/actors/cars.js'), G = g.graph, L = [], l0 = G.nearest(-140, -56, undefined, 60); let l = l0.l; this.sig = [];
    const r = F.route(-140, -56, 455, -70, 0) || F.route(-140, -70, 455, -56, 0); this.road = F.path(r.P); this.sig = r.links.filter(k => k.sig >= 0); const q = this.q = F.at(this.road, 95); this.c = await F.put('sport', q.x, q.z, Math.atan2(q.dx, q.dz), { c1:[.80,.36,.012], c2:[.02,.02,.02] });
    this.pol = []; F.log.push(`road ${this.road.len.toFixed(0)} start ${q.x.toFixed(0)} ${q.z.toFixed(0)} links ${r.links.map(k => k.id+':'+(G.names[k.name]?.[1] || '')).join(' ').slice(0, 400)}`);
  },
  warmUp(dt, g, F) { F.stand(); g.input.touch.brake = 1; for (const l of this.sig) F.light(l, 0); const V = this.c.v; for (const c of [...g.cars.traffic]) { if (c === this.c) continue; const x = (c.v || c).x, z = (c.v || c).z, p = F.proj(this.road, x, z); if (p.s > 30 && p.s < 140 && p.d < 5) g.cars.remove(c); } const h = this.c.hurt || 0; if (h > (this.h0 || 0)+.3) { this.h0 = h; F.log.push(`before the start: hit ${h.toFixed(1)}, speed ${V.speed.toFixed(1)}, near ${g.cars.active.filter(c => c !== this.c && c.v && Math.hypot(c.v.x-V.x, c.v.z-V.z) < 9).map(c => c.type).join(' ')}`); } },
  /** a police car follows the track of the hero's car, `gap` metres behind and `side` metres beside it, with its own engine, wheels and weight */
  tail(S, dt, g) {
    const D = S.D, c = D.c, T = this.trail; if (!c.v) { g.cars.clear(c, .6); c.q = null; if (!g.cars.wake(c)) return; c.v.setSpeed(18); } const v = c.v, I = v.input, sp = v.vlong, cl = (x, a, b) => Math.max(a, Math.min(b, x)); v.engineOn = true; v.parked = false; v.simple = false; let b = 1e9, i = 0; for (let k = T.length-1; k >= 0; k--) { const e = (T[k][0]-v.x)**2+(T[k][1]-v.z)**2; if (e < b) { b = e; i = k; } }
    const j = Math.min(T.length-2, i+Math.round(5+Math.max(0, sp)*.45)), p = T[j], q = T[j+1], l = Math.hypot(q[0]-p[0], q[1]-p[1]) || 1, tx = p[0]-(q[1]-p[1])/l*S.side-v.x, tz = p[1]+(q[0]-p[0])/l*S.side-v.z, a = Math.atan2(tx, tz)-Math.atan2(v.fx, v.fz), e = Math.atan2(Math.sin(a), Math.cos(a)), st = cl(Math.atan2(2*v.wb*Math.sin(e), Math.hypot(tx, tz) || 1)/(v.lim || .5), -1, 1), over = sp-Math.max(0, this.c.v.speed+(T.length-1-i-S.gap)*.8);
    I.steer += (st-I.steer)*Math.min(1, 11*dt); I.hand = 0; I.throttle = over < 0 ? cl(-over*.4+.08, 0, 1) : 0; I.brake = over > 1 ? cl(over*.35, 0, 1) : 0; c.brake = I.brake > .05 ? 1 : 0;
  },
  begin(g, F) {
    const q = this.q; g.input.touch.brake = 0; F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 17); this.road.s = 95; g.scape.wantRadio = 0; g.heat.add(60, 'speed'); const H = g.heat, old = H.last;
    this.trail = []; for (let s = 40; s <= 95; s++) { const p = F.at(this.road, s); this.trail.push([p.x, p.z]); } g.combat?.injury?.heal?.(g.player.body || g.player); F.log.push(`start: hurt ${(this.c.hurt || 0).toFixed(1)}`); this.c.hurt = 0;
    for (const [s, side, gap] of [[82, 1.5, 12], [69, -1.3, 23]]) { const p = F.at(this.road, s), x = p.x-p.dz*side, z = p.z+p.dx*side, yaw = Math.atan2(p.dx, p.dz); H.last = { x, z }; const S = g.police.send('police', 'player', { r0:0, r1:30, top:31 }); if (!S) { F.log.push('no police at '+s); continue; } const c = S.D.c; S.side = side; S.gap = gap; if (c.v) { c.v.setPose(x, g.city.T(x, z)+.12, z, yaw); c.v.read(); g.cars.snap(c, true); c.v.setSpeed(18); } else { c.x = x; c.z = z; c.y = g.city.T(x, z); c.yaw = yaw; } S.D.speed = 18; S.D.step = dt => this.tail(S, dt, g); this.pol.push(S); }
    H.last = old;
  },
  play(t, dt, g, F) { for (const l of this.sig) F.light(l, 0); { const T = this.trail, v = this.c.v, e = T[T.length-1]; if (Math.hypot(v.x-e[0], v.z-e[1]) > 1) T.push([v.x, v.z]); } const r = F.drive(this.road, { speed:t => 23, lat:[-.6, 3.4], want:() => 1.4 }, dt), v = this.c.v; F.view(Math.atan2(r.dx, r.dz)+(t > 4.2 && t < 6.4 ? Math.PI*.82 : 0), .02, dt, t > 4 && t < 6.8 ? 4.6 : 2.4);
    if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} x ${v.x.toFixed(0)} z ${v.z.toFixed(0)} n ${r.n} level ${g.heat.level} police ${this.pol.map(S => S.k+Math.hypot((S.D.c.v || S.D.c).x-v.x, (S.D.c.v || S.D.c).z-v.z).toFixed(0)).join(' ')} hurt ${(this.c.hurt || 0).toFixed(1)}`); }
})
