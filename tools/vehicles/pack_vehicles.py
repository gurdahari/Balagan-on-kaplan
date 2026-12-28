"""Collects built vehicles (scratch pickles) into game/assets/vehicles/vehicles.pack.json"""
import os, sys, json, pickle, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
from pack import write_pack, read_pack
import decals
OUT = os.path.join(HERE, '../../game/assets/vehicles'); BLD = os.environ.get('BALAGAN_VEH_BUILD', '/tmp/claude-0/s/565722510795/scratchpad/veh/build')
ORDER = ['sedan', 'hatch', 'suv', 'ev', 'sport', 'taxi', 'police', 'van', 'sherut', 'bus', 'truck', 'pickup', 'ambulance', 'watercannon', 'scooter', 'motorbike', 'policebike', 'escooter', 'bicycle', 'heli', 'train_loco', 'train_car', 'cart', 'kiosk_truck']
MATERIALS = ['paint', 'paint2', 'dark_plastic', 'chrome', 'rubber', 'headlight', 'taillight', 'indicator', 'siren_red', 'siren_blue', 'interior', 'decal', 'bare_metal', 'seat_fabric', 'white_plastic', 'glass']


def quant(P, N, U, M, T):
    """quantise + weld; returns p, n, uv, m, indices"""
    p = np.clip(np.round(P * 1000), -32767, 32767).astype(np.int16); l = np.linalg.norm(N, axis=1, keepdims=True); n = np.round(N / np.where(l < 1e-9, 1, l) * 127).astype(np.int8)
    u = np.clip(np.round(np.asarray(U) * 65535), 0, 65535).astype(np.uint16); nd = M != 11; u[nd, 0] = (np.round(u[nd, 0] / 1024.) * 1024).clip(0, 65535)
    K = np.concatenate([p.astype(np.int64), n.astype(np.int64), u.astype(np.int64), M[:, None].astype(np.int64)], 1)
    _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); T = inv[T]
    a = p[i][T].astype(float); c = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); T = T[np.linalg.norm(c, axis=1) > .5]            # drop slivers that collapsed
    o = np.argsort(T.min(1), kind='stable'); T = T[o]; used, T2 = np.unique(T.ravel(), return_inverse=True); 
    first = np.full(len(used), len(T2)); np.minimum.at(first, T2.ravel(), np.arange(len(T2))); od = np.argsort(first); r = np.empty(len(used), int); r[od] = np.arange(len(used))
    i = i[used][od]; return p[i], n[i], u[i], M[i].astype(np.uint8), r[T2.ravel()].astype(np.uint16)


def rnd(x, k=4):
    if isinstance(x, dict): return {a: rnd(b, k) for a, b in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [rnd(b, k) for b in x]
    if isinstance(x, (float, np.floating)): return round(float(x), k)
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, (np.bool_,)): return bool(x)
    return x


NOTES = {
    'space': 'metres, y up, +z forward, +x = left side; vertices of every mesh except wheel meshes are in vehicle space',
    'wheel': 'wheel mesh is centred on its hub with the outer face towards +x: rotate 180 deg about y for wheels with x < 0; spin about x. wheels[i].mesh names another mesh when it is not "wheel"',
    'pivot': 'pivot is in vehicle space: rotate by angle about axis through pivot. open = fully open angle in radians (right-handed about axis). parent = part this mesh moves with',
    'uv': 'v = 0 is the bottom of the image (three.js default flipY = true). material 11: atlas uv. all other materials: uv.x = baked ambient occlusion 0..1, uv.y unused. material 11 keeps its ambient occlusion in the three lowest bits of the raw u16 uv.x: ao = (u & 7) / 7 (may be ignored: the picture shifts by a tenth of a texel)',
    'glass': 'material inside glass meshes: 15 window, 5 clear lamp cover, 6 red lamp cover, 7 amber lamp cover. single sheets: render double sided',
    'share': 'types may point to the same buffer ranges (taxi and police reuse parts)', 'indices': 'i0/i count indices (3 per triangle), values are relative to v0',
    'draw': 'full model = every entry of meshes except wheel* and lod; a mesh called "<part>_<suffix>" (doorL_glass, steer_kit) moves with <part>',
    'extras': 'types.<t>.extras has the same fields as meshes: optional equipment (truck load / boxbody, scooter box, bicycle basket, escooter brand sets named in meta brands)',
    'slide': 'plug sliding doors of the bus: translate the mesh by slide * t (t 0 closed .. 1 open), first towards the outside, then along the body',
    'signs': 'flat areas for a text drawn by the game: c centre, n normal, w width, h height in metres, up = +y',
    'bed': 'load platform: floor height y, from z0 to z1, inner width w', 'turret': 'yaw about pivot (axis y), pitch about pitchPivot (axis x); muzzle = end of the barrel at rest',
    'rider': 'two-wheelers: hip, hands and feet of the driver (left, right) in vehicle space; pose ride / sit / stand / pedal. lean = largest lean angle, parkLean = lean to the left on the side stand (stand turned by open)',
    'fork': 'steer of two-wheelers: turns about the inclined head axis and takes the front wheel (wheels[i].parent) along'}


def main(types=None):
    meta = {'version': 2, 'atlas': 'veh_decals.webp', 'materials': MATERIALS, 'notes': NOTES, 'decals': {k: rnd(decals.uv(k), 5) for k in decals.R}, 'plates': [f'plate{i}' for i in range(8)], 'types': {}}
    B = {k: [] for k in ('p', 'n', 'uv', 'm', 'ix')}; nv = ni = 0; cache = {}
    for t in ORDER:
        fn = os.path.join(BLD, t + '.pkl')
        if not os.path.exists(fn) or (types and t not in types): continue
        d = pickle.load(open(fn, 'rb')); e = dict(d['meta']); e['meshes'] = {}
        for name, arr in d['meshes'].items():
            if len(arr[4]) == 0: continue
            p, n, u, m, ix = quant(*arr); key = (p.tobytes(), n.tobytes(), u.tobytes(), m.tobytes(), ix.tobytes()); h = hash(key)
            assert len(p) < 65536
            if h in cache and cache[h][0] == key: v0, i0 = cache[h][1:]
            else:
                v0, i0 = nv, ni; cache[h] = (key, v0, i0)
                for k, a in zip(('p', 'n', 'uv', 'm', 'ix'), (p, n, u, m, ix)): B[k].append(a)
                nv += len(p); ni += len(ix)
            q = {'v0': v0, 'v': len(p), 'i0': i0, 'i': len(ix)}; q.update(d['parts'].get(name, {})); q['aabb'] = (p.min(0) / 1000).tolist() + (p.max(0) / 1000).tolist(); par = d['parts'].get(q.get('parent'), {})
            for k in ('pivot', 'axis', 'open'):
                if k in par and k not in q: q[k] = par[k]                          # children turn about the hinge of their parent
            e.setdefault('extras', {})[name] = q if q.pop('optional', False) else None
            if e['extras'][name] is None: del e['extras'][name]; e['meshes'][name] = q
        if not e.get('extras'): e.pop('extras', None)
        meta['types'][t] = rnd(e)
    os.makedirs(OUT, exist_ok=True); fn = os.path.join(OUT, 'vehicles.pack.json'); write_pack(fn, meta, {k: np.concatenate(v) for k, v in B.items()})
    print('pack', round(os.path.getsize(fn) / 1e6, 3), 'MB', nv, 'verts', ni // 3, 'tris')
    for t, e in meta['types'].items():
        q = {**e['meshes'], **e.get('extras', {})}; tr = {k: v['i'] // 3 for k, v in q.items()}; main_ = sum(v for k, v in tr.items() if k not in ('lod',) and not k.startswith('wheel')); print(f"{t:12s} main {main_:6d}  wheel {tr.get('wheel', 0):5d}  lod {tr.get('lod', 0):5d}", {k: v for k, v in tr.items() if k not in ('wheel', 'lod')})
    return meta


if __name__ == '__main__': main(sys.argv[1:] or None)
