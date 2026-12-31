// The rules of every kind of step. A step is done when tick() returns true; m = the running mission (run.js), s = the step from data/missions.
import { clamp, dist2 } from '../core/util.js';
import { t } from '../core/i18n.js';
import { COL } from './marks.js';
import { Scene } from './scene.js';
import { clock } from './panel.js';
const kmh = v => v*3.6, near = (m, r, d, h = 2.4) => m.dist(r) < d && m.level(r) < h, still = P => !P.car && !P.seq && P.alive && !P.hero.rag && !P.up;
/** plays shots and waits for the end */
const film = (m, L) => { m.film = 'on'; m.ms.scene = new Scene(m.ms, L, () => { m.film = 'done'; }); };
/** shots of a conversation: the lines, a question with answers, what follows the answer */
const chat = (s, who) => { const two = ['me', who], L = [{ two, say:s.lines }]; if (s.pick) L.push({ two, pick:s.pick, ask:s.ask, time:s.within }); if (s.then) L.push({ two, say:s.then }); return L; };
export const KIND = {
  /** reach a place; in: a certain vehicle, on:'foot', stop: stand still, live: the goal moves */
  go:{ start(m) { m.nigh = 0; }, tick(m, s, dt) { const P = m.g.player, r = s.r || (P.car ? 4.2 : 1.7); m.ring(s.to, { r, h:P.car ? 2.6 : 1.7 }); m.way(s.to, s); const d = m.dist(s.to), v = P.car?.v; /* close enough counts too for somebody who has stopped beside the ring */ m.nigh = v && !v.bike && s.stop !== false && d < Math.max(11, r*2.1) && v.speed < .7 && (v.input.throttle < .2 || v.speed < .25) ? (m.nigh || 0)+dt : 0; if (d > r+(P.car ? 1.2 : .5) && m.nigh < 1.8 || m.level(s.to) > (s.h || 4)) return false; if (s.on === 'foot' && P.car) { m.tip = [['F', t('m_out')]]; return false; } if (s.on === 'car' && !P.car) return false; return !(s.stop !== false && P.car && P.car.v.speed > (s.stop || 2.2)); } },
  enter:{ tick(m, s) { m.arrow(s.car, COL.friend); m.way(s.car); return m.A[s.car].mine; } },
  leave:{ tick(m) { m.tip = [['F', t('m_out')]]; return still(m.g.player); } },
  /** walk up to somebody and talk; now: start at once; pick: [{ t, set, lines }] */
  talk:{
    start(m, s) { m.film = null; if (s.now) this.open(m, s); }, stop(m) { m.film = null; m.ms.marks.clear('r:goal'); },
    open(m, s) { m.ms.marks.wipe('a:'); m.ms.marks.clear('r:goal'); m.g.route = null; const a = m.A[s.who]; if (a?.p && !a.car) { a.mode = a.mode === 'go' ? 'stand' : a.mode; a.path = null; a.face(m.g.player.pos); } film(m, chat(s, s.who)); },
    tick(m, s) { if (m.film) return m.film === 'done'; m.arrow(s.who); m.ring(s.who, { r:1.3, h:1.1, col:COL.friend }); m.way(s.who, { live:s.live }); if (!near(m, s.who, s.r || 2.4)) return false; if (m.g.player.car) { m.tip = [['F', t('m_out')]]; return false; } if (still(m.g.player)) this.open(m, s); return false; },
  },
  /** zone: [x, z, radius] without traffic */
  scene:{ start(m, s) { if (s.zone) { m.zone = { x:s.zone[0], z:s.zone[1], r:s.zone[2] }; m.ms.zone(1); } film(m, typeof s.shots === 'function' ? s.shots(m) : s.shots); }, stop(m) { m.film = m.zone = null; }, tick(m) { return m.film === 'done'; } },
  /** the phone rings; the words are heard while the game goes on */
  call:{ start(m, s) { m.film = null; m.ms.phone.ring(s.who, () => { m.film = 'on'; m.ms.talk.say(s.lines, () => { m.film = 'done'; m.ms.phone.hang(); }); }); }, stop(m) { m.film = null; m.ms.phone.hang(); }, tick(m, s) { if (s.to) { m.ring(s.to); m.way(s.to); } return m.film === 'done' || !!s.free && !!m.film; } },
  say:{ start(m, s) { m.film = null; m.ms.talk.say(s.lines, () => { m.film = 'done'; }); }, tick(m, s) { return s.free || m.film === 'done'; } },
  wait:{ tick(m, s) { if (s.to) { m.ring(s.to, s); m.way(s.to, s); } return s.until ? !!s.until(m) : m.t >= (s.t || 1); } },
  do:{ tick(m, s) { return s.f ? s.f(m) !== false : true; } },
  pick:{ start(m, s) { m.film = null; m.ms.panel.choose(s.pick.map(o => t(o.t)), i => { const o = s.pick[i]; if (o.set) Object.assign(m.F, o.set); o.f?.(m); m.film = 'done'; if (o.lines) m.ms.talk.say(o.lines); }, s.ask && t(s.ask), { time:s.within }); }, stop(m) { m.film = null; m.ms.panel.shut(); }, tick(m) { return m.film === 'done'; } },
  /** gather things: at: places, thing: what lies there, by car or on foot */
  collect:{
    start(m, s) { m.left0 = s.at.map((a, i) => { const k = 'it'+i; if (s.thing) m.spawn({ [k]:{ thing:s.thing, at:a, up:.02, s:s.size } }); return { a, k }; }); m.n0 = m.left0.length; m.got = 0; },
    stop(m, s) { for (const q of m.left0) m.drop(q.k); m.ms.marks.wipe('r:it'); m.ms.panel.unstat('n'); },
    tick(m, s) { const P = m.g.player, r = P.car ? 3.2 : 1.6; let b = null, bd = 1e9; for (const q of m.left0) { const a = m.at(q.a), d = m.dist(q.a); m.ms.marks.set('r:'+q.k, { shape:'ring', x:a.x, z:a.z, y:a.y, r:P.car ? 2.2 : .9, h:1.2, col:COL.goal }); if (d < bd) { bd = d; b = q; } } m.ms.panel.stat('n', { label:s.label || 'm_found', text:m.got+'/'+m.n0 }); if (!b) return true; m.way(b.a); if (bd < r && m.level(b.a) < 2.5) { m.left0.splice(m.left0.indexOf(b), 1); m.got++; m.ms.marks.clear('r:'+b.k); m.drop(b.k); m.g.sound.play('ui_confirm', { vol:.6 }); if (!P.car) P.hero.an.layer('gest', 'pickup', { once:true, mask:'upper' }); s.on?.(m, m.got, b); } return !m.left0.length; },
  },
  /** lift something with E, carry it, put it down with E */
  carry:{
    start(m) { m.ph = m.load ? 1 : 0; }, stop(m) { m.carry(null); },
    tick(m, s) { const P = m.g.player, to = m.ph ? s.to : s.from; m.ring(to, { r:1.2 }); m.way(to); m.goal(m.ph ? s.goal2 || s.goal : s.goal); if (P.car) { if (m.dist(to) < 9) m.tip = [['F', t('m_out')]]; return false; } if (!near(m, to, s.r || 1.9) || !still(P)) return false; m.tip = [['E', t(m.ph ? 'm_put' : 'm_lift')]]; if (!m.use()) return false; P.hero.an.play('pickup', { fade:.12, rate:1.5, next:'loco' }); m.g.sound.play('jump', { vol:.35, rate:.6 }); if (!m.ph) { m.ph = 1; m.carry(s.gear || 'mi_box'); s.lift?.(m); return false; } m.carry(null); if (s.thing) { const a = m.at(s.to); m.spawn({ [s.as || 'put'+m.i]:{ thing:s.thing, at:[a.x, a.z, a.yaw || 0], solid:s.solid } }); } return true; },
  },
  /** follow somebody without being noticed */
  follow:{ start(m) { m.far = 0; m.meter('sus', { label:'m_notice', v:0, rate:0, col:'#ff6a4d' }); }, stop(m) { m.unmeter('sus'); }, tick(m, s, dt) { const a = m.at(s.who), d = m.dist(s.who); m.arrow(s.who, COL.goal); m.way(s.who, { live:1, col:'#ffb52e' }); const q = m.X.get('sus'); q.v = clamp(q.v+(d < (s.near || 11) ? dt*.30 : -dt*.12)); m.goal(d > (s.lose || 80)*.72 ? 'm_closer' : d < (s.near || 11) ? 'm_tooclose' : s.goal); if (q.v >= 1) { m.fail(s.seen || 'm_seen'); return false; } m.far = d > (s.lose || 80) ? m.far+dt : 0; if (m.far > 5) { m.fail(s.lost || 'm_lostit'); return false; } return s.until ? !!s.until(m, a) : !!a.pilot?.done || a.mode === 'stand' && m.t > 2; } },
  /** catch a vehicle: hits: ram it so often, hold: stay close for so many seconds */
  chase:{
    start(m, s) {
      m.far = 0; m.hits = 0; m.wp = 0; m.idle = 0; m.waits = 0; const a = m.A[s.car], B = m.mem?.i === m.i ? m.mem : null; if (B) { m.wp = B.wp; m.hits = B.hits; a.place(B.put[s.car].x, B.put[s.car].z, B.put[s.car].yaw, 5); } if (s.path) this.go(m, a, s); if (s.hold) m.meter('grip', { label:s.label || 'm_grip', v:B?.grip || 0, rate:0, col:'#8df06a' });
    },
    go(m, a, s) { const P = m.P = m.path(s.path); a.drive(P.slice(Math.min(m.wp, P.length-1)), this.way(m, a, s)); },
    way(m, a, s) { const o = { v:s.v || 17, wild:1, end:8, keep:{ near:14, far:72, ...s.keep, off:() => !!m.home } }; o.then = () => { m.wp = 0; a.drive(m.path(s.path), o); }; return o; },
    stop(m, s) { m.unmeter('grip'); m.ms.panel.unstat('n'); const a = m.A[s.car]; if (a && s.stop !== false) a.stop(); },
    /** what the next attempt has to know: where the chased one was */
    keep(m, s, B) { const a = m.A[s.car], w = a?.c.v, d = m.dist(s.car); if (!w || w.up < .8 || w.fallen || d > 60 || d < 9) return false; B.put[s.car] = { x:a.x, z:a.z, yaw:a.yaw }; B.wp = m.wp; B.hits = m.hits; B.grip = (m.X.get('grip')?.v || 0)*.8; },
    /** enough of it (s.max seconds): the chased one stops waiting and drives to the place where it ends anyway (s.until; without it the chase is over); somebody says so (s.enough) */
    tired(m, s) { const B = m.A[s.car]?.pilot?.o.keep; if (!s.max || m.t < s.max || !B || B.go) return; B.go = true; m.far = -1e9; if (s.enough) m.ms.talk.say(s.enough); if (s.goal2) m.goal(s.goal2); },
    /** the chased one reaches the place where it ends, although the player lies beside the machine */
    away(m, s) { const a = m.A[s.car]; this.tired(m, s); return !!(a && s.until?.(m, a, m.dist(s.car))); },
    tick(m, s, dt) {
      const a = m.A[s.car], d = m.dist(s.car), far = s.lose || 190; m.arrow(s.car, COL.foe); m.way(s.car, { live:1, col:'#ff5a3c' }); m.far = m.far < 0 ? m.far : d > far ? m.far+dt : 0; this.tired(m, s); m.goal(m.far < 0 && s.goal2 ? s.goal2 : d > far*.6 ? 'm_closer' : s.goal); if (m.far > 25) { m.fail(s.lost || 'm_lostit'); return false; } if (!a.pilot && a.c.v && !a.mine && s.path) this.go(m, a, s);
      // the one in front waits for somebody who fell behind, and has an excuse for it
      m.idle = a.pilot?.idle ? m.idle+dt : 0; if (m.idle > 1.6 && s.waits && !m.ms.talk.busy && m.waits < s.waits.length*2) { m.idle = -9; m.ms.talk.say(s.waits[m.waits++%s.waits.length]); }
      const P = s.path && m.P; if (P && m.wp < P.length-1 && dist2(a.x, a.z, P[m.wp][0], P[m.wp][1]) < 30*30) m.wp++;
      if (s.hits) { m.ms.panel.stat('n', { label:s.label || 'm_hits', text:m.hits+'/'+s.hits }); if (m.hits >= s.hits) return true; } if (s.hold) { const q = m.X.get('grip'); q.v = clamp(q.v+(d < (s.near || 15) ? dt/s.hold : -dt*.05)); if (q.v >= 1) return true; } return s.until ? !!s.until(m, a, d) : m.far < 0;
    },
  },
  /** shake off everybody who follows; without a police system the mission brings its own patrol cars */
  lose:{
    start(m, s) { m.safe = 0; m.bust = 0; const H = m.g.heat; m.own = !(s.heat && H?.add); if (!m.own) { const p = m.g.player.pos; H.add(s.heat, 'mission', p.x, p.z); } for (const k of s.cars || []) { const a = m.A[k]; if (!a) continue; a.c.siren = 1; this.hunt(m, s, a); } m.wail = m.own && s.cars?.length ? m.g.sound.loop('siren_yelp_loop', { vol:0 }) : null; },
    hunt(m, s, a) { a.drive([[m.g.player.pos.x, m.g.player.pos.z]], { v:(s.v || 17)*(.6+.4*m.ease), wild:1, end:7 })?.chase(m.ms.me); },
    stop(m, s) { m.wail?.stop(.6); m.wail = null; m.ms.panel.unstat('safe'); for (const k of s.cars || []) { const a = m.A[k]; if (a) { a.stop(); a.c.siren = 0; } } if (!m.own) m.g.heat.clear?.(); },
    tick(m, s, dt) { const P = m.g.player, p = P.pos; if (!m.own && !s.cars?.length) return m.t > 2 && (m.g.heat.level || 0) < .05; let d = 1e9, c = null; for (const k of s.cars || []) { const a = m.A[k]; if (!a) continue; const q = m.dist(k); m.arrow(k, COL.foe); if (q < d) { d = q; c = a; } if (!a.pilot && m.t > 1) this.hunt(m, s, a); } if (!c) return true; m.wail?.vol(clamp(1-d/170)*.5); m.wail?.at?.(c.x, 1, c.z); const hid = d > (s.far || 115) || d > 55 && m.g.phys.cast(p.x, (p.y || 0)+1.4, p.z, (c.x-p.x)/d, 0, (c.z-p.z)/d, d) !== Infinity; m.safe = clamp(m.safe+(hid ? dt/(s.t || 7) : -dt*.14)); m.ms.panel.stat('safe', { label:'m_escape', v:m.safe, col:'#8df06a' }); m.bust = d < 7.5 && (P.car ? P.car.v.speed : P.speed) < 1.6 ? m.bust+dt : 0; if (m.bust > 3.4/m.ease) { m.fail('m_busted'); return false; } if (s.to) { m.ring(s.to); m.way(s.to); } return m.safe >= 1; },
  },
  /** drive or run through gates, alone against the clock or against others */
  race:{
    start(m, s) { m.gate = 0; m.count = s.count === false ? 0 : 3.6; m.place = 1; m.R = (s.rivals || []).map(k => { const a = m.A[k], q = a.drive(m.path(s.gates), { v:s.v || 20, wild:1, end:8, keep:s.keep || { near:26, far:70 }, hold:() => m.count > 0 }); return { k, a, q, i:0 }; }); },
    stop(m) { m.ms.marks.clear('r:next'); m.ms.panel.unstat('n'); m.ms.panel.unstat('pl'); m.ms.hold = false; for (const r of m.R) r.a.stop(); },
    tick(m, s, dt) {
      const G = s.gates; if (m.count > 0) { const b = Math.ceil(m.count-.6); m.count -= dt; m.ms.hold = m.count > 0; const n = Math.ceil(m.count-.6); if (n !== b && n >= 0) { m.g.hud.title(n > 0 ? String(n) : t('m_goo'), '', 700); m.g.sound.play(n > 0 ? 'ui_click' : 'air_horn', { vol:n > 0 ? .8 : .5 }); } }
      const at = m.at(G[m.gate]), nx = G[m.gate+1] && m.at(G[m.gate+1]), r = s.r || (m.g.player.car ? 6.5 : 2.6); m.ring(G[m.gate], { r, h:4.2, col:nx ? COL.goal : COL.job }); if (nx) m.ms.marks.set('r:next', { shape:'ring', x:nx.x, z:nx.z, y:nx.y, r:r*.7, h:2.4, col:COL.next }); else m.ms.marks.clear('r:next'); m.way(G[m.gate]); m.ms.panel.stat('n', { label:'m_gates', text:m.gate+'/'+G.length });
      const prog = (i, x, z) => { const a = m.at(G[Math.min(i, G.length-1)]), p = i ? m.at(G[i-1]) : a, L = i ? Math.hypot(a.x-p.x, a.z-p.z) || 1 : 60; return i-Math.min(1, Math.hypot(a.x-x, a.z-z)/L); }; const me = m.g.player.pos, mine = prog(m.gate, me.x, me.z); let pl = 1; for (const q of m.R) { while (q.i < G.length && dist2(q.a.x, q.a.z, m.at(G[q.i]).x, m.at(G[q.i]).z) < 17*17) q.i++; if (q.i >= G.length && !q.end) q.end = m.t; if (q.i >= G.length || prog(q.i, q.a.x, q.a.z) > mine) pl++; } m.place = pl; if (m.R.length) m.ms.panel.stat('pl', { label:'m_place', text:pl+'/'+(m.R.length+1) });
      if (m.count <= 0 && m.dist(G[m.gate]) < r+1.6 && m.level(at) < 5) { m.gate++; m.g.sound.play('ui_confirm', { vol:.55, rate:1+m.gate*.02 }); s.pass?.(m, m.gate); if (m.gate >= G.length) { if (s.win && pl > s.win) { m.fail('m_notfirst'); return false; } return true; } } return false;
    },
  },
  /** press photos: of: [{ on, min, when, say, h }] one after the other */
  photo:{
    start(m) { m.pi = 0; m.best = []; }, stop(m, s) { m.ms.panel.unstat('n'); if (s.close !== false) m.ms.camera.close(); },
    tick(m, s) { const q = s.of[m.pi]; if (!q) return true; m.ms.panel.stat('n', { label:'m_photos', text:m.pi+'/'+s.of.length }); m.goal(q.goal || s.goal); const C = m.ms.camera; if (typeof q.on === 'string' && m.A[q.on]) m.arrow(q.on, COL.goal); else m.ms.marks.wipe('a:'); if (q.at) { m.ring(q.at, { r:q.r || 2 }); m.way(q.at); } else m.g.route = null; if (!C.on && m.dist(q.at || q.on) < (q.far || 34)) m.tip = [['V', t('m_camera')]]; if (C.on) m.ms.panel.good(C.judge(q, m).ok); return false; },
    /** a picture has been taken */
    shot(m, s, C) { const q = s.of[m.pi]; if (!q) return; const J = C.judge(q, m); if (!J.ok) { m.shots++; m.g.hud.toast(t(J.why), 2200); return; } m.best.push(J.score); (m.pics ||= {})[m.i+':'+m.pi] = J.score; m.pi++; m.ms.keep(q.cap || s.goal); m.g.sound.play('ui_confirm', { vol:.6, delay:.25 }); if (q.say) m.ms.talk.say(q.say); q.f?.(m, J); },
  },
  fight:{ start(m, s) { for (const k of s.who) { const a = m.A[k]; if (a?.p) { a.stay(null); m.g.people.fight(a.p); } } }, stop(m) { m.ms.panel.unstat('n'); }, tick(m, s) { let n = 0; const T = m.g.people.time; for (const k of s.who) { const a = m.A[k]; if (!a || a.out) { m.ms.marks.clear('a:'+k); continue; } n++; m.arrow(k, COL.foe); if (a.p.state === 'walk' && !a.p.foe && !a.p.rag && m.dist(k) < 20 && !(a.p.busy > T)) m.g.people.fight(a.p); } m.ms.panel.stat('n', { label:'m_left', text:String(n) }); return n === 0; } },
  /** wait for a moment of the rally: on = 'speech' | 'react' | 'chant' | 'light' | 'sing' | 'gap' */
  rally:{ start(m) { m.seen = m.ms.moment.n; }, tick(m, s) { const M = m.ms.moment; if (s.to) { m.ring(s.to, s); m.way(s.to, s); if (m.dist(s.to) > (s.r || 1.6)+1) return false; } return M.kind === s.on && (M.n > m.seen || M.t < 3) || m.t > (s.max || 45); } },
  /** changes to a rally evening: loads the crowd behind the title picture */
  evening:{ start(m, s) { m.film = null; const q = s.at && m.at(s.at); m.ms.evening(s.year, { at:q && [q.x, q.z, q.yaw || 0], phase:s.phase, hours:s.at0, quiet:true, keep:s.keep, tag:s.keep && m.M.id }).then(() => { m.film = 'done'; }); }, stop(m) { m.film = null; }, tick(m) { return m.film === 'done'; } },
  /** rhythm: press 1-4 when the mark is in the ring; good hits fill the bar */
  beat:{
    start(m, s) { const n = s.n || 28, d = 60/(s.bpm || 100), k = s.keys || 2, P = s.pattern; m.N = Array.from({ length:n }, (_, i) => ({ t:2.6+(P ? (Math.floor(i/P.length)*4+P[i%P.length][0])*d : i*d), k:P ? P[i%P.length][1] : 1+(i*7+(i>>2))%k })); m.good = 0; m.bt = 0; if (s.loop) m.drum = m.g.sound.loop(s.loop, { vol:.7 }); },
    stop(m) { m.ms.panel.beat(null); m.ms.panel.unstat('beat'); m.drum?.stop(.4); m.drum = null; },
    tick(m, s, dt) { m.bt += dt; const W = .17, L = []; let hit = 0; for (let k = 1; k <= 4; k++) if (m.keys?.[k]) hit = k; m.keys = null; if (hit) { const q = m.N.find(q => !q.hit && !q.miss && Math.abs(q.t-m.bt) < W+.05); if (q && q.k === hit) { q.hit = true; m.good++; m.g.sound.play('ui_click', { vol:.6, rate:[.6,.8,1,1.25][hit-1] }); s.hit?.(m, m.good); } else if (q) { q.miss = true; m.g.sound.play('ui_back', { vol:.4 }); } } for (const q of m.N) { if (!q.hit && !q.miss && m.bt > q.t+W) { q.miss = true; s.miss?.(m); } const x = (q.t-m.bt)/2.2; if (x < 1 && x > -.35) L.push({ x, k:q.k, hit:q.hit, miss:q.miss }); } m.ms.panel.beat(L, t(s.info || 'm_beat')); m.ms.panel.stat('beat', { label:s.label || 'm_together', v:m.good/(m.N.length*(s.need || .6)), col:'#8df06a' }); if (m.bt < m.N.at(-1).t+.6) return false; if (m.good < m.N.length*(s.need || .6)) { m.fail(s.off || 'm_offbeat'); return false; } return true; },
  },
  /** back a truck up to a car and lift it onto the bed with E */
  tow:{ tick(m, s) { const T = m.A[s.with], a = m.A[s.car]; if (!T.mine) { m.arrow(s.with, COL.friend); m.way(s.with); m.goal('m_backin', { car:t(T.name || 'm_car') }); return false; } m.arrow(s.car, COL.goal); m.way(s.car); m.goal(s.goal); const y = T.yaw, bx = T.x-Math.sin(y)*4.6, bz = T.z-Math.cos(y)*4.6, d = Math.hypot(a.x-bx, a.z-bz); m.ms.panel.stat('n', { label:'m_hook', text:d < 40 ? d.toFixed(0)+' m' : '' }); if (d > (s.r || 5.2) || T.speed > 1) return false; m.tip = [['E', t('m_tow')]]; if (!m.use()) return false; m.ms.hoist(T, a); return true; }, stop(m) { m.ms.panel.unstat('n'); } },
};
export { chat, kmh, clock };
