"""Things that stand or lie in the street and fly when somebody is angry. Modelled as they stand on the floor, `hold` says where the hand takes them."""
from bake import *
import labels as A

WHITE = 'eeece4'


def flat(path, w, t, col, m=PLASTIC, up=(0, 1, 0), caps=True, crease=40, k=1.):
    """bar with a flat section (width w, thickness t) along a path; `up` = side of the thickness"""
    ws = np.broadcast_to(np.asarray(w, float), (len(path),)); s_ = np.array([(-t / 2, -.5), (t / 2, -.5), (t / 2, .5), (-t / 2, .5)]); P = np.asarray(path, float); T, X, Y = frames(P, False, up); return loft([P[i] + s_[:, :1] * X[i] + s_[:, 1:] * ws[i] * Y[i] for i in range(len(P))], col, m, (caps, caps), crease)


def dirty(g, y0=.0, y1=.35, k=.30, f=22, seed=2): return g.paint(lambda P, C: C * (1 - k * smooth(noise(P * f, seed), .35, .9) * (1 - smooth(P[..., 1], y0, y1)))[..., None])


@item('chair_plastic', 2.4, 'plastic chair seat weapon melee throw heavy', 'box')
def chair_plastic(o):
    """the white garden chair of every balcony, kiosk and demonstration"""
    from shapely.geometry import Polygon, LineString
    W = WHITE; g = []; L0, rec = .400, -15.
    n = 6 if not Q.lo else 2; out = Polygon([(-.190, 0), (.190, 0), (.215, .30), (.205, .372), (.150, .398), (0, .410), (-.150, .398), (-.205, .372), (-.215, .30)]); x = [(-1 + 2 * (i + .5) / n) for i in range(n)]; w = .0135 if not Q.lo else .034
    for q in x: out = out.difference(LineString([(q * .148, .075), (q * .176, .315)]).buffer(w, quad_segs=2 if not Q.lo else 1))
    back = panel(out, .0050, W, PLASTIC, .075 if not Q.lo else None, None, 0, 60).map(bend_x(-1 / .62)).rx(rec).mv(0, .425, -.200); g.append(back)
    top = np.array([(-.215, .30, 0), (-.206, .372, 0), (-.150, .399, 0), (0, .411, 0), (.150, .399, 0), (.206, .372, 0), (.215, .30, 0)]); top = top if not Q.lo else top[[0, 2, 4, 6]]; a = -top[:, 0] / .62; top = np.c_[.62 * np.sin(-a), top[:, 1], .62 * (1 - np.cos(a))]; g.append(tube(top, .0075, W, PLASTIC, 6, 3, True).rx(rec).mv(0, .425, -.200))
    def seat(u, v): x_, z = (u - .5) * 2, v; b = .215 + .020 * (1 - z); return np.stack([x_ * b, .432 - .012 * z - .016 * (1 - x_ ** 2) * np.sin(np.clip(z, 0, 1) * pi) - .030 * smooth(1 - z, .88, 1.), .235 - .440 * z], -1)
    g.append(sheet(seat, 6, 6, W, PLASTIC, (2, 2), .0055))
    if not Q.lo: g += [prism(rct_(.232 * s_ - .002, -.200, .232 * s_ + .002, .215), .034, W, PLASTIC, ax='y', c=(0, .4130, 0)).map(lambda P: P * np.c_[1 - .1 * (P[:, 2] < 0), np.ones(len(P)), np.ones(len(P))]) for s_ in (1, -1)] + [rbox((.42, .030, .004), 0, W, PLASTIC, c=(0, .403, .226)), rbox((.39, .032, .004), 0, W, PLASTIC, c=(0, .4100, -.203))]
    def leg(p, q, a, b, tq=None):                                                 # angle section, open to the inside
        t = .0055; sx = -np.sign(p[0]); sz = -np.sign(p[2] - .02); sec = lambda c, w_: np.array([(c[0], c[1], c[2]), (c[0] + sx * w_, c[1], c[2]), (c[0] + sx * w_, c[1], c[2] + sz * t), (c[0] + sx * t, c[1], c[2] + sz * t), (c[0] + sx * t, c[1], c[2] + sz * w_), (c[0], c[1], c[2] + sz * w_)]); R = [sec(q, b), sec(p, a)]; f = sx * sz < 0
        R = [r if f else r[::-1] for r in R]; return loft(R, W, PLASTIC, (True, False), 30)
    for s_ in (1, -1):
        g += [leg((.268 * s_, .640, .150), (.262 * s_, 0, .245), .052, .036), leg((.212 * s_, .430, -.205), (.235 * s_, 0, -.262), .056, .036)]
        g.append(flat(spl([(.246 * s_, .640, .185), (.250 * s_, .655, .120), (.248 * s_, .662, -.060), (.205 * s_, .672, -.235)], 6, 3), [.050, .054, .052, .048, .042, .032] if not Q.lo else [.05, .05, .034], .010, W))
    o.add(*[dirty(q, .0, .45, .35) for q in g]); o.hold((-.0725, .806, -.302), (-1, 0, 0), (0, -1, 0)); o.grip2 = (.0725, .806, -.302); o.tip = (0, .03, 0)


def rct_(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


@item('chair_cafe', 4.2, 'metal wood chair seat weapon melee throw heavy', 'box')
def chair_cafe(o):
    """stacking chair of a pavement cafe: bent steel tube, wooden slats"""
    K_ = '3a4a48'; r = .0105; g = []
    for s_ in (1, -1):
        g += [tube(rpath([(.205 * s_, .004, .225), (.190 * s_, .445, .195), (.186 * s_, .452, -.180)], .035, 3, 1), r, K_, DARK, 7, 4), tube(rpath([(.212 * s_, .004, -.255), (.190 * s_, .440, -.185), (.182 * s_, .800, -.270), (.120 * s_, .838, -.282)], .050, 3, 1), r, K_, DARK, 7, 4, False)]
        g += [rbox((.026, .016, .026), .004, '1d1d1e', RUBBER).mv(.205 * s_, .008, .225), rbox((.026, .016, .026), .004, '1d1d1e', RUBBER).mv(.212 * s_, .008, -.255)] if not Q.lo else []
        g.append(tube([(.198 * s_, .235, .211), (.200 * s_, .235, -.220)], .0065, K_, DARK, 5, 3, False))
    g += [tube([(-.120, .838, -.282), (.120, .838, -.282)], r, K_, DARK, 7, 4, False), tube([(-.188, .446, .190), (.188, .446, .190)], r, K_, DARK, 6, 4, False), tube([(-.186, .446, -.180), (.186, .446, -.180)], r, K_, DARK, 6, 4, False)]
    c = [rgb('c98d55'), rgb('b87c48'), rgb('d29a62'), rgb('bd8450'), rgb('c4884f')]
    for i in range(5 if not Q.lo else 1): z = .165 - .0825 * i; g.append(skin(rbox((.400, .014, .070 if not Q.lo else .40), .004, c[i], LABEL).mv(0, .463, z if not Q.lo else 0), A.uv('t_wood'), 'box', along='x', v=(.15 * i, .15 * i + .3)))
    for i, (y, z) in enumerate(((.600, -.222), (.690, -.243), (.775, -.263)) if not Q.lo else ((.68, -.24),)): g.append(skin(rbox((.366, .058 if not Q.lo else .24, .011), .003, c[i], LABEL).map(bend_x(-1 / .9)).rx(-13).mv(0, y, z + .010), A.uv('t_wood'), 'box', along='x', v=(.2 * i, .2 * i + .3)))
    if not Q.lo: g += [lathe([(.0045, 0), (.0035, .002), (0, .0022)], '9a9ca0', METAL, 6).mv(x * .165, .470, .165 - .0825 * i) for i in range(5) for x in (1, -1)]
    o.add(*g); o.hold((-.0725, .838, -.282), (-1, 0, 0), (0, -1, 0)); o.grip2 = (.0725, .838, -.282); o.tip = (0, .03, 0)


@item('stool', 2.9, 'wood seat weapon melee throw heavy', 'box')
def stool(o):
    """round wooden stool with the paint coming off"""
    T_ = '3f8a86'; wd = 'd8b07a'; worn = lambda k0, k1, sd: (lambda P: mix(T_, wd, smooth(noise(P * 38, sd) * .6 + noise(P * 120, sd + 1) * .4 + .35 * smooth(P[:, 1], .455, .47) * smooth(np.hypot(P[:, 0], P[:, 2]), .19, .02), k0, k1)))
    g = [skin(lathe([(0, .438), (.150, .438, .004), (.165, .446, .006), (.165, .464, .008), (.150, .470, .004), (.075, .468), (0, .466)] if not Q.lo else [(0, .438), (.163, .440), (.165, .467), (0, .467)], worn(.55, .75, 3), LABEL, 20, 9, crease=50), A.uv('t_wood'), 'box', along='x')]
    for a in range(4):
        q = radians(45 + 90 * a); p0, p1 = np.array([.205 * sin(q), 0, .205 * cos(q)]), np.array([.115 * sin(q), .440, .115 * cos(q)]); P = [p0, p0 + (p1 - p0) * .45, p1]; g.append(skin(tube(P, [.0125, .0165, .0150], worn(.62, .80, 5 + a), LABEL, 8, 4), A.uv('t_wood'), 'y', v=(.1, .4)))
        q2 = radians(135 + 90 * a); h = .16 if a % 2 else .21; f = h / .44; e = lambda qq: np.array([(.205 - .09 * f) * sin(qq), h, (.205 - .09 * f) * cos(qq)]); g.append(tube([e(q), e(q2)], .0085, worn(.6, .8, 9 + a), WOOD, 6, 3, False))
    o.add(*g); q = radians(45); p0, p1 = np.array([.205 * sin(q), 0, .205 * cos(q)]), np.array([.115 * sin(q), .440, .115 * cos(q)]); d = unit(p1 - p0); at = p0 + d * .195; o.hold(at, d, (-1, 0, -1)); o.grip2 = p0 + d * .05; o.tip = tuple(p0 * -.6 + np.array([0, .455, 0]))


@item('brick', 2.3, 'stone throw weapon melee', 'box')
def brick(o):
    r = np.random.default_rng(5); b = rbox((.060, .196, .092), .0032 if not Q.lo else 0, (1, 1, 1), LABEL)
    j = lambda P: P * (1 - .035 * smooth(noise(P * 24, 8), .35, .8)[:, None] * [1, .25, .6]); b = b.map(j).paint(lambda P, C: C * (.86 + .28 * noise(P * 30, 9))[..., None]); g = [skin(b, A.uv('t_brick'), 'box', along='y')]
    if not Q.lo:                                                                  # three holes and a grey rest of mortar
        for y in (-.058, 0, .058): g += [lathe([(.0145, 0), (0, 0)], '2a120c', MATTE, 10).rz(-90 * s_).mv(.0302 * s_, y, 0).ao(0) for s_ in (1, -1)]
        g.append(skin(prism([(.050, -.09, .01), (.050, -.02, .02), (.0475, .03, .01), (.0455, .085, .01), (.0440, .085), (.0440, -.09)], .050, 'c8c2b6', LABEL, .001), A.uv('t_stone'), 'box', along='y').mv(0, 0, -.0005))
    o.add(*[q.mv(.004, 0, .006) for q in g]); o.tip = (.004, .098, .006)


HANG = dict(y=(0, 0, 1), z=(0, -1, 0))                                            # carried by a handle with the arm down: thumb forward, the load hangs along the forearm


@item('table_round', 9.5, 'metal table furniture weapon throw heavy', 'box')
def table_round(o):
    """small cafe table: marbled top with a metal rim, one leg, four feet"""
    R, h = .300, .725; n = 24 if not Q.lo else 10; K_ = '33363a'
    o.add(skin(lathe([(R - .004, h), (0, h)], 'f4f1ea', LABEL, n, n), A.uv('t_stone'), 'box', along='x'), lathe([(R - .02, h - .024), (R, h - .022, .002), (R, h - .002, .002), (R - .004, h)], 'b4b8bc', METAL, n, n), lathe([(0, h - .020), (R - .02, h - .024)], '6e6a62', WOOD, n, n))
    o.add(lathe([(.0230, .070), (.0230, h - .05), (.060, h - .030), (.110, h - .024)], K_, DARK, 10, 5), lathe([(.0450, .040), (.0450, .075), (.0300, .100), (.0230, .110)], K_, DARK, 10, 5))
    for a in range(4): q = 45 + 90 * a; o.add(sweep([(0, .070, 0), (0, .060, .120), (0, .030, .225), (0, .012, .245)], [.0150, .0150, .0130, .0120], [.0180, .0150, .0100, .0080], K_, DARK, 6, 4, p=4).ry(q), lathe([(0, 0), (.0190, 0), (.0190, .008), (0, .012)], '17181a', RUBBER, 8, 5).mv(0, 0, .240).ry(q) if not Q.lo else None)
    o.hold((-.0725, h - .010, -R + .012), (-1, 0, 0), (0, -1, 0)); o.grip2 = (.0725, h - .010, -R + .012); o.tip = (0, 0, 0)


@item('cone', 1.6, 'plastic street weapon throw', 'box')
def cone(o):
    n = 16 if not Q.lo else 7; O_ = lambda P: mix('e8531c', 'c4441a', smooth(noise(P * 26, 3), .4, .9)); rr = lambda y: .108 - .0855 * (y - .03) / .47
    b = [np.insert(rrect(.300 - i, .300 - i, .030, 2), 1, y, 1) for y, i in ((0, 0), (.022, .006))]; o.add(loft(b, '2a2b2d', RUBBER, (True, True), 40)); k = lambda y0, y1, c, m: lathe([(rr(y0), y0), (rr(y1), y1)], c, m, n, n)
    o.add(lathe([(.128, .0225), (rr(.045), .045)], O_, RUBBER, n, n), k(.045, .185, O_, RUBBER), k(.185, .265, 'f2f1ec', PLASTIC), k(.265, .330, O_, RUBBER), k(.330, .395, 'f2f1ec', PLASTIC), lathe([(rr(.395), .395), (rr(.5), .5), (rr(.5) - .006, .5), (rr(.45) - .006, .44), (0, .44)], O_, RUBBER, n, n))
    o.add(*[dirty(o.g.pop(), .0, .30, .35) for _ in range(3)]); o.hold((0, .425, 0), (0, -1, 0), (0, 0, 1)); o.grip2 = None; o.tip = (0, .02, 0); o.ao = .5


@item('barrier', 9., 'street wood barrier weapon throw heavy', 'box')
def barrier(o):
    """road works: striped boards on two feet with a flashing lamp"""
    W = 1.20; g = []
    for y, h in ((.86, .20), (.50, .16)): g += [quad((0, y, .0140 * s_), (W / 2 * s_, 0, 0), (0, h / 2, 0), A.uv('stripes')) for s_ in (1, -1)] + [rbox((W, h, .0270), 0, 'd9d4c8', WOOD, c=(0, y, 0))]
    for s_ in (1, -1):
        x = s_ * .46; g += [tube([(x, .035, .250), (x, .50, .030), (x, .98, .012)], .0130, 'b0b4b8', METAL, 4, 4), tube([(x, .035, -.250), (x, .50, -.030), (x, .98, -.012)], .0130, 'b0b4b8', METAL, 4, 4), rbox((.050, .030, .62), .004, '2a2b2d', RUBBER, c=(x, .015, 0))]
    n = 12 if not Q.lo else 6; g += [rbox((.090, .070, .060), .006, 'e0a81c', PLASTIC, c=(-.46, 1.005, 0)), lathe([(.010, 0), (.052, 0), (.052, .030), (0, .030)], 'e0a81c', PLASTIC, n, n).rx(90).mv(-.46, 1.095, -.015), lathe([(.050, 0), (.046, .010), (.026, .020), (0, .023)], 'ffb62a', GLOW, n, n).rx(90).mv(-.46, 1.095, .015), lathe([(.050, 0), (.046, .010), (.026, .020), (0, .023)], 'ffb62a', GLOW, n, n).rx(-90).mv(-.46, 1.095, -.015)]
    o.add(*[dirty(q, .0, .9, .2, 9) if (q.M[0] in (WOOD, LABEL)) else q for q in g]); o.hold((-.0725, .955, 0), (-1, 0, 0), (0, -1, 0)); o.grip2 = (.0725, .955, 0); o.tip = (0, .03, 0)


@item('sandwich_board', 7.5, 'street wood sign weapon throw heavy', 'box')
def sandwich_board(o):
    W, H, sp = .56, .95, .23; fr = lambda P: mix('8a5a30', 'b07a44', noise(P * [30, 6, 30], 4)); g = []
    for s_, lab in ((1, 'menu_a'), (-1, 'menu_b')):
        b = [quad((0, .53, .0125), (.232, 0, 0), (0, .365, 0), A.uv(lab)), rbox((W - .05, .78, .010), 0, '1e2224', WOOD, c=(0, .53, .006))]
        b += [skin(rbox(z, .003, 'd8a468', LABEL, c=c), A.uv('t_wood'), 'box', along=al, v=(.1, .3)) for z, c, al in (((.050, H, .024), (-W / 2 + .025, H / 2, 0), 'y'), ((.050, H, .024), (W / 2 - .025, H / 2, 0), 'y'), ((W - .10, .055, .022), (0, H - .028, 0), 'x'), ((W - .10, .050, .022), (0, .145, 0), 'x'))]
        g.append(join(b).ry(0 if s_ > 0 else 180).rx(-13 * s_, (0, H, 0)).mv(0, 0, .014 * s_))
    if not Q.lo: g += [tube(spl([(x, .30, .165), (x, .262, 0), (x, .30, -.165)], 7), .0022, '9a9ca0', METAL, 4, 3, False) for x in (-.24, .24)] + [rbox((.060, .006, .044), .001, 'a8894a', METAL, c=(x, H - .010, 0)) for x in (-.17, .17)]
    o.add(*g); o.hold((-.0725, H - .012, 0), (-1, 0, 0), (0, -1, 0)); o.grip2 = (.0725, H - .012, 0); o.tip = (0, 0, sp)


def _between(o, w, y, z=0.):
    """held between two hands at its sides (box of width w): thumbs up, fingers forward"""
    o.hold((-w / 2 - .008, y, z), (0, 1, 0), (0, 0, 1)); o.grip2 = (w / 2 + .008, y, z)


@item('crate', 1.7, 'plastic box street weapon throw heavy', 'box')
def crate(o):
    """drinks crate"""
    from shapely.geometry import box as sb
    W, D, H = .340, .300, .255; C_ = lambda P: mix('b3221f', '8f1c1a', smooth(noise(P * 18, 4), .5, .95)); g = []; t = .010
    def wall(w, slots, lab):
        p = sb(-w / 2, 0, w / 2, H)
        for x0, y0, x1, y1 in slots if not Q.lo else slots[:1]: p = p.difference(sb(x0, y0, x1, y1))
        return panel(p, t, C_, PLASTIC)
    lg = [(-.125 + .065 * i, .020, -.075 + .065 * i, .065) for i in range(4)]; ed = [(-.055, .190, .055, .225)] + [(-.105 + .073 * i, .020, -.043 + .073 * i, .110) for i in range(3)]
    for s_ in (1, -1): g += [wall(W, lg, 0).ry(0 if s_ > 0 else 180).mv(0, 0, (D / 2 - t / 2) * s_), quad((0, .140, D / 2 * s_ + .0005 * s_), (.125 * s_, 0, 0), (0, .0420, 0), A.uv('crate')), wall(D, ed, 0).ry(90 * s_).mv((W / 2 - t / 2) * s_, 0, 0)]
    g += [rbox((W - .02, .008, D - .02), 0, C_, PLASTIC, c=(0, .010, 0))]
    if not Q.lo:
        g += [rbox((W + .010, .016, .016), .003, C_, PLASTIC, c=(0, H - .008, (D / 2) * s_)) for s_ in (1, -1)] + [rbox((.016, .016, D + .010), .003, C_, PLASTIC, c=((W / 2) * s_, H - .008, 0)) for s_ in (1, -1)] + [rbox((.004, .110, D - .02), 0, C_, PLASTIC, c=(x, .070, 0)) for x in (-.055, .055)] + [rbox((W - .02, .110, .004), 0, C_, PLASTIC, c=(0, .070, 0))]
    o.add(*g); _between(o, W, .205); o.tip = (0, .13, D / 2)


@item('box_card', .9, 'cardboard box street throw heavy', 'box')
def box_card(o):
    W, H, D = .330, .280, .300; g = [skin(rbox((W, H, D), .003, 'f2dfc0', LABEL, c=(0, H / 2, 0)), A.uv('t_card'), 'box', along='y')]
    if not Q.lo: g += [quad((0, H + .0004, 0), (W / 2, 0, 0), (0, 0, -.026), None, 'caa568', PLASTIC), quad((W / 2 + .0004, H - .035, 0), (0, 0, -.026), (0, .035, 0), None, 'caa568', PLASTIC), quad((-W / 2 - .0004, H - .035, 0), (0, 0, .026), (0, .035, 0), None, 'caa568', PLASTIC), quad((0, H + .0006, 0), (W / 2 - .001, 0, 0), (0, 0, -.0011), None, '6e532e', MATTE)]
    g += [quad((.02, .135, D / 2 + .0005), (.110, 0, 0), (0, .0733, 0), A.uv('fragile')), quad((-.02, .135, -D / 2 - .0005), (-.110, 0, 0), (0, .0733, 0), A.uv('fragile'))]; o.add(*[dirty(q, .0, .2, .25) for q in g]); _between(o, W, .16); o.tip = (0, .14, D / 2)


@item('parcel', 1.1, 'cardboard box parcel delivery throw', 'box')
def parcel(o):
    W, H, D = .260, .120, .200; g = [skin(rbox((W, H, D), .0025, 'ecd6b2', LABEL, c=(0, H / 2, 0)), A.uv('t_card'), 'box', along='x'), quad((.035, H + .0006, .012), (.080, 0, 0), (0, 0, -.050), A.uv('parcel'))]
    if not Q.lo: g += [quad((0, H + .0004, 0), (W / 2, 0, 0), (0, 0, -.022), None, '2f6fb0', PLASTIC)] + [quad((W / 2 * s_ + .0004 * s_, H - .025, 0), (0, 0, -.022 * s_), (0, .025, 0), None, '2f6fb0', PLASTIC) for s_ in (1, -1)]
    o.add(*g); _between(o, W, .060); o.tip = (0, .06, D / 2)


@item('trash_bag', 3.2, 'plastic bag trash street throw', 'box')
def trash_bag(o):
    n, k = (16, 9) if not Q.lo else (8, 4); g = ball(.190, .230, .180, '1b1c1f', PLASTIC, n, k, n, k, c=(0, .215, 0))
    def f(P):
        a = np.arctan2(P[:, 0], P[:, 2]); y = P[:, 1]; r = 1 + .20 * (noise(np.c_[np.sin(a) * 3.1, y * 11, np.cos(a) * 3.1], 5) - .5) + .10 * (noise(np.c_[np.sin(a) * 8, y * 26, np.cos(a) * 8], 6) - .5); u = smooth(y, .33, .45); r = r * (1 + .10 * np.sin(a * 7 + y * 9) * u) * (1 - .42 * u); return np.stack([P[:, 0] * r, np.maximum(y * (1 + .03 * np.sin(a * 3)), 0.), P[:, 2] * r], 1)
    g = g.map(f); g = g.new(S=groups(g.P, g.T, 34, g.E)); o.add(g, lathe([(.045, .395), (.024, .430), (.020, .452), (.026, .470)], '1b1c1f', PLASTIC, 8, 4, crease=30))
    for i, (dx, dz, h) in enumerate(((.060, .010, .085), (-.055, .020, .075), (.010, -.060, .065), (-.010, .055, .07)) if not Q.lo else ((.05, .01, .08), (-.05, 0, .075))): P = np.array([(0, .452, 0), (dx * .6 - dz * .4, .478, dz * .6 + dx * .4), (dx, .455 + h, dz), (dx * .6 + dz * .4, .480, dz * .6 - dx * .4)]); T = [[0, 1, 2], [0, 2, 3]]; o.add(G(P, T + [t[::-1] for t in T], '26272b', PLASTIC, 20, S=np.arange(12).reshape(4, 3)))
    o.hold((0, .452, 0), **HANG); o.tip = (0, .1, 0)


@item('bin_lid', 1.3, 'metal shield street weapon melee throw', 'cyl:z')
def bin_lid(o):
    n = 24 if not Q.lo else 10; z = .062; K_ = lambda P: mix('a8acb0', '75797d', smooth(noise(P * 16, 5) * .6 + noise(P * 60, 6) * .4, .45, .8)); d = lambda P: P + np.c_[0 * P[:, 0], -.012 * np.exp(-((P[:, 0] - .09) ** 2 + (P[:, 2] + .07) ** 2) / .003) - .010 * np.exp(-((P[:, 0] + .10) ** 2 + (P[:, 2] - .05) ** 2) / .002), 0 * P[:, 2]]
    p = [(.2280, -.028), (.2380, -.028), (.2380, -.006), (.2330, 0), (.2100, .006), (.1900, .020), (.1200, .034), (.0600, .041), (0, .043)]; p = p if not Q.lo else [p[i] for i in (1, 3, 6, 8)]; q = [(0, .0405), (.0600, .0385), (.1200, .0315), (.1880, .0175), (.2090, .0035), (.2300, -.0025), (.2280, -.028)]; q = q if not Q.lo else [(0, .0405), (.12, .0315), (.23, -.0025), (.238, -.028)]
    o.add(lathe(p, K_, METAL, n, n, 25).map(d).rx(90).mv(0, 0, z - .03), lathe(q, K_, METAL, n, n, 25).map(d).rx(90).mv(0, 0, z - .03)); o.add(tube(rpath([(0, -.0640, z + .0050), (0, -.0600, 0, .018), (0, .0600, 0, .018), (0, .0640, z + .0050)], None, 3, 1), .0065, '8d9195', METAL, 6, 4, False)); o.tip = (0, 0, z)


@item('stone', 1.1, 'stone throw weapon', 'ball')
def stone(o):
    g = ico(1., 1 if not Q.lo else 0, (1, 1, 1), LABEL, 34); f = lambda P: P * (.80 + .42 * noise(P * 1.35 + 5.3, 11)[:, None]) * [.036, .050, .043]; g = g.map(f); g = g.new(S=groups(g.P, g.T, 30, g.E)); o.add(skin(g, A.uv('t_stone'), 'box', along='y').paint(lambda P, C: C * (.80 + .34 * noise(P * 40, 3))[..., None]).mv(.006, .002, .004)); o.tip = (.006, .045, .004)


@item('tyre', 8.5, 'rubber street wheel throw heavy', 'cyl:z')
def tyre(o):
    n = 24 if not Q.lo else 12; R = .312; w = .098; K_ = '222325'
    p = [(.198, -.080), (.205, -.090), (.240, -.099), (.280, -.094), (.302, -.080), (R, -.060), (R, .060), (.302, .080), (.280, .094), (.240, .099), (.205, .090), (.198, .080), (.215, .070), (.285, .060), (.285, -.060), (.215, -.070), (.198, -.080)]
    if Q.lo: p = [(.200, -.088), (.260, -.098), (R, -.062), (R, .062), (.260, .098), (.200, .088), (.285, .060), (.285, -.060), (.200, -.088)]
    o.add(lathe(p, lambda P: mix(K_, '3a3a3b', smooth(noise(P * 22, 3), .5, .95)), RUBBER, n, n, 38).rx(90))
    if not Q.lo:
        for z in (-.034, 0, .034): o.add(lathe([(R + .0004, z - .004), (R + .0004, z + .004)], '0c0c0d', MATTE, n).rx(90).ao(0))
    o.g = [q.mv(0, R, 0) for q in o.g if q is not None]; o.hold((-R + .006, R + .02, 0), (0, 1, 0), (0, 0, 1)); o.grip2 = (R - .006, R + .02, 0); o.tip = (0, R, .1)


@item('flowerpot', 3.8, 'pot plant breakable street weapon throw heavy', 'box')
def flowerpot(o):
    """geranium from somebody's window sill"""
    n = 16 if not Q.lo else 8; T_ = lambda P: mix('b8643c', 'd9a583', smooth(noise(P * [34, 14, 34], 3) * .7 + .4 * smooth(P[:, 1], .10, .0), .55, .95)); r = np.random.default_rng(3)
    o.add(lathe([(0, 0), (.0720, 0, .003), (.0960, .1380), (.1090, .1400), (.1130, .1760, .003), (.1010, .1780), (.0990, .1600)] if not Q.lo else [(0, 0), (.072, 0), (.096, .138), (.112, .142), (.112, .177), (.1, .16)], T_, MATTE, n, n, 30), lathe([(.1000, .1600), (0, .1660)], '3a281c', MATTE, n, n))
    g = []; k = 15 if not Q.lo else 6
    for i in range(k):                                                            # leaves: bent discs of four faces, both sides
        a = i * 2.4 + r.random() * .5; q = sqrt((i + .5) / k); R_ = .030 + .100 * q; h = .175 + .125 * (1 - q * q) + .03 * r.random(); c = np.array([R_ * sin(a), h, R_ * cos(a)]); s_ = (.040 + .016 * r.random()) * (1 if not Q.lo else 1.6); m = 6 if not Q.lo else 4; b = np.arange(m) / m * 2 * pi; L_ = np.stack([s_ * np.sin(b), .010 * np.cos(2 * b) + .012, s_ * np.cos(b)], 1); P = np.r_[[(0, 0, 0)], L_]; M_ = look((sin(a) * q * .9, 1, cos(a) * q * .9)); P = P @ M_.T + c; T = [[0, 1 + j, 1 + (j + 1) % m] for j in range(m)]; g.append(G(P, T, mix('3f6e2c', '6f9c3c', r.random()), PLASTIC, 60)); g.append(G(P, [t[::-1] for t in T], '4d7a38', MATTE, 60))
        if not Q.lo and i % 2 == 0: g.append(tube([(R_ * .3 * sin(a), .162, R_ * .3 * cos(a)), c], .0022, '5a7a34', MATTE, 3, 3, False))
    for i in range(5 if not Q.lo else 2): a = i * 2.51 + 1; q = .070 * (i % 3) / 2 + .02; p = np.array([q * sin(a), .335 + .02 * (i % 2), q * cos(a)]); g.append(tube([(p[0] * .5, .24, p[2] * .5), p], .002, '5a7a34', MATTE, 3, 3, False)); b = ico(.026, 1 if not Q.lo else 0, lambda P: mix('c3202c', 'ee5a52', noise(P * 130, 7)), MATTE, 25).sc(1, .8, 1); g.append(b.map(lambda P: P * (.82 + .4 * noise(P * 120, i))[:, None]).mv(p))
    o.add(*g); _between(o, .215, .130); o.tip = (0, .09, .10); o.box = ((.112, .04, 0), (.13, .17, .13))


@item('fire_extinguisher', 9.2, 'metal tool street weapon throw heavy', 'cyl')
def fire_extinguisher(o):
    n = 18 if not Q.lo else 8; R = .078; H = .415; RD = 'b81d1a'
    o.add(lathe([(0, .004), (R - .012, .004), (R - .006, 0), (R, .006), (R, .090)] if not Q.lo else [(0, 0), (R, .004), (R, .09)], RD, PLASTIC, n, n, 40), lathe([(R, .090), (R, .270)], (1, 1, 1), LABEL, n, n, uv=A.uv('fire')).ry(90), lathe([(R, .270), (R, .350), (R * .92, .385), (R * .66, .410), (.0200, .420), (.0180, .434)] if not Q.lo else [(R, .27), (R, .35), (.02, .42)], RD, PLASTIC, n, n, 60))
    o.add(lathe([(.0190, .428), (.0190, .450), (.0130, .452), (.0130, .478), (0, .478)], 'c8a044', METAL, 9, 5), prism([(-.0200, .468), (.0300, .468), (.1050, .4760, .004), (.1050, .4860, .004), (-.0200, .482)], .0200, '1c1d20', PLASTIC, .002, 'x', rs=1), prism([(-.0200, .492), (.0200, .4960), (.1000, .5180, .004), (.0980, .5280, .004), (.0100, .5100), (-.0200, .506)], .0180, 'b81d1a', PLASTIC, .002, 'x', rs=1))
    o.add(tube(spl([(0, .458, -.0160), (.012, .470, -.0500), (.040, .380, -.0860), (.050, .220, -.0800), (.044, .110, -.0800)], 10, 4), .0085, '17181a', RUBBER, 6, 3), lathe([(.0100, 0), (.0120, .02), (.0200, .110), (.0170, .110), (0, .09)], '17181a', PLASTIC, 9, 5).rx(180).mv(.044, .120, -.0800))
    if not Q.lo: o.add(lathe([(.0130, 0), (.0130, .010), (.0110, .012)], 'c0c4c8', METAL, 10).rx(90).mv(0, .4500, .0150), lathe([(.0110, 0), (0, .0002)], 'f2f0ea', MATTE, 10).rx(90).mv(0, .4500, .0268), tube([(0, .4505, .0274), (.004, .456, .0274)], .0008, 'c4271c', MATTE, 3, 3, False), tube(np.array([[.0150, .497 + .010 * sin(q), .010 + .010 * cos(q)] for q in np.arange(10) * 2 * pi / 10]), .0012, 'c0c4c8', METAL, 4, 3, closed=True), lathe([(R + .0004, .100), (R + .003, .102), (R + .003, .112), (R + .0004, .114)], '2a2c30', RUBBER, n))
    o.hold((0, .500, .060), **HANG); o.tip = (0, .02, 0); o.grip2 = (0, .08, -.07)
alias('fire_extinguisher_club', 'fire_extinguisher', ((1, 0, 0), -90), (0, 0, 0))


@item('jerrycan', 10.6, 'plastic water can street throw heavy', 'box')
def jerrycan(o):
    W, H, D = .165, .330, .250; B_ = lambda P: mix('2f74b5', '245c92', smooth(noise(P * 15, 4), .4, .9)); s_ = lambda w, d, y, r=.035: np.insert(rrect(w, d, r, 3, 1), 1, y, 1)
    o.add(loft([s_(W - .02, D - .02, 0), s_(W, D, .012), s_(W, D, .100), s_(W - .006, D - .006, .106), s_(W - .006, D - .006, .112), s_(W, D, .118), s_(W, D, H - .040), s_(W - .02, D - .03, H - .012), s_(W - .05, D - .07, H)] if not Q.lo else [s_(W, D, 0), s_(W, D, H - .04), s_(W - .05, D - .07, H)], B_, PLASTIC, (True, True), 40))
    o.add(tube(rpath([(0, H - .010, -.085), (0, H + .055, -.070, .025), (0, H + .058, .030, .025), (0, H - .005, .060)], None, 3, 1), .0145, B_, PLASTIC, 7, 4, False), lathe([(.0240, H - .012), (.0240, H + .012), (.0280, H + .012), (.0280, H + .040, .003), (0, H + .040)], 'f0efe8', PLASTIC, 12, 6).mv(0, 0, .092))
    for q in (1, -1): o.add(quad(((W / 2 + .0006) * q, .215, 0), (0, 0, -.085 * q), (0, .072, 0), A.uv('water_can')))
    o.hold((0, H + .057, -.020), **HANG); o.tip = (0, 0, 0)


@item('gas_bottle', 14.5, 'metal street gas throw heavy', 'cyl')
def gas_bottle(o):
    n = 14 if not Q.lo else 7; R = .150; K_ = lambda P: mix('b4b9bc', '8f8a80', smooth(noise(P * 13, 4) * .6 + noise(P * 50, 5) * .4, .5, .85)); y = lambda a, r, y0, ry: [(r * cos(radians(q)), y0 + ry * sin(radians(q))) for q in a]
    p = [(0, .030)] + y((-60, -30, 0), R, .130, .100) + [(R, .235)]; t = [(R, .350)] + y((0, 30, 60), R, .430, .100) + [(.030, .533)]
    o.add(lathe(p, K_, PLASTIC, n, n, 60), lathe([(R, .235), (R, .350)], (1, 1, 1), LABEL, n, n, uv=A.uv('gas')).ry(90), lathe(t, K_, PLASTIC, n, n, 60), lathe([(.1080, 0), (.1130, 0), (.1130, .050), (.1080, .050)], K_, DARK, n, n))
    for a in (-55, 125): o.add(lathe([(.0860, .515), (.0900, .515), (.0920, .640, .003), (.0880, .640, .003), (.0860, .515)], K_, DARK, n, n, a0=a, a1=a + 110)); 
    if not Q.lo: o.add(lathe([(.0170, .530), (.0170, .570), (.0110, .572), (.0110, .590), (0, .590)], 'c8a044', METAL, 8), lathe([(.0250, .592), (.0270, .596), (.0270, .606), (.0200, .610), (0, .608)], '2a5a9a', PLASTIC, 9), tube([(0, .560, 0), (0, .560, .040)], .0100, 'c8a044', METAL, 7, 4))
    else: o.add(lathe([(.02, .53), (.02, .60), (0, .605)], 'a08a50', METAL, 5, 5))
    o.hold((-.0900, .628, 0), **HANG); o.grip2 = (.0900, .628, 0); o.tip = (0, 0, 0)
