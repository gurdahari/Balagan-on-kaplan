"""Hand-traced streets (trace/*.json, see docs/TRACE_FORMAT.md) as shapely objects."""
import os, json, glob, shapely, region
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'trace')
def pl(o):
    p = Polygon(o['r'], [h for h in o.get('h', []) if len(h) > 2]) if len(o['r']) > 2 else Polygon(); p = p if p.is_valid else shapely.make_valid(p)
    return p if p.geom_type in ('Polygon', 'MultiPolygon') else unary_union([g for g in getattr(p, 'geoms', []) if g.geom_type in ('Polygon', 'MultiPolygon')])
def load():
    R = dict(region=[], road=[], area=[], xw=[], line=[], lane=[], arrow=[], bay=[], wall=[], obj=[], low=[], lowlane=[], files=[])
    for f in sorted(glob.glob(D+'/*.json')) if region.CENTRE else []:
        try: j = json.load(open(f))
        except Exception as e: print('skipping', f, e); continue
        R['files'].append(j.get('name', f)); R['region'] += [pl({'r': r}) for r in ([j['region']] if j.get('region') else [])+j.get('regions', []) if len(r) > 2]
        for k in ('road', 'area', 'bay', 'low'): R[k] += [dict(o, g=pl(o)) for o in j.get(k, []) if len(o['r']) > 2]
        for k in ('line', 'lane', 'wall', 'lowlane'): R[k] += [dict(o, g=LineString([p[:2] for p in o['p']])) for o in j.get(k, []) if len(o['p']) > 1]
        for k in ('xw', 'arrow', 'obj'): R[k] += j.get(k, [])
    R['REG'] = unary_union(R['region']).buffer(0) if R['region'] else Polygon(); return R
