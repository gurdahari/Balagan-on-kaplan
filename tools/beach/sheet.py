"""Boards of the beach: game/assets/sea/signs.webp (1024 x 1024) and the cells in game/data/beach_signs.js. Drawn after photographs of autumn 2026 (docs/handover/sea.md); the texts are the public ones that stand there, without emblems.
Municipal prices of 2026 on the board of the loungers. python tools/beach/sheet.py [preview.png]"""
import os, sys, math, random, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../vehicles')]
from brands import C, font
OUT = os.path.join(HERE, '../../game'); W = 1024; sin, cos, pi = math.sin, math.cos, math.pi


def wave(c, x, y, w, col, ln, a=3, n=3): c.line([(x + w * i / 24, y + a * sin(i / 24 * n * 2 * pi)) for i in range(25)], col, ln)
def swimmer(c, x, y, s, col): c.oval(x + .30 * s, y - .18 * s, .13 * s, .13 * s, col); c.line([(x - .45 * s, y + .05 * s), (x - .05 * s, y - .14 * s), (x + .12 * s, y + .06 * s)], col, .13 * s); wave(c, x - .55 * s, y + .22 * s, 1.1 * s, col, .08 * s, .06 * s, 2)
def ban(c, x, y, r, w=.17, col='#d0202a', turn=1): c.oval(x, y, r, r, col, w * r); k = r * .68; c.line([(x - k, y - k * turn), (x + k, y + k * turn)], col, w * r)
def dog(c, x, y, s, col): c.poly([(x + a * s, y + b * s) for a, b in ((-.50, -.22), (-.40, -.10), (.20, -.10), (.26, -.36), (.36, -.30), (.52, -.24), (.50, -.12), (.36, -.08), (.32, .10), (.32, .40), (.22, .40), (.18, .14), (-.22, .14), (-.26, .40), (-.36, .40), (-.38, .06), (-.44, -.02), (-.58, -.20))], col)


def totem(w=112, h=560):
    c = C(w, h, '#1b1c1e'); c.box(5, 5, w - 10, h - 10, '#232427', 4); X = w / 2; white = '#e9e9e6'
    def cell(i, f): y = 128 + i * 62; c.box(X - 30, y - 28, 60, 56, white, 8); c.box(X - 28, y - 26, 56, 52, '#232427', 7); f(y)
    cell(0, lambda y: (c.poly([(X - 20, y - 12), (X + 10, y - 16), (X + 16, y + 2), (X - 14, y + 8)], white), c.poly([(X + 14, y - 8), (X + 22, y - 12), (X + 24, y + 4), (X + 16, y + 2)], white), c.line([(X - 4, y + 6), (X - 4, y + 18), (X - 20, y + 18)], white, 4)))
    cell(1, lambda y: (c.oval(X, y, 22, 22, white, 3), c.oval(X, y - 10, 5, 5, white), c.poly([(X - 8, y - 3), (X + 8, y - 3), (X + 5, y + 16), (X - 5, y + 16)], white)))
    cell(2, lambda y: (dog(c, X, y, 30, white), ban(c, X, y, 22, .14, white)))
    cell(3, lambda y: (c.box(X - 16, y - 3, 26, 6, white), c.line([(X + 13, y - 4), (X + 11, y - 12), (X + 16, y - 16)], white, 2.5), ban(c, X, y, 22, .14, white)))
    cell(4, lambda y: (c.poly([(X - 6, y - 14), (X + 6, y - 14), (X + 8, y + 16), (X - 8, y + 16)], white), c.box(X - 3, y - 20, 6, 8, white), ban(c, X, y, 22, .14, white)))
    for i in range(6): c.oval(X - 20 + i % 3 * 20, 446 + i // 3 * 20, 7, 7, white, 2)
    for i in range(3): c.box(X - 34, 488 + i * 9, 68, 3, '#a8a8a4')
    for i, x in enumerate((X - 24, X, X + 24)): c.oval(x, 530, 5, 5, white)
    return c


def blue(w=300, h=224):
    c = C(w, h, '#1c67ad'); c.box(0, 0, w, 58, '#1a5a9c'); c.word(w * .62, 30, 'חוף דגל כחול', 'heebo', 34, '#ffffff', maxw=180); c.oval(34, 30, 20, 20, '#ffffff'); c.oval(34, 30, 17, 17, '#2a7cc4'); wave(c, 20, 32, 28, '#ffffff', 3); wave(c, 20, 38, 28, '#ffffff', 3)
    c.box(12, 66, 150, 92, '#2f9e5a', 3); c.box(12, 66, 150, 34, '#5cb8dc', 3); c.box(12, 96, 150, 16, '#ecd9a2'); [c.box(24 + i * 30, 118, 18, 28, '#f2f2ee') for i in range(4)]
    c.box(172, 66, 116, 92, '#e9f3f8', 3); [c.box(180, 76 + i * 12, (96, 80, 100, 70, 90, 60)[i], 5, '#3a6a94') for i in range(6)]
    for i in range(8): c.box(12 + i * 35, 170, 28, 28, '#ffffff', 4); c.oval(26 + i * 35, 184, 7, 7, ('#1a5a9c', '#d0202a')[i in (5, 6)])
    c.word(w / 2, 211, 'BLUE FLAG BEACH', 'mont', 13, '#ffffff'); return c


def nosw(w=168, h=250):
    c = C(w, h, '#f3f3f1'); swimmer(c, w / 2, 48, 44, '#222222'); ban(c, w / 2, 48, 34); c.box(0, 94, w, 66, '#c92631'); c.word(w / 2, 108, 'מקום אסור לרחצה', 'heebo', 18, '#ffffff', maxw=w - 14); c.word(w / 2, 129, 'السباحة ممنوعة هنا', 'heebo7', 14, '#ffffff', maxw=w - 14) if 0 else None
    c.word(w / 2, 132, 'BATHING', 'mont', 13, '#ffffff'); c.word(w / 2, 148, 'PROHIBITED', 'mont', 13, '#ffffff')
    for i in range(5): c.oval(w - 20, 176 + i * 15, 5, 5, '#c92631'); c.box(20 + (i * 13) % 30, 173.5 + i * 15, w - 56 - (i * 13) % 30, 4, '#8a8a88')
    return c


def small(w=112, h=164): c = C(w, h, '#f3f3f1'); swimmer(c, w / 2, 44, 40, '#222222'); ban(c, w / 2, 44, 32); c.box(0, 86, w, h - 86, '#c92631'); c.word(w / 2, 103, 'מקום אסור', 'heebo', 17, '#ffffff', maxw=w - 10); c.word(w / 2, 122, 'לרחצה', 'heebo', 17, '#ffffff'); c.word(w / 2, 141, 'NO', 'mont', 11, '#ffffff'); c.word(w / 2, 153, 'SWIMMING', 'mont', 11, '#ffffff'); return c
def warn(w=112, h=236):
    c = C(w, h, '#f0b51c'); c.poly([(w / 2, 6), (w - 6, 96), (6, 96)], '#161616'); c.poly([(w / 2, 20), (w - 18, 89), (18, 89)], '#f0b51c'); c.poly([(28, 82), (36, 60), (52, 48), (68, 54), (62, 62), (72, 72), (88, 82)], '#161616'); c.word(w / 2, 114, 'סכנת טביעה', 'heebo', 19, '#161616', maxw=w - 12); c.word(w / 2, 134, 'גלים וזרמים', 'heebo8', 15, '#161616', maxw=w - 12); c.word(w / 2, 156, 'DANGER', 'mont', 13, '#161616'); c.word(w / 2, 171, 'OF DROWNING', 'mont', 11, '#161616', maxw=w - 12)
    [c.box(16, 186 + i * 9, w - 32 - i % 2 * 14, 3, '#4a3a08') for i in range(5)]; return c
def nodog(w=112, h=124): c = C(w, h, '#f3f3f1'); dog(c, w / 2, 40, 44, '#222222'); ban(c, w / 2, 40, 31); c.word(w / 2, 86, 'הכניסה עם כלבים', 'heebo8', 13, '#c92631', maxw=w - 10); c.word(w / 2, 101, 'אסורה', 'heebo8', 13, '#c92631'); c.word(w / 2, 115, 'NO DOGS', 'mont', 9, '#c92631'); return c
def dogs(w=140, h=250):
    c = C(w, h, '#f6f6f2'); c.box(0, 0, w, 22, '#1f77b4'); c.word(w / 2, 40, 'חוף לכלבים', 'heebo', 20, '#e0661c', maxw=w - 14); c.word(w / 2, 58, 'שאינם קשורים', 'heebo8', 15, '#e0661c', maxw=w - 14); [c.box(16 + i % 3 * 10, 74 + i * 9, w - 32 - i % 3 * 10, 3, '#55585c') for i in range(7)]
    c.word(w / 2, 150, 'OFF-LEASH BEACH', 'mont', 12, '#e0661c', maxw=w - 14); [c.box(16, 162 + i * 8, w - 34 - i % 2 * 16, 3, '#55585c') for i in range(4)]; c.oval(w - 34, 216, 17, 17, '#f0b51c'); dog(c, w - 40, 212, 28, '#7a4a20'); [wave(c, 0, 232 + i * 7, w, '#1f8ac4', 5, 3, 4) for i in range(3)]; return c
def price(w=150, h=224):
    """rental of chairs, 2026: 12 for a chair or an umbrella, 22 for a lounger, 10 for a locker"""
    c = C(w, h, '#fbfaf4'); c.box(0, 0, w, 40, '#e2571e'); c.word(w / 2, 21, 'מחירון 2026', 'heebo', 24, '#ffffff', maxw=w - 14)
    for i, (t, p) in enumerate((('כיסא', '12 ₪'), ('שמשייה', '12 ₪'), ('מיטת שיזוף', '22 ₪'), ('לוקר', '10 ₪'))): y = 64 + i * 32; c.word(w - 12, y, t, 'heebo8', 18, '#20303c', at='r', maxw=84); c.word(12, y, p, 'heebo', 19, '#e2571e', at='l'); c.box(12, y + 15, w - 24, 1.4, '#c8c4b4')
    c.word(w / 2, 196, 'הנחה לתושבי העיר', 'heebo7', 13, '#20303c', maxw=w - 16); c.word(w / 2, 212, 'CHAIR · UMBRELLA · SUNBED', 'mont', 9, '#20303c', maxw=w - 14); return c
def shower(w=112, h=124): c = C(w, h, '#f4c51e'); c.word(w / 2, 17, 'מקלחת חוף', 'heebo', 18, '#1a1a1a', maxw=w - 12); c.box(34, 34, 6, 70, '#1a1a1a'); c.box(34, 34, 30, 6, '#1a1a1a'); c.poly([(56, 40), (72, 40), (78, 48), (50, 48)], '#1a1a1a'); [c.line([(54 + i * 7, 52), (52 + i * 8, 66)], '#2a7cc4', 2) for i in range(4)]; c.oval(64, 76, 6, 6, '#1a1a1a'); c.poly([(56, 84), (72, 84), (70, 106), (58, 106)], '#1a1a1a'); return c
def lockers(w=256, h=192):
    c = C(w, h, '#20242a')
    for i in range(6):
        for j in range(4): x, y = 4 + i * 42, 4 + j * 47; c.box(x, y, 39, 44, ('#1f86c4', '#f08a1c')[(i + j) % 2], 2); c.box(x + 29, y + 18, 5, 9, '#e8e8e4'); c.word(x + 13, y + 10, str(i * 4 + j + 1), 'mont', 10, '#ffffff'); [c.box(x + 6, y + 32 + k * 4, 18, 1.4, '#20242a') for k in range(2)]
    return c
def van(w=320, h=150):
    c = C(w, h, '#1c8fd0'); random.seed(5); P = ['#f4c51e', '#e2352c', '#1b2a6b', '#f08a1c', '#19b0a0', '#c8409a', '#ffffff', '#1c8fd0']
    for i in range(16): x, y, r = random.uniform(-10, w), random.uniform(0, h), random.uniform(26, 62); a = random.uniform(0, 6); c.poly([(x + r * cos(a + k * 2.1) * random.uniform(.6, 1.1), y + r * sin(a + k * 2.1)) for k in range(3)], P[i % 8])
    c.box(20, 52, 118, 46, '#1b2a6b', 6); c.word(79, 66, 'TOURIST', 'mont', 21, '#ffffff'); c.word(79, 86, 'INFO', 'mont', 21, '#f4c51e'); c.oval(270, 60, 26, 26, '#ffffff'); c.word(270, 61, 'i', 'mont', 40, '#1c8fd0'); return c
def mural(w=256, h=128, seed=1):
    """painted walls of a lifeguard hut, our own shapes"""
    random.seed(seed); c = C(w, h, ('#e8dcc0', '#d9e6e8', '#f0d9b8')[seed % 3]); P = ['#e2352c', '#1b2a6b', '#f4c51e', '#19b0a0', '#c8409a', '#f08a1c', '#2a7cc4', '#7a4a9a']
    for i in range(12): x, y, r = random.uniform(0, w), random.uniform(0, h), random.uniform(10, 30); k = random.randrange(3); col = P[(i + seed) % 8]; c.oval(x, y, r, r * .8, col) if k == 0 else c.poly([(x - r, y + r), (x, y - r), (x + r, y + r * .6)], col) if k == 1 else wave(c, x - r, y, r * 3, col, 7, 7, 2)
    for i in range(3): x, y, s = 40 + i * 80, random.uniform(40, 90), 26; c.oval(x, y, s, s * .55, '#ffffff'); c.oval(x, y, s - 3, s * .55 - 3, P[(i * 3 + seed) % 8]); c.poly([(x + s - 4, y), (x + s + 14, y - 12), (x + s + 14, y + 12)], P[(i * 3 + seed) % 8]); c.oval(x - s * .5, y - 4, 4, 4, '#ffffff'); c.oval(x - s * .5, y - 4, 2, 2, '#111111')
    return c
def surf(i, w=52, h=196):
    c = C(w, h, ('#f4f4ee', '#58b7c8', '#f4d44a', '#ec6a3c', '#ffffff', '#2a3f7a', '#8ec86a', '#f0b8c4')[i]); X = w / 2
    if i in (0, 4): c.box(0, 60 + i * 8, w, 14, ('#e2352c', '#1f86c4')[i // 4]); c.box(0, 80 + i * 8, w, 5, '#1b2a6b')
    elif i in (1, 6): [c.poly([(0, 20 + k * 50), (w, 44 + k * 50), (w, 54 + k * 50), (0, 30 + k * 50)], ('#ffffff', '#f4f4ee')[i // 6]) for k in range(4)]
    elif i == 2: c.oval(X, 70, 20, 20, '#ec6a3c'); wave(c, 0, 110, w, '#1f86c4', 6, 4, 2); wave(c, 0, 122, w, '#1f86c4', 6, 4, 2)
    elif i == 5: c.box(X - 10, 0, 20, h, '#e8e8e4')
    c.box(X - .8, 0, 1.6, h, '#6a5a44'); c.box(X - 8, 146, 16, 28, '#3a3f46', 2); return c
def plan(w=196, h=224):
    """map of the beach on the promenade"""
    c = C(w, h, '#1b4f86'); c.word(w / 2, 20, 'את/ה נמצא/ת כאן' if 0 else 'מפת החוף', 'heebo', 22, '#ffffff', maxw=w - 16); c.box(10, 38, w - 20, 132, '#7cc0dc', 4); c.poly([(110, 38), (w - 10, 38), (w - 10, 170), (84, 170)], '#efdca8'); c.poly([(150, 38), (w - 10, 38), (w - 10, 170), (128, 170)], '#b8bec4'); [c.oval(134 - i * 5, 56 + i * 20, 5, 5, '#c92631') for i in range(6)]; c.oval(120, 104, 7, 7, '#1b2a6b'); [c.box(14, 180 + i * 10, w - 28 - i * 22, 4, '#c8dce8') for i in range(4)]; return c


def main(preview=None):
    im = Image.new('RGBA', (W, W), (128, 128, 128, 255)); S = {}
    def put(k, c, x, y): q = c.done(); assert x + c.w <= W and y + c.h <= W, k; assert all(x >= X + A or X >= x + c.w or y >= Y + B or Y >= y + c.h for X, Y, A, B in S.values()), k; im.paste(q.convert('RGB'), (x, y)); S[k] = [x, y, c.w, c.h]
    put('totem', totem(), 0, 0); put('blue', blue(), 116, 0); put('nosw', nosw(), 420, 0); put('small', small(), 592, 0); put('warn', warn(), 708, 0); put('nodog', nodog(), 592, 168); put('dogs', dogs(), 824, 0); put('price', price(), 116, 228); put('shower', shower(), 708, 240); put('locker', lockers(), 270, 254); put('van', van(), 0, 564); put('plan', plan(), 824, 254)
    for i in range(3): put('mural%d' % i, mural(seed=i + 1), 324, 564 + i * 132) if i < 2 else put('mural2', mural(seed=3), 584, 564)
    for i in range(8): put('surf%d' % i, surf(i), 584 + i * 55, 700)
    im.convert('RGB').save(f'{OUT}/assets/sea/signs.webp', 'WEBP', quality=88, method=6); open(f'{OUT}/data/beach_signs.js', 'w').write('// cells of assets/sea/signs.webp in pixels: x, y, width, height (tools/beach/sheet.py)\nexport const SIZE = %d, CELLS = %s;\n' % (W, json.dumps(S).replace('"', '').replace('], ', '], ')))
    print({k: v for k, v in S.items()}, os.path.getsize(f'{OUT}/assets/sea/signs.webp'))
    if preview: im.convert('RGB').save(preview, quality=88)


if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else None)
