#!/usr/bin/env python3
"""The opposite of squeeze.py: turns the small packs of a published game back into the plain packs that the tools read.
usage: unsqueeze.py <game folder>"""
import base64, glob, json, os, sys, zlib
import numpy as np
DT = {'f32':'<f4','i16':'<i2','u16':'<u2','i8':'i1','u8':'u1','u32':'<u4'}
def one(p):
    J = json.load(open(p))
    if 'z' not in J: return
    raw = zlib.decompress(base64.b64decode(J['z']), -15); B = {}
    for n, b in J['bufs'].items():
        k = np.dtype(DT[b['t']]).itemsize; a = np.frombuffer(raw[b['o']:b['o']+b['n']], 'u1'); a = (a.reshape(k, -1).T.copy().view({1:'u1',2:'<u2',4:'<u4'}[k]).reshape(-1) if k > 1 else a.copy()); d = b['d']
        if d:
            m = len(a) - len(a) % d; h = np.cumsum(a[:m].reshape(-1, d), axis=0, dtype=a.dtype); t = a[m:].copy()
            if len(t): t = (t + h[-1][:len(t)]).astype(a.dtype)
            a = np.concatenate([h.reshape(-1), t])
        B[n] = {'dtype':b['t'], 'shape':b['s'], 'b64':base64.b64encode(a.tobytes()).decode()}
    json.dump({'meta':J['meta'], 'buffers':B}, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__':
    for p in glob.glob(os.path.join(sys.argv[1], 'assets/**/*.pack.json'), recursive=True):
        if not p.endswith('sfx.pack.json'): one(p); print(p)
