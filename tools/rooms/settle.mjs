// Decides behind which bay every real business stands, so that each of them gets a room one can enter: node tools/rooms/settle.mjs   (10 s; run it again after a change of
// places.json, of the houses or of the rules in plan.js). Writes game/assets/city/fronts.json: { n: number of houses, at: { "house x y nr": [house, face, bay, width] }, shut: [[house, face, bay, 1 shutter down | 2 plain wall]] }
import fs from 'node:fs'; import { houses, GAME } from './houses.mjs';
const OUT = GAME+'assets/city/fronts.json', { b, make, Plan, Buildings } = await houses(), DB = JSON.parse(fs.readFileSync(GAME+'assets/city/places.json')), say = process.argv.includes('-v');
const times = {}, all = DB.list.map(([m, x, y, k, he, en]) => { const q = `${m} ${x} ${y}`; return { key:q+(times[q] = (times[q] || 0)+1), m, x, z:-y, kind:DB.kinds[k], he, en }; });
const plan = b => { const P = new Plan(b); for (const e of P.list) P.of(e); return P; }, hyp = Math.hypot; let P = plan(b);
const same = (e, z) => e.u.real && e.u.he === z.he && e.u.en === z.en && Math.abs(e.u.x-z.x) < .01 && Math.abs(e.u.z-z.z) < .01, at = {}, spot = e => [e.B.id, e.f.k, e.u.a, e.u.b-e.u.a], taken = new Set(), used = new Set(), need = [], by = new Map(); for (const e of P.list) if (e.u.real) { const k = e.u.x.toFixed(1)+' '+e.u.z.toFixed(1); (by.get(k) || by.set(k, []).get(k)).push(e); }
const lm = new Set(); for (const B of b.list) if (B.mid && (B.lm || B.skip || !B.play)) lm.add(B.mid); const free = new Set(); for (const B of b.list) if (B.mid && !(B.lm || B.skip || !B.play)) free.add(B.mid);
let stay = 0, inside = 0, none = 0; for (const z of all) { if (!free.has(z.m)) { if (lm.has(z.m)) inside++; else none++; continue; } const e = (by.get(z.x.toFixed(1)+' '+z.z.toFixed(1)) || []).find(e => same(e, z) && !used.has(e)); if (e) used.add(e); if (e?.plan) { at[z.key] = spot(e); stay++; } else need.push({ ...z, e }); }
// the others go to the nearest invented shop with a room of its own; a tower on a base shares the fronts of the base
const cand = P.list.filter(e => !e.u.real && e.plan); const pairs = []; for (const z of need) for (const c of cand) { const d = hyp(c.x-z.x, c.z-z.z), home = z.e && (c.B === z.e.B || z.e.B.on && c.B.bb[0] < z.e.B.x && c.B.bb[2] > z.e.B.x && c.B.bb[1] < z.e.B.z && c.B.bb[3] > z.e.B.z); if (d < (home ? 140 : 70)) pairs.push([d-(home ? 25 : 0)-(c.B.mid === z.m ? 15 : 0)-Math.min(12, c.plan.w*c.plan.d/8), z, c]); }
pairs.sort((a, b) => a[0]-b[0]); const done = new Set(); for (const [, z, c] of pairs) { if (done.has(z) || taken.has(c)) continue; done.add(z); taken.add(c); at[z.key] = spot(c); if (say) console.log(z.kind, z.en || z.he, 'moves', hyp(c.x-z.x, c.z-z.z).toFixed(0), 'm'); }
let shut = [], real;
for (let go = 0; go < 4; go++) {
  Buildings.settle({ n:b.list.length, at, shut }); P = plan(make()); real = P.list.filter(e => e.u.real); const no = P.list.filter(e => !e.u.real && !e.plan && !e.unit.rent && e.u.tile !== 46); console.log('round', go, 'real units', real.length, 'with a room', real.filter(e => e.plan).length, 'invented without a room', no.length); if (!no.length) break;
  shut.push(...no.map(e => [e.B.id, e.f.k, e.u.a, (e.id*2654435761 >>> 0)/4294967296 < .35 ? 1 : 2]));
}
fs.writeFileSync(OUT, JSON.stringify({ n:b.list.length, at, shut })); console.log({ places:all.length, stay, moved:done.size, 'no free front near':need.length-done.size, 'inside a landmark':inside, 'no house':none, rooms:P.list.filter(e => e.plan).length }); if (say) console.log(need.filter(z => !done.has(z)).map(z => z.kind+' '+(z.en || z.he)).join(', '));
