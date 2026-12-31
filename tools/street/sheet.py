"""Pictures of the street furniture: game/assets/tex/street.webp + street.json: posters of bus stops and light boxes, lottery booths, cash machines, drink fridges, parcel lockers, parking signs, recycling bins, parasols.
Real companies with neutral words of our own (docs/orders/brands.md). slot = [x, y, w, h, columns, count] in pixels; game/js/world/street.js picks the cell by the place. python tools/street/sheet.py [preview.png]"""
import os, sys, math, json, random
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../vehicles')]
from brands import C, rgb, deer, hills, swoosh, wave, font
OUT = os.path.join(HERE, '../../game/assets/tex'); W = H = 2048; sin, cos, pi = math.sin, math.cos, math.pi
WARN = 'אזהרה: צריכה מופרזת של אלכוהול מסכנת חיים ומזיקה לבריאות'


def glow(c, x, y, r, col, k=90):
    """soft light"""
    from PIL import ImageDraw
    m = Image.new('L', (c.im.width // 4, c.im.height // 4)); q = c.im.width / c.w / 4; ImageDraw.Draw(m).ellipse([(x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q], fill=k); m = m.filter(ImageFilter.GaussianBlur(r * q * .45)).resize(c.im.size); g = Image.new('RGBA', c.im.size, (*rgb(col), 255)); g.putalpha(m); c.im.alpha_composite(g); c.d = ImageDraw.Draw(c.im)
def bottle(c, x, y, h, glass='#3a0f0c', cap='#d8121c', label=None):
    """the bottle with the waist"""
    P = [(.060, 0), (.066, .05), (.060, .07), (.066, .20), (.10, .31), (.150, .42), (.150, .50), (.125, .60), (.130, .68), (.155, .78), (.150, .92), (.125, 1.)]; L = [(x + a * h, y + b * h) for a, b in P] + [(x - a * h, y + b * h) for a, b in P[::-1]]; c.poly(L, glass); c.box(x - .070 * h, y - .035 * h, .14 * h, .05 * h, cap, 2)
    c.poly([(x - .105 * h, y + .36 * h), (x - .075 * h, y + .33 * h), (x - .09 * h, y + .90 * h), (x - .12 * h, y + .88 * h)], '#8a4a3c')
    if label: c.box(x - .150 * h, y + .42 * h, .30 * h, .16 * h, label, 2)
def glassbeer(c, x, y, w, h):
    c.poly([(x - w * .46, y), (x + w * .46, y), (x + w * .36, y + h), (x - w * .36, y + h)], '#e89a1c'); c.poly([(x - w * .30, y + 6), (x - w * .20, y + 6), (x - w * .16, y + h - 6), (x - w * .24, y + h - 6)], '#f8c860'); [c.oval(x + dx * w, y - 4 + dy, w * .20, h * .09, '#fffaf0') for dx, dy in ((-.34, 2), (-.12, -4), (.12, -3), (.34, 2), (0, 4))]
    c.line([(x - w * .47, y - 6), (x - w * .36, y + h), (x + w * .36, y + h), (x + w * .47, y - 6)], '#e8f0f2', 1.6)
def phone(c, x, y, w, h, col='#1a1d24', scr=('#28337a', '#c05aa0')): c.box(x - w / 2 - 3, y - 3, w + 6, h + 6, '#8a90a0', 13); c.box(x - w / 2, y, w, h, col, 11); c.grad(x - w / 2 + 5, y + 6, w - 10, h - 12, *scr); c.oval(x, y + 11, 2.4, 2.4, '#0a0a0c')
def burger(c, x, y, r): c.d.pieslice([(x - r) * 3, (y - r * .95) * 3, (x + r) * 3, (y + r * .75) * 3], 180, 360, fill=(*rgb('#d98a34'), 255)); [c.oval(x + a * r, y - b * r, 2.2, 1.4, '#ffe9b8') for a, b in ((-.5, .45), (-.1, .7), (.3, .55), (.6, .32), (-.28, .25), (.12, .30))]; c.box(x - r * 1.04, y - r * .10, r * 2.08, r * .16, '#6cb23a', 4); c.box(x - r, y + r * .04, r * 2, r * .24, '#5a2c16', 5); c.poly([(x - r, y + r * .02), (x + r, y + r * .02), (x + r * .6, y + r * .26), (x + r * .2, y + r * .06), (x - r * .3, y + r * .30), (x - r * .7, y + r * .06)], '#ffc62e'); c.box(x - r, y + r * .30, r * 2, r * .30, '#d98a34', 9)
def plane(c, x, y, s, col, tail): c.poly([(x - s, y + s * .04), (x - s * .8, y - s * .06), (x + s * .75, y - s * .09), (x + s, y + .0), (x + s * .75, y + s * .08), (x - s * .75, y + s * .10)], col); c.poly([(x - s * .98, y), (x - s * 1.06, y - s * .34), (x - s * .86, y - s * .34), (x - s * .62, y - s * .06)], tail); c.poly([(x - s * .02, y + s * .04), (x - s * .36, y + s * .44), (x - s * .20, y + s * .44), (x + s * .30, y + s * .05)], '#c6ccd2'); [c.oval(x + q * s, y - s * .015, 1.5, 1.8, '#51708c') for q in [k * .1 - .5 for k in range(12)]]
def person(c, x, y, h, col, skin='#c98d62', hair='#241a14', legs='#20232a', bag=None):
    """a figure in a coat, cut from paper"""
    c.oval(x, y + h * .075, h * .058, h * .072, skin); c.oval(x, y + h * .050, h * .066, h * .060, hair); c.poly([(x - h * .055, y + h * .15), (x + h * .055, y + h * .15), (x + h * .135, y + h * .22), (x + h * .165, y + h * .62), (x - h * .165, y + h * .62), (x - h * .135, y + h * .22)], col); c.poly([(x - h * .10, y + h * .62), (x - h * .015, y + h * .62), (x - h * .03, y + h * .97), (x - h * .085, y + h * .97)], legs); c.poly([(x + h * .015, y + h * .62), (x + h * .10, y + h * .62), (x + h * .11, y + h * .97), (x + h * .055, y + h * .97)], legs)
    c.box(x - h * .105, y + h * .96, h * .085, h * .035, '#111111', 2); c.box(x + h * .045, y + h * .96, h * .085, h * .035, '#111111', 2)
    if bag: c.box(x + h * .15, y + h * .50, h * .16, h * .17, bag, 3); c.line([(x + h * .18, y + h * .50), (x + h * .20, y + h * .43), (x + h * .26, y + h * .43), (x + h * .28, y + h * .50)], bag, 1.6)


def posters(w=224, h=326):
    L = []
    def add(bg, f): c = C(w, h, bg); f(c); L.append(c)
    X = w / 2; foot = lambda c, t, col='#ffffff', y=h - 14, z=11: c.word(X, y, t, 'heebo7', z, col, maxw=w - 18)
    add('#d8101c', lambda c: (glow(c, X, 190, 90, '#ff6a50'), bottle(c, X, 116, 186), c.mark('cocacola', X, 56, 188, 66, '#ffffff'), foot(c, 'קרה, עם שני קשים')))
    add('#0d1330', lambda c: (glow(c, 150, 130, 90, '#4a58d0'), phone(c, 146, 74, 78, 164), phone(c, 78, 98, 70, 148, scr=('#0f7a8a', '#f0b04a')), c.mark('samsung', X, 34, 150, 28, '#ffffff'), c.word(X, 272, 'Galaxy S26', 'mont', 24, '#ffffff'), foot(c, 'עכשיו בחנויות')))
    add('#cfc8bd', lambda c: (c.box(0, 262, w, 64, '#b7afa2'), person(c, 78, 70, 206, '#6b2430'), person(c, 148, 60, 214, '#2c3a4e', '#e0ab84', '#6a4424', bag='#c9a25a'), c.mark('castro', X, 32, 176, 32, '#111111'), c.word(X, 296, 'חורף 26/27', 'heebo8', 21, '#111111')))
    add('#ffffff', lambda c: (c.box(0, 0, w, 84, '#d8232a'), c.mark('superpharm', X, 42, 184, 44, '#ffffff'), c.word(X, 150, '1+1', 'mont', 92, '#d8232a'), c.word(X, 212, 'על מאות מוצרי טיפוח', 'heebo', 23, '#22252a', maxw=196), [c.box(38 + i * 32, 244, 20, 48, q, 4) for i, q in enumerate(('#7fb8dc', '#f2a0b4', '#8fc46a', '#f0c04a', '#a58ad0'))], [c.box(43 + i * 32, 236, 10, 10, '#50555c', 2) for i in range(5)], foot(c, 'עד סוף החודש, בכל הסניפים', '#22252a')))
    add('#ffdb00', lambda c: (c.mark('ikea', X, 46, 176, 62), c.box(32, 196, 160, 46, '#0058a3', 12), c.box(22, 182, 26, 62, '#0058a3', 11), c.box(176, 182, 26, 62, '#0058a3', 11), c.box(50, 158, 60, 46, '#1a6db4', 9), c.box(114, 158, 60, 46, '#1a6db4', 9), c.box(40, 242, 8, 14, '#7a5230'), c.box(176, 242, 8, 14, '#7a5230'), c.line([(196, 246), (196, 122)], '#33363a', 3), c.poly([(180, 124), (212, 124), (204, 100), (188, 100)], '#fff6d0'), c.word(X, 118, 'הבית מתחיל כאן', 'heebo', 25, '#111111', maxw=150), c.word(X, 288, 'נתניה · ראשון · קריית אתא', 'heebo7', 14, '#111111')))
    add('#00c2e8', lambda c: (c.mark('wolt', X, 56, 156, 62, '#ffffff'), burger(c, X, 184, 56), c.word(X, 258, 'רעבים?', 'heebo', 40, '#ffffff'), c.word(X, 292, 'זה כבר בדרך אליכם', 'heebo7', 19, '#ffffff')))
    add('#17479e', lambda c: (c.word(X, 44, 'מפעל הפיס', 'rubik', 40, '#ffffff', maxw=196), c.word(X, 96, 'הלוטו הגדול', 'heebo', 36, '#ffd21f', maxw=200), [(c.oval(x, y, 27, 27, q), c.oval(x, y, 18, 18, '#ffffff'), c.word(x, y, n, 'mont', 20, '#17191c')) for x, y, q, n in ((56, 158, '#e2141e', '7'), (112, 148, '#ffc81e', '18'), (168, 158, '#3aa545', '26'), (84, 212, '#f07a12', '31'), (140, 212, '#7a3aa8', '36'))], c.word(X, 268, 'הערב, 22:45', 'heebo', 27, '#ffffff'), foot(c, 'משחקים באחריות. מגיל 18 בלבד', '#cfdcf4')))
    add('#1a0a0c', lambda c: ([c.poly([(x, 0), (x + 20, 0), (x + 14 + (x - X) * .12, 236), (x + 2 + (x - X) * .12, 236)], q) for x, q in ((-4, '#8a1420'), (18, '#6a0e18'), (40, '#9a1826'), (164, '#9a1826'), (186, '#6a0e18'), (208, '#8a1420'))], glow(c, X, 190, 60, '#ffe0a0', 130), person(c, X, 118, 122, '#e8e2d4', '#c98d62'), c.word(X, 48, 'הבימה', 'secular', 52, '#f4e6c8'), c.word(X, 84, 'התיאטרון הלאומי', 'heebo7', 18, '#f4e6c8'), c.word(X, 272, 'ההצגות של ינואר', 'heebo8', 23, '#ffffff'), foot(c, 'כיכר הבימה, תל אביב')))
    add('#e8eef4', lambda c: (c.box(0, 226, w, 100, '#17386e'), [c.box(x, 226 - q, 26, q, k) for x, q, k in ((6, 70, '#c6d2de'), (34, 104, '#b4c4d4'), (62, 60, '#c6d2de'), (92, 128, '#a4b8cc'), (122, 84, '#b9c8d8'), (150, 116, '#c6d2de'), (184, 72, '#a9bccf'))], [c.box(x + 6 + a * 9, 226 - q + 10 + b * 16, 5, 8, '#ffe28a' if (a + b + x) % 3 == 0 else '#e8eef4') for x, q in ((34, 104), (92, 128), (150, 116)) for a in range(2) for b in range(int(q / 16) - 1)], [c.line([(q, 30 + (q * 7) % 60), (q - 7, 52 + (q * 7) % 60)], '#8fb0d0', 1.6) for q in range(12, 224, 17)], c.word(X, 34, 'חורף בעיר', 'heebo', 42, '#17386e'), c.word(X, 258, 'מוקד 106', 'heebo', 34, '#ffffff'), c.word(X, 288, 'עונים גם בגשם', 'heebo7', 18, '#ffffff'), foot(c, 'עיריית תל-אביב-יפו', '#b8cbe6')))
    add('#5a0c14', lambda c: (glow(c, X, 180, 80, '#e09030', 120), glassbeer(c, X, 118, 84, 130), c.word(X, 44, 'GOLDSTAR', 'cinzel', 34, '#ffffff', maxw=190), c.word(X, 76, 'גולדסטאר', 'secular', 22, '#ffd890'), c.word(X, 276, 'בירה ישראלית מאז 1950', 'heebo8', 18, '#ffffff'), c.box(0, 300, w, 26, '#ffffff'), c.word(X, 313, WARN, 'heebo7', 9, '#111111', maxw=214)))
    add('#ffffff', lambda c: (c.mark('leumi', X, 60, 84, 84), phone(c, X, 124, 82, 128, scr=('#e8f1fb', '#9cc4ee')), [c.box(X - 32, 148 + i * 26, 64, 19, q, 4) for i, q in enumerate(('#1b62d8', '#ffffff', '#ffffff'))], c.word(X, 276, 'הסניף שלכם בכיס', 'heebo', 24, '#0a2a66', maxw=200), foot(c, 'לאומי', '#0a2a66', z=13)))
    add('#5fb2e4', lambda c: (c.grad(0, 0, w, h, '#2f7fc6', '#cfe9f7'), [c.oval(x, y, a, a * .32, '#f2f9fd') for x, y, a in ((40, 214, 44), (86, 206, 40), (190, 238, 50), (150, 246, 40))], plane(c, X + 4, 158, 94, '#ffffff', '#1f4fa3'), c.mark('elal', X, 50, 186, 40, '#ffffff'), c.word(X, 282, 'טסים הביתה', 'heebo', 32, '#123a78')))
    add('#c8102e', lambda c: (c.mark('mcdonalds.s', X, 60, 96, 80), burger(c, X, 194, 70), c.word(X, 288, "מקדונלד'ס", 'heebo', 30, '#ffffff')))
    add('#0c2d2a', lambda c: (glow(c, 60, 210, 90, '#00d0b0', 110), [c.line([(30 + i * 7, 248), (60 + i * 16, 204), (112 + sin(i) * 30, 130)], q, 2.2) for i, q in enumerate(('#00e0b8', '#50f0d0', '#ffffff', '#00b8a0', '#90ffe8', '#00d0b0'))], [c.oval(112 + sin(i) * 30, 130, 4, 4, '#ffffff') for i in range(6)], c.mark('partner', X, 52, 170, 46, '#ffffff'), c.word(X, 272, 'סיבים עד הסלון', 'heebo', 28, '#ffffff', maxw=200), foot(c, 'בודקים כתובת באתר')))
    add('#f2f1ee', lambda c: (c.box(0, 0, w, h, '#dcd8d0'), person(c, X, 58, 246, '#17191c', '#e0ab84', '#1c1512'), c.mark('zara', X, 40, 190, 62, '#111111')))
    add('#f7dcd8', lambda c: (c.mark('golda', X, 52, 176, 44, '#b8944a'), [c.oval(x, y, r, r * .9, q) for x, y, r, q in ((88, 170, 34, '#f4e6c0'), (138, 168, 34, '#7a4a30'), (112, 138, 33, '#e88a9c'))], c.poly([(62, 184), (164, 184), (150, 248), (76, 248)], '#ffffff'), c.box(62, 180, 102, 9, '#c2a55c', 3), c.word(X, 218, 'גולדה', 'secular', 24, '#c2a55c'), c.word(X, 286, 'גם בחורף', 'heebo', 28, '#8a5a50')))
    add('#ffffff', lambda c: (c.grad(0, 0, w, h, '#eaf6fb', '#a8d8ee'), c.mark('tami4', X, 50, 150, 52), c.box(74, 104, 76, 118, '#23272c', 9), c.box(82, 112, 60, 24, '#4fc0ea', 4), c.box(104, 158, 16, 16, '#c8ccd2', 2), c.box(100, 184, 24, 30, '#d8f0fa', 3), c.word(X, 252, 'מים קרים. תה חם.', 'heebo', 25, '#134a6a', maxw=200), c.word(X, 284, 'באותו רגע', 'heebo7', 19, '#134a6a')))
    add('#14235c', lambda c: (c.poly([(0, 226), (w, 172), (w, h), (0, h)], '#e8641c'), [person(c, x, y, 110, q, k) for x, y, q, k in ((44, 136, '#ffffff', '#7a5038'), (92, 124, '#ffd21f', '#e0ab84'), (140, 114, '#4fc0ea', '#c98d62'), (186, 106, '#8fd45a', '#5a3a28'))], c.word(X, 40, 'מרתון תל אביב', 'heebo', 31, '#ffffff', maxw=200), c.word(X, 78, '2027', 'mont', 38, '#ffd21f'), c.mark('samsung', X, 286, 120, 22, '#ffffff'), foot(c, 'ההרשמה פתוחה')))
    return L


def kiosk():
    """booth of the lottery: head board, window, side"""
    h = C(512, 96, '#17479e'); h.oval(56, 48, 38, 38, '#ffffff'); h.word(56, 48, 'פיס', 'rubik', 34, '#17479e'); h.word(290, 48, 'מפעל הפיס', 'rubik', 58, '#ffffff', maxw=360); h.box(0, 90, 512, 6, '#ffd21f')
    f = C(512, 256, '#0f1620'); r = random.Random(8); f.grad(8, 8, 496, 240, '#3a4048', '#23272e'); cols = ['#e2141e', '#ffc81e', '#3aa545', '#f07a12', '#7a3aa8', '#1f6fd0', '#e84a8a', '#17a0a0']
    for i in range(40): x, y = 14 + (i % 10) * 49, 14 + (i // 10) * 40; q = r.choice(cols); f.box(x, y, 44, 35, q, 3); f.box(x + 5, y + 20, 34, 10, '#d8dbe0', 2); f.word(x + 22, y + 11, r.choice(['777', 'x10', '5000', 'חיש גד', '7', 'x5', '100', '21']), 'heebo', 12, '#ffffff', maxw=38)
    f.box(150, 178, 212, 70, '#0c1016', 4); f.oval(256, 212, 22, 28, '#6a5040'); f.box(222, 226, 68, 24, '#2f6f9f', 10); f.word(80, 214, 'לוטו', 'rubik', 36, '#ffd21f'); f.word(436, 214, 'צ׳אנס', 'heebo', 34, '#ffffff', maxw=110)
    S = []
    for bg, big, bc, sub, sc, z in (('#ffffff', 'לוטו', '#e2141e', 'שלישי ושבת', '#17479e', 62), ('#ffd21f', 'צ׳אנס', '#17191c', 'כמה פעמים ביום', '#17191c', 56), ('#e2141e', '777', '#ffffff', 'חיש גד', '#ffd21f', 60)): c = C(256, 144, '#17479e'); c.box(8, 6, 240, 132, bg, 8); c.word(128, 56, big, 'mont' if big == '777' else 'heebo', z, bc); c.word(128, 112, sub, 'heebo', 25, sc); S.append(c)
    return h, f, S


def press():
    """kiosk with papers, sweets and drinks"""
    h = C(512, 96, '#14452c'); h.word(256, 46, 'עיתונים · ממתקים · שתייה', 'heebo', 42, '#ffffff', maxw=480); h.box(0, 90, 512, 6, '#f0c04a'); f = C(512, 256, '#141a16'); r = random.Random(5)
    for i, (n, bg, ink, z) in enumerate((('ידיעות אחרונות', '#ffffff', '#c8102e', 15), ('הארץ', '#ffffff', '#111111', 25), ('ישראל היום', '#ffffff', '#1f5fae', 18), ('מעריב', '#ffffff', '#c8102e', 24), ('גלובס', '#f7d9c0', '#17386e', 24), ('כלכליסט', '#ffffff', '#d8232a', 20), ('TimeOut', '#d8232a', '#ffffff', 20), ('לאשה', '#f2a0b4', '#ffffff', 26))):
        x = 6 + i * 63; f.box(x, 8, 58, 92, bg, 1); f.word(x + 29, 22, n, 'heebo', z, ink, maxw=54); f.box(x + 4, 36, 50, 24, r.choice(['#7f9cb0', '#c9a27a', '#5f7a52', '#b07a6a', '#8a86a8']), 0); [f.box(x + 4 + k % 2 * 26, 65 + k // 2 * 6, 23, 2.4, '#8a8d92' if bg != '#d8232a' else '#f6c0c0', 0) for k in range(10)]
    f.box(0, 106, 512, 5, '#3a4a40'); K = [('elite', '#c8102e'), ('kinder', '#ffffff'), ('mentos', '#1f6fd0'), ('orbit', '#2f9a48'), ('kitkat', '#d8101c'), ('mars', '#1a1412'), ('snickers', '#3a2418'), ('twix', '#c8963a'), ('milka', '#6a4a9a'), ('oreo', '#1f4fa3'), ('tictac', '#ffffff'), ('haribo', '#d8b81e')]
    for i, (m, q) in enumerate(K): x, y = 8 + i % 6 * 50, 116 + i // 6 * 44; f.box(x, y, 46, 38, q, 4); f.mark(m, x + 23, y + 19, 40, 26) or f.word(x + 23, y + 19, m, 'heebo', 11, '#ffffff', maxw=42)
    f.box(314, 114, 192, 136, '#0c1016', 4); f.oval(410, 182, 24, 30, '#7a5a42'); f.box(372, 206, 76, 44, '#5a3a4a', 12); f.box(6, 206, 302, 44, '#2a332c', 3)
    for i in range(16): f.box(12 + i * 18.6, 212, 14, 32, r.choice(['#d8101c', '#1f4fa3', '#f07a12', '#2f9a48', '#141416', '#bfe4f6']), 3)
    return h, f


def atms(w=192, h=336):
    L = []
    for name, he, bg, ink, own in (('leumi', 'לאומי', '#ffffff', '#0a5ab4', 1), ('hapoalim.s', 'בנק הפועלים', '#e4002b', '#ffffff', 0), ('mizrahi.s', 'מזרחי טפחות', '#f58220', '#ffffff', 0), ('fibi.s', 'הבינלאומי', '#ffffff', '#004a8f', 0), (None, 'דיסקונט', '#ffffff', '#00a651', 0), (None, 'כספומט', '#1f6fb0', '#ffffff', 0)):
        c = C(w, h, bg); X = w / 2
        if name and own: c.mark(name, 34, 32, 44, 44); c.word(118, 32, he, 'heebo', 34, ink, maxw=126)
        elif name: c.mark(name, 28, 32, 36, 36, ink); c.word(114, 32, he, 'heebo', 26, ink, maxw=140)
        else: c.word(X, 32, he, 'heebo', 38, ink)
        c.box(10, 62, w - 20, 262, '#c9ced4', 6); c.box(22, 74, 112, 88, '#101820', 4); c.grad(27, 79, 102, 78, '#1d4f9a', '#4fa0e0'); c.word(78, 100, 'ברוכים הבאים', 'heebo8', 14, '#ffffff'); c.word(78, 124, 'הכניסו כרטיס', 'heebo7', 13, '#ffffff'); c.box(142, 80, 34, 14, '#2a2e34', 3); c.box(146, 85, 26, 3, '#3ddc84'); c.box(142, 104, 34, 26, '#8a929c', 3); c.word(159, 117, 'EMV', 'mont', 9, '#ffffff')
        for i in range(12): c.box(44 + (i % 3) * 24, 176 + (i // 3) * 20, 19, 15, '#eceff2', 3); c.word(53 + (i % 3) * 24, 184 + (i // 3) * 20, '1234567890*#'[i] if i != 9 else '*', 'heebo8', 10, '#22252a')
        [c.box(122, 176 + i * 20, 30, 15, q, 3) for i, q in enumerate(('#d2282e', '#f0b41e', '#3aa545', '#8a929c'))]; c.box(28, 268, 136, 12, '#14181c', 3); c.box(34, 272, 124, 3, '#3a4048'); c.word(X, 300, 'משיכת מזומן · 24 שעות', 'heebo7', 12, '#33373d', maxw=150); L.append(c)
    return L


def fridges(w=192, h=420):
    """doors of drink fridges and ice cream freezers with what is in them"""
    L = []; r = random.Random(3)
    def can(c, x, y, q, k='#ffffff'): c.box(x, y, 17, 36, q, 4); c.box(x + 1, y, 15, 3, '#d8dce0', 1); c.box(x + 3, y + 14, 11, 9, k, 2)
    def pet(c, x, y, q, k='#ffffff', cap='#e2141e'): c.box(x + 5, y, 7, 6, cap, 1); c.poly([(x + 5, y + 5), (x + 12, y + 5), (x + 17, y + 16), (x + 17, y + 54), (x, y + 54), (x, y + 16)], q); c.box(x, y + 22, 17, 15, k, 0)
    def door(head, ink, mark, word, rows, side):
        c = C(w, h, head); (mark and c.mark(mark, w / 2, 32, 160, 46, ink)) or c.word(w / 2, 32, word, 'rubik', 34, ink, maxw=170); c.box(8, 62, w - 16, h - 88, '#eef4f8', 4); c.grad(12, 66, w - 24, h - 96, '#f4f9fc', '#c4d2dc')
        for i, row in enumerate(rows):
            y = 72 + i * 78; c.box(12, y + 60, w - 24, 4, '#8a949e')
            for j in range(9 if row[0] == 'c' else 9): q = row[1][(j // 2 + i) % len(row[1])]; (can if row[0] == 'c' else pet)(c, 14 + j * 18.4, y + (24 if row[0] == 'c' else 6), *q)
        c.box(w - 22, 180, 7, 90, '#aeb6be', 3); L.append(c)
    K, Zz, F, S, N, X, P = ('#d8101c', '#ffffff'), ('#141416', '#d8101c'), ('#f07a12', '#1f4fa3'), ('#2f9a48', '#ffe14a'), ('#bfe4f6', '#1f6fd0'), ('#1c1c60', '#e2141e'), ('#f4c81e', '#3a9a3a')
    door('#d8101c', '#ffffff', 'cocacola', 'Coca-Cola', [('c', [K, Zz]), ('p', [K, Zz, F]), ('p', [F, S, K]), ('p', [N, K])], 0); door('#1f7fd0', '#ffffff', None, 'נביעות', [('p', [N]), ('p', [N, ('#d8f0e0', '#3aa545')]), ('p', [('#f8d8e0', '#e84a8a'), ('#e4f0c0', '#7ab33a')]), ('p', [N])], 0)
    door('#14357a', '#ffffff', 'pepsi', 'PEPSI', [('c', [('#1f4fa3', '#ffffff'), ('#101418', '#4fa0e0')]), ('c', [('#f2f4f6', '#1a4a9a'), X]), ('p', [('#2a1410', '#1f4fa3'), ('#8fd45a', '#1f8a3a')]), ('p', [P, ('#f07a12', '#ffffff')])], 0)
    c = C(w, h, '#1f4fa3'); c.mark('nestleice', 96, 60, 130, 92) or c.word(96, 60, 'גלידות', 'rubik', 40, '#ffffff'); c.box(10, 118, w - 20, 292, '#eaf4fa', 8)
    for i in range(12): x, y = 20 + (i % 3) * 52, 128 + (i // 3) * 70; q = r.choice(['#7a4a30', '#f4e6c0', '#e8506a', '#8fd45a', '#4fc0ea', '#f0b41e']); c.box(x, y, 46, 62, '#ffffff', 5); (c.box(x + 13, y + 8, 20, 32, q, 9), c.box(x + 21, y + 40, 5, 12, '#d8b078', 1)) if i % 2 else (c.poly([(x + 12, y + 26), (x + 34, y + 26), (x + 23, y + 54)], '#d8a05a'), c.oval(x + 23, y + 20, 12, 11, q))
    L.append(c); c = C(w, h, '#ffffff'); c.box(0, 0, w, 108, '#e2141e'); c.word(96, 48, 'שטראוס', 'rubik', 46, '#ffffff', maxw=160); c.word(96, 86, 'גלידות', 'rubik', 28, '#ffffff'); c.box(10, 118, w - 20, 292, '#eaf4fa', 8)
    for i in range(12): x, y = 20 + (i % 3) * 52, 128 + (i // 3) * 70; q = r.choice(['#7a4a30', '#f4e6c0', '#e8506a', '#c9a2e0', '#4fc0ea', '#f0b41e']); c.box(x, y, 46, 62, '#ffffff', 5); (c.box(x + 13, y + 8, 20, 32, q, 9), c.box(x + 21, y + 40, 5, 12, '#d8b078', 1)) if (i // 2) % 2 else (c.poly([(x + 12, y + 26), (x + 34, y + 26), (x + 23, y + 54)], '#d8a05a'), c.oval(x + 23, y + 20, 12, 11, q))
    L.append(c); return L


def lockers(w=448, h=400):
    L = []
    for bg, ink, door, f in (('#d2122e', '#ffffff', '#f2f2f0', lambda c: (deer(c, 70, 44, 22, '#ffffff'), c.word(262, 38, 'דואר ישראל', 'heebo', 44, '#ffffff', maxw=250), c.word(262, 70, 'לוקרים · חבילה מחכה לכם', 'heebo7', 17, '#ffffff'))), ('#f2b21a', '#17191c', '#3a3e44', lambda c: (c.word(224, 38, 'BoxIt', 'mont', 48, '#17191c'), c.word(224, 70, 'אוספים חבילה מתי שנוח', 'heebo7', 17, '#17191c')))):
        c = C(w, h, bg); f(c); n = 0
        for a, b, m in ((8, 104, (3, 2, 2, 1, 2)), (116, 104, (2, 2, 1, 2, 3)), (332, 108, (1, 2, 2, 3, 2))):
            y = 92
            for k in m: q = 28.4 * k; c.box(a, y, b - 4, q - 4, door, 2); c.oval(a + b - 14, y + q / 2 - 2, 2.4, 2.4, '#8a9098'); n += 1; c.word(a + 14, y + 9, str(n), 'heebo7', 9, '#8a9098'); y += q
        c.box(224, 92, 100, 300, '#23272c', 4); c.box(234, 112, 80, 62, '#0c1016', 3); c.grad(238, 116, 72, 54, '#e8f1fb', '#9cc4ee'); c.word(274, 134, 'הקישו קוד', 'heebo8', 13, '#17386e'); c.box(246, 146, 56, 14, '#ffffff', 2); [c.box(246 + (i % 3) * 20, 186 + (i // 3) * 16, 16, 12, '#c9ced4', 2) for i in range(12)]; c.box(250, 268, 48, 30, '#4a5058', 3); L.append(c)
    return L


def signs(w=128, h=184):
    """parking signs on poles"""
    L = []; pay = [('פנגו', '#ff6a13', 'pango'), ('סלופארק', '#7ab800', 'cellopark')]
    c = C(w, h, '#1d5fb4'); c.box(4, 4, w - 8, h - 8, '#ffffff', 6); c.box(7, 7, w - 14, h - 14, '#1d5fb4', 5); c.word(w / 2, 40, 'P', 'mont', 58, '#ffffff'); c.word(w / 2, 82, 'חניה בתשלום', 'heebo8', 17, '#ffffff', maxw=108); c.word(w / 2, 102, '19:00-9:00', 'heebo7', 14, '#ffffff'); [(c.box(12, 116 + i * 28, w - 24, 24, '#ffffff', 5), c.word(w / 2, 128 + i * 28, n, 'rubik', 18, q)) for i, (n, q, _) in enumerate(pay)]; L.append(c)
    c = C(w, h, '#ffffff'); c.box(3, 3, w - 6, h - 6, '#1d5fb4', 6); c.box(6, 6, w - 12, h - 12, '#ffffff', 5); c.oval(w / 2, 48, 36, 36, '#c8102e'); c.oval(w / 2, 48, 29, 29, '#1d5fb4'); c.line([(w / 2 - 21, 27), (w / 2 + 21, 69)], '#c8102e', 7); c.word(w / 2, 104, 'פרט לתושבי', 'heebo8', 17, '#111111'); c.word(w / 2, 126, 'אזור 5', 'heebo', 24, '#1d5fb4'); c.word(w / 2, 152, 'בימים א׳-ה׳', 'heebo7', 14, '#111111'); c.word(w / 2, 168, '9:00-17:00', 'heebo7', 13, '#111111'); L.append(c)
    c = C(w, h, '#ffffff'); c.oval(w / 2, 54, 44, 44, '#c8102e'); c.oval(w / 2, 54, 36, 36, '#1d5fb4'); c.line([(w / 2 - 26, 28), (w / 2 + 26, 80)], '#c8102e', 8); c.line([(w / 2 + 26, 28), (w / 2 - 26, 80)], '#c8102e', 8); c.word(w / 2, 122, 'אזור גרירה', 'heebo', 20, '#111111'); c.box(24, 140, 60, 20, '#33373d', 3); c.poly([(84, 146), (98, 146), (104, 154), (104, 160), (84, 160)], '#33373d'); c.oval(38, 164, 7, 7, '#111111'); c.oval(90, 164, 7, 7, '#111111'); L.append(c)
    c = C(w, h, '#1d5fb4'); c.box(4, 4, w - 8, h - 8, '#ffffff', 6); c.box(7, 7, w - 14, h - 14, '#1d5fb4', 5); c.word(w / 2, 38, 'P', 'mont', 50, '#ffffff'); c.word(w / 2, 80, 'פריקה וטעינה', 'heebo8', 17, '#ffffff', maxw=108); c.box(26, 100, 48, 30, '#ffffff', 2); c.poly([(76, 108), (92, 108), (102, 120), (102, 130), (76, 130)], '#ffffff'); c.oval(42, 134, 8, 8, '#ffffff'); c.oval(88, 134, 8, 8, '#ffffff'); c.word(w / 2, 162, '11:00-6:00', 'heebo7', 15, '#ffffff'); L.append(c)
    return L


STREETS = ['', 'מנחם בגין', 'אבן גבירול', 'שאול המלך', 'דיזנגוף', 'שדרות דוד המלך', 'שדרות רוטשילד', 'המלך ג׳ורג׳', 'יגאל אלון', 'אליעזר קפלן', 'לאונרדו דה וינצ׳י', 'קרליבך', 'החשמונאים', 'שדרות בן ציון', 'ויצמן', 'יהודה הלוי', 'מלצ׳ט', 'שדרות הנביאים', 'פרישמן', 'ריינס', 'דרך נמיר', 'לסקוב', 'אימבר', 'דוד בלוך', 'שינקין', 'מרמורק', 'שדרות תרס״ט', 'מלכי ישראל', 'שדרות מסריק', 'טשרניחובסקי', 'דרך השלום', 'המסגר']
def flags(w=128, h=148):
    """yellow signs of bus stops, one for every street that has some"""
    L = []; r = random.Random(4); N = ['4', '5', '18', '25', '26', '61', '63', '66', '72', '82', '19', '38', '55']
    for he in STREETS:
        c = C(w, h, '#f7c81a'); c.box(3, 3, w - 6, 60, '#17191c', 5); c.box(34, 12, 60, 34, '#f7c81a', 5); [c.box(38 + i * 14, 16, 11, 13, '#17191c', 1) for i in range(4)]; c.oval(48, 47, 6, 6, '#f7c81a'); c.oval(80, 47, 6, 6, '#f7c81a'); T = he.replace('שדרות', 'שד׳') or 'תחנת אוטובוס'; c.word(w / 2, 81, T, 'heebo', 21, '#17191c', maxw=118); c.box(8, 97, w - 16, 44, '#ffffff', 4); c.word(w / 2, 119, ' '.join(sorted(r.sample(N, 3), key=int)), 'rubik', 26, '#17191c', maxw=104); L.append(c)
    return L


def info(w=128, h=236):
    c = C(w, h, '#ffffff'); c.box(0, 0, w, 34, '#0b4ea2'); c.word(w / 2, 17, 'קווים בתחנה', 'heebo', 18, '#ffffff')
    for i, (n, t) in enumerate((('4', 'מסוף רידינג'), ('5', 'תחנה מרכזית'), ('18', 'בת ים'), ('25', 'אוניברסיטה'), ('61', 'רמת גן'), ('63', 'רמת גן'), ('72', 'בת ים'))): y = 50 + i * 25; c.box(92, y - 9, 30, 19, '#0f8a5f', 4); c.word(107, y, n, 'rubik', 13, '#ffffff'); c.word(47, y, t, 'heebo7', 12, '#22252a', maxw=82); c.box(6, y + 12, w - 12, 1, '#c8ccd2')
    c.word(w / 2, 226, 'מידע לנוסע *8787', 'heebo7', 10, '#5a5d62'); return [c]


def labels(w=224, h=98):
    """plates: recycling (packaging, glass, paper, bottles, household), shelter, electricity, phone company, toilet"""
    L = []
    for bg, he, sub, ink in (('#f07a12', 'אריזות', 'פלסטיק · מתכת · קרטון משקה', '#ffffff'), ('#6a3a96', 'זכוכית', 'בקבוקים וצנצנות', '#ffffff'), ('#1f5fae', 'נייר', 'עיתונים · מחברות · דפים', '#ffffff'), ('#2f7d46', 'בקבוקים', 'גדולים וקטנים', '#ffffff'), ('#3a4a40', 'פסולת ביתית', 'עיריית תל-אביב-יפו', '#e6f2d0')):
        c = C(w, h, bg); c.word(134, 36, he, 'heebo', 36, ink, maxw=160); c.word(134, 74, sub, 'heebo7', 15, ink, maxw=164); [c.line([(28 + 16 * cos(a) - 3, 46 + 16 * sin(a)), (28 + 16 * cos(a + 1.5), 46 + 16 * sin(a + 1.5))], ink, 4.4) for a in (0.2, 2.3, 4.4)]; [c.poly([(28 + 16 * cos(a) + 8 * cos(a + q), 46 + 16 * sin(a) + 8 * sin(a + q)) for q in (1.2, 3.3, 5.4)], ink) for a in (1.8, 3.9, 6.0)]; L.append(c)
    c = C(w, h, '#f7c81a'); c.box(4, 4, w - 8, h - 8, '#17191c', 6); c.box(7, 7, w - 14, h - 14, '#f7c81a', 4); c.word(w / 2, 40, 'מקלט ציבורי', 'heebo', 38, '#17191c', maxw=196); c.word(w / 2, 76, 'PUBLIC SHELTER', 'heebo8', 16, '#17191c'); L.append(c)
    c = C(w, h, '#ffffff'); c.poly([(44, 12), (80, 80), (8, 80)], '#17191c'); c.poly([(44, 20), (73, 76), (15, 76)], '#f7c81a'); c.poly([(48, 32), (36, 54), (44, 54), (38, 72), (54, 48), (46, 48), (52, 32)], '#17191c'); c.word(150, 32, 'סכנה! מתח', 'heebo', 24, '#c8102e', maxw=128); c.mark('iec', 150, 68, 112, 34, '#1f5fae') or c.word(150, 68, 'חברת החשמל', 'heebo', 20, '#1f5fae', maxw=128); L.append(c)
    c = C(w, h, '#ffffff'); c.mark('bezeq', w / 2, h / 2, 170, 60, '#0a4aa0') or c.word(w / 2, h / 2, 'בזק', 'heebo', 48, '#0a4aa0'); L.append(c)
    c = C(w, h, '#1f5fae'); c.word(76, 50, 'WC', 'mont', 56, '#ffffff'); c.word(170, 36, 'שירותים', 'heebo', 24, '#ffffff', maxw=96); c.word(170, 66, 'ציבוריים', 'heebo8', 19, '#ffffff', maxw=96); L.append(c); return L


def leds(w=256, h=52):
    """next bus on the board of a stop"""
    L = []
    for n, t, m in (('5', 'תחנה מרכזית', 3), ('18', 'בת ים', 7), ('25', 'אוניברסיטה', 1), ('61', 'רמת גן', 12), ('72', 'בת ים', 4), ('4', 'מסוף רידינג', 9)): c = C(w, h, '#0c0a08'); c.word(230, 27, n, 'heebo', 34, '#ffa21e'); c.word(140, 27, t, 'heebo8', 24, '#ffa21e', maxw=124); c.word(38, 27, f"{m} דק׳", 'heebo8', 22, '#ffa21e', maxw=64); L.append(c)
    return L


def totems(w=96, h=144):
    L = []
    for bg, a, b, ink in (('#1f9a5a', 'Metrofun', 'אופניים להשכרה', '#ffffff'), ('#1d5fb4', 'P', 'קורקינטים ואופניים', '#ffffff'), ('#1d5fb4', 'P', 'אופנועים', '#ffffff')):
        c = C(w, h, bg); c.word(w / 2, 26 if a != 'P' else 34, a, 'mont', 17 if a != 'P' else 46, ink, maxw=86); c.word(w / 2, 128, b, 'heebo8', 12, ink, maxw=88); y = 88 if a != 'P' else 90
        if 'קורק' in b: c.oval(22, y + 14, 6, 6, ink); c.oval(44, y + 14, 6, 6, ink); c.line([(20, y + 12), (42, y + 12), (38, y - 14), (32, y - 14)], ink, 3); x = 54
        else: x = 14
        r = 11 if x == 54 else 16; d = 34 if x == 14 else 24; c.d.ellipse([(x) * 3, (y + 14 - 2 * r + 4) * 3, (x + 2 * r) * 3, (y + 18) * 3], outline=(*rgb(ink), 255), width=8) if x == 14 else None
        if x == 14: c.d.ellipse([(x + d) * 3, (y + 14 - 2 * r + 4) * 3, (x + d + 2 * r) * 3, (y + 18) * 3], outline=(*rgb(ink), 255), width=8); c.line([(x + r, y + 2), (x + r + 12, y - 18), (x + d + 6, y - 18), (x + d + r, y + 2)], ink, 3); c.line([(x + r, y + 2), (x + r + 16, y + 2), (x + d + 6, y - 18), (x + d + 2, y - 26), (x + d + 12, y - 26)], ink, 3)
        else: c.line([(60, y + 12), (66, y - 4), (80, y - 4), (86, y + 12)], ink, 3); c.oval(60, y + 14, 6, 6, ink); c.oval(86, y + 14, 6, 6, ink)
        L.append(c)
    return L


def valances(w=224, h=42):
    """edge of the parasols; the cloth above has the same colour (paras in street.json)"""
    L = []
    for bg, ink, mark, word, f in (('#8a1018', '#ffffff', None, 'GOLDSTAR', 'cinzel'), ('#0f5a34', '#ffffff', 'carlsberg', 'Carlsberg', 'pacifico'), ('#1f7a3a', '#ffffff', 'heineken', 'Heineken', 'rokkitt'), ('#d8101c', '#ffffff', 'cocacola', 'Coca-Cola', 'pacifico'), ('#c8a04a', '#7a1018', None, 'Maccabee', 'playfair'), ('#f2efe6', '#b5121b', 'stella', 'Stella Artois', 'playfair'), ('#1f5f3a', '#ffffff', 'tuborg', 'Tuborg', 'pacifico')):
        c = C(w, h, bg); (mark and c.mark(mark, w / 2, h / 2, 160, 32, ink)) or c.word(w / 2, h / 2, word, f, 25, ink, maxw=190); L.append(c)
    return L


def mails(w=224, h=98):
    """front of a mail box, and the sheet with the hours"""
    a = C(w, h, '#ce2834'); deer(a, 46, 52, 22, '#ffffff'); a.word(146, 38, 'דואר', 'heebo', 38, '#ffffff'); a.word(146, 72, 'ישראל', 'heebo', 26, '#ffffff'); b = C(w, h, '#ffffff'); b.word(w / 2, 24, 'שעות איסוף', 'heebo8', 24, '#ce2834'); b.word(w / 2, 54, 'א׳-ה׳ 17:00', 'heebo7', 22, '#22252a', maxw=200); b.word(w / 2, 80, 'ו׳ וערבי חג 11:00', 'heebo7', 18, '#22252a', maxw=200)
    return [a, b]


PLAIN = dict(poster=8, atm=5, para=-1, fridge=-1, locker=-1, paisF=-1, paisH=-1, paisS=-1, pressF=-1)   # what stays when real brands are switched off (-1: nothing)


def main(preview=None):
    im = Image.new('RGB', (W, H), (128, 128, 128)); S = {}
    def put(slot, L, cols, x, y, w=None, h=None, over=None):                             # over: a slot whose last row is not full, the empty places are used
        w, h = w or L[0].w, h or L[0].h; rows = -(-len(L) // cols); assert x + min(cols, len(L)) * w <= W and y + rows * h <= H, slot
        for a in S: X, Y, A, B, n, m = S[a]; assert a == over or x >= X + min(n, m) * A or X >= x + min(cols, len(L)) * w or y >= Y + -(-m // n) * B or Y >= y + rows * h, (slot, a)
        for i, c in enumerate(L): q = c.done().convert('RGB'); im.paste(q if q.size == (w, h) else q.resize((w, h), Image.LANCZOS), (x + i % cols * w, y + i // cols * h))
        S[slot] = [x, y, w, h, cols, len(L)]
    a, b, s = kiosk(); p, q = press()
    put('poster', posters(), 9, 0, 0); put('atm', atms(), 6, 0, 652, 180, 315); put('fridge', fridges(), 5, 1080, 652); put('locker', lockers(), 2, 0, 967); put('paisF', [b], 1, 896, 1072); put('paisH', [a], 1, 896, 1328); put('pressF', [q], 1, 1408, 1072); put('pressH', [p], 1, 1408, 1328); put('info', info(), 1, 1920, 1072)
    put('label', labels(), 4, 0, 1367); put('mail', mails(), 2, 224, 1563, over='label'); put('para', valances(), 4, 0, 1661); put('paisS', s, 3, 896, 1424); put('totem', totems(), 4, 1664, 1424); put('sign', signs(), 4, 896, 1568); put('led', leds(), 2, 1408, 1568); put('flag', flags(), 16, 0, 1752)
    im.save(f'{OUT}/street.webp', 'WEBP', quality=88, method=6); json.dump({'size': W, 'slots': S, 'plain': PLAIN, 'streets': STREETS, 'paras': ['#8a1018', '#0f5a34', '#1f7a3a', '#d8101c', '#c8a04a', '#f2efe6', '#1f5f3a'], 'fridges': ['#d8101c', '#1f7fd0', '#14357a', '#1f4fa3', '#ffffff']}, open(f'{OUT}/street.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('street.webp', os.path.getsize(f'{OUT}/street.webp') // 1024, 'KB', {k: v[5] for k, v in S.items()})
    if preview: im.save(preview)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
