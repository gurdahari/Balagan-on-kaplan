// Sarona market at noon: down the middle aisle between the tables
({ len:6.6, warm:4, music:[],
  async setup(g, F) { g.sky.set(12.6, 'clear'); await F.put(null, 200, -20, 0); this.o = F.in('sarona_market', -5.5, 0, -35.2, 0); this.L = F.way(this.o, [[-5.5,-29],[-4.6,-23.5],[-2.9,-18.2],[-2.6,-14]]); },
  warmUp(dt, g, F) { F.stand(); F.view(.12, .05, dt); },
  begin(g, F) { g.inside.quiet = 0; g.rig.yaw = .25; g.rig.cut(); },
  play(t, dt, g, F) { F.go(this.L, dt, { turn:.18-.10*t/6, pitch:.04, w:1.6 }); if (t > .9 && !this.k) { this.k = 1; const q = g.inside.places.find(p => p.id === 'sarona_market').posts.filter(s => s.p).sort((a, b) => Math.hypot(a.x-g.player.x, a.z-g.player.z)-Math.hypot(b.x-g.player.x, b.z-g.player.z))[0]; if (q) { g.inside.quiet = 0; q.p.next = 0; } } }
})
