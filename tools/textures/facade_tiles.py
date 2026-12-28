"""The 64 facade tiles (3.2 x 3.2 m window bays). Every function fills a Geo; painting and weathering follow in facade_post.py.

Edge rules so that neighbours of one style join: plaster styles keep the last ~10 cm at the left/right border flat (or carry
the same slab band), cladding and curtain-wall styles put a joint or half a mullion exactly on the border.
"""
import numpy as np
from facade_parts import *

TILES = {}


def tile(i, name, style, kind, **opt):
    def deco(f):
        TILES[i] = dict(i=i, name=name, style=style, kind=kind, f=f, opt=opt)
        return f
    return deco


# =================================================================== 0-7 bauhaus
@tile(0, 'bauhaus_blank', 'bauhaus', 'blank')
def t0(S):
    S.wall(0, W, 0, H, PL)


@tile(1, 'bauhaus_window', 'bauhaus', 'window')
def t1(S):
    x0, x1, z0, zb, z1 = 0.72, 2.48, 0.96, 2.28, 2.54
    S.wall(0, W, 0, H, PL, [(x0, x1, z0, z1)], depth=0.16)
    sbox(S, x0, x1, zb, z1, 0.03, ALU_W, 1)
    window(S, x0, x1, z0, zb, 0.115, ALU_W, 2)
    roller(S, x0, x1, z0, zb, 0.47, 0.055, PVC_W)
    content(S, x0, x1, z0, zb, 'curtain', col='#d9cdb4', cover=(0.30, 0.24))
    sill(S, x0, x1, z0)
    ledge(S, x0 - 0.14, x1 + 0.14, 2.63)


@tile(2, 'bauhaus_narrow_ac', 'bauhaus', 'window_ac')
def t2(S):
    x0, x1, z0, zb, z1 = 1.02, 2.06, 1.16, 2.30, 2.54
    S.wall(0, W, 0, H, PL, [(x0, x1, z0, z1)], depth=0.16)
    sbox(S, x0, x1, zb, z1, 0.03, ALU_W, 1)
    window(S, x0, x1, z0, zb, 0.115, ALU_W, 2)
    roller(S, x0, x1, z0, zb, 0.18, 0.055, PVC_W)
    content(S, x0, x1, z0, zb, 'sheer', col='#dedacb')
    sill(S, x0, x1, z0)
    ledge(S, x0 - 0.12, x1 + 0.12, 2.63)
    ac(S, 1.10, 0.40, pipe=(0.14, 0.30))


@tile(3, 'bauhaus_ribbon', 'bauhaus', 'window_wide')
def t3(S):
    x0, x1, z0, zb, z1 = 0.13, 3.07, 1.02, 2.26, 2.50
    S.wall(0, W, 0, H, PL, [(x0, x1, z0, z1)], depth=0.17)
    sbox(S, x0, x1, zb, z1, 0.035, ALU_W, 1)
    m = (x0 + x1) / 2
    S.box(m - 0.055, m + 0.055, z0, z1, 0.02, 0.17, PLD, 0.006)
    for a, b, f in ((x0, m - 0.055, 0.34), (m + 0.055, x1, 0.0)):
        window(S, a, b, z0, zb, 0.12, ALU_W, 2)
        roller(S, a, b, z0, zb, f, 0.06, PVC_W)
    content(S, x0, m, z0, zb, 'sheer', col='#e0dccf')
    content(S, m, x1, z0, zb, 'curtain', col='#b9a98a', cover=(0.16, 0.34))
    # sill and eyebrow run through: a continuous ribbon when repeated
    S.box(-0.01, W + 0.01, z0 - 0.045, z0, -0.06, 0.12, PLD, 0.007)
    S.hint('sill', x0=0.0, x1=W, z=z0 - 0.045, k=0.8)
    ledge(S, -0.01, W + 0.01, 2.585, 0.075, 0.16)


@tile(4, 'bauhaus_shutters_closed', 'bauhaus', 'window_closed')
def t4(S):
    x0, x1, z0, zb, z1 = 0.72, 2.48, 0.96, 2.28, 2.54
    S.wall(0, W, 0, H, PL, [(x0, x1, z0, z1)], depth=0.16)
    sbox(S, x0, x1, zb, z1, 0.03, ALU_W, 1)
    m = (x0 + x1) / 2
    window(S, x0, x1, z0, zb, 0.115, ALU_W, 2)
    roller(S, x0, x1, z0, zb, 0.965, 0.055, PVC_W)
    content(S, x0, x1, z0, zb, 'dark')
    sill(S, x0, x1, z0)
    ledge(S, x0 - 0.14, x1 + 0.14, 2.63)


@tile(5, 'bauhaus_balcony_back', 'bauhaus', 'balcony')
def t5(S):
    x0, x1, z0, zb, z1 = 0.36, 2.44, 0.035, 2.22, 2.48
    S.wall(0, W, 0, H, PL, [(x0, x1, z0, z1)], depth=0.16)
    S.box(-0.01, W + 0.01, 0, 0.09, -0.012, 0.0, M('#b9ad97', 0.4, 'stone'), 0.003)
    S.box(x0 - 0.02, x1 + 0.02, -0.01, z0, -0.03, 0.12, SILL, 0.005)
    sbox(S, x0, x1, zb, z1, 0.03, ALU_W, 1)
    window(S, x0, x1, z0, zb, 0.115, ALU_W, 2, 0.045, 0.060)
    roller(S, x0, x1, z0, zb, 0.12, 0.055, PVC_W)
    content(S, x0, x1, z0, zb, 'curtain', col='#cfc3a8', cover=(0.10, 0.36))
    lamp(S, 2.82, 2.06)
    S.box(2.74, 2.82, 0.95, 1.03, -0.012, 0, PVC_W, 0.003)
    cable(S, [(2.82, -0.008, 2.18), (2.82, -0.008, 2.72), (3.0, -0.008, 2.72)], 0.005, CABLE_W)


@tile(6, 'bauhaus_stairwell', 'bauhaus', 'stairwell')
def t6(S):
    x0, x1 = 1.06, 2.14
    # shallow recessed strip that runs through all floors
    for a, b in ((0, x0), (x1, W)):
        S.quad(a, b, 0, H, 0, PL)
    S.exz([(x0, 0), (x0 + 0.006, 0.006), (x0 + 0.006, 0.055)], 0, H, PL)
    S.exz([(x1, 0), (x1 - 0.006, 0.006), (x1 - 0.006, 0.055)], 0, H, PL)
    fr = M('#4a5350', 0.5, 'metal', var=0.02)
    holes = []
    for k in range(4):
        z = 0.14 + 0.8 * k
        holes.append((x0 + 0.085, x1 - 0.085, z, z + 0.50))
    S.wall(x0 + 0.006, x1 - 0.006, 0, H, PL, holes, y=0.055, depth=0.13)
    for h in holes:
        a, b, c, d = h
        S.frame(a, b, c, d, 0.028, 0.10, 0.17, fr, 0.003)
        mid = (a + b) / 2
        S.box(mid - 0.012, mid + 0.012, c, d, 0.105, 0.17, fr, 0.003)
        glass(S, a + 0.028, mid - 0.012, c + 0.028, d - 0.028, 0.14, M((0.16, 0.18, 0.185), 0.22, glass=0.75, light=0.85))
        glass(S, mid + 0.012, b - 0.028, c + 0.028, d - 0.028, 0.14, M((0.15, 0.17, 0.175), 0.22, glass=0.75, light=0.85))
        S.box(a - 0.03, b + 0.03, c - 0.030, c, 0.02, 0.12, SILL, 0.004)
        S.hint('sill', x0=a - 0.03, x1=b + 0.03, z=c - 0.03, k=0.55, L=0.26)


@tile(7, 'bauhaus_bathroom', 'bauhaus', 'window_small')
def t7(S):
    x0, x1, z0, z1 = 1.78, 2.42, 1.66, 2.24
    S.wall(0, W, 0, H, PL, [(x0, x1, z0, z1)], depth=0.15)
    S.frame(x0, x1, z0, z1, 0.035, 0.07, 0.15, ALU_W, 0.004)
    n = 6
    p = (z1 - z0 - 0.07) / n
    for i in range(n):  # glass jalousie
        z = z0 + 0.035 + i * p
        S.emit([(x0 + 0.035, 0.080, z), (x1 - 0.035, 0.080, z), (x1 - 0.035, 0.115, z + p * 0.96), (x0 + 0.035, 0.115, z + p * 0.96)], [(0, 1, 2, 3)], M((0.27, 0.30, 0.31), 0.25, glass=0.5, light=0.7))
    S.quad(x0, x1, z0, z1, 0.14, DARK)
    sill(S, x0, x1, z0)
    pipe_v(S, 0.92, -0.05, H + 0.05, 0.055, PVC_G)
    pipe_v(S, 1.20, -0.05, H + 0.05, 0.020, GALV, joints=(), clips=(0.62, 2.2), dirt=1.2)
    pipe(S, [(1.55, 0.05, 0.62), (1.55, -0.06, 0.62), (1.50, -0.080, 0.60), (1.10, -0.080, 0.47), (0.95, -0.080, 0.42)], 0.036, PVC_G, 14)
    S.tube([(1.02, -0.080, 0.445), (0.95, -0.080, 0.42)], 0.046, PVC_G, 14)
    vent(S, 2.10, 2.62, 0.17, 0.17)
    S.box(2.68, 2.78, 2.80, 2.92, -0.045, 0, PVC_W, 0.005)
    cable(S, [(2.73, -0.009, 2.80), (2.72, -0.009, 2.2), (2.73, -0.009, 1.46), (2.60, -0.009, 1.44), (2.45, 0.02, 1.45)], 0.0060, CABLE)


# =================================================================== 8-15 block (1950-70s, rough stucco, exposed slab band)
STUC = M((0.76, 0.745, 0.71), 0.95, 'plaster', paint=1)
BAND = M((0.70, 0.685, 0.65), 0.90, 'concrete', paint=1)


def block_wall(S, holes=(), depth=0.17):
    zb = 2.985
    S.wall(0, W, 0, zb, STUC, holes, depth=depth, bev=0.010)
    S.exx([(0.0, zb), (-0.012, zb + 0.012), (-0.012, H - 0.010), (0.0, H)], -0.001, W + 0.001, BAND, caps=False)
    S.hint('ledge', x0=0, x1=W, z=zb, t=0.2, k=0.35)


@tile(8, 'block_blank', 'block', 'blank')
def t8(S):
    block_wall(S)


@tile(9, 'block_window', 'block', 'window')
def t9(S):
    x0, x1, z0, zb, z1 = 0.80, 2.42, 1.00, 2.16, 2.40
    block_wall(S, [(x0, x1, z0, z1)])
    sbox(S, x0, x1, zb, z1, -0.035, PVC_Y, 2)
    window(S, x0, x1, z0, zb, 0.12, ALU_G, 2)
    roller(S, x0, x1, z0, zb, 0.28, 0.055, PVC_Y)
    content(S, x0, x1, z0, zb, 'curtain', col='#a8b0ad', cover=(0.42, 0.12))
    sill(S, x0, x1, z0, CONC_L, 0.06, 0.05, 0.06, 1.3)
    cable(S, [(0.42, 0.01, 2.984), (0.42, -0.012, 2.95), (0.43, -0.012, 2.30), (0.41, -0.012, 1.06), (0.56, -0.012, 1.03), (0.78, 0.02, 1.05)], 0.0062, CABLE)
    cable(S, [(0.48, 0.01, 2.984), (0.48, -0.012, 2.94), (0.62, -0.012, 2.60), (0.80, 0.02, 2.20)], 0.0052, CABLE_W, 0.03)


@tile(10, 'block_window_ac_laundry', 'block', 'window_ac')
def t10(S):
    x0, x1, z0, zb, z1 = 0.36, 1.84, 1.04, 2.18, 2.42
    block_wall(S, [(x0, x1, z0, z1)])
    sbox(S, x0, x1, zb, z1, -0.03, PVC_W, 2)
    window(S, x0, x1, z0, zb, 0.12, ALU_G, 2)
    roller(S, x0, x1, z0, zb, 0.40, 0.055, PVC_W)
    content(S, x0, x1, z0, zb, 'dark')
    sill(S, x0, x1, z0, CONC_L, 0.05, 0.05, 0.05, 1.2)
    ac(S, 2.10, 1.10, pipe=(0.10, 0.28), stain=1.3)
    lines(S, 0.24, 1.96, 0.90, 0.46, 4)
    cloth(S, 0.31, 0.66, 0.895, 0.30, -0.42, '#d9d5c9', 1, None, 0.012)
    shirt(S, 0.98, 0.895, -0.40, '#7f9bb0', 4, 0.36, 0.52)
    cloth(S, 1.27, 1.50, 0.895, 0.34, -0.42, '#b0695a', 7, ('#d8c9b8', 0.05, 'z'), 0.010)
    cloth(S, 1.53, 1.90, 0.895, 0.42, -0.30, '#e2ded2', 9, ('#a9bcc6', 0.045, 'x'), 0.013)
    cloth(S, 0.62, 0.92, 0.895, 0.52, -0.22, '#56606a', 11, None, 0.012)


@tile(11, 'block_window_wide', 'block', 'window_wide')
def t11(S):
    x0, x1, z0, zb, z1 = 0.30, 2.90, 0.98, 2.16, 2.40
    block_wall(S, [(x0, x1, z0, z1)])
    m = 1.62
    S.box(m - 0.03, m + 0.03, z0, zb, 0.03, 0.17, ALU_G, 0.004)
    sbox(S, x0, m, zb, z1, -0.03, PVC_W, 2)
    sbox(S, m, x1, zb, z1, -0.03, PVC_W, 2)
    window(S, x0, m - 0.03, z0, zb, 0.12, ALU_G, 2)
    window(S, m + 0.03, x1, z0, zb, 0.12, ALU_G, 2)
    roller(S, x0, m - 0.03, z0, zb, 0.72, 0.055, PVC_W)
    roller(S, m + 0.03, x1, z0, zb, 0.12, 0.055, PVC_W)
    content(S, x0, m, z0, zb, 'dark')
    content(S, m, x1, z0, zb, 'curtain', col='#c9b48c', cover=(0.22, 0.30))
    sill(S, x0, x1, z0, CONC_L, 0.06, 0.05, 0.06, 1.2)
    planter(S, 1.80, 2.78, z0 - 0.04, -0.23, 0.18, 0.16, plant='#55713a', bloom='#b8324a', height=0.26, seed=5)
    for x in (1.92, 2.62):
        S.box(x, x + 0.02, z0 - 0.09, z0 - 0.04, -0.22, 0, GALV, 0.002)
    S.hint('drip', x=2.3, z=z0 - 0.06, L=0.6, k=0.5)


@tile(12, 'block_shutters_closed', 'block', 'window_closed')
def t12(S):
    x0, x1, z0, zb, z1 = 0.66, 2.50, 0.98, 2.16, 2.40
    block_wall(S, [(x0, x1, z0, z1)])
    sbox(S, x0, x1, zb, z1, -0.035, PVC_Y, 2)
    m = (x0 + x1) / 2
    window(S, x0, x1, z0, zb, 0.12, ALU_G, 2)
    S.box(m - 0.02, m + 0.02, z0, zb, 0.035, 0.09, PVC_Y, 0.004)
    roller(S, x0, m - 0.018, z0, zb, 0.985, 0.055, PVC_Y)
    roller(S, m + 0.018, x1, z0, zb, 0.90, 0.055, PVC_Y)
    content(S, x0, x1, z0, zb, 'dark')
    sill(S, x0, x1, z0, CONC_L, 0.06, 0.05, 0.06, 1.4)
    cable(S, [(2.78, 0.01, 2.984), (2.78, -0.012, 2.95), (2.80, -0.012, 1.7), (2.79, -0.012, 0.62)], 0.0062, CABLE)
    cable(S, [(2.79, -0.012, 0.62), (2.2, -0.012, 0.66), (1.2, -0.012, 0.64), (0.4, -0.012, 0.66), (0.38, -0.012, 0.34)], 0.0055, CABLE, 0.012)
    S.box(0.33, 0.43, 0.22, 0.35, -0.05, 0, PVC_G, 0.005)
    S.box(2.70, 2.84, 1.52, 1.72, -0.06, 0, PVC_G, 0.006)


@tile(13, 'block_balcony_enclosed', 'block', 'balcony')
def t13(S):
    x0, x1, z0, z1 = 0.11, 3.09, 0.98, 2.66
    zb = 2.985
    S.wall(0, W, 0, zb, STUC, [(x0, x1, z0, z1)], depth=0.20, bev=0.010)
    S.exx([(0.0, zb), (-0.012, zb + 0.012), (-0.012, H - 0.010), (0.0, H)], -0.001, W + 0.001, BAND, caps=False)
    S.box(x0 - 0.05, x1 + 0.05, z0 - 0.055, z0, -0.035, 0.16, CONC_L, 0.007)
    S.hint('sill', x0=x0 - 0.05, x1=x1 + 0.05, z=z0 - 0.055, k=1.3)
    fr = M('#d3cbb6', 0.5, 'plastic', var=0.02)
    S.frame(x0, x1, z0, z1, 0.045, 0.01, 0.20, ALU_G, 0.004)
    # four sliding louvre panels on two tracks, one pushed behind its neighbour
    pw = (x1 - x0 - 0.09) / 4
    a0 = x0 + 0.045
    pos = [(0, 0.030, PVC_W), (1, 0.075, PVC_Y), (2.42, 0.030, PVC_W), (3, 0.075, PVC_W)]
    for k, y, m in pos:
        a = a0 + k * pw
        b = a + pw + 0.015
        b = min(b, x1 - 0.045)
        S.frame(a, b, z0 + 0.045, z1 - 0.045, 0.045, y, y + 0.04, m, 0.004)
        zm = (z0 + z1) / 2
        S.box(a + 0.045, b - 0.045, zm - 0.02, zm + 0.02, y, y + 0.04, m, 0.004)
        for lo, hi in ((z0 + 0.09, zm - 0.02), (zm + 0.02, z1 - 0.09)):
            louvres(S, a + 0.045, b - 0.045, lo, hi, y + 0.006, m, 0.052, 0.026, 0.006, True, 0.12)
    # gap: interior of the enclosed balcony, glass behind
    ga, gb = a0 + 2 * pw + 0.015, a0 + 2.42 * pw
    S.quad(ga, gb, z0 + 0.045, z1 - 0.045, 0.14, G_CLEAR)
    content(S, ga - 0.4, gb + 0.2, z0, z1, 'dark')
    S.box(0.4, 0.44, 0.10, 0.16, -0.05, 0, GALV, 0.003)
    S.tube([(0.42, 0.02, 0.10), (0.42, -0.07, 0.09)], 0.022, GALV, 10)
    S.hint('drip', x=0.42, z=0.09, L=0.09, k=1.0)


@tile(14, 'block_stairwell_screen', 'block', 'stairwell')
def t14(S):
    n, k = 6, 9
    p = 0.30
    x0, z0 = 0.70, 0.14
    x1, z1 = x0 + n * p, z0 + k * p
    zb = 2.985
    S.wall(0, W, 0, zb, STUC, [(x0, x1, z0, z1)], depth=0.22, bev=0.010)
    S.exx([(0.0, zb), (-0.012, zb + 0.012), (-0.012, H - 0.010), (0.0, H)], -0.001, W + 0.001, BAND, caps=False)
    m = M('#b1ab9e', 0.9, 'concrete', paint=0.35, var=0.05)
    S.quad(x0, x1, z0, z1, 0.75, M((0.02, 0.019, 0.018), 0.95, light=0.55))
    y0, y1 = 0.025, 0.145
    for i in range(n):
        for j in range(k):
            a, c = x0 + i * p, z0 + j * p
            S.frame(a + 0.002, a + p - 0.002, c + 0.002, c + p - 0.002, 0.026, y0, y1, m, 0.005)
            cx, cz = a + p / 2, c + p / 2
            # quarter arcs from corner to corner: a rounded star when four blocks meet
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                t = np.linspace(0, np.pi / 2, 7)
                R0, R1 = 0.098, 0.124
                ox, oz = cx + sx * (p / 2 - 0.002), cz + sz * (p / 2 - 0.002)
                xi, zi = ox - sx * R0 * np.cos(t), oz - sz * R0 * np.sin(t)
                xo, zo = ox - sx * R1 * np.cos(t), oz - sz * R1 * np.sin(t)
                v = [(q, y, r) for y, (X, Z) in ((y0 + 0.012, (xi, zi)), (y0 + 0.012, (xo, zo)), (y1, (xi, zi)), (y1, (xo, zo))) for q, r in zip(X, Z)]
                q = np.arange(6)
                S.emit(v, np.concatenate([np.stack([q, q + 1, q + 8, q + 7], 1), np.stack([q, q + 1, q + 15, q + 14], 1), np.stack([q + 7, q + 8, q + 22, q + 21], 1)]), m)
    S.box(x0 - 0.05, x1 + 0.05, z0 - 0.05, z0, -0.05, 0.1, CONC_L, 0.007)
    S.hint('sill', x0=x0 - 0.05, x1=x1 + 0.05, z=z0 - 0.05, k=0.8, L=0.09)


@tile(15, 'block_small_windows', 'block', 'window_small')
def t15(S):
    a = (0.34, 1.20, 1.18, 2.12)
    b = (2.10, 2.62, 1.62, 2.12)
    block_wall(S, [a, b])
    window(S, *a, 0.11, ALU_G, 2)
    content(S, *a, 'blind', col='#d6cfba', cover=0.45)
    bars(S, a[0] + 0.02, a[1] - 0.02, a[2] + 0.03, a[3] - 0.03, -0.03, nx=8)
    sill(S, a[0], a[1], a[2], CONC_L, 0.05, 0.05, 0.05, 1.2)
    S.frame(*b, 0.035, 0.08, 0.17, ALU_G, 0.004)
    n = 5
    p = (b[3] - b[2] - 0.07) / n
    for i in range(n):
        z = b[2] + 0.035 + i * p
        S.emit([(b[0] + 0.035, 0.09, z), (b[1] - 0.035, 0.09, z), (b[1] - 0.035, 0.125, z + p * 0.96), (b[0] + 0.035, 0.125, z + p * 0.96)], [(0, 1, 2, 3)], M((0.27, 0.30, 0.31), 0.25, glass=0.5, light=0.6))
    S.quad(b[0], b[1], b[2], b[3], 0.15, DARK)
    sill(S, b[0], b[1], b[2], CONC_L, 0.05, 0.045, 0.04, 1.1)
    pipe_v(S, 1.52, -0.05, H + 0.05, 0.056, PVC_G, dirt=1.2)
    pipe_v(S, 1.78, -0.05, H + 0.05, 0.056, M('#8f8a80', 0.7, 'metal', var=0.02), joints=(0.7, 2.3), clips=(0.35, 1.9), dirt=1.5)
    pipe(S, [(2.30, 0.05, 0.86), (2.30, -0.055, 0.86), (2.24, -0.082, 0.84), (1.96, -0.082, 0.74), (1.80, -0.082, 0.68)], 0.036, PVC_G, 14)
    gas = M('#b9a24e', 0.55, 'metal', var=0.02)
    pipe(S, [(0.16, -0.022, -0.02), (0.16, -0.022, 1.02), (0.17, -0.022, 1.04), (0.60, -0.022, 1.045), (0.62, 0.02, 1.046)], 0.013, gas, 8)
    pipe(S, [(0.16, -0.022, 1.02), (0.16, -0.022, H + 0.02)], 0.013, gas, 8)
    vent(S, 0.80, 2.44, 0.24, 0.20)
    vent(S, 2.36, 2.42, 0.16, 0.16)
    cable(S, [(2.86, 0.01, 2.984), (2.86, -0.012, 2.95), (2.87, -0.012, 1.90), (2.80, -0.012, 1.86), (2.60, 0.02, 1.87)], 0.0060, CABLE)


# =================================================================== 16-21 modern (renovated / new, crisp)
PLM = M((0.82, 0.81, 0.79), 0.86, 'plaster', paint=1)


def modern_wall(S, holes=(), depth=0.2):
    """fine render with a metal movement joint at every floor"""
    S.wall(0, W, 0.012, H - 0.012, PLM, holes, depth=depth, bev=0.004)
    for a, b in ((-0.001, 0.012), (H - 0.012, H + 0.001)):
        S.quad(0, W, a, b, 0.012, M((0.20, 0.195, 0.185), 0.6, 'metal'))
    S.quad(0, W, 0.0, 0.012, 0.0125, M((0.20, 0.195, 0.185), 0.6, 'metal'))


@tile(16, 'modern_blank', 'modern', 'blank')
def t16(S):
    modern_wall(S)


@tile(17, 'modern_tall_window', 'modern', 'window')
def t17(S):
    x0, x1, z0, z1 = 0.84, 2.36, 0.22, 2.84
    modern_wall(S, [(x0, x1, z0, z1)], 0.24)
    S.frame(x0 - 0.035, x1 + 0.035, z0 - 0.035, z1 + 0.035, 0.045, -0.045, 0.24, ALU_D, 0.003)
    a, b, c, d = x0 + 0.01, x1 - 0.01, z0 + 0.01, z1 - 0.01
    m = a + (b - a) * 0.40
    S.frame(a, b, c, d, 0.04, 0.15, 0.23, ALU_D, 0.003)
    S.box(m - 0.03, m + 0.03, c, d, 0.145, 0.23, ALU_D, 0.003)
    S.box(m + 0.03, b - 0.04, c + 0.78, c + 0.83, 0.15, 0.23, ALU_D, 0.003)
    glass(S, a + 0.04, m - 0.03, c + 0.04, d - 0.04, 0.19)
    glass(S, m + 0.03, b - 0.04, c + 0.04, c + 0.78, 0.19)
    glass(S, m + 0.03, b - 0.04, c + 0.83, d - 0.04, 0.19)
    content(S, x0, x1, z0, z1, 'sheer', col='#e4e1d8', cover=0.62)
    S.hint('sill', x0=x0 - 0.03, x1=x1 + 0.03, z=z0 - 0.035, k=0.35)


@tile(18, 'modern_timber_shutters', 'modern', 'window_closed')
def t18(S):
    x0, x1, z0, z1 = 0.36, 2.84, 0.24, 2.72
    modern_wall(S, [(x0, x1, z0, z1)], 0.26)
    window(S, x0, x1, z0, z1, 0.18, ALU_D, 2, 0.045, 0.045)
    content(S, x0, x1, z0, z1, 'dark')
    wd = M('#9a7350', 0.62, 'woodh', var=0.07)
    wv = M('#8f6a49', 0.62, 'woodv', var=0.04)
    for a, b, y in ((0.30, 1.50, -0.055), (1.86, 2.90, -0.100)):
        S.frame(a, b, z0 - 0.02, z1 + 0.02, 0.055, y, y + 0.045, wv, 0.004)
        n = int((z1 - z0 - 0.07) / 0.062)
        p = (z1 - z0 - 0.07) / n
        for i in range(n):
            z = z0 + 0.035 + i * p
            S.box(a + 0.055, b - 0.055, z + 0.009, z + p - 0.009, y + 0.006, y + 0.034, wd, 0.004)
        mid = (a + b) / 2
        S.box(mid - 0.02, mid + 0.02, z0, z1, y + 0.030, y + 0.05, wv, 0.003)
    for z in (z0 - 0.055, z1 + 0.02):
        S.box(0.20, 3.00, z, z + 0.035, -0.115, 0.0, ALU_D, 0.004)
    S.hint('sill', x0=0.2, x1=3.0, z=z0 - 0.055, k=0.4)


@tile(19, 'modern_glass_door', 'modern', 'balcony')
def t19(S):
    x0, x1, z0, z1 = 0.20, 3.00, 0.030, 2.72
    modern_wall(S, [(x0, x1, z0, z1)], 0.20)
    window(S, x0, x1, z0, z1, 0.13, ALU_D, 3, 0.035, 0.034)
    S.box(x0, x1, 0.012, z0, -0.02, 0.14, ALU_G, 0.003)
    content(S, x0, x1, z0, z1, 'sheer', col='#e6e3da', cover=0.38, side='l')


@tile(20, 'modern_slot_window', 'modern', 'window_small')
def t20(S):
    x0, x1, z0, z1 = 1.30, 1.92, 0.34, 2.84
    modern_wall(S, [(x0, x1, z0, z1)], 0.30)
    S.quad(x0, x1, z0, z0 + 0.001, 0.0, ALU_G)
    # one splayed jamb
    S.emit([(x0 - 0.0, 0.004, z0), (x0 + 0.11, 0.24, z0), (x0 + 0.11, 0.24, z1), (x0 - 0.0, 0.004, z1)], [(0, 1, 2, 3)], PLM)
    a = x0 + 0.11
    S.frame(a, x1, z0, z1, 0.038, 0.20, 0.29, ALU_D, 0.003)
    S.box(a + 0.038, x1 - 0.038, 2.04, 2.08, 0.205, 0.29, ALU_D, 0.003)
    glass(S, a + 0.038, x1 - 0.038, z0 + 0.038, 2.04, 0.245)
    glass(S, a + 0.038, x1 - 0.038, 2.08, z1 - 0.038, 0.245)
    content(S, a, x1, z0, z1, 'blind', col='#d8d5cb', cover=0.30)
    S.box(x0 - 0.02, x1 + 0.02, z0 - 0.020, z0, -0.035, 0.2, ALU_G, 0.003)
    S.hint('sill', x0=x0 - 0.02, x1=x1 + 0.02, z=z0 - 0.02, k=0.4)


@tile(21, 'modern_metal_shutters', 'modern', 'window_closed')
def t21(S):
    x0, x1, z0, z1 = 0.40, 2.80, 0.14, 2.84
    modern_wall(S, [(x0, x1, z0, z1)], 0.22)
    m = M('#b9b2a4', 0.40, 'metal', var=0.012)
    S.quad(x0, x1, z0, z1, 0.20, DARK)
    n = 4
    p = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * p, x0 + (i + 1) * p
        y = 0.02 if i % 2 == 0 else 0.05
        ya, yb = (0.015, 0.060) if i % 2 == 0 else (0.060, 0.015)
        r = 0.045
        # folded leaf: slightly angled plane with a rim and a field of punched holes (painted as a decal pattern)
        S.emit([(a + 0.004, ya, z0 + 0.01), (b - 0.004, yb, z0 + 0.01), (b - 0.004, yb, z1 - 0.01), (a + 0.004, ya, z1 - 0.01)], [(0, 1, 2, 3)], m)
        for (u0, u1, c0, c1) in ((a + 0.004, a + r, z0 + 0.01, z1 - 0.01), (b - r, b - 0.004, z0 + 0.01, z1 - 0.01), (a + r, b - r, z0 + 0.01, z0 + 0.06), (a + r, b - r, z1 - 0.06, z1 - 0.01), (a + r, b - r, 1.45, 1.50)):
            f = lambda q: ya + (yb - ya) * (q - a) / p
            S.box(u0, u1, c0, c1, f((u0 + u1) / 2) - 0.012, f((u0 + u1) / 2) + 0.02, m, 0.003)
        S.hint('perf', x0=a + r + 0.02, x1=b - r - 0.02, z0=z0 + 0.09, z1=1.42)
        S.hint('perf', x0=a + r + 0.02, x1=b - r - 0.02, z0=1.53, z1=z1 - 0.09)
    S.box(x0 - 0.02, x1 + 0.02, z0 - 0.03, z0, -0.03, 0.1, ALU_G, 0.003)
    S.box(x0 - 0.02, x1 + 0.02, z1, z1 + 0.03, -0.03, 0.1, ALU_G, 0.003)
    S.hint('sill', x0=x0 - 0.02, x1=x1 + 0.02, z=z0 - 0.03, k=0.4, L=0.10)


# =================================================================== 22-26 office (1970-90s)
PREC = M('#bdb5a5', 0.90, 'concrete', paint=0.25, var=0.015)
JOINT = M('#4a4640', 0.95)


def precast(S, x0, x1, z0, z1, y0=0.0, m=PREC, edge=0.006, bev=0.014):
    S.box(x0 + edge, x1 - edge, z0 + edge, z1 - edge, y0, y0 + 0.12, m, bev)
    S.quad(x0, x1, z0, z1, y0 + 0.03, JOINT)


@tile(22, 'office_ribbon', 'office', 'window_wide')
def t22(S):
    z0, z1 = 0.98, 2.62
    precast(S, 0, W, 0, z0)
    precast(S, 0, W, z1, H)
    # horizontal grooves in the spandrel
    for z in (0.30, 0.64):
        S.box(0.006, W - 0.006, z, z + 0.022, -0.0005, 0.02, M('#8a8377', 0.95, 'concrete'), 0.001)
    S.box(-0.01, W + 0.01, z0 - 0.02, z0 + 0.012, -0.03, 0.25, ALU_BR, 0.004)
    S.hint('sill', x0=0, x1=W, z=z0 - 0.02, k=0.9)
    S.box(-0.01, W + 0.01, z1 - 0.012, z1 + 0.01, 0.0, 0.25, PREC, 0.004)
    y = 0.20
    fr = ALU_BR
    xs = np.linspace(0, W, 5)
    for i in range(4):
        a, b = xs[i], xs[i + 1]
        if i == 1:
            S.frame(a + 0.022, b - 0.022, z0 + 0.03, z1 - 0.03, 0.045, y - 0.015, y + 0.04, fr, 0.004)
        glass(S, a, b, z0, z1, y + 0.02, M((0.030, 0.034, 0.036), 0.06, glass=1, light=1))
    for x in xs:
        S.box(x - 0.024, x + 0.024, z0, z1, y - 0.03, y + 0.05, fr, 0.004)
    for z in (z0 + 0.018, z1 - 0.018):
        S.box(0, W, z - 0.022, z + 0.022, y - 0.025, y + 0.05, fr, 0.004)
    content(S, 0, 1.6, z0, z1, 'venetian', col='#cfc9ba', cover=0.55)
    content(S, 1.6, 2.4, z0, z1, 'venetian', col='#cfc9ba', cover=1.0)
    content(S, 2.4, 3.2, z0, z1, 'venetian', col='#cfc9ba', cover=0.28)


@tile(23, 'office_fins', 'office', 'window')
def t23(S):
    d = 0.42
    fin = M('#c2baa9', 0.9, 'concrete', paint=0.25, var=0.015)
    y = d
    S.quad(0, W, 0, H, y + 0.05, DARK)
    for i in range(2):
        a, b = i * 1.6, (i + 1) * 1.6
        window(S, a + 0.05, b - 0.05, 0.62, 2.86, y - 0.02, ALU_BR, 2, 0.04, 0.035)
        content(S, a + 0.05, b - 0.05, 0.62, 2.86, 'vertical' if i == 0 else 'dark', col='#c8c0ad', cover=0.75)
        S.box(a, b, 0.10, 0.63, y - 0.04, y + 0.05, M('#8f8778', 0.9, 'concrete', var=0.02), 0.006)
    # slab edge and fins, tapered, half a fin at each border
    S.box(-0.01, W + 0.01, -0.12, 0.13, 0.02, d, fin, 0.012)
    S.box(-0.01, W + 0.01, H - 0.12, H + 0.13, 0.02, d, fin, 0.012)
    S.box(-0.01, W + 0.01, 2.86, H, y - 0.10, y + 0.04, fin, 0.01)
    for x in (0.0, 1.6):                       # the fin on the right border comes from the instanced neighbour
        w0, w1 = 0.062, 0.095
        S.exz([(x - w1, d), (x - w0, 0.014), (x - w0 + 0.014, 0.0), (x + w0 - 0.014, 0.0), (x + w0, 0.014), (x + w1, d)], -0.1, H + 0.1, fin)
    S.hint('ledge', x0=0, x1=W, z=0.0, t=0.13, k=0.8)
    S.hint('streaks', x0=0, x1=W, z=H, L=2.6, k=0.55)


@tile(24, 'office_stone_blank', 'office', 'blank')
def t24(S):
    st = M('#cfc4aa', 0.72, 'stone', paint=0.25, var=0.035)
    xs = np.linspace(0, W, 5)
    zs = np.linspace(0, H, 6)
    slabs(S, xs, zs, st, 0.0, 0.03, 0.007, 0.003)


@tile(25, 'office_bronze_curtain', 'office', 'curtain')
def t25(S):
    g = M((0.050, 0.038, 0.026), 0.06, glass=1, light=0.95)
    sp = M((0.060, 0.044, 0.030), 0.16, glass=0.75, light=0)
    xs = np.linspace(0, W, 4)
    cwall(S, xs, [0, 0.92, 1.30, H], ALU_BR, g, 0.060, 0.055, 0.0, 0.055, (0,), sp, 0.0035)
    a, b = xs[1], xs[2]
    S.frame(a + 0.03, b - 0.03, 1.33, H - 0.03, 0.045, -0.012, 0.03, ALU_BR, 0.004)
    content(S, xs[0], xs[1], 0.92, H, 'vertical', col='#b9a98a', cover=0.9)
    content(S, xs[1], xs[2], 0.92, H, 'dark')
    content(S, xs[2], xs[3], 0.92, H, 'vertical', col='#b9a98a', cover=0.55)
    S.hint('streaks', x0=0, x1=W, z=0.92, L=0.9, k=0.4)


@tile(26, 'office_split_ac', 'office', 'window_ac')
def t26(S):
    x0, x1, z0, z1 = 0.16, 2.06, 0.98, 2.44
    S.wall(0.006, W - 0.006, 0.006, H - 0.006, PREC, [(x0, x1, z0, z1)], depth=0.18, bev=0.012)
    S.frame(-0.03, W + 0.03, -0.03, H + 0.03, 0.036, 0.012, 0.03, JOINT, 0.001)
    window(S, x0, x1, z0, z1, 0.12, ALU_BR, 3, 0.045, 0.040, M((0.030, 0.034, 0.036), 0.06, glass=1, light=1))
    content(S, x0, x1, z0, z1, 'venetian', col='#c9c1ae', cover=0.42)
    S.box(x0 - 0.04, x1 + 0.04, z0 - 0.05, z0, -0.05, 0.14, CONC_L, 0.006)
    S.hint('sill', x0=x0 - 0.04, x1=x1 + 0.04, z=z0 - 0.05, k=1.0)
    ac(S, 2.28, 1.66, 0.76, 0.54, pipe=None, stain=0.9)
    ac(S, 2.28, 0.74, 0.76, 0.54, pipe=None, stain=1.2)
    for k, x in enumerate((2.185, 2.215, 2.24)):
        S.tube([(x, 0.03, 0.17), (x, -0.02, 0.18), (x, -0.03, 0.21), (x, -0.03, 1.0), (x, -0.03, 2.60), (x + 0.02, -0.02, 2.66), (x + 0.05, 0.03, 2.68)], 0.012 if k < 2 else 0.006, M('#d0cabb', 0.7, 'fabric') if k < 2 else CABLE, 8)
    for z in (0.3, 1.45, 2.4):
        S.box(2.165, 2.26, z, z + 0.02, -0.047, 0, GALV, 0.003)


# =================================================================== 27-32 glass towers
def tower(S, g, sp, fr, n=2, zs=(0, 0.62, H), span=(0,), mw=0.05, mt=0.045, cap=0.05, tilt=0.0026):
    cwall(S, np.linspace(0, W, n + 1), list(zs), fr, g, mw, mt, 0.0, cap, span, sp, tilt)


@tile(27, 'glass_blue', 'glass', 'curtain')
def t27(S):
    tower(S, M((0.022, 0.043, 0.066), 0.05, glass=1, light=0.9), M((0.036, 0.068, 0.100), 0.10, glass=0.8), M('#8f989f', 0.38, 'metal'), 2, (0, 0.72, H))
    content(S, 0, 1.6, 0.72, H, 'roller', col='#a3abae', cover=0.18)
    content(S, 1.6, W, 0.72, H, 'dark')


@tile(28, 'glass_grey', 'glass', 'curtain')
def t28(S):
    fr = M('#aeb0ae', 0.36, 'metal')
    tower(S, M((0.036, 0.042, 0.046), 0.05, glass=1, light=0.9), M((0.085, 0.092, 0.095), 0.14, glass=0.7), fr, 3, (0, 0.50, 1.02, H), (0,), 0.052, 0.045)
    x = np.linspace(0, W, 4)
    S.frame(x[1] + 0.026, x[2] - 0.026, 1.045, H - 0.024, 0.038, -0.018, 0.03, fr, 0.003)
    content(S, x[0], x[1], 0.5, H, 'roller', col='#a9acab', cover=0.24)
    content(S, x[1], x[2], 0.5, H, 'dark')
    content(S, x[2], x[3], 0.5, H, 'roller', col='#a9acab', cover=0.46)


@tile(29, 'glass_dark', 'glass', 'curtain')
def t29(S):
    g = M((0.012, 0.014, 0.017), 0.045, glass=1, light=0.8)
    k = M((0.010, 0.010, 0.011), 0.5)
    xs = [0, 1.6, W]
    zs = [0, 0.80, H]
    for i in range(2):
        for j in range(2):
            glass(S, xs[i] + 0.010, xs[i + 1] - 0.010, zs[j] + 0.010, zs[j + 1] - 0.010, 0.0, g if j else M((0.014, 0.016, 0.019), 0.07, glass=0.9), 0.0024)
    S.quad(0, W, 0, H, 0.012, k)
    content(S, 0, 1.6, 0.8, H, 'dark')
    content(S, 1.6, W, 0.8, H, 'roller', col='#6d6f70', cover=0.25)


@tile(30, 'glass_fins', 'glass', 'curtain')
def t30(S):
    fr = M('#8f9294', 0.40, 'metal')
    fin = M('#d6d5cf', 0.40, 'metal', var=0.01)
    tower(S, M((0.028, 0.038, 0.044), 0.05, glass=1, light=0.9), M((0.055, 0.064, 0.068), 0.12, glass=0.75), fr, 4, (0, 0.55, H), (0,), 0.035, 0.040, 0.02)
    for x in np.linspace(0, W, 5):
        S.box(x - 0.028, x + 0.028, -0.05, H + 0.05, -0.27, 0.0, fin, 0.006)
        for z in (0.55, 2.0):
            S.box(x - 0.040, x + 0.040, z - 0.05, z + 0.05, -0.05, 0.0, fr, 0.004)
    content(S, 0, 0.8, 0.55, H, 'roller', col='#a7abaa', cover=0.38)
    content(S, 0.8, 2.4, 0.55, H, 'dark')
    content(S, 2.4, W, 0.55, H, 'roller', col='#a7abaa', cover=0.14)


@tile(31, 'glass_residential', 'glass', 'balcony')
def t31(S):
    band = M((0.80, 0.80, 0.785), 0.55, 'metal', paint=0.6)
    S.box(-0.01, W + 0.01, -0.05, 0.36, -0.10, 0.1, band, 0.008)
    S.box(1.597, 1.603, 0.0, 0.36, -0.102, 0, M('#6d6b66', 0.8), 0.001)
    S.box(-0.003, 0.003, 0.0, 0.36, -0.102, 0, M('#6d6b66', 0.8), 0.001)
    S.box(W - 0.003, W + 0.003, 0.0, 0.36, -0.102, 0, M('#6d6b66', 0.8), 0.001)
    fr = M('#dcdbd6', 0.4, 'metal')
    g = M((0.032, 0.042, 0.048), 0.05, glass=1, light=1)
    xs = np.linspace(0, W, 5)
    for i in range(4):
        glass(S, xs[i], xs[i + 1], 0.36, H, 0.03, g)
    for i, x in enumerate(xs):
        S.box(x - 0.028, x + 0.028, 0.36, H, -0.01, 0.05, fr, 0.004)
    S.box(0, W, 0.36, 0.42, -0.012, 0.05, fr, 0.004)
    S.box(0, W, H - 0.075, H, -0.012, 0.05, fr, 0.004)
    S.frame(xs[1] + 0.028, xs[2] - 0.028, 0.42, H - 0.075, 0.045, -0.02, 0.04, fr, 0.004)
    # glass balustrade fixing rail
    S.box(0, W, 1.36, 1.40, -0.055, -0.02, ALU_G, 0.004)
    content(S, 0, 1.6, 0.36, H, 'curtain', col='#ddd8cb', cover=(0.45, 0.0))
    content(S, 1.6, W, 0.36, H, 'curtain', col='#cbbfa6', cover=(0.0, 0.40))
    S.hint('streaks', x0=0, x1=W, z=0.36, L=0.36, k=0.5)


@tile(32, 'glass_panel_blank', 'glass', 'blank')
def t32(S):
    m = M((0.79, 0.79, 0.775), 0.42, 'metal', paint=0.6, var=0.008)
    S.quad(0, W, 0, H, 0.02, M((0.06, 0.06, 0.06), 0.9))
    for i in range(2):
        for j in range(4):
            S.box(i * 1.6 + 0.006, (i + 1) * 1.6 - 0.006, j * 0.8 + 0.006, (j + 1) * 0.8 - 0.006, 0, 0.03, m, 0.005)


# =================================================================== 33-34 grid tower
def grid(S, v):
    m = M((0.80, 0.80, 0.785), 0.45, 'metal', paint=0.6, var=0.006)
    p = 1.6
    w = 0.235
    d = 0.30
    holes = [(i * p + w, (i + 1) * p - w, j * p + w, (j + 1) * p - w) for i in range(2) for j in range(2)]
    S.wall(0, W, 0, H, m, holes, depth=d, bev=0.012)
    k = M((0.12, 0.12, 0.12), 0.8)
    # panel joints on the grid members
    for q in (0.0, p, W):
        S.box(q - 0.004, q + 0.004, 0, H, -0.001, 0.004, k, 0.0005)
        S.box(0, W, q - 0.004, q + 0.004, -0.001, 0.004, k, 0.0005)
    fr = M('#5b5f63', 0.42, 'metal')
    for n, (a, b, c, e) in enumerate(holes):
        S.frame(a, b, c, e, 0.04, d - 0.07, d, fr, 0.004)
        g = M((0.020, 0.030, 0.038), 0.05, glass=1, light=1)
        if v == 1 and n in (1, 2):
            S.box((a + b) / 2 - 0.015, (a + b) / 2 + 0.015, c, e, d - 0.065, d, fr, 0.003)
        glass(S, a + 0.04, b - 0.04, c + 0.04, e - 0.04, d - 0.02, g, 0.003)
        if v == 0:
            kind = [('dark', 0), ('roller', 0.30), ('roller', 0.55), ('dark', 0)][n]
        else:
            kind = [('roller', 1.0), ('dark', 0), ('venetian', 0.7), ('dark', 0)][n]
        content(S, a, b, c, e, kind[0], col='#d2d1cb', cover=kind[1])
        S.hint('sill', x0=a, x1=b, z=c - 0.004, k=0.55, L=0.42)


@tile(33, 'grid_a', 'grid', 'window')
def t33(S):
    grid(S, 0)


@tile(34, 'grid_b', 'grid', 'window')
def t34(S):
    grid(S, 1)


# =================================================================== 35-38 stone house
LIME = M((0.80, 0.775, 0.72), 0.95, 'plaster', paint=1)
QUO = M('#c8b38c', 0.90, 'stone', var=0.055)


def stone_wall(S, holes=(), depth=0.22):
    """lime plaster; low sandstone string course at floor level that runs through"""
    S.wall(0, W, 0.17, H, LIME, holes, depth=depth, bev=0.012)
    n = 5
    for i in range(n):
        a, b = i * W / n, (i + 1) * W / n
        S.box(a + 0.003, b - 0.003, 0.004, 0.168, -0.028, 0.02, QUO, 0.012)
    S.quad(0, W, 0, 0.18, 0.0, M('#8f7f62', 0.95, 'stone'))
    S.hint('ledge', x0=0, x1=W, z=0.0, t=0.17, k=0.5)


def quoins(S, x, z0, z1, side, y=-0.022, long=0.30, short=0.17, h=0.245):
    """long-and-short work along a jamb; side -1: stones extend to the left of x"""
    n = max(1, int(round((z1 - z0) / h)))
    p = (z1 - z0) / n
    for i in range(n):
        w = (long if i % 2 == 0 else short) + S.r.uniform(-0.01, 0.01)
        a, b = (x - w, x) if side < 0 else (x, x + w)
        S.box(a, b, z0 + i * p + 0.003, z0 + (i + 1) * p - 0.003, y + S.r.uniform(-0.003, 0.003), 0.22, QUO, 0.010)


def surround(S, x0, x1, z0, z1, sillst=True):
    quoins(S, x0, z0, z1, -1)
    quoins(S, x1, z0, z1, 1)
    # flat arch of five voussoirs with keystone
    n = 5
    xs = np.linspace(x0 - 0.17, x1 + 0.17, n + 1)
    h = 0.30
    c = (x0 + x1) / 2
    for i in range(n):
        a, b = xs[i], xs[i + 1]
        fa, fb = (a - c) * 0.16, (b - c) * 0.16
        kz = 0.055 if i == n // 2 else 0.0
        S.prism([(a + 0.003, z1 + 0.003), (b - 0.003, z1 + 0.003), (b - 0.003 + fb, z1 + h + kz), (a + 0.003 + fa, z1 + h + kz)], -0.026 - (0.012 if kz else 0), 0.2, QUO, 0.010)
    if sillst:
        S.box(x0 - 0.20, x1 + 0.20, z0 - 0.11, z0 - 0.002, -0.075, 0.18, QUO, 0.012)
        S.hint('sill', x0=x0 - 0.2, x1=x1 + 0.2, z=z0 - 0.11, k=1.0)


@tile(35, 'stone_blank', 'stone', 'blank')
def t35(S):
    stone_wall(S)
    S.hint('ghost', x0=0.55, x1=1.65, z0=0.55, z1=1.55, seed=3)


def timber_window(S, x0, x1, z0, z1, y=0.15):
    fr = M('#d9d2bf', 0.50, 'plain', var=0.02)
    S.frame(x0, x1, z0, z1, 0.05, y - 0.02, y + 0.06, fr, 0.005)
    m = (x0 + x1) / 2
    zt = z1 - 0.52
    S.box(x0 + 0.05, x1 - 0.05, zt - 0.03, zt + 0.03, y - 0.03, y + 0.06, fr, 0.005)
    for a, b in ((x0 + 0.05, m), (m, x1 - 0.05)):
        for lo, hi, bars_ in ((z0 + 0.05, zt - 0.03, 3), (zt + 0.03, z1 - 0.05, 1)):
            S.frame(a, b, lo, hi, 0.042, y, y + 0.04, fr, 0.004)
            for k in range(1, bars_):
                z = lo + (hi - lo) * k / bars_
                S.box(a + 0.04, b - 0.04, z - 0.011, z + 0.011, y + 0.006, y + 0.04, fr, 0.003)
            glass(S, a + 0.042, b - 0.042, lo + 0.042, hi - 0.042, y + 0.025, tilt=0.004)


@tile(36, 'stone_window_open', 'stone', 'window')
def t36(S):
    x0, x1, z0, z1 = 1.06, 2.14, 0.84, 2.62
    stone_wall(S, [(x0, x1, z0, z1)])
    surround(S, x0, x1, z0, z1)
    timber_window(S, x0, x1, z0, z1)
    content(S, x0, x1, z0, z1, 'curtain', col='#e2dccb', cover=(0.30, 0.30))
    w = (x1 - x0) / 2
    for a, b in ((x0 - w - 0.03, x0 - 0.03), (x1 + 0.03, x1 + w + 0.03)):
        lshutter(S, a, b, z0 + 0.01, z1 - 0.01, -0.085, GREENV, GREEN, 0.07, 0.046)
    for x in (x0 - 0.035, x1 + 0.035):
        for z in (z0 + 0.25, z1 - 0.25):
            S.box(x - 0.03, x + 0.03, z - 0.02, z + 0.02, -0.095, -0.03, STEEL_K, 0.003)
    for x in (x0 - w - 0.05, x1 + w + 0.05):
        S.box(x - 0.012, x + 0.012, z0 + 0.02, z0 + 0.10, -0.10, 0.0, STEEL_K, 0.003)
        S.hint('rust', x=x, z=z0 + 0.02, L=0.2, k=0.6)


@tile(37, 'stone_window_closed', 'stone', 'window_closed')
def t37(S):
    x0, x1, z0, z1 = 1.06, 2.14, 0.84, 2.62
    stone_wall(S, [(x0, x1, z0, z1)])
    surround(S, x0, x1, z0, z1)
    S.quad(x0, x1, z0, z1, 0.14, DARK)
    m = (x0 + x1) / 2
    lshutter(S, x0 + 0.006, m - 0.003, z0 + 0.012, z1 - 0.008, 0.02, GREENV, GREEN, 0.07, 0.046)
    lshutter(S, m + 0.003, x1 - 0.006, z0 + 0.012, z1 - 0.008, 0.026, GREENV, GREEN, 0.07, 0.046)
    S.box(m - 0.022, m + 0.022, z0 + 0.012, z1 - 0.008, 0.008, 0.03, GREENV, 0.005)
    for x in (x0 + 0.03, x1 - 0.03):
        for z in (z0 + 0.25, z1 - 0.25):
            S.box(x - 0.035, x + 0.035, z - 0.018, z + 0.018, 0.008, 0.03, STEEL_K, 0.003)
    S.box(m - 0.05, m + 0.05, 1.62, 1.64, -0.004, 0.02, STEEL_K, 0.003)
    S.hint('fallen', cx=0.47, cz=0.60, rx=0.26, rz=0.20)


@tile(38, 'stone_door', 'stone', 'door')
def t38(S):
    x0, x1, z0, z1 = 0.98, 2.22, 0.0, 2.72
    S.wall(0, x0, 0.17, H, LIME)
    S.wall(x1, W, 0.17, H, LIME)
    S.quad(x0, x1, z1, H, 0, LIME)
    for a, b, n in ((0, x0 - 0.0, 2), (x1, W, 2)):
        for i in range(n):
            p = (b - a) / n
            S.box(a + i * p + 0.003, a + (i + 1) * p - 0.003, 0.004, 0.168, -0.028, 0.02, QUO, 0.012)
        S.quad(a, b, 0, 0.18, 0.0, M('#8f7f62', 0.95, 'stone'))
    quoins(S, x0, 0.0, z1, -1, long=0.32, short=0.19)
    quoins(S, x1, 0.0, z1, 1, long=0.32, short=0.19)
    n = 5
    xs = np.linspace(x0 - 0.19, x1 + 0.19, n + 1)
    c = (x0 + x1) / 2
    for i in range(n):
        a, b = xs[i], xs[i + 1]
        fa, fb = (a - c) * 0.14, (b - c) * 0.14
        kz = 0.06 if i == n // 2 else 0.0
        S.prism([(a + 0.003, z1 + 0.003), (b - 0.003, z1 + 0.003), (b - 0.003 + fb, z1 + 0.31 + kz), (a + 0.003 + fa, z1 + 0.31 + kz)], -0.026 - (0.012 if kz else 0), 0.2, QUO, 0.010)
    S.box(x0 - 0.02, x1 + 0.02, -0.02, 0.10, -0.05, 0.3, SILL, 0.010)
    fr = M('#5c4430', 0.6, 'woodv', var=0.03)
    pn = M('#6b4f36', 0.6, 'woodv', var=0.05)
    y = 0.14
    S.frame(x0, x1, 0.10, z1, 0.07, y - 0.03, y + 0.08, fr, 0.007)
    zt = 2.18
    S.box(x0 + 0.07, x1 - 0.07, zt, zt + 0.07, y - 0.035, y + 0.08, fr, 0.007)
    # fanlight
    for k in range(3):
        a = x0 + 0.07 + k * (x1 - x0 - 0.14) / 3
        b = a + (x1 - x0 - 0.14) / 3
        S.frame(a, b, zt + 0.07, z1 - 0.07, 0.022, y, y + 0.05, fr, 0.004)
        glass(S, a + 0.022, b - 0.022, zt + 0.092, z1 - 0.092, y + 0.03)
    content(S, x0, x1, zt, z1, 'dark')
    m = c
    for a, b in ((x0 + 0.07, m - 0.002), (m + 0.002, x1 - 0.07)):
        S.quad(a, b, 0.10, zt, y + 0.045, fr)
        S.frame(a, b, 0.10, zt, 0.085, y, y + 0.06, fr, 0.006)
        for lo, hi in ((0.185, 0.72), (0.79, 1.42), (1.49, zt - 0.085)):
            S.box(a + 0.085, b - 0.085, lo - 0.035, lo, y, y + 0.06, fr, 0.004) if lo > 0.2 else None
            S.box(a + 0.105, b - 0.105, lo + 0.02, hi - 0.02, y + 0.014, y + 0.05, pn, 0.022)
    S.box(m - 0.022, m + 0.022, 0.10, zt, y - 0.014, y + 0.02, fr, 0.006)
    br = M('#a07c3a', 0.35, 'metal')
    S.dome(m + 0.075, 1.16, y, 0.026, 0.05, br, 16, 5)
    S.box(m + 0.055, m + 0.095, 0.98, 1.05, y - 0.006, y + 0.01, br, 0.003)
    S.ring(m - 0.13, 1.50, y - 0.02, 0.040, 0.007, br, 24, 6)


# =================================================================== 39-41 public building
WCON = M('#cfcac0', 0.80, 'concrete', paint=0.3, var=0.008)
PJ = M((0.13, 0.125, 0.115), 0.95)


@tile(39, 'public_panels', 'public', 'blank')
def t39(S):
    S.quad(0, W, 0, H, 0.018, PJ)
    for i in range(2):
        for j in range(2):
            S.box(i * 1.6 + 0.007, (i + 1) * 1.6 - 0.007, j * 1.6 + 0.007, (j + 1) * 1.6 - 0.007, 0, 0.04, WCON, 0.004)
            for dx in (0.32, 1.28):
                for dz in (0.40, 1.20):
                    S.disc(i * 1.6 + dx, j * 1.6 + dz, -0.0004, 0.017, M('#8f8a80', 0.95, 'concrete'), 18)


@tile(40, 'public_slots', 'public', 'window')
def t40(S):
    w = 0.30
    xs = [0.40, 1.20, 2.00, 2.80]
    holes = [(x - w / 2, x + w / 2, 0.24, 2.96) for x in xs]
    S.quad(0, W, 0, H, 0.45, PJ)
    S.wall(0.007, W - 0.007, 0.007, H - 0.007, WCON, holes, depth=0.42, bev=0.006)
    S.frame(-0.03, W + 0.03, -0.03, H + 0.03, 0.037, 0.018, 0.04, PJ, 0.001)
    fr = ALU_D
    for x in xs:
        a, b = x - w / 2, x + w / 2
        S.frame(a, b, 0.24, 2.96, 0.022, 0.32, 0.40, fr, 0.003)
        S.box(a, b, 1.94, 1.965, 0.325, 0.40, fr, 0.003)
        glass(S, a + 0.02, b - 0.02, 0.26, 1.94, 0.36)
        glass(S, a + 0.02, b - 0.02, 1.965, 2.94, 0.36)
        content(S, a, b, 0.24, 2.96, 'dark')
        S.hint('sill', x0=a, x1=b, z=0.236, k=0.7, L=0.20)
        # inner lining, slightly warm
        S.box(a, b, 0.226, 0.25, -0.012, 0.3, ALU_G, 0.003)


@tile(41, 'public_glass_wall', 'public', 'curtain')
def t41(S):
    g = M((0.032, 0.040, 0.044), 0.045, glass=1, light=1)
    fr = M('#c9c8c2', 0.38, 'metal')
    n = 4
    xs = np.linspace(0, W, n + 1)
    for i in range(n):
        for a, b in ((0, 1.6), (1.6, H)):
            glass(S, xs[i] + 0.004, xs[i + 1] - 0.004, a + 0.005, b - 0.005, 0.0, g, 0.0018)
    S.quad(0, W, 0, H, 0.012, M((0.03, 0.03, 0.03), 0.6))
    for x in xs:
        S.box(x - 0.020, x + 0.020, -0.05, H + 0.05, -0.16, 0.0, fr, 0.006)
        for z in (0.0, 1.6, H):
            S.box(x - 0.055, x + 0.055, z - 0.022, z + 0.022, -0.022, 0.0, ALU_G, 0.004)
            for dx in (-0.038, 0.038):
                S.dome(x + dx, z, -0.022, 0.011, 0.008, STEEL_K, 12, 3)
    content(S, 0, W, 0, H, 'lobby')


# =================================================================== 42-55 street level
PLINTH = M('#a49a88', 0.60, 'stone', var=0.03)


def street(S, x0, x1, z1, plinth=True, zbase=0.0, depth=0.30, holes=()):
    """ground-floor wall with one big opening; top and sides are plain wall paint so it merges with any plaster style above"""
    S.wall(0, W, 0, H, PL, [(x0, x1, -0.02, z1), *holes], depth=depth, bev=0.008)
    if plinth:
        for a, b in ((-0.002, x0 - 0.004), (x1 + 0.004, W + 0.002)):
            S.box(a, b, -0.01, 0.30, -0.022, 0.02, PLINTH, 0.005)


def signband(S, x0, x1, z0, z1, y=-0.09, face=None, fr=ALU_D, light=0.55):
    f = face or M((0.70, 0.70, 0.68), 0.35, 'plastic', light=light)
    S.box(x0, x1, z0, z1, y, 0.02, f, 0.004)
    S.frame(x0, x1, z0, z1, 0.022, y - 0.012, y + 0.02, fr, 0.003)


@tile(42, 'shop_window', 'street', 'shop')
def t42(S):
    x0, x1, z1 = 0.15, 3.05, 2.50
    street(S, x0, x1, z1)
    signband(S, x0 - 0.03, x1 + 0.03, 2.52, 3.00)
    S.box(x0, x1, -0.01, 0.34, 0.06, 0.3, M('#3f4245', 0.45, 'metal'), 0.006)
    S.box(x0, x1, 0.34, 0.39, 0.03, 0.3, ALU_D, 0.004)
    S.frame(x0, x1, 0.39, z1, 0.055, 0.08, 0.2, ALU_D, 0.004)
    m = (x0 + x1) / 2
    S.box(m - 0.02, m + 0.02, 0.39, z1, 0.085, 0.2, ALU_D, 0.004)
    glass(S, x0 + 0.055, m - 0.02, 0.445, z1 - 0.055, 0.14)
    glass(S, m + 0.02, x1 - 0.055, 0.445, z1 - 0.055, 0.14)
    content(S, x0, x1, 0.39, z1, 'shop', v=0)


@tile(43, 'shop_window_door', 'street', 'shop_door')
def t43(S):
    x0, x1, z1 = 0.15, 3.05, 2.50
    street(S, x0, x1, z1)
    fr = M('#dad7ce', 0.42, 'metal', var=0.01)
    signband(S, x0 - 0.03, x1 + 0.03, 2.52, 3.00, fr=fr)
    d0 = 2.02
    S.box(x0, d0, -0.01, 0.46, 0.05, 0.3, M('#8d4b3c', 0.35, 'stone', var=0.02), 0.006)
    S.box(x0, d0, 0.46, 0.50, 0.03, 0.3, fr, 0.004)
    S.frame(x0, d0, 0.50, z1, 0.05, 0.08, 0.2, fr, 0.004)
    glass(S, x0 + 0.05, d0 - 0.05, 0.55, z1 - 0.05, 0.14)
    # door
    S.frame(d0, x1, 0.0, z1, 0.05, 0.08, 0.2, fr, 0.004, bottom=0.0)
    S.box(d0 + 0.05, x1 - 0.05, 2.08, 2.13, 0.085, 0.2, fr, 0.004)
    glass(S, d0 + 0.05, x1 - 0.05, 2.13, z1 - 0.05, 0.14)
    S.frame(d0 + 0.055, x1 - 0.055, 0.02, 2.075, 0.075, 0.095, 0.15, fr, 0.005, bottom=0.14)
    glass(S, d0 + 0.13, x1 - 0.13, 0.16, 2.0, 0.125)
    S.box(d0 + 0.085, d0 + 0.105, 0.86, 1.36, 0.04, 0.06, ALU_G, 0.004)
    S.box(d0, x1, -0.02, 0.02, 0.0, 0.3, SILL, 0.004)
    content(S, x0, x1, 0.0, z1, 'shop', v=1)


@tile(44, 'cafe_front', 'street', 'shop')
def t44(S):
    x0, x1, z1 = 0.14, 3.06, 2.46
    street(S, x0, x1, z1)
    wd = M('#7d5636', 0.55, 'woodv', var=0.05)
    wh = M('#7d5636', 0.55, 'woodh', var=0.05)
    # rolled-up awning box
    S.exx([(0.0, 2.52), (-0.13, 2.53), (-0.19, 2.60), (-0.19, 2.72), (-0.13, 2.78), (0.0, 2.79)], 0.10, 3.10, M('#d8d2c2', 0.5, 'metal'), caps=False)
    S.exx([(-0.13, 2.515), (-0.175, 2.500), (-0.180, 2.44), (-0.170, 2.44)], 0.13, 3.07, M('#a0563f', 0.9, 'fabric'), caps=False)
    n = 5
    pw = (x1 - x0) / n
    S.box(x0, x1, z1 - 0.07, z1, 0.05, 0.3, wh, 0.005)
    ys = [0.10, 0.10, 0.10, 0.10, 0.10]
    for i in range(n):
        a, b = x0 + i * pw + 0.003, x0 + (i + 1) * pw - 0.003
        y = ys[i]
        S.box(a, a + 0.062, 0.02, z1 - 0.07, y, y + 0.05, wd, 0.005)
        S.box(b - 0.062, b, 0.02, z1 - 0.07, y, y + 0.05, wd, 0.005)
        S.box(a + 0.062, b - 0.062, 0.02, 0.14, y, y + 0.05, wh, 0.005)
        S.box(a + 0.062, b - 0.062, 0.52, 0.59, y, y + 0.05, wh, 0.005)
        S.box(a + 0.062, b - 0.062, z1 - 0.14, z1 - 0.07, y, y + 0.05, wh, 0.005)
        S.box(a + 0.085, b - 0.085, 0.165, 0.50, y + 0.012, y + 0.05, wd, 0.016)
        glass(S, a + 0.062, b - 0.062, 0.59, z1 - 0.14, y + 0.03)
        if i in (1, 3):
            S.box(b - 0.045, b - 0.025, 1.05, 1.22, y - 0.03, y, M('#a07c3a', 0.35, 'metal'), 0.004)
    S.box(x0, x1, -0.02, 0.02, 0.0, 0.3, SILL, 0.004)
    content(S, x0, x1, 0.4, z1, 'cafe')


def rollgate(S, x0, x1, z0, z1, y, m, pitch=0.078):
    n = int(round((z1 - z0) / pitch))
    p = (z1 - z0) / n
    t = np.linspace(0, 1, 7)
    for i in range(n):
        z = z0 + i * p
        prof = np.stack([y - 0.014 * np.sin(np.pi * t) ** 0.8 + 0.002, z + t * p], 1)
        S.exx(prof, x0, x1, m, smooth=True, caps=False)


@tile(45, 'shutter_graffiti', 'street', 'shutter')
def t45(S):
    x0, x1, z1 = 0.16, 3.04, 2.52
    street(S, x0, x1, z1)
    signband(S, x0 - 0.03, x1 + 0.03, 2.55, 2.98, fr=ALU_G, light=0.0, face=M((0.52, 0.50, 0.45), 0.5, 'plastic'))
    g = M('#a9a8a2', 0.45, 'metal', var=0.012, decal=1)
    rollgate(S, x0 + 0.05, x1 - 0.05, 0.075, z1, 0.10, g)
    S.box(x0 + 0.05, x1 - 0.05, 0.0, 0.080, 0.075, 0.12, M('#7d7c78', 0.5, 'metal'), 0.006)
    for a in (x0, x1 - 0.055):
        S.box(a, a + 0.055, 0, z1, 0.05, 0.16, GALV, 0.005)
    S.box((x0 + x1) / 2 - 0.06, (x0 + x1) / 2 + 0.06, 0.085, 0.13, 0.060, 0.08, M('#5c5b58', 0.5, 'metal'), 0.004)
    S.box(3.09, 3.15, 1.15, 1.27, -0.02, 0, PVC_G, 0.004)
    S.hint('tags', x0=0.0, x1=W, z0=0.05, z1=2.45, seed=11)


@tile(46, 'shutter_half_open', 'street', 'shutter')
def t46(S):
    x0, x1, z1 = 0.16, 3.04, 2.52
    street(S, x0, x1, z1, depth=0.5)
    signband(S, x0 - 0.03, x1 + 0.03, 2.55, 2.98, fr=ALU_G, light=0.35)
    g = M('#b7b2a4', 0.48, 'metal', var=0.015, decal=1)
    zb = 1.42
    rollgate(S, x0 + 0.05, x1 - 0.05, zb + 0.07, z1, 0.10, g)
    S.box(x0 + 0.05, x1 - 0.05, zb, zb + 0.075, 0.072, 0.12, M('#7d7c78', 0.5, 'metal'), 0.006)
    for a in (x0, x1 - 0.055):
        S.box(a, a + 0.055, 0, z1, 0.05, 0.16, GALV, 0.005)
    # aluminium shopfront behind
    y = 0.36
    S.frame(x0 + 0.02, x1 - 0.02, 0.0, 2.4, 0.06, y, y + 0.08, ALU_G, 0.004)
    for x in (1.10, 2.06):
        S.box(x - 0.03, x + 0.03, 0, 2.4, y, y + 0.08, ALU_G, 0.004)
    S.box(1.13, 2.03, 0.06, 0.20, y + 0.005, y + 0.08, ALU_G, 0.004)
    glass(S, x0 + 0.08, 1.07, 0.06, 2.34, y + 0.04)
    glass(S, 1.13, 2.03, 0.20, 2.34, y + 0.04)
    glass(S, 2.09, x1 - 0.08, 0.06, 2.34, y + 0.04)
    S.box(x0, x1, -0.02, 0.012, 0.0, 0.5, SILL, 0.004)
    content(S, x0, x1, 0.0, 2.4, 'shop', v=2)
    S.hint('tags', x0=0.0, x1=W, z0=zb + 0.05, z1=2.45, seed=23, few=1)


@tile(47, 'apartment_entrance', 'street', 'entrance')
def t47(S):
    x0, x1, z1 = 1.12, 2.86, 2.44
    street(S, x0, x1, z1, plinth=False, depth=0.45)
    mb = M('#b7ab95', 0.42, 'stone', var=0.03)
    # stone surround of the entrance
    slabs(S, [-0.003, 0.56, x0 - 0.001], [0.0, 0.62, 1.24, 1.86, z1], mb, -0.022, 0.03, 0.005, 0.003)
    slabs(S, [x1 + 0.001, W + 0.003], [0.0, 0.62, 1.24, 1.86, z1], mb, -0.022, 0.03, 0.005, 0.003)
    S.box(-0.003, W + 0.003, z1, z1 + 0.10, -0.26, 0.05, CONC_L, 0.010)
    S.hint('ledge', x0=0, x1=W, z=z1, t=0.10, k=0.9)
    y = 0.26
    S.frame(x0, x1, 0.0, z1, 0.055, y, y + 0.09, ALU_G, 0.004, bottom=0.0)
    S.box(x0, x1, 2.06, 2.12, y, y + 0.09, ALU_G, 0.004)
    d = 2.02
    S.box(d - 0.025, d + 0.025, 0, 2.06, y, y + 0.09, ALU_G, 0.004)
    glass(S, x0 + 0.055, x1 - 0.055, 2.12, z1 - 0.055, y + 0.05)
    S.frame(x0 + 0.055, d - 0.025, 0.01, 2.06, 0.07, y + 0.008, y + 0.06, ALU_G, 0.005, bottom=0.12)
    glass(S, x0 + 0.125, d - 0.095, 0.13, 1.99, y + 0.035)
    glass(S, d + 0.025, x1 - 0.055, 0.05, 2.06, y + 0.05)
    S.box(d + 0.025, x1 - 0.055, 0, 0.05, y, y + 0.08, ALU_G, 0.004)
    S.tube([(d - 0.13, y - 0.05, 0.80), (d - 0.13, y - 0.05, 1.45)], 0.014, ALU_G, 10)
    S.box(x0, x1, -0.02, 0.015, -0.05, 0.45, SILL, 0.004)
    content(S, x0, x1, 0.0, z1, 'stairs')
    # letterboxes, intercom, number plate, lamp
    lb = M('#c9c6bd', 0.42, 'metal', var=0.03)
    for i in range(3):
        for j in range(4):
            a, c = 0.12 + i * 0.255, 0.92 + j * 0.165
            S.box(a, a + 0.247, c, c + 0.157, -0.115, 0, lb, 0.005)
            S.box(a + 0.03, a + 0.217, c + 0.108, c + 0.124, -0.1165, -0.10, M('#2a2a2a', 0.8), 0.001)
            S.dome(a + 0.124, c + 0.045, -0.115, 0.009, 0.004, GALV, 10, 3)
            S.box(a + 0.045, a + 0.115, c + 0.062, c + 0.084, -0.1165, -0.10, M('#efece2', 0.6), 0.001)
    S.box(0.955, 1.065, 1.30, 1.66, -0.045, 0, M('#8f9090', 0.35, 'metal'), 0.006)
    for k in range(6):
        S.box(0.972, 1.022, 1.33 + k * 0.034, 1.352 + k * 0.034, -0.049, -0.04, M('#e4e1d6', 0.5, light=0.25), 0.002)
        S.dome(1.044, 1.341 + k * 0.034, -0.045, 0.008, 0.005, GALV, 8, 3)
    for k in range(5):
        S.box(0.975, 1.045, 1.565 + k * 0.014, 1.570 + k * 0.014, -0.0465, -0.04, RUB, 0.001)
    S.hint('number', cx=2.98 + 0.05, cz=1.98, h=0.13, text='27')
    S.box(2.93, 3.13, 1.87, 2.09, -0.034, -0.02, M('#2f4a66', 0.3, 'metal'), 0.004)
    lamp(S, 0.56, 2.16, 0.075, 0.075, -0.022)


@tile(48, 'pilotis_bay', 'street', 'open')
def t48(S):
    # columns at both borders (each tile shows half a column), beam above, deep shade behind
    cw = 0.17
    z1 = 2.62
    S.box(-0.01, W + 0.01, z1, H + 0.01, 0.0, 0.30, PL, 0.008)
    for a, b in ((-cw, cw), (W - cw, W + cw)):
        S.box(a, b, -0.01, z1, 0.02, 0.36, PL, 0.012)
        S.box(a - 0.012, b + 0.012, -0.01, 0.16, 0.005, 0.38, PLINTH, 0.006)
    d = 3.4
    S.emit([(0, 0.3, 0.0), (W, 0.3, 0.0), (W, d, 0.0), (0, d, 0.0)], [(0, 1, 2, 3)], M((0.30, 0.285, 0.26), 0.8, 'plain'))
    S.emit([(0, 0.3, z1), (W, 0.3, z1), (W, d, z1), (0, d, z1)], [(0, 1, 2, 3)], M((0.62, 0.61, 0.58), 0.9, 'plain'))
    lobby = 1.42                                      # stair core on the left, open to the yard on the right
    S.box(0, lobby, 0, z1, d - 1.1, d, M((0.60, 0.585, 0.55), 0.9, 'plain'), 0.01)
    S.box(0.46, 1.22, 0.0, 2.06, d - 1.13, d - 1.0, M((0.16, 0.17, 0.165), 0.5, 'plain'), 0.01)
    S.box(0.835, 0.845, 0.0, 2.06, d - 1.135, d - 1.0, M((0.02, 0.02, 0.02), 0.5), 0.001)
    S.box(1.10, 1.125, 0.95, 1.10, d - 1.15, d - 1.1, GALV, 0.003)
    S.quad(lobby, W, 0, z1, d, M((0.30, 0.30, 0.24), 0.9, 'plain', decal=1))
    S.box(2.52, 2.80, 0, z1, 2.0, 2.3, M((0.60, 0.585, 0.55), 0.9, 'plain'), 0.01)       # second row of columns
    S.hint('pilotis')


@tile(49, 'garage_door', 'street', 'garage')
def t49(S):
    x0, x1, z1 = 0.22, 2.98, 2.42
    street(S, x0, x1, z1)
    m = M('#c6c0b0', 0.5, 'metal', var=0.012)
    n = 4
    p = (z1 - 0.03) / n
    S.quad(x0, x1, 0, z1, 0.16, RUB)
    for i in range(n):
        S.box(x0 + 0.03, x1 - 0.03, 0.02 + i * p + 0.004, 0.02 + (i + 1) * p - 0.004, 0.09, 0.15, m, 0.012)
        for k in range(1, 4):
            z = 0.02 + i * p + p * k / 4
            S.box(x0 + 0.05, x1 - 0.05, z - 0.006, z + 0.006, 0.0885, 0.10, M('#968f80', 0.6, 'metal'), 0.002)
    for a in (x0, x1 - 0.032):
        S.box(a, a + 0.032, 0, z1, 0.06, 0.16, GALV, 0.004)
    S.box(1.5, 1.7, 0.62, 0.66, 0.06, 0.09, STEEL_K, 0.005)
    S.box(1.24, 1.96, 1.50, 1.86, 0.082, 0.09, M((0.72, 0.72, 0.70), 0.4, 'metal'), 0.003)
    S.hint('sign', x0=1.24, x1=1.96, z0=1.50, z1=1.86, lines=['חניה פרטית', 'נא לא לחסום'], col='#a02a24')
    S.box(0.06, 0.14, 1.25, 1.42, -0.03, 0, PVC_G, 0.005)
    lamp(S, 1.6, 2.78, 0.10, 0.06, light=1.0)
    S.hint('splash', k=1.0)


@tile(50, 'mural_wall', 'street', 'wall')
def t50(S):
    S.wall(0, W, 0, H, M((0.80, 0.785, 0.755), 0.9, 'plaster', paint=0.0, decal=1))
    S.hint('mural', seed=5)


@tile(51, 'office_lobby', 'street', 'lobby')
def t51(S):
    x0, x1, z1 = 0.08, 3.12, 2.92
    S.wall(0, W, 0, H, PL, [(x0, x1, -0.02, z1)], depth=0.30, bev=0.006)
    S.frame(x0, x1, -0.01, z1, 0.05, 0.02, 0.3, ALU_D, 0.004, bottom=0.0)
    y = 0.12
    zt = 2.30
    a, b = 1.02, 2.18
    S.box(x0 + 0.05, x1 - 0.05, zt, zt + 0.05, y - 0.02, y + 0.06, ALU_D, 0.004)
    for x in (a, b):
        S.box(x - 0.022, x + 0.022, 0, z1 - 0.05, y - 0.02, y + 0.06, ALU_D, 0.004)
    S.box(x0 + 0.05, a - 0.022, 0, 0.09, y - 0.02, y + 0.06, ALU_D, 0.004)
    S.box(b + 0.022, x1 - 0.05, 0, 0.09, y - 0.02, y + 0.06, ALU_D, 0.004)
    for p, q in ((x0 + 0.05, a - 0.022), (a + 0.022, b - 0.022), (b + 0.022, x1 - 0.05)):
        glass(S, p, q, zt + 0.05, z1 - 0.05, y + 0.02)
        if p != a + 0.022:
            glass(S, p, q, 0.09, zt, y + 0.02)
    m = (a + b) / 2
    for p, q, s in ((a + 0.022, m - 0.004, 1), (m + 0.004, b - 0.022, -1)):
        glass(S, p, q, 0.02, zt - 0.01, y + 0.016)
        S.box(p, q, 0.012, 0.10, y - 0.004, y + 0.03, ALU_G, 0.004)
        S.box(p, q, zt - 0.075, zt - 0.008, y - 0.004, y + 0.03, ALU_G, 0.004)
        hx = q - 0.085 if s > 0 else p + 0.085
        S.tube([(hx, y - 0.055, 0.60), (hx, y - 0.055, 1.80)], 0.014, ALU_G, 10)
    S.box(x0, x1, -0.02, 0.012, 0.0, 0.3, SILL, 0.003)
    content(S, x0, x1, 0.0, z1, 'reception')


@tile(52, 'utility_doors', 'street', 'service')
def t52(S):
    x0, x1, z1 = 1.86, 2.94, 2.16
    street(S, x0, x1, z1, plinth=False, depth=0.16)
    S.box(-0.002, 0.06, -0.01, 0.20, -0.02, 0.02, PLINTH, 0.005)
    S.box(1.72, x0 - 0.004, -0.01, 0.20, -0.02, 0.02, PLINTH, 0.005)
    S.box(x1 + 0.004, W + 0.002, -0.01, 0.20, -0.02, 0.02, PLINTH, 0.005)
    g = M('#8b9189', 0.55, 'metal', var=0.03)
    # pair of louvred steel doors
    m = (x0 + x1) / 2
    S.frame(x0, x1, 0.0, z1, 0.045, 0.03, 0.16, g, 0.004, bottom=0.0)
    for a, b in ((x0 + 0.045, m - 0.003), (m + 0.003, x1 - 0.045)):
        S.box(a, b, 0.02, z1 - 0.05, 0.06, 0.12, g, 0.005)
        for lo, hi in ((0.22, 0.72), (1.42, 1.92)):
            S.frame(a + 0.07, b - 0.07, lo, hi, 0.02, 0.045, 0.07, g, 0.003)
            louvres(S, a + 0.09, b - 0.09, lo + 0.02, hi - 0.02, 0.046, g, 0.042, 0.016, 0.004, True, 0.1)
    S.box(m + 0.02, m + 0.055, 1.02, 1.16, 0.035, 0.07, GALV, 0.004)
    S.tube([(m + 0.037, 0.035, 1.09), (m + 0.037, 0.005, 1.09), (m + 0.13, 0.005, 1.09)], 0.008, GALV, 8)
    for x in (x0 + 0.05, x1 - 0.05):
        for z in (0.3, 1.1, 1.85):
            S.tube([(x, 0.05, z - 0.05), (x, 0.05, z + 0.05)], 0.011, g, 8)
    # two electricity cabinets standing in front of the wall
    c = M('#c3bda9', 0.55, 'plastic', var=0.02)
    for a, w, h in ((0.10, 0.80, 1.62), (0.93, 0.74, 1.34)):
        S.box(a, a + w, 0.0, 0.10, -0.24, 0, CONC, 0.006)
        S.box(a + 0.01, a + w - 0.01, 0.10, h, -0.26, 0, c, 0.008)
        S.box(a - 0.01, a + w + 0.01, h, h + 0.05, -0.29, 0, c, 0.010)
        k = 2 if w > 0.75 else 1
        for i in range(k):
            p0 = a + 0.03 + i * (w - 0.06) / k
            p1 = p0 + (w - 0.06) / k
            S.box(p0 + 0.006, p1 - 0.006, 0.14, h - 0.04, -0.272, -0.25, c, 0.005)
            for q in range(5):
                for zz in (0.20, h - 0.22):
                    S.box(p0 + 0.06, p1 - 0.06, zz + q * 0.022, zz + q * 0.022 + 0.009, -0.274, -0.26, M('#6b675c', 0.8), 0.001)
        S.box(a + w * 0.5 + 0.02, a + w * 0.5 + 0.045, h * 0.55, h * 0.55 + 0.10, -0.285, -0.27, STEEL_K, 0.003)
        S.hint('warn', cx=a + w * 0.26, cz=h * 0.62, size=0.13)
    vent(S, 0.5, 2.55, 0.36, 0.22, GALV, 6)
    pipe(S, [(1.79, -0.03, 0.0), (1.79, -0.03, 2.4), (1.79, -0.03, H + 0.02)], 0.026, GALV, 12)
    S.hint('splash', k=1.2)


@tile(53, 'restaurant_front', 'street', 'shop')
def t53(S):
    x0, x1, z1 = 0.14, 3.06, 2.46
    street(S, x0, x1, z1)
    c = M('#2f4a45', 0.42, 'metal', var=0.03)           # painted timber: grain hardly shows
    ch = M('#2f4a45', 0.42, 'plain', var=0.03)
    # timber fascia with cornice
    S.box(0.06, 3.14, 2.50, 2.98, -0.06, 0.02, ch, 0.006)
    S.box(0.13, 3.07, 2.56, 2.92, -0.075, 0.0, M('#36564f', 0.42, 'plain'), 0.012)
    S.box(0.02, 3.18, 2.98, 3.05, -0.13, 0.02, ch, 0.012)
    S.hint('ledge', x0=0.02, x1=3.18, z=2.98, t=0.07, k=0.4)
    for x in (0.55, 1.60, 2.65):   # small gooseneck lamps
        S.tube([(x, -0.07, 2.99), (x, -0.20, 3.02), (x, -0.27, 2.97)], 0.008, STEEL_K, 8)
        S.dome(x, 2.935, -0.24, 0.055, 0.03, STEEL_K, 16, 4)
        S.disc(x, 2.91, -0.275, 0.030, M((0.75, 0.70, 0.55), 0.4, light=1.0), 14)
    y = 0.08
    d0, d1 = 1.18, 2.02
    for a, b in ((x0, d0), (d1, x1)):
        S.box(a, b, -0.01, 0.12, y - 0.03, 0.3, ch, 0.006)
        S.quad(a, b, 0.0, 0.80, y + 0.03, ch)
        n = 2
        for i in range(n):
            p0, p1 = a + i * (b - a) / n, a + (i + 1) * (b - a) / n
            S.box(p0 + 0.07, p1 - 0.07, 0.20, 0.66, y + 0.008, y + 0.05, c, 0.022)
        S.box(a, b, 0.74, 0.82, y - 0.045, 0.3, ch, 0.008)
        S.frame(a, b, 0.82, z1, 0.06, y - 0.01, y + 0.08, c, 0.006)
        S.box(a + 0.06, b - 0.06, 1.96, 2.00, y, y + 0.06, ch, 0.004)
        for k in range(1, 3):
            q = a + 0.06 + k * (b - a - 0.12) / 3
            S.box(q - 0.012, q + 0.012, 2.0, z1 - 0.06, y, y + 0.06, c, 0.004)
        glass(S, a + 0.06, b - 0.06, 0.88, 1.96, y + 0.045)
        glass(S, a + 0.06, b - 0.06, 2.00, z1 - 0.06, y + 0.045)
    # recessed double door
    yy = 0.20
    S.frame(d0, d1, 0.0, z1, 0.06, y - 0.01, 0.3, c, 0.006, bottom=0.0)
    m = (d0 + d1) / 2
    for a, b in ((d0 + 0.06, m - 0.003), (m + 0.003, d1 - 0.06)):
        S.frame(a, b, 0.02, 2.08, 0.065, yy, yy + 0.05, c, 0.005, bottom=0.42)
        glass(S, a + 0.065, b - 0.065, 0.44, 2.015, yy + 0.03)
        S.box(a + 0.085, b - 0.085, 0.12, 0.38, yy - 0.004, yy + 0.02, c, 0.012)
    S.box(d0 + 0.06, d1 - 0.06, 2.08, 2.14, yy, yy + 0.06, ch, 0.004)
    glass(S, d0 + 0.06, d1 - 0.06, 2.14, z1 - 0.06, yy + 0.03)
    S.tube([(m - 0.045, yy - 0.04, 0.95), (m - 0.045, yy - 0.04, 1.30)], 0.011, M('#a07c3a', 0.35, 'metal'), 8)
    S.tube([(m + 0.045, yy - 0.04, 0.95), (m + 0.045, yy - 0.04, 1.30)], 0.011, M('#a07c3a', 0.35, 'metal'), 8)
    S.box(d0, d1, -0.02, 0.015, 0.0, 0.3, SILL, 0.004)
    content(S, x0, x1, 0.8, z1, 'restaurant')


@tile(54, 'bank_front', 'street', 'bank')
def t54(S):
    st = M('#b9ae99', 0.35, 'stone', var=0.025)
    xs = [0, 0.80, 1.60, 2.40, W]
    zs = [0, 0.30, 0.94, 1.58, 2.22, 2.86, H]
    # keep the last row paint-coloured so that it merges with the storey above
    slabs(S, xs, zs[:-1], st, 0.0, 0.04, 0.006, 0.004, skip=((0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (3, 2), (3, 3), (2, 2), (2, 3)))
    S.quad(0, W, zs[-2], H, 0.0, PL)
    S.box(-0.002, W + 0.002, 2.84, 2.88, -0.03, 0.02, ALU_D, 0.004)
    S.box(-0.003, W + 0.003, -0.01, 0.30, -0.02, 0.02, M('#5a554d', 0.4, 'stone', var=0.02), 0.006)
    # window with security film on the right
    a, b, c, e = 1.60, 3.20, 0.94, 2.22
    S.quad(1.6, 3.2, 0.94, 2.22, 0.20, DARK)
    S.frame(1.66, 3.14, 0.98, 2.18, 0.05, 0.02, 0.2, ALU_D, 0.004)
    S.box(2.385, 2.415, 0.98, 2.18, 0.03, 0.2, ALU_D, 0.004)
    for p, q in ((1.6, 1.66), (3.14, 3.20)):
        S.quad(p, q, 0.94, 2.22, 0.0, st)
    for p, q in ((0.94, 0.98), (2.18, 2.22)):
        S.quad(1.66, 3.14, p, q, 0.0, st)
    glass(S, 1.71, 2.385, 1.03, 2.13, 0.10)
    glass(S, 2.415, 3.09, 1.03, 2.13, 0.10)
    content(S, 1.66, 3.14, 0.98, 2.18, 'venetian', col='#c6c5bf', cover=1.0)
    # cash machine in a steel panel (invented)
    pan = M('#c9cac8', 0.32, 'metal')
    S.box(0.0 + 0.10, 1.50, 0.32, 2.20, -0.012, 0.02, M('#2f5a62', 0.4, 'metal', light=0.10), 0.005)
    S.quad(0, 1.6, 0.30, 2.22, 0.0, st)
    S.box(0.34, 1.26, 0.62, 2.02, -0.045, 0.0, pan, 0.010)
    S.box(0.34, 1.26, 1.86, 2.02, -0.16, 0.0, pan, 0.012)                       # hood with light strip
    S.box(0.40, 1.20, 1.850, 1.862, -0.14, -0.06, M((0.8, 0.8, 0.75), 0.4, light=1.0), 0.001)
    S.box(0.44, 0.94, 1.36, 1.76, -0.052, -0.02, RUB, 0.006)
    S.box(0.47, 0.91, 1.39, 1.73, -0.054, -0.02, M((0.030, 0.085, 0.130), 0.12, glass=0.35, light=0.9), 0.002)
    S.box(1.02, 1.18, 1.56, 1.66, -0.060, -0.02, M('#3c6a46', 0.4, light=0.35), 0.005)      # card slot
    S.box(1.045, 1.155, 1.605, 1.614, -0.062, -0.03, RUB, 0.001)
    S.box(1.02, 1.18, 1.40, 1.48, -0.056, -0.02, RUB, 0.004)
    S.box(0.44, 0.98, 0.84, 0.92, -0.058, -0.02, RUB, 0.005)                             # cash slot
    S.exx([(-0.045, 1.25), (-0.15, 1.10), (-0.15, 1.06), (-0.045, 1.04)], 0.42, 1.20, pan)
    for i in range(4):
        for j in range(4):
            t = (j + 0.5) / 4
            S.box(0.62 + i * 0.075, 0.68 + i * 0.075, 1.115 + j * 0.031, 1.138 + j * 0.031, -0.15 + 0.10 * t - 0.012, -0.06, M('#e2e2de', 0.4) if i < 3 else M(['#a9443c', '#c9a53a', '#4f8a58', '#8f8f8b'][3 - j], 0.4), 0.003)
    S.hint('atm', x0=0.47, x1=0.91, z0=1.39, z1=1.73)


@tile(55, 'poster_wall', 'street', 'wall')
def t55(S):
    S.wall(0, W, 0, H, M((0.80, 0.785, 0.755), 0.9, 'plaster', paint=1, decal=1))
    S.box(-0.002, W + 0.002, -0.01, 0.22, -0.020, 0.02, PLINTH, 0.005)
    S.hint('posters', seed=8)
    S.hint('splash', k=1.0)


# =================================================================== 56-63 singles
@tile(56, 'retaining_wall', 'infra', 'wall')
def t56(S):
    m = M('#a7a195', 0.92, 'concrete', var=0.02)
    S.quad(0, W, 0, H, 0.02, JOINT)
    n = 16  # board-marked panel, vertical joint on the border
    p = (H) / n
    for i in range(n):
        y = S.r.uniform(-0.002, 0.002)
        S.box(0.008, W - 0.008, i * p + 0.0006, (i + 1) * p - 0.0006, y, 0.04, m, 0.0022)
    for x in (0.4, 1.2, 2.0, 2.8):
        for z in (0.5, 1.7, 2.7):
            S.disc(x, z, -0.0035, 0.020, M('#5c574e', 0.95), 16)
            S.hint('drip', x=x, z=z - 0.02, L=0.25, k=0.18)
    for x in (0.8, 2.4):
        S.tube([(x, 0.03, 0.62), (x, -0.030, 0.615)], 0.036, PVC_G, 16)
        S.disc(x, 0.615, -0.0302, 0.030, VOID, 16)
        S.hint('drip', x=x, z=0.58, L=0.55, k=1.3)
        S.hint('drip', x=x + 0.03, z=0.58, L=0.4, k=0.6)


@tile(57, 'noise_barrier', 'infra', 'wall')
def t57(S):
    pst = M('#8d9290', 0.5, 'metal', var=0.01)
    a = M('#a9aea2', 0.55, 'metal', var=0.02)
    b = M('#7f9184', 0.55, 'metal', var=0.02)
    n = 4
    p = H / n
    for i in range(n):
        m = b if i % 2 else a
        z0 = i * p
        S.box(0.07, W - 0.07, z0 + 0.004, z0 + p - 0.004, 0.035, 0.12, m, 0.006)
        k = 8
        for j in range(k):
            z = z0 + 0.05 + j * (p - 0.10) / k
            q = (p - 0.10) / k
            S.exx([(0.036, z), (0.010, z + q * 0.18), (0.010, z + q * 0.55), (0.036, z + q * 0.72)], 0.09, W - 0.09, m, caps=False)
            S.quad(0.09, W - 0.09, z + q * 0.74, z + q * 0.98, 0.0345, M('#3c403d', 0.9))
    for x in (0.0, W):
        S.box(x - 0.085, x + 0.085, -0.01, H + 0.01, -0.03, 0.2, pst, 0.006)
        S.box(x - 0.030, x + 0.030, -0.01, H + 0.01, -0.032, -0.02, pst, 0.004)
    S.hint('streaks', x0=0, x1=W, z=H, L=2.8, k=0.55)


@tile(58, 'site_hoarding', 'infra', 'fence')
def t58(S):
    p = 0.8
    n = 4
    ms = [M('#dcdad2', 0.55, 'metal', var=0.015) for _ in range(n)]
    for i in range(n):
        a = i * p
        # trapezoidal profiled sheet, ribs every 200 mm
        prof = []
        for r in range(4):
            u = a + r * 0.2
            prof += [(u, 0.030), (u + 0.035, 0.030), (u + 0.055, 0.0), (u + 0.145, 0.0), (u + 0.165, 0.030)]
        prof += [(a + p, 0.030)]
        S.exz([(x, y + S.r.uniform(0, 0.002)) for x, y in prof], -0.01, H + 0.01, ms[i])
        for z in (0.42, 1.60, 2.78):
            for r in range(0, 4, 1):
                S.dome(a + r * 0.2 + 0.10, z, 0.0, 0.0085, 0.006, M('#8d8c86', 0.5, 'metal'), 8, 3)
        S.hint('streaks', x0=a - 0.012, x1=a + 0.012, z=H, L=3.2, k=0.6)
    S.box(-0.01, W + 0.01, H - 0.05, H + 0.01, -0.020, 0.03, M('#c9c6bb', 0.5, 'metal'), 0.005)
    S.box(-0.01, W + 0.01, -0.01, 0.16, -0.012, 0.03, M('#8c7a60', 0.8, 'woodh', var=0.05), 0.005)
    S.hint('band', z0=1.98, z1=2.34, col='#3f6f86')
    S.hint('splash', k=1.3)


@tile(59, 'garage_louvres', 'infra', 'louvre')
def t59(S):
    m = M('#8f928f', 0.45, 'metal', var=0.02)
    S.quad(0, W, 0, H, 0.75, M((0.012, 0.012, 0.012), 0.95, light=0.30))
    n = 16
    p = H / n
    for i in range(n):
        z = i * p
        S.exx([(0.0, z + 0.012), (-0.012, z + 0.020), (-0.012, z + 0.034), (0.105, z + 0.172), (0.115, z + 0.162), (0.115, z + 0.150)], -0.002, W + 0.002, m, closed=True, caps=False)
    for x in (0.0, 1.6, W):
        S.box(x - 0.035, x + 0.035, -0.01, H + 0.01, 0.115, 0.19, M('#7e807d', 0.5, 'metal'), 0.005)
        S.box(x - 0.012, x + 0.012, -0.01, H + 0.01, -0.022, 0.0, m, 0.004)


@tile(60, 'mall_wall', 'interior', 'interior')
def t60(S):
    m = M((0.80, 0.79, 0.765), 0.28, 'plain', var=0.006)
    S.quad(0, W, 0, 2.86, 0.012, M((0.16, 0.155, 0.15), 0.8))
    for i in range(2):
        for a, b in ((0.0, 0.14), (0.14, 1.50), (1.50, 2.86)):
            mm = m if a else M('#8a8780', 0.3, 'plain')
            S.box(i * 1.6 + 0.004, (i + 1) * 1.6 - 0.004, a + 0.004, b - 0.004, 0.0, 0.03, mm, 0.004)
    # light cove: lip in front of a lit recess
    S.quad(0, W, 2.84, H + 0.02, 0.16, M((0.82, 0.80, 0.74), 0.6, light=0.85))
    S.box(-0.002, W + 0.002, 2.84, 2.93, -0.05, 0.03, m, 0.008)
    S.box(-0.002, W + 0.002, 3.12, H + 0.01, -0.02, 0.17, m, 0.008)
    S.hint('cove', z0=2.92, z1=3.13)


@tile(61, 'perimeter_wall', 'infra', 'wall')
def t61(S):
    m = M('#b2ac9f', 0.90, 'concrete', var=0.015)
    zt = 2.78
    S.quad(0, W, 0, zt, 0.03, JOINT)
    for i in range(2):
        S.box(i * 1.6 + 0.007, (i + 1) * 1.6 - 0.007, 0.0, zt, 0.0, 0.05, m, 0.010)
        for z in (0.55, 2.15):
            for x in (0.4, 1.2):
                S.disc(i * 1.6 + x, z, -0.0005, 0.022, M('#7c766b', 0.95), 16)
    S.box(-0.002, W + 0.002, zt, zt + 0.11, -0.05, 0.12, CONC_L, 0.012)
    S.hint('ledge', x0=0, x1=W, z=zt, t=0.11, k=1.0)
    # plain steel rail against a dark backdrop above the coping
    S.quad(0, W, zt + 0.1, H + 0.01, 0.10, m)
    r = M('#5d6265', 0.5, 'metal', var=0.01)
    for x in (0.0, 0.8, 1.6, 2.4, W):
        S.box(x - 0.022, x + 0.022, zt + 0.11, H + 0.01, 0.02, 0.06, r, 0.004)
        S.box(x - 0.05, x + 0.05, zt + 0.108, zt + 0.125, 0.0, 0.09, r, 0.003)
    S.box(-0.002, W + 0.002, 3.085, 3.125, 0.0, 0.05, r, 0.006)
    S.hint('splash', k=0.8)


@tile(62, 'station_tiles', 'interior', 'interior')
def t62(S):
    w = M((0.72, 0.72, 0.69), 0.14, 'plain', var=0.012)
    c1 = M((0.055, 0.175, 0.205), 0.13, 'plain', var=0.05)
    c2 = M((0.52, 0.33, 0.09), 0.13, 'plain', var=0.05)
    S.quad(0, W, 0, H, 0.006, M((0.36, 0.35, 0.33), 0.9))
    nx, nz = 8, 16
    px, pz = W / nx, H / nz
    for j in range(nz):
        for i in range(nx):
            m = w
            if j == 8 or j == 7:
                m = c1
            if j == 6:
                m = c2 if i % 2 == 0 else c1
            a = i * px
            ty, tz = S.r.normal(0, 0.0004, 2)
            S.box(a + 0.0022, a + px - 0.0022, j * pz + 0.0022, (j + 1) * pz - 0.0022, ty, 0.012, m, 0.003)


@tile(63, 'interior_plaster', 'interior', 'interior')
def t63(S):
    S.wall(0, W, 0, H, M((0.80, 0.79, 0.765), 0.88, 'plaster', paint=1))
