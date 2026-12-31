// A stand-in for the open site, with the faults of real lines: node tools/desktop/site.mjs <folder with files.json> <port> [control port]      also used by test.mjs
// Like GitHub Pages: gzip for text, Range, 404. `is` can be changed while it runs: cut = all lines break after so many more bytes, down = nobody answers, mute = answers never come, wrong = paths with other content, rate = bytes per second for each line
import { createServer } from 'http'; import { existsSync, readFileSync } from 'fs'; import { join } from 'path'; import { gzipSync } from 'zlib';
export function site(dir, port = 0) {
  const is = { cut:0, down:false, mute:false, wrong:new Set(), rate:0, to:'' }, seen = { n:0, bytes:0, range:0, asked:[] }, open = new Set(), nap = ms => new Promise(r => setTimeout(r, ms));
  const s = createServer(async (q, r) => {
    if (is.down) return q.socket.destroy(); const p = decodeURIComponent(q.url.split('?')[0]).slice(1), f = join(dir, p); seen.n++; seen.asked.push(p); seen.head = q.headers; if (is.mute) return; if (is.to) return r.writeHead(301, { location:is.to+p }).end(); if (p.includes('..') || !existsSync(f)) return r.writeHead(404).end('no');
    let b = readFileSync(f), code = 200; const h = {}; if (is.wrong.has(p)) { b = Buffer.from(b); b[b.length >> 1] ^= 1; } const a = /^bytes=(\d+)-$/.exec(q.headers.range || '');
    if (a) { seen.range++; if (+a[1] >= b.length) return r.writeHead(416, { 'content-range':'bytes */'+b.length }).end(); h['content-range'] = `bytes ${a[1]}-${b.length-1}/${b.length}`; b = b.subarray(+a[1]); code = 206; } else if (/\.(js|json|css|html|txt)$/.test(p) && /gzip/.test(q.headers['accept-encoding'] || '')) { b = gzipSync(b, { level:1 }); h['content-encoding'] = 'gzip'; }
    r.writeHead(code, { ...h, 'content-length':b.length }); const step = is.rate ? Math.max(1024, is.rate >> 4) : 65536;
    for (let i = 0; i < b.length; i += step) { const c = b.subarray(i, i+step); if (r.destroyed) return; if (is.cut && (is.cut -= c.length) <= 0) { is.cut = 0; is.down = true; for (const x of open) x.destroy(); return; } seen.bytes += c.length; if (!r.write(c)) await new Promise(k => { const go = () => { r.off('drain', go); r.off('close', go); k(); }; r.on('drain', go); r.on('close', go); }); if (is.rate) await nap(62); }
    r.end();
  });
  s.on('connection', c => { if (is.down) return c.destroy(); open.add(c); c.on('close', () => open.delete(c)); c.on('error', () => {}); }); s.keepAliveTimeout = 5000;
  return new Promise(k => s.listen(port, '127.0.0.1', () => k({ is, seen, url:`http://127.0.0.1:${s.address().port}/`, stop:() => { for (const x of open) x.destroy(); s.close(); } })));
}
if (process.argv[1]?.endsWith('site.mjs')) { // control: GET /set?cut=30000000&down=0&wrong=js/a.js -> the counters
  const [dir, port, ctl] = process.argv.slice(2), S = await site(dir, +port); console.log('site', S.url);
  if (ctl) createServer((q, r) => { for (const [k, v] of new URL(q.url, 'http://x').searchParams) if (k === 'wrong') S.is.wrong = new Set(v ? v.split(',') : []); else S.is[k] = +v; const { asked, ...o } = S.seen; r.end(JSON.stringify({ ...o, last:asked.slice(-3), is:{ ...S.is, wrong:[...S.is.wrong] } })+'\n'); if (/[?&]zero/.test(q.url)) Object.assign(S.seen, { n:0, bytes:0, range:0, asked:[] }); }).listen(+ctl, '127.0.0.1');
}
