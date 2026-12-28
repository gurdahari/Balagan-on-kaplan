"""Entrances of the shopping centre: glass fronts with sliding doors, steps, ramps, canopies, security checks, the lobby on the east side, the mouths of the two bridges, the car park."""
from azrieli_fit import *
from azrieli_shell import canopy, street_front, part, off, length, at, PANEL, PIER, SOFFIT, ZP
from azrieli_bridges import EB, EW
STEP = world(4, (176, 172, 166)); NOSE = plain(0, (226, 196, 70)); FRAME = plain(2, (74, 78, 84)); PLATE = plain(2, (128, 130, 134)); MATM = world(25, (34, 36, 40)); JAMB = plain(1, (176, 178, 182)); ENTRY = GLASS
def portal(m, g, a, b, z, H, n, opened, dh=2.5, frame=FRAME, pane=ENTRY, name=None, label=True):
    """glass front a -> b (outside on the right), n bays; opened = {bay: 'l' | 'r' | 'lr'} sliding doors that stand open, leaves parked behind the bay to the left / right"""
    L = hypot(b[0]-a[0], b[1]-a[1]); w = L/n
    with m.at(a[0], a[1], z, math.atan2(b[1]-a[1], b[0]-a[0])):
        for i in range(n+1): u = min(max(w*i, .05), L-.05); g.box(frame, u, 0, 0, .08, .16, H, faces='nsew'); m.cprism(sbox(u-.05, -.08, u+.05, .08), 0, dh, False)
        g.box(frame, L/2, 0, dh, L, .20, .16, faces='nstb'); g.box(frame, L/2, 0, H-.08, L, .15, .08, faces='nstb'); m.cprism(sbox(0, -.08, L, .08), dh, H); g.quad(pane, (0, 0, dh+.16), (L, 0, dh+.16), (L, 0, H-.08), (0, 0, H-.08))
        if H-dh > 1.9: g.box(frame, L/2, 0, dh+(H-dh)*.55, L, .12, .06, faces='nstb')
        def leaf(x0, x1, y):
            g.quad(pane, (x0, y, .1), (x1, y, .1), (x1, y, dh-.06), (x0, y, dh-.06)); c = (x0+x1)/2; W = x1-x0; g.box(frame, c, y, .01, W, .04, .10, faces='nst'); g.box(frame, c, y, dh-.08, W, .04, .08, faces='nsb'); g.box(frame, x0+.02, y, .11, .04, .04, dh-.19, faces='nsew'); g.box(frame, x1-.02, y, .11, .04, .04, dh-.19, faces='nsew')
        for i in range(n):
            c = w*(i+.5)
            if i in opened:
                s = opened[i]; h = w/2-.04; g.box(PLATE, c, 0, -.02, w-.08, .30, .035, faces='nst'); g.box(BLACK, c, -.13, dh+.03, .34, .06, .10, faces='nswb'); g.quad(glow((120, 220, 150)), (c+.10, -.162, dh+.06), (c-.10, -.162, dh+.06), (c-.10, -.162, dh+.09), (c+.10, -.162, dh+.09), (0, -1, 0))
                if s == 'lr': leaf(w*i-h-.02, w*i-.02, .12); leaf(w*(i+1)+.02, w*(i+1)+h+.02, .12)
                elif s == 'l': leaf(w*i-h-.02, w*i-.02, .12); leaf(w*i-2*h, w*i-h, .18)
                else: leaf(w*(i+1)+.02, w*(i+1)+h+.02, .12); leaf(w*(i+1)+h, w*(i+1)+2*h, .18)
                m.spot('door', c, 0, 0, pi/2, name=name or 'entrance')
            else: g.quad(pane, (w*i, 0, .12), (w*(i+1), 0, .12), (w*(i+1), 0, dh), (w*i, 0, dh)); g.box(frame, c, 0, .0, w-.08, .06, .12, faces='nst'); m.cprism(sbox(w*i, -.05, w*(i+1), .05), 0, dh, False); [g.box(plain(0, (210, 212, 214)), w*i+.3+(w-.6)*q/3, -.012, 1.25, .10, .004, .06, faces='s') for q in range(4)]
def way(m, *pts):
    """walkway through a door: outside -> inside"""
    return m.path(pts)
def poster(m, g, r, x, y, z, w, h, ang, lamps=True):
    """framed advertisement (abstract, invented) on a wall, y = 0 plane of the frame looks to -y"""
    with m.at(x, y, z, ang):
        g.box(FRAME, 0, -.05, 0, w+.16, .10, h+.16, faces='nsewtb'); bg = r.choice(('#f2ead8', '#22304a', '#e8743b', '#2f6b5a', '#f2b632', '#e7c6cf')); q = lambda c, x0, x1, z0, z1, d: g.quad(P(c, 0), (x0, -.10-d, z0), (x1, -.10-d, z0), (x1, -.10-d, z1), (x0, -.10-d, z1), (0, -1, 0)); q(bg, -w/2, w/2, .08, h+.08, .012); k = [c for c in ('#e23b3b', '#f6f3ea', '#f2b632', '#1f2a44', '#7fb8d8', '#3da35d') if c != bg]; r.shuffle(k)
        s = r.random()
        if s < .5: X, Z_, R = r.uniform(-.12, .12)*w, h*.58, min(w, h)*.30; g.poly(P(k[0], 0), [(X+R*cos(2*pi*i/20), -.132, Z_+R*sin(2*pi*i/20)) for i in range(20)], (0, -1, 0)); g.poly(P(k[1], 0), [(X+R*.95*cos(pi+pi*i/12), -.152, Z_-R*.05+R*.95*sin(pi+pi*i/12)) for i in range(13)], (0, -1, 0)); q(k[2], -w*.38, w*.38, h*.16, h*.21, .03); q(k[2], -w*.38, w*.10, h*.10, h*.13, .03)
        else:
            for i in range(4): g.poly(P(k[i], 0), [(-w/2+.02+w*.24*i, -.132-.02*(i % 2), .10), (-w/2+w*.24*i+w*.26, -.132-.02*(i % 2), .10), (w*(-.36+.24*i), -.132-.02*(i % 2), h*(.45+.14*i))], (0, -1, 0))
            q(k[3], -w*.40, w*.12, h*.84, h*.92, .03)
        if lamps: [(g.tube(FRAME, (e, -.08, h+.20), (e, -.55, h+.42), .018, 5), g.box(FRAME, e, -.58, h+.38, .20, .10, .06), g.quad(LED, (e-.08, -.54, h+.378), (e+.08, -.54, h+.378), (e+.08, -.62, h+.378), (e-.08, -.62, h+.378), (0, 0, -1))) for e in ((-w*.3, w*.3) if w > 2.4 else (0.,))]
def board(m, g, x, y, z, ang, w, h, he, en, bg=(28, 32, 40), fg=(255, 255, 255), shop='mall'):
    """sign box; ang = direction it looks"""
    with m.at(x, y, z, ang): g.box(plain(1, srgb(*bg)), -.07, 0, -h/2, .14, w, h); g.quad(LED, (.02, -w/2, -h/2-.04), (.02, w/2, -h/2-.04), (-.02, w/2, -h/2-.04), (-.02, -w/2, -h/2-.04), (0, 0, -1)); m.sign(shop, .012, 0, 0, 0, w-.2, h-.14, bg, fg, text_he=he, text_en=en)
def corner(m, g):
    """glass hall at the Kaplan / Begin corner: doors on both street sides, step-free"""
    gi = grp(m, 'c', 1); c = ((CUBE[0][0]+CUBE[2][0])/2, (CUBE[0][1]+CUBE[2][1])/2); [m.light(c[0]+u, c[1]+v, 21.5, C_WHITE, 16.) for u in (-4.5, 0, 4.5) for v in (-4.5, 0, 4.5)]
    for k in (0, 1):
        a, b = (CUBE[0], CUBE[1]) if k == 0 else (CUBE[1], lerp(CUBE[1], CUBE[2], .506)); L = hypot(b[0]-a[0], b[1]-a[1]); nb = (9, 5)[k]; bays = (1, 3, 5, 7) if k == 0 else (1, 3); ang = math.atan2(b[1]-a[1], b[0]-a[0]); portal(m, g, a, b, 0, 3.80, nb, {i: 'lr' for i in bays}, name=('corner_nw', 'corner_sw')[k]); w = L/nb
        with m.at(a[0], a[1], 0, ang):
            G = lambda u, v: (lambda p: ground(p[0], p[1])+.02)(m.pt((u, v))); K = 6
            for i in range(K): u0, u1 = L*i/K, L*(i+1)/K; A, B = (u0, -1.8, G(u0, -1.8)), (u1, -1.8, G(u1, -1.8)); g.quad(STEP, A, B, (u1, .05, -.005), (u0, .05, -.005)); m.cquad(A, B, (u1, .4, 0), (u0, .4, 0), False)
            for e in (0, L): s = -1 if e == 0 else 1; T_ = [(e, -1.8, G(e, -1.8)), (e, .05, -.005), (e, .05, G(e, 0)-.1), (e, -1.8, G(e, -1.8)-.1)]; g.quad(STEP, *(T_ if s < 0 else T_[::-1]))
            g.quad(PLATE, (0, .04, .0), (L, .04, .0), (L, .34, .0), (0, .34, .0)); gi.flat(MATM, sbox(w*.6, .55, L-w*.6, 1.9), .021)
            canopy(g, g, (w*.55, -.10), (L-w*.55, -.10), 3.02, 2.3); board(m, g, L/2, -2.62, 3.42, -pi/2, 5.4, .66, 'הקניון', 'The Mall')
            for i in bays: c = w*(i+.5); way(m, (c, -3.0, G(c, -3.)), (c, -1., -.05), (c, 1.0, 0)); m.spot('stand', c+.9, -2.7, G(c, -2.7), -pi/2)
            security(m, gi, L/2+(-3.6 if k == 0 else -.4), 2.55, 0, pi/2, ('corner_nw', 'corner_sw')[k])
    # the other half of the south-west side lies behind the rounded wall: white inner wall over the whole height with a big mural
    p, q = lerp(CUBE[1], CUBE[2], .506), CUBE[2]; L = hypot(q[0]-p[0], q[1]-p[1]); r = rng('hall')
    with m.at(p[0], p[1], 0, math.atan2(q[1]-p[1], q[0]-p[0])):
        gi.quad(WALLC, (L, .42, 0), (.1, .42, 0), (.1, .42, L4-.1), (L, .42, L4-.1), None, 1.9); gi.quad(WALLC, (.1, .42, 0), (.1, .02, 0), (.1, .02, L4-.1), (.1, .42, L4-.1)); m.cwall(L/2, .30, 0, L, .24, L4)
        for i in range(3): gi.box(P('#d8d2c6'), L/2, .44, (L1, L2, L3)[i]+4.6, L-.1, .05, .10, faces='ntb')
        cols = ('#f2b632', '#e8743b', '#2f6b5a', '#22304a', '#7fb8d8', '#f6f3ea', '#c94f63'); X0, X1, Z0, Z1 = .7, L-.6, 5.6, 15.4; gi.quad(P('#f0e6d2', 0), (X1, .47, Z0), (X0, .47, Z0), (X0, .47, Z1), (X1, .47, Z1))
        for i in range(9):                                    # paper birds climbing over coloured hills (own design)
            t = i/8; x = X0+.9+(X1-X0-1.9)*(.5+.45*sin(i*1.9)); z = Z0+2.6+(Z1-Z0-3.6)*t; s = .95-.4*t; f = 1 if i % 2 else -1; c1, c2 = P(cols[i % 5], 0), P(cols[i % 5], 0).k(.7); gi.tri(c1, (x+f*1.1*s, .50, z), (x-f*.9*s, .50, z+.1*s), (x-f*.1*s, .50, z+1.1*s), (0, 1, 0)); gi.tri(c2, (x+f*1.1*s, .52, z), (x-f*.9*s, .52, z+.1*s), (x-f*.2*s, .52, z-.5*s), (0, 1, 0))
        for k, (h, c) in enumerate(((2.0, '#7fb8d8'), (1.35, '#2f6b5a'), (.8, '#22304a'))): n = 14; H_ = [Z0+h*(.75+.3*sin(j*.7+k*1.7)) for j in range(n+1)]; [gi.quad(P(c, 0), (X0+(X1-X0)*(j+1)/n, .49+.02*k, Z0), (X0+(X1-X0)*j/n, .49+.02*k, Z0), (X0+(X1-X0)*j/n, .49+.02*k, H_[j]), (X0+(X1-X0)*(j+1)/n, .49+.02*k, H_[j+1]), (0, 1, 0)) for j in range(n)]
        for k in range(3): gi.box(BLK, X0+(X1-X0)*(k+.5)/3, .72, 15.75, .16, .30, .12, faces='nsewb'); m.light(X0+(X1-X0)*(k+.5)/3, 1.3, 15.6, C_WARM, 6.)
def west(m, g):
    """entrance from Begin Road under the bridge: nine steps and a ramp inside the arcade"""
    gi = grp(m, 'h', 1); zf = ground(521.5, 264.)+.03; X = 526.0; portal(m, g, (X, 270.7), (X, 259.5), 0, 4.36, 7, {1: 'lr', 3: 'lr', 5: 'lr'}, name='west')
    for y0, y1 in ((258.05, 259.5), (270.7, 271.35)): g.box(JAMB, 525.72, (y0+y1)/2, zf-.3, .75, y1-y0, ZP-zf+.3, faces='nsew'); m.cwall(525.72, (y0+y1)/2, zf-.3, .75, y1-y0, ZP-zf+.3)
    g.box(JAMB, 525.9, 265.1, 4.36, .30, 11.4, ZP-4.36, faces='wb'); land = sbox(524.2, 258.6, 526.05, 271.0); g.prism(STEP, land, zf-.3, 0, bottom=False); m.cprism(land, zf-.3, 0); m.cflat(land, 0); g.flat(MATM, sbox(524.9, 260., 525.7, 270.2), .021); gi.flat(MATM, sbox(526.4, 260., 528., 270.2), .021)
    n = 9; g.stairs(521.5, 264.85, zf, 0., 11.2, n, -zf/n, .30, STEP, nose=NOSE, under=False)
    for y in (259.33, 263.0, 266.7, 270.37): g.railing([(521.45, y), (524.2, y), (524.5, y)], [zf+.08, 0., 0.], 'tube', .95, post=1.5)
    g.ramp((524.5, 285.6, zf-.06), (524.5, 271.0, 0.), 1.4, STEP); g.railing([(523.84, 285.6), (523.84, 271.0), (523.84, 270.45)], [zf-.06, 0., 0.], 'tube', .95, post=1.8); g.railing([(524.25, 258.68), (525.3, 258.68)], 0, 'tube', .95, post=1.)
    r = rng('west'); [poster(m, g, r, 525.44, y, zf+1.5, 1.5, 2.1, -pi/2) for y in (274.2, 277.6, 281.)]
    canopy(g, g, (521.16, 271.2), (521.16, 258.4), 4.35, 2.4, ties=False); board(m, g, 518.62, 264.8, 4.75, pi, 5.4, .66, 'הקניון', 'The Mall'); g.lamps([(524.9, y) for y in (260.6, 263.4, 266.2, 269.)], 4.99, .13, mat=glow((255, 232, 196)))
    for y in (268.3, 265.1, 261.9): way(m, (519.6, y, ground(519.6, y)), (521.2, y, zf), (524.4, y, 0.), (525.2, y, 0.), (527.3, y, 0.))
    way(m, (521.4, 289.2, ground(521.4, 289.2)), (524.2, 287.6, ground(524.2, 287.6)), (524.5, 285.9, zf-.04), (524.5, 278.3, zf/2), (524.55, 270.7, 0.), (525.2, 268.3, 0.)); security(m, gi, 529.4, 263.3, 0, 0., 'west')
    for y in (287., 243.): m.spot('stand', 520.2, y, ground(520.2, y), pi)
def southeast(m, g):
    """entrance from the south-east street: four steps and a ramp"""
    gi = grp(m, 'se', 1); zf = ground(*se(433., 391.))+.03
    with m.at(*se(427.9, 394.2), 0, -S30):
        L = 10.4; portal(m, g, (0, 0), (L, 0), 0, 4.36, 7, {1: 'lr', 3: 'lr', 5: 'lr'}, name='southeast')
        for x0, x1 in ((-1.35, 0), (L, L+1.35)): g.box(JAMB, (x0+x1)/2, -.22, zf-.3, x1-x0, .62, ZP-zf+.3, faces='nsew'); m.cwall((x0+x1)/2, -.22, zf-.3, x1-x0, .62, ZP-zf+.3)
        g.box(JAMB, L/2, -.1, 4.36, L+.1, .3, ZP-4.36, faces='sb'); land = sbox(-.95, -1.85, L+.95, .05); g.prism(STEP, land, zf-.3, 0, bottom=False); m.cprism(land, zf-.3, 0); m.cflat(land, 0); g.flat(MATM, sbox(.3, -1.3, L-.3, -.4), .021); gi.flat(MATM, sbox(.3, .45, L-.3, 2.), .021)
        n = 4; XR = 8.15; g.stairs((XR-.95)/2, -1.85-n*.32, zf, pi/2, XR+.95, n, -zf/n, .32, STEP, nose=NOSE, under=False); pl = sbox(XR, -3.25, 9.6, -1.84); g.prism(STEP, pl, zf-.3, 0, bottom=False); m.cprism(pl, zf-.3, 0); m.cflat(pl, 0)
        for x in (-.85, 3.6): g.railing([(x, -1.85-n*.32-.05), (x, -1.85), (x, -1.6)], [zf+.08, 0., 0.], 'tube', .95, post=1.5)
        X1 = 15.4; g.ramp((9.6, -2.55, 0.), (X1, -2.55, zf-.02), 1.4, STEP); g.railing([(XR+.06, -1.9), (XR+.06, -3.19), (9.6, -3.19), (X1, -3.19)], [0., 0., 0., zf-.02], 'tube', .95, post=1.8); g.railing([(9.6, -1.92), (X1, -1.92)], [0., zf-.02], 'tube', .95, post=1.8); g.railing([(L+.9, -1.8), (L+.9, -.6)], 0, 'tube', .95, post=1.2); r = rng('se'); poster(m, g, r, L+3.2, -.60, zf+1.3, 1.5, 2.1, 0.)
        canopy(g, g, (-.6, -4.22), (L+.6, -4.22), 4.35, 2.3, ties=False); board(m, g, L/2, -6.72, 4.75, -pi/2, 5.4, .66, 'הקניון', 'The Mall')
        G = lambda u, v: (lambda p: ground(p[0], p[1]))(m.pt((u, v)))
        for i in (1, 3, 5): c = L/7*(i+.5); way(m, *([(c, -5.4, G(c, -5.4)), (c, -3.3, zf)] if i < 5 else []), (c, -1.4, 0), (c, -.6, 0), (c, 1.3, 0))
        way(m, (X1+.5, -5.3, G(X1+.5, -5.3)), (X1+.7, -2.9, zf), (12.6, -2.55, zf/2), (9.2, -2.5, 0), (8.9, -1.2, 0), (L/7*5.5, -.8, 0)); security(m, gi, L/2-.9, 3.2, 0, pi/2, 'southeast')
def east(m, g):
    """pointed glass lobby on the east side, one metre and a half lower than the mall"""
    gi = grp(m, 'n', 1); A, B, C = E_WALL[1:4]; zf = -1.44; zc = 4.62; lob = TRI.buffer(-.02).union(sbox(569.5, 250.2, 573.4, 258.6)); gi.flat(world(14, srgb('#d8ccb8')), lob, zf, cell=2.); gi.flat(CEIL, lob.union(sbox(566.8, 250.2, 569.6, 258.6)), zc, False, 2.4); m.cflat(lob, zf)
    for a, b in (((573.35, 250.2), (566.8, 250.2)), ((566.8, 258.6), (573.35, 258.6))): gi.quad(WALLC, (*b, zf), (*a, zf), (*a, zc), (*b, zc), None, 1.6); m.cquad((*b, zf-.1), (*a, zf-.1), (*a, zc), (*b, zc))
    gi.quad(WALLC, (566.8, 250.2, 4.38), (566.8, 258.6, 4.38), (566.8, 258.6, zc), (566.8, 250.2, zc)); gi.quad(CEIL, (566.72, 258.6, 4.38), (566.8, 258.6, 4.38), (566.8, 250.2, 4.38), (566.72, 250.2, 4.38), (0, 0, -1))
    gi.stairs(569.5, 254.4, zf, pi, 8.36, 9, -zf/9, .30, world(14, srgb('#e4d8c4')), nose=NOSE, under=False)
    for y in (250.32, 254.4, 258.48): gi.railing([(569.6, y), (566.8, y), (566.4, y)], [zf+.08, 0., 0.], 'tube', .95, post=1.5, metal=RAILM)
    for i, (a, b) in enumerate(((A, B), (B, C))):
        portal(m, g, a, b, zf, zc-zf-.02, 5, {1: 'lr', 3: 'lr'}, name='east'); g.sweep(PANEL, [a, b], [(.02, zc-.04), (.02, ZP+.03)], smooth=False); L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.atan2(b[1]-a[1], b[0]-a[0]); canopy(g, g, lerp(a, b, .04), lerp(a, b, .96), 1.62, 1.7)
        with m.at(a[0], a[1], 0, ang):
            G = lambda u, v: (lambda p: ground(p[0], p[1]))(m.pt((u, v))); q = [(0, -.8, G(0, -.8)+.02), (L, -.8, G(L, -.8)+.02), (L, .05, zf), (0, .05, zf)]; g.quad(STEP, *q); m.cquad(*q, False); board(m, g, L/2, -1.96, 2.0, -pi/2, 3.6, .5, 'הקניון', 'The Mall')
            for k in (1, 3): c = L/5*(k+.5); way(m, (c, -2.2, G(c, -2.2)), (c, -.4, zf), (c, 1.0 if k == (3 if i == 0 else 1) else .9, zf))
    way(m, (570.2, 252.4, zf), (566.2, 252.4, 0.)); way(m, (570.2, 256.4, zf), (566.2, 256.4, 0.)); security(m, gi, 573.1, 253.4, zf, pi, 'east', belts=False)
    for x, y in ((571.5, 252.4), (571.5, 256.4), (576., 254.4), (568., 252.4), (568., 256.4)): gi.box(WHT, x, y, zc-.012, .36, .36, .012, faces='b'); gi.quad(glow(srgb('#fff2dc')), (x-.13, y+.13, zc-.024), (x+.13, y+.13, zc-.024), (x+.13, y-.13, zc-.024), (x-.13, y-.13, zc-.024), (0, 0, -1)); m.light(x, y, zc-.06, C_WHITE, 1.7)
def bridge_doors(m, g):
    z = L2; H = 3.55; gi = grp(m, 'h', 2)
    # ---- Begin Road bridge
    portal(m, g, (521.75, 248.8), (521.75, 243.0), z, 4.36, 4, {1: 'l', 2: 'r'}, name='bridge_w'); g.quad(PLATE, (521.15, 242.5, z+.004), (521.8, 242.5, z+.004), (521.8, 249.3, z+.004), (521.15, 249.3, z+.004)); m.cflat(sbox(521.1, 242.5, 521.85, 249.3), z)
    for y0, y1 in ((242.35, 243.0), (248.8, 249.45)): g.box(JAMB, 521.50, (y0+y1)/2, z-.1, .52, y1-y0, H+.1, faces='nsew'); m.cwall(521.5, (y0+y1)/2, z-.1, .52, y1-y0, H+.1)
    g.box(JAMB, 521.50, 245.9, z+H-.02, .52, 7.1, .30, faces='wb'); board(m, g, 521.22, 245.9, z+H+.65, pi, 4.6, .6, 'הקניון', 'The Mall'); way(m, (519.5, 246.62, z), (521.0, 246.62, z), (522.7, 246.62, z), (523.6, 245.0, z)); security(m, gi, 524.9, 245.0, z, 0., 'bridge_w'); gi.flat(MATM, sbox(522.2, 243.3, 523.7, 248.5), z+.021)
    # ---- bridge to the railway station
    gi = grp(m, 'se', 2); a, b = se(450.9, 412.8), se(450.9, 419.4); portal(m, g, a, b, z, 4.36, 4, {1: 'l', 2: 'r'}, name='bridge_e'); (ax, ay), (bx_, by) = EB; t = math.atan2(by-ay, bx_-ax); W = EW/2-.12; E0 = lambda s, u=0.: (ax+cos(t)*u-sin(t)*s*W, ay+sin(t)*u+cos(t)*s*W); R0, L0 = E0(-1, .02), E0(1, .02); q = [a, R0, L0, b]
    g.poly(world(13, (226, 224, 220)), [(*p, z+.006) for p in q], (0, 0, 1)); m.cflat(Polygon(q), z); g.poly(CEIL, [(*p, z+3.28) for p in q[::-1]], (0, 0, -1)); m.cflat(Polygon(q), z+3.3)
    for p, k in ((b, L0), (R0, a)): g.quad(JAMB, (*p, z-.05), (*k, z-.05), (*k, z+3.3), (*p, z+3.3), None); m.cquad((*p, z-.05), (*k, z-.05), (*k, z+3.3), (*p, z+3.3))
    way(m, E0(-.1, .8)+(z,), se(451.35, 415.27)+(z,), se(449.9, 415.27)+(z,), se(448.9, 417.)+(z,)); security(m, gi, *se(447.6, 417.0), z, pi-S30, 'bridge_e'); gi.flat(MATM, bx(se, 448.8, 413.2, 450.4, 419.), z+.021)
def carpark(m, g):
    """car park: wide opening in the arcade, barriers, two roller doors, one of them up"""
    r = rng('cars'); CON = world(8, (150, 150, 148)); Y = P('#f2c21c', 0)
    with m.at(*se(407.35, 393.7), 0, -S30):
        L = 14.2; D = 4.75; G = lambda u, v: (lambda p: ground(p[0], p[1])+.05)(m.pt((u, v))); zf = G(L/2, 2.); zc = zf+3.05; fl = sbox(-.1, -3.62, L, D); K = 5
        for i in range(K): u0, u1 = L*i/K, L*(i+1)/K; q = [(u0, -3.62, G(u0, -3.62)), (u1, -3.62, G(u1, -3.62)), (u1, D, zf), (u0, D, zf)]; g.quad(world(1, (190, 190, 190)), *q); m.cquad(*q, False)
        g.flat(plain(0, (120, 120, 118)), sbox(0, 0, L, D), zc, up=False); m.cflat(sbox(0, 0, L, D), zc); g.box(PANEL, L/2, -.06, zc, L+.6, .22, ZP-zc, faces='sb'); g.quad(CON, (0, D, zf-.2), (0, 0, zf-.2), (0, 0, ZP), (0, D, ZP)); g.quad(CON, (L, 0, zf-.2), (L, D, zf-.2), (L, D, ZP), (L, 0, ZP)); m.cwall(-.1, D/2, zf-.3, .2, D, 4); m.cwall(L+.1, D/2, zf-.3, .2, D, 4)
        for i in range(12): u = L*(i+.5)/12; g.box(Y if i % 2 else BLACK, u, -.18, zc+.04, L/12, .03, .30, faces='s')
        g.quad(CON, (0, D, zf-.1), (.7, D, zf-.1), (.7, D, zc), (0, D, zc)); g.quad(CON, (6.3, D, zf-.1), (7.9, D, zf-.1), (7.9, D, zc), (6.3, D, zc)); g.quad(CON, (13.5, D, zf-.1), (L, D, zf-.1), (L, D, zc), (13.5, D, zc)); m.cwall(L/2, D+.5, zf-.3, L, .2, 4)
        for x0, x1, h in ((.7, 6.3, 2.35), (7.9, 13.5, .0)):
            g.quad(world(20, (150, 154, 158)), (x0, D+.06, zf+h), (x1, D+.06, zf+h), (x1, D+.06, zc), (x0, D+.06, zc)); g.box(PLATE, (x0+x1)/2, D+.03, zf+h, x1-x0, .08, .12)
            if h: g.quad(plain(0, (6, 6, 7)), (x0, D+.9, zf-.1), (x1, D+.9, zf-.1), (x1, D+.9, zc), (x0, D+.9, zc)); g.quad(plain(0, (30, 30, 31)), (x0, D, zf+.01), (x1, D, zf+.01), (x1, D+.9, zf+.01), (x0, D+.9, zf+.01)); [g.quad(glow((130*k, 134*k, 128*k)), (x0+.8+q, D+.88, zf+2.1-j*.22), (x1-.8-q, D+.88, zf+2.1-j*.22), (x1-.8-q, D+.88, zf+2.16-j*.22), (x0+.8+q, D+.88, zf+2.16-j*.22)) for j, (k, q) in enumerate(((.8, .0), (.5, .7), (.3, 1.2), (.2, 1.5)))]
        for x, s in ((3.5, 1), (10.7, -1)):                    # islands with ticket machine and barrier
            g.prism(P('#d8d4ca', 0), rect(7.1, -1.2, .9, 4.2), zf-.2, zf+.16, bottom=False); m.cprism(rect(7.1, -1.2, .9, 4.2), zf-.2, zf+.16); g.bevel(P('#2f5d82'), 7.1, -2.4 if s > 0 else -.9, zf+.16, .42, .42, 1.25, .03, solid=True); g.box(Y, 7.1+s*.05, -.1 if s > 0 else 0.4, zf+.16, .34, .34, 1.0, solid=True)
            z = zf+1.02; X0 = 7.1-s*.3; n = 8
            for i in range(n): a, b = X0-s*5.4*i/n, X0-s*5.4*(i+1)/n; g.box(plain(1, (200, 30, 26)) if i % 2 else WHITE, (a+b)/2, -.1 if s > 0 else .4, z, abs(b-a), .05, .11)
            m.cbox(X0-s*2.7, -.1 if s > 0 else .4, zf+.6, 5.4, .1, .6)
        for i in range(5): u = 1.5+2.8*i; g.box(WHT, u, D*.5, zc-.05, 1.3, .16, .05, faces='nsewb'); g.quad(LED, (u-.6, D*.5+.05, zc-.056), (u+.6, D*.5+.05, zc-.056), (u+.6, D*.5-.05, zc-.056), (u-.6, D*.5-.05, zc-.056), (0, 0, -1))
        board(m, g, L/2, -3.9, 4.95, -pi/2, 6.2, .7, 'חניון', 'Car park', (24, 70, 150)); board(m, g, 3.5, -.30, zc+.62, -pi/2, 1.5, .42, '2.10 מ׳', 'max 2.10 m', (230, 230, 226), (190, 30, 26), 'parking')
        m.spot('stand', 6.6, -3.0, G(6.6, -3.), -pi/2)
def doors(m):
    g = m.group('entr', far=300); corner(m, g); west(m, g); southeast(m, g); east(m, g); bridge_doors(m, g); carpark(m, g)
