"""Tel Aviv-Yafo municipality public GIS layers (downloaded by fetch_gis.py) in map coordinates.
map x = east, y = north, metres, same origin as geo.py"""
import json, os, statistics as st
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely import STRtree
from geo import proj
G = os.environ.get('GISDATA', '/tmp/claude-0/s/565722510795/scratchpad/gis/')
def raw(i): return json.load(open(f'{G}l{i}.json'))
def _area(r): return sum(r[k][0]*r[(k+1) % len(r)][1]-r[(k+1) % len(r)][0]*r[k][1] for k in range(len(r)))/2
def geom(g):
    if not g: return None
    if 'x' in g: return Point(proj(g['x'], g['y']))
    if 'paths' in g:
        L = [LineString([proj(*p[:2]) for p in q]) for q in g['paths'] if len(q) > 1]; return L
    if 'rings' in g:
        out, holes = [], []
        for r in g['rings']:
            q = [proj(*p[:2]) for p in r]
            if len(q) < 4: continue
            (out if _area(q) < 0 else holes).append(q)            # esri: outer rings are clockwise
        P = [Polygon(o) for o in out]; res = []
        for p in P:
            h = [x for x in holes if p.buffer(.01).contains(Point(Polygon(x).representative_point()))]
            q = Polygon(p.exterior, h).buffer(0)
            res += [q] if q.geom_type == 'Polygon' else list(getattr(q, 'geoms', []))
        return [p for p in res if p.area > .5]
def layer(i):
    out = []
    for f in raw(i):
        g = geom(f.get('geometry'))
        if g is None: continue
        for q in (g if isinstance(g, list) else [g]): out.append(dict(f['attributes'], g=q))
    return out
