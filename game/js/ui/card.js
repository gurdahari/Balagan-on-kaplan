// A sheet of paper on the screen: a menu, a bill, or a short question with numbered answers. Keys, mouse wheel, gamepad and finger all work.
import { el } from './hud.js';
import { lang } from '../core/i18n.js';
export class Card {
  constructor(g) { this.g = g; this.root = el('card', document.getElementById('hud')); this.on = null; }
  /** o: { cls:'menu'|'bill'|'pick', title, sub, note, i, list:[{ t, s, r, head, n, dim, f(o), add(o, +-1) }], close(), side } - `pick` leaves the mouse with the camera, the others free it. The same card may be opened again to redraw it */
  open(o) { const I = this.g.input, was = this.on; this.on = o; if (o.i === undefined) o.i = this.step(o, -1, 1); if (o.cls !== 'pick' && !I.free) { I.free = this.mine = true; I.wantLock = false; I.unlock(); } this.draw(); if (!was) this.g.sound.play(o.cls === 'pick' ? 'ui_click' : 'cloth_1', { vol:.35 }); return o; }
  close(quiet) { const o = this.on; if (!o) return; this.on = null; this.root.className = 'card'; const I = this.g.input; if (this.mine) { this.mine = false; I.free = false; I.wantLock = true; if (this.g.state === 'play') I.lock(); } if (!quiet) this.g.sound.play('ui_back', { vol:.3 }); }
  /** next line one can stand on */
  step(o, i, d) { const n = o.list.length; for (let k = 1; k <= n; k++) { const j = (i+d*k+n*k)%n; if (!o.list[j].head) return j; } return 0; }
  draw() {
    const o = this.on, r = this.root, rtl = lang() !== 'en'; if (!o) return; const at = this.L?.scrollTop || 0; r.innerHTML = ''; r.className = 'card on '+o.cls+(o.side ? ' '+o.side : ''); r.dir = rtl ? 'rtl' : 'ltr'; const h = el('ch', r); el('', h, 'h3').textContent = o.title; if (o.sub) el('', h, 'p').textContent = o.sub; const L = this.L = el('cl', r); let k = 0;
    o.list.forEach((q, i) => { if (q.head) { const e = el(q.r === undefined ? 'hd' : 'flat'+(q.sum ? ' sum' : ''), L); if (q.r === undefined) { e.textContent = q.t; return; } el('', e, 'span').textContent = q.t; const p = el('r', e); p.dir = 'ltr'; p.textContent = q.r; return; } const e = el('row'+(i === o.i ? ' on' : '')+(q.dim ? ' dim' : '')+(q.big ? ' buy' : '')+(q.n ? ' has' : ''), L); e.dataset.i = i; k++; if (o.cls === 'pick') { const b = el('', e, 'b'); b.textContent = k; if (k < 10) e.dataset.k = k; } const m = el('m', e); el('', m, 'span').textContent = q.t; if (q.s) el('', m, 'small').textContent = q.s; if (q.n) el('n', e).textContent = '× '+q.n; if (q.r !== undefined) { const p = el('r', e); p.dir = 'ltr'; p.textContent = q.r; } if (q.add && q.n) { const x = el('less', e, 'button'); x.type = 'button'; x.textContent = '−'; x.onclick = v => { v.stopPropagation(); o.i = i; q.add(o, -1); }; } e.onclick = () => { if (this.g.touch?.on && o.cls === 'pick') return; o.i = i; this.pick(q); }; });
    if (o.note) el('cf', r).textContent = o.note; L.scrollTop = at; L.querySelector('.row.on')?.scrollIntoView?.({ block:'nearest' });
  }
  pick(q) { if (!q || q.dim) { this.g.sound.play('ui_back', { vol:.25 }); return; } this.g.sound.play('ui_confirm', { vol:.3 }); if (q.add) q.add(this.on, 1); else q.f?.(this.on); }
  /** every frame while a card lies there; eats the keys it understands */
  input(I) {
    const o = this.on; if (!o) return false; const H = I.ph || {}, side = o.cls !== 'pick'; let d = 0; if (I.key('ArrowDown') || side && I.key('KeyS') || H.cam || I.wheel > 0) d = 1; else if (I.key('ArrowUp') || side && I.key('KeyW') || H.phone || I.wheel < 0) d = -1; const q = o.list[o.i];
    if (o.cls === 'pick') { let k = 0; for (const [i, r] of o.list.entries()) if (!r.head) { k++; if (I.key('Digit'+k) || I.key('Numpad'+k)) { o.i = i; this.eat(I); this.pick(r); return true; } } }
    if (d) { o.i = this.step(o, o.i, d); this.g.sound.play('ui_click', { vol:.2 }); this.mark(); } else if (I.key('Enter') || I.key('KeyE') || H.jump || H.use) { this.eat(I); this.pick(q); return true; }
    else if (q?.add && (I.key('ArrowLeft') || I.key('ArrowRight') || I.key('KeyA') || I.key('KeyD') || H.radio || H.lights || I.key('Backspace'))) { const plus = I.key('ArrowRight') || I.key('KeyD') || H.lights; q.add(o, (lang() !== 'en' ? !plus : plus) && !I.key('Backspace') ? 1 : -1); } else if (I.key('Backspace') || I.key('KeyQ') || H.kick) { this.eat(I); this.shut(); return true; }
    this.eat(I); return true;
  }
  /** Escape or back */
  shut() { const o = this.on; if (!o) return false; this.close(); o.close?.(); return true; }
  mark() { const o = this.on; for (const e of this.L.children) if (e.dataset.i !== undefined) { const on = +e.dataset.i === o.i; e.classList.toggle('on', on); if (on) e.scrollIntoView?.({ block:'nearest' }); } }
  eat(I) { for (const k of ['ArrowDown','ArrowUp','ArrowLeft','ArrowRight','Enter','Backspace','KeyE','KeyF','KeyQ',...(this.on && this.on.cls !== 'pick' ? ['KeyW','KeyA','KeyS','KeyD','Space'] : [])]) { I.hit.delete(k); if (this.on?.cls !== 'pick') I.down.delete(k); } for (let i = 0; i < 10; i++) I.hit.delete('Digit'+i); I.wheel = 0; if (I.ph) for (const k of ['phone','cam','radio','lights','jump','talk','use','enter','kick']) I.ph[k] = 0; }
}
