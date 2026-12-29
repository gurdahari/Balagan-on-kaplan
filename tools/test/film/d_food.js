// The food court: a falafel with everything
({ len:8.2, warm:4, music:[],
  async setup(g, F) { g.sky.set(18.2, 'clear'); await F.put(null, 470, -120, 0); const o = this.o = F.in('azrieli', 5, 11.4, -86, 3.1), q = this.q = g.inside.places.find(p => p.id === 'azrieli'), k = q.posts.find(s => s.shop === 'falafel'), c = this.s = q.spots.find(s => s.shop === 'falafel'); const dx = c.x-k.x, dz = c.z-k.z, d = Math.hypot(dx, dz); this.a = [c.x+dx/d*6.2, c.z+dz/d*6.2]; g.player.place(this.a[0], this.a[1], Math.atan2(-dx, -dz), o.h+11.42); this.yaw = Math.atan2(-dx, -dz); this.k = k; this.L = [[c.x+dx/d*.1, c.z+dz/d*.1]]; q.clear(); },
  warmUp(dt, g, F) { F.stand(); F.view(this.yaw+.2, .05, dt); if (this.s.occ) for (const p of [...this.q.list]) if (p.at === this.s) this.q.drop(p); },
  begin(g, F) { g.inside.quiet = 0; if (this.k.p) this.k.p.next = 0; g.player.health = 70; g.rig.yaw = this.yaw+.25; g.rig.cut(); },
  play(t, dt, g, F) { if (!this.e) { const e = F.go(this.L, dt, { pitch:.05, turn:.22, w:1.8 }); if (e || t > 3.6) { this.e = t; F.stand(); F.tap('KeyE'); F.log.push('order '+t.toFixed(1)+' '+(g.inside.at?.text || '-')); } } else { F.stand(); F.view(this.yaw+.22+1.25*Math.min(1, Math.max(0, (t-this.e-.5)/3)), .08, dt, 1.8); } }
})
