"""Heichal HaTarbut, the concert hall (Rechter, Karmi, Rechter 1957, renovated 2013).  python3 habima_heichal.py [out]   -> game/assets/landmarks/heichal.pack.json
Plan from the municipal footprint and our own reading of the 2026 aerial photo, heights from a camera solved on known points of the square: slab 3.2-4.0, roof edge 8.45-9.75,
stone clad hall 16.7, ridge 18.9, columns every 9.17 m, glass panes 1.83 m. Axes: a along the front from its west end (0..72.5), b away from the front (0..84); z 0 = floor of the foyer."""
from habima_kit import *
from terrain import T
O = (-630.2, 33.3); AX = rad(-13.308); H0 = 1.45; LA, LB = 72.5, 84.2
Z1, Z1B, Z2, Z2T, ZF = 4.0, 3.2, 8.45, 9.75, 16.7
C0 = (36.85, 107.1); RS = 84.8                               # centre of the fan of seats, radius of its rear wall
STONE = world(4, (255, 255, 255)); CONC = world(9, (196, 190, 174)); CONCD = world(9, (168, 163, 150)); BLK = plain(1, (26, 32, 34)); PANE = glass((150, 176, 176)); PANEL = plain(4, (206, 200, 178)); FLOOR = world(14, (232, 232, 236)); BLS = world(27, (150, 150, 154)); OAK = world(30, (214, 208, 200)); BRASS = plain(3, (196, 158, 92))
def glo(a, b): c, s = cos(AX), sin(AX); return O[0]+a*c-b*s, O[1]+a*s+b*c
def loc(x, y): dx, dy = x-O[0], y-O[1]; c, s = cos(AX), sin(AX); return dx*c+dy*s, -dx*s+dy*c
def ground(a, b): x, y = glo(a, b); return T(x, y)+.14-H0
def pol(r, t): return C0[0]+r*sin(t), C0[1]-r*cos(t)
TW, TE = -math.atan((C0[0]-6.7)/(C0[1]-29.0)), math.atan((66.1-C0[0])/(C0[1]-29.7))
SCOR = [pol(RS, TW+(TE-TW)*i/5) for i in range(6)]; NCOR = [(50.8, 70.4), (48.4, 71.9), (43.4, 73.8), (37.1, 74.7), (31.0, 74.6), (24.4, 73.2)]
FAN = SCOR+NCOR                                              # counter-clockwise: south wall, east corner, north, west corner
ROOFP = [(0, 0), (LA, 0), (LA, LB), (10.83, LB+.3), (-.1, 27.4)]
WWALL = [(11.6, 83.9), (3.43, 37.83), (1.3, 26.72)]
COLS = [4.5+9.17*i for i in range(8)]
fan = Polygon(FAN); fanin = fan.buffer(-.5, join_style='mitre')
def octo(g, m, x, y, z0, z1, w=.62, mat=CONC, solid=True):
    """square column with chamfered edges"""
    k, h = .10, w/2; P = [(-h+k, -h), (h-k, -h), (h, -h+k), (h, h-k), (h-k, h), (-h+k, h), (-h, h-k), (-h, -h+k)]; g.strip(mat, [(x+a, y+b) for a, b in P], z0, z1, True)
    if solid: m.cwall(x, y, z0, w, w, z1-z0)
def ribs(g, x0, y0, x1, y1, z, step=1.02, drop=.42, along='b', mat=SOFF):
    """concrete ribs under an open slab"""
    n = max(1, round(((x1-x0) if along == 'b' else (y1-y0))/step))
    for i in range(n+1):
        if along == 'b': g.box(mat, x0+(x1-x0)*i/n, (y0+y1)/2, z-drop, .13, y1-y0, drop, 0, 'ewb')
        else: g.box(mat, (x0+x1)/2, y0+(y1-y0)*i/n, z-drop, x1-x0, .13, drop, 0, 'nsb')
def outside(m):
    g = m.group('shell', far=280); gd = m.group('trim', far=175); inn = m.group('rooms', far=170, indoor=1.1)
    R0 = Polygon(ROOFP); slab = R0.difference(fan)
    # ------------------------------------------------ roof edge: pale concrete beam all round, thin drip, low roof behind
    P = ROOFP; g.sweep(CONC, P, [(-.9, Z2+.12), (-.55, Z2), (0, Z2), (0, Z2T), (-.32, Z2T), (-.32, Z2T-.22)], True, False); gd.sweep(JOINT, P, [(.012, Z2+.10), (.012, Z2+.125)], True, False)
    mem = Polygon([(13.6, 4.2), (61.0, 4.2), (61.0, 27.0), (13.6, 27.0)]).difference(fan.buffer(.02)); low = sbox(61.0, .4, LA-.4, 21.0); flat = Polygon(offset_path(P, -.32, True)).difference(fan).difference(mem).difference(low)
    g.flat(SHEETL, flat, Z2T-.2); m.cflat(R0.difference(fan), Z2T-.2); zm = lambda a, b: Z2T-.02+.85*max(0., (b-4.2)/19.)**2; g.flat(plain(0, (226, 226, 220)), mem, 0, skew=zm, cell=3.2); g.strip(WPS, [(13.6, 4.2), (61.0, 4.2)], Z2T-.2, Z2T-.02); g.flat(world(9, (232, 220, 196)), low, Z2T-.28)
    for x in (13.6, 61.0): gd.box(WPS, x, 13., Z2T-.25, .22, 18, .5)
    for i in range(21): x = 14.8+2.26*i; gd.box(WPS, x, 2.6, Z2T-.2, 1.0, .9, .34); gd.quad(plain(4, (150, 168, 172)), (x-.42, 2.2, Z2T+.15), (x+.42, 2.2, Z2T+.15), (x+.42, 3.0, Z2T+.15), (x-.42, 3.0, Z2T+.15))
    for i in range(28): gd.box(SHEETL.k(.93), .8+.47*i, 14, Z2T-.2, .05, 26, .05, faces='nsewt')
    for i in range(60): b = 29+.92*i; w0 = max(-.1+(b-27.4)*.1916, 0)+.5; gd.box(SHEETL.k(.93), (w0+w0+4.2)/2, b, Z2T-.2, 4.2, .05, .05, faces='nsewt')
    for i in range(37): x = .5+1.96*i; gd.box(BLK, x, .16, Z2T, .045, .045, 1.0, faces='nsew')
    for e in (.52, 1.0): gd.tube(BLK, (.4, .16, Z2T+e), (LA-.4, .16, Z2T+e), .013, 4)
    roofplant(m, g, gd)
    # ------------------------------------------------ hall: five faces of pale stone towards the square, white joints between them
    for i in range(len(FAN)):
        a, b = FAN[i], FAN[(i+1) % len(FAN)]; n = i < 5 or i in (5, 11); g.quad(STONE if n else CONC, (*a, Z2T-.3), (*b, Z2T-.3), (*b, ZF-.12), (*a, ZF-.12), cell=3.)
        m.cwall((a[0]+b[0])/2, (a[1]+b[1])/2, Z2T-.3, hypot(b[0]-a[0], b[1]-a[1]), .5, ZF-Z2T+.3, math.atan2(b[1]-a[1], b[0]-a[0]))
    for i in range(6): q = pol(RS+.03, TW+(TE-TW)*i/5); gd.box(WPS, q[0], q[1], Z2T-.2, .34, .10, ZF-Z2T+.06, TW+(TE-TW)*i/5, 'nsew')
    g.sweep(plain(1, srgb('#5c5a57')), FAN, [(.05, ZF-.14), (.05, ZF), (-.40, ZF), (-.40, ZF-.42)], True, False); r0, r1 = (36.9, 40.), (36.9, 61.); inr = offset_path(FAN, -.40, True); zr = lambda p: ZF-.42; top = plain(1, srgb('#75716c'))
    for i in range(len(inr)):
        a, b = inr[i], inr[(i+1) % len(inr)]; k = r0 if (a[1]+b[1])/2 < 50 else r1
        g.tri(top.k(.97+.02*(i % 3)), (*a, zr(a)), (*b, zr(b)), (*k, 18.9))
        k2 = r0 if (b[1]+inr[(i+2) % len(inr)][1])/2 < 50 else r1
        if k2 != k: g.tri(top, (*b, zr(b)), (*k2, 18.9), (*k, 18.9))
    m.cflat(fan, ZF); [gd.box(plain(1, (150, 152, 152)), *q, ZF+.35+.5*min(1, (q[1]-25)/20), 1.1, 1.1, .5) for q in ((21.5, 31.5), (25, 30.4), (39.2, 27.5), (43, 26.8), (46.4, 27.2))]
    # ------------------------------------------------ first floor slab with its balcony, seen from below as a coffered ceiling
    HL = holes(); sl1 = slab.difference(unary_union(HL)); g.sweep(CONC, P, [(-.9, Z1B+.10), (-.5, Z1B), (0, Z1B), (0, Z1), (-.4, Z1)], True, False); g.flat(FLOOR.k(.94), sbox(0, 0, LA, 2.4).union(sbox(0, 0, 12.0, 27.3)).union(sbox(61.4, 0, LA, 27.3)).union(sbox(69.6, 0, LA, LB)), Z1); m.cflat(sl1, Z1); m.cflat(slab, Z1B)
    front(m, g, gd); sides(m, g, gd); rear(m, g, gd); inside(m, inn); far(m)
def holes(): return [sbox(15.6, 10.0, 25.4, 13.6), sbox(47.9, 10.0, 57.7, 13.6)]
def front(m, g, gd):
    # floor of the plaza level under the building, three wide steps where the square falls away to the east
    fl = Polygon([(1.3, -.02), (LA-1.0, -.02), (LA-1.0, 21.0), (69.5, 21.0), (69.5, 6.0), (1.3, 6.0)]); g.flat(PAVE, fl, 0.); m.cflat(fl, 0.); P = [(1.3, -.02), (LA-1.0, -.02), (LA-1.0, 21.0)]
    for k in range(1, 7): g.sweep(PAVE.k(.985 if k % 2 else 1), P, [(.36*k, -.15*k), (.36*(k-1), -.15*k)][::1] if False else [(.36*k, -.15*(k+1)), (.36*k, -.15*k), (.36*(k-1), -.15*k)], smooth=False)
    g.sweep(PAVE.k(.96), P, [(0, -.15), (0, 0)], smooth=False)
    for k in range(6): gd.sweep(plain(0, (110, 104, 94)), P, [(.36*k-.05, -.15*k+.004), (.36*k-.075, -.15*k+.004)], smooth=False)
    for a, b, n in (((1.3, -.02), (LA-1.0, -.02), (0, -1)), ((LA-1.0, -.02), (LA-1.0, 21.0), (1, 0))): m.cquad((*a, .0), (a[0]+n[0]*2.3, a[1]+n[1]*2.3, -.95), (b[0]+n[0]*2.3, b[1]+n[1]*2.3, -.95), (*b, .0))
    m.cquad((LA-1.0, -.02, 0), (LA-1.0, -2.3, -.95), (LA+1.3, -2.3, -.95), (LA+1.3, -.02, -.95)); m.ctri = None
    for i, a in enumerate(COLS):
        octo(g, m, a, 1.05, -1.0, Z1B); octo(g, m, a, 1.05, Z1, Z2+.05, .50)
        if i in (0, 1, 6, 7): octo(g, m, a, 12.2, 0 if i in (0, 7) else 0, Z1B); octo(g, m, a, 12.2, Z1, Z2+.05, .50); octo(g, m, a, 21.4, Z1, Z2+.05, .50)
    # ceiling of the passage: white beams, cream glass coffers
    for b in (.55, 3.3, 5.75): gd.box(SOFF, LA/2, b, Z1B-.32, LA-1.2, .24, .33, faces='nsb')
    n = 62
    for i in range(n+1): gd.box(SOFF, .7+(LA-1.4)*i/n, 3.15, Z1B-.26, .13, 5.2, .27, faces='ewb')
    g.flat(PANEL, sbox(.6, .6, LA-.6, 5.8), Z1B-.05, up=False)
    for i in range(0, 62, 2): gd.quad(LED, *[(.7+(LA-1.4)*(i+.5)/n+x*.10, 4.5+y*.10, Z1B-.062) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    # ---- ground floor glass: deep black steel posts, doors in five groups
    W0, W1, bG = 2.6, 56.3, 6.0; n = 44; st = (W1-W0)/n; path = [(W0+st*i, bG) for i in range(n+1)]; D_ = [(8, 10), (17, 21), (23, 27), (29, 33)]; sk = [(a*st, b*st, 2.45) for a, b in D_]; gd.glasswall(path, 0, Z1B-.02, st, [2.45], BLK, PANE, .07, .20, skip=sk)
    for a, b in D_:
        for i in range(a, b): gd.doors(path[i], path[i+1], 0, 2.4, BLK, PANE, 1, 1.35 if (a, i) in ((17, 18), (23, 25), (29, 30)) else 0.)
    g.wall(BLS, (W1, bG), (59.9, bG), 0, Z1B, .3, inner=False); g.wall(BLS, (59.9, bG), (59.9, 21.0), 0, Z1B, .3, [(4.0, 5.1, 0, 2.3)], inner=False); gd.box(plain(1, (52, 56, 58)), 59.72, bG+4.55, 0, .06, 1.06, 2.28); m.cwall(59.72, bG+4.55, 0, .2, 1.2, 2.4); g.wall(CONC, (59.6, 21.0), (69.5, 21.0), 0, Z1B, .3, inner=False)
    # ---- first floor: one long glass box between two open terraces, three rows of panes
    a0, a1, bU = 12.0, 61.4, 2.4; n = 27; st = (a1-a0)/n; tr = [Z1+1.35, Z1+3.0]; gd.glasswall([(a0+st*i, bU) for i in range(n+1)], Z1, Z2, st, tr, BLK, PANE, .07, .20)
    for x, s in ((a0, 1), (a1, -1)):
        q = [(x, 27.0-1.89*i) for i in range(14)] if s > 0 else [(x, bU+1.89*i) for i in range(14)]; q = q[:-1]+[(x, bU if s > 0 else 27.0)]; L = path_len(q); sk = [(10.*1.89, 11*1.89, 2.45)] if s > 0 else [(2*1.89, 3*1.89, 2.45)]; gd.glasswall(q, Z1, Z2, 1.89, tr, BLK, PANE, .07, .20, skip=[(u, v, Z1+w) for u, v, w in sk]); k = 10 if s > 0 else 2; gd.doors(q[k], q[k+1], Z1, 2.4, BLK, PANE, 1, .9)
    # balcony rail: steel posts, five rails
    for path in ([(.12, 27.2), (.12, .12), (LA-.12, .12), (LA-.12, LB-.2)],):
        for e, r in ((.95, .026), (.78, .012), (.61, .012), (.44, .012), (.27, .012)): gd.pipe(STEEL, [(*p, Z1+e) for p in path], r, 5)
        for a, b in zip(path[:-1], path[1:]):
            L = hypot(b[0]-a[0], b[1]-a[1]); k = round(L/1.53)
            for i in range(k+1): p = lerp(a, b, i/k); gd.box(STEEL, p[0], p[1], Z1-.25, .05, .03, 1.2, 0, 'nsew')
            m.cquad((*a, Z1), (*b, Z1), (*b, Z1+1.05), (*a, Z1+1.05))
        gd.glasswall if False else gd.quad(GT, (.6, .17, Z1+.2), (LA-.6, .17, Z1+.2), (LA-.6, .17, Z1+.74), (.6, .17, Z1+.74))
    # open terraces: ribbed underside of the roof
    for x0, x1 in ((.4, a0-.1), (a1+.1, LA-.4)): ribs(gd, x0, .5, x1, 27.0, Z2+.10, 1.02, .42, 'a'); g.flat(SOFF, sbox(x0, .4, x1, 27.2), Z2+.10, up=False); gd.box(SOFF, (x0+x1)/2, 12.2, Z2-.42, x1-x0, .42, .52, faces='nsb')
    g.flat(SOFF, sbox(a0-.1, .4, a1+.1, bU+.05), Z2+.08, up=False); ribs(gd, a0, .5, a1, bU, Z2+.08, 1.02, .30, 'b')
    # lettering on the roof edge, simple own letters; banners with colour fields
    gd_text(gd, BLK, (42.6, 0), 'היכל התרבות', .54, 8.6); gd_text(gd, BLK, (30.6, 0), 'HEICHAL HATARBUT', .50, 11.6)
    for i, a in enumerate(COLS[1:7]): banner(m, gd, a+(.62 if i % 2 else -.62), .70, Z1+.35, .95, 3.7, i)
def gd_text(g, mat, at, text, h, width): f = Frame((at[0], at[1], 0), -pi/2); wide(g, mat, f, text, h, width, Z2+.40, .05, .02, .15, .26, mat)
def banner(m, g, a, b, z, w, h, i):
    """cloth banner hanging free of a column: stripes and circles, no words"""
    pal = [((150, 24, 40), (240, 214, 170)), ((206, 140, 40), (74, 40, 60)), ((60, 40, 104), (236, 150, 70)), ((30, 96, 110), (240, 226, 190)), ((190, 60, 40), (250, 200, 90)), ((40, 60, 110), (226, 120, 110))][i % 6]; c = [plain(0, srgb(*q)) for q in pal]; f = Frame((a, b, z), -pi/2); B = sbox(-w/2, 0, w/2, h); g.fpoly(c[0], f, B); g.fpoly(c[0].k(.8), Frame((a, b+.004, z), pi/2), B)
    for k in range(4): g.fpoly(c[1].k(1-.12*k), f, Point(w*(.14 if k % 2 else -.14), h*(.24+.17*k)).buffer(w*(.34-.05*k), quad_segs=8).intersection(B), .006*(k+1))
    g.tube(STEEL, (a-w/2-.08, b, z+h), (a+w/2+.08, b, z+h), .018, 6); g.tube(STEEL, (a-w/2-.08, b, z), (a+w/2+.08, b, z), .018, 6); [g.tube(STEEL, (a+x, b, z+h), (a+x, b, Z2), .008, 4) for x in (-w/2, w/2)]
def sides(m, g, gd):
    """streets east and west: slender columns every 4.6 m carry balcony and roof, glass between white fins above, stone below"""
    # east, Huberman Street
    x = 69.5
    for i in range(18): b = 25.9+3.42*i; octo(g, m, LA-.75, b, -1.6, Z1B, .34) if i % 2 == 0 else None; octo(g, m, LA-.75, b, Z1, Z2+.05, .30) if i % 2 == 0 else None
    lo = [(3.0+6.84*i, 3.0+6.84*i+4.2, 1.9, 2.75) for i in range(8)]+[(59.2, 61.0, -.65, 2.3)]; g.wall(CONC, (x, 21.0), (x, 83.9), -1.6, Z1B, .3, lo, inner=False, reveal=CONCD); up = [(27.0, 83.9)]
    for u0, u1, z0, z1 in lo: gd.quad(NAVY, (x-.22, 21+u0, z0), (x-.22, 21+u1, z0), (x-.22, 21+u1, z1), (x-.22, 21+u0, z1), (1, 0, 0))
    m.cwall(x-.2, 81.1, -.65, .2, 2., 3.); g.wall(CONC, (x, 48.0), (x, 83.9), Z1, Z2+.05, .3, [(2+3.42*i, 2+3.42*i+2.6, Z1+.9, Z2-.5) for i in range(10)], inner=False, reveal=CONCD)
    for i in range(10): y = 50+3.42*i; gd.glazing((x-.2, y), (x-.2, y+2.6), Z1+.9, Z2-.5, 2, 2, BLK, PANE, .05, .08, solid=False); gd.quad(NAVY.k(1.2), (x-.5, y, Z1+.9), (x-.5, y+2.6, Z1+.9), (x-.5, y+2.6, Z2-.5), (x-.5, y, Z2-.5), (1, 0, 0))
    gd.glasswall([(x, 27.0+1.75*i) for i in range(13)], Z1, Z2, 1.75, [Z1+1.35, Z1+3.0], BLK, PANE, .07, .18); gd.glasswall([(61.4+i*2.03, 27.0) for i in range(5)], Z1, Z2, 2.03, [Z1+1.35, Z1+3.0], BLK, PANE, .07, .18); fins(gd, (x+.32, 27.0), (x+.32, 83.6), Z1, Z2, 1.71, .11, .42, WPS)
    g.flat(SOFF, sbox(x-.1, 27.0, LA-.5, LB-.5), Z2+.08, up=False); ribs(gd, x, 27.4, LA-.5, LB-.6, Z2+.08, 1.71, .28, 'a'); g.flat(SOFF, sbox(x-.1, 21, LA-.5, LB-.5), Z1B-.001, up=False)
    g.quad(CONCD, (LA-1.0, 21.0, -1.6), (LA-1.0, 21.0, 0), (x, 21.0, 0), (x, 21.0, -1.6)); m.cwall((LA-1+x)/2, 21.1, -1.6, 2.2, .2, 1.6)
    # west, towards Gan Yaakov: same grid along two bent lines
    Q = WWALL[::1]; lines = [(Q[0], Q[1]), (Q[1], Q[2])]
    for j, (a, b) in enumerate(lines):
        L = hypot(b[0]-a[0], b[1]-a[1]); k = max(1, round(L/6.0)); hs = [(L*(i+.5)/k-1.5, L*(i+.5)/k+1.5, 1.9, 2.75) for i in range(k)]; g.wall(CONC, a, b, -1.0, Z1B, .3, hs, inner=False, reveal=CONCD); ang = math.atan2(b[1]-a[1], b[0]-a[0]); r = (sin(ang), -cos(ang)); I = lambda s, d: (a[0]+cos(ang)*s-r[0]*d, a[1]+sin(ang)*s-r[1]*d)
        for h in hs: gd.quad(NAVY, (*I(h[0], .22), h[2]), (*I(h[1], .22), h[2]), (*I(h[1], .22), h[3]), (*I(h[0], .22), h[3]))
        if j == 0:
            n = 26; s0 = 0; k = round((L-20)/3.42); g.wall(CONC, a, I(L-20, 0), Z1, Z2+.05, .3, [(.8+3.42*i, 3.4+3.42*i, Z1+.9, Z2-.5) for i in range(k-1)], inner=False, reveal=CONCD)
            for i in range(k-1): gd.glazing(I(.8+3.42*i, .2), I(3.4+3.42*i, .2), Z1+.9, Z2-.5, 2, 2, BLK, PANE, .05, .08, solid=False); gd.quad(NAVY.k(1.2), (*I(.8+3.42*i, .5), Z1+.9), (*I(3.4+3.42*i, .5), Z1+.9), (*I(3.4+3.42*i, .5), Z2-.5), (*I(.8+3.42*i, .5), Z2-.5))
            gd.glasswall([I(L-20+20*i/11, 0) for i in range(12)], Z1, Z2, 20/11, [Z1+1.35, Z1+3.0], BLK, PANE, .07, .18)
        else: gd.glasswall([I(L*i/6, 0) for i in range(7)], Z1, Z2, L/6, [Z1+1.35, Z1+3.0], BLK, PANE, .07, .18)
        fins(gd, I(.3, -.32), I(L-.3, -.32), Z1, Z2, 1.71, .11, .42, WPS)
    gd.glasswall([(1.3+10.7*i/6, 27.0) for i in range(7)], Z1, Z2, 1.78, [Z1+1.35, Z1+3.0], BLK, PANE, .07, .18) if True else None
    g.wall(CONC, (1.3, 26.72), (1.3, 6.0), -1.0, Z1B, .3, inner=False); g.wall(CONC, (1.3, 6.0), (2.6, 6.0), 0, Z1B, .3, inner=False)
    wing = Polygon([(-.1, 27.4), (1.3, 26.72), (3.43, 37.83), (11.6, 83.9), (10.83, LB)]); g.flat(SOFF, wing, Z2+.08, up=False); g.flat(SOFF, wing, Z1B-.001, up=False); g.flat(FLOOR.k(.94), wing, Z1)
    for i in range(7): s = (i+.5)/7; p = lerp((.35, 28.2), (10.6, 82.8), s); octo(g, m, p[0]+.05, p[1], -.8, Z1B, .30); octo(g, m, p[0]+.05, p[1], Z1, Z2+.05, .28)
    a, b = (.05, 27.4), (10.95, LB); 
    for e, r in ((.95, .026), (.6, .012), (.3, .012)): gd.pipe(STEEL, [(a[0]+.05, a[1], Z1+e), (b[0]+.05, b[1], Z1+e)], r, 5)
    for i in range(39): p = lerp(a, b, i/38); gd.box(STEEL, p[0]+.05, p[1], Z1-.2, .05, .03, 1.15, 0, 'nsew')
    m.cquad((*a, Z1), (*b, Z1), (*b, Z1+1.05), (*a, Z1+1.05))
def rear(m, g, gd):
    """north, the back of the stage: stone face with slits, artists' entrance under a thin canopy, loading door"""
    y = 83.9; a, b = (69.5, y), (11.6, y); L = 57.9; sl = [(2.4+1.83*i, 2.4+1.83*i+.42, Z1+.5, Z2-.6) for i in range(30)]; dr = [(6.0, 9.2, -.45, 2.4), (30.5, 34.7, -.35, 3.0), (47., 49.2, .1, 2.5)]; lo = [(12.5+4.4*i, 15.1+4.4*i, 1.5, 2.6) for i in range(4)]+[(37.5, 40.5, 1.5, 2.6), (42, 45, 1.5, 2.6)]
    g.wall(CONC, a, b, -1.6, Z1B, .3, dr+lo, inner=False, reveal=CONCD); g.wall(STONE, a, b, Z1B, Z2+.02, .3, sl, inner=False, reveal=CONCD); q = lambda s: a[0]-s
    for h in sl+lo: gd.quad(NAVY, (q(h[0]), y-.22, h[2]), (q(h[1]), y-.22, h[2]), (q(h[1]), y-.22, h[3]), (q(h[0]), y-.22, h[3]), (0, 1, 0))
    gd.glazing((q(6.0), y-.2), (q(9.2), y-.2), -.45, 2.4, 3, 1, BLK, PANE, .06, .10, trans=[-.42, 1.75, 2.37]); gd.quad(DARK, (q(6.0), y-.9, -.45), (q(9.2), y-.9, -.45), (q(9.2), y-.9, 2.4), (q(6.0), y-.9, 2.4), (0, 1, 0)); gd.box(CONC, q(7.6), y+.9, 2.75, 4.6, 2.2, .16); gd.lamps([(q(6.6), y+.9), (q(8.6), y+.9)], 2.75, .09)
    for i in range(7): c = q(30.5+.6*(i+.5)); gd.box(plain(1, (110, 114, 116)), c, y-.18, -.35, .57, .06, 3.33)
    m.cwall(q(7.6), y-.2, -.45, 3.3, .2, 2.9); m.cwall(q(32.6), y-.15, -.35, 4.2, .2, 3.4); gd.box(plain(1, (92, 96, 98)), q(48.1), y-.2, .1, 2.16, .06, 2.38); m.cwall(q(48.1), y-.15, .1, 2.2, .2, 2.4); m.spot('door', q(7.6), y+1.2, ground(q(7.6), y+1.2), -pi/2, what='artists entrance')
    g.flat(SOFF, sbox(11, 82.9, LA-.5, LB-.05), Z2+.02, up=False) if False else None
def roofplant(m, g, gd):
    r = random.Random(3); grey = plain(1, (196, 198, 196)); z = Z2T-.2
    for side in (0, 1):                                      # ducts and units beside the hall
        for i in range(9):
            b = 33+4.3*i; x = (6.7+.386*(b-29)-2.6) if side == 0 else (66.1-.378*(b-29.7)+2.8+(i % 2)*.8)
            if side == 0 and b > 62: continue
            gd.box(grey, x, b, z+.2, .9, 3.4, .7, -.36 if side == 0 else .36); gd.box(grey.k(.94), x+(.9 if side else -.7), b+1.2, z+.2, 1.3, 1.1, 1.0, .2 if side else -.36)
            if i % 3 == 0: gd.bevel(grey.k(1.04), x+(3.2 if side else 0), b, z+.12, 2.2 if side else 1.2, 1.7, 1.45, .05)
    for x, y, w, d in ((16.5, 77.6, 5.4, 5.2), (60.6, 69.4, 5.4, 4.6)):       # louvred plant courts
        g.box(CONC, x, y+d/2, z, w, .16, 1.1); g.box(CONC, x, y-d/2, z, w, .16, 1.1); g.box(CONC, x-w/2, y, z, .16, d, 1.1); g.box(CONC, x+w/2, y, z, .16, d, 1.1); g.flat(DARK, sbox(x-w/2, y-d/2, x+w/2, y+d/2), z+.02)
        for i in range(6): gd.box(plain(1, (70, 74, 76)), x-w/2+.6+.75*i, y, z+.1, .5, d-.6, .8)
    g.cyl(CONC, 69.4, 38.3, z, 1.75, .35, 28, top=False); g.lathe(plain(4, (176, 190, 192)), 69.4, 38.3, [(1.6, 0), (1.2, .34), (.6, .5), (.02, .55)], 24, z+.35)
def light_panels(g, x0, y0, x1, y1, z, sx=2.1, sy=1.5, w=1.15, d=.26):
    ny = int((y1-y0)/sy); nx = int((x1-x0)/sx)
    for j in range(ny):
        for i in range(nx): x = x0+sx*(i+.5)+(sx/2 if j % 2 else 0)-sx/4; y = y0+sy*(j+.5); g.quad(glow((255, 226, 176)), (x-w/2, y+d/2, z), (x+w/2, y+d/2, z), (x+w/2, y-d/2, z), (x-w/2, y-d/2, z), (0, 0, -1))
def inside(m, g):
    """both foyers, first simple version (furniture in the next round)"""
    lo = Polygon([(1.6, 6.05), (56.2, 6.05), (56.2, 21.0), (1.6, 21.0)]); hl = holes(); g.flat(FLOOR, lo, .0, cell=2.4); m.cflat(lo, 0.); g.flat(SOFF, lo.difference(unary_union(hl)), Z1B-.02, up=False, cell=2.4)
    hall = Polygon([(1.6, 21.0), (59.7, 21.0), (59.7, 6.2), (56.3, 6.2), (56.3, 20.9), (69.3, 20.9), (69.3, 83.7), (11.8, 83.7), (3.65, 37.8), (1.6, 26.8)]).buffer(0); g.flat(FLOOR.k(.8), hall, 0., cell=4.8); m.cflat(hall, 0.)      # the hall itself is not built: closed doors, but a floor instead of the dark layer below the houses
    BK = world(9, (224, 214, 198)); g.quad(BK, (56.2, 21, 0), (1.6, 21, 0), (1.6, 21, Z1B), (56.2, 21, Z1B), (0, -1, 0), 2.); m.cwall(29, 21.1, 0, 55, .2, Z1B); g.quad(BK, (1.6, 21, 0), (1.6, 6.1, 0), (1.6, 6.1, Z1B), (1.6, 21, Z1B), (1, 0, 0), 2.); g.quad(OAK, (56.2, 6.1, 0), (56.2, 21, 0), (56.2, 21, Z1B), (56.2, 6.1, Z1B), (-1, 0, 0), 2.); m.cwall(1.5, 13.5, 0, .2, 15, Z1B); m.cwall(56.3, 13.5, 0, .2, 15, Z1B)
    up = sbox(12.05, 2.45, 61.35, 27.0).union(sbox(1.6, 27.0, 12.05, 46)).union(sbox(61.35, 27, 69.3, 46)).difference(fan.buffer(.02)); carp = CARPET.tint(150, 70, 60); g.flat(FLOOR, up.difference(unary_union(hl)), Z1+.005, cell=2.4); g.flat(plain(0, (206, 200, 188)), up, Z2-.03, up=False, cell=2.4)
    for i in range(5): a, b = SCOR[i], SCOR[i+1]; g.quad(OAK, (*a, Z1), (*b, Z1), (*b, Z2), (*a, Z2), None, 2.); m.cwall((a[0]+b[0])/2, (a[1]+b[1])/2, Z1, hypot(b[0]-a[0], b[1]-a[1]), .3, Z2-Z1, math.atan2(b[1]-a[1], b[0]-a[0]))
    light_panels(g, 13, 3.2, 60.6, 21.4, Z2-.045); light_panels(g, 3, 7, 55.6, 20.4, Z1B-.035, 2.6, 2.2, .9, .22)
    for s in (0, 1):
        x0 = 25.2 if s == 0 else 48.1; ang = pi if s == 0 else 0.; p = g.stairs(x0, 11.8, 0, ang, 3.2, 12, Z1/24, .32, FLOOR, WPS, under=True); q = (p[0]+(-1.4 if s == 0 else 1.4), 11.8, p[2]); g.box(FLOOR, (p[0]+q[0])/2, 11.8, p[2]-.2, 1.4, 3.2, .2); m.cflat(sbox(min(p[0], q[0]), 10.2, max(p[0], q[0]), 13.4), p[2]); g.stairs(q[0], 11.8, q[2], ang, 3.2, 12, Z1/24, .32, FLOOR, WPS, under=True)
        for y in (10.25, 13.35): e = -1 if s == 0 else 1; g.railing([(x0, y), (p[0], y), (q[0], y), (q[0]+e*3.84, y)], [.1, p[2]+.05, q[2]+.05, Z1], 'glass', 1.0, pane=GT, rail=BRASS)
        h = hl[s].bounds; g.railing([(h[2], h[1]), (h[0], h[1])] if False else ([(h[0], h[1]-.05), (h[2], h[1]-.05), (h[2], h[3]+.05), (h[0], h[3]+.05)] if s == 0 else [(h[2], h[3]+.05), (h[0], h[3]+.05), (h[0], h[1]-.05), (h[2], h[1]-.05)]), Z1, 'glass', 1.05, pane=GT, rail=BRASS); g.strip(SOFF, ring(hl[s])[::-1], Z1B, Z1, True)
    for a in COLS[1:7]:
        for b in (9.0, 17.6): octo(g, m, a, b, 0, Z1B-.02, .55, plain(0, (214, 210, 200))) if not any(h.buffer(.4).contains(Point(a, b)) for h in hl) else None
        octo(g, m, a, 15.4, Z1, Z2-.03, .5, plain(0, (214, 210, 200)))
def far(m):
    g = m.group('lod', near=280); P = ROOFP; g.sweep(CONC, P, [(-1, Z2), (0, Z2), (0, Z2T), (-.3, Z2T-.1)], True, False); g.flat(SHEETL, Polygon(P).difference(fan), Z2T-.1); g.flat(SOFF, Polygon(P), Z2, up=False); g.sweep(CONC, P, [(-1, Z1B), (0, Z1B), (0, Z1), (-1, Z1)], True, False); g.flat(FLOOR, Polygon(P), Z1); g.flat(SOFF, Polygon(P), Z1B, up=False)
    for i in range(12): a, b = FAN[i], FAN[(i+1) % 12]; g.quad(STONE if i < 6 or i == 11 else CONC, (*a, Z2T-.2), (*b, Z2T-.2), (*b, ZF), (*a, ZF)); k = (36.9, 40.) if (a[1]+b[1])/2 < 50 else (36.9, 61.); g.tri(plain(1, srgb('#75716c')), (*a, ZF-.05), (*b, ZF-.05), (*k, 18.9)); c = FAN[(i+2) % 12]; k2 = (36.9, 40.) if (b[1]+c[1])/2 < 50 else (36.9, 61.); g.tri(plain(1, srgb('#75716c')), (*b, ZF-.05), (*k2, 18.9), (*k, 18.9)) if k2 != k else None
    B = NAVY.k(1.2); W_ = [(12, 27), (12, 2.4), (61.4, 2.4), (61.4, 27), (69.5, 27), (69.5, 83.9), (11.6, 83.9), (3.43, 37.83), (1.3, 27)]; g.strip(B, W_, Z1, Z2, True); g.strip(B.k(.8), [(1.3, 6), (59.9, 6)], 0, Z1B); g.strip(CONC, [(59.9, 6), (59.9, 21), (69.5, 21), (69.5, 83.9), (11.6, 83.9), (3.43, 37.83), (1.3, 26.7), (1.3, 6)], -1.6, Z1B); g.flat(PAVE, sbox(1.3, 0, 71.5, 21), 0.); g.sweep(PAVE, [(1.3, 0), (71.5, 0), (71.5, 21)], [(2.1, -1), (0, 0)], smooth=False)
    for a in COLS: g.box(CONC, a, 1.05, -1, .6, .6, 4.2, 0, 'nsew'); g.box(CONC, a, 1.05, Z1, .5, .5, 4.5, 0, 'nsew')
    for i in range(9): g.box(CONC, LA-.75, 25.9+6.84*i, -1.6, .34, .34, 10.1, 0, 'nsew')
    for i in range(27): x = 12+49.4*(i+.5)/27; g.box(BLK, 12+49.4*i/27, 2.3, Z1, .12, .1, Z2-Z1, 0, 'sew')
    for i in range(20): g.box(WPS, 69.9, 27+2.9*i, Z1, .4, .2, Z2-Z1, 0, 'nse')
def build(path=None, quiet=False):
    ox, oy = glo(36., 42.); m = Model('heichal', round(ox, 1), round(oy, 1), H0, replaces=['heichal', 'heichal_link'])
    with m.at(O[0], O[1], 0, AX): outside(m)
    save_pack(m, quiet, path); return m
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else None)
