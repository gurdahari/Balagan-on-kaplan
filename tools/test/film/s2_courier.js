// a courier in the evening traffic of Ibn Gabirol: waits at the red light, goes at green
({ len:10.5, warm:9, music:[],
  async setup(g, F) {
    await F.there(-409, 10, Math.PI, 17.05, 'fair', 40); const r = F.route(-407.5, 20, -409, -330, 0); this.road = F.path(r.P); this.links = r.links; this.sig = r.links.find(l => l.sig >= 0); const e = this.sig && g.graph.at(this.sig, this.sig.len-1.4, 0); this.stop = e ? F.proj(this.road, e.x, e.z).s : 1e9; this.s0 = e ? Math.max(0, this.stop-40) : 0; const q = this.q = F.at(this.road, this.s0), { bag } = await import('./js/missions/city.js'); this.c = await F.put('scooter', q.x, q.z, Math.atan2(q.dx, q.dz), { firm:'wolt', c1:[.0,.47,.75] });
    const H = g.player.hero, w = ['mi_wolt', 'chest', [0, -.13, -.31]]; w.mb = 1; H.wear.push(w); let s = 0; for (const l of r.links) { if (l === this.sig) break; s += l.len; } F.log.push(`road ${this.road.len.toFixed(0)} links ${r.links.map(l => l.id+':'+l.len.toFixed(0)+':'+l.sig).join(' ')} start ${q.x.toFixed(0)} ${q.z.toFixed(0)}`);
  },
  warmUp(dt, g, F) { F.stand(); g.input.touch.brake = 1; g.cars.density = .7; if (this.sig) F.light(this.sig, 2); const T = g.cars.traffic; for (const c of [...T]) if (c.crashed || c.wreck || c.v && Math.hypot(c.v.x-this.c.v.x, c.v.z-this.c.v.z) < 14 && c !== this.c) g.cars.remove(c); },
  begin(g, F) { const q = this.q; g.input.touch.brake = 0; F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 9); this.road.s = this.s0; F.log.push('stop at '+this.stop.toFixed(0)); },
  play(t, dt, g, F) { const red = t < 6.1; if (this.sig) F.light(this.sig, red ? 2 : 0); const r = F.drive(this.road, { speed:s => red ? Math.min(11, Math.sqrt(Math.max(0, 5.2*(this.stop-1.2-s)))) : 13, lat:[-.7,.7] }, dt); F.view(Math.atan2(r.dx, r.dz)+(red ? .16 : .05), .02, dt, 1.8); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} n ${r.n} ${this.c.v.x.toFixed(0)} ${this.c.v.z.toFixed(0)}`); }
})
