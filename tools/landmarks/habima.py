"""Habima, the national theatre as it stands since 2011.  python3 habima.py [out]      -> game/assets/landmarks/habima.pack.json
Plan and heights measured by us: roof edges on the municipality's aerial photos of 2021-2026, the municipal height record (roof 27.2 m, highest point 30.4 m), the terrain
model, and a camera solved from known points of the square for the front towards the square (openings, lettering, canopy, columns to about +-0.3 m).
Building axes: u from the south-west corner along the front (0..42.6), v away from the front (0..70.1); z 0 = floor of the foyer. Interiors: habima_in.py"""
from habima_kit import *
from terrain import T
import habima_in
SW = (-705.5, -28.3); AX = rad(-13.62); W, D, H = 42.6, 70.1, 26.6; H0 = 1.52
CX, CY, R = 21.1, 10.0, 19.55                                 # glass drum of the foyer: edge of its terrace
RG = 18.3                                                     # its glass
ZS, ZT, ZL = 9.85, 10.6, 18.0                                  # underside of the big white box, terrace on the drum, ceiling of the covered terrace
ZE, UE = 4.4, 52.0                                            # terrace towards the square and its edge
def loc(x, y): dx, dy = x-SW[0], y-SW[1]; c, s = cos(AX), sin(AX); return dx*c+dy*s, -dx*s+dy*c
def glo(u, v): c, s = cos(AX), sin(AX); return SW[0]+u*c-v*s, SW[1]+u*s+v*c
def ground(u, v): x, y = glo(u, v); return T(x, y)+.14-H0
def on(r, a): return CX+r*cos(a), CY+r*sin(a)
COURSE = [7.72, 9.98, 12.24, 14.50, 16.78, 19.03, 21.29, 23.56]      # the walls are built up in courses of 2.26 m, each with a smooth band on top
PLAW = plain(0, (206, 200, 188)); BAND = plain(0, (238, 236, 230)); LINE = plain(0, (150, 148, 142))
def courses(g, a, b, z0, z1, holes=()):
    """smooth bands between the courses of a big wall, with a shadow line above; holes (s0, s1, z0, z1) stay free"""
    L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); r = (t[1], -t[0]); P = lambda s, z, d: (a[0]+t[0]*s+r[0]*d, a[1]+t[1]*s+r[1]*d, z)
    for z in COURSE:
        if not z0 < z < z1-.3: continue
        S = [(0., L)]
        for h in holes:
            if h[2]-.05 < z+.13 and z-.13 < h[3]+.05: S = [q for u, v in S for q in ((u, min(v, h[0]-.02)), (max(u, h[1]+.02), v)) if q[1]-q[0] > .05]
        for u, v in S: g.quad(BAND, P(u, z-.12, .012), P(v, z-.12, .012), P(v, z+.10, .012), P(u, z+.10, .012)); g.quad(LINE, P(u, z+.10, .013), P(v, z+.10, .013), P(v, z+.135, .013), P(u, z+.135, .013)); g.quad(LINE.k(1.2), P(u, z-.14, .013), P(v, z-.14, .013), P(v, z-.12, .013), P(u, z-.12, .013))
def weather(m):
    """rain and dust on the big white walls: soft vertical streaks below the parapet and above the ledges, a little darker near the ground"""
    r = random.Random(11); st = {}
    for n in ('shell',):
        p = m.groups[n].parts['plain']
        for i, c in enumerate(p.C):
            if c != WR.c or abs(p.N[i][2]) > .5: continue
            x, y, z = p.P[i]; k = (round((x+y*1.7)*1.1), round(p.N[i][0], 1))
            if k not in st: st[k] = r.random()
            t = st[k]; top = max(0, 1-(H-z)/7.)*(.030+.055*t*t); low = max(0, 1-(z+1.2)/3.5)*.10; f = 1-top-low-.018*(t-.5); p.C[i] = (c[0]*f, c[1]*(f-.002), c[2]*(f-.006))
# ===================================================================================================================== outside walls
def shell(m):
    g = m.group('shell', far=275); gd = m.group('trim', far=170); t = .45; hw = lambda z: z
    # ---- south: the big white face with its long window, floating over the terrace
    s0, s1, w0, w1 = 12.7, 29.2, 18.4, 23.2
    g.wall(WR, (0, 0), (W, 0), ZL, H, .5, [(s0, s1, w0, w1)], inner=WRD, reveal=WPS, top=WPS, cell=1.6); window(gd, (s0, 0), (s1, 0), w0, w1, 11, 1, .42, trans=[w0+.03, 22.0, w1-.03], lit=LITW); g.box(WPS, (s0+s1)/2, .16, w0-.08, s1-s0+.1, .66, .10); g.flat(SOFF, sbox(.45, .5, W-.45, 3.2), ZL, up=False); courses(gd, (0, 0), (W, 0), ZL, H, [(s0, s1, w0, w1)])
    # ---- the two wing walls: they carry the box down to the first floor on the street side and on the side of the square
    vw = lambda v: D-v
    g.wall(WR, (0, D), (0, 0), ZS, H, t, [(vw(14.5), vw(4.0), 14.8, 18.9), (vw(67.4), vw(57.3), 13.2, 19.7)], inner=WRD, reveal=WPS, top=WPS, bottom=WPS, cell=1.6); g.quad(WR, (0, 0, ZS), (t, 0, ZS), (t, 0, ZL), (0, 0, ZL))
    window(gd, (0, 14.5), (0, 4.0), 14.8, 18.9, 9, 1, .28, fin=1.17, dark=False); gd.quad(LITW, (.6, 14.5, 17.9), (.6, 4.0, 17.9), (.6, 4.0, 18.9), (.6, 14.5, 18.9), (-1, 0, 0)); window(gd, (0, 67.4), (0, 57.3), 13.2, 19.7, 9, 2, .28, fin=.72, lit=LITW)
    g.wall(WRT, (0, 61.4), (0, 8.7), -1.2, ZS, t, inner=WRD, reveal=WPS); g.wall(WR, (0, D), (0, 61.4), 7.0, ZS, t, inner=WRD, bottom=WPS); courses(gd, (0, D), (0, 0), ZS, H, [(vw(14.5), vw(4.0), 14.8, 18.9), (vw(67.4), vw(57.3), 13.2, 19.7), (15.5, 53.5, 7, 8)])
    # towards the square: 65 m of white wall, the lettering, one large opening with the stairs behind it
    e0, e1, k0, k1 = 29.9, 41.25, 7.84, 14.28; V1 = 64.0
    g.wall(WR, (W, 0), (W, V1), ZS, H, t, [(e0, e1, k0, k1)], inner=WRD, reveal=WPS, top=WPS, cell=1.6); g.wall(WR, (W, 12.8), (W, V1), ZE-.3, ZS, t, [(e0-12.8, e1-12.8, k0, k1), (15.0, 17.2, ZE, ZE+2.5), (31.0, 33.2, ZE, ZE+2.5)], inner=WRD, reveal=WPS, cell=1.6); g.quad(WPS, (W-t, 0, ZS), (W-t, 12.8, ZS), (W, 12.8, ZS), (W, 0, ZS), (0, 0, -1)); g.quad(WR, (W-t, 0, ZS), (W, 0, ZS), (W, 0, ZL), (W-t, 0, ZL)); g.wall(WR, (W, V1+2.4), (W, D), -1.2, H, t, inner=WRD, top=WPS)
    courses(gd, (W, 0), (W, V1), ZS, H, [(e0, e1, k0, k1), (3.9, 14.5, 19., 21.4)]); courses(gd, (W, 12.8), (W, V1), 5, ZS, [(e0-12.8, e1-12.8, k0, k1)])
    for q in (15.0, 31.0): gd.box(plain(1, (196, 198, 198)), W-.2, 12.8+q+1.1, ZE, .06, 2.16, 2.46); gd.box(DARK, W-.165, 12.8+q+1.1, ZE, .02, .03, 2.46)
    f = Frame((W, 9.15, 0), 0.); L1 = plain(1, (238, 238, 234)); L2 = plain(1, (70, 73, 77)); wide(gd, L1, f, 'הבימה', 2.14, 10.2, 19.08, .30, .05, .25, .10, L2); wide(gd, L1, f, 'התיאטרון הלאומי', .92, 10.2, 17.5, .12, .05, .19, .17, L2)
    # the opening: glass strip above, behind it a white staircase between the floors
    window(gd, (W, e0), (W, e1), 12.15, k1, 8, 1, .5, pane=glass((92, 112, 118)), dark=False); window(gd, (W, e0), (W, e1), k0, 12.15, 4, 1, .5, dark=False); g.quad(SOFF, (W-t, e0, k0), (W-t, e1, k0), (W-6, e1, k0), (W-6, e0, k0), (0, 0, 1)) if False else None
    gi = m.group('well', far=275, indoor=1.1)
    B = lambda a, b, z0, z1: gi.quad(PLAW, (W-5.5, a, z0), (W-5.5, b, z0), (W-5.5, b, z1), (W-5.5, a, z1), (1, 0, 0)); B(e0-1.5, e1+1.5, k0-.1, k1+.6); gi.flat(DECKT, sbox(W-5.5, e0-1.5, W-t+.02, e1+1.5), k0); gi.flat(SOFF, sbox(W-5.5, e0-1.5, W-t+.02, e1+1.5), k1+.6, up=False)
    gi.quad(PLAW, (W-5.5, e0-1.5, k0), (W-t, e0-1.5, k0), (W-t, e0-1.5, k1+.6), (W-5.5, e0-1.5, k1+.6), (0, 1, 0)); gi.quad(PLAW, (W-t, e1+1.5, k0), (W-5.5, e1+1.5, k0), (W-5.5, e1+1.5, k1+.6), (W-t, e1+1.5, k1+.6), (0, -1, 0))
    gi.stairs(W-4.2, e0+.2, k0, pi/2, 1.7, 18, .17, .30, WP, under=True, solid=False); gi.box(WP, W-3.1, e0+7.0, k0+2.9, 4.0, 2.4, .16); gi.stairs(W-2.1, e0+5.8, k0+3.06, -pi/2, 1.7, 18, .17, .30, WP, under=True, solid=False)
    for x, s in ((W-3.3, 1), (W-1.2, -1)):
        a, b = ((x, e0+.2, k0), (x, e0+5.6, k0+3.06)) if s > 0 else ((x, e0+5.8, k0+3.06), (x, e0+.4, k0+6.1)); q = [(a[0], a[1], a[2]+.0), (b[0], b[1], b[2]), (b[0], b[1], b[2]+1.0), (a[0], a[1], a[2]+1.0)]; gi.quad(WPS, *q); gi.quad(WPS, *[(p[0]-.08, p[1], p[2]) for p in q[::-1]]); gi.quad(WPS, q[3], q[2], (q[2][0]-.08, *q[2][1:]), (q[3][0]-.08, *q[3][1:]))
    gi.lamps([(W-3, e0+1.5+2.0*i) for i in range(5)], k1+.6, .14); gi.railing([(W-t-.25, e0), (W-t-.25, e1)], k0, 'glass', 1.05, pane=GT, rail=STEEL)
    # ---- north: old stage house, blind but for two rows of small windows; the block in front of it holds the workshops
    hn = [(W-u-.25, W-u+.25, 20.3, 21.3) for u in (40.2, 38.1, 36.2, 34.3)]+[(W-u-.25, W-u+.25, 20.3, 21.3) for u in (8.1, 6.4, 4.5, 2.6)]
    g.wall(WR, (W, D), (0, D), -1.2, H, t, hn+[(W-8.6, W-6.2, 0, 2.5)], inner=WRD, reveal=WPS, top=WPS, cell=1.6)
    for h in hn: g.quad(NAVY, (W-h[0], D-.2, h[2]), (W-h[1], D-.2, h[2]), (W-h[1], D-.2, h[3]), (W-h[0], D-.2, h[3]))
    courses(gd, (W, D), (0, D), 5, H, [(W-32.1, W-10.1, -2, 20.4), *hn]); b0, b1, bo, bz = 10.1, 32.1, 1.2, 20.2
    B = [(b1, D), (b1, D+bo), (b0, D+bo), (b0, D)]; hw = [(1.6+2.62*i, 1.6+2.62*i+1.25, 14.3, 17.9) for i in range(8)]; hd = [(6.0, 11.2, 0, 6.6), (14.2, 15.5, 0, 2.4)]
    g.wall(WR, B[0], B[1], -1.2, bz, .3, inner=False); g.wall(WR, B[1], B[2], -1.2, bz, .3, hw+hd, inner=False, reveal=WPS); g.wall(WR, B[2], B[3], -1.2, bz, .3, inner=False); g.flat(SHEETL, sbox(b0, D, b1, D+bo), bz-.3); g.sweep(WPS, B, [(0, bz), (-.3, bz), (-.3, bz-.3)], smooth=False)
    for h in hw: window(gd, (b1-h[0], D+bo), (b1-h[1], D+bo), h[2], h[3], 1, 2, .22, dark=True)
    # scenery door: folding steel leaves, lamp, bumper posts
    x0, x1 = b1-6.0, b1-11.2; y = D+bo-.22; n = 6; g1, g2 = plain(1, (98, 106, 112)), plain(1, (84, 92, 98))
    for i in range(n): a, b = lerp((x0, y), (x1, y), i/n), lerp((x0, y), (x1, y), (i+1)/n); c = (a[0]+b[0])/2; g.box(g1, c, y, 0, 5.2/n-.03, .06, 6.56); gd.box(g2, c, y+.045, .4, 5.2/n-.24, .02, 2.7); gd.box(g2, c, y+.045, 3.4, 5.2/n-.24, .02, 2.8)
    m.cwall((x0+x1)/2, y, 0, 5.2, .2, 6.6); gd.box(BLACK, 23.5, D+bo+.12, 6.95, .5, .24, .16); gd.quad(LED, (23.3, D+bo+.02, 6.94), (23.3, D+bo+.22, 6.94), (23.7, D+bo+.22, 6.94), (23.7, D+bo+.02, 6.94), (0, 0, -1))
    gd.box(g1, b1-14.85, D+bo-.2, 0, 1.26, .05, 2.36); m.cwall(b1-14.85, D+bo-.2, 0, 1.3, .16, 2.4); gd.box(g1, 7.4, D-.2, 0, 2.36, .05, 2.46); m.cwall(7.4, D-.2, 0, 2.4, .16, 2.5); gd.box(GREY, 7.4, D-.165, 0, .02, .03, 2.4)
    for x in (b1-5.7, b1-11.5): gd.cyl(plain(1, (212, 176, 40)), x, D+bo+.5, -.4, .09, 1.35, 10, solid=True)
    west(m, g, gd); loggia(m, g, gd); drum(m, g, gd); eastwing(m, g, gd); tower(m, g, gd); roofs(m, g, gd); weather(m)
def west(m, g, gd):
    """Tarsat Boulevard: long rendered block of the ground floor with show cases and staff doors, loading bay at the north corner"""
    v0, v1, o, zt = 17.4, 54.6, 1.1, 9.5; P = [(0, v1), (-o, v1), (-o, v0), (0, v0)]
    cases = [(2.0+4.05*i, 2.0+4.05*i+2.5, 1.0, 4.4) for i in range(4)]; doors = [(18.6, 20.8, -.02, 2.7), (22.4, 25.6, -.02, 3.2)]; louv = [(27.4+3.2*i, 27.4+3.2*i+2.4, 1.6, 3.9) for i in range(3)]; up = [(1.4+3.0*i, 1.4+3.0*i+1.8, 6.3, 7.8) for i in range(12)]
    g.wall(WRT, P[0], P[1], -1.2, zt, .3, inner=False); g.wall(WRT, P[1], P[2], -1.2, zt, .3, cases+doors+louv+up, inner=False, reveal=WPS); g.wall(WRT, P[2], P[3], -1.2, zt, .3, inner=False)
    g.flat(SHEETL, sbox(-o, v0, 0, v1), zt-.25); g.sweep(WPS, P, [(.05, zt-.22), (.05, zt), (-.28, zt), (-.28, zt-.25)], smooth=False); gd.sweep(world(27, (200, 200, 204)), P, [(.02, -1.2), (.02, .32), (0, .32)], smooth=False)
    q = lambda s: v1-s; X = -o
    for h in up: gd.quad(NAVY, (X+.2, q(h[0]), h[2]), (X+.2, q(h[1]), h[2]), (X+.2, q(h[1]), h[3]), (X+.2, q(h[0]), h[3]), (-1, 0, 0)); gd.box(FR, X+.17, q((h[0]+h[1])/2), h[2], .06, .05, 1.5)
    for i, h in enumerate(cases):                            # lit show cases with posters of invented plays
        c = q((h[0]+h[1])/2); poster(m, gd, Frame((X+.17, c, h[2]+.1), pi), 2.3, 3.2, 40+i); gd.glazing((X+.06, q(h[0])), (X+.06, q(h[1])), h[2], h[3], 1, 1, ALU, GG, .05, .06, solid=False)
    for h in doors:
        c = q((h[0]+h[1])/2); w = h[1]-h[0]; gd.box(plain(1, (104, 112, 118)), X+.2, c, 0, .05, w-.06, h[3]-.04); gd.box(DARK, X+.165, c, 0, .02, .03, h[3]-.04); m.cwall(X+.2, c, 0, .16, w, h[3])
        for s in (-.12, .12): gd.tube(CHROME, (X+.13, c+s, .95), (X+.13, c+s, 1.25), .015, 6)
        gd.box(WPS, X-.45, c, h[3]+.12, 1.0, w+.5, .12)
    for h in louv:
        n = 14; gd.quad(DARK, (X+.24, q(h[0]), h[2]), (X+.24, q(h[1]), h[2]), (X+.24, q(h[1]), h[3]), (X+.24, q(h[0]), h[3]), (-1, 0, 0))
        for k in range(n): z = h[2]+(k+.2)*(h[3]-h[2])/n; gd.quad(ALU, (X+.05, q(h[0]), z), (X+.05, q(h[1]), z), (X+.2, q(h[1]), z+.13), (X+.2, q(h[0]), z+.13))
    # loading bay in the north-west corner: open to the street, steel roller door at the back
    a, b, k = 61.4, D, 6.2; g.flat(SOFF, sbox(.45, a, k, b-.45), 7.0, up=False); g.quad(WRD, (k, b-.45, -1.2), (k, a, -1.2), (k, a, 7.0), (k, b-.45, 7.0)); m.cwall(k+.1, (a+b)/2, -1.2, .3, b-a, 8.2); g.quad(WRD, (0, a, -1.2), (k, a, -1.2), (k, a, 7.0), (0, a, 7.0), (0, 1, 0)); m.cwall(k/2, a-.1, -1.2, k, .3, 8.2)
    y0, y1 = a+1.2, a+6.6; gd.box(plain(1, (150, 154, 156)), k-.05, (y0+y1)/2, 0, .08, y1-y0, 4.8)
    for i in range(16): gd.box(plain(1, (134, 138, 141)), k-.10, (y0+y1)/2, .3*i+.12, .03, y1-y0, .05)
    g.flat(world(8, (186, 184, 178)), sbox(.0, a, k, b-.4), .0); m.cflat(sbox(-.3, a, k, b-.4), 0.); gd.lamps([(2.2, a+2.4), (2.2, a+6.2), (4.6, a+2.4), (4.6, a+6.2)], 7.0, .14)
    m.spot('door', -o-.6, q(19.7), 0, 0., what='stage door'); m.spot('guard', -o-1.4, q(17.6), 0, pi)
# ------------------------------------------------------------------ south: drum, terrace, covered terrace
A0, A1 = rad(-168.5), rad(-19.0)                              # glass of the drum, from the street side round the front to the white wing
LENS = (12.43, 8.83)                                         # curved wall of the upper foyer: radius, centre v
def lens_path(n=28): Rl, cv = LENS; aa = math.asin(8.75/Rl); return [(CX+.05+Rl*sin(t), cv-Rl*cos(t)) for t in [-aa+2*aa*i/n for i in range(n+1)]]
def terrace_plan(): return Point(CX, CY).buffer(R-.02, quad_segs=48).intersection(sbox(-5, -20, 60, CY)).union(sbox(.45, 3.0, W-.45, CY))
def loggia(m, g, gd):
    """covered terrace under the white face, curved wall of the upper foyer"""
    sl = terrace_plan(); P = lens_path(); seg = Polygon(P); zt = 16.9
    g.flat(DECKT, sl.difference(seg).intersection(sbox(-5, -20, 60, 3.25)), ZT); m.cflat(sl.difference(sbox(.6, 8.7, 3.2, 10.2)), ZT); g.flat(SOFF, sbox(.45, .5, W-.45, 3.2).difference(seg), ZL-.01, up=False) if False else None
    dr = Point(CX, CY).buffer(R-.1, quad_segs=48); ov = sbox(.0, 3.0, W, 14.0).difference(dr); g.flat(SOFF, ov, ZS, up=False)
    for u0, u1 in ((.45, 3.4), (38.8, W-.45)): g.quad(WPS, (u0, 3.0, ZS), (u1, 3.0, ZS), (u1, 3.0, ZT), (u0, 3.0, ZT)); rail(gd, [(u0, 3.12), (u1, 3.12)], ZT, 1.05)
    g.flat(SHEETL, seg, zt-.15); g.sweep(WPS, P, [(0, 14.8), (.20, 14.8), (.20, zt), (-.22, zt), (-.22, zt-.15)], smooth=True); g.strip(WP, P, ZT, ZT+.5, smooth=True); gd.glasswall(offset_path(P, -.12), ZT+.5, 14.8, 1.32, [13.3], FR, GG, .055, .10)
    Rl, cv = LENS; aa = math.asin(8.75/Rl)
    for i in range(1, 14): t = -aa+2*aa*i/14; g.box(WPS, CX+.05+(Rl+.10)*sin(t), cv-(Rl+.10)*cos(t), ZT, .10, .34, 4.2, t, 'nsew')
    for a, b in (((P[0][0], 3.2), (P[0][0], P[0][1])), ((P[-1][0], P[-1][1]), (P[-1][0], 3.2))): g.wall(WR, a, b, ZT, zt, .3, inner=WRD, top=WPS)
    for a, b in ((.45, P[0][0]), (P[-1][0], W-.45)):
        gd.glazing((a, 3.2), (b, 3.2), ZT, ZL, max(1, round((b-a)/1.55)), 1, FR, GG, .06, .12, trans=[ZT+.03, 13.2, ZL-.03]); gd.lamps([(a+(b-a)*(i+.5)/5, 1.8) for i in range(5)], ZL, .13)
    gd.glazing((P[0][0], 3.2), (P[-1][0], 3.2), zt, ZL, 11, 1, FR, GG, .05, .08, solid=False); 
def drum(m, g, gd):
    n = 96; a0, a1 = rad(-168.5), rad(-17.5); edge = [on(R, a0+(a1-a0)*i/n) for i in range(n+1)]; zu = 9.55
    # fascia with a rounded nose and a dark drip joint; soffit with one ring of lights
    g.sweep(WPS, edge, [(-1.30, zu), (-.10, zu), (0, zu+.10), (.03, zu+.30), (.03, ZT+.22), (-.03, ZT+.30), (-.30, ZT+.30), (-.30, ZT)], smooth=True); gd.sweep(JOINT, edge, [(.036, zu+.44), (.036, zu+.47)], smooth=True)
    gl = [on(RG, A0+(A1-A0)*i/58) for i in range(59)]; g.flat(SOFF, Polygon(edge+gl[::-1]).buffer(0), zu+.001, up=False)
    for i in range(1, 46): p = on(18.85, a0+(a1-a0)*i/46); gd.lamps([p], zu, .07, seg=6)
    # balustrade: green glass in a steel shoe, rail; second rail on raking brackets inside
    ed = offset_path(edge, -.16); gd.sweep(ALU, ed, [(.04, ZT+.30), (.04, ZT+.42), (-.04, ZT+.42), (-.04, ZT+.30)], smooth=True); gd.sweep(GT, ed, [(0, ZT+.42), (0, ZT+1.18)], smooth=True); gd.sweep(STEEL, ed, [(.03, ZT+1.18), (.03, ZT+1.23), (-.03, ZT+1.23), (-.03, ZT+1.18), (.03, ZT+1.18)], smooth=True); g.m.cquad
    for a, b in zip(ed[:-1], ed[1:]): m.cquad((*a, ZT), (*b, ZT), (*b, ZT+1.35), (*a, ZT+1.35))
    ir = offset_path(edge, -1.6)[::3]; gd.pipe(STEEL, [(*p, ZT+.98) for p in ir], .026, 6)
    for i, p in enumerate(ir): q = offset_path(edge, -1.95)[::3][i]; gd.tube(STEEL, (*q, ZT), (*p, ZT+.98), .02, 5)
    # slender white columns, glass wall behind them, plinth
    N = 29
    for i in range(N+1): p = on(R-.42, a0+(a1-a0)*(i+.5)/(N+1)); z = min(-.3, ground(*p)-.1); g.cyl(WPS, p[0], p[1], z, .155, zu-z, 14, top=False); gd.cyl(ALU, p[0], p[1], ground(*p)-.02, .19, .05, 14); m.cprism(circle(p[0], p[1], .17, 8), z, zu, False)
    doors_ = [(s, s+4) for s in (22, 33)]; L = path_len(gl)/58; skip = [(a*L, b*L, 2.55) for a, b in doors_]+[(6*L, 8*L, 2.55), (50*L, 52*L, 2.55)]
    gd.glasswall(gl, 0, zu, L, [2.55, 4.9, 7.3], FR, GG, .05, .13, skip=skip)
    for a, b in doors_+[(6, 8), (50, 52)]:
        for k in range(a, b, 2): gd.doors(gl[k], gl[k+1], 0, 2.5, FR, GG, 1, 1.25 if a in (22, 33) else 0.); gd.doors(gl[k+1], gl[k+2], 0, 2.5, FR, GG, 1, 0.)
    base = [on(R+.05, a0+(a1-a0)*i/60) for i in range(61)]; g.flat(PAVE, Polygon(base+gl[::-1]).buffer(0), .0); g.sweep(PAVE.k(.9), base, [(0, -1.2), (0, 0.)], smooth=False); m.cflat(Polygon(base+[(CX, CY)]).buffer(0), 0.)
def canopy(): return Polygon([(W, 5.6), (47.2, 5.6), (50.3, 3.4), (51.7, .4), (UE, .4), (UE, 65.6), (W, 65.6)])
def eastwing(m, g, gd):
    """low wing along the square: glazed foyer and cafe behind round columns, terrace on its roof, two white fins that sweep up to the big wall"""
    zs, ze = 3.62, ZE+1.05; E = [(51.86, .0), (UE, 3.0), (UE, 34.), (UE, 62.6), (51.75, 64.4), (50.9, 65.4), (49.9, 65.6)]
    g.sweep(WPS, E, [(-3.2, zs), (-.55, zs-.10), (-.28, zs-.06), (-.08, zs+.10), (0, zs+.36), (0, ze-.03), (-.03, ze), (-.24, ze), (-.27, ze-.03), (-.27, ZE)], smooth=True)
    for a, b in zip(E[:-1], E[1:]): m.cquad((*a, zs), (*b, zs), (*b, ze+.1), (*a, ze+.1))
    P = canopy(); g.flat(DECKT, P, ZE); m.cflat(P, ZE); g.flat(SOFF, P.intersection(sbox(W, -1, 48.9, 70)), zs, up=False); m.cflat(P, zs); gd.pipe(STEEL, [(UE-.75, 3.5, ZE+1.02), (UE-.75, 62.5, ZE+1.02)], .026, 6)
    for i in range(31): gd.tube(STEEL, (UE-.62, 4+1.95*i, ZE), (UE-.75, 4+1.95*i, ZE+1.02), .018, 5)
    # ---- fins
    A = spline([(28.4, 9.4), (36.2, 5.45), (42.3, 2.45), (46.3, 1.62), (49.4, .75), (51.86, .0)], 7); top = lambda u, T_: float(np.interp(u, *zip(*T_)))
    ta = [ZS if p[0] < W-.02 else top(p[0], [(W-.02, 11.0), (43.4, 9.9), (44.6, 8.55), (46.0, 7.2), (47.6, 6.25), (49.4, 5.75), (UE, ze)]) for p in A]
    k = next(i for i, p in enumerate(A) if p[0] >= W-.02); A = A[:k]+[(W-.02, float(np.interp(W-.02, [A[k-1][0], A[k][0]], [A[k-1][1], A[k][1]])))]*1+A[k:]; ta = ta[:k]+[11.0]+ta[k:]
    ia = vwall(g, WP, A, ta, -1.2, .30, cap=WPS); L_ = path_len(A); acc = [0]
    for q0_, q1_ in zip(A[:-1], A[1:]): acc.append(acc[-1]+hypot(q1_[0]-q0_[0], q1_[1]-q0_[1]))
    for i in range(1, int(L_/.42)): q, an = path_at(A, .42*i); h = float(np.interp(.42*i, acc, ta))-.06; o_ = (sin(an)*.008, -cos(an)*.008); c_ = (cos(an)*.012, sin(an)*.012); gd.quad(JOINT.k(1.12), (q[0]+o_[0]-c_[0], q[1]+o_[1]-c_[1], -1.), (q[0]+o_[0]+c_[0], q[1]+o_[1]+c_[1], -1.), (q[0]+o_[0]+c_[0], q[1]+o_[1]+c_[1], h), (q[0]+o_[0]-c_[0], q[1]+o_[1]-c_[1], h), (sin(an), -cos(an), 0))
    Bp = spline([(51.62, .5), (50.55, 2.9), (49.3, 4.6), (47.2, 5.62), (45.0, 5.55), (42.62, 5.35)], 6)[::-1]; tb = [top(p[0], [(W, 11.6), (43.4, 9.75), (44.4, 8.4), (45.6, 7.1), (47.2, 6.05), (49.0, 5.6), (UE, ze)]) for p in Bp]
    vwall(g, WP, Bp, tb, zs, .28, cap=WPS)
    # glass roof between the fins, three panes on white ribs
    hull = Polygon([p for p in A if p[0] >= W]+[p for p in Bp[::-1]]).buffer(-.02); hull = hull if hull.is_valid else hull.buffer(0); gz = lambda u, v: float(np.interp(u, [W, 45, 48, UE], [7.4, 5.9, 5.0, 4.9])); g.flat(GT, hull, 0, skew=gz)
    for u in (44.8, 47.1, 49.3):
        c = hull.intersection(LineString([(u, -2), (u, 9)]))
        if not c.is_empty: b = c.bounds; gd.beam(WPS, (u, b[1], gz(u, 0)-.06), (u, b[3], gz(u, 0)-.06), .10, .22)
    # ---- recess under the overhanging corner: way from the terrace into the foyer
    q0, q1 = (28.4, 9.4), (29.4, 15.2); g.wall(WR, (W-.45, 13.0), q1, ZE, ZS, .3, inner=False); g.flat(SOFF, Polygon([(42.4, 2.5), (W, 5.4), (W, 12.8), q1, q0]).buffer(0), ZS, up=False); rec = Polygon([(42.4, 2.5), (W, 5.4), (W, 12.9), q1, q0]).buffer(0); g.flat(DECKT, rec, ZE); m.cflat(rec, ZE)
    a, b = lerp(q0, (42.4, 2.45), .12), lerp(q1, (W, 12.8), .12); gd.glazing(b, a, ZE, ZS, 5, 2, FR, GG, .06, .12, trans=[ZE+.03, ZE+2.5, ZS-.03]); gd.lamps([lerp((38, 6.5), (40.5, 11.5), t_) for t_ in (0, .5, 1)], ZS, .13)
    # ---- ground floor towards the square
    e = 48.6; c0, c1 = 5.4, 65.4; gp = [(e, c0), (e, c1)]; L = c1-c0; n = 40; st = L/n; dr = [4, 5, 15, 16, 29, 30]; sk = [(i*st, (i+1)*st, 2.5) for i in dr]
    gd.glasswall([(e, c0+st*i) for i in range(n+1)], 0, zs-.02, st, [2.5], FR, GG, .055, .13, skip=sk)
    for i in dr: gd.doors((e, c0+st*i), (e, c0+st*(i+1)), 0, 2.45, FR, GG, 2, 0.)
    for i in range(20): v = 6.8+3.05*i; gl = ground(50.0, v); g.cyl(WPS, 50.0, v, min(gl, 0)-.3, .16, zs+.02-min(gl, 0)+.3, 14, top=False); gd.cyl(ALU, 50.0, v, max(gl, 0)-.01, .195, .05, 14); m.cprism(circle(50.0, v, .17, 8), -.4, zs, False)
    cw = spline([(51.7, .2), (50.7, 1.7), (49.6, 3.3), (48.9, 4.5), (48.6, 5.4)], 5); g.sweep(WP, cw, [(0, -1.2), (0, zs)], smooth=True); [m.cquad((*a, -1.2), (*b, -1.2), (*b, zs), (*a, zs)) for a, b in zip(cw[:-1], cw[1:])]
    pv = sbox(W-1, c0, UE+.1, 65.6).union(Polygon(cw+[(UE+.1, 5.4), (UE+.1, .2)])); g.flat(PAVE, pv.intersection(sbox(e, 0, 60, 70)), .0); g.quad(PAVE.k(.9), (UE+.1, .2, -1.2), (UE+.1, 65.6, -1.2), (UE+.1, 65.6, 0), (UE+.1, .2, 0)); m.cflat(pv, 0.)
    for i in range(29): gd.lamps([(49.7, 8.+2.*i)], zs, .07, seg=6)
    # ---- plant on the terrace behind a white screen
    g.box(WPS, 45.1, 53.5, ZE, .12, 21.0, 1.9, solid=True); g.box(WPS, 43.85, 42.95, ZE, 2.6, .12, 1.9, solid=True)
    for i in range(6): y = 45.2+3.1*i; gd.bevel(plain(1, (206, 208, 206)), 43.8, y, ZE+.15, 1.5, 2.2, 1.35, .04); gd.cyl(DARK, 43.8, y, ZE+1.50, .55, .04, 16); gd.cyl(plain(2, (150, 152, 152)), 43.8, y, ZE+1.54, .12, .03, 10)
    # ---- north end: blind end wall with the round stair tower
    g.wall(WR, (UE-1.9, 65.6), (W, 65.6), -1.2, zs+.02, .3, [(1.2, 2.3, 0, 2.3)], inner=WRD); gd.box(plain(1, (150, 154, 156)), UE-1.9-1.75, 65.45, 0, 1.06, .05, 2.28)
def tower(m, g, gd):
    """round stair tower at the north corner, with a narrow link that shows one window per half landing"""
    x, y, r, zt = 47.65, 66.9, 3.05, 30.2; seg = 40; g.cyl(WPS, x, y, -1.4, r, zt+1.4, seg, top=False, cell=8); g.lathe(WPS, x, y, [(r, 0), (r-.04, .05), (r-.36, .05), (r-.40, 0), (r-.40, -1.1)], seg, zt); g.flat(SHEETL, circle(x, y, r-.38, 32), zt-1.1); m.cprism(circle(x, y, r, 16), -1.4, zt)
    for z in (5.2, 9.8, 14.4, 19.0, 23.6, 28.2): gd.cyl(JOINT, x, y, z, r+.012, .022, seg, top=False)
    gd.box(plain(1, (150, 154, 156)), x+.6, y+.4, zt-1.1, .9, .9, .9); gd.tube(STEEL, (x-.9, y, zt-1.1), (x-.9, y, zt+2.6), .03, 6); gd.tube(STEEL, (x-1.2, y+.3, zt-1.1), (x-1.2, y+.3, zt+1.6), .02, 6)
    g.wall(WR, (W-.45, 64.0), (W-.45, 65.6), -1.2, 26.3, .2, inner=False); g.quad(WPS, (W, 64.0, ZE), (W-.45, 64.0, ZE), (W-.45, 64.0, H), (W, 64.0, H), (0, 1, 0)); a, b = (W-.45, 65.6), (45.05, 65.6); n = 16; hs = [(1.15, 1.90, 5.5+1.23*i, 5.5+1.23*i+1.06) for i in range(n)]; g.wall(WR, a, b, -1.2, 26.3, .25, hs, inner=False, reveal=WPS); g.wall(WR, (45.05, 68.0), (W, 68.0), -1.2, 26.3, .25, inner=False); g.flat(SHEETL, sbox(W, 65.6, 45.4, 68.0), 26.1); g.sweep(WPS, [a, b], [(0, 26.3), (-.25, 26.3), (-.25, 26.1)], smooth=False); g.sweep(WPS, [(45.05, 68.0), (W, 68.0)], [(0, 26.3), (-.25, 26.3), (-.25, 26.1)], smooth=False)
    for u in (.3, .6, .9, 2.15, 2.4, 2.65): gd.quad(LINE, (a[0]+u, 65.588, ZE), (a[0]+u+.025, 65.588, ZE), (a[0]+u+.025, 65.588, 26.2), (a[0]+u, 65.588, 26.2), (0, -1, 0))
    for h in hs: gd.quad(NAVY, (a[0]+h[0], 65.76, h[2]), (a[0]+h[1], 65.76, h[2]), (a[0]+h[1], 65.76, h[3]), (a[0]+h[0], 65.76, h[3]), (0, -1, 0)); gd.box(FR, a[0]+(h[0]+h[1])/2, 65.74, h[2], .04, .04, h[3]-h[2])
def roofs(m, g, gd):
    zr = 25.7; i = .45
    # front: standing seam roof with two sunken wells
    wells = [sbox(2.5, 8.5, 6.0, 13.0), sbox(36.5, 8.0, 41.5, 12.0)]; fr = sbox(i, .5, W-i, 16.3).difference(unary_union(wells)); g.flat(SHEET, fr, zr); m.cflat(sbox(i, .5, W-i, 16.3), zr)
    for k in range(76):
        u = .9+.555*k
        if u > W-.6: break
        for a, b in ((.6, 16.2),):
            blk = [w_.bounds for w_ in wells if w_.bounds[0]-.1 < u < w_.bounds[2]+.1]; cur = a
            for w_ in blk: gd.box(SHEET.k(1.08), u, (cur+w_[1])/2, zr, .05, w_[1]-cur, .07, faces='nsewt'); cur = w_[3]
            gd.box(SHEET.k(1.08), u, (cur+b)/2, zr, .05, b-cur, .07, faces='nsewt')
    for w_ in wells:
        b = w_.bounds; g.strip(WP, ring(w_)[::-1], zr-2.2, zr+.25, True); g.flat(GRAVELR, w_, zr-2.2); g.sweep(WPS, ring(w_), [(.12, zr), (.12, zr+.25), (0, zr+.25)], True, False); gd.bevel(plain(1, (206, 208, 206)), (b[0]+b[2])/2, (b[1]+b[3])/2, zr-2.2, 1.6, 2.2, 1.4)
    rail(gd, [(.8, 15.8), (.8, .9), (9.0, .9)], zr+.07); rail(gd, [(W-9, .9), (W-.8, .9), (W-.8, 15.8)], zr+.07)
    g.wall(WR, (W-i, 16.3), (i, 16.3), 20.0, zr+.35, .3, inner=False, solid=False, top=WPS)
    # hall: grey sheet roof with rounded corners, lower than the parapet
    hall = sbox(10.5, 16.3, 32.5, 42.3).difference(sbox(10.5, 16.3, 11.8, 17.6)); zh = 22.4; P = [(10.5, 19.0), (10.9, 17.6), (12.2, 16.6), (30.8, 16.6), (32.1, 17.6), (32.5, 19.0), (32.5, 42.3), (10.5, 42.3)]; g.prism(SHEET.k(.92), Polygon(P), 18.0, zh, bottom=False); m.cflat(Polygon(P), zh)
    for k in range(38): gd.box(SHEET, 21.5, 17.4+.66*k, zh, 21.4, .05, .06, faces='nsewt')
    for (a, b) in ((14, 24), (22, 24), (28.5, 30), (14.5, 36)): gd.bevel(plain(1, (198, 200, 198)), a, b, zh+.2, 1.8, 2.6, 1.2, .04); gd.box(ALU, a, b+2.4, zh+.35, .7, 2.2, .55)
    # side roofs: gravel, plant in the open wells
    g.flat(GRAVELR, sbox(i, 16.3, 10.5, 35.1), zr-.1); g.flat(world(8, (170, 170, 165)), sbox(i, 35.1, 12.5, 42.3), 20.6); g.strip(WRD, [(12.5, 42.3), (12.5, 35.1), (i, 35.1), (i, 42.3)], 20.6, zr-.1); g.strip(WRD, [(10.5, 35.1), (10.5, 16.3)], 18.0, zr-.1)
    g.flat(world(8, (150, 150, 146)), sbox(32.5, 16.3, W-i, 50), 19.2); g.quad(WRD, (32.5, 50, 19.2), (W-i, 50, 19.2), (W-i, 50, zr), (32.5, 50, zr), (0, -1, 0)); g.flat(world(9, (214, 212, 204)), sbox(31.4, 50, W-i, D-i).union(sbox(i, 58.7, W-i, D-i)).union(sbox(i, 42.3, 12.5, D-i)).difference(sbox(12.5, 42.5, 31.4, 58.7)), zr-.1); g.quad(WRD, (i, 42.3, 20.6), (12.5, 42.3, 20.6), (12.5, 42.3, zr-.1), (i, 42.3, zr-.1), (0, -1, 0))
    m.cflat(sbox(i, 16.3, W-i, D-i), zr-.1); r = random.Random(5)
    for k in range(5): y = 20.5+5.6*k; gd.bevel(plain(1, (196, 199, 198)), 37.4, y, 19.4, 4.2, 2.3, 2.3, .05); [gd.cyl(DARK, 37.4+q, y, 21.7, .72, .05, 18) for q in (-1.05, 1.05)]; gd.box(ALU, 34.0, y+1.0, 19.9, 1.6, .7, .6)
    for y in (18.6, 47.4): gd.pipe(plain(2, (160, 164, 166)), [(33.4, y, 20.0), (41.4, y, 20.0)], .22, 10)
    for k in range(3): gd.pipe(plain(2, (160, 164, 166)), [(33.3+.5*k, 18.5, 20.3), (33.3+.5*k, 47.5, 20.3)], .13, 8)
    for k in range(4): gd.bevel(plain(1, (206, 208, 206)), 2.6+2.6*k, 38.6, 20.75, 1.7, 2.4, 1.7, .04); gd.cyl(DARK, 2.6+2.6*k, 38.6, 22.45, .6, .04, 16)
    for k in range(3): gd.bevel(plain(1, (212, 212, 208)), 4.0, 20+5*k, zr-.1, 1.2, 1.2, .5, .03)
    # stage tower
    ts = (12.5, 42.5, 31.4, 58.7); zs = 27.7; g.strip(WR, ring(sbox(*ts)), 20.0, zs, True); g.flat(GRAVELR, sbox(ts[0]+.3, ts[1]+.3, ts[2]-.3, ts[3]-.3), zs-.35); g.sweep(WPS, ring(sbox(*ts)), [(0, zs), (-.3, zs), (-.3, zs-.35)], True, False); m.cflat(sbox(*ts), zs-.3); rail(gd, [(ts[0]+.6, ts[1]+.6), (ts[2]-.6, ts[1]+.6), (ts[2]-.6, ts[3]-.6), (ts[0]+.6, ts[3]-.6)], zs-.35, 1.1, True)
    for (a, b) in ((17, 47), (26.8, 47), (17, 54), (26.8, 54)): gd.bevel(plain(1, (206, 208, 206)), a, b, zs-.35, 2.4, 2.0, .75, .05)
    gd.box(SHEETL, 21.9, 50.6, zs-.35, 5.2, 1.2, 1.1); gd.tube(STEEL, (30.4, 43.6, zs-.35), (30.4, 43.6, zs+3.2), .035, 6)
    # small roof lights and vents on the north roofs
    for k in range(5): gd.bevel(plain(1, (222, 222, 216)), 4+7.5*k, 64.5, zr-.1, 1.5, 1.5, .4, .04); gd.quad(plain(4, (112, 132, 138)), *[(4+7.5*k+a*.6, 64.5+b*.6, zr+.305) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
# ===================================================================================================================== far version
def far(m):
    g = m.group('lod', near=275); g.prism(WR, sbox(0, 0, W, D), ZS, H, top=False, bottom=SOFF); g.flat(SHEETL, sbox(0, 0, W, D), 25.9); n = 20; ed = [on(R, rad(-168.5)+(rad(-17.5)-rad(-168.5))*i/n) for i in range(n+1)]
    g.sweep(WPS, ed, [(-1.2, 9.55), (0, 9.55), (0, ZT+.3), (-.3, ZT+.3), (-.3, ZT)]); g.flat(DECKT, Polygon(ed), ZT); gl = offset_path(ed, -1.25); g.sweep(GLN, gl, [(0, -1.2), (0, 9.55)]); g.strip(GLN, [(.5, 3.2), (W-.5, 3.2)], ZT, ZL)
    for i in range(30): p = on(R-.42, rad(-168.5)+(rad(-17.5)-rad(-168.5))*(i+.5)/30); g.box(WPS, p[0], p[1], -1.2, .3, .3, 10.8, 0, 'nsew')
    g.quad(GLN, (12.7, -.05, 18.4), (29.2, -.05, 18.4), (29.2, -.05, 23.2), (12.7, -.05, 23.2)); g.quad(GLN, (W+.05, 30, 12.2), (W+.05, 41.2, 12.2), (W+.05, 41.2, 14.2), (W+.05, 30, 14.2)); g.quad(WRD.k(.8), (W+.05, 30, 8.1), (W+.05, 41.2, 8.1), (W+.05, 41.2, 12.2), (W+.05, 30, 12.2))
    for a, b, z0, z1 in ((14.5, 4.0, 14.8, 18.9), (67.4, 57.3, 13.2, 19.7)): g.quad(GLN, (-.05, a, z0), (-.05, b, z0), (-.05, b, z1), (-.05, a, z1))
    g.quad(WR, (0, 0, ZS), (.45, 0, ZS), (.45, 0, ZL), (0, 0, ZL)); g.strip(WR, [(0, D), (0, 8.7)], -1.2, ZS); g.strip(WR, [(W, D), (0, D)], -1.2, ZS); g.prism(WR, sbox(-1.1, 17.4, 0, 54.6), -1.2, 9.5, bottom=False); g.prism(WR, sbox(10.1, D, 32.1, D+1.2), -1.2, 20.2, bottom=False); g.quad(DARK, (-.05, 69.6, 0), (-.05, 61.8, 0), (-.05, 61.8, 6.8), (-.05, 69.6, 6.8))
    g.prism(WPS, sbox(W, 0.5, UE, 65.6), 3.6, 5.45, top=DECKT); g.quad(GLN, (48.6, 5, -1.2), (48.6, 65.6, -1.2), (48.6, 65.6, 3.6), (48.6, 5, 3.6))
    for i in range(20): g.box(WPS, 50.0, 6.8+3.05*i, -1.2, .32, .32, 4.8, 0, 'nsew')
    vwall(g, WP, [(42.6, 2.4), (46.3, 1.6), (49.4, .75), (51.86, 0)], [11, 7, 5.75, 5.45], -1.2, .3, solid=False); vwall(g, WP, [(42.62, 5.35), (45, 5.5), (47.2, 5.6), (50.5, 2.9), (51.6, .5)], [11.6, 7.8, 6.05, 5.5, 5.45], 3.6, .3, solid=False)
    g.cyl(WPS, 47.65, 66.9, -1.4, 3.05, 31.6, 18, top=True); g.prism(WR, sbox(W, 65.6, 45.2, 68), -1.2, 26.3, bottom=False); g.quad(GLN, (43.32, 65.55, 5.6), (44.15, 65.55, 5.6), (44.15, 65.55, 24.8), (43.32, 65.55, 24.8)); g.prism(WR, sbox(12.5, 42.5, 31.4, 58.7), 25.9, 27.7, bottom=False)
    f = Frame((W, 9.15, 0), 0.); L1 = plain(1, (150, 152, 152)); wide(g, L1, f, 'הבימה', 2.14, 10.2, 19.08, 0, .06, .25, .10, L1); wide(g, L1, f, 'התיאטרון הלאומי', .92, 10.2, 17.5, 0, .06, .19, .17, L1)
def build(path=None, quiet=False):
    ox, oy = glo(21.3, 32.); m = Model('habima', round(ox, 1), round(oy, 1), H0, replaces=['habima'])
    with m.at(SW[0], SW[1], 0, AX): shell(m); habima_in.inside(m); far(m)
    save_pack(m, quiet, path); return m
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else None)
