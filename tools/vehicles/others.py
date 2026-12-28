"""Everything that is not a plain passenger car."""
import bpy  # noqa: F401
from geom import *
import parts as pt, decals, finish
from finish import overlay, rect
from registry import variant
BUILD = {}


def top_y(meshes, x, z):
    """height of the roof at x, z"""
    bv = finish._bvh(meshes, ()); h = bv.ray_cast((float(x), 6., float(z)), (0, -1., 0)); return h[0][1]


def merged(*ms):
    o = Mesh()
    for m in ms: o.addm(m)
    return o


# ================================================================ taxi, police (share the sedan)
def taxi_extra(g, parts, meta):
    B = {'body': g['body']}; z = -.20; y = top_y(B, 0, z); S = Mesh(); w, h, d = .43, .150, .135
    box((0, y + .012, z), (w + .03, .030, d + .02), DARK, .006, mesh=S); T = Mesh(); box((0, 0, 0), (w, h, d), WHITE, .014, mesh=T, faces='xXY', taper=(.94, .62)); a = atan2(d / 2 * .38, h)
    for sg in (1, -1):
        R = roty(0 if sg > 0 else pi) @ rotx(-a); c = R @ np.array([0, 0, 0]) + [0, 0, sg * d / 2 * .81]; m = Mesh(); pt.quad(m, (0, 0, .0), (w / 2 * .955, 0, 0), (0, h / 2 * .98, 0), DECAL + LOCK, decals.uv('taxi')); T.addm(m.moved(c, R))
    S.addm(T.moved((0, y + .027 + h / 2, z))); n = {'roof': S}
    for sd, k in ((1, 'doorL'), (-1, 'doorR')): n[k + '_livery'] = overlay(g[k], rect((.44, .665), .46, .156), DECAL, 'side', decals.uv('taxi'), side=sd)
    n['lod'] = merged(g['lod'], S)
    for sd in (1, -1): overlay(g['lod'], rect((.44, .665), .46, .156), DECAL, 'side', decals.uv('taxi'), side=sd, mesh=n['lod'], off=.004)
    return n


def lightbar(y, z, w=1.16, d=.25, h=.062, centre=True):
    """LED light bar: blue modules on the left, red on the right"""
    S = Mesh(); box((0, y + .030, z), (w - .04, .022, d - .02), DARK, .006, mesh=S)
    for sx in (-1, 1):
        box((sx * .40, y + .010, z), (.05, .035, .16), DARK, 0, mesh=S, faces='xXzZ'); m = SBLUE if sx > 0 else SRED; e = w / 2
        for i in range(3):
            a, b = .115 + (e - .115) * i / 3, .115 + (e - .115) * (i + 1) / 3 - .008; dd = d * (1 - .10 * i); box((sx * (a + b) / 2, y + .041 + h / 2, z - .012 * i), (b - a, h, dd), m, .018, mesh=S, faces='xXYzZ')
    if centre: box((0, y + .041 + h * .44, z), (.215, h * .88, d * .98), DARK, .014, mesh=S, faces='xXYzZ'); [box((x, y + .041 + h * .44, z + d * .49), (.075, h * .42, .006), WHITE, 0, mesh=S, faces='xXyYZ') for x in (-.05, .05)]
    return S, [[.33, y + .07, z], [-.33, y + .07, z]]


def police_extra(g, parts, meta):
    y = top_y({'b': g['body']}, 0, -.28); S, si = lightbar(y, -.28); meta['sirens'] = si; n = {'roof': S}
    BL = [[(2.05, .455), (-2.36, .520), (-2.36, .640), (2.05, .575)], [(2.05, .415), (-2.36, .480), (-2.36, .500), (2.05, .435)]]
    for sd, k in ((1, 'doorL'), (-1, 'doorR')):
        m = n[k + '_livery'] = Mesh(); L = Mesh() if sd > 0 else L
        for q in BL: overlay(g[k], q, PAINT2, 'side', side=sd, mesh=m); overlay(g['body'], q, PAINT2, 'side', side=sd, mesh=L)
        overlay(g[k], rect((.375, .715), .70, .196), DECAL, 'side', decals.uv('police_he'), side=sd, mesh=m); overlay(g['body'], rect((-.640, .735), .60, .170), DECAL, 'side', decals.uv('police_en'), side=sd, mesh=L)
    n['body_livery'] = L
    n['hood_livery'] = overlay(g['hood'], rect((0, 1.52), .88, .246), DECAL, 'top', decals.uv('police_he'), nmin=.5)
    n['trunk_livery'] = overlay(g['trunk'], rect((0, 1.010), .40, .100), DECAL, 'rear', decals.uv('police_he'), nmin=.2)
    for k, src in (('bumperF', 'bumperF'), ('trunk', 'trunk')):                       # official red plate in front of the yellow one
        P, N, U, M, T = g[src].arrays(); i = np.flatnonzero(M == DECAL); m = n.setdefault(k + '_livery', Mesh()); u = decals.uv('plate_police'); q = U[i]; f = (q - q.min(0)) / np.ptp(q, axis=0); mp = np.full(len(P), -1); mp[i] = np.arange(len(i)); t = T[np.isin(T[:, 0], i)]
        m.add(P[i] + N[i] * .003, N[i], mp[t], DECAL + LOCK, np.stack([u[0] + (u[2] - u[0]) * f[:, 0], u[1] + (u[3] - u[1]) * f[:, 1]], 1))
    O = merged(g['lod']); lb = Mesh(); P, N, U, M, T = O.arrays(); u = decals.uv('plate_police'); u0 = decals.uv('plate0')                       # the low-poly plates turn red as well
    i = (M == DECAL) & (np.abs(P[:, 0]) < .30); U[i] = [u[0], u[1]] + (U[i] - [u0[0], u0[1]]) / [u0[2] - u0[0], u0[3] - u0[1]] * [u[2] - u[0], u[3] - u[1]]
    for sx in (-1, 1): box((sx * .29, y + .040, -.28), (.57, .115, .22), SBLUE if sx > 0 else SRED, 0, mesh=lb, faces='xXYzZ')
    O.addm(lb)
    for sd in (1, -1):
        for q in BL[:1]: overlay(g['lod'], q, PAINT2, 'side', side=sd, mesh=O, off=.004, box=((-2, 0, -1.80), (2, 2, 1.75)))
        overlay(g['lod'], rect((.375, .715), .70, .196), DECAL, 'side', decals.uv('police_he'), side=sd, mesh=O, off=.004)
    overlay(g['lod'], rect((0, 1.52), .88, .246), DECAL, 'top', decals.uv('police_he'), mesh=O, off=.004); n['lod'] = O; return n


BUILD['taxi'] = lambda ao=True: variant('sedan', {'class': 'taxi', 'mass': 1500, 'colors': ['#f7f7f4']}, taxi_extra, ao)
BUILD['police'] = lambda ao=True: variant('sedan', {'class': 'police', 'mass': 1590, 'top': 228, 'accel': 7.2, 'colors': ['#f5f6f7'], 'paint2': '#1646a8'}, police_extra, ao)


def _box(n): return lambda ao=True: getattr(__import__('boxcars'), n)(ao)
for _n in ('van', 'sherut', 'bus', 'truck', 'watercannon'): BUILD[_n] = _box(_n)


BUILD['ambulance'] = lambda ao=True: variant('van', {'class': 'ambulance', 'mass': 3150, 'top': 165, 'accel': 12.0, 'colors': ['#fbfbfa'], 'paint2': '#f26a12'}, __import__('boxcars').ambulance_extra, ao)


def _bike(n): return lambda ao=True: __import__('bikes').BIKES[n](ao)
for _n in ('motorbike', 'policebike', 'scooter', 'escooter', 'bicycle'): BUILD[_n] = _bike(_n)
BUILD['heli'] = lambda ao=True: __import__('heli').heli(ao)
BUILD['train_car'] = lambda ao=True: __import__('trains').train_car(ao)
BUILD['train_loco'] = lambda ao=True: __import__('trains').train_loco(ao)
