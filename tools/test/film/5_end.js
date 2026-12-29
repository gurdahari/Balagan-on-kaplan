// Kaplan at night from above, with the name of the game
({ len:6, warm:6,
  async setup(g, F) { g.sky.set(20.8, 'clear'); await F.put('sedan', 60, -56, Math.PI/2); g.oa = .35; },
  warmUp(dt, g, F) { g.input.touch.brake = 1; },
  begin(g, F) { g.state = 'home'; for (const e of g.hud.root.children) if (!e.classList.contains('big')) e.style.display = 'none'; g.hud.title('GTA TEL AVIV', 'משחק מעריצים לא רשמי · גרסת עבודה', 9000); },
  play(t, dt, g, F) { g.oa += dt*.035; }
})
