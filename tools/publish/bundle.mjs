// Puts the modules of the finished game into a few files: bundle.mjs <staged folder>. The artifact page holds at most 512 files, and few files start sooner than 240.
// js/lib stays as it is (large, never changes). Names inside stay readable, so that an error in the browser can be found in the source. The game in game/ needs none of this.
import fs from 'fs'; import os from 'os'; import path from 'path'; import { createRequire } from 'module'; import { execFileSync } from 'child_process';
const V = '0.28.2', D = path.resolve(process.argv[2] || ''), out = path.join(D, 'js/b'); if (!process.argv[2] || !fs.existsSync(path.join(D, 'js/boot.js'))) { console.log('usage: bundle.mjs <staged folder with js/boot.js>'); process.exit(1); }
const at = process.env.ESBUILD || path.join(os.tmpdir(), 'gta-esbuild-'+V); if (!fs.existsSync(path.join(at, 'node_modules/esbuild'))) { fs.mkdirSync(at, { recursive:true }); execFileSync('npm', ['install', '--no-audit', '--no-fund', '--silent', '--prefix', at, 'esbuild@'+V], { stdio:'inherit' }); }
const { build } = createRequire(path.join(at, 'x.js'))('esbuild'), walk = d => fs.readdirSync(d, { withFileTypes:true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
const before = [...walk(path.join(D, 'js')), ...walk(path.join(D, 'data'))].filter(f => !f.includes(path.sep+'lib'+path.sep)); if (before.some(f => !f.endsWith('.js'))) throw new Error('not only modules in js and data: '+before.filter(f => !f.endsWith('.js')).slice(0, 5));
// the worker of the quarters is a second beginning: it shares the common files with the page and keeps its name beside the file that starts it (new URL('./qworker.js', import.meta.url))
const libs = walk(path.join(D, 'js/lib')), ENTRY = { boot:'js/boot.js', qworker:'js/world/qworker.js' };
const r = await build({ absWorkingDir:D, entryPoints:ENTRY, outdir:out, bundle:true, splitting:true, format:'esm', target:'es2022', charset:'utf8', legalComments:'inline', minifyWhitespace:true, chunkNames:'c-[hash]', external:libs.map(f => './'+path.relative(D, f)), metafile:true, logLevel:'warning' });
// chunks get steady names from what is in them, so that an update replaces a file and does not add one
const files = Object.entries(r.metafile.outputs).map(([f, o]) => ({ f:path.basename(f), top:o.entryPoint || Object.entries(o.inputs).sort((a, b) => b[1].bytesInOutput-a[1].bytesInOutput)[0]?.[0] || 'none', n:Object.keys(o.inputs).length, bytes:o.bytes })), used = new Set(), names = {};
for (const q of files) { let n = ENTRY[q.f.slice(0, -3)] ? q.f : q.top.replace(/\.js$/, '').split('/').slice(-2).join('_')+'.js'; while (used.has(n)) n = '_'+n; used.add(n); names[q.f] = n; }
for (const q of files) { let t = fs.readFileSync(path.join(out, q.f), 'utf8'); for (const k in names) t = t.replaceAll('./'+k, './'+names[k]); fs.rmSync(path.join(out, q.f)); q.t = t; }
for (const q of files) fs.writeFileSync(path.join(out, names[q.f]), q.t);
for (const f of before) fs.rmSync(f); for (const d of ['js', 'data']) { const clean = p => { for (const e of fs.readdirSync(p, { withFileTypes:true })) if (e.isDirectory()) clean(path.join(p, e.name)); if (!fs.readdirSync(p).length) fs.rmdirSync(p); }; clean(path.join(D, d)); }
const h = path.join(D, 'index.html'), t = fs.readFileSync(h, 'utf8'); if (!t.includes('src="js/boot.js"')) throw new Error('index.html does not start js/boot.js'); fs.writeFileSync(h, t.replace('src="js/boot.js"', 'src="js/b/boot.js"'));
for (const q of files) console.log(`  js/b/${names[q.f].padEnd(28)} ${(q.bytes/1e6).toFixed(2)} MB from ${q.n} modules`);
