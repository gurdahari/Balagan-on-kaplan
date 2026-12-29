// Azrieli: up the moving stairs, the loudspeaker has something to say
({ len:7.6, warm:4, music:[],
  async setup(g, F) { g.sky.set(18, 'clear'); await F.put(null, 470, -120, 0); this.o = F.in('azrieli', 9.4, 0, 27.0, 1.5); this.L = F.way(this.o, [[12.6,27.6],[14.4,26.2],[14.4,15.2],[14.2,11],[9.6,4]]); },
  warmUp(dt, g, F) { F.stand(); F.view(1.85, .03, dt); },
  begin(g, F) { g.inside.callT = 0; g.rig.yaw = 1.9; g.rig.cut(); },
  play(t, dt, g, F) { F.go(this.L, dt, { pitch:t < 3 ? .02 : .10, turn:t > 3.2 && t < 6 ? .22 : 0, w:2.4 }); }
})
