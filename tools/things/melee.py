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
