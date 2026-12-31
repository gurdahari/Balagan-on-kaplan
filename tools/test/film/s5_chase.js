// dusk on Kaplan towards the Azrieli towers with the police behind: sirens, traffic, a hard turn
({ len:12, warm:8, music:[],
  async setup(g, F) {
    g.cars.density0 = g.cars.density; g.cars.density = .3; await F.there(-150, -62, Math.PI/2, 16.6, 'fair', 60); const { Car } = await import('./js/actors/cars.js'), G = g.graph, L = [], l0 = G.nearest(-140, -56, undefined, 60); let l = l0.l; this.sig = [];
    const r = F.route(-140, -56, 455, -70, 0) || F.route(-140, -70, 455, -56, 0); this.road = F.path(r.P); this.sig = r.links.filter(k => k.sig >= 0); const q = this.q = F.at(this.road, 95); this.c = await F.put('sport', q.x, q.z, Math.atan2(q.dx, q.dz), { c1:[.80,.36,.012], c2:[.02,.02,.02] });
    this.pol = []; F.log.push(`road ${this.road.len.toFixed(0)} start ${q.x.toFixed(0)} ${q.z.toFixed(0)} links ${r.links.map(k => k.id+':'+(G.names[k.name]?.[1] || '')).join(' ').slice(0, 400)}`);
  },
  warmUp(dt, g, F) { F.stand(); g.input.touch.brake = 1; for (const l of this.sig) F.light(l, 0); },
  begin(g, F) {
    const q = this.q; g.input.touch.brake = 0; F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 17); this.road.s = 95; g.scape.wantRadio = 0; g.heat.add(60, 'speed'); const H = g.heat, old = H.last;
    for (const [s, r] of [[80, 1.8], [67, -1.2]]) { const p = F.at(this.road, s), x = p.x-p.dz*r, z = p.z+p.dx*r, yaw = Math.atan2(p.dx, p.dz); H.last = { x, z }; const S = g.police.send('police', 'player', { r0:0, r1:30, top:31 }); if (!S) { F.log.push('no police at '+s); continue; } const c = S.D.c; if (c.v) { c.v.setPose(x, g.city.T(x, z)+.12, z, yaw); c.v.read(); g.cars.snap(c, true); c.v.setSpeed(18); } else { c.x = x; c.z = z; c.y = g.city.T(x, z); c.yaw = yaw; } S.D.speed = 18; this.pol.push(S); F.log.push(`police ${x.toFixed(0)} ${z.toFixed(0)} ${c.v ? 'body' : 'light'}`); }
    H.last = old;
  },
  play(t, dt, g, F) { for (const l of this.sig) F.light(l, 0); const r = F.drive(this.road, { speed:t => 23, lat:[-.6, 3.4], want:() => 1.4 }, dt), v = this.c.v; F.view(Math.atan2(r.dx, r.dz)+(t > 4.2 && t < 6.4 ? Math.PI*.82 : 0), .02, dt, t > 4 && t < 6.8 ? 4.6 : 2.4);
    if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} x ${v.x.toFixed(0)} z ${v.z.toFixed(0)} n ${r.n} level ${g.heat.level} police ${this.pol.map(S => S.k+Math.hypot((S.D.c.v || S.D.c).x-v.x, (S.D.c.v || S.D.c).z-v.z).toFixed(0)).join(' ')} hurt ${(this.c.hurt || 0).toFixed(1)}`); }
})
