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
