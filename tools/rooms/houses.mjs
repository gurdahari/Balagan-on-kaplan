// The houses of the game without a browser: node import { houses } from './houses.mjs'; const { b, Plan, FRONT } = await houses({ settled:true });
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
export const GAME = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../game')+'/';
export async function houses(o = {}) {
  globalThis.location = { search:'', href:'http://x/' }; globalThis.self = globalThis; globalThis.window = globalThis;
  globalThis.fetch = async u => { let p = String(u).startsWith('file:') ? fileURLToPath(String(u).split('?')[0]) : GAME+String(u); if (o.fronts && /fronts\.json$/.test(p)) p = o.fronts; if (/fronts\.json$/.test(p) && (!o.settled || !fs.existsSync(p))) return new Response('null'); const b = fs.readFileSync(p); return new Response(b, { status:200, headers:{ 'content-length':String(b.length) } }); };
  globalThis.createImageBitmap = async () => ({ width:1024, height:1024, close() {} });
  const ctx = new Proxy({}, { get:(t, k) => k === 'getImageData' ? (x, y, w, h) => ({ data:new Uint8ClampedArray(w*h*4) }) : k === 'measureText' ? () => ({ width:10 }) : k in t ? t[k] : () => ({ addColorStop() {} }), set:(t, k, v) => (t[k] = v, true) }), node = () => ({ width:0, height:0, style:{}, getContext:() => ctx, appendChild() {}, classList:{ add() {}, remove() {} } });
  globalThis.document = { createElement:node, getElementById:() => null, body:node(), head:node(), addEventListener() {} };
  const { loadPack } = await import(GAME+'js/core/util.js'), { City } = await import(GAME+'js/world/city.js'), { Buildings } = await import(GAME+'js/world/buildings.js'), { Landmarks } = await import(GAME+'js/world/landmarks.js'), { Plan, FRONT, out, into } = await import(GAME+'js/world/rooms/plan.js');
  const [pack, lms] = await Promise.all([loadPack('assets/city/city.pack.json'), Landmarks.load().catch(() => []), Buildings.load()]), city = new City(pack), q = { name:'low' }, tex = new Proxy({ info:[] }, { get:(t, k) => t[k] ?? null });
  const make = () => new Buildings(city, tex, { scene:{ add() {} }, q }, q, lms.flatMap(l => l.meta.replaces || [])); const { Ground } = await import(GAME+'js/world/ground.js'), ground = () => new Ground(city, tex, { scene:{ add() {} }, q:{ name:'low', detail:1 } }); return { b:make(), make, city, ground, Buildings, Plan, FRONT, out, into };
}
