"""Turn the baked facade passes into finished tiles: surface detail, what is behind the glass, decals, weathering.

  python facade_post.py build [ids..]        fac/NN.npz -> fin/NN.npz (512 px)
  python facade_post.py sheet [ids..]        lit contact sheet
  python facade_post.py wall <style>         lit 8 x 6 wall of one style
  python facade_post.py seams                numeric check of neighbouring borders
  python facade_post.py atlas                facade_c / _n / _m.webp + facade.json

Order for a full rebuild: facade_render.py, interiors.py (both with the bpy python), then `build` and `atlas` here.
Change one tile: edit its function in facade_tiles.py, run facade_render.py <id>, `build <id>`, look at `sheet <id>`, then `atlas`.
Glass mask (R of facade_m): 1 clear pane, about 0.6 pane with curtains or blinds, 0.25 pane that already shows a modelled room.
"""
import json, os, sys, time
sys.dont_write_bytecode = True
import numpy as np
from texlib import *

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex'))
W = 3.2
CLS = ['plaster', 'concrete', 'stone', 'metal', 'plastic', 'woodv', 'woodh', 'fabric', 'plain']

STYLES = [(0, 7, 'bauhaus'), (8, 15, 'block'), (16, 21, 'modern'), (22, 26, 'office'), (27, 32, 'glass'), (33, 34, 'grid'), (35, 38, 'stone'), (39, 41, 'public'), (42, 55, 'street'), (56, 63, 'single')]


def style_of(i):
    return next(s for a, b, s in STYLES if a <= i <= b)


# ------------------------------------------------------------------ surface detail per class (periodic, shared by all tiles of a style)
_cache = {}


def detail(R, style):
    """class -> (albedo factor [R,R] or [R,R,3], height in metres, roughness offset)"""
    key = (R, style)
    if key in _cache:
        return _cache[key]
    sp = lambda seed, lo, hi, beta, **k: spec(R, seed, lo, hi, beta, **k)
    D = {}
    hi = min(R / 2, 420)
    if style == 'block':          # sprayed 'spritz' stucco: coarse grains
        g = sp(801, 90, 260, 0.35)
        g2 = sp(802, 40, 120, 0.6)
        m = sp(803, 3, 30, 1.1)
        h = 0.00085 * np.maximum(g, -0.6) + 0.0007 * g2 + 0.0008 * m
        f = 1 + 0.035 * np.clip(g, -2, 2) + 0.03 * np.clip(g2, -2, 2) + 0.022 * np.clip(m, -2, 2)
    elif style == 'modern':
        g = sp(811, 120, hi, 0.2)
        m = sp(812, 2, 12, 1.2)
        h = 0.00022 * g + 0.0004 * m
        f = 1 + 0.012 * np.clip(g, -2, 2) + 0.008 * np.clip(m, -2, 2)
    elif style == 'stone':        # hand-thrown lime plaster
        g = sp(821, 100, hi, 0.25)
        m = sp(822, 5, 50, 1.0)
        b = sp(823, 2, 8, 1.2)
        h = 0.00034 * g + 0.0011 * m + 0.0012 * b
        f = 1 + 0.020 * np.clip(g, -2, 2) + 0.026 * np.clip(m, -2, 2) + 0.03 * np.clip(b, -2, 2)
    else:                         # smooth trowelled render
        g = sp(831, 100, hi, 0.25)
        m = sp(832, 8, 60, 1.0)
        b = sp(833, 2, 9, 1.2)
        h = 0.00021 * g + 0.00034 * m + 0.00030 * b
        f = 1 + 0.014 * np.clip(g, -2, 2) + 0.014 * np.clip(m, -2, 2) + 0.020 * np.clip(b, -2, 2)
    D['plaster'] = (f, h, 0.0)
    c1, c2, c3 = sp(841, 4, 70, 1.1), sp(842, 14, 220, 0.9), sp(843, 120, hi, 0.2)
    st = sp(844, 10, 160, 0.8, ay=9)
    pin = specks_np(R, 150, 845, 0.10, 0.22)
    D['concrete'] = ((1 + 0.035 * np.clip(c1, -2, 2) + 0.035 * np.clip(c2, -2, 2) + 0.022 * c3 + 0.030 * np.clip(st, -2, 2)) * (1 - 0.42 * pin), 0.0005 * c2 + 0.00018 * c3 - 0.0016 * blur(pin, 0.8), 0.06 * pin)
    s1, s2, s3 = sp(851, 5, 80, 1.05), sp(852, 40, 300, 0.6), sp(853, 8, 60, 0.9, ax=0.45)
    f = np.stack([1 + 0.040 * np.clip(s1, -2, 2) + 0.030 * np.clip(s2, -2, 2) - k * np.clip(s3 - 0.8, 0, 2) for k in (0.03, 0.05, 0.08)], -1)
    pit = specks_np(R, 110, 854, 0.12, 0.24)
    D['stone'] = (f * (1 - 0.35 * pit)[..., None], 0.00045 * s2 + 0.0006 * s1 - 0.0016 * blur(pit, 0.8), 0.05 * pit)
    m1, m2 = sp(861, 3, 40, 1.1), sp(862, 8, 200, 0.7, ay=16)
    D['metal'] = (1 + 0.012 * np.clip(m1, -2, 2) + 0.020 * np.clip(m2, -2, 2), 0.00006 * m1, 0.03 * m1)
    p1, p2 = sp(871, 2, 14, 1.1), sp(872, 10, 200, 0.7, ay=10)
    D['plastic'] = (np.stack([1 + 0.012 * np.clip(p1, -2, 2) + 0.018 * np.clip(p2, -2, 2) - k * n01(p1) for k in (0.0, 0.012, 0.05)], -1), 0.00005 * p1, 0.04 * p1)
    for nm, a, b in (('woodv', 1.0, 22.0), ('woodh', 22.0, 1.0)):
        w1, w2, w3 = sp(881, 14, 160, 0.7, ax=a, ay=b), sp(882, 60, hi, 0.1, ax=a, ay=b), sp(883, 3, 30, 1.0)
        D[nm] = (1 + 0.10 * np.clip(w1, -2, 2) + 0.07 * np.clip(w2, -2, 2) + 0.05 * np.clip(w3, -2, 2), 0.00025 * w1 + 0.00012 * w2, 0.04 * w1)
    q1, q2 = sp(891, 100, hi, 0.0, ax=6), sp(892, 100, hi, 0.0, ay=6)
    D['fabric'] = (1 + 0.025 * q1 + 0.025 * q2, 0.00010 * (q1 + q2), 0.0)
    z = np.zeros((R, R), np.float32)
    D['plain'] = (z + 1, z, 0.0)
    _cache[key] = D
    return D


def specks_np(R, cells, seed, frac, size):
    f1, f2, idn, _, _ = worley(R, cells, cells, seed, 0.95)
    rad = size * pick(idn, seed + 2, 0.5, 1.3)
    return (smooth(rad, rad * 0.5, f1) * (pick(idn, seed + 1) < frac)).astype(np.float32)


# ------------------------------------------------------------------ painting helpers
class Tile:
    def __init__(t, i):
        z = np.load(f'{WORK}/fac/{i:02d}.npz')
        t.i, t.style = i, style_of(i)
        t.irr = z['irr'].astype(np.float32)
        t.R = R = t.irr.shape[0]
        t.nrm = z['nrm'].astype(np.float32)
        t.y = z['y'].astype(np.float32)
        t.alb = z['alb'].astype(np.float32)
        p, m = z['prm'] / np.float32(255), z['msk'] / np.float32(255)
        t.rough, t.glass, t.light = p[..., 0].copy(), p[..., 1].copy(), p[..., 2].copy()
        t.paint, t.decal, t.dirtk = m[..., 0].copy(), m[..., 1].copy(), m[..., 2] * 2
        k = np.concatenate([z['ka'], z['kb'], z['kc']], -1) / np.float32(255)
        t.k = {c: k[..., n] for n, c in enumerate(CLS)}
        t.hints = json.loads(bytes(z['hints']).decode())
        t.px = W / R
        rr, cc = np.mgrid[0:R, 0:R].astype(np.float32)
        t.X = (cc + 0.5) * t.px
        t.Z = W - (rr + 0.5) * t.px
        t.win = smooth(0, 0.13, t.X) * smooth(0, 0.13, W - t.X) * smooth(0, 0.10, t.Z) * smooth(0, 0.10, W - t.Z)
        t.winx = smooth(0, 0.13, t.X) * smooth(0, 0.13, W - t.X)
        t.dirt = np.zeros((R, R, 3), np.float32)       # optical density per channel
        t.h = np.zeros((R, R), np.float32)
        t.r = np.random.default_rng(5000 + i)

    def sp(t, seed, *a, **k):
        return spec(t.R, seed + 97 * t.i, *a, **k)

    def soil(t, m, tint=(0.30, 0.36, 0.46), k=1.0):
        """add dirt: tint = density per channel (more in blue = brownish)"""
        t.dirt += (m * k * t.dirtk)[..., None] * np.asarray(tint, np.float32)

    def paintc(t, m, col, cls_from=None):
        """opaque paint over the albedo"""
        t.alb = mix(t.alb, np.asarray(col, np.float32), np.clip(m, 0, 1))


# ------------------------------------------------------------------ behind the glass
def folds(x, seed, per=0.11):
    r = np.random.default_rng(seed)
    a = r.uniform(0, TAU, 5)
    ph = x / per + 0.55 * np.sin(x * 3.1 + a[0]) + 0.35 * np.sin(x * 7.7 + a[1]) + 0.18 * np.sin(x * 15.1 + a[2])
    f = 0.5 + 0.5 * np.cos(TAU * ph)
    g = 0.5 + 0.5 * np.cos(TAU * ph * 2.07 + a[3])
    return np.clip(0.75 * f ** 0.8 + 0.25 * g, 0, 1)


ROOMS = {'cafe': 'cafe', 'restaurant': 'restaurant', 'reception': 'reception', 'stairs': 'stairwell'}


def modelled(t, h):
    """picture of a modelled room (interiors.py) behind the panes: day colour and lamp light, or None if it was not rendered"""
    name = ('fashion', 'grocer', 'stockroom')[h.get('v', 0)] if h['what'] == 'shop' else ROOMS.get(h['what'])
    p = f'{WORK}/int/{name}.npz'
    if not name or not os.path.exists(p):
        return None
    z = np.load(p)
    q = []
    for k in ('sun', 'art'):
        v = np.stack([np.asarray(Image.fromarray(z[k][..., c].astype(np.float32)).resize((t.R, t.R), Image.BICUBIC)) for c in range(3)], -1)
        v = np.maximum(v, 0)
        m = (t.X > h['x0']) & (t.X < h['x1']) & (t.Z > h['z0']) & (t.Z < min(h['z1'], 2.7))
        q.append(v / np.median(lum(v)[m]))
    sun, art = q
    e = 0.040 * sun + 0.034 * np.minimum(art, 9)
    e = e * (lum(e)[..., None] / 0.074) ** 0.18                       # a little more contrast than the soft daylight gives
    C = 0.42 * (1 - np.exp(-e / 0.42))
    L = 1 - np.exp(-0.78 * lum(art))
    return C, L


def interior(t, h):
    """returns colour, opacity, light for one opening (full-tile arrays, valid inside the rectangle)"""
    X, Z = t.X, t.Z
    x0, x1, z0, z1 = h['x0'], h['x1'], h['z0'], h['z1']
    u, v = (X - x0) / (x1 - x0), (Z - z0) / (z1 - z0)
    r = np.random.default_rng(h['seed'])
    what = h['what']
    col = hexl(h['col']) if h.get('col') else np.array((0.5, 0.48, 0.44), np.float32)
    cover = h.get('cover', 0)
    ws = x1 - x0
    # a lit room: brighter towards ceiling and lamp, uneven, darker furniture low down
    lx = r.uniform(0.25, 0.75)
    lamp = np.exp(-(((X - x0) / ws - lx) * ws / 0.9) ** 2 - ((Z - 2.45) / 0.8) ** 2)
    room = 0.46 + 0.24 * smooth(0.2, 2.6, Z) + 0.32 * lamp + 0.05 * np.clip(t.sp(901 + int(x0 * 10), 2, 9, 1.2), -1.5, 1.5)
    room = room * (1 - 0.35 * smooth(0.95, 0.80, Z) * (np.sin(X * 4.3 + lx * 9) > -0.2))
    C = np.zeros(X.shape + (3,), np.float32) + col
    O = np.zeros_like(X)
    L = room
    wob = 0.0035 * np.sin(Z * 2.1 + lx * 20 + X * 3) + 0.0018 * np.sin(Z * 5 + lx * 5 + X * 17)
    if what in ('curtain', 'sheer'):
        if what == 'curtain':
            l, rr_ = cover
            m = np.maximum(smooth(l + 0.004, l - 0.004, u + wob / ws), smooth(1 - rr_ - 0.004, 1 - rr_ + 0.004, u + wob / ws) if rr_ else 0)
            s = folds(X + wob, h['seed'], 0.095)
            C = col * (0.16 + 0.30 * s)[..., None]
            O = m * 0.96
            L = room * (1 - m) + m * (0.44 + 0.34 * s) * (0.75 + 0.35 * lamp)
        else:
            c = cover or 1.0
            m = smooth(c + 0.004, c - 0.004, u + wob / ws) if h.get('side', 'l') == 'l' else smooth(1 - c - 0.004, 1 - c + 0.004, u)
            s = folds(X + wob, h['seed'], 0.062)
            C = col * (0.17 + 0.17 * s)[..., None]
            O = m * (0.62 + 0.26 * s)
            L = room * (1 - m) + m * (0.62 + 0.26 * s) * (0.78 + 0.35 * lamp)
    elif what in ('blind', 'roller'):
        zb = z1 - (z1 - z0) * cover
        m = smooth(zb - 0.003, zb + 0.003, Z) * (cover > 0)
        bar = smooth(0.012, 0.006, np.abs(Z - zb - 0.010)) * (cover > 0)
        C = col * (0.36 + 0.03 * np.sin(X * 2.2 + lx * 7) - 0.12 * bar)[..., None]
        O = m * 0.96
        L = room * (1 - m) + m * (0.50 + 0.30 * lamp) * (1 - 0.5 * bar)
    elif what == 'venetian':
        zb = z1 - (z1 - z0) * cover
        m = smooth(zb - 0.003, zb + 0.003, Z)
        p = 0.030
        q = (Z / p) % 1.0
        sl = smooth(0.0, 0.25, q) * smooth(1.0, 0.72, q)
        cords = np.minimum(np.abs((X - x0) - 0.18 * ws), np.abs((X - x0) - 0.82 * ws))
        C = col * (0.14 + 0.30 * sl)[..., None] * (1 - 0.35 * smooth(0.006, 0.002, cords))[..., None]
        O = m * (0.55 + 0.42 * sl)
        L = room * (1 - m) + m * (0.75 - 0.42 * sl) * room
    elif what == 'vertical':
        p = 0.105
        q = (X - x0) / p
        n = np.floor(q).astype(int)
        rot = r.uniform(-0.12, 0.12, 200)[np.clip(n, 0, 199)]
        br = 0.34 + 0.55 * rot
        f = q - np.floor(q)
        gap = smooth(0.0, 0.10, f) * smooth(1.0, 0.86 + rot, f)
        m = (u < cover).astype(np.float32)
        C = col * (br * (0.75 + 0.25 * f))[..., None]
        O = m * gap * 0.95
        L = room * (1 - m) + m * (room * (1 - gap) + gap * (0.42 + 0.5 * rot + 0.2 * lamp))
    elif what in ('shop', 'cafe', 'restaurant', 'reception', 'lobby', 'stairs'):
        q = modelled(t, h) if what != 'restaurant' else None
        if q:
            C, L = q
            O = np.full_like(X, 0.96)
        else:
            C, O, L = SCENES[what](t, h, r)
    return C, O, np.clip(L, 0, 1)


def _scene(t, bg):
    """soft picture canvas in tile coordinates"""
    R = t.R
    im = Image.new('RGB', (R, R), tuple(int(255 * v) for v in l2s(np.asarray(bg, np.float32))))
    li = Image.new('L', (R, R), 60)
    di, dl = ImageDraw.Draw(im), ImageDraw.Draw(li)
    k = R / W
    box = lambda x0, x1, z0, z1: [x0 * k, (W - z1) * k, x1 * k, (W - z0) * k]

    def rect(x0, x1, z0, z1, col=None, light=None, round_=0):
        if col is not None:
            di.rounded_rectangle(box(x0, x1, z0, z1), round_ * k, fill=tuple(int(255 * v) for v in l2s(np.asarray(col, np.float32))))
        if light is not None:
            dl.rounded_rectangle(box(x0, x1, z0, z1), round_ * k, fill=int(255 * light))

    def ell(cx, cz, rx, rz, col=None, light=None):
        if col is not None:
            di.ellipse(box(cx - rx, cx + rx, cz - rz, cz + rz), fill=tuple(int(255 * v) for v in l2s(np.asarray(col, np.float32))))
        if light is not None:
            dl.ellipse(box(cx - rx, cx + rx, cz - rz, cz + rz), fill=int(255 * light))

    def poly(p, col=None, light=None):
        q = [(x * k, (W - z) * k) for x, z in p]
        if col is not None:
            di.polygon(q, fill=tuple(int(255 * v) for v in l2s(np.asarray(col, np.float32))))
        if light is not None:
            dl.polygon(q, fill=int(255 * light))

    def done(sm=1.1):
        return blur(s2l(np.asarray(im, np.float32) / 255), sm), blur(np.asarray(li, np.float32) / 255, sm * 1.6)
    return rect, ell, poly, done


def scene_shop(t, h, r):
    v = h.get('v', 0)
    rect, ell, poly, done = _scene(t, (0.050, 0.047, 0.043))
    x0, x1, z0, z1 = h['x0'], h['x1'], h['z0'], h['z1']
    rect(x0, x1, z0, z1, None, 0.55)
    rect(x0, x1, 2.30, z1, (0.10, 0.095, 0.085), 0.85)
    if v == 0:        # clothes: rail with garments at the back, two dress forms in front
        rect(x0, x1, 0.4, 0.62, (0.075, 0.066, 0.055), 0.45)
        x = x0 + 0.25
        while x < x1 - 0.3:
            w = r.uniform(0.045, 0.09)
            c = [(0.09, 0.07, 0.05), (0.03, 0.05, 0.075), (0.11, 0.035, 0.03), (0.10, 0.10, 0.09), (0.03, 0.055, 0.045), (0.13, 0.09, 0.035)][int(r.integers(6))]
            rect(x, x + w * 0.96, 1.62 - r.uniform(0.62, 0.95), 1.62, np.array(c) * r.uniform(0.7, 1.4), r.uniform(0.35, 0.7))
            x += w
        rect(x0 + 0.15, x1 - 0.15, 1.655, 1.67, (0.16, 0.16, 0.16), 0.6)
        for cx, c in ((0.85, (0.16, 0.13, 0.10)), (2.45, (0.05, 0.085, 0.10))):
            ell(cx, 1.62, 0.055, 0.05, (0.14, 0.12, 0.10), 0.5)
            poly([(cx - 0.18, 1.50), (cx - 0.05, 1.57), (cx + 0.05, 1.57), (cx + 0.18, 1.50), (cx + 0.12, 1.15), (cx + 0.24, 0.62), (cx - 0.24, 0.62), (cx - 0.12, 1.15)], c, 0.62)
            rect(cx - 0.01, cx + 0.01, 0.42, 0.62, (0.1, 0.1, 0.1), 0.4)
    elif v == 1:      # shelves with boxes and jars
        for k, z in enumerate((0.62, 1.02, 1.42, 1.82)):
            x = x0 + 0.12
            while x < 1.92:
                w = r.uniform(0.06, 0.17)
                hh = r.uniform(0.12, 0.27)
                c = np.array([(0.14, 0.05, 0.03), (0.13, 0.11, 0.05), (0.04, 0.075, 0.05), (0.13, 0.12, 0.10), (0.04, 0.055, 0.09), (0.10, 0.06, 0.035)][int(r.integers(6))]) * r.uniform(0.7, 1.35)
                rect(x, x + w, z, z + hh, c, r.uniform(0.45, 0.8), 0.008)
                x += w + r.uniform(0.008, 0.05)
            rect(x0, 1.96, z - 0.022, z, (0.13, 0.11, 0.085), 0.65)
        rect(2.15, 2.95, 0.02, 0.95, (0.055, 0.048, 0.04), 0.35)
        rect(2.10, 3.0, 0.95, 0.99, (0.13, 0.11, 0.085), 0.6)
    else:             # dim shop behind a half-open shutter
        rect(x0, x1, 0.0, 0.9, (0.035, 0.032, 0.028), 0.30)
        for k in range(5):
            a = x0 + 0.1 + k * 0.56
            rect(a, a + 0.5, 0.1, r.uniform(0.6, 1.3), np.array((0.06, 0.055, 0.045)) * r.uniform(0.6, 1.5), r.uniform(0.3, 0.6), 0.01)
    for k in range(5):
        cx = x0 + (k + 0.5) * (x1 - x0) / 5
        ell(cx, 2.40, 0.035, 0.018, (0.35, 0.32, 0.26), 1.0)
    C, L = done()
    L = L * (0.72 + 0.30 * smooth(0.6, 2.4, t.Z))
    return C, np.full(t.X.shape, 0.92, np.float32), L * 1.08


def scene_cafe(t, h, r):
    rect, ell, poly, done = _scene(t, (0.048, 0.040, 0.032))
    x0, x1, z0, z1 = h['x0'], h['x1'], h['z0'], h['z1']
    rect(x0, x1, z0, z1, None, 0.50)
    rect(x0, x1, 0.4, 1.05, (0.060, 0.042, 0.028), 0.36)                 # counter
    rect(x0, x1, 1.05, 1.09, (0.13, 0.10, 0.07), 0.7)
    for z in (1.42, 1.74):                                                 # back shelf with bottles
        rect(0.9, 2.4, z - 0.02, z, (0.12, 0.085, 0.055), 0.75)
        x = 0.93
        while x < 2.34:
            w = r.uniform(0.035, 0.06)
            c = np.array([(0.03, 0.06, 0.035), (0.11, 0.065, 0.025), (0.12, 0.12, 0.11), (0.09, 0.03, 0.02)][int(r.integers(4))]) * r.uniform(0.7, 1.4)
            rect(x, x + w, z, z + r.uniform(0.14, 0.24), c, r.uniform(0.5, 0.9), 0.012)
            x += w + r.uniform(0.005, 0.03)
    for cx in (0.45, 1.6, 2.75):                                           # chairs / guests as vague shapes
        rect(cx - 0.17, cx + 0.17, 0.4, 0.86, (0.030, 0.024, 0.018), 0.28, 0.05)
    for cx in (0.55, 1.25, 1.95, 2.65):                                    # pendant lamps
        rect(cx - 0.004, cx + 0.004, 2.12, 2.5, (0.02, 0.02, 0.02), 0.4)
        poly([(cx - 0.03, 2.14), (cx + 0.03, 2.14), (cx + 0.11, 2.02), (cx - 0.11, 2.02)], (0.10, 0.05, 0.025), 0.8)
        ell(cx, 2.015, 0.07, 0.022, (0.42, 0.34, 0.20), 1.0)
    C, L = done()
    return C, np.full(t.X.shape, 0.90, np.float32), L * (0.80 + 0.25 * smooth(0.6, 2.0, t.Z))


def scene_restaurant(t, h, r):
    ph = modelled(t, h)
    rect, ell, poly, done = _scene(t, (0.045, 0.036, 0.028))
    x0, x1 = h['x0'], h['x1']
    rect(x0, x1, 0.0, W, None, 0.50)
    rect(x0, x1, 1.15, 1.75, (0.075, 0.050, 0.032), 0.6)
    for k in range(6):
        cx = x0 + 0.3 + k * 0.48
        rect(cx - 0.13, cx + 0.13, 1.30, 1.66, np.array((0.12, 0.09, 0.06)) * r.uniform(0.5, 1.3), 0.7)
    for cx in (0.65, 1.60, 2.55):
        rect(cx - 0.004, cx + 0.004, 2.0, 2.5, (0.02, 0.02, 0.02), 0.4)
        ell(cx, 1.93, 0.10, 0.085, (0.36, 0.27, 0.15), 1.0)
    C, L = ph or done(1.4)
    s = folds(t.X, h['seed'], 0.055)                                        # half curtain on a rail
    m = smooth(1.262, 1.256, t.Z) * ((t.X < 1.18) | (t.X > 2.02))
    c = hexl('#d9cfb8') * (0.17 + 0.24 * s)[..., None]
    rail = smooth(0.010, 0.006, np.abs(t.Z - 1.265)) * ((t.X < 1.18) | (t.X > 2.02))
    C = mix(mix(C, c, m), hexl('#8f6f38') * 0.5, rail)
    L = L * (1 - m) + m * (0.40 + 0.28 * s)
    return C, np.full(t.X.shape, 0.90, np.float32), L


def scene_reception(t, h, r):
    rect, ell, poly, done = _scene(t, (0.060, 0.060, 0.058))
    x0, x1 = h['x0'], h['x1']
    rect(x0, x1, 0, W, None, 0.60)
    rect(x0, x1, 2.45, W, (0.12, 0.12, 0.115), 0.9)
    rect(0.35, 2.85, 0.9, 2.2, (0.085, 0.066, 0.048), 0.72)
    for k in range(8):
        a = 0.35 + k * 0.3125
        rect(a - 0.004, a + 0.004, 0.9, 2.2, (0.04, 0.032, 0.024), 0.5)
    rect(x0, x1, 0, 0.62, (0.085, 0.083, 0.078), 0.42)
    rect(0.75, 2.45, 0.42, 1.02, (0.13, 0.128, 0.12), 0.78, 0.01)
    rect(0.70, 2.50, 1.02, 1.07, (0.045, 0.045, 0.045), 0.5)
    rect(1.25, 1.52, 1.10, 1.28, (0.02, 0.02, 0.022), 0.35)
    for cx in (0.6, 1.1, 1.6, 2.1, 2.6):
        ell(cx, 2.62, 0.05, 0.016, (0.40, 0.39, 0.35), 1.0)
    C, L = done()
    return C, np.full(t.X.shape, 0.88, np.float32), L


def scene_lobby(t, h, r):
    X, Z = t.X, t.Z
    base = np.array((0.040, 0.046, 0.050), np.float32)
    deep = 0.9 + 0.25 * smooth(0, W, Z) + 0.10 * np.cos(TAU * X / 1.6)
    C = base * deep[..., None]
    col = smooth(0.17, 0.15, np.abs(X - 1.6))
    C = mix(C, np.array((0.085, 0.085, 0.080), np.float32), col * 0.6)
    L = 0.62 + 0.14 * np.cos(TAU * X / 1.6 + 0.6) * np.cos(TAU * Z / W) - 0.22 * col
    return C, np.full(X.shape, 0.6, np.float32), L


def scene_stairs(t, h, r):
    rect, ell, poly, done = _scene(t, (0.062, 0.058, 0.050))
    rect(0, W, 0, W, None, 0.66)
    rect(1.1, 2.9, 0, 0.25, (0.085, 0.080, 0.070), 0.45)
    for k in range(8):
        rect(1.95 + k * 0.11, 3.0, 0.20 + k * 0.17, 0.20 + (k + 1) * 0.17, np.array((0.095, 0.088, 0.076)) * (0.75 + 0.05 * k), 0.50 + 0.03 * k)
        rect(1.95 + k * 0.11, 3.0, 0.355 + k * 0.17, 0.37 + k * 0.17, (0.035, 0.032, 0.028), 0.35)
    rect(1.25, 1.62, 0.25, 1.95, (0.085, 0.050, 0.030), 0.42)              # a flat door
    rect(1.55, 1.575, 1.05, 1.10, (0.2, 0.17, 0.1), 0.7)
    ell(1.80, 2.22, 0.10, 0.05, (0.40, 0.38, 0.30), 1.0)
    C, L = done()
    return C, np.full(t.X.shape, 0.85, np.float32), L


SCENES = dict(shop=scene_shop, cafe=scene_cafe, restaurant=scene_restaurant, reception=scene_reception, lobby=scene_lobby, stairs=scene_stairs)


def paint_glass(t):
    g = t.glass > 0.02
    done = np.zeros_like(g)
    glass_a = t.alb.copy()
    for h in t.hints:
        if h['kind'] != 'content':
            continue
        z0 = 0 if h['what'] == 'restaurant' else h['z0']                     # its glazed door reaches lower than the windows
        m = g & (t.X >= h['x0'] - 0.01) & (t.X <= h['x1'] + 0.01) & (t.Z >= z0 - 0.01) & (t.Z <= h['z1'] + 0.01) & ~done
        done |= m
        C, O, L = interior(t, h)
        w = smooth(0.5, 0.95, t.glass) * m          # frosted panes (0.5) keep their own look
        a = np.clip(O, 0, 1) * w
        # tinted glass filters what is behind it
        tint = glass_a / np.maximum(glass_a.max(-1, keepdims=True), 1e-4)
        f = 0.55 + 0.45 * tint
        dark = np.clip(lum(glass_a) / 0.036, 0.35, 1.15)[..., None]
        t.alb = mix(t.alb, C * f * dark + glass_a * 0.35, a)
        t.light = np.where(m, t.light * L, t.light)
        # the game draws its own generic room wherever the mask is above 0.3: panes with a modelled room are 0.25, rim included
        t.glass = np.where(m, t.glass * 0.25, t.glass) if modelled(t, h) else t.glass * (1 - 0.42 * a)
    # panes without registered content
    r = g & ~done
    if r.any():
        t.light = np.where(r, t.light * (0.70 + 0.12 * np.clip(t.sp(931, 2, 10, 1.1), -1.5, 1.5)), t.light)


# ------------------------------------------------------------------ weathering
def weather(t):
    X, Z, st = t.X, t.Z, t.style
    age = dict(bauhaus=1.1, block=1.45, modern=0.35, office=1.0, glass=0.45, grid=0.55, stone=1.15, public=0.55, street=1.0, single=1.0)[st]
    if t.i in (60, 62, 63):
        age = 0.0
    s1 = spec(t.R, 971, 24, 260, 0.55, ay=16)          # thin vertical runs (shared phase, periodic)
    s2 = t.sp(972, 14, 160, 0.6, ay=9)
    s3 = t.sp(973, 6, 60, 0.8, ay=5)
    run = smooth(-0.1, 1.7, s1)
    run2 = smooth(-0.3, 1.6, s2)
    bigrun = smooth(-0.2, 1.8, s3)
    grime = t.sp(974, 2.5, 60, 1.05)
    lenx = t.sp(978, 7, 110, 0.45)[:1]                 # every run has its own length ...
    lenx = np.clip(0.62 + 0.42 * lenx / max(lenx.std(), 1e-3), 0.14, 1.7)
    dens = t.sp(979, 3, 24, 0.7)[:1]                   # ... and they come in groups
    dens = np.clip(0.55 + 0.45 * dens / max(dens.std(), 1e-3), 0.06, 1.5)
    # general unevenness, fading to nothing at the borders where it is not periodic across tiles
    shared = spec(t.R, 975, 2, 40, 1.1)
    t.soil(np.clip(0.10 + 0.10 * shared, 0, 1), k=0.16 * age)
    t.soil(np.clip(grime - 0.2, 0, 2) * t.win, k=0.17 * age)
    if st in ('bauhaus', 'block', 'stone', 'street') and t.i not in (50,):
        # rain wash from the slab line above and splash dirt near the floor line: a function of height only (+ periodic runs)
        top = np.exp(-(W - Z) / 0.42) * (0.25 + 0.75 * run)
        bot = np.exp(-Z / 0.10) * (0.5 + 0.5 * run)
        t.soil((top * 0.50 + bot * 0.30) * (0.55 if st == 'street' else 1.0), k=0.80 * age)
    for h in t.hints:
        k = h.get('k', 1.0) * age
        if h['kind'] == 'sill':
            L = h.get('L', 0.62)
            q = (h['z'] - Z) / L
            q1 = q / lenx
            fall = np.clip(1 - q1, 0, 1) ** 1.25 * (q > -0.002) * smooth(0, 0.10, Z)
            base = np.clip(1 - q * 4.5, 0, 1) ** 2 * (q > -0.002) * (0.5 + 0.5 * run)      # soot line right under the edge
            x0, x1 = h['x0'], h['x1']
            full = x0 <= 0.02 and x1 >= W - 0.02
            inside = 1.0 if full else smooth(x0 - 0.012, x0 + 0.01, X) * smooth(x1 + 0.012, x1 - 0.01, X)
            ends = 0 if full else np.exp(-((X - x0 - 0.025) / 0.030) ** 2) + np.exp(-((X - x1 + 0.025) / 0.030) ** 2)
            ends = ends * smooth(0.0, 0.05, q) * (0.55 + 0.45 * run2)
            m = (fall * dens * 0.40 * run + 0.16 * base) * inside + np.clip(1 - q, 0, 1) ** 1.25 * (q > -0.002) * smooth(0, 0.10, Z) * (0.20 * bigrun * inside * np.clip(1 - q * 1.6, 0, 1) + 0.55 * ends * np.clip(1 - q * 0.75, 0, 1))
            t.soil(m, (0.36, 0.42, 0.52), k * 1.75)
        elif h['kind'] == 'ledge':
            q = (Z - h['z']) / max(h['t'], 0.01)
            inside = (X > h['x0'] - 0.005) & (X < h['x1'] + 0.005)
            face = inside * (q > 0) * (q < 1.05) * (0.25 + 0.75 * run) * (0.35 + 0.65 * np.clip(q, 0, 1))
            t.soil(face, (0.40, 0.45, 0.52), k * 0.95)
        elif h['kind'] == 'streaks':
            q = (h['z'] - Z) / h['L']
            fall = np.clip(1 - q, 0, 1) * (q >= 0)
            inside = smooth(h['x0'] - 0.01, h['x0'] + 0.01, X) * smooth(h['x1'] + 0.01, h['x1'] - 0.01, X) if h['x1'] - h['x0'] < W - 0.05 else 1.0
            t.soil(fall * inside * (0.25 + 0.75 * run), (0.34, 0.38, 0.44), k * 0.5)
        elif h['kind'] in ('drip', 'rust'):
            q = (h['z'] - Z) / h['L']
            wander_ = 0.010 * np.sin(Z * 5.1 + h['x'] * 9) + 0.005 * np.sin(Z * 13 + h['x'] * 31)
            d = np.abs(X - h['x'] - wander_)
            w = (0.016 + 0.050 * np.clip(q, 0, 1)) if h['kind'] == 'drip' else (0.010 + 0.016 * np.clip(q, 0, 1))
            fall = np.clip(1 - q, 0, 1) ** 0.9 * (q >= 0) * smooth(0, 0.08, Z)
            m = np.exp(-(d / w) ** 2) * fall * (0.35 + 0.65 * run2)
            if h['kind'] == 'drip':
                t.soil(m, (0.46, 0.50, 0.56), k * 0.95)
                lime = smooth(0.35, 0.75, np.exp(-((d - w * 1.1) / (w * 0.35)) ** 2) * fall) * bigrun
                t.dirt -= (lime * 0.10 * min(k, 1.5))[..., None]
            else:
                t.soil(m, (0.22, 0.75, 1.30), k * 0.85)
        elif h['kind'] == 'splash':
            m = np.exp(-Z / 0.22) * (0.45 + 0.55 * n01(t.sp(976, 5, 80, 0.9), 0.4))
            t.soil(m * t.winx + m.mean(1, keepdims=True) * (1 - t.winx), (0.42, 0.50, 0.62), k * 0.75)
    # hairline cracks and repaired patches in plaster
    pl = t.k['plaster'] * (t.glass < 0.02)
    nc = 0 if t.i in (0, 8, 16, 35) else dict(bauhaus=2, block=5, stone=6, street=2).get(st, 0)      # blank tiles repeat most: nothing to recognise
    if nc and t.i not in (48, 50):
        cv = Canvas(t.R, W, 2)
        for _ in range(nc):
            x, z = t.r.uniform(0.3, 2.9), t.r.uniform(0.35, 2.85)
            c = [h for h in t.hints if h['kind'] == 'sill']
            if c and t.r.random() < 0.6:                  # typical: diagonal from a window corner
                q = c[0]
                sd = t.r.choice([-1, 1])
                x, z = (q['x0'] if sd < 0 else q['x1']), q['z']
                a = np.pi / 2 + sd * -t.r.uniform(0.4, 0.9)
            else:
                a = t.r.uniform(0, TAU)
            cracks(cv, t.r, 1, t.r.uniform(0.25, 0.6), 0.0032 if st != 'block' else 0.0042, 1.0, 0.7, 0.42, a, x, W - z)
        cr = cv.get() * pl * t.win
        t.dirt += (cr * (0.55 if st != 'bauhaus' else 0.38))[..., None] * np.array((0.9, 1.0, 1.1), np.float32)
        t.h -= cr * 0.0010
    if (st in ('block', 'stone') or t.i in (55,)) and t.i not in (8, 35):
        for _ in range(2 if st != 'stone' else 3):
            cx, cz = t.r.uniform(0.45, 2.75), t.r.uniform(0.45, 2.7)
            sx, sz = t.r.uniform(0.14, 0.34), t.r.uniform(0.10, 0.28)
            q = np.maximum(np.abs(X - cx) / sx, np.abs(Z - cz) / sz) * 0.6 + np.hypot((X - cx) / sx, (Z - cz) / sz) * 0.4
            q = q + 0.16 * t.sp(int(977 + 10 * cx), 6, 60, 0.9)
            m = smooth(1.03, 0.97, q) * pl * t.win
            rim = smooth(0.10, 0.02, np.abs(q - 1.0)) * pl * t.win
            tone = t.r.choice([-1, 1]) * t.r.uniform(0.05, 0.11)
            t.dirt += (m * tone + rim * 0.07)[..., None] * np.array((0.95, 1.0, 1.1), np.float32)
            t.smooth_patch = np.maximum(getattr(t, 'smooth_patch', 0), m)
    if st in ('bauhaus', 'street') and t.i not in (50, 48):          # flaking / touched-up paint, faint
        q = t.sp(985, 3, 50, 1.0)
        m = smooth(1.25, 1.45, q) * pl * t.win
        t.dirt += (m * t.r.choice([-0.035, 0.045]))[..., None]


# ------------------------------------------------------------------ decals
def deco(t):
    X, Z = t.X, t.Z
    for h in t.hints:
        f = DECO.get(h['kind'])
        if f:
            f(t, h)


def d_perf(t, h):
    p = 0.0300
    r = 0.0088
    u = (t.X - h['x0']) / p
    v = (t.Z - h['z0']) / (p * 0.866)
    row = np.floor(v)
    u = u + 0.5 * (row % 2)
    d = np.hypot((u - np.floor(u) - 0.5) * p, (v - row - 0.5) * p * 0.866)
    ins = (t.X > h['x0']) & (t.X < h['x1']) & (t.Z > h['z0']) & (t.Z < h['z1'])
    # keep whole holes only
    m = smooth(r + t.px * 0.5, r - t.px * 0.5, d) * ins
    t.alb = mix(t.alb, np.array((0.018, 0.018, 0.018), np.float32), m)
    t.rough = t.rough * (1 - m) + 0.9 * m
    t.light = np.maximum(t.light, m * 0.45)


def d_sign(t, h):
    x0, x1, z0, z1 = h['x0'], h['x1'], h['z0'], h['z1']
    n = len(h['lines'])
    col = hexl(h['col'])
    k = t.R / W
    for q, s in enumerate(h['lines']):
        hh = (z1 - z0) / (n + 0.9) * 0.80
        m = text_mask(s, hh * k)
        maxw = (x1 - x0) * 0.86 * k
        if m.shape[1] > maxw:
            im = Image.fromarray((m * 255).astype(np.uint8)).resize((int(maxw), int(m.shape[0] * maxw / m.shape[1])), Image.LANCZOS)
            m = np.asarray(im, np.float32) / 255
        cx = (x0 + x1) / 2 * k
        cz = z1 - (z1 - z0) * (q + 0.72) / (n + 0.44)
        r0, c0 = int((W - cz) * k - m.shape[0] / 2), int(cx - m.shape[1] / 2)
        M_ = np.zeros((t.R, t.R), np.float32)
        M_[r0:r0 + m.shape[0], c0:c0 + m.shape[1]] = m
        t.alb = mix(t.alb, col, M_ * 0.92)
    b = np.maximum(np.abs(t.X - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(t.Z - (z0 + z1) / 2) - (z1 - z0) / 2)
    t.alb = mix(t.alb, col, smooth(0.004, 0.002, np.abs(b + 0.018)) * 0.9)


def d_number(t, h):
    k = t.R / W
    m = text_mask(h['text'], h['h'] * 0.72 * k, '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
    r0, c0 = int((W - h['cz']) * k - m.shape[0] / 2), int(h['cx'] * k - m.shape[1] / 2)
    M_ = np.zeros((t.R, t.R), np.float32)
    M_[r0:r0 + m.shape[0], c0:c0 + m.shape[1]] = m
    t.alb = mix(t.alb, np.array((0.80, 0.79, 0.75), np.float32), M_ * 0.95)


def d_warn(t, h):
    """plain yellow triangle with a bolt"""
    s, cx, cz = h['size'], h['cx'], h['cz']
    cv = Canvas(t.R, W, 3)
    tri = lambda q: [(cx - q, W - cz + q * 0.62), (cx + q, W - cz + q * 0.62), (cx, W - cz - q * 1.11)]
    cv.poly(tri(s), 1.0)
    a = cv.get()
    cv = Canvas(t.R, W, 3)
    cv.poly(tri(s * 0.80), 1.0)
    b = cv.get()
    cv = Canvas(t.R, W, 3)
    z = W - cz
    cv.poly([(cx + 0.010, z - 0.052), (cx - 0.022, z + 0.012), (cx - 0.002, z + 0.012), (cx - 0.012, z + 0.052), (cx + 0.024, z - 0.014), (cx + 0.004, z - 0.014)], 1.0)
    c = cv.get()
    t.alb = mix(t.alb, np.array((0.03, 0.03, 0.03), np.float32), a)
    t.alb = mix(t.alb, np.array((0.62, 0.42, 0.03), np.float32), b)
    t.alb = mix(t.alb, np.array((0.03, 0.03, 0.03), np.float32), c)


def d_band(t, h):
    m = smooth(h['z0'] - 0.003, h['z0'] + 0.003, t.Z) * smooth(h['z1'] + 0.003, h['z1'] - 0.003, t.Z)
    s = 0.94 * smooth(2.9, 2.5, spec(t.R, 992, 4, 90, 0.9))
    t.alb = mix(t.alb, hexl(h['col']), m * s)


def d_atm(t, h):
    x0, x1, z0, z1 = h['x0'], h['x1'], h['z0'], h['z1']
    u, v = (t.X - x0) / (x1 - x0), (t.Z - z0) / (z1 - z0)
    ins = (u > 0) & (u < 1) & (v > 0) & (v < 1)
    g = np.zeros_like(u)
    for k in range(4):
        for s in (0, 1):
            a = 0.06 + s * 0.50
            b = 0.14 + k * 0.17
            g = np.maximum(g, smooth(0.0, 0.012, np.minimum(np.minimum(u - a, a + 0.38 - u), (np.minimum(v - b, b + 0.10 - v)) * 1.2)))
    hd = smooth(0.0, 0.012, np.minimum(np.minimum(u - 0.06, 0.94 - u), np.minimum(v - 0.84, 0.94 - v)))
    t.alb = mix(t.alb, np.array((0.10, 0.23, 0.31), np.float32), g * ins * 0.8)
    t.alb = mix(t.alb, np.array((0.32, 0.38, 0.38), np.float32), hd * ins * 0.8)
    t.light = np.where(ins & (t.light > 0.1), 0.45 + 0.35 * g + 0.5 * hd, t.light)


def d_ghost(t, h):
    """old stone courses showing through thin lime plaster"""
    b = Blocks(t.R, W)
    r = np.random.default_rng(h['seed'])
    hs = [0.32, 0.30, 0.34, 0.32, 0.30, 0.32, 0.34, 0.32, 0.32, 0.32]
    random_courses(b, hs, 0.42, 0.75, h['seed'], 0.12)
    b.done(0.02, 0.0, spec(t.R, 993, 6, 60, 1.0) * 0.006)
    q = np.hypot((t.X - (h['x0'] + h['x1']) / 2) / (h['x1'] - h['x0']), (t.Z - (h['z0'] + h['z1']) / 2) / (h['z1'] - h['z0'])) * 2
    m = smooth(1.25, 0.55, q + 0.22 * t.sp(994, 4, 40, 1.0)) * t.k['plaster'] * t.win
    j = smooth(0.030, 0.006, b.e)
    t.dirt += (m * (0.10 * j + 0.045 * b.gauss(5)))[..., None] * np.array((0.7, 1.0, 1.5), np.float32)
    t.h -= m * j * 0.0022


def d_fallen(t, h):
    """a place where the plaster has come off and the sandstone shows"""
    b = Blocks(t.R, W)
    random_courses(b, [0.32, 0.30, 0.34, 0.32, 0.30, 0.32, 0.34, 0.32, 0.32, 0.32], 0.42, 0.75, 3, 0.12)
    b.done(0.02, 0.0, spec(t.R, 993, 6, 60, 1.0) * 0.006)
    q2 = np.hypot((t.X - h['cx']) / h['rx'], (t.Z - h['cz']) / h['rz']) + 0.16 * t.sp(995, 3, 26, 1.1)
    f = smooth(1.02, 0.94, q2 * 1.35) * t.k['plaster'] * 0.55                    # small and faint: the tile repeats along a wall
    st = ramp(n01(spec(t.R, 996, 10, 200, 0.8)), [(0, '#a08a66'), (0.5, '#bda780'), (1, '#d2c09a')]) * (1 + 0.07 * b.gauss(6))[..., None]
    st = mix(st, hexl('#a59a84'), smooth(0.018, 0.006, b.e))
    t.alb = mix(t.alb, st, f)
    t.paint = t.paint * (1 - f)
    t.h -= f * (0.012 + 0.008 * smooth(0.02, 0.006, b.e)) - f * 0.0018 * spec(t.R, 997, 20, 200, 0.7)
    t.irr = t.irr * (1 - 0.35 * f * smooth(0.86, 1.0, q2))


def spray(R, W_, paths, width, seed, soft=0.45):
    """soft-edged stroke coverage with overspray and drips; paths in metres (x, z)"""
    r = np.random.default_rng(seed)
    cv = Canvas(R, W_, 2)
    dr = Canvas(R, W_, 2)
    for p in paths:
        p = np.asarray(p, float)
        q = np.stack([p[:, 0], W_ - p[:, 1]], 1)
        cv.line(q, width, 1.0)
        for _ in range(int(r.integers(0, 3))):
            j = int(r.integers(len(q)))
            L = r.uniform(0.06, 0.32)
            dr.line([q[j], q[j] + [0, L]], [width * 0.30, width * 0.16], 1.0)
            dr.disc(q[j][0], q[j][1] + L, width * 0.17, 1.0)
    a = cv.get()
    s = width / (W_ / R)
    core = smooth(0.15, 0.75, blur(a, max(0.8, s * 0.12 * (1 + soft))))
    halo = np.clip(blur(a, s * 0.45), 0, 1) * 0.30 * smooth(-0.3, 1.0, white(R, seed + 1))
    return np.clip(np.maximum(np.maximum(core, halo), dr.get() * 0.9), 0, 1)


def spline(p, k=14):
    """Catmull-Rom through the points"""
    p = np.asarray(p, float)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, k, endpoint=False):
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-1])
    return np.array(out)


def scribble(r, x, z, w, h):
    """a fluent one-line tag: loops of changing size with an underline, not letters"""
    n = r.uniform(2.6, 4.4)
    t = np.linspace(0, 1, 150)
    ph = r.uniform(0, TAU)
    env = 0.55 + 0.45 * np.interp(t, np.linspace(0, 1, 7), r.uniform(-0.6, 1.0, 7))
    lean = r.uniform(0.15, 0.5) * h
    a = TAU * n * t + ph
    px = w * t + (0.55 + 0.35 * np.sin(3.1 * a / n)) * w / n * 0.55 * np.cos(a)
    pz = h * (0.5 + 0.5 * np.sin(a) * env)
    c = np.stack([x + px + lean * (pz / h - 0.5), z + pz], 1)
    e = c[-1]
    k = r.choice([-1, 1])
    tail = spline([e, e + [w * 0.16, h * 0.25 * k], e + [w * 0.22, -h * 0.55], [x + w * 0.45, z - h * 0.32], [x - w * 0.06, z - h * 0.22], [x + w * 0.10, z - h * 0.42]])
    return [c, tail]


def obox(X, Z, cx, cz, hw, hh, a, rad=0.03):
    dx, dz = X - cx, Z - cz
    u, v = np.abs(dx * np.cos(a) + dz * np.sin(a)) - hw + rad, np.abs(-dx * np.sin(a) + dz * np.cos(a)) - hh + rad
    return np.hypot(np.maximum(u, 0), np.maximum(v, 0)) + np.minimum(np.maximum(u, v), 0) - rad


def arc(X, Z, cx, cz, R_, w, a0, a1):
    """ring segment from angle a0 to a1"""
    dx, dz = X - cx, Z - cz
    an = np.mod(np.arctan2(dz, dx) - a0, TAU)
    span = a1 - a0
    d = np.abs(np.hypot(dx, dz) - R_) - w
    e0 = np.hypot(dx - R_ * np.cos(a0), dz - R_ * np.sin(a0)) - w
    e1 = np.hypot(dx - R_ * np.cos(a1), dz - R_ * np.sin(a1)) - w
    return np.where(an <= span, d, np.minimum(e0, e1))


def piece(X, Z):
    """five interlocking angular shapes (signed distances): bolt, eye, double chevron, crown, hooked arrow - no letters"""
    P = np.pi
    s = []
    u = X - 0.16 * (Z - 1.15)                      # italic slant
    # bolt with a barbed foot
    s.append(np.minimum.reduce([obox(u, Z, 0.62, 1.47, 0.080, 0.23, -0.42), obox(u, Z, 0.60, 1.22, 0.20, 0.070, 0.22), obox(u, Z, 0.55, 1.00, 0.075, 0.22, -0.42), obox(u, Z, 0.42, 0.78, 0.15, 0.060, 0.55)]))
    # eye: open ring with a pupil and a lash
    s.append(np.minimum.reduce([arc(u, Z, 1.10, 1.12, 0.265, 0.075, 0.30 * P, 2.05 * P), np.hypot(u - 1.10, Z - 1.12) - 0.085, obox(u, Z, 1.18, 1.52, 0.060, 0.14, -0.35)]))
    # double chevron
    s.append(np.minimum.reduce([obox(u, Z, 1.60, 1.33, 0.070, 0.27, 0.62), obox(u, Z, 1.60, 0.94, 0.070, 0.27, -0.62), obox(u, Z, 1.86, 1.27, 0.055, 0.19, 0.62), obox(u, Z, 1.86, 1.00, 0.055, 0.19, -0.62)]))
    # crown of three prongs on a bar
    s.append(np.minimum.reduce([obox(u, Z, 2.22, 0.80, 0.21, 0.070, 0.06), obox(u, Z, 2.09, 1.12, 0.060, 0.33, 0.20), obox(u, Z, 2.22, 1.18, 0.060, 0.42, 0.0), obox(u, Z, 2.36, 1.10, 0.060, 0.32, -0.22), np.hypot(u - 2.02, Z - 1.50) - 0.072, np.hypot(u - 2.22, Z - 1.64) - 0.072, np.hypot(u - 2.44, Z - 1.47) - 0.072]))
    # hook that ends in an arrow head
    ar = np.maximum(np.maximum((u - 2.86) * 0.80 + (Z - 1.62) * 0.60, -(u - 2.60) * 0.95 + (Z - 1.62) * 0.30), -(Z - 1.36) + (u - 2.71) * 0.18)
    s.append(np.minimum.reduce([arc(u, Z, 2.69, 0.92, 0.175, 0.070, -0.95 * P, 0.30 * P), obox(u, Z, 2.68, 1.24, 0.065, 0.24, 0.10), ar]))
    return s


def d_tags(t, h):
    r = np.random.default_rng(h['seed'])
    on = t.decal * ((t.Z > h['z0']) & (t.Z < h['z1']))
    R = t.R

    def put(m, col, k=0.93):
        t.alb = mix(t.alb, np.asarray(col, np.float32) * (0.93 + 0.05 * spec(R, 998, 40, 300, 0.4))[..., None], np.clip(m * k, 0, 1) * on)
        t.rough = np.where(m * on > 0.5, 0.42, t.rough)
    if not h.get('few'):
        # one big angular piece with block shadow (abstract, no lettering)
        X, Z = t.X, t.Z
        fuzz = 0.004 * spec(R, 1031, 20, 200, 0.5)
        S0 = piece(X, Z)
        px = t.px
        f = lambda d, w=0.8: smooth(px * w, -px * w, d)
        every = np.minimum.reduce(S0)
        cloud = every - 0.17 - 0.05 * np.sin(X * 9 + 1) * np.cos(Z * 8) - 0.02 * spec(R, 1032, 3, 20, 1.0)
        put(smooth(0.05, -0.03, cloud) * 0.92, hexl('#d9dfd8'))
        put(smooth(0.018, 0.0, np.abs(cloud) - 0.006) * smooth(0.02, -0.02, cloud), hexl('#8fb6c4'), 0.6)
        ext = np.minimum.reduce([np.minimum.reduce(piece(X + k * 0.014, Z + k * 0.012)) for k in range(1, 9)])
        put(f(ext - 0.012 + fuzz, 1.2), hexl('#1b2131'))
        pal = [('#d8443a', '#f0a03c'), ('#e2683a', '#f3c64a'), ('#2f8b8f', '#8fd0b0'), ('#2f6ea6', '#74c1d6'), ('#8a3f86', '#e07a8f')]
        for k, d in enumerate(S0):
            put(f(d - 0.020 + fuzz, 1.2), hexl('#1b2131'))
            g = np.clip((Z - 0.70) / 0.95 + 0.05 * spec(R, 1040 + k, 3, 40, 0.9), 0, 1)
            c = mix(hexl(pal[k][0]), hexl(pal[k][1]), smooth(0.15, 0.85, g))
            c = mix(c, c * 0.62, smooth(0.0, 0.05, X * 0.35 - Z * 0.94 + 0.55 + 0.03 * np.sin(X * 14)) * 0.55)
            put(f(d + 0.004 + fuzz, 1.2), c, 0.96)
            sh = piece(X + 0.012, Z - 0.012)[k]                       # bevel highlight on the upper left edges
            put(f(d + 0.014) * smooth(-0.022, -0.012, sh) * smooth(-0.2, 0.6, spec(R, 1050 + k, 2, 12, 0.8)), hexl('#f7f4ea'), 0.85)
        for (x, z, q) in ((0.62, 1.60, 0.030), (1.62, 1.47, 0.024), (2.62, 1.52, 0.028)):
            put(smooth(q, q * 0.4, np.hypot(X - x, Z - z)) + 0.9 * smooth(0.006, 0.002, np.abs(X - x)) * smooth(q * 3, 0, np.abs(Z - z)) + 0.9 * smooth(0.006, 0.002, np.abs(Z - z)) * smooth(q * 3, 0, np.abs(X - x)), hexl('#fffdf4'), 0.9)
        put(spray(R, W, scribble(r, 0.35, 1.93, 0.62, 0.20), 0.020, 71), hexl('#b9322f'))
        put(spray(R, W, scribble(r, 1.95, 1.98, 0.80, 0.18), 0.017, 72), hexl('#20232a'))
        put(spray(R, W, scribble(r, 2.15, 0.30, 0.55, 0.15), 0.017, 73), hexl('#e8e6dd'))
        put(spray(R, W, scribble(r, 0.40, 0.27, 0.48, 0.14), 0.016, 74), hexl('#20232a'))
    else:
        z0 = h['z0']
        put(spray(R, W, scribble(r, 0.42, z0 + 0.30, 0.95, 0.34), 0.026, 81), hexl('#24466f'))
        put(spray(R, W, scribble(r, 1.75, z0 + 0.42, 0.75, 0.24), 0.018, 82), hexl('#20232a'))
        put(spray(R, W, scribble(r, 2.05, z0 + 0.12, 0.55, 0.14), 0.016, 83), hexl('#9a2f35'))


def d_mural(t, h):
    """abstract mural: hills, sun discs, leaves and interlaced bands"""
    R = t.R
    X, Z = t.X, t.Z
    w1 = spec(R, 1011, 2, 8, 1.4)
    edge = 0.012 * spec(R, 1012, 8, 90, 0.8)
    ins = np.minimum(np.minimum(X - 0.12, W - 0.12 - X), np.minimum(Z - 0.14, 2.92 - Z)) + edge
    A = smooth(0.0, 0.012, ins) * t.decal
    pal = {k: hexl(v) for k, v in dict(sand='#e3cfa4', coral='#d06a4f', teal='#2f7f83', navy='#27405f', ochre='#dd9f3f', mint='#9cc4b0', cream='#efe6d2', brick='#9c4538').items()}
    px = t.px * 0.8
    f = lambda d: smooth(px, -px, d)
    c = np.broadcast_to(pal['sand'], (R, R, 3)).copy()
    # sun with rings
    d = np.hypot(X - 2.18, Z - 2.05)
    for rad, col in ((0.72, 'ochre'), (0.60, 'cream'), (0.52, 'coral'), (0.34, 'ochre'), (0.24, 'cream')):
        c = mix(c, pal[col], f(d - rad))
    # rolling hills
    for z0, a1, p1, a2, p2, col in ((1.55, 0.20, 0.4, 0.05, 2.2, 'mint'), (1.24, 0.17, 2.6, 0.06, 0.4, 'teal'), (0.92, 0.15, 4.4, 0.05, 1.3, 'navy'), (0.58, 0.13, 1.2, 0.04, 3.1, 'coral'), (0.34, 0.06, 3.3, 0.03, 0.2, 'brick')):
        zz = z0 + a1 * np.sin(X * 1.55 + p1) + a2 * np.sin(X * 4.1 + p2)
        c = mix(c, pal['cream'], f(Z - zz - 0.028))
        c = mix(c, pal[col], f(Z - zz))
        # hatch lines inside the hill
        ln = np.abs(((zz - Z) / 0.085) % 1.0 - 0.5) * 0.085
        c = mix(c, pal['cream'], f(0.006 - 0.0425 + ln) * (Z < zz - 0.05) * 0.0 + f(np.abs(((zz - Z) / 0.09) % 1.0 - 0.5) * 0.09 - 0.0045) * (Z < zz - 0.06) * (Z > zz - 0.30) * 0.65)
    # big leaves
    rr = np.random.default_rng(h['seed'])
    for k, (x, z, a, L, col) in enumerate(((0.62, 0.35, 1.80, 1.55, 'teal'), (0.70, 0.35, 1.35, 1.75, 'ochre'), (0.80, 0.35, 0.95, 1.45, 'navy'), (0.52, 0.35, 2.25, 1.05, 'coral'), (2.62, 0.25, 1.75, 1.05, 'cream'), (2.70, 0.25, 1.25, 1.15, 'mint'))):
        dx, dz = X - x, Z - z
        u = (dx * np.cos(a) + dz * np.sin(a)) / L
        bend = 0.16 * L * u ** 2 * (1 if k % 2 else -1)
        v = -dx * np.sin(a) + dz * np.cos(a) + bend
        wd = 0.17 * L * np.sin(np.pi * np.clip(u, 0, 1) ** 0.75) ** 1.1
        dd = np.abs(v) - wd
        on = (u > 0.0) & (u < 1.0)
        c = mix(c, pal['cream'], f(dd - 0.018) * on)
        c = mix(c, pal[col], f(dd) * on)
        c = mix(c, pal['cream'], f(np.abs(v) - 0.007) * on)
        vein = np.abs((u * 9 - np.abs(v) / (0.17 * L) * 1.2) % 1.0 - 0.5) * L / 9
        c = mix(c, pal['cream'], f(vein - 0.005) * on * (dd < -0.02) * 0.85)
    # interlaced band across the top
    for k, (col, ph) in enumerate((('navy', 0.0), ('coral', np.pi))):
        zz = 2.70 + 0.07 * np.sin(X * TAU / 0.72 + ph)
        over = np.cos(X * TAU / 0.72 + ph) > 0
        c = mix(c, pal['cream'], f(np.abs(Z - zz) - 0.040))
        c = mix(c, pal[col], f(np.abs(Z - zz) - 0.028))
    # sun-faded, uneven, plaster grain comes through
    fade = n01(spec(R, 1013, 2, 40, 1.1), 0.35)
    c = mix(c, lum(c)[..., None] * 0.6 + 0.26, 0.14 + 0.18 * fade)
    chips = smooth(2.15, 2.5, spec(R, 1014, 6, 130, 0.85) + 0.5 * smooth(0.6, 0.1, Z))
    A = A * (1 - chips)
    t.alb = mix(t.alb, c * 0.92, A)
    t.paint = np.clip(1 - A, 0, 1) * t.k['plaster']


def d_posters(t, h):
    """layers of plain paper: pasted, wrinkled, torn, bleached"""
    r = np.random.default_rng(h['seed'])
    R = t.R
    X, Z = t.X, t.Z
    cols = ['#f1ece0', '#e9eae4', '#f0dfa6', '#c3d9e0', '#efc4b0', '#f4f0e6', '#b8d4c0', '#f1ece0']
    inks = ['#b8483a', '#2f6485', '#d19a34', '#4a7a58', '#38383a']
    wr = spec(R, 1021, 5, 90, 1.0)                       # wrinkles from the glue
    fine = spec(R, 1025, 40, 300, 0.5)
    tearn = spec(R, 1022, 2.5, 40, 1.35)
    tearf = spec(R, 1026, 20, 150, 0.9)
    ins = smooth(0.22, 0.40, X) * smooth(3.02, 2.85, X) * smooth(0.70, 0.86, Z) * smooth(2.52, 2.38, Z)
    t.alb = t.alb * (1 - ins * (0.16 + 0.08 * np.clip(spec(R, 1023, 5, 90, 0.8, ax=2.5), -1, 2)))[..., None]      # grey glue film
    sheets = []
    for row, z in enumerate((2.02, 1.26)):
        x = 0.33 + 0.10 * row
        while x < 2.55:
            w, hh = [(0.50, 0.70), (0.48, 0.68), (0.35, 0.50), (0.70, 0.50)][int(r.choice(4, p=[0.5, 0.25, 0.15, 0.10]))]
            sheets.append((x + w / 2 + r.normal(0, 0.010), z + r.normal(0, 0.014), w, hh, r.random()))
            x += w + r.uniform(-0.03, 0.025)
    sheets += [(r.uniform(0.7, 2.5), r.uniform(1.2, 2.05), 0.35, 0.50, 0.05 + 0.9 * r.random()) for _ in range(4)]
    lift = np.zeros((R, R), np.float32)
    px = t.px * 0.7
    for n, (cx, cz, w, hh, mode) in enumerate(sheets):
        a = r.normal(0, 0.018)
        dx, dz = X - cx, Z - cz
        u, v = dx * np.cos(a) + dz * np.sin(a), -dx * np.sin(a) + dz * np.cos(a)
        e = np.minimum(w / 2 - np.abs(u), hh / 2 - np.abs(v))
        nt = np.roll(tearn, (int(r.integers(R)), int(r.integers(R))), (0, 1)) * 0.05 + 0.0012 * tearf
        sx, sz = r.choice([-1, 1], 2)
        if mode < 0.42:                                   # whole, one dog-eared corner
            keep = np.minimum(e, w * 0.40 + hh * 0.40 - u * sx - v * sz + nt)
        elif mode < 0.80:                                 # a corner or a side torn off
            keep = np.minimum(e, 0.24 * w - (u * sx + v * sz * r.uniform(0.2, 0.9)) + nt * 1.5)
        else:                                             # only the glued rim and rags are left
            keep = np.minimum(e, nt * 1.6 + 0.10 - e * 1.1)
        back = np.minimum(e, keep + 0.008 + 0.0035 * np.clip(tearf, -1, 2))        # white fibres along the tear
        m, mb = smooth(-px, px, keep), smooth(-px, px, back)
        sh = np.clip(blur(mb, 2.6) - mb, 0, 1)
        t.alb = t.alb * (1 - 0.45 * sh)[..., None]
        c = hexl(cols[int(r.integers(len(cols)))]) * r.uniform(0.84, 0.97)
        wrk = np.roll(wr, (int(r.integers(R)), int(r.integers(R))), (0, 1))
        c = c * (1 + 0.022 * wrk + 0.010 * fine)[..., None]
        yell = n01(np.roll(spec(R, 1024, 2, 30, 1.1), (n * 37, n * 91), (0, 1)), 0.4)
        c = c * mix(np.ones(3, np.float32), np.array((0.93, 0.86, 0.70), np.float32), yell * r.uniform(0.2, 0.9))
        kind = r.random()                                 # plain blocks of ink, nothing legible
        ink = hexl(inks[int(r.integers(len(inks)))])
        fade = 0.55 + 0.35 * r.random()
        if kind < 0.40:
            blk = smooth(0.0, 0.004, np.minimum(w * 0.40 - np.abs(u), hh * 0.24 - np.abs(v - hh * 0.14)))
            c = mix(c, ink, blk * fade)
            for q in range(3):
                bar = smooth(0.0, 0.003, np.minimum(w * (0.38 - 0.07 * q) - np.abs(u), 0.011 - np.abs(v + hh * (0.20 + 0.075 * q))))
                c = mix(c, hexl('#4a4a4c'), bar * 0.55)
        elif kind < 0.62:
            c = mix(c, ink, smooth(0.0, 0.004, w * 0.27 - np.hypot(u, v - hh * 0.08)) * fade)
        elif kind < 0.78:
            c = mix(c, ink, smooth(0.0, 0.004, e - 0.02) * 0.62 * fade)
        t.alb = mix(t.alb, np.array((0.80, 0.79, 0.76), np.float32), mb)
        t.alb = mix(t.alb, c, m)
        t.paint = t.paint * (1 - mb)
        t.rough = t.rough * (1 - mb) + 0.80 * mb
        lift = np.where(mb > 0.5, lift + 0.0004, lift)
        t.h += m * (0.0010 * wrk * smooth(0.0, 0.05, e) + 0.00012 * fine)
        t.h += smooth(0.030, 0.0, keep) * m * smooth(0.0, 0.03, nt) * 0.0035
    t.h += lift


def d_cove(t, h):
    q = (t.Z - h['z0']) / (h['z1'] - h['z0'])
    m = (t.light > 0.3) & (q > -0.05) & (q < 1.05)
    t.light = np.where(m, np.clip(1.05 - 0.55 * np.abs(q - 0.15), 0.4, 1), t.light)
    # soft spill on the wall below the lip
    sp_ = 0.16 * np.exp(-(h['z0'] - 0.09 - t.Z) / 0.30) * (t.Z < h['z0'] - 0.09)
    t.light = np.maximum(t.light, sp_)


def d_pilotis(t, h):
    """deep shade under the building, a sunlit yard behind it"""
    X, Z = t.X, t.Z
    deep = smooth(0.40, 0.60, t.y)
    p = f'{WORK}/int/pilotis.npz'
    if os.path.exists(p):                                            # the modelled ground floor of interiors.py
        z = np.load(p)
        sun, art = [np.stack([np.asarray(Image.fromarray(np.maximum(z[k][..., c], 0).astype(np.float32)).resize((t.R, t.R), Image.BICUBIC)) for c in range(3)], -1) for k in ('sun', 'art')]
        m = (t.Z < 2.6) & (X > 0.2) & (X < 3.0)
        e = 0.62 * np.maximum(sun, 0) / np.percentile(lum(sun)[m], 98)
        e = 0.62 * (1 - np.exp(-e / 0.62)) + 0.008
        t.alb = mix(t.alb, e, deep)
        t.irr = mix(t.irr, np.ones_like(t.irr), deep)
        t.nrm = mix(t.nrm, np.array((0, 0, 1), np.float32), deep)
        t.rough = t.rough * (1 - deep) + 0.8 * deep
        for c in t.k:
            t.k[c] = t.k[c] * (1 - deep)
        t.dirtk = t.dirtk * (1 - deep)
        t.paint = t.paint * (1 - deep)
        L = 1 - np.exp(-0.75 * lum(np.maximum(art, 0)) / np.median(lum(art)[m]))
        t.light = np.where(deep > 0.5, L, t.light)
        return
    t.irr = mix(t.irr, np.maximum(t.irr, 1e-3) ** 0.62 * 0.50, deep)
    f = blur(spec(t.R, 1061, 6, 90, 1.0), 1.0)
    g = blur(spec(t.R, 1062, 3, 24, 1.2), 1.0)
    leaf = ramp(n01(f + 0.5 * g, 0.4), [(0, (0.012, 0.024, 0.008)), (0.45, (0.050, 0.085, 0.026)), (0.8, (0.150, 0.205, 0.065)), (1, (0.30, 0.34, 0.14))])
    house = np.array((0.50, 0.46, 0.38), np.float32) * (1 + 0.04 * g)[..., None]
    win = (np.abs(((X + 0.1) / 0.62) % 1 - 0.5) < 0.22) & (np.abs((Z / 0.95) % 1 - 0.62) < 0.2)
    house = np.where(win[..., None], np.array((0.10, 0.11, 0.115), np.float32), house)
    c = mix(house, leaf, smooth(-0.1, 0.1, 1.62 + 0.34 * g + 0.10 * f - Z))
    c = mix(c, leaf * 1.1, smooth(0.55, 0.85, f * 0.4 + g * 0.8 + 0.5 * (X - 2.3)))
    path = np.array((0.42, 0.38, 0.31), np.float32) * (1 + 0.05 * f)[..., None]
    c = mix(c, path, smooth(0.42, 0.38, Z + 0.02 * g))
    c = mix(c, path * 0.45, smooth(0.42, 0.38, Z + 0.02 * g) * smooth(0.0, 0.5, f + g))
    m = t.decal * deep
    t.alb = mix(t.alb, blur(c, 1.2) * 0.80, m)
    t.irr = mix(t.irr, np.full_like(t.irr, 0.78), m)
    t.light = np.where(deep > 0.5, np.clip(0.06 + 0.30 * np.exp(-((X - 0.8) / 0.75) ** 2 - ((Z - 2.35) / 0.75) ** 2), 0, 1) * (1 - 0.8 * m), t.light)


DECO = dict(perf=d_perf, sign=d_sign, number=d_number, warn=d_warn, band=d_band, atm=d_atm, ghost=d_ghost, fallen=d_fallen, tags=d_tags, mural=d_mural, posters=d_posters, cove=d_cove, pilotis=d_pilotis)


# ------------------------------------------------------------------ assembly
PLAIN_EDGE = {'bauhaus', 'block', 'modern', 'stone', 'street'}


def finish(i):
    t = Tile(i)
    R = t.R
    D = detail(R, 'smooth' if t.style in ('bauhaus', 'street', 'single') else t.style)
    # wall AO returns to exactly 1 at the border for plaster styles, so any two tiles meet without a step
    irr = np.clip(t.irr, 0, 1.12)
    if t.style in PLAIN_EDGE and i not in (14, 48, 51):
        pl = t.k['plaster']
        e = smooth(0, 0.16, t.X) * smooth(0, 0.16, W - t.X)
        if t.style in ('bauhaus', 'street'):
            e = e * smooth(0, 0.10, W - t.Z)
        irr = irr * (1 - pl * (1 - e)) + (pl * (1 - e)) * (1 - (1 - irr) * e * 0.5)
    t.irr = irr
    paint_glass(t)
    deco(t)
    irr = t.irr
    weather(t)
    fac = np.zeros((R, R, 3), np.float32)
    h = t.h.copy()
    dr = np.zeros((R, R), np.float32)
    sp_ = np.clip(getattr(t, 'smooth_patch', np.zeros((R, R), np.float32)), 0, 1)
    for c, k in t.k.items():
        if k.max() < 0.01:
            continue
        f, hh, rr = D[c]
        if c == 'plaster' and sp_.max() > 0:
            f2, h2, _ = detail(R, 'smooth')['plaster']
            f, hh = f * (1 - sp_) + f2 * sp_, hh * (1 - sp_) + h2 * sp_
        fac += (f if f.ndim == 3 else f[..., None]) * k[..., None]
        h += hh * k
        dr += rr * k
    tot = sum(t.k.values())
    fac += np.clip(1 - tot, 0, 1)[..., None]
    g = smooth(0.02, 0.4, t.glass)
    h *= (1 - g)
    # one plaster tone for all painted styles: the game puts street tiles next to and below every one of them
    pf = np.array(dict(block=(1.066, 1.068, 1.080), modern=(0.985, 0.982, 0.975)).get(t.style, (1, 1, 1)), np.float32)
    fac = fac * (1 + t.k['plaster'][..., None] * (pf - 1))
    dirt = np.clip(t.dirt, -0.25, 2.2) * (1 - 0.75 * g)[..., None]
    alb = t.alb * fac * np.exp(-dirt)
    ao = np.clip(irr, 0.02, 1.1) ** 1.15
    alb = alb * ao[..., None]
    # normals: baked + fine relief (height is smoothed where the tile is glass or strongly inclined)
    nd = normal(h, t.px)
    n = t.nrm / np.maximum(np.linalg.norm(t.nrm, axis=-1, keepdims=True), 1e-5)
    n[..., 2] = np.maximum(n[..., 2], 0.12)
    n = nadd(n, nd)
    rough = np.clip(t.rough + dr + 0.10 * np.clip(dirt.mean(-1), 0, 1) * (1 - g) + 0.03 * g * np.clip(t.dirt.mean(-1), 0, 1), 0.04, 1)
    q = R // 512
    c, n, rough = down(alb, q), down(n, q), down(rough, q)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-5)
    m = np.stack([down(np.clip(v, 0, 1), q) for v in (t.glass, t.paint * (1 - g), t.light)], -1)
    os.makedirs(f'{WORK}/fin', exist_ok=True)
    np.savez(f'{WORK}/fin/{i:02d}.npz', c=np.clip(c, 0, 1).astype(np.float16), n=n.astype(np.float16), r=rough.astype(np.float16), m=m.astype(np.float16))


def load(i):
    z = np.load(f'{WORK}/fin/{i:02d}.npz')
    return [z[k].astype(np.float32) for k in 'cnrm']


SUN = (-0.62, 0.62, 0.48)
PAINT = dict(bauhaus='#f0e6d0', block='#d9ccb4', modern='#efece4', office='#ffffff', glass='#ffffff', grid='#ffffff', stone='#ecd9b4', public='#ffffff', street='#e9dcc4', single='#ffffff')


def shade(i, paint=None, night=False):
    c, n, r, m = load(i)
    p = hexl(paint or PAINT[style_of(i)])
    c = c * (1 - m[..., 1:2] * (1 - p))
    if night:
        L = c * np.array((0.020, 0.024, 0.040), np.float32) + m[..., 2:3] ** 1.3 * np.array((1.0, 0.72, 0.42), np.float32) * 0.9
        return np.clip(l2s(L * 1.4), 0, 1)
    out = s2l(lit(c, n, r, sun=SUN))
    # cheap sky reflection in the glass: brighter upwards, wobbling with the pane normal
    ry = 2 * n[..., 2] * n[..., 1]
    rx = 2 * n[..., 2] * n[..., 0]
    zz = np.linspace(1, 0, c.shape[0], dtype=np.float32)[:, None]
    sky = ramp(np.clip(0.42 + 9 * ry + 5 * rx + 0.28 * zz, 0, 1), [(0, (0.07, 0.075, 0.07)), (0.35, (0.16, 0.17, 0.17)), (0.6, (0.34, 0.42, 0.50)), (1, (0.40, 0.55, 0.78))])
    out = out + sky * (0.16 * m[..., 0:1])
    return np.clip(l2s(out), 0, 1)


def sheet(ids, path, scale=2, night=False, cols=None):
    cols = cols or min(8, max(1, int(np.ceil(np.sqrt(len(ids) * 1.6)))))
    rows = int(np.ceil(len(ids) / cols))
    s = 512 // scale
    im = np.ones((rows * (s + 6), cols * (s + 6), 3), np.float32)
    for k, i in enumerate(ids):
        a = shade(i, night=night)
        a = down(a, scale)
        y, x = (k // cols) * (s + 6), (k % cols) * (s + 6)
        im[y:y + s, x:x + s] = a
    save_png(path, im)


LAYOUT = {  # 6 floors x 8 bays, tile indices per bay column (upper floors) + ground row for the plaster styles
    'bauhaus': ([[1, 3, 3, 6, 3, 3, 2, 0], [1, 3, 3, 6, 3, 3, 4, 7], [4, 3, 3, 6, 3, 3, 2, 7], [1, 5, 5, 6, 3, 3, 1, 7], [2, 5, 5, 6, 3, 3, 4, 7]], [42, 43, 47, 45, 44, 46, 53, 49]),
    'block': ([[9, 13, 14, 13, 11, 15, 10, 8], [12, 13, 14, 13, 11, 15, 9, 8], [10, 13, 14, 13, 12, 15, 10, 8], [9, 13, 14, 13, 11, 15, 12, 8], [12, 13, 14, 13, 9, 15, 10, 8]], [48, 48, 47, 52, 49, 55, 50, 46]),
    'modern': ([[17, 19, 18, 20, 21, 17, 19, 16], [17, 19, 18, 20, 21, 17, 19, 16], [17, 19, 18, 20, 21, 17, 19, 16], [18, 19, 18, 20, 21, 17, 19, 16], [17, 19, 18, 20, 21, 17, 19, 16]], [51, 42, 43, 47, 44, 53, 49, 46]),
    'office': ([[24, 22, 22, 22, 23, 23, 25, 26]] * 5, [51, 51, 54, 42, 51, 43, 54, 52]),
    'glass': ([[27, 27, 28, 28, 29, 30, 31, 32]] * 6, None),
    'grid': ([[33, 34, 33, 33, 34, 33, 34, 33], [34, 33, 33, 34, 33, 34, 33, 33]] * 3, None),
    'stone': ([[35, 36, 37, 36, 35, 37, 36, 35], [36, 35, 38, 35, 37, 36, 38, 37]], None),
    'public': ([[39, 40, 40, 41, 41, 41, 39, 39]] * 4, None),
    'single': ([[56, 56, 57, 57, 58, 58, 59, 59], [60, 60, 61, 61, 62, 62, 63, 63]], None),
}


def wall(style, scale=2, night=False):
    up, ground = LAYOUT[style]
    rows = [np.concatenate([down(shade(i, night=night), scale) for i in r], 1) for r in up]
    if ground:
        rows.append(np.concatenate([down(shade(i, PAINT[style], night=night), scale) for i in ground], 1))
    return np.concatenate(rows, 0)


def mask8(m):
    """few, exact levels: compresses losslessly. The night light gets finer steps where it is dark"""
    r, g, b = np.clip(m[..., 0], 0, 1), np.clip(m[..., 1], 0, 1), np.clip(m[..., 2], 0, 1)
    q = np.stack([np.round(r * 32) / 32, np.round(g * 24) / 24, (np.round(np.sqrt(b) * 72) / 72) ** 2], -1)
    return np.round(q * 255).astype(np.uint8)


def put(im, name, **k):
    """write next to the target, then swap: a page that loads the file meanwhile never sees half of it"""
    f = f'{OUT}/{name}'
    im.save(f + '.tmp', 'WEBP', **k)
    os.replace(f + '.tmp', f)


def atlas():
    from facade_tiles import TILES
    C = np.zeros((4096, 4096, 3), np.uint8)
    Nn = np.zeros_like(C)
    Mm = np.zeros_like(C)
    for i in range(64):
        c, n, r, m = load(i)
        y, x = (i // 8) * 512, (i % 8) * 512
        C[y:y + 512, x:x + 512] = enc_c(c)
        r = np.where((m[..., 0] > 0.2) & (r < 0.2), np.where(r < 0.13, 16, 40) / 255, r)     # one value for clear glass, one for spandrels: keeps the flat normals exact in webp
        Nn[y:y + 512, x:x + 512] = enc_n(n, r)
        Mm[y:y + 512, x:x + 512] = mask8(m)
    os.makedirs(OUT, exist_ok=True)
    qc, qn = [int(os.environ.get(k, d)) for k, d in (('QC', 94), ('QN', 92))]
    put(Image.fromarray(C), 'facade_c.webp', quality=qc, method=5, use_sharp_yuv=True)
    put(Image.fromarray(Nn), 'facade_n.webp', quality=qn, method=5, use_sharp_yuv=True)
    put(Image.fromarray(Mm), 'facade_m.webp', lossless=True, quality=80, method=4)      # exact: lossy chroma would put false glass along every paint edge
    with open(f'{OUT}/facade.json', 'w') as f:
        f.write('[\n' + ',\n'.join(json.dumps({k: TILES[i][k] for k in ('i', 'name', 'style', 'kind')}) for i in range(64)) + '\n]\n')
    s = [os.path.getsize(f'{OUT}/facade_{k}.webp') / 1e6 for k in 'cnm']
    print('facade c %.2f  n %.2f  m %.2f  total %.2f MB' % (*s, sum(s)))


def seams():
    """border columns / rows of every pair of neighbours against the step between two inner columns of plain wall"""
    for a, b, st in STYLES:
        if st == 'single':
            groups = [[i] for i in range(a, b + 1)]
        else:
            groups = [list(range(a, b + 1))]
        for g in groups:
            D = {i: load(i) for i in g}
            res = []
            for ax in (1, 0):
                if ax == 0 and st == 'street':
                    continue
                w = []
                for i in g:
                    for j in g:
                        ca, cb = D[i], D[j]
                        e = [np.abs(np.take(ca[k], -1, ax) - np.take(cb[k], 0, ax)) for k in (0, 1, 2, 3)]
                        s0 = [np.abs(np.take(ca[k], -1, ax) - np.take(ca[k], -2, ax)) for k in (0, 1, 2, 3)]
                        w.append((max(float(x.mean()) for x in (e[0], e[1] * 0.3)), float(e[0].mean()), float(s0[0].mean()), i, j))
                w.sort(reverse=True)
                res.append('%s worst %d|%d %.4f (inner step %.4f), median %.4f' % ('left-right' if ax else 'up-down', w[0][3], w[0][4], w[0][1], w[0][2], np.median([q[1] for q in w])))
            print(f'{st} {g[0]}-{g[-1]}:', ' ; '.join(res))


if __name__ == '__main__':
    cmd = sys.argv[1]
    ids = [int(a) for a in sys.argv[2:] if a.isdigit()] or list(range(64))
    os.makedirs(f'{WORK}/prev', exist_ok=True)
    if cmd == 'build':
        for i in ids:
            if not os.path.exists(f'{WORK}/fac/{i:02d}.npz'):
                continue
            a = time.time()
            finish(i)
            print(i, f'{time.time() - a:.1f}s', flush=True)
    elif cmd == 'sheet':
        sheet(ids, f'{WORK}/prev/sheet.png', 1 if len(ids) <= 6 else 2, '--night' in sys.argv, 3 if len(ids) <= 6 else None)
    elif cmd == 'wall':
        for s in [a for a in sys.argv[2:] if a in LAYOUT]:
            save_png(f'{WORK}/prev/wall_{s}{"_night" if "--night" in sys.argv else ""}.png', wall(s, 2, '--night' in sys.argv))
    elif cmd == 'atlas':
        atlas()
    elif cmd == 'seams':
        seams()
