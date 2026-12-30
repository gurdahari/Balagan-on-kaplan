"""What police and guards carry. All shapes are general ones, no badge or emblem of a real force."""
from bake import *
import labels as A

NAVY, BLK, GREY = '1b2742', '1d1e21', '8f9398'


def strap(path, w, t, col, m=LEATHER, up=(1, 0, 0)):
    """flat band along a path"""
    P = np.asarray(path, float); T, X, Y = frames(P, False, up); s_ = np.array([(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2)]); return loft([P[i] + s_[:, :1] * X[i] + s_[:, 1:] * Y[i] for i in range(len(P))], col, m, (True, True), 40)


@item('baton', .62, 'plastic weapon melee police', 'box')
def baton(o):
    pr = [(0, -.1060), (.0150, -.1050, .004), (.0165, -.0960, .004), (.0150, -.0880, .003), (.0148, .0540), (.0190, .0570, .002), (.0190, .0650, .002), (.0142, .0690), (.0150, .3000), (.0156, .5300, .008), (.0110, .5480, .006), (0, .5490)]
    if Q.lo: pr = [(0, -.106), (.0160, -.100), (.0148, .054), (.0190, .061), (.0142, .070), (.0155, .535), (0, .549)]
    o.add(lathe(pr, lambda P: mix('1a1b1e', '34363b', smooth(noise(P * [70, 14, 70], 4), .55, .95)), PLASTIC, 11, 6, crease=50, rs=1))
    if not Q.lo:
        o.add(*[lathe([(.0150, y - .0045), (.0163, y), (.0150, y + .0045)], '26272a', RUBBER, 11) for y in np.linspace(-.072, .042, 6)])
        o.add(tube(spl([(0, -.0920, .0140), (0, -.1180, .0300), (.003, -.1900, .0240), (0, -.2250, .0050), (-.003, -.1900, -.0140), (0, -.1180, -.0260), (0, -.0920, -.0140)], 11), .0022, '15161a', FABRIC, 4, 3, False), lathe([(.0152, .45), (.0160, .4515), (.0160, .470), (.0154, .4715)], '3d4046', METAL, 12))
    o.tip = (0, .54, 0)


def _cuff(z, turn, open_=0.):
    """one ring in the y-z plane, middle at the origin"""
    n = 8 if not Q.lo else 5; ri, ro = .0265, .0312; a = np.radians(np.linspace(-15, 215, n + 1)); arc_ = lambda r, q: np.stack([r * np.cos(q), r * np.sin(q)], 1); g = [prism(np.r_[arc_(ro, a), arc_(ri, a[::-1])], .0088, GREY, METAL, 0, 'x')]
    b = np.radians(np.linspace(170, 372, n + 1)); g.append(prism(np.r_[arc_(ro - .0006, b), arc_(ri + .0004, b[::-1])], .0030, 'b4b8bd', METAL, 0, 'x')); body = prism([(.0215, -.0190, .004), (.0410, -.0160, .006), (.0420, .0060, .006), (.0255, .0080, .003)], .0100, GREY, METAL, .0012, 'x', rs=2); g.append(body)
    if not Q.lo: g += [quad((.0052 * s_, -.0050, .0320), (0, 0, -.0014 * s_), (0, .0026, 0), None, HOLE_, MATTE) for s_ in (1, -1)] + [lathe([(.0032, 0), (.0026, .0012), (0, .0012)], 'c8ccd0', METAL, 7).rz(-90 * s_).mv(.0044 * s_, .0, -.0288) for s_ in (1, -1)]
    return join(g).rx(turn).mv(0, 0, z)
HOLE_ = '08090a'


@item('handcuffs', .28, 'metal police small', 'box')
def handcuffs(o):
    lk = lambda y, t: tube(np.array([[0, y + .0085 * sin(q), .0048 * cos(q)] for q in np.arange(6 if not Q.lo else 4) * 2 * pi / (6 if not Q.lo else 4)]), .0015, 'a4a8ad', METAL, 4, 3, closed=True).ry(t)
    o.add(_cuff(0, 90).mv(0, .010, .0), _cuff(0, -90).ry(35).mv(0, -.105, .0), lk(-.0350, 0), lk(-.0480, 90), lk(-.0610, 0)); o.tip = (0, -.10, 0)


@item('pepper_spray', .12, 'spray weapon police small', 'cyl')
def pepper_spray(o):
    n = seg(16, 7); o.add(lathe([(0, -.0740), (.0165, -.0745, .002), (.0180, -.0715, .002), (.0180, -.0680)], 'b8bcc0', METAL, n, n), lathe([(.0180, -.0680), (.0180, .0440)], (1, 1, 1), LABEL, n, n, uv=A.uv('pepper')).ry(90), lathe([(.0180, .0440), (.0160, .0500, .002), (.0125, .0530), (.0125, .0560)], 'b8bcc0', METAL, n, n))
    o.add(lathe([(.0175, .0540), (.0178, .0560), (.0170, .0800), (.0120, .0900, .004), (0, .0915)] if not Q.lo else [(.0175, .054), (.0170, .080), (0, .0915)], BLK, PLASTIC, n, n, 40))
    if not Q.lo: o.add(prism([(-.0150, .0790), (.0050, .0860, .004), (.0110, .0800), (.0040, .0930, .003), (-.0130, .0880, .003)], .0100, 'd8401f', PLASTIC, .0008, 'x'), prism([(.0140, .0660), (.0215, .0680), (.0215, .0790), (.0140, .0800)], .0110, BLK, PLASTIC, .001, 'x'), quad((0, .0735, .0216), (-.0018, 0, 0), (0, .0018, 0), None, 'c8ccd0', METAL))
    o.tip = (0, .0735, .0216)


@item('riot_shield', 3.2, 'shield plastic police twohand', 'box')
def riot_shield(o):
    """clear curved shield in front of the fist: normal along +Z"""
    from shapely.geometry import box as sbox
    k, z0, y0, y1, w = 1 / .52, .072, -.590, .410, .270; bent = lambda g: g.map(bend_x(k)).mv(0, 0, z0); r = .055
    pl = sbox(-w + r, y0 + r, w - r, y1 - r).buffer(r, quad_segs=3 if not Q.lo else 1); g = panel(pl, .0040, 'd9e8ee', GLASS, .068 if not Q.lo else .14, None, 0, 60); o.add(bent(g))
    c = np.array(pl.exterior.coords)[:-1]; d = []                                 # rubber edge
    for i in range(len(c)):
        p, q = c[i], c[(i + 1) % len(c)]; m = max(1, int(abs(q[0] - p[0]) / (.07 if not Q.lo else .14) + .5)); d += [p + (q - p) * j / m for j in range(m)]
    d = np.c_[np.array(d), np.zeros(len(d))]; o.add(tube(bend_x(k)(d) + [0, 0, z0], .0075, '17181a', RUBBER, 6, 3, closed=True))
    nu = 8 if not Q.lo else 4; W = .225; f = lambda off, s_: sheet(lambda u, v: np.moveaxis(bend_x(k)(np.stack([(u - .5) * 2 * W * s_, .085 + .150 * v, np.full(u.shape, off)], -1).reshape(-1, 3)).reshape(*u.shape, 3), -1, 0) + np.array([0, 0, z0])[:, None, None], nu, 1, (1, 1, 1), LABEL, (nu, 1), two=False, uv=A.uv('shield')); o.add(f(.0026, 1), sheet(lambda u, v: np.moveaxis(bend_x(k)(np.stack([(.5 - u) * 2 * W, .085 + .150 * v, np.full(u.shape, -.0026)], -1).reshape(-1, 3)).reshape(*u.shape, 3), -1, 0) + np.array([0, 0, z0])[:, None, None], nu, 1, '16264f', PLASTIC, (nu, 1), two=False).ao(.1))
    o.add(tube([(0, -.075, 0), (0, .075, 0)], .0145, BLK, RUBBER, 10, 5), *[tube(rpath([(0, y, 0), (0, y + .014 * s_, .034, .012), (0, y + .010 * s_, z0 - .003)], None, 3, 1), .0085, BLK, PLASTIC, 7, 4, False) for y, s_ in ((.066, 1), (-.066, -1))])
    if not Q.lo:
        o.add(rbox((.150, .250, .010), .004, '2a2c30', FABRIC).mv(0, 0, z0 - .010), *[lathe([(.0095, 0), (.0085, .0030), (0, .0036)], GREY, METAL, 8).tf(Rx(90)).mv(x, y, z0 + .0022 - .5 * x * x * k) for x in (-.045, .045) for y in (-.105, .068)])
        o.add(*[lathe([(.0095, 0), (.0085, .0030), (0, .0036)], GREY, METAL, 8).tf(Rx(-90)).mv(x, y, z0 - .0150) for x in (-.045, .045) for y in (-.105, .105)])
    o.ao = .5; o.tip = (0, y1, z0)
