// What the fight shows on the glass: health under the small map, where a blow came from, a dark red rim when it hurts.
import { lang } from '../core/i18n.js';
import { el } from '../ui/hud.js';
import { icon } from './wheel.js';
import { clamp, damp, wrap } from '../core/util.js';
import { hostile } from './aim.js';
import { FOCUS } from '../../data/weapons.js';
/** text in the language of the player, {x} filled in */
export const tr = (o, v = {}) => o[lang() === 'en' ? 'en' : 'he'].replace(/\{(\w+)\}/g, (m, k) => v[k] ?? m);
export class Status {
  constructor(g) { this.g = g; this.pain = 0; this.dirs = []; this.old = {}; g.on('hurt', (d, o) => this.hit(d, o)); }
  make() { const h = this.g.hud.root; this.bar = el('hpb', h); this.hp = el('', this.bar, 'i'); this.st = el('', this.bar, 'u'); this.foc = el('focb', h); this.fi = el('', this.foc, 'i'); this.red = el('ouch', h); for (let i = 0; i < 4; i++) this.dirs.push({ e:el('hdir', h), t:0, a:0, k:1 }); this.box = el('armb', this.g.hud.top || h.querySelector('.top') || h); this.pic = el('', this.box, 'i'); this.num = el('', this.box, 'b'); this.sub = el('', this.box, 'u'); this.cross = h.querySelector('.cross'); for (let i = 0; i < 4 && this.cross; i++) el('', this.cross, 'u').style.setProperty('--r', i*90+'deg'); this.bars = h.querySelector('.heat'); this.arm(); }
  /** what is in the hand, how many of it, how much is loaded */
  arm() { if (!this.box) return; const w = this.g.combat.arms.cur, u = w && icon(this.g.things, w.n, w.tint); this.box.classList.toggle('on', !!w); if (!w) return; this.pic.style.backgroundImage = u ? `url(${u})` : ''; this.num.textContent = w.D.gun ? w.mag : w.q > 1 ? '×'+w.q : ''; this.sub.textContent = w.D.free ? '∞' : w.D.gun ? w.am : ''; }
  hit(d, o) { this.pain = Math.min(1, this.pain+.25+d*.022); const b = o?.by; this.from(b?.v || b, 1); }
  /** an arc on the glass shows where it comes from: k = 1 a hit, .5 a bullet that flew past, .3 somebody takes aim */
  from(q, k) { const D = this.dirs; if (!D.length || !q || q.x === undefined) return; const P = this.g.player.pos, a = Math.atan2(q.x-P.x, q.z-P.z), e = D.find(o => o.t > 0 && Math.abs(wrap(o.a-a)) < .5) || D.reduce((m, o) => o.t < m.t ? o : m, D[0]); if (e.t > .3 && e.k > k) { e.a = a; return; } e.a = a; e.t = k < 1 ? .8 : 1.1; if (e.k !== k) { e.k = k; e.e.classList.toggle('past', k < 1); } }
  /** writes a style value only when it has changed */
  css(e, k, p, v) { if (this.old[k] !== v) { this.old[k] = v; e.style[p] = v; } }
  /** four ticks as far apart as the next bullet may fly, red on whoever attacks, a small x when somebody is hit */
  sight(P, G, w) {
    const O = this.old, L = this.cross.classList, gun = !!w?.D.gun; if (O.gun !== gun) L.toggle('gun', O.gun = gun); if (!gun) return; const s = Math.round(Math.tan(G.spread(P.f, w))/Math.tan(this.g.R.cam.fov*Math.PI/360)*(globalThis.innerHeight || 720)/2), foe = !!G.T?.V && hostile(G.T.V.o, P.f), got = G.hitT > 0, dead = got && !!G.kill, no = !!this.g.combat.cover.now?.w?.no; if (O.dead !== dead) L.toggle('dead', O.dead = dead); if (O.no !== no) L.toggle('no', O.no = no); if (O.s !== s) this.cross.style.setProperty('--s', (O.s = s)+'px'); if (O.foe !== foe) L.toggle('foe', O.foe = foe); if (O.got !== got) L.toggle('got', O.got = got);
  }
  update(dt) {
    const g = this.g, P = g.player; if (!g.hud) return; if (!this.bar) this.make(); const h = clamp(P.health/100), low = h < .3 && P.alive; this.css(this.hp, 'hp', 'transform', `scaleX(${h.toFixed(3)})`); if (this.lo !== low) { this.lo = low; this.bar.classList.toggle('low', low); } const s = P.f.stam; this.css(this.st, 'st', 'transform', `scaleX(${s.toFixed(2)})`); this.css(this.st, 'so', 'opacity', P.f.guard || s < .98 && P.f.tense > 0 ? '1' : '0');
    const aim = !!P.aiming; if (this.aim !== aim && this.cross) { this.aim = aim; this.cross.classList.toggle('on', aim); }
    if (this.cross) this.sight(P, g.combat.guns, aim ? g.combat.arms.cur : null);
    { const F = g.combat.focus, on = !!g.combat.arms.cur?.D.gun && P.alive && !P.car; this.css(this.foc, 'fo', 'opacity', on ? F.on ? '1' : F.left >= FOCUS.from ? '.85' : '.4' : '0'); if (on) this.css(this.fi, 'fi', 'transform', `scaleX(${clamp(F.left/FOCUS.max).toFixed(2)})`); if (this.slow !== F.on) { this.slow = F.on; this.foc.classList.toggle('on', F.on); g.hud.root.classList.toggle('slowmo', F.on); } } const look = !!g.heat.search; if (this.look !== look && this.bars) { this.look = look; this.bars.classList.toggle('look', look); }
    this.pain = damp(this.pain, 0, 2.1, dt); this.css(this.red, 'red', 'opacity', Math.min(1, this.pain+(low ? .22+.12*Math.sin(g.time*4.4) : 0)).toFixed(2)); for (let i = 0; i < 4; i++) { const e = this.dirs[i]; if (e.t > 0) { e.t -= dt; e.on = true; e.e.style.opacity = clamp(e.t*1.6).toFixed(2); e.e.style.transform = `rotate(${(wrap(g.rig.yaw-e.a)).toFixed(3)}rad)`; } else if (e.on) { e.on = false; e.e.style.opacity = 0; } }
  }
}
