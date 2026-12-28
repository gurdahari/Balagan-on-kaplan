"""Plants for the leaf cards and for scattered ground cover (run with the bpy python).

  python plants.py [--draft] [names..]     -> $TEX_WORK/leaf/NAME.npz  (alpha, irr, nrm, alb)

Card space: x right, z up, the viewer looks along +y (smaller y = closer).
"""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bkit import Geo, M, lin, render

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
LEAF = M((0.1, 0.1, 0.1), 0.6, 'plain')
BARK = M('#6d6053', 0.9, 'plain')
CARDS = {}


def card(name, w, h, kind, anchor='bottom', **k):
    def deco(f):
        CARDS[name] = dict(name=name, w=w, h=h, kind=kind, anchor=anchor, f=f, **k)
        return f
    return deco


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


class Bag:
    """collects blades and emits them in one go: top side, paler underside, midrib"""

    def __init__(b):
        b.r = []

    def add(b, P, D, N, L, W, col, **k):
        n = len(P)
        f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy()
        b.r.append((np.asarray(P, float), nz(D), np.asarray(N, float), f(L), f(W), np.broadcast_to(np.asarray(col, float), (n, 3)).copy(), {q: f(v) for q, v in k.items()}))

    box = None                                                            # (w, h, lowest z) of the card, set by bake(); plants that stand on the ground may touch it

    @staticmethod
    def fit(P, D, N, L, W, K):
        """largest length factor (1 .. 0.5) that keeps the blade inside the card, and which blades fit at all"""
        w, h, z0 = Bag.box
        m = 0.006 * max(w, h)
        S = np.cross(D, N)
        z = np.zeros(len(P))
        cu, sw = K.get('curl', z), K.get('sweep', z)
        q, ok = np.ones(len(P)), np.zeros(len(P), bool)
        for f in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
            hit = np.zeros(len(P), bool)
            for t in (0.0, 0.3, 0.5, 0.7, 0.85, 1.0):
                c = P + D * (t * f * L)[:, None] - N * (cu * t * t * f * L)[:, None] + S * (sw * t * t * f * L)[:, None]
                e = np.abs(S) * (W * np.sqrt(f) * 0.5 * (0.15 if t in (0.0, 1.0) else 1.0))[:, None]
                hit |= (c[:, 0] - e[:, 0] < m) | (c[:, 0] + e[:, 0] > w - m) | (c[:, 2] - e[:, 2] < z0 + m) | (c[:, 2] + e[:, 2] > h - m)
            new = ~hit & ~ok
            q[new] = f
            ok |= ~hit
        return q, ok

    def emit(b, S, shape=None, seg=5, under=None, rib=None, ribw=0.07, tip=None, tp=2.0, gap=0.0006, mat=None):
        P, D, N, L, W, C = [np.concatenate([q[i] for q in b.r]) for i in range(6)]
        K = {q: np.concatenate([z[6][q] for z in b.r]) for q in b.r[0][6]}
        N = nz(N - (N * D).sum(1, keepdims=True) * D)
        if Bag.box:                                                       # a blade cut by the card border shows as a straight line in the game
            q, ok = Bag.fit(P, D, N, L, W, K)
            P, D, N, L, W, C = P[ok], D[ok], N[ok], (L * q)[ok], (W * np.sqrt(q))[ok], C[ok]
            K = {a: v[ok] for a, v in K.items()}
        t2 = None if tip is None else C * (1 - 0.8) + 0.8 * np.asarray(tip)
        mt = mat or LEAF
        S.leaves(P + N * gap, D, N, L, W, mt, C, seg=seg, shape=shape, cols2=t2, tp=tp, **K)
        if under is not None:
            U = under(C) if callable(under) else np.broadcast_to(np.asarray(under, float), C.shape)
            S.leaves(P - N * gap, D, N, L, W, mt, U, seg=seg, shape=shape, **K)
        if rib is not None:
            R = rib(C) if callable(rib) else np.broadcast_to(np.asarray(rib, float), C.shape)
            K2 = dict(K, fold=K.get('fold', np.zeros(len(P))) * 0 + 0.0)
            S.leaves(P + N * (gap * 2.6), D, N, L * 0.96, W * ribw, mt, R, seg=seg, shape=lambda t: 1 - 0.75 * t, **K2)


def tones(r, n, cols, spread=0.10, w=None):
    """n leaf colours from a palette with brightness / hue scatter"""
    c = L_(*cols)
    a = c[r.choice(len(c), n, p=w)]
    b = c[r.choice(len(c), n, p=w)]
    q = r.random((n, 1)) * 0.5
    c = a * (1 - q) + b * q
    return c * np.exp(r.normal(0, spread, (n, 1))) * np.exp(r.normal(0, spread * 0.35, (n, 3)))


def elliptic(p=0.85, q=0.85):
    return lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** p) ** q


def ovate(t):
    return np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.80


def lance(t):
    return np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** 0.70), 0, 1) ** 0.9


FRONT = np.array([0.0, -1.0, 0.0])
UP = np.array([0.0, 0.0, 1.0])


def inside(p, w, h, m=0.05):
    """mirror points that lie outside the card (minus a margin) back in: no pile-up along a line"""
    p = np.array(p, float)
    for k, s in ((0, w), (2, h)):
        a, b = m * s, (1 - m) * s
        p[..., k] = np.where(p[..., k] < a, 2 * a - p[..., k], p[..., k])
        p[..., k] = np.where(p[..., k] > b, 2 * b - p[..., k], p[..., k])
    return p


def crown(S, r, w, h, ntw, base=(0.5, 0.02), centre=(0.5, 0.50), rad=(0.45, 0.24, 0.43), stem=0.010, col=BARK, droop=0.05, fill=0.30, square=0.55):
    """twigs from a short stem to points on / in an ellipsoid. Returns their polylines"""
    b = np.array([base[0] * w, 0.02, base[1] * h])
    c = np.array([centre[0] * w, 0.0, centre[1] * h])
    R = np.array([rad[0] * w, rad[1] * w, rad[2] * h])
    main = bez(b, b * 0.5 + c * 0.5 + [r.normal(0, 0.03 * w), 0, 0.02], c + [0, 0, 0.15 * h], 10)
    S.tube(main, np.linspace(stem, stem * 0.45, 10), col, 8)
    out = []
    g = np.pi * (3 - np.sqrt(5))
    for k in range(ntw):
        z = 1 - 2 * (k + 0.5) / ntw
        a = k * g + r.normal(0, 0.25)
        d = np.array([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z])
        d = d * (1 + square * (1 / (np.sum(np.abs(d) ** 5) ** 0.2) - 1))       # towards a rounded box
        q = r.uniform(0.55, 0.80) if r.random() < fill else r.uniform(0.84, 1.03)
        tip = c + d * R * q
        s, _ = at(main, [np.clip(0.35 + 0.5 * (z * 0.5 + 0.5) + r.normal(0, 0.08), 0.15, 1.0)])
        s = s[0]
        mid = s * 0.45 + tip * 0.55 + [r.normal(0, 0.02 * w), r.normal(0, 0.02 * w), 0.05 * h + abs(d[0]) * 0.05 * h]
        tip = inside(tip - [0, 0, droop * h * r.uniform(0.2, 1.2) * (1 - 0.6 * z)], w, h, 0.05)
        p = bez(s, mid, tip, 12)
        S.tube(p, np.linspace(stem * 0.36, stem * 0.13, 12), col, 5, caps=False)
        out.append((p, d))
    return out


def alternate(r, p, d, n, t0=0.30, out=0.85, along=0.55, pair=False, light=(0.0, -0.55, 0.75), nj=0.35, dj=0.22):
    """leaf bases, directions and normals along a twig; blades turn towards the light and the viewer"""
    t = np.linspace(t0, 1.0, n)
    if pair:
        t = np.repeat(np.linspace(t0, 1.0, (n + 1) // 2), 2)[:n]
    P, T = at(p, t)
    up = nz(np.array(light) + 0.35 * d)
    side = nz(np.cross(T, up))
    s = np.where(np.arange(n) % 2 == 0, 1.0, -1.0)[:, None]
    tipf = np.linspace(0, 1, n)[:, None] ** 3
    D = nz(T * (along + 0.6 * tipf) + side * s * out * (1 - 0.6 * tipf) + r.normal(0, dj, (n, 3)))
    N = nz(up + r.normal(0, nj, (n, 3)) + 0.25 * d)
    return P, D, N


# =================================================================== broadleaf clusters
def ficus(S, r, seed, new=0.16):
    b = Bag()
    for p, d in crown(S, r, 0.9, 0.9, 104, stem=0.012, rad=(0.435, 0.25, 0.415), centre=(0.5, 0.50), fill=0.45):
        n = int(r.integers(11, 16))
        P, D, N = alternate(r, p, d, n)
        L = r.uniform(0.060, 0.092, n)
        c = tones(r, n, ['#3f5b2c', '#476430', '#36502a', '#54713a'], 0.13)
        c[-3:] = np.where(r.random((3, 1)) < 0.42, tones(r, 3, ['#6b8740', '#768f45', '#5f7c38'], 0.10), c[-3:])
        b.add(P, D, N, L, L * r.uniform(0.42, 0.52, n), c, fold=r.uniform(0.12, 0.42, n), curl=r.uniform(0.02, 0.32, n))
    b.emit(S, elliptic(0.86, 0.80), 6, under=lambda c: c * 1.25 + np.array([0.030, 0.040, 0.012]), rib=lambda c: c * 1.5 + np.array([0.035, 0.045, 0.012]), ribw=0.075)


@card('ficus_a', 0.9, 0.9, 'tree')
def _(S, r):
    ficus(S, r, 1)


@card('ficus_b', 0.9, 0.9, 'tree')
def _(S, r):
    ficus(S, r, 2)


@card('ficus_c', 0.9, 0.9, 'tree')
def _(S, r):
    ficus(S, r, 3)


@card('hibiscus', 0.8, 0.8, 'shrub')
def _(S, r):
    b = Bag()
    tips = []
    for p, d in crown(S, r, 0.8, 0.8, 74, stem=0.011, rad=(0.42, 0.25, 0.41), centre=(0.5, 0.49), fill=0.42):
        n = int(r.integers(8, 12))
        P, D, N = alternate(r, p, d, n, out=0.95, along=0.45)
        L = r.uniform(0.060, 0.095, n)
        c = tones(r, n, ['#3a5f2b', '#446b31', '#2f5026', '#5a8039'], 0.12)
        b.add(P, D, N, L, L * r.uniform(0.62, 0.74, n), c, fold=r.uniform(0.10, 0.35, n), curl=r.uniform(0.05, 0.40, n))
        if d[1] < 0.1:
            tips.append((p[-1], d))
    b.emit(S, ovate, 6, under=lambda c: c * 1.2 + np.array([0.030, 0.045, 0.012]), rib=lambda c: c * 1.45 + np.array([0.030, 0.045, 0.010]), ribw=0.06)
    f = Bag()
    chosen, taken = [], []
    for k in r.permutation(len(tips)):
        p, d = tips[k]
        if all(np.hypot(*(p - q)[[0, 2]]) > 0.20 for q in taken) and 0.14 < p[0] < 0.66 and 0.16 < p[2] < 0.68:
            taken.append(p)
            chosen.append((p, d))
        if len(chosen) == 6:
            break
    for p, d in chosen:
        ax = nz(np.array([d[0] * 0.5, -1.0, 0.25 + 0.3 * d[2]]) + r.normal(0, 0.15, 3))
        u = nz(np.cross(ax, UP))
        v = np.cross(ax, u)
        c0 = p + ax * 0.05 + np.array([0, -0.03, 0])
        a = np.arange(5) * 2 * np.pi / 5 + r.uniform(0, 6)
        R = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]
        f.add(c0 + R * 0.004, R + ax * 0.55, ax - R * 0.35, r.uniform(0.050, 0.058), 0.052, tones(r, 5, ['#c3261f', '#d23a26', '#b51d22'], 0.06), fold=0.10, curl=0.32)
        S.tube(bez(c0, c0 + ax * 0.03, c0 + ax * 0.062 + [0, 0, 0.010], 6), 0.0024, M('#d8655a', 0.5), 6)
        tip = c0 + ax * 0.062 + [0, 0, 0.010]
        for _k in range(14):
            S.dome(*(tip + r.normal(0, 0.005, 3) - ax * r.uniform(0, 0.02))[[0, 2, 1]], 0.0021, 0.0021, M('#e8c23c', 0.6), 6, 3)
    f.emit(S, lambda t: np.clip(t * 1.7, 0, 1) ** 0.7 * np.clip((1.06 - t) * 5, 0, 1) ** 0.45, 6, rib=lambda c: c * 0.7, ribw=0.05)


@card('bougainvillea', 0.9, 0.9, 'shrub')
def _(S, r):
    b, f = Bag(), Bag()
    for p, d in crown(S, r, 0.9, 0.9, 98, stem=0.010, rad=(0.435, 0.24, 0.42), centre=(0.5, 0.50), droop=0.06, fill=0.42):
        n = int(r.integers(9, 13))
        P, D, N = alternate(r, p, d, n)
        L = r.uniform(0.032, 0.055, n)
        b.add(P, D, N, L, L * r.uniform(0.55, 0.66, n), tones(r, n, ['#4b6e33', '#5b7f3b', '#3d5d2c'], 0.12), fold=r.uniform(0.1, 0.4, n), curl=r.uniform(0.0, 0.3, n))
        if r.random() < 0.86:
            m = int(r.integers(6, 12))
            P, T = at(p, r.uniform(0.55, 1.0, m))
            P = inside(P + r.normal(0, 0.022, (m, 3)) + d * 0.014, 0.9, 0.9, 0.055)
            hue = r.random()
            for q in P:
                ax = nz(d * 0.7 + np.array([0, -0.75, 0.30]) + r.normal(0, 0.45, 3))
                u = nz(np.cross(ax, UP + 0.01))
                v = np.cross(ax, u)
                a = np.arange(3) * 2 * np.pi / 3 + r.uniform(0, 6)
                R = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]
                c = tones(r, 1, ['#c22a78', '#cf3a86', '#b01f6c'] if hue < 0.7 else ['#d4559a', '#cf3a86'], 0.10)
                f.add(q + R * 0.002, R * 0.75 + ax * 0.75, ax - R * 0.6, r.uniform(0.030, 0.042), r.uniform(0.024, 0.030), np.repeat(c, 3, 0) * r.uniform(0.92, 1.08, (3, 1)), fold=0.25, curl=r.uniform(-0.10, 0.25))
                if r.random() < 0.35:
                    S.dome(q[0] + ax[0] * 0.016, q[2] + ax[2] * 0.016, q[1] + ax[1] * 0.016, 0.0032, 0.003, M('#efe7c4', 0.6), 7, 3)
    b.emit(S, ovate, 5, under=lambda c: c * 1.2 + 0.02, rib=lambda c: c * 1.4 + 0.02, ribw=0.08)
    f.emit(S, ovate, 5, under=lambda c: c * 0.92, rib=lambda c: c * 0.72, ribw=0.07)


@card('olive', 0.9, 0.9, 'tree')
def _(S, r):
    b = Bag()
    for p, d in crown(S, r, 0.9, 0.9, 150, stem=0.010, rad=(0.44, 0.24, 0.43), centre=(0.5, 0.50), droop=0.03, col=M('#8b8474', 0.9), fill=0.48):
        n = int(r.integers(16, 24))
        P, D, N = alternate(r, p, d, n, t0=0.22, out=0.62, along=0.85, pair=True, nj=0.6, dj=0.18)
        L = r.uniform(0.042, 0.066, n)
        b.add(P, D, N, L, L * r.uniform(0.19, 0.25, n), tones(r, n, ['#5e6c48', '#6b7a53', '#535f40', '#7c8a62'], 0.12), fold=r.uniform(0.15, 0.5, n), curl=r.uniform(-0.05, 0.22, n), twist=r.normal(0, 0.5, n))
    b.emit(S, lance, 5, under=lambda c: c * 0.35 + np.array([0.24, 0.265, 0.205]), rib=lambda c: c * 1.5 + 0.03, ribw=0.12)
    for _k in range(26):
        x, z, y = r.uniform(0.2, 0.7), r.uniform(0.2, 0.75), r.uniform(-0.18, -0.02)
        S.tube([(x, y, z), (x + r.normal(0, 0.003), y, z - 0.008), (x + r.normal(0, 0.004), y, z - 0.017)], [0.0035, 0.0055, 0.003], M(['#39412b', '#4d5a33', '#2c2630'][int(r.integers(3))], 0.4), 8)


def eucalypt(S, r, w, h, n):
    b = Bag()
    twc = M('#8d6a55', 0.8)
    for k in range(n):
        x0 = w * (0.5 + r.normal(0, 0.11))
        y0 = r.uniform(-0.05, 0.10)
        xe = w * np.clip(0.5 + (k + 0.5 - n / 2) / n * 0.86 + r.normal(0, 0.05), 0.10, 0.90)
        ze = h * r.uniform(0.20, 0.52)
        p = bez([x0, y0, h * 0.995], [x0 * 0.35 + xe * 0.65, y0 - 0.06, h * r.uniform(0.86, 1.02)], [xe, y0 + r.normal(0, 0.06), ze], 16)
        p[:, 2] = np.minimum(p[:, 2], h * 0.995)
        S.tube(p, np.linspace(0.0055, 0.0014, 16), twc, 6)
        subs = [p]
        for _k in range(int(r.integers(3, 6))):
            q, T = at(p, [r.uniform(0.18, 0.8)])
            e = q[0] + np.array([r.normal(0, 0.09), r.normal(0, 0.05), -r.uniform(0.12, 0.26)])
            e[2] = max(e[2], 0.20 * h)
            e[0] = np.clip(e[0], 0.08 * w, 0.92 * w)
            sp = bez(q[0], (q[0] + e) / 2 + [r.normal(0, 0.03), 0, 0.03], e, 9)
            S.tube(sp, np.linspace(0.0024, 0.0010, 9), twc, 5)
            subs.append(sp)
        for sp in subs:
            ln = np.linalg.norm(np.diff(sp, axis=0), axis=1).sum()
            m = max(4, int(ln / 0.028))
            P, T = at(sp, np.linspace(0.16, 1.0, m))
            s = np.where(np.arange(m) % 2 == 0, 1, -1)
            D = nz(np.stack([s * r.uniform(0.10, 0.75, m), r.normal(0, 0.25, m), -r.uniform(0.65, 1.25, m)], 1) + 0.3 * T)
            N = nz(np.stack([r.normal(0, 0.8, m), -np.abs(r.normal(0.75, 0.35, m)), r.normal(0.15, 0.3, m)], 1))
            L = np.minimum(r.uniform(0.10, 0.185, m), np.maximum(P[:, 2] - 0.02, 0.05) / np.maximum(-D[:, 2], 0.3))
            c = tones(r, m, ['#6a7d5c', '#778a68', '#5b6e4e', '#86957a'], 0.10)
            old = r.random(m) < 0.05
            c[old] = tones(r, int(old.sum()), ['#a08a4a', '#9a6a45'], 0.1) if old.any() else c[old]
            b.add(P, D, N, L, r.uniform(0.018, 0.028, m), c, fold=r.uniform(0.05, 0.3, m), curl=r.uniform(-0.12, 0.18, m), sweep=s * r.uniform(0.05, 0.32, m), twist=r.normal(0, 0.45, m))
    b.emit(S, lambda t: np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.95, 8, under=lambda c: c * 1.05 + 0.010, rib=lambda c: c * 1.35 + 0.035, ribw=0.10)


@card('eucalyptus_a', 0.9, 0.9, 'tree', 'top')
def _(S, r):
    eucalypt(S, r, 0.9, 0.9, 13)


@card('eucalyptus_b', 0.9, 0.9, 'tree', 'top')
def _(S, r):
    eucalypt(S, r, 0.9, 0.9, 11)


# =================================================================== flame tree (bipinnate)
def frond(b, S, r, p, up, lp, cols, tw, step=0.021):
    """one bipinnate leaf along the polyline p"""
    ln = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    n = max(6, int(ln * 0.84 / step))
    t = np.linspace(0.16, 0.99, n)
    P, T = at(p, t)
    side = nz(np.cross(T, up))
    nn = np.cross(side, T)
    prof = lp * np.sin(np.pi * (0.16 + 0.74 * (t - 0.16) / 0.83)) ** 0.7
    c0 = tones(r, 1, cols, 0.08)[0]
    for s in (-1, 1):
        for i in range(n):
            L = prof[i] * r.uniform(0.9, 1.08)
            D = nz(T[i] * (0.42 + 0.5 * t[i] ** 3) + side[i] * s * 0.9 - UP * 0.10 + r.normal(0, 0.05, 3))
            q = bez(P[i], P[i] + D * L * 0.5 + nn[i] * L * 0.05, P[i] + D * L - nn[i] * L * 0.16 - UP * L * 0.05, 6)
            S.leaves(P[i][None], (q[-1] - q[0])[None], nn[i][None], [L], [0.0022], LEAF, [lin('#8c9a55')], fold=0, curl=0.10, seg=3, shape=lambda x: 1 - 0.6 * x)
            m = max(6, int(L / 0.0068))
            tt = np.linspace(0.05, 0.98, m)
            A, B = at(q, np.repeat(tt, 2))
            z = np.tile([-1.0, 1.0], m)[:, None]
            w = np.cross(B, np.broadcast_to(nn[i], B.shape))
            LD = nz(B * 0.42 + w * z * 0.95 + r.normal(0, 0.07, B.shape))
            ll = 0.0155 * np.sin(np.pi * (0.12 + 0.80 * np.repeat(tt, 2))) ** 0.45
            b.add(A, LD, np.broadcast_to(nn[i], B.shape) + r.normal(0, 0.16, B.shape), ll, ll * 0.42, c0 * np.exp(r.normal(0, 0.08, (len(A), 1))), fold=0.12, curl=0.05)
    S.tube(p, np.linspace(0.0030, 0.0011, len(p)), tw, 6)


def flame(S, r, flowers):
    b, f = Bag(), Bag()
    bk = M('#85796a', 0.9)
    tw = M('#9aa062', 0.7)
    # a leafy cluster that fills its card (tree crowns are built from many of these), only a short stub of branch below
    fork = np.array([0.50, 0.04, 0.09])
    S.tube(bez([0.5, 0.04, 0.0], [0.49, 0.04, 0.05], fork, 5), np.linspace(0.010, 0.009, 5), bk, 8)
    ends = [np.array(q) + r.normal(0, 0.015, 3) for q in ((0.20, 0.02, 0.33), (0.36, 0.10, 0.60), (0.62, 0.00, 0.62), (0.81, 0.06, 0.36), (0.51, -0.10, 0.36))]
    for e in ends:
        q = bez(fork, fork * 0.45 + e * 0.55 + [0, 0, -0.03], e, 8)
        S.tube(q, np.linspace(0.0075, 0.0050, 8), bk, 7)
        g = r.uniform(0, 6.28)
        n = 9
        for k in range(n):
            a = g + k * 2.4 + r.normal(0, 0.2)
            el = r.uniform(-0.75, 0.80) if k < n - 2 else r.uniform(0.9, 1.25)
            L = r.uniform(0.25, 0.36)
            d = np.array([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el) * 0.75, np.sin(el)])
            tip = e + d * L
            tip[0], tip[2] = np.clip(tip[0], 0.075, 0.925), np.clip(tip[2], 0.075, 0.935)
            s0 = q[-1] - (q[-1] - q[-3]) * r.uniform(0, 1.0)
            p = bez(s0, (s0 + tip) / 2 + np.array([0, 0, 0.055 + 0.05 * np.cos(el)]), tip - [0, 0, 0.045 * np.cos(el)], 12)
            frond(b, S, r, p, nz(np.array([d[0] * -0.25, -0.62, 0.85]) + r.normal(0, 0.16, 3)), r.uniform(0.068, 0.088), ['#6d8c3a', '#789741', '#5f7e34'], tw, 0.0175)
    b.emit(S, elliptic(1.0, 0.6), 2, under=lambda c: c * 1.12 + 0.012)
    if flowers:
        pts = []
        for cx, cz, m in [(e[0], e[2] + 0.10, int(r.integers(9, 15))) for e in ends]:
            for _k in range(m):
                pts.append(np.array([cx + r.normal(0, 0.050), -0.26 + r.normal(0, 0.03), cz + r.normal(0, 0.038)]))
        for q in pts:
            ax = nz(np.array([(q[0] - 0.5) * 0.9, -0.85, 0.45]) + r.normal(0, 0.30, 3))
            u = nz(np.cross(ax, UP))
            v = np.cross(ax, u)
            a = np.arange(5) * 2 * np.pi / 5 + r.uniform(0, 6)
            R = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]
            cc = tones(r, 5, ['#d23a1e', '#dc4a22', '#c42a1c'], 0.07)
            if r.random() < 0.7:
                cc[0] = lin('#eec9a0')
            f.add(q + R * 0.004, R * 0.95 + ax * 0.40, ax - R * 0.3, r.uniform(0.032, 0.044, 5), r.uniform(0.022, 0.030, 5), cc, fold=0.10, curl=r.uniform(0.0, 0.3, 5))
            for _k in range(4):
                e = q + ax * 0.034 + r.normal(0, 0.008, 3)
                S.tube([q, (q + e) / 2 + r.normal(0, 0.002, 3), e], 0.0008, M('#b52a1c', 0.6), 4)
        f.emit(S, lambda t: np.clip(t * 1.25, 0, 1) ** 1.6 * np.clip((1.05 - t) * 4.5, 0, 1) ** 0.5, 5, under=lambda c: c * 0.9)


@card('flame_a', 1.0, 1.0, 'tree')
def _(S, r):
    flame(S, r, False)


@card('flame_b', 1.0, 1.0, 'tree')
def _(S, r):
    flame(S, r, True)


# =================================================================== cypress
@card('cypress', 0.8, 0.8, 'conifer')
def _(S, r):
    b = Bag()
    lead = bez([0.40, 0.03, 0.0], [0.39, 0.03, 0.35], [0.405, 0.03, 0.70], 14)
    S.tube(lead, np.linspace(0.010, 0.002, 14), M('#6a5240', 0.9), 8)
    n = 96
    for k in range(n):
        q = (k + 0.5) / n
        z = 0.015 + 0.66 * q
        g = k * 2.39996
        x = 0.40 + 0.02 * np.cos(g)
        y = 0.03 + 0.05 * np.sin(g)
        lean = np.interp(q, [0, 0.5, 1.0], [0.98, 0.66, 0.16]) * r.uniform(0.75, 1.1)
        L = np.interp(q, [0, 0.35, 0.8, 1.0], [0.33, 0.33, 0.20, 0.10]) * r.uniform(0.85, 1.08)
        d = nz(np.array([np.cos(g) * np.sin(lean), np.sin(g) * np.sin(lean) * 0.75 - 0.10, np.cos(lean) + 0.12]))
        p0 = np.array([x, y, z])
        nrm = nz(np.array([r.normal(0, 0.5), -1.0, r.normal(0, 0.3)]))
        sd = nz(np.cross(d, nrm))
        base = tones(r, 1, ['#3a5430', '#435f35', '#33492b', '#4c6a3a'], 0.10)[0]
        m = max(8, int(L / 0.0145))
        t = np.linspace(0.05, 0.98, m)
        P1 = p0 + d * (t * L)[:, None]
        s = np.where(np.arange(m) % 2 == 0, 1.0, -1.0)[:, None]
        D1 = nz(d * 0.80 + sd * s * 0.62 + r.normal(0, 0.08, (m, 3)))
        L1 = L * 0.30 * (1 - t) ** 0.6 + 0.020
        b.add(p0[None], d[None], nrm[None], [L], [0.0045], base[None] * 0.9, fold=0.8, curl=0.05)
        b.add(P1, D1, np.broadcast_to(nrm, D1.shape), L1, 0.0042, base * np.exp(r.normal(0, 0.05, (m, 1))), fold=0.8, curl=0.08)
        for i in range(m):
            q = max(3, int(L1[i] / 0.0085))
            tt = np.linspace(0.14, 0.95, q)
            P2 = P1[i] + D1[i] * (tt * L1[i])[:, None]
            s2 = np.where(np.arange(q) % 2 == 0, 1.0, -1.0)[:, None]
            sd2 = nz(np.cross(D1[i], nrm))
            D2 = nz(D1[i] * 0.80 + sd2 * s2 * 0.60 + r.normal(0, 0.10, (q, 3)))
            L2 = 0.40 * L1[i] * (1 - tt) ** 0.5 + 0.010
            b.add(P2, D2, np.broadcast_to(nrm, D2.shape) + r.normal(0, 0.2, D2.shape), L2, 0.0040, base * np.exp(r.normal(0.10, 0.10, (q, 1))) + np.array([0.012, 0.016, 0.002]) * tt[:, None], fold=0.8, curl=0.05)
    b.emit(S, lambda t: np.clip((1.04 - t) * 6, 0, 1) ** 0.5 * (0.85 + 0.15 * np.cos(t * 40)), 3, tip=lin('#6d8a45'), tp=3.0)


# =================================================================== palms
@card('palm_fan', 1.3, 1.3, 'palm')
def _(S, r):
    hub = np.array([0.65, 0.0, 0.55])
    n = 54
    a = np.linspace(-2.28, 2.28, n) + r.normal(0, 0.008, n)
    R = 0.60 * (0.90 + 0.10 * np.cos(a * 0.8)) * r.uniform(0.95, 1.05, n)
    d = np.stack([np.sin(a), np.zeros(n) - 0.10, np.cos(a)], 1)
    dl = 2 * 2.28 / n
    split = 0.44
    shape = lambda t: np.where(t < split, t / split, np.clip(1 - (t - split) / (1.02 - split), 0, 1) ** 0.85)
    wid = 2 * R * split * np.tan(dl / 2) * 1.06
    N = np.stack([r.normal(0, 0.10, n), -np.ones(n), r.normal(0.1, 0.08, n)], 1)
    c = tones(r, n, ['#74874a', '#7f9350', '#697c43'], 0.05)
    P = np.broadcast_to(hub, d.shape) + d * 0.004
    P = P - np.array([0, 1, 0]) * (0.004 * (np.arange(n) % 2))[:, None]
    S.leaves(P, d, N, R, wid, LEAF, c, fold=0.55, curl=r.uniform(0.08, 0.30, n) * (0.55 + 0.45 * np.abs(a) / 2.2), seg=18, shape=shape, cols2=tones(r, n, ['#b3a45e', '#a4a058', '#c0ab6a'], 0.06), tp=4.0)
    S.leaves(P - np.array([0, 0.0016, 0]), d, N, R * 0.94, wid * 0.10, LEAF, c * 1.35 + 0.04, fold=0.0, curl=r.uniform(0.08, 0.16, n), seg=8, shape=lambda t: 1 - 0.6 * t)
    # hanging fibres from the splits
    k = 70
    i = r.integers(0, n - 1, k)
    am = (a[i] + a[i + 1]) / 2
    q = hub + np.stack([np.sin(am), np.zeros(k) - 0.10, np.cos(am)], 1) * (R[i] * r.uniform(split, 0.75, k))[:, None]
    S.leaves(q, np.stack([np.sin(am) * 0.6 + r.normal(0, 0.4, k), np.full(k, -0.2), np.cos(am) * 0.5 - 0.7], 1), np.stack([r.normal(0, 1, k), -np.ones(k), r.normal(0, 1, k)], 1), r.uniform(0.05, 0.13, k), 0.0024, LEAF, tones(r, k, ['#cdbd8a', '#b8a670'], 0.08), fold=0, curl=r.uniform(-0.4, 0.5, k), seg=5, shape=lambda t: 1 - 0.7 * t)
    pet = bez([0.65, 0.02, 0.0], [0.64, 0.02, 0.28], hub + [0, 0.004, 0.015], 10)
    S.tube(pet, np.linspace(0.017, 0.011, 10), M('#8c9553', 0.5), 10)
    for k in range(18):
        q, _t = at(pet, [k / 18])
        s = 1 if k % 2 else -1
        S.leaves(q + [[s * 0.012, 0, 0]], [[s * 1.0, 0, -0.45]], [[0, -1, 0]], [0.016], [0.007], LEAF, [lin('#7a5a34')], seg=2, fold=0, curl=0, shape=lambda t: 1 - t)
    S.leaves([hub + [0, -0.008, -0.01]], [[0, -0.1, 1]], [[0, -1, 0]], [0.06], [0.05], LEAF, [lin('#9aa05c')], seg=5, fold=0.3, curl=0, shape=lambda t: 1 - t)


@card('palm_date', 3.2, 0.8, 'palm', 'left')
def _(S, r):
    # straight midrib on the centre line: the game folds the card there and bends the geometry itself
    p = bez([0.0, 0.0, 0.40], [1.5, -0.02, 0.402], [3.02, 0.02, 0.40], 40)
    S.tube(p, np.linspace(0.024, 0.0035, 40), M('#9a9a62', 0.6), 9)
    n = 96
    for s in (-1, 1):
        t = np.linspace(0.13, 0.995, n) + r.normal(0, 0.003, n)
        t = np.clip(t, 0.12, 1)
        P, T = at(p, t)
        side = np.stack([-T[:, 2], np.zeros(n), T[:, 0]], 1) * s
        ang = np.interp(t, [0.12, 0.5, 0.9, 1.0], [1.15, 0.88, 0.58, 0.20]) + r.normal(0, 0.07, n)
        L = 0.44 * np.sin(np.pi * (0.10 + 0.76 * t ** 0.9)) ** 0.70 * r.uniform(0.90, 1.05, n)
        rank = r.choice([-1, 0, 1], n)
        D = T * np.cos(ang)[:, None] + side * np.sin(ang)[:, None] + FRONT * (0.10 + 0.32 * rank)[:, None]
        lim = np.where(D[:, 2] > 0, (0.785 - P[:, 2]) / np.maximum(D[:, 2], 1e-3), (P[:, 2] - 0.015) / np.maximum(-D[:, 2], 1e-3))
        L = np.minimum(L, lim * 1.02)
        N = nz(FRONT + side * 0.35 * s + UP * 0.4 + r.normal(0, 0.12, (n, 3)))
        c = tones(r, n, ['#72835a', '#7f9066', '#667750'], 0.06)
        tip = np.where(r.random((n, 1)) < 0.35, L_('#a89a62'), c * 1.05)
        S.leaves(P + T * r.normal(0, 0.006, (n, 1)), D, N, L, r.uniform(0.021, 0.030, n), LEAF, c, fold=0.75, curl=r.uniform(0.0, 0.16, n), seg=8, shape=lambda t: np.clip(t * 9, 0.35, 1) * np.clip((1.01 - t) * 1.9, 0, 1) ** 0.75, cols2=tip, tp=5.0, sweep=-s * r.uniform(0.0, 0.10, n))
    k = 14
    t = np.linspace(0.02, 0.125, k)
    P, T = at(p, t)
    s = np.where(np.arange(k) % 2 == 0, 1.0, -1.0)
    S.leaves(P, T * 0.8 + np.stack([np.zeros(k), np.zeros(k) - 0.2, s], 1), np.broadcast_to(FRONT, P.shape), np.linspace(0.05, 0.11, k), 0.008, LEAF, tones(r, k, ['#a7a26a'], 0.05), fold=0.4, curl=0, seg=3, shape=lambda t: 1 - t)


# =================================================================== ground cover and small plants
@card('grass_tuft', 0.7, 0.35, 'ground')
def _(S, r):
    n = 330
    x = r.normal(0, 0.36, n)
    x = np.clip(x, -1.05, 1.05)
    P = np.stack([0.35 + 0.20 * x, r.uniform(-0.05, 0.05, n), np.full(n, -0.004)], 1)
    a = x * 0.62 + r.normal(0, 0.30, n)
    L = r.uniform(0.12, 0.33, n) * (1 - 0.30 * np.abs(x)) * np.where(r.random(n) < 0.6, 0.72, 1.0)
    D = np.stack([np.sin(a), r.normal(0, 0.25, n), np.cos(a)], 1)
    N = np.stack([-np.sign(a) * 0.55 * np.cos(a) + r.normal(0, 0.3, n), -0.8 * np.ones(n), 0.45 * np.ones(n)], 1)
    c = tones(r, n, ['#5f7f34', '#6d8d3b', '#4f6d2d', '#87994c'], 0.12)
    dry = r.random(n) < 0.14
    c[dry] = tones(r, int(dry.sum()), ['#b7a469', '#a8935a'], 0.1)
    S.leaves(P, D, N, L, r.uniform(0.0036, 0.0062, n), LEAF, c * 0.85, fold=0.5, curl=r.uniform(0.05, 0.65, n), seg=8, shape=lambda t: np.clip((1.02 - t) * 2.0, 0, 1) ** 0.7, cols2=np.where(r.random((n, 1)) < 0.4, L_('#a9a85c'), c * 1.2), tp=3.0)


@card('reeds', 1.0, 2.0, 'water')
def _(S, r):
    b = Bag()
    for k in range(17):
        x0 = 0.5 + np.clip(r.normal(0, 0.13), -0.24, 0.24)
        H = r.uniform(1.25, 1.88)
        lean = (x0 - 0.5) * 0.8 + r.normal(0, 0.05)
        y = r.uniform(-0.12, 0.12)
        p = bez([x0, y, 0], [x0 + lean * 0.3, y, H * 0.55], [np.clip(x0 + lean, 0.1, 0.9), y + r.normal(0, 0.04), H], 18)
        S.tube(p, np.linspace(0.0075, 0.0028, 18), M(['#8f9a55', '#a09a5c', '#7f8b4a'][k % 3], 0.5), 8)
        m = int(r.integers(9, 13))
        t = np.linspace(0.10, 0.93, m) + r.normal(0, 0.01, m)
        P, T = at(p, t)
        s = np.where((np.arange(m) + k) % 2 == 0, 1.0, -1.0)
        D = nz(T * 0.95 + np.stack([s * r.uniform(0.35, 0.65, m), r.normal(-0.1, 0.25, m), np.zeros(m)], 1))
        L = r.uniform(0.26, 0.46, m) * (0.75 + 0.35 * np.sin(np.pi * t))
        room = np.where(D[:, 0] > 0, 0.965 - P[:, 0], P[:, 0] - 0.035) / np.maximum(np.abs(D[:, 0]), 0.1) * 0.86
        L = np.minimum(L, np.maximum(room, 0.10))
        N = np.stack([-s * 0.75, -0.55 * np.ones(m), 0.55 * np.ones(m)], 1) + r.normal(0, 0.12, (m, 3))
        c = tones(r, m, ['#6f8a45', '#7d964e', '#5f783b'], 0.09)
        low = t < 0.28
        c[low] = tones(r, int(low.sum()), ['#b8a76e', '#a39256'], 0.08) if low.any() else c[low]
        b.add(P, D, N, L, r.uniform(0.020, 0.032, m), c, fold=0.35, curl=r.uniform(0.35, 0.85, m), twist=r.normal(0, 0.3, m))
        if k % 2 == 0:
            q, T = at(p, np.linspace(0.90, 1.0, 60))
            aa = r.uniform(0, 6.28, 60)
            dd = T * 1.0 + np.stack([np.cos(aa) * 0.45, np.sin(aa) * 0.45, np.zeros(60)], 1)
            LL = np.minimum(np.linspace(0.11, 0.05, 60), (1.985 - q[:, 2]) / 1.0)
            S.leaves(q, dd, np.stack([r.normal(0, 1, 60), -np.ones(60), r.normal(0, 1, 60)], 1), LL, 0.0055, LEAF, tones(r, 60, ['#b7a483', '#a48f73', '#c9b999'], 0.08), fold=0.3, curl=r.uniform(0.0, 0.5, 60), seg=4, shape=lambda t: 0.4 + 0.6 * np.sin(np.pi * t))
    b.emit(S, lambda t: np.clip(t * 6, 0.45, 1) * np.clip((1.01 - t) * 1.5, 0, 1) ** 0.8, 9, under=lambda c: c * 1.1 + 0.012, rib=lambda c: c * 1.3 + 0.03, ribw=0.10)


@card('potted_ficus', 0.8, 1.6, 'potted')
def _(S, r):
    b = Bag()
    for k in range(6):
        x0 = 0.40 + r.normal(0, 0.035)
        H = [1.50, 1.30, 1.38, 1.05, 1.12, 0.80][k]
        ex = [0.42, 0.16, 0.64, 0.10, 0.70, 0.40][k]
        y = [-0.02, -0.06, -0.04, -0.12, -0.12, -0.18][k]
        p = bez([x0, 0.0, 0.0], [x0 * 0.7 + ex * 0.3, y * 0.5, H * 0.55], [ex, y, H], 16)
        S.tube(p, np.linspace(0.010, 0.0045, 16), M('#6e5a48', 0.7), 8)
        m = int(H / 0.050)
        t = np.linspace(0.16, 0.99, m)
        P, T = at(p, t)
        a = np.arange(m) * 2.4 + r.uniform(0, 6)
        O = np.stack([np.cos(a), np.sin(a) * 0.8 - 0.25, np.zeros(m)], 1)
        up = np.interp(t, [0, 0.8, 1.0], [0.25, 0.55, 1.6])[:, None]
        D = nz(O + UP * up + r.normal(0, 0.10, (m, 3)))
        L = r.uniform(0.165, 0.225, m) * np.interp(t, [0.1, 0.4, 0.9, 1.0], [0.85, 1.0, 0.95, 0.55])
        room = np.where(D[:, 0] > 0, 0.785 - P[:, 0] - 0.03, P[:, 0] - 0.045) / np.maximum(np.abs(D[:, 0]), 0.05)
        L = np.minimum(L, np.maximum(room, 0.05))
        L = np.minimum(L, (1.56 - P[:, 2]) / np.maximum(D[:, 2], 0.05))
        N = nz(UP * 1.0 + FRONT * 0.55 + 0.3 * O * -1 + r.normal(0, 0.12, (m, 3)))
        c = tones(r, m, ['#2f4a2a', '#38562f', '#294226', '#446637'], 0.10)
        S.leaves(P, D, N, np.full(m, 0.035), 0.006, LEAF, tones(r, m, ['#8a9a5a'], 0.05), seg=2, fold=0, curl=0, shape=lambda t: 1 + 0 * t)
        b.add(P + D * 0.030, D, N, L, L * r.uniform(0.46, 0.54, m), c, fold=r.uniform(0.14, 0.34, m), curl=r.uniform(0.05, 0.42, m))
    b.emit(S, elliptic(0.90, 0.70), 9, under=lambda c: c * 1.25 + np.array([0.035, 0.045, 0.018]), rib=lambda c: c * 1.6 + np.array([0.07, 0.085, 0.030]), ribw=0.055)


@card('strelitzia', 0.9, 1.8, 'plant')
def _(S, r):
    b = Bag()
    blades = [(-0.33, 1.05, -0.02), (-0.24, 1.42, 0.04), (-0.12, 1.66, 0.05), (0.02, 1.74, 0.02), (0.15, 1.62, 0.05), (0.26, 1.38, 0.03), (0.34, 1.00, -0.02), (-0.20, 1.12, -0.12), (0.20, 1.10, -0.12), (0.00, 1.30, -0.12), (-0.33, 0.70, -0.10), (0.33, 0.68, -0.10), (0.08, 0.84, -0.18), (-0.10, 0.80, -0.18)]
    for k, (dx, zt, y) in enumerate(blades):
        x0 = 0.45 + dx * 0.16 + r.normal(0, 0.012)
        tip = np.array([0.45 + dx, y, zt])
        bl = 0.40 + 0.05 * r.random()
        p = bez([x0, y * 0.3, 0.0], [x0 + dx * 0.15, y * 0.7, zt * 0.62], tip, 16)
        P, T = at(p, [1.0 - bl / max(np.linalg.norm(np.diff(p, axis=0), axis=1).sum(), 0.5)])
        S.tube(p[:14], np.linspace(0.011, 0.0055, 14), M('#76884a', 0.5), 8)
        d = nz(T[0] + np.array([dx * 0.8, -0.05, -0.05]))
        N = nz(FRONT * 0.95 + UP * 0.35 + np.array([-dx * 0.9, 0, 0]) + r.normal(0, 0.12, 3))
        c = tones(r, 1, ['#4c6a3c', '#587745', '#5f7f4a'], 0.07)
        b.add(P, d[None], N[None], bl, r.uniform(0.145, 0.175), c, fold=0.42, curl=r.uniform(0.05, 0.28), sweep=dx * 0.25)
    b.emit(S, ovate, 16, under=lambda c: c * 1.15 + 0.02, rib=lambda c: c * 1.5 + np.array([0.09, 0.10, 0.045]), ribw=0.055)
    for (x, z, s) in ((0.30, 1.16, -1), (0.60, 1.30, 1), (0.47, 0.98, 1)):
        base = np.array([x, -0.26, z])
        S.tube(bez([0.45, -0.05, 0.0], [0.45 + (x - 0.45) * 0.5, -0.2, z * 0.6], base, 12), 0.0075, M('#7c8a4c', 0.5), 8)
        S.leaves([base - [s * 0.02, 0, 0]], [[s * 1.0, -0.05, 0.16]], [[0, -0.3, 1.0]], [0.165], [0.036], LEAF, [lin('#6a7a50')], cols2=[lin('#9a4a3c')], fold=0.9, curl=0.02, seg=6, shape=lambda t: np.clip(1.02 - t, 0, 1) ** 0.6)
        a = np.array([0.35, 0.62, 0.9, 1.15, 1.42]) + r.normal(0, 0.05, 5)
        n = len(a)
        S.leaves(np.broadcast_to(base + [s * 0.035, -0.012, 0.006], (n, 3)), np.stack([s * np.cos(a), r.normal(0, 0.12, n), np.sin(a)], 1), np.stack([-s * np.sin(a), -0.9 * np.ones(n), np.cos(a)], 1), r.uniform(0.095, 0.125, n), 0.024, LEAF, tones(r, n, ['#e0861c', '#e79a2a', '#d97816'], 0.05), fold=0.5, curl=0.05, seg=5, shape=lambda t: np.clip(t * 4, 0.3, 1) * np.clip((1.02 - t) * 1.7, 0, 1) ** 0.7)
        S.leaves([base + [s * 0.04, -0.022, 0.008]], [[s * 0.85, -0.1, 0.42]], [[0, -1, 0.3]], [0.10], [0.014], LEAF, [lin('#27398a')], fold=0.3, curl=0, seg=4, shape=lambda t: np.where(t < 0.55, 0.45, np.clip((1.02 - t) * 2.6, 0, 1)))


@card('agave', 0.9, 0.9, 'plant')
def _(S, r):
    n = 40
    k = np.arange(n)
    a = k * 2.39996
    q = (k + 0.5) / n                                   # 0 = outer / low, 1 = heart
    el = np.interp(q, [0, 0.35, 0.75, 1.0], [0.10, 0.45, 0.95, 1.45])
    D = np.stack([np.cos(a) * np.cos(el), np.sin(a) * np.cos(el) * 0.9 - 0.12, np.sin(el)], 1)
    P = np.array([0.45, 0.0, 0.05]) + np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1) * (0.055 * (1 - q))[:, None] + UP * (0.10 * q)[:, None]
    L = np.interp(q, [0, 0.4, 1.0], [0.43, 0.50, 0.60]) * r.uniform(0.93, 1.05, n)
    L = np.minimum(L, (0.885 - P[:, 2]) / np.maximum(D[:, 2], 0.2))
    out = np.stack([np.cos(a), np.sin(a), np.zeros(n)], 1)
    N = nz(UP - out * 0.35)
    c = tones(r, n, ['#7d9285', '#8a9f90', '#72877a'], 0.05)
    sh = lambda t: np.interp(t, [0, 0.12, 0.45, 0.8, 1.0], [0.80, 0.72, 1.0, 0.55, 0.03])
    kw = dict(fold=0.55, curl=np.interp(q, [0, 0.5, 1], [-0.16, -0.06, 0.02]), seg=12, shape=sh)
    S.leaves(P + N * 0.004, D, N, L, 0.098, LEAF, c, cols2=c * 1.12, **kw)
    S.leaves(P - N * 0.010, D, N, L * 0.998, 0.092, LEAF, c * 0.95, **dict(kw, fold=0.95))
    S.leaves(P + N * 0.0025, D, N, L * 1.004, 0.106, LEAF, tones(r, n, ['#c3bd8a'], 0.04), **kw)      # pale margin
    S.leaves(P + D * (L * 0.965)[:, None] + N * 0.002 - N * (np.interp(q, [0, 0.5, 1], [-0.16, -0.06, 0.02]) * L * 0.93)[:, None], D, N, 0.030, 0.0065, LEAF, tones(r, n, ['#3a2a20'], 0.05), fold=0.2, curl=0, seg=2, shape=lambda t: 1 - t)


@card('lavender', 0.6, 0.6, 'plant')
def _(S, r):
    b = Bag()
    n = 150
    for k in range(n):
        x = np.clip(r.normal(0, 0.42), -1, 1)
        a = x * 0.85 + r.normal(0, 0.08)
        H = r.uniform(0.34, 0.56) * (1 - 0.28 * abs(x))
        y = r.uniform(-0.10, 0.10)
        p0 = np.array([0.30 + 0.07 * x, y * 0.4, 0.0])
        e = np.array([0.30 + np.sin(a) * H * 0.62, y - 0.05, np.cos(a * 0.85) * H])
        p = bez(p0, (p0 + e) / 2 + [-(e[0] - 0.3) * 0.12, 0, 0.04], e, 8)
        S.tube(p, np.linspace(0.0015, 0.0008, 8), M('#8b9a72', 0.7), 4, caps=False)
        m = 14
        P, T = at(p, np.linspace(0.05, 0.62, m))
        aa = r.uniform(0, 6.28, m)
        D = nz(T * 0.9 + np.stack([np.cos(aa), np.sin(aa), np.zeros(m)], 1) * 0.55)
        b.add(P, D, FRONT + UP * 0.6 + r.normal(0, 0.4, (m, 3)), r.uniform(0.026, 0.045, m), 0.0042, tones(r, m, ['#75876a', '#869878', '#66785a'], 0.09), fold=0.2, curl=r.uniform(0, 0.25, m))
        if k % 5 != 0:
            m = 26
            P, T = at(p, np.linspace(0.84, 1.0, m))
            aa = np.arange(m) * 2.4
            D = nz(T * 0.55 + np.stack([np.cos(aa), np.sin(aa), np.zeros(m)], 1) * 0.8)
            S.leaves(P, D, FRONT + UP * 0.5 + r.normal(0, 0.4, (m, 3)), np.linspace(0.0085, 0.0055, m), 0.0062, LEAF, tones(r, m, ['#6a5a9a', '#7a68ad', '#584a86', '#8f7fc0'], 0.10), fold=0.2, curl=0.1, seg=2, shape=lambda t: np.sin(np.pi * np.clip(t, 0.12, 0.92)))
    b.emit(S, lambda t: np.clip(t * 5, 0.4, 1) * np.clip((1.02 - t) * 3, 0, 1) ** 0.6, 3)


def scatter_dry(S, r, w, h, n, cols=('#8a5f33', '#a57a45', '#6f4a2a', '#b59b58', '#86774a', '#9a6a3a'), y=-0.004, margin=0.05, lo=0.045, hi=0.085, spread=0.16):
    b = Bag()
    P = []
    for _k in range(n * 40):
        q = np.array([r.uniform(margin, w - margin), r.uniform(margin, h - margin)])
        if all(np.hypot(*(q - o)) > 0.032 for o in P):
            P.append(q)
        if len(P) == n:
            break
    P = np.array(P)
    n = len(P)
    a = r.uniform(0, 6.28, n)
    L = r.uniform(lo, hi, n)
    D = np.stack([np.cos(a), r.normal(0, 0.10, n), np.sin(a)], 1)
    N = np.stack([r.normal(0, 0.25, n), -np.where(r.random(n) < 0.8, 1.0, -1.0), r.normal(0, 0.25, n)], 1)
    B = np.stack([P[:, 0], y - r.uniform(0, 0.012, n), P[:, 1]], 1) - D * (L / 2)[:, None]
    b.add(B, D, N, L, L * r.uniform(0.34, 0.58, n), tones(r, n, list(cols), spread), fold=r.uniform(-0.35, 0.55, n), curl=r.uniform(-0.22, 0.30, n), twist=r.normal(0, 0.35, n), sweep=r.normal(0, 0.08, n))
    b.emit(S, elliptic(0.88, 0.80), 7, under=lambda c: c * 1.12 + 0.02, rib=lambda c: c * 0.62, ribw=0.06, gap=0.0005)
    S.leaves(B - D * 0.012, D, N, np.full(n, 0.014), 0.0022, LEAF, tones(r, n, ['#6b4a2c'], 0.1), seg=1, fold=0, curl=0, shape=lambda t: 1 + 0 * t)


@card('dry_leaves', 1.2, 0.6, 'ground', 'flat')
def _(S, r):
    scatter_dry(S, r, 1.2, 0.6, 84)


ORDER = ['ficus_a', 'ficus_b', 'ficus_c', 'hibiscus', 'flame_a', 'flame_b', 'eucalyptus_a', 'eucalyptus_b', 'olive', 'cypress', 'palm_fan', 'bougainvillea',
         'palm_date', 'grass_tuft', 'dry_leaves', 'reeds', 'potted_ficus', 'strelitzia', 'agave', 'lavender']
RECT = dict(palm_date=(0, 1536, 1024, 256), grass_tuft=(0, 1792, 512, 256), dry_leaves=(512, 1792, 512, 256), reeds=(1024, 1536, 256, 512), potted_ficus=(1280, 1536, 256, 512), strelitzia=(1536, 1536, 256, 512),
            agave=(1792, 1536, 256, 256), lavender=(1792, 1792, 256, 256))
for _i, _n in enumerate(ORDER[:12]):
    RECT[_n] = ((_i % 4) * 512, (_i // 4) * 512, 512, 512)


def bake(name, draft):
    t = time.time()
    c = CARDS[name]
    S = Geo(77 + ORDER.index(name) * 13)
    Bag.box = (c['w'], c['h'], 0.0 if c['kind'] in ('tree', 'shrub') else -1.0) if c['kind'] != 'ground' else None
    c['f'](S, S.r)
    x, y, w, h = RECT[name]
    # content keeps 4 px away from the cell border
    sc = 1 + 8 / min(w, h)
    k = 1 if draft else 2
    r = render(S, c['h'] * sc, max(w, h) * k, 10 if draft else 16, repeat=(0, 0), threads=int(os.environ.get('TH', 1)), tmp=WORK, bounces=4, sx=c['w'] * sc, origin=(-c['w'] * (sc - 1) / 2, -c['h'] * (sc - 1) / 2), up=0.35, clay=0.55)
    os.makedirs(f'{WORK}/leaf', exist_ok=True)
    np.savez(f'{WORK}/leaf/{name}.npz', a=r['alpha'].astype(np.float16), irr=r['irr'].astype(np.float16), nrm=r['nrm'].astype(np.float16), alb=r['alb'].astype(np.float16))
    print(f'{name:14s} {sum(map(len, S.Q)):7d} faces {time.time() - t:5.1f}s', flush=True)


if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('-')]
    for q in a or ORDER:
        bake(q, '--draft' in sys.argv)
