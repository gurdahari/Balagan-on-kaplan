"""Everyday things: in the hand, carried or lying about."""
from bake import *
import labels as A
from street import HANG, _between, dirty

BLK, DK, AL, GRY = '17181b', '2a2c31', 'c3c7ca', '85898e'
N = lambda a, b: a if not Q.lo else b


def slab(w, h, t, r, col, m, c=(0, 0, 0), b=0., ax='x'):
    """flat plate with round corners standing in the plane across `ax` (x: width along z, height along y)"""
    p = [(-w / 2, -h / 2, r), (w / 2, -h / 2, r), (w / 2, h / 2, r), (-w / 2, h / 2, r)] if not Q.lo else [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; return prism([(q[1], q[0], *q[2:]) for q in p] if ax == 'x' else p, t, col, m, b if not Q.lo else 0, ax, c=c)


# ---------------------------------------------------------------- screens
@item('phone', .19, 'phone electronic small', 'box', tint=[.13, .16, .22])
def phone(o):
    """in the palm, screen to +X, long side along the thumb"""
    c = (.0445, .026, .010); o.add(rbox((.0088, .150, .073), .004, 'ffffff', TINT, c=c)); s = quad((c[0] + .0045, c[1], c[2]), (0, 0, -.0335), (0, .0715, 0), A.uv('phone'), m=SCREEN); o.add(s)
    if not Q.lo: o.add(rbox((.0028, .030, .030), .0012, '16171a', PLASTIC, c=(c[0] - .0052, c[1] + .054, c[2] + .016)), *[lathe([(.0052, 0), (.0052, .0008), (0, .0008)], '0a0c12', FOOD, 8).rz(90).mv(c[0] - .0066, c[1] + .054 + a, c[2] + .016 + b) for a, b in ((.007, .007), (-.007, .007), (.007, -.007))], quad((c[0] - .0068, c[1] + .047, c[2] + .009), (0, 0, .0025), (0, .0025, 0), None, 'fff6d8', PLASTIC))
    o.tip = (c[0], c[1] + .075, c[2])


def _phone_as(name, clip): as_in(name, 'phone', clip, pre=((0, 1, 0), 90, (.0445, .026, .010)), tags=['phone', 'electronic', 'small'])
for _n, _c in (('phone_film', 'film'), ('phone_selfie', 'selfie'), ('phone_light', 'phone_light')): _phone_as(_n, _c)


@item('tablet', .48, 'electronic small', 'box')
def tablet(o):
    c = (.0440, .060, .050); o.add(rbox((.0075, .245, .172), .0035, '2b2d32', PLASTIC, c=c), quad((c[0] + .0039, c[1], c[2]), (0, 0, -.077), (0, .113, 0), A.uv('menu'), m=SCREEN)); o.tip = c


@item('laptop', 1.4, 'electronic', 'box')
def laptop(o):
    """open on the table, screen towards -Z of the one who sits behind (+Z = towards the user)"""
    o.add(slab(.325, .225, .0130, .010, AL, METAL, c=(0, 0, 0), b=.0025, ax='z').rx(-90).mv(0, .0075, 0), quad((0, .01415, -.022), (.140, 0, 0), (0, 0, -.052), A.uv('keyboard')), quad((0, .01415, .070), (.046, 0, 0), (0, 0, -.030), None, 'aeb2b6', PLASTIC))
    T = lambda g: g.rx(-18).mv(0, .012, -.111); o.add(T(slab(.325, .222, .0060, .010, AL, METAL, c=(0, .111, 0), b=.0015, ax='z')), T(quad((0, .113, .0031), (.153, 0, 0), (0, .098, 0), A.uv('laptop'), m=SCREEN)), T(quad((0, .115, -.0032), (-.022, 0, 0), (0, .022, 0), None, '6a7076', PLASTIC)) if not Q.lo else None)
    _between(o, .325, .008); o.tip = (0, .1, -.1)


@item('remote_control', .11, 'electronic small', 'box')
def remote_control(o): o.add(rbox((.0170, .175, .042), .0055, '1c1d20', PLASTIC, c=(.0130, .035, .012)), quad((.0217, .035, .012), (0, 0, -.0185), (0, .080, 0), A.uv('remote'))); o.tip = (.013, .123, .012)


@item('card_terminal', .32, 'electronic small', 'box')
def card_terminal(o):
    """payment terminal of the waiters, screen up"""
    c = (.0560, .022, .010); o.add(rbox((.0260, .150, .078), .007, '33363d', PLASTIC, c=c), rbox((.0140, .052, .080), .006, '26282d', PLASTIC, c=(c[0] - .004, c[1] + .055, c[2])) if not Q.lo else None, quad((c[0] + .0134, c[1], c[2]), (0, 0, -.034), (0, .069, 0), A.uv('terminal'), m=SCREEN)); o.tip = (c[0], c[1] + .075, c[2])


# ---------------------------------------------------------------- paper
def _leaves(o, w, h, bend, pics, back, mb=LABEL, n=5, lift=.010):
    """two halves of an open book or paper, inside towards -Z, spine in the middle"""
    for s_, pic in ((1, pics[0]), (-1, pics[1])):
        f = lambda u, v, s_=s_: np.stack([-s_ * w * (u if s_ > 0 else 1 - u) , (v - .5) * h, lift - bend * (u if s_ > 0 else 1 - u) * 1.0 + lift * 1.6 * np.sin(np.pi * (u if s_ > 0 else 1 - u))], -1)
        g = sheet(f, N(n, 2), 1, (1, 1, 1), LABEL, (2, 1), two=False, uv=A.uv(pic)); o.add(g if (g.fn[:, 2].mean() < 0) else g.inv())
    return o


@item('book', .38, 'paper small', 'box')
def book(o):
    """open in both hands, pages towards the reader (-Z)"""
    _leaves(o, .125, .190, .030, ('page', 'page'), None)
    for s_ in (1, -1):
        o.add(sheet(lambda u, v, s_=s_: np.stack([s_ * .131 * u, (v - .5) * .200, .0190 - .030 * u], -1), 1, 1, '7a2f22', LEATHER, (1, 1), two=True), sheet(lambda u, v, s_=s_: np.stack([s_ * .125 * u, -.095 + 0 * u, .0100 - .030 * u + .016 * np.sin(np.pi * u) + v * (.0085 - .016 * np.sin(np.pi * u))], -1), N(4, 2), 1, 'e6dfcc', FABRIC, (1, 1), two=True) if not Q.lo else None)
    o.fit('read_book'); o.grip2 = None; o.tip = (0, 0, 0)


@item('newspaper', .16, 'paper small', 'box')
def newspaper(o):
    """held open: news inside for the reader, front page and back page to the street (+Z)"""
    _leaves(o, .280, .385, .050, ('paper_in', 'paper_in'), None, n=4, lift=.006)
    for s_, pic in ((-1, 'paper'), (1, 'paper_in')):
        f = lambda u, v, s_=s_: np.stack([(-.280 + .280 * u) if s_ < 0 else .280 * u, (v - .5) * .385, .0072 - .050 * (1 - u if s_ < 0 else u) + .0096 * np.sin(np.pi * u)], -1); g = sheet(f, N(4, 2), 1, (1, 1, 1), LABEL, (2, 1), two=False, uv=A.uv(pic)); o.add(g if g.fn[:, 2].mean() > 0 else g.inv())
    o.fit('read_book'); o.tip = (0, 0, 0)


@item('letter', .02, 'paper small', 'box')
def letter(o):
    """sheet with a few handwritten lines, folded once"""
    f = lambda u, v: np.stack([.0400 + .012 * np.abs(v - .5) * 2, -.055 + v * .205, .080 - u * .145], -1); g = sheet(f, 1, N(4, 2), (1, 1, 1), LABEL, (1, 1), two=False, uv=A.uv('letter_in')); g = g if g.fn[:, 0].mean() > 0 else g.inv(); b = sheet(lambda u, v: f(u, v) - [.0006, 0, 0], 1, N(4, 2), 'f4f0e4', FABRIC, (1, 1), two=False); o.add(g, b if b.fn[:, 0].mean() < 0 else b.inv()); o.tip = (.045, .1, .02)


@item('envelope', .02, 'paper small', 'box')
def envelope(o): o.add(rbox((.0022, .115, .172), 0, 'efe6d2', FABRIC, c=(.0410, .020, .030)), quad((.0422, .020, .030), (0, 0, -.085), (0, .0565, 0), A.uv('envelope')), *[tube([(.0396, .076, .030 + .085 * s_), (.0396, .020, .030)], .0005, 'b8ab8c', FABRIC, 3, 3, False) for s_ in ((1, -1) if not Q.lo else ())]); o.tip = (.041, .08, .03)


@item('menu_card', .30, 'paper restaurant', 'box')
def menu_card(o):
    """folder with the menu, open towards the reader (-Z)"""
    for s_ in (1, -1):
        T = lambda g: g.ry(-16 * s_); o.add(T(rbox((.158, .222, .003), 0, '4a2a1c', LEATHER, c=(.080 * s_, 0, .002))), T(quad((.080 * s_, 0, -.0001), (-.072, 0, 0), (0, .101, 0), A.uv('menu'))))
    o.fit('read_book'); o.tip = (0, 0, 0)


@item('bill_folder', .10, 'paper restaurant small', 'box')
def bill_folder(o):
    """leather folder with the bill sticking out"""
    c = (.0460, .035, .020); o.add(rbox((.0100, .205, .112), .0025, '4a2418', LEATHER, c=c), quad((c[0] + .0052, c[1], c[2]), (0, 0, -.036), (0, .054, 0), A.uv('billbook')), quad((c[0], .150, .022), (0, 0, -.026), (0, .034, 0), A.uv('receipt', v0=.55)), quad((c[0] - .0004, .150, .022), (0, 0, .026), (0, .034, 0), None, 'f2f1ec', FABRIC)); o.tip = (c[0], .14, .02)


@item('bill_glass', .18, 'paper restaurant glass small', 'cyl', stand=True)
def bill_glass(o):
    """the bill rolled up in a small glass, the way it comes to the table"""
    n = N(12, 6); o.add(lathe([(0, .0045), (.0180, .0040), (.0235, .0600), (.0250, .0600), (.0200, 0), (0, 0)][::-1], 'dfecee', GLASS, n, n, 40).mv(0, -.030, 0)); q = lathe([(.0120, .006), (.0150, .118)], (1, 1, 1), LABEL, n, n, uv=A.uv('receipt')).mv(.002, -.030, 0).rz(-7); o.add(q, lathe([(.0118, .006), (.0148, .118)], 'e8e6e0', FABRIC, n, n).inv().mv(.002, -.030, 0).rz(-7)); o.tip = (0, .09, 0)


@item('cash', .02, 'money paper small', 'box')
def cash(o):
    """three notes fanned out"""
    for i, k in enumerate(('note50', 'note100', 'note50')): T = lambda g: g.rx(-14 + 15 * i, (0, -.02, .01)).mv(.0400 + .0011 * i, 0, -.008); a = quad((0, .040, .022), (0, 0, -.034), (0, .069, 0), None, 'ffffff', FABRIC); o.add(T(quad((0, .040, .022), (0, .069, 0), (0, 0, .034), A.uv(k))), T(quad((-.0006, .040, .022), (0, -.069, 0), (0, 0, .034), A.uv(k))))
    o.tip = (.041, .1, .02)


@item('coins', .03, 'money metal small', 'box')
def coins(o): o.add(*[lathe([(0, 0), (r, 0), (r, .0020), (0, .0020)], c, METAL, N(12, 6), 6).rz(-90 + 9 * i).mv(.0390 + .0022 * i, y, z - .014) for i, (r, c, y, z) in enumerate(((.0130, 'c8ccd0', -.004, .028), (.0105, 'c9a24a', .014, .040), (.0120, 'c8ccd0', .006, .012), (.0090, 'b9793f', -.014, .044)))]); o.tip = (.02, 0, .03)


@item('wallet', .12, 'money leather small', 'box', tint=[.30, .17, .09])
def wallet(o):
    c = (.0510, .012, .014); o.add(rbox((.0200, .092, .112), .006, lambda P: mix('ffffff', 'c4c4c4', noise(P * 90, 3)), TINT, c=c), rbox((.0050, .086, .106), 0, '1a1411', MATTE, c=(c[0], c[1] + .0045, c[2])))
    if not Q.lo: o.add(quad((c[0] - .0014, .060, .012), (0, 0, .030), (0, .0060, 0), A.uv('note50', v0=.7)), quad((c[0] + .0014, .060, .012), (0, 0, -.030), (0, .0060, 0), A.uv('note50', v0=.7)), tube([(c[0] + .0101, -.028, -.036), (c[0] + .0101, .052, -.036), (c[0] + .0101, .052, .064), (c[0] + .0101, -.028, .064)], .0005, '6a4a30', FABRIC, 3, 3, False))
    o.tip = c


@item('keys', .06, 'metal small', 'box')
def keys(o):
    """bunch on a ring with a coloured tag; one key between the fingers"""
    R = lambda c, r, ax, w=.0009: tube(np.array([[0, r * sin(a), r * cos(a)] for a in np.arange(N(12, 6)) * 2 * pi / N(12, 6)]) + c, w, AL, METAL, 4, 3, closed=True).ry(ax); o.add(R((.016, -.010, .038), .0145, 0))
    for i, (a, col) in enumerate(((-150, 'c9a24a'), (-178, 'c8ccd0'), (150, 'b0b4b8'))):
        g = [lathe([(.0110, .0011), (.0040, .0011)], col, METAL, N(9, 5), 5).rz(-90).mv(-.0011, .012, 0), rbox((.0021, .034, .0068), 0, col, METAL, c=(0, .039, 0))] + ([prism([(.034 + .008 * j, .003), (.038 + .008 * j, .0068), (.042 + .008 * j, .003)], .0021, col, METAL, 0, 'x') for j in range(2)] if not Q.lo else []); o.add(join(g).rx(a).rz(9 * (i - 1)).mv(.016 + .003 * (i - 1), -.016, .038 + .006 * (i - 1)))
    o.add(rbox((.0040, .034, .022), .0018, 'd8453a', PLASTIC, c=(.0165, -.022, .060)).rx(38, (.0165, -.010, .050))); o.tip = (.016, -.07, .04)


@item('cigarette', .001, 'small smoke', 'box')
def cigarette(o):
    """between the first two fingers, filter on the palm side; tip = where the smoke rises"""
    p = lambda t: (.016 - .012 * t, .0165 + .008 * t, .018 + .083 * t); o.add(tube([p(0), p(.30)], .0040, 'd9a05a', FABRIC, 7, 4), tube([p(.30), p(.93)], .0040, 'f6f4ee', FABRIC, 7, 4, False), tube([p(.93), p(1)], .0040, 'ff7a2a', GLOW, 7, 4)); o.tip = p(1)


@item('lighter', .02, 'small metal', 'box', tint=[.85, .22, .16])
def lighter(o): o.add(prism([(-.0065, -.030, .004), (.0065, -.030, .004), (.0065, .030, .002), (-.0065, .030, .002)] if not Q.lo else [(-.0065, -.03), (.0065, -.03), (.0065, .03), (-.0065, .03)], .024, 'ffffff', TINT, .001 if not Q.lo else 0, 'x', c=(.010, .014, .014)), rbox((.0110, .0140, .0220), .002, 'b4b8bc', METAL, c=(.010, .050, .014)), rbox((.0120, .0060, .0080), .001, BLK, PLASTIC, c=(.010, .0560, .024))); o.tip = (.010, .058, .012)


# ---------------------------------------------------------------- sport
def _round(o, r, col, m=PLASTIC): o.hold((-r - .004, 0, 0), (0, 1, 0), (0, 0, 1)); o.grip2 = (r + .004, 0, 0); o.tip = (0, 0, 0)


@item('football', .43, 'ball sport throw', 'ball')
def football(o):
    r = .110; V = ico(1., 0).P; V = np.unique(np.round(unit(V), 6), axis=0); f = lambda P: np.where((unit(P) @ V.T).max(1)[:, None] > .935, rgb('1b1c1f'), rgb('f1efe8')); g = ico(r, 2 if not Q.lo else 1, 'f1efe8', PLASTIC); C = g.P[g.T].mean(1); k = (unit(C) @ V.T).max(1) > (.925 if not Q.lo else .97); o.add(g.sel(k).new(C=np.broadcast_to(rgb('1b1c1f'), (int(k.sum()), 3, 3)).copy()) if k.any() else None, g.sel(~k)); _round(o, r, None)


@item('basketball', .60, 'ball sport throw', 'ball')
def basketball(o):
    r = .121; o.add(ball(r, r, r, lambda P: mix('c8622a', 'a84a1c', noise(P * 200, 3) * .6), RUBBER, N(18, 9), N(11, 6), 9, 6))
    if not Q.lo:
        w = [lathe([(r + .0004, -.0018), (r + .0004, .0018)], '1d1512', RUBBER, 24, 9)]; o.add(w[0], w[0].rz(90), *[lathe([(r * .80 + .0010, -.0016), (r * .80 + .0010, .0016)], '1d1512', RUBBER, 20).rz(90).mv(r * .60 * s_, 0, 0) for s_ in (1, -1)])
    _round(o, r, None)


@item('yoga_mat', 1.1, 'sport cloth', 'cyl', tint=[.42, .30, .62])
def yoga_mat(o):
    """rolled up, on a strap"""
    n = N(16, 7); L_ = .61; o.add(lathe([(.0600, -L_ / 2), (.0640, -L_ / 2 + .003), (.0640, L_ / 2 - .003), (.0600, L_ / 2)], 'ffffff', TINT, n, n, 40).rx(90))
    for s_ in (1, -1): o.add(lathe([(.0600, 0), (0, -.004)], '8a8a8a', TINT, n, n).rx(90 * s_).mv(0, 0, L_ / 2 * s_), *([lathe([(r_, .0006), (r_ + .003, .0006)], '4a4a4a', TINT, 14).rx(90 * s_).mv(0, 0, L_ / 2 * s_) for r_ in (.017, .031, .045)] if not Q.lo else []), lathe([(.0646, -.013), (.0660, -.012), (.0660, .012), (.0646, .013)], BLK, FABRIC, n, n).rx(90).mv(0, 0, .19 * s_))
    o.add(sweep(spl([(0, .062, -.19), (0, .110, -.13), (0, .150, -.04), (0, .150, .04), (0, .110, .13), (0, .062, .19)], N(9, 5)), .0130, .0014, BLK, FABRIC, 4, 4, p=9, crease=30)); o.hold((0, .150, 0), **HANG); o.tip = (0, 0, 0)


@item('pilates_mat', 1.1, 'sport cloth floor', 'box', tint=[.42, .30, .62])
def pilates_mat(o):
    """spread out on the floor, long side along Z, one end curls up"""
    f = lambda t: (0. if t < .90 else .045 * ((t - .90) / .10) ** 2); T = np.r_[0, .3, .6, .88, .93, .965, 1.] if not Q.lo else np.r_[0, .9, 1.]; P = np.array([(.0055 + f(t), -.88 + 1.76 * t) for t in T]); o.add(loft([np.array([(-.305, y - .0055, z), (.305, y - .0055, z), (.305, y + .0055, z), (-.305, y + .0055, z)]) for y, z in P], lambda P: mix('ffffff', 'dcdcdc', noise(P * 26, 3)), TINT, (True, True), 20))
    if not Q.lo: o.add(*[quad((x, .0112, -.05), (.003, 0, 0), (0, 0, -.74), None, '9a9a9a', TINT) for x in (-.22, 0, .22)])
    o.hold((0, 0, 0)); o.tip = (0, 0, 0)


@item('pilates_ring', .55, 'sport', 'box', tint=[.12, .13, .16])
def pilates_ring(o):
    """pressed between both palms"""
    r = .185; n = N(22, 10); a = np.arange(n) / n * 2 * pi; o.add(tube(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1), 1., 'ffffff', TINT, closed=True, up=(0, 0, 1), sect=np.array([(-.014, -.004), (.014, -.004), (.014, .004), (-.014, .004)]), crease=50))
    for s_ in (1, -1): o.add(rbox((.022, .085, .040), .007, '5a5e66', RUBBER, c=((r + .010) * s_, 0, 0)), rbox((.018, .080, .034), .006, '5a5e66', RUBBER, c=((r - .012) * s_, 0, 0)) if not Q.lo else None)
    _between(o, 2 * r + .042, 0); o.tip = (0, 0, 0)


# ---------------------------------------------------------------- dogs
@item('leash', .12, 'dog cloth', 'box', tint=[.80, .16, .14])
def leash(o):
    """loop of a dog lead in the fist; the game draws the lead from `tip` to the collar"""
    o.add(sweep(spl([(0, -.052, .020), (.012, -.056, -.030), (.010, -.010, -.075), (.004, .046, -.030), (0, .050, .012), (0, .030, .036), (0, -.020, .044), (0, -.052, .040), (.006, -.070, .080), (.006, -.080, .130)], N(18, 8)), .0095, .0014, 'ffffff', TINT, 4, 4, p=9, crease=40), rbox((.008, .012, .026), .002, 'b8bcc0', METAL, c=(.006, -.080, .140)) if not Q.lo else None); o.tip = (.006, -.081, .152)


@item('leash_six', .5, 'dog cloth', 'box')
def leash_six(o):
    """six leads of a dog walker in one hand; tips: ends of the leads for the game"""
    T = []
    for i, k in enumerate(('c8322a', '2f66b8', 'e0b428', '3f9a4a', '7a4ab0', 'e07a2a')):
        a = (i - 2.5) * 13.; g = sweep(spl([(.004 * (i % 2), .048 - .006 * i, -.040), (0, .046 - .017 * i, .020), (0, .030 - .015 * i, .040), (.004, -.010 - .006 * i, .090), (.004, -.030 - .008 * i, .170)], N(8, 4)), .0085, .0013, k, FABRIC, 4, 4, p=9, crease=40); o.add(g.ry(a, (0, 0, .03)), sweep(spl([(.004 * (i % 2), .048 - .006 * i, -.040), (.020 + .004 * i, .010, -.085 - .006 * i), (.004, -.050 + .010 * i, -.040)], N(6, 3)), .0085, .0013, k, FABRIC, 4, 4, p=9, crease=40)); q = np.array([.004, -.030 - .008 * i, .170 - .03]); r = radians(a); T.append([round(float(v), 4) for v in (q[2] * sin(r) + q[0] * cos(r), q[1], .03 + q[2] * cos(r) - q[0] * sin(r))])
    o.meta['tips'] = T; o.tip = T[2]


# ---------------------------------------------------------------- bags in the hand
@item('shopping_bag', .9, 'bag paper', 'box')
def shopping_bag(o):
    w, h, d = .30, .36, .115; k = N(1, 1); o.add(*[quad((d / 2 * s_, h / 2, 0), (0, 0, -w / 2 * s_), (0, h / 2, 0), A.uv('shopbag')) for s_ in (1, -1)]); K = '23272e'
    for s_ in (1, -1): x = d / 2; o.add(G(np.array([(d / 2, 0, w / 2 * s_), (0, .03, (w / 2 - .008) * s_), (-d / 2, 0, w / 2 * s_), (-d / 2, h, w / 2 * s_), (0, h - .004, (w / 2 - .028) * s_), (d / 2, h, w / 2 * s_)]), [[0, 1, 4], [0, 4, 5], [1, 2, 3], [1, 3, 4]] if s_ < 0 else [[0, 4, 1], [0, 5, 4], [1, 3, 2], [1, 4, 3]], K, FABRIC, 30), tube(spl([(.045 * s_ + .010, h - .02, -.065), (.034 * s_, h + .075, -.052), (.010 * s_, h + .125, 0), (.034 * s_, h + .075, .052), (.045 * s_ + .010, h - .02, .065)], N(9, 4)), .0030, 'e8c4ca', FABRIC, 4, 3, False))
    o.add(rbox((d, .002, w), 0, K, FABRIC, c=(0, .001, 0)), sheet(lambda u, v: np.stack([(u - .5) * d * .9, h - .035 + .03 * np.sin(u * 9 + v * 7), (v - .5) * w * .8], -1), N(3, 1), N(4, 1), 'f1c9d2', FABRIC, (1, 1), two=False)); o.hold((0, h + .125, 0), **HANG); o.tip = (0, 0, 0)


@item('tote', 1.6, 'bag cloth', 'box')
def tote(o):
    """cotton bag with shopping, a baguette looks out"""
    n = N(14, 8); rows = []; K = lambda P: mix('ebe3cf', 'cfc3a6', smooth(noise(P * [16, 9, 16], 4), .35, .9))
    for y, w, d in ((0, .130, .040), (.02, .155, .062), (.12, .175, .070), (.24, .180, .058), (.345, .186, .034)) if not Q.lo else ((0, .14, .05), (.12, .175, .07), (.345, .186, .034)): a = np.arange(n) / n * 2 * pi; c, s_ = np.cos(a), np.sin(a); p = .55; rows.append(np.stack([d * np.sign(c) * np.abs(c) ** p, np.full(n, y) + .006 * np.sin(a * 3) * (y > .3), w * np.sign(s_) * np.abs(s_) ** p], 1))
    g = loft(rows, K, FABRIC, (True, False), 70); o.add(g, loft([r_ * [.96, 1, .98] for r_ in rows[-2:][::-1]], 'b9ad90', FABRIC, (False, False), 70)); q = decal(g, A.uv('tote'), (.066, .195, 0), (0, 0, -.105), (0, .105, 0), .0016, .2); o.add(q)
    for s_ in (1, -1): o.add(sweep(spl([(.034 * s_, .30, -.085), (.030 * s_, .43, -.075), (.008 * s_, .57, -.022), (.008 * s_, .57, .022), (.030 * s_, .43, .075), (.034 * s_, .30, .085)], N(9, 5)), .0130, .0013, 'e0d6be', FABRIC, 4, 4, up=(0, 0, 1), p=9, crease=40))
    o.add(sweep([(.006, .20, -.05), (.004, .33, -.075), (0, .46, -.105), (0, .485, -.112)], [.026, .030, .026, .012], [.024, .027, .024, .010], lambda P: mix('c98a3e', 'e8c07a', noise(P * 40, 6)), FOOD, 8, 4)); o.add(ball(.034, .034, .034, 'c8301e', FOOD, 9, 6, 6, 4, c=(.012, .345, .040)), ball(.031, .031, .031, 'd23a22', FOOD, 9, 6, 6, 4, c=(-.012, .350, .092)) if not Q.lo else None); o.hold((0, .570, 0), **HANG); o.tip = (0, 0, 0)


@item('suitcase', 9.5, 'bag travel heavy', 'box', tint=[.16, .42, .45])
def suitcase(o):
    """trolley case, pulled behind on its two back wheels; stands upright on the floor"""
    W, H, D = .42, .56, .23; o.add(rbox((W, H, D), .035, lambda P: mix('ffffff', 'cfcfcf', smooth(noise(P * 14, 3), .55, .95)), TINT, 2 if not Q.lo else 1, c=(0, .055 + H / 2, 0)))
    if not Q.lo:
        for x in np.linspace(-.145, .145, 6): o.add(*[rbox((.012, H - .11, .006), .002, 'd4d4d4', TINT, c=(x, .055 + H / 2, (D / 2 + .001) * s_)) for s_ in (1, -1)])
        o.add(*[rbox((W + .004, H + .004, .007), .035, '2a2c31', PLASTIC, c=(0, .055 + H / 2, 0))], tube([(-.05, H + .052, 0), (-.045, H + .080, 0), (.045, H + .080, 0), (.05, H + .052, 0)], .009, BLK, RUBBER, 6, 4), quad((.10, .50, D / 2 + .0048), (.030, 0, 0), (0, .012, 0), None, 'c8ccd0', METAL))
    for sx in (1, -1):
        o.add(tube([(.105 * sx, H + .04, .070), (.105 * sx, 1.02, .070)], .0080, 'b8bcc0', METAL, 6, 3))
        for z in (.075, -.075): o.add(rbox((.034, .040, .034), .006, BLK, PLASTIC, c=(.155 * sx, .050, z)) if not Q.lo else None, lathe([(.0240, -.011), (.0240, .011), (0, .012)], '2a2c31', RUBBER, 10, 5).rz(90).mv(.155 * sx, .024, z))
    o.add(rbox((.235, .026, .032), .010, BLK, RUBBER, c=(0, 1.025, .070))); t = radians(40); o.hold((0, 1.025, .070), (1, 0, 0), (0, -cos(t), sin(t))); o.tip = (0, 0, 0)


@item('handbag', 1.1, 'bag leather', 'box', tint=[.52, .22, .14])
def handbag(o):
    n = N(14, 7); rows = []
    for y, w, d in ((0, .125, .052), (.012, .138, .060), (.10, .132, .054), (.185, .112, .026)) if not Q.lo else ((0, .13, .055), (.185, .112, .026)): a = np.arange(n) / n * 2 * pi + pi / n; c, s_ = np.cos(a), np.sin(a); rows.append(np.stack([d * np.sign(c) * np.abs(c) ** .5, np.full(n, y), w * np.sign(s_) * np.abs(s_) ** .5], 1))
    o.add(loft(rows, lambda P: mix('ffffff', 'c8c8c8', noise(P * 40, 3)), TINT, (True, True), 55))
    for s_ in (1, -1): o.add(tube(spl([(.030 * s_, .165, -.060), (.030 * s_, .225, -.055), (.010 * s_, .300, -.020), (.010 * s_, .300, .020), (.030 * s_, .225, .055), (.030 * s_, .165, .060)], N(9, 5)), .0052, 'b8b8b8', TINT, 5, 3, False), *([lathe([(.0075, 0), (0, .003)], 'd0a848', METAL, 7).rz(-90 * s_).mv(.0345 * s_, .165, .060 * e) for e in (1, -1)] if not Q.lo else []))
    if not Q.lo: o.add(rbox((.006, .022, .030), .002, 'd0a848', METAL, c=(.051, .125, 0)))
    o.hold((0, .302, 0), **HANG); o.tip = (0, 0, 0)


_GC = [(0, .0), (.105, .012), (.180, .070), (.198, .160), (.176, .250), (.132, .320), (.146, .410), (.122, .480), (.074, .520), (.052, .560), (.046, .860), (.064, .905), (.066, 1.010), (.040, 1.045)]


@item('guitar_case', 3.4, 'music bag', 'box')
def guitar_case(o):
    """black gig bag, carried by its handle with the arm down"""
    pts = _GC if not Q.lo else [_GC[i] for i in (0, 2, 3, 5, 6, 8, 9, 11, 13)]; out = [(x, y) for x, y in pts] + [(-x, y) for x, y in pts[::-1] if x > 0]
    g = prism([(y - .42, x) for x, y in out][::-1], .115, lambda P: mix('1d1f24', '2c2f36', noise(P * 18, 3)), FABRIC, .018 if not Q.lo else 0, 'x', crease=50); o.add(g)
    if not Q.lo: o.add(rbox((.022, .20, .26), .008, '24272d', FABRIC, c=(.062, .03, -.27)), quad((.0735, .03, -.27), (0, 0, -.05), (0, .02, 0), None, 'c8322a', FABRIC))
    o.add(tube(spl([(0, .155, -.075), (0, .215, -.055), (0, .222, 0), (0, .215, .055), (0, .110, .085)], N(8, 4)), .0095, BLK, RUBBER, 6, 4)); o.hold((0, .222, 0), **HANG); o.tip = (0, 0, 0)


# ---------------------------------------------------------------- work
@item('screwdriver', .09, 'tool metal small', 'box', tint=[.85, .55, .08])
def screwdriver(o): n = N(8, 5); o.add(lathe([(0, -.058), (.0110, -.056, .003), (.0140, -.030), (.0110, .010), (.0135, .040), (.0090, .052), (0, .052)] if not Q.lo else [(0, -.058), (.0135, -.05), (.0125, .045), (0, .052)], 'ffffff', TINT, n, n, 50), tube([(0, .050, 0), (0, .150, 0)], .0030, 'c8ccd0', METAL, 6, 3), sweep([(0, .150, 0), (0, .156, 0), (0, .165, 0)], [.003, .0042, .0036], [.003, .0016, .0005], '8a8e93', METAL, 4, 3) if not Q.lo else None); o.tip = (0, .165, 0)


@item('spray_can', .38, 'paint metal small throw', 'cyl', stand=True, tint=[.10, .45, .80])
def spray_can(o): n = N(14, 7); o.add(lathe([(0, -.082), (.0300, -.084), (.0330, -.080)], AL, METAL, n, n), lathe([(.0330, -.080), (.0330, .068)], (1, 1, 1), LABEL, n, n, uv=A.uv('spraycan')).ry(90), lathe([(.0330, .068), (.0310, .078), (.0160, .090), (.0120, .092)], 'b8bcc0', METAL, n, n, 40), lathe([(.0120, .090), (.0120, .098), (.0085, .110), (0, .111)], 'ffffff', TINT, 10, 5), quad((0, .104, .0095), (.0022, 0, 0), (0, .0022, 0), None, '101114', MATTE) if not Q.lo else None); o.tip = (0, .104, .011); o.fit('spray')


def _pail(o, r0, r1, h, col, m, wall=.0025, wire='b8bcc0', ears=True):
    """round bucket with a bow; stands on y = 0"""
    n = N(18, 8); o.add(lathe([(0, 0), (r0, 0, .003), (r1, h - .012), (r1 + .005, h - .010), (r1 + .005, h, .001), (r1 - wall, h)] if not Q.lo else [(0, 0), (r0, 0), (r1 + .003, h), (r1 - wall, h)], col, m, n, n, 40), lathe([(r1 - wall, h), (r0 - wall, .004), (0, .004)], lambda P: mix('ffffff', '8a8a8a', smooth(P[:, 1], h, 0)) * (1. if m == TINT else rgb(col if isinstance(col, str) else 'c0c4c8')), m, n, n, 40)); q = h + .85 * r1
    o.add(tube(spl([(0, h - .015, -r1 - .004), (0, h + .35 * r1, -r1 * .92), (0, q - .010, -r1 * .42), (0, q, 0), (0, q - .010, r1 * .42), (0, h + .35 * r1, r1 * .92), (0, h - .015, r1 + .004)], N(13, 6)), .0022, wire, METAL, 4, 3, False), tube([(0, q, -.045), (0, q, .045)], .0095, 'e8e4d8', PLASTIC, 7, 4)); o.hold((0, q, 0), **HANG); o.tip = (0, 0, 0); return q


@item('bucket', .9, 'plastic water', 'cyl', tint=[.14, .40, .70])
def bucket(o): _pail(o, .105, .145, .265, 'ffffff', TINT); o.add(lathe([(.1330, .185), (0, .186)], '7fa4b0', FOOD, N(16, 7), 7) if not Q.lo else None)


@item('paint_bucket', 4.2, 'paint heavy throw', 'cyl', tint=[.90, .82, .20])
def paint_bucket(o):
    """open tin with wall paint in the tint colour, drips on the outside, brush across the top"""
    _pail(o, .098, .108, .175, lambda P: mix('d4d6d6', 'a4a8aa', noise(P * 30, 3)), METAL); n = N(16, 8); o.add(lathe([(.1050, .150), (0, .151)], 'ffffff', TINT, n, n))
    if not Q.lo:
        for i in range(7): a = i * 1.1 + .3; w = .010 + .006 * (i % 3); l_ = .03 + .022 * ((i * 5) % 4); e = np.array([cos(a), 0, -sin(a)]); c = np.array([sin(a), 0, cos(a)]); r_ = lambda y: .0985 + .0100 * y / .175 + .0052; o.add(G(np.array([c * r_(.174) - e * w + [0, .176, 0], c * r_(.174 - l_) - e * w * .35 + [0, .176 - l_, 0], c * r_(.174 - l_) + e * w * .35 + [0, .176 - l_, 0], c * r_(.174) + e * w + [0, .176, 0]]), [[0, 1, 2], [0, 2, 3]], 'ffffff', TINT))
        o.add(rbox((.030, .010, .150), .004, 'c89a5e', WOOD, c=(.02, .182, -.060)), rbox((.046, .014, .026), .002, 'b8bcc0', METAL, c=(.02, .183, .026)), rbox((.044, .012, .050), .002, 'ffffff', TINT, c=(.02, .182, .062)))


@item('mop', 1.1, 'tool wood twohand', 'box')
def mop(o):
    """grey strings, wrung out many times"""
    o.add(tube([(0, -.78, 0), (0, .55, 0)], .0118, '3d7fb0', PLASTIC, 8, 4), lathe([(.0200, -.80), (.0300, -.79), (.0300, -.75), (.0140, -.72)], 'c8322a', PLASTIC, 9, 5)); r = np.random.default_rng(4); k = N(16, 7)
    for i in range(k): a = i * 2.4; q = .055 + .055 * r.random(); e = np.array([sin(a), 0, cos(a)]); o.add(sweep([e * .018 + [0, -.785, 0], e * q * .75 + [0, -.86, 0], e * q + [0, -.96 - .03 * r.random(), 0]], N(.0110, .022), .0055, mix('cfc9ba', '8f8a7e', r.random()), FABRIC, 4, 3, up=(-e[2], 0, e[0])))
    o.grip2 = (0, -.34, 0); o.tip = (0, -.95, 0)


@item('tray', .55, 'restaurant plate', 'cyl')
def tray(o):
    """round tray of a waiter on the flat hand (palm up = +X)"""
    n = N(24, 10); o.add(lathe([(0, 0), (.170, 0), (.185, .016), (.188, .016), (.174, -.003), (0, -.003)][::-1], lambda P: mix('2a2c30', '3c3f45', noise(P * 30, 3)), RUBBER, n, n, 40).rz(-90).mv(.0440, .01, .010)); o.tip = (.046, .01, .010)


@item('kettle', .95, 'kitchen metal hot', 'cyl', stand=True)
def kettle(o):
    """electric kettle, handle in the fist, spout to the front"""
    n = N(16, 8); T = lambda g: g.mv(0, -.105, .088); o.add(T(lathe([(0, 0), (.0740, 0), (.0760, .012), (.0780, .020)], BLK, PLASTIC, n, n, 40)), T(lathe([(.0780, .020), (.0700, .120), (.0580, .180), (.0560, .186)] if not Q.lo else [(.078, .02), (.056, .186)], lambda P: mix('c8ccd0', 'a0a4a8', noise(P * 20, 2)), METAL, n, n, 60)), T(lathe([(.0560, .186), (.0480, .196), (.0140, .204), (.0140, .216), (0, .218)], BLK, PLASTIC, n, n, 40)))
    o.add(T(prism([(.040, .150), (.092, .182), (.050, .188)], .034, 'c8ccd0', METAL, 0, 'x')), sweep([(0, .072, .030), (0, .070, .008), (0, .050, -.002), (0, 0, 0), (0, -.045, .002), (0, -.062, .014), (0, -.064, .026)], .0135, .0105, BLK, PLASTIC, 7, 4, p=3)); o.tip = (0, .075, .185)
    if not Q.lo: o.add(T(quad((.0745, .070, 0), (0, 0, -.007), (-.004, .034, 0), None, '7fb8d8', PLASTIC)))


@item('watering_can', 1.6, 'garden plastic water', 'cyl', stand=True, tint=[.16, .50, .30])
def watering_can(o):
    n = N(14, 7); T = lambda g: g.mv(0, -.250, .02); o.add(T(lathe([(0, 0), (.0850, 0, .004), (.0920, .10), (.0780, .185), (.0700, .186)], 'ffffff', TINT, n, n, 50)), T(lathe([(.0700, .186), (0, .150)], '6a6a6a', TINT, n, n)), T(tube([(0, .045, .080), (0, .120, .175), (0, .205, .265)], [.016, .012, .010], 'ffffff', TINT, 7, 4, False)), T(lathe([(.0100, 0), (.0320, .030), (.0320, .034), (0, .038)], 'ffffff', TINT, 10, 6).rx(48).mv(0, .200, .260)), T(tube(spl([(0, .175, .068), (0, .235, .030), (0, .250, -.020), (0, .225, -.075), (0, .110, -.092)], N(9, 5)), .0105, 'e4e4e4', TINT, 7, 4))); o.hold((0, 0, 0), (0, -.10, .995), (0, -1, 0)); o.tip = (0, -.02, .315); o.meta['stand'] = None; o.meta.pop('stand')


# ---------------------------------------------------------------- table: cutlery and glasses
def _cutlery(o, head): o.add(sweep([(-.004, -.075, 0), (0, -.060, .001), (.002, .020, .001), (.010, .070, -.001)], [.0055, .0060, .0040, .0032], [.0012, .0014, .0014, .0013], 'd2d5d8', METAL, 6, 4, up=(0, 0, 1), p=3)); head(np.array([.010, .070, -.001])); o.tip = (.022, .115, .004)
@item('fork', .04, 'cutlery restaurant metal small', 'box')
def fork(o):
    def head(p):
        o.add(sweep([p, p + [.004, .014, 0], p + [.008, .026, .002]], [.0032, .0105, .0115], .0012, 'd2d5d8', METAL, 6, 4, up=(0, 0, 1), p=5)); o.add(*[tube([p + [.008, .026, z], p + [.012, .045, z], p + [.0125, .062, z * .95]], [.0013, .0012, .0006], 'd2d5d8', METAL, 3, 3, False) for z in ((-.0100, -.0034, .0034, .0100) if not Q.lo else (-.008, .008))])
    _cutlery(o, head)
@item('table_knife', .05, 'cutlery restaurant metal small', 'box')
def table_knife(o): _cutlery(o, lambda p: o.add(sweep([p, p + [.003, .012, .001], p + [.008, .060, .002], p + [.010, .095, .001], p + [.011, .106, -.003]], [.0032, .0085, .0095, .0080, .0020], [.0012, .0011, .0009, .0008, .0006], 'dcdfe2', METAL, 6, 4, up=(0, 0, 1), p=3)))
@item('tablespoon', .05, 'cutlery restaurant metal small', 'box')
def tablespoon(o): _cutlery(o, lambda p: o.add(ball(.0050, .0260, .0170, 'd2d5d8', METAL, N(10, 6), N(6, 4), 6, 4).rz(-12).mv(*(p + [.004, .019, 0]))))


@item('plate', .45, 'restaurant ceramic breakable throw', 'cyl')
def plate(o):
    """white plate, thumb on the rim (palm up = +X)"""
    n = N(20, 9); o.add(lathe([(0, 0), (.070, 0), (.096, .010), (.129, .019), (.128, .022), (.092, .014), (.078, .006), (0, .006)] if not Q.lo else [(0, 0), (.072, 0), (.129, .019), (.128, .022), (.078, .006), (0, .006)], 'f1efe9', FOOD, n, n, 40).rz(-90).mv(.0385, .02, .030)); o.tip = (.045, .02, .03)


def _stem(o, R, y0): o.add(lathe(R, 'dfecee', GLASS, N(14, 7), 7, 50).mv(0, y0, 0))
@item('wine_glass', .18, 'glass drink breakable throw', 'cyl', stand=True)
def wine_glass(o):
    y0 = -.055; _stem(o, [(0, 0), (.0330, 0), (.0330, .0020), (.0050, .0060), (.0036, .020), (.0036, .080), (.0120, .090), (.0350, .118), (.0385, .145), (.0330, .200), (.0318, .200), (.0370, .145), (.0330, .120), (0, .096)] if not Q.lo else [(0, 0), (.033, 0), (.004, .008), (.004, .085), (.0385, .14), (.033, .2), (.0370, .145), (0, .096)], y0); o.part('liquid', lathe([(0, .0965), (.0325, .1205), (.0366, .140), (0, .140)], '5a0f1e', FOOD, N(12, 7), 7, 50).mv(0, y0, 0), kind='fill', pivot=(0, .0965 + y0, 0), axis=(0, 1, 0)); o.tip = (0, y0, 0)
@item('shot_glass', .11, 'glass drink breakable throw small', 'cyl', stand=True)
def shot_glass(o):
    y0 = -.028; _stem(o, [(0, 0), (.0170, 0), (.0230, .0560), (.0218, .0560), (.0170, .012), (0, .010)], y0); o.part('liquid', lathe([(0, .0105), (.0172, .0125), (.0208, .045), (0, .045)], 'e8e4d0', FOOD, N(10, 6), 6, 50).mv(0, y0, 0), kind='fill', pivot=(0, .0105 + y0, 0), axis=(0, 1, 0)); o.tip = (0, y0, 0)
@item('beer_glass', .92, 'glass drink breakable throw melee', 'cyl', stand=True)
def beer_glass(o):
    """half litre with handle, foam on top"""
    y0, z = -.078, .070; n = N(14, 7); o.add(lathe([(0, 0), (.0400, 0), (.0420, .006), (.0390, .150), (.0365, .150), (.0360, .016), (0, .014)] if not Q.lo else [(0, 0), (.042, .004), (.039, .15), (.0365, .15), (0, .014)], 'dfecee', GLASS, n, n, 40).mv(0, y0, z), sweep([(0, .046, z - .036), (0, .050, .016), (0, .036, .001), (0, 0, -.002), (0, -.034, .003), (0, -.046, .018), (0, -.044, z - .038)], .0085, .0070, 'dfecee', GLASS, 6, 4)); o.part('liquid', join(lathe([(0, .0145), (.0355, .0165), (.0358, .126), (0, .126)], 'd8901c', FOOD, n, n, 40), lathe([(.0358, .124), (.0366, .152), (.0300, .164), (0, .168)], 'f6efdc', FABRIC, n, n, 60)).mv(0, y0, z), kind='fill', pivot=(0, .0145 + y0, z), axis=(0, 1, 0)); o.tip = (0, y0, z)


@item('iced_coffee', .42, 'cup plastic drink wet throw', 'cyl', stand=True)
def iced_coffee(o):
    """large cup with ice, milk clouds and a straw"""
    n = N(14, 7); y0 = -.080; o.part('liquid', lathe([(0, .004), (.0285, .004), (.0360, .060), (.0405, .112), (0, .113)] if not Q.lo else [(0, .004), (.0285, .004), (.0405, .112), (0, .113)], lambda P: mix('5a3218', 'd8b48a', smooth(P[:, 1] + .02 * noise(P * 60, 3), .02, .115)), FOOD, n, n, 40).ao(.25).mv(0, y0, 0), kind='fill', pivot=(0, .004 + y0, 0), axis=(0, 1, 0))
    o.add(lathe([(0, .001), (.0300, 0), (.0430, .118), (.0450, .119), (.0450, .122)] if not Q.lo else [(0, .001), (.030, 0), (.0445, .122)], 'e2eef0', GLASS, n, n, 40).mv(0, y0, 0), lathe([(.0455, .120), (.0455, .125), (.0400, .126), (.0390, .131), (0, .131)] if not Q.lo else [(.0455, .12), (.04, .13), (0, .131)], 'f1f1ee', PLASTIC, n, n, 40).mv(0, y0, 0), tube([(.004, .128 + y0, .002), (.010, .215 + y0, .010)], .0042, '2f6f52', PLASTIC, 6, 3)); o.tip = (0, y0, 0); o.hold((-.007, 0, 0)); o.meta['stand'] = [0, 0, 0, 1, .080]
    if not Q.lo: o.add(*[rbox((.019,) * 3, .003, 'f2f7f8', GLASS).rx(20 * i).rz(35 * i).mv(.021 * sin(i * 2.1), .100 + y0 + .004 * (i % 2), .021 * cos(i * 2.1)) for i in range(3)])


@item('toothbrush', .02, 'small', 'box', tint=[.15, .60, .70])
def toothbrush(o): o.add(sweep([(0, -.070, 0), (0, -.030, 0), (.001, .030, 0), (.004, .070, 0), (.006, .105, 0)], [.0055, .0068, .0048, .0030, .0052], [.0035, .0045, .0035, .0026, .0022], 'ffffff', TINT, 6, 4), rbox((.0100, .0260, .0090), .001, 'f4f6f6', FABRIC, c=(.0125, .094, 0))); o.tip = (.016, .094, 0)
