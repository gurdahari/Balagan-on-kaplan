"""Reusable building parts (windows, shutters, AC units, laundry, pipes ...) for the facade tiles. Units metres, see bkit.Geo."""
import numpy as np
from bkit import Geo, M

W = H = 3.2

# ------------------------------------------------------------------ surfaces
PL = M((0.80, 0.785, 0.755), 0.90, 'plaster', paint=1)            # wall paint area: near white, tinted by the game
PLD = M((0.74, 0.725, 0.69), 0.92, 'plaster', paint=1)            # slightly dirtier painted parts (ledges, bands)
CONC = M('#a9a398', 0.88, 'concrete', var=0.02)
CONC_L = M('#beb8ab', 0.86, 'concrete', var=0.02)
SILL = M('#c9c2b2', 0.62, 'stone', var=0.02)
MARBLE = M('#ddd6c6', 0.35, 'stone', var=0.02)
ALU_W = M('#e6e3db', 0.42, 'metal', var=0.01)
ALU_G = M('#a5a5a1', 0.36, 'metal', var=0.015)
ALU_D = M('#3a3c3f', 0.42, 'metal', var=0.015)
ALU_BR = M('#54463a', 0.40, 'metal', var=0.012)
STEEL_K = M('#23252a', 0.45, 'metal')
GALV = M('#9a9a95', 0.5, 'metal', var=0.03)
PVC_W = M('#e6e2d6', 0.48, 'plastic', var=0.012)
PVC_Y = M('#d8ceb2', 0.52, 'plastic', var=0.02)
PVC_G = M('#b9b7ad', 0.5, 'plastic', var=0.015)
PVC_B = M('#8d7a63', 0.5, 'plastic', var=0.02)
RUB = M('#17181a', 0.7)
VOID = M((0.006, 0.0065, 0.007), 0.95)
DARK = M((0.020, 0.020, 0.021), 0.9)
CABLE = M('#26262a', 0.6)
CABLE_W = M('#c9c5b8', 0.6)
WOOD = M('#8a5f3c', 0.62, 'woodv', var=0.05)
WOODH = M('#8a5f3c', 0.62, 'woodh', var=0.05)
GREEN = M('#526c5c', 0.50, 'plain', var=0.05)
GREENV = M('#526c5c', 0.50, 'metal', var=0.03)
TERRA = M('#a4603f', 0.85, 'concrete')

G_CLEAR = M((0.030, 0.037, 0.044), 0.05, 'plain', glass=1, light=1)
G_FROST = M((0.30, 0.33, 0.34), 0.32, 'plain', glass=0.55, light=0.8)


def glass(S, x0, x1, z0, z1, y, m=G_CLEAR, tilt=0.0022):
    """a pane, rocked by a fraction of a degree so that reflections differ from pane to pane"""
    a, b = S.r.normal(0, tilt, 2)
    w, h = (x1 - x0) / 2, (z1 - z0) / 2
    S.emit([(x0, y - a * w - b * h, z0), (x1, y + a * w - b * h, z0), (x1, y + a * w + b * h, z1), (x0, y - a * w + b * h, z1)], [(0, 1, 2, 3)], m)


def content(S, x0, x1, z0, z1, kind='dark', **k):
    """what is seen behind the panes of this opening, painted later by facade_post"""
    S.hint('content', x0=x0, x1=x1, z0=z0, z1=z1, what=kind, seed=int(S.r.integers(1 << 30)), **k)


# ------------------------------------------------------------------ openings
def sill(S, x0, x1, z, m=SILL, over=0.055, t=0.038, ext=0.05, dirt=1.0):
    S.box(x0 - ext, x1 + ext, z - t, z, -over, 0.12, m, 0.006)
    S.hint('sill', x0=x0 - ext, x1=x1 + ext, z=z - t, k=dirt)


def ledge(S, x0, x1, z, t=0.07, over=0.12, m=PLD, dirt=1.0):
    """concrete 'eyebrow' above a window"""
    S.box(x0, x1, z, z + t, -over, 0.02, m, 0.008)
    S.hint('ledge', x0=x0, x1=x1, z=z, t=t, k=dirt)


def slats(S, x0, x1, z0, z1, y, m, pitch=0.046, bulge=0.008, gap=0.006, broken=0.0):
    """roller shutter curtain ('trissim'): convex slats with narrow dark slots"""
    n = max(1, int(round((z1 - z0) / pitch)))
    p = (z1 - z0) / n
    t = np.linspace(-1, 1, 6)
    for i in range(n):
        zc = z1 - (i + 0.5) * p
        d = S.r.normal(0, 0.0007)
        prof = np.stack([y - bulge * (1 - t ** 2) + d, zc + t * (p - gap) / 2], 1)
        S.exx(prof, x0, x1, m, smooth=True, caps=False)
    S.quad(x0, x1, z0, z1, y + 0.004, M((0.05, 0.048, 0.044), 0.9))
    return p


def roller(S, x0, x1, z0, z1, frac, y=0.045, m=PVC_W, guide=None, pitch=0.046):
    """shutter lowered over the upper `frac` of the opening + guide rails + bottom bar"""
    g = guide or m
    S.box(x0, x0 + 0.028, z0, z1, y - 0.016, y + 0.03, g, 0.003)
    S.box(x1 - 0.028, x1, z0, z1, y - 0.016, y + 0.03, g, 0.003)
    if frac <= 0:
        return z1
    zb = z1 - (z1 - z0) * frac
    if z1 - zb > 0.08:
        slats(S, x0 + 0.026, x1 - 0.026, zb + 0.038, z1, y, m, pitch)
    S.box(x0 + 0.026, x1 - 0.026, zb, zb + 0.040, y - 0.013, y + 0.010, m, 0.004)
    return zb


def sbox(S, x0, x1, z0, z1, y=0.02, m=PVC_W, lines=2):
    """cover of the shutter box above a window: panel with shallow grooves"""
    k = lines + 1
    h = (z1 - z0) / k
    for i in range(k):
        S.box(x0, x1, z0 + i * h + 0.002, z0 + (i + 1) * h - 0.002, y, y + 0.10, m, 0.005)


def window(S, x0, x1, z0, z1, y=0.12, fr=ALU_W, sash=2, fw=0.042, sw=0.042, g=G_CLEAR, slide=True, transom=0.0, handle=True):
    """aluminium window: outer frame, sliding (or fixed) sashes, panes"""
    S.frame(x0, x1, z0, z1, fw, y - 0.030, y + 0.06, fr, 0.004)
    zt = z1 - fw
    if transom:
        S.box(x0 + fw, x1 - fw, zt - transom - fw, zt - transom, y - 0.026, y + 0.06, fr, 0.004)
        S.frame(x0 + fw, x1 - fw, zt - transom, zt, sw * 0.8, y + 0.004, y + 0.04, fr, 0.003)
        glass(S, x0 + fw + sw * 0.8, x1 - fw - sw * 0.8, zt - transom + sw * 0.8, zt - sw * 0.8, y + 0.026, g)
        zt = zt - transom - fw
    w = (x1 - x0 - 2 * fw) / sash
    for i in range(sash):
        a = x0 + fw + i * w - (0.021 if i and slide else 0)
        b = x0 + fw + (i + 1) * w + (0.021 if i < sash - 1 and slide else 0)
        yy = y + (0.0 if (i % 2) else 0.026) if slide else y
        S.frame(a, b, z0 + fw, zt, sw, yy, yy + 0.034, fr, 0.0035)
        glass(S, a + sw, b - sw, z0 + fw + sw, zt - sw, yy + 0.018, g)
        if handle and slide:
            hx = b - sw * 0.5 if i % 2 == 0 else a + sw * 0.5
            S.box(hx - 0.007, hx + 0.007, (z0 + zt) / 2 - 0.06, (z0 + zt) / 2 + 0.06, yy - 0.007, yy + 0.01, RUB, 0.002)


def bars(S, x0, x1, z0, z1, y=-0.03, m=None, nx=9, belly=False):
    """window grille"""
    m = m or M('#d9d6cc', 0.5, 'metal')
    r = 0.0075
    for z in (z0, z1, (z0 + z1) / 2):
        S.box(x0, x1, z - 0.010, z + 0.010, y - 0.006, y + 0.006, m, 0.002)
    for x in np.linspace(x0, x1, nx):
        S.box(x - r, x + r, z0, z1, y - 0.008, y + 0.008, m, 0.003)
    for x in (x0, x1):
        for z in (z0, z1):
            S.box(x - 0.010, x + 0.010, z - 0.01, z + 0.01, y, 0.02, m, 0.002)


# ------------------------------------------------------------------ services
def plate_hole(S, x0, x1, z0, z1, cx, cz, R, y, m, n=48):
    """rectangular plate with a round hole"""
    a = np.concatenate([np.linspace(0, 2 * np.pi, n, endpoint=False), [np.arctan2(z - cz, x - cx) % (2 * np.pi) for x in (x0, x1) for z in (z0, z1)]])
    a = np.unique(np.round(a, 6))
    c, s = np.cos(a), np.sin(a)
    with np.errstate(divide='ignore'):
        tx = np.where(c > 1e-9, (x1 - cx) / c, np.where(c < -1e-9, (x0 - cx) / c, 1e9))
        tz = np.where(s > 1e-9, (z1 - cz) / s, np.where(s < -1e-9, (z0 - cz) / s, 1e9))
    t = np.minimum(tx, tz)
    k = len(a)
    inn = np.stack([cx + R * c, np.full(k, y), cz + R * s], 1)
    out = np.stack([cx + t * c, np.full(k, y), cz + t * s], 1)
    lip = np.stack([cx + (R - 0.01) * c, np.full(k, y + 0.03), cz + (R - 0.01) * s], 1)
    i = np.arange(k)
    j = (i + 1) % k
    S.emit(np.concatenate([inn, out, lip]), np.concatenate([np.stack([i, i + k, j + k, j], 1), np.stack([i, j, j + 2 * k, i + 2 * k], 1)]), m)


def shell(S, x0, x1, z0, z1, y0, y1, m):
    for a, b, c, d in ((x0, x0, z0, z1), (x1, x1, z0, z1)):
        S.emit([(a, y0, c), (a, y1, c), (a, y1, d), (a, y0, d)], [(0, 1, 2, 3)], m)
    for z in (z0, z1):
        S.emit([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m)


def ac(S, x, z, w=0.80, h=0.55, d=0.27, m=None, pipe=(0.13, 0.35), brackets=True, stain=1.0, flip=False):
    """outdoor unit of a split air conditioner on steel brackets"""
    m = m or M('#dcd8cb', 0.5, 'metal', var=0.02)
    y1 = -0.075
    y0 = y1 - d
    f = (lambda q: x + w - (q - x)) if flip else (lambda q: q)
    cx, cz, R = f(x + w * 0.40), z + h * 0.50, h * 0.405
    shell(S, x, x + w, z, z + h, y0, y1, m)
    S.quad(x, x + w, z, z + h, y1, m)
    plate_hole(S, x, x + w, z, z + h, cx, cz, R, y0, m)
    S.disc(cx, cz, y0 + 0.055, R + 0.02, M((0.030, 0.030, 0.031), 0.8), 32)
    # blades and hub
    bl = M((0.075, 0.075, 0.075), 0.5)
    for k in range(4):
        a = np.linspace(0, 1.05, 6) + k * np.pi / 2 + 0.3
        rr = np.array([0.05, R * 0.93])
        v = [(cx + r * np.cos(q + 0.25 * (r > 0.1)), y0 + 0.035 + 0.018 * (i / 5), cz + r * np.sin(q + 0.25 * (r > 0.1))) for i, q in enumerate(a) for r in rr]
        S.emit(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], bl, True)
    S.dome(cx, cz, y0 + 0.035, 0.05, 0.02, bl, 16, 4)
    # guard
    gm = M('#c9c5b8', 0.5, 'metal')
    for r in np.linspace(0.055, R - 0.004, 7):
        S.ring(cx, cz, y0 - 0.008, r, 0.0032, gm, 40, 5)
    for k in range(6):
        a = k * np.pi / 6
        dx, dz = np.cos(a) * R, np.sin(a) * R
        S.tube([(cx - dx, y0 - 0.005, cz - dz), (cx + dx, y0 - 0.005, cz + dz)], 0.0035, gm, 5)
    S.dome(cx, cz, y0 - 0.006, 0.042, 0.008, gm, 16, 3)
    # lid, seams, service cover, louvres, blank label
    S.box(x - 0.008, x + w + 0.008, z + h - 0.028, z + h + 0.004, y0 - 0.009, y1 + 0.01, m, 0.005)
    sx = f(x + w * 0.80)
    S.box(sx - 0.0025, sx + 0.0025, z, z + h - 0.03, y0 - 0.0015, y0 + 0.01, M('#8d897e', 0.7), 0.001)
    xx = sorted((f(x + w * 0.83), f(x + w * 0.965)))
    for k in range(6):
        S.box(xx[0], xx[1], z + h * 0.62 + k * 0.021, z + h * 0.62 + k * 0.021 + 0.008, y0 - 0.002, y0 + 0.01, M('#5e5b54', 0.8), 0.001)
    S.box(xx[0], xx[1], z + 0.05, z + 0.17, y0 - 0.012, y0 + 0.01, m, 0.006)
    S.box(xx[0] + 0.01, xx[1] - 0.02, z + h * 0.42, z + h * 0.50, y0 - 0.002, y0 + 0.01, M('#b9b9b4', 0.4, 'metal'), 0.001)
    for k in (0.12, 0.80):
        a = x + w * k
        S.box(a, a + 0.05, z - 0.030, z + 0.004, y0 + 0.04, y0 + 0.08, RUB, 0.003)
        if brackets:
            S.box(a + 0.006, a + 0.044, z - 0.062, z - 0.030, y0 - 0.02, 0.0, GALV, 0.003)
            S.box(a + 0.006, a + 0.044, z - 0.25, z - 0.03, -0.008, 0.0, GALV, 0.002)
            S.emit([(a + 0.012, y0 + 0.05, z - 0.045), (a + 0.038, y0 + 0.05, z - 0.045), (a + 0.038, -0.008, z - 0.23), (a + 0.012, -0.008, z - 0.23)], [(0, 1, 2, 3)], GALV)
            S.hint('rust', x=a + 0.025, z=z - 0.24, L=0.30, k=0.5 * stain)
    # insulated pipes to a hole in the wall
    if pipe:
        px, pz = pipe
        ex = f(x + w - 0.03)
        sg = -1 if flip else 1
        t = np.linspace(0, 1, 14)
        for off, r, mm in ((0.0, 0.021, M('#d5d0c2', 0.7, 'fabric')), (0.040, 0.014, M('#c6c1b3', 0.7, 'fabric')), (0.066, 0.0055, CABLE)):
            xs = ex + sg * (0.03 + (px + off - 0.03) * np.sin(np.clip(t * 1.6, 0, 1) * np.pi / 2))
            zs = z + 0.13 + off * 0.6 + (h - 0.13 + pz - off * 0.8) * t ** 1.35
            ys = np.interp(t, [0, 0.25, 0.5, 0.95, 1], [y1 - 0.10, y1 - 0.04, -0.025, -0.022, 0.03])
            S.tube(np.stack([xs, ys, zs], 1), r, mm, 8)
        S.hint('rust', x=ex + sg * px, z=z + h + pz - 0.02, L=0.18, k=0.3 * stain)
    if stain:
        S.hint('drip', x=cx + 0.05, z=z - 0.03, L=0.9, k=0.9 * stain)


def pipe_v(S, x, z0, z1, r=0.052, m=PVC_G, y=None, clips=(0.55, 2.15), joints=(1.38,), dirt=0.6):
    y = -(r + 0.025) if y is None else y
    S.tube([(x, y, z0), (x, y, (z0 + z1) / 2), (x, y, z1)], r, m, 16, caps=False)
    for z in joints:
        S.tube([(x, y, z), (x, y, z + 0.075)], r + 0.008, m, 16)
    for z in clips:
        S.box(x - r - 0.018, x + r + 0.018, z, z + 0.026, y - r - 0.004, 0, GALV, 0.003)
        S.hint('rust', x=x + r + 0.01, z=z, L=0.22, k=0.35 * dirt)


def pipe(S, pts, r, m, n=10):
    S.tube(pts, r, m, n)


def cable(S, pts, r=0.006, m=CABLE, sag=0.0, k=10):
    """cable through the points, optional sag between them"""
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        for t in np.linspace(0, 1, k, endpoint=False):
            q = a + (b - a) * t
            q[2] -= sag * 4 * t * (1 - t)
            out.append(q)
    out.append(np.asarray(pts[-1], float))
    S.tube(out, r, m, 6)


def vent(S, cx, cz, w=0.2, h=0.2, m=PVC_W, n=6, y=0.0):
    S.frame(cx - w / 2, cx + w / 2, cz - h / 2, cz + h / 2, 0.018, y - 0.018, y + 0.01, m, 0.003)
    S.quad(cx - w / 2 + 0.015, cx + w / 2 - 0.015, cz - h / 2 + 0.015, cz + h / 2 - 0.015, y - 0.001, DARK)
    hh = (h - 0.036) / n
    for i in range(n):
        z = cz - h / 2 + 0.018 + i * hh
        S.emit([(cx - w / 2 + 0.016, y - 0.016, z), (cx + w / 2 - 0.016, y - 0.016, z), (cx + w / 2 - 0.016, y - 0.003, z + hh * 0.75), (cx - w / 2 + 0.016, y - 0.003, z + hh * 0.75)], [(0, 1, 2, 3)], m)
    S.hint('drip', x=cx, z=cz - h / 2, L=0.35, k=0.35)


def lamp(S, cx, cz, r=0.085, rz=0.12, y=0.0, light=1.0, body=None):
    """oval bulkhead light"""
    b = body or M('#d9d6cd', 0.5, 'metal')
    n = 24
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    S.prism(np.stack([cx + (r + 0.018) * np.cos(t), cz + (rz + 0.018) * np.sin(t)], 1), y - 0.035, y, b, 0.008)
    S.dome(cx, cz, y - 0.033, r, 0.05, M((0.62, 0.62, 0.58), 0.35, 'plain', light=light), 24, 6, rz)
    S.box(cx - 0.006, cx + 0.006, cz - rz, cz + rz, y - 0.090, y - 0.03, b, 0.002)


def cloth(S, x0, x1, ztop, zbot, y, col, seed=0, stripes=None, fold=0.018, taper=0.0, sway=0.0):
    """a hanging piece of laundry"""
    r = np.random.default_rng(seed)
    k = r.uniform(1.2, 2.6, 3) * np.array([1, 2.1, 3.7]) / (x1 - x0)
    ph = r.uniform(0, 6.28, 3)
    am = np.array([1, 0.5, 0.25]) * fold

    def fy(X, Z):
        t = np.clip((ztop - Z) / max(ztop - zbot, 1e-3), 0, 1)
        return y - sum(am[i] * np.sin(2 * np.pi * k[i] * X + ph[i] + 0.8 * t * (i - 1)) for i in range(3)) * (0.35 + 0.65 * t)

    def fz(X, Z):
        t = np.clip((ztop - Z) / max(ztop - zbot, 1e-3), 0, 1)
        return 0.014 * np.sin(2 * np.pi * k[0] * X + ph[1]) * t - 0.006 * np.sin(np.pi * (X - x0) / (x1 - x0)) * (1 - t)

    def fx(X, Z):
        t = np.clip((ztop - Z) / max(ztop - zbot, 1e-3), 0, 1)
        return -(X - (x0 + x1) / 2) * taper * t + sway * t
    c0 = np.asarray(M(col).col)

    def cf(X, Z):
        c = np.broadcast_to(c0, X.shape + (3,)).copy()
        if stripes:
            s2, per, axis = stripes
            q = X if axis == 'x' else Z
            c[(np.floor(q / per) % 2) == 0] = np.asarray(M(s2).col)
        return c
    nx, nz = max(6, int((x1 - x0) / 0.018)), max(6, int((ztop - zbot) / 0.03))
    S.sheet(x0, x1, zbot, ztop, nx, nz, fy, M(col, 0.92, 'fabric'), fx=fx, fz=fz, col=cf)
    for q in np.linspace(x0 + 0.03, x1 - 0.03, 2 if x1 - x0 < 0.6 else 3):
        S.box(q - 0.006, q + 0.006, ztop - 0.035, ztop + 0.03, y - 0.022, y + 0.01, M(['#c9a24a', '#4b7ba0', '#b5523f'][int(r.integers(3))], 0.6), 0.002)


def shirt(S, cx, ztop, y, col, seed=0, w=0.46, h=0.62, stripes=None):
    cloth(S, cx - w / 2, cx + w / 2, ztop, ztop - h, y, col, seed, stripes, 0.014, 0.05)
    cloth(S, cx - w / 2 - 0.13, cx - w / 2 + 0.03, ztop - 0.02, ztop - 0.27, y + 0.004, col, seed + 1, stripes, 0.006, 0.1)
    cloth(S, cx + w / 2 - 0.03, cx + w / 2 + 0.13, ztop - 0.02, ztop - 0.27, y + 0.004, col, seed + 2, stripes, 0.006, 0.1)


def lines(S, x0, x1, z, reach=0.48, n=4):
    """laundry rack: two arms with cords"""
    a = M('#bcb9af', 0.5, 'metal')
    for x in (x0, x1):
        S.box(x - 0.010, x + 0.010, z - 0.014, z + 0.014, -reach, 0, a, 0.003)
        S.box(x - 0.022, x + 0.022, z - 0.07, z + 0.05, -0.010, 0, a, 0.003)
        S.hint('rust', x=x, z=z - 0.07, L=0.25, k=0.45)
    for i in range(n):
        y = -0.12 - i * (reach - 0.14) / max(n - 1, 1)
        S.tube([(x0, y, z + 0.004), ((x0 + x1) / 2, y, z - 0.008 - 0.004 * i), (x1, y, z + 0.004)], 0.0032, M('#8fa39a', 0.6), 5)


def planter(S, x0, x1, z, y=-0.20, d=0.17, h=0.16, m=None, plant='#4f6f35', bloom='#b5364a', height=0.24, seed=0, dens=1.0):
    """window box with leafy plants"""
    m = m or M('#8c5a43', 0.75, 'plastic')
    S.box(x0, x1, z, z + h, y, y + d, m, 0.008)
    S.box(x0 - 0.008, x1 + 0.008, z + h - 0.025, z + h, y - 0.008, y + d, m, 0.006)
    r = np.random.default_rng(seed)
    n = int((x1 - x0) * 420 * dens)
    P = np.stack([r.uniform(x0 + 0.02, x1 - 0.02, n), r.uniform(y - 0.03, y + d, n), z + h + r.beta(1.4, 1.6, n) * height - 0.05], 1)
    hang = r.random(n) < 0.22
    P[hang, 2] -= r.uniform(0.02, 0.16, hang.sum())
    P[hang, 1] = y - r.uniform(0.01, 0.05, hang.sum())
    D = np.stack([r.normal(0, 1, n), r.normal(-0.5, 0.5, n), r.normal(0.35, 0.7, n)], 1)
    N = np.stack([r.normal(0, 0.5, n), r.normal(-1, 0.3, n), r.normal(0.6, 0.4, n)], 1)
    c0 = np.asarray(M(plant).col)
    t = r.uniform(0.6, 1.5, (n, 1))
    col = c0 * t * np.array([1, 1, 1]) + np.array([0.02, 0.02, 0]) * (t > 1.2)
    S.leaves(P, D, N, r.uniform(0.045, 0.085, n), r.uniform(0.035, 0.06, n), M(plant, 0.6, 'plain'), col, seg=3)
    if bloom:
        k = int((x1 - x0) * 55 * dens)
        P = np.stack([r.uniform(x0 + 0.03, x1 - 0.03, k), np.full(k, y - 0.045), z + h + r.uniform(0.02, height, k)], 1)
        c = np.asarray(M(bloom).col) * r.uniform(0.7, 1.3, (k, 1))
        for q in range(5):
            a = q * 1.2566
            S.leaves(P, np.tile([np.cos(a), -0.2, np.sin(a)], (k, 1)), np.tile([0, -1, 0.2], (k, 1)), 0.022, 0.020, M(bloom, 0.7), c, seg=2)


def louvres(S, x0, x1, z0, z1, y, m, pitch=0.05, depth=0.03, thick=0.007, back=True, gap=0.25):
    """fixed inclined slats (rain side down)"""
    n = max(1, int(round((z1 - z0) / pitch)))
    p = (z1 - z0) / n
    for i in range(n):
        z = z0 + i * p
        q = p * (1 - gap)
        S.exx([(y, z), (y, z + thick), (y + depth, z + q), (y + depth, z + q - thick)], x0, x1, m, closed=True, caps=False)
    if back:
        S.quad(x0, x1, z0, z1, y + depth + 0.004, DARK)


def lshutter(S, x0, x1, z0, z1, y, m, mh=None, rail=0.075, pitch=0.045, mid=True, t=0.035):
    """hinged timber leaf with louvres"""
    mh = mh or m
    S.box(x0, x0 + rail, z0, z1, y, y + t, m, 0.005)
    S.box(x1 - rail, x1, z0, z1, y, y + t, m, 0.005)
    zs = [z0, (z0 + z1) / 2, z1] if mid else [z0, z1]
    for z in zs:
        a = z if z == z0 else (z - rail if z == z1 else z - rail / 2)
        S.box(x0 + rail, x1 - rail, a, a + rail, y, y + t, mh, 0.005)
    lo = z0 + rail
    for k in range(len(zs) - 1):
        hi = zs[k + 1] - (rail if k == len(zs) - 2 else rail / 2)
        louvres(S, x0 + rail, x1 - rail, lo, hi, y + 0.006, mh, pitch, 0.024, 0.007)
        lo = zs[k + 1] + rail / 2


def slabs(S, xs, zs, m, y=0.0, t=0.03, gap=0.006, bev=0.003, back=None, skip=()):
    """cladding: one box per slab on the grid lines xs / zs"""
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            if (i, j) in skip:
                continue
            S.box(xs[i] + gap / 2, xs[i + 1] - gap / 2, zs[j] + gap / 2, zs[j + 1] - gap / 2, y, y + t, m, bev)
            S.quad(xs[i], xs[i + 1], zs[j], zs[j + 1], y + t * 0.8, back or M('#3d3a35', 0.95))


def cwall(S, xs, zs, fr, g=G_CLEAR, mw=0.05, mt=0.05, y=0.0, cap=0.05, span=(), sg=None, tilt=0.0022, inset=0.02):
    """curtain wall on grid lines xs / zs. span: rows that are opaque spandrels (material sg)"""
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            glass(S, xs[i], xs[i + 1], zs[j], zs[j + 1], y + inset, sg if j in span else g, tilt)
    for x in xs:
        S.box(x - mw / 2, x + mw / 2, zs[0], zs[-1], y - cap, y + inset + 0.01, fr, 0.004)
    for z in zs:
        S.box(xs[0], xs[-1], z - mt / 2, z + mt / 2, y - cap * 0.6, y + inset + 0.01, fr, 0.004)
