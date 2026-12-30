#!/usr/bin/env python3
"""Pictures of goods, books, posters, paintings and screens for the rooms behind the shop fronts (game/js/world/rooms).
Everything is drawn here. Products carry the names and colours of the real makers (order docs/orders/brands.md: marks from tools/brands and tools/map/logos,
otherwise the word in the nearest free letter; no packaging photo is copied); titles of books, papers, posters and pictures are invented.
Fonts: Google Fonts, SIL OFL 1.1; icons: Material Icons, Apache 2.0. The sheet with invented makers for `BRANDS.real = false`: this file in commit c9a826f.
    python3 tools/rooms/goods.py <folder with the fonts> [folder for the result = game/assets/tex]
writes goods.webp (2048 x 2048) and goods.json: cells = name -> [x, y, w, h] in 1/4096 of the picture, sets = group -> [[name, width, height, depth in cm, main colour], ...]"""
import sys, os, json, math, random, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '../../game/assets/tex'); N = 2048; Q = 3; R = random.Random(12)
FILES = dict(heebo=('Heebo.ttf', 1), rubik=('Rubik.ttf', 1), secular=('SecularOne-Regular.ttf', 0), frank=('FrankRuhlLibre.ttf', 1), bell=('Bellefair-Regular.ttf', 0), assist=('Assistant.ttf', 1), miriam=('MiriamLibre.ttf', 1), kar=('Karantina-Bold.ttf', 0), amatic=('AmaticSC-Bold.ttf', 0), fred=('Fredoka.ttf', 1), var=('VarelaRound-Regular.ttf', 0), suez=('SuezOne-Regular.ttf', 0), solit=('Solitreo-Regular.ttf', 0), gver=('GveretLevin-Regular.ttf', 0), dirt=('RubikDirt-Regular.ttf', 0), bona=('BonaNova-Bold.ttf', 0), icon=('MaterialIconsRound-Regular.otf', 0))
HERE = os.path.dirname(os.path.abspath(__file__)); TTF = os.path.join(HERE, '../things/ttf'); FILES |= {k: (os.path.join(TTF, f+'.ttf'), 0) for k, f in {'montserrat8': 'montserrat-800', 'montserrat8i': 'montserrat-800i', 'montserrat5': 'montserrat-500', 'playfair-900': 'playfair-display-900', 'playfair-900i': 'playfair-display-900i', 'playball': 'playball-400', 'pacifico': 'pacifico-400', 'titan': 'titan-one-400', 'anton': 'anton-400', 'yellowtail': 'yellowtail-400', 'bowlby': 'bowlby-one-400', 'cinzel': 'cinzel-800', 'rokkitt': 'rokkitt-700', 'archivo': 'archivo-black-400'}.items()}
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
    def word(s, x, y, t, f='heebo', size=20, c='#ffffff', w=800, maxw=None, out=None, turn=0, skew=0):
        """lettering as on a sign: slanted, turned, with a coloured edge out = (width, colour)"""
        z = size*Q; F = font(f, max(4, int(z)), w); kw = dict(direction='rtl', language='he') if heb(t) else {}; sw = int((out or (0,))[0]*Q); W = s.d.textlength(t, font=F, **kw)+2*sw
        if maxw and W > maxw*Q: F = font(f, max(4, int(z*maxw*Q/W)), w)
        l, u, r, b = s.d.textbbox((0, 0), t, font=F, anchor='mm', stroke_width=sw, **kw); pw, ph = int(r-l+abs(skew)*(b-u))+12, int(2*max(-u, b))+12
        for sw_, col in (((sw, out[1]), (0, c)) if out else ((0, c),)):
            im = Image.new('L', (pw, ph)); ImageDraw.Draw(im).text((pw/2-(l+r)/2, ph/2), t, font=F, fill=255, anchor='mm', stroke_width=sw_, **kw)
            if skew: im = im.transform(im.size, Image.AFFINE, (1, skew, -skew*ph/2, 0, 1, 0), Image.BICUBIC)
            if turn: im = im.rotate(turn, expand=True, resample=Image.BICUBIC)
            s.im.paste(rgb(col), (int(x*Q-im.width/2), int(y*Q-im.height/2)), im)
        return s
    def mark(s, name, x, y, w, h, c='#ffffff'):
        """real sign of a brand (white with alpha) in a colour, None = in its own; False when there is none"""
        f = next((p for p in (os.path.join(HERE, '../brands', name+'.png'), os.path.join(HERE, '../map/logos/png', name+('.w' if c else '')+'.png')) if os.path.exists(p)), None)
        if not f: return False
        m = Image.open(f).convert('RGBA'); k = min(w*Q/m.width, h*Q/m.height); m = m.resize((max(1, int(m.width*k)), max(1, int(m.height*k))), Image.LANCZOS); s.im.paste(rgb(c) if c else m.convert('RGB'), (int(x*Q-m.width/2), int(y*Q-m.height/2)), m.getchannel('A')); return True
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
# ---------------------------------------------------------------- marks of the makers
def egg(c, x, y, w, t, col, ink='#ffffff', edge=None, f='heebo', k=.56, turn=0, wt=900):
    """word of the maker on its oval"""
    a, b = w/2, w*k/2
    if edge: c.oval(x, y, a+max(.8, w*.035), b+max(.8, w*.035), edge)
    c.oval(x, y, a, b, col); return c.word(x, y-b*.03, t, f, b*1.45, ink, wt, maxw=w*.80, turn=turn)
osem = lambda c, x, y, w: egg(c, x, y, w, 'אסם', '#d8121c', edge='#ffffff', turn=4)
elite = lambda c, x, y, w: egg(c, x, y, w, 'עלית', '#c4121c', edge='#f0c96a', f='secular', k=.52)
telma = lambda c, x, y, w: egg(c, x, y, w, 'תלמה', '#d31a24', edge='#ffffff', f='rubik', k=.50)
sugat = lambda c, x, y, w: (egg(c, x, y, w, 'סוגת', '#d11a22', edge='#ffffff', f='secular', k=.54), leaf(c, x+w*.34, y-w*.22, w*.26, -.5, '#5aa63a'))
strauss = lambda c, x, y, w: egg(c, x, y, w, 'שטראוס', '#17479e', edge='#ffffff', f='rubik', k=.46)
achla = lambda c, x, y, w: egg(c, x, y, w, 'אחלה', '#d2161e', edge='#ffd24a', f='secular', k=.54, turn=5)
def tnuva(c, x, y, w):
    a, b = w/2, w*.30; c.oval(x, y, a+1, b+1, '#ffffff'); c.oval(x, y, a, b, '#1667b1'); c.d.chord([(x-a)*Q, (y-b)*Q, (x+a)*Q, (y+b)*Q], 28, 152, fill=rgb('#3aa545')); return c.word(x, y-b*.08, 'תנובה', 'rubik', b*1.15, '#ffffff', 900, maxw=w*.80)
def tzabar(c, x, y, w): [c.poly([(x+math.cos(q)*w*.60, y+math.sin(q)*w*.42), (x+math.cos(q+.2)*w*.44, y+math.sin(q+.2)*w*.30), (x+math.cos(q-.2)*w*.44, y+math.sin(q-.2)*w*.30)], '#ffc928') for q in [i*math.pi/9 for i in range(18)]]; return egg(c, x, y, w, 'צבר', '#d5222a', f='secular', k=.62)
def nestle(c, x, y, w, col='#ffffff'): return c.word(x, y, 'Nestlé', 'montserrat8', w*.30, col, maxw=w)
def bowl(c, x, y, r, what):
    """white bowl seen from above and a little in front, full of what is in the packet"""
    c.oval(x, y+r*.30, r*1.06, r*.72, '#d9dde2'); c.oval(x, y+r*.12, r*1.06, r*.62, '#ffffff'); c.oval(x, y+r*.06, r*.92, r*.50, '#f6efdf'); S = R.getstate(); R.seed(what)
    for j in range(26 if what != 'pillow' else 13):
        q, a = math.sqrt(R.random())*(.74 if what != 'pillow' else .60), R.uniform(0, 6.283); X, Y = x+math.cos(a)*r*q, y+r*.02+math.sin(a)*r*q*.50; k = r*.15
        if what == 'ring': c.oval(X, Y, k, k*.8, '#b9772b'); c.oval(X, Y-k*.1, k*.86, k*.66, '#e6b257'); c.oval(X, Y, k*.36, k*.24, '#8e561c')
        elif what == 'pillow': c.poly([(X-k*1.5, Y-k*.7), (X+k*1.2, Y-k*1.1), (X+k*1.5, Y+k*.8), (X-k*1.1, Y+k*1.1)], '#8a5228'); c.poly([(X-k*1.1, Y-k*.6), (X+k*.9, Y-k*.9), (X+k*1.0, Y+k*.1), (X-k*.9, Y+k*.3)], '#d09a58')
        elif what == 'flake': c.oval(X, Y, k*1.15, k*.75, R.choice(['#d98a1f', '#eaa62e', '#f4bd47'])); c.oval(X-k*.2, Y-k*.2, k*.6, k*.35, '#ffd879')
        elif what == 'choc': c.ball(X, Y, k*1.05, '#5b2f16')
        else: c.oval(X, Y, k*.95, k*.6, R.choice(['#c98d45', '#dba85e', '#a86c2c'])); (j%6 == 0) and c.ball(X, Y, k*1.2, '#c3203a')
    R.setstate(S); return c
def house(c, x, y, r):
    """the little house on the hill"""
    c.oval(x-r*1.5, y+r*1.5, r*2.2, r*1.3, '#58a83c'); c.oval(x+r*1.7, y+r*1.6, r*2.2, r*1.3, '#439433'); c.box(x-r*.55, y-r*.25, r*1.1, r*.75, '#ffffff'); c.poly([(x-r*.75, y-r*.22), (x-r*.45, y-r*.72), (x+r*.45, y-r*.72), (x+r*.75, y-r*.22)], '#cf3a26'); c.box(x-r*.12, y+r*.05, r*.26, r*.45, '#7a4a28'); [c.box(x+q*r, y-r*.08, r*.2, r*.2, '#5b8fb8') for q in (-.42, .24)]
    [c.oval(x+q*r, y+z*r, r*.30, r*.42, '#2f7a34') for q, z in ((-1.05, -.05), (1.02, -.1), (1.4, .05))]; return c
def cow(c, x, y, r, col='#ffffff', spot='#23262b'):
    """cow from the side"""
    c.box(x-r*.80, y-r*.34, r*1.35, r*.68, col, r*.22); [c.box(x+q*r, y+r*.2, r*.15, r*.52, col) for q in (-.74, -.48, .16, .38)]; c.poly([(x+r*.50, y-r*.40), (x+r*1.05, y-r*.52), (x+r*1.12, y-r*.02), (x+r*.62, y+r*.10)], col); c.oval(x+r*1.03, y-r*.13, r*.15, r*.17, '#e9a6a0'); c.poly([(x+r*.55, y-r*.45), (x+r*.42, y-r*.66), (x+r*.70, y-r*.50)], spot); [c.oval(x+a*r, y+b*r, k*r, k*r*.8, spot) for a, b, k in ((-.52, -.12, .22), (.02, .08, .20), (.30, -.18, .14))]; c.line([(x-r*.80, y-r*.2), (x-r*.95, y+r*.25)], col, r*.08); return c
def puffs(c, x, y, r, col='#f3c164', n=11, lo='#c98a34'):
    """curved puffs of ground maize"""
    S = R.getstate(); R.seed(n)
    for _ in range(n): X, Y, a = x+R.uniform(-1, 1)*r, y+R.uniform(-.55, .6)*r, R.uniform(0, 3.1); p = [(X+math.cos(a+q)*r*.24*t, Y+math.sin(a+q)*r*.24*t) for q, t in ((-.9, 1.1), (0, .5), (.9, 1.1))]; c.line(p, lo, r*.27); [c.oval(u, v, r*.135, r*.135, lo) for u, v in (p[0], p[2])]; p = [(u-r*.02, v-r*.04) for u, v in p]; c.line(p, col, r*.20); [c.oval(u, v, r*.10, r*.10, col) for u, v in (p[0], p[2])]
    R.setstate(S); return c
# ---------------------------------------------------------------- food packets
def cer(i, a, b, f, sugar=0): c = C(112, 172); c.grad(0, 0, 112, 172, a, b); f(c); c.box(6, 158, 34, 9, '#ffffff', 2); c.txt(23, 162.5, '500 גרם', 'heebo', 7, '#333333', 700); warn(c, 102, 161, sugar); add('cereal', 'cer%d' % i, c, [19, 29, 7])
cer(0, '#ffdc3a', '#f6a50c', lambda c: (nestle(c, 90, 11, 34, '#1b2d6b'), c.word(56, 42, 'Cheerios', 'montserrat8', 30, '#1b2d6b', out=(1.6, '#ffffff'), maxw=100), c.txt(56, 66, "צ'יריוס · דבש", 'rubik', 14, '#b3261c', 800, maxw=90), bowl(c, 56, 112, 42, 'ring')), 1)
cer(1, '#2a62b8', '#112c66', lambda c: (telma(c, 86, 14, 40), c.word(56, 48, 'כריות', 'fred', 44, '#ffd23a', 700, out=(2.4, '#5a2a10'), maxw=100, turn=4), c.txt(56, 76, 'במילוי נוגט', 'rubik', 14, '#ffffff', 700), bowl(c, 56, 116, 42, 'pillow')), 1)
cer(2, '#fff3cf', '#ffbd1a', lambda c: (telma(c, 86, 14, 40), c.word(56, 42, 'קורנפלקס', 'secular', 32, '#cf1f24', out=(1.4, '#ffffff'), maxw=102), c.poly([(0, 60), (112, 54), (112, 74), (0, 80)], '#17479e'), c.word(56, 67, 'של אלופים', 'rubik', 17, '#ffffff', 900, turn=3), bowl(c, 56, 116, 42, 'flake')), 1)
cer(3, '#3c8c46', '#0f4526', lambda c: (c.word(56, 24, 'NATURE', 'montserrat8', 23, '#ffffff', maxw=92), c.word(56, 44, 'VALLEY', 'montserrat8', 23, '#ffffff', maxw=92), c.box(0, 58, 112, 18, '#e2b84c'), c.txt(56, 67, 'גרנולה פריכה', 'rubik', 14, '#173f22', 800), c.txt(56, 84, 'שיבולת שועל ודבש', 'heebo', 9, '#ffffff', 700), bowl(c, 56, 120, 40, 'mix')))
cer(4, '#1a5fae', '#0c3672', lambda c: (c.oval(56, 32, 46, 21, '#ffffff'), c.oval(56, 32, 43, 18.5, '#c8202c'), c.word(56, 32, 'QUAKER', 'montserrat8', 20, '#ffffff', maxw=72), c.txt(56, 66, 'שיבולת שועל', 'secular', 21, '#ffffff', maxw=100), c.txt(56, 82, 'דקה · 100% מלאה', 'heebo', 9, '#cfe2f7', 700), c.oval(56, 122, 38, 30, '#f4e6c6'), art(c, 'wheat', 56, 120, 25)))
cer(5, '#ffffff', '#cfe3f3', lambda c: (nestle(c, 90, 11, 34, '#17479e'), c.poly([(0, 34), (112, 20), (112, 60), (0, 74)], '#1a6fc0'), c.word(56, 47, 'fitness', 'montserrat8i', 28, '#ffffff', maxw=98, turn=7), c.txt(56, 80, 'דגנים מלאים', 'rubik', 13, '#17479e', 800), bowl(c, 56, 118, 42, 'mix')))
cer(6, '#ffe11f', '#f7b500', lambda c: (nestle(c, 90, 11, 34, '#5a2a12'), c.word(56, 42, 'NESQUIK', 'titan', 27, '#ffffff', out=(3, '#173f8a'), maxw=96, turn=5), c.txt(56, 68, 'כדורי שוקו', 'rubik', 14, '#5a2a12', 800), bowl(c, 56, 112, 42, 'choc')), 2)
cer(7, '#8a4a20', '#3a1a0a', lambda c: (telma(c, 86, 14, 40), c.word(56, 48, 'קוקומן', 'fred', 38, '#ffb81f', 700, out=(2.2, '#ffffff'), maxw=98, turn=-3), c.txt(56, 75, 'טעם שהופך את החלב', 'heebo', 10, '#ffe9c4', 700), bowl(c, 56, 116, 42, 'choc')), 2)
def dry(a, b, n, sub, what, cm, mk, f='secular', ink=None, pic=None, w=0, tint=None):
    """bag or box: sign of the maker on the coloured head, name, picture"""
    i = len(sets.get('dry', [])); c = C(88, 128, a); lt = sum(rgb(a)) > 440; t = ink or ('#1d1a18' if lt else '#ffffff'); c.poly([(0, 0), (88, 0), (88, 30), (44, 36), (0, 30)], b); mk(c, 44, 16, 46); c.txt(44, 50, n, f, 19, t, 800, maxw=82); c.txt(44, 65, sub, 'heebo', 9, t, 600, maxw=80)
    if pic: pic(c)
    else: c.oval(44, 97, 34, 25, tint or (light(a, .5) if lt else light(a, .25))); art(c, what, 44, 95, 20)
    warn(c, 80, 121, w, 4); add('dry', 'dry%d' % i, c, cm)
word_ = lambda t, f, s, col, ground=None, edge=None, k=.50: (lambda c, x, y, w: egg(c, x, y, w*1.25, t, ground, col, edge, f, k) if ground else c.word(x, y, t, f, s, col, maxw=w*1.6))
def pasta(c, col='#f0cf7c', long=False):
    c.box(12, 74, 64, 46, '#0c2450', 4)
    if long: [c.line([(17, 78+j*2.6), (71, 77+j*2.6)], '#f0cf7c' if j%2 else '#dcae52', 1.5) for j in range(16)]
    else: [c.line([(x, y), (x+math.cos(q)*9, y+math.sin(q)*9)], mix('#e3b04a', '#f6dc98', R.random()), 3.4) for x, y, q in [(R.uniform(18, 62), R.uniform(82, 112), R.uniform(-.8, .8)) for _ in range(26)]]
dry('#ffffff', '#1f5fae', 'סוכר לבן', '1 ק"ג', None, [9, 15, 7], sugat, ink='#17479e', pic=lambda c: (c.poly([(0, 86), (88, 72), (88, 128), (0, 128)], '#1f5fae'), [c.box(30+j*11, 88+(j%2)*6, 13, 13, x, 1) for j, x in enumerate(('#ffffff', '#e8eef6', '#ffffff'))], c.txt(44, 118, 'מתוק מתמיד', 'heebo', 9, '#ffffff', 700)))
dry('#fbf4e2', '#7a2a1c', 'קמח לבן', 'מנופה · 1 ק"ג', 'wheat', [10, 16, 7], word_('שטיבל', 'secular', 22, '#ffe6b0'), ink='#7a2a1c')
dry('#1f6f56', '#ffffff', 'אורז בסמטי', 'ארוך וריחני · 1 ק"ג', 'rice', [13, 20, 6], sugat, tint='#0f4a3a')
dry('#f26a1f', '#ffd23a', 'פתיתים אפויים', 'צורת אורז · 500 גרם', 'star', [13, 20, 5], osem, f='fred', tint='#fff0c8', pic=lambda c: (c.oval(44, 97, 35, 25, '#ffffff'), [c.oval(44+R.uniform(-26, 26), 97+R.uniform(-15, 15), 3.2, 1.5, R.choice(['#e6b45a', '#f1cd83', '#d69a3a'])) for _ in range(80)]))
dry('#c8202a', '#ffd23a', 'פנה', 'חיטת דורום', None, [14, 24, 6], osem, pic=lambda c: pasta(c))
dry('#0f3f94', '#0f3f94', 'Spaghetti n.5', '8 דקות · 500 גרם', None, [9, 27, 4], word_('Barilla', 'montserrat8i', 20, '#ffffff', '#d3141e', '#ffffff', .48), f='montserrat8', pic=lambda c: pasta(c, long=True))
dry('#f4efe2', '#e07a24', 'עדשים כתומות', '500 גרם', 'chick', [12, 17, 5], sugat, pic=lambda c: (c.oval(44, 97, 34, 25, '#c9561c'), [c.oval(44+R.uniform(-28, 28), 97+R.uniform(-19, 19), 3, 2.4, R.choice(['#f08a34', '#e8741e', '#ff9f4a'])) for _ in range(90)]))
dry('#a3141c', '#1a1210', 'קפה טורקי', 'טחון דק · 100 גרם', 'bean', [9, 14, 6], elite, f='secular', ink='#ffe0a0', tint='#f0c878')
dry('#6a1016', '#d9a94a', 'קפה נמס', 'מיובש בהקפאה · 200 גרם', 'bean', [9, 15, 7], word_("טסטר'ס צ'ויס", 'frank', 17, '#4a0a10'), f='frank', ink='#f7dfa6', tint='#e9c98c')
dry('#5a2a14', '#f3dcb7', 'קקאו', '22% שומן', 'choc', [9, 13, 6], elite, f='bell', ink='#ffe9c8', tint='#e8c79a')
dry('#ecdfc2', '#3f8a4a', 'בורגול', 'גס · 500 גרם', 'wheat', [12, 17, 5], sugat)
dry('#f6bf2e', '#c8202a', 'פירורי לחם', 'זהובים · 400 גרם', 'wheat', [12, 18, 5], osem, tint='#fff1c4')
dry('#efe6d0', '#2f6fb0', 'גרגירי חומוס', 'ענק · 500 גרם', 'chick', [12, 17, 5], sugat)
dry('#ffffff', '#0f6fb4', 'מלח גס', 'לבישול ולבשר · 1 ק"ג', None, [9, 15, 6], word_('מלח הארץ', 'secular', 20, '#ffffff'), ink='#0f4f8c', pic=lambda c: (c.poly([(0, 92), (30, 80), (56, 94), (88, 78), (88, 128), (0, 128)], '#0f6fb4'), c.poly([(0, 104), (34, 92), (60, 106), (88, 94), (88, 128), (0, 128)], '#7fc3e8')))
dry('#ffd21f', '#d8121c', 'שקדי מרק', '400 גרם', None, [12, 17, 8], osem, ink='#a3141c', pic=lambda c: (c.oval(44, 97, 36, 26, '#ffffff'), [c.box(44+R.uniform(-28, 22), 97+R.uniform(-19, 14), 5.4, 5.4, R.choice(['#f3b52a', '#e79d18', '#ffcb4a']), 1) for _ in range(64)]), w=1)
dry('#7a1f14', '#f0d9a4', 'תה מסורתי', '25 שקיקים', 'mint', [13, 7.5, 7], word_('ויסוצקי', 'frank', 24, '#7a1f14'), f='frank', ink='#f7dfa6', tint='#f3e2ba')
dry('#1f7a4a', '#f3ecd0', 'תה ירוק נענע', '25 שקיקים', 'mint', [13, 7.5, 7], word_('ויסוצקי', 'frank', 24, '#14532f'), f='frank', tint='#e8f3d8')
dry('#f3a712', '#ffffff', 'דבש טהור', '500 גרם', 'drop', [8, 15, 7], word_('יד מרדכי', 'secular', 22, '#8a3f0c'), ink='#5a2a08', tint='#c9700c')
dry('#e21f26', '#1f3f8f', 'השחר העולה', 'ממרח שוקולד', 'choc', [9, 10, 9], word_('השחר', 'secular', 24, '#ffd23a'), tint='#f3dcb0', w=2)
dry('#ffffff', '#ffffff', '', '', None, [8, 12, 8], lambda *a: None, pic=lambda c: (c.word(44, 34, 'nutella', 'montserrat8', 24, '#c8101c', maxw=78), c.oval(44, 86, 34, 30, '#8a4a20'), art(c, 'nut', 44, 84, 24), c.txt(44, 50, 'ממרח אגוזי לוז', 'heebo', 9, '#5a2a10', 700)), w=2)
dry('#f7f1de', '#b3201f', 'טחינה גולמית', '100% שומשום', 'drop', [9, 14, 9], word_('אחוה', 'secular', 24, '#ffffff'), ink='#7a1a14', tint='#c99a4a')
def can(a, b, n, sub, what, mk, ink='#ffffff', leafs='#ffffff'):
    i = len(sets.get('can', [])); c = C(168, 72, a); c.box(0, 0, 168, 8, b); c.box(0, 64, 168, 8, b)
    for X in (42, 126): c.oval(X-24, 37, 17, 21, light(a, .72)); art(c, what, X-24, 37, 14); mk(c, X+15, 21, 40); c.txt(X+15, 39, n, 'secular', 14, ink, maxw=48); c.txt(X+15, 53, sub, 'heebo', 9.5, ink, 700, maxw=48)
    add('can', 'can%d' % i, c, [7.4, 10.8, 7.4], a)
prig = lambda c, x, y, w: egg(c, x, y, w, 'פרי הגליל', '#1f8a3f', edge='#ffffff', f='secular', k=.46); shita = lambda c, x, y, w: egg(c, x, y, w, 'בית השיטה', '#1a56a0', edge='#ffffff', f='secular', k=.46); yach = lambda c, x, y, w: egg(c, x, y, w, 'יכין', '#d8202a', edge='#ffd23a', f='secular', k=.54)
can('#0f4c94', '#e8b92c', 'טונה', 'בשמן זית', 'fish', word_('StarKist', 'playfair-900i', 15, '#ffffff', '#d3202a', None, .44))
can('#1d7a34', '#ffd52e', 'תירס מתוק', 'פריך', 'corn', lambda c, x, y, w: c.word(x, y, 'הענק הירוק', 'secular', 14, '#ffe04a', maxw=48))
can('#c9562a', '#fff2d8', 'חומוס', 'גרגירים', 'chick', prig)
can('#b3201f', '#ffffff', 'רסק', 'עגבניות 22%', 'tom', prig)
can('#1fa3a0', '#0f6f70', 'Beanz', 'שעועית ברוטב', 'pea', word_('HEINZ', 'playfair-900', 18, '#ffffff', '#15181b', '#e8c86a', .50))
can('#dfe8b4', '#2f7a34', 'מלפפונים', 'במלח', 'olive', shita, '#1f4f24')
can('#23381c', '#d8c36a', 'זיתים', 'טבעות', 'olive', shita)
can('#f0a02a', '#1f7a3a', 'אפונה וגזר', 'עדינה', 'pea', prig, '#1f4f24')
can('#7a3f1c', '#ffd9a0', 'פול מדמס', 'עם כמון', 'bean', yach)
can('#f7cf2c', '#1c6a3a', 'אננס', 'פרוסות', 'sun', word_('Del Monte', 'playfair-900', 14, '#ffd23a', '#c8202a', '#1c6a3a', .46), '#1c4f2c')
# ---------------------------------------------------------------- drinks
def soda(a, b, f, ml='330 מ"ל', sugar=0, t='#ffffff'):
    i = len(sets.get('soda', [])); c = C(128, 84); c.grad(0, 0, 128, 84, a, b)
    for X in (32, 96): f(c, X); c.txt(X, 79, ml, 'heebo', 5.5, t, 600); warn(c, X+26, 77, sugar, 3.6)
    c.box(0, 0, 128, 2, '#c9cdd1'); c.box(0, 82, 128, 2, '#b3b8bd'); add('soda', 'soda%d' % i, c, [6.6, 11.5, 6.6], a)
def wave(c, X, y0, col, w=64, h=7): p = [(X-w/2+w*k/16, y0+math.sin(k/16*6.283)*h*.5-k*.35) for k in range(17)]; c.poly(p+[(x, y+h*(.35+.75*math.sin(j/16*3.14))) for j, (x, y) in reversed(list(enumerate(p)))], col)
beer_ = lambda c, X, t, f, col, ground, edge, sub='': (c.oval(X, 36, 27, 21, edge), c.oval(X, 36, 25, 19, ground), c.word(X, 35, t, f, 15, col, maxw=44), c.txt(X, 64, sub, 'heebo', 7, col, 700, maxw=56) if sub else None)
soda('#e4101c', '#b50812', lambda c, X: (c.mark('cocacola', X, 34, 58, 30), wave(c, X, 58, '#ffffff')), sugar=1)
soda('#1a1a1b', '#050506', lambda c, X: (c.mark('cocacola', X, 30, 58, 28, '#e8202a'), c.word(X, 58, 'ZERO', 'montserrat8', 13, '#ffffff'), c.txt(X, 69, 'ללא סוכר', 'heebo', 6.5, '#ffffff', 700)))
soda('#ff8a12', '#f26a05', lambda c, X: (c.oval(X-14, 60, 11, 11, '#ffb53a'), leaf(c, X+8, 62, 16, -.4, '#3f9a3a'), c.word(X, 36, 'Fanta', 'titan', 25, '#ffffff', out=(3, '#173f9a'), maxw=52, turn=8)), sugar=1)
soda('#19a34a', '#0a7a34', lambda c, X: (c.oval(X+12, 58, 9, 9, '#f6e12a'), c.oval(X+12, 58, 7, 7, '#fff7a8'), c.word(X, 35, 'Sprite', 'montserrat8i', 23, '#ffffff', out=(1.6, '#0a4f8a'), maxw=54, turn=10)), sugar=1)
soda('#f4d21a', '#e0b400', lambda c, X: (c.word(X, 34, 'Schweppes', 'playfair-900i', 18, '#ffffff', out=(2, '#1a2a5a'), maxw=56, turn=6), c.txt(X, 56, 'סודה', 'secular', 15, '#1a2a5a')), t='#1a2a5a')
soda('#15161c', '#22253a', lambda c, X: (c.word(X, 36, 'XL', 'montserrat8i', 38, '#e8202a', out=(1.4, '#ffffff')), c.txt(X, 62, 'משקה אנרגיה', 'heebo', 8, '#ffffff', 700)), '250 מ"ל', 1)
soda('#c9ced6', '#aab2be', lambda c, X: (c.poly([(X-32, 2), (X, 2), (X, 42), (X-32, 42)], '#17348f'), c.poly([(X, 42), (X+32, 42), (X+32, 82), (X, 82)], '#17348f'), c.oval(X, 40, 13, 13, '#ffcc1f'), c.mark('redbull', X, 40, 46, 26, '#d3142a'), c.word(X, 64, 'Red Bull', 'montserrat8', 11, '#d3142a', maxw=50)), '250 מ"ל', 1, '#17348f')
soda('#0b6b3a', '#04482a', lambda c, X: (c.mark('carlsberg', X, 36, 54, 30) or c.word(X, 36, 'Carlsberg', 'yellowtail', 22, '#ffffff', maxw=56), c.txt(X, 62, 'בירה בהירה 5%', 'heebo', 7, '#ffffff', 700)))
soda('#a3161e', '#6a0c14', lambda c, X: (c.oval(X, 34, 27, 22, '#e6bd58'), c.oval(X, 34, 25, 20, '#8a1018'), c.word(X, 30, 'GOLDSTAR', 'cinzel', 12, '#ffffff', maxw=44), art(c, 'star', X, 44, 5), c.txt(X, 65, 'גולדסטאר · לאגר כהה', 'heebo', 7, '#ffe0a0', 700, maxw=58)))
soda('#1f7a3c', '#0e4f26', lambda c, X: (c.word(X, 34, 'Somersby', 'pacifico', 16, '#ffffff', maxw=56), art(c, 'apple', X, 56, 9)), sugar=1)
soda('#1d4fae', '#0c2f7a', lambda c, X: (c.oval(X, 34, 19, 19, '#ffffff'), c.d.chord([(X-17.5)*Q, 16.5*Q, (X+17.5)*Q, 51.5*Q], 190, 340, fill=rgb('#e4152b')), c.d.chord([(X-17.5)*Q, 16.5*Q, (X+17.5)*Q, 51.5*Q], 10, 160, fill=rgb('#1d4fae')), c.word(X, 64, 'PEPSI', 'montserrat8', 14, '#ffffff')), sugar=1)
soda('#0c0c0d', '#1c1c1f', lambda c, X: (c.word(X, 34, 'PEPSI', 'montserrat8', 17, '#ffffff'), c.word(X, 54, 'MAX', 'montserrat8i', 20, '#2f7fe8')))
soda('#0f7a3e', '#075c2c', lambda c, X: (c.oval(X, 36, 27, 17, '#ffffff'), c.box(X-27, 30, 54, 12, '#101010'), c.word(X, 36, 'Heineken', 'rokkitt', 13, '#ffffff', maxw=50), art(c, 'star', X, 23, 4), c.txt(X, 63, 'Lager', 'heebo', 7, '#ffffff', 700)))
soda('#f3c11a', '#d99a0c', lambda c, X: (beer_(c, X, 'מכבי', 'secular', '#ffffff', '#17479e', '#ffffff', 'בירה בהירה'),), t='#17479e')
soda('#17120f', '#2f1c10', lambda c, X: (c.word(X, 32, 'נשר', 'secular', 26, '#f3c437'), c.txt(X, 53, 'מאלט · בירה שחורה', 'heebo', 7, '#ffffff', 700, maxw=58)), sugar=1)
soda('#0f8f4a', '#066a34', lambda c, X: (c.word(X, 34, 'TUBORG', 'playfair-900i', 16, '#ffffff', out=(1.2, '#c8a03a'), maxw=54), c.poly([(X-9, 22), (X-6, 14), (X-3, 20), (X, 12), (X+3, 20), (X+6, 14), (X+9, 22)], '#d8202a'), c.txt(X, 60, 'GREEN · 5%', 'heebo', 7, '#ffffff', 700)))
def pet(a, b, f, liq, sub='בקבוק 1.5 ליטר', t='#ffffff'):
    i = len(sets.get('pet', [])); c = C(144, 48); c.grad(0, 0, 144, 48, a, b); [f(c, X) or c.txt(X, 42, sub, 'heebo', 6, t, 600) for X in (36, 108)]; c.box(0, 0, 144, 1.5, light(b, .4)); c.box(0, 46.5, 144, 1.5, dark(b, .8)); add('pet', 'pet%d' % i, c, [8.6, 31, 8.6], liq)
no = lambda *a: None
pet('#0f5fb4', '#0a3f86', lambda c, X: no(c.word(X, 20, 'נביעות', 'secular', 26, '#ffffff', maxw=62), leaf(c, X-24, 34, 10, -.2, '#8fd0ee')), '#cfe6f2')
pet('#1f8fd0', '#ffffff', lambda c, X: no(c.word(X, 18, 'מי עדן', 'secular', 24, '#ffffff', out=(1.6, '#0d4d86'), maxw=62), c.poly([(X-32, 38), (X-12, 28), (X+4, 36), (X+20, 26), (X+34, 38)], '#4a9a5a')), '#cfe6f2', t='#0d4d86')
pet('#f4d21a', '#e0b400', lambda c, X: no(c.word(X, 18, 'Schweppes', 'playfair-900i', 18, '#ffffff', out=(1.8, '#1a2a5a'), maxw=64), c.txt(X, 33, 'סודה', 'secular', 11, '#1a2a5a')), '#d8e9f2', t='#1a2a5a')
pet('#e4101c', '#b50812', lambda c, X: no(c.mark('cocacola', X, 20, 62, 26)), '#2a100a')
pet('#cfe04a', '#4f9a43', lambda c, X: no(c.word(X, 14, 'פריגת', 'secular', 17, '#ffffff', out=(1.5, '#1f6a2c')), c.txt(X, 31, 'לימונענע', 'fred', 14, '#1f4d28', maxw=60)), '#e6e88a', t='#1f4d28')
pet('#ff8f1c', '#ee6a08', lambda c, X: no(c.word(X, 19, 'תפוזינה', 'fred', 23, '#ffffff', 700, out=(1.8, '#1f7a3a'), maxw=64), c.oval(X+25, 34, 5, 5, '#ffc04a')), '#f2a22e')
pet('#5b2a6e', '#8c4aa3', lambda c, X: no(c.word(X, 14, 'פריגת', 'secular', 17, '#ffffff', out=(1.5, '#1f6a2c')), c.txt(X, 31, 'ענבים', 'fred', 15, '#f0d8f8')), '#4a1f4e')
pet('#a7c94a', '#5f8f2c', lambda c, X: no(c.word(X, 14, 'ספרינג', 'secular', 18, '#ffffff', out=(1.5, '#1f6a2c')), c.txt(X, 31, 'תפוחים', 'fred', 15, '#1f4d28')), '#d8b44a')
pet('#f7a23a', '#d9541f', lambda c, X: no(c.word(X, 16, 'FUZE TEA', 'montserrat8i', 15, '#ffffff', out=(1.2, '#8a2a0c'), maxw=62), c.txt(X, 32, 'תה אפרסק', 'heebo', 11, '#fff2d8', 800)), '#b5651e')
pet('#8a4a1f', '#5b2a10', lambda c, X: no(c.word(X, 16, 'יטבתה', 'secular', 21, '#ffffff', out=(1.4, '#1f7a3a')), c.txt(X, 32, 'שוקו', 'fred', 14, '#ffe08a')), '#6b4128')
def label(bg, f, grp, col): i = len([1 for g in ('wine', 'spirit') for _ in sets.get(g, [])]); c = C(68, 80, bg); f(c); add(grp, 'lab%d' % i, c, [7.6, 31, 7.6] if grp == 'wine' else [8, 28, 8], col)
def frame(c, t, bg, r=1): c.box(2.5, 2.5, 63, 75, t, r); c.box(3.6, 3.6, 60.8, 72.8, bg, r)
label('#f1e8d2', lambda c: (c.box(0, 0, 68, 26, '#1a1a1c'), [c.box(20+x*4.2, 5+y*4.2, 3.6, 3.6, R.choice(['#d9a441', '#b3602a', '#f0d890', '#7a3a1c', '#e8c060'])) for x in range(7) for y in range(4)], c.word(34, 38, 'ירדן', 'frank', 22, '#1a1a1c', 900), c.word(34, 53, 'YARDEN', 'cinzel', 10, '#7a5a1c'), c.txt(34, 65, 'קברנה סוביניון · 2023', 'heebo', 6.5, '#333333', 600, maxw=58)), 'wine', '#171d16')
label('#fbf7ec', lambda c: (c.word(34, 24, 'BARKAN', 'cinzel', 15, '#6a1420', maxw=58), c.box(10, 34, 48, 1, '#c9a24a'), c.txt(34, 46, 'ברקן קלאסיק', 'frank', 12, '#6a1420', 800, maxw=56), c.txt(34, 60, 'מרלו · 2024', 'heebo', 7, '#444444', 600)), 'wine', '#1c2a1c')
label('#ffffff', lambda c: (c.poly([(6, 34), (24, 14), (34, 20), (44, 12), (62, 34)], '#8aa03f'), c.word(34, 46, 'TABOR', 'cinzel', 15, '#33401a', maxw=56), c.txt(34, 60, 'תבור · שרדונה 2025', 'heebo', 7, '#444444', 600, maxw=58)), 'wine', '#8b8c3a')
label('#f9e6df', lambda c: (c.word(34, 26, 'Recanati', 'playfair-900i', 16, '#a63a52', maxw=58), c.box(16, 38, 36, .8, '#a63a52'), c.txt(34, 48, 'ריקנאטי', 'frank', 12, '#a63a52', 700), c.txt(34, 62, 'רוזה 2025', 'heebo', 7.5, '#7a2a3a', 600)), 'wine', '#e9a08e')
label('#10243a', lambda c: (c.word(34, 26, 'GAMLA', 'cinzel', 16, '#e8d9a8', maxw=58), c.txt(34, 44, 'גמלא', 'frank', 15, '#ffffff', 800), c.txt(34, 60, 'סוביניון בלאן', 'heebo', 7.5, '#cfd8e2', 600)), 'wine', '#9aa65a')
label('#ffffff', lambda c: (c.box(0, 0, 68, 12, '#7a1420'), c.word(34, 28, 'כרמל', 'frank', 22, '#7a1420', 900), c.word(34, 45, 'CARMEL', 'cinzel', 10, '#444444'), c.txt(34, 60, 'סלקטד · שיראז 2024', 'heebo', 7, '#444444', 600, maxw=58)), 'wine', '#20160f')
label('#e9d28a', lambda c: (frame(c, '#7a5a1c', '#f3e3ae'), c.word(34, 28, 'Blanc de Blancs', 'playball', 13, '#4a3510', maxw=56), c.txt(34, 46, 'ירדן · יין מבעבע', 'frank', 9, '#4a3510', 700, maxw=56), art(c, 'bub', 34, 62, 7)), 'wine', '#1e3a22')
label('#ffffff', lambda c: (c.box(0, 0, 68, 22, '#1f5aa3'), elite(c, 34, 11, 30), c.txt(34, 40, 'ערק', 'secular', 26, '#1f5aa3'), c.txt(34, 60, 'אניס · 700 מ"ל', 'heebo', 7.5, '#1f5aa3', 700)), 'spirit', '#e9f0f2')
label('#eaf3f8', lambda c: (c.word(34, 26, 'ABSOLUT', 'anton', 21, '#1a3f8f', maxw=60), c.word(34, 44, 'VODKA', 'anton', 13, '#1a3f8f'), c.lines(12, 55, 44, 4, '#8aa0c0', 4, .8)), 'spirit', '#eaf3f8')
label('#1a5a3a', lambda c: (c.box(4, 18, 60, 30, '#f3e6c0'), c.word(34, 33, "GORDON'S", 'playfair-900', 14, '#a3201c', maxw=56), c.word(34, 58, 'DRY GIN', 'montserrat8', 9, '#f3e6c0')), 'spirit', '#bfe0d2')
label('#c8202a', lambda c: (c.poly([(0, 56), (68, 24), (68, 44), (0, 76)], '#e8b93a'), c.word(34, 20, 'JOHNNIE', 'cinzel', 13, '#ffffff', maxw=60), c.word(34, 34, 'WALKER', 'cinzel', 13, '#ffffff', maxw=60, out=(.8, '#c8202a')), c.word(34, 50, 'RED LABEL', 'montserrat8', 8, '#5a0c10', turn=25)), 'spirit', '#b5651e')
label('#f6f1e4', lambda c: (c.oval(34, 22, 13, 13, '#c8202a'), c.poly([(22, 20), (34, 12), (46, 20), (34, 30)], '#1a1a1c'), c.word(34, 48, 'BACARDÍ', 'cinzel', 14, '#1a1a1c', maxw=60), c.txt(34, 64, 'CARTA NEGRA', 'heebo', 7, '#444444', 700)), 'spirit', '#6a3312')
label('#f2581c', lambda c: (c.box(0, 24, 68, 28, '#ffffff'), c.word(34, 38, 'APEROL', 'montserrat8', 17, '#12306a', maxw=60), c.txt(34, 64, 'APERITIVO', 'heebo', 8, '#ffffff', 800)), 'spirit', '#e8501c')
label('#f7efd2', lambda c: (frame(c, '#b3201f', '#f7efd2'), c.word(34, 26, 'Jose', 'playfair-900i', 14, '#1a1a1c'), c.word(34, 42, 'Cuervo', 'playfair-900i', 17, '#1a1a1c', maxw=56), c.txt(34, 62, 'TEQUILA', 'heebo', 9, '#b3201f', 800)), 'spirit', '#e8c86a')
label('#121212', lambda c: (c.word(34, 20, "JACK DANIEL'S", 'rokkitt', 13, '#ffffff', maxw=60), c.word(34, 38, 'Old No.7', 'playball', 13, '#ffffff'), c.txt(34, 56, 'TENNESSEE', 'heebo', 7, '#ffffff', 700), c.txt(34, 66, 'WHISKEY', 'heebo', 8, '#ffffff', 800)), 'spirit', '#8a4312')
label('#e8dcb4', lambda c: (c.poly([(0, 0), (68, 0), (68, 14), (0, 26)], '#1f6a3a'), c.word(34, 38, 'JAMESON', 'cinzel', 14, '#7a1a1c', maxw=60), c.txt(34, 58, 'IRISH WHISKEY', 'heebo', 7, '#1f4a2a', 800)), 'spirit', '#2f6a3a')
label('#c8161e', lambda c: (c.box(0, 26, 68, 26, '#ffffff'), c.word(34, 39, 'CAMPARI', 'montserrat8', 14, '#c8161e', maxw=60), c.txt(34, 64, 'MILANO', 'heebo', 8, '#ffffff', 800)), 'spirit', '#d0121c')
label('#e9641a', lambda c: (c.box(3, 20, 62, 34, '#173f2a'), c.word(34, 32, 'Jägermeister', 'playfair-900', 11, '#f3e0b0', maxw=58), c.oval(34, 45, 5, 5, '#d8a441'), c.txt(34, 66, '35% · 700 ml', 'heebo', 7, '#1a1a1a', 700)), 'spirit', '#173a22')
def beer(bg, f, col): i = len(sets.get('beer', [])); c = C(64, 64, bg); f(c); add('beer', 'beer%d' % i, c, [6.4, 23, 6.4], col)
beer('#8a1018', lambda c: (c.oval(32, 32, 30, 30, '#e6bd58'), c.oval(32, 32, 28, 28, '#a0141c'), art(c, 'star', 32, 17, 7), c.word(32, 33, 'GOLDSTAR', 'cinzel', 13, '#ffffff', maxw=52), c.txt(32, 47, 'גולדסטאר', 'secular', 9, '#ffe0a0')), '#4a240e')
beer('#17479e', lambda c: (c.oval(32, 32, 30, 30, '#ffffff'), c.oval(32, 32, 28, 28, '#17479e'), c.word(32, 30, 'מכבי', 'secular', 24, '#ffffff', maxw=48), c.txt(32, 47, 'MACCABEE', 'heebo', 7.5, '#ffd24a', 800)), '#5a2c10')
beer('#0b6b3a', lambda c: (c.oval(32, 32, 30, 30, '#ffffff'), c.oval(32, 32, 28.5, 28.5, '#0b6b3a'), c.mark('carlsberg', 32, 30, 48, 24) or c.word(32, 30, 'Carlsberg', 'yellowtail', 19, '#ffffff', maxw=50), c.txt(32, 47, 'DANISH PILSNER', 'heebo', 5.5, '#ffffff', 700)), '#1c4a2a')
beer('#0f8f4a', lambda c: (c.oval(32, 32, 30, 30, '#d8b24a'), c.oval(32, 32, 28, 28, '#0f8f4a'), c.poly([(22, 20), (25, 10), (29, 17), (32, 8), (35, 17), (39, 10), (42, 20)], '#d8202a'), c.word(32, 33, 'TUBORG', 'playfair-900i', 14, '#ffffff', maxw=50), c.txt(32, 47, 'טובורג', 'secular', 9, '#ffffff')), '#1c4a2a')
beer('#0f6a34', lambda c: (c.oval(32, 32, 30, 22, '#ffffff'), c.box(2, 26, 60, 13, '#111111'), c.word(32, 32.5, 'Heineken', 'rokkitt', 15, '#ffffff', maxw=54), art(c, 'star', 32, 18, 5)), '#1f5a2c')
beer('#f3e7c4', lambda c: (c.word(32, 24, 'Corona', 'playball', 21, '#17479e', maxw=54), c.word(32, 40, 'EXTRA', 'montserrat8', 9, '#c8961c'), c.poly([(24, 58), (28, 50), (32, 56), (36, 50), (40, 58)], '#d8a441')), '#e8dca0')
beer('#c8202a', lambda c: (c.oval(32, 32, 27, 27, '#ffffff'), c.word(32, 29, 'Stella', 'playball', 18, '#c8202a', maxw=46), c.word(32, 43, 'ARTOIS', 'cinzel', 9, '#c8202a')), '#1f5a2c')
beer('#ffffff', lambda c: (c.oval(32, 32, 30, 30, '#17479e'), c.oval(32, 32, 28, 28, '#ffffff'), c.word(32, 27, 'Weihen-', 'playfair-900', 11, '#17479e'), c.word(32, 39, 'stephaner', 'playfair-900', 11, '#17479e', maxw=48)), '#6a3a14')
# ---------------------------------------------------------------- the fridge
def carton(a, f, sub='1 ליטר', t='#ffffff'): i = len(sets.get('carton', [])); c = C(64, 134, a); f(c); c.txt(32, 129, sub, 'heebo', 6.5, t, 700); add('carton', 'mil%d' % i, c, [7.2, 21, 7.2], a)
for a, k in (('#1667b1', '3%'), ('#3aa8dc', '1%')): carton('#ffffff', lambda c: (c.box(0, 0, 64, 30, a), tnuva(c, 32, 15, 44), c.txt(32, 45, 'חלב', 'fred', 28, a, 700), c.word(32, 68, k, 'rubik', 21, a, 900), c.box(0, 82, 64, 52, light(a, .15)), c.oval(32, 124, 50, 18, '#58a83c'), cow(c, 28, 104, 17)))
alpro = lambda a, b, n, what: (lambda c: (c.word(32, 20, 'alpro', 'fred', 25, '#ffffff', 700, maxw=56), c.txt(32, 42, n, 'fred', 17, '#ffffff', 600, maxw=58), c.txt(32, 56, 'משקה · ללא סוכר', 'heebo', 7, '#ffffff', 700), c.oval(32, 98, 27, 27, b), art(c, what, 32, 97, 21)))
carton('#c98a2c', alpro(0, '#f3dfae', 'שיבולת שועל', 'wheat')); carton('#2f8a4a', alpro(0, '#d8efc0', 'סויה', 'pea')); carton('#3a7ab8', alpro(0, '#e8d8be', 'שקדים', 'nut'))
def palm(c, x, y, r): c.line([(x, y+r), (x+r*.12, y-r*.2)], '#7a4a24', r*.16); [leaf(c, x+r*.12, y-r*.2, r*.95, a, '#2f8a3a') for a in (-2.9, -2.3, -1.6, -.9, -.25)]; return c
yotv = lambda n, b: (lambda c: (c.box(0, 0, 64, 34, '#ffffff'), palm(c, 14, 17, 11), c.word(40, 18, 'יטבתה', 'secular', 17, '#1f7a3a', maxw=40), c.txt(32, 54, n, 'fred', 25, '#ffffff', 700, maxw=58), c.oval(32, 98, 25, 25, b), art(c, 'choc' if b != '#efe0c8' else 'bean', 32, 97, 19)))
carton('#8a4a1f', yotv('שוקו', '#f3d9a0')); carton('#b08a5e', yotv('אייס קפה', '#efe0c8'))
def tub(a, b, f, t='#ffffff', lid=True):
    """printed round the tub (twice) and on the lid; f(c, x, y, w)"""
    i = len(sets.get('tub', [])); c = C(148, 42, a); [f(c, X, 21, 66) for X in (37, 111)]; c.box(0, 0, 148, 3, b); add('tub', 'tub%d' % i, c, [9.6, 7, 9.6], a)
    if i < 6: d = C(62, 62, '#ffffff'); d.oval(31, 31, 30.5, 30.5, b); d.oval(31, 31, 28, 28, a); f(d, 31, 31, 50); m = Image.new('L', d.im.size, 255); ImageDraw.Draw(m).ellipse([1.5, 1.5, 62*Q-2.5, 62*Q-2.5], fill=0); d.im.paste((255, 255, 255), (0, 0), m); d.oval(31, 31, 30, 30, b, 2); add('lid', 'lid%d' % i, d, [9.6, 9.6, 0], a)
def cottage(c, x, y, w): k = w/66; c.box(x-w/2, y+7*k, w, 14*k, '#4fa03a') if w > 60 else None; house(c, x+17*k, y+7*k, 7*k); c.word(x-8*k, y-3*k, "קוטג'", 'fred', 21*k, '#ffffff', 700, out=(1.5*k, '#17479e')); tnuva(c, x-22*k, y+13*k, 18*k) if w > 60 else tnuva(c, x, y-20*k, 26*k)
tub('#8fcdf0', '#ffffff', cottage)
tub('#ffffff', '#1f63b0', lambda c, x, y, w: (c.word(x, y-w*.05, 'סקי', 'fred', w*.42, '#d8202a', 700, out=(1.2, '#ffffff')), c.txt(x, y+w*.20, 'גבינה לבנה 5%', 'heebo', w*.115, '#1f4f96', 800, maxw=w*.86)))
tub('#d8342c', '#ffffff', lambda c, x, y, w: (c.word(x, y-w*.07, 'שמנת חמוצה', 'secular', w*.23, '#ffffff', maxw=w*.92), c.txt(x-w*.2, y+w*.16, '15%', 'rubik', w*.18, '#ffffff', 900), tnuva(c, x+w*.17, y+w*.16, w*.36)))
tub('#ffffff', '#1a56b0', lambda c, x, y, w: (c.word(x, y-w*.05, 'דנונה', 'rubik', w*.30, '#1a4fa8', 900), c.poly([(x-w*.30, y+w*.11), (x+w*.30, y+w*.08), (x+w*.30, y+w*.12), (x-w*.30, y+w*.15)], '#e0202a'), c.txt(x, y+w*.22, 'יוגורט 3%', 'heebo', w*.10, '#1a4fa8', 700)))
tub('#e9b64a', '#c8161e', lambda c, x, y, w: (achla(c, x, y-w*.05, w*.62), c.txt(x, y+w*.21, 'חומוס', 'secular', w*.17, '#6a1a10')))
tub('#6a3a7a', '#f0dcf2', lambda c, x, y, w: (tzabar(c, x, y-w*.07, w*.40), c.txt(x, y+w*.21, 'חצילים במיונז', 'secular', w*.14, '#ffffff', maxw=w*.86)))
tub('#efe2c4', '#c8161e', lambda c, x, y, w: (achla(c, x, y-w*.05, w*.62), c.txt(x, y+w*.21, 'טחינה', 'secular', w*.17, '#5a2a10')))
tub('#c0301c', '#ffd76a', lambda c, x, y, w: (tzabar(c, x, y-w*.07, w*.40), c.txt(x, y+w*.21, 'סלט טורקי', 'secular', w*.15, '#ffffff')))
tub('#5a2a14', '#ffffff', lambda c, x, y, w: (c.oval(x, y-w*.22, w*.40, w*.12, '#ffffff'), c.word(x, y+w*.05, 'מילקי', 'fred', w*.33, '#ffffff', 700, out=(1.6, '#d8202a'))))
# ---------------------------------------------------------------- snacks and sweets
def snack(a, b, f, w=1):
    i = len(sets.get('snack', [])); c = C(104, 142); c.grad(0, 0, 104, 142, a, b); f(c); [c.box(0, y, 104, 6, dark(b if y else a, .72)) for y in (0, 136)]; [c.line([(x, 0), (x, 6)], light(a, .3), .4) or c.line([(x, 136), (x, 142)], light(b, .3), .4) for x in range(2, 104, 3)]; warn(c, 95, 127, w); add('snack', 'snk%d' % i, c, [18, 25, 7], a)
crisps = lambda c, y=100, r=30: art(c, 'crisp', 52, y, r)
def sticks(c, x, y, r, col='#d99a4a', lo='#9a5a1e'): S = R.getstate(); R.seed(4); [c.line([(X-math.cos(a)*r*.32, Y-math.sin(a)*r*.32), (X+math.cos(a)*r*.32, Y+math.sin(a)*r*.32)], k, w) for X, Y, a in [(x+R.uniform(-1, 1)*r, y+R.uniform(-.6, .6)*r, R.uniform(0, 3.1)) for _ in range(22)] for k, w in ((lo, r*.17), (col, r*.11))]; R.setstate(S)
snack('#e01f26', '#a80e18', lambda c: (c.oval(52, 41, 33, 31, '#ffd21f'), c.poly([(0, 38), (104, 28), (104, 60), (0, 70)], '#c8101c'), c.word(52, 49, "תפוצ'יפס", 'fred', 26, '#ffffff', 700, maxw=94, turn=5), c.txt(52, 78, 'טעם טבעי', 'rubik', 11, '#ffffff', 800), crisps(c, 109, 24)), 2)
snack('#4aa53a', '#1f6f2a', lambda c: (osem(c, 84, 17, 28), c.word(52, 46, 'ביסלי', 'rubik', 40, '#ffffff', 900, out=(2.6, '#7a1a10'), maxw=90, turn=8, skew=.18), c.txt(52, 72, 'בטעם בצל', 'rubik', 13, '#fff2a0', 800), sticks(c, 52, 108, 31)), 2)
snack('#ffd52a', '#f7941d', lambda c: (osem(c, 84, 17, 28), c.word(52, 46, 'במבה', 'fred', 42, '#ffffff', 700, out=(3, '#1f4fa8'), maxw=92, turn=4), c.txt(52, 72, 'חטיף בוטנים', 'rubik', 12, '#1f4fa8', 800), puffs(c, 52, 106, 33)), 1)
snack('#1f5fb0', '#123f86', lambda c: (c.word(52, 34, 'בייגל', 'fred', 32, '#ffd23a', 700, maxw=90), c.word(52, 58, 'בייגל', 'fred', 32, '#ffffff', 700, maxw=90), c.txt(52, 77, 'שטוחים · שומשום', 'rubik', 10, '#ffffff', 700), art(c, 'pret', 52, 104, 30)), 1)
snack('#ffd21f', '#f0a010', lambda c: (elite(c, 82, 17, 28), c.poly([(0, 32), (104, 24), (104, 60), (0, 68)], '#d3141e'), c.word(52, 46, 'אפרופו', 'secular', 30, '#ffffff', maxw=94, turn=4), [(c.poly([(x-1.6*math.cos(a+.3), y-1.6*math.sin(a+.3)), (x+21*math.cos(a-.12), y+21*math.sin(a-.12)), (x+21*math.cos(a+.72), y+21*math.sin(a+.72))], '#a8641a'), c.poly([(x, y), (x+20*math.cos(a), y+20*math.sin(a)), (x+20*math.cos(a+.6), y+20*math.sin(a+.6))], '#f3bf55'), c.oval(x+19*math.cos(a+.3), y+19*math.sin(a+.3), 6, 5, '#8a4a14')) for x, y, a in ((24, 92, .3), (56, 84, .9), (80, 112, 2.6), (40, 118, -.5), (72, 90, .2))]), 1)
snack('#1a1a1c', '#3a0a08', lambda c: (c.poly([(52, 12), (92, 78), (12, 78)], '#f26a10'), c.poly([(52, 24), (82, 73), (22, 73)], '#c8141c'), c.word(52, 56, 'Doritos', 'bowlby', 24, '#ffffff', out=(1.8, '#111111'), maxw=92, turn=4), c.txt(52, 86, 'גריל', 'rubik', 13, '#ffb020', 900), [c.poly([(x, y-10), (x+11, y+8), (x-10, y+7)], k) for x, y, k in ((30, 112, '#e89a24'), (54, 106, '#f4b23c'), (76, 114, '#dd8a1a'), (44, 124, '#f0a830'))]), 2)
snack('#c84a1c', '#7a1f0e', lambda c: (osem(c, 84, 17, 28), c.word(52, 46, 'ביסלי', 'rubik', 40, '#ffffff', 900, out=(2.6, '#3a0f08'), maxw=90, turn=8, skew=.18), c.txt(52, 72, 'בטעם גריל', 'rubik', 13, '#ffd23a', 800), [([c.oval(x+k*5, y+k*2.2, 4.6, 6.2, '#8a4312') for k in range(-2, 3)], [c.oval(x+k*5-.6, y+k*2.2-.8, 3.2, 4.8, '#d08a3a') for k in range(-2, 3)]) for x, y in ((30, 98), (66, 92), (48, 114), (78, 116))]), 2)
snack('#ff8a10', '#e85f05', lambda c: (c.word(52, 42, 'Cheetos', 'titan', 26, '#ffffff', out=(2.4, '#c8141c'), maxw=92, turn=7), c.txt(52, 68, "צ'יטוס · גבינה", 'rubik', 11, '#ffffff', 800), sticks(c, 52, 106, 32, '#ffc24a', '#b8440a')), 2)
snack('#1a5fb8', '#0c3f8a', lambda c: (c.word(52, 42, 'OREO', 'titan', 36, '#ffffff', out=(2.6, '#7fc3f0'), maxw=88), [(c.oval(x, y, 20, 15, '#17120f'), c.oval(x, y-3, 20, 15, '#ffffff'), c.oval(x, y-7, 20, 15, '#241b16'), c.txt(x, y-7, 'OREO', 'heebo', 7, '#4a3c34', 900)) for x, y in ((36, 92), (66, 112))]), 2)
snack('#f7c531', '#e89a12', lambda c: (osem(c, 84, 17, 28), c.word(52, 44, 'פתי בר', 'secular', 32, '#1f3f8f', out=(1.6, '#ffffff'), maxw=92), c.txt(52, 68, 'ביסקוויט · 500 גרם', 'heebo', 10, '#1f3f8f', 700), [(c.box(x, y, 40, 26, '#a8641c', 3), c.box(x+1, y+1, 38, 23, '#dca24a', 3), [c.oval(x+6+a*7, y+6+b*6.5, .9, .9, '#a8641c') for a in range(5) for b in range(3)]) for x, y in ((10, 80), (50, 94), (22, 106))]), 1)
snack('#ffcf1c', '#f2ab00', lambda c: (c.word(52, 36, 'HARIBO', 'titan', 27, '#d8141c', out=(1.6, '#ffffff'), maxw=92), c.txt(52, 60, 'Goldbären', 'rubik', 12, '#17479e', 800), [(c.oval(x, y+4, 7, 9, k), c.oval(x, y-7, 5.4, 5.4, k), c.oval(x-4.5, y-11, 2, 2, k), c.oval(x+4.5, y-11, 2, 2, k)) for x, y, k in ((22, 92, '#d8202a'), (44, 88, '#3a9a3a'), (66, 92, '#f08a1c'), (86, 90, '#f7e04a'), (32, 116, '#f7e04a'), (56, 116, '#d8202a'), (78, 116, '#3a9a3a'))]), 1)
snack('#1fb0d8', '#0a7aa8', lambda c: (c.word(52, 44, 'קליק', 'rubik', 46, '#ffffff', 900, out=(2.4, '#5a2a10'), maxw=88, turn=5), c.txt(52, 74, 'כריות', 'rubik', 14, '#ffffff', 800), [(c.box(x-10, y-8, 20, 16, '#3b1d10', 4), c.box(x-8, y-7, 16, 8, '#7a4522', 3)) for x, y in ((26, 96), (54, 92), (80, 100), (38, 118), (66, 118))]), 2)
snack('#8a4a20', '#4a200c', lambda c: (osem(c, 84, 17, 28), c.word(52, 46, 'במבה', 'fred', 42, '#ffffff', 700, out=(3, '#c8461c'), maxw=92, turn=4), c.txt(52, 72, 'במילוי נוגט', 'rubik', 12, '#ffd9a0', 800), puffs(c, 52, 106, 33, '#e8b45a', 10, '#8a4a18')), 2)
snack('#ffd21f', '#f5b400', lambda c: (c.word(52, 46, "m&m's", 'titan', 32, '#5a2a10', out=(2.4, '#ffffff'), maxw=90), c.txt(52, 72, 'בוטנים', 'rubik', 13, '#5a2a10', 800), [(c.oval(x, y, 9, 8, k), c.txt(x, y, 'm', 'heebo', 8, '#ffffff', 800)) for x, y, k in ((22, 94, '#d8202a'), (44, 90, '#2f8ad0'), (66, 94, '#3a9a3a'), (86, 92, '#f08a1c'), (32, 114, '#8a4a20'), (56, 114, '#f0c81c'), (78, 114, '#d8202a'))]), 2)
def bar(a, b, f): i = len(sets.get('bar', [])); c = C(112, 50); c.grad(0, 0, 112, 50, a, b); f(c); add('bar', 'bar%d' % i, c, [15, 6.6, 1.4], a)
para = lambda a, sub, col='#ffffff': (lambda c: (elite(c, 95, 9, 22), c.oval(24, 32, 21, 15, '#8fc65a'), cow(c, 22, 30, 11), c.word(74, 24, 'פרה', 'fred', 25, col, 700, maxw=60), c.txt(74, 41, sub, 'heebo', 8.5, col, 700, maxw=62)))
bar('#d8161e', '#a80c16', para(0, 'שוקולד חלב · 100 גרם')); bar('#1c1512', '#3a2014', para(0, 'מריר 60%', '#f0c96a'))
bar('#7a1218', '#3f0a0c', lambda c: (c.oval(56, 25, 50, 19, '#d3141e'), c.word(56, 24, 'פסק זמן', 'secular', 25, '#ffffff', out=(1.4, '#5a0a0e'), maxw=92), c.txt(56, 44, 'קרם אגוזים', 'heebo', 7.5, '#ffe0a0', 700)))
bar('#e2141c', '#b80c14', lambda c: (c.oval(56, 24, 46, 18, '#ffffff'), c.oval(56, 24, 44, 16.4, '#d8101a'), c.word(56, 23, 'כיף כף', 'fred', 25, '#ffffff', 700, maxw=78), elite(c, 98, 43, 18)))
bar('#ffd21f', '#f0a412', lambda c: (c.word(58, 22, 'טורטית', 'fred', 25, '#d3141e', 700, out=(1.6, '#ffffff'), maxw=92, turn=3), art(c, 'nut', 18, 36, 10), elite(c, 94, 42, 20)))
bar('#17479e', '#0c2f74', lambda c: (c.word(56, 21, "אנרג'י", 'rubik', 25, '#ffb81f', 900, maxw=88, skew=.2), c.txt(56, 40, 'בוטנים ושוקולד', 'heebo', 8.5, '#ffffff', 700), osem(c, 97, 41, 18)))
bar('#f6efe0', '#e2d2b4', para(0, 'שוקולד לבן', '#b3141c'))
bar('#4a1f6a', '#2f1048', lambda c: (c.word(56, 21, 'מקופלת', 'secular', 24, '#ffd24a', maxw=92), [c.line([(10+j*4, 42+(j%2)*3), (14+j*4, 45-(j%2)*3)], '#8a5a3a', 2) for j in range(18)], elite(c, 97, 39, 20)))
bar('#ffffff', '#f0ece4', lambda c: (c.word(40, 20, 'kinder', 'fred', 23, '#1a1a1c', 700, maxw=60), c.word(80, 34, 'bueno', 'fred', 21, '#d3141e', 700, maxw=52)))
bar('#e2141c', '#c00c14', lambda c: (c.oval(56, 25, 47, 19, '#ffffff'), c.oval(56, 25, 44, 16.5, '#d8101a'), c.word(56, 25, 'KitKat', 'titan', 23, '#ffffff', maxw=76, skew=.15)))
bar('#c8961c', '#a87410', lambda c: c.word(56, 25, 'TWIX', 'titan', 30, '#d3141e', out=(2, '#ffffff'), maxw=92, skew=.2))
bar('#5a2a14', '#3f1a0c', lambda c: (c.poly([(4, 12), (108, 8), (108, 40), (4, 44)], '#ffffff'), c.poly([(6, 14), (106, 10), (106, 38), (6, 42)], '#17479e'), c.word(56, 26, 'SNICKERS', 'montserrat8i', 17, '#d3141e', out=(1.6, '#ffffff'), maxw=92, turn=2)))
bar('#7a5ab8', '#5a3a9a', lambda c: (c.word(56, 21, 'Milka', 'pacifico', 22, '#ffffff', maxw=88), cow(c, 88, 38, 8, '#c8b0e8', '#ffffff')))
bar('#f3e2b0', '#e8d08a', lambda c: (c.word(56, 22, 'TOBLERONE', 'montserrat8', 16, '#c8141c', maxw=100), [c.poly([(10+j*13, 46), (16.5+j*13, 34), (23+j*13, 46)], '#8a5a2a') for j in range(7)]))
bar('#1f7a3a', '#0f5426', lambda c: (c.word(56, 21, 'אגוזי', 'secular', 27, '#ffd24a', maxw=88), art(c, 'nut', 20, 38, 9), elite(c, 96, 41, 20)))
bar('#e8541c', '#c83a0c', lambda c: (c.word(56, 22, 'טעמי', 'fred', 29, '#ffffff', 700, out=(1.8, '#7a1a08'), maxw=84), elite(c, 96, 41, 20)))
bar('#f7f2e4', '#ffd23a', lambda c: (c.word(56, 18, 'Loacker', 'playfair-900', 20, '#c8141c', maxw=92), c.txt(56, 39, 'וופל לימון', 'heebo', 9, '#5a3a10', 700)))
def small(a, f): i = len(sets.get('small', [])); c = C(62, 44, a); f(c); add('small', 'sml%d' % i, c, [8, 5.4, 2.6], a)
small('#1a6ac0', lambda c: (c.word(31, 20, 'ORBIT', 'montserrat8i', 17, '#ffffff', maxw=54), c.txt(31, 36, 'ספירמינט', 'heebo', 8, '#a8f0d8', 700)))
small('#d8202a', lambda c: (c.poly([(0, 10), (62, 4), (62, 30), (0, 36)], '#17479e'), c.word(31, 20, 'בזוקה', 'rubik', 20, '#ffffff', 900, turn=5, maxw=54), c.txt(31, 39, 'BAZOOKA', 'heebo', 6.5, '#ffffff', 800)))
small('#e8f3fb', lambda c: (c.word(31, 18, 'mentos', 'fred', 19, '#1a5fb0', 700, maxw=54), c.oval(18, 36, 6, 4, '#ffffff'), c.oval(32, 36, 6, 4, '#d8ecf8'), c.oval(46, 36, 6, 4, '#ffffff')))
small('#ffb81c', lambda c: (c.oval(31, 20, 25, 13, '#f2650f'), c.word(31, 20, 'BiC', 'titan', 20, '#ffffff'), c.txt(31, 38, 'מציתים', 'heebo', 8, '#3a1a04', 800)))
small('#1a1a1a', lambda c: (c.box(0, 0, 18, 44, '#c8782c'), c.word(39, 18, 'DURACELL', 'montserrat8', 10, '#ffffff', maxw=40), c.txt(39, 33, 'AA · 4', 'heebo', 9, '#e8a24a', 800)))
small('#c23a24', lambda c: (c.word(31, 18, 'גפרורים', 'secular', 16, '#fff2d0', maxw=54), c.box(0, 34, 62, 10, '#3a1a12')))
small('#1f6fc0', lambda c: (c.word(31, 19, 'Kleenex', 'pacifico', 15, '#ffffff', maxw=54), c.txt(31, 37, 'טישו כיס', 'heebo', 8, '#d8ecff', 700)))
small('#ffffff', lambda c: (c.word(31, 17, 'BAND-AID', 'montserrat8', 12, '#d3141e', maxw=54), c.box(8, 28, 46, 9, '#e8b890', 4), c.box(24, 28, 14, 9, '#d8a070')))
small('#0f8a5a', lambda c: (c.word(31, 18, 'tic tac', 'fred', 18, '#ffffff', 700, maxw=54), c.txt(31, 36, 'מנטה', 'heebo', 8, '#d8ffe8', 700)))
small('#e83a7a', lambda c: (c.oval(31, 21, 22, 16, '#ffd21f'), c.word(31, 16, 'Chupa', 'pacifico', 11, '#d3141e'), c.word(31, 28, 'Chups', 'pacifico', 11, '#d3141e')))
# ---------------------------------------------------------------- household, body, pharmacy, animals
def clean(a, b, f): i = len(sets.get('clean', [])); c = C(72, 124); c.grad(0, 0, 72, 124, a, b); f(c); add('clean', 'cln%d' % i, c, [9, 25, 6], a)
sano = lambda c, x, y, w: egg(c, x, y, w, 'סנו', '#1748a0', edge='#ffffff', f='rubik', k=.52)
clean('#9ad83a', '#2f9a3a', lambda c: (c.word(36, 30, 'Fairy', 'pacifico', 24, '#ffffff', out=(2, '#17479e'), maxw=64, turn=6), c.txt(36, 54, 'נוזל כלים', 'rubik', 11, '#0f4a1c', 800), c.oval(36, 88, 25, 22, '#f3f7b0'), art(c, 'lemon', 36, 87, 18)))
clean('#ffffff', '#cfe0f4', lambda c: (sano(c, 36, 22, 46), c.word(36, 52, "ז'אוול", 'rubik', 22, '#d3141e', 900, maxw=64), c.txt(36, 70, 'אקונומיקה סמיכה', 'heebo', 8.5, '#17479e', 800, maxw=66), c.poly([(0, 86), (72, 76), (72, 124), (0, 124)], '#17479e'), art(c, 'drop', 36, 102, 13)))
clean('#7fc0ee', '#2f7fd0', lambda c: (c.word(36, 28, 'בדין', 'fred', 32, '#ffffff', 700, out=(1.8, '#17479e'), maxw=62), c.txt(36, 54, 'מרכך כביסה', 'heebo', 10, '#ffffff', 800), c.oval(36, 90, 24, 21, '#ffffff'), [c.ball(36+math.cos(q)*8, 90+math.sin(q)*8, 7, '#a8d0f0') for q in (0, 1.6, 3.1, 4.7)]))
clean('#1f8a4a', '#0c5a2c', lambda c: (c.oval(36, 28, 31, 17, '#ffffff'), c.word(36, 28, 'ARIEL', 'montserrat8i', 18, '#d3141e', out=(1, '#ffffff'), maxw=54), c.txt(36, 58, "ג'ל כביסה", 'rubik', 11, '#ffffff', 800), c.oval(36, 92, 23, 23, '#d3202a', 2.4), c.oval(36, 92, 13, 13, '#ffffff', 2)))
clean('#ff7a1c', '#d8420c', lambda c: (sano(c, 36, 20, 44), c.word(36, 50, 'פורטה', 'rubik', 23, '#ffffff', 900, maxw=62), c.txt(36, 68, 'מסיר שומנים', 'heebo', 10, '#fff0c0', 800), art(c, 'star', 36, 94, 20)))
clean('#3ab0e0', '#0f7ab8', lambda c: (sano(c, 36, 20, 44), c.word(36, 50, 'קליר', 'rubik', 25, '#ffffff', 900), c.txt(36, 68, 'לחלונות', 'heebo', 10, '#ffffff', 800), art(c, 'bub', 36, 96, 21)))
clean('#2f8a5a', '#145a34', lambda c: (sano(c, 36, 20, 44), c.word(36, 50, 'רצפות', 'rubik', 23, '#ffffff', 900, maxw=62), c.txt(36, 68, 'ניחוח אורן', 'heebo', 10, '#d8f0d0', 800), art(c, 'mint', 36, 94, 20)))
clean('#ffffff', '#f3d8c0', lambda c: (c.word(36, 30, 'נקה 7', 'secular', 24, '#d3141e', maxw=62), c.txt(36, 52, 'סבון ידיים', 'heebo', 10, '#7a3a1c', 800), c.oval(36, 88, 24, 22, '#f7ead8'), art(c, 'nut', 36, 87, 17)))
def cream(a, b, f): i = len(sets.get('cream', [])); c = C(50, 104); c.grad(0, 0, 50, 104, a, b); f(c); add('cream', 'crm%d' % i, c, [6, 16, 4.4], a)
cream('#ffffff', '#ffe6b8', lambda c: (c.word(25, 24, 'הוואי', 'fred', 19, '#e8541c', 700, maxw=44), c.txt(25, 42, 'שמפו', 'heebo', 10, '#7a3a0c', 800), palm(c, 25, 74, 15)))
cream('#c98a3a', '#8a5a1c', lambda c: (c.txt(25, 20, 'נטורל', 'heebo', 12, '#ffffff', 800), c.txt(25, 33, 'פורמולה', 'heebo', 12, '#ffffff', 800, maxw=44), c.box(10, 44, 30, .8, '#ffffff'), c.txt(25, 56, 'מרכך ארגן', 'heebo', 8, '#fff0d0', 700, maxw=44), art(c, 'drop', 25, 80, 9)))
cream('#0a2f8a', '#061f66', lambda c: (c.oval(25, 40, 21, 21, '#0a2f8a'), c.word(25, 40, 'NIVEA', 'montserrat8', 15, '#ffffff', maxw=44), c.txt(25, 58, 'Creme', 'heebo', 8, '#ffffff', 600)))
cream('#ffb81c', '#f08a0c', lambda c: (c.txt(25, 16, 'ד"ר פישר', 'heebo', 10, '#ffffff', 800, maxw=44), c.word(25, 34, 'אולטרסול', 'rubik', 12, '#ffffff', 900, maxw=46), c.word(25, 58, '50', 'montserrat8', 24, '#ffffff'), c.txt(25, 74, 'SPF', 'heebo', 9, '#ffffff', 800), art(c, 'sun', 25, 90, 7)))
cream('#ffffff', '#e6edf4', lambda c: (c.word(25, 30, 'Dove', 'playball', 23, '#17386a', maxw=44), c.poly([(12, 50), (28, 44), (40, 48), (28, 54)], '#c8a24a'), c.txt(25, 70, 'קרם גוף', 'heebo', 9, '#17386a', 700)))
cream('#1a1a1c', '#3a2a14', lambda c: (c.word(25, 24, "L'ORÉAL", 'montserrat5', 11, '#ffffff', maxw=44), c.txt(25, 36, 'PARIS', 'heebo', 6, '#ffffff', 600), c.box(12, 46, 26, .8, '#d8b25a'), c.txt(25, 58, 'סרום לילה', 'heebo', 8.5, '#f0d9a0', 700, maxw=44)))
cream('#17181c', '#050506', lambda c: (c.word(25, 32, 'AXE', 'montserrat8', 22, '#ffffff', maxw=42), c.box(8, 48, 34, 1.2, '#4ab0e8'), c.txt(25, 62, 'BLACK', 'heebo', 9, '#4ab0e8', 800)))
cream('#e9eef0', '#c2d4da', lambda c: (c.word(25, 26, 'AHAVA', 'montserrat5', 13, '#2f5a6a', maxw=44), c.box(14, 38, 22, .8, '#2f5a6a'), c.txt(25, 50, 'ים המלח', 'heebo', 9, '#2f5a6a', 700), c.poly([(4, 92), (16, 82), (28, 90), (46, 80), (46, 98), (4, 98)], '#8ab0bc')))
def med(a, f, sub): i = len(sets.get('med', [])); c = C(96, 50, '#ffffff'); f(c); c.txt(48, 42, sub, 'heebo', 8, '#444444', 600, maxw=88); add('med', 'med%d' % i, c, [10.5, 5.6, 3], '#f4f4f4')
medw = lambda t, f, a, ink='#ffffff', s=20: (lambda c: (c.box(0, 0, 96, 33, a), c.word(48, 17, t, f, s, ink, 900, maxw=84)))
med('#d9252a', lambda c: (c.poly([(0, 0), (96, 0), (96, 28), (0, 36)], '#1f8a3a'), c.word(46, 16, 'אקמול', 'rubik', 23, '#ffffff', 900, maxw=74), c.txt(84, 8, 'teva', 'heebo', 8, '#ffffff', 800)), '500 מ"ג · 20 קפליות')
med('#d8202a', lambda c: (c.box(0, 0, 96, 33, '#c8ccd2'), c.oval(80, 16, 12, 12, '#d8202a', 3), c.oval(80, 16, 5, 5, '#d8202a'), c.word(36, 16, 'Nurofen', 'montserrat8i', 17, '#d8202a', maxw=60)), '200 מ"ג · נורופן')
med('#f08a1c', medw('Redoxon', 'montserrat8i', '#f07a12'), 'ויטמין C · 1000 מ"ג'); med('#e8b81c', medw('אלטמן', 'rubik', '#1a5fa8'), 'ויטמין D 1000 · טיפות'); med('#5a3f9a', medw('Magnox', 'montserrat8', '#5a3f9a'), 'מגנזיום · 60 כמוסות')
med('#2f7a3a', medw('Prospan', 'montserrat8', '#1f7a3a'), 'סירופ לשיעול'); med('#1748a0', medw('Hansaplast', 'montserrat8', '#1f5fb8', s=17), '40 פלסטרים'); med('#1a5a9a', medw('SYSTANE', 'montserrat8', '#1a4f94', s=18), 'טיפות עיניים')
med('#1f6fb8', medw('OMRON', 'montserrat8', '#ffffff', '#1a4fa0'), 'מדחום דיגיטלי'); med('#1a56a8', medw('Voltaren', 'montserrat8i', '#f07a1c', '#ffffff', 18), "ג'ל לכאבי שריר ומפרק"); med('#8a6a1c', medw('SOLGAR', 'cinzel', '#a8782c', '#fff2d0', 18), 'פרוביוטיקה · 30 כמוסות')
med('#7ab03a', medw('Telfast', 'montserrat8i', '#3a9ad0'), 'נגד אלרגיה · לא מרדים'); med('#c8202a', medw('Strepsils', 'montserrat8i', '#d3202a', '#ffffff', 18), 'דבש ולימון · 24 כדורים'); med('#7a2a2a', medw('Floradix', 'playfair-900', '#7a1f1c', '#f7dfa0'), 'ברזל · 250 מ"ל')
def pets(a, b, f): i = len(sets.get('pet_food', [])); c = C(88, 126); c.grad(0, 0, 88, 126, a, b); f(c); add('pet_food', 'pfd%d' % i, c, [40, 62, 14], a)
def dog(c, x, y, r, a, b): c.oval(x, y+r*.2, r*.72, r*.75, a); c.oval(x-r*.72, y+r*.1, r*.26, r*.58, b); c.oval(x+r*.72, y+r*.1, r*.26, r*.58, b); c.oval(x, y+r*.52, r*.36, r*.28, light(a, .5)); c.oval(x, y+r*.38, r*.15, r*.11, '#17120f'); [c.oval(x+q*r, y, r*.09, r*.10, '#17120f') for q in (-.28, .28)]
def cat(c, x, y, r, a): [c.poly([(x+s*r*.15, y-r*.45), (x+s*r*.62, y-r*.95), (x+s*r*.70, y-r*.1)], a) for s in (1, -1)]; c.oval(x, y+r*.12, r*.76, r*.66, a); [c.oval(x+q*r, y+r*.02, r*.11, r*.13, '#d8e04a') or c.oval(x+q*r, y+r*.02, r*.04, r*.12, '#17120f') for q in (-.3, .3)]; c.poly([(x-r*.07, y+r*.28), (x+r*.07, y+r*.28), (x, y+r*.36)], '#e08a8a')
pets('#d8202a', '#a00c14', lambda c: (c.word(44, 28, 'בונזו', 'secular', 32, '#ffd21f', out=(1.6, '#ffffff'), maxw=78), c.txt(44, 50, 'מזון לכלבים · 15 ק"ג', 'heebo', 9, '#ffffff', 700, maxw=78), dog(c, 44, 84, 27, '#c98a3f', '#7a4a1c')))
pets('#5a2a8a', '#35105a', lambda c: (c.word(44, 28, 'לה קט', 'secular', 30, '#ffffff', maxw=78), c.txt(44, 50, 'סלמון · 7.5 ק"ג', 'heebo', 9, '#ffffff', 700), cat(c, 44, 88, 28, '#8a8f98')))
pets('#ffffff', '#e8e8ea', lambda c: (c.poly([(30, 16), (34, 6), (39, 13), (44, 4), (49, 13), (54, 6), (58, 16)], '#c8141c'), c.word(44, 28, 'ROYAL CANIN', 'montserrat8', 14, '#c8141c', maxw=78), c.box(0, 40, 88, 12, '#c8141c'), c.txt(44, 46, 'גורים · גזע קטן', 'heebo', 8.5, '#ffffff', 700), dog(c, 44, 84, 25, '#f0e6d8', '#b0703a')))
pets('#1f8fc0', '#0c5a8a', lambda c: (c.word(44, 26, 'EVER', 'montserrat8i', 22, '#ffffff'), c.word(44, 46, 'CLEAN', 'montserrat8i', 22, '#ffffff'), c.txt(44, 64, 'חול מתגבש · 10 ליטר', 'heebo', 8.5, '#ffffff', 700, maxw=78), cat(c, 44, 96, 22, '#f4f4f4')))
pets('#ffd21f', '#f2a80c', lambda c: (c.word(44, 28, 'Vitakraft', 'montserrat8i', 17, '#c8141c', maxw=78), c.txt(44, 48, 'תערובת לתוכי', 'heebo', 10, '#1f5a2c', 800), c.oval(44, 86, 17, 23, '#3a9a3a'), c.oval(44, 68, 12, 12, '#f0e04a'), c.poly([(44, 68), (50, 74), (42, 78)], '#d8742a'), c.oval(40, 65, 1.6, 1.6, '#111111')))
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
def ebox(a, f, ic, n, sub, t, size=46): i = len(sets.get('ebox', [])); c = C(86, 104, a); f(c); c.icon(43, 53, ic, size, t); c.txt(43, 84, n, 'rubik', 11, t, 800, maxw=78); c.txt(43, 95, sub, 'heebo', 8, t, 500, maxw=76); add('ebox', 'ebx%d' % i, c, [14, 17, 6], a)
ebox('#101114', lambda c: c.mark('sony', 43, 17, 46, 14), 'headphones', 'WH-1000XM6', 'סינון רעשים', '#f0f0f2'); ebox('#ffffff', lambda c: c.word(43, 17, 'SAMSUNG', 'montserrat8', 13, '#1428a0', maxw=72), 'bolt', '45W', 'מטען מהיר', '#1428a0')
ebox('#ff5a1e', lambda c: c.mark('jbl', 43, 18, 40, 22), 'speaker', 'Flip 7', 'רמקול · עמיד במים', '#ffffff', 40); ebox('#ffffff', lambda c: c.word(43, 17, 'GARMIN', 'montserrat8', 15, '#111111', maxw=72), 'watch', 'Forerunner', 'שעון ריצה', '#1f7ac0')
ebox('#eef0f2', lambda c: c.word(43, 17, 'logitech', 'montserrat5', 15, '#111111', maxw=72), 'keyboard', 'MX Keys', 'עברית / אנגלית', '#22262c'); ebox('#0d0e10', lambda c: (c.word(43, 15, 'GoPro', 'montserrat8', 15, '#ffffff'), [c.box(24+j*10, 26, 8, 4, k) for j, k in enumerate(('#0a84c8', '#30a8e8', '#7fd0f8', '#ffffff'))]), 'photo_camera', 'HERO14', '5.3K', '#ffffff', 42)
ebox('#ffffff', lambda c: c.word(43, 17, 'tp-link', 'montserrat8', 15, '#2fb8c0', maxw=72), 'router', 'Archer', 'WiFi 7', '#1f6f78'); ebox('#ffffff', lambda c: (c.box(33, 7, 20, 20, '#ff6900', 6), c.word(43, 17, 'mi', 'montserrat8', 12, '#ffffff')), 'battery_charging_full', '20,000', 'סוללה ניידת', '#ff6900')
def shoes(a, f): i = len(sets.get('shoebox', [])); c = C(96, 38, a); f(c); c.box(68, 7, 24, 24, '#ffffff'); c.txt(80, 14, str(37+i*2), 'heebo', 11, '#111111', 800); [c.box(70+j*1.9, 22, 1 if j%3 else 1.5, 7, '#111111') for j in range(11)]; add('shoebox', 'shb%d' % i, c, [30, 12, 19], a)
shoes('#f4581a', lambda c: c.mark('nike', 34, 19, 50, 24)); shoes('#0b4fa0', lambda c: (c.mark('adidas', 20, 18, 24, 20), c.word(46, 20, 'adidas', 'fred', 13, '#ffffff', 600, maxw=30))); shoes('#b01018', lambda c: (c.mark('puma', 18, 18, 26, 22), c.word(46, 20, 'PUMA', 'montserrat8', 12, '#ffffff', maxw=32))); shoes('#e4e4e6', lambda c: (c.word(33, 14, 'new', 'montserrat8i', 13, '#cf1f2a'), c.word(33, 26, 'balance', 'montserrat8i', 13, '#cf1f2a', maxw=56)))
def sign(name, w, h, bg, f, cm, grp='sign'): c = C(w, h, bg); f(c); add(grp, name, c, cm)
sign('exit', 112, 44, '#0a8a4a', lambda c: (c.txt(66, 22, 'יציאה', 'heebo', 26, '#ffffff', 800), c.icon(20, 22, 'directions_run', 32, '#ffffff')), [36, 14, 2])
sign('wc', 60, 60, '#2a5a9a', lambda c: (c.icon(30, 26, 'wc', 38, '#ffffff'), c.txt(30, 51, 'שירותים', 'heebo', 10, '#ffffff', 700)), [16, 16, .5])
sign('staff', 84, 40, '#f4f4f2', lambda c: (c.txt(42, 14, 'כניסה', 'heebo', 15, '#b3201f', 800), c.txt(42, 29, 'לעובדים בלבד', 'heebo', 11, '#222222', 600)), [26, 12, .5])
sign('cam', 60, 60, '#ffd63a', lambda c: (c.icon(30, 23, 'videocam', 32, '#111111'), c.txt(30, 44, 'העסק', 'heebo', 9, '#111111', 800), c.txt(30, 53, 'מצולם', 'heebo', 9, '#111111', 800)), [14, 14, .3])
sign('ext', 48, 60, '#c8202a', lambda c: (c.icon(24, 24, 'fire_extinguisher', 32, '#ffffff'), c.txt(24, 50, 'מטף', 'heebo', 12, '#ffffff', 800)), [16, 20, .3])
sign('open', 104, 60, '#ffffff', lambda c: (c.box(2, 2, 100, 56, '#1c7a4a', 5), c.txt(52, 24, 'פתוח', 'secular', 28, '#ffffff'), c.txt(52, 46, 'בואו להתקרר', 'heebo', 10, '#d8f0e0', 600)), [30, 17, .5])
sign('back', 104, 60, '#ffffff', lambda c: (c.box(2, 2, 100, 56, '#b3281f', 5), c.txt(52, 24, 'תכף חוזרים', 'secular', 20, '#ffffff'), c.txt(52, 44, '5 דקות (באמת)', 'heebo', 10, '#ffe0d8', 600)), [30, 17, .5])
sign('sale', 84, 60, '#d6202a', lambda c: (c.txt(42, 22, '1 + 1', 'heebo', 26, '#ffffff', 900), c.txt(42, 45, 'מבצע', 'heebo', 17, '#ffe34a', 900)), [21, 15, .2])
sign('cards', 96, 30, '#ffffff', lambda c: (c.box(3, 6, 25, 18, '#1a2f7a', 2), c.mark('visa', 15.5, 15, 20, 9), c.oval(39, 15, 7.5, 7.5, '#e8202a'), c.oval(48, 15, 7.5, 7.5, '#f7a01c'), c.box(59, 6, 16, 18, '#12c4d8', 4), c.word(67, 15, 'bit', 'montserrat8', 9, '#ffffff'), c.box(78, 6, 16, 18, '#111111', 3), c.icon(86, 15, 'contactless', 13, '#ffffff')), [20, 6, .2])
sign('wifi', 84, 60, '#23272e', lambda c: (c.icon(42, 20, 'wifi', 28, '#ffffff'), c.txt(42, 42, 'סיסמה:', 'heebo', 8, '#c8ccd2', 500), c.txt(42, 51, 'tishali2026', 'heebo', 9, '#ffffff', 700)), [14, 10, .3])
sign('kosher', 64, 84, '#fbf8ee', lambda c: (c.box(3, 3, 58, 78, '#c9a24a', 1), c.box(4, 4, 56, 76, '#fbf8ee', 1), c.txt(32, 17, 'כשר', 'frank', 20, '#1f3f7a', 900), c.lines(10, 32, 44, 11, '#7a7668', 3.4, 1), c.oval(20, 72, 6, 6, '#a33a4a', 1)), [21, 29, .3])
sign('gum', 100, 60, '#17479e', lambda c: (c.word(66, 14, 'חיש גד', 'rubik', 19, '#ffd21f', 900, maxw=62), c.oval(17, 14, 11, 11, '#ffffff'), c.word(17, 14, 'פיס', 'rubik', 11, '#17479e', 900), [c.box(6+j*31, 29, 27, 27, x, 2) and c.txt(19.5+j*31, 42, y, 'fred', 10, '#ffffff', maxw=24) for j, (x, y) in enumerate((('#d6202a', 'לוטו'), ('#1f8a4a', "צ'אנס"), ('#7a2a9a', '777')))]), [26, 16, 6])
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
