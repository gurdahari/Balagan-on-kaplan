// Mesh reduction for build_avatars.py with meshoptimizer (MIT, Arseny Kapoulkine).  Usage: MESHOPT=<dir with node_modules> node simplify.mjs in.json out.json
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const dir = process.env.MESHOPT || process.cwd(), req = createRequire(path.join(dir, 'x.js'));
const { MeshoptSimplifier: S } = await import(pathToFileURL(req.resolve('meshoptimizer')).href); await S.ready;
const dec = (s, T) => { const b = Buffer.from(s, 'base64'); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); }, enc = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');
const jobs = JSON.parse(fs.readFileSync(process.argv[2])), out = [];
for (const j of jobs) {
  const ix = dec(j.ix, Uint32Array), p = dec(j.pos, Float32Array), a = dec(j.attr, Float32Array), lock = j.lock ? dec(j.lock, Uint8Array) : null;
  const [n, err] = S.simplifyWithUpdate(ix, p, 3, a, j.na, j.weights, lock, j.target * 3, j.error, j.flags);
  out.push({ ix: enc(ix.slice(0, n)), pos: enc(p), attr: enc(a), err });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
