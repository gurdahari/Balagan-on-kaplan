"""Light civil helicopter: four seats, bubble cabin, tail fan in a ringed fin, skids.
meshes rotor and tailrotor turn about parts.<name>.axis through parts.<name>.pivot."""
import bpy  # noqa: F401
from math import hypot
from boxy import *
from bikes import hull, outward


class Egg:
    """super-ellipsoid pod: hw, yt, yb = half width, roof and belly line over z; closed elliptically in front of zn and behind zt"""
    creases = []

    def __init__(s, hw, yt, yb, zn, Ln, zt, Lt, p=2.6, q=2.1): s.hw, s.yt, s.yb = [Sp(v, hold=True) for v in (hw, yt, yb)]; s.a = (zn, Ln, zt, Lt, p, q)

    def f(s, P):
        P = np.asarray(P, float); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; zn, Ln, zt, Lt, p, q = s.a; t, b = s.yt(z), s.yb(z); yc, hh = (t + b) / 2, (t - b) / 2
        r = (x / s.hw(z)) ** p + (np.abs(y - yc) / hh) ** p; a = np.maximum(r, 1e-9) ** (q / p) + np.maximum(0, (z - zn) / Ln) ** q + np.maximum(0, (zt - z) / Lt) ** q
        return (np.maximum(a, 1e-9) ** (1 / q) - 1) * .62


class Pod(Boxy):
    def corners(s): s.cz = []; return []                                          # an egg has no corners

    def underbody(s, y0, xs=.90, xi=.52, m=DARK):
        """the belly: the skin itself goes on below the hem"""
        B = s.BL[simplify(s.BL, .003 if not s.lite else .03, .17 if not s.lite else .7)]; ts = np.linspace(0, 1, 6 if not s.lite else 3); X = B[:, None, :] * np.stack([1 - ts, 0 * ts + 1, 0 * ts + 1], 1)[None]
        q = X[1:-1, 1:].reshape(-1, 3); O = np.stack([q[:, 0], 0 * q[:, 0] + 1.25, q[:, 2]], 1); X[1:-1, 1:] = raycast(s.f, O, np.tile([0, -1., 0], (len(O), 1)), 0, 2).reshape(len(B) - 2, -1, 3)
        if not s.lite: X = np.concatenate([newton(s.f, X[:, 0] + [0, .012, 0])[:, None] - normals(s.f, X[:, 0])[:, None] * .003, X[:, 0:1] * [.97, 1, 1] - normals(s.f, X[:, 0])[:, None] * .003, X[:, 1:]], 1); X[[0, -1], :, 0] = 0
        G = grid(X, m, normals(s.f, X.reshape(-1, 3)).reshape(X.shape)); s.g['lod' if s.lite else 'body'].addm(facing(G, (0, -200, 0)).both())


EGG = Egg(hw=[(1.8, .60), (1.2, .665), (.6, .695), (0, .70), (-.6, .665), (-1.1, .56), (-1.6, .42)], yt=[(1.8, 1.74), (1.2, 1.93), (.6, 2.045), (.1, 2.075), (-.5, 2.07), (-1.1, 2.00), (-1.6, 1.93)],
          yb=[(1.8, .66), (1.2, .54), (.6, .50), (0, .50), (-.5, .54), (-1.0, .74), (-1.6, 1.05)], zn=.40, Ln=1.42, zt=-.55, Lt=1.05)
POD = dict(tol=.0016, line_ext=True, axis=(.40, -.62), yc=1.28, R=.80, wb=0, ytop=1.5, hem=[(-2, .84), (-1.05, .80), (-.62, .690), (-.25, .610), (.1, .585), (.9, .585), (1.3, .66), (2, .72)], under=.508, ncol=30, nrow=13, L0=.26, LV=.20, maxlen=.24, fill=(.20, .18), roof_elev=74, edges=(24, 48, 62), ymid=1.28, roof_n=10, lodrows=(1.0, 1.45, 1.8), lodcols=11, lodtol=.014, lodmin=.02, lodcrest=(30, 60),
           shape=EGG, line_step=.12)
BORDER = [(float(z), float(Sp([(1.9, .905), (.6, .905), (-.4, .99), (-1.6, 1.29)])(z))) for z in np.linspace(1.70, -1.56, 15)]                     # colour border on the side
POD['lines'] = [BORDER]
LINE = lambda z: np.interp(-np.asarray(z, float), [-a for a, _ in BORDER], [b for _, b in BORDER])


def pod_tree():
    ws = dict(name='ws', kind='window', centre=True, frit=.030, gfill=(.17, .15), gd=.075, curve=[('t', 0, .490), ('t', .22, .480), ('t', .40, .425), ('s', .52, 1.90), ('s', .78, 1.61), ('s', 1.015, 1.31), ('s', 1.120, 1.11), ('w', 37.0, 1.000), ('w', 20, .968), ('f', 0, .958)], c=(0, 6, 9))
    chin = dict(name='chin', kind='window', frit=.020, gfill=(.2, .2), gd=.09, curve=[('w', 11.5, .900), ('w', 24, .915), ('w', 35, .938), ('w', 37.6, .86), ('w', 33.5, .775), ('w', 22, .745), ('w', 12.5, .752)], c=())
    sm = lambda p, *c: spline_pts(np.array(p, float), .012, closed=True, corners=c)                                                   # smooth outline with rounded corners c
    win = dict(name='winF', kind='window', view='s', r=.055, frit=.020, gfill=(.22, .2), gd=.10, pts=sm([(1.005, 1.105), (.925, 1.31), (.735, 1.58), (.535, 1.80), (.345, 1.905), (.115, 1.920), (.105, 1.50), (.105, 1.105), (.55, 1.100)], 0, 5, 7))
    win2 = dict(name='winR', kind='window', view='s', r=.055, frit=.020, gfill=(.22, .2), gd=.10, pts=sm([(-.065, 1.105), (-.062, 1.50), (-.055, 1.920), (-.29, 1.895), (-.485, 1.755), (-.605, 1.53), (-.648, 1.28), (-.625, 1.105), (-.34, 1.105)], 0, 2, 7))
    return [ws, chin, dict(name='doorF', kind='door', view='s', r=.07, thick=.035, mesh='door*', pts=sm([(1.030, .745), (1.085, .98), (1.000, 1.29), (.790, 1.60), (.585, 1.835), (.370, 1.958), (.055, 1.976), (.040, 1.36), (.035, .745), (.53, .742)], 0, 6, 8), kids=[win]),
            dict(name='doorR', kind='shut', view='s', r=.07, pts=sm([(-.005, .745), (.000, 1.36), (.010, 1.976), (-.33, 1.955), (-.555, 1.800), (-.690, 1.500), (-.728, 1.18), (-.690, .93), (-.500, .752), (-.25, .745)], 0, 2), kids=[win2]),
            dict(name='lamp', kind='lamp', view='f', r=.045, pts=[(.060, .775), (.165, .775), (.165, .875), (.060, .875)], lens=HEAD, depth=.035, meta='headlights', drl=[], mods=[dict(s=.5, t=.5, w=.070, h=.070, yaw=0)])]


# ------------------------------------------------------------------------------------------------ parts outside the pod
def boom_axis(z): return np.interp(-np.asarray(z, float), [1.0, 1.7, 2.6, 4.2, 5.7], [1.70, 1.735, 1.775, 1.835, 1.885])


def airframe(M, lo=False):
    """engine cowling, tail boom, stabiliser, fin with fan ring, skids, exhaust"""
    m, n = (6, 8) if lo else (16, 20)
    C = hull([(.42, 2.02, .10, .02, 2.2), (.16, 2.085, .235, .115, 2.4), (-.28, 2.135, .325, .235, 2.8), (-.80, 2.075, .355, .315, 3.0), (-1.30, 1.945, .315, .330, 2.8), (-1.72, 1.830, .235, .255, 2.4)], PAINT, m, n, dome=.7)
    z = np.array([-1.15, -1.6, -2.2, -3.2, -4.4, -5.35]); r = np.array([.275, .215, .165, .138, .112, .094]); B = hull([(a, float(boom_axis(a)), b, b * 1.06, 2.0) for a, b in zip(z, r)], PAINT, 5 if lo else 13, 8 if lo else 18, caps=False); M.addm(B); src = [C, B]
    # intakes with slats, rear outlet, exhaust pipe
    for sd in (1, -1):
        M.addm(overlay_(C, [(-.20, 2.10), (-.62, 2.055), (-.64, 2.245), (-.30, 2.285)], DARK, sd))
        if not lo:
            for t in np.linspace(.12, .88, 4):
                a, b = np.array([-.20, 2.10]) * (1 - t) + np.array([-.30, 2.285]) * t, np.array([-.62, 2.055]) * (1 - t) + np.array([-.64, 2.245]) * t; q = np.linspace(a * .97 + b * .03, a * .03 + b * .97, 4); X = np.array([hit(C, (0, y, zz), (1, 0, 0)) for zz, y in q]); tube((X + [.006, 0, 0]) * [sd, 1, 1], .009, DARK, 4, mesh=M)
    M.addm(C)
    e = [(-.12, 2.16, -1.22), (-.14, 2.32, -1.42), (-.17, 2.37, -1.66)]; tube(e, .062, METAL, 6 if lo else 12, caps=True, mesh=M)
    if not lo: d = unit(np.array(e[2]) - np.array(e[1])); R = frame(d); fan(np.array(e[2]) + d * .0015 + np.array([R @ [.050 * cos(t), 0, .050 * sin(t)] for t in np.linspace(0, 2 * pi, 13)[:-1]]), DARK, M, n=d)
    # stabiliser on the boom
    y = float(boom_axis(-4.45))
    W = Mesh(); k = 3 if lo else 7; xs = np.linspace(-1.02, 1.02, k); prof = [(.5, 0), (.36, .55), (.10, 1), (-.25, .62), (-.5, .06), (-.25, -.62), (.10, -1), (.36, -.55)] if not lo else [(.5, 0), (.1, 1), (-.5, 0), (.1, -1)]
    A = np.array([[(x, y + b * (.030 - .012 * abs(x)), -4.45 - .06 * abs(x) + a * (.40 - .09 * abs(x))) for a, b in prof] for x in xs]); grid(A, PAINT, closev=True, mesh=W); [fan(A[i], PAINT, W) for i in (0, -1)]; M.addm(outward(W))
    fin(M, lo)
    # skids
    for sx in (1, -1):
        s_ = [(-1.30, .062), (-.6, .052), (.4, .052), (1.15, .055), (1.42, .10), (1.60, .24)]; q = spline_pts(np.array([(sx * .98, b, a) for a, b in s_]), .05); q = q[:: 9 if lo else 3]; tube(np.vstack([q, [[sx * .98, .24, 1.60]]]) if lo else q, .038, DARK, 5 if lo else 8, mesh=M)
    for z0, z1, yb in ((.78, .72, .56), (-.72, -.66, .62)):
        q = spline_pts(np.array([(-.98, .075, z0), (-.90, .20, z0), (-.62, .43, (z0 + z1) / 2), (-.30, yb - .02, z1), (0, yb, z1), (.30, yb - .02, z1), (.62, .43, (z0 + z1) / 2), (.90, .20, z0), (.98, .075, z0)]), .05); tube(q[:: 10 if lo else 4], .033, DARK, 5 if lo else 8, mesh=M)
        if not lo:
            for sx in (1, -1): box((sx * .98, .055, z0), (.10, .075, .13), DARK, .01, mesh=M); box((sx * .885, .235, z0 + .0), (.115, .018, .24), DARK, .004, mesh=M)
    # mast fairing
    hull([(2.20, -.30, .21, .36, 2.2), (2.42, -.31, .135, .235, 2.2), (2.62, -.31, .082, .120, 2.1), (2.70, -.31, .062, .075, 2.0)], PAINT, 4 if lo else 9, 7 if lo else 14, axis='y', mesh=M)
    revolve([(2.62, .034), (2.86, .034)], METAL, 6 if lo else 10, 'y', (0, 0, -.31), mesh=M)
    return src


def hit(m, o, d, far=3.0):
    from bikes import bvh
    if not hasattr(m, '_bv'): m._bv = bvh(m)
    h = m._bv.ray_cast(tuple(o), tuple(d), far); return np.array(h[0]) if h[0] is not None else np.array(o, float) + np.array(d) * .3


def overlay_(src, poly, mat, sd, uv=None, axis='side', off=.003, nmin=.30): from finish import overlay; return overlay(src, poly, mat, axis, uv, off, sd, nmin=nmin)


DUCT = (-5.72, 1.905, .365)                                                    # tail fan: z, y, inner radius


def fin(M, lo=False):
    """upright fin with a ring for the fan: thickness field over the side outline"""
    from shapely.geometry import Point as Pt
    zc, yc, r = DUCT; O = spline_pts(np.array([(-5.02, 1.985), (-5.40, 2.235), (-5.66, 2.62), (-5.90, 3.02), (-6.02, 3.10), (-6.30, 3.10), (-6.37, 3.03), (-6.25, 2.62), (-6.215, 2.25), (-6.255, 1.90), (-6.20, 1.58), (-6.02, 1.36), (-5.80, 1.27), (-5.55, 1.29), (-5.33, 1.42), (-5.17, 1.62), (-5.02, 1.78)]), .02, closed=True, corners=(0, 16)); O = O[:-1] if np.allclose(O[0], O[-1]) else O
    O = O[simplify(np.c_[np.vstack([O, O[:1]]), np.zeros(len(O) + 1)], .003 if not lo else .025, .30 if not lo else 2)[:-1]]; pg = Polygon(O).buffer(0); th = np.linspace(0, 2 * pi, 29 if not lo else 11)[:-1]; ri = np.stack([zc + (r + .012) * np.cos(th), yc + (r + .012) * np.sin(th)], 1); edge = pg.exterior
    def T(q):
        d = np.array([edge.distance(Pt(*a)) for a in q]); s = smooth(d, -.02, .155); rr = np.hypot(q[:, 0] - zc, q[:, 1] - yc); ring_ = smooth(-rr, -(r + .15), -(r + .03)); hb = np.interp(q[:, 1], [1.2, 1.9, 2.5, 3.1], [.085, .10, .055, .026]); front = smooth(q[:, 0], -5.35, -5.05) * .02
        return .010 + (hb - .010 + front) * s * (1 - ring_) + ring_ * (.105 * smooth(d, -.01, .06))
    cb = lambda q: q[:, 1] - 2.50 - .28 * (q[:, 0] + 5.9); g = cb(O); k = [i for i in range(len(O)) if g[i] * g[(i + 1) % len(O)] < 0]                       # colour border: straight cut across the fin
    for i in sorted(k, reverse=True): a, b = O[i], O[(i + 1) % len(O)]; ga, gb = g[i], g[(i + 1) % len(O)]; O = np.insert(O, i + 1, a + (b - a) * ga / (ga - gb), 0)
    ib = [i for i in range(len(O)) if abs(cb(O[i:i + 1])[0]) < 1e-9]; pts = []
    if not lo:
        for rr in (r + .055, r + .115): pts += [(zc + rr * cos(t), yc + rr * sin(t)) for t in np.linspace(0, 2 * pi, 27)[:-1]]
        for d in (.05, .12): q = pg.buffer(-d).exterior; pts += [q.interpolate(s).coords[0] for s in np.arange(0, q.length, .11)]
        pts += [(a, b) for b in np.arange(2.32, 3.0, .13) for a in np.arange(-6.2, -5.3, .13)]
        keep = []
        for p in pts:
            if pg.buffer(-.02).contains(Pt(*p)) and abs(cb(np.array([p]))[0]) > .03 and hypot(p[0] - zc, p[1] - yc) > r + .04 and all(hypot(p[0] - a, p[1] - b) > .045 for a, b in keep): keep.append(p)
        pts = keep
    mid = [tuple(O[ib[0]] + (O[ib[1]] - O[ib[0]]) * f) for f in ((.33, .67) if not lo else ())]; n0 = len(O) + len(ri); pts = mid + list(pts); t = tri2(O, [ri], np.array(pts) if len(pts) else None, [[ib[0]] + [n0 + i for i in range(len(mid))] + [ib[1]]]); Q = np.vstack([O, ri] + ([np.array(pts)] if len(pts) else [])); h = T(Q); e = 2e-3; nz, ny = (T(Q + [e, 0]) - T(Q - [e, 0])) / (2 * e), (T(Q + [0, e]) - T(Q - [0, e])) / (2 * e)
    for sx in (1, -1):
        P = np.stack([sx * h, Q[:, 1], Q[:, 0]], 1); N = unit(np.stack([0 * h + sx, -ny, -nz], 1)); g = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]); tt = t if g[:, 0].sum() * sx > 0 else t[:, ::-1]; mm = np.where(cb(Q[t].mean(1)) > 0, PAINT2, PAINT); [M.add(P, N, tt[mm == k], int(k) + LOCK) for k in np.unique(mm)]
    A = np.stack([0 * O[:, 0], O[:, 1], O[:, 0]], 1); a = h[:len(O)]; A = np.vstack([A, A[:1]]); a = np.append(a, a[0]); nn = np.gradient(A, axis=0); nn = unit(np.stack([0 * a, -nn[:, 2], nn[:, 1]], 1)); s0 = np.sign(((A - A.mean(0)) * nn).sum()); E = grid(np.stack([A + a[:, None] * [1, 0, 0], A - a[:, None] * [1, 0, 0]], 1), PAINT, np.stack([nn * s0, nn * s0], 1)); p_, n_, u_, m_, t_ = E.arrays(); mm = np.where(cb(p_[t_].mean(1)[:, [2, 1]]) > 0, PAINT2, PAINT); [M.add(p_, n_, t_[mm == q], int(q), u_) for q in np.unique(mm)]
    w = float(T(ri).mean()); D = Mesh(); revolve([(-w, r + .012), (-w * .7, r), (w * .7, r), (w, r + .012)], DARK, len(th), 'x', (0, yc, zc), crease=50, mesh=D, flip=True); M.addm(D)
    # hub housing on struts
    revolve([(-.085, 0), (-.085, .075), (-.02, .085), (.0, .085)], [DARK, DARK, DARK], 6 if lo else 14, 'x', (-.0, yc, zc), mesh=M)
    if not lo:
        for i in range(3): a = 2 * pi * i / 3 + .5; tube([(-.055, yc + .07 * sin(a), zc + .07 * cos(a)), (-.055, yc + (r + .004) * sin(a), zc + (r + .004) * cos(a))], .016, DARK, 5, caps=False, mesh=M, flat=.6)
        revolve([(0, .030), (.045, .026), (.060, 0)], TAIL, 8, 'y', (0, 3.10, -6.15), mesh=M)


def fanrotor():
    zc, yc, r = DUCT; M = Mesh(); revolve([(.005, .080), (.055, .074), (.080, .050), (.088, 0)], [DARK, METAL, METAL], 14, 'x', (0, yc, zc), mesh=M)
    for i in range(9):
        a = 2 * pi * i / 9; A = []
        for rr, w, tw in ((.070, .050, 38), (.20, .062, 27), (r - .010, .056, 18)):
            c = np.array([.030, yc + rr * sin(a), zc + rr * cos(a)]); t = np.array([0, cos(a), -sin(a)]); d = t * cos(radians(tw)) + np.array([1., 0, 0]) * sin(radians(tw)); A.append([c - d * w, c + d * w])
        A = np.array(A); n = unit(np.cross(A[1, 1] - A[1, 0], A[2, 0] - A[0, 0]))
        for s in (1, -1): grid(A + n * s * .003, METAL, np.broadcast_to(n * s, A.shape), flip=False, mesh=M)
    return M


RC, RR = np.array([0, 2.90, -.31]), 5.05                                         # rotor centre and radius


def mainrotor(nb=3):
    M = Mesh(); y = RC[1]; revolve([(-.10, .050), (-.075, .092), (.0, .105), (.05, .085), (.10, .055), (.115, 0)], [DARK, METAL, METAL, DARK, DARK], 14, 'y', RC, mesh=M)
    for i in range(nb):
        a = 2 * pi * i / nb + .5; R = roty(a); B = Mesh(); box((0, -.005, .245), (.085, .055, .34), METAL, .012, mesh=B); box((0, -.004, .47), (.125, .036, .17), DARK, .008, mesh=B)
        rs = [.52, .60, .72, 1.4, 2.4, 3.4, 4.3, RR - .34, RR - .06, RR]; ch = [.13, .20, .235, .235, .235, .235, .235, .235, .225, .13]
        prof = [(.5, 0), (.40, .60), (.18, 1), (-.20, .55), (-.5, .04), (-.20, -.55), (.18, -1), (.40, -.60)]; dr = lambda r: -.0085 * max(0, r - .5) ** 1.75 + .018 * r * 0
        X = np.array([[(u * c - (c - .235) * .15, dr(r) + v * .016 * (1 if c > .14 else .6) + u * c * .07 * (1 - r / RR), r) for u, v in prof] for r, c in zip(rs, ch)]); O = Mesh(); grid(X, DARK, closev=True, mesh=O); [fan(X[j], DARK, O) for j in (0, -1)]; O = outward(O); p, n, u, m, t = O.arrays(); zt = p[t][:, :, 2].mean(1); mm = np.where(zt > RR - .34, WHITE, DARK)
        for k in np.unique(mm): B.add(p, n, t[mm == k], int(k) + LOCK, u)
        tube([(.06, -.10, .06), (.075, -.02, .22)], .010, METAL, 5, mesh=B); M.addm(B.moved(RC, R))
    M.weld(); return M


def heli(ao=True):
    from finish import overlay, rect
    c = Pod(POD); K = c.K; f = c.f; g = c.g; B = g['body']
    c.k['classify'] = lambda P, sd: np.where(P[:, 1] < LINE(P[:, 2]), PAINT2, PAINT)
    tree = pod_tree(); c.skin(tree); c.roofpanel(); c.underbody(POD['under'], m=PAINT2)
    A = Mesh(); src = airframe(A); B.addm(A)
    for sd in (1, -1):                                                           # stripe and registration on the boom
        b = src[1]; B.addm(overlay(b, [(-1.55, 1.655), (-5.05, 1.800), (-5.05, 1.845), (-1.55, 1.715)], PAINT2, 'side', side=sd, nmin=.1)); B.addm(overlay(b, [(-2.02, 1.775), (-3.02, 1.815), (-3.02, 1.945), (-2.02, 1.905)], DECAL, 'side', decals.uv('heli'), side=sd, nmin=.1, off=.004))
    # centre post of the screen, pitot tube, wiper, door handles, steps, aerials
    z = np.linspace(.50, 1.0, 5); top = K.cast('t', np.stack([0 * z, z], 1)); fr = K.cast('f', np.stack([np.zeros(6), np.linspace(1.62, .965, 6)], 1)); L = np.vstack([top, fr]); L = L[simplify(L, .004, .3)]; N = normals(f, L); tube(L + N * .002, .013, DARK, 5, caps=False, mesh=B, up=(1, 0, 0), flat=.7)
    P = K.one(('t', 0, .30)); tube([P, P + [0, .16, -.06]], .006, DARK, 4, mesh=B); P = K.one(('t', 0, -.05))
    for k, (z, y) in {'doorL': (.12, .985), 'body': (-.60, .985)}.items():
        P = K.one(('s', z, y)); H = pt.handle(P, normals(f, P[None])[0], (0, 0, 1), m=DARK, L=.12, w=.018, h=.022)
        if k == 'body': B.addm(H.both())
        else: g['doorL'].addm(H); g['doorR'].addm(H.mirrored())
    # cabin: floor, seats, console, sticks, bulkhead, linings
    fl = .705; hip = (.345, 1.005, .235); I = Mesh(); xi = .60
    grid(np.array([[(-xi, fl, 1.18), (0, fl, 1.30), (xi, fl, 1.18)], [(-xi, fl, -.78), (0, fl, -.78), (xi, fl, -.78)]]), INTER + LOCK, flip=False, mesh=I)
    for sx in (1, -1): I.addm(pt.seat(w=.46, cush=.46, back=.60, recline=14, thick=.09, bolster=.02).moved((sx * hip[0], hip[1], hip[2]))); box((sx * hip[0], (fl + hip[1] - .12) / 2, hip[2] + .08), (.36, hip[1] - .10 - fl, .36), INTER, .01, mesh=I, faces='xXzZ')
    I.addm(pt.bench(1.06, (0, 1.010, -.46), .58, recline=12, cush=.44, thick=.10, heads=2)); box((0, (fl + .88) / 2, -.40), (1.10, .88 - fl, .40), INTER, .0, mesh=I, faces='xXzZ')
    q = np.array([[(x, y, -.80 + .10 * (y - 1)) for x in (-.62, 0, .62)] for y in (.70, 1.40, 2.02)]); grid(q, INTER + LOCK, flip=False, mesh=I)
    # instrument console: narrow pillar with two screens
    S_ = [[(-w, y, z0), (-w, y, z1), (w, y, z1), (w, y, z0)] for y, w, z0, z1 in ((fl, .10, .80, 1.04), (1.02, .13, .84, 1.10), (1.06, .25, .86, 1.13), (1.29, .255, .95, 1.13), (1.31, .235, .97, 1.12))]; O = Mesh(); X = np.array(S_); pp = Mesh(); grid(X, INTER, closev=True, mesh=pp); a_, b_, u_, m_, t_ = pp.arrays(); facet(a_, t_, INTER, 40, O); fan(X[-1], INTER, O); I.addm(outward(O))
    n = unit(np.array([0, .09, -.23]) * [0, 1, 1]); n = unit(np.cross([1., 0, 0], [0, .23, .09])); n = -n if n[2] > 0 else n; ct = np.array([0, 1.175, .905]); up = unit(np.cross(n, [1., 0, 0])); up = up if up[1] > 0 else -up
    for x, nm, w in ((.120, 'cluster', .112), (-.120, 'screen', .112)): pt.quad(I, ct + n * .004 + [x, 0, 0], (-w, 0, 0), up * (.078 if nm == 'cluster' else .080), DECAL + LOCK, decals.uv(nm))
    for sx in (1, -1):
        x = sx * hip[0]; tube([(x, fl, hip[2] + .42), (x, fl + .20, hip[2] + .47), (x, fl + .37, hip[2] + .36), (x, fl + .50, hip[2] + .345)], .013, DARK, 6, mesh=I); tube([(x, fl + .47, hip[2] + .350), (x, fl + .60, hip[2] + .335)], .021, RUBBER, 7, mesh=I)
        tube([(x + .245, fl + .14, hip[2] - .10), (x + .245, fl + .40, hip[2] + .26)], .012, DARK, 5, mesh=I); tube([(x + .245, fl + .36, hip[2] + .205), (x + .245, fl + .43, hip[2] + .305)], .020, RUBBER, 6, mesh=I)
        for d in (-.075, .075): box((x + d, fl + .13, 1.03), (.075, .13, .014), DARK, 0, R=rotx(-.4), mesh=I, faces='zZxXY')
    from cabin import tuck
    class _c: pass
    _c.f = staticmethod(f); tuck(_c, I, .035)
    xs = np.linspace(-.44, .44, 7); zf = np.interp(np.abs(xs), [0, .22, .40, .5], [.488, .478, .424, .36]); T = np.array([[c.T.to3(np.array([[x, -(a * (1 - t) - .74 * t)]]))[0] - [0, .030, 0] for x, a in zip(xs, zf)] for t in np.linspace(0, 1, 6)]); grid(T, INTER + LOCK, flip=True, mesh=I); B.addm(I)
    for sd in 'LR': wn = [c.outline(dict(q)) for q in (pod_tree()[3]['kids'][0], )]; ws_ = [c.outline(dict(q)) for q in pod_tree()[:2]]; dr = c.outline(dict(pod_tree()[2])); c.lining(-.74, .03, .72, 1.98, wn, sd, th=.035)
    g['rotor'] = mainrotor(); g['tailrotor'] = fanrotor(); zc, yc, r = DUCT
    # lights on the stabiliser tips and the belly
    y = float(boom_axis(-4.45)); box((1.035, y, -4.47), (.03, .03, .09), TAIL, .008, mesh=B); box((-1.035, y, -4.47), (.03, .03, .09), HEAD, .008, mesh=B); revolve([(0, .035), (-.03, .030), (-.045, 0)], TAIL, 8, 'y', (0, .55, .05), mesh=B, flip=True)
    c.meta['taillights'] = [[1.035, y, -4.47], [0, 3.14, -6.15]]; c.meta['wheels'] = []; c.meta['exhaust'] = [-.17, 2.37, -1.70]; c.meta['seats'] = [hip, (-hip[0], hip[1], hip[2]), (.27, 1.01, -.46), (-.27, 1.01, -.46)]; c.meta['doors'] = [dict(x=sx * 1.36, y=0, z=z, side=sd) for z in (.50, -.34) for sx, sd in ((1, 'L'), (-1, 'R'))]
    x = float(K.one(('s', 1.0, .95))[0]) - .02; p = {}
    for sd, sg in (('L', 1), ('R', -1)): p['door' + sd] = dict(pivot=[round(sg * x, 3), .95, 1.03], axis=[0, 1, 0], open=-1.15 * sg); p['door' + sd + '_glass'] = dict(p['door' + sd], parent='door' + sd)
    p['rotor'] = dict(pivot=RC.tolist(), axis=[0, 1, 0], open=0, spin=41.0, alone=True); p['tailrotor'] = dict(pivot=[0, yc, zc], axis=[1, 0, 0], open=0, spin=240.0, alone=True)
    inf = {'mass': 1150, 'top': 235, 'class': 'heli', 'comy': 1.35, 'comz': -.25, 'colors': ['#f4f4f2', '#c9352b', '#1d2f4f', '#e2b21a'], 'paint2': '#1f4f8f', 'cam': dict(dist=11.5, height=4.4)}
    def lx(M):
        airframe(M, True); [overlay(M, [(-2.02, 1.775), (-3.02, 1.815), (-3.02, 1.945), (-2.02, 1.905)], DECAL, 'side', decals.uv('heli'), side=sd, nmin=.1, off=.006, mesh=M) for sd in (1, -1)]
    ex = {'hover': dict(rotorRadius=RR, rotorCentre=RC.tolist(), blades=3, tailRadius=r, tailCentre=[0, yc, zc]), 'controls': dict(cyclic=[[.345, fl + .56, hip[2] + .34], [-.345, fl + .56, hip[2] + .34]], collective=[[.59, fl + .41, hip[2] + .28], [-.10, fl + .41, hip[2] + .28]], pedals=[[.42, fl + .13, 1.02], [.27, fl + .13, 1.02]])}
    return finishbox(c, tree, inf, p, lx, ao=ao, extra_meta=ex)
