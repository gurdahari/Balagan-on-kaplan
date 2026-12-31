// sunset over the sea: the yellow car along the promenade
({ len:9, warm:8, music:[],
  async setup(g, F) {
    await F.there(-1800, -640, 0, 16.35, 'fair', 60); const r = F.route(-1790, -700, -2010, -60, 1) || F.route(-1790, -700, -2010, -60, 0); this.road = F.path(r.P); const q = this.q = F.at(this.road, 0); this.sig = r.links.filter(l => l.sig >= 0); this.c = await F.put('sport', q.x, q.z, Math.atan2(q.dx, q.dz), { c1:[.80,.36,.012], c2:[.02,.02,.02] }); F.log.push(`road ${this.road.len.toFixed(0)} start ${q.x.toFixed(0)} ${q.z.toFixed(0)} links ${r.links.map(l => l.id+':'+(l.name || '')).join(' ').slice(0, 300)}`);
  },
  warmUp(dt, g, F) { F.stand(); g.input.touch.brake = 1; for (const l of this.sig) F.light(l, 0); },
  begin(g, F) { const q = this.q; g.input.touch.brake = 0; F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 15); this.road.s = 0; g.scape.wantRadio = 0; },
  play(t, dt, g, F) { for (const l of this.sig) F.light(l, 0); const r = F.drive(this.road, { speed:() => 21, lat:[-.4,.4] }, dt); F.view(Math.atan2(r.dx, r.dz)+(t < 1.6 ? .05 : .38), -.01, dt, 1.4); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} n ${r.n} ${this.c.v.x.toFixed(0)} ${this.c.v.z.toFixed(0)}`); }
})
