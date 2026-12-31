// at home: on the sofa, the evening news on television
({ len:7.4, warm:3, music:[],
  async setup(g, F) { await F.there(-636.5, -150.5, Math.PI, 19.9, 'clear', 40); g.home.want = true; for (let i = 0; i < 90 && !g.home.C?.bath; i++) { for (let k = 0; k < 4; k++) F.step(false); await F.wait(20); } g.home.at.sit(0); g.home.tv.power(true, true); g.home.tv.go(this.ch ?? 0); for (let i = 0; i < 40; i++) { F.step(false); await F.wait(10); } F.log.push('spot '+g.home.spot+' tv '+g.home.tv.n+' '+JSON.stringify(g.player.sit?.s?.home || null)); },
  warmUp(dt, g, F) { F.stand(); },
  begin(g, F) {},
  play(t, dt, g, F) { if (t > 3.9 && !this.a) { this.a = 1; F.tap('KeyC'); } if (Math.floor(t) !== Math.floor(t-dt)) F.log.push(`${t.toFixed(1)} ${g.home.spot} ${g.home.tv.b?.id || ''}`); }
})
