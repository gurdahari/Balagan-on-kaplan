// The houses of the game without a browser: import { houses } from './houses.mjs'; const { b, make, places, Plan } = await houses();
// b = { city, list, units, gates } of all quarters, like g.buildings when everything is loaded; make({ at, shut }) = the same with other bays for the shops (fronts.json); places = the businesses of all regions
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')+'/'; export const GAME = ROOT+'game/';
export async function houses() {
  globalThis.location = { search:'', href:'http://x/' }; globalThis.self = globalThis; globalThis.window = globalThis;
  globalThis.fetch = async u => { const b = fs.readFileSync(String(u).startsWith('file:') ? fileURLToPath(String(u).split('?')[0]) : GAME+String(u)); return new Response(b, { status:200, headers:{ 'content-length':String(b.length) } }); };
  globalThis.createImageBitmap = async () => ({ width:1024, height:1024, close() {} });
  const ctx = new Proxy({}, { get:(t, k) => k === 'getImageData' ? (x, y, w, h) => ({ data:new Uint8ClampedArray(w*h*4) }) : k === 'measureText' ? () => ({ width:10 }) : k in t ? t[k] : () => ({ addColorStop() {} }), set:(t, k, v) => (t[k] = v, true) }), node = () => ({ width:0, height:0, style:{}, getContext:() => ctx, appendChild() {}, classList:{ add() {}, remove() {} } });
  globalThis.document = { createElement:node, getElementById:() => null, body:node(), head:node(), addEventListener() {} };
  const { loadPack, clamp } = await import(GAME+'js/core/util.js'), { Maker, frame, whole } = await import(GAME+'js/world/maker.js'), { Plan, FRONT, out, into } = await import(GAME+'js/world/rooms/plan.js');
  const base = await loadPack('assets/city/base.pack.json'); await Maker.ready(); const H = new Maker(base, JSON.parse(fs.readFileSync(GAME+'assets/tex/mat.json')), { name:'low' }).houses, Q = [], all = [], by = new Map();
  for (const [i, j] of base.meta.quarters) { const p = await loadPack(`assets/city/q/${i}_${j}.pack.json`), q = { ...frame(i, j), meta:{ ...p.meta, biz:[], shut:[] }, buf:p.buf }; whole(q); Q.push(q); for (const B of H.decode(q)) { all.push(B); if (B.mid && B.play && !B.skip && !B.lm) (by.get(B.mid) || by.set(B.mid, []).get(B.mid)).push(B); } }
  const no = new Map(all.map(B => [B.id, B])), places = []; for (const r of JSON.parse(fs.readFileSync(ROOT+'tools/map/regions.json')).regions) if (r.places) { const D = JSON.parse(fs.readFileSync(ROOT+r.places)), times = {}; for (const [m, x, y, k, he, en, c] of D.list) { const q = `${m} ${x} ${y}`; places.push({ key:q+(times[q] = (times[q] || 0)+1), m, x, z:-y, kind:D.kinds[k], he, en, row:[x, y, base.meta.kinds.indexOf(D.kinds[k]), he, en, c] }); } }
  // without a bay of its own a business belongs to the body whose street front is nearest (as in tools/map/quarters.py)
  const home = z => { let best = null, m = 1e9; for (const B of by.get(z.m) || []) { const P = B.rings[0]; let d = 60; B.edges[0].forEach((e, i) => { if (e !== 2) return; const a = P[i], b = P[(i+1)%P.length], ux = b[0]-a[0], uz = b[1]-a[1], t = clamp(((z.x-a[0])*ux+(z.z-a[1])*uz)/(ux*ux+uz*uz || 1), 0, 1); d = Math.min(d, Math.hypot(z.x-a[0]-ux*t, z.z-a[1]-uz*t)); }); if (d < m) { m = d; best = B; } } return best; };
  const make = ({ at = {}, shut = [] } = {}) => {
    for (const q of Q) { q.meta.biz = []; q.meta.shut = []; } for (const z of places) { const a = at[z.key], own = a && no.get(a[0]), B = own && !own.skip ? own : home(z); if (B) B.quarter.meta.biz.push(B === own ? [B.n, ...z.row, ...a.slice(1)] : [B.n, ...z.row]); } for (const [id, ...s] of shut) { const B = no.get(id); B.quarter.meta.shut.push([B.n, ...s]); }
    const b = { city:H.city, list:all, units:[], gates:[] }; for (const q of Q) { H.make(q); b.units.push(...H.units); b.gates.push(...H.gates); } return b;
  };
  return { b:make(), make, places, Plan, FRONT, out, into };
}
