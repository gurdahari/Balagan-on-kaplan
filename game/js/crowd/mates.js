// Who came together looks for each other after a fright. flow.js lets a company run as one and tears somebody off now and then (events 'lostmate' and 'foundmate'); close to the player that gets words, a telephone and
// a hug here, at the rally and at small gatherings alike.
import { dist2 } from '../core/util.js';
export class Mates {
  constructor(g) { this.g = g; this.t = 0; this.n = 0; this.now = null; g.on('lostmate', e => this.lost(e)); g.on('foundmate', e => this.found(e)); }
  near(e, r) { const g = this.g, p = g.player.pos; return g.started && g.time > this.t && dist2(e.x, e.z, p.x, p.z) < r*r; }
  person(C, a) { return C.up[a] ? C.full.find(p => p.crowd === a) : C.full.length < C.cap+2 ? C.raise(a) : null; }
  /** a written line of a kind; to = whom it is said to. Returns the seconds it takes */
  say(p, kind, to) { const g = this.g, K = g.scape?.talk, l = K?.L.pick([kind], p, K.ctx(p, to), K.V); if (!l) return 0; const s = K.L.words(l, p, to?.sex || 'm'), d = 1.3+s.length*.066; p.say = g.people.time+d+.8; g.bubbles?.say(p, s, d*1000+500); g.scape.say(p, s, { id:l[0], shout:!!l[3]?.shout }); return d; }
  /** alone in the middle of the street: calls a name or phones */
  lost(e) { if (!this.near(e, 17)) return; const p = this.person(e.c, e.a), T = this.g.people.time; if (!p || p.busy > T || p.say > T) return; this.t = this.g.time+2.6; p.kept = T+30; this.say(p, 'p_lostmate'); if (this.n++%2) p.gesture?.('phone_talk', { mask:'upper', fade:.25 }); }
  /** and back: one says it, the other one answers, and they hold on to each other */
  found(e) {
    if (this.now || !this.near(e, 24)) return; const g = this.g, C = e.c, p = this.person(C, e.a), q = this.person(C, e.b), T = g.people.time; if (!p || !q || p.busy > T || q.busy > T) return; const d = this.say(p, 'p_found', q), dx = q.x-p.x, dz = q.z-p.z, l = Math.hypot(dx, dz) || 1, x = (p.x+q.x)/2, z = (p.z+q.z)/2; this.t = g.time+9; p.yaw = Math.atan2(dx, dz); q.yaw = p.yaw+Math.PI; for (const u of [p, q]) { u.kept = T+14; u.busy = T+6.4; }
    this.now = { p, q, t:0, d, X:[x-dx/l*.29, z-dz/l*.29, x+dx/l*.29, z+dz/l*.29], hug:l < 2.6 }; if (this.now.hug) { p.act('hug_long', { fade:.35 }); q.act('hug_long', { fade:.45 }); } else q.act('wave_1', { fade:.2 }); g.life?.event('reunion', x, z, { k:.2, r:9, who:p, to:q, tags:'warm' });
  }
  update(dt) {
    const w = this.now; if (!w || !(dt > 0)) return; const { p, q, X } = w, was = w.t; w.t += dt; if (p.gone || q.gone || p.rag || q.rag || w.t > 6) { for (const u of [p, q]) if (!u.gone) { u.busy = 0; u.mv = -1; } this.now = null; return; }
    if (w.hug && w.t < 3.4) { const k = Math.min(1, dt*5); p.x += (X[0]-p.x)*k; p.z += (X[1]-p.z)*k; q.x += (X[2]-q.x)*k; q.z += (X[3]-q.z)*k; } if (was < 3.4 && w.t >= 3.4) { p.act('listen', { fade:.4 }); q.act('talk_sure', { fade:.4 }); } if (was < w.d && w.t >= w.d) this.say(q, 'p_found_yes', p);
  }
}
