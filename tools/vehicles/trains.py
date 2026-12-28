"""Double-deck suburban electric train, own design and livery.
train_car = middle car, train_loco = end car with cab and pantograph.  Both consist of a front section (mesh body) and the same rest
(meshes mid, doorsaL ...), joined at z = CUT; the end car re-uses the buffers of the middle car.  Rail top = y 0, standard gauge."""
import bpy  # noqa: F401
from boxy import *

CUT, BOG, HEM = 6.92, 8.90, .42                                                  # joint of the two sections, bogie centre, lower edge
LOW, UPP, MWIN = (1.04, 1.80), (3.06, 3.80), (2.00, 2.80)                        # window rows: lower deck, upper deck, end compartments
F0, F1, F2, FV = .44, 2.50, 1.30, .54                                            # floors: lower deck, upper deck, end compartments, entrance
END, COUP = 12.10, 12.40                                                         # end wall, coupling plane
BORDER = [(10.56, 3.95), (10.45, 3.45), (10.12, 2.75), (9.55, 2.00), (8.75, 1.40), (7.85, 1.05), (CUT, .93)]                       # colour border of the end car, above it a straight cut


def spec(loco):
    sh = dict(zr=[(.3, -END), (4.6, -END)], bowr=[(0, 0), (1.43, 0)], side=[(.30, .045), (.55, .008), (.9, 0), (2.6, 0), (3.1, .018), (3.7, .075), (4.1, .16), (4.4, .26)], roof=[(-12.1, 4.50), (0, 4.50), (12.1, 4.50)], floor=[(0, .28)], crown=.075, rr=[(0, .10)], rt=[(0, .42)], rb=.05)
    k = dict(tol=.007, wtol=.007, wlen=6.0, roof_tol=.006, roof_len=3.5, roof_x=(0, .45, -.45, .85, -.85), lodtol=.03, lodmin=.10, yc=2.1, R=1.4, wb=2 * BOG, ytop=2.6, ncol=9, nrow=3, L0=3.0, LV=1.2, nedge=14, edges=(22, 45), under=HEM + .03, maxlen=4.0, fill=(2.8, 1.6), hem=[(0, HEM)], archF=dict(z=BOG, y=HEM, a=1.92, b=.66, p=7), archR=dict(z=-BOG, y=HEM, a=1.92, b=.66, p=7), arch_rows=(),
             lodrows=(), lodcols=5, lodcrest=(35,), roof_n=4, roof_elev=62, cuts=(CUT,), line_ext=True, line_step=6.0, corner_step=1.6, lodwheels=False, axis=(11.35, -11.35))
    if loco:
        sh.update(zf=[(.25, 12.60), (.55, 12.72), (.95, 12.78), (1.35, 12.74), (1.8, 12.60), (2.2, 12.42), (2.7, 12.13), (3.2, 11.77), (3.7, 11.32), (4.05, 10.85), (4.30, 10.25), (4.5, 9.3), (4.7, 8.0)], bowf=[(0, 0), (.5, .045), (.9, .19), (1.2, .46), (1.43, .92)], wm=[(9.0, 1.43), (10.6, 1.42), (11.8, 1.365), (12.8, 1.25)], rf=[(.3, .24), (2, .28), (3.2, .38), (4.4, .55)])
        k.update(axis=(10.9, -11.35), ncol=15, lines=[BORDER + [(-11.9, .93)]], xlines=[[('t', 0, 10.56), ('t', .4, 10.56), ('t', .8, 10.56), ('t', 1.08, 10.56), ('s', 10.56, 4.10), ('s', 10.56, 3.951)]], line_step=.35, tol=.006, lodcols=6, lodcrest=(40,), lodtol=.04, roof_cuts=(10.56,), roof_classify=lambda P: np.where(P[:, 2] > 10.56, PAINT2, PAINT), maxlen=2.0, roof_len=1.2, roof_n=8)
    else: sh.update(zf=[(.3, END), (4.6, END)], bowf=[(0, 0), (1.43, 0)], wm=[(0, 1.43)], rf=[(0, .10)]); k.update(lines=[[(11.9, .93), (-11.9, .93)]])
    b = np.array(BORDER); bz, by = b[::-1, 0], b[::-1, 1]
    k['classify'] = (lambda P, sd: np.where(P[:, 1] < np.where(P[:, 2] > b[0, 0], 9, np.interp(P[:, 2], bz, by)), PAINT2, PAINT)) if loco else (lambda P, sd: np.where(P[:, 1] < .93, PAINT2, PAINT))
    return dict(k, shape=sh)


def ribbon(n, z0, z1, y, posts=(), **k): return dict(name=n, kind='window', view='s', strip=True, gfill=(9, 2), gd=.5, r=.10, frit=.055, ri=.05, pts=[(z0, y[0]), (z0, y[1]), (z1, y[1]), (z1, y[0])], posts=[(z, .045) for z in posts], **k)


def end_nodes(s):
    """compartment above a bogie of the middle car and the rear end"""
    q = lambda *a: [(s * z, y) for z, y in a]
    return [ribbon('mw%d' % s, 7.42 * s, 11.42 * s, MWIN, [8.75 * s, 10.09 * s]), dict(name='air%d' % s, kind='open', view='s', r=.05, depth=.05, pts=q((8.1, 3.22), (8.1, 3.78), (10.9, 3.78), (10.9, 3.22)), bars=[dict(t=t, h=.055, d=.012, dep=.03, n=2) for t in (.17, .5, .83)]),
            dict(name='end%d' % s, kind='trim', view='f' if s > 0 else 'r', mat=DARK, r=.05, pts=[(-.3, .46), (1.30, .46), (1.30, 3.60), (1.05, 4.10), (-.3, 4.28)])]


def mid_nodes():
    r = [ribbon('low', 4.46, -4.46, LOW, (2.98, 1.49, 0, -1.49, -2.98)), ribbon('upp', 6.76, -6.76, UPP, (5.35, 4.0, 2.65, 1.32, 0, -1.32, -2.65, -4.0, -5.35))]
    for i, z in ((1, 5.55), (2, -5.55)):
        for ab, a, b in (('a', z + .66, z + .003), ('b', z - .003, z - .66)):
            r.append(dict(name=f'leaf{i}{ab}', kind='door', view='s', mesh=f'doors{ab}*', mat=PAINT2, thick=.035, cardm=WHITE, r=.035, pts=[(a, .47), (a, 2.43), (b, 2.43), (b, .47)], kids=[dict(name=f'lw{i}{ab}', kind='window', view='s', r=.07, frit=.022, ri=.05, pts=[(a - .11, 1.12), (a - .11, 2.26), (b + .11, 2.26), (b + .11, 1.12)])]))
    for i, (a, b) in enumerate(((3.9, 1.6), (1.35, -1.35), (-1.6, -3.9))): r.append(dict(name=f'box{i}', kind='shut', view='s', r=.03, mat=PAINT2, lod=False, pts=[(a, .47), (a, .86), (b, .86), (b, .47)]))
    return r


def cab_nodes():
    q = lambda *a: list(a)
    ws = dict(name='ws', kind='window', view='f', centre=True, r=.10, frit=.030, gfill=(.5, .4), pts=[(-.3, 2.05), (.90, 2.05), (1.02, 2.16), (.97, 3.02), (.88, 3.16), (-.3, 3.22)])
    side = dict(name='cabw', kind='window', view='s', r=.07, frit=.022, pts=[(11.42, 2.10), (11.02, 2.92), (10.42, 2.92), (10.42, 2.10)])
    lamp = dict(name='lampF', kind='lamp', curve=[('w', 22, 1.50), ('w', 24, 1.63), ('w', 40, 1.74), ('w', 58, 1.84), ('w', 66, 1.885), ('w', 67, 1.78), ('w', 58, 1.65), ('w', 40, 1.53)], c=(0, 1, 4, 5), lens=HEAD, depth=.07, front=True, meta='headlights', drl=[dict(path=[(.04, .86), (.5, .88), (.96, .90)], w=.05, d=.014, n=8), dict(path=[(.70, .30), (.95, .45)], w=.045, d=.014, m=TAIL, n=4)], mods=[dict(s=.22, t=.42, w=.10, h=.085, yaw=.1), dict(s=.46, t=.42, w=.10, h=.085, yaw=.3)])
    mask = dict(name='mask', kind='trim', mat=DARK, curve=[('f', 0, 1.96), ('f', .60, 1.94), ('w', 40, 1.93), ('w', 60, 1.965), ('s', 11.2, 2.0), ('s', 10.7, 2.02), ('s', 10.26, 2.05), ('s', 10.27, 2.60), ('s', 10.44, 3.05), ('s', 10.80, 3.42), ('f', 1.02, 3.66), ('f', .80, 3.75), ('f', .45, 3.81), ('f', 0, 3.83)], c=(0, 6, 13), kids=[ws, side])
    return [mask, lamp, ribbon('mw1', 7.42, 9.02, MWIN, [8.22]), dict(name='cdoor', kind='shut', view='s', r=.06, mat=PAINT, pts=[(10.02, 1.16), (10.02, 3.10), (9.32, 3.10), (9.32, 1.16)], kids=[dict(name='cdw', kind='window', view='s', r=.07, frit=.025, pts=[(9.91, 2.04), (9.91, 2.84), (9.43, 2.84), (9.43, 2.04)])]),
            dict(name='hatch', kind='shut', view='f', r=.05, mat=PAINT, pts=[(-.3, .60), (.36, .60), (.42, .68), (.42, 1.20), (.36, 1.28), (-.3, 1.28)]), dict(name='air1', kind='open', view='s', r=.05, depth=.05, pts=[(7.5, 3.22), (7.5, 3.78), (9.6, 3.78), (9.6, 3.22)], bars=[dict(t=t, h=.055, d=.012, dep=.03, n=2) for t in (.17, .5, .83)]),
            dict(name='chin', kind='open', view='f', r=.03, pts=[(.55, .60), (1.02, .60), (1.05, .66), (1.05, .74), (.55, .74)], bars=[dict(t=.5)])]


# ------------------------------------------------------------------------------------------------ parts
def extrude(M, O, x0, x1, m, inner=False):
    """plate with outline O (z, y) between x0 and x1 > x0 (outer face, edge, optionally the inner face)"""
    O = np.array(O, float); O = O if poly_area(O) > 0 else O[::-1]; T = tri2(np.stack([O[:, 0], O[:, 1]], 1)); f = np.stack([0 * O[:, 0] + x1, O[:, 1], O[:, 0]], 1); n = np.cross(f[T[0, 1]] - f[T[0, 0]], f[T[0, 2]] - f[T[0, 0]]); T = T if n[0] > 0 else T[:, ::-1]; M.add(f, [1, 0, 0], T, m + LOCK)
    if inner: M.add(f - [x1 - x0, 0, 0], [-1, 0, 0], T[:, ::-1], m + LOCK)
    A = np.vstack([f, f[:1]]); p, n_, u, mm, t = grid(np.stack([A, A - [x1 - x0, 0, 0]], 1), m).arrays(); G = Mesh(); facet(p, t, m, 30, G); G = facing_from(G, f.mean(0) - [(x1 - x0) / 2, 0, 0]); M.addm(G)


def facing_from(G, c):
    P, N, U, M, T = G.arrays(); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); d = P[T].mean(1) - c; d[:, 0] = 0; b = (g * d).sum(1) < 0; T = T.copy(); T[b] = T[b][:, ::-1]; e = P - c; e[:, 0] = 0; N = np.where((N * e).sum(1)[:, None] < 0, -N, N); o = Mesh(); o.add(P, N, T, np.where(M < LOCK, M + LOCK, M), U); return o


def bogie(M, zc):
    """side frames with axle boxes, springs and dampers; the wheels are separate"""
    B = Mesh(); extrude(B, [(1.62, .60), (1.62, .74), (.72, .78), (.50, .60), (-.50, .60), (-.72, .78), (-1.62, .74), (-1.62, .60), (-.78, .60), (-.56, .40), (.56, .40), (.78, .60)], .97, 1.11, DARK)
    for z in (1.2, -1.2):
        box((1.07, .46, z), (.20, .24, .30), DARK, 0, mesh=B, faces='XyYzZ'); revolve([(0, .085), (.03, 0)], METAL, 9, 'x', (1.17, .46, z), mesh=B)
        for d in (-.24, .24): revolve([(.36, .065), (.63, .065)], RUBBER, 6, 'y', (1.05, 0, z + d), mesh=B)
        tube([(1.13, .47, z - np.sign(z) * .16), (1.13, .66, z - np.sign(z) * .52)], .026, METAL, 5, mesh=B)
    revolve([(.60, .19), (.70, .24), (.86, .21)], RUBBER, 10, 'y', (1.02, 0, 0), mesh=B); box((1.12, .50, 0), (.05, .10, .42), METAL, 0, mesh=B, faces='XYzZ')
    M.addm(B.both().moved((0, 0, zc))); [tube([(-.95, .46, zc + z), (.95, .46, zc + z)], .085, METAL, 5, caps=False, mesh=M) for z in (1.2, -1.2)]; box((0, .68, zc), (1.8, .50, .95), DARK, 0, mesh=M, faces='xXzZ')


def railwheel():
    M = Mesh(); revolve([(-.085, .36), (-.085, .485), (-.060, .488), (-.040, .463), (.062, .456), (.0675, .385), (.020, .350), (.012, .185), (.062, .135), (.070, 0)], [DARK, METAL, METAL, METAL, METAL, DARK, DARK, DARK, METAL], 22, 'x', crease=40, mesh=M); return M


def dseat(M, sx, fl, z, d=1, w=.92):
    """double seat against the side wall, d = +1 faces forward"""
    x = sx * (1.33 - w / 2); f = 'x' if sx > 0 else 'X'; box((x, fl + .36, z + d * .02), (w, .14, .44), SEAT, 0, mesh=M, faces='Y' + ('Z' if d > 0 else 'z')); box((x, fl + .74, z - d * .25), (w, .80, .10), SEAT, 0, mesh=M, faces=f + 'YzZ')


def quad4(M, P, n, m):
    """flat quad with a given normal"""
    P = np.array(P, float); T = np.array([[0, 1, 2], [0, 2, 3]]); T = T if np.cross(P[1] - P[0], P[2] - P[0]) @ np.array(n, float) > 0 else T[:, ::-1]; M.add(P, n, T, m + LOCK)


def hpl(M, z0, z1, y, m, up=1, x=1.36): quad4(M, [(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)], (0, up, 0), m)


def wall(M, x0, x1, y0, y1, z, m=WHITE): [quad4(M, [(x0, y0, z + d * .015), (x1, y0, z + d * .015), (x1, y1, z + d * .015), (x0, y1, z + d * .015)], (0, 0, d), m) for d in (1, -1)]


def pit(M, zc, y1=1.07, a=1.90, x=1.40):
    """space for a bogie, closed above"""
    z0, z1 = zc - a, zc + a; quad4(M, [(-x, y1, z0), (x, y1, z0), (x, y1, z1), (-x, y1, z1)], (0, -1, 0), DARK); quad4(M, [(-x, HEM, z0), (x, HEM, z0), (x, y1, z0), (-x, y1, z0)], (0, 0, 1), DARK); quad4(M, [(-x, HEM, z1), (x, HEM, z1), (x, y1, z1), (-x, y1, z1)], (0, 0, -1), DARK)


def tray(c, M, z0, z1, y=HEM + .03):
    B = c.BL[simplify(c.BL, .012, 3.0)]; F = Polygon(np.vstack([B[:, [0, 2]], (B[:, [0, 2]] * [-1, 1])[::-1][1:-1]])).buffer(0).buffer(-.006).intersection(sbox(-3, z0, 3, z1)).difference(unary_union([sbox(-3, z - 1.93, 3, z + 1.93) for z in (BOG, -BOG)]))
    for q in (F.geoms if hasattr(F, 'geoms') else [F]):
        if q.area < .01: continue
        r = ring(q); T = tri2(r); P = np.stack([r[:, 0], 0 * r[:, 0] + y, r[:, 1]], 1); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T[n[:, 1] > 0] = T[n[:, 1] > 0][:, ::-1]; M.add(P, [0, -1, 0], T, DARK + LOCK)


class Coach(Boxy):
    def underbody(s, y0, **k):
        M = s.g['lod']; tray(s, M, -13, 13)
        for z in (BOG, -BOG): pit(M, z); box((0, .55, z), (2.2, .52, 3.2), DARK, 0, mesh=M, faces='xXzZ')


def gangway(M, s, lo=False):
    for i, (w, d) in enumerate(((1.16, .10), (1.10, .20), (1.16, COUP - END)) if not lo else ((1.16, COUP - END),)): box((0, 2.32, s * (END - .02 + d / 2 if lo else END - .02 + d - .05)), (w, 2.16, d + .02 if lo else .10), RUBBER, 0, mesh=M, faces='xXYy' + ('Z' if s > 0 else 'z'))
    if not lo:
        tube([(0, .78, s * (END - .1)), (0, .78, s * (COUP - .02))], .075, DARK, 6, caps=False, mesh=M); box((0, .78, s * (COUP - .08)), (.26, .24, .14), DARK, 0, mesh=M)
        for x in (.62, -.62): tube([(x, .98, s * END), (x, .74, s * (END + .13)), (x * .9, .72, s * (COUP - .01))], .028, RUBBER, 4, caps=False, mesh=M)


def endroom(c, M, s, z1, seats):
    """compartment above the bogie, s = +1 front, -1 rear; z1 = far wall"""
    z0 = CUT; a, b = sorted((s * z0, s * z1)); hpl(M, a, b, F2, INTER); hpl(M, a, b, 3.02, WHITE, -1); wall(M, .42, 1.36, FV, F1, s * (CUT + .02)); wall(M, -1.36, -.42, FV, F1, s * (CUT + .02))
    for i in range(3): z = s * (CUT + .04 + i * .26); y = FV + .19 * (i + 1); quad4(M, [(-.42, y - .19, z), (.42, y - .19, z), (.42, y, z), (-.42, y, z)], (0, 0, -s), WHITE); quad4(M, [(-.42, y, z), (.42, y, z), (.42, y, z + s * .26), (-.42, y, z + s * .26)], (0, 1, 0), INTER)
    z = 8.1
    while z < z1 - .5:
        for sx in (1, -1): dseat(M, sx, F2, s * z, s); seats.append((sx * 1.10, F2 + .45, s * z))
        z += 1.42


def middle(c, M, seats):
    """decks and seats of the shared section"""
    hpl(M, -4.5, 4.5, F0, INTER); hpl(M, -4.5, 4.5, F1 - .05, WHITE, -1); hpl(M, -CUT, CUT, F1, INTER)
    for s in (1, -1):
        a, b = sorted((s * 4.5, s * CUT)); hpl(M, a, b, FV, DARK); hpl(M, a, b, F1 - .05, WHITE, -1); [wall(M, *x, F0, F1, s * 4.5) for x in ((.45, 1.36), (-1.36, -.45))]; quad4(M, [(-1.36, F0, s * 4.5), (1.36, F0, s * 4.5), (1.36, FV, s * 4.5), (-1.36, FV, s * 4.5)], (0, 0, -s), METAL)
        for x in (.62, -.62): tube([(x, FV, s * 5.55), (x, F1 - .05, s * 5.55)], .018, CHROME, 5, caps=False, mesh=M)
        for x in (1, -1): quad4(M, [(x * 1.10, F1, s * CUT), (0, F1, s * CUT), (0, 4.24, s * CUT), (x * 1.10, 4.24, s * CUT)], (0, 0, -s), WHITE)
    hpl(M, -CUT, CUT, 4.24, WHITE, -1, x=1.12)
    for z in np.linspace(-3.6, 3.6, 6):
        for sx in (1, -1): dseat(M, sx, F0, z, 1 if z > 0 else -1); seats.append((sx * 1.10, F0 + .45, z))
    for z in np.linspace(-6.0, 6.0, 9):
        for sx in (1, -1): dseat(M, sx, F1, z, 1 if z > 0 else -1); seats.append((sx * 1.10, F1 + .45, z))


def split(m, z=CUT):
    """triangles in front of / behind the joint"""
    P, N, U, M, T = m.arrays(); k = P[T].mean(1)[:, 2] > z; A, B = Mesh(), Mesh(); A.add(P, N, T[k], M, U) if k.any() else None; B.add(P, N, T[~k], M, U) if (~k).any() else None; return A, B


def acunit(M, z, L=3.0, lo=False):
    box((0, 4.52, z), (1.70, .20, L), WHITE, .05 if not lo else 0, mesh=M, faces='xXYzZ')
    if not lo: [revolve([(0, .34), (.012, .33), (.012, 0)], DARK, 12, 'y', (0, 4.62, z + d), mesh=M) for d in (-L * .3, 0, L * .3)]


def pantograph(M, z=8.6, y=4.50, top=5.55):
    n = np.array
    for sx in (1, -1):
        for d in (.55, -.55): revolve([(0, .05), (.06, .078), (.10, .05), (.14, .078), (.20, .05)], WHITE, 6, 'y', (sx * .55, y - .06, z + d), mesh=M)
        tube([(sx * .55, y + .16, z + .62), (sx * .55, y + .16, z - .62)], .035, METAL, 5, mesh=M)
    for d in (.55, -.55): tube([(.55, y + .16, z + d), (-.55, y + .16, z + d)], .035, METAL, 5, mesh=M)
    k = n([0, y + .62, z - .98]); tube([(0, y + .20, z + .45), k], [.050, .038], METAL, 7, mesh=M); tube([k, (0, top - .09, z + .28)], [.034, .024], METAL, 6, mesh=M); tube([(.10, y + .22, z + .20), k + [.05, -.06, .02]], .016, METAL, 4, mesh=M)
    tube([(0, top - .09, z + .28), (.42, top - .05, z + .28)], .018, METAL, 4, mesh=M); tube([(0, top - .09, z + .28), (-.42, top - .05, z + .28)], .018, METAL, 4, mesh=M)
    for d in (.12, .44): tube([(-.92, top - .14, z + d), (-.72, top - .02, z + d), (.72, top - .02, z + d), (.92, top - .14, z + d)], .022, DARK, 5, mesh=M)
    for x in (.40, -.40): tube([(x, top - .05, z + .12), (x, top - .05, z + .44)], .014, METAL, 4, mesh=M)


def meta_common(c, loco):
    c.meta['wheels'] = [dict(x=sx * .752, y=.46, z=z, r=.46, w=.135, steer=False, drive=loco) for z in (BOG + 1.2, BOG - 1.2, -BOG + 1.2, -BOG - 1.2) for sx in (1, -1)]
    c.meta['doors'] = [dict(x=sx * 1.95, y=0, z=z, side=sd) for z in (5.55, -5.55) for sx, sd in ((1, 'L'), (-1, 'R'))]
    c.meta['exhaust'] = None; c.meta['taillights'] = c.meta.get('taillights', [])


SLIDE = {f'doors{ab}{sd}': dict(slide=[.075 * sx, 0, dz]) for ab, dz in (('a', .64), ('b', -.64)) for sd, sx in (('L', 1), ('R', -1))}
RAIL = dict(gauge=1.435, bogies=[BOG, -BOG], bogieBase=2.4)


def numbers(M, c, z, sg, y=2.44, lo=False):
    P = c.K.one(('s', z, y)); pt.quad(M, P * [sg, 1, 1] + [sg * (.006 if not lo else .02), 0, 0], (0, 0, -.42 * sg), (0, .10, 0), DECAL + LOCK, decals.uv('train_num'))


def build(loco):
    c = Coach(spec(loco)); t = mid_nodes() + end_nodes(-1) + (end_nodes(1) if not loco else cab_nodes()); c.skin(t); c.roofpanel(); g = c.g
    F, D = split(g['body']); GF, GD = split(g['glass']); g['body'], g['mid'], g['glass'], g['mid_glass'] = F, D, GF, GD; return c, t


def linings(c, F, D, z1):
    w = {sd: [n['P'] for n in walk(c.tree[sd]['kids']) if n['kind'] == 'window' and 'P' in n and n['name'] not in ('ws',)] for sd in 'LR'}; dr = {sd: [n['P'] for n in walk(c.tree[sd]['kids']) if n['kind'] == 'door' and 'P' in n] for sd in 'LR'}
    for sd in 'LR':
        b0 = c.g['body']; c.g['body'] = D
        c.lining(4.5, -4.5, F0, F1 - .05, w[sd], sd, mat=WHITE); c.lining(CUT, -CUT, F1, 4.22, w[sd], sd, mat=WHITE); c.lining(-CUT, -END + .05, F2, 3.02, w[sd], sd, mat=WHITE)
        for a, b in ((CUT, 4.5), (-4.5, -CUT)): c.lining(a, b, FV, F1 - .05, dr[sd], sd, mat=WHITE)
        c.g['body'] = F; c.lining(z1, CUT, F2, 3.02, w[sd], sd, mat=WHITE); c.g['body'] = b0


def train_car(ao=True):
    c, t = build(False); g = c.g; F, D = g['body'], g['mid']; S1, S2 = [], []; linings(c, F, D, END - .05)
    middle(c, D, S2); endroom(c, D, -1, END - .05, S2); endroom(c, F, 1, END - .05, S1)
    for M, s in ((F, 1), (D, -1)): bogie(M, s * BOG); pit(M, s * BOG); gangway(M, s); quad4(M, [(-1.36, F2, s * (END - .05)), (1.36, F2, s * (END - .05)), (1.36, 3.02, s * (END - .05)), (-1.36, 3.02, s * (END - .05))], (0, 0, -s), WHITE)
    tray(c, F, CUT, 13); tray(c, D, -13, CUT); acunit(F, 9.5); acunit(D, -9.5)
    for sg in (1, -1): numbers(D, c, -4.0, sg)
    g['wheel'] = railwheel(); meta_common(c, False); c.meta['seats'] = S2 + S1; p = {k: dict(v) for k, v in SLIDE.items()}; p.update({k + '_glass': dict(v, parent=k) for k, v in SLIDE.items()})
    inf = {'mass': 52000, 'top': 160, 'class': 'train_car', 'comy': 1.55, 'colors': ['#eef1f2'], 'paint2': '#0e7f8c', 'cam': dict(dist=24, height=8)}
    def lx(M):
        [gangway(M, s, True) for s in (1, -1)]; [acunit(M, z, lo=True) for z in (9.5, -9.5)]
    return finishbox(c, t, inf, p, lx, ao=ao, extra_meta=dict(coupling=dict(front=COUP, rear=-COUP), rail=RAIL))


def cab_fit(c, F):
    """desk, seat, rear wall, lights, wipers, handrails, coupler cover"""
    K = c.K; z0 = 10.22; hpl(F, 9.15, 11.9, 1.50, DARK, x=1.30); wall(F, -1.36, 1.36, F2, 3.02, z0 - 1.12, INTER); hpl(F, 9.10, 11.2, 3.24, INTER, -1, x=1.20)
    prof = np.array([(11.95, 2.02), (11.42, 2.06), (11.22, 1.98), (11.20, 1.90), (11.45, 1.52)]); xs = [-1.12, -.5, .5, 1.12]; P = np.array([[(a * (1 if j < 1 else 1), y, z - .20 * (abs(a) > .6) * (j in (0, 1))) for a in xs] for j, (z, y) in enumerate(prof)]); q = grid(P, INTER, flip=True); a, b, u, m, t = q.arrays(); facet(a, t, INTER, 35, F)
    for x, nm, w in ((-.32, 'screen', .15), (0, 'cluster', .15), (.32, 'screen2', .15)): n = unit(np.array([0, .35, -1.])); up = unit(np.array([0, 1, .35])); ctr = np.array([x, 2.13, 11.40]); pt.quad(F, ctr + n * .004, (-w, 0, 0), up * .085, DECAL + LOCK, decals.uv(nm)); box(ctr - n * .012, (2 * w + .02, .19, .025), DARK, 0, R=rotx(atan2(.35, 1)), mesh=F, faces='xXyYZ')
    F.addm(pt.seat(w=.50, cush=.48, back=.66, recline=10, hip=(0, 2.02, 10.72))); tube([(0, 1.50, 10.70), (0, 1.86, 10.70)], .06, METAL, 7, caps=False, mesh=F)


def loco_front(g, parts, meta):
    c, t = build(True); F = Mesh(); F.addm(c.g['body']); G = c.g['glass']; K = c.K; S = []; Z1 = 9.10
    linings_front(c, F, Z1); endroom(c, F, 1, Z1, S); bogie(F, BOG); pit(F, BOG); tray(c, F, CUT, 13.5); cab_fit(c, F); pantograph(F)
    b = [K.one(('f', x, 3.50)) for x in (-.40, .40)]; n = normals(c.f, np.array([K.one(('f', 0, 3.50))]))[0]; ctr = K.one(('f', 0, 3.50)); up = unit(np.array([0, n[2], -n[1]])); pt.quad(F, ctr + n * .012, (.50, 0, 0), up * .118, DECAL + LOCK, decals.uv('train_disp')); sign = dict(c=ctr + n * .013, n=n, w=1.0, h=.236)
    for a_, b_ in (((.86, 2.10), (.10, 2.24)), ((-.10, 2.10), (-.86, 2.24))): L = K.cast('f', np.linspace(np.array(a_), np.array(b_), 4)); N = normals(c.f, L); tube(L + N * .016, .012, DARK, 3, mesh=F); m0 = K.one(('f', (a_[0] + b_[0]) / 2 + .1, 1.98)); tube([m0, m0 + [0, .04, .03], L[2] + N[2] * .03], .014, DARK, 3, mesh=F)
    for sg in (1, -1):
        numbers(F, c, 8.6, sg, y=1.82)
        for z in (10.10, 9.24): x = float(K.one(('s', z, 2.0))[0]) + .05; tube([(sg * (x - .05), 1.24, z), (sg * x, 1.28, z), (sg * x, 2.60, z), (sg * (x - .05), 2.64, z)], .016, METAL, 4, caps=False, mesh=F)
        P = K.one(('s', 10.32, 3.18)); box(P * [sg, 1, 1] + [sg * .06, 0, 0], (.16, .09, .14), DARK, 0, mesh=F)                    # rear view camera
        for y in (.62, .90): box((sg * 1.44, y, 9.67) if False else (sg * 1.36, y - .1, 9.67), (.16, .03, .46), DARK, 0, mesh=F, faces='xXyYzZ')
    q = K.one(('f', 0, .92)); pt.quad(F, q + [0, 0, .012], (.21, 0, 0), (0, .05, 0), DECAL + LOCK, decals.uv('train_num')); box((0, .40, 12.45), (1.9, .16, .30), DARK, 0, mesh=F, faces='xXyYZ')
    H = c.meta.get('headlights', []); wh = meta['wheels']; [w.update(drive=True) for w in wh]
    from registry import base_meta
    m = {'body': F, 'glass': G}; c.meta.update(wheels=wh, seats=[(0, 2.02, 10.72)] + [(s['x'], s['y'], s['z']) for s in meta['seats'] if s['z'] < CUT] + S, doors=[dict(d) for d in meta['doors']], exhaust=None)
    old = {k: v for k, v in g.items() if k not in ('body', 'glass', 'lod')}; r = base_meta(c.meta, dict(old, **m), {'mass': 64000, 'top': 160, 'class': 'train_loco', 'comy': 1.6, 'cam': dict(dist=24, height=8), 'colors': meta['colors'], 'paint2': meta['paint2']}); meta.update(r)
    meta['doors'].insert(0, dict(x=1.95, y=0, z=9.67, side='L')); meta['taillights'] = [[p[0] * 1.6, p[1] + .06, p[2] - .3] for p in r['headlights']] if r['headlights'] else []; meta['signs'] = [dict(c=[round(float(v), 3) for v in sign['c']], n=[round(float(v), 3) for v in n], w=1.0, h=.236)]
    meta['coupling'] = dict(front=None, rear=-COUP); meta['panto'] = [0, 5.53, 8.88]
    import finish
    finish.orient(m, wh, verbose=True)
    def lx(M):
        gangway(M, -1, True); acunit(M, -9.5, lo=True); tube([(0, 4.7, 9.05), (0, 5.12, 7.62)], .045, METAL, 3, caps=False, mesh=M); tube([(0, 5.12, 7.62), (0, 5.46, 8.88)], .03, METAL, 3, caps=False, mesh=M); box((0, 5.52, 8.88), (1.7, .04, .36), DARK, 0, mesh=M, faces='xXYyzZ'); pt.quad(M, ctr + n * .04, (.50, 0, 0), up * .118, DECAL + LOCK, decals.uv('train_disp'))
    c.g = defaultdict(Mesh); m['lod'] = c.lod(t, lx); return m


def linings_front(c, F, z1):
    for sd in 'LR':
        w = [n['P'] for n in walk(c.tree[sd]['kids']) if n['kind'] == 'window' and 'P' in n and n['name'] != 'ws']; b0 = c.g['body']; c.g['body'] = F; c.lining(z1, CUT, F2, 3.02, w, sd, mat=WHITE); c.lining(11.7, z1, 1.50, 3.24, w, sd, mat=INTER); c.g['body'] = b0


def train_loco(ao=True):
    from registry import variant
    return variant('train_car', dict(top=160), loco_front, ao)
