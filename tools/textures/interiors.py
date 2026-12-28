"""Rooms behind the shop fronts: modelled in 3D and path-traced (Cycles, CPU).

  python interiors.py [--draft] [names]      -> <WORK>/int/NAME.npz

Every room fills the space behind one 3.2 m bay. The camera stands on the pavement and is shifted so that the glass plane
(x 0..3.2, z 0..3.2 at y = 0) maps exactly to the picture. Two pictures per room (linear RGB, row 0 = top):
  sun = daylight that comes in through the front, art = the room's own lamps.
facade_post.py mixes them behind the panes (day look) and uses `art` for the night mask.
"""
import os, sys, time
import numpy as np
from bkit import Geo, M, lin, read_exr, _AOV

W = 3.2
WORK = os.environ.get('TEX_WORK', '/tmp/tex')
TAU = 2 * np.pi

WHITE = M('#e4e0d6', 0.7, var=0.01)
WARM = M('#d9cdb6', 0.75, var=0.01)
STEEL = M('#b9bcbf', 0.28, paint=1.0)
BRASS = M('#b08a44', 0.30, paint=1.0)
DARK = M('#24211f', 0.5)
OAK = M('#a87b4c', 0.45, var=0.06)
WALNUT = M('#5d3d28', 0.45, var=0.08)
STONE = M('#cfc9be', 0.25, var=0.02)


def glow(col, k):
    return M(col, 0.6, light=k)


class Room(Geo):
    def q4(s, a, b, c, d, m, col=None):
        s.emit([a, b, c, d], [(0, 1, 2, 3)], m, col=col)

    def bx(s, x0, x1, y0, y1, z0, z1, m, col=None):
        s.rb((x0 + x1) / 2, (y0 + y1) / 2, z0, abs(x1 - x0), abs(y1 - y0), z1 - z0, 0, m, col)

    def rb(s, cx, cy, z0, w, d, h, yaw, m, col=None, tilt=0.0):
        """box standing at (cx, cy, z0), turned by yaw, leaning by tilt to its right"""
        c, n = np.cos(yaw), np.sin(yaw)
        v = np.array([(x * w / 2, y * d / 2, z * h) for z in (0, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if tilt:
            t, u = np.cos(tilt), np.sin(tilt)
            v[:, 0], v[:, 2] = v[:, 0] * t + v[:, 2] * u, v[:, 2] * t - v[:, 0] * u
            v[:, 2] -= v[:, 2].min()
        p = np.stack([cx + v[:, 0] * c - v[:, 1] * n, cy + v[:, 0] * n + v[:, 1] * c, z0 + v[:, 2]], 1)
        s.emit(p, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], m, col=col)

    def lathe(s, cx, cy, prof, m, n=14, ex=1.0, ey=1.0, yaw=0.0, wave=None, cap=True, col=None):
        """rings of (radius, height); ex, ey squash them; wave(theta, i) scales the radius (folds)"""
        t = np.linspace(0, TAU, n, endpoint=False)
        v = []
        for i, (r, z) in enumerate(prof):
            k = r * (wave(t, i) if wave else 1.0)
            x, y = k * np.cos(t) * ex, k * np.sin(t) * ey
            v.append(np.stack([cx + x * np.cos(yaw) - y * np.sin(yaw), cy + x * np.sin(yaw) + y * np.cos(yaw), np.full(n, z)], 1))
        k = len(prof)
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
        s.emit(np.concatenate(v), f, m, True, col)
        if cap:
            for q in (v[0], v[-1]):
                s.emit(q, [(0, a, a + 1) for a in range(1, n - 1)], m, col=col)

    def ball(s, cx, cy, cz, r, m, n=10, k=7, rz=None, col=None):
        a = np.linspace(-np.pi / 2, np.pi / 2, k)
        s.lathe(cx, cy, [(max(r * np.cos(q), 1e-4), cz + (rz or r) * np.sin(q)) for q in a], m, n, cap=False, col=col)

    # -- shell
    def shell(s, D, H, wall, ceil, back=None, left=None, right=None):
        s.D, s.H = D, H
        s.q4((0, 0, 0), (0, D, 0), (0, D, H), (0, 0, H), left or wall)
        s.q4((W, 0, 0), (W, D, 0), (W, D, H), (W, 0, H), right or wall)
        s.q4((0, D, 0), (W, D, 0), (W, D, H), (0, D, H), back or wall)
        s.q4((0, 0, H), (W, 0, H), (W, D, H), (0, D, H), ceil)
        s.bx(0, W, D - 0.02, D, 0, 0.09, M('#e0ddd6', 0.5))

    def planks(s, m, w=0.14, L=1.1, along='y'):
        x, k = 0.0, 0
        A, B = (W, s.D) if along == 'y' else (s.D, W)
        while x < A:
            y = -s.r.uniform(0, L)
            while y < B:
                l = L * s.r.uniform(0.7, 1.3)
                a, b, c, d = x, min(x + w - 0.003, A), max(y, 0), min(y + l - 0.003, B)
                if d > c:
                    p = [(a, c, 0.002), (b, c, 0.002), (b, d, 0.002), (a, d, 0.002)]
                    s.q4(*(p if along == 'y' else [(q[1], q[0], q[2]) for q in p]), m)
                y += l
            x += w
        s.q4((0, 0, 0), (W, 0, 0), (W, s.D, 0), (0, s.D, 0), M('#2a1d14', 0.8))

    def tiles(s, m1, m2=None, a=0.30):
        for i in range(int(np.ceil(W / a))):
            for j in range(int(np.ceil(s.D / a))):
                s.q4((i * a, j * a, 0.002), (min(W, (i + 1) * a - 0.003), j * a, 0.002), (min(W, (i + 1) * a - 0.003), min(s.D, (j + 1) * a - 0.003), 0.002), (i * a, min(s.D, (j + 1) * a - 0.003), 0.002), m2 if m2 and (i + j) % 2 else m1)
        s.q4((0, 0, 0), (W, 0, 0), (W, s.D, 0), (0, s.D, 0), M('#77726a', 0.8))

    # -- lamps: something to see plus a real light
    def spot(s, x, y, z=None, k=14.0, col=(1.0, 0.86, 0.68), r=0.045, e=14.0):
        z = z or s.H
        s.lathe(x, y, [(r * 1.25, z - 0.001), (r * 1.25, z - 0.012), (r, z - 0.012)], M('#d8d8d6', 0.4), 14, cap=False)
        s.lathe(x, y, [(r, z - 0.006), (r * 0.5, z - 0.0055)], glow('#fff3dd', k), 14)
        s.lamps.append(('SPOT', (x, y, z - 0.03), e, col, 0.05))

    def pendant(s, x, y, z, r=0.13, shade=DARK, k=16.0, e=9.0, globe=False, col=(1.0, 0.78, 0.52)):
        s.tube([(x, y, z), (x, y, s.H)], 0.004, DARK, 5)
        if globe:
            s.ball(x, y, z - r * 0.6, r, glow('#ffe2b4', k * 0.35), 16, 10)
            s.lathe(x, y, [(0.03, z + r * 0.25), (0.03, z + r * 0.55), (0.006, z + r * 0.6)], BRASS, 10)
            s.lamps.append(('POINT', (x, y, z - r * 1.9), e, col, r))
        else:
            s.lathe(x, y, [(r, z - 0.10), (r * 0.93, z - 0.06), (r * 0.45, z - 0.01), (0.03, z + 0.02), (0.02, z + 0.06)], shade, 18, cap=False)
            s.lathe(x, y, [(r * 0.90, z - 0.095), (r * 0.42, z - 0.02)], glow('#ffe6c0', k * 0.16), 18, cap=False)
            s.ball(x, y, z - 0.075, 0.030, glow('#fff0d2', k), 10, 6)
            s.lamps.append(('POINT', (x, y, z - 0.12), e, col, 0.04))

    # -- furniture
    def table(s, x, y, r=0.32, h=0.74, top=OAK, leg=DARK, n=22):
        s.lathe(x, y, [(r, h - 0.025), (r, h)], top, n)
        s.tube([(x, y, 0.02), (x, y, h - 0.02)], 0.022, leg, 8)
        s.lathe(x, y, [(r * 0.62, 0.0), (r * 0.60, 0.015), (0.03, 0.05)], leg, 16)

    def chair(s, x, y, yaw, m=WALNUT):
        c, n = np.cos(yaw), np.sin(yaw)
        P = lambda a, b, z: (x + a * c - b * n, y + a * n + b * c, z)
        s.lathe(x, y, [(0.195, 0.435), (0.20, 0.45), (0.19, 0.465)], m, 16)
        for a, b in ((-0.14, -0.14), (0.14, -0.14), (0.15, 0.15), (-0.15, 0.15)):
            s.tube([P(a * 1.12, b * 1.12, 0), P(a, b, 0.44)], 0.012, m, 6)
        t = np.linspace(0, np.pi, 11)
        s.tube([P(-0.16, 0.16, 0.45)] + [P(-0.17 * np.cos(q), 0.19 + 0.02 * np.sin(q), 0.62 + 0.24 * np.sin(q)) for q in t] + [P(0.16, 0.16, 0.45)], 0.013, m, 7)
        s.tube([P(-0.09, 0.17, 0.46)] + [P(-0.10 * np.cos(q), 0.20, 0.58 + 0.17 * np.sin(q)) for q in t] + [P(0.09, 0.17, 0.46)], 0.009, m, 6)

    def shelf(s, x0, x1, y0, y1, zs, m, sides=True, back=None, t=0.022):
        for z in zs:
            s.bx(x0, x1, y0, y1, z - t, z, m)
        if sides:
            h = max(zs) + 0.30
            s.bx(x0 - t, x0, y0, y1, 0, h, m)
            s.bx(x1, x1 + t, y0, y1, 0, h, m)
        if back:
            s.q4((x0, y1 - 0.002, 0), (x1, y1 - 0.002, 0), (x1, y1 - 0.002, max(zs) + 0.3), (x0, y1 - 0.002, max(zs) + 0.3), back)

    def pick(s, cols):
        return cols[int(s.r.integers(len(cols)))]

    # -- goods
    def goods(s, x0, x1, y0, y1, z, hmax, cols, kinds=('box', 'jar', 'bottle')):
        x = x0 + 0.02
        r = s.r
        while x < x1 - 0.05:
            kd = kinds[int(r.integers(len(kinds)))]
            c = M(s.pick(cols), 0.4, var=0.08)
            n = int(r.integers(2, 6))
            if kd == 'box':
                w, h = r.uniform(0.05, 0.11), hmax * r.uniform(0.5, 0.92)
                for _ in range(n):
                    if x + w > x1: break
                    s.bx(x, x + w * 0.96, y0 + r.uniform(0.004, 0.02), y1 - 0.02, z, z + h, c)
                    lx = r.uniform(0.15, 0.3)          # a plain label field
                    s.bx(x + w * lx, x + w * (0.96 - lx), y0 + 0.001, y0 + 0.004, z + h * 0.35, z + h * 0.75, M('#e8e2d2', 0.6))
                    x += w
            elif kd == 'jar':
                q, h = r.uniform(0.026, 0.042), hmax * r.uniform(0.35, 0.62)
                lid = M(s.pick(['#c23b2a', '#d9d4c8', '#caa23c', '#2e4a3a']), 0.35)
                for _ in range(n):
                    if x + 2 * q > x1: break
                    s.lathe(x + q, y0 + q + 0.012, [(q * 0.94, z), (q, z + 0.01), (q, z + h * 0.82), (q * 0.8, z + h * 0.88)], c, 10)
                    s.lathe(x + q, y0 + q + 0.012, [(q * 0.86, z + h * 0.88), (q * 0.86, z + h)], lid, 10)
                    x += 2.08 * q
            else:
                q, h = r.uniform(0.028, 0.038), hmax * r.uniform(0.72, 0.96)
                for _ in range(n):
                    if x + 2 * q > x1: break
                    s.lathe(x + q, y0 + q + 0.012, [(q, z), (q, z + h * 0.58), (q * 0.36, z + h * 0.78), (q * 0.36, z + h)], c, 10)
                    x += 2.12 * q
            x += r.uniform(0.0, 0.03)

    def books(s, x0, x1, y0, z, hmax, cols):
        x = x0
        while x < x1 - 0.04:
            w, h, d = s.r.uniform(0.014, 0.042), hmax * s.r.uniform(0.62, 0.95), s.r.uniform(0.13, 0.20)
            s.rb(x + w / 2, y0 + 0.01 + d / 2, z, w * 0.96, d, h, 0, M(s.pick(cols), 0.55, var=0.12), tilt=s.r.choice([0, 0, 0, 0, 0.12]))
            x += w + (0.10 if s.r.random() < 0.04 else 0)

    def folded(s, x, y, z, cols, n=5, w=0.27, d=0.30):
        for k in range(n):
            h = s.r.uniform(0.026, 0.040)
            s.rb(x + s.r.normal(0, 0.004), y + s.r.normal(0, 0.005), z, w * s.r.uniform(0.95, 1.03), d, h * 0.94, s.r.normal(0, 0.02), M(s.pick(cols), 0.9, var=0.10))
            z += h
        return z

    def garment(s, x, y, zt, L, col, across=True, flare=1.0):
        """one hanging piece; across: the shoulders point into the room (rail runs along x)"""
        ph = s.r.uniform(0, TAU, 3)
        zs = [0, 0.03, 0.09, 0.35 * L, 0.7 * L, L]
        a = [0.02, 0.13, 0.205, 0.20, 0.20 * flare, 0.215 * flare]
        b = [0.012, 0.018, 0.026, 0.026, 0.030, 0.034]
        n = 18
        t = np.linspace(0, TAU, n, endpoint=False)
        v = []
        for i, q in enumerate(zs):
            f = 1 + min(1, i / 3) * (0.40 * np.sin(3 * t + ph[0] + i * 0.25) + 0.25 * np.sin(5 * t + ph[1]))
            u, w = a[i] * np.cos(t), b[i] * np.sin(t) * f + 0.004 * np.sin(q * 5 + ph[2]) * i
            v.append(np.stack([x + (w if across else u), y + (u if across else w), np.full(n, zt - q)], 1))
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(zs) - 1) for j in range(n)]
        s.emit(np.concatenate(v), f, M(col, 0.9, var=0.10), True)
        s.tube([(x, y, zt - 0.01), (x, y, zt + 0.05)], 0.003, STEEL, 4)

    def mannequin(s, x, y, z, yaw, dress=None, top=None, trousers=None, skin='#e9e4da'):
        m = M(skin, 0.35)
        c, n = np.cos(yaw), np.sin(yaw)
        P = lambda a, b, h: (x + a * c - b * n, y + a * n + b * c, z + h)
        s.lathe(x, y, [(0.16, z), (0.16, z + 0.012)], STEEL, 24)
        for k in (-1, 1):
            s.tube([P(k * 0.075, -0.03, 0.03), P(k * 0.070, 0.0, 0.12), P(k * 0.075, 0.01, 0.30), P(k * 0.075, -0.005, 0.50), P(k * 0.08, 0.0, 0.88)], [0.035, 0.036, 0.052, 0.056, 0.085], m, 10)
            s.tube([P(k * 0.185, 0.0, 1.405), P(k * 0.225, 0.015, 1.26), P(k * 0.245, 0.01, 1.12), P(k * 0.235, -0.05, 0.97), P(k * 0.215, -0.09, 0.86)], [0.042, 0.038, 0.032, 0.026, 0.018], m, 9)
        s.lathe(x, y, [(0.055, z + 1.44), (0.050, z + 1.53)], m, 12, yaw=yaw)
        s.ball(x, y - 0.008, z + 1.645, 0.080, m, 16, 12, rz=0.115)
        ph = s.r.uniform(0, TAU)
        folds = lambda amp: (lambda t, i: 1 + amp[i] * (np.cos(7 * t + ph) + 0.5 * np.cos(11 * t + 2 * ph)))
        body = [(0.175, 0.88), (0.165, 0.98), (0.128, 1.12), (0.150, 1.28), (0.170, 1.37), (0.172, 1.415), (0.095, 1.450), (0.062, 1.462)]
        if dress:
            pr = [(0.300, 0.46), (0.275, 0.58), (0.232, 0.76)] + body
            s.lathe(x, y, [(r, z + h) for r, h in pr], M(dress, 0.85), 40, ex=1.08, ey=0.72, yaw=yaw, wave=folds([0.07, 0.065, 0.05, 0.02, 0.008] + [0] * 6), cap=False)
            s.lathe(x, y, [(0.134, z + 1.105), (0.134, z + 1.135)], M(dress, 0.5, var=0.4), 24, ex=1.08, ey=0.74, yaw=yaw, cap=False)
        else:
            s.lathe(x, y, [(r, z + h) for r, h in [(0.195, 0.80), (0.190, 0.90)] + body[1:]], M(top or '#d8d4c8', 0.85), 30, ex=1.10, ey=0.74, yaw=yaw, wave=folds([0.03, 0.02] + [0.004] * 7), cap=False)
            for k in (-1, 1):
                s.tube([P(k * 0.185, 0.0, 1.41), P(k * 0.225, 0.015, 1.27), P(k * 0.24, 0.012, 1.17)], [0.055, 0.055, 0.056], M(top or '#d8d4c8', 0.85), 12)
                if trousers:
                    s.tube([P(k * 0.078, 0.0, 0.10), P(k * 0.080, 0.0, 0.45), P(k * 0.080, 0.0, 0.92)], [0.075, 0.082, 0.105], M(trousers, 0.9), 16)
            if trousers:
                s.lathe(x, y, [(0.165, z + 0.80), (0.168, z + 0.94)], M(trousers, 0.9), 24, ex=1.08, ey=0.74, yaw=yaw, cap=False)

    def plant(s, x, y, z=0.0, h=0.9, pot='#d8d3c8', n=130, r0=0.15, cols=('#4b6a34', '#5d7d3e', '#3c5a2c')):
        s.lathe(x, y, [(r0 * 0.75, z), (r0, z + 0.28), (r0 * 0.9, z + 0.28), (r0 * 0.86, z + 0.25)], M(pot, 0.5), 20)
        s.lathe(x, y, [(r0 * 0.88, z + 0.25), (0.01, z + 0.262)], M('#33271c', 0.9), 14, cap=False)
        r = s.r
        a, e = r.uniform(0, TAU, n), r.uniform(-0.2, 1.3, n)
        q = np.sqrt(r.random(n))
        ctr = np.array([x, y, z + 0.30 + h * 0.55])
        d = np.stack([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], 1)
        p = ctr + d * np.array([0.26, 0.26, h * 0.48]) * q[:, None]
        for k in range(5):
            t = r.uniform(-0.10, 0.10, 2)
            s.tube([(x, y, z + 0.25), (x + t[0], y + t[1], z + 0.3 + h * 0.6)], 0.007, M('#6a543a', 0.8), 5)
        s.leaves(p, d + [0, 0, -0.1] + r.normal(0, 0.35, (n, 3)), np.array([0, -0.5, 0.8]) + r.normal(0, 0.4, (n, 3)), r.uniform(0.11, 0.19, n), r.uniform(0.05, 0.08, n), M('#4b6a34', 0.4), np.array([lin(s.pick(cols)) for _ in range(n)]) * r.uniform(0.75, 1.3, (n, 1)), fold=0.3, curl=0.3, seg=4)

    def crate(s, x, y, z, w, d, fruit, tilt=0.38, rad=0.036, wood=M('#b48a58', 0.7, var=0.12)):
        """sloping crate of fruit facing the street"""
        t, u = np.cos(tilt), np.sin(tilt)
        P = lambda a, b, h: (x + a, y + b * t - h * u, z + b * u + h * t)
        hh = 0.10
        def slab(a0, a1, b0, b1, h0, h1):
            v = [P(a, b, h) for h in (h0, h1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
            s.emit(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)], wood)
        slab(0, w, 0, d, -0.012, 0)
        slab(0, 0.012, 0, d, 0, hh)
        slab(w - 0.012, w, 0, d, 0, hh)
        for k in range(2):
            slab(0, w, 0, 0.012, 0.004 + k * 0.05, 0.046 + k * 0.05)
        slab(0, w, d - 0.012, d, 0, hh)
        cols, sq = fruit
        p = rad * 2.0
        for lay in range(2):
            o = (lay % 2) * p / 2
            for i in range(int((w - 0.03 - o) / p)):
                for j in range(int((d - 0.03 - o) / p)):
                    a, b = 0.015 + o + (i + 0.5) * p + s.r.normal(0, 0.003), 0.015 + o + (j + 0.5) * p + s.r.normal(0, 0.003)
                    if lay and s.r.random() < 0.10: continue
                    q = P(a, b, rad * 0.9 + lay * rad * 1.45 + 0.02)
                    c = np.array(lin(s.pick(cols))) * s.r.uniform(0.75, 1.15)
                    s.ball(*q, rad * s.r.uniform(0.92, 1.06), M('#ffffff', 0.35), 9, 6, rz=rad * sq, col=c)

    def bike(s, x, y, m, basket=True):
        """parked bicycle seen from its side"""
        R, z = 0.33, 0.345
        rub = M('#1d1c1b', 0.8)
        for cx in (x, x + 1.03):
            s.ring(cx, z, y, R, 0.017, rub, 40, 6)
            s.ring(cx, z, y, R - 0.024, 0.007, STEEL, 40, 5)
            for a in np.linspace(0, np.pi, 9)[:-1]:
                s.tube([(cx - 0.31 * np.cos(a), y, z - 0.31 * np.sin(a)), (cx + 0.31 * np.cos(a), y, z + 0.31 * np.sin(a))], 0.0016, STEEL, 4, caps=False)
            s.lathe(cx, y, [(0.022, z - 0.022), (0.022, z + 0.022)], STEEL, 8)
        bb, st, hd = (x + 0.44, y, 0.31), (x + 0.31, y, 0.80), (x + 0.86, y, 0.80)
        for a, b, r in ((bb, st, 0.015), (st, hd, 0.015), (bb, (x + 0.89, y, 0.68), 0.018), (bb, (x, y, z), 0.010), (st, (x, y, z), 0.009), ((x + 0.84, y, 0.88), (x + 0.93, y, 0.60), 0.017), ((x + 0.93, y, 0.60), (x + 1.03, y, z), 0.012)):
            s.tube([a, b], r, m, 8)
        s.tube([st, (x + 0.285, y, 0.90)], 0.012, STEEL, 6)
        s.rb(x + 0.26, y, 0.90, 0.25, 0.13, 0.045, 0, rub)
        s.tube([(x + 0.84, y, 0.88), (x + 0.82, y, 0.98)], 0.012, STEEL, 6)
        s.tube([(x + 0.72, y - 0.28, 0.98), (x + 0.80, y - 0.20, 1.0), (x + 0.82, y, 0.98), (x + 0.80, y + 0.20, 1.0), (x + 0.72, y + 0.28, 0.98)], 0.012, rub, 6)
        s.ring(x + 0.44, 0.31, y - 0.03, 0.09, 0.005, STEEL, 20, 4)
        s.tube([(x + 0.44, y - 0.05, 0.31), (x + 0.50, y - 0.06, 0.16)], 0.008, STEEL, 5)
        t = np.linspace(0.35, 2.3, 10)
        s.tube([(x + 0.365 * np.cos(a), y, z + 0.365 * np.sin(a)) for a in t], 0.010, m, 5)              # mudguard
        if basket:
            for k in range(5):
                s.frame_y(x + 0.90, x + 1.22, y - 0.14, y + 0.14, 0.80 + k * 0.055, 0.004, STEEL)
            for a, b in ((0, 0), (1, 0), (0, 1), (1, 1), (0.5, 0), (0.25, 0), (0.75, 0)):
                s.tube([(x + 0.90 + 0.32 * a, y - 0.14 + 0.28 * b, 0.80), (x + 0.90 + 0.32 * a, y - 0.14 + 0.28 * b, 1.02)], 0.004, STEEL, 4)

    def frame_y(s, x0, x1, y0, y1, z, r, m):
        s.tube([(x0, y0, z), (x1, y0, z)], r, m, 4)
        s.tube([(x0, y1, z), (x1, y1, z)], r, m, 4)
        s.tube([(x0, y0, z), (x0, y1, z)], r, m, 4)
        s.tube([(x1, y0, z), (x1, y1, z)], r, m, 4)

    def bin(s, x, y, col='#2f4a3a'):
        m = M(col, 0.5, var=0.05)
        s.rb(x, y, 0.06, 0.52, 0.60, 0.90, 0, m)
        s.rb(x, y - 0.02, 0.96, 0.58, 0.68, 0.045, 0, m)
        s.rb(x, y + 0.30, 0.93, 0.50, 0.05, 0.05, 0, M('#1d1c1b', 0.6))
        for k in (0.2, 0.5, 0.8):
            s.bx(x - 0.26 + 0.52 * k - 0.01, x - 0.26 + 0.52 * k + 0.01, y - 0.306, y - 0.30, 0.12, 0.86, m)

    def foliage(s, P, n0, L, cols, k=0.5):
        """leaves at the points P that look along n0 (k,3)"""
        r, n = s.r, len(P)
        c = np.array([lin(s.pick(cols)) for _ in range(n)]) * r.uniform(0.7, 1.3, (n, 1))
        s.leaves(P, r.normal(0, 0.7, (n, 3)) + [0, 0, 0.35], n0 + r.normal(0, k, (n, 3)), r.uniform(*L, n), r.uniform(0.40, 0.55, n) * L[1], M('#4b6a34', 0.45), c, fold=0.25, curl=0.25, seg=3)

    def hedge(s, x0, x1, y0, y1, h, n, cols=('#4b6a34', '#5d7d3e', '#3c5a2c', '#6c8a44'), L=(0.07, 0.12)):
        r = s.r
        f = r.random(n) < 0.7
        x = r.uniform(x0, x1, n)
        bump = 0.07 * np.sin(x * 4.1) + 0.05 * np.sin(x * 9.3 + 1)
        P = np.stack([x, np.where(f, y0 + bump + np.abs(r.normal(0, 0.05, n)), r.uniform(y0, y1, n)), np.where(f, h * r.random(n) ** 0.8, h + bump * 0.7 - np.abs(r.normal(0, 0.04, n)))], 1)
        s.foliage(P, np.where(f[:, None], [[0, -1.0, 0.35]], [[0, -0.2, 1.0]]), L, cols)
        s.bx(x0, x1, y0 + 0.12, y1, 0, h - 0.08, M('#141c0d', 0.9))

    def tree(s, x, y, z, rx, rz, n, cols=('#4f7038', '#62833f', '#40602f'), trunk=0.09):
        r = s.r
        v = r.normal(0, 1, (n, 3))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        q = r.uniform(0.72, 1.0, n)[:, None] * (1 + 0.14 * np.sin(v[:, :1] * 6 + 1) * np.sin(v[:, 2:] * 5))
        s.foliage(np.array([x, y, z]) + v * q * [rx, rx, rz], v, (0.09, 0.15), cols)
        s.tube([(x, y, 0), (x + 0.05, y, z * 0.5), (x - 0.03, y, z)], [trunk * 1.2, trunk, trunk * 0.7], M('#7a6a55', 0.9), 10)

    def picture(s, x, y, z, w, h, cols, frame=WALNUT):
        s.bx(x - w / 2, x + w / 2, y - 0.03, y, z - h / 2, z + h / 2, frame)
        s.bx(x - w / 2 + 0.02, x + w / 2 - 0.02, y - 0.032, y - 0.028, z - h / 2 + 0.02, z + h / 2 - 0.02, M('#e9e3d4', 0.7))
        for k in range(5):
            a, b = sorted(s.r.uniform(-0.42, 0.42, 2)), sorted(s.r.uniform(-0.42, 0.42, 2))
            s.bx(x + a[0] * w, x + a[1] * w, y - 0.0335 - k * 0.0006, y - 0.03, z + b[0] * h, z + b[1] * h, M(s.pick(cols), 0.8))


MUTED = ['#7d4a3a', '#33465c', '#b98f4a', '#d8d0bf', '#4d5f4b', '#2c2a2e', '#a4644e', '#8597a6', '#c9b79a', '#6a4d63']
GOODS = ['#a83a2b', '#d9b24a', '#3f6b4a', '#e2dcc8', '#34557d', '#c9793b', '#7a2f35', '#dfe3df', '#5a7c8a', '#e6cf7a']


# ==================================================================== rooms
def fashion(s):
    s.shell(4.2, 2.75, WHITE, WHITE, back=M('#c9bda8', 0.8))
    s.planks(OAK)
    s.bx(0, W, 0.10, 1.05, 0, 0.40, M('#dcd6ca', 0.55))
    s.mannequin(0.52, 0.52, 0.40, 0.25, dress='#b9563f')
    s.mannequin(1.14, 0.74, 0.40, 0.10, top='#e6e0d2', trousers='#39465c')
    s.mannequin(2.56, 0.54, 0.40, -0.30, dress='#3f6470')
    s.bx(1.86, 2.18, 0.50, 0.80, 0.40, 0.86, M('#efece4', 0.5))                                       # a bag on a cube
    s.lathe(2.02, 0.65, [(0.09, 0.86), (0.10, 1.06)], M('#8a5a3a', 0.4), 16, ex=1.4, ey=0.6)
    t = np.linspace(0, np.pi, 9)
    s.tube([(2.02 - 0.07 * np.cos(q), 0.65, 1.06 + 0.10 * np.sin(q)) for q in t], 0.006, M('#6a4227', 0.4), 6)
    for k in (-1, 1):
        s.lathe(1.78 + k * 0.05, 0.36, [(0.035, 0.402), (0.036, 0.425), (0.024, 0.45)], M('#6a4227', 0.4), 12, ex=0.8, ey=2.2)
    for y, z, x0, x1 in ((2.35, 1.52, 0.30, 1.45), (2.35, 1.52, 1.75, 2.9)):
        s.tube([(x0, y, z), (x1, y, z)], 0.014, STEEL, 8)
        for x in (x0, x1):
            s.tube([(x, y, 0), (x, y, z)], 0.014, STEEL, 8)
        x = x0 + 0.05
        while x < x1 - 0.04:
            s.garment(x, y, z - 0.05, s.r.uniform(0.62, 1.05), s.pick(MUTED + ['#e8e2d4', '#dcd2bd']))
            x += s.r.uniform(0.045, 0.085)
    s.shelf(0.15, 3.05, 3.85, 4.18, (0.45, 0.95, 1.45, 1.95), WHITE)
    for z in (0.45, 0.95, 1.45, 1.95):
        x = 0.32
        while x < 2.95:
            if s.r.random() < 0.75:
                s.folded(x, 4.02, z, MUTED + ['#e8e2d4'], int(s.r.integers(3, 8)), 0.25, 0.26)
            else:
                s.lathe(x, 4.0, [(0.09, z), (0.10, z + 0.2)], M(s.pick(['#8a5a3a', '#2c2a2e', '#b08a5a']), 0.4), 12, ex=1.2, ey=0.7)
            x += 0.32
    for x, y in ((0.55, 0.75), (1.6, 0.75), (2.65, 0.75), (0.9, 2.0), (2.3, 2.0), (0.9, 3.3), (2.3, 3.3)):
        s.spot(x, y, e=16, col=(1.0, 0.90, 0.76))


def grocer(s):
    s.shell(4.6, 2.75, M('#e6e1d2', 0.7), WHITE, back=M('#cfd8cf', 0.6))
    s.tiles(M('#cfc8ba', 0.35, var=0.03), M('#b7ae9d', 0.35, var=0.03), 0.30)
    fr = [(['#e08a1e', '#d97a18'], 0.95, 0.040), (['#d9c02c', '#e3cc3c'], 1.12, 0.034), (['#a8261e', '#b5352a', '#8f1f1b'], 0.92, 0.040), (['#7d9a32', '#8aa83c'], 1.0, 0.037),
          (['#c23a26', '#cf4a2c'], 0.86, 0.036), (['#4a2348', '#5a2c52'], 1.25, 0.030), (['#d98c4a', '#cf7a3c'], 0.98, 0.036), (['#5f7f35', '#6f9040'], 1.7, 0.026)]
    k = 0
    for row, (y, z) in enumerate(((0.12, 0.52), (0.47, 0.76))):                  # crates in the window
        for i in range(4):
            c, q, rad = fr[(k * 3 + row) % len(fr)]
            s.crate(0.12 + i * 0.47, y, z, 0.44, 0.36, (c, q), rad=rad)
            k += 1
    s.bx(0.08, 1.98, 0.10, 0.46, 0, 0.50, M('#5b3f2a', 0.6))
    s.bx(0.08, 1.98, 0.46, 0.84, 0, 0.72, M('#5b3f2a', 0.6))
    s.bx(2.0, 2.03, 0.10, 2.2, 0, 1.1, M('#d9d4c8', 0.5))
    s.shelf(0.05, 1.95, 1.55, 1.90, (0.35, 0.75, 1.15, 1.55, 1.95), M('#d9d3c4', 0.5), back=M('#cfc7b4', 0.7))
    for z in (0.75, 1.15, 1.55, 1.95):
        s.goods(0.06, 1.95, 1.56, 1.86, z, 0.34, GOODS)
    s.shelf(2.0, 3.12, 4.20, 4.55, (0.35, 0.75, 1.15, 1.55, 1.95), M('#d9d3c4', 0.5), back=M('#cfc7b4', 0.7))
    for z in (0.35, 0.75, 1.15, 1.55, 1.95):
        s.goods(2.02, 3.1, 4.22, 4.5, z, 0.34, GOODS)
    s.bx(2.35, 3.12, 2.35, 3.0, 0, 0.92, M('#7a5a3c', 0.5))                      # till
    s.bx(2.32, 3.15, 2.30, 3.05, 0.92, 0.96, STONE)
    s.rb(2.72, 2.62, 0.96, 0.30, 0.20, 0.10, 0.2, DARK)
    s.rb(2.72, 2.70, 1.06, 0.28, 0.02, 0.20, 0.2, M('#15181c', 0.2))
    s.plant(2.30, 3.6, 0, 0.8, '#b8623c', 90)
    for i in range(6):                                                          # strings of garlic and peppers
        x = 0.25 + i * 0.32
        for j in range(9):
            s.ball(x + s.r.normal(0, 0.008), 1.40 + s.r.normal(0, 0.01), 2.32 - j * 0.045, 0.022, M(['#e6dfd0', '#a8261e'][i % 2], 0.5), 7, 5)
        s.tube([(x, 1.40, 1.9), (x, 1.40, 2.75)], 0.002, OAK, 4)
    for x, y in ((0.5, 0.7), (1.5, 0.7), (2.6, 0.9), (0.6, 2.6), (2.5, 2.3), (2.5, 3.8), (1.0, 1.2)):
        s.spot(x, y, e=15, col=(1.0, 0.93, 0.82))


def stockroom(s):
    s.shell(3.6, 2.8, M('#cfc8ba', 0.8), WHITE)
    s.tiles(M('#a59d8f', 0.45, var=0.04), None, 0.33)
    s.shelf(0.05, 1.5, 3.1, 3.55, (0.30, 0.75, 1.2, 1.65), M('#8f9498', 0.4))
    s.shelf(1.65, 3.15, 3.1, 3.55, (0.30, 0.75, 1.2, 1.65), M('#8f9498', 0.4))
    for z in (0.30, 0.75, 1.2):
        for a, b in ((0.06, 1.49), (1.66, 3.13)):
            s.goods(a, b, 3.12, 3.5, z, 0.38, GOODS + ['#b48a58', '#a87b4c'], ('box', 'box', 'jar'))
    for x, y, w, h, yaw in ((0.42, 1.2, 0.52, 0.42, 0.2), (0.40, 1.22, 0.44, 0.36, -0.15), (1.02, 1.5, 0.50, 0.50, 0.05), (2.75, 1.1, 0.55, 0.40, -0.25), (2.72, 1.12, 0.48, 0.34, 0.1), (2.70, 1.14, 0.36, 0.28, 0.35)):
        k = getattr(s, 'zz', {})
        z = k.get(round(x, 1), 0.0)
        s.rb(x, y, z, w, 0.42, h, yaw, M('#a9825a', 0.8, var=0.08))
        s.rb(x, y, z + h, w * 0.14, 0.422, 0.001, yaw, M('#c9ad84', 0.5))
        k[round(x, 1)] = z + h
        s.zz = k
    s.bx(1.25, 2.15, 2.0, 2.5, 0, 0.90, M('#6a5440', 0.5))
    s.bx(1.20, 2.20, 1.95, 2.55, 0.90, 0.94, STONE)
    s.tube([(1.55, 0.95, 0.0), (1.62, 0.95, 1.5)], 0.012, OAK, 6)                 # broom
    s.rb(1.55, 0.95, 0.0, 0.30, 0.06, 0.09, 0, M('#b03a2c', 0.8))
    for x, y in ((0.8, 1.6), (2.4, 1.6), (1.6, 2.8)):
        s.spot(x, y, e=15, col=(1.0, 0.94, 0.86))


def cafe(s):
    s.shell(5.0, 2.85, M('#d8cbb2', 0.8), M('#e9e3d6', 0.8), back=M('#3c4a44', 0.7), left=M('#b7634a', 0.8))
    s.planks(WALNUT, 0.12, 1.2)
    # white tiles behind the bar
    for i in range(22):
        for j in range(9):
            s.bx(i * 0.15 + (j % 2) * 0.075 - 0.075, i * 0.15 + (j % 2) * 0.075 + 0.071, 4.975, 4.99, 0.95 + j * 0.075, 1.021 + j * 0.075, M('#e6e4dc', 0.2, var=0.03))
    s.bx(0.25, 2.95, 3.55, 4.10, 0, 1.02, M('#6d4a2f', 0.5))                       # bar with slatted front
    for i in range(34):
        s.bx(0.26 + i * 0.079, 0.26 + i * 0.079 + 0.055, 3.53, 3.56, 0.06, 1.0, OAK)
    s.bx(0.20, 3.0, 3.48, 4.15, 1.02, 1.06, STONE)
    s.rb(0.95, 3.88, 1.06, 0.66, 0.36, 0.05, 0, DARK)                              # coffee machine, invented: base, body, hood
    s.rb(0.95, 3.95, 1.11, 0.62, 0.22, 0.20, 0, STEEL)
    s.rb(0.95, 3.86, 1.31, 0.68, 0.42, 0.10, 0, STEEL)
    s.rb(0.95, 3.645, 1.335, 0.50, 0.012, 0.050, 0, M('#8f2f24', 0.3))
    for x in (0.76, 0.95, 1.14):
        s.lathe(x, 3.74, [(0.030, 1.255), (0.034, 1.31)], DARK, 10)
        s.tube([(x, 3.74, 1.265), (x + 0.03, 3.60, 1.25)], 0.010, WALNUT, 6)
    s.tube([(0.66, 3.70, 1.32), (0.64, 3.64, 1.22), (0.66, 3.62, 1.13)], 0.006, STEEL, 6)
    for i in range(12):
        s.lathe(0.72 + (i % 6) * 0.09, 3.80 + (i // 6) * 0.09, [(0.026, 1.42), (0.036, 1.48)], M('#eceae4', 0.2), 10)
    s.rb(1.42, 3.8, 1.06, 0.16, 0.24, 0.40, 0, DARK)
    s.lathe(1.42, 3.8, [(0.05, 1.46), (0.09, 1.62)], M('#7a5a3a', 0.3), 12)
    s.bx(1.75, 2.75, 3.62, 4.0, 1.06, 1.09, M('#d8d4c8', 0.4))                     # cakes under a glass hood
    for i in range(7):
        x = 1.84 + i * 0.135
        s.lathe(x, 3.80, [(0.052, 1.10), (0.055, 1.14), (0.045, 1.165), (0.01, 1.172)], M(s.pick(['#b77a3c', '#5a3422', '#e3cf9c', '#c98f8a']), 0.7), 14)
    s.tube([(1.75, 3.62, 1.09), (1.75, 3.62, 1.36), (2.75, 3.62, 1.36), (2.75, 3.62, 1.09)], 0.006, BRASS, 6)
    for z in (1.72, 2.06):
        s.bx(0.35, 2.85, 4.72, 4.96, z - 0.03, z, WALNUT)
        s.goods(0.40, 2.8, 4.74, 4.93, z, 0.30, ['#3f5a3a', '#8a5a28', '#d8d4c4', '#6d2a22', '#caa04a', '#2f3b36'], ('bottle', 'bottle', 'jar'))
    s.table(0.72, 0.95, top=STONE)
    s.table(2.42, 1.05, top=STONE)
    s.table(1.55, 2.1, top=STONE)
    for x, y, a in ((0.28, 1.05, 1.9), (1.18, 1.10, -1.5), (1.95, 1.2, 1.4), (2.88, 1.15, -1.8), (1.10, 2.25, 1.3), (2.02, 2.2, -1.3)):
        s.chair(x, y, a)
    for x, y in ((0.66, 0.90), (2.50, 1.0), (1.60, 2.05)):
        s.lathe(x, y, [(0.065, 0.742), (0.07, 0.748)], M('#eceae4', 0.2), 16)
        s.lathe(x, y, [(0.028, 0.75), (0.040, 0.81)], M('#eceae4', 0.2), 14)
        s.lathe(x + 0.13, y + 0.09, [(0.022, 0.742), (0.03, 0.86), (0.024, 0.87)], M('#6f8f7a', 0.3), 10)
        s.leaves([[x + 0.13, y + 0.09, 0.86]] * 7, s.r.normal(0, 0.5, (7, 3)) + [0, 0, 1], s.r.normal(0, 1, (7, 3)), 0.13, 0.03, M('#5d7d3e', 0.5), np.tile(lin('#6b8a48'), (7, 1)), seg=3)
    s.picture(0.55, 4.96, 1.55, 0.01, 0.01, ['#ffffff'])
    s.plant(0.22, 0.30, 0, 1.0, '#c9b79a', 120)
    for x in (0.70, 1.60, 2.50):
        s.pendant(x, 3.45, 2.12, 0.15, M('#b3452c', 0.35), e=11)
    for x, y in ((0.72, 0.95), (2.42, 1.05)):
        s.pendant(x, y, 2.05, 0.12, DARK, e=8)
    for x in (0.7, 1.6, 2.5):
        s.spot(x, 4.6, e=9)


def restaurant(s):
    s.shell(5.0, 2.9, M('#7f4634', 0.8), M('#e6dcc8', 0.8), back=M('#64402f', 0.8))
    s.tiles(M('#d8d0c0', 0.3, var=0.03), M('#4a4642', 0.3, var=0.05), 0.24)
    for i in range(9):                                                            # wainscot
        s.bx(0.03 + i * 0.355, 0.03 + i * 0.355 + 0.33, 4.93, 4.98, 0.12, 1.05, WALNUT)
    s.bx(0, W, 4.90, 4.98, 1.05, 1.10, WALNUT)
    cloth = M('#e9e4d8', 0.9)
    for x, y in ((0.70, 0.95), (2.55, 0.95), (0.75, 2.6), (2.45, 2.6), (1.6, 3.9)):
        s.lathe(x, y, [(0.395, 0.42), (0.365, 0.60), (0.350, 0.735), (0.345, 0.745)], cloth, 40, ex=1.0, ey=1.0, wave=lambda t, i: 1 + [0.05, 0.03, 0.0, 0.0][i] * np.cos(8 * t))
        for a in (0.5, 2.1, 3.6, 5.2):
            px, py = x + 0.21 * np.cos(a), y + 0.21 * np.sin(a)
            s.lathe(px, py, [(0.085, 0.747), (0.095, 0.755)], M('#f0eee8', 0.2), 16)
            gx, gy = x + 0.17 * np.cos(a + 0.55), y + 0.17 * np.sin(a + 0.55)
            s.lathe(gx, gy, [(0.026, 0.747), (0.004, 0.752), (0.004, 0.81), (0.030, 0.85), (0.026, 0.90)], M('#c9d2d2', 0.08), 10, cap=False)
        s.lathe(x, y, [(0.022, 0.747), (0.028, 0.80), (0.018, 0.83)], BRASS, 10)
        s.ball(x, y, 0.855, 0.018, glow('#ffc878', 9), 8, 6, rz=0.032)
        for a in (0, np.pi / 2, np.pi, 3 * np.pi / 2):
            s.chair(x + 0.52 * np.cos(a + 0.3), y + 0.52 * np.sin(a + 0.3), a + 0.3 - np.pi / 2, M('#3b2519', 0.4))
    for i in range(4):
        s.picture(0.45 + i * 0.77, 4.97, 1.62, 0.50, 0.62 - 0.12 * (i % 2), ['#b9563f', '#caa04a', '#3f6470', '#2c2a2e', '#d8d0bf'], BRASS)
    for x, y in ((0.70, 0.95), (2.55, 0.95), (0.75, 2.6), (2.45, 2.6), (1.6, 3.9)):
        s.pendant(x, y, 2.02, 0.105, k=14, e=11, globe=True)
    s.plant(1.6, 4.65, 0, 1.1, '#b8623c', 130)


def reception(s):
    s.shell(5.6, 2.95, M('#dedad2', 0.7), WHITE, back=M('#b9b2a6', 0.7))
    s.tiles(M('#c4beb4', 0.10, var=0.02), None, 0.80)
    for i in range(30):                                                           # slatted timber wall behind the desk
        s.bx(0.30 + i * 0.0875, 0.30 + i * 0.0875 + 0.055, 5.38, 5.46, 0.0, 2.55, M('#96683f', 0.45, var=0.10))
    s.q4((0.28, 5.47, 0), (2.92, 5.47, 0), (2.92, 5.47, 2.56), (0.28, 5.47, 2.56), M('#3a2a1e', 0.8))
    s.bx(0.28, 2.92, 5.36, 5.47, 2.56, 2.58, glow('#ffe9c8', 5.0))
    s.lamps.append(('AREA', (1.6, 5.20, 2.50), 14, (1.0, 0.86, 0.68), 1.6))
    s.bx(0.72, 2.48, 3.75, 4.35, 0.10, 1.08, M('#efece4', 0.18))                    # desk
    s.bx(0.76, 2.44, 3.80, 4.35, 0.0, 0.10, DARK)
    s.bx(0.68, 2.52, 3.70, 4.40, 1.08, 1.12, M('#4a4a4a', 0.15))
    s.bx(0.72, 2.48, 3.742, 3.75, 0.10, 0.13, glow('#fff0d8', 4.0))
    s.rb(1.30, 4.1, 1.12, 0.50, 0.03, 0.32, 0.15, DARK)
    s.rb(1.30, 4.15, 1.12, 0.18, 0.16, 0.02, 0.15, STEEL)
    s.lathe(2.15, 4.0, [(0.05, 1.12), (0.07, 1.24), (0.035, 1.36)], M('#7d9a94', 0.2), 14)
    s.leaves([[2.15, 4.0, 1.36]] * 16, s.r.normal(0, 0.45, (16, 3)) + [0, 0, 1], s.r.normal(0, 1, (16, 3)), 0.24, 0.05, M('#5d7d3e', 0.5), np.tile(lin('#5d7d3e'), (16, 1)), seg=4)
    for x, yaw in ((0.42, 0.0), (2.78, 0.0)):                                       # armchairs near the glass
        s.rb(x, 1.75, 0.16, 0.66, 0.66, 0.24, yaw, M('#48606a', 0.9))
        s.rb(x, 2.02, 0.16, 0.66, 0.14, 0.62, yaw, M('#48606a', 0.9))
        for k in (-1, 1):
            s.rb(x + k * 0.29, 1.75, 0.16, 0.10, 0.62, 0.40, yaw, M('#3f555e', 0.9))
            s.tube([(x + k * 0.26, 1.50, 0), (x + k * 0.26, 1.50, 0.16)], 0.012, STEEL, 6)
    s.table(1.0, 1.45, 0.26, 0.42, STONE)
    s.plant(0.35, 0.75, 0, 1.35, '#e4e0d8', 170)
    s.plant(2.88, 0.80, 0, 1.15, '#e4e0d8', 150)
    s.bx(2.70, 3.19, 3.0, 3.02, 0.0, 2.2, STEEL)
    s.picture(3.16, 5.0, 1.6, 0.01, 0.01, ['#ffffff'])
    for y in (0.7, 1.9, 3.1):
        for x in (0.6, 1.6, 2.6):
            s.spot(x, y, e=13, col=(1.0, 0.94, 0.85), r=0.055)


def stairwell(s):
    s.shell(4.0, 2.75, M('#e2dccd', 0.75), WHITE, back=M('#d5ccb8', 0.8))
    s.tiles(M('#bdb4a4', 0.22, var=0.04), None, 0.30)
    TER = M('#b9b0a2', 0.3, var=0.02)
    n = 9
    for k in range(n):                                                             # flight going up to the right, seen from its side
        x = 1.78 + k * 0.155
        s.bx(x, W, 2.15, 3.35, k * 0.17, (k + 1) * 0.17 - 0.03, TER)
        s.bx(x - 0.02, W, 2.12, 3.35, (k + 1) * 0.17 - 0.03, (k + 1) * 0.17, M('#cfc8bb', 0.25))
    rail = [(1.72 + k * 0.155, 2.22, 1.02 + k * 0.17) for k in range(n + 1)]
    s.tube(rail, 0.022, WALNUT, 10)
    for k in range(n * 2):
        x = 1.80 + k * 0.0775
        z = (k // 2 + 1) * 0.17
        s.tube([(x, 2.22, z), (x, 2.22, 1.02 + (x - 1.72) / 0.155 * 0.17)], 0.007, M('#2f3a38', 0.4), 6)
    s.bx(1.42, 1.98, 3.90, 3.98, 0.0, 2.06, M('#7c5033', 0.4))                       # flat door
    for z0, z1 in ((0.18, 0.92), (1.06, 1.90)):
        s.bx(1.50, 1.90, 3.892, 3.90, z0, z1, M('#6d452b', 0.4))
    s.bx(1.36, 1.42, 3.88, 3.98, 0.0, 2.12, M('#e8e3d6', 0.5))
    s.bx(1.98, 2.04, 3.88, 3.98, 0.0, 2.12, M('#e8e3d6', 0.5))
    s.bx(1.42, 1.98, 3.88, 3.98, 2.06, 2.12, M('#e8e3d6', 0.5))
    s.ball(1.50, 3.87, 1.00, 0.028, BRASS, 10, 7)
    s.bx(2.10, 2.13, 3.96, 3.98, 1.10, 1.18, WHITE)
    for i in range(2):                                                             # floor pattern: a mat
        s.bx(1.35, 2.25, 0.25, 0.85, 0.002, 0.012, M('#4a3a30', 0.95))
    s.plant(1.12, 3.2, 0, 1.0, '#b8623c', 110)
    s.bx(0.03, 0.05, 1.2, 1.9, 1.2, 1.8, M('#3f6b4a', 0.8))
    s.lathe(1.75, 1.6, [(0.15, 2.75), (0.15, 2.70), (0.10, 2.655), (0.01, 2.645)], glow('#fff2dc', 9), 24)
    s.lamps.append(('POINT', (1.75, 1.6, 2.55), 38, (1.0, 0.88, 0.70), 0.12))
    s.lathe(1.45, 3.3, [(0.12, 2.75), (0.12, 2.71), (0.01, 2.68)], glow('#fff2dc', 7), 24)
    s.lamps.append(('POINT', (1.45, 3.3, 2.55), 18, (1.0, 0.88, 0.70), 0.12))


def pilotis(s):
    """open ground floor of an apartment house: stair core, bicycles, bins, and a sunlit garden behind"""
    H, D, A, B = 2.75, 7.6, -7.0, 10.0
    s.D, s.H = D, H
    r = s.r
    s.sky, s.front = (0.60, 0.76, 1.0), 85
    s.sundir = (-0.42, 0.60, -0.68)
    t = 0.40
    fl = M('#aaa294', 0.35, var=0.05)
    for i in range(int(A / t) - 1, int(B / t) + 1):                                 # terrazzo floor tiles
        for j in range(int(D / t)):
            s.q4((i * t, j * t, 0), (i * t + t - 0.004, j * t, 0), (i * t + t - 0.004, j * t + t - 0.004, 0), (i * t, j * t + t - 0.004, 0), fl)
    s.q4((A, -0.3, -0.004), (B, -0.3, -0.004), (B, D, -0.004), (A, D, -0.004), M('#5c564c', 0.8))
    s.q4((A, -0.3, H), (B, -0.3, H), (B, D, H), (A, D, H), M('#cfcabd', 0.9))
    pl = M('#cbc3b2', 0.85, var=0.01)
    # stair core with an open, lit entrance
    x1, y0, d0, d1, dz = 1.36, 2.6, 0.34, 1.12, 2.08
    s.q4((A, y0, 0), (d0, y0, 0), (d0, y0, H), (A, y0, H), pl)
    s.q4((d1, y0, 0), (x1, y0, 0), (x1, y0, H), (d1, y0, H), pl)
    s.q4((d0, y0, dz), (d1, y0, dz), (d1, y0, H), (d0, y0, H), pl)
    s.q4((x1, y0, 0), (x1, 5.4, 0), (x1, 5.4, H), (x1, y0, H), pl)
    s.q4((A, 5.4, 0), (x1, 5.4, 0), (x1, 5.4, H), (A, 5.4, H), pl)
    wa = M('#ddd5c4', 0.8)
    s.q4((d0 - 0.9, y0 + 2.2, 0), (x1, y0 + 2.2, 0), (x1, y0 + 2.2, H), (d0 - 0.9, y0 + 2.2, H), wa)
    s.q4((d0 - 0.9, y0, 0), (d0 - 0.9, y0 + 2.2, 0), (d0 - 0.9, y0 + 2.2, H), (d0 - 0.9, y0, H), wa)
    for k in range(7):                                                              # first steps inside
        s.bx(0.62 + k * 0.10, x1, y0 + 1.0 + k * 0.0, y0 + 2.2, k * 0.17, (k + 1) * 0.17, M('#b9b0a2', 0.4, var=0.02))
    al = M('#b9bcbf', 0.35, paint=0.6)
    for a, b, c, d in ((d0, d0 + 0.045, 0, dz), (d1 - 0.045, d1, 0, dz), (d0, d1, dz - 0.05, dz), (d0 + 0.52, d0 + 0.56, 0, dz), (d0, d1, 0, 0.09)):
        e = 0.004 if b - a > 0.5 else 0.0                                            # rails sit a little behind the posts
        s.bx(a, b, y0 - 0.03 + e, y0 + 0.03 - e, c, d, al)
    s.tube([(d0 + 0.47, y0 - 0.06, 0.85), (d0 + 0.47, y0 - 0.06, 1.35)], 0.012, STEEL, 8)
    s.lamps.append(('POINT', (0.6, y0 + 0.8, 2.45), 16, (1.0, 0.86, 0.66), 0.08))
    for i in range(3):                                                             # letterboxes
        for j in range(4):
            a, b = -0.36 + i * 0.205, 0.95 + j * 0.155
            s.bx(a, a + 0.195, y0 - 0.12, y0, b, b + 0.145, M('#d6d3c9', 0.4, var=0.02))
            s.bx(a + 0.03, a + 0.165, y0 - 0.123, y0 - 0.12, b + 0.095, b + 0.108, DARK)
    s.bx(1.18, 1.28, y0 - 0.02, y0, 1.20, 1.50, STEEL)
    # columns
    for x, y in ((2.62, 4.6), (-2.2, 4.6), (5.0, 4.6), (1.95, 7.1), (4.4, 7.1), (-0.6, 7.1)):
        s.bx(x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0, H, pl)
        s.bx(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0, 0.12, M('#8d8779', 0.8))
    s.bike(1.72, 3.45, M('#2f5d73', 0.35))
    s.bike(2.05, 3.95, M('#a63d2c', 0.35), False)
    s.tube([(1.55, 3.7, 0), (1.55, 3.7, 0.75), (3.5, 3.7, 0.75), (3.5, 3.7, 0)], 0.022, STEEL, 8)          # rack
    s.bin(3.35, 6.3)
    s.bin(4.0, 6.3, '#3a4650')
    s.tube([(A, 1.6, 2.62), (B, 1.6, 2.62)], 0.045, M('#c9c5ba', 0.5), 10)                                  # pipes under the slab
    s.tube([(A, 1.9, 2.66), (B, 1.9, 2.66)], 0.025, M('#8a8d8c', 0.5), 8)
    for x, y in ((1.75, 2.2), (1.9, 5.6), (-1.6, 1.8), (4.6, 2.2)):
        s.lathe(x, y, [(0.11, H), (0.11, H - 0.04), (0.08, H - 0.085), (0.01, H - 0.10)], glow('#fff2dc', 8), 20)
        s.lamps.append(('POINT', (x, y, H - 0.16), 15, (1.0, 0.86, 0.66), 0.10))
    # the garden
    g = M('#b7a98c', 0.95, var=0.05)
    s.q4((A - 8, D, -0.05), (B + 8, D, -0.05), (B + 8, 16, -0.05), (A - 8, 16, -0.05), M('#8f7f62', 0.95))
    for i in range(26):
        for j in range(3):
            s.bx(-6 + i * 0.62, -6 + i * 0.62 + 0.59, D + 0.15 + j * 0.62, D + 0.15 + j * 0.62 + 0.59, -0.05, 0.0, g)
    s.hedge(-7, 1.65, 10.4, 11.3, 1.05, 3600)
    s.hedge(2.75, 9.5, 10.2, 11.2, 1.25, 3000)
    n = 900                                                                        # lawn edge and small shrubs
    P = np.stack([r.uniform(-6, 9, n), r.uniform(9.6, 10.3, n), r.uniform(0, 0.12, n)], 1)
    s.leaves(P, r.normal(0, 0.3, (n, 3)) + [0, 0, 1], r.normal(0, 1, (n, 3)), r.uniform(0.10, 0.22, n), 0.014, M('#5d7d3e', 0.6), np.array([lin(s.pick(['#6c8a44', '#7f9a4e', '#58783a'])) for _ in range(n)]), seg=3)
    s.tree(3.9, 12.0, 3.4, 1.7, 1.25, 2600)
    s.tree(-1.6, 12.4, 3.7, 1.8, 1.3, 2200)
    s.foliage(np.array([1.9, 13.4, 0.9]) + r.normal(0, 1, (900, 3)) * [0.55, 0.15, 0.75], np.tile([0, -1.0, 0.3], (900, 1)), (0.06, 0.10), ('#c0388a', '#d14f9d', '#a82c78', '#5d7d3e'))
    wall = M('#ded2bb', 0.9)
    s.q4((A - 6, 14, 0), (B + 6, 14, 0), (B + 6, 14, 9), (A - 6, 14, 9), wall)       # the house behind
    for i in range(-3, 6):
        x = 0.35 + i * 2.35
        for z in (1.0, 4.1):
            s.bx(x, x + 1.15, 13.97, 14.0, z, z + 1.2, M('#2a3338', 0.12))
            for a, b in ((x - 0.04, x + 0.02), (x + 0.55, x + 0.60), (x + 1.13, x + 1.19)):
                s.bx(a, b, 13.93, 14.0, z, z + 1.2, M('#e6e3da', 0.5))
            s.bx(x - 0.045, x + 1.195, 13.915, 14.0, z + 1.2 - 0.42 * ((i + int(z)) % 3 != 0), z + 1.24, M('#d9d2bf', 0.6))
            s.bx(x - 0.10, x + 1.25, 13.86, 14.0, z - 0.06, z, M('#cfc6b4', 0.7))
    s.bx(A - 6, B + 6, 13.75, 14.0, 3.0, 3.16, M('#cfc6b4', 0.8))


ROOMS = dict(pilotis=pilotis, fashion=fashion, grocer=grocer, stockroom=stockroom, cafe=cafe, restaurant=restaurant, reception=reception, stairwell=stairwell)
DIST = 8.0        # the photographer stands this far in front of the glass


def photo(name, res, spp, threads):
    import bpy
    s = Room(sum(map(ord, name)))
    s.lamps = []
    s.sky, s.sundir, s.front = None, None, 220
    ROOMS[name](s)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    V, Q, A, S = s.data()
    me = bpy.data.meshes.new('m')
    tri = Q[:, 2] == Q[:, 3]
    tot = np.where(tri, 3, 4).astype(np.int32)
    keep = np.ones(Q.shape, bool)
    keep[tri, 3] = False
    loops = Q[keep].astype(np.int32)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.reshape(-1))
    me.loops.add(len(loops))
    me.loops.foreach_set('vertex_index', loops)
    me.polygons.add(len(Q))
    me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32))
    me.polygons.foreach_set('use_smooth', S)
    for i, a in enumerate(_AOV[:3]):
        at = me.attributes.new(a, 'FLOAT_VECTOR', 'FACE')
        at.data.foreach_set('vector', A[:, i * 3:i * 3 + 3].astype(np.float32).reshape(-1))
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    mt = bpy.data.materials.new('r')
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, bs = N('ShaderNodeOutputMaterial'), N('ShaderNodeBsdfPrincipled')
    L(bs.outputs[0], out.inputs['Surface'])
    att = {}
    for a in _AOV[:3]:
        att[a] = N('ShaderNodeAttribute')
        att[a].attribute_name = a
    sp, sq = N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ')
    L(att['prm'].outputs['Vector'], sp.inputs[0])
    L(att['msk'].outputs['Vector'], sq.inputs[0])
    L(att['alb'].outputs['Vector'], bs.inputs['Base Color'])
    L(att['alb'].outputs['Vector'], bs.inputs['Emission Color'])
    L(sp.outputs['X'], bs.inputs['Roughness'])
    em = N('ShaderNodeMath')
    em.operation = 'MULTIPLY'
    em.name = 'em'
    L(sp.outputs['Z'], em.inputs[0])
    L(em.outputs[0], bs.inputs['Emission Strength'])
    L(sq.outputs['X'], bs.inputs['Metallic'])
    me.materials.append(mt)
    sc.collection.objects.link(bpy.data.objects.new('room', me))
    cam = bpy.data.cameras.new('c')
    cam.sensor_width = 36
    cam.lens = 36 * DIST / W
    eye = 1.62
    cam.shift_y = (W / 2 - eye) / W
    cam.clip_end = 60
    co = bpy.data.objects.new('c', cam)
    co.location = (W / 2, -DIST, eye)
    co.rotation_euler = (np.pi / 2, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0, 0, 0, 1)
    art, sun = [], []
    if s.sky:
        # daylight reaches an open ground floor from behind; its street side is closed by a wall that only light can see
        bm = bpy.data.meshes.new('b')
        bm.from_pydata([(-9, -0.6, -0.1), (12, -0.6, -0.1), (12, -0.6, 3.5), (-9, -0.6, 3.5)], [], [(0, 1, 2, 3)])
        bk = bpy.data.materials.new('b')
        bk.use_nodes = True
        bk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.4, 0.38, 0.35, 1)
        bm.materials.append(bk)
        o = bpy.data.objects.new('b', bm)
        o.visible_camera = False
        sc.collection.objects.link(o)
        ld = bpy.data.lights.new('s', 'SUN')
        ld.energy, ld.angle, ld.color = 11.0, 0.01, (1.0, 0.95, 0.86)
        o = bpy.data.objects.new('s', ld)
        from mathutils import Vector
        o.rotation_euler = Vector(s.sundir).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
        sun.append(o)
    for kind, loc, e, col, size in s.lamps:
        ld = bpy.data.lights.new('l', kind)
        ld.color = col
        ld.energy = e
        if kind == 'SPOT':
            ld.spot_size, ld.spot_blend, ld.shadow_soft_size = 2.3, 0.8, size
        elif kind == 'POINT':
            ld.shadow_soft_size = size
        else:
            ld.size = size
        o = bpy.data.objects.new('l', ld)
        o.location = loc
        o.visible_camera = False
        sc.collection.objects.link(o)
        art.append(o)
    ld = bpy.data.lights.new('d', 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size, ld.size_y = 3.1, 2.7
    ld.energy = s.front
    ld.color = (0.93, 0.97, 1.0)
    o = bpy.data.objects.new('d', ld)
    o.location = (W / 2, -0.35, 1.75)
    o.rotation_euler = (np.pi / 2 - 0.25, 0, 0)                # faces into the room, a little downwards
    o.visible_camera = False
    sc.collection.objects.link(o)
    sun.append(o)
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device, cy.samples, cy.use_adaptive_sampling = 'CPU', spp, False
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes = True, 'OPENIMAGEDENOISE', 'RGB_ALBEDO_NORMAL'
    cy.max_bounces = cy.diffuse_bounces = 5
    cy.glossy_bounces = 3
    cy.sample_clamp_indirect = 4.0
    cy.caustics_reflective = cy.caustics_refractive = False
    sc.render.threads_mode, sc.render.threads = 'FIXED', threads
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.view_settings.view_transform = 'Raw'
    im = sc.render.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format, im.color_depth, im.exr_codec = 'OPEN_EXR_MULTILAYER', '32', 'ZIP'
    if hasattr(im, 'use_exr_interleave'):
        im.use_exr_interleave = True
    sc.render.use_file_extension = False
    res_ = {}
    for key, on, off, emi in (('sun', sun, art, 0.0), ('art', art, sun, 1.0)):
        for o in on: o.hide_render = False
        for o in off: o.hide_render = True
        em.inputs[1].default_value = emi
        bg.inputs[0].default_value = (*(s.sky if s.sky and key == 'sun' else (0, 0, 0)), 1)
        path = f'{WORK}/int_{os.getpid()}.exr'
        sc.render.filepath = path
        old, dn = os.dup(1), os.open(os.devnull, os.O_WRONLY)
        os.dup2(dn, 1)
        try:
            bpy.ops.render.render(write_still=True)
        finally:
            os.dup2(old, 1)
            os.close(dn)
            os.close(old)
        e = read_exr(path)
        os.remove(path)
        k = sorted(q for q in e if q.endswith('Combined.R'))[0][:-1]
        res_[key] = np.stack([e[k + c] for c in 'RGB'], -1)
    return res_, len(Q)


if __name__ == '__main__':
    os.makedirs(f'{WORK}/int', exist_ok=True)
    draft = '--draft' in sys.argv
    for n in [a for a in sys.argv[1:] if not a.startswith('-')] or list(ROOMS):
        t = time.time()
        r, f = photo(n, 320 if draft else 640, 24 if draft else 40, int(os.environ.get('TH', 1)))
        np.savez(f'{WORK}/int/{n}.npz', **{k: v.astype(np.float16) for k, v in r.items()})
        print(f'{n:12s} {f:6d} faces {time.time() - t:5.1f}s  sun {r["sun"].mean():.3f}  art {r["art"].mean():.3f}', flush=True)
