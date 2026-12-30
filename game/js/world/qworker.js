// Worker of world/quarters.js: fetches the pack of a quarter or of a landmark, unpacks it and makes its geometry (maker.js).
// serve(post) does the same on the page, for browsers in which the worker does not start.
import { Maker, arrays, frame, parts, always } from './maker.js';
import { unpack, base } from '../core/util.js';
export function serve(post) {
  let M = null, line = Promise.resolve(); const got = new Map();             // packs as they came, squeezed: a quarter that comes back costs no download
  const text = async (key, path) => { let t = got.get(key); for (let i = 0; !t; i++) try { const r = await fetch(new URL(path+'.pack.json', base)); if (!r.ok) throw new Error(r.status+' '+key); t = await r.text(); } catch (e) { if (i > 4) throw e; await new Promise(r => setTimeout(r, 400*(i+1))); } got.set(key, t); return t; };
  return d => { line = line.then(async () => { try {
    if (d.base) { await Maker.ready(); M = new Maker(d.base, d.info, d.quality); post({ ready:true }); const f = M.far(); post({ far:f }, [...arrays(f)]); return; }
    if (d.lone) { const t = await text(d.key, 'assets/landmarks/'+d.lone), p = await unpack(JSON.parse(t)), t0 = performance.now(), m = { key:d.key, ...parts(p, q => !always(q)) }; m.ms = performance.now()-t0; m.size = t.length; got.delete(d.key); post(m, [...arrays(m)]); return; }
    const t = await text(d.key, 'assets/city/q/'+d.key), p = await unpack(JSON.parse(t)), t0 = performance.now(), m = M.make({ ...frame(p.meta.i, p.meta.j), ...p }); m.ms = performance.now()-t0; m.size = t.length; post(m, [...arrays(m)]);
  } catch (x) { post({ key:d.key, err:String(x.stack || x).slice(0, 600) }); } }); };
}
if (typeof document === 'undefined') { const f = serve((m, t) => postMessage(m, t)); onmessage = e => f(e.data); }
