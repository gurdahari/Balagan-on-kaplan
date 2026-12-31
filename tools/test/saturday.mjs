// The Saturdays of the game, without a picture:  node tools/test/saturday.mjs [-v] [--only=turns,first,next]
// turns: one week the right, the next week the left, no Saturday without; first: a new story at 16:06, Kaplan is closed, nothing points to the rally, the stage goes up, people come from six, most of them are there at seven; next: a week later the other side
import { boot } from './nogl.mjs';
const errs = [];
process.on('unhandledRejection', e => { if (!/decodeAudioData|reading 'then'/.test(e?.stack || '')) errs.push('promise '+(e?.stack || e).slice(0, 300)); }); /* the stub of the sound gives no promise */
const V = process.argv.includes('-v'), only = process.argv.find(a => a.startsWith('--only='))?.slice(7).split(','), out = console.log.bind(console); console.warn = () => {}; console.error = (...a) => errs.push(a.map(q => q?.stack || String(q)).join(' ').slice(0, 300));
const g = await boot('manual&q=low'), C = g.rally.cal, r = g.rally, P = g.player, wait = ms => new Promise(f => setTimeout(f, ms)), run = s => g.run(Math.round(s*60)), hm = h => String(Math.floor(h%24)).padStart(2, '0')+':'+String(Math.floor(h%1*60)).padStart(2, '0'); let bad = 0; const ok = (s, q) => { if (!q) bad++; if (!q || V) out(q ? 'ok  ' : 'BAD ', s); }, want = n => !only || only.includes(n), t0 = performance.now();
const { rng, clamp } = await import('../../game/js/core/util.js'), { OFF } = await import('../../game/js/crowd/flow.js');
const there = () => { const K = r.crowd; let n = 0; for (let a = 0; a < K.n0; a++) if (K.st[a] !== OFF) n++; return n; }, doors = () => g.missions.doors.concat(g.missions.nav || []), marks = () => g.blips().filter(b => !doors().some(d => Math.hypot(d.x-b.x, d.z-b.z) < 3) && b.x > -430 && b.x < 372 && b.z > -100 && b.z < -30 && b.ch).length+(g.route ? 1 : 0);
/** until the rally stands, with the clock of the page running */
const until = async (f, s = 90) => { for (let i = 0; i < s*4; i++) { if (f()) return true; await wait(120); if (!r.busy && g.state === 'play') run(.25); } return f(); };
if (want('turns')) {
  const o = Object.create(Object.getPrototypeOf(C)), L = []; o.g = { sky:{ hours:0 }, life:{ day:6 } }; o.S = { n:1, news:.5, plan:[], last:{} }; for (let i = 0; i < 300; i++) { const q = rng(i*7919+3); o.S.n++; o.S.news = clamp(q(), .08, 1); o.S.plan = []; o.saturday(q, o.S.n*24, () => {}, () => {}); L.push(o.S.plan.find(q => q.k === 'rally')?.era || 0); }
  ok(`300 Saturdays: right ${L.filter(e => e === 2026).length}, left ${L.filter(e => e === 2023).length}, without ${L.filter(e => !e).length}, first ${L[0]}`, L[0] === 2026 && L.every((e, i) => e && (!i || e !== L[i-1])));
}
const evening = async (title, era) => {
  const q = () => C.S.plan.find(q => q.k === 'rally'); ok(`${title}: today comes ${q()?.era}`, q()?.era === era); P.leaveNow?.(); P.place(-330, -60, 1.5); let m = 0; const site = [];
  for (const h of [14.6, 15.5, 16.5, 17.2, 17.9]) { if (g.sky.hours > h) continue; g.sky.hours = h; run(.8); await until(() => r.setup.on, 20); run(1.2); m += marks(); site.push(hm(h)+' '+(r.setup.on ? Math.round(r.setup.k*100)+' %, crew '+r.setup.P.length+', lorries '+r.setup.cars.length : r.busy || r.on ? 'people' : '-')); } out(`     the street in the afternoon: ${site.join(', ')}`); ok(title+': Kaplan is closed to cars', C.shut || r.on || r.busy); ok(title+': the stage goes up', site.length && !site.some((q, i) => / -/.test(q)));
  g.sky.hours = 17.97; const a = performance.now(); ok(title+': the first people come by themselves', await until(() => r.on && g.state === 'play')); out(`     from ${hm(g.sky.hours)}, ready after ${((performance.now()-a)/1000).toFixed(1)} s`); ok(`${title}: it is ${r.R?.he}`, r.R?.era === era);
  const N = [], K = r.course; for (const h of [18.1, 18.5, 19, 19.5, 19.95]) { g.sky.hours = h; K.t = (h-18)/2*K.len; for (let i = 0; i < 260; i++) K.fill(K.n*K.share()); run(.5); m += marks(); N.push([h, there()]); } const n = r.crowd.n0, at = h => (N.find(q => q[0] === h)?.[1] || 0)/n; out(`     people of ${n}: ${N.map(q => hm(q[0])+' '+q[1]).join(', ')}, part "${r.phase}"`);
  ok(`${title}: at seven most of them are there (${Math.round(at(19)*100)} %)`, at(19) > .55 && at(18.1) < .3); ok(title+': nothing on the map points there', !m);
};
if (want('first')) { C.on = true; g.missions.save.reset(); C.fresh(); g.begin(); g.missions.quiet = 1e9; g.cars.density = .4; await wait(200); run(2); ok(`a new story begins on ${g.hud.wday.textContent} ${g.hud.clock.textContent}`, g.life.day === 6); await evening('first Saturday', 2026); }
if (want('next')) { if (!want('first')) { C.on = true; g.begin(); C.S.era = 2026; } r.stop(); C.mine = null; g.life.day = 5; g.sky.hours = 14; run(1); C.S.n += 5; g.life.day = 6; g.sky.hours = 14.3; run(1.5); await evening('a week later', 2023); }
out(errs.length ? 'ERRORS '+[...new Set(errs)].slice(0, 5).join('\n') : 'no errors', bad ? bad+' BAD' : 'all fine', ((performance.now()-t0)/1000).toFixed(0)+' s'); process.exit(bad || errs.length ? 1 : 0);
