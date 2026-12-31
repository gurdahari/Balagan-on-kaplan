// Saturday evening on Kaplan, 2023: on foot through the middle of the crowd towards the stage (the last scene shows the other camp, December 2026)
({ len:9.8, warm:5, music:['chant_busha','chant_demokratya','chant_kaplan','chant_oh','drums_protest_1'],
  async setup(g, F) { g.sky.set(20.1, 'clear'); await F.put(null, 283, -58, Math.PI/2); for (let i = 0; i < 40; i++) { for (let k = 0; k < 3; k++) F.step(false); await F.wait(30); } await g.rally.start(2023, { step:async () => {} }); g.rally.program = () => {}; g.rig.crowd = 1; await F.put(null, 283, -58, Math.PI/2); },
  warmUp(dt, g, F) { F.stand(); F.view(Math.PI/2+.55, .06, dt); if (!this.m) { this.m = 1; g.rally.crowd.set('cheer'); } },
  begin(g, F) { const R = g.rally; R.act = 'answer'; R.chant = R.reaction = 'chant_demokratya'; R.crowd.set('chant'); R.show('', 'דמוקרטיה!', true); g.hud.subtitle('הקהל', 'דמוקרטיה!', 5200); g.rig.yaw = Math.PI/2+.55; g.rig.cut(); },
  play(t, dt, g, F) { F.walk(322, -60.5, false); F.view(Math.PI/2+.55-.62*Math.min(1, Math.max(0, (t-.8)/4)), .06-.02*Math.min(1, t/6), dt, 2.2); if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} x ${g.player.pos.x.toFixed(1)} z ${g.player.pos.z.toFixed(1)} full ${g.rally.crowd.full.length} drawn ${g.rally.crowd.drawn} n ${g.rally.crowd.n ?? ''}`); }
})
