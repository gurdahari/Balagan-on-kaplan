// The vehicle the player sits in: engine from crossfaded loops, tyres on the road, skids, wind, kerbs, gears.
import { clamp, damp } from '../core/util.js';
export const KIND = t => /bus|truck|van|sherut|ambulance|watercannon|kiosk/.test(t) ? 'diesel' : t === 'ev' ? 'electric' : /^scooter/.test(t) ? 'scooter' : /motorbike|policebike/.test(t) ? 'moto' : /escooter|bicycle|cart/.test(t) ? 'none' : 'car';
/** no cabin around the ears */
export const OPEN = t => /scooter|bike|bicycle|cart/.test(t);
/** share of a wheel that slides, 0..1; the same limit as the skid marks */
export const SKID = w => w.hit && w.Fz > 0 ? clamp((w.slip || 0) > .16 ? .12+(w.slip-.16)*1.15 : 0)*Math.min(1.1, w.Fz/w.Fz0) : 0;
export class EngineSound {
  constructor(A, type, s) {
    this.A = A; this.type = type; const k = this.k = KIND(type), names = k === 'car' ? ['engine_car_low','engine_car_mid','engine_car_high'] : k === 'none' ? [] : ['engine_'+k], o = { vol:0, bus:'body' };
    this.L = names.map(n => ({ n, h:A.loop(n, o), rpm:A.idx[n]?.rpm || 3000 })); this.road = A.loop('road_loop', o); this.sq = A.loop('tyre_screech_loop', o); this.gr = A.loop('skid_gravel_loop', o); this.wind = A.loop('amb_wind_high', o); this.beep = null; this.s = s; this.load = 0; this.red = s.red || 6000; this.slip = 0; this.soft = 0; this.big = /bus|truck|watercannon/.test(type);
  }
  update(v, dt) {
    const rpm = Math.max(v.rpm || 0, v.engineOn ? (v.s.idle || 0) : 0), thr = v.input.throttle, on = v.engineOn ? 1 : 0; this.load = damp(this.load, v.shiftT > 0 ? thr*.25 : thr, 9, dt); const g = (.50+1.0*this.load)*on*.62;
    if (this.k === 'car') { const R = this.red/6400, a = clamp((rpm/R-1500)/1500), b = clamp((rpm/R-3600)/1700); for (let i = 0; i < 3; i++) { const q = this.L[i], w = i === 0 ? 1-a : i === 1 ? a*(1-b) : b; q.h.vol(Math.sqrt(w)*g*(i === 0 ? 1.25 : 1)); q.h.rate(rpm/R/q.rpm); } }
    else if (this.L[0]) { const q = this.L[0], e = this.k === 'electric'; q.h.vol(e ? (.10+.8*this.load)*clamp(v.speed/9) : g); q.h.rate(e ? .35+v.speed/26 : rpm/q.rpm); }
    let slip = 0, soft = 0; for (const w of v.wheels) if (w.hit) { const e = Math.max(SKID(w), w.abs < .5 && v.speed > 6 ? .35 : 0), s = w.surf; if (s === 6 || s === 5 || s === 7 || s === 19 || s === 33) soft = Math.max(soft, Math.min(1, v.speed*.03+e)); else slip = Math.max(slip, e); }
    this.slip = slip > this.slip ? slip : damp(this.slip, slip, 9, dt); this.soft = damp(this.soft, soft, 10, dt); const sp = clamp((v.speed-1)/5), wet = this.A.g?.sky?.wet || 0; this.sq.vol(this.slip*sp*.44*(1-.55*wet), .03); this.sq.rate(.80+clamp(v.speed/60)*.30+this.slip*.10); this.gr.vol(this.soft*.4, .05);
    const air = v.grounded ? 1 : .15; this.road.vol(clamp(v.speed/38)*(.80+.55*wet)*air); this.road.rate(.6+v.speed/45+.12*wet); this.wind.vol(clamp((v.speed-14)/50)*(OPEN(this.type) ? 1.7 : .9)); this.wind.rate(.8+v.speed/80); this.kerb(v); this.gear(v);
    if (this.big) { const r = v.dirn < 0 && v.vlong < -.3; if (r && !this.beep) this.beep = this.A.loop('reverse_beep_loop', { vol:.5, bus:'body' }); else if (!r && this.beep) { this.beep.stop(.1); this.beep = null; } }
  }
  /** a wheel jumps over an edge: its spring is suddenly pushed in */
  kerb(v) { if (v.speed < 1.5) { this.lf = null; return; } const W = v.wheels, F = this.lf ||= W.map(w => w.Fz/w.Fz0 || 1); for (let i = 0; i < W.length; i++) { const w = W[i], f = w.hit ? w.Fz/w.Fz0 : 0, up = f-F[i]; F[i] += (f-F[i])*.35; if (up > .75 && f > 1.5) this.A.event('car.kerb', { k:clamp((up-.6)/2.2) }); } }
  gear(v) { if (v.gear !== this.g0) { if (this.g0 !== undefined && v.gear > 0 && this.k !== 'electric' && this.k !== 'none' && v.speed > 2) this.A.event('car.gear', { k:clamp(v.gear/5) }); this.g0 = v.gear; } }
  stop() { for (const q of this.L) q.h.stop(); this.road.stop(); this.sq.stop(); this.gr.stop(); this.wind.stop(); this.beep?.stop(); this.beep = null; }
}
