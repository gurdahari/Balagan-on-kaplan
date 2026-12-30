"""Things people move about the street: a mattress for two, a market trolley of cloth. Appended to the pack with `build.py add mattress market_trolley`."""
from bake import *
N = lambda a, b: a if not Q.lo else b


@item('mattress', 18, 'soft big furniture', 'box')
def mattress(o):
    """stands on its long edge, 1.90 x .90 x .19 m; origin under its middle. Quilted cream cotton, striped band, piping, two handles of webbing"""
    L, H, D = 1.90, .90, .190; e = .055; nu, nv = 30, 14
    def face(s):
        def f(u, v):
            z, y = (u - .5) * (L - e), (v - .5) * (H - e); q = np.abs(np.sin(u * 9 * pi + v * 4.5 * pi) * np.sin(u * 9 * pi - v * 4.5 * pi)) ** .6; b = np.clip(np.minimum(np.minimum(u, 1 - u) * L, np.minimum(v, 1 - v) * H) / .10, 0, 1)
            return np.stack([s * (D / 2 - .012 + .020 * smooth(b) + .008 * q * b), H / 2 + y, -z * s], -1)
        return f
    C = lambda P: mix('cdc6b6', 'efeadf', smooth(np.abs(np.sin((P[:, 2] / L + .5) * 9 * pi + (P[:, 1] / H) * 4.5 * pi) * np.sin((P[:, 2] / L + .5) * 9 * pi - (P[:, 1] / H) * 4.5 * pi)), .02, .45) * .8 + .2 * noise(P * 6, 5))
    for s in (1, -1): o.add(sheet(face(s), nu, nv, C, FABRIC, lo=(6, 3), two=False, rim=False))
    band = lambda P: mix('8fa3b4', 'dcdfe0', (np.sin((P[:, 2] + P[:, 1]) * 120) > .2).astype(float)); o.add(rbox((D - .014, H - .012, L - .012), .050, band if not Q.lo else 'b9c3cb', FABRIC, 2 if not Q.lo else 1, c=(0, H / 2, 0)))
    if not Q.lo:
        for s in (1, -1):
            pts = []
            for y0, z0, sy, sz in ((H - e, L / 2 - e, 1, 1), (H - e, -L / 2 + e, 1, -1), (e, -L / 2 + e, -1, -1), (e, L / 2 - e, -1, 1)):
                A = [(sin(t), cos(t)) for t in ((0, pi / 4, pi / 2) if sy * sz > 0 else (pi / 2, pi / 4, 0))]; pts += [(s * (D / 2 - .012), y0 + sy * .049 * a, z0 + sz * .049 * b) for a, b in A]
            o.add(tube(pts, .0075, 'f4f0e6', FABRIC, 6, 4, False, True))
        for z in (-.45, .45): o.add(tube([(0, H + .001, z - .10), (0, H + .024, z - .06), (0, H + .026, z + .06), (0, H + .001, z + .10)], .010, '5d6b78', FABRIC, 5, 3))
    o.tip = (0, H, 0)


@item('market_trolley', 6.0, 'bag cloth heavy', 'box', tint=[.55, .12, .14])
def market_trolley(o):
    """two wheels, a bent steel frame and a tall checked bag; pulled behind like a suitcase, leek and a loaf look out"""
    K = lambda P: mix('ffffff', '8e8e8e', ((np.sin(P[:, 0] * 95) > .55) | (np.sin(P[:, 1] * 95) > .55) | (np.sin(P[:, 2] * 95) > .55)).astype(float) * .75); W, D = .165, .115
    ring = lambda y, w, d, k=0.: np.stack([w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .5, np.full(len(a), y) + k * np.sin(3 * a + 1), .015 + d * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5], 1); a = np.arange(N(28, 8)) / N(28, 8) * 2 * pi
    ys = ((.085, .150, .100), (.10, W, D), (.22, W + .006, D + .010), (.36, W, D + .004), (.50, W + .004, D + .002), (.64, W - .008, D - .010), (.70, W - .020, D - .022)) if not Q.lo else ((.085, .15, .10), (.36, W, D), (.70, .145, .093))
    o.add(loft([ring(y, w, d, .006 * (y > .5)) for y, w, d in ys], K, TINT, (True, False), 70), loft([ring(y, w * .95, d * .94, .006) for y, w, d in ys[-2:][::-1]], '777777', TINT, (False, True), 70))
    if not Q.lo:
        o.add(sheet(lambda u, v: np.stack([(u - .5) * .285, .712 + .030 * np.sin(u * pi) - .16 * np.abs(v - .5) ** 1.6 - .25 * np.abs(u - .5) ** 3, .015 + (v - .5) * .205], -1), 6, 5, 'dddddd', TINT, th=.004))
        for x, t, c in ((-.07, 14, '7fae52'), (-.045, 6, '9cc46a'), (-.09, 20, '6b9a45')): o.add(tube([(x, .62, .0), (x - .01, .80, -.02 - t * .001), (x - .02 - t * .0012, .93, -.05 - t * .002)], .012, c, FOOD, 6, 3))
        o.add(sweep([(.075, .60, .03), (.085, .74, .02), (.095, .86, -.005), (.097, .885, -.012)], [.026, .030, .026, .012], [.024, .027, .024, .010], lambda P: mix('c98a3e', 'e8c07a', noise(P * 40, 6)), FOOD, 8, 4))
    for s in (1, -1):
        o.add(tube([(.125 * s, .055, .145), (.125 * s, .30, .140), (.118 * s, .86, .118), (.100 * s, .985, .082), (.080 * s, 1.025, .070)] if not Q.lo else [(.125 * s, .055, .145), (.118 * s, .86, .118), (.080 * s, 1.025, .070)], .0085, 'b9bec4', METAL, 7, 3)); o.add(tube([(.125 * s, .066, .140), (.125 * s, .066, -.085)], .0065, 'b9bec4', METAL, 6, 3) if not Q.lo else None)
        o.add(lathe([(.012, -.013), (.030, -.010), (.062, -.012), (.078, -.012), (.082, 0), (.078, .012), (.062, .012), (.030, .010), (.012, .013)] if not Q.lo else [(.0, -.012), (.082, -.010), (.082, .010), (.0, .012)], lambda P: mix('2a2c30', '9aa0a6', (np.hypot(P[:, 0], P[:, 2]) < .060).astype(float)), RUBBER, 18, 7).rz(90).mv(.190 * s, .082, .140))
    o.add(*([tube([(-.200, .082, .140), (.200, .082, .140)], .007, '9aa0a6', METAL, 6, 3), tube([(-.125, .066, -.085), (.125, .066, -.085)], .0065, 'b9bec4', METAL, 6, 3)] if not Q.lo else []), rbox((.170, .026, .030), .010, '26282c', RUBBER, c=(0, 1.025, .070))); t = radians(40); o.hold((0, 1.025, .070), (1, 0, 0), (0, -cos(t), sin(t))); o.tip = (0, 0, 0)


# ---------------------------------------------------------------- the rest of a flat; long side = Z, origin on the floor under the middle
def _cloth(a, b, f=9): return lambda P: mix(a, b, .55 * noise(P * f, 5) + .45 * (np.sin(P[:, 1] * 420 + P[:, 2] * 90) * np.sin(P[:, 2] * 420) > 0))
@item('sofa_two', 34, 'soft big furniture', 'box', tint=[.60, .42, .16])
def sofa_two(o):
    """1.52 m long, .80 deep, .78 high; two loose cushions, a third one thrown on it, short round legs"""
    C = _cloth('d4d4d4', 'f6f6f6'); g = N(3, 1); o.add(rbox((.70, .17, 1.36), .035, C if not Q.lo else 'e4e4e4', TINT, g, c=(.01, .215, 0)))
    b = rbox((.17, .50, 1.30), .070, C if not Q.lo else 'e4e4e4', TINT, g, c=(-.300, .530, 0)); o.add(b)
    for s in (1, -1):
        o.add(rbox((.74, .47, .145), .060, C if not Q.lo else 'dedede', TINT, g, c=(.005, .365, s * .685)), rbox((.555, .150, .600), .055, C if not Q.lo else 'ececec', TINT, g, c=(.080, .372, s * .306)))
        if not Q.lo:
            o.add(tube([(.350, .345, s * .02), (.350, .345, s * .59)], .006, 'bdbdbd', TINT, 5, 6))
            for x in (-.30, .30): o.add(lathe([(.016, 0), (.018, .004), (.026, .132), (0, .134)], lambda P: mix('6b4a2c', '8d6741', noise(P * 40, 3)), WOOD, 8).mv(x, 0, s * .62))
    if not Q.lo: o.add(rbox((.12, .36, .38), .058, lambda P: mix('2f5d62', '3f7a7a', noise(P * 9, 4)), FABRIC, 3, c=(-.165, .620, .40)))
    o.tip = (0, .78, 0)
@item('door_old', 16, 'wood big furniture', 'box')
def door_old(o):
    """an old white door on its long edge, 2.02 x .84 x .045 m: four panels, chipped paint, a brass handle"""
    W = lambda P: mix(mix('e9e4d8', 'd8d0bf', noise(P * 5, 4)), '8b6b48', smooth(noise(P * [30, 14, 14], 7) + .35 * smooth(np.abs(P[:, 1] - .42), .36, .42), .72, .84)); o.add(rbox((.036, .84, 2.02), .004, W if not Q.lo else 'ded8ca', WOOD, 1, c=(0, .42, 0)))
    if not Q.lo:
        for s in (1, -1):
            for y in (.235, .605):
                for z, l in ((-.52, .72), (.42, .92)): o.add(rbox((.010, .265, l), .004, lambda P: W(P + 3), WOOD, 1, c=(s * .0195, y, z)), rbox((.006, .185, l - .085), .003, lambda P: mix('f1ecdf', 'dcd4c2', noise(P * 6, 4)), WOOD, 1, c=(s * .0262, y, z)))
            o.add(tube([(s * .018, .075, .02), (s * .062, .075, .02), (s * .066, .075, .05), (s * .066, .075, .135)], .009, 'b08d3e', METAL, 7, 4), rbox((.006, .040, .200), .002, 'a5833a', METAL, 1, c=(s * .024, .075, -.015)))
    o.tip = (0, .84, 0)
@item('picture_big', 7, 'wood big art', 'box')
def picture_big(o):
    """a painting for the new wall, 1.40 x .94 m, still without a hook: a sea with a red sun, broad brush"""
    def art(P): y = P[:, 1] / .94; z = P[:, 2] / 1.40; w = .05 * noise(P * [1, 3, 9], 5); c = mix('f2b45a', 'e8744a', smooth(y + w, .55, .95)); c = np.where((y + w < .46)[:, None], mix('1d5c7a', '49a0a8', noise(P * [1, 40, 5], 5)), c); r = np.hypot(z - .14, (y - .60) * .67); c = np.where((r < .105)[:, None] & (y + w >= .46)[:, None], rgb('d8362a'), c); k = (np.abs(z - .14 + .02 * np.sin(y * 60)) < .05) & (y + w < .46) & (np.sin(y * 95) > 0); return np.where(k[:, None], rgb('f0a05a'), c)
    o.add(sheet(lambda u, v: np.stack([np.full_like(u, .016), .02 + v * .90, (.5 - u) * 1.36], -1), N(28, 2), N(18, 2), art if not Q.lo else '7f8a80', MATTE, two=False), rbox((.020, .90, 1.36), .002, 'cbb894', FABRIC, 1, c=(0, .47, 0)))
    for y in (.012, .928): o.add(rbox((.046, .024, 1.40), .003, '3b2a1c', WOOD, 1, c=(0, y, 0)))
    for z in (.688, -.688): o.add(rbox((.046, .94, .024), .003, '3b2a1c', WOOD, 1, c=(0, .47, z)))
    o.tip = (0, .94, 0)
@item('pram_goods', 9, 'metal wheels heavy', 'box', tint=[.13, .17, .30])
def pram_goods(o):
    """an old pram that has become a shopping cart: four wire wheels, a push bar at the back (-z, 1.02 m high), in the tub two bags, a pot plant, a loaf and oranges"""
    a = np.arange(N(22, 8)) / N(22, 8) * 2 * pi; ring = lambda y, w, l, z=0.: np.stack([w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, np.full(len(a), y), z + l * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6], 1)
    o.add(loft([ring(.40, .13, .27), ring(.43, .175, .335), ring(.55, .205, .385), ring(.68, .215, .400)] if not Q.lo else [ring(.40, .14, .28), ring(.68, .215, .40)], lambda P: mix('e8e8e8', 'ffffff', noise(P * 12, 4)), TINT, (True, False), 60), loft([ring(.675, .205, .390), ring(.60, .195, .375)], '6f6f6f', FABRIC, (False, True), 60), tube(ring(.683, .216, .402), .011, 'c9cdd2', METAL, 6, None, False, True) if not Q.lo else rbox((.02, .02, .02), .004, 'c9cdd2', METAL, 1, c=(.2, .68, 0)))
    for s in (1, -1):
        o.add(tube([(s * .205, .70, -.34), (s * .212, .86, -.46), (s * .212, 1.00, -.555), (s * .200, 1.020, -.570)], .0095, 'c9cdd2', METAL, 7, 4), tube([(s * .200, .155, -.30), (s * .190, .36, .02), (s * .20, .155, .32)], .0085, 'b9bec4', METAL, 6, 4))
        for z, r in ((-.30, .150), (.32, .120)):
            x = s * .245; o.add(lathe([(r - .016, -.011), (r, -.008), (r, .008), (r - .016, .011)] if not Q.lo else [(0, -.008), (r, -.008), (r, .008), (0, .008)], '23262a', RUBBER, N(20, 8)).at((x, r, z), (1, 0, 0)))
            if not Q.lo:
                for k in range(6): t = k * pi / 6; d = np.array([0, np.sin(t), np.cos(t)]) * (r - .014); o.add(tube([(x, r - d[1], z - d[2]), (x, r + d[1], z + d[2])], .0022, 'd5d9dd', METAL, 4, 1))
    if not Q.lo:
        for z, r in ((-.30, .150), (.32, .120)): o.add(tube([(-.250, r, z), (.250, r, z)], .007, '9aa0a6', METAL, 6, 1))
    o.add(tube([(-.202, 1.020, -.570), (.202, 1.020, -.570)], .0145, '2b2d31', RUBBER, N(8, 5), 2))
    bag = lambda x, z, w, l, h, c, d: o.add(loft([np.stack([x + w * (1 - .25 * k) * np.cos(a) * (1 + .08 * np.sin(3 * a + k * 5)), np.full(len(a), .58 + h * k), z + l * (1 - .30 * k) * np.sin(a) * (1 + .08 * np.sin(2 * a + k * 4))], 1) for k in ((0, .35, .7, .92, 1.) if not Q.lo else (0, 1.))], lambda P: mix(c, d, noise(P * 14, 5)), PLASTIC, (False, True), 70)); bag(-.07, -.18, .115, .150, .24, 'e9e6de', 'cfcbc0'); bag(.075, -.13, .10, .12, .19, '3d7a57', '2f6347')
    if not Q.lo:
        o.add(lathe([(.060, 0), (.085, .125), (.078, .130), (0, .118)], 'b0603c', PLASTIC, 14).mv(.03, .60, .20)); L = np.random.RandomState(4)
        for k in range(15): t = k * 2.4; q = .10 + .012 * k; o.add(sweep([(.03, .72, .20), (.03 + .45 * q * np.cos(t), .80 + .014 * k, .20 + .45 * q * np.sin(t)), (.03 + q * np.cos(t), .84 + .016 * k, .20 + q * np.sin(t))], [.004, .030, .003], [.002, .004, .002], lambda P: mix('3f7d3a', '78a94f', noise(P * 20, 3)), FOOD, 6, 3))
        o.add(sweep([(-.13, .62, .05), (-.15, .80, .08), (-.17, .95, .10), (-.173, .975, .102)], [.028, .032, .028, .010], [.026, .029, .025, .008], lambda P: mix('c98a3e', 'e8c07a', noise(P * 40, 6)), FOOD, 8, 4))
        for x, z in ((-.10, .27), (-.05, .31), (-.13, .33), (-.08, .29)): o.add(lathe([(0, -.036), (.026, -.026), (.037, 0), (.026, .026), (0, .035)], 'e8861f', FOOD, 9).mv(x, .690 + .02 * (z == .29), z))
    o.tip = (0, 1.03, -.57)
