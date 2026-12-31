"""Decal atlas for all vehicles (veh_decals.webp, 1024x1024 RGBA).

Fonts: Heebo and Rubik (SIL OFL 1.1) from the npm packages @fontsource/heebo and @fontsource/rubik 6.0.0, converted to TTF
(FONT_DIR).  Companies are real (order: docs/orders/brands.md; signs: tools/brands and tools/map/logos/png), the rest is ours.  alpha = 0 -> the vehicle paint shows
through (RGB is white there, so ignoring alpha still looks fine on white vehicles).
"""
import os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_DIR = os.environ.get('BALAGAN_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'))
SIZE = 1024
PLATES = ['12-345-67', '48-207-19', '73-918-54', '26-660-83', '91-472-35', '35-081-76', '64-539-02', '87-124-90']
R = {  # name: (x, y, w, h) in pixels, y down
    **{f'plate{i}': (244 * (i % 4), 58 * (i // 4), 240, 54) for i in range(8)},
    'plate_police': (0, 118, 240, 54), 'plate_m0': (0, 176, 92, 76), 'plate_m1': (96, 176, 92, 76), 'plate_m2': (192, 176, 92, 76), 'bike': (290, 118, 180, 60), 'bike2': (290, 184, 180, 64),
    'zuz_en': (480, 118, 260, 64), 'zuz_he': (748, 118, 260, 64), 'take_en': (480, 186, 260, 64), 'take_he': (748, 186, 260, 64),
    'taxi': (0, 258, 330, 112), 'police_he': (336, 258, 400, 112), 'police_en': (742, 258, 282, 80), 'amb_he': (0, 376, 400, 96), 'amb_en': (406, 376, 330, 60), 'sherut': (742, 344, 282, 92),
    'bus_front': (0, 478, 512, 72), 'bus_side': (516, 478, 320, 56), 'bus_num': (840, 442, 184, 92),
    'cluster': (0, 556, 256, 96), 'screen': (260, 556, 256, 144), 'falafel': (520, 540, 330, 120), 'menu': (856, 540, 168, 230),
    'van': (0, 706, 420, 100), 'truck': (426, 706, 424, 100), 'hazard': (0, 656, 256, 46), 'train_num': (520, 664, 160, 38), 'train_disp': (684, 664, 166, 38),
    'heli': (0, 812, 300, 72), 'cart': (304, 812, 200, 72), 'cargo': (508, 812, 150, 72), 'star': (662, 812, 72, 72), 'screen2': (738, 812, 256, 96),
    'zuz_box': (0, 890, 200, 130), 'warn': (204, 890, 130, 130), 'bus_logo': (338, 890, 330, 60), 'water_he': (338, 954, 330, 66), 'speaker': (674, 914, 106, 106), 'white': (1000, 990, 20, 20), 'glow': (1000, 960, 20, 20),
    'ad': (784, 914, 200, 40), 'car': (784, 958, 180, 60),                                       # empty here: places for the cells of veh_brands.webp (brands.py)
}


def uv(name, inset=1.0):
    """(u0, v0, u1, v1), v up (v=0 = bottom of the image)"""
    x, y, w, h = R[name]; i = inset
    return ((x + i) / SIZE, 1 - (y + h - i) / SIZE, (x + w - i) / SIZE, 1 - (y + i) / SIZE)


def is_he(c): return '\u0590' <= c <= '\u05ff'


def font(fam, w, size, he): return ImageFont.truetype(f'{FONT_DIR}/{fam}-{"hebrew" if he else "latin"}-{w}.ttf', size)


def runs(t):
    """split into (hebrew?, text); neutral characters join the previous run"""
    out = []
    for c in t:
        h = is_he(c)
        if out and (out[-1][0] == h or c in ' -.,!'): out[-1][1] += c
        else: out.append([h, c])
    return out


def text(im, box, t, col, fam='heebo', w=900, fit=.80, align='c', stretch=None, stroke=0, scol=None, pad=.04, glow=0):
    """draw t inside box (x, y, w, h); base direction is right-to-left if the text starts with a Hebrew letter"""
    x, y, bw, bh = box; rtl = is_he(t.strip()[0]); rr = runs(t)
    if rtl: rr = rr[::-1]                                                       # visual order of the runs
    S = 4; fs = int(bh * 1.25 * S); fh = {h: font(fam, w, fs, h) for h in {r[0] for r in rr}}
    W = int(sum(fh[h].getlength(s) for h, s in rr)) + 2 * fs; T = Image.new('L', (W, fs * 3), 0); d = ImageDraw.Draw(T); cx = fs
    for h, s in rr:
        d.text((cx, fs * 2), s, fill=255, font=fh[h], anchor='ls', direction='rtl' if h else 'ltr', stroke_width=stroke * S, stroke_fill=255); cx += fh[h].getlength(s)
    T = T.crop(T.getbbox()); k = min(bw * (1 - 2 * pad) / T.width, bh * fit / T.height); nw, nh = max(1, round(T.width * k)), max(1, round(T.height * k))
    if stretch: nw = min(int(bw * (1 - 2 * pad)), int(nw * stretch))
    T = T.resize((nw, nh), Image.LANCZOS); px = x + {'c': (bw - nw) / 2, 'l': bw * pad, 'r': bw * (1 - pad) - nw}[align]; py = y + (bh - nh) / 2
    if glow:
        G = Image.new('L', im.size, 0); G.paste(T, (round(px), round(py))); G = G.filter(ImageFilter.GaussianBlur(glow)); im.paste(Image.new('RGBA', im.size, (*col, 255)), (0, 0), G.point(lambda v: int(v * .55)))
    im.paste(Image.new('RGBA', T.size, (*col, 255)), (round(px), round(py)), T); return nw, nh


HERE = os.path.dirname(os.path.abspath(__file__))


def sign(im, box, name, col, word, fam='rubik', w=900, fit=.80, pad=.04):
    """the sign of a real brand in one colour (col) or in its own (None); as long as its file is missing the word instead"""
    L = [f'{HERE}/../brands/{name}.png', f'{HERE}/../map/logos/png/{name}.w.png'] if col else [f'{HERE}/../map/logos/png/{name}.png', f'{HERE}/../brands/{name}.png']; f = next((f for f in L if os.path.exists(f)), None)
    if not f: return text(im, box, word, col or (20, 20, 20), fam, w, fit)
    m = Image.open(f).convert('RGBA'); x, y, bw, bh = box; k = min(bw * (1 - 2 * pad) / m.width, bh * fit / m.height); m = m.resize((max(1, round(m.width * k)), max(1, round(m.height * k))), Image.LANCZOS)
    if col: m = Image.merge('RGBA', [Image.new('L', m.size, v) for v in col] + [m.getchannel('A')])
    im.alpha_composite(m, (round(x + (bw - m.width) / 2), round(y + (bh - m.height) / 2)))


def led(im, box, t, col=(255, 150, 20), num=None):
    """amber dot matrix display"""
    x, y, w, h = box; d = ImageDraw.Draw(im); d.rectangle([x, y, x + w - 1, y + h - 1], fill=(8, 8, 9, 255)); L = Image.new('RGBA', (w, h), (8, 8, 9, 255))
    if num: text(L, (w - h * 1.7, 0, h * 1.7, h), num, col, 'rubik', 700, .74); text(L, (0, 0, w - h * 1.7, h), t, col, 'rubik', 500, .56, 'r')
    else: text(L, (0, 0, w, h), t, col, 'rubik', 500, .62)
    p = 4; a = np.asarray(L).astype(float); a = a[:h // p * p, :w // p * p].reshape(h // p, p, w // p, p, 4).mean((1, 3)); a = np.repeat(np.repeat(a, p, 0), p, 1)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; m = (((xx % p) - 1.5) ** 2 + ((yy % p) - 1.5) ** 2 < 2.6)[..., None]
    a = np.where(m, a, a * .25); a[..., 3] = 255; im.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA'), (x, y))


def build(path, preview=None):
    im = Image.new('RGBA', (SIZE, SIZE), (255, 255, 255, 0)); d = ImageDraw.Draw(im); rnd = random.Random(7)
    def rect(n, c, r=0, o=None, w=2):
        x, y, bw, bh = R[n]; d.rounded_rectangle([x, y, x + bw - 1, y + bh - 1], r, fill=(*c, 255) if len(c) == 3 else c, outline=o, width=w)
    YEL, BLK, BLUE = (245, 196, 24), (18, 18, 18), (18, 62, 160)
    def plate(n, t, bg=YEL, fg=BLK):
        x, y, w, h = R[n]; d.rectangle([x, y, x + w, y + h], fill=(30, 30, 30, 255)); d.rounded_rectangle([x + 1, y + 1, x + w - 2, y + h - 2], 5, fill=(*bg, 255), outline=(*fg, 255), width=2)
        d.rectangle([x + 4, y + 4, x + 25, y + h - 5], fill=(*BLUE, 255)); text(im, (x + 4, y + h * .52, 22, h * .36), 'IL', (255, 255, 255), 'heebo', 700, .8)
        for k in range(2): d.line([x + 9, y + 11 + 8 * k, x + 20, y + 11 + 8 * k], fill=(255, 255, 255, 255), width=2)
        text(im, (x + 28, y, w - 32, h), t, fg, 'rubik', 500, .66, stretch=1.12)
    for i, t in enumerate(PLATES): plate(f'plate{i}', t)
    plate('plate_police', 'M 52-481', (196, 24, 28), (255, 255, 255))
    for i, (a, b) in enumerate((('318', '27-04'), ('946', '51-88'), ('207', '63-15'))):
        x, y, w, h = R[f'plate_m{i}']; d.rounded_rectangle([x, y, x + w - 1, y + h - 1], 5, fill=(*YEL, 255), outline=(*BLK, 255), width=2); d.rectangle([x + 4, y + 4, x + 18, y + h // 2 - 2], fill=(*BLUE, 255))
        text(im, (x + 20, y + 3, w - 24, h * .46), a, BLK, 'rubik', 500, .80); text(im, (x + 3, y + h * .49, w - 6, h * .46), b, BLK, 'rubik', 500, .80)
    # hire bike (Metrofun), hired e-scooters (Lime, Bird), box of the couriers (Wolt)
    sign(im, R['bike'], 'metrofun', (255, 255, 255), 'Metrofun', fit=.82); rect('bike2', (20, 110, 60), 10); text(im, R['bike2'], 'מטרופאן', (255, 255, 255), 'rubik', 700, .6)
    for n in ('zuz_en', 'zuz_he'): sign(im, R[n], 'lime', (255, 255, 255), 'Lime', fit=.88)
    for n in ('take_en', 'take_he'): sign(im, R[n], 'bird', (24, 24, 26), 'BIRD', fit=.80)
    rect('zuz_box', (0, 194, 232), 8); sign(im, R['zuz_box'], 'wolt', (255, 255, 255), 'Wolt', fit=.7, pad=.10)
    # taxi, police, ambulance, sherut
    x, y, w, h = R['taxi']; rect('taxi', (252, 250, 240)); text(im, (x, y, w, h * .70), 'מונית', (16, 16, 18), 'heebo', 900, .92); d.rectangle([x, y + int(h * .72), x + w, y + h], fill=(250, 200, 20, 255)); text(im, (x, y + h * .72, w, h * .28), 'TAXI', (16, 16, 18), 'heebo', 900, .74, stretch=1.5)
    text(im, R['police_he'], 'משטרה', (16, 44, 140), 'heebo', 900, .90); text(im, R['police_en'], 'POLICE', (16, 44, 140), 'heebo', 900, .72)
    text(im, R['amb_he'], 'אמבולנס', (206, 28, 24), 'heebo', 900, .90); text(im, R['amb_en'], 'AMBULANCE', (206, 28, 24), 'heebo', 900, .74)
    text(im, R['sherut'], 'שירות', (20, 20, 22), 'heebo', 900, .88)
    # displays
    led(im, R['bus_front'], 'הבימה - קפלן', num='5'); led(im, R['bus_side'], 'הבימה', num='5'); led(im, R['bus_num'], '5'); led(im, R['train_disp'], 'תל אביב', num=None)
    # instrument cluster
    x, y, w, h = R['cluster']; d.rectangle([x, y, x + w - 1, y + h - 1], fill=(7, 9, 13, 255))
    for cx, c, a1, tx in ((x + 52, (90, 190, 255), 300, '42'), (x + w - 52, (90, 190, 255), 210, '2')):
        d.arc([cx - 40, y + 8, cx + 40, y + 88], 130, 410, fill=(60, 66, 78, 255), width=5); d.arc([cx - 40, y + 8, cx + 40, y + 88], 130, a1, fill=(*c, 255), width=5)
        for k in range(15):
            an = np.radians(130 + 20 * k); d.line([cx + 30 * np.cos(an), y + 48 + 30 * np.sin(an), cx + 34 * np.cos(an), y + 48 + 34 * np.sin(an)], fill=(210, 215, 225, 255))
        text(im, (cx - 24, y + 30, 48, 36), tx, (240, 244, 250), 'rubik', 500, .8)
    d.rounded_rectangle([x + 98, y + 10, x + w - 98, y + h - 10], 6, fill=(16, 22, 34, 255)); d.polygon([(x + 118, y + 80), (x + 138, y + 80), (x + 131, y + 30), (x + 125, y + 30)], fill=(70, 110, 170, 255)); text(im, (x + 100, y + 12, w - 200, 18), '28 km', (190, 200, 215), 'rubik', 500, .7)
    # centre screen: a small invented street map
    for n, dark in (('screen', True), ('screen2', False)):
        x, y, w, h = R[n]; d.rectangle([x, y, x + w - 1, y + h - 1], fill=(20, 25, 34, 255)); L = Image.new('RGBA', (w - (56 if n == 'screen' else 80), h), (28, 36, 48, 255)); q = ImageDraw.Draw(L)
        for k in range(-3, 9): q.line([(k * 30, -10), (k * 30 + 46, h + 10)], fill=(62, 74, 92, 255), width=4 if k % 2 else 7); q.line([(-10, k * 24), (w, k * 24 - 22)], fill=(62, 74, 92, 255), width=3 if k % 2 else 6)
        q.ellipse([40, h * .55, 74, h * .55 + 28], fill=(36, 74, 56, 255)); q.line([(18, h), (48, h * .62), (104, h * .48), (128, 0)], fill=(64, 160, 255, 255), width=6); q.polygon([(98, h * .56), (104, h * .40), (111, h * .56)], fill=(255, 255, 255, 255)); im.paste(L, (x, y))
        for k in range(4): d.rounded_rectangle([x + w - (46 if n == 'screen' else 70), y + 8 + k * (h - 12) // 4, x + w - 10, y + (k + 1) * (h - 12) // 4], 5, fill=[(48, 60, 80), (64, 160, 255), (48, 60, 80), (220, 90, 60)][k] + (255,))
    # falafel truck
    x, y, w, h = R['falafel']; rect('falafel', (206, 38, 28), 10, (255, 214, 90, 255), 4); text(im, (x, y, w, h * .72), 'פלאפל', (255, 244, 214), 'rubik', 900, .84); text(im, (x, y + h * .66, w, h * .30), 'חם וטרי מהשמן', (255, 214, 90), 'rubik', 700, .72)
    x, y, w, h = R['menu']; rect('menu', (28, 32, 30), 6, (170, 120, 60, 255), 4); text(im, (x, y + 6, w, 30), 'תפריט', (255, 214, 90), 'rubik', 700, .8)
    for k, (a, b) in enumerate((('מנה', '18'), ('חצי מנה', '12'), ('סביח', '24'), ('חומוס', '20'), ('צ׳יפס', '14'), ('שתייה', '8'), ('לימונדה', '10'))):
        yy = y + 42 + k * 26; text(im, (x + 48, yy, w - 58, 24), a, (240, 240, 235), 'rubik', 500, .74, 'r'); text(im, (x + 10, yy, 36, 24), b, (255, 214, 90), 'rubik', 500, .70, 'l')
    # liveries
    x, y, w, h = R['van']; sign(im, (x, y, w, h), 'israelpost', (210, 18, 46), 'דואר ישראל', 'heebo', 900, .72)
    x, y, w, h = R['truck']; text(im, (x, y, w, h * .68), 'במה והגברה', (30, 30, 34), 'rubik', 900, .86); text(im, (x, y + h * .66, w, h * .32), 'סאונד - תאורה - מסכים', (210, 40, 40), 'rubik', 700, .78)
    x, y, w, h = R['hazard']; q = Image.new('RGBA', (w, h), (250, 200, 20, 255)); e = ImageDraw.Draw(q)
    for k in range(-2, 9): e.polygon([(k * 40, h), (k * 40 + 20, h), (k * 40 + 20 + h, 0), (k * 40 + h, 0)], fill=(200, 26, 26, 255))
    im.paste(q, (x, y))
    text(im, R['train_num'], '7041', (28, 34, 40), 'rubik', 700, .84); text(im, R['heli'], '4X-BLG', (20, 24, 40), 'heebo', 900, .80)
    x, y, w, h = R['cart']; rect('cart', (226, 30, 40), 8); sign(im, (x, y, w, h), 'shufersal', (255, 255, 255), 'שופרסל', 'rubik', 900, .66)
    x, y, w, h = R['cargo']; rect('cargo', (238, 176, 40), 6); text(im, (x, y, w, h), 'שביר', (30, 30, 30), 'rubik', 900, .74)
    x, y, w, h = R['star']; d.ellipse([x + 2, y + 2, x + 70, y + 70], fill=(238, 110, 24, 255))      # invented pulse icon, no organisation emblem
    d.line([(x + 9, y + 38), (x + 24, y + 38), (x + 30, y + 20), (x + 39, y + 54), (x + 46, y + 32), (x + 50, y + 38), (x + 63, y + 38)], fill=(255, 255, 255, 255), width=5, joint='curve')
    x, y, w, h = R['warn']; d.polygon([(x + w / 2, y + 8), (x + w - 8, y + h - 12), (x + 8, y + h - 12)], fill=(250, 200, 20, 255), outline=(20, 20, 20, 255), width=6); text(im, (x + 40, y + 44, 50, 66), '!', (20, 20, 20), 'rubik', 900, .9)
    sign(im, R['bus_logo'], 'dan', (0, 92, 66), 'דן', 'heebo', 900, .86); text(im, R['water_he'], 'משטרה', (255, 255, 255), 'heebo', 900, .86)
    x, y, w, h = R['speaker']; d.rectangle([x, y, x + w - 1, y + h - 1], fill=(16, 16, 17, 255))
    for r_, c_ in ((48, 44), (42, 22), (30, 38), (13, 60)): d.ellipse([x + 53 - r_, y + 53 - r_, x + 53 + r_, y + 53 + r_], fill=(c_, c_, c_ + 2, 255))
    rect('white', (255, 255, 255)); rect('glow', (255, 240, 200))
    if path: im.save(path, 'WEBP', lossless=True, method=6, exact=True)                       # flat artwork: lossless is smaller than quality 90
    if preview:
        b = Image.new('RGBA', im.size, (92, 128, 104, 255)); b.alpha_composite(im); b.convert('RGB').save(preview)
    return im


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '../../game/assets/vehicles/veh_decals.webp')
    build(out, sys.argv[2] if len(sys.argv) > 2 else None); print(out, os.path.getsize(out))
