// Proofreader for game/data/dialogue. Exit code 1 when something must be repaired.
//   node tools/dialogue/check.mjs              errors, notes and the counts
//   node tools/dialogue/check.mjs --notes      every note in full (possible slips, close to another line)
//   node tools/dialogue/check.mjs --read road cutoff [f]   the lines as they are heard (from a man, or f = from a woman), to read aloud
//   node tools/dialogue/check.mjs --words road             the words a file leans on, to hear what is said too often
import { readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import * as W from './words.mjs';
import { threads } from './threads.mjs';
import { ATOMS, events } from '../brain/atoms.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), DIR = path.join(ROOT, 'game/data/dialogue');
const FACTS = new Set([...ATOMS, ...events((await import('../../game/data/minds.js')).KINDS)].map(a => a.id));
const arg = process.argv.slice(2), load = f => import(pathToFileURL(f).href), errors = [], notes = [];
const err = (u, t) => (/: real brand$/.test(t) ? notes : errors).push(`${u.file} ${u.id}: ${t}`) /* the owner wants real brands (docs/orders/brands.md): only a note, never in a shameful or criminal scene */, note = (u, t) => notes.push(`${u.file} ${u.id}: ${t}`);

/** how far two texts are apart, 0 = the same, 1 = nothing in common */
const apart = (a, b) => { let p = [...Array(b.length+1).keys()]; for (let i = 1; i <= a.length; i++) { const q = [i]; for (let j = 1; j <= b.length; j++) q[j] = Math.min(p[j]+1, q[j-1]+1, p[j-1]+(a[i-1] !== b[j-1])); p = q; } return p[b.length]/Math.max(a.length, b.length, 1); };
/** Hebrew as it is heard. a, b = 'm' | 'f': who speaks and who is spoken to */
export const heard = (s, a = 'm', b = 'm') => s.replace(/\{([^|{}]*)\|([^{}]*)\}/g, (_, x, y) => a === 'f' ? y : x).replace(/<([^|<>]*)\|([^<>]*)>/g, (_, x, y) => b === 'f' ? y : x);
const NIKUD = /[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]/g, HEB = /[\u05D0-\u05EA]/, words = s => s.toLowerCase().match(/[\u05D0-\u05EA][\u05D0-\u05EA׳״־]*[\u05D0-\u05EA׳]|[\u05D0-\u05EA]|[a-z][a-z'-]*/g) || [];
const bare = s => heard(s).replace(/״[^״]*״/g, ' ');

// ---------------------------------------------------------------- read every file into one list of units {file, kind, id, he, en, o, type}
const units = [], kinds = new Map(), talks = [], files = [], links = [];
const tagged = (u, l) => { if (!Array.isArray(l) || l.length < 1 || l.length > 5) err(u, 'one to five tags'); else for (const x of l) if (!TAGS[x]) err(u, `unknown tag "${x}"`); };
const push = (file, type, kind, id, he, en, o = {}) => units.push({ file, type, kind, id, he, en, o });
const { CHANTS } = await load(path.join(ROOT, 'game/data/slogans.js')), { CAST, TAGS } = await load(path.join(DIR, 'cast.js'));
const LISTS = readdirSync(DIR).filter(f => /^(index|talk\d+)\.js$/.test(f)), index = LISTS.map(f => readFileSync(path.join(DIR, f), 'utf8')).join('\n'); // talk1.js, talk2.js ... = lists of the writers
for (const file of readdirSync(DIR).filter(f => f.endsWith('.js') && !LISTS.includes(f)).sort()) {
  if (!index.includes(`'./${file}'`)) errors.push(`${file} is missing in index.js`);
  let m; try { m = await load(path.join(DIR, file)); } catch (e) { errors.push(`${file}: does not load, ${e.message}`); continue; }
  files.push(file); for (const [a, b] of Object.entries(m.REPLY || {})) links.push([file, a, b]);
  const F = { file, id:'-' };
  for (const [kind, rows] of Object.entries(m.LINES || {})) {
    if (kinds.has(kind)) err(F, `kind "${kind}" is also in ${kinds.get(kind).file}`); else kinds.set(kind, { file, n:rows.length });
    if (!rows.length) err(F, `kind "${kind}" is empty`);
    for (const r of rows) { if (!Array.isArray(r) || r.length < 3 || r.length > 4) { err(F, `${kind}: a row is not [id, he, en, options]: ${JSON.stringify(r).slice(0, 80)}`); continue; } push(file, 'line', kind, r[0], r[1], r[2], r[3]); }
  }
  for (const [list, type] of [['TALKS', 'talk'], ['PHONE', 'phone'], ['ADS', 'ad']]) for (const t of m[list] || []) {
    talks.push({ file, type, ...t }); const T = { file, id:t.id };
    if (!t.id || !Array.isArray(t.who) || !Array.isArray(t.lines)) { err(T, `${type} needs id, who and lines`); continue; }
    for (const k of Object.keys(t)) if (!W.TALK.includes(k)) err(T, `unknown field "${k}"`); if (t.hour && !/^(day|night)$/.test(t.hour)) err(T, 'hour is day or night'); if (t.tags) tagged(T, t.tags); if (t.era && ![2023, 2026].includes(t.era)) err(T, 'era is 2023 or 2026');
    if (type === 'talk') { if (t.who.length < 2 || t.who.length > 4) err(T, 'a talk has 2 to 4 people'); for (const k of ['sex', 'age', 'camp']) if (t[k] && t[k].length !== t.who.length) err(T, `${k} needs one entry per person`); if (t.camp && !t.era) err(T, 'camp without era'); if (t.where && !W.WHERE.includes(t.where)) err(T, `where "${t.where}"`); if (t.lines.length < 3) err(T, 'too short for a talk'); if (t.rate !== undefined && !(t.rate >= 0 && t.rate <= 1)) err(T, 'rate is 0..1'); }
    t.lines.forEach((l, i) => { const solo = type === 'phone'; const [k, he, en, x = {}] = solo ? [0, ...l] : l; for (const y of Object.keys(x)) if (!W.TURN.includes(y)) err(T, `line ${i+1}: unknown option "${y}"`); if (!solo && !(k >= 0 && k < t.who.length)) err(T, `line ${i+1}: there is no person ${k}`); const other = solo ? 1 : t.who.length === 2 ? 1-k : -1; push(file, type, t.id, `${t.id}/${i+1}`, he, en, { who:[t.who[k]], sex:t.sex?.[k] || undefined, to:solo ? 'any' : other >= 0 ? t.sex?.[other] || undefined : 'any', age:t.age?.[k] || undefined, camp:t.camp?.[k] || undefined, era:t.era, ...x }); });
  }
  threads(file, m.THREADS, err, push, note);
  for (const s of m.SPEECHES || []) {
    const S = { file, id:s.id }; if (!s.id || !s.who?.he || !s.who?.en || !s.sex) err(S, 'a speech needs id, who {he,en} and sex'); if (!s.camp || !s.era) err(S, 'a speech needs camp and era');
    const L = s.lines.filter(Array.isArray); if (L.length < 14 || L.length > 22) err(S, `${L.length} sentences, wanted are 14 to 22`); if (s.lines.length-L.length < 3) err(S, 'too few reactions of the crowd');
    s.lines.forEach((l, i) => { if (Array.isArray(l)) push(file, 'speech', s.id, `${s.id}/${i+1}`, l[0], l[1], { who:['speaker'], sex:s.sex, camp:s.camp, era:s.era, to:'any' }); else { const k = Object.keys(l)[0]; if (!['cheer', 'boo', 'clap', 'silence', 'chant', 'light', 'sing'].includes(k)) err(S, `unknown reaction "${k}"`); if (k === 'chant' && !CHANTS.some(c => c.call === l.chant && c.era === s.era && c.camp === s.camp)) err(S, `chant "${l.chant}" is not in slogans.js for ${s.era} ${s.camp}`); } });
  }
  for (const s of m.SONGS || []) {
    const S = { file, id:s.id }; for (const k of ['id', 'title', 'artist', 'lang', 'style', 'bpm', 'lyrics']) if (!s[k]) err(S, `song without ${k}`);
    const lines = t => t.trim().split('\n').map(x => x.trim()); if (!/^\[/.test(s.lyrics.trim())) err(S, 'lyrics begin with a structure tag like [verse]');
    if (s.lang === 'he') { if (!s.nikud) err(S, 'a Hebrew song needs nikud'); else { const a = lines(s.lyrics), b = lines(s.nikud); if (a.length !== b.length) err(S, `nikud has ${b.length} lines, lyrics ${a.length}`); a.forEach((x, i) => { const y = (b[i] || '').replace(NIKUD, ''); if (x !== y) err(S, `line ${i+1}: nikud spells it differently: "${x}" / "${y}"`); }); for (const v of b.join(' ').split(/[^\u0591-\u05EA׳״]+/)) if (v.replace(NIKUD, '').length > 1 && !v.match(NIKUD)) note(S, `word without nikud: ${v}`); } if (!s.en) err(S, 'a Hebrew song needs an English version'); }
    lines(s.lyrics).forEach((l, i) => l && !/^\[/.test(l) && push(file, 'song', s.id, `${s.id}/${i+1}`, s.lang === 'he' ? l : '', s.lang === 'he' ? (lines(s.en || '')[i] || '') : l, { to:'any', sex:'m', song:1 }));
    if (s.lang === 'he' && s.en && lines(s.en).length !== lines(s.lyrics).length) err(S, `English has ${lines(s.en).length} lines, lyrics ${lines(s.lyrics).length}`);
  }
}

// ---------------------------------------------------------------- each unit on its own
const ids = new Map(), self = new Map(W.SELF.flatMap(([a, b]) => [[a, 1], [b, 1]])), toMan = new Set(W.TO_MAN), toWoman = new Set(W.TO_WOMAN), pre = /^(?:ו|ה|ב|ל|מ|ש|כ|וה|של|שה|כש|לה|מה|וב|ול|ומ|וש|שב|של|שמ)/;
const bad = new Map(), badEn = new Map(); for (const [why, l] of Object.entries(W.BAD_HE)) for (const x of l) bad.set(x, why); for (const [why, l] of Object.entries(W.BAD_EN)) for (const x of l) badEn.set(x, why);
const fine = new Set(W.FINE_HE), youngHe = new Set(W.YOUNG_HE), youngEn = new Set(W.YOUNG_EN), known = new Set(Object.keys(CAST));
const strip = (x, set) => { if (set.has(x)) return x; for (let i = 1; i < 4 && i < x.length-1; i++) if (/^[והבלמשכ]+$/.test(x.slice(0, i)) && set.has(x.slice(i))) return x.slice(i); };
for (const u of units) {
  const { he, en, o, id } = u;
  if (ids.has(id)) err(u, `id is also used in ${ids.get(id)}`); ids.set(id, u.file);
  if (typeof id !== 'string' || !/^[a-z0-9_]+([./]\w+)?$/.test(id)) err(u, 'id: small letters, digits and _');
  if (!o.song && !he) err(u, 'no Hebrew'); if (!en) err(u, 'no English'); if (!en || (!he && !o.song)) continue;
  if (he) {
    if (/["']/.test(he)) err(u, 'straight quote in the Hebrew, use ״ and ׳'); if (/\d/.test(he)) err(u, 'digits in the Hebrew, write the number as a word'); if (/[a-z]/i.test(he)) err(u, 'Latin letters in the Hebrew'); if (/ {2}|^ | $| [,!?]| \.(?!\.\.)/.test(heard(he)) || / {2}/.test(he)) err(u, 'stray space in the Hebrew');
    const left = he.replace(/\{[^|{}<>]+\|[^|{}<>]+\}/g, '').replace(/<[^|{}<>]+\|[^|{}<>]+>/g, ''); if (/[{}<>|]/.test(left)) err(u, `broken brackets: ${left}`);
    for (const m of he.matchAll(/[{<]([^|]+)\|([^}>]+)[}>]/g)) { if (m[1] === m[2]) err(u, `both sides are the same: ${m[0]}`); if (/^\s|\s$/.test(m[1]+m[2][0]) || /\s$/.test(m[2])) err(u, `space at the edge of ${m[0]}`); }
    if (o.sex && /\{/.test(he)) err(u, '{a|b} although sex is fixed'); if (/^[mf]$/.test(o.to || '') && /</.test(he)) err(u, '<a|b> although the other one is fixed');
    if (!/[.!?…״:]$/.test(heard(he)) && !o.song) err(u, 'no full stop at the end of the Hebrew');
    if ((he.match(/״/g) || []).length%2 && !/[\u05D0-\u05EA]״[\u05D0-\u05EA]/.test(he)) note(u, 'odd number of ״');
    // forms that are only right for a man or a woman, outside brackets
    const free = he.replace(/״[^״]*״/g, ' ״ ').replace(/\{[^}]*\}/g, ' # ').replace(/<[^>]*>/g, ' # ');
    if (!o.sex && !o.song) for (const m of free.matchAll(/(?:^|[^\u05D0-\u05EA])ש?אני((?: (?:לא|כבר|עוד|גם|רק|פשוט|ממש|באמת|תמיד|פה|כאן|די|קצת|עדיין|בכלל|אף פעם לא|סתם|הכי|כל כך|לגמרי))*) ([\u05D0-\u05EA]+)/g)) if (self.has(m[2])) err(u, `"אני ${m[2]}" needs {a|b} or sex`);
    if (!o.to && !o.song) for (const x of words(free)) if (toMan.has(x) || toWoman.has(x)) { note(u, `"${x}" fits only one sex: <a|b>, or to:'m'|'f'|'any'`); break; }
    const t = words(heard(he)), t2 = words(heard(he, 'f', 'f')); let plain = heard(he)+' '+heard(he, 'f', 'f'); for (const [x, ok] of W.ONLY_AS) if (HEB.test(x) && new RegExp(`(^|[^\\u05D0-\\u05EA])[והבלמשכ]{0,2}${x}($|[^\\u05D0-\\u05EA])`).test(plain.replace(ok, ' '))) err(u, `"${x}" outside the usual curse`);
    for (const x of new Set([...t, ...t2])) { const k = !fine.has(x) && strip(x, bad); if (k) err(u, `"${x}": ${bad.get(k)}`); if (W.ADULT_FILES.includes(u.file)) { const y = strip(x, youngHe); if (y) err(u, `"${x}": nobody young in ${u.file}`); } }
    for (const [why, l] of Object.entries(W.BAD_HE_TEXT)) for (const x of l) if (new RegExp(`(^|[^\\u05D0-\\u05EA])[והבלמשכ]{0,2}${x}`).test(plain)) err(u, `"${x}": ${why}`);
  }
  if (o.age && !W.AGES.includes(o.age)) err(u, `age is one of ${W.AGES}`); if (o.act !== undefined && (!/^[a-z][a-z ,'-]*$/i.test(o.act) || o.act.split(' ').length > 4)) err(u, 'act is one to four English words, how it is said: laughing, whispering');
  if (o.say !== undefined) { const a = o.say.replace(NIKUD, ''); if (!NIKUD.test(o.say) && a === he) err(u, 'say is the same as the Hebrew'); NIKUD.lastIndex = 0; if (apart(a, he) > .3) err(u, `say is another text: ${a}`); if ((he.match(/[{<]/g) || []).length > (o.say.match(/[{<]/g) || []).length) err(u, 'say has lost the brackets'); }
  for (const x of heard(he).split(/(?<=[.!?…])\s+/)) if (x.length > 105 && u.type !== 'song') { note(u, `a long sentence to say in one breath (${x.length} letters)`); break; }
  if (HEB.test(en)) err(u, 'Hebrew letters in the English'); if (/[{}<>|]/.test(en)) err(u, 'brackets in the English'); if (/ {2}|^ | $/.test(en)) err(u, 'stray space in the English'); if (/[“”’‘״׳]/.test(en)) err(u, 'curly quote in the English'); if (!/[.!?…:'"]$/.test(en) && !o.song) err(u, 'no full stop at the end of the English');
  const low = en.toLowerCase().replace(W.ONLY_AS.find(x => x[0] === 'bitch')[1], ' '); for (const x of new Set(words(low))) { const y = x.replace(/'s$/, ''); if (badEn.has(y)) err(u, `"${y}": ${badEn.get(y)}`); if (y === 'bitch' || y === 'bitches') err(u, `"${y}" outside the usual curse`); if (W.ADULT_FILES.includes(u.file) && youngEn.has(y)) err(u, `"${y}": nobody young in ${u.file}`); }
  for (const [why, l] of Object.entries(W.BAD_EN_TEXT)) for (const x of l) if (low.includes(x)) err(u, `"${x}": ${why}`);
  if (u.type !== 'line') { for (const x of o.who || []) if (!known.has(x)) err(u, `nobody is called "${x}"`); continue; }
  for (const k of Object.keys(o)) if (!W.OPTIONS.includes(k)) err(u, `unknown option "${k}"`);
  if (o.mood !== undefined && !(o.mood >= 0 && o.mood <= 1)) err(u, 'mood is 0..1'); if (o.sex && !/^[mf]$/.test(o.sex)) err(u, 'sex is m or f'); if (o.to && !/^(m|f|any)$/.test(o.to)) err(u, 'to is m, f or any');
  if (o.camp && !/^(for|against)$/.test(o.camp)) err(u, 'camp is for or against'); if (o.camp && !o.era) err(u, 'camp without era'); if (o.era && ![2023, 2026].includes(o.era)) err(u, 'era is 2023 or 2026'); if (o.hour && !/^(day|night)$/.test(o.hour)) err(u, 'hour is day or night'); if (o.place && !W.PLACES.includes(o.place)) err(u, `place "${o.place}"`);
  if (o.who) { if (!Array.isArray(o.who)) err(u, 'who is a list'); else for (const x of o.who) if (!known.has(x)) err(u, `nobody is called "${x}"`); }
  if (o.need !== undefined) for (const x of o.need.split(/[ |]/)) if (!FACTS.has(x.replace(/^!/, ''))) err(u, `need "${x}": there is no such fact in tools/brain/atoms.mjs`);
  if (o.tags) tagged(u, o.tags);
  if (o.reply && !u.replyOk) u.replyWant = o.reply;
}
for (const u of units) if (u.replyWant && !kinds.has(u.replyWant)) err(u, `reply "${u.replyWant}": there is no such kind`);
for (const [file, a, b] of links) for (const k of [a, b]) if (!kinds.has(k)) (/^re_/.test(k) && !files.includes('replies.js') ? notes : errors).push(`${file} REPLY: there is no kind "${k}"`);
for (const u of units) if (u.type === 'line' && /^re_/.test(u.kind)) { if (!u.o.who) err(u, 'an answer needs who'); if (!u.o.tags) err(u, 'an answer needs tags'); }

// ---------------------------------------------------------------- close to another line: shared pieces of four letters, by an index so that thousands of lines take a second
const norm = s => bare(s).replace(NIKUD, '').replace(/[^\u05D0-\u05EA]+/g, ' ').trim(), grams = s => { const g = new Set(), t = ` ${s} `; for (let i = 0; i+4 <= t.length; i++) g.add(t.slice(i, i+4)); return g; };
const old = []; for (const [f, pick] of [['people.js', m => Object.values(m.BARKS).flat().map(x => x[0])], ['rally.js', m => [m.SHOVES, m.LIVE, m.COPS, m.JOIN.heckle, m.JOIN.answer, m.JOIN.angry, Object.values(m.SELL), Object.values(m.RALLIES).map(r => r.say)].flat(3)], ['mall.js', m => [Object.values(m.HI), Object.values(m.BUY), Object.values(m.GUARD), m.STROLL, m.TABLE, m.BUMPED, m.CALLS].flat(3)]]) pick(await load(path.join(ROOT, 'game/data', f))).forEach((he, i) => typeof he === 'string' && old.push({ file:f, id:String(i+1), he, type:'old', o:{} }));
{ const all = [...units.filter(u => u.he && u.type !== 'song'), ...old], G = all.map(u => grams(norm(u.he))), index = new Map();
  G.forEach((g, i) => { if (g.size < 9) return; const hit = new Map(); for (const x of g) { const l = index.get(x); if (l) for (const j of l) hit.set(j, (hit.get(j) || 0)+1); } for (const [j, n] of hit) { const k = n/Math.min(g.size, G[j].size), J = n/(g.size+G[j].size-n); if (all[i].type === 'old' && all[j].type === 'old' || all[i].type !== 'line' && all[i].kind === all[j].kind && all[i].file === all[j].file) continue; if (J > .62) err(all[j], `almost the same as ${all[i].file} ${all[i].id}: ${heard(all[i].he)}`); else if (J > .33 || (k > .72 && Math.min(g.size, G[j].size) > 14)) note(all[j], `close to ${all[i].file} ${all[i].id} (${J.toFixed(2)}): ${heard(all[j].he)}  //  ${heard(all[i].he)}`); } for (const x of g) (index.get(x) || index.set(x, []).get(x)).push(i); });
  const E = new Map(); for (const u of units) { if (!u.en || u.type === 'song') continue; const k = u.en.toLowerCase().replace(/[^a-z ]/g, '').trim(); if (k.length > 14 && E.has(k)) err(u, `same English as ${E.get(k)}`); E.set(k, u.id); } }

// ---------------------------------------------------------------- the two camps: rows, turns and words, by political side
const side = (era, camp) => (era === 2023) === (camp === 'against') ? 'left' : 'right', bal = new Map(), pct = (a, b) => Math.abs(a-b)/Math.max(a, b, 1);
for (const u of units) if (u.o.camp && u.o.era) for (const key of [`${u.file}`, `${u.file} ${u.o.era}`, 'all files']) { const B = bal.get(key) || bal.set(key, { left:[0, 0], right:[0, 0] }).get(key), s = B[side(u.o.era, u.o.camp)]; s[0]++; s[1] += words(heard(u.he)).length; }
for (const [k, B] of bal) { const a = pct(B.left[0], B.right[0]), b = pct(B.left[1], B.right[1]); if (k === 'all files' || !/\d$/.test(k)) { if (a > .1) errors.push(`${k}: the camps differ by ${(a*100).toFixed(0)}% in lines (left ${B.left[0]}, right ${B.right[0]})`); if (b > .1) errors.push(`${k}: the camps differ by ${(b*100).toFixed(0)}% in words (left ${B.left[1]}, right ${B.right[1]})`); } else if (a > .1 || b > .15) notes.push(`${k}: camps ${B.left} / ${B.right} (lines, words)`); }

// ---------------------------------------------------------------- what is wanted
if (arg[0] === '--read') { const f = arg[1].replace(/\.js$/, '')+'.js', sx = arg.at(-1) === 'f' ? 'f' : 'm'; let last = ''; for (const u of units) if (u.file === f && (!arg[2] || arg[2] === 'f' || u.kind === arg[2])) { if (u.kind !== last) console.log(`\n== ${last = u.kind}`); console.log(`${u.id.padEnd(9)} ${heard(u.he, u.o.sex || sx, /^[mf]$/.test(u.o.to || '') ? u.o.to : sx)}\n${' '.repeat(10)}${u.en}`); } process.exit(0); }
if (arg[0] === '--words') { const n = new Map(); for (const u of units) if (!arg[1] || u.file === arg[1].replace(/\.js$/, '')+'.js') for (const x of new Set(words(heard(u.he)))) n.set(x, (n.get(x) || 0)+1); console.log([...n].filter(x => x[0].length > 2).sort((a, b) => b[1]-a[1]).slice(0, 90).map(x => x.join(' ')).join(' | ')); process.exit(0); }
const table = files.map(f => { const L = units.filter(u => u.file === f), k = [...kinds].filter(x => x[1].file === f), T = talks.filter(t => t.file === f); return { f, lines:L.filter(u => u.type === 'line').length, k, talks:T.filter(t => t.type === 'talk').length, turns:L.filter(u => u.type === 'talk').length, phone:T.filter(t => t.type === 'phone').length, ads:T.filter(t => t.type === 'ad').length, rest:L.filter(u => u.type === 'speech' || u.type === 'song').length }; });
for (const t of table) { console.log(`${t.f.padEnd(12)} ${String(t.lines).padStart(4)} lines${t.talks ? `, ${t.talks} talks (${t.turns} turns)` : ''}${t.phone ? `, ${t.phone} phone calls` : ''}${t.ads ? `, ${t.ads} adverts` : ''}${t.rest ? `, ${t.rest} lines of speeches or songs` : ''}`); if (t.k.length) console.log('             '+t.k.map(([k, v]) => `${k} ${v.n}`).join(', ')); }
for (const [k, B] of bal) if (k === 'all files' || !/\d$/.test(k)) console.log(`camps, ${k}: left ${B.left[0]} lines / ${B.left[1]} words, right ${B.right[0]} lines / ${B.right[1]} words`);
if (notes.length) { const all = arg.includes('--notes'); console.log(`\n${notes.length} notes${all ? '' : ' (--notes shows all)'}`); for (const n of all ? notes : notes.slice(0, 6)) console.log('  '+n); }
console.log(`\n${units.length} texts, ${errors.length} errors`); for (const e of errors) console.log('  '+e);
process.exitCode = errors.length ? 1 : 0;
