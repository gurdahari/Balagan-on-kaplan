"""What stands in the public part of the mall: information desk and sculpture, seating islands with plants, kiosks, play corner, food court, cinema foyer, sign posts, cash machines; security at the entrances."""
from azrieli_mall import *
WHITEM = P('#f2f1ec', 1); MAHOG = world(30, srgb('#c08a68')); BELT = P('#b3261e', 0)
def island(m, x, y, ang, l, L=2.6, tree='ficus', benches=2, r=None):
    """planter with a small tree and benches on both long sides, length along ang"""
    g = gat(m, x, y, l); r = r or rng(f'isl{x:.0f}{y:.0f}{l}')
    with m.at(x, y, Z[l], ang):
        planter(g, r, 0, 0, 0, L, .80, .52, P('#dcd6ca'), .42, 14); plant(g, r, 0, 0, .10, 2.7, '#dcd6ca', .30, tree, 22, False)
        for s in ((-1, 1) if benches == 2 else (1,)): bench(g, 0, s*.72, s*pi/2, L*.92)
        bin_(g, L/2+.45, 0)
def infodesk(m):
    """round information desk in the middle of the rotunda"""
    g = grp(m, 'r', 1); r = rng('info')
    with m.at(cx, cy, 0, 0):
        n = 20; gap = (16, 17)                                # two open segments: the way in
        for i in range(n):
            if i in gap: continue
            a, b = 2*pi*i/n, 2*pi*(i+1)/n; Q = lambda R, t, z: (R*cos(t), R*sin(t), z); wood = MAHOG if i % 5 else WHITEM
            g.quad(wood, Q(1.95, a, .10), Q(1.95, b, .10), Q(1.95, b, .98), Q(1.95, a, .98)); g.quad(BLK, Q(1.88, a, 0), Q(1.88, b, 0), Q(1.88, b, .10), Q(1.88, a, .10)); g.quad(WHITEM, Q(1.35, b, .0), Q(1.35, a, .0), Q(1.35, a, .98), Q(1.35, b, .98)); g.quad(P('#f7f5f0', 4), Q(1.30, a, 1.03), Q(2.02, a, 1.03), Q(2.02, b, 1.03), Q(1.30, b, 1.03)); g.quad(P('#f7f5f0', 4), Q(2.02, a, .98), Q(2.02, b, .98), Q(2.02, b, 1.03), Q(2.02, a, 1.03)); g.quad(LED, Q(1.962, a, .90), Q(1.962, b, .90), Q(1.962, b, .93), Q(1.962, a, .93))
        m.cprism(circle(0, 0, 2.0, 16).difference(circle(0, 0, 1.33, 16)).difference(Polygon([(0, 0)]+[(3*cos(2*pi*k/n), 3*sin(2*pi*k/n)) for k in (16, 17, 18)])), 0, 1.03)
        for a in (.5, 2.2, 3.9): X, Y = 1.62*cos(a), 1.62*sin(a); g.box(BLK, X, Y, 1.03, .05, .05, .14, a); screen(g, r, (X-.03*cos(a), Y-.03*sin(a), 1.32), .40, .26, a+pi, .12); m.spot('keeper', .95*cos(a), .95*sin(a), 0, a, shop='info'); m.spot('customer', 2.6*cos(a), 2.6*sin(a), 0, a+pi, shop='info')
        g.cyl(BLK, 0, 0, 0, .10, 2.9, 10, top=False); g.lathe(WHITEM, 0, 0, [(1.05, 0), (1.05, .62)], 24, 2.75); g.cyl(WHITEM, 0, 0, 3.37, 1.05, .02, 24); g.poly(WHITEM, [(1.05*cos(-2*pi*j/24), 1.05*sin(-2*pi*j/24), 2.75) for j in range(24)], (0, 0, -1)); g.lathe(LED, 0, 0, [(1.07, 0), (1.07, .03)], 24, 2.70); m.light(0, 0, 2.6, C_WARM, 1.2)
        for k in range(4): m.sign('info', 1.10*cos(k*pi/2), 1.10*sin(k*pi/2), 3.06, k*pi/2, 1.3, .46, (242, 241, 236), (34, 64, 93), text_he='מודיעין', text_en='Information')
        m.cprism(circle(0, 0, .14, 8), 0, 2.7)
def flock(m):
    """hanging sculpture in the atrium: a swarm of folded paper birds that climbs in a spiral (original design)"""
    g = grp(m, 'r', 2); r = rng('birds'); n = 52
    for i in range(n):
        t = i/(n-1); a = t*2*pi*2.6; R = 2.0+2.4*sin(pi*t)**.8+r.uniform(-.35, .35); x, y, z = cx+R*cos(a), cy+R*sin(a), 4.6+t*15.2+r.uniform(-.3, .3); h = a+pi/2+r.uniform(-.25, .25); w = r.uniform(.75, 1.15); up = r.uniform(.10, .55); c = r.choice(('#f6f3ea', '#f6f3ea', '#f2b632', '#e8743b', '#7fb8d8', '#f6f3ea')); f = P(c, 0); b = P(c, 0).k(.82)
        with m.at(x, y, z, h):
            nose, tail, keel = (.55*w, 0, .04), (-.50*w, 0, .10), (.0, 0, -.10*w)
            for s in (-1, 1): tip = (-.12*w, s*.72*w, up*w); g.tri(f if s > 0 else b, *( (nose, tip, (-.22*w, 0, .06)) if s > 0 else (nose, (-.22*w, 0, .06), tip))); g.tri(b if s > 0 else f, *((nose, tail, keel) if s > 0 else (nose, keel, tail)))
            g.box(plain(1, (150, 150, 150)), 0, 0, .05, .008, .008, min(6., 20.9-z), faces='ns')
def kiosk(m, x, y, ang, id, he, en, kind, l=1, bg='#1f8a4c', fg='#ffffff', wood=None, goods='boxes', w=3.4, d=2.2):
    """free-standing sales stand with counters on four sides and a sign board on the two long sides"""
    he, en, kind, o = real(AZRIELI, id, he, en, kind, {}); q = o.get('brand') or {}; br = dict(brand=q['id']) if q.get('id') else {}; bg, fg = q.get('board', bg), q.get('ink', fg)
    g = gat(m, x, y, l); r = rng(id); wd = wood or WOODM; n0 = len(m.spots); A = P(bg)
    with m.at(x, y, Z[l], ang):
        for yy, dy in ((-d/2+.24, 0), (d/2-.24, 0)): L = w if yy < 0 else w; g.box(wd, 0, yy, .06, L, .46, .92, faces='nsew'); g.box(BLK, 0, yy, 0, L-.1, .38, .06, faces='nsew'); g.box(P('#f3f1ec', 4), 0, yy, .98, L+.04, .50, .04)
        g.box(wd, -w/2+.24, 0, .06, .46, d-.96, .92, faces='ew'); g.box(P('#f3f1ec', 4), -w/2+.24, 0, .98, .50, d-.96, .04, faces='tewb')
        for a in (-1, 1):
            for b in (-1, 1): g.box(INOX, a*(w/2-.06), b*(d/2-.06), 1.02, .06, .06, 1.48, faces='nsew')
        g.box(A, 0, 0, 2.5, w+.2, d+.2, .52, faces='nsew'); g.box(P('#f0efea'), 0, 0, 2.5, w+.2, d+.2, .52, faces='tb'); g.quad(WARM, (-w/2+.1, d/2-.1, 2.49), (w/2-.1, d/2-.1, 2.49), (w/2-.1, d/2-.2, 2.49), (-w/2+.1, d/2-.2, 2.49), (0, 0, -1)); g.quad(WARM, (-w/2+.1, -d/2+.2, 2.49), (w/2-.1, -d/2+.2, 2.49), (w/2-.1, -d/2+.1, 2.49), (-w/2+.1, -d/2+.1, 2.49), (0, 0, -1)); [m.light(q, e, 2.45, C_WARM, .7) for q in (-w/4, w/4) for e in (-.7, .7)]
        rgb = lambda h: tuple(int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
        for s in (-1, 1): m.sign(id, 0, s*(d/2+.112), 2.76, s*pi/2, w-.3, .40, rgb(bg), rgb(fg), **br)
        m.cbox(0, -d/2+.24, 0, w, .5, 1.04); m.cbox(0, d/2-.24, 0, w, .5, 1.04); m.cbox(-w/2+.24, 0, 0, .5, d-.9, 1.04)
        for s in (0, 1):
            with m.at(0, 0, 0, pi*s):                       # goods in glass boxes towards the customers
                if goods == 'boxes': cartons(g, r, -w/2+.15, w/2-.15, d/2-.10, 1.02, .28, .42, BRIGHT+['#20242c', '#f6f6f2'], (.10, .18), (.35, .95), 3)
                elif goods == 'tickets': [slab(g, glow(tuple(v*.6 for v in C(r.choice(BRIGHT)))), (-w/2+.3+.42*i, d/2-.16, 1.24), .34, .36, pi/2, .3, .02) for i in range(int((w-.4)/.42))]
                elif goods == 'pastry': g.quad(SHOPGLASS, (w/2-.2, d/2-.04, 1.02), (-w/2+.2, d/2-.04, 1.02), (-w/2+.2, d/2-.06, 1.42), (w/2-.2, d/2-.06, 1.42)); pastry(g, r)(0, -w/2+.25, w/2-.25, d/2-.42, d/2-.10, 1.03)
        m.spot('keeper', .35, .0, 0, -pi/2, shop=id); m.spot('customer', .35, -d/2-.45, 0, pi/2, shop=id); m.spot('customer', -.5, d/2+.45, 0, -pi/2, shop=id)
        q = m.tp(sbox(-w/2, -d/2, w/2, d/2)); p = m.pt((.35, -d/2-.45, 0)); k = m.spots[n0]; b = q.bounds
    m.shops.append(dict(id=id, he=he, en=en, kind=kind, level=l, keeper=[*m.loc(k['p']), m.yaw(k['a'])], door=m.loc(p), box=[round(b[0]-m.ox, 2), Z[l], round(-(b[3]-m.oy), 2), round(b[2]-m.ox, 2), Z[l]+3.1, round(-(b[1]-m.oy), 2)], poly=[[round(c[0]-m.ox, 2), round(-(c[1]-m.oy), 2)] for c in ring(q)]))
def totem(m, x, y, ang, l=1):
    """directory: lit plan of the building on a dark slab, both sides"""
    g = gat(m, x, y, l); r = rng(f'tot{x:.0f}{y:.0f}')
    with m.at(x, y, Z[l], ang):
        g.box(BLK, 0, 0, 0, .18, 1.0, 2.35, faces='nsewt'); m.cbox(0, 0, 0, .22, 1.0, 2.35)
        for s in (0, pi):
            with m.at(0, 0, 0, s):
                lit = lambda c, k=.6: glow(tuple(v*k for v in C(c))); g.quad(lit('#eef2f4', .7), (.102, -.42, .75), (.102, .42, .75), (.102, .42, 1.75), (.102, -.42, 1.75), (1, 0, 0))
                for a, b, e, f, c in ((-.10, .02, 1.02, 1.68, '#e8743b'), (-.34, -.10, 1.02, 1.12, '#2f86d0'), (.02, .30, .92, 1.02, '#3da35d'), (-.22, .14, 1.02, 1.20, '#f2b632'), (-.36, -.28, .90, 1.02, '#7fb8d8'), (-.16, .08, 1.52, 1.70, '#c94f63')): g.quad(lit(c), (.114, a, e), (.114, b, e), (.114, b, f), (.114, a, f), (1, 0, 0))
                m.sign('info', .118, 0, 2.05, 0, .84, .26, (24, 25, 27), (255, 255, 255), text_he='מפת הקניון', text_en='Mall map')
        m.spot('stand', .95, 0, 0, pi)
def play(m):
    """soft play corner for small children in the round hall"""
    g = grp(m, 'h', 1); r = rng('play'); X, Y = HALL; R = 4.6
    with m.at(X, Y, 0, 0):
        g.flat(world(25, srgb('#7fc0e0')), circle(0, 0, R-.1, 24), .02, cell=2.2); n = 24; col = [P(c, 0) for c in ('#f2b632', '#e8743b', '#5bb0d8', '#7cc27a')]
        for i in range(n):                                    # padded ring to sit on, open to the south
            if i in (17, 18): continue
            a, b = 2*pi*i/n, 2*pi*(i+1)/n; c = col[i % 4]; Q = lambda q, t, z: (q*cos(t), q*sin(t), z); g.quad(c, Q(R+.25, a, 0), Q(R+.25, b, 0), Q(R+.25, b, .42), Q(R+.25, a, .42)); g.quad(c.k(1.1), Q(R-.2, a, .42), Q(R+.25, a, .42), Q(R+.25, b, .42), Q(R-.2, b, .42)); g.quad(c.k(.8), Q(R-.2, b, 0), Q(R-.2, a, 0), Q(R-.2, a, .42), Q(R-.2, b, .42))
            if i % 3 == 0: t = (a+b)/2; m.spot('seat', (R+.05)*cos(t), (R+.05)*sin(t), .42, t+pi)
        m.cprism(circle(0, 0, R+.27, 20).difference(circle(0, 0, R-.22, 20)).difference(Polygon([(0, 0)]+[(9*cos(2*pi*k/n), 9*sin(2*pi*k/n)) for k in (17, 18, 19)])), 0, .43)
        with m.at(-1.9, 1.2, 0, .5):                          # little house with a slide
            for a in (-1, 1): [g.box(P('#e23b3b'), a*.6, b*.5, 0, .09, .09, 1.75, faces='nsew') for b in (-1, 1)]
            g.box(P('#f2b632'), 0, 0, .85, 1.3, 1.1, .08); g.quad(P('#2f86d0'), (-.75, -.7, 1.7), (.75, -.7, 1.7), (.75, 0, 2.2), (-.75, 0, 2.2)); g.quad(P('#2f86d0'), (.75, .7, 1.7), (-.75, .7, 1.7), (-.75, 0, 2.2), (.75, 0, 2.2)); g.quad(P('#8bc34a'), (.6, -.3, .93), (2.5, -.3, .08), (2.5, .3, .08), (.6, .3, .93)); [g.quad(P('#6fa53a'), (.6, e*.32, .90), (2.5, e*.32, .05), (2.5, e*.32, .25), (.6, e*.32, 1.12)) for e in (-1, 1)]; m.cbox(0, 0, 0, 1.35, 1.1, 2.0); m.cbox(1.5, 0, 0, 1.9, .7, .6)
        for x, y, q, h, c in ((1.8, 1.9, .55, .5, '#e23b3b'), (2.6, .9, .4, .35, '#7cc27a'), (1.2, -2.0, .5, .45, '#ef7fa8'), (-1.0, -2.6, .42, .4, '#8a55b5')): g.cyl(P(c, 0), x, y, .02, q, h, 14); m.cbox(x, y, 0, q*1.6, q*1.6, h)
        for x, y, c in ((.2, 2.9, '#f2b632'), (-3.2, -1.0, '#5bb0d8')): g.bevel(P(c, 0), x, y, .02, .7, .7, .55, .06, .4, True)
        for x, y, c in ((2.6, -1.3, '#e8743b'), (.6, .4, '#e23b3b'), (-2.6, -2.2, '#7cc27a')): g.ball(P(c, 0), x, y, .24, .22, 8)
def seat4(m, g, r, x, y, a, z, c):
    """square table with four light chairs"""
    with m.at(x, y, z, a):
        g.box(WHITEM if c != '#f1f1ee' else WOODL, 0, 0, .71, .78, .78, .035, faces='nsewt'); g.cyl(DINOX, 0, 0, .02, .04, .70, 6, top=False); g.box(DINOX, 0, 0, 0, .46, .46, .03, faces='nsewt'); m.cbox(0, 0, 0, .74, .74, .75); mt = P(c)
        for k in range(4):
            with m.at(0, 0, 0, k*pi/2+r.uniform(-.12, .12)):
                X = -.72+r.uniform(-.04, .05); g.box(mt, X, 0, .42, .40, .40, .035, faces='newst'); g.quad(mt, (X-.19, -.18, .52), (X-.19, .18, .52), (X-.24, .18, .84), (X-.24, -.18, .84)); g.quad(mt.k(.85), (X-.21, .18, .52), (X-.21, -.18, .52), (X-.26, -.18, .84), (X-.26, .18, .84))
                for u, v in ((-.17, -.17), (.17, -.17), (.17, .17), (-.17, .17)): g.quad(DINOX, (X+u-.012, v, 0), (X+u+.012, v, 0), (X+u+.012, v, .42 if u > 0 else .54), (X+u-.012, v, .42 if u > 0 else .54)); g.quad(DINOX, (X+u, v-.012, 0), (X+u, v+.012, 0), (X+u, v+.012, .42 if u > 0 else .54), (X+u, v-.012, .42 if u > 0 else .54))
                m.cbox(X, 0, 0, .40, .40, .5); m.spot('seat', X, 0, .455, 0)
        if r.random() < .6: g.box(P(r.choice(('#b3261e', '#3a4a52', '#8a5a3a'))), .12, -.1, .745, .42, .30, .015, faces='nsewt'); g.cyl(P('#f6f3ea'), .2, -.02, .76, .035, .12, 6); g.cyl(P('#f6f3ea', 4), .05, -.13, .76, .10, .02, 8)
def foodcourt(m):
    g = grp(m, 'h', 3); r = rng('food'); X, Y = HALL; z = L3
    with m.at(X, Y, z, 0): g.lathe(P('#dcd6ca'), 0, 0, [(1.5, 0), (1.55, .5), (1.35, .5)], 20); g.cyl(world(7), 0, 0, .30, 1.36, .12, 16); [plant(g, r, .7*cos(a), .7*sin(a), .0, h, '#dcd6ca', .3, 'palm', 16, False) for a, h in ((.3, 2.6), (2.4, 3.2), (4.5, 2.4))]; m.cprism(circle(0, 0, 1.55, 12), 0, .9)
    cols = ('#e8743b', '#f1f1ee', '#3f5a63', '#f2b632'); m.path([(X+14.55*cos(rad(a)), Y+14.55*sin(rad(a)), z) for a in range(0, 375, 15)])       # free ring in front of the counters
    for R, n, a0 in ((4.5, 7, .2), (7.4, 11, .0), (10.2, 14, .1)):
        for i in range(n):
            a = a0+2*pi*i/n; x, y = X+R*cos(a), Y+R*sin(a)
            if any(hypot(x-X-12.6*cos(rad(k)), y-Y-12.6*sin(rad(k))) < 1.9 for k in range(0, 360, 45)): continue
            seat4(m, g, r, x, y, a+r.uniform(-.2, .2), z, cols[(i+int(R)) % 4])
    for a in (20, 110, 200, 290): x, y = X+13.0*cos(rad(a+2)), Y+13.0*sin(rad(a+2)); (g.box(WOODM, x, y, z, .55, 1.1, 1.15, rad(a), solid=True), g.box(BLK, x, y, z+1.15, .5, .4, .05, rad(a), faces='nsewt'))
def cinema(m):
    """foyer of the cinema on level 3: tickets, popcorn, three doors, big lit sign"""
    g = grp(m, 'se', 3); r = rng('cinema'); z = L3
    with m.at(*se(425.0, 402.5), z, -S30):                    # x = d-425, y = n-402.5; foyer 21 x 28, opening at x 0, y 7.5..19
        W, D = 21., 28.; head = P('#20161c'); g.box(head, -.12, 13.25, 3.05, .24, 11.5, 1.45, faces='nsewb'); L = lambda c, k=.8: glow(tuple(v*k for v in C(c))); g.quad(L('#d8283a'), (-.255, 17.6, 3.25), (-.255, 8.9, 3.25), (-.255, 8.9, 4.3), (-.255, 17.6, 4.3), (-1, 0, 0)); m.sign('migdalor', -.268, 13.25, 3.78, pi, 8.2, .85, (216, 40, 58), (255, 236, 190), lit=True)
        for i in range(24): y = 8.75+9.0*i/23; [g.quad(L('#ffd98a', 1.), (-.275, y+.05, e), (-.275, y-.05, e), (-.275, y-.05, e+.10), (-.275, y+.05, e+.10), (-1, 0, 0)) for e in (3.12, 4.32)]
        # popcorn and drinks
        with m.at(W-2.4, D*.5, 0, pi/2):                       # customers at -y = towards the entrance? the desk looks to the foyer
            with m.at(0, 0, 0, 0):
                Lc = 8.4; g.box(P('#7a1c24'), 0, .1, 0, Lc, .8, 1.02, faces='nsew'); g.box(P('#f3f1ec', 4), 0, .1, 1.02, Lc+.06, .9, .05); g.quad(WARM, (Lc/2, .512, .93), (-Lc/2, .512, .93), (-Lc/2, .512, .97), (Lc/2, .512, .97), (0, 1, 0)); m.cbox(0, .1, 0, Lc, .9, 1.1)
                for q in (-2.9, 0, 2.9): g.box(BLK, q, .05, 1.07, .3, .3, .05); screen(g, r, (q, .02, 1.36), .34, .24, -pi/2, .15); m.spot('keeper' if q == 0 else 'stand', q, -.75, 0, pi/2, shop='migdalor'); m.spot('customer', q, 1.05, 0, -pi/2, shop='migdalor')
                g.box(SHOPGLASS, -1.45, .2, 1.07, 1.1, .6, .8, faces='nsewt'); g.box(L('#ffe9a0', .7), -1.45, .2, 1.09, 1.0, .5, .42, faces='nsewt'); g.box(P('#d8283a'), -1.45, .2, 1.87, 1.2, .7, .25)
                g.box(P('#3a2026'), 0, -1.75, 0, Lc+.6, .5, .95, faces='nsewt'); [g.lathe(P(c, 1), -3.4+.5*i, -1.7, [(.10, 0), (.14, .28), (.13, .3)], 8, .95) for i, c in enumerate(('#d8283a', '#f6f3ea')*7)]
        with m.at(W-.12, D*.5+5.2, 0, pi/2): menu(g, r, .6, 9.8, 2.2, 3.4, .06, 5, '#2a161c', '#ffd98a')
        # doors to the halls
        for i in range(3):
            x = 3.6+5.6*i; g.box(P('#3a2026'), x, D-.12, 0, 2.6, .24, 2.75, faces='nsewt'); [g.quad(P('#15101a', 0), (x+e, D-.255, .02), (x+e+1.02, D-.255, .02), (x+e+1.02, D-.255, 2.4), (x+e, D-.255, 2.4), (0, -1, 0)) for e in (-1.04, .02)]; [g.box(CHROME, x+e, D-.30, .9, .03, .05, .5, faces='sew') for e in (-.12, .12)]; g.poly(L('#ffd98a'), [(x+.26*cos(2*pi*j/14), D-.26, 3.15+.26*sin(2*pi*j/14)) for j in range(14)], (0, -1, 0)); m.sign('migdalor', x, D-.272, 3.15, -pi/2, .36, .36, (255, 217, 138), (32, 22, 28), text_he=str(i+1), text_en=str(i+1)); m.spot('door', x, D-.9, 0, pi/2, name='hall', locked=True, shop='migdalor')
        for i in range(4): x = 4.+3.2*i; [(g.cyl(CHROME, x, y, 0, .16, .03, 10), g.cyl(CHROME, x, y, .03, .025, .92, 6)) for y in (21.5, 23.5)]; g.pipe(BELT, [(x, 21.5, .90), (x, 22.5, .74), (x, 23.5, .90)], .025, 5)
        for x, y in ((4., 4.), (8.2, 3.2), (13., 4.4)): pouf(g, x, y, 1.6, .75, '#7a1c24', .3); m.spot('seat', x, y, .42, pi/2)
        n0 = [k for k in m.spots if k.get('shop') == 'migdalor' and k['kind'] == 'keeper'][0]; q = m.tp(sbox(0, 0, W, D)); b = q.bounds; d_ = m.pt((.5, 13.25, 0))
    m.shops.append(dict(id='migdalor', he='קולנוע', en='Cinema', kind='cinema', level=3, keeper=[*m.loc(n0['p']), m.yaw(n0['a'])], door=m.loc(d_), box=[round(b[0]-m.ox, 2), L3, round(-(b[3]-m.oy), 2), round(b[2]-m.ox, 2), L3+4.4, round(-(b[1]-m.oy), 2)], poly=[[round(c[0]-m.ox, 2), round(-(c[1]-m.oy), 2)] for c in ring(q)]))
def security(m, g, x, y, z, ang, name, belts=True):
    """check at an entrance: arch, table with trays, guard, belts. ang = direction of the people coming in"""
    BODY = P('#8f969c'); DK = P('#2a2d31')
    with m.at(x, y, z, ang):
        for s in (-1, 1): g.bevel(BODY, 0, s*.56, 0, .52, .13, 2.16, .02); g.box(DK, -.262, s*.56, .3, .01, .05, 1.5, faces='w'); m.cbox(0, s*.56, 0, .52, .14, 2.2)
        g.box(BODY, 0, 0, 2.06, .52, 1.25, .20); g.quad(glow(C('#5ad08a')), (-.265, .3, 2.12), (-.265, -.3, 2.12), (-.265, -.3, 2.17), (-.265, .3, 2.17), (-1, 0, 0)); m.cbox(0, 0, 2.08, .52, 1.25, .2)
        table(g, -.25, 1.55, 0, 1.15, .62, .80, P('#3a3f45'), DINOX); g.box(P('#b8bec4'), -.42, 1.55, .80, .42, .32, .09, .1); g.box(P('#b8bec4'), .08, 1.5, .80, .42, .32, .05, -.1); g.box(P('#f2b632'), .22, 1.68, .85, .07, .26, .05, .4)
        m.path([(-1.25, 0, 0), (0, 0, 0), (1.3, 0, 0)]); m.spot('guard', .15, 2.25, 0, pi+.75, name=name); m.spot('stand', -1.4, .1, 0, 0, name=name)
        if belts:
            for y0, y1 in ((-.75, -2.3), (2.75, 3.6)):
                for q in (y0, y1): g.cyl(DK, -.2, q, 0, .15, .03, 10); g.cyl(DK, -.2, q, .03, .03, .93, 6)
                g.box(BELT, -.2, (y0+y1)/2, .84, .012, abs(y1-y0), .06, faces='ewt'); m.cbox(-.2, (y0+y1)/2, 0, .16, abs(y1-y0)+.2, .95)
def furnish(m):
    infodesk(m); flock(m); play(m); foodcourt(m); cinema(m)
    for x, y, a, l in ((547., 187.6, pi/2, 1), (547., 192.6, pi/2, 1), (*sw(530.2, -132.3), S30, 1), (*sw(525., -132.3), S30, 1), (*sw(493.6, -132.3), S30, 1), (567.0, 170.4, rad(120), 1), (560.2, 182.3, rad(120), 1), (547., 252.6, 0., 1), (*se(424., 415.8), -S30, 1),
                      (547., 198.95, 0., 2), (547., 234.75, 0., 2), (*sw(519.1, -132.3), rad(120), 2), (*sw(502., -132.3), rad(120), 2), (567.0, 170.4, rad(120), 2), (560.2, 182.3, rad(120), 2), (HALL[0]-6, HALL[1]+2, .4, 2), (HALL[0]+6.4, HALL[1]+1, -.5, 2), (HALL[0], HALL[1]-6, 0., 2), (*se(436., 415.8), -S30, 2),
                      (547., 198.95, 0., 3), (547., 216.85, 0., 3), (547., 234.75, 0., 3), (*sw(519.1, -132.3), rad(120), 3), (*sw(484.4, -132.3), rad(120), 3), (567.0, 170.4, rad(120), 3)): island(m, x, y, a, l, tree=('ficus', 'palm')[int(x+y) % 2])
    kiosk(m, 547., 207.9, pi/2, 'case2', 'כיסוי לכל', 'Case for All', 'phones', bg='#f2b632', fg='#22252b'); kiosk(m, 547., 243.7, pi/2, 'mazal', 'דוכן המזל', 'Lucky Stand', 'lottery', bg='#1f8a4c', fg='#ffe08a', goods='tickets'); kiosk(m, *sw(510.6, -132.3), S30, 'agalat', 'עגלת הקפה', 'Coffee Cart', 'cafe', bg='#3a2418', fg='#f7e3c8', goods='pastry', wood=WOODD)
    kiosk(m, HALL[0], HALL[1]+5.5, 0., 'yogurt', 'יוגורט קריר', 'Cool Yogurt', 'icecream', l=2, bg='#ff8fb0', fg='#ffffff', goods='boxes', wood=world(29, srgb('#fdeef2')))
    for x, y, a in ((*sw(481., -127.), rad(200)), (536., 257.4, pi), (556.8, 246.4, 0.), (*se(425.6, 419.8), rad(150)), (538.2, 172.6, rad(-20))): totem(m, x, y, a)
    for l, x, y, a in ((2, 540.4, 251.6, 0.), (3, 553., 262., rad(200)), (2, *sw(484., -126.), rad(200))): totem(m, x, y, a, l)
    r = rng('atm'); g = grp(m, 'h', 1); [atm(g, r, x, 270.55, -pi/2, 'migdalbank') for x in (530.6, 531.8)]; g = grp(m, 'c', 1); p = [sw(476.2+1.1*k, -123.3) for k in (0, 1)]; [atm(g, r, *q, rad(-74)) for q in p]
