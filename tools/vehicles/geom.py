"""Geometry kernel for the Balagan vehicles.

Idea: a body is an implicit surface f(p)=0 (negative inside) assembled from C2 splines and
curvature-continuous blends.  Panels are cut out of that surface with curves, triangulated in a 2-D
chart, and every normal is taken from the gradient of f - so highlights flow over panel gaps exactly
like on a real car, independent of the triangle count.

Space: metres, Y up, +Z forward, +X = the vehicle's LEFT side (right side is -X).
"""
import numpy as np
from math import pi, sin, cos, tan, atan2, sqrt, radians, degrees
from scipy.interpolate import CubicSpline, RectBivariateSpline, PchipInterpolator

# ---------------------------------------------------------------- material ids (docs/ASSET_FORMATS.md)
PAINT, PAINT2, DARK, CHROME, RUBBER, HEAD, TAIL, IND, SRED, SBLUE, INTER, DECAL, METAL, SEAT, WHITE, GLASS = range(16)
LOCK = 100                                                                  # add to a material id: finish.orient trusts the given winding


# ---------------------------------------------------------------- 1-D / 2-D functions
class Sp:
    """C2 cubic spline through (x, y) pairs, linear outside the range."""
    def __init__(s, pts, bc='natural', kind='c2', hold=False):
        a = np.array(sorted([tuple(p) for p in pts]), float)
        s.x0, s.x1 = a[0, 0], a[-1, 0]
        if len(a) == 1:
            s.f = lambda t, n=0: np.full(np.shape(t), a[0, 1] if n == 0 else 0.0)
        elif len(a) == 2:
            k = (a[1, 1] - a[0, 1]) / (a[1, 0] - a[0, 0])
            s.f = lambda t, n=0: a[0, 1] + (np.asarray(t) - a[0, 0]) * k if n == 0 else np.full(np.shape(t), k)
        else:
            c = CubicSpline(a[:, 0], a[:, 1], bc_type=bc) if kind == 'c2' else PchipInterpolator(a[:, 0], a[:, 1])
            s.f = lambda t, n=0: c(t, n)
        s.d0, s.d1 = (0.0, 0.0) if hold else (float(s.f(s.x0, 1)), float(s.f(s.x1, 1)))

    def __call__(s, t):
        t = np.asarray(t, float)
        c = np.clip(t, s.x0, s.x1)
        return s.f(c) + np.minimum(t - s.x0, 0) * s.d0 + np.maximum(t - s.x1, 0) * s.d1


class Sp2:
    """Tensor cubic spline; rows = u knots, cols = v knots."""
    def __init__(s, u, v, M):
        u, v, M = np.array(u, float), np.array(v, float), np.array(M, float)
        o = np.argsort(v); v = v[o]; M = M[:, o]
        s.b = RectBivariateSpline(u, v, M, kx=min(3, len(u) - 1), ky=min(3, len(v) - 1), s=0)
        s.u0, s.u1, s.v0, s.v1 = u[0], u[-1], v[0], v[-1]

    def __call__(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        uc, vc = np.clip(u, s.u0, s.u1), np.clip(v, s.v0, s.v1)
        r = s.b.ev(uc.ravel(), vc.ravel()).reshape(u.shape)
        du = (u - uc)
        if np.any(du):
            r = r + du * s.b.ev(uc.ravel(), vc.ravel(), dx=1).reshape(u.shape)
        return r


def smooth(t, a, b):
    """quintic smoothstep (C2)"""
    x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return x * x * x * (x * (x * 6 - 15) + 10)


def bell(t, c, w):
    """C2 bump, 1 at c, 0 beyond +-w"""
    x = np.clip(np.abs(np.asarray(t, float) - c) / w, 0, 1)
    return (1 - x * x) ** 3


def sabs(t, e):
    return np.sqrt(t * t + e * e) - e


def comb(a, b, r, p=2.3):
    """intersection of two half spaces with a curvature-continuous rounded edge of size r"""
    u, v = np.maximum(a + r, 0), np.maximum(b + r, 0)
    return np.where((u > 0) & (v > 0), (u ** p + v ** p) ** (1 / p) - r, np.maximum(a, b))


def join(a, b, r, p=2.0):
    """union with a concave fillet of size r"""
    return -comb(-a, -b, r, p)


# ---------------------------------------------------------------- implicit surface helpers
def grad(f, P, h=2e-4):
    P = np.asarray(P, float)
    g = np.empty_like(P)
    for i in range(3):
        d = np.zeros(3); d[i] = h
        g[:, i] = (f(P + d) - f(P - d)) / (2 * h)
    return g


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n < 1e-12, 1, n)


def normals(f, P, h=2e-4):
    return unit(grad(f, P, h))


def raycast(f, O, D, t0, t1, n=34):
    """root of f on O + t*D, f(t0)<0<f(t1) (t0 inside)"""
    O, D = np.broadcast_arrays(np.asarray(O, float), np.asarray(D, float))
    a = np.full(len(O), float(t0)) if np.isscalar(t0) else np.array(t0, float)
    b = np.full(len(O), float(t1)) if np.isscalar(t1) else np.array(t1, float)
    for _ in range(n):
        m = (a + b) / 2
        s = f(O + m[:, None] * D) < 0
        a = np.where(s, m, a); b = np.where(s, b, m)
    return O + ((a + b) / 2)[:, None] * D


def newton(f, P, n=6, maxstep=0.05):
    P = np.array(P, float)
    for _ in range(n):
        g = grad(f, P)
        s = f(P) / np.maximum((g * g).sum(1), 1e-6)
        st = s[:, None] * g
        l = np.linalg.norm(st, axis=1, keepdims=True)
        P -= st * np.minimum(1, maxstep / np.maximum(l, 1e-9))
    return P


# ---------------------------------------------------------------- charts: 2-D parametrisations of the skin
class Side:
    """(-z, y) seen from the left; all charts keep (du x dv) = outward"""
    def __init__(s, f, xin=0.0, xout=2.2): s.f, s.a, s.b = f, xin, xout
    def to2(s, P): return np.stack([-P[:, 2], P[:, 1]], 1)
    def to3(s, q):
        q = np.asarray(q, float)
        O = np.stack([np.zeros(len(q)), q[:, 1], -q[:, 0]], 1)
        return raycast(s.f, O, [[1., 0, 0]], s.a, s.b)


class Top:
    """(x, -z) seen from above (keeps orientation: x right, forward down)"""
    def __init__(s, f, yin=0.5, yout=4.0): s.f, s.a, s.b = f, yin, yout
    def to2(s, P): return np.stack([P[:, 0], -P[:, 2]], 1)
    def to3(s, q):
        q = np.asarray(q, float)
        O = np.stack([q[:, 0], np.zeros(len(q)), -q[:, 1]], 1)
        return raycast(s.f, O, [[0, 1., 0]], s.a, s.b)


class Roll:
    """(-z, angle about the axis x=xo,y=yo(z)); covers side + shoulder + top"""
    def __init__(s, f, yo, xo=0.0, R=0.8, xi=2.5):
        s.f, s.xo, s.R, s.far = f, xo, R, xi
        s.yo = yo if callable(yo) else (lambda z: np.full(np.shape(z), float(yo)))
    def to2(s, P):
        return np.stack([-P[:, 2], np.arctan2(P[:, 1] - s.yo(P[:, 2]), P[:, 0] - s.xo) * s.R], 1)
    def to3(s, q):
        q = np.asarray(q, float); t = q[:, 1] / s.R
        O = np.stack([np.full(len(q), s.xo), s.yo(-q[:, 0]), -q[:, 0]], 1)
        D = np.stack([np.cos(t), np.sin(t), 0 * t], 1)
        return raycast(s.f, O, D, 0.0, s.far)


class Cap:
    """capsule chart: unrolls the whole left half from the nose centre (u=u0) along the side (u=-z) to the tail centre (u=u1).
    v = elevation angle about the long axis (0, yc) times R"""
    def __init__(s, f, yc, zf, zr, R=.88, far=3.5):
        s.f, s.yc, s.zf, s.zr, s.R, s.far = f, yc, zf, zr, R, far
        s.u0, s.u1 = -zf - R * pi / 2, -zr + R * pi / 2
    def to2(s, P):
        P = np.asarray(P, float); x, y, z = P[:, 0], P[:, 1] - s.yc, P[:, 2]
        zc = np.clip(z, s.zr, s.zf); d = z - zc; h = np.hypot(x, d)
        ph = np.arctan2(d, x)
        return np.stack([-zc - ph * s.R, np.arctan2(y, np.where(d == 0, x, h)) * s.R], 1)
    def ray(s, u):
        zc = np.clip(-u, s.zr, s.zf); ph = (-u - zc) / s.R
        return zc, np.cos(ph), np.sin(ph)
    def to3(s, q):
        q = np.asarray(q, float); zc, cx, cz = s.ray(q[:, 0]); t = q[:, 1] / s.R
        O = np.stack([0 * zc, 0 * zc + s.yc, zc], 1)
        return raycast(s.f, O, np.stack([np.cos(t) * cx, np.sin(t), np.cos(t) * cz], 1), 0, s.far)
    def level(s, u, y):
        """points on horizontal cuts (height y) at chart abscissa u"""
        zc, cx, cz = s.ray(np.asarray(u, float)); y = np.broadcast_to(np.asarray(y, float), zc.shape)
        return raycast(s.f, np.stack([0 * zc, y, zc], 1), np.stack([cx, 0 * cx, cz], 1), 0, s.far)


class RollX:
    """(x, angle about an axis parallel to X at (y0, z0)); deck + tail of a boot lid, bonnet nose.
    sgn=-1: opening towards the rear"""
    def __init__(s, f, y0, z0, sgn=-1, R=.5, far=2.0): s.f, s.y0, s.z0, s.g, s.R, s.far = f, y0, z0, sgn, R, far
    def to2(s, P):
        a = np.arctan2(P[:, 1] - s.y0, s.g * (P[:, 2] - s.z0))
        return np.stack([s.g * P[:, 0], a * s.R], 1)
    def to3(s, q):
        q = np.asarray(q, float); a = q[:, 1] / s.R; n = len(q)
        O = np.stack([s.g * q[:, 0], np.full(n, s.y0), np.full(n, s.z0)], 1)
        return raycast(s.f, O, np.stack([0 * a, np.sin(a), s.g * np.cos(a)], 1), 0, s.far)


class Wrap:
    """(azimuth, elevation) about a centre: bumper chart. azimuth 0 = straight ahead (sgn=+1 front, -1 rear), +90deg = left"""
    def __init__(s, f, c, sgn=1, R=0.85, far=2.5):
        s.f, s.c, s.g, s.R, s.far = f, np.array(c, float), sgn, R, far
    def to2(s, P):
        d = P - s.c
        az = np.arctan2(d[:, 0], s.g * d[:, 2])
        el = np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2]))
        return np.stack([az * s.R * s.g, el * s.R], 1)      # mirrored for the rear so that +area stays outward
    def to3(s, q):
        q = np.asarray(q, float); a = q[:, 0] / s.R * s.g; e = q[:, 1] / s.R
        D = np.stack([np.cos(e) * np.sin(a), np.sin(e), s.g * np.cos(e) * np.cos(a)], 1)
        return raycast(s.f, np.broadcast_to(s.c, D.shape), D, 0.0, s.far)


# ---------------------------------------------------------------- polylines
def seglen(P): return np.linalg.norm(np.diff(P, axis=0), axis=1)


def cumlen(P): return np.concatenate([[0], np.cumsum(seglen(P))])


def resample(P, n=None, step=None):
    P = np.asarray(P, float); c = cumlen(P)
    if n is None: n = max(2, int(round(c[-1] / step)) + 1)
    t = np.linspace(0, c[-1], n)
    return np.stack([np.interp(t, c, P[:, i]) for i in range(P.shape[1])], 1)


def spline_pts(pts, step=0.008, closed=False, corners=(), tension=None):
    """C2 (piecewise, broken at 'corners' indices) curve through points in any dimension"""
    P = np.array(pts, float); n = len(P)
    if closed:
        if not corners:
            Q = np.vstack([P, P[:1]]); c = np.concatenate([[0], np.cumsum(np.sqrt(seglen(Q)))])
            cs = CubicSpline(c, Q, bc_type='periodic')
            return resample(cs(np.linspace(0, c[-1], 60 * n)), step=step)
        k0 = corners[0]
        P = np.vstack([P[k0:], P[:k0], P[k0:k0 + 1]]); corners = [(k - k0) for k in corners] + [n]; n = len(P)
    br = sorted(set([0, n - 1] + [k for k in corners if 0 < k < n - 1]))
    out = []
    for a, b in zip(br[:-1], br[1:]):
        S = P[a:b + 1]
        if len(S) == 2: Q = np.linspace(S[0], S[1], 60)
        else:
            c = np.concatenate([[0], np.cumsum(np.sqrt(seglen(S)))])
            Q = CubicSpline(c, S, bc_type='natural')(np.linspace(0, c[-1], 60 * len(S)))
        Q = resample(Q, step=step)
        out.append(Q if not out else Q[1:])
    return np.vstack(out)


def simplify(P, tol=0.0008, maxlen=0.14, keep=None):
    """Douglas-Peucker in n-D followed by subdivision of long spans; returns indices into P"""
    P = np.asarray(P, float); n = len(P)
    K = np.zeros(n, bool); K[0] = K[-1] = True
    if keep is not None: K[list(keep)] = True
    idx = np.flatnonzero(K); st = [(a, b) for a, b in zip(idx[:-1], idx[1:])]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = np.linalg.norm(d)
        Q = P[a + 1:b] - P[a]
        e = np.linalg.norm(Q, axis=1) if L < 1e-9 else np.linalg.norm(Q - np.outer(np.clip(Q @ d / L ** 2, 0, 1), d), axis=1)
        i = int(np.argmax(e))
        if e[i] > tol:
            m = a + 1 + i; K[m] = True; st += [(a, m), (m, b)]
    c = cumlen(P); idx = np.flatnonzero(K); out = [idx[0]]
    for a, b in zip(idx[:-1], idx[1:]):
        L = c[b] - c[a]; k = int(np.ceil(L / maxlen - 0.15))
        for j in range(1, k):
            m = int(np.searchsorted(c, c[a] + L * j / k))
            if out[-1] < m < b: out.append(m)
        out.append(b)
    return np.array(out)


def poly_area(q):
    x, y = q[:, 0], q[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


# ---------------------------------------------------------------- mesh container
class Mesh:
    """triangle soup with per-vertex position, normal, uv, material"""
    def __init__(s):
        s.P, s.N, s.U, s.M, s.T, s.n = [], [], [], [], [], 0

    def add(s, P, N, T, m, uv=None):
        P = np.asarray(P, float).reshape(-1, 3); T = np.asarray(T, int).reshape(-1, 3)
        if len(P) == 0 or len(T) == 0: return s
        N = np.broadcast_to(np.asarray(N, float), P.shape)
        s.P.append(P); s.N.append(np.array(N)); s.T.append(T + s.n)
        s.M.append(np.broadcast_to(np.asarray(m), (len(P),)).astype(np.uint8))
        s.U.append(np.zeros((len(P), 2)) if uv is None else np.asarray(uv, float).reshape(-1, 2))
        s.n += len(P); return s

    def addm(s, o, M=None):
        P, N, U, m, T = o.arrays()
        if len(P) == 0: return s
        if M is not None:
            M = np.asarray(M, float); A = M[:3, :3]
            P = P @ A.T + M[:3, 3]; N = unit(N @ np.linalg.inv(A))
            if np.linalg.det(A) < 0: T = T[:, ::-1]
        return s.add(P, N, T, m, U)

    def arrays(s):
        if not s.P: return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 2)), np.zeros(0, np.uint8), np.zeros((0, 3), int)
        P, N, U, M, T = map(np.concatenate, (s.P, s.N, s.U, s.M, s.T))
        s.P, s.N, s.U, s.M, s.T = [P], [N], [U], [M], [T]
        return P, N, U, M, T

    @property
    def tris(s): return sum(len(t) for t in s.T)

    def mirrored(s):
        o = Mesh(); P, N, U, M, T = s.arrays()
        if len(P): o.add(P * [-1, 1, 1], N * [-1, 1, 1], T[:, ::-1], M, U)
        return o

    def both(s):
        """self + mirror image"""
        o = Mesh(); o.addm(s); o.addm(s.mirrored()); return o

    def moved(s, t=(0, 0, 0), R=None, S=None):
        M = np.eye(4)
        if R is not None: M[:3, :3] = R
        if S is not None: M[:3, :3] = M[:3, :3] @ np.diag(np.broadcast_to(S, (3,)))
        M[:3, 3] = t
        o = Mesh(); o.addm(s, M); return o

    def weld(s, tol=1e-5):
        """merge identical vertices and drop unused / degenerate ones"""
        P, N, U, M, T = s.arrays()
        if len(P) == 0: return s
        K = np.concatenate([np.round(P / 2e-4), np.round(N * 100), np.round(U * 20000), M[:, None]], 1).astype(np.int64)
        _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel(); T = inv[T]
        ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
        T = T[ok]; P, N, U, M = P[i], N[i], U[i], M[i]
        a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
        T = T[a > 1e-9]
        used = np.unique(T); r = np.full(len(P), -1); r[used] = np.arange(len(used))
        s.P, s.N, s.U, s.M, s.T, s.n = [P[used]], [N[used]], [U[used]], [M[used]], [r[T]], len(used)
        return s


def rotx(a): c, s = cos(a), sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def roty(a): c, s = cos(a), sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rotz(a): c, s = cos(a), sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def frame(d, up=(0, 1, 0)):
    """rotation matrix whose +Y axis is d (columns = local x,y,z)"""
    d = unit(np.array(d, float)); up = np.array(up, float)
    if abs(d @ up) > 0.98: up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    x = unit(np.cross(d, up)); z = np.cross(x, d)
    return np.stack([x, d, z], 1)


# ---------------------------------------------------------------- primitives
def grid(P, m, N=None, flip=False, closeu=False, closev=False, uv=None, mesh=None, hard=False):
    """quad grid P[i,j]; outward = d/di x d/dj (flip to reverse).  Normals: given, or averaged from the grid"""
    P = np.asarray(P, float); nu, nv = P.shape[:2]
    I = np.arange(nu * nv).reshape(nu, nv)
    if closeu: I = np.vstack([I, I[:1]])
    if closev: I = np.hstack([I, I[:, :1]])
    a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
    Q = P.reshape(-1, 3)
    # shorter diagonal
    s = np.linalg.norm(Q[a] - Q[c], axis=1) <= np.linalg.norm(Q[b] - Q[d], axis=1) + 1e-7
    T = np.concatenate([np.stack([a, b, c], 1)[s], np.stack([a, c, d], 1)[s], np.stack([a, b, d], 1)[~s], np.stack([b, c, d], 1)[~s]])
    if flip: T = T[:, ::-1]
    me = mesh if mesh is not None else Mesh()
    if hard:
        fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
        me.add(Q[T].reshape(-1, 3), np.repeat(unit(fn), 3, 0), np.arange(len(T) * 3).reshape(-1, 3), m,
               None if uv is None else np.asarray(uv).reshape(-1, 2)[T].reshape(-1, 2)); return me
    if N is None: N = vnormals(Q, T)
    me.add(Q, np.asarray(N).reshape(-1, 3), T, m, uv); return me


def vnormals(P, T, weld=True):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    ids = np.arange(len(P))
    if weld:
        _, ids = np.unique(np.round(P * 5e3).astype(np.int64), axis=0, return_inverse=True); ids = ids.ravel()
    N = np.zeros((ids.max() + 1, 3))
    e = [unit(P[T[:, (k + 1) % 3]] - P[T[:, k]]) for k in range(3)]
    for k in range(3):
        ang = np.arccos(np.clip(-(e[k] * e[k - 1]).sum(1), -1, 1))
        np.add.at(N, ids[T[:, k]], unit(fn) * ang[:, None])
    return unit(N)[ids]


def facet(P, T, m, crease=35, mesh=None, uv=None):
    """triangles with smooth groups: normals are averaged only across edges softer than 'crease' degrees"""
    P = np.asarray(P, float); T = np.asarray(T, int)
    fn = unit(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]))
    _, ids = np.unique(np.round(P * 5e3).astype(np.int64), axis=0, return_inverse=True); ids = ids.ravel()
    inc = {}
    for t, tri in enumerate(T):
        for v in tri: inc.setdefault(ids[v], []).append(t)
    cc = cos(radians(crease)); Q, N, U = [], [], []
    ar = 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
    for t, tri in enumerate(T):
        for v in tri:
            nb = [k for k in inc[ids[v]] if fn[k] @ fn[t] >= cc]
            n = (fn[nb] * ar[nb][:, None]).sum(0)
            Q.append(P[v]); N.append(n / max(np.linalg.norm(n), 1e-12)); U.append(uv[v] if uv is not None else (0, 0))
    me = mesh if mesh is not None else Mesh()
    me.add(np.array(Q), np.array(N), np.arange(len(Q)).reshape(-1, 3), m, np.array(U)); return me


def box(c, s, m, bevel=0.0, R=None, mesh=None, faces='xXyYzZ', taper=None):
    """box (centre, full size) with chamfered edges carrying smooth normals"""
    c = np.array(c, float); h = np.array(s, float) / 2; b = min(bevel, h.min() * 0.95)
    me = Mesh()
    ax = {'X': (0, 1), 'x': (0, -1), 'Y': (1, 1), 'y': (1, -1), 'Z': (2, 1), 'z': (2, -1)}
    def tp(P):
        if taper is None: return P
        P = np.array(P); t = (P[..., 1:2] / h[1] + 1) / 2
        k = np.array([taper[0], 1, taper[1]]); return P * (1 + (k - 1) * t)
    for f in faces:
        a, sg = ax[f]; u, v = [(1, 2), (2, 0), (0, 1)][a]
        n = np.zeros(3); n[a] = sg
        q = []
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = np.zeros(3); p[a] = sg * h[a]; p[u] = su * (h[u] - b); p[v] = sv * (h[v] - b); q.append(p)
        me.add(tp(np.array(q)), n, [[0, 1, 2], [0, 2, 3]] if sg > 0 else [[0, 2, 1], [0, 3, 2]], m)
    if b > 0:
        for a in range(3):                                   # 12 chamfers (normals of the two faces -> soft edge)
            u, v = (a + 1) % 3, (a + 2) % 3
            for su in (-1, 1):
                for sv in (-1, 1):
                    nu = np.zeros(3); nu[u] = su; nv = np.zeros(3); nv[v] = sv
                    q = []; nn = []
                    for sa, w in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                        p = np.zeros(3); p[a] = sa * (h[a] - b)
                        p[u] = su * (h[u] - (b if w else 0)); p[v] = sv * (h[v] - (0 if w else b)); q.append(p); nn.append(nv if w else nu)
                    me.add(tp(np.array(q)), np.array(nn), [[0, 2, 1], [0, 3, 2]] if su * sv > 0 else [[0, 1, 2], [0, 2, 3]], m)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    S = np.array([sx, sy, sz]); q = []; nn = []
                    for a in range(3):
                        p = S * (h - b); p[a] = S[a] * h[a]; q.append(p); n = np.zeros(3); n[a] = S[a]; nn.append(n)
                    me.add(tp(np.array(q)), np.array(nn), [[0, 1, 2]] if sx * sy * sz > 0 else [[0, 2, 1]], m)
    o = me.moved(c, R)
    if mesh is not None: mesh.addm(o); return mesh
    return o


def revolve(prof, m, n=24, axis='x', c=(0, 0, 0), R=None, a0=0.0, a1=2 * pi, crease=30, mesh=None, flip=False):
    """profile [(axial, radius)] revolved about axis; mats may be a list per span; normals creased between spans"""
    prof = np.array(prof, float); k = len(prof); full = abs(a1 - a0 - 2 * pi) < 1e-9
    ang = np.linspace(a0, a1, n + 1); ca, sa = np.cos(ang), np.sin(ang)
    d = np.diff(prof, axis=0); L = np.linalg.norm(d, axis=1); d = d / np.maximum(L, 1e-9)[:, None]
    nr = np.stack([-d[:, 1], d[:, 0]], 1)                    # (axial, radial) normal, outward for profile going +axial
    me = Mesh(); cc = cos(radians(crease))
    for i in range(k - 1):
        if L[i] < 1e-7: continue
        n0 = nr[i] if i == 0 or nr[i] @ nr[i - 1] < cc or L[i - 1] < 1e-7 else unit(nr[i] * 1 + nr[i - 1])
        n1 = nr[i] if i == k - 2 or nr[i] @ nr[i + 1] < cc or L[i + 1] < 1e-7 else unit(nr[i] * 1 + nr[i + 1])
        Pt, Nt = [], []
        for (ax, r), nn in ((prof[i], n0), (prof[i + 1], n1)):
            Pt.append(np.stack([np.full(n + 1, ax), r * ca, r * sa], 1)); Nt.append(np.stack([np.full(n + 1, nn[0]), nn[1] * ca, nn[1] * sa], 1))
        P = np.stack(Pt, 0); N = np.stack(Nt, 0)
        I = np.arange(2 * (n + 1)).reshape(2, n + 1)
        a, b, c_, e = I[0, :-1], I[1, :-1], I[1, 1:], I[0, 1:]
        T = []
        if prof[i, 1] > 1e-6: T.append(np.stack([a, b, e], 1) if prof[i + 1, 1] <= 1e-6 else np.stack([a, c_, e], 1))
        if prof[i + 1, 1] > 1e-6: T.append(np.stack([a, b, c_], 1))
        T = np.concatenate(T)[:, ::-1]
        me.add(P.reshape(-1, 3), N.reshape(-1, 3), T, m[i] if isinstance(m, (list, tuple)) else m)
    if flip:
        P, N, U, M, T = me.arrays(); me = Mesh().add(P, -N, T[:, ::-1], M, U)
    B = {'x': np.eye(3), 'y': np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.]]), 'z': np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])}[axis]
    A = B if R is None else R @ B
    o = me.moved(c, A)
    if mesh is not None: mesh.addm(o); return mesh
    return o


def tube(path, r, m, n=8, closed=False, caps=True, mesh=None, up=None, flat=1.0, sharp=False):
    """swept circle (or ellipse: flat = second radius factor) along a 3-D polyline; r scalar or per point"""
    P = np.asarray(path, float); k = len(P); r = np.broadcast_to(np.asarray(r, float), (k,))
    if closed: t = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    else:
        t = np.empty_like(P); t[1:-1] = unit(unit(P[2:] - P[1:-1]) + unit(P[1:-1] - P[:-2])); t[0] = unit(P[1] - P[0]); t[-1] = unit(P[-1] - P[-2])
    u = np.array(up if up is not None else ([0, 1, 0] if abs(t[0][1]) < 0.9 else [0, 0, 1]), float)
    X = np.empty_like(P); v = u
    for i in range(k):
        if up is not None: v = np.array(up, float)
        v = v - t[i] * (v @ t[i]); v = v / np.linalg.norm(v); X[i] = v
    Y = np.cross(t, X); a = np.arange(n) / n * 2 * pi + (pi / n if n == 4 else 0)
    ca, sa = np.cos(a), np.sin(a)
    V = P[:, None] + r[:, None, None] * (X[:, None] * ca[None, :, None] + Y[:, None] * sa[None, :, None] * flat)
    N = unit(X[:, None] * ca[None, :, None] * flat + Y[:, None] * sa[None, :, None])
    me = mesh if mesh is not None else Mesh()
    grid(V, m, N, closeu=closed, closev=True, flip=False, mesh=me, hard=sharp)
    if caps and not closed:
        for e, sg in ((0, -1), (k - 1, 1)):
            T = [[0, j, j + 1] for j in range(1, n - 1)]
            me.add(V[e], t[e] * sg, np.array(T) if sg > 0 else np.array(T)[:, ::-1], m)
    return me


def loft(S, m, closev=True, caps=(False, False), mesh=None, flip=False, crease=None):
    """sections S[i][j] (same count) -> skin with averaged normals (or creased)"""
    S = np.asarray(S, float); me = mesh if mesh is not None else Mesh()
    if crease is None: grid(S, m, closev=closev, flip=flip, mesh=me)
    else:
        nu, nv = S.shape[:2]; I = np.arange(nu * nv).reshape(nu, nv)
        if closev: I = np.hstack([I, I[:, :1]])
        a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel()
        T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        facet(S.reshape(-1, 3), T[:, ::-1] if flip else T, m, crease, me)
    for e, do in ((0, caps[0]), (-1, caps[1])):
        if do: fan(S[e], m, me, flip=(e == 0) ^ flip)
    return me


def fan(L, m, mesh, flip=False, n=None):
    """flat-ish cap over a closed loop (ear clipping free: CDT on the best plane)"""
    L = np.asarray(L, float); c = L.mean(0)
    nn = np.zeros(3)
    for i in range(len(L)): nn += np.cross(L[i] - c, L[(i + 1) % len(L)] - c)
    nn = unit(nn)
    T = tri2(L @ np.stack([(x := unit(np.cross(nn, [0.31, 0.87, 0.38]))), np.cross(nn, x)], 1))
    if flip: T = T[:, ::-1]; nn = -nn
    mesh.add(L, nn if n is None else n, T, m); return mesh


# ---------------------------------------------------------------- constrained triangulation
def _cdt(V, E, F, mode):
    import bpy  # noqa: F401  (mathutils ships with bpy)
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    r = delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in V], [(int(a), int(b)) for a, b in E], F, mode, 1e-7, True)
    return np.array([[v.x, v.y] for v in r[0]]).reshape(-1, 2), r[2], r[3]


def tri2(loop, holes=(), pts=None, lines=(), extra=False):
    """triangulate a polygon with holes; extra points and constraint polylines (index arrays) allowed.
    vertex order = loop, holes..., pts  -> triangles (ccw in the 2-D chart).  extra=True also returns points that had to be
    created where constraints cross (their indices follow the inputs)"""
    V = [np.asarray(loop, float)] + [np.asarray(h, float) for h in holes]
    E = []; o = 0
    for q in V:
        n = len(q); E += [(o + i, o + (i + 1) % n) for i in range(n)]; o += n
    if pts is not None and len(pts): V.append(np.asarray(pts, float))
    V = np.concatenate(V); n0 = len(V)
    for l in lines: E += [(int(a), int(b)) for a, b in zip(l[:-1], l[1:])]
    sc = max(np.ptp(V[:, 0]), np.ptp(V[:, 1])); c = V.mean(0)
    W, T, orig = _cdt((V - c) / sc, E, [], 0)
    mp = np.array([q[0] if len(q) else -1 for q in orig]); new = np.flatnonzero(mp < 0)
    mp[new] = n0 + np.arange(len(new)); X = W[new] * sc + c; V = np.vstack([V, X])
    T = np.array([[mp[a] for a in t] for t in T if len(t) == 3], int).reshape(-1, 3)
    ctr = V[T].mean(1)
    keep = inside(ctr, np.asarray(loop, float))
    for h in holes: keep &= ~inside(ctr, np.asarray(h, float))
    T = T[keep]
    d1, d2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; a = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    T = T[np.abs(a) > 1e-12]; a = a[np.abs(a) > 1e-12]
    T[a < 0] = T[a < 0][:, ::-1]
    return (T, X) if extra else T


def crosses(a, b, A, B):
    """does the open 2-D segment ab cross any of the segments A[i]B[i] (shared end points do not count)"""
    if len(A) == 0: return False
    d = b - a; e = B - A; w = A - a; den = d[0] * e[:, 1] - d[1] * e[:, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den; u = (w[:, 0] * d[1] - w[:, 1] * d[0]) / den
    return bool(np.any((t > 1e-6) & (t < 1 - 1e-6) & (u > -1e-6) & (u < 1 + 1e-6)))


def inside(p, poly):
    """even-odd test, vectorised"""
    x, y = p[:, 0:1], p[:, 1:2]; a = poly; b = np.roll(poly, -1, 0)
    ya, yb, xa, xb = a[None, :, 1], b[None, :, 1], a[None, :, 0], b[None, :, 0]
    c = (ya > y) != (yb > y)
    with np.errstate(divide='ignore', invalid='ignore'):
        xi = (xb - xa) * (y - ya) / (yb - ya) + xa
    return (np.sum(c & (x < xi), 1) % 2) == 1


def dist_poly(p, poly, closed=True):
    """distance of points to a polyline"""
    a = poly if closed else poly[:-1]; b = np.roll(poly, -1, 0) if closed else poly[1:]
    d = b - a; L2 = np.maximum((d * d).sum(1), 1e-18)
    t = np.clip(((p[:, None] - a[None]) * d[None]).sum(2) / L2[None], 0, 1)
    q = a[None] + t[..., None] * d[None]
    return np.sqrt(((p[:, None] - q) ** 2).sum(2)).min(1)
