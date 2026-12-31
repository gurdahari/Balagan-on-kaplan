// inside Dizengoff Center: from the gallery along the real shops of its list
({ len:9, warm:6, music:[],
  async setup(g, F) {
    await F.there(-1050, -276, 0, 18.2, 'clear', 50); for (let i = 0; i < 80 && !g.landmarks.list.some(l => l.id === 'center_b'); i++) { for (let k = 0; k < 3; k++) F.step(false); await F.wait(50); }
    const L = g.landmarks.list.find(l => l.id === 'center_b'), N = L.meta.walk.nodes.map(p => [p[0]+L.x, p[1]+L.h, p[2]+L.z]), Q = N.filter(p => Math.abs(p[1]+9.95-0) < .7), c = Q.reduce((a, p) => [a[0]+p[0]/Q.length, 0, a[2]+p[2]/Q.length], [0, 0, 0]);
    // the way: from one end of the gallery along its points, always the next nearest one ahead
    const k0 = Q.reduce((a, p) => Math.hypot(p[0]-c[0], p[2]-c[2]) > Math.hypot(a[0]-c[0], a[2]-c[2]) ? p : a, Q[0]); let p = Q[Math.floor(.55*Q.length)%Q.length]; const W = [p], used = new Set([p]); let dir = null; for (let i = 0; i < 14; i++) { let b = null, bs = 1e9; for (const q of Q) { if (used.has(q)) continue; const dx = q[0]-p[0], dz = q[2]-p[2], d = Math.hypot(dx, dz); if (d < 1.2 || d > 9) continue; const turn = dir ? 1-(dx*dir[0]+dz*dir[1])/d : 0; const s = d+turn*9; if (s < bs) { bs = s; b = q; } } if (!b) break; const d = Math.hypot(b[0]-p[0], b[2]-p[2]); dir = [(b[0]-p[0])/d, (b[2]-p[2])/d]; W.push(b); used.add(b); p = b; }
    this.L = W.slice(1).map(q => [q[0], q[2]]); const yaw = Math.atan2(W[1][0]-W[0][0], W[1][2]-W[0][2]); this.at = [W[0][0], W[0][2], yaw, W[0][1]+.05]; g.player.place(...this.at); g.rig.yaw = yaw; g.rig.cut(); F.log.push('way '+W.map(q => q.map(v => v.toFixed(0)).join(',')).join(' '));
  },
  warmUp(dt, g, F) { F.stand(); if (!this.w) { this.w = 1; g.player.place(...this.at); g.rig.yaw = this.at[2]; g.rig.cut(); } },
  begin(g, F) {},
  play(t, dt, g, F) { F.go(this.L, dt, { free:true }); const p = this.L[Math.min(this.L.i || 0, this.L.length-1)], y = Math.atan2(p[0]-g.player.x, p[1]-g.player.z); F.view(y+(t < 3 ? .35 : t < 6 ? -.45 : .15), .03, dt, 1.4); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} ${g.player.x.toFixed(1)} ${g.player.z.toFixed(1)} h ${g.player.y.toFixed(1)} people ${g.people.list.length} rooms ${g.rooms.list.length}`); }
})
