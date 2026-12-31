// The files of the game on this computer: loads them from the open site, keeps every file under its sha256, renews them. No Electron in here: main.cjs hands over `fetch`, test.mjs Node's own.
//   <dir>/files/<sha256>   the files, shared by all versions, so that two versions never mix      <dir>/now.json   the installed version = the site's files.json (tools/publish/files.py)
const { createHash } = require('crypto'), fs = require('fs'), { join } = require('path'), P = fs.promises;
const sum = b => createHash('sha256').update(b).digest('hex'), nap = ms => new Promise(r => setTimeout(r, ms));
/** an error with the reason that the loading page shows: line = no internet, site = it answers something else, old = this program, space, disk */
const bad = (why, m, o) => Object.assign(new Error(m), { why }, o);
/** work on the disk; Windows says "in use" while a virus scanner looks at a new file */
const disk = async f => { for (let k = 0;; k++) try { return await f(); } catch (e) { if (k > 7 || !/^(EPERM|EACCES|EBUSY)$/.test(e.code)) throw bad(e.code === 'ENOSPC' ? 'space' : 'disk', e.message); await nap(40*2**k); } };
/** is version a ("1.10.2") later than b? */
const later = (a, b) => { const x = String(a).split('.'), y = String(b).split('.'); for (let i = 0; i < 3; i++) { const d = (+x[i] || 0)-(+y[i] || 0); if (d) return d > 0; } return false; };
/** files.json -> { version, text, files: path -> [size, sha256], by: sha256 -> [size, path], bytes }; nothing in it is trusted. own = version of this program; `need` in the list = the oldest program that can run the game */
function read(text, own) {
  let j; try { j = JSON.parse(text); } catch { throw bad('site', 'files.json: no list'); } if (j?.v > 1 || j?.need && own && later(j.need, own)) throw bad('old', `needs a program of version ${j.need || '?'}, this is ${own}`); if (j?.v !== 1) throw bad('site', 'files.json: kind '+j?.v);
  const files = new Map(Object.entries(j.files || {})), by = new Map(); let bytes = 0; if (!files.has('index.html') || files.size > 20000) throw bad('site', 'files.json: no game');
  for (const [p, f] of files) { const [n, s] = Array.isArray(f) ? f : []; if (!/^[\w-][\w.-]*(\/[\w-][\w.-]*)*$/.test(p) || !(Number.isInteger(n) && n >= 0 && n < 1e9) || !/^[0-9a-f]{64}$/.test(s)) throw bad('site', 'files.json: '+p); if (!by.has(s)) { by.set(s, [n, p]); bytes += n; } }
  return { version:String(j.version), text, files, by, bytes };
}
class Store {
  /** dir: folder of this store only; site: address that ends with "/"; own: version of the program */
  constructor(dir, site, fetch, own) { this.own = own; this.dir = dir; this.at = join(dir, 'files'); this.site = site; this.fetch = fetch; this.now = null; this.good = new Set(); this.busy = new Map(); this.quiet = 20000; this.pause = 400; }
  file(s) { return join(this.at, s); }
  size(f) { try { return fs.statSync(f).size; } catch { return -1; } }
  /** the installed version, null when there is none or a file is missing */
  open() { try { const p = read(fs.readFileSync(join(this.dir, 'now.json'), 'utf8'), this.own); if ([...p.by].every(([s, [n]]) => this.size(this.file(s)) === n)) this.now = p; } catch {} return this.now; }
  async get(path, o) { let r; try { r = await this.fetch(this.site+path, { redirect:'error', credentials:'omit', cache:'no-store', ...o }); } catch (e) { throw bad('line', e.cause?.message || e.message); } if (!r.ok) { r.body?.cancel().catch(() => {}); throw bad('site', r.status+' '+path); } return r; }
  /** the version that lies on the site */
  async look() { const signal = AbortSignal.timeout(this.quiet), r = await this.get('files.json', { signal }); let t; try { t = await r.text(); } catch (e) { throw bad('line', e.message); } return read(t, this.own); }
  /** everything of version p that is not here yet, `n` files at the same time; tell(bytes that are here). What has been loaded stays, also half files.
   *  The site may give old answers for ten minutes after a new version was put up: files that do not fit are left out, the rest is loaded, then comes the error. */
  async load(p, n, tell = () => {}) {
    await disk(() => P.mkdir(this.at, { recursive:true })); const stop = new AbortController(), S = stop.signal, need = []; let done = 0, last = Date.now(), odd = null;
    for (const [s, [size, path]] of p.by) if (this.size(this.file(s)) === size) done += size; else { const had = Math.max(0, this.size(this.file(s)+'.part')); done += had; need.push([s, size, path, had]); } need.sort((a, b) => b[1]-a[1]);
    const f = need.length && await P.statfs(this.at).catch(() => null), room = p.bytes-done+3e7; if (f && f.bavail*f.bsize < room) throw bad('space', 'free: '+Math.floor(f.bavail*f.bsize/1048576)+' MB', { mb:Math.ceil(room/1048576) });
    const got = d => { done += d; if (d > 0) last = Date.now(); tell(done); }, watch = setInterval(() => { if (Date.now()-last > this.quiet) stop.abort(bad('line', 'no answer')); }, 500); tell(done);
    await Promise.all(Array.from({ length:n }, async () => { for (let f; !S.aborted && (f = need.shift());) try { await this.bring(...f, S, got); } catch (e) { if (e.why === 'site') odd ||= e; else stop.abort(e); } })); clearInterval(watch);
    if (S.aborted) throw S.reason; if (odd) throw odd;
  }
  /** one file, never twice at the same time */
  bring(s, ...a) { let w = this.busy.get(s); if (!w) { w = this.one(s, ...a).finally(() => this.busy.delete(s)); this.busy.set(s, w); } return w; }
  /** goes on after a break, checks, gives the name last. n = bytes of the file that `got` knows already */
  async one(s, size, path, n, S, got) {
    const to = this.file(s), part = to+'.part', cut = async () => { got(-n); n = 0; await disk(() => P.rm(part, { force:true })); };
    for (let k = 0, odd = 0, whole = false;;) {
      const at = Math.max(0, this.size(part)); got(at-n); n = at; if (n > size) await cut();
      if (n < size || !size) try {
        const r = await this.get(path, { signal:S, headers:n ? { range:`bytes=${n}-` } : {} }); if (n && r.status !== 206) { got(-n); n = 0; } whole = !n;
        const h = await disk(() => P.open(part, n ? 'a' : 'w')); try { for await (const b of r.body) { await disk(() => h.writeFile(b)); n += b.length; got(b.length); if (n > size) break; } await h.sync().catch(() => {}); } finally { await h.close(); }
        if (n < size) throw bad('line', 'broken off');
      } catch (e) { if (S.aborted) throw S.reason; if (n && e.message.startsWith('416')) { await cut(); continue; } if (e.why && e.why !== 'line') throw e; if (n > at) k = 0; if (k++ > 3) throw e.why ? e : bad('line', e.message); await nap(this.pause*2**k); continue; }
      const b = await disk(() => P.readFile(part)); if (b.length === size && sum(b) === s) { await disk(() => P.rename(part, to)); this.good.add(s); return; }
      await cut(); if (whole || odd++) throw bad('site', 'other content: '+path); // otherwise the first half came from another version: once more from the start
    }
  }
  /** version p is complete: from the next start (or from now on, when nothing runs yet) */
  async use(p, now) { const f = join(this.dir, 'now.json'); await disk(async () => { const h = await P.open(f+'.part', 'w'); try { await h.writeFile(p.text); await h.sync(); } finally { await h.close(); } await P.rename(f+'.part', f); }); if (now) this.now = p; }
  /** while the game runs: looks for a newer version, loads what has changed beside it and leaves it for the next start; deletes what neither the installed nor the newest version needs */
  async renew(n) {
    const p = await this.look(), dt = Date.parse(p.version)-Date.parse(this.now.version), old = dt <= 0 && dt > -36e5, keep = new Set([...this.now.by.keys(), ...p.by.keys()]); // up to an hour older: only an old answer of the site
    for (const f of await P.readdir(this.at)) if (/^[0-9a-f]{64}(\.part)?$/.test(f) && !keep.has(f.slice(0, 64))) await P.unlink(this.file(f)).catch(() => {});
    if (old) return null; await this.load(p, n); await this.use(p); return p.version;
  }
  /** content of one file of the running version, null = none. Looked at once per start: a file that the disk has spoiled is loaded again */
  async read(path) {
    const f = this.now.files.get(path); if (!f) return null; const [size, s] = f;
    for (let k = 0; k < 2; k++) { const b = await P.readFile(this.file(s)).catch(() => null); if (b && (this.good.has(s) || b.length === size && sum(b) === s)) { this.good.add(s); return b; } if (!k) try { await P.rm(this.file(s), { force:true }); await this.bring(s, size, path, 0, AbortSignal.timeout(60000), () => {}); } catch { return null; } }
    return null;
  }
}
module.exports = { Store, nap };
