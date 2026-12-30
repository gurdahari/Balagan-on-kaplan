// What the city remembers of the hero (g.fame). A place = a shop with its room, a floor, else 30 m of street. It keeps what he did there: which deeds, how often, when.
// Whoever belongs to the place (keeper, waiter, office) knows it tomorrow too, whoever saw it knows it as long as he is there, and one in three of the others has heard of it.
// Everything becomes facts for the choice of words (situation.js): now_<deed> what he is doing here, once_<deed> what he did here before, again, longago, regular, told. What was loud enough is told in other places as well (rumor). Lines: data/dialogue/fame.js.
import { hash, dist2, clamp } from '../core/util.js';
import { store } from '../core/i18n.js';
import { PLACE } from '../../data/rooms.js';
const MAX = 120, VISIT = 75, W = s => s.split(' ');
/** verb or happening → the word people keep for it */
export const DEEDS = {}; for (const [k, s] of Object.entries({ dance:'dance dancealone', sing:'music sing', shout:'shout knock rock noise clapalone', rude:'insult threat tease mimic shoo', fight:'blow shove trip hit kick', theft:'theft steal pocket pick', gift:'gift give coin feed treat share', help:'help return returnit heal wake', charm:'compliment flirt hug hugit', joke:'joke', mess:'broken topple spill litter note scribble splash drop', gun:'weapon shot', crash:'crash', sleep:'lie liedown', ground:'ground', film:'film photo selfie', weird:'weird talkto greetit listen peek smell write', horn:'horn', climb:'climb siton pullups', beg:'beg', buy:'buy', clean:'clean tidy bin' })) for (const w of W(s)) DEEDS[w] = k;
/** streets that may be called by their name */
const NAMED = [[/דיזנגוף/, 'בדיזנגוף', 'on Dizengoff'], [/קפלן/, 'בקפלן', 'on Kaplan'], [/אבן גבירול/, 'באבן גבירול', 'on Ibn Gabirol'], [/רוטשילד/, 'ברוטשילד', 'on Rothschild']];
/** how long people talk about it, and whether they were glad: like(d) goes into the tie between the two */
const LOUD = { gun:3, fight:3, theft:3, crash:2.8, dance:2, sleep:2.2, climb:2, sing:1.8, mess:2, help:2.4, weird:2, shout:1.2, rude:1.6, gift:1.8, joke:1, film:.9, charm:.8, horn:.9, beg:1, clean:1.2, ground:1, buy:.4 }, GLAD = { gun:-.7, fight:-.6, theft:-.7, crash:-.4, mess:-.35, rude:-.4, shout:-.15, horn:-.2, help:.5, gift:.4, clean:.35, joke:.2, charm:.15, dance:.12, sing:.08, buy:.12, sleep:-.05 };
/** the body that goes with being recognized */
const BODY = { gun:'hands_up', fight:'stop_hand', theft:'arms_crossed', mess:'talk_what', rude:'arms_crossed', crash:'talk_what', help:'wave_2', gift:'wave_2', dance:'laugh', sing:'laugh', joke:'laugh', climb:'point', sleep:'laugh', weird:'talk_what', film:'stop_hand' };

export class Fame {
  constructor(g, X) {
    this.g = g; this.X = X; const B = store.get('fame', null); this.base = (B?.t || 0)+90; this.B = new Map(B?.L || []); this.key = ''; this.k = 0; this.next = 0; this.tale = 200; this.far = null; this.dirty = 0; this.what = []; g.on('event', e => this.heard(e)); g.fame = this;
  }
  /** minutes of play, over all evenings; a new start of the game counts as another day */
  get now() { return this.base+(this.g.people?.time ?? 0)/60; }
  /** the place of a person, or of the hero */
  here(p) {
    const g = this.g, R = p ? p.home?.R : g.rooms?.at; if (R?.kind) return R.n ? 'r'+R.id : 'u'+(R.unit?.id ?? R.id); const o = p || g.player.pos; let b = null, bd = 49; for (const q of this.X.cell(o.x, o.z)) if (q.u) { const d = dist2(q.u.x, q.u.z, o.x, o.z); if (d < bd) { bd = d; b = q.u; } }
    return b ? 'u'+b.id : `s${Math.round(o.x/30)},${Math.round(o.z/30)}`;
  }
  /** 'in the bank', 'on Dizengoff': how others call the place where it happened */
  word(k) { const g = this.g, P = g.player.pos, W = g.rooms?.where?.('player'), u = W ? null : k[0] === 'u' && this.X.cell(P.x, P.z).find(q => q.u && 'u'+q.u.id === k)?.u, n = W ? [W.he, W.en] : u && PLACE[u.kind]; if (n?.[0]) return ['ב'+n[0], 'at the '+n[1]]; const s = String(g.graph?.streetAt?.(P.x, P.z)?.[0] ?? g.graph?.streetAt?.(P.x, P.z) ?? ''); for (const q of NAMED) if (q[0].test(s)) return [q[1], q[2]]; return ['פה ליד', 'round the corner']; }
  heard(e) {
    const P = this.g.player; if (e.who !== 'player' && e.who !== P) return; if (e.verb === 'apologise') { const E = this.B.get(this.here()); if (E) { E.sorry = this.now; E.over = 0; this.dirty ||= this.now+.5; } return; } const c = DEEDS[e.verb] || DEEDS[e.kind]; if (!c || e.ok === false && !/theft|fight/.test(c) || P.car && c !== 'crash' && c !== 'horn') return; const k = this.here(), t = this.now; let E = this.B.get(k); if (!E) { if (this.B.size >= MAX) this.B.delete(this.B.keys().next().value); this.B.set(k, E = { n:1, v:t, t, d:{}, x:Math.round(P.pos.x), z:Math.round(P.pos.z), w:this.word(k) }); } else { this.B.delete(k); this.B.set(k, E); }
    const q = E.d[c]; if (q) { if (t-q[1] > .15) q[0]++; q[1] = t; } else E.d[c] = [1, t, t]; E.t = t; this.dirty ||= t+.5;
  }
  /** does p know what the hero did here before today's visit? → [entry, how: 2 belongs here, 1 saw it, 0 heard of it] or null */
  knows(p, S) {
    const k = this.here(p), E = this.B.get(k); if (!E) return null; let any = false; for (const c in E.d) if (E.d[c][2] < E.v-.02) { any = true; break; } if (!any) return null;
    if (p.home?.R || p.keeper || p.state === 'post' || S?.has('keeper') && S.has('shop')) return [E, 2]; return hash(p.id ?? 1, k.length*31+k.charCodeAt(k.length-1)) < .34 && !p.animal ? [E, 0] : null;
  }
  /** facts for whoever speaks to the hero */
  facts(S, p) {
    const q = this.far ? [this.far, 0] : p.id === undefined ? null : this.knows(p, S); if (!q) return; const [E, how] = q, all = !!this.far, t = this.now, L = this.what; L.length = 0; for (const c in E.d) { const d = E.d[c]; if (all || d[2] < E.v-.02) L.push([c, LOUD[c]*(.5+.5*Math.exp(-(t-d[1])/600))*(1+.1*Math.min(4, d[0]))]); } L.sort((a, b) => b[1]-a[1]);
    for (let i = 0; i < 2 && i < L.length; i++) S.set('once_'+L[i][0], clamp(.35+L[i][1]*.22-i*.15, .3, 1)); if (E.n > 3) S.set('regular', .5); if (all) return L[0]?.[0]; S.set('again', .4); if (t-(E.p ?? E.v) > 40) S.set('longago', .4); if (!how) S.set('told', .5); return L[0]?.[0];
  }
  /** at the counter: 'no' = after a theft or a fight nothing is sold until he has said sorry here, 'yes' = that has just been forgiven, 'gift' = on the house, once in half an hour, for somebody who is liked here */
  deal(u) {
    const E = this.B.get('u'+u?.id), t = this.now; if (!E) return null; let bad = 0, good = 0; for (const c in E.d) { const a = t-E.d[c][1]; if (/theft|fight|gun|mess/.test(c) && a < 90 && !(E.sorry > E.d[c][1])) bad++; else if (/help|gift|dance|sing|clean/.test(c) && a < 400 && E.d[c][2] < E.v-.02) good++; }
    if (bad) return 'no'; if (E.sorry && !E.over) { E.over = 1; return 'yes'; } if ((good || E.n > 4) && !(t-E.free < 30) && hash(Math.round(t/6), E.n) < .5) { E.free = t; return 'gift'; } return null;
  }
  /** somebody of this place says why: the facts of the place count, whoever speaks */
  why(p, kind) { const g = this.g, E = this.B.get(this.here()), K = g.scape?.talk; this.far = E || null; const l = K?.L.pick([kind], p, K.ctx(p, 'player'), K.V); this.far = null; return l ? K.line(p, l, g.player.sex || 'm', 'player') : 0; }
  /** once per person: what he did here colours what they think of him */
  colour(p, E) { const M = this.g.minds, m = M?.of?.(p); if (!m || m.fame === E.v) return; m.fame = E.v; let v = 0; for (const c in E.d) v += (GLAD[c] || 0)*Math.min(1.5, .7+.2*E.d[c][0]); if (v) M.tie(p, this.g.player, undefined, clamp(v, -.6, .6)); }
  update(dt) {
    if ((this.k -= dt) > 0) return; this.k = .4; const g = this.g, P = g.player, T = g.people?.time ?? 0, t = this.now; if (this.dirty && t > this.dirty) this.save(); const k = this.here(); let E = this.B.get(k);
    if (k !== this.key) { this.key = k; if (E && t-E.t > VISIT/60) { E.n++; E.p = E.t; E.v = t; E.said = 0; this.dirty ||= t+.5; } } if (E) E.t = t; if (T > this.tale) this.rumor(k, t, T); if (!E || E.said || T < this.next || P.car || !P.alive || g.missions?.scene || g.present?.b && !g.focus) return;
    let b = null, bd = 36; for (const p of g.people.near) { if (p.d2 > bd || !p.alive || p.rag || p.scene || p.brain || p.asleep || p.inCar || Math.abs((p.y ?? 0)-P.pos.y) > 2 || p.say > T) continue; const q = this.knows(p); if (!q || !q[1] && Math.sin(p.yaw)*(P.pos.x-p.x)+Math.cos(p.yaw)*(P.pos.z-p.z) < 0) continue; const d = q[1] ? p.d2*.3 : p.d2; if (d < bd) { bd = d; b = p; } }
    if (!b) return; const R = b.home?.R, s = g.life?.say(b, 'again', 0, 'player') || 0; this.next = T+(s ? 45 : 3); if (!s) return; E.said = 1; if (R && R.keeper === b) R.met = true; this.colour(b, E); let top = null, w = 0; for (const c in E.d) if (E.d[c][2] < E.v-.02 && LOUD[c] > w) { w = LOUD[c]; top = c; } const clip = BODY[top]; if (clip && b.state !== 'sit') g.after(.3, () => { if (!b.gone && b.alive && !b.rag) g.present?.sign(b, clip); });
  }
  /** somebody who was not there has heard of it: at most every four minutes, and never before the news can have walked here */
  rumor(k, t, T) {
    this.tale = T+7; const g = this.g, P = g.player, K = g.scape?.talk; if (P.car || !P.alive || g.missions?.scene || g.present?.b || !K) return; let E = null, best = 1.4; for (const [q, F] of this.B) { if (q === k || !F.w || dist2(F.x, F.z, P.pos.x, P.pos.z) > 700*700) continue; for (const c in F.d) { const a = t-F.d[c][1], w = LOUD[c]*Math.exp(-a/60)*(F.told ? .35 : 1); if (a > 1.6 && w > best) { best = w; E = F; } } } if (!E) return;
    for (const p of g.people.near) { if (p.d2 > 20) break; if (!p.alive || p.rag || p.scene || p.brain || p.asleep || p.inCar || p.animal || p.say > T || p.co || hash(p.id ?? 1, 77) > .45 || Math.abs((p.y ?? 0)-P.pos.y) > 2 || Math.sin(p.yaw)*(P.pos.x-p.x)+Math.cos(p.yaw)*(P.pos.z-p.z) < 0) continue;
      this.far = E; const l = K.L.pick(['rumor'], p, K.ctx(p, 'player'), K.V); this.far = null; if (!l) return; const s = K.line(p, [l[0], l[1].replace('%', E.w[0]), l[2].replace('%', E.w[1]), l[3]], 'm', 'player'); if (s) { E.told = 1; this.tale = T+240; this.colour(p, E); } return; }
  }
  save() { this.dirty = 0; store.set('fame', { t:Math.round(this.now), L:[...this.B].map(([k, E]) => [k, { n:E.n, v:+E.v.toFixed(2), t:+E.t.toFixed(2), d:E.d, x:E.x, z:E.z, w:E.w, told:E.told, sorry:E.sorry }]) }); }
}
