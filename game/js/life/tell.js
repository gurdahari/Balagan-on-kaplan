// Tells what happened, in Hebrew and English: for the gossip, the video, the news and the test. A sentence per happening, a story per chain.
import { KINDS, DEEDS, GOODS, FURNITURE, ROLES } from '../../data/minds.js';
import { lotText } from './citylogic.js';
const side = (s, w) => { const i = s.indexOf('|'); return i < 0 ? s : w ? s.slice(i+1) || s.slice(0, i) : s.slice(0, i) || s.slice(i+1); };
const AN = /^(an?|the) /, NTH = [['השני|השנייה','other'],['השלישי|השלישית','third'],['הרביעי|הרביעית','fourth']], DOG = ['הכלב |הכלבה ','the dog '], CAT = ['החתול |החתולה ','the cat '], REL = { cousin:['הבן דוד של |הבת דודה של ',"cousin"], mum:['אמא של |אמא של ','mother'] };
/** what somebody is called: his own name = [he, en], otherwise by the role; first = the first time in a story */
export function called(m, en, first) {
  if (!m) return en ? 'somebody' : 'מישהו'; if (m.tags?.has('me')) return en ? 'you' : 'הדמות שלכם'; const f = m.sex === 'f', q = ROLES[m.role]; if (m.of && REL[m.role]) return en ? of(called(m.of, 1), REL[m.role][1]) : side(REL[m.role][0], f)+called(m.of, 0); const pet = m.name && (m.role === 'dog' ? DOG : m.role === 'cat' ? CAT : null); if (pet) return (first ? side(pet[en ? 1 : 0], f) : '')+m.name[en ? 1 : 0];
  let n = side(m.name ? m.name[en ? 1 : 0] : q ? q[en ? 1 : 0] : en ? 'somebody' : 'מישהו', f); if (m.nth > 1) { const o = NTH[Math.min(m.nth, 4)-2]; n = en ? n.replace(/^the /, 'the '+o[1]+' ') : n[0] === 'ה' ? n.replace(/^(\S+)/, '$1 '+side(o[0], f)) : n+' '+side(o[0], f); } return n;
}
/** grammar: the word for the player is feminine in Hebrew, whoever plays */
const fem = (m, en) => m?.sex === 'f' || !en && !!m?.tags?.has('me');
/** the phone of the woman with the dog, but her phone, the baker's phone */
const of = (n, w) => / (with|in|of) /.test(n) ? `the ${w} of ${n}` : own(n)+' '+w;
const own = n => n === 'you' ? 'your' : /s$/.test(n) ? n+"'" : n+"'s";
/** a thing: 0 = a thing, 1 = the thing, 2 = the bare word */
const known = w => { const id = typeof w === 'string' ? w : w?.what || w?.id; return !!(GOODS[id] || FURNITURE[id]); };
export function thingName(w, en, f = 0) { const id = typeof w === 'string' ? w : w?.what || w?.id, q = GOODS[id] || FURNITURE[id]; if (!q) return en ? ['something','it','thing'][f] : ['משהו','הדבר','דבר'][f]; const [a, b] = q[en ? 2 : 1].split('|'); if (!en) return f ? b || 'ה'+a : a; const d = b || 'the '+a.replace(AN, ''); return f === 0 ? a : f === 1 ? d : d.replace(AN, ''); }
const PRO = [['ל','לו','לה'],['את ','אותו','אותה'],['מאחורי ','מאחוריו','מאחוריה'],['אחרי ','אחריו','אחריה'],['באוזני ','באוזניו','באוזניה'],['על ','עליו','עליה'],['עם ','איתו','איתה'],['מול ','מולו','מולה'],['מ','ממנו','ממנה'],['ב','בו','בה'],['','הוא','היא']];
/** somebody who was named before: 'the bearded man in the red hoodie' -> 'the bearded man' */
const brief = (n, en) => en ? n.replace(/ (in|with) .*/, '').replace(/^(the (?:driver|rider)) of .*/, '$1') : n.replace(/ (עם |ב)[^ ].*/, '').replace(/^(הנהגת?|הרוכבת?) (של|על) .*/, '$1');
/** one happening as a sentence without a full stop. o.free = without the doer's name, o.pro = the target is he or she, o.seen = who was named before, o.short = their short names */
export function sentence(e, en, o = {}) {
  const q = DEEDS[e.deed], K = KINDS[e.kind]; if (!K) return ''; const w = e.who, t = e.to || e.own || null, wf = fem(w, en), tf = fem(t, en), v = e.by?.to, no = q?.he?.includes('%v') && !v; let s = en ? !no && q?.en || K[3] : !no && q?.he || K[2]; if (s.includes('%n')) { const n = e.news && lotText(e.news, wf, en); s = n ? s.replace(/%n/, n) : en ? 'told about the day' : '{סיפר|סיפרה} על היום'; if (n && !en) s = s.replace(/(ש|כי \{הוא\|היא\} |כי )לא /, '$1לא '); } const nm = m => m && o.seen?.has(m) && o.short?.get(m) || called(m, en, o.seen && m && !o.seen.has(m)), it = t && (t.role === 'cat' || t.role === 'crow'), me = en && t?.tags?.has('me');
  s = s.replace(/\[([^\]|]*)\|([^\]]*)\]/g, (_, a, b) => t ? a : b).replace(/\{([^|}]*)\|([^}]*)\}/g, (_, a, b) => wf ? b : a).replace(/<([^|>]*)\|([^>]*)>/g, (_, a, b) => tf ? b : a);
  if (s.includes('%t')) { if (o.pro) { if (en) s = s.replace("%t's", me ? 'your' : it ? 'its' : tf ? 'her' : 'his').replace(/%t/g, me ? 'you' : it ? 'it' : tf ? 'her' : 'him'); else for (const [p, m, f] of PRO) if (s.includes(p+'%t')) { s = s.replace(p+'%t', tf ? f : m); break; } } else { const n = nm(t); s = en ? s.replace(/%t's (%?\w+)/, (_, w) => of(n, w)).replace(/%t/g, n) : fuse(s, '%t', n); } }
  if (s.includes('%v')) s = en ? s.replace(/%v/g, nm(v)) : fuse(s, '%v', nm(v)); const g = e.what || e.good; if (!known(g)) s = en ? s.replace(/%[Ww]/, 'something') : s.replace('את %W', 'משהו'); s = en ? s.replace('%W', thingName(g, 1, 1)).replace('%w', thingName(g, 1, 0)).replace('%o', thingName(g, 1, 2)) : fuse(fuse(s, '%W', thingName(g, 0, 1)), '%w', thingName(g, 0, 0));
  if (en && w?.tags?.has('me')) s = s.replace(/^was /, 'were ').replace(/^is /, 'are '); return o.free || !w && NONE.has(e.kind) ? s : nm(w)+' '+s;
}
const NONE = new Set(['rain','wind','power','alarm','panic','fire']);
/** ל and ב swallow the ה of the word behind them */
const fuse = (s, key, n) => { const h = n[0] === 'ה' && n.length > 3 ? n.slice(1) : n; return s.replace(new RegExp('(^|\\s)([לב])'+key, 'g'), (_, a, b) => a+b+h).split(key).join(n); };
const cap = s => s && s[0].toUpperCase()+s.slice(1);
/** a chain as a short story, told along the causes: first everything that came out of the last thing, then back to the rest */
export function story(c, en, place) {
  const kids = new Map(), L = [], seen = new Set(), order = []; for (const e of c.log) if (e.by) { const k = kids.get(e.by); if (k) k.push(e); else kids.set(e.by, [e]); } const walk = e => { order.push(e); for (const k of kids.get(e) || []) walk(k); }; walk(c.log[0]); let last = null, long = 0;
  const same2 = {}; for (const m of c.who.keys()) if (m.p && m.name && !m.p.animal) m.nth = same2[m.name[0]] = (same2[m.name[0]] || 0)+1; // two with the same jacket: "the other one"
  const short = new Map(), n = {}; for (const m of c.who.keys()) { const b = brief(called(m, en), en); short.set(m, b); n[b] = (n[b] || 0)+1; } for (const [m, b] of short) if (n[b] > 1) short.delete(m); // two bearded men: both keep their hoodies
  for (const e of order) {
    const t = e.to || e.own, w = e.who, same = last && w && last.who === w && L.length, lt = last && (last.to || last.own), pro = t && last && t !== w && (t === last.who || t === lt && (same || last.who?.sex !== t.sex)), turn = !same && w && last && lt === w && last.who && last.who !== w && fem(last.who, en) !== fem(w, en) && long < 2 && !(en && (w.role === 'cat' || w.role === 'crow')), s = sentence(e, en, { seen, pro, free:same || turn, short }); if (w) seen.add(w); if (t) seen.add(t);
    if (same) { L[L.length-1] += en ? ' and '+s : ' ו'+s; long++; } else if (turn) { L[L.length-1] += en ? `, and ${w.tags?.has('me') ? 'you' : fem(w, en) ? 'she' : 'he'} ${s}` : `, ${fem(w, en) ? 'והיא' : 'והוא'} ${s}`; long++; } else { const q = last && e.by !== last && e.by !== last.by && !/^(בינתיים|Meanwhile)/.test(L[L.length-1]) ? (en ? 'Meanwhile ' : 'בינתיים ')+s : s; L.push(en ? cap(q) : q); long = 0; } last = e;
  }
  if (place && L.length) L[0] = en ? cap(place.en)+', '+L[0][0].toLowerCase()+L[0].slice(1) : place.he+' '+L[0]; return L.join('. ')+'.';
}
