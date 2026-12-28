// A sunny afternoon in front of the restaurants: words, a push, fists; the guests get up and run
({ len:11, warm:9,
  async setup(g, F) { g.sky.set(14.8, 'clear'); await F.put(null, -225.5, 301.8, -Math.PI/2); },
  warmUp(dt, g, F) { F.stand(); F.view(-Math.PI/2-.2, .1, dt); },
  begin(g, F) { const P = g.people, L = []; for (let i = 0; i < 400 && L.length < 1; i++) { const a = P.pick(); if (a.sex === 'm' && !a.tags.some(t => /older|police|guard|soldier/.test(t))) L.push(a); } const p = this.p = P.add(L[0], { state:'watch', keep:true }); p.x = -234; p.z = 301.2; p.y = g.city.T(p.x, p.z)+.14; p.yaw = Math.PI/2; p.until = P.time+99; p.face = [-225, 301.6]; p.courage = 1; p.temper = 1; p.hp = 100; p.edge = null; this.k = 0; },
  play(t, dt, g, F) {
    const P = g.player, p = this.p, d = Math.hypot(p.x-P.x, p.z-P.z), to = Math.atan2(p.x-P.x, p.z-P.z), say = (n, f) => { if (this.k === n) { this.k++; f(); F.log.push(`${t.toFixed(2)} step ${n} d ${d.toFixed(2)} hp ${p.hp.toFixed(0)}`); } };
    if (this.k < 2) { if (d > 1.25) F.walk(p.x, p.z, false); else F.stand(); F.view(-Math.PI/2-.22, .1, dt, 2.4); if (d < 4.2) say(0, () => { p.lookAt(P.x, P.y+1.6, P.z, 4); p.speak('מה אתה מסתכל? יש לך בעיה?', 2300); p.gesture('talk_angry'); }); if (d < 1.4) say(1, () => { this.t1 = t; }); return; }
    const u = t-this.t1; F.view(to-.6, .14, dt, 2); if (d > 1.35 && !p.rag && p.state !== 'down' && u < 6) F.walk(p.x, p.z, false); else F.stand();
    if (u > .9) say(2, () => F.click()); if (u > 1.35) say(3, () => F.click()); if (u > 3.2) say(4, () => F.click()); if (u > 3.65) say(5, () => F.click()); if (u > 4.05) say(6, () => F.click());
  }
})
