// Four small games for whoever joins in with a group (life/pulse.js): hold = keep the balance, beat = keep the rhythm, steady = a steady hand, say = the right words. One strip at the bottom of the picture, ten seconds, no menu.
// Nobody is held against his will: whoever walks (W or S during hold, any direction otherwise), presses F or the right mouse button, or is hit, is out of it at once. run(kind, o, then): then(0 .. 1), or then(-1) when it was broken off.
import { clamp } from '../core/util.js';
import { t } from '../core/i18n.js';
import { el } from '../ui/hud.js';
import { PLAY, SAY } from '../../data/pulse.js';
const R = Math.random, W = 560, H = 128, SUN = '#f6b93b', INK = '#f4ead8', DIM = 'rgba(244,234,216,.28)', GOOD = '#8fd16a', BAD = '#e2603f', TAU = Math.PI*2;
export class Play {
  constructor(g) { this.g = g; this.on = null; }
  /** something else has the player: no game now */
  get free() { const P = this.g.player; return !this.on && !P.held && !P.car && !P.sit && !P.seq && P.alive && !P.hero.rag && !P.climb?.now; }
  run(kind, o, then) {
    if (kind === 'say') { this.ask(o, then); return true; } if (!this.free) return false; const g = this.g, P = g.player, S = this.on = { kind, o, then, t:-1.1, T:kind === 'beat' ? 1e9 : 9.5, n:0, sum:0, x:0, y:0, v:0, w:0, s:R()*9, hit:0, msg:0, L:null, off:0 };
    if (kind === 'beat') { const q = S.q = 60/(o.bpm || 104); S.L = []; let a = 1.6; for (let i = 0; i < 12; i++) { S.L.push({ t:a, k:0 }); a += q*(i%4 === 2 ? .5 : i%4 === 3 ? 1.5 : 1); } S.T = a+.3; } if (kind === 'hold') S.x = R() < .5 ? .1 : -.1;
    this.dom(kind); P.held = dt => this.step(dt); P.vx = P.vz = 0; this.face(); return true;
  }
  /** the player shows what he is doing */
  face() { const S = this.on, L = this.g.life; if (S?.o.clip) L.move('player', S.o.clip, { s:20 }); }
  dom(kind) {
    const b = this.box ||= el('lplay', document.getElementById('hud')); b.innerHTML = ''; b.dir = 'auto'; el('h', b).textContent = t(this.on.o.title || PLAY[kind]); const c = this.cv = el('', b, 'canvas'), k = this.k = Math.min(2, globalThis.devicePixelRatio || 1); c.width = W*k; c.height = H*k; this.c = c.getContext('2d'); el('p', b).textContent = t(this.g.touch?.on ? PLAY[kind].touch : PLAY[kind].how); b.classList.add('on');
    c.onpointerdown = e => { e.preventDefault(); e.stopPropagation(); if (this.on) this.on.tap = true; };
  }
  // ------------------------------------------------------------------ one frame
  step(dt) {
    const g = this.g, S = this.on, I = g.input, P = g.player; if (!S) { P.held = null; return; } P.vx = P.vz = 0; const go = S.t > 0; S.t += dt; const m = I.move(), tap = go && (I.press('use') || I.press('jump') || I.mbHit[0] || S.tap); S.tap = false; const go2 = S.kind === 'hold' ? Math.abs(m[1]) : Math.hypot(m[0], m[1]); S.walk = go2 > .5 ? (S.walk || 0)+dt : 0; if (I.mbHit[2] || I.press('enter') || S.walk > .22) { this.end(-1); return; } /* the keys belong to the player */ const mx = I.mx, my = I.my; I.mx = I.my = 0;
    if (go) this[S.kind](S, dt, m, mx, my, tap); if (this.on !== S) return; this.draw(S); if (S.t > S.T) this.end(S.kind === 'beat' ? clamp(S.sum/S.L.length) : clamp(S.sum/S.T));
  }
  /** the body wants to fall, first a little, then more */
  hold(S, dt, m, mx) { const u = S.t, wild = .55+u*.09, n = Math.sin(u*1.7+S.s)*.8+Math.sin(u*3.1+S.s*2)*.55; S.v += (S.x*1.5*wild+n*wild+m[0]*3.4+mx*.045/Math.max(dt, .004)*.016*1.6)*dt; S.v *= 1-1.5*dt; S.x += S.v*dt; if (Math.abs(S.x) > 1) { S.x = Math.sign(S.x)*.98; S.v *= -.35; if (S.off < u) { S.off = u+.8; S.sum -= .7; this.g.sound.play('ui_back', { vol:.3 }); } } S.ok = Math.abs(S.x) < .36; if (S.ok) S.sum += dt; }
  /** a mark for every beat; early and late count half */
  beat(S, dt, m, mx, my, tap) {
    for (const n of S.L) if (!n.k && S.t > n.t+.24) { n.k = -1; S.msg = -1; S.mt = S.t; } const i = Math.floor((S.t-1.6)/S.q); if (i !== S.n && S.t > 1.5) { S.n = i; this.g.sound.play('wheel_tick', { vol:.35, rate:i%4 ? 1 : 1.35 }); } if (!tap) return;
    let b = null; for (const n of S.L) if (!n.k && Math.abs(n.t-S.t) < .26 && (!b || Math.abs(n.t-S.t) < Math.abs(b.t-S.t))) b = n; const d = b ? Math.abs(b.t-S.t) : 1; S.mt = S.t; if (!b) { S.sum -= .25; S.msg = -1; return; } b.k = d < .11 ? 2 : 1; S.sum += d < .11 ? 1 : .6; S.msg = b.k; this.g.sound.play('ui_click', { vol:.4, rate:b.k > 1 ? 1.25 : .9 });
  }
  /** a hand that trembles follows a mark that wanders */
  steady(S, dt, m, mx, my) { const u = S.t; S.tx = Math.sin(u*.9+S.s)*.62+Math.sin(u*2.1)*.16; S.ty = Math.sin(u*1.3+S.s*3)*.55; const k = .25+u*.05; S.v += (R()-.5)*26*k*dt; S.w += (R()-.5)*26*k*dt; S.v *= 1-5*dt; S.w *= 1-5*dt; S.x = clamp(S.x+S.v*dt+mx*.0042, -1, 1); S.y = clamp(S.y+S.w*dt+my*.0062, -1, 1); S.ok = Math.hypot((S.x-S.tx)*1.7, S.y-S.ty) < .42; if (S.ok) S.sum += dt; }
  // ------------------------------------------------------------------ the picture
  draw(S) {
    const c = this.c, k = this.k; if (!c) return; c.setTransform(k, 0, 0, k, 0, 0); c.clearRect(0, 0, W, H); c.fillStyle = 'rgba(20,17,13,.82)'; c.beginPath(); c.roundRect?.(0, 0, W, H, 12); c.fill(); c.lineCap = 'round'; const wait = S.t < 0, left = S.kind === 'beat' ? 1-S.t/S.T : 1-Math.max(0, S.t)/S.T; c.fillStyle = SUN; c.fillRect(14, H-7, (W-28)*clamp(left), 3);
    if (S.kind === 'hold') {
      const m = W/2, y = 62, r = 232; c.strokeStyle = DIM; c.lineWidth = 9; c.beginPath(); c.moveTo(m-r, y); c.lineTo(m+r, y); c.stroke(); c.strokeStyle = 'rgba(143,209,106,.55)'; c.beginPath(); c.moveTo(m-r*.36, y); c.lineTo(m+r*.36, y); c.stroke();
      const x = m+S.x*r, a = S.x*.7; c.save(); c.translate(x, y); c.rotate(a); c.strokeStyle = S.ok ? GOOD : BAD; c.lineWidth = 5; c.beginPath(); c.moveTo(0, 22); c.lineTo(0, -16); c.moveTo(-20, -8); c.lineTo(20, -8); c.stroke(); c.fillStyle = INK; c.beginPath(); c.arc(0, -27, 8, 0, TAU); c.fill(); c.restore();
    } else if (S.kind === 'beat') {
      const X = 96, y = 62, v = 190; c.strokeStyle = DIM; c.lineWidth = 3; c.beginPath(); c.moveTo(18, y); c.lineTo(W-18, y); c.stroke(); const hot = S.msg && S.t-(S.mt || 0) < .22; c.strokeStyle = hot ? S.msg > 0 ? GOOD : BAD : SUN; c.lineWidth = hot ? 7 : 4; c.beginPath(); c.arc(X, y, 24, 0, TAU); c.stroke(); for (const n of S.L) { const x = X+(n.t-S.t)*v; if (x < 14 || x > W+20 || n.k > 0) continue; c.fillStyle = n.k < 0 ? BAD : INK; c.beginPath(); c.arc(x, y, 12, 0, TAU); c.fill(); }
    } else {
      const m = W/2, y = 58, sx = 210, sy = 40, tx = m+(S.tx || 0)*sx, ty = y+(S.ty || 0)*sy; c.strokeStyle = S.ok ? GOOD : SUN; c.lineWidth = 4; c.beginPath(); c.arc(tx, ty, 22, 0, TAU); c.stroke(); c.fillStyle = S.ok ? GOOD : INK; c.beginPath(); c.arc(m+S.x*sx, y+S.y*sy, 7, 0, TAU); c.fill();
    }
    if (wait) { c.fillStyle = SUN; c.font = '700 40px Karantina, sans-serif'; c.textAlign = 'center'; c.fillText(String(Math.ceil(-S.t*2.7)), W/2, 40); }
  }
  end(score) { const S = this.on; if (!S) return; this.on = null; const P = this.g.player; P.held = null; this.box?.classList.remove('on'); if (P.alive && !P.hero.rag && P.hero.an.mode === 'clip') P.hero.an.loco(.25); S.then(score); }
  /** the right words: three answers in another order every time; silence counts as an answer too */
  ask(o, then) { const Q = SAY[o.q], L = this.g.life; if (!Q) { then(.6); return; } const [q, ...A] = Q, T = A.map(a => [R(), a]).sort((a, b) => a[0]-b[0]).map(a => a[1]); L.ask(q, T.map(([he, en, w]) => ({ he, en, run:() => then(w, [he, en]) })), { s:12, no:() => then(-1), at:o.at }); }
  /** hit, arrested, in another scene: over */
  update() { const S = this.on, g = this.g, P = g.player; if (S && (!P.alive || P.hero.rag || P.car || P.up || g.state !== 'play' || g.missions?.scene)) this.end(-1); }
}
