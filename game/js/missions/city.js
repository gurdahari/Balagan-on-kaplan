// Steps for the stories of the city: an intercom with its plate of names, an order at the counter of a real shop, stairs without a lift, the blue bag on the back.
import { dist2 } from '../core/util.js';
import { t } from '../core/i18n.js';
import { COL } from './marks.js';
import { KIND } from './steps.js';
import { beep, buzz } from '../audio/tune.js';
/** nobody stands before a garden wall for ever: after so many seconds near the goal the arm grows longer */
export const arm = (m, r, from, max = 6.5) => m.t < from ? r : Math.min(max, r+(m.t-from)*.16);
const near = (m, r, d, h = 1.3) => m.dist(r) < d && m.level(r) < h, still = P => !P.car && !P.seq && P.alive && !P.hero.rag && !P.up;
/** the blue bag: on the back until the mission is over */
export function bag(m, on = true) { const H = m.g.player.hero, off = () => { H.wear = H.wear.filter(w => !w.mb); }; off(); m.without('bag'); if (!on) return; const w = ['mi_wolt', 'chest', [0, -.13, -.31]]; w.mb = 1; H.wear.push(w); m.with('bag', { gone:off }); }
/** a place on the road in front of a door, for a vehicle */
export function kerb(g, x, z) { const G = g.graph, n = G.nearest(x, z, undefined, 60); if (!n) return { x, z }; let b = null, bd = 1e9; for (const o of n.l.off || [0]) { const p = G.at(n.l, n.s, o), d = Math.hypot(p.x-x, p.z-z); if (d < bd) { bd = d; b = { x:p.x, z:p.z, yaw:Math.atan2(p.dx, p.dz) }; } } return b; }
/** the room behind the front of a real shop, when it stands and is open */
export const shop = (g, s) => g.rooms?.list.find(R => !R.n && R.open && R.till && R.unit && (R.unit.en === s.shop || R.unit.he === s.shop) && dist2(R.x, R.z, s.at[0], s.at[1]) < 1600);
/** ways up the stairs of a stairwell (H: a Home): half landing, landing, half landing ... */
export function flights(H, n, from = 0) { const Y = H.Y, W = from ? [] : [[.25, Y[0], -1.9, 0]]; for (let k = from; k < n; k++) { const y1 = Y[k+1], N = [20,18,18,18][k], ym = Y[k]+9*(y1-Y[k])/N; W.push([0, ym, -5.2, k+.5], [.2, y1, -1.35, k+1]); } return W.map(([x, y, z, k]) => { const q = H.pt(x, y, z); return { x:q[0], y:q[1], z:q[2], k }; }); }
Object.assign(KIND, {
  /** names on a plate, the customer's note says which bell it is. names: [{ t, lines, ok, f }], note, head, wrong(m, n) */
  buzz:{
    start(m, s) { m.film = null; m.miss = m.bz = m.bt = 0; m.names = typeof s.names === 'function' ? s.names(m) : s.names; }, stop(m) { m.film = null; if (m.ms.panel.P) m.ms.panel.shut(); m.ms.marks.clear('r:goal'); m.ms.marks.clear('a:door'); },
    open(m, s) {
      const ms = m.ms, N = m.names, ok = () => !m.over && m.s === s; m.film = 'on'; m.bt = 0; ms.marks.clear('r:goal'); ms.marks.clear('a:door'); m.g.route = null;
      ms.panel.choose(N.map(o => t(o.t)), i => { const o = N[i]; o.used = !o.ok; buzz(m.g.sound, .10); m.g.after(1, () => { if (!ok()) return; if (!o.ok) { m.miss++; s.wrong?.(m, m.miss); } ms.talk.say(o.lines, () => { if (!ok()) return; if (!o.ok) { m.film = null; return; } beep(m.g.sound, 420, 3, .05); o.f?.(m); m.film = 'done'; }); }); }, t(s.head), { cls:'bell', sub:t(s.note), used:N.map(o => o.used) });
    },
    /** nobody searches for long: an arrow over the door from the start, after twenty seconds a line that says so and a longer arm; after a wrong bell or fifteen seconds the right one lights up */
    tick(m, s, dt) {
      if (m.film === 'done') return true; if (m.film) { if (m.ms.panel.P && ((m.bt += dt) > 15 || m.miss)) m.ms.panel.light(m.names.findIndex(o => o.ok)); return false; } const P = m.g.player, a = m.at(s.at), late = (m.bz += dt) > 20, d = m.dist(a);
      m.ring(a, { r:1.1, h:1.1 }); m.ms.marks.set('a:door', { shape:'arrow', x:a.x, y:(a.y ?? m.g.city.T(a.x, a.z))+2.7, z:a.z, col:COL.goal }); m.way(a); if (late && d > 2.2) m.goal('m_bellhint', { n:Math.round(d) }); else m.goal(s.goal);
      if (!near(m, a, arm(m, s.r || 2.1, 20))) return false; if (P.car) { m.tip = [['F', t('m_out')]]; return false; } if (!still(P)) return false; m.tip = [['E', t('m_buzz')]]; if (m.use()) this.open(m, s); return false;
    },
  },
  /** an order in a real shop (at: its door, shop: its name). The kitchen calls numbers, the own one has to be caught. calls: [[he, en, mine]], ask, no, got: lines */
  counter:{
    start(m) { m.film = null; m.cw = 0; m.ci = -1; m.ct = 0; m.round = m.door = 0; }, stop(m) { m.film = null; m.ms.marks.clear('r:goal'); },
    tick(m, s, dt) {
      const g = m.g, P = g.player, ms = m.ms, ok = () => !m.over && m.s === s; if (m.film === 'done') return true; if (m.film === 'talk') return false;
      const take = () => { m.film = 'talk'; P.hero.an.play('pickup', { fade:.12, rate:1.4, next:'loco' }); g.sound.play('cloth_2', { vol:.5 }); ms.talk.say(s.got, () => { if (ok()) m.film = 'done'; }); }; if (m.film === 'cook') { if ((m.ct -= dt) <= 0) take(); return false; }
      if (m.film === 'call') {
        if ((m.ct -= dt) <= 0) { m.ci = (m.ci+1)%s.calls.length; if (!m.ci) m.round++; m.ct = 2.9; const c = s.calls[m.ci]; ms.talk.stop(); ms.talk.say([['kitchen', c[0], c[1]]]); beep(g.sound, 1500, 1, .05); }
        m.goal(s.goal2); m.tip = [['E', t('m_mine')]]; if (!m.use()) return false; const c = s.calls[m.ci]; ms.talk.stop(); if (c?.[2]) take(); else { m.film = 'talk'; const L = s.no[(m.nn = (m.nn || 0)+1)%s.no.length]; ms.talk.say([L], () => { if (ok()) { m.film = 'call'; m.ct = 0; } }); } return false;
      }
      const R = shop(g, s), p = P.pos, d = R?.door, n = d && [d.x+Math.sin(d.yaw)*1.1, d.z+Math.cos(d.yaw)*1.1], deep = d && (p.x-d.x)*Math.sin(d.yaw)+(p.z-d.z)*Math.cos(d.yaw); if (R && !m.door && (deep < -.1 && g.rooms.at === R || dist2(p.x, p.z, n[0], n[1]) < 2.6)) m.door = 1; else if (!R || deep > 6) m.door = 0; /* first to the door, then to the counter behind it */
      const inside = R && m.door, to = inside ? R.till : { x:n ? n[0] : s.at[0], z:n ? n[1] : s.at[1] }; m.ring(to, { r:inside ? .8 : 1.2, h:1.1 }); m.way(to); if (P.car) { if (m.dist(to) < 14 && P.car.v.speed < 3) m.tip = [['F', t('m_out')]]; return false; }
      m.cw = m.dist(s.at) < 9 && still(P) ? (m.cw || 0)+dt : 0; const out = m.cw > 22; /* the front cannot be reached (a wall, a crowd, a locked door): they bring it out */ if (!out && (R && !inside || !near(m, to, R ? 1.8 : 2.4, 2)) || !still(P)) return false; m.tip = [['E', t(out ? 'm_callout' : 'm_order')]]; if (!m.use()) return false; m.cw = 0; m.film = 'talk'; ms.marks.clear('r:goal'); g.route = null; ms.talk.say(s.ask, () => { if (!ok()) return; m.film = s.calls ? 'call' : 'cook'; m.ct = s.calls ? .8 : s.wait || .2; }); return false;
    },
  },
  /** up the stairs of a house without a lift. home: the stairwell (function, else the hero's own house), floor, on: { floor: m => ... } */
  climb:{
    start(m, s) { const H = m.stair = s.home ? s.home(m) : m.g.home; if (H === m.g.home) { H.want = true; H.door('gate', true); H.at.auto.gate = m.g.time+25; H.at.stairs(m.g.player); } m.W = flights(H, s.floor, s.from); m.wi = 0; }, stop(m) { if (m.stair === m.g.home) m.stair.want = !!m.get('home'); m.stair = m.W = null; },
    tick(m, s) { const w = m.W[m.wi]; m.ring([w.x, w.z, 0, w.y], { r:.6, h:.9 }); if (m.dist(w) > (m.wi || s.from ? 1.25 : .8) || m.level(w) > 1.2) { if (m.dist(w) > 9) m.way(w); return false; } m.g.route = null; s.on?.[w.k]?.(m); return ++m.wi >= m.W.length; },
  },
});
