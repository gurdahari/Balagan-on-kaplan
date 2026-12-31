"""Nothing stands in the way: the last pass over street furniture, trees and parked cars. Lamps, poles, trees and boxes stand in a strip along the kerb (that is where they are in Tel Aviv; the survey
points are a metre off here and there), nothing stands on the asphalt, in a lane, in front of an entrance or inside a parked car."""
import region, os, json, math, collections
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import Point, LineString, Polygon
HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = dict(tree=.28, lamp=.15, lamp2=.1, lampH=.35, pole=.14, hydrant=.14, bollard=.08, fountain=.17, busflag=.06, sign=.05, motopark=.05, wc=1.25, bin=.26, bench=.55, planter=.5, cabinet=.4, news=.9, shelter=1.3, recycling=.9, greenbin=.8, cage=.75, board=.5, artwork=.55, cooler=.35, busstop=.9, bikerack=.6, bikeshare=.9, escooters=.5, moto=.7, ebike=.5, playground=1.2, atm=0.)
STRIP = dict(lamp=.55, lamp2=.55, pole=.5, sign=.42, busflag=.5, hydrant=.45, lampH=.75, bin=.5, cabinet=.5, board=.6, planter=.55, cage=.7, greenbin=.75, recycling=.95, news=1.05, bench=.65, moto=1., ebike=.65, escooters=.6, tree=.85, motopark=.45)   # distance from the kerb
FIRST = ['busstop', 'shelter', 'busflag', 'lampH', 'lamp', 'pole', 'lamp2', 'hydrant', 'tree', 'artwork', 'fountain', 'wc', 'playground', 'gym', 'recycling', 'bikeshare', 'motopark', 'board', 'atm']   # surveyed things win against invented ones
def flat(g): return [g] if g.geom_type == 'Polygon' else [p for q in getattr(g, 'geoms', []) for p in flat(q)]
def car(p, L=2.25, W=.95): c, s = math.cos(p[2]), math.sin(p[2]); return Polygon([(p[0]+c*u-s*v, p[1]+s*u+c*v) for u, v in ((-L, -W), (L, -W), (L, W), (-L, W))])
def lane_points(links, shut, step=1.):
    C = []
    for k, l in enumerate(links):
        if max(abs(p[2]) for p in l['p']) > .3 or l['k'] == 'motorway': continue
        g = LineString([p[:2] for p in l['p']])
        for j, o in enumerate(l['o']):
            if (k, j) in shut: continue
            s = np.arange(.5, g.length, step); q = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); d = shapely.get_coordinates(shapely.line_interpolate_point(g, np.minimum(s+.4, g.length)))-shapely.get_coordinates(shapely.line_interpolate_point(g, np.maximum(s-.4, 0))); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; C.append(q+np.stack([d[:, 1], -d[:, 0]], 1)*o)
    return np.concatenate(C)
def entrances(B, doors):
    """zones in front of all doors of houses and shops (inputs/doors.json, read from the running game: house, x, y, direction to the street, 1 = shop) and of the rooms that are open"""
    f = os.path.join(HERE, 'inputs/doors%s.json' % (region.ID or '')); D = [(d[1], d[2], d[3], d[4], .8) for d in json.load(open(f)) if d[0] < len(B) and not B[d[0]].get('gone')] if os.path.exists(f) else []
    D += [(d['x'], d['y'], math.cos(d['a']), math.sin(d['a']), 1.2) for d in doors]; return D, [Polygon([(x+nx*u-ny*v, y+ny*u+nx*v) for u, v in ((.05, -w), (2.1, -w), (2.1, w), (.05, w))]) for x, y, nx, ny, w in D]
def apart(P, along=5.6, beside=2.25):
    """bays do not lie in each other: 5.6 m from middle to middle in one line, 2.25 m side by side; cars win against empty bays"""
    G = {}; out = {}; n = 0
    for i in sorted(range(len(P)), key=lambda i: P[i][3] == 0):
        p = P[i]; c, s = math.cos(p[2]), math.sin(p[2]); k = int(p[0]//6), int(p[1]//6); hit = False
        for q in (q for a in (-1, 0, 1) for b in (-1, 0, 1) for q in G.get((k[0]+a, k[1]+b), ())):
            dx, dy = q[0]-p[0], q[1]-p[1]; t = abs(math.cos(p[2]-q[2]))
            if t > .94: hit = abs(dx*c+dy*s) < along-.02 and abs(dy*c-dx*s) < beside-.02
            else: hit = car(p, 2.4, 1.).intersects(car(q, 2.4, 1.))
            if hit: break
        if hit: n += 1; continue
        G.setdefault(k, []).append(p); out[i] = p
    return [out[i] for i in sorted(out)], n
def run(B, doors, props, park, S, links, shut, holes, bad):
    road = flat(S['road']); rt = STRtree(road); K = [LineString(r.coords) for p in road for r in [p.exterior]+list(p.interiors)]; kt = STRtree(K); pave = STRtree([p for k in ('sidewalk',) for p in flat(S[k])]); H = [b['p'] for b in B if not b.get('gone')]; ht = STRtree(H); C = lane_points(links, shut); lt = STRtree(shapely.points(C)); D, Z = entrances(B, doors); zt = STRtree(Z); n = collections.Counter(); out = collections.defaultdict(list); grid = {}
    def on_road(x, y): return len(rt.query(Point(x, y), predicate='within')) > 0
    def lane(x, y, r): return len(lt.query(Point(x, y), predicate='dwithin', distance=.95+r)) > 0
    def wall(x, y, r): return len(ht.query(Point(x, y), predicate='dwithin', distance=max(.05, r*.9))) > 0
    def door(x, y, r): q = zt.query(Point(x, y), predicate='dwithin', distance=max(.05, r*.85)); return int(q[0]) if len(q) else -1
    def kerb(x, y, far=6.):
        """nearest kerb: distance, foot point, unit vector from the kerb to the pavement side, unit vector along"""
        P = Point(x, y); j, d = kt.query_nearest(P, max_distance=far, return_distance=True)
        if not len(j): return None
        e = K[int(j[0])]; s = e.project(P); q = e.interpolate(s); a, b = e.interpolate(max(0, s-.3)), e.interpolate(min(e.length, s+.3)); L = math.hypot(b.x-a.x, b.y-a.y) or 1; ux, uy = (b.x-a.x)/L, (b.y-a.y)/L; nx, ny = -uy, ux
        if on_road(q.x+nx*.25, q.y+ny*.25): nx, ny = -nx, -ny
        return float(d[0]), q.x, q.y, nx, ny, ux, uy
    def busy(x, y, r): return any((a-x)**2+(b-y)**2 < (r+c+.08)**2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, c in grid.get((int(x//4)+i, int(y//4)+j), ()))
    def good(k, x, y, r): return not on_road(x, y) and not lane(x, y, r+.05) and not wall(x, y, r) and door(x, y, .35 if k == 'atm' else r) < 0 and not busy(x, y, r) and not holes.contains(Point(x, y))
    for k in sorted(props, key=lambda k: FIRST.index(k) if k in FIRST else 99):
        r = SIZE.get(k, .3)
        for t in props[k]:
            x, y = t[0], t[1]; q = kerb(x, y); moved = False
            if on_road(x, y):
                if not q or q[0] > 3.6: n['off the asphalt', 'gone'] += 1; continue
                o = max(r+.25, STRIP.get(k, .5)); x, y = q[1]+q[3]*o, q[2]+q[4]*o; moved = 'off the asphalt'
            elif q and k in STRIP and STRIP[k] < q[0] <= 3.3 and len(pave.query(Point(x, y), predicate='within')):
                w = ht.query_nearest(Point(x, y), max_distance=2.2, return_distance=True)[1]; w = float(w[0]) if len(w) else 9.
                if w > r+.35 or k in ('lamp', 'pole', 'busflag', 'sign'): o = STRIP[k]; x, y = q[1]+q[3]*o, q[2]+q[4]*o; moved = 'to the kerb strip'
            elif q and q[0] < r+.2 and k in STRIP and k != 'atm': o = STRIP[k]; x, y = q[1]+q[3]*o, q[2]+q[4]*o; moved = 'to the kerb strip'
            if k in ('atm', 'artwork', 'playground', 'gym', 'wc', 'shelter') and not lane(x, y, r) and not on_road(x, y): ok = door(x, y, .35 if k == 'atm' else r) < 0
            else: ok = good(k, x, y, r)
            if not ok:                                       # look for a free spot near by: along the kerb or the wall, then a little inwards
                u = (q[5], q[6]) if q and q[0] < 5 else None; j = door(x, y, r)
                if j >= 0: u = (-D[j][3], D[j][2])
                u = u or (1., 0.); v = (q[3], q[4]) if q and q[0] < 5 else (0., 0.)
                for a in (.5, -.5, .9, -.9, 1.3, -1.3, 1.8, -1.8, 2.4, -2.4, 3.1, -3.1, 4., -4.):
                    for b in (0., .5):
                        X, Y = x+u[0]*a+v[0]*b, y+u[1]*a+v[1]*b
                        if good(k, X, Y, r): x, y, ok, moved = X, Y, True, 'aside'; break
                    if ok: break
            if not ok: n['no room', 'gone'] += 1; n['gone '+k] += 1; continue
            if moved: n[moved] += 1
            grid.setdefault((int(x//4), int(y//4)), []).append((x, y, r)); out[k].append((x, y, t[2], t[3]))
    hard = [(x, y, r) for v in grid.values() for x, y, r in v if r > .04]; gt = STRtree(shapely.points([h[:2] for h in hard])); P = []
    for p in park:
        c = car(p); q = gt.query(c, predicate='dwithin', distance=.02)
        if p[3] and (len(lt.query(c, predicate='dwithin', distance=.93)) or len(ht.query(c.buffer(-.1), predicate='intersects')) or len(zt.query(c, predicate='intersects')) or len(q) or c.intersects(holes)): n['car away'] += 1; continue
        P.append(p)
    P, m = apart(P); n['bay too close', 'gone'] = m
    for k in out:                                            # whatever is still in a lane goes (a tree of the inventory in a street that was rebuilt)
        q = [t for t in out[k] if not lane(t[0], t[1], SIZE.get(k, .3))]; n['still in a lane'] += len(out[k])-len(q); out[k] = q
    print('nothing in the way:', {(' '.join(k) if isinstance(k, tuple) else k): v for k, v in n.most_common()}); return dict(out), P
