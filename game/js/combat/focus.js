// Focus: a small meter that good hits and near misses fill. One key slows the world to a third for some seconds, the hero stays quick. Numbers in data/weapons.js (FOCUS).
import { clamp, damp } from '../core/util.js';
import { FOCUS as F } from '../../data/weapons.js';
export class Focus {
  constructor(C) { this.C = C; this.g = C.g; this.left = F.first; this.on = false; this.k = 1; this.used = 0; }
  /** what happened: 'hit' | 'out' | 'near' */
  add(what) { this.left = Math.min(F.max, this.left+(F[what] || 0)); }
  /** is it worth anything right now? */
  get ready() { const C = this.C, P = this.g.player; return this.left >= F.from && !!C.arms.cur?.D.gun && !C.arms.cur.D.look && P.alive && !P.car; }
  /** once a frame with real seconds, before anything moves. Returns the speed of the world; player.quick = how much quicker the hero is than the world */
  pace(dt) {
    const g = this.g, I = g.input, P = g.player, C = this.C, act = P.aiming || C.cover.now || C.me.mv?.q; if (I.press('focus') && (this.on || act && this.ready)) { this.on = !this.on; I.eat('focus', 'enter'); if (this.on) { this.used++; C.play('swing.heavy', C.me, .5); g.rig.punch = 3; } } if (this.on && ((this.left -= dt) <= 0 || !P.alive || P.car || P.hero.rag || !C.arms.cur?.D.gun)) { this.on = false; this.left = Math.max(0, this.left); }
    if (!this.on && this.k > .995) { P.quick = this.k = 1; return 1; } this.k = damp(this.k, this.on ? F.world : 1, 13, dt); const u = clamp((1-this.k)/(1-F.world)); P.quick = (1+(F.me-1)*u)/this.k; return this.k;
  }
}
