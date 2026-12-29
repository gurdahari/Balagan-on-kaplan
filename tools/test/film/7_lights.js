// The same street in 2023 from above: everybody sings and holds up a light, then the name of the game
({ len:9.4, warm:5, music:['chant_demokratya','chant_busha','chant_kaplan','chant_oh','drums_protest_1'],
  async setup(g, F) { g.sky.set(20.5, 'clear'); await F.put(null, 250, -60, -Math.PI/2); await g.rally.start(2023, { step:async () => {} }); g.rally.program = () => {}; this.u = 0; g.rig.foot = () => this.cam(g); },
  /** a camera on a drone: just above the heads in front of the stage, then up and back */
  cam(g) { const c = g.R.cam, k = this.u, e = k*k*(3-2*k), L = (a, b) => a+(b-a)*e, x = L(329, 338), z = L(-57, -52), T = g.city.T(x, z); c.up.set(0, 1, 0); c.fov = L(56, 60); c.updateProjectionMatrix(); c.position.set(x, T+L(4.2, 35), z); c.lookAt(L(262, 205), g.city.T(262, -63)+L(1.6, -2), L(-64.5, -66)); g.R.blurK = 0; },
  warmUp(dt, g, F) { F.stand(); if (!this.m) { this.m = 1; g.rally.crowd.set('light'); } },
  begin(g, F) { const R = g.rally; R.act = 'answer'; R.reaction = 'sing'; R.chant = 'chant_oh'; for (const e of g.hud.root.children) if (!e.classList.contains('big')) e.style.display = 'none'; g.bubbles.clear(); g.bubbles.update = () => {}; g.rig.cut(); },
  play(t, dt, g, F) { F.stand(); this.u = Math.min(1, t/8.6); if (t > 4.3 && !this.n) { this.n = 1; g.hud.title('GTA TEL AVIV', 'משחק מעריצים לא רשמי · גרסת עבודה', 12000); } }
})
