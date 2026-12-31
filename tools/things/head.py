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
    o.meta['at'] = 'head'; o.ao = .7; o.meta['stand'] = True


@item('helmet_riot', 1.5, 'helmet police worn head', 'ball')
def helmet_riot(o): _riot(o, False)
@item('helmet_riot_down', 1.5, 'helmet police worn head', 'ball')
def helmet_riot_down(o): _riot(o, True)


def baseball(o, col, m, label=None, brim=None, tex=None, open_back=False):
    """cap with six panels, button and curved peak"""
    c = (0, .100, .003); R = (.1080, .1355, .1310); e = lambda a: 13. - 7 * smooth(abs(a), 40, 160); n = 24
    def f(P, az, la): q = 1 - .010 * np.exp(-(((az + 30) % 60 - 30) / 4.) ** 2) * (1 - smooth(la, 70, 88)); P[:, 0] *= q; P[:, 2] *= q; P[:, 1] = np.where(P[:, 2] > 0, P[:, 1] + .006 * smooth(la, 20, 60) * np.cos(np.radians(la)), P[:, 1]); return P
    g = dome(e, R, c, col, m, n, 6, .0035, (12, 3), inner=mix(col, '000000', .35) if m != TINT else '4a4a4a', im=m if m != TINT else FABRIC, f=f, crease=60); o.add(g)
    bc = brim or col; k = 12 if not Q.lo else 6; az = np.linspace(-64, 64, k + 1); a = np.radians(az); le = np.radians([e(q) + 1.5 for q in az]); rows = []
    for t in (0, .5, 1) if not Q.lo else (0, 1):
        s_ = 1.004 - .02 * (t == 0); x, z = R[0] * np.cos(le) * np.sin(a) * s_ * (1 + .02 * t), R[2] * np.cos(le) * np.cos(a) * s_ + .078 * t * np.cos(a * .90) ** .55; rows.append(np.stack([x, c[1] + R[1] * np.sin(le) - .012 * t - .030 * t * (np.abs(x) / .095) ** 2.2, z + c[2]], 1))
    U = np.array(rows); D = U - [0, .0032, 0]; lp = lambda R_, q: loft(R_, q, m, (False, False), 70, closed=False); br = [lp(U, bc), lp(D[::-1], mix(bc, '000000', .25) if m != TINT else bc), lp([U[-1], D[-1]], bc)]; br = [b.inv() if (b.fn * v).sum() < 0 else b for b, v in zip(br, ((0, 1, 0), (0, -1, 0), (0, 0, 1)))]; o.add(*br)
    if not Q.lo: o.add(ball(.0075, .004, .0075, bc, m, 8, 4, c=(0, c[1] + R[1] + .001, c[2]), a0=-10))
    if label: q = decal(g, A.uv(label), (0, c[1] + .072, c[2] + .110), (.048, 0, 0), (0, .0135, -.0050), .0009, .2); o.add(q)
    o.meta['at'] = 'head'


@item('police_cap', .09, 'cap cloth police worn head', 'box')
def police_cap(o): baseball(o, NAVY, FABRIC, 'police')


# ---------------------------------------------------------------- riders
_FULL = np.array([(-.048, .088, .132, .098), (-.034, .108, .156, .114), (.000, .122, .170, .130), (.040, .1290, .1700, .1405), (.090, .1315, .1600, .1470), (.140, .1300, .1490, .1480), (.185, .1160, .1260, .1350), (.222, .0880, .0910, .1040), (.246, .0530, .0530, .0620), (.257, .0200, .0200, .0240)])      # y, half width, front, back


def _full(y, az, off=0., R=_FULL):
    """point on the shell of the full helmet"""
    a = np.radians(az); y = np.broadcast_to(np.asarray(y, float), a.shape); x, f, b = (np.interp(y, R[:, 0], R[:, i]) for i in (1, 2, 3)); c = np.cos(a); return np.stack([(x + off) * np.sin(a), y, np.where(c > 0, f + off, b + off) * np.sign(c) * np.abs(c) ** .94], -1)


@item('helmet_moto', 1.5, 'helmet worn head bike', 'ball', tint=[.70, .08, .07])
def helmet_moto(o):
    """full face, dark visor closed"""
    n = 22 if not Q.lo else 9; az = np.arange(n) / n * 360. + (0 if n % 2 == 0 else 20); ys = _FULL[:, 0] if not Q.lo else _FULL[[0, 2, 4, 5, 7, 8], 0]; rows = [_full(y, az) for y in ys]
    o.add(loft(rows, lambda P: np.where((P[:, 1] < -.040)[:, None], rgb('202226'), rgb('ffffff')) if not Q.lo else np.tile(rgb('ffffff'), (len(P), 1)), TINT, (False, True), 75), loft([_full(.050, az, -.020), _full(-.030, az, -.016), rows[0]], '1a1b1e', FABRIC, (True, False), 75))
    k = 12 if not Q.lo else 5; a = np.linspace(-80, 80, k + 1); w = np.abs(a / 80.) ** 3; p = lambda t, off: np.stack([_full((.048 + .020 * wi) + ((.134 - .012 * wi) - (.048 + .020 * wi)) * t, ai, off) for ai, wi in zip(a, w)]); vis = lambda T, off, col, m: loft([p(t, off) for t in T], col, m, (False, False), 80, closed=False)
    o.add(vis((-.10, 0, .5, 1, 1.10) if not Q.lo else (0, 1), .0012, '15171b', RUBBER) if not Q.lo else None, vis((0, .35, .7, 1) if not Q.lo else (0, 1), .0030, '10151d', FOOD))
    if not Q.lo:
        q = lambda y0, y1, a0, a1, off, col, m, j=3: loft([np.stack([_full(y, v, off) for v in np.linspace(a0, a1, j)]) for y in (y0, y1)], col, m, (False, False), 80, closed=False)
        o.add(q(-.012, .012, -17, 17, .0042, '15171b', RUBBER, 6), *[q(.158, .178, 27 * s_ - 8, 27 * s_ + 8, .0052, '15171b', PLASTIC) for s_ in (1, -1)], *[lathe([(.0150, 0), (.0135, .0060, .002), (0, .0070)], '1c1e22', PLASTIC, 10).rz(-90 * s_).mv(_full(.092, 82. * s_, -.001)) for s_ in (1, -1)])
        for s_ in (1, -1):                                                         # two stripes from the brow over the crown to the neck
            M = [_full(y, 9. * s_ if y < .20 else 9. * s_ * (1 + (y - .20) * 24), .0010) for y in (.142, .165, .185, .205, .222)] + [_full(y, 180 - (9. * s_ if y < .20 else 9. * s_ * (1 + (y - .20) * 24)), .0010) for y in (.222, .205, .185, .140, .090, .040)]; M = np.array(M); M[:, 0] = .024 * s_; M += unit(M - [0, .10, 0]) * .0018; W = np.array([.0085, 0, 0]); g = loft([M - W * s_, M + W * s_], '3a3a3c', TINT, (False, False), 80, closed=False); g = g if (g.fn[:, 1].sum() > 0) else g.inv(); o.add(g.ao(1, False))
    o.meta['at'] = 'head'; o.ao = .6; o.tip = (0, .1, .16); o.meta['stand'] = True


@item('helmet_open', 1.1, 'helmet worn head bike', 'ball', tint=[.90, .89, .84])
def helmet_open(o):
    """jet helmet of the scooter riders with a smoked visor in front of the eyes"""
    c = (0, .108, .006); R = (.1300, .1420, .1490); e = face_edge(16, -44, -44, 50, 74); g = dome(e, R, c, 'ffffff', TINT, 20, 6, .014, (11, 3), rim='303236'); o.add(g); m = 20 if not Q.lo else 11
    o.add(tube([(np.array(c) + np.array([(R[0] - .003) * cos(radians(e(a))) * sin(radians(a)), (R[1] - .003) * sin(radians(e(a))), (R[2] - .003) * cos(radians(e(a))) * cos(radians(a))])).tolist() for a in np.arange(m) * 360. / m], .0065, '17181b', RUBBER, 5, 3, closed=True))
    o.add(visor(70, -.066, .050, (.1395, .1620), (0, 0, 0), '5a6a74', GLASS, 10, 4, .0022, bow=lambda a: .030 * (np.abs(a) / 70.) ** 2.5, drop=.004).mv(0, c[1] + .004, c[2]), visor(70, .044, .060, (.1405, .1625), (0, 0, 0), '1c1e22', PLASTIC, 10, 4, .0035).mv(0, c[1] + .004, c[2]))
    if not Q.lo:
        for s_ in (1, -1): o.add(lathe([(.0125, 0), (.0115, .0050, .0015), (0, .0055)], '26282c', PLASTIC, 10).rz(-90 * s_).mv((R[0] + .003) * s_, c[1] + .050, c[2] + .030))
        w = []
        for a in (0, 180): w += [np.array(c) + np.array([0, (R[1] + .0028) * sin(radians(l)), (R[2] + .0028) * cos(radians(l)) * (1 if a == 0 else -1)]) for l in ((34, 48, 62, 76) if a == 0 else (90, 74, 58, 42, 26, 8, -10, -26))]
        M = np.array(w); g = loft([M - [.013, 0, 0], M + [.013, 0, 0]], 'b8301e', PLASTIC, (False, False), 80, closed=False); g = g if g.fn[:, 1].sum() > 0 else g.inv(); o.add(g.ao(1, False))
    o.add(chin('16171a', .104, .030, .020, -.034, .090)); o.meta['at'] = 'head'; o.ao = .7; o.meta['stand'] = True


@item('helmet_bike', .28, 'helmet worn head bike', 'ball', tint=[.12, .42, .72])
def helmet_bike(o):
    """bicycle helmet: dark core with long ribs, the gaps between them are the vents"""
    c = np.array([0, .112, .002]); R = np.array([.1130, .1200, .1330]); e = lambda a: 10. - 14. * float(smooth(abs(a), 40, 95)) - 16. * float(smooth(abs(a), 110, 170)); o.add(dome(e, R, c, '1b1c1f', MATTE, 14, 4, .006, (9, 2), inner='2a2b2e'))
    for q in (-62, -31, 0, 31, 62) if not Q.lo else (-52, 0, 52):
        t = radians(q); f = np.radians(np.linspace(-84, 78, 9)) if not Q.lo else np.radians(np.linspace(-80, 76, 5)); O = R + .009; P = np.stack([O[0] * np.cos(f) * sin(t), O[1] * np.cos(f) * cos(t), O[2] * np.sin(f)], 1) + c; w = (.0155 if not Q.lo else .026) * np.interp(np.cos(f), [.3, .7, 1], [.62, .90, 1.]); o.add(sweep(P, w, .0095, lambda V, q=q: mix('ffffff', 'c4c4c4', smooth(np.linalg.norm((V - c) / (O + .004), axis=1), 1.03, .97)), TINT, 6, 4, up=np.array([cos(t), -sin(t), 0]), p=3.2, crease=50))
    k = 18 if not Q.lo else 9; az = np.arange(k) / k * 360.; E_ = np.radians([e((a + 180) % 360 - 180) + 3. for a in az]); a = np.radians(az); O = R + .0065; rim = np.stack([O[0] * np.cos(E_) * np.sin(a), O[1] * np.sin(E_), O[2] * np.cos(E_) * np.cos(a)], 1) + c; o.add(tube(rim, 1., 'ffffff', TINT, sect=np.array([(-.0125, -.0060), (.0125, -.0070), (.0125, .0050), (-.0125, .0075)]), closed=True, up=(0, 1, 0), crease=50))
    o.add(chin('16171a', .102, .090, .020, -.034, .090)); o.meta['at'] = 'head'; o.ao = .8; o.meta['stand'] = True


# ---------------------------------------------------------------- everyday hats
C0, R0 = np.array([0, .100, .003]), (.1080, .1355, .1310)      # middle and radii that clear the hair of all avatars


@item('cap', .09, 'cap cloth worn head', 'box', tint=[.02, .07, .22])
def cap(o): baseball(o, 'ffffff', TINT)


def _kippah(o, r, pat, col, m, tilt=-33.):
    e = lambda a: 90. - r; g = dome(e, (R0[0] + .000, R0[1] - .002, R0[2] - .002), (0, 0, 0), col, m, 20, 4, .0022, (10, 2), inner='4a4a4a' if m == TINT else col, im=m)
    if pat is not None and not Q.lo: g = g.paint(pat)
    o.add(g.rx(tilt).mv(*C0)); o.tip = (0, .23, -.06)
@item('kippah_knit', .01, 'cloth worn head', 'box', tint=[.07, .16, .34])
def kippah_knit(o):
    """crocheted, light rim with a pattern"""
    def pat(P, C): a = np.arctan2(P[..., 0], P[..., 2]); q = np.degrees(np.arctan2(np.hypot(P[..., 0], P[..., 2]), P[..., 1])); k = np.where(q > 22, 2.6 + 1.6 * np.sign(np.sin(a * 10)), np.where(q > 15, 1., np.where(q > 8, 1.9, 1.))); return C * k[..., None]
    _kippah(o, 29., pat, 'ffffff', TINT)
@item('kippah_black', .01, 'cloth worn head', 'box')
def kippah_black(o): _kippah(o, 33., None, '17171a', FABRIC, -26.)


def _hat(o, col, m, H, W, droop, band=None, pinch=0., top=.86, roll=0., y0=.128, n=26, taper=.96, tex=None, th=.0035):
    """hat with a brim all round: H height of the crown, W width of the brim, droop = how far its edge hangs, roll = edge turned up at the sides"""
    n = n if not Q.lo else 12; a = np.arange(n) / n * 2 * pi; rx, rz = R0[0] + .003, R0[2] + .004; E = lambda q, y: np.stack([rx * q * np.sin(a), np.full(n, y), rz * q * np.cos(a) + C0[2]], 1)
    def brim(t, dy=0.): x, z = (rx + W * t) * np.sin(a), (rz + W * t * 1.04) * np.cos(a) + C0[2]; return np.stack([x, y0 + dy - droop * t ** 1.4 + roll * t ** 2 * np.abs(np.sin(a)) ** 2, z], 1)
    def crown(t): R = E(1 + (taper - 1) * t, y0 + H * t); return R
    lid = crown(1.); q = lid.copy(); q[:, [0, 2]] = (q[:, [0, 2]] - [0, C0[2]]) * top + [0, C0[2]]; q[:, 1] += .010 - pinch * .3; mid = q.copy(); mid[:, 0] *= .42 if pinch else .5; mid[:, 2] = (mid[:, 2] - C0[2]) * .55 + C0[2]; mid[:, 1] += .004 - pinch
    c1 = crown(.72)
    if pinch: k = np.exp(-((np.abs(np.degrees(np.arctan2(np.sin(a), np.cos(a)))) - 34) / 16.) ** 2); lid[:, [0, 2]] *= (1 - .10 * k)[:, None]; q[:, [0, 2]] *= (1 - .12 * k)[:, None]
    rows = [brim(1.), *([brim(.5)] if not Q.lo else []), brim(0.) + [0, .003, 0], crown(.10), *([c1] if not Q.lo else []), lid, q, mid]; o.add(loft(rows, col, m, (False, True), 65)); inn = [brim(0., -th), *([brim(.5, -th)] if not Q.lo else []), brim(1., -th), brim(1.)]; o.add(loft(inn, col if m != TINT else 'c4c4c4', m, (False, False), 70)); o.add(loft([E(.985, y0 + H * .7), E(.985, y0 - th)], '1a1a1c' if m != TINT else '6a6a6a', m if m == TINT else FABRIC, (False, False), 70))
    if band: o.add(loft([E(1.012, y0 + .004), E(1.010, y0 + .034)], band, FABRIC, (False, False), 70))
    o.tip = (0, y0 + H, 0)
@item('hat_black', .20, 'cloth worn head', 'box')
def hat_black(o): _hat(o, '1a1a1d', FABRIC, .105, .068, .004, '0c0c0e', .022, roll=.010)
@item('hat_straw', .10, 'cloth worn head beach', 'box')
def hat_straw(o): _hat(o, lambda P: mix('e8d3a0', 'b8955a', smooth(np.sin(np.hypot(P[:, 0], P[:, 2]) * 520 + P[:, 1] * 420) * .5 + .5 + .4 * noise(P * 60, 3), .3, 1.1)), FABRIC, .098, .092, .016, '2a4a6a', .012)
@item('bucket_hat', .10, 'cloth worn head', 'box', tint=[.34, .36, .20])
def bucket_hat(o): _hat(o, 'ffffff', TINT, .092, .040, .052, None, 0., top=.93, y0=.134, taper=.88)


@item('beanie', .08, 'cloth worn head', 'box', tint=[.34, .06, .05])
def beanie(o):
    c = C0 + [0, .001, -.004]; e = lambda a: 20. - 26 * smooth(abs(a), 30, 150); f = lambda P, az, la: P * (1 + .012 * np.cos(np.radians(az * 13)) * (1 - smooth(la, 60, 88)))[:, None] * [1, 1 + .06 * 1, 1]; o.add(dome(e, (.1095, .1375, .1330), c, lambda P: mix('ffffff', 'cccccc', noise(P * 90, 3)), TINT, 26, 6, .003, (12, 3), inner='5a5a5a', im=TINT, f=f if not Q.lo else None, crease=80)); n = N_(26, 12); a = np.arange(n) / n * 2 * pi; az = (np.degrees(a) + 180) % 360 - 180; L_ = np.radians([e(q) for q in az])
    ring_ = lambda d, k: np.stack([(.1095 + k) * np.cos(L_ + d) * np.sin(a), (.1455 + k) * np.sin(L_ + d), (.1330 + k) * np.cos(L_ + d) * np.cos(a)], 1) + c; o.add(loft([ring_(-.03, .001), ring_(0, .0065), ring_(.26, .0065), ring_(.30, .001)], 'd8d8d8', TINT, (False, False), 70)); o.tip = (0, .24, 0)


@item('headscarf', .12, 'cloth worn head', 'box', tint=[.10, .22, .34])
def headscarf(o):
    """wound scarf with a knot at the nape"""
    e = lambda a: 27. - 34 * smooth(abs(a), 45, 100) - 22 * smooth(abs(a), 100, 165); W = lambda P: np.clip(.72 + .34 * np.sin(P[:, 1] * 95 + np.abs(P[:, 0]) * 40 + P[:, 2] * 30), .45, 1.12)[:, None] * np.ones(3)
    f = lambda P, az, la: P * (1 + .010 * np.sin(np.radians(la * 9 + np.abs(az) * 1.5)))[:, None]; o.add(dome(e, (.1130, .1390, .1360), C0, W, TINT, 24, 7, .003, (12, 3), inner='5a5a5a', im=TINT, f=f if not Q.lo else None, crease=80)); o.add(ball(.062, .050, .046, W, TINT, N_(12, 7), N_(8, 4), 7, 4, c=(0, .045, -.150)))
    if not Q.lo:
        for s_ in (1, -1): o.add(sweep(spl([(.02 * s_, .040, -.185), (.045 * s_, -.030, -.175), (.040 * s_, -.115, -.160)], 7), lambda d: .016 + .012 * d, .0024, 'c8c8c8', TINT, 5, 3, p=6, up=(0, 0, 1), crease=50))
        a = np.linspace(-2.05, 2.05, 13); L_ = np.radians([e(degrees(q)) + 5 for q in a]); o.add(sweep(np.stack([.1150 * np.cos(L_) * np.sin(a), .1410 * np.sin(L_), .1385 * np.cos(L_) * np.cos(a)], 1) + C0, .0110, .0030, 'f2dca8', TINT, 5, 3, up=(0, 1, 0), p=4, crease=60))
    o.tip = (0, .24, 0)


def N_(a, b): return a if not Q.lo else b


# ---------------------------------------------------------------- glasses, headphones, masks
def _glasses(o, col, m, lens, ml, w=.0265, h=.0215, full=True, fr=.0022):
    y, z = .0870, .1215
    for s_ in (1, -1):
        a = np.arange(N_(12, 6)) / N_(12, 6) * 2 * pi; bow = lambda x: -.10 * abs(x) - 1.7 * x * x; c, s1 = np.cos(a), np.sin(a); X = .0345 * s_ + w * np.sign(c) * np.abs(c) ** .8; Y = y + h * np.sign(s1) * np.abs(s1) ** .8 + .002; Z = z + np.array([bow(x) for x in X]) + .030 * .1; P = np.stack([X, Y, Z], 1)
        g = G(np.r_[P, [[.0345 * s_, y + .002, z + bow(.0345) + .003]]], [[i, (i + 1) % len(P), len(P)] for i in range(len(P))], lens, ml, 80); g = g if g.fn[:, 2].mean() > 0 else g.inv(); o.add(g, g.inv() if ml != GLASS and not Q.lo else None)
        if full and not Q.lo: o.add(tube(P, fr, col, m, 4, 3, closed=True))
        e = np.array([(.0345 + w) * s_, y + .010, z + bow(.0345 + w) + .002]); o.add(tube([e, (.0800 * s_, y + .010, z - .040), (.1010 * s_, y + .006, .020), (.1020 * s_, y + .002, -.004), (.0960 * s_, y - .020, -.022)], [.0024, .0021, .0019, .0019, .0017], col, m, 4, 3))
    o.add(tube(spl([(-.0100, y + .006, z + .002), (0, y + .010, z + .0075), (.0100, y + .006, z + .002)], N_(5, 3)), fr * .95, col, m, 4, 3)); o.tip = (0, y, z)


@item('sunglasses', .03, 'glasses worn head', 'box')
def sunglasses(o): _glasses(o, '17171a', PLASTIC, lambda P: mix('0c0d12', '2a2420', smooth(P[:, 1], .11, .066)), FOOD)
@item('glasses', .03, 'glasses worn head', 'box', tint=[.04, .03, .03])
def glasses(o): _glasses(o, 'ffffff', TINT, 'e8f0f2', GLASS, .0240, .0195, fr=.0016)
alias('sunglasses_hand', 'sunglasses', ((0, 1, 0), 90), (-.079, -.0870, .010), tags='glasses small')


@item('headphones_on', .26, 'electronic music worn head', 'box', tint=[.80, .78, .72])
def headphones_on(o):
    """large ones over the ears"""
    a = np.radians(np.linspace(-84, 84, N_(15, 7))); P = np.stack([(R0[0] + .012) * np.sin(a), C0[1] + (R0[1] + .010) * np.cos(a), np.full(len(a), -.006)], 1); o.add(sweep(P, .0130, lambda d: .0045 + .0040 * np.exp(-((d - .5) / .26) ** 2), 'ffffff', TINT, 6, 4, up=(0, 0, 1), p=3, crease=50))
    for s_ in (1, -1): T = lambda g: g.rz(-90 * s_).mv(0, .084, .002); n = N_(14, 7); o.add(T(lathe([(.0370, .0890), (.0400, .0960), (.0400, .1060), (.0340, .1085)] if not Q.lo else [(.0380, .089), (.0390, .107)], '1c1c1f', LEATHER, n, n, 60)), T(lathe([(.0385, .1060), (.0380, .1180), (.0300, .1250), (0, .1260)] if not Q.lo else [(.039, .107), (.034, .124), (0, .126)], 'ffffff', TINT, n, n, 50)), T(lathe([(.0240, .1262), (0, .1264)], 'd0d0d0', TINT, 10, 6)) if not Q.lo else None)
    o.tip = (0, .24, 0)
alias('headphones', 'headphones_on', ((1, 0, 0), 180), (0, .246, -.006), tags='electronic music small')


@item('face_mask', .01, 'medical cloth worn head', 'box', tint=[.42, .66, .78])
def face_mask(o):
    f = lambda u, v: np.stack([(u - .5) * 2 * (.066 + .012 * v), -.020 + .092 * v - .004 * np.abs(u - .5), .1430 - .016 * (v - .55) ** 2 * 4 - .30 * np.abs(u - .5) ** 2 * (1 - .15 * v) + .012 * np.exp(-((u - .5) / .12) ** 2) * v * (1.1 - v) * 4 * .6], -1); nu, nv = N_(8, 4), N_(6, 2); g = sheet(f, nu, nv, lambda P: np.clip(.86 + .12 * np.sin(P[:, 1] * 260), .7, 1)[:, None] * np.ones(3), TINT, (4, 2), two=False); g = g if g.fn[:, 2].mean() > 0 else g.inv(); o.add(g, g.inv().new(C=g.C * .8) if not Q.lo else None)
    for s_ in (1, -1): o.add(tube(spl([(.065 * s_, -.016, .068), (.088 * s_, .020, .030), (.100 * s_, .062, -.008), (.101 * s_, .096, .000), (.092 * s_, .092, .032), (.077 * s_, .068, .070)], N_(9, 4)), .0011, 'f4f4f2', FABRIC, 3, 3, False))
    o.tip = (0, .03, .14)


@item('hard_hat', .38, 'helmet worn head', 'ball', tint=[.86, .56, .03])
def hard_hat(o):
    e = face_edge(20., 10., 6.); R = (.1180, .1440, .1430); c = C0 + [0, .004, 0]; o.add(dome(e, R, c, 'ffffff', TINT, 24, 6, .004, (12, 3), inner='c8c8c8', im=TINT, crease=70)); n = N_(24, 12); a = np.arange(n) / n * 2 * pi; az = (np.degrees(a) + 180) % 360 - 180; L_ = np.radians([e(q) for q in az]); W = .010 + .042 * np.exp(-(az / 46.) ** 2); r = lambda k, dy: np.stack([(R[0] * np.cos(L_) + W * k) * np.sin(a), R[1] * np.sin(L_) + dy - .010 * k, (R[2] * np.cos(L_) + W * k) * np.cos(a)], 1) + c; o.add(loft([r(0, -.003), r(1, -.0035), r(1, 0), r(0, .002)], 'ffffff', TINT, (False, False), 50))
    if not Q.lo:
        for x, w in ((0, .012), (.040, .006), (-.040, .006)): t = np.radians(np.linspace(28, 152, 11)); q = np.sqrt(max(0, 1 - (x / R[0]) ** 2)); o.add(sweep(np.stack([np.full(11, x), R[1] * q * np.sin(t), R[2] * q * np.cos(t)], 1) + c, w, .0042, 'f4f4f4', TINT, 4, 4, up=(1, 0, 0), p=4, crease=60))
    o.tip = (0, .25, 0)


@item('press_helmet', 1.3, 'helmet press worn head', 'ball')
def press_helmet(o):
    """blue helmet of the reporters"""
    BL = '274a86'; e = face_edge(21., -4., -12., 60., 88.); c = C0 + [0, .002, 0]; R = (.1220, .1470, .1470); K = lambda P: mix(BL, '1e3a6c', noise(P * 60, 3)); g = dome(e, R, c, K, FABRIC, 24, 6, .008, (12, 3), inner='17181b', crease=70); o.add(g); d = lambda ax, z, ex: o.add(decal(g, A.uv('press'), (0, .165, z), ex, (0, .021, 0), .0016, .15))
    d(1, .14, (.058, 0, 0)); d(1, -.14, (-.058, 0, 0)); o.add(chin(BLK)) if not Q.lo else None; o.tip = (0, .25, 0)
