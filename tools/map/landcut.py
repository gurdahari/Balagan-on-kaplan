"""Holes that landmark packs need in the generated ground: meta.cut = [{k, r: ring in map metres, z}]. They are cut exactly on the line, the pack brings floor and walls."""
import os, json
from shapely.geometry import Polygon
from shapely.ops import unary_union
LM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/landmarks')
def rings():
    out = []
    for n in json.load(open(os.path.join(LM, 'index.json'))):
        f = os.path.join(LM, n+'.pack.json')
        if os.path.exists(f): out += [(n, c['k'], Polygon(c['r'])) for c in json.load(open(f))['meta'].get('cut') or []]
    return out
def cuts(): return unary_union([p for _, _, p in rings()])
if __name__ == '__main__':
    for n, k, p in rings(): print(n, k, round(p.area, 1), 'valid' if p.is_valid else 'INVALID', [round(v, 1) for v in p.bounds])
