// Is this Tel Aviv? Somebody walks three minutes through a street and this script writes down which typical sights really came into view: in front of him, nearer than 45 m (small things: nearer than 14), not behind a wall, for more than two seconds.
//   node tools/pulse/felt.mjs [quick | all | street:hour:day ...] [before | after] [fast] [q=low|medium|high]      day 0 = Sunday, 5 = Friday, 6 = Saturday. before = without types, rows and things lying around, after = with them; default: both; fast = few whole people, no cars, one step of the physics in eight: good enough to count, three times as quick. Real city, no browser; run it through the queue.
import { boot } from '../test/nogl.mjs'; const arg = process.argv.slice(2), Q = (arg.find(a => a.startsWith('q=')) || 'q=medium').slice(2), wait = ms => new Promise(r => setTimeout(r, ms)), T0 = Date.now();
/** streets in map metres (x east, y north); big = a big street, where the aim is eight different sights */
const WAYS = { gabirol:[1, [-431,290], [-447,560]], dizengoff:[1, [-1008,352], [-1121,600]], george:[1, [-1052,100], [-862,410]], rothschild:[1, [-676,-120], [-752,-420]], habima:[1, [-560,40], [-668,-110]], nahalat:[1, 'נחלת בנימין'], side:[0, [-584,760], [-592,985]] };
const TIMES = [[8.5,1],[13,2],[18.5,2],[23.5,4],[12,5],[11,6]], QUICK = ['dizengoff:18.5:2','gabirol:13:2','george:18.5:2','rothschild:8.5:1','habima:11:6','dizengoff:23.5:4','rothschild:12:5','side:18.5:2'];
const plan = arg.includes('all') ? Object.keys(WAYS).flatMap(w => TIMES.map(([h, d]) => [w, h, d])) : (arg.filter(a => a.includes(':')).length ? arg.filter(a => a.includes(':')) : QUICK).map(s => { const [w, h, d] = s.split(':'); return [w, +h, +(d ?? 2)]; });
/** what was typical before there were types: kinds of passers-by that one recognises at a glance */
const KIND = { dog:'dog_walker', run:'runner', sold:'soldier', tour:'tourists', pray:'on the way to prayer', culture:'theatre people' }, BIG = 45, SMALL = 14;
process.on('unhandledRejection', e => { const s = String(e?.stack || e).slice(0, 200); if (!/decodeAudioData/.test(s)) errs.push(s); }); // there is no sound here
const errs = [], e0 = console.error, g = await boot('manual&worker=0&q='+Q); await g.begin(); console.error = (...a) => { errs.push(a.map(x => x?.stack?.split('\n').slice(0, 2).join(' ') || String(x)).join(' ').slice(0, 260)); };
const STATIC = (await import('../../game/js/phys/world.js')); const mask = STATIC.groups(0xffff, STATIC.G.STATIC);
/** everything there is now that somebody from here would know again: [id, which one, x, y, z, far] */
const sights = () => {
  const L = [], t = g.town?.t ?? 0, y = (x, z) => g.city.T(x, z)+1.2, add = (id, k, x, z, far = BIG) => { if (id && x === x) L.push([id, k, x, y(x, z), z, far]); };
  for (const c of g.town?.list || []) for (const q of c.m) { const w = c.st === 'whole', d = t-q.t0, x = w ? q.p.x : q.x0+q.vx*d, z = w ? q.p.z : q.z0+q.vz*d, id = q.p.ty || KIND[c.type]; if (id) add(id, c, x, z); }
  for (const p of g.people.list) if (p.ty && !p.tw) add(p.ty, p, p.x, p.z);
  for (const q of g.pulse?.L || []) if (q.s.live?.on && q.s.phase !== 'go') add('row '+q.r.id, q, q.x, q.z);
  for (const s of g.scenes?.run || []) if (s.phase === 'play' || s.phase === 'gather' && Object.values(s.A).some(a => !a.off && !a.moving)) add('scene '+s.def.id, s, s.x, s.z);
  for (const s of g.rally?.small?.L || []) if (s.live?.on && !s.live.o?.soft && /stand|march/.test(s.phase)) add('group '+s.id, s, s.x, s.z);
  for (const s of g.types?.scenes?.() || []) add(s.id, s, s.x, s.z);
  g.lying?.near?.(g.player.pos.x, g.player.pos.z, 32, i => add('thing '+i.k, i, i.x, i.z, i.far || SMALL)); return L;
};
const inView = (s, x, y, z, yaw) => { const dx = s[2]-x, dy = s[3]-y, dz = s[4]-z, d = Math.hypot(dx, dz); if (d > s[5] || d < .8) return false; let a = Math.atan2(dx, dz)-yaw; a = Math.atan2(Math.sin(a), Math.cos(a)); if (Math.abs(a) > .74) return false; const l = Math.hypot(d, dy); return l < 1.6 || g.phys.cast(x, y, z, dx/l, dy/l, dz/l, l-.7, mask) === Infinity; };
/** nodes of the pavement from one end to the other */
const route = (A, B) => { const W = g.town.ways, a = W.near(A[0], -A[1], 90), b = W.near(B[0], -B[1], 90); if (a < 0 || b < 0) return null; const T = W.tree(b, 1500); W.work(1e9); const R = [a]; let n = a; for (let i = 0; i < 400 && n !== b; i++) { const k = T.nx[n]; if (k < 0) break; n = W.b[k]; R.push(n); } return R.map(n => [W.X[n], W.Z[n]]); };
const named = name => { let a = null, b = null, bd = 0; const L = []; for (const l of g.graph.links || []) if (JSON.stringify(l.name || l.he || '').includes(name) || l.n?.includes?.(name)) for (const s of [0, l.len]) { const p = g.graph.at(l, s, 0); L.push([p.x, -p.z]); } for (const p of L) for (const q of L) { const d = Math.hypot(p[0]-q[0], p[1]-q[1]); if (d > bd && d < 420) { bd = d; a = p; b = q; } } return a && [a, b]; };
/** everything that has to load in the background is there: the people of the town stand */
const ready = async () => { for (let i = 0; i < 400 && !(g.town?.L && g.town.can.size > 18); i++) { g.run(1, 1/30); await wait(25); } if (!g.town?.L) { console.log('the town never began'); process.exit(1); } }; await ready(); if (g.player.car) g.player.leaveNow(); // the game begins in a car
if (arg.includes('fast')) { g.people.density = .15; g.cars.density = 0; const w = g.phys.w, st = w.step; let k = 0; w.step = (...a) => { if (++k%8 === 0) st.apply(w, a); }; }
const HOW = !g.types || arg.includes('before') ? [0] : arg.includes('after') ? [1] : [0,1];
const rows = []; for (const how of HOW) for (const [w, h, d] of plan) {
  let [big, A, B] = WAYS[w]; if (typeof A === 'string') { const q = named(A); if (!q) { console.log(w, 'not found in the network of streets'); continue; } [A, B] = q; }
  if (g.types) g.types.on = !!how; if (g.pulse) g.pulse.on = !!how; if (g.lying) g.lying.on = !!how; g.life.day = d; g.sky.set(h, 'fair'); g.sky.speed = 1/60; g.player.place(A[0], -A[1], 0); g.run(2, 1/30); await wait(20); const R = route(A, B); if (!R) { console.log(w, 'no way'); continue; } g.life.day = d; g.sky.set(h, 'fair'); g.player.place(R[0][0], R[0][1], 0); g.town.fresh?.();
  for (let i = 0; i < 12; i++) { g.run(6, 1/20); await wait(4); } // the street fills
  const S = new Map(); let i = 1, x = R[0][0], z = R[0][1], yaw = 0, back = false, sum = 0, two = 0, n = 0, ppl = 0; const dt = 1/12, V = 1.42;
  for (let t = 0; t < 180; t += dt) {
    let s = V*dt; while (s > 0) { const p = R[i], dx = p[0]-x, dz = p[1]-z, e = Math.hypot(dx, dz); if (e > .05) { const a = Math.atan2(dx, dz), f = Math.atan2(Math.sin(a-yaw), Math.cos(a-yaw)); yaw += f*Math.min(1, dt*3); } if (e > s) { x += dx/e*s; z += dz/e*s; s = 0; } else { x = p[0]; z = p[1]; s -= e; i += back ? -1 : 1; if (i >= R.length) { back = true; i = R.length-2; } if (i < 0) { back = false; i = 1; } if (R.length < 2) s = 0; } }
    g.player.place(x, z, yaw); g.run(1, dt); if (Math.round(t/dt)%6 === 0) { const y = g.player.pos.y+1.65, now = new Set(); for (const q of sights()) if (inView(q, x, y, z, yaw)) { now.add(q[0]); const k = q[1]; let e = S.get(k); if (!e) S.set(k, e = { id:q[0], t:0 }); if (e.at !== t) { e.t += dt*6; e.at = t; } } sum += now.size; if (now.size > 1) two++; n++; ppl += g.town.tell ? g.town.tell(45).near : 0; await wait(0); }
  }
  const seen = [...S.values()].filter(e => e.t > 2), by = {}; for (const e of seen) by[e.id] = (by[e.id] || 0)+1; const ids = Object.keys(by); rows.push([w, h, d, ids.length, big, how]); console.log(`${how ? 'after ' : 'before'} ${w.padEnd(11)} ${String(h).padStart(4)} h day ${d} | different ${String(ids.length).padStart(2)} (aim ${big ? 8 : 3}) | in view ${(sum/n).toFixed(1)}, two or more ${Math.round(two/n*100)} % | people within 45 m ${Math.round(ppl/n)} | ${ids.sort((a, b) => by[b]-by[a]).map(k => k+(by[k] > 1 ? ' x'+by[k] : '')).join(', ') || '-'}`);
}
const avg = L => L.length ? (L.reduce((s, r) => s+r[3], 0)/L.length).toFixed(1) : '-'; for (const how of HOW) { const M = rows.filter(r => r[5] === how), B = M.filter(r => r[4]), N = M.filter(r => !r[4]); console.log(`${how ? 'AFTER ' : 'BEFORE'} big streets: ${avg(B)} different sights on average, ${B.filter(r => r[3] >= 8).length} of ${B.length} reach 8 | side streets: ${avg(N)}, ${N.filter(r => r[3] >= 3).length} of ${N.length} reach 3 | ${Math.round((Date.now()-T0)/1000)} s`); } if (errs.length) console.log('errors:', [...new Set(errs)].slice(0, 5).join('\n')); process.exit(0);
