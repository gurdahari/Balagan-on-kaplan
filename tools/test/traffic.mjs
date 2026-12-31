// The traffic at ten junctions, three minutes each: accidents, slow pushing, cars that stand longer than a minute, cars over red, cars in the air.
//   node tools/test/nogl.mjs 8777 'manual&q=low'      (in another window, wait for "ready")
//   node tools/test/traffic.mjs [port = 8777] [--secs=180] [--only=0,3] [--day=2] [--h=14] [--more]      --more prints every single case
import { readFileSync } from 'node:fs';
const args = process.argv.slice(2), port = +args.find(a => /^\d+$/.test(a)) || 8777, opt = k => args.find(a => a.startsWith('--'+k+'='))?.slice(k.length+3), more = args.includes('--more');
const js = async s => { const t = (await (await fetch(`http://localhost:${port}/js`, { method:'POST', body:s })).text()).split('\n')[0]; try { const v = JSON.parse(t); try { return JSON.parse(v); } catch { return v; } } catch { return t; } };
const P = [['Ibn Gabirol / Shaul HaMelekh',-434,-301,14], ['Dizengoff / King George',-973,-220,14], ['Ibn Gabirol / Kaplan',-419,-87,18], ['Ibn Gabirol / Rabin square',-469,-750,9], ['Ibn Gabirol / Carlebach',-412,189,17], ['Kaplan / Begin',371,-56,8.5], ['Shaul HaMelekh / Begin',619,-579,17.5], ['Shaul HaMelekh / Weizmann',251,-458,9], ['HaHashmonaim / Begin',130,387,17], ['Rothschild / Marmorek',-668,89,20.5]];
await js(readFileSync(new URL('./traffic.js', import.meta.url), 'utf8')); await js(`(async () => { if (game.state !== 'play') game.begin(); game.run(30, 1/30); return 1; })()`);
const only = opt('only')?.split(',').map(Number), sum = { hits:0, nc:0, np:0, pushT:0, ns:0, redN:0, na:0, secs:0, thru:0 }; console.log('junction                         h     cars thru | crashes  contacts  pushed (s) | stood > 60 s | over red (riders) | in the air | causes');
for (let k = 0; k < P.length; k++) {
  if (only && !only.includes(k)) continue; const [a, x, z, h] = P[k], secs = +(opt('secs') || 180), o = { day:+(opt('day') || 2), h:+(opt('h') || h), cap:more ? 40 : 3 }, i = await js(`TRAFFIC.at(${x}, ${z})`);
  const r = await js(`TRAFFIC.run(${i}, ${secs}, ${JSON.stringify(o)})`); if (typeof r !== 'object') { console.log(a, r); continue; } for (const q in sum) sum[q] += r[q] ?? 0; sum.secs += secs; const p = (v, n) => String(v).padStart(n);
  console.log(`${a.slice(0, 32).padEnd(32)} ${String(o.h).padEnd(5)}${p(r.cars, 5)}${p(r.thru, 5)} |${p(r.nc, 5)}${p(r.hits, 10)}${p(r.np, 7)} (${r.pushT}) |${p(r.ns, 8)}      |${p(r.redN, 5)} (${r.redR}) |${p(r.na, 6)}      | ${Object.entries(r.whims).map(q => q.join(' ')).join(' ')}`); for (const q of ['crash', 'push', 'stand', 'red', 'air', 'off']) for (const s of r[q] || []) console.log('   ', q, s);
}
console.log(`\ntogether ${sum.secs/60} minutes, ${sum.thru} cars over the line: ${sum.nc} accidents, ${sum.hits} contacts, ${sum.np} pairs pushing (${Math.round(sum.pushT)} s), ${sum.ns} stood longer than a minute, ${sum.redN} over red, ${sum.na} in the air`);
