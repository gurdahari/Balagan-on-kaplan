// names.mjs : every sound the game asks for by name must exist.   node tools/audio/tests/names.mjs
// 1. every file named in data/sound.js and data/radio.js is in audio.json   2. every name written in a call play()/loop()/event() is known   3. files nobody asks for
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../../game'), rd = f => fs.readFileSync(path.join(root, f), 'utf8');
const idx = JSON.parse(rd('assets/audio/audio.json')), S = await import(path.join(root, 'data/sound.js')), files = new Set(Object.keys(idx)); let bad = 0;
const say = (...a) => { bad++; console.log(...a); }, used = new Set(), walk = (d, L = []) => { for (const f of fs.readdirSync(d, { withFileTypes:true })) f.isDirectory() ? walk(path.join(d, f.name), L) : /\.js$/.test(f.name) && L.push(path.join(d, f.name)); return L; };
const file = (n, w) => { used.add(n); if (!files.has(n)) say('no file   ', n, ' <- ', w); };
const event = (n, w) => { let e, q = n; while (!(e = S.EVENTS[q])) { const i = q.lastIndexOf('.'); if (i < 0) return say('no event  ', n, ' <- ', w); q = q.slice(0, i); } return e; };
for (const [n, e] of Object.entries(S.EVENTS)) { for (const k of ['s', 'm', 'f']) for (const f of e[k] || []) file(f, 'event '+n); if (e.mix) file(e.mix, 'event '+n); if (e.far) for (const f of e.far[0]) file(f, 'event '+n); for (const [m] of e.and || []) event(m, 'event '+n); if (!e.s && !e.m) say('empty     ', n); }
const src = [...walk(path.join(root, 'js')), ...walk(path.join(root, 'data'))], lit = /'([a-z0-9_.]+)'|"([a-z0-9_.]+)"/g; let calls = 0; const open = [];
for (const f of src) {
  const T = fs.readFileSync(f, 'utf8'), rel = path.relative(root, f), own = /js\/audio\//.test(f);
  for (const m of T.matchAll(/\b(play|loop|event)\(\s*/g)) {
    // first argument, brackets balanced
    let i = m.index+m[0].length, d = 0, j = i; for (; j < T.length && j < i+300; j++) { const c = T[j]; if ('([{'.includes(c)) d++; else if (')]}'.includes(c)) { if (!d) break; d--; } else if (c === ',' && !d) break; }
    const a = T.slice(i, j), before = T.slice(Math.max(0, m.index-40), m.index), line = rel+':'+T.slice(0, m.index).split('\n').length; if (/^\s*(\)|name|o\b)/.test(a) || !/(sound|\bA|\bS|\ba|this)\??\.$/.test(before) && !own) continue; const L = [...a.matchAll(lit)].map(q => q[1] || q[2]).filter(q => /[_.]/.test(q) || files.has(q)); if (!L.length) { if (!own && a) open.push(line+'  '+m[1]+'('+a.slice(0, 50)+')'); continue; }
    for (const n of L) { calls++; if (/_$/.test(n)) { if (![...files].some(q => q.startsWith(n))) say('no file   ', n+'*', ' <- ', line); else for (const q of files) if (q.startsWith(n)) used.add(q); } else m[1] === 'event' ? event(n, line) : file(n, line); }
  }
  for (const q of T.matchAll(lit)) { const n = q[1] || q[2]; if (files.has(n)) used.add(n); }
  for (const q of T.matchAll(/[`']([a-z0-9]+_(?:[a-z0-9]+_)*)(?:\$\{|')/g)) for (const n of files) if (n.startsWith(q[1])) used.add(n);
}
const rest = [...files].filter(n => !used.has(n));
console.log(`${Object.keys(S.EVENTS).length} events, ${files.size} files, ${calls} names in calls, ${bad} wrong`);
if (open.length) console.log('names made while the game runs:\n  '+open.join('\n  '));
if (rest.length) console.log(rest.length+' files nobody asks for: '+rest.join(' '));
process.exit(bad ? 1 : 0);
