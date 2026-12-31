"""The label sheet things.webp (2048 x 2048, no alpha): names -> rectangles are packed automatically, every picture is drawn here.
Brands of things are real (order: docs/orders/brands.md; signs: tools/brands), notes, prices and jokes are ours. Fonts: see fonts.py (SIL OFL)."""
import os, sys, random
import numpy as np
from math import pi, sin, cos, radians
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SIZE = 2048
FONTS = os.environ.get('BALAGAN_THINGS_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ttf'))
PICS = {}                                                                         # name -> (w, h, draw function)
_R = None


FIX = {}                                                                          # name -> (x, y): pictures with a fixed place below the others; so new ones never move the old ones (the pack holds their coordinates)
LOGOS = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('brands', 'map/logos/png')]  # signs of real brands with alpha, see tools/brands/README.md


def logo_file(name, white):
    """tools/brands/<name>.png (white) or tools/map/logos/png/<name>.w.png (white) / <name>.png (own colours)"""
    L = [f'{LOGOS[0]}/{name}.png', f'{LOGOS[1]}/{name}.w.png'] if white else [f'{LOGOS[1]}/{name}.png', f'{LOGOS[0]}/{name}.png']
    return next((f for f in L if os.path.exists(f)), None)


def pic(name, w, h, at=None):
    def deco(f):
        PICS[name] = (w, h, f)
        if at: FIX[name] = at
        return f
    return deco


def rects():
    """shelf packing by height, deterministic"""
    global _R
    if _R is None:
        _R = {}; x = y = sh = 0
        for n in sorted((n for n in PICS if n not in FIX), key=lambda n: (-PICS[n][1], -PICS[n][0], n)):
            w, h = PICS[n][:2]
            if x + w > SIZE: x = 0; y += sh; sh = 0
            sh = max(sh, h); _R[n] = (x, y, w, h); x += w
        if y + sh > SIZE: print('label sheet is too full:', y + sh)
        for n, (fx, fy) in FIX.items():
            w, h = PICS[n][:2]; _R[n] = (fx, fy, w, h); assert fy >= y + sh and fx + w <= SIZE and fy + h <= SIZE, (n, 'collides with the shelves', y + sh)
    return _R


def uv(name, inset=1.5, u0=0., v0=0., u1=1., v1=1.):
    """(u0, v0, u1, v1) with v = 0 at the bottom of the sheet; optional sub-rectangle (fractions, v up)"""
    x, y, w, h = rects()[name]; i = inset; x0, x1, y0, y1 = x + i, x + w - i, y + h - i, y + i
    return ((x0 + (x1 - x0) * u0) / SIZE, 1 - (y0 + (y1 - y0) * v0) / SIZE, (x0 + (x1 - x0) * u1) / SIZE, 1 - (y0 + (y1 - y0) * v1) / SIZE)


def draw(path, preview=None):
    im = Image.new('RGB', (SIZE, SIZE), (200, 200, 200))
    for n, (x, y, w, h) in rects().items():
        c = Cv(w, h); PICS[n][2](c); im.paste(c.done(), (x, y))
    im.save(path, quality=88, method=6)
    if preview: im.save(preview)
    return im


def vn(w, h, fx, fy, seed=0):
    """smooth noise 0..1 with fx by fy cells over the picture"""
    r = np.random.default_rng(seed); return np.asarray(Image.fromarray(r.random((fy + 1, fx + 1)).astype(np.float32)).resize((w, h), Image.BICUBIC)).clip(0, 1)


def swatch(name, w, h):
    """surface without print (wood, brick, cardboard ..): the function returns [h, w] or [h, w, 3] in 0..1; nearly white ones are tinted by the colour of the piece"""
    def deco(f):
        def g(c): A = np.asarray(f(w, h), float); A = np.repeat(A[..., None], 3, 2) if A.ndim == 2 else A; c.raw = Image.fromarray((A.clip(0, 1) * 255).astype(np.uint8))
        PICS[name] = (w, h, g); return f
    return deco


def ramp(t, *cols):
    """t 0..1 -> colour between the given hex colours"""
    C = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols]) / 255.; x = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(x.astype(int), len(cols) - 2); f = (x - i)[..., None]; return C[i] * (1 - f) + C[i + 1] * f


def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Cv:
    """drawing surface at three times the final size; all coordinates are fractions of the label"""
    S = 3
    def __init__(s, w, h, bg='ffffff'): s.w, s.h = w, h; s.im = Image.new('RGB', (w * s.S, h * s.S), '#' + bg); s.d = ImageDraw.Draw(s.im); s.raw = None
    def done(s): return s.raw if s.raw is not None else s.im.resize((s.w, s.h), Image.LANCZOS)
    def xy(s, *p): return [(x * s.w * s.S, y * s.h * s.S) for x, y in p]
    def u(s, k): return k * s.h * s.S
    def fill(s, c): s.d.rectangle([0, 0, s.w * s.S, s.h * s.S], fill='#' + c)
    def box(s, x0, y0, x1, y1, c=None, r=0, o=None, w=0): s.d.rounded_rectangle([x0 * s.w * s.S, y0 * s.h * s.S, x1 * s.w * s.S, y1 * s.h * s.S], s.u(r), fill=None if c is None else '#' + c, outline=None if o is None else '#' + o, width=max(1, int(s.u(w))) if o else 0)
    def poly(s, pts, c): s.d.polygon(s.xy(*pts), fill='#' + c)
    def line(s, pts, c, w=.01, joint='curve'): s.d.line(s.xy(*pts), fill='#' + c, width=max(1, int(s.u(w))), joint=joint)
    def disc(s, x, y, r, c=None, o=None, w=0, ry=None):
        """radius in units of the height"""
        a, b = x * s.w * s.S, y * s.h * s.S; q = s.u(r); q2 = s.u(ry if ry is not None else r); s.d.ellipse([a - q, b - q2, a + q, b + q2], fill=None if c is None else '#' + c, outline=None if o is None else '#' + o, width=max(1, int(s.u(w))) if o else 0)
    def text(s, x, y, t, h, c='111111', f='heebo-900', a='mm', maxw=None, rot=0, stroke=0, sc='ffffff', track=0):
        """text of cap height about h (fraction of the label height), centred at x, y (a = 'l' / 'r': edge). Hebrew runs right to left"""
        S = s.S; px = s.u(h) * 1.35; font = ImageFont.truetype(f'{FONTS}/{f}.ttf', max(6, int(px))); rtl = any('\u0590' <= ch <= '\u05ff' for ch in t); k = dict(font=font, direction='rtl' if rtl else 'ltr', stroke_width=int(s.u(stroke)))
        bb = s.d.textbbox((0, 0), t, **k); w, hh = int(bb[2] - bb[0]) + 4, int(bb[3] - bb[1]) + 4; T = Image.new('L', (w, hh), 0); ImageDraw.Draw(T).text((2 - bb[0], 2 - bb[1]), t, fill=255, **k); In = None
        if stroke: In = Image.new('L', (w, hh), 0); k0 = {**k, 'stroke_width': 0}; ImageDraw.Draw(In).text((2 - bb[0], 2 - bb[1]), t, fill=255, **k0)
        mw = maxw * s.w * S if maxw else None
        if mw and w > mw: z = mw / w; T = T.resize((max(1, int(w * z)), max(1, int(hh * z))), Image.LANCZOS); In = In.resize(T.size, Image.LANCZOS) if In else None
        if rot: T = T.rotate(rot, expand=True, resample=Image.BICUBIC); In = In.rotate(rot, expand=True, resample=Image.BICUBIC) if In else None
        X, Y_ = x * s.w * S, y * s.h * S; X -= {'m': T.width / 2, 'l': 0, 'r': T.width}[a[0]]; Y_ -= T.height / 2; p = (int(X), int(Y_))
        s.im.paste(Image.new('RGB', T.size, '#' + (sc if stroke else c)), p, T)
        if In: s.im.paste(Image.new('RGB', In.size, '#' + c), p, In)
    def grad(s, a, b, horiz=False):
        a, b = (np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float) for c in (a, b)); n = s.w * s.S if horiz else s.h * s.S; t = np.linspace(0, 1, n)[:, None]; r = (a * (1 - t) + b * t); A = np.repeat(r[None], s.h * s.S, 0) if horiz else np.repeat(r[:, None], s.w * s.S, 1); s.im.paste(Image.fromarray(A.astype(np.uint8)), (0, 0))
    def noise(s, a=8, sc=1, seed=1):
        """fine paper or ink grain"""
        r = np.random.default_rng(seed); n = r.normal(0, a, (s.im.height // (sc * s.S) + 1, s.im.width // (sc * s.S) + 1)); N = np.asarray(Image.fromarray(n.astype(np.float32)).resize(s.im.size, Image.BICUBIC)); A = np.asarray(s.im).astype(float) + N[..., None]; s.im = Image.fromarray(A.clip(0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def arr(s): return np.asarray(s.im).astype(float)
    def put(s, A): s.im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def logo(s, file, x, y, w, c='ffffff', rot=0):
        """a sign of a real brand (tools/brands/<file>.png, alpha) with its middle at x, y; w = width as part of the label"""
        m = Image.open(logo_file(file, bool(c))).convert('RGBA'); W = int(w * s.w * s.S); m = m.resize((W, max(1, int(W * m.height / m.width))), Image.LANCZOS)
        if c: m = Image.merge('RGBA', [Image.new('L', m.size, int(c[i:i + 2], 16)) for i in (0, 2, 4)] + [m.getchannel('A')])
        if rot: m = m.rotate(rot, Image.BICUBIC, expand=True)
        s.im.paste(m, (int(x * s.w * s.S - m.width / 2), int(y * s.h * s.S - m.height / 2)), m)
    def sign(s, file, x, y, w, c, t, h, f):
        """the sign of a brand; as long as its file is missing the word in a font that is near to it"""
        if logo_file(file, bool(c)): s.logo(file, x, y, w, c)
        else: s.text(x, y, t, h, c or '111111', f, maxw=w)
    def star(s, x, y, r, c, n=5, k=.45, rot=-90):
        W = s.w * s.S; H = s.h * s.S; s.d.polygon([(x * W + H * (r if i % 2 == 0 else r * k) * cos(radians(rot + 180 * i / n)), y * H + H * (r if i % 2 == 0 else r * k) * sin(radians(rot + 180 * i / n))) for i in range(2 * n)], fill='#' + c)
    def bars(s, x0, y0, x1, y1, seed=3, c='111111'):
        """bar code"""
        r = random.Random(seed); x = x0; W = (x1 - x0) / 95
        while x < x1: w = W * r.choice((1, 1, 2, 3)); s.box(x, y0, min(x + w, x1), y1, c); x += w + W * r.choice((1, 1, 2, 3))


# ---------------------------------------------------------------- drinks
def wheel(c, x, y, r, col, w=.02, spokes=10, hub=.22):
    """the GALGAL emblem: an old cart wheel"""
    c.disc(x, y, r, None, col, w * 1.7); c.disc(x, y, r * .80, None, col, w * .6)
    for i in range(spokes):
        a = 2 * pi * i / spokes; k = c.h / c.w; c.line([(x + r * hub * cos(a) * k, y + r * hub * sin(a)), (x + r * .84 * cos(a) * k, y + r * .84 * sin(a))], col, w * .9)
    c.disc(x, y, r * hub, col); c.disc(x, y, r * hub * .4, 'ffffff')


@pic('beer', 600, 216)
def _(c):
    """Goldstar: red with gold, the star above the word"""
    c.fill('e9d9b0'); c.box(0, 0, 1, .09, '7d0f16'); c.box(0, .91, 1, 1, '7d0f16'); c.box(0, .105, 1, .125, 'd2a23a'); c.box(0, .875, 1, .895, 'd2a23a'); c.box(.31, 0, .69, 1, 'a0141c'); c.box(.316, .03, .684, .97, None, .03, 'e6bd58', .014)
    c.sign('goldstar', .5, .42, .31, 'ffffff', 'GOLDSTAR', .21, 'cinzel-800'); c.box(.36, .725, .64, .737, 'e6bd58'); c.text(.5, .83, 'גולדסטאר', .125, 'f1c64e', 'secular-one-400', maxw=.27)
    c.text(.155, .26, 'בירה כהה', .13, '7d0f16', 'heebo-900', maxw=.27); c.text(.155, .45, 'DARK LAGER BEER', .068, '5a2a12', 'heebo-800', maxw=.27); c.text(.155, .61, '4.9% אלכוהול · 330 מ״ל', .066, '5a2a12', 'heebo-500', maxw=.27); c.text(.155, .76, 'מאז 1950', .075, '5a2a12', 'heebo-800', maxw=.27)
    c.box(.735, .18, .945, .70, 'fffaf0', .01); c.bars(.75, .22, .93, .58, 5, '221100'); c.text(.84, .64, '7 290000 000000', .05, '221100', 'heebo-500', maxw=.17); c.text(.84, .79, 'פיקדון 30 אג׳', .06, '5a2a12', 'heebo-700', maxw=.2)


@pic('beer_neck', 300, 84)
def _(c): c.fill('a0141c'); c.box(0, 0, 1, .10, 'e6bd58'); c.box(0, .90, 1, 1, 'e6bd58'); c.star(.5, .5, .34, 'f1c64e'); [c.sign('goldstar', x, .5, .26, 'ffffff', 'GOLDSTAR', .24, 'cinzel-800') for x in (.2, .8)]


@pic('green', 600, 216)
def _(c):
    """Heineken: white oval on green, the black band, the red star"""
    c.fill('0d6b34'); c.box(0, .06, 1, .085, 'd9dfd6'); c.box(0, .915, 1, .94, 'd9dfd6')
    for x in (.25, .75):
        c.disc(x, .5, .43, 'f4f6f0', ry=.40); c.disc(x, .5, .41, None, '0d6b34', .014, ry=.37); c.box(x - .185, .385, x + .185, .615, '0b0b0b'); c.text(x, .497, 'Heineken', .175, 'ffffff', 'rokkitt-700', maxw=.34); c.star(x, .265, .085, 'e2001a'); c.text(x, .69, 'PREMIUM QUALITY', .058, '0d6b34', 'heebo-800', maxw=.2); c.text(x, .775, '5.0% · 330 ml', .052, '333333', 'heebo-500', maxw=.16)


@pic('wine', 330, 260)
def _(c):
    """Barkan"""
    c.fill('f5f0e4'); c.noise(5, 1, 2); c.box(.03, .04, .97, .96, None, 0, 'b08d3e', .008); c.box(.05, .065, .95, .935, None, 0, 'b08d3e', .003)
    for s_ in (-1, 1):
        c.line([(.5, .13), (.5 + s_ * .10, .19), (.5 + s_ * .17, .30)], 'b08d3e', .009)
        for k in (.25, .45, .65, .85): c.disc(.5 + s_ * (.02 + .16 * k), .125 + .17 * k ** 1.3 + (.035 if k < .5 else -.03), .022, 'b08d3e')
    c.sign('barkan', .5, .47, .70, '4a1020', 'BARKAN', .17, 'cinzel-800'); c.text(.5, .77, 'מרלו · קלאסיק · 2024', .06, '444033', 'heebo-500', maxw=.8); c.text(.5, .87, 'WINE OF ISRAEL   750 ml   13.5%', .042, '6a6250', 'heebo-500', maxw=.8)


@pic('arak', 420, 260)
def _(c):
    """Arak Elite"""
    c.fill('eef3f8'); c.box(0, 0, 1, .16, '12468f'); c.box(0, .84, 1, 1, '12468f'); c.box(0, .175, 1, .195, 'c9a24a'); c.box(0, .805, 1, .825, 'c9a24a'); c.text(.5, .085, 'PREMIUM ARAK', .075, 'ffffff', 'heebo-800', maxw=.8, track=2)
    c.text(.5, .37, 'ערק', .25, '12468f', 'secular-one-400', maxw=.6); c.sign('arakelite', .5, .63, .44, 'c4161c', 'עלית', .24, 'secular-one-400'); c.text(.5, .92, 'ELITE ARAK · 40% · 700 ml', .06, 'ffffff', 'heebo-700', maxw=.8)
    for x in (.13, .87):
        for i, (a, b) in enumerate(((0, 0), (-.03, .055), (.03, .055), (-.015, .11), (.015, .11), (0, .165))): c.disc(x + a, .40 + b, .038, '5d7fb4')


@pic('water', 600, 150)
def _(c):
    """Neviot"""
    c.grad('d7effa', '3b9ad6'); X = np.linspace(0, 1, 90)
    for k, col, a in ((.62, '6dbfe8', .05), (.74, '2a86c6', .06), (.86, '0c4f9a', .05)): c.poly([(0, 1)] + [(x, k + a * np.sin(x * 19 + k * 30)) for x in X] + [(1, 1)], col)
    for x in (.25, .75): c.sign('neviot', x, .37, .33, '0b3f8c', 'נביעות', .42, 'secular-one-400'); c.text(x, .885, 'מים מינרליים · 500 מ״ל', .11, 'ffffff', 'heebo-700', maxw=.34)


def cola(c, cap, k=1.):
    """Coca-Cola: red, the white script, the white ribbon under it"""
    c.fill('e10a17'); X = np.linspace(0, 1, 160); f = lambda x, d: .775 + .07 * np.sin(x * 4 * pi + 2.6 + d) + d * .055
    c.poly([(x, f(x, 0)) for x in X] + [(x, f(x, 1.15)) for x in X[::-1]], 'ffffff')
    for x0 in (.25, .75): c.logo('cocacola', x0, .37, .43 * k); c.text(x0, .60, 'קוקה־קולה', .085, 'ffffff', 'heebo-800', maxw=.3); c.text(x0, .945, cap, .062, 'ffffff', 'heebo-700', maxw=.4)


@pic('cola_can', 520, 250)
def _(c): cola(c, 'טעם מקורי · 330 מ״ל')


@pic('cola_big', 560, 170)
def _(c): cola(c, 'טעם מקורי · 1.5 ליטר', .82)


@pic('coffee', 520, 210)
def _(c):
    """Aroma: black, white and red words"""
    c.fill('17150f'); c.box(0, .88, 1, 1, 'c4161c')
    for x in (.25, .75): c.logo('aroma', x, .44, .41, None)


@pic('juice', 256, 170)
def _(c):
    """rebar"""
    c.fill('ffffff'); c.disc(.16, .20, .10, '8cc63f'); c.disc(.86, .78, .13, 'f58a1f'); c.disc(.80, .16, .07, 'e5352b'); c.disc(.18, .84, .07, 'f2c230'); c.sign('rebar', .5, .48, .72, None, 'rebar', .34, 'heebo-500')


# ---------------------------------------------------------------- guns, police
@pic('shells', 420, 90)
def _(c):
    c.fill('b83a26'); c.box(0, .62, 1, .70, 'f0c040'); c.box(0, .74, 1, .78, 'f0c040')
    for x in (.25, .625, .875): c.text(x, .32, 'קליעי סימון' if x < .5 else 'צבע', .26, 'fff4e0', 'heebo-900', maxw=.42 if x < .5 else .2)
    c.text(.25, .88, '15 יח׳ · לשימוש מורשה בלבד', .11, 'fff4e0', 'heebo-700', maxw=.44)


# ---------------------------------------------------------------- surfaces: the long side of the picture runs along the grain
@swatch('t_wood', 1024, 128)
def _(w, h):
    x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); a = vn(w, h, 5, 5, 1); r = .5 + .5 * np.sin((y * 7 + 2.2 * a + .5 * vn(w, h, 14, 9, 2)) * 2 * pi); f = vn(w, h, 26, 100, 3); p = sstep(.70, .9, vn(w, h, 90, 110, 4))
    return ramp(.18 + .38 * r ** 3 + .34 * f + .2 * p, 'fff4e2', 'f0d6ae', 'cf9f68', '9c6a3a') * (.92 + .1 * vn(w, h, 6, 3, 5))[..., None]


@swatch('t_board', 768, 160)
def _(w, h):
    x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); q = y * 8 + 1.5 * vn(w, h, 6, 4, 11); k = 0
    for cx, cy, s_ in ((.21, .34, .030), (.58, .70, .042), (.86, .25, .024)): d = np.hypot((x - cx) / s_ * .55, (y - cy) / s_ * .21); q = q + 2.6 * np.exp(-d * .9) * np.sign(y - cy); k = np.maximum(k, sstep(1.25, .75, d))
    r = .5 + .5 * np.sin(q * 2 * pi); f = vn(w, h, 30, 120, 13); A = ramp(.15 + .40 * r ** 2.5 + .30 * f, 'fbeed8', 'e8cba0', 'c4925c', '8f5f34'); A = A * (1 - .62 * k[..., None]) + np.array([.36, .20, .10]) * .62 * k[..., None]; d = sstep(.55, .9, vn(w, h, 12, 5, 14)) * .22; return A * (1 - d)[..., None]


@swatch('t_rust', 512, 96)
def _(w, h):
    n = .55 * vn(w, h, 14, 4, 21) + .30 * vn(w, h, 40, 10, 22) + .15 * vn(w, h, 120, 30, 23); m = sstep(.50, .60, n); s = ramp(.3 + .5 * vn(w, h, 90, 40, 24) + .15 * vn(w, h, 8, 60, 25), 'd2d6da', 'b4b8bc', '8c9095'); r = ramp(vn(w, h, 60, 18, 26) * .7 + .3 * vn(w, h, 160, 50, 27), '4f2a16', '8a4a24', 'b5713a'); e = np.exp(-((n - .50) / .018) ** 2) * .35; return (s * (1 - m[..., None]) + r * m[..., None]) * (1 - e)[..., None]


@swatch('t_grip', 256, 64)
def _(w, h):
    x, y = np.meshgrid(np.arange(w) / w, np.arange(h) / h); q = (x * 13 + y * .5) % 1; e = sstep(.0, .10, q) * sstep(1., .93, q); return (.34 + .20 * vn(w, h, 100, 30, 31) + .10 * vn(w, h, 9, 3, 32)) * (.45 + .55 * e) + .10 * np.exp(-((q - .12) / .05) ** 2)


@swatch('t_brick', 256, 128)
def _(w, h):
    n = .5 * vn(w, h, 8, 4, 41) + .3 * vn(w, h, 40, 20, 42) + .2 * vn(w, h, 128, 64, 43); A = ramp(n, '8f4630', 'b9684a', 'd08a66'); p = sstep(.84, .96, vn(w, h, 100, 50, 44)); s = sstep(.90, 1., vn(w, h, 120, 60, 45)); return A * (1 - .45 * p)[..., None] * (1 - s)[..., None] + np.array([.82, .66, .54]) * s[..., None]


@swatch('t_stone', 256, 192)
def _(w, h):
    n = .45 * vn(w, h, 6, 5, 51) + .30 * vn(w, h, 24, 18, 52) + .25 * vn(w, h, 110, 80, 53); A = ramp(n, 'b3ada2', 'd6d0c4', 'f4f0e6'); p = sstep(.82, .95, vn(w, h, 80, 60, 54)); v = np.exp(-((vn(w, h, 7, 6, 55) - .5) / .012) ** 2); return A * (1 - .45 * p - .22 * v)[..., None]


@swatch('t_card', 256, 256)
def _(w, h):
    y, x = np.mgrid[0:h, 0:w]; f = .5 + .5 * np.sin(x * 2 * pi / 6.4); sc = sstep(.80, .95, vn(w, h, 60, 9, 32)) + sstep(.82, .95, vn(w, h, 9, 60, 33)); return ramp(.55 * vn(w, h, 30, 30, 30) + .45 * vn(w, h, 100, 100, 31), 'c9b08a', 'e2cda8') * (1 - .035 * f - .07 * sc)[..., None]


@swatch('t_cloth', 192, 192)
def _(w, h):
    x, y = np.meshgrid(np.arange(w), np.arange(h)); a, b = np.sin(x * pi / 2), np.sin(y * pi / 2); return .86 + .07 * a * np.where((y // 4) % 2, 1, -1) + .05 * b * np.where((x // 4) % 2, 1, -1) + .10 * (vn(w, h, 6, 6, 71) - .5) + .10 * (vn(w, h, 96, 96, 72) - .5)


@swatch('t_knit', 256, 160)
def _(w, h):
    x, y = np.meshgrid(np.arange(w), np.arange(h)); px, py = 16, 12; u = (x % px) / px; q = np.abs(u - .5) * 2; s = ((y + q * 9) % py) / py; r = np.sin(np.clip(s, 0, 1) * pi) ** .7; g = 1 - .55 * np.exp(-((u - .5) / .06) ** 2) - .45 * np.exp(-(np.minimum(u, 1 - u) / .07) ** 2); return (.45 + .55 * r) * g * (.94 + .1 * vn(w, h, 100, 60, 81))


# ---------------------------------------------------------------- things to hit with
@pic('bat', 420, 200)
def _(c):
    """Louisville Slugger: bare wood with the burnt oval"""
    A = np.zeros((c.h * c.S, c.w * c.S, 3)) + np.array([216, 173, 120]); g = vn(A.shape[1], A.shape[0], 5, 70, 91); A = A * (.90 + .14 * g[..., None]); c.put(A)
    for x in (.25, .75): c.disc(x, .45, .46, None, '2b1408', .022, ry=.30); c.text(x, .39, 'Louisville Slugger', .15, '2b1408', 'lobster-400', maxw=.36); c.text(x, .60, '125', .13, '2b1408', 'rokkitt-700'); c.text(x, .86, 'POWERIZED', .07, '2b1408', 'rokkitt-700', maxw=.3)


# ---------------------------------------------------------------- police
@pic('shield', 512, 150)
def _(c): c.fill('16264f'); c.box(0, 0, 1, .06, 'e8edf2'); c.box(0, .94, 1, 1, 'e8edf2'); c.text(.5, .47, 'משטרה', .56, 'f4f7fa', 'heebo-900', maxw=.86); c.text(.5, .84, 'POLICE', .10, 'c8d2e0', 'heebo-800', track=2)


@pic('police', 256, 72)
def _(c): c.fill('1b2742'); c.text(.5, .48, 'משטרה', .60, 'f2f5f8', 'heebo-900', maxw=.92)


@pic('pepper', 300, 200)
def _(c):
    c.fill('17181b'); c.box(0, .10, 1, .30, 'd8401f'); c.box(0, .86, 1, .92, 'd8401f')
    for x in (.25, .75): c.text(x, .195, 'גז פלפל', .15, 'ffffff', 'heebo-900', maxw=.42); c.text(x, .46, 'פלפלון 60', .13, 'f4d04a', 'secular-one-400', maxw=.42); c.text(x, .62, 'טווח 3 מטר · נגד הרוח זה חוזר', .05, 'd8d8d8', 'heebo-500', maxw=.44); c.text(x, .74, 'PEPPER SPRAY  60 ml', .05, 'b8b8b8', 'heebo-700', maxw=.42)


@pic('grenade', 300, 120)
def _(c):
    c.fill('3a4038'); c.box(0, 0, 1, .16, 'e2c21f'); 
    for x in (.25, .75): c.text(x, .44, 'הלם', .26, 'f0efe6', 'heebo-900', maxw=.4); c.text(x, .74, 'אור וקול · 170 dB', .11, 'd8d8cc', 'heebo-700', maxw=.42)


@pic('smoke', 300, 150)
def _(c):
    c.fill('6b7280'); c.box(0, .0, 1, .14, 'e9e9e4'); c.box(0, .84, 1, .90, 'e9e9e4')
    for x in (.25, .75): c.text(x, .40, 'עשן', .26, 'ffffff', 'heebo-900', maxw=.4); c.text(x, .66, 'SMOKE · לבן · 60 שנ׳', .10, 'e8ebee', 'heebo-700', maxw=.42)


@pic('radio', 128, 90)
def _(c): c.fill('a9c48a'); c.text(.5, .34, 'ערוץ 4', .30, '1a2412', 'heebo-800', maxw=.9); c.text(.30, .74, '155.40', .20, '1a2412', 'heebo-700', maxw=.5); [c.box(.62 + .07 * i, .84 - .09 * i, .665 + .07 * i, .86, '1a2412') for i in range(5)]


# ---------------------------------------------------------------- sport and music
@pic('matkot', 200, 360)
def _(c):
    c.fill('f3d9a6'); c.grad('f6b04a', 'f0dcae')
    c.disc(.5, .34, .150, 'e4572e'); 
    for i in range(16): a = i * pi / 8; c.poly([(.5 + .175 * 1.8 * cos(a - .07), .34 + .175 * sin(a - .07)), (.5 + .23 * 1.8 * cos(a), .34 + .23 * sin(a)), (.5 + .175 * 1.8 * cos(a + .07), .34 + .175 * sin(a + .07))], 'e4572e')
    for k, col in enumerate(('1e7fb8', '1b5f96', '17456f')): c.poly([(x / 40, .46 + .055 * k + .016 * sin(x * .62 + k * 1.7)) for x in range(41)] + [(1, 1), (0, 1)], col)
    c.text(.5, .525, 'תל אביב', .055, 'ffffff', 'secular-one-400', maxw=.60); c.box(0, .66, 1, 1, 'e9c48b')


@pic('skate', 640, 164)
def _(c):
    """Santa Cruz: the red dot"""
    c.fill('12323c'); r = random.Random(4)
    for k, col in enumerate(('f2b134', 'ed553b', '3caea3')): c.poly([(x / 60, .42 + .17 * k + .13 * sin(x * .30 + k * .9)) for x in range(61)] + [(x / 60, .50 + .17 * k + .13 * sin(x * .30 + k * .9)) for x in range(60, -1, -1)], col)
    c.disc(.5, .5, .44, 'e2231a'); c.text(.5, .39, 'SANTA', .24, 'ffe14a', 'archivo-black-400', maxw=.2, rot=8); c.text(.5, .63, 'CRUZ', .26, 'ffe14a', 'archivo-black-400', maxw=.2, rot=8)
    A = c.arr(); m = sstep(.70, .82, vn(A.shape[1], A.shape[0], 70, 12, 14)) * sstep(.12, .3, np.abs(np.linspace(-1, 1, A.shape[1]))[None] ** 1); c.put(A * (1 - m[..., None]) + np.array([200, 150, 95]) * m[..., None])


@pic('rosette', 64, 64)
def _(c): c.fill('e0b47c'); c.disc(.5, .5, .49, '2a1a10'); c.disc(.5, .5, .44, 'e9d3a4'); c.disc(.5, .5, .41, '0c0806')


# ---------------------------------------------------------------- street
@pic('fire', 380, 190)
def _(c):
    c.fill('b81d1a')
    for x in (.25, .75):
        c.box(x - .20, .06, x + .20, .94, 'f3ede0', r=.03); c.sign('lahavot', x, .17, .30, 'b81d1a', 'להבות', .15, 'heebo-900'); c.text(x, .31, 'מטף אבקה · 6 ק״ג', .075, '1d1d1d', 'heebo-700', maxw=.34)
        for i, t in enumerate(('לשלוף נצרה', 'לכוון לבסיס האש', 'ללחוץ')): y = .46 + .14 * i; c.disc(x + .155, y, .048, 'b81d1a'); c.text(x + .155, y, str(i + 1), .06, 'ffffff', 'heebo-900'); c.text(x + .118, y, t, .060, '1d1d1d', 'heebo-700', a='rm', maxw=.27)
        c.box(x - .20, .86, x + .20, .94, 'e2b21f')


@pic('gas', 260, 110)
def _(c):
    """Pazgas"""
    c.fill('ffd400'); c.box(0, .80, 1, 1, '0b3f94')
    for x in (.25, .75): c.sign('pazgas', x, .40, .36, '0b3f94', 'פזגז', .46, 'heebo-900'); c.text(x, .905, '12 ק״ג · דליק מאוד', .11, 'ffffff', 'heebo-700', maxw=.42)


@pic('water_can', 200, 170)
def _(c): c.fill('2f74b5'); c.text(.5, .40, 'מים', .40, 'f4f8fb', 'heebo-900', maxw=.86); c.text(.5, .76, 'לשתייה, לא לריב', .12, 'dcebf7', 'heebo-700', maxw=.86)


@pic('crate', 360, 120)
def _(c): c.fill('d3101c'); c.logo('cocacola', .5, .46, .56); c.text(.5, .88, 'הארגז בפיקדון', .10, 'ffffff', 'heebo-700', maxw=.8)


@pic('fragile', 270, 180)
def _(c):
    c.raw = None; c.fill('d9b98a'); k = '8c2f22'; c.text(.40, .36, 'שביר', .36, k, 'heebo-900', maxw=.56); c.text(.40, .74, 'או שכבר נשבר', .13, k, 'heebo-700', maxw=.56)
    for x in (.78, .90): c.poly([(x, .20), (x - .05, .38), (x - .018, .38), (x - .018, .72), (x + .018, .72), (x + .018, .38), (x + .05, .38)], k)
    c.box(.72, .78, .96, .82, k)
    A = c.arr(); m = sstep(.55, .9, vn(A.shape[1], A.shape[0], 60, 40, 7)) * .5; c.put(A * (1 - m[..., None]) + np.array([217, 185, 138]) * m[..., None])


@pic('parcel', 240, 150)
def _(c):
    c.fill('f4f1ea'); c.box(0, 0, 1, .22, 'd2122e'); c.sign('israelpost', .5, .11, .52, 'ffffff', 'דואר ישראל', .14, 'heebo-900'); c.text(.94, .33, 'לכבוד:', .075, '444444', 'heebo-500', a='rm'); c.text(.94, .47, 'קומה 4, בלי מעלית', .095, '111111', 'heebo-800', a='rm', maxw=.6); c.text(.94, .61, 'קוד לבניין: נשכח', .075, '111111', 'heebo-500', a='rm', maxw=.6); c.bars(.08, .72, .92, .93, 5); c.box(.06, .28, .28, .62, None, o='111111', w=.012); c.text(.17, .45, 'TLV', .12, '111111', 'heebo-900', maxw=.2)


@pic('menu_a', 230, 360)
def _(c):
    c.fill('23282a'); c.noise(5, 2, 4); w = 'f2efe6'
    c.text(.5, .09, 'אוכל של בית', .060, 'f0c75e', 'amatic-sc-700', maxw=.8); c.line([(.15, .15), (.85, .15)], w, .004); f = 'amatic-sc-700'
    for y, a, b in ((.25, 'היום:', 'שקשוקה'), (.45, 'מחר:', 'שאריות שקשוקה'), (.65, 'מחרתיים:', 'נראה')): c.text(.5, y - .015, a, .040, '9fd0c8', f, maxw=.8); c.text(.5, y + .065, b, .062, w, f, maxw=.86)
    c.text(.5, .86, 'הקפה על חשבון מי שנשאר', .036, 'f29c8a', f, maxw=.86)


@pic('menu_b', 230, 360)
def _(c):
    c.fill('23282a'); c.noise(5, 2, 9); w = 'f2efe6'; f = 'amatic-sc-700'
    for y, t, h, k in ((.13, 'השירותים', .070, w), (.25, 'ללקוחות בלבד', .062, w), (.44, 'מפגינים?', .066, 'f0c75e'), (.57, 'נו, טוב.', .056, w), (.68, 'תיכנסו', .072, w)): c.text(.5, y, t, h, k, f, maxw=.86)
    c.line([(.28, .86), (.72, .86)], '9fd0c8', .008); c.poly([(.20, .86), (.30, .835), (.30, .885)], '9fd0c8')


@pic('stripes', 320, 64)
def _(c):
    c.fill('f1efe8')
    for i in range(-1, 8): x = i * .16; c.poly([(x, 1), (x + .08, 1), (x + .28, 0), (x + .20, 0)], 'c62a1e')


@pic('aid', 220, 150)
def _(c): c.fill('1f7a4c'); c.box(.39, .10, .61, .60, None); c.box(.455, .10, .545, .58, 'ffffff'); c.box(.36, .27, .64, .41, 'ffffff'); c.text(.5, .77, 'עזרה ראשונה', .19, 'ffffff', 'heebo-900', maxw=.88)


@pic('aed', 220, 170)
def _(c):
    c.fill('f2c318'); c.disc(.42, .30, .13, 'c4271c'); c.disc(.58, .30, .13, 'c4271c'); c.poly([(.335, .36), (.665, .36), (.5, .62)], 'c4271c'); c.poly([(.53, .20), (.44, .38), (.50, .38), (.46, .54), (.57, .33), (.505, .33)], 'ffffff'); c.text(.5, .78, 'דפיברילטור', .15, '1c1c1c', 'heebo-900', maxw=.88); c.text(.5, .925, 'AED', .08, '1c1c1c', 'heebo-800')


# ---------------------------------------------------------------- protest and press (outlets: game/data/press.js)
@pic('press', 320, 130)
def _(c): c.fill('1e2c4e'); c.text(.5, .36, 'עיתונות', .42, 'f4f6f8', 'heebo-900', maxw=.88); c.text(.5, .78, 'PRESS', .26, 'f4f6f8', 'heebo-900', track=4)


def outlet(name, he, a, b, f):
    @pic('mic_' + name, 96, 96)
    def _(c, he=he, a=a, b=b, f=f): c.fill(a); c.box(0, .80, 1, 1, b); c.text(.5, .42, he, .36, b, f, maxw=.88)
outlet('dekel', 'דקל', '0f5c4a', 'f0d9a2', 'secular-one-400'); outlet('sdera', 'השדרה', '3c1450', 'c8f04a', 'heebo-900'); outlet('mazgan', 'מזגן', 'bfe6f2', '1d3b4f', 'heebo-900'); outlet('doda', 'הדודה', 'b8285a', 'ffe9a8', 'karantina-700')


@pic('airhorn', 300, 110)
def _(c):
    c.fill('d9261f'); c.box(0, .06, 1, .16, 'f7f3e8'); c.box(0, .84, 1, .94, 'f7f3e8')
    for x in (.25, .75): c.text(x, .40, 'צופר', .30, 'f7f3e8', 'secular-one-400', maxw=.4); c.text(x, .68, 'לא ליד האוזן', .11, 'ffd84a', 'heebo-700', maxw=.42)


@pic('flare', 220, 90)
def _(c):
    c.fill('f1ede2'); c.box(0, 0, 1, .12, '22252a')
    for x in (.25, .75): c.text(x, .42, 'עשן צבעוני', .26, '22252a', 'heebo-900', maxw=.42); c.text(x, .74, '60 שניות · בחוץ בלבד', .12, '22252a', 'heebo-500', maxw=.44)


@pic('cam', 128, 40)
def _(c): c.fill('141518'); c.logo('nikon', .5, .5, .78, 'ffe100')


# ---------------------------------------------------------------- locks and tools
@pic('manul', 110, 34)
def _(c): c.fill('0d0d0f'); c.text(.5, .54, 'ABUS', .62, 'f4f4f0', 'archivo-black-400', maxw=.8)


@pic('boreg', 120, 42)
def _(c): c.fill('0a5a8c'); c.logo('bosch', .15, .5, .24); c.text(.62, .53, 'BOSCH', .56, 'ffffff', 'heebo-800', maxw=.62)


# ---------------------------------------------------------------- daily things: paper, cards, screens
def lines(c, x0, y0, x1, n, dy, col='5a5a5c', w=.006, seed=1, last=.6):
    """grey rows that read as small print"""
    r = np.random.default_rng(seed)
    for i in range(n): c.line([(x1, y0 + i * dy), (x0 + (x1 - x0) * (r.uniform(0, .10) if i < n - 1 else 1 - last), y0 + i * dy)], col, w)


@pic('paper', 200, 262)
def _(c):
    c.fill('ece8dc'); c.box(0, 0, 1, .115, 'e4002b'); c.sign('timeout', .56, .056, .62, 'ffffff', 'Time Out', .088, 'archivo-black-400'); c.text(.13, .058, 'תל אביב', .026, 'ffffff', 'heebo-800', maxw=.2); c.text(.5, .180, 'נמצאה חניה', .072, '141414', 'heebo-900', maxw=.92); c.text(.5, .258, 'בדיזנגוף', .072, '141414', 'heebo-900', maxw=.92); c.text(.5, .315, 'השכנים: "עדיין לא מאמינים"', .028, '333333', 'heebo-700', maxw=.9)
    c.box(.06, .36, .62, .62, '8fb0c4'); c.box(.06, .52, .62, .62, '6d6a63'); c.box(.16, .47, .44, .57, 'd8d4c6', .02); c.box(.20, .43, .38, .49, 'b9cbd6', .02); [lines(c, a, b, d, n, .019, seed=int(b * 90)) for a, b, d, n in ((.66, .37, .94, 13), (.06, .66, .33, 16), (.37, .66, .63, 16), (.67, .66, .94, 9))]; c.box(.67, .85, .94, .97, 'f2c230'); c.text(.805, .91, 'מבצע!', .045, 'b3241d', 'heebo-900', maxw=.24); c.noise(5)


@pic('paper_in', 200, 262)
def _(c):
    c.fill('ece8dc'); c.text(.5, .045, 'תשבץ, מזג אוויר ותלונות', .034, '141414', 'heebo-900', maxw=.9); c.line([(.05, .08), (.95, .08)], '141414', .004); [lines(c, a, .115, d, 44, .0195, seed=int(a * 50)) for a, d in ((.05, .33), (.37, .63))]; c.box(.67, .11, .95, .36, 'ffffff'); r = np.random.default_rng(3)
    for i in range(8): c.line([(.67 + i * .04, .11), (.67 + i * .04, .36)], '222222', .003); c.line([(.67, .11 + i * .0357), (.95, .11 + i * .0357)], '222222', .003)
    for i in range(13): x, y = r.integers(0, 7), r.integers(0, 7); c.box(.67 + x * .04, .11 + y * .0357, .71 + x * .04, .1457 + y * .0357, '222222')
    c.box(.67, .40, .95, .60, 'f3b52e'); c.text(.81, .47, '34°', .075, 'b3241d', 'heebo-900'); c.text(.81, .55, 'לח מאוד', .030, '3a2a10', 'heebo-700', maxw=.25); lines(c, .67, .64, .95, 17, .0195, seed=9); c.noise(5)


@pic('page', 110, 158)
def _(c): c.fill('f4efe2'); lines(c, .12, .10, .88, 26, .031, '6a665e', .007, 4); c.noise(3)


@pic('menu', 150, 210)
def _(c):
    c.fill('f5efe0'); c.box(.04, .03, .96, .97, None, .02, '7a5a34', .008); c.text(.5, .095, 'תפריט', .060, '7a2f22', 'secular-one-400')
    for i, (n, p) in enumerate((('שקשוקה', '58'), ('חומוס פול', '42'), ('סלט קצוץ דק', '46'), ('כרוב בתנור', '54'), ('שניצל בחלה', '49'), ('לימונענע', '18'), ('קפה הפוך', '15'), ('עוגת גבינה', '38'))): y = .19 + i * .088; c.text(.90, y, n, .034, '2a2520', 'heebo-700', a='rm', maxw=.62); c.text(.12, y, p, .034, '7a2f22', 'heebo-700', a='lm'); c.line([(.22, y + .012), (.34, y + .012)], 'b9a888', .004)
    c.text(.5, .93, 'שירות לא כלול. גם לא מובטח', .022, '6a5a44', 'heebo-500', maxw=.86)


@pic('receipt', 56, 130)
def _(c):
    c.fill('f7f6f2'); c.text(.5, .08, 'חשבון', .055, '222222', 'heebo-900', maxw=.8); lines(c, .12, .16, .88, 9, .055, '555555', .012, 6); c.text(.5, .72, '186 ש״ח', .060, '111111', 'heebo-900', maxw=.86); c.text(.5, .86, 'טיפ? נשמח', .040, '444444', 'heebo-500', maxw=.86)


def note(name, n, a, b):
    @pic(name, 120, 60)
    def _(c):
        c.grad(a, b, True); c.box(.03, .07, .97, .93, None, .03, 'f4f1e6', .012); [c.line([(.30 + .02 * i, .10), (.52 + .02 * i, .90)], 'f4f1e6', .004) for i in range(12)]; c.text(.80, .32, n, .34, 'f8f6ee', 'heebo-900', maxw=.28); c.text(.17, .74, n, .24, 'f8f6ee', 'heebo-900', maxw=.20); c.text(.80, .74, 'שקלים', .16, 'f8f6ee', 'heebo-700', maxw=.26)
note('note50', '50', '3d7d52', '86b58a'); note('note100', '100', 'b5651f', 'e0a35a')


@pic('envelope', 170, 112)
def _(c): c.fill('efe6d2'); c.text(.62, .50, 'לדירה 7', .13, '26356b', 'playpen-sans-hebrew-700' if os.path.exists(f'{FONTS}/playpen-sans-hebrew-700.ttf') else 'karantina-700', maxw=.5); c.text(.62, .70, 'אישי!', .11, 'a8261c', 'karantina-700', maxw=.4); c.box(.06, .10, .22, .40, 'cf5a3c'); c.box(.085, .14, .195, .36, 'f2dfb2'); c.line([(.16, .20), (.34, .30)], '3a3a3a', .012); c.line([(.15, .27), (.33, .37)], '3a3a3a', .012); c.noise(4)


@pic('letter_in', 110, 150)
def _(c):
    c.fill('fbf8ef'); [c.line([(.06, .13 + i * .085), (.94, .13 + i * .085)], 'bcd0e0', .004) for i in range(10)]
    for i, t in enumerate(('זה לא אתה.', 'זו הדירה.', 'ארבעה שותפים', 'וחתול אחד', 'זה יותר מדי.', 'השארתי מפתח', 'אצל הירקן')): c.text(.90, .105 + i * .085, t, .058, '26356b', 'karantina-700', a='rm', maxw=.8)
    c.text(.25, .86, 'נ.ב. האוזניות אצלי', .045, '26356b', 'karantina-700', a='lm', maxw=.6)


@pic('tote', 150, 150)
def _(c): c.fill('ebe3cf'); c.text(.5, .30, 'עגבניות', .15, 'b8322a', 'secular-one-400', maxw=.84); c.text(.5, .52, 'לחם', .15, '2f5a3a', 'secular-one-400', maxw=.7); c.text(.5, .74, 'ואהבה', .15, '26356b', 'secular-one-400', maxw=.8); c.noise(6)


@pic('shopbag', 130, 150)
def _(c): c.fill('f6f5f1'); c.logo('zara', .5, .46, .74, '101010')


@pic('keyboard', 200, 84)
def _(c):
    c.fill('b9bcc0')
    for j in range(5):
        for i in range(13): c.box(.012 + i * .0755, .04 + j * .19, .075 + i * .0755, .20 + j * .19, '1e2024', .02)
    c.box(.24, .80, .70, .96, '1e2024', .02)


@pic('laptop', 150, 96)
def _(c): c.fill('0f1720'); c.box(0, 0, 1, .10, '26323f'); [c.box(.05, .18 + i * .075, .05 + w, .215 + i * .075, k) for i, (w, k) in enumerate(((.42, '7fd0a0'), (.30, 'e8c36a'), (.50, 'c9d6e2'), (.22, 'e88a7a'), (.46, 'c9d6e2'), (.36, '7fb2e8'), (.28, 'c9d6e2'), (.40, '7fd0a0'), (.18, 'e8c36a')))]; c.box(.64, .18, .95, .82, '1c2a38')


@pic('phone', 70, 146)
def _(c):
    c.fill('e8e2d6'); c.box(0, 0, 1, .11, '1f6f5c'); c.text(.56, .062, 'אמא', .045, 'ffffff', 'heebo-900')
    for y, h, l, k in ((.15, .07, 0, 'ffffff'), (.24, .10, 0, 'ffffff'), (.37, .06, 1, 'd4f2c4'), (.46, .13, 0, 'ffffff'), (.62, .06, 1, 'd4f2c4'), (.71, .09, 0, 'ffffff')): c.box(.06 if not l else .34, y, .70 if not l else .94, y + h, k, .03)
    c.box(.04, .90, .84, .97, 'ffffff', .03)


@pic('remote', 40, 130)
def _(c):
    c.fill('1c1d20'); c.box(.10, .03, .32, .09, 'c02a20', .08)
    for j in range(4):
        for i in range(3): c.box(.14 + i * .27, .14 + j * .075, .32 + i * .27, .19 + j * .075, 'd8d8d4', .05)
    c.box(.22, .47, .78, .66, '3a3d43', .24); c.box(.38, .53, .62, .60, 'd8d8d4', .1); [c.box(.16 + i * .42, .70, .42 + i * .42, .80, '55585e', .1) for i in range(2)]; [c.box(.14 + i * .2, .85, .26 + i * .2, .89, k, .02) for i, k in enumerate(('c02a20', '3f9a4a', 'e0b428', '2f66b8'))]


@pic('terminal', 74, 140)
def _(c):
    c.fill('2a2d33'); c.box(.10, .06, .90, .36, 'cfe6d6'); c.text(.5, .15, '64 ש״ח', .075, '10241a', 'heebo-900', maxw=.7); c.text(.5, .28, 'הצמידו כרטיס', .045, '10241a', 'heebo-500', maxw=.72)
    for j in range(4):
        for i in range(3): c.box(.12 + i * .28, .43 + j * .10, .34 + i * .28, .505 + j * .10, ('c8322a', 'e0b428', '3f9a4a')[i] if j == 3 else 'e6e6e2', .05)


@pic('backgammon', 210, 240)
def _(c):
    c.fill('6a3d20'); c.box(.03, .025, .97, .975, 'c79a62')
    for i in range(6):
        x = .03 + i * .94 / 6; w = .94 / 6; k = ('5b2d17', 'ead2a4'); c.poly([(x, .025), (x + w, .025), (x + w / 2, .44)], k[i % 2]); c.poly([(x, .975), (x + w, .975), (x + w / 2, .56)], k[1 - i % 2])
    c.noise(5)


@pic('cake', 140, 140)
def _(c):
    c.fill('f7e7dc'); c.text(.5, .40, 'מזל טוב', .16, 'c23a5a', 'karantina-700', maxw=.66); c.text(.5, .62, 'שורדים עוד שנה', .085, '8a4a2a', 'karantina-700', maxw=.62); r = np.random.default_rng(2)
    for i in range(40): a = i * 2.4; q = .40 + .04 * r.random(); x, y = .5 + q * np.cos(a), .5 + q * np.sin(a); c.box(x - .012, y - .012, x + .012, y + .012, ('e8542f', '3f9a8a', 'f2c230', '7a4ab0')[i % 4], .012)


@pic('spraycan', 170, 90)
def _(c):
    """Montana"""
    c.fill('17181b'); c.box(0, .62, 1, 1, 'd8352a')
    for x in (.25, .75): c.text(x, .31, 'MTN 94', .32, 'f6f2e6', 'archivo-black-400', maxw=.42); c.text(x, .80, 'MONTANA COLORS', .13, 'f6f2e6', 'heebo-900', maxw=.42)


@pic('billbook', 60, 90)
def _(c): c.fill('3a1f18'); c.text(.5, .5, 'תודה', .14, 'd8b06a', 'secular-one-400', maxw=.7)


@pic('piano', 220, 22)
def _(c):
    c.fill('f3efe2')
    for i in range(1, 36): c.line([(i / 36, 0), (i / 36, 1)], '8a867a', .05)
    for i in range(36):
        if i % 7 not in (2, 6): c.box((i + .70) / 36, 0, (i + 1.30) / 36, .60, '141416')


@pic('gauge', 60, 60)
def _(c): c.fill('f3f0e6'); [c.line([(.5 + .36 * np.cos(a), .5 + .36 * np.sin(a)), (.5 + .44 * np.cos(a), .5 + .44 * np.sin(a))], '1c1d20', .03) for a in np.linspace(2.4, 7.0, 9)]; c.line([(.5, .5), (.74, .30)], 'c8322a', .05)


@pic('delivery', 150, 120)
def _(c): c.fill('00c2e8'); c.logo('wolt', .5, .5, .74)


# real brands on things, in the free strip below the shelves (order: docs/orders/brands.md); 142 x 142 each
@pic('b_wolt', 142, 142, (0, 1906))
def _(c): c.fill('00c2e8'); c.logo('wolt', .5, .47, .80)


@pic('b_10bis', 142, 142, (142, 1906))
def _(c): c.fill('ff8000'); c.logo('10bis', .5, .47, .86)

# shopping bags of the shops around: cell 200+i of a held bag (js/actors/things.js moves the print of `shopbag` there); 0 = plain paper for BRANDS.real = false
BAGS = (('', 'c9a46c'), ('hm', 'f7f6f3'), ('castro', '111214', 'ffffff'), ('fox', 'f7f6f3', '111214'), ('superpharm', 'ffffff'), ('nike', '111214', 'ffffff'), ('adidas', 'f7f6f3'), ('steimatzky', 'f7f6f3'), ('laline', 'f6efe6'), ('delta', 'f7f6f3', '2d6b3c'), ('lego', 'ffd400'), ('renuar', 'f7f6f3', '111214'))


def bag(i, name, ground, ink=None):
    def _(c):
        c.fill(ground)
        if name: c.logo(name, .5, .47, .74, ink)
        else: c.text(.5, .47, 'תודה', .15, '6b4a22', 'secular-one-400', maxw=.7)
    pic(f'bag{i}', 142, 142, (284 + 142 * i, 1906))(_)


for i, b in enumerate(BAGS): bag(i, *b)
