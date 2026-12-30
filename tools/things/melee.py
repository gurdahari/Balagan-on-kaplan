"""Things to hit with. Shaft along +Y through the hand, `tip` = far end of the striking part, grip2 = place of the left hand.
Shafts for two hands reach from y -.24 to about +.62, for one hand from -.10 to +.60 (the clips swing2_* and swing_*)."""
from bake import *
import labels as A

STEEL = 'a6a9ae'


def shaft(prof, tex, col, n=10, lo=5, **k):
    """turned stick with a surface picture that runs along it"""
    return skin(lathe(prof, col, LABEL, n, lo, **k), A.uv(tex), 'y')
def nail(p, d, l=.07, r=.0019, col='8a7460'): p, d = np.array(p, float), unit(np.array(d, float)); return [tube([p, p + d * l], [r, r * .55], col, METAL, 5, 3, False), lathe([(0, -.001), (r * 2.2, -.001), (r * 2.2, .0008), (0, .0008)], col, METAL, 7, 4).at(p, -d)]


@item('broken_bottle', .22, 'glass sharp weapon melee throw', 'cyl')
def broken_bottle(o):
    """the beer bottle turned over at its `neck`: fits the same hand"""
    n = 16 if not Q.lo else 8; a = np.arange(n) / n * 2 * pi; J = np.array([.088, .101, .131, .109, .083, .090, .121, .140, .113, .089, .081, .098, .110, .092, .125, .096]); J = J if not Q.lo else J[::2]; y0 = .183; R = .0305; c0, c1 = rgb('5e2c0e'), rgb('c98a4a')
    ring_ = lambda r, y: np.stack([np.broadcast_to(r, (n,)) * np.sin(a), np.broadcast_to(y, (n,)).astype(float), np.broadcast_to(r, (n,)) * np.cos(a)], 1); w = .0030
    neck = [(.0100, .2215), (.0132, .2222), (.0144, .2210), (.0144, .2180), (.0134, .2155), (.0138, .195), (.0152, .175), (.0185, .160), (.0245, .146), (.0292, .131), (.0305, .118)] if not Q.lo else [(.0100, .2215), (.0142, .2215), (.0140, .190), (.0185, .160), (.0290, .131), (.0305, .118)]
    out = [ring_(r, y0 - y) for r, y in neck]; inn = [ring_(max(r - w, .009), y0 - y) for r, y in (neck[:3:-1] if not Q.lo else neck[:1:-1])]; rows = out + [ring_(R, J), ring_(R - w, J - .003)] + inn; k = len(out)
    def col(P): e = np.zeros(len(P)); i = np.arange(len(P)) // n; e[(i == k) | (i == k + 1)] = 1; return c0 * (1 - e[:, None]) + c1 * e[:, None]
    o.add(loft(rows, col, GLASS, (False, False), 46))
    if not Q.lo:                                                                  # what is left of the label
        u = A.uv('beer'); P, T, U = [], [], []
        for i, j in enumerate(range(5, 10)):
            for t, y in enumerate((.0795, max(J[j] - .012 - .006 * (i % 2), .0805))): P.append((( R + .0003) * sin(a[j]), y, (R + .0003) * cos(a[j]))); U.append((u[0] + (u[2] - u[0]) * (.5 + (j - 7) / 16), u[1] + (u[3] - u[1]) * (y0 - y - .034) / .07))
            if i: b = 2 * i; T += [(b - 2, b, b + 1), (b - 2, b + 1, b - 1)]
        o.add(G(P, T, (.93, .9, .86), LABEL, 80, uv=np.array(U)))
    o.tip = (0, .13, 0); o.ao = .3


@item('bat', .95, 'wood weapon melee heavy', 'box')
def bat(o):
    pr = [(0, -.2410), (.0235, -.2400, .006), (.0250, -.2280, .006), (.0150, -.2130, .008), (.0128, -.1500), (.0130, -.0400), (.0145, .0700), (.0185, .1800), (.0255, .3300), (.0318, .4500), (.0335, .5500), (.0322, .6050, .010), (.0200, .6230, .008), (0, .6240)]
    if Q.lo: pr = [(0, -.241), (.024, -.236), (.0135, -.212), (.0140, .070), (.0320, .450), (.0325, .608), (0, .624)]
    o.add(shaft(pr, 't_wood', lambda P: mix('f6cf98', 'c98f56', smooth(noise(P * [60, 9, 60], 3), .35, .95) * .8 + .2 * smooth(P[:, 1], .25, .6)), 14, 6, crease=60, rs=2))
    if not Q.lo:
        o.add(skin(lathe([(.0142, -.2100), (.0148, -.2080), (.0142, -.1500), (.0144, -.0400), (.0159, .0640), (.0150, .0665)], 'c9c4bc', RUBBER, 12, 6), A.uv('t_grip'), 'y')); o.add(lathe([(.0277, .3700), (.0325, .4700)], (1, 1, 1), LABEL, 14, 6, 80, 0, 0, 0, 360, A.uv('bat')).ry(90).sc(1.012, 1, 1.012))
        for q, y, h in ((40, .52, .05), (-75, .47, .07), (150, .56, .04)): o.add(decal(o.g[0], A.uv('t_grip', 1.5, .1, .2, .3, .6), (.03 * sin(radians(q)), y, .03 * cos(radians(q))), (.010 * cos(radians(q)), 0, -.010 * sin(radians(q))), (0, h / 2, 0), .0003, col=(1.5, 1.2, .9)))
    else: o.add(lathe([(.0150, -.208), (.0155, .065)], '2e2d2c', RUBBER, 14, 6), lathe([(.0277, .3700), (.0325, .4700)], (1, 1, 1), LABEL, 14, 6, 80, 0, 0, 0, 360, A.uv('bat')).ry(90).sc(1.03, 1, 1.03))
    o.grip2 = (0, -.145, 0); o.tip = (0, .615, 0)


@item('pipe', 1.35, 'metal weapon melee heavy', 'box')
def pipe(o):
    r = .0135; o.add(shaft([(.0095, -.2300), (.0118, -.2300), (.0120, -.2060), (r, -.2050), (r, .5450)] if not Q.lo else [(.0125, -.230), (r, -.2), (r, .545)], 't_rust', 'd4d7da', 10, 5, crease=40))
    o.add(shaft([(.0140, .5380), (.0178, .5400), (.0190, .5450), (.0190, .5860), (.0178, .5910), (.0100, .5915)] if not Q.lo else [(.0140, .539), (.0190, .542), (.0190, .589), (0, .5905)], 't_rust', 'b9b2ac', 10, 6, crease=30))
    if not Q.lo:
        o.add(lathe([(.0100, .5915), (.0100, .575), (0, .575)], '0b0a09', MATTE, 10).ao(0), lathe([(0, -.2150), (.0095, -.2150), (.0095, -.2300)], '0b0a09', MATTE, 10).ao(0))
        o.add(*[lathe([(.0120, y), (.0128, y + .0014), (.0120, y + .0028)], '8a8c8e', DARK, 10) for y in (-.2250, -.2200, -.2150, -.2100)])
    o.grip2 = (0, -.145, 0); o.tip = (0, .58, 0)


@item('plank', 1.1, 'wood weapon melee heavy', 'box')
def plank(o):
    top = [(.0290, .7050), (.0240, .7600), (.0190, .7250), (.0120, .8050), (.0060, .7480), (-.0010, .7750), (-.0060, .7150), (-.0140, .8300), (-.0200, .7400), (-.0250, .7700), (-.0290, .6900)] if not Q.lo else [(.0290, .70), (.012, .805), (-.004, .73), (-.014, .83), (-.029, .69)]
    out = [(-.0290, -.2350), (.0290, -.2350)] + top; g = prism(out, .0195, lambda P: mix('e6c79c', 'fff2d6', smooth(P[:, 1], .66, .74)), LABEL, .0016, 'x'); g = g.paint(lambda P, C: C * (1 - .35 * smooth(noise(P * [30, 7, 30], 5), .55, .9) * (P[..., 1:2] < .66)[..., 0])[..., None]); o.add(skin(g, A.uv('t_board'), 'box', along='y'))
    if not Q.lo:
        o.add(prism([(.0290, .700), (.0215, .7450), (.0160, .7120), (.0060, .7900), (.0, .7300), (-.0100, .7600), (-.0200, .7050), (-.0290, .690), (-.029, .60), (.029, .60)], .0090, 'f6deb4', WOOD, 0, 'x', c=(.0055, .0, 0)))
        o.add(nail((-.0100, .5700, .0120), (1, .10, .05), .072), nail((-.0100, .6120, -.0130), (1, -.06, -.12), .066), nail((.0100, .6480, .0060), (-1, .22, .10), .060))
    else: o.add(tube([(-.012, .57, .012), (.060, .577, .015)], .002, '8a7460', METAL, 3, 3, False), tube([(-.012, .612, -.013), (.055, .608, -.02)], .002, '8a7460', METAL, 3, 3, False))
    o.grip2 = (0, -.145, 0); o.tip = (0, .78, 0)


# ---------------------------------------------------------------- a bottle taken by its neck
for _n, _k, _h in (('beer_bottle', .078, .26), ('beer_green', .078, .26), ('wine_bottle', .135, .30), ('arak_bottle', .118, .29)): alias(_n + '_club', _n, ((1, 0, 0), 180), (0, {'beer_bottle': .183, 'beer_green': .183}.get(_n, _k + .105), 0), tags='bottle glass breakable throw melee')


# ---------------------------------------------------------------- tools
def chips(paint, bare, sd=3, lo=.62, hi=.72, f=(60, 26, 60)): return lambda P: mix(paint, bare, smooth(noise(P * f, sd) * .7 + noise(P * 190, sd + 1) * .3, lo, hi))


@item('crowbar', 1.9, 'metal weapon melee heavy tool', 'box')
def crowbar(o):
    r = .0098; top = rpath([(0, .4000, 0), (0, .4900, 0, .040), (0, .5000, .0780, .030), (0, .4450, .1080)], None, 4, 2); bot = [(0, -.1480, -.0200), (0, -.1200, -.0090), (0, -.0880, 0)]
    o.add(skin(sweep([(0, -.0880, 0), (0, .1500, 0), (0, .4000, 0)], r, r, 'e0402f', LABEL, 6, 4, caps=False, crease=30), A.uv('t_rust'), 'y'))
    f = lambda d: np.interp(d, [0, .45, .75, 1], [r, r, .0125, .0165]); g = lambda d: np.interp(d, [0, .45, .75, 1], [r, r, .0070, .0016]); o.add(sweep(top, f, g, lambda P: mix('93281f', 'aeb2b6', smooth(P[:, 2], .040, .075)), METAL, 6, 4, crease=30), sweep(bot, [.0155, .0125, r], [.0016, .0060, r], lambda P: mix('aeb2b6', '93281f', smooth(P[:, 1], -.115, -.088)), METAL, 6, 4, crease=30))
    if not Q.lo: o.add(prism([(-.0022, .0), (.0022, .0), (.0052, .0300), (-.0052, .0300)], .0040, '15161a', MATTE, 0, 'z').tf(look((0, -.62, .78), (1, 0, 0)) @ Ry(90)).mv(0, .4620, .0985).ao(0))
    o.grip2 = (0, .160, 0); o.tip = (0, .470, .100)


@item('wrench', .72, 'metal weapon melee tool', 'box')
def wrench(o):
    c = lambda P: mix('b2b6ba', '7c7f84', smooth(noise(P * [50, 30, 50], 6), .5, .95)); b = .0016
    body = [(-.0100, -.0980, .008), (.0100, -.0980, .008), (.0072, -.0600, .02), (.0078, .0450, .03), (.0120, .0900, .02), (.0275, .1130, .012), (.0310, .1400, .012), (.0270, .1720, .006), (.0120, .1760, .003), (.0100, .1420, .003), (-.0100, .1380, .002), (-.0270, .1340, .008), (-.0230, .1080, .010), (-.0098, .0850, .02), (-.0072, -.0500, .02)]
    o.add(prism(body, .0125, c, METAL, b, 'x', holes=[[(-.0040, -.0905, .004), (.0040, -.0905, .004), (.0040, -.0825, .004), (-.0040, -.0825, .004)]] if not Q.lo else (), rs=2))
    o.add(prism([(-.0050, .1360), (-.0062, .1500), (-.0068, .1740, .003), (-.0180, .1750, .008), (-.0300, .1560, .010), (-.0280, .1330, .004)], .0112, c, METAL, b, 'x', rs=2))
    if not Q.lo:
        o.add(prism([(-.0052, -.0700, .0028), (.0052, -.0700, .0028), (.0052, .0500, .0028), (-.0052, .0500, .0028)], .0132, '55585c', DARK, 0, 'x', rs=2)); o.add(lathe([(.0058, -.0080), (.0066, -.0060), (.0058, -.0040), (.0066, -.0020), (.0058, 0), (.0066, .0020), (.0058, .0040), (.0066, .0060), (.0058, .0080)], '6e7175', METAL, 9).rx(84).mv(0, .1240, -.0080))
    o.tip = (0, .172, 0)


@item('hammer', .78, 'wood metal weapon melee tool', 'box')
def hammer(o):
    ys, hx, hz = [-.1150, -.1080, -.0700, .0, .0700, .1500, .1950, .2120], [.0085, .0120, .0125, .0125, .0105, .0095, .0100, .0098], [.0110, .0165, .0170, .0165, .0135, .0125, .0145, .0145]; k = seg(10, 5)
    o.add(skin(loft([np.insert(ring(a, b, 10, 5, 2.4), 1, y, 1) for y, a, b in zip(ys, hx, hz)] if not Q.lo else [np.insert(ring(a, b, 10, 5, 2.4), 1, y, 1) for y, a, b in ((-.115, .011, .0155), (.02, .0122, .016), (.212, .0098, .0140))], lambda P: mix('a5392b', 'e2b474', smooth(P[:, 1], -.052, -.050)), LABEL, (True, True), 50), A.uv('t_wood'), 'y', u=(.2, .6)))
    h = lambda P: mix('5a5d62', 'b4b8bc', smooth(np.maximum(P[:, 2] - .040, -.055 - P[:, 2]), 0, .010)); y = .2020
    o.add(rbox((.0250, .0300, .0380), .0030, '4a4d52', DARK).mv(0, y, 0), lathe([(.0125, .0150), (.0105, .0230), (.0108, .0300), (.0150, .0340, .001), (.0155, .0500, .0015), (.0140, .0530), (0, .0530)] if not Q.lo else [(.0125, .015), (.0108, .03), (.0155, .034), (.0150, .053), (0, .053)], lambda P: mix('4a4d52', 'b9bdc1', smooth(P[:, 1], .030, .036)), METAL, 12, 6).tf(Rx(90)).mv(0, y, 0))
    for s_ in (1, -1): o.add(sweep(spl([(.0060 * s_, y + .001, -.0160), (.0072 * s_, y + .0020, -.0380), (.0100 * s_, y - .0100, -.0640), (.0125 * s_, y - .0330, -.0840)], 6, 3), lambda d: np.interp(d, [0, .4, 1], [.0060, .0058, .0045]), lambda d: np.interp(d, [0, .3, 1], [.0125, .0080, .0012]), lambda P: mix('4a4d52', 'b0b4b8', smooth(-P[:, 2], .030, .060)), METAL, 6, 4, crease=40))
    o.tip = (0, y, .050); o.grip2 = None


def _broom(o, col='2f6f9e'):
    y1 = .1000; y0 = -1.2350
    o.add(lathe([(0, y0), (.0115, y0), (.0115, y1 - .012), (.0100, y1 - .003, .002), (0, y1)] if not Q.lo else [(.0115, y0), (.0115, y1), (0, y1)], lambda P: mix(col, 'c9ccd0', smooth(noise(P * [60, 9, 60], 4), .72, .80)), PLASTIC, 9, 5))
    if not Q.lo: o.add(lathe([(.0125, y1 - .055), (.0135, y1 - .052), (.0135, y1 - .006), (.0100, y1 + .003), (0, y1 + .004)], '26282b', RUBBER, 9)); o.add(lathe([(.0210, y0 - .004), (.0195, y0 + .035), (.0140, y0 + .055), (.0118, y0 + .056)], 'b3352b', PLASTIC, 9))
    o.add(rbox((.300, .030, .052), .008, 'b3352b', PLASTIC).mv(0, y0 - .008, 0)); yb = y0 - .022
    for i, z in enumerate((-.0165, 0, .0165) if not Q.lo else (0,)):                 # rows of bristles that spread a little
        w = .009 if not Q.lo else .024; n = 12 if not Q.lo else 1; x = np.linspace(-.143, .143, n + 1); lo_, hi = [], []
        rows = [np.array([(-.143, yb, z - w), (.143, yb, z - w), (.143, yb, z + w), (-.143, yb, z + w)]), np.array([(-.158, yb - .078, z * 1.5 - w), (.158, yb - .078, z * 1.5 - w), (.158, yb - .078, z * 1.5 + w), (-.158, yb - .078, z * 1.5 + w)])]
        o.add(loft(rows[::-1], lambda P: mix('2b2d30', '4d5054', noise(P * [260, 5, 60], 3 + i)), FABRIC, (True, False), 30))
    if not Q.lo:
        r = np.random.default_rng(7)                                              # single bunches break the straight lower line
        for k in range(26): x = -.150 + .300 * r.random(); z = (r.random() - .5) * .058; o.add(G([(x * .92 - .004, yb - .040, z * .8), (x * .92 + .004, yb - .040, z * .8), (x + (r.random() - .5) * .02, yb - .084 - .010 * r.random(), z * 1.1)], [[0, 1, 2], [0, 2, 1]], '3a3d40', FABRIC))
    o.grip2 = (0, -.22, 0); o.tip = (0, yb - .078, 0)


@item('broom', .85, 'broom plastic weapon melee heavy tool twohand', 'box')
def broom(o): _broom(o)
alias('broom_club', 'broom', ((1, 0, 0), 180), (0, -.140, 0), grip2=[0, -.145, 0])


# ---------------------------------------------------------------- umbrellas and a walking stick
def crook(o, col, y0, r=.0115, R=.030, m=WOOD):
    """J-shaped handle that starts at y0 and turns forward below"""
    a = np.radians(np.linspace(0, 195, seg(9, 4))); P = np.r_[[(0, y0 + .070, 0), (0, y0 + .02, 0)], np.stack([0 * a, y0 - R * np.sin(a), R - R * np.cos(a)], 1)]; o.add(tube(P, r, col, m, 9, 5, 'dome'))


@item('umbrella_closed', .55, 'umbrella fabric weapon melee', 'box', tint=[.09, .10, .13])
def umbrella_closed(o):
    crook(o, lambda P: mix('5a3216', '7d4a24', noise(P * [40, 12, 40], 3)), -.035); n = 16 if not Q.lo else 8; a = np.arange(n) / n * 2 * pi
    o.add(lathe([(.0060, .020), (.0060, .790), (.0045, .845), (0, .847)] if not Q.lo else [(.006, .02), (.006, .79), (0, .847)], 'a9adb2', METAL, 7, 4)); R = []                      # shaft and ferrule
    for y, r, d in ((.085, .0250, .22), (.120, .0275, .20), (.260, .0255, .16), (.300, .0215, .10), (.340, .0245, .16), (.560, .0190, .16), (.760, .0100, .06), (.795, .0070, 0)) if not Q.lo else ((.085, .0260, .16), (.300, .0230, 0), (.560, .0190, 0), (.795, .0070, 0)): q = r * (1 + d * np.where(np.arange(n) % 2, 1, -1)); w = a + .9 * (y - .085); R.append(np.stack([q * np.sin(w), np.full(n, y) + (.012 * np.where(np.arange(n) % 2, 1, -1) if y < .09 else 0), q * np.cos(w)], 1))
    o.add(loft(R, lambda P: mix('ffffff', '9a9a9a', smooth(np.hypot(P[:, 0], P[:, 2]), .024, .012) * .8), TINT, (True, False), 70))
    if not Q.lo: o.add(lathe([(.0232, .291), (.0238, .292), (.0238, .308), (.0232, .309)], 'e6e6e6', TINT, 12), rbox((.010, .012, .004), .001, 'a9adb2', METAL, c=(0, .300, .0240)))
    o.tip = (0, .84, 0)


@item('umbrella_open', .55, 'umbrella fabric worn', 'cyl', tint=[.09, .10, .13])
def umbrella_open(o):
    crook(o, lambda P: mix('5a3216', '7d4a24', noise(P * [40, 12, 40], 3)), -.035); o.add(lathe([(.0055, .020), (.0055, .800), (.0040, .850), (0, .851)] if not Q.lo else [(.0055, .02), (.0055, .8), (0, .851)], 'a9adb2', METAL, 6, 4)); n, R, Y0, H = 8, .52, .800, .235; k = 2 if not Q.lo else 1; m = n * k
    def ringat(t):                                                                # t = 0 top .. 1 rim, cloth sags between the ribs
        a = np.arange(m) / m * 2 * pi; r = R * t; sag = (0 if k == 1 else 1) * (np.arange(m) % k == 1); f = 1 - .055 * sag * t; return np.stack([r * f * np.sin(a), np.full(m, Y0 - H * (1 - np.cos(t * 1.25)) / (1 - cos(1.25))) + .018 * sag * t * t, r * f * np.cos(a)], 1)
    ts = (1, .78, .5, .22, .03) if not Q.lo else (1, .55, .04); U = [ringat(t) for t in ts]; o.add(loft(U, lambda P: mix('ffffff', 'e8e8e8', noise(P * 9, 3)), TINT, (False, True), 75), loft([q - [0, .0015, 0] for q in U][::-1], 'a8a8a8', TINT, (True, False), 75))
    if not Q.lo:
        for i in range(n):
            a = 2 * pi * i / n; d = np.array([sin(a), 0, cos(a)]); y = lambda t: Y0 - H * (1 - cos(t * 1.25)) / (1 - cos(1.25)); o.add(tube([d * R * t + [0, y(t) - .004, 0] for t in (.03, .5, 1.)], .0016, 'c4c8cc', METAL, 3, 3, False, up=(0, 1, 0)), tube([(d[0] * .010, .560, d[2] * .010), d * R * .5 + [0, y(.5) - .005, 0]], .0015, 'c4c8cc', METAL, 3, 3, False)); e = d * R + [0, y(1.) - .002, 0]; o.add(ball(.004, .004, .004, 'd8dadc', METAL, 5, 3, c=e))
        o.add(lathe([(.0090, .545), (.0100, .550), (.0100, .575), (.0070, .580)], '26282b', PLASTIC, 8))
    o.ao = .6; o.box = ((0, .69, 0), (R, .16, R)); o.tip = (0, .85, 0)


@item('cane', .45, 'cane wood weapon melee', 'box')
def cane(o):
    """walking stick: the fist lies on the crook, the stick goes down along the arm"""
    c = lambda P: mix('6e4322', '9a6433', noise(P * [50, 50, 9], 3)); a = np.radians(np.linspace(0, 150, seg(8, 4))); R = .052; P = np.r_[[(0, .062, .80), (0, .062, .30), (0, .062, .055)], np.stack([0 * a, .010 + R * np.cos(a), .030 - .036 * np.sin(a)], 1)]
    g = tube(P, np.r_[.0085, .0105, .0115, np.full(len(a), .0125)], c, WOOD, 9, 5, 'dome'); o.add(g, lathe([(.0125, 0), (.0130, .006), (.0115, .030), (.0088, .032)], '1c1c1d', RUBBER, 9, 5).rx(-90).mv(0, .062, .812)); o.tip = (0, .062, .80)
    if not Q.lo: o.add(lathe([(.0122, 0), (.0126, .001), (.0126, .012), (.0122, .013)], 'c9a44a', METAL, 10).rx(90).mv(0, .062, .060))
alias('cane_club', 'cane', ((1, 0, 0), 90), (0, .690, -.062))


# ---------------------------------------------------------------- kitchen
@item('frying_pan', 1.6, 'metal weapon melee kitchen', 'box')
def frying_pan(o):
    c = lambda P: mix('2a2b2e', '46484c', smooth(noise(P * 40, 6), .4, .95)); i = lambda P: mix('1d1d1f', '6b6d70', smooth(noise(P * [30, 90, 30], 8), .62, .95) * .7); n = 24
    o.add(lathe([(0, 0), (.0980, 0, .010), (.1260, .0440)] if not Q.lo else [(0, 0), (.1, .002), (.126, .044)], c, DARK, n, 10, 40, 3).rx(-90).mv(0, .2360, .0200), lathe([(.1260, .0440), (.1270, .0460), (.1245, .0465), (.0950, .0048, .010), (0, .0040)] if not Q.lo else [(.126, .044), (.0975, .005), (0, .005)], i, DARK, n, 10, 40, 3).rx(-90).mv(0, .2360, .0200))
    h = [(0, .1130, -.0140), (0, .0850, -.0060), (0, .0550, 0), (0, -.0300, 0), (0, -.0800, -.0020), (0, -.0920, -.0030)]; o.add(sweep(h, [.0170, .0095, .0100, .0125, .0125, .0070], [.0060, .0055, .0075, .0085, .0080, .0050], c, DARK, 8, 4, p=3))
    if not Q.lo: o.add(*[lathe([(.0050, 0), (0, 0)], '08080a', MATTE, 7).rx(s_ * 90).mv(0, -.0800, -.0020 + .0086 * s_).ao(0) for s_ in (1, -1)])
    o.tip = (0, .30, .020)


@item('kitchen_knife', .18, 'metal sharp weapon melee kitchen', 'box')
def kitchen_knife(o):
    k = 9 if not Q.lo else 4; t = np.linspace(0, 1, k); y = .0640 + .2050 * t; sp = np.where(t < .55, -.0130, -.0130 + .0170 * smooth(t, .55, 1.05)); ed = .0300 - .0260 * np.clip(t, 0, 1) ** 3.2; ed[-1] = sp[-1] + .0004; w = .0012 * (1 - .75 * t)
    R = [np.array([(-w[i], y[i], sp[i]), (0, y[i], ed[i]), (w[i], y[i], sp[i])]) for i in range(k)]; o.add(loft([r[::-1] for r in R], lambda P: mix('c8ccd0', 'f2f4f6', smooth(P[:, 2], .004, .020)), METAL, (True, True), 25))
    o.add(sweep([(0, -.0600, .0050), (0, -.0520, .0040), (0, -.0100, .0), (0, .0450, .0), (0, .0600, .0)], [.0060, .0085, .0088, .0080, .0070], [.0110, .0150, .0125, .0125, .0140], '1d1d20', PLASTIC, 8, 5, p=3), rbox((.0125, .0070, .0270), .0015, 'c4c8cc', METAL, c=(0, .0620, .0015)))
    if not Q.lo: o.add(*[lathe([(.0030, 0), (.0026, .0006), (0, .0006)], 'd0d4d8', METAL, 7).rz(-90 * s_).mv(.0086 * s_, yy, .001) for yy in (-.036, -.004, .028) for s_ in (1, -1)])
    o.tip = (0, .268, .002)


# ---------------------------------------------------------------- sport and music
@item('golf_club', .42, 'metal sport weapon melee heavy', 'box')
def golf_club(o):
    o.add(lathe([(0, -.2450), (.0135, -.2440, .003), (.0125, -.2000), (.0095, .0300), (.0100, .0320), (.0070, .0330)], lambda P: mix('1c1d20', '2e3034', smooth(np.sin(P[:, 1] * 420), .2, .8)), RUBBER, 9, 5), lathe([(.0060, .0330), (.0046, .7900)], 'c6cace', METAL, 7, 4), lathe([(.0066, .7600), (.0072, .7620), (.0072, .8250), (0, .8300)], 'b0b4b8', METAL, 8, 4))
    out = [(-.0060, .7900, .003), (-.0060, .8330, .006), (.0750, .8460, .012), (.0880, .8200, .014), (.0780, .7830, .010), (.0140, .7930, .008)]; g = prism(out, .0130, lambda P: mix('c4c8cc', '8d9196', smooth(noise(P * 80, 4), .5, .9)), METAL, .0022, 'x', rs=2).map(lambda P: P + np.c_[(P[:, 1] - .79) * -.35, 0 * P[:, 0], 0 * P[:, 0]]); o.add(g)
    if not Q.lo: o.add(*[quad((.0068 - (yy - .79) * .35, yy, .046), (0, 0, -.026), (-.0004, .0009, 0), None, '3c3f43', MATTE) for yy in np.linspace(.800, .832, 6)])
    o.grip2 = (0, -.145, 0); o.tip = (0, .815, .045)


@item('matkot', .33, 'wood sport weapon melee', 'box')
def matkot(o):
    """beach bat; the ball is hit with the palm side"""
    k = 22 if not Q.lo else 9; a = np.radians(np.linspace(-150, 150, k)); P = [(.1080 * sin(q), .2230 + .1180 * cos(q)) for q in a]; out = [(-.0135, -.0750, .006), (-.0125, .0900)] + P[:: 1] + [(.0125, .0900), (.0135, -.0750, .006)]; out = out[::-1]
    o.add(prism(out, .0100, 'f0c98e', WOOD, .0015, 'x', capuv=A.uv('matkot'), capm=LABEL, capcol=(1, 1, 1)))
    o.add(*[prism([(-.0150, -.0730, .004), (.0150, -.0730, .004), (.0145, .0560), (-.0145, .0560)], .0060, '1e5fa8', RUBBER, .0015, 'x', c=(.0072 * s_, 0, 0)) for s_ in (1, -1)]); o.tip = (.005, .30, 0)


@item('skateboard', 2.6, 'wood sport weapon melee heavy', 'box')
def skateboard(o):
    from shapely.geometry import LineString
    W, H, h = .205, .80, .105; n = 14 if not Q.lo else 7; S_ = LineString([(0, -H / 2 + W / 2), (0, H / 2 - W / 2)]).buffer(W / 2, quad_segs=4 if not Q.lo else 2)
    f = lambda P: np.stack([P[:, 0], P[:, 2] + .075 * smooth(np.abs(P[:, 1]), .235, .43) ** 1.3 + .010 * (P[:, 0] / .1) ** 2, P[:, 1]], 1)
    g = panel(S_, .0110, 'c9945a', WOOD, .103 if not Q.lo else .21, .10 if not Q.lo else .2, 0, 60); N = g.fn[:, 2]; g = g.map(f).inv()       # x-y plate, thickness z -> floor position with +Y up
    top, bot, side = g.sel(N > .9), g.sel(N < -.9), g.sel(np.abs(N) <= .9); top = top.new(C=np.full_like(top.C, .13)).mat(FABRIC); u = A.uv('skate'); q = bot.P[bot.T]; bot = bot.new(U=rect_uv(u, .5 + q[..., 2] / H, .5 + q[..., 0] / W), C=np.ones_like(bot.C)).mat(LABEL)
    o.add(*[x.mv(0, h, 0) for x in (top, bot, side)])
    for z in (-.215, .215):
        o.add(rbox((.054, .010, .080), .002, '8d9196', METAL, c=(0, h - .011, z)), prism([(-.030, h - .016), (.030, h - .016), (.012, .036), (-.012, .036)], .030, 'a4a8ac', METAL, .003, 'x', c=(0, 0, z)), tube([(-.075, .027, z), (.075, .027, z)], .0075, 'a4a8ac', METAL, 7, 4))
        for s_ in (1, -1): o.add(lathe([(0, -.0150), (.0095, -.0145), (.0100, -.0150), (.0225, -.0160), (.0270, -.0110), (.0270, .0110), (.0225, .0160), (.0100, .0150), (.0095, .0145), (0, .0150)] if not Q.lo else [(0, -.016), (.0265, -.013), (.0265, .013), (0, .016)], lambda P: mix('e8e2d2', '3c3d40', (np.hypot(P[:, 0], P[:, 2]) < .0098) * 1.), RUBBER, 10, 6).rz(90).mv(.083 * s_, .027, z))
        if not Q.lo: o.add(*[lathe([(.0035, 0), (0, .0008)], 'c0c4c8', METAL, 6).mv(x, h + .0058, z + zz) for x in (-.021, .021) for zz in (-.027, .027)])
    o.hold((-W / 2 + .018, h, -.180), (0, 0, 1), (1, 0, 0)); o.grip2 = (-W / 2 + .018, h, -.300); o.tip = (0, h, H / 2)


@item('guitar', 1.9, 'guitar wood music weapon melee heavy', 'box')
def guitar(o):
    """play position: origin = middle of the body, neck along +Y, strings to +Z"""
    wd, D = (lambda P: mix('6e3517', '8f4c22', noise(P * [9, 40, 9], 3))), .096; n = 24 if not Q.lo else 13; t = np.linspace(0, pi, n); y = -.225 + .470 * (1 - np.cos(t)) / 2; u = (y + .225) / .470
    w = np.interp(u, [0, .03, .10, .22, .34, .46, .56, .66, .78, .90, .97, 1], [0, .085, .148, .190, .190, .150, .122, .124, .142, .118, .060, 0]); w[0] = w[-1] = 0; from scipy.interpolate import PchipInterpolator as Pc; w = Pc([0, .03, .10, .22, .34, .46, .56, .66, .78, .90, .97, 1], [0, .085, .148, .190, .190, .150, .122, .124, .142, .118, .060, 0])(u); R_ = np.r_[np.c_[w, y], np.c_[-w[-2:0:-1], y[-2:0:-1]]]
    o.add(prism(R_, D, wd, WOOD, .0025, 'z', caps=(True, False), crease=60)); f = prism(R_, .0015, lambda P: mix('e6b873', 'd99f58', smooth(np.abs(P[:, 0]), .10, .19)), WOOD, 0, 'z', crease=60, caps=(False, True), wall=False).mv(0, 0, D / 2 - .0006); o.add(f)
    if not Q.lo: o.add(prism(R_, .0040, '1d120b', WOOD, .0012, 'z', crease=60, caps=(False, False)).sc(1.004, 1.003, 1).mv(0, 0, D / 2 - .0018))
    z = D / 2 + .0010; o.add(quad((0, .035, z + .0004), (.052, 0, 0), (0, .052, 0), A.uv('rosette'), off=.0002) if Q.lo else lathe([(.0530, 0), (0, 0)], (1, 1, 1), MATTE, 18).rx(90).mv(0, .035, z + .0006).paint(lambda P, C: np.where((np.hypot(P[..., 0], P[..., 1] - .035) < .045)[..., None], rgb('0c0806'), rgb('0c0806'))))
    if not Q.lo: o.add(*[lathe([(b, .0004), (a, .0004)], c, WOOD, 18).rx(90).mv(0, .035, z + .0003).ao(0) for a, b, c in ((.0440, .0485, 'e9d3a4'),)])
    o.add(rbox((.160, .026, .008), .003, '2a1a12', WOOD, c=(0, -.105, z + .003)), rbox((.076, .003, .005), 0, 'ece6d6', PLASTIC, c=(0, -.102, z + .009)) if not Q.lo else None)
    yn, z1 = .590, z + .010; o.add(sweep([(0, .215, z - .012), (0, .400, z - .006), (0, yn, z - .004)], [.0290, .0260, .0225], [.0200, .0135, .0120], wd, WOOD, 8, 5, p=2.4)); o.add(prism([(-.0275, .118), (.0275, .118), (.0220, yn), (-.0220, yn)], .0070, '2a1a12', WOOD, .001, 'z', c=(0, 0, z + .0055)))
    hd = prism([(-.0220, .0), (.0220, .0), (.0370, .040, .01), (.0340, .185, .01), (.0, .178), (-.0340, .185, .01), (-.0370, .040, .01)], .0150, wd, WOOD, .002, 'z', rs=1).rx(-13).mv(0, yn - .002, z - .001); o.add(hd, rbox((.045, .005, .010), .001, 'ece6d6', PLASTIC, c=(0, yn, z + .0085)))
    if not Q.lo:
        o.add(*[quad((0, yn - .47 * (1 - 2 ** (-i / 6.)) * 1.32, z + .0092), (.0235 + .0035 * (1 - 2 ** (-i / 6.)), 0, 0), (0, .0010, 0), None, 'c9ccd0', METAL) for i in range(1, 11)])
        for i in range(6): x = (i - 2.5) / 2.5; s_ = 1 if i < 3 else -1; b = np.array([.028 * x, -.102, z + .0118]); a = np.array([.0185 * x, yn, z + .0138]); o.add(tube([b, a], .00055 if i > 2 else .0008, 'd8dade', METAL, 3, 3, False, up=(0, 0, 1)))
        for i in range(3):
            for s_ in (1, -1): p = Rx(-13) @ np.array([.040 * s_, .055 + .045 * i, -.002]) + [0, yn - .002, z - .001]; o.add(rbox((.016, .007, .011), 0, 'e8e4da', PLASTIC, c=p + [.012 * s_, 0, 0]), tube([p - [.006 * s_, 0, 0], p + [.006 * s_, 0, 0]], .003, 'c0c4c8', METAL, 5, 3))
    else: o.add(quad((0, .245, z + .0122), (.024, 0, 0), (0, .345, 0), None, '8d8a84', METAL))
    o.meta['at'] = 'back'; o.tip = (0, -.225, 0)
alias('guitar_club', 'guitar', ((1, 0, 0), 180), (0, .520, .055), at=None, grip2=[0, -.075, 0])
