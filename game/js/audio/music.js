// Music that belongs to nobody in the street: the home screen, unease, the chase, and short signals. Changes happen on a bar line.
import { clamp } from '../core/util.js';
/** chase: two layers of the same length that start together, the second comes in with the heat */
const SET = { menu:[['music_menu', 1]], tension:[['music_tension', .8]], chase:[['music_chase_1', .8], ['music_chase_2', .8]] }, BAR = { menu:2, tension:2, chase:1.6 };
export class Score {
  constructor(g) { this.g = g; this.A = g.sound; this.now = null; this.k = 0; this.L = []; this.hold = 0; g.on('panic', () => { this.edge = g.time+25; }); }
  /** how much the police want the player, 0..5 */
  heat() { return Math.ceil(this.g.heat?.level || 0); }
  /** what should be heard now */
  wish() { const g = this.g; if (g.state === 'home' || g.state === 'pause' && this.home) return 'menu'; if (g.state === 'load') return this.now; if (g.missions?.mus) return null; const n = this.heat(), radio = g.player.car && g.scape.radio.d && !g.scape.radio.out; if (radio) return null; if (n >= 2) return 'chase'; if (n === 1 || (this.edge || 0) > g.time) return 'tension'; return null; }
  update() {
    const A = this.A; if (!A.ready || A.asleep) return; const w = this.wish(), c = A.ctx.currentTime; if (w !== this.now && !this.next) { const B = BAR[this.now], t = B && this.L.length ? B-((c-this.t0)%B) : 0; this.next = { w, t:c+t }; for (const [n] of SET[w] || []) A.get(n); }
    if (this.next && c >= this.next.t-.05) { const { t } = this.next, n = this.wish(); this.next = null; const was = this.now; for (const q of this.L) q.h.stop(n ? .5 : was === 'chase' ? 3 : 1.8); this.L = []; this.now = n; if (n) { this.t0 = Math.max(c, t); this.L = SET[n].map(([name, v], i) => ({ v, h:A.loop(name, { vol:i ? 0 : v, bus:'music', sync:this.t0, fade:n === 'chase' ? .05 : .6 }) })); } }
    if (this.now === 'chase' && this.L[1]) { const n = this.heat() || 2, v = this.L[1].v*clamp((n-1.6)/1.6); if (Math.abs(v-this.L[1].h.v) > .01) this.L[1].h.vol(v, .9); }
  }
  /** short signals: done, failed */
  sting(ok) { this.A.event(ok ? 'ui.success' : 'ui.fail'); }
  stop() { for (const q of this.L) q.h.stop(.3); this.L = []; this.now = null; this.next = null; }
}
