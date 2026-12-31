"""Keeps the city as it was wherever the ground did not change. Shrubs, benches, bins, parked cars, open shops and so on are drawn from one random stream, so a new street in
one place would shuffle them everywhere. The first complete build (inputs/*.pkl.xz) stays the reference: outside the zone in which the asphalt or a traced region differs
from it, its results are taken over; inside the zone the new ones count."""
import region, os, lzma, pickle, math
from shapely import STRtree, prepare
from shapely.geometry import Point
from shapely.ops import unary_union
I = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs')
def ref(n): return pickle.load(lzma.open(os.path.join(I, n+'.pkl.xz')))
def polys(g, a=0.): return ([g] if g.area > a else []) if g.geom_type == 'Polygon' else [p for q in getattr(g, 'geoms', []) for p in polys(q, a)]
def zone(G, G0):
    """where the street plan differs from the reference"""
    A, B = polys(G['surfaces']['road']), polys(G0['surfaces']['road']); out = []
    for X, Y in ((A, B), (B, A)):
        t = STRtree(Y)
        for p in X:
            q = t.query(p, predicate='intersects'); d = p.difference(unary_union([Y[j] for j in q]).buffer(.05)) if len(q) else p; out += [g.buffer(4) for g in polys(d, .6)]
    Z = unary_union(out+[G['trace']['REG'].buffer(6), G0['trace']['REG'].buffer(6)]).simplify(.2); prepare(Z); return Z
def take(G, B, doors, props, park):
    if region.ID or not os.path.exists(os.path.join(I, 'city_b.pkl.xz')): print('no reference build: everything is new'); return doors, props, park
    O = ref('city_b'); Z = zone(G, ref('ground')); OB = O['B']; out = {}; n = [0, 0]
    key = lambda b: (b['id'], round(b['p'].centroid.x, 1), round(b['p'].centroid.y, 1)); old = {key(b): b for b in OB}
    for b in B:                                              # rooms and shops belong to the house, not to the street
        o = old.get(key(b))
        if not o: continue
        b['shops'] = o['shops']; b.pop('open', None); b.update(open=[tuple(q) for q in o['open']]) if o.get('open') else None; b['st'] = o['st']
    now = {key(b): b for b in B}; doors = [dict(d, b=now[key(d['b'])]) for d in O['doors'] if key(d['b']) in now]
    for k in list(props)+[k for k in O['props'] if k not in props]:
        a = [t for t in O['props'].get(k, []) if not Z.contains(Point(t[0], t[1]))]; g = {(int(t[0]//2), int(t[1]//2)) for t in a}; r = 1.6 if k == 'tree' else 1.
        near = lambda t: any((int(t[0]//2)+i, int(t[1]//2)+j) in g for i in (-1, 0, 1) for j in (-1, 0, 1)) and min(math.dist(t[:2], q[:2]) for q in a) < r
        b = [t for t in props.get(k, []) if Z.contains(Point(t[0], t[1])) and not near(t)]; out[k] = a+b; n[0] += len(a); n[1] += len(b)
    a = [t for t in O['park'] if t[3] == 2 and not Z.contains(Point(t[0], t[1]))]; b = [t for t in park if t[3] != 2 or Z.contains(Point(t[0], t[1]))]   # cars along the kerb follow the lanes, those in yards stay
    b = [t for t in b if all(math.dist(t[:2], q[:2]) > 4.6 for q in a if abs(q[0]-t[0]) < 5 and abs(q[1]-t[1]) < 5)]; print('changed zone', round(Z.area), 'm2; street furniture and trees kept', n[0], 'new', n[1], '; parking kept', len(a), 'new', len(b), '; rooms', len(doors)); return doors, out, a+b
