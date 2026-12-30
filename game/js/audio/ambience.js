// The air of a place: street by day and by night, the motorway, green corners with birds and crickets, rain, wind on the roofs, air conditioners, building sites, and small things far away.
import { clamp, damp, dist2, hash, smooth } from '../core/util.js';
import { OPEN } from './engine.js';
const R = Math.random;
export class Ambience {
  constructor(g) {
    this.g = g; this.A = g.sound; this.bed = {}; this.t = 0; this.caf = 0; this.next = { bird:3, dog:20, cat:35, horn:12, site:4, siren:90, hum:0 };
    // middle line of the motorway: x for every 40 m of y
    const M = g.city.meta, T = M.trench?.[0] || []; this.way = []; for (let y = -940; y <= 1300; y += 40) { let a = 1e9, b = -1e9; for (let i = 0; i < T.length; i++) { const p = T[i], q = T[(i+1)%T.length]; if ((p[1]-y)*(q[1]-y) > 0 || p[1] === q[1]) continue; const x = p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]); a = Math.min(a, x); b = Math.max(b, x); } this.way.push(a < b ? (a+b)/2 : null); }
    this.sites = (M.constr || []).map(P => { let x = 0, y = 0; for (const p of P) { x += p[0]; y += p[1]; } return [x/P.length, -y/P.length]; });
  }
  /** a bed that follows its wish slowly; o = place or bus */
  lay(n, v, dt, o) { let q = this.bed[n]; if (!q) { if (v < .01) return null; q = this.bed[n] = { v:0, set:0, h:this.A.loop(n, { vol:0, bus:'amb', ...o }) }; } q.v = damp(q.v, v, 1.6, dt); if (Math.abs(q.v-q.set) > .008 || v === 0 && q.v < .004 && q.set) { q.set = q.v < .004 ? 0 : q.v; q.h.vol(q.set, .12); } return q; }
  update(dt) {
    const g = this.g, A = this.A, P = A.space, h = g.sky.hours, k = P.inside, car = g.player.car, up = P.y-(g.city.T(P.x, P.z) || 0), open = 1-.9*k, day = smooth(5.2, 7.5, h)*(1-smooth(19.5, 22.5, h)), low = g.R.preset === 'low', hush = clamp((g.crowd?.hear?.all || 0)*1.4, 0, .75), rain = g.sky.rain || 0, wet = g.sky.wet || 0;
    if ((this.t -= dt) <= 0) { this.t = .3; let c = 0; for (const p of g.people.near) if (p.state === 'sit') { const d = dist2(p.x, p.z, P.x, P.z); if (d < 900) c += 1/(1+d*.05); } this.cw = clamp(c*.24); } this.caf = damp(this.caf, this.cw || 0, 2, dt);
    const high = clamp((up-14)/40), street = open*(1-.6*high)*(1-.55*hush);
    this.lay('amb_street_day', (.45+1.2*day)*street*(1-.35*clamp(P.green*2)), dt); this.lay('amb_night', 1.4*(1-day)*street, dt); this.lay('amb_cafe', this.caf*3.1*open, dt); if (!low) this.lay('crowd_murmur_loop', this.caf*.9*open, dt);
    this.lay('amb_wind_high', (high*1.5+rain*.15)*open, dt); this.lay('leaves_loop', clamp(P.green*2.2)*open*(.35+.4*(1-g.sky.haze || 0)+rain*.3), dt); this.lay('crickets_loop', clamp(P.green*2.6)*open*(1-day)*(1-rain)*.8, dt);
    this.lay('rain_loop', clamp(rain*1.3)*open*(car && !OPEN(car.type) ? .5 : 1), dt); this.lay('rain_roof_loop', clamp(rain*1.3)*(car && !OPEN(car.type) ? 1 : 0), dt, { bus:'body' });
    // the Ayalon: a constant roar from the east
    const j = Math.round((-P.z+940)/40), wx = this.way[j < 0 ? 0 : j > this.way.length-1 ? this.way.length-1 : j]; if (wx !== null && wx !== undefined && Math.abs(wx-P.x) < 520) { const q = this.lay('motorway_loop', (.55+.45*day)*open*(1-.4*hush), dt, { x:wx, y:(g.city.T(wx, P.z) || 0)+3, z:P.z, ref:32, roll:1.15, clear:true }); q?.h.at(P.x+clamp(wx-P.x, -400, 400), (g.city.T(P.x, P.z) || 0)+3, P.z+(Math.abs(wx-P.x) < 25 ? 8 : 0)); }
    // an air conditioner on the next wall, some walls have none
    if ((this.next.hum -= dt) <= 0) { this.next.hum = .6; const on = !k && P.near < 13 && up < 8 && hash(Math.round(P.wx/9), Math.round(P.wz/9)) < .45, q = this.bed.aircon_loop; if (on && (!q || dist2(q.x || 0, q.z || 0, P.wx, P.wz) > 100)) { this.acx = P.wx; this.acz = P.wz; if (q) { q.x = P.wx; q.z = P.wz; q.h.at(P.wx, P.y+2.2, P.wz); } } this.ac = on ? .55*(g.sky.rain > .3 ? .4 : 1) : 0; }
    this.lay('aircon_loop', low ? 0 : this.ac || 0, dt, { x:this.acx, y:P.y+2.2, z:this.acz, ref:2.5, roll:1.3, clear:true }); if (dt > 0 && k < .5) this.small(dt, day, up, rain, hush);
  }
  /** single things, around and far away */
  small(dt, day, up, rain, hush) {
    const g = this.g, A = this.A, P = A.space, N = this.next, h = g.sky.hours, a = R()*6.283, put = (n, d, y, o) => A.event(n, { x:P.x+Math.sin(a)*d, y:P.y+y, z:P.z+Math.cos(a)*d, ...o });
    if ((N.bird -= dt) <= 0) { const w = clamp(P.green*2.4+.12); N.bird = (1.5+R()*7)/(.35+w); if (day > .5 && rain < .2 && hush < .5) put('bird', 7+R()*16, 4+R()*5, { vol:.5+.5*w }); }
    if ((N.dog -= dt) <= 0) { N.dog = 24+R()*50; if (up < 20 && hush < .4) { put('dog', 45+R()*50, 2, { vol:.9 }); if (R() < .5) put('dog', 50+R()*50, 2, { vol:.8, delay:.5+R() }); } }
    if ((N.cat -= dt) <= 0) { N.cat = 40+R()*80; if (day < .5 && up < 6 && !g.player.car) put('cat', 9+R()*12, .3, { vol:.7 }); }
    if ((N.horn -= dt) <= 0) { N.horn = 9+R()*24; if (h > 6.5 && up < 60) put(R() < .75 ? 'horn.car' : R() < .5 ? 'horn.small' : 'horn.big', 85+R()*90, 1, { vol:.9 }); }
    if ((N.site -= dt) <= 0) { N.site = .8+R()*3.4; if (h > 7 && h < 17 && rain < .4) { let b = null, bd = 170*170; for (const s of this.sites) { const d = dist2(s[0], s[1], P.x, P.z); if (d < bd) { bd = d; b = s; } } if (b) A.event('site', { x:b[0]+(R()-.5)*20, y:P.y+4+R()*8, z:b[1]+(R()-.5)*20 }); else N.site = 6; } }
    // now and then a siren crosses the town, streets away
    if ((N.siren -= dt) <= 0 && !this.sir) { N.siren = 120+R()*200; if (g.R.preset !== 'low' && hush < .5) { const s = 14+R()*8; this.sir = { t:0, T:16+R()*8, x:P.x+Math.sin(a)*230, z:P.z+Math.cos(a)*230, vx:-Math.sin(a+.7)*s, vz:-Math.cos(a+.7)*s }; this.sir.h = A.loop(R() < .6 ? 'siren_wail_loop' : 'siren_yelp_loop', { vol:0, x:this.sir.x, y:P.y+2, z:this.sir.z, ref:17, roll:1, bus:'cars', echo:.5 }); } }
    const q = this.sir; if (q) { q.t += dt; q.x += q.vx*dt; q.z += q.vz*dt; q.h.at(q.x, P.y+2, q.z); q.h.vol(.8*Math.sin(Math.PI*clamp(q.t/q.T)), .3); q.h.rate(P.doppler(q, q.x, P.y+2, q.z, dt)); if (q.t > q.T) { q.h.stop(.5); this.sir = null; } }
  }
  stop() { for (const n in this.bed) this.bed[n].h.stop(.4); this.bed = {}; this.sir?.h.stop(.3); this.sir = null; }
}
