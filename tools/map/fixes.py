"""Corrections to the municipal building list (heights, split footprints, outlines that are no houses). Map metres, x east, y north.
Used in two places: build_ground.py takes `holes()` (what the ground leaves open), build_city2.py ends with `apply()`, after everything that draws
random numbers, so that a correction changes nothing else in the city. Run it to print the list of ids that are not drawn."""
import os, json, random
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); LM = os.path.join(HERE, '../../game/assets/landmarks')
# id -> dict(h, f) for the whole footprint, or dict(parts=[(polygon, h, floors)], rest=(h, floors) or None = open ground). measured=False: first reading only
FIX = {
 31064: dict(parts=[([(-397.9,18.0),(-380.2,17.7),(-380.5,55.5),(-399.2,55.6)], 49, 13)], rest=(5, 1), why='Kaplan 2: one 13-floor tower on both outlines 31064 and 36732, mean height 41 m agrees with the city; the 5 m of the low east strip are a guess', measured=True),
 43566: dict(parts=[([(-390.5,345.2),(-355.5,346.1),(-354.1,324.7),(-389.0,323.2)], 105, 28),
                    ([(-424.8,375.0),(-406.8,375.8),(-405.1,360.3),(-410.1,359.6),(-408.4,343.3),(-403.7,343.8),(-403.5,342.3),(-401.3,322.5),(-416.1,321.9)], 16, 4)], rest=None, why='Ibn Gabirol 32: tower at the back, low wing on the street, open yard between (ground must continue there)', measured=True),
 68235: dict(parts=[([(685.8,578.1),(701.0,572.1),(697.9,563.7),(703.5,561.6),(706.6,569.8),(720.3,564.8),(709.1,533.9),(674.3,546.5)], 182, 50)], rest=(14, 4), why='Begin 144: two slabs joined by a core on a podium; inset walls .3 m against coplanar faces', measured=True),
 15643: dict(h=152, f=42, why='Begin 156: the whole footprint is the tower (floor count is an estimate from the height)', measured=True),
 15670: dict(parts=[([(882.4,695.5),(867.8,716.5),(872.7,724.5),(882.0,731.0),(894.5,735.2),(898.3,729.7),(909.2,714.1),(898.6,700.7),(893.4,699.1)], 92, 25)], rest=(13, 3), why='Begin 154: tower on the southern part, podium terrace in the north-west (floors estimated)', measured=True),
 9650: dict(parts=[([(829,31),(837,21.5),(872.5,9),(890,22),(909,37),(918,45),(923,57),(910,62),(890,64),(868,60)], 298, 77)], rest=None, why='ToHa 2, finished 2026: foot read from the lean of the photo; drawn as a leaning body by tools/landmarks/kaplan_towers.py (toha2)', measured=True),
 28887: dict(h=60, f=16, st='grid', why='Hilton: 15 floors; its height in the surface model (88 m) counts from the sea, the hill is 19 m high; slab of light concrete with a grid of balconies'),
 25471: dict(h=84, f=22, st='grid', why='Sheraton: 20 floors, mean of the surface model 85 m, the 105 m are masts'),
 23862: dict(h=7, f=1, st='public', why='raised terrace round the city hall, one storey; broad steps from the square in inputs/yards.json', measured=True),
 68460: dict(parts=[([(-188.5,-53.5),(-146.7,-53.2),(-146.75,-89.3),(-176,-89.1),(-176,-71),(-188.4,-71)], 19.5, 5), ([(-188.4,-71),(-176,-71),(-176,-89.1),(-188.3,-88.9)], 15.5, 4),
                    ([(-158.1,-89.3),(-146.75,-89.3),(-146.8,-108.4),(-158.4,-108.5)], 15.5, 4), ([(-184.7,-108.6),(-146.8,-108.4),(-146.8,-124.5),(-184.6,-124.9)], 23, 6)], rest=None, st='public', why='Bikurim school: stepped house with yards on the roofs, not nine floors', measured=True),
 65515: dict(h=25, f=6, site=True, why='HaHashmonaim 98: bare concrete frame about 25 m high in the 2026 photo, 127 m in the city record is the plan', measured=True),
 # towers beside the Ayalon: outline of the tower at the ground, read from its roof in the photo and the lean of the photo
 16797: dict(parts=[([(707,-470),(745,-479.5),(732.5,-526.5),(695,-517)], 160, 40)], rest=(14, 3), why='tower on the west part, roof garden on the east part; tower reaches about 12 m past the city outline in the south', measured=True),
 16780: dict(parts=[([(723.3,-410.5),(759.8,-419.4),(748.8,-462.7),(711.3,-453.2)], 160, 40)], rest=(14, 3), why='twin of 16797 (same roof, shifted by 16.3, 63.8), roof garden on the east part', measured=True),
 43377: dict(parts=[([(-1126.5,758.5),(-1088,758.5),(-1088,725),(-1126.5,725)], 108, 29)], rest=(14, 4), clip=True, why='Dizengoff 102: tower on the east part, podium with a pool on the west part', measured=True),
 31784: dict(parts=[([(-1081.7,3.5),(-1059.5,-8.6),(-1053.4,2.6),(-1073.2,13.4)], 51, 14)], rest=(8, 2), why='King George 38: slab along the south-west front, low flat roof behind it', measured=True),
 23817: dict(h=100, f=28, why='whole footprint is a tower, mean surface height 85 m, photo agrees (floors estimated)', measured=True),
 52215: dict(parts=[([(915,-300),(975,-300),(975,-400),(915,-400)], 48, 12)], rest=(27, 7), clip=True, why='high part under the beam grid in the east, lower wing in the west; together the mean height of the city survey', measured=True),
 24820: dict(h=13, f=3, why='mean surface height 13 m over 9,000 m2, record says 2 floors', measured=True),
 # outside the play area, seen as skyline
 45268: dict(h=19, f=5, why='floor count missing in the record, mean surface height 18.7 m', measured=True),
 9721: dict(parts=[([(-84,-650),(-45,-650),(-45,-690),(-84,-690)], 48, 13)], rest=(8, 2), clip=True, why='tower on the west part, parking roof on the east part', measured=True),
 28897: dict(h=100, f=28, why='tower on the whole footprint in the photo (floors estimated)', measured=True),
 68154: dict(h=141, f=36, why='tower in the photo (floors estimated)', measured=True),
 68156: dict(h=141, f=36, why='tower in the photo (floors estimated)', measured=True),
 69370: dict(h=8, f=2, why='common base under 68154 and 68156 (height is a guess)', measured=True),
 16732: dict(parts=[([(636,-696.5),(702.5,-710.5),(697.3,-731),(633.5,-721.5)], 87, 23)], rest=(10, 2), clip=True, why='slab on the north part, terrace in the south', measured=True),
}
MERGED = {36732: 31064}                                     # outline lies inside the other one: drop it
# general rule: dsm_max > 45 and gova_simplex_2019 > 45 and dsm_mean > .25*dsm_max while the floor count gives less than half -> take dsm_max-3. Right as they are in the game:
RULE_EXCEPT = {31607, 23976, 7510, 66150, 19151, 43128, 29495, 51322}
# roofs, slabs and shade structures, no solid houses: nothing is built and the ground goes on. 43569 = Habima Square, it stands in habima_square.pack.json
NOT_SOLID = {36166, 36738, 43569, 1743, 1759, 5540, 5541, 5647, 66347, 36141, 36142, 36143, 69383,
             68337, 68960, 64494, 70346, 69277, 65470, 64706, 69918, 69245}       # on the sand: lifeguard huts and a row of shade huts, they stand in game/js/world/beach.js
NOT_THERE = [(541, 332), (-638, 1), (-37.5, 638.7), (-178.7, 639.5), (-177, -199.6), (586, 744), (-1407.7, 738), (-1728, 693.4), (-1858, -370),
             (-1784.4, 1064.3), (-1856.9, 819.7), (-1720.3, 1132.9), (-1728.6, 1107.2), (-1753, 985.8), (-1854.1, 763.1), (-1840.2, 646.3), (-1840.4, 629.5)]                         # blocks from Overture (id 0) that are not there in the 2026 photo: site cabins, a stair in the square; from the third on: shade roofs of schools (inputs/yards.json); last two lines: shade sails, shade roofs and lifeguard huts on the beaches (aerial view 2026; game/js/world/beach.js)
TRIM_WEST = {44258: -56, 68762: -56, 68764: -56}            # outlines about 3 m too wide on the west: real facade at this x
CHECK = {68714: 'game 134 m, surface model 25 m, but the 2026 photo shows a high tower with a crane still on its roof: keep', 15733: 'game 86 m, photo shows a concrete frame with cranes: mark as site', 43895: 'open concrete frame on the footprint, building site', 29428: 'court house, 7.6 m in the game, tower part belongs to 71216'}
def replaced():
    """numeric ids listed in meta.replaces of every registered landmark pack (the game itself honours only the names, so these houses are drawn twice today)"""
    ids = set(); ix = json.load(open(os.path.join(LM, 'index.json')))
    for n in (ix if isinstance(ix, list) else ix.get('packs') or list(ix)):
        f = os.path.join(LM, n+'.pack.json')
        if not os.path.exists(f): print('no pack', n); continue
        for r in (json.load(open(f)).get('meta') or {}).get('replaces') or []:
            if isinstance(r, int) or str(r).isdigit(): ids.add(int(r))
    return ids
# bridges between two houses that share one outline: the street goes on under them (Dizengoff Center, two bridges over Dizengoff Street)
PASSAGE = {31607: [[(-1067.4,308.0),(-1061.5,298.5),(-1040.9,313.0),(-1047.7,323.6)], [(-1023.3,247.7),(-1013.8,238.9),(-987.7,257.8),(-1002.2,263.6)]]}
def polys_(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 12]
def void(p, r): """an outline without a house: the ground goes on under it"""; return r['id'] in NOT_SOLID or r['id'] == 0 and any(p.contains(Point(q)) for q in NOT_THERE)
def split(p, F):
    """[(polygon, height, floors)] of one corrected footprint, the rest first"""
    P = [(Polygon(q).intersection(p) if F.get('clip') else Polygon(q), h, f) for q, h, f in F['parts']]; R = p.difference(unary_union([q for q, _, _ in P]).buffer(.02, join_style='mitre'))
    big = lambda g: [q for q in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])) if q.geom_type == 'Polygon' and q.area > 12]
    return ([(q, *F['rest']) for q in big(R)] if F['rest'] else []) + [(q, h, f) for g, h, f in P for q in big(g)]
def holes(p, r):
    """what a building takes out of the ground"""
    if void(p, r): return []
    if r['id'] in PASSAGE: return polys_(p.difference(unary_union([Polygon(q).buffer(.15, join_style='mitre') for q in PASSAGE[r['id']]])))
    if r['id'] in TRIM_WEST: x0, y0, x1, y1 = p.bounds; return [p.intersection(box(TRIM_WEST[r['id']], y0-1, x1+1, y1+1))]
    F = FIX.get(r['id']); return [q for q, _, _ in split(p, F)] if F and F.get('parts') and not F['rest'] else [p]
# hotels of the sixties to the eighties by the sea: concrete with balconies, no glass towers; Sea Tower and Orchid are flats
for i, k in {23911:'grid', 29165:'grid', 25232:'grid', 22844:'grid', 29500:'grid', 29701:'resi', 29686:'modern'}.items(): FIX[i] = dict(st=k, why='hotel')
def drop(): return replaced() | NOT_SOLID | set(MERGED)
def apply(B, doors):
    """last step of build_city2: heights, split footprints, houses that are not drawn (`gone`) or not there at all (`void`). The list keeps its order, new pieces are added at the end"""
    D = drop(); gone = [b for b in B if b['id'] in D or b['id'] == 0 and void(b['p'], b)]; n = [0, 0]; seen = set()
    for b in gone: b['gone'] = True; b['void'] = void(b['p'], b) or b['id'] in MERGED; b.pop('open', None)
    for b in gone:                                           # a landmark whose foot is not the outline of the record
        F = FIX.get(b['id'])
        if F and F.get('parts') and not F['rest'] and not b['void']: b['p'] = max(holes(b['p'], b), key=lambda q: q.area)
    for b in list(B):
        F = FIX.get(b['id'])
        if not F or b.get('gone'): continue
        if F.get('site'): b['site'] = True
        b['st'] = F.get('st', b['st'])
        if 'h' in F: b['h'], b['f'] = float(F['h']), F['f']; n[0] += 1; continue
        if not F.get('parts'): continue
        if b['id'] in seen: print('second body of', b['id']); continue
        seen.add(b['id']); r = random.Random(b['id']); Q = split(b['p'], F); n[1] += 1; high = b['zone']; home = 'מגורים' in high and 'תעסוקה' not in high
        for k, (q, h, f) in enumerate(Q):
            c = b if k == 0 else dict(b, retail=[], shops=0, on=0); c.pop('host', None); c.pop('open', None) if k else None
            q = q.simplify(.05); c['q'] = c['p'] = Polygon(q.exterior if q.exterior.is_ccw else list(q.exterior.coords)[::-1], [h_ for h_ in q.interiors if Polygon(h_).area > 4]); c['h'], c['f'] = float(h), f; c['rings'] = [list(c['p'].exterior.coords)[:-1]]+[list(h_.coords)[:-1] for h_ in c['p'].interiors]; c['cut'] = True
            if f >= 10 and 'st' not in F: c['st'] = r.choice(['resi', 'resi', 'fins'] if home else ['glass_blue', 'glass_grey', 'fins', 'grid']); c['pil'] = False; c['roof'] = 0
            if k: B.append(c)
    keep = [d for d in doors if not d['b'].get('gone') and not d['b'].get('cut')]; print('corrected: heights', n[0], 'split', n[1], 'not drawn', len(gone), 'of them nothing there', sum(b['void'] for b in gone), 'rooms lost', len(doors)-len(keep)); return keep
if __name__ == '__main__': d = drop(); print(len(d), 'ids to drop', sorted(d)); print('measured', [k for k, v in FIX.items() if v['measured']], 'open', [k for k, v in FIX.items() if not v['measured']])
