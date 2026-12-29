// Kaplan 2023: in the middle of the drummers, everybody jumps
({ len:8.6, warm:6, music:['chant_demokratya','chant_busha','chant_kaplan','chant_oh','drums_protest_1','drums_protest_2'],
  async setup(g, F) { g.sky.set(20.2, 'clear'); await F.put(null, 300, -60, -Math.PI/2); await g.rally.start(2023, { step:async () => {} }); g.rally.program = () => {}; g.rig.crowd = 1; const b = this.b = (g.rally.bands || g.rally.crowd.bands || [])[0]; F.log.push('band '+JSON.stringify(b)); if (b) { const a = Math.atan2(b.x-349, 0); g.player.place(b.x-3.6, b.z+1.2, Math.PI/2); g.rig.yaw = Math.PI/2; } },
  warmUp(dt, g, F) { F.stand(); F.view(Math.PI/2+.1, .06, dt); if (!this.m) { this.m = 1; g.rally.crowd.set('jump'); } },
  begin(g, F) { const R = g.rally; R.act = 'answer'; R.chant = R.reaction = 'chant_demokratya'; R.crowd.set('jump'); R.show('', R.R.words?.chant_demokratya || 'דמוקרטיה!', true); g.rig.yaw = Math.PI/2+.45; g.rig.cut(); },
  play(t, dt, g, F) { F.stand(); if (t > .5 && !this.j) { this.j = 1; F.tap('Digit3'); } if (t > 4.6 && !this.f) { this.f = 1; F.tap('Digit5'); } F.view(Math.PI/2+.45-1.1*Math.min(1, t/8), .05-.10*Math.min(1, Math.max(0, (t-3)/4)), dt, 1.6); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} full ${g.rally.crowd.full.length} drawn ${g.rally.crowd.drawn} join ${g.rally.join.k}`); }
})
