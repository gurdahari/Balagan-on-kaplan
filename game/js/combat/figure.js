// The player's own injuries: a small figure beside the map shows where it hurts, the picture swims, the ears are dull, and the key E offers what helps.
import { el } from '../ui/hud.js';
import { clamp, damp } from '../core/util.js';
import { CARE, WORDS, PART } from '../../data/injuries.js';
import { tr } from './status.js';
// seen from behind, like the player on the screen: left is left. [place, side, shape]
const SHAPES = [['head','','M30 3a8.4 9.6 0 1 1-.01 0z'], ['neck','','M27 21h6v5h-6z'], ['chest','','M18 27q12-4 24 0l1 9q-1 8-3 12H20q-2-4-3-12z'], ['belly','','M20 49h20l1 12q-11 5-22 0z'], ['arm','l','M16 28q-5 1-6 7l-1 12 6 1 3-13z'], ['arm','r','M44 28q5 1 6 7l1 12-6 1-3-13z'], ['fore','l','M9 49l6 1-1.5 15-5-.5z'], ['fore','r','M51 49l-6 1 1.5 15 5-.5z'], ['hand','l','M8 66l6 .5q0 6-3 7-4 0-3-7.500z'], ['hand','r','M52 66l-6 .5q0 6 3 7 4 0 3-7.500z'],
  ['thigh','l','M19 63l10 1.500-1 20-8 0z'], ['thigh','r','M41 63l-10 1.500 1 20 8 0z'], ['knee','l','M20 86h8l-.4 7H20.600z'], ['knee','r','M40 86h-8l.4 7h7z'], ['calf','l','M20.600 94.500h7l-1 17h-5z'], ['calf','r','M39.400 94.500h-7l1 17h5z'], ['foot','l','M21.500 113h5.200v5H18.500q0-3 3-5z'], ['foot','r','M38.500 113h-5.200v5h8.200q0-3-3-5z']];
export class Figure {
  constructor(I) { this.I = I; this.g = I.g; this.sick = 0; this.dull = 0; this.on = false; this.said = 0; }
  make() { const h = this.g.hud.root, b = this.box = el('bodyf', h), P = this.P = {}; b.innerHTML = `<svg viewBox="0 0 60 121">${SHAPES.map(([n, s, d]) => `<path data-p="${n+s}" d="${d}"/>`).join('')}</svg>`; for (const e of b.querySelectorAll('path')) P[e.dataset.p] = e; this.tx = el('bodyt', h); this.tx.dir = 'auto'; this.join(); }
  /** first-aid kit and the like as things one can do with E held */
  join() {
    const g = this.g, L = g.life, me = this; if (!L?.first) return; L.first.push({ acts() { const P = g.player, A = P.ail, out = []; if (!A || P.car) return out; const c = P.near; if (P.kits > 0 && me.helps(1)) out.push({ id:'i_kit', ...WORDS.kit, best:A.lvl > 1, do:() => me.dress(1, 'kits') }); else if (c && me.helps(1) && !c.kit && (c.mine || c.type === 'ambulance' || c.type === 'police')) out.push({ id:'i_car', ...WORDS.kitcar, best:true, do:() => { c.kit = true; me.dress(1); } }); if (A.need > 2 && !g.combat.rescue.busy?.(P)) out.push({ id:'i_101', ...WORDS.call, do:() => g.combat.rescue.forPlayer?.() }); return out; } });
  }
  /** is there anything this level of help could still do */
  helps(by) { for (const e of this.g.player.inj || []) if (!(e.care >= by) && e.r.care.some(c => CARE[c].by <= by)) return true; return false; }
  /** kneels down and dresses what can be dressed */
  dress(by, from) { const P = this.g.player; if (this.busy) return; if (from) P[from]--; this.busy = true; P.hero.an.play('bandage', { fade:.25, rate:1.2, next:'loco' }); this.g.combat.play('cloth', P, .5); this.g.after(2.6, () => { this.busy = false; if (P.hero.an.mode === 'clip' && P.hero.an.clip.name === 'bandage') P.hero.an.loco(.3); const L = this.I.treat(P, by); if (L.length) this.say(tr(WORDS.done, { n:L.map(c => tr(CARE[c])).join(', ') })); if (P.ail?.need > 2) this.g.after(3, () => this.say(tr(WORDS.hospital))); }); }
  say(s, t = 5.5) { if (!this.tx) this.make(); this.tx.textContent = s; this.tx.classList.add('on'); this.said = t; }
  flash(e) { this.say(tr(e.r)); if (e.r.sway || e.r.blur) this.jolt = 1; }
  better(e) { this.say(tr(WORDS.better, { n:tr(e.r) }), 3.5); }
  paint() { const L = this.g.player.inj || [], S = {}; for (const e of L) { const k = PART[e.part].f, n = /head|neck|chest|belly/.test(k) ? k : k+e.side, v = e.care ? e.ok || e.r.lvl < 3 ? 5 : e.r.lvl : e.r.lvl; if (!S[n] || (v < 5 && (S[n] === 5 || v > S[n]))) S[n] = v; } for (const n in this.P) { const v = S[n] || 0, e = this.P[n]; if (e.v !== v) { e.v = v; e.setAttribute('class', v ? 'l'+v : ''); } } }
  update(dt) {
    const g = this.g, P = g.player, A = P.ail, on = !!A && !g.missions?.scene; if (!g.hud?.root) return; if (on && !this.box) this.make(); if (on !== this.on) { this.on = on; this.box?.classList.toggle('on', on); } if (on && (this.pt = (this.pt || 0)-dt) <= 0) { this.pt = .3; this.paint(); }
    if (this.said > 0 && (this.said -= dt) <= 0) this.tx.classList.remove('on'); this.sick = damp(this.sick, A ? A.blur : 0, 1.2, dt); const d = A ? A.deaf : 0; if (d > .1 && d > this.dull+.05 && g.sound?.ctx) g.sound.ears?.(d); this.dull = d; if (A?.cough && (this.ct = (this.ct || 2)-dt) <= 0) { this.ct = 2.5+Math.random()*4; g.combat.voice('cough', g.combat.me, .5); }
  }
  /** after the camera has been placed: the horizon sways when the head was hit */
  swim(cam, dt) { const k = this.sick; if (k < .02) return; const t = this.st = (this.st || 0)+dt; cam.rotateZ(Math.sin(t*.9)*.045*k); cam.rotateY(Math.sin(t*.63+1)*.022*k); cam.fov += Math.sin(t*1.35)*2.4*k; cam.updateProjectionMatrix(); this.back = Math.sin(t*1.35)*2.4*k; }
}
