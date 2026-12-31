"""Companies on wheels: game/assets/vehicles/veh_brands.webp + veh_brands.json (order: docs/orders/brands.md).
A vehicle carries one number (livery). The shader (game/js/vehicles/visual.js) puts the cell of that number into the place of a decal of veh_decals.webp, called slot here:
cell = (number-1) // div % mod, counted along the rows from `at`. Which number means what stands in game/data/liveries.js; the order of the lists below and there is the same.
Signs: tools/brands and tools/map/logos/png, otherwise the word in the nearest free letter. python tools/vehicles/brands.py [preview.png]"""
import os, sys, math, json, random
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import decals
TTF = os.path.join(HERE, '../things/ttf'); OUT = os.path.join(HERE, '../../game/assets/vehicles'); W, H = 2048, 1680; Q = 3
F = {'heebo': 'heebo-900', 'heebo8': 'heebo-800', 'heebo7': 'heebo-700', 'secular': 'secular-one-400', 'mont': 'montserrat-800', 'monti': 'montserrat-800i', 'mont5': 'montserrat-500', 'titan': 'titan-one-400', 'archivo': 'archivo-black-400', 'rokkitt': 'rokkitt-700', 'cinzel': 'cinzel-800', 'pacifico': 'pacifico-400', 'karantina': 'karantina-700', 'anton': 'anton-400', 'playfair': 'playfair-display-900i'}
rgb = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); heb = lambda t: any('\u0590' <= k <= '\u05ff' for k in t)


def font(f, z, t='א'):
    if f.startswith('rubik'): return ImageFont.truetype(f"{decals.FONT_DIR}/rubik-{'hebrew' if heb(t) else 'latin'}-{f[5:] or 900}.ttf", z)
    return ImageFont.truetype(f'{TTF}/{F[f]}.ttf', z)


class C:
    """a cell: transparent (the paint of the vehicle shows) or on a ground"""
    def __init__(s, w, h, bg=None): s.w, s.h = w, h; s.im = Image.new('RGBA', (w * Q, h * Q), (*rgb(bg), 255) if bg else (255, 255, 255, 0)); s.d = ImageDraw.Draw(s.im)
    def box(s, x, y, w, h, c, r=0): s.d.rounded_rectangle([x * Q, y * Q, (x + w) * Q - 1, (y + h) * Q - 1], r * Q, fill=(*rgb(c), 255)); return s
    def oval(s, x, y, a, b, c, ln=0): s.d.ellipse([(x - a) * Q, (y - b) * Q, (x + a) * Q, (y + b) * Q], **({'outline': (*rgb(c), 255), 'width': max(1, int(ln * Q))} if ln else {'fill': (*rgb(c), 255)})); return s
    def poly(s, p, c): s.d.polygon([(x * Q, y * Q) for x, y in p], fill=(*rgb(c), 255)); return s
    def line(s, p, c, w): s.d.line([(x * Q, y * Q) for x, y in p], fill=(*rgb(c), 255), width=int(w * Q), joint='curve'); return s
    def grad(s, x, y, w, h, a, b):
        a, b = rgb(a), rgb(b)
        for i in range(int(h * Q)): t = i / (h * Q); s.d.line([(x * Q, y * Q + i), ((x + w) * Q - 1, y * Q + i)], fill=(*[int(p + (q - p) * t) for p, q in zip(a, b)], 255))
        return s
    def word(s, x, y, t, f, size, c, maxw=None, out=None, turn=0, skew=0, at='m'):
        kw = dict(direction='rtl', language='he') if heb(t) else {}; z = size * Q; g = font(f, max(6, int(z)), t); sw = int((out or (0,))[0] * Q); L = s.d.textlength(t, font=g, **kw) + 2 * sw
        if maxw and L > maxw * Q: g = font(f, max(6, int(z * maxw * Q / L)), t)
        l, u, r, b = s.d.textbbox((0, 0), t, font=g, anchor='mm', stroke_width=sw, **kw); pw, ph = int(r - l + abs(skew) * (b - u)) + 12, int(b - u) + 12
        for w_, col in (((sw, out[1]), (0, c)) if out else ((0, c),)):
            m = Image.new('L', (pw, ph)); ImageDraw.Draw(m).text((pw / 2 - (l + r) / 2, ph / 2 - (u + b) / 2), t, font=g, fill=255, anchor='mm', stroke_width=w_, **kw)
            if skew: m = m.transform(m.size, Image.AFFINE, (1, skew, -skew * ph / 2, 0, 1, 0), Image.BICUBIC)
            if turn: m = m.rotate(turn, expand=True, resample=Image.BICUBIC)
            X = x * Q - (m.width / 2 if at == 'm' else 6 if at == 'l' else m.width - 6); s.im.alpha_composite(tinted(m, col), (max(0, int(X)), max(0, int(y * Q - m.height / 2))))
        return s
    def mark(s, name, x, y, w, h, c=None, oval=False):
        """sign of a brand in one colour, or in its own (c = None); False when there is no file"""
        L = [f'{HERE}/../brands/{name}.png', f'{HERE}/../map/logos/png/{name}.w.png'] if c else [f'{HERE}/../map/logos/png/{name}.png']; f = next((q for q in L if os.path.exists(q)), None)
        if not f: return False
        m = Image.open(f).convert('RGBA'); k = min(w * Q / m.width, h * Q / m.height); m = m.resize((max(1, int(m.width * k)), max(1, int(m.height * k))), Image.LANCZOS)
        if c: m = tinted(m.getchannel('A'), c)
        if oval: e = Image.new('L', m.size); ImageDraw.Draw(e).ellipse([2, 2, m.width - 3, m.height - 3], fill=255); m.putalpha(ImageChops.multiply(m.getchannel('A'), e))
        s.im.alpha_composite(m, (max(0, int(x * Q - m.width / 2)), max(0, int(y * Q - m.height / 2)))); return True
    def done(s):
        a = s.im.convert('RGBa').resize((s.w, s.h), Image.LANCZOS).convert('RGBA'); base = Image.new('RGBA', a.size, (255, 255, 255, 0)); m = a.getchannel('A').point(lambda v: 255 if v > 3 else 0); base.paste(a, (0, 0), m); return base


def tinted(m, c): q = Image.new('RGBA', m.size, (*rgb(c), 255)); q.putalpha(m); return q
def egg(c, x, y, a, b, col, edge, t, f, size, ink='#ffffff', turn=0): c.oval(x, y, a + 2, b + 2, edge); c.oval(x, y, a, b, col); c.word(x, y, t, f, size, ink, maxw=a * 1.62, turn=turn)
def star(c, x, y, r, col):
    """star of life: six arms"""
    for q in (0, 1.0472, 2.0944): c.poly([(x + a * r * math.cos(q) - b * r * .30 * math.sin(q), y + a * r * math.sin(q) + b * r * .30 * math.cos(q)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col)
def swoosh(c, x0, x1, y, h, col): n = 30; f = lambda t: math.sin(t * 3.1416); c.poly([(x0 + (x1 - x0) * i / n, y + 1.5 * h * f(i / n) - h * .9 * i / n) for i in range(n + 1)] + [(x0 + (x1 - x0) * i / n, y + 1.5 * h * f(i / n) - h * .9 * i / n + h * .9 * f(i / n)) for i in range(n, -1, -1)], col)
def deer(c, x, y, r, col):
    """a leaping gazelle"""
    c.poly([(x - r * .95, y + .20 * r), (x - r * .55, y - .22 * r), (x + .10 * r, y - .28 * r), (x + .42 * r, y - .62 * r), (x + .62 * r, y - .98 * r), (x + .98 * r, y - .78 * r), (x + .80 * r, y - .66 * r), (x + .66 * r, y - .26 * r), (x + .46 * r, y + .10 * r), (x - .30 * r, y + .14 * r)], col)
    for p in ([(-.80, .02), (-1.15, .34), (-1.55, .42)], [(-.66, .08), (-.98, .52), (-1.36, .70)], [(.40, 0), (.86, .22), (1.18, .02)], [(.30, .06), (.70, .42), (1.06, .40)]): c.line([(x + a * r, y + b * r) for a, b in p], col, r * .11)
    for k in (0, .13): c.line([(x + (.62 + k) * r, y - .96 * r), (x + (.42 + k) * r, y - 1.32 * r), (x + (.52 + k) * r, y - 1.62 * r)], col, r * .07)
def wave(c, y, h, col): c.poly([(i * c.w / 24, y + math.sin(i / 24 * 6.283) * h * .5) for i in range(25)] + [(i * c.w / 24, y + math.sin(i / 24 * 6.283) * h * .5 + h * (.25 + .75 * math.sin(i / 24 * 3.1416))) for i in range(24, -1, -1)], col)
def hills(c, y, a='#6ab943', b='#3f9a3a'): c.oval(c.w * .22, y + c.h * .55, c.w * .42, c.h * .55, a); c.oval(c.w * .80, y + c.h * .60, c.w * .46, c.h * .60, b)
def house(c, x, y, r): c.box(x - r * .6, y - r * .3, r * 1.2, r * .8, '#ffffff'); c.poly([(x - r * .82, y - r * .26), (x - r * .5, y - r * .85), (x + r * .5, y - r * .85), (x + r * .82, y - r * .26)], '#d23a24'); [c.box(x + q * r, y - r * .1, r * .22, r * .26, '#5b8fb8') for q in (-.42, .20)]; [c.oval(x + q * r, y - r * .02, r * .30, r * .46, '#2f7a34') for q in (-1.05, 1.1)]
def tnuva(c, x, y, a): c.oval(x, y, a + 2, a * .60 + 2, '#ffffff'); c.oval(x, y, a, a * .60, '#1667b1'); c.d.chord([(x - a) * Q, (y - a * .6) * Q, (x + a) * Q, (y + a * .6) * Q], 28, 152, fill=(*rgb('#3aa545'), 255)); c.word(x, y - a * .05, 'תנובה', 'rubik', a * .74, '#ffffff', maxw=a * 1.6)
def bolt(c, x, y, r, col): c.poly([(x + .15 * r, y - r), (x - .55 * r, y + .12 * r), (x - .05 * r, y + .12 * r), (x - .20 * r, y + r), (x + .55 * r, y - .18 * r), (x + .05 * r, y - .18 * r)], col)
def cart(c, x, y, r, col): c.line([(x - r, y - r * .6), (x - r * .6, y - r * .6), (x - r * .25, y + r * .35), (x + r * .75, y + r * .35)], col, r * .16); c.poly([(x - r * .52, y - r * .38), (x + r, y - r * .38), (x + r * .72, y + r * .18), (x - r * .32, y + r * .18)], col); [c.oval(x + q * r, y + r * .68, r * .15, r * .15, col) for q in (-.12, .6)]


def van(w, h):
    L = []
    def add(f): c = C(w, h); f(c); L.append(c)
    X = w / 2
    add(lambda c: (deer(c, 58, 74, 34, '#d2122e'), c.word(214, 60, 'דואר ישראל', 'heebo', 50, '#d2122e', maxw=226), c.word(214, 98, 'חבילות עד הבית', 'heebo7', 20, '#3a3d42')))
    add(lambda c: (c.mark('dhl', X, 60, 300, 70, '#d40511'), c.word(X, 108, 'EXPRESS', 'monti', 19, '#d40511')))
    add(lambda c: (c.mark('ups', 66, 68, 90, 108, '#ffb500'), c.word(214, 62, 'משלוחים', 'heebo', 34, '#ffb500'), c.word(214, 94, 'לכל העולם', 'heebo7', 21, '#ffffff')))
    add(lambda c: (c.word(106, 62, 'Fed', 'mont', 72, '#4d148c'), c.word(226, 62, 'Ex', 'mont', 72, '#ff6200'), c.word(X, 110, 'Express', 'mont5', 20, '#5a5d62')))
    add(lambda c: (c.word(X, 56, 'שופרסל', 'rubik', 66, '#e1141e', maxw=300), c.box(70, 92, 200, 26, '#2f9a44', 13), c.word(X, 105, 'משלוח עד הדלת', 'heebo8', 17, '#ffffff')))
    add(lambda c: (c.mark('tnuva', 92, 66, 124, 116), c.word(232, 56, 'חלב טרי', 'heebo', 36, '#17479e'), c.word(232, 92, 'כל בוקר', 'heebo7', 24, '#3a9a45')))
    add(lambda c: (c.mark('bezeq', X, 56, 250, 96), c.word(X, 118, 'טכנאי בדרך אליכם', 'heebo7', 19, '#5a5d62')))
    add(lambda c: (c.box(62, 14, 216, 84, '#e2001a', 14), c.word(X, 56, 'HOT', 'mont', 74, '#ffffff'), c.word(X, 116, 'טלוויזיה · אינטרנט', 'heebo7', 19, '#5a5d62')))
    add(lambda c: (c.mark('partner', X, 58, 270, 62, '#00a58c') or c.word(X, 58, 'Partner', 'mont', 60, '#00a58c'), c.word(X, 112, 'סיבים · טלוויזיה', 'heebo7', 20, '#5a5d62')))
    add(lambda c: c.mark('iec', X, h / 2, 230, 124))
    add(lambda c: (c.box(0, 30, w, 76, '#ffd200'), c.word(X, 68, "צ'יטה", 'secular', 70, '#161616', skew=.18), [c.oval(x, y, 5, 4, '#161616') for x, y in ((24, 48), (40, 62), (22, 78), (44, 90), (300, 46), (316, 64), (298, 84), (320, 94))], c.word(X, 122, 'שליחויות', 'heebo7', 20, '#161616')))
    add(lambda c: (c.word(X, 46, 'עיריית', 'heebo8', 34, '#17386e'), c.word(X, 84, 'תל-אביב-יפו', 'heebo', 46, '#17386e', maxw=300), c.box(110, 108, 120, 24, '#17386e', 12), c.word(X, 120, 'מוקד 106', 'heebo8', 16, '#ffffff')))
    add(lambda c: (egg(c, X, 62, 122, 48, '#1b4fa0', '#f4c81c', "אנג'ל", 'secular', 62, turn=4), c.word(X, 124, 'לחם טרי', 'heebo8', 20, '#1b4fa0')))
    add(lambda c: (egg(c, X, 62, 126, 48, '#d2141e', '#17386e', 'ברמן', 'secular', 62), c.word(X, 124, 'מאפייה מאז 1875', 'heebo7', 18, '#17386e')))
    add(lambda c: (c.word(X, 56, 'שטראוס', 'rubik', 62, '#17479e', maxw=290), swoosh(c, 40, 300, 92, 10, '#e2141e')))
    add(lambda c: (c.mark('sano', X, 52, 280, 74), c.word(X, 108, 'ניקיון לכל הבית', 'heebo7', 21, '#5a5d62')))
    add(lambda c: (c.mark('tadiran', X, 56, 300, 70), c.word(X, 110, 'מיזוג אוויר', 'heebo8', 24, '#3a3d42')))
    add(lambda c: (c.box(60, 16, 220, 80, '#111111', 8), c.word(X, 56, 'KSP', 'monti', 66, '#ffd200'), c.word(X, 116, 'מחשבים · סלולר', 'heebo8', 21, '#ffffff', out=(2, '#111111'))))
    add(lambda c: (c.mark('hfd', X-18, 54, 196, 62) or c.word(X-18, 54, 'HFD', 'monti', 62, '#1b4f9c'), c.word(X, 114, 'שליחויות עד הבית', 'heebo8', 21, '#e4002b')))
    add(lambda c: (c.box(18, 6, 304, 96, '#d2141e', 12), c.mark('ramilevy', X, 54, 270, 80), c.word(X, 119, 'הזמנות עד הבית', 'heebo8', 20, '#d2141e')))
    add(lambda c: (c.box(18, 6, 304, 96, '#8a1d22', 12), c.mark('tivtaam', X, 54, 260, 78, '#ffffff'), c.word(X, 118, 'משלוחים בכל העיר', 'heebo8', 19, '#3a3d42')))
    add(lambda c: (c.mark('tami4', X, 56, 260, 86), c.word(X, 118, 'טכנאי בדרך אליכם', 'heebo8', 19, '#4a4a4c')))
    add(lambda c: (c.poly([(58, 24), (74, 56), (76, 72), (66, 86), (50, 86), (40, 72), (42, 56)], '#1c86c8'), c.oval(58, 72, 18, 16, '#1c86c8'), c.word(206, 52, 'מי אביבים', 'heebo', 44, '#12508a', maxw=236), c.word(206, 92, 'המים של תל-אביב-יפו', 'heebo7', 19, '#1c86c8', maxw=236)))
    add(lambda c: (c.mark('yes', X, 54, 200, 84) or c.word(X, 54, 'yes', 'mont', 80, '#2b2f8f'), c.word(X, 116, 'התקנות ושירות', 'heebo8', 20, '#3a3d42')))
    return L


def truck(w, h):
    L = []
    def add(bg, f): c = C(w, h, bg); f(c); L.append(c)
    X = w / 2; R = random.Random(5)
    add('#e4101c', lambda c: (wave(c, 146, 26, '#ffffff'), c.mark('cocacola', X, 72, 400, 112, '#ffffff')))
    add('#a9dcf5', lambda c: (c.grad(0, 0, w, 120, '#7cc6ee', '#e2f4fc'), hills(c, 108), house(c, 418, 126, 34), c.oval(150, 82, 108, 74, '#ffffff'), c.mark('tnuva', 150, 82, 150, 122), c.word(350, 48, 'חלב טרי', 'heebo', 38, '#17479e')))
    add('#ffffff', lambda c: (c.box(0, 132, w, 48, '#e1141e'), c.word(210, 70, 'שופרסל', 'rubik', 92, '#e1141e', maxw=370), cart(c, 446, 70, 42, '#e1141e'), c.word(X, 156, 'טרי לשכונה', 'heebo8', 26, '#ffffff')))
    add('#ffc81e', lambda c: (c.poly([(0, 140), (w, 122), (w, 180), (0, 180)], '#d8121c'), c.mark('osem', X, 72, 330, 132, oval=True), c.word(X, 160, 'פסטה · מרקים · חטיפים', 'heebo8', 21, '#ffffff')))
    add('#ffffff', lambda c: (c.poly([(0, 150), (180, 120), (w, 128), (w, 180), (0, 180)], '#17479e'), c.word(X, 68, 'שטראוס', 'rubik', 92, '#17479e', maxw=420), swoosh(c, 74, 442, 112, 13, '#e2141e')))
    add('#8a1018', lambda c: (c.oval(X, 88, 178, 78, '#d9ac4c'), c.oval(X, 88, 173, 73, '#a5141e'), c.word(X, 78, 'GOLDSTAR', 'cinzel', 58, '#ffffff', maxw=310), c.word(X, 128, 'גולדסטאר', 'secular', 28, '#ffe0a0'), c.word(48, 90, '★', 'heebo', 40, '#d9ac4c'), c.word(464, 90, '★', 'heebo', 40, '#d9ac4c')))
    add('#1d6fc0', lambda c: (c.grad(0, 0, w, h, '#58b4ea', '#0b4a9a'), wave(c, 126, 30, '#bfe6fa'), c.word(X, 74, 'נביעות', 'secular', 104, '#ffffff', maxw=400), [c.oval(R.uniform(10, w - 10), R.uniform(8, h - 8), k, k, '#d6f0fc', 1.4) for k in [R.uniform(3, 8) for _ in range(18)]]))
    add('#ffffff', lambda c: (c.box(0, 146, w, 34, '#d2122e'), deer(c, 90, 96, 52, '#d2122e'), c.word(324, 74, 'דואר ישראל', 'heebo', 76, '#d2122e', maxw=330)))
    add('#2f7d46', lambda c: (c.word(X, 62, 'עיריית תל-אביב-יפו', 'heebo', 50, '#ffffff', maxw=460), c.word(X, 118, 'תברואה · מוקד 106', 'heebo7', 32, '#e6f2d0', maxw=400)))
    add(None, lambda c: ([(c.box(X + k * 162 - 75, 52, 150, 94, '#a9afb4'), [c.box(X + k * 162 - 75, 52 + i * 8, 150, 2, '#7d8388') for i in range(12)]) for k in (-1, 0, 1)], c.box(0, 154, w, 15, '#f2d21a'), c.box(0, 169, w, 5, '#f4f4f2'), c.word(X, 27, 'כבאות והצלה לישראל', 'heebo', 37, '#ffffff', maxw=330), c.word(50, 27, '102', 'rubik', 38, '#f2d21a'), c.word(w - 50, 27, '102', 'rubik', 38, '#f2d21a')))
    add('#d2141e', lambda c: (c.mark('ramilevy', X, 78, 420, 132), c.box(0, 162, w, 18, '#ffd21f')))
    add('#0a6b34', lambda c: (c.word(X, 108, 'Heineken', 'rokkitt', 104, '#ffffff', maxw=440), c.poly([(X + (30 if i % 2 == 0 else 12) * math.sin(i * .6283), 36 - (30 if i % 2 == 0 else 12) * math.cos(i * .6283)) for i in range(10)], '#e2231a')))
    return L


def bus(w, h):
    """sign of the company above the windows"""
    L = []
    def add(f): c = C(w, h); f(c); L.append(c)
    add(lambda c: (c.mark('dan', 60, 20, 60, 38), c.word(158, 20, 'דן', 'rubik', 38, '#0b4ea2')))
    add(lambda c: (c.mark('egged.s', 60, 20, 60, 36) or c.mark('egged', 60, 20, 60, 36), c.word(158, 20, 'אגד', 'rubik', 36, '#0f8a4a')))
    add(lambda c: (c.mark('superbus.s', 44, 20, 44, 36) or c.mark('superbus', 44, 20, 44, 36), c.word(150, 21, 'superbus', 'mont', 30, '#157f8c', maxw=150)))
    add(lambda c: (c.mark('kavim.s', 44, 20, 44, 36) or c.mark('kavim', 44, 20, 44, 36), c.word(146, 20, 'קווים', 'rubik', 36, '#12439b')))
    add(lambda c: (c.mark('metropoline.s', 44, 20, 60, 34) or c.mark('metropoline', 44, 20, 60, 34), c.word(156, 20, 'מטרופולין', 'rubik', 30, '#e8761c', maxw=150)))
    return L


LINES = [('4', 'מסוף רידינג'), ('5', 'תחנה מרכזית'), ('18', 'בת ים'), ('25', 'אוניברסיטה'), ('26', 'אוניברסיטה'), ('61', 'רמת גן'), ('63', 'רמת גן'), ('66', 'פתח תקווה'), ('72', 'בת ים'), ('82', 'פתח תקווה'), ('19', 'תל אביב'), ('38', 'תל אביב'), ('55', 'קריית אונו'), ('501', 'רעננה'), ('480', 'ירושלים'), ('705', 'נעים בסופ״ש'), ('707', 'נעים בסופ״ש')]
# names of the cells of every slot, in the order in which they are drawn below; game/data/liveries.js uses them
NAMES = {k: v.split() for k, v in dict(van='post dhl ups fedex shufersal tnuva bezeq hot partner iec cheetah city angel berman strauss sano tadiran ksp hfd ramilevy tivtaam tami4 meiavivim yes', truck='cola tnuva shufersal osem strauss goldstar neviot post city fire ramilevy heineken', bus_logo='dan egged superbus kavim metropoline',
    ad='wolt superpharm castro ikea zero samsung lotto yellow', zuz_box='wolt 10bis mishloha haat dominos pizzahut mcdonalds japanika hatzala mda kfc bbb', zuz_he='lime bird dott', bike='metrofun lime plain', car='gett yango autotel school inspector shagrir remax anglosaxon sixt fire', sherut='4 5 16 L 51 66').items()}
def led(t, num, w, h, p=2):
    """amber dots: the text is drawn small, every pixel of it becomes a dot"""
    k = 6; a, b = w // p, h // p; im = Image.new('L', (a * k, b * k)); d = ImageDraw.Draw(im); X = a * k - k * 2
    if num: g = font('rubik700', int(b * k * .92), num); d.text((X, b * k / 2), num, font=g, fill=255, anchor='rm'); X -= d.textlength(num, font=g) + k * 5
    if t:
        z = int(b * k * .80); g = font('rubik500', z, t)
        while d.textlength(t, font=g, direction='rtl') > X - k * 2 and z > 10: z -= 2; g = font('rubik500', z, t)
        d.text(((X + k) / 2, b * k / 2), t, font=g, fill=255, anchor='mm', direction='rtl')
    m = im.resize((a, b), Image.BOX); o = Image.new('RGBA', (w, h), (8, 8, 9, 255)); P = o.load(); q = m.load()
    for y in range(h):
        for x in range(w): v = q[min(a - 1, x // p), min(b - 1, y // p)] / 255.; v = min(1, v * 1.35) * (1 if x % p < p - .5 and y % p < p - .5 else 1); e = .62 if (x % p == p - 1 or y % p == p - 1) else 1; P[x, y] = (int(8 + 247 * v * e), int(8 + 150 * v * e), int(9 + 22 * v * e), 255)
    return o


def advert(w, h):
    """panels on the side and on the back of the buses"""
    L = []
    def add(bg, f): c = C(w, h, bg); f(c); L.append(c)
    X = w / 2
    add('#00c2e8', lambda c: (c.mark('wolt', 78, 31, 116, 46, '#ffffff'), c.word(222, 24, 'רעבים?', 'heebo', 28, '#ffffff'), c.word(222, 47, 'זה כבר בדרך', 'heebo7', 16, '#ffffff')))
    add('#ffffff', lambda c: (c.mark('superpharm', 88, 31, 150, 44), c.word(236, 31, '1+1 על כל המותג', 'heebo', 20, '#d2141e', maxw=116)))
    add('#111111', lambda c: (c.mark('castro', 100, 31, 170, 36, '#ffffff'), c.word(242, 31, 'חורף 26/27', 'heebo7', 22, '#ffffff', maxw=100)))
    add('#ffdb00', lambda c: (c.mark('ikea', 66, 31, 120, 50), c.word(212, 31, 'הבית מתחיל כאן', 'heebo', 24, '#0058a3', maxw=166)))
    add('#111112', lambda c: (c.mark('cocacola', 90, 31, 150, 48, '#e8202a'), c.word(236, 31, 'ZERO', 'mont', 30, '#ffffff')))
    add('#ffffff', lambda c: (c.mark('samsung', 90, 31, 150, 30), c.word(236, 31, 'Galaxy S26', 'mont', 21, '#1428a0', maxw=118)))
    add('#17479e', lambda c: (c.oval(44, 31, 24, 24, '#ffffff'), c.word(44, 31, 'פיס', 'rubik', 24, '#17479e'), c.word(196, 24, 'הלוטו הגדול', 'heebo', 26, '#ffd21f'), c.word(196, 47, 'הערב', 'heebo7', 16, '#ffffff')))
    add('#ffffff', lambda c: (c.box(0, 0, 150, h, '#ffd400'), c.word(76, 31, 'yellow', 'mont', 28, '#111111', maxw=130), c.word(228, 31, 'קפה ומאפה', 'heebo', 24, '#111111', maxw=140)))
    return L


def crate(w, h):
    L = []
    def add(bg, f): c = C(w, h, bg); f(c); L.append(c)
    X, Y = w / 2, h / 2
    add('#00c2e8', lambda c: c.mark('wolt', X, Y, 138, 62, '#ffffff'))
    add('#ff7a00', lambda c: c.mark('10bis', X, Y, 134, 66, '#ffffff'))
    add('#e6222e', lambda c: (c.word(X, Y - 8, 'משלוחה', 'rubik', 42, '#ffffff', maxw=140), c.word(X, Y + 28, 'mishloha', 'mont5', 15, '#ffffff')))
    add('#f0322d', lambda c: (c.word(X, Y - 4, 'HAAT', 'titan', 48, '#ffffff', maxw=140), c.word(X, Y + 32, 'האאט', 'rubik', 16, '#ffd9a0')))
    add('#ffffff', lambda c: c.mark('dominos', X, Y, 144, 60) or c.word(X, Y, "Domino's", 'mont', 28, '#0b648f'))
    add('#ffffff', lambda c: (c.box(0, 0, w, h, '#1c1c1e'), c.mark('pizzahut', X, Y, 144, 62)))
    add('#c8102e', lambda c: c.mark('mcdonalds.s', X, Y, 100, 78))
    add('#161616', lambda c: (c.word(X, Y - 8, 'ג׳פניקה', 'rubik', 40, '#ffffff', maxw=140), c.oval(X, Y + 30, 7, 7, '#e2141e')))
    add('#f26a1b', lambda c: (star(c, X, Y - 16, 30, '#ffffff'), c.word(X, Y + 32, 'איחוד הצלה', 'heebo', 24, '#ffffff', maxw=140)))
    add('#ffffff', lambda c: (star(c, X, Y - 14, 30, '#d2141e'), c.word(X, Y + 34, 'מד״א  101', 'heebo', 24, '#d2141e', maxw=140)))
    add('#e4002b', lambda c: c.word(X, Y, 'KFC', 'monti', 58, '#ffffff', maxw=136))
    add('#17191c', lambda c: c.mark('bbb', X, Y, 136, 76, '#ffffff') or c.word(X, Y, 'BBB', 'mont', 50, '#ffffff'))
    return L


def scoot(w, h):
    L = []
    def add(bg, f): c = C(w, h, bg); f(c); L.append(c)
    X, Y = w / 2, h / 2
    add('#00dd00', lambda c: (c.word(X + 22, Y, 'Lime', 'mont', 46, '#0a1a0a'), c.oval(48, Y, 20, 20, '#0a1a0a'), c.oval(48, Y, 16.5, 16.5, '#d8ffb0'), [c.line([(48, Y), (48 + 15 * math.cos(q), Y + 15 * math.sin(q))], '#0a1a0a', 2.4) for q in [k * math.pi / 3 + .2 for k in range(6)]]))
    add(None, lambda c: c.word(X, Y, 'BIRD', 'mont', 50, '#f4f6f7'))
    add('#0a5cff', lambda c: (c.word(X - 8, Y - 2, 'dott', 'mont', 50, '#ffffff'), c.oval(X + 74, Y + 13, 6, 6, '#ffd21f')))
    return L


def cycle(w, h):
    L = []
    def add(bg, f): c = C(w, h, bg); f(c); L.append(c)
    X, Y = w / 2, h / 2
    add(None, lambda c: c.word(X, Y, 'metrofun', 'mont', 30, '#ffffff', maxw=170))
    add('#00dd00', lambda c: c.word(X, Y, 'Lime', 'mont', 42, '#0a1a0a')); add(None, lambda c: None)
    return L


def door(w, h):
    """stickers on the doors of cars"""
    L = []
    def add(f, bg=None): c = C(w, h, bg); f(c); L.append(c)
    X, Y = w / 2, h / 2
    add(lambda c: (c.box(6, 4, w - 12, h - 8, '#ffc400', 12), c.word(X, 32, 'Gett', 'mont', 44, '#111111'), c.word(X, 62, 'הזמינו באפליקציה', 'heebo7', 14, '#111111')))
    add(lambda c: (c.box(6, 4, w - 12, h - 8, '#ffffff', 12), c.box(9, 7, w - 18, h - 14, '#ff1a1a', 10), c.word(X, 31, 'Yango', 'mont', 41, '#ffffff'), c.word(X, 62, 'הזמינו באפליקציה', 'heebo7', 14, '#ffffff')))
    add(lambda c: (c.word(X, 29, 'AutoTel', 'monti', 46, '#f27a1a', maxw=224), c.box(20, 55, w - 40, 21, '#3a3d42', 10), c.word(X, 65.5, 'רכב שיתופי · תל-אביב-יפו', 'heebo7', 14, '#ffffff', maxw=190)))
    add(lambda c: (c.word(X, 26, 'לימוד נהיגה', 'heebo', 38, '#d2141e', maxw=226), c.word(X, 62, 'סבלנות, גם אתם למדתם', 'heebo7', 18, '#22252a', maxw=210)))
    add(lambda c: (c.box(0, 12, w, 56, '#17386e'), c.word(X, 31, 'פיקוח עירוני', 'heebo', 30, '#ffffff', maxw=224), c.word(X, 56, 'עיריית תל-אביב-יפו', 'heebo7', 15, '#ffffff', maxw=200)))
    add(lambda c: (c.box(0, 2, w, 76, '#ffffff', 8), c.word(X, 30, 'שגריר', 'rubik', 44, '#e8641c'), c.word(X, 63, 'גרר ושירותי דרך', 'heebo7', 19, '#22252a')))
    add(lambda c: (c.box(4, 6, w - 8, 68, '#ffffff', 8), c.word(X, 33, 'RE/MAX', 'monti', 44, '#d2141e', maxw=214), c.box(16, 57, w - 32, 6, '#1d4fa3'), c.box(16, 64, w - 32, 4, '#d2141e')))
    add(lambda c: (c.word(X, 28, 'אנגלו סכסון', 'heebo', 36, '#0b2f6b', maxw=224), c.word(X, 60, 'נדל״ן · תל אביב', 'heebo7', 19, '#0b2f6b')))
    add(lambda c: (c.box(6, 8, w - 12, 64, '#ff5f00', 8), c.word(X - 44, 40, 'שלמה', 'heebo', 36, '#ffffff', maxw=100), c.word(X + 56, 40, 'SIXT', 'monti', 36, '#111111', maxw=96)))
    add(lambda c: (c.word(X, 27, 'כבאות והצלה', 'heebo', 37, '#ffffff', maxw=224), c.word(X, 61, 'לישראל · 102', 'heebo8', 22, '#f2d21a')))
    return L


def roof(w, h):
    """number of the shared taxi on its roof; the fourth is the L of a learner"""
    L = []
    for n in ('4', '5', '16', None, '51', '66'):
        c = C(w, h, '#fbfaf2')
        if n: c.word(w * .35, h / 2, 'מונית שירות', 'heebo8', 11, '#17191c', maxw=w * .60); c.box(w * .70, 2, w * .28, h - 4, '#f6c21a', 3); c.word(w * .84, h / 2, n, 'rubik', 21, '#17191c', maxw=w * .25)
        else: c.word(w / 2, h / 2 + 2, 'ל', 'heebo', 26, '#d2141e')
        L.append(c)
    return L


# slot -> (cells, size of a cell, columns, y in the sheet, div, mod)
BUSES, LN, AD = 5, len(LINES), 8
def main(preview=None):
    im = Image.new('RGBA', (W, H), (255, 255, 255, 0)); slots = []; P = lambda q: q.done() if isinstance(q, C) else q
    def put(slot, L, w, h, cols, x, y, div=1, mod=0):
        for i, q in enumerate(L): im.paste(P(q), (x + i % cols * w, y + i // cols * h))
        assert slot not in NAMES or len(L) == len(NAMES[slot]), slot; slots.append({'slot': slot, 'from': list(decals.R[slot]), 'at': [x, y, w, h], 'cols': cols, 'n': len(L), 'div': div, 'mod': mod}); assert x + cols * w <= W and y + -(-len(L) // cols) * h <= H, slot
    put('truck', truck(512, 180), 512, 180, 4, 0, 0); put('van', van(340, 136), 340, 136, 6, 0, 540)                       # 3 rows: 0..540; 4 rows: 540..1084
    y = 1084; put('bus_logo', bus(240, 40), 240, 40, 5, 0, y, 1, BUSES); put('ad', advert(300, 60), 300, 60, 4, 0, y + 40, BUSES * LN, AD)               # 1084..1244
    put('zuz_he', scoot(240, 60), 240, 60, 3, 1210, y); slots.append({**slots[-1], 'slot': 'zuz_en', 'from': list(decals.R['zuz_en'])}); put('bike', cycle(180, 60), 180, 60, 3, 1210, y + 64); put('bike2', cycle(180, 60), 180, 60, 3, 1210, y + 64)
    y = 1244; put('bus_front', [led(t, n, 256, 36) for n, t in LINES], 256, 36, 8, 0, y, BUSES, LN); put('bus_side', [led(t, n, 146, 26) for n, t in LINES], 146, 26, 9, 256, y + 72, BUSES, LN); put('bus_num', [led('', n, 92, 46) for n, t in LINES], 92, 46, 17, 256, y + 124, BUSES, LN)
    y = 1414; put('zuz_box', crate(160, 104), 160, 104, 12, 0, y); y = 1518; put('car', door(240, 80), 240, 80, 8, 0, y); put('sherut', roof(92, 30), 92, 30, 6, 500, y + 100)
    im.save(f'{OUT}/veh_brands.webp', 'WEBP', quality=92, method=6, exact=True); json.dump({'size': [W, H], 'atlas': decals.SIZE, 'slots': slots, 'names': NAMES, 'lines': [n for n, _ in LINES]}, open(f'{OUT}/veh_brands.json', 'w'), separators=(',', ':')); print('veh_brands.webp', os.path.getsize(f'{OUT}/veh_brands.webp') // 1024, 'KB,', sum(s['n'] for s in slots), 'cells')
    if preview: b = Image.new('RGBA', im.size, (120, 140, 150, 255)); b.alpha_composite(im); b.convert('RGB').save(preview)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
