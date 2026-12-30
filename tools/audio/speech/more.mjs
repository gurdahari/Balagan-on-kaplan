// Spoken texts that do not stand in game/data/dialogue: the short remarks of data/people.js and what is said in restaurants (data/menu.js). Same entries as tools/dialogue/spoken.mjs, so that they are recorded in the same way.
//   node tools/audio/speech/more.mjs > more.json        { units, rates }; keys = under which the game finds the recording of a text without an id; rates = how good the writers find their conversations
import { spoken } from '../../dialogue/say.mjs';
import { BARKS } from '../../../game/data/people.js';
import { LINES } from '../../../game/data/menu.js';
import { key, gender } from '../../../game/js/audio/lines.js';
import { TALKS, PHONE } from '../../../game/data/dialogue/index.js';
const out = [];
const add = (file, kind, id, he, en, o = {}) => {
  const ways = new Map(); for (const s of o.sex ? [o.sex] : ['m', 'f']) for (const t of ['m', 'f']) { const say = spoken(o.say || he, s, t), w = ways.get(say); if (w) { w.s.add(s); w.t.add(t); } else ways.set(say, { s:new Set([s]), t:new Set([t]), say, he:gender(he, s, t), keys:new Set() }); ways.get(say).keys.add(key(gender(he, s, t))); }
  for (const w of ways.values()) out.push({ id, file, kind, type:'line', who:o.who || ['neutral'], sex:o.sex || (w.s.size > 1 ? 'any' : [...w.s][0]), to:w.t.size > 1 ? 'any' : [...w.t][0], age:o.age || 'adult', mood:o.mood, shout:o.shout, act:o.act, he:w.he, en, say:w.say, keys:[...w.keys] });
};
const MOOD = { near:[.7, true], horn:[.5], bump:[.35], crash:[.5], hurt:[.8, true], steal:[.8, true], hitme:[.75, true], fight:[.7], terrace:[.8, true] };
for (const k in BARKS) BARKS[k].forEach((q, i) => add('people', 'b_'+k, `b_${k}_${i}`, q[0], q[1], { mood:MOOD[k]?.[0] ?? .15, shout:MOOD[k]?.[1] }));
const WHO = [[/^me_/, ['hero'], 'm'], [/^(eat|wt|togo)/, ['waiter']], [/./, ['neutral']]];
for (const k in LINES) for (const q of LINES[k]) { const [, who, sex] = WHO.find(w => w[0].test(k)); add('menu', k, q[0], q[1], q[2], { who, sex, ...q[3] }); }
console.log(JSON.stringify({ units:out, rates:Object.fromEntries([...TALKS, ...PHONE].map(T => [T.id, T.rate ?? .5])) }));
