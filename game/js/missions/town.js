// More steps for the stories of the city: somebody who stands in the way and wants a good answer; a flat that is shown to forty people and has to look as it is.
import { clamp, lerp } from '../core/util.js';
import { t } from '../core/i18n.js';
import { KIND } from './steps.js';
import { into } from '../world/rooms/plan.js';
import { drop } from '../world/flat.js';
import { COL } from './marks.js';
import { tune, bar, pluck } from '../audio/tune.js';
import { CAST } from '../../data/missions/cast.js';
const still = P => !P.car && !P.seq && P.alive && !P.hero.rag && !P.up, any = L => L[Math.floor(Math.random()*L.length)];
/** a thing in the hero's flat that can be used (names as in life/athome.js) */
export const spot = (m, k) => m.g.home.at.list().find(q => q.k === k);
/** the hero's whole flat stands, now (a mission may begin again inside); keep = as long as the mission lasts */
export function flat(m) { const H = m.g.home; H.want = true; for (const all of [false, true]) { if (all ? H.C.bath : H.C.stairs) continue; const it = H.job || H.build(all); let r; do r = it.next(); while (!r.done); H.job = null; drop(); } if (!m.get('home')) m.with('home', { update() { H.want = true; }, gone() { H.want = false; } }); return H; }
/** a point of the hero's house: x to the right seen from the street, z towards the street, on floor f (0 = entrance) */
export const inn = (m, x, z, f, turn = 0) => { const H = m.g.home, q = H.pt(x, H.Y[f], z); return [q[0], q[2], H.p.yaw+turn, q[1]]; };
/** the same for a half landing: between floor f-1 and f */
export const half = (m, x, z, f, turn = 0) => { const H = m.g.home, N = [20,18,18,18][f-1], q = H.pt(x, H.Y[f-1]+9*(H.Y[f]-H.Y[f-1])/N, z); return [q[0], q[2], H.p.yaw+turn, q[1]]; };
/** people run down one floor, one after the other, and are gone */
export function down(m, names, f) {
  const H = m.g.home, P = [[.66, -1.95], [.66, -4.95], [-.66, -5.05], [-.66, -1.95], [.2, -1.0]], ym = H.Y[f-1]+9*(H.Y[f]-H.Y[f-1])/[20,18,18,18][f-1], L = names.map((n, i) => ({ n, a:m.A[n], i:0, w:.1+i*.5 }));
  m.with('down', { update(dt) { for (const q of L) { const a = q.a; if (q.done || (q.w -= dt) > 0) continue; if (!a?.p || m.A[q.n] !== a) { q.done = 1; continue; } if (a.mode !== 'go') { if (q.i >= P.length) { q.done = 1; m.drop(q.n); continue; } const c = H.pt(P[q.i][0], 0, P[q.i][1]); a.o.fixed = 1; a.go(c[0], c[2], { direct:true, run:3.1 }); q.i++; } const z = into(H.p, a.x, 0, a.z)[2]; a.fix = lerp(q.i <= 2 ? H.Y[f] : H.Y[f-1], ym, clamp((-2.08-z)/2.42)); } } });
}
/** a washing machine on its way through the bathroom; returns stop() */
export function tumble(S, vol = .13) {
  if (!S.ready || !S.ctx || S.asleep) return () => {}; const c = S.ctx, o = c.createOscillator(), q = c.createOscillator(), l = c.createOscillator(), a = c.createGain(), d = c.createGain(), f = c.createBiquadFilter(); o.type = 'sawtooth'; o.frequency.value = 47; q.type = 'square'; q.frequency.value = 93; l.type = 'square'; l.frequency.value = 4.6; f.type = 'lowpass'; f.frequency.value = 420; d.gain.value = vol*.5; a.gain.value = 0; a.gain.setTargetAtTime(vol*.6, c.currentTime, .8); l.connect(d); d.connect(a.gain); o.connect(f); q.connect(f); f.connect(a); a.connect(S.bus.body); for (const x of [o, q, l]) x.start(); return () => { a.gain.setTargetAtTime(0, c.currentTime, .3); for (const x of [o, q, l]) x.stop(c.currentTime+1.4); };
}
Object.assign(KIND, {
  /** somebody stands in the way and asks; wrong answers are answered too, then the others remain. who, ask, ways: [{ t, lines, ok, f }] */
  pass:{
    start(m) { m.film = null; m.used = {}; }, stop(m) { m.film = null; if (m.ms.panel.P) m.ms.panel.shut(); m.ms.marks.clear('a:pass'); },
    open(m, s) { const ms = m.ms, ok = () => !m.over && m.s === s, L = s.ways.map((w, i) => i).filter(i => !m.used[i]); ms.panel.choose(L.map(i => t(s.ways[i].t)), n => { const i = L[n], w = s.ways[i]; m.used[i] = 1; ms.talk.say(w.lines, () => { if (!ok()) return; if (w.ok) { w.f?.(m); m.film = 'done'; } else this.open(m, s); }); }, t(s.head || CAST[s.who])); },
    tick(m, s) { if (m.film) return m.film === 'done'; const a = m.A[s.who], P = m.g.player, ms = m.ms; if (!a) return true; if (m.dist(a) > (s.r || 2.4) || m.level(a) > 1.4 || !still(P)) { m.arrow(s.who); m.way(a); return false; } m.film = 'on'; m.ms.marks.clear('a:'+s.who); m.g.route = null; a.look(P, 6); if (!a.o.fixed) a.face(P); ms.talk.say(s.ask, () => { if (!m.over && m.s === s) this.open(m, s); }); return false; },
  },
  /** a flat that is shown. count: people at the beginning, end: when it is enough, by: who must not see it, path: where he walks [x, z of the house, yaw], cover: what he says then,
      of: [{ id, at, verb, n: how many leave, lines, f, go: [people who walk out], if }], auto: [{ id, if, n, lines, f }] */
  spoil:{
    start(m, s) { m.film = null; m.did = {}; m.cnt = m.shown = m.all = typeof s.count === 'function' ? s.count(m) : s.count; m.ct = 0; m.pi = -1; m.pt = 1.2; m.cov = 0; m.out = []; m.acting = null; m.g.home.at.sig = -1; },
    stop(m) { m.ms.marks.wipe('r:'); m.ms.marks.wipe('a:'); m.ms.panel.unstat('flat'); m.tip = null; },
    /** the flat has spoken */
    done(m, s, q, seen) { const ms = m.ms, n = seen ? Math.ceil(q.n/2) : q.n; m.did[q.id] = 1; m.cnt = Math.max(s.end, m.cnt-n); if (seen) m.F.seen = (m.F.seen || 0)+1; ms.talk.stop(); ms.talk.say([...q.lines, ...(seen ? [s.cover[m.cov++%s.cover.length]] : [])]); q.f?.(m); for (const k of q.go || []) if (m.A[k]) m.out.push(k); },
    tick(m, s, dt) {
      const g = m.g, ms = m.ms, P = g.player, p = P.pos, H = g.home, W = m.A[s.by], left = s.of.filter(q => !m.did[q.id] && (!q.if || q.if(m)));
      if (m.shown > m.cnt && (m.ct -= dt) <= 0) { m.shown--; m.ct = .13; g.sound.play('step_tile_'+(1+m.shown%4), { vol:.22, rate:.9+Math.random()*.3 }); }
      ms.panel.stat('flat', { label:s.label, text:String(m.shown), v:m.shown/m.all, col:'#ffb52e' });
      // those who have had enough walk out, over the landing and round the corner
      for (const k of m.out.splice(0)) { const a = m.A[k]; if (!a?.p) continue; const A = inn(m, 1.75, -1.5, 3), B = inn(m, -.75, -.6, 3); a.o.fixed = 1; if (a.p.state !== 'stand') a.p.state = 'stand'; a.act('shrug'); g.after(1.1, () => m.A[k] === a && a.go(A[0], A[1], { direct:true, v:1.9, then:() => a.go(B[0], B[1], { direct:true, v:1.9, then:() => m.A[k] === a && m.drop(k) }) })); }
      if (W && W.mode === 'stand' && (m.pt -= dt) <= 0) { const q = s.path[m.pi = (m.pi+1)%s.path.length], w = inn(m, q[0], q[1], 3, q[2]); m.pt = 3.4+Math.random()*2; W.go(w[0], w[1], { direct:true, v:1.15, yaw:w[2], then:() => W.act(any(['talk_explain', 'talk_open', 'point_far', 'g_count'])) }); }
      if (m.cnt <= s.end || !left.length) { m.cnt = s.end; ms.marks.wipe('r:'); m.tip = null; return m.shown <= s.end && !ms.talk.busy; }
      for (const q of s.auto || []) if (!m.did[q.id] && q.if(m) && !ms.talk.busy) { this.done(m, s, q); return false; }
      let sees = false; if (W?.p) { const dx = p.x-W.x, dz = p.z-W.z, d = Math.hypot(dx, dz) || 1; sees = d < 1.1 || d < 8 && (dx*Math.sin(W.p.yaw)+dz*Math.cos(W.p.yaw))/d > .42 && g.phys.cast(W.x, W.y+1.6, W.z, dx/d, 0, dz/d, d-.4) === Infinity; ms.marks.set('a:eye', { shape:'arrow', x:W.x, y:W.head+.14, z:W.z, col:sees ? [1,.25,.16] : [.55,.62,.66] }); }
      if (m.acting) { const q = m.acting; if ((m.at2 -= dt) > 0) { m.sawn ||= sees; return false; } m.acting = null; this.done(m, s, q, m.sawn || sees); return false; }
      let b = null, bd = 1.35; for (const q of s.of) { const a = (m.pos ||= {})[q.id] ||= typeof q.at === 'function' ? q.at(m) : spot(m, q.at); if (!a) continue; if (m.did[q.id] || q.if && !q.if(m)) { ms.marks.clear('r:s'+q.id); continue; } ms.marks.set('r:s'+q.id, { shape:'ring', x:a.x, y:a.y, z:a.z, r:.40, h:.42, col:[1,.71,.18] }); const d = Math.hypot(a.x-p.x, a.z-p.z); if (d < bd && Math.abs(a.y-p.y) < 1.4) { bd = d; b = q; } }
      if (!b || !still(P)) return false; m.tip = [['E', t(b.verb)+(sees ? ' · '+t(s.eyes) : '')]]; if (!m.use()) return false; const a = m.pos[b.id]; P.yaw = Math.atan2(a.x-p.x, a.z-p.z); P.hero.an.play(b.clip || 'use', { fade:.12, next:'loco' }); m.acting = b; m.at2 = b.t || .9; m.sawn = false; return false;
    },
  },
  /** the old signal of the kids of the Center: E whistles, whoever was there has to finish it. of: [{ who, ok, lines }], zone: [x, z, r] */
  whistle:{
    start(m) { m.film = null; m.wh = 0; m.was = {}; m.miss = 0; }, stop(m) { m.film = null; m.ms.marks.clear('r:goal'); m.ms.marks.wipe('a:'); },
    tick(m, s, dt) {
      const g = m.g, P = g.player, ms = m.ms, z = s.zone, c = [z[0], z[1]], d = Math.hypot(z[0]-P.x, z[1]-P.z), here = () => !m.over && m.s === s; if (m.film) return m.film === 'done'; m.wh -= dt;
      if (d > z[2]) { m.ring(c, { r:2.4, h:1.2 }); m.way(c); } else { ms.marks.clear('r:goal'); g.route = null; } if (P.car) { if (d < z[2]) m.tip = [['F', t('m_out')]]; return false; }
      if (m.miss > 2 || m.t > 75) { const q = s.of.find(q => q.ok); m.arrow(q.who); } m.tip = [['E', t('m_whistle')]]; if (m.wh > 0 || !still(P) || !m.use()) return false; m.wh = 2.4; m.F.whistles = (m.F.whistles || 0)+1; tune(g.sound, s.call, .17, { type:'triangle', beat:.42 }); P.hero.an.play('wave_1', { fade:.15, next:'loco' });
      let b = null, bd = s.r || 9; for (const q of s.of) { const a = m.A[q.who]; if (!a?.p || m.was[q.who]) continue; const e = m.dist(a); if (e < bd) { bd = e; b = q; } } for (const p of g.people.near) if (!p.rag && Math.hypot(p.x-P.x, p.z-P.z) < 9 && Math.random() < .6) p.lookAt?.(P.x, P.y+1.6, P.z, 1.4+Math.random());
      if (!b) return false; const a = m.A[b.who]; m.film = 'on'; g.after(1.5, () => { if (!here()) return; a.act(null); a.face(P); a.look(P, 6); if (b.ok) tune(g.sound, s.reply, .15, { type:'triangle', beat:.42, cut:1900 }); g.after(b.ok ? 1.7 : .4, () => { if (!here()) return; m.was[b.who] = 1; if (!b.ok) m.miss++; ms.talk.say(b.lines, () => { if (here()) m.film = b.ok ? 'done' : null; }); }); }); return false;
    },
  },
  /** walk behind somebody who rehearses a speech. path: [[x, z, stop]], stops: { name: { clip, t, lines } }, near: closer than that he pretends to be on the phone; nobody gets lost, he waits */
  shadow:{
    start(m, s) { m.film = null; m.pi = 0; m.hold = 1.2; m.shyT = 0; m.A[s.who].o.fixed = 1; }, stop(m) { m.ms.marks.wipe('a:'); },
    tick(m, s, dt) {
      const a = m.A[s.who], P = m.g.player, ms = m.ms, d = m.dist(a), next = () => { const q = s.path[m.pi]; if (!q) return; a.go(q[0], q[1], { direct:true, v:1.3, then:() => { m.pi++; const st = s.stops?.[q[2]]; if (st) { m.hold = st.t; a.act(st.clip, { loop:true }); m.g.after(st.t-.4, () => a.p && !a.p.gone && a.act(null)); ms.talk.say(st.lines); } } }); };
      m.arrow(s.who, COL.goal); m.way(s.who, { live:1, col:'#ffb52e' }); m.goal(d > s.lose*.72 ? 'm_closer' : d < s.near ? 'm_tooclose' : s.goal); m.shyT -= dt; if (m.pi >= s.path.length && m.hold <= 0) return d < 22 && !ms.talk.busy; if ((m.hold -= dt) > 0) return false;
      if (d < s.near && m.shyT <= 0) { m.shyT = 8; m.hold = 3.6; m.F.near = 1; a.stay(); a.face(P); a.act('phone_talk'); ms.talk.stop(); ms.talk.say([s.shy[(m.shy = (m.shy || 0)+1)%s.shy.length]]); return false; }
      if (a.mode === 'go') { if (d > s.lose) { a.stay(); m.hold = .6; } return false; } if (d < s.lose*.8) next(); return false;
    },
  },
});
/** three chords and a drum that waits for the player. chords: one per bar of four beats; returns a system for m.with() */
export function band(m, chords, bpm, lead = 2.6) { const S = m.g.sound, d = 60/bpm; let k = 0; return { update() { while (m.s?.k === 'beat' && m.bt > lead+k*d-.05) { const c = chords[Math.floor(k/4)%chords.length]; if (k%4 === 0) bar(S, c, 0, .34); if (k%2 === 0) pluck(S, { Am:55, G:49, D:73.4, Em:41.2, C:65.4, F:43.7, E:41.2, Dm:73.4 }[c], .5); if (k%4 === 2) bar(S, c, 0, .22); k++; } }, gone() {} }; }
