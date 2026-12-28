// Ibn Gabirol in the evening: past the tables, a car at the red light, and off into Kaplan
({ len:17, warm:9, music:['radio_med_1'],
  async setup(g, F) {
    const { Car } = await import('./js/actors/cars.js'), P = g.player, old = P.car; g.sky.set(this.hour ?? 17.72, 'clear'); P.car = null; old.view?.dispose(); old.view = null; g.cars.remove(old); P.mode = 'foot'; P.place(-423.2, -41, Math.PI); P.hero.an.loco(0); g.rig.yaw = Math.PI+.25; g.rig.pitch = .10; g.rig.cut();
    const l = this.l = g.graph.links[410], s = l.len-6.5, q = g.graph.at(l, s, l.off[1]), c = this.c = new Car('sport', { x:q.x, y:q.y, z:q.z, yaw:q.yaw, c1:[.80,.36,.012], c2:[.02,.02,.02], dirt:.03, ai:true, link:l, lane:1, s, speed:0, mood:1, blink:0, held:1e9 }); g.cars.plan(c); l.cars[1].push(c); g.cars.traffic.push(c);
    this.road = F.path([[q.x,q.z],[-419.6,-84],[-417.2,-74],[-415.4,-62],[-415,-40],[-414.6,0],[-413,60]]); this.st = 'walk'; this.way = [[-423.4,-52],[-423.6,-62],[-424.6,-70],[-428,-77.5],[-428.5,-86]]; this.w = 0; F.log.push('stop '+l.stop+' len '+l.len.toFixed(1)+' path '+this.road.len.toFixed(0));
  },
  warmUp(dt, g, F) { this.c.held = 1e9; F.stand(); F.view(Math.PI+.25, .10, dt); },
  begin(g) { g.hud.title('בלגן בקפלן', 'אבן גבירול, תל אביב', 3000); },
  play(t, dt, g, F) {
    const P = g.player, c = this.c; if (this.st === 'walk') {
      const w = this.way[this.w], d = F.walk(w[0], w[1], t > 6.2); if (d < 1.1 && this.w < this.way.length-1) this.w++; const f = t < 1.5 ? Math.PI+.25 : t < 4.6 ? Math.PI+.55 : t < 6.6 ? Math.PI-.25 : Math.PI+.05; F.view(f, t < 4.6 ? .07 : .12, dt, 2.2);
      if (this.w === this.way.length-1 && d < 2.2 || Math.hypot(P.x-c.x, P.z-c.z) < 6) { this.st = 'car'; }
    } else if (this.st === 'car') {
      const m = g.look.model(c.type), yaw = c.v ? Math.atan2(c.v.fx, c.v.fz) : c.yaw, D = m.doors[1], x = c.x-(m.wid/2+.55)*Math.cos(yaw)+D.z*Math.sin(yaw), z = c.z+(m.wid/2+.55)*Math.sin(yaw)+D.z*Math.cos(yaw), d = F.walk(x, z, true); F.view(Math.atan2(c.x-P.x, c.z-P.z)+.5, .16, dt, 2.6); if (P.near === c && d < 1.0) { F.stand(); F.tap('KeyF'); this.st = 'in'; F.log.push('door '+t.toFixed(2)); }
    } else if (this.st === 'in') { F.stand(); if (P.car) { this.st = 'drive'; this.t1 = t; F.log.push('drive '+t.toFixed(2)); } }
    else {
      const u = t-this.t1; if (u < .55) return; const r = F.drive(this.road, { speed:() => 24, lat:[-1.2, 1.4] }, dt); F.log.push(`${t.toFixed(2)} s ${r.s.toFixed(0)} v ${(r.sp*3.6).toFixed(0)} o ${r.o.toFixed(1)} n ${r.n}`);
    }
  } })
