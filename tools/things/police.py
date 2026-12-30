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


def _grenade(o, r, y0, y1, lab, col, holes):
    n = seg(16, 7); o.add(lathe([(.0060, y0), (r * .90, y0, .001), (r, y0 + .004, .001), (r, y0 + .012)], col, DARK, n, n), lathe([(r, y0 + .012), (r, y1 - .012)], (1, 1, 1), LABEL, n, n, uv=A.uv(lab)), lathe([(r, y1 - .012), (r, y1 - .004, .001), (r * .90, y1, .001), (.0110, y1)], col, DARK, n, n))
    o.add(lathe([(.0110, y1), (.0110, y1 + .012), (.0085, y1 + .014), (.0085, y1 + .024, .002), (0, y1 + .024)], 'c0c4c8', METAL, 10, 6)); a = r + .0035
    lv = [(0, y1 + .0255, -.0080), (0, y1 + .0255, .0110), (0, y1 + .0120, a - .002), (0, y1 - .02, a), (0, y0 + .030, a + .001), (0, y0 + .016, a + .006)]; o.add(sweep(lv if not Q.lo else lv[1:5:1], .0065, .0009, 'a8acb0', METAL, 4, 4, p=9, crease=30))
    if not Q.lo:
        o.add(*[lathe([(.0033, 0), (0, 0)], '0b0b0c', MATTE, 6).rx(90).mv(0, y, r + .0003).ry(q).ao(0) for y in (y0 + .008, y1 - .008) for q in range(0, 360, 60 if holes else 90)]); k = 12
        ring_ = tube(np.array([[0, .0125 * sin(q), .0125 * cos(q)] for q in np.arange(k) * 2 * pi / k]), .0011, 'd0d4d8', METAL, 5, 3, closed=True).mv(-.0190, y1 + .0100, 0); o.part('pin', ring_, tube([(-.0140, y1 + .0180, 0), (.0130, y1 + .0180, 0)], .0011, 'd0d4d8', METAL, 5, 3), pivot=(-.019, y1 + .01, 0), axis=(-1, 0, 0), kind='loose')
    o.tip = (0, y1 + .025, 0)


@item('stun_grenade', .30, 'throw police explosive', 'cyl')
def stun_grenade(o): _grenade(o, .0225, -.0620, .0480, 'grenade', '4a5147', True)
@item('smoke_grenade', .45, 'throw police smoke', 'cyl')
def smoke_grenade(o): _grenade(o, .0290, -.0720, .0600, 'smoke', '5d636c', False)


@item('police_radio', .28, 'radio police plastic', 'box')
def police_radio(o):
    """front towards the palm side, speaker and screen above the index finger"""
    o.add(rbox((.0320, .1450, .0560), .0050, '1c1d20', PLASTIC, c=(0, .0130, 0), k=1), rbox((.0220, .0500, .0480), .003, '26282c', PLASTIC, c=(-.0140, -.030, 0)) if not Q.lo else None, lathe([(.0070, .0840), (.0070, .0960), (.0052, .0980), (.0044, .2150), (.0030, .2200), (0, .2200)], '17181a', RUBBER, 8, 4).mv(0, 0, -.0170), lathe([(.0070, .0840), (.0074, .0850), (.0074, .0960, .001), (0, .0965)], '303338', PLASTIC, 9, 5).mv(0, 0, .0130))
    x = .0162; f = lambda y, z, h, w, col, m=PLASTIC, uv=None: quad((x, y, z), (0, 0, -w / 2), (0, h / 2, 0), uv, col, m); o.add(f(.0620, 0, .0240, .0360, (1, 1, 1), LABEL, A.uv('radio')))
    if not Q.lo:
        o.add(*[f(.0420 - .0042 * i, 0, .0016, .0380, '050506', MATTE).ao(0) for i in range(5)], *[rbox((.0024, .0060, .0080), .0008, '3a3d42', RUBBER, c=(x, y, z)) for y in (.0110, .0010) for z in (-.0140, 0, .0140)], rbox((.0140, .0320, .0040), .0015, 'c8501e', PLASTIC, c=(.0010, .0360, .0282)), rbox((.0050, .0600, .0100), .0015, '26282c', PLASTIC, c=(-.0270, .0050, 0)))
    o.tip = (0, .22, -.017)


@item('metal_detector', .42, 'police plastic tool', 'box')
def metal_detector(o):
    """hand detector of the bag check at every entrance"""
    K = '1d1e21'; rows = [(-.0800, .0100, .0125), (-.0740, .0130, .0165), (0, .0135, .0170), (.0620, .0130, .0160), (.0950, .0130, .0300), (.1150, .0135, .0400), (.2700, .0130, .0420), (.2950, .0120, .0360), (.3060, .0070, .0220)]; rows = rows if not Q.lo else [rows[i] for i in (0, 3, 5, 6, 8)]
    o.add(loft([np.insert(ring(a, b, 12, 6, 3.2), 1, y, 1) for y, a, b in rows], K, PLASTIC, (True, True), 50))
    o.add(*[quad((s_ * .0137, .195, 0), (0, 0, -.0260 * s_), (0, .0600, 0), None, 'e0a81c', PLASTIC) for s_ in (1, -1)])
    if not Q.lo: o.add(*[quad((s_ * .0140, .195, 0), (0, 0, -.0225 * s_), (0, .0565, 0), None, '26282c', PLASTIC) for s_ in (1, -1)], quad((.0142, .0770, .006), (0, 0, -.0030), (0, .0030, 0), None, 'ff3420', GLOW), quad((.0142, .0770, -.006), (0, 0, -.0030), (0, .0030, 0), None, '38d040', GLOW), rbox((.004, .016, .010), .001, 'c8501e', PLASTIC, c=(.0135, .0480, 0)))
    o.tip = (0, .30, 0)


@item('flashlight', .36, 'light police metal melee tool', 'cyl', beam=[0, 1, 0])
def flashlight(o):
    n = seg(12, 6); K = '1b1c1f'; p = [(0, -.0980), (.0140, -.0980, .002), (.0155, -.0930), (.0155, -.0800), (.0145, -.0790), (.0145, .0640), (.0165, .0700), (.0165, .0850), (.0225, .1080), (.0235, .1120), (.0235, .1340, .001), (.0215, .1360)]
    o.add(lathe(p if not Q.lo else [p[i] for i in (0, 1, 5, 7, 9, 11)], K, DARK, n, n), lathe([(.0215, .1360), (.0205, .1320), (.0060, .1200), (0, .1200)], 'd8dce0', METAL, n, n), lathe([(.0060, .1202), (.0040, .1230), (0, .1235)], 'fff4d8', GLOW, n, n), lathe([(.0212, .1345), (0, .1345)], 'eef4f8', GLASS, n, n))
    if not Q.lo: o.add(*[lathe([(.0145, y - .004), (.0155, y), (.0145, y + .004)], '2a2c30', DARK, n) for y in np.linspace(-.068, .046, 5)], lathe([(.0050, 0), (.0045, .0020), (0, .0022)], '3a3d42', RUBBER, 8).rx(90).mv(0, .0780, .0162))
    o.tip = (0, .136, 0)
