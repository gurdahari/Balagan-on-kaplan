// the same evening from above: from the barriers over the heads to the stage and the towers, then the name of the game
({ len:10.5, warm:6, music:['chant_busha','chant_bchirot','chant_kaplan','chant_oh','drums_protest_1'],
  async setup(g, F) { g.sky.set(20.6, 'clear'); await F.put(null, 262, -62, Math.PI/2); for (let i = 0; i < 40; i++) { for (let k = 0; k < 3; k++) F.step(false); await F.wait(30); } await g.rally.start(2026, { step:async () => {} }); g.rally.program = () => {}; this.u = 0; g.rig.foot = () => this.cam(g); },
  cam(g) { const c = g.R.cam, k = this.u, e = k*k*(3-2*k), L = (a, b) => a+(b-a)*e, x = L(232, 330), z = L(-47, -58), T = g.city.T(x, z); c.up.set(0, 1, 0); c.fov = 58; c.updateProjectionMatrix(); c.position.set(x, T+L(3.0, 13), z); c.lookAt(L(300, 400), g.city.T(300, -62)+L(3.4, 12), L(-66, -64)); g.R.blurK = .3; },
  warmUp(dt, g, F) { F.stand(); if (!this.m) { this.m = 1; g.rally.crowd.set('chant'); } },
  begin(g, F) { const R = g.rally; R.act = 'answer'; R.chant = R.reaction = 'chant_kaplan'; R.crowd.set('chant'); for (const e of g.hud.root.children) if (!e.classList.contains('big') && !e.classList.contains('sub')) e.style.display = 'none'; g.rig.cut(); },
  play(t, dt, g, F) { F.stand(); this.u = Math.min(1, t/10); if (t > 5.9 && !this.n) { this.n = 1; g.hud.title('GTA TEL AVIV', 'משחק מעריצים לא רשמי', 12000); } }
})
