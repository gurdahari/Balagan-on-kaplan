"""First aid. Green and white general signs only, no emblem of a real service."""
from bake import *
import labels as A
from street import HANG, dirty


@item('stretcher', 7.8, 'medic twohand', 'box')
def stretcher(o):
    """hand of the rear carrier: the fist lies on the right pole, the stretcher goes forward along +Y"""
    X, L_, h = .265, 2.10, .095; ORN = lambda P: mix('e8661c', 'c9551a', smooth(noise(P * 7, 3), .4, .9)); g = []
    for s_ in (1, -1):
        g += [tube([(X * s_, h, -L_ / 2 + .10), (X * s_, h, L_ / 2 - .10)], .0155, 'b8bcc0', METAL, 7, 4), *[tube([(X * s_, h, e * (L_ / 2 - .135)), (X * s_, h, e * L_ / 2)], .0185, '1d1e21', RUBBER, 7, 4) for e in (1, -1)]]
        g += [tube(rpath([(X * s_, h, z - .055), (X * s_, .012, z - .040, .02), (X * s_, .012, z + .040, .02), (X * s_, h, z + .055)], None, 2, 1), .0085, '3a3d42', DARK, 5, 3, False) for z in (-.62, .62)]
    sag = lambda u, v: np.stack([(u - .5) * 2 * X, h + .012 - .040 * (1 - (2 * u - 1) ** 4) * np.sin(np.clip(v, .02, .98) * pi) ** .3, (.5 - v) * (L_ - .30)], -1)
    g.append(sheet(sag, 6, 8, ORN, FABRIC, (2, 1), .003))
    if not Q.lo:
        g += [tube([(X * s_, h, -L_ / 2 + .155), (X * s_, h, L_ / 2 - .155)], .0195, ORN, FABRIC, 7, 4, False) for s_ in (1, -1)] + [tube([(-X, h - .010, z), (X, h - .010, z)], .0075, '8d9195', METAL, 5, 3, False) for z in (-.62, .62)]
        for z in (-.42, .30): g.append(sheet(lambda u, v, z=z: np.stack([(u - .5) * 2 * (X - .01), h + .016 - .036 * (1 - (2 * u - 1) ** 4), z + .025 - .05 * v], -1), 6, 1, '1d1e21', FABRIC, None, .002)); g.append(rbox((.060, .012, .058), .003, 'c0c4c8', METAL, c=(.03, h - .008, z)))
    o.add(*g); o.hold((-X, h, -L_ / 2 + .065), (0, 0, 1), (0, -1, 0)); o.grip2 = (X, h, -L_ / 2 + .065); o.tip = (0, h, L_ / 2)
alias('stretcher_front', 'stretcher', shift=(0, -1.970, 0))


def _case(o, w, h, d, col, lab, trim='16181a', m=PLASTIC):
    o.add(rbox((w, h, d), .014, col, m, k=1, c=(0, h / 2, 0), lo_r=.0)); o.add(*[quad((0, h * .47, (d / 2 + .0006) * s_), (h * .62 * s_, 0, 0), (0, h * .42, 0), A.uv(lab)) for s_ in (1, -1)])
    o.add(tube(rpath([(-.060, h - .004, 0), (-.055, h + .034, 0, .015), (.055, h + .034, 0, .015), (.060, h - .004, 0)], None, 3, 1), .0095, trim, RUBBER, 7, 4, False))
    if not Q.lo: o.add(rbox((w + .003, .006, d + .003), .001, trim, RUBBER, c=(0, h * .93, 0)), *[rbox((.030, .034, .006), .002, 'c0c4c8', METAL, c=(x, h * .93 - .006, d / 2 + .003)) for x in (-w * .33, w * .33)])
    o.hold((0, h + .034, 0), (1, 0, 0), (0, -1, 0)); o.tip = (0, 0, 0)


@item('first_aid_kit', 2.6, 'medic box', 'box')
def first_aid_kit(o): _case(o, .300, .215, .125, '1f7a4c', 'aid')
@item('defibrillator', 1.9, 'medic box', 'box')
def defibrillator(o): _case(o, .250, .215, .095, 'f2c318', 'aed')
