"""Rally stages, street screen and sound tower of the event kit."""
from gear import *
def arcfn(half, spring, apex): r = apex-spring; R = (half*half+r*r)/(2*r); return lambda x: apex-R+math.sqrt(max(0, R*R-x*x))
def sidecloth(K, x, z0, z1, y0, y1, out, **k):
    """hanging cloth on a side: out = +1 looks towards +X"""
    with K.push(x, 0, (z0+z1)/2, out*pi/2): L = (z1-z0)/2; drape(K, -L, y0, L, y1, 0, **k)
def rack(K, x, y, z, yaw=0., h=1.0, n=7):
    """amplifier or dimmer rack: case without its lid, front with units, handles and small lights"""
    with K.push(x, y, z, yaw):
        case(K, 0, 0, 0, .62, h, .70, solid=True)
        for i in range(n):
            a = .13+.04+i*(h-.08)/n; b = a+(h-.08)/n-.008; K.box('plain', -.27, a, .355, .27, b, .368, (DRK, BLK2, MID)[i % 3], 1, 'xXYyZ' if K.q == 0 else 'Z')
            if K.q == 0:
                for sx in (1, -1): K.tube('plain', (sx*.235, a+.02, .385), (sx*.235, b-.02, .385), .006, GAL, 2, 4)
                for j in range(4): K.box('glow', -.15+j*.03, (a+b)/2-.004, .369, -.14+j*.03, (a+b)/2+.004, .371, ((.1, 1., .3), (.1, .5, 1.), (.1, 1., .3), (1., .5, .1))[(i+j) % 4], 0, 'Z')
def distro(K, x, y, z, yaw=0.):
    """power distribution box with round sockets and thick cables"""
    with K.push(x, y, z, yaw):
        K.bbox('plain', -.35, .06, -.22, .35, .78, .20, lin('#c9541c'), 1, .02); K.box('plain', -.37, 0, -.24, .37, .06, .22, DRK, 1)
        if K.q == 0:
            for i in range(4):
                for j in range(2):
                    with K.aim((-.24+i*.16, .24+j*.2, .20), (0, .3, 1)): K.lathe('plain', 0, 0, 0, [(.055, -.02), (.055, .03), (.06, .032), (.06, .05), (0, .052)], 9, (RED, BLU)[j], 1, cap=False)
            K.box('plain', -.28, .60, .201, .28, .72, .206, DRK, 4, 'Z')
        K.solid(-.35, 0, -.22, .35, .78, .22)
def bottle(K, x, y, z): K.lathe('plain', x, y, z, [(.031, 0), (.033, .02), (.033, .14), (.014, .185), (.014, .205)], 7, lin('#a9c4cf'), 4)
def cableramp(K, a, b, col=YEL, solid=True):
    """rubber cable protector with a hinged coloured lid from a to b (x, y, z)"""
    L = math.dist(a, b); n = max(1, round(L/.9)); w = L/n; yaw = math.atan2(-(b[2]-a[2]), b[0]-a[0])
    with K.push(*a, yaw):
        for i in range(n):
            x0, x1 = i*w+.004, (i+1)*w-.004; P = [(-.30, 0), (-.13, .062), (.13, .062), (.30, 0)]
            for (z0, y0), (z1, y1) in zip(P, P[1:]): K.quad('plain', (x0, y1, z1), (x1, y1, z1), (x1, y0, z0), (x0, y0, z0), BLK, 0) if K.q == 0 or i == 0 or True else None
            K.box('plain', x0+.01, .055, -.115, x1-.01, .068, .115, col, 1, 'xXzZY')
            for x in (x0, x1): K.poly3('plain', [(x, 0, .30), (x, 0, -.30), (x, .062, -.13), (x, .062, .13)], BLK, 0)
            if K.q == 0:
                for k in range(5): xx = x0+.10+k*(w-.2)/4; [K.box('plain', xx-.05, .034, sz*.21-.012, xx+.05, .043, sz*.21+.012, DRK, 0, 'xXYzZ') for sz in (1, -1)]
        if solid: K.solid(0, 0, -.22, L, .06, .22)
def truckrow(K, xs, f):
    for x in xs: f(x)
# ================================================================ stage a: 14 x 10 m, curved black roof
def stage_a(K):
    D, X, Z = 1.70, 7., 5.; q0 = K.q == 0; arch = arcfn(7.45, 6.30, 8.20); AZ = (4.8, 1.6, -1.6, -4.8)
    # ---- platform
    deckplates(K, -X, -Z, X, Z, D); K.solid(-X, 0, -Z, X, D, Z)
    if K.q < 2: legs(K, [-6.9+i*1.971 for i in range(8)], (-4.9, -3.0), D-.09); K.box('plain', -X+.1, .0, -2.4, X-.1, D-.1, -2.38, CLOTH, 0, 'z')
    K.picture('print', 'skirt', -X, .05, X, D-.10, Z+.035, .018, 40, 3, CLOTH)
    for sx in (1, -1): sidecloth(K, sx*(X+.03), -Z, Z, .03, D-.06, sx, fold=.03)
    if q0:
        for x in [-X+.25+i*(2*X-.5)/14 for i in range(15)]: K.disc('plain', (x, D-.17, Z+.062), (0, 0, 1), .018, ALU, 2, 6)
    # ---- roof
    for sx in (1, -1):
        for z in (4.8, -4.8): tower(K, sx*7.45, z, 6.35, .34); K.solid(sx*7.45-.32, 0, z-.32, sx*7.45+.32, 6.3, z+.32)
        tower(K, sx*7.45, 0, 6.10, .30); K.solid(sx*7.45-.3, 0, -.3, sx*7.45+.3, 6, .3); truss(K, (sx*7.45, 6.26, -4.6), (sx*7.45, 6.26, 4.6), .30, side=(1, 0, 0))
    for z in AZ: trusspath(K, [(x, arch(x), z) for x in np.linspace(-7.45, 7.45, K.L(15, 11, 7))], .30, side=(0, 0, 1))
    if K.q < 2:
        for x in (-6, -4, -2, 0, 2, 4, 6): K.bar('plain', (x, arch(x)+.15, -5.0), (x, arch(x)+.15, 5.05), .03, BLK, 1, 6)
    cc = lin('#3b3d42'); bz = (6.2, 4.8, 1.6, -1.6, -4.8, -5.5)
    def can(u, v):
        x = -8.15+16.3*u; z = 6.25-11.8*v; s_ = min(abs(z-a) for a in AZ); return (x, arch(x)+.215-.035*min(1, s_/1.6)**2*3-(.22*((z-4.8)/1.45)**2 if z > 4.8 else 0), z)
    K.sheet('plain', can, 30, 18, lambda u, v: sh(cc, .86+.14*math.sin(v*36)), 1)
    E_ = [can(i/24, 0) for i in range(25)]; K.path('plain', E_, .035, ALU, 1, 6); K.path('plain', [can(i/24, 1) for i in range(25)], .03, ALU, 1, 5) if K.q < 2 else None
    for u in (0, 1): K.path('plain', [can(u, j/6) for j in range(7)], .03, ALU, 1, 5) if K.q < 2 else None
    K.sheet('plain', lambda u, v: tuple(np.array(can(u, 0))+(0, -.42*(1-v)-.03, .012*math.sin(u*90))), 48, 1, BLK2, 1)         # front valance
    K.sheet('plain', lambda u, v: (-7.4+14.8*u, 6.05+(arch(-7.4+14.8*u)+.1-6.05)*v, -4.98), 14, 2, CLOTH, 0)                        # closes the back under the arch
    # ---- lamps' trusses
    truss(K, (-7.25, 6.12, 4.25), (7.25, 6.12, 4.25), .30); truss(K, (-7.25, 6.42, .60), (7.25, 6.42, .60), .30); truss(K, (-5.35, 6.93, -3.95), (5.35, 6.93, -3.95), .29)
    for i, x in enumerate((-6.3, -4.5, -2.7, 2.7, 4.5, 6.3)): par(K, (x, 5.95, 4.25), (-x*.06, -1, -.95), col=(WARM, COOL)[i % 2])
    for x, tx in ((-3.55, 0), (-.9, 0), (.9, 0), (3.55, 0)): profile(K, (x, 5.96, 4.28), (tx-x, -3.05, -1.55), cone=15)
    for x in (-5.4, 5.4): blinder(K, (x, 5.97, 4.36), (x*.03, -.42, 1), (2, 2))
    for i, x in enumerate((-6.2, -3.7, -1.25, 1.25, 3.7, 6.2)): movinghead(K, (x, 6.25, .60), (x*.05, -.62, .78), col=((.45, .65, 1.), (1., .95, .9))[i % 2])
    for sx in (1, -1):                                                              # lamp columns beside the screen
        truss(K, (sx*4.98, D+.02, -3.95), (sx*4.98, 6.78, -3.95), .29, side=(1, 0, 0)); K.box('plain', sx*4.98-.3, D+.002, -4.2, sx*4.98+.3, D+.02, -3.7, DRK, 1); K.solid(sx*4.98-.16, D, -4.12, sx*4.98+.16, 6.7, -3.78)
        for i, y in enumerate((3.35, 4.45, 5.55, 6.60)): K.bar('plain', (sx*4.98, y, -3.80), (sx*4.98, y, -3.50), .022, BLK, 1, 6); movinghead(K, (sx*4.98, y-.02, -3.52), (sx*(.06+.10*i), .10+.10*i, 1), col=(.5, .7, 1.), scale=.86)
    for i, x in enumerate((-4.1, -2.0, .55, 4.45)): movinghead(K, (x, D, -3.45), (x*.10, 1, .42), 1, col=(.6, .75, 1.), scale=.9)
    # ---- screen
    K.picture('screen', 'main', -4.5, 2.2, 4.5, 6.7, -3.92); ledback(K, -4.5, 2.2, 4.5, 6.7, -3.92); K.solid(-4.52, 2.1, -4.1, 4.52, 6.8, -3.9)
    K.sheet('plain', lambda u, v: (-4.9+9.8*u, D+.01+.55*v, -4.02), 20, 1, CLOTH, 0)
    if q0:
        for x in (-3.75, -2.25, -.75, .75, 2.25, 3.75): K.box('plain', x-.03, 6.70, -4.0, x+.03, 6.80, -3.93, GAL2, 2)
        for x in (-2.9, 2.9): K.bbox('plain', x-.10, 7.06, -4.06, x+.10, 7.26, -3.84, BLK2, 1, .02)
    # ---- back wall beside the screen with a passage on each side
    for sx in (1, -1):
        a, b = sorted((sx*5.18, sx*5.42)); drape(K, a, D+.01, b, 6.72, -4.05, fold=.04); a, b = sorted((sx*6.68, sx*7.12)); drape(K, a, D+.01, b, 6.2, -4.05, fold=.04); a, b = sorted((sx*5.42, sx*6.68)); drape(K, a, D+2.35, b, 6.55, -4.05, fold=.04)
        sidecloth(K, sx*7.20, -4.9, 1.45, D-.02, 6.12, -sx, fold=.06, pitch=.42); K.solid(sx*7.20-.04, D, -4.95, sx*7.20+.04, 4, 1.45)
        # stairs, railings
        stairs(K, sx*6.05, D, -Z, 1.15, pi); s_ = (sx*5.42, sx*6.70); railing(K, (sx*6.95, D, -Z+.05), (sx*6.95, D, 1.5)); K.solid(sx*5.18-.02, D, -4.10, sx*5.42+.02, D+2.4, -4.0) if sx > 0 else K.solid(-5.44, D, -4.10, -5.16, D+2.4, -4.0)
    railing(K, (-5.35, D, -Z+.04), (5.35, D, -Z+.04))
    # ---- sound: wings with black mesh, banner, line array, bass boxes
    for sx in (1, -1):
        x0, x1 = sorted((sx*8.25, sx*10.82)); xm = sx*9.535; scaffold(K, (x0, x1), (2.55, 4.62), 6.35, diag=('back',), rail=True)
        drape(K, x0+.03, 3.72, x1-.03, 6.2, 4.70, col=lin('#1d1d20'), fold=.02, pitch=.6); sidecloth(K, sx*10.89, 2.55, 4.62, .25, 6.2, sx, col=lin('#1d1d20'), fold=.02, pitch=.6); sidecloth(K, sx*8.18, 2.55, 4.62, .25, 6.2, -sx, col=lin('#1d1d20'), fold=.02, pitch=.6)
        K.picture('print', 'wingL' if sx < 0 else 'wingR', x0+.02, 1.20, x1-.02, 3.68, 4.72, .02, 8, 6, CLOTH, seed=4+sx); K.solid(x0-.06, 0, 2.5, x1+.06, 6.3, 4.74)
        truss(K, (xm, 6.60, 2.35), (xm, 6.60, 5.75), .25); K.box('plain', x0, 6.35, 2.55, x1, 6.40, 2.65, GAL, 1); K.box('plain', x0, 6.35, 4.52, x1, 6.40, 4.62, GAL, 1)
        array(K, (xm, 5.78, 5.42), 8, yaw=-sx*.10, top=6.5)
        for dx in (-.575, .575):
            for j in (0, 1): sub(K, xm+dx, j*.565, 5.32)
        for dx in (-.8, .8): block(K, xm+dx, .02, 2.95, 1.1, .45, .55)
        if K.q < 2: wire(K, [(xm+.3*sx, 6.5, 4.4), (sx*8.36, 6.0, 4.55), (sx*8.36, .3, 4.5), (sx*7.95, .03, 3.4), (sx*7.75, .03, -4.9), (sx*5.0, .03, -7.6)], .022, RUB, 5)
        flood(K, (x1 if sx > 0 else x0, 6.42, 2.75), (sx*.35, -.8, -.7), .30, .22, 'work', cone=100)
    for x in (-5.3, -2.0, 2.0, 5.3): fill(K, x, D, 4.80)
    # ---- header, lectern, floor monitors
    K.picture('print', 'header', -4., 6.45, 4., 7.25, 4.47, .012, 20, 2, CLOTH)
    lectern(K, 0, D, 3.62); K.spot('speaker', 0, D, 3.05, 0.); wedge(K, -1.15, D, 3.75, pi-.32); wedge(K, 1.15, D, 3.75, pi+.32); wedge(K, 2.55, D, 2.55, pi); wedge(K, 4.35, D, 2.40, pi+.1)
    micstand(K, -2.35, D, 3.15, pi, 1.50); K.spot('host', -2.35, D, 2.70, 0.)
    K.box('plain', -5.55, D+.002, 2.95, -4.35, D+.28, 4.15, BLK, 1); K.box('plain', -5.55, D+.281, 2.95, -4.35, D+.284, 4.15, lin('#2c2c30'), 0, 'Y') if q0 else None; K.solid(-5.55, D, 2.95, -4.35, D+.28, 4.15); K.spot('interpreter', -4.95, D+.28, 3.55, .12)
    # ---- the band
    B = D+.40; deckplates(K, 1.75, -3.45, 4.15, -1.05, B, 1.2, 1.2, f='xXzZ'); K.box('plain', 1.77, D+.002, -3.43, 4.13, B-.08, -1.07, CLOTH, 0, 'xXzZ'); K.solid(1.75, D, -3.45, 4.15, B, -1.05); drumkit(K, 2.95, B, -2.05); K.spot('band', 2.95, B, -2.62, 0., role='drums')
    amp(K, 4.86, D, -2.75, -.22); amp(K, 4.90, D, -1.55, -.30, (.66, .52, .28), False, lin('#6b5b3f')); amp(K, 1.05, D, -2.85, .10, (.62, 1.0, .42)); keyboard(K, -.35, D, -1.65, .28); K.spot('band', -.53, D, -2.28, .28, role='keys')
    guitar(K, 4.62, D, -.55, -.4); guitar(K, 1.32, D, -1.55, .3, lin('#26262a'), True); micstand(K, 2.55, D, 1.75, pi, 1.52, 1., 'tri'); micstand(K, 4.35, D, 1.55, pi+.1, 1.55, 1., 'tri'); K.spot('band', 2.55, D, 1.05, 0., role='voice'); K.spot('band', 4.35, D, .85, 0., role='guitar')
    if q0:
        for x, z in ((-1.9, 2.4), (.62, -1.2), (3.55, 1.2), (4.95, 1.0)): bottle(K, x, D, z)
        for a, b in (((-1.15, 3.95), (-1.6, -3.2)), ((1.15, 3.95), (-1.5, -3.25)), ((2.55, 2.85), (1.5, -.6)), ((4.35, 2.70), (4.4, -.9)), ((0, 3.45), (-1.7, -3.1))): wire(K, [(a[0], D+.012, a[1]), (a[0]*.7+b[0]*.3, D+.012, a[1]-.8), (b[0], D+.012, b[1])], .008, RUB, 4)
        case(K, -3.3, D, -3.3, .8, .55, .5, .1); case(K, -6.55, D, -.3, .6, .9, .6, 0); rack(K, -6.5, D, -1.3, pi/2, .8, 6)
        for sx in (1, -1): K.box('plain', sx*4.4-.03, D+.001, -2, sx*4.4+.03, D+.004, -1.9, OFFW, 0, 'Y')
    # ---- pit
    W = 10.9; pitfence(K, (-W, 8.3), (W, 8.3)); pitfence(K, (W, 8.3), (W, 5.9)); pitfence(K, (-W, 6.9), (-W, 8.3))
    for x in (-6.6, -2.3, 2.3, 6.6): K.spot('guard', x, 0, 7.25, 0.)
    for x in (-4.9, -3.5, -1.3, 1.1, 3.4, 4.8): K.spot('photographer', x, 0, 6.35, pi)
    cableramp(K, (-7.6, 0, 6.0), (-7.6, 0, 8.2)) if K.q < 2 else None
    # ---- behind the stage
    if K.q < 2:
        for x, z, w, h, d, yw, c in ((-3.9, -7.1, 1.2, .75, .6, .05, 0), (-2.5, -7.0, 1.2, .75, .6, 0, 1), (-3.2, -8.3, 1.8, .6, .7, .1, 0), (-1.0, -7.2, .8, 1.0, .7, -.06, 2), (3.9, -7.2, 1.2, .8, .6, -.08, 1), (3.8, -8.4, 1.2, .8, .6, .12, 0), (1.9, -8.5, 1.6, .55, .6, 0, 2)): case(K, x, 0, z, w, h, d, yw, (lin('#22262c'), lin('#2b3d5c'), lin('#4a2224'))[c])
        case(K, -3.86, .88, -7.1, 1.0, .45, .55, .12, lin('#22262c'), False); rack(K, 1.0, 0, -6.0, pi, 1.2, 8); rack(K, 1.75, 0, -6.05, pi+.05, 1.2, 8); rack(K, 2.5, 0, -6.0, pi-.04, 1.0, 7); distro(K, -.4, 0, -6.1, pi)
        for x in (.9, 1.7, 2.4, -.5): wire(K, [(x, .5, -5.62), (x+.15, .03, -5.4), (x+.4, .03, -4.6)], .02, RUB, 5)
        wire(K, [(-.4, .3, -6.35), (-.9, .03, -6.9), (-1.9, .03, -9.6)], .03, RUB, 6)
    for x, z, a in ((-7.0, -8.7, .3), (-5.3, -9.0, .1), (6.9, -8.8, -.3), (5.2, -9.1, 0)): K.spot('guest', x, 0, z, a)
    for sx in (1, -1): stagelamp(K, (sx*6.05, D+2.28, -4.15))
