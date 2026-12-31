// What a mission writes on the screen: bars and counters on the right, answers to choose from, black bars of a scene, view-finder, result.
import { el } from '../ui/hud.js';
import { t } from '../core/i18n.js';
import { clamp } from '../core/util.js';
export const clock = s => { s = Math.max(0, Math.ceil(s)); return Math.floor(s/60)+':'+String(s%60).padStart(2, '0'); };
export class Panel {
  constructor(ms) {
    this.ms = ms; const h = this.hud = document.getElementById('hud'), r = this.root = el('mi', h); this.list = el('mstats', r); this.S = new Map(); this.pick = el('mpick', r); this.pick.dir = 'auto'; this.lb = el('mbars', r); el('', this.lb, 'i'); el('', this.lb, 'i'); this.skip = el('mskip', r, 'button'); this.skip.type = 'button'; this.skip.onclick = () => ms.g.input.tap('KeyN');
    this.vf = el('mframe', r); this.vf.innerHTML = '<i></i><i></i><i></i><i></i>'; this.vfT = el('t', this.vf); this.vfZ = el('z', this.vf); this.vfS = el('s', this.vf, 'button'); this.vfS.type = 'button'; this.vfS.onclick = () => ms.camera.shoot(); this.vfX = el('x', this.vf, 'button'); this.vfX.type = 'button'; this.vfX.onclick = () => ms.camera.close(); for (const [n, k] of [['in', 1], ['out', -1]]) { const b = el('zb '+n, this.vf, 'button'); b.type = 'button'; b.textContent = k > 0 ? '+' : '−'; b.onclick = () => ms.camera.zoomBy(k); }
    this.fl = el('mflash', r); this.res = el('mres', r); this.res.dir = 'auto'; this.big = el('mbeat', r);
  }
  // ---- lines on the right: a number, a time or a bar
  stat(key, o) { let q = this.S.get(key); if (!q) { const e = el('ms', this.list); e.dir = 'auto'; q = { e, l:el('l', e, 'span'), v:el('v', e, 'b'), b:el('b', e), i:null, s:{} }; q.i = el('', q.b, 'i'); this.S.set(key, q); } const w = (k, v, f) => { if (q.s[k] !== v) { q.s[k] = v; f(v); } }; w('l', t(o.label), v => q.l.textContent = v); w('t', o.text ?? '', v => { q.v.textContent = v; q.v.dir = 'ltr'; }); w('b', o.v === undefined ? -1 : Math.round(clamp(o.v)*100), v => { q.b.style.display = v < 0 ? 'none' : ''; q.i.style.width = v+'%'; }); w('c', o.col || '', v => q.i.style.background = q.i.style.color = v); w('w', !!o.warn, v => q.e.classList.toggle('warn', v)); w('m', !!o.mid, v => q.e.classList.toggle('mid', v)); }
  unstat(key) { const q = this.S.get(key); if (q) { q.e.remove(); this.S.delete(key); } }
  wipe() { for (const k of [...this.S.keys()]) this.unstat(k); }
  // ---- choosing an answer
  /** lights up one answer of the open list as a help */
  light(i) { const P = this.P; if (!P || P.hot === i) return; P.hot = i; this.pick.querySelectorAll('button')[i]?.classList.add('hot'); }
  /** list of texts; f gets the number; o.hot = number of the answer that is lit up as a help */
  choose(list, f, head, o = {}) { this.shut(); this.P = { n:list.length, i:0, f, t:o.time || 0, T:o.time || 0, free:o.free, open:performance.now() }; this.pick.className = 'mpick'+(o.free ? ' free' : '')+(o.cls ? ' '+o.cls : ''); const at = o.free && !this.ms.g.touch?.on ? this.list : this.root; /* below the meters and a message, however many there are */ if (this.pick.parentNode !== at) at.append(this.pick); if (head) el('h', this.pick).textContent = head; if (o.sub) el('d', this.pick).textContent = o.sub; list.forEach((x, i) => { const b = el(i ? '' : 'on', this.pick, 'button'); if (o.hot === i) b.classList.add('hot'); if (o.used?.[i]) b.classList.add('used'); b.type = 'button'; b.dir = 'auto'; el('', b, 'b').textContent = i+1; el('', b, 'span').textContent = x; b.onclick = () => this.take(i); }); if (o.time) this.P.bar = el('', el('bar', this.pick), 'i'); this.pick.classList.add('on'); }
  take(i) { const P = this.P; if (!P || i >= P.n) return; this.ms.g.sound.play('ui_confirm', { vol:.5 }); this.shut(); P.f(i); }
  shut() { this.P = null; this.pick.classList.remove('on'); this.pick.innerHTML = ''; }
  mark() { const B = this.pick.querySelectorAll('button'); B.forEach((b, i) => b.classList.toggle('on', i === this.P.i)); }
  /** keys while answers are shown; true = something is open. free: the player keeps driving, only the digits (pad: cross left/right and up/down) belong to the answers; f(-1) when the time is over */
  input(I, dt) {
    const P = this.P; if (!P) return false; if (P.T) { P.t -= dt; P.bar.style.width = Math.max(0, P.t/P.T*100)+'%'; if (P.t <= 0) { if (P.free) { this.shut(); P.f(-1); } else this.take(P.i); return true; } } for (let i = 0; i < P.n; i++) if (I.key('Digit'+(i+1)) || I.key('Numpad'+(i+1))) { this.take(i); return true; } if (P.free) { const d = (I.ph?.cam ? 1 : 0)-(I.ph?.phone ? 1 : 0); if (d) { P.i = (P.i+d+P.n)%P.n; this.mark(); } if (I.ph?.lights || I.ph?.radio) this.take(P.i); if (I.ph) I.ph.cam = I.ph.phone = I.ph.lights = I.ph.radio = 0; return true; } if (performance.now()-P.open < 260) return true;
    const d = (I.key('ArrowDown') || I.key('KeyS') || I.ph?.cam || I.wheel > 0 ? 1 : 0)-(I.key('ArrowUp') || I.key('KeyW') || I.ph?.phone || I.wheel < 0 ? 1 : 0); if (d) { P.i = (P.i+d+P.n)%P.n; this.mark(); this.ms.g.sound.play('ui_click', { vol:.35 }); } if (I.key('Enter') || I.key('KeyE') || I.key('Space') || I.ph?.jump || I.ph?.use || I.mbHit[0] && I.locked) this.take(P.i); return true;
  }
  // ---- scenes
  bars(on, skip) { this.lb.classList.toggle('on', !!on); this.hud.classList.toggle('scene', !!on); this.skip.classList.toggle('on', !!(on && skip)); if (skip) this.skip.textContent = this.ms.g.touch?.on ? t('m_skip').replace(/^\w+: */, '') : t('m_skip'); }
  // ---- camera of the press photographer
  frame(on, text, zoom) { this.vf.classList.toggle('on', !!on); this.hud.classList.toggle('photo', !!on); if (!on) return; if (this.vt !== text) { this.vt = text; this.vfT.textContent = text || ''; } const z = '×'+zoom.toFixed(1); if (this.vz !== z) { this.vz = z; this.vfZ.textContent = z; } this.vfS.textContent = t('m_shoot'); this.vfX.textContent = t('back'); }
  good(v) { this.vf.classList.toggle('good', !!v); }
  flash() { this.fl.classList.remove('go'); void this.fl.offsetWidth; this.fl.classList.add('go'); }
  // ---- the end
  /** o: { ok, title, sub, rows:[[label,value]], medals:[[text,ok]] } */
  result(o) { const r = this.res; r.innerHTML = ''; el('a '+(o.ok ? 'ok' : 'no'), r).textContent = t(o.title); if (o.sub) el('b', r).textContent = t(o.sub); const T = el('rows', r); for (const [a, b] of o.rows || []) { const l = el('', T); el('', l, 'span').textContent = t(a); el('', l, 'b').textContent = b; l.lastChild.dir = 'ltr'; } for (const [a, ok] of o.medals || []) { const l = el('md '+(ok ? 'yes' : ''), T); el('', l, 'i').textContent = ok ? '★' : '☆'; el('', l, 'span').textContent = t(a); } r.classList.add('on'); this.resT = this.ms.g.time+(o.ms || 9); }
  over() { this.res.classList.remove('on'); this.resT = 0; }
  // ---- rhythm: marks run along a line and have to be hit in the ring
  beat(L, info) { const b = this.big; if (!L) { b.classList.remove('on'); return; } if (!b.classList.contains('on')) { b.classList.add('on'); b.innerHTML = ''; el('ring', b); this.dots = []; this.bt = el('t', b); } while (this.dots.length < L.length) this.dots.push(el('dot', b)); this.dots.forEach((d, i) => { const q = L[i]; d.style.display = q ? '' : 'none'; if (q) { d.style.left = (50+q.x*50)+'%'; const c = 'dot k'+q.k+(q.hit ? ' hit' : q.miss ? ' miss' : ''); if (d.className !== c) { d.className = c; d.textContent = q.k; } } }); if (this.btv !== info) this.bt.textContent = this.btv = info; }
}
