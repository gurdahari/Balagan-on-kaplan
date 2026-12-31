"""Writes game/data/center.js: every shop of Dizengoff Center with its front, its room and its look, from center_plan.py and center_shops.py."""
import json, math, os, sys
import center_plan as C
def grilles():
    """at every gate, and in building A on both sides of the way from gate 5 to gate 7, which stays open on Shabbat"""
    L = []
    def bar(b, p, q, z, night=0): L.append([b, round((p[0]+q[0])/2, 2), round(z+C.H0, 2), round(-(p[1]+q[1])/2, 2), round(math.atan2(q[1]-p[1], q[0]-p[0]), 4), round(math.hypot(q[0]-p[0], q[1]-p[1]), 2), night])
    for b, W, N in (('A', C.WA, {'g1': 0, 'g3': 0, 'g5': 1, 's': 1}), ('B', C.WB, {'g2': 0, 'g4': 0, 'g6': 0})):
        for w in W[0]:
            if w.name not in N: continue
            (x0, y0, z0), (x1, y1, z1) = w.P[-2], w.P[-1]; l = math.hypot(x1-x0, y1-y0); d = ((x1-x0)/l, (y1-y0)/l); t = 1-(C.SET+.75)/l; m = (x0+(x1-x0)*t, y0+(y1-y0)*t); k = w.w/2+.05; bar(b, (m[0]-d[1]*k, m[1]+d[0]*k), (m[0]+d[1]*k, m[1]-d[0]*k), z0+(z1-z0)*t, N[w.name])
    A = C.LA; i0, i1 = A.at['ne']; g5 = next(w for w in C.WA[0] if w.name == 'g5').P[0]; n = min(range(i0, i1), key=lambda i: math.hypot(A.I[i][0]+A.O[i][0]-2*g5[0], A.I[i][1]+A.O[i][1]-2*g5[1]))-2
    for i in (n, A.at['sw'][0]+1): bar('A', A.I[i], A.O[i], A.z(i, 0))
    return L
HERE = os.path.dirname(os.path.abspath(__file__)); U, _ = C.place(); R = []
for i, u in enumerate(U):
    x, y = (u.a[0]+u.c[0])/2, (u.a[1]+u.c[1])/2; s = u.s; yaw = math.atan2(u.n[0], -u.n[1])
    R.append([u.key, u.b, u.k, s['kind'], s['he'], s['en'], s['sign'], s['bg'], s['fg'], int(s['open']), round(x-C.OX, 2), round(u.z, 2), round(C.OY-y, 2), round(yaw, 4), round(u.W, 2), round(u.w, 2), round(u.d, 2), int(u.street), 'street' if u.street else u.edge])
for b, v in C.STALLS.items():
    for k, w in v.items():
        for q in w.split(): s = C.SHOPS[q]; R.append([q, b, k, s['kind'], s['he'], s['en'], s['sign'], s['bg'], s['fg'], 2])
f = os.path.join(HERE, '..', '..', 'game', 'data', 'center.js'); open(f, 'w', encoding='utf8').write('// The shops of Dizengoff Center, December 2026. Made by tools/landmarks/center_data.py, do not edit by hand.\n// key, building, floor (-1 0 1 2), kind of room, name he, en, what stands on the sign, board, letters, open (0 lit window, 1 yes, 2 stall in the open), middle of the front x h z from the origin of the place, yaw, width of the front, width and depth of the room, own door to the street, edge of the plan\nexport const ORIGIN = '+json.dumps([C.OX, C.OY, C.H0])+';\n// outlines of the houses [x, z]\nexport const OUT = '+json.dumps({b: [[round(x, 1), round(-y, 1)] for x, y in P] for b, P in (('A', C.A_OUT), ('B', C.B_OUT))}, separators=(',', ':'))+';\n// grilles that close the galleries: building, x h z in the world, yaw, width, 0 = whenever the house is shut, 1 = only when gate 5 is shut, too\nexport const GRILLES = '+json.dumps(grilles(), separators=(',', ':'))+';\nexport const SHOPS = [\n'+',\n'.join('  '+json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in R)+'\n];\n')
print(len(R), 'shops', os.path.getsize(f)//1024, 'kB')
# ------------------------------------------------------------------ the ground that stays open over floor -1 (game/js/world/ground.js cuts it out)
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import mapbox_earcut, numpy as np
def convex(P):
    """triangles of a polygon, joined to convex pieces as long as they stay convex"""
    R = [list(P.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in P.interiors]; V = [p[:2] for r in R for p in r]; I = mapbox_earcut.triangulate_float64(np.array(V), np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3)
    L = [orient(Polygon([V[i] for i in t]), 1.) for t in I]; L = [t for t in L if t.area > .01]; go = True
    while go:
        go = False
        for i in range(len(L)):
            for j in range(i+1, len(L)):
                if L[i].intersection(L[j]).length < .05: continue
                u = L[i].union(L[j])
                if u.geom_type == 'Polygon' and not u.interiors and u.convex_hull.area-u.area < 1e-4: L[i] = orient(u.convex_hull.simplify(1e-4), 1.); L.pop(j); go = True; break
            if go: break
    return L
O = []
for b in 'AB':
    P = C.PA if b == 'A' else C.PB; g = unary_union([C.public(b, -1).buffer(.45, join_style=2)]+[u.poly.buffer(.35, join_style=2) for u in U if u.b == b and u.k < 0]).buffer(.7, join_style=2).buffer(-.7, join_style=2).intersection(P.buffer(-.4)); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g
    g = Polygon(g.simplify(.25).exterior); L = convex(g); x0, y0, x1, y1 = g.bounds; f = lambda v: round(v, 2); print('cellar', b, round(g.area), 'm2', len(L), 'pieces', round(sum(q.area for q in L)-g.area, 2))
    O.append(dict(box=[f(x0), f(-y1), f(x1), f(-y0)], pieces=[dict(x0=f(q.bounds[0]), x1=f(q.bounds[2]), z0=f(-q.bounds[3]), z1=f(-q.bounds[1]), p=[f(v) for p in list(q.exterior.coords)[:-1] for v in (p[0], -p[1])]) for q in L]))
f_ = os.path.join(HERE, '..', '..', 'game', 'data', 'cellars.js'); open(f_, 'w', encoding='utf8').write('// Where the ground is open because one can walk into the cellar under it, in world metres [x, z]: convex pieces, corners all in the same turn. Made by tools/landmarks/center_data.py; js/world/ground.js cuts them out.\nexport const CELLARS = [\n'+',\n'.join(json.dumps(o, separators=(',', ':')) for o in O)+'\n];\n')
print('street over the passages', [round(C.st(*p), 2) for p in (C.NBA, (-1054, 310.5), C.NBB, C.SBA, (-1006.8, 252), C.SBB)])
