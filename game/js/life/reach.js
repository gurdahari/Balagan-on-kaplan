// The hands of the player: E tapped = the most sensible thing to do, E held = a wheel with everything that is possible, and questions with several answers.
import { el } from '../ui/hud.js';
import { t as word, store } from '../core/i18n.js';
import { say2 } from './engine.js';
import { UI, CATS, REPLIES, NEXT } from '../../data/life.js';
const HOLD = .28, OF = {}; for (const c in CATS) for (const id of CATS[c][2].split(' ')) OF[id] = c;
/** targets that announce themselves while one walks past; the rest shows up when one stands still */
const LOUD = /person|animal|spot|thing/;
export class Reach {
  constructor(L) {
    this.L = L; this.g = L.g; this.due = 0; this.best = null; this.k = null; this.w = null; this.q = null; this.said = null; this.known = store.get('wheel', 0); this.stood = 0; const I = this.g.input, me = this;
    this.I2 = Object.create(I, { press:{ value:a => a === 'use' ? me.tapped : I.press(a) } }); this.root = el('lw', document.getElementById('hud')); this.root.dir = 'auto'; this.box = el('lask', document.getElementById('hud')); this.box.dir = 'auto';
  }
  text(k) { return say2(UI[k]); }
  // ------------------------------------------------------------------ what is in front
  update(dt) {
    const L = this.L, P = this.g.player; this.stood = P.speed > .5 ? 0 : this.stood+dt; if (this.said && this.said.t < L.time) this.said = null; if (this.q) this.asked(dt); if ((this.due -= dt) > 0 || this.w) return; this.due = .12; const off = P.car || P.seq || P.hero.rag || !P.alive || this.g.missions?.scene;
    L.focus = off ? null : P.sit ? null : L.find.aim(); this.best = L.focus ? L.options('player', L.focus)[0] || null : null; if (!this.best) L.focus = null;
  }
  /** something that already uses the key: a mission, a table, the home, a counter */
  other() { const g = this.g, m = g.missions?.hint?.(); if (m?.some(q => q[0] === 'E')) return m; for (const p of this.L.first) { const h = p.hint?.(); if (h?.length) return h; } return g.inside?.hint() || (this.arm() ? g.combat.arms.hint() : null); }
  /** a weapon or a loose object on the ground, not furniture that stands where it belongs */
  arm() { const A = this.g.combat?.arms, e = A?.first() ? A.near : null; return e && !e.fix ? e : null; }
  hint() {
    const L = this.L, g = this.g, P = g.player, H = []; if (this.w) return null; if (P.near && !P.sit) H.push(['F', word('enter')]); const o = this.other(), f = L.focus;
    if (o) H.push(...o); else if (this.best && (this.stood > .45 || LOUD.test(f.k) && L.pull(f) > .9)) { H.push(['E', say2(this.best)]); if (this.known < 5) H.push(['', this.text('more')]); } const r = g.rally?.join.hint(H.length); if (r) H.push(...r); const w = g.typed?.hint(); if (w) H.push(w); return H.length ? H : null;
  }
  // ------------------------------------------------------------------ the key
  /** once per frame on foot; 'tap', 'wheel' or null. sits = the player sits: a tap means getting up, unless one of the first says sits() (a restaurant table) */
  input(dt, sits) {
    const I = this.g.input, L = this.L, P = this.g.player; this.tapped = false; if (this.w) { this.steer(dt); return 'wheel'; } const own = L.first.find(p => p.modal?.()); if (own) { this.k = null; own.input(I); return 'used'; } /* a menu, a bill or a question has all keys */ if (L.still > L.time && !sits) { const m = I.move(); if (Math.hypot(m[0], m[1]) > .5) { L.still = 0; if (P.hero.an.mode === 'clip') P.hero.an.loco(.2); if (L.me.deed && L.me.busy > L.time) { L.me.busy = 0; } } else { P.vx *= .8; P.vz *= .8; } }
    if (I.press('use')) this.k = 0; else if (this.k !== null) { if (I.is('use')) { this.k += dt; if (this.k > HOLD) { this.k = null; this.open(sits); return 'wheel'; } } else { this.k = null; this.tapped = true; } }
    let used = false; for (const p of L.first) if ((!sits || p.sits?.()) && p.input?.(this.I2)) { used = true; break; } if (!this.tapped) return null; if (used && sits) return 'used'; if (used || sits) return 'tap'; const g = this.g;
    if (g.missions?.hint?.()?.some(q => q[0] === 'E')) return 'tap'; if (g.inside?.hint()) g.inside.use(); else if (this.arm()) g.combat.arms.grab(); else this.go(L.focus, this.best); return 'tap';
  }
  /** does it; nothing in view = something one can do alone */
  go(t, v) { const L = this.L; if (!t || !v) { t = L.target('player'); v = L.options('player')[0]; } if (L.me.busy > L.time) return; if (!L.act('player', v, t) && t !== L.me) { this.due = 0; } else { this.due = .3; L.me.free = L.time; } }
  // ------------------------------------------------------------------ the wheel
  open(sits) {
    const L = this.L, f = sits ? null : L.focus; let A = []; for (const p of L.first) if (!sits || p.sits?.()) for (const q of p.acts?.() || []) if (!A.some(o => o.id === q.id)) A.push({ ...q, best:q.best ?? 90, run:() => q.do(), who:p }); const t = f || L.target('player'); const O = L.options('player', t); A.push(...O.filter(q => !A.some(o => o.id === q.id))); const w = !sits && this.g.combat?.arms.near; if (w) { const h = this.g.combat.arms.hint(); if (h) A.push({ id:'grab', he:h[0][1], en:h[0][1], best:w.fix ? 27 : 75, run:() => this.g.combat.arms.grab(), who:this }); A.sort((p, q) => (q.w ?? q.best)-(p.w ?? p.best)); }
    if (f && L.held.has(this.g.player)) for (const q of L.options('player')) if (/consume|drop|toss/.test(q.id)) A.push(Object.assign(Object.create(q), { alone:true })); const own = sits && L.first.find(p => p.sits?.() && p.title); this.show(f ? L.name(f) : own ? say2(own.title()) : say2(L.held.has(this.g.player) ? L.hand('player').name : UI.alone), t, this.sort(A), sits); if (this.known < 9) store.set('wheel', ++this.known);
  }
  /** at most eight in the ring: the best ones, the rest in groups */
  sort(A) {
    if (A.length <= 8) return A; const own = A.filter(q => !q.on).length, n = Math.max(3, Math.min(7, Math.max(4, own))), top = A.slice(0, n), rest = A.slice(n), G = []; for (const c in CATS) { const l = rest.filter(q => (OF[q.id] || 'see') === c); if (l.length) G.push({ he:CATS[c][0], en:CATS[c][1], sub:l, c }); }
    if (top.length+G.length <= 8) return [...top, ...G.map(g => g.sub.length === 1 ? g.sub[0] : g)]; return [...top.slice(0, 7), { he:UI.next[0], en:UI.next[1], sub:G.flatMap(g => g.sub.length === 1 ? g.sub : [g]) }];
  }
  show(name, t, A, sits) {
    const r = this.root; r.innerHTML = ''; this.w = { t, A, i:-1, x:0, y:0, name, B:[], sits, t0:performance.now(), held:true }; el('n', r).textContent = name; A.slice(0, 8).forEach((q, i) => { const a = i/Math.min(8, A.length)*Math.PI*2, b = el('it'+(q.sub ? ' grp' : '')+((OF[q.id] || q.c) === 'nasty' ? ' bad' : ''), r, 'button'); el('', b, 'b').textContent = i+1; el('', b, 'span').textContent = say2(q)+(q.sub ? ' …' : ''); b.style.left = 50+Math.sin(a)*41+'%'; b.style.top = 50-Math.cos(a)*43+'%'; b.onpointerdown = e => { e.preventDefault(); e.stopPropagation(); this.choose(i); }; b.onpointerenter = e => { if (e.pointerType === 'mouse') this.mark(i); }; this.w.B.push(b); });
    r.classList.add('on'); this.g.sound.play('wheel_open', { vol:.3 }); this.L.focus = null;
  }
  mark(i) { const w = this.w; if (!w || w.i === i) return; w.B[w.i]?.classList.remove('sel'); w.i = i; w.B[i]?.classList.add('sel'); if (i >= 0) this.g.sound.play('wheel_tick', { vol:.25 }); }
  steer(dt) {
    const w = this.w, I = this.g.input, P = this.g.player, n = w.B.length; w.x = Math.max(-90, Math.min(90, w.x+I.mx)); w.y = Math.max(-90, Math.min(90, w.y+I.my)); I.mx = I.my = 0; let x = w.x, y = w.y; if (I.ax && Math.hypot(I.ax[2], I.ax[3]) > .5) { x = I.ax[2]*90; y = I.ax[3]*90; } if (Math.hypot(x, y) > 26) { const a = Math.atan2(x, -y); this.mark(Math.round((a < 0 ? a+6.2832 : a)/6.2832*n)%n); }
    P.vx *= .85; P.vz *= .85; P.speed = Math.hypot(P.vx, P.vz); for (let i = 0; i < n; i++) if (I.key('Digit'+(i+1))) { I.hit.delete('Digit'+(i+1)); this.choose(i); return; } if (I.mbHit[0]) { I.mbHit[0] = 0; if (w.i >= 0) { this.choose(w.i); return; } } if (I.mbHit[2] || I.press('jump') || I.press('enter')) { this.close(); return; }
    const m = I.move(); if (Math.hypot(m[0], m[1]) > .6 && !w.held && performance.now()-w.t0 > 400) { this.close(); return; } if (w.held && !I.is('use')) { w.held = false; if (w.i >= 0) this.choose(w.i); } else if (!w.held && I.press('use')) { w.i >= 0 ? this.choose(w.i) : this.close(); }
  }
  choose(i) { const w = this.w, q = w?.A[i]; if (!q) return; if (q.sub) { const keep = this.g.input.is('use'); this.show(say2(q), w.t, this.sort(q.sub), w.sits); this.w.held = keep; return; } this.close(); if (q.who) { q.run(); return; } if (w.sits) this.g.player.standUp?.(); this.L.act('player', q, q.alone ? 'player' : w.t, { force:true }); this.due = .3; }
  close() { this.w = null; this.root.classList.remove('on'); this.due = 0; }
  // ------------------------------------------------------------------ answers
  /** somebody did something to the player (kind of event), or answered the player: what fits next is offered for some seconds */
  offer(p, kind, s = 0, answered) { const r = (answered ? NEXT : REPLIES)[kind]; if (r) this.said = { p, v:r, t:this.L.time+s+5 }; }
  reply(t) { return this.said && t.o === this.said.p ? this.said.v : null; }
  /** the player decides: q = [he, en] title, A = [{ he, en, run }, ...]; o.s seconds to think, o.no when nothing was chosen, o.at = who is asking */
  ask(q, A, o = {}) {
    if (this.q) this.answer(-1); const b = this.box, S = this.q = { A, o, t:0, s:o.s ?? 9 }; b.innerHTML = ''; if (q) el('h', b).textContent = say2(q); A.forEach((a, i) => { const e = el('', b, 'button'); el('', e, 'b').textContent = i+1; el('', e, 'span').textContent = say2(a); e.onpointerdown = v => { v.preventDefault(); v.stopPropagation(); this.answer(i); }; }); S.bar = el('', el('bar', b), 'i'); b.classList.add('on'); return S;
  }
  asked(dt) { const S = this.q, I = this.g.input, P = this.g.player; S.t += dt; S.bar.style.width = 100*(1-S.t/S.s)+'%'; for (let i = 0; i < S.A.length; i++) if (I.key('Digit'+(i+1))) { I.hit.delete('Digit'+(i+1)); this.answer(i); return; } const a = S.o.at; if (S.t > S.s || !P.alive || a && (a.gone || Math.hypot(a.x-P.pos.x, a.z-P.pos.z) > 9)) this.answer(-1); }
  answer(i) { const S = this.q; if (!S) return; this.q = null; this.box.classList.remove('on'); const a = S.A[i]; if (a) a.run?.(this.L); else S.o.no?.(this.L); }
}
