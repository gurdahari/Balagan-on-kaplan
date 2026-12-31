// Dizengoff Square in the afternoon: somebody looks for trouble; everything by keyboard: guard, two blows, a grab with two punches and a throw; then the hero walks off
({ len:10.5, warm:6, seed:11, music:[],
  async setup(g, F) { await F.there(-1115.6, -587, Math.atan2(-19, 16), 15.7, 'clear', 40); await g.bodies.need(['sports_male_04']); F.clear(-1119, -584, 11); },
  warmUp(dt, g, F) { F.stand(); F.view(Math.atan2(-19, 16)+.15, .05, dt); },
  begin(g, F) {
    const P = g.people, h = g.player, a = Math.atan2(-19, 16); F.clear(h.x+Math.sin(a)*4, h.z+Math.cos(a)*4, 9); const p = this.p = P.add(g.bodies.av.sports_male_04 || P.pick(), { state:'watch', keep:true });
    p.x = h.x+Math.sin(a)*5.2+.7; p.z = h.z+Math.cos(a)*5.2; p.y = g.city.T(p.x, p.z)+.14; p.yaw = a+Math.PI; p.until = P.time+99; p.face = [h.x, h.z]; p.courage = 1; p.temper = .7; p.hp = 100; p.edge = null; this.k = 0; this.t1 = 0; this.at = 0;
  },
  play(t, dt, g, F) {
    const P = g.player, me = g.combat.me, p = this.p, d = Math.hypot(p.x-P.x, p.z-P.z), to = Math.atan2(p.x-P.x, p.z-P.z), next = () => { this.k++; this.at = t; F.log.push(`${t.toFixed(2)} step ${this.k} d ${d.toFixed(2)} hp ${p.hp.toFixed(0)} me ${P.health.toFixed(0)} grip ${me.grip ? me.grip.k : '-'}`); }, u = t-this.at, down = p.rag || p.state === 'down';
    if (this.k < 2) { if (d > 1.35) F.walk(p.x, p.z, false); else F.stand(); F.view(to-.35, .06, dt, 2.4); if (this.k === 0 && d < 4.6) { next(); p.lookAt(P.x, P.y+1.6, P.z, 4); p.speak('מה אתה מסתכל, אחי? יש לך בעיה?', 2300); p.gesture('talk_angry'); } if (this.k === 1 && d < 1.6) { next(); g.people.fight(p); if (p.fi) { p.fi.skill = .08; p.fi.next = g.people.time+.25; } } return; }
    if (p.fi) p.fi.skill = .06; F.view(to-.55, .09, dt, 2.2); if (this.k < 9) { if (d > 1.15 && !down && !me.grip) F.walk(p.x, p.z, false); else F.stand(); } F.key('KeyL', this.k === 2 && u > .1 && u < .8);
    if (this.k === 2 && u > .95) { next(); F.tap('KeyJ'); } else if (this.k === 3 && u > .42) { next(); F.tap('KeyJ'); } else if (this.k === 4 && u > .55 && d < 1.5) { next(); F.tap('KeyI'); }
    else if (this.k === 5) { if (me.grip && u > .5) { next(); F.tap('KeyJ'); } else if (!me.grip && u > .8) { this.k = 4; this.at = t; } }
    else if (this.k === 6 && u > .55) { next(); F.tap('KeyJ'); }
    else if (this.k === 7 && u > .6) { if (me.grip) { next(); F.key('KeyA', true); F.tap('KeyK'); } else { next(); F.tap('KeyK'); } }
    else if (this.k === 8) { if (u > .4) F.key('KeyA', false); if (down) { next(); p.keep = true; } }
    else if (this.k === 9) { if (u > .9) { if (!this.off) this.off = [P.x+Math.sin(to+2.5)*9, P.z+Math.cos(to+2.5)*9]; F.walk(...this.off, false); } else F.stand(); }
    if (Math.floor(t*2) !== Math.floor((t-dt)*2)) F.log.push(`   ${t.toFixed(2)} k ${this.k} d ${d.toFixed(2)} me ${P.health.toFixed(0)} him ${p.hp.toFixed(0)} ${p.state} ${p.rag ? 'lies' : ''} ${me.grip ? 'grip '+me.grip.k : ''}`);
  }
})
