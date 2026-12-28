"""Pack container used by every Balagan asset: JSON with base64 little-endian buffers."""
import base64, json, numpy as np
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
def read_pack(path):
    d = json.load(open(path)); b = {}
    for k, v in d['buffers'].items():
        b[k] = np.frombuffer(base64.b64decode(v['b64']), _D[v['dtype']]).reshape(v['shape'])
    return d['meta'], b
