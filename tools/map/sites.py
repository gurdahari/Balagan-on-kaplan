"""Places of a region with their outlines, for whoever builds water, sand, umbrellas, landmarks and events there:   REGION=1 python sites.py  ->  regions/<name>/sites.json
[{key, he, en, kind, at:[x,y], size m2, ring:[[x,y]..], (house: municipal number), (z: height over the sea)}]   x east, y north in metres; three.js z = -y"""
import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import pyarrow.parquet as pq, shapely, region, gis, coast
from shapely import wkb; from shapely.affinity import affine_transform; from shapely.ops import unary_union
from geo import KX, KY, LAT0, LON0
W = os.environ.get('WORK', region.R['work']); OUT = os.environ.get('CITYOUT', region.R['out'])
OPEN = [('beach_hilton', 'חוף הילטון', 'Hilton Beach', 'beach'), ('beach_gordon', 'חוף גורדון', 'Gordon Beach', 'beach'), ('beach_frishman', 'חוף פרישמן', 'Frishman Beach', 'beach'), ('beach_bograshov', 'חוף בוגרשוב', 'Bograshov Beach', 'beach'),
        ('beach_jerusalem', 'חוף ירושלים', 'Jerusalem Beach', 'beach'), ('beach_geula', 'חוף גאולה', 'Geula Beach', 'beach'), ('beach_aviv', 'חוף אביב', 'Aviv Beach', 'beach'), ('beach_clore', "חוף צ'רלס קלור", 'Charles Clore Beach', 'beach'),
        ('marina', 'מרינה תל אביב', 'Tel Aviv Marina', 'marina'), ('independence_park', 'גן העצמאות', 'Independence Park', 'park'), ('atarim', 'כיכר אתרים', 'Atarim Square', 'square'), ('knesset_square', 'כיכר הכנסת', 'Knesset Square', 'square'), ('clore_park', "פארק צ'ארלס קלור", 'Charles Clore Park', 'park')]
# names: checked against Overture Maps of 16 Dec 2026 (entries of 11 Dec); 29701 was the Sea Tower, another hotel is listed there now, so it has no name
HOUSES = [('hilton', 28887, 'מלון הילטון', 'Hilton Hotel'), ('carlton', 23911, 'מלון קרלטון', 'Carlton Hotel'), ('leonardo', 29165, 'מלון לאונרדו', 'Leonardo Hotel'), ('herods', 25232, 'מלון הרודס', 'Herods Hotel'), ('crowne', 22844, 'מלון קראון פלאזה', 'Crowne Plaza Hotel'),
          ('renaissance', 29500, 'מלון רנסנס', 'Renaissance Hotel'), ('sheraton', 25471, 'מלון שרתון', 'Sheraton Hotel'), ('dan', 29525, 'מלון דן', 'Dan Hotel'), ('king_david_tower', 70634, 'מגדל המלך דוד', 'King David Tower'), ('orchid', 29686, 'מלון אורכידאה', 'Orchid Hotel'),
          ('old_embassy', 25680, 'שגרירות ארצות הברית לשעבר', 'former US embassy', ), ('kempinski', 63205, 'מלון קמפינסקי', 'Kempinski Hotel'), ('opera_tower', 70620, 'מגדל האופרה', 'Opera Tower'), ('royal_beach', 43247, 'מלון רויאל ביץ׳', 'Royal Beach Hotel'),
          ('intercontinental', 52517, 'מלון אינטרקונטיננטל', 'InterContinental Hotel'), ('dan_panorama', 52522, 'מלון דן פנורמה', 'Dan Panorama Hotel')]
if __name__ == '__main__':
    F = [KX, 0, 0, KY, -LON0*KX, -LAT0*KY]; S = {}; out = []; C = pickle.load(open(W+'city_b.pkl', 'rb')); Bs = {b['id']: b for b in C['B']}; Z = coast.zones(); Sh = coast.Shore()
    for t in ('land', 'land_use'):
        for r in pq.read_table(region.R['map']+t+'.parquet').to_pylist():
            n = (r.get('names') or {}).get('primary'); g = wkb.loads(r['geometry'])
            if n and g.geom_type.endswith('Polygon'): S.setdefault(n, []).append(affine_transform(g, F))
    ring = lambda g: [[round(x, 1), round(y, 1)] for x, y in max(coast.polys(g.simplify(.6)), key=lambda p: p.area).exterior.coords[:-1]]
    def add(key, he, en, kind, g, **k):
        c = g.centroid if g.contains(g.centroid) else g.representative_point(); out.append(dict(key=key, he=he, en=en, kind=kind, at=[round(c.x), round(c.y)], size=round(g.area), ring=ring(g), **k))
    for key, he, en, kind in OPEN:
        g = unary_union(S[he]) if he in S else None
        if g is None: print('not in the map data', he); continue
        if kind == 'beach': g = g.buffer(.1).intersection(Z['sand']); g = unary_union(coast.polys(g, 60))
        for i, p in enumerate(sorted(coast.polys(g, 60), key=lambda p: -p.area)[:2]): add(key+('_%d' % (i+1) if i else ''), he, en, kind, p)
    for i, p in enumerate(sorted(coast.polys(Z['rock'], 300), key=lambda p: -p.centroid.y)): add('rock_%d' % (i+1), 'שובר גלים' if p.distance(Z['land']) > 20 else 'סלעים', 'breakwater' if p.distance(Z['land']) > 20 else 'rocks', 'rock', p)
    for i, p in enumerate(coast.polys(Z['pier'], 40)): add('pier_%d' % (i+1), 'מזח', 'pier', 'pier', p, z=coast.PIER)
    add('basin', 'בריכת המרינה', 'marina basin', 'water', max(coast.polys(Z['basin']), key=lambda p: p.area), z=0)
    G = pickle.load(open(W+'ground.pkl', 'rb'))['surfaces']
    for i, p in enumerate(sorted(coast.polys(unary_union([p for k in G if k.startswith('water') for p in coast.polys(G[k] if not isinstance(G[k], list) else unary_union(G[k]))]), 60), key=lambda p: -p.area)[:12]):
        if p.distance(Z['basin']) > 1 and p.intersection(Z['sea']).area < 1: add('pool_%d' % (i+1), 'בריכה', 'pool', 'water', p)
    for key, i, he, en in HOUSES:
        if i in Bs: b = Bs[i]; add(key, he, en, 'house', b['p'], house=i, high=round(b['h'], 1))
        else: print('no such house', key, i)
    json.dump(out, open(OUT+'sites.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(out), 'places', os.path.getsize(OUT+'sites.json'), 'bytes')
    for o in out: print('| %s | %s | %s | %s | %d, %d | %d |' % (o['key'], o['he'], o['en'], o['kind'], *o['at'], o['size']))
