// The other vehicles: engines, tyres, sirens, impatient horns, cars that pass with loud music, air brakes.
import { clamp, damp, dist2, hash } from '../core/util.js';
import { KIND, SKID } from './engine.js';
const BIG = /bus|truck|watercannon/, TWO = /scooter|motor|bike/, TUNES = ['boom_1_loop','boom_2_loop','boom_3_loop','boom_4_loop'];
export class Traffic {
  constructor(g) { this.g = g; this.A = g.sound; this.v = []; this.sirens = []; this.t = 0; this.list = []; this.far = { x:0, y:0, z:0 }; }
  update(dt) {
    const g = this.g, A = this.A, P = A.space, C = g.cars; if (!C) return; const mine = g.player.car, low = g.R.preset === 'low'; if ((this.t -= dt) <= 0) { this.t = .25; this.choose(mine, low); }
    for (const q of this.v) {
      const c = q.c, v = c.v, s = Math.abs(v?.speed ?? c.speed ?? 0), a = clamp((s-(q.s ?? s))/Math.max(dt, .004)*.22), x = c.x, y = c.y+.6, z = c.z, dop = P.doppler(q, x, y, z, dt); q.a = damp(q.a, a, 4, dt);
      if (BIG.test(c.type) && s < .5 && q.s >= .5 && q.top > 4) { q.top = 0; A.event('car.airbrake', { x, y, z, k:1 }); } q.top = Math.max(q.top*(1-dt*.1), s); q.s = s;
      q.r.at(x, y, z); q.r.vol(clamp(s/17)*(1.15+.6*(g.sky.wet || 0))); q.r.rate((.7+s/32)*dop); if (q.e) { q.e.at(x, y, z); const el = q.k === 'electric', gear = s < 4.5 ? s/4.5 : s < 9 ? .45+(s-4.5)/4.5*.55 : .5+(s-9)/14*.5; q.e.vol(el ? .25+.4*clamp(s/8) : .75+.85*q.a); q.e.rate((el ? .5+s/24 : (780+gear*2300*(.75+.25*q.a))/q.rpm*(q.k === 'diesel' ? .62 : 1))*dop); }
    }
    for (const q of this.sirens) { const c = q.c; q.h.at(c.x, c.y+1.6, c.z); q.h.rate(P.doppler(q, c.x, c.y+1.6, c.z, dt)); }
    this.tune(dt); this.skid(dt, mine);
  }
  choose(mine, low) {
    const g = this.g, A = this.A, C = g.cars, p = A.space, L = this.list; L.length = 0; for (const c of C.traffic) if (c !== mine && !c.gone && (c.ai || c.v?.engineOn)) { const d = dist2(c.x, c.z, p.x, p.z); if (d < 58*58) { c.sd = d; L.push(c); } } for (const c of C.active) if (c !== mine && !c.gone && c.v?.engineOn && !c.ai && !C.traffic.includes(c)) { const d = dist2(c.x, c.z, p.x, p.z); if (d < 58*58) { c.sd = d; L.push(c); } }
    L.sort((a, b) => a.sd-b.sd); const max = low ? 3 : g.R.preset === 'medium' ? 5 : 7;
    for (let i = this.v.length-1; i >= 0; i--) { const q = this.v[i], k = L.indexOf(q.c); if (k >= 0 && k < max+1) continue; q.e?.stop(.4); q.r.stop(.4); this.v.splice(i, 1); }
    for (let i = 0; i < L.length && i < max && this.v.length < max; i++) { const c = L[i]; if (this.v.some(q => q.c === c)) continue; const k = KIND(c.type), n = k === 'none' ? null : 'engine_'+(k === 'car' ? 'car_low' : k), o = { vol:0, x:c.x, y:c.y+.6, z:c.z, ref:3.5, roll:1.5, bus:'cars', echo:.12 }; this.v.push({ c, k, e:n && A.loop(n, o), r:A.loop('road_loop', { ...o, ref:4.5, echo:0 }), rpm:A.idx[n]?.rpm || 1500, a:0, top:0 }); }
    // somebody in the queue sees green and is not amused
    const horn = g.town?.service.mood.horn || 1; for (const c of L) { if (!(c.blocked > (1.4+c.mood)/horn) || c.sd > 900 || (c.hornT || 0) > g.time || c.link && g.graph.light(c.link) !== 0 || Math.random() > .3) continue; c.hornT = g.time+4+Math.random()*8; const n = 1+(Math.random() < c.mood*.5 ? 1 : 0); for (let i = 0; i < n; i++) A.event(BIG.test(c.type) ? 'horn.big' : TWO.test(c.type) ? 'horn.small' : 'horn.car', { x:c.x, y:c.y+.8, z:c.z, id:c.id, rate:.94+c.id%7*.02, delay:i*.42, vol:.95 }); g.emit?.('horn', c); }
    // sirens carry far; a police car that only stands there with its lights on is silent
    const S = this.sirens; for (let i = S.length-1; i >= 0; i--) { const q = S[i]; if (q.c.siren && !q.c.gone && q.c !== mine && this.moves(q.c)) continue; q.h.stop(.3); S.splice(i, 1); } for (const T of [C.traffic, C.active]) for (const c of T) if (c.siren && c !== mine && S.length < 2 && !c.gone && this.moves(c) && dist2(c.x, c.z, p.x, p.z) < 420*420 && !S.some(q => q.c === c)) S.push({ c, h:A.loop(c.type === 'ambulance' || c.id%3 ? 'siren_wail_loop' : 'siren_yelp_loop', { vol:1, x:c.x, y:c.y+1.6, z:c.z, ref:17, roll:1, bus:'cars', echo:.4, rate:.97+c.id%5*.015 }) });
    const m = mine?.siren ? 1 : 0; if (m && !this.own) this.own = A.loop('siren_wail_loop', { vol:.5, bus:'body' }); else if (!m && this.own) { this.own.stop(.15); this.own = null; }
  }
  moves(c) { return !c.hush && (Math.abs(c.v?.speed ?? c.speed ?? 0) > 1.5 || (c.sirenT || 0) > this.g.time || c.chase); }
  /** open windows, bass first, the rest only when it is close */
  tune(dt) {
    const g = this.g, A = this.A, P = A.space, low = g.R.preset === 'low'; if ((this.tt = (this.tt || 0)-dt) <= 0) { this.tt = .5; let b = null, bd = 60*60; for (const c of this.list) if (hash(c.id, 77) < .13 && !BIG.test(c.type) && !TWO.test(c.type) && c.sd < bd) { bd = c.sd; b = c; } if (this.mc && this.mc !== b && (!b || this.mc.sd > 62*62 || this.mc.gone)) { this.mh.stop(.5); this.mc = null; } if (b && !this.mc) { this.mc = b; this.md = {}; this.mh = A.loop(TUNES[b.id%4], { vol:0, x:b.x, y:b.y+1, z:b.z, ref:6, roll:1.35, bus:'cars', echo:low ? 0 : .12 }); } }
    const c = this.mc; if (!c) return; const d = P.dist(c.x, c.y, c.z), n = clamp(1-(d-4)/42), y = c.y+1; this.mh.cap = 130+7500*n*n*n; this.mh.at(c.x, y, c.z); this.mh.vol(.9*clamp(1.35-d/58), .1); this.mh.rate(P.doppler(this.md, c.x, y, c.z, dt));
  }
  /** one shared squeal, at the vehicle that slides the most */
  skid(dt, mine) { const A = this.A; let b = null, k = .16; for (const q of this.v) { const W = q.c.v?.wheels; if (!W) continue; let m = 0; for (const w of W) m = Math.max(m, w.surf >= 5 && w.surf <= 7 ? 0 : SKID(w)); m *= clamp((q.s-1)/5); if (m > k) { k = m; b = q.c; } } this.sv = damp(this.sv || 0, b ? k : 0, b ? 14 : 7, dt); if (b && !this.sh) this.sh = A.loop('tyre_screech_loop', { vol:0, x:b.x, y:b.y+.2, z:b.z, ref:6, roll:1.2, bus:'cars', echo:.2 }); if (!this.sh) return; if (b) this.sh.at(b.x, b.y+.2, b.z); this.sh.vol(this.sv*.6, .05); this.sh.rate(.85+this.sv*.2); }
  stop() { for (const q of this.v) { q.e?.stop(.3); q.r.stop(.3); } this.v.length = 0; for (const q of this.sirens) q.h.stop(.3); this.sirens.length = 0; this.mh?.stop(.3); this.mc = null; this.sh?.stop(.2); this.sh = null; this.own?.stop(.1); this.own = null; }
}
