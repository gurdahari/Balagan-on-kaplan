"""What is worn on the body. Origin = joint in the rest pose, +Z = forward, so the outside of a backpack is -Z."""
from bake import *
import labels as A
from protest import _straps
from daily import N, BLK, DK, AL

alias('backpack_hand', 'backpack', ((1, 0, 0), -90), (0, .142, .196), mass=1.2, tags='bag cloth')


def _oval(y, w, z0, z1, n, p=.5):
    """rounded rectangle at height y: half width w, from z0 (at the back of the wearer) to z1 (outside)"""
    a = np.arange(n) / n * 2 * pi + pi / n; c, s_ = np.cos(a), np.sin(a); return np.stack([w * np.sign(c) * np.abs(c) ** p, np.full(n, y), (z0 + z1) / 2 - (z1 - z0) / 2 * np.sign(s_) * np.abs(s_) ** p], 1)


@item('backpack', 2.5, 'bag cloth worn', 'box', tint=[.10, .16, .28], at='back')
def backpack(o):
    n = N(16, 8); R = ((-.300, .125, -.125, -.225), (-.288, .148, -.112, -.248), (-.10, .154, -.108, -.262), (.060, .142, -.110, -.235), (.130, .112, -.118, -.200), (.152, .060, -.130, -.172)); R = R if not Q.lo else [R[i] for i in (0, 2, 3, 5)]
    K = lambda P: mix('ffffff', 'c4c4c4', noise(P * [22, 14, 22], 3)); o.add(loft([_oval(*r, n) for r in R], K, TINT, (True, True), 60), rbox((.230, .200, .055), .022, K, TINT, 2 if not Q.lo else 1, c=(0, -.175, -.268)))
    if not Q.lo:
        o.add(tube(spl([(-.146, -.13, -.235), (-.138, .03, -.225), (-.100, .118, -.190), (0, .146, -.166), (.100, .118, -.190), (.138, .03, -.225), (.146, -.13, -.235)], 13), .0034, BLK, PLASTIC, 4, 3, False), tube([(-.095, -.088, -.2935), (.095, -.088, -.2935)], .0030, BLK, PLASTIC, 4, 3), rbox((.060, .032, .003), .001, 'c89a5e', LEATHER, c=(0, -.150, -.2965)))
        o.add(lathe([(0, -.105), (.030, -.105, .004), (.030, .050), (.013, .078), (.013, .094), (0, .095)], '8fc0d0', PLASTIC, 9).mv(.163, -.170, -.185), loft([_oval(-.292, .034, -.150, -.222, 8) + [.163, 0, 0], _oval(-.175, .036, -.148, -.224, 8) + [.163, 0, 0]], '2b2d32', FABRIC, (True, False), 50))
    o.add(tube(spl([(-.034, .140, -.140), (-.026, .185, -.142), (.026, .185, -.142), (.034, .140, -.140)], N(7, 4)), .0070, BLK, FABRIC, 5, 3)); _straps(o, BLK, -.215, -.122); o.tip = (0, 0, -.2)


def _cube(o, label):
    """the big cube of the couriers: the print covers the whole face, so there is no patch of another colour on the cloth"""
    w, h, d, y, z = .425, .440, .345, -.105, -.318; K = lambda P: mix('ffffff', 'dedede', noise(P * 16, 3)); o.add(rbox((w, h, d), .020, K, TINT, c=(0, y, z)), rbox((w + .012, .034, d + .012), .012, BLK, FABRIC, c=(0, y + h / 2 - .012, z)))
    b, t = y - h / 2 + .024, y + h / 2 - .034; m, k = (b + t) / 2, (t - b) / 2
    for c, ex in (((0, m, z - d / 2 - .0006), (-w / 2 + .021, 0, 0)), ((w / 2 + .0006, m, z), (0, 0, -d / 2 + .021)), ((-w / 2 - .0006, m, z), (0, 0, d / 2 - .021))): e = np.array(ex); r = abs(e).max() / k; o.add(quad(c, e, (0, k, 0), A.uv(label, u0=.5 - r / 2, u1=.5 + r / 2) if r < .97 else A.uv(label)))
    if not Q.lo:
        for c, e in (((0, b + .030, z - d / 2 - .0011), (-.188, 0, 0)), ((w / 2 + .0011, b + .030, z), (0, 0, -.148)), ((-w / 2 - .0011, b + .030, z), (0, 0, .148))): o.add(quad(c, e, (0, .0125, 0), None, 'f2f5f6', METAL))
        o.add(*[tube([(sx * (w / 2 - .004), y - h / 2 + .012, z + sz * (d / 2 - .004)), (sx * (w / 2 - .004), y + h / 2 - .03, z + sz * (d / 2 - .004))], .0062, BLK, FABRIC, 5, 3, False) for sx in (1, -1) for sz in (1, -1)], tube(spl([(-.05, y + h / 2, z), (-.04, y + h / 2 + .035, z), (.04, y + h / 2 + .035, z), (.05, y + h / 2, z)], 7), .0075, BLK, FABRIC, 5, 3), quad((.0, y + h / 2 + .0060, z), (-.115, 0, 0), (0, 0, -.115), A.uv(label)))
    _straps(o, BLK, -.215, -.140); o.tip = (0, 0, -.3)


@item('delivery_bag', 2.4, 'bag cloth worn bike', 'box', tint=[0, .539, .806], at='back')
def delivery_bag(o):
    """Wolt"""
    _cube(o, 'b_wolt')


@item('delivery_bag_10bis', 2.4, 'bag cloth worn bike', 'box', tint=[1, .216, 0], at='back')
def delivery_bag_10bis(o):
    """10bis"""
    _cube(o, 'b_10bis')


@item('sling_bag', .6, 'bag cloth worn', 'box', tint=[.05, .05, .06], at='chest')
def sling_bag(o):
    """small bag across the chest"""
    T = lambda g: g.rz(-32).rx(-6).mv(.012, -.060, .205); K = lambda P: mix('ffffff', 'cccccc', noise(P * 40, 3)); o.add(T(rbox((.250, .130, .062), .024, K, TINT, 2 if not Q.lo else 1)), T(rbox((.170, .080, .020), .009, K, TINT, c=(-.005, -.012, .034))) if not Q.lo else None)
    P = spl([(-.100, .010, .212), (-.128, .110, .165), (-.112, .205, .070), (-.100, .222, .004), (-.066, .130, -.110), (0, 0, -.142), (.095, -.120, -.128), (.178, -.185, -.050), (.190, -.180, .070), (.150, -.160, .170), (.105, -.125, .212)], N(17, 8)); o.add(sweep(P, .0165, .0016, BLK, FABRIC, 4, 4, up=(-.7, .7, 0), p=9, crease=30))
    if not Q.lo: o.add(T(tube([(-.105, .040, .0318), (.105, .040, .0318)], .0026, 'b8bcc0', METAL, 4, 3)), T(rbox((.030, .012, .004), .001, 'c8ccd0', METAL, c=(.055, -.012, .045))))
    o.tip = (0, -.06, .2)


@item('handbag_worn', 1., 'bag leather worn', 'box', tint=[.30, .12, .06], at='chest')
def handbag_worn(o):
    """bag on a long strap, from the right shoulder to the left hip"""
    n = N(14, 8); T = lambda g: g.ry(62).mv(.196, -.415, -.040); a = np.arange(n) / n * 2 * pi + pi / n; c, s_ = np.cos(a), np.sin(a); f = lambda y, w, d: np.stack([w * np.sign(c) * np.abs(c) ** .5, np.full(n, y), d * np.sign(s_) * np.abs(s_) ** .5], 1); K = lambda P: mix('ffffff', 'c8c8c8', noise(P * 40, 3))
    o.add(T(loft([f(-.095, .115, .032), f(-.085, .125, .038), f(.075, .118, .030), f(.090, .105, .018)] if not Q.lo else [f(-.095, .120, .036), f(.090, .110, .022)], K, TINT, (True, True), 55)), T(prism([(-.121, .094), (.121, .094), (.108, -.018), (0, -.040), (-.108, -.018)], .006, K, TINT, 0, 'z', c=(0, 0, .036))), T(rbox((.024, .018, .008), .002, 'd0a848', METAL, c=(0, -.022, .042))) if not Q.lo else None)
    P = spl([(.198, -.335, .055), (.160, -.180, .176), (.080, -.02, .196), (-.040, .110, .162), (-.100, .205, .070), (-.102, .222, .004), (-.062, .130, -.112), (.030, -.02, -.142), (.120, -.170, -.132), (.190, -.335, -.130)], N(16, 8)); o.add(sweep(P, .0085, .0018, '9a9a9a', TINT, 4, 4, up=(-.7, .7, 0), p=9, crease=30)); o.tip = (.2, -.4, 0)


@item('guitar_case_worn', 3.4, 'music bag worn', 'box', at='back')
def guitar_case_worn(o):
    """gig bag on the back, neck up"""
    from daily import _GC
    pts = _GC if not Q.lo else [_GC[i] for i in (0, 2, 3, 5, 6, 8, 9, 11, 13)]; out = [(x, y - .46) for x, y in pts] + [(-x, y - .46) for x, y in pts[::-1] if x > 0]; T = lambda g: g.rx(4).mv(0, 0, -.185); K = lambda P: mix('1d1f24', '2c2f36', noise(P * 18, 3))
    o.add(T(prism(out, .112, K, FABRIC, .018 if not Q.lo else 0, 'z', crease=50)))
    if not Q.lo: o.add(T(rbox((.260, .200, .022), .008, '24272d', FABRIC, c=(0, -.300, -.062))), T(quad((0, -.300, -.0735), (-.050, 0, 0), (0, .020, 0), None, 'c8322a', FABRIC)), T(quad((.0, .30, -.0575), (-.016, 0, 0), (0, .016, 0), None, 'e8c040', FABRIC)))
    _straps(o, BLK, -.215, -.135); o.tip = (0, .5, -.2)


@item('tallit_fringes', .05, 'cloth worn', 'box', at='hip')
def tallit_fringes(o):
    """white fringes hanging from under the shirt at the four corners"""
    for sx in (1, -1):
        for z, zz in ((.128, 1), (-.130, -1)):
            p = np.array([.105 * sx, .004, z]); o.add(tube([p, p + [.004 * sx, -.060, .012 * zz]], .0040, 'f2efe6', FABRIC, 5, 3), *[sweep([p + [.004 * sx, -.058, .012 * zz], p + [.010 * sx + .009 * k, -.150, .020 * zz + .004 * k], p + [.008 * sx + .016 * k, -.250 - .012 * k, .014 * zz + .003 * k]], .0034, .0012, 'efebe0', FABRIC, 4, 3) for k in ((-1, 0, 1) if not Q.lo else (0,))])
    o.tip = (0, 0, .13)
