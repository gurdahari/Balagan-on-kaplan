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
