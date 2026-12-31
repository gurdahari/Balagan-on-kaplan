// Checks the data of the engine for all actions without a browser: every kind of line that is asked for exists, every verb that is named exists, every model is known. node tools/life/check.mjs
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), load = f => import(path.join(ROOT, 'game/data', f)), bad = [];
const { VERBS, PROPS, TREES, ITEMS, REPLIES, CATS } = await load('life.js'), { LINES } = await load('dialogue/index.js'), { LOOT } = await load('lifetexts.js');
const need = (k, why) => { if (k.endsWith('_')) { if (!Object.keys(LINES).some(q => q.startsWith(k))) bad.push(`no lines of the kinds "${k}..." (${why})`); } else if (!LINES[k]?.length) bad.push(`no lines of the kind "${k}" (${why})`); };
for (const v of Object.values(VERBS)) { for (const k of (v.say || '').split(' ').filter(Boolean)) need(k, v.id); for (const k of v.ans || []) need(k, v.id); if (!v.he || !v.en) bad.push(`${v.id}: name in one language only`); }
for (const f of ['engine', 'verbs', 'react', 'reach', 'hands', 'animals']) { let s = ''; try { s = readFileSync(path.join(ROOT, `game/js/life/${f}.js`), 'utf8'); } catch { continue; } for (const m of s.matchAll(/'(l_[a-z_0-9]+)'/g)) need(m[1], f+'.js'); }
for (const [n, p] of [...Object.entries(PROPS), ...Object.entries(TREES).map(([k, t]) => [k, { he:t[0], en:t[1], tags:t[2] }])]) { if (p.best && !VERBS[p.best]) bad.push(`${n}: there is no verb "${p.best}"`); if (!p.he || !p.en) bad.push(`${n}: name in one language only`); }
for (const [k, v] of Object.entries(REPLIES)) if (!VERBS[v]) bad.push(`REPLIES ${k}: there is no verb "${v}"`);
const inCat = new Set(Object.values(CATS).flatMap(c => c[2].split(' '))); for (const v of Object.values(VERBS)) if (!v.on.includes('self') && !inCat.has(v.id) && !/drink|cash|press|pullups|warm|waitbus|bin/.test(v.id)) bad.push(`${v.id} is in no group of the wheel`); for (const k of inCat) if (!VERBS[k]) bad.push(`group of the wheel: there is no verb "${k}"`);
for (const [, id] of LOOT) if (id && !ITEMS[id]) bad.push(`LOOT: there is no thing "${id}"`);
const T = JSON.parse(readFileSync(path.join(ROOT, 'game/assets/things/things.pack.json'))).meta.items, G = readFileSync(path.join(ROOT, 'game/js/life/gear.js'), 'utf8'); for (const [n, i] of Object.entries(ITEMS)) if (!T[i.model] && !G.includes(`  ${i.model}(p)`)) bad.push(`${n}: no model "${i.model}"`);
console.log(`${Object.keys(VERBS).length} verbs, ${Object.keys(PROPS).length} kinds of street objects, ${Object.keys(TREES).length} plants, ${Object.keys(ITEMS).length} things, ${bad.length} mistakes`); for (const b of bad) console.log('  '+b); process.exitCode = bad.length ? 1 : 0;
