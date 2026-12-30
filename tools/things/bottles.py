"""Bottles, cans and cups. They stand along +Y; `neck` = where to hold a bottle that is used as a club (turned over)."""
from bake import *
import labels as A


def wrap(prof, k, n, uv, col=(1, 1, 1)):
    """label over k of the n segments of a turned body, centred on the front (same angles as the body, so it never cuts into it)"""
    return lathe(prof, col, LABEL, k, k, 80, 0, 0, -180 * k / n, 180 * k / n, uv)


def crown(y, r=.0142, col='c9a24a'):
    """crown cork with its little teeth"""
    if Q.lo: return lathe([(r * 1.05, y - .005), (r * .95, y + .001), (0, y + .001)], col, METAL, 8, 6)
    k = 26; a = np.arange(k) / k * 2 * pi; w = np.where(np.arange(k) % 2, 1.10, .97); R = lambda rr, h, z: np.stack([rr * h * np.sin(a), np.full(k, z), rr * h * np.cos(a)], 1)
    return loft([R(r * 1.03, w, y - .0054), R(r, .35 * w + .65, y - .0015), R(r * .90, np.ones(k), y + .0010)], col, METAL, (True, True), 50)


def lip(y, r, ri, h, col, m=GLASS, n=12):
    """ring lip with a dark hole"""
    if Q.lo: return []
    return [lathe([(r - .0004, y - h - .001), (r + .0010, y - h + .0004), (r + .0010, y - .0008), (r, y), (ri, y), (ri * .96, y - .012)], col, m, n, crease=50), lathe([(ri * .97, y - .010), (0, y - .010)], '120a06', MATTE, n)]


@item('beer_bottle', .55, 'bottle glass drink breakable throw melee', 'cyl', stand=True, neck=[0, .078, 0])
def beer_bottle(o): _beer(o, '642f0f', 'beer', 'beer_neck', '35160a')
@item('beer_green', .55, 'bottle glass drink breakable throw melee', 'cyl', stand=True, neck=[0, .078, 0])
def beer_green(o): _beer(o, '2c7040', 'green', None, '6b5a12', cap='e9e4d6')


def _beer(o, glass, lab, nlab, liq, cap='c9a24a'):
    n = seg(16, 8); y0 = -.105; up = lambda *p: [x.mv(0, y0) if x is not None else None for x in p]
    lo = lathe([(0, .005), (.0272, 0), (.0305, .0048), (.0305, .034)], glass, GLASS, n, n, 60); hi = lathe([(.0305, .104)] + [tuple(p) for p in spl([(.0305, .118), (.0292, .131), (.0245, .146), (.0185, .160), (.0152, .175), (.0138, .195), (.0132, .2155)], 7, 3)], glass, GLASS, n, n, 60)
    o.add(*up(lo, hi, wrap([(.0306, .034), (.0306, .104)], n, n, A.uv(lab)), *lip(.2215, .0132, .0092, .0052, glass)))
    if not Q.lo: o.add(*up(lathe([(0, .008), (.0268, .009), (.0268, .120), (.0222, .143), (.0130, .163), (0, .163)], liq, FOOD, 10, None, 60).ao(.2), wrap([(.0160, .1720), (.0144, .192)], n, n, A.uv(nlab)) if nlab else None))
    o.part('cap', crown(.2235, col=cap).mv(0, y0), pivot=(0, .2215 + y0, 0), axis=(0, 1, 0), kind='loose'); o.tip = (0, y0, 0)


@item('wine_bottle', 1.25, 'bottle glass drink breakable throw melee', 'cyl', stand=True, neck=[0, .135, 0])
def wine_bottle(o):
    n = seg(16, 8); y0 = -.115; gl = '1d3f26'; k = 8 if not Q.lo else 4
    g = [lathe([(0, .012), (.0335, 0), (.0375, .0055), (.0375, .190)] + [tuple(p) for p in spl([(.0362, .201), (.0295, .214), (.0200, .224), (.0158, .235), (.0146, .250)], 6, 2)], gl, GLASS, n, n, 60),
         lathe([(.0150, .238), (.0154, .2384), (.0150, .280), (.0159, .2806), (.0159, .2930), (.0148, .2985), (0, .2985)] if not Q.lo else [(.0154, .238), (.0154, .298), (0, .298)], '6a1020', DARK, n, 6, 40), wrap([(.0379, .055), (.0379, .145)], k + 2 if not Q.lo else k, n, A.uv('wine')) if Q.lo else wrap([(.0379, .055), (.0379, .145)], 10, n, A.uv('wine'))]
    if not Q.lo: g += [lathe([(0, .016), (.0335, .012), (.0335, .188), (.029, .206), (.013, .224), (0, .224)], '2c060c', FOOD, 10, None, 60).ao(.2), wrap([(.0379, .066), (.0379, .120)], 4, n, A.uv('wine', v0=.1, v1=.42)).ry(180)]
    o.add(*[x.mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('arak_bottle', 1.15, 'bottle glass drink breakable throw melee', 'cyl', stand=True, neck=[0, .118, 0])
def arak_bottle(o):
    n = seg(16, 8); y0 = -.110; gl = 'cfe0e6'; k = 10 if not Q.lo else 4
    g = [lathe([(0, .008), (.034, 0), (.0385, .0055), (.0385, .142), (.0365, .156), (.0300, .172), (.0205, .184), (.0150, .192), (.0140, .235)] if not Q.lo else [(0, .004), (.0365, 0), (.0385, .148), (.0150, .192), (.0140, .235)], gl, GLASS, n, n, 60), lathe([(.0158, .2115), (.0165, .2120), (.0165, .2400), (.0148, .2425), (0, .2425)] if not Q.lo else [(.0165, .212), (.0160, .2425), (0, .2425)], '1c4d96', DARK, n, 6, 40), wrap([(.0389, .042), (.0389, .128)], k, n, A.uv('arak'))]
    if not Q.lo: g += [lathe([(0, .010), (.0365, .010), (.0365, .146), (.0285, .171), (.012, .184), (0, .184)], 'd3e2ea', FOOD, 12, None, 60).ao(.15), lathe([(.0167, .2085), (.0167, .2110)], 'c8ccd0', METAL, n), wrap([(.0389, .055), (.0389, .110)], 4, n, A.uv('arak', u0=.02, u1=.32)).ry(180)]
    o.add(*[x.mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('water_bottle', .53, 'bottle plastic drink wet throw', 'cyl', stand=True)
def water_bottle(o):
    n = seg(16, 8); y0 = -.105; tint = 'cfe6f0'; R = .0322; rib = lambda y: [(R, y - .0035), (R - .0022, y), (R, y + .0035)]
    lo = [(0, .008), (.015, .007), (.0245, 0), (R, .009)] + (rib(.030) + rib(.044) if not Q.lo else []) + [(R, .0570), (.0315, .0585)]; hi = [(.0315, .1000), (R, .1015)] + (rib(.113) if not Q.lo else []) + [(R, .128)] + [tuple(p) for p in spl([(.0318, .134), (.0290, .149), (.0215, .167), (.0140, .180), (.0128, .190)], 5, 3)]
    g = [lathe(lo, tint, GLASS, n, n, 34), lathe(hi, tint, GLASS, n, n, 34), wrap([(.0315, .0585), (.0315, .1000)], n, n, A.uv('water')).ry(90), lathe([(.0145, .1905), (.0149, .1912), (.0147, .2040), (.0130, .2055), (0, .2055)] if not Q.lo else [(.0148, .190), (.0145, .2055), (0, .2055)], '1f63b5', PLASTIC, 18, 6, 40)]
    if not Q.lo: g += [lathe([(.0128, .1845), (.0162, .1850), (.0162, .1870), (.0128, .1876)], '1f63b5', PLASTIC, 14), lathe([(0, .008), (.0285, .010), (.0302, .130), (.0245, .154), (.0185, .163), (0, .163)], 'bcd8e8', FOOD, 12, None, 60).ao(.15)]
    o.add(*[x.mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('soda_bottle', 1.58, 'bottle plastic drink wet throw', 'cyl', stand=True)
def soda_bottle(o):
    n = seg(18, 8); y0 = -.150; tint = 'd6e4e4'; shoulder = [(.0425, .218), (.0350, .246), (.0240, .275), (.0160, .295), (.0132, .3105)]
    g = [lathe([(0, .012), (.022, .010), (.034, 0), (.0438, .012), (.0445, .024), (.0445, .098), (.0434, .1005)] if not Q.lo else [(0, .004), (.036, 0), (.0445, .020), (.0445, .1005)], tint, GLASS, n, n, 34), lathe([(.0434, .1675), (.0445, .170), (.0445, .198)] + [tuple(p) for p in spl(shoulder, 6, 3)], tint, GLASS, n, n, 34), wrap([(.0434, .1005), (.0434, .1675)] if not Q.lo else [(.0445, .1005), (.0445, .1675)], n if not Q.lo else 8, n, A.uv('cola_big')),
         lathe([(.0150, .3115), (.0155, .3122), (.0152, .3265), (.0136, .328), (0, .328)] if not Q.lo else [(.0155, .311), (.0150, .328), (0, .328)], 'f08a24', PLASTIC, 18, 6, 40)]
    if not Q.lo: g += [lathe([(0, .013), (.032, .006), (.0405, .018), (.0415, .200), (.0315, .246), (.0215, .270), (0, .270)], '1c0b08', FOOD, 12, None, 60).ao(.2), lathe([(.0130, .3062), (.0170, .3068), (.0170, .3092), (.0130, .3098)], tint, GLASS, 14)]
    o.add(*[x.ry(90).mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('can', .355, 'can metal drink wet throw', 'cyl', stand=True)
def can(o):
    n = seg(20, 8); y0 = -.056; al = 'd6d8da'; g = [wrap([(.0331, .0135), (.0331, .1015)], n, n, A.uv('cola_can')).ry(90)]
    if Q.lo: o.add(g[0].mv(0, y0), lathe([(0, .004), (.024, 0), (.0331, .0135)], al, METAL, n, n, 40).mv(0, y0), lathe([(.0331, .1015), (.0286, .1145), (0, .1115)], al, METAL, n, n, 40).mv(0, y0)); return
    g += [lathe([(0, .008), (.0205, .006), (.0225, 0), (.0245, 0), (.0331, .0135)], al, METAL, n, n, 40), lathe([(.0331, .1015), (.0322, .1048), (.0284, .1115), (.0288, .1145), (.0274, .1150), (.0262, .1112), (0, .1112)], al, METAL, n, n, 40)]; yy = .1112
    g += [prism(arc(0, .0085, (.0085, .0110), 0, 360, 12)[:-1], .0006, 'a9acb0', METAL, ax='y', c=(0, yy + .0003, 0)), prism([(-.0065, .004, .003), (.0065, .004, .003), (.0078, -.0165, .0065), (-.0078, -.0165, .0065)], .0011, 'c4c7ca', METAL, 0, 'y', holes=[[(-.0042, -.0070, .002), (.0042, -.0070, .002), (.0045, -.0130, .003), (-.0045, -.0130, .003)]], c=(0, yy + .0018, 0), rs=2), lathe([(.0026, 0), (.0022, .0026), (0, .0026)], 'c4c7ca', METAL, 8).mv(0, yy)]; o.add(*[x.mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('coffee_cup', .28, 'cup paper drink hot wet throw', 'cyl', stand=True)
def coffee_cup(o):
    n = seg(20, 8); y0 = -.060; W = 'f4f1ea'; K_ = '26211e'
    g = [lathe([(0, .004), (.0272, .004), (.0276, 0), (.0290, 0), (.0304, .020)] if not Q.lo else [(0, 0), (.029, 0), (.0304, .020)], W, MATTE, n, n, 40), wrap([(.0304, .020), (.0382, .0905)], n, n, A.uv('coffee')).ry(90), lathe([(.0382, .0905), (.0394, .1010)], W, MATTE, n, n)]
    if Q.lo: g.append(lathe([(.0418, .100), (.0405, .106), (.0365, .1165), (0, .1140)], K_, PLASTIC, n, n, 40))
    else: g += [lathe([(.0398, .0998), (.0419, .1004), (.0419, .1045), (.0401, .1062), (.0374, .1160), (.0350, .1166), (.0340, .1118), (0, .1114)], K_, PLASTIC, n, n, 40), lathe([(.0390, .0935), (.0408, .0955), (.0400, .0990)], W, MATTE, n), prism(arc(0, .0245, (.0055, .0026), 0, 360, 8)[:-1], .0004, '030202', MATTE, ax='y', c=(0, .1120, 0), caps=(False, True)), lathe([(.0014, .0004), (0, .0004)], '030202', MATTE, 6).mv(0, .1113, -.020)]
    o.add(*[x.mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('juice_cup', .42, 'cup plastic drink wet throw', 'cyl', stand=True)
def juice_cup(o):
    n = seg(18, 8); y0 = -.075; tint = 'e2eef0'; juice = lathe([(0, .004), (.0272, .004), (.0332, .055), (.0388, .100), (0, .101)] if not Q.lo else [(0, .004), (.0272, .004), (.0388, .100), (0, .100)], lambda P: mix('d9690c', 'f8ad2c', smooth(P[:, 1], .0, .1)), FOOD, n if Q.lo else 14, None, 40).ao(.25); o.part('liquid', juice.mv(0, y0), kind='fill', pivot=(0, .004 + y0, 0), axis=(0, 1, 0))
    g = [lathe([(0, .0012), (.0285, 0), (.0410, .1060), (.0425, .1068), (.0425, .1088)] if not Q.lo else [(0, .001), (.0285, 0), (.0425, .108)], tint, GLASS, n, n, 40), lathe([(.0436, .1066), (.0436, .1105)] + [(.0410 * cos(q), .1115 + .033 * sin(q)) for q in np.radians(np.linspace(8, 74, L(5, 3)))], tint, GLASS, n, n, 50), wrap([(.0338, .040), (.0384, .078)], 6 if not Q.lo else 4, n, A.uv('juice')) if not Q.lo else wrap([(.0342, .040), (.0390, .078)], 2, n, A.uv('juice'))]
    d = unit(np.array([.10, 1, .16])); p = np.array([-.006, .018, -.010]); b = p + d * .152; e = b + unit(np.array([.55, 1, .75])) * .045
    for i in range(1 if Q.lo else 7):
        a0, a1 = (p, b) if Q.lo else (p + d * .152 * i / 7, p + d * .152 * (i + 1) / 7); g.append(tube([a0, a1], .0034, 'e2483c' if i % 2 == 0 else 'f6f2ec', PLASTIC, 6, 3, False))
    g.append(tube([b, e], .0034, 'e2483c', PLASTIC, 6, 3, not Q.lo)); o.add(*[x.mv(0, y0) for x in g]); o.tip = (0, y0, 0)


@item('tumbler', .33, 'glass cup drink breakable throw', 'cyl', stand=True)
def tumbler(o):
    n = seg(20, 8); y0 = -.048; tint = 'd6e6e8'
    o.add(lathe([(0, .002), (.0312, 0), (.0342, .004), (.0386, .0905), (.0386, .0922), (.0374, .0925), (.0366, .0890), (.0325, .018), (.0290, .0145), (0, .0135)] if not Q.lo else [(0, 0), (.0335, 0), (.0386, .0925), (.0372, .0925), (.032, .015), (0, .0135)], tint, GLASS, n, n, 40).mv(0, y0)); o.part('liquid', lathe([(0, .0142), (.0300, .0160), (.0345, .052), (0, .052)], 'b8691a', FOOD, n if Q.lo else 14, None, 40).mv(0, y0), kind='fill', pivot=(0, .0142 + y0, 0), axis=(0, 1, 0)); o.tip = (0, y0, 0)


@item('mug', .36, 'cup ceramic drink hot breakable throw', 'cyl', stand=True)
def mug(o):
    n = seg(24, 8); y0 = -.050; X = .063; W = 'ece6da'; T_ = '2f7f8c'
    g = [lathe([(0, .003), (.0300, .003), (.0312, 0), (.0345, 0), (.0402, .007), (.0410, .0225)] if not Q.lo else [(0, 0), (.036, 0), (.041, .0225)], W, PLASTIC, n, n, 40), lathe([(.0410, .0225), (.0410, .0755)], T_, PLASTIC, n, n), lathe([(.0410, .0755), (.0412, .0935), (.0400, .0955), (.0385, .0950), (.0374, .0900), (.0372, .0600), (0, .0600)], W, PLASTIC, n, n, 40)]
    h = rpath([(-.0395, .080, 0), (-.058, .079, 0, .016), (-.0665, .050, 0, .030), (-.055, .021, 0, .016), (-.0385, .019, 0)], None, 4, 1); g.append(tube(h, .0058, W, PLASTIC, 8, 4, False, up=(0, 0, 1)).sc(1, 1, 1.35)); o.add(*[x.mv(X, y0) for x in g])
    o.part('liquid', lathe([(.0374, .0780), (0, .0785)], '3b1d0e', FOOD, n, None, 40).mv(X, y0), kind='fill', pivot=(X, .062 + y0, 0), axis=(0, 1, 0)); o.tip = (X, y0, 0)
