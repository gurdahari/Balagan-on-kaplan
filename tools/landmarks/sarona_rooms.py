"""Rooms of the Sarona houses one can enter: cafe, restaurant, wine shop, museum, visitor centre, design shop. Frame: centre of the room, floor y=0, +z = south."""
from furn_sarona import *
from real_shops import ROOMS, look
R = random.Random(11)
SHOPS = {k: (he, en, 'burger' if k == 'cafe' else k, bg, fg) for k, t in ROOMS.items() for he, en, bg, fg, _ in (look(t),)}; MARK = {k: look(t)[4] for k, t in ROOMS.items()}      # who is there: real_shops.py
def shell(M, w, hl, Hc, holes, wall, floor, ftint=(1, 1, 1), ceil='boards', dado=None):
    """inner faces of the walls, floor, ceiling, skirting. holes[(side)] = [(polygon, is door)] in wall frames"""
    t = .30
    for d in 'SENW':
        wx, wz, yaw, L = w.wall(d)
        with M.push(wx, 0, wz, yaw):
            H = holes.get(d, []); p = sbox(-L+t, 0, L-t, Hc); q = p.difference(unary_union([h.buffer(.002, join_style=2) for h, _ in H])) if H else p
            if dado: M.wallpoly('world', q.intersection(sbox(-L, 0, L, 1.05)), dado, VN, -t, True); M.wallpoly('world', q.intersection(sbox(-L, 1.05, L, Hc)), wall, PL, -t, True); base = [q.intersection(sbox(-L, 1.03, L, 1.09))]
            else: M.wallpoly('world', q, wall, PL, -t, True); base = []
            for b, z, c, y0, y1 in [(q.intersection(sbox(-L, .0, L, .11)), .022, PWOOD, 0, .11)]+[(b, .03, PWOOD, 1.03, 1.10) for b in base]:
                for u0, u1 in [(g.bounds[0], g.bounds[2]) for g in polys(b, 1e-3)]: M.box('plain', u0, y0, -t-z, u1, y1, -t, c, 0, 'xXYz')
    r = sbox(w.x0+t, w.z0+t, w.x1-t, w.z1-t); M.flat('world', sbox(w.x0+.02, w.z0+.02, w.x1-.02, w.z1-.02), 0, ftint, floor)
    M.flat('world', r, Hc, lin('#f4ecd9') if ceil != 'boards' else WOOD, PL if ceil != 'boards' else DK, up=False)
def beams(M, x0, x1, z0, z1, H, n, s=.16, h=.20, col=WOOD2, ax='x'):
    for i in range(n):
        if ax == 'x': z = z0+(z1-z0)*(i+.5)/n; M.box('world', x0, H-h, z-s/2, x1, H, z+s/2, col, VN, 'yzZ')
        else: x = x0+(x1-x0)*(i+.5)/n; M.box('world', x-s/2, H-h, z0, x+s/2, H, z1, col, VN, 'yxX')
def meta(M, k, x, y, z, yaw, box_, door_):
    he, en, kind, bg, fg = SHOPS[k]; p = M.pt((x, y, z)); a = (yaw+M.yaw+math.pi) % math.tau-math.pi; q = [M.pt((u, v, w)) for u in box_[0::3] for v in box_[1::3] for w in box_[2::3]]; q = np.array(q); M.meta.setdefault('shops', []).append(dict(id=k, he=he, en=en, kind=kind, level=0, keeper=[round(p[0], 2), round(p[1], 2), round(p[2], 2), round(a, 3)], door=[round(v, 2) for v in M.pt(door_)], box=[round(float(v), 2) for v in (*q.min(0), *q.max(0))]))
def sign(M, k, x, y, z, w, h, yaw=0., bg=None, fg=None):
    p = M.pt((x, y, z)); a = (yaw+M.yaw+math.pi) % math.tau-math.pi; M.meta.setdefault('signs', []).append(dict(shop=k, x=round(p[0], 3), y=round(p[1], 3), z=round(p[2], 3), yaw=round(a, 4), w=w, h=h, bg=bg or SHOPS[k][3], fg=fg or SHOPS[k][4], **MARK[k]))
def screen(M, x, y, w, h, z, k, n=2):
    """lit menu: pictures of burgers, fries and drinks with their prices, no words"""
    q = lambda c, u0, v0, u1, v1, d=.004: M.quad('glow', (x+u0*w, y+v0*h, z+d), (x+u1*w, y+v0*h, z+d), (x+u1*w, y+v1*h, z+d), (x+u0*w, y+v1*h, z+d), lin(c), 0); q(('#8f1018', '#f4ead8', '#e8b01c', '#f4ead8', '#8f1018')[k % 5], -.5, -.5, .5, .5, 0)
    for i in range(n):
        for j in range(2):
            u = (i-(n-1)/2)/n; v = .24-.46*j; e = .30/n; q('#c98a3c', u-e, v+.05, u+e, v+.13); q('#4f8a35', u-e*1.08, v+.02, u+e*1.08, v+.05); q('#5a3018', u-e, v-.03, u+e, v+.02); q('#e0a052', u-e, v-.08, u+e, v-.03); q('#2b2b2d' if k % 5 in (1, 2, 3) else '#ffffff', u-e*.5, v-.16, u+e*.5, v-.12)
def cafe(M, a, b, H):
    beams(M, -a, a, -b, b, H, 6, ax='z'); r = R
    with M.push(-a+2.0, 0, .3, math.pi/2):                                           # counter: staff at -z (west), guests at +z
        counter(M, -2.6, 2.6, -.36, .36, 1.04, 'tile', MARBLE, (1, 1, 1)); cakes(M, -2.3, -.3, 1.045, .05, r); g = lin('#dfeef0')
        M.quad('glass', (-2.45, 1.04, .30), (-.15, 1.04, .30), (-.15, 1.40, .22), (-2.45, 1.40, .22), g); M.quad('glass', (-2.45, 1.40, .22), (-.15, 1.40, .22), (-.15, 1.41, -.2), (-2.45, 1.41, -.2), g); [M.box('plain', X-.012, 1.04, -.2, X+.012, 1.41, .30, BRASS, 2, 'xXZY') for X in (-2.45, -.15)]
        espresso(M, .75, 1.04, 0.); register(M, 1.75, 1.04, .02); [M.lathe('plain', 2.25, 1.04, z, [(.06, 0), (.07, .16), (.05, .19)], 8, lin(c), 4) for z, c in ((-.15, '#d8b070'), (.05, '#8a5a3a'), (.24, '#e6dcc4'))]
        M.spot('keeper', .9, 0, -.95, 0, shop='cafe'); M.spot('customer', 1.5, 0, 1.0, math.pi, shop='cafe'); M.spot('customer', -.8, 0, 1.05, math.pi, shop='cafe'); [lamp(M, x, .15, H-.2, 1.0, 'dome', lin('#b5121b')) for x in (-1.8, 0, 1.8)]; meta(M, 'cafe', .9, 0, -.95, 0, (-a, 0, -a, a, 3, a), (1.5, 0, 6))
    with M.push(-a+.02, 0, .3, math.pi/2):
        M.box('plain', -2.7, 1.62, 0, 2.7, 2.74, .10, lin('#26262a'), 1, 'xXyYZ'); [screen(M, -2.12+1.06*k, 2.18, .98, .92, .115, k) for k in range(5)]; M.box('world', -2.6, 0, 0, 2.6, .90, .50, WOOD, VN, 'xXZ'); M.box('plain', -2.6, .90, 0, 2.6, .94, .52, MARBLE, 4, 'xXYZ'); M.solid(-2.6, 0, 0, 2.6, .94, .5); [M.lathe('plain', -2.2+.17*k, .94, .22, [(.03, 0), (.04, .08)], 6, LWHITE, 1) for k in range(12)]
    n = 0
    for x, z in ((-.9, 2.35), (1.6, 2.35), (4.1, 2.35), (4.35, -2.45), (-1.0, -2.3), (1.6, 0.2)):
        table(M, x, z, 0, 'round' if n % 2 else 'wood', w=.72, d=.72, seed=n); n += 1
        for s in (-1, 1): chair(M, x+s*.62, z, -s*math.pi/2, 'bistro' if n % 2 else 'wood', [lin('#e0a81e'), PWOOD][n % 2])
        lamp(M, x, z, H, 1.25, 'bulb')
    for x in (.35, 2.85):                                                              # terminals: one orders by oneself
        with M.push(x, 0, b-.02, math.pi): M.box('plain', -.29, 0, 0, .29, 1.72, .14, lin('#2b2b2d'), 3, 'xXYZ'); screen(M, 0, 1.22, .50, .84, .145, 7, 1); M.solid(-.3, 0, 0, .3, 1.75, .2)
    pot(M, a-.45, -b+.45, s=1.25, kind='spiky'); pot(M, a-.45, b-.45, s=1.3, kind='ball'); return [(1.4, -b+.9), (.4, -.9), (-1.9, -1.2), (3.4, -.6), (3.0, 1.2), (.4, 1.3)]
def restaurant(M, a, b, H):
    beams(M, -a, a, -b, b, H, 5, .18, .22, ax='z'); r = R; cloth = lin('#f7f1e4')
    with M.push(-a+1.7, 0, .6, math.pi/2):                                            # bar on the west side
        counter(M, -2.5, 2.2, -.30, .30, 1.08, 'wood', lin('#4a3226'), WOOD2); [stool(M, -2.0+.72*k, .72, math.pi, col=lin('#6a2f28'), h=.76) for k in range(6)]; register(M, 1.8, 1.08, -.05); [M.lathe('plain', -1.9+.16*k, 1.08, -.1, [(.03, 0), (.005, .02), (.006, .09), (.038, .13), (.032, .20)], 6, lin('#dfe8ea'), 3) for k in range(8)]
        M.lathe('plain', .7, 1.08, 0, [(.07, 0), (.06, .04), (.035, .06), (.035, .32), (.05, .34)], 8, BRASS, 2); M.tube('plain', (.7, 1.38, 0), (.7, 1.36, .16), .016, BRASS, 2, 5); M.spot('keeper', 0, 0, -.85, 0, shop='restaurant'); M.spot('customer', 1.9, 0, .8, math.pi, shop='restaurant'); [lamp(M, x, .1, H-.22, .95, 'globe') for x in (-1.6, 0, 1.6)]; meta(M, 'restaurant', 0, 0, -.85, 0, (-b, 0, -a, b, 3, a), (4, 0, 5))
    with M.push(-a+.02, 0, .6, math.pi/2): shelf(M, -2.5, 2.2, .95, 2.75, 0, .28, 4, WOOD2, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, r, ('bottle',))); M.box('world', -2.5, 0, 0, 2.2, .93, .42, WOOD2, VN, 'xXYZ'); M.solid(-2.5, 0, 0, 2.2, 1, .42)
    with M.push(1.4, 0, b-.02, math.pi):                                             # open kitchen in the south wall
        M.box('world', -2.6, .0, .0, 2.6, 2.75, .06, (1, 1, 1), 29, 'xXYZ'); M.box('world', -2.6, 0, .06, 2.6, .90, .70, (1.1, 1.1, 1.1), 26, 'xXYZ'); [M.lathe('plain', -1.7+.5*(k % 2), .90, .22+.28*(k//2), [(.12, 0), (.13, .02)], 8, BLACK, 0) for k in range(4)]; M.lathe('plain', -1.7, .92, .22, [(.12, 0), (.13, .16), (.135, .165)], 10, STEEL, 2); M.lathe('plain', -1.2, .92, .50, [(.10, 0), (.15, .06)], 10, BLACK, 1)
        q = [(-2.3, 2.05, .75), (-.7, 2.05, .75), (-.95, 2.55, .45), (-2.05, 2.55, .45)]; M.poly3('world', q, (1, 1, 1), 26); M.box('world', -2.3, 1.98, .06, -.7, 2.05, .75, (1, 1, 1), 26); M.poly3('world', [(-.7, 2.05, .75), (-.7, 2.05, .06), (-.95, 2.55, .06), (-.95, 2.55, .45)], (1, 1, 1), 26); M.poly3('world', [(-2.3, 2.05, .06), (-2.3, 2.05, .75), (-2.05, 2.55, .45), (-2.05, 2.55, .06)], (1, 1, 1), 26); M.box('world', -2.05, 2.55, .06, -.95, H, .45, (1, 1, 1), 26, 'xXZ')
        shelf(M, .2, 2.5, 1.45, 2.2, .06, .26, 2, WOOD, False, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, r, ('ceramic', 'jar'))); M.solid(-2.6, 0, 0, 2.6, .95, .7); counter(M, -2.6, 2.6, 1.75, 2.15, 1.05, 'painted', WOOD2, (1, 1, 1)); [M.lathe('plain', -1.9+.9*k, 1.055, 1.95, [(.10, 0), (.14, .02)], 9, LWHITE, 1) for k in range(5)]; M.spot('keeper', -.8, 0, 1.2, 0, shop='restaurant', role='cook'); [lamp(M, x, 1.95, H-.22, .85, 'dome', COPPER) for x in (-1.7, 0, 1.7)]
    n = 3
    for x, z, w_ in ((-1.7, -2.7, .8), (2.3, -2.9, .8), (4.3, -2.6, .8), (-1.6, -.4, .8), (.7, -.7, .8), (3.6, -.3, 1.3)):
        n += 1; table(M, x, z, 0, 'wood', w=w_, d=.8, top=WOOD, set_=False); M.box('world', x-w_/2-.01, .746, z-.41, x+w_/2+.01, .752, z+.41, cloth, 23, 'xXYzZ'); [M.quad('world', *q, sh(cloth, .95), 23) for q in ([(x-w_/2-.012, .55, z+.412), (x+w_/2+.012, .55, z+.412), (x+w_/2+.012, .752, z+.412), (x-w_/2-.012, .752, z+.412)], [(x+w_/2+.012, .55, z-.412), (x-w_/2-.012, .55, z-.412), (x-w_/2-.012, .752, z-.412), (x+w_/2+.012, .752, z-.412)])]
        with M.push(x, 0, z): tabletop(M, .753, w_, .8, n)
        for u in ((0,) if w_ < 1 else (-.32, .32)): chair(M, x+u, z-.68, 0, 'wood'); chair(M, x+u, z+.68, math.pi, 'wood')
        lamp(M, x, z, H, 1.15, 'globe')
    M.box('world', -.75, 0, -b+1.05, -.25, 1.10, -b+1.45, WOOD2, VN, 'xXYzZ') if False else None; pot(M, a-.42, -b+.42, s=1.2, kind='ball'); return [(0, -b+.8), (-.5, -1.7), (-2.3, 1.1), (2.0, .6), (-.4, .5), (3.2, -1.6)]
def wine(M, a, b, H):
    r = R; beams(M, -a, a, -b, b, H, 7, .20, .26)
    for z in (-3.6, 0, 3.6):
        for x in (-2.55, 2.55): M.box('world', x-.09, 0, z-.09, x+.09, H-.26, z+.09, WOOD2, VN, 'xXzZ'); M.solid(x-.09, 0, z-.09, x+.09, H, z+.09); [M.tube('world', (x, H-.95, z), (x+s*.6, H-.26, z), .05, WOOD2, VN, 4) for s in (-1, 1)]
    for sx in (-1, 1):                                                                  # wine racks along both long walls
        with M.push(sx*(a-.02), 0, 0, -sx*math.pi/2):
            for k in range(7):
                x0 = -b+1.0+k*2.55; x1 = x0+2.35
                if x1 > b-.5: continue
                shelf(M, x0, x1, .10, 2.55, 0, .34, 6, WOOD, True, None); M.solid(x0, 0, 0, x1, 2.55, .34)
                for j in range(6):
                    y = .10+2.45*j/6+.045; n = int((x1-x0-.2)/.13)
                    if j in (0, 1, 2):
                        for i in range(n):                                                 # lying bottles: only the necks show
                            X = x0+.12+i*.13
                            if abs((X-x0) % 1.175) < .05: continue
                            c = [lin('#7d1f2a'), lin('#c0a050'), BLACK, lin('#3d5a44')][(k+j+i//7) % 4]; ring = [(X+.043*math.sin(t), y+.045+.043*math.cos(t), .30) for t in (0, 5.03, 3.77, 2.51, 1.26)]; M.poly3('plain', ring, lin('#25352b'), 4); q = [(X+.019*math.sin(t), y+.045+.019*math.cos(t), .36) for t in (.785, 5.5, 3.93, 2.36)]; M.poly3('plain', q, c, 0); [M.quad('plain', (q[a_][0], q[a_][1], .30), (q[b_][0], q[b_][1], .30), q[b_], q[a_], sh(c, k_), 0) for a_, b_, k_ in ((1, 0, 1.15), (0, 3, .8), (2, 1, .8))]
                    else: goods(M, x0+.08, x1-.08, y-.01, .17, .36, r, ('bottle',)) if j < 5 or k % 2 else goods(M, x0+.08, x1-.08, y-.01, .17, .36, r, ('jar', 'basket'))
    def barrel(x, z, y=0, lying=False, s=1.):
        pr = [(.24, 0), (.30, .22), (.325, .42), (.30, .62), (.24, .84)]
        if not lying: M.lathe('world', x, y, z, [(a_*s, h*s) for a_, h in pr], 12, WOOD, VN); [M.lathe('plain', x, y+h*s, z, [(q*s+.006, 0), (q*s+.006, .035)], 12, IRON, 1, cap=False) for h, q in ((.06, .262), (.24, .305), (.56, .312), (.74, .268))]
    for x, z in ((-1.35, -4.8), (1.35, -4.8)): barrel(x, z); M.box('world', x-.42, .84, z-.42, x+.42, .88, z+.42, WOOD, VN); [bottle(M, x-.22+.15*k, .88, z, k) for k in range(4)]; M.solid(x-.35, 0, z-.35, x+.35, .9, z+.35)
    for z in (-1.8, 1.7): table(M, 0, z, 0, 'wood', w=1.1, d=2.2, set_=False); [bottle(M, -.35+.35*(k % 3), .745, z-.8+.42*(k//3), k*7 % 6) for k in range(13)]; M.box('world', .2, .745, z+.65, .5, .85, z+.95, (1, 1, 1), 31, 'xXYzZ')
    with M.push(0, 0, b-1.7, math.pi):
        counter(M, -2.2, 2.2, -.32, .32, 1.06, 'stone', lin('#4a3226'), (1, 1, 1)); register(M, 1.6, 1.06, 0); [M.lathe('plain', -1.5+.24*k, 1.06, .08, [(.034, 0), (.005, .012), (.006, .09), (.042, .14), (.030, .21)], 7, lin('#dfe8ea'), 3) for k in range(6)]; [bottle(M, .2+.15*k, 1.06, .1, k) for k in range(4)]; M.spot('keeper', .3, 0, -.85, 0, shop='wine'); [M.spot('customer', x, 0, .85, math.pi, shop='wine') for x in (-1.1, .7)]; [lamp(M, x, .1, H-.26, 1.0, 'dome', COPPER) for x in (-1.4, 0, 1.4)]; meta(M, 'wine', .3, 0, -.85, 0, (-a, 0, -2, a, 3.4, 13), (0, 0, 13.4))
    with M.push(0, 0, b-.02, math.pi): [M.lathe('world', 0, 0, 0, [(0, 0)], 3, WOOD, VN) if False else None]; [barrel(-3.2+1.28*k, .55, 0) for k in range(6)]; [M.solid(-3.5, 0, .2, 3.5, .84, .9)]; shelf(M, -3.4, 3.4, 1.35, 2.6, 0, .28, 3, WOOD2, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, r, ('bottle', 'bottle', 'bottle', 'ceramic')))
    [lamp(M, 0, z, H, 1.0, 'dome', BLACK) for z in (-4.8, -1.8, 1.7)]; return [(0, -b+1.), (1.6, -2.9), (1.55, 0), (1.5, 3.3), (0, b-3.3), (-1.55, 0), (-1.5, -2.9)]
def museum(M, a, b, H):
    r = random.Random(5); z0 = -1.1                                                     # cross wall with a wide opening
    for x0, x1 in ((-a, -.8), (.8, a)): M.box('world', x0, 0, z0-.07, x1, H, z0+.07, lin('#efe3cb'), PL, 'xXzZ'); M.solid(x0, 0, z0-.07, x1, H, z0+.07)
    M.box('world', -.8, 2.35, z0-.07, .8, H, z0+.07, lin('#efe3cb'), PL, 'yzZ'); [M.box('world', s*.8-.05, 0, z0-.10, s*.8+.05, 2.4, z0+.10, WOOD2, VN, 'xXzZ') for s in (-1, 1)]; M.box('world', -.9, 2.35, z0-.10, .9, 2.45, z0+.10, WOOD2, VN)
    with M.push(-a+1.45, 0, -b+2.2, math.pi/2):
        counter(M, -1.2, 1.2, -.3, .3, 1.02, 'wood', WOOD2, WOOD); register(M, .8, 1.02, 0); [M.box('plain', -.9+.32*k, 1.022, -.05, -.64+.32*k, 1.04+.02*k, .16, [CREAM, BLUEG, ROSE][k], 0) for k in range(3)]; M.spot('keeper', 0, 0, -.75, 0, shop='museum'); M.spot('customer', .1, 0, .85, math.pi, shop='museum'); meta(M, 'museum', 0, 0, -.75, 0, (-1.5, 0, -1, 9, 3, 8), (2, 0, 3)); lamp(M, 0, .1, H, .9, 'globe')
    with M.push(a-.02, 0, -b+2.3, -math.pi/2): shelf(M, -1.5, 1.3, .5, 2.3, 0, .30, 4, WOOD, True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, r, ('book', 'book', 'ceramic', 'box'))); M.solid(-1.5, 0, 0, 1.3, 2.3, .3)
    # photographs hang on the picture rail of the inner room
    def row(x0, x1, y, hs, k): 
        x = x0+.25
        while x < x1-.45: w = r.choice((.42, .56, .74, .5)); h = r.choice((.5, .42, .6)) if w < .7 else .5; picture(M, x+w/2, y+r.uniform(-.06, .06), w, h, .02, 'sepia', r); x += w+.24
    with M.push(-a, 0, (b+z0)/2, math.pi/2): row(-2.9, -1.15, 1.75, 0, 0); row(1.15, 2.9, 1.75, 0, 0); picture(M, 0, .62, .01, .01) if False else None
    with M.push(a, 0, (b+z0)/2, -math.pi/2): row(-2.9, -1.15, 1.75, 0, 0); row(1.15, 2.9, 1.75, 0, 0)
    with M.push(0, 0, z0+.07, 0): row(-a+.1, -1.0, 1.75, 0, 0); row(1.0, a-.1, 1.75, 0, 0)
    with M.push(-1.6, 0, b, math.pi): row(-.3, 2.2, 1.8, 0, 0)
    with M.push(0, 0, z0-.07, math.pi): picture(M, 2.6, 1.7, 1.3, 1.1, .02, 'panel', r); picture(M, -2.6, 1.7, 1.3, 1.1, .02, 'panel', r)
    for x, z in ((-2.0, 2.3), (2.0, 2.3)):                                                  # glass cases with tools of the farmers
        M.box('world', x-.62, 0, z-.35, x+.62, .82, z+.35, WOOD2, VN, 'xXYzZ'); M.box('glass', x-.60, .82, z-.33, x+.60, 1.22, z+.33, lin('#e4f0f0'), 0, 'xXYzZ'); [M.box('plain', x+sx*.60-.012, .82, z+sz*.33-.012, x+sx*.60+.012, 1.23, z+sz*.33+.012, BRASS, 2, 'xXzZ') for sx in (-1, 1) for sz in (-1, 1)]; M.lathe('plain', x-.32, .83, z, [(.09, 0), (.11, .10), (.05, .20), (.06, .24)], 9, COPPER, 1); M.tube('plain', (x-.08, .86, z-.12), (x+.42, .86, z+.10), .016, PWOOD, 0, 5); M.box('plain', x+.36, .84, z+.02, x+.50, .88, z+.20, IRON, 1); M.box('plain', x-.02, .83, z+.08, x+.20, .85, z+.24, lin('#c9ad7c'), 0); M.solid(x-.62, 0, z-.35, x+.62, 1.22, z+.35)
    bench(M, 0, 2.3, 0, 1.5, back=False); [lamp(M, x, z, H, .75, 'globe') for x, z in ((0, .8), (0, 3.7), (0, -3.4))]; rug(M, -.9, .5, .9, 4.2, lin('#e8c8b8')); [M.spot('view', x, 0, z, y_) for x, z, y_ in ((-2.9, .8, -1.57), (2.9, .8, 1.57), (-.9, 3.7, 0))]; return [(0, -b+.8), (0, -2.6), (0, z0), (0, .3), (1.05, 3.4), (1.6, b-.8), (-1.0, 3.2)]
def visitors(M, a, b, H, houses, org):
    r = random.Random(8); beams(M, -a, a, -b, b, H, 9, .22, .30); [M.box('world', -a, H-.62, z-.11, a, H-.30, z+.11, WOOD2, VN, 'yzZ') for z in (-6.5, -2.2, 2.2, 6.5)]; [M.tube('world', (sx*a, H-1.5, z), (sx*(a-1.3), H-.6, z), .08, WOOD2, VN, 4) for z in (-6.5, -2.2, 2.2, 6.5) for sx in (-1, 1)]
    # model of the colony on a big table, made of the same footprints and roofs
    k = 1/62.; tx, tz = 2.05, 2.75; M.box('world', -tx, 0, -tz, tx, .78, tz, WOOD2, VN, 'xXzZ'); M.box('world', -tx-.06, .78, -tz-.06, tx+.06, .84, tz+.06, WOOD, VN); M.flat('plain', sbox(-tx+.03, -tz+.03, tx-.03, tz-.03), .845, lin('#8fa36a'), 0); 
    for cx, cz, ang, W in houses:
        X, Z = (cz-org[1])*k, -(cx-org[0])*k                                                       # turned by 90 degrees so that the long side fits
        if abs(X) > tx-.15 or abs(Z) > tz-.15: continue
        with M.push(X, .845, Z, ang+math.pi/2):
            for w in W[:2]:
                x0, x1, z0, z1, h = w.x0*k, w.x1*k, w.z0*k, w.z1*k, w.h*k; M.box('plain', x0, 0, z0, x1, h, z1, CREAM, 0, 'xXzZ' if w.roof != 'flat' else 'xXYzZ')
                if w.roof in ('gable', 'hip'):
                    zr = w.ax == 'z'; aa, bb = ((z1-z0)/2, (x1-x0)/2) if zr else ((x1-x0)/2, (z1-z0)/2); e = .006; rise = bb*w.p; hip = bb*.9 if w.roof == 'hip' or w.L == 'hip' else 0
                    with M.push((x0+x1)/2, h, (z0+z1)/2, math.pi/2 if zr else 0): [M.quad('plain', *[(s*u, v, s*t) for u, v, t in ((-aa-e, 0, bb+e), (aa+e, 0, bb+e), (aa+e-hip, rise, 0), (-aa-e+hip, rise, 0))], TILE, 0) or M.poly3('plain', [(s*(aa+(e if hip else 0)), 0, s*(bb+e)), (s*(aa+(e if hip else 0)), 0, -s*(bb+e)), (s*(aa+e-hip), rise, 0)], TILE if hip else CREAM, 0) for s in (1, -1)]
    [M.lathe('plain', x, .845, z, [(.0, 0), (.03, .03), (.035, .06), (.0, .10)], 5, sh(LEAF, r.uniform(.7, 1.2)), 0) for x, z in ((r.uniform(-1.9, 1.9), r.uniform(-2.6, 2.6)) for _ in range(46))]; [M.flat('plain', sbox(*q), .849, lin('#d9cfb8'), 0) for q in ((-tx+.04, -.05, tx-.04, .03), (-.4, -tz+.04, -.33, tz-.04), (.55, -tz+.04, .61, tz-.04), (1.45, -tz+.04, 1.95, tz-.04))]
    g = lin('#e4f0f0'); M.box('glass', -tx, .845, -tz, tx, 1.18, tz, g, 0, 'xXzZ'); [M.box('plain', sx*tx-.012, .84, sz*tz-.012, sx*tx+.012, 1.19, sz*tz+.012, BRASS, 2, 'xXYzZ') for sx in (-1, 1) for sz in (-1, 1)]; M.solid(-tx-.06, 0, -tz-.06, tx+.06, 1.18, tz+.06)
    with M.push(a-1.5, 0, -b+3.0, -math.pi/2):
        counter(M, -1.6, 1.6, -.34, .34, 1.02, 'wood', MARBLE, WOOD); register(M, -.9, 1.02, 0); register(M, .7, 1.02, 0); M.spot('keeper', -.6, 0, -.85, 0, shop='visitors'); M.spot('keeper', .8, 0, -.85, 0, shop='visitors'); [M.spot('customer', x, 0, .95, math.pi, shop='visitors') for x in (-.5, .8)]; [M.box('plain', -.25+.13*j, 1.022, .02, -.15+.13*j, 1.24, .06, c, 0) for j, c in enumerate((GREEN2, lin('#c98a4a'), BLUEG, ROSE))]; meta(M, 'visitors', -.6, 0, -.85, 0, (-3.5, 0, -1.6, 16, 5, 8.6), (3, 0, 3.4))
    with M.push(-a+.02, 0, 0, math.pi/2): [picture(M, u, 1.65, 1.0, 1.35, .03, 'panel', r) for u in (-6.06, -2.02, 2.02, 6.06)]
    with M.push(a-.02, 0, 0, -math.pi/2): [picture(M, u, 1.65, 1.0, 1.35, .03, 'panel', r) for u in (-6.06, -2.02, 2.02)]
    [bench(M, x, z, y, 1.9, back=False) for x, z, y in ((-2.2, 5.0, 0), (2.2, 5.0, 0), (-2.2, 6.3, 0), (2.2, 6.3, 0), (0, -4.3, 0))]
    with M.push(0, 0, b-.02, math.pi): M.box('world', -4.6, 2.1, 0, -2.5, 3.7, .05, WOOD2, VN, 'xXyYZ'); [picture(M, s*3.4, 2.4, 1.6, 1.1, .02, 'sepia', r) for s in (-1, 1)]
    with M.push(0, 0, -b+.02, 0): [picture(M, s*3.35, 1.75, .01, .01) if False else None for s in (-1, 1)]
    [lamp(M, x, z, H-.3, min(1.5, H-2.5), 'globe') for x in (-2.6, 2.6) for z in (-6.4, -2.1, 2.1, 6.4)]; [pot(M, sx*(a-.5), sz*(b-.5), s=1.3, kind='ball') for sx in (-1, 1) for sz in (-1, 1)]; [M.spot('view', x, 0, z, y) for x, z, y in ((-2.75, 0, 1.57), (0, 3.4, 3.14), (2.75, 1, -1.57))]; return [(0, -b+.9), (-.4, -b+3.0), (-3.2, -3.4), (-3.2, 0), (-3.2, 3.6), (0, 3.7), (0, 7.4), (0, b-.9), (3.2, 3.6), (3.2, 0), (3.2, -3.4)]
def design(M, a, b, H):
    r = random.Random(21); beams(M, -a, a, -b, b, H, 5, .16, .20)
    with M.push(-a+1.4, 0, -b+2.3, math.pi/2): counter(M, -1.4, 1.4, -.3, .3, 1.0, 'plaster', lin('#d9d4c8'), lin('#e9e2d2')); register(M, .9, 1.0, 0); M.lathe('plain', -.9, 1.0, 0, [(.07, 0), (.10, .10), (.05, .26), (.06, .30)], 9, lin('#8fa8a8'), 1); M.spot('keeper', .2, 0, -.8, 0, shop='design'); M.spot('customer', .4, 0, .9, math.pi, shop='design'); meta(M, 'design', .2, 0, -.8, 0, (-2, 0, -1.4, 7.6, 3, 9), (-3, 0, 9)); [lamp(M, x, .1, H-.2, 1., 'basket') for x in (-.7, .7)]
    with M.push(-a+.02, 0, 1.6, math.pi/2): shelf(M, -2.6, 1.2, .35, 2.5, 0, .32, 5, (1.25, 1.2, 1.1), True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, r, ('ceramic', 'ceramic', 'book', 'jar'))); M.solid(-2.6, 0, 0, 1.2, 2.5, .32)
    with M.push(1.2, 0, -b+.02, 0): shelf(M, -1.6, 3.4, .35, 2.5, 0, .30, 5, (1.25, 1.2, 1.1), True, lambda x0, x1, y, z, h: goods(M, x0, x1, y, z, h, r, ('ceramic', 'box', 'ceramic', 'basket'))); M.solid(-1.6, 0, 0, 3.4, 2.5, .3)
    for x, z, w_, d_ in ((0, 0, 2.0, 1.0), (2.6, 2.4, 1.5, .8), (-2.0, 2.9, 1.3, .8)):
        table(M, x, z, 0, 'wood', w=w_, d=d_, top=(1.25, 1.2, 1.1), set_=False); goods(M, x-w_/2+.05, x+w_/2-.05, .745, z-.18, .5, r, ('ceramic', 'box', 'book'), half=False); goods(M, x-w_/2+.05, x+w_/2-.05, .745, z+.2, .4, r, ('ceramic', 'jar', 'basket'), half=False); lamp(M, x, z, H, 1.05, 'basket')
    for k, (x, z, y_) in enumerate(((3.9, -1.0, -2.2), (4.1, .4, -1.8))): chair(M, x, z, y_, 'arm', [lin('#b8745a'), lin('#5f7f7a')][k])
    M.lathe('plain', 4.3, 0, -.35, [(.20, 0), (.19, .02), (.02, .03), (.018, 1.45)], 8, BRASS, 2, cap=False); M.lathe('glow', 4.3, 1.45, -.35, [(.16, 0), (.11, .22)], 10, lin('#ffe6c0'), 0, cap=False)
    with M.push(a-.0, 0, -2.4, -math.pi/2): picture(M, 0, 1.7, .8, 1.1, .03, 'art', r, BLACK); picture(M, 1.15, 1.7, .6, .8, .03, 'art', r, BLACK)
    with M.push(-3.2, 0, b, math.pi): picture(M, 0, 1.75, .9, 1.2, .03, 'art', r, BLACK)
    pot(M, a-.5, b-.5, s=1.4, kind='spiky'); rug(M, 2.9, -1.6, 4.9, .9, lin('#c8c0e0')); return [(a-.9, 1.0), (1.6, 1.1), (-1.6, 1.4), (-1.9, -1.2), (.2, 2.0), (0, b-.8), (1.8, -2.0)]
