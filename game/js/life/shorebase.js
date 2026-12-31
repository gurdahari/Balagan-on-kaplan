// What the files of the beach people share: the frame of the strip, and one group of people (js/life/shore.js).
import { clamp } from '../core/util.js';
import { EDGE, uv2map } from '../../data/beach.js';
export const LV = -20;                                          // the surface of the sea
/** metres inland, metres north -> x, z of the world */
export const place = (u, v) => { const [x, y] = uv2map(u, v); return [x, -y]; };
/** the way people look who look at the sea */
export const sea = Math.atan2(-.95186, -.30650);
/** metres inland where the sand ends */
export const edge = v => { if (v > EDGE.at(-1)[0]) return 95; let i = 1; while (i < EDGE.length-1 && EDGE[i][0] < v) i++; const a = EDGE[i-1], b = EDGE[i], t = clamp((v-a[0])/(b[0]-a[0])); return a[1]+(b[1]-a[1])*t; };
const R = Math.random;
export class Group {
  constructor(S, d) { this.S = S; this.g = S.g; this.d = d; this.m = []; this.t = 0; this.x = d.x; this.z = d.z; this.calm = 0; this.over = false; }
  /** somebody new: k = place in the group */
  man(x, z, yaw, o) { const p = this.S.man(this.d.cast || this.d.kind, x, z, yaw, o); if (!p) return null; p.sh.g = this; p.sh.i = this.m.length; this.m.push(p); return p; }
  update() {} step() {} left() {}
  /** says a line now and then, only near the player */
  say(p, kind, chance = 1, to) { const L = this.g.life; if (!p || p.gone || p.d2 > 26*26 || R() > chance || (this.S.said || 0) > this.S.time) return 0; const s = L?.say(p, kind, 0, to) || 0; if (s) this.S.said = this.S.time+s+1.5; return s; }
  /** the player ran into one of them */
  bumped(p) { if (this.calm > this.S.time) return; this.calm = this.S.time+7; this.say(p, 'sea_bump', .8, 'player'); }
  /** one of them was struck: everything stops, they look at him; when it was the player they have had enough of him */
  hurt(p, by) { const S = this.S; if (this.over || this.halt) return; this.halt = S.time+(by === 'player' ? 4 : 8)+R()*2; this.stop = by === 'player'; this.at = [p.x, p.z]; for (const q of this.m) if (q !== p && !q.fixed && q.state === 'post' && !/^(lie|sit)/.test(q.pose || '')) { q.v = 0; q.act(R() < .6 ? 'idle_look_around' : 'idle_neutral_1', { fade:.25, at:R()*2 }); } }
  /** the fright is over: they go on, or not. While the one who did it stands there nobody goes on */
  resume() { const S = this.S, P = this.g.player.pos; if (this.stop && !this.quits && Math.hypot(P.x-this.x, P.z-this.z) < 28 && (this.k9 = (this.k9 || 0)+1) < 4) { this.halt = S.time+4; return; } this.halt = 0; if (this.quits || this.k9 > 3 || this.m.length < (this.least ?? 2)) { this.end(); return; } this.k9 = 0; this.stop = false; this.on?.(); }
  /** somebody was hit, ran away or is gone */
  lost(p) { const i = this.m.indexOf(p); if (i >= 0) this.m.splice(i, 1); this.left(p, i); if (this.m.length < (this.least ?? 2)) this.end(); }
  /** their time is over: everybody goes home on foot */
  end() { if (this.over) return; if (this.halt > this.S.time) { this.quits = true; return; } this.over = true; this.done?.(); if (this.S.afraid(this.x, this.z)) this.S.spread(this); for (const p of [...this.m]) this.S.home(p); this.m.length = 0; }
  /** out of sight: gone without a word */
  drop() { this.over = true; this.done?.(); for (const p of this.m) if (!p.gone) this.S.lose(p, true); this.m.length = 0; }
}
