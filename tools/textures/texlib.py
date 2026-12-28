"""Shared helpers for the procedural textures of Balagan on Kaplan.

Everything is numpy / scipy / pillow, deterministic, and *periodic*: every noise, block layout and drawing
helper wraps around the tile borders, so a finished array can be tiled without seams.
Arrays are [row, col] with row 0 at the top; colours are linear RGB unless a name says srgb.
"""
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

TAU = 2 * np.pi


# ------------------------------------------------------------------ colour
def s2l(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def l2s(c):
    c = np.clip(np.asarray(c, np.float32), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055).astype(np.float32)


def hexl(h):
    """'#rrggbb' (sRGB, as seen on screen) -> linear RGB"""
    h = h.lstrip('#')
    return s2l(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32))


def ramp(t, stops):
    """stops: [(pos, '#hex' | linear rgb)], piecewise linear in linear space"""
    p = [s[0] for s in stops]
    c = np.array([hexl(s[1]) if isinstance(s[1], str) else s[1] for s in stops], np.float32)
    return np.stack([np.interp(t, p, c[:, k]) for k in range(3)], -1).astype(np.float32)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    a = np.asarray(a, np.float32)
    b = np.asarray(b, np.float32)
    if t.ndim == 2 and (a.ndim == 3 or b.ndim == 3 or (a.ndim == 1 and a.size == 3) or (b.ndim == 1 and b.size == 3)):
        t = t[..., None]
    return a * (1 - t) + b * t


def lum(c):
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def sat(c, k):
    g = lum(c)[..., None]
    return g + (c - g) * k


def smooth(e0, e1, x):
    t = np.clip((np.asarray(x, np.float32) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ noise
def spec(n, seed, lo=1.0, hi=None, beta=1.0, ax=1.0, ay=1.0, m=None):
    """Periodic gaussian noise, unit variance. Frequencies lo..hi in cycles per tile, amplitude ~ f^-beta.
    ax, ay stretch the features (ax=8 -> streaks 8x longer in x). n rows, m cols."""
    m = m or n
    hi = hi or max(n, m) / 2
    r = np.random.default_rng(seed)
    w = np.fft.rfft2(r.standard_normal((n, m)).astype(np.float32))
    fy = np.fft.fftfreq(n)[:, None] * n * ay
    fx = np.fft.rfftfreq(m)[None, :] * m * ax
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1
    # soft band edges avoid ringing
    band = 1 / (1 + (lo / np.maximum(f, 1e-6)) ** 6) * 1 / (1 + (f / hi) ** 6)
    a = f ** (-beta) * band
    a[0, 0] = 0
    x = np.fft.irfft2(w * a, s=(n, m)).astype(np.float32)
    return (x - x.mean()) / (x.std() + 1e-9)


def n01(x, k=0.35):
    """gaussian noise -> 0..1 soft clipped, mean 0.5"""
    return np.clip(0.5 + x * k, 0, 1)


def uni(x):
    """rank-equalise: any array -> uniform 0..1 distribution (coverage masks with an exact area)"""
    s = np.argsort(x, axis=None)
    o = np.empty(x.size, np.float32)
    o[s] = np.linspace(0, 1, x.size, dtype=np.float32)
    return o.reshape(x.shape)


def white(n, seed, m=None):
    return np.random.default_rng(seed).standard_normal((n, m or n)).astype(np.float32)


def warp(a, dx, dy, order=1):
    """sample a at (col+dx, row+dy) in pixels, periodic"""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c = [yy + dy, xx + dx]
    if a.ndim == 2:
        return ndi.map_coordinates(a, c, order=order, mode='grid-wrap').astype(np.float32)
    return np.stack([ndi.map_coordinates(a[..., k], c, order=order, mode='grid-wrap') for k in range(a.shape[2])], -1).astype(np.float32)


def blur(a, s):
    if a.ndim == 3:
        return np.stack([ndi.gaussian_filter(a[..., k], s, mode='wrap') for k in range(a.shape[2])], -1)
    return ndi.gaussian_filter(a, s, mode='wrap')


def worley(n, gx, gy, seed, jitter=1.0, m=None, warpxy=None, sx=1.0, sy=1.0):
    """Periodic Voronoi on a jittered gx x gy grid. Returns F1, F2 (in cell widths), id, dx, dy to the nearest point."""
    m = m or n
    r = np.random.default_rng(seed)
    px = (np.arange(gx)[None, :] + 0.5 + jitter * (r.random((gy, gx)) - 0.5)).astype(np.float32)
    py = (np.arange(gy)[:, None] + 0.5 + jitter * (r.random((gy, gx)) - 0.5)).astype(np.float32)
    yy, xx = np.mgrid[0:n, 0:m].astype(np.float32)
    x = (xx + 0.5) / m * gx
    y = (yy + 0.5) / n * gy
    if warpxy is not None:
        x = x + warpxy[0]
        y = y + warpxy[1]
    cx = np.floor(x).astype(np.int32)
    cy = np.floor(y).astype(np.int32)
    f1 = np.full((n, m), 1e9, np.float32)
    f2 = np.full((n, m), 1e9, np.float32)
    ident = np.zeros((n, m), np.int32)
    ddx = np.zeros((n, m), np.float32)
    ddy = np.zeros((n, m), np.float32)
    for j in (-2, -1, 0, 1, 2) if jitter > 0.7 else (-1, 0, 1):
        for i in (-2, -1, 0, 1, 2) if jitter > 0.7 else (-1, 0, 1):
            ix = cx + i
            iy = cy + j
            wx = ix % gx
            wy = iy % gy
            dx = px[wy, wx] + (ix - wx) - x
            dy = py[wy, wx] + (iy - wy) - y
            d = np.sqrt((dx * sx) ** 2 + (dy * sy) ** 2)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            f1 = np.where(near, d, f1)
            ident = np.where(near, wy * gx + wx, ident)
            ddx = np.where(near, dx, ddx)
            ddy = np.where(near, dy, ddy)
    return f1, f2, ident, ddx, ddy


def pick(ident, seed, lo=0.0, hi=1.0, count=None):
    """a random value per id"""
    count = count or int(ident.max()) + 1
    return np.random.default_rng(seed).uniform(lo, hi, count).astype(np.float32)[ident]


# ------------------------------------------------------------------ relief
def normal(h, mpp, k=1.0):
    """height in metres, mpp = metres per pixel -> tangent normal (OpenGL, +Y up)"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mpp) * k
    dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * mpp) * k
    v = np.stack([-dx, -dy, np.ones_like(h)], -1)
    return (v / np.linalg.norm(v, axis=-1, keepdims=True)).astype(np.float32)


def nadd(a, b):
    """combine two tangent normals (whiteout blend)"""
    v = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2] * b[..., 2]], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def cavity(h, mpp, radii=(0.006, 0.02), k=1.0):
    """cheap ambient occlusion from a height field: 1 = open, lower in narrow gaps"""
    o = np.ones_like(h)
    for r in radii:
        s = max(r / mpp, 0.6)
        d = np.maximum(blur(h, s) - h, 0) / (r * 0.8)
        o = o * (1 / (1 + (k * d * 1.6) ** 1.2 * 1.4))
    return o.astype(np.float32)


def horizon_ao(h, mpp, reach=0.08, dirs=12, steps=7):
    """horizon based ambient occlusion of a periodic height field (slower, much better for real relief)"""
    acc = np.zeros_like(h)
    for d in range(dirs):
        a = TAU * (d + 0.37) / dirs
        best = np.zeros_like(h)
        for s in range(1, steps + 1):
            t = reach * (s / steps) ** 1.6
            ox = np.cos(a) * t / mpp
            oy = np.sin(a) * t / mpp
            ix, iy = int(round(ox)), int(round(oy))
            if ix == 0 and iy == 0:
                continue
            dist = np.hypot(ix, iy) * mpp
            best = np.maximum(best, (np.roll(h, (-iy, -ix), (0, 1)) - h) / dist)
        acc += 1 - best / np.sqrt(1 + best * best)
    return (acc / dirs).astype(np.float32)


# ------------------------------------------------------------------ block layouts
class Blocks:
    """Partition of a periodic tile into rectangles (pavers, slabs, boards ...).
    add(x0, y0, w, h) in metres, y down. After done(): id, u, v (metres from block corner), e (distance to edge, metres)."""

    def __init__(s, n, metres, m=None, my=None):
        s.n = n
        s.m = m or n
        s.mx = metres
        s.my = my or metres
        s.r = []

    def add(s, x0, y0, w, h, tag=0):
        s.r.append((x0, y0, w, h, tag))

    def done(s, radius=0.0, gap=0.0, wob=None):
        n, m = s.n, s.m
        s.id = np.full((n, m), -1, np.int32)
        s.u = np.zeros((n, m), np.float32)
        s.v = np.zeros((n, m), np.float32)
        s.e = np.full((n, m), -1.0, np.float32)
        s.bw = np.array([q[2] for q in s.r], np.float32)
        s.bh = np.array([q[3] for q in s.r], np.float32)
        s.tag = np.array([q[4] for q in s.r])
        px, py = s.mx / m, s.my / n
        for k, (x0, y0, w, h, _) in enumerate(s.r):
            c0, c1 = int(np.ceil(x0 / px - 0.5 - 1e-6)), int(np.ceil((x0 + w) / px - 0.5 - 1e-6))
            r0, r1 = int(np.ceil(y0 / py - 0.5 - 1e-6)), int(np.ceil((y0 + h) / py - 0.5 - 1e-6))
            if c1 <= c0 or r1 <= r0:
                continue
            c = np.arange(c0, c1)
            r = np.arange(r0, r1)
            u = ((c + 0.5) * px - x0).astype(np.float32)
            v = ((r + 0.5) * py - y0).astype(np.float32)
            U, V = np.meshgrid(u, v)
            # rounded box distance (positive inside)
            qx = np.abs(U - w / 2) - (w / 2 - gap / 2 - radius)
            qy = np.abs(V - h / 2) - (h / 2 - gap / 2 - radius)
            d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - radius
            ix = np.ix_(r % n, c % m)
            s.id[ix] = k
            s.u[ix] = U
            s.v[ix] = V
            s.e[ix] = -d
        assert (s.id >= 0).all(), 'layout leaves holes'
        if wob is not None:
            s.e = s.e + wob
        s.count = len(s.r)
        return s

    def rnd(s, seed, lo=0.0, hi=1.0):
        return np.random.default_rng(seed).uniform(lo, hi, s.count).astype(np.float32)[s.id]

    def gauss(s, seed, sd=1.0):
        return (np.random.default_rng(seed).standard_normal(s.count) * sd).astype(np.float32)[s.id]

    def tilt(s, seed, slope):
        """height of slightly rocked blocks (metres) for a given slope sigma"""
        r = np.random.default_rng(seed)
        a = r.normal(0, slope, s.count).astype(np.float32)[s.id]
        b = r.normal(0, slope, s.count).astype(np.float32)[s.id]
        return (s.u - s.bw[s.id] / 2) * a + (s.v - s.bh[s.id] / 2) * b


def running_bond(b, cols, rows, shift=0.5):
    w, h = b.mx / cols, b.my / rows
    for r in range(rows):
        for c in range(cols):
            b.add((c + (r * shift) % 1.0) * w, r * h, w, h)
    return b


def random_courses(b, heights, wmin, wmax, seed, minstep=0.12):
    """courses of random-length stones; joints of neighbouring courses are kept apart"""
    r = np.random.default_rng(seed)
    y = 0
    prev = None
    first = None
    for ci, h in enumerate(heights):
        for attempt in range(400):
            k = max(1, int(round(b.mx / r.uniform(wmin, wmax))))
            w = r.uniform(wmin, wmax, k)
            w *= b.mx / w.sum()
            if w.min() < wmin * 0.75 or w.max() > wmax * 1.25:
                continue
            x = (np.cumsum(w) + r.uniform(0, b.mx)) % b.mx
            against = [q for q in (prev, first if ci == len(heights) - 1 else None) if q is not None]
            d = min([np.abs((x[:, None] - q[None] + b.mx / 2) % b.mx - b.mx / 2).min() for q in against] or [9])
            if d >= minstep or attempt == 399:
                break
        for x1, ww in zip(x, w):
            b.add(x1 - ww, y, ww, h)
        prev = x
        if first is None:
            first = x
        y += h
    return b


def herringbone(b, unit):
    """90 degree herringbone of unit x 2 unit blocks; b.mx must be a multiple of 4 units"""
    k = int(round(b.mx / unit))
    assert k % 4 == 0
    for j in range(k):
        for i in range(k):
            t = (i - j) % 4
            if t == 0:
                b.add(i * unit, j * unit, 2 * unit, unit, 0)
            elif t == 3:
                b.add(i * unit, j * unit, unit, 2 * unit, 1)
    return b


# ------------------------------------------------------------------ periodic drawing
class Canvas:
    """Antialiased periodic drawing: coordinates in metres, y down."""

    def __init__(s, n, metres, ss=2, m=None, my=None, bg=0.0):
        s.n, s.m, s.ss = n, m or n, ss
        s.mx, s.my = metres, my or metres
        s.im = Image.new('F', (s.m * ss, s.n * ss), bg)
        s.d = ImageDraw.Draw(s.im)

    def _off(s, p, pad):
        x0, x1 = p[:, 0].min() - pad, p[:, 0].max() + pad
        y0, y1 = p[:, 1].min() - pad, p[:, 1].max() + pad
        for i in range(int(np.floor(x0 / s.mx)), int(np.floor(x1 / s.mx)) + 1):
            for j in range(int(np.floor(y0 / s.my)), int(np.floor(y1 / s.my)) + 1):
                yield np.array([-i * s.mx, -j * s.my])

    def _px(s, p):
        return [(float(a), float(b)) for a, b in zip(p[:, 0] / s.mx * s.m * s.ss, p[:, 1] / s.my * s.n * s.ss)]

    def poly(s, p, v):
        p = np.asarray(p, float)
        for o in s._off(p, 0):
            s.d.polygon(s._px(p + o), fill=float(v))

    def line(s, p, w, v):
        """w: width in metres, scalar or per point (tapered)"""
        p = np.asarray(p, float)
        k = s.m * s.ss / s.mx
        ws = np.broadcast_to(np.asarray(w, float), (len(p),))
        for o in s._off(p, ws.max()):
            q = s._px(p + o)
            for i in range(len(q) - 1):
                ww = max(1, int(round((ws[i] + ws[i + 1]) / 2 * k)))
                s.d.line([q[i], q[i + 1]], fill=float(v), width=ww)
                if ww > 2:
                    r = ww / 2
                    s.d.ellipse([q[i][0] - r, q[i][1] - r, q[i][0] + r, q[i][1] + r], fill=float(v))

    def disc(s, x, y, r, v, ry=None):
        ry = ry or r
        for o in s._off(np.array([[x, y]]), max(r, ry)):
            q = s._px(np.array([[x, y]]) + o)[0]
            a, b = r / s.mx * s.m * s.ss, ry / s.my * s.n * s.ss
            s.d.ellipse([q[0] - a, q[1] - b, q[0] + a, q[1] + b], fill=float(v))

    def get(s, sm=0.0):
        a = np.asarray(s.im, np.float32)
        if s.ss > 1:
            a = a.reshape(s.n, s.ss, s.m, s.ss).mean((1, 3))
        return blur(a, sm) if sm else a.copy()


def wander(r, x, y, ang, length, step=0.02, turn=0.35, pull=0.1):
    """random-walk polyline (cracks, cables, tar lines)"""
    p = [(x, y)]
    a = ang
    k = int(length / step)
    for _ in range(k):
        a += r.normal(0, turn) - (a - ang) * pull
        x += np.cos(a) * step
        y += np.sin(a) * step
        p.append((x, y))
    return np.array(p)


def cracks(cv, r, count, length, width, v=1.0, branch=0.5, turn=0.4, ang=None, x=None, y=None):
    for i in range(count):
        a = r.uniform(0, TAU) if ang is None else ang + r.normal(0, 0.2)
        p = wander(r, r.uniform(0, cv.mx) if x is None else x, r.uniform(0, cv.my) if y is None else y, a, length * r.uniform(0.6, 1.3), 0.015, turn, 0.12)
        t = np.linspace(0, 1, len(p))
        w = width * (0.35 + 0.65 * np.sin(np.pi * np.clip(t * 0.9 + 0.05, 0, 1))) * r.uniform(0.7, 1.2)
        cv.line(p, w, v)
        for _ in range(r.poisson(branch * 2)):
            j = r.integers(len(p) // 5, max(len(p) - 2, len(p) // 5 + 1))
            q = wander(r, *p[j], a + r.choice([-1, 1]) * r.uniform(0.5, 1.2), length * r.uniform(0.15, 0.45), 0.015, turn, 0.1)
            cv.line(q, np.linspace(width * 0.6, width * 0.2, len(q)), v)


# ------------------------------------------------------------------ output
def down(a, k=2):
    if k == 1:
        return a
    h, w = a.shape[:2]
    return a.reshape(h // k, k, w // k, k, *a.shape[2:]).mean((1, 3)).astype(np.float32)


def dither8(a, seed=0):
    """float 0..1 -> uint8 (plain rounding; noise dither would only cost bytes in webp)"""
    return np.clip(np.round(a * 255), 0, 255).astype(np.uint8)


def enc_c(lin):
    return dither8(l2s(lin))


def enc_n(nrm, rough, dead=0.008):
    """normal x, y and roughness as 8 bit. Slopes below half a degree become exactly 128 and glossy roughness moves in
    steps of 4: otherwise webp flips whole blocks of flat glass by one level, which shows in mirror reflections"""
    v = nrm / np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
    r = np.clip(rough, 0, 1) * 255
    r = np.where(r < 34, np.round(r / 4) * 4, np.round(r))
    q = dither8(np.stack([v[..., 0] * 0.5 + 0.5, v[..., 1] * 0.5 + 0.5, r / 255], -1))
    q[..., :2][np.abs(v[..., :2]) < dead] = 128
    return q


def lit(alb, nrm, rough, sun=(-0.5, 0.65, 0.57), sun_col=(3.0, 2.8, 2.45), sky=(0.36, 0.44, 0.58), ground=(0.2, 0.17, 0.13), view=(0, 0, 1), expo=0.62):
    """quick preview shading; sun = direction towards the light in tangent space (x right, y up, z out)"""
    L = np.asarray(sun, np.float32)
    L = L / np.linalg.norm(L)
    V = np.asarray(view, np.float32)
    H = (L + V) / np.linalg.norm(L + V)
    nl = np.clip(nrm @ L, 0, 1)
    nh = np.clip(nrm @ H, 0, 1)
    a = np.clip(rough, 0.05, 1) ** 2
    D = a * a / (np.pi * ((nh * nh) * (a * a - 1) + 1) ** 2)
    sp = 0.04 * D * 0.25 * np.clip(1.2 - rough, 0, 1)
    up = nrm[..., 1:2] * 0.5 + 0.5
    amb = np.asarray(sky, np.float32) * up + np.asarray(ground, np.float32) * (1 - up)
    c = alb * (amb + nl[..., None] * np.asarray(sun_col, np.float32) / np.pi * 1.0) + (sp * nl)[..., None] * np.asarray(sun_col, np.float32)
    c = c * expo * 1.6
    c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14)
    return np.clip(l2s(c), 0, 1)


def save_png(path, a):
    a = np.asarray(a)
    if a.dtype != np.uint8:
        a = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(path)


HEB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def text_mask(txt, h, font=HEB):
    """coverage mask (0..1) of a text line, cap height about h pixels. Hebrew is given in logical order (raqm lays it out right-to-left)."""
    f = ImageFont.truetype(font, int(h * 1.37))
    box = f.getbbox(txt)
    im = Image.new('L', (box[2] - box[0] + 4, box[3] - box[1] + 4), 0)
    ImageDraw.Draw(im).text((2 - box[0], 2 - box[1]), txt, font=f, fill=255)
    return np.asarray(im, np.float32) / 255
