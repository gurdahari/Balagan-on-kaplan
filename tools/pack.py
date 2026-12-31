"""Pack container used by every Balagan asset: JSON with base64 little-endian buffers."""
import base64, json, zlib, numpy as np
_D = {'f32':'<f4','i16':'<i2','u16':'<u2','i8':'i1','u8':'u1','u32':'<u4'}
def _name(a):
    for k, v in _D.items():
        if np.dtype(v) == a.dtype.newbyteorder('<') or np.dtype(v) == a.dtype: return k
    raise TypeError(a.dtype)
def write_pack(path, meta, bufs):
    out = {'format':'balagan-pack-1','meta':meta,'buffers':{}}
    for k, a in bufs.items():
        a = np.ascontiguousarray(a); d = _name(a)
        out['buffers'][k] = {'dtype':d,'shape':list(a.shape),'b64':base64.b64encode(a.astype(_D[d]).tobytes()).decode()}
    with open(path, 'w') as f: json.dump(out, f, separators=(',',':'), ensure_ascii=False)
def read_pack(path): return unpack(json.load(open(path)))
def unpack(d):                                                   # d = one pack as it was read; the files of the quarters hold several
    b = {}
    if 'z' in d:                                             # squeezed for storing or download (publish/squeeze.py)
        raw = zlib.decompress(base64.b64decode(d['z']), -15)
        for k, v in d['bufs'].items():
            n = np.dtype(_D[v['t']]).itemsize; a = np.frombuffer(raw[v['o']:v['o']+v['n']], 'u1').reshape(n, -1).T.copy().view({1:'u1',2:'<u2',4:'<u4'}[n]).reshape(-1); w = v['d']; one = a.dtype.type(1)
            if v.get('z'): a = (a >> one) ^ (~(a & one) + one)       # zigzag back
            if w: m = len(a)-len(a) % w; h = np.cumsum(a[:m].reshape(-1, w), axis=0, dtype=a.dtype); t = a[m:]; a = np.concatenate([h.reshape(-1), (t+h[-1][:len(t)]).astype(a.dtype) if len(t) else t])
            if v.get('c'): a = np.ascontiguousarray(a.reshape(v['c'], -1).T).reshape(-1)
            if v.get('q'): a = (np.ascontiguousarray(a).view('<i4').astype('f8')/v['q']).astype('<f4')
            b[k] = np.frombuffer(a.tobytes(), _D[v['t']]).reshape(v['s'])
        return d['meta'], b
    for k, v in d['buffers'].items():
        b[k] = np.frombuffer(base64.b64decode(v['b64']), _D[v['dtype']]).reshape(v['shape'])
    return d['meta'], b
