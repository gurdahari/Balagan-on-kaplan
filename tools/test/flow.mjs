// Watches ordinary traffic street by street: what hits what, who leaves the lane, who stands too long.
//   node tools/test/nogl.mjs 8777 'manual&q=low'      (or live.mjs; wait for "ready")
//   node tools/test/flow.mjs [port = 8777] [seconds of play = 100] ['street,street,...']      ends with an error if something hit something
import { readFileSync } from 'node:fs';
const args = process.argv.slice(2), num = args.filter(a => /^\d+$/.test(a)).map(Number), port = num[0] || 8777, secs = num[1] || 100, at = f => readFileSync(new URL(f, import.meta.url), 'utf8');
const js = async s => { const t = (await (await fetch(`http://localhost:${port}/js`, { method:'POST', body:s })).text()).split('\n')[0]; if (/^ERR/.test(t)) throw new Error(t.slice(0, 700)); try { return JSON.parse(t); } catch { return t; } };
for (let i = 0; i < 90; i++) { if (await js('window.game?.ready ? 1 : 0').catch(() => 0) === 1) break; await new Promise(q => setTimeout(q, 1000)); }
await js(at('./crash.js')); await js(at('./flow.js')); const L = args.find(a => !/^\d+$/.test(a) && !a.startsWith('-'))?.split(',') || (await js('CRASH.streets()')).slice(0, 8); let bad = 0;
for (let i = 0; i < L.length; i++) { await js(`FLOW.start(${JSON.stringify(L[i])}, ${secs}, ${i})`); for (;;) { const r = await js('FLOW.step(4000)'); for (const l of r.log) { if (/knocks, /.test(l) && !/^ *0 knocks/.test(l)) bad++; console.log(l); } if (r.done) break; } }
process.exit(bad ? 1 : 0);
