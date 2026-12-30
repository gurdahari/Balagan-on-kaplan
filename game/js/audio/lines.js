// The written lines: which one fits a person and a moment. Texts come from data/dialogue (LINES, TALKS, PHONE; format in docs/DIALOGUE.md), the short ones from data/people.js.
import { hash } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { BARKS } from '../../data/people.js';
/** {a|b} = the speaker is a man | a woman, <a|b> = the person spoken to */
export const gender = (s, me, you) => s.replace(/\{([^{}|]*)\|([^{}|]*)\}/g, (_, a, b) => me === 'f' ? b : a).replace(/<([^<>|]*)\|([^<>|]*)>/g, (_, a, b) => you === 'f' ? b : a);
/** recordings of texts without an id (missions, announcements) go by the text itself: FNV-1a over its characters */
export const key = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h^s.charCodeAt(i), 16777619); return 'x'+(h >>> 0).toString(36); };
/** what happens in the street -> kinds of lines, best first. What is not true for this person here and now is left out by life/brain.js, so a list may be wide */
const words = s => s.split(' ');
export const KINDS = { near:['near'], horn:['horn_foot','horn'], bump:['bump'], crash:['witness','crash_small'], hurt:['hurt_seen','witness_hurt'], steal:['steal'], hitme:['hit_me'], fight:['fight_watch','fight_calm'], swing:['fight_during'], won:['fight_win'], beg:['fight_beg','fight_lose'], wait:['wait','phone_zombie','l_press'], greet:['greet'], rain:['rain','weather'], table:['table','prices','rent','date'], bar:['bar','night','drunk'], gun:['fight_gun'], police:['police_seen'],
  mutter:words('mutter phone_zombie rent prices hitech weather renovation rain night drunk police_seen l_look_tree l_look_palm l_look_flower l_look_bin l_look_seat l_look_pole l_look_bus_stop l_look_art l_look_shop l_look_bikes l_look_vehicle l_look_animal l_look_door l_waitbus l_cash') };
/** professions of data/citylogic.js -> roles of the dialogue files */
const ROLE = { coder:'hitech', product:'hitech', designer:'hitech', student:'student', courier:'delivery', guard:'guard', soldier:'soldier', seller:'seller', greengrocer:'seller', kiosk:'seller', police:'police' };
export class Lines {
  constructor() { this.L = {}; this.R = {}; this.talks = []; this.phone = []; this.old = []; this.text = new Map(); for (const k in BARKS) this.L['b_'+k] = BARKS[k].map((q, i) => [`b_${k}_${i}`, q[0], q[1], {}]); import('../../data/dialogue/index.js').then(m => this.add(m)).catch(() => import('../../data/dialogue/road.js').then(m => this.add(m)).catch(() => {})); }
  add(m) {
    Object.assign(this.R, m.REPLY);
    for (const k in m.LINES || {}) { this.L[k] = m.LINES[k]; for (const q of m.LINES[k]) for (const s of ['m','f']) for (const y of ['m','f']) this.text.set(gender(q[1], s, y), q[0]); } for (const T of m.TALKS || []) { this.talks.push(T); T.lines.forEach((l, i) => { for (const s of ['m','f']) this.text.set(gender(l[1], s, 'm'), `${T.id}.${i}`); }); } for (const T of m.PHONE || []) { this.phone.push(T); T.lines.forEach((l, i) => { for (const s of ['m','f']) this.text.set(gender(l[0], s, 'm'), `${T.id}.${i}`); }); } this.full = true;
  }
  /** the kind that answers a kind, e.g. cutoff -> retort */
  answer(kind) { return this.R[kind]; }
  /** id of a text that somebody else chose, so that its recording is found */
  id(text) { return this.text.get(text) || key(text); }
  /** who is this person, in the words of the dialogue files: his job if he has one (life/live.js), else by his looks */
  role(p) { if (p.role !== undefined) return p.role; const job = ROLE[p.av && this.mind?.g?.minds?.of(p)?.life?.job]; if (job) return p.role = job; const t = p.av?.tags || [], has = s => t.includes?.(s), r = hash((p.id ?? 0)|0, 12); return p.role = has('police') ? 'police' : has('guard') || has('security') ? 'guard' : has('delivery') ? 'delivery' : has('medical') || has('construction') ? 'neutral' : has('business') ? (r < .5 ? 'hitech' : 'neutral') : has('older') ? (p.sex === 'f' ? 'grandma' : 'grandpa') : r < .3 ? 'tel_aviv_hipster' : r < .5 ? 'hitech' : r < .62 ? 'student' : 'neutral'; }
  fits(o, p, C) { if (!o) return true; if (o.sex && o.sex !== p.sex) return false; if (o.who && !o.who.includes('neutral') && !o.who.includes(this.role(p)) && !o.who.includes(C.role)) return false; if (o.camp && (o.camp !== (p.camp || C.camp) || o.era && o.era !== C.era)) return false; if (o.era && o.era !== C.era) return false; if (o.hour && o.hour !== (C.night ? 'night' : 'day')) return false; if (o.place && C.place && o.place !== C.place) return false; return true; }
  /** a line of one of these kinds for a person and a moment, null = nothing to say. life/brain.js chooses; C.to = who is meant */
  pick(kinds, p, C = {}, V) { return this.mind ? this.mind.pick(kinds, p, C, V) : this.plain(kinds, p, C, V); }
  /** the choice without the light AI, for tests and as it was before: not one of the last forty; V = voices, recorded ones are preferred. Whoever has spoken before only says what is recorded with the same voice, rather twice the same than with another one */
  plain(kinds, p, C = {}, V) {
    const own = V?.rec && p.vid !== undefined; let alt = null, ak; for (const k of kinds) { const L = this.L[k]; if (!L?.length) continue; let b = null, bs = -1e9; const m = C.mood ?? p.mood ?? 0; for (let i = 0; i < L.length; i++) { const q = L[i], o = q[3]; if (!this.fits(o, p, C)) continue; const u = this.old.indexOf(q[0]), s = Math.random()*1.2-(u >= 0 ? 3+(u+1)*.05 : 0)-(o?.mood !== undefined ? Math.abs(o.mood-m)*1.4 : .3)+(o?.who ? .3 : 0)+(V ? V.worth(q[0], p) : 0); if (s > bs) { bs = s; b = q; } } if (b && own && V.worth(b[0], p) < 4) { if (!alt) { alt = b; ak = k; } continue; } if (b) { this.used(b[0]); this.kind = k; return b; } }
    if (alt) { this.used(alt[0]); this.kind = ak; } return alt;
  }
  used(id) { this.old.push(id); if (this.old.length > 40) this.old.shift(); }
  /** the text for the language of the game */
  words(q, p, you) { return lang() === 'en' ? q[2] : gender(q[1], p.sex, you); }
  /** a conversation for these people; order[i] = who plays speaker i */
  talk(M, C, V) {
    const B = this.mind, S = B?.X ? B.X.of(M[0], null, C) : null; if (S && B.V) B.middle(S); let b = null, bs = 0, bo = null; for (const T of this.talks) { const n = (T.who?.length) || 2; if (n > M.length || T.who?.some(w => w === 'hero' || w === 'caller') || T.where && T.where !== C.place && T.where !== 'street' || T.era && T.era !== C.era || this.old.includes(T.id)) continue; const o = this.cast(T, M, C, n, V); if (!o) continue; const s = (T.rate ?? .5)*(.3+Math.random())*(T.camp ? 1.6 : 1)*(T.where === C.place ? 1.5 : 1)*(o.rec ? V.have(T) ? 3 : .2 : 1)*(S ? B.begins(T.id, S) : 1); if (s > bs) { bs = s; b = T; bo = o; } } if (!b) return null; this.used(b.id); bo.forEach((p, i) => { if (bo.rec?.[i]) p.vid ??= bo.rec[i]; }); return { id:b.id, order:bo, lines:b.lines };
  }
  /** everybody needs a part that suits him, and a recorded voice of his own if there are recordings */
  cast(T, M, C, n, V) { const o = [], left = [...M], rec = []; for (let i = 0; i < n; i++) { const w = T.who?.[i], s = T.sex?.[i], c = T.camp?.[i], vs = V?.cover(T, i); let v = null; const k = left.findIndex(p => { if (!((!s || s === p.sex) && (!c || c === (p.camp || C.camp)) && (!w || w === 'neutral' || w === this.role(p) || !/police|guard|taxi|soldier|seller|grand|delivery|homeless/.test(w)))) return false; if (!vs) return true; v = vs.filter(q => !rec.includes(q)).sort((a, b) => V.suits(b, p)-V.suits(a, p))[0]; return !!v && V.suits(v, p) > 0; }); if (k < 0) return null; o.push(left.splice(k, 1)[0]); rec.push(v); } o.rec = rec.some(q => q) ? rec : null; return o; }
  call(p, C, V) { const B = this.mind, S = B?.X ? B.X.of(p, null, C) : null, L = this.phone.filter(T => (!S || B.begins(T.id, S) > 0) && (!T.who || T.who.includes('neutral') || T.who.includes(this.role(p))) && (!T.sex || T.sex === p.sex || T.sex?.[0] === p.sex) && !this.old.includes(T.id) && (!T.era || T.era === C.era)); if (!L.length) return null; const G = L.filter(T => { const vs = V?.cover(T, 0); return vs?.some(q => V.suits(q, p) > 0); }), H = G.filter(T => V.have(T)), W = H.length ? H : G.length ? G : L, T = W[Math.floor(Math.random()*W.length)], vs = V?.cover(T, 0); if (vs && p.vid === undefined) p.vid = [...vs].sort((a, b) => V.fit(b, p)-V.fit(a, p))[0]; this.used(T.id); return T; }
}
