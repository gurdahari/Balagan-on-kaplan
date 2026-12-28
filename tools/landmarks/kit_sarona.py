"""Geometry helpers for the Kaplan Street places (sarona.py, sarona_market.py, kaplan_towers.py).
Axes as in docs/LANDMARKS.md: metres, X east, Y up, Z south. A Model collects parts by (group, kind); push/pop moves a local frame.
Wall frame: x to the right seen from outside, y up, z out of the wall."""
import os, sys, math, random, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'map')); sys.path.insert(0, os.path.join(HERE, '..'))
import mapbox_earcut as earcut, shapely
from shapely.geometry import Polygon, box as sbox, Point, LineString, MultiPolygon
from shapely.ops import unary_union
from pack import write_pack
from terrain import T
OUT = os.path.join(HERE, '..', '..', 'game', 'assets', 'landmarks')
def polys(g, mina=1e-4):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > mina else []
    return [p for q in getattr(g, 'geoms', []) for p in polys(q, mina)]
def tri2(p):
    """triangles (indices) of a shapely polygon with holes: returns points [n,2], index list"""
    R = [list(p.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in p.interiors]; v = [q[:2] for r in R for q in r]; e = np.cumsum([len(r) for r in R])
    t = earcut.triangulate_float64(np.array(v, float), e.astype(np.uint32)).reshape(-1, 3); a = np.array(v, float); out = []
    for i, j, k in t:
        ar = (a[j][0]-a[i][0])*(a[k][1]-a[i][1])-(a[k][0]-a[i][0])*(a[j][1]-a[i][1])
        if abs(ar) > 2e-5: out.append((int(i), int(j), int(k)) if ar > 0 else (int(i), int(k), int(j)))
    return v, out
def mix(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def sh(c, k): return tuple(min(1., max(0., v*k)) for v in c)
class Buf:
    def __init__(s): s.P = []; s.N = []; s.C = []; s.L = []; s.F = []; s.I = []
class Model:
    def __init__(s, id, origin, replaces=()):
        s.id = id; s.origin = origin; s.replaces = list(replaces); s.parts = {}; s.opt = {}; s.st = [(1., 0., 0., 0., 0.)]; s.g = 'main'; s.zones = []; s.spots = []; s.nodes = []; s.links = []; s.col = []; s.cp = []; s.ci = []; s.meta = {}; s.r = random.Random(7); s.lift = .14                       # pavements and lawns of the city lie 14 cm above the terrain grid (roads 0)
    # ---- frames
    def push(s, x=0, y=0, z=0, yaw=0.):
        c, n, tx, ty, tz = s.st[-1]; C, S = math.cos(yaw), math.sin(yaw); s.st.append((c*C-n*S, n*C+c*S, tx+x*c+z*n, ty+y, tz-x*n+z*c)); return s
    def pop(s): s.st.pop()
    def __enter__(s): return s
    def __exit__(s, *a): s.pop()
    def pt(s, p): c, n, tx, ty, tz = s.st[-1]; return (tx+p[0]*c+p[2]*n, ty+p[1], tz-p[0]*n+p[2]*c)
    def dr(s, p): c, n, *_ = s.st[-1]; return (p[0]*c+p[2]*n, p[1], -p[0]*n+p[2]*c)
    @property
    def yaw(s): c, n, *_ = s.st[-1]; return math.atan2(n, c)
    # ---- parts
    def group(s, name, **o): s.g = name; s.opt.setdefault(name, {}).update(o); return s
    def buf(s, kind):
        b = s.parts.get((s.g, kind))
        if b is None: b = s.parts[(s.g, kind)] = Buf()
        return b
    # ---- primitives
    def poly3(s, kind, pts, col, l=0, n=None, idx=None, f=None):
        """flat polygon given counter-clockwise from outside (convex unless idx is given); f: bay coordinates per point"""
        b = s.buf(kind); q = [s.pt(p) for p in pts]
        if n is None:
            a = [0., 0., 0.]; m = len(q)                     # Newell normal
            for i in range(m):
                u, v = q[i], q[(i+1) % m]; a[0] += (u[1]-v[1])*(u[2]+v[2]); a[1] += (u[2]-v[2])*(u[0]+v[0]); a[2] += (u[0]-v[0])*(u[1]+v[1])
            k = math.sqrt(a[0]**2+a[1]**2+a[2]**2) or 1.; n = (a[0]/k, a[1]/k, a[2]/k)
        else: n = s.dr(n)
        o = len(b.P); b.P += q; b.N += [n]*len(q); b.L += [l]*len(q); b.C += [col]*len(q) if not isinstance(col, list) else col; b.F += f if f else [(0., 0.)]*len(q)
        if idx is None: idx = [(0, i, i+1) for i in range(1, len(q)-1)]
        for t in idx: b.I += [o+t[0], o+t[1], o+t[2]]
    def quad(s, kind, a, b, c, d, col, l=0, n=None, f=None): s.poly3(kind, (a, b, c, d), col, l, n, None, f)
    def box(s, kind, x0, y0, z0, x1, y1, z1, col, l=0, f='xXyYzZ', ctop=None):
        """axis box in the current frame; f = faces to draw (small letter = minus side)"""
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        q = s.quad
        if 'Z' in f: q(kind, (x0,y0,z1), (x1,y0,z1), (x1,y1,z1), (x0,y1,z1), col, l)
        if 'z' in f: q(kind, (x1,y0,z0), (x0,y0,z0), (x0,y1,z0), (x1,y1,z0), col, l)
        if 'X' in f: q(kind, (x1,y0,z1), (x1,y0,z0), (x1,y1,z0), (x1,y1,z1), col, l)
        if 'x' in f: q(kind, (x0,y0,z0), (x0,y0,z1), (x0,y1,z1), (x0,y1,z0), col, l)
        if 'Y' in f: q(kind, (x0,y1,z1), (x1,y1,z1), (x1,y1,z0), (x0,y1,z0), ctop or col, l)
        if 'y' in f: q(kind, (x0,y0,z0), (x1,y0,z0), (x1,y0,z1), (x0,y0,z1), col, l)
    def bbox(s, kind, x0, y0, z0, x1, y1, z1, col, l=0, e=.02, f='xXYzZ'):
        """box with a small bevel round the top edge and on the four upright corners"""
        X, Z = (x0+x1)/2, (z0+z1)/2; w, d = (x1-x0)/2, (z1-z0)/2; ring = [(-w+e, d), (w-e, d), (w, d-e), (w, -d+e), (w-e, -d), (-w+e, -d), (-w, -d+e), (-w, d-e)]; m = len(ring); yt = y1-e
        for i in range(m):
            a, b = ring[i], ring[(i+1) % m]; k = lambda p: (p[0]*(w-e)/w, p[1]*(d-e)/d)
            s.quad(kind, (X+a[0], y0, Z+a[1]), (X+b[0], y0, Z+b[1]), (X+b[0], yt, Z+b[1]), (X+a[0], yt, Z+a[1]), col, l)
            A, B = k(a), k(b); s.quad(kind, (X+a[0], yt, Z+a[1]), (X+b[0], yt, Z+b[1]), (X+B[0], y1, Z+B[1]), (X+A[0], y1, Z+A[1]), col, l)
        s.poly3(kind, [(X+p[0]*(w-e)/w, y1, Z+p[1]*(d-e)/d) for p in ring], col, l)
        if 'y' in f: s.poly3(kind, [(X+p[0], y0, Z+p[1]) for p in reversed(ring)], col, l)
    def lathe(s, kind, x, y, z, prof, seg, col, l=0, a0=0., a1=math.tau, smooth=True, cap=True):
        """turned shape: prof = [(radius, height)...] from bottom to top"""
        b = s.buf(kind); full = abs(a1-a0-math.tau) < 1e-6; n = len(prof); nr = []
        for i in range(n-1): dr, dh = prof[i+1][0]-prof[i][0], prof[i+1][1]-prof[i][1]; k = math.hypot(dr, dh) or 1; nr.append((dh/k, -dr/k))
        A = [a0+(a1-a0)*i/seg for i in range(seg+1)]; cs = [(math.sin(a), math.cos(a)) for a in A]
        for i in range(n-1):
            if math.hypot(prof[i+1][0]-prof[i][0], prof[i+1][1]-prof[i][1]) < 1e-5: continue
            nn = nr[i]; o = len(b.P); m0 = m1 = nn
            if smooth:
                if i > 0 and nr[i-1][0]*nn[0]+nr[i-1][1]*nn[1] > .7: q = (nr[i-1][0]+nn[0], nr[i-1][1]+nn[1]); k = math.hypot(*q); m0 = (q[0]/k, q[1]/k)
                if i < n-2 and nr[i+1][0]*nn[0]+nr[i+1][1]*nn[1] > .7: q = (nr[i+1][0]+nn[0], nr[i+1][1]+nn[1]); k = math.hypot(*q); m1 = (q[0]/k, q[1]/k)
            for (r, h), m in ((prof[i], m0), (prof[i+1], m1)):
                for sn, cn in cs: b.P.append(s.pt((x+r*sn, y+h, z+r*cn))); b.N.append(s.dr((m[0]*sn, m[1], m[0]*cn))); b.C.append(col); b.L.append(l); b.F.append((0., 0.))
            for j in range(seg):
                p, q, u, v = o+j, o+j+1, o+seg+1+j, o+seg+2+j
                if prof[i][0] > 1e-4: b.I += [p, q, v]
                if prof[i+1][0] > 1e-4: b.I += [p, v, u]
        if cap and full:
            for (r, h), up in ((prof[-1], 1), (prof[0], -1)):
                if r > .004 and (up > 0 or cap == 2): ring = [(x+r*sn, y+h, z+r*cn) for sn, cn in cs[:-1]]; s.poly3(kind, ring if up > 0 else ring[::-1], col, l)
    def cyl(s, kind, x, y, z, r, h, seg, col, l=0, cap=True, r1=None): s.lathe(kind, x, y, z, [(r, 0), (r if r1 is None else r1, h)], seg, col, l, cap=cap)
    def tube(s, kind, a, b, r, col, l=0, seg=5, r1=None, cap=False):
        """round bar between two points of the current frame"""
        a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d)
        if L < 1e-5: return
        t = d/L; up = np.array((1., 0, 0)) if abs(t[1]) > .9 else np.array((0, 1., 0)); u = np.cross(t, up); u /= np.linalg.norm(u); v = np.cross(u, t); B = s.buf(kind); o = len(B.P); r1 = r if r1 is None else r1
        for q, R in ((a, r), (b, r1)):
            for i in range(seg+1): w = math.tau*i/seg; n = u*math.cos(w)+v*math.sin(w); B.P.append(s.pt(q+n*R)); B.N.append(s.dr(n)); B.C.append(col); B.L.append(l); B.F.append((0., 0.))
        for i in range(seg): p, q, m, k = o+i, o+i+1, o+seg+1+i, o+seg+2+i; B.I += [p, k, q, p, m, k]
        if cap:
            for q, R, sg in ((a, r, 1), (b, r1, -1)):
                ring = [q+(u*math.cos(math.tau*i/seg)+v*math.sin(math.tau*i/seg))*R for i in range(seg)]; s.poly3(kind, ring[::sg], col, l)
    def path(s, kind, pts, r, col, l=0, seg=5):
        for a, b in zip(pts, pts[1:]): s.tube(kind, a, b, r, col, l, seg)
    def flat(s, kind, p, y, col, l=0, up=True, f=None):
        """horizontal polygon: shapely polygon in frame x, z ; y number or function(x,z)"""
        for q in polys(p):
            v, t = tri2(q); Y = y if callable(y) else (lambda a, b: y); pts = [(a, Y(a, b), b) for a, b in v]; idx = [(i, k, j) for i, j, k in t] if up else t
            s.poly3(kind, pts, col, l, None if callable(y) else (0, 1, 0) if up else (0, -1, 0), idx) if not callable(y) else s.mesh(kind, pts, idx, col, l)
    def mesh(s, kind, pts, idx, col, l=0):
        """indexed smooth mesh with area weighted normals"""
        b = s.buf(kind); q = np.array([s.pt(p) for p in pts]); N = np.zeros_like(q); I = np.array(idx)
        fn = np.cross(q[I[:, 1]]-q[I[:, 0]], q[I[:, 2]]-q[I[:, 0]])
        for k in range(3): np.add.at(N, I[:, k], fn)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); o = len(b.P); b.P += [tuple(v) for v in q]; b.N += [tuple(v) for v in N]; b.C += col if isinstance(col, list) else [col]*len(q); b.L += [l]*len(q); b.F += [(0., 0.)]*len(q); b.I += [int(o+i) for i in I.reshape(-1)]
    def wallpoly(s, kind, p, col, l=0, z=0., back=False, f=None):
        """polygon in wall coordinates (x, y) at depth z"""
        for q in polys(p):
            v, t = tri2(q); s.poly3(kind, [(a, b, z) for a, b in v], col, l, (0, 0, -1 if back else 1), [(i, k, j) for i, j, k in t] if back else t, [f(a, b) for a, b in v] if f else None)
    def prism(s, kind, p, y0, y1, col, l=0, top=True, bottom=False, ctop=None, ltop=None):
        """upright walls of a shapely polygon in frame x, z plus a flat top"""
        for q in polys(p):
            for r, inner in [(q.exterior, 0)]+[(h, 1) for h in q.interiors]:
                c = list(r.coords)[:-1]; ar = sum(c[i][0]*c[(i+1) % len(c)][1]-c[(i+1) % len(c)][0]*c[i][1] for i in range(len(c)))
                if (ar < 0) != bool(inner): c = c[::-1]                       # x,z plane is mirrored: walk so that outside is on the right
                for a, b in zip(c, c[1:]+c[:1]): s.quad(kind, (b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), col, l)
            if top: s.flat(kind, q, y1, ctop or col, l if ltop is None else ltop)
            if bottom: s.flat(kind, q, y0, col, l, up=False)
    # ---- things to touch
    def solid(s, x0, y0, z0, x1, y1, z1):
        """collision box of the current frame"""
        c = s.pt(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); y = s.yaw; s.col.append(dict(c=[round(v, 3) for v in c], h=[round(max(.02, abs(x1-x0)/2), 3), round(max(.02, abs(y1-y0)/2), 3), round(max(.02, abs(z1-z0)/2), 3)], **({'yaw': round(y, 4)} if abs(y) > 1e-4 else {})))
    def cface(s, pts, idx=None):
        """collision triangles (both sides count)"""
        o = len(s.cp); s.cp += [s.pt(p) for p in pts]
        for t in idx or [(0, i, i+1) for i in range(1, len(pts)-1)]: s.ci += [o+t[0], o+t[1], o+t[2]]
    def cflat(s, p, y):
        for q in polys(p): v, t = tri2(q); Y = y if callable(y) else (lambda a, b: y); s.cface([(a, Y(a, b), b) for a, b in v], [(i, k, j) for i, j, k in t])
    def spot(s, kind, x, y, z, yaw=0., **k): p = s.pt((x, y, z)); a = (yaw+s.yaw+math.pi) % math.tau-math.pi; d = dict(kind=kind, x=round(p[0], 2), y=round(p[1], 2), z=round(p[2], 2), yaw=round(a, 3), **k); s.spots.append(d); return d
    def zone(s, name, x0, y0, z0, x1, y1, z1, indoor=True, **k):
        """box in model axes: turned by the nearest quarter turn, so that it does not reach through the walls of a slightly turned house"""
        X, Y, Z = s.pt(((x0+x1)/2, y0, (z0+z1)/2)); hx, hz = abs(x1-x0)/2, abs(z1-z0)/2; hx, hz = (hz, hx) if abs(math.sin(s.yaw)) > .7071 else (hx, hz); a = np.array([(X-hx, Y, Z-hz), (X+hx, Y+y1-y0, Z+hz)]); s.zones.append(dict(name=name, box=[round(float(v), 2) for v in (*a.min(0), *a.max(0))], indoor=indoor, **k))
    def node(s, x, y, z): s.nodes.append([round(v, 2) for v in s.pt((x, y, z))]); return len(s.nodes)-1
    def link(s, *a):
        for i, j in zip(a, a[1:]): s.links.append([i, j])
    def free(s, p, q, r=.32):
        """True if a body of radius r can walk straight from p to q (x, z of the current frame, floor at y = 0) without touching a collision box"""
        a, b = s.pt((p[0], 0, p[1])), s.pt((q[0], 0, q[1])); L = LineString([(a[0], a[2]), (b[0], b[2])]).buffer(r); d = math.dist((a[0], a[2]), (b[0], b[2]))/2
        for c in s.col:
            x, y, z = c['c']; h = c['h']
            if y+h[1] < a[1]+.25 or y-h[1] > a[1]+1.7 or math.hypot(x-(a[0]+b[0])/2, z-(a[2]+b[2])/2) > d+math.hypot(h[0], h[2])+r: continue
            w = c.get('yaw', 0); C, S = math.cos(w), math.sin(w)
            if L.intersects(Polygon([(x+u*C+v*S, z-u*S+v*C) for u, v in ((h[0], h[2]), (-h[0], h[2]), (-h[0], -h[2]), (h[0], -h[2]))])): return False
        return True
    def count(s): return {k: len(b.I)//3 for k, b in s.parts.items()}
    # ---- ground
    def drape(s, kind, p, h, col, l, skirt=0.):
        """surface lying h above the real terrain: cut along the terrain triangles so that it never floats or sinks. p in model x, z (no frame)"""
        import terrain as te
        ox, oy, oz = s.origin; q = shapely.transform(p, lambda a: np.stack([a[:, 0]+ox, oy-a[:, 1]], 1)); C = te.CELL; x0, y0, x1, y1 = q.bounds
        for i in range(math.floor((x0-te.X0)/C), math.floor((x1-te.X0)/C)+1):
            for j in range(math.floor((y0-te.Y0)/C), math.floor((y1-te.Y0)/C)+1):
                X, Y = te.X0+i*C, te.Y0+j*C
                for t in (((X, Y), (X+C, Y), (X, Y+C)), ((X+C, Y), (X+C, Y+C), (X, Y+C))):
                    for g in polys(Polygon(t).intersection(q), 1e-3):
                        v, ix = tri2(g); a, b, c = [(u[0], u[1], T(*u)) for u in t]; det = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
                        gx = ((b[2]-a[2])*(c[1]-a[1])-(c[2]-a[2])*(b[1]-a[1]))/det; gy = ((c[2]-a[2])*(b[0]-a[0])-(b[2]-a[2])*(c[0]-a[0]))/det; H = lambda x, y: a[2]+gx*(x-a[0])+gy*(y-a[1])
                        pts = [(x-ox, H(x, y)+h+s.lift-oz, oy-y) for x, y in v]; s.poly3(kind, pts, col, l, None, ix)
        if skirt:
            for g in polys(p):
                for r, inner in [(g.exterior, 0)]+[(k, 1) for k in g.interiors]:
                    c = list(shapely.segmentize(r, 6.).coords)[:-1]; ar = sum(c[i][0]*c[(i+1) % len(c)][1]-c[(i+1) % len(c)][0]*c[i][1] for i in range(len(c)))
                    if (ar < 0) != bool(inner): c = c[::-1]
                    for a, b in zip(c, c[1:]+c[:1]): ya, yb = s.gy(*a)+h, s.gy(*b)+h; s.quad(kind, (b[0], yb-skirt, b[1]), (a[0], ya-skirt, a[1]), (a[0], ya, a[1]), (b[0], yb, b[1]), col, l)
    def gy(s, x, z): return T(x+s.origin[0], s.origin[1]-z)+s.lift-s.origin[2]       # height of the pavement at model x, z
    # ---- output
    def write(s, path=None, extra=None):
        order = sorted(s.parts.items(), key=lambda t: (t[0][1] != 'facade', t[0][0], t[0][1])); P = []; N = []; C = []; L = []; F = []; I = []; out = []; v0 = i0 = 0
        for (g, kind), b in order:
            if not b.I: continue
            # split parts that do not fit into 16 bit indices, merge equal corners
            for nm, (p, n, c, l, f, ix) in s._chunks(g, b):
                d = dict(name=nm, kind=kind, v0=v0, v=len(p), i0=i0, i=len(ix)); d.update({k: v for k, v in s.opt.get(g, {}).items() if v is not None}); out.append(d); P.append(p); N.append(n); C.append(c); L.append(l); I.append(ix); v0 += len(p); i0 += len(ix)
                if kind == 'facade': F.append(f)
        meta = dict(id=s.id, origin=[round(float(v), 3) for v in s.origin], replaces=s.replaces, parts=out, zones=s.zones, spots=s.spots, walk=dict(nodes=s.nodes, links=s.links), colliders=s.col, **s.meta); meta.update(extra or {})
        P = np.concatenate(P)
        if np.abs(P).max() > 32767: raise ValueError('more than 327 m from the origin')
        bufs = dict(p=P, n=np.concatenate(N), c=np.concatenate(C), l=np.concatenate(L), f=np.concatenate(F) if F else np.zeros((1, 2), np.int16), ix=np.concatenate(I).astype(np.uint16))                                     # every part has fewer than 65536 corners
        if s.ci: bufs['cp'] = np.array(s.cp, np.float32); bufs['ci'] = np.array(s.ci, np.uint32)
        path = path or os.path.join(OUT, s.id+'.pack.json'); tmp = path+'.tmp'; write_pack(tmp, meta, bufs); os.replace(tmp, path)
        print(s.id, 'triangles', i0//3, 'vertices', v0, 'parts', len(out), 'size %.2f MB' % (os.path.getsize(path)/1e6), 'spots', len(s.spots), 'colliders', len(s.col), 'collision tris', len(s.ci)//3); return meta
    def _chunks(s, g, b):
        P = np.round(np.array(b.P, float)*100); N = np.round(np.array(b.N, float)*127); C = np.clip(np.round(np.array(b.C, float)*255), 0, 255); L = np.array(b.L, float); F = np.round(np.array(b.F, float)*256); I = np.array(b.I, np.int64).reshape(-1, 3)
        a, c, d = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; I = I[np.linalg.norm(np.cross(c-a, d-a), axis=1) > .5]           # drop triangles that vanish at 1 cm
        K = np.concatenate([P, N, C, L[:, None], F], 1).astype(np.int32); used = np.unique(I); u, inv = np.unique(K[used], axis=0, return_inverse=True); inv = inv.reshape(-1); m = np.zeros(len(K), np.int64); m[used] = inv; I = m[I]; k = 0
        while len(I):
            if len(u) <= 65000: J, I = I, I[:0]
            else:                                                     # first triangles whose corners fit
                seen = np.zeros(len(u), bool); lim = len(I); lo, hi = 1, len(I)
                while lo < hi:
                    mid = (lo+hi+1)//2
                    if len(np.unique(I[:mid])) <= 65000: lo = mid
                    else: hi = mid-1
                J, I = I[:lo], I[lo:]
            w, j = np.unique(J, return_inverse=True); q = u[w]; yield (g if k == 0 else f'{g}_{k}'), (q[:, :3].astype(np.int16), q[:, 3:6].astype(np.int8), q[:, 6:9].astype(np.uint8), q[:, 9].astype(np.uint8), q[:, 10:12].astype(np.int16), j.reshape(-1)); k += 1
def index_add(*ids):
    """add ids to index.json and keep whatever other people added"""
    f = os.path.join(OUT, 'index.json'); a = json.load(open(f)) if os.path.exists(f) else []
    b = a+[i for i in ids if i not in a]
    if b != a or not os.path.exists(f): open(f+'.tmp', 'w').write(json.dumps(b)); os.replace(f+'.tmp', f)
    return b
