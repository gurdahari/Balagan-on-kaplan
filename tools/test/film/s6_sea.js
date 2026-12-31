// sunset over the sea: a glide along the promenade above the beach, then the yellow car on Herbert Samuel
({ len:9.8, warm:8, seed:5, music:[],
  cam(g) { const c = g.R.cam, k = this.u || 0, L = (a, b) => a+(b-a)*k, A = this.A; c.up.set(0, 1, 0); c.fov = 62; c.updateProjectionMatrix(); const T = this.T0 ??= g.city.T(A[0], A[2]); c.position.set(L(A[0], A[3]), T+L(A[1], A[4]), L(A[2], A[5])); c.lookAt(L(A[6], A[9]), T+L(A[7], A[10]), L(A[8], A[11])); g.R.blurK = .3; },
  async setup(g, F) {
    await F.there(-1800, -640, 0, 16.25, 'fair', 60); const r = F.route(-1790, -700, -2010, -60, 0); this.road = F.path(r.P); const q = this.q = F.at(this.road, 0); this.sig = r.links.filter(l => l.sig >= 0); this.free(g, F); this.c = await F.put('sport', q.x, q.z, Math.atan2(q.dx, q.dz), { c1:[.80,.36,.012], c2:[.02,.02,.02] }); F.log.push(`road ${this.road.len.toFixed(0)} start ${q.x.toFixed(0)} ${q.z.toFixed(0)} links ${r.links.map(l => l.id+':'+(l.name || '')).join(' ').slice(0, 300)}`);
  },
  /** nobody drives into a car that suddenly stands there */
  free(g, F) { for (const c of [...g.cars.traffic]) { if (c === this.c) continue; const v = c.v || c, p = F.proj(this.road, v.x, v.z); if (p.s < 140 && p.d < 9) g.cars.remove(c); } },
  warmUp(dt, g, F) { this.free(g, F); F.stand(); F.key('Space', true) /* the brake pedal would drive backwards */; for (const l of this.sig) F.light(l, 0); },
  begin(g, F) { this.A = F.sea || [-1822,3.1,-742, -1818,2.6,-730, -1870,-1.2,-722, -1868,-1.2,-700]; g.combat.injury.heal(g.player.body || g.combat.me.o || g.player); g.player.health = 100; g.scape.wantRadio = 0; this.on = false; g.rig.vehicle = () => this.cam(g); this.back = () => { delete g.rig.vehicle; g.rig.cut(); }; },
  play(t, dt, g, F) {
    for (const l of this.sig) F.light(l, 0); this.u = Math.min(1, t/3.6); if (t < 3.5) { F.stand(); F.key('Space', true); return; } if (!this.on) { this.on = true; this.back(); const q = this.q; F.key('Space', false); F.roll(this.c, q.x, q.z, Math.atan2(q.dx, q.dz), 15); this.road.s = 0; }
    const r = F.drive(this.road, { speed:() => 21, lat:[-.4,.4] }, dt); F.view(Math.atan2(r.dx, r.dz)+(t < 4.6 ? .05 : -.62), .0, dt, 1.3); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} n ${r.n} ${this.c.v.x.toFixed(0)} ${this.c.v.z.toFixed(0)}`); }
})
