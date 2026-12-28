// Late evening: the yellow car leaves the road and goes through empty tables; people jump aside and curse
({ len:9, warm:7,
  async setup(g, F) { g.sky.set(21.2, 'clear'); for (const t of g.dining.tables) if (Math.abs(t.z-299) < 9 && t.x < -238 && t.x > -300) t.shut = 1e9; this.L = F.path([[-214,303.5],[-228,302],[-240,300.6],[-250,299.4],[-262,298.9],[-274,298.7],[-284,300.5],[-300,303],[-318,304]]); const q = this.q = F.at(this.L, 0); this.c = await F.put('sport', q.x, q.z, Math.atan2(q.dx, q.dz), { c1:[.80,.36,.012], c2:[.02,.02,.02] }); },
  warmUp(dt, g, F) { g.input.touch.brake = 1; },
  begin(g, F) { const q = this.q; g.input.touch.brake = 0; F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 13); this.L.s = 0; g.scape.wantRadio = 0; },
  play(t, dt, g, F) { const v = this.c.v, r = F.drive(this.L, { speed:s => s < 72 ? 15 : 0, lat:[-.1, .1] }, dt); if (r.s > 74) { F.key('Space', v.speed > 1); g.input.touch.x = -.9; } if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} hurt ${(this.c.hurt || 0).toFixed(1)}`); }
})
