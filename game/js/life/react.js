// Simple answers and witnesses. `minds` answers better: whoever sets e.taken (answer) or e.seen (witnesses) in a listener of 'event' switches these off for that event.
import { hash, dist2 } from '../core/util.js';
const R = Math.random;
/** would this person like it? decided before the motion starts, so that two people can hug at the same moment */
export function will(L, t, v, a, e) {
  if (t === L.me) return true; const p = t.o, by = a === L.me ? 'player' : a.o, M = L.g.minds?.will?.(p, v.id, by); if (typeof M === 'boolean') return M; const T = L.tags(t);
  if ((v.like || 0) < -.2) return p.courage+(p.temper-.5)*.4+(T.has('police') ? .5 : 0) > .5;
  const n = e.n; let s = .66+(by === 'player' ? L.like(p)*.7 : 0)-(p.mood || 0)*.3+(hash(p.id, v.id.length*31+v.id.charCodeAt(0)+v.id.charCodeAt(1))-.5)*.56; if (T.has('angry')) s -= .55; if (T.has('phone')) s -= .12; if (T.has('uniform')) s -= .1; if (n > 2) s -= .13*(n-2); return s > (v.ask ?? .42);
}
const MOVE = { l_joke_yes:'laugh', l_tease_yes:'laugh', l_mimic_yes:'laugh', l_joke_no:'facepalm', l_hug_no:'stop_hand', l_flirt_no:'arms_crossed', l_film_no:'stop_hand', l_photo_yes:'wave_2', l_wave_yes:'wave_1', l_greet_yes:'wave_2', l_way_yes:'point', l_insult_yes:'talk_angry', l_threat_yes:'talk_angry', l_shove_yes:'talk_angry', l_threat_no:'hands_up', l_insult_no:'facepalm', l_complain_yes:'talk_angry', l_give_yes:'laugh', l_call_yes:'wave_1', l_applaud:'wave_2' };
/** the person who was meant says and does something */
export function answer(L, e, v, t, a, said) {
  const p = t.o, kind = v.ans[e.ok ? 0 : 1], g = L.g; if (p.state === 'down' && v.id !== 'help' || p.state === 'crowd' && R() < .4) return; if (!e.ok && /hug|dance|flirt|selfie/.test(v.id)) (t.no ||= new Set()).add(v.id+a.o.id);
  const G = g.present, me = a === L.me, by = me ? 'player' : a.o; g.after(.15, () => { if (!p.gone && p.alive && !p.rag && G.hears(p, G.who(by), 'loud')) G.turn(p, G.who(by), said+2); }); // looks at once, answers when the other one has finished, and only if he is still there
  g.after(Math.max(v.s && !said ? Math.min(1, v.s*.6) : .2, said+.2+R()*.45), () => { if (p.gone || !p.alive || p.rag || p.state === 'down') return; const w = G.who(by), c = MOVE[kind]; if (v.d > 6 && !G.hears(w, p)) { G.turn(p, w, 2); G.sign(p, e.ok ? 'wave_2' : 'shake_head'); return; } const s = L.say(p, kind+' '+(v.say ? v.say.replace(/^(say|l)_/, 're_') : ''), 0, a); if (!s) return; if (c && !(v.duo && e.ok)) L.move(p, c, { arms:1 }); if (me) L.reach_.offer(p, e.ok || (v.like || 0) < 0 ? e.kind : null, s, true);
    if ((v.like || 0) < -.25) hurtful(L, v, p, a, e.ok); });
}
/** what a mean deed leads to */
function hurtful(L, v, p, a, brave) {
  const P = p.P, who = a.o, cop = /^police/.test(p.av.id); if (cop || p.foe) return; const hot = p.temper*.6+(v.k || 0)*.7+(L.like(p) < -.6 ? .35 : 0); if (brave && hot > .92 && R() < .55 && L.g.combat) P.fight(p, who); else if (!brave && v.k > .4) P.flee(p, { x:a.x, z:a.z }, 6+R()*5); else L.stay(p, 4, a);
}
const SEE = { weird:'l_see_weird', dance:'l_see_dance', music:'l_see_music', hug:'l_see_hug', shout:'l_see_shout', spill:'l_see_spill', kick:'l_see_kick', broken:'l_see_spill', break:'l_see_spill', theft:'l_see_theft', blow:'fight_watch', shove:'l_see_shove', trip:'l_see_shove', litter:'l_see_litter', tidy:'l_see_tidy', clean:'l_see_tidy', climb:'l_see_climb', help:'l_see_help', gift:'l_see_help', insult:'l_see_insult', film:'l_see_film', mimic:'l_see_weird', point:null };
/** heads turn, one or two stop, at most one says something */
export function witness(L, e, t, a) {
  const g = L.g, P = g.people, k = e.k || 0, r = e.r || 8; if (k < .12 || !P.near.length) return; const N = []; for (const p of P.near) { if (p === e.who || p === e.to || p.rag || !p.alive || p.gone || p.busy > P.time || p.inCar) continue; const d = dist2(p.x, p.z, e.x, e.z); if (d < r*r) N.push([d, p]); } if (!N.length) return; N.sort((x, y) => x[0]-y[0]); let said = false;
  N.slice(0, 6).forEach(([d, p], i) => { if (R() > .35+k) return; g.after(.15+R()*.6, () => { if (p.gone || p.rag || !p.alive) return; p.lookAt(e.x, e.y+1.2, e.z, 1.5+k*3); if (k > .25 && p.curious > .55 && p.state === 'walk' && R() < k) { P.stop(p, 2.5+k*4, e.x, e.z); if (p.curious > .85 && k > .35) { p.hold('film', 'upper'); p.armsEnd = P.time+5; } } }); if (!said && i < 4 && SEE[e.kind] && p.d2 < 100 && (p.say || 0) < P.time && (L.seenT || 0) < L.time && R() < .3+k*.5) { said = true; L.seenT = L.time+5; g.after(1+R(), () => { if (!p.gone && p.alive && !p.rag) L.say(p, SEE[e.kind]+(a === L.me ? ' you_did' : ''), 0, e.who); }); } });
}
