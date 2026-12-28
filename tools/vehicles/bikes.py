"""Two-wheelers: motorbike, police motorbike, delivery scooter, rental kick scooter, hire bicycle.
The front end (fork, bars, lamp, mudguard) is the mesh 'steer': it turns about parts.steer.axis (pointing up along the head tube), the front
wheel turns with it.  Every builder runs twice: full and with lo=True for the LOD."""
import bpy  # noqa: F401
from boxy import *


def outward(m, c=None, axis=None):
    """closed sweeps: make sure the winding points away from the sweep's own centre line; locks the winding"""
    P, N, U, M, T = m.arrays(); T = T.copy(); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); vol = np.einsum('ij,ij->', P[T].mean(1) - P.mean(0), g)
    if vol < 0: T = T[:, ::-1]; N = -N
    o = Mesh(); o.add(P, N, T, np.where(M < LOCK, M + LOCK, M), U); return o


def hull(K, mat, m=12, n=16, mesh=None, axis='z', caps=True, under=None, uy=-.55, top=None, ty=.6, shear=0.0, split=None, dome=0.0):
    """smooth body through super-elliptic sections K = [(t, c, half width, half height, power)]; t runs along z (or y), c is the height (or z) of the centre.
    under / top: other material where the normal points down / up"""
    K = np.array([tuple(q) + (2.4,) * (5 - len(q)) for q in K], float); s = np.concatenate([[0], np.cumsum(np.maximum(1e-3, np.linalg.norm(np.diff(K[:, :4], axis=0), axis=1)))]); s /= s[-1]
    u = np.linspace(0, 1, m); u = .55 * u + .45 * (.5 - .5 * np.cos(pi * u)); Q = np.stack([PchipInterpolator(s, K[:, i])(u) if len(K) > 2 else np.interp(u, s, K[:, i]) for i in range(5)], 1)
    if dome:                                                                      # rounded ends: rings shrinking along a quarter ellipse; depth = dome x smaller half axis
        th = np.radians([90, 56, 26] if n > 8 else [90]); e0, e1 = Q[0], Q[-1]; g0, g1 = np.sign(Q[0, 0] - Q[1, 0]), np.sign(Q[-1, 0] - Q[-2, 0])
        ring = lambda e, g, t: [e[0] + g * dome * min(e[2], e[3]) * sin(t), e[1], max(1e-5, e[2] * (cos(t) * .55 + .45 * (1 - (t / (pi / 2)) ** 3))), max(1e-5, e[3] * (cos(t) * .55 + .45 * (1 - (t / (pi / 2)) ** 3))), e[4]]
        Q = np.vstack([[ring(e0, g0, t) for t in th], Q, [ring(e1, g1, t) for t in th[::-1]]])
    a = np.arange(n) / n * 2 * pi + pi / n; sg = lambda v, p: np.sign(v) * np.abs(v) ** p; X = np.array([[(max(q[2], 1e-5) * sg(cos(b), 2 / q[4]), q[1] + max(q[3], 1e-5) * sg(sin(b), 2 / q[4]) + 0, q[0] + shear * max(q[3], 1e-3) * sin(b)) for b in a] for q in Q])
    if axis == 'y': X = X[..., [0, 2, 1]]
    if axis == 'x': X = X[..., [2, 1, 0]]
    o = Mesh(); grid(X, mat if split is None else PAINT, closev=True, mesh=o)
    caps = caps and not dome
    if caps:
        for e in (0, -1): c = X[e].mean(0); L = X[e]; T = [[0, j, j + 1] for j in range(1, n - 1)]; nn = unit(X[e].mean(0) - X[1 if e == 0 else -2].mean(0)); T = np.array(T); g = np.cross(L[T[:, 1]] - L[T[:, 0]], L[T[:, 2]] - L[T[:, 0]]).sum(0); o.add(L, nn, T if g @ nn > 0 else T[:, ::-1], mat)
    P, N, U, M, T = o.arrays(); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); vol = np.einsum('ij,ij->', P[T].mean(1) - P.mean(0), g)
    k = len(T) - (2 * (n - 2) if caps else 0)
    if vol < 0: T = T.copy(); T[:k] = T[:k][:, ::-1]; N = N.copy(); i = np.unique(T[:k]); N[i] *= -1; g[:k] *= -1
    gn = unit(g); mm = np.full(len(T), mat)
    if under is not None: mm[gn[:, 1] < uy] = under
    if top is not None: mm[gn[:, 1] > ty] = top
    if split is not None: mm = split(P[T].mean(1), gn, mm)
    o = Mesh()
    for q in np.unique(mm): o.add(P, N, T[mm == q], int(q) + LOCK, U)
    o.weld()
    if mesh is not None: mesh.addm(o); return mesh
    return o


def bvh(*ms):
    from mathutils.bvhtree import BVHTree
    V, F, o = [], [], 0
    for m in ms: P, N, U, M, T = m.arrays(); V += P.tolist(); F += (T + o).tolist(); o += len(P)
    return BVHTree.FromPolygons(V, F, all_triangles=True)


def drape(src, c, du, dv, mat, uv=None, nu=6, nv=4, off=.0025, dist=.35, mesh=None, skew=0.0, clip=None):
    """patch c + a du + b dv (a, b in -1..1) projected onto the surface of src (Mesh or list) against its normal du x dv; for lamps, stripes and stickers"""
    from mathutils import Vector
    bv = src if hasattr(src, 'ray_cast') else bvh(*(src if isinstance(src, (list, tuple)) else [src])); c, du, dv = [np.array(q, float) for q in (c, du, dv)]; n = unit(np.cross(du, dv)); P, N, V = [], [], []; u0, v0, u1, v1 = uv if uv is not None else (0, 0, 0, 0)
    for a in np.linspace(-1, 1, nu + 1):
        for b in np.linspace(-1, 1, nv + 1):
            q = c + (a + skew * b) * du + b * dv; h = bv.ray_cast(Vector(q + n * dist), Vector(-n), 2 * dist); loc, nn = (np.array(h[0]), np.array(h[1])) if h[0] is not None else (None, None)
            P.append(q * np.nan if loc is None else loc + n * off / max(.35, abs(nn @ n))); V.append((u0 + (u1 - u0) * (a + 1) / 2, v0 + (v1 - v0) * (b + 1) / 2))
    P = np.array(P); ok = ~np.isnan(P[:, 0])
    if not ok.all():
        from scipy.spatial import cKDTree
        C = np.array([c + (a + skew * b) * du + b * dv for a in np.linspace(-1, 1, nu + 1) for b in np.linspace(-1, 1, nv + 1)]); j = cKDTree(C[ok]).query(C[~ok])[1]; dp = ((P[ok] - C[ok]) @ n)[j]; P[~ok] = C[~ok] + n * dp[:, None]
    o = grid(P.reshape(nu + 1, nv + 1, 3), mat if mat >= LOCK else mat + LOCK, uv=np.array(V))
    if mesh is not None: mesh.addm(o)
    return o


def fender(c, R, hw, a0, a1, mat, n=12, lip=.022, crown=.010, t=.005, mesh=None, inner=DARK, taper=(1, 1), x=None):
    """mudguard around a wheel centre c (x, y, z); angles from +z upwards"""
    me = mesh if mesh is not None else Mesh(); A = np.radians(np.linspace(a0, a1, n)); X = np.array([(-1, -lip), (-1, 0), (-.55, crown * .7), (0, crown), (.55, crown * .7), (1, 0), (1, -lip)]) if x is None else np.array(x); w = np.interp(np.linspace(0, 1, n), [0, .5, 1], [taper[0], 1, taper[1]])
    if x is None and n <= 6: X = np.array([(-1, -lip * .5), (0, crown), (1, -lip * .5)])
    f = lambda d: np.array([[(c[0] + p * hw * w[i], c[1] + (R + q - d) * sin(b), c[2] + (R + q - d) * cos(b)) for p, q in X] for i, b in enumerate(A)])
    for d, fl, m in ((0, False, mat), (t, True, inner)): G = grid(f(d), m, flip=fl); P, N, U, M, T = G.arrays(); r = P - np.array(c); r[:, 0] = 0; me.addm(facing_out(G, c, not fl))
    E = np.stack([f(0), f(t)], 0); 
    for e in (0, -1) if n > 6 else (): grid(np.stack([E[0][e], E[1][e]], 0), mat, mesh=me)
    return me


def facing_out(m, c, out=True):
    """radial winding about an x axis through c"""
    P, N, U, M, T = m.arrays(); c = np.asarray(c, float); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); r = P[T].mean(1) - c; r[:, 0] = 0; s = (g * r).sum()
    if (s > 0) != out: T = T[:, ::-1]; N = -N
    o = Mesh(); o.add(P, N, T, np.where(M < LOCK, M + LOCK, M), U); return o


def spokewheel(R, w, rr, ns=5, n=28, face=METAL, discs=((.145, .062),), hub=(.045, .075), style='y', lo=False, tread=RUBBER, sprocket=None):
    """motorcycle wheel: round-crown tyre, cast spokes, brake discs [(radius, x)]"""
    me = Mesh(); h = w / 2; k = 12 if lo else n; ph = np.linspace(-.12, pi + .12, 5 if lo else 9); pr = [(-h * cos(a) * (1 if abs(cos(a)) < .98 else .97), rr + (R - rr) * max(-.06, sin(a)) ** .85 if sin(a) > 0 else rr - .004) for a in ph]
    revolve(pr, tread, k, crease=70, mesh=me)
    if lo: revolve([(-.01, 0), (-.01, rr * .3), (-.008, rr)], face, k, mesh=me, crease=20, flip=True); revolve([(.008, rr), (.01, rr * .3), (.01, 0)], face, k, mesh=me, crease=20); return me
    revolve([(-h * .74, rr + .002), (-h * .70, rr - .014), (-h * .45, rr - .020), (h * .45, rr - .020), (h * .70, rr - .014), (h * .74, rr + .002)], face, k, crease=35, mesh=me, flip=True)
    r1 = rr - .018; revolve([(-hub[1], 0), (-hub[1], hub[0]), (hub[1], hub[0]), (hub[1], 0)], face, 14, crease=30, mesh=me)
    for i in range(ns):
        a = 2 * pi * i / ns + pi / 2; d = lambda r, t: np.array([0, r * cos(a + t), r * sin(a + t)])
        if style == 'y':
            rm = hub[0] + (r1 - hub[0]) * .45; tube([d(hub[0] * .8, 0), d(rm, 0)], [.022, .015], face, 4, caps=False, mesh=me, up=(1, 0, 0), flat=.75)
            for s in (-1, 1): tube([d(rm - .008, 0), d((rm + r1) / 2, s * .14), d(r1, s * .23)], [.014, .011, .013], face, 4, caps=False, mesh=me, up=(1, 0, 0), flat=.7)
        else: tube([d(hub[0] * .8, .10), d((hub[0] + r1) / 2, .05), d(r1, 0)], [.024, .015, .018], face, 4, caps=False, mesh=me, up=(1, 0, 0), flat=.7)
    for rd, x in discs:
        for sg, q in ((1, x),):
            t = .0025; revolve([(q - t, rd * .66), (q - t, rd), (q + t, rd), (q + t, rd * .66)], METAL, 22, crease=20, mesh=me); revolve([(q - t, .03), (q - t, rd * .67)], DARK, 12, crease=20, mesh=me); revolve([(q + t, rd * .67), (q + t, .03)], DARK, 12, crease=20, mesh=me)
    if sprocket: rd, x = sprocket; revolve([(x - .003, 0), (x - .003, rd), (x + .003, rd), (x + .003, 0)], DARK, 22, crease=20, mesh=me)
    return me


def barset(M, pts, r=.011, grip=(.11, .017), m=DARK, lo=False, levers=True):
    """handlebar through the points of the left half (outer end first); returns the grip centre"""
    L = np.array(pts, float); R = (L * [-1, 1, 1])[::-1]; C = np.vstack([L, R]) if abs(L[-1, 0]) > 1e-3 else np.vstack([L, R[1:]]); C = spline_pts(C, .02) if not lo else C; C = resample(C, 9 if lo else 21); tube(C, r, m, 4 if lo else 8, mesh=M); d = unit(L[1] - L[0]); g = []
    for sx in (1, -1):
        S = np.array([sx, 1, 1]); a, b = L[0] * S - d * S * .004, (L[0] + d * grip[0]) * S; tube([a, b], grip[1], RUBBER, 5 if lo else 10, mesh=M); g.append((a + b) / 2)
        if not lo and levers: o = (L[0] + d * (grip[0] + .02)) * S; box(o, (.035, .034, .040), DARK, .006, mesh=M); f = np.array([0, -.008, .055]); tube([o + f * .5, o + f + d * S * -.02, L[0] * S + f * 1.15 + d * S * .01], .0055, METAL, 5, mesh=M, flat=1.5)
    return g


def rmirror(M, foot, c, w=.13, h=.075, sx=1, m=DARK, lo=False):
    S = np.array([sx, 1, 1]); f, c = np.array(foot) * S, np.array(c, float) * S; tube([f, (f + c) / 2 + [sx * .01, .012, .01], c + [0, -h * .2, .015]], .006, DARK, 4 if lo else 5, caps=False, mesh=M); M.addm(pt.superbox((0, 0, 0), (w, h, .045), m, 10, 5, (.55, .55), cutz=-.012).moved(c)) if not lo else box(c, (w * .9, h * .9, .03), m, 0, mesh=M)
    if not lo: a = np.arange(10) / 10 * 2 * pi; sg = lambda v, p: np.sign(v) * np.abs(v) ** p; M.add(np.stack([c[0] + sg(np.cos(a), .55) * w * .45, c[1] + sg(np.sin(a), .55) * h * .44, 0 * a + c[2] - .0135], 1), [0, 0, -1], [[0, j + 1, j] for j in range(1, 9)], CHROME + LOCK)


def blinker(M, base, c, sx=1, lo=False):
    if lo: return
    S = np.array([sx, 1, 1]); b, c = np.array(base) * S, np.array(c) * S
    if not lo: tube([b, c], .006, DARK, 4, caps=False, mesh=M)
    M.addm(pt.superbox(c, (.045, .028, .060), IND, 6 if lo else 8, 2 if lo else 4, (.8, .7)))


def stand(lo, pv, d0, d1, L, r=.010, two=0.0, foot=.05):
    """side stand (two = 0) or centre stand (two = half track): modelled folded along d0; turning by 'open' about 'axis' swings it to d1.  returns mesh, part, foot point when deployed"""
    M = Mesh(); pv, d0, d1 = np.array(pv, float), unit(np.array(d0, float)), unit(np.array(d1, float)); ax = unit(np.cross(d0, d1)); an = float(np.arccos(np.clip(d0 @ d1, -1, 1))); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rt = (np.eye(3) + sin(an) * K + (1 - cos(an)) * K @ K).T
    pts = [pv, pv + d1 * L] if two == 0 else None; f = pv + d1 * L; n = 3 if lo else 6
    if two == 0: tube([pv, pv + d1 * L], r, METAL, n, mesh=M); box(f + [.006, -.002, 0], (.045, .008, foot), METAL, 0, mesh=M)
    else:
        for sx in (1, -1): p = pv * [sx, 1, 1] if pv[0] else pv + [sx * two * .7, 0, 0]; q = f + [sx * two, 0, 0]; tube([p, q + [0, .012, 0]], r, METAL if False else DARK, n, mesh=M); tube([q + [0, .010, .035], q + [0, .010, -.045]], r * .9, DARK, n, mesh=M)
        tube([f + [-two * .95, .05, 0], f + [two * .95, .05, 0]], r * .8, DARK, n, mesh=M)
    P, N, U, Mt, T = M.arrays(); o = Mesh(); o.add((P - pv) @ Rt.T + pv, N @ Rt.T, T, Mt, U); return o, dict(pivot=[round(float(v), 4) for v in pv], axis=[round(float(v), 4) for v in ax], open=round(an, 4)), f


def bikefinish(parts_fn, inf, wheels, parts, extra, ao=True, seats=None, lights=None, optional=()):
    """assemble full + LOD, bake, metadata"""
    import finish, registry
    g = parts_fn(False); W = wheels; finish.orient(g, W, verbose=True); lo = parts_fn(True); lod = Mesh()
    for k, m in lo.items():
        if not k.startswith('wheel') and k not in optional: lod.addm(m)
    for w in W: lod.addm(lo[w.get('mesh', 'wheel')].moved((w['x'], w['y'], w['z'])))
    t = {'low': lod}; finish.orient(t, (), verbose=False); g['lod'] = t['low']; finish.unlock(g)
    for m in g.values(): m.weld()
    c = dict(wheels=W, seats=seats, **(lights or {})); meta = registry.base_meta(c, g, inf, optional); X = np.concatenate([m.arrays()[0] for k, m in g.items() if k in ('body', 'steer')]); meta['wid'] = round(2 * float(np.abs(X[:, 0]).max()), 3); meta['hei'] = round(float(X[:, 1].max()), 3); meta['z0'], meta['z1'] = [round(float(v), 3) for v in (min(X[:, 2].min(), W[1]['z'] - W[1]['r']), max(X[:, 2].max(), W[0]['z'] + W[0]['r']))]; meta['len'] = round(meta['z1'] - meta['z0'], 3); meta['wheelbase'] = round(W[0]['z'] - W[1]['z'], 4); meta.update(extra)
    if ao:
        op = list(optional); finish.bake_ao(g, W, n=32, dist=.5, skip=op, only=[k for k in g if k not in op])
        for k in op: finish.bake_ao(g, W, n=32, dist=.5, skip=[j for j in op if j != k], only=[k])
    return g, parts, meta


STAND = {'motorbike': lambda lo: stand(lo, (.120, .255, -.10), (.10, .02, -1), (.36, -.92, -.12), .245, .010),
         'scooter': lambda lo: stand(lo, (0, .175, -.36), (0, .10, -1), (0, -1, -.32), .180, .010, two=.125),
         'escooter': lambda lo: stand(lo, (.075, .100, -.12), (.06, .10, -1), (.42, -.90, -.10), .098, .007, foot=.035),
         'bicycle': lambda lo: stand(lo, (.060, .290, -.20), (.10, .12, -1), (.40, -.90, -.15), .292, .009)}


def stand_meta(n):
    _, p, f = STAND[n](True); return p, round(float(atan2(f[1], f[0])) if n != 'scooter' else 0.0, 3)


# ================================================================ motorbike (naked roadster)
def _moto(lo):
    g = defaultdict(Mesh); B, S = g['body'], g['steer']; H = lambda K, m, n=12, k=16, **a: hull(K, m, max(3, n // 3) if lo else n, 6 if lo else k, **a); T = lambda P, r, m, n=6, **a: tube(P, r, m, 3 if lo else n, **a) if not lo or np.max(r) > .0105 else Mesh(); fa, ra = np.array([0, .300, .715]), np.array([0, .315, -.715]); up = np.array([0, cos(.43), -sin(.43)])
    # ---- frame, engine
    for sx in (1, -1):
        T([(sx * .045, .87, .40), (sx * .105, .74, .22), (sx * .125, .56, -.08), (sx * .115, .40, -.20)], .024, METAL, 6, mesh=B); T([(sx * .11, .66, -.02), (sx * .10, .74, -.30), (sx * .055, .80, -.62)], .013, DARK, 5, mesh=B)
        if not lo: T([(sx * .115, .44, -.20), (sx * .10, .60, -.28), (sx * .085, .755, -.44)], .012, DARK, 5, mesh=B); T([(sx * .055, .82, .37), (sx * .13, .52, .26), (sx * .12, .30, .14)], .014, METAL, 5, mesh=B)
        # swing arm
        box((sx * .112, .365, -.46), (.030, .060, .56), METAL, .008 if not lo else 0, R=rotx(-.17), mesh=B); 
        if not lo: revolve([(0, 0), (0, .022), (.022, .022), (.022, 0)], DARK, 8, 'x', ra + [sx * .118, 0, 0], R=roty(0 if sx > 0 else pi), mesh=B)
    B.addm(H([(-.17, .40, .125, .125, 3), (-.08, .385, .150, .150, 3.4), (.12, .37, .150, .140, 3.4), (.24, .36, .110, .100, 3)], METAL, 9, 14, under=DARK))                    # crank case
    cy = Mesh(); box((0, 0, 0), (.30, .27, .20), DARK, .012 if not lo else 0, mesh=cy)
    if not lo: [box((0, y, 0), (.325, .010, .225), METAL, 0, mesh=cy, faces='xXyYzZ') for y in (-.09, -.055, -.02, .015, .05)]; box((0, .115, 0), (.27, .07, .18), METAL, .015, mesh=cy)
    B.addm(cy.moved((0, .575, .12), rotx(.38)))
    if not lo:
        revolve([(0, .098), (.022, .095), (.034, .075), (.036, 0)], DARK, 16, 'x', (-.148, .385, .02), R=roty(pi), mesh=B); revolve([(0, .085), (.020, .082), (.030, .062), (.032, 0)], DARK, 16, 'x', (.148, .385, .10), mesh=B); box((.150, .36, -.10), (.03, .12, .13), DARK, .02, mesh=B)
        box((0, .555, .355), (.30, .28, .035), DARK, .006, mesh=B); [box((0, y, .374), (.27, .006, .006), METAL, 0, mesh=B, faces='yYZ') for y in np.linspace(.45, .66, 9)]
        for sx in (1, -1): box((sx * .165, .555, .345), (.03, .30, .06), DARK, .008, mesh=B)
    # exhaust
    for x in ((-.06, .06) if not lo else (0,)): T(spline_pts([(x, .62, .235), (x * 1.15, .53, .325), (x * 1.1, .36, .325), (x, .235, .20), (x * .7 - .02, .215, -.02)], .05) if not lo else [(x, .60, .24), (x, .35, .33), (x, .22, .05)], .021, METAL, 8, caps=False, mesh=B)
    T([(-.03, .215, 0), (-.06, .235, -.16), (-.135, .30, -.30), (-.158, .345, -.40)], .026, METAL, 8, mesh=B); d = unit(np.array([-.015, .13, -.40])); E = Mesh(); revolve([(0, .030), (.03, .052), (.05, .056), (.34, .056), (.36, .050), (.385, .046), (.386, .030), (.34, .028)] if not lo else [(0, .03), (.05, .055), (.38, .05), (.38, 0)], [METAL, METAL, METAL, DARK, DARK, DARK, DARK] if not lo else METAL, 14 if not lo else 6, 'y', mesh=E); B.addm(E.moved((-.160, .345, -.395), frame(d)))
    # shock, chain, stand, pegs
    if not lo:
        sp = np.linspace(0, 1, 34); a, b = np.array([0, .66, -.17]), np.array([0, .42, -.30]); ax = unit(b - a); e1 = np.array([1., 0, 0]); e2 = np.cross(ax, e1); T([a + (b - a) * t + (e1 * cos(t * 6.2 * 2 * pi) + e2 * sin(t * 6.2 * 2 * pi)) * .034 for t in sp], .0065, PAINT2, 4, mesh=B); T([a, b], .018, METAL, 6, mesh=B)
        for y0, y1 in ((.448, .388), (.332, .246)): grid(np.array([[(.088, y0, -.17), (.102, y0, -.17)], [(.088, y1, -.715), (.102, y1, -.715)]]), DARK, mesh=B); grid(np.array([[(.088, y0 - .012, -.17), (.102, y0 - .012, -.17)], [(.088, y1 - .012, -.715), (.102, y1 - .012, -.715)]]), DARK, flip=True, mesh=B); box((.103, (y0 + y1) / 2 - .006, -.4425), (.002, .014, .55), DARK, 0, R=rotx(-atan2(y0 - y1, .545)), mesh=B, faces='xX')
        for sx in (1, -1): T([(sx * .13, .37, -.19), (sx * .215, .372, -.185)], .010, METAL, 6, mesh=B); box((sx * .20, .385, -.185), (.085, .010, .028), RUBBER, 0, mesh=B); T([(sx * .088, .73, -.40), (sx * .125, .515, -.375), (sx * .105, .60, -.24)], .009, DARK, 5, mesh=B); T([(sx * .12, .52, -.375), (sx * .195, .515, -.38)], .009, RUBBER, 5, mesh=B)
    # ---- tank, seat, tail
    B.addm(H([(.425, .870, .045, .045, 2.2), (.38, .885, .115, .085, 2.4), (.28, .905, .160, .110, 2.5), (.14, .905, .165, .108, 2.6), (.02, .872, .128, .078, 2.6), (-.06, .838, .095, .040, 2.4)], PAINT, 16, 20, under=DARK, uy=-.8))
    if not lo: revolve([(0, .036), (.007, .034), (.009, 0)], METAL, 12, 'y', (0, 1.008, .20), R=rotx(.03), mesh=B)
    B.addm(H([(.02, .835, .055, .024, 2.4), (-.06, .826, .115, .038, 2.8), (-.20, .820, .150, .040, 3), (-.33, .835, .140, .044, 3), (-.375, .862, .120, .044, 3), (-.52, .885, .112, .034, 3), (-.66, .905, .070, .018, 2.4)], SEAT, 16, 14))
    B.addm(H([(-.06, .770, .110, .040, 2.6), (-.25, .770, .135, .045, 2.8), (-.45, .800, .118, .060, 2.6), (-.62, .848, .088, .050, 2.5), (-.78, .888, .046, .022, 2.2)], PAINT, 13, 16, under=DARK, uy=-.75))
    B.addm(H([(-.735, .872, .062, .020, 3), (-.800, .884, .050, .014, 3), (-.812, .886, .040, .010, 3)], TAIL, 4, 10))
    for sx in (1, -1):                                                           # radiator shrouds, side covers
        q = H([(.465, .700, .010, .040, 2.4), (.40, .735, .020, .075, 2.6), (.27, .775, .026, .070, 2.8), (.08, .785, .014, .035, 2.4)], PAINT, 9, 12); B.addm(q.moved((sx * .160, 0, 0), rotz(sx * .10) if False else np.eye(3)))
        if not lo: q = H([(.43, .655, .006, .030, 2.4), (.33, .690, .012, .045, 2.6), (.16, .735, .008, .030, 2.4)], PAINT2, 6, 8); B.addm(q.moved((sx * .158, 0, 0))); q = H([(-.05, .665, .012, .040, 2.4), (-.16, .660, .022, .075, 2.8), (-.31, .690, .012, .045, 2.4)], DARK, 6, 8); B.addm(q.moved((sx * .115, 0, 0)))
    T([(0, .835, -.66), (0, .765, -.86), (0, .725, -.975)], .015, DARK, 5, mesh=B); box((0, .775, -.86), (.075, .022, .20), DARK, .006 if not lo else 0, R=rotx(-.33), mesh=B); t = .24; up_ = np.array([0, cos(t), sin(t)]); q = np.array([0, .655, -1.012]); pt.quad(B, q - np.array([0, -sin(t), cos(t)]) * .0045, (-.100, 0, 0), up_ * .082, DECAL + LOCK, decals.uv('plate_m0'))
    box(q, (.206, .170, .006), DARK, 0, R=rotx(t), mesh=B)
    if not lo: B.addm(H([(-.992, .752, .022, .010, 3), (-1.008, .748, .020, .008, 3)], WHITE, 2, 6)); B.addm(fender(ra, .330, .092, 62, 128, DARK, 8, lip=.022, taper=(.8, .9))); [T([ra + [sx * .108, .06, .20], ra + [sx * .088, .295, .135]], .007, DARK, 4, mesh=B) for sx in (1, -1)]
    for sx in (1, -1): blinker(B, (.035, .765, -.885), (.125, .762, -.900), sx, lo)
    # ---- front end
    ft, fb = fa + up * .70 + [0, 0, -.035], fa + [0, 0, -.035]; ft = fb + up * .72
    for sx in (1, -1):
        X = np.array([sx * .098, 0, 0]); T([fb + X - up * .02, fb + X + up * .33], .021, METAL if False else DARK, 8, mesh=S); T([fb + X + up * .32, ft + X], .027, CHROME if False else METAL, 8, mesh=S); 
        if not lo: box(fb + X + [0, .0, .02], (.035, .065, .055), DARK, .01, mesh=S); box(fa + [sx * .080, .115, -.085], (.030, .095, .055), METAL, .010, mesh=S)
    for h in (.50, .69): box(fb + up * h + [0, 0, -.02], (.25, .030, .075), DARK, .010 if not lo else 0, R=rotx(-.43), mesh=S)
    S.addm(fender(fa, .320, .070, 44, 148, PAINT, 10 if not lo else 4, lip=.026, taper=(.72, .80))); 
    if not lo: [T([fa + [sx * .066, .30, -.09], fb + [sx * .090, .29 * cos(.43), -.29 * sin(.43)]], .007, DARK, 4, mesh=S) for sx in (1, -1)]
    grips = barset(S, [(.385, 1.055, .225), (.27, 1.070, .262), (.13, 1.075, .335), (.075, 1.050, .365)], lo=lo); 
    if not lo: [box((sx * .06, 1.030, .368), (.03, .05, .04), DARK, .008, mesh=S) for sx in (1, -1)]
    S.addm(H([(.455, .905, .080, .080, 2.4), (.52, .905, .112, .092, 2.6), (.585, .900, .118, .088, 2.8), (.600, .898, .112, .082, 2.8)], DARK, 6, 16)); S.addm(H([(.590, .900, .106, .074, 2.8), (.608, .900, .100, .068, 2.8)], CHROME if not lo else HEAD, 2, 14))
    if not lo: [S.addm(H([(.600, y, .086, .020, 3), (.618, y, .078, .016, 3)], HEAD, 3, 10)) for y in (.930, .872)]; S.addm(H([(.600, .901, .092, .005, 4), (.622, .901, .086, .004, 4)], DARK, 2, 8))
    if not lo: S.addm(H([(.585, .815, .070, .008, 3), (.600, .815, .064, .006, 3)], HEAD, 2, 8))
    S.addm(H([(.40, 1.045, .075, .014, 3), (.49, 1.035, .085, .016, 3), (.60, .990, .070, .010, 2.6)], PAINT, 6, 10)); D = Mesh(); box((0, 0, 0), (.15, .012, .085), DARK, .004 if not lo else 0, mesh=D); pt.quad(D, (0, .0085, 0), (-.066, 0, 0), (0, 0, .036), DECAL + LOCK, decals.uv('cluster')); S.addm(D.moved((0, 1.075, .43), rotx(-.55)))
    for sx in (1, -1): rmirror(S, (.265, 1.08, .275), (.335, 1.215, .265), .145, .082, sx, lo=lo); blinker(S, (.11, .87, .50), (.185, .865, .505), sx, lo)
    if not lo: T(spline_pts([(.10, .56, .60), (.10, .72, .66), (.12, .95, .55), (.20, 1.05, .30)], .05), .006, DARK, 4, caps=False, mesh=S)
    g['wheel'] = spokewheel(.300, .120, .216, 5, 26, METAL, ((.150, .066), (.150, -.066)), (.032, .080), lo=lo); g['wheelR'] = spokewheel(.315, .178, .216, 5, 26, METAL, ((.115, -.082),), (.048, .095), lo=lo, sprocket=(.105, .094)); g['stand'] = STAND['motorbike'](lo)[0]; return dict(g)


def motorbike(ao=True):
    W = [dict(x=0, y=.300, z=.715, r=.300, w=.120, steer=True, drive=False, parent='steer'), dict(x=0, y=.315, z=-.715, r=.315, w=.178, steer=False, drive=True, mesh='wheelR')]; pv = [0, .90, .385]
    P = {'steer': dict(pivot=pv, axis=[0, round(cos(.43), 4), round(-sin(.43), 4)], open=.60, fork=True)}; P['stand'], pl = stand_meta('motorbike')
    inf = {'mass': 188, 'top': 215, 'accel': 3.8, 'class': 'motorbike', 'comy': .52, 'colors': ['#b01217', '#15181c', '#e8e9ea', '#1d4f9e', '#e07a10'], 'paint2': '#23262a', 'cam': dict(dist=4.3, height=1.75), 'doorz': []}
    ex = dict(rider=dict(hip=[0, .925, -.20], hands=[[.33, 1.062, .243], [-.33, 1.062, .243]], feet=[[.19, .395, -.185], [-.19, .395, -.185]], pose='ride'), doors=[dict(x=.75, y=0, z=-.15, side='L'), dict(x=-.75, y=0, z=-.15, side='R')], lean=.85, parkLean=pl)
    return bikefinish(_moto, inf, W, P, ex, ao, seats=[(0, .925, -.20), (0, .985, -.53)], lights=dict(headlights=[[0, .905, .61]], taillights=[[0, .886, -.81]], exhaust=[-.17, .465, -.765]))


BIKES = {'motorbike': motorbike}


# ================================================================ police motorbike: roadster + screen, panniers, lights (shares its meshes)
def policebike(ao=True):
    from registry import variant
    from finish import overlay, rect
    def extra(g, parts, meta):
        out = {}; Z = Mesh(); L = Mesh(); si = []
        def kit(M, lo=False):
            H = lambda K, m, n=8, k=14, **a: hull(K, m, 3 if lo else n, 8 if lo else k, **a); T = lambda P, r, m, n=6, **a: tube(P, r, m, 3 if lo else n, **a)
            for sx in (1, -1):
                q = H([(-.355, .61, .078, .130, 4.5), (-.40, .61, .098, .163, 5), (-.66, .62, .100, .163, 5), (-.735, .63, .078, .130, 4.5)], PAINT, 9, 20, dome=.42).moved((sx * .275, 0, 0)); M.addm(q)
                ov = lambda p, m, o=.0022, uv=None: overlay(q, p, m, 'side', uv, off=o, side=sx, nmin=.55, mesh=M, keep=(PAINT,))
                ov(rect((-.535, .660), .300, .084), DECAL, .0022, decals.uv('police_he')); ov(rect((-.545, .560), .40, .040), PAINT2); ov(rect((-.545, .735), .42, .005), DARK, .0010)
                T([(sx * .10, .76, -.36), (sx * .20, .735, -.45)], .012, DARK, 5, mesh=M); T([(sx * .10, .80, -.60), (sx * .20, .755, -.62)], .012, DARK, 5, mesh=M)
                if not lo: T(spline_pts([(sx * .06, .84, .33), (sx * .24, .74, .24), (sx * .275, .56, .17), (sx * .22, .37, .15), (sx * .10, .31, .16)], .06), .014, CHROME, 7, caps=False, mesh=M)
            q = H([(-.545, 1.042, .150, .095, 4), (-.60, 1.046, .182, .118, 4.8), (-.78, 1.046, .182, .118, 4.8), (-.835, 1.040, .150, .095, 4)], PAINT, 8, 20, dome=.45); M.addm(q); box((0, .940, -.68), (.22, .025, .26), DARK, 0 if lo else .008, mesh=M)
            overlay(q, rect((0, 1.022), .250, .070), DECAL, 'rear', decals.uv('police_he'), off=.0022, nmin=.5, mesh=M, keep=(PAINT,)); overlay(q, rect((0, 1.092), .200, .020), TAIL, 'rear', off=.0035, nmin=.4, mesh=M, keep=(PAINT,)); [overlay(q, rect((-.69, 1.075), .34, .005), DARK, 'side', off=.001, side=sx, nmin=.5, mesh=M, keep=(PAINT,)) for sx in (1, -1)]
            T([(-.10, .95, -.80), (-.10, 1.30, -.84)], .011, DARK, 5, mesh=M); revolve([(0, .040), (.012, .046), (.018, .042), (.075, .038), (.092, .022), (.094, 0)], [DARK, DARK, SBLUE, SBLUE, SBLUE], 5 if lo else 12, 'y', (-.10, 1.30, -.84), mesh=M)
        t = .24; q = np.array([0, .655, -1.012]); nb = np.array([0, sin(t), -cos(t)]); box(q + nb * .007, (.208, .172, .006), DARK, 0, R=rotx(t), mesh=Z); pt.quad(Z, q + nb * .0115, (-.099, 0, 0), np.array([0, cos(t), sin(t)]) * .0225, DECAL + LOCK, decals.uv('plate_police'))
        kit(Z); out['kit'] = Z; si.append([-.10, 1.35, -.84])
        S = Mesh()                                                                # on the front end
        for sx in (1, -1):
            box((sx * .165, .985, .505), (.085, .040, .030), SBLUE if sx > 0 else SRED, .008, mesh=S); tube([(sx * .165, .985, .49), (sx * .11, .97, .42)], .008, DARK, 5, mesh=S); si.append([sx * .165, .985, .52])
            tube([(sx * .10, .93, .50), (sx * .115, 1.06, .545)], .007, DARK, 5, mesh=S)
        out['steer_kit'] = S; ys = np.linspace(0, 1, 8); xs = np.linspace(-1, 1, 11); W = []
        for t in ys: hw = np.interp(t, [0, .35, .8, 1], [.150, .205, .180, .110]); W.append([(x * hw, .985 + .40 * t - .02 * x * x * (t > .6), .585 - .24 * t - .06 * t * t - .11 * abs(x) ** 2.2) for x in xs])
        out['steer_glass'] = grid(np.array(W), GLASS); lod = Mesh(); P, N, U, M_, T_ = g['lod'].arrays(); lod.add(P, N, T_, M_, U); k = Mesh(); kit(k, True); P = np.array(W)[::3, ::5]; grid(P, GLASS, mesh=k); grid(P, GLASS, flip=True, mesh=k)
        import finish
        t = {'kit': Z, 'skit': S, 'low': k}; finish.orient({'kit': Z}); finish.orient({'skit': S}); finish.orient({'low': k}); lod.addm(k); out['lod'] = lod
        parts['steer_kit'] = dict(parent='steer'); parts['steer_glass'] = dict(parent='steer'); meta['sirens'] = si; meta['len'] = meta['len']; meta['hei'] = 1.394; return out
    return variant('motorbike', {'class': 'policebike', 'mass': 262, 'top': 200, 'accel': 4.3, 'colors': ['#f2f4f5'], 'paint2': '#123a94'}, extra, ao)


BIKES['policebike'] = policebike


# ================================================================ delivery scooter
def _scoot(lo):
    g = defaultdict(Mesh); B, S, X = g['body'], g['steer'], g['box']; H = lambda K, m, n=12, k=16, **a: hull(K, m, max(3, n // 3) if lo else n, 6 if lo else k, **a); T = lambda P, r, m, n=6, **a: tube(P, r, m, 3 if lo else n, **a) if not lo or np.max(r) > .0105 else Mesh()
    fa, ra = np.array([0, .236, .655]), np.array([0, .240, -.655]); a = .44; up = np.array([0, cos(a), -sin(a)]); back = lambda c, n: n[:, 2] < -.35
    # leg shield (outer skin painted, inner side dark), floor, tunnel
    sp = lambda c, n, mm: np.where(n[:, 2] < -.20, DARK, np.where(n[:, 1] < -.8, DARK, PAINT))
    shield = H([(.270, .350, .135, .040, 2.6), (.330, .405, .185, .055, 2.8), (.44, .468, .215, .082, 2.8), (.58, .478, .212, .080, 2.6), (.72, .450, .185, .070, 2.5), (.84, .405, .135, .058, 2.3), (.915, .372, .080, .046, 2.2)], PAINT, 18, 22, axis='y', split=sp, dome=.3); B.addm(shield)
    B.addm(H([(.40, .285, .150, .045, 3.4), (.30, .272, .185, .050, 4), (.02, .268, .188, .050, 4), (-.14, .285, .175, .070, 3.4)], PAINT, 10, 18, under=DARK, uy=-.5, top=DARK, ty=.75, dome=.3))
    if not lo: [box((x, .3205, .10), (.022, .005, .36), RUBBER, 0, mesh=B, faces='xXYzZ') for x in (-.12, -.06, 0, .06, .12)]
    # rear body, seat, tail
    hullB = H([(-.075, .470, .130, .165, 3), (-.11, .490, .155, .198, 3), (-.24, .530, .172, .190, 2.8), (-.45, .600, .176, .150, 2.7), (-.66, .665, .150, .105, 2.6), (-.82, .705, .110, .070, 2.5), (-.90, .722, .070, .040, 2.3)], PAINT, 18, 22, under=DARK, uy=-.72, dome=.30); B.addm(hullB)
    B.addm(H([(.055, .735, .075, .020, 2.6), (-.02, .742, .135, .040, 3), (-.18, .748, .165, .046, 3.4), (-.36, .762, .165, .046, 3.2), (-.44, .790, .160, .046, 3.2), (-.64, .806, .140, .040, 3), (-.74, .812, .090, .022, 2.4)], SEAT, 18, 16))
    if not lo:
        for sx in (1, -1): q = H([(-.15, .485, .006, .030, 2.4), (-.35, .535, .010, .042, 2.6), (-.60, .610, .006, .020, 2.4)], PAINT2, 8, 8, dome=.8); B.addm(q.moved((sx * .170, 0, 0)))
    B.addm(H([(-.855, .735, .100, .030, 3), (-.905, .742, .086, .026, 3), (-.925, .744, .070, .018, 3)], TAIL, 4, 12))
    for sx in (1, -1): B.addm(H([(-.82, .682, .012, .020, 2.6), (-.875, .690, .022, .018, 2.6), (-.90, .694, .012, .012, 2.6)], IND, 4, 8).moved((sx * .098, 0, 0)))
    # rear rack
    for sx in (1, -1): T(spline_pts([(sx * .115, .780, -.50), (sx * .135, .870, -.60), (sx * .135, .885, -.70), (sx * .130, .885, -.98)], .06) if not lo else [(sx * .12, .80, -.52), (sx * .135, .885, -.65), (sx * .13, .885, -.98)], .011, DARK, 6, mesh=B); T([(sx * .10, .70, -.80), (sx * .13, .88, -.88)], .009, DARK, 5, mesh=B)
    for z in (-.66, -.82, -.98): T([(-.133, .885, z), (.133, .885, z)], .009, DARK, 5, mesh=B)
    # power unit: belt case left, exhaust right, air box
    q = H([(-.18, .285, .035, .055, 3), (-.26, .285, .048, .092, 3), (-.55, .262, .048, .090, 3), (-.72, .245, .038, .065, 2.8), (-.76, .243, .020, .030, 2.4)], METAL, 11, 14); B.addm(q.moved((.115, 0, 0)))
    if not lo:
        q = H([(-.24, .29, .012, .055, 3), (-.45, .275, .016, .062, 3), (-.67, .25, .012, .040, 3)], DARK, 6, 10); B.addm(q.moved((.162, 0, 0))); B.addm(H([(-.36, .42, .045, .035, 3), (-.45, .425, .055, .060, 3.4), (-.68, .435, .050, .050, 3), (-.74, .44, .030, .030, 3)], DARK, 7, 12).moved((.130, 0, 0))); box((0, .30, -.30), (.20, .16, .22), DARK, .02, mesh=B)
        for sx in (1, -1): T([(sx * .10, .30, -.70), (sx * .105, .60, -.62)], .012, METAL, 6, mesh=B); T([(sx * .10, .40, -.675), (sx * .104, .56, -.628)], .022, PAINT2, 7, mesh=B)
        T([(-.10, .24, -.20), (-.13, .20, -.32), (-.135, .235, -.44)], .016, METAL, 7, caps=False, mesh=B); 
        box((-.118, .24, -.62), (.022, .050, .22), METAL, .008, mesh=B)
    E = H([(-.36, .235, .040, .040, 2.2), (-.42, .245, .058, .060, 2.2), (-.72, .315, .058, .060, 2.2), (-.80, .335, .044, .046, 2.2), (-.81, .337, .024, .026, 2.2)], DARK, 9, 14); B.addm(E.moved((-.160, 0, 0)))
    if not lo: B.addm(H([(-.47, .262, .006, .040, 3), (-.60, .292, .008, .046, 3), (-.72, .320, .006, .036, 3)], METAL, 5, 8).moved((-.219, 0, 0))); 
    # rear mudguard, plate
    B.addm(fender(ra, .262, .070, 52, 150, DARK, 8 if not lo else 4, lip=.02)); t = .30; q = np.array([0, .555, -.955]); T([(0, .665, -.84), (0, .62, -.94)], .016, DARK, 5, mesh=B); box(q, (.206, .180, .008), DARK, 0, R=rotx(t), mesh=B); pt.quad(B, q + np.array([0, .004, 0]) - np.array([0, -sin(t), cos(t)]) * .0055, (-.100, 0, 0), np.array([0, cos(t), sin(t)]) * .082, DECAL + LOCK, decals.uv('plate_m1'))
    # apron lamps: two eyes with a light line, indicators at the edges
    from finish import overlay, rect
    ov = lambda p, m, o=.002, uv=None, ax='front', side=1, src=shield: overlay(src, p, m, ax, uv, off=o, side=side, nmin=.18, mesh=B, keep=(PAINT,))
    for sx in (1, -1):
        q = lambda x0, x1, y0, y1, k=.30: [(sx * (x + (y - .652) * k), y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        ov(q(.034, .172, .606, .700), DARK, .0018); ov(q(.046, .098, .618, .686), HEAD, .006); ov(q(.106, .152, .618, .686), HEAD, .006)
        if not lo: ov(q(.030, .160, .7125, .7225), HEAD, .003)
        ov(q(.078, .148, .748, .768), IND, .003)
    if not lo:
        ov(rect((0, .545), .088, .057), DECAL, .002, decals.uv('zuz_box')); ov(rect((0, .815), .110, .006), PAINT2)
        for sx in (1, -1): ov(rect((-.30, .650), .140, .091), DECAL, .002, decals.uv('zuz_box'), 'side', sx, hullB)
        T([(-.05, .70, .37), (0, .67, .345), (.05, .70, .37)], .006, METAL, 5, mesh=B)                                           # bag hook
        box((0, .60, .395), (.24, .012, .020), DARK, .004, mesh=B); box((.075, .78, .365), (.10, .055, .012), DARK, .005, mesh=B)
    # ---- front end
    top = fa + up * .86
    for sx in (1, -1): X_ = np.array([sx * .068, 0, 0]); T([fa + X_ + [0, 0, -.01], fa + X_ + up * .285 + [0, 0, -.01]], .017, METAL, 7, mesh=S); T([fa + X_ - up * .03, fa + X_ + up * .13], .024, DARK, 7, mesh=S)
    T([fa + up * .28, top], .021, DARK, 7, mesh=S); box(fa + up * .29 + [0, 0, -.012], (.17, .032, .050), DARK, 0 if lo else .010, R=rotx(-a), mesh=S)
    S.addm(fender(fa, .254, .068, 36, 150, PAINT, 11 if not lo else 5, lip=.048, crown=.016, taper=(.66, .88)))
    # cowl with display, bar, mirrors, phone holder
    S.addm(H([(.225, 1.000, .150, .020, 3), (.27, 1.008, .175, .040, 2.8), (.34, 1.005, .165, .052, 2.6), (.42, .982, .115, .046, 2.4), (.448, .968, .090, .036, 2.3)], PAINT, 12, 18, split=lambda c, n, mm: np.where(n[:, 2] < -.45, DARK, np.where(n[:, 1] < -.6, DARK, PAINT)), dome=.5))
    D = Mesh(); box((0, 0, 0), (.17, .012, .080), DARK, 0 if lo else .004, mesh=D); pt.quad(D, (0, .0085, 0), (-.074, 0, 0), (0, 0, .034), DECAL + LOCK, decals.uv('cluster')); S.addm(D.moved((0, 1.048, .285), rotx(-.60)))
    barset(S, [(.355, 1.020, .215), (.24, 1.025, .240), (.10, 1.010, .290)], lo=lo)
    for sx in (1, -1): rmirror(S, (.225, 1.03, .25), (.315, 1.185, .260), .135, .080, sx, lo=lo)
    if not lo:
        D = Mesh(); box((0, 0, 0), (.084, .164, .014), DARK, .006, mesh=D); pt.quad(D, (0, 0, -.0085), (-.037, 0, 0), (0, .073, 0), DECAL + LOCK, decals.uv('screen')); S.addm(D.moved((.115, 1.110, .270), rotx(.35))); T([(.115, 1.03, .27), (.115, 1.08, .268)], .008, DARK, 5, mesh=S)
        for sx in (1, -1): T(spline_pts([(sx * .20, 1.01, .29), (sx * .16, .94, .37), (sx * .05, .86, .40)], .05), .005, DARK, 4, caps=False, mesh=S)
    # ---- delivery box
    c = np.array([0, 1.155, -.785]); w, h, d = .50, .50, .49
    box(c, (w, h, d), PAINT2, 0 if lo else .022, mesh=X); box(c + [0, .165, 0], (w + .008, .010, d + .008), DARK, 0, mesh=X, faces='xXyYzZ') if not lo else None
    for n_, t_, s in ((np.array([1., 0, 0]), np.array([0, 0, -1.]), w / 2), (np.array([-1., 0, 0]), np.array([0, 0, 1.]), w / 2), (np.array([0, 0, -1.]), np.array([-1., 0, 0]), d / 2)):
        pt.quad(X, c + n_ * (s + .004) + [0, -.035, 0], t_ * .175, (0, .114, 0), DECAL + LOCK, decals.uv('zuz_box'))
        if not lo: P = c + n_ * (s + .003) + [0, -.205, 0]; pt.quad(X, P, t_ * .20, (0, .014, 0), WHITE + LOCK, (0, 0, 1, 1)); pt.quad(X, c + n_ * (s + .003) + [0, .205, 0], t_ * .20, (0, .010, 0), WHITE + LOCK, (0, 0, 1, 1))
    if not lo: [box(c + [sx * .12, .125, -d / 2 - .008], (.05, .09, .014), DARK, .004, mesh=X) for sx in (1, -1)]; T([c + [-.10, h / 2, 0], c + [-.09, h / 2 + .035, 0], c + [.09, h / 2 + .035, 0], c + [.10, h / 2, 0]], .010, DARK, 6, mesh=X)
    g['wheel'] = spokewheel(.236, .110, .158, 6, 24, METAL, ((.108, -.052),), (.030, .062), 's', lo=lo); g['wheelR'] = spokewheel(.240, .124, .158, 6, 24, METAL, (), (.045, .070), 's', lo=lo); g['stand'] = STAND['scooter'](lo)[0]; return dict(g)


def scooter(ao=True):
    a = .44; W = [dict(x=0, y=.236, z=.655, r=.236, w=.110, steer=True, drive=False, parent='steer'), dict(x=0, y=.240, z=-.655, r=.240, w=.124, steer=False, drive=True, mesh='wheelR')]
    P = {'steer': dict(pivot=[0, .80, .395], axis=[0, round(cos(a), 4), round(-sin(a), 4)], open=.70, fork=True), 'box': dict(optional=True)}; P['stand'], pl = stand_meta('scooter')
    inf = {'mass': 128, 'top': 98, 'accel': 9.5, 'class': 'scooter', 'comy': .46, 'colors': ['#f3f4f2', '#1a1c1f', '#b51d1d', '#2f6f9f', '#7b8a90'], 'paint2': '#0f9d50', 'cam': dict(dist=4.0, height=1.75), 'doorz': []}
    ex = dict(rider=dict(hip=[0, .850, -.16], hands=[[.305, 1.022, .226], [-.305, 1.022, .226]], feet=[[.11, .330, .14], [-.11, .330, .14]], pose='sit'), doors=[dict(x=.72, y=0, z=-.05, side='L'), dict(x=-.72, y=0, z=-.05, side='R')], lean=.62, parkLean=pl)
    return bikefinish(_scoot, inf, W, P, ex, ao, seats=[(0, .850, -.16), (0, .905, -.52)], lights=dict(headlights=[[.095, .64, .54]], taillights=[[0, .744, -.93]], exhaust=[-.16, .337, -.82]), optional=('box',))


BIKES['scooter'] = scooter


# ================================================================ rental kick scooter: battery box in the deck, fat pole
def _escoot(lo):
    from finish import overlay, rect
    g = defaultdict(Mesh); B, S = g['body'], g['steer']; H = lambda K, m, n=12, k=16, **a: hull(K, m, max(3, n // 3) if lo else n, 6 if lo else k, **a); T = lambda P, r, m, n=6, **a: tube(P, r, m, 3 if lo else n, **a) if not lo or np.max(r) > .0105 else Mesh()
    a = .19; up = np.array([0, cos(a), -sin(a)]); fa, ra = np.array([0, .125, .47]), np.array([0, .125, -.47]); hb = fa + [0, 0, -.022]; P = lambda t: hb + up * t
    # deck with battery box, rubber mat, neck, rear bracket
    dk = H([(.250, .148, .066, .040, 4), (.215, .142, .080, .050, 5), (.10, .138, .086, .054, 6), (-.20, .138, .086, .054, 6), (-.300, .144, .078, .048, 5), (-.330, .150, .060, .036, 4)], PAINT, 13, 20, under=DARK, uy=-.6, dome=.25); B.addm(dk)
    B.addm(overlay(dk, [(-.066, .225), (.066, .225), (.066, -.300), (-.066, -.300)], RUBBER, 'top', off=.004, keep=(PAINT,)))
    if not lo:
        for z in np.linspace(.19, -.27, 12): box((0, .1975, z), (.118, .003, .010), DARK, 0, mesh=B, faces='xXYzZ')
        box((0, .083, -.045), (.150, .018, .43), DARK, .006, mesh=B); box((.0865, .138, -.262), (.003, .030, .060), DARK, 0, mesh=B, faces='xXyYzZ')
    nk = Mesh(); q = spline_pts([(0, .150, .210), (0, .185, .290), (0, .270, .372), (0, .345, .402), (0, .392, .402)], .03) if not lo else np.array([(0, .15, .21), (0, .24, .35), (0, .39, .402)]); tube(q, np.linspace(.044, .036, len(q)), PAINT, 4 if lo else 12, mesh=nk, up=(1, 0, 0), flat=1.0); B.addm(nk)
    for sx in (1, -1): box((sx * .052, .145, -.395), (.012, .040, .180), METAL, 0 if lo else .004, mesh=B)
    B.addm(fender(ra, .150, .046, 32, 165, DARK, 10 if not lo else 4, lip=.026, crown=.006, taper=(.95, .85))); t = radians(142); c = ra + [0, .156 * sin(t), .156 * cos(t)]; Rr = np.stack([[1., 0, 0], [0, -cos(t), sin(t)], [0, -sin(t), -cos(t)]]).T
    q = Mesh(); box((0, 0, 0), (.056, .034, .016), TAIL, 0 if lo else .004, mesh=q); B.addm(q.moved(c + [0, .004, -.006], rotx(-(pi / 2 - (pi - t)) if False else .65)))
    # head, pole, fork
    T([P(.225), P(.300)], .043, DARK, 12, mesh=S); T([P(t) for t in ((.295, .34, .52, .72, .90, 1.0, 1.035) if not lo else (.295, .36, .95, 1.035))], .0335, PAINT, 14, mesh=S); pole = Mesh(); tube([P(.40), P(1.0)], .0338, PAINT, 6 if lo else 14, caps=False, mesh=pole)
    box(P(.215), (.112, .040, .060), DARK, 0 if lo else .010, R=rotx(-a), mesh=S)
    for sx in (1, -1): box(P(.105) + [sx * .046, 0, .010], (.017, .215, .042), DARK, 0 if lo else .006, R=rotx(-a), mesh=S); T([fa + [sx * .040, 0, 0], fa + [sx * .064, 0, 0]], .013, METAL, 8, mesh=S)
    S.addm(fender(fa, .143, .034, 15, 158, DARK, 9 if not lo else 4, lip=.020, crown=.006, taper=(.8, .9)))
    hd = H([(.300, 1.005, .030, .040, 3), (.330, 1.010, .038, .050, 3), (.352, 1.012, .034, .044, 3)], DARK, 5, 12, dome=.2).moved((0, 0, -.022)); S.addm(hd); S.addm(H([(.330, 1.014, .026, .032, 2.6), (.344, 1.014, .020, .026, 2.4)], HEAD, 3, 12))
    # bars, control box with display, holder for a phone, bell, cables
    y0, z0 = P(1.030)[1], P(1.030)[2]; barset(S, [(.275, y0 + .012, z0 - .035), (.16, y0 + .014, z0 - .012), (.05, y0 + .008, z0)], .0135, (.120, .0185), lo=lo)
    D = Mesh(); box((0, 0, 0), (.090, .034, .150), DARK, 0 if lo else .010, mesh=D); pt.quad(D, (0, .0175, -.030), (-.034, 0, 0), (0, 0, .0215), DECAL + LOCK, decals.uv('cluster')); S.addm(D.moved((0, y0 + .030, z0 + .006), rotx(-.42)))
    if not lo:
        D = Mesh(); box((0, 0, 0), (.080, .150, .010), DARK, .005, mesh=D); [box((sx * .043, .01, -.007), (.010, .050, .024), DARK, .004, mesh=D) for sx in (1, -1)]; box((0, -.073, -.007), (.05, .008, .024), DARK, 0, mesh=D); box((0, 0, -.0055), (.050, .100, .004), RUBBER, 0, mesh=D, faces='z'); S.addm(D.moved((0, y0 + .135, z0 + .052), rotx(.52)))
        T([(0, y0 + .03, z0 + .05), (0, y0 + .09, z0 + .062)], .010, DARK, 6, mesh=S); revolve([(0, .020), (.010, .020), (.018, .012), (.020, 0)], METAL, 10, 'y', (.125, y0 + .024, z0), mesh=S)
        for sx in (1, -1): T(spline_pts([(sx * .15, y0, z0 + .01), (sx * .08, y0 - .06, z0 + .05), (sx * .015, y0 - .18, z0 + .058)], .04), .0045, DARK, 4, caps=False, mesh=S)
        T([P(.90) + [0, 0, .034], P(.32) + [0, 0, .036]], .0055, DARK, 4, caps=False, mesh=S)
        S.addm(overlay(pole, [(-.021, .86), (.021, .86), (.021, .915), (-.021, .915)], WHITE, 'rear', off=.0012, keep=(PAINT,), nmin=.2)); 
        for i in range(3):
            for j in range(3):
                if (i, j) != (1, 1) and (i * 3 + j) % 4 != 3: S.addm(overlay(pole, rect((-.0125 + .0125 * i, .872 + .0155 * j), .0095, .0115), DARK, 'rear', off=.0020, keep=(PAINT,), nmin=.2))
    # two brands as separate sets: draw one of them
    for n, he, en in (('zuz', 'zuz_he', 'zuz_en'), ('take', 'take_he', 'take_en')):
        if lo: break
        M = g[n]; [overlay(dk, rect((-.045, .140), .235, .058), DECAL, 'side', decals.uv(he if sx > 0 else en), off=.0022, side=sx, keep=(PAINT,), mesh=M) for sx in (1, -1)]; Q = g['steer_' + n]
        ys = P(.66); Pm = np.array([hb + up * .66]); u0, v0, u1, v1 = decals.uv(en)
        for sx in (1, -1):                                                         # vertical word along the pole, reads upwards
            G, UV = [], []
            for s_ in np.linspace(-1, 1, 5):
                for b in np.linspace(-1, 1, 7): an = b * .80; d = np.array([sx * cos(an), 0, 0]) + np.cross([1., 0, 0], up) * (sin(an) * 1.0); G.append(hb + up * (.66 + s_ * .118) + unit(d) * .0350); UV.append((s_, b))
            G = np.array(G).reshape(5, 7, 3); UV = np.array(UV); e = np.cross([1., 0, 0], up) * sx                                    # e: towards the reader's upper edge
            tst = np.cross(up, e) @ np.array([sx, 0, 0]); f = UV[:, 1] * (1 if tst > 0 else -1) * sx; uv = np.stack([u0 + (u1 - u0) * (UV[:, 0] + 1) / 2, v0 + (v1 - v0) * (f + 1) / 2], 1)
            m = grid(G, DECAL, uv=uv); m = facing(m, hb + up * .66 + np.array([sx * 9., 0, 0])); Q.addm(m)
    W = Mesh()                                                                    # small wheel with drum hub
    R_, w = .125, .060; ph = np.linspace(-.1, pi + .1, 5 if lo else 8); revolve([(-w / 2 * cos(p), .086 + (R_ - .086) * max(-.05, sin(p)) ** .8 if sin(p) > 0 else .085) for p in ph], RUBBER, 12 if lo else 24, crease=70, mesh=W)
    revolve([(-.024, 0), (-.024, .030), (-.020, .080), (-.022, .088)] if not lo else [(-.02, 0), (-.02, .088)], METAL, 10 if lo else 18, mesh=W, crease=30, flip=True) if lo else None
    if not lo:
        revolve([(.022, .088), (.020, .080), (.012, .072), (.012, .040), (.026, .034), (.028, 0)], METAL, 20, mesh=W, crease=30); revolve([(-.028, 0), (-.026, .034), (-.012, .040), (-.012, .072), (-.020, .080), (-.022, .088)], METAL, 20, mesh=W, crease=30)
        for i in range(5): t = 2 * pi * i / 5; [box((sx * .0125, .057 * cos(t), .057 * sin(t)), (.004, .016, .026), DARK, 0, R=rotx(t), mesh=W, faces='X' if sx > 0 else 'x') for sx in (1, -1)]
    else: revolve([(.02, .088), (.02, 0)], METAL, 10, mesh=W, crease=30)
    g['wheel'] = W; g['stand'] = STAND['escooter'](lo)[0]; return {k: v for k, v in g.items() if v.tris}


def escooter(ao=True):
    a = .19; W = [dict(x=0, y=.125, z=.47, r=.125, w=.060, steer=True, drive=False, parent='steer'), dict(x=0, y=.125, z=-.47, r=.125, w=.060, steer=False, drive=True)]
    P = {'steer': dict(pivot=[0, .340, .407], axis=[0, round(cos(a), 4), round(-sin(a), 4)], open=1.0, fork=True), 'zuz': dict(optional=True), 'take': dict(optional=True), 'steer_zuz': dict(optional=True, parent='steer'), 'steer_take': dict(optional=True, parent='steer')}; P['stand'], pl = stand_meta('escooter')
    inf = {'mass': 29, 'top': 25, 'accel': 6.0, 'class': 'escooter', 'comy': .28, 'colors': ['#19b24b', '#f4761a'], 'paint2': '#17191c', 'cam': dict(dist=3.8, height=1.95), 'doorz': []}; y = .125 + 1.03 * cos(a); z = .448 - 1.03 * sin(a)
    ex = dict(rider=dict(hip=[0, 1.105, -.09], hands=[[.215, round(y + .012, 3), round(z - .026, 3)], [-.215, round(y + .012, 3), round(z - .026, 3)]], feet=[[.035, .198, .08], [-.035, .198, -.17]], pose='stand'), doors=[dict(x=.60, y=0, z=-.10, side='L'), dict(x=-.60, y=0, z=-.10, side='R')], lean=.45, parkLean=pl, brands=dict(zuz=['zuz', 'steer_zuz'], take=['take', 'steer_take']))
    return bikefinish(_escoot, inf, W, P, ex, ao, seats=[(0, 1.105, -.09)], lights=dict(headlights=[[0, 1.014, .335]], taillights=[[0, .235, -.60]], exhaust=None), optional=('zuz', 'take', 'steer_zuz', 'steer_take'))


BIKES['escooter'] = escooter


# ================================================================ municipal hire bicycle: step-through, fat beam, skirt guards, basket
def _bici(lo):
    from finish import overlay, rect
    g = defaultdict(Mesh); B, S, C, K = g['body'], g['steer'], g['crank'], g['basket']; H = lambda P, m, n=12, k=16, **a: hull(P, m, max(3, n // 3) if lo else n, 6 if lo else k, **a); T = lambda P, r, m, n=6, **a: tube(P, r, m, 3 if lo else n, **a) if not lo or np.max(r) > .0085 else Mesh()
    a = .35; up = np.array([0, cos(a), -sin(a)]); fa, ra = np.array([0, .335, .555]), np.array([0, .335, -.555]); hb = np.array([0, .335, .500]); P = lambda t: hb + up * t; bb = np.array([0, .295, -.06])
    # frame
    q = spline_pts([(0, .850, .312), (0, .740, .335), (0, .570, .275), (0, .430, .130), (0, .350, -.030), (0, .310, -.120)], .04); q = resample(q, 5 if lo else 16); u = np.linspace(0, 1, len(q)); tube(q, np.interp(u, [0, .15, .6, 1], [.030, .040, .046, .036]), PAINT, 5 if lo else 12, mesh=B, flat=.80 if False else 1.0)
    T([P(.485), P(.51), P(.63), P(.665)], .0265, PAINT, 12, mesh=B); T([bb, (0, .46, -.125), (0, .62, -.182), (0, .755, -.230)], [.032, .026, .023, .024], PAINT, 10, mesh=B); T([(0, .735, -.223), (0, .775, -.237)], .029, DARK, 10, mesh=B); T([(0, .75, -.228), (0, .885, -.277)], .0145, METAL, 8, mesh=B)
    for sx in (1, -1):
        T([(sx * .020, .640, -.190), (sx * .052, .540, -.300), (sx * .066, .345, -.548)], .0115, PAINT, 6, mesh=B); T([(sx * .026, .300, -.090), (sx * .054, .312, -.250), (sx * .062, .332, -.548)], .0125 if sx > 0 else .0088, PAINT, 6, mesh=B)
        T([ra + [sx * .052, 0, 0], ra + [sx * .086, 0, 0]], .015, METAL, 8, mesh=B)
    B.addm(H([(-.045, .650, .016, .030, 3), (-.10, .655, .034, .055, 3.4), (-.165, .650, .034, .055, 3.4), (-.19, .645, .024, .035, 3)], DARK, 5, 12, dome=.2) if False else Mesh())
    # rear guard with skirts, chain case, lamp
    B.addm(fender(ra, .356, .036, 22, 186, PAINT, 18 if not lo else 6, lip=.020, crown=.010, taper=(.85, .9))); sk = Mesh(); A = np.radians(np.linspace(42, 158, 5 if lo else 15)); r0 = lambda t: .356 - .185 * np.clip(sin((t - A[0]) / (A[-1] - A[0]) * pi), 0, 1) ** .55
    for sx in (1, -1):
        G = np.array([[(sx * (.034 + .010 * (1 - v)), ra[1] + (r0(t) + (.352 - r0(t)) * v) * sin(t), ra[2] + (r0(t) + (.352 - r0(t)) * v) * cos(t)) for v in np.linspace(0, 1, 2 if lo else 4)] for t in A]); o = grid(G, PAINT); sk.addm(facing(o, (sx * 9, .5, -.55)))
        if not lo: o = grid(G - [sx * .003, 0, 0], DARK); B.addm(facing(o, (-sx * 9, .5, -.55)))
    B.addm(sk); 
    if not lo: [B.addm(overlay(sk, rect((-.575, .590), .200, .066), DECAL, 'side', decals.uv('bike'), off=.0018, side=sx, keep=(PAINT,))) for sx in (1, -1)]
    B.addm(H([(.075, .295, .012, .075, 2.4), (.04, .295, .016, .100, 2.4), (-.06, .295, .017, .112, 2.4), (-.18, .300, .016, .085, 2.4), (-.42, .322, .015, .058, 2.4), (-.585, .335, .014, .052, 2.4), (-.625, .335, .010, .030, 2.4)], DARK, 14, 12).moved((-.056, 0, 0)))
    t = radians(172); c = ra + [0, .372 * sin(t), .372 * cos(t)]; B.addm(H([(.0, 0, .024, .034, 2.6), (-.022, 0, .022, .030, 2.6), (-.034, 0, .014, .020, 2.4)], TAIL, 3, 12, dome=.2).moved(c + [0, .030, .004]))
    if not lo: B.addm(H([(.010, 0, .028, .040, 2.6), (-.004, 0, .028, .040, 2.6)], DARK, 2, 12).moved(c + [0, .030, .004]))
    # saddle
    B.addm(H([(-.150, .922, .014, .010, 2.2), (-.18, .924, .022, .018, 2.4), (-.27, .920, .040, .026, 2.6), (-.35, .926, .088, .032, 2.8), (-.41, .934, .098, .030, 2.8), (-.440, .938, .078, .018, 2.6)], SEAT, 14, 14)); 
    if not lo: [T([(sx * .02, .893, -.20), (sx * .025, .880, -.28), (sx * .060, .905, -.39)], .005, METAL, 4, mesh=B) for sx in (1, -1)]; [revolve([(0, .018), (.028, .018)], METAL, 8, 'y', (sx * .055, .885, -.385), mesh=B) for sx in (1, -1)]
    # fork, guard, bars, carrier
    for sx in (1, -1):
        T([P(.40) + [sx * .052, 0, .0], (sx * .054, .52, .452), fa + [sx * .052, 0, 0]], [.0155, .0145, .0115], PAINT, 8, mesh=S); T([fa + [sx * .040, 0, 0], fa + [sx * .070, 0, 0]], .014, METAL, 8, mesh=S)
    box(P(.405), (.135, .034, .050), PAINT, 0 if lo else .010, R=rotx(-a), mesh=S); S.addm(fender(fa, .354, .033, 14, 172, PAINT, 16 if not lo else 6, lip=.022, crown=.010, taper=(.85, .9)))
    T([P(.40), P(.49)], .024, DARK, 8, mesh=S); T([P(.655), P(.69)], .030, DARK, 10, mesh=S); T([P(.68), P(.815)], .0165, DARK, 8, mesh=S); y0, z0 = P(.815)[1:]
    barset(S, [(.290, 1.092, .030), (.225, 1.106, .115), (.120, 1.108, .195), (.040, y0, z0)], .0125, (.120, .0185), lo=lo)
    if not lo: box((0, y0 + .005, z0), (.10, .036, .05), DARK, .008, mesh=S); revolve([(0, .024), (.012, .024), (.022, .014), (.024, 0)], METAL, 10, 'y', (.14, 1.118, .185), mesh=S)
    else: box((0, y0, z0), (.09, .034, .04), DARK, 0, mesh=S)
    for sx in (1, -1): T([(sx * .040, .815, .345), (sx * .13, .795, .47), (sx * .13, .792, .69)], .009, DARK, 5, mesh=S)
    for z in (.47, .69): T([(-.13, .794, z), (.13, .794, z)], .009, DARK, 5, mesh=S)
    T([(0, .70, .40), (0, .790, .47)], .012, DARK, 5, mesh=S); S.addm(H([(.690, .745, .030, .032, 2.6), (.725, .745, .034, .036, 2.6), (.742, .745, .030, .032, 2.6)], DARK, 3, 12)); S.addm(H([(.738, .745, .026, .027, 2.4), (.750, .745, .022, .023, 2.4)], HEAD, 2, 12)); T([(0, .79, .69), (0, .76, .70)], .010, DARK, 5, mesh=S)
    if not lo: [T(spline_pts([(sx * .20, 1.10, .14), (sx * .10, 1.03, .27), (sx * .02, .90, .34), (sx * .03, .70, .40)], .05), .0045, DARK, 4, caps=False, mesh=S) for sx in (1, -1)]
    # crank with pedals
    T([bb + [-.085, 0, 0], bb + [.085, 0, 0]], .014, METAL, 8, mesh=C)
    for sx in (1, -1):
        e = bb + [sx * .092, 0, sx * .165]; T([bb + [sx * .080, 0, 0], e], [.013, .010], METAL, 6, mesh=C); T([e, e + [sx * .025, 0, 0]], .007, METAL, 5, mesh=C); box(e + [sx * .068, 0, 0], (.092, .022, .078), DARK, 0 if lo else .004, mesh=C)
        if not lo: [box(e + [sx * .068, 0, z], (.030, .012, .003), IND if False else WHITE, 0, mesh=C, faces='zZ') for z in (.0405, -.0405)]
    # basket: moulded tub with slots, sign plate at the front
    w0, w1, z0, z1, y0, y1 = .135, .190, (.455, .705), (.420, .755), .806, 1.035
    f = lambda t: (w0 + (w1 - w0) * t, z0[0] + (z1[0] - z0[0]) * t, z0[1] + (z1[1] - z0[1]) * t, y0 + (y1 - y0) * t); ring = lambda t: (lambda w, a_, b_, y: [(-w, y, a_), (w, y, a_), (w, y, b_), (-w, y, b_)])(*f(t))
    tube(ring(1.0), .0095, DARK, 4 if lo else 6, closed=True, mesh=K); tube(ring(0.0), .008, DARK, 3 if lo else 5, closed=True, mesh=K)
    if not lo: [tube(ring(t), .0045, DARK, 4, closed=True, mesh=K) for t in (.33, .66)]
    if lo: L = [np.array(ring(t)) for t in (0, 1)]; [K.addm(q) for q in (grid(np.stack([np.vstack([L[0], L[0][:1]]), np.vstack([L[1], L[1][:1]])]), DARK), grid(np.stack([np.vstack([L[0], L[0][:1]]), np.vstack([L[1], L[1][:1]])]), DARK, flip=True))]
    else:
        for i in range(4):
            a0, b0, a1, b1 = np.array(ring(0)[i]), np.array(ring(0)[(i + 1) % 4]), np.array(ring(1)[i]), np.array(ring(1)[(i + 1) % 4]); n = 9 if i % 2 == 0 else 8
            for t in np.linspace(0, 1, n + 1)[:-1]: tube([a0 + (b0 - a0) * t, a1 + (b1 - a1) * t], .0042, DARK, 3, caps=False, mesh=K)
    grid(np.array([[(x, y0, z) for z in z0] for x in (-w0, w0)]), DARK, mesh=K); grid(np.array([[(x, y0 - .004, z) for z in z0] for x in (-w0, w0)]), DARK, flip=True, mesh=K)
    n = unit(np.array([0, -(z1[1] - z0[1]), y1 - y0])); c = np.array([0, .930, z0[1] + (z1[1] - z0[1]) * (.930 - y0) / (y1 - y0)]) + n * .010; uy = np.cross(n, [1., 0, 0]); box(c, (.262, .096, .006), PAINT, 0, R=np.stack([[1., 0, 0], uy, n], 1), mesh=K); pt.quad(K, c + n * .0045, (.120, 0, 0), uy * .0425, DECAL + LOCK, decals.uv('bike2'))
    W = Mesh(); Rr, w = .335, .046; ph = np.linspace(-.1, pi + .1, 4 if lo else 7); revolve([(-w / 2 * cos(p), .300 + (Rr - .300) * max(0, sin(p)) ** .85) for p in ph], RUBBER, 12 if lo else 30, crease=80, mesh=W)
    if lo: revolve([(.016, .302), (.012, .284)], METAL, 12, mesh=W, crease=20, flip=True); revolve([(-.012, .284), (-.016, .302)], METAL, 12, mesh=W, crease=20, flip=True)
    else: revolve([(-.017, .301), (-.015, .286), (0, .278), (.015, .286), (.017, .301)], METAL, 30, mesh=W, crease=60, flip=True)
    tube([(-.04, 0, 0), (.04, 0, 0)], .028, METAL, 4, mesh=W) if lo else revolve([(-.042, 0), (-.042, .020), (-.026, .030), (.026, .030), (.042, .020), (.042, 0)], METAL, 12, mesh=W, crease=30)
    for i in range(6 if lo else 24):
        n = 6 if lo else 24; t = 2 * pi * i / n; s_ = 1 if i % 2 else -1; tube([(s_ * .025, .028 * cos(t + s_ * .9), .028 * sin(t + s_ * .9)), (0, .284 * cos(t), .284 * sin(t))], .0052 if lo else .0021, METAL, 3, caps=False, mesh=W)
    g['wheel'] = W; g['stand'] = STAND['bicycle'](lo)[0]; return {k: v for k, v in g.items() if v.tris}


def bicycle(ao=True):
    a = .35; W = [dict(x=0, y=.335, z=.555, r=.335, w=.046, steer=True, drive=False, parent='steer'), dict(x=0, y=.335, z=-.555, r=.335, w=.046, steer=False, drive=True)]
    P = {'steer': dict(pivot=[0, .820, .323], axis=[0, round(cos(a), 4), round(-sin(a), 4)], open=1.1, fork=True), 'basket': dict(optional=True, parent='steer'), 'crank': dict(pivot=[0, .295, -.06], axis=[1, 0, 0], open=0)}; P['stand'], pl = stand_meta('bicycle')
    inf = {'mass': 22, 'top': 28, 'accel': 9, 'class': 'bicycle', 'comy': .52, 'colors': ['#138a3e'], 'paint2': '#e9ecea', 'cam': dict(dist=3.9, height=1.85), 'doorz': []}
    ex = dict(rider=dict(hip=[0, 1.005, -.315], hands=[[.268, 1.108, .068], [-.268, 1.108, .068]], pose='pedal'), crank=dict(c=[0, .295, -.06], r=.165, x=.160, ratio=2.4), doors=[dict(x=.65, y=0, z=-.10, side='L'), dict(x=-.65, y=0, z=-.10, side='R')], lean=.50, parkLean=pl)
    return bikefinish(_bici, inf, W, P, ex, ao, seats=[(0, 1.005, -.315)], lights=dict(headlights=[[0, .745, .752]], taillights=[[0, .417, -.965]], exhaust=None), optional=('basket',))


BIKES['bicycle'] = bicycle
