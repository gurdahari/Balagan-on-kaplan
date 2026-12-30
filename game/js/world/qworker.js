// Worker of world/quarters.js: fetches the pack of a quarter or of a landmark, unpacks it and makes its geometry (maker.js).
// serve(post) does the same on the page, for browsers in which the worker does not start.
import { Maker, arrays, frame, packFile, parts, always } from './maker.js';
import { unpack, base } from '../core/util.js';
export function serve(post) {
  let M = null, line = Promise.resolve(); const got = new Map();             // files as they came, squeezed: a quarter that comes back, or one beside it, costs no download
  const load = async url => { for (let i = 0; ; i++) try { const r = await fetch(new URL(url, base)); if (!r.ok) throw new Error(r.status+' '+url); return await r.json(); } catch (e) { if (i > 4) throw e; await new Promise(r => setTimeout(r, 400*(i+1))); } };
  const file = url => { let f = got.get(url); if (!f) { got.set(url, f = load(url)); f.catch(() => got.delete(url)); } return f; };
  return d => { const q = d.key && !d.lone && d.key.split('_'), f = q && file(packFile(+q[0], +q[1])); line = line.then(async () => { try {     // the download begins at once, the work goes in order
    if (d.base) { await Maker.ready(); M = new Maker(d.base, d.info, d.quality); post({ ready:true }); const f = M.far(); post({ far:f }, [...arrays(f)]); return; }
    if (d.lone) { const j = await load(`assets/landmarks/${d.lone}.pack.json`), p = await unpack(j), t0 = performance.now(), m = { key:d.key, ...parts(p, q => !always(q)) }; m.ms = performance.now()-t0; m.size = j.z?.length || 0; post(m, [...arrays(m)]); return; }
    const j = (await f)[d.key], p = await unpack(j), t0 = performance.now(), m = M.make({ ...frame(p.meta.i, p.meta.j), ...p }); m.ms = performance.now()-t0; m.size = j.z.length; post(m, [...arrays(m)]);
  } catch (x) { post({ key:d.key, err:String(x.stack || x).slice(0, 600) }); } }); };
}
if (typeof document === 'undefined') { const f = serve((m, t) => postMessage(m, t)); onmessage = e => f(e.data); }
