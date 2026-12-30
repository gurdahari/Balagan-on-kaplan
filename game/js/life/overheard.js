// What the player hears of the talk of others: a line in the phone ("heard on Dizengoff: ..."), for a while the choice to join in, and the way a story makes afterwards: other people tell it on, a little wrong, until somebody
// asks the one it is about. Facts come from converse.js (event 'fact'); `hero` rows of a thread are what the player can say (docs/MINDS.md "Threads"); a fact with own:1 is private and stays where it is. Saved: the last twenty in save.d.heard
import { TWISTS, ADDED, HEARD } from '../../data/company.js';
import { gender } from '../audio/lines.js';
import { t } from '../core/i18n.js';
import { dist2 } from '../core/util.js';
const R = Math.random, one = L => L[R()*L.length|0], EAR = 6.5, KEEP = 20, OPEN = 45, REST = 40, APP = { he:'נשמע ברחוב', en:'Overheard' }, NONE = { he:'עוד לא שמעת כלום. ללכת לאט ליד אנשים עוזר.', en:'Nothing yet. Walking slowly beside people helps.' };
const ICON = 'M12 3a6 6 0 0 1 6 6c0 4-4 4-4 8a4 4 0 0 1-7 2l1.6-1.3a2 2 0 0 0 3.4-1c0-4 4-4 4-8a4 4 0 0 0-8 0H6a6 6 0 0 1 6-6M12 7a2 2 0 0 1 2 2c0 2-3 2-3 5H9c0-4 3-4 3-5h-2a2 2 0 0 1 2-2';

export class Overheard {
  constructor(g) { this.g = g; g.overheard = this; this.pool = []; this.list = []; this.new = 0; this.C = null; this.till = 0; this.noted = -99; this.wt = 0; this.did = {}; this.stats = { heard:0, joined:0, told:0, back:0, warned:0, deeds:0, known:0 }; g.on('fact', e => this.fact(e)); g.on('event', e => { if (e.who === 'player' && HEARD[e.kind] && e.kind !== 'return') this.saw(e); }); } /* 'return' comes from lost.js, which knows the thing */
  get T() { return this.g.people.time; }
  get L() { return this.g.life; }
  /** a fact has been told somewhere */
  fact(e) {
    if (e.own) return; const g = this.g, P = g.player, q = { id:e.id, he:e.he, en:e.en, t:this.T, C:e.C.id, m:e.C.m, about:e.about, n:0 }; this.pool.push(q); if (this.pool.length > 24) this.pool.shift(); if (e.near > EAR || P.car || !P.alive || g.missions?.busy) return; this.offer(e.C); q.heard = true;
    if (this.list.some(o => o.id === e.id && o.he === e.he)) return; const s = g.graph.streetAt(P.pos.x, P.pos.z), it = { id:e.id, he:e.he, en:e.en, at:s ? { he:s[0], en:s[1] || s[0] } : null, h:+g.sky.hours.toFixed(2) }; this.list.unshift(it); this.list.length = Math.min(this.list.length, KEEP); this.new++; this.stats.heard++; const S = g.missions?.save; if (S?.d) S.d.heard = this.list;
    if (this.T > this.noted) { this.noted = this.T+REST; g.after(1.2, () => { if (!g.missions?.busy) g.missions?.phone?.note({ he:s ? 'נשמע ברחוב '+s[0] : APP.he, en:s ? 'Heard on '+(s[1] || s[0]) : APP.en }, it); }); }
  }
  /** the player did something in front of others: whoever stands nearest tells it on, and later somebody knows him by it */
  saw(e) { let b = null, bd = 18*18; for (const C of this.g.companies?.L || []) if (!C.over && C.near < bd && !C.m.includes(e.to)) { bd = C.near; b = C; } if (b) this.deed(e.kind, b, e.to); }
  deed(kind, C, p, q) { const H = HEARD[kind], me = this.g.scape?.talk?.me, T = this.T; if (!H || !me || (this.did[kind] ?? -999) > T-150) return; this.did[kind] = T; this.stats.deeds++; const f = (s, i) => gender(s.replace('%W', q ? q[2+i] : '').replace('%N', p?.name?.[i] ?? ''), me.sex, 'm'); this.pool.push({ id:'me_'+kind, he:f(H[1], 0), en:f(H[2], 1), t:T, C:C.id, m:C.m, about:me, me:true, good:H[0], n:0 }); if (this.pool.length > 24) this.pool.shift(); }
  // ------------------------------------------------------------------ joining in
  /** for a while those who talk can be spoken to about it */
  offer(C) { if (this.C && this.C !== C) this.close(); this.C = C; this.till = this.T+OPEN; for (const p of C.m) if (!p.life) p.life = { heard:C, acts:(L, t, a) => a === L.me && this.C === C && !C.over ? [JOIN] : [] }; }
  close() { const C = this.C; this.C = null; if (C) for (const p of this.g.people.list) if (p.life?.heard === C) p.life = undefined; }
  /** what the player can say to this: a row of the thread, or something that always fits */
  row(C) { const V = C.conv, th = V?.th, H = th?.hero, L = H ? H.filter(h => (!h.needs || h.needs.every(f => V.facts.has(f))) && !C.done.has(th.id+h.id)) : []; return L.length ? one(L) : null; }
  /** the player says it, one of them answers, then they go on with their talk; seconds */
  join(p) {
    const g = this.g, C = this.C, K = g.scape?.talk, V = C?.conv, me = K?.me, W = g.present; if (!C || C.over || !me) return false; const h = this.row(C), id = V?.th?.id, l = h ? [`${id}.h${h.id}`, h.say[0], h.say[1], {}] : K.L.pick(['say_join_in'], me, K.ctx(me), K.V); if (!l) return false; if (h) C.done.add(id+h.id);
    const q = h?.who && V.cast?.[h.who] || p; if (C.state === 'walk') C.stand(9); W.bind(q, 9, true); for (const m of C.m) W.turn(m, W.me, 3); const s = K.line(me, l, p.sex, p) || 1.5; this.stats.joined++; this.L.move('player', 'talk_neutral_1', { arms:1 });
    g.after(s+.35, () => { if (C.over || q.gone || q.rag) return; const a = h ? [`${id}.h${h.id}r`, h.ans[0], h.ans[1], {}] : K.L.pick(['join_in_yes'], q, K.ctx(q), K.V), e = a && K.line(q, a, 'm', me, { loose:true }) || 1; if (h?.do) g.converse.stage(C, V, q, h.do, e); for (const m of C.m) { this.L.like(m, .06); if (m !== q && R() < .5) g.after(.4+R(), () => { if (!m.gone && !m.rag) m.gesture('laugh', { mask:'upper', fade:.3, once:true }); }); } }); return s;
  }
  // ------------------------------------------------------------------ the story travels
  /** something that was told elsewhere a while ago and that these people can tell each other; never the same one twice to the same company */
  rumour(C) { const T = this.T; let b = null, bs = 0; for (const q of this.pool) { if (T-q.t < 60 || q.n > 3 || q.C === C.id || C.done.has('ru'+q.id) || C.m.includes(q.about)) continue; const s = (q.heard ? 2 : .5)*(.4+R())/(1+q.n); if (s > bs) { bs = s; b = q; } } if (!b || !b.heard && R() < .6) return null; C.done.add('ru'+b.id); b.n++; b.t = T; b.C = C.id; b.m = C.m; this.stats.told++; return this.twist(b); }
  /** on the way one word changes, or something is added */
  twist(q) { const w = q.w ? null : one(TWISTS.filter(w => q.he.includes(w[0]) && q.en.includes(w[2]))); if (w) { q.w = true; q.he = q.he.replace(w[0], w[1]); q.en = q.en.replace(w[2], w[3]); return { id:q.id, he:q.he, en:q.en }; } const a = one(ADDED); return { id:q.id, he:q.he+'. '+a[0], en:q.en+'. '+a[1] }; }
  /** somebody who has heard it meets the one it is about: "sorry, is this you?" */
  back() {
    const g = this.g, W = g.present, T = this.T; if (!W || g.missions?.busy) return; for (const q of this.pool) {
      if (q.me) { if (q.n && !q.asked) this.known(q); continue; }
      const a = q.about; if (!q.n || q.asked || !a || a.gone || a.rag || !a.alive || a.brain || a.d2 > 256 || W.bound(a) || a.co && a.co === g.converse?.loud && a.co.conv?.phase === 'end') continue; let p = null, d = 30; for (const o of g.people.near) { if (o === a || o.brain || o.rag || !o.alive || o.gone || o.scene || o.mission || o.crowd !== undefined || a.co && o.co === a.co || q.m?.includes(o) && q.C === a.co?.id || !/^(walk|watch|stand)$/.test(o.state)) continue; const e = dist2(o.x, o.z, a.x, a.z); if (e < d) { d = e; p = o; } } if (!p) continue;
      q.asked = true; this.stats.back++; const s = W.tell(p, a, 'ru_back'); if (!s) { q.asked = false; return; } const both = s => { for (const [o, e] of [[a, p], [p, a]]) if (/^(walk|watch)$/.test(o.state) && !o.brain) { g.people.stop(o, s, e.x, e.z); o.face = [e.x, e.z]; } }; both(s+.8); W.turn(a, p, 2); g.after(s+.3, () => { const s2 = W.text(p, t(q), a); if (s2) both(s2+1); if (s2) g.after(s2+.3, () => { const s3 = W.tell(a, p, 'ru_back_yes'); if (s3) both(s3+.8); this.L.event('gossip', a.x, a.z, { who:p, to:a, k:.3, r:6 }); if (s3 && a.co?.m.length > 1) g.after(s3+.6, () => { const c = a.co, o = c?.m.find(m => m !== a); if (o && !c.over) g.converse.kind(c, o, 'mm_laugh'); }); }); }); return;
    }
  }
  /** people remember faces: one of those who were told it stands before the one who did it */
  known(q) { const g = this.g, P = g.player, W = g.present; if (P.car || !P.alive || W.b) return; for (const p of g.people.near) { if (p.d2 > 20 || p.brain || p.rag || !p.alive || p.gone || p.scene || p.mission || q.n < 2 && !q.m.includes(p) || !/^(walk|watch|chat)$/.test(p.state) || W.face(p, W.me) > 1) continue; if (!W.may(p)) return; const s = W.tell(p, 'player', q.good ? 'ru_hero_good' : 'ru_hero_bad'); if (!s) continue; q.asked = true; this.stats.known++; this.L.like(p, q.good ? .3 : -.3); W.bind(p, s+4, false); return; } }
  /** the player can tell somebody that the street talks about him */
  warn() { const P = this.g.player; for (const q of this.pool) { const a = q.about; if (q.me || !q.n || !q.heard || q.warned || !a || a.gone || !a.alive || a.life || a.d2 > 100) continue; a.life = { heard:q, acts:(L, t, m) => m === L.me && !q.warned ? [{ id:'tell_talked', he:'לספר שמדברים על זה ברחוב', en:'Say that the street talks about it', d:2.6, best:76, kind:'gossip', k:.3, s:3, run:() => this.warning(q, a) }] : [] }; } }
  warning(q, a) { const g = this.g, K = g.scape?.talk, W = g.present, me = K?.me, l = me && K.L.pick(['say_talked'], me, K.ctx(me), K.V); if (!l) return false; q.warned = true; this.stats.warned++; W.bind(a, 9, true); const s = K.line(me, l, a.sex, a) || 1.5; g.after(s+.35, () => { if (a.gone || a.rag) return; const s2 = this.L.say(a, 'talked_yes', 0, 'player'); this.L.like(a, .12); g.after(s2+1, () => { if (a.life?.heard === q) a.life = undefined; }); }); return s; }
  // ------------------------------------------------------------------
  update(dt) {
    if ((this.wt -= dt) > 0) return; this.wt = 1; if (this.C && (this.C.over || this.T > this.till || this.C.near > 400)) this.close(); if (this.pool.length) { this.back(); this.warn(); }
    if (!this.app) { const M = this.g.missions, p = M?.phone; if (!p?.add) return; this.app = true; if (Array.isArray(M.save?.d?.heard) && !this.list.length) this.list = M.save.d.heard; p.add({ k:'heard', color:'#a5527c', icon:ICON, t:APP, n:() => this.new, f:p => this.page(p) }); }
  }
  page(p) { this.new = 0; const hm = h => String(Math.floor(h)).padStart(2, '0')+':'+String(Math.floor(h%1*60)).padStart(2, '0'); p.push({ title:t(APP), none:t(NONE), list:this.list.map(q => ({ t:t(q), s:q.at ? t(q.at) : '', r:hm(q.h) })) }); }
}
const JOIN = { id:'join_in', he:'להתערב בשיחה', en:'Join in', d:3.2, best:74, s:3, run:(L, t) => L.g.overheard.join(t.o) };
