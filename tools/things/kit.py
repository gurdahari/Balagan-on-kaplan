"""Small modelling kit for the things people hold, wear, throw or fight with (numpy only, no Blender needed).

A `G` is a bag of triangles in which every corner has its own colour, uv and smoothing group. Pieces can be bent, painted
and joined freely; normals are computed at the very end and weighted by face ("weighted normals"), so a bevel of a single
segment catches the light like a real rounded edge.

Space: metres, +Y up along the gripped axis, +Z forward, +X = the palm side of the right hand (to the holder's left).
`Q.lo` is True while the far level of detail is built: builders then drop bevels and use fewer segments.
"""
import numpy as np
from math import pi, sin, cos, tan, atan2, sqrt, radians, degrees, hypot, acos, floor, ceil
from scipy.interpolate import CubicSpline
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import mapbox_earcut

MATTE, TINT, SHEET, METAL, DARK, LABEL, FABRIC, RUBBER, GLASS, GLOW, PLASTIC, WOOD, FOOD, LEATHER, SCREEN = range(15)


class Q: lo = False


def L(hi, lo): return lo if Q.lo else hi


def seg(n, lo=None): return n if not Q.lo else (lo if lo is not None else max(4, int(round(n * .42))))


def rgb(c):
    """'aabbcc' or 0..1 floats -> array"""
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)]) / 255. if isinstance(c, str) else np.asarray(c, float)


def mix(a, b, t): t = np.asarray(t, float); return rgb(a) * (1 - t[..., None]) + rgb(b) * t[..., None] if t.ndim else rgb(a) * (1 - t) + rgb(b) * t


def unit(v): v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(n < 1e-12, 1, n)


def smooth(x, a=0., b=1.): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- matrices
def Rx(d): c, s = cos(radians(d)), sin(radians(d)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(d): c, s = cos(radians(d)), sin(radians(d)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(d): c, s = cos(radians(d)), sin(radians(d)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def look(d, up=(0, 0, 1)):
    """rotation that takes +Y to d and keeps +Z as close as possible to up"""
    d = unit(d); up = np.array(up, float)
    if abs(d @ up) > .98 * np.linalg.norm(up): up = np.array([1., 0, 0]) if abs(d[0]) < .9 else np.array([0, 1., 0])
    x = unit(np.cross(d, up)); return np.stack([x, d, np.cross(x, d)], 1)


# ---------------------------------------------------------------- the triangle bag
def groups(P, T, crease=40, soft=None):
    """smoothing groups per corner: faces are joined over edges softer than `crease` degrees; edges of a `soft` face (bevels) are always joined"""
    _, idx = np.unique(np.round(P * 2e5).astype(np.int64), axis=0, return_inverse=True); I = idx.ravel()[T]; nt = len(T)
    fn = unit(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])); lo, hi, t, cl, ch = [], [], [], [], []
    for k in range(3):
        a, b = I[:, k], I[:, (k + 1) % 3]; f = a < b; ka, kb = np.full(nt, k), np.full(nt, (k + 1) % 3)
        lo.append(np.where(f, a, b)); hi.append(np.where(f, b, a)); t.append(np.arange(nt)); cl.append(np.where(f, ka, kb)); ch.append(np.where(f, kb, ka))
    lo, hi, t, cl, ch = map(np.concatenate, (lo, hi, t, cl, ch)); o = np.lexsort((t, hi, lo)); lo, hi, t, cl, ch = lo[o], hi[o], t[o], cl[o], ch[o]
    m = np.flatnonzero((lo[1:] == lo[:-1]) & (hi[1:] == hi[:-1])); a, b = t[m], t[m + 1]; d = (fn[a] * fn[b]).sum(1); ok = d > cos(radians(crease))
    if soft is not None: ok |= (soft[a] | soft[b]) & (d > .05)
    m, a, b = m[ok], a[ok], b[ok]; e0 = np.concatenate([3 * a + cl[m], 3 * a + ch[m]]); e1 = np.concatenate([3 * b + cl[m + 1], 3 * b + ch[m + 1]])
    return connected_components(coo_matrix((np.ones(len(e0)), (e0, e1)), shape=(3 * nt, 3 * nt)), directed=False)[1].reshape(-1, 3)


class G:
    """P points, T triangles, per corner: S smoothing group, C colour, U uv; per face: M material, W normal weight, E is a bevel, A how much baked shade it takes"""
    __slots__ = ('P', 'T', 'S', 'C', 'U', 'M', 'W', 'E', 'A')

    def __init__(s, P, T, col=(.8, .8, .8), m=MATTE, crease=40, soft=None, uv=None, w=None, S=None, fc=None):
        P = np.asarray(P, float).reshape(-1, 3); T = np.asarray(T, int).reshape(-1, 3); nt = len(T)
        soft = np.zeros(nt, bool) if soft is None else np.broadcast_to(soft, (nt,)).copy(); m = np.broadcast_to(np.asarray(m), (nt,)); w = np.where(soft, 1e-3, 1.) if w is None else np.broadcast_to(w, (nt,))
        ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); k = ar > 1e-11
        if not k.all():
            T, soft, m, w = T[k], soft[k], m[k], w[k]; S = None if S is None else S[k]; fc = None if fc is None else np.asarray(fc)[k]
            if uv is not None and np.ndim(uv) == 3: uv = np.asarray(uv)[k]
        nt = len(T); s.P, s.T, s.M, s.W, s.E, s.A = P, T, np.array(m, np.uint8), np.array(w, float), soft, np.ones(nt)
        s.S = groups(P, T, crease, soft) if S is None else np.asarray(S)
        if fc is not None: c = np.repeat(np.asarray(fc, float)[:, None], 3, 1)
        elif callable(col): c = np.broadcast_to(col(P), (len(P), 3))[T]
        else: c = rgb(col); c = c[T] if c.ndim == 2 else np.broadcast_to(c, (nt, 3, 3))
        s.C = np.array(c, float); s.U = np.zeros((nt, 3, 2)) if uv is None else np.array(np.asarray(uv, float)[T] if np.ndim(uv) == 2 else uv, float)

    def new(s, **k):
        o = G.__new__(G)
        for a in G.__slots__: setattr(o, a, k.get(a, getattr(s, a)))
        return o
    # rigid and free changes of shape
    def tf(s, M, t=(0, 0, 0)):
        M = np.asarray(M, float); P = s.P @ M.T + np.asarray(t, float)
        if np.linalg.det(M) > 0: return s.new(P=P)
        f = [0, 2, 1]; return s.new(P=P, T=s.T[:, f], S=s.S[:, f], C=s.C[:, f], U=s.U[:, f])
    def mv(s, x=0, y=0, z=0): return s.new(P=s.P + np.array([x, y, z], float) if np.ndim(x) == 0 else s.P + np.asarray(x, float))
    def rx(s, d, c=(0, 0, 0)): c = np.array(c, float); return s.tf(Rx(d), c - Rx(d) @ c)
    def ry(s, d, c=(0, 0, 0)): c = np.array(c, float); return s.tf(Ry(d), c - Ry(d) @ c)
    def rz(s, d, c=(0, 0, 0)): c = np.array(c, float); return s.tf(Rz(d), c - Rz(d) @ c)
    def sc(s, x, y=None, z=None, c=(0, 0, 0)): y = x if y is None else y; z = x if z is None else z; c = np.array(c, float); D = np.diag([x, y, z]).astype(float); return s.tf(D, c - D @ c)
    def at(s, p, d=(0, 1, 0), up=(0, 0, 1)): return s.tf(look(d, up), p)
    def map(s, f): return s.new(P=np.asarray(f(s.P.copy()), float))
    def mir(s): return s.sc(-1, 1, 1)
    def both(s): return join(s, s.mir())
    def inv(s): f = [0, 2, 1]; return s.new(T=s.T[:, f], S=s.S[:, f], C=s.C[:, f], U=s.U[:, f])
    # colour
    def paint(s, f): """f(points of the corners, colours) -> colours"""; return s.new(C=np.clip(f(s.P[s.T], s.C.copy()), 0, 1.6))
    def mul(s, k): return s.new(C=s.C * k)
    def edge(s, k): """worn or shiny edges: bevel faces get lighter (k > 1)"""; return s.new(C=np.where(s.E[:, None, None], np.clip(s.C * k + .03 * (k - 1), 0, 1), s.C))
    def grime(s, a=.12, f=30., seed=1): return s.new(C=s.C * (1 - a * noise(s.P * f, seed)[s.T][..., None]))
    def mat(s, m): return s.new(M=np.full(len(s.T), m, np.uint8))
    def sel(s, k): return s.new(T=s.T[k], S=s.S[k], C=s.C[k], U=s.U[k], M=s.M[k], W=s.W[k], E=s.E[k], A=s.A[k])
    def ao(s, k=1., cast=True): """0 = keeps its full colour, 1 = takes all the baked shade; cast=False: throws no shade on others (fine relief)"""; return s.new(A=np.full(len(s.T), float(k) if cast else -float(k) - 1e-6))
    @property
    def ctr(s): return s.P[s.T].mean(1)
    @property
    def fn(s): A = s.P[s.T]; return unit(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]))
    @property
    def bb(s): A = s.P[np.unique(s.T)]; return A.min(0), A.max(0)

    def normals(s):
        """per corner: sum over the smoothing group of face normal * area * angle * weight"""
        A = s.P[s.T]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(n, axis=1); fn = n / np.maximum(ar, 1e-14)[:, None]; N = np.zeros((s.S.max() + 1, 3))
        for k in range(3):
            a, b = unit(A[:, (k + 1) % 3] - A[:, k]), unit(A[:, (k + 2) % 3] - A[:, k]); an = np.arccos(np.clip((a * b).sum(1), -1, 1)); np.add.at(N, s.S[:, k], fn * (ar * an * s.W)[:, None])
        l = np.linalg.norm(N, axis=1); N = unit(N)[s.S]; bad = l[s.S] < 1e-13; N[bad] = np.repeat(fn[:, None], 3, 1)[bad]; return N


def join(*gs):
    L_ = []
    def fl(x):
        for q in x:
            if q is None: continue
            if isinstance(q, G): L_.append(q)
            else: fl(q)
    fl(gs); o = G.__new__(G); np_ = ns = 0; T, S = [], []
    if not L_: L_ = [G(np.zeros((0, 3)), np.zeros((0, 3), int), S=np.zeros((0, 3), int))]
    for g in L_: T.append(g.T + np_); S.append(g.S + ns); np_ += len(g.P); ns += int(g.S.max()) + 1 if len(g.S) else 0
    o.T, o.S = np.concatenate(T), np.concatenate(S)
    for a in ('P', 'C', 'U', 'M', 'W', 'E', 'A'): setattr(o, a, np.concatenate([getattr(g, a) for g in L_]))
    return o


# ---------------------------------------------------------------- noise
def _h(i, j, k, s): n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.


def noise(P, seed=0):
    """value noise 0..1 at points P"""
    P = np.asarray(P, float); I = np.floor(P).astype(np.int64); f = P - I; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(I[..., 0] + a, I[..., 1] + b, I[..., 2] + c, seed) * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r


def fbm(P, seed=0, o=3): return sum(noise(np.asarray(P) * 2. ** i, seed + 7 * i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))


# ---------------------------------------------------------------- lines
def thin(P, tol):
    """Douglas-Peucker on an open polyline, any dimension"""
    P = np.asarray(P, float); K = np.zeros(len(P), bool); K[[0, -1]] = True; st = [(0, len(P) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; l2 = d @ d; q = P[a + 1:b] - P[a]; e = np.linalg.norm(q - np.outer(np.clip(q @ d / l2, 0, 1), d) if l2 > 1e-18 else q, axis=1); i = int(np.argmax(e))
        if e[i] > tol: K[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return P[K]


def spl(pts, n=16, lo=None, closed=False, tight=False):
    """smooth curve through the points, n samples (evenly in chord length)"""
    P = np.asarray(pts, float); P = np.vstack([P, P[:1]]) if closed else P; d = np.linalg.norm(np.diff(P, axis=0), axis=1); t = np.concatenate([[0], np.cumsum(np.sqrt(d) if not tight else d)])
    k = seg(n, lo); f = CubicSpline(t, P, bc_type='periodic' if closed else 'natural'); X = f(np.linspace(0, t[-1], 400)); c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    u = np.linspace(0, c[-1], k + 1 if closed else k); X = np.stack([np.interp(u, c, X[:, i]) for i in range(X.shape[1])], 1); return X[:-1] if closed else X


def arc(cx, cy, r, a0, a1, n=8, lo=None): a = np.radians(np.linspace(a0, a1, seg(n, lo) + 1)); r = np.broadcast_to(r, (2,)); return np.stack([cx + r[0] * np.cos(a), cy + r[1] * np.sin(a)], 1)


def fillet(pts, closed=True, rs=3, rs_lo=1, soft=False):
    """flat polyline whose corners (x, y[, radius]) are rounded. returns points (and a flag per following span: belongs to a rounding)"""
    return _fillet([tuple(p) for p in pts], 2, closed, rs if not Q.lo else rs_lo, soft)


def _fillet(pts, dim, closed, k, soft):
    n = len(pts); P = np.array([p[:dim] for p in pts], float); R = [p[dim] if len(p) > dim else 0. for p in pts]; out, fl = [], []
    for i in range(n):
        if R[i] <= 0 or (not closed and i in (0, n - 1)) or k == 0: out.append(P[i]); fl.append(False); continue
        a, b = P[i - 1] - P[i], P[(i + 1) % n] - P[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if la < 1e-9 or lb < 1e-9: out.append(P[i]); fl.append(False); continue
        a, b = a / la, b / lb; c = np.clip(a @ b, -1, 1); th = acos(c)                      # inner angle
        if th > pi - .02 or th < .02: out.append(P[i]); fl.append(False); continue
        t = min(R[i] / tan(th / 2), la * .499, lb * .499); r = t * tan(th / 2); m = unit(a + b) * (r / sin(th / 2)); q0, q1 = a * t - m, b * t - m; w = pi - th
        for j in range(k + 1): s_ = j / k; out.append(P[i] + m + (q0 * sin((1 - s_) * w) + q1 * sin(s_ * w)) / sin(w)); fl.append(j < k)
    out = np.array(out); return (out, np.array(fl)) if soft else out


def ring(rx, rz=None, n=16, lo=None, p=2., a0=0.):
    """closed loop in the x-z plane (superellipse, p = 2 round .. 6 boxy), order fits loft() along +Y"""
    rz = rx if rz is None else rz; k = seg(n, lo); a = np.arange(k) / k * 2 * pi + radians(a0); s_, c_ = np.sin(a), np.cos(a); return np.stack([rx * np.sign(s_) * np.abs(s_) ** (2 / p), rz * np.sign(c_) * np.abs(c_) ** (2 / p)], 1)


def rrect(w, d, r, k=3, lo=1):
    """closed loop in the x-z plane: rectangle w (x) by d (z) with corner radius r (or four radii: +x+z, +x-z, -x-z, -x+z)"""
    r = np.broadcast_to(np.asarray(r, float), (4,)); k = lo if Q.lo else k; out = []
    for (sx, sz, a), q in zip(((1, 1, 0), (1, -1, 90), (-1, -1, 180), (-1, 1, 270)), r):
        c = (sx * (w / 2 - q), sz * (d / 2 - q)); out += [(c[0], c[1])] if q <= 0 else [(c[0] + q * sin(radians(a + 90 * j / max(k, 1))), c[1] + q * cos(radians(a + 90 * j / max(k, 1)))) for j in range(k + 1)] if k else [(sx * w / 2, sz * d / 2)]
    return np.array(out)


# ---------------------------------------------------------------- surfaces
def quads(nu, nv, closed=False, P=None):
    """rows nu, columns nv: triangles with (column step) x (row step) = front"""
    I = np.arange(nu * nv).reshape(nu, nv); I = np.hstack([I, I[:, :1]]) if closed else I; a, b, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel()
    if P is None: return np.stack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)], 1).reshape(-1, 3)
    s_ = np.linalg.norm(P[a] - P[c], axis=1) <= np.linalg.norm(P[b] - P[d], axis=1) + 1e-9; s_ = s_[:, None]
    return np.stack([np.where(s_, np.stack([a, b, c], 1), np.stack([a, b, d], 1)), np.where(s_, np.stack([a, c, d], 1), np.stack([b, c, d], 1))], 1).reshape(-1, 3)


def tri(loops):
    """triangulate a polygon with holes (list of [n,2]); front = counter-clockwise"""
    V = np.concatenate(loops); T = np.asarray(mapbox_earcut.triangulate_float64(V.astype(np.float64), np.cumsum([len(l) for l in loops]).astype(np.uint32)), int).reshape(-1, 3)
    a, b = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; f = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0; T[f] = T[f][:, ::-1]; return T


def area2(p): p = np.asarray(p); x, y = p[:, 0], p[:, 1]; return .5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def rect_uv(rect, u, v): r = rect; return np.stack([r[0] + (r[2] - r[0]) * np.asarray(u), r[1] + (r[3] - r[1]) * np.asarray(v)], -1)


def loft(R, col, m=MATTE, caps=(True, True), crease=40, closed=True, uv=None, soft=None, capm=None, capcol=None, capw=1.):
    """skin over loops R[i][j] (same number of points, order as ring()), optional flat caps. soft: flag per row of quads"""
    R = np.asarray(R, float); nu, nv = R.shape[:2]; P = R.reshape(-1, 3); T = quads(nu, nv, closed, P); k = 2 * (nv if closed else nv - 1); sf = None if soft is None else np.repeat(np.asarray(soft, bool), k)
    U = None
    if uv is not None:                                                            # u around (0..1), v along (0..1) into the rectangle
        cu = np.arange(nv + 1) / nv if closed else np.arange(nv) / (nv - 1); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R.mean(1), axis=0), axis=1))]); cv = d / max(d[-1], 1e-9)
        j = T % nv; i = T // nv; w = closed & (j.max(1) == nv - 1) & (j.min(1) == 0) & (nv > 2); j = np.where(w[:, None] & (j == 0), nv, j); U = rect_uv(uv, cu[j], cv[i])
    g = [G(P, T, col, m, crease, sf, U)]
    for e, do in ((0, caps[0]), (-1, caps[1])):
        if not do: continue
        l = R[e]; c = l.mean(0); nn = unit(np.cross(l - c, np.roll(l, -1, 0) - c).sum(0)); x = unit(l[0] - c); x = unit(x - nn * (x @ nn)); y = np.cross(nn, x); t = tri([np.stack([(l - c) @ x, (l - c) @ y], 1)])
        g.append(G(l, t if e else t[:, ::-1], col if capcol is None else capcol, m if capm is None else capm))
    if len(g) == 1: return g[0]
    return resmooth(join(g), crease, capw) if soft is not None else join(g)


def resmooth(g, crease=40, w=None):
    """weld a bag again and compute new smoothing groups"""
    return g.new(S=groups(g.P, g.T, crease, g.E))


def lathe(prof, col, m=MATTE, n=24, lo=None, crease=35, rs=2, rs_lo=0, a0=0., a1=360., uv=None, tol=None):
    """profile [(radius, y[, rounding])] from the bottom to the top along the outside, turned about Y. angle 0 = +Z, growing towards +X"""
    p, sf = _fillet([tuple(q) for q in prof], 2, False, rs_lo if Q.lo else rs, True)
    if Q.lo and tol is not None: p = thin(p, tol); sf = np.zeros(len(p), bool)
    k = seg(n, lo); full = abs(a1 - a0) >= 359.9; a = np.radians(a0 + (a1 - a0) * np.arange(k if full else k + 1) / k); p[:, 0] = np.maximum(p[:, 0], 0)
    R = np.stack([p[:, :1] * np.sin(a), np.repeat(p[:, 1:2], len(a), 1), p[:, :1] * np.cos(a)], 2); return _strip(R, p, col, m, crease, sf[:-1], full, uv)


def _strip(R, p, col, m, crease, soft, closed, uv):
    """like loft, but rows that shrink to a point become a fan of single triangles"""
    nu, nv = R.shape[:2]; P = R.reshape(-1, 3).copy(); T = quads(nu, nv, closed, P); k = nv if closed else nv - 1; sf = np.repeat(soft, 2 * k); U = None
    if uv is not None:
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); cu = np.arange(nv + 1) / k; j = T % nv; i = T // nv; w = closed & (j.max(1) == nv - 1) & (j.min(1) == 0); j = np.where(w[:, None] & (j == 0), nv, j); U = rect_uv(uv, cu[j], (d / d[-1])[i])
    z = p[:, 0] < 1e-9; f = np.where(z[T // nv], (T // nv) * nv, T); dead = (f[:, 0] == f[:, 1]) | (f[:, 1] == f[:, 2]) | (f[:, 0] == f[:, 2]); g = G(P, f[~dead], col, m, crease, sf[~dead], None if U is None else U[~dead]); return g


def frames(P, closed=False, up=None):
    """tangent and two normals along a path without twist (or with a fixed `up`)"""
    k = len(P); t = np.empty_like(P)
    if closed: t = unit(unit(np.roll(P, -1, 0) - P) + unit(P - np.roll(P, 1, 0)))
    else: d = unit(np.diff(P, axis=0)); t[1:-1] = unit(d[1:] + d[:-1]); t[0] = d[0]; t[-1] = d[-1]
    v = np.array(up if up is not None else ((0, 0, 1) if abs(t[0][2]) < .9 else (0, 1, 0)), float); X = np.empty_like(P)
    for i in range(k):
        v = v if up is None else np.array(up, float); v = v - t[i] * (v @ t[i]); v = v / max(np.linalg.norm(v), 1e-9); X[i] = v
    if closed and up is None:                                                     # spread the remaining twist
        a = X[-1] - t[0] * (X[-1] @ t[0]); a = unit(a); an = atan2(np.cross(a, X[0]) @ t[0], a @ X[0]); Yv = np.cross(t, X); q = an * np.arange(k)[:, None] / k; X = X * np.cos(q) + Yv * np.sin(q)
    return t, X, np.cross(t, X)


def rpath(pts, r=None, k=4, lo=1):
    """3-D polyline with rounded corners: points (x, y, z[, radius]); r = radius for all inner corners"""
    pts = [tuple(p) for p in pts]; pts = [p if len(p) > 3 or r is None else p + (r,) for p in pts]; return _fillet(pts, 3, False, lo if Q.lo else k, False)


def tube(path, r, col, m=MATTE, n=10, lo=None, caps=True, closed=False, up=None, sect=None, crease=45, tol=None, uv=None, bev=0., mit=True):
    """round (or `sect`: [k,2] loop scaled by r) bar along a path. caps True flat, 'dome' rounded; bev: small chamfer at flat ends"""
    P = np.asarray(path, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)).astype(float)
    if Q.lo and not closed and len(P) > 2: q = thin(np.c_[P, r * 2], tol or max(.35 * r.max(), 1e-4)); P, r = q[:, :3], q[:, 3] / 2
    t, X, Y = frames(P, closed, up); c = np.stack([np.cos(a := np.arange(k := seg(n, 4 if lo is None else lo)) / k * 2 * pi + (pi / 4 if k == 4 else 0)), np.sin(a)], 1) if sect is None else np.asarray(sect, float)
    if area2(c) < 0: c = c[::-1]
    mt = np.ones(len(P))
    if mit and sect is not None and not closed and len(P) > 2: d = unit(np.diff(P, axis=0)); mt[1:-1] = 1 / np.maximum(np.sqrt((1 + (d[1:] * d[:-1]).sum(1)) / 2), .5)
    row = lambda i, rr, off=0.: P[i] + t[i] * off + rr * (c[:, :1] * X[i] * mt[i] + c[:, 1:] * Y[i]); rows = [row(i, r[i]) for i in range(len(P))]; soft = [False] * (len(P) - 1)
    if closed: rows.append(rows[0]); soft.append(False)
    elif caps == 'dome' and not Q.lo:
        dm = [(cos(q), sin(q)) for q in (radians(50), radians(80))]; rows = [row(0, r[0] * a, -r[0] * b) for a, b in dm[::-1]] + rows + [row(-1, r[-1] * a, r[-1] * b) for a, b in dm]; soft = [False] * (len(rows) - 1)
    elif bev and not Q.lo: rows[0] = row(0, r[0], bev); rows[-1] = row(-1, r[-1], -bev); rows = [row(0, r[0] - bev)] + rows + [row(-1, r[-1] - bev)]; soft = [True] + soft + [True]
    cp = (False, False) if closed or not caps else (caps, caps) if not isinstance(caps, (tuple, list)) else caps
    return loft(rows, col, m, cp, crease, True, uv, soft if any(soft) else None)


def sweep(path, a, b, col, m=MATTE, n=8, lo=None, up=(1, 0, 0), p=2., caps=True, crease=45, uv=None, a0=0.):
    """bar along a path whose oval section changes: half width a along `up`, half thickness b across it, each a number, a list per point or a function of the length 0..1 (p: 2 oval .. 6 boxy)"""
    P = np.asarray(path, float); k = len(P); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= max(d[-1], 1e-9); a, b = (np.broadcast_to(np.asarray(q(d) if callable(q) else q, float), (k,)) for q in (a, b))
    if Q.lo and k > 2: q = thin(np.c_[P, a, b], .4 * max(a.max(), b.max())); P, a, b = q[:, :3], q[:, 3], q[:, 4]
    T, X, Y = frames(P, False, up); w = np.arange(k := seg(n, lo)) / k * 2 * pi + radians(a0) + (pi / 4 if k == 4 else 0); c, s_ = np.cos(w), np.sin(w); c, s_ = np.sign(c) * np.abs(c) ** (2 / p), np.sign(s_) * np.abs(s_) ** (2 / p)
    return loft([P[i] + a[i] * c[:, None] * X[i] + b[i] * s_[:, None] * Y[i] for i in range(len(P))], col, m, (caps, caps) if not isinstance(caps, (tuple, list)) else caps, crease, True, uv)


def _rows(h, b, k):
    """offsets (inset, w) of the rings of a plate of thickness h with bevel b"""
    if b <= 0: return [(0, -h / 2), (0, h / 2)], [False]
    a = [(b * (1 - cos(q)), b * (1 - sin(q))) for q in np.linspace(0, pi / 2, k + 1)] if k > 1 else [(0, b), (b, 0)]
    lo_ = [(i, -h / 2 + w) for i, w in a[::-1]]; hi_ = [(i, h / 2 - w) for i, w in a]; return lo_ + hi_, [True] * k + [False] + [True] * k


def inset(p, d):
    """move a closed loop inwards (counter-clockwise loop) by d"""
    if d == 0: return p
    e = unit(np.roll(p, -1, 0) - p); n = np.stack([-e[:, 1], e[:, 0]], 1); a = np.roll(n, 1, 0); return p + d * (a + n) / np.maximum(1 + (a * n).sum(1), .35)[:, None]


AX = {'z': np.eye(3), 'x': np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]), 'y': np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]])}


def prism(out, h, col, m=MATTE, b=0., ax='x', holes=(), c=(0, 0, 0), crease=35, bs=1, rs=3, rs_lo=1, capm=None, capcol=None, capuv=None, caps=(True, True), wall=True):
    """plate: outline [(u, v[, corner radius])], thickness h, bevel b. ax = direction of the thickness: 'x' (u,v)=(z,y), 'y' (x,z), 'z' (x,y).
    capuv: rectangle in the label sheet for the two big faces (u follows the viewer from the +side, mirrored on the other side)"""
    lp = [fillet(out, True, rs, rs_lo)] + [fillet(q, True, rs, rs_lo) for q in holes]; lp = [l if (area2(l) > 0) == (i == 0) else l[::-1] for i, l in enumerate(lp)]; b = 0 if Q.lo else b
    rw, sf = _rows(h, b, bs); g = []; B = AX[ax]
    for l in lp if wall else ():
        k = len(l); R = np.stack([np.c_[inset(l, i), np.full(k, w)] for i, w in rw]); P = R.reshape(-1, 3); g.append(G(P, quads(len(rw), k, True), col, m, crease, np.repeat(sf, 2 * k)))
    for e, w, do in ((0, rw[0][1], caps[0]), (1, rw[-1][1], caps[1])):
        if not do: continue
        ls = [inset(l, b) for l in lp]; t = tri(ls); V = np.concatenate(ls); uv = None
        if capuv is not None: lo_, hi_ = V.min(0), V.max(0); f = (V - lo_) / (hi_ - lo_); uu = f[:, 0] if (e == 1) == (ax == 'z') else 1 - f[:, 0]; uv = rect_uv(capuv, uu, f[:, 1])
        g.append(G(np.c_[V, np.full(len(V), w)], t if e else t[:, ::-1], col if capcol is None else capcol, m if capm is None else capm, uv=uv, w=50.))
    g = join(g); g = g.new(S=groups(g.P, g.T, crease, g.E)); return g.tf(B, c)


def rbox(size, r, col, m=MATTE, k=1, c=(0, 0, 0), crease=35, lo_r=0.):
    """box (full size) with rounded edges of radius r and k segments"""
    h = np.asarray(size, float) / 2; r = min(lo_r if Q.lo else r, h.min() * .999); P, T, sf = [], [], []; no = 0
    def add(p, t, s_):
        nonlocal no; P.append(np.asarray(p, float)); T.append(np.asarray(t, int) + no); sf.extend([s_] * len(t)); no += len(p)
    i = h - r
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        for sg in (1, -1):
            q = np.zeros((4, 3)); q[:, a] = sg * h[a]; q[:, u] = [-i[u], i[u], i[u], -i[u]]; q[:, v] = [-i[v], -i[v], i[v], i[v]]; add(q, [[0, 1, 2], [0, 2, 3]] if sg > 0 else [[0, 2, 1], [0, 3, 2]], False)
        if r <= 0: continue
        for su in (1, -1):
            for sv in (1, -1):
                q = []
                for j in range(k + 1):
                    t = pi / 2 * j / k
                    for sa in (-1, 1): p = np.zeros(3); p[a] = sa * i[a]; p[u] = su * (i[u] + r * cos(t)); p[v] = sv * (i[v] + r * sin(t)); q.append(p)
                f = []
                for j in range(k): b0 = 2 * j; f += [[b0, b0 + 2, b0 + 3], [b0, b0 + 3, b0 + 1]] if su * sv < 0 else [[b0, b0 + 3, b0 + 2], [b0, b0 + 1, b0 + 3]]
                add(q, f, True)
    if r > 0:
        for sx in (1, -1):
            for sy in (1, -1):
                for sz in (1, -1):
                    S = np.array([sx, sy, sz]); q = []; id_ = {}
                    for a in range(k + 1):
                        for b0 in range(k + 1 - a): c0 = k - a - b0; id_[a, b0] = len(q); q.append(S * (i + r * unit([sin(pi / 2 * a / k), sin(pi / 2 * b0 / k), sin(pi / 2 * c0 / k)])))
                    f = []
                    for a in range(k):
                        for b0 in range(k - a):
                            f.append([id_[a, b0], id_[a + 1, b0], id_[a, b0 + 1]])
                            if b0 < k - a - 1: f.append([id_[a + 1, b0], id_[a + 1, b0 + 1], id_[a, b0 + 1]])
                    add(q, f if sx * sy * sz > 0 else [t[::-1] for t in f], True)
    g = G(np.concatenate(P), np.concatenate(T), col, m, crease, np.array(sf));
    if r > 0:                                                                     # make sure that all windings look outwards
        bad = (g.fn * g.ctr / np.maximum(h, 1e-9)).sum(1) < 0
        if bad.any(): g = g.new(T=np.where(bad[:, None], g.T[:, ::-1], g.T)); g = g.new(S=groups(g.P, g.T, crease, g.E))
    return g.mv(c)


def ball(rx, ry=None, rz=None, col=(.8, .8, .8), m=MATTE, n=16, k=9, lo=None, lok=None, c=(0, 0, 0), a0=-90., a1=90., uv=None):
    """ellipsoid with poles on Y; a0..a1 = range of latitude"""
    ry = rx if ry is None else ry; rz = rx if rz is None else rz; q = np.radians(np.linspace(a0, a1, seg(k, 4 if lok is None else lok) + 1)); return lathe(np.stack([np.cos(q) * (np.abs(np.cos(q)) > 1e-6), np.sin(q)], 1), col, m, n, lo, 80, uv=uv).sc(rx, ry, rz).mv(c)


def ico(r, sub=1, col=(.8, .8, .8), m=MATTE, crease=80):
    f = (1 + sqrt(5)) / 2; V = [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]
    T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [unit(v) for v in V]
    for _ in range(sub):
        md, N = {}, []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in md: md[k] = len(V); V.append(unit(V[a] + V[b]))
            return md[k]
        for a, b, c in T: x, y, z = mid(a, b), mid(b, c), mid(c, a); N += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        T = N
    return G(np.array(V) * r, T, col, m, crease)


def sheet(f, nu, nv, col, m=FABRIC, lo=None, th=0., two=True, uv=None, uv2=None, crease=60, rim=True, back=None):
    """surface f(u, v) -> [..,3] with u to the viewer's right and v up on the front side. th: real thickness with a rim, else two layers on the same points"""
    nu, nv = (nu, nv) if not Q.lo else (lo if lo is not None else (max(1, nu // 3), max(1, nv // 3))); u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); P = np.asarray(f(u, v), float); P = np.moveaxis(P, 0, -1) if P.shape[0] == 3 and P.shape[-1] != 3 else P
    X = P.reshape(-1, 3); T = quads(nv + 1, nu + 1, False, X); UV = None if uv is None else rect_uv(uv, u.ravel(), v.ravel()); g = G(X, T, col, m, crease, uv=UV)
    if not two: return g
    U2 = None if uv is None else rect_uv(uv if uv2 is None else uv2, 1 - u.ravel(), v.ravel())
    if th <= 0: return join(g, G(X, T[:, ::-1], col if back is None else back, m, crease, uv=U2))
    N = np.zeros_like(X); np.add.at(N, T.ravel(), g.normals().reshape(-1, 3)); N = unit(N); A, B = X + N * th / 2, X - N * th / 2; o = [G(A, T, col, m, crease, uv=UV), G(B, T[:, ::-1], col if back is None else back, m, crease, uv=U2)]
    if rim:
        I = np.arange(len(X)).reshape(nv + 1, nu + 1); l = np.concatenate([I[0, :-1], I[:-1, -1], I[-1, :0:-1], I[:0:-1, 0]]); k = len(l); R = np.concatenate([B[l], A[l]]); o.append(G(R, quads(2, k, True), col, m, crease))
    return join(o)


def panel(poly, h, col, m=PLASTIC, dx=None, dy=None, b=0., crease=50, back=None):
    """plate in the x-y plane (thickness along z) cut into a grid so that it can be bent with .map(); poly = shapely polygon with holes"""
    from shapely.geometry import box as sbox, Polygon
    from shapely.geometry.polygon import orient
    x0, y0, x1, y1 = poly.bounds; cx = np.linspace(x0, x1, max(1, int(round((x1 - x0) / dx))) + 1) if dx else np.array([x0, x1]); cy = np.linspace(y0, y1, max(1, int(round((y1 - y0) / dy))) + 1) if dy else np.array([y0, y1]); V, T, id_ = [], [], {}
    def vid(p):
        k = (round(p[0], 6), round(p[1], 6))
        if k not in id_: id_[k] = len(V); V.append(k)
        return id_[k]
    for i in range(len(cx) - 1):
        for j in range(len(cy) - 1):
            q = poly.intersection(sbox(cx[i], cy[j], cx[i + 1], cy[j + 1]))
            for g_ in getattr(q, 'geoms', [q]):
                if g_.geom_type != 'Polygon' or g_.area < 1e-10: continue
                g_ = orient(g_); ls = [np.array(r.coords)[:-1] for r in [g_.exterior, *g_.interiors]]; t = tri(ls); ids = np.array([vid(p) for p in np.concatenate(ls)]); T.append(ids[t])
    V = np.array(V); T = np.concatenate(T); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); S = {tuple(x) for x in e.tolist()}; bd = np.array([x for x in e.tolist() if (x[1], x[0]) not in S])
    n = len(V); A = np.c_[V, np.full(n, h / 2)]; B = np.c_[V, np.full(n, -h / 2)]
    if b > 0 and not Q.lo:                                                        # rim ring pulled in on both faces
        nr = np.zeros((n, 2)); d = unit(V[bd[:, 1]] - V[bd[:, 0]]); o = np.stack([-d[:, 1], d[:, 0]], 1); np.add.at(nr, bd[:, 0], o); np.add.at(nr, bd[:, 1], o); l = np.linalg.norm(nr, axis=1); k = l > .1; nr[k] = nr[k] / l[k][:, None] * np.minimum(2 / l[k], 1.6)[:, None]; A[:, :2] += nr * b; B[:, :2] += nr * b
        a_, b_ = bd[:, 0], bd[:, 1]; C_ = np.c_[V, np.full(n, h / 2 - b)]; D = np.c_[V, np.full(n, -h / 2 + b)]; R = np.concatenate([A, B, C_, D]); q = lambda s0, s1: np.concatenate([np.stack([s0 + a_, s0 + b_, s1 + b_], 1), np.stack([s0 + a_, s1 + b_, s1 + a_], 1)])
        rimT = np.concatenate([q(n, 3 * n), q(2 * n, 0)]); mid = q(3 * n, 2 * n); return G(R, np.concatenate([T, T[:, ::-1] + n, mid, rimT]), col, m, crease, np.concatenate([np.zeros(2 * len(T) + len(mid), bool), np.ones(len(rimT), bool)]))
    a_, b_ = bd[:, 0], bd[:, 1]; side = np.concatenate([np.stack([n + a_, n + b_, b_], 1), np.stack([n + a_, b_, a_], 1)]); return G(np.concatenate([A, B]), np.concatenate([T, T[:, ::-1] + n, side]), col, m, crease)


# ---------------------------------------------------------------- labels
def quad(c, ex, ey, uv=None, col=(1, 1, 1), m=LABEL, off=0., back=False):
    """flat picture: centre c, ex = half width to the viewer's right, ey = half height"""
    c, ex, ey = (np.array(a, float) for a in (c, ex, ey)); n = unit(np.cross(ex, ey)); P = np.array([c - ex - ey, c + ex - ey, c + ex + ey, c - ex + ey]) + n * off; r = uv or (0, 0, 1, 1); U = rect_uv(r, [0, 1, 1, 0], [0, 0, 1, 1]); g = G(P, [[0, 1, 2], [0, 2, 3]], col, m, uv=U)
    return (g if not back else join(g, G(P, [[0, 2, 1], [0, 3, 2]], col, m, uv=rect_uv(r, [1, 0, 0, 1], [0, 0, 1, 1])))).ao(1, False)


def band(prof, a0, a1, uv, n=10, lo=None, col=(1, 1, 1), m=LABEL):
    """label on a turned body: profile [(radius, y)], from angle a0 to a1 (0 = front +Z, + towards +X)"""
    return lathe(prof, col, m, n, lo, 60, 0, 0, a0, a1, uv)


def decal(g, uv, c, ex, ey, off=.0004, nmin=.3, col=(1, 1, 1), m=LABEL, depth=None, poly=None):
    """picture projected on existing geometry: centre c, half axes ex (right) and ey (up); the covered triangles are clipped and lifted"""
    c, ex, ey = (np.array(a, float) for a in (c, ex, ey)); nn = unit(np.cross(ex, ey)); N = g.normals(); A = g.P[g.T]; d = A - c; x = d @ ex / (ex @ ex); y = d @ ey / (ey @ ey); z = d @ nn; k = (g.fn @ nn > nmin) & (x.max(1) > -1) & (x.min(1) < 1) & (y.max(1) > -1) & (y.min(1) < 1)
    if depth is not None: k &= np.abs(z).min(1) < depth
    P, T, U = [], [], []; no = 0; pl = np.array(poly if poly is not None else [(-1, -1), (1, -1), (1, 1), (-1, 1)], float); NN = []
    for t in np.flatnonzero(k):
        V = np.c_[x[t], y[t], A[t], N[t]]
        for i in range(len(pl)):
            p0, e = pl[i], pl[(i + 1) % len(pl)] - pl[i]; s_ = e[0] * (V[:, 1] - p0[1]) - e[1] * (V[:, 0] - p0[0]); W = []
            for j in range(len(V)):
                q = (j + 1) % len(V)
                if s_[j] >= 0: W.append(V[j])
                if (s_[j] >= 0) != (s_[q] >= 0): f = s_[j] / (s_[j] - s_[q]); W.append(V[j] + (V[q] - V[j]) * f)
            V = np.array(W)
            if len(V) < 3: break
        if len(V) < 3: continue
        n_ = unit(V[:, 5:8]); P.append(V[:, 2:5] + n_ * off); NN.append(n_); U.append(rect_uv(uv, (V[:, 0] + 1) / 2, (V[:, 1] + 1) / 2)); T += [[no, no + i, no + i + 1] for i in range(1, len(V) - 1)]; no += len(V)
    if not T: return None
    P, U = np.concatenate(P), np.concatenate(U); K = np.round(P * 1e5).astype(np.int64); _, i, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); return G(P[i], inv.ravel()[np.array(T)], col, m, 60, uv=U[i]).ao(1, False)


def clip(g, n, d, cap=None, m=MATTE):
    """keep the side n.p < d; the hole is closed with colour `cap`"""
    n = unit(n); A = g.P[g.T]; s_ = A @ n - d; keep = (s_ <= 1e-9).all(1); cut = ~keep & (s_ < -1e-9).any(1); P, T, S, C, U, F, sg = [], [], [], [], [], [], []; no = 0
    for t in np.flatnonzero(cut):
        q = []
        for j in range(3):
            e = (j + 1) % 3
            if s_[t, j] <= 0: q.append((A[t, j], g.S[t, j], g.C[t, j], g.U[t, j], s_[t, j] > -1e-9))
            if (s_[t, j] <= 0) != (s_[t, e] <= 0): f = s_[t, j] / (s_[t, j] - s_[t, e]); q.append((A[t, j] + (A[t, e] - A[t, j]) * f, -1, g.C[t, j] * (1 - f) + g.C[t, e] * f, g.U[t, j] * (1 - f) + g.U[t, e] * f, True))
        on = [i for i in range(len(q)) if q[i][4] and q[(i + 1) % len(q)][4]]
        for i in on: sg.append((q[i][0], q[(i + 1) % len(q)][0]))
        for i in range(1, len(q) - 1): T.append([no, no + i, no + i + 1]); C.append([q[0][2], q[i][2], q[i + 1][2]]); U.append([q[0][3], q[i][3], q[i + 1][3]]); F.append(t)
        P += [x[0] for x in q]; no += len(q)
    a = g.sel(keep)
    if not T: return a
    F = np.array(F); b = G(np.array(P), np.array(T), (1, 1, 1), 0, uv=np.array(U));
    if len(b.T) != len(F): return a
    b.C = np.array(C, float); b.M = g.M[F]; b.W = g.W[F]; b.E = g.E[F]; b.A = g.A[F]; r = join(a, b); r = r.new(S=groups(r.P, r.T, 50, r.E))
    if cap is None: return r
    x = unit(np.cross(n, [.3, .8, .5])); y = np.cross(n, x); lp = chain([(np.array([p @ x, p @ y]), np.array([q @ x, q @ y])) for p, q in sg]); o = [r]
    lp = sorted([l if area2(l) > 0 else l[::-1] for l in lp if len(l) > 2], key=lambda l: -area2(l))
    if lp: t = tri([lp[0]]); V = np.concatenate([lp[0]]); X = V[:, :1] * x + V[:, 1:] * y + n * d; o.append(G(X, t, cap, m, w=50.))
    return join(o)


def chain(sg, tol=1e-6):
    """segments -> closed loops"""
    key = lambda p: (round(float(p[0]) / 2e-6), round(float(p[1]) / 2e-6)); nx = {}
    for a, b in sg:
        if np.linalg.norm(a - b) > 1e-7: nx.setdefault(key(a), []).append((key(b), b))
    out = []
    while nx:
        k0 = next(iter(nx)); k = k0; l = []
        while k in nx:
            c, p = nx[k].pop()
            if not nx[k]: del nx[k]
            l.append(p); k = c
            if k == k0: break
        if len(l) > 2: out.append(np.array(l))
    return out


def skin(g, rect, how='y', u=(0., 1.), v=(0., 1.), rng=None, along=None, m=LABEL):
    """lays a picture of the sheet on a whole piece (its colours tint the picture).
    how 'x' 'y' 'z': round that axis, the long side of the picture along it, mirrored at the back so that no seam shows; 'box': on every face from the side it looks to"""
    A = g.P[g.T]; lo, hi = g.bb if rng is None else (np.array(rng[0], float), np.array(rng[1], float)); d = np.maximum(hi - lo, 1e-6)
    if how in 'xyz' and len(how) == 1:
        a = 'xyz'.index(how); b, c = (a + 1) % 3, (a + 2) % 3; q = A - (lo + hi) / 2; s_ = (A[..., a] - lo[a]) / d[a]; t = np.abs(np.arctan2(q[..., c], q[..., b])) / pi if a != 1 else np.abs(np.arctan2(q[..., 0], q[..., 2])) / pi
    else:
        L_ = 'xyz'.index(along) if along else int(np.argmax(d)); n = np.abs(g.fn).argmax(1); s_ = np.zeros(A.shape[:2]); t = np.zeros(A.shape[:2]); w = max(d[i] for i in range(3) if i != L_)
        for a in range(3):
            k = n == a; o = [i for i in range(3) if i != a]; p = L_ if L_ in o else o[0]; r = o[0] if o[1] == p else o[1]; s_[k] = (A[k][..., p] - lo[p]) / (d[L_] if p == L_ else w * 1.6); t[k] = (A[k][..., r] - lo[r]) / w
    s_ = np.clip(u[0] + (u[1] - u[0]) * s_, 0, 1); t = np.clip(v[0] + (v[1] - v[0]) * t, 0, 1); return g.new(U=rect_uv(rect, s_, t), M=np.full(len(g.T), m, np.uint8))


# ---------------------------------------------------------------- bending helpers for .map()
def bend_x(k):
    """bend a flat piece in the x-y plane about the y axis with curvature k (1/radius): the sides move to -z"""
    def f(P): a = P[:, 0] * k; r = 1 / k + P[:, 2]; return np.stack([np.sin(a) * r, P[:, 1], np.cos(a) * r - 1 / k], 1)
    return f if abs(k) > 1e-9 else (lambda P: P)


def bend_y(k):
    """bend about the x axis: the ends (in y) move to -z"""
    def f(P): a = P[:, 1] * k; r = 1 / k + P[:, 2]; return np.stack([P[:, 0], np.sin(a) * r, np.cos(a) * r - 1 / k], 1)
    return f if abs(k) > 1e-9 else (lambda P: P)


def taper(y0, y1, k0, k1, cx=0., cz=0.):
    """scale x and z linearly between two heights"""
    def f(P): t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1); s_ = k0 + (k1 - k0) * t; P[:, 0] = cx + (P[:, 0] - cx) * s_; P[:, 2] = cz + (P[:, 2] - cz) * s_; return P
    return f
