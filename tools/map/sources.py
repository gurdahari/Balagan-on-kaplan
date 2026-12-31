"""One building list for the whole pipeline: the municipality's footprints (measured heights, floors, year, use), Overture only where the city's data ends."""
import os, sys, math, collections, random, json, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, shapely, gis, region
from geo import load, name, proj
from shapely.geometry import Point, Polygon, box
from shapely import STRtree
from terrain import H0, T
def polys(g, mina=0.):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > mina else []
    return [p for q in getattr(g, 'geoms', []) for p in polys(q, mina)]
# landmarks: id -> (municipal building id or None, point inside, height, floors, style)
LAND = {'az_round': (19166, 187, 49, 'grid'), 'az_tri': (19141, 169, 46, 'grid'), 'az_square': (19165, 154, 42, 'grid'), 'az_podium': (19151, 19, 4, 'grid'), 'spiral': (15625, 196, 50, 'glass_blue'), 'az_sarona': (65447, 238, 61, 'glass_blue'),
        'sarona_mall': (43128, 22, 5, 'glass_grey'), 'gov_tower': (63992, 158, 42, 'glass_grey'), 'heichal': (31105, 19, 3, 'public'), 'helena': (31185, 9, 2, 'public')}
AT = {'habima': ((-655, 25), 26, 3, 'public'), 'marganit': ((145, 239), 138, 22, 'concrete'), 'matkal': ((341, 271), 107, 18, 'office')}
if not region.CENTRE: LAND, AT = {}, {}
def height(b, area):
    """height above ground and floors from floors, 2019 survey and surface model"""
    f = b['ms_komot'] or 0; sx = b['gova_simplex_2019'] or 0; dm = b['dsm_mean'] or 0; dx = b['dsm_max'] or 0; pil = 2.6 if b['t_amudim'] == 'כן' else .6
    if f >= 10 and 3 < dx < 2.1*f and (b['year'] or 2020) < 2018: f = max(1, round((dx-3)/3.3))       # typing slips such as 44 for 4
    if f >= 2:
        c = f*3.15+.7+pil; r = (dx-(2.5 if f >= 3 else .8)) if dx > 3 else (sx-4 if sx > 4 else 0)
        if r and .72*c <= r <= 1.55*c: return round(.45*c+.55*r, 2), f+(1 if pil > 2 else 0)
        if f >= 12 and max(dx, sx) > 40: h = max(dx, dm)-3 if dx > 40 else sx-5; return round(h, 2), max(f, round(h/3.6)) if abs(h/3.4-f) < f*.35 else round(h/3.6)
        return round(c, 2), f+(1 if pil > 2 else 0)
    if dx > 9 and dm > .55*dx and area > 60: h = dx-1.5; return round(h, 2), max(1, round((h-.7)/3.35))              # floors missing in the record
    if area > 1500 and dm > 7: return round(min(dm*.92, 24), 2), max(1, round(dm*.92/3.8))                            # podium under towers
    if dx > 14 or f == 1 and dm > 7: h = 4.2 if area < 400 else 6.5; return h, 1
    return round(min(max(dx if dx > 2.3 else sx if 2.3 < sx < 7 else 3.4, 2.7), 7.5), 2), 1
def buildings(area):
    M = [b for b in gis.layer(513) if b['g'].intersects(area)]; out = []; shelters = []; sites = []
    for b in M:
        t = b['t_sug_mivne'] or ''; p = b['g']; a = p.area
        if t == 'תחנת אוטובוס': shelters.append(p); continue
        if t in ('אנטנה', 'מגדל מים') or a < 7: continue
        h, f = height(b, a); y = b['year'] or 0; T0 = T(p.centroid.x, p.centroid.y)+H0
        r = dict(id=b['id_binyan'], src='muni', num_floors=f, height=h, year=y if 1880 < y < 2027 else 0, use='public' if t == 'מבנה ציבור' else 'temp' if t == 'מבנה ארעי' else 'site' if t == 'מבנה בבנייה' else '', pilotis=b['t_amudim'] in ('כן', 'קיימת קומה מפולשת'), nm=(b['shem_mivne'] or '').strip(), lift=max(0, (b['min_height'] or 0)-T0), lm=None)
        for q in polys(shapely.make_valid(p), 7): out.append((q, dict(r)))
    ids = collections.defaultdict(list)
    for i, (p, r) in enumerate(out): ids[r['id']].append(i)
    for k, (bid, h, f, st) in LAND.items():
        if ids.get(bid): i = max(ids[bid], key=lambda i: out[i][0].area); out[i][1].update(lm=k, height=h, num_floors=f, st=st)
        else: print('landmark missing', k)
    tr = STRtree([p for p, _ in out])
    # the army base is not drawn in the city's layer: Overture has plain blocks there, same for land outside the city border
    n = 0
    for r in load('building'):
        if r.get('is_underground') or (r.get('level') or 0) < 0: continue
        for p in polys(shapely.make_valid(r['g']), 18):
            if not p.intersects(area): continue
            if any(out[j][0].intersection(p).area > .12*p.area for j in tr.query(p)): continue
            if p.area < 60 and not (90 < p.centroid.x < 480 and 85 < p.centroid.y < 420): continue
            f = r.get('num_floors'); h = r.get('height'); out.append((p, dict(id=0, src='ovt', num_floors=f or (max(1, round((h-1)/3.4)) if h else None), height=h, year=0, use=r.get('subtype') or '', pilotis=False, nm='', lift=0, lm=None))); n += 1
    tr = STRtree([p for p, _ in out])
    for k, (c, h, f, st) in AT.items():
        j = [i for i in tr.query(Point(c), predicate='within')] or [int(tr.nearest(Point(c)))]; i = max(j, key=lambda i: out[i][0].area); out[i][1].update(lm=k, height=h, num_floors=f, st=st); print(k, 'at', out[i][0].centroid.coords[0], round(out[i][0].area))
    print('municipal', len(out)-n, 'added from Overture', n, 'bus shelters', len(shelters)); return out, shelters
if __name__ == '__main__':
    b, s = buildings(box(-1190, -610, 1040, 1070)); print(len(b)); print(collections.Counter(min(12, r['num_floors'] or 0) for _, r in b)); 
    dec = collections.Counter((r['year']//10*10) for _, r in b); print(sorted(dec.items())); print('site', sum(r['use'] == 'site' for _, r in b), 'pilotis', sum(r['pilotis'] for _, r in b), 'lift', sorted([(round(r['lift']), round(p.area), r['height']) for p, r in b if r['lift'] > 6])[:40])
    for p, r in sorted(b, key=lambda t: -(t[1]['height'] or 0))[:46]: print(r['id'], r['lm'], r['nm'], 'h', r['height'], 'f', r['num_floors'], 'area', round(p.area), 'yr', r['year'], '@', round(p.centroid.x), round(p.centroid.y))
