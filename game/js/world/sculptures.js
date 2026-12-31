// Works of art that really stand there and that everybody knows; all others of the map (kind `artwork`) get an abstract sculpture. Used by props.js.
const DARK = [.15,.15,.16], STONE = [.90,.87,.80], T = Math.PI*2;
const HUE = [[.86,.10,.10],[.95,.36,.06],[.98,.74,.06],[.55,.74,.12],[.08,.52,.24],[.04,.48,.62],[.08,.24,.66],[.36,.14,.56],[.74,.10,.44]], INK = [[.05,.05,.06],[.93,.93,.90],[.07,.18,.52],[.93,.93,.90]];
/** where (map metres) which one stands, how wide it is and how high */
export const REAL = { agam:{ at:[-1131.5,574.7], rad:7, top:5 } };
export const SCULPT = {
  /** Fire and Water, Yaacov Agam 1986, middle of Dizengoff Square: five jagged wheels one on the other, every tooth another colour on each side, in a round basin */
  agam(g, q, v, lm) {
    const P = (a, r, y) => [Math.cos(a)*r, y, Math.sin(a)*r], n = q ? 48 : 20; g.cyl(0, 0, 0, 6.6, 6.6, .46, n, STONE, 4, false); g.cyl(0, .28, 0, 6.25, 6.25, .02, n, [.10,.30,.34], 63);
    for (let i = 0; i < n; i++) { const a = i/n*T, b = (i+1)/n*T; g.quad(P(b, 6.6, .46), P(a, 6.6, .46), P(a, 6.25, .46), P(b, 6.25, .46), STONE, 4, [0,0,.8,.35]); g.quad(P(a, 6.25, .28), P(b, 6.25, .28), P(b, 6.25, .46), P(a, 6.25, .46), STONE, 4, [0,0,.8,.2]); }
    g.cyl(0, .1, 0, 3.4, 3.4, .5, q ? 24 : 12, DARK, 26, false);
    [[4.4,32],[3.5,26],[2.6,20],[1.75,14],[.95,8]].forEach(([R, N], k) => { const y = .55+k*.82, r = R-.44+k*.04, H = .70;
      g.cyl(0, y+H-.05, 0, r, r, .04, q ? N : 12, DARK, 26); g.cyl(0, y-.12, 0, r-.25, r-.25, .14, q ? N : 12, DARK, 26, false);
      for (let i = 0; i < N; i++) { const a = i/N*T, m = (i+.5)/N*T, b = (i+1)/N*T, h = (i/N*9*(k%2 ? 2 : 1)+k*2)%9|0, B = q ? 2 : 1; g.tri(P(b, r, y+H), P(m, R, y+H), P(a, r, y+H), HUE[(h+4)%9], 62);
        for (let j = 0; j < B; j++) { const u = y+j*H/B, w = u+H/B, e = R-(q ? .16*(1-j) : 0); g.quad(P(m, e, u), P(a, r, u), P(a, r, w), P(m, e+(q && !j ? .16 : 0), w), HUE[(h+j)%9], 62, [0,0,.3,.35]); g.quad(P(b, r, u), P(m, e, u), P(m, e+(q && !j ? .16 : 0), w), P(b, r, w), (i+j)%2 ? INK[0] : INK[1+(k%2)*(i%4 === 0)], 62, [0,0,.3,.35]); } } });
    g.cyl(0, 4.5, 0, .34, .24, .5, 12, DARK, 26); if (q) for (let i = 0; i < 12; i++) lm.cyl(Math.cos(i/12*T)*5.5, .29, Math.sin(i/12*T)*5.5, .10, .10, .04, 8, [.75,.90,1], 0);
  }
};
