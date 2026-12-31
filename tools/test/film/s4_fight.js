// Dizengoff Square in the afternoon: somebody looks for trouble; everything by keyboard: guard, blows, kick, grab and throw
({ len:10.5, warm:6, music:[],
  async setup(g, F) { await F.there(-1115.6, -587, Math.atan2(-19, 16), 15.7, 'clear', 40); await g.bodies.need(['sports_male_04']); },
  warmUp(dt, g, F) { F.stand(); F.view(Math.atan2(-19, 16)+.15, .05, dt); },
  begin(g, F) { const P = g.people, h = g.player, a = Math.atan2(-19, 16), p = this.p = P.add(g.bodies.av.sports_male_04 || P.pick(), { state:'watch', keep:true }); p.x = h.x+Math.sin(a)*5.2+.7; p.z = h.z+Math.cos(a)*5.2; p.y = g.city.T(p.x, p.z)+.14; p.yaw = a+Math.PI; p.until = P.time+99; p.face = [h.x, h.z]; p.courage = .8; p.temper = .6; p.hp = 100; p.edge = null; this.k = 0; this.t1 = 0; },
  play(t, dt, g, F) {
    const P = g.player, p = this.p, d = Math.hypot(p.x-P.x, p.z-P.z), to = Math.atan2(p.x-P.x, p.z-P.z), say = (n, f) => { if (this.k === n) { this.k++; f(); F.log.push(`${t.toFixed(2)} step ${n} d ${d.toFixed(2)} hp ${p.hp.toFixed(0)} me ${P.health.toFixed(0)}`); } };
    if (this.k < 2) { if (d > 1.35) F.walk(p.x, p.z, false); else F.stand(); F.view(to-.35, .06, dt, 2.4); if (d < 4.6) say(0, () => { p.lookAt(P.x, P.y+1.6, P.z, 4); p.speak('מה אתה מסתכל, אחי? יש לך בעיה?', 2300); p.gesture('talk_angry'); }); if (d < 1.6) say(1, () => { this.t1 = t; g.people.fight(p); if (p.fi) { p.fi.skill = .08; p.fi.next = g.people.time+.25; } }); return; }
    const u = t-this.t1; if (p.fi) p.fi.skill = .08; F.view(to-.55, .09, dt, 2.2); const down = p.rag || p.state === 'down' || p.hp < 30; if (d > 1.25 && !down && u < 8) F.walk(p.x, p.z, false); else F.stand();
    F.key('KeyL', u > .1 && u < 1.0); if (u > 1.1) say(2, () => F.tap('KeyJ')); if (u > 1.5) say(3, () => F.tap('KeyJ')); if (u > 1.95) say(4, () => F.tap('KeyJ')); if (u > 2.6) say(5, () => F.tap('KeyK')); if (u > 3.5) say(6, () => F.tap('KeyJ')); if (u > 3.9) say(7, () => F.tap('KeyJ')); if (u > 4.6) say(8, () => F.tap('KeyI')); if (u > 5.5) say(9, () => F.tap('KeyK')); if (u > 6.4) say(10, () => F.tap('KeyJ'));
    if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`   ${t.toFixed(2)} d ${d.toFixed(2)} me ${P.health.toFixed(0)} him ${p.hp.toFixed(0)} ${p.state} ${p.rag ? 'lies' : ''}`);
  }
})
