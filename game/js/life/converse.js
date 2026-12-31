// People who are together talk, as long as somebody is there to hear it: threads of data/dialogue/threads_*.js with a beginning, facts, a conclusion and a deed; in between the short talks of data/dialogue and what
// happened to them today (mind.news). One conversation is loud, the others murmur with their hands. Interrupted is not ended: "where were we". Format: docs/SENSE.md, how it works: docs/MINDS.md
import { HANDS, SILENT, ACTS, DUETS, WORDS, PLACES, WAYS, SAW, REL } from '../../data/company.js';
import { counts } from './company.js';
import { clamp, dist2 } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { gender } from '../audio/lines.js';
const R = Math.random, words = s => s ? s.split(' ') : [], one = L => L[R()*L.length|0], LOUD = 11.5, QUIET = 16, FOLLOW = 7, AGE = p => p.av?.tags?.includes('older') ? 'old' : p.av?.tags?.includes('young') ? 'young' : 'adult', TRAIT = new Set(WORDS.num.split(' '));
/** short talks that suit a tie: one of these tags, none of those */
const PLAIN = new Set(['neutral', 'hitech', 'student', 'tel_aviv_hipster', 'neighbour']);
/** seconds of quiet between two subjects */
const LULL = [20, 40], DAYS = 'sun mon tue wed thu fri sat'.split(' '), MOB = /^(activist|veteran|first_timer|neutral|drummer)/;
/** 'b.kind>.55 !short student' for a cast, the facts so far and the speaker */
const RULE = new Map(), rule = s => { let L = RULE.get(s); if (!L) RULE.set(s, L = words(s).map(t => { const [, no, w, n, op, v] = /^(!?)(?:([abcd])\.)?(\w+)(?:([<>])([\d.]+))?$/.exec(t) || [0, '', 'a', '_', '', '']; return { no:!!no, w, n, op, v:+v }; })); return L; };

export class Converse {
  constructor(g, K) { this.g = g; this.K = K; K.talk = this; g.converse = this; this.T0 = []; this.heard = new Map(); this.loud = null; this.pt = 0; this.tape = new Map(); this.stats = { threads:0, talks:0, days:0, lines:0, cut:0, resumed:0, ended:0, deeds:0, bye:0, asides:0 }; import('../../data/dialogue/index.js').then(m => { this.T0 = m.THREADS || []; }); this.log = []; }
  get T() { return this.g.people.time; }
  mind(p) { return this.g.minds?.of(p) || null; }
  // ------------------------------------------------------------------ which one is heard
  /** the nearest company is loud until another one is clearly nearer; a mission or a scene that speaks comes first */
  choose() {
    const K = this.g.scape?.talk, g = this.g, P = g.player, T = this.T; let b = null, bd = LOUD*LOUD; const l = this.loud, past = l && T > this.till && !(l.fol > FOLLOW) && !l.conv?.must; /* whoever does not follow hears a piece, not the whole story */ const sp = P.car ? Math.abs(P.car.v?.speed || 0) : 0, busy = g.missions?.busy || !P.alive || sp > 4 || g.life?.reach_?.q; if (!busy) for (const C of this.K.L) { if (C.over || C.m.length < 2) continue; const f = this.along(C) > FOLLOW, d = C.near*(C === this.loud ? .35 : f ? .25 : C.state === 'stand' && /^pl_/.test(C.conv?.next) ? .3 : 1); /* who has just come out of a house has something to tell */ if (d < bd && (C === l && !past || C.conv?.must || f || !K || T > K.rest && K.company(C)) && this.free(C)) { bd = d; b = C; } }
    if (l && !busy && !past && !l.over && l.m.length > 1 && l.near < QUIET*QUIET && (l.conv?.on || l.conv?.must || l.fol > FOLLOW || !K || K.company(l)) && (!b || b === l || l.near < 2.2*b.near && l.conv?.on)) b = l; else if (l && b === l) b = null; if (b !== l) { if (l?.conv?.on) this.stats.left = (this.stats.left || 0)+1; if (l) { K?.calm(past ? 14 : 8, 26); l.tellT = T+50+R()*70; l.tell = false; } this.loud = b; this.till = T+9+R()*12; } if (b && g.scape?.talk) g.scape.talk.quiet = T+2.5;
  }
  /** does the player really follow their talk: seconds he has walked along with them or stood there and looked at them. Then nobody asks whether it is their turn: he hears it to the end, and the next one */
  along(C) {
    const P = this.g.player, n = C.near; let on = false; if (n < 32 && !P.car && P.alive) { const p = C.m[0], sp = P.speed || 0; if (C.state === 'walk' && p.v > .3) on = sp > .35 ? (P.vx*Math.sin(p.yaw)+P.vz*Math.cos(p.yaw))/sp > .75 : n < 10; else if (sp < .6) { const D = Math.hypot(p.x-P.x, p.z-P.z) || 1; on = (Math.sin(P.yaw)*(p.x-P.x)+Math.cos(P.yaw)*(p.z-P.z))/D > .3 || n < 5; } }
    return C.fol = on ? Math.min(FOLLOW+5, (C.fol || 0)+.25) : Math.max(0, (C.fol || 0)-.35);
  }
  /** how much of a thread or a short talk is recorded, 0 to 1. In another language nothing is, and it does not matter */
  taped(id, rows) { const V = this.g.scape?.talk?.V, c = this.tape.get(id); if (!V?.rec || lang() !== 'he') return 0; if (c && c[1] === V.rec) return c[0]; let n = 0, k = 0; for (const [r, no] of rows) { n++; if (V.rec[`${id}.${r}${no > 1 ? '_'+no : ''}`]) k++; } const s = n ? k/n : 0; this.tape.set(id, [s, V.rec]); return s; }
  tapedT(q) { const c = this.tape.get(q.id); return c && c[1] === this.g.scape?.talk?.V?.rec ? c[0] : this.taped(q.id, this.rows(q.say).flatMap(g => g.map((r, i) => [r[0], i+1]))); }
  free(C) { if (C.lowT > this.T) return false; for (const p of C.m) if (p.scene || p.crowd !== undefined && !p.co || !p.alive || p.rag) return false; return true; }
  update(dt) {
    if (!(dt > 0)) return; const T = this.T; if ((this.pt -= dt) <= 0) { this.pt = .25; this.choose(); } for (const C of this.K.L) { if (C.over || C.m.length < 2 || C.t_ > T) continue; const n = C.near; if (n > 2500) { C.t_ = T+1+R(); continue; } if (C === this.loud || C.conv?.must) this.turn(C, T); else this.mime(C, T); }
  }
  // ------------------------------------------------------------------ murmur: hands, heads, laughter, no words
  mime(C, T) {
    C.t_ = T+2.2+R()*3.4; if (C.out || C.care || C.near > 900 || this.g.present?.talking(C)) return; const m = C.m, p = m[C.sp = (C.sp ?? -1)+1+(R()*(m.length-1)|0)&3] || m[C.sp = 0], hot = C.tie === 'couple_cross' && R() < .4, fun = R() < .13; if (!fun && C.near < 225 && !p.arms && !p.brain && R() < .3) this.stage(C, null, p, one(hot ? SILENT.hot : SILENT.calm), 2); else this.act(C, p, fun ? HANDS.warm : hot ? HANDS.hot : HANDS.calm, C.t_-T); for (const q of m) if (q !== p) this.act(C, q, fun ? ['laugh'] : hot ? HANDS.hearhot : HANDS.hear, C.t_-T, true); this.look(C, p, C.t_-T);
  }
  /** a motion for somebody who stands, sits or walks */
  act(C, p, L, s, hear) {
    if (p.rag || p.brain && p.state !== 'crowd' || p.gone) return; const c = one(L); if (p.state === 'chat') { if (this.g.people.lib.get(c, p.sex)) p.act(c, { fade:.35 }); return; } if (p.state === 'sit') { const r = R(); if (C.tb) p.hold(hear ? r < .2 ? 'drink' : r < .38 ? 'eat' : r < .7 ? null : c : c, 'arms'); else if (!hear) p.hold(c, 'arms'); else p.hold(null); if (p.group) p.group.t = this.T+8; return; }
    if (p.d2 > 15*15 || p.arms) return; if (hear) { if (R() < .4) p.gesture(R() < .7 ? 'g_nod' : one(HANDS.hear), { mask:'upper', w:.6, fade:.3 }); return; } p.gesture(c, { mask:WAYS[C.way]?.clip && C.m.length === 2 && p.state === 'walk' ? C.m[0] === p ? 'armL' : 'armR' : 'upper', w:.8, fade:.3, once:true });
  }
  /** they look at each other, those who walk only now and then */
  look(C, p, s) { const o = this.to(C, p); for (const q of C.m) { if (q.rag || q.gone) continue; const t = q === p ? o : p; if (!t || q.state === 'walk' && R() < .3) continue; q.lookAt(t.x, (t.y ?? 0)+(t.state === 'sit' ? 1.28 : 1.58), t.z, q.state === 'walk' ? Math.min(s, 1.2+R()*2) : s+.5); } C.talks = p; }
  /** who is spoken to */
  to(C, p) { const V = C.conv, L = C.m; if (V?.last && V.last !== p && L.includes(V.last)) return V.last; return L.find(q => q !== p) || null; }
  // ------------------------------------------------------------------ the loud one
  turn(C, T) {
    const V = C.conv ||= { on:false, G:[], i:0, facts:new Set(), mood:.25, phase:'rest', cast:null, th:null, last:null, end:0, left:0 }; if (V.bye) { if (V.i >= V.G.length) { V.bye(); return; } } else this.see(C, V, T);
    if (C.out || C.care || C.lost?.k || this.g.present?.talking(C) || C.m.some(p => p.join && this.far(C, p) || /flee|fight|down/.test(p.state))) { if (V.on && !V.cut) { V.cut = T; this.stats.cut++; if (this.log.length < 400) this.log.push([T|0, C.id, '#', '', 'cut: '+(C.care ? 'care ' : '')+C.m.map(p => p.state+(p.join ? ' join' : '')+(p.brain ? ' brain '+(p.mindOf?.act?.id || p.mindOf?.act?.k || p.own) : '')+(p.busy > T ? ' busy' : '')).join(', ')]); if (V.end > T-.6 && V.i > 0) V.i--; } C.t_ = T+.4; return; }
    if (C.state === 'crowd' && this.g.present?.noise < .7) { C.t_ = T+.6; return; } // while everybody shouts nobody tells a story
    const w = C.near < 100 && this.g.scape?.talk?.other?.(C.m); if (w) { C.t_ = w+.2; return; } // somebody else is speaking beside the player
    if (V.pend && !V.bye && this.recall(C, V, T)) return;
    if (V.cut) { const s = T-V.cut; V.cut = 0; if (V.on && V.i < V.G.length) { this.stats.resumed++; if (s > 2.6) { const p = V.last || C.m[0]; const q = this.to(C, p) || p, w = V.cast[V.G[V.i][0][1]]; C.t_ = T+this.kind(C, q, w === q ? 'back_to' : 'back_go')+.35; return; } } }
    if (V.i >= V.G.length) { this.onward(C, V, T); return; }
    const g = V.G[V.i++]; let r = null, n = 0; for (const q of g) { const o = q[4]; if (o?.if && !this.is(C, V, o.if, q[1])) continue; const w = o?.if ? 3 : 1; n += w; if (R()*n < w) r = q; } if (!r) { C.t_ = T; return; }
    const p = V.cast[r[1]], o = r[4] || {}; if (!p || p.gone) { C.t_ = T; return; } const s = this.speak(C, V, p, r); if (o.gives) for (const f of words(o.gives)) this.learn(C, V, f, p); if (o.to) { const k = V.G.findIndex(q => q[0][0] === o.to); if (k >= 0) V.i = k; } if (o.do) this.stage(C, V, p, o.do, s); if (V.stop && V.i >= V.stop) { V.stop = 0; C.go(); }
    V.end = T+s; C.t_ = T+s+(o.wait ?? .18+R()*.4); const next = V.G[V.i]?.[0], long = r[2].length > 64; if (next && r[0] !== 'br' && (next[1] === r[1] && R() < .75 || long && R() < .14) && !V.bye) { const q = this.to(C, p); if (q) { V.G.splice(V.i, 0, [['mm', Object.keys(V.cast).find(k => V.cast[k] === q) || 'b', '', '', { kind:o.mood < .15 || o.sad ? 'mm_sad' : /חח|!/.test(r[2]) ? 'mm_laugh mm_yes' : 'mm_go_on mm_yes' }]]); } }
    else if (V.phase === 'say' && R() < .05 && V.i > 2 && !o.sad && !V.th?.only) this.around(C, V, T);
  }
  /** says one row: the words, the hands, the heads; seconds */
  speak(C, V, p, r) {
    const o = r[4] || {}, to = V.cast[o.at] || this.to(C, p), you = to?.sex || 'm', K = this.g.scape?.talk; V.mood += clamp((o.mood ?? (o.sad ? .2 : .32))-V.mood, -.3, .3); p.mood = clamp(V.mood); let s = 2; if (o.kind) { s = this.kind(C, p, o.kind); this.act(C, p, HANDS.hear, s); this.look(C, p, s); return s; }
    let q = r; if (r[2][0] === '%') { q = this.news(C, V, p) || ['', '', 'היה יום ארוך.', 'It was a long day.', {}]; q = [q[0], q[1], q[2], q[3], {}]; q = [r[0], r[1], q[2], q[3], {}, q[0]]; }
    const text = [this.id(V, r, q), this.fill(C, V, q[2], 0), this.fill(C, V, q[3], 1), { shout:V.mood > .78 }]; this.stats.lines++; s = K ? K.line(p, text, you, to, { side:C.state !== 'stand', loose:true, loud:'normal', s:K.V.lasts(text[0]) || .5+gender(text[1], p.sex, you).length*.064 }) || .3 : (p.speak(text[lang() === 'en' ? 2 : 1], 1500+q[2].length*70), 1.5+q[2].length*.07); if (this.log.length < 400) this.log.push([this.T|0, C.id, r[1], p.sex, gender(text[1], p.sex, you), text[0]]);
    const H = o.do && ACTS[o.do]?.[0] ? null : o.sad ? HANDS.sad : V.mood > .7 ? HANDS.hot : V.mood > .45 ? HANDS.warm : HANDS.calm; if (H) this.act(C, p, H, s); for (const m of C.m) if (m !== p) this.act(C, m, o.sad ? HANDS.hearsad : V.mood > .7 ? HANDS.hearhot : V.mood > .45 ? HANDS.hearwarm : HANDS.hear, s, true); this.look(C, p, s); V.last = p; return s;
  }
  id(V, r, q) { return q[5] || `${V.th?.id || 'x'}.${r[0]}${r.n ? '_'+r.n : ''}`; }
  /** one line of a kind of data/dialogue; seconds */
  kind(C, p, k) { const K = this.g.scape?.talk, to = this.to(C, p); let l = K?.L.pick(words(k), p, K.ctx(p, to), K.V); if (!l) return .4; if (C.conv?.mute && C.conv.on) l = [null, ...l.slice(1)]; /* nobody answers aloud to what is only to be read */ if (this.log.length < 400) this.log.push([this.T|0, C.id, '-', p.sex, gender(l[1], p.sex, to?.sex || 'm'), l[0]]); C.talks = p; return K.line(p, l, to?.sex || 'm', to, { side:C.state !== 'stand', loose:true }) || .3; }
  /** names, work and home of those who talk */
  fill(C, V, s, en) { return s.replace(/\{([abcd]):([^{}|]*)\|([^{}|]*)\}/g, (_, w, m, f) => V.cast?.[w]?.sex === 'f' ? f : m).replace(/\{([abcd])(?:\.(\w+))?\}/g, (_, w, f) => { const p = V.cast?.[w]; if (!p) return ''; const L = this.mind(p)?.life; if (!f) return p.name?.[en] ?? p.name ?? ''; if (!L) return en ? 'work' : 'העבודה'; const W = L.work || L.was?.work; return f === 'work' ? W ? en ? W.en : W.he : en ? 'work' : 'העבודה' : f === 'firm' ? W?.firm?.[en] || (en ? 'work' : 'העבודה') : f === 'home' ? en ? L.home.en : L.home.he : f === 'job' ? (en ? L.J.en : L.J.he).split('|')[L.f && /\|/.test(en ? L.J.en : L.J.he) ? 1 : 0] : ''; }); }
  news(C, V, p) { const m = this.mind(p), n = m?.news; if (!n) return null; const L = this.g.scape?.talk?.L.L['cl_'+n.id]; C.done.add('news'+n.id+p.id); m.tags.delete('news'); if (!L?.length) return null; const l = one(L); return [l[0], '', l[1], l[2]]; }
  /** a condition: traits and feelings of somebody, a fact that has been told, a word about his life */
  is(C, V, s, me) {
    for (const t of rule(s)) { const p = V.cast[t.w || me], m = p && this.mind(p); let y; if (t.op) { const v = m && TRAIT.has(t.n) ? m[t.n] : .5; y = t.op === '>' ? v > t.v : v < t.v; } else y = V.facts.has(t.n) || C.known.has(t.n) || this.word(C, p, m, t.n); if (y === t.no) return false; } return true;
  }
  /** is this word true for somebody: what he is, how he lives, what happened today, what it is like outside */
  word(C, p, m, n) {
    const L = m?.life, h = L?.J?.home; switch (n) {
      case 'badnews': case 'goodnews': case 'funnynews': return m?.news?.k === n && !C.done.has('news'+m.news.id+p.id); case 'night': return !!this.g.sky.isNight; case 'rain': return this.g.sky.rain > .3; case 'old': case 'young': case 'adult': return AGE(p) === n; case 'man': return p.sex === 'm'; case 'woman': return p.sex === 'f';
      case 'walk': case 'sit': return C.state === n; case 'renter': return h === 'flat' || h === 'shared'; case 'owner': return h === 'house'; case 'single': return L ? L.love === 'single' : !!m?.tags.has(n); case 'honest': return !!m && (m.tags.has(n) || m.lawful+m.kind > 1.1); case 'broke': return (m?.purse ?? L?.purse ?? 200) < 60;
      default: return counts(C.tie, [n]) || L?.job === n || m?.role === n || !!m?.tags.has(n); }
  }
  /** a fact is known now: to those who are here, and to whoever listens */
  learn(C, V, f, p) { V.facts.add(f); const F = V.th?.facts?.[f]; if (!F) return; const k = V.th.id+'.'+f; if (C.known.has(k)) return; C.known.add(k); const he = gender(this.fill(C, V, F.he, 0), V.cast.a?.sex, V.cast.b?.sex), en = this.fill(C, V, F.en, 1); (C.facts ||= []).push({ id:k, he, en, cast:{ ...V.cast } }); this.g.emit('fact', { id:k, he, en, C, p, about:F.of ? V.cast[F.of] : V.cast.a, own:F.own, x:p.x, z:p.z, near:Math.sqrt(p.d2) }); }
  // ------------------------------------------------------------------ stage directions
  stage(C, V, p, d, s) {
    V ||= C.conv || {};
    for (const k of words(d)) { const A = ACTS[k]; if (!A) { const q = this.to(C, p); if (q) { const t = C.duet(p, q, k); if (t) C.t_ = Math.max(C.t_, this.T+t); } continue; } if (A[1] === 's') { if (C.state === 'walk' && !C.lost?.k) { C.stand(16); V.stop = V.i+3; } continue; } if (A[1] === 'g') { C.go(); V.stop = 0; continue; }
      if (A[1] === 'b' && p.state !== 'sit') { if (C.state === 'walk') { C.stand(A[2]+1.5); V.stop = Math.max(V.stop || 0, V.i+1); } this.g.after(.45, () => { if (!p.gone && !p.rag && /watch|chat/.test(p.state)) { p.act(A[0], { fade:.3 }); this.g.after(A[2], () => { if (!p.gone && p.pose === A[0]) p.act(p.state === 'chat' ? 'listen' : null, { fade:.35 }); }); } }); } else p.gesture(A[0], { mask:'upper', fade:.25, once:true }); }
  }
  /** something has happened in front of them (SAW): a word about small things at once; what has weight takes their breath, V.pend keeps it until they are a little away from it */
  see(C, V, T) {
    const t = this.g.minds?.t, s0 = V.sawT; if (t === undefined) return; V.sawT = t; if (s0 === undefined) return; let b = null, who = null, e = null; for (const p of C.m) { const M = this.mind(p), q = M?.seen, w = q && SAW[q.kind]; if (!w || M.seenT <= s0 || t-M.seenT > 40 || b && w.w <= b.w || C.m.some(o => q.who?.p === o || q.to?.p === o)) continue; b = w; who = p; e = q; }
    if (!b || b.w < 2 && (C.state === 'crowd' || (V.light || 0) > T || V.pend) || V.pend && V.pend.b.w >= b.w || V.sawK === b.k && T-V.sawAt < 90 || R() > b.c) return; V.sawK = b.k; V.sawAt = T; const o = this.to(C, who) || C.m.find(p => p !== who); if (!o) return; this.stats.saw = (this.stats.saw || 0)+1; this.note(C, 'saw: '+b.k);
    if (b.w >= 2) { if (b.w < 3 && !this.said_(C, b, T)) return; V.pend = { b, t:T, x:e.x, z:e.z, y:e.raw?.y ?? who.y ?? 0 }; return; }
    V.light = T+50; const w = n => Object.keys(V.cast || {}).find(c => V.cast[c] === n) || 'a'; if (V.on && V.phase === 'say') V.G.splice(V.i, 0, [['see', w(who), '', '', { kind:b.say[0] }]], [['mm', w(o), '', '', { kind:'mm_yes mm_laugh mm_no_way' }]], [['mm', w(V.last === who ? o : who), '', '', { kind:'back_to' }]]); else if (!V.on) { const s = this.kind(C, who, b.say[0]); C.t_ = T+s+4+R()*3; this.g.after(s+.3, () => { if (!C.over && !o.gone && !o.rag && this.loud === C) this.kind(C, o, 'mm_yes mm_laugh'); }); }
  }
  /** the thread for it that nobody has played in the last half hour */
  said_(C, b, T) { return this.T0.find(q => b.say.includes(q.id) && !C.done.has(q.id) && !(T-this.heard.get(q.id) < 1800)); }
  /** when it is behind them they speak of it: after something heavy the old subject is over, otherwise it waits. true = no other word now */
  recall(C, V, T) {
    const { b, t, x, y, z } = V.pend, p = C.m[0], big = b.w >= 3, near = dist2(p.x, p.z, x, z) < (big ? 81 : 25), a = T-t; if (a < (big ? 7 : 3) || near && a < (big ? 40 : 11)) { if (V.on && !V.cut) V.cut = T; if (near) for (const q of C.m) if (R() < .5) q.lookAt(x, y+1, z, 1.2); C.t_ = T+.8; return true; }
    V.pend = null; const n = this.said_(C, b, T), c = n && this.cast(C, n); if (!c && !big) return false; V.held = V.on && !big && V.phase !== 'rest' && !V.held ? { th:V.th, cast:V.cast, facts:V.facts, G:V.G, i:V.i, phase:V.phase, fin:V.fin } : null; if (V.stop) { V.stop = 0; C.go(); } V.cut = 0; V.next = null;
    if (!c) { V.on = false; V.phase = 'rest'; V.lull = T+LULL[1]; C.t_ = T+4; return true; } C.done.add(n.id); this.heard.set(n.id, T); C.last_ = 'saw'; this.open(C, V, n, c[0], this.rows(n.say), 1); return true;
  }
  note(C, s) { if (this.log.length < 400) this.log.push([this.T|0, C.id, '#', '', s]); }
  /** something near them is worth a word: then "where were we" */
  around(C, V, T) {
    const p = C.m[R()*C.m.length|0], o = this.sight(C, p); if (!o) return; const w = n => Object.keys(V.cast).find(c => V.cast[c] === n) || 'a', q = this.to(C, p); V.G.splice(V.i, 0, [['see', w(p), '', '', { kind:o.k }]], [['mm', w(q), '', '', { kind:'mm_yes mm_laugh' }]], [['mm', w(V.last === p ? q : p), '', '', { kind:'back_to' }]]); this.point(C, o);
  }
  /** what p can see now that is worth a word, everything once: { k, at } or null */
  sight(C, p) { const g = this.g; let k = null, at = null; for (const a of g.life?.animals || []) if (dist2(a.x, a.z, p.x, p.z) < 36 && !C.m.includes(a.owner)) { k = 'see_dog'; at = a; break; } if (!k) for (const c of g.cars?.active || []) if (/scooter|bike|moped/.test(c.type) && dist2(c.x, c.z, p.x, p.z) < 64 && Math.abs(c.v?.speed || 0) > 3) { k = 'see_scooter'; at = c; break; } if (!k && g.rally?.on && g.rally.stage && C.state !== 'crowd' && dist2(g.rally.stage.x, g.rally.stage.z, p.x, p.z) < 420*420 && R() < .5) { k = 'see_rally'; at = { x:g.rally.stage.x, y:p.y, z:g.rally.stage.z }; } if (!k && C.state === 'walk') g.life?.find.units(p.x, p.z, 4.2, t => { if (!k && !/bank|office|health/.test(t.o.u?.kind || '')) { k = 'see_price'; at = t; } }); if (!k || (C.seen_ ||= new Set()).has(k)) return null; C.seen_.add(k); this.stats.asides++; return { k, at }; }
  point(C, o) { if (o.at) this.g.after(.6, () => { for (const m of C.m) if (!m.gone) m.lookAt(o.at.x, (o.at.y ?? 0)+(o.k === 'see_dog' ? .4 : 1.3), o.at.z, 2.6); }); }
  /** between two subjects they are quiet for a while: a look round, a hand in the hair, a word about what is there */
  lull(C, V, T) {
    const p = C.m[R()*C.m.length|0], q = this.to(C, p); C.t_ = T+4+R()*4; if (!p || p.gone || p.rag) return; if (V.saw !== V.count && R() < .4) { V.saw = V.count; const o = this.sight(C, p); if (o) { const s = this.kind(C, p, o.k); this.point(C, o); this.g.after(s+.3, () => { if (!C.over && q && !q.gone && !q.rag && this.loud === C) this.kind(C, q, 'mm_yes mm_laugh'); }); C.t_ = T+s+4+R()*3; return; } }
    if (R() < .35 && q) p.lookAt(q.x, (q.y ?? 0)+1.5, q.z, 1.4); else if (!p.arms && p.d2 < 200) this.stage(C, V, p, one(['hair', 'think', 'look']), 2);
  }
  /** a word between two rows, for instance because somebody listens; then the row that was cut comes again */
  aside_(C, p, kind) { const V = C.conv; if (!V?.on) return; C.t_ = this.T+this.kind(C, p, kind)+.6; }
  /** they do not want to be heard: they go on, and speak low for a while */
  away(C) { C.lowT = this.T+25; if (C.state === 'stand') C.walkOn(); else if (C.state === 'walk') { C.go(); C.goal = this.K.goal(C.m[0]); } }
  // ------------------------------------------------------------------ one thread after the other
  /** rows with the same name are variants */
  rows(L) { const G = []; let g = null; for (const r of L) { if (g && g[0][0] === r[0]) { r.n = g.length+1; g.push(r); } else G.push(g = [r]); } return G; }
  onward(C, V, T) {
    if (V.phase === 'say') { const e = this.finish(C, V); if (e) { V.phase = 'end'; V.fin = e; V.G = this.rows(e.say || []); V.i = 0; C.t_ = T; return; } V.phase = 'rest'; V.lull = T+12+R()*18; }
    if (V.phase === 'end') { const e = V.fin; V.phase = 'rest'; V.on = false; this.stats.ended++; if (e.fact) this.learn(C, V, e.fact, V.cast.a); if (C === this.loud && V.th?.facts) this.told[V.th.id] = { t:Math.round(Date.now()/1000), d:this.day, f:[...V.facts].map(f => V.th.id+'.'+f) }; V.next = e.next || null; const s = this.deeds(C, V, e.do || []); C.t_ = T+s+3+R()*3; if (V.held) { Object.assign(V, V.held, { on:true, held:null, cut:T-5, last:null }); return; } V.lull = V.next ? 0 : T+s+LULL[0]+R()*(LULL[1]-LULL[0]); return; }
    V.on = false; if (V.stop) { V.stop = 0; C.go(); } if (V.lull > T) { this.lull(C, V, T); return; } this.begin(C, V, T);
  }
  /** the conclusion: what fits the facts, the characters and the moment */
  finish(C, V) { const E = V.th?.ends; if (!E) return null; let b = null, n = 0; for (const e of E) { if (e.needs && !e.needs.every(f => V.facts.has(f)) || e.if && !this.is(C, V, e.if, 'a')) continue; const w = (e.w ?? 1)*(e.if ? 2.2 : 1); n += w; if (R()*n < w) b = e; } return b || E.find(e => !e.if && !e.needs) || E[E.length-1]; }
  place(C) { return C.state === 'sit' ? C.bench ? 'bench' : /^(bar|wine)$/.test(C.tb?.kind) ? 'bar' : 'cafe' : C.m[0].state === 'crowd' ? 'rally' : 'street'; }
  /** who can play a, b and c: every order is tried, the best wins */
  cast(C, t) {
    const n = t.n || 2, m = C.m.filter(p => !p.gone && p.alive); if (n > m.length) return null; let best = null, bs = -1; const go = (L, left) => { if (L.length === n) { const V = { cast:{ a:L[0], b:L[1], c:L[2], d:L[3] }, facts:new Set() }; let s = R(); if (t.sex) for (let i = 0; i < n; i++) { const x = typeof t.sex === 'string' ? t.sex : t.sex[i]; if (x && x !== L[i].sex) return; } if (t.cast) for (const w in t.cast) if (!this.is(C, V, t.cast[w], w)) return; if (t.like) for (const w in t.like) if (this.is(C, V, t.like[w], w)) s += 1.2; if (s > bs) { bs = s; best = V.cast; } return; } for (const p of left) go([...L, p], left.filter(q => q !== p)); }; go([], m); return best ? [best, bs] : null;
  }
  /** what the player has heard to its end, with its facts; part of the saved game, so that a story can go on another day (`after`) */
  get told() { const d = this.g.missions?.save?.d; return d ? d.told ||= {} : this.told_ ||= {}; }
  get day() { return this.g.rally?.on ? 6 : this.g.life?.day ?? 4; }
  /** another day, or at least twenty minutes later */
  later(t) { const o = this.told[t.after]; return !!o && (o.d !== this.day || Date.now()/1000-o.t > 1200); }
  /** fri = Friday until eight in the evening, sat = from Friday evening to Saturday evening */
  today(t, h) { const d = this.day; return t.day.some(k => k === 'fri' ? d === 5 && h < 20 : k === 'sat' ? d === 5 && h >= 18 || d === 6 && h < 20.5 : k === DAYS[d]); }
  fits(C, t, where, h) { if (!counts(C.tie, t.tie) || t.after && !this.later(t) || t.day && !this.today(t, h) || t.needs && !t.needs.every(f => C.known.has(f) || t.after && this.told[t.after].f.includes(f)) || t.where && !t.where.includes(where) || t.era && t.era !== (this.g.rally?.on ? this.g.rally.R?.era : 2026)) return false; if (t.age && !C.m.slice(0, t.n || 2).every(p => t.age.includes(AGE(p)))) return false; if (t.hour) { const [a, b] = t.hour; if (a < b ? h < a || h > b : h < a && h > b) return false; } return true; }
  begin(C, V, T) {
    const where = this.place(C), h = this.g.sky.hours, had = V.count = (V.count || 0)+1; let t = null, c = null, bs = -1; if (V.next) { const n = this.T0.find(q => q.id === V.next); V.next = null; const q = n && !C.done.has(n.id) && this.cast(C, n); if (q) { t = n; c = q[0]; } }
    if (!t && C.last_ !== 'rumour' && R() < .3) { const r = this.g.overheard?.rumour(C); if (r) { const m = R() < .5 ? C.m : [...C.m].reverse(), k = (id, w, kind) => [[id, w, '', '', { kind }]]; C.last_ = 'rumour'; this.stats.rumours = (this.stats.rumours || 0)+1; this.open(C, V, { id:'rumour' }, { a:m[0], b:m[1], c:m[2], d:m[3] }, [k('u1', 'a', 'ru_open'), k('u2', 'b', 'mm_go_on'), [['u3', 'a', r.he+'.', r.en+'.', { mood:.4 }]], k('u4', 'b', 'ru_react'), k('u5', 'a', 'ru_end')], 1); return; } }
    const B = this.g.scape?.talk?.L.mind, near = !t && !!B?.V, S = near ? B.X.of(C.m[0], C.m[1] || null, {}) : null; if (near) B.middle(S); /* a subject that belongs to this place and hour comes sooner */
    if (!t) for (const q of this.T0) { if (q.only || C.done.has(q.id) || !this.fits(C, q, where, h)) continue; const a = this.heard.get(q.id); if (a !== undefined && T-a < 5400) continue; const k = this.cast(C, q); if (!k) continue; const s = (q.w ?? 1)*(.35+R())*(1+k[1]*.25)*(q.news ? 1.5 : q.after ? 1.8 : 1)*(a !== undefined ? .2 : this.told[q.id] ? .35 : 1)*(near ? B.begins(q.id, S) : 1)*(C === this.loud ? .1+this.tapedT(q)*3 : 1); if (s > bs) { bs = s; t = q; c = k[0]; } }
    const K = this.g.scape?.talk, live = C === this.loud && !!K?.V.rec && lang() === 'he', mute = live && !(t && this.tapedT(t) > .8) && !(t && C.last_ === 'talk' && C.fol > FOLLOW); /* what is recorded comes first; whoever stays with them gets their long story after it, to be read */ if (K && (mute || (!t || !t.news && R() < .25) && C.last_ !== 'talk')) { const k = mute && this.aside(C, K, where, true) || (!t || !t.news && R() < .25) && C.last_ !== 'talk' && this.aside(C, K, where); if (k) { const L = 'abcd', cs = {}; k.order.forEach((p, i) => cs[L[i]] = p); C.done.add(k.id); this.heard.set(k.id, T); C.last_ = 'talk'; this.stats.talks++; this.open(C, V, { id:k.id }, cs, k.lines.map((l, i) => [[String(i), L[l[0]], l[1], l[2], l[3] || {}]]), had); return; } }
    C.last_ = 'thread'; if (t?.after) for (const f of this.told[t.after]?.f || []) C.known.add(f); if (!t) { C.t_ = T+4+R()*6; this.mime(C, T); return; } C.done.add(t.id); this.heard.set(t.id, T); t.news ? this.stats.days++ : this.stats.threads++; this.open(C, V, t, c, this.rows(t.say), had);
  }
  /** too far from the others to talk */
  far(C, p) { for (const q of C.m) if (q !== p && dist2(q.x, q.z, p.x, p.z) < 18) return false; return true; }
  /** one of the short talks of data/dialogue (TALKS) that suits who they are to each other (`rel` of the talk or REL) */
  aside(C, K, where, rec) {
    const n = C.m.length, e = this.g.rally?.on ? this.g.rally.R?.era : 0, night = this.g.sky.isNight; let b = null, bs = 0; for (const T of K.L.talks) {
      if (T.who.length > n || this.taped(T.id, T.lines.map((l, i) => [i, 1])) < .8 && rec || T.camp && !(where === 'rally' && T.camp.every(c => !c || c === C.m[0].camp)) || T.era && T.era !== e || T.who.some(w => !PLAIN.has(w) && !(where === 'rally' && MOB.test(w))) || C.done.has(T.id) || this.heard.has(T.id) || T.hour && (T.hour === 'night') !== night || !/^(street|window|queue)$/.test(T.where) && T.where !== where && !(where === 'cafe' && T.where === 'restaurant')) continue; if (!(where === 'rally' && T.where === where)) { const r = T.rel || REL[T.id]; if (!r || !counts(C.tie, r)) continue; }
      const left = [...C.m], o = []; for (let i = 0; i < T.who.length; i++) { const s = T.sex?.[i], a = T.age?.[i], j = left.findIndex(p => (!s || s === 'any' || s === p.sex) && (!a || a === 'any' || (a === 'old') === (AGE(p) === 'old'))); if (j < 0) break; o.push(left.splice(j, 1)[0]); } if (o.length < T.who.length) continue; const s = R(); if (s > bs) { bs = s; b = { id:T.id, order:o, lines:T.lines }; } } return b;
  }
  open(C, V, t, cast, G, had) { V.mute = lang() === 'he' && !!t.id && (t.say ? this.tapedT(t) : this.tape.get(t.id)?.[0] ?? 1) < .5; V.th = t; V.cast = cast; V.facts = new Set(); V.G = had > 1 ? [[['br', G[0][0][1], '', '', { kind:t.ends ? 'br_new' : 'br_by_the_way' }]], ...G] : [...G]; V.i = 0; V.on = true; V.phase = 'say'; V.last = null; C.t_ = this.T+(had > 1 ? .8+R()*1.6 : .1); }
  // ------------------------------------------------------------------ goodbyes, after a fall
  /** they part with a reason, a plan and a last word; true = it is taken care of */
  bye(C) {
    if (C.near > 34*34 || C.m.length < 2) return false; const V = C.conv ||= { G:[], i:0, facts:new Set(), mood:.3 }; if (V.on && V.phase === 'say' && V.i < V.G.length && C === this.loud && V.i > 2) { C.parting = false; C.until = this.T+20; return true; } this.stats.bye++;
    const [p, q] = R() < .5 ? C.m : [C.m[1], C.m[0]], L = { a:p, b:q, c:C.m[2], d:C.m[3] }, hug = /couple/.test(C.tie) ? 'kiss' : /best|sisters|friends|flatmates|parent/.test(C.tie) ? R() < .6 ? 'hug' : 'five' : /army|brothers|band|study/.test(C.tie) ? R() < .5 ? 'five' : 'shake' : /date|met/.test(C.tie) ? R() < .4 ? 'hug' : 'shake' : /boss|colleagues/.test(C.tie) ? 'shake' : null; C.stand(60); V.th = { id:'bye' }; V.cast = L; V.on = true; V.phase = 'bye'; V.i = 0; V.cut = 0; C.t_ = this.T+1; const k = (w, kind) => [['bye', w, '', '', { kind }]]; V.G = C === this.loud ? [k('a', 'bye_reason'), k('b', 'bye_plan'), k('a', 'bye_last'), k('b', 'bye_last')] : []; if (C !== this.loud) V.must = false; C.conv.must = true; V.bye = () => { V.bye = null; V.on = false; const s = hug ? C.duet(p, q, hug) : 0; for (const m of C.m) m.bye = this.T; this.g.after(s+.4, () => { C.go(); if (!C.over) C.split(); }); C.t_ = this.T+99; }; return true;
  }
  /** after a fall they ask, and then it goes on where it stopped */
  after(p, C) { const q = C.m.find(q => q !== p && !q.rag); if (!q || C.near > 400) return; C.stand(7); this.g.after(.8, () => { if (C.over || p.gone) return; const s = this.kind(C, q, 'co_ok'); this.g.after(s+.3, () => { if (!C.over && !p.gone) this.kind(C, p, 'co_fine'); }); }); C.t_ = this.T+7; }
  // ------------------------------------------------------------------ what comes of it
  /** the deeds of a conclusion, one after the other; seconds */
  deeds(C, V, L) { let t = 0; for (const [w, v, x] of L) { const A = /both|all/.test(w) ? C.m : [V.cast[w]].filter(Boolean); this.stats.deeds++; this.g.after(t, () => { if (!C.over && A.length) this.deed(C, V, A, v, x); }); t += v in LONG ? LONG[v] : 2.4; } return t; }
  deed(C, V, A, v, x) {
    const p = A[0], q = V.cast[x] || this.to(C, p), g = this.g, L = g.life, hold = (o, c, s, m = 'upper') => { o.hold(c, m); g.after(s, () => { if (!o.gone && o.arms === c) { o.hold(null); o.arms = null; o.mv = -1; } }); }, pair = k => q && q !== p ? C.duet(p, q, k) : 0, near = (r, f) => { let b = null, bd = r*r; for (const o of g.people.near) { if (C.m.includes(o) || !o.alive || o.rag || o.brain || o.gone || o.say > this.T || !/^(walk|watch|chat|stand|sit)$/.test(o.state) || f && !f(o)) continue; const d = dist2(o.x, o.z, p.x, p.z); if (d < bd) { bd = d; b = o; } } return b; };
    switch (v) {
      case 'go': C.head(x) || C.go(); break; case 'bus': case 'join': C.head(v === 'join' ? 'rally' : 'bus') || C.go(); break; case 'back': C.back(); break; case 'sit': C.head('bench') || C.stand(8); break; case 'buy': C.head(x in PLACES ? x : 'shop', { who:p }) || C.go(); break;
      case 'part': C.until = 0; break; case 'wait': C.stand(+x || 6); break; case 'slow': C.go(); C.slow = .72; g.after(45, () => { C.slow = 1; }); break; case 'run': case 'race': C.go(); C.slow = 2.6; g.after(5, () => { C.slow = 1; }); break; case 'leave': { const S = g.rally?.stage; if (C.state === 'crowd') { if (S) for (const m of C.m) g.minds?.K?.away?.(m, S.x, S.z); break; } C.goal = S ? { x:p.x*2-S.x, z:p.z*2-S.z } : null; C.go(); break; }
      case 'call': case 'ambulance': case 'police': this.phone(C, p, v === 'call' ? 'call_open call_mid call_mid call_end' : v === 'police' ? 'call_police call_end' : 'call_help call_end'); break;
      case 'transfer': case 'message': hold(p, 'phone_text', 3.4, 'arms'); if (v === 'transfer') g.after(3, () => { if (p.d2 < 100) g.sound.play('coins', { vol:.35 }); if (q && q !== p && !q.gone) { q.lookAt(p.x, (p.y ?? 0)+1.2, p.z, 1); hold(q, 'phone_text', 2, 'arms'); } }); break;
      case 'photo': C.stand(5); C.talks = p; g.after(.7, () => { if (p.gone || p.rag) return; for (const m of C.m) if (m !== p) { m.lookAt(p.x, (p.y ?? 0)+1.6, p.z, 3); this.act(C, m, ['laugh', 'wave_1', 'hands_up'], 2.4); } p.gesture('take_picture', { mask:'upper', fade:.25, once:true }); g.after(1.7, () => { if (p.d2 < 200) g.sound.play('camera.shutter', { vol:.35 }); }); }); break;
      case 'film': C.stand(6); hold(p, 'film', 5.5); break; case 'search': this.stage(C, V, p, 'bag', 3); break; case 'lend': case 'giveback': case 'share': pair('give'); break; case 'swap': g.after(pair('give')+.2, () => { if (!C.over && q) C.duet(q, p, 'give'); }); break; case 'bet': pair('shake'); break;
      case 'apologise': this.stage(C, V, p, 'heart', 1); g.after(1.1, () => { if (!C.over) pair(/boss|colleagues|neighbours|date|met/.test(C.tie) ? 'shake' : 'hug'); }); break; case 'hide': p.gesture('hands_mouth', { mask:'upper', fade:.2, once:true }); p.lookAt(p.x-Math.sin(p.yaw)*4, (p.y ?? 0)+.6, p.z-Math.cos(p.yaw)*4, 3); break;
      case 'follow': { const o = near(26, o => o.state === 'walk' && !o.co); if (o) { C.goal = { get x() { return o.x; }, get z() { return o.z; }, on:true }; C.slow = 1.2; g.after(22, () => { C.slow = 1; if (C.goal?.on) C.goal = null; }); } C.go(); break; }
      case 'ring': { let D = null, bd = 1e9; L?.find.entrances(p.x, p.z, 22, t => { const d = dist2(t.x, t.z, p.x, p.z); if (d < bd) { bd = d; D = t; } }); if (D) C.to_({ kind:'ring', x:D.x+Math.sin(D.yaw)*1.4, z:D.z+Math.cos(D.yaw)*1.4, verb:'ring', t:D, eye:D }, { who:p }); break; }
      case 'ask': case 'confront': case 'argue': { const o = near(v === 'ask' ? 7 : 12, o => !o.co || o.co !== C); if (o) { g.people.stop(o, 6, p.x, p.z); C.to_({ kind:v, x:o.x+(p.x-o.x)*.2, z:o.z+(p.z-o.z)*.2, verb:v === 'ask' ? 'way' : 'complain', t:o, eye:o }, { who:p }); } break; }
      case 'askhero': if (dist2(p.x, p.z, g.player.x, g.player.z) < 49 && !g.player.car && g.present.may(p)) { C.stand(7); L?.say(p, 'ask_hero', 0, 'player'); } break; case 'taxi': C.stand(4); p.gesture('wave_1', { mask:'upper', fade:.2, once:true }); break;
      case 'scooter': { let S = null, bd = 1e9; L?.find.props(p.x, p.z, 42, t => { if (t.o.kind !== 'escooters') return; const d = dist2(t.x, t.z, p.x, p.z); if (d < bd) { bd = d; S = t; } }); if (!S) { hold(p, 'phone_text', 3.4, 'arms'); C.stand(5); break; } const a = Math.atan2(p.x-S.x, p.z-S.z);
        C.to_({ kind:'scooter', x:S.x+Math.sin(a), z:S.z+Math.cos(a), t:S, eye:S, walk:true, on:true, done:o => { C.stand(7, true); hold(o, 'film', 2.6); g.after(2.7, () => { if (C.over || o.gone || o.rag) return; if (V.on && this.loud === C) this.aside_(C, o, 'sc_try'); else this.kind(C, o, 'sc_try'); }); g.after(5.6, () => { if (!C.over && !o.gone && !o.rag) this.stage(C, C.conv, o, one(['sigh', 'phone', 'kick']), 2); }); } }, { who:p }); break; }
      case 'help': { let o = null, bd = 24*24, k = 'help'; for (const q of g.people.near) { if (C.m.includes(q) || !q.alive || q.gone || !L) continue; const d = dist2(q.x, q.z, p.x, p.z), down = q.state === 'down' && !q.asleep; if (d > (down ? 24*24 : bd) || !down && (k === 'help' && o || !L.tags(L.target(q)).has('begging'))) continue; bd = d; o = q; k = down ? 'help' : 'coin'; if (down) break; } if (!o) { C.go(); break; } const n = Math.hypot(o.x-p.x, o.z-p.z) || 1; C.to_({ kind:'help', x:o.x-(o.x-p.x)/n*1.1, z:o.z-(o.z-p.z)/n*1.1, verb:k, t:o, eye:o }, { who:p }); break; }
      case 'laugh': for (const m of C.m) this.act(C, m, ['laugh', 'laugh_hard'], 3); break; case 'dance': C.stand(6); g.after(.6, () => { for (const m of A) if (!m.gone && !m.rag && m.state === 'watch') { m.act(one(['dance_cool', 'hora_l', 'clap_1']), { fade:.3 }); g.after(4.6, () => { if (!m.gone && !m.rag && m.pose) m.act(null, { fade:.4 }); }); } }); break;
      default: if (ACTS[v]) this.stage(C, V, p, v, 2); else pair(v); }
  }
  /** a call, of which one hears one half: rows of data/dialogue/company.js */
  phone(C, p, kinds) { const L = words(kinds), next = i => { if (p.gone || p.rag || p.arms !== 'phone_talk') return; if (i >= L.length) { p.hold(null); p.arms = null; p.mv = -1; return; } const K = this.g.scape?.talk, l = p.d2 < 200 && K?.L.pick([L[i]], p, K.ctx(p), K.V), s = l ? K.line(p, l, 'm', null) : 1.6; this.g.after(s+1+R()*1.4, () => next(i+1)); }; p.hold('phone_talk', 'upper'); this.g.after(.9, () => next(0)); }
}
const LONG = { go:.3, call:12, ambulance:7, police:7, photo:4, film:5, search:3.4, swap:3.6, apologise:4.4, ring:.3, ask:.3, confront:.3, argue:.3, buy:.3, bus:.3, join:.3, back:.3, sit:.3, dance:5, transfer:3.4, hug:3.2, hugs:3.2, long:4.8, kiss:2.8, laugh:3, cry:4, comfort:4, race:4, run:4, part:.2, wait:1 };
