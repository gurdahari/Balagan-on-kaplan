"""shops.py - complete shop units behind a line a -> b (the public side is on the right of a -> b, the room on the left).
unit(m, g, a, b, z, depth, id, he, en, kind, **options) builds shop front, sign board, room, fittings, goods, lights, collision, keeper / customer / door spots and the entry in meta.shops.
KINDS maps a kind to its furnishing function f(s): s.w, s.d width and depth, s.r random, s.g group, s.m model; x runs along the front to the right of someone who enters, y into the shop."""
from furniture import *
HC = 4.0                                                     # clear height of a shop
class Unit:
    def __init__(s, m, g, w, d, id, he, en, kind, o): s.m, s.g, s.w, s.d, s.id, s.he, s.en, s.kind, s.o = m, g, w, d, id, he, en, kind, o; s.r = rng(id); s.dc = w/2; s.h = HC; s.br = o.pop('brand', None)      # br = look of a real business (real_shops.py)
    def wall(s, side, off=.06): return wallframe(s.m, side, s.w, s.d, off)
    def room(s, floor=PARQUET, wall='#ece8e0', back=None, ceil='#f1f0ec', left=None, right=None, skirt='#5a5650', lamps='spots', warm='#ffe6c4', I=1., rows=None, cell=1.35, cz=HC):
        """floor, ceiling, walls, lamps"""
        if s.br and s.br['floor']: k, c = s.br['floor']; floor = world({'wood': 15, 'tile': 13, 'concrete': 8, 'rubber': 25, 'stone': 4, 'marble': 14}[k], tuple(min(255, v*(1.5 if k == 'wood' else 1.2)) for v in C(c))); wall = s.br['wall']
        m, g, w, d = s.m, s.g, s.w, s.d; W = lambda q: q if isinstance(q, Mat) else P(q, 0); F = W(floor); e = .06
        g.flat(F, sbox(0, .14, w, d), 0, cell=cell); g.quad(DINOX, (0, 0, .001), (w, 0, .001), (w, .14, .001), (0, .14, .001), (0, 0, 1)); g.flat(W(ceil), sbox(0, .26, w, d), cz, up=False, cell=cell*1.2); m.cflat(sbox(0, 0, w, d), 0)
        for mat, a, b in ((back or wall, (w, d-e), (0, d-e)), (left or wall, (e, d), (e, .26)), (right or wall, (w-e, .26), (w-e, d))):
            g.quad(W(mat), (*a, .09), (*b, .09), (*b, cz), (*a, cz), None, cell); L = hypot(b[0]-a[0], b[1]-a[1]); n = (-(b[1]-a[1])/L*.012, (b[0]-a[0])/L*.012); g.quad(P(skirt), (a[0]-n[0]*-1, a[1]+n[1], 0), (b[0]+n[0], b[1]+n[1], 0), (b[0]+n[0], b[1]+n[1], .09), (a[0]+n[0], a[1]+n[1], .09))
        m.cwall(w/2, d, 0, w, .14, cz); m.cwall(0, d/2, 0, .14, d, cz); m.cwall(w, d/2, 0, .14, d, cz)
        if lamps == 'spots':
            n = rows or max(2, round(w/2.6))
            for i in range(n): x = w*(i+.5)/n; spots_row(g, x, 1.4, x, d-.7, cz-.12, max(3, round((d-2)/1.5)), warm, I)
        elif lamps == 'panels': panels(g, .5, 1.0, w-.5, d-.4, cz, max(2, round(w/2.7)), max(2, round(d/2.7)), c=warm, I=I*1.9)
        elif lamps == 'lines':
            for i in range(rows or max(2, round(w/2.4))): x = w*(i+.5)/(rows or max(2, round(w/2.4))); g.box(WHT, x, (d+1)/2, cz-.10, .09, d-1.8, .10, faces='nsew'); g.quad(glow(C(warm)), (x-.035, d-.42, cz-.101), (x+.035, d-.42, cz-.101), (x+.035, 1.42, cz-.101), (x-.035, 1.42, cz-.101), (0, 0, -1)); [m.light(x, 1.4+(d-1.8)*(k+.5)/max(2, round(d/1.6)), cz-.15, C(warm), I) for k in range(max(2, round(d/1.6)))]
    def front(s, door=2.3, pos=.5, frame=BLK, head='#f0efeb', bg='#1f2024', fg='#ffffff', disp=None, dispd=.95, plat=.20, open_=False, leaves=True, platmat=None, lit=False, gate=True, sign=True, H=3.0, stripe=None, spot=True):
        """shop front 30 cm deep with sign board, windows with a raised display and an open door"""
        b = s.br
        if b: bg, fg = b['board'], b['ink']; lt = min(C(bg)) > 225; head = '#f1f0ec' if lt else bg; stripe = None; frame = b['frame'] if b['frame'] and min(C(b['frame'])) < 200 else frame if not lt else BLK
        m, g, w = s.m, s.g, s.w; pw = .24; fr = frame if isinstance(frame, Mat) else P(frame); hd = head if isinstance(head, Mat) else P(head, 1); free = w-2*pw-door
        if free < .9: open_ = True
        d0, d1 = (pw, w-pw) if open_ else (pw+free*pos, pw+free*pos+door)
        if not open_: d0 = pw if d0-pw < .8 else d0; d1 = w-pw if w-pw-d1 < .8 else d1
        s.dc = (d0+d1)/2; s.d0, s.d1 = d0, d1; top = 4.42
        for x in (pw/2, w-pw/2): g.box(fr, x, .11, 0, pw, .34, H, faces='nsew'); m.cwall(x, .11, 0, pw, .34, H)
        g.quad(hd, (0, -.06, H), (w, -.06, H), (w, -.06, top), (0, -.06, top)); g.quad(hd.k(.9), (0, .28, H), (w, .28, H), (w, -.06, H), (0, -.06, H), (0, 0, -1)); g.quad(hd.k(.8), (w, .28, H), (0, .28, H), (0, .28, HC), (w, .28, HC))
        if stripe: g.quad(glow(tuple(v*.8 for v in C(stripe))), (.1, -.075, H+.03), (w-.1, -.075, H+.03), (w-.1, -.075, H+.075), (.1, -.075, H+.075), (0, -1, 0))
        n = len(s.en); tw = min(w-1.0, max(1.8, .23*max(n, len(s.he)*1.15)+.5)); th = min(.66, max(.42, tw*.17)); zc = H+.64
        if b and b['q']: k = min(.80, 4.6/b['q'], (w-1.5)/b['q']); tw, th = k*b['q']+.30, k+.16          # a mark: as large as the board above the window allows
        if sign:
            c = C(bg); g.box(plain(1, c), w/2, -.11, zc-th/2-.09, tw+.34, .10, th+.18); (g.quad(glow(tuple(min(255, v*.9+4) for v in c)), (w/2-tw/2-.13, -.174, zc-th/2-.05), (w/2+tw/2+.13, -.174, zc-th/2-.05), (w/2+tw/2+.13, -.174, zc+th/2+.05), (w/2-tw/2-.13, -.174, zc+th/2+.05), (0, -1, 0)) if lit else None)
            m.sign(s.id, w/2, -.185, zc, -pi/2, round(tw, 2), round(th, 2), tuple(int(bg.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)), tuple(int(fg.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)), text_he=s.he, text_en=s.en, **(dict(brand=b['id']) if b and b['id'] else {}))
        for a, b in ((pw, d0), (d1, w-pw)):
            if b-a < .3: continue
            L = b-a; k = max(1, round(L/1.7)); g.box(fr, (a+b)/2, .05, 0, L, .10, .10, faces='nst'); g.box(fr, (a+b)/2, .05, H-.05, L, .08, .05, faces='nsb'); g.quad(SHOPGLASS, (a, .05, .10), (b, .05, .10), (b, .05, H-.05), (a, .05, H-.05)); m.cwall((a+b)/2, .06, 0, L, .12, H)
            for i in range(1, k): g.box(fr, a+L*i/k, .05, .10, .022, .06, H-.15, faces='nsew')
            if L > .8 and disp is not False:
                pm = platmat or P('#dcd7cc'); g.box(pm, (a+b)/2, .14+dispd/2, 0, L, dispd, plat, faces='nsewt', cell=.9); m.cbox((a+b)/2, .14+dispd/2, 0, L, dispd, plat+.9); g.quad(LED, (a+.1, .20, H-.06), (b-.1, .20, H-.06), (b-.1, .14, H-.06), (a+.1, .14, H-.06), (0, 0, -1))
                for i in range(max(1, round(L/1.3))): m.light(a+L*(i+.5)/max(1, round(L/1.3)), .35, H-.1, C('#fff0d8'), .8)
                if disp: disp(a+.12, b-.12, .16, .14+dispd, plat)
        if not open_:
            for x in (d0, d1): g.box(fr, x+(.035 if x == d0 else -.035), .05, 0, .07, .12, H, faces='nsew') if pw < x < w-pw else None
            g.box(fr, (d0+d1)/2, .05, 2.50, d1-d0, .12, .07, faces='nstb'); g.quad(SHOPGLASS, (d0, .05, 2.57), (d1, .05, 2.57), (d1, .05, H), (d0, .05, H))
            if leaves: g.doors((d0+.08, .06), (d1-.08, .06), 0, 2.46, frame=fr, open_=1.42)
        if gate and d1-d0 > 1.6: gates(g, (d0+d1)/2, .62, 0, min(d1-d0-.35, 2.5 if not open_ else d1-d0-.5))
        if spot: m.spot('door', s.dc, .1, 0, -pi/2, shop=s.id, w=round(d1-d0, 2))
    def centre(s, dx, dy, y0=2.1, y1=None, side=.62, a=1.15, nmax=99):
        """places for free-standing fittings dx x dy with aisles of a metres"""
        W = s.w-2*(side+a); y1 = s.d-2.2 if y1 is None else y1; n = min(nmax, int((W+a)/(dx+a)+1e-6)); k = int((y1-y0+a)/(dy+a)+1e-6)
        if n < 1 or k < 1: return []
        return [(side+a+(W-n*dx)/(n+1)*(i+1)+dx*(i+.5), y0+((y1-y0)-k*dy)/(k+1)*(j+1)+dy*(j+.5)) for i in range(n) for j in range(k)]
# ------------------------------------------------------------------ clothes
def clothes_wall(s, x0, x1, pal, post=WOODL, h=2.55, shoes=False, seq=None):
    """bays 1.3 m wide with rails, shelves and clothes shown from the front (wall frame)"""
    g, r = s.g, s.r; n = max(1, round((x1-x0)/1.5)); b = (x1-x0)/n; K = seq or ['rail', 'shirts', 'double', 'fold', 'rail', 'double', 'shirts', 'fold']; o = r.randrange(len(K))
    for i in range(n+1): g.box(post, x0+b*i, .22, 0, .045, .44, h, faces='new')
    g.box(post, (x0+x1)/2, .22, h, x1-x0+.045, .46, .05, faces='nsbt'); g.quad(WARM, (x0, .43, h-.012), (x1, .43, h-.012), (x1, .40, h-.012), (x0, .40, h-.012), (0, 0, -1))
    for i in range(n): s.m.light(x0+b*(i+.5), .50, h-.06, C('#ffdca8'), .30)
    for i in range(n):
        a, e = x0+b*i+.03, x0+b*(i+1)-.03; k = K[(i+o) % len(K)]
        if k == 'rail':
            garments(g, r, a, e, .24, 1.62, pal, (.75, 1.1)); g.box(post, (a+e)/2, .2, 1.80, e-a, .38, .03, faces='nbt'); folded(g, r, a, e, .37, 1.83, .32, .42, pal) if r.random() < .6 else [handbag(g, a+(e-a)*q, .2, 1.83, pi/2, c=r.choice(pal)) for q in (.25, .7)]
            g.box(post, (a+e)/2, .2, .16, e-a, .38, .03, faces='nbt'); [(shoe(g, a+(e-a)*(q+.3)/4, .22+z, .19, pi/2, r.choice(pal)) if shoes else None) for q in range(4) for z in (0,)]
        elif k == 'double': garments(g, r, a, e, .24, 1.13, pal, (.52, .66)); garments(g, r, a, e, .24, 2.18, pal, (.55, .8))
        elif k == 'fold':
            for j in range(5): z = .14+.46*j; g.box(post, (a+e)/2, .2, z, e-a, .38, .028, faces='nbt'); folded(g, r, a, e, .38, z+.028, .34, .40, pal)
        else:
            c = r.sample(pal, min(3, len(pal))); w = (e-a)/2; [shirt(g, a+w*(q+.5), .07, 1.52, r.choice(c), .36, .66) for q in (0, 1)]; garments(g, r, a, e, .24, 1.13, c, (.5, .68)); g.box(post, (a+e)/2, .2, 2.28, e-a, .30, .028, faces='nbt'); folded(g, r, a, e, .32, 2.31, .26, .24, pal)
    s.m.cbox((x0+x1)/2, .24, 0, x1-x0, .48, h)
def fashion(s, pal=CLOTH, outfits=OUTFITS, floor=PARQUET, wall='#efebe3', accent='#3b3f46', post=WOODL, bg='#f3f0ea', fg='#1c1c20', frame=BLK, head='#f0efeb', skin='#e9e5dc', kids=False, cur='#7a3440', shoes=True, ceil='#f1f0ec', leaves=True, stripe=None, k=1.):
    g, r, w, d = s.g, s.r, s.w, s.d
    def disp(a, b, y0, y1, z): n = 1 if b-a < 1.6 else 2; family(g, r, a, b, (y0+y1)/2, z, -pi/2, n, outfits, skin, k=k); (handbag(g, a+.2, y0+.2, z, -pi/2, c=r.choice(pal)) if n > 1 else None)
    s.front(bg=bg, fg=fg, frame=frame, head=head, disp=disp, stripe=stripe, leaves=leaves); s.room(floor, wall, accent, ceil)
    fit = 'l' if r.random() < .5 else 'r'; nf = 2 if w < 9 else 3; fw = nf*.95+.15
    with s.wall('l'): clothes_wall(s, .25 if fit != 'l' else .4+1.05, d-1.5, pal, post, shoes=shoes)
    with s.wall('r'): clothes_wall(s, 1.5, d-.25 if fit != 'r' else d-1.45, pal, post, shoes=shoes)
    with s.wall('b'):                                        # local x runs from the right end of the back wall
        fx = .12 if fit == 'r' else w-fw-.12; fitting(g, r, fx, .02, 0, nf, c=cur, mat=post); cx = w*.5+(.55*fw/2+.3)*(1 if fit == 'r' else -1); mural(g, r, cx-1.1, cx+1.1, 1.35, 2.7, .02, pal, 7)
    x = w-cx; counter(g, r, x, d-1.55, 0, min(2.2, w*.26), post, shop=s.id); s.m.light(x, d-1.5, 3.4, C('#ffe0b0'), .8)
    for i, (x, y) in enumerate(s.centre(1.3, .8, 2.0, d-2.9)):
        if i % 3 == 1: rack(g, r, x, y, 0, 1.25, pal)
        else: table(g, x, y, 0, 1.3, .8, .78, post, shelf_=True); pile_table(s, x, y, pal)
def pile_table(s, x, y, pal):
    for a in (0, pi):
        with s.m.at(x, y, 0, a): folded(s.g, s.r, -.62, .62, .37, .78, .33, .22, pal); folded(s.g, s.r, -.58, .58, .34, .21, .3, .42, pal, .33)
def shoes(s, pal=('#20242c', '#8a4b32', '#c8a27a', '#f0ece4', '#7c2d2d', '#3a4f72', '#c94f63', '#d9a13b'), sport=False, bg='#7c2d2d', fg='#fff4e0', wall='#f0ebe2', accent='#d8c3a5', floor=world(15, srgb('#e8d8c8')), head='#f0efeb'):
    g, r, w, d = s.g, s.r, s.w, s.d; heel = lambda: 0. if sport else r.choice((0, 0, .05, .07))
    def pyramid(a, b, y0, y1, z):
        for i in range(max(2, int((b-a)/.55))): n = max(2, int((b-a)/.55)); x = a+(b-a)*(i+.5)/n; h = r.choice((.18, .42, .66)); g.box(WHT, x, (y0+y1)/2+r.uniform(-.1, .15), z, .30, .30, h); shoe(g, x, (y0+y1)/2+.02, z+h+.004, r.uniform(-.8, .8)+(0 if r.random() < .5 else pi), r.choice(pal), '#f4f4f0' if sport else '#2b2320', heel=heel())
    s.front(bg=bg, fg=fg, disp=pyramid, head=head); s.room(floor, wall, accent, lamps='spots')
    def rows(x0, x1):
        n = 4; g.quad(P(accent, 0), (x1, .012, .5), (x0, .012, .5), (x0, .012, 2.5), (x1, .012, 2.5), (0, 1, 0)); g.box(WOODM, (x0+x1)/2, .20, 0, x1-x0, .40, .42, faces='nte')
        for k in range(n):
            z = .42+.46*k
            if k: g.box(WHT, (x0+x1)/2, .13, z-.02, x1-x0, .26, .02, faces='nbt'); g.quad(WARM, (x0, .25, z-.024), (x1, .25, z-.024), (x1, .23, z-.024), (x0, .23, z-.024), (0, 0, -1))
            m_ = int((x1-x0)/.42)
            for i in range(m_):
                if r.random() < .93: shoe(g, x0+(x1-x0)*(i+.5)/m_, .15, z+.002, r.uniform(-.05, .30), r.choice(pal), '#f4f4f0' if sport else r.choice(('#2b2320', '#e9dcc4')), heel=heel(), lite=True, k=1.12)
        s.m.cbox((x0+x1)/2, .2, 0, x1-x0, .4, 2.5)
        for i in range(max(1, int((x1-x0)/1.6))): s.m.light(x0+(x1-x0)*(i+.5)/max(1, int((x1-x0)/1.6)), .6, 2.5, C('#ffe6c4'), .4)
    with s.wall('l'): rows(.3, d-1.45)
    with s.wall('r'): rows(1.45, d-.3)
    with s.wall('b'): shelf(g, w*.52, w-.3, .36, 2.4, 6, WHT, fill=lambda k, a, b, z, c: cartons(g, r, a, b, .34, z, .3, c, ('#c9b08a', '#e8e2d2', '#8a4b32', '#3a3f48'), (.26, .32), (.38, .42), 4)); mirror(g, w*.26, .03, .15, 1.2, 2.0, pi/2)
    counter(g, r, w*.27, d-1.7, 0, min(1.8, w*.3), WOODM, shop=s.id)
    for x, y in s.centre(.62, 1.5, 2.2, d-2.6): pouf(g, x, y, .6, 1.5, r.choice(('#7c2d2d', '#3a4f72', '#6f7f6a'))); shoe(g, x-.5, y+.2, .002, .3, r.choice(pal)); shoe(g, x-.5, y+.36, .002, .25, r.choice(pal)); g.m.spot('seat', x+.1, y, .42, 0)
# ------------------------------------------------------------------ technology
def tech(s, bg='#101820', fg='#7fe0ff', accent='#2b6cb0', floor=TERRAZZO, phones=True, head='#e9ebee', stripe='#56c8ff'):
    g, r, w, d = s.g, s.r, s.w, s.d
    def disp(a, b, y0, y1, z): n = max(1, int((b-a)/1.1)); [(tv(g, r, a+(b-a)*(i+.5)/n, y1-.02, z+1.35+.25*(i % 2), min(1.0, (b-a)/n-.1), -pi/2), g.box(WHT, a+(b-a)*(i+.5)/n, (y0+y1)/2-.12, z, .5, .4, .55), (phone if phones else laptop)(g, r, a+(b-a)*(i+.5)/n, (y0+y1)/2-.12, z+.55, -pi/2)) for i in range(n)]
    s.front(bg=bg, fg=fg, disp=disp, head=head, stripe=stripe, leaves=False); s.room(floor, '#eef0f2', accent, '#e8eaec', lamps='lines', warm='#f2f6ff', I=.9)
    with s.wall('l'):
        n = max(2, int((d-2.4)/1.45)); g.quad(P('#23272e'), (d-1.6, .012, 1.05), (.5, .012, 1.05), (.5, .012, 2.95), (d-1.6, .012, 2.95), (0, 1, 0)); [tv(g, r, .5+(d-2.1)*(i+.5)/n, .06, 1.55+.85*j, 1.22, pi/2) for i in range(n) for j in (0, 1)]; shelf(g, .5, d-1.6, .42, .92, 2, WHT, fill=lambda k, a, b, z, c: cartons(g, r, a, b, .4, z, .34, c, ('#22252b', '#f0f0ee', '#2b6cb0', '#c0c4c8'), (.2, .42), (.5, .9), 3))
    with s.wall('r'): shelf(g, 1.5, d-.4, .36, 2.4, 6, WHT, P('#d5dae0', 0), lambda k, a, b, z, c: cartons(g, r, a, b, .34, z, .28, c, ('#22252b', '#f0f0ee', '#2b6cb0', '#e8743b', '#8fb8c8', '#dfe3e8'), (.08, .2), (.45, .9), 4), led=COOL)
    with s.wall('b'): mural(g, r, w*.22, w*.78, 1.3, 3.1, .02, ('#2b6cb0', '#1b3a5c', '#56c8ff', '#dfe9f2'), 10, '#1c2f48')
    counter(g, r, w/2, d-1.7, 0, min(2.6, w*.34), WHT, shop=s.id, led=COOL)
    for q, (x, y) in enumerate(s.centre(1.0, 2.0, 2.1, d-2.8)):
        table(g, x, y, 0, 1.0, 2.0, .92, world(30, srgb('#f3dcb8')), WHT)
        for j in range(4):
            for e in (-1, 1): (phone if (phones or q % 2) else laptop)(g, r, x+e*.27, y-.75+.5*j, .92, 0 if e > 0 else pi)
def games(s): tech(s, '#1a1030', '#ff7ad9', '#46207a', world(13, srgb('#8d82a8')), False, '#2a2440', '#c05cff')
# ------------------------------------------------------------------ books, toys, gifts
def bookshop(s):
    g, r, w, d = s.g, s.r, s.w, s.d; WD = world(30, srgb('#b07a4c')); fill = lambda dep: (lambda k, a, b, z, c: books(g, r, a, b, dep-.03, z, dep-.06, min(c, .36)))
    def disp(a, b, y0, y1, z):
        for i in range(max(2, int((b-a)/.34))): n = max(2, int((b-a)/.34)); x = a+(b-a)*(i+.5)/n; h = r.choice((.1, .35, .6)); g.box(WD, x, (y0+y1)/2, z, .28, .30, h); slab(g, P(r.choice(BOOKC), 0), (x, (y0+y1)/2-.02, z+h+.13), .18, .25, -pi/2, .25, .03)
    s.front(bg='#22405e', fg='#f6e7c1', frame=WOODD, head=WOODD, disp=disp); s.room(PARQUET, '#e8dfcf', '#d9c9ae', '#f1ede4', warm='#ffdcae')
    with s.wall('l'): shelf(g, .2, d-1.4, .30, 2.5, 5, WD, fill=fill(.30))
    cover = lambda k, a, b, z, c: (books(g, r, a, b, .27, z, .24, min(c, .36)) if k in (0, 3) else [(slab(g, P(k2, 0), (x, .17, z+.135), .165, .245, pi/2, .18, 0), slab(g, P(r.choice(BOOKC), 0), (x, .174, z+.12+r.uniform(0, .05)), .12, r.uniform(.03, .10), pi/2, .18, 0)) for x, k2 in [(a+(b-a)*(i+.5)/int((b-a)/.24), r.choice(BOOKC)) for i in range(int((b-a)/.24))]])
    with s.wall('r'): shelf(g, 1.4, d-.2, .30, 2.5, 5, WD, fill=cover)
    with s.wall('b'): shelf(g, .5, w-.5, .30, 2.5, 5, WD, fill=fill(.30))
    for i, (x, y) in enumerate(s.centre(1.7, .9, 2.0, d-1.7)):
        if i % 2: gondola(g, x, y, 0, 1.7, 1.35, 3, WD, fill(.34), .34)
        else:
            table(g, x, y, 0, 1.7, .95, .74, WD, WD, shelf_=True)
            for q in range(5):
                for e in (-1, 1):
                    k = .74; X, Y = x-.72+.33*q, y+e*.22-.13; c = r.choice(BOOKC); L = []
                    for _ in range(r.randint(2, 5)): L += [(X+.01, X+.19, Y+.01, Y+.25, k+.01, k+.03, C('#efe6cf'), 'nsew'), (X, X+.2, Y, Y+.26, k+.03, k+.04, C(c), 'nsewt')]; k += .04
                    g.boxes(L, 0)
    counter(g, r, s.d1+.95 if s.w-s.d1 > 2.3 else w-1.4, 2.0, pi/2, 1.7, WD, shop=s.id); chair(g, w-.95, d-1.0, pi*.8, P('#8a3b3b', 0)); g.m.spot('seat', w-.95, d-1.0, .45, pi*.8)
def toys(s):
    g, r, w, d = s.g, s.r, s.w, s.d
    def teddy(x, y, z, c, k=1., a=-pi/2):
        with g.m.at(x, y, z, a):
            m = P(c, 0); g.ball(m, 0, 0, .13*k, .12*k, 7); g.ball(m, .02*k, 0, .31*k, .09*k, 7); [g.ball(m, 0, e*.075*k, .39*k, .035*k, 5) for e in (-1, 1)]; [g.ball(m, .10*k, e*.09*k, .05*k, .05*k, 5) for e in (-1, 1)]; g.ball(P('#f0dcc0', 0), .09*k, 0, .30*k, .04*k, 5)
    def disp(a, b, y0, y1, z):
        for i in range(max(1, int((b-a)/1.))): n = max(1, int((b-a)/1.)); teddy(a+(b-a)*(i+.5)/n, (y0+y1)/2, z, r.choice(('#b98352', '#e8d3b0', '#d98aa0', '#8fb8d8')), r.uniform(1.1, 1.7))
        [g.box(P(r.choice(BRIGHT)), a+(b-a)*r.random(), y0+.2, z+.0, .16, .16, .16, r.random()) for _ in range(3)]
    s.front(bg='#f2b632', fg='#b3261e', frame='#e23b3b', head='#2f86d0', disp=disp, lit=True); s.room(world(25, srgb('#7fc0e0')), '#fbf3da', '#f7d774', '#fdfbf4', left='#cfe8f5', right='#f9d5dc', lamps='panels', warm='#fff4e0')
    F = lambda dep: (lambda k, a, b, z, c: cartons(g, r, a, b, dep-.02, z, dep-.06, c, BRIGHT+['#ef7fa8', '#8ad0f0'], (.16, .38), (.6, .95), 3))
    with s.wall('l'): shelf(g, .2, d-1.45, .42, 2.3, 5, WHT, P('#f4e04d', 0), F(.42))
    with s.wall('r'): shelf(g, 1.45, d-.2, .42, 2.3, 5, WHT, P('#ef7fa8', 0), F(.42))
    with s.wall('b'):
        shelf(g, .3, w*.45, .42, 2.3, 5, WHT, P('#8ad0f0', 0), F(.42)); x = w*.78
        for a, b, q in ((-.55, 0, 1), (0, 0, 2), (.55, 0, 1), (-.3, 0, 2), (.3, 0, 1)): teddy(x+a, .32, .02+.42*(q-1), r.choice(('#b98352', '#e8d3b0', '#7a5236')), 1.15, pi/2)
    for i, (x, y) in enumerate(s.centre(1.7, .85, 2.1, d-1.6)):
        if i % 3 == 1:                                       # tub with balls
            g.cyl(P('#2f86d0'), x, y, 0, .62, .62, 14, top=False); g.m.cbox(x, y, 0, 1.1, 1.1, .7); round_goods(g, r, x-.44, x+.44, y-.44, y+.44, .52, .13, BRIGHT, 7)
        elif i % 3 == 2:                                     # table with building bricks and a train
            table(g, x, y, 0, 1.7, .85, .55, P('#8bc34a'), P('#e23b3b')); L = []
            for _ in range(26): a, b = r.randrange(9)*.1-.45, r.randrange(6)*.1-.3; h = r.choice((.1, .2, .3)); L.append((x+a, x+a+.095, y+b, y+b+.095, .55, .55+h, C(r.choice(BRIGHT)), 'nsewt'))
            g.boxes(L, 4)
        else: gondola(g, x, y, 0, 1.7, 1.35, 3, WHT, F(.40), .40)
    counter(g, r, w*.60, d-1.5, 0, 1.6, P('#e23b3b'), P('#fff6d8', 4), shop=s.id)
def gifts(s, bg='#355e48', fg='#f4ead2'):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#e8e2d2', '#c25b34', '#355e48', '#d9a13b', '#a8b9c4', '#c94f63', '#f4efe4', '#22405e']; fl = lambda k, a, b, z, c: (pots(g, r, a, b, .33, z, pal, (c*.35, c*.75)) if k % 2 else cartons(g, r, a, b, .33, z, .27, c, pal, (.08, .22), (.3, .85), 3))
    s.front(bg=bg, fg=fg, disp=lambda a, b, y0, y1, z: [pots(g, r, a, b, y1-.1, z, pal, (.25, .55), (.1, .17)), cartons(g, r, a, b, y0+.32, z, .22, .3, pal, (.15, .3), (.5, .9), 1)], frame=WOODM); s.room(PARQUET, '#f1ece0', '#dfe5d8', warm='#ffe2ba')
    with s.wall('l'): shelf(g, .2, d-1.4, .36, 2.3, 5, WOODL, fill=fl)
    with s.wall('r'): shelf(g, 1.4, d-.2, .36, 2.3, 5, WOODL, fill=fl)
    with s.wall('b'): mural(g, r, .8, w-.8, 1.3, 2.9, .02, pal, 12, '#e6dcc4')
    counter(g, r, w/2, d-1.5, 0, min(2, w*.4), WOODL, shop=s.id)
    for x, y in s.centre(1.3, .8, 2.1, d-2.6): table(g, x, y, 0, 1.3, .8, .8, WOODL, shelf_=True); [pots(g, r, x-.6, x+.6, y+e, .8, pal, (.1, .3)) for e in (.36, .02)]
# ------------------------------------------------------------------ sport, travel, home
def sport(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#1f2229', '#e23b3b', '#2f86d0', '#c6f03a', '#f6f6f2', '#e8743b', '#46505c']; out = [('#c6f03a', '#1f2229', 'pants'), ('#e23b3b', '#1f2229', 'pants'), ('#2f86d0', '#22252d', 'pants')]
    def disp(a, b, y0, y1, z): family(g, r, a, b, (y0+y1)/2+.1, z, -pi/2, max(1, int((b-a)/.8)), out, '#3a3d42'); [g.ball(P(r.choice(('#f6f6f2', '#e8743b', '#f2b632'))), a+(b-a)*q, y0+.2, z+.12, .115, 10) for q in (.15, .85)]
    s.front(bg='#e23b3b', fg='#ffffff', disp=disp, head='#26292e', lit=True); s.room(world(25, srgb('#c8ccd2')), '#eceef0', '#e23b3b', '#2a2d31', lamps='lines', warm='#f6f8ff', I=1.05)
    with s.wall('l'): clothes_wall(s, .3, d-1.5, pal, DINOX, shoes=True)
    with s.wall('r'):
        for k in range(5):
            z = .34+.42*k; n = int((d-2.0)/.46); g.box(P('#2a2d31'), (1.5+d-.3)/2, .12, z-.02, d-1.8, .24, .02, faces='nbt'); [shoe(g, 1.5+(d-1.8)*(i+.5)/n, .15, z+.002, r.uniform(0, .3), r.choice(pal), '#f6f6f2', lite=True, k=1.15, stripe=r.choice(('#f6f6f2', '#1f2229', '#c6f03a', '#e23b3b'))) for i in range(n)]
        g.m.cbox((1.2+d)/2, .15, 0, d-1.8, .3, 2.5)
    with s.wall('b'):
        for i in range(3):                                   # ball rack
            z = .35+.42*i; g.box(DINOX, 1.4, .2, z-.03, 2.2, .04, .03); g.box(DINOX, 1.4, .36, z-.03, 2.2, .04, .03); [g.ball(P(r.choice(('#f6f6f2', '#e8743b', '#f2b632', '#2f86d0'))), .45+.27*q, .28, z+.10, .118, 6) for q in range(8)]
        g.m.cbox(1.4, .25, 0, 2.3, .5, 1.5); mural(g, r, 3.2, w-.4, 1.4, 3.2, .02, ('#1f2229', '#ffffff', '#b32626', '#f0a03a'), 9, '#c93030')
    counter(g, r, w*.42, d-1.7, 0, 2.0, P('#26292e'), shop=s.id, led=COOL)
    for i, (x, y) in enumerate(s.centre(1.5, .8, 2.2, d-2.9)):
        if i % 3 == 1:                                       # treadmill
            g.box(BLK, x, y, .06, 1.5, .66, .12); g.box(P('#3a3d42', 0), x, y, .18, 1.35, .46, .01, faces='t'); [g.beam(DINOX, (x+.62, y+e*.30, .15), (x+.72, y+e*.30, 1.25), .05, .05) for e in (-1, 1)]; g.beam(DINOX, (x+.72, y-.32, 1.22), (x+.72, y+.32, 1.22), .06, .05); screen(g, r, (x+.68, y, 1.32), .34, .20, pi, .4); g.m.cbox(x, y, 0, 1.5, .7, 1.2)
        elif i % 3 == 2: table(g, x, y, 0, 1.5, .7, .5, P('#26292e'), BLK); [(g.tube(INOX, (x-.6+.3*q, y-.14, .57), (x-.6+.3*q, y+.14, .57), .016, 6), [g.cyl(BLK, x-.6+.3*q, y+e*.15, .50, .07, .14, 6) for e in (-1, 1)]) for q in range(5)]
        else: rack(g, r, x, y, 0, 1.5, pal)
def travel(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#22405e', '#c94f3b', '#1f2229', '#d9c79a', '#5b8a72', '#8f949a', '#e8b93a', '#7a3440']
    line = lambda x0, x1, y, z, a, lite=False: [suitcase(g, x0+(x1-x0)*(i+.5)/max(1, int((x1-x0)/.52)), y, a+r.uniform(-.15, .15), r.choice(pal), r.choice((.5, .62, .72)), r.uniform(.36, .46), .25, z, lite) for i in range(max(1, int((x1-x0)/.52)))]
    s.front(bg='#f2b632', fg='#22405e', disp=lambda a, b, y0, y1, z: line(a, b, (y0+y1)/2, z, -pi/2), head='#22405e'); s.room(world(15, srgb('#d8b890')), '#ece7dc', '#22405e')
    for side in 'lr':
        with s.wall(side):
            a, b = (.3, d-1.5) if side == 'l' else (1.5, d-.3)
            for k in range(3): z = .10+.86*k; g.box(WOODL, (a+b)/2, .22, z-.04, b-a, .44, .04, faces='nbt'); line(a, b, .22, z, pi/2, True) if k < 2 else [handbag(g, a+(b-a)*(i+.5)/int((b-a)/.5), .2, z, pi/2, .34, .36, .18, r.choice(pal), 0) for i in range(int((b-a)/.5))]
            g.m.cbox((a+b)/2, .22, 0, b-a, .44, 2.4)
    with s.wall('b'): mural(g, r, .6, w-.6, 1.3, 3.2, .02, ('#7fb8d8', '#f2b632', '#e8743b', '#f4efe4', '#5b8a72'), 12, '#2f5d82')
    counter(g, r, w*.5, d-1.6, 0, 1.9, WOODL, shop=s.id)
    for x, y in s.centre(1.5, .7, 2.2, d-2.8): g.box(WOODL, x, y, 0, 1.5, .7, .16); g.m.cbox(x, y, 0, 1.5, .7, .8); line(x-.72, x+.72, y, .16, -pi/2)
def home(s, bg='#e8e2d2', fg='#3a3a34'):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#c8bca8', '#8f9d8a', '#d9a98a', '#3f5a63', '#f0ebe0', '#b5653f', '#6b6f73', '#e0c070']
    def cushion(x, y, z, c, a=0., k=.42):
        with g.m.at(x, y, z, a): W = k/2; g.mesh(P(c, 0), [(-W, -W*.8, 0), (W, -W*.8, 0), (W, -W*.8+.10, k), (-W, -W*.8+.10, k), (0, -W*.8-.09, k*.5)], (0, -1, .2), ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4))); g.quad(P(c, 0), (W, -W*.8, 0), (-W, -W*.8, 0), (-W, -W*.8+.10, k), (W, -W*.8+.10, k))
    def sofa(x, y, a, c, L=1.9):
        with g.m.at(x, y, 0, a-pi/2+pi): m = P(c, 0); g.bevel(m, 0, 0, .12, L, .85, .30, .05); g.bevel(m, 0, .36, .12, L, .22, .68, .06); [g.bevel(m, e*(L/2-.09), 0, .12, .2, .85, .48, .05) for e in (-1, 1)]; [cushion(e*.45, .28, .43, r.choice(pal)) for e in (-1, .1, 1)]; g.m.cbox(0, 0, 0, L, .85, .8); [g.m.spot('seat', e*.4, -.05, .42, -pi/2) for e in (-1, 1)]
    def disp(a, b, y0, y1, z): chair(g, a+.5, (y0+y1)/2, -pi/2, P('#d9a98a', 0), WOODM, z); pots(g, r, a+.9, b, y1-.1, z, pal, (.3, .7), (.1, .18)); pendant(g, (a+b)/2, (y0+y1)/2, 1.9, 3.0, rad=.2, I=.3)
    s.front(bg=bg, fg=fg, frame=WOODM, disp=disp); s.room(world(15, srgb('#f4e4cc')), '#efe9dd', '#8f9d8a', warm='#ffdcac')
    fl = lambda k, a, b, z, c: (folded(g, r, a, b, .36, z, .3, c*.8, pal, .3) if k % 3 == 0 else pots(g, r, a, b, .36, z, pal, (c*.3, c*.7)) if k % 3 == 1 else cartons(g, r, a, b, .36, z, .3, c, pal, (.1, .25), (.3, .7), 2))
    with s.wall('l'): shelf(g, .2, d-1.5, .38, 2.4, 6, WOODL, fill=fl)
    with s.wall('r'): shelf(g, 1.5, d*.55, .38, 2.4, 6, WOODL, fill=fl); mural(g, r, d*.6, d-.4, 1.3, 2.7, .02, pal, 8, '#f0ebe0')
    sofa(w-.75, d*.78, pi, r.choice(('#3f5a63', '#b5653f', '#8f9d8a'))); g.cyl(world(23, srgb('#d8cbb0')), w-2.0, d*.78, .004, .95, .012, 20); round_table(g, w-2.0, d*.78, .38, .40, WOODM)
    counter(g, r, w*.36, d-1.5, 0, 1.8, WOODL, shop=s.id)
    for i, (x, y) in enumerate(s.centre(1.6, .9, 2.1, d*.62)):
        table(g, x, y, 0, 1.6, .9, .74, WOODM, WOODM); pendant(g, x, y, 2.0, HC, '#ffd08a', P(r.choice(pal)), .22, .7)
        for a in (-.5, .5):
            for e in (-1, 1): g.cyl(P('#f6f3ea', 4), x+a, y+e*.24, .74, .13, .015, 12); g.cyl(P(r.choice(pal), 4), x+a, y+e*.24, .755, .085, .02, 10)
        g.lathe(P(r.choice(pal)), x, y, [(.05, 0), (.09, .1), (.04, .22), (.05, .26)], 10, .74)
# ------------------------------------------------------------------ small precious things
def jewel(s, bg='#1c1a22', fg='#e8c874', accent='#2a2233', watches=False):
    g, r, w, d = s.g, s.r, s.w, s.d; cl = ('#5a2333', '#22304a', '#e8e0d0')
    def bust(x, y, z, c):                                    # necklace stand
        g.loft(P(c, 0), [(x, y, z, .07, .05), (x, y, z+.10, .075, .05), (x, y, z+.18, .03, .03)], 6); g.mesh(GOLD, [(x+.055*cos(a), y-.052, z+.13-.05*sin(a)) for a in (0, .9, pi-.9, pi)]+[(x+.043*cos(a), y-.053, z+.13-.038*sin(a)) for a in (0, .9, pi-.9, pi)], (0, -1, 0), [t for i in range(3) for t in ((i, i+1, i+5), (i, i+5, i+4))])
    def pads(k, x0, x1, y0, y1, z):
        n = max(1, int((x1-x0)/.28))
        for i in range(n):
            x = x0+(x1-x0)*(i+.5)/n; y = (y0+y1)/2
            if watches or r.random() < .5: g.box(P(r.choice(cl), 0), x, y, z, .16, .22, .03, faces='nsewt'); [g.cyl(GOLD if (i+q) % 2 else CHROME, x-.04+.08*(q % 2), y-.06+.10*(q//2), z+.03, .018 if watches else .012, .02, 5) for q in range(4)]
            else: bust(x, y, z, r.choice(cl))
    def disp(a, b, y0, y1, z): g.box(P(accent), (a+b)/2, (y0+y1)/2, z, b-a, y1-y0-.1, .62, faces='nsewt'); [bust(a+(b-a)*(i+.5)/max(1, int((b-a)/.28)), (y0+y1)/2+.12*(-1)**i, z+.62, r.choice(cl)) for i in range(max(1, int((b-a)/.28)))]
    s.front(bg=bg, fg=fg, disp=disp, door=1.6, head='#26232c', stripe='#ffcf7a'); s.room(world(16, srgb('#9a8a90')), '#e8dfd2', accent, '#f1ece2', skirt='#2a2233', warm='#ffe2b0')
    for side in 'lr':
        with s.wall(side):
            a, b = (.5, d-1.6) if side == 'l' else (1.6, d-.5); n = max(1, round((b-a)/1.25)); [vitrine(g, r, a+(b-a)*(i+.5)/n, 1.05, pi, (b-a)/n-.05, .5, 1.02, .72, WOODD, pads) for i in range(n)]
            for i in range(n):                               # lit wall niches
                x = a+(b-a)*(i+.5)/n; W = .5; g.box(WOODD, x, .05, 1.35, 1.1, .10, 1.0, faces='nsewtb'); g.quad(glow(tuple(v*.55 for v in C('#fff0d0'))), (x+W, .115, 1.40), (x-W, .115, 1.40), (x-W, .115, 2.30), (x+W, .115, 2.30), (0, 1, 0)); [bust(x-.3+.3*q, .17, 1.42+.0, r.choice(cl)) for q in range(3)]; g.box(GLASS, x, .17, 1.40, 1.0, .14, .012, faces='t')
    with s.wall('b'): g.box(P(accent), w/2, .04, 1.1, w*.6, .06, 1.7, faces='nsewt'); g.poly(GOLD, [(w/2+.5*cos(2*pi*j/20), .08, 1.95-.5*sin(2*pi*j/20)) for j in range(20)][::-1], (0, 1, 0)); g.poly(P(accent), [(w/2+.42*cos(2*pi*j/20), .085, 1.95-.42*sin(2*pi*j/20)) for j in range(20)][::-1], (0, 1, 0))
    x = w/2; vitrine(g, r, x, d-1.9, 0, min(2.4, w*.38), .6, 1.02, .72, WOODD, pads); g.m.spot('keeper', x, d-1.2, 0, -pi/2, shop=s.id); g.m.spot('customer', x, d-2.7, 0, pi/2, shop=s.id)
    for k in range(10): a = 2*pi*k/10; pendant(g, w/2+.35*cos(a), d*.45+.35*sin(a), 2.75+.12*(k % 3), HC, '#ffe2b0', rad=.045, I=.12, kind='ball')
def optic(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#1c1c20', '#7a4a2a', '#b33a3a', '#2f5d82', '#c9a45a', '#5b8a72', '#d8d8d8']
    def frames(x, y, z, c, a=pi/2):
        with g.m.at(x, y, z, a-pi/2):
            k, q = C(c), tuple(v*.35+30 for v in C('#9fb8c4')); L = [(-.006, .006, 0, .005, .006, .013, k, 'n')]
            for e in (-1, 1): X = e*.036; L += [(X-.030, X+.030, 0, .004, -.026, .026, k, 'n'), (X-.024, X+.024, 0, .007, -.020, .020, q, 'n'), (e*.066-.002, e*.066+.002, -.12, .004, .006, .016, k, 'e' if e > 0 else 'w')]
            g.boxes(L, 4)
    def wallf(x0, x1):
        g.box(WHT, (x0+x1)/2, .04, .75, x1-x0, .08, 1.75, faces='nsewtb'); n = int((x1-x0)/.24)
        for k in range(6): z = .92+.26*k; g.quad(glow(tuple(v*.5 for v in C('#fff8ec'))), (x1-.06, .094, z-.05), (x0+.06, .094, z-.05), (x0+.06, .094, z-.02), (x1-.06, .094, z-.02), (0, 1, 0)); [frames(x0+(x1-x0)*(i+.5)/n, .20, z+.05, r.choice(pal)) for i in range(n)]
        g.box(WOODL, (x0+x1)/2, .2, 0, x1-x0, .4, .7, faces='nsewt'); s.m.cbox((x0+x1)/2, .2, 0, x1-x0, .4, 2.4); [s.m.light(x0+(x1-x0)*q, .8, 2.7, C('#fff4e2'), .5) for q in (.2, .5, .8)]
    s.front(bg='#ffffff', fg='#2f5d82', lit=True, disp=lambda a, b, y0, y1, z: [(g.box(WHT, a+(b-a)*(i+.5)/max(1, int((b-a)/.4)), (y0+y1)/2, z, .3, .3, .5+.3*(i % 2)), frames(a+(b-a)*(i+.5)/max(1, int((b-a)/.4)), (y0+y1)/2-.05, z+.56+.3*(i % 2), r.choice(pal), -pi/2)) for i in range(max(1, int((b-a)/.4)))], head='#dfe9f0'); s.room(TERRAZZO, '#f4f6f7', '#2f5d82', lamps='panels', warm='#f8f8ff', I=.8)
    with s.wall('l'): wallf(.4, d-1.4)
    with s.wall('r'): wallf(1.4, d-.4)
    counter(g, r, w*.5, d-1.5, 0, min(2.0, w*.35), WHT, shop=s.id, led=COOL)
    with s.wall('b'):                                        # eye chart
        g.quad(glow(tuple(v*.7 for v in C('#ffffff'))), (w*.5+.35, .03, 1.5), (w*.5-.35, .03, 1.5), (w*.5-.35, .03, 2.6), (w*.5+.35, .03, 2.6), (0, 1, 0)); [g.box(BLK, w*.5+(q-(n-1)/2)*.5/n, .045, 2.42-.17*i, .32/n**.9*.8, .01, .13/(1+i*.35), faces='n') for i, n in enumerate((1, 2, 3, 4, 5, 6)) for q in range(n)]
    for x, y in s.centre(1.1, .6, 2.2, d-2.7): table(g, x, y, 0, 1.1, .6, .76, WHT); mirror(g, x, y, .78, .3, .36, -pi/2); chair(g, x, y-.75, pi/2, P('#2f5d82')); chair(g, x, y+.75, -pi/2, P('#2f5d82')); g.m.cbox(x, y-.75, 0, .4, .4, .6); g.m.cbox(x, y+.75, 0, .4, .4, .6); g.m.spot('seat', x, y-.75, .45, pi/2)
def cosmetics(s, bg='#f7dfe4', fg='#8a2f4c', accent='#e9b7c4', pal=('#e8a0b0', '#f4e6da', '#c25b74', '#d9b25a', '#f0f0ee', '#8a2f4c', '#b8d0c8', '#5a3448')):
    g, r, w, d = s.g, s.r, s.w, s.d; fl = lambda k, a, b, z, c: (bottles(g, r, a, b, .30, z, pal, (.034, .05), (c*.4, c*.7), '#d9b25a') if k in (2, 3) and int(a*2) % 2 else cartons(g, r, a, b, .30, z, .22, c, pal, (.11, .22), (.35, .7), 4, 4))
    s.front(bg=bg, fg=fg, lit=True, head='#fbf4f2', stripe='#ffb8c8', disp=lambda a, b, y0, y1, z: [(g.box(P(accent, 4), a+(b-a)*(i+.5)/max(1, int((b-a)/.5)), (y0+y1)/2, z, .38, .38, .4+.28*(i % 3)), bottles(g, r, a+(b-a)*(i+.5)/max(1, int((b-a)/.5))-.15, a+(b-a)*(i+.5)/max(1, int((b-a)/.5))+.16, (y0+y1)/2+.05, z+.4+.28*(i % 3), pal, (.05, .06), (.25, .4), '#d9b25a')) for i in range(max(1, int((b-a)/.5)))]); s.room(world(29, srgb('#fff6f4')), '#fbf4f0', accent, lamps='panels', warm='#fff2ea')
    with s.wall('l'): shelf(g, .3, d-1.5, .32, 2.3, 5, WHT, P('#f9e6e8', 0), fl, led=LED)
    with s.wall('r'): shelf(g, 1.5, d-.3, .32, 2.3, 5, WHT, P('#f9e6e8', 0), fl, led=LED)
    counter(g, r, w*.5, d-1.5, 0, min(2.2, w*.36), P(accent), shop=s.id)
    with s.wall('b'): mural(g, r, w*.3, w*.7, 1.5, 3.1, .02, pal, 8, '#fdeef0')
    for x, y in s.centre(1.2, .7, 2.2, d-2.7):
        g.bevel(WHT, x, y, 0, 1.2, .7, .92, .02, solid=True); mirror(g, x, y, .94, .5, .5, -pi/2, WHT); mirror(g, x, y+.04, .94, .5, .5, pi/2, WHT); [g.ball(LED, x+e*.32, y+q*.04, 1.0+.12*j, .022, 6) for e in (-1, 1) for j in range(4) for q in (0,)]
        for a in (0, pi):
            with g.m.at(x, y, .92, a): cartons(g, r, -.55, -.28, .32, 0, .2, .1, pal, (.03, .06), (.4, .9), 4, 4); bottles(g, r, .28, .56, .32, 0, pal, (.018, .028), (.07, .14), '#d9b25a')
def pharmacy(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#ffffff', '#cfe8dc', '#3da35d', '#2f86d0', '#f2b632', '#e8743b', '#dfe9f2', '#c94f63']; fl = lambda dep: (lambda k, a, b, z, c: (bottles(g, r, a, b, dep-.03, z, pal, (.045, .062), (c*.45, c*.75), '#ffffff', 1) if (k*3+int(a)) % 4 == 0 else cartons(g, r, a, b, dep-.03, z, dep-.08, c, pal, (.13, .25), (.35, .8), 4, 1)))
    s.front(bg='#ffffff', fg='#1f8a4c', lit=True, open_=True, head='#2f9a5a'); s.room(world(29, srgb('#f0f6f2')), '#f3f8f5', '#cfe8dc', lamps='panels', warm='#f6fbff')
    with s.wall('l'): shelf(g, .3, d-1.2, .36, 2.3, 5, WHT, P('#dff0e6', 0), fl(.36))
    with s.wall('r'): shelf(g, 1.2, d-.3, .36, 2.3, 5, WHT, P('#dff0e6', 0), fl(.36))
    with s.wall('b'):
        shelf(g, .5, w-.5, .32, 2.5, 6, WHT, P('#dff0e6', 0), fl(.32)); z = 3.2
        for a, b in ((.42, .14), (.14, .42)): g.quad(glow(C('#3fd27a')), (w/2+a, .06+(.004 if a > .2 else 0), z-b), (w/2-a, .06+(.004 if a > .2 else 0), z-b), (w/2-a, .06+(.004 if a > .2 else 0), z+b), (w/2+a, .06+(.004 if a > .2 else 0), z+b), (0, 1, 0))
    n = 2 if w > 7 else 1
    for i in range(n): counter(g, r, w*(i+.5)/n if n > 1 else w/2, d-1.75, 0, min(2.4, w/n-1.3), WHT, P('#dff0e6', 4), shop=s.id, led=glow(C('#7fe0a8')))
    for x, y in s.centre(1.8, .72, 2.0, d-3.1): gondola(g, x, y, 0, 1.8, 1.4, 4, WHT, fl(.35), .35)
    pouf(g, .95, d-1.7, .8, .4, '#3da35d') if w > 8 else None
# ------------------------------------------------------------------ food to take home
def market(s):
    """supermarket: fruit, aisles, fridges, bread, three tills"""
    g, r, w, d = s.g, s.r, s.w, s.d; food = ['#e23b3b', '#f2b632', '#2f86d0', '#3da35d', '#e8743b', '#f4efe4', '#8a4b2a', '#c0392b', '#f7d774', '#5a3a7a', '#ffffff', '#1f6f5c']
    s.front(bg='#3da35d', fg='#ffffff', lit=True, open_=False, door=min(5.0, w*.3), pos=.35, head='#f4f4f0', stripe='#7fe08a', leaves=False, disp=lambda a, b, y0, y1, z: cartons(g, r, a, b, y1-.2, z, .4, .9, food, (.25, .5), (.4, .95), 2)); s.room(world(29, srgb('#f1efe8')), '#f2f1ea', '#d5e6cf', '#f4f4f0', lamps='lines', warm='#fbfcff', I=1.05)
    fl = lambda k, a, b, z, c: (bottles(g, r, a, b, .37, z, food, (.045, .065), (c*.6, c*.85), '#e23b3b', 1) if (k+int(a*.7)) % 5 == 0 else cartons(g, r, a, b, .37, z, .3, c, food, (.20, .42), (.6, .93), 4))
    with s.wall('r'):                                         # open fridges
        L0, L1_ = 2.0, d-.4; n = round((L1_-L0)/2.4)
        for i in range(n):
            a, b = L0+(L1_-L0)*i/n, L0+(L1_-L0)*(i+1)/n; c = (a+b)/2; W = b-a-.03; g.box(WHT, c, .40, 0, W, .80, .38, faces='nte'); g.box(WHT, c, .30, 2.05, W, .60, .22, faces='nbt'); g.quad(P('#e6ecee'), (b, .05, .38), (a, .05, .38), (a, .05, 2.05), (b, .05, 2.05), (0, 1, 0)); g.quad(LED, (a+.05, .55, 2.04), (b-.05, .55, 2.04), (b-.05, .49, 2.04), (a+.05, .49, 2.04), (0, 0, -1)); g.box(WHT, a+.03, .35, .38, .04, .55, 1.67, faces='new'); g.m.light(c, .6, 2.0, C('#eef6ff'), .7); g.quad(P('#2f86d0'), (b-.02, .614, 2.09), (a+.02, .614, 2.09), (a+.02, .614, 2.23), (b-.02, .614, 2.23), (0, 1, 0))
            for k in range(4): z = .40+.42*k; dep = .66-.07*k; (g.box(INOX, c, dep/2, z-.02, W-.06, dep, .02, faces='nbt') if k else None); fl2 = cartons(g, r, a+.05, b-.05, dep-.02, z, dep-.1, .38, ['#ffffff', '#2f86d0', '#cfe2f2', '#f2b632', '#e23b3b', '#7fb8d8', '#f4efe4'], (.18, .34), (.5, .85), 5)
        g.m.cbox((L0+L1_)/2, .4, 0, L1_-L0, .8, 2.3)
    with s.wall('b'): shelf(g, .9, w-3.6, .40, 2.2, 4, WHT, P('#e9e4d4', 0), fl, 1.3); bake(s, w-3.4, w-.3)
    with s.wall('l'):                                          # fruit and vegetables
        for i in range(int((d-6.5)/1.25)):
            a = 1.0+1.25*i; g.box(WOODM, a+.6, .55, 0, 1.2, 1.0, .55, faces='nsew')
            for j in range(2):
                for q in range(2): X, Y = a+.02+.6*q, .10+.48*j; z = .78-.16*j; g.box(WOODL, X+.29, Y+.23, .5, .58, .46, z-.44, faces='nsew'); round_goods(g, r, X+.04, X+.54, Y+.03, Y+.43, z-.05, r.choice((.075, .085, .10)), [r.choice(('#e23b3b', '#f2b632', '#e8743b', '#7cb342', '#5a2a5a', '#f4e04d', '#3d7a35', '#c0392b'))], 5)
            g.m.cbox(a+.6, .55, 0, 1.2, 1.0, .8)
        mural(g, r, 1., d-5.6, 1.5, 2.8, .02, ('#7cb342', '#e8743b', '#f2b632', '#3d7a35', '#f4efe4'), 14, '#cfe5b8')
    gx = 3.0; gy0, gy1 = 6.2, d-2.1; n = max(1, min(4, int((w-1.4-gx-1.2)/2.9)))
    for i in range(n): gondola(g, gx+(w-1.3-gx)*(i+.5)/n, (gy0+gy1)/2, pi/2, gy1-gy0, 1.85, 4, WHT, fl, .42, P('#d9dcde'))
    nt = min(3, int((w-s.d1+2)/2.1))                          # tills with belts
    for i in range(nt):
        x = s.d1+1.0+i*2.1
        if x > w-1.6: break
        g.box(P('#d5d9dc'), x, 3.3, 0, .62, 2.4, .86, faces='nsew'); g.box(BLK, x, 3.6, .86, .50, 1.7, .02, faces='nsewt'); g.box(INOX, x, 2.45, .86, .60, .62, .03, faces='nsewt'); g.m.cbox(x, 3.3, 0, .62, 2.4, .95); cartons(g, r, x-.2, x+.2, 3.9, .88, .15, .2, food, (.07, .14), (.5, .9), 1); screen(g, r, (x+.18, 2.75, 1.32), .30, .24, 0, .15); g.box(BLK, x+.16, 2.75, .88, .05, .05, .34, faces='nsew'); g.tube(INOX, (x-.25, 2.1, .9), (x-.25, 2.1, 2.25), .02, 6); g.box(glow(C('#6fe08a')), x-.25, 2.1, 2.25, .22, .10, .22); g.m.spot('keeper', x+.68, 2.85, 0, pi, shop=s.id); g.m.spot('customer', x-.68, 2.9, 0, 0, shop=s.id)
    for i in range(7):                                        # trolleys
        x, y = s.d0-1.2, 1.9+.28*i; a = 0.
        for e in (-1, 1): g.quad(glass(C('#b8bec4')), (x+e*.26, y-.35, .45), (x+e*.24, y+.40, .55), (x+e*.27, y+.42, .98), (x+e*.29, y-.38, 1.02))
        g.beam(P('#3da35d'), (x-.30, y-.42, 1.03), (x+.30, y-.42, 1.03), .035, .035); g.box(INOX, x, y, .16, .44, .70, .03, faces='nsewt')
        if i == 0: g.quad(glass(C('#b8bec4')), (x-.27, y+.41, .55), (x+.27, y+.41, .55), (x+.27, y+.42, .98), (x-.27, y+.42, .98))
    g.m.cbox(s.d0-1.2, 2.8, 0, .62, 2.6, 1.0)
BREADS = ['#c98a3e', '#b5702c', '#d9a35a', '#8a5526']
def bake(s, x0, x1, n=4):
    """bread shelves in a wall frame"""
    g, r = s.g, s.r; WD = world(30, srgb('#c08a56')); g.box(WD, (x0+x1)/2, .25, 0, x1-x0, .5, .6, faces='nsewt')
    for k in range(n):
        z = .62+.42*k
        if k: g.box(WD, (x0+x1)/2, .22, z-.03, x1-x0, .44, .03, faces='nbt')
        x = x0+.05
        while x < x1-.3:
            w = min(r.choice((.4, .5, .6)), x1-.04-x); c = [r.choice(BREADS)]
            if r.random() < .5: round_goods(g, r, x, x+w, .06, .40, z-.01, .10, c, 5, 0, 1., 3)
            else:
                for q in range(int(w/.13)): u = x+.065+q*.13; k = P(c[0], 0).k(r.uniform(.85, 1.05)); g.mesh(k, [(u-.055, .05, z), (u-.055, .42, z), (u, .43, z+.03), (u, .04, z+.03), (u-.03, .06, z+.08), (u-.03, .41, z+.08), (u+.03, .06, z+.08), (u+.03, .41, z+.08), (u+.055, .05, z), (u+.055, .42, z)], [(-.9, 0, .3), (-.9, .4, .3), (0, .9, .4), (0, -.9, .4), (-.3, -.2, .9), (-.3, .4, .9), (.3, -.2, .9), (.3, .4, .9), (.9, 0, .3), (.9, .4, .3)], ((1, 0, 4), (1, 4, 5), (5, 4, 6), (5, 6, 7), (7, 6, 8), (7, 8, 9), (9, 1, 5), (9, 5, 7)))
            x += w+.03
    g.quad(P('#5a3a22'), (x1, .015, .6), (x0, .015, .6), (x0, .015, 2.4), (x1, .015, 2.4), (0, 1, 0)); g.box(WD, (x0+x1)/2, .28, 2.4, x1-x0, .56, .18, faces='nsewb'); g.quad(WARM, (x0+.05, .5, 2.396), (x1-.05, .5, 2.396), (x1-.05, .45, 2.396), (x0+.05, .45, 2.396), (0, 0, -1)); [g.m.light(x0+(x1-x0)*q, .5, 2.35, C('#ffd090'), .6) for q in (.25, .75)]; g.m.cbox((x0+x1)/2, .25, 0, x1-x0, .5, 2.5)
def sweets(s):
    g, r, w, d = s.g, s.r, s.w, s.d
    s.front(bg='#ef7fa8', fg='#ffffff', open_=True, head='#fdf0f4', stripe='#ff9cc0', lit=True); s.room(world(29, srgb('#fdeef2')), '#fdf3ea', '#f7b8cc', '#fffaf4', left='#cfeef0', right='#fbe3a8', lamps='panels', warm='#fff6ea')
    def bins(x0, x1):
        n = round((x1-x0)/.42)
        for k in range(3):
            for i in range(n):
                a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n; z = .45+.42*k; c = r.choice(BRIGHT); g.box(SHOPGLASS, (a+b)/2, .22, z, b-a-.02, .34, .26, faces='nsew'); g.quad(P(c, 1), (b-.02, .06, z+.20), (a+.02, .06, z+.20), (a+.02, .37, z+.15), (b-.02, .37, z+.15), (0, .2, .95)); round_goods(g, r, a+.05, b-.05, .08, .36, z+.13, .055, [c, r.choice(BRIGHT)], 5, 4, .8, 3); g.quad(P(c, 1), (b-.03, .395, z+.02), (a+.03, .395, z+.02), (a+.03, .395, z+.15), (b-.03, .395, z+.15), (0, 1, 0))
        g.box(WHT, (x0+x1)/2, .2, 0, x1-x0, .4, .43, faces='nsewt'); s.m.cbox((x0+x1)/2, .2, 0, x1-x0, .42, 2.0)
    with s.wall('l'): bins(.3, d-1.0)
    with s.wall('r'): bins(1.0, d-.3)
    with s.wall('b'): shelf(g, .6, w-.6, .3, 2.5, 6, WHT, P('#fbe3a8', 0), lambda k, a, b, z, c: bottles(g, r, a, b, .28, z, BRIGHT, (.065, .085), (c*.6, c*.85), '#ffffff', 4))
    counter(g, r, w*.5, d-1.5, 0, 1.6, P('#ef7fa8'), shop=s.id)
    for x, y in s.centre(.9, .9, 1.9, d-2.6): g.cyl(P('#ffffff'), x, y, 0, .45, .7, 14); [(g.tube(WHT, (x+.28*cos(a), y+.28*sin(a), .7), (x+.30*cos(a), y+.30*sin(a), 1.05), .01, 4), g.ball(P(r.choice(BRIGHT), 4), x+.30*cos(a), y+.30*sin(a), 1.12, .09, 8)) for a in [2*pi*i/7 for i in range(7)]]; g.m.cbox(x, y, 0, .8, .8, 1.1)
def flowers(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#e23b3b', '#f4a6c0', '#f2d23a', '#ffffff', '#c05cc8', '#e8743b', '#7a4ac0']
    s.front(bg='#2f5a3f', fg='#f7e3c8', open_=True, frame=WOODM, head=WOODM); s.room(world(2, srgb('#e8e4da')), '#e4ead9', '#3f6b4a', warm='#fff0d8')
    def bucket(x, y, c, h=.42):
        g.cyl(plain(2, srgb('#a9b0b4')), x, y, 0, .13, h*.75, 8, r2=.16, top=False); g.poly(P('#1f3a22', 0), [(x+.15*cos(2*pi*j/8), y+.15*sin(2*pi*j/8), h*.68) for j in range(8)], (0, 0, 1))
        for i in range(8): a, q = i*2.4, .17*math.sqrt((i+.5)/8); X, Y, Z = x+q*1.3*cos(a), y+q*1.3*sin(a), h+.18+r.uniform(-.05, .09); g.quad(P(r.choice(GREENS), 0), (x+q*.6*cos(a)-.008, y+q*.6*sin(a), h*.6), (x+q*.6*cos(a)+.008, y+q*.6*sin(a), h*.6), (X+.008, Y, Z), (X-.008, Y, Z)); g.mesh(P(c, 0), [(X+.066*cos(2*pi*j/5+i), Y+.066*sin(2*pi*j/5+i), Z) for j in range(5)]+[(X, Y, Z+.055)], [(cos(2*pi*j/5+i)*.8, sin(2*pi*j/5+i)*.8, .6) for j in range(5)]+[(0, 0, 1)], [(j, (j+1) % 5, 5) for j in range(5)])
    for side in 'lr':
        with s.wall(side):
            a, b = (.4, d-.9) if side == 'l' else (.9, d-.4)
            for row in range(2): g.box(WOODM, (a+b)/2, .2+.42*(1-row), 0, b-a, .42, .02+.36*row, faces='nsewt')
            for row in range(2):
                n = int((b-a)/.42)
                for i in range(n):
                    with g.m.at(0, 0, .02+.36*row): bucket(a+(b-a)*(i+.5)/n, .2+.42*(1-row), r.choice(pal))
            g.m.cbox((a+b)/2, .42, 0, b-a, .84, 1.1)
    counter(g, r, w/2, d-1.5, 0, 1.8, WOODM, WOODL, shop=s.id); plant(g, r, .6, d-.6, h=2.0); plant(g, r, w-.6, d-.6, h=1.8, kind='palm')
    with s.wall('b'): shelf(g, w*.25, w*.75, .3, 2.2, 4, WOODM, P('#3f6b4a', 0), lambda k, a, b, z, c: pots(g, r, a, b, .28, z, ('#c96f4a', '#e8e2d2', '#5b8a72', '#d9a13b'), (c*.4, c*.7)))
# ------------------------------------------------------------------ cafes and food counters
def espresso(g, x, y, z, a):
    """coffee machine, the barista stands where it looks"""
    with g.m.at(x, y, z, a+pi/2): g.bevel(plain(2, srgb('#c94f3b')), 0, .05, .10, .82, .42, .34, .03); g.box(INOX, 0, -.12, 0, .82, .36, .10); g.box(INOX, 0, .05, .44, .78, .40, .03); [g.cyl(DINOX, e, -.10, .26, .035, .07, 8, bottom=True) for e in (-.2, .2)]; [g.cyl(P('#f6f3ea', 4), -.3+.12*i, .02, .47, .04, .06, 8) for i in range(6)]; g.box(BLK, .62, .05, 0, .2, .3, .5); g.lathe(glass(C('#d8c8b0')), .62, .05, [(.05, .5), (.10, .72), (.10, .76)], 8)
def pastry(g, r):
    pal = BREADS+['#e9c46a', '#7a3b2a', '#f3e3d0', '#e8a0b0']
    return lambda k, x0, x1, y0, y1, z: [round_goods(g, r, x0+(x1-x0)*i/max(1, int((x1-x0)/.42))+.02, x0+(x1-x0)*(i+1)/max(1, int((x1-x0)/.42))-.02, y0, y1, z, r.choice((.065, .08)), [r.choice(pal)], 5, 1, 1., 3) for i in range(max(1, int((x1-x0)/.42)))]
def cafe(s, bg='#3a2418', fg='#f7e3c8', accent='#5b6f5a', wood=WOODM, open_=True, seats=True):
    g, r, w, d = s.g, s.r, s.w, s.d
    s.front(bg=bg, fg=fg, open_=open_, frame=wood, head=wood, gate=False, disp=False); s.room(PARQUET, '#e9e0d0', accent, '#4a4038', lamps='none'); L = min(5.2, w*.62); x0 = w-L-.3; y = d-1.75
    counter(g, r, x0+L*.2, y, 0, L*.4, WHT if accent == '#d8a08a' else wood, P('#e8e4dc', 4), .7, 1.05, shop=s.id); vitrine(g, r, x0+L*.7, y, 0, L*.6-.02, .7, 1.35, .62, wood, pastry(g, r), boards=2)
    with s.wall('b'):
        k = w-x0-L; g.box(wood, (w-x0)-L/2, .3, 0, L, .6, .92, faces='nset'); g.quad(world(29, srgb('#eef2ee')), (w-x0, .02, .92), (w-x0-L, .02, .92), (w-x0-L, .02, 2.1), (w-x0, .02, 2.1), (0, 1, 0)); g.m.cbox((w-x0)-L/2, .3, 0, L, .6, 1.0); X = (w-x0)-L; menu(g, r, X+.1, X+L-.1, 2.2, 2.95, .05, max(2, int(L/1.2))); [g.box(wood, X+L*.3, .16, z, L*.5, .26, .03, faces='nbt') for z in (1.45, 1.8)]; bottles(g, r, X+L*.06, X+L*.54, .26, 1.48, ('#7a3b2a', '#d9a13b', '#5b6f5a', '#e8e2d2'), (.03, .04), (.2, .28)); espresso(g, X+L*.72, .30, .92, pi/2)
    for i in range(3): pendant(g, x0+L*(i+.5)/3, y-.1, 2.15, HC, rad=.17, I=1.)
    if seats:
        for x, y_ in s.centre(1.35, 1.35, 1.0, d-3.0, side=.1, a=.55): cafe_set(g, r, x, y_, 2 if r.random() < .6 else 3, wood); pendant(g, x, y_, 2.3, HC, rad=.13, I=.75)
        with s.wall('l'): g.box(P('#7a4a35', 0), d*.45, .28, 0, d*.6, .56, .46, faces='nsewt'); g.box(P('#7a4a35', 0), d*.45, .08, .46, d*.6, .16, .5, faces='nsewt'); g.m.cbox(d*.45, .28, 0, d*.6, .56, .6); [g.m.spot('seat', d*.2+i*.8, .30, .46, pi/2) for i in range(int(d*.6/.8))]; mural(g, r, .8, d-1, 1.4, 2.8, .02, ('#c97b4a', '#e8d3b0', '#5b6f5a', '#3a2418', '#f2b632'), 9)
def cafe_set(g, r, x, y, n, wood=WOODM, z=0., top=None, seat=None, plates=True):
    """round table with n chairs"""
    round_table(g, x, y, .36, .74, top or wood, BLK, z); a0 = r.uniform(0, 2*pi)
    for i in range(n): a = a0+2*pi*i/n+r.uniform(-.15, .15); X, Y = x+.66*cos(a), y+.66*sin(a); chair(g, X, Y, a+pi, seat or wood, BLK, z, spot={}); g.m.cbox(X, Y, z, .38, .38, .5, a)
    if plates: g.cyl(P('#f6f3ea', 4), x+.1, y+.08, z+.74, .035, .07, 8); g.cyl(P('#f6f3ea', 4), x-.12, y-.06, z+.74, .09, .012, 10)
def bakery(s):
    g, r, w, d = s.g, s.r, s.w, s.d; s.front(bg='#f3dfb8', fg='#6a3a1a', frame=WOODM, head=WOODM, open_=True, gate=False); s.room(world(3, srgb('#e8d8c8')), '#f3e6cf', '#c98a5a', warm='#ffd9a0'); L = w-2.2
    with s.wall('b'): bake(s, .5, w-.5, 4)
    with s.wall('l'): bake(s, .8, d-1.6, 4)
    vitrine(g, r, w/2-.3, d-1.8, 0, L*.62, .72, 1.3, .55, WOODM, pastry(g, r), boards=2); counter(g, r, w/2-.3+L*.31+.62, d-1.8, 0, 1.15, WOODM, shop=s.id, stuff=False)
    for i in range(3): pendant(g, w*(i+.5)/3, d-1.9, 2.3, HC, rad=.18, I=1.)
    for x, y in s.centre(1.2, .7, 1.4, d-3.2, side=.3): table(g, x, y, 0, 1.2, .7, .75, WOODL); round_goods(g, r, x-.5, x+.5, y-.28, y+.28, .75, .11, BREADS, 5, 0, .8, 4)
def icecream(s):
    g, r, w, d = s.g, s.r, s.w, s.d; tubs = ['#f4a6c0', '#f7efe0', '#6a4028', '#b8e0c0', '#f2d23a', '#8a5ab8', '#e8743b', '#9ad0f0', '#c9a070', '#e23b5a']
    s.front(bg='#ff8fb0', fg='#ffffff', open_=True, head='#d8f0ee', lit=True, gate=False, stripe='#ffd0e0'); s.room(world(24), '#fdf6ec', '#ffc8d8', '#fffaf4', left='#d8f0ee', right='#d8f0ee', lamps='panels', warm='#fff4ea')
    L = min(w-2.0, 4.6); x = w/2-.4; y = d*.45
    with g.m.at(x, y, 0, 0):                                  # freezer with a curved pane
        g.box(P('#ffc8d8'), 0, 0, 0, L, .9, .92, faces='nsew'); g.box(INOX, 0, .05, .92, L, .80, .02, faces='nsewt'); n = int(L/.26)
        for i in range(n):
            for j in range(2): X, Y = -L/2+L*(i+.5)/n, -.16+.36*j; c = r.choice(tubs); g.box(INOX, X, Y, .90, .23, .32, .06, faces='nsew'); g.ball(P(c, 0), X, Y, .93, .13, 7, .09, low=0.)
        g.quad(SHOPGLASS, (-L/2, -.46, .92), (L/2, -.46, .92), (L/2, -.30, 1.36), (-L/2, -.30, 1.36)); g.quad(SHOPGLASS, (-L/2, -.30, 1.36), (L/2, -.30, 1.36), (L/2, .10, 1.40), (-L/2, .10, 1.40)); g.m.cbox(0, 0, 0, L, .92, 1.35); g.m.light(0, .1, 1.6, C('#ffffff'), .8)
        for q in (-.3, .3): g.m.spot('keeper' if q < 0 else 'stand', L*q, .85, 0, -pi/2, shop=s.id); g.m.spot('customer', L*q, -.95, 0, pi/2, shop=s.id)
    counter(g, r, x+L/2+.55, y+.05, 0, .9, P('#ff8fb0'), shop=s.id, stuff=False, keeper=False)
    with s.wall('b'):
        menu(g, r, w*.2, w*.8, 2.1, 2.9, .05, 3, '#ff8fb0', '#ffffff'); shelf(g, w*.2, w*.8, .3, 1.7, 3, WHT, P('#fdeef2', 0), lambda k, a, b, z, c: [g.lathe(P('#d9a35a', 0), a+.06+.13*i, .16, [(.012, 0), (.045, .13)], 6, z) for i in range(int((b-a)/.13))])
    for x_ in (.7, 1.3): stool(g, x_, 1.2, c='#ff8fb0'); g.m.cbox(x_, 1.2, 0, .3, .3, .7)
    g.lathe(P('#d9a35a', 0), w-.75, 1.1, [(.02, .1), (.26, 1.1), (.28, 1.15)], 12); g.ball(P('#f4a6c0', 0), w-.75, 1.1, 1.32, .30, 12); g.ball(P('#f7efe0', 0), w-.75, 1.1, 1.72, .24, 12); g.ball(P('#e23b3b', 4), w-.75, 1.1, 2.0, .07, 8); g.cyl(WHT, w-.75, 1.1, 0, .3, .1, 12); g.m.cbox(w-.75, 1.1, 0, .55, .55, 2)
def stall(s, bg, fg, front=None, tiles='#f2eee4', accent='#2a2a2c', what='grill', pal=('#e8743b', '#7cb342', '#f2d23a', '#c0392b', '#f4efe4')):
    """counter of the food court: glass over the dishes, lit menu, kitchen behind"""
    g, r, w, d = s.g, s.r, s.w, s.d; m = s.m; front = front or world(29, srgb(tiles))
    s.front(bg=bg, fg=fg, lit=True, open_=True, gate=False, head=accent, H=2.9, stripe=fg); s.room(world(29, srgb('#e8e8e4')), world(29, srgb(tiles)), world(29, srgb(tiles)), '#3a3a3c', lamps='none'); y = .75; L = w-1.35
    g.box(front, .24+L/2, y, 0, L, .8, .95, faces='nsew'); g.box(P('#eceae4', 4), .24+L/2, y-.02, .95, L+.02, .88, .04, faces='nsewtb'); g.quad(WARM, (.26, y-.414, .90), (.22+L, y-.414, .90), (.22+L, y-.414, .93), (.26, y-.414, .93), (0, -1, 0)); m.cbox(.24+L/2, y, 0, L, .82, 1.05); g.box(front, w-.32, y+.3, 0, .16, .3, .95, faces='nsewt')
    a, b = .5, .24+L*.60; g.quad(SHOPGLASS, (a, y-.36, .99), (b, y-.36, .99), (b, y-.22, 1.36), (a, y-.22, 1.36)); g.quad(SHOPGLASS, (a, y-.22, 1.36), (b, y-.22, 1.36), (b, y+.05, 1.38), (a, y+.05, 1.38)); n = max(2, int((b-a)/.36))      # dishes
    for i in range(n):
        for j in (0, 1): X, Y = a+(b-a)*(i+.5)/n, y-.17+.30*j; g.box(INOX, X, Y, .985, .32, .27, .05, faces='nsew'); c = [r.choice(pal) for _ in range(2)]; round_goods(g, r, X-.14, X+.14, Y-.11, Y+.11, 1.0, r.choice((.045, .055)), c, 5)
    x = .24+L*.80; g.box(BLK, x, y+.05, .99, .28, .24, .05); g.box(BLK, x, y+.03, 1.03, .05, .05, .14, faces='nsew'); screen(g, r, (x, y+.05, 1.28), .28, .20, pi/2, .18); g.box(BLK, x+.28, y-.2, .99, .09, .16, .05); m.spot('keeper', x, y+.80, 0, -pi/2, shop=s.id); m.spot('customer', x, y-.95, 0, pi/2, shop=s.id); m.spot('stand', (a+b)/2, y+.80, 0, -pi/2, shop=s.id)
    with s.wall('b'):
        menu(g, r, .4, w-.4, 2.05, 2.85, .10, max(2, int(w/1.7)), '#26201c', fg); g.box(INOX, w/2, .35, 0, w-.3, .70, .90, faces='nset'); m.cbox(w/2, .35, 0, w-.3, .7, 1.2); g.box(INOX, w*.62, .40, 1.62, w*.52, .8, .36, faces='nsewb'); z = .90
        if what in ('grill', 'pizza', 'wok', 'fry'):
            for i in range(3): X = w*(.45+.17*i); g.box(BLK, X, .36, z, w*.15, .52, .05, faces='nsewt'); [g.quad(glow(C('#ff7a30')), (X+w*.05-q*w*.04, .634, z+.012), (X+w*.05-q*w*.04-.05, .634, z+.012), (X+w*.05-q*w*.04-.05, .634, z+.035), (X+w*.05-q*w*.04, .634, z+.035), (0, 1, 0)) for q in range(3)]; (g.lathe(DINOX, X, .36, [(.06, .05), (.17, .12), (.18, .13), (.05, .06)], 10, z) if what == 'wok' else round_goods(g, r, X-.12, X+.12, .2, .5, z+.05, .05, ['#6a3a20', '#8a4a28'], 6) if what == 'grill' else g.cyl(P('#e0a050', 0), X, .36, z+.05, .15, .02, 12))
        if what == 'spit':
            for i in range(2): X = w*(.42+.24*i); g.cyl(INOX, X, .34, z, .20, .05, 12); g.lathe(P('#8a4a26', 0), X, .34, [(.07, .10), (.16, .22), (.19, .50), (.17, .62), (.05, .70)], 10, z); g.tube(INOX, (X, .34, z), (X, .34, z+.78), .012, 5); g.box(DINOX, X, .08, z, .44, .06, .74); g.quad(glow(C('#ff6a28')), (X+.17, .115, z+.10), (X-.17, .115, z+.10), (X-.17, .115, z+.66), (X+.17, .115, z+.66), (0, 1, 0))
        if what == 'juice': [g.lathe(glass(C(r.choice(('#f2902a', '#e23b5a', '#7cb342', '#f2d23a')))), w*(.4+.1*i), .34, [(.05, 0), (.10, .26), (.11, .28)], 10, z) for i in range(5)]; round_goods(g, r, w*.08, w*.32, .15, .6, z, .06, ['#f2902a', '#e8743b'], 7)
        if what in ('sushi', 'salad'): [g.cyl(P(r.choice(('#1f2a22', '#e8e2d2', '#c94f3b')), 4), w*(.35+.09*i), .36, z, .09, .05, 10) for i in range(7)]; cartons(g, r, w*.06, w*.3, .5, z, .3, .3, pal, (.1, .2), (.4, .9), 2)
        g.box(plain(2, srgb('#aeb3b8')), w*.14, .36, z if what not in ('juice', 'sushi', 'salad') else 1.62, .42, .50, .52); g.box(BLK, w*.14, .615, (z if what not in ('juice', 'sushi', 'salad') else 1.62)+.10, .32, .01, .30, faces='n')
    for i in range(max(2, int(w/1.6))): n = max(2, int(w/1.6)); pendant(g, w*(i+.5)/n, y-.05, 2.12, HC, '#ffd79a', P(accent if isinstance(accent, str) else '#202225'), .15, 1.)
    [m.light(w*q, d-1.0, 3.3, C('#fff4e4'), .9) for q in (.25, .75)]; panels(g, .5, d-1.6, w-.5, d-.6, HC, 2, 1, .9, .3, '#fff4e4', .5)
# ------------------------------------------------------------------ services
def bank(s):
    g, r, w, d = s.g, s.r, s.w, s.d; s.front(bg='#1f3f6e', fg='#ffffff', lit=True, door=2.0, disp=False, head='#dfe6ee', gate=False); s.room(world(14, srgb('#f0f0f0')), '#eef1f4', '#1f3f6e', lamps='panels', warm='#f8fbff')
    for i in range(3): atm(g, r, .62, 2.0+i*1.3, 0)
    n = 2 if w < 10 else 3
    for i in range(n): x = w*.40+(w*.55)*(i+.5)/n; counter(g, r, x, d-2.1, 0, 1.5, WOODL, shop=s.id, led=COOL); g.quad(SHOPGLASS, (x-.75, d-2.1-.2, 1.0), (x+.2, d-2.1-.2, 1.0), (x+.2, d-2.1-.2, 1.7), (x-.75, d-2.1-.2, 1.7))
    with s.wall('b'): mural(g, r, w*.1, w*.6, 1.2, 3.0, .02, ('#1f3f6e', '#4a7ab8', '#dfe6ee', '#f2b632'), 8, '#c9d8ea')
    for i in range(2): bench(g, w*.55, 2.6+i*1.3, pi/2, 1.8)
    plant(g, r, w-.6, 1.5, h=1.9)
def atm(g, r, x, y, a, shop='bank'):
    """cash machine looking along a"""
    with g.m.at(x, y, 0, a): g.bevel(P('#24508a'), 0, 0, 0, .55, .72, 1.62, .03, solid=True); g.box(P('#dfe6ee'), 0, 0, 1.62, .60, .76, .30); screen(g, r, (.285, 0, 1.22), .36, .27, 0, .22, ('#2f86d0', '#9ad0f0', '#dfe6ee')); g.quad(P('#c3c7cb', 2), (.28, -.2, .86), (.36, -.2, .80), (.36, .2, .80), (.28, .2, .86)); g.box(BLK, .29, 0, .62, .03, .34, .05); g.quad(glow(C('#5ad08a')), (.29, .24, 1.0), (.29, .29, 1.0), (.29, .29, 1.05), (.29, .24, 1.05)); g.m.spot('atm', .85, 0, 0, pi)
def salon(s):
    g, r, w, d = s.g, s.r, s.w, s.d; s.front(bg='#22252b', fg='#f0c0a0', disp=False, head='#e8dcd4', gate=False); s.room(world(13, srgb('#f4ece6')), '#f2e9e2', '#c98a78', warm='#fff0e0')
    for side in 'lr':
        n = int((d-2.6)/1.35)
        with s.wall(side):
            for i in range(n):
                x = (.8 if side == 'l' else 1.7)+1.35*i; mirror(g, x, .04, .95, .75, 1.15, pi/2); [g.box(LED, x+e*.46, .06, 1.02+.24*j, .05, .04, .05, faces='n') for e in (-1, 1) for j in range(5)]; g.box(WHT, x, .18, .86, 1.0, .34, .04); bottles(g, r, x-.45, x+.45, .32, .90, ('#e8a0b0', '#f0ece4', '#5a3448', '#d9b25a'), (.03, .045), (.12, .2)); g.m.light(x, .6, 2.3, C('#fff0e0'), .5)
                g.bevel(BLK, x, 1.0, .42, .56, .52, .12, .04); g.bevel(BLK, x, 1.28, .54, .54, .12, .52, .04); [g.box(BLK, x+e*.27, 1.0, .54, .06, .42, .16) for e in (-1, 1)]; g.cyl(INOX, x, 1.0, .04, .04, .4, 8); g.cyl(INOX, x, 1.0, 0, .26, .04, 12); g.m.cbox(x, 1.0, 0, .6, .6, .9); g.m.spot('seat', x, 1.0, .54, -pi/2)
            g.m.cbox(d/2, .17, 0, d-2.4, .34, 1.0)
    counter(g, r, w/2, d-1.3, 0, 1.6, WHT, shop=s.id); 
    with s.wall('b'): shelf(g, w*.25, w*.75, .28, 2.3, 4, WHT, P('#f4dcd4', 0), lambda k, a, b, z, c: bottles(g, r, a, b, .26, z, ('#e8a0b0', '#f0ece4', '#5a3448', '#d9b25a', '#8fb8b0'), (.04, .055), (c*.4, c*.65)))
def music(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#b5702c', '#7c2d2d', '#1f2229', '#d9a35a', '#2f5d62', '#e8e2d2']
    def guitar(x, y, z, c, k=1.):                             # hangs on the wall, looks to +y
        o = [(0, 0), (.17, .04), (.20, .16), (.135, .28), (.155, .40), (.09, .48), (0, .50), (-.09, .48), (-.155, .40), (-.135, .28), (-.20, .16), (-.17, .04)]; F = [(x-a*k, y+.09, z+b*k) for a, b in o]; g.poly(P(c, 4), F, (0, 1, 0)); [g.quad(P(c, 1).k(.6), (F[i][0], y, F[i][2]), (F[(i+1) % 12][0], y, F[(i+1) % 12][2]), F[(i+1) % 12], F[i]) for i in range(12)]; g.poly(BLK, [(x-.045*k*cos(2*pi*j/10), y+.093, z+(.27+.045*sin(2*pi*j/10))*k) for j in range(10)], (0, 1, 0)); g.box(WOODD, x, y+.085, z+.30*k, .05*k, .03, .72*k, faces='newt'); g.box(WOODD, x, y+.085, z+1.02*k, .08*k, .03, .13*k, faces='newt')
    s.front(bg='#1f2229', fg='#f2b632', frame=WOODD, disp=lambda a, b, y0, y1, z: [guitar(a+(b-a)*(i+.5)/max(1, int((b-a)/.6)), y1-.05, z+.2, r.choice(pal)) for i in range(max(1, int((b-a)/.6)))]); s.room(PARQUET, '#e6dccb', '#3a3440', '#2c2a2e', warm='#ffdcae')
    for side in 'lr':
        with s.wall(side): a, b = (.4, d-1.5) if side == 'l' else (1.5, d-.4); n = int((b-a)/.52); g.quad(P('#8a5a3a', 0), (b, .012, .9), (a, .012, .9), (a, .012, 3.4), (b, .012, 3.4), (0, 1, 0)); [guitar(a+(b-a)*(i+.5)/n, .03, 1.0+1.2*j, r.choice(pal), .92) for i in range(n) for j in (0, 1)]; g.box(BLK, (a+b)/2, .22, 0, b-a, .4, .55, faces='nset'); g.m.cbox((a+b)/2, .2, 0, b-a, .42, 2.4)
    x, y = w*.33, d*.45; g.lathe(P('#b3261e', 4), x, y, [(.28, .05), (.28, .5)], 14); [(g.cyl(P('#b3261e', 4), x+a, y+b, h, q, .2, 12), g.cyl(PAPER, x+a, y+b, h+.2, q*.96, .012, 12), g.tube(INOX, (x+a, y+b, 0), (x+a, y+b, h), .014, 5)) for a, b, h, q in ((-.25, .1, .75, .15), (.25, .1, .75, .17), (.55, -.35, .5, .2), (-.6, -.3, .55, .17))]; [(g.lathe(plain(3, srgb('#d8b04a')), x+a, y+b, [(.24, 0), (.03, .04), (0, .05)], 12, h), g.tube(INOX, (x+a, y+b, 0), (x+a, y+b, h+.05), .012, 5)) for a, b, h in ((-.7, .1, 1.15), (.7, .15, 1.2))]; g.m.cbox(x, y, 0, 1.6, 1.0, 1.1)
    x = w*.68; g.box(BLK, x, d*.5, 0, 1.4, .55, .72, faces='nsewt'); g.box(BLK, x, d*.5+.22, .72, 1.4, .12, .35); g.box(P('#f6f6f2', 4), x, d*.5-.18, .72, 1.3, .16, .025, faces='nsewt'); g.boxes([(x-.62+.052*i, x-.62+.052*i+.02, d*.5-.18, d*.5-.10, .745, .757, C('#101014'), 'nsewt') for i in range(24) if i % 7 not in (2, 6)], 4); g.m.cbox(x, d*.5, 0, 1.4, .6, 1.05); counter(g, r, w/2, d-1.5, 0, 1.8, WOODD, shop=s.id)
def pets(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#e8743b', '#3da35d', '#2f86d0', '#f2b632', '#f4efe4', '#8a4b2a', '#7a4ac0']; F = lambda k, a, b, z, c: cartons(g, r, a, b, .38, z, .32, c, pal, (.18, .36), (.6, .95), 3)
    s.front(bg='#3da35d', fg='#ffffff', lit=True, head='#eef4e2', disp=lambda a, b, y0, y1, z: cartons(g, r, a, b, y1-.2, z, .4, .8, pal, (.25, .45), (.5, .95), 2)); s.room(world(13, srgb('#eef0e6')), '#eef2e4', '#8fbf8a', lamps='panels', warm='#fffaf0')
    with s.wall('l'): shelf(g, .3, d-1.5, .40, 2.2, 4, WOODL, fill=F)
    with s.wall('r'):                                         # aquariums
        n = int((d-2.2)/.95)
        for i in range(n):
            for j in range(3): x, z = 1.7+.95*i, .30+.72*j; g.box(BLK, x, .25, z-.05, .92, .46, .05); k = [tuple(v*q for v in C('#3aa0c8')) for q in (.35, .35, .8, .8)]; g.mesh(glow(), [(x+.44, .40, z), (x-.44, .40, z), (x-.44, .40, z+.5), (x+.44, .40, z+.5)], (0, 1, 0), ((0, 1, 2), (0, 2, 3)), C=k); g.box(P('#d9c79a', 0), x, .41, z, .86, .06, .05, faces='nt'); [g.tri(P(r.choice(('#e8743b', '#f2d23a', '#ffffff')), 1), (x+a+.05, .44, z+b-.02), (x+a+.05, .44, z+b+.03), (x+a-.03, .44, z+b), (0, 1, 0)) for a, b in [(r.uniform(-.35, .35), r.uniform(.12, .42)) for _ in range(6)]]; [g.quad(P('#3d8a45', 0), (x+a+.01, .43, z+.04), (x+a-.01, .43, z+.04), (x+a-.03, .43, z+.3), (x+a+.0, .43, z+.32), (0, 1, 0)) for a in (-.3, -.24, .2, .28)]; g.box(BLK, x, .25, z+.5, .92, .46, .05); g.m.light(x, .7, z+.3, C('#6ac8e8'), .10, 1)
        g.m.cbox(1.7+.95*(n-1)/2, .25, 0, .95*n, .5, 2.4)
    counter(g, r, w*.4, d-1.4, 0, 1.8, WOODL, shop=s.id); [gondola(g, x, y, 0, 1.7, 1.4, 3, WOODL, F, .40) for x, y in s.centre(1.7, .82, 2.2, d-2.6)]
def tea(s):
    g, r, w, d = s.g, s.r, s.w, s.d; pal = ['#b5402a', '#d9a13b', '#7a3b2a', '#6a7a3a', '#c9762c', '#e8d3a0', '#4a2a1a']
    s.front(bg='#5a2a1a', fg='#f2d08a', frame=WOODD, head=WOODD, open_=True); s.room(world(3, srgb('#e8d0c0')), '#ecdcc0', '#8a4a2a', warm='#ffd49a')
    for side in 'lr':
        with s.wall(side):
            a, b = (.4, d-.9) if side == 'l' else (.9, d-.4); shelf(g, a, b, .28, 2.5, 6, WOODM, fill=lambda k, p, q, z, c: bottles(g, r, p, q, .26, z, pal, (.07, .085), (c*.6, c*.8), '#d9b25a', 4) if k > 1 else None, solid=True); n = int((b-a)/.5)
            for i in range(n): x = a+(b-a)*(i+.5)/n; g.loft(world(23, srgb('#e0c89a')), [(x, .55, 0, .20, .20), (x, .55, .25, .23, .23), (x, .55, .52, .20, .20)], 10, cap1=False); g.lathe(P(r.choice(pal), 0), x, .55, [(.20, .46), (.10, .58), (0, .62)], 10)
            g.m.cbox((a+b)/2, .4, 0, b-a, .8, .8)
    counter(g, r, w/2, d-1.5, 0, 1.8, WOODD, WOODM, shop=s.id); [pendant(g, w*q, d-1.6, 2.2, HC, '#ffc070', P('#8a4a2a'), .2, 1.) for q in (.35, .65)]
    with s.wall('b'): shelf(g, w*.2, w*.8, .28, 2.5, 6, WOODM, fill=lambda k, p, q, z, c: bottles(g, r, p, q, .26, z, pal, (.07, .085), (c*.6, c*.8), '#d9b25a', 4))
def agency(s):
    g, r, w, d = s.g, s.r, s.w, s.d; s.front(bg='#2fa0c8', fg='#ffffff', lit=True, head='#eaf6fb', disp=lambda a, b, y0, y1, z: [(slab(g, P(c, 0), (a+(b-a)*(i+.5)/2, y1-.15, z+1.0), (b-a)*.45, 1.5, -pi/2, 0, .03), mural_front(g, r, a+(b-a)*(i+.5)/2, y1-.19, z+1.0, (b-a)*.4, 1.4)) for i, c in enumerate(('#2fa0c8', '#f2b632'))], gate=False); s.room(world(15, srgb('#f0dcc0')), '#eef4f6', '#2fa0c8', lamps='panels')
    for i, (x, y) in enumerate(s.centre(1.5, .75, 2.4, d-1.2, side=.3)[:4]): counter(g, r, x, y, 0, 1.5, WOODL, shop=s.id if i == 0 else None, h=.78, keeper=i == 0); chair(g, x-.3, y-.85, pi/2, P('#2fa0c8')); chair(g, x+.4, y-.85, pi/2, P('#2fa0c8')); chair(g, x+.15, y+.75, -pi/2, BLK); g.m.cbox(x+.05, y-.85, 0, 1.1, .4, .6)
    with s.wall('b'): mural(g, r, .5, w-.5, 1.2, 3.2, .02, ('#f2b632', '#f7e3b0', '#1f6f9a', '#3da35d', '#ffffff', '#e8743b'), 13, '#7fd0e8')
def mural_front(g, r, x, y, z, w, h):
    """little poster looking to -y"""
    with g.m.at(x, y, 0, pi): mural(g, r, -w/2, w/2, z-h/2, z+h/2, 0, ('#f7e3b0', '#1f6f9a', '#3da35d', '#e8743b', '#ffffff', '#e23b3b'), 7)
def closed(s):
    """shop with the shutter down"""
    g, w = s.g, s.w; s.front(open_=True, bg='#6a6e73', fg='#e8e8e8', gate=False, spot=False); n = 26
    g.quad(world(20, srgb('#d5d8da')), (.24, .16, 0), (w-.24, .16, 0), (w-.24, .16, 3.0), (.24, .16, 3.0)); g.box(DINOX, w/2, .14, 0, w-.48, .06, .10); g.m.cwall(w/2, .2, 0, w, .14, 3.); [g.box(P('#c9ccce'), w/2, .15, .28*i+.3, w-.5, .035, .02, faces='nstb') for i in range(10)]
def display(s, what='fashion', bg='#22252b', fg='#ffffff', accent='#b98d5e', pal=CLOTH):
    """window without a room behind it"""
    g, r, w = s.g, s.r, s.w; d = 1.25; s.front(open_=True, bg=bg, fg=fg, gate=False, spot=False); g.quad(SHOPGLASS, (.24, .05, .10), (w-.24, .05, .10), (w-.24, .05, 3.0), (.24, .05, 3.0)); g.box(BLK, w/2, .05, 0, w-.48, .10, .10, faces='nst'); g.m.cwall(w/2, .1, 0, w, .16, 3.); [g.box(BLK, w*i/3, .05, .1, .025, .06, 2.9, faces='nsew') for i in (1, 2)]
    g.box(P('#dcd7cc'), w/2, .7, 0, w-.4, 1.15, .25, faces='t', cell=1.); g.quad(P(accent, 0), (0, d, .2), (w, d, .2), (w, d, 3.1), (0, d, 3.1), (0, -1, 0), 1.2); [g.quad(P(accent, 0).k(.8), (x, .3, .2), (x, d, .2), (x, d, 3.1), (x, .3, 3.1)) for x in (.24, w-.24)]; g.quad(WHT, (0, d, 3.05), (w, d, 3.05), (w, .28, 3.05), (0, .28, 3.05), (0, 0, -1))
    n = max(2, int(w/1.7))
    for i in range(n): x = w*(i+.5)/n; g.m.light(x, .5, 3.0, C('#fff0d8'), 1.1); g.poly(WARM, [(x+.06*cos(-2*pi*j/8), .5+.06*sin(-2*pi*j/8), 3.044) for j in range(8)], (0, 0, -1))
    z = .25; back = lambda: s.m.at(w, d-.03, 0, pi)          # back(): wall frame at the back of the window
    if what in ('fashion', 'kids', 'sport'):
        n = 2; q = ('#c6f03a', '#e23b3b', '#2f86d0', '#1f2229'); family(g, r, .7, w-.7, .72, z, -pi/2, n, OUTFITS if what == 'fashion' else [(r.choice(BRIGHT), r.choice(CLOTH), k) for k in ('pants', 'dress', 'skirt')] if what == 'kids' else [(c, '#1f2229', 'pants') for c in q], k=.68 if what == 'kids' else 1.)
        if what == 'sport': [g.ball(P(r.choice(('#f6f6f2', '#e8743b', '#f2b632'))), w*q, .5, z+.12, .115, 8) for q in (.12, .36, .64)]
        elif what == 'kids': [g.box(P(r.choice(BRIGHT)), w*q, .5, z, .22, .22, .22, q*9, faces='nsewt') for q in (.16, .38, .62, .86)]
        else: [handbag(g, w*q, .45, z, -pi/2, c=r.choice(pal)) for q in (.33, .67)]
    elif what == 'bags': [(g.box(WHT, x, .7, z, .45, .4, h, faces='nsewt'), handbag(g, x, .7, z+h, -pi/2, .36, .27, .15, r.choice(('#8a4b32', '#c94f63', '#20242c', '#d9a13b', '#5b8a72')))) for x, h in [(.8+(w-1.6)*i/max(1, int(w/1.1)-1), r.choice((.3, .6, .9))) for i in range(int(w/1.1))]]
    elif what == 'plants': [plant(g, r, .9+(w-1.8)*i/3, .75, z, r.uniform(1.2, 2.), r.choice(('#d9d5cc', '#b5653f', '#3a3f48')), kind=('ficus', 'palm', 'snake')[i % 3], n=16, solid=False) for i in range(4)]
    elif what == 'screens': n = max(2, int(w/2.2)); [(tv(g, r, w*(i+.5)/n, d-.06, 1.75, min(1.7, w/n-.3), -pi/2), g.box(WHT, w*(i+.5)/n, .6, z, .9, .4, .5, faces='nsewt'), laptop(g, r, w*(i+.5)/n-.2, .6, z+.5, -pi/2)) for i in range(n)]
    elif what == 'home': chair(g, w*.2, .7, -pi/2, P('#d9a98a', 0), WOODM, z); table(g, w*.55, .72, 0, 1.6, .6, .74+z, WOODM, WOODM, solid=False); [pendant(g, w*q, .72, 2.1, 3.05, rad=.2, I=.4) for q in (.3, .55, .8)]
    if what in ('bottles', 'toys', 'books', 'home'):
        with back():
            if what == 'home': pots(g, r, w*.32, w*.58, .55, .74+z, ('#c8bca8', '#8f9d8a', '#d9a98a', '#3f5a63', '#f0ebe0', '#b5653f'), (.2, .4), (.08, .13)); pots(g, r, w*.06, w*.28, .7, z, ('#c8bca8', '#3f5a63', '#b5653f'), (.4, .7), (.13, .18))
            else:
                for i in range(3):
                    y0 = .12+.30*i; h = z+.95-.38*i; g.box(P(accent, 0).k(1.3), w/2, y0+.15, z, w-.8, .30, h-z, faces='nt')
                    if what == 'bottles': bottles(g, r, .6, w-.6, y0+.24, h, pal if pal is not CLOTH else ('#e8a0b0', '#f4e6da', '#c25b74', '#d9b25a', '#f0f0ee', '#8a2f4c', '#b8d0c8', '#5a3448'), (.045, .07), (.18, .30), '#d9b25a')
                    elif what == 'toys': cartons(g, r, .6, w-.6, y0+.27, h, .22, .36, BRIGHT, (.2, .42), (.6, .95), 1)
                    else: n = int((w-1.2)/.42); [slab(g, P(r.choice(BOOKC), 0), (.6+(w-1.2)*(k+.5)/n, y0+.14, h+.14), .19, .27, pi/2, .2, .03) for k in range(n)]
    if what in ('fashion', 'bags', 'sport', 'kids'):
        with back(): mural(g, r, .5, w-.5, 1.5, 2.9, 0, ('#ffffff', accent, '#d8c8a8', '#7a5236'), 6)
def soon(s, pal=None):
    """painted hoarding in front of a shop that is being built"""
    g, r, w = s.g, s.r, s.w; pal = pal or r.choice((('#f2b632', '#e8743b', '#7a3440', '#f7ead0'), ('#2fa0c8', '#1f3f6e', '#f2d23a', '#eaf6fb'), ('#3f6b4a', '#8fbf8a', '#f0e6c8', '#c25b34'), ('#8a55b5', '#ef7fa8', '#f9d5dc', '#3a2a5a'))); g.box(P(pal[3], 0), w/2, .16, 0, w, .06, 3.05, faces='s'); n = max(2, round(w/1.25)); [g.quad(P('#8f949a'), (w*i/n-.006, .118, 0), (w*i/n+.006, .118, 0), (w*i/n+.006, .118, 3.05), (w*i/n-.006, .118, 3.05)) for i in range(1, n)]
    with s.m.at(w, .115, 0, pi): mural(g, r, .3, w-.3, .15, 2.95, 0, pal[:3], 9)
    s.front(open_=True, bg=pal[1], fg='#ffffff', gate=False, spot=False, head=pal[3]); g.m.cwall(w/2, .2, 0, w, .14, 3.); g.m.light(w/2, -.9, 4.2, C('#fff0dc'), .8)
def art(s, h=4.4, style=None):
    """piece of public wall: lit poster frames, planted wall, wooden slats or a big abstract mural"""
    g, r, w = s.g, s.r, s.w; k = style or r.choice(('posters', 'mural', 'slats', 'green', 'posters')); g.quad(P('#ece7dd', 0), (0, 0, 0), (w, 0, 0), (w, 0, h), (0, 0, h), (0, -1, 0), 1.6); g.box(P('#5a5650'), w/2, 0, 0, w, .03, .12, faces='st'); g.m.cwall(w/2, .07, 0, w, .14, h)
    if k == 'posters':
        n = max(1, int(w/3.3))
        for i in range(n):
            x = w*(i+.5)/n; g.box(BLK, x, -.05, .55, 1.72, .12, 2.6, faces='nsewtb'); pal = r.choice((('#f2b632', '#e8743b', '#7a3440'), ('#2fa0c8', '#1f3f6e', '#f2d23a'), ('#3f6b4a', '#d8e8c8', '#c25b34'), ('#8a55b5', '#ef7fa8', '#3a2a5a'), ('#20242c', '#e8d8b8', '#c0392b'))); b = r.choice(('#f7ead0', '#eaf6fb', '#fdf0f2', '#22252b')); lit = lambda c: glow(tuple(v*.62 for v in C(c))); g.quad(lit(b), (x-.78, -.125, .63), (x+.78, -.125, .63), (x+.78, -.125, 3.07), (x-.78, -.125, 3.07), (0, -1, 0))
            for j in range(4): c = lit(r.choice(pal)); q = r.uniform(.18, .55); X, Z_ = r.uniform(x-.72+q, x+.72-q) if q < .7 else x, r.uniform(.7+q, 3.0-q); e = -.137-.012*j; g.poly(c, [(X+q*cos(2*pi*i_/12), e, Z_+q*sin(2*pi*i_/12)) for i_ in range(12)], (0, -1, 0)) if r.random() < .5 else g.quad(c, (X-q, e, Z_-q*.6), (X+q, e, Z_-q*.6), (X+q, e, Z_+q*.6), (X-q, e, Z_+q*.6), (0, -1, 0))
            g.m.light(x, -.8, 3.2, C('#fff4e6'), .35)
    elif k == 'mural':
        with s.m.at(w, -.02, 0, pi): mural(g, r, .3, w-.3, .5, 4., 0, r.choice((('#c25b34', '#f0d9a8', '#22405e', '#d9a13b'), ('#8fbf8a', '#3f6b4a', '#f7ead0', '#e8743b'), ('#ef7fa8', '#8ad0f0', '#f4e04d', '#ffffff'))), 16)
    elif k == 'slats': n = int(w/.16); g.boxes([(w*(i+.2)/n, w*(i+.7)/n, -.07, 0, .12, h-.05, tuple(v*r.uniform(.85, 1.1) for v in C('#a8744a')), 'sew') for i in range(n)], 1); [g.m.light(w*q, -.7, h-.2, C('#ffe0b0'), .9) for q in (.25, .75)]
    else:
        g.box(P('#2e3a2c', 0), w/2, -.04, .3, w-.4, .10, h-.7, faces='sewtb'); V, N, K, T = [], [], [], []
        for i in range(int(w*(h-.8)*6.5)):
            x, z = r.uniform(.3, w-.3), r.uniform(.4, h-.5); c = tuple(v*r.uniform(.7, 1.35) for v in C(r.choice(GREENS+['#8fae4a', '#a8c060']))); L = r.uniform(.20, .42); a = r.uniform(-.8, .8); o = len(V); u = r.uniform(.06, .12); V += [(x-u, -.10, z), (x+u, -.10, z), (x+u*1.2+a*L*.5, -.10-L*.45, z-L*.25), (x-u*1.2+a*L*.5, -.10-L*.45, z-L*.25), (x+a*L, -.10-L*.5, z-L)]; N += [(0, -.6, .8)]*5; K += [tuple(v*.6 for v in c)]*2+[c]*3; T += [(o, o+1, o+2), (o, o+2, o+3), (o+3, o+2, o+4)]
        g.mesh(plain(1, (255, 255, 255)), V, N, T, C=K); [g.m.light(w*q, -.9, h-.2, C('#fff4e0'), 1.) for q in (.2, .5, .8)]
def wc(s):
    """toilets: women left, men right; wash basins, mirrors, cubicles"""
    g, r, w, d = s.g, s.r, s.w, s.d; m = s.m; tile, dark = world(29, srgb('#eef2f2')), P('#3a4a52'); h = 2.9; g.flat(world(13, srgb('#d8dcdc')), sbox(0, 0, w, d), 0, cell=1.5); m.cflat(sbox(0, 0, w, d), 0); g.flat(P('#f4f4f2', 0), sbox(0, .1, w, d), h, up=False, cell=1.6)
    D = 1.15; doors = [w*.25-D/2, w*.75-D/2]; holes = [(x, x+D, 0, 2.3) for x in doors]; g.wall(P('#2f5d6a', 0), (0, 0), (w, 0), 0, 4.4, .16, holes, tile, WHT, 1.4)
    for a, b in (((w-.05, d-.05), (.05, d-.05)), ((.05, d), (.05, .16)), ((w-.05, .16), (w-.05, d))): g.quad(tile, (*a, 0), (*b, 0), (*b, h), (*a, h), None, 1.5)
    m.cwall(w/2, d, 0, w, .14, h); m.cwall(0, d/2, 0, .14, d, h); m.cwall(w, d/2, 0, .14, d, h); g.box(tile, w/2, d/2+.08, 0, .14, d-.18, h, faces='ew', cell=1.4); m.cwall(w/2, d/2+.08, 0, .14, d-.16, h); g.box(P('#e9e5da'), w*.5, -.03, 2.42, w*.86, .05, .5, faces='nsewtb')
    for i, x in enumerate(doors):                             # pictograms and doors standing open
        X = x+D/2; c = glow(tuple(v*.8 for v in C('#ffffff'))); q = -.07; g.poly(c, [(X+.055*cos(2*pi*j/10), q, 2.80+.055*sin(2*pi*j/10)) for j in range(10)], (0, -1, 0)); (g.tri(c, (X-.12, q, 2.52), (X+.12, q, 2.52), (X, q, 2.76), (0, -1, 0)) if i == 0 else g.quad(c, (X-.07, q, 2.52), (X+.07, q, 2.52), (X+.09, q, 2.73), (X-.09, q, 2.73), (0, -1, 0)))
    s.dc = doors[0]+D/2; m.spot('door', s.dc, .1, 0, -pi/2, shop=s.id, w=D)
    for i in (0, 1):
        x0, x1 = (.05, w/2-.07) if i == 0 else (w/2+.07, w-.05); W = x1-x0; side = x0 if i == 0 else x1; sg = 1 if i == 0 else -1; n = int((d-1.7)/.95)
        for k in range(n+1): y = 1.6+.95*k; g.box(P('#c8d4d6'), side+sg*.70, y, .15, 1.4, .03, 1.95, faces='nstew')
        for k in range(n):
            y = 1.6+.95*k; g.box(P('#5f8f98'), side+sg*1.38, y+.52, .15, .03, .62, 1.95, faces='ewns'); g.bevel(P('#f6f6f4', 4), side+sg*.42, y+.47, 0, .56, .38, .40, .05); g.box(P('#f6f6f4', 4), side+sg*.10, y+.47, .40, .16, .40, .38, faces='nsewt')
        m.cbox(side+sg*.72, 1.6+.95*n/2, 0, 1.40, .95*n, 2.1); q = side+sg*(W-.24); g.box(P('#e9ecec', 4), q, d*.55, .78, .46, 2.4, .10); g.box(P('#c8ccd0'), q+sg*.02, d*.55, 0, .30, 2.2, .78, faces='nsew'); m.cbox(q, d*.55, 0, .46, 2.4, .95); [(g.cyl(P('#b8c0c4', 4), q, d*.55-.8+.8*j, .882, .17, .004, 10), g.tube(CHROME, (q+sg*.17, d*.55-.8+.8*j, .88), (q+sg*.05, d*.55-.8+.8*j, 1.05), .014, 5)) for j in range(3)]
        glassy(g, side+sg*(W-.02), d*.55, 1.55, 2.2, .95, pi if sg > 0 else 0); [(g.quad(LED, (x0+W*.7-.3, y+.08, h-.012), (x0+W*.7+.3, y+.08, h-.012), (x0+W*.7+.3, y-.08, h-.012), (x0+W*.7-.3, y-.08, h-.012), (0, 0, -1)), m.light(x0+W*.7, y, h-.1, C('#f6fbff'), 1.3)) for y in (1.2, d*.45, d*.8)]
def lobby(s, bg='#e8e4da', fg='#22252b', stone='#cfc6b4'):
    """entrance to an office tower: glass doors, reception, gates, lifts"""
    g, r, w, d = s.g, s.r, s.w, s.d; m = s.m; st = world(14, srgb(stone)); s.front(bg=bg, fg=fg, open_=True, frame=INOX, head=st, gate=False, lit=True); s.room(world(27, srgb('#d0d0d4')), st, st, '#f4f2ec', lamps='panels', warm='#fff4e0', I=1.1)
    n = max(2, int((w-.5)/2.0)); W = (w-.5)/n
    for i in range(n): (g.doors((.25+W*i, .1), (.25+W*(i+1), .1), 0, 2.5, frame=INOX, open_=0. if i != n//2 else 1.2)); (m.cwall(.25+W*(i+.5), .1, 0, W, .1, 2.6) if i != n//2 else None)
    g.quad(SHOPGLASS, (.25, .1, 2.5), (w-.25, .1, 2.5), (w-.25, .1, 3.0), (.25, .1, 3.0)); g.box(INOX, w/2, .1, 2.48, w-.5, .08, .06)
    with s.wall('b'):
        k = max(2, int((w-1.2)/1.9))
        for i in range(k): x = w/2+(i-(k-1)/2)*1.9; g.box(INOX, x, .03, 0, 1.36, .10, 2.36, faces='nsewt'); [g.quad(plain(2, srgb('#a8adb2')), (x+e+.58, .09, .02), (x+e, .09, .02), (x+e, .09, 2.2), (x+e+.58, .09, 2.2), (0, 1, 0)) for e in (-.595, .015)]; g.quad(glow(C('#ffb050')), (x+.12, .092, 2.25), (x-.12, .092, 2.25), (x-.12, .092, 2.32), (x+.12, .092, 2.32), (0, 1, 0))
    if d > 4: counter(g, r, w*.24, d*.52, 0, 1.9, st, P('#26282c', 4), shop=s.id, led=WARM); [(g.box(INOX, w*.55+.72*i, d*.5, 0, .16, 1.1, .95, faces='nsewt'), g.m.cbox(w*.55+.72*i, d*.5, 0, .16, 1.1, 1.), g.quad(glow(C('#5ad08a')), (w*.55+.72*i-.03, d*.5-.4, .957), (w*.55+.72*i+.03, d*.5-.4, .957), (w*.55+.72*i+.03, d*.5-.3, .957), (w*.55+.72*i-.03, d*.5-.3, .957))) for i in range(4)]
def gym(s):
    g, r, w, d = s.g, s.r, s.w, s.d; s.front(bg='#1f2229', fg='#c6f03a', lit=True, disp=False, head='#2a2d31', door=1.8, pos=.12, gate=False); s.room(world(25, srgb('#8a9098')), '#d9dcdf', '#1f2229', '#2a2d31', lamps='lines', warm='#f2f6ff')
    with s.wall('b'): glassy(g, w/2, .03, 1.5, w-1.0, 2.2, pi/2)
    for i in range(int((w-5)/1.35)):                          # treadmills towards the window
        x = 4.2+1.35*i; g.box(BLK, x, 2.0, .06, .72, 1.7, .12, faces='nsewt'); g.box(P('#4a4d52', 0), x, 2.0, .18, .5, 1.5, .01, faces='t'); [g.beam(DINOX, (x+e*.33, 1.30, .15), (x+e*.33, 1.18, 1.25), .05, .05, False) for e in (-1, 1)]; g.beam(DINOX, (x-.36, 1.18, 1.22), (x+.36, 1.18, 1.22), .06, .05); screen(g, r, (x, 1.22, 1.34), .34, .20, pi/2, .4); g.m.cbox(x, 2.0, 0, .74, 1.7, 1.2)
    for i in range(3): x = w*.3+2.6*i; g.box(BLK, x, d-2.6, 0, .40, 1.5, .45, faces='nsewt'); g.box(P('#c6f03a', 0), x, d-2.6, .45, .30, 1.4, .06, faces='nsewt'); [g.box(DINOX, x+e*.55, d-1.9, 0, .06, .06, 1.25, faces='nsewt') for e in (-1, 1)]; g.tube(INOX, (x-1., d-1.9, 1.16), (x+1., d-1.9, 1.16), .018, 5); [g.tube(BLK, (x+e*.82, d-1.9, 1.16), (x+e*.92, d-1.9, 1.16), .20, 10, True) for e in (-1, 1)]; g.m.cbox(x, d-2.4, 0, 2.0, 1.8, 1.3)
    counter(g, r, 1.6, 3.2, -pi/2, 1.6, P('#26292e'), shop=s.id, led=glow(C('#c6f03a'))); [g.ball(P(c), w-.8, d-1.2-.75*i, .33, .33, 10) for i, c in enumerate(('#2f86d0', '#e23b3b', '#c6f03a'))]; g.m.cbox(w-.8, d-1.9, 0, .7, 2.2, .7)
KINDS = dict(fashion=fashion, shoes=shoes, tech=tech, games=games, books=bookshop, toys=toys, gifts=gifts, sport=sport, travel=travel, home=home, jewel=jewel, optic=optic, cosmetics=cosmetics, pharmacy=pharmacy, market=market, sweets=sweets, flowers=flowers, cafe=cafe, bakery=bakery, icecream=icecream, stall=stall, bank=bank, salon=salon, music=music, pets=pets, tea=tea, agency=agency, closed=closed, display=display, soon=soon, art=art, wc=wc, lobby=lobby, gym=gym)
def unit(m, g, a, b, z, depth, id, he, en, kind, level=1, show=None, **o):
    """whole shop; returns its entry for meta.shops"""
    w = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); n0 = len(m.spots); real = kind not in ('closed', 'display', 'soon', 'art')
    with m.at(a[0], a[1], z, ang):
        s = Unit(m, g, w, depth if real else .3, id, he, en, kind, o); KINDS[kind](s, **o); q = m.tp(sbox(0, 0, w, depth if real else 1.3)); door = m.pt((s.dc, .15, 0))
    if not real: return dict(id=id, he=he, en=en, kind={'closed': 'closed', 'soon': 'closed'}.get(kind, 'window'), level=level)
    keep = next((p for p in m.spots[n0:] if p['kind'] == 'keeper'), None); x0, y0, x1, y1 = q.bounds; c = ring(q)
    e = dict(id=id, he=he, en=en, kind=show or kind, level=level, keeper=[*m.loc(keep['p']), m.yaw(keep['a'])] if keep else None, door=m.loc(door), box=[round(x0-m.ox, 2), round(z, 2), round(-(y1-m.oy), 2), round(x1-m.ox, 2), round(z+HC, 2), round(-(y0-m.oy), 2)], poly=[[round(p[0]-m.ox, 2), round(-(p[1]-m.oy), 2)] for p in c])
    m.shops.append(e); m.rooms.append(dict(id=id, poly=q, z=z, door=door, inner=m_inner(a, b, s.dc))); return e
def m_inner(a, b, u): L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); return [(a[0]+t[0]*u-t[1]*v, a[1]+t[1]*u+t[0]*v) for v in (-1.1, .3, 1.35)]
