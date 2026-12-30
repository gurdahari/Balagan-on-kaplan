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
