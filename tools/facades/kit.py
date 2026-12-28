"""kit.py - geometry core of the facade kit (contract: docs/FACADES.md). Deterministic, plain Python + numpy + shapely + a small C ray caster.

AXES       metres. +X = to the RIGHT seen from outside, +Y up, +Z out of the wall. The wall is the plane z = 0 (roof and street parts: the ground is y = 0).
MODULE     @mod('ac_split_a', kind='wall', tint='none', tags=['ac'])            kind: wall | balcony | roof | ground | front (wall + ground)
           def ac_split_a(g): ...        called twice: g.hi True = LOD0 (near), False = LOD1 (far, at most a quarter of the triangles; bevels disappear by themselves)
MATERIAL   M(layer, '#rrggbb', t=0, var=.03)     layer of assets/tex/mat.json or MATT SATIN METAL CHROME GLASS LAMP; the colour is what one should SEE (sRGB, average of the
           textured surface; ROOM = surface of a room behind glass, shaded by g.lamps). Stored as linear multiplier / 255 like everywhere in the game. t=1 wall colour (tint 'paint') or free colour (tint 'free'), t=2 trim colour.
SHAPES     g.box(m, x0,y0,z0, x1,y1,z1, b)  chamfered box with rounded shading; skip='z' leaves faces out (xXyYzZ = low/high side)
           g.bar(m, p, q, w, h, b)  g.rod(m, p, q, r, n)  g.tube(m, path, r, n)  g.ext(m, profile, a0, a1, axis)  g.sweep(m, profile, path)  g.lathe(m, x,y,z, profile, n, axis)
           g.cyl(m, x,y,z, r, h, n)  g.plate(m, polygon, z0, z1)  g.quad(m, a,b,c,d, nu, nv)  g.slats(...)  g.cloth(...)  g.leaves(...)     with g.at(x,y,z, ry=..): local frame
"""
import os, sys, math, ctypes, subprocess, tempfile, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox
from shapely.ops import unary_union
import mapbox_earcut as earcut
pi, sin, cos, tan, hypot, rad, sqrt = math.pi, math.sin, math.cos, math.tan, math.hypot, math.radians, math.sqrt
MATT, SATIN, METAL, CHROME, GLASS, LAMP, ROOM = 200, 201, 202, 203, 204, 205, 206

# ------------------------------------------------------------------ colour
def lin(v): v = v/255.; return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
def srgb(v): v = max(0., v); return (v*12.92 if v <= .0031308 else 1.055*v**(1/2.4)-.055)*255.
def hexc(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)
MEAN = {0:(91,90,88), 1:(100,98,95), 2:(147,143,135), 3:(154,133,116), 4:(205,192,167), 5:(189,170,138), 6:(84,97,47), 7:(115,93,67), 8:(168,163,152), 9:(224,220,213), 10:(205,203,197), 11:(156,106,86), 12:(144,127,106), 13:(182,175,161), 14:(213,202,181), 15:(170,130,86), 16:(94,27,30), 17:(218,218,214), 18:(180,167,142), 19:(132,124,111), 20:(161,161,160), 21:(56,77,35), 22:(123,113,98), 23:(208,203,190), 24:(151,141,126), 25:(150,100,78), 26:(193,192,190), 27:(38,39,41), 28:(156,111,93), 29:(220,219,213), 30:(139,106,77), 31:(165,136,103)}
GREY = .80     # share of the colour that is kept
class Mat:
    __slots__ = ('l', 'c', 't', 'var', 'dust', 'see', 'occ', 'dark')
    def __init__(s, l, see='#ffffff', t=0, var=.03, dust=None, occ=1., dark=.0):
        s.l, s.t, s.var, s.occ, s.see, s.dark = l, t, var, occ, hexc(see), dark; s.dust = (.10 if l in (METAL, CHROME, GLASS) else 0 if l == ROOM else .20) if dust is None else dust
        g = .30*s.see[0]+.55*s.see[1]+.15*s.see[2]; q = [g+(v-g)*(1 if s.see == MEAN.get(l) else GREY) for v in s.see]
        base = [lin(v) for v in MEAN[l]] if l < 200 else [1., 1., 1.]; s.c = np.array([min(1., lin(v)/b) for v, b in zip(q, base)])
    def k(s, f, **o):
        """the same surface, f times as bright"""
        m = Mat.__new__(Mat); [setattr(m, a, getattr(s, a)) for a in Mat.__slots__]; m.c = np.minimum(1., s.c*f); [setattr(m, a, v) for a, v in o.items()]; return m
    def see_(s, c): return Mat(s.l, c, s.t, s.var, s.dust, s.occ)
def M(l, see='#ffffff', t=0, var=.03, **o): return Mat(l, see, t, var, **o)
DUST = np.array([lin(v) for v in (178, 164, 140)])

# ------------------------------------------------------------------ plan helpers
def unit(v): v = np.asarray(v, float); return v/(np.linalg.norm(v) or 1.)
def arc(x, y, r, a0, a1, n): return [(x+r*cos(a0+(a1-a0)*i/n), y+r*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def circle(x, y, r, n=24): return Polygon(arc(x, y, r, 0, 2*pi, n)[:-1])
def rrect(x0, y0, x1, y1, r, n=3):
    """rectangle with round corners, counter-clockwise points"""
    return arc(x1-r, y1-r, r, 0, pi/2, n)+arc(x0+r, y1-r, r, pi/2, pi, n)+arc(x0+r, y0+r, r, pi, 1.5*pi, n)+arc(x1-r, y0+r, r, 1.5*pi, 2*pi, n)
def chamfer(x0, y0, x1, y1, b, sides=(1, 1, 1, 1)):
    """rectangle profile with cut corners (order: x0y0, x1y0, x1y1, x0y1), counter-clockwise"""
    o = []
    for (x, y, dx, dy), k in zip(((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1)), sides):
        if not k or b <= 0: o.append((x, y)); continue
        a, c = (x+dx*b, y), (x, y+dy*b); o += [c, a] if dx*dy > 0 else [a, c]
    return o
def fillet(path, r, k=4):
    """rounds the corners of a line in space"""
    P = [np.array(p, float) for p in path]; O = [P[0]]
    for i in range(1, len(P)-1):
        a, b, c = P[i-1], P[i], P[i+1]; u, v = unit(a-b), unit(c-b); f = math.acos(max(-1, min(1, float(u@v))))
        if f > pi-.05 or r <= 0: O.append(b); continue
        t = min(r/tan(f/2), .49*np.linalg.norm(a-b), .49*np.linalg.norm(c-b)); q = t*tan(f/2); m = unit(u+v); z = b+m*(q/sin(f/2)); s, e = b+u*t, b+v*t; w = pi-f; A, B = unit(s-z), unit(e-z)
        for j in range(k+1): h = j/k; O.append(z+q*(sin((1-h)*w)*A+sin(h*w)*B)/sin(w))
    return O+[P[-1]]
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > 1e-7 else []
    return [p for q in getattr(g, 'geoms', []) for p in polys(q)]
def triangulate(p):
    p = shapely.geometry.polygon.orient(p, 1.); R = [np.array(p.exterior.coords)[:-1, :2]]+[np.array(h.coords)[:-1, :2] for h in p.interiors]; v = np.concatenate(R)
    t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3).astype(int)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); f = ar < 0; t[f] = t[f][:, ::-1]; return v, t[np.abs(ar) > 1e-9]

class _At:
    def __init__(s, g, m): s.g, s.m = g, m
    def __enter__(s): s.g.X.append(s.g.X[-1] @ s.m); return s.g
    def __exit__(s, *a): s.g.X.pop()
def rotm(rx=0, ry=0, rz=0):
    a = np.array([[1, 0, 0], [0, cos(rx), -sin(rx)], [0, sin(rx), cos(rx)]]); b = np.array([[cos(ry), 0, sin(ry)], [0, 1, 0], [-sin(ry), 0, cos(ry)]]); c = np.array([[cos(rz), -sin(rz), 0], [sin(rz), cos(rz), 0], [0, 0, 1]]); return b @ a @ c

# ------------------------------------------------------------------ builder
class G:
    def __init__(s, lod, seed):
        s.lod, s.hi, s.lo, s.r = lod, lod == 0, lod > 0, np.random.default_rng(seed); s.X = [np.eye(4)]; s.V, s.N, s.C, s.A, s.I, s.n = [], [], [], [], [], 0; s.mark = 0; s.lamps, s.amb = [], .42
    def at(s, x=0., y=0., z=0., ry=0., rx=0., rz=0., s_=1.):
        m = np.eye(4); m[:3, :3] = rotm(rx, ry, rz) @ np.diag([s_]*3 if np.isscalar(s_) else s_); m[:3, 3] = (x, y, z); return _At(s, m)
    def mirror(s): m = np.diag([-1., 1., 1., 1.]); return _At(s, m)
    def seg(s, k, lo=None): return k if s.hi else (lo if lo is not None else max(3, k//2))
    def j(s, a): return float(s.r.uniform(-a, a))
    # ------------------------------------------------------ lowest level
    def mesh(s, m, V, N, I, tone=None, col=None):
        """vertices, normals, triangles (counter-clockwise from outside); tone = brightness of the piece, col = brightness (or colour) per vertex"""
        V = np.asarray(V, float).reshape(-1, 3); N = np.broadcast_to(np.asarray(N, float).reshape(-1, 3), V.shape); I = np.asarray(I, int).reshape(-1, 3); X = s.X[-1]; R = X[:3, :3]
        V = V @ R.T+X[:3, 3]; N = N @ np.linalg.inv(R); L = np.linalg.norm(N, axis=1, keepdims=True); N = N/np.where(L > 1e-9, L, 1)
        if np.linalg.det(R) < 0: I = I[:, ::-1]
        k = (1+s.j(m.var)) if tone is None else tone; c = np.tile(m.c*k, (len(V), 1))
        if col is not None: q = np.asarray(col, float); c = c*(q.reshape(-1, 1) if q.ndim == 1 else q)
        if m.l == ROOM and s.lamps:      # rooms behind glass: light and shade of their own lamps, (x, y, z, strength)
            e = np.full(len(V), s.amb)
            for x, y, z, p in s.lamps: d = np.array((x, y, z))-V; r = (d*d).sum(1); e += (1.35 if s.hi else 1.9)*p*np.maximum(0, (d*N).sum(1)/np.sqrt(r+1e-6))/(r+.25)
            c = c*np.minimum(1.35, e)[:, None]
        if m.dust: d = np.clip(N[:, 1:2], 0, 1)**2*m.dust; base = np.array([lin(v) for v in MEAN[m.l]]) if m.l < 200 else np.ones(3); dc = np.minimum(1., DUST/base); lum = c.mean(1, keepdims=True); c = c*(1-d)+(dc*.55+lum*.45)*d
        s.V.append(V); s.N.append(N); s.C.append(np.clip(c, 0, 1)); s.A.append(np.tile([m.l, m.t, m.occ], (len(V), 1))); s.I.append(I+s.n); s.n += len(V)
    def quad(s, m, a, b, c, d, nu=1, nv=1, n=None, two=False, tone=None, col=None):
        """a b c d counter-clockwise seen from the front; nu x nv cells for baked shade"""
        a, b, c, d = [np.asarray(p, float) for p in (a, b, c, d)]
        if s.lo: nu = nv = 1
        if n is None: n = np.cross(c-a, d-b)
        k = 1+s.j(m.var) if tone is None else tone; W = nu+1; V = [(a+(b-a)*i/nu)*(1-j/nv)+(d+(c-d)*i/nu)*(j/nv) for j in range(nv+1) for i in range(W)]; I = [t for j in range(nv) for i in range(nu) for t in ((j*W+i, j*W+i+1, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+W+i))]
        s.mesh(m, V, n, I, k, col)
        if two: s.mesh(m, V, -np.asarray(n), [t[::-1] for t in I], k, col)
    def poly(s, m, pts, n=None, tone=None, col=None):
        """flat convex polygon in space"""
        P = [np.asarray(p, float) for p in pts]
        if n is None: n = sum(np.cross(P[i]-P[0], P[i+1]-P[0]) for i in range(1, len(P)-1))
        s.mesh(m, P, n, [(0, i, i+1) for i in range(1, len(P)-1)], tone, col)
    # ------------------------------------------------------ boxes and bars
    def box(s, m, x0, y0, z0, x1, y1, z1, b=0., skip='', cell=0., tone=None):
        """skip: x X y Y z Z = left right bottom top back front face. b = chamfer (shaded round). cell = subdivide large faces for baked shade"""
        lo, hi = [x0, y0, z0], [x1, y1, z1]; b = 0. if s.lo else min(b, .45*min(hi[k]-lo[k] for k in range(3))); on = [[('xyz'[a] not in skip), ('XYZ'[a] not in skip)] for a in range(3)]; k = 1+s.j(m.var) if tone is None else tone
        def P(face, sd, c):   # vertex of the main face (axis `face`, side sd) at corner c
            p = [0, 0, 0]
            for a in range(3):
                e = (lo, hi)[c[a]][a]
                if a != face and on[a][c[a]] and b: e += b*(1-2*c[a])
                p[a] = e
            return p
        V, N, I = [], [], []; ix = {}
        for a in range(3):
            u, v = (a+1) % 3, (a+2) % 3
            for sd in (0, 1):
                if not on[a][sd]: continue
                n = [0, 0, 0]; n[a] = 2*sd-1; q = []
                for cu, cv in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[a] = sd; c[u] = cu; c[v] = cv; ix[a, tuple(c)] = len(V); q.append(len(V)); V.append(P(a, sd, c)); N.append(n)
                if not sd: q = q[::-1]
                if cell and s.hi:
                    A, B, C, D = [np.array(V[i], float) for i in q]; nu = max(1, round(np.linalg.norm(B-A)/cell)); nv = max(1, round(np.linalg.norm(D-A)/cell))
                    if nu*nv > 1: s.quad(m, A, B, C, D, nu, nv, n, tone=k); continue
                I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        if b:
            for a in range(3):          # edges parallel to axis a
                u, v = (a+1) % 3, (a+2) % 3
                for su in (0, 1):
                    for sv in (0, 1):
                        if not (on[u][su] and on[v][sv]): continue
                        c0, c1 = [0, 0, 0], [0, 0, 0]; c0[u] = c1[u] = su; c0[v] = c1[v] = sv; c1[a] = 1; q = [ix[u, tuple(c0)], ix[u, tuple(c1)], ix[v, tuple(c1)], ix[v, tuple(c0)]]
                        if (su+sv) % 2 == 0: q = q[::-1]
                        I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            for c in np.ndindex(2, 2, 2):
                if all(on[a][c[a]] for a in range(3)): t = [ix[0, c], ix[1, c], ix[2, c]]; I.append(tuple(t if sum(c) % 2 else t[::-1]))
        s.mesh(m, V, N, I, k)
    def cbox(s, m, x, y, z, w, h, d, b=0., skip='', **o): s.box(m, x-w/2, y, z-d/2, x+w/2, y+h, z+d/2, b, skip, **o)
    def frame_of(s, p, q, up=(0, 1, 0)):
        t = unit(np.asarray(q, float)-np.asarray(p, float)); up = np.asarray(up, float)
        if abs(t @ up) > .98: up = np.array([0., 0., 1.]) if abs(t[2]) < .9 else np.array([1., 0., 0.])
        r = unit(np.cross(up, t)); return t, r, np.cross(t, r)
    def bar(s, m, p, q, w, h, b=0., caps=True, up=(0, 1, 0), tone=None):
        """rectangular bar from p to q (middle of the section), w across, h along `up`"""
        t, r, v = s.frame_of(p, q, up); L = np.linalg.norm(np.asarray(q, float)-np.asarray(p, float)); X = np.eye(4); X[:3, 0], X[:3, 1], X[:3, 2], X[:3, 3] = r, v, t, p
        with _At(s, X): s.ext(m, chamfer(-w/2, -h/2, w/2, h/2, 0 if s.lo else b), 0, L, 'z', caps=(caps, caps) if isinstance(caps, bool) else caps, tone=tone)
    # ------------------------------------------------------ profiles
    @staticmethod
    def segs(prof, closed, crease=50.):
        """per segment: end points and shading normals (long flat pieces win over short bevels)"""
        P = [np.asarray(p, float) for p in prof]; n = len(P); K = range(n if closed else n-1); d = [P[(k+1) % n]-P[k] for k in K]; L = [max(1e-9, np.linalg.norm(q)) for q in d]; nn = [np.array([q[1], -q[0]])/l for q, l in zip(d, L)]; o = []; c = cos(rad(crease))+1e-6
        def join(i, j):
            if nn[i] @ nn[j] < c: return None
            q = nn[i]*L[i]**2+nn[j]*L[j]**2; return q/(np.linalg.norm(q) or 1)
        for k in K:
            a = join(k-1, k) if (closed or k > 0) else None; b = join(k, (k+1) % n) if (closed or k < n-2) else None; o.append((P[k], P[(k+1) % n], nn[k] if a is None else a, nn[k] if b is None else b))
        return o
    AX = {'x': ((1, 2, 0)), 'y': ((2, 0, 1)), 'z': ((0, 1, 2))}
    @staticmethod
    def coarse(prof, closed, e=.024):
        """profile for LOD1: short bevels become plain corners"""
        P = [np.asarray(p, float) for p in prof]; k = 0
        while len(P) > 4 and k < len(P):
            n = len(P); a, b, c, d = P[k-1], P[k], P[(k+1) % n], P[(k+2) % n]
            if (closed or 0 < k < n-2) and np.linalg.norm(c-b) < e and np.linalg.norm(b-a) >= np.linalg.norm(c-b) and np.linalg.norm(d-c) >= np.linalg.norm(c-b):
                u, v = b-a, c-d; q = u[0]*v[1]-u[1]*v[0]
                if abs(q) > .2*np.linalg.norm(u)*np.linalg.norm(v):
                    t = ((d[0]-a[0])*v[1]-(d[1]-a[1])*v[0])/q; x = a+u*t
                    if np.linalg.norm(x-b) < 2*e: P[k] = x; del P[(k+1) % n]; k = max(0, k-1) if (k+1) % n else 0; continue
            k += 1
        return P
    def ext(s, m, prof, a0, a1, axis='x', closed=True, caps=(True, True), crease=50., tone=None, cuts=1, skip=(), col=None):
        """extrudes a profile. axis x: points (y, z); axis y: (z, x); axis z: (x, y). Closed profiles: any direction. Open ones: outside is on the right of the direction of travel"""
        if closed:
            q = np.asarray(prof, float); ar = sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))
            if ar < 0: prof = list(prof)[::-1]
        if s.lo and not skip: prof = s.coarse(prof, closed)
        iu, iv, iw = s.AX[axis]; k = 1+s.j(m.var) if tone is None else tone; V, N, I, C = [], [], [], []; cuts = 1 if s.lo else cuts
        def pt(p, w): o = [0, 0, 0]; o[iu], o[iv], o[iw] = p[0], p[1], w; return o
        for i, (a, b, na, nb) in enumerate(s.segs(prof, closed, crease)):
            if i in skip: continue
            for e in range(cuts+1): w = a0+(a1-a0)*e/cuts; o = len(V); V += [pt(a, w), pt(b, w)]; N += [pt(na, 0), pt(nb, 0)]; I += [(o-2, o-1, o+1), (o-2, o+1, o)] if e else []; C += [col(p, w) for p in (a, b)] if col else []
        s.mesh(m, V, N, I, k, C or None)
        if closed and any(caps):
            v, t = triangulate(Polygon(prof))
            for on, w, sg in ((caps[0], a0, -1), (caps[1], a1, 1)):
                if on: s.mesh(m, [pt(p, w) for p in v], pt((0, 0), sg), t if sg > 0 else t[:, ::-1], k)
    def sweep(s, m, prof, path, closed=True, loop=False, caps=(True, True), crease=50., turn=35., tone=None, skip=(), y=0.):
        """profile (out, up) along a plan path [(x, z)..] listed from left to right seen from outside. Bends below `turn` degrees are shaded smooth"""
        if closed:
            q = np.asarray(prof, float); ar = sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q)))
            if ar < 0: prof = list(prof)[::-1]
        if s.lo and not skip: prof = s.coarse(prof, closed)
        P = [np.asarray(p, float) for p in path]; n = len(P); J = range(n if loop else n-1); D = [unit(P[(j+1) % n]-P[j]) for j in J]; O = [np.array([-d[1], d[0]]) for d in D]; k = 1+s.j(m.var) if tone is None else tone; ct = cos(rad(turn))
        def miter(j):
            a, b = O[j-1] if (loop or j > 0) else O[j], O[j % len(O)] if (loop or j < n-1) else O[j-1]; q = a+b; return q/max(.2, 1+a @ b)
        def outs(j, e):    # shading direction at the start (e=0) or end of path piece j
            v = j+e
            if not loop and (v == 0 or v == n-1): return O[j]
            a, b = O[(v-1) % len(O)], O[v % len(O)]; return unit(a+b) if a @ b > ct else O[j]
        V, N, I = [], [], []; W = [miter(j) for j in range(n)]
        for i, (a, b, na, nb) in enumerate(s.segs(prof, closed, crease)):
            if i in skip: continue
            for j in J:
                o = len(V); j2 = (j+1) % n
                for q, nq, v, e in ((a, na, j, 0), (b, nb, j, 0), (b, nb, j2, 1), (a, na, j2, 1)): w = P[v]+W[v]*q[0]; d = outs(j, e)*nq[0]; V.append((w[0], y+q[1], w[1])); N.append((d[0], nq[1], d[1]))
                I += [(o, o+2, o+1), (o, o+3, o+2)]
        s.mesh(m, V, N, I, k)
        if closed and not loop and any(caps):
            v, t = triangulate(Polygon(prof))
            for on, j, sg in ((caps[0], 0, -1), (caps[1], n-1, 1)):
                if on: d = D[0 if sg < 0 else -1]*sg; s.mesh(m, [(P[j][0]+W[j][0]*p[0], y+p[1], P[j][1]+W[j][1]*p[0]) for p in v], (d[0], 0, d[1]), t[:, ::-1] if sg > 0 else t, k)
    def tube(s, m, path, r, n=8, caps=False, closed=False, tone=None, flat=1.):
        """round pipe along a line in space (n sides at LOD0); flat < 1 squashes it"""
        P = [np.asarray(p, float) for p in path]; N0 = len(P); n = s.seg(n, max(3, min(4, n//2))); V, N, I = [], [], []; prev = None; k = 1+s.j(m.var) if tone is None else tone
        for i in range(N0):
            a, b = P[i-1] if (i or closed) else P[i], P[(i+1) % N0] if (i < N0-1 or closed) else P[i]; t = unit(b-a); c = 1.
            if (i or closed) and (i < N0-1 or closed): c = max(.45, float(t @ unit(b-P[i])))
            u = prev if prev is not None else (np.array([0., 1., 0.]) if abs(t[1]) < .9 else np.array([1., 0., 0.])); u = unit(u-t*(u @ t)); prev = u; w = np.cross(t, u); R = r[i] if hasattr(r, '__len__') else r
            for j in range(n): f = 2*pi*(j+.5)/n; d = u*cos(f)*flat+w*sin(f); V.append(P[i]+d*R/c**.5); N.append(u*cos(f)+w*sin(f)*flat)
        for i in range(N0 if closed else N0-1):
            for j in range(n): a, b, c, d = i*n+j, i*n+(j+1) % n, ((i+1) % N0)*n+(j+1) % n, ((i+1) % N0)*n+j; I += [(a, b, c), (a, c, d)]
        s.mesh(m, V, N, I, k)
        if caps and not closed: s.poly(m, V[:n][::-1], tone=k); s.poly(m, V[-n:], tone=k)
    def rod(s, m, p, q, r, n=8, caps=False, **o): s.tube(m, [p, q], r, n, caps, **o)
    def lathe(s, m, x, y, z, prof, n=16, axis='y', crease=40., a0=0., a1=2*pi, tone=None, caps=True):
        """turns a profile [(radius, height)..] listed from bottom to top; axis y up, z out of the wall, x sideways"""
        n = s.seg(n); full = abs(a1-a0-2*pi) < 1e-6; k = 1+s.j(m.var) if tone is None else tone; V, N, I = [], [], []
        def pt(r, h, f): c, q = r*cos(f), r*sin(f); return (c, h, -q) if axis == 'y' else (c, q, h) if axis == 'z' else (h, c, q)
        o_ = np.array((x, y, z), float)
        for a, b, na, nb in s.segs(prof, False, crease):
            o = len(V); W = n+1
            for q, nq in ((a, na), (b, nb)):
                for j in range(W): f = a0+(a1-a0)*j/n; V.append(o_+pt(q[0], q[1], f)); N.append(np.array(pt(nq[0], 0, f))+np.array(pt(0, nq[1], f)))
            for j in range(n):
                if a[0] > 1e-6: I.append((o+j, o+j+1, o+W+j+1))
                if b[0] > 1e-6: I.append((o+j, o+W+j+1, o+W+j))
        s.mesh(m, V, N, I, k)
    def cyl(s, m, x, y, z, r, h, n=16, b=0., axis='y', top=True, bottom=False, r2=None, tone=None):
        r2 = r if r2 is None else r2; b = 0 if s.lo else b; p = ([(0, 0)] if bottom else [])+([(r-b, 0), (r, b)] if b and bottom else [(r, 0)])+([(r2, h-b), (r2-b, h)] if b and top else [(r2, h)])+([(0, h)] if top else []); s.lathe(m, x, y, z, p, n, axis, tone=tone)
    # ------------------------------------------------------ plates in the plane of the wall
    def plate(s, m, poly, z0, z1, b=0., back=False, side=None, tone=None, front=True, col=None, bh=None):
        """shapely polygon (holes allowed) in x, y, from z0 to z1, front face at z1; b = chamfer of the outline, bh = of the holes"""
        b = 0 if s.lo else b; b0 = b; bh = b if bh is None or s.lo else bh; k = 1+s.j(m.var) if tone is None else tone
        for p in polys(poly):
            p = shapely.geometry.polygon.orient(p, 1.); b = b0; inn = p.buffer(-b, join_style=2) if b else p
            if b and bh != b: inn = Polygon(Polygon(p.exterior).buffer(-b, join_style=2).exterior, [Polygon(h).buffer(bh, join_style=2).exterior if bh else h for h in p.interiors])
            if front:
                for q in polys(inn): v, t = triangulate(q); s.mesh(m, np.c_[v, np.full(len(v), z1)], (0, 0, 1), t, k, [col(*p) for p in v] if col else None)
            if back: v, t = triangulate(p); s.mesh(m, np.c_[v, np.full(len(v), z0)], (0, 0, -1), t[:, ::-1], k)
            for ring in [p.exterior]+list(p.interiors):
                R = np.array(ring.coords)[:-1]; hole = ring is not p.exterior; b = bh if hole else b0
                n = len(R); d = [unit(R[(i+1) % n]-R[i]) for i in range(n)]; nn = [np.array([e[1], -e[0]]) for e in d]; w = [(nn[i-1]+nn[i])/max(.25, 1+nn[i-1] @ nn[i]) for i in range(n)]; V, N, I = [], [], []
                for i in range(n):
                    j = (i+1) % n; a, c = R[i], R[j]; na = unit(nn[i-1]+nn[i]) if nn[i-1] @ nn[i] > .8 else nn[i]; nc = unit(nn[i]+nn[j]) if nn[i] @ nn[j] > .8 else nn[i]; o = len(V)
                    V += [(*a, z0), (*c, z0), (*c, z1-b), (*a, z1-b)]; N += [(*na, 0), (*nc, 0), (*nc, 0), (*na, 0)]; I += [(o, o+1, o+2), (o, o+2, o+3)]
                    if b: ai, ci = a-w[i]*b, c-w[j]*b; o = len(V); V += [(*a, z1-b), (*c, z1-b), (*ci, z1), (*ai, z1)]; N += [(*na, 0), (*nc, 0), (0, 0, 1), (0, 0, 1)]; I += [(o, o+1, o+2), (o, o+2, o+3)]
                s.mesh(side or m, V, N, I, k)
    def ring(s, m, x0, y0, x1, y1, w, z0, z1, b=0., back=False, wb=None, wt=None, tone=None, outer=True):
        """window or door frame of four mitred bars around x0..x1, y0..y1, w wide (inside), from z0 to z1. wb / wt = other width at the bottom / top (0 = none)"""
        wb = w if wb is None else wb; wt = w if wt is None else wt; b = 0 if s.lo else b; k = 1+s.j(m.var) if tone is None else tone; bb, bt = (b if wb > 0 else 0), (b if wt > 0 else 0)
        f = lambda l, u, r, o: [(l, u), (r, u), (r, o), (l, o)]; O, OB = f(x0, y0, x1, y1), f(x0+b, y0+bb, x1-b, y1-bt); I_, IB = f(x0+w, y0+wb, x1-w, y1-wt), f(x0+w-b, y0+wb-bb, x1-w+b, y1-wt+bt); T = [(0, 1, 2), (0, 2, 3)]
        for i in range(4):
            if (i == 0 and not wb > 0) or (i == 2 and not wt > 0): continue
            j = (i+1) % 4; t = unit(np.subtract(O[j], O[i])); o = np.array([t[1], -t[0], 0]); z = (0, 0, 1); q = z1-b
            s.mesh(m, [(*OB[i], z1), (*OB[j], z1), (*IB[j], z1), (*IB[i], z1)], z, T, k); outer and s.mesh(m, [(*O[i], z0), (*O[j], z0), (*O[j], q), (*O[i], q)], o, T, k); s.mesh(m, [(*I_[j], z0), (*I_[i], z0), (*I_[i], q), (*I_[j], q)], -o, T, k)
            if b: s.mesh(m, [(*O[i], q), (*O[j], q), (*OB[j], z1), (*OB[i], z1)], [o, o, z, z], T, k); s.mesh(m, [(*I_[j], q), (*I_[i], q), (*IB[i], z1), (*IB[j], z1)], [-o, -o, z, z], T, k)
            if back: s.mesh(m, [(*O[i], z0), (*I_[i], z0), (*I_[j], z0), (*O[j], z0)], (0, 0, -1), T, k)
    # ------------------------------------------------------ weathering: patches that melt into the surface below (same layer, same colour at the rim)
    def stain(s, m, x, y0, y1, w, z, k=.78, warm=0., top=True, ax='z', at=0.):
        """dirty run on a flat wall: strongest under its upper end y1, fades out sideways and downwards. ax 'x' = on a face that looks to +-x (then x is the depth and `at` the place)"""
        if s.lo: return
        c = np.array([k, k*(1-.06*warm), k*(1-.16*warm)]); o = np.ones(3); mid = (o+c)/2; X = (x-w/2, x-w*.12, x+w*.16, x+w/2); Y = (y0, y0+(y1-y0)*.45, y1); C = [o, o, o, o, o, mid, mid, o, o if not top else (o+c)/2, c, c, o if not top else (o+c)/2]
        if ax == 'z': V = [(a, b, z) for b in Y for a in X]; n = (0, 0, 1); f = 1
        else: V = [(z, b, a) for b in Y for a in X]; n = (at, 0, 0); f = -1 if at > 0 else 1
        I = [t for j in range(2) for i in range(3) for t in ((j*4+i, j*4+i+1, j*4+5+i), (j*4+i, j*4+5+i, j*4+4+i))]; s.mesh(m, V, n, [t[::f] for t in I], 1., C)
    def patch(s, m, x, y, w, h, z, k=1.05, n=9):
        """mended plaster: irregular flat patch"""
        if s.lo: return
        s.poly(m, [(x+w/2*cos(2*pi*i/n)*(1+s.j(.18)), y+h/2*sin(2*pi*i/n)*(1+s.j(.18)), z) for i in range(n)], (0, 0, 1), tone=k)
    # ------------------------------------------------------ soft things
    def cloth(s, m, x0, x1, y1, h, z, waves=3, amp=.02, nx=8, ny=4, tone=None, tilt=0., taper=0., hem=.6, two=True, ph=None, sag=0.):
        """hanging cloth: top edge at y1, folds grow downwards"""
        nx, ny = s.seg(nx, 2), s.seg(ny, 1); ph = s.r.uniform(0, 6) if ph is None else ph; k = 1+s.j(m.var) if tone is None else tone; V, C = [], []; W = nx+1
        f = lambda u, v: amp*(hem+(1-hem)*v)*(sin(u*waves*2*pi+ph)+.4*sin(u*waves*4.3+ph*2+v*2))
        P = lambda u, v: np.array([x0+(x1-x0)*(u+(u-.5)*taper*v), y1-h*v*(1+.02*sin(u*5+ph))-sag*4*u*(1-u), z+f(u, v)+tilt*v])
        N = []
        for j in range(ny+1):
            for i in range(W):
                u, v = i/nx, j/ny; e = .01; p = P(u, v); du, dv = P(u+e, v)-P(u-e, v), P(u, v+e)-P(u, v-e); n = unit(np.cross(dv, du)); V.append(p); N.append(n); C.append(1+.10*(f(u, v)/max(amp, 1e-6)))
        I = [t for j in range(ny) for i in range(nx) for t in ((j*W+i, j*W+W+i, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+i+1))]
        s.mesh(m, V, N, I, k, C)
        if two: s.mesh(m, np.array(V)-np.array(N)*.002, -np.array(N), [t[::-1] for t in I], k*.92, C)
    def leaves(s, m, pts, size=.06, spread=1., up=.35, tone=.25, fold=.25, wide=.55, droop=0.):
        """little folded leaves at the points (two triangles each); pts [(x, y, z, nx, ny, nz)..]"""
        V, N, I, C = [], [], [], []
        for q in pts:
            p = np.array(q[:3], float); d = unit(np.array(q[3:6], float)+s.r.normal(0, .45*spread, 3)); d = unit(d+np.array([0, up, 0])); t = unit(np.cross(d, s.r.normal(0, 1, 3))); t = unit(t-droop*(np.array([0, 1, 0])-d*d[1])) if droop else t; L = size*(1+s.j(.35)); w = np.cross(d, t); b = p+t*L*.5; a = p-t*L*.5; o = len(V); f = d*L*fold
            V += [a, p+w*L*wide*.5+f*.6, b-d*L*.12, p-w*L*wide*.5+f*.6]; n1 = unit(np.cross(V[o+1]-a, V[o+2]-a)); g = 1 if n1 @ d > 0 else -1; N += [d, unit(d+w*.5), d, unit(d-w*.5)]; I += [(o, o+1, o+2), (o, o+2, o+3)] if g > 0 else [(o, o+2, o+1), (o, o+3, o+2)]; C += [1+s.j(tone)]*4
        if V: s.mesh(m, V, N, I, 1., C)

    def blob(s, m, x, y, z, rx, ry, rz, n=9, rough=.16, tone=1., low=0., half=False):
        """lumpy closed volume (the inside of a bush). half = only the side in front of the wall"""
        n = s.seg(n, 5); k = max(3, n//2+1) if s.hi else 3; V, N, C = [], [], []; ph = s.r.uniform(0, 6, 6); a0, a1 = (0, pi) if half else (0, 2*pi); W = n+1
        for j in range(k+1):
            e = -pi/2+pi*j/k; q = cos(e)
            for i in range(W):
                f = a0+(a1-a0)*i/n; d = np.array([q*cos(f), sin(e), q*sin(f)]); u = 1+rough*(sin(3*f+ph[0]+2*e)*.5+sin(5*f+ph[1])*cos(3*e+ph[2])*.5+.6*sin(4*e+ph[3]+f)) if 0 < j < k else 1.; V.append((x+d[0]*rx*u, max(low, y+d[1]*ry*u) if low is not None else y+d[1]*ry*u, z+d[2]*rz*u)); N.append(unit(d/np.array([rx, ry, rz]))); C.append(tone*(.80+.25*d[1]+.5*(u-1)))
        s.mesh(m, V, N, [t for j in range(k) for i in range(n) for t in ((j*W+i, j*W+W+i, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+i+1))], 1., C)

# ------------------------------------------------------------------ ambient occlusion
_lib = None
def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, 'kit_ao.c'); h = hashlib.md5(open(src, 'rb').read()).hexdigest()[:10]; so = os.path.join(tempfile.gettempdir(), f'kit_ao_{h}.so')
        if not os.path.exists(so): subprocess.check_call(['gcc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', so+'.tmp', src, '-lm']); os.replace(so+'.tmp', so)
        _lib = ctypes.CDLL(so)
    return _lib
def cast(tri, w, pts, nr, dist, planes):
    f = lambda a: np.ascontiguousarray(a, np.float32); p = lambda a: a.ctypes.data_as(ctypes.c_void_p); tri, w, pts, pl = f(tri).reshape(-1, 9), f(w), f(pts).reshape(-1, 6), f(planes).reshape(-1, 9); out = np.zeros(len(pts), np.float32); op = np.zeros(len(pts), np.float32)
    lib().ao(p(tri), len(tri), p(w), p(pts), len(pts), nr, ctypes.c_float(dist), p(pl), len(pl), p(out), p(op)); return out, op

# ------------------------------------------------------------------ registry and finishing
MODS = {}
WP, GP = (2, 0, .55, 1, 0, 0, 0, 0, 0), (1, 0, .6, 1, 0, 0, 0, 0, 0)
PLANES = {'wall':[WP], 'balcony':[WP], 'roof':[GP], 'ground':[GP], 'front':[WP, GP], 'free':[]}
def mod(name, kind='wall', tint='none', tags=(), ghost=(), dist=1.3, rays=128, keep=False, **meta):
    """ghost = offsets of neighbours that also throw shade (pieces that repeat); keep = do not remove faces nobody can see"""
    def deco(f):
        assert name not in MODS, name
        MODS[name] = dict(name=name, kind=kind, tint=tint, tags=list(tags), ghost=list(ghost), dist=dist, rays=rays, keep=keep, meta=meta, f=f); return f
    return deco

def finish(g, d):
    """list of primitives -> welded, quantised, shaded arrays"""
    V, N, C, A = np.concatenate(g.V), np.concatenate(g.N), np.concatenate(g.C), np.concatenate(g.A); I = np.concatenate(g.I); V = np.round(V*1000)/1000
    e = np.cross(V[I[:, 1]]-V[I[:, 0]], V[I[:, 2]]-V[I[:, 0]]); ar = np.linalg.norm(e, axis=1)/2; I, e, ar = I[ar > 2e-7], e[ar > 2e-7], ar[ar > 2e-7]; fn = e/(2*ar[:, None])
    kind = d['kind']; z = V[I][:, :, 2]; y = V[I][:, :, 1]
    if kind in ('wall', 'balcony', 'front'): k = ~((np.abs(z).max(1) < .0015) & (np.abs(fn[:, 2]) > .9)); I, fn = I[k], fn[k]
    y = V[I][:, :, 1]
    if kind in ('roof', 'ground', 'front'): k = ~((y.max(1) < .0015) & (fn[:, 1] < -.9)); I, fn = I[k], fn[k]
    pl = PLANES[kind]; h = d['meta'].get('hole'); pl = [(*p[:4], 1, *h) if h and p[0] == 2 else p for p in pl]; T = V[I]; glass = A[I[:, 0], 0] == GLASS; occ = A[I[:, 0], 2]*np.where(glass, 0, 1); solid = occ > .01
    # faces nobody can see: several points of the triangle, no ray leaves
    if not d['keep']:
        def seen(k, w):
            S = np.concatenate([np.c_[(T[k]*np.array(q)[None, :, None]).sum(1)+fn[k]*.0012, fn[k]] for q in w]); _, op = cast(T[solid], occ[solid], S, 96, 1., hard); return op.reshape(len(w), -1).max(0) > 0
        hard = [(p[0], p[1], 1, *p[3:]) for p in pl]; al = np.arange(len(I)); vis = seen(al, [(1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45)]) | (A[I[:, 0], 2] > 1.2); k = al[~vis]
        if len(k):      # second look along the edges, faces are often covered in the middle only
            e = .015; vis[k] = seen(k, [(1-2*e, e, e), (e, 1-2*e, e), (e, e, 1-2*e)]+[q for f in (.12, .3, .5, .7, .88) for q in ((f, 1-f-e, e), (e, f, 1-f-e), (1-f-e, e, f))])
        g.hidden = int((~vis).sum()); I, fn, T, occ, solid = I[vis], fn[vis], T[vis], occ[vis], solid[vis]
    # shade per corner, sampled a little inside the triangle, averaged over the corners that share a vertex
    cen = T.mean(1, keepdims=True); L = np.linalg.norm(T-cen, axis=2, keepdims=True); q = np.minimum(.35, .006/np.maximum(L, 1e-6)); S = T+(cen-T)*q+fn[:, None]*.0012; n = N[I]; bad = (n*fn[:, None]).sum(2) < .15; n = np.where(bad[..., None], fn[:, None], n)
    occT = T[solid]; occW = occ[solid]
    for q in d['ghost']:      # neighbours: the piece itself moved, or another module by name
        a, b = (T[solid], occ[solid]) if len(q) < 4 else raw(q[3], g.lod); occT = np.concatenate([occT, a+np.array(q[:3])]); occW = np.concatenate([occW, b])
    a, _ = cast(occT, occW, np.c_[S.reshape(-1, 3), n.reshape(-1, 3)], d['rays'], d['dist'], pl)
    # weld
    J = I.reshape(-1); key = np.c_[np.round(V[J]*1000), np.round(N[J]*127), np.round(C[J]*255), A[J][:, :2]].astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); cnt = np.bincount(inv); ao = np.bincount(inv, a)/cnt
    base = np.array([np.mean([lin(v) for v in MEAN[l]]) if l < 200 else 1. for l in u[:, 9]]); alb = u[:, 6:9].mean(1)/255*base; alb = np.minimum(.75, alb*.85); ao = np.clip(ao, 0, 1); ao = ao/(1-alb*(1-ao))
    return dict(p=u[:, 0:3], n=u[:, 3:6], c=u[:, 6:9], l=u[:, 9], t=u[:, 10], a=np.clip(np.round(ao*255), 0, 255), ix=inv.reshape(-1, 3), hidden=getattr(g, 'hidden', 0))

_raw = {}
def raw(name, lod):
    """triangles and shading weight of a module before finishing"""
    if (name, lod) not in _raw:
        g = G(lod, seed_of(name)); MODS[name]['f'](g); V, A, I = np.concatenate(g.V), np.concatenate(g.A), np.concatenate(g.I); w = A[I[:, 0], 2]*np.where(A[I[:, 0], 0] == GLASS, 0, 1); _raw[name, lod] = V[I][w > .01], w[w > .01]
    return _raw[name, lod]
def seed_of(name): return int(hashlib.md5(name.encode()).hexdigest()[:8], 16)
def build(name):
    d = MODS[name]; seed = seed_of(name); L = []
    for lod in (0, 1): g = G(lod, seed); d['f'](g); L.append(finish(g, d))
    return L
