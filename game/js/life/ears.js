// The ears of the minds: older messages of the game (blows, crashes, horns, broken glass, a stolen car, weapons, rain) become happenings in the one language of the street and go out as 'event'.
// Nothing is decided here. Whoever hears an event answers in minds.js.
import { dist2 } from '../core/util.js';
const FIST = /fist|kick|foot|knee|hand|shove|trip|light|heavy|combo/;
export class Ears {
  constructor(M) {
    const g = this.g = M.g; this.M = M; this.mute = 0; this.t = 0; this.just = new Map(); this.last = {}; this.pile = null; this.wasRain = g.sky.rain > .3;
    const on = (n, f) => g.on(n, (a, b, c) => { if (M.on && !this.mute) f(a, b, c); });
    on('harm', o => this.harm(o)); on('hurt', (d, o) => { if (o?.by && o.by !== 'player' && o.by.av) this.harm({ p:'player', d, by:o.by, how:o.how || 'fist' }); });
    on('crash', (c, e) => this.crash(c, e)); on('smash', (kind, x, z, v) => this.smash(x, z, v)); on('horn', c => this.horn(c));
    on('crime', o => { if (o.kind === 'carjack') this.send('theft', o.x, o.z, { k:.95, r:28, who:'player', to:o.p || null, what:'car' }); });
    on('bump', (p, a) => { if (this.once('bump', 2)) this.send('bump', p.x, p.z, { k:Math.min(.9, .22+a*.09), who:'player', to:p, acc:true }); });
    on('weapon', o => { if (o.kind && this.once('weapon'+(o.p ? o.p.id : 'me'), 14)) this.send('weapon', o.x, o.z, { k:o.kind === 'gun' ? .95 : .4, r:o.kind === 'gun' ? 40 : 14, who:o.p || 'player', what:o.item }); });
    on('panic', o => { if (this.once('panic', 12)) this.send('panic', o.x, o.z, { k:.9 }); }); on('wasted', () => this.send('faint', g.player.pos.x, g.player.pos.z, { k:.95, r:30, who:'player' }));
    // a blow that the engine of deeds has already told must not be told again by the fight
    g.on('event', e => { if (/^(shove|trip|blow)$/.test(e.kind) && e.verb && e.who && e.to) this.just.set(this.pair(e.who, e.to), this.t+1.2); });
  }
  id(o) { return o === 'player' || o === this.g.player ? 0 : o?.id ?? -1; }
  pair(a, b) { return this.id(a)+'>'+this.id(b); }
  once(k, s) { if ((this.last[k] ?? -99) > this.t) return false; this.last[k] = this.t+s; return true; }
  send(kind, x, z, o) { const g = this.g; return g.emit('event', { kind, x, y:o.y ?? g.player.pos.y, z, k:.4, r:undefined, who:null, to:null, what:null, tags:'', by:null, verb:null, t:null, ok:true, n:1, old:true, ...o }); }
  /** blows, bites of cars, death */
  harm({ p, d, by, how, dead }) {
    const a = by === 'player' || by?.av || by?.type ? by : null, x = p === 'player' ? this.g.player.pos.x : p.x, z = p === 'player' ? this.g.player.pos.z : p.z; if (dead) { this.send('death', x, z, { k:1, who:a, to:p }); return; } if (how === 'car') { if (this.once('hit'+this.id(p), 6)) this.send('crash', x, z, { k:Math.min(1, .4+d*.012), r:30, who:a, to:p, acc:true }); return; } if (!a) return;
    const k = this.pair(a, p); if ((this.just.get(k) || 0) > this.t) return; this.just.set(k, this.t+4.5); this.just.set(this.pair(p, a), this.t+1.5); this.send('blow', x, z, { k:Math.min(1, .45+d*.02+(FIST.test(how) ? 0 : .3)), who:a, to:p });
  }
  /** both cars report the same crash within a moment: one happening */
  crash(c, e) { if (e.dv < 1.6 || c.now === undefined && !c.v) return; const Q = this.pile; if (Q && this.t-Q.t < .3 && dist2(Q.x, Q.z, e.x, e.z) < 64) { if (Q.c !== c && !Q.o) Q.o = c; Q.dv = Math.max(Q.dv, e.dv); return; } if (Q) this.piled(); this.pile = { c, o:null, x:e.x, z:e.z, dv:e.dv, t:this.t }; }
  piled() { const Q = this.pile; this.pile = null; if (!Q || !this.once('crash', 3) || !this.once(`crash ${Math.round(Q.x/12)} ${Math.round(Q.z/12)}`, 120)) return; // a car that is stuck at a post is news once
    const me = this.g.player.car; let a = Q.c, b = Q.o; if (b && (b === me || (b.v?.speed || 0) > (a.v?.speed || 0)) && a !== me) { a = Q.o; b = Q.c; } const who = c => !c ? null : c === me ? 'player' : c.ai ? c : null; this.send('crash', Q.x, Q.z, { k:Math.min(1, .3+Q.dv*.09), who:who(a), to:who(b), what:b ? 'car' : null, acc:true }); }
  smash(x, z, v) { if (!this.once('smash', 2.5)) return; let c = null, bd = 49; for (const o of this.g.cars.active) { const d = dist2(o.v?.x ?? o.x, o.v?.z ?? o.z, x, z); if (d < bd) { bd = d; c = o; } } this.send('broken', x, z, { k:.6, who:c ? c === this.g.player.car ? 'player' : c.ai ? c : null : null, acc:true }); }
  /** meant is who stands or drives right in front */
  horn(c) {
    const me = c === this.g.player.car, v = c.v; if (!v || !this.once(me ? 'hornme' : 'horn', me ? 3 : 16)) return; let b = null, bd = 15*15; const see = (o, x, z) => { const dx = x-v.x, dz = z-v.z, f = dx*v.fx+dz*v.fz, s = Math.abs(dx*v.fz-dz*v.fx), d = dx*dx+dz*dz; if (f > 0 && s < 2.6 && d < bd) { bd = d; b = o; } };
    for (const o of this.g.cars.active) if (o !== c && o.ai && o.v) see(o, o.v.x, o.v.z); for (const p of this.g.people.near) if (!p.inCar && p.alive) see(p, p.x, p.z); if (!me) see('player', this.g.player.pos.x, this.g.player.pos.z); if (me || b) this.send('horn', v.x, v.z, { k:me ? .5 : .4, who:me ? 'player' : c, to:b });
  }
  update(dt) {
    this.t += dt; if (this.pile && this.t-this.pile.t > .3) this.piled(); const S = this.g.sky, wet = S.rain > .3; if (wet !== this.wasRain) { this.wasRain = wet; if (wet) { const P = this.g.player.pos; this.send('rain', P.x, P.z, { k:.7 }); } } if (this.just.size > 60) for (const [k, t] of this.just) if (t < this.t) this.just.delete(k);
  }
}
