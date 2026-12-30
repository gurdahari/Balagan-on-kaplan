"""Bicycle locks, closed and cut, and the tools that open them. Closed locks: origin = middle of the loop, loop in the XY plane, +Y up. Cut ones lie on the ground: origin there, +Y up, no turn needed."""
from bake import *
import labels as A

BLK, DK, ST, CUT = '17181b', '2a2c31', 'b9bdc2', 'eef0f2'


# ---------------------------------------------------------------- closed locks
def _ubar(y=0.):
    """cross bar of the U lock with rubber ends, name and keyhole"""
    n = 12 if not Q.lo else 6; g = [lathe([(0, -.0880), (.0165, -.0880, .003), (.0205, -.0800), (.0205, -.0500), (.0178, -.0480), (.0178, .0480), (.0205, .0500), (.0205, .0800), (.0165, .0880, .003), (0, .0880)] if not Q.lo else [(0, -.088), (.020, -.080), (.020, .080), (0, .088)], lambda P: np.where((np.abs(P[:, 1]) > .049)[:, None], rgb(BLK), rgb(DK)), PLASTIC, n, n, 40).rz(90)]
    if not Q.lo: g += [quad((-.018, 0, .0181), (.026, 0, 0), (0, .0075, 0), A.uv('manul'), off=.0002), lathe([(.0095, 0), (.0095, .0032, .001), (0, .0032)], ST, METAL, 12).rx(90).mv(.030, 0, .0165), quad((.030, 0, .0199), (.0012, 0, 0), (0, .0052, 0), None, '0a0a0c', MATTE), *[lathe([(.0208, x), (.0212, x + .001), (.0212, x + .005), (.0208, x + .006)], 'e8a21c', PLASTIC, 12).rz(90) for x in (.053, -.059)]]
    return join(g).mv(0, y, 0)


def _ring(r, w, c=(0, 0, 0), d=(0, 0, 1), long=1.6, up=(0, 1, 0), n=6, gap=0., col=ST):
    """one link of a chain: long along `up`, lies across d; gap in degrees = cut open there"""
    a = np.radians(np.linspace(gap / 2, 360 - gap / 2, n + 1)) if gap else np.arange(n) / n * 2 * pi; P = np.stack([r * np.sin(a), r * long * np.cos(a), 0 * a], 1); Z = unit(d); Y = np.array(up, float); Y = unit(Y - Z * (Y @ Z)); return tube(P @ np.stack([np.cross(Y, Z), Y, Z]) + np.array(c, float), w, col, METAL, 4, 3, closed=not gap)


def _padlock(y, col='c9a23c'):
    """brass padlock, top of the body at y"""
    g = [rbox((.050, .042, .023), .004, lambda P: mix(col, 'a07c28', smooth(noise(P * 90, 3), .5, .95)), METAL, c=(0, y - .021, 0)), rbox((.053, .013, .026), .003, BLK, RUBBER, c=(0, y - .0405, 0)) if not Q.lo else None]
    a = np.radians(np.linspace(180, 0, 6)); g.append(tube([(-.0155, y - .004, 0), *np.stack([.0155 * np.cos(a), y + .014 + .0155 * np.sin(a), 0 * a], 1).tolist(), (.0155, y - .004, 0)], .0040, 'd4d7da', METAL, 6, 3, False))
    if not Q.lo: g.append(quad((0, y - .018, .0117), (.0180, 0, 0), (0, .0052, 0), A.uv('manul'), off=.0002))
    return join(g)


def _sleeve(P, r=.0145, seed=1, caps=True):
    """cloth sleeve over the chain, with folds"""
    P = np.asarray(P); k = len(P); rr = r * (1 + .10 * np.sin(np.arange(k) * 2.3 + seed)); return tube(P, rr, lambda V: mix('16181d', '30343d', smooth(noise(V * [60, 60, 60], seed), .3, .9)), FABRIC, 7, 4, caps, crease=70)


@item('lock_u', 1.25, 'lock bike metal small', 'box')
def lock_u(o):
    a = np.radians(np.linspace(180, 0, 9 if not Q.lo else 4)); o.add(tube([(-.0585, -.112, 0), *np.stack([.0585 * np.cos(a), .049 + .0585 * np.sin(a), 0 * a], 1).tolist(), (.0585, -.112, 0)], .0080, BLK, PLASTIC, 8, 4, False), _ubar(-.1185)); o.tip = (0, .108, 0)


_LOOP = [(-.016, -.146, 0), (-.070, -.130, .008), (-.115, -.055, .010), (-.117, .045, -.004), (-.074, .128, -.010), (0, .158, 0), (.076, .126, .010), (.116, .042, .006), (.113, -.060, -.010), (.068, -.132, -.006), (.016, -.146, 0)]


@item('lock_chain', 2.1, 'lock bike metal cloth', 'box')
def lock_chain(o):
    o.add(_sleeve(spl(_LOOP, 17, 9)), _padlock(-.165)); o.tip = (0, -.18, 0)
    if not Q.lo: o.add(*[_ring(.0085, .0024, (x * s_, y, 0), d, 1.55, u) for s_ in (1, -1) for x, y, d, u in ((.013, -.1475, (0, 0, 1), (1 * s_, .3, 0)), (.0035, -.1555, (.8, 0, .6), (.35 * s_, 1, 0)))])


def _coil(P, turns, col='ffffff', m=TINT, r=.0082, w=.0042, k=6):
    """spiral cable along a line of points"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d /= d[-1]; s_ = np.linspace(0, 1, turns * k + 1); C = np.stack([np.interp(s_, d, P[:, i]) for i in range(3)], 1); t = unit(np.gradient(C, axis=0)); up = np.array([0, 0, 1.]) if np.ptp(P[:, 2]) < np.ptp(P[:, 1]) else np.array([0, 1., 0]); X = unit(np.cross(t, up)); Y = np.cross(X, t); a = 2 * pi * turns * s_[:, None]; return tube(C + r * (np.cos(a) * X + np.sin(a) * Y), w, col, m, 3, 3, False, crease=180)


def _dials(c=(0, 0, 0), T=lambda g: g):
    """body of the combination lock: four number rings between two caps"""
    n = 10 if not Q.lo else 5; g = [lathe([(0, -.036), (.0120, -.036, .002), (.0140, -.031), (.0140, -.016), (.0128, -.015), (.0128, .015), (.0140, .016), (.0140, .031), (.0120, .036, .002), (0, .036)] if not Q.lo else [(0, -.036), (.014, -.031), (.014, .031), (0, .036)], BLK, PLASTIC, n, n, 40).rz(90)]
    if not Q.lo: g += [lathe([(.0128, x), (.0148, x + .0008), (.0148, x + .0058), (.0128, x + .0066)], 'd9dcdf', PLASTIC, 10, 5).rz(90) for x in (-.0145, -.0070, .0005, .0080)] + [quad((x, 0, .0150), (.0009, 0, 0), (0, .0026, 0), None, '16171a', MATTE) for x in (-.0112, -.0037, .0038, .0113)]
    return T(join(g)).mv(*c)


@item('lock_cable', .38, 'lock bike', 'box', tint=[.12, .34, .72])
def lock_cable(o):
    P = spl([(-.034, -.139, 0), (-.082, -.118, .006), (-.108, -.045, .008), (-.106, .050, -.004), (-.062, .124, -.006), (0, .142, 0), (.064, .122, .006), (.107, .046, .004), (.106, -.050, -.008), (.080, -.118, -.006), (.034, -.139, 0)], 40, 11); o.add(_coil(P, 12) if not Q.lo else tube(P, .0100, 'd0d0d0', TINT, 4, 4, False, crease=100), _dials((0, -.139, 0))); o.tip = (0, -.139, 0)


# ---------------------------------------------------------------- cut locks on the ground
def _faces(o, *P):
    """bright faces where the steel was cut: (point, direction, radius)"""
    for p, d, r in P: o.add(lathe([(r, 0), (r * .96, .0006), (0, .0006)], lambda V: mix(CUT, '6a5a4c', smooth(np.hypot(V[:, 0], V[:, 2]), r * .6, r) * .6), METAL, 8 if not Q.lo else 4, 4).at(p, d))


@item('lock_u_cut', 1.2, 'lock bike metal cut', 'box')
def lock_u_cut(o):
    a = np.radians(np.linspace(180, 0, 8 if not Q.lo else 4)); r = .0080; T = lambda g: g.rx(90)      # XY plane -> ground, up = -Z
    o.add(T(_ubar(0)).mv(-.030, .0205, .085), tube([(-.0885, .0205, .085), (-.0885, .0150, .020)], r, BLK, PLASTIC, 8, 4, False)); p = np.array([-.0885, .0150, .020]); _faces(o, (p, unit(p - [-.0885, .0205, .085]), r))
    U = np.array([(-.0585, -.010, 0), *np.stack([.0585 * np.cos(a), .075 + .0585 * np.sin(a), 0 * a], 1).tolist(), (.0585, -.092, 0)]); g = tube(U, r, BLK, PLASTIC, 8, 4, (False, True)); W = lambda g_: g_.rx(-90).ry(-34).mv(.055, r, .005); o.add(W(g)); q = Item('x'); _faces(q, ((-.0585, -.010, 0), (0, -1, 0), r)); o.add(*[W(k) for k in q.g]); o.hold((0, 0, 0)); o.tip = (0, .01, 0)


@item('lock_chain_cut', 2.0, 'lock bike metal cloth cut', 'box')
def lock_chain_cut(o):
    y = .0140; a = spl([(-.026, y, .006), (-.080, y, .034), (-.135, y, .010), (-.165, y, -.050), (-.215, y, -.075)], 9, 5); b = spl([(.026, y, .004), (.075, y, -.034), (.125, y, -.022), (.150, y, .040), (.205, y, .062)], 9, 5); o.add(_sleeve(a, seed=3), _sleeve(b, seed=5), _padlock(0).rx(90).mv(0, .0125, .046))
    if not Q.lo:
        for P in (a, b): e = unit(P[-1] - P[-2]); o.add(lathe([(.0150, 0), (.0190, .007), (.0170, .006), (.0060, -.002)], '30343d', FABRIC, 7).at(P[-1], e), _ring(.0085, .0024, P[-1] + e * .010, (0, 1, .4), 1.55, e, 7, 100), _ring(.0085, .0024, P[0] - unit(P[1] - P[0]) * .009, (0, 1, .5), 1.55, unit(P[1] - P[0])))
    o.hold((0, 0, 0)); o.tip = (0, .02, 0)


@item('lock_cable_cut', .36, 'lock bike cut', 'box', tint=[.12, .34, .72])
def lock_cable_cut(o):
    y = .0126; a = spl([(-.036, y, 0), (-.090, y, -.030), (-.150, y, -.012), (-.180, y, .048), (-.140, y, .096)], 20, 5); b = spl([(.036, y, 0), (.085, y, .030), (.150, y, .026), (.205, y, -.018), (.255, y, -.022)], 20, 5)
    for P in (a, b):
        o.add(_coil(P, 5) if not Q.lo else tube(P, .0100, 'd0d0d0', TINT, 4, 4, False, crease=100)); e = unit(P[-1] - P[-2])
        if not Q.lo: o.add(*[tube([P[-1] + [.006 * cos(q), .004 * sin(q), 0], P[-1] + e * .013 + [.009 * cos(q), .007 * sin(q), .004 * sin(q)]], .0011, CUT, METAL, 3, 3) for q in (0, 2.1, 4.2)])
    o.add(_dials((0, .0148, 0), lambda g: g.rx(-70))); o.hold((0, 0, 0)); o.tip = (0, .02, 0)


# ---------------------------------------------------------------- tools
@item('bolt_cutter', 2.6, 'tool melee twohand heavy metal', 'box')
def bolt_cutter(o):
    """one handle in each hand, jaws in front of the thumbs"""
    c = .064; RD = lambda P: mix('c0241c', '8e1a14', smooth(noise(P * 40, 5), .55, .95))
    for s_ in (-1, 1):
        x = lambda v: c + s_ * v; o.add(sweep([(x(.064), .066, 0), (x(.052), .180, 0), (x(.029), .315, 0), (x(.021), .390, 0)], [.0090, .0085, .0110, .0150], [.0070, .0070, .0075, .0080], RD, PLASTIC, 8, 4, p=3), sweep([(x(.066), -.082, 0), (x(.066), -.074, 0), (x(.064), .060, 0), (x(.064), .072, 0)], [.0150, .0165, .0140, .0165], [.0150, .0165, .0140, .0165], BLK, RUBBER, 8, 4))
        o.add(prism([(x(.0015), .434), (x(.026), .430), (x(.031), .470), (x(.018), .522), (x(.0020), .540), (x(.0015), .512), (x(.0085), .494), (x(.0085), .476), (x(.0015), .466)], .0170, lambda P: mix('43464b', '9a9ea3', smooth(np.abs(P[:, 0] - c), .010, .002)), DARK, .0015 if not Q.lo else 0, 'z'))
    for z in (.0125, -.0125): o.add(prism([(c - .029, .352), (c + .029, .352), (c + .036, .392), (c + .026, .452), (c - .026, .452), (c - .036, .392)], .0060, '34373c', DARK, .0012 if not Q.lo else 0, 'z', c=(0, 0, z)))
    if not Q.lo: o.add(*[lathe([(.0085, 0), (.0085, .0050, .001), (0, .0050)], ST, METAL, 6, crease=20).rx(90 * k).mv(c + dx, y, .0150 * k) for k in (1, -1) for dx, y in ((.018, .378), (-.018, .378), (.014, .436), (-.014, .436))])
    o.grip2 = (2 * c, 0, 0); o.tip = (c, .535, 0)


@item('angle_grinder', 2.4, 'tool electric twohand metal', 'box')
def angle_grinder(o):
    """cordless, held like a stick: disc upright on the right, cuts downwards (+Z); second handle to the left"""
    n = 12 if not Q.lo else 6; Y_ = 'e0861a'; y1 = .152; o.add(sweep([(0, -.085, 0), (0, -.050, 0), (0, .030, 0), (0, .062, 0), (0, .078, 0), (0, .118, 0)], [.0270, .0245, .0250, .0320, .0345, .0320], [.0300, .0270, .0275, .0340, .0365, .0330], lambda P: np.where((P[:, 1] > .050)[:, None], rgb(Y_), rgb(BLK)), PLASTIC, n, n, p=2.6), rbox((.068, .066, .100), .008, BLK, PLASTIC, c=(0, -.118, .006)), rbox((.070, .012, .102), .003, Y_, PLASTIC, c=(0, -.092, .006)) if not Q.lo else None)
    o.add(rbox((.054, .072, .054), .012, lambda P: mix('9a9ea3', '6f7378', smooth(noise(P * 60, 2), .4, .9)), METAL, 2, c=(.002, y1, 0)), lathe([(.0200, 0), (.0200, .018)], '85898e', METAL, n, n).rz(90).mv(-.024, y1, 0))
    o.add(lathe([(.0110, .0), (.0625, .0010), (.0625, .0028), (.0110, .0040)], lambda P: mix('33302e', '8a6a4c', smooth(np.hypot(P[:, 0], P[:, 2]), .054, .0625)), MATTE, 20 if not Q.lo else 9, 9, 30).rz(90).mv(-.0435, y1, 0), lathe([(.0150, .0), (.0150, .0060, .001), (0, .0060)], ST, METAL, 6, 5, 20).rz(90).mv(-.0465, y1, 0))
    k = 9 if not Q.lo else 4; a = np.radians(np.linspace(100, 292, k)); f = lambda r, x: np.stack([np.full(k, x), y1 + r * np.cos(a), r * np.sin(a) * 1.], 1); O = [f(.0690, -.0385), f(.0690, -.0560)]; I_ = [f(.0675, -.0560), f(.0675, -.0385)]; g = loft(O, '7b7f84', METAL, (False, False), 80, closed=False); o.add(g, loft(I_, '5b5f64', METAL, (False, False), 80, closed=False), loft([f(.022, -.0385), f(.0690, -.0385)], '7b7f84', METAL, (False, False), 80, closed=False), loft([f(.0675, -.0390), f(.022, -.0390)], '5b5f64', METAL, (False, False), 80, closed=False))
    o.add(lathe([(.0110, .028), (.0200, .031), (.0200, .035), (.0145, .040), (.0160, .070), (.0145, .115), (.0165, .138), (.0100, .144), (0, .144)] if not Q.lo else [(.018, .028), (.015, .04), (.015, .142), (0, .144)], BLK, RUBBER, 10, 5, 45).rz(-90).mv(0, y1, 0))
    if not Q.lo: o.add(rbox((.016, .030, .006), .002, 'c4271c', PLASTIC, c=(0, .020, -.0290)), quad((0, -.120, .0567), (.027, 0, 0), (0, .0095, 0), A.uv('boreg')), quad((.0352, .094, 0), (0, 0, -.020), (0, .0070, 0), A.uv('boreg')))
    o.grip2 = (.092, y1, 0); o.tip = (-.0455, y1, .0625)


@item('pick_wire', .03, 'tool small', 'box')
def pick_wire(o):
    """bent wire and a small angled lever, both between the fingers"""
    o.add(rbox((.0022, .062, .0080), .001, '26282c', DARK, c=(0, -.004, 0)), tube([(0, .025, 0), (0, .092, .001), (0, .104, .004), (0, .110, .0085)], .0011, 'd6d9dc', METAL, 4, 3)); o.tip = (0, .11, .008)
    o.add(sweep([(.017, -.050, .004), (.017, .060, .004), (.016, .068, .004), (.002, .073, .004)], .0024, .0008, 'b4b8bc', METAL, 4, 3, up=(0, 0, 1)))
