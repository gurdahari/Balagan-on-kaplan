// Every line of the game as it has to be spoken, for the recordings: brackets resolved for him and her, nikud on the words a machine reads wrongly.
//   node tools/dialogue/spoken.mjs [file ...] [kind ...] > lines.json      one entry per id and way of saying it:
//   { id, file, kind, type, who, sex, to, age, mood, shout, act, era, camp, hour, place, person, people, he, en, say }
//   act = stage direction (laughing, whispering); person, people = who of how many speaks in a conversation, from 0
//   sex 'm' | 'f' = only for that speaker, 'any' = the same words for both;  to 'm' | 'f' = said to a man or a woman, 'any' = the same words;  id of a conversation = <id>.<number from 0>, as the game uses it
import { readdirSync } from 'node:fs';
import { spoken } from './say.mjs';
import { CAST } from '../../game/data/dialogue/cast.js';
const DIR = new URL('../../game/data/dialogue/', import.meta.url), want = process.argv.slice(2).map(x => x.replace(/\.js$/, '')), out = [], NIK = /[\u0591-\u05C7]/g;
const heard = (s, a, b) => s.replace(/\{([^|{}]*)\|([^{}]*)\}/g, (_, x, y) => a === 'f' ? y : x).replace(/<([^|<>]*)\|([^<>]*)>/g, (_, x, y) => b === 'f' ? y : x);
const add = (file, kind, type, id, he, en, o = {}) => {
  const c = (o.who || []).map(w => CAST[w]).filter(Boolean), own = c.length && c.every(x => x.sex === c[0].sex) && c[0].sex !== 'any' ? c[0].sex : null, src = o.say || he, ways = new Map();
  for (const s of o.sex ? [o.sex] : own ? [own] : ['m', 'f']) for (const t of /^[mf]$/.test(o.to || '') ? [o.to] : ['m', 'f']) { const say = spoken(src, s, t), w = ways.get(say); if (w) { w.s.add(s); w.t.add(t); } else ways.set(say, { s:new Set([s]), t:new Set([t]), he:heard(he, s, t), say }); }
  for (const w of ways.values()) out.push({ id, file, kind, type, who:o.who || ['neutral'], sex:o.sex || own || (w.s.size > 1 ? 'any' : [...w.s][0]), to:w.t.size > 1 ? 'any' : [...w.t][0], age:o.age || c[0]?.age || 'adult', mood:o.mood, shout:o.shout, act:o.act, era:o.era, camp:o.camp, hour:o.hour, place:o.place, person:o.person, people:o.people, he:w.he, en, say:w.say === w.he ? undefined : w.say });
};
for (const f of readdirSync(DIR).filter(f => f.endsWith('.js') && f !== 'index.js' && f !== 'cast.js').sort()) {
  const m = await import(new URL(f, DIR).href), file = f.slice(0, -3), yes = k => !want.length || want.includes(file) || want.includes(k);
  for (const [k, L] of Object.entries(m.LINES || {})) if (yes(k)) for (const r of L) add(file, k, 'line', r[0], r[1], r[2], r[3]);
  for (const T of [...m.TALKS || [], ...m.ADS || []]) if (yes(T.id) || yes(T.where)) T.lines.forEach((l, i) => { const other = T.who.length === 2 ? T.sex?.[1-l[0]] : undefined; add(file, T.id, 'talk', `${T.id}.${i}`, l[1], l[2], { who:[T.who[l[0]]], sex:T.sex?.[l[0]] || undefined, to:other || (T.who.length === 2 ? undefined : 'm'), age:T.age?.[l[0]], camp:T.camp?.[l[0]] || undefined, era:T.era, hour:T.hour, person:l[0], people:T.who.length, ...l[3] }); });
  for (const T of m.PHONE || []) if (yes(T.id)) T.lines.forEach((l, i) => add(file, T.id, 'phone', `${T.id}.${i}`, l[0], l[1], { who:T.who, sex:T.sex?.[0], age:T.age?.[0], camp:T.camp?.[0], era:T.era, hour:T.hour, person:0, people:1, ...l[2] }));
  for (const S of m.SPEECHES || []) if (yes(S.id)) S.lines.forEach((l, i) => Array.isArray(l) && add(file, S.id, 'speech', `${S.id}.${i}`, l[0], l[1], { who:['speaker'], sex:S.sex, to:'m', camp:S.camp, era:S.era, ...l[2] }));
}
console.log(JSON.stringify(out, null, 1));
