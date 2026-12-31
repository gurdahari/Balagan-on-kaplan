// The houses of the game without a browser: import { houses } from './houses.mjs'; const { make, places, Plan } = await houses();
// make({ at, shut }) = { city, list, units, gates } of all quarters, like g.buildings when everything is loaded, with these bays for the shops (fronts.json); places = the businesses of all regions and the institutions
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')+'/'; export const GAME = ROOT+'game/';
/** what the modules of the game expect from a browser */
function page() {
  globalThis.location = { search:'', href:'http://x/' }; globalThis.self = globalThis; globalThis.window = globalThis;
  globalThis.fetch = async u => { const b = fs.readFileSync(String(u).startsWith('file:') ? fileURLToPath(String(u).split('?')[0]) : GAME+String(u)); return new Response(b, { status:200, headers:{ 'content-length':String(b.length) } }); };
  globalThis.ImageData = class { constructor(d, w, h) { if (typeof d === 'number') { h = w; w = d; d = new Uint8ClampedArray(w*h*4); } this.data = d; this.width = w; this.height = h; } }; globalThis.createImageBitmap = async () => ({ width:1024, height:1024, close() {} });
  const ctx = new Proxy({}, { get:(t, k) => k === 'getImageData' ? (x, y, w, h) => ({ data:new Uint8ClampedArray(w*h*4) }) : k === 'measureText' ? () => ({ width:10 }) : k in t ? t[k] : () => ({ addColorStop() {} }), set:(t, k, v) => (t[k] = v, true) }), node = () => ({ width:0, height:0, style:{}, getContext:() => ctx, appendChild() {}, classList:{ add() {}, remove() {} } });
  globalThis.document = { createElement:node, getElementById:() => null, body:node(), head:node(), addEventListener() {} };
}
const J = f => import(GAME+'js/'+f), info = () => JSON.parse(fs.readFileSync(GAME+'assets/tex/mat.json')), pack = async (i, j) => { const [{ fromFile, unpack }, { packFile }] = await Promise.all([J('core/util.js'), J('world/maker.js')]); return unpack(await fromFile(packFile(i, j), i+'_'+j)); };
export const kit = { page, pack, info, J };
export async function houses({ kinds:ready } = {}) {
  page(); const { loadPack, clamp } = await J('core/util.js'), { Maker, frame, whole } = await J('world/maker.js'), { Buildings } = await J('world/buildings.js'), { Plan, FRONT, out, into } = await J('world/rooms/plan.js'), { institutions, READY } = await J('world/rooms/inst.js'); if (ready) READY.splice(0, 99, ...ready);
  const base = await loadPack('assets/city/base.pack.json'); await Maker.ready(); const M = new Maker(base, info(), { name:'low' }), H = M.houses, G = M.ground, Q = [], all = [], by = new Map(), kinds = base.meta.kinds, kind = k => kinds.includes(k) ? kinds.indexOf(k) : kinds.push(k)-1;
  for (const [i, j] of base.meta.quarters) { const p = await pack(i, j), q = { ...frame(i, j), meta:{ ...p.meta, biz:[], shut:[], full:[] }, buf:p.buf }; whole(q); Q.push(q); const L = H.decode(q); for (const [n, e, was] of p.meta.gate || []) L[n].edges[0][e] = was; for (const B of L) { all.push(B); if (B.mid && B.play && !B.skip && !B.lm) (by.get(B.mid) || by.set(B.mid, []).get(B.mid)).push(B); } }
  const no = new Map(all.map(B => [B.id, B])), places = [], regions = JSON.parse(fs.readFileSync(ROOT+'tools/map/regions.json')).regions; for (const r of regions) if (r.places) { const D = JSON.parse(fs.readFileSync(ROOT+r.places)), times = {}; for (const [m, x, y, k, he, en, c] of D.list) { const q = `${m} ${x} ${y}`; places.push({ key:q+(times[q] = (times[q] || 0)+1), m, x, z:-y, kind:D.kinds[k], he, en, row:[x, y, kind(D.kinds[k]), he, en, c] }); } }
  // houses that belong to everybody (data/institutions.js, rooms/inst.js): one more business each; the walls at their gate count as walls at the street (edges: which ones changed)
  // shop walls that stand back from the street line, chosen by hand (tools/map/places_fix.json, front: house, x, y north)
  const was = all.map(B => B.edges[0].slice()), edges = []; for (const [m, x, y] of JSON.parse(fs.readFileSync(ROOT+'tools/map/places_fix.json')).front || []) { let best = null, d = 1e9; for (const B of by.get(m) || []) B.rings[0].forEach((a, i) => { const b = B.rings[0][(i+1)%B.rings[0].length], ux = b[0]-a[0], uz = b[1]-a[1], t = clamp(((x-a[0])*ux+(-y-a[1])*uz)/(ux*ux+uz*uz || 1), 0, 1), q = Math.hypot(x-a[0]-ux*t, -y-a[1]-uz*t); if (q < d) { d = q; best = [B, i]; } }); if (best) best[0].edges[0][best[1]] = 2; else console.log('front: no house', m); }
  for (const [m, x, y, k, he, en, c, inst, B] of institutions(all, places.map(z => [z.m, z.x, -z.z, z.row[2]]), kinds)) places.push({ key:'inst '+inst.id, m, x, z:-y, kind:k, he, en, inst, B, row:[x, y, kind(k), he, en, c] }); all.forEach((B, n) => B.edges[0].forEach((e, i) => { if (e !== was[n][i]) edges.push([B.id, i]); }));
  // without a bay of its own a business belongs to the body whose street front is nearest (as in tools/map/quarters.py)
  const home = z => { let best = null, m = 1e9; for (const B of by.get(z.m) || []) { const P = B.rings[0]; let d = 60; B.edges[0].forEach((e, i) => { if (e !== 2) return; const a = P[i], b = P[(i+1)%P.length], ux = b[0]-a[0], uz = b[1]-a[1], t = clamp(((z.x-a[0])*ux+(z.z-a[1])*uz)/(ux*ux+uz*uz || 1), 0, 1); d = Math.min(d, Math.hypot(z.x-a[0]-ux*t, z.z-a[1]-uz*t)); }); if (d < m) { m = d; best = B; } } return best; };
  // an institution without a bay does not exist, except one that owns its house while the bays are still being looked for (no set)
  const make = set => {
    const { at = {}, shut = [] } = set || {};
    for (const q of Q) { q.meta.biz = []; q.meta.shut = []; q.meta.full = []; } for (const B of all) if (B.full) B.quarter.meta.full.push([B.n, B.full]); for (const z of places) { const a = at[z.key]; if (z.inst && !a && (set || !z.inst.full)) continue; const own = a && no.get(a[0]), B = own && !own.skip ? own : z.B || home(z); if (B) B.quarter.meta.biz.push([B.n, ...z.row, ...(B === own ? a.slice(1) : []), ...(z.inst ? [z.inst] : [])]); } for (const [id, ...s] of shut) { const B = no.get(id); B.quarter.meta.shut.push([B.n, ...s]); }
    const b = { city:H.city, list:all, units:[], gates:[] }; for (const q of Q) { H.make(q); b.units.push(...H.units); b.gates.push(...H.gates); } return b;
  };
  /** walls and fences of the whole ground, and what the ground is made of: surface(x, z) */
  const ground = () => { const T = []; for (const q of Q) { G.grids.set(q.i*4096+q.j, G.make(q).grid); T.push(...G.wallTris, ...G.fenceTris); } return { walls:T, surface:(x, z) => G.surface(x, z) }; };
  /** lamps, trees and so on as the map data have them, by region: { city:{ meta, buf }, no(i) } */
  const things = async () => { const L = []; for (const r of regions) { const { meta, buf } = await loadPack('../'+r.city), o = meta.org || [0, 0], pp = Float64Array.from(buf.pp, (v, i) => v+o[i%2]*20); L.push({ city:{ meta, buf:{ pp, pa:buf.pa } }, no:i => buf.pk ? buf.pk[i] : r.id*1e6+i }); } return L; };
  return { list:all, make, places, edges, ground, things, Buildings, Plan, FRONT, out, into };
}
/** the whole city as something to walk in: b = { list, units, gates, gate(G, open) }, phys with ground, walls, trees, street furniture and tables. phys.focus([{ x, z }]) brings the small things of a place */
export async function world(near) {   // near = [x, y, r] metres of the map: only the quarters around this point, a few seconds instead of half a minute
  page(); const [{ loadPack }, { City }, { Graph }, { Maker, frame }, { Ground }, { Buildings }, { Fields }, { Plants }, { Props }, { Dining }, { Physics, GR, H }, { Plan, FRONT, out, into }] = await Promise.all(['core/util', 'world/city', 'world/graph', 'world/maker', 'world/ground', 'world/buildings', 'world/field', 'world/plants', 'world/props', 'world/dining', 'phys/world', 'world/rooms/plan'].map(f => J(f+'.js')));
  const base = await loadPack('assets/city/base.pack.json'), city = new City(base, true), graph = city.graph = new Graph(city), any = new Proxy(function () {}, { get:(t, k) => k === Symbol.toPrimitive ? () => 0 : any, apply:() => any }), R = { scene:{ add() {} }, r:any, sun:[], preset:'low', q:{ name:'low', detail:1, view:1e4, msaa:0, aniso:1 } }, tex = new Proxy({ info:[] }, { get:(t, k) => t[k] ?? null }), phys = await Physics.create(), plants = await Plants.load(), run = r => { if (!r?.next) return r; for (;;) { const e = r.next(); if (e.done) return e.value; } };
  await Maker.ready(); const M = new Maker(base, info(), { name:'low' }), ground = new Ground(city, tex, null, true), b = Object.assign(Object.create(Buildings.prototype), { city, phys, gc:new Map(), list:[], units:[], gates:[] }), g = { city, graph, ground, plants, buildings:b, phys, R, nights:{ few:() => [] }, fields:new Fields(R.scene) }; plants.build(city, tex, R, g.fields); g.props = new Props(city, tex, R, g.fields, phys); g.dining = new Dining(g);
  for (const [n, [i, j]] of base.meta.quarters.entries()) {
    if (near && Math.hypot(Math.max(0, i*256-near[0], near[0]-i*256-256), Math.max(0, j*256-near[1], near[1]-j*256-256)) > (near[2] || 60)) continue;
    const p = await pack(i, j), q = { ...frame(i, j), meta:p.meta, buf:p.buf, own:{}, on:new Set(), t0:0, tn:0 }, m = M.make(q), { units, gates } = M.houses; for (let k = 0; k < n; k++) q.t0 += base.buf.tn[k]; q.tn = base.buf.tn[n]; run(phys.quarter(m.solid)); ground.grids.set(i*4096+j, m.ground.grid); b.units.push(...units); b.gates.push(...gates); b.doors(gates); q.built = { units, gates, posts:m.houses.posts || [], ways:m.houses.ways };
    q.own.plants = run(plants.load(q)); run(plants.trunks(q.own.plants, phys)); q.own.props = run(g.props.load(q)); q.own.dining = run(g.dining.load(q));
  }
  return { b, g, phys, GR, H, city, Plan, FRONT, out, into };
}
