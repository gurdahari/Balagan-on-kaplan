// evening on Ibn Gabirol: somebody looks for trouble; everything by keyboard: hit, kick, guard, grab and throw
({ len:11, warm:8, music:[],
  async setup(g, F) { await F.there(-433.5, -372, 0, 17.4, 'fair', 50); },
  warmUp(dt, g, F) { F.stand(); F.view(.15, .05, dt); },
  begin(g, F) { const P = g.people, h = g.player, p = this.p = P.add(P.B.ready.find(a => a.id === 'male_adult_11') || P.pick(), { state:'watch', keep:true }); p.x = h.x+.9; p.z = h.z+5.6; p.y = g.city.T(p.x, p.z)+.14; p.yaw = Math.PI; p.until = P.time+99; p.face = [h.x, h.z]; p.courage = 1; p.temper = 1; p.hp = 100; p.edge = null; this.k = 0; this.t1 = 0; },
  play(t, dt, g, F) {
    const P = g.player, p = this.p, d = Math.hypot(p.x-P.x, p.z-P.z), to = Math.atan2(p.x-P.x, p.z-P.z), say = (n, f) => { if (this.k === n) { this.k++; f(); F.log.push(`${t.toFixed(2)} step ${n} d ${d.toFixed(2)} hp ${p.hp.toFixed(0)} me ${P.health.toFixed(0)}`); } };
    if (this.k < 2) { if (d > 1.3) F.walk(p.x, p.z, false); else F.stand(); F.view(to-.35, .06, dt, 2.4); if (d < 5) say(0, () => { p.lookAt(P.x, P.y+1.6, P.z, 4); p.speak('מה אתה מסתכל, אחי? יש לך בעיה?', 2300); p.gesture('talk_angry'); }); if (d < 1.5) say(1, () => { this.t1 = t; g.people.fight(p); }); return; }
    const u = t-this.t1; F.view(to-.62, .10, dt, 2.2); if (d > 1.3 && !p.rag && p.state !== 'down' && u < 7 && !this.hold) F.walk(p.x, p.z, false); else F.stand();
    F.key('KeyL', u > .25 && u < .95); if (u > 1.05) say(2, () => F.tap('KeyJ')); if (u > 1.45) say(3, () => F.tap('KeyJ')); if (u > 2.0) say(4, () => F.tap('KeyK')); if (u > 3.0) say(5, () => F.tap('KeyJ')); if (u > 3.6) say(6, () => F.tap('KeyI')); if (u > 4.7) say(7, () => F.tap('KeyJ')); if (u > 5.6) say(8, () => F.tap('KeyK'));
    if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`   ${t.toFixed(2)} d ${d.toFixed(2)} me ${P.health.toFixed(0)} him ${p.hp.toFixed(0)} ${p.state} ${p.rag ? 'lies' : ''}`);
  }
})
