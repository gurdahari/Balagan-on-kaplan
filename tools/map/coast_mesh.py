"""Ground mesh of the strip along the sea (region 1), used by build_city.py: every zone of coast.py lies at its own heights, so neighbours can meet at a wall or a flight of steps.
A height in the pack is relative to T(x, y) of the game (raster of 32 m plus blocks of 9 x 9 corrections every 4 m). Where a cell has such a block the ground is cut finer: 16, 8 or 4 m, as fine as the
slope needs, always along the falling diagonal; elsewhere as in the centre."""
import math, numpy as np, shapely
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
from shapely import STRtree
import coast, terrain
from geo import cut
CELL, N, F, X0, Y0 = coast.CELL, coast.N, coast.F, coast.X0, coast.Y0; polys, lines = coast.polys, coast.lines; T = terrain.T; H0 = coast.H0; TS = 128.
LIFT = .14                                                   # everything but asphalt lies so much over T
class Mesh:
    def __init__(s, add, tri, walls, under): s.add, s.tri, s.walls, s.SH, s.memo, s.tk = add, tri, walls, coast.Shore(), {}, {}; s.under = [(r, coast.low_level(r, T)) for r in under]; s.G = terrain.grid(); s.gaps = []
    def T(s, x, y):
        k = (round(x, 3), round(y, 3)); v = s.tk.get(k)
        if v is None: v = s.tk[k] = T(x, y)
        return v
    # -------------------------------------------------------------- surfaces
    def raster(s, zone):
        """height raster of a zone in game levels; 0..4 = the seat steps"""
        if zone not in s.memo:
            if isinstance(zone, int): a, b = s.SH.z['sand'], s.SH.z['land']; z = a+(b-a)*(zone+1)/(coast.STEPS+1)
            else: z = s.SH.z[zone]
            s.memo[zone] = z
        return s.memo[zone]
    def at(s, zone, x, y):
        if zone == 'low': return s.lowz(x, y)
        g = s.raster(zone); u = min(max((x-X0)/F, 0), g.shape[1]-1.001); v = min(max((y-Y0)/F, 0), g.shape[0]-1.001); i, j = int(u), int(v); u -= i; v -= j; a, b, c, d = g[j, i], g[j, i+1], g[j+1, i], g[j+1, i+1]; return float(a+u*(b-a)+v*(c-a) if u+v < 1 else d+(1-u)*(c-d)+(1-v)*(b-d))
    def pools(s, g):
        """swimming pools and fountains: level water .3 m under the lowest point of the edge, pools of one bath alike"""
        z = s.SH.z['land'].copy(); P = polys(g, 1.)
        for q in polys(unary_union([p.buffer(25) for p in P])):
            L = [p for p in P if p.intersects(q)]; h = min(s.at('land', x, y) for p in L for x, y in p.exterior.coords)-.3; x0, y0, x1, y1 = unary_union(L).bounds; z[int((y0-8-Y0)//F):int((y1+8-Y0)//F)+1, int((x0-8-X0)//F):int((x1+8-X0)//F)+1] = h
        s.memo['pool'] = z
    def off(s, Z, order):
        """two shapes: where T of the game (one height per place, every 4 m) is more than .35 m off the ground that one sees, beside walls; and slopes too steep to walk"""
        import cv2; from PIL import Image, ImageDraw
        import region
        x0, y0, x1, y1 = region.OWN; w, h = int(x1-x0), int(y1-y0); gx, gy = np.meshgrid(x0+.5+np.arange(w), y1-.5-np.arange(h)); lev = coast.tri(s.raster('land'), gx, gy, c=F); land = lev.copy(); walk = np.ones((h, w), bool)
        for k in order[::-1]:
            if k == 'low': continue
            im = Image.new('1', (w, h)); d = ImageDraw.Draw(im)
            for p in polys(Z[k], .05):
                d.polygon([(x-x0, y1-y) for x, y in p.exterior.coords], fill=1)
                for r in p.interiors: d.polygon([(x-x0, y1-y) for x, y in r.coords], fill=0)
            m = np.asarray(im); lev[m] = coast.tri(s.raster(k), gx[m], gy[m], c=F); walk[m] = k not in ('sea', 'basin', 'pool')
        t = coast.tri(s.SH.T, gx, gy, c=F); a, b = np.gradient(land); steep = np.hypot(a, b) > .5
        def shape(m):
            C, H = cv2.findContours(cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); return unary_union([Polygon([(x0+.5+q[0][0], y1-.5-q[0][1]) for q in c]).buffer(.5).simplify(.4) for c in C if len(c) > 3])
        o, u = shape((np.abs(t-lev) > .35) & walk), shape(steep & walk); print('ground where T is off', round(o.area), 'm2, too steep to walk', round(u.area), 'm2'); return o, u
    def fine(s, X, Y): i, j = int(round((X-X0)/CELL)), int(round((Y-Y0)/CELL)); return 0 <= j < s.SH.tx.shape[0] and 0 <= i < s.SH.tx.shape[1] and s.SH.tx[j, i] > 0
    def leaves(s, zone, X, Y, tol):
        """[x, y, size, plane] of a cell: as coarse as the raster of the zone allows"""
        k = (zone, X, Y, tol)
        if k in s.memo: return s.memo[k]
        i, j = int(round((X-X0)/F)), int(round((Y-Y0)/F)); B = s.raster(zone)[j:j+N+1, i:i+N+1].astype(float); out = []
        def rec(b, x, y, z):
            n = b.shape[0]-1; a, p, q, d = b[0, 0], b[0, -1], b[-1, 0], b[-1, -1]; u = np.arange(n+1)/n; U, V = np.meshgrid(u, u)
            if n == 1 or np.abs(np.where(U+V <= 1, a+U*(p-a)+V*(q-a), d+(1-U)*(q-d)+(1-V)*(p-d))-b).max() <= tol: out.append((x, y, z, abs(a+d-p-q) < .012)); return
            h = n//2
            for v in (0, 1):
                for w in (0, 1): rec(b[v*h:v*h+h+1, w*h:w*h+h+1], x+w*z/2, y+v*z/2, z/2)
        rec(B, X, Y, CELL); s.memo[k] = out; return out
    def knots(s, zone, X, Y, tol):
        """corners of all pieces in this cell and its neighbours, in steps of F: where a finer piece meets the edge of a coarser one the edge needs the same points, else one looks through a gap"""
        k = ('knots', zone, X, Y, tol)
        if k not in s.memo: s.memo[k] = {(round((x+a)/F), round((y+b)/F)) for dx, dy in ((0, 0), (CELL, 0), (-CELL, 0), (0, CELL), (0, -CELL)) if s.fine(X+dx, Y+dy) for x, y, z, _ in s.leaves(zone, X+dx, Y+dy, tol) for a in (0, z) for b in (0, z)}
        return s.memo[k]
    def knotted(s, p, x, y, z, K):
        """the piece p of the square x, y, z with these points on its edges, 2 mm outside so that they survive the triangulation"""
        def ring(c):
            out = []
            for (ax, ay), (bx, by) in zip(c[:-1], c[1:]):
                out.append((ax, ay))
                for i, e, o in ((0, x, -1), (0, x+z, 1), (1, y, -1), (1, y+z, 1)):
                    a, b = ((ax, ay), (bx, by))
                    if abs(a[i]-e) > 1e-6 or abs(b[i]-e) > 1e-6: continue
                    u, w = a[1-i], b[1-i]; L = [q*F for q in range(math.ceil(min(u, w)/F), math.floor(max(u, w)/F)+1) if min(u, w)+.01 < q*F < max(u, w)-.01 and ((round(e/F), q) if i == 0 else (q, round(e/F))) in K]
                    out += [(e+o*.002, v) if i == 0 else (v, e+o*.002) for v in (L if w > u else L[::-1])]; break
            return out
        return Polygon(ring(list(p.exterior.coords)), [ring(list(r.coords)) for r in p.interiors])
    def flat(s, X, Y):
        i, j = int(round((X-X0)/CELL)), int(round((Y-Y0)/CELL)); g = s.G
        return not (0 <= i < g.shape[1]-1 and 0 <= j < g.shape[0]-1) or abs(g[j, i]+g[j+1, i+1]-g[j, i+1]-g[j+1, i]) < .03
    def cells(s, g):
        """a shape cut into the tiles of 128 m and the cells of 32 m: ((i, j), X, Y, piece)"""
        for p in polys(g, .02):
            x0, y0, x1, y1 = p.bounds
            for i in range(int(math.floor(x0/TS)), int(math.floor(x1/TS))+1):
                for j in range(int(math.floor(y0/TS)), int(math.floor(y1/TS))+1):
                    q = p if x0 >= i*TS and x1 <= (i+1)*TS and y0 >= j*TS and y1 <= (j+1)*TS else cut(p, i*TS, j*TS, (i+1)*TS, (j+1)*TS)
                    if q.is_empty: continue
                    a0, b0, a1, b1 = q.bounds
                    for X in np.arange(math.floor(a0/CELL)*CELL, a1, CELL):
                        for Y in np.arange(math.floor(b0/CELL)*CELL, b1, CELL):
                            c = q if a0 >= X and a1 <= X+CELL and b0 >= Y and b1 <= Y+CELL else cut(q, X, Y, X+CELL, Y+CELL)
                            if not c.is_empty: yield (i, j), X, Y, c
    def lay(s, g, layer, zone='land', lift=LIFT, tol=.03):
        for key, X, Y, c in s.cells(g):
            fine = s.fine(X, Y) or zone == 'pool'; L = s.leaves(zone, X, Y, tol) if fine else [(X, Y, CELL, s.flat(X, Y))]; edge = [] if zone == 'pool' or not fine else [(i, e) for i, e, dx, dy in ((0, X, -CELL, 0), (0, X+CELL, CELL, 0), (1, Y, 0, -CELL), (1, Y+CELL, 0, CELL)) if not s.fine(X+dx, Y+dy)]       # beside a cell without corrections the ground lies on T
            hf = (lambda x, y: lift if any(abs((x, y)[i]-e) < .01 for i, e in edge) else round(s.at(zone, x, y)-s.T(x, y), 3)+lift) if fine else (lambda x, y: lift); K = s.knots(zone, X, Y, tol) if fine and zone != 'pool' else ()
            for x, y, z, plane in L:
                q = c if len(L) == 1 else cut(c, x, y, x+z, y+z)
                if q.is_empty: continue
                for d in [q] if plane else [q.intersection(Polygon([(x, y), (x+z, y), (x, y+z)])), q.intersection(Polygon([(x+z, y+z), (x, y+z), (x+z, y)]))]:
                    for t in polys(d, .002):
                        k = K and z > F; v, ix = s.tri(s.knotted(t, x, y, z, K) if k else t); h = [hf(a, b) for a, b in v]
                        if k and len(ix):                      # upright slivers on an edge that close no gap: out
                            v3 = np.asarray(v)[ix]; on = np.zeros(len(ix), bool)
                            for a, e in ((0, x), (0, x+z), (1, y), (1, y+z)): on |= (np.abs(v3[:, :, a]-e) < .004).all(1)
                            if on.any(): P = np.column_stack([v, [q+s.T(a, b) for q, (a, b) in zip(h, v)]])[ix]; c = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); ix = ix[~on | (np.hypot(c[:, 0], c[:, 1]) > .012*np.ptp(v3, axis=1).max(1))]
                        if len(ix): s.add(key, v, h, ix, layer)
    def bottom(s, g, layer=37):
        """closes hairline gaps: .22 m under the ground, in cells with fine heights a plate every 16 m below the lowest point"""
        t = s.memo.setdefault('tf', None)
        for key, X, Y, c in s.cells(g):
            if not s.fine(X, Y):
                for d in [c] if s.flat(X, Y) else [c.intersection(Polygon([(X, Y), (X+CELL, Y), (X, Y+CELL)])), c.intersection(Polygon([(X+CELL, Y+CELL), (X, Y+CELL), (X+CELL, Y)]))]:
                    for p in polys(d, .004):
                        v, ix = s.tri(p)
                        if len(ix): s.add(key, v, [-.22]*len(v), ix, layer)
                continue
            for x in (X, X+16):
                for y in (Y, Y+16):
                    q = cut(c, x, y, x+16, y+16)
                    if q.is_empty: continue
                    h = min(s.T(x+a, y+b) for a in (0, 4, 8, 12, 16) for b in (0, 4, 8, 12, 16))-.3
                    for p in polys(q, .004):
                        v, ix = s.tri(p)
                        if len(ix): s.add(key, v, [h-s.T(a, b) for a, b in v], ix, layer)
    def crease(s, pts):
        """points of a line where it crosses the triangles of T: every 4 m in cells with fine heights"""
        out = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            m = lambda t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t); C = F if any(s.fine(math.floor(x/CELL)*CELL, math.floor(y/CELL)*CELL) for x, y in (m(0), m(.25), m(.5), m(.75), m(1))) else CELL; ts = []
            for f0, f1 in ((a[0], b[0]), (a[1], b[1]), (a[0]+a[1], b[0]+b[1])):
                if abs(f1-f0) < 1e-6: continue
                lo, hi = min(f0, f1), max(f0, f1); k = math.floor(lo/C)+1
                while k*C < hi: ts.append((k*C-f0)/(f1-f0)); k += 1
            last = 0.
            for t in sorted(ts):
                if .002 < t < .998 and t-last > .001: out.append(tuple(a[n]+(b[n]-a[n])*t for n in range(len(a)))); last = t
            out.append(b)
        return out
    # -------------------------------------------------------------- walls
    def wall(s, x0, y0, x1, y1, lo, hi, kind, deep=.06, tol=.03):
        """upright piece between two heights given as functions of the place (game levels); divided where they are not straight"""
        L = math.hypot(x1-x0, y1-y0)
        if L < .05: return
        a, b = (lo(x0, y0), hi(x0, y0)), (lo(x1, y1), hi(x1, y1))
        if L > 1.5:
            for t in (.25, .5, .75):
                x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; c = lo(x, y), hi(x, y)
                if any(abs(c[k]-a[k]-(b[k]-a[k])*t) > tol for k in (0, 1)): x, y = (x0+x1)/2, (y0+y1)/2; s.wall(x0, y0, x, y, lo, hi, kind, deep, tol); s.wall(x, y, x1, y1, lo, hi, kind, deep, tol); return
        if max(a[1]-a[0], b[1]-b[0]) < .02: return
        t0, t1 = s.T(x0, y0), s.T(x1, y1); s.walls.append((x0, y0, x1, y1, a[0]-deep-t0, max(a)-t0, b[0]-deep-t1, max(b)-t1, kind))
    def edges(s, Z, order, rail, skip=None):
        """walls where two zones meet at different heights. Z = {zone: shape}; what lies in none of them is land. order = zones, the first ones win where shapes overlap; rail(high, low, drop) -> put a parapet on the edge?"""
        P, own = [], []
        for k in order:
            for p in polys(Z[k], .05): P.append(p); own.append(k)
        tree = STRtree(P); rank = {k: i for i, k in enumerate(order)}; tot = {}
        def zone(x, y):
            q = tree.query(Point(x, y), predicate='intersects'); return min((own[i] for i in q), key=rank.get) if len(q) else 'land'
        for k in order:
            for p in polys(Z[k], .05):
                for nr, ring in enumerate([p.exterior, *p.interiors]):
                    c = list(ring.simplify(.03).coords); sg = 1 if shapely.is_ccw(shapely.LinearRing(c)) == (nr == 0) else -1
                    for (x0, y0), (x1, y1) in zip(c[:-1], c[1:]):
                        L = math.hypot(x1-x0, y1-y0)
                        if L < .05: continue
                        nx, ny = (y1-y0)/L*sg, -(x1-x0)/L*sg; n = max(1, int(math.ceil(L/6))); run = []        # outward
                        for i in range(n):
                            m = (i+.5)/n; x, y = x0+(x1-x0)*m, y0+(y1-y0)*m; o = zone(x+nx*.12, y+ny*.12)
                            if o == k: o = zone(x+nx*.4, y+ny*.4)
                            ok = o != k and (o == 'land' or rank[o] > rank[k]) and zone(x-nx*.12, y-ny*.12) == k and not (skip and skip(k, o, x, y)); ok = o if ok else None
                            if run and run[-1][2] == ok: run[-1][1] = i+1
                            else: run.append([i, i+1, ok])
                        for i, j, o in run:
                            if o is None or not s.inside(x0+(x1-x0)*(i+j)/2/n, y0+(y1-y0)*(i+j)/2/n): continue
                            q = [(x0+(x1-x0)*t/n, y0+(y1-y0)*t/n) for t in (i, j)]; A = lambda x, y: s.at(k, x, y)+LIFT; B = lambda x, y: s.at(o, x, y)+LIFT; d = [A(*e)-B(*e) for e in q]+[A((q[0][0]+q[1][0])/2, (q[0][1]+q[1][1])/2)-B((q[0][0]+q[1][0])/2, (q[0][1]+q[1][1])/2)]
                            if max(map(abs, d)) < .025: continue                     # also a low edge needs its face: one would look through under it
                            up = sum(d) > 0; hi, lo, a, b = (A, B, k, o) if up else (B, A, o, k); drop = max(map(abs, d)); s.wall(*q[0], *q[1], lo, lambda x, y: max(lo(x, y), hi(x, y)), 0); tot[(a, b)] = tot.get((a, b), 0)+math.dist(*q)
                            h = rail(a, b, drop)
                            if h: e = -.13 if up else .13; r = [(x+nx*e, y+ny*e) for x, y in q]; s.wall(*r[0], *r[1], lambda x, y: hi(x, y)-.06, lambda x, y: hi(x, y)+h, 2, 0.)
        print('edges between zones, metres', {'%s over %s' % k: round(v) for k, v in sorted(tot.items(), key=lambda t: -t[1]) if v > 8}); return tot
    def inside(s, x, y): return True
    def open(s, a, b, x, y): return 'deck' in (a, b) and any(math.hypot(x-q[0], y-q[1]) < 2.6 for q in s.gaps)
    def flights(s, L, slab):
        """stairs from the promenade up to the deck beside its western edge: [x, y below, x, y above, width]"""
        for x0, y0, x1, y1, w in L:
            u = math.hypot(x1-x0, y1-y0); a, b = (x0, y0, s.at('land', x0, y0)+LIFT), (x1, y1, coast.ATARIM-H0+LIFT); n = s.flight(a, b, w, slab); e = ((x1-x0)/u, (y1-y0)/u); m = e[1], -e[0]; q = [(x1+e[0]*p+m[0]*o, y1+e[1]*p+m[1]*o) for p, o in ((0, -w/2), (3.2, -w/2), (3.2, w/2+1.2), (0, w/2+1.2))]
            for key, X, Y, c in s.cells(Polygon(q).difference(s.SH.Z['deck'])):           # landing between the stairs and the deck
                for t in polys(c, .001):
                    v, ix = s.tri(t)
                    if len(ix): s.add(key, v, [b[2]-s.T(*k) for k in v], ix, slab)
            for i, j in ((0, 1), (1, 2)): s.wall(*q[i], *q[j], lambda x, y: s.at('land', x, y), lambda x, y: b[2], 0); s.wall(*q[i], *q[j], lambda x, y: b[2]-.06, lambda x, y: b[2]+1.05, 2, 0.)
            s.gaps.append((x1+e[0]*1.6+m[0]*w/2, y1+e[1]*1.6+m[1]*w/2)); print('stairs to the deck', n, 'steps from', round(a[2]+H0, 1), 'to', round(b[2]+H0, 1), 'm')
    # -------------------------------------------------------------- the street under the deck of Kikar Atarim
    def lowz(s, x, y):
        p = Point(x, y); r, z = min(s.under, key=lambda q: q[0]['g'].distance(p)); return z(r['g'].project(p))
    def lower(s, cut_, cov, road, slab, dark):
        """asphalt of the lower street on its own level, walls beside it, ceiling under the deck. cut_ = open ramp, cov = under the deck"""
        A = unary_union([cut_, cov]).buffer(.02)
        for key, X, Y, c in s.cells(A):
            for y in np.arange(Y, Y+CELL, 4):
                for t in polys(cut(c, X, y, X+CELL, y+4), .004):
                    v, ix = s.tri(t)
                    if len(ix): s.add(key, v, [s.lowz(a, b)-s.T(a, b) for a, b in v], ix, road)
        top = coast.ATARIM-H0-1.2
        for key, X, Y, c in s.cells(cov):
            for t in polys(c, .004):
                v, ix = s.tri(t)
                if len(ix): s.add(key, v, [top-s.T(a, b) for a, b in v], ix[:, ::-1], dark)
        ends = unary_union([Point(r['g'].coords[k]).buffer(5.5) for r, z in s.under for k in (0, -1)]); low = lambda x, y: s.lowz(x, y)
        for p in polys(A):
            for ring in [p.exterior, *p.interiors]:
                c = list(ring.coords)
                for a, b in zip(c[:-1], c[1:]):
                    n = max(1, int(math.ceil(math.dist(a, b)/4)))
                    for i in range(n):
                        q = [(a[0]+(b[0]-a[0])*t/n, a[1]+(b[1]-a[1])*t/n) for t in (i, i+1)]; m = Point((q[0][0]+q[1][0])/2, (q[0][1]+q[1][1])/2)
                        if ends.contains(m): continue
                        if cov.distance(m) < .06 and cut_.distance(m) > .3: s.wall(*q[0], *q[1], low, lambda x, y: top+.02, 3); continue
                        land = lambda x, y: s.at('land', x, y)+LIFT; d = land(m.x, m.y)-low(m.x, m.y)
                        if d < .1: continue
                        s.wall(*q[0], *q[1], low, lambda x, y: max(low(x, y), land(x, y)), 0)
                        if d > .45: s.wall(*q[0], *q[1], lambda x, y: max(low(x, y), land(x, y))-.06, lambda x, y: max(low(x, y), land(x, y))+.95, 2, 0.)
        for l in lines(cut_.boundary.intersection(cov.buffer(.12))):                           # front of the deck over the mouth of the lower street
            c = list(l.coords)
            for a, b in zip(c[:-1], c[1:]): s.wall(*a, *b, lambda x, y: top, lambda x, y: coast.ATARIM-H0+LIFT, 1); s.wall(*a, *b, lambda x, y: coast.ATARIM-H0+LIFT-.06, lambda x, y: coast.ATARIM-H0+LIFT+1.05, 2, 0.)
    def flight(s, a, b, wide, slab):
        """stairs from a (below) to b (above): (x, y, level) both; treads and risers"""
        (x0, y0, z0), (x1, y1, z1) = a, b; L = math.hypot(x1-x0, y1-y0); n = max(1, int(round((z1-z0)/.165))); ux, uy = (x1-x0)/L, (y1-y0)/L; nx, ny = -uy*wide/2, ux*wide/2; P = lambda t, o: (x0+ux*L*t+nx*o, y0+uy*L*t+ny*o)
        for i in range(n):
            z = z0+(z1-z0)*(i+1)/n; q = [P(i/n, -1), P((i+1)/n, -1), P((i+1)/n, 1), P(i/n, 1)]; g = Polygon(q)
            for key, X, Y, c in s.cells(g):
                for t in polys(c, .0005):
                    v, ix = s.tri(t)
                    if len(ix): s.add(key, v, [z-s.T(*e) for e in v], ix, slab)
            s.wall(*q[0], *q[3], lambda x, y: z-(z1-z0)/n, lambda x, y: z, 0, 0.)
        for o in (-1, 1): p, q = P(0, o), P(1, o); up = lambda x, y: z0+(z1-z0)*((x-x0)*ux+(y-y0)*uy)/L; s.wall(*p, *q, lambda x, y: min(up(x, y)-.3, s.T(x, y)), lambda x, y: up(x, y)+1., 2, 0.)
        return n
