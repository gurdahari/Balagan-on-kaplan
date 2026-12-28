"""Habima, the national theatre as it stands since 2011.  python3 habima.py [out]      -> game/assets/landmarks/habima.pack.json
Plan and heights measured by us on the municipality's aerial photos of 2021-2026 (roof edges lean differently every year, which gives corner positions and
heights to about +-0.4 m), the municipal height record (roof 27.2 m, highest point 30.4 m) and the terrain model. Nothing is taken from drawings or photos of others.
Building axes: u from the south-west corner along the front (0..42.6), v away from the front (0..70.1); z 0 = floor of the foyer."""
from habima_kit import *
from terrain import T
import habima_kit as K
SW = (-705.5, -28.3); AX = rad(-13.62); W, D, H = 42.6, 70.1, 24.5; H0 = 1.52
CX, CY, R = 21.1, 10.0, 19.5                                  # glass drum of the foyer
ZT = 10.3                                                     # terrace on top of the drum
ZE = 4.0; UE = 52.0                                           # raised terrace towards the square
WR = world(9, (250, 249, 244)); WRD = world(9, (226, 225, 219)); WP = plain(0, (238, 237, 232)); WPS = plain(1, (240, 239, 235)); SOFF = plain(0, (232, 231, 226)); JOINT = plain(0, (188, 186, 180))
FR = plain(2, (74, 78, 82)); ALU = plain(2, (176, 180, 184)); SHEET = plain(2, (128, 136, 140)); SHEETL = plain(0, (214, 214, 208)); GREYR = world(8, (196, 196, 190)); DARK = plain(0, (30, 32, 35)); GG = glass((168, 196, 196)); GT = glass((176, 204, 198))
def loc(x, y): dx, dy = x-SW[0], y-SW[1]; c, s = cos(AX), sin(AX); return dx*c+dy*s, -dx*s+dy*c
def glo(u, v): c, s = cos(AX), sin(AX); return SW[0]+u*c-v*s, SW[1]+u*s+v*c
def ground(u, v): x, y = glo(u, v); return T(x, y)+.14-H0
def circ_u(v, r=R): return math.sqrt(max(0, r*r-(v-CY)**2))
def joints(g, a, b, zs, us=(), z0=0., z1=1., w=.022):
    """thin expansion joints drawn on a rendered wall"""
    L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0]); P = lambda s, z: (a[0]+t[0]*s+r[0]*.02, a[1]+t[1]*s+r[1]*.02, z); n = (r[0], r[1], 0)
    for z in zs: g.quad(JOINT, P(0, z), P(L, z), P(L, z+w), P(0, z+w), n)
    for s in us: g.quad(JOINT, P(s, z0), P(s+w, z0), P(s+w, z1), P(s, z1), n)
def fins(g, a, b, z0, z1, step, w=.10, d=.34, mat=WPS, ends=True):
    L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/step)); ang = math.atan2(b[1]-a[1], b[0]-a[0])
    for i in range(0 if ends else 1, n+(1 if ends else 0)): p = lerp(a, b, i/n); g.box(mat, p[0], p[1], z0, w, d, z1-z0, ang, 'nsew')
def window(g, gl, a, b, z0, z1, nu, nv=1, rec=.32, frame=FR, pane=GG, fin=0, trans=None):
    """glass set back into a wall opening: a, b = ends of the opening on the outside face"""
    L = hypot(b[0]-a[0], b[1]-a[1]); r = ((b[1]-a[1])/L, -(b[0]-a[0])/L); A = (a[0]-r[0]*rec, a[1]-r[1]*rec); B = (b[0]-r[0]*rec, b[1]-r[1]*rec); g.glazing(A, B, z0, z1, nu, nv, frame, pane, .055, .10, solid=False, trans=trans)
    if fin: fins(g, (a[0]-r[0]*.17, a[1]-r[1]*.17), (b[0]-r[0]*.17, b[1]-r[1]*.17), z0, z1, fin, .09, .30, WPS, False)
# ===================================================================================================================== outside walls
def shell(m):
    g = m.group('shell', far=275); gd = m.group('trim', far=170); t = .45
    # ---- south: the big white face with its long window, floating over the terrace
    S = lambda u: (u, 0.); g.wall(WR, (0, 0), (W, 0), 16.5, H, .5, [(12.7, 29.2, 16.8, 21.3)], inner=WRD, reveal=WPS, top=WPS); window(gd, None, (12.7, 0), (29.2, 0), 16.8, 21.3, 11, 1, .40, trans=[16.83, 20.2, 21.27]); g.box(WPS, 20.95, .15, 16.72, 16.6, .62, .10)
    g.flat(SOFF, sbox(.45, .5, W-.45, 3.2), 16.5, up=False); joints(gd, (0, 0), (W, 0), [21.45])
    # ---- the two wing walls that carry it down to 9 m on the street side and on the square side
    vw = lambda v: D-v
    g.wall(WR, (0, D), (0, 0), 9.0, H, t, [(vw(14.5), vw(4.0), 13.8, 17.2), (vw(67.4), vw(57.3), 12.0, 18.0)], inner=WRD, reveal=WPS, top=WPS, bottom=WPS); g.quad(WR, (0, 0, 9.0), (t, 0, 9.0), (t, 0, 16.5), (0, 0, 16.5))
    window(gd, None, (0, 14.5), (0, 4.0), 13.8, 17.2, 9, 1, .28, fin=1.17); window(gd, None, (0, 67.4), (0, 57.3), 12.0, 18.0, 9, 2, .28, fin=.72)
    g.wall(WR, (0, 61.4), (0, 8.7), -1.2, 9.0, t, inner=WRD, reveal=WPS); g.wall(WR, (0, D), (0, 61.4), 6.5, 9.0, t, inner=WRD, bottom=WPS); joints(gd, (0, D), (0, 0), [9.0, 18.3])
    g.wall(WR, (W, 0), (W, D), 9.0, H, t, [(2.9, 13.2, 16.5, 22.0)], inner=WRD, reveal=WPS, top=WPS, bottom=WPS); g.quad(WR, (W-t, 0, 9.0), (W, 0, 9.0), (W, 0, 16.5), (W-t, 0, 16.5)); window(gd, None, (W, 2.9), (W, 13.2), 16.5, 22.0, 9, 2, .28, fin=.74); joints(gd, (W, 0), (W, D), [16.4], [13.2, 29.6, 45.9, 62.3], 9.0, H)
    # ---- north: old stage house, blind but for two rows of small windows; the block in front of it holds the workshops
    hn = [(W-u-.25, W-u+.25, 18.6, 19.5) for u in (40.2, 38.1, 36.2, 34.3)]+[(W-u-.25, W-u+.25, 18.6, 19.5) for u in (8.1, 6.4, 4.5, 2.6)]
    g.wall(WR, (W, D), (0, D), -1.2, H, t, hn+[(W-8.6, W-6.2, 0, 2.5)], inner=WRD, reveal=WPS, top=WPS)
    for h in hn: g.quad(plain(4, (40, 48, 54)), (W-h[0], D-.2, h[2]), (W-h[1], D-.2, h[2]), (W-h[1], D-.2, h[3]), (W-h[0], D-.2, h[3]))
    joints(gd, (W, D), (0, D), [9.0, 18.3]); b0, b1, bo = 10.1, 32.1, 1.2; bw = [(W-0+0, 0, 0, 0)][:0]
    B = [(b1, D), (b1, D+bo), (b0, D+bo), (b0, D)]; hw = [(1.6+2.62*i, 1.6+2.62*i+1.25, 13.1, 16.4) for i in range(8)]; hd = [(6.0, 11.2, 0, 6.4), (14.2, 15.5, 0, 2.4)]
    g.wall(WR, B[0], B[1], -1.2, 18.5, .3, inner=False); g.wall(WR, B[1], B[2], -1.2, 18.5, .3, hw+hd, inner=False, reveal=WPS); g.wall(WR, B[2], B[3], -1.2, 18.5, .3, inner=False); g.flat(SHEETL, sbox(b0, D, b1, D+bo), 18.2); g.sweep(WPS, B, [(0, 18.5), (-.3, 18.5), (-.3, 18.2)], smooth=False)
    for h in hw: window(gd, None, (b1-h[0], D+bo), (b1-h[1], D+bo), h[2], h[3], 1, 2, .22)
    # scenery door: folding steel leaves, lamp, bumper posts
    x0, x1 = b1-6.0, b1-11.2; y = D+bo-.22; n = 6
    for i in range(n): a, b = lerp((x0, y), (x1, y), i/n), lerp((x0, y), (x1, y), (i+1)/n); g.box(plain(1, (98, 106, 112)), (a[0]+b[0])/2, y, 0, 5.2/n-.03, .06, 6.36); gd.box(plain(1, (84, 92, 98)), (a[0]+b[0])/2, y+.045, .4, 5.2/n-.24, .02, 2.6); gd.box(plain(1, (84, 92, 98)), (a[0]+b[0])/2, y+.045, 3.3, 5.2/n-.24, .02, 2.7)
    m.cwall((x0+x1)/2, y, 0, 5.2, .2, 6.4); gd.box(BLACK, 23.5, D+bo+.12, 6.75, .5, .24, .16); gd.quad(LED, (23.7, D+bo+.02, 6.74), (23.7, D+bo+.22, 6.74), (23.3, D+bo+.22, 6.74), (23.3, D+bo+.02, 6.74))
    gd.box(plain(1, (92, 100, 106)), b1-14.85, D+bo-.2, 0, 1.26, .05, 2.36); m.cwall(b1-14.85, D+bo-.2, 0, 1.3, .16, 2.4); gd.box(plain(1, (92, 100, 106)), 7.4, D-.2, 0, 2.36, .05, 2.46); m.cwall(7.4, D-.2, 0, 2.4, .16, 2.5); gd.box(GREY, 7.4, D-.165, 0, .02, .03, 2.4)
    for x in (b1-5.7, b1-11.5): gd.cyl(plain(1, (212, 176, 40)), x, D+bo+.5, -.4, .09, 1.35, 10, solid=True)
    west(m, g, gd); loggia(m, g, gd)
def west(m, g, gd):
    """Tarsat Boulevard: long rendered block of the ground floor with show windows and staff doors, loading bay at the north corner"""
    v0, v1, o, zt = 17.4, 54.6, 1.1, 8.8; P = [(0, v1), (-o, v1), (-o, v0), (0, v0)]; L = v1-v0
    cases = [(2.0+4.05*i, 2.0+4.05*i+2.5, 1.0, 4.4) for i in range(4)]; doors = [(18.6, 20.8, -.02, 2.7), (22.4, 25.6, -.02, 3.2)]; louv = [(27.4+3.2*i, 27.4+3.2*i+2.4, 1.6, 3.9) for i in range(3)]; up = [(1.4+3.0*i, 1.4+3.0*i+1.8, 5.9, 7.3) for i in range(12)]
    g.wall(WR, P[0], P[1], -1.2, zt, .3, inner=False); g.wall(WR, P[1], P[2], -1.2, zt, .3, cases+doors+louv+up, inner=False, reveal=WPS); g.wall(WR, P[2], P[3], -1.2, zt, .3, inner=False)
    g.flat(SHEETL, sbox(-o, v0, 0, v1), zt-.25); g.sweep(WPS, P, [(.05, zt-.22), (.05, zt), (-.28, zt), (-.28, zt-.25)], smooth=False); gd.sweep(world(27, (200, 200, 204)), P, [(.02, -1.2), (.02, .32), (0, .32)], smooth=False)
    q = lambda s: v1-s; X = -o
    for h in up: gd.quad(plain(4, (46, 56, 62)), (X+.2, q(h[0]), h[2]), (X+.2, q(h[1]), h[2]), (X+.2, q(h[1]), h[3]), (X+.2, q(h[0]), h[3]), (-1, 0, 0)); c = q((h[0]+h[1])/2); gd.box(FR, X+.17, c, h[2], .06, .05, 1.4)
    for i, h in enumerate(cases):                            # lit show cases with posters of invented plays
        c = q((h[0]+h[1])/2); poster(m, gd, Frame((X+.17, c, h[2]+.1), pi), 2.3, 3.2, 40+i); gd.glazing((X+.06, q(h[0])), (X+.06, q(h[1])), h[2], h[3], 1, 1, ALU, GG, .05, .06, solid=False)
    for h in doors:
        c = q((h[0]+h[1])/2); w = h[1]-h[0]; gd.box(plain(1, (104, 112, 118)), X+.2, c, 0, .05, w-.06, h[3]-.04); gd.box(DARK, X+.165, c, 0, .02, .03, h[3]-.04); m.cwall(X+.2, c, 0, .16, w, h[3])
        for s in (-.12, .12): gd.tube(CHROME, (X+.13, c+s, .95), (X+.13, c+s, 1.25), .015, 6)
        gd.box(WPS, X-.45, c, h[3]+.12, 1.0, w+.5, .12)
    for h in louv:
        n = 14; gd.quad(DARK, (X+.24, q(h[0]), h[2]), (X+.24, q(h[1]), h[2]), (X+.24, q(h[1]), h[3]), (X+.24, q(h[0]), h[3]), (-1, 0, 0))
        for k in range(n): z = h[2]+(k+.2)*(h[3]-h[2])/n; gd.quad(ALU, (X+.05, q(h[0]), z), (X+.05, q(h[1]), z), (X+.2, q(h[1]), z+.13), (X+.2, q(h[0]), z+.13))
    # loading bay in the north-west corner: open on two sides, steel roller door at the back
    a, b = 61.4, D; k = 6.2; g.flat(SOFF, sbox(.45, a, k, b-.45), 6.5, up=False); g.wall(WR, (.45, a), (k, a), -1.2, 6.5, .3, inner=False) if False else None
    g.quad(WRD, (k, b-.45, -1.2), (k, a, -1.2), (k, a, 6.5), (k, b-.45, 6.5)); m.cwall(k+.1, (a+b)/2, -1.2, .3, b-a, 7.7); g.quad(WRD, (k, a, -1.2), (.0, a, -1.2), (.0, a, 6.5), (k, a, 6.5)); m.cwall(k/2, a-.1, -1.2, k, .3, 7.7)
    y0, y1 = a+1.2, a+6.6; gd.box(plain(1, (150, 154, 156)), k-.05, (y0+y1)/2, 0, .08, y1-y0, 4.6)
    for i in range(15): gd.box(plain(1, (134, 138, 141)), k-.10, (y0+y1)/2, .3*i+.12, .03, y1-y0, .05)
    g.flat(world(8, (186, 184, 178)), sbox(.0, a, k, b-.4), .0); m.cflat(sbox(-.3, a, k, b-.4), 0.); gd.lamps([(2.2, a+2.4), (2.2, a+6.2), (4.6, a+2.4), (4.6, a+6.2)], 6.5, .14)
    m.spot('door', -o-.6, q(19.7), 0, 0., what='stage door'); m.spot('guard', -o-1.4, q(17.6), 0, pi)
def poster(m, g, f, w, h, seed, lit=True):
    """flat original colour composition: abstract shapes, one line of plain lettering now and then"""
    r = random.Random(seed*7919); pal = [((196, 62, 48), (244, 226, 196), (34, 38, 52)), ((36, 74, 110), (236, 190, 92), (240, 238, 228)), ((232, 178, 60), (44, 44, 48), (214, 84, 52)), ((58, 104, 92), (238, 228, 204), (206, 92, 74)), ((92, 58, 104), (240, 204, 120), (232, 232, 236)), ((228, 222, 210), (180, 44, 56), (28, 30, 36))][seed % 6]
    mt = (lambda c: glow(tuple(v*.62 for v in c))) if lit else (lambda c: plain(1, c)); B = sbox(-w/2, 0, w/2, h); g.fpoly(mt(pal[0]), f, B, 0.); k = seed % 5; d = .012; full = B.buffer(-.0001)
    if k == 0:
        for i in range(3): g.fpoly(mt(pal[1] if i % 2 == 0 else pal[2]), f, Point(w*(-.18+.2*i), h*(.62-.13*i)).buffer(w*(.30-.05*i), quad_segs=10).intersection(full), d*(i+1))
    elif k == 1:
        for i in range(5): x = -w/2+w*i/5; g.fpoly(mt(pal[1+(i % 2)]), f, Polygon([(x+.02, h*.18), (x+w*.13, h*.18), (x+w*(.06+.10*r.random()), h*(.5+.4*r.random()))]), d)
        g.fpoly(mt(pal[2]), f, Point(w*.2, h*.78).buffer(w*.11, quad_segs=8), d*2)
    elif k == 2:
        g.fpoly(mt(pal[1]), f, Polygon([(-w*.36, h*.2), (w*.36, h*.2), (0, h*.86)]), d); g.fpoly(mt(pal[2]), f, Polygon([(-w*.17, h*.2), (w*.17, h*.2), (0, h*.52)]), d*2); g.fpoly(mt(pal[0]), f, Point(0, h*.62).buffer(w*.055, quad_segs=6), d*2)
    elif k == 3:
        for i in range(6): g.fpoly(mt(pal[1+(i % 2)]), f, sbox(-w*.4+w*.05*i, h*(.2+.1*i), w*.12+w*.05*i, h*(.265+.1*i)), d)
    else:
        P = [(-w*.30, h*.2), (-w*.04, h*.2), (-w*.02, h*.5), (-w*.10, h*.66), (-w*.24, h*.66), (-w*.32, h*.5)]; g.fpoly(mt(pal[1]), f, Polygon(P), d); g.fpoly(mt(pal[1]), f, Point(-w*.17, h*.74).buffer(w*.075, quad_segs=8), d); g.fpoly(mt(pal[2]), f, Polygon([(w*.05, h*.2), (w*.34, h*.2), (w*.30, h*.84), (w*.12, h*.70)]), d)
    for i in range(2): g.fpoly(mt(pal[2] if k != 3 else pal[1]), f, sbox(-w*.4, h*(.10-.045*i), w*(.4-.25*i), h*(.125-.045*i)), d)
def loggia(m, g, gd):
    """covered terrace under the white face, curved wall of the upper foyer"""
    sl = Point(CX, CY).buffer(R+.35, quad_segs=48).intersection(sbox(-5, -20, 60, 9.0)).union(sbox(.45, 3.0, W-.45, 9.0)); Rl, cv = 12.43, 8.83; aa = math.asin(8.75/Rl); arcp = [(CX+.05+Rl*sin(t), cv-Rl*cos(t)) for t in [(-aa+2*aa*i/28) for i in range(29)]]
    g.flat(world(4, (214, 208, 198)), sl.difference(Polygon(arcp).buffer(0)).intersection(sbox(-5, -20, 60, 3.25)), ZT); m.cflat(sl, ZT)
    seg = Polygon(arcp); g.flat(SHEETL, seg, 15.95); g.sweep(WPS, arcp, [(0, 14.0), (.18, 14.0), (.18, 16.1), (-.22, 16.1), (-.22, 15.95)], smooth=True); g.strip(WP, arcp, ZT, ZT+.55, smooth=True); gd.glasswall(offset_path(arcp, -.12), ZT+.55, 14.0, 1.32, [12.6], FR, GG, .055, .10)
    for i in range(29):
        t = -aa+2*aa*(i+.0)/28
        if i % 2 == 0: g.box(WPS, CX+.05+(Rl+.10)*sin(t), cv-(Rl+.10)*cos(t), ZT, .10, .36, 3.7, t, 'nsew')
    for u, (a, b) in ((arcp[0][0], ((arcp[0][0], 3.2), (arcp[0][0], 0.))), (arcp[-1][0], ((arcp[-1][0], 0.), (arcp[-1][0], 3.2)))): g.wall(WR, a, b, ZT, 16.5, .3, inner=False)
    for a, b in ((.45, arcp[0][0]), (arcp[-1][0], W-.45)):
        gd.glazing((a, 3.2), (b, 3.2), ZT, 16.5, max(1, round((b-a)/1.55)), 1, FR, GG, .06, .12, trans=[ZT+.03, 12.75, 16.47]); gd.lamps([(a+(b-a)*(i+.5)/5, 1.8) for i in range(5)], 16.5, .13)
