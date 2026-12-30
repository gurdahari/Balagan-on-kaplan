#!/usr/bin/env python3
"""Pictures of goods, books, posters, paintings and screens for the rooms behind the shop fronts (game/js/world/rooms).
Everything is drawn here; brands, titles and names are invented. Fonts: Google Fonts, SIL OFL 1.1; icons: Material Icons, Apache 2.0.
    python3 tools/rooms/goods.py <folder with the fonts> [folder for the result = game/assets/tex]
writes goods.webp (2048 x 2048) and goods.json: cells = name -> [x, y, w, h] in 1/4096 of the picture, sets = group -> [[name, width, height, depth in cm, main colour], ...]"""
import sys, os, json, math, random, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '../../game/assets/tex'); N = 2048; Q = 3; R = random.Random(12)
FILES = dict(heebo=('Heebo.ttf', 1), rubik=('Rubik.ttf', 1), secular=('SecularOne-Regular.ttf', 0), frank=('FrankRuhlLibre.ttf', 1), bell=('Bellefair-Regular.ttf', 0), assist=('Assistant.ttf', 1), miriam=('MiriamLibre.ttf', 1), kar=('Karantina-Bold.ttf', 0), amatic=('AmaticSC-Bold.ttf', 0), fred=('Fredoka.ttf', 1), var=('VarelaRound-Regular.ttf', 0), suez=('SuezOne-Regular.ttf', 0), solit=('Solitreo-Regular.ttf', 0), gver=('GveretLevin-Regular.ttf', 0), dirt=('RubikDirt-Regular.ttf', 0), bona=('BonaNova-Bold.ttf', 0), icon=('MaterialIconsRound-Regular.otf', 0))
ICON = dict(l.split() for l in open(os.path.join(FD, 'MaterialIconsRound-Regular.codepoints')))
@functools.lru_cache(None)
def font(n, s, w=800):
    f, v = FILES[n]; t = ImageFont.truetype(os.path.join(FD, f), s)
    if v:
        ax = t.get_variation_axes(); vals = [a['default'] for a in ax]
        for i, a in enumerate(ax):
            nm = a['name']; nm = nm.decode() if isinstance(nm, bytes) else nm
            if 'eight' in nm: vals[i] = max(a['minimum'], min(a['maximum'], w))
        t.set_variation_by_axes(vals)
    return t
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) if isinstance(h, str) else tuple(h)
def mix(a, b, k): a, b = rgb(a), rgb(b); return tuple(int(a[i]+(b[i]-a[i])*k) for i in range(3))
def dark(a, k=.7): return mix(a, '#000000', 1-k)
def light(a, k=.4): return mix(a, '#ffffff', k)
def heb(s): return any('֐' <= c <= '׿' for c in s)
class C:
    """one picture, drawn three times as large"""
    def __init__(s, w, h, bg='#ffffff'): s.w, s.h = w, h; s.im = Image.new('RGB', (w*Q, h*Q), rgb(bg)); s.d = ImageDraw.Draw(s.im)
    def box(s, x, y, w, h, c, r=0): s.d.rounded_rectangle([x*Q, y*Q, (x+w)*Q-1, (y+h)*Q-1], r*Q, fill=rgb(c)) if r else s.d.rectangle([x*Q, y*Q, (x+w)*Q-1, (y+h)*Q-1], fill=rgb(c)); return s
    def oval(s, x, y, a, b, c, ln=0): s.d.ellipse([(x-a)*Q, (y-b)*Q, (x+a)*Q, (y+b)*Q], fill=None if ln else rgb(c), outline=rgb(c) if ln else None, width=int(ln*Q)); return s
    def poly(s, p, c): s.d.polygon([(x*Q, y*Q) for x, y in p], fill=rgb(c)); return s
    def line(s, p, c, w=1): s.d.line([(x*Q, y*Q) for x, y in p], fill=rgb(c), width=max(1, int(w*Q)), joint='curve'); return s
    def grad(s, x, y, w, h, a, b, side=False):
        a, b = rgb(a), rgb(b); n = int((w if side else h)*Q)
        for i in range(n):
            k = i/max(1, n-1); c = tuple(int(a[j]+(b[j]-a[j])*k) for j in range(3))
            s.d.line([(x*Q+i, y*Q), (x*Q+i, (y+h)*Q-1)] if side else [(x*Q, y*Q+i), ((x+w)*Q-1, y*Q+i)], fill=c)
        return s
    def ball(s, x, y, r, c, sq=1):
        for i in range(9): k = i/8; s.oval(x-r*.22*k, y-r*.25*k*sq, r*(1-k*.82), r*(1-k*.82)*sq, mix(dark(c, .62), light(c, .35), k**.8))
        return s
    def txt(s, x, y, t, f='heebo', size=20, c='#ffffff', w=800, a='mm', maxw=None, out=None, turn=0, gap=0):
        z = size*Q; F = font(f, int(z), w); kw = dict(direction='rtl', language='he') if heb(t) else {}
        W = s.d.textlength(t, font=F, **kw)
        if maxw and W > maxw*Q: z *= maxw*Q/W; F = font(f, max(4, int(z)), w)
        if turn:
            l, tt, r, b = s.d.textbbox((0, 0), t, font=F, anchor='mm', **kw); im = Image.new('L', (int(r-l)+8, int(b-tt)+8)); ImageDraw.Draw(im).text((im.width/2, im.height/2), t, font=F, fill=255, anchor='mm', **kw); im = im.rotate(turn, expand=True, resample=Image.BICUBIC); s.im.paste(Image.new('RGB', im.size, rgb(c)), (int(x*Q-im.width/2), int(y*Q-im.height/2)), im); return s
        s.d.text((x*Q, y*Q), t, font=F, fill=rgb(c), anchor=a, stroke_width=int((out or (0, 0))[0]*Q), stroke_fill=rgb(out[1]) if out else None, **kw); return s
    def icon(s, x, y, n, size, c, turn=0): return s.txt(x, y, chr(int(ICON[n], 16)), 'icon', size, c, turn=turn)
    def lines(s, x, y, w, n, c, gap=3, t=1, rag=True):
        for i in range(n): v = w*(R.uniform(.55, 1) if rag else 1); s.box(x+w-v, y+i*gap, v, t, c)
        return s
    def noise(s, k=6):
        im = Image.effect_noise(s.im.size, k*2.2).convert('RGB'); s.im = Image.blend(s.im, Image.composite(im, s.im, Image.new('L', s.im.size, 255)), .035); s.d = ImageDraw.Draw(s.im); return s
    def done(s): return s.im.resize((s.w, s.h), Image.LANCZOS)
cells, sets, items = {}, {}, []
def add(group, name, c, cm=None, col=None):
    im = c.done(); items.append((name, im)); col = col or '#%02x%02x%02x' % im.resize((1, 1), Image.BOX).getpixel((0, 0)); sets.setdefault(group, []).append([name, *(cm or [0, 0, 0]), col])
def warn(c, x, y, n=1, r=5):
    """red marks for much sugar, salt or fat, as on every packet in Israel"""
    for i in range(n): X = x-i*(r*2+1.5); c.oval(X, y, r, r, '#ffffff'); c.oval(X, y, r-.6, r-.6, '#c8202a'); c.box(X-r*.45, y-r*.35, r*.9, r*.28, '#ffffff'); c.box(X-r*.3, y+r*.15, r*.6, r*.28, '#ffffff')
    return c
def leaf(c, x, y, l, a, col): 
    dx, dy = math.cos(a), math.sin(a); p = [(x+dx*l*t-dy*l*.26*math.sin(t*math.pi)*sg, y+dy*l*t+dx*l*.26*math.sin(t*math.pi)*sg) for sg, tt in ((1, range(0, 11)), (-1, range(10, -1, -1))) for t in [q/10 for q in tt]]; c.poly(p, col); c.line([(x, y), (x+dx*l*.95, y+dy*l*.95)], dark(col, .75), .6); return c
def art(c, what, x, y, r):
    """small still life in the middle of a packet"""
    if what == 'wheat':
        for k in (-1, 0, 1):
            for i in range(6): a = -math.pi/2+k*.32; px, py = x+math.cos(a)*r*(.2+i*.17), y+r*.7+math.sin(a)*r*(.2+i*.22); leaf(c, px, py, r*.36, a-.6, '#d9a441'); leaf(c, px, py, r*.36, a+.6, '#e8bd62')
    elif what == 'corn':
        for i in range(9):
            for j in range(4): c.ball(x-r*.33+j*r*.22, y-r*.75+i*r*.18, r*.13, '#f2c02e')
        leaf(c, x-r*.1, y+r*.95, r*1.3, -2.1, '#5f8f35'); leaf(c, x+r*.1, y+r*.95, r*1.3, -1.0, '#74a843')
    elif what == 'choc':
        for i in range(3):
            for j in range(3): X, Y = x+(j-1)*r*.52+(i-1)*r*.12, y+(i-1)*r*.46; c.box(X-r*.24, Y-r*.2, r*.48, r*.4, '#3b1d10', r*.05); c.box(X-r*.18, Y-r*.15, r*.36, r*.26, '#5a2e1a', r*.05)
    elif what == 'berry':
        for a, b in ((-.45, .1), (.45, .15), (0, -.35), (0, .5)): c.ball(x+a*r, y+b*r, r*.42, '#cf2032'); leaf(c, x+a*r, y+b*r-r*.34, r*.26, -.6, '#4c8a35'); leaf(c, x+a*r, y+b*r-r*.34, r*.26, -2.5, '#4c8a35')
    elif what == 'milk':
        c.poly([(x-r*.34, y-r*.5), (x+r*.34, y-r*.5), (x+r*.26, y+r*.75), (x-r*.26, y+r*.75)], '#ffffff'); c.poly([(x-r*.3, y-r*.2), (x+r*.3, y-r*.2), (x+r*.25, y+r*.72), (x-r*.25, y+r*.72)], '#eef1f4'); c.line([(x-r*.34, y-r*.5), (x-r*.26, y+r*.75), (x+r*.26, y+r*.75), (x+r*.34, y-r*.5)], '#a9bccb', .8)
    elif what == 'cow':
        for a, b, k in ((-.6, -.4, .4), (.5, -.55, .3), (.2, .3, .45), (-.55, .6, .28), (.75, .55, .22)): c.oval(x+a*r, y+b*r, r*k, r*k*.72, '#22252a')
    elif what == 'nut':
        for a, b in ((-.4, .1), (.35, -.1), (0, .5), (.1, -.5)): c.ball(x+a*r-r*.16, y+b*r, r*.24, '#c88b4a'); c.ball(x+a*r+r*.16, y+b*r, r*.24, '#c88b4a')
    elif what == 'crisp':
        for a, b, k in ((-.45, -.2, .1), (.3, -.45, .5), (.45, .2, -.3), (-.25, .45, .2), (.05, 0, 0)): c.oval(x+a*r, y+b*r, r*.46, r*.33, '#d9962e'); c.oval(x+a*r-r*.03, y+b*r-r*.04, r*.41, r*.28, '#f4c65a'); c.oval(x+a*r-r*.1, y+b*r-r*.06, r*.1, r*.05, '#e0a23a')
    elif what == 'tom': c.ball(x-r*.3, y+r*.1, r*.55, '#d4271f'); c.ball(x+r*.45, y+r*.25, r*.42, '#e03a28'); [leaf(c, x-r*.3, y-r*.38, r*.34, a, '#4b8b33') for a in (-.3, .6, 2.4, 3.4)]
    elif what == 'lemon': c.ball(x-r*.2, y, r*.6, '#f3cf2e', .82); c.oval(x+r*.45, y+r*.25, r*.4, r*.4, '#f1c62a'); c.oval(x+r*.45, y+r*.25, r*.34, r*.34, '#fbf3c0'); [c.line([(x+r*.45, y+r*.25), (x+r*.45+math.cos(a)*r*.31, y+r*.25+math.sin(a)*r*.31)], '#eec83a', .7) for a in [i*math.pi/4 for i in range(8)]]; leaf(c, x-r*.1, y-r*.5, r*.5, -.5, '#4f8f36')
    elif what == 'orange': c.ball(x-r*.25, y, r*.62, '#f08a1d'); c.oval(x+r*.45, y+r*.2, r*.45, r*.45, '#ee8418'); c.oval(x+r*.45, y+r*.2, r*.39, r*.39, '#ffd9a0'); c.oval(x+r*.45, y+r*.2, r*.35, r*.35, '#f79a30'); [c.line([(x+r*.45, y+r*.2), (x+r*.45+math.cos(a)*r*.36, y+r*.2+math.sin(a)*r*.36)], '#ffe3b8', .8) for a in [i*math.pi/4 for i in range(8)]]; leaf(c, x-r*.2, y-r*.55, r*.5, -.6, '#4f8f36')
    elif what == 'grape':
        for i in range(4):
            for j in range(4-i): c.ball(x+(j-(3-i)/2)*r*.42, y-r*.5+i*r*.36, r*.25, '#5b2a6e')
        leaf(c, x, y-r*.6, r*.6, -.7, '#5c9a3e')
    elif what == 'apple': c.ball(x, y+r*.05, r*.68, '#7db32f'); c.line([(x, y-r*.5), (x+r*.12, y-r*.85)], '#5a3a1e', 1.4); leaf(c, x+r*.1, y-r*.7, r*.5, -.3, '#4f8f36')
    elif what == 'peach': c.ball(x-r*.2, y, r*.62, '#f0914a'); c.ball(x+r*.45, y+r*.25, r*.42, '#f3a55e'); leaf(c, x-r*.1, y-r*.55, r*.5, -.4, '#4f8f36')
    elif what == 'bean':
        for a, b, k in ((-.45, -.15, .5), (.35, -.35, -.4), (.1, .35, .2), (-.35, .6, -.6), (.65, .35, .8)): X, Y = x+a*r, y+b*r; c.oval(X, Y, r*.3, r*.21, '#4a2816'); c.oval(X-r*.03, Y-r*.03, r*.24, r*.15, '#6b3d23'); c.line([(X-r*.24, Y+r*.03*k), (X, Y-r*.03), (X+r*.24, Y+r*.04*k)], '#2d160b', 1)
    elif what == 'mint': [leaf(c, x, y+r*.3, r*.85, a, col) for a, col in ((-2.5, '#3f8f4d'), (-.6, '#4aa35a'), (-1.57, '#5cb86c'), (-2.05, '#3c8849'), (-1.1, '#46994f'))]
    elif what == 'olive': [(c.ball(x+a*r, y+b*r, r*.3, k), c.oval(x+a*r+r*.1, y+b*r-r*.1, r*.07, r*.07, '#c33a28')) for a, b, k in ((-.45, 0, '#7f8f33'), (.2, -.3, '#8d9c3c'), (.35, .4, '#6d7d2c'), (-.2, .55, '#7f8f33'))]; leaf(c, x-r*.2, y-r*.4, r*.8, -.4, '#5b7a3e')
    elif what == 'fish': c.oval(x-r*.1, y, r*.72, r*.34, '#7f9fb3'); c.oval(x-r*.1, y+r*.1, r*.62, r*.2, '#dbe6ec'); c.poly([(x+r*.5, y), (x+r*.95, y-r*.35), (x+r*.95, y+r*.35)], '#6f90a6'); c.oval(x-r*.55, y-r*.06, r*.06, r*.06, '#16202a')
    elif what == 'pea': [c.ball(x+a*r, y+b*r, r*.24, '#7fb43c') for a, b in ((-.5, .1), (-.1, -.2), (.3, .1), (.65, -.15), (.05, .4), (-.35, .55), (.5, .5))]
    elif what == 'chick': [c.ball(x+a*r, y+b*r, r*.27, '#e2bd78') for a, b in ((-.5, 0), (0, -.25), (.45, 0), (-.2, .4), (.25, .5), (.7, .45))]
    elif what == 'rice': [c.oval(x+R.uniform(-.8, .8)*r, y+R.uniform(-.5, .6)*r, r*.13, r*.045, '#fffdf4') for _ in range(60)]
    elif what == 'onion': [(c.oval(x+a*r, y+b*r, r*.36, r*.36, '#e9b566', r*.13)) for a, b in ((-.4, 0), (.35, -.25), (.2, .45))]
    elif what == 'pret': [(c.oval(x+a*r, y+b*r, r*.3, r*.24, '#a5602a', r*.12), c.oval(x+a*r-r*.05, y+b*r-r*.03, r*.3, r*.24, '#c98142', r*.05)) for a, b in ((-.45, -.1), (.35, -.3), (.05, .4), (.65, .35))]
    elif what == 'bub': [c.oval(x+R.uniform(-.9, .9)*r, y+R.uniform(-.9, .9)*r, k, k, '#ffffff', .6) for k in [R.uniform(1, r*.22) for _ in range(16)]]
    elif what == 'star':
        for a, b, k in ((0, 0, .8), (-.7, -.5, .3), (.7, .5, .3), (.65, -.55, .24)): c.poly([(x+a*r+math.sin(i*math.pi/5)*r*k*(1 if i%2 == 0 else .45), y+b*r-math.cos(i*math.pi/5)*r*k*(1 if i%2 == 0 else .45)) for i in range(10)], '#ffd84a')
    elif what == 'paw': c.oval(x, y+r*.25, r*.42, r*.34, '#ffffff'); [c.oval(x+a*r, y+b*r, r*.17, r*.22, '#ffffff') for a, b in ((-.52, -.1), (-.2, -.42), (.2, .42-.84), (.52, -.1))]
    elif what == 'drop': c.poly([(x, y-r*.9), (x+r*.5, y+r*.1), (x-r*.5, y+r*.1)], '#ffffff'); c.oval(x, y+r*.2, r*.53, r*.53, '#ffffff')
    elif what == 'sun': [c.poly([(x+math.cos(a)*r*1.1, y+math.sin(a)*r*1.1), (x+math.cos(a+.16)*r*.6, y+math.sin(a+.16)*r*.6), (x+math.cos(a-.16)*r*.6, y+math.sin(a-.16)*r*.6)], '#ffd23e') for a in [i*math.pi/6 for i in range(12)]]; c.ball(x, y, r*.55, '#ffc62e')
    elif what == 'egg': [c.ball(x+a*r, y+b*r, r*.34, '#e3b98c', 1.2) for a, b in ((-.42, .1), (.36, .1), (0, -.2))]
    return c
# ---------------------------------------------------------------- food packets
for i, (n, sub, what, a, b, f) in enumerate([('כוכבי דבש', 'דגני בוקר עם דבש', 'star', '#f0a21e', '#d9701a', 'fred'), ('טבעות שוקו', 'טעם שהופך את החלב', 'choc', '#5a2a18', '#8c4a24', 'fred'), ('פתיתי תירס', 'פשוט, פריך, צהוב', 'corn', '#f7e7b8', '#f0c44a', 'secular'), ('גרנולה של שבת', 'אגוזים · צימוקים · דבש', 'nut', '#efe4d2', '#cfae82', 'bell'), ('שיבולת שועל', 'דקה · 100% מלאה', 'wheat', '#2f6a4a', '#1d4632', 'frank'), ('מוזלי הרים', 'בלי תוספת סוכר', 'berry', '#b9d3df', '#4d7f9c', 'assist'), ('פצפוצי אורז', 'קלי קלות', 'rice', '#c43e3a', '#8f1f28', 'rubik'), ('כדורי קקאו', 'כולל הפתעה בקופסה', 'choc', '#2b6cb8', '#173f7d', 'fred')]):
    c = C(112, 172); c.grad(0, 0, 112, 172, a, b); lt = sum(rgb(a)) > 480; t = '#4a2712' if lt else '#ffffff'; c.oval(56, 128, 48, 34, light(b, .25)); c.oval(56, 122, 40, 25, '#fffaf0'); art(c, what, 56, 118, 24); c.box(0, 0, 112, 11, dark(b, .8)); c.txt(56, 6, 'טעמון', 'heebo', 8, '#ffffff', 700); c.txt(56, 40, n, f, 34, t, 800, maxw=100); c.txt(56, 62, sub, 'heebo', 9, t, 500, maxw=98); c.box(6, 157, 34, 9, '#ffffff', 2); c.txt(23, 161.5, '500 גרם', 'heebo', 7, '#333333', 700); warn(c, 102, 160, [1, 1, 0, 1, 0, 0, 1, 2][i]); add('cereal', 'cer%d' % i, c, [19, 29, 7])
for i, (n, sub, what, a, b, f, cm) in enumerate([('סוכר לבן', '1 ק"ג', None, '#ffffff', '#2f63ad', 'secular', [9, 15, 7]), ('קמח לבן', 'מנופה · 1 ק"ג', 'wheat', '#fbf6ea', '#c9402e', 'frank', [10, 16, 7]), ('אורז בסמטי', 'ארוך וריחני', 'rice', '#1f5f56', '#d8b25a', 'suez', [13, 20, 6]), ('פתיתים אפויים', 'כמו בגן', 'star', '#e2572b', '#ffd86a', 'fred', [13, 20, 5]), ('פנה', 'חיטת דורום', None, '#1b3f8b', '#f2d06b', 'rubik', [14, 24, 6]), ('ספגטי 5', 'מוכן ב־8 דקות', 'tom', '#17468f', '#e23b2e', 'rubik', [9, 27, 4]), ('עדשים כתומות', '500 גרם', 'chick', '#f2efe6', '#d9702c', 'assist', [12, 17, 5]), ('קפה שחור', 'טחון דק · עם הל', 'bean', '#1b1614', '#c79a4a', 'suez', [9, 14, 6]), ('קפה נמס', 'מיובש בהקפאה', 'bean', '#6a1c1a', '#e8c98a', 'frank', [9, 15, 7]), ('קקאו', '22% שומן', 'choc', '#7a4322', '#f3dcb7', 'bell', [9, 13, 6]), ('בורגול', 'גס', 'wheat', '#e9dcc0', '#7c5a2c', 'miriam', [12, 17, 5]), ('פירורי לחם', 'זהובים', 'wheat', '#f4c64c', '#8d3f1c', 'secular', [12, 18, 5]), ('חומוס יבש', 'גרגר ענק', 'chick', '#efe8d6', '#3c6b3f', 'suez', [12, 17, 5]), ('מלח גס', 'לבישול ולבשר', None, '#0f7aa6', '#ffffff', 'heebo', [9, 15, 6])]):
    c = C(88, 128, a); lt = sum(rgb(a)) > 480; t = '#1d1a18' if lt else '#ffffff'
    if i in (0, 13): c.poly([(0, 46), (88, 28), (88, 84), (0, 102)], b); c.txt(44, 65, n, f, 25, '#ffffff' if i == 0 else '#0f5f86', 800, maxw=80, out=None); c.txt(44, 112, sub, 'heebo', 10, t, 700, maxw=78)
    else:
        c.box(0, 0, 88, 40, b if i%2 else dark(a, .82)); c.box(0, 40, 88, 2, light(b, .3)); tt = '#ffffff' if sum(rgb(b if i%2 else dark(a, .82))) < 480 else '#241a14'; c.txt(44, 21, n, f, 24, tt, 800, maxw=80); c.txt(44, 51, sub, 'heebo', 9, t, 600, maxw=78)
        if i == 4: c.box(14, 62, 60, 50, '#0f2c66', 5); [c.box(18+R.uniform(0, 44), 66+R.uniform(0, 38), 13, 4, mix('#e3b04a', '#f6dc98', R.random()), 2) for _ in range(34)]
        elif i == 5: c.box(34, 60, 20, 62, '#0f2c66', 4); [c.line([(37+j*1.8, 62), (37+j*1.8, 120)], '#f0cf7c' if j%2 else '#dcae52', 1.4) for j in range(9)]; 
        else: c.oval(44, 88, 34, 29, light(a, .35) if lt else light(a, .16)); art(c, what, 44, 87, 22)
    c.txt(80, 122, 'שדה', 'gver', 9, t, a='rm'); add('dry', 'dry%d' % i, c, cm)
for i, (n, what, a, b) in enumerate([('טונה בשמן זית', 'fish', '#0f4c8a', '#f0c23c'), ('תירס מתוק', 'corn', '#2c7a3f', '#ffe27a'), ('גרגירי חומוס', 'chick', '#c9562a', '#fff2d8'), ('רסק עגבניות', 'tom', '#b3201f', '#ffffff'), ('שעועית ברוטב', 'pea', '#7a1f2b', '#f7d9a8'), ('מלפפון חמוץ', 'olive', '#3c6e2f', '#ffffff'), ('זיתים טבעות', 'olive', '#23301c', '#d8c36a'), ('אפונה וגזר', 'pea', '#e8892b', '#2f5c2a'), ('פול מדמס', 'bean', '#8a5a2b', '#fff0cf'), ('אננס פרוס', 'sun', '#f5c933', '#1e6a4d')]):
    c = C(168, 72, a); c.box(0, 0, 168, 9, b); c.box(0, 63, 168, 9, b)
    for X in (42, 126): c.oval(X-24, 36, 16, 20, light(a, .75)); art(c, what, X-24, 36, 13); c.txt(X+14, 29, n.split(' ')[0], 'secular', 17, '#ffffff', maxw=44); c.txt(X+14, 46, ' '.join(n.split(' ')[1:]) or 'במים', 'heebo', 11, light(b, .2) if sum(rgb(b)) > 300 else '#ffffff', 700, maxw=44)
    add('can', 'can%d' % i, c, [7.4, 10.8, 7.4], a)
# ---------------------------------------------------------------- drinks
for i, (n, a, b, t, f) in enumerate([('קולה', '#8e1218', '#4a070b', '#ffffff', 'fred'), ('קולה זירו', '#161616', '#3a3a3a', '#ff5046', 'fred'), ('תפוזים', '#f28a1c', '#d8620f', '#fff6dc', 'secular'), ('לימון נענע', '#cfe04a', '#4f9a43', '#1b4a2a', 'var'), ('סודה', '#e8f1f6', '#8fb7d0', '#124a78', 'heebo'), ('אנרגיה', '#12131a', '#2a1f5c', '#a8ff3c', 'kar'), ('תות בננה', '#e0486c', '#f6c94c', '#ffffff', 'fred'), ('בירה בהירה', '#e8d9a8', '#b98a2c', '#5a1b12', 'suez'), ('בירה כהה', '#3a1d12', '#7a4a22', '#f0d49a', 'suez'), ('סיידר תפוחים', '#dfe9b0', '#6d9a34', '#254a1c', 'gver')]):
    c = C(128, 84); c.grad(0, 0, 128, 84, a, b)
    for X in (32, 96):
        c.poly([(X-32, 70), (X+32, 50), (X+32, 58), (X-32, 78)], light(b, .3)); art(c, 'bub', X, 40, 26) if i in (0, 1, 4, 5) else None
        if ' ' in n: p, q = n.split(' ', 1); c.txt(X, 30, p, f, 22, t, maxw=52); c.txt(X, 50, q, f, 18, t, maxw=50)
        else: c.txt(X, 40, n, f, 27, t, maxw=54)
        warn(c, X+24, 76, 1 if i in (0, 2, 6) else 0, 4); c.txt(X-18, 77, '330 מ"ל', 'heebo', 6, t, 600)
    add('soda', 'soda%d' % i, c, [6.6, 11.5, 6.6], a)
for i, (n, a, b, t, liq) in enumerate([('מעיין הסלע', '#d9ecf7', '#2f86c4', '#0d4d86', '#cfe6f2'), ('מים מהגליל', '#1f6fb0', '#8fd0ee', '#ffffff', '#cfe6f2'), ('סודה חזקה', '#ffffff', '#1f5ea8', '#1f5ea8', '#d8e9f2'), ('קולה', '#a3151b', '#6a0a10', '#ffffff', '#2a100a'), ('לימונענע', '#d8e65a', '#5fa544', '#1f4d28', '#e6e88a'), ('תפוזים', '#f08c1e', '#d9640f', '#fff4d8', '#f2a22e'), ('ענבים', '#5b2a6e', '#8c4aa3', '#ffffff', '#4a1f4e'), ('תפוחים', '#a7c94a', '#5f8f2c', '#ffffff', '#d8b44a'), ('תה קר אפרסק', '#f2b27a', '#d9743a', '#5a230f', '#b5651e'), ('שוקו קר', '#5b3320', '#8a5432', '#ffe7c4', '#6b4128')]):
    c = C(144, 48); c.grad(0, 0, 144, 48, a, b)
    for X in (36, 108): c.txt(X, 20, n, 'secular' if i%2 else 'fred', 20, t, maxw=62); c.txt(X, 37, 'בקבוק 1.5 ליטר', 'heebo', 7.5, t, 600)
    c.box(0, 0, 144, 2, light(b, .4)); c.box(0, 46, 144, 2, dark(b, .8)); add('pet', 'pet%d' % i, c, [8.6, 31, 8.6], liq)
for i, (n, sub, bg, t, f, cm, col) in enumerate([('כרם רוח', 'קברנה סוביניון 2023', '#f3ecda', '#5a1420', 'bell', 1, '#1c2a1c'), ('שבעה סלעים', 'בלנד אדום 2024', '#1d1b1a', '#d8b56a', 'frank', 1, '#171d16'), ('גבעת אורן', 'שרדונה 2025', '#ffffff', '#6a7a2f', 'bell', 1, '#8b8c3a'), ('יקב הסמטה', 'רוזה', '#f7d7d0', '#a63a52', 'gver', 1, '#e9a08e'), ('לילה לבן', 'סוביניון בלאן', '#dfe8ea', '#29495a', 'miriam', 1, '#9aa65a'), ('הדוד מהכרם', 'שיראז 2022', '#a33b26', '#fbe6c2', 'suez', 1, '#20160f'), ('בועות', 'יין מבעבע', '#e9d28a', '#2b2413', 'bona', 1, '#1e3a22'), ('ערק הנמל', 'אניס · 700 מ"ל', '#ffffff', '#1f5aa3', 'secular', 2, '#e9f0f2'), ('וודקה צפון', '40%', '#dff0fb', '#0f3c73', 'heebo', 2, '#eaf3f8'), ("ג'ין שוק", 'עשבי תיבול והדרים', '#173f35', '#e8d9a0', 'bell', 2, '#bfe0d2'), ('וויסקי חבית', 'עץ אלון · 12', '#ead7ae', '#5a2f12', 'frank', 2, '#b5651e'), ('רום איים', 'כהה', '#2b1a10', '#f0b04a', 'kar', 2, '#6a3312'), ('אפריטיבו', 'מר־מתוק', '#e2401f', '#fff0d8', 'suez', 2, '#d9401c'), ('טקילה אגבה', '100%', '#f6f0d8', '#2c7a5a', 'dirt', 2, '#e8d28a')]):
    c = C(68, 80, bg); c.box(3, 3, 62, 74, t, 1).box(4, 4, 60, 72, bg, 1); c.txt(34, 25, n, f, 17, t, 700, maxw=56); c.box(20, 38, 28, .8, t); c.txt(34, 47, sub, 'heebo', 7.5, t, 500, maxw=56)
    if i%3 == 0: leaf(c, 34, 72, 16, -1.2, t); leaf(c, 34, 72, 16, -1.95, t)
    elif i%3 == 1: c.oval(34, 63, 8, 8, t, 1); c.oval(34, 63, 4, 4, t)
    else: c.poly([(20, 71), (30, 57), (36, 65), (42, 54), (52, 71)], t)
    add('wine' if cm == 1 else 'spirit', 'lab%d' % i, c, [7.6, 31, 7.6] if cm == 1 else [8, 28, 8], col)
for i, (n, sub, bg, t, f, col) in enumerate([('השכונתית', "לאגר · חצי ליטר", '#f2e3b3', '#9a2417', 'suez', '#5a2c10'), ('גג ומרפסת', 'אייל בהיר', '#1f5a6e', '#ffe9b0', 'gver', '#4a240e'), ('זנב הכלב', 'אינדיה פייל אייל', '#f07a2a', '#1d1712', 'kar', '#4a240e'), ('חמסין', 'חיטה', '#f7d44a', '#c0392b', 'dirt', '#6a3a14')]):
    c = C(64, 64, bg); c.oval(32, 32, 30, 30, t, 1.4); c.txt(32, 27, n, f, 16, t, maxw=50); c.txt(32, 42, sub, 'heebo', 7, t, 600, maxw=44); add('beer', 'beer%d' % i, c, [6.4, 23, 6.4], col)
# ---------------------------------------------------------------- the fridge
for i, (n, sub, what, a, b) in enumerate([('חלב', '3% שומן', 'cow', '#ffffff', '#2167b5'), ('חלב', '1% שומן', 'cow', '#ffffff', '#3aa0d8'), ('שיבולת שועל', 'משקה', 'wheat', '#efe3c8', '#8a6a2f'), ('סויה', 'משקה · ללא סוכר', 'pea', '#e3efd8', '#4a8a3a'), ('שקדים', 'משקה', 'nut', '#f5ead8', '#b5713a'), ('שוקו', 'לכל הגילים', 'choc', '#7a4728', '#f3d9b0'), ('אייס קפה', 'קר וחזק', 'bean', '#c9a57c', '#3a2114')]):
    c = C(64, 134, a); c.box(0, 0, 64, 22, b); c.txt(32, 11, 'רפת 7' if i < 2 else 'בוקר טוב', 'secular', 12, '#ffffff' if sum(rgb(b)) < 520 else '#3a2114', maxw=54); art(c, what, 32, 100, 24); lt = sum(rgb(a)) > 480; c.txt(32, 44, n, 'fred', 26, b if lt else '#ffffff', maxw=58); c.txt(32, 64, sub, 'heebo', 9, dark(b, .8) if lt else '#ffe9cf', 700, maxw=56); c.txt(32, 128, '1 ליטר', 'heebo', 7, dark(b, .7) if lt else '#ffffff', 700); add('carton', 'mil%d' % i, c, [7.2, 21, 7.2], a)
for i, (n, sub, a, b, t) in enumerate([("קוטג'", '5%', '#1f7a3c', '#ffffff', '#ffffff'), ('גבינה לבנה', '5%', '#ffffff', '#1f63b0', '#1f4f96'), ('שמנת חמוצה', '15%', '#d8342c', '#ffffff', '#ffffff'), ('יוגורט', 'עיזים', '#e9e2d0', '#6a8f3c', '#3d5a22'), ('חומוס', 'עם צנובר', '#e6bb6a', '#7a3d14', '#4a220a'), ('סלט חצילים', 'במיונז', '#6a3a7a', '#f0dcf2', '#ffffff'), ('טחינה', 'מוכנה', '#efe2c4', '#3a6b4a', '#2f5a3c'), ('סלט טורקי', 'חריף', '#c0301c', '#ffd76a', '#ffffff'), ('מעדן שוקולד', 'עם קצפת', '#4a2414', '#f2e2cc', '#f7e6cf')]):
    c = C(148, 42, a); c.box(0, 0, 148, 4, b); [(c.txt(X, 19, n, 'secular', 17, t, maxw=62), c.txt(X, 34, sub, 'heebo', 9, t, 700, maxw=60)) for X in (37, 111)]; add('tub', 'tub%d' % i, c, [9.6, 7, 9.6], a)
    if i < 6: d = C(62, 62, a); d.oval(31, 31, 30, 30, light(a, .2)); d.oval(31, 31, 27, 27, a); d.txt(31, 27, n, 'secular', 15, t, maxw=48); d.txt(31, 41, sub, 'heebo', 9, t, 700, maxw=40); add('lid', 'lid%d' % i, d, [9.6, 9.6, 0], a)
# ---------------------------------------------------------------- snacks and sweets
for i, (n, sub, what, a, b, f, w) in enumerate([("צ'יפס דק דק", 'מלח ים', 'crisp', '#d9252a', '#f7c43a', 'fred', 2), ('טבעות בצל', 'פריכות במיוחד', 'onion', '#2f7f3f', '#f3e08a', 'fred', 1), ('חטיף בוטנים', 'נמס בפה', 'nut', '#f5a21c', '#c23a1d', 'secular', 1), ('בייגלה שטוח', 'שומשום', 'pret', '#1d4f94', '#f0dcae', 'rubik', 1), ('פופקורן', 'קולנוע', 'crisp', '#c21f3a', '#ffffff', 'kar', 1), ("נאצ'וס", 'חריף אש', 'crisp', '#1b1b1f', '#ff7a1a', 'dirt', 2), ('גרעינים שחורים', 'קלויים עם מלח', 'bean', '#e9e4d6', '#2a2a2a', 'suez', 1), ('בוטנים קלויים', '200 גרם', 'nut', '#8a4a1f', '#f5d79a', 'suez', 0), ('עוגיות שוקולד', 'צ׳אנקים גדולים', 'choc', '#3d5fa8', '#f2d3a0', 'fred', 2), ('קרקר דק', 'זעתר', 'wheat', '#5a7a3a', '#f2ead0', 'assist', 0), ('סוכריות גומי', 'חמוץ־מתוק', 'star', '#d63d8a', '#ffe14a', 'fred', 1), ('מרשמלו', 'למדורה', 'drop', '#7ac0e0', '#ffffff', 'var', 1)]):
    c = C(104, 142); c.grad(0, 0, 104, 142, light(a, .12), dark(a, .82)); c.poly([(0, 26), (104, 12), (104, 64), (0, 78)], b); art(c, what, 52, 101, 27); tt = '#ffffff' if sum(rgb(b)) < 430 else dark(a, .75); c.txt(52, 45, n, f, 28, tt, 800, maxw=92, turn=7.7); c.txt(52, 74, sub, 'heebo', 9.5, '#ffffff' if sum(rgb(a)) < 560 else '#222222', 700, maxw=84); c.box(0, 0, 104, 6, dark(a, .6)); c.box(0, 136, 104, 6, dark(a, .6)); [c.line([(x, 0), (x, 6)], light(a, .3), .4) or c.line([(x, 136), (x, 142)], light(a, .3), .4) for x in range(2, 104, 3)]; warn(c, 96, 128, w); add('snack', 'snk%d' % i, c, [18, 25, 7], a)
for i, (n, sub, a, b, f) in enumerate([('שוקולד חלב', '100 גרם', '#6a2a8a', '#ffffff', 'secular'), ('שוקולד מריר', '72%', '#201815', '#d8a84a', 'bell'), ('נוגטון', 'אגוזי לוז', '#c43a24', '#ffe6a8', 'fred'), ('וופל לימון', 'שכבות', '#f3d63a', '#2f6a3a', 'rubik'), ('קרמל מלוח', 'חטיף', '#d8863a', '#3a1c0f', 'kar'), ('חטיף תמרים', 'בלי תוספת סוכר', '#3f6b46', '#f2e7c8', 'assist'), ('טבלה לבנה', 'עם פצפוצים', '#efe6d4', '#b23a4a', 'fred'), ('אנרג׳י בר', 'בוטנים ושוקולד', '#123f7a', '#ffb020', 'heebo'), ('וופל קקאו', 'כפול', '#3a1f14', '#ff8a5a', 'rubik'), ('מנטה', 'מריר עם מנטה', '#0f5a4a', '#cdeee0', 'var')]):
    c = C(112, 50, a); c.poly([(0, 34), (112, 22), (112, 50), (0, 50)], mix(a, b, .22)); c.txt(56, 21, n, f, 23, b, 800, maxw=100); c.txt(56, 40, sub, 'heebo', 9, light(b, .2), 700, maxw=96); add('bar', 'bar%d' % i, c, [15, 6.6, 1.4], a)
for i, (n, a, b) in enumerate([('מסטיק מנטה', '#1d8a6a', '#ffffff'), ('מסטיק תות', '#d63a5a', '#fff0d8'), ('סוכריות יוגורט', '#5a86c4', '#ffffff'), ('מציתים', '#2a2a2a', '#ffb020'), ('סוללות AA', '#1b1b1b', '#e8a020'), ('גפרורים', '#c23a24', '#fff2d0'), ('טישו כיס', '#a9d3ea', '#1f5a8a'), ('פלסטרים', '#f0d2b4', '#a33a2a')]):
    c = C(62, 44, a); c.box(0, 32, 62, 12, dark(a, .8)); c.txt(31, 18, n, 'secular', 15, b, maxw=56); c.txt(31, 38, 'נחמד', 'heebo', 7, b, 700); add('small', 'sml%d' % i, c, [8, 5.4, 2.6], a)
# ---------------------------------------------------------------- household, body, pharmacy, animals
for i, (n, sub, what, a, b, t) in enumerate([('נוזל כלים', 'לימון', 'lemon', '#f2dc3a', '#3f8f3a', '#1f4a2a'), ('מלבין', '4 ליטר', 'drop', '#f4f6f8', '#1f5fa8', '#17457a'), ('מרכך כביסה', 'כותנה לבנה', 'sun', '#8fc3ea', '#ffffff', '#16487a'), ("ג'ל כביסה", 'צבעוניים', 'bub', '#7a2f8f', '#f2c0f0', '#ffffff'), ('מסיר שומנים', 'למטבח', 'star', '#e2521f', '#ffe07a', '#ffffff'), ('ניקוי חלונות', 'בלי פסים', 'bub', '#2aa3cf', '#e2f5fb', '#ffffff'), ('נוזל רצפות', 'אורן', 'mint', '#2f7a4a', '#d9f0c8', '#ffffff'), ('סבון ידיים', 'שקדים', 'nut', '#f0e4d2', '#a8683a', '#6a3d1c')]):
    c = C(72, 124); c.grad(0, 0, 72, 124, a, mix(a, b, .35)); c.oval(36, 84, 27, 25, light(a, .45)); art(c, what, 36, 84, 18); c.txt(36, 26, n.split(' ')[0], 'secular', 20, t, maxw=62); c.txt(36, 44, ' '.join(n.split(' ')[1:]) or 'סמיך', 'secular', 15, t, maxw=62); c.txt(36, 57, sub, 'heebo', 9, t, 700, maxw=60); c.txt(36, 117, 'נקי נקי', 'fred', 9, t); add('clean', 'cln%d' % i, c, [9, 25, 6], a)
for i, (n, sub, a, t, f) in enumerate([('שמפו', 'שיער רגיל', '#f4efe8', '#2a2a2a', 'bell'), ('מרכך', 'שמן ארגן', '#c98a3a', '#ffffff', 'bell'), ('קרם גוף', 'ים המלח', '#2f6f86', '#ffffff', 'assist'), ('קרם הגנה', 'SPF 50', '#f39a1f', '#ffffff', 'rubik'), ('תחליב', 'אלוורה', '#6fa66a', '#ffffff', 'var'), ('סרום לילה', 'ויטמין C', '#3a2a4a', '#f0d9a0', 'bell'), ("ג'ל שיער", 'אחיזה חזקה', '#17181c', '#6ad0ff', 'kar'), ('בושם', 'יסמין של ערב', '#f0c9c4', '#7a2a3a', 'gver')]):
    c = C(50, 104); c.grad(0, 0, 50, 104, light(a, .14), a); c.txt(25, 32, n, f, 15, t, maxw=44); c.box(16, 44, 18, .8, t); c.txt(25, 54, sub, 'heebo', 7.5, t, 600, maxw=42); c.txt(25, 92, 'זוהר', 'gver', 10, t); add('cream', 'crm%d' % i, c, [6, 16, 4.4], a)
for i, (n, sub, a) in enumerate([('פרצטמול', '500 מ"ג · 20 טבליות', '#d9252a'), ('איבופרופן', '200 מ"ג', '#1f6fb5'), ('ויטמין C', '1000', '#f08a1c'), ('ויטמין D', 'טיפות', '#e8b81c'), ('מגנזיום', 'שינה טובה', '#5a3f9a'), ('סירופ שיעול', 'עם דבש', '#8a5a1c'), ('פלסטרים', '40 יחידות', '#d8a078'), ('טיפות עיניים', 'דמעות', '#2aa0a8'), ('מדחום', 'דיגיטלי', '#3f6f9a'), ('משחת כאב', 'שריר ומפרק', '#c23a4a'), ('פרוביוטיקה', '30 כמוסות', '#3f9a5a'), ('נגד אלרגיה', 'לא מרדים', '#7ab03a'), ('כדורי גרון', 'מנטה ולימון', '#2f9a8a'), ('ברזל עדין', '28 כמוסות', '#7a2a2a')]):
    c = C(96, 50, '#ffffff'); c.box(0, 0, 96, 12, a); c.poly([(62, 12), (96, 12), (96, 50), (46, 50)], light(a, .55)); c.txt(40, 25, n, 'heebo', 16, dark(a, .75), 800, maxw=72); c.txt(40, 40, sub, 'heebo', 8, '#555555', 500, maxw=74); c.icon(84, 30, 'add', 16, a); add('med', 'med%d' % i, c, [10.5, 5.6, 3], '#f4f4f4')
for i, (n, sub, a, b) in enumerate([('כלב שמח', 'עוף ואורז · 15 ק"ג', '#c8372d', '#f6d27a'), ('חתול שמנת', 'סלמון', '#2f5f8f', '#f0a08a'), ('גור קטן', 'גזע קטן', '#e8a52a', '#6a3a1c'), ('חול לחתול', 'מתגבש', '#7aa7a0', '#ffffff'), ('זרעים לתוכי', 'תערובת טבעית', '#3f8a4a', '#ffe07a')]):
    c = C(88, 126); c.grad(0, 0, 88, 126, light(a, .15), dark(a, .85)); c.oval(44, 84, 32, 30, b); art(c, 'paw' if i < 3 else 'rice' if i == 3 else 'wheat', 44, 82, 20); c.txt(44, 28, n, 'fred', 24, '#ffffff', maxw=80); c.txt(44, 46, sub, 'heebo', 9, '#ffffff', 700, maxw=78); add('pet_food', 'pfd%d' % i, c, [40, 62, 14], a)
# ---------------------------------------------------------------- books, papers, records
BOOKS = [('הקיץ האחרון ברחוב שלנו', 'נעמה ארד', '#f2b84a', 'frank'), ('מפת הגשם', 'אלון ברק', '#2d4a5e', 'bell'), ('הבלש מרחוב שלמה', 'יורי לנדאו', '#1a1a1a', 'suez'), ('איך להכין קפה ולהישאר בחיים', 'דנה שקד', '#6a3b22', 'heebo'), ('שיחות עם השכנה', 'מירב גל', '#d9705a', 'assist'), ('הים זוכר', 'סאמר חדאד', '#2a7a8c', 'frank'), ('בית עם מרפסת', 'טליה רון', '#e9e0cf', 'miriam'), ('חתול על הגג', 'איתי נבו', '#c94f2e', 'fred'), ('שתיקה בשלושה קולות', 'רות אבני', '#3a3350', 'bell'), ('המטבח של סבתא מזל', '120 מתכונים', '#7f9a3a', 'gver'), ('היסטוריה קצרה של החניה', 'עומר פז', '#d8d2c4', 'secular'), ('אהבה בימי הרכבת הקלה', 'גילי צור', '#b5304a', 'amatic'), ('לישון טוב', "ד\"ר יעל מור", '#23335f', 'assist'), ('שקט, מקליטים', 'שירים', '#efc7bd', 'solit'), ('העיר הלבנה', 'אלבום', '#f7f5ef', 'rubik'), ('מתחילים לרוץ', 'מדריך', '#ff6a2a', 'kar')]
for i, (n, who, a, f) in enumerate(BOOKS):
    c = C(94, 138, a); lt = sum(rgb(a)) > 470; t = '#201a18' if lt else '#fbf4e6'; k = i%6; b = [light(a, .35), dark(a, .7)][lt]
    if k == 0: c.grad(0, 60, 94, 78, a, dark(a, .6)); c.oval(60, 88, 17, 17, '#ffe3a0'); c.poly([(0, 112), (30, 92), (60, 110), (94, 96), (94, 138), (0, 138)], dark(a, .5))
    elif k == 1: [c.line([(x, 58+(x*7)%30), (x-9, 86+(x*7)%30)], b, 1) for x in range(6, 100, 7)]
    elif k == 2: c.poly([(20, 138), (34, 66), (60, 66), (74, 138)], b); c.oval(47, 72, 9, 9, t)
    elif k == 3: c.oval(47, 96, 25, 25, b); c.oval(47, 96, 17, 17, a); c.oval(47, 96, 10, 10, t)
    elif k == 4: [c.box(10+j*19, 118-h, 14, h, [b, t][j%2]) for j, h in enumerate((30, 48, 38, 54))]
    else: [c.line([(0, 80+j*8), (24, 74+j*8), (48, 82+j*8), (72, 75+j*8), (94, 81+j*8)], light(b, .12*j), 2.4) for j in range(7)]
    w = n.split(' '); m = (len(w)+1)//2; L = [n] if len(n) < 9 else [' '.join(w[:m]), ' '.join(w[m:])]
    for j, s in enumerate(L): c.txt(47, 22+j*18, s, f, 18, t, 800, maxw=84)
    c.txt(47, 60 if len(L) > 1 else 44, who, 'heebo', 7.5, t, 500, maxw=80); add('book', 'bok%d' % i, c, [14, 21, 2.4], a)
    s = C(20, 138, a); s.txt(10, 60, n, f, 11, t, 700, turn=90, maxw=104); s.box(3, 122, 14, 1, t); s.oval(10, 130, 3, 3, t); add('spine', 'spi%d' % i, s, [2.6, 21, 14], a)
for i, (n, a, b, L) in enumerate([('עיר לילה', '#d6264a', '#1c1f3a', ['50 ברים חדשים', 'איפה חונים ב־2 בלילה']), ('בית ונוי', '#efe7da', '#6f8f86', ['מרפסת של 3 מטר', 'צבע אחד, שלוש שעות']), ('שולחן', '#f4a72c', '#7a2418', ['חמין של שבת', '12 סלטים לחורף']), ('גלגלים', '#1f4f8f', '#d7dde2', ['אופנוע ראשון', 'חשמלי או לא?']), ('ריצה', '#1c1c1c', '#c8f04a', ['פארק הירקון', 'ברך בלי כאב']), ('תשבצים', '#fff6c8', '#2a2a2a', ['200 חידות', 'רמה: סבא'])]):
    c = C(100, 132, a); lt = sum(rgb(a)) > 470; t = '#1b1b1b' if lt else '#ffffff'; c.box(8, 42, 84, 84, b)
    if i == 5: [c.box(10+(j%10)*8.2, 44+(j//10)*8.2, 7.4, 7.4, '#ffffff' if R.random() < .74 else '#2a2a2a') for j in range(100)]
    elif i == 0: [c.box(12+j*10, 126-h, 8, h, '#0d0f20') for j, h in enumerate((40, 62, 34, 70, 50, 44, 66, 38))]; [c.box(13+R.randint(0, 72), 70+R.randint(0, 52), 2, 2, '#ffd97a') for _ in range(40)]
    elif i == 1: c.box(8, 98, 84, 28, '#b98d62'); c.box(26, 78, 44, 24, '#d8cdbb', 3); c.box(22, 88, 52, 16, '#cbbfaa', 3); c.oval(80, 60, 8, 12, '#4c7a52')
    elif i == 2: c.oval(50, 86, 34, 30, '#f6f1e6'); c.oval(50, 86, 27, 23, '#b5562a'); [c.ball(50+R.uniform(-18, 18), 86+R.uniform(-14, 14), 4, '#d9a24a') for _ in range(14)]
    elif i == 3: c.oval(28, 104, 14, 14, '#20242a', 4); c.oval(74, 104, 14, 14, '#20242a', 4); c.line([(28, 104), (44, 82), (64, 82), (74, 104)], '#c8302a', 5); c.line([(44, 82), (52, 100), (64, 82)], '#c8302a', 4)
    else: c.oval(54, 60, 8, 8, '#1c1c1c'); c.line([(54, 68), (46, 92), (30, 104)], '#1c1c1c', 6); c.line([(46, 92), (60, 104), (56, 122)], '#1c1c1c', 6); c.line([(52, 74), (68, 84)], '#1c1c1c', 5); c.line([(52, 74), (36, 80)], '#1c1c1c', 5)
    c.txt(50, 20, n, 'secular', 30, t, maxw=92); c.box(8, 108, 56, 7, '#ffffff'); c.txt(36, 111.5, L[0], 'heebo', 6.5, '#1b1b1b', 700, maxw=52); c.box(8, 117, 50, 7, a); c.txt(33, 120.5, L[1], 'heebo', 6.5, t, 700, maxw=46); add('mag', 'mag%d' % i, c, [21, 28, .5], a)
for i, (n, h1, h2) in enumerate([('העיתון של היום', 'גשם עד סוף השבוע', 'העירייה: ניקינו את הקולטנים'), ('בעיר', 'מחקר: 4 מתוך 5 מחפשים חניה', 'החמישי מכר את האוטו')]):
    c = C(128, 166, '#efece3'); c.box(6, 5, 116, 24, '#efece3' if i else '#1f3f7a'); c.txt(64, 17, n, 'frank' if i == 0 else 'secular', 25, '#ffffff' if i == 0 else '#b3201f', 900, maxw=108); c.box(6, 31, 116, .8, '#222222'); c.txt(64, 42, h1, 'heebo', 15, '#111111', 900, maxw=114); c.txt(64, 55, h2, 'heebo', 9, '#333333', 600, maxw=112); c.box(50, 64, 72, 46, '#8795a0'); c.grad(50, 64, 72, 28, '#a9b8c4', '#d2d8da'); [c.box(52+j*9, 110-r, 8, r, '#5a6670') for j, r in enumerate((20, 28, 16, 34, 24, 30, 18, 26))]; [c.lines(X, 66 if X < 48 else 114, 38 if X < 48 else 34, 32 if X < 48 else 17, '#8f8c84', 3, .9) for X in (8, 50, 88)]; add('news', 'new%d' % i, c, [28, 37, 1], '#e8e4da')
for i, (n, a, b) in enumerate([('השכן מלמעלה', '#e0562f', '#f7e1b5'), ('לילה בגבעתיים', '#1c2a55', '#f2c14a'), ('עלמה והגלים', '#7fb7b0', '#fff4e0'), ('פסנתר ריק', '#111111', '#e8e8e8'), ('דיסקו סבתא', '#c23a8f', '#ffe34a'), ('רוח דרומית', '#d9b98a', '#6a2f1c')]):
    c = C(92, 92, a)
    if i == 0: [c.oval(46, 54, 34-j*6, 34-j*6, [b, a][j%2]) for j in range(5)]
    elif i == 1: [c.poly([(j*12, 92), (j*12+6, 40+((j*17)%30)), (j*12+12, 92)], b) for j in range(8)]
    elif i == 2: [c.line([(0, 44+j*8), (23, 38+j*8), (46, 46+j*8), (69, 39+j*8), (92, 45+j*8)], b, 1.8) for j in range(6)]
    elif i == 3: [c.box(6+j*8, 38, 7, 44, b) for j in range(10)]; [c.box(11.4+j*8, 38, 4.6, 27, a) for j in range(9) if j not in (2, 6)]
    elif i == 4: [c.oval(46+math.cos(j*.897)*26, 58+math.sin(j*.897)*22, 6, 6, b) for j in range(7)]; c.oval(46, 58, 13, 13, b)
    else: [c.poly([(0, 92), (0, 48+j*11), (40, 36+j*12), (92, 52+j*10), (92, 92)], mix(b, a, .75-j/5)) for j in range(4)]
    c.txt(46, 16, n, ['kar', 'bell', 'gver', 'heebo', 'fred', 'frank'][i], 20, b, 800, maxw=84); add('record', 'rec%d' % i, c, [31, 31, .4], a)
# ---------------------------------------------------------------- posters and paintings
def poster(i, cm=(50, 70)):
    c = C(160, 224); p = i
    if p == 0: c.grad(0, 0, 160, 224, '#1a1a4a', '#d9486a'); c.oval(80, 120, 46, 46, '#ffd27a'); [c.box(0, 124+j*9, 160, 2+j, '#d9486a') for j in range(6)]; c.box(0, 176, 160, 48, '#12122e'); c.txt(80, 40, 'מסיבת גג', 'kar', 58, '#fff2d0', maxw=146); c.txt(80, 193, 'חמישי · 22:00', 'heebo', 17, '#ffd27a', 800); c.txt(80, 211, 'תביאו סוודר', 'heebo', 12, '#ffffff', 500)
    elif p == 1: c.box(0, 0, 160, 224, '#f2e8d5'); c.poly([(20, 176), (80, 60), (140, 176)], '#d9402a'); c.oval(80, 110, 26, 26, '#1b1b1b'); c.box(20, 176, 120, 6, '#1b1b1b'); c.txt(80, 32, 'שלוש אחיות', 'frank', 27, '#1b1b1b', 900, maxw=146); c.txt(80, 198, 'תיאטרון החצר', 'heebo', 14, '#1b1b1b', 700); c.txt(80, 213, 'עד סוף ינואר', 'heebo', 11, '#d9402a', 700)
    elif p == 2: c.grad(0, 0, 160, 224, '#7fc6dc', '#f7e7b0'); [c.line([(0, 150+j*10), (40, 144+j*10), (80, 152+j*10), (120, 145+j*10), (160, 151+j*10)], mix('#1f6f94', '#5fb0c8', j/7), 8) for j in range(8)]; c.oval(118, 60, 20, 20, '#ff8a3a'); c.poly([(52, 150), (60, 74), (72, 150)], '#ffffff'); c.poly([(60, 74), (62, 150), (96, 146)], '#e2452f'); c.txt(80, 28, 'תל אביב', 'secular', 34, '#17405a', maxw=146)
    elif p == 3: c.box(0, 0, 160, 224, '#1b1b1d'); [c.oval(80, 112, 66-j*9, 66-j*9, '#e8c98a', 1.6) for j in range(7)]; c.txt(80, 30, "ערב ג'אז", 'bell', 38, '#e8c98a', maxw=146); c.txt(80, 196, 'כל יום שני · כניסה חופשית', 'heebo', 12, '#ffffff', 600, maxw=146); c.txt(80, 211, 'הברמן מנגן', 'heebo', 10, '#a8a29a', 500)
    elif p == 4: c.box(0, 0, 160, 224, '#ffffff'); c.txt(80, 26, 'חתול אבד', 'heebo', 34, '#111111', 900, maxw=146); c.box(20, 48, 120, 104, '#c9c2b4'); c.oval(80, 118, 34, 30, '#e09a4a'); c.oval(80, 86, 22, 19, '#e09a4a'); c.poly([(62, 76), (64, 56), (76, 70)], '#d0863a'); c.poly([(98, 76), (96, 56), (84, 70)], '#d0863a'); c.oval(72, 85, 3, 4, '#2a3a1c'); c.oval(88, 85, 3, 4, '#2a3a1c'); c.poly([(77, 93), (83, 93), (80, 97)], '#a3483a'); c.txt(80, 170, 'עונה לשם ״מנגו״', 'heebo', 17, '#111111', 700, maxw=140); c.txt(80, 188, 'ראו? תתקשרו, בכל שעה', 'heebo', 12, '#333333', 500, maxw=140); [c.line([(10+j*18, 200), (10+j*18, 224)], '#999999', .5) for j in range(9)]
    elif p == 5: c.box(0, 0, 160, 224, '#e8dfcf'); [c.box(24+j*30, 180-h, 26, h, x) for j, (h, x) in enumerate(((70, '#f7f5ef'), (104, '#ece4d4'), (84, '#f7f5ef'), (120, '#efe8da')))]; [c.box(28+j*30, 180-h+10+k*16, 18, 4, '#6a7f86') for j, h in enumerate((70, 104, 84, 120)) for k in range(int((h-16)/16))]; c.oval(36, 52, 16, 16, '#e4572e'); c.txt(80, 26, 'העיר הלבנה', 'rubik', 24, '#2a2a2a', 800, maxw=140); c.txt(80, 200, 'סיור מודרך · שבת 11:00', 'heebo', 12, '#2a2a2a', 600, maxw=140)
    elif p == 6: c.box(0, 0, 160, 224, '#2f5d50'); [leaf(c, 80, 170, 78, a, x) for a, x in ((-2.6, '#4a8a6a'), (-.5, '#4a8a6a'), (-2.15, '#6fae84'), (-1.0, '#6fae84'), (-1.57, '#9ccf9a'))]; c.txt(80, 30, 'לנשום', 'gver', 44, '#f3ead2', maxw=140); c.txt(80, 194, 'יוגה על הדשא', 'heebo', 15, '#f3ead2', 700); c.txt(80, 210, 'שלישי 7:00 · מתחילים מוזמנים', 'heebo', 10, '#cfe0c8', 500, maxw=146)
    elif p == 7: c.box(0, 0, 160, 224, '#ffd63a'); c.txt(80, 52, 'SALE', 'heebo', 60, '#d6202a', 900, maxw=146); c.txt(80, 104, 'סוף עונה', 'heebo', 34, '#111111', 900, maxw=146); c.oval(80, 164, 42, 42, '#d6202a'); c.txt(80, 158, '50%', 'heebo', 34, '#ffffff', 900); c.txt(80, 182, 'על הפריט השני', 'heebo', 10, '#ffffff', 700); c.txt(80, 215, 'עד גמר המלאי', 'heebo', 9, '#111111', 600)
    elif p == 8: c.grad(0, 0, 160, 224, '#f0c9a0', '#c9684a'); c.oval(80, 100, 38, 48, '#5a2f22'); c.oval(80, 106, 27, 35, '#d9a07a'); c.poly([(30, 224), (52, 150), (108, 150), (130, 224)], '#26364a'); c.box(66, 138, 28, 22, '#c98f6a'); c.oval(70, 104, 3, 2, '#2a1a14'); c.oval(90, 104, 3, 2, '#2a1a14'); c.line([(72, 122), (80, 125), (88, 122)], '#8a3a30', 2); c.txt(80, 24, 'השיער שלך, הסיפור שלך', 'assist', 16, '#3a1c14', 800, maxw=148)
    elif p == 9: c.box(0, 0, 160, 224, '#101214'); c.txt(80, 60, 'עוד', 'kar', 70, '#c8ff3a'); c.txt(80, 118, 'חזרה', 'kar', 70, '#ffffff'); c.txt(80, 170, 'אחת', 'kar', 60, '#c8ff3a'); c.box(30, 200, 100, 3, '#ffffff'); c.oval(26, 201, 7, 7, '#ffffff'); c.oval(134, 201, 7, 7, '#ffffff')
    elif p == 10: c.box(0, 0, 160, 224, '#f6efe2'); [c.ball(80+math.cos(a)*r, 104+math.sin(a)*r*.86, 13, x) for a, r, x in ((0, 0, '#d9442a'), (.6, 32, '#e8a22a'), (1.9, 34, '#6f9a3a'), (3.0, 33, '#7a3a7a'), (4.2, 34, '#d9702a'), (5.4, 34, '#c23a4a'))]; c.txt(80, 28, 'שוק איכרים', 'amatic', 44, '#3a2a1c', maxw=146); c.txt(80, 190, 'שישי בבוקר, עד שנגמר', 'heebo', 13, '#3a2a1c', 600, maxw=144)
    else: c.grad(0, 0, 160, 224, '#0c1a3a', '#2b1a4f'); [c.oval(R.uniform(4, 156), R.uniform(4, 150), .8, .8, '#ffffff') for _ in range(70)]; c.oval(112, 56, 22, 22, '#f3ead0'); c.poly([(0, 224), (0, 170), (40, 140), (74, 172), (112, 130), (160, 176), (160, 224)], '#070d1f'); c.txt(80, 112, 'הסרט האחרון', 'frank', 26, '#ffffff', 900, maxw=146); c.txt(80, 206, 'בכורה בסינמה', 'heebo', 12, '#d8c9f0', 600)
    return c
for i in range(12): add('poster', 'pos%d' % i, poster(i), [50, 70, 0])
def painting(i):
    c = C(186, 146); q = random.Random(70+i)
    if i == 0: c.grad(0, 0, 186, 80, '#8fc0d8', '#f3e2bd'); c.grad(0, 80, 186, 66, '#2f7d9a', '#1b4f6d'); [c.line([(q.uniform(0, 180), y), (q.uniform(20, 186), y)], '#7fc0d0', q.uniform(.5, 2)) for y in range(84, 146, 4)]; c.oval(140, 60, 11, 11, '#ffb25a')
    elif i == 1: c.box(0, 0, 186, 146, '#efe6d6'); [c.box(q.uniform(-10, 150), q.uniform(-10, 110), q.uniform(24, 80), q.uniform(18, 70), x) for x in ('#d9482b', '#23426a', '#e6ad3c', '#8fb2a4', '#1c1c1c', '#e8cdb8')]
    elif i == 2: [c.oval(q.uniform(0, 186), q.uniform(0, 146), q.uniform(8, 34), q.uniform(8, 34), x) for x in ('#2b4c7e', '#567ebb', '#dce0e6', '#1f1f20', '#e0a458', '#c1440e')*5]
    elif i == 3: c.box(0, 0, 186, 146, '#dce7ea'); [(c.box(x, 146-h, w, h, k), [c.box(x+4+j*9, 146-h+8+m*12, 5, 6, '#5a7886') for j in range(int((w-6)/9)) for m in range(int((h-12)/12))]) for x, w, h, k in ((4, 40, 90, '#f4efe3'), (46, 34, 64, '#e9ddc6'), (82, 46, 110, '#faf7ef'), (130, 52, 78, '#eadfca'))]
    elif i == 4: c.box(0, 0, 186, 146, '#f6f3ec'); c.line([(30, 120), (50, 60), (80, 40), (110, 52), (120, 90), (150, 110)], '#141414', 5); c.line([(80, 40), (74, 22), (88, 34), (100, 20), (100, 44)], '#141414', 4); c.line([(120, 90), (160, 70), (166, 40)], '#141414', 4); c.oval(92, 48, 2, 2, '#141414')
    elif i == 5: c.grad(0, 0, 186, 146, '#7a2a1c', '#d9782f'); [c.box(0, y, 186, 7, mix('#d9782f', '#f3c25a', q.random())) for y in range(60, 140, 13)]
    elif i == 6: c.box(0, 0, 186, 146, '#c9d6c2'); c.box(0, 96, 186, 50, '#8a6a4a'); c.poly([(70, 100), (64, 58), (108, 58), (102, 100)], '#3a6a8a'); [(c.line([(86, 60), (86+a, 60-b)], '#3f6a3a', 2), c.ball(86+a, 60-b, 9, x)) for a, b, x in ((-22, 26, '#d9482b'), (-4, 40, '#f0b83c'), (18, 30, '#e88aa0'), (32, 14, '#f4efe3'))]; c.ball(134, 104, 12, '#e8a22a')
    elif i == 7: c.box(0, 0, 186, 146, '#1b2230'); [c.line([(q.uniform(0, 186), 0), (q.uniform(0, 186), 146)], x, q.uniform(1, 9)) for x in ('#e4b04a', '#b5382a', '#e8e2d4', '#3f7f8c', '#2a3a55')*4]
    elif i == 8: c.grad(0, 0, 186, 100, '#f3d9b0', '#e8a878'); [c.poly([(x, 146), (x+10, q.uniform(24, 60)), (x+20, 146)], mix('#24452f', '#3f6a45', q.random())) for x in range(6, 170, 26)]; c.box(0, 124, 186, 22, '#a8743f')
    elif i == 9: c.box(0, 0, 186, 146, '#f1ede4'); c.oval(70, 72, 46, 56, '#d98a6a'); c.oval(116, 76, 44, 54, '#5a7f8a'); c.oval(92, 74, 22, 40, '#3a3a44')
    c.noise(); return c
for i in range(10): add('art', 'art%d' % i, painting(i), [93, 73, 0])
# ---------------------------------------------------------------- screens, boxes, signs
def screen(i):
    c = C(208, 118)
    if i == 0: c.grad(0, 0, 208, 118, '#2f8a3a', '#1f6a2c'); [c.box(j*26, 0, 13, 118, '#328f3e') for j in range(8)]; c.line([(104, 0), (104, 118)], '#e8f2e4', 1); c.oval(104, 59, 20, 20, '#e8f2e4', 1); [c.oval(R.uniform(16, 192), R.uniform(16, 106), 2.6, 4, x) for x in ['#f4f4f4', '#d6202a']*9]; c.box(6, 5, 66, 13, '#12203a', 2); c.txt(39, 11.5, 'תל אביב 1 : 1 חיפה', 'heebo', 8, '#ffffff', 700, maxw=60); c.txt(196, 11, "67'", 'heebo', 9, '#ffffff', 800)
    elif i == 1: c.box(0, 0, 208, 118, '#1b2a44'); c.grad(0, 0, 208, 84, '#27406b', '#162440'); c.oval(66, 52, 15, 18, '#d9a886'); c.poly([(36, 96), (48, 72), (84, 72), (96, 96)], '#2a3448'); c.oval(66, 40, 16, 11, '#2a1c14'); c.box(112, 16, 84, 52, '#8aa4b8'); [c.box(114+j*10, 68-h, 9, h, '#55687a') for j, h in enumerate((20, 34, 26, 40, 22, 30, 18, 36))]; c.box(0, 88, 208, 18, '#b3201f'); c.txt(104, 97, 'גשם בכל הארץ, ברד בגוש דן', 'heebo', 12, '#ffffff', 800, maxw=196); c.box(0, 106, 208, 12, '#f2f2f2'); c.txt(104, 112, 'הרכבת הקלה: תדירות מוגברת בסוף השבוע', 'heebo', 7, '#222222', 600, maxw=200)
    elif i == 2: c.box(0, 0, 208, 118, '#f3f5f7'); c.box(0, 0, 208, 14, '#1f6f8c'); c.txt(200, 7, 'קופה 1', 'heebo', 8, '#ffffff', 700, a='rm'); [c.box(6+(j%4)*30, 20+(j//4)*23, 27, 20, ['#e8b04a', '#5a9a6a', '#d9705a', '#5a86b8', '#a07ab0', '#8a9aa8'][j%6], 2) for j in range(16)]; c.box(130, 20, 72, 70, '#ffffff'); [c.box(134, 24+j*9, 64, 1, '#c8ced4') for j in range(7)]; c.lines(150, 27, 46, 7, '#707a84', 9, 2); c.box(130, 94, 72, 18, '#2f9a5a', 2); c.txt(166, 103, 'לתשלום 87.40', 'heebo', 9, '#ffffff', 800, maxw=66)
    elif i == 3: c.box(0, 0, 208, 118, '#1e1f26'); [c.box(10+R.choice((0, 8, 16)), 10+j*7, R.uniform(20, 90), 2.6, R.choice(['#7ac0ff', '#ffb86a', '#a8e08a', '#d0d0d8', '#e08ac0'])) for j in range(14)]; c.box(130, 0, 78, 118, '#17181e'); c.lines(136, 10, 64, 12, '#5a5f6e', 8, 2)
    elif i == 4: c.box(0, 0, 208, 118, '#ffffff'); c.box(0, 0, 208, 16, '#eef1f4'); [c.box(12+j*17, 100-h, 11, h, '#3a7fc4' if j != 7 else '#e2582f', 1) for j, h in enumerate((20, 26, 24, 38, 34, 46, 44, 60, 50, 66, 72))]; c.txt(198, 26, 'מכירות החודש', 'heebo', 10, '#2a3440', 800, a='rm'); c.lines(140, 104, 60, 3, '#c0c8d0', 4, 1.4)
    else: c.grad(0, 0, 208, 118, '#101828', '#3a2058'); c.oval(104, 54, 26, 26, '#ffffff', 2); c.poly([(97, 41), (97, 67), (118, 54)], '#ffffff'); c.box(20, 96, 168, 3, '#6a6a86'); c.box(20, 96, 70, 3, '#ff5a7a'); c.txt(104, 108, 'סשן לילה · שעה שלישית', 'heebo', 9, '#d8d0f0', 600)
    return c
for i in range(6): add('screen', 'scr%d' % i, screen(i), [96, 54, 3])
for i in range(5):
    c = C(56, 116); c.grad(0, 0, 56, 116, ['#1f3a7a', '#e06a4a', '#0f1016', '#5aa08a', '#8a5ab8'][i], ['#6ab0e0', '#f3c07a', '#2a2c3a', '#e8efc0', '#f0a8c0'][i]); c.txt(28, 26, ['14:26', '09:12', '18:40', '21:05', '11:11'][i], 'heebo', 17, '#ffffff', 300); c.txt(28, 40, 'יום שלישי', 'heebo', 6, '#ffffff', 500); [c.box(6+(j%4)*11.6, 72+(j//4)*12, 9, 9, ['#f04a3a', '#3ac06a', '#3a8af0', '#f0b03a', '#ffffff', '#9a5af0', '#2a2a2e', '#4ad0d0'][(j*3+i)%8], 2) for j in range(8)]; c.box(6, 100, 44, 12, mix('#ffffff', '#888888', .4), 3); add('phone', 'pho%d' % i, c, [7.2, 15, .8], '#1a1a1e')
for i, (n, sub, a, t, ic) in enumerate([('אוזניות', 'סינון רעשים', '#14161a', '#ffffff', 'headphones'), ('מטען מהיר', '45W', '#ffffff', '#1f6fd0', 'bolt'), ('רמקול נייד', 'עמיד במים', '#1f8a8a', '#ffffff', 'speaker'), ('שעון חכם', 'דופק · שינה', '#f0f0f2', '#222222', 'watch'), ('מקלדת', 'עברית / אנגלית', '#2a2f3a', '#ffb84a', 'keyboard'), ('מצלמה', '4K', '#e8b02a', '#1b1b1b', 'photo_camera'), ('נתב', 'WiFi 7', '#f7f8fa', '#3a6ad0', 'router'), ('סוללה ניידת', '20,000', '#c8302a', '#ffffff', 'battery_charging_full')]):
    c = C(86, 104, a); c.icon(43, 46, ic, 48, t); c.txt(43, 80, n, 'rubik', 15, t, 800, maxw=78); c.txt(43, 94, sub, 'heebo', 8.5, t, 500, maxw=76); add('ebox', 'ebx%d' % i, c, [14, 17, 6], a)
for i, (n, a, t) in enumerate([('צעד', '#d9562f', '#ffffff'), ('אספלט', '#1c1c1e', '#f2f2f2'), ('כף רגל', '#e9e1d2', '#5a3a22'), ('נמל', '#24507a', '#ffffff')]):
    c = C(96, 38, a); c.txt(34, 19, n, 'rubik', 19, t, 900, maxw=54); c.box(66, 6, 26, 26, '#ffffff'); c.txt(79, 14, str(37+i*2), 'heebo', 11, '#111111', 800); [c.box(68+j*2, 22, 1 if j%3 else 1.6, 7, '#111111') for j in range(11)]; add('shoebox', 'shb%d' % i, c, [30, 12, 19], a)
def sign(name, w, h, bg, f, cm, grp='sign'): c = C(w, h, bg); f(c); add(grp, name, c, cm)
sign('exit', 112, 44, '#0a8a4a', lambda c: (c.txt(66, 22, 'יציאה', 'heebo', 26, '#ffffff', 800), c.icon(20, 22, 'directions_run', 32, '#ffffff')), [36, 14, 2])
sign('wc', 60, 60, '#2a5a9a', lambda c: (c.icon(30, 26, 'wc', 38, '#ffffff'), c.txt(30, 51, 'שירותים', 'heebo', 10, '#ffffff', 700)), [16, 16, .5])
sign('staff', 84, 40, '#f4f4f2', lambda c: (c.txt(42, 14, 'כניסה', 'heebo', 15, '#b3201f', 800), c.txt(42, 29, 'לעובדים בלבד', 'heebo', 11, '#222222', 600)), [26, 12, .5])
sign('cam', 60, 60, '#ffd63a', lambda c: (c.icon(30, 23, 'videocam', 32, '#111111'), c.txt(30, 44, 'העסק', 'heebo', 9, '#111111', 800), c.txt(30, 53, 'מצולם', 'heebo', 9, '#111111', 800)), [14, 14, .3])
sign('ext', 48, 60, '#c8202a', lambda c: (c.icon(24, 24, 'fire_extinguisher', 32, '#ffffff'), c.txt(24, 50, 'מטף', 'heebo', 12, '#ffffff', 800)), [16, 20, .3])
sign('open', 104, 60, '#ffffff', lambda c: (c.box(2, 2, 100, 56, '#1c7a4a', 5), c.txt(52, 24, 'פתוח', 'secular', 28, '#ffffff'), c.txt(52, 46, 'בואו להתקרר', 'heebo', 10, '#d8f0e0', 600)), [30, 17, .5])
sign('back', 104, 60, '#ffffff', lambda c: (c.box(2, 2, 100, 56, '#b3281f', 5), c.txt(52, 24, 'תכף חוזרים', 'secular', 20, '#ffffff'), c.txt(52, 44, '5 דקות (באמת)', 'heebo', 10, '#ffe0d8', 600)), [30, 17, .5])
sign('sale', 84, 60, '#d6202a', lambda c: (c.txt(42, 22, '1 + 1', 'heebo', 26, '#ffffff', 900), c.txt(42, 45, 'מבצע', 'heebo', 17, '#ffe34a', 900)), [21, 15, .2])
sign('cards', 96, 30, '#ffffff', lambda c: [c.box(4+j*23, 5, 20, 20, x, 3) and c.icon(14+j*23, 15, k, 14, '#ffffff') for j, (x, k) in enumerate((('#1f3f8a', 'credit_card'), ('#111111', 'contactless'), ('#2f9a5a', 'payments'), ('#d9702a', 'smartphone')))], [20, 6, .2])
sign('wifi', 84, 60, '#23272e', lambda c: (c.icon(42, 20, 'wifi', 28, '#ffffff'), c.txt(42, 42, 'סיסמה:', 'heebo', 8, '#c8ccd2', 500), c.txt(42, 51, 'tishali2026', 'heebo', 9, '#ffffff', 700)), [14, 10, .3])
sign('kosher', 64, 84, '#fbf8ee', lambda c: (c.box(3, 3, 58, 78, '#c9a24a', 1), c.box(4, 4, 56, 76, '#fbf8ee', 1), c.txt(32, 17, 'כשר', 'frank', 20, '#1f3f7a', 900), c.lines(10, 32, 44, 11, '#7a7668', 3.4, 1), c.oval(20, 72, 6, 6, '#a33a4a', 1)), [21, 29, .3])
sign('gum', 100, 60, '#e8b81c', lambda c: (c.txt(50, 17, 'כרטיסי גירוד', 'secular', 15, '#7a1a1c'), [c.box(6+j*31, 30, 27, 25, x, 2) and c.txt(19.5+j*31, 42, y, 'fred', 10, '#ffffff', maxw=24) for j, (x, y) in enumerate((('#d6202a', 'מזל'), ('#1f7a4a', 'כפול'), ('#5a2a8a', 'שבע')))]), [26, 16, 6])
sign('plate', 72, 40, '#f7f7f4', lambda c: (c.box(0, 0, 72, 10, '#d6202a'), c.txt(36, 5.5, 'מחיר', 'heebo', 7, '#ffffff', 800), c.txt(36, 25, '12.90', 'heebo', 21, '#111111', 900)), [7, 4, .1])
sign('recpt', 44, 84, '#fdfdfb', lambda c: (c.txt(22, 9, 'חשבונית', 'heebo', 8, '#222222', 700), c.lines(6, 18, 32, 14, '#8a8a88', 4, 1.2), c.box(8, 76, 28, 5, '#333333')), [8, 15, .1])
# ---------------------------------------------------------------- food seen from above, cloth
def tray(i):
    c = C(124, 124); q = random.Random(300+i); P = lambda n, r, f: [f(q.uniform(-2, 126), q.uniform(-2, 126), r*q.uniform(.85, 1.15)) for _ in range(n)]
    if i == 0: c.box(0, 0, 124, 124, '#7a1410'); P(110, 12, lambda x, y, r: (c.ball(x, y, r, mix('#d4231a', '#e8482a', q.random())), leaf(c, x, y, r*.5, q.uniform(0, 6), '#4b7a33')))
    elif i == 1: c.box(0, 0, 124, 124, '#1f3d17'); P(120, 1, lambda x, y, r: (lambda a: (c.line([(x-math.cos(a)*15, y-math.sin(a)*15), (x+math.cos(a)*15, y+math.sin(a)*15)], '#2f6325', 9), c.line([(x-math.cos(a)*13, y-2-math.sin(a)*13), (x+math.cos(a)*13, y-2+math.sin(a)*13)], '#5c9440', 3)))(q.uniform(0, 3.1)))
    elif i == 2: c.box(0, 0, 124, 124, '#8a4a0c'); P(90, 14, lambda x, y, r: c.ball(x, y, r, mix('#f0871a', '#f79c2e', q.random())))
    elif i == 3: c.box(0, 0, 124, 124, '#8a7410'); P(100, 12, lambda x, y, r: c.ball(x, y, r, mix('#eecb2c', '#f7dc4e', q.random()), .85))
    elif i == 4: c.box(0, 0, 124, 124, '#4a1410'); P(90, 14, lambda x, y, r: (c.ball(x, y, r, mix('#b3201f', '#7da832', q.random()**2)), c.line([(x, y-r*.3), (x+2, y-r*.7)], '#3a2412', 1.2)))
    elif i == 5: c.box(0, 0, 124, 124, '#5a3a1c'); P(100, 13, lambda x, y, r: (c.ball(x, y, r, mix('#c98a3f', '#dfa95e', q.random())), c.line([(x-r*.5, y-r*.5), (x, y-r*.8), (x+r*.5, y-r*.4)], '#a86a28', .8)))
    elif i == 6: c.box(0, 0, 124, 124, '#4a3520'); P(110, 12, lambda x, y, r: c.ball(x, y, r, mix('#b8935c', '#caa873', q.random()), .82))
    elif i == 7: c.box(0, 0, 124, 124, '#1c1420'); P(70, 1, lambda x, y, r: (lambda a: (c.line([(x-math.cos(a)*14, y-math.sin(a)*14), (x+math.cos(a)*14, y+math.sin(a)*14)], '#2f1a3a', 17), c.line([(x-math.cos(a)*10-3, y-4-math.sin(a)*10), (x+math.cos(a)*8-3, y-4+math.sin(a)*8)], '#6a4a7a', 3)))(q.uniform(0, 3.1)))
    elif i == 8: c.box(0, 0, 124, 124, '#2f5a1f'); P(240, 9, lambda x, y, r: leaf(c, x, y, r*1.7, q.uniform(0, 6.28), mix('#3f7a28', '#86b84a', q.random())))
    elif i == 9: c.box(0, 0, 124, 124, '#c9c2b2'); [(c.oval(10+x*21, 10+y*21, 9.6, 9.6, '#a8a090'), c.ball(10+x*21, 9.6+y*21, 8.4, mix('#e0b088', '#f0d4b8', q.random()))) for x in range(6) for y in range(6)]
    elif i == 10: c.box(0, 0, 124, 124, '#e3b04a'); c.oval(62, 62, 60, 60, '#c9843a'); c.oval(62, 62, 53, 53, '#d9482a'); P(60, 9, lambda x, y, r: c.oval(x, y, r, r*.8, mix('#f5d98a', '#f9e8b0', q.random())) if math.hypot(x-62, y-62) < 47 else None); [c.ball(62+math.cos(a)*r, 62+math.sin(a)*r, 5, '#3a2a30') for a, r in ((.4, 30), (1.7, 36), (2.9, 24), (4.0, 38), (5.2, 32), (.9, 12))]; [leaf(c, 62+math.cos(a)*r, 62+math.sin(a)*r, 11, a*2, '#3f7a2a') for a, r in ((0, 20), (2.2, 30), (4.4, 20))]
    elif i == 11: c.box(0, 0, 124, 124, '#e6c27a'); P(300, 6, lambda x, y, r: c.ball(x, y, r, mix('#d9a35a', '#efcf92', q.random())))
    return c
for i, n in enumerate(['tomato', 'cucumber', 'orange', 'lemon', 'apple', 'onion', 'potato', 'aubergine', 'herbs', 'eggs', 'pizza', 'nuts']): add('tray', n, tray(i), [40, 40, 0])
for i, (a, b, k) in enumerate([('#f4f1ea', '#23395d', 0), ('#1c1c1f', '#e8e2d4', 0), ('#b3302a', '#1d2430', 1), ('#dfe6ea', '#6f8fa8', 1), ('#f2d9c8', '#c2543f', 2), ('#23412f', '#e9c46a', 2), ('#f7f2e6', '#3a3a3a', 3), ('#2a3f6a', '#f0f0f0', 3)]):
    c = C(60, 60, a)
    if k == 0: [c.box(0, y, 60, 3.6, b) for y in range(1, 60, 10)]
    elif k == 1: [c.box(x, 0, 6, 60, mix(a, b, .55)) for x in range(2, 60, 15)]; [c.box(0, y, 60, 6, mix(a, b, .55)) for y in range(2, 60, 15)]; [c.box(x, y, 6, 6, b) for x in range(2, 60, 15) for y in range(2, 60, 15)]
    elif k == 2: [([c.oval(x+math.cos(t)*4, y+math.sin(t)*4, 2.8, 2.8, b) for t in [j*1.257 for j in range(5)]], c.oval(x, y, 1.8, 1.8, '#f7e08a')) for x, y in ((12, 12), (42, 8), (27, 30), (10, 46), (50, 42))]
    else: [c.oval(x+(4 if (y//10)%2 else 0), y, 1.8, 1.8, b) for x in range(4, 64, 10) for y in range(4, 64, 10)]
    add('fabric', 'fab%d' % i, c, [30, 30, 0], a)
# ---------------------------------------------------------------- packing: rows by height, 3 px of its own edge around every picture
P = 3; items.sort(key=lambda t: (-t[1].height, -t[1].width)); sheet = Image.new('RGB', (N, N), (128, 128, 128)); rows = []; bottom = 0
for name, im in items:
    w, h = im.width+2*P, im.height+2*P; row = next((r for r in rows if r[2] >= h and r[0]+w <= N and r[2] <= h*1.35), None) or next((r for r in rows if r[2] >= h and r[0]+w <= N), None) if bottom+h > N else next((r for r in rows if r[2] >= h and r[0]+w <= N and r[2] <= h*1.12), None)
    if row is None:
        if bottom+h > N: sys.exit('the sheet is full at ' + name)
        row = [0, bottom, h]; rows.append(row); bottom += h
    x, y = row[0]+P, row[1]+P; row[0] += w; big = Image.new('RGB', (w, h)); big.paste(im.resize((w, h)), (0, 0)); big.paste(im, (P, P))
    for k in range(P): big.paste(im.crop((0, 0, 1, im.height)), (k, P)); big.paste(im.crop((im.width-1, 0, im.width, im.height)), (w-1-k, P))
    top = big.crop((0, P, w, P+1)); bot = big.crop((0, h-1-P, w, h-P)); [big.paste(top, (0, k)) or big.paste(bot, (0, h-1-k)) for k in range(P)]
    sheet.paste(big, (x-P, y-P)); cells[name] = [round((x+.5)*4096/N, 1), round((y+.5)*4096/N, 1), round((im.width-1)*4096/N, 1), round((im.height-1)*4096/N, 1)]
sheet.save(os.path.join(OUT, 'goods.webp'), quality=80, method=6); json.dump(dict(cells=cells, sets=sets), open(os.path.join(OUT, 'goods.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(items), 'pictures, rows filled to', bottom, 'of', N, 'px,', os.path.getsize(os.path.join(OUT, 'goods.webp'))//1024, 'KB')
