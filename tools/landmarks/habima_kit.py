"""kit.py - geometry kit for hand-modelled places (file format: docs/LANDMARKS.md). Deterministic, plain Python + numpy + shapely + earcut.

COORDINATES  Everything is modelled in map metres: x east, y north, z up; z 0 = `h0` of the model (game height). save() converts to the game's axes.
             Angles are radians, counter-clockwise from east. Rings are counter-clockwise; walking along a -> b the OUTSIDE is on the RIGHT.
MODEL        m = Model('azrieli', ox, oy, h0, replaces=['az_round'])
             with m.at(x, y, z, ang): ...        everything inside is built in that local frame (nestable): x along, y to the left / into the room, z up
GROUPS       g = m.group('shell', far=900)       geometry goes to groups; a group becomes one part per material kind
             gi = m.group('mall', indoor=1.1, far=160)      rooms: no sun, light is baked into the vertex colours by bake.py
MATERIALS    world(14)  world(8, (210,205,198))  plain(2, (190,192,196))  glass((190,215,220))  glow((255,240,215))  facade(33)      mat.k(.6) = darker copy
             colours are linear; srgb('#d8c8a0') converts from what you see on a screen
             ready made: MARBLE CONCRETE PLASTER STEEL CHROME WHITE BLACK GLASS LED WARM RUBBER WOODRAIL ... (see below)
SHAPES       g.quad(mat,a,b,c,d) g.tri g.poly(mat,pts) g.box(mat,x,y,z,w,d,h,ang) g.beam(mat,p,q,w,h) g.tube(mat,p,q,r) g.pipe(mat,path,r) g.cyl(mat,x,y,z,r,h)
             g.lathe(mat,x,y,[(r,z)..]) g.ball(mat,x,y,z,r)      g.flat(mat,polygon,z,up,cell) floors and ceilings with holes
             g.prism(mat,polygon,z0,z1,top=mat,bottom=mat) extrusion      g.sweep(mat,path,[(out,z)..],closed) profile along a plan path (cornices, parapets, kerbs, curved walls)
             cell=1.5 cuts big faces into cells so that baked light has vertices to live on (rooms only)
ARCHITECTURE g.wall(mat,a,b,z0,z1,t,holes=[(u0,u1,z0,z1)],inner=mat,reveal=mat)   wall with openings
             g.glazing(a,b,z0,z1,nu,nv) curtain wall with mullions      g.doors(a,b,z,h) glass double doors      g.facade(tile,a,b,z0,z1,u0,v0,bay,floor)
             g.railing(path,z,style) 'glass' 'bars' 'mesh' 'tube'       g.column(x,y,z0,z1,r)
             g.stairs(x,y,z0,ang,w,n,rise,run) g.ramp(p,q,w) g.escalator(p,q,w,up) g.lift(x,y,ang,levels) all with collision and spots
             furniture: bench table chair planter bin atm shelf rail_of_clothes mannequin counter till ... in shops.py, whole shop rooms: shops.unit(...)
COLLISION    solid=True on box / flat / prism / wall; by hand: m.cbox(x,y,z,w,d,h,ang) (a box collider) m.cquad(a,b,c,d) m.cflat(polygon,z) m.cprism(polygon,z0,z1)
DATA         m.spot('keeper',x,y,z,ang,shop='cafe')  ang = direction the person looks      m.sign(shop,x,y,z,ang,w,h,bg,fg)  ang = direction the board looks
             a = m.node(x,y,z); m.link(a,b); m.path([(x,y,z)..])      m.zone('mall',box,indoor,sound)
FINISH       bake.light(m, ...) for rooms;  m.save('game/assets/landmarks/azrieli.pack.json')  prints triangles per part and warns about what the format cannot hold
EXAMPLE      m = Model('hut', 0, 0, 5.); g = m.group('hut'); g.prism(CONCRETE, rect(0,0,6,4), 0, 3, top=ROOF, solid=True); m.save('hut.pack.json')
"""
import os, sys, math, json, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), os.path.join(HERE, '..', 'map')):
    if _p not in sys.path: sys.path.insert(0, _p)
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox
from shapely.ops import unary_union
import mapbox_earcut as earcut
from pack import write_pack
OUT = os.path.join(HERE, '..', '..', 'game', 'assets', 'landmarks')
pi, sin, cos, hypot, rad = math.pi, math.sin, math.cos, math.hypot, math.radians

# ------------------------------------------------------------------ materials
class Mat:
    __slots__ = ('kind', 'l', 'c')
    def __init__(s, kind, l=0, c=(255, 255, 255)): s.kind, s.l, s.c = kind, l, tuple(int(max(0, min(255, round(v)))) for v in c)
    def k(s, f): return Mat(s.kind, s.l, tuple(v*f for v in s.c))
    def tint(s, *c): return Mat(s.kind, s.l, c if len(c) == 3 else c[0])
def srgb(r, g=None, b=None):
    """a colour as you see it on a screen ('#e0d8c8' or r, g, b) -> the linear vertex colour the game multiplies with"""
    if isinstance(r, str): h = r.lstrip('#'); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return tuple(255*((v/255+.055)/1.055)**2.4 if v > 10 else 255*v/255/12.92 for v in (r, g, b))
def world(l, c=(255, 255, 255)): return Mat('world', l, c)
def plain(l, c): return Mat('plain', l, c)
def glass(c=(196, 218, 222)): return Mat('glass', 0, c)
def glow(c=(255, 240, 214)): return Mat('glow', 0, c)
def facade(tile, c=(255, 255, 255)): return Mat('facade', tile, c)
ASPHALT, PAVERS, HERRING, LIMESTONE, GRAVEL, GRASS, SOIL, CONCRETE, PLASTER = [world(i) for i in (0, 2, 3, 4, 5, 6, 7, 8, 9)]
ROOF, TILES, DECK, TERRAZZO, MARBLE, PARQUET, CARPET, CEILING, STONE = [world(i) for i in (10, 11, 12, 13, 14, 15, 16, 17, 18)]
METAL, HEDGE, BARK, CANVAS, PATTERN, RUBBERFLOOR, BRUSHED, BLACKSTONE, BRICK, CERAMIC, VENEER, CARDBOARD = [world(i) for i in (20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31)]
STEEL = plain(2, (188, 191, 196)); DARKSTEEL = plain(2, (62, 64, 68)); CHROME = plain(3, (222, 224, 228)); WHITE = plain(1, (238, 238, 235)); OFFWHITE = plain(0, (226, 224, 218))
BLACK = plain(1, (24, 25, 27)); RUBBER = plain(0, (22, 22, 24)); GREY = plain(1, (120, 122, 125)); WOODRAIL = plain(1, (176, 122, 70)); GLASS = glass(); LED = glow((255, 246, 230)); WARM = glow((255, 206, 138)); COOL = glow((214, 232, 255))

# ------------------------------------------------------------------ plan helpers
def rect(x, y, w, d, ang=0.):
    """rectangle centred at x, y"""
    c, s = cos(ang), sin(ang); return Polygon([(x+a*w/2*c-b*d/2*s, y+a*w/2*s+b*d/2*c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def circle(x, y, r, n=32, a0=0.): return Polygon([(x+r*cos(a0+2*pi*i/n), y+r*sin(a0+2*pi*i/n)) for i in range(n)])
def arc(x, y, r, a0, a1, n): return [(x+r*cos(a0+(a1-a0)*i/n), y+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def polys(g, mina=1e-3):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > mina else []
    return [p for q in getattr(g, 'geoms', []) for p in polys(q, mina)]
def ring(p):
    """counter-clockwise points of a polygon's outline without the repeated last one"""
    c = list(shapely.geometry.polygon.orient(p, 1.).exterior.coords)[:-1]; return [(q[0], q[1]) for q in c]
def lerp(a, b, t): return tuple(u+(v-u)*t for u, v in zip(a, b))
def cuts(a, b, step): n = max(1, int(math.ceil((b-a)/step-1e-6))) if step else 1; return [a+(b-a)*i/n for i in range(n+1)]
def triangulate(p):
    p = shapely.geometry.polygon.orient(p, 1.); R = [np.array(p.exterior.coords)[:-1, :2]]+[np.array(h.coords)[:-1, :2] for h in p.interiors]; v = np.concatenate(R)
    t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); t = t.astype(np.int64); f = ar < 0; t[f] = t[f][:, ::-1]; return v, t[np.abs(ar) > 1e-5]

class Part:
    def __init__(s): s.P, s.N, s.C, s.L, s.F, s.I = [], [], [], [], [], []

class Group:
    def __init__(s, m, name, **o): s.m, s.name, s.o, s.parts, s.cell = m, name, o, {}, o.pop('cell', None)
    def part(s, kind):
        p = s.parts.get(kind)
        if p is None: p = s.parts[kind] = Part()
        return p
    # ---------------------------------------------------------- lowest level
    def mesh(s, mat, V, N, T, F=None, C=None):
        """vertices, normals (one per vertex or a single one), triangles; F = facade coordinates; C = colour per vertex"""
        q = s.part(mat.kind); o = len(q.P); fx, fy, fz, c, n = s.m.fr
        q.P += [(fx+x*c-y*n, fy+x*n+y*c, fz+z) for x, y, z in V]
        q.N += [(a*c-b*n, a*n+b*c, k) for a, b, k in N] if isinstance(N, list) else [(N[0]*c-N[1]*n, N[0]*n+N[1]*c, N[2])]*len(V)
        q.C += C if C else [mat.c]*len(V); q.L += [mat.l]*len(V); q.I += [(a+o, b+o, d+o) for a, b, d in T]
        if mat.kind == 'facade': q.F += F if F else [(0., 0.)]*len(V)
        return o
    def quad(s, mat, a, b, c, d, n=None, cell=None, F=None, two=False):
        """a b c d counter-clockwise seen from the front"""
        u = (b[0]-a[0], b[1]-a[1], b[2]-a[2]); v = (d[0]-a[0], d[1]-a[1], d[2]-a[2])
        if n is None:
            w = (c[0]-a[0], c[1]-a[1], c[2]-a[2]); e = (d[0]-b[0], d[1]-b[1], d[2]-b[2]); n = (w[1]*e[2]-w[2]*e[1], w[2]*e[0]-w[0]*e[2], w[0]*e[1]-w[1]*e[0]); k = math.sqrt(n[0]**2+n[1]**2+n[2]**2)
            if k < 1e-9: return
            n = (n[0]/k, n[1]/k, n[2]/k)
        if cell:
            nu = max(1, round(math.sqrt(u[0]**2+u[1]**2+u[2]**2)/cell)); nv = max(1, round(math.sqrt(v[0]**2+v[1]**2+v[2]**2)/cell))
            if nu*nv > 1:
                V = [lerp(lerp(a, b, i/nu), lerp(d, c, i/nu), j/nv) for j in range(nv+1) for i in range(nu+1)]; w = nu+1
                return s.mesh(mat, V, n, [t for j in range(nv) for i in range(nu) for t in ((j*w+i, j*w+i+1, j*w+w+i+1), (j*w+i, j*w+w+i+1, j*w+w+i))], F)
        s.mesh(mat, (a, b, c, d), n, ((0, 1, 2), (0, 2, 3)), F)
        if two and mat.kind == 'glow': s.quad(mat, d, c, b, a)
    def tri(s, mat, a, b, c, n=None):
        if n is None:
            u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]; n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); k = math.sqrt(sum(x*x for x in n)) or 1.; n = tuple(x/k for x in n)
        s.mesh(mat, (a, b, c), n, ((0, 1, 2),))
    def poly(s, mat, pts, n=None):
        """flat convex polygon in space"""
        a = [0., 0., 0.]; k = len(pts)
        if n is None:
            for i in range(k): u, v = pts[i], pts[(i+1) % k]; a[0] += (u[1]-v[1])*(u[2]+v[2]); a[1] += (u[2]-v[2])*(u[0]+v[0]); a[2] += (u[0]-v[0])*(u[1]+v[1])
            q = math.sqrt(sum(x*x for x in a)) or 1.; n = tuple(x/q for x in a)
        s.mesh(mat, pts, n, [(0, i, i+1) for i in range(1, k-1)])
    # ---------------------------------------------------------- solids
    def box(s, mat, x, y, z, w, d, h, ang=0., faces='nsewtb', solid=False, top=None, cell=None):
        """bottom centre x, y, z; w along x, d along y; faces: n(+y) s(-y) e(+x) w(-x) t b"""
        c, n = cos(ang), sin(ang); W, D = w/2, d/2; P = lambda a, b, e: (x+a*c-b*n, y+a*n+b*c, z+e)
        A = [P(-W, -D, 0), P(W, -D, 0), P(W, D, 0), P(-W, D, 0), P(-W, -D, h), P(W, -D, h), P(W, D, h), P(-W, D, h)]
        for f, (i, j, k, l), nn in (('s', (0, 1, 5, 4), (n, -c, 0)), ('e', (1, 2, 6, 5), (c, n, 0)), ('n', (2, 3, 7, 6), (-n, c, 0)), ('w', (3, 0, 4, 7), (-c, -n, 0)), ('t', (4, 5, 6, 7), (0, 0, 1)), ('b', (3, 2, 1, 0), (0, 0, -1))):
            if f in faces: s.quad(top if top and f == 't' else mat, A[i], A[j], A[k], A[l], nn, cell)
        if solid: s.m.cbox(x, y, z, w, d, h, ang)
    def bevel(s, mat, x, y, z, w, d, h, r=.03, ang=0., solid=False, bottom=False):
        """box with chamfered top and vertical edges: for things seen close by"""
        c, n = cos(ang), sin(ang); W, D = w/2, d/2; O = [(-W+r, -D), (W-r, -D), (W, -D+r), (W, D-r), (W-r, D), (-W+r, D), (-W, D-r), (-W, -D+r)]; I = [(a*(W-r)/W if abs(a) > W-r-1e-9 else a, b*(D-r)/D if abs(b) > D-r-1e-9 else b) for a, b in O]
        P = lambda q, e: (x+q[0]*c-q[1]*n, y+q[0]*n+q[1]*c, z+e)
        for i in range(8): j = (i+1) % 8; s.quad(mat, P(O[i], 0), P(O[j], 0), P(O[j], h-r), P(O[i], h-r)); s.quad(mat, P(O[i], h-r), P(O[j], h-r), P(I[j], h), P(I[i], h))
        s.poly(mat, [P(q, h) for q in I], (0, 0, 1))
        if bottom: s.poly(mat, [P(q, 0) for q in O[::-1]], (0, 0, -1))
        if solid: s.m.cbox(x, y, z, w, d, h, ang)
    def beam(s, mat, p, q, w, h, caps=True, up=(0, 0, 1)):
        """box section w wide, h high along the line p -> q (p, q = middle of the section)"""
        t = [q[i]-p[i] for i in range(3)]; L = math.sqrt(sum(x*x for x in t))
        if L < 1e-6: return
        t = [x/L for x in t]; r = [t[1]*up[2]-t[2]*up[1], t[2]*up[0]-t[0]*up[2], t[0]*up[1]-t[1]*up[0]]; k = math.sqrt(sum(x*x for x in r))
        if k < 1e-6: r = [1., 0., 0.]; k = 1.
        r = [x/k for x in r]; v = [r[1]*t[2]-r[2]*t[1], r[2]*t[0]-r[0]*t[2], r[0]*t[1]-r[1]*t[0]]; C = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
        E = lambda o, a, b: tuple(o[i]+r[i]*a*w/2+v[i]*b*h/2 for i in range(3)); A = [E(p, *c) for c in C]; B = [E(q, *c) for c in C]
        for i in range(4): j = (i+1) % 4; s.quad(mat, A[i], B[i], B[j], A[j])
        if caps: s.quad(mat, *A); s.quad(mat, *B[::-1])
    def tube(s, mat, p, q, r, seg=8, caps=False, r2=None): s.pipe(mat, [p, q], r, seg, caps, r2)
    def pipe(s, mat, path, r, seg=8, caps=False, r2=None, closed=False):
        """round pipe along a line in space, smooth"""
        P = [np.array(p, float) for p in path]; n = len(P); V, N, T = [], [], []; prev = None
        for i in range(n):
            a = P[i-1] if i or closed else P[i]; b = P[(i+1) % n] if i < n-1 or closed else P[i]; t = b-a; t = t/(np.linalg.norm(t) or 1); k = P[i]-a; e = b-P[i]; m1 = 1.
            if np.linalg.norm(k) > 1e-6 and np.linalg.norm(e) > 1e-6: m1 = min(2., 1/max(.3, float(np.dot(t, e/np.linalg.norm(e)))))
            if prev is None: u = np.array([0., 0., 1.]) if abs(t[2]) < .9 else np.array([1., 0., 0.])
            else: u = prev
            u = u-t*np.dot(u, t); u = u/(np.linalg.norm(u) or 1); prev = u; w = np.cross(t, u); R = r if r2 is None else r+(r2-r)*i/(n-1)
            for j in range(seg): f = 2*pi*j/seg; d = u*cos(f)+w*sin(f); V.append(tuple(P[i]+d*R*(m1 if abs(m1-1) > .02 else 1.))); N.append(tuple(d))
        for i in range(n if closed else n-1):
            for j in range(seg): a, b = i*seg+j, i*seg+(j+1) % seg; c, d = ((i+1) % n)*seg+j, ((i+1) % n)*seg+(j+1) % seg; T += [(a, b, d), (a, d, c)]
        s.mesh(mat, V, N, T)
        if caps and not closed: s.poly(mat, V[:seg][::-1]); s.poly(mat, V[-seg:])
    def cyl(s, mat, x, y, z, r, h, seg=16, r2=None, top=True, bottom=False, solid=False, cell=None):
        r2 = r if r2 is None else r2; Z = cuts(0, h, cell); V, N, T = [], [], []; sl = (r-r2)/h if h else 0; k = 1/math.sqrt(1+sl*sl)
        for e in Z:
            R = r+(r2-r)*e/h
            for j in range(seg+1): f = 2*pi*j/seg; V.append((x+R*cos(f), y+R*sin(f), z+e)); N.append((cos(f)*k, sin(f)*k, sl*k))
        w = seg+1
        for i in range(len(Z)-1):
            for j in range(seg): T += [(i*w+j, i*w+j+1, i*w+w+j+1), (i*w+j, i*w+w+j+1, i*w+w+j)]
        s.mesh(mat, V, N, T); C = [(x+cos(2*pi*j/seg), y+sin(2*pi*j/seg)) for j in range(seg)]
        if top and r2 > .003: s.poly(mat, [(x+(a-x)*r2, y+(b-y)*r2, z+h) for a, b in C], (0, 0, 1))
        if bottom: s.poly(mat, [(x+(a-x)*r, y+(b-y)*r, z) for a, b in C[::-1]], (0, 0, -1))
        if solid: s.m.cprism(circle(x, y, max(r, r2), 8), z, z+h)
    def lathe(s, mat, x, y, prof, seg=16, z=0., a0=0., a1=2*pi):
        """turns a profile [(radius, z)..] listed from bottom to top around a vertical axis (outside faces out)"""
        V, N, T = [], [], []; w = seg+1; k = len(prof); D = []
        for i in range(k): a, b = prof[max(0, i-1)], prof[min(k-1, i+1)]; d = (b[1]-a[1], -(b[0]-a[0])); q = hypot(*d) or 1; D.append((d[0]/q, d[1]/q))
        for (r, e), (nr, nz) in zip(prof, D):
            for j in range(w): f = a0+(a1-a0)*j/seg; V.append((x+r*cos(f), y+r*sin(f), z+e)); N.append((nr*cos(f), nr*sin(f), nz))
        for i in range(k-1):
            for j in range(seg):
                a, b, c, d = i*w+j, i*w+j+1, i*w+w+j+1, i*w+w+j
                if prof[i][0] > 1e-6: T.append((a, b, c))
                if prof[i+1][0] > 1e-6: T.append((a, c, d))
        s.mesh(mat, V, N, T)
    def ball(s, mat, x, y, z, r, seg=10, rz=None, low=-1.):
        rz = rz or r; n = max(3, seg//2); s.lathe(mat, x, y, [(r*cos(a), rz*sin(a)) for a in [math.asin(low)+(pi/2-math.asin(low))*i/n for i in range(n+1)]], seg, z)
    # ---------------------------------------------------------- plan shapes
    def flat(s, mat, g, z, up=True, cell=None, solid=False, skew=None):
        """horizontal face from a shapely polygon (holes allowed). skew = function (x, y) -> z for sloping faces"""
        n = (0, 0, 1) if up else (0, 0, -1)
        for p in polys(g):
            if cell:
                x0, y0, x1, y1 = p.bounds; X = cuts(x0, x1, cell); Y = cuts(y0, y1, cell); Q = []; prep = shapely.prepared.prep(p); key = {}; V = []; T = []
                for i in range(len(X)-1):
                    for j in range(len(Y)-1):
                        b = sbox(X[i], Y[j], X[i+1], Y[j+1])
                        if prep.contains(b): Q.append((np.array([(X[i], Y[j]), (X[i+1], Y[j]), (X[i+1], Y[j+1]), (X[i], Y[j+1])]), np.array([(0, 1, 2), (0, 2, 3)])))
                        elif prep.intersects(b): Q += [triangulate(c) for c in polys(p.intersection(b))]
                for v, t in Q:
                    ix = []
                    for a in v:
                        k = (round(a[0]*200), round(a[1]*200))
                        if k not in key: key[k] = len(V); V.append((a[0], a[1], z if skew is None else skew(a[0], a[1])))
                        ix.append(key[k])
                    T += [(ix[a], ix[b], ix[c]) if up else (ix[c], ix[b], ix[a]) for a, b, c in t if len({ix[a], ix[b], ix[c]}) == 3]
                s.mesh(mat, V, n, T)
            else:
                v, t = triangulate(p); s.mesh(mat, [(a[0], a[1], z if skew is None else skew(a[0], a[1])) for a in v], n, [tuple(q) if up else (q[2], q[1], q[0]) for q in t])
        if solid: s.m.cflat(g, z, skew)
    def prism(s, mat, g, z0, z1, top=None, bottom=None, sides=True, smooth=False, solid=False, cell=None):
        """extruded polygon; top / bottom: None = same material, False = open"""
        for p in polys(g):
            p = shapely.geometry.polygon.orient(p, 1.)
            if sides:
                for r in [p.exterior]+list(p.interiors): s.strip(mat, [(q[0], q[1]) for q in list(r.coords)[:-1]], z0, z1, True, smooth, cell)
        if top is not False: s.flat(top or mat, g, z1, True, cell)
        if bottom is not False: s.flat(bottom or mat, g, z0, False, cell)
        if solid: s.m.cprism(g, z0, z1)
    def strip(s, mat, pts, z0, z1, closed=False, smooth=False, cell=None):
        """vertical wall along a plan path, facing right"""
        s.sweep(mat, pts, [(0, z) for z in cuts(z0, z1, cell)], closed, smooth, cell)
    def sweep(s, mat, pts, prof, closed=False, smooth=True, cell=None, F=None):
        """profile [(offset to the right, z)..] drawn along the plan path with mitred corners. The visible side of a rising profile looks to the right"""
        if cell:
            q = []; m = len(pts)
            for i in range(m if closed else m-1): a, b = pts[i], pts[(i+1) % m]; q += [lerp(a, b, t) for t in cuts(0, 1, cell/max(1e-6, hypot(b[0]-a[0], b[1]-a[1])))[:-1]]
            pts = q if closed else q+[pts[-1]]
        n = len(pts); m = n if closed else n-1; R = []
        for i in range(m): a, b = pts[i], pts[(i+1) % n]; L = hypot(b[0]-a[0], b[1]-a[1]) or 1; R.append(((b[1]-a[1])/L, -(b[0]-a[0])/L))
        M = []; S = []
        for i in range(n):
            p, q = (R[i-1] if i or closed else R[0]), (R[i % m] if i < m or closed else R[m-1]); d = p[0]*q[0]+p[1]*q[1]; k = 1/max(.15, 1+d); M.append(((p[0]+q[0])*k, (p[1]+q[1])*k)); S.append(smooth and d > .72)
        K = len(prof); D = []
        for k in range(K-1): a, b = prof[k], prof[k+1]; d = (b[1]-a[1], -(b[0]-a[0])); q = hypot(*d) or 1; D.append((d[0]/q, d[1]/q))
        X = lambda i, k: (pts[i % n][0]+M[i % n][0]*prof[k][0], pts[i % n][1]+M[i % n][1]*prof[k][0], prof[k][1])
        for i in range(m):
            j = (i+1) % n; na = M[i] if S[i] else R[i]; nb = M[j] if S[j] else R[i]; la, lb = hypot(*na) or 1, hypot(*nb) or 1
            V, N, T = [], [], []
            for k in range(K-1):
                o = len(V); a, b = D[k]; V += [X(i, k), X(j, k), X(j, k+1), X(i, k+1)]; A = (na[0]/la*a, na[1]/la*a, b); B = (nb[0]/lb*a, nb[1]/lb*a, b); N += [A, B, B, A]; T += [(o, o+1, o+2), (o, o+2, o+3)]
            s.mesh(mat, V, N, T, F(i) if F else None)
    # ---------------------------------------------------------- walls and glass
    def wall(s, mat, a, b, z0, z1, t=.2, holes=(), inner=None, reveal=None, cell=None, solid=True, ends=False, top=False, bottom=False):
        """straight wall, outside on the right of a -> b, thickness to the left; holes (u0, u1, z0, z1) with u metres from a"""
        L = hypot(b[0]-a[0], b[1]-a[1]); tx, ty = (b[0]-a[0])/L, (b[1]-a[1])/L; r = (ty, -tx); inner = inner if inner is not None else mat; reveal = reveal or mat
        U = sorted({0., L, *[max(0., min(L, h[0])) for h in holes], *[max(0., min(L, h[1])) for h in holes]}); Z = sorted({z0, z1, *[max(z0, min(z1, h[2])) for h in holes], *[max(z0, min(z1, h[3])) for h in holes]})
        P = lambda u, z, d: (a[0]+tx*u-r[0]*d, a[1]+ty*u-r[1]*d, z); hole = lambda u, z: any(h[0] < u < h[1] and h[2] < z < h[3] for h in holes)
        for j in range(len(Z)-1):                                   # merge cells along u
            i = 0
            while i < len(U)-1:
                if hole((U[i]+U[i+1])/2, (Z[j]+Z[j+1])/2) or U[i+1]-U[i] < 1e-6 or Z[j+1]-Z[j] < 1e-6: i += 1; continue
                k = i+1
                while k < len(U)-1 and not hole((U[k]+U[k+1])/2, (Z[j]+Z[j+1])/2): k += 1
                u0, u1, e0, e1 = U[i], U[k], Z[j], Z[j+1]; s.quad(mat, P(u0, e0, 0), P(u1, e0, 0), P(u1, e1, 0), P(u0, e1, 0), (r[0], r[1], 0), cell)
                if inner is not False: s.quad(inner, P(u1, e0, t), P(u0, e0, t), P(u0, e1, t), P(u1, e1, t), (-r[0], -r[1], 0), cell)
                if solid: m = P((u0+u1)/2, e0, t/2); s.m.cwall(m[0], m[1], e0, u1-u0, max(t, .12), e1-e0, math.atan2(ty, tx))
                i = k
        if t > .001:
            for h in holes:
                u0, u1, e0, e1 = max(0, h[0]), min(L, h[1]), max(z0, h[2]), min(z1, h[3])
                s.quad(reveal, P(u0, e0, 0), P(u0, e0, t), P(u0, e1, t), P(u0, e1, 0)); s.quad(reveal, P(u1, e0, t), P(u1, e0, 0), P(u1, e1, 0), P(u1, e1, t))
                if e1 < z1-1e-6: s.quad(reveal, P(u0, e1, 0), P(u0, e1, t), P(u1, e1, t), P(u1, e1, 0))
                if e0 > z0+1e-6: s.quad(reveal, P(u0, e0, t), P(u0, e0, 0), P(u1, e0, 0), P(u1, e0, t))
            if ends: s.quad(mat, P(0, z0, t), P(0, z0, 0), P(0, z1, 0), P(0, z1, t)); s.quad(mat, P(L, z0, 0), P(L, z0, t), P(L, z1, t), P(L, z1, 0))
            if top: s.quad(mat if top is True else top, P(0, z1, 0), P(L, z1, 0), P(L, z1, t), P(0, z1, t))
            if bottom: s.quad(mat if bottom is True else bottom, P(0, z0, t), P(L, z0, t), P(L, z0, 0), P(0, z0, 0))
    def facade(s, tile, a, b, z0, z1, u0=0., v0=0., bay=3.2, floor=3.2, tint=(255, 255, 255), n0=None, n1=None):
        """textured facade (assets/tex/facade.json). u0, v0 = bay coordinates of the lower left corner; bay, floor = metres per tile"""
        L = hypot(b[0]-a[0], b[1]-a[1]); r = ((b[1]-a[1])/L, -(b[0]-a[0])/L, 0); n0, n1 = n0 or r, n1 or r; u1 = u0+L/bay; v1 = v0+(z1-z0)/floor
        s.mesh(facade(tile, tint), [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], [n0, n1, n1, n0], ((0, 1, 2), (0, 2, 3)), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    def glazing(s, a, b, z0, z1, nu, nv, frame=DARKSTEEL, pane=GLASS, fw=.06, fd=.12, solid=True, trans=None, edge=True, back=True):
        """curtain wall: glass with nu x nv panes, mullions fw wide and fd deep; trans = heights of the transoms instead of nv"""
        L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); tx, ty = cos(ang), sin(ang); P = lambda u: (a[0]+tx*u, a[1]+ty*u); f = 'nsew'
        s.quad(pane, (*a[:2], z0), (*b[:2], z0), (*b[:2], z1), (*a[:2], z1))
        for i in range(nu+1):
            if (i == 0 or i == nu) and not edge: continue
            u = L*i/nu; u = min(max(u, fw/2), L-fw/2) if edge else u; q = P(u); s.box(frame, q[0], q[1], z0, fw, fd, z1-z0, ang, f)
        c = P(L/2)
        for z in (trans if trans is not None else [z0+(z1-z0)*j/nv for j in range(nv+1)]): z = min(max(z, z0+fw/2), z1-fw/2); s.box(frame, c[0], c[1], z-fw/2, L-fw, fd*.86, fw, ang, 'nstb')
        if solid: s.m.cwall(c[0], c[1], z0, L, .12, z1-z0, ang)
    def doors(s, a, b, z, h=2.4, frame=DARKSTEEL, pane=GLASS, leaves=2, open_=0., handle=CHROME, solid=False):
        """glass door leaves between plan points a and b, outside on the right; open_ = opening angle in radians"""
        L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); w = L/leaves
        for i in range(leaves):
            left = i % 2 == 0; hx = w*i if left else w*(i+1); sg = 1 if left else -1
            with s.m.at(a[0]+cos(ang)*hx, a[1]+sin(ang)*hx, z, ang):
                with s.m.at(0, 0, 0, open_*sg):
                    x0, x1 = sorted((sg*.02, sg*(w-.02))); s.quad(pane, (x0, 0, .03), (x1, 0, .03), (x1, 0, h-.02), (x0, 0, h-.02)); c = (x0+x1)/2; W = x1-x0
                    s.box(frame, c, 0, .01, W, .05, .10); s.box(frame, c, 0, h-.08, W, .05, .07); s.box(frame, x0+.025, 0, .11, .05, .05, h-.19, faces='nsew'); s.box(frame, x1-.025, 0, .11, .05, .05, h-.19, faces='nsew')
                    for y in (-.07, .07): s.tube(handle, (sg*(w-.12), y, .75), (sg*(w-.12), y, 1.65), .016, 6, True)
        if solid: s.m.cwall((a[0]+b[0])/2, (a[1]+b[1])/2, z, L, .1, h, ang)
    def column(s, x, y, z0, z1, r=.42, mat=None, seg=20, base=DARKSTEEL, joints=(), cap=True, solid=True, cell=1.6):
        """round clad column with a dark foot ring and shadow joints"""
        mat = mat or plain(2, (150, 158, 170)); s.cyl(base, x, y, z0, r+.025, .12, seg, top=True); lo = z0+.12
        for z in list(joints)+[z1]:
            s.cyl(mat, x, y, lo, r, z-lo-.02 if z < z1 else z-lo, seg, top=False, cell=cell)
            if z < z1: s.cyl(BLACK, x, y, z-.02, r-.02, .02, seg, top=False)
            lo = z
        if solid: s.m.cprism(circle(x, y, r+.02, 10), z0, z1)
    # ---------------------------------------------------------- railings, stairs, moving stairs
    def railing(s, path, z, style='glass', h=1.08, closed=False, post=1.6, rail=WOODRAIL, metal=STEEL, pane=glass((200, 222, 226)), solid=True, end_posts=True):
        """path: plan points; z: height, or a list with one height per point (sloping railings)"""
        P = list(path)+([path[0]] if closed else []); Z = list(z) if isinstance(z, (list, tuple)) else [z]*len(P)
        if closed and len(Z) < len(P): Z = Z+[Z[0]]
        for i in range(len(P)-1):
            a, b, za, zb = P[i], P[i+1], Z[i], Z[i+1]; L = hypot(b[0]-a[0], b[1]-a[1])
            if L < .02: continue
            ang = math.atan2(b[1]-a[1], b[0]-a[0]); n = max(1, round(L/post)); sl = (zb-za)/L; Q = lambda u, e: (a[0]+cos(ang)*u, a[1]+sin(ang)*u, za+sl*u+e)
            if style == 'glass':
                s.quad(pane, Q(0, .08), Q(L, .08), Q(L, h-.09), Q(0, h-.09)); s.beam(rail, Q(0, h-.02), Q(L, h-.02), .07, .05, caps=not closed)
                for k in range(n+1 if (i == len(P)-2 and not closed) else n):
                    q = Q(L*k/n, 0)
                    for d in (-.035, .035): s.box(metal, q[0]-sin(ang)*d, q[1]+cos(ang)*d, q[2]-.16, .055, .014, h+.10, ang, 'nsew')
            else:
                r = .024 if style != 'tube' else .03; s.tube(metal if style != 'wood' else rail, Q(0, h), Q(L, h), r*1.25, 6)
                for k in range(n+1 if (i == len(P)-2 and not closed) else n): q = Q(L*k/n, 0); s.box(metal, q[0], q[1], q[2], .05, .03, h, ang, 'nsew')
                if style == 'tube':
                    for e in (.25, .5, .78): s.tube(metal, Q(0, e), Q(L, e), .014, 5)
                elif style == 'bars':
                    s.beam(metal, Q(0, .1), Q(L, .1), .03, .03, False); m = max(1, round(L/.13))
                    for k in range(m): q = Q(L*(k+.5)/m, .1); s.box(metal, q[0], q[1], q[2], .016, .016, h-.12, ang, 'nsew')
                elif style == 'mesh':
                    for e in (.1, h-.08): s.beam(metal, Q(0, e), Q(L, e), .03, .03, False)
                    s.quad(Mat('glass', 0, (120, 124, 128)), Q(0, .1), Q(L, .1), Q(L, h-.08), Q(0, h-.08))
            if solid: s.m.cquad(Q(0, -.02), Q(L, -.02), Q(L, h+.02), Q(0, h+.02))
    def stairs(s, x, y, z0, ang, w, n, rise=.165, run=.30, mat=CONCRETE, side=None, nose=None, solid=True, under=True, rails=None):
        """flight starting at the middle of its first riser, climbing along ang; returns the end point (x, y, z)"""
        side = side or mat
        with s.m.at(x, y, z0, ang):
            W = w/2
            for i in range(n):
                X, Z = i*run, i*rise; s.quad(mat, (X, W, Z), (X, -W, Z), (X, -W, Z+rise), (X, W, Z+rise)); s.quad(mat, (X, -W, Z+rise), (X+run, -W, Z+rise), (X+run, W, Z+rise), (X, W, Z+rise))
                if nose: s.quad(nose, (X+.005, -W, Z+rise+.004), (X+.055, -W, Z+rise+.004), (X+.055, W, Z+rise+.004), (X+.005, W, Z+rise+.004)); s.quad(nose, (X-.004, W, Z+rise-.05), (X-.004, -W, Z+rise-.05), (X-.004, -W, Z+rise+.004), (X-.004, W, Z+rise+.004))
                b = (max(0, Z-.32) if under else 0); b1 = (max(0, Z+rise-.32) if under else 0)
                s.quad(side, (X, -W, b), (X+run, -W, b1), (X+run, -W, Z+rise), (X, -W, Z+rise)); s.quad(side, (X+run, W, b1), (X, W, b), (X, W, Z+rise), (X+run, W, Z+rise))
            L, H = n*run, n*rise
            if under: k = .32/rise*run; s.quad(side, (k, W, 0), (L, W, H-.32), (L, -W, H-.32), (k, -W, 0)); s.quad(side, (L, -W, H-.32), (L, W, H-.32), (L, W, H), (L, -W, H)) if H > .32 else None
            else: s.quad(side, (L, -W, 0), (L, W, 0), (L, W, H), (L, -W, H))
            if rails:
                for sg in (-1, 1): s.railing([(0, sg*(W-.06)), (L, sg*(W-.06))], [0+rise*.5, H+rise*.5], rails)
            if solid: s.m.cramp((-run*.55, 0, 0), (L, 0, H), w)
        c, q = cos(ang), sin(ang); return (x+c*n*run, y+q*n*run, z0+n*rise)
    def ramp(s, p, q, w, mat=CONCRETE, side=None, thick=None, solid=True):
        """sloping slab from p to q (middle of the short edges, top surface); thick None = filled down to the lower end"""
        L = hypot(q[0]-p[0], q[1]-p[1]); ang = math.atan2(q[1]-p[1], q[0]-p[0]); side = side or mat; lo = min(p[2], q[2])
        with s.m.at(p[0], p[1], 0, ang):
            W = w/2; a, b = p[2], q[2]; s.quad(mat, (0, -W, a), (L, -W, b), (L, W, b), (0, W, a)); c, d = (lo-.02, lo-.02) if thick is None else (a-thick, b-thick)
            s.quad(side, (0, -W, c), (L, -W, d), (L, -W, b), (0, -W, a)); s.quad(side, (L, W, d), (0, W, c), (0, W, a), (L, W, b)); s.quad(side, (L, -W, d), (L, W, d), (L, W, b), (L, -W, b)); s.quad(side, (0, W, c), (0, -W, c), (0, -W, a), (0, W, a))
            if thick is not None: s.quad(side, (0, W, c), (L, W, d), (L, -W, d), (0, -W, c))
            if solid: s.m.cramp((0, 0, a), (L, 0, b), w)
    def escalator(s, p, q, w=1.0, up=True, panel=WHITE, flat_=1.25, pane=glass((190, 214, 220)), spot=True, light=True):
        """moving stairs between the edges of two floors: p, q = middle of the comb plates (x, y, z) at the lower and the upper end"""
        L = hypot(q[0]-p[0], q[1]-p[1]); H = q[2]-p[2]; ang = math.atan2(q[1]-p[1], q[0]-p[0]); W = w/2; B = W+.30; tread = plain(2, (72, 74, 78)); riser = plain(2, (52, 54, 57)); yel = plain(1, (214, 178, 40)); skirt = plain(2, (128, 131, 135))
        a0, a1 = flat_, L-flat_; run = a1-a0; n = max(6, round(H/.23)); prof = lambda u: 0. if u <= a0 else H if u >= a1 else H*(u-a0)/run
        with s.m.at(p[0], p[1], p[2], ang):
            for u0, u1, z in ((0, a0, 0), (a1, L, H)):               # comb plates
                s.quad(tread.k(1.5), (u0, -W, z+.012), (u1, -W, z+.012), (u1, W, z+.012), (u0, W, z+.012))
                e = u1 if z == 0 else u0; s.quad(yel, (e-.06, -W, z+.017), (e+.06, -W, z+.017), (e+.06, W, z+.017), (e-.06, W, z+.017))
            for i in range(n):
                X0, X1, Z0, Z1 = a0+run*i/n, a0+run*(i+1)/n, H*i/n, H*(i+1)/n; zt = Z1 if i else Z1
                s.quad(riser, (X0, W, Z0), (X0, -W, Z0), (X0, -W, zt), (X0, W, zt)); s.quad(tread, (X0, -W, zt), (X1, -W, zt), (X1, W, zt), (X0, W, zt))
            path = [(0-.05, 0.), (a0-.35, 0.), (a0+.25, prof(a0+.25)), (a1-.25, prof(a1-.25)), (a1+.35, H), (L+.05, H)]
            for sg in (-1, 1):
                y0, y1 = sg*W, sg*B
                for (u0, z0), (u1, z1) in zip(path[:-1], path[1:]):   # skirt, deck, outer panel, soffit
                    A = lambda u, y, z: (u, y, z); f = (lambda g, m, a, b, c, d: g.quad(m, a, b, c, d) if sg < 0 else g.quad(m, d, c, b, a))
                    f(s, skirt, (u1, y0, z1-.05), (u0, y0, z0-.05), (u0, y0, z0+.34), (u1, y0, z1+.34)); f(s, STEEL, (u0, y1, z0+.34), (u1, y1, z1+.34), (u1, y0, z1+.34), (u0, y0, z0+.34))
                    b0, b1 = (max(z0-.85, -.02), max(z1-.85, -.02)); f(s, panel, (u0, y1, b0), (u1, y1, b1), (u1, y1, z1+.34), (u0, y1, z0+.34))
                    ym = sg*(W+.13); f(s, pane, (u0, ym, z0+.34), (u1, ym, z1+.34), (u1, ym, z1+.98), (u0, ym, z0+.98))
                    if light: f(s, glow((200, 226, 235)), (u1, sg*(W-.004), z1+.27), (u0, sg*(W-.004), z0+.27), (u0, sg*(W-.004), z0+.30), (u1, sg*(W-.004), z1+.30))
                ym = sg*(W+.13); hr = [(-.02, ym, .42), (-.26, ym, .52), (-.36, ym, .70), (-.26, ym, .90), (-.02, ym, 1.0), (a0-.35, ym, 1.0), (a0+.25, ym, 1.0+prof(a0+.25)), (a1-.25, ym, 1.0+prof(a1-.25)), (a1+.35, ym, H+1.0), (L+.02, ym, H+1.0), (L+.26, ym, H+.90), (L+.36, ym, H+.70), (L+.26, ym, H+.52), (L+.02, ym, H+.42)]
                s.pipe(RUBBER, hr, .042, 6, True)
                for e, z in ((0., 0.), (L, H)): s.quad(panel, *[(e+(-.05 if e == 0 else .05), y, z+zz) for y, zz in (((y1, 0), (y0, 0), (y0, .34), (y1, .34)) if (e == 0) == (sg > 0) else ((y0, 0), (y1, 0), (y1, .34), (y0, .34)))])
                m = s.m
                for (u0, z0), (u1, z1) in ((path[0], path[1]), (path[1], path[4]), (path[4], path[5])): m.cquad((u0, y0, z0-.1), (u1, y0, z1-.1), (u1, y0, z1+1.02), (u0, y0, z0+1.02)); m.cquad((u0, y1, max(-.02, z0-.85)), (u1, y1, max(-.02, z1-.85)), (u1, y1, z1+1.02), (u0, y1, z0+1.02)); m.cquad((u0, y0, z0+1.02), (u1, y0, z1+1.02), (u1, y1, z1+1.02), (u0, y1, z0+1.02))
                for e, z in ((-.05, 0.), (L+.05, H)): m.cquad((e, y0, z-.1), (e, y1, z-.1), (e, y1, z+1.02), (e, y0, z+1.02))
            s.quad(panel.k(.86), (a0+.25+.9, B, 0.), (a1+.35, B, H-.85), (a1+.35, -B, H-.85), (a0+.25+.9, -B, 0.)); s.quad(panel.k(.86), (a1+.35, B, H-.85), (L+.05, B, H-.85), (L+.05, -B, H-.85), (a1+.35, -B, H-.85)); s.quad(panel, (L+.05, -B, H-.85), (L+.05, B, H-.85), (L+.05, B, H+.0), (L+.05, -B, H+.0))
            s.m.cflat(sbox(-.05, -W, a0+.02, W), .012); s.m.cquad((a0, -W, .012), (a1, -W, H+.012), (a1, W, H+.012), (a0, W, .012)); s.m.cflat(sbox(a1-.02, -W, L+.05, W), H+.012)
            s.m.cquad((a0+1.15, -B, 0.), (a1+.35, -B, H-.85), (a1+.35, B, H-.85), (a0+1.15, B, 0.))
            if spot:
                A, C = (.35, 0, 0), (L-.35, 0, H)
                if up: s.m.spot('escalator', *A, 0., to=s.m.pt(C), up=True)
                else: s.m.spot('escalator', *C, pi, to=s.m.pt(A), up=False)
        n0 = s.m.node(*s.along(p, ang, -.7)); n1 = s.m.node(*s.along(q, ang, .7)); (s.m.link(n0, n1, 'escalator') if up else s.m.link(n1, n0, 'escalator')); return n0, n1
    @staticmethod
    def along(p, ang, d): return (p[0]+cos(ang)*d, p[1]+sin(ang)*d, p[2])
    def lift(s, x, y, ang, levels, w=1.9, d=1.8, top=1.2, cabin=0, frame=DARKSTEEL, ringc=plain(1, (58, 92, 150)), label=None, base=None):
        """glass lift shaft; the doors look along ang; levels = floor heights. Returns the nodes in front of the doors"""
        W, D = w/2, d/2; z0, z1 = levels[0] if base is None else base, levels[-1]+2.6+top; N = []
        with s.m.at(x, y, 0, ang):
            for a, b in ((-D, -W), (D, -W), (D, W), (-D, W)): s.box(frame, a, b, z0, .11, .11, z1-z0, faces='nsew')
            for a, b in ((-D, 0), (0, -W), (0, W)): s.box(frame, a, b, z0, .07, .07, z1-z0, faces='nsew')
            zz = z0+1.35
            while zz < z1: s.box(ringc, 0, -W, zz, d, .06, .07); s.box(ringc, 0, W, zz, d, .06, .07); s.box(ringc, -D, 0, zz, .06, w, .07); zz += 2.7
            pane = glass((186, 206, 214)); s.quad(pane, (-D, -W, z0), (D, -W, z0), (D, -W, z1), (-D, -W, z1)); s.quad(pane, (D, W, z0), (-D, W, z0), (-D, W, z1), (D, W, z1)); s.quad(pane, (-D, W, z0), (-D, -W, z0), (-D, -W, z1), (-D, W, z1))
            s.box(frame, 0, 0, z1, d+.24, w+.24, .22)
            for a in (-.4, .4): s.cyl(DARKSTEEL, a, .3, z1+.22, .22, .30, 10)
            for i, z in enumerate(levels):                            # landing doors
                s.box(STEEL, D+.02, 0, z+2.16, .10, w+.1, .50); s.box(STEEL, D+.02, -W+.16, z, .10, .32, 2.16, faces='nsew'); s.box(STEEL, D+.02, W-.16, z, .10, .32, 2.16, faces='nsew'); g = plain(2, (168, 172, 178)); e = (W-.33)
                s.quad(g, (D, -e, z), (D, -.008, z), (D, -.008, z+2.14), (D, -e, z+2.14)); s.quad(g, (D, .008, z), (D, e, z), (D, e, z+2.14), (D, .008, z+2.14)); s.quad(glow((255, 190, 90)), (D+.075, -.14, z+2.33), (D+.075, .14, z+2.33), (D+.075, .14, z+2.47), (D+.075, -.14, z+2.47))
                s.box(BLACK, D+.075, W-.16, z+1.0, .012, .10, .22); s.quad(glow((120, 220, 140)), (D+.083, W-.18, z+1.12), (D+.083, W-.14, z+1.12), (D+.083, W-.14, z+1.16), (D+.083, W-.18, z+1.16))
                N.append(s.m.node(D+.75, 0, z)); s.m.spot('lift', D+.75, 0, z, pi, to=s.m.pt((D+.75, 0, levels[(i+1) % len(levels)])), levels=[s.m.pt((D+.75, 0, e)) for e in levels], i=i)
            c = levels[min(cabin, len(levels)-1)]; s.box(plain(1, (214, 214, 210)), 0, 0, c-.12, d-.34, w-.34, .10); s.box(STEEL, 0, 0, c+2.3, d-.34, w-.34, .12); s.quad(LED, (-.5, .5, c+2.29), (.5, .5, c+2.29), (.5, -.5, c+2.29), (-.5, -.5, c+2.29)); s.box(STEEL, -D+.24, 0, c-.02, .05, w-.4, 2.3); s.tube(CHROME, (-D+.32, -.6, c+.95), (-D+.32, .6, c+.95), .02, 6)
            for b in (-.35, .35): s.tube(BLACK, (0, b, c+2.4), (0, b, z1), .012, 4)
            s.m.cprism(sbox(-D, -W, D+.05, W), z0, z1)
        return N
    # ---------------------------------------------------------- light
    def lamps(s, pts, z, r=.09, rim=STEEL, mat=LED, seg=8):
        """round recessed ceiling lamps, looking down"""
        for x, y in pts: s.cyl(rim, x, y, z-.015, r+.025, .015, seg, top=False, bottom=True); s.poly(mat, [(x+r*cos(-2*pi*j/seg), y+r*sin(-2*pi*j/seg), z-.022) for j in range(seg)], (0, 0, -1))
    def strip_light(s, a, b, z, w=.08, mat=LED):
        L = hypot(b[0]-a[0], b[1]-a[1]); n = (-(b[1]-a[1])/L*w/2, (b[0]-a[0])/L*w/2); s.quad(mat, (a[0]+n[0], a[1]+n[1], z), (b[0]+n[0], b[1]+n[1], z), (b[0]-n[0], b[1]-n[1], z), (a[0]-n[0], a[1]-n[1], z))

class Model:
    def __init__(s, id, ox, oy, h0, replaces=(), seed=1):
        s.id, s.ox, s.oy, s.h0, s.replaces = id, ox, oy, h0, list(replaces); s.groups = {}; s.fr = (0., 0., 0., 1., 0.); s.st = []; s.rnd = random.Random(seed)
        s.zones, s.spots, s.signs, s.shops, s.nodes, s.links, s.boxes, s.extra = [], [], [], [], [], [], [], {}; s.cp, s.ci = [], []; s.nk = {}
    # ---- frames
    class _At:
        def __init__(s, m, f): s.m, s.f = m, f
        def __enter__(s): s.m.st.append(s.m.fr); s.m.fr = s.f; return s.m
        def __exit__(s, *a): s.m.fr = s.m.st.pop()
    def at(s, x, y, z=0., ang=0.):
        fx, fy, fz, c, n = s.fr; C, N = cos(ang), sin(ang); return s._At(s, (fx+x*c-y*n, fy+x*n+y*c, fz+z, c*C-n*N, n*C+c*N))
    def pt(s, p): fx, fy, fz, c, n = s.fr; return (fx+p[0]*c-p[1]*n, fy+p[0]*n+p[1]*c, fz+(p[2] if len(p) > 2 else 0.))
    @property
    def ang(s): return math.atan2(s.fr[4], s.fr[3])
    def group(s, name, **o):
        if name not in s.groups: s.groups[name] = Group(s, name, **o)
        return s.groups[name]
    # ---- collision
    def cquad(s, a, b, c, d): o = len(s.cp); s.cp += [s.pt(p) for p in (a, b, c, d)]; s.ci += [(o, o+1, o+2), (o, o+2, o+3)]
    def cflat(s, g, z, skew=None):
        for p in polys(g): v, t = triangulate(p); o = len(s.cp); s.cp += [s.pt((a[0], a[1], z if skew is None else skew(a[0], a[1]))) for a in v]; s.ci += [(int(a)+o, int(b)+o, int(c)+o) for a, b, c in t]
    def cprism(s, g, z0, z1, caps=True):
        for p in polys(g):
            for r in [p.exterior]+list(p.interiors):
                c = list(r.coords)
                for a, b in zip(c[:-1], c[1:]): s.cquad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1))
        if caps: s.cflat(g, z1); s.cflat(g, z0)
    def cramp(s, p, q, w):
        L = hypot(q[0]-p[0], q[1]-p[1]) or 1; n = (-(q[1]-p[1])/L*w/2, (q[0]-p[0])/L*w/2); s.cquad((p[0]-n[0], p[1]-n[1], p[2]), (q[0]-n[0], q[1]-n[1], q[2]), (q[0]+n[0], q[1]+n[1], q[2]), (p[0]+n[0], p[1]+n[1], p[2]))
    def cbox(s, x, y, z, w, d, h, ang=0.):
        """box collider (its own shape, for furniture)"""
        p = s.pt((x, y, z)); s.boxes.append((p[0], p[1], p[2]+h/2, w/2, d/2, h/2, s.ang+ang))
    def cwall(s, x, y, z, w, d, h, ang=0.):
        """box in the collision mesh (for walls)"""
        c, n = cos(ang), sin(ang); s.cprism(Polygon([(x+a*w/2*c-b*d/2*n, y+a*w/2*n+b*d/2*c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), z, z+h)
    # ---- data
    def spot(s, kind, x, y, z, ang=0., **k):
        p = s.pt((x, y, z)); r = dict(kind=kind, p=p, a=s.ang+ang, **k); s.spots.append(r); return r
    def sign(s, shop, x, y, z, ang, w, h, bg=(20, 20, 22), fg=(255, 255, 255), **k): s.signs.append(dict(shop=shop, p=s.pt((x, y, z)), a=s.ang+ang, w=w, h=h, bg=bg, fg=fg, **k))
    def zone(s, name, x0, y0, z0, x1, y1, z1, indoor=True, sound='mall'): s.zones.append(dict(name=name, b=(x0, y0, z0, x1, y1, z1), indoor=indoor, sound=sound))
    def node(s, x, y, z, join=.6):
        p = s.pt((x, y, z)); k = (round(p[0]), round(p[1]), round(p[2]))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for i in s.nk.get((k[0]+a, k[1]+b, k[2]), ()):
                    q = s.nodes[i]
                    if hypot(q[0]-p[0], q[1]-p[1]) < join and abs(q[2]-p[2]) < .5: return i
        s.nodes.append(p); s.nk.setdefault(k, []).append(len(s.nodes)-1); return len(s.nodes)-1
    def link(s, a, b, kind=None):
        if a != b and not any({a, b} == {l[0], l[1]} for l in s.links): s.links.append((a, b, kind))
    def path(s, pts):
        n = [s.node(*p) for p in pts]
        for a, b in zip(n[:-1], n[1:]): s.link(a, b)
        return n
    # ---- output
    def yaw(s, ang): """map direction -> game yaw (0 looks to +Z = south)"""; return round(math.atan2(cos(ang), -sin(ang)), 4)
    def loc(s, p, nd=2): return [round(p[0]-s.ox, nd), round(p[2], nd), round(-(p[1]-s.oy), nd)]
    def triangles(s): return {(g.name, k): len(p.I) for g in s.groups.values() for k, p in g.parts.items()}
    def save(s, path, quiet=False):
        parts, B = [], dict(p=[], n=[], c=[], l=[], f=[], ix=[]); nv = ni = 0; order = sorted(((g, k, p) for g in s.groups.values() for k, p in g.parts.items() if p.I), key=lambda t: t[1] != 'facade'); warn = []; tot = {}
        for g, kind, p in order:
            P = np.array(p.P, float); N = np.array(p.N, float); P = np.stack([P[:, 0]-s.ox, P[:, 2], -(P[:, 1]-s.oy)], 1); N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); q = np.round(P*100)
            if np.abs(q).max() > 32767: warn.append(f'{g.name}/{kind} is further than 327 m from the origin'); q = np.clip(q, -32767, 32767)
            N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); C = np.clip(np.round(np.array(p.C, float)), 0, 255); L = np.array(p.L, float); F = np.round(np.array(p.F, float)*256) if kind == 'facade' else np.zeros((len(q), 2))
            if kind == 'facade' and np.abs(F).max() > 32767: warn.append(f'{g.name} facade coordinates beyond 127 bays')
            R = np.concatenate([q, np.round(N*127), C, L[:, None], F], 1).astype(np.int32); U, inv = np.unique(R, axis=0, return_inverse=True); I = inv.reshape(-1)[np.array(p.I, np.int64)]
            a, b, c = U[I[:, 0], :3].astype(float), U[I[:, 1], :3].astype(float), U[I[:, 2], :3].astype(float); ar = np.linalg.norm(np.cross(b-a, c-a), axis=1); I = I[ar > 1.]
            used, I = np.unique(I, return_inverse=True); I = I.reshape(-1, 3); U = U[used]
            # order of first use: better for the vertex cache
            first = np.full(len(U), -1, np.int64); fl = I.reshape(-1); _, fi = np.unique(fl, return_index=True); rank = np.argsort(np.argsort(fi)); first = rank; back = np.empty(len(U), np.int64); back[first] = np.arange(len(U)); U = U[back]; I = first[I]
            B['p'].append(U[:, :3].astype(np.int16)); B['n'].append(U[:, 3:6].astype(np.int8)); B['c'].append(U[:, 6:9].astype(np.uint8)); B['l'].append(U[:, 9].astype(np.uint8)); B['ix'].append(I.reshape(-1).astype(np.uint32))
            if kind == 'facade': B['f'].append(U[:, 10:12].astype(np.int16))
            d = dict(name=g.name+'_'+kind, kind=kind, v0=nv, v=len(U), i0=ni, i=int(I.size)); d.update({k: v for k, v in g.o.items() if v is not None}); parts.append(d); nv += len(U); ni += I.size; tot[d['name']] = I.size//3
        meta = dict(id=s.id, origin=[s.ox, s.oy, s.h0], replaces=s.replaces, parts=parts)
        meta['zones'] = [dict(name=z['name'], box=[round(z['b'][0]-s.ox, 2), z['b'][2], round(-(z['b'][4]-s.oy), 2), round(z['b'][3]-s.ox, 2), z['b'][5], round(-(z['b'][1]-s.oy), 2)], indoor=z['indoor'], sound=z['sound']) for z in s.zones]
        def sp(r):
            o = dict(kind=r['kind']); x, y, z = s.loc(r['p']); o.update(x=x, y=y, z=z, yaw=s.yaw(r['a']))
            for k, v in r.items():
                if k in ('kind', 'p', 'a'): continue
                o[k] = s.loc(v) if k == 'to' else [s.loc(q) for q in v] if k == 'levels' else v
            return o
        meta['spots'] = [sp(r) for r in s.spots]; meta['walk'] = dict(nodes=[s.loc(p) for p in s.nodes], links=[[l[0], l[1]] for l in s.links], moving=[[l[0], l[1]] for l in s.links if l[2] == 'escalator'])
        if s.signs: meta['signs'] = [dict(shop=r['shop'], **dict(zip('xyz', s.loc(r['p'], 3))), yaw=s.yaw(r['a']), w=r['w'], h=r['h'], bg='#%02x%02x%02x' % tuple(r['bg']), fg='#%02x%02x%02x' % tuple(r['fg']), **{k: v for k, v in r.items() if k not in ('shop', 'p', 'a', 'w', 'h', 'bg', 'fg')}) for r in s.signs]
        if s.shops: meta['shops'] = s.shops
        meta['colliders'] = [dict(c=[round(b[0]-s.ox, 3), round(b[2], 3), round(-(b[1]-s.oy), 3)], h=[round(b[3], 3), round(b[5], 3), round(b[4], 3)], **({'yaw': round(b[6], 4)} if abs(math.sin(b[6]*2)) > 1e-4 or abs(math.sin(b[6])) > 1e-4 else {})) for b in s.boxes]
        meta.update(s.extra); buf = {k: (np.concatenate(v) if v else np.zeros((0, 2), np.int16)) for k, v in B.items()}
        if s.cp: P = np.array(s.cp, float); buf['cp'] = np.stack([P[:, 0]-s.ox, P[:, 2], -(P[:, 1]-s.oy)], 1).astype(np.float32); I = np.array(s.ci, np.int64); a, b, c = (buf['cp'][I[:, k]].astype(float) for k in range(3)); ok = np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-5; buf['cp'], buf['ci'] = weld(buf['cp'], I[ok])
        buf['ix'] = buf['ix'].astype(np.uint16) if len(buf['ix']) and buf['ix'].max() < 65536 else buf['ix']; write_pack(path, meta, buf); T = sum(tot.values())
        if not quiet:
            for k, v in tot.items(): print(f'  {k:28s}{v:8d}')
            print(f'{s.id}: {T} triangles, {nv} vertices, {len(parts)} parts, collision {len(s.ci)} triangles + {len(s.boxes)} boxes, {len(s.spots)} spots, {len(s.shops)} shops, walk {len(s.nodes)}/{len(s.links)}, {os.path.getsize(path)/1e6:.2f} MB')
        for w in warn: print('WARNING', w)
        return meta
def weld(P, I):
    """joins equal collision vertices"""
    k = np.round(P*1000).astype(np.int64); U, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return P[first].astype(np.float32), inv.reshape(-1)[I].reshape(-1).astype(np.uint32)
def register(id):
    """adds an id to assets/landmarks/index.json and keeps what others wrote"""
    f = os.path.join(OUT, 'index.json'); L = json.load(open(f)) if os.path.exists(f) else []
    if id not in L: L.append(id); json.dump(L, open(f, 'w'))

# =====================================================================================================================
# additions for the Habima quarter (theatre, concert hall, pavilion, square)
class Frame:
    """plane in space: o + x*ex + y*ey, facing n; used for lettering, pictures and panels on walls"""
    def __init__(s, o, ang, tilt=0.):
        """ang = direction in plan in which the board looks (radians); x runs to the right for somebody standing in front of it"""
        s.o = o; c, n = cos(ang), sin(ang); s.ex = (-n, c, 0.); s.n = (c*cos(tilt), n*cos(tilt), sin(tilt)); s.ey = (-c*sin(tilt), -n*sin(tilt), cos(tilt))
    def p(s, x, y, d=0.): return tuple(s.o[i]+s.ex[i]*x+s.ey[i]*y+s.n[i]*d for i in range(3))
def _fpoly(g, mat, f, poly, d=0., depth=0., side=None):
    """flat shape on a frame, optionally with its thickness (raised letters)"""
    for p in polys(poly, 1e-6):
        v, t = triangulate(p); g.mesh(mat, [f.p(a[0], a[1], d+depth) for a in v], f.n, [tuple(int(i) for i in q) for q in t])
        if depth > 0:
            p = shapely.geometry.polygon.orient(p, 1.)
            for r in [p.exterior]+list(p.interiors):
                c = list(r.coords)
                for a, b in zip(c[:-1], c[1:]): g.quad(side or mat, f.p(a[0], a[1], d), f.p(b[0], b[1], d), f.p(b[0], b[1], d+depth), f.p(a[0], a[1], d+depth))
Group.fpoly = _fpoly
def _fbox(g, mat, f, x0, y0, x1, y1, d0, d1, back=False, faces='lrtb'):
    P = f.p; g.quad(mat, P(x0, y0, d1), P(x1, y0, d1), P(x1, y1, d1), P(x0, y1, d1))
    if 'b' in faces: g.quad(mat, P(x0, y0, d0), P(x1, y0, d0), P(x1, y0, d1), P(x0, y0, d1))
    if 't' in faces: g.quad(mat, P(x0, y1, d1), P(x1, y1, d1), P(x1, y1, d0), P(x0, y1, d0))
    if 'l' in faces: g.quad(mat, P(x0, y0, d0), P(x0, y0, d1), P(x0, y1, d1), P(x0, y1, d0))
    if 'r' in faces: g.quad(mat, P(x1, y0, d1), P(x1, y0, d0), P(x1, y1, d0), P(x1, y1, d1))
    if back: g.quad(mat, P(x1, y0, d0), P(x0, y0, d0), P(x0, y1, d0), P(x1, y1, d0))
Group.fbox = _fbox
# ------------------------------------------------------------------ own plain letters: strokes on a 1 high grid (width, [polylines]); drawn for this project
_G = {
 'א': (.74, [[(0, 1), (.74, 0)], [(.06, 0), (.06, .36), (.27, .62)], [(.68, 1), (.68, .62), (.46, .38)]]), 'ב': (.78, [[(0, 1), (.54, 1), (.54, 0)], [(0, 0), (.78, 0)]]), 'ג': (.46, [[(0, 1), (.36, 1), (.36, .34), (.46, 0)], [(.36, .30), (.0, 0)]]),
 'ד': (.64, [[(0, 1), (.64, 1)], [(.52, 1), (.52, 0)]]), 'ה': (.68, [[(0, 1), (.68, 1), (.68, 0)], [(.05, .62), (.05, 0)]]), 'ו': (.20, [[(0, 1), (.20, 1), (.20, 0)]]), 'ז': (.34, [[(0, 1), (.34, 1)], [(.17, 1), (.17, 0)]]), 'ח': (.68, [[(0, 0), (0, 1), (.68, 1), (.68, 0)]]),
 'ט': (.70, [[(.28, .70), (.28, 1), (.0, 1), (0, 0), (.70, 0), (.70, 1), (.55, 1)]]), 'י': (.18, [[(0, 1), (.18, 1), (.18, .52)]]), 'כ': (.58, [[(0, 1), (.58, 1), (.58, 0), (0, 0)]]), 'ך': (.60, [[(0, 1), (.60, 1), (.60, -.3)]]), 'ל': (.56, [[(0, 1.34), (0, 1), (.56, 1), (.56, .58), (.22, 0)]]),
 'מ': (.72, [[(0, 0), (.0, .62), (.16, 1)], [(.04, 1), (.26, .72)], [(.20, 1), (.72, 1), (.72, 0), (.34, 0)]]), 'ם': (.66, [[(0, 0), (0, 1), (.66, 1), (.66, 0), (0, 0)]]), 'נ': (.42, [[(.06, 1), (.42, 1), (.42, 0), (0, 0)]]), 'ן': (.20, [[(0, 1), (.20, 1), (.20, -.3)]]), 'ס': (.70, [[(0, 1), (.70, 1), (.70, .30), (.48, 0), (.24, 0), (.06, .30), (.06, 1)]]),
 'ע': (.66, [[(.06, 1), (.30, .10)], [(.66, 1), (.62, .40), (.36, .06), (0, -.06)]]), 'פ': (.64, [[(.26, .52), (.0, .52), (0, 1), (.64, 1), (.64, 0), (0, 0)]]), 'ף': (.64, [[(.26, .52), (.0, .52), (0, 1), (.64, 1), (.64, -.3)]]), 'צ': (.64, [[(.0, 1), (.64, .10), (.64, 0), (0, 0)], [(.62, 1), (.62, .62), (.38, .46)]]), 'ץ': (.62, [[(0, 1), (.22, .62), (.22, -.3)], [(.62, 1), (.60, .62), (.22, .40)]]),
 'ק': (.64, [[(0, 1), (.64, 1), (.64, .42), (.34, .0)], [(.05, .60), (.05, -.3)]]), 'ר': (.58, [[(0, 1), (.58, 1), (.58, 0)]]), 'ש': (.84, [[(0, 1), (.10, 0), (.62, 0), (.84, .34), (.84, 1)], [(.42, 1), (.42, .52), (.08, .34)]]), 'ת': (.74, [[(.06, 1), (.74, 1), (.74, 0)], [(.16, 1), (.16, 0), (0, 0)]]), '-': (.30, [[(0, .5), (.30, .5)]]), ' ': (.30, []), '.': (.05, [[(.0, .0), (.05, 0)]]), "'": (.1, [[(.1, 1.02), (0, .78)]]),
 'A': (.70, [[(0, 0), (.35, 1), (.70, 0)], [(.13, .34), (.57, .34)]]), 'B': (.58, [[(0, 0), (0, 1), (.48, 1), (.54, .92), (.54, .60), (.46, .53), (0, .53)], [(.46, .53), (.58, .44), (.58, .08), (.50, 0), (0, 0)]]), 'C': (.62, [[(.62, .84), (.48, 1), (.14, 1), (0, .86), (0, .14), (.14, 0), (.48, 0), (.62, .16)]]), 'D': (.62, [[(0, 0), (0, 1), (.44, 1), (.62, .82), (.62, .18), (.44, 0), (0, 0)]]), 'E': (.52, [[(.52, 1), (0, 1), (0, 0), (.52, 0)], [(0, .52), (.44, .52)]]),
 'F': (.50, [[(.50, 1), (0, 1), (0, 0)], [(0, .52), (.42, .52)]]), 'G': (.64, [[(.62, .84), (.48, 1), (.14, 1), (0, .86), (0, .14), (.14, 0), (.50, 0), (.64, .14), (.64, .48), (.36, .48)]]), 'H': (.62, [[(0, 0), (0, 1)], [(.62, 0), (.62, 1)], [(0, .52), (.62, .52)]]), 'I': (.0, [[(0, 0), (0, 1)]]), 'K': (.60, [[(0, 0), (0, 1)], [(.58, 1), (.02, .44)], [(.20, .60), (.60, 0)]]), 'L': (.48, [[(0, 1), (0, 0), (.48, 0)]]),
 'M': (.78, [[(0, 0), (0, 1), (.39, .34), (.78, 1), (.78, 0)]]), 'N': (.64, [[(0, 0), (0, 1), (.64, 0), (.64, 1)]]), 'O': (.68, [[(.16, 0), (0, .16), (0, .84), (.16, 1), (.52, 1), (.68, .84), (.68, .16), (.52, 0), (.16, 0)]]), 'P': (.56, [[(0, 0), (0, 1), (.44, 1), (.56, .88), (.56, .56), (.44, .44), (0, .44)]]), 'R': (.60, [[(0, 0), (0, 1), (.44, 1), (.56, .88), (.56, .58), (.44, .46), (0, .46)], [(.30, .46), (.60, 0)]]), 'S': (.58, [[(.56, .86), (.42, 1), (.14, 1), (0, .86), (0, .64), (.14, .52), (.44, .48), (.58, .36), (.58, .14), (.44, 0), (.12, 0), (0, .14)]]),
 'T': (.60, [[(0, 1), (.60, 1)], [(.30, 1), (.30, 0)]]), 'U': (.62, [[(0, 1), (0, .16), (.16, 0), (.46, 0), (.62, .16), (.62, 1)]]), 'V': (.66, [[(0, 1), (.33, 0), (.66, 1)]]), 'W': (.92, [[(0, 1), (.22, 0), (.46, .70), (.70, 0), (.92, 1)]]), 'X': (.60, [[(0, 0), (.60, 1)], [(0, 1), (.60, 0)]]), 'Y': (.62, [[(0, 1), (.31, .46), (.62, 1)], [(.31, .46), (.31, 0)]]), 'Z': (.58, [[(0, 1), (.58, 1), (0, 0), (.58, 0)]]),
 '0': (.56, [[(.12, 0), (0, .16), (0, .84), (.12, 1), (.44, 1), (.56, .84), (.56, .16), (.44, 0), (.12, 0)]]), '1': (.24, [[(0, .80), (.24, 1), (.24, 0)]]), '2': (.54, [[(0, .84), (.12, 1), (.42, 1), (.54, .86), (.54, .62), (0, 0), (.54, 0)]]), '3': (.54, [[(0, 1), (.54, 1), (.26, .58), (.44, .54), (.54, .40), (.54, .14), (.40, 0), (.12, 0), (0, .14)]]), '4': (.58, [[(.42, 0), (.42, 1), (0, .28), (.58, .28)]]), '5': (.54, [[(.50, 1), (.06, 1), (0, .54), (.40, .58), (.54, .44), (.54, .14), (.40, 0), (.10, 0), (0, .12)]]),
}
def text_shape(text, h=1., w=.15, gap=.24):
    """shapely shape of a line of text with cap height h, starting at x = 0; Hebrew runs right to left. w = stroke in units of the letter height"""
    heb = any('א' <= c <= 'ת' for c in text); t = text[::-1] if heb else text; x = 0.; S = []
    for c in t:
        W, L = _G[c]
        for l in L: S.append(LineString([(x+w/2+a, w/2+b*(1-w)) for a, b in l]).buffer(w/2, cap_style='flat' if len(l) > 1 else 'square', join_style='mitre', mitre_limit=2.))
        x += W+w+gap
    s = unary_union(S); return shapely.affinity.scale(s, h, h, origin=(0, 0)), (x-gap)*h
import shapely.affinity
def _text(g, mat, f, text, h, x=0., y=0., align='c', depth=.06, d=.03, w=.15, gap=.24, side=None):
    s, W = text_shape(text, h, w, gap); x0 = x-(W/2 if align == 'c' else W if align == 'r' else 0); g.fpoly(mat, f, shapely.affinity.translate(s, x0, y), d, depth, side); return W
Group.text = _text
# ------------------------------------------------------------------ plan curves
def offset_path(P, d, closed=False):
    """plan line moved d to the right"""
    n = len(P); R = []; m = n if closed else n-1
    for i in range(m): a, b = P[i], P[(i+1) % n]; L = hypot(b[0]-a[0], b[1]-a[1]) or 1; R.append(((b[1]-a[1])/L, -(b[0]-a[0])/L))
    out = []
    for i in range(n):
        p, q = (R[i-1] if i or closed else R[0]), (R[i % m] if i < m or closed else R[m-1]); k = 1/max(.2, 1+p[0]*q[0]+p[1]*q[1]); out.append((P[i][0]+(p[0]+q[0])*k*d, P[i][1]+(p[1]+q[1])*k*d))
    return out
def path_len(P): return sum(hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(P[:-1], P[1:]))
def path_at(P, s):
    for a, b in zip(P[:-1], P[1:]):
        L = hypot(b[0]-a[0], b[1]-a[1])
        if s <= L+1e-9 or b is P[-1]: t = min(1, s/L) if L else 0; return (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t), math.atan2(b[1]-a[1], b[0]-a[0])
        s -= L
def _glasswall(g, path, z0, z1, step, trans=(), frame=None, pane=None, fw=.06, fd=.12, solid=True, skip=()):
    """curtain wall along any plan path: panes per segment, a mullion every `step` metres, transoms at the given heights; skip = ranges (s0, s1, z) left open for doors up to height z"""
    frame = frame or DARKSTEEL; pane = pane or GLASS; L = path_len(path); n = max(1, round(L/step)); S = [L*i/n for i in range(n+1)]; Z = [z0]+sorted(trans)+[z1]
    for i, s in enumerate(S): (p, a) = path_at(path, min(max(s, fw/2), L-fw/2)); z = z0; g.box(frame, p[0], p[1], z, fw, fd, z1-z0, a, 'nsew')
    s = 0.
    for a, b in zip(path[:-1], path[1:]):
        l = hypot(b[0]-a[0], b[1]-a[1]); e = s+l; ang = math.atan2(b[1]-a[1], b[0]-a[0]); c = lerp(a, b, .5); low = z0
        for s0, s1, zt in skip:
            if s0 < (s+e)/2 < s1: low = zt
        if low < z1: g.quad(pane, (*a, low), (*b, low), (*b, z1), (*a, z1))
        for z in Z:
            if z >= low-1e-6: g.box(frame, c[0], c[1], min(max(z-fw/2, z0), z1-fw), l+.004, fd*.8, fw, ang, 'nstb')
        if solid and low < z1: g.m.cwall(c[0], c[1], low, l, .14, z1-low, ang)
        s = e
Group.glasswall = _glasswall
# ------------------------------------------------------------------ light for rooms: per vertex, cheap and smooth
class Light:
    """lamps = [(x, y, z, strength, reach)] in model metres (map frame); amb = light everywhere; every vertex of the given groups gets darker or brighter"""
    def __init__(s, amb=.55): s.amb = amb; s.L = []; s.dark = []
    def add(s, m, x, y, z, k=1., r=6.): p = m.pt((x, y, z)); s.L.append((*p, k, r))
    def occ(s, m, x0, y0, z0, x1, y1, z1, k):
        """box in the current frame inside of which everything is k times as bright (under stairs, balconies)"""
        s.dark.append((m.fr, x0, y0, z0, x1, y1, z1, k))
    def bake(s, groups, kinds=('world', 'plain'), hi=1.18, lo=.30):
        L = np.array(s.L, float) if s.L else np.zeros((0, 5))
        for g in groups:
            for kind, p in g.parts.items():
                if kind not in kinds or not p.P: continue
                P = np.array(p.P, float); N = np.array(p.N, float); C = np.array(p.C, float); E = np.zeros(len(P))
                for i in range(0, len(P), 20000):
                    q = P[i:i+20000]; n = N[i:i+20000]; d = L[None, :, :3]-q[:, None]; r2 = (d**2).sum(2)+.25; r = np.sqrt(r2); cs = np.clip((d*n[:, None]).sum(2)/r, 0, 1)*.8+.2; E[i:i+20000] = (cs*L[None, :, 3]/(1+(r/L[None, :, 4])**2)).sum(1)
                E = s.amb+(1-np.exp(-E))*(hi-s.amb)
                for fr, x0, y0, z0, x1, y1, z1, k in s.dark:
                    fx, fy, fz, c, sn = fr; X = P[:, 0]-fx; Y = P[:, 1]-fy; a = X*c+Y*sn; b = -X*sn+Y*c; z = P[:, 2]-fz; w = np.minimum.reduce([a-x0, x1-a, b-y0, y1-b, z-z0, z1-z]); E *= np.where(w > 0, 1-(1-k)*np.clip(w/.4, 0, 1), 1)
                p.C = [tuple(v) for v in np.clip(C*np.clip(E, lo, hi)[:, None], 0, 255)]
# ------------------------------------------------------------------ shared materials of the quarter
WR = plain(0, (222, 220, 213)); WRT = world(9, (255, 254, 250)); WRD = plain(0, (204, 202, 195)); WP = plain(0, (224, 222, 216)); WPS = plain(1, (228, 227, 221)); SOFF = plain(0, (218, 216, 210)); JOINT = plain(0, (164, 162, 156))
FR = plain(1, srgb('#474d51')); ALU = plain(1, (158, 162, 166)); SHEET = plain(1, srgb('#8d9294')); SHEETL = plain(0, (214, 214, 208)); GRAVELR = world(8, (222, 222, 226)); DARK = plain(0, (30, 32, 35)); GG = glass((168, 196, 196)); GT = glass((176, 208, 200)); PAVE = world(4, (214, 216, 224)); DECKT = world(4, (206, 210, 222)); NAVY = plain(4, (20, 27, 31)); LITW = glow((50, 35, 18)); GLN = glow((22, 21, 17))
def spline(P, n=8):
    """smooth line through points (Catmull-Rom), any dimension"""
    P = [tuple(p) for p in P]; Q = [tuple(2*a-b for a, b in zip(P[0], P[1]))]+P+[tuple(2*a-b for a, b in zip(P[-1], P[-2]))]; out = []
    for i in range(1, len(Q)-2):
        for k in range(n): t = k/n; out.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(Q[i-1], Q[i], Q[i+1], Q[i+2])))
    return out+[P[-1]]
def joints(g, a, b, zs, us=(), z0=0., z1=1., w=.022):
    """thin expansion joints drawn on a rendered wall"""
    L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0]); P = lambda s, z: (a[0]+t[0]*s+r[0]*.02, a[1]+t[1]*s+r[1]*.02, z); n = (r[0], r[1], 0)
    for z in zs:
        z, s0, s1 = z if isinstance(z, tuple) else (z, 0, L); g.quad(JOINT, P(s0, z), P(s1, z), P(s1, z+w), P(s0, z+w), n)
    for s in us: g.quad(JOINT, P(s, z0), P(s+w, z0), P(s+w, z1), P(s, z1), n)
def fins(g, a, b, z0, z1, step, w=.10, d=.34, mat=WPS, ends=True):
    L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/step)); ang = math.atan2(b[1]-a[1], b[0]-a[0])
    for i in range(0 if ends else 1, n+(1 if ends else 0)): p = lerp(a, b, i/n); g.box(mat, p[0], p[1], z0, w, d, z1-z0, ang, 'nsew')
def window(g, a, b, z0, z1, nu, nv=1, rec=.32, frame=FR, pane=GG, fin=0, trans=None, dark=True, lit=None):
    """glass set back into a wall opening: a, b = ends of the opening on the outside face"""
    L = hypot(b[0]-a[0], b[1]-a[1]); r = ((b[1]-a[1])/L, -(b[0]-a[0])/L); I = lambda p, d: (p[0]-r[0]*d, p[1]-r[1]*d); g.glazing(I(a, rec), I(b, rec), z0, z1, nu, nv, frame, pane, .055, .10, solid=False, trans=trans)
    if fin: fins(g, I(a, .17), I(b, .17), z0, z1, fin, .09, .30, WPS, False)
    if dark and not lit: A, B = I(a, rec+.5), I(b, rec+.5); g.quad(NAVY.k(.8), (*A, z0), (*B, z0), (*B, z1), (*A, z1))
    if lit: A, B = I(a, rec+.5), I(b, rec+.5); h = z1-z0; [g.quad(lit.k(k), (*A, z0+h*u), (*B, z0+h*u), (*B, z0+h*v), (*A, z0+h*v)) for u, v, k in ((0, .30, .55), (.30, .72, .85), (.72, 1., 1.15))]
def vwall(g, mat, P, tops, z0, t, inner=None, cap=None, solid=True):
    """thin curved wall whose upper edge follows `tops`; faceted, outside on the right"""
    I = offset_path(P, -t); cap = cap or mat; inner = inner or mat
    for i in range(len(P)-1):
        a, b, c, d = P[i], P[i+1], I[i+1], I[i]; g.quad(mat, (*a, z0), (*b, z0), (*b, tops[i+1]), (*a, tops[i])); g.quad(inner, (*c, z0), (*d, z0), (*d, tops[i]), (*c, tops[i+1])); g.quad(cap, (*a, tops[i]), (*b, tops[i+1]), (*c, tops[i+1]), (*d, tops[i]))
        if solid: g.m.cquad((*a, z0), (*b, z0), (*b, tops[i+1]), (*a, tops[i])); g.m.cquad((*c, z0), (*d, z0), (*d, tops[i]), (*c, tops[i+1]))
    for i, s in ((0, 1), (len(P)-1, -1)): a, d = P[i], I[i]; q = [(*d, z0), (*a, z0), (*a, tops[i]), (*d, tops[i])]; g.quad(mat, *(q if s > 0 else q[::-1]))
    return I
def wide(g, mat, f, text, h, width, y, depth, d, w, gap, side):
    """raised letters stretched to a given line width"""
    s, L = text_shape(text, h, w, gap); s = shapely.affinity.scale(s, width/L, 1, origin=(0, 0)); g.fpoly(mat, f, shapely.affinity.translate(s, -width/2, y), d, depth, side)
def poster(m, g, f, w, h, seed, lit=True):
    """flat original colour composition: abstract shapes, no copied artwork"""
    r = random.Random(seed*7919); pal = [((196, 62, 48), (244, 226, 196), (34, 38, 52)), ((36, 74, 110), (236, 190, 92), (240, 238, 228)), ((232, 178, 60), (44, 44, 48), (214, 84, 52)), ((58, 104, 92), (238, 228, 204), (206, 92, 74)), ((92, 58, 104), (240, 204, 120), (232, 232, 236)), ((228, 222, 210), (180, 44, 56), (28, 30, 36))][seed % 6]; pal = [srgb(*c) for c in pal]
    mt = (lambda c: glow(tuple(v*.8 for v in c))) if lit else (lambda c: plain(1, c)); B = sbox(-w/2, 0, w/2, h); g.fpoly(mt(pal[0]), f, B, 0.); k = (seed//6+seed) % 5; d = .014
    if k == 0:
        for i in range(3): g.fpoly(mt(pal[1] if i % 2 == 0 else pal[2]), f, Point(w*(-.18+.2*i), h*(.62-.13*i)).buffer(w*(.30-.05*i), quad_segs=10).intersection(B), d*(i+1))
    elif k == 1:
        for i in range(5): x = -w/2+w*i/5; g.fpoly(mt(pal[1+(i % 2)]), f, Polygon([(x+.02, h*.18), (x+w*.18, h*.18), (x+w*(.06+.10*r.random()), h*(.5+.4*r.random()))]), d)
        g.fpoly(mt(pal[2]), f, Point(w*.2, h*.78).buffer(w*.11, quad_segs=8), d*2)
    elif k == 2:
        g.fpoly(mt(pal[1]), f, Polygon([(-w*.36, h*.2), (w*.36, h*.2), (0, h*.86)]), d); g.fpoly(mt(pal[2]), f, Polygon([(-w*.17, h*.2), (w*.17, h*.2), (0, h*.52)]), d*2); g.fpoly(mt(pal[0]), f, Point(0, h*.62).buffer(w*.055, quad_segs=6), d*2)
    elif k == 3:
        for i in range(6): g.fpoly(mt(pal[1+(i % 2)]), f, sbox(-w*.4+w*.05*i, h*(.2+.1*i), w*.12+w*.05*i, h*(.265+.1*i)), d)
    else:
        P = [(-w*.30, h*.2), (-w*.04, h*.2), (-w*.02, h*.5), (-w*.10, h*.66), (-w*.24, h*.66), (-w*.32, h*.5)]; g.fpoly(mt(pal[1]), f, Polygon(P), d); g.fpoly(mt(pal[1]), f, Point(-w*.17, h*.74).buffer(w*.075, quad_segs=8), d); g.fpoly(mt(pal[2]), f, Polygon([(w*.05, h*.2), (w*.34, h*.2), (w*.30, h*.84), (w*.12, h*.70)]), d)
    for i in range(2): g.fpoly(mt(pal[2] if k != 3 else pal[1]), f, sbox(-w*.4, h*(.10-.045*i), w*(.4-.25*i), h*(.125-.045*i)), d)
def rail(gd, P, z, h=1.0, closed=False):
    """light steel guard rail of the roofs"""
    P = list(P)+([P[0]] if closed else [])
    for a, b in zip(P[:-1], P[1:]):
        L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/2.2))
        for e in (.5, 1.): gd.tube(ALU, (*a, z+h*e), (*b, z+h*e), .02, 5)
        for i in range(n+1): p = lerp(a, b, i/n); gd.box(ALU, p[0], p[1], z, .04, .04, h, 0, 'nsew')
# ------------------------------------------------------------------ files (see also habima.py for walls that sweep, lettering bands and posters)
def save_pack(m, quiet=False, path=None):
    """write beside the target and swap, so that nobody ever loads half a file"""
    f = path or os.path.join(OUT, m.id+'.pack.json'); t = f+'.tmp'; meta = m.save(t, quiet); os.replace(t, f); return meta
def index_add(*ids):
    f = os.path.join(OUT, 'index.json'); a = json.load(open(f)) if os.path.exists(f) else []; b = a+[i for i in ids if i not in a]
    if b != a:
        with open(f+'.tmp_hab', 'w') as h: h.write(json.dumps(b))
        os.replace(f+'.tmp_hab', f)
    return b
