// December 2026: from the police line and the barriers over the heads of the crowd to the stage
({ len:9.4, warm:6, music:['chant_busha','chant_bchirot','chant_kaplan','chant_oh','drums_protest_1'],
  async setup(g, F) { g.sky.set(20.6, 'clear'); await F.put(null, 262, -62, Math.PI/2); await g.rally.start(2026, { step:async () => {} }); g.rally.program = () => {}; this.u = 0; g.rig.foot = () => this.cam(g); },
  /** a camera on a drone: low over the flags towards the stage and the towers */
  cam(g) { const c = g.R.cam, k = this.u, e = k*k*(3-2*k), L = (a, b) => a+(b-a)*e, x = L(238, 318), z = L(-46, -60), T = g.city.T(x, z); c.up.set(0, 1, 0); c.fov = 58; c.updateProjectionMatrix(); c.position.set(x, T+L(3.1, 7.4), z); c.lookAt(L(300, 372), g.city.T(300, -62)+L(3.4, 9), L(-66, -64)); g.R.blurK = .3; },
  warmUp(dt, g, F) { F.stand(); if (!this.m) { this.m = 1; g.rally.crowd.set('chant'); } },
  begin(g, F) { const R = g.rally; R.act = 'answer'; R.chant = R.reaction = 'chant_kaplan'; R.crowd.set('chant'); for (const e of g.hud.root.children) if (!e.classList.contains('big') && !e.classList.contains('sub')) e.style.display = 'none'; g.rig.cut(); },
  play(t, dt, g, F) { F.stand(); this.u = Math.min(1, t/9); if (t > 5.4 && !this.n) { this.n = 1; g.hud.title('GTA TEL AVIV', 'משחק מעריצים לא רשמי · גרסת עבודה', 12000); } }
})
