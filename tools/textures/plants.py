"""Foliage pictures: flat sprays of leaves in three sizes for the trees and shrubs of the game (run with the bpy python).

  python plants.py [--draft] [names..]     -> $TEX_WORK/leaf/NAME.npz  (alpha, irr, nrm, alb)
  python leaves_pack.py                    -> game/assets/tex/leaves.webp, leaves_n.webp, leaves.json

Every picture is a twig that starts in the middle of its lower edge and grows upwards; game/js/world/treegen.js hangs it on real branches.
  S  one spray (0.6-0.9 m), leaves in their true size, about half of it is air      M  a small branch of several sprays      L  a whole bough
All three show the same leaves in the same size, so a tree does not change when the game goes from one to the next.
Card space: x right, z up, the viewer looks along +y (smaller y = closer).
"""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bkit import Geo, M, lin, render

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
LEAF = M((0.1, 0.1, 0.1), 0.6, 'plain')
CARDS = {}
FRONT = np.array([0.0, -1.0, 0.0])
UP = np.array([0.0, 0.0, 1.0])


def nz(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def L_(*h):
    return np.array([lin(q) for q in h], float)


def bez(a, b, c, n=12):
    t = np.linspace(0, 1, n)[:, None]
    a, b, c = [np.asarray(q, float) for q in (a, b, c)]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c


def at(p, t):
    """position and tangent at parameters t (0..1) of a polyline"""
    p = np.asarray(p)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.asarray(t) * d[-1]
    q = np.stack([np.interp(s, d, p[:, k]) for k in range(3)], -1)
    tg = nz(np.gradient(p, axis=0))
    g = np.stack([np.interp(s, d, tg[:, k]) for k in range(3)], -1)
    return q, nz(g)


def tones(r, n, cols, spread=0.10, w=None):
    """n leaf colours from a palette with brightness / hue scatter"""
    c = L_(*cols)
    a = c[r.choice(len(c), n, p=w)]
    b = c[r.choice(len(c), n, p=w)]
    q = r.random((n, 1)) * 0.5
    c = a * (1 - q) + b * q
    return c * np.exp(r.normal(0, spread, (n, 1))) * np.exp(r.normal(0, spread * 0.35, (n, 3)))


# leaf outlines: half width along the blade
elliptic = lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** 0.88) ** 0.80
ovate = lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.80
rounded = lambda t: np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** 0.74), 0, 1) ** 0.52 * np.where(t > 0.86, np.clip((1.0 - t) / 0.14, 0, 1) ** 0.7, 1)
lance = lambda t: np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** 0.70), 0, 1) ** 0.9
strap = lambda t: np.clip(t * 6, 0.25, 1) * np.clip((1.02 - t) * 2.4, 0, 1) ** 0.8


class Fr:
    """local frame of a spray inside the card: x right, y away from the viewer, z along the twig"""

    def __init__(f, o=(0, 0, 0), z=(0, 0, 1), front=(0, -1, 0)):
        f.o = np.asarray(o, float)
        ez = nz(z)
        ey = -np.asarray(front, float)
        ey = nz(ey - (ey @ ez) * ez)
        f.R = np.stack([np.cross(ey, ez), ey, ez])

    def p(f, v):
        return f.o + np.asarray(v, float) @ f.R

    def d(f, v):
        return np.asarray(v, float) @ f.R


class Pic:
    """one picture: collects blades per outline and drops what would be cut by the border"""

    def __init__(q, S, r, w, h, lod):
        q.S, q.r, q.w, q.h, q.lod, q.f = S, r, w, h, lod, Fr((w / 2, 0, 0))
        q.keep = (1, .72)[lod]
        q.shoot = False
        q.b = {}

    def leaf(q, P, D, N, L, W, col, shape='elliptic', **k):
        n = len(P)
        if q.lod and shape not in ('petal', 'bract', 'leaflet'):           # branches and boughs lie over each other in the crown: more air in each of them
            i = q.r.random(n) < q.keep
            sel = lambda v: v[i] if np.ndim(v) and len(np.atleast_1d(v)) == n else v
            P, D, N, L, W, col, k = P[i], D[i], N[i], sel(L), sel(W), np.broadcast_to(np.asarray(col, float), (n, 3))[i], {a: sel(np.asarray(v)) for a, v in k.items()}
            n = len(P)
            if not n:
                return
        col = np.broadcast_to(np.asarray(col, float), (n, 3)).copy()
        if shape in ('elliptic', 'ovate', 'rounded', 'lance'):             # a few leaves turn yellow, fewer are dry
            u = q.r.random(n)
            col[u < .030] = tones(q.r, int((u < .030).sum()), ['#a9a04a', '#bba84e', '#93984a'], .10)
            i = (u > .030) & (u < .042)
            col[i] = tones(q.r, int(i.sum()), ['#8a6a3c', '#9c7c4a'], .12)
        f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy()
        q.b.setdefault(shape, []).append((q.f.p(P), nz(q.f.d(D)), nz(q.f.d(N)), f(L), f(W), np.broadcast_to(np.asarray(col, float), (n, 3)).copy(), {a: f(v) for a, v in dict(dict(fold=.25, curl=.15, sweep=0, twist=0), **k).items()}))

    def wood(q, p, r0, r1, col, n=5):
        P = q.f.p(p)
        m = 0.004 * q.w
        ok = (P[:, 0] > m) & (P[:, 0] < q.w - m) & (P[:, 2] < q.h - m)
        k = len(P) if ok.all() else int(np.argmin(ok))
        if k > 1:
            q.S.tube(P[:k], np.linspace(r0, r1, len(P))[:k], col, n, caps=False)

    def ball(q, c, R, col, n=12):
        """fruit"""
        c = q.f.p(c)
        if R < c[0] < q.w - R and R < c[2] < q.h - R:
            q.S.dome(c[0], c[2], c[1], R, R, M(col, 0.5), n, 6)

    def done(q, STY):
        for sh, B in q.b.items():
            st = STY.get(sh, {})
            P, D, N, L, W, C = [np.concatenate([x[i] for x in B]) for i in range(6)]
            K = {a: np.concatenate([x[6][a] for x in B]) for a in B[0][6]}
            N = nz(N - (N * D).sum(1, keepdims=True) * D)
            X = np.cross(D, N)
            m = 0.010 * q.w
            ok = np.ones(len(P), bool)
            for t in (0.0, 0.35, 0.7, 1.0):
                c = P + D * (t * L)[:, None] - N * (K['curl'] * t * t * L)[:, None] + X * (K['sweep'] * t * t * L)[:, None]
                e = np.abs(X) * (W * 0.5 * (0.2 if t in (0.0, 1.0) else 1.0))[:, None]
                ok &= (c[:, 0] - e[:, 0] > m) & (c[:, 0] + e[:, 0] < q.w - m) & (c[:, 2] - e[:, 2] > m * 0.6) & (c[:, 2] + e[:, 2] < q.h - m)
            P, D, N, L, W, C = P[ok], D[ok], N[ok], L[ok], W[ok], C[ok]
            K = {a: v[ok] for a, v in K.items()}
            if not len(P):
                continue
            seg = max(2, st.get('seg', 6) - q.lod * 2)
            fn = st.get('fn') or globals().get(sh)
            tip = st.get('tip')
            q.S.leaves(P + N * 0.0005, D, N, L, W, LEAF, C, seg=seg, shape=fn, cols2=None if tip is None else C * 0.4 + 0.6 * lin(tip), **K)
            un = st.get('under')
            if un:
                q.S.leaves(P - N * 0.0005, D, N, L, W, LEAF, un(C), seg=seg, shape=fn, **K)
            rib = st.get('rib')
            if rib and q.lod < 2:
                q.S.leaves(P + N * 0.0016, D, N, L * 0.95, W * st.get('ribw', 0.08), LEAF, rib(C), seg=seg, shape=lambda t: 1 - 0.75 * t, **dict(K, fold=K['fold'] * 0))


def card(name, w, h, px, sty=None, **k):
    def deco(f):
        CARDS[name] = dict(name=name, w=w, h=h, px=px, f=f, sty=sty or {}, **k)
        return f
    return deco


def alternate(r, p, n, t0=0.12, out=0.85, along=0.55, pair=False, nj=0.38, dj=0.27, front=(0.0, -0.9, 0.30), whorl=0.0):
    """leaf bases, directions and normals along a twig in local space; blades lie roughly in the plane of the spray"""
    t = np.linspace(t0, 1.0, n) + (0 if pair else r.normal(0, 0.25 / n, n))
    if pair:
        t = np.repeat(np.linspace(t0, 1.0, (n + 1) // 2), 2)[:n]
    P, T = at(p, np.clip(t, 0, 1))
    fr = np.asarray(front, float)
    side = nz(np.cross(T, fr))
    s = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)[:, None]
    e = np.linspace(0, 1, n)[:, None] ** 4
    D = nz(T * (along + 0.7 * e) + side * s * out * (1 - 0.7 * e) + fr * r.normal(0, whorl, (n, 1)) + r.normal(0, dj, (n, 3)))
    N = nz(fr + r.normal(0, nj, (n, 3)))
    return P, D, N


def twigs(q, H, n, col, r0=0.0045, spread=0.62, bend=0.10, t0=0.06, t1=0.88, depth=0.05, a0=62, a1=30, sway=0.03, lift=0.25, extra=0):
    """leading twig with alternate side twigs that get shorter towards the tip, and some that lie across; returns their polylines"""
    r = q.r
    if q.shoot:                                                            # a long thin shoot with short side twigs
        n, spread, extra, sway, a0, r0 = 5, spread * .42, 0, .13, a0 * .9, r0 * .72
    top = np.array([r.normal(0, sway), r.normal(0, depth * 0.5), H])
    main = bez([0, 0, 0], [r.normal(0, sway * 1.4), r.normal(0, depth * 0.4), H * 0.5], top, 14)
    q.wood(main, r0, r0 * 0.35, col, 6)
    out = [main]
    for k in range(n):
        t = t0 + (t1 - t0) * (k + 0.5 + r.normal(0, 0.18)) / n
        s = 1 if (k + (q.flip if hasattr(q, 'flip') else 0)) % 2 else -1
        P, T = at(main, [t])
        a = np.radians(a0 + (a1 - a0) * t + r.normal(0, 6))
        L = H * spread * (1 - t) ** 0.65 * r.uniform(0.72, 1.12) + 0.05 * H
        d = np.array([np.sin(a) * s, r.normal(0, depth * 4), np.cos(a)])
        e = P[0] + d * L + np.array([0, 0, bend * L])
        m = P[0] + np.array([d[0] * 0.62, d[1] * 0.4, d[2] * lift * 1.6]) * L
        p = bez(P[0], m, e, 10)
        q.wood(p, r0 * 0.55, r0 * 0.22, col, 5)
        out.append(p)
    for k in range(extra):
        P, T = at(out[int(r.integers(0, len(out)))], [r.uniform(.25, .75)])
        a = r.uniform(-1.25, 1.25)
        L = H * r.uniform(.16, .30)
        e = P[0] + np.array([np.sin(a), r.uniform(-.5, .2), np.cos(a) * .9 + .1]) * L
        p = bez(P[0], (P[0] + e) / 2 + [0, -.01, .02], e, 7)
        q.wood(p, r0 * 0.40, r0 * 0.2, col, 4)
        out.append(p)
    return out


# ------------------------------------------------------------------------------------------- one spray of every species
def sp_ficus(q, H):
    r = q.r
    for p in twigs(q, H, 11, M('#8d8272', .9), 0.0050, spread=.58, extra=9):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(5, int(ln / 0.0155))
        P, D, N = alternate(r, p, n, t0=0.06)
        L = r.uniform(0.045, 0.074, n)
        c = tones(r, n, ['#45602e', '#507038', '#3b5327', '#5c7a3e'], 0.13)
        if r.random() < 0.55:
            c[-3:] = tones(r, 3, ['#6f8d42', '#7b984b', '#66843c'], 0.08)
        q.leaf(P, D, N, L, L * r.uniform(0.44, 0.54, n), c, fold=r.uniform(0.10, 0.40, n), curl=r.uniform(0.0, 0.30, n))


def sp_citrus(q, H, cols=('#46662f', '#527337', '#3b5828', '#628344'), fruit=True, l0=.060, l1=.088, wr=(.44, .54), shape='elliptic', wood='#7c8658'):
    r = q.r
    for i, p in enumerate(twigs(q, H, 7, M(wood, .8), 0.0050, spread=.56)):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(4, int(ln / 0.021))
        P, D, N = alternate(r, p, n, t0=0.12, out=.80)
        L = r.uniform(l0, l1, n)
        q.leaf(P, D, N, L, L * r.uniform(*wr, n), tones(r, n, list(cols), 0.11), shape, fold=r.uniform(0.15, 0.5, n), curl=r.uniform(0.0, 0.35, n))
        if fruit and i in (2, 5) and q.lod < 3 and r.random() < .75:
            q.ball(p[6] + [0, -0.045, -0.03], 0.034, '#d8862a')


def sp_olive(q, H):
    r = q.r
    for p in twigs(q, H, 10, M('#9a9484', .9), 0.0042, spread=.55, a0=44, a1=24):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(6, int(ln / 0.0115))
        P, D, N = alternate(r, p, n, t0=0.08, out=.62, along=.80, pair=True, nj=.55, dj=.16)
        L = r.uniform(0.042, 0.066, n)
        q.leaf(P, D, N, L, L * r.uniform(0.20, 0.26, n), tones(r, n, ['#74805a', '#828d66', '#667250', '#93a077'], 0.11), 'lance', fold=r.uniform(0.1, 0.5, n), curl=r.uniform(-0.05, 0.22, n), twist=r.normal(0, 0.5, n))


def sp_sissoo(q, H):
    r = q.r
    for p in twigs(q, H, 7, M('#8a8064', .9), 0.0045, spread=.60, sway=.05):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(3, int(ln / 0.030))
        P, D, N = alternate(r, p, n, t0=0.14, out=.8, nj=.2)
        for i in range(n):                                                # five round leaflets with a small point, the end one largest
            R = r.uniform(0.074, 0.100)
            a = bez(P[i], P[i] + D[i] * R * .5, P[i] + D[i] * R - UP * 0.01, 6)
            q.wood(a, 0.0011, 0.0007, M('#93a05c', .7), 3)
            PP, DD, NN = alternate(r, a, 5, t0=0.30, out=.95, along=.35, nj=.28, front=N[i])
            L = r.uniform(0.034, 0.046, 5) * np.array([.85, .9, 1, 1, 1.15])
            c = tones(r, 1, ['#6d8a42', '#7a964a', '#5f7c38', '#8aa556'], 0.09) * np.exp(r.normal(0, .06, (5, 1)))
            q.leaf(PP, DD, NN, L, L * r.uniform(0.80, 0.92, 5), c, 'rounded', fold=r.uniform(0.05, 0.3, 5), curl=r.uniform(0.0, 0.3, 5))


def pinnate(q, a, n, L, wr, cols, nrm, out=.95, along=.40, shape='elliptic', cs=.08, nj=.22, curl=(0, .25)):
    """one feather leaf along the polyline a with n pairs of leaflets"""
    r = q.r
    P, D, N = alternate(r, a, n * 2 + 1, t0=.22, out=out, along=along, pair=True, nj=nj, dj=.10, front=nrm)
    m = len(P)
    ll = L * r.uniform(.88, 1.08, m) * (0.72 + 0.28 * np.sin(np.pi * np.linspace(.15, .9, m)))
    c = tones(r, 1, cols, cs) * np.exp(r.normal(0, .07, (m, 1)))
    q.leaf(P, D, N, ll, ll * r.uniform(*wr, m), c, shape, fold=r.uniform(.05, .3, m), curl=r.uniform(*curl, m))


def sp_tipuana(q, H, cols=('#728a3e', '#80974a', '#647c36', '#8fa457'), pairs=9, ll=.046, wr=(.40, .48), n=19, R=(.22, .33), shape='elliptic'):
    r = q.r
    if q.shoot:
        n, R = 9, (.17, .25)
    main = bez([0, 0, 0], [r.normal(0, .02), 0, H * .35], [r.normal(0, .03 if not q.shoot else .12), 0, H * (.62 if not q.shoot else .80)], 10)
    q.wood(main, 0.0055, 0.0026, M('#7f755c', .9), 6)
    for k in range(n):
        t = 0.10 + 0.90 * (k / (n - 1)) ** 0.9
        P, T = at(main, [t])
        s = 1 if k % 2 else -1
        a = np.radians(np.interp(t, [0, .6, 1], [88, 56, 22 if k < n - 1 else 0]) + r.normal(0, 13)) * s
        L = r.uniform(*R) * H / .72
        d = np.array([np.sin(a), r.normal(0, .22), np.cos(a)])
        e = P[0] + d * L - np.array([0, 0, .05 * abs(np.sin(a)) * L])
        p = bez(P[0], (P[0] + e) / 2 + np.array([0, -.01, .045 * abs(np.sin(a))]), e, 10)
        q.wood(p, .0014, .0007, M('#a3ad62', .7), 3)
        pinnate(q, p, pairs, ll, wr, cols, nz(FRONT + np.array([0, 0, .35]) + r.normal(0, .22, 3)), shape=shape)


def sp_fern(q, H, cols, n=14, R=(.29, .41), pin=.064, leaflet=.0095, step=.0155, flowers=None, wr=.60, droop=.10):
    """twice-feathered leaves (jacaranda, poinciana, albizia): a rosette of ferns at the end of a thick twig"""
    r = q.r
    if q.shoot:
        n, R = 6, (.26, .36)
    main = bez([0, 0, 0], [r.normal(0, .02), 0, H * .22], [r.normal(0, .02 if not q.shoot else .10), 0, H * (.40 if not q.shoot else .62)], 8)
    q.wood(main, 0.0085, 0.0055, M('#8d8371', .9), 6)
    lod = q.lod
    step = step * (1, 1.25)[lod]
    for k in range(n):
        t = 0.30 + 0.70 * k / (n - 1)
        P, T = at(main, [t])
        s = 1 if k % 2 else -1
        a = np.radians(np.interp(t, [.30, .7, 1], [104, 62, 8]) + r.normal(0, 13)) * s
        L = r.uniform(*R) * H / .8
        d = np.array([np.sin(a), r.normal(0, .25), np.cos(a)])
        e = P[0] + d * L - np.array([0, 0, droop * abs(np.sin(a)) * L * 2])
        p = bez(P[0], (P[0] + e) / 2 + np.array([0, -.02, .085 * abs(np.sin(a)) + .01]), e, 12)
        q.wood(p, .0024, .0008, M('#a0a862', .7), 4)
        up = nz(FRONT + np.array([0, 0, .30]) + r.normal(0, .20, 3))
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        m = max(6, int(ln * .84 / step))
        tt = np.linspace(.14, .99, m)
        PP, TT = at(p, tt)
        side = nz(np.cross(TT, up))
        nn = np.cross(side, TT)
        prof = pin * H / .8 * np.sin(np.pi * (.17 + .73 * (tt - .14) / .85)) ** .65
        c0 = tones(r, 1, cols, .07)[0]
        for sd in (-1, 1):
            Dp = nz(TT * (.45 + .5 * tt[:, None] ** 3) + side * sd * .9 + r.normal(0, .05, (m, 3)))
            Lp = prof * r.uniform(.9, 1.08, m)
            cnt = np.maximum(4, (Lp / (leaflet * .46 * (1, 1.4)[lod])).astype(int))
            for i in range(m):
                z = np.linspace(.04, 1, cnt[i])
                A = PP[i] + Dp[i] * (z * Lp[i])[:, None] - nn[i] * (.14 * z * z * Lp[i])[:, None]
                w = np.cross(Dp[i], nn[i])
                A2 = np.repeat(A, 2, 0)
                sg = np.tile([-1., 1.], len(A))[:, None]
                ll = leaflet * (1, 1.25)[lod] * np.sin(np.pi * (.14 + .78 * np.repeat(z, 2))) ** .4
                q.leaf(A2, nz(Dp[i] * .42 + w * sg * .95 + r.normal(0, .07, A2.shape)), nn[i] + r.normal(0, .18, A2.shape), ll, ll * wr, c0 * np.exp(r.normal(0, .09, (len(A2), 1))), 'leaflet', fold=.1, curl=.05)
    if flowers and r.random() < flowers[1]:
        c = at(main, [1.0])[0][0]
        for _k in range(int(r.integers(7, 14))):
            f5(q, c + np.array([r.normal(0, .075), -.05 + r.normal(0, .02), .06 + r.normal(0, .06)]) * H / .8, flowers[0], .034, .026)


def f5(q, c, cols, L, W, odd=None, ax=None):
    """a five-petalled flower"""
    r = q.r
    ax = nz(np.array([r.normal(0, .45), -1., .3 + r.normal(0, .4)])) if ax is None else ax
    u = nz(np.cross(ax, UP + .01))
    v = np.cross(ax, u)
    a = np.arange(5) * 2 * np.pi / 5 + r.uniform(0, 6)
    R = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]
    cc = tones(r, 1, cols, .06) * np.exp(r.normal(0, .06, (5, 1)))
    if odd is not None:
        cc[0] = lin(odd)
    q.leaf(c + R * .003, R * .92 + ax * .42, ax - R * .3, L * r.uniform(.9, 1.1, 5), W, cc, 'petal', fold=.12, curl=r.uniform(.0, .3, 5))


def sp_bauhinia(q, H, flowers=.45):
    r = q.r
    tw = twigs(q, H, 6, M('#8b7f6c', .9), .0050, spread=.60, sway=.05)
    for p in tw:
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(3, int(ln / .036))
        P, D, N = alternate(r, p, n, t0=.14, out=.9, along=.45, nj=.30)
        L = r.uniform(.052, .078, n)
        c = tones(r, n, ['#7a9250', '#879e5b', '#6b8344', '#95ab68'], .10)
        X = nz(np.cross(D, N))
        for s in (-1, 1):                                                  # two round lobes that part at the tip: the camel's foot
            q.leaf(P + X * (s * L * .17)[:, None], D + X * s * .30, N + X * s * .35, L, L * .62, c * (1.04 if s > 0 else .97), 'rounded', fold=-.04, curl=r.uniform(.0, .2, n))
    if flowers:
        for p in tw[:5]:
            if r.random() < flowers:
                for _k in range(int(r.integers(1, 3))):
                    f5(q, p[-1] + np.array([r.normal(0, .035), -.05, r.normal(-.01, .03)]), ['#c667a6', '#d184b8', '#b8559a', '#dda0c8'], .048, .022)


def sp_brachy(q, H):
    r = q.r
    for p in twigs(q, H, 6, M('#7d8560', .8), .0052, spread=.56):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(3, int(ln / .025))
        P, D, N = alternate(r, p, n, t0=.14, out=.85, nj=.34)
        pet = r.uniform(.025, .048, n)
        Q = P + D * pet[:, None]
        for i in range(n):
            q.wood(np.stack([P[i], (P[i] + Q[i]) / 2, Q[i]]), .0009, .0007, M('#a0ad66', .7), 3)
        L = r.uniform(.052, .078, n)
        c = tones(r, n, ['#5f8238', '#6d9043', '#51732f', '#7d9f50'], .10)
        X = nz(np.cross(D, N))
        q.leaf(Q, D, N, L, L * .44, c, 'ovate', fold=.1, curl=r.uniform(.0, .3, n))   # three pointed lobes
        for s in (-1, 1):
            q.leaf(Q, D * .70 + X * s * .75, N, L * .74, L * .33, c * .97, 'ovate', fold=.08, curl=r.uniform(.0, .3, n))


def sp_eucalypt(q, H):
    r = q.r
    for p in twigs(q, H, 7, M('#a5785c', .8), .0042, spread=.55, a0=34, a1=18, depth=.06):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(4, int(ln / .028))
        P, D, N = alternate(r, p, n, t0=.10, out=.48, along=1.0, nj=.65, dj=.22)
        s = np.where(np.arange(n) % 2 == 0, 1, -1)
        L = r.uniform(.095, .165, n)
        c = tones(r, n, ['#8a9a72', '#97a67f', '#7b8b64', '#a6b28c'], .09)
        old = r.random(n) < .05
        c[old] = tones(r, int(old.sum()), ['#b08a52', '#a5714c'], .1) if old.any() else c[old]
        q.leaf(P, D, N, L, r.uniform(.017, .026, n), c, 'lance', fold=r.uniform(.05, .3, n), curl=r.uniform(-.1, .15, n), sweep=s * r.uniform(.05, .32, n), twist=r.normal(0, .45, n))


def sp_pine(q, H):
    r = q.r
    for p in twigs(q, H, 7, M('#8b7660', .9), .0060, spread=.58, a0=50, a1=30, bend=.16, depth=.08):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = int(ln / .0021 / (1, 1.4)[q.lod])
        t = np.clip(r.uniform(.30, 1.0, n) ** .75, 0, 1)
        P, T = at(p, t)
        a = r.uniform(0, 6.283, n)
        u = nz(np.cross(T, FRONT))
        v = np.cross(T, u)
        rad = u * np.cos(a)[:, None] + v * np.sin(a)[:, None] * .8
        D = nz(T * r.uniform(.55, 1.25, (n, 1)) + rad * .85)
        N = nz(FRONT + rad * .4 + r.normal(0, .3, (n, 3)))
        q.leaf(P, D, N, r.uniform(.070, .105, n), .0021 * (1, 1.35)[q.lod], tones(r, n, ['#6d8148', '#7a8e52', '#5e723d', '#8a9c60'], .11), 'strap', fold=.3, curl=r.uniform(-.05, .15, n))


def sp_cypress(q, H):
    r = q.r
    for p in twigs(q, H, 13, M('#6f5a45', .9), .0052, spread=.42, a0=34, a1=16, bend=.12, depth=.06):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(5, int(ln / .013))
        P, D, N = alternate(r, p, n, t0=.04, out=.55, along=.85, nj=.2, dj=.10)
        L = (.055 + .06 * (1 - np.linspace(0, 1, n)))
        c = tones(r, 1, ['#4d6638', '#587243', '#435a30', '#638050'], .10)
        q.leaf(P, D, N, L, .0062, c * np.exp(r.normal(0, .06, (n, 1))), 'strap', fold=.6, curl=.05)
        for i in range(n):                                                 # scale-leaved twiglets
            m = max(3, int(L[i] / .010))
            t = np.linspace(.12, .96, m)
            s = np.where(np.arange(m) % 2 == 0, 1., -1.)[:, None]
            w = np.cross(D[i], N[i])
            q.leaf(P[i] + D[i] * (t * L[i])[:, None], nz(D[i] * .85 + w * s * .62 + r.normal(0, .1, (m, 3))), N[i] + r.normal(0, .25, (m, 3)), .034 * (1 - t) ** .5 + .012, .0056, c * np.exp(r.normal(.05, .10, (m, 1))) + np.array([.010, .014, .002]) * t[:, None], 'strap', fold=.6, curl=.05)


def sp_bougain(q, H):
    r = q.r
    hue = r.random()
    for p in twigs(q, H, 9, M('#86745c', .9), .0040, spread=.60, bend=-.12, depth=.07):
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(4, int(ln / .024))
        P, D, N = alternate(r, p, n, t0=.08)
        L = r.uniform(.034, .056, n)
        q.leaf(P, D, N, L, L * r.uniform(.56, .66, n), tones(r, n, ['#5c7d3c', '#6b8c47', '#4d6c33'], .11), 'ovate', fold=r.uniform(.1, .4, n), curl=r.uniform(0, .3, n))
        m = max(1, int(ln / .034 * r.uniform(.3, 1.6)))                      # blossoms sit in bunches towards the ends, green shows in between
        PP, T = at(p, r.uniform(.45, 1., m) ** .7)
        for c in PP + r.normal(0, .020, (m, 3)) + FRONT * .018:
            ax = nz(FRONT * .8 + np.array([0, 0, .35]) + r.normal(0, .55, 3))
            u = nz(np.cross(ax, UP + .01))
            v = np.cross(ax, u)
            a = np.arange(3) * 2 * np.pi / 3 + r.uniform(0, 6)
            R = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]
            cc = tones(r, 1, ['#b02a78', '#c03a86', '#9c1f66', '#c8508f'], .16) * np.exp(r.normal(0, .06, (3, 1)))
            q.leaf(c + R * .002, R * .75 + ax * .75, ax - R * .6, r.uniform(.030, .042), r.uniform(.024, .031), cc, 'bract', fold=.22, curl=r.uniform(-.1, .25))


def sp_oleander(q, H):
    r = q.r
    tw = twigs(q, H, 6, M('#8d9266', .8), .0050, spread=.62, a0=34, a1=16)
    for p in tw:
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(6, int(ln / .0125))
        P, D, N = alternate(r, p, n, t0=.06, out=.62, along=.85, nj=.45, dj=.15, whorl=.35)
        L = r.uniform(.090, .140, n)
        q.leaf(P, D, N, L, L * r.uniform(.15, .19, n), tones(r, n, ['#5f7d47', '#6c8b52', '#51703c', '#7c9a60'], .10), 'lance', fold=r.uniform(.15, .4, n), curl=r.uniform(-.02, .2, n))
    cols = ['#e27fa8', '#ec9cbc', '#d96a98', '#e58fb2']
    for p in tw[:5]:
        if r.random() < .8:
            for _k in range(int(r.integers(4, 9))):
                f5(q, p[-1] + np.array([r.normal(0, .034), -.05 + r.normal(0, .015), r.normal(.01, .030)]), cols, .026, .021)


def sp_hibiscus(q, H):
    r = q.r
    tw = twigs(q, H, 7, M('#8a7f66', .9), .0045, spread=.56)
    for p in tw:
        ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        n = max(4, int(ln / .025))
        P, D, N = alternate(r, p, n, t0=.10, out=.9, along=.45)
        L = r.uniform(.056, .086, n)
        q.leaf(P, D, N, L, L * r.uniform(.62, .74, n), tones(r, n, ['#4c7236', '#588040', '#3f622c', '#6b924c'], .11), 'ovate', fold=r.uniform(.1, .35, n), curl=r.uniform(.05, .4, n))
    for p in (tw[2], tw[4], tw[0]):
        if r.random() < .75:
            c, ax = p[-1] + np.array([0, -.06, -.01]), nz(np.array([r.normal(0, .3), -1., .25]))
            f5(q, c, ['#c9301f', '#d8442a', '#b92a24'], .054, .050, ax=ax)
            q.wood(bez(c, c + ax * .03, c + ax * .055 + [0, 0, .008], 5), .0022, .0018, M('#e2a24a', .5), 5)


# ------------------------------------------------------------------------------------------- boughs made of sprays
def bough(q, W, H, fn, h, n, col, r0, tilt=.50, depth=.8):
    """sprays spread evenly over a rounded outline, each on its own branch from a forked bough; fills the picture with lumps and gaps"""
    r = q.r
    main = bez([0, 0, 0], [r.normal(0, .05 * W), 0, H * .35], [r.normal(0, .05 * W), 0, H * .74], 12)
    q.wood(main, r0, r0 * .35, col, 7)
    base = q.f
    C = []                                                                 # best-candidate points: the farthest of many random ones
    for k in range(n):
        x = r.uniform(-1, 1, (90, 2))
        x = x[(np.abs(x) ** 2.0).sum(1) < 1]
        if C:
            x = x[np.argmax(np.min(np.linalg.norm(x[:, None] - np.array(C)[None], axis=2), axis=1) * (1 - .25 * np.hypot(*x.T)))]
        else:
            x = x[0]
        C.append(x)
    for k, x in enumerate(sorted(C, key=lambda x: -abs(x[0]) - abs(x[1]))):
        c = np.array([x[0] * .40 * W, r.normal(0, .10) * depth * W, H * (.53 + x[1] * .37)])
        d = nz(np.array([x[0] * 1.15, r.normal(0, tilt * .8) * depth, .62 + x[1] * .75]) + r.normal(0, tilt * .55, 3) * [1, 0, 1])
        hh = h * r.uniform(.80, 1.10)
        o = c - d * hh * .52
        e = c + d * hh * .48
        lim = [1.0]
        if abs(e[0]) > .485 * W: lim.append(1 - (abs(e[0]) - .485 * W) / (abs(d[0]) * hh))
        if e[2] > H * .985: lim.append(1 - (e[2] - H * .985) / (d[2] * hh))
        if e[2] < .015 * H: lim.append(1 - (.015 * H - e[2]) / (-d[2] * hh))
        hh *= max(.45, min(lim))
        o[2] = max(o[2], .03 * H)
        o[0] = np.clip(o[0], -.44 * W, .44 * W)
        t = np.clip((o[2] / H - .10) / .74 * .85, .05, .95)
        P, T = at(main, [t])
        q.wood(bez(P[0], P[0] * .4 + o * .6 + [0, 0, -.06 * abs(o[0])], o, 8), r0 * .42 * (1 - .4 * t), r0 * .16, col, 5)
        q.f = Fr(base.p(o), base.d(d), base.d(nz(FRONT + np.array([0, 0, .35]) + r.normal(0, tilt * .75, 3))))
        q.flip = k % 2
        fn(q, hh)
        q.f = base


VEIN = dict(under=lambda c: c * 1.22 + np.array([.028, .036, .014]), rib=lambda c: c * 1.45 + np.array([.030, .040, .012]))
STY = dict(elliptic=VEIN, ovate=dict(VEIN, ribw=.07), rounded=dict(VEIN, ribw=.05), lance=dict(seg=6, under=lambda c: c * 1.05 + .010, rib=lambda c: c * 1.3 + .028, ribw=.11),
           leaflet=dict(seg=2, fn=lambda t: np.sin(np.pi * np.clip(t, 0, 1)) ** .55), strap=dict(seg=4), petal=dict(seg=5, fn=lambda t: np.clip(t * 1.5, 0, 1) ** .9 * np.clip((1.05 - t) * 4.5, 0, 1) ** .5, rib=lambda c: c * .75, ribw=.06), bract=dict(seg=5, fn=ovate, under=lambda c: c * .92, rib=lambda c: c * .74, ribw=.07))
OLIVE = dict(STY, lance=dict(seg=5, under=lambda c: c * .35 + np.array([.27, .295, .235]), rib=lambda c: c * 1.5 + .03, ribw=.12))
JAC = ('#7f9a4e', '#8ba65a', '#718b43')
POI = ('#7a9440', '#87a04b', '#6a8436')
RED = (['#d6401f', '#e05426', '#c4301c'], .8)
# name: spray function, height of a spray, twig colour, style, sprays in a bough, has shoots
KIND = {
    'ficus': (sp_ficus, .80, '#8d8272', STY, 11, 1), 'citrus': (sp_citrus, .66, '#7c8658', STY, 10, 0), 'olive': (sp_olive, .60, '#9a9484', OLIVE, 13, 1),
    'sissoo': (sp_sissoo, .72, '#8a8064', STY, 11, 1), 'tipuana': (sp_tipuana, .74, '#7f755c', STY, 12, 1),
    'jacaranda': (lambda q, H: sp_fern(q, H, JAC), .84, '#8d8371', STY, 11, 1),
    'poinciana': (lambda q, H: sp_fern(q, H, POI, pin=.070, leaflet=.0105, flowers=RED), .84, '#9a9184', STY, 11, 0),
    'bauhinia': (sp_bauhinia, .70, '#8b7f6c', STY, 10, 0), 'brachy': (sp_brachy, .72, '#7d8560', STY, 11, 1), 'eucalypt': (sp_eucalypt, .84, '#a5785c', STY, 11, 0),
    'pine': (sp_pine, .62, '#8b7660', STY, 11, 0), 'cypress': (sp_cypress, .62, '#6f5a45', STY, 9, 0),
    'bougain': (sp_bougain, .62, '#86745c', STY, 9, 0), 'oleander': (sp_oleander, .66, '#8d9266', STY, 8, 0), 'hibiscus': (sp_hibiscus, .60, '#8a7f66', STY, 8, 0),
}
PX = dict(S=320, M=208)


def _add(kind):
    fn, h, col, sty, nm, sh = KIND[kind]
    plain = lambda q, H: sp_fern(q, H, POI, pin=.070, leaflet=.0105)
    for v in 'abc':
        if v == 'b' and kind in ('citrus', 'eucalypt', 'cypress', 'bougain', 'oleander', 'hibiscus') or v == 'c' and not sh:
            continue
        s = 256 if kind in ('citrus', 'bougain', 'oleander', 'hibiscus', 'cypress', 'eucalypt') or v == 'c' else PX['S']

        def draw(q, f=plain if kind == 'poinciana' and v == 'a' else fn, v=v):
            q.shoot = v == 'c'
            f(q, h)
        card(f'{kind}_{v}', h * 1.04, h * 1.04, s, sty)(draw)
    w = h * 1.9
    card(f'{kind}_m', w, w, PX['M'], sty, lod=1)(lambda q: bough(q, w, w, plain if kind == 'poinciana' else fn, h, nm, M(col, .9), .011))


for _k in KIND:
    _add(_k)


# ------------------------------------------------------------------------------------------- palms: the game folds and bends these itself
@card('palm_fan', 1.2, 1.2, 320)
def _(q):
    S, r = q.S, q.r
    hub = np.array([0.6, 0.0, 0.36])
    n = 50
    a = np.linspace(-2.10, 2.10, n) + r.normal(0, 0.008, n)
    R = 0.74 * (0.86 + 0.14 * np.cos(a * 0.7)) * r.uniform(0.95, 1.04, n)
    R = np.minimum(R, np.where(np.abs(np.sin(a)) > .1, .585 / np.maximum(np.abs(np.sin(a)), .1), 9))
    R = np.where(np.cos(a) < 0, np.minimum(R, .345 / np.maximum(-np.cos(a), .05)), R)
    d = np.stack([np.sin(a), np.zeros(n) - 0.10, np.cos(a)], 1)
    dl = 2 * 2.10 / n
    split = 0.46
    shape = lambda t: np.where(t < split, t / split, np.clip(1 - (t - split) / (1.02 - split), 0, 1) ** 0.8)
    wid = 2 * R * split * np.tan(dl / 2) * 1.05
    N = np.stack([r.normal(0, 0.10, n), -np.ones(n), r.normal(0.1, 0.08, n)], 1)
    c = tones(r, n, ['#829654', '#8fa25f', '#758a4a'], 0.05)
    P = np.broadcast_to(hub, d.shape) + d * 0.004 - np.array([0, 1, 0]) * (0.004 * (np.arange(n) % 2))[:, None]
    S.leaves(P, d, N, R, wid, LEAF, c, fold=0.55, curl=r.uniform(0.02, 0.16, n), seg=16, shape=shape, cols2=tones(r, n, ['#b3a86a', '#a5a562', '#c0ae74'], 0.06), tp=4.0)
    S.leaves(P - np.array([0, 0.0016, 0]), d, N, R * 0.94, wid * 0.10, LEAF, c * 1.3 + 0.03, fold=0.0, curl=r.uniform(0.02, 0.10, n), seg=8, shape=lambda t: 1 - 0.6 * t)
    pet = bez([0.6, 0.02, 0.0], [0.6, 0.02, 0.18], hub + [0, 0.004, 0.015], 8)
    S.tube(pet, np.linspace(0.016, 0.011, 8), M('#98a05c', 0.5), 8)
    S.leaves([hub + [0, -0.008, -0.01]], [[0, -0.1, 1]], [[0, -1, 0]], [0.07], [0.05], LEAF, [lin('#a3a865')], seg=5, fold=0.3, curl=0, shape=lambda t: 1 - t)


@card('palm_date', 3.2, 0.8, (832, 208))
def _(q):
    # midrib on the centre line: the game folds the picture there; one end is the trunk side
    S, r = q.S, q.r
    p = bez([0.0, 0.0, 0.40], [1.5, -0.02, 0.402], [3.02, 0.02, 0.40], 40)
    S.tube(p, np.linspace(0.026, 0.0035, 40), M('#a5a56c', 0.6), 9)
    n = 104
    for s in (-1, 1):
        t = np.clip(np.linspace(0.12, 0.995, n) + r.normal(0, 0.003, n), 0.12, 1)
        P, T = at(p, t)
        side = np.stack([-T[:, 2], np.zeros(n), T[:, 0]], 1) * s
        ang = np.interp(t, [0.12, 0.5, 0.9, 1.0], [1.15, 0.88, 0.58, 0.20]) + r.normal(0, 0.07, n)
        L = 0.44 * np.sin(np.pi * (0.10 + 0.76 * t ** 0.9)) ** 0.70 * r.uniform(0.90, 1.05, n)
        rank = r.choice([-1, 0, 1], n)
        D = T * np.cos(ang)[:, None] + side * np.sin(ang)[:, None] + FRONT * (0.10 + 0.30 * rank)[:, None]
        lim = np.where(D[:, 2] > 0, (0.785 - P[:, 2]) / np.maximum(D[:, 2], 1e-3), (P[:, 2] - 0.015) / np.maximum(-D[:, 2], 1e-3))
        L = np.minimum(L, lim * 1.02)
        N = nz(FRONT + side * 0.35 * s + UP * 0.4 + r.normal(0, 0.12, (n, 3)))
        c = tones(r, n, ['#83936c', '#90a078', '#758660'], 0.06)
        tip = np.where(r.random((n, 1)) < 0.35, L_('#b5a873'), c * 1.05)
        S.leaves(P, D, N, L, r.uniform(0.020, 0.029, n), LEAF, c, fold=0.75, curl=r.uniform(0.0, 0.16, n), seg=8, shape=lambda t: np.clip(t * 9, 0.35, 1) * np.clip((1.01 - t) * 1.9, 0, 1) ** 0.75, cols2=tip, tp=4.0)


# ------------------------------------------------------------------------------------------- ground
def tuft(q, n, w, h, cols, dry, hmin, hmax, wid=(.0036, .0062), seeds=0):
    S, r = q.S, q.r
    x = np.clip(r.normal(0, 0.42, n), -1.0, 1.0)
    P = np.stack([w / 2 + w * .30 * x, r.uniform(-0.05, 0.05, n), np.full(n, -0.004)], 1)
    a = x * 0.55 + r.normal(0, 0.26, n)
    L = h * r.uniform(hmin, hmax, n) * (1 - 0.30 * np.abs(x))
    D = np.stack([np.sin(a), r.normal(0, 0.25, n), np.cos(a)], 1)
    N = np.stack([-np.sign(a) * 0.55 * np.cos(a) + r.normal(0, 0.3, n), -0.8 * np.ones(n), 0.45 * np.ones(n)], 1)
    c = tones(r, n, cols, 0.12)
    d = r.random(n) < dry
    c[d] = tones(r, int(d.sum()), ['#c0ae76', '#b09c62'], 0.1)
    S.leaves(P, D, N, L, r.uniform(*wid, n), LEAF, c * 0.92, fold=0.5, curl=r.uniform(0.05, 0.6, n), seg=7, shape=lambda t: np.clip((1.02 - t) * 2.0, 0, 1) ** 0.7, cols2=np.where(r.random((n, 1)) < 0.35, L_('#aead66'), c * 1.15), tp=3.0)
    for _k in range(seeds):
        x0 = w / 2 + r.normal(0, w * .16)
        p = bez([x0, 0, 0], [x0 + r.normal(0, .01), 0, h * .5], [x0 + r.normal(0, w * .10), 0, h * r.uniform(.72, .95)], 8)
        S.tube(p, .0011, M('#a9a56a', .8), 4)
        P, T = at(p, np.linspace(.74, 1, 14))
        S.leaves(P, T + r.normal(0, .45, (14, 3)), np.broadcast_to(FRONT, P.shape), .012, .0036, LEAF, tones(r, 14, ['#c6b57e', '#b3a26a'], .1), seg=2, shape=lambda t: np.sin(np.pi * np.clip(t, .1, .95)))


GREEN = ['#6f8f3e', '#7d9d48', '#5f7d34', '#93a957']


@card('grass_a', 0.44, 0.22, (256, 128))
def _(q):
    tuft(q, 230, .44, .22, GREEN, .10, .40, .95)


@card('grass_b', 0.44, 0.22, (256, 128))
def _(q):
    tuft(q, 190, .44, .22, GREEN, .22, .35, .90, seeds=4)


@card('weeds', 0.44, 0.22, (256, 128))
def _(q):
    r = q.r
    tuft(q, 60, .44, .22, GREEN, .35, .4, .95, seeds=3)
    for k in range(9):                                                     # broad-leaved street weeds
        x = .22 + r.normal(0, .09)
        n = int(r.integers(5, 9))
        a = np.linspace(-1.35, 1.35, n) + r.normal(0, .12, n)
        L = r.uniform(.045, .085, n)
        q.S.leaves(np.stack([np.full(n, x), np.full(n, -.03), np.full(n, .004)], 1), np.stack([np.sin(a), np.full(n, -.2), np.cos(a) * .8 + .25], 1), np.stack([r.normal(0, .3, n), -np.ones(n), np.ones(n) * .5], 1), L, L * .34, LEAF, tones(r, n, ['#6a8a42', '#79984e', '#5a7836'], .1), fold=.25, curl=r.uniform(.1, .6, n), seg=6, shape=ovate)


def bed(q, cols, leaf, n=70, hh=.15):
    """low bedding plants, as in the flower beds of the squares"""
    S, r = q.S, q.r
    m = 150
    P = np.stack([r.uniform(.03, .41, m), r.uniform(-.06, .06, m), r.uniform(.0, hh * .6, m)], 1)
    a = r.uniform(-1.3, 1.3, m)
    L = r.uniform(.026, .045, m)
    ok = (P[:, 0] + np.sin(a) * L > .01) & (P[:, 0] + np.sin(a) * L < .43)
    S.leaves(P[ok], np.stack([np.sin(a), np.full(m, -.35), np.cos(a) * .8 + .3], 1)[ok], np.stack([r.normal(0, .4, m), -np.ones(m), .7 * np.ones(m)], 1)[ok], L[ok], L[ok] * .55, LEAF, tones(r, int(ok.sum()), leaf, .12), fold=.2, curl=.2, seg=4, shape=ovate)
    q.f = Fr((0, 0, 0))
    for _k in range(n):
        f5(q, np.array([r.uniform(.03, .41), -.08 + r.normal(0, .02), r.uniform(hh * .45, hh)]), cols, .015, .015, ax=nz(np.array([r.normal(0, .4), -1., .6 + r.normal(0, .4)])))


@card('bed_a', 0.44, 0.22, (256, 128), STY)
def _(q):
    bed(q, ['#c8322c', '#d64a35', '#b52430', '#e0a0a8'], ['#55773a', '#648746'])


@card('bed_b', 0.44, 0.22, (256, 128), STY)
def _(q):
    bed(q, ['#7a55a8', '#8d6abb', '#ecd24a', '#efeae0'], ['#5b7b40', '#6a8a4c'])


@card('dry_leaves', 1.0, 0.5, (256, 128), STY)
def _(q):
    S, r = q.S, q.r
    n = 64
    P = np.stack([r.uniform(.06, .94, n), r.uniform(-.01, 0, n), r.uniform(.05, .45, n)], 1)
    a = r.uniform(0, 6.28, n)
    L = r.uniform(.035, .075, n)
    D = np.stack([np.cos(a), r.normal(0, .1, n), np.sin(a)], 1)
    ok = (np.abs(P[:, 0] + D[:, 0] * L - .5) < .48) & (np.abs(P[:, 2] + D[:, 2] * L - .25) < .235)
    N = np.stack([r.normal(0, .25, n), -np.ones(n), r.normal(0, .25, n)], 1)
    S.leaves(P[ok], D[ok], N[ok], L[ok], (L * r.uniform(.34, .58, n))[ok], LEAF, tones(r, int(ok.sum()), ['#94683a', '#ad8450', '#7a5433', '#bda463', '#8f8050'], .15), fold=r.uniform(-.3, .5, n)[ok], curl=r.uniform(-.2, .3, n)[ok], seg=5, shape=elliptic)


def bake(name, draft):
    t = time.time()
    c = CARDS[name]
    S = Geo(77 + sum(map(ord, name)) * 13)
    q = Pic(S, S.r, c['w'], c['h'], c.get('lod', 0))
    c['f'](q)
    q.done(c['sty'])
    px = c['px'] if isinstance(c['px'], tuple) else (c['px'], c['px'])
    k = 1 if draft else 2
    r = render(S, c['h'], max(px) * k, 8 if draft else 16, repeat=(0, 0), threads=int(os.environ.get('TH', 2)), tmp=WORK, bounces=3, sx=c['w'], up=0.35, clay=0.55)
    os.makedirs(f'{WORK}/leaf', exist_ok=True)
    np.savez(f'{WORK}/leaf/{name}.npz', a=r['alpha'].astype(np.float16), irr=r['irr'].astype(np.float16), nrm=r['nrm'].astype(np.float16), alb=r['alb'].astype(np.float16))
    print(f'{name:14s} {sum(map(len, S.Q)):7d} faces, cover {float((r["alpha"] > .5).mean()):.2f}, {time.time() - t:5.1f}s', flush=True)


if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('-')]
    todo = [n for n in CARDS if not a or any(n == q or n.startswith(q + '_') for q in a)]
    for q in todo:
        bake(q, '--draft' in sys.argv)
