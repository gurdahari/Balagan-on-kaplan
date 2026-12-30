"""Things that stand in the street at a rally: barriers, masts and, further down, everything of the second delivery."""
from gear import *
from stages import scaffold, block, distro, rack
# ================================================================ barriers
def barrier(K):
    """crowd barrier of the police, 2.30 x 1.10 m, 20 bars; a row has a pitch of 2.34 m"""
    W, H, y0, r = 1.15, 1.10, .17, .019; q = K.q; f = [(-.29, .012), (-.20, .085), (0, .150), (.20, .085), (.29, .012)]; K.solid(-W, 0, -.04, W, H, .04)
    if q == 0:
        c = .11; K.path('plain', [(-W, y0, 0), (-W, H-c, 0), (-W+c*.29, H-c*.29, 0), (-W+c, H, 0), (W-c, H, 0), (W-c*.29, H-c*.29, 0), (W, H-c, 0), (W, y0, 0), (-W, y0, 0)], r, GAL, 1, 6)
        for i in range(20): x = -W+(i+1)*2*W/21; K.tube('plain', (x, y0, 0), (x, H, 0), .0075, GAL, 1, 4)
        for sx in (1, -1): K.path('plain', [(sx*.78, y, z) for z, y in f], .017, GAL2, 1, 5); K.tube('plain', (sx*.78, .15, 0), (sx*.78, y0, 0), .017, GAL2, 1, 5)
        for y in (.42, .88): K.path('plain', [(W, y, 0), (W+.035, y, 0), (W+.035, y-.075, 0)], .007, STEEL, 1, 4); K.path('plain', [(-W, y-.03, .0), (-W-.032, y-.03, .018), (-W-.032, y-.03, -.018), (-W, y-.03, 0)], .006, STEEL, 1, 4)
    elif q == 1:
        for a, b in (((-W, H, 0), (W, H, 0)), ((-W, y0, 0), (W, y0, 0)), ((-W, y0, 0), (-W, H, 0)), ((W, y0, 0), (W, H, 0))): K.tube('plain', a, b, r, GAL, 1, 3)
        for i in range(20): x = -W+(i+1)*2*W/21; K.strip('plain', (x, y0, 0), (x, H, 0), .017, (1, 0, 0), GAL, 1)
        for sx in (1, -1): K.quad('plain', (sx*.78, .012, .29), (sx*.78, 0, -.29), (sx*.78, .17, -.03), (sx*.78, .17, .03), GAL2, 1)
    else:
        for y in (H, y0): K.strip('plain', (-W, y, 0), (W, y, 0), .042, (0, 1, 0), GAL, 1)
        for x in (-W, W): K.strip('plain', (x, y0, 0), (x, H, 0), .042, (1, 0, 0), GAL, 1)
        for i in range(10): x = -W+(i+.5)*2*W/10; K.strip('plain', (x, y0, 0), (x, H, 0), .034, (1, 0, 0), GAL, 1)
        for sx in (1, -1): K.quad('plain', (sx*.78, 0, .29), (sx*.78, 0, -.29), (sx*.78, .17, -.03), (sx*.78, .17, .03), GAL2, 1)
def _plastic(K, col, band):
    P = [(.25, 0), (-.25, 0), (-.25, .17), (-.135, .34), (-.105, .85), (-.07, .90), (.07, .90), (.105, .85), (.135, .34), (.25, .17)]; K.solid(-.75, 0, -.24, .75, .35, .24); K.solid(-.75, .35, -.12, .75, .9, .12)
    K.extrude('plain', P if K.q < 2 else [P[i] for i in (0, 1, 2, 3, 4, 7, 8, 9)], 1.40, lambda *a: col, 0) if False else K.extrude('plain', P if K.q < 2 else [(.25, 0), (-.25, 0), (-.13, .34), (-.09, .90), (.09, .90), (.13, .34)], 1.40, col, 0)
    if K.q < 2:
        for sx in (1, -1): K.lathe('plain', sx*.70, 0, 0, [(.115, 0), (.115, .10), (.062, .16), (.062, .76), (.05, .82), (0, .82)], 9, sh(col, .94), 0, cap=False)
        for sz in (1, -1):
            n = lambda y: .135-(y-.34)/.51*.03+.0025; K.quad('plain', *[(sz*x, y, sz*n(y)) for x, y in ((-.56, .66), (.56, .66), (.56, .80), (-.56, .80))], band, 1)
            for x in (-.33, .33): K.box('plain', x-.10, .035, sz*.2505-.0005, x+.10, .125, sz*.2505+.0005, sh(col, .16), 0, 'zZ')
    if K.q == 0:
        for sz in (1, -1):
            n = lambda y: .135-(y-.34)/.51*.03+.003
            for x in (-.42, 0, .42): K.quad('plain', *[(sz*(x+dx), y, sz*n(y)) for dx, y in ((-.15, .40), (.15, .40), (.15, .60), (-.15, .60))], sh(col, .80), 0)
        K.lathe('plain', .32, .90, 0, [(.045, 0), (.045, .018), (0, .02)], 10, BLK2, 0, cap=False); K.box('plain', -.12, .9002, -.03, .12, .9012, .03, sh(col, .5), 0, 'Y')
def barrier_plastic(K): _plastic(K, lin('#b8231d'), OFFW)
def barrier_plastic_w(K): _plastic(K, lin('#dedcd4'), RED)
# ================================================================ light mast on a trailer
def wheel(K, x, z, r=.31, w=.19):
    with K.push(x, r, z, 0, 0, -pi/2 if x > 0 else pi/2): K.lathe('plain', 0, -w/2, 0, [(r*.62, 0), (r*.95, 0), (r, .03), (r, w-.03), (r*.95, w), (r*.62, w)], 16, RUB, 0, cap=False); K.lathe('plain', 0, w/2-.03, 0, [(r*.62, -.03), (r*.62, .10), (r*.50, .07), (r*.24, .09), (r*.20, .12), (0, .125)], 12, GAL2, 2, cap=False)
def trailer(K, x0, z0, x1, z1, y=.50, bar=1.05):
    """frame with one axle, drawbar towards +Z, jockey wheel, four outriggers on jacks"""
    K.box('plain', x0, y-.10, z0, x1, y, z1, DRK, 1); wheel(K, x1+.13, (z0+z1)/2-.1); wheel(K, x0-.13, (z0+z1)/2-.1); zc = (z0+z1)/2-.1
    for sx in (1, -1):
        K.path('plain', [((x1+.13)*sx, .34+.36*math.sin(a), zc+.40*math.cos(a)) for a in np.linspace(.15, pi-.15, K.L(8, 5, 3))], .03, DRK, 1, 4) if K.q == 0 else None; K.tube('plain', (sx*.38, y-.05, z1), (sx*.03, y-.05, z1+bar), .035, DRK, 1, 6)
        for z in (z0+.08, z1-.08): X = sx*(x1+.52); K.box('plain', min(sx*x1*.5, X), y-.09, z-.035, max(sx*x1*.5, X), y-.02, z+.035, YEL, 1); K.tube('plain', (X, .02, z), (X, y+.12, z), .028, GAL, 1, 6); K.q < 2 and K.cyl('plain', X, 0, z, .11, .025, 8, GAL2, 2)
    K.box('plain', -.05, y-.09, z1+bar-.05, .05, y+.01, z1+bar+.18, BLK, 1)
    if K.q == 0: K.tube('plain', (.16, .16, z1+bar*.62), (.16, y+.32, z1+bar*.62), .024, GAL, 1, 6); K.lathe('plain', .16, .08, z1+bar*.62, [(.08, -.08), (.08, .08)], 8, RUB, 0) if False else None; wheel(K, .20, z1+bar*.62, .10, .06)
def canopy(K, x0, y0, z0, x1, y1, z1, col, name=None):
    """steel hood of a generator with doors, louvres, exhaust and control panel"""
    K.bbox('plain', x0, y0, z0, x1, y1, z1, col, 1, .04)
    if K.q == 0:
        for sx in (1, -1):
            X = (x1 if sx > 0 else x0)+sx*.004
            for a, b in ((z0+.10, (z0+z1)/2-.02), ((z0+z1)/2+.02, z1-.10)):
                for p, q in (((a, y0+.10), (b, y0+.10)), ((a, y1-.12), (b, y1-.12)), ((a, y0+.10), (a, y1-.12)), ((b, y0+.10), (b, y1-.12))): K.strip('plain', (X, p[1], p[0]), (X, q[1], q[0]), .012, (0, 1, 0) if p[1] == q[1] else (0, 0, 1), DRK, 0)
                K.box('plain', X-.01, (y0+y1)/2-.05, b-.12, X+.018, (y0+y1)/2+.05, b-.07, BLK, 1)
                for i in range(6): K.box('plain', X-.004, y0+.16+i*.045, a+.06, X+.010, y0+.175+i*.045, a+(b-a)*.55, sh(col, .45), 1, 'xXYy')
        for i in range(9): K.box('plain', x0+.14, y0+.14+i*.06, z0-.012, x1-.14, y0+.16+i*.06, z0+.002, sh(col, .4), 1, 'zYy')
        K.box('plain', x0+.18, y1-.44, z1, x0+.62, y1-.12, z1+.012, BLK2, 1); K.box('glow', x0+.24, y1-.24, z1+.0125, x0+.42, y1-.16, z1+.013, (.25, .75, .5), 0, 'Z'); [K.lathe('plain', x0+.50, y1-.20-i*.08, z1+.012, [(.018, 0), (0, .0)], 6, (RED, YEL)[i % 2], 1) for i in ()]; [K.box('plain', x0+.48+i*.045, y1-.36, z1+.012, x0+.51+i*.045, y1-.33, z1+.022, (RED, GRN, YEL)[i], 1, 'xXYyZ') for i in range(3)]
        K.path('plain', [(x1-.22, y1-.01, z0+.24), (x1-.22, y1+.16, z0+.24), (x1-.22, y1+.22, z0+.16)], .035, STEEL, 2, 8); K.path('plain', [(-.12, y1, (z0+z1)/2), (-.12, y1+.06, (z0+z1)/2), (.12, y1+.06, (z0+z1)/2), (.12, y1, (z0+z1)/2)], .014, STEEL, 2, 5)
def light_mast(K):
    """floodlight trailer: generator, telescopic mast of 9 m, four LED floods; lights to +Z"""
    trailer(K, -.62, -1.05, .62, 1.05); canopy(K, -.60, .50, -.55, .60, 1.40, .98, lin('#e2ded2')); K.solid(-.62, 0, -1.05, .62, 1.45, 1.05); mz = -.80; Y = (.50, 2.55, 4.45, 6.25, 7.85, 9.05); w = (.17, .145, .12, .095, .07)
    for i in range(5):
        K.box('plain', -w[i]/2, Y[i]-(0 if i == 0 else .35), mz-w[i]/2, w[i]/2, Y[i+1], mz+w[i]/2, GAL if i else lin('#c0341f'), 2 if i else 1, 'xXzZY')
        if K.q == 0 and i < 4: K.box('plain', -w[i]/2-.018, Y[i+1]-.12, mz-w[i]/2-.018, w[i]/2+.018, Y[i+1], mz+w[i]/2+.018, DRK, 1)
    if K.q < 2: K.solid(-.09, 0, mz-.09, .09, 9, mz+.09); K.bar('plain', (0, 1.9, mz-.09), (0, .55, -.98), .02, GAL, 1, 5); wire(K, [(.10, 1.0, mz), (.115, 4.6, mz+.02), (.09, 8.9, mz)], .012, RUB, 5)
    if K.q == 0: P = [(.13+.035*math.cos(t), 1.2+t*.052, mz+.035*math.sin(t)) for t in np.linspace(0, 10*math.tau, 61)]; K.path('plain', P, .007, RUB, 0, 3); K.lathe('plain', -.13, 1.05, mz, [(.06, -.05), (.06, .05)], 8, STEEL, 2) if False else None
    K.box('plain', -.85, 9.02, mz-.04, .85, 9.10, mz+.04, GAL2, 2)
    for i, (x, dx) in enumerate(((-.72, -.42), (-.25, -.14), (.25, .14), (.72, .42))): flood(K, (x, 9.24, mz+.10), (dx, -.52, 1), .40, .32, 'flood', cone=96)
# name, distances to which each level is drawn, extra meta
ITEMS = [('stage_a', (70, 220, 1200), {}), ('stage_b', (80, 240, 1200), {}), ('screen_tower', (45, 150, 900), {}), ('pa_tower', (45, 150, 900), {}), ('light_mast', (35, 110, 900), {}), ('barrier', (12, 42, 420), dict(pitch=2.34, dyn=1, mass=22)), ('barrier_plastic', (16, 60, 420), dict(pitch=1.44, dyn=1, mass=30)), ('barrier_plastic_w', (16, 60, 420), dict(pitch=1.44, dyn=1, mass=30))]
