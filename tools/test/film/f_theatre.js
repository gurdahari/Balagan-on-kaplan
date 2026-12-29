// Habima: down the aisle of the big hall while the comedy is on
({ len:7.4, warm:4, music:[],
  async setup(g, F) { g.sky.set(20.2, 'clear'); await F.put(null, -600, 20, 0); this.o = F.in('habima', -4.95, 2.1, 3.1, 2.9); this.L = F.way(this.o, [[-3.7,-1.9],[-2.6,-6.4]]); this.q = g.inside.places.find(p => p.id === 'habima'); },
  warmUp(dt, g, F) { F.stand(); F.view(2.95, .05, dt); this.q.show = { i:10, t:1e9 }; },
  begin(g, F) { const P = g.player.pos, W = [...g.people.list].filter(p => p.state !== 'sit' && !p.keep && p !== P && (p.x-P.x)**2+(p.z-P.z)**2 < 400), n = g.people.list.length; for (const p of W) g.people.remove(p); F.log.push('walkers removed '+W.length+' of '+n); this.q.show = { i:10, t:g.people.time+.5 }; g.rig.yaw = 2.92; g.rig.cut(); },
  play(t, dt, g, F) { F.go(this.L, dt, { free:true }); const k = Math.min(1, Math.max(0, (t-3.4)/1.6)); F.view(2.95-(k > 0 ? 2.3*k : 0), .05-.02*k, dt, 2.2); }
})
