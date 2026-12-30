// Spoken texts that do not stand in game/data/dialogue: the short remarks of data/people.js, what is said in restaurants (data/menu.js), the missions and the calls to the contacts (data/missions). Same entries as tools/dialogue/spoken.mjs, so that they are recorded in the same way.
//   node tools/audio/speech/more.mjs > more.json        { units, rates, scenes }; keys = under which the game finds the recording of a text without an id; rates = how good the writers find their conversations; scenes = who says what to whom in the street scenes
import fs from 'node:fs';
import { spoken } from '../../dialogue/say.mjs';
import { BARKS } from '../../../game/data/people.js';
import { LINES } from '../../../game/data/menu.js';
import { key, gender } from '../../../game/js/audio/lines.js';
import { CAST } from '../../../game/data/missions/cast.js';
import { CALLS } from '../../../game/data/missions/calls.js';
import { TALKS, PHONE } from '../../../game/data/dialogue/index.js';
import { SCENES } from '../../../game/data/scenes/index.js';
import { compile, heardBy } from '../../../game/js/life/script.js';
const out = [];
const add = (file, kind, id, he, en, o = {}) => {
  const ways = new Map(); for (const s of o.sex ? [o.sex] : ['m', 'f']) for (const t of ['m', 'f']) { const say = spoken(o.say || he, s, t), w = ways.get(say); if (w) { w.s.add(s); w.t.add(t); } else ways.set(say, { s:new Set([s]), t:new Set([t]), say, he:gender(he, s, t), keys:new Set() }); ways.get(say).keys.add(key(gender(he, s, t))); }
  for (const w of ways.values()) out.push({ id, file, kind, type:'line', who:o.who || ['neutral'], sex:o.sex || (w.s.size > 1 ? 'any' : [...w.s][0]), to:w.t.size > 1 ? 'any' : [...w.t][0], age:o.age || 'adult', mood:o.mood, shout:o.shout, act:o.act, he:w.he, en, say:w.say, keys:[...w.keys] });
};
const MOOD = { near:[.7, true], horn:[.5], bump:[.35], crash:[.5], hurt:[.8, true], steal:[.8, true], hitme:[.75, true], fight:[.7], terrace:[.8, true] };
for (const k in BARKS) BARKS[k].forEach((q, i) => add('people', 'b_'+k, `b_${k}_${i}`, q[0], q[1], { mood:MOOD[k]?.[0] ?? .15, shout:MOOD[k]?.[1] }));
const WHO = [[/^me_/, ['hero'], 'm'], [/^(eat|wt|togo)/, ['waiter']], [/./, ['neutral']]];
for (const k in LINES) for (const q of LINES[k]) { const [, who, sex] = WHO.find(w => w[0].test(k)); add('menu', k, q[0], q[1], q[2], { who, sex, ...q[3] }); }
// missions: every [who, Hebrew, English] with somebody of the cast, wherever it stands; the text is its own name. part = who speaks: one voice for each of them (cast.py)
const M = [], seen = new Set(), HE = /[\u05d0-\u05ea]/, told = (who, he, en, kind) => { const k = key(he); if (seen.has(k)) return; seen.add(k); const loud = /!/.test(he); M.push({ id:k, file:'missions', kind, type:'line', part:who, who:[who === 'me' ? 'hero' : 'neutral'], sex:who === 'me' ? 'm' : CAST[who].sex || 'm', to:'any', age:'adult', mood:loud ? .55 : .3, he, en, say:spoken(he, 'm', 'm') }); };
const walk = (v, kind, been) => { if (!v || typeof v !== 'object' || been.has(v)) return; been.add(v); if (Array.isArray(v) && v.length > 2 && CAST[v[0]] && typeof v[1] === 'string' && typeof v[2] === 'string' && HE.test(v[1])) return told(v[0], v[1], v[2], kind); for (const k in v) walk(v[k], kind, been); };
for (const f of fs.readdirSync(new URL('../../../game/data/missions/', import.meta.url)).filter(f => /^(ch\d|jobs|deeds)/.test(f)).sort()) walk({ ...await import('../../../game/data/missions/'+f) }, 'mi_'+f.replace(/\.js$/, ''), new Set());
for (const w in CALLS) for (const [me, en, he, en2] of CALLS[w]) { told('me', me, en, 'mi_calls'); told(w, he, en2, 'mi_calls'); }
out.push(...M);
const scenes = { cast:{}, lines:{} };
for (const d of SCENES) { scenes.cast[d.id] = Object.fromEntries(Object.entries(d.cast).map(([r, c]) => [r, { sex:c.sex || 'any', who:c.who, age:c.age, mood:c.mood }])); for (const { w, q, o } of compile(d).lines) scenes.lines[q[0]] = [d.id, w, heardBy(d, w, o)]; }
console.log(JSON.stringify({ units:out, scenes, rates:Object.fromEntries([...TALKS, ...PHONE].map(T => [T.id, T.rate ?? .5])) }));
