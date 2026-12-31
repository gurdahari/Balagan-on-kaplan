// Third film (31 Dec 2026): a late December afternoon on Ibn Gabirol, along the pillars, past the tables and the burger window
({ len:9.6, warm:7, music:[],
  async setup(g, F) { await F.there(-407.6, -103.2, Math.PI, 15.9, 'fair'); },
  warmUp(dt, g, F) { F.stand(); F.view(Math.PI-.42, .03, dt); },
  begin(g, F) { this.L = [[-407.2,-108],[-405.9,-113],[-405.0,-119],[-404.8,-127],[-405.2,-142]]; },
  play(t, dt, g, F) { const a = t < 1.2 ? .42 : t < 5.4 ? .78 : .20; F.go(this.L, dt, { free:true }); F.view(Math.PI-a, .03, dt, 1.5); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} ${g.player.x.toFixed(1)} ${g.player.z.toFixed(1)} people ${g.people.list.length}`); }
})
