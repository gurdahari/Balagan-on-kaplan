"""assemble the zones into kaplan.json and check it"""
import sys, importlib, time
sys.path.insert(0, '/home/user/balagan/tools/map/trace/kaplan_src')
from lib import *
import lib
OUT = '/home/user/balagan/tools/map/trace/kaplan.json'
KXY = (math.cos(math.radians(32.0728))*111319.49, 110902.0)
def rnd(P, n=2): return [[round(float(x), n), round(float(y), n)] for x, y in P]
def ring(r, eps=.03):
    q = Polygon(r).simplify(eps) if eps else Polygon(r)
    c = list(q.exterior.coords)[:-1] if q.geom_type == 'Polygon' and not q.is_empty else list(r.coords)[:-1]
    return rnd(c)
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [p for h in g.geoms for p in polys(h)] if hasattr(g, 'geoms') else []
def turn(a, b, c):
    t1 = math.atan2(b[1]-a[1], b[0]-a[0]); t2 = math.atan2(c[1]-b[1], c[0]-b[0]); return (math.degrees(t2-t1)+180) % 360-180
def clean(P, closed=True):
    """take out the little steps back and sideways where two readings of the same line meet"""
    P = [tuple(map(float, p[:2])) for p in P]
    if closed and P[0] == P[-1]: P = P[:-1]
    for _ in range(200):
        n = len(P); hit = False
        for j in (range(n) if closed else range(1, n-2)):
            if n < 5: break
            a, b, c, d = P[j-1], P[j], P[(j+1) % n], P[(j+2) % n]; L = math.dist(b, c)
            if L < 1e-6: P.pop(j); hit = True; break
            if math.dist(a, b) < 1e-6 or math.dist(c, d) < 1e-6: continue
            t1, t2 = turn(a, b, c), turn(b, c, d)
            if t1*t2 < 0 and abs(t1) > 145 and abs(t2) > 145 and L < 4.2:
                for q in (b, c): P.remove(q)
                hit = True; break
            if t1*t2 < 0 and abs(t1) > 40 and abs(t2) > 40 and L < .45:
                P[j] = ((b[0]+c[0])/2, (b[1]+c[1])/2); P.pop((j+1) % n); hit = True; break
        if not hit: break
    return P
def cleanp(p):
    s = p.simplify(.02); s = s if s.is_valid and s.geom_type == 'Polygon' else p
    q = Polygon(clean(s.exterior.coords), [clean(i.coords) for i in s.interiors])
    if q.is_valid and abs(q.area-p.area) < 25: return q
    print('  not cleaned', round(p.area), q.is_valid, round(q.area-p.area, 1)); return p
def buildings():
    G = '/home/user/balagan/tools/map/trace/kaplan_src/l513.json'; out = []
    for b in json.load(open(G)):
        for r in (b.get('geometry') or {}).get('rings', []):
            q = [((x-34.7862)*KXY[0], (y-32.0728)*KXY[1]) for x, y, *_ in r]
            p = Polygon(q).buffer(0)
            if p.area > .5 and p.intersects(box(-520, -300, 820, 500)): out.append(p)
    return out
def canopies():
    G = '/home/user/balagan/tools/map/trace/kaplan_src/l574.json'; out = []
    for b in json.load(open(G)):
        for r in (b.get('geometry') or {}).get('rings', [])[:1]:
            q = [((x-34.7862)*KXY[0], (y-32.0728)*KXY[1]) for x, y, *_ in r]
            if -500 < q[0][0] < 800 and -260 < q[0][1] < 460: out.append(Polygon(q).buffer(0))
    return out
def build(zones, region, out=OUT, quiet=False):
    for z in zones: importlib.import_module(z)
    RG = Polygon(M(region) if isinstance(region, str) else region).buffer(0)
    B = [b for b in buildings()]; BU = unary_union(B); NB = getattr(lib, 'NOBUILD', [])
    RGc = RG.difference(BU.buffer(.01)); RGc = max(polys(RGc), key=lambda p: p.area); RG = Polygon(RGc.exterior).simplify(.03)
    isl_u = unary_union([g for g in lib.ISL]) if lib.ISL else Polygon()
    rd = unary_union([r.buffer(.01) for r in lib.ROAD]).buffer(-.01).difference(isl_u).intersection(RG)
    rd = unary_union([cleanp(p) for p in polys(rd) if p.area > .5])
    J = dict(name='kaplan', region=ring(RG.exterior, 0))
    J['road'] = []
    for p in polys(rd):
        q = p.simplify(.03); q = q if q.is_valid and q.geom_type == 'Polygon' else p
        for _ in range(3):      # rounding to centimetres may make a thin spike touch itself
            z = Polygon(rnd(q.exterior.coords), [rnd(i.coords) for i in q.interiors])
            if z.is_valid: break
            q = max(polys(q.buffer(-.02).buffer(.02).simplify(.02)), key=lambda t: t.area)
        h = [ring(i, 0) for i in q.interiors if Polygon(i).area > .15]
        J['road'].append({'r': ring(q.exterior, 0), **({'h': h} if h else {})})
    # areas: later ones win over earlier ones; nothing lies on asphalt or outside the region
    done = []; A = []
    for a in reversed(lib.AREA):
        g = a['g'].intersection(RG)
        if not a.get('isl') and not a.get('over'): g = g.difference(rd.buffer(.005))
        elif a.get('over'): g = g.difference(rd.buffer(.005))
        if done: g = g.difference(unary_union(done))
        for p in polys(g.buffer(-.02).buffer(.02)):
            if p.area > .12: A.append((a['k'], p))
        done.append(a['g'].buffer(0))
    LU = unary_union([Polygon(l['r']).buffer(.01) for l in lib.LOW if l['k'] != 'covered']) if lib.LOW else Polygon(); LOWA = []; A2 = []
    for k, p in A:
        if LU.is_empty or not p.intersects(LU): A2.append((k, p)); continue
        LOWA += [(k, q) for q in polys(p.intersection(LU).buffer(-.02).buffer(.02)) if q.area > .3]; A2 += [(k, q) for q in polys(p.difference(LU).buffer(-.02).buffer(.02)) if q.area > .12]
    A = A2
    for k, p in reversed(A):
        q = p.simplify(.03); q = q if q.is_valid and q.geom_type == 'Polygon' and q.area > 0 else p
        h = [ring(i, 0) for i in q.interiors if Polygon(i).area > .1]
        J['area'] = J.get('area', [])+[{'k': k, 'r': ring(q.exterior, 0), **({'h': h} if h else {})}]
    R1 = RG.buffer(.05)
    J['xw'] = [[round(float(x), 2), round(float(y), 2), round(float((d+180) % 360-180), 1), round(float(L), 2), round(float(w), 2)] for x, y, d, L, w in lib.XW]
    def clip(P, g):
        q = LineString(P).intersection(g)
        if q.is_empty: return []
        if q.geom_type == 'LineString': return [list(q.coords)]
        q = linemerge(q) if q.geom_type == 'MultiLineString' else q
        return [list(s.coords) for s in getattr(q, 'geoms', [q]) if s.geom_type == 'LineString' and s.length > .3]
    LU = unary_union([Polygon(l['r']).buffer(.01) for l in lib.LOW if l['k'] != 'covered']) if lib.LOW else Polygon(); GR = R1.difference(LU.buffer(-.02)); lowx = []
    for l in lib.LINE+lib.LANE: l['p'] = clean(l['p'], False) if len(l['p']) > 4 else l['p']
    J['line'] = [dict(l, p=rnd(s)) for l in lib.LINE for s in clip(l['p'], GR)]
    lowx += [dict(l, p=s) for l in lib.LINE for s in (clip(l['p'], LU) if not LU.is_empty else []) if LineString(s).length > 1.5]
    J['lane'] = []
    for l in lib.LANE:
        for s in clip(l['p'], GR):
            d = dict(p=rnd(LineString(s).simplify(.03).coords), bus=bool(l['bus'])); d.update({k: v for k, v in l.items() if k not in ('p', 'bus')}); J['lane'].append(d)
    J['arrow'] = [[round(x, 2), round(y, 2), round((d+180) % 360-180, 1), k] for x, y, d, k in lib.ARROW]
    J['merge'] = [a[:3] for a in J['arrow'] if a[3] == 'M']; J['arrow'] = [a for a in J['arrow'] if a[3] != 'M']   # build_city.py knows S, L, R only
    J['bay'] = []
    for b in lib.BAY:
        q = Polygon(b['r']).buffer(0)
        if b['k'] == 'bus': c = polys(q.intersection(rd)); q = max(c, key=lambda p: p.area) if c else q
        J['bay'].append({'k': b['k'], 'r': ring(q.exterior, 0)})
    J['wall'] = [dict(w, p=rnd(s)) for w in lib.WALL for s in clip(w['p'], RG.buffer(.6))]
    CAN = unary_union(canopies()).buffer(.4)
    J['obj'] = [[round(x, 2), round(y, 2), round(d, 1), k] for x, y, d, k in lib.OBJ if RG.buffer(.3).contains(Point(x, y)) and not (k in ('tree', 'bush') and CAN.contains(Point(x, y)))]
    seen = []; DD = dict(shelter=3.0, bench=1.0, tree=1.3, palm=1.3, planter=1.2, bikes=1.2, column=1.0, bush=.8, stairs=2.0)      # overlapping views: the same thing read twice
    for o in J['obj']:
        if not any(o[3] == q[3] and math.hypot(o[0]-q[0], o[1]-q[1]) < DD.get(o[3], .6) for q in seen): seen.append(o)
    J['obj'] = seen
    J['low'] = [dict(l, r=rnd(l['r']), dir=round(float(l['dir']), 1)) for l in lib.LOW]; J['lowlane'] = [dict(l, p=rnd(LineString(l['p']).simplify(.03).coords)) for l in lib.LOWLANE]
    J['lowroad'] = []
    for r in lib.LOWROAD:
        for p in polys(Polygon(r).buffer(0).simplify(.03)):
            if p.area > .5: J['lowroad'].append({'r': ring(p.exterior, 0), **({'h': [ring(i, 0) for i in p.interiors]} if p.interiors else {})})
    J['lowarea'] = [dict(k=k, r=ring(p.exterior, 0)) for k, p in LOWA]+[dict(k=o['k'], r=ring(p.exterior, 0)) for o in lib.LOWAREA for p in polys(Polygon(o['r']).buffer(0)) if p.area > .2]
    J['lowline'] = [dict(l, p=rnd(LineString(l['p']).simplify(.03).coords)) for l in lib.LOWLINE+lowx]; J['lowarrow'] = [[round(x, 2), round(y, 2), round((d+180) % 360-180, 1), k] for x, y, d, k in lib.LOWARROW]
    J['lowpaint'] = [dict(k=o['k'], r=rnd(o['r'])) for o in lib.LOWPAINT]; J['mouth'] = [dict(o, p=rnd(o['p'])) for o in lib.MOUTH]; J['step'] = [dict(o, p=rnd(o['p'])) for o in lib.STEP]
    J['paint'] = [dict(k=p['k'], r=rnd(p['r'])) for p in lib.PAINT]
    J['xwr'] = [dict(i=o['i'], r=rnd(o['r']), bar=round(o['bar'], 1)) for o in lib.XWR]
    J['roof'] = [dict(k=o['k'], r=rnd(o['r']), h=o['h']) for o in lib.ROOF]
    J['dia'] = [[round(x, 2), round(y, 2), round(d, 1)] for x, y, d in lib.DIA]
    out_obj = [o for o in lib.OBJ if not RG.buffer(.3).contains(Point(o[0], o[1]))]
    t = out+'.tmp'; s = json.dumps(J, separators=(',', ':')); open(t, 'w').write(s); os.replace(t, out)
    if not quiet:
        print('bytes', len(s), {k: len(v) for k, v in J.items() if isinstance(v, list)}, 'region m2', round(RG.area), 'road m2', round(rd.area), 'obj outside', len(out_obj))
        check(J, RG, rd, BU)
    return J
def check(J, RG, rd, BU):
    bad = 0
    def say(*a):
        nonlocal bad; bad += 1
        if bad < 200: print('  !', *a)
    def simple(r, n): 
        p = Polygon(r)
        if not p.is_valid or p.area < .05: say('ring', n, 'invalid', p.area)
        return p
    simple(J['region'], 'region')
    for i, o in enumerate(J['road']):
        for r in [o['r']]+o.get('h', []): simple(r, f'road{i}')
        if not Polygon(o['r'], o.get('h', [])).is_valid: say('road', i, 'holes invalid')
    for i, o in enumerate(J.get('area', [])):
        for r in [o['r']]+o.get('h', []): simple(r, f"area{i} {o['k']} {o['r'][0]}")
        if not Polygon(o['r']).within(RG.buffer(.1)): say('area', i, o['k'], o['r'][0], 'outside region')
    rb = rd.buffer(.25)
    for i, l in enumerate(J['lane']):
        L = LineString(l['p']); d = L.difference(rb).length
        if d > .3: say('lane', i, l['p'][0], l['p'][-1], 'off road by', round(d, 1))
        s = L.buffer(.9, cap_style=2).difference(rd).area
        if s > max(1.5, .04*L.length*2): say('lane', i, l['p'][0], l['p'][-1], 'close to kerb, m2', round(s, 1))
    for i, l in enumerate(J['line']):
        d = LineString(l['p']).difference(rd.buffer(.5)).length
        if d > .5: say('line', i, l['k'], l['p'][0], 'off road by', round(d, 1))
    skew = {o['i'] for o in J.get('xwr', [])}
    for i, x in enumerate(J['xw']):
        if i in skew: continue
        p = affinity.translate(affinity.rotate(box(-x[3]/2+.3, -x[4]/2+.1, x[3]/2-.3, x[4]/2-.1), x[2], origin=(0, 0)), x[0], x[1]); o = p.difference(rd).area
        if o > 1.2: say('xw', i, x, 'off road m2', round(o, 1))
    for i, a in enumerate(J['arrow']):
        L = [(LineString(l['p']).distance(Point(a[0], a[1])), l) for l in J['lane']]; d, l = min(L, key=lambda t: t[0])
        if d > .9: say('arrow', i, a, 'is', round(d, 1), 'm from the nearest lane'); continue
        q = LineString(l['p']); s = q.project(Point(a[0], a[1])); u, v = q.interpolate(max(0, s-1)), q.interpolate(min(q.length, s+1)); th = math.degrees(math.atan2(v.y-u.y, v.x-u.x)); dd = abs((th-a[2]+180) % 360-180)
        if dd > 20: say('arrow', i, a, 'turned against its lane by', round(dd))
    # driving on the right: neighbour lanes in the opposite direction must lie to the left
    for i, l in enumerate(J['lane']):
        q = LineString(l['p'])
        if q.length < 6: continue
        m = q.interpolate(.5, normalized=True); a = q.interpolate(max(0, q.length/2-1)); b = q.interpolate(q.length/2+1); t = np.array([b.x-a.x, b.y-a.y]); t /= np.hypot(*t); n_ = np.array([t[1], -t[0]])
        for j, k in enumerate(J['lane']):
            if i == j: continue
            w = LineString(k['p']); s = w.project(m); c = w.interpolate(s); v = np.array([c.x-m.x, c.y-m.y]); D = float(v@n_)
            if .5 < D < 9 and abs(v@t) < 1 and 1 < s < w.length-1:
                a2 = w.interpolate(max(0, s-1)); b2 = w.interpolate(min(w.length, s+1)); t2 = np.array([b2.x-a2.x, b2.y-a2.y]); t2 /= np.hypot(*t2)
                if t2@t < -.7 and not l.get('contra') and not k.get('contra'): say('lane', i, l['p'][0], 'has opposite lane', j, k['p'][0], 'on its right')
    for o in J['low']: simple(o['r'], 'low '+o['k'])
    lr = unary_union([Polygon(o['r'], o.get('h', [])).buffer(.02) for o in J['lowroad']]) if J['lowroad'] else Polygon(); lu = unary_union([Polygon(o['r']).buffer(.02) for o in J['low']]) if J['low'] else Polygon()
    for i, o in enumerate(J['lowroad']): simple(o['r'], f'lowroad{i}'); d = Polygon(o['r']).difference(lu.buffer(.1)).area; (d > .5) and say('lowroad', i, o['r'][0], 'outside the low pieces m2', round(d, 1))
    for i, o in enumerate(J['lowarea']): simple(o['r'], 'lowarea '+o['k'])
    ov = lr.difference(unary_union([Polygon(o['r']).buffer(.05) for o in J['low'] if o['k'] == 'covered']+[Polygon()])).intersection(rd).area; (ov > 1) and say('lowroad overlaps the road at street level, m2', round(ov, 1))
    for i, o in enumerate(J['lowlane']):
        d = LineString(o['p']).difference(lr.buffer(.3)).length
        if d > .5: say('lowlane', i, o['p'][0], o['p'][-1], 'off lowroad by', round(d, 1))
    for o in J['lowpaint']: simple(o['r'], 'lowpaint '+str(o['r'][0]))
    for o in J['bay']: simple(o['r'], 'bay '+o['k']+str(o['r'][0]))
    for o in J['roof']: simple(o['r'], 'roof '+o['k'])
    for o in J['paint']: simple(o['r'], 'paint '+o['k']+str(o['r'][0]))
    print('checks done,', bad, 'remarks')
