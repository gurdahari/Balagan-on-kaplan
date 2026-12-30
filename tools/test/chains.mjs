// A thousand beginnings in streets made of numbers, without a picture: how many different chains come out of the rules, how long they are, whether they end, and the most beautiful as sentences.
//   node tools/test/chains.mjs [how many = 1000] [seed = 2026] [--all: print every story] [--he | --en] [--use: how often each deed] [--after: what follows what] [--grow]
import { Minds, deed } from '../../game/js/life/minds.js';
import { Street, play } from '../../game/js/life/street.js';
import { story, sentence } from '../../game/js/life/tell.js';
import { rng } from '../../game/js/core/util.js';
import { PLACES, DEEDS, WORLD, STARTS, KINDS, ROLES, GOODS } from '../../game/data/minds.js';
const args = process.argv.slice(2), num = args.filter(a => /^\d+$/.test(a)).map(Number), N = num[0] || 1000, SEED = num[1] || 2026, has = f => args.includes(f), P = Object.keys(PLACES);
const role = m => m ? m === 'player' ? 'player' : m.role : '-', sig = c => c.log.map(e => role(e.who)+'.'+(e.deed || e.kind)+(e.to ? '>'+role(e.to) : '')).join(' '), verbs = c => c.log.map(e => e.deed || e.kind).join(' ');

/** runs n streets; opt can take away or add rows */
function run(n, { deeds = DEEDS, world = WORLD, seed = SEED, tune = null, place = null } = {}) {
  const out = []; for (let i = 0; i < n; i++) {
    const r = rng(seed*7919+i*104729), S = new Street(place || P[i%P.length], r), M = new Minds(S, r); if (deeds !== DEEDS || world !== WORLD) M.load(deeds, world); if (tune) for (const m of S.m) tune(m, r); let c = null; S.ended = q => { c = q; }; for (let k = 0; k < 9 && !S.start(M); k++); if (M.chains.length) c = M.chains[0]; play(M, S); if (!c) continue; if (!c.end) c.end = 'open'; c.S = S; out.push(c);
  } return out;
}
/** the same one doing the same to the same again, or two who go round in circles */
function loop(c) { const seen = new Set(); for (const e of c.log) { const k = (e.who?.id ?? '-')+(e.deed || e.kind)+(e.to?.id ?? (e.what?.id || '-')); if (e.who && seen.has(k)) return k; seen.add(k); } const v = c.log.map(e => (e.who?.id ?? '-')+(e.deed || e.kind)); for (let L = 1; L <= 4; L++) for (let i = 0; i+3*L <= v.length; i++) { let k = 0; while (k < 2*L && v[i+k] === v[i+k+L]) k++; if (k === 2*L) return v.slice(i, i+L).join(' '); } return null; }
const mean = L => L.reduce((a, b) => a+b, 0)/Math.max(1, L.length), pct = (a, b) => (100*a/Math.max(1, b)).toFixed(1)+' %';
/** how many ways a street can go: the spread of what comes next (perplexity) per step, over the length of a typical chain. Counts what is likely, not what is merely possible */
function space(L) { const T = {}; let steps = 0; for (const c of L) for (const e of c.log) { if (!e.by) continue; const k = e.by.kind, q = T[k] ||= { n:0, m:{} }, v = (e.deed || e.kind)+'>'+role(e.who); q.n++; q.m[v] = (q.m[v] || 0)+1; steps++; } let H = 0; for (const k in T) { const q = T[k]; let h = 0; for (const v in q.m) { const p = q.m[v]/q.n; h -= p*Math.log(p); } h += (Object.keys(q.m).length-1)/(2*q.n); H += h*q.n/steps; } return { b:Math.exp(H), len:steps/L.length, log10:H*steps/L.length/Math.LN10 }; }

const t0 = performance.now(), R = run(N), ms = performance.now()-t0;
const long = R.filter(c => c.log.length > 1), S1 = new Set(R.map(sig)), S2 = new Set(R.map(verbs)), self = R.filter(c => c.end === 'self').length, loops = R.map(loop).filter(Boolean), len = R.map(c => c.log.length), deep = R.map(c => Math.max(...c.log.map(e => e.step))), act = R.map(c => c.who.size), use = {}, kinds = {};
for (const c of R) for (const e of c.log) if (e.by) use[e.deed || '~'+e.kind] = (use[e.deed || '~'+e.kind] || 0)+1; const sp = space(R);
console.log(`${R.length} beginnings in ${P.length} kinds of street, ${(ms/1000).toFixed(1)} s (${(ms/R.length).toFixed(2)} ms each)`);
console.log(`different chains (who did what to whom): ${S1.size} · different sequences of verbs: ${S2.size} · beginnings nobody cared about: ${R.length-long.length}`);
console.log(`length: ${mean(len).toFixed(1)} happenings on average, longest ${Math.max(...len)} · causes in a row: ${mean(deep).toFixed(1)}, longest ${Math.max(...deep)} · people: ${mean(act).toFixed(1)}, most ${Math.max(...act)} · lasts ${mean(R.map(c => (c.t1 || 0)-c.t0)).toFixed(0)} s`);
console.log(`end by themselves: ${self} (${pct(self, R.length)}) · stopped by a limit: ${R.length-self} · loops: ${loops.length}${loops.length ? ' '+loops.slice(0, 5).join(' | ') : ''}`);
console.log(`what can come next: ${sp.b.toFixed(1)} equally likely ways per step, ${sp.len.toFixed(1)} steps -> about 10^${sp.log10.toFixed(1)} likely chains`);
if (has('--use')) console.log(Object.entries(use).sort((a, b) => b[1]-a[1]).map(([k, n]) => k+' '+n).join(' · ')+'\nnever: '+Object.keys(DEEDS).filter(d => !use[d]).join(' '));

if (has('--after')) { const T = {}, n = {}; for (const c of R) for (const e of c.log) { n[e.kind] = (n[e.kind] || 0)+1; const kids = c.log.filter(q => q.by === e); if (!kids.length) (T[e.kind] ||= {}).nothing = (T[e.kind].nothing || 0)+1; for (const q of kids) { const v = (q.deed || '~'+q.kind)+(q.who === e.to ? '' : q.who === e.who ? '<' : '*'); (T[e.kind] ||= {})[v] = (T[e.kind][v] || 0)+1; } } for (const k in n) console.log(k.padEnd(9), n[k], '->', Object.entries(T[k] || {}).sort((a, b) => b[1]-a[1]).slice(0, 12).map(([v, q]) => v+' '+(q/n[k]).toFixed(2)).join(' · ')); console.log('(<  = by the one who did it, * = by a witness, ~ = nobody meant it)'); }

/** beautiful = different things happen, feelings turn round, several people, not too long, and the end is not a sulk */
function beauty(c) { const n = c.log.length; if (n < 5 || n > 11) return -1; const G = { apology:1, forgive:1, truce:1, return:1.6, kiss:1.6, accept:1.4, dance:.9, sing:.9, treat:1.2, gift:.8, lend:1, hug:.9, invite:.9, confess:1.1, loose:.6, snatch:.8, roll:.8, lick:1.1, music:.5, jam:.4, brake:.4, bet:.6, call:.8, arrive:1, queue:.7, defend:1, laughoff:.6, jealous:.8, posing:.7, sell:.6, heal:.8, topple:.5 }, seen = new Set(), who = new Set(); let s = 0, turn = 0, last = 0; for (const e of c.log) { const k = e.deed || e.kind; if (!seen.has(k)) s += (G[k] ?? G[e.kind] ?? .15); seen.add(k); if (e.who) who.add(e.who.role); const v = KIND(e.kind); if (v && last && v !== last) turn++; if (v) last = v; } const end = c.log[n-1]; return s/Math.sqrt(n)+turn*.18+who.size*.16+seen.size/n*.8+((G[end.deed] ?? G[end.kind] ?? 0) > .7 ? .5 : 0); }
const KIND = k => /blow|shove|insult|shout|threat|accuse|splash|hurl|theft|broken|breakup|stoodup|crash|snatch|topple|spill|roll|fall/.test(k) ? -1 : /help|gift|return|apology|forgive|truce|kiss|accept|hug|joke|laugh|sing|dance|treat|cheer|lend|confess/.test(k) ? 1 : 0;
const print = (c, i) => { const p = c.S.P; if (!has('--en')) console.log(`${i+1}. ${story(c, 0, p)}`); if (!has('--he')) console.log(`${has('--en') ? i+1+'.' : '  '} ${story(c, 1, p)}`); };
if (has('--all')) long.forEach(print); else { const best = long.map(c => [beauty(c), c]).sort((a, b) => b[0]-a[0]), used = {}, L = []; for (const [, c] of best) { const f = c.log[0].kind; if ((used[f] || 0) >= 2) continue; used[f] = (used[f] || 0)+1; L.push(c); if (L.length >= 20) break; } console.log('\nThe twenty most beautiful:'); L.forEach(print); }
if (loops.length || self < R.length*.9) process.exitCode = 1;
