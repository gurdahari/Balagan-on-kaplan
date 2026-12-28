"""Shared vehicle parts: wheels, seats, steering wheels, mirrors, handles, plates, wipers ..."""
from geom import *


# ================================================================ wheels (axis X, outer face towards +X, centred at the hub)
def tyre(me, R, w, rr, n=28, inner=True):
    """tyre with bulged side wall and rounded shoulder; rr = rim radius"""
    h = w / 2; s = R - rr
    out = [(h * .84, rr - .004), (h * 1.0, rr + s * .45), (h * .94, R - s * .13), (h * .76, R)]
    inn = [(-h * .76, R), (-h * .98, R - s * .30), (-h * .80, rr - .004)]
    pr = (out + (inn if inner else [(-h * .8, R)]))[::-1]
    return revolve(pr, RUBBER, n, crease=52, mesh=me)


def rim(me, w, rr, n=28, lipm=METAL, barrel=DARK):
    """lip + barrel"""
    h = w / 2; xf = h * .80
    pr = [(-h * .80, rr - .016), (xf - .040, rr - .026), (xf - .004, rr - .016), (xf + .007, rr + .003)]
    return revolve(pr, [barrel, lipm, lipm], n, crease=30, mesh=me, flip=True)


def bar(me, secs, m_face, m_side, bevel=.22, crease=30):
    """spoke: secs = [(r, angle, half width, x front, depth)] from hub to rim"""
    S = []
    for r, a, hw, x, d in secs:
        t = np.array([0, -sin(a), cos(a)]); c = np.array([0, cos(a), sin(a)]) * r
        b = bevel * hw
        S.append([c - t * hw + [x - d, 0, 0], c - t * hw + [x - b * .9, 0, 0], c - t * (hw - b) + [x, 0, 0], c + t * (hw - b) + [x, 0, 0], c + t * hw + [x - b * .9, 0, 0], c + t * hw + [x - d, 0, 0]])
    S = np.array(S); k = len(S)
    for j, m in ((2, m_face), (1, m_face), (3, m_face), (0, m_side), (4, m_side)):
        Q = S[:, j:j + 2]; grid(Q, m, flip=True, mesh=me)
    return me


def hub(me, r, x, m=METAL, cap=DARK, n=10, nuts=5, nr=.045, depth=.03):
    pr = [(x - depth, r * 1.02), (x, r - .010), (x + .001, r * .50), (x + .010, r * .40), (x + .011, 0)]
    revolve(pr, [m, m, cap, cap], n, crease=40, mesh=me)
    for i in range(nuts):
        a = 2 * pi * (i + .5) / nuts; q = np.arange(5) / 5 * 2 * pi
        me.add(np.stack([0 * q + x + .003, nr * cos(a) + .0085 * np.cos(q), nr * sin(a) + .0085 * np.sin(q)], 1), [1, 0, 0], [[0, 1, 2], [0, 2, 3], [0, 3, 4]], DARK if m == METAL else CHROME)


def disc(me, r, x, n=16):
    revolve([(x - .010, r), (x, r - .002), (x + .001, r * .45)], [METAL, METAL], n, crease=20, mesh=me)


def alloy(R, w, rr, style='twin5', n=28, face=METAL, side=DARK, lipm=METAL, capm=DARK):
    """passenger car wheel"""
    me = Mesh(); tyre(me, R, w, rr, n); h = w / 2; xf = h * .80; rim(me, w, rr, n, lipm=lipm)
    r1 = rr - .016; rh = .068; xh = xf - .020
    if style == 'twin5':
        for i in range(5):
            a = 2 * pi * i / 5 + pi / 2
            for s in (-1, 1):
                bar(me, [(rh * .70, a + s * .20, .015, xh, .045), (rh + (r1 - rh) * .5, a + s * .165, .013, xf - .012, .038), (r1, a + s * .215, .017, xf - .003, .032)], face, side)
    elif style == 'five':
        for i in range(5):
            a = 2 * pi * i / 5 + pi / 2
            bar(me, [(rh * .6, a, .036, xh, .045), (rh + (r1 - rh) * .45, a, .024, xf - .014, .04), (r1 - .02, a, .032, xf - .002, .03), (r1, a, .046, xf - .002, .03)], face, side, bevel=.3)
    elif style == 'six':                                                # sturdy six-spoke wheel of a work vehicle
        for i in range(6):
            a = 2 * pi * i / 6 + pi / 2
            bar(me, [(rh * .6, a, .033, xh, .05), (rh + (r1 - rh) * .45, a, .025, xf - .018, .045), (r1 - .022, a, .029, xf - .003, .035), (r1, a, .042, xf - .003, .03)], face, side, bevel=.25)
    elif style == 'ten':
        for i in range(10):
            a = 2 * pi * i / 10 + pi / 2
            bar(me, [(rh * .75, a, .017, xh, .045), (rh + (r1 - rh) * .5, a + .02, .0115, xf - .016, .036), (r1, a + .04, .016, xf - .002, .03)], face, side)
    elif style == 'blade':                                              # directional aero blades
        for i in range(7):
            a = 2 * pi * i / 7 + pi / 2
            bar(me, [(rh * .75, a, .020, xh, .04), (rh + (r1 - rh) * .5, a + .10, .030, xf - .012, .03), (r1, a + .24, .052, xf - .001, .025)], face, side, bevel=.12)
    elif style == 'split':                                              # Y spokes
        for i in range(6):
            a = 2 * pi * i / 6 + pi / 2; rm = rh + (r1 - rh) * .42
            bar(me, [(rh * .7, a, .021, xh, .045), (rm, a, .019, xf - .014, .04)], face, side)
            for s in (-1, 1): bar(me, [(rm - .012, a + s * .035, .0115, xf - .0145, .036), (r1, a + s * .27, .014, xf - .002, .03)], face, side)
    elif style == 'aero':                                               # nearly closed ev wheel
        for i in range(5):
            a = 2 * pi * i / 5 + pi / 2
            bar(me, [(rh * .5, a, .030, xh, .03), (rh + (r1 - rh) * .5, a, .066, xf - .010, .02), (r1, a, .096, xf - .001, .02)], face, side, bevel=.06)
            bar(me, [(rh * .9, a + pi / 5, .010, xh - .006, .03), (r1, a + pi / 5, .013, xf - .010, .03)], side, side)
    elif style == 'steel':                                              # pressed steel wheel with cover
        pr = [(xf - .045, r1 + .006), (xf - .018, r1 - .012), (xf - .012, r1 - .04), (xf - .030, r1 * .55), (xf - .012, r1 * .42), (xf - .004, r1 * .22), (xf, 0)]
        revolve(pr, [face, face, face, side, face, face], n, crease=30, mesh=me)
        for i in range(8):
            a = 2 * pi * i / 8; box((xf - .010, (r1 - .058) * cos(a), (r1 - .058) * sin(a)), (.006, .018, .05), side, R=rotx(a), mesh=me, faces='X')
        return me
    hub(me, rh, xh + .002, face, capm)
    disc(me, rr * .74, h * .05)
    return me


# ================================================================ interior
def _sections(secs, m, crease=55, mats=None, mesh=None, caps=True):
    """closed sections -> creased skin; mats[j] material of strip j"""
    S = np.array(secs, float); nu, nv = S.shape[:2]; me = mesh if mesh is not None else Mesh()
    I = np.arange(nu * nv).reshape(nu, nv); J = np.hstack([I, I[:, :1]])
    P = S.reshape(-1, 3); T, Q = [], []
    for j in range(nv):
        a, b, c, d = J[:-1, j], J[1:, j], J[1:, j + 1], J[:-1, j + 1]
        T += [np.stack([a, b, c], 1), np.stack([a, c, d], 1)]; Q += [np.full(2 * (nu - 1), m if mats is None else mats[j])]
    T = np.concatenate(T); Q = np.concatenate(Q)
    if caps:
        for e, fl in ((0, False), (nu - 1, True)):
            t = np.array([[0, k + 1, k] for k in range(1, nv - 1)]) + e * nv
            T = np.vstack([T, t[:, ::-1] if fl else t]); Q = np.concatenate([Q, np.full(len(t), m)])
    # orientation: make sure volume is positive
    vol = np.einsum('ij,ij->', P[T[:, 0]], np.cross(P[T[:, 1]], P[T[:, 2]]))
    if vol < 0: T = T[:, ::-1]
    tmp = Mesh(); facet(P, T, 0, crease, tmp); PP, NN, UU, MM, TT = tmp.arrays()
    me.add(PP, NN, TT, np.repeat(Q, 3), UU); return me


def seat(w=.50, cush=.50, back=.60, recline=22, head=True, thick=.12, bolster=.035, hip=(0, 0, 0), mats=(SEAT, INTER), bucket=False):
    """front seat; hip point of the occupant at 'hip'.  Local: +z forward"""
    me = Mesh(); a, b = mats; hw = w / 2
    def sec(c, up, half, th, bo, side=1.0):
        """10-gon across x: back face flat, front face with raised bolsters.  c centre of the back face, up = direction of the padding"""
        up = np.array(up, float); X = np.array([1., 0, 0]); c = np.array(c, float)
        q = [(-half * .92, 0), (-half * 1.0, th * .55), (-half * .93, th + bo), (-half * .74, th + bo * .9), (-half * .54, th), (half * .54, th), (half * .74, th + bo * .9), (half * .93, th + bo), (half * 1.0, th * .55), (half * .92, 0)]
        return [c + X * x + up * y for x, y in q]
    ms = [b, b, b, b, a, b, b, b, b, b]; hy = -.10                             # cushion surface ~10 cm below the hip point
    cs = [sec((0, hy - thick - .03 + (.035 if i > 2 else 0) * (i - 2), z), (0, 1, .0), hw * f, thick * t, bolster * bo) for i, (z, f, t, bo) in enumerate([(-.16, .90, .9, .4), (-.04, .96, 1.0, 1), (.16, 1, 1.05, 1.1), (.31, .98, 1.0, .8), (.36, .93, .55, .2)])]
    _sections(cs, b, mats=ms, mesh=me)
    r = radians(recline); dv = np.array([0, cos(r), -sin(r)]); fw = np.array([0, sin(r), cos(r)]); o = np.array([0, hy - .02, -.13]) - fw * thick * .9
    bs = [sec(o + dv * h, fw, hw * f, thick * t, bolster * bo) for h, f, t, bo in [(0, .86, .85, .3), (.14, .95, 1.05, 1.0), (.34, 1.0, .98, 1.25), (.50, .92, .82, .8), (back, .70, .60, .2)]]
    _sections(bs, b, mats=ms, mesh=me)
    if head:
        c = o + dv * (back + .13) + fw * .045
        hs = []
        for t, f, d in ((-.075, .72, .55), (-.05, 1, 1), (.05, 1, 1), (.082, .70, .55)):
            hs.append([c + dv * t + np.array([1, 0, 0]) * x * .13 * f + fw * z * .048 * d for x, z in ((-1, -.3), (-.82, .8), (-.4, 1.0), (.4, 1.0), (.82, .8), (1, -.3), (.7, -.95), (-.7, -.95))])
        _sections(hs, a, mats=[a, a, a, a, a, b, b, b], mesh=me, crease=60)
        for x in (-.05, .05): tube([o + dv * (back - .02) + fw * .045 + [x, 0, 0], c + [x, 0, 0] - dv * .05], .006, CHROME, 4, caps=False, mesh=me)
    return me.moved(hip)


def bench(w, hip, back=.56, recline=24, cush=.48, thick=.13, heads=3, mats=(SEAT, INTER), n=2):
    """rear bench across the car"""
    me = Mesh(); a, b = mats; hw = w / 2; hy = -.10
    xs = np.array([-1, -.94, -.55, -.12, .12, .55, .94, 1]) * hw
    pad = np.array([0, .85, 1.0, .93, .93, 1.0, .85, 0])
    def face(P, m, flip=False): grid(P, m, flip=flip, mesh=me)
    C = np.array([[[x, hy - thick * .25 + (p - 1) * .06 + dy, z] for x, p in zip(xs, pad)] for z, dy in ((-.14, .02), (.10, .015), (.28, .03), (.335, -.01), (.34, -.12))]); face(C, a, flip=False)
    r = radians(recline); dv = np.array([0, cos(r), -sin(r)]); fw = np.array([0, sin(r), cos(r)]); o = np.array([0, hy - .02, -.14])
    B = np.array([[o + dv * h + fw * ((p - 1) * .05 + d) + [x, 0, 0] for x, p in zip(xs, pad)] for h, d in ((0, 0), (.16, .015), (.38, 0), (back - .02, -.02), (back, -.06), (back, -.12))]); face(B, a, flip=True)
    for i in range(heads):
        x = 0 if heads == 1 else (i / (heads - 1) - .5) * 2 * hw * .56
        me.addm(superbox((0, 0, 0), (.25, .15, .10), a, 8, 4, (.45, .5)).moved(o + dv * (back + .055) + fw * -.04 + [x, 0, 0], rotx(-r)))
    return me.moved(hip)


def steering(r=.182, tilt=24, m=INTER, trim=CHROME, n=16, k=5, flat=True, truck=False):
    """steering wheel, axis = local +Z towards the driver is -Z; returned centred at the origin, already tilted (deg from vertical plane)"""
    me = Mesh(); a = np.arange(n) / n * 2 * pi
    y = r * np.cos(a); y = np.where((y < -.86 * r) & flat, -.86 * r - (y + .86 * r) * .2, y)
    if flat: y = -.93 * r + sabs(r * np.cos(a) + .93 * r, .02 * r) if False else np.maximum(r * np.cos(a), -.90 * r + .10 * r * np.minimum(0, np.cos(a) + .9) * 4)
    P = np.stack([r * np.sin(a), y, 0 * a], 1); tube(P, .0145, m, k, closed=True, mesh=me, up=(0, 0, 1))
    def pad(q, z, d, mat):
        q = np.array(q, float); L = np.c_[q, np.full(len(q), z)]; B = np.c_[q * 1.08, np.full(len(q), z + d)]
        fan(L, mat, me, flip=False); grid(np.stack([np.vstack([L, L[:1]]), np.vstack([B, B[:1]])], 1), mat, flip=False, mesh=me)
    h = r * .36
    pad([(-h, .3 * h), (-.7 * h, .75 * h), (.7 * h, .75 * h), (h, .3 * h), (.8 * h, -.75 * h), (0, -h), (-.8 * h, -.75 * h)][::-1], -.030, .045, m)
    for sx in (-1, 1): box((sx * (h + r) / 2 * .98, .012, -.004), (r - h + .012, .030, .018), m, 0, mesh=me, faces='yYzZ'); box((sx * (h + .028), .014, -.0155), (.036, .018, .006), trim, 0, mesh=me, faces='z')
    if not truck: box((0, -(h + r * .86) / 2, 0), (.045, r * .86 - h * .7, .014), m, 0, mesh=me, faces='xXzZ')
    P_, N, U, M, T = me.arrays()
    return me.moved(R=rotx(radians(-tilt)))


# ================================================================ exterior fittings
def superbox(c, s, m, nu=10, nv=6, e=(.5, .6), cutz=None, back=None, R=None):
    """super-ellipsoid; cutz flattens the rear (local -z) for mirror housings"""
    u = np.linspace(-pi, pi, nu + 1)[:-1]; v = np.linspace(-pi / 2, pi / 2, nv + 1)
    sg = lambda x, p: np.sign(x) * np.abs(x) ** p
    P = np.array([[[sg(cos(b), e[1]) * sg(cos(a), e[0]) * s[0] / 2, sg(sin(b), e[1]) * s[1] / 2, sg(cos(b), e[1]) * sg(sin(a), e[0]) * s[2] / 2] for b in v] for a in u])
    if cutz is not None: P[..., 2] = np.maximum(P[..., 2], cutz)
    me = Mesh(); grid(P, m, closeu=True, flip=True, mesh=me)
    return me.moved(c, R)


def mirror(base, c, size=(.205, .135, .115), m=PAINT, low=DARK, glassm=CHROME, tilt=.0):
    """door mirror for the left side: base = foot on the door, c = centre of the housing"""
    me = Mesh(); sx, sy, sz = size; n = 12
    a = np.arange(n) / n * 2 * pi + pi / n; sg = lambda x, p: np.sign(x) * np.abs(x) ** p
    out = np.stack([sg(np.cos(a), .55) * sx / 2, sg(np.sin(a), .62) * sy / 2], 1); out[:, 0] += np.where(out[:, 1] > 0, .0, -.008)
    out[:, 1] *= np.where(out[:, 0] < 0, .90, 1.0)                               # slimmer towards the car
    S = []
    for z, f, dy in ((-.45, 1.0, 0), (-.05, .99, 0), (.30, .84, -.002), (.50, .50, -.004), (.56, .06, -.006)):
        S.append(np.c_[out * f + [0, dy], np.full(n, z * sz)])
    P = np.array(S)
    P[..., 2] -= np.abs(np.clip(P[..., 0], 0, None)) * .22                         # sweep the outer end back
    N = vnormals(P.reshape(-1, 3), grid(P, 0, closev=True).arrays()[4]).reshape(P.shape)
    lowj = [j for j in range(n) if out[j, 1] + out[(j + 1) % n, 1] < -.05]
    for j in range(n):
        q = [j, (j + 1) % n]; grid(P[:, q], low if j in lowj else m, N[:, q], mesh=me)
    L = P[0] * [.88, .86, 1] + [0, 0, .010]                                       # mirror glass, recessed
    grid(np.stack([P[0], L], 0), DARK, closev=True, flip=True, mesh=me); fan(L, glassm, me, flip=False)
    PP = me.arrays()
    ok = me.moved(c, roty(-.10))
    b = np.array(base, float); e = np.array(c, float) + [-sx * .34, -sy * .40, .012]
    ss = []
    for t, wz, wy in ((0, .075, .030), (.5, .055, .022), (1, .060, .026)):
        p = b * (1 - t) + e * t + [0, -.012 * 4 * t * (1 - t), 0]
        ss.append([p + [0, wy / 2 * y, wz / 2 * z] for y, z in ((1, -.7), (1, .7), (0, 1), (-1, .7), (-1, -.7), (0, -1))])
    _sections(ss, low, mesh=ok, crease=60, caps=False)
    return ok


def handle(P, N, T, m=PAINT, cup=DARK, L=.185, w=.024, h=.030):
    """pull handle at P (on the skin), outward normal N, direction T (along the door)"""
    N, T = unit(np.array(N, float)), unit(np.array(T, float)); U = np.cross(T, N); R = np.stack([T, U if U[1] > 0 else -U, N], 1)
    if np.linalg.det(R) < 0: R[:, 0] *= -1
    me = Mesh()
    q = np.array([(-.5, 0), (-.40, .62), (0, .80), (.40, .62), (.5, 0), (.40, -.62), (0, -.80), (-.40, -.62)]) * [L * .82, .036]
    me.add(np.c_[q, np.full(8, .0022)], [0, 0, 1], [[0, j + 1, j] for j in range(1, 7)][::1], cup)
    P0, N0, U0, M0, T0 = me.arrays(); T0 = T0[:, ::-1]; me = Mesh(); me.add(P0, N0, T0, cup)
    S = []
    for x, z, a in ((-.5, .003, .55), (-.40, .021, .95), (-.12, .029, 1.0), (.14, .029, 1.0), (.42, .021, .95), (.5, .003, .55)):
        S.append([[x * L, w / 2 * a * y, z + dz * .007] for y, dz in ((1, -1), (1, .3), (.55, 1), (-.55, 1), (-1, .3), (-1, -1))])
    grid(np.array(S), m, closev=True, flip=True, mesh=me)
    return me.moved(P, R)


def quad(me, c, ax, ay, m, uv=None, n=None):
    """rectangle with centre c, half vectors ax, ay (ax x ay = normal)"""
    c, ax, ay = [np.array(v, float) for v in (c, ax, ay)]; nn = unit(np.cross(ax, ay)) if n is None else n
    u0, v0, u1, v1 = uv if uv is not None else (0, 0, 0, 0)
    me.add([c - ax - ay, c + ax - ay, c + ax + ay, c - ax + ay], nn, [[0, 1, 2], [0, 2, 3]], m, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]); return me


def plate(c, n, uv, w=.52, h=.114, up=(0, 1, 0), frame=DARK, depth=.012):
    """number plate facing n: frame + decal"""
    n = unit(np.array(n, float)); y = np.array(up, float); y = unit(y - n * (y @ n)); x = np.cross(y, n); R = np.stack([x, y, n], 1)
    me = Mesh(); box((0, 0, 0), (w + .016, h + .016, depth * 2), frame, 0, mesh=me, faces='xXyYZ')
    quad(me, (0, 0, depth + .0025), (w / 2, 0, 0), (0, h / 2, 0), DECAL, uv)
    return me.moved(c, R)
