"""Yards of schools, kindergartens, scouts, homes and hospitals: fence, gate, guard's booth, courts, shade roofs, benches, flags. build_city2.py calls run() near its end (nothing stands in a fence, nobody
walks through one); `python yards.py` then writes game/data/yards.js for all regions, which game/js/world/yards.js draws.
Input: game/data/institutions.js (outline, gate, kind: tools/map/institutions.py) and inputs/yards.json (courts, shade roofs and things, read from the aerial view by hand)."""
import os, re, sys, json, math, random, subprocess
from place_kinds import FOOD
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]; GAME = os.path.join(HERE, '../../game/')
import shapely, region
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, linemerge
from shapely import STRtree, affinity
W = os.environ.get('WORK', region.R['work'])
#            fence, height, gate width, what the gate is, booth, flag, benches per 100 m2
KIND = dict(school=('bars', 2.4, 1.6, 'leaf', 1, 1, .5), kindergarten=('bars', 1.8, 1.3, 'shut', 0, 0, .7), youth=('mesh', 2., 1.9, 'logs', 0, 0, 0), community=('bars', 1.6, 2.4, 'open', 0, 1, .5),
            hospital=('low', .75, 5., 'bar', 1, 0, .25), seniorshome=('hedge', .7, 3., 'open', 0, 0, .8), fire=('low', .6, 9., 'open', 0, 1, 0))
FULL = {int(i) for l in open(os.path.join(GAME, 'data/institutions.js'), encoding='utf-8') if '"full":1' in l or 'full:1' in l for i in json.loads('['+re.search(r'"?b"?:\[([\d,]*)\]', l).group(1)+']')}   # houses that belong to one institution alone
EAT = set(FOOD.values())
def stays(mid, kind, trust):
    """a business in a house that belongs to one institution: only places to eat that are surely there (Pastel at the museum, Olivery at the opera)"""
    return mid not in FULL or kind in EAT and trust >= .9
def flat(g): return [g] if g.geom_type == 'Polygon' else [p for q in getattr(g, 'geoms', []) for p in flat(q)]
def lines(g): return [g] if g.geom_type == 'LineString' else [l for q in getattr(g, 'geoms', []) for l in lines(q)]
def rect(x, y, l, w, a): return affinity.translate(affinity.rotate(box(-l/2, -w/2, l/2, w/2), a, origin=(0, 0)), x, y)
def listed(): return json.loads(subprocess.run(['node', '-e', "import('%s').then(m=>console.log(JSON.stringify(m.LIST)))" % os.path.join(GAME, 'data/institutions.js')], capture_output=True, text=True, check=True).stdout)
def outline(r): p = shapely.make_valid(Polygon(list(zip(r['yard'][::2], r['yard'][1::2])))); return max(flat(p), key=lambda q: q.area)
def court(p):
    """a painted court on the ground of the map: middle, length, width, turn"""
    q = p.minimum_rotated_rectangle
    if q.area < 90 or p.area < .84*q.area: return None
    c = list(q.exterior.coords); a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2]); u = (c[0], c[1]) if a > b else (c[1], c[2]); L, B = max(a, b), min(a, b)
    return None if L > 46 or L < 11 or B < 6.5 or L > 2.9*B else [round(q.centroid.x, 1), round(q.centroid.y, 1), round(L-.5, 1), round(B-.5, 1), round(math.degrees(math.atan2(u[1][1]-u[0][1], u[1][0]-u[0][0])), 1), None]
PHOTO = []
def paint(c):
    """colour of a court as it is painted, from the aerial view (a number, no picture is kept)"""
    try:
        if not PHOTO: import photo; PHOTO.append(photo.Photo())
        q = PHOTO[0].sample(rect(*c[:5]), 1.5)
    except Exception as e: print('   no aerial view for the courts:', e); PHOTO.append(None); q = []
    if len(q) < 30: return 'grey'
    r, g, b = sorted(q[:, 0])[len(q)//2], sorted(q[:, 1])[len(q)//2], sorted(q[:, 2])[len(q)//2]; return 'green' if g > r*1.08 and g >= b*.98 else 'blue' if b > r*1.12 else 'red' if r > g*1.16 else 'grey'
def run(B, S, props, park):
    """returns props and parked cars that stay, and the strips nobody walks through"""
    own = box(*region.OWN); HAND = json.load(open(os.path.join(HERE, 'inputs/yards.json'))); H = [b['p'] for b in B if not b.get('gone')]; ht = STRtree(H); hits = lambda g, d=0.: [H[i] for i in ht.query(g, predicate='dwithin', distance=d)]
    street = {k: STRtree(flat(S[k])) for k in ('sidewalk', 'road', 'cycle', 'plaza', 'boulevard')}; pave = STRtree([p for k in ('sidewalk', 'plaza', 'boulevard', 'path', 'cycle', 'road') for p in flat(S[k])]); road = STRtree(flat(S['road'])); out = []; used = []; block = []; keep = []; seen = set()
    for r in sorted((r for r in listed() if r.get('yard')), key=lambda r: (r['k'] not in KIND, r['id'])):
        Y = outline(r)
        if r['k'] not in KIND or not own.contains(Y.centroid): continue
        way = unary_union([p for k, t in street.items() for p in (t.geometries[i] for i in t.query(Y, predicate='intersects'))]).buffer(.05); q = [p for p in flat(Y.difference(way)) if p.area > 30]     # the parcel often reaches into the pavement: the fence stands at its inner edge
        if q and max(p.area for p in q) > .7*Y.area: Y = max(q, key=lambda p: p.area).simplify(.1)
        style, h, gw, gk, booth, flag, bench = KIND[r['k']]; rnd = random.Random(r['id']); hand = HAND.get(r['id'], {}); Y = max(flat(Y.buffer(-.2, join_style='mitre')), key=lambda q: q.area); ring = LineString(Y.exterior.coords); shapely.prepare(Y); near = unary_union(hits(Y, 1.))
        free = lambda g, d=0.: near.is_empty or near.distance(g) > d
        # the gate: near the address, a pavement in front of it and room behind it
        best = None; G = Point(r['g'][:2]) if r.get('g') else None
        for s in shapely.line_locate_point(ring, shapely.points([ring.interpolate(t).coords[0] for t in range(0, int(ring.length))])):
            p = ring.interpolate(s); a, b = ring.interpolate(max(0, s-.6)), ring.interpolate(min(ring.length, s+.6)); L = math.hypot(b.x-a.x, b.y-a.y)
            if L < 1.1: continue
            ux, uy = (b.x-a.x)/L, (b.y-a.y)/L; nx, ny = uy, -ux
            if Y.contains(Point(p.x+nx*.5, p.y+ny*.5)): nx, ny = -nx, -ny
            wide = LineString([(p.x-ux*(gw/2+.3), p.y-uy*(gw/2+.3)), (p.x+ux*(gw/2+.3), p.y+uy*(gw/2+.3))]); q = Point(p.x+nx*1.6, p.y+ny*1.6)
            c = (p.distance(G) if G else 0)+60*(not len(pave.query(q, predicate='dwithin', distance=.6)))+200*(not free(wide, .25))+90*(not free(Point(p.x-nx*1.5, p.y-ny*1.5), .7))+30*(wide.hausdorff_distance(ring.intersection(wide.buffer(.3))) > .4)
            if best is None or c < best[0]: best = (c, p.x, p.y, nx, ny, ux, uy)
        c, gx, gy, nx, ny, ux, uy = best; at = lambda t, o: (gx+ux*t+nx*o, gy+uy*t+ny*o); gap = LineString([at(-gw/2, 0), at(gw/2, 0)]).buffer(.35)
        # the fence: not where a house stands on the line, not over a street, not twice where two yards meet
        line = ring.difference(unary_union([near.buffer(.4), gap]+used+[road.geometries[i].buffer(.2) for i in road.query(ring, predicate='intersects')])); line = [l.simplify(.12) for l in lines(linemerge(line) if line.geom_type == 'MultiLineString' else line)]; line = [l for l in line if l.length > .9]
        used += [l.buffer(.9) for l in line]; o = dict(id=r['id'], s=style, h=h, f=[[round(v, 2) for q in l.coords for v in q] for l in line], g=[round(v, 2) for v in (gx, gy, nx, ny, gw)]+[gk]); taken = [gap.buffer(.6), LineString([at(0, -4), at(0, 3)]).buffer(gw/2+.4)]
        fits = lambda g, d=.3: Y.contains(g) and free(g, d) and not any(g.intersects(t) for t in taken)
        if booth:
            for t in (gw/2+2.05, -gw/2-2.05):
                q = at(t, -1.15)
                if fits(rect(*q, 1.5, 1.5, math.degrees(math.atan2(uy, ux))).buffer(-.05), .1): o['b'] = [round(v, 2) for v in q]; taken.append(Point(q).buffer(1.3)); break
        for t in ((-1 if o.get('b') and (o['b'][0]-gx)*ux+(o['b'][1]-gy)*uy > 0 else 1)*k*(gw/2+1.35) for k in (1, -1)):      # the name on the fence beside the gate
            q = Point(at(t, 0))
            if any(l.distance(q) < .2 for l in line) and all(any(l.distance(Point(at(t+e, 0))) < .25 for l in line) for e in (-.9, .9)): o['n'] = [round(v, 2) for v in (*at(t, .06), nx, ny)]; break
        # courts and shade roofs: from the aerial view, moved a little where a house of the map is in the way
        def place(x, y, l, w, a, most):
            P = [(rect(x+dx, y+dy, l, w, a), abs(dx)+abs(dy), x+dx, y+dy) for dx in (0, 1.5, -1.5, 3, -3) for dy in (0, 1.5, -1.5, 3, -3)]; q = min(P, key=lambda q: q[0].intersection(near).area/q[0].area*60+q[1]); return (q[0], round(q[2], 1), round(q[3], 1)) if q[0].intersection(near).area < most*q[0].area else None
        o['c'] = []; o['r'] = []
        for x, y, l, w, a, col in hand.get('court', []):
            q = place(x, y, l, w, a, .08)
            if q: o['c'].append([q[1], q[2], l, w, a, col]); taken.append(q[0].buffer(.4)); keep.append(q[0])
            else: print('   no room for a court', r['id'], x, y)
        for p in flat(S['pitch']):
            if Y.contains(p.centroid) and not any(p.intersection(t).area > .3*p.area for t in taken) and court(p): c = court(p); c[5] = paint(c); o['c'].append(c); taken.append(p); keep.append(p)
        for x, y, l, w, a, col, e, *up in hand.get('sail', []):
            if up: o['r'].append([x, y, l, w, a, col, e, *up]); continue      # on a roof
            q = place(x, y, l, w, a, .2)
            if q: o['r'].append([q[1], q[2], l, w, a, col, e]); keep.append(q[0].buffer(-.6)); taken += [Point(c).buffer(.5) for c in q[0].exterior.coords]
            else: print('   no room for a shade roof', r['id'], x, y)
        if r['k'] == 'kindergarten' and not o['r']:
            q = [p for p in flat(Y.difference(unary_union([near.buffer(1.2)]+taken))) if p.area > 25]
            if q: c = shapely.maximum_inscribed_circle(max(q, key=lambda p: p.area)); R = c.length
            if q and R > 2.2: m = c.coords[0]; k = min(4.2, R)*1.36; o['r'].append([round(m[0], 1), round(m[1], 1), round(k*1.1, 1), round(k*.9, 1), round(math.degrees(math.atan2(uy, ux)), 1), rnd.choice(['blue', 'white', 'yellow']), 3.2]); taken += [Point(c).buffer(.5) for c in rect(m[0], m[1], k*1.1, k*.9, math.degrees(math.atan2(uy, ux))).exterior.coords]
        o['t'] = []; put = lambda k, x, y, a, rad: (o['t'].append([k, round(x, 2), round(y, 2), round(a)]), taken.append(Point(x, y).buffer(rad)))
        for k, x, y, a in hand.get('things', []): put(k, x, y, a, 1.)
        if flag:
            for t, d in ((gw/2+2.6, 3.4), (-gw/2-2.6, 3.4), (gw/2+4.5, 6), (-gw/2-4.5, 6), (0, 9)):
                if fits(Point(at(t, -d)), .8): put('flag', *at(t, -d), 0, .6); break
        want = min(9, max(2, int(Y.difference(near).area*bench/100))) if bench else 0
        for l in sorted(line, key=lambda l: -l.length)+[LineString(q.buffer(.2).exterior.coords) for q in hits(Y)]:       # benches along the fence and the walls, looking into the yard
            for s in range(3, int(l.length)-1, 7):
                if want <= 0: break
                p = l.interpolate(s); q = l.interpolate(s+.5); th = math.atan2(q.y-p.y, q.x-p.x)
                for sg in (1, -1):
                    x, y = p.x-math.sin(th)*sg*.75, p.y+math.cos(th)*sg*.75
                    if fits(Point(x, y).buffer(.7), .25) and fits(Point(x-math.sin(th)*sg*1.2, y+math.cos(th)*sg*1.2), .4): put('bench', x, y, math.degrees(th)+90*sg, 3.); want -= 1; break
        o = {k: v for k, v in o.items() if v != []}; out.append(o); block += [l.buffer(.32) for l in line]; keep += [l.buffer(.45) for l in line]+[taken[1]]+([Point(o['b']).buffer(1.1)] if o.get('b') else [])+[Point(t[1], t[2]).buffer(.7) for t in o.get('t', [])]
    for i, h in HAND.items():                                # courts, roofs and steps without a yard
        if not isinstance(h, dict) or i in {o['id'] for o in out} or not (h.get('sail') or h.get('things') or h.get('court')): continue
        q = (h.get('court') or h.get('sail') or h['things'])[0]; q = Point(q[1:3] if isinstance(q[0], str) else q[:2])
        if own.contains(q): out.append(dict(id=i, **{k: v for k, v in (('c', h.get('court')), ('r', h.get('sail')), ('t', h.get('things'))) if v})); keep += [rect(*c[:5]).buffer(.4) for c in h.get('court', [])]; keep += [LineString([(t[1], t[2]), (t[1]+math.cos(math.radians(t[3]))*t[5], t[2]+math.sin(math.radians(t[3]))*t[5])]).buffer(t[4]/2+.3, cap_style='flat') for t in h.get('things', []) if t[0] == 'steps']
    for p in flat(S['pitch']):                               # courts in parks: lines, hoops or goals
        c = court(p) if own.contains(p.centroid) else None
        if c and not any(p.intersects(rect(*q[:5])) for o in out for q in o.get('c', [])): c[5] = paint(c); out.append(dict(id='court%d_%d' % (c[0], c[1]), c=[c])); keep.append(p)
    N = []; at_ = {}; [at_.setdefault(b['id'], []).append(b['p']) for b in B if not b.get('gone')]
    for r in listed():                                       # the house that carries the name: the one nearest to the gate
        c = [(p.distance(Point(r['g'][:2] if r.get('g') else (r['x'], r['y']))), -p.area, i, p.bounds) for i in r.get('b', []) for p in at_.get(i, [])]
        if c: _, _, i, b = min(c); N.append([r['id'], i, round((b[0]+b[2])/2, 1), round((b[1]+b[3])/2, 1)])
    json.dump(N, open(W+'names.json', 'w'))
    n = {k: len(v) for k, v in props.items()}; K = STRtree(keep) if keep else None
    if K: props = {k: [t for t in v if not len(K.query(Point(t[0], t[1]), predicate='intersects'))] for k, v in props.items()}; park = [p for p in park if not len(K.query(rect(p[0], p[1], 4.5, 1.9, math.degrees(p[2])), predicate='intersects'))]
    json.dump(out, open(W+'yards.json', 'w')); print('yards', sum('f' in o for o in out), 'fence', round(sum(LineString(list(zip(f[::2], f[1::2]))).length for o in out for f in o.get('f', []))), 'm, courts', sum(len(o.get('c', [])) for o in out), 'shade roofs', sum(len(o.get('r', [])) for o in out), 'booths', sum('b' in o for o in out), 'names on fences', sum('n' in o for o in out), 'things in the way taken out', sum(n.values())-sum(map(len, props.values())))
    return props, park, unary_union(block)
def gardens(F):
    """garden walls of the ground step without those that run along the fence of a yard"""
    f = W+'yards.json'; K = [LineString(list(zip(l[::2], l[1::2]))).buffer(1.7) for o in json.load(open(f)) for l in o.get('f', [])] if os.path.exists(f) else []
    if not K: return F
    t = STRtree(K); out = [q for q in F if not len(t.query(LineString([q[:2], q[2:4]]), predicate='covered_by'))]; print('garden walls beside yard fences taken out', len(F)-len(out)); return out
if __name__ == '__main__':
    have = lambda n: [(i, o) for i, _ in region.PARTS for f in [region.ALL[i]['work']+n] if os.path.exists(f) for o in json.load(open(f))]     # the regions overlap: a yard counts once, a name comes from the region that is responsible for its house
    L = list({o['id']: o for _, o in reversed(have('yards.json'))}.values())[::-1]; N = {}; [N.setdefault(o[0], o) for own in (True, False) for i, o in have('names.json') if not own or region.owner(*o[2:]) == i]; N = sorted(N.values()); f = os.path.join(GAME, 'data/yards.js')
    S = [h for R in region.ALL.values() if os.path.exists(R['out']+'sites.json') for h in json.load(open(R['out']+'sites.json'))]
    open(f, 'w').write('''// Yards of the institutions (institutions.js), courts of the parks. Generated by tools/map/yards.py, do not edit by hand (courts, roofs and things: tools/map/inputs/yards.json).
// x east, y north in metres (in the game z = -y). s h = fence and its height, f = its pieces, g = gate [x, y, outward x, y, width, kind], b = guard's booth, n = name on the fence [x, y, outward],
// c = courts [x, y, length, width, degrees, colour], r = shade roofs [x, y, length, width, degrees, colour, height of the edge], t = things [kind, x, y, degrees]
export const YARDS = [
'''+',\n'.join(json.dumps(o, separators=(',', ':')) for o in L)+'''\n];\n// house that carries the name of an institution: [id, number of the building, middle of the house x, y]\nexport const NAMES = [\n'''+',\n'.join(json.dumps(q, separators=(',', ':')) for q in N)+'\n];\n// hotels and towers by the sea with letters on the roof: [Hebrew, English, number of the building, middle x, y]\nexport const ROOFS = [\n'+',\n'.join(json.dumps([h['he'].replace('מלון ', ''), h['en'].replace(' Hotel', ''), h['house'], *h['at']], ensure_ascii=False, separators=(',', ':')) for h in S if h.get('house') and h['key'] != 'old_embassy')+'\n];\n'); print(len(L), 'yards and courts,', os.path.getsize(f), 'bytes')
