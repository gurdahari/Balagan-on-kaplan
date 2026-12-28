// Kaplan at dusk: fast through the traffic towards the Azrieli towers, then a handbrake turn into Begin Road
({ len:14.5, warm:7, music:['radio_med_1'],
  async setup(g, F) {
    const { Car } = await import('./js/actors/cars.js'), P = g.player, old = P.car; g.sky.set(this.hour ?? 18.1, 'clear'); g.scape.radio.k = 0; P.car = null; old.view?.dispose(); old.view = null; g.cars.remove(old);
    // the eastbound carriageway: always the straightest next link
    const G = g.graph, L = []; let l = G.links[619], s0 = 60; for (let i = 0; i < 16 && l; i++) { for (let s = i ? 2 : s0; s < l.len-2; s += 3) { const p = G.at(l, s, 0); L.push([p.x, p.z]); } F.log.push(`${l.id} ${l.len.toFixed(0)} [${l.off.map(o => o.toFixed(1))}] ${l.open.map(o => o ? 1 : 0).join('')} sig ${l.sig}/${l.ph} -> ${L.at(-1).map(v => v.toFixed(0))}`); if (l.sig >= 0) (this.sig ||= []).push(l); const a = G.at(l, l.len, 0).yaw; let b = null, w = .8; for (const n of l.next) { const d = Math.abs(F.wrap(G.at(n, Math.min(8, n.len), 0).yaw-a)); if (d < w && n.cls !== 'service') { w = d; b = n; } } l = b; if (L.at(-1)[0] > 460) break; }
    this.road = F.path(L); const q = F.at(this.road, 0, 1.7), c = this.c = new Car('sport', { x:q.x, y:g.city.T(q.x, q.z)+.05, z:q.z, yaw:Math.atan2(q.dx, q.dz), c1:[.80,.36,.012], c2:[.02,.02,.02], dirt:.03 }); P.enter(c, true); g.cars.clear(c, 2); P.applyAssist(); this.q = q;
  },
  warmUp(dt, g, F) { const v = this.c.v; F.stand(); g.input.touch.brake = 1; for (const l of this.sig || []) F.light(l, 0); },
  begin(g, F) { const v = this.c.v, q = this.q; g.cars.clear(this.c, 9); v.setPose(q.x, g.city.T(q.x, q.z)+.1, q.z, Math.atan2(q.dx, q.dz)); v.read(); g.cars.snap(this.c, true); v.setSpeed(15); this.road.s = 0; g.rig.yaw = Math.atan2(q.dx, q.dz); g.rig.cut(); g.scape.wantRadio = g.time+.01; const S = g.scape.radio; S.k = 0; },
  play(t, dt, g, F) { for (const l of this.sig || []) F.light(l, 0); const L = this.road, r = F.drive(L, { speed:s => 31, lat:[-.6, 3.6], want:() => 1.7 }, dt); if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`${t.toFixed(1)} s ${r.s.toFixed(0)}/${L.len.toFixed(0)} x ${this.c.v.x.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} want ${(r.vt*3.6).toFixed(0)} o ${r.o.toFixed(1)}>${L.o.toFixed(1)} n ${r.n} hurt ${(this.c.hurt || 0).toFixed(1)}`); }
})
