"""All vehicle types: name -> builder.  build(name) returns (meshes, parts, meta)."""
import numpy as np
from geom import *
import decals


def car(name, ao=True):
    import cars, copy
    from carparts import Full
    import finish
    spec = copy.deepcopy(getattr(cars, name.upper())); spec['decal'] = {k: decals.uv(k) for k in ('cluster', 'screen')}
    inf = spec['info']; spec['fit']['uvF'] = spec['fit']['uvR'] = decals.uv(inf.get('plate', 'plate0'))
    if spec.get('bed'): from pickup import Pickup as Full
    c = Full(spec); g = c.make()
    if inf.get('extra'): inf['extra'](c)
    import bpy  # noqa
    finish.orient(g, c.meta['wheels'], verbose=True)
    for k in ('doorL', 'doorL_glass'): g[k.replace('L', 'R', 1)] = g[k].mirrored()
    fixdecals(g['doorR']); parts = finish.table(c); g['lod'] = finish.car_lod(c); finish.unlock(g)
    for m in g.values(): m.weld()
    meta = base_meta(c.meta, g, inf); meta['wheelbase'] = spec['shape']['wb']
    if ao: finish.bake_ao(g, c.meta['wheels'])
    return g, parts, meta


def fixdecals(m):
    """mirrored decals become readable again: swap u inside every decal quad"""
    P, N, U, M, T = m.arrays(); d = np.flatnonzero(M == DECAL)
    if len(d) == 0: return
    lab = np.arange(len(P)); tr = T[np.isin(T[:, 0], d)]                      # connected groups of decal vertices
    for _ in range(8):
        lo = lab[tr].min(1); 
        for k in range(3): np.minimum.at(lab, tr[:, k], lo)
    for g in np.unique(lab[d]):
        i = d[lab[d] == g]; U[i, 0] = U[i, 0].min() + U[i, 0].max() - U[i, 0]


def base_meta(m, g, inf, skip=()):
    """common metadata of all types; skip = optional meshes that do not count for the size"""
    g = {k: v for k, v in g.items() if k not in skip}
    ext = [x for k, x in g.items() if not k.startswith(('wheel', 'lod', 'steer', 'turret', 'rotor', 'tailrotor'))]
    P = np.concatenate([x.arrays()[0] for x in ext if x.tris]); body = np.concatenate([g[k].arrays()[0] for k in ('body', 'bumperF', 'bumperR', 'trunk', 'hood') if k in g and g[k].tris])
    wh = m.get('wheels', []); top = P[:, 1].max(); xs = np.abs(body[:, 0]).max()
    L = [min(P[:, 2].min(), min([w['z'] - w['r'] for w in wh], default=9)), max(P[:, 2].max(), max([w['z'] + w['r'] for w in wh], default=-9))]
    r = dict(len=L[1] - L[0], wid=2 * xs, hei=top, z0=L[0], z1=L[1], mass=inf['mass'], topKmh=inf['top'], **{'class': inf['class']})
    both = lambda pts: [q for p in pts for q in ([p] if abs(p[0]) < .02 else [p, [-p[0], p[1], p[2]]])]
    both0 = both; both = lambda pts: [list(q) for q in dict.fromkeys(tuple(round(float(v), 4) for v in p) for p in both0(pts))]
    r['wheels'] = wh; r['seats'] = [dict(x=a, y=b, z=c) for a, b, c in m.get('seats', [])]
    r['doors'] = m.get('doors') or [dict(x=sx * (xs + .42), y=0, z=z, side=sd) for z in inf.get('doorz', []) for sx, sd in ((1, 'L'), (-1, 'R'))]
    r['headlights'] = both(m.get('headlights', [])); r['taillights'] = both(m.get('taillights', [])); r['exhaust'] = m.get('exhaust'); r['sirens'] = m.get('sirens', [])
    r['steering'] = m.get('steering'); d = r['len']; r['cam'] = inf.get('cam') or dict(dist=round(2.2 + d * .82, 2), height=round(.9 + top * .75, 2))
    r['com'] = [0, inf.get('comy', round(.30 + .13 * top, 2)), inf.get('comz', .0)]
    for k in ('accel', 'brake', 'gears', 'colors', 'paint2', 'steerMax', 'track', 'tilt', 'seatsUsed', 'note', 'plates'):
        if k in inf: r[k] = inf[k]
    for k in m.get('more', {}): r[k] = m['more'][k]
    return r


def variant(base, info, extra, ao=True):
    """re-uses the built meshes of another type (same buffer ranges in the pack) and adds a few: extra(g, parts, meta) -> new meshes"""
    import finish
    from build_vehicle import load
    d = load(base); g = {}
    for k, a in d['meshes'].items(): m = Mesh(); P, N, U, M, T = a; m.add(P, N, T, M, U); g[k] = m
    parts = dict(d['parts']); meta = dict(d['meta']); meta.update({a: b for a, b in info.items() if a not in ('top',)}); meta['topKmh'] = info.get('top', meta['topKmh'])
    old = set(g); new = extra(g, parts, meta); al = dict(g); al.update(new); finish.unlock(new)
    for m in new.values(): m.weld()
    if ao: finish.bake_ao(al, meta['wheels'], only=set(new))
    al['lod'].weld(); return al, parts, meta


def build(name, ao=True):
    import others
    if name in others.BUILD: return others.BUILD[name](ao)
    return car(name, ao)
