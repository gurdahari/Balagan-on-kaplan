#!/usr/bin/env python3
"""Makes the geometry packs of a staged game small for download: all buffers of a pack become one deflated block.
usage: squeeze.py <staged game folder>   (the repo keeps the plain packs; loadPack in util.js reads both forms)
Per buffer whatever deflate likes best: columns one after the other (c), difference to the value `d` places before, zigzag (z), floats as whole numbers of 1/q, then bytes split by significance.
The same steps back: unsqueeze in js/core/util.js and read_pack in tools/pack.py."""
import base64, glob, json, os, sys, zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
DT = {'f32':'<f4','i16':'<i2','u16':'<u2','i8':'i1','u8':'u1','u32':'<u4'}
def enc(a, d, z=0, c=0, w=1):
    """one buffer as bytes: c = its columns one after the other, d = difference to the value d places before, z = small negative numbers are small too (0 -1 1 -2 2 ...); then split by significance"""
    k = a.dtype.itemsize; u = {1:'u1',2:'<u2',4:'<u4'}[k]; b = a.view(u)
    if c: b = b.reshape(-1, w).T.reshape(-1)
    if d: e = b.copy(); e[d:] = b[d:]-b[:-d]; b = e
    if z: i = np.ascontiguousarray(b).view(u.replace('u', 'i')); b = ((i << 1) ^ (i >> 8*k-1)).view(u)
    return np.ascontiguousarray(b).view('u1').reshape(-1, k).T.tobytes() if k > 1 else b.tobytes()
def whole(a):
    """floats that are whole numbers of 1, 1/20, 1/100 or 1/1000 to the last bit: (factor, numbers)"""
    if a.dtype.kind != 'f' or a.size < 64 or not np.isfinite(a).all(): return 0, a
    for s in (1, 20, 100, 1000):
        i = np.round(a.astype('f8')*s)
        if np.abs(i).max() < 2**31-1 and (i/s).astype('<f4').tobytes() == (a+0.).tobytes(): return s, i.astype('<i4')
    return 0, a
def one(p):
    s = open(p).read(); J = json.loads(s)
    if 'buffers' not in J or 'z' in J: return p, len(s), len(s)
    out, B, o = [], {}, 0
    for n, b in J['buffers'].items():
        a = np.frombuffer(base64.b64decode(b['b64']), DT[b['dtype']]); w = (b['shape'][-1] if len(b['shape']) > 1 else 1) or 1; best = None; q, i = whole(a); wide = w > 1 and a.size % w == 0
        C = [(0, d, 0, 0) for d in ([0] if b['dtype'] == 'f32' and a.size < 64 else [0, 1, w, 3] if b['dtype'] != 'f32' else [0, w])]
        if a.size >= 64 and (q or b['dtype'] != 'f32'): C += [(q, d, 1, 0) for d in {0, 1, w}]+([(q, 0, 1, 1), (q, 1, 1, 1)] if wide else [])
        for q_, d, z_, c in C:
            if d >= max(1, a.size): continue
            v = i if q_ else a; z = len(zlib.compress(enc(v if v.size < 60000 else v[:60000//w*w], d, z_, c, w), 1))
            if best is None or z < best[0]: best = (z, q_, d, z_, c)
        _, q, d, z_, c = best or (0, 0, 0, 0, 0); e = enc(i if q else a, d, z_, c, w); B[n] = {'t':b['dtype'], 's':b['shape'], 'o':o, 'n':len(e), 'd':d, **({'z':1} if z_ else {}), **({'c':w} if c else {}), **({'q':q} if q else {})}; o += len(e); out.append(e)
    z = zlib.compressobj(9, zlib.DEFLATED, -15); raw = b''.join(out); c = z.compress(raw)+z.flush()
    t = json.dumps({'meta':J['meta'], 'z':base64.b64encode(c).decode(), 'len':len(raw), 'bufs':B}, separators=(',', ':'), ensure_ascii=False); open(p, 'w').write(t); return p, len(s), len(t)
if __name__ == '__main__':
    L = sorted(glob.glob(os.path.join(sys.argv[1], 'assets/**/*.pack.json'), recursive=True), key=lambda p: -os.path.getsize(p)); a = b = 0
    L = [p for p in L if not p.endswith('sfx.pack.json')]
    with ProcessPoolExecutor(3) as X:
        for p, x, y in X.map(one, L): a += x; b += y; x > 2e6 and print('  %-42s %5.1f -> %5.1f MB' % (p.split('assets/')[1], x/1e6, y/1e6))
    print('packs: %.1f -> %.1f MB' % (a/1e6, b/1e6))
