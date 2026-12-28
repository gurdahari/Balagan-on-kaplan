#!/usr/bin/env python3
"""Makes the geometry packs of a staged game small for download: all buffers of a pack become one deflated block.
usage: squeeze.py <staged game folder>   (the repo keeps the plain packs; loadPack in util.js reads both forms)
Per buffer: optional difference to the value `d` places before, then bytes split by significance - both make deflate work much better."""
import base64, glob, json, os, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
DT = {'f32':'<f4','i16':'<i2','u16':'<u2','i8':'i1','u8':'u1','u32':'<u4'}
def enc(a, d):
    k = a.dtype.itemsize; b = a.view({1:'u1',2:'<u2',4:'<u4'}[k])
    if d: c = b.copy(); c[d:] = b[d:]-b[:-d]; b = c
    return b.view('u1').reshape(-1, k).T.tobytes() if k > 1 else b.tobytes()
def one(p):
    s = open(p).read(); J = json.loads(s)
    if 'buffers' not in J or 'z' in J: return p, len(s), len(s)
    out, B, o = [], {}, 0
    for n, b in J['buffers'].items():
        a = np.frombuffer(base64.b64decode(b['b64']), DT[b['dtype']]); w = (b['shape'][-1] if len(b['shape']) > 1 else 1) or 1; best = None
        probe = a if a.size < 60000 else a[:60000]
        for d in ([0] if b['dtype'] == 'f32' and a.size < 64 else [0, 1, w, 3] if b['dtype'] != 'f32' else [0, w]):
            if d >= max(1, a.size): continue
            z = len(zlib.compress(enc(probe, d), 1))
            if best is None or z < best[0]: best = (z, d)
        e = enc(a, best[1] if best else 0); B[n] = {'t':b['dtype'], 's':b['shape'], 'o':o, 'n':len(e), 'd':best[1] if best else 0}; o += len(e); out.append(e)
    z = zlib.compressobj(9, zlib.DEFLATED, -15); raw = b''.join(out); c = z.compress(raw)+z.flush()
    t = json.dumps({'meta':J['meta'], 'z':base64.b64encode(c).decode(), 'len':len(raw), 'bufs':B}, separators=(',', ':'), ensure_ascii=False); open(p, 'w').write(t); return p, len(s), len(t)
if __name__ == '__main__':
    L = sorted(glob.glob(os.path.join(sys.argv[1], 'assets/**/*.pack.json'), recursive=True), key=lambda p: -os.path.getsize(p)); a = b = 0
    L = [p for p in L if not p.endswith('sfx.pack.json')]
    with ProcessPoolExecutor(3) as X:
        for p, x, y in X.map(one, L): a += x; b += y; x > 2e6 and print('  %-42s %5.1f -> %5.1f MB' % (p.split('assets/')[1], x/1e6, y/1e6))
    print('packs: %.1f -> %.1f MB' % (a/1e6, b/1e6))
