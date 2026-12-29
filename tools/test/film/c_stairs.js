// Azrieli: up the moving stairs, the loudspeaker has something to say
({ len:7.6, warm:4, music:[],
  async setup(g, F) { g.sky.set(18, 'clear'); await F.put(null, 470, -120, 0); this.o = F.in('azrieli', 13.7, 0, 30.4, 2.9); this.L = F.way(this.o, [[14.35,28.2],[14.4,25.6],[14.4,15.2],[14.2,11],[9.6,4]]); },
  warmUp(dt, g, F) { F.stand(); F.view(2.86, .03, dt); },
  begin(g, F) { g.inside.callT = 0; g.rig.yaw = 2.86; g.rig.cut(); },
  play(t, dt, g, F) { if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(0)} at ${(g.player.x-this.o.x).toFixed(1)} ${(g.player.y-this.o.h).toFixed(1)} ${(g.player.z-this.o.z).toFixed(1)}`); F.go(this.L, dt, { pitch:t < 3 ? .02 : .12, turn:t > 3.4 ? .5 : 0, w:1.8 }); }
})
