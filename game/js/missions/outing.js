// Going out with a friend: he waits on the nearest free bench, one sits down beside him, cracks sunflower seeds (E) and talks about whoever walks by at that moment. No goal and no failing; F ends it. Started from the contacts of the phone.
import { t } from '../core/i18n.js';
import { dist2 } from '../core/util.js';
import { KIND } from './steps.js';
import { COL } from './marks.js';
import { OUTING, HELLO, BYE, SAY, BACK, SEEDS } from '../../data/missions/outing.js';
const any = L => L[Math.floor(Math.random()*L.length)], side = (b, a) => ({ x:b.x+Math.cos(b.yaw)*a, y:b.y, z:b.z-Math.sin(b.yaw)*a, h:.55, top:(b.y ?? 0)+.55, hold:true, yaw:b.yaw });
/** the nearest bench where nobody sits */
export function bench(g, x, z, r = 420) { let b = null, bd = r; for (const q of g.people.benches) { if (q.occ || q.held > g.people.time) continue; const d = Math.hypot(q.x-x, q.z-z), e = d < 14 ? d+60 : d; if (e < bd && Math.abs(g.city.T(q.x, q.z)-(q.y ?? 0)) < 1.2) { bd = e; b = q; } } return b; }
/** what somebody near is doing at the moment; null = nothing one could say anything about */
const does = p => p.animal ? null : /phone_talk|phone_text/.test(p.arms || '') ? 'phone' : (p.v || 0) > 2.3 ? 'run' : p.dog || p.leash ? 'dog' : p.co ? 'pair' : 'any';
export const BENCH = { ...OUTING, make:(ms, o) => { const p = ms.g.player.pos, b = bench(ms.g, p.x, p.z), who = o.who; if (!b) return { steps:[] }; const s = side(b, .42); b.held = ms.g.people.time+900; return { who, b, steps:[{ k:'sitby', who, b, spawn:{ [who]:{ at:[s.x, s.z, b.yaw], fixed:1 } }, fx:m => m.A[who].sitOn({ x:s.x, y:b.y, z:s.z, yaw:b.yaw }), goal:{ he:'לשבת ליד', en:'Sit down beside' } }] }; } };
Object.assign(KIND, {
  sitby:{
    start(m, s) { m.o = { n:0, t:3, k:0, used:new Set(), said:0, by:null, eat:0 }; },
    stop(m, s) { m.ms.marks.wipe('a:'); m.ms.panel.unstat('seeds'); if (m.ms.panel.P) m.ms.panel.shut(); if (m.g.player.sit?.s === m.o?.seat) m.g.player.standUp(); m.g.player.hero.an.layer('arms', null, { mask:'arms', fade:.3 }); s.b.held = 0; m.o = null; },
    /** whoever passes in front of the bench: the nearest one who has not been spoken about */
    sees(m, s) { const g = m.g, b = s.b, S = Math.sin(b.yaw), C = Math.cos(b.yaw); let best = null, bd = 15*15; for (const p of g.people.near) { if (p.mission || !p.alive || p.rag || m.o.used.has(p) || p.state === 'sit') continue; const dx = p.x-b.x, dz = p.z-b.z, d = dx*dx+dz*dz; if (d < 6 || d > bd || dx*S+dz*C < Math.sqrt(d)*.25) continue; const k = does(p); if (!k) continue; bd = d*(k === 'any' ? 1 : .4); best = { o:p, k }; } if (!best) for (const c of g.cars.traffic) { const d = dist2(c.x, c.z, b.x, b.z); if (d < 200 && !m.o.used.has('car')) { best = { o:c, k:'car' }; break; } } return best; },
    tick(m, s, dt) {
      const g = m.g, P = g.player, ms = m.ms, o = m.o, b = s.b, L = m.F.lines ||= new Set(), done = () => { ms.talk.say([[s.who, ...any(BYE)]], () => { if (m.s === s) o.end = 2; }); o.end = 1; };
      if (!P.sit || P.sit.s !== o.seat) { if (o.seat && !o.end) { done(); return false; } if (o.end) return o.end === 2; const a = side(b, -.42); m.arrow(s.who, COL.friend); m.ring(a, { r:.9, h:.8, col:COL.friend }); m.way(a); if (m.dist(a) > 2.4 || P.car || P.seq || P.up || P.hero.rag) return false; m.tip = [['E', t('m_sitby')]]; if (!m.use()) return false; ms.marks.wipe('a:'); ms.marks.clear('r:goal'); g.route = null; o.seat = a; P.yaw = b.yaw; P.sitDown(a); ms.talk.say([[s.who, ...(HELLO[s.who] || HELLO.shira)]]); return false; }
      m.goal(''); ms.panel.stat('seeds', { label:'m_seeds', text:String(o.n) }); m.tip = [['E', t('m_crack')], ['F', t('m_getup')]]; if (o.end) return o.end === 2;
      const key = m.key; m.key = ''; if (key === 'F') { done(); return false; }
      if (o.eat > 0 && (o.eat -= dt) <= 0) P.hero.an.layer('arms', null, { mask:'arms', fade:.3 });
      if (key === 'E' && !(o.crack > g.time)) { o.crack = g.time+.35; o.n++; o.eat = 1.6; P.hero.an.layer('arms', 'eat', { mask:'arms', fade:.15 }); g.sound.play('ui_click', { vol:.5, rate:1.5+Math.random()*.5 }); if (P.health < 100) P.health = Math.min(100, P.health+.5); const l = SEEDS[o.n]; if (l && !ms.talk.busy) ms.talk.say([[s.who, ...l]]); }
      if (ms.talk.busy || ms.panel.P) { if (o.by?.o && !o.by.o.gone && o.by.k !== 'car') m.A[s.who].look(o.by.o, 1); return false; } if ((o.t -= dt) > 0) return false; if (o.k > 8) { done(); return false; }
      const q = o.k%4 === 3 ? null : this.sees(m, s), k = q ? q.k : 'rest', left = l => !L.has(l), pool = SAY.filter(l => l.k === k && left(l)), l = any(pool.length ? pool : q ? SAY.filter(l => l.k === 'any' && left(l)) : []); if (!l) { o.t = 4; o.dry = (o.dry || 0)+1; if (o.dry > 5) { done(); return false; } o.k += o.k%4 === 3 ? 1 : 0; return false; }
      L.add(l); o.k++; o.dry = 0; o.by = q; if (q) { o.used.add(q.k === 'car' ? 'car' : q.o); m.A[s.who].look(q.o, 3); } o.t = 7+Math.random()*5; const ask = o.k%2 === 0;
      ms.talk.say([[s.who, ...l.l]], () => { if (!ask || m.s !== s || !P.sit || o.end) return; const A = BACK.filter(a => left(a)), two = [any(A.length > 1 ? A : BACK)]; two.push(any((A.length > 1 ? A : BACK).filter(a => a !== two[0]))); ms.panel.choose(two.map(a => t(a.t)), i => { const a = two[i < 0 ? 1 : i]; L.add(a); ms.talk.say([[s.who, ...a.l]]); }, '', { time:9, free:true }); }); return false;
    },
  },
});
/** the two entries of a contact in the phone */
export function goOut(phone, who) { const ms = phone.ms, g = ms.g, p = g.player.pos; if (ms.run || ms.dark || g.rally?.on) { g.hud.toast(t('ph_busy')); return; } if (g.sky.rain > .35) { g.hud.toast(t('m_benchrain'), 3500); return; } if (!bench(g, p.x, p.z)) { g.hud.toast(t('m_nobench'), 3500); return; } phone.close(); ms.start(BENCH, { who }); }
