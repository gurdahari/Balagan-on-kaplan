// Everything the light AI chooses from, for the sentence model: node tools/brain/texts.mjs <out.json> -> { id, kind, he, en, need } of all lines that go through Lines.pick, the beginnings of the conversations (kind 'talk') and the atoms of a situation (kind 'atom').
// Written speech that has a fixed order (scenes sc_*, threads) is not chosen line by line, so it is left out.
import { writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import { ATOMS, events } from './atoms.mjs';
import { needs, SEEN } from '../../game/data/brain/truth.js';
const D = pathToFileURL(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../game/data')).href;
const plain = s => s.replace(/\{([^{}|]*)\|([^{}|]*)\}/g, '$1').replace(/<([^<>|]*)\|([^<>|]*)>/g, '$1').replace(/ ?\.\.\. ?/g, ' ').replace(/\s+/g, ' ').trim();
export async function texts() {
  const m = await import(D+'/dialogue/index.js'), { BARKS } = await import(D+'/people.js'), { KINDS } = await import(D+'/minds.js'), out = [], put = (id, kind, he, en, o) => { const n = kind === 'talk' ? [] : [...needs(id, kind, en, o).flat(), ...(SEEN[kind] || '').split(/[ |]/)].filter(a => a && a[0] !== '!'); out.push({ id, kind, he:plain(he), en:plain(en), need:[...new Set(n)] }); };
  for (const k in BARKS) BARKS[k].forEach((q, i) => put(`b_${k}_${i}`, 'b_'+k, q[0], q[1], {}));
  for (const k in m.LINES) if (!/^sc_/.test(k)) for (const q of m.LINES[k]) put(q[0], k, q[1], q[2], q[3] || {});
  for (const T of m.TALKS) put(T.id, 'talk', T.lines.slice(0, 4).map(l => l[1]).join(' '), T.lines.slice(0, 4).map(l => l[2]).join(' '), {});
  for (const a of [...ATOMS, ...events(KINDS)]) if (a.en) out.push({ id:a.id, kind:'atom', he:a.he, en:a.en, w:a.w, group:a.group });
  return out;
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { const T = await texts(); writeFileSync(process.argv[2], JSON.stringify(T)); const n = k => T.filter(t => t.kind === k).length; console.log(T.length, 'texts:', n('atom'), 'atoms,', n('talk'), 'talks,', T.length-n('atom')-n('talk'), 'lines'); }
