"""Scattered ground cover for the material atlas, rendered top-down and tileable (run with the bpy python).

  python mat_render.py [6 7 19 21]     -> $TEX_WORK/matr/NN.npz  (alb, irr, nrm, y, mask)

The picture plane is x-z, the viewer (= up, for ground materials) is at -y.
"""
import os, sys, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bkit import Geo, M, lin, render
from plants import Bag, LEAF, elliptic, nz, ovate, scatter_dry, tones, FRONT, UP

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
COVER = M((0.1, 0.1, 0.1), 0.6, 'plain', paint=1)       # paint channel marks the scattered things


def field(r, n, modes=6):
    """smooth periodic random function of (x, z) in units of the tile"""
    k = r.integers(-modes, modes + 1, (n, 2))
    a = r.normal(0, 1, n) / np.sqrt(1 + (k ** 2).sum(1))
    p = r.uniform(0, 6.28, n)
    s = np.sqrt((a ** 2).sum() / 2)
    return lambda x, z: sum(a[i] * np.sin(2 * np.pi * (k[i, 0] * x + k[i, 1] * z) + p[i]) for i in range(n)) / s


def grass(S, r, W=2.0):
    S.quad(0, W, 0, W, 0.0, M((0.045, 0.033, 0.020), 0.95, 'plain'))
    dens, dirx, tone = field(r, 30, 9), field(r, 24, 8), field(r, 34, 10)
    n = 52000
    x, z = r.uniform(0, W, n), r.uniform(0, W, n)
    d = dens(x / W, z / W)
    keep = r.random(n) < np.clip(0.88 + 0.16 * d, 0.45, 1)
    x, z = x[keep], z[keep]
    n = len(x)
    a = dirx(x / W, z / W) * 1.1 + r.normal(0, 1.3, n)
    lie = r.uniform(0.35, 1.30, n)                                   # angle from upright
    D = np.stack([np.cos(a) * np.sin(lie), -np.cos(lie), np.sin(a) * np.sin(lie)], 1)
    L = r.uniform(0.028, 0.066, n)
    N = np.stack([-np.cos(a) * np.cos(lie), -np.sin(lie) - 0.25, -np.sin(a) * np.cos(lie)], 1) + r.normal(0, 0.25, (n, 3))
    t = tone(x / W, z / W)
    c = tones(r, n, ['#5f7d35', '#6d8c3e', '#4e6c2c', '#7f9649'], 0.12) * np.exp(0.07 * t)[:, None]
    dry = r.random(n) < np.clip(0.10 + 0.05 * t, 0.02, 0.5)
    c[dry] = tones(r, int(dry.sum()), ['#b5a468', '#9f8d57', '#c3b47a'], 0.10)
    S.leaves(np.stack([x, np.full(n, 0.004), z], 1), D, N, L, r.uniform(0.0030, 0.0052, n), COVER, c, fold=0.35, curl=r.uniform(0.05, 0.55, n), seg=3, shape=lambda t: np.clip((1.05 - t) * 1.9, 0, 1) ** 0.7, cols2=c * 1.12)
    k = 7000                                                         # thatch lying on the soil
    x, z, a = r.uniform(0, W, k), r.uniform(0, W, k), r.uniform(0, 6.28, k)
    S.leaves(np.stack([x, -r.uniform(0.001, 0.006, k), z], 1), np.stack([np.cos(a), r.normal(0, 0.06, k), np.sin(a)], 1), np.stack([r.normal(0, 0.3, k), -np.ones(k), r.normal(0, 0.3, k)], 1), r.uniform(0.02, 0.05, k), 0.0026, COVER,
             tones(r, k, ['#8f7f50', '#a5955f', '#74663e'], 0.12), seg=2, fold=0.1, curl=0.05)


def leaves(S, r, W=2.0):
    S.quad(0, W, 0, W, 0.0, M((0.1, 0.08, 0.06), 0.95, 'plain'))
    b = Bag()
    dens = field(r, 26, 9)
    n = 1500
    x, z = r.uniform(0, W, n), r.uniform(0, W, n)
    keep = r.random(n) < np.clip(0.42 + 0.20 * dens(x / W, z / W), 0.08, 1)
    x, z = x[keep], z[keep]
    n = len(x)
    a = r.uniform(0, 6.28, n)
    L = r.uniform(0.045, 0.088, n)
    lay = r.uniform(0.002, 0.016, n)
    D = np.stack([np.cos(a), r.normal(0, 0.10, n), np.sin(a)], 1)
    N = np.stack([r.normal(0, 0.24, n), -np.where(r.random(n) < 0.78, 1.0, -1.0), r.normal(0, 0.24, n)], 1)
    B = np.stack([x, -lay, z], 1) - D * (L / 2)[:, None]
    c = tones(r, n, ['#86643f', '#9a7b50', '#6f5136', '#a5946a', '#84775a', '#906c4a', '#66523d'], 0.15)
    b.add(B, D, N, L, L * r.uniform(0.34, 0.56, n), c, fold=r.uniform(-0.3, 0.5, n), curl=r.uniform(-0.20, 0.26, n), twist=r.normal(0, 0.3, n), sweep=r.normal(0, 0.08, n))
    b.emit(S, elliptic(0.88, 0.80), 6, under=lambda q: q * 1.10 + 0.02, rib=lambda q: q * 0.62, ribw=0.06, gap=0.0005, mat=COVER)
    k = 420                                                          # twigs and petioles
    x, z, a = r.uniform(0, W, k), r.uniform(0, W, k), r.uniform(0, 6.28, k)
    S.leaves(np.stack([x, np.full(k, -0.003), z], 1), np.stack([np.cos(a), r.normal(0, 0.05, k), np.sin(a)], 1), np.broadcast_to(FRONT, (k, 3)), r.uniform(0.02, 0.09, k), r.uniform(0.0018, 0.0036, k), COVER, tones(r, k, ['#5b452f', '#7a6248', '#46362a'], 0.12), seg=3, fold=0.8, curl=r.uniform(-0.03, 0.05, k), sweep=r.normal(0, 0.10, k), shape=lambda t: 1 - 0.4 * t)


def ico(sub):
    p = (1 + 5 ** 0.5) / 2
    v = nz(np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)], float))
    f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(sub):
        e = {}
        v = list(map(tuple, v))
        g = []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in e:
                e[k] = len(v)
                v.append(tuple(nz(np.array(v[a]) + np.array(v[b]))))
            return e[k]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            g += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        v, f = np.array(v), np.array(g)
    return np.array(v), f


def ballast(S, r, W=2.0):
    """crushed rock: spheres cut by random planes, thrown in layers"""
    S.quad(0, W, 0, W, 0.055, M((0.05, 0.045, 0.038), 0.95, 'plain'))
    rocks = []
    for sub, m in ((2, 70), (1, 30)):
        v0, f = ico(sub)
        for _ in range(m):
            v = v0.copy()
            for _k in range(15):
                n = nz(r.normal(0, 1, 3))
                q = r.uniform(0.52, 0.86)
                s = v @ n
                v = v - np.maximum(s - q, 0)[:, None] * n
            v = v * r.uniform([0.85, 0.62, 0.72], [1.25, 0.90, 1.05])
            rocks.append((sub, v, f))
    cell = {2: [k for k in rocks if k[0] == 2], 1: [k for k in rocks if k[0] == 1]}
    for y0, g, sub, size in ((0.040, 44, 1, 0.030), (0.022, 42, 2, 0.029), (0.002, 40, 2, 0.028)):
        p = W / g
        i, j = np.meshgrid(np.arange(g), np.arange(g))
        X = ((i + 0.5 + r.uniform(-0.62, 0.62, i.shape)) * p).ravel()
        Z = ((j + 0.5 + r.uniform(-0.62, 0.62, i.shape)) * p).ravel()
        on = r.random(len(X)) < (0.80 if y0 < 0.01 else 1.0)
        V, F, C = [], [], []
        cnt = 0
        for x, z in zip(X[on], Z[on]):
            _, v, f = cell[sub][int(r.integers(len(cell[sub])))]
            q = nz(r.normal(0, 1, 4))
            w, a, b, c = q
            R = np.array([[1 - 2 * (b * b + c * c), 2 * (a * b - c * w), 2 * (a * c + b * w)], [2 * (a * b + c * w), 1 - 2 * (a * a + c * c), 2 * (b * c - a * w)], [2 * (a * c - b * w), 2 * (b * c + a * w), 1 - 2 * (a * a + b * b)]])
            s = size * np.exp(r.normal(0, 0.20))
            u = v @ R.T * s + [x, y0 + r.normal(0, 0.005), z]
            V.append(u)
            F.append(f + cnt)
            cnt += len(u)
            k = r.random()
            base = lin('#a19a8d' if k < 0.55 else '#b9b0a0' if k < 0.78 else '#857d72' if k < 0.92 else '#9b8468')
            C.append(np.repeat((np.array(base) * np.exp(r.normal(0, 0.13)))[None], len(f), 0))
        S.emit(np.concatenate(V), np.concatenate(F), COVER, False, np.concatenate(C))


def hedge(S, r, W=1.6):
    S.quad(0, W, 0, W, 0.16, M((0.012, 0.016, 0.007), 0.95, 'plain'))
    b = Bag()
    lump = field(r, 14, 4)
    n = 15000
    x, z = r.uniform(0, W, n), r.uniform(0, W, n)
    y = r.beta(1.1, 1.8, n) * 0.13 + 0.012 * lump(x / W, z / W)
    a = r.uniform(0, 6.28, n)
    D = np.stack([np.cos(a), -np.abs(r.normal(0.25, 0.35, n)), np.sin(a) * 0.8 + 0.12], 1)
    N = FRONT * 0.95 + UP * 0.45 + r.normal(0, 0.42, (n, 3))
    L = r.uniform(0.026, 0.044, n)
    c = tones(r, n, ['#48682f', '#557738', '#3c5a29', '#638441'], 0.13)
    new = (r.random(n) < 0.16) & (y < 0.035)
    c[new] = tones(r, int(new.sum()), ['#86a34c', '#94ad58', '#7b9647'], 0.09)
    b.add(np.stack([x, y, z], 1), D, N, L, L * r.uniform(0.46, 0.58, n), c, fold=r.uniform(0.1, 0.45, n), curl=r.uniform(0.0, 0.32, n))
    b.emit(S, elliptic(0.86, 0.75), 4, rib=lambda q: q * 1.45 + np.array([0.030, 0.040, 0.012]), ribw=0.08, mat=COVER)
    k = 900
    x, z, a = r.uniform(0, W, k), r.uniform(0, W, k), r.uniform(0.2, 2.9, k)
    S.leaves(np.stack([x, r.uniform(0.03, 0.13, k), z], 1), np.stack([np.cos(a), np.full(k, -0.3), np.sin(a)], 1), np.broadcast_to(FRONT, (k, 3)), r.uniform(0.05, 0.12, k), 0.0035, LEAF, tones(r, k, ['#6d5a42', '#7f6d50'], 0.1), seg=2, fold=0.8, curl=0.05, shape=lambda t: 1 - 0.4 * t)


JOBS = {6: (grass, 2.0), 7: (leaves, 2.0), 19: (ballast, 2.0), 21: (hedge, 1.6)}

if __name__ == '__main__':
    for i in [int(a) for a in sys.argv[1:] if a.isdigit()] or list(JOBS):
        t = time.time()
        f, W = JOBS[i]
        S = Geo(300 + i)
        f(S, S.r, W)
        res = 512 if '--draft' in sys.argv else 1024
        r = render(S, W, res, 8 if res == 512 else 12, repeat=(1, 1), threads=int(os.environ.get('TH', 1)), tmp=WORK, bounces=3, up=0.30 if i == 21 else 0.0, clay=0.45)
        os.makedirs(f'{WORK}/matr', exist_ok=True)
        h = lambda a: a.astype(np.float16)
        np.savez(f'{WORK}/matr/{i:02d}.npz', alb=h(r['alb']), irr=h(r['irr']), nrm=h(r['nrm']), y=h(r['pos'][..., 1]), mask=h(r['msk'][..., 0]))
        print(i, sum(map(len, S.Q)), 'faces', f'{time.time() - t:.0f}s', flush=True)
