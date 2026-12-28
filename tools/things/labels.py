"""The label sheet things.webp (2048 x 2048, no alpha): names -> rectangles are packed automatically, every picture is drawn here.
All brands, papers and notes are invented. Fonts: see fonts.py (SIL OFL)."""
import os, sys, random
import numpy as np
from math import pi, sin, cos, radians
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

SIZE = 2048
FONTS = os.environ.get('BALAGAN_THINGS_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ttf'))
PICS = {}                                                                         # name -> (w, h, draw function)
_R = None


def pic(name, w, h):
    def deco(f): PICS[name] = (w, h, f); return f
    return deco


def rects():
    """shelf packing by height, deterministic"""
    global _R
    if _R is None:
        _R = {}; x = y = sh = 0
        for n in sorted(PICS, key=lambda n: (-PICS[n][1], -PICS[n][0], n)):
            w, h = PICS[n][:2]
            if x + w > SIZE: x = 0; y += sh; sh = 0
            sh = max(sh, h); _R[n] = (x, y, w, h); x += w
        if y + sh > SIZE: print('label sheet is too full:', y + sh)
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


class Cv:
    """drawing surface at three times the final size; all coordinates are fractions of the label"""
    S = 3
    def __init__(s, w, h, bg='ffffff'): s.w, s.h = w, h; s.im = Image.new('RGB', (w * s.S, h * s.S), '#' + bg); s.d = ImageDraw.Draw(s.im)
    def done(s): return s.im.resize((s.w, s.h), Image.LANCZOS)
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
    c.fill('efe0b8'); c.box(0, 0, 1, .09, '6b2d12'); c.box(0, .91, 1, 1, '6b2d12'); c.box(0, .105, 1, .125, 'c98a22'); c.box(0, .875, 1, .895, 'c98a22'); c.box(.33, 0, .67, 1, '7a3413'); c.box(.335, .03, .665, .97, None, .03, 'e8b84a', .012)
    wheel(c, .5, .27, .17, 'f3c65a', .018); c.text(.5, .60, 'גלגל', .27, 'fff4d6', 'secular-one-400', maxw=.29); c.box(.36, .755, .64, .765, 'e8b84a'); c.text(.5, .85, 'GALGAL · LAGER', .075, 'f3c65a', 'heebo-800', maxw=.27)
    c.text(.17, .24, 'בירה לאגר ישראלית', .085, '5b2a10', 'heebo-800', maxw=.28); c.text(.17, .40, 'מבושלת לאט, נגמרת מהר', .065, '6b3a1c', 'heebo-500', maxw=.28); c.text(.17, .53, '5.0% אלכוהול · 330 מ״ל', .065, '6b3a1c', 'heebo-500', maxw=.28); c.text(.17, .72, 'שותים? לא נוהגים!', .08, 'a02818', 'heebo-900', maxw=.27)
    c.box(.73, .22, .93, .74, 'fffaf0', .01); c.bars(.745, .26, .915, .62, 5, '221100'); c.text(.83, .68, '7 290011 482035', .05, '221100', 'heebo-500', maxw=.17); c.text(.83, .80, 'פיקדון 30 אג׳', .06, '5b2a10', 'heebo-700', maxw=.2)


@pic('beer_neck', 300, 84)
def _(c): c.fill('7a3413'); c.box(0, 0, 1, .10, 'e8b84a'); c.box(0, .90, 1, 1, 'e8b84a'); wheel(c, .5, .5, .30, 'f3c65a', .05, 8); [c.text(x, .5, 'גלגל', .30, 'fff4d6', 'secular-one-400', maxw=.2) for x in (.2, .8)]


@pic('green', 600, 216)
def _(c):
    c.fill('f4f1e4'); c.box(0, 0, 1, .16, 'd9661f'); c.box(0, .84, 1, 1, 'd9661f'); c.box(0, .18, 1, .20, '1d5a3a'); c.box(0, .80, 1, .82, '1d5a3a'); c.disc(.5, .5, .47, 'f4f1e4', '1d5a3a', .025); c.disc(.5, .5, .42, None, 'd9661f', .008)
    c.text(.5, .47, 'GALGAL', .21, '1d5a3a', 'karantina-700', maxw=.27); c.text(.5, .69, 'גלגל ירוק', .10, 'd9661f', 'secular-one-400', maxw=.2); wheel(c, .5, .22, .10, '1d5a3a', .014, 8); c.text(.17, .40, 'פילזנר קר מאוד', .10, '1d5a3a', 'heebo-900', maxw=.27); c.text(.17, .60, '4.7% · 330 מ״ל', .075, '444444', 'heebo-500', maxw=.27)
    c.bars(.76, .32, .92, .62, 9, '222222'); c.text(.84, .69, '7 290011 482042', .05, '222222', 'heebo-500', maxw=.16)


@pic('wine', 330, 260)
def _(c):
    c.fill('f3ecdc'); c.noise(5, 1, 2); c.box(.03, .04, .97, .96, None, 0, 'a88a4a', .008)
    for i, (h, k) in enumerate((('b9b48c', .0), ('8f9a68', .05), ('5f7448', .10))): c.poly([(.05, .55)] + [(x, .47 + k - .10 * np.sin(3.2 * x + 1.3 * i) - .03 * np.sin(9 * x + i)) for x in np.linspace(.05, .95, 40)] + [(.95, .55)], h)
    c.disc(.70, .22, .075, 'd98a3a'); c.text(.5, .66, 'יקב הגבעה', .125, '5a1626', 'secular-one-400', maxw=.86); c.text(.5, .80, 'מרלו · הרי יהודה · 2022', .055, '444033', 'heebo-500', maxw=.8); c.text(.5, .89, 'HILL WINERY   750 ml   13.5%', .04, '6a6250', 'heebo-500', maxw=.8)


@pic('arak', 420, 260)
def _(c):
    c.grad('1a4f9c', '0d2f66'); c.box(.02, .03, .98, .97, None, .04, 'dfe9f5', .012); c.box(.035, .055, .965, .945, None, .03, '9fc0e8', .005)
    for i in range(9): a = radians(-160 + i * 17.5); c.line([(.17, .36), (.17 + .11 * cos(a) * c.h / c.w * 1.9, .36 + .15 * sin(a) + .05 * abs(cos(a)))], 'dff0ff', .022)
    c.line([(.17, .36), (.185, .78)], 'dff0ff', .03); c.box(.09, .78, .27, .80, 'dff0ff'); c.text(.62, .33, 'ערק', .27, 'ffffff', 'secular-one-400', maxw=.6); c.text(.62, .62, 'צל תמר', .16, 'ffd96a', 'secular-one-400', maxw=.6); c.text(.62, .81, 'TSEL TAMAR · 40% · 700 ml', .05, 'cfe2f7', 'heebo-700', maxw=.62)


@pic('water', 600, 150)
def _(c):
    c.grad('bfe6f7', '2d8fce'); X = np.linspace(0, 1, 90)
    for k, col, a in ((.62, '57b1e0', .05), (.72, '2a86c6', .06), (.83, '125a9c', .05)): c.poly([(0, 1)] + [(x, k + a * np.sin(x * 19 + k * 30)) for x in X] + [(1, 1)], col)
    for x in (.25, .75): c.text(x, .40, 'עין מים', .40, '0b3f7a', 'secular-one-400', maxw=.36, stroke=.02, sc='ffffff'); c.text(x, .86, 'מים מינרליים · 500 מ״ל', .11, 'ffffff', 'heebo-700', maxw=.34)
    for x in (.5, .985, .015): c.poly([(x, .14), (x + .022, .42), (x, .54), (x - .022, .42)], 'ffffff'); c.disc(x, .43, .105, 'ffffff')


def cola(c, cap):
    c.grad('3a1140', '1b0a24'); X = np.linspace(0, 1, 120)
    for x0 in (.25, .75):
        c.disc(x0, .47, .33, 'f08a24'); c.disc(x0, .47, .28, 'f7b23c')
    c.poly([(0, 1)] + [(x, .66 - .13 * abs(np.sin(x * 4 * pi)) ** 1.2 - .02 * np.sin(x * 40)) for x in X] + [(1, 1)], '5d1d52'); c.poly([(0, 1)] + [(x, .76 - .08 * np.sin(x * 4 * pi + .9) - .012 * np.sin(x * 55)) for x in X] + [(1, 1)], '2a0d33'); c.box(0, .0, 1, .035, 'f08a24'); c.box(0, .965, 1, 1, 'f08a24')
    for x0 in (.25, .75): c.text(x0, .37, 'קולה', .24, 'ffffff', 'secular-one-400', maxw=.36, stroke=.016, sc='3a1140'); c.text(x0, .66, 'כרמל', .21, 'ffe3a8', 'secular-one-400', maxw=.36); c.text(x0, .87, cap, .07, 'f7b23c', 'heebo-700', maxw=.4)


@pic('cola_can', 520, 250)
def _(c): cola(c, 'CARMEL COLA · 330 ml')


@pic('cola_big', 560, 170)
def _(c): cola(c, 'CARMEL COLA · 1.5 ליטר')


@pic('coffee', 520, 210)
def _(c):
    c.fill('c69a64'); c.noise(7, 1, 4); [c.line([(i / 60, 0), (i / 60, 1)], 'b98c56', .008) for i in range(61)]
    for x in (.25, .75): c.disc(x, .47, .40, 'f6efe2'); c.disc(x, .47, .37, None, '3b2417', .012); c.text(x, .36, 'קפה', .20, '3b2417', 'secular-one-400'); c.text(x, .60, 'פינה', .20, 'b4532a', 'secular-one-400'); c.text(x, .77, 'CAFE PINA', .045, '3b2417', 'heebo-700')
    for x in (.0, .5, 1.): c.text(x, .5, 'חם! חם!', .10, '6b4526', 'heebo-900', rot=90)


@pic('juice', 256, 170)
def _(c):
    c.fill('fffdf4'); c.disc(.5, .45, .40, 'f58a1f'); c.disc(.5, .45, .355, 'ffd98a'); [c.poly([(.5 + .02 * cos(a) , .45 + .03 * sin(a)), (.5 + .33 * cos(a - .22) * c.h / c.w, .45 + .33 * sin(a - .22)), (.5 + .33 * cos(a + .22) * c.h / c.w, .45 + .33 * sin(a + .22))], 'f9a02c') for a in np.arange(10) * 2 * pi / 10]
    c.text(.5, .46, 'מיץ טרי', .24, '1f6b34', 'secular-one-400', maxw=.9, stroke=.025); c.text(.5, .92, 'סחוט במקום', .09, '1f6b34', 'heebo-800')


# ---------------------------------------------------------------- guns, police
@pic('shells', 420, 90)
def _(c):
    c.fill('b83a26'); c.box(0, .62, 1, .70, 'f0c040'); c.box(0, .74, 1, .78, 'f0c040')
    for x in (.25, .625, .875): c.text(x, .32, 'קליעי סימון' if x < .5 else 'צבע', .26, 'fff4e0', 'heebo-900', maxw=.42 if x < .5 else .2)
    c.text(.25, .88, '15 יח׳ · לשימוש מורשה בלבד', .11, 'fff4e0', 'heebo-700', maxw=.44)
