"""The 32 tileable ground / building materials (mat_c.webp, mat_n.webp, mat.json).

  python materials.py build [ids..]     compute materials into the work folder (1024 px, stored at 512 px)
  python materials.py preview [ids..]   lit 3x3 tiling + 1:1 crop per material, for looking at
  python materials.py atlas             assemble the webp atlases

Grass (6), leaves on soil (7), ballast (19) and hedge (21) start from Blender renders: run mat_render.py for them first
(without its output a plainer numpy version is used).
Change one material: edit its function here, run `build <id>`, look at `preview <id>`, then `atlas`.
All albedo values are linear and were chosen from measured ranges (asphalt 0.08-0.14, concrete 0.3-0.45, whitewash 0.7-0.8 ...).
"""
import json, os, sys, time
import numpy as np
from texlib import *

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex'))
N = 1024
MATS = {}


def mat(i, name):
    def deco(f):
        MATS[i] = (name, f)
        return f
    return deco


def pack(metres, alb, h=None, rough=0.9, ao=None, nrm=None, mean=None, nk=1.0, aok=1.0):
    """finish a material: relief -> normal, AO into albedo, optional exact mean luminance"""
    mpp = metres / alb.shape[0]
    if nrm is None:
        nrm = normal(h, mpp, nk)
    if ao is None:
        ao = cavity(h, mpp, k=aok)
    a = alb * ao[..., None]
    if mean:
        a = a * (mean / lum(a).mean())
    r = np.broadcast_to(np.asarray(rough, np.float32), a.shape[:2])
    return dict(metres=metres, c=np.clip(a, 0, 1).astype(np.float32), n=nrm.astype(np.float32), r=np.clip(r, 0.03, 1).astype(np.float32))


def gather(a, ox, oy, flip=None):
    """per-pixel integer offset lookup (random texture offset per block)"""
    n, m = a.shape[:2]
    yy, xx = np.mgrid[0:n, 0:m]
    if flip is not None:
        xx = np.where(flip, m - 1 - xx, xx)
    return a[(yy + oy.astype(np.int64)) % n, (xx + ox.astype(np.int64)) % m]


def specks(n, cells, seed, frac, size, jitter=0.95, soft=0.35, wob=0.25):
    """scattered blobs: coverage mask, id (random per blob). frac = share of cells that carry one, size = radius in cell widths"""
    w = (spec(n, seed + 7, cells, cells * 4, 0.5) * wob * 0.5, spec(n, seed + 8, cells, cells * 4, 0.5) * wob * 0.5)
    f1, f2, idn, dx, dy = worley(n, cells, cells, seed, jitter, warpxy=w)
    on = pick(idn, seed + 1) < frac
    rad = size * pick(idn, seed + 2, 0.55, 1.15)
    m = smooth(rad, rad * (1 - soft), f1) * on
    return m.astype(np.float32), idn, f1 / np.maximum(rad, 1e-6)


# ------------------------------------------------------------------ roads and pavements
def _asphalt_base(M, seed, bind, stones, expose=0.55, mott=0.06):
    n = N
    a1, i1, d1 = specks(n, int(M / 0.0125), seed, expose, 0.62)
    a2, i2, d2 = specks(n, int(M / 0.0075), seed + 20, 0.62, 0.62)
    base = ramp(n01(spec(n, seed + 1, 60, 400, 0.4), 0.3), [(0, bind[0]), (1, bind[1])])
    st = ramp(pick(i1, seed + 3), stones)
    sf = ramp(pick(i2, seed + 4), stones)
    c = mix(base, sf, a2 * 0.55)
    c = mix(c, st, a1 * 0.8)
    big = spec(n, seed + 5, 2, 14, 1.1)
    c = c * (1 + mott * np.clip(big, -2.2, 2.2))[..., None]
    h = 0.0016 * a1 * np.sqrt(np.clip(1 - d1 ** 2 * 0.8, 0, 1)) + 0.0009 * a2 + 0.0004 * spec(n, seed + 6, 40, 300, 0.6)
    r = 0.93 - 0.14 * a1 - 0.06 * a2 + 0.02 * big
    return c, h, r, a1


@mat(0, 'asphalt')
def asphalt():
    M = 3.0
    c, h, r, a1 = _asphalt_base(M, 11, ((0.052, 0.052, 0.053), (0.082, 0.080, 0.078)),
                                [(0, (0.07, 0.07, 0.072)), (0.45, (0.12, 0.117, 0.112)), (0.8, (0.17, 0.163, 0.152)), (1, (0.27, 0.25, 0.225))], mott=0.028)
    dust = smooth(0.35, 0.95, uni(spec(N, 77, 9, 120, 0.9)))
    c = mix(c, (0.155, 0.145, 0.128), dust * 0.10)
    # single lost stones: tiny dark pits
    pit, _, _ = specks(N, int(M / 0.05), 78, 0.16, 0.13, wob=0.5)
    c = mix(c, (0.03, 0.03, 0.03), pit * 0.6)
    return pack(M, c, h - 0.0015 * pit, r, mean=0.105)


@mat(1, 'asphalt_worn')
def asphalt_worn():
    M = 4.0
    c, h, r, a1 = _asphalt_base(M, 41, ((0.078, 0.076, 0.073), (0.115, 0.111, 0.105)),
                                [(0, (0.09, 0.09, 0.09)), (0.4, (0.15, 0.145, 0.137)), (0.8, (0.21, 0.20, 0.182)), (1, (0.31, 0.29, 0.26))], 0.66, 0.035)
    c2, h2, r2, _ = _asphalt_base(M, 61, ((0.052, 0.052, 0.053), (0.078, 0.077, 0.076)),
                                  [(0, (0.065, 0.065, 0.067)), (0.6, (0.105, 0.103, 0.100)), (1, (0.19, 0.182, 0.17))], 0.5, 0.03)
    # three overlapping, low-contrast repair patches of different age (no long straight trench: it would show as a stripe when tiled)
    wob = spec(N, 90, 4, 80, 1.0) * 0.012
    yy, xx = (np.mgrid[0:N, 0:N].astype(np.float32) + 0.5) * M / N
    pm = np.zeros((N, N), np.float32)
    dmin = np.full((N, N), 9.0, np.float32)
    for x0, y0, wx, wy, a, k in ((0.95, 0.85, 0.62, 0.33, 0.10, 0.42), (2.75, 2.35, 0.40, 0.70, -0.07, 0.36), (1.35, 3.05, 0.66, 0.26, 0.04, 0.28), (3.35, 0.45, 0.30, 0.42, 0.16, 0.22)):
        u = (xx - x0 + M / 2) % M - M / 2
        v = (yy - y0 + M / 2) % M - M / 2
        uu, vv = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a)
        q1, q2 = np.abs(uu) - wx + 0.05, np.abs(vv) - wy + 0.05
        d = np.hypot(np.maximum(q1, 0), np.maximum(q2, 0)) + np.minimum(np.maximum(q1, q2), 0) - 0.05 + wob
        pm = np.maximum(pm, smooth(0.030, -0.030, d) * k)
        dmin = np.minimum(dmin, np.abs(d) + (0.5 - k) * 0.02)
    ragged = smooth(0.35, 0.65, n01(spec(N, 91, 30, 200, 0.7)))
    wear = pm * (1 - 0.35 * smooth(0.5, 0.95, uni(spec(N, 92, 3, 40, 1.0))))
    c = mix(c, c2, wear)
    h = h * (1 - pm) + (h2 + 0.0025) * pm
    r = r * (1 - pm) + r2 * pm
    seal = smooth(0.020, 0.010, dmin + spec(N, 93, 4, 40, 0.9) * 0.004) * ragged * 0.5
    rr = np.random.default_rng(5)
    cv = Canvas(N, M, 2)
    cracks(cv, rr, 26, 0.8, 0.0045, 1.0, 1.0, 0.42)
    fine = cv.get()
    f1, f2, idn, _, _ = worley(N, 34, 34, 95, 0.95, warpxy=(spec(N, 96, 8, 80, 1.0) * 0.10, spec(N, 97, 8, 80, 1.0) * 0.10))
    allig = smooth(0.05, 0.012, f2 - f1) * smooth(0.62, 0.95, uni(spec(N, 98, 2, 9, 1.0))) * 0.7 * (1 - pm)
    cr = np.clip(fine * (1 - 0.6 * pm) + allig, 0, 1)
    cv = Canvas(N, M, 2)
    for x0, y0, a, L in ((0.3, 1.75, 0.35, 1.5), (2.0, 1.25, -0.5, 1.2), (2.1, 3.85, 0.9, 1.3), (0.6, 2.6, 2.2, 0.9), (3.4, 3.1, 1.7, 1.0)):
        p = wander(rr, x0, y0, a, L, 0.03, 0.26, 0.10)
        cv.line(p, 0.017 * (0.7 + 0.5 * rr.random(len(p))), 1.0)
    tar = np.clip(cv.get(1.0), 0, 1)
    tar = smooth(0.3, 0.75, tar + 0.14 * spec(N, 99, 40, 200, 0.7) * (tar > 0.02)) * 0.8
    c = mix(c, (0.024, 0.023, 0.022), np.clip(cr, 0, 1) * 0.75)
    bit = np.clip(np.maximum(seal, tar), 0, 1)
    c = mix(c, (0.034, 0.034, 0.035), bit * 0.72)
    h = h - 0.003 * np.clip(blur(cr, 0.8), 0, 1)
    h = h * (1 - bit * 0.7) + bit * 0.7 * (0.0010 + pm * 0.002)
    r = r * (1 - bit) + bit * 0.62
    dust = smooth(0.35, 1.0, uni(spec(N, 100, 8, 120, 0.9)))
    c = mix(c, (0.19, 0.175, 0.15), dust * 0.14 * (1 - bit))
    return pack(M, c, h, r, mean=0.125)


def _sand_joint(seed):
    return ramp(n01(spec(N, seed, 40, 400, 0.5)), [(0, (0.09, 0.08, 0.065)), (1, (0.22, 0.195, 0.155))])


def _paver(M, b, base, seed, gap, relief=0.004, grain=1.0, chips=0.5, tilt=0.006):
    """concrete paver look on a Blocks layout. base = colour per pixel"""
    n = N
    g1 = spec(n, seed + 1, 90, 500, 0.3)
    g2 = spec(n, seed + 2, 12, 120, 0.9)
    sp, isp, _ = specks(n, int(M / 0.007), seed + 3, 0.5, 0.55)
    spc = pick(isp, seed + 4, -1, 1)
    c = base * (1 + grain * (0.045 * g1 + 0.05 * np.clip(g2, -2.5, 2.5)) + 0.13 * sp * spc)[..., None]
    chip = smooth(0.0, 1.0, (spec(n, seed + 5, 10, 90, 0.8) - 1.25)) * chips
    e = b.e - 0.010 * chip + 0.0011 * spec(n, seed + 6, 25, 200, 0.7)
    top = smooth(gap * 0.5 - 0.0005, gap * 0.5 + 0.0035, e)
    bev = smooth(gap * 0.5, gap * 0.5 + 0.008, e)
    j = _sand_joint(seed + 7)
    # sand creeps over the edges, moss dark in the joints
    c = mix(j, c * (0.80 + 0.20 * bev)[..., None], top)
    h = relief * (0.35 * top + 0.65 * bev) + b.tilt(seed + 8, tilt) * top + 0.00025 * g1 * grain + 0.0004 * g2 * top + b.gauss(seed + 9, 0.0006) * top
    r = 0.9 - 0.04 * sp + 0.05 * (1 - top)
    return c, h, r, top, bev


def _street_dirt(c, seed, gum=26, amount=1.0, tone=(0.12, 0.105, 0.085)):
    n = N
    d = smooth(0.42, 1.0, uni(spec(n, seed, 2.5, 40, 1.15)))
    c = mix(c, c * 0.72 + np.array(tone, np.float32) * 0.12, d * 0.42 * amount)
    d2 = smooth(0.70, 1.0, uni(spec(n, seed + 1, 8, 90, 0.9)))
    c = mix(c, c * 0.62, d2 * 0.28 * amount)
    # old chewing gum and drips
    rr = np.random.default_rng(seed + 2)
    cv = Canvas(n, 1.0, 2)
    for _ in range(int(gum)):
        s = rr.uniform(0.0035, 0.0085)
        cv.disc(rr.random(), rr.random(), s, rr.uniform(0.35, 0.9), s * rr.uniform(0.7, 1.2))
    g = cv.get(0.8)
    return mix(c, c * 0.42 + 0.012, g * 0.75 * amount)


@mat(2, 'pavers_grey')
def pavers_grey():
    M = 2.0
    b = running_bond(Blocks(N, M), 10, 20).done(0.004, 0.0)
    t = b.gauss(3, 1.0)
    warm = b.rnd(4)
    base = mix(np.array((0.335, 0.325, 0.305), np.float32), np.array((0.345, 0.318, 0.272), np.float32), warm) * (1 + 0.085 * np.clip(t, -2, 2))[..., None]
    base = mix(base, base * 0.86, (b.rnd(5) > 0.92) * 1.0)
    c, h, r, top, bev = _paver(M, b, base, 210, 0.0045)
    c = _street_dirt(c, 230, 24)
    return pack(M, c, h, r, mean=0.285, aok=0.8)


def spread_mix(b, seed):
    """uniform 0..1 per block, swapped around until neighbours differ (no accidental clusters that would show when tiled)"""
    r = np.random.default_rng(seed)
    v = np.linspace(0, 1, b.count)
    r.shuffle(v)
    cx = np.array([q[0] + q[2] / 2 for q in b.r])
    cy = np.array([q[1] + q[3] / 2 for q in b.r])
    dx = np.abs(cx[:, None] - cx[None])
    dy = np.abs(cy[:, None] - cy[None])
    d = np.hypot(np.minimum(dx, b.mx - dx), np.minimum(dy, b.my - dy))
    w = np.exp(-(d / (np.median(b.bw) * 1.1)) ** 2)
    np.fill_diagonal(w, 0)
    for _ in range(9000):
        i, j = r.integers(0, b.count, 2)
        z = v - 0.5
        e0 = z[i] * (w[i] @ z) + z[j] * (w[j] @ z)
        z[i], z[j] = z[j], z[i]
        if z[i] * (w[i] @ z) + z[j] * (w[j] @ z) < e0:
            v[i], v[j] = v[j], v[i]
    return v.astype(np.float32)


@mat(3, 'pavers_mixed')
def pavers_mixed():
    M = 2.0
    b = herringbone(Blocks(N, M), 0.1).done(0.004, 0.0)
    k = spread_mix(b, 31)[b.id]
    beige = mix(np.array((0.46, 0.365, 0.25), np.float32), np.array((0.40, 0.335, 0.25), np.float32), b.rnd(32))
    red = mix(np.array((0.325, 0.155, 0.108), np.float32), np.array((0.275, 0.145, 0.108), np.float32), b.rnd(33))
    brown = np.array((0.30, 0.215, 0.158), np.float32)
    base = mix(beige, red, (k > 0.52).astype(np.float32))
    base = mix(base, brown, (k > 0.9).astype(np.float32))
    base = base * (1 + 0.09 * np.clip(b.gauss(34), -2, 2))[..., None]
    # pigment wears off: greyer cloudy patches
    wear = smooth(0.35, 0.95, uni(spec(N, 35, 5, 80, 1.0)))
    base = mix(base, lum(base)[..., None] * np.array((1.06, 1.0, 0.9), np.float32) * 1.05, wear * 0.38)
    c, h, r, top, bev = _paver(M, b, base, 330, 0.0045)
    c = _street_dirt(c, 350, 16, 0.9)
    return pack(M, c, h, r, mean=0.265, aok=0.8)


@mat(4, 'plaza_limestone')
def plaza_limestone():
    M = 3.2
    hs = [0.4, 0.6, 0.4, 0.4, 0.6, 0.4, 0.4]
    b = random_courses(Blocks(N, M), hs, 0.5, 1.0, 7, 0.14).done(0.002, 0.0)
    ox, oy = b.rnd(41, 0, N), b.rnd(42, 0, N)
    clouds = gather(spec(N, 43, 3, 60, 1.25), ox, oy)
    veins = np.where(b.rnd(57) > 0.5, gather(spec(N, 44, 4, 80, 1.1, ax=0.5), ox, oy), gather(spec(N, 58, 4, 80, 1.1, ay=0.5), ox, oy))
    base = ramp(n01(clouds, 0.25), [(0, '#cfc1a5'), (0.35, '#dacdb4'), (0.65, '#e1d7c2'), (1, '#eae2d1')])
    base = mix(base, hexl('#c4ad85'), smooth(1.2, 2.6, veins) * 0.4)
    base = base * (1 + 0.055 * np.clip(b.gauss(45), -2, 2))[..., None]
    base = mix(base, base * np.array((1.03, 0.97, 0.88), np.float32), b.rnd(46))
    # fossil shell fragments, pits
    sh, ish, _ = specks(N, int(M / 0.03), 47, 0.22, 0.42, wob=0.7)
    base = mix(base, base * (0.86 + 0.26 * pick(ish, 48))[..., None], sh * 0.8)
    pit, ip, _ = specks(N, int(M / 0.016), 49, 0.10, 0.36, wob=0.6)
    pit *= smooth(0.4, 0.8, n01(spec(N, 50, 4, 40, 1.0)))
    base = mix(base, hexl('#8f7c5c'), pit * 0.65)
    gap = 0.006
    e = b.e + 0.0007 * spec(N, 51, 25, 200, 0.7)
    top = smooth(gap * 0.5 - 0.001, gap * 0.5 + 0.0025, e)
    joint = ramp(n01(spec(N, 52, 30, 300, 0.6)), [(0, '#6f6656'), (1, '#a39a86')])
    c = mix(joint, base, top)
    g = spec(N, 53, 120, 500, 0.2)
    c = c * (1 + 0.022 * g)[..., None]
    c = _street_dirt(c, 54, 14, 0.55, (0.2, 0.17, 0.12))
    h = 0.0035 * top + b.tilt(55, 0.0022) * top - 0.0012 * blur(pit, 0.8) + 0.00016 * g + 0.0003 * spec(N, 56, 10, 90, 1.0)
    r = 0.68 - 0.05 * n01(clouds) + 0.2 * (1 - top) + 0.1 * pit
    return pack(M, c, h, r, mean=0.54, aok=0.8)


@mat(5, 'sandy_gravel')
def sandy_gravel():
    M = 2.5
    fine = spec(N, 61, 80, 500, 0.25)
    med = spec(N, 62, 10, 80, 0.9)
    big = spec(N, 63, 2, 12, 1.2)
    base = ramp(n01(0.65 * med + 0.22 * big + 0.35 * fine, 0.28), [(0, '#ab9470'), (0.4, '#bfa885'), (0.7, '#cdb997'), (1, '#d9caad')])
    c = base * (1 + 0.06 * fine)[..., None]
    h = 0.00022 * fine + 0.0007 * med + 0.0014 * big
    col = [(0, '#8c7a62'), (0.25, '#b7a588'), (0.5, '#d9ccb2'), (0.7, '#a08f7c'), (0.85, '#6f6354'), (1, '#e9e2d2')]
    r = 0.95 + 0 * fine
    for cells, frac, sz, hh, sd in ((int(M / 0.010), 0.42, 0.5, 0.0012, 70), (int(M / 0.018), 0.26, 0.48, 0.0026, 80), (int(M / 0.034), 0.10, 0.40, 0.0050, 90)):
        cover = smooth(0.25, 0.75, n01(spec(N, sd + 9, 3, 25, 1.0), 0.45))
        m, idn, d = specks(N, cells, sd, frac, sz, wob=0.3)
        m = m * (pick(idn, sd + 5) < 0.35 + 0.65 * cover)
        # contact shadow under the pebble
        sh = np.clip(blur(m, 2.0) - m, 0, 1)
        c = c * (1 - 0.5 * sh)[..., None]
        c = mix(c, ramp(pick(idn, sd + 6), col) * (0.92 + 0.1 * fine[..., None] * 0.5), m * 0.92)
        h = h + hh * m * np.sqrt(np.clip(1 - 0.85 * d ** 2, 0, 1))
        r = r - 0.08 * m
    # a few dry leaf bits and dark organic crumbs
    m, idn, d = specks(N, int(M / 0.045), 96, 0.05, 0.22, wob=0.9)
    c = mix(c, ramp(pick(idn, 97), [(0, '#5b4026'), (1, '#8d6a3c')]), m * 0.8)
    return pack(M, c, h, r, mean=0.42)


@mat(6, 'grass')
def grass():
    b = _baked(6)
    if not b:
        return _grass_np()
    a, ao, n, h, m = b
    patch = spec(N, 61, 5, 24, 0.8)
    a = a * (1 + 0.025 * np.clip(patch, -2, 2))[..., None]
    a = mix(a, a * np.array((1.18, 1.05, 0.92), np.float32), smooth(0.4, 1.8, spec(N, 62, 5, 30, 0.8)) * 0.5)
    a = a * (0.10 + 0.90 * ao ** 1.05)[..., None]
    lo = blur(a, N / 20)                                     # no dark, light or yellow patch that would show when tiled
    a = a * (lo.mean((0, 1)) / lo) ** 0.80
    n = _soft(n, 0.55)
    n[..., :2] -= blur(n[..., :2], N / 24) * 0.9             # ... and no combed lanes in the light
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return pack(2.0, a, None, 0.86, ao=np.ones_like(ao), nrm=n, mean=0.115)


def _grass_np():
    M = 2.0
    rr = np.random.default_rng(1)
    n = N
    cr, cg, cb = [Canvas(n, M, 1) for _ in range(3)]
    ch = Canvas(n, M, 1)
    patch = n01(spec(n, 2, 2, 14, 1.0))
    k = 34000
    zs = np.sort(rr.random(k))
    for z in zs:
        x, y = rr.uniform(0, M, 2)
        a = rr.uniform(0, TAU)
        L = rr.uniform(0.03, 0.075)
        b = a + rr.normal(0, 0.5)
        p = np.array([[x, y], [x + np.cos(a) * L * 0.5, y + np.sin(a) * L * 0.5], [x + (np.cos(a) + np.cos(b)) * L * 0.5, y + (np.sin(a) + np.sin(b)) * L * 0.5]])
        q = patch[int(y / M * n) % n, int(x / M * n) % n]
        dry = rr.random() < 0.10 + 0.16 * (q > 0.6)
        col = hexl('#a89a5c') if dry else mix(hexl('#4f7030'), hexl('#86a24c'), rr.random() * 0.7 + 0.3 * q)
        col = col * (0.35 + 0.65 * z) * rr.uniform(0.85, 1.15)
        w = rr.uniform(0.0028, 0.0048)
        for cv, v in zip((cr, cg, cb), col):
            cv.line(p, (w, w, w * 0.4), v)
        ch.line(p, (w, w, w * 0.4), z)
    c = np.stack([cr.get(), cg.get(), cb.get()], -1)
    h = ch.get(0.7) * 0.02
    return pack(M, c, h, 0.85, mean=0.115, nk=0.5)


def _baked(i):
    """passes of a Blender scatter (mat_render.py) or None: albedo, AO, normal, height towards the viewer, cover mask"""
    p = f'{WORK}/matr/{i:02d}.npz'
    if not os.path.exists(p):
        return None
    z = np.load(p)
    q = [z[k].astype(np.float32) for k in ('alb', 'irr', 'nrm', 'y', 'mask')]
    k = N // q[0].shape[0]
    if k > 1:
        q = [np.repeat(np.repeat(v, k, 0), k, 1) for v in q]
    n = q[2] / np.maximum(np.linalg.norm(q[2], axis=-1, keepdims=True), 1e-4)
    return q[0], np.clip(q[1], 0, 1.15), n, -q[3], np.clip(q[4], 0, 1)


def _soft(n, k):
    """pull normals towards flat: scattered blades are lit from all sides in reality"""
    n = n * np.array((k, k, 1), np.float32)
    n[..., 2] = np.maximum(n[..., 2], 0.25)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


@mat(7, 'soil_leaves')
def soil_leaves():
    b = _baked(7)
    if not b:
        return _soil_np()
    a, ao, n, h, m = b
    M, c, hs = _soil()
    aos = cavity(hs, M / N)
    ns = normal(hs, M / N)
    m1 = smooth(0.25, 0.75, m)
    c = mix(c * 0.92, a * 1.05, m1)
    return pack(M, c, None, mix(0.95, 0.72, m1), ao=mix(aos, np.ones_like(aos), m1) * ao ** 1.25, nrm=mix(ns, _soft(n, 0.85), m1), mean=0.13)


def _soil():
    M = 2.0
    fine = spec(N, 171, 60, 500, 0.4)
    med = spec(N, 172, 6, 80, 0.95)
    c = ramp(n01(0.7 * med + 0.4 * fine, 0.3), [(0, '#4a3a2a'), (0.5, '#6d563d'), (1, '#917656')])
    h = 0.004 * med * 0.5 + 0.0005 * fine
    for cells, frac, sz, hh, sd in ((int(M / 0.012), 0.5, 0.52, 0.0028, 173), (int(M / 0.028), 0.25, 0.46, 0.008, 183)):
        m, idn, d = specks(N, cells, sd, frac, sz, wob=0.5)
        c = c * (1 - 0.45 * np.clip(blur(m, 2.2) - m, 0, 1))[..., None]
        c = mix(c, ramp(pick(idn, sd + 3), [(0, '#59462f'), (0.6, '#7d6547'), (0.9, '#a08a68'), (1, '#c0b090')]), m * 0.8)
        h = h + hh * m * np.sqrt(np.clip(1 - 0.85 * d ** 2, 0, 1))
    return M, c, h


def _soil_np():
    M, c, h = _soil()
    return pack(M, c, h, 0.95, mean=0.13)


# ------------------------------------------------------------------ walls, roofs
@mat(8, 'concrete')
def concrete():
    M = 3.0
    cl = spec(N, 201, 4, 60, 1.1)
    cl2 = spec(N, 202, 10, 200, 1.0)
    base = ramp(n01(0.55 * cl + 0.5 * cl2, 0.24), [(0, '#9b958a'), (0.35, '#a8a297'), (0.7, '#b2aca0'), (1, '#beb8ab')])
    fine = spec(N, 203, 120, 512, 0.2)
    c = base * (1 + 0.028 * fine)[..., None]
    # sand streak marks from the formwork, rust freckles
    st = spec(N, 204, 5, 120, 0.9, ay=0.12)
    c = c * (1 + 0.028 * np.clip(st, -2, 2))[..., None]
    pin, ip, _ = specks(N, int(M / 0.022), 205, 0.16, 0.20, wob=0.4, soft=0.5)
    pin = pin * smooth(0.35, 0.75, n01(spec(N, 206, 3, 20, 1.0), 0.4))
    pinb, ip2, _ = specks(N, int(M / 0.07), 215, 0.10, 0.09, wob=0.3, soft=0.5)
    pin = np.maximum(pin, pinb)
    c = mix(c, c * 0.42, pin * 0.85)
    rr = np.random.default_rng(207)
    cv = Canvas(N, M, 2)
    cracks(cv, rr, 5, 0.7, 0.0022, 1.0, 0.7, 0.35)
    cr = cv.get()
    c = mix(c, c * 0.5, cr * 0.75)
    h = -0.0028 * blur(pin, 0.9) + 0.00055 * cl2 * 0.7 + 0.0007 * cl + 0.00012 * fine - 0.0008 * cr
    return pack(M, c, h, 0.84 - 0.05 * n01(cl) + 0.08 * pin, mean=0.37)


@mat(9, 'plaster')
def plaster():
    M = 2.5
    fine = spec(N, 221, 110, 500, 0.25)
    med = spec(N, 222, 12, 110, 0.9)
    big = spec(N, 223, 2, 12, 1.2)
    c = np.array((0.80, 0.775, 0.725), np.float32) * (1 + 0.018 * fine + 0.022 * np.clip(med, -2.5, 2.5) + 0.028 * np.clip(big, -2, 2))[..., None]
    d = smooth(0.62, 1.0, uni(spec(N, 224, 3, 60, 1.1)))
    c = mix(c, c * np.array((0.86, 0.84, 0.79), np.float32), d * 0.5)
    rr = np.random.default_rng(225)
    cv = Canvas(N, M, 2)
    cracks(cv, rr, 4, 0.55, 0.0018, 1.0, 0.8, 0.45)
    cr = cv.get()
    c = mix(c, c * 0.6, cr * 0.6)
    h = 0.0004 * fine + 0.0011 * med * 0.6 + 0.0012 * big * 0.6 - 0.0008 * cr
    return pack(M, c, h, 0.9 - 0.03 * n01(med), mean=0.72)


@mat(10, 'roof_whitewash')
def roof_whitewash():
    M = 4.0
    n = N
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) + 0.5) * M / n
    lap = 1.0
    wob = spec(n, 241, 2, 30, 1.1) * 0.006
    v = (yy + wob) % lap
    ident = np.floor((yy + wob) / lap).astype(int) % 4
    # end laps, one per roll
    endx = np.array([0.8, 2.9, 1.7, 3.6], np.float32)[ident]
    u = (xx - endx + wob) % M
    seam = np.maximum(smooth(0.030, 0.006, np.minimum(v, lap - v)), smooth(0.030, 0.006, np.minimum(u, M - u)))
    step = smooth(0, 0.012, v) * (1 - smooth(lap - 0.004, lap, v))
    brush = spec(n, 242, 20, 400, 0.6, ax=0.10)
    brush2 = spec(n, 243, 20, 400, 0.6, ay=0.14)
    bl = smooth(0.35, 0.65, n01(spec(n, 244, 2, 9, 1.0), 0.5))
    br = brush * bl + brush2 * (1 - bl)
    wrk = spec(n, 245, 5, 60, 1.0)
    c = np.array((0.80, 0.79, 0.76), np.float32) * (1 + 0.035 * np.clip(br, -2.5, 2.5) + 0.02 * wrk)[..., None]
    # whitewash worn through to the grey bitumen
    wear = uni(0.55 * spec(n, 246, 5, 200, 0.9) + 0.75 * br + 1.3 * seam * np.clip(spec(n, 247, 6, 60, 0.8) + 0.4, 0, 2))
    w = smooth(0.90, 0.99, wear) * (0.45 + 0.55 * smooth(0.3, 0.8, uni(spec(n, 251, 3, 20, 1.0))))
    w2 = smooth(0.70, 0.95, wear)
    gran = spec(n, 248, 100, 512, 0.2)
    bitm = np.array((0.105, 0.10, 0.095), np.float32) * (1 + 0.22 * gran)[..., None]
    c = mix(c, c * 0.80, w2 * 0.6)
    c = mix(c, bitm * 1.6 + 0.03, w * 0.62)
    # dust and dried puddles with tide marks
    pud = spec(n, 249, 1.6, 9, 1.4)
    pm = smooth(0.7, 1.25, pud)
    ring = smooth(0.16, 0.02, np.abs(pud - 0.85)) + 0.6 * smooth(0.10, 0.01, np.abs(pud - 1.2))
    c = mix(c, c * np.array((0.80, 0.745, 0.65), np.float32), pm * 0.5)
    c = mix(c, c * np.array((0.62, 0.56, 0.47), np.float32), np.clip(ring, 0, 1) * 0.42)
    d = smooth(0.5, 1.0, uni(spec(n, 250, 3, 50, 1.1)))
    c = mix(c, c * np.array((0.80, 0.75, 0.67), np.float32), d * 0.45)
    line = smooth(0.011, 0.003, np.minimum(v, lap - v)) * 0.8 + smooth(0.011, 0.003, np.minimum(u, M - u)) * 0.7
    c = mix(c, c * 0.55, np.clip(line, 0, 1) * 0.65)
    h = 0.005 * step + 0.0016 * wrk + 0.0006 * br - 0.0009 * w + 0.0003 * gran * w
    r = 0.80 + 0.12 * w + 0.05 * pm
    return pack(M, c, h, r, mean=0.60)


@mat(11, 'roof_tiles')
def roof_tiles():
    """interlocking Marseille tiles, 200 mm cover width, 333 mm gauge: side roll, two channels, pointed middle rib, overlapping nose"""
    M = 2.0
    n = N
    b = Blocks(n, M)
    for r in range(6):
        for q in range(10):
            b.add(q * 0.2, r * M / 6, 0.2, M / 6)
    b.done()
    L = M / 6
    jx = b.gauss(701, 0.0008)
    u = np.clip(b.u + jx, 0, 0.2)
    v = b.v
    bump = lambda x, c, w: np.sqrt(np.clip(1 - ((x - c) / w) ** 2, 0, 1))
    roll = 0.0125 * bump(u, 0.014, 0.0165)
    ch = -0.0065 * (np.sin(np.pi * np.clip((u - 0.030) / 0.066, 0, 1)) + np.sin(np.pi * np.clip((u - 0.118) / 0.066, 0, 1)))
    rb = np.hypot(np.abs(u - 0.107), np.maximum(np.maximum(0.055 - v, v - (L - 0.045)), 0) * 0.8)
    rib = 0.0075 * smooth(0.0170, 0.0065, rb)
    edge = 0.0030 * smooth(0.012, 0.0, 0.2 - u)
    nose = smooth(L, L - 0.010, v)
    tilt = 0.020 * v / L + b.gauss(702, 0.0012) + b.tilt(703, 0.006)
    h = tilt + (roll + ch + rib + edge) * (0.35 + 0.65 * nose) - 0.004 * (1 - nose)
    h = h + 0.00025 * spec(n, 704, 40, 400, 0.4)
    k = b.rnd(705)
    c = ramp(k, [(0, '#985a43'), (0.2, '#a4644d'), (0.55, '#af7058'), (0.85, '#b87d64'), (1, '#c08f76')])
    c = c * (1 + 0.05 * spec(n, 706, 12, 300, 0.6) + 0.02 * spec(n, 707, 100, 500, 0.2))[..., None]
    ao = np.clip(horizon_ao(h, M / n, 0.05) * 1.06, 0, 1)
    # shadow line under the nose of the row above, soot in the channels, lichen on the noses
    ov = smooth(0.030, 0.0, v)
    ao = ao * (1 - 0.50 * ov * smooth(0.0, 0.004, v + 0.004))
    ch_d = smooth(-0.002, -0.0065, ch)
    grime = smooth(0.30, 0.95, n01(spec(n, 708, 5, 120, 0.9), 0.4))
    c = mix(c, np.array((0.085, 0.07, 0.055), np.float32), np.clip(ch_d * 0.30 * (0.4 + grime) + 0.35 * ov, 0, 0.7))
    lic = smooth(1.05, 1.9, spec(n, 709, 10, 200, 0.7) + 0.7 * smooth(0.10, 0.0, L - v)) * (0.3 + 0.7 * grime)
    c = mix(c, ramp(n01(spec(n, 710, 20, 200, 0.5)), [(0, '#5b574c'), (0.6, '#8f8b78'), (1, '#b5b095')]), lic * 0.5)
    bleach = smooth(0.4, 1.0, uni(spec(n, 711, 3, 40, 1.0)))
    c = mix(c, lum(c)[..., None] * np.array((1.25, 1.0, 0.86), np.float32) * 1.1, bleach * 0.35)
    nr = normal(blur(h, 0.8), M / n, 1.0)
    nr[..., :2] = np.clip(nr[..., :2], -0.72, 0.72)
    return pack(M, c, h, 0.86 - 0.05 * bleach, ao=ao, nrm=nr / np.linalg.norm(nr, axis=-1, keepdims=True), mean=0.185)


def wood(n, seed, id_off=None, along='x', ring=9.0, wobble=0.55, pores=1.0):
    """periodic wood grain in 0..1 (dark = late wood). id_off=(ox, oy) random texture offset per board"""
    ax, ay = (0.055, 1.0) if along == 'x' else (1.0, 0.055)
    lowx, lowy = (0.16, 1.0) if along == 'x' else (1.0, 0.16)
    lo = spec(n, seed, 1.0, 14, 1.2, ax=1 / lowx if False else (6.0 if along == 'x' else 1.0), ay=1.0 if along == 'x' else 6.0)
    fib = spec(n, seed + 1, 20, 480, 0.35, ax=30.0 if along == 'x' else 1.0, ay=1.0 if along == 'x' else 30.0)
    mid = spec(n, seed + 2, 6, 120, 0.8, ax=18.0 if along == 'x' else 1.0, ay=1.0 if along == 'x' else 18.0)
    if id_off is not None:
        lo, fib, mid = [gather(a, *id_off) for a in (lo, fib, mid)]
    t = lo * wobble * ring / 4 + mid * 0.25
    rings = 0.5 + 0.5 * np.sin(TAU * t)
    rings = rings ** 1.6
    return np.clip(0.40 * rings + 0.30 * n01(mid, 0.3) + 0.30 * n01(fib, 0.3) * pores + 0.0, 0, 1), fib, rings


@mat(12, 'deck')
def deck():
    M = 2.4
    rows = 20
    b = Blocks(N, M)
    rr = np.random.default_rng(301)
    joist = 0.4
    for r in range(rows):
        k = rr.choice([0, 1, 2, 3, 4, 5])
        b.add(k * joist, r * M / rows, 3 * joist, M / rows)
        b.add((k + 3) * joist, r * M / rows, 3 * joist, M / rows)
    b.done(0.002, 0.0)
    ox, oy = b.rnd(302, 0, N), b.rnd(303, 0, N)
    w, fib, rings = wood(N, 304, (ox, oy), 'x', 7.0)
    tone = b.rnd(305)
    c = ramp(w, [(0, '#94795c'), (0.35, '#a58a6b'), (0.65, '#8d7054'), (1, '#6a523c')])
    grey = ramp(w, [(0, '#aaa090'), (0.5, '#958a79'), (1, '#665c4f')])
    c = mix(c, grey, np.clip(0.30 + 0.5 * tone + 0.12 * spec(N, 306, 3, 40, 1.0), 0, 1))
    fine = gather(spec(N, 311, 60, 512, 0.0, ax=40), ox, oy)
    c = c * (1 + 0.08 * b.gauss(307) + 0.05 * fib + 0.085 * fine)[..., None]
    chk = gather(smooth(1.9, 2.8, spec(N, 312, 40, 400, 0.5, ax=22)), ox, oy)
    c = mix(c, c * 0.42, chk * 0.8)
    # grooves along the board (anti-slip) are not modelled, just worn edges
    gap = 0.007
    e = np.where(np.minimum(b.v, b.bh[b.id] - b.v) < np.minimum(b.u, b.bw[b.id] - b.u) + 0.0025, np.minimum(b.v, b.bh[b.id] - b.v), np.minimum(b.u, b.bw[b.id] - b.u) + 0.0022)
    e = e + 0.0006 * spec(N, 308, 4, 30, 1.0)
    top = smooth(gap / 2 - 0.0008, gap / 2 + 0.0012, e)
    bev = smooth(gap / 2, gap / 2 + 0.006, e)
    c = mix(np.array((0.012, 0.010, 0.008), np.float32), c * (0.72 + 0.28 * bev)[..., None], top)
    # screws on the joists
    sc = np.zeros((N, N), np.float32)
    uu = np.abs(((np.mgrid[0:N, 0:N][1] + 0.5) * M / N + joist / 2) % joist - joist / 2)
    # board ends: pairs of screws 2.5 cm away from each joist centre line
    for off in (0.022,):
        for vv in (0.028, 0.092):
            sc = np.maximum(sc, smooth(0.0050, 0.0030, np.hypot(np.abs(uu - off), b.v - vv)))
    c = mix(c, np.array((0.10, 0.09, 0.08), np.float32), sc * 0.8)
    c = mix(c, c * 0.6, np.clip(blur(sc, 3) * 3, 0, 1) * 0.35)
    h = 0.005 * (0.5 * top + 0.5 * bev) + 0.0005 * (1 - w) + b.tilt(309, 0.004) * top + b.gauss(310, 0.0006) * top - 0.001 * sc
    return pack(M, c, h, 0.74 + 0.12 * (1 - w) + 0.1 * (1 - top), mean=0.235, aok=0.8)


@mat(13, 'terrazzo')
def terrazzo():
    M = 2.0
    b = Blocks(N, M)
    k = 10
    s = M / k
    for r in range(k):
        for q in range(k):
            b.add(q * s, r * s, s, s)
    b.done(0.0005, 0.0)
    ox, oy = b.rnd(321, 0, N), b.rnd(322, 0, N)
    base = np.array((0.545, 0.515, 0.455), np.float32) * (1 + 0.045 * b.gauss(323) + 0.03 * gather(spec(N, 324, 4, 60, 1.0), ox, oy))[..., None]
    base = mix(base, base * np.array((1.03, 0.98, 0.90), np.float32), b.rnd(325))
    c = base
    cols = [(0, '#2a2724'), (0.22, '#4a443c'), (0.34, '#7d6a50'), (0.5, '#9b8a70'), (0.62, '#f1ebdd'), (0.82, '#f6f2e8'), (0.9, '#8c4a34'), (1.0, '#3a352f')]
    for cells, frac, sz, sd in ((int(M / 0.0085), 0.62, 0.40, 330), (int(M / 0.0135), 0.42, 0.40, 340), (int(M / 0.024), 0.20, 0.34, 350)):
        m, idn, _ = specks(N, cells, sd, frac, sz, wob=0.55, soft=0.25)
        m, idn = gather(m, ox, oy), gather(idn, ox, oy)
        c = mix(c, ramp(pick(idn, sd + 3), cols), m * 0.93)
    gap = 0.0016
    top = smooth(gap * 0.5, gap * 0.5 + 0.0014, b.e)
    c = mix(np.array((0.17, 0.155, 0.13), np.float32), c, 0.25 + 0.75 * top)
    d = smooth(0.55, 1.0, uni(spec(N, 361, 3, 40, 1.1)))
    c = mix(c, c * 0.86, d * 0.4)
    h = 0.0007 * top + b.tilt(362, 0.0018)
    r = 0.34 + 0.09 * n01(spec(N, 363, 3, 60, 1.0)) + 0.3 * (1 - top)
    return pack(M, c, h, r, mean=0.44)


def marble(n, seed, off, base, vein, vein2):
    """layered marble: clouds + quasi-parallel, domain-warped fracture veins (closed noise loops look wrong)"""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    w1 = spec(n, seed, 1.2, 40, 1.45)
    w2 = spec(n, seed + 1, 2, 80, 1.3)
    cl = warp(spec(n, seed + 2, 2, 60, 1.25), w1 * 18, w2 * 18)
    t1 = (3 * xx + 2 * yy) + 0.42 * w1 + 0.05 * w2
    t2 = (5 * xx - 4 * yy) + 0.50 * spec(n, seed + 3, 1.5, 40, 1.4) + 0.06 * w2
    t3 = (9 * xx + 8 * yy) + 0.65 * spec(n, seed + 4, 2, 50, 1.3)
    line = lambda t, w: np.clip(1 - np.abs((t % 1.0) - 0.5) / w, 0, 1)
    v1 = line(t1, 0.022) ** 1.5 * smooth(-0.8, 0.9, spec(n, seed + 5, 2, 12, 1.0))
    v1b = line(t1, 0.10) ** 2 * smooth(-0.6, 1.2, spec(n, seed + 5, 2, 12, 1.0))
    v2 = line(t2, 0.020) ** 1.5 * smooth(-0.2, 1.2, spec(n, seed + 6, 2, 12, 1.0))
    v3 = line(t3, 0.030) ** 1.5 * smooth(0.1, 1.5, spec(n, seed + 7, 2, 14, 1.0))
    if off is not None:
        cl, v1, v1b, v2, v3 = [gather(a, *off) for a in (cl, v1, v1b, v2, v3)]
    c = ramp(n01(cl, 0.24), base)
    c = mix(c, hexl(vein), np.clip(v1 * 0.50 + v1b * 0.22 + v2 * 0.30, 0, 0.8))
    c = mix(c, hexl(vein2), v3 * 0.35)
    return c, cl, np.maximum(v1, v2)


@mat(14, 'mall_marble')
def mall_marble():
    M = 3.2
    b = Blocks(N, M)
    for r in range(4):
        for q in range(4):
            b.add(q * 0.8, r * 0.8, 0.8, 0.8)
    b.done(0.0005, 0.0)
    ox, oy = b.rnd(401, 0, N), b.rnd(402, 0, N)
    c, cl, v = marble(N, 403, (ox, oy, b.rnd(404) > 0.5), [(0, '#d2c3a8'), (0.4, '#dccfb8'), (0.7, '#e4dac7'), (1, '#ece5d6')], '#a88a66', '#f4efe4')
    c = c * (1 + 0.03 * b.gauss(405))[..., None]
    top = smooth(0.0008, 0.0026, b.e)
    c = mix(np.array((0.24, 0.20, 0.15), np.float32), c, 0.3 + 0.7 * top)
    h = 0.0005 * top + b.tilt(406, 0.0007)
    r = 0.13 + 0.05 * n01(spec(N, 407, 2, 40, 1.1)) + 0.03 * v + 0.3 * (1 - top)
    return pack(M, c, h, r, mean=0.60)


@mat(15, 'parquet')
def parquet():
    M = 2.4
    rows = 24
    b = random_courses(Blocks(N, M), [M / rows] * rows, 0.55, 1.05, 411, 0.09).done(0.0005, 0.0)
    ox, oy = b.rnd(412, 0, N), b.rnd(413, 0, N)
    w, fib, rings = wood(N, 414, (ox, oy), 'x', 8.0)
    c = ramp(w, [(0, '#bf9a6c'), (0.4, '#b18a5d'), (0.7, '#9d774f'), (1, '#7c5a3a')])
    c = c * (1 + 0.115 * np.clip(b.gauss(415), -2, 2) + 0.03 * fib)[..., None]
    c = mix(c, c * np.array((1.06, 0.95, 0.84), np.float32), b.rnd(416) * 0.8)
    c = c * (1 + 0.05 * gather(spec(N, 419, 60, 512, 0.0, ax=40), ox, oy))[..., None]
    top = smooth(0.0004, 0.0018, b.e)
    c = mix(np.array((0.045, 0.028, 0.016), np.float32), c, 0.25 + 0.75 * top)
    h = 0.0007 * top + b.tilt(417, 0.0012) + 0.00012 * (1 - w)
    r = 0.36 + 0.08 * n01(spec(N, 418, 3, 40, 1.1)) + 0.07 * w + 0.25 * (1 - top)
    return pack(M, c, h, r, mean=0.255)


@mat(16, 'carpet_red')
def carpet_red():
    M = 2.0
    n = N
    rep = 4  # 0.5 m repeat, drawn 4x oversampled
    s = n // rep
    q = 3
    S = s * q
    yy, xx = (np.mgrid[0:S, 0:S].astype(np.float32) + 0.5) / S
    px = 1.5 / S
    f = lambda d: smooth(px, -px, d)
    body = np.zeros((S, S), np.float32)
    line = np.zeros((S, S), np.float32)
    # ogee lattice (original damask-like design): two mirrored waves that meet at the nodes
    for k in (0, 1):
        xc = 0.25 + 0.235 * np.cos(TAU * yy) if k == 0 else 0.75 - 0.235 * np.cos(TAU * yy)
        d = np.abs((xx - xc + 0.5) % 1.0 - 0.5)
        sl = np.sqrt(1 + (0.235 * TAU * np.sin(TAU * yy)) ** 2)
        line = np.maximum(line, f(d / sl - 0.0075))
        body = np.maximum(body, f(np.abs(d / sl - 0.026) - 0.005))
    for cx, cy in ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.5, 0.5)):
        dx, dy = xx - cx, (yy - cy)
        r = np.hypot(dx, dy * 0.80)
        a = np.arctan2(dy * 0.80, dx)
        pet = 0.112 + 0.040 * np.cos(8 * a) - 0.012 * np.cos(16 * a)
        body = np.maximum(body, f(r - pet) * (1 - f(np.abs(r - 0.062) - 0.006)))
        body = np.maximum(body, f(np.abs(r - 0.182 - 0.010 * np.cos(16 * a)) - 0.0065) * 0.9)
        line = np.maximum(line, f(r - 0.030))
        # leaves above and below the rosette
        for sg in (-1, 1):
            for sx in (-1, 0, 1):
                ang = np.pi / 2 * sg + sx * 0.62
                ex, ey = np.cos(ang), np.sin(ang)
                t = dx * ex + dy * ey - 0.215
                w = -dx * ey + dy * ex
                lf = np.abs(w) - 0.026 * np.sin(np.pi * np.clip(t / 0.105, 0, 1)) ** 0.8
                body = np.maximum(body, f(np.maximum(lf, np.maximum(-t, t - 0.105))))
    sm = lambda a: np.tile(a.reshape(s, q, s, q).mean((1, 3)), (rep, rep))
    body, line = sm(body), sm(line)
    pile = spec(n, 422, 60, 400, 0.2)
    wv = spec(n, 421, 200, 512, 0.0)
    red = np.array((0.105, 0.0085, 0.0125), np.float32)
    lite = np.array((0.185, 0.020, 0.022), np.float32)
    gold = np.array((0.235, 0.105, 0.040), np.float32)
    c = red * (1 + 0.10 * np.clip(spec(n, 423, 3, 40, 1.0), -2, 2))[..., None]
    c = mix(c, lite, body * 0.85)
    c = mix(c, gold, line * 0.55)
    c = c * (1 + 0.10 * wv + 0.10 * pile)[..., None]
    h = 0.0007 * pile + 0.0003 * wv + 0.0010 * blur(body, 1.0)
    return pack(M, c, h, 0.98, mean=0.034, nk=0.8)


@mat(17, 'ceiling_panels')
def ceiling_panels():
    M = 2.4
    b = Blocks(N, M)
    for r in range(4):
        for q in range(4):
            b.add(q * 0.6, r * 0.6, 0.6, 0.6)
    b.done(0.0, 0.0)
    ox, oy = b.rnd(431, 0, N), b.rnd(432, 0, N)
    ph, i1, _ = specks(N, int(M / 0.011), 433, 0.45, 0.26, soft=0.5)
    fis, i2, _ = specks(N, int(M / 0.034), 434, 0.30, 0.20, wob=1.3, soft=0.4)
    ph, fis = gather(ph, ox, oy), gather(fis, ox, oy)
    c = np.array((0.79, 0.785, 0.76), np.float32) * (1 + 0.02 * b.gauss(435) + 0.012 * spec(N, 436, 60, 400, 0.4))[..., None]
    holes = np.clip(ph * 0.6 + fis, 0, 1)
    c = mix(c, c * 0.45, holes * 0.75)
    bar = smooth(0.0125, 0.0115, b.e)
    c = mix(c, np.array((0.82, 0.82, 0.81), np.float32), bar)
    stain = smooth(1.5, 2.4, gather(spec(N, 437, 3, 20, 1.3), ox, oy)) * (b.rnd(438) > 0.8) * (1 - bar)
    c = mix(c, c * np.array((0.88, 0.81, 0.68), np.float32), stain * 0.3)
    edge = smooth(0.0125, 0.017, b.e)
    c = c * (1 - 0.35 * (1 - bar) * (1 - edge))[..., None]
    h = 0.006 * bar - 0.0016 * blur(holes, 0.8) * (1 - bar)
    return pack(M, c, h, 0.93 - 0.5 * bar, mean=0.70, nk=0.8)


@mat(18, 'rough_stone')
def rough_stone():
    M = 2.4
    hs = np.array([0.22, 0.26, 0.2, 0.24, 0.28, 0.2, 0.26, 0.22, 0.28, 0.24])
    hs = hs * M / hs.sum()
    b = random_courses(Blocks(N, M), list(hs), 0.26, 0.58, 441, 0.07)
    wob = spec(N, 442, 6, 90, 1.0) * 0.0038
    b.done(0.016, 0.0, wob)
    ox, oy = b.rnd(443, 0, N), b.rnd(444, 0, N)
    # hewn facets: a few random planes per stone + broken noise
    f1, f2, idn, dx, dy = worley(N, 30, 30, 445, 1.0, warpxy=(spec(N, 446, 6, 60, 1.0) * 0.25, spec(N, 447, 6, 60, 1.0) * 0.25))
    fac = pick(idn, 448, -1, 1) * dx + pick(idn, 449, -1, 1) * dy
    fac = gather(fac, ox, oy)
    n1 = gather(spec(N, 450, 5, 40, 1.1), ox, oy)
    n2 = gather(spec(N, 451, 30, 300, 0.8), ox, oy)
    gap = 0.014
    inside = np.clip((b.e - gap / 2) / 0.05, 0, 1)
    dome = (1 - (1 - inside) ** 2)
    top = smooth(gap / 2 - 0.002, gap / 2 + 0.003, b.e)
    h = top * (0.004 + 0.020 * dome * (1 + 0.45 * n1 * 0.6) + 0.010 * fac * dome + 0.0014 * n2) + 0.0007 * n2 * (1 - top)
    c = ramp(n01(0.6 * n1 + 0.5 * n2, 0.25), [(0, '#ab9a7c'), (0.4, '#c2b191'), (0.7, '#cfc1a4'), (1, '#ddd2ba')])
    c = c * (1 + 0.075 * np.clip(b.gauss(452), -2, 2))[..., None]
    c = mix(c, c * np.array((1.06, 0.95, 0.80), np.float32), smooth(0.45, 1, b.rnd(453)) * 0.7)
    c = mix(c, lum(c)[..., None] * np.array((0.98, 1.0, 0.98), np.float32), smooth(0.6, 1, b.rnd(454)) * 0.6)
    rust = smooth(1.0, 2.2, gather(spec(N, 455, 4, 60, 1.1), ox, oy))
    c = mix(c, hexl('#a8763f'), rust * 0.35)
    mort = ramp(n01(spec(N, 456, 40, 400, 0.4)), [(0, '#a89e8b'), (1, '#c9c0ac')])
    c = mix(mort, c, top)
    ao = horizon_ao(h, M / N, 0.06)
    return pack(M, c, h, 0.92, ao=np.clip(ao * 1.05, 0, 1) ** 1.2, mean=0.40, nk=0.8)


@mat(19, 'ballast')
def ballast():
    b = _baked(19)
    if not b:
        return _ballast_np()
    a, ao, n, h, m = b
    # rust-brown brake dust on the upper faces, grain on the broken faces
    d = smooth(0.2, 1.6, spec(N, 466, 3, 40, 1.0)) * smooth(0.55, 0.95, n[..., 2])
    a = mix(a, a * np.array((0.92, 0.74, 0.56), np.float32), d * 0.55)
    g = spec(N, 467, 60, 480, 0.45)
    a = a * (1 + 0.055 * np.clip(g, -2, 2))[..., None]
    return pack(2.0, a, None, 0.92, ao=np.clip(ao, 0, 1.1) ** 1.25, nrm=nadd(_soft(n, 0.80), normal(0.0004 * g, 2.0 / N)), mean=0.24)


def _ballast_np():
    M = 2.0
    c = np.full((N, N, 3), 0.03, np.float32)
    h = np.zeros((N, N), np.float32)
    for k, (cells, sd) in enumerate(((34, 461), (38, 471), (42, 481))):
        f1, f2, idn, dx, dy = worley(N, cells, cells, sd, 0.9, warpxy=(spec(N, sd + 1, 30, 120, 0.8) * 0.10, spec(N, sd + 2, 30, 120, 0.8) * 0.10))
        e = np.clip((f2 - f1) / 0.5, 0, 1)
        on = (pick(idn, sd + 3) < 0.75) & (f2 - f1 > 0.06)
        z = (k * 0.012 + 0.03 * e ** 0.6 + (pick(idn, sd + 4, -1, 1) * dx + pick(idn, sd + 5, -1, 1) * dy) * 0.02) * on
        col = ramp(pick(idn, sd + 6), [(0, '#7d766c'), (0.5, '#a0988b'), (1, '#c4bcab')])
        up = z > h
        c = np.where(up[..., None], col, c)
        h = np.where(up, z, h)
    ao = horizon_ao(h, M / N, 0.05)
    return pack(M, c * (1 + 0.06 * spec(N, 490, 60, 500, 0.4))[..., None], h, 0.9, ao=ao ** 1.4, mean=0.24, nk=0.6)


@mat(20, 'corrugated_metal')
def corrugated_metal():
    M = 2.0
    n = N
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) + 0.5) * M / n
    p = M / 20
    t = xx / p
    prof = np.sin(TAU * t)
    h = 0.010 * prof
    # sheet laps: vertical every metre, horizontal at 2 m
    lapv = xx % 1.0
    lap = smooth(0.0, 0.003, lapv)
    h = h + 0.0016 * (1 - lapv)
    sheet = np.floor(xx).astype(int) % 2
    laph = (yy - 1.32) % M
    h = h - 0.0016 * smooth(0, 0.006, laph) * smooth(M, M - 0.4, laph)
    f1, f2, idn, _, _ = worley(n, 130, 130, 501, 1.0)
    spang = pick(idn, 502, -1, 1)
    base = np.array((0.46, 0.465, 0.465), np.float32) * (1 + 0.035 * spang + 0.04 * np.where(sheet, 1, -1) + 0.05 * np.clip(spec(n, 503, 2, 30, 1.1), -2, 2))[..., None]
    streak = spec(n, 504, 10, 300, 0.7, ay=16)
    base = base * (1 + 0.05 * np.clip(streak, -2.5, 2.5))[..., None]
    # dirt collects in the troughs
    base = mix(base, np.array((0.20, 0.18, 0.15), np.float32), smooth(-0.2, -1.0, prof) * (0.25 + 0.15 * n01(streak)))
    # rust: from the lap and below screws
    rustn = uni(spec(n, 505, 6, 200, 0.85))
    r1 = smooth(0.30, 0.0, laph) * (laph < 0.6) * smooth(0.62, 0.95, rustn + 0.20 * smooth(0.05, 0, laph)) * smooth(0.25, 0.85, uni(spec(n, 508, 2, 14, 0.9)))
    cvs = np.zeros((n, n), np.float32)
    st = np.zeros((n, n), np.float32)
    rr = np.random.default_rng(506)
    for q in range(0, 20, 2):
        x0 = (q + 0.25) * p
        for y0 in (0.10, 0.60, 1.10, 1.60):
            dx = np.abs((xx - x0 + M / 2) % M - M / 2)
            dy = (yy - y0) % M
            d = np.hypot(dx, np.minimum(dy, M - dy))
            cvs = np.maximum(cvs, smooth(0.0085, 0.0055, d))
            a = rr.uniform(0.1, 0.9)
            L = rr.uniform(0.08, 0.3)
            st = np.maximum(st, a * smooth(0.011, 0.002, dx) * np.exp(-dy / L) * (dy < 0.9))
    rust = np.clip(r1 * 0.8 + st * (0.5 + 0.5 * n01(streak)), 0, 1)
    rc = ramp(n01(spec(n, 507, 20, 300, 0.6)), [(0, '#5a2f1a'), (0.6, '#8a4c28'), (1, '#ab6d3d')])
    c = mix(base, rc, rust * 0.85)
    c = mix(c, np.array((0.25, 0.25, 0.25), np.float32), cvs * 0.8)
    c = c * (0.55 + 0.45 * lap)[..., None]
    h = h + 0.003 * cvs
    r = 0.44 + 0.05 * spang + 0.4 * rust + 0.08 * smooth(-0.2, -1, prof)
    ao = 0.80 + 0.20 * smooth(-1, 0.6, prof)
    return pack(M, c, h, r, ao=ao, mean=0.36)


@mat(21, 'hedge')
def hedge():
    b = _baked(21)
    if not b:
        return _hedge_np()
    a, ao, n, h, m = b
    return pack(1.6, a, None, 0.62, ao=np.clip(ao, 0, 1.1) ** 1.15, nrm=_soft(n, 0.75), mean=0.078)


def _hedge_np():
    M = 1.6
    c = np.full((N, N, 3), 0.008, np.float32)
    h = np.zeros((N, N), np.float32)
    for k, sd in enumerate((511, 521, 531, 541, 551)):
        cells = 46
        f1, f2, idn, dx, dy = worley(N, cells, cells, sd, 1.0)
        a = pick(idn, sd + 1, 0, TAU)
        u = dx * np.cos(a) + dy * np.sin(a)
        v = -dx * np.sin(a) + dy * np.cos(a)
        m = smooth(1.0, 0.9, (u / 0.62) ** 2 + (v / (0.30 * np.clip(1 - 0.5 * u, 0.3, 1.5))) ** 2) * (pick(idn, sd + 2) < 0.7)
        col = ramp(pick(idn, sd + 3), [(0, '#2f4a1f'), (0.6, '#4d6d2b'), (1, '#7d9640')]) * (0.35 + 0.65 * k / 4)
        c = mix(c, col * (1 - 0.25 * (np.abs(v) < 0.03))[..., None], m)
        h = h * (1 - m) + m * (0.01 * k + 0.012 * u * pick(idn, sd + 4, -1, 1) + 0.012 * np.abs(v))
    return pack(M, c, h, 0.6, mean=0.075, nk=0.5)


@mat(22, 'bark')
def bark():
    """fissured grey-brown bark: elongated plates between the zero lines of stretched noise"""
    M = 1.5
    w = spec(N, 561, 3, 60, 1.1) * 7
    a = warp(spec(N, 562, 5, 40, 0.75, ay=4.2), w, 0 * w)
    b2 = warp(spec(N, 563, 14, 110, 0.6, ay=3.2), w, 0 * w)
    crack1 = np.clip(np.abs(a) / 0.55, 0, 1)
    crack2 = np.clip(np.abs(b2) / 0.60, 0, 1)
    fine = spec(N, 565, 30, 500, 0.5, ay=5)
    cross = np.clip(np.abs(spec(N, 566, 8, 60, 0.7, ax=1.5)) / 0.25, 0, 1)
    plate = crack1 ** 0.7
    h = 0.010 * plate + 0.0035 * crack2 ** 0.7 * plate + 0.0010 * cross * plate + 0.0006 * fine
    t = np.clip(0.18 + 0.50 * plate + 0.18 * crack2 * plate + 0.05 * fine + 0.05 * np.clip(a, -2, 2), 0, 1)
    c = ramp(t, [(0, '#352c25'), (0.35, '#62574b'), (0.7, '#8b8071'), (1, '#aba08e')])
    c = c * (1 + 0.05 * fine)[..., None]
    lic = smooth(1.2, 2.2, spec(N, 568, 5, 100, 0.8)) * plate
    c = mix(c, hexl('#a3a58f'), lic * 0.35)
    warm = smooth(0.4, 1.0, uni(spec(N, 569, 3, 30, 1.0)))
    c = mix(c, c * np.array((1.12, 0.97, 0.82), np.float32), warm * 0.6)
    ao = horizon_ao(h, M / N, 0.03)
    return pack(M, c, h, 0.95, ao=np.clip(ao * 1.05, 0, 1) ** 1.2, mean=0.185, nk=0.8)


@mat(23, 'canvas')
def canvas():
    M = 2.0
    n = N
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    we = np.sin(TAU * xx / n * 256) * 0.5 + np.sin(TAU * yy / n * 256) * 0.5
    slub = spec(n, 571, 40, 500, 0.4, ax=14) + spec(n, 572, 40, 500, 0.4, ay=14)
    wr = spec(n, 573, 2, 16, 1.5, ax=1.0, ay=0.7)
    wr2 = spec(n, 574, 4, 40, 1.35, ax=0.6, ay=1.6)
    c = np.array((0.70, 0.665, 0.58), np.float32) * (1 + 0.022 * we + 0.028 * slub * 0.7 + 0.025 * np.clip(wr, -2, 2))[..., None]
    d = smooth(0.55, 1.0, uni(spec(n, 575, 3, 60, 1.1)))
    c = mix(c, c * np.array((0.84, 0.80, 0.73), np.float32), d * 0.45)
    # flat-felled seam with double stitching every metre
    x = xx / n * M
    s = np.abs((x + 0.5) % 1.0 - 0.5)
    seam = smooth(0.0125, 0.011, s)
    stitch = smooth(0.0022, 0.001, np.abs(s - 0.009)) * (np.sin(TAU * yy / n * 220) > -0.2)
    c = mix(c, c * 0.90, seam)
    c = mix(c, c * 0.72, stitch * 0.8)
    h = 0.0026 * wr + 0.0012 * wr2 + 0.0010 * seam + 0.00012 * we + 0.00016 * slub
    return pack(M, c, h, 0.92, mean=0.60)


@mat(24, 'painted_tiles')
def painted_tiles():
    M = 1.6
    n = N
    k = 8
    s = n // k
    q = 4  # supersampling of the motif
    S = s * q
    yy, xx = (np.mgrid[0:S, 0:S].astype(np.float32) + 0.5) / S - 0.5
    r = np.hypot(xx, yy)
    a = np.arctan2(yy, xx)
    ax_, ay_ = np.abs(xx), np.abs(yy)
    px = 1.2 / S
    def m(d):
        return smooth(px, -px, d)
    cream, teal, ochre, dark, brick = [hexl(c) for c in ('#e6dcc3', '#4f7f86', '#c98f3c', '#39424a', '#a5523a')]
    img = np.broadcast_to(cream, (S, S, 3)).copy()
    # corner quarter rings (join over four tiles)
    rc = np.hypot(0.5 - ax_, 0.5 - ay_)
    img = mix(img, teal, m(rc - 0.30))
    img = mix(img, cream, m(rc - 0.245))
    img = mix(img, dark, m(rc - 0.205))
    cs = np.arctan2(0.5 - ay_, 0.5 - ax_)
    img = mix(img, ochre, m(rc - 0.105 - 0.045 * np.cos(8 * cs)))
    img = mix(img, cream, m(rc - 0.035))
    # centre: eight-pointed leaf star
    star = r - (0.225 + 0.085 * np.cos(4 * a))
    img = mix(img, dark, m(star))
    star2 = r - (0.195 + 0.080 * np.cos(4 * a))
    img = mix(img, brick, m(star2))
    d4 = r - (0.105 + 0.035 * np.cos(4 * a + np.pi))
    img = mix(img, cream, m(d4))
    img = mix(img, teal, m(r - 0.055))
    # small diamonds half way on the edges
    for ex, ey in ((0.5, 0), (0, 0.5)):
        img = mix(img, ochre, m(np.abs(ax_ - ex) + np.abs(ay_ - ey) - 0.095))
        img = mix(img, dark, m(np.abs(ax_ - ex) + np.abs(ay_ - ey) - 0.045))
    t = img.reshape(s, q, s, q, 3).mean((1, 3))
    c = np.tile(t, (k, k, 1)).astype(np.float32)
    b = Blocks(n, M)
    for i in range(k):
        for j in range(k):
            b.add(j * M / k, i * M / k, M / k, M / k)
    b.done(0.001, 0.0)
    # hand-made pigment: cloudy, per tile strength, worn centre
    c = c * (1 + 0.05 * np.clip(b.gauss(581), -2, 2) + 0.055 * np.clip(spec(n, 582, 8, 120, 0.9), -2.5, 2.5) + 0.02 * spec(n, 583, 100, 500, 0.3))[..., None]
    wear = smooth(0.45, 1.0, uni(spec(n, 584, 4, 90, 1.0) + b.gauss(585, 0.5)))
    c = mix(c, lum(c)[..., None] * 0.55 + np.array((0.30, 0.275, 0.225), np.float32) * 0.75, wear * 0.34)
    top = smooth(0.0010, 0.0026, b.e + 0.0004 * spec(n, 586, 20, 200, 0.7))
    c = mix(np.array((0.22, 0.20, 0.17), np.float32), c, 0.2 + 0.8 * top)
    h = 0.0009 * top + b.tilt(587, 0.003)
    return pack(M, c, h, 0.50 + 0.18 * wear + 0.2 * (1 - top), mean=0.31)


@mat(25, 'rubber_play')
def rubber_play():
    M = 2.0
    c = np.array((0.15, 0.055, 0.035), np.float32) * np.ones((N, N, 1), np.float32)
    h = np.zeros((N, N), np.float32)
    cols = [(0, (0.27, 0.085, 0.045)), (0.62, (0.36, 0.125, 0.065)), (0.72, (0.42, 0.17, 0.09)), (0.80, (0.075, 0.062, 0.055)), (0.90, (0.085, 0.07, 0.06)), (0.92, (0.42, 0.31, 0.20)), (1, (0.48, 0.37, 0.25))]
    for cells, frac, sd in ((int(M / 0.0055), 0.95, 591), (int(M / 0.0075), 0.55, 601)):
        m, idn, d = specks(N, cells, sd, frac, 0.66, wob=0.35, soft=0.3)
        c = mix(c, ramp(pick(idn, sd + 3), cols), m)
        h = np.maximum(h, 0.0016 * m * np.sqrt(np.clip(1 - 0.8 * d * d, 0, 1)) + pick(idn, sd + 4, 0, 0.0008) * m)
    big = spec(N, 611, 2, 25, 1.1)
    c = c * (1 + 0.06 * np.clip(big, -2, 2))[..., None]
    fade = smooth(0.45, 1.0, uni(spec(N, 612, 2, 30, 1.1)))
    c = mix(c, lum(c)[..., None] * np.array((1.55, 1.0, 0.75), np.float32) * 1.05, fade * 0.28)
    return pack(M, c, h + 0.0006 * big, 0.93, mean=0.17)


@mat(26, 'brushed_steel')
def brushed_steel():
    M = 1.0
    br = spec(N, 621, 12, 512, 0.25, ax=60)
    br2 = spec(N, 622, 4, 200, 0.7, ax=25)
    cl = spec(N, 623, 2, 14, 1.3)
    c = np.array((0.54, 0.535, 0.52), np.float32) * (1 + 0.055 * br + 0.035 * br2 + 0.022 * np.clip(cl, -2, 2))[..., None]
    sm = smooth(0.7, 1.0, uni(spec(N, 624, 3, 50, 1.1)))
    rr = np.random.default_rng(625)
    cv = Canvas(N, M, 2)
    for _ in range(26):
        x, y, a = rr.random(), rr.random(), rr.normal(0, 0.5)
        L = rr.uniform(0.03, 0.16)
        cv.line([[x, y], [x + np.cos(a) * L, y + np.sin(a) * L]], 0.0008, rr.uniform(0.3, 1))
    sc = cv.get()
    c = c * (1 + 0.16 * sc - 0.05 * sm)[..., None]
    h = 0.00006 * br + 0.00005 * br2 + 0.0003 * cl - 0.0001 * sc
    return pack(M, c, h, 0.30 + 0.05 * br * 0.5 + 0.09 * sm + 0.1 * sc, mean=0.53, ao=np.ones((N, N), np.float32))


@mat(27, 'black_stone')
def black_stone():
    M = 2.4
    b = Blocks(N, M)
    for r in range(4):
        for q in range(2):
            b.add(q * 1.2 + (0.6 if r % 2 else 0), r * 0.6, 1.2, 0.6)
    b.done(0.0005, 0.0)
    ox, oy = b.rnd(631, 0, N), b.rnd(632, 0, N)
    m1, i1, _ = specks(N, int(M / 0.006), 633, 0.5, 0.5)
    m2, i2, _ = specks(N, int(M / 0.011), 634, 0.16, 0.36)
    c = np.array((0.014, 0.0145, 0.016), np.float32) * np.ones((N, N, 1), np.float32)
    c = mix(c, ramp(pick(i1, 635), [(0, (0.010, 0.010, 0.011)), (0.7, (0.024, 0.025, 0.027)), (1, (0.05, 0.052, 0.056))]), m1)
    c = mix(c, ramp(pick(i2, 636), [(0, (0.022, 0.022, 0.025)), (0.8, (0.045, 0.048, 0.054)), (1, (0.09, 0.09, 0.092))]), m2 * 0.8)
    c = gather(c, ox, oy)
    c = c * (1 + 0.08 * b.gauss(637) + 0.08 * np.clip(spec(N, 638, 2, 30, 1.1), -2, 2))[..., None]
    top = smooth(0.0009, 0.0024, b.e)
    c = mix(np.array((0.006, 0.006, 0.006), np.float32), c, 0.2 + 0.8 * top)
    h = 0.0006 * top + b.tilt(639, 0.0009)
    sm = smooth(0.55, 1, uni(spec(N, 640, 3, 40, 1.1)))
    return pack(M, c, h, 0.075 + 0.05 * sm + 0.35 * (1 - top), mean=0.021)


@mat(28, 'brick')
def brick():
    M = 2.0
    rows, cols = 26, 8
    b = running_bond(Blocks(N, M), cols, rows).done(0.003, 0.0, spec(N, 651, 20, 200, 0.8) * 0.0011)
    ox, oy = b.rnd(652, 0, N), b.rnd(653, 0, N)
    n1 = gather(spec(N, 654, 8, 90, 0.9), ox, oy)
    n2 = gather(spec(N, 655, 60, 500, 0.3), ox, oy)
    t = spread_mix(b, 656)[b.id]
    base = ramp(t, [(0, '#7a4638'), (0.25, '#8d5545'), (0.5, '#9b614d'), (0.75, '#a87059'), (0.93, '#b3856b'), (1, '#6b4239')])
    c = base * (1 + 0.09 * np.clip(n1, -2.4, 2.4) + 0.055 * n2)[..., None]
    burn = smooth(0.8, 2.0, n1) * (b.rnd(657) > 0.55)
    c = mix(c, c * 0.55, burn * 0.7)
    gap = 0.011
    chip = smooth(1.2, 2.3, spec(N, 658, 12, 90, 0.8)) * 0.006
    top = smooth(gap / 2 - 0.001, gap / 2 + 0.002, b.e - chip)
    bev = smooth(gap / 2, gap / 2 + 0.007, b.e - chip)
    mort = ramp(n01(spec(N, 659, 40, 500, 0.4)), [(0, '#9f9584'), (1, '#c3b9a6')])
    c = mix(mort, c * (0.85 + 0.15 * bev)[..., None], top)
    eff = smooth(0.7, 1.0, uni(spec(N, 660, 3, 50, 1.1)))
    c = mix(c, c * 0.8 + np.array((0.55, 0.52, 0.47), np.float32) * 0.18, eff * 0.45)
    h = 0.006 * (0.6 * top + 0.4 * bev) + 0.0006 * n1 * top + 0.0004 * n2 + b.tilt(661, 0.004) * top
    return pack(M, c, h, 0.88 + 0.06 * (1 - top), mean=0.20, aok=0.7)


@mat(29, 'ceramic_white')
def ceramic_white():
    M = 2.4
    k = 16  # 150 mm tiles, exactly 32 px
    b = Blocks(N, M)
    for i in range(k):
        for j in range(k):
            b.add(j * M / k, i * M / k, M / k, M / k)
    b.done(0.0015, 0.0)
    c = np.array((0.80, 0.80, 0.775), np.float32) * (1 + 0.018 * b.gauss(671) + 0.008 * spec(N, 672, 3, 40, 1.0))[..., None]
    c = mix(c, c * np.array((0.98, 0.955, 0.89), np.float32), b.rnd(673) ** 2)
    gap = 0.0040
    top = smooth(gap / 2 - 0.0008, gap / 2 + 0.0012, b.e)
    grout = ramp(n01(spec(N, 674, 2, 24, 1.0), 0.3), [(0, '#969083'), (0.6, '#aaa497'), (1, '#bdb8ab')])
    c = mix(grout, c, top)
    rr = np.random.default_rng(675)
    craz = np.zeros((N, N), np.float32)
    cv = Canvas(N, M, 2)
    cracks(cv, rr, 2, 0.3, 0.0012, 1.0, 1.0, 0.4)
    craz = cv.get()
    c = mix(c, c * 0.6, craz * 0.5)
    pil = smooth(gap / 2, gap / 2 + 0.006, b.e)
    h = 0.0010 * top + 0.0009 * pil + b.tilt(676, 0.005) * top
    r = 0.12 + 0.05 * n01(spec(N, 677, 3, 40, 1.1)) + 0.65 * (1 - top)
    return pack(M, c, h, r, mean=0.71)


@mat(30, 'veneer')
def veneer():
    """quarter-sawn walnut veneer, grain vertical, leaves of 300 mm"""
    M = 2.4
    b = Blocks(N, M)
    for q in range(8):
        b.add(q * 0.3, 0, 0.3, M)
    b.done()
    ox, oy = b.rnd(687, 0, N), b.rnd(688, 0, N)
    lo = gather(spec(N, 681, 2, 14, 1.2, ay=7.0), ox, oy, b.rnd(689) > 0.5)
    mid = gather(spec(N, 682, 12, 200, 0.7, ay=26.0), ox, oy)
    fib = gather(spec(N, 683, 60, 512, 0.0, ay=30.0), ox, oy)
    rings = 0.5 + 0.5 * np.sin(TAU * (lo * 3.4 + mid * 0.16))
    w = np.clip(0.30 * rings + 0.36 * n01(mid, 0.3) + 0.34 * n01(fib, 0.25), 0, 1)
    c = ramp(w, [(0, '#a58464'), (0.4, '#8f6e50'), (0.7, '#7b5c42'), (1, '#5e4532')])
    c = c * (1 + 0.035 * fib + 0.035 * b.gauss(685))[..., None]
    c = c * (1 - 0.25 * smooth(0.0016, 0.0006, b.e))[..., None]
    h = -0.00010 * w + 0.00004 * fib
    return pack(M, c, h, 0.42 + 0.08 * w, mean=0.165, ao=np.ones((N, N), np.float32))


@mat(31, 'cardboard')
def cardboard():
    M = 1.5
    n = N
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    fl = np.sin(TAU * xx / n * 170)
    fib = spec(n, 691, 20, 500, 0.5, ax=3.0)
    fib2 = spec(n, 692, 40, 500, 0.4, ay=3.0)
    big = spec(n, 693, 2, 20, 1.2)
    c = np.array((0.42, 0.275, 0.152), np.float32) * (1 + 0.016 * fl + 0.035 * fib + 0.03 * fib2 + 0.03 * np.clip(big, -2, 2))[..., None]
    fk, i1, _ = specks(n, int(M / 0.007), 694, 0.10, 0.25, wob=0.8)
    c = mix(c, c * (0.62 + 0.7 * pick(i1, 695))[..., None], fk * 0.6)
    crn = 1 - np.abs(warp(spec(n, 696, 2.0, 7, 1.4), big * 10, fib * 0.5))
    cre = smooth(0.965, 1.0, crn) * smooth(-0.2, 1.4, spec(n, 697, 2, 8, 1.0))
    c = mix(c, c * 1.22, cre * 0.4)
    h = 0.00022 * fl + 0.00010 * fib + 0.0012 * big + 0.0010 * cre
    return pack(M, c, h, 0.88, mean=0.265)


# ------------------------------------------------------------------ driver
def store(i):
    t = time.time()
    name, f = MATS[i]
    m = f()
    k = m['c'].shape[0] // 512
    c, n, r = down(m['c'], k), down(m['n'], k), down(m['r'], k)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    os.makedirs(f'{WORK}/mat', exist_ok=True)
    np.savez(f'{WORK}/mat/{i:02d}.npz', c=c.astype(np.float16), n=n.astype(np.float16), r=r.astype(np.float16), metres=m['metres'])
    print(f'{i:2d} {name:18s} {m["metres"]} m  mean lum {lum(c).mean():.3f}  rough {r.mean():.2f}  slope {np.degrees(np.arccos(np.clip(n[..., 2], -1, 1))).mean():.1f} deg  {time.time() - t:.1f}s', flush=True)


def load(i):
    z = np.load(f'{WORK}/mat/{i:02d}.npz')
    return z['c'].astype(np.float32), z['n'].astype(np.float32), z['r'].astype(np.float32), float(z['metres'])


def preview(ids, path):
    rows = []
    for i in ids:
        c, n, r, M = load(i)
        t = lambda a: np.tile(a, (3, 3) + (1,) * (a.ndim - 2))
        L = lit(t(c), t(n), t(r), view=(0, 0, 1))
        big = down(L[:1536, :1536], 2)[:768, :768]
        crop = lit(c, n, r)[:384, :384].repeat(2, 0).repeat(2, 1)
        rows.append(np.concatenate([big, np.ones((768, 6, 3)), crop], 1))
        rows.append(np.ones((6, rows[-1].shape[1], 3)))
    save_png(path, np.concatenate(rows[:-1], 0))


def atlas():
    C = np.zeros((2048, 4096, 3), np.uint8)
    Nn = np.zeros((2048, 4096, 3), np.uint8)
    js = []
    for i in range(32):
        c, n, r, M = load(i)
        y, x = (i // 8) * 512, (i % 8) * 512
        C[y:y + 512, x:x + 512] = enc_c(c)
        Nn[y:y + 512, x:x + 512] = enc_n(n, r)
        js.append(dict(i=i, name=MATS[i][0], metres=M))
    os.makedirs(OUT, exist_ok=True)
    qc, qn = int(os.environ.get('QC', 82)), int(os.environ.get('QN', 84))
    Image.fromarray(C).save(f'{OUT}/mat_c.webp', quality=qc, method=6, use_sharp_yuv=True)
    Image.fromarray(Nn).save(f'{OUT}/mat_n.webp', quality=qn, method=6, use_sharp_yuv=True)
    with open(f'{OUT}/mat.json', 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps(j, separators=(',', ':')) for j in js) + '\n]\n')
    a, b = [os.path.getsize(f'{OUT}/{k}') / 1e6 for k in ('mat_c.webp', 'mat_n.webp')]
    print(f'mat_c {a:.2f} MB  mat_n {b:.2f} MB  total {a + b:.2f} MB')


if __name__ == '__main__':
    cmd = sys.argv[1]
    ids = [int(a) for a in sys.argv[2:] if a.isdigit()] or sorted(MATS)
    if cmd == 'build':
        for i in ids:
            store(i)
    elif cmd == 'preview':
        os.makedirs(f'{WORK}/prev', exist_ok=True)
        for k in range(0, len(ids), 2):
            preview(ids[k:k + 2], f'{WORK}/prev/mat_{ids[k]:02d}.png')
    elif cmd == 'atlas':
        atlas()
