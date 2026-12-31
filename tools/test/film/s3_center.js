// inside Dizengoff Center in the morning: a glide through the atrium over all floors, then on foot past the real shops
({ len:9, warm:6, music:[],
  async setup(g, F) {
    await F.there(-1050, -276, 0, 10.6, 'clear', 40); for (let i = 0; i < 80 && !g.landmarks.list.some(l => l.id === 'center_b'); i++) { for (let k = 0; k < 3; k++) F.step(false); await F.wait(50); }
    const L = g.landmarks.list.find(l => l.id === 'center_b'), N = L.meta.walk.nodes.map(p => [p[0]+L.x, p[1]+L.h, p[2]+L.z]), W = [[-1003,-322],[-1000,-322],[-997,-321],[-994,-319]], y = N.filter(p => Math.hypot(p[0]+1003, p[2]+322) < 4).map(p => p[1]).sort((a, b) => a-b)[0] ?? -9.95;
    this.L = W.slice(1); this.at = [W[0][0], W[0][1], Math.PI/2, y+.05]; g.player.place(...this.at); g.rig.yaw = Math.PI/2; g.rig.cut(); F.log.push('floors '+[...new Set(N.map(p => p[1].toFixed(1)))].sort((a, b) => a-b).join(' ')+' hero at '+this.at.map(v => v.toFixed(1)).join(' ')); this.u = 0; const foot = g.rig.foot; this.free = () => { delete g.rig.foot; g.rig.cut(); }; g.rig.foot = () => this.cam(g);
  },
  cam(g) { const c = g.R.cam, k = this.u, L = (a, b) => a+(b-a)*k; c.up.set(0, 1, 0); c.fov = 64; c.updateProjectionMatrix(); const T = this.T0 ??= g.city.T(-989, -309); c.position.set(L(-989, -992.5), T+L(3.4, 2.2), L(-309, -311.5)); c.lookAt(L(-1012, -1013), T+L(.4, -1.6), L(-324, -321)); g.R.blurK = .3; },
  warmUp(dt, g, F) { F.stand(); if (!this.w) { this.w = 1; g.player.place(...this.at); } },
  begin(g, F) {},
  play(t, dt, g, F) { this.u = .45+Math.min(1, t/3.8)*.8; if (t < 3.6) { F.stand(); return; } if (!this.f) { this.f = 1; this.free(); g.rig.yaw = this.at[2]-.5; } F.go(this.L, dt, { free:true }); F.view(this.at[2]+.25, .03, dt, 1.2); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} ${g.player.x.toFixed(1)} ${g.player.z.toFixed(1)} h ${g.player.y.toFixed(1)} people ${g.people.list.length} rooms ${g.rooms.list.length}`); }
})
