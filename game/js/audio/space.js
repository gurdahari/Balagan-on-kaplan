// How sound behaves in space: what stands in between, how far away it dulls, the echo of the place, the pitch of things that pass.
import { clamp } from '../core/util.js';
import { ROOMS } from '../../data/sound.js';
const AIR = 343, HALL = /mall|foyer|theatre|museum|market/, DIR = Array.from({ length:8 }, (_, i) => [Math.sin(i*Math.PI/4), Math.cos(i*Math.PI/4)]);
/** impulse response of a room: a few first walls, then noise whose top dies first; energy 1 */
export function impulse(c, R, max = 9) {
  const sr = c.sampleRate, pre = R.pre/1000*sr|0, n = Math.max(256, Math.min(R.rt*1.05, max)*sr|0)+pre, b = c.createBuffer(2, n, sr);
  for (let ch = 0; ch < 2; ch++) {
    const d = b.getChannelData(ch); let l1 = 0, l2 = 0, seed = 7919+ch*104729, E = 0; const rnd = () => (seed = Math.imul(seed, 1664525)+1013904223|0)/2147483648, k = Math.log(1000)/(R.rt*sr);
    for (let i = pre; i < n; i++) { const t = (i-pre)/sr, fc = R.hi*(.3+.7*Math.exp(-t/(R.rt*.32))), a = 1-Math.exp(-6.283*fc/sr); l1 += a*(rnd()-l1); l2 += a*(l1-l2); d[i] = l2*Math.exp(-(i-pre)*k)*Math.min(1, t/(R.rt*.035)+.05); }
    for (let i = 0; i < n; i++) E += d[i]*d[i]; const g = .8/Math.sqrt(E || 1); for (let i = 0; i < n; i++) d[i] *= g;
    for (let i = 0; i < R.er; i++) { const u = (i+.5+rnd()*.45)/R.er, at = pre*.55+u*R.rt*.055*sr*(1+ch*.07)|0, h = .30*(1-.55*u)*(rnd() > 0 ? 1 : -1), w = 5+i*2; for (let j = 0; j < w && at+j < n; j++) d[at+j] += h*Math.sin(Math.PI*(j+.5)/w)*2/w; }
  }
  return b;
}
export class Space {
  constructor(A) { this.A = A; this.x = this.y = this.z = 0; this.fx = 0; this.fz = 1; this.vx = this.vz = 0; this.q = { d:0, wall:0, cut:20000, dim:1 }; this.kind = null; this.t = 0; this.wet = 0; this.name = 'street'; this.inside = 0; this.shut = 0; this.free = 1; this.speech = 1; this.green = 0; this.near = 48; this.wx = this.wz = 0; }
  attach(g) { this.g = g; this.G = g.ground; this.low = g.R.preset === 'low'; }
  /** two convolvers, so that one place can fade into the next */
  start(c) {
    this.c = c; this.in = c.createGain(); this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 20000; this.ret = c.createGain(); this.ret.gain.value = 1; this.lp.connect(this.ret); this.ret.connect(this.A.master); this.IR = {};
    this.V = [0, 1].map(() => { const i = c.createGain(), k = c.createConvolver(), o = c.createGain(); k.normalize = false; i.gain.value = 1; o.gain.value = 0; i.connect(k); k.connect(o); o.connect(this.lp); return { i, k, o, name:null, on:false }; }); this.enter('street'); if (c.state !== undefined && typeof setTimeout === 'function') Object.keys(ROOMS).forEach((n, i) => setTimeout(() => { this.IR[n] ||= impulse(c, ROOMS[n], this.low ? 1.1 : 3); }, 60+i*70));
  }
  /** changes the echo to that of another place */
  enter(name) {
    const R = ROOMS[name]; if (!R || this.name === name && this.kind) return; this.name = name; const t = this.c.currentTime, b = this.IR[name] ||= impulse(this.c, R, this.low ? 1.1 : 3), old = this.V.find(v => v.on), v = this.V.find(q => q !== old); this.kind = R;
    if (old) { old.on = false; old.o.gain.setTargetAtTime(0, t, .25); try { this.in.disconnect(old.i); } catch {} } v.k.buffer = b; v.on = true; v.name = name; this.in.connect(v.i); v.o.gain.cancelScheduledValues(t); v.o.gain.setTargetAtTime(R.wet*2.4, t, .2);
  }
  move(x, y, z, fx, fz) { this.x = x; this.y = y; this.z = z; this.fx = fx; this.fz = fz; }
  dist(x, y, z) { return Math.hypot(x-this.x, y-this.y, z-this.z); }
  /** the same curve as the panner */
  fall(x, y, z, ref, roll) { const d = this.dist(x, y, z); return d < ref ? 1 : ref/(ref+roll*(d-ref)); }
  /** metres of house between the ear and a point, as 0..1 */
  wall(x, y, z) {
    const G = this.G; if (!G || y > 28 || this.y > 45) return 0; const dx = x-this.x, dz = z-this.z, d = Math.hypot(dx, dz); if (d < 6 || d > 320) return 0; const n = Math.min(18, Math.ceil(d/2.5)); let k = 0, a = 0; for (let i = 1; i < n; i++) { const u = i/n; if (G.surface(this.x+dx*u, this.z+dz*u) === 255) { k++; if (i < 3 || i > n-3) a++; } }
    if (this.inside > .5 && k > n*.8) return 0; return clamp((k-a*.5)*d/n/8);
  }
  /** distance, houses in between, cut-off and loudness left; the result is reused */
  look(x, y, z, clear) { const q = this.q, d = q.d = this.dist(x, y, z), w = q.wall = clear ? 0 : this.wall(x, y, z); q.cut = Math.max(320, 20000/(1+(d/70)**1.35)*(1-.86*w)); q.dim = 1-.5*w; return q; }
  /** far things are heard more through the echo than directly; the panner is not in that path, so distance is counted here */
  send(echo, q, o) { const ref = o.ref || 5, roll = o.roll || 1.1, f = q.d < ref ? 1 : ref/(ref+roll*.72*(q.d-ref)); return (echo || 0)*f*(1+.6*q.wall); }
  /** pitch factor of something that moves; o keeps what is needed until the next call */
  doppler(o, x, y, z, dt) { const d = this.dist(x, y, z), v = o.dd === undefined ? 0 : (d-o.dd)/dt; if (o.dd === undefined || Math.abs(v) > 90) { o.dd = d; o.dv = 0; return 1; } o.dd = d; o.dv += (v-o.dv)*Math.min(1, dt*7); return AIR/(AIR+o.dv); }
  /** where am I? decides about the echo and how much of the street comes through */
  update(dt) {
    const g = this.g, A = this.A; if (!g) return; const k = this.inside = g.inside?.k || 0, car = g.player.car, shut = car && !/scooter|bike|bicycle|cart/.test(car.type) ? 1 : 0; this.shut += (shut-this.shut)*Math.min(1, dt*5); if ((this.t -= dt) > 0) return; this.t = .25; const s = this.shut;
    // closed windows and house walls
    const out = 20000*(1-s)*(1-s)+1500*s, st = Math.min(out, 20000*(1-k)*(1-k)+900*k); A.veil('world', out); A.veil('cars', st); A.veil('crowd', st); A.veil('amb', k > .5 ? 20000 : out); A.veil('voice', s > .5 ? 2200 : 20000); const l = 1-.42*s; A.lean('world', l); A.lean('cars', l*(1-.72*k)*.96); A.lean('crowd', (1-.38*s)*(1-.6*k)*this.speech); A.lean('voice', 1-.25*s); const hz = Math.min(out, st); if (Math.abs(hz-(this.hz || 20000)) > hz*.03) { this.hz = hz; this.lp.frequency.setTargetAtTime(hz, this.c.currentTime, .15); }
    if (!this.c || (this.rt = (this.rt || 0)-1) > 0) return; this.rt = 3;
    if (k > .5) { const z = g.inside.zone || g.inside.eye, n = z?.sound || z?.L?.sound || ''; this.enter(HALL.test(n) || HALL.test(z?.L?.id || '') ? 'hall' : /cafe|lobby/.test(n) ? 'room' : 'hall'); return; }
    if (this.x > 371 && this.x < 419 && this.z < -29 && this.z > -99 && this.y < (g.city.T(this.x, this.z) || 0)+7 && this.under()) { this.enter('tunnel'); return; }
    const G = this.G; let sum = 0, gr = 0, near = 48; for (const [a, b] of DIR) { let r = 48; for (let d = 4; d < 48; d += 4) { const u = G.surface(this.x+a*d, this.z+b*d); if (u === 255) { r = d; break; } if (u === 6 || u === 7 || u === 33) gr++; } sum += r; if (r < near) { near = r; this.wx = this.x+a*r; this.wz = this.z+b*r; } } this.green = gr/40; this.near = near; const f = this.free = sum/8/48; this.enter(this.y > (g.city.T(this.x, this.z) || 0)+24 || f > .80 ? 'open' : f < .36 ? 'canyon' : 'street');
  }
  /** under the covered part of the motorway there is a roof overhead */
  under() { try { return this.g.phys.cast(this.x, this.y+.3, this.z, 0, 1, 0, 14) < 14; } catch { return false; } }
}
