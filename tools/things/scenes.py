"""Things of the small street scenes: flowers, gifts, a wedding dress, the piano on the rope; coffee cart; pieces of walls and windows."""
from bake import *
import labels as A
from street import HANG, _between, dirty
from daily import N, slab, BLK, DK, AL, GRY


# ---------------------------------------------------------------- flowers and gifts
def _bloom(r, col, m=TINT, seed=1, wild=.16):
    """closed rose: wavy cup round a tight heart, opening to +Y"""
    n = N(10, 5); g = []
    for k, (q, h, c) in enumerate(((1., .95, .62), (.74, 1.12, .82), (.42, 1.22, 1.)) if not Q.lo else ((1., 1.1, .8),)):
        p = lathe([(.22 * r * q, -.45 * r), (r * q, .10 * r), (r * q * .96, .62 * r * h), (r * q * .62, .50 * r * h)], [c * v for v in rgb(col)] if m != TINT else (c, c, c), m, n, n, 70); g.append(p.map(lambda P, k=k: P * [1, 1, 1] + np.c_[P[:, 0] * wild * np.sin(3 * np.arctan2(P[:, 0], P[:, 2]) + k * 2 + seed) , .10 * r * np.sin(5 * np.arctan2(P[:, 0], P[:, 2]) + k + seed) * (P[:, 1] > 0), P[:, 2] * wild * np.sin(3 * np.arctan2(P[:, 0], P[:, 2]) + k * 2 + seed)]))
    g.append(lathe([(r * .60, .50 * r), (0, .74 * r)], (.5, .5, .5) if m == TINT else [.5 * v for v in rgb(col)], m, n, n)); return join(g)


def _leaf(p, d, l_, w, col='3f6b2e', up=(0, 1, 0)):
    """pointed leaf, folded along the middle"""
    d = unit(d); s_ = unit(np.cross(d, up)); u = np.cross(s_, d); p = np.array(p, float); P = np.array([p, p + d * l_ * .45 + s_ * w + u * w * .35, p + d * l_ - u * l_ * .12, p + d * l_ * .45 - s_ * w + u * w * .35, p + d * l_ * .5]); g = G(P, [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]], col, PLASTIC, 30); return join(g, g.inv())


@item('rose', .03, 'flower gift small', 'box', tint=[.72, .05, .09])
def rose(o):
    P = spl([(0, -.165, 0), (.002, 0, .001), (-.004, .14, -.002), (.004, .225, .004)], N(6, 3)); o.add(tube(P, .0028, '3f6b2e', PLASTIC, 5, 3), _bloom(.026, 'ffffff').mv(.004, .236, .004), _leaf((0, .085, 0), (.8, .45, .3), .055, .013), _leaf((0, .055, 0), (-.7, .5, -.4), .050, .012)); o.tip = (.004, .25, .004)
    if not Q.lo: o.add(*[_leaf((.004, .222, .004), (sin(a), .55, cos(a)), .022, .004) for a in (0, 2.1, 4.2)])


@item('bouquet', .55, 'flower gift', 'box', tint=[.86, .24, .36])
def bouquet(o):
    """mixed flowers in brown paper with a ribbon"""
    n = N(14, 7); a = np.arange(n) / n * 2 * pi; K = lambda P: mix('d9b98c', 'bd9560', noise(P * 26, 3)); f = lambda y, r, w: np.stack([r * np.cos(a) * (1 + w * np.sin(5 * a)), y + w * .10 * np.sin(4 * a + 1), r * np.sin(a) * (1 + w * np.sin(5 * a))], 1)
    o.add(loft([f(-.130, .034, .1), f(-.02, .021, 0), f(.03, .026, 0), f(.175, .100, .12), f(.200, .112, .25)], K, FABRIC, (True, False), 60), loft([f(.200, .110, .25), f(.10, .055, 0), f(.09, 0, 0)], 'efe6d6', FABRIC, (False, False), 60), lathe([(.0225, -.024), (.0260, -.020), (.0260, .010), (.0235, .014)], 'c8322a', FABRIC, N(12, 6), 6)); r = np.random.default_rng(5); C = ('f4f1e8', 'f2c230', 'e98a3c', 'b98ad0')
    for i in range(N(11, 6)):
        q = .086 * sqrt((i + .4) / N(11, 6)); b = i * 2.4; p = np.array([q * cos(b), .235 + .040 * (1 - (q / .086) ** 2) + .012 * r.random(), q * sin(b)]); g = _bloom(.027 if i % 2 == 0 else .021, 'ffffff', TINT, i) if i % 2 == 0 and not Q.lo else ico(.026 if i % 2 == 0 else .021, 0, C[i % 4] if i % 2 else 'ffffff', FABRIC if i % 2 else TINT, 25); o.add(g.rx(degrees(p[2] * 5)).rz(-degrees(p[0] * 5)).mv(p))
    for i in range(N(9, 4)): b = i * 2.4 + 1.1; o.add(_leaf((.05 * cos(b), .185, .05 * sin(b)), (.6 * cos(b), 1, .6 * sin(b)), .085 + .02 * (i % 3), .016, ('3f6b2e', '6d8f4a')[i % 2]))
    if not Q.lo: o.add(*[sweep([(0, -.01, .026), (.02 * s_, -.03, .038), (.028 * s_, -.075, .036)], .0065, .0006, 'c8322a', FABRIC, 4, 3, p=9, crease=30) for s_ in (1, -1)])
    o.tip = (0, .27, 0); o.ao = .7


@item('ring_box', .08, 'gift small', 'box', tint=[.20, .012, .035])
def ring_box(o):
    """open, on the finger tips: the opening looks away from the giver when the palm is up (+X)"""
    x0, c = .040, np.array([0, .012, .012]); B = lambda g: g.mv(x0, c[1], c[2]); o.add(B(rbox((.0240, .052, .052), .004, 'ffffff', TINT, c=(.012, 0, 0))), B(quad((.0243, 0, 0), (0, 0, -.0225), (0, .0225, 0), None, 'efe8dc', FABRIC)))
    lid = rbox((.0220, .052, .052), .004, 'ffffff', TINT, c=(.011, 0, .026)); inn = quad((-.0003, 0, .026), (0, 0, .0225), (0, .0225, 0), None, 'efe8dc', FABRIC); W = lambda g: g.ry(100).mv(x0 + .0245, c[1], c[2] - .026); o.add(W(lid.mv(0, 0, 0)), W(inn))
    a = np.arange(N(12, 6)) / N(12, 6) * 2 * pi; o.add(B(tube(np.stack([.0270 + .0085 * np.cos(a), .0085 * np.sin(a), 0 * a], 1), .0011, 'e8c050', METAL, 4, 3, closed=True)), B(ico(.0042, 0, 'f2f8ff', METAL, 10).mv(.0385, 0, 0))); o.tip = tuple(c + [x0 + .038, 0, 0])


@item('milk_carton', 1.0, 'food drink', 'box')
def milk_carton(o):
    """a litre of oat milk: square body with a band, gable with its flat ridge, screw cap"""
    w, h, y0 = .070, .165, -.075; y1 = y0 + h; q = w / 2; B = lambda y, t, e, col: rbox((w + e, t, w + e), .003, col, PLASTIC, c=(0, y, 0)); o.add(B(y0 + h / 2, h, 0, 'e9dfc8'), B(y0 + .070, .060, .0012, '4f8a78'), B(y0 + .106, .008, .0016, 'c98a3a'))
    o.add(prism([(-q, y1 - .001), (q, y1 - .001), (.0015, y1 + .040), (.0015, y1 + .056), (-.0015, y1 + .056), (-.0015, y1 + .040)], w - .001, 'e9dfc8', PLASTIC, ax='x'), lathe([(.0125, 0), (.0125, .013), (0, .013)], '4f8a78', PLASTIC, N(14, 7), N(14, 7)).rx(48).mv(0, y1 + .020, q * .52)); o.tip = (0, y1 + .05, 0)


@item('cake', 1.4, 'food birthday throw', 'cyl')
def cake(o):
    """birthday cake on its board; part `flames` = the burning candles"""
    n = N(22, 9); r, h = .125, .085; y0 = .008; o.add(lathe([(0, 0), (.155, 0), (.155, .006), (0, .006)], 'd8b060', METAL, n, n, 30)); C = lambda P: mix('f7e7dc', 'edd2c2', noise(P * 40, 2)); o.add(lathe([(r, y0 - .002), (r + .002, y0 + .02), (r, y0 + h - .010), (r - .008, y0 + h)], C, FOOD, n, n, 60), top := lathe([(r - .008, y0 + h), (0, y0 + h)], 'f7e7dc', FOOD, n, n), decal(top, A.uv('cake'), (0, y0 + h, 0), (.096, 0, 0), (0, 0, -.096), .0010, .3, poly=[(cos(a), sin(a)) for a in np.arange(N(16, 8)) / N(16, 8) * 2 * pi]))
    if not Q.lo: o.add(*[ball(.0125, .0105, .0125, ('f2a8b8', 'fdf6ee')[i % 2], FOOD, 7, 4, c=((r - .010) * cos(i * pi / 8), y0 + h + .003, (r - .010) * sin(i * pi / 8)), a0=-20) for i in range(16)], *[ball(.013, .010, .013, 'f2a8b8', FOOD, 6, 3, c=((r + .004) * cos(i * pi / 7), y0 + .004, (r + .004) * sin(i * pi / 7)), a0=0) for i in range(14)])
    F = []
    for i in range(N(7, 4)): b = i * 2 * pi / N(7, 4) + .3; p = np.array([.094 * cos(b), y0 + h, .094 * sin(b)]); o.add(tube([p, p + [0, .050, 0]], .0028, ('4a90c8', 'e8c040', 'd8506a')[i % 3], PLASTIC, 5, 3)); F.append(lathe([(0, .052), (.0036, .058), (.0026, .066), (0, .076)], lambda P: mix('ffb040', 'fff0b8', smooth(P[:, 1], .066 + y0 + h, .055 + y0 + h)), GLOW, 5, 3, 90).mv(p))
    o.part('flames', *F); _between(o, .31, .004); o.tip = (0, y0 + h, 0); o.meta['stand'] = [0, 0, 0, 1, .004]


@item('cake_slice', .14, 'food birthday small', 'box')
def cake_slice(o):
    """triangle of cake on a paper plate, on the finger tips"""
    T = lambda g: g.rz(-90).mv(.040, .015, .015); o.add(T(lathe([(0, 0), (.050, 0), (.082, .009), (.082, .011), (.050, .002), (0, .002)], 'f3f1ea', FABRIC, N(16, 8), 8, 40))); q = [(-.05, 0), (.045, -.030), (.045, .030)]; f = lambda y0, y1, c, m=FOOD: prism([(x, z) for x, z in q], y1 - y0, c, m, 0, 'z').rx(-90).mv(0, (y0 + y1) / 2, 0); o.add(T(f(.003, .022, 'c98a4a')), T(f(.022, .027, 'fdf4ea')), T(f(.027, .044, 'c98a4a')), T(f(.044, .052, 'f2a8b8')), T(ball(.009, .009, .009, 'c8201e', FOOD, 7, 5, 5, 3, c=(.03, .058, 0)))); o.tip = (.09, .015, .015)


@item('balloon_heart', .01, 'gift party', 'box', tint=[.85, .08, .14])
def balloon_heart(o):
    """foil balloon on a ribbon; the hand holds the ribbon"""
    n, k = N(18, 8), N(7, 3); t = np.arange(n) / n * 2 * pi; hx, hy = .0105 * 16 * np.sin(t) ** 3, .0105 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)); R = []
    for i in range(k + 1): a = -pi / 2 + pi * i / k; q = max(.02, cos(a) ** .6 if abs(cos(a)) > 1e-6 else .02); R.append(np.stack([hx * q, hy * q + .95, np.full(n, .065 * sin(a))], 1))
    g = loft(R, lambda P: mix('ffffff', 'c8c8c8', noise(P * 14, 2)), TINT, (True, True), 70); g = g if (g.fn * (g.ctr - g.ctr.mean(0))).sum() > 0 else g.inv(); o.add(g, tube(spl([(0, -.10, .01), (0, 0, 0), (.015, .25, .01), (-.012, .55, -.006), (0, .775, 0)], N(10, 5)), .0016, 'f0ede4', FABRIC, 3, 3, False)); o.tip = (0, .95, 0); o.box = ((0, .95, 0), (.17, .17, .07))


@item('wedding_dress', 2.6, 'cloth', 'box')
def wedding_dress(o):
    """on a wooden hanger; the raised fist holds the hook"""
    n = N(30, 12); a = np.arange(n) / n * 2 * pi; K = lambda P: mix('f7f4ec', 'dcd6c8', smooth(noise(P * [22, 5, 22], 4), .35, .95)); R = []
    for y, w, d, f in ((.0, .36, .20, .11), (.18, .33, .18, .10), (.45, .265, .140, .08), (.72, .195, .098, .05), (.90, .148, .070, .015), (1.00, .160, .078, 0), (1.10, .185, .084, 0), (1.175, .165, .060, 0)) if not Q.lo else ((0, .36, .2, .1), (.5, .25, .13, .06), (.9, .148, .07, 0), (1.10, .185, .084, 0), (1.175, .165, .060, 0)): q = 1 + f * np.sin(a * 9 + y * 3) + f * .5 * np.sin(a * 14 + 1); R.append(np.stack([w * np.sin(a) * q, y + .02 * np.sin(a * 5) * (y < .05), d * np.cos(a) * q - (.10 * (1 - y / .45) * (np.cos(a) < 0) * -np.cos(a) if y < .45 else 0)], 1))
    g = loft(R, K, FABRIC, (False, False), 70); o.add(g, loft([R[0], R[1] * [.96, 1, .96]][::-1], 'c9c2b2', FABRIC, (False, False), 70), loft([R[-1], R[-2] * [.93, 1, .90] + [0, -.02, 0]], 'e4dece', FABRIC, (False, False), 70))
    for s_ in (1, -1): o.add(sweep(spl([(.105 * s_, 1.165, .055), (.110 * s_, 1.265, .010), (.105 * s_, 1.165, -.052)], N(6, 3)), .0130, .0016, 'f4f0e6', FABRIC, 4, 3, p=9, crease=40), tube(spl([(0, 1.300, 0), (.07 * s_, 1.292, 0), (.150 * s_, 1.262, .004), (.200 * s_, 1.235, .010)], N(6, 3)), .0085, 'a8763e', WOOD, 6, 4))
    o.add(tube(spl([(0, 1.300, 0), (0, 1.345, 0), (.020, 1.375, 0), (0, 1.398, 0), (-.022, 1.378, 0)], N(9, 5)), .0022, 'c8ccd0', METAL, 4, 3), sweep(np.stack([.152 * np.sin(np.linspace(-1.5, 1.5, N(8, 4))), np.full(N(8, 4), .905), .074 * np.cos(np.linspace(-1.5, 1.5, N(8, 4)))], 1), .018, .003, 'd8c49a', FABRIC, 4, 3, up=(0, 1, 0), p=9, crease=40)); o.hold((0, 1.40, 0)); o.tip = (0, 0, 0); o.meta['stand'] = [0, 0, 0, 1, 1.40]; o.ao = .7


@item('towel', .35, 'cloth worn', 'box', tint=[.88, .86, .80], at='chest')
def towel(o):
    """folded over the right shoulder"""
    P = spl([(-.105, -.170, .200), (-.105, -.02, .190), (-.108, .120, .155), (-.112, .212, .060), (-.112, .222, -.030), (-.108, .150, -.120), (-.105, .0, -.146), (-.105, -.10, -.150)], N(13, 6)); o.add(sweep(P, lambda d: .062 + .006 * np.sin(d * 13), .0075, lambda P: mix('ffffff', 'd8d8d8', noise(P * [40, 40, 40], 3)), TINT, 8, 4, up=(1, 0, 0), p=6, crease=50)); o.tip = (-.1, .2, 0)
    if not Q.lo: o.add(*[sweep(P[i:i + 2], .0635, .0083, '8a8a8a', TINT, 4, 4, up=(1, 0, 0), p=9, crease=30, caps=False) for i in (1,)])


# ---------------------------------------------------------------- piano
def _piano(o, T=lambda g: g):
    W, H, D = 1.46, 1.22, .34; K = lambda P: mix('4a2415', '6e3a22', noise(P * [2.4, 26, 14], 3)); f = lambda P, s_, c, m=WOOD, r=.008: T(rbox(s_, r, c, m, c=P)); g = [f((0, H / 2 + .06, -.12), (W, H - .12, D), K), f((0, H + .012, -.11), (W + .05, .030, D + .05), K, WOOD, .006), f((0, .06, -.12), (W + .03, .12, D + .03), K, WOOD, .006), f((0, .66, .16), (W, .075, .27), K), f((0, .720, .19), (W - .10, .022, .150), 'f0ece0', PLASTIC, 0)]
    g += [T(quad((0, .7315, .195), ((W - .11) / 2, 0, 0), (0, 0, -.072), A.uv('piano'))), *[f(((W / 2 - .025) * s_, .73, .165), (.05, .075, .26), K) for s_ in (1, -1)], *[f(((W / 2 - .045) * s_, .33, .23), (.055, .60, .065), K) for s_ in (1, -1)]]
    if not Q.lo: g += [f((0, .955, .056), (W - .34, .30, .010), 'c9a06a', WOOD, 0), f((0, .80, .075), (W - .30, .020, .05), K), f((0, .36, .053), (W - .20, .36, .008), '5a2e1b', WOOD, 0), *[f((x, .10, .10), (.028, .010, .11), 'd0a848', METAL, .003) for x in (-.07, .07)], *[T(lathe([(.030, -.012), (.030, .012), (0, .012)], '1c1d20', RUBBER, 8).rz(90).mv(x, .030, z)) for x in (-.62, .62) for z in (-.20, .18)], *[f((x, 1.0, .072), (.030, .05, .04), 'd0a848', METAL, .004) for x in (-.45, .45)]]
    return g


@item('piano', 210, 'music furniture heavy', 'box')
def piano(o): o.add(*_piano(o)); o.hold((0, 0, 0)); o.tip = (0, 1.25, 0)


@item('piano_sling', 4, 'cloth', 'box')
def piano_sling(o):
    """belts round the piano up to a hook; same origin as `piano`. tip = where the rope goes on"""
    top = np.array([0, 2.15, -.08])
    for x in (-.46, .46):
        s_ = np.sign(x); P = [top, (x, 1.262, .045), (x, .70, .325), (x, .60, .325), (x, -.012, .10), (x, -.012, -.30), (x, 1.262, -.30), top]; o.add(tube(P, 1., 'e0862a', FABRIC, sect=np.array([(-.030, -.004), (.030, -.004), (.030, .004), (-.030, .004)]), up=(1, 0, 0), caps=False, crease=30, tol=1e-5))
    a = np.arange(N(12, 6)) / N(12, 6) * 2 * pi; o.add(tube(np.stack([.045 * np.cos(a), 2.19 + .055 * np.sin(a), 0 * a - .08], 1), .012, 'b8bcc0', METAL, 6, 3, closed=True)); o.hold((0, 0, 0)); o.tip = (0, 2.245, -.08)


@item('rope_piece', 1, 'rope', 'box')
def rope_piece(o):
    """one metre of rope upwards from the origin; the game puts as many in a line as it needs"""
    o.add(tube(np.array([(0, 0, 0), (0, .5, 0), (0, 1.004, 0)], float), .0125, 'c2a574', FABRIC, 6, 3))


@item('hoist_beam', 40, 'metal', 'box')
def hoist_beam(o):
    """beam over the edge of a roof with a wheel; origin = the wheel, the house stands behind (-Z)"""
    o.add(rbox((.09, .15, 3.5), .008 if not Q.lo else 0, '7a5a34', WOOD).mv(0, .20, -1.45), rbox((.62, .10, .10), 0, '7a5a34', WOOD).mv(0, .20, -2.6), rbox((.30, .22, .34), 0, 'a9a59c', STONE if 'STONE' in globals() else WOOD).mv(0, .36, -2.95))
    a = np.arange(N(14, 7)) / N(14, 7) * 2 * pi; o.add(tube(np.stack([0 * a, .02 + .075 * np.sin(a), .075 * np.cos(a)], 1), .016, '8d9298', METAL, 6, 3, closed=True), rbox((.05, .10, .03), 0, '8d9298', METAL).mv(0, .10, 0)); o.hold((0, 0, 0))


@item('piano_wreck', 200, 'music furniture heavy broken', 'box')
def piano_wreck(o):
    """after the fall: panels, lid, strings and scattered keys"""
    K = lambda P: mix('4a2415', '7a4428', noise(P * [2.4, 20, 14], 3)); r = np.random.default_rng(7); B = lambda s_, p, a, c=K, m=WOOD: o.add(rbox(s_, .006 if not Q.lo else 0, c, m).rx(a[0]).ry(a[1]).rz(a[2]).mv(*p))
    B((1.46, 1.05, .05), (0, .16, -.18), (-78, 6, 0)); B((1.40, .26, .30), (.05, .20, .24), (12, -5, 7)); B((.60, .03, .38), (-.55, .33, .02), (18, 40, -22)); B((.90, .34, .02), (.42, .42, -.02), (-50, -18, 10), 'c9a06a'); B((.05, .62, .30), (.80, .16, .15), (0, 25, 72)); B((.05, .60, .30), (-.84, .10, -.12), (0, -14, -84)); B((.055, .55, .06), (-.30, .05, .55), (90, 30, 0)); B((1.0, .10, .10), (.1, .38, -.30), (0, 12, -9), '8a6a2a', METAL)
    for i in range(N(16, 5)): a = r.uniform(0, 6.28); q = r.uniform(.45, 1.0); B((.022, .014, .13), (q * cos(a), .009, q * sin(a) * .8), (0, degrees(r.uniform(0, 6.28)), 0), 'f0ece0' if i % 3 else '17181b', PLASTIC)
    for i in range(N(9, 0)): a = r.uniform(-.9, .9); x = r.uniform(-.5, .5); o.add(tube(spl([(x, .22, -.2), (x + .15 * a, .5 + .2 * r.random(), -.05), (x + .4 * a, .42 + .3 * r.random(), .25 * r.random())], 5), .0016, 'c8ccd0', METAL, 3, 3, False))
    o.hold((0, 0, 0)); o.tip = (0, .4, 0)


@item('folding_chair', 3.2, 'chair furniture weapon throw', 'box', tint=[.90, .89, .85])
def folding_chair(o):
    """white folding chair; held by the top of its back"""
    for s_ in (1, -1): o.add(tube([(.205 * s_, .008, .225), (.205 * s_, .800, -.215)], .0110, 'c3c7ca', METAL, 6, 4), tube([(.188 * s_, .008, -.235), (.188 * s_, .440, .150)], .0110, 'c3c7ca', METAL, 6, 4), *([lathe([(.0125, 0), (.0125, .02), (0, .02)], BLK, RUBBER, 7).mv(.205 * s_, 0, .225), lathe([(.0125, 0), (.0125, .02), (0, .02)], BLK, RUBBER, 7).mv(.188 * s_, 0, -.235)] if not Q.lo else []))
    o.add(rbox((.400, .020, .385), .006, 'ffffff', TINT, c=(0, .452, .008))); b = rbox((.400, .200, .016), .005, 'ffffff', TINT); o.add(b.rx(-29).mv(0, .700, -.158)); o.add(*[tube([(-.200, y, z), (.200, y, z)], .0070, 'c3c7ca', METAL, 5, 3) for y, z in (((.16, .141), (.16, -.099)) if not Q.lo else ((.16, .141),))])
    o.hold((0, .795, -.212), (1, 0, 0), (0, -1, 0)); o.tip = (0, .02, .2)


# ---------------------------------------------------------------- game and coffee cart
@item('backgammon', 1.6, 'game wood', 'box')
def backgammon(o):
    """open board in the middle of a game, stands on a table"""
    w, d = .23, .46
    for s_ in (1, -1):
        c = .118 * s_; o.add(rbox((w, .012, d), 0, '6a3d20', WOOD, c=(c, .006, 0)), quad((c, .0125, 0), (w / 2 - .008, 0, 0), (0, 0, -(d / 2 - .008)), A.uv('backgammon'))); o.add(*[rbox((.010, .034, d), 0, '5a3018', WOOD, c=(c + e * (w / 2 - .003), .017, 0)) for e in (1, -1)], *[rbox((w, .034, .010), 0, '5a3018', WOOD, c=(c, .017, e * (d / 2 - .003))) for e in (1, -1)])
    if not Q.lo:
        q = [(.030, 1, 3, 0), (.182, 1, 4, 1), (.066, -1, 2, 1), (.150, -1, 3, 0), (-.050, 1, 4, 0), (-.200, 1, 2, 1), (-.090, -1, 3, 1), (-.165, -1, 1, 0)]; o.add(*[lathe([(.0145, 0), (.0145, .0085), (0, .0085)], ('ece4d0', '241c18')[k], WOOD, 8, 5, 30).mv(x, .0128, e * (.196 - .030 * j)) for x, e, m, k in q for j in range(m)], *[rbox((.012,) * 3, .002, 'f4f1e6', PLASTIC).ry(a).mv(x, .019, z) for x, z, a in ((.11, .01, 20), (.135, -.012, 50))])
    _between(o, .48, .017); o.tip = (0, .03, 0)


@item('milk_jug', .45, 'kitchen metal small', 'cyl', stand=True)
def milk_jug(o):
    n = N(14, 7); T = lambda g: g.mv(0, -.062, .058); o.add(T(lathe([(0, 0), (.0400, 0, .003), (.0420, .030), (.0330, .085), (.0360, .108), (.0350, .108), (.0320, .085), (.0400, .030), (0, .006)] if not Q.lo else [(0, 0), (.041, .01), (.033, .085), (.036, .108), (.032, .085), (0, .02)], 'd2d5d8', METAL, n, n, 50)), T(lathe([(.0385, .050), (0, .050)], 'f6f1e6', FOOD, n, n)), T(prism([(.030, .080), (.050, .108), (.030, .108)], .022, 'd2d5d8', METAL, 0, 'x')), sweep([(0, .032, .026), (0, .034, .006), (0, .015, -.002), (0, -.022, 0), (0, -.036, .020)], .0065, .0022, 'd2d5d8', METAL, 6, 4, p=4)); o.tip = (0, .045, .108)


@item('cup_stack', .10, 'cup paper', 'cyl')
def cup_stack(o):
    """a tower of paper cups"""
    n = N(12, 6); g = lathe([(.0400, 0), (.0405, .004), (.0300, .092), (0, .092)], lambda P: mix('b8322a', 'd8584a', noise(P * 30, 3) * .4), FABRIC, n, n, 40); o.add(g); k = 11
    o.add(lathe(sum([[(.0400, -.0125 * i), (.0385, -.0125 * i - .010)] for i in range(N(k, 1))], []) + [(.0400, -.0125 * k), (.0360, -.0125 * k)], 'f4f1ea', FABRIC, n, n, 30).inv()); o.g = [g.mv(0, .0125 * k, 0) for g in o.g]; o.hold((0, 0, 0)); o.tip = (0, .23, 0)


@item('espresso_machine', 38, 'kitchen metal heavy', 'box')
def espresso_machine(o):
    """two groups, for the coffee cart; the barista stands at +Z"""
    S_ = lambda P: mix('d2d5d8', 'a8acb0', noise(P * [6, 30, 6], 3)); o.add(rbox((.62, .10, .46), .012, S_, METAL, c=(0, .09, 0)), rbox((.62, .20, .24), .012, 'b8322a', PLASTIC, c=(0, .24, -.10)), rbox((.62, .16, .44), .018, S_, METAL, c=(0, .42, 0)), rbox((.52, .008, .20), 0, '2a2c31', DARK, c=(0, .143, .12)), *[rbox((.04, .05, .04), .006, BLK, RUBBER, c=(x, .02, z)) for x in (-.26, .26) for z in (-.17, .17)])
    for x in (-.14, .14): o.add(lathe([(.034, .285), (.038, .300), (.038, .345)], S_, METAL, N(14, 7), 7).mv(x, 0, .12), lathe([(.030, .262), (.037, .268), (.037, .288)], '2a2c31', DARK, N(14, 7), 7).mv(x, 0, .12), tube([(x, .276, .150), (x, .270, .300)], [.0095, .0135], BLK, PLASTIC, 7, 4))
    o.add(*[tube(spl([(.27 * s_, .345, .16), (.29 * s_, .30, .19), (.285 * s_, .17, .20)], N(6, 3)), .0050, 'd8dbde', METAL, 5, 3) for s_ in (1, -1)])
    if not Q.lo:
        o.add(*[quad((x, .42, .2215), (.028, 0, 0), (0, .028, 0), A.uv('gauge')) for x in (-.05, .05)], *[lathe([(.018, 0), (.016, .025), (0, .026)], BLK, PLASTIC, 9).rx(90).mv(x, .43, .22) for x in (-.25, .25)], *[rbox((.014, .014, .006), .002, c, GLOW if c == '40e070' else PLASTIC, c=(x, .455, .222)) for x, c in ((-.15, '40e070'), (-.12, 'd8d8d4'), (.12, 'd8d8d4'), (.15, 'd8d8d4'))], tube([(-.29, .52, .19), (-.29, .54, .19), (.29, .54, .19), (.29, .52, .19)], .005, 'd8dbde', METAL, 5, 3))
        o.add(*[lathe([(.031, 0), (.024, .052), (0, .052)], ('f4f1ea', 'e8dcc8')[i % 2], FOOD, 9).mv(-.24 + .075 * i, .500, -.06 + .08 * (i % 2)) for i in range(7)])
    o.hold((0, 0, 0)); o.tip = (0, .15, .15)


@item('coffee_grinder', 9, 'kitchen metal heavy', 'box')
def coffee_grinder(o): n = N(14, 7); o.add(rbox((.17, .05, .30), .010, '2a2c31', PLASTIC, c=(0, .03, .02)), rbox((.15, .28, .16), .015, 'b8322a', PLASTIC, c=(0, .19, -.03)), lathe([(.055, .33), (.090, .40), (.095, .50)], 'dfe8e4', GLASS, n, n).mv(0, 0, -.03), lathe([(0, .335), (.052, .335), (.084, .405), (.086, .445), (0, .455)], lambda P: mix('3a2014', '5e3620', noise(P * 120, 3)), FOOD, n, n, 40).mv(0, 0, -.03), lathe([(.098, .50), (.098, .512), (0, .518)], BLK, PLASTIC, n, n).mv(0, 0, -.03), tube([(0, .23, .05), (0, .20, .11)], [.022, .016], BLK, PLASTIC, 7, 4), tube([(.0, .145, .10), (0, .135, .23)], [.009, .013], BLK, PLASTIC, 6, 3)); o.hold((0, 0, 0)); o.tip = (0, .2, .11)


@item('cookie_jar', 1.4, 'food glass breakable', 'cyl')
def cookie_jar(o):
    n = N(14, 7); o.add(lathe([(0, .002), (.075, 0), (.082, .010), (.082, .150), (.060, .175), (.060, .185)], 'e2eceb', GLASS, n, n, 45), lathe([(.066, .183), (.066, .197), (.020, .205), (.022, .222), (0, .226)], 'c8a060', WOOD, n, n, 40)); r = np.random.default_rng(3)
    for i in range(18 if not Q.lo else 3): a = (i % 3) * 2 * pi / 3 + .12 * (i // 3); h = 1 if not Q.lo else 6; o.add(lathe([(.0310, -.0045 * h), (.0310, .0040 * h), (0, .0060 * h)], lambda P, i=i: mix('c98a4a', '5a3218', smooth(noise(P * 160, i), .6, .7)), FOOD, 8, 6, 40).rx(5 * sin(i * 3)).rz(6 * cos(i * 2)).mv(.040 * cos(a) + .003 * sin(i * 5), .013 + .0225 * (i // 3) if not Q.lo else .072, .040 * sin(a) + .003 * cos(i * 7)))
    o.hold((0, 0, 0)); o.tip = (0, .2, 0)


@item('plant_pot', 9, 'plant heavy', 'cyl', tint=[.88, .86, .80])
def plant_pot(o):
    """rubber plant in a big pot, 1.1 m"""
    n = N(16, 8); o.add(lathe([(0, 0), (.120, 0, .006), (.165, .260), (.165, .285, .004), (.150, .285), (.146, .250)] if not Q.lo else [(0, 0), (.12, 0), (.165, .285), (.146, .25)], lambda P: mix('ffffff', 'cfcfcf', noise(P * 12, 3)), TINT, n, n, 35), lathe([(.148, .255), (0, .262)], '3a281c', MATTE, n, n)); r = np.random.default_rng(6)
    for j, (x, z, h) in enumerate(((0, 0, 1.08), (.05, .03, .86), (-.04, .05, .72)) if not Q.lo else ((0, 0, 1.0), (.03, .03, .75))):
        P = np.array([(x * .4, .25, z * .4), (x, h * .6, z), (x * 2.2, h, z * 2.2)]); o.add(tube(P, [.012, .009, .005], '6a4a30', WOOD, 5, 3)); m = N(7, 4) - (j if not Q.lo else 0)
        for i in range(m): t = .30 + .70 * i / (m - 1); p = np.array([np.interp(t, (0, .5, 1), P[:, q]) for q in range(3)]); a = i * 2.4 + j; o.add(_leaf(p, (sin(a), .55 + .5 * (t > .95), cos(a)), .25 * (1.05 - .3 * t), .074 * (1.05 - .3 * t), mix('2c4f2a', '5a7f3a', r.random())))
    o.hold((0, 0, 0)); o.tip = (0, 1, 0)


@item('candle', .20, 'light small glass', 'cyl', stand=True)
def candle(o):
    """small candle in a glass; part `flame`"""
    n = N(12, 6); y0 = -.035; o.add(lathe([(0, .002), (.0280, 0), (.0310, .070), (.0300, .070), (.0270, .004)], 'e8efee', GLASS, n, n, 40).mv(0, y0, 0), lathe([(.0265, .005), (.0285, .044), (0, .042)], 'f4e6c4', FOOD, n, n, 40).mv(0, y0, 0), tube([(0, .042 + y0, 0), (0, .050 + y0, 0)], .0009, '1a1412', MATTE, 3, 3)); o.part('flame', lathe([(0, .049), (.0042, .056), (.0030, .066), (0, .078)], lambda P: mix('ff9a2e', 'fff0b8', smooth(P[:, 1], .066 + y0, .052 + y0)), GLOW, 6, 3, 90).mv(0, y0, 0)); o.tip = (0, .06 + y0, 0)


# ---------------------------------------------------------------- broken pieces
def _chunk(o, w, h, t, seed, k=9):
    """piece of a plastered block wall: painted plaster on both faces (tint), rough grey inside, thickness along X"""
    r = np.random.default_rng(seed); k = k if not Q.lo else 6; a = np.sort((np.arange(k) + r.uniform(-.28, .28, k)) / k * 2 * pi); q = r.uniform(.72, 1.05, k); Y, Z = h / 2 * np.sin(a) * q, w / 2 * np.cos(a) * q; R = lambda x, e, c: np.stack([np.full(k, x) + (0 if not c else r.uniform(-c, c, k)), Y * (1 + e * r.uniform(-1, .4, k)), Z * (1 + e * r.uniform(-1, .4, k))], 1); x = t / 2; p = .012 if t > .05 else .006
    A, B = R(-x, .10, 0), R(x, .10, 0); g = loft([A, A * [1, 1, 1] + [p, 0, 0], R(-x * .45, .24, .1 * t), R(x * .35, .24, .1 * t), B - [p, 0, 0], B] if not Q.lo else [A, B], lambda P: mix('86827a', 'b4afa4', noise(P * 60, seed)), MATTE, (True, True), 20); g = g if (g.fn * (g.ctr - g.ctr.mean(0))).sum() > 0 else g.inv()
    f = np.abs(g.ctr[:, 0]) > x - p; u = (np.abs(g.fn[:, 0]) > .98) & f; C = g.C.copy(); C[f] = rgb('cfc8b8'); C[u] = 1.; o.add(g.new(C=C).sel(~u), join(g.sel(u)).new(C=np.ones((int(u.sum()), 3, 3)) * (.86 + .14 * noise(g.sel(u).P[g.sel(u).T].reshape(-1, 3) * 30, 3)).reshape(-1, 3, 1), M=np.full(int(u.sum()), TINT))); o.tip = (0, 0, 0)
@item('wall_chunk_1', 9, 'stone wall broken throw heavy', 'box', tint=[.80, .76, .66])
def wall_chunk_1(o): _chunk(o, .46, .40, .10, 3)
@item('wall_chunk_2', 3, 'stone wall broken throw', 'box', tint=[.80, .76, .66])
def wall_chunk_2(o): _chunk(o, .25, .20, .08, 8, 8)
@item('wall_chunk_3', .5, 'stone wall broken throw small', 'box', tint=[.80, .76, .66])
def wall_chunk_3(o): _chunk(o, .11, .09, .04, 14, 7)


def _shard(o, pts, t=.006):
    p = [(x, y) for x, y in pts]; o.add(prism(p, t, 'cfe4e0', GLASS, 0, 'z')); o.add(*[quad(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), ((b[0] - a[0]) / 2, (b[1] - a[1]) / 2, 0), (0, 0, t / 2), None, '9fc8c0', FOOD, off=.0006) for a, b in zip(p, p[1:] + p[:1])]); c = np.mean(p, 0); o.g = [g.mv(-c[0], -c[1], 0) for g in o.g]; o.tip = (0, 0, 0)
@item('glass_shard_1', .6, 'glass broken', 'box')
def glass_shard_1(o): _shard(o, [(0, 0), (.22, -.03), (.30, .12), (.16, .34), (.05, .21)])
@item('glass_shard_2', .25, 'glass broken', 'box')
def glass_shard_2(o): _shard(o, [(0, 0), (.14, .02), (.07, .23)])
@item('glass_shard_3', .1, 'glass broken small', 'box')
def glass_shard_3(o): _shard(o, [(0, 0), (.07, -.01), (.09, .05), (.02, .08)])


@item('glass_crumbs', .8, 'glass broken floor', 'box')
def glass_crumbs(o):
    """patch of crumbled safety glass, 80 cm wide, lies on the ground"""
    r = np.random.default_rng(2); P, T = [], []; C = []
    for i in range(N(70, 16)):
        q = .40 * sqrt(r.random()); a = r.uniform(0, 6.28); s_ = r.uniform(.006, .013) * (1 if not Q.lo else 2.0); c = np.array([q * cos(a), 0, q * sin(a) * .8]); b = r.uniform(0, 6.28); k = len(P); P += [c + [s_ * cos(b), 0, s_ * sin(b)], c + [s_ * cos(b + 2.1), 0, s_ * sin(b + 2.1)], c + [s_ * cos(b + 4.2), 0, s_ * sin(b + 4.2)], c + [0, s_ * 1.1, 0]]; T += [[k, k + 3, k + 1], [k + 1, k + 3, k + 2], [k + 2, k + 3, k]]
    g = G(np.array(P), T, lambda V: mix('a8cfc8', 'eef8f6', noise(V * 90, 3)), FOOD, 5); g = g if g.fn[:, 1].mean() > 0 else g.inv(); o.add(g); o.hold((0, 0, 0)); o.tip = (0, 0, 0)
