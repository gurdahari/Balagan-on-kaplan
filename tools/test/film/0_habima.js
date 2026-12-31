// Habima square in the afternoon, on an electric scooter, with the title
({ len:9.5, warm:7,
  async setup(g, F) { g.sky.set(14.4, 'clear'); this.L = F.path([[-604,92],[-606,78],[-605,60],[-602,40],[-599,14],[-598,-10],[-598,-40]]); const q = this.q = F.at(this.L, 0); this.c = await F.put('escooter', q.x, q.z, Math.atan2(q.dx, q.dz)); },
  warmUp(dt, g, F) { g.input.touch.brake = 1; },
  begin(g, F) { const q = this.q; g.input.touch.brake = 0; F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 5); this.L.s = 0; g.hud.title('GTA תל אביב', 'תל אביב, בין הבימה לעזריאלי', 3600); },
  play(t, dt, g, F) { const r = F.drive(this.L, { speed:() => 7, lat:[-1.5, 1.5] }, dt), h = Math.atan2(this.c.v.fx, this.c.v.fz); F.view(h+(t < 5 ? .42 : t < 7.6 ? .16 : 0), .13, dt, 1.5); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} up ${this.c.v.up?.toFixed(2)} hurt ${(this.c.hurt || 0).toFixed(1)}`); }
})
