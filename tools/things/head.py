"""Worn on the head: origin = head joint (neck and skull meet), rest pose, +Z = face. The skull reaches from about y .0 to .225, x +-.095, z -.10 to .115 (nose .14)."""
from bake import *
import labels as A

NAVY, BLK = '1b2742', '1c1d20'


def dome(edge, r, c, col, m, n=20, k=6, th=.004, lo=(10, 3), top=90., inner='1a1a1c', im=FABRIC, crease=50, f=None, pw=1., rim=None):
    """shell round the skull: edge(azimuth in degrees, 0 = face, + = left) -> latitude where it ends; r = radii (x, y, z) from the middle c. f(P, az, lat) may push the points about"""
    n, k = (n, k) if not Q.lo else lo; az = np.arange(n) / n * 360.; s_, c_ = np.sin(np.radians(az)), np.cos(np.radians(az)); e = np.array([edge((a + 180) % 360 - 180) for a in az]); c = np.array(c, float)
    def row(t, off):
        la = np.radians(e + (top - e) * t); P = np.stack([(r[0] + off) * np.cos(la) * s_, (r[1] + off) * np.sin(la), (r[2] + off) * np.cos(la) * c_], 1); P = P if f is None else f(P, (az + 180) % 360 - 180, np.degrees(la)); return P + c
    ts = np.linspace(0, 1, k + 1) ** pw; ti = np.linspace(0, 1, max(2, k // 2) + 1); O = [row(t, 0) for t in ts]; I_ = [row(t, -th) for t in ti][::-1]
    def tipped(R): R = [q.copy() for q in R]; return R
    o_ = loft(tipped(O), col, m, (False, False), crease); i_ = loft(tipped(I_), inner, im, (False, False), crease); rm = loft([I_[-1], O[0]], rim or col, m, (False, False), 80); return join(o_, i_, rm)


def face_edge(front, side, back, w0=52., w1=80.):
    """lower edge of a helmet: latitude in front, at the ears and behind"""
    def f(a): a = abs(a); return front + (side - front) * smooth(a, w0, w1) if a < 100 else side + (back - side) * smooth(a, 100, 150)
    return lambda a: float(f(a))


def visor(az, y0, y1, r, c, col, m, n=10, lo=4, th=.0025, bow=None, drop=0., tilt=0.):
    """curved shield in front of the face: from azimuth -az to +az, heights y0..y1 below and above c"""
    k = n if not Q.lo else lo; a = np.radians(np.linspace(-az, az, k + 1)); b = bow or (lambda q: 0. * q); R = []
    for t in (0, .5, 1) if not Q.lo and y1 - y0 > .05 else (0, 1): y = y0 + (y1 - y0) * t; z = r[1] - drop * (1 - t) ** 2; R.append(np.stack([r[0] * np.sin(a), y + b(np.degrees(a)) * (1 - t), z * np.cos(a)], 1))
    U = np.array(R); g = loft(U, col, m, (False, False), 80, closed=False); V = U.copy(); V[..., 0] *= 1 - th / r[0]; V[..., 2] *= 1 - th / r[1]; g = join(g, loft(V[:, ::-1], col, m, (False, False), 80, closed=False), loft([V[0], U[0]], col, m, (False, False), 80, closed=False), loft([U[-1], V[-1]], col, m, (False, False), 80, closed=False)); return g.rx(tilt).mv(*c)


def chin(col=BLK, x=.088, y=.045, z=.020, y1=-.030, z1=.088, w=.0060):
    """strap from the ears under the chin"""
    return tube(spl([(x, y, z), (x * .86, y * .1, z + .030), (.030, y1 + .004, z1), (0, y1, z1 + .003), (-.030, y1 + .004, z1), (-x * .86, y * .1, z + .030), (-x, y, z)], 9, 5), 1., col, FABRIC, sect=np.array([(-.0010, -w), (.0010, -w), (.0010, w), (-.0010, w)]), up=(0, .3, 1), caps=False)


def _riot(o, down):
    c = (0, .108, .008); R = (.128, .140, .146); e = face_edge(22, -38, -46, 48, 74); g = dome(e, R, c, lambda P: mix('1b2742', '223050', noise(P * 30, 2) * .6), PLASTIC, 20, 6, .012, (11, 3)); o.add(g)
    o.add(tube([(np.array(c) + np.array([(R[0] + .001) * cos(radians(e(a))) * sin(radians(a)), (R[1] + .001) * sin(radians(e(a))), (R[2] + .001) * cos(radians(e(a))) * cos(radians(a))])).tolist() for a in np.arange(20 if not Q.lo else 11) * 360. / (20 if not Q.lo else 11)], .0045, '121316', RUBBER, 4, 3, closed=True))
    q = decal(g, A.uv('police'), (0, c[1] + .098, c[2] + .108), (.060, 0, 0), (0, .0140, -.0110), .0009, .2)
    if q is not None: o.add(q)
    if not Q.lo: q = decal(g, A.uv('police'), (0, c[1] + .030, c[2] - .144), (-.055, 0, 0), (0, .0150, .0010), .0009, .2); o.add(q)
    v = visor(74, -.165, .062, (.139, .165), (0, 0, 0), 'e4eef2', GLASS, 10, 4, .0025, drop=.016); fr = visor(75, .052, .070, (.1405, .1665), (0, 0, 0), '17181b', PLASTIC, 10, 4, .0045)
    ed = visor(74, -.171, -.163, (.1395, .1500), (0, 0, 0), '17181b', RUBBER, 10, 4, .0035)
    T = (lambda g_: g_.mv(0, c[1] + .012, c[2])) if down else (lambda g_: g_.rx(-92).mv(0, c[1] + .020, c[2] - .004)); o.add(T(v), T(fr), T(ed) if not Q.lo else None)
    for s_ in (1, -1): o.add(lathe([(.0190, 0), (.0180, .0070, .002), (.0100, .0090), (0, .0090)] if not Q.lo else [(.019, 0), (0, .009)], '101113', PLASTIC, 12, 5).rz(-90 * s_).mv((R[0] + .008) * s_, c[1] + .020, c[2] + .006))
    if not Q.lo: o.add(chin('16171a', .100, .040, .020, -.034, .090))
    else: o.add(chin('16171a', .100, .040, .020, -.034, .090))
    o.meta['at'] = 'head'; o.ao = .7


@item('helmet_riot', 1.5, 'helmet police worn head', 'ball')
def helmet_riot(o): _riot(o, False)
@item('helmet_riot_down', 1.5, 'helmet police worn head', 'ball')
def helmet_riot_down(o): _riot(o, True)


def baseball(o, col, m, label=None, brim=None, tex=None, open_back=False):
    """cap with six panels, button and curved peak"""
    c = (0, .100, .003); R = (.1080, .1355, .1310); e = lambda a: 13. - 7 * smooth(abs(a), 40, 160); n = 24
    def f(P, az, la): q = 1 - .010 * np.exp(-(((az + 30) % 60 - 30) / 4.) ** 2) * (1 - smooth(la, 70, 88)); P[:, 0] *= q; P[:, 2] *= q; P[:, 1] = np.where(P[:, 2] > 0, P[:, 1] + .006 * smooth(la, 20, 60) * np.cos(np.radians(la)), P[:, 1]); return P
    g = dome(e, R, c, col, m, n, 6, .0035, (12, 3), inner=mix(col, '000000', .35) if m != TINT else '4a4a4a', im=m if m != TINT else FABRIC, f=f, crease=60); g = g if tex is None else join(skin(g.sel(slice(0, None)), A.uv(tex), 'y') if False else g); o.add(g)
    bc = brim or col; k = 12 if not Q.lo else 6; az = np.linspace(-64, 64, k + 1); a = np.radians(az); le = np.radians([e(q) + 1.5 for q in az]); rows = []
    for t in (0, .5, 1) if not Q.lo else (0, 1):
        s_ = 1.004 - .02 * (t == 0); x, z = R[0] * np.cos(le) * np.sin(a) * s_ * (1 + .02 * t), R[2] * np.cos(le) * np.cos(a) * s_ + .078 * t * np.cos(a * .90) ** .55; rows.append(np.stack([x, c[1] + R[1] * np.sin(le) - .012 * t - .030 * t * (np.abs(x) / .095) ** 2.2, z + c[2]], 1))
    U = np.array(rows); D = U - [0, .0032, 0]; lp = lambda R_, q: loft(R_, q, m, (False, False), 70, closed=False); br = [lp(U, bc), lp(D[::-1], mix(bc, '000000', .25) if m != TINT else bc), lp([U[-1], D[-1]], bc)]; br = [b.inv() if (b.fn * v).sum() < 0 else b for b, v in zip(br, ((0, 1, 0), (0, -1, 0), (0, 0, 1)))]; o.add(*br)
    if not Q.lo: o.add(ball(.0075, .004, .0075, bc, m, 8, 4, c=(0, c[1] + R[1] + .001, c[2]), a0=-10))
    if label: q = decal(g, A.uv(label), (0, c[1] + .072, c[2] + .110), (.048, 0, 0), (0, .0135, -.0050), .0009, .2); o.add(q)
    o.meta['at'] = 'head'


@item('police_cap', .09, 'cap cloth police worn head', 'box')
def police_cap(o): baseball(o, NAVY, FABRIC, 'police')
