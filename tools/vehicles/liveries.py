"""What vehicles of companies carry besides their type: signs, box bodies, tow bed, tipper, refuse body, stickers, roof signs. Everything is an extra of its type (meta.types[t].extras) with a cheap
<name>_far for the far levels; the pictures are the slots of veh_decals.webp that brands.py fills. game/data/liveries.js says who carries what.
Runs on the finished pickles, after build_vehicle.py and before pack_vehicles.py: BALAGAN_VEH_BUILD=<folder> python liveries.py [types]   (python with bpy, for the baked shade; a few seconds)"""
import sys, os, pickle
if os.environ.get('BALAGAN_PYLIB'): sys.path.append(os.environ['BALAGAN_PYLIB'])
import numpy as np
from math import *
from scipy.spatial import cKDTree
from geom import *
import parts as pt, decals, finish
from finish import overlay, rect
BLD = os.environ.get('BALAGAN_VEH_BUILD', '/tmp/claude-0/s/565722510795/scratchpad/veh/build'); uv = decals.uv; D = DECAL + LOCK
MADE = {}


def load(t):
    d = pickle.load(open(f'{BLD}/{t}.pkl', 'rb')); G = {}
    for n, a in d['meshes'].items(): m = Mesh(); P, N, U, M, T = [np.asarray(q) for q in a]; m.add(P, N, T, M, U); G[n] = m
    return d, G


def shade(m, src):
    """a sign on the metal gets the baked shade of the metal under it"""
    P, N, U, M, T = src.arrays(); k = M != DECAL; tree = cKDTree(P[k]); A = U[k][:, 0]; p, n, u, mt, t = m.arrays(); a = A[tree.query(p)[1]]; dc = mt % LOCK == DECAL
    u[dc, 0] = (np.floor(np.clip(np.round(u[dc, 0] * 65535), 0, 65535) / 8) * 8 + np.round(np.clip(a[dc], 0, 1) * 7)) / 65535; u[~dc, 0] = a[~dc]; return m


def both(src, z, y, w, h, slot, mesh, off=.003, nmin=.6, keep=(PAINT, PAINT2, WHITE)):
    for sd in (1, -1): overlay(src, rect((z, y), w, h), DECAL, 'side', uv(slot), side=sd, mesh=mesh, off=off, nmin=nmin, keep=keep)


def far(d, G, name, f): m = f(Mesh()); G[name + '_far'] = m; d['parts'][name + '_far'] = {'optional': True}


def add(d, G, name, m, src=None, parent=None):
    d['parts'][name] = {'optional': True, **({'parent': parent} if parent else {})}; G[name] = m; MADE.setdefault(id(d), []).append(name)
    P, N, U, M, T = m.arrays(); m.M = [np.where(M >= LOCK, M - LOCK, M).astype(np.uint8)]
    if src is not None: shade(m, src)
    else: B = {k: v for k, v in G.items() if k != 'lod' and not k.startswith('wheel') and not d['parts'].get(k, {}).get('optional')}; finish.bake_ao({**B, name: m}, [], n=32, dist=1.1, only=[name])


def van(d, G):
    S = Mesh(); B = G['body']; both(B, -1.36, 1.46, 2.40, .96, 'van', S); overlay(B, rect((0, 1.60), 1.34, .536), DECAL, 'rear', uv('van'), mesh=S, off=.003, nmin=.6); add(d, G, 'sign', S, B)
    far(d, G, 'sign', lambda m: (both(G['lod'], -1.36, 1.46, 2.40, .96, 'van', m, .012), overlay(G['lod'], rect((0, 1.60), 1.34, .536), DECAL, 'rear', uv('van'), mesh=m, off=.012, nmin=.6), shade(m, G['lod']))[-1])


def crate(m, zc, L, y0, H, W, mat, bev=.03):
    box((0, y0 + H / 2, zc), (W, H, L), mat, bev, mesh=m)
def panel(m, x, y, z, w, h, slot):
    """a picture on both sides (x = half width) or, with x = None, on the back at z"""
    if x is None: pt.quad(m, (0, y, z), (-w / 2, 0, 0), (0, h / 2, 0), D, uv(slot))
    else: pt.quad(m, (x, y, z), (0, 0, -w / 2), (0, h / 2, 0), D, uv(slot)); pt.quad(m, (-x, y, z), (0, 0, w / 2), (0, h / 2, 0), D, uv(slot))


def truck(d, G):
    bed = d['meta']['bed']; y, z0, z1, W = bed['y'], bed['z0'], bed['z1'], bed['w']; zc, L = (z0 + z1) / 2, z1 - z0
    # closed box: the metal takes the second colour, the picture covers the whole side
    P, N, U, M, T = G['boxbody'].arrays(); M = M.copy(); k = M[T[:, 0]] != DECAL; X = Mesh(); M[M == WHITE] = PAINT2; X.add(P, N, T[k], M, U); s = Mesh(); panel(s, 1.2135, 2.27, zc - .02, 5.68, 1.997, 'truck'); panel(s, None, 2.74, -4.4615, 2.06, .724, 'truck'); X.addm(s)
    for x in (-.72, .72): tube([(x, 1.28, -4.47), (x, 3.24, -4.47)], .016, METAL + LOCK, 6, mesh=X); [box((x + .09, h, -4.475), (.20, .035, .03), METAL, 0, mesh=X) for h in (1.72, 1.80)]
    G.pop('boxbody'); add(d, G, 'boxbody', X)
    far(d, G, 'boxbody', lambda m: (crate(m, zc - .02, 5.76, 1.17, 2.16, 2.40, PAINT2, 0), panel(m, 1.215, 2.27, zc - .02, 5.68, 1.997, 'truck'), panel(m, None, 2.74, -4.475, 2.06, .724, 'truck'), finish_ao(m, .75))[-1])
    # tow truck: flat bed with rails and winch; 'towed' = a car on it that will not start, in the colour of the cab
    X = Mesh(); f = y + .10; box((0, f - .05, zc - .15), (2.30, .10, L + .50), METAL, .012, mesh=X); [box((sx * 1.13, f + .06, zc - .15), (.05, .14, L + .46), PAINT, .012, mesh=X) for sx in (1, -1)]
    for z in np.arange(z0 + .1, z1 - .2, .42): box((0, f + .006, z), (2.1, .012, .05), DARK, 0, mesh=X, faces='xXYzZ')
    box((0, f + .55, z1 - .16), (2.20, .08, .08), PAINT, .012, mesh=X); [box((sx * 1.06, f + .28, z1 - .16), (.08, .56, .08), PAINT, .012, mesh=X) for sx in (1, -1)]; box((0, f + .16, z1 - .42), (.62, .30, .34), DARK, .03, mesh=X); tube([(-.22, f + .20, z1 - .62), (.22, f + .20, z1 - .62)], .075, METAL + LOCK, 10, mesh=X)
    tube([(0, f + .16, z1 - .66), (0, f + .10, zc + 2.05)], .008, METAL + LOCK, 5, mesh=X); [box((sx * .52, f - .08, z0 - .62), (.42, .05, .75), METAL, .01, R=rotx(-.34), mesh=X) for sx in (1, -1)]
    for sx in (1, -1): box((sx * 1.02, .82, .30), (.30, .50, 1.15), PAINT, .025, mesh=X)
    top = float(G['body'].arrays()[0][:, 1].max()); box((0, top + .055, 2.62), (1.30, .035, .20), DARK, .01, mesh=X); [box((sx * .46, top + .125, 2.62), (.36, .11, .19), IND, .025, mesh=X) for sx in (1, -1)]; panel(X, 1.1735, .82, .30, 1.08, .36, 'car'); s = Mesh()
    for sd, q in ((1, 'doorL'), (-1, 'doorR')): overlay(G[q], rect((2.55, 1.24), .84, .28), DECAL, 'side', uv('car'), side=sd, mesh=s, off=.004, nmin=.6)
    h = load('hatch'); c = Mesh(); P, N, U, M, T = h[1]['lod'].arrays(); c.add(P + [0, f + .015, -1.55], N, T, M, U); add(d, G, 'tow', X); shade(s, G['doorL']); X.addm(s); d['parts']['towed'] = d['parts']['towed_far'] = {'optional': True}; G['towed'] = G['towed_far'] = c
    def tf(m):
        box((0, f - .05, zc - .15), (2.30, .10, L + .50), METAL, 0, mesh=m); [box((sx * 1.13, f + .06, zc - .15), (.05, .14, L + .46), PAINT, 0, mesh=m) for sx in (1, -1)]; [box((sx * 1.02, .82, .30), (.30, .50, 1.15), PAINT, 0, mesh=m) for sx in (1, -1)]; box((0, top + .10, 2.62), (1.28, .13, .20), IND, 0, mesh=m); panel(m, 1.175, .82, .30, 1.08, .36, 'car'); return finish_ao(m, .7)
    far(d, G, 'tow', tf)
    # tipper with earth
    X = Mesh(); H = .92; a = .05; W2 = 2.36; za, zb = z0 + .02, z1 - .10; zm, l = (za + zb) / 2, zb - za
    box((0, y + .05, zm), (W2, .10, l), PAINT2, .012, mesh=X); [box((sx * (W2 / 2 - a / 2), y + H / 2, zm), (a, H, l), PAINT2, .012, mesh=X) for sx in (1, -1)]; box((0, y + H / 2 + .16, zb - a / 2), (W2, H + .32, a), PAINT2, .012, mesh=X); box((0, y + H / 2, za + a / 2), (W2, H, a), PAINT2, .012, mesh=X); box((0, y + H + .34, zb + .28), (W2, .05, .66), PAINT2, .012, mesh=X)
    for z in np.linspace(za + .06, zb - .06, 8): [box((sx * (W2 / 2 + .03), y + H / 2 - .02, z), (.07, H - .02, .09), PAINT2, .012, mesh=X) for sx in (1, -1)]
    [box((sx * (W2 / 2 + .035), y + H - .03, zm), (.08, .08, l), PAINT2, .012, mesh=X) for sx in (1, -1)]; tube([(-.5, y - .10, za - .04), (.5, y - .10, za - .04)], .03, METAL + LOCK, 6, mesh=X)
    r = np.random.default_rng(4); gx, gz = np.linspace(-1.12, 1.12, 11), np.linspace(za + .06, zb - .07, 23); K = np.array([[(x, y + H - .22 + .62 * (1 - (x / 1.2) ** 2) * max(0, 1 - ((z - zm + .15) / (l * .56)) ** 2) ** .8 + r.uniform(-.045, .045), z) for x in gx] for z in gz]); e = Mesh(); grid(K, SEAT + LOCK, flip=True, mesh=e); P, N, U, M, T = e.arrays(); up = N[:, 1].mean() > 0
    if not up: e.T = [T[:, ::-1]]; e.N = [-N]
    X.addm(e); add(d, G, 'tipper', X)
    def pf(m):
        crate(m, zm, l, y, H, W2, PAINT2, 0); box((0, y + H + .16, zb), (W2, .32, .06), PAINT2, 0, mesh=m); box((0, y + H + .34, zb + .28), (W2, .05, .66), PAINT2, 0, mesh=m); [box((sx * (W2 / 2 + .03), y + H / 2, z), (.07, H, .10), PAINT2, 0, mesh=m) for sx in (1, -1) for z in np.linspace(za + .06, zb - .06, 5)]
        k = np.array([[(x, y + H + .02 + .36 * (1 - (x / 1.16) ** 2) * max(0, 1 - ((z - zm) / (l * .5)) ** 2), z) for x in np.linspace(-1.1, 1.1, 5)] for z in np.linspace(za + .06, zb - .06, 7)]); e = Mesh(); grid(k, SEAT + LOCK, flip=True, mesh=e)
        if e.arrays()[1][:, 1].mean() < 0: P, N, U, M, T = e.arrays(); e.T = [T[:, ::-1]]; e.N = [-N]
        m.addm(e); return finish_ao(m, .75)
    far(d, G, 'tipper', pf)
    # refuse truck: rounded box, hopper at the back, steps and handles for the crew
    X = Mesh(); hw, y1 = 1.19, y + 2.10; zf, zr = z1 - .06, z0 + 1.15
    def ring(z, k=0.): b = .26; Q = [(hw, y + .02), (hw, y1 - b - k), (hw - b * .30, y1 - b * .30 - k), (hw - b, y1 - k)]; return [(x, h, z) for x, h in Q] + [(-x, h, z) for x, h in Q[::-1]]
    loft([ring(zf), ring(zr)], PAINT2 + LOCK, closev=False, mesh=X, crease=30); fan(np.array(ring(zf)), PAINT2 + LOCK, X, flip=False)
    for z in np.linspace(zf - .5, zr + .35, 5): box((0, y + 1.02, z), (2 * hw + .05, 2.0, .07), PAINT2, .012, mesh=X, faces='xXzZ')
    B0 = [(.0, y + .02), (.0, y1 - .02), (-.62, y1 - .10), (-1.10, y + 1.18), (-1.28, y + 1.02), (-1.30, y + .10), (-1.02, y - .34), (-.30, y - .40)]                    # outline of the hopper, z counted from zr
    for sx in (1, -1): q = np.array([(sx * (hw - .02), h, zr + z) for z, h in B0]); fan(q if sx < 0 else q[::-1], PAINT2 + LOCK, X, flip=False)
    for i in range(len(B0)):
        (za_, ya_), (zb_, yb_) = B0[i], B0[(i + 1) % len(B0)]; mt = INTER if i == 4 else DARK if i in (3,) else PAINT2; A = np.array([(-hw + .02, ya_, zr + za_), (hw - .02, ya_, zr + za_), (hw - .02, yb_, zr + zb_), (-hw + .02, yb_, zr + zb_)]); n = unit(np.cross(A[1] - A[0], A[3] - A[0])); cn = np.array([0, y + .7, zr - .6]); o = (A.mean(0) - cn) @ n > 0; X.add(A, n if o else -n, [[0, 1, 2], [0, 2, 3]] if o else [[0, 2, 1], [0, 3, 2]], mt + LOCK)
    for sx in (1, -1): tube([(sx * 1.22, y + .25, zr - 1.20), (sx * 1.27, y + .55, zr - 1.16), (sx * 1.27, y + 1.35, zr - .90)], .020, IND + LOCK, 6, mesh=X); box((sx * .95, .62, zr - 1.42), (.46, .05, .34), METAL, .01, mesh=X); box((sx * .85, y1 + .06, zr - .18), (.18, .12, .18), IND, .03, mesh=X)
    box((0, y + .56, zr - 1.36), (1.9, .06, .12), IND, .01, mesh=X); s = Mesh(); panel(s, hw + .0285, y + 1.02, (zf + zr) / 2, 3.30, 1.160, 'truck'); X.addm(s); add(d, G, 'refuse', X)
    def rf(m):
        crate(m, (zf + zr) / 2, zf - zr, y, 2.08, 2 * hw, PAINT2, 0); box((0, y + .75, zr - .62), (2 * hw - .04, 1.95, 1.22), PAINT2, 0, mesh=m); box((0, y + .56, zr - 1.26), (1.9, .80, .06), INTER, 0, mesh=m); panel(m, hw + .012, y + 1.02, (zf + zr) / 2, 3.30, 1.160, 'truck'); return finish_ao(m, .75)
    far(d, G, 'refuse', rf); fire(d, G)


def shutters(m, x, zc, w, y0, y1, n):
    """a roller shutter on the side x (or, with zc = None, on the back at z = x): slats as a saw of flat strips"""
    s = np.sign(x); K = []
    for i in range(n): h = (y1 - y0) / n; K += [(y0 + i * h, .006), (y0 + i * h + h * .16, .026)]
    K.append((y1, .006)); G = np.array([[(x + s * o, y, zc - s * w / 2 * q) if zc is not None else (q * w / 2 * -1, y, x - o) for q in (1, -1)] for y, o in K]); e = Mesh(); grid(G, METAL + LOCK, mesh=e, hard=True); N = e.arrays()[1]
    if (N[:, 0].mean() * s if zc is not None else -N[:, 2].mean()) < 0: e.T = [T[:, ::-1] for T in e.T]; e.N = [-n_ for n_ in e.N]
    m.addm(e)


def fire(d, G):
    """fire engine: red body with three roller shutters on each side, ladders and water cannon on the roof, red lamps"""
    bed = d['meta']['bed']; z0, z1 = bed['z0'] - .06, bed['z1'] - .06; zm, l = (z0 + z1) / 2, z1 - z0; y0, y1, hw = 1.02, 2.70, 1.18; top = float(G['body'].arrays()[0][:, 1].max()); X = Mesh()
    box((0, (y0 + y1) / 2, zm), (2 * hw, y1 - y0, l), PAINT, .03, mesh=X); box((0, y1 + .02, zm), (2 * hw - .14, .04, l - .14), METAL, 0, mesh=X, faces='xXYzZ'); s = Mesh(); panel(s, hw + .003, (y0 + y1) / 2, zm, 5.70, y1 - y0 - .01, 'truck'); panel(s, None, 2.50, z0 - .004, .90, .30, 'car')
    for sd, q in ((1, 'doorL'), (-1, 'doorR')): overlay(G[q], rect((2.55, 1.24), .84, .28), DECAL, 'side', uv('car'), side=sd, mesh=s, off=.004, nmin=.6)
    X.addm(s)
    for sx in (1, -1):
        for k in (-1, 0, 1): shutters(X, sx * (hw + .003), zm + k * 1.803, 1.66, 1.345, 2.21, 11); box((sx * (hw + .034), 1.375, zm + k * 1.803), (.03, .035, .50), DARK, 0, mesh=X, faces='xXyYzZ')
        box((sx * 1.10, y1 - .10, z0 - .02), (.16, .13, .07), SRED, .015, mesh=X); box((sx * .92, .86, zm + .1), (.40, .30, 1.5), PAINT, .02, mesh=X)
    shutters(X, z0 - .004, None, 1.42, 1.24, 2.26, 13); box((0, 1.27, z0 - .035), (.45, .035, .03), DARK, 0, mesh=X)
    for sx in (1, -1): tube([(sx * .20 + .52, y1 + .20, z0 + .25), (sx * .20 + .52, y1 + .20, z1 - .5)], .026, METAL + LOCK, 5, mesh=X)
    for z in np.arange(z0 + .45, z1 - .6, .34): tube([(.32, y1 + .20, z), (.72, y1 + .20, z)], .014, METAL + LOCK, 4, mesh=X, caps=False)
    for z in (z0 + .8, zm, z1 - .9): box((.52, y1 + .10, z), (.50, .12, .05), DARK, 0, mesh=X)
    box((-.52, y1 + .17, zm - .7), (.66, .26, 2.3), PAINT, .02, mesh=X); revolve([(-.05, .16), (.05, .16), (.05, .04), (-.05, .04)], DARK, 12, 'y', (-.40, y1 + .10, z1 - .55), mesh=X); tube([(-.40, y1 + .10, z1 - .55), (-.40, y1 + .34, z1 - .55), (-.40, y1 + .46, z1 + .05)], .045, METAL + LOCK, 7, mesh=X)
    box((0, top + .045, 2.60), (1.50, .035, .24), DARK, .01, mesh=X); [box((sx * .50, top + .120, 2.60), (.46, .13, .23), SRED, .03, mesh=X) for sx in (1, -1)]; box((0, top + .105, 2.60), (.44, .10, .20), WHITE, .02, mesh=X); add(d, G, 'fire', X)
    def ff(m):
        crate(m, zm, l, y0, y1 - y0, 2 * hw, PAINT, 0); panel(m, hw + .012, (y0 + y1) / 2, zm, 5.70, y1 - y0 - .01, 'truck'); box((0, 1.75, z0 - .01), (1.42, 1.02, .03), METAL, 0, mesh=m, faces='xXyYz'); box((.52, y1 + .16, zm), (.46, .10, l - .7), METAL, 0, mesh=m); box((-.52, y1 + .15, zm - .7), (.66, .26, 2.3), PAINT, 0, mesh=m)
        box((0, top + .11, 2.60), (1.46, .15, .22), SRED, 0, mesh=m); return finish_ao(m, .85)
    far(d, G, 'fire', ff)


def finish_ao(m, a):
    """far things: one shade for all sides"""
    P, N, U, M, T = m.arrays(); dc = M % LOCK == DECAL; U[~dc, 0] = a; U[~dc, 1] = 0; U[dc, 0] = (np.floor(np.clip(np.round(U[dc, 0] * 65535), 0, 65535) / 8) * 8 + round(a * 7)) / 65535; return m


def bus(d, G):
    def f(src, m, off, nmin=.6): overlay(src, rect((-.05, .735), 3.25, .65), DECAL, 'side', uv('ad'), side=1, mesh=m, off=off, nmin=nmin); overlay(src, rect((-1.50, .735), 1.62, .324), DECAL, 'side', uv('ad'), side=-1, mesh=m, off=off, nmin=nmin); overlay(src, rect((0, 1.215), 1.62, .324), DECAL, 'rear', uv('ad'), mesh=m, off=off, nmin=nmin); return shade(m, src)
    add(d, G, 'ad', f(G['body'], Mesh(), .004), G['body']); far(d, G, 'ad', lambda m: f(G['lod'], m, .014))


def taxi(d, G):
    def f(src, m, off): both(src, -.62, .690, .570, .190, 'car', m, off); return shade(m, src)
    add(d, G, 'app', f(G['body'], Mesh(), .0035), G['body']); far(d, G, 'app', lambda m: f(G['lod'], m, .006))


def roofbox(m, y, z, w, h, dp, slot, mat=WHITE):
    box((0, y + .012, z), (w + .03, .03, dp + .03), DARK, .006, mesh=m); box((0, y + .025 + h / 2, z), (w, h, dp), mat, .012, mesh=m); [pt.quad(m, (0, y + .025 + h / 2, z + s * (dp / 2 + .002)), (s * w * .47, 0, 0), (0, h * .44, 0), D, uv(slot)) for s in (1, -1)]; return m
def roofy(G, z, x=0.): P = G['body'].arrays()[0]; k = (abs(P[:, 0] - x) < .30) & (abs(P[:, 2] - z) < .25); return float(P[k][:, 1].max())


def hatch(d, G):
    def f(src, m, off, w=.60):
        for sd, k in ((1, 'doorL'), (-1, 'doorR')): overlay(src or G[k], rect((.30, .62), .66, .22), DECAL, 'side', uv('car'), side=sd, mesh=m, off=off, nmin=.6)
        return m
    S = shade(f(None, Mesh(), .0035), G['doorL']); add(d, G, 'share', S, G['doorL']); far(d, G, 'share', lambda m: shade(f(G['lod'], m, .006), G['lod']))
    y = roofy(G, .05); X = roofbox(Mesh(), y, .05, .40, .15, .13, 'sherut'); X.addm(S); add(d, G, 'school', X); shade(X, G['body']) if False else None; far(d, G, 'school', lambda m: (box((0, y + .10, .05), (.40, .16, .13), WHITE, 0, mesh=m), [pt.quad(m, (0, y + .10, .05 + s * .067), (s * .19, 0, 0), (0, .066, 0), D, uv('sherut')) for s in (1, -1)], finish_ao(m, .95), m.addm(G['share_far']))[-1])


def sherut(d, G):
    m = Mesh(); [pt.quad(m, (0, q['c'][1], q['c'][2] + q['n'][2] * .003), (q['n'][2] * .325, 0, 0), (0, .100, 0), D, uv('sherut')) for q in d['meta']['signs']]; add(d, G, 'num', finish_ao(m, .95), G['body'])
    finish_ao(G['num'], .95); far(d, G, 'num', lambda m: ([pt.quad(m, (0, q['c'][1], q['c'][2] + q['n'][2] * .012), (q['n'][2] * .325, 0, 0), (0, .100, 0), D, uv('sherut')) for q in d['meta']['signs']], finish_ao(m, .95))[-1])


def scooter(d, G):
    P, N, U, M, T = G['box'].arrays(); lo, hi = P.min(0), P.max(0); c, s = (lo + hi) / 2, hi - lo; q = M == DECAL; z = [P[q & (abs(N[:, a]) > .8)] for a in (0, 2)]
    def f(m):
        box(c, (s[0] - .02, s[1] - .06, s[2] - .02), PAINT2, 0, mesh=m); k = M[T[:, 0]] == DECAL; m.add(P + N * .004, N, T[k], M, U); return finish_ao(m, .85)
    far(d, G, 'box', f)


def main(types):
    for t in types or ['van', 'truck', 'bus', 'taxi', 'hatch', 'sherut', 'scooter']:
        d, G = load(t); had = set(G)
        for n in [n for n in G if n.endswith('_far')]: del G[n]                          # a second run replaces what the first one made
        globals()[t](d, G); d['meshes'] = {n: m.arrays() for n, m in G.items()}
        for n, a in d['meshes'].items(): a = list(a); a[3] = np.where(a[3] >= LOCK, a[3] - LOCK, a[3]).astype(np.uint8); d['meshes'][n] = tuple(a)
        pickle.dump(d, open(f'{BLD}/{t}.pkl', 'wb')); print(t, {n: len(a[4]) for n, a in d['meshes'].items() if d['parts'].get(n, {}).get('optional')})


if __name__ == '__main__': main(sys.argv[1:])
