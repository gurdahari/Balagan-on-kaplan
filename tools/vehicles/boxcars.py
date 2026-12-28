"""Van family, buses, trucks, trains built with boxy.Boxy."""
from boxy import *


def xz(c, y, z): return float(raycast(c.f, [[0, y, z]], [[1., 0, 0]], 0, 3)[0, 0])


def hinge(c, zh, y=.9, open_=1.15):
    """pivots of front doors hinged at z = zh"""
    x = xz(c, y, zh) - .055; q = {}
    for sd, sg in (('L', 1), ('R', -1)):
        q['door' + sd] = dict(pivot=[sg * x, y, zh], axis=[0, 1, 0], open=-open_ * sg); q['door' + sd + '_glass'] = dict(q['door' + sd], parent='door' + sd)
    return q


# ================================================================ van
VAN = dict(tol=.0028, axis=(.88, -2.0), yc=1.0, wb=3.40, ytop=1.3, ncol=30, nrow=9, under=.24, hem=[(-2.8, .36), (-2.15, .34), (-1.25, .29), (1.25, .29), (2.1, .27), (2.7, .25)], archF=dict(z=1.70, y=.345, a=.425, b=.430), archR=dict(z=-1.70, y=.345, a=.425, b=.430), levels=(.62,),
    shape=dict(zf=[(.20, 2.55), (.40, 2.640), (.60, 2.665), (.80, 2.645), (.96, 2.575), (1.07, 2.44), (1.17, 2.20), (1.27, 1.95), (1.42, 1.735), (1.75, 1.43), (2.05, 1.155), (2.28, .94), (2.5, .72)], bowf=[(0, 0), (.4, .030), (.7, .100), (.9, .185), (1.05, .26)],
        zr=[(.2, -2.70), (.45, -2.765), (1.0, -2.79), (1.8, -2.785), (2.25, -2.75), (2.5, -2.71)], bowr=[(0, 0), (.6, .010), (1.0, .035)], wm=[(-2.8, .985), (-1.7, 1.008), (0, 1.012), (1.2, 1.006), (1.9, .985), (2.7, .93)],
        side=[(.2, .050), (.35, .022), (.6, .004), (.85, 0), (1.15, .010), (1.5, .042), (2.0, .110), (2.3, .160), (2.5, .195)], roof=[(-2.8, 2.415), (-2.0, 2.452), (-.6, 2.462), (.4, 2.440), (.9, 2.400), (1.4, 2.32)], floor=[(0, .20)], crown=.035,
        rf=[(.3, .26), (.9, .27), (1.3, .20), (2.3, .15)], rr=[(.3, .10), (2.4, .085)], rt=[(-2.8, .13), (-1, .15), (1, .17)], rb=.05,
        creases=[dict(y=[(-2.8, 1.035), (0, 1.01), (1.6, .985), (2.4, .95)], a=[(-2.8, .010), (-2.4, .014), (1.3, .014), (2.1, .008), (2.5, 0)], up=.05, dn=.20)], archs=[dict(z=1.70, y=.345, r0=.43, r1=.56, a=.016), dict(z=-1.70, y=.345, r0=.43, r1=.56, a=.016)]))


def van_tree(windows=False):
    lampF = dict(name='lampF', kind='lamp', curve=[('w', 17, .985), ('w', 17.6, .880), ('w', 23, .840), ('w', 30, .850), ('w', 36.5, .930), ('w', 40.5, 1.055), ('w', 38, 1.075), ('w', 28, 1.050)], c=(0, 5), lens=HEAD, depth=.05, front=True, meta='headlights',
        drl=[dict(path=[(.05, .86), (.5, .87), (.93, .88)], w=.055, d=.012), dict(path=[(.05, .86), (.045, .12)], w=.022, d=.012, vert=True, n=4), dict(path=[(.72, .60), (.90, .72)], w=.06, d=.016, m=IND, n=4)], mods=[dict(s=.24, t=.42, w=.066, h=.062, yaw=.15), dict(s=.50, t=.44, w=.066, h=.062, yaw=.30)])
    lampR = dict(name='lampR', kind='lamp', curve=[('r', .838, .76), ('r', .836, 1.20), ('r', .822, 1.62), ('v', 52, 1.63), ('v', 55.0, 1.59), ('v', 56.5, 1.2), ('v', 56.5, .80), ('v', 54.5, .76)], c=(0, 2, 3, 7), lens=TAIL, depth=.035, shrink=.9, meta='taillights',
        drl=[dict(path=[(.5, .56), (.5, .95)], w=.30, d=.012, m=TAIL, vert=True, n=6), dict(path=[(.5, .30), (.5, .47)], w=.30, d=.014, m=IND, vert=True, n=3), dict(path=[(.5, .07), (.5, .22)], w=.30, d=.016, m=WHITE, vert=True, n=3)])
    fw = dict(name='winF', kind='window', view='s', r=.05, frit=.020, pts=[(1.255, 1.235), (1.285, 1.36), (1.225, 1.50), (.74, 2.045), (.62, 2.095), (.245, 2.100), (.235, 1.235)])
    t = [dict(name='bumperF', kind='part', band=('F', 1.90, .10, [(1.9, .655), (2.2, .665), (2.7, .70)]), mesh='bumperF', mat=DARK, kids=[
            dict(name='intake', kind='open', view='f', r=.03, pts=[(-.2, .385), (.50, .385), (.60, .43), (.66, .555), (-.2, .575)], bars=[dict(t=.25, h=.014), dict(t=.5, h=.014), dict(t=.75, h=.014)]),
            dict(name='fog', kind='open', view='f', r=.02, pts=[(.70, .43), (.80, .45), (.80, .56), (.715, .555)], mods=[dict(s=.5, t=.5, w=.055, h=.055, yaw=.35)])]),
        dict(name='grille', kind='open', view='f', r=.025, pts=[(-.2, .800), (.40, .800), (.455, .850), (.435, .955), (.36, .985), (-.2, 1.005)], bars=[dict(t=.22, h=.020), dict(t=.5, h=.020), dict(t=.78, h=.020)]), lampF,
        dict(name='hood', kind='part', view='t', r=.05, mesh='hood', pts=[(-.2, 2.505), (.30, 2.480), (.56, 2.395), (.70, 2.27), (.755, 2.05), (.765, 1.815), (.5, 1.905), (.2, 1.945), (-.2, 1.950)]),
        dict(name='cowl', kind='trim', view='t', r=.0, mat=DARK, pts=[(-.2, 1.950), (.2, 1.945), (.5, 1.905), (.765, 1.815), (.775, 1.72), (.72, 1.685), (.5, 1.745), (.2, 1.785), (-.2, 1.790)]),
        dict(name='ws', kind='window', view='f', centre=True, r=.07, frit=.045, pts=[(-.2, 1.385), (.2, 1.385), (.5, 1.385), (.76, 1.395), (.815, 1.44), (.70, 2.10), (.62, 2.195), (.3, 2.215), (-.2, 2.220)]),
        dict(name='doorF', kind='door', view='s', r=.05, mesh='door*', pts=[(1.165, .335), (1.185, .66), (1.245, .95), (1.325, 1.20), (1.345, 1.38), (1.275, 1.535), (.765, 2.115), (.63, 2.170), (.19, 2.180), (.175, 2.12), (.175, .335)], kids=[fw]),
        dict(name='slide', kind='shut', view='s', side='R', r=.06, pts=[(.115, .335), (.115, 2.185), (-1.055, 2.185), (-1.075, 1.0), (-1.075, .335)], kids=[] if windows else [dict(name='pf1', kind='press', view='s', r=.07, pts=[(-.02, 1.27), (-.02, 2.08), (-.94, 2.08), (-.94, 1.27)])]),
        dict(name='rail', kind='trim', view='s', side='R', r=.0, mat=DARK, pts=[(-1.13, 1.165), (-1.13, 1.200), (-2.45, 1.200), (-2.45, 1.165)]),
        dict(name='flap', kind='shut', view='s', side='L', r=.03, pts=[(-.10, .72), (-.10, .90), (-.30, .90), (-.30, .72)]),
        dict(name='bumperR', kind='part', band=(-1.95, 'R', .10, [(-3, .545), (-2.1, .545)]), mesh='bumperR', mat=DARK, kids=[dict(name='refl', kind='trim', view='r', r=.01, mat=TAIL, pts=[(.62, .44), (.62, .475), (.82, .475), (.82, .44)])]), lampR,
        dict(name='rdoor', kind='shut', split=True, view='r', r=.05, pts=[(-.2, .580), (.780, .580), (.795, .75), (.785, 1.7), (.715, 2.265), (.62, 2.285), (-.2, 2.290)], kids=([dict(name='rwin', kind='window', view='r', r=.05, frit=.03, pts=[(.07, 1.42), (.66, 1.42), (.63, 2.08), (.07, 2.08)])] if windows else []))]
    if not windows: t += [dict(name='pf1', kind='press', side='L', view='s', r=.07, pts=[(-.02, 1.27), (-.02, 2.08), (-.94, 2.08), (-.94, 1.27)]), dict(name='pf2', kind='press', view='s', r=.07, pts=[(-1.22, 1.27), (-1.22, 2.08), (-2.52, 2.065), (-2.52, 1.27)])]
    if windows:
        t[7]['kids'] = [dict(name='sw1', kind='window', view='s', r=.05, frit=.03, pts=[(-.02, 1.30), (-.02, 2.09), (-.96, 2.09), (-.96, 1.30)])]
        t += [dict(name='sw1L', kind='window', side='L', view='s', r=.05, frit=.03, pts=[(-.02, 1.30), (-.02, 2.09), (-.96, 2.09), (-.96, 1.30)]), dict(name='sw2', kind='window', view='s', r=.05, frit=.03, pts=[(-1.24, 1.30), (-1.24, 2.09), (-2.50, 2.075), (-2.50, 1.30)])]
    return t


def van_fit(c, inf, seats=((1, .50), (-1, .50)), wheelstyle='steel', wall=True):
    """plates, handles, mirrors, wipers, cab interior"""
    g = c.g; f = c.f; K = c.K; B = g['body']; hip = (.42, .955, .60)
    for sd, sg in (('L', 1), ('R', -1)):
        P = K.one(('s', .335, 1.075)); H = pt.handle(P, normals(f, P[None])[0], (0, 0, 1), m=DARK); D = Mesh(); D.addm(H)
        D.addm(bigmirror(K.one(('s', 1.22, 1.30)) + [.0, 0, 0], K.one(('s', 1.22, 1.30)) + [.155, .06, .03], (.19, .30, .13), PAINT if inf.get('mirror_paint') else DARK)); g['door' + sd].addm(D if sg > 0 else D.mirrored())
    P = K.one(('s', -.94, 1.075)); B.addm(pt.handle(P, normals(f, P[None])[0], (0, 0, 1), m=DARK).mirrored())
    P = K.one(('r', .10, 1.12)); box(P + [0, 0, -.012], (.05, .20, .03), DARK, .008, mesh=B, faces='xXyYz')
    for sx in (1, -1):
        for y in (.80, 1.45, 2.05): P = K.one(('r', .800 - (.03 if y > 2 else 0), y)); box(P * [sx, 1, 1] + [0, 0, -.006], (.05, .075, .02), DARK, 0, mesh=B, faces='xXyYz')
    P = K.one(('f', 0, .70)); g['hood'] = g['hood']; q = K.one(('f', 0, .685)); g['bumperF'].addm(pt.plate(q + [0, 0, .012], unit(np.array([0, .06, 1.])), decals.uv(inf.get('plate', 'plate2')), depth=.014)); q = K.one(('r', 0, .465)); g['bumperR'].addm(pt.plate(q + [0, 0, -.010], (0, 0, -1), decals.uv(inf.get('plate', 'plate2')), depth=.012))
    # wipers
    for a, b in (((.62, 1.43), (.02, 1.50)), ((-.06, 1.41), (-.62, 1.47))):
        L = K.cast('f', np.linspace(np.array(a), np.array(b), 6)); N = normals(f, L); tube(L + N * .012, .008, DARK, 4, mesh=B); m0 = K.one(('f', (a[0] + b[0]) / 2 + .16, 1.36)); tube([m0 + [0, .01, .0], L[2] + N[2] * .022], .009, DARK, 4, mesh=B)
    st, sm, r = cabin(B, hip, .50, .86, 1.62, dash_h=.83, seats=seats, wall=(.02, 2.05) if wall else None); g['steer'] = st; c.meta['steering'] = sm; c.meta['seats'] = r
    # headlining over the cab
    q = [(1.03, 2.16), (.60, 2.28), (.02, 2.32)] if wall else [(1.03, 2.16), (.60, 2.28), (-1.0, 2.33), (-2.62, 2.28)]; grid(np.array([[(-.74, y - .03, z), (0, y, z), (.74, y - .03, z)] for z, y in q]), INTER + LOCK, flip=True, mesh=B)
    c.housings(); c.underbody(c.k['under'])
    W = pt.alloy(.345, .225, .212, wheelstyle, 26, face=METAL if wheelstyle != 'steel' else METAL); g['wheel'] = W
    c.meta['wheels'] = [dict(x=sx * .860, y=.345, z=z, r=.345, w=.225, steer=z > 0, drive=z > 0) for z in (1.70, -1.70) for sx in (1, -1)]; c.meta['exhaust'] = [-.55, .30, -2.72]; tube([(-.55, .30, -2.3), (-.55, .30, -2.74)], .030, METAL, 7, mesh=B)


def van(ao=True):
    c = Boxy(VAN); tree = van_tree(); c.skin(tree); c.roofpanel(); inf = {'mass': 2150, 'top': 162, 'accel': 13.5, 'class': 'van', 'doorz': [.62], 'comy': .72, 'colors': ['#f2f3f3', '#e9ebec', '#d9dbdc', '#25405e', '#c8ccd0', '#f4c21c'], 'plate': 'plate2'}
    van_fit(c, inf)
    return finishbox(c, tree, inf, van_parts(c), lambda M: lodmirrors(M, c), ao=ao)


def small_seat(M, hip, w=.43, floor=None, back=.62, mats=(SEAT, INTER), rail=True, face=1, n=5):
    """light passenger seat (about 70 triangles): cushion, back rest with rounded top, leg.  face=-1: rear facing"""
    x, y, z = hip; o = Mesh(); a, b = mats; h = w / 2; xs = np.array([-h, -h * .86, 0, h * .86, h]); d = np.array([.028, 0, .010, 0, .028])
    C = np.array([[(u, -.10 - e + dy, v) for u, e in zip(xs, d)] for v, dy in ((-.16, -.02), (.05, 0), (.24, .012), (.30, -.035), (.27, -.10))]); grid(C, a, mesh=o)
    grid(np.array([[(-h, -.128, v), (-h * .9, -.20, v)] for v in (-.16, .27)]), b, flip=False, mesh=o); grid(np.array([[(h, -.128, v), (h * .9, -.20, v)] for v in (-.16, .27)]), b, flip=True, mesh=o)
    dv = np.array([0, cos(.24), -sin(.24)]); fw = np.array([0, sin(.24), cos(.24)]); q = np.array([0, -.13, -.14])
    S = np.array([[q + dv * t + fw * (.045 * f - e * 1.2) + [u * g, 0, 0] for u, e in zip(xs, d)] for t, f, g in ((0, .6, 1), (.20, 1.0, 1), (back * .72, .75, 1), (back, .35, .92), (back + .05, -.35, .78))]); grid(S, a, flip=True, mesh=o)
    K = np.array([[q + dv * t - fw * .045 + [u * g, 0, 0] for u in (-h, h)] for t, g in ((-.05, 1), (back * .7, 1), (back + .05, .78))]); grid(K, b, flip=False, mesh=o)
    for sx in (-1, 1): grid(np.stack([S[:, 0 if sx < 0 else -1], np.array([q + dv * t - fw * .045 + [sx * h * g, 0, 0] for t, g in ((-.02, 1), (.20, 1), (back * .72, 1), (back, .92), (back + .05, .78))])], 1), b, flip=sx > 0, mesh=o)
    if rail: tube([q + dv * (back - .02) - fw * .03 + [sx * h * .7, 0, 0] if e else q + dv * (back + .085) - fw * .02 + [sx * h * .55, 0, 0] for sx, e in ((-1, 1), (-1, 0), (1, 0), (1, 1))], .011, CHROME, 3, caps=False, mesh=o)
    if floor is not None: box((0, (floor - y - .20) / 2, .02), (.06, y - .20 - floor, .22), DARK, 0, mesh=o, faces='xXzZ')
    M.addm(o.moved(hip, None if face > 0 else roty(pi)))


def van_parts(c):
    p = hinge(c, 1.22); p['hood'] = dict(pivot=[0, 1.24, 1.93], axis=[1, 0, 0], open=-.80); p['bumperF'] = dict(pivot=[0, .5, 2.55], axis=[0, 0, 1], mounts=[[.95, .5, 2.1], [-.95, .5, 2.1]]); p['bumperR'] = dict(pivot=[0, .45, -2.70], axis=[0, 0, 1], mounts=[[.95, .45, -2.2], [-.95, .45, -2.2]])
    s = c.meta['steering']; p['steer'] = dict(pivot=[s['x'], s['y'], s['z']], axis=[0, round(sin(radians(s['tilt'])), 4), round(-cos(radians(s['tilt'])), 4)], open=0); return p


def lodmirrors(M, c, y=1.36, z=1.25, x=1.14, plate='plate2'):
    for sx in (1, -1): M.addm(pt.superbox((sx * x, y, z), (.19, .30, .13), DARK, 6, 2, (.6, .6)))
    q = c.K.one(('f', 0, .685)); pt.quad(M, q + [0, 0, .03], (.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv(plate)); q = c.K.one(('r', 0, .465)); pt.quad(M, q + [0, 0, -.03], (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv(plate))


def sherut(ao=True):
    """shared-taxi minibus: 10 seats, blank illuminated roof sign"""
    c = Boxy(VAN); tree = van_tree(True); c.skin(tree); c.roofpanel(); inf = {'mass': 2620, 'top': 158, 'accel': 14.0, 'class': 'minibus', 'doorz': [.62], 'comy': .74, 'colors': ['#f6c21a'], 'plate': 'plate4', 'mirror_paint': False}
    van_fit(c, inf, wall=False, wheelstyle='steel'); B = c.g['body']; fl = .52
    # saloon: floor, side lining below and between the windows, seats
    grid(np.array([[(-.88, fl, z), (.88, fl, z)] for z in (.10, -2.66)]), DARK + LOCK, flip=True, mesh=B)
    for sd in 'LR':
        w = [n['P'] for n in walk(c.tree[sd]['kids']) if n['kind'] == 'window' and 'P' in n and n['name'] not in ('ws', 'winF')]; c.lining(.12, -2.66, fl - .02, 2.24, [], sd) if False else c.lining(.12, -2.66, fl + .02, 2.24, w, sd)
    seats = list(c.meta['seats'])
    for z, xs in ((-.62, (.64, .19, -.62)), (-1.45, (.64, .19, -.62)), (-2.28, (.62, -.62))):
        for x in xs: h = (x, fl + .46, z); small_seat(B, h, .43, fl); seats.append(h)
    c.meta['seats'] = seats; y = float(c.S.roof(.45)) - .01
    # roof sign: blank white faces, the game prints the line number
    S = Mesh(); box((0, y + .03, .45), (.74, .05, .20), DARK, .01, mesh=S); box((0, y + .17, .45), (.70, .24, .15), WHITE, .02, mesh=S, faces='xXYzZ'); B.addm(S)
    K = [c.K.one(('s', -.94, 1.075))]; dz = [.62, -.55]; inf['doorz'] = [.62]
    def lx(M): lodmirrors(M, c, plate='plate4'); box((0, y + .15, .45), (.72, .28, .16), WHITE, 0, mesh=M, faces='xXYzZ')
    sg = [dict(c=[0, round(y + .17, 3), .527], n=[0, 0, 1], w=.62, h=.18), dict(c=[0, round(y + .17, 3), .373], n=[0, 0, -1], w=.62, h=.18)]
    return finishbox(c, tree, inf, van_parts(c), lx, ao=ao, extra_meta={'signs': sg})


# ================================================================ ambulance: the van with raised beacons and livery
def ambulance_extra(g, parts, meta):
    import finish
    from others import lightbar, merged
    from finish import overlay, rect
    y = 2.415; S, si = lightbar(y + .012, .52, 1.36, .30, .085); n = {'roof': S}; r = Mesh()
    for sx in (1, -1): box((sx * .62, 2.440, -2.60), (.30, .085, .12), SBLUE if sx > 0 else SRED, .02, mesh=r, faces='xXYzZ')
    box((0, 2.435, -2.60), (.94, .05, .10), DARK, .01, mesh=r, faces='xXYzZ'); S.addm(r); meta['sirens'] = si + [[.62, 2.45, -2.62], [-.62, 2.45, -2.62]]; B = g['body']; L = n['body_livery'] = Mesh()
    BL = [[(2.8, .760), (-2.9, .790), (-2.9, 1.035), (2.8, 1.005)], [(2.8, .690), (-2.9, .720), (-2.9, .755), (2.8, .725)]]; band = lambda src, sd, m: [overlay(src, q, PAINT2, 'side', side=sd, mesh=m, nmin=.5) for q in BL]
    for sd, k in ((1, 'doorL'), (-1, 'doorR')):
        band(B, sd, L); m = n[k + '_livery'] = Mesh(); band(g[k], sd, m); overlay(B, rect((-1.87, 1.685), 1.18, .284), DECAL, 'side', decals.uv('amb_he'), side=sd, mesh=L, nmin=.8); overlay(B, rect((-.48, 1.150), .72, .131), DECAL, 'side', decals.uv('amb_en'), side=sd, mesh=L, nmin=.8)
        overlay(B, rect((-.48, 1.70), .74, .60), GLASS, 'side', side=sd, mesh=L, nmin=.9); overlay(g[k], rect((.66, 1.12), .17, .17), DECAL, 'side', decals.uv('star'), side=sd, mesh=m, nmin=.8)
    overlay(B, rect((0, 1.72), 1.20, .288), DECAL, 'rear', decals.uv('amb_he'), mesh=L, nmin=.8)
    for x in (-.39, .39): overlay(B, rect((x, .74), .76, .137), DECAL, 'rear', decals.uv('hazard'), mesh=L, nmin=.8)
    overlay(B, [(-1, .93), (1, .93), (1, 1.05), (-1, 1.05)], PAINT2, 'rear', mesh=L, nmin=.8)
    n['hood_livery'] = overlay(g['hood'], rect((0, 2.16), .98, .30), DECAL, 'top', decals.uv('amb_he'), nmin=.4); O = merged(g['lod']); src = g['lod']
    for sd in (1, -1): overlay(src, BL[0], PAINT2, 'side', side=sd, mesh=O, off=.006, nmin=.5); overlay(src, rect((-1.87, 1.685), 1.18, .284), DECAL, 'side', decals.uv('amb_he'), side=sd, mesh=O, off=.006, nmin=.8)
    overlay(src, rect((0, 1.72), 1.20, .288), DECAL, 'rear', decals.uv('amb_he'), mesh=O, off=.006, nmin=.8)
    for sx in (1, -1): box((sx * .36, 2.50, .52), (.68, .13, .28), SBLUE if sx > 0 else SRED, 0, mesh=O, faces='xXYzZ')
    n['lod'] = O; return n


# ================================================================ city bus, 12 m, low floor, electric
BUS = dict(nedge=52, line_step=.10, tol=.004, lodtol=.026, lodmin=.03, axis=(4.55, -5.35), yc=1.45, wb=5.90, R=1.0, ytop=2.0, ncol=36, nrow=8, L0=.62, under=.27, wheel_xi=.70, maxlen=.42, fill=(.42, .32), hem=[(-6.4, .36), (-5, .32), (4.6, .31), (5.7, .33)], archF=dict(z=2.95, y=.478, a=.605, b=.590), archR=dict(z=-2.95, y=.478, a=.605, b=.590), arch_rows=(.05,),
    lines=[[(5.3, .985), (-1.6, .985), (-2.9, 1.10), (-4.2, 1.60), (-5.0, 2.30), (-5.45, 3.00)]], lodrows=(2.52,), lodcols=11, roof_n=22,
    shape=dict(zf=[(.25, 5.54), (.45, 5.61), (.8, 5.655), (1.2, 5.655), (1.7, 5.625), (2.3, 5.545), (2.8, 5.43), (3.1, 5.32), (3.3, 5.22)], bowf=[(0, 0), (.6, .045), (1.0, .15), (1.275, .28)], zr=[(.3, -6.28), (.6, -6.33), (1.4, -6.34), (2.4, -6.31), (3.0, -6.24), (3.3, -6.18)], bowr=[(0, 0), (.8, .018), (1.275, .06)],
        wm=[(-6.3, 1.255), (-5.6, 1.272), (0, 1.275), (4.5, 1.272), (5.6, 1.24)], side=[(.25, .030), (.5, .006), (.9, 0), (1.5, .004), (2.2, .022), (2.8, .055), (3.1, .085), (3.3, .11)], roof=[(-6.3, 3.02), (-5.5, 3.055), (0, 3.065), (4.4, 3.055), (5.2, 3.02), (5.7, 2.95)], floor=[(0, .19)], crown=.040,
        rf=[(.3, .24), (2, .20), (3, .22)], rr=[(.3, .13)], rt=[(0, .19)], rb=.05))


def bus_tree():
    sw = lambda n, z0, z1, side, posts, y0=1.08: dict(name=n, kind='window', view='s', side=side, r=.08, frit=.030, ri=.05, pts=[(z0, y0), (z0, 2.515), (z1, 2.515), (z1, y0)], posts=[(z, .030) for z in posts])
    leaf = lambda n, z0, z1: dict(name=n, kind='window', view='s', side='R', r=.03, frit=.055, ri=.05, mesh=n, pts=[(z0, .370), (z0, 2.560), (z1, 2.560), (z1, .370)])
    lampR = lambda n, y0, y1, drl: dict(name=n, kind='lamp', curve=[('r', 1.02, y0), ('r', 1.02, y1), ('v', 52, y1 + .01), ('v', 58, y1), ('v', 58, y0), ('v', 52, y0 - .01)], c=(0, 1, 3, 4), lens=TAIL, depth=.04, shrink=.9, meta='taillights' if n == 'lampR' else None, drl=drl)
    return [dict(name='ws', kind='window', view='f', centre=True, r=.10, frit=.050, pts=[(-.2, 1.035), (.98, 1.035), (1.105, 1.13), (1.075, 2.40), (1.00, 2.485), (-.2, 2.50)]),
        dict(name='mask', kind='trim', view='f', mat=DARK, r=.06, pts=[(-.2, 2.545), (1.01, 2.525), (1.055, 2.60), (.985, 2.87), (.90, 2.925), (-.2, 2.945)]),
        dict(name='lampF', kind='lamp', curve=[('w', 34, .865), ('w', 33, .735), ('w', 42, .660), ('w', 54, .650), ('w', 63, .720), ('w', 66, .870), ('w', 60, .915), ('w', 46, .885)], c=(0, 5), lens=HEAD, depth=.06, front=True, meta='headlights', drl=[dict(path=[(.06, .88), (.5, .88), (.92, .90)], w=.05, d=.012), dict(path=[(.92, .84), (.90, .30)], w=.03, d=.012, vert=True, n=4), dict(path=[(.66, .16), (.86, .36)], w=.06, d=.018, m=IND, n=4)], mods=[dict(s=.24, t=.44, w=.095, h=.085, yaw=.10), dict(s=.52, t=.42, w=.095, h=.085, yaw=.35)]),
        dict(name='bumperF', kind='part', mesh='bumperF', band=('F', ('w', 71), .1, .585), mat=PAINT2, kids=[dict(name='intake', kind='open', view='f', r=.03, pts=[(-.2, .400), (.62, .400), (.70, .44), (.66, .520), (-.2, .525)], bars=[dict(t=.33), dict(t=.67)])]),
        dict(name='flapF', kind='shut', view='f', r=.03, pts=[(-.2, .64), (.62, .64), (.66, .70), (.70, .955), (-.2, .955)]),
        sw('winL', 5.02, -5.78, 'L', (3.72, 2.42, 1.10, -.22, -1.54, -2.90, -4.35)), sw('winR1', 3.70, .98, 'R', (2.34,)), sw('winR2', -.72, -5.78, 'R', (-1.98, -3.24, -4.50)),
        leaf('door1a', 5.095, 4.480), leaf('door1b', 4.470, 3.855), leaf('door2a', .835, .150), leaf('door2b', .140, -.545),
        dict(name='svc1', kind='shut', view='s', side='L', r=.03, pts=[(1.9, .40), (1.9, .93), (.75, .93), (.75, .40)]), dict(name='svc2', kind='shut', view='s', side='L', r=.03, pts=[(.60, .40), (.60, .93), (-.75, .93), (-.75, .40)]), dict(name='svc3', kind='shut', view='s', r=.03, pts=[(-4.0, .42), (-4.0, .93), (-5.55, .93), (-5.55, .42)]),
        dict(name='bumperR', kind='part', mesh='bumperR', band=(('v', 66), 'R', .1, .600), mat=PAINT2), lampR('lampR', 1.02, 1.36, [dict(path=[(.5, .08), (.5, .92)], w=.36, d=.014, m=TAIL, vert=True, n=5)]), lampR('lampR2', .80, .985, [dict(path=[(.06, .5), (.94, .5)], w=.34, d=.014, m=IND, n=5)]), lampR('lampR3', .64, .775, [dict(path=[(.06, .5), (.94, .5)], w=.34, d=.014, m=WHITE, n=5)]),
        dict(name='engine', kind='shut', view='r', r=.04, pts=[(-.2, .655), (.955, .655), (.955, 1.38), (-.2, 1.38)], kids=[dict(name='vent', kind='open', view='r', r=.02, pts=[(-.2, .74), (.80, .74), (.80, .96), (-.2, .96)], bars=[dict(t=t, h=.022) for t in (.17, .5, .83)])]),
        dict(name='rwin', kind='window', view='r', centre=True, r=.10, frit=.05, pts=[(-.2, 1.545), (.93, 1.545), (.90, 2.36), (-.2, 2.36)]), dict(name='rmask', kind='trim', view='r', mat=DARK, r=.04, pts=[(-.2, 2.50), (.40, 2.50), (.40, 2.80), (-.2, 2.80)])]


def bus(ao=True):
    line = np.array(BUS['lines'][0]); spec = dict(BUS, classify=lambda P, sd: np.where(P[:, 1] < np.interp(-P[:, 2], -line[:, 0], line[:, 1]), PAINT2, PAINT))
    c = Boxy(spec); tree = bus_tree(); c.skin(tree); c.roofpanel(); g = c.g; B = g['body']; K = c.K; fl = .375; fr = .60
    inf = {'mass': 13200, 'top': 82, 'accel': 19, 'class': 'bus', 'doorz': [], 'comy': 1.05, 'colors': ['#f3f5f4', '#e8eef0'], 'paint2': '#0f8a5f', 'plate': 'plate6', 'cam': dict(dist=12.5, height=4.2)}
    # destination displays (blank areas are listed in meta.signs, the decals are a default text)
    def disp(M, tag, x, y, w, h, uvn, face, up=.05):
        P = K.one((tag, x, y)); n = np.array(face, float); ax = np.cross([0, 1, 0], n); pt.quad(M, P + n * .012, ax * w / 2, np.array([0, 1, 0]) * h / 2, DECAL + LOCK, decals.uv(uvn))
    zt = float(c.S.zf(2.73)); a = atan2(.11, .5); up = np.array([0, cos(a), -sin(a)]); ctr = np.array([0, 2.735, zt - .012]); pt.quad(B, ctr + [0, 0, .010], (.88, 0, 0), up * .124, DECAL + LOCK, decals.uv('bus_front')); P = K.one(('r', 0, 2.65)); pt.quad(B, P - [0, 0, .010], (-.23, 0, 0), (0, .115, 0), DECAL + LOCK, decals.uv('bus_num'))
    x = xz(c, 2.68, 2.95); sdm = Mesh(); b = np.array([.055 / .6 * .24, .12, 0]); pt.quad(sdm, (-(x + .006), 2.68, 2.95), (0, 0, .60), (.012, .105, 0), DECAL + LOCK, decals.uv('bus_side')); B.addm(sdm)
    for sd in (1, -1): finish_logo(B, sd)
    # plates, wipers, mirrors
    q = K.one(('f', 0, .60)); g['bumperF'].addm(pt.plate(K.one(('f', 0, .555)) + [0, .02, .014], (0, 0, 1), decals.uv('plate6'), depth=.012)); q = K.one(('r', 0, .52)); g['bumperR'].addm(pt.plate(q - [0, 0, .010], (0, 0, -1), decals.uv('plate6'), depth=.012))
    for a_, b_, s_ in (((.90, 1.13), (.12, 1.22), .45), ((-.10, 1.13), (-.88, 1.22), -.42)): L = K.cast('f', np.linspace(np.array(a_), np.array(b_), 6)); N = normals(c.f, L); tube(L + N * .014, .010, DARK, 4, mesh=B); m0 = K.one(('f', s_, 1.0)); tube([m0, m0 + [0, .03, .02], L[2] + N[2] * .026], .012, DARK, 4, mesh=B)
    ft = K.one(('w', 58, 2.58)); mm = bigmirror(ft, (1.40, 2.02, 5.58), (.22, .40, .13), DARK, arms=((0, .16),)); B.addm(mm.both())
    # interior
    st, sm, r = cabin(B, (.62, 1.16, 4.42), .70, 1.10, 5.44, dash_h=.80, seats=((1, .50),), wheel=True, tilt=58, screen=False, cluster=decals.uv('cluster')); g['steer'] = st; c.meta['steering'] = sm; seats = list(r)
    grid(np.array([[(-1.20, fl, z), (1.20, fl, z)] for z in (5.30, -1.55)]), DARK + LOCK, flip=True, mesh=B); grid(np.array([[(-1.20, fr, z), (1.20, fr, z)] for z in (-1.55, -6.18)]), DARK + LOCK, flip=True, mesh=B); grid(np.array([[(-1.20, fl, -1.55), (1.20, fl, -1.55)], [(-1.20, fr, -1.55), (1.20, fr, -1.55)]]), METAL + LOCK, flip=False, mesh=B)
    box((.62, .54, 4.42), (1.14, .32, 1.10), INTER, .02, mesh=B, faces='xYz'); box((.62, 1.50, 3.845), (1.12, 1.60, .03), INTER, 0, mesh=B, faces='xzZ'); box((.075, 1.30, 4.35), (.03, .60, .95), INTER, 0, mesh=B, faces='xXYz')
    for sx in (1, -1):
        for z in (2.95, -2.95): box((sx * .95, .74, z), (.50, .80, 1.24), INTER, 0, mesh=B, faces='xYzZ' if sx > 0 else 'XYzZ')
    for sd in 'LR':
        w = [n['P'] for n in walk(c.tree[sd]['kids']) if n['kind'] == 'window' and 'P' in n and not n['name'].startswith(('ws', 'rwin'))]
        for z0, z1 in ((3.83, -6.12),): c.lining(z0, z1, fl + .02, 2.72, w, sd, th=.055)
    q = [(-1.02, 2.72), (-.70, 2.86), (0, 2.90), (.70, 2.86), (1.02, 2.72)]; grid(np.array([[(x, y, z) for x, y in q] for z in (5.05, -6.10)]), WHITE + LOCK, flip=False, mesh=B)
    for sx in (1, -1): grid(np.array([[(sx * .60, 2.862, z), (sx * .46, 2.872, z)] for z in (3.7, -5.9)]), INTER + LOCK, flip=sx < 0, mesh=B)
    S = Mesh()
    for z in (1.55, .75, -.05): [small_seat(S, (x, fl + .47, z), .43, fl) for x in (.95, .50)]; seats += [(.95, fl + .47, z), (.50, fl + .47, z)]
    for z in (2.0, 1.25): [small_seat(S, (x, fl + .47, z), .43, fl) for x in (-.95,)]; seats += [(-.95, fl + .47, z)]
    for z in (-1.05, -4.15, -4.90, -5.72):
        for x in ((.95, .50, -.50, -.95) if z < -5.5 or z < -4 else (.95, -.95)): h = (x, (fl if z > -1.5 else fr) + .47, z); small_seat(S, h, .43, fl if z > -1.5 else fr); seats.append(h)
    for z in (-2.62, -3.36): [small_seat(S, (x, 1.14 + .44, z), .43, None) for x in (.96, .52, -.52, -.96)]; seats += [(x, 1.58, z) for x in (.96, .52, -.52, -.96)]
    B.addm(S)
    for x, z in ((-.34, 3.70), (.30, 2.40), (.30, 1.18), (.30, -.42), (-.72, .98), (-.72, -.70), (.28, -1.50), (-.28, -1.50), (.28, -4.45), (-.28, -4.45)): f0 = fl if z > -1.55 else fr; tube([(x, f0, z), (x, 2.86, z)], .017, CHROME, 5, caps=False, mesh=B)
    for x in (.42, -.42): tube([(x, 2.08, 3.6), (x, 2.08, -5.7)], .015, CHROME, 5, caps=False, mesh=B)
    # roof units
    y = 3.05; box((0, y + .11, 1.9), (1.70, .27, 2.60), WHITE, .07, mesh=B, faces='xXYzZ'); box((0, y + .10, -2.6), (1.80, .25, 3.20), WHITE, .07, mesh=B, faces='xXYzZ')
    for z in (-1.75, -2.6, -3.45): revolve([(0, .33), (.012, .32), (.012, 0)], DARK, 14, 'y', (0, y + .225, z), mesh=B)
    c.housings(xi=.70); c.underbody(c.k['under']); g['wheel'] = truckwheel(.478, .275, .286); g['wheelR'] = truckwheel(.478, .275, .286, dual=True, deep=True)
    c.meta['wheels'] = [dict(x=sx * (1.105 if z > 0 else 1.105), y=.478, z=z, r=.478, w=.275, steer=z > 0, drive=z < 0, **({'mesh': 'wheelR'} if z < 0 else {})) for z in (2.95, -2.95) for sx in (1, -1)]; c.meta['seats'] = seats
    c.meta['doors'] = [dict(x=-1.75, y=0, z=4.48, side='R'), dict(x=-1.75, y=0, z=.15, side='R')]; p = {}
    for n, dz in (('door1a', .62), ('door1b', -.62), ('door2a', .69), ('door2b', -.69)): p[n] = dict(slide=[-.075, 0, dz]); p[n + '_glass'] = dict(slide=[-.075, 0, dz], parent=n)
    p['bumperF'] = dict(pivot=[0, .5, 5.5], axis=[0, 0, 1], mounts=[[1.1, .5, 5.2], [-1.1, .5, 5.2]]); p['bumperR'] = dict(pivot=[0, .5, -6.2], axis=[0, 0, 1], mounts=[[1.1, .5, -6.0], [-1.1, .5, -6.0]]); s = sm; p['steer'] = dict(pivot=[s['x'], s['y'], s['z']], axis=[0, round(sin(radians(s['tilt'])), 4), round(-cos(radians(s['tilt'])), 4)], open=0)
    sg = [dict(c=[0, 2.735, round(zt, 3)], n=[0, round(sin(a), 3), round(cos(a), 3)], w=1.76, h=.248), dict(c=[-(x + .010), 2.68, 2.95], n=[-1, 0, 0], w=1.20, h=.21), dict(c=[0, 2.65, round(float(P[2]) - .014, 3)], n=[0, 0, -1], w=.46, h=.23)]
    def lx(M):
        pt.quad(M, ctr + [0, 0, .03], (.88, 0, 0), up * .124, DECAL + LOCK, decals.uv('bus_front')); box((0, y + .11, 1.9), (1.70, .27, 2.60), WHITE, 0, mesh=M, faces='xXYzZ'); box((0, y + .10, -2.6), (1.80, .25, 3.20), WHITE, 0, mesh=M, faces='xXYzZ')
        for sx in (1, -1): M.addm(pt.superbox((sx * 1.40, 2.02, 5.58), (.22, .40, .13), DARK, 6, 2, (.6, .6)))
        q = K.one(('f', 0, .555)); pt.quad(M, q + [0, 0, .04], (.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate6')); q = K.one(('r', 0, .52)); pt.quad(M, q - [0, 0, .04], (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate6'))
    return finishbox(c, tree, inf, p, lx, ao=ao, extra_meta={'signs': sg})


def finish_logo(B, sd):
    """operator name (invented) above the windows"""
    from finish import overlay, rect
    tmp = overlay(B, rect((-2.2 if sd < 0 else 1.0, 2.715), 1.20, .200), DECAL, 'side', decals.uv('bus_logo'), side=sd, nmin=.8); B.addm(tmp)


# ================================================================ truck: cab-over with flatbed; optional stage load / closed box
TRUCK = dict(axis=(2.72, 2.05), yc=1.40, R=.8, wb=4.60, ytop=1.8, ncol=22, nrow=8, under=.60, tol=.0028, hem=[(1.7, .66), (2.6, .60), (3.8, .52)], archF=dict(z=2.30, y=.48, a=.585, b=.560), arch_rows=(.04, .10), levels=(1.02,), lodrows=(1.1, 1.9), lodcols=9, lodtol=.018, wheel_xi=.62, roof_n=6,
    shape=dict(zf=[(.4, 3.63), (.6, 3.685), (.9, 3.705), (1.2, 3.700), (1.45, 3.665), (1.9, 3.545), (2.3, 3.40), (2.55, 3.27), (2.75, 3.13)], bowf=[(0, 0), (.6, .050), (.95, .150), (1.15, .240)], zr=[(.4, 1.755), (2.8, 1.755)], bowr=[(0, 0), (1.2, 0)], wm=[(1.7, 1.105), (2.5, 1.110), (3.2, 1.100), (3.7, 1.050)],
        side=[(.4, .020), (.8, 0), (1.3, .003), (1.7, .026), (2.3, .080), (2.6, .115), (2.8, .14)], roof=[(1.7, 2.655), (2.4, 2.675), (3.0, 2.640), (3.4, 2.56)], floor=[(0, .45)], crown=.045, rf=[(.5, .20), (1.4, .17), (2.4, .17)], rr=[(.5, .06)], rt=[(0, .15)], rb=.05, creases=[dict(y=[(1.7, 1.32), (3.7, 1.32)], a=[(1.7, .012), (3.2, .012), (3.6, 0)], up=.04, dn=.16)]))


def truck_tree():
    fw = dict(name='winF', kind='window', view='s', r=.05, frit=.022, pts=[(3.035, 1.44), (3.050, 1.60), (2.955, 1.86), (2.83, 2.265), (2.76, 2.315), (1.98, 2.325), (1.965, 1.44)])
    return [dict(name='ws', kind='window', view='f', centre=True, r=.09, frit=.045, pts=[(-.2, 1.440), (.80, 1.440), (.935, 1.52), (.875, 2.20), (.80, 2.275), (-.2, 2.290)]),
        dict(name='grille', kind='open', view='f', r=.04, pts=[(-.2, .965), (.60, .965), (.70, 1.03), (.665, 1.235), (.60, 1.275), (-.2, 1.285)], bars=[dict(t=t, h=.030, n=7) for t in (.14, .38, .62, .86)]),
        dict(name='bumperF', kind='part', mesh='bumperF', band=('F', 2.90, .1, [(2.8, .835), (3.8, .850)]), mat=DARK, kids=[
            dict(name='lampF', kind='lamp', curve=[('f', .57, .79), ('f', .555, .64), ('w', 38, .620), ('w', 47, .635), ('w', 50.5, .70), ('w', 49, .795), ('w', 40, .805)], c=(0, 1, 5), lens=HEAD, depth=.05, front=True, meta='headlights', drl=[dict(path=[(.05, .90), (.5, .90), (.93, .90)], w=.05, d=.012), dict(path=[(.70, .22), (.92, .30)], w=.09, d=.016, m=IND, n=4)], mods=[dict(s=.20, t=.45, w=.078, h=.075, yaw=.08), dict(s=.46, t=.45, w=.078, h=.075, yaw=.25)]),
            dict(name='intake', kind='open', view='f', r=.02, pts=[(-.2, .60), (.42, .60), (.46, .64), (.44, .70), (-.2, .70)], bars=[dict(t=.5)])]),
        dict(name='doorF', kind='door', view='s', r=.05, mesh='door*', pts=[(2.895, 1.02), (2.985, 1.10), (3.115, 1.32), (3.125, 1.60), (3.030, 1.88), (2.895, 2.315), (2.81, 2.385), (1.905, 2.400), (1.89, 2.36), (1.89, .985), (2.70, .985)], kids=[fw]),
        dict(name='corner', kind='open', curve=[('w', 57, 1.02), ('w', 57.5, 1.26), ('w', 52, 1.27), ('w', 50, 1.02)], c=(0, 1, 2, 3), depth=.02, bars=[dict(t=t) for t in (.25, .5, .75)])]


def bedframe(M, z0, z1, w, y, axle, frame_y=.92, dark=DARK):
    """ladder frame, tanks, mud guards, rear bar with lamps"""
    for sx in (1, -1): box((sx * .40, frame_y - .06, (z0 + z1) / 2 + .4), (.075, .24, z1 - z0 + .8), dark, 0, mesh=M, faces='xXyzZ')
    for z in np.linspace(z0 + .4, z1 - .3, 5): box((0, frame_y - .06, z), (.74, .14, .08), dark, 0, mesh=M, faces='yzZ')
    revolve([(-.10, .16), (0, .19), (.10, .16)], dark, 10, 'z', (0, axle[1] + .02, axle[0]), mesh=M); tube([(-.80, axle[1], axle[0]), (.80, axle[1], axle[0])], .075, dark, 7, mesh=M)
    # fuel tank left, battery + air tanks right
    box((.86, .66, .72), (.46, .46, .92), METAL, .06, mesh=M); [box((.86, .66, .72 + d), (.475, .475, .035), dark, 0, mesh=M, faces='xXyYzZ') for d in (-.24, .24)]
    box((-.88, .68, 1.02), (.42, .40, .46), dark, .03, mesh=M); [revolve([(0, 0), (.02, .10), (.07, .125), (.55, .125), (.60, .10), (.62, 0)], METAL, 10, 'z', (-.88, yy, .10), mesh=M) for yy in (.80, .55)]
    # side under-run bars
    for sx in (1, -1):
        for yy in (.52, .78): box((sx * (w / 2 - .06), yy, -.62), (.03, .10, 1.30), METAL, 0, mesh=M, faces='xXyYzZ')
        a = np.linspace(-.15, pi + .15, 11); r = axle[2] + .085; pts = np.array([[(sx * (w / 2 - .03), axle[1] + r * sin(t), axle[0] + r * cos(t)), (sx * (w / 2 - .62), axle[1] + r * sin(t), axle[0] + r * cos(t))] for t in a]); grid(pts, dark, flip=sx > 0, mesh=M); grid(pts - [0, .012, 0], dark, flip=sx < 0, mesh=M)
        box((sx * (w / 2 - .32), .42, axle[0] - r - .06), (.56, .56, .02), RUBBER, 0, mesh=M, faces='zZ')
    box((0, .56, z0 + .10), (w - .10, .14, .09), dark, .01, mesh=M, faces='xXyYzZ'); lm = []
    for sx in (1, -1):
        box((sx * .92, .80, z0 + .05), (.50, .17, .08), dark, .01, mesh=M, faces='xXyYzZ')
        for i, m in enumerate((TAIL, IND, WHITE)): box((sx * (1.08 - .155 * i), .80, z0 + .006), (.135, .125, .02), m, .008, mesh=M, faces='xXyYz')
        lm.append((sx * 1.08, .80, z0))
        box((sx * .40, .68, z0 + .16), (.07, .28, .07), dark, 0, mesh=M, faces='xXz')
    return lm


def truck(ao=True):
    c = Boxy(TRUCK); tree = truck_tree(); c.skin(tree); c.roofpanel(); g = c.g; B = g['body']; K = c.K; f = c.f; W = 2.36; z0, z1 = -4.42, 1.52; yb = 1.14
    inf = {'mass': 6900, 'top': 112, 'accel': 24, 'class': 'truck', 'doorz': [2.45], 'comy': .95, 'comz': .1, 'colors': ['#e9e9e6', '#b5402b', '#2f5d8c', '#d8a02c', '#3a4a3c'], 'plate': 'plate3', 'cam': dict(dist=10.0, height=3.6)}
    lm = bedframe(B, z0, z1, W, yb, (-2.30, .48, .48)); c.meta['taillights'] = [np.array(q) for q in lm[:1]]
    # platform: timber deck in a steel frame, head board with rack, drop sides
    box((0, yb - .06, (z0 + z1) / 2), (W, .12, z1 - z0), METAL, .012, mesh=B, faces='xXyzZ')
    n = 9; ws = np.linspace(-W / 2 + .03, W / 2 - .03, n + 1); 
    for i in range(n): a, b = ws[i] + .004, ws[i + 1] - .004; grid(np.array([[(a, yb + .012, z), (b, yb + .012, z)] for z in (z0 + .03, z1 - .03)]), SEAT if False else INTER, flip=False, mesh=B)
    grid(np.array([[(-W / 2 + .03, yb + .002, z), (W / 2 - .03, yb + .002, z)] for z in (z0 + .03, z1 - .03)]), DARK, flip=False, mesh=B)
    def board(M, a, b, h, y, t=.035, ribs=5):
        """profiled aluminium drop side from a to b (x, z)"""
        a, b = np.array(a, float), np.array(b, float); d = unit(np.array([b[0] - a[0], 0, b[1] - a[1]])); L = np.hypot(*(b - a)); nn = np.array([d[2], 0, -d[0]]); R = np.stack([nn, [0, 1, 0], d], 1); o = Mesh(); q = []
        for i in range(ribs): y0, y1 = h * i / ribs, h * (i + 1) / ribs; q += [(t / 2, y0 + .006), (t / 2, y1 - .012), (t / 2 - .008, y1 - .006)]
        q = np.array(q + [(t / 2 - .008, h), (-t / 2, h), (-t / 2, 0), (t / 2 - .008, 0)]); S = np.array([[(x, yy, z) for x, yy in q] for z in (0, L)]); loft(S, PAINT2, closev=True, caps=(True, True), mesh=o, crease=20, flip=True); M.addm(o.moved((a[0], y, a[1]), R))
    hs = .40
    for sx in (1, -1):
        zs = [z0 + .03, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, z1 - .05]; X = sx * (W / 2 - .018)
        for i in (0, 2): board(B, (X, zs[i] if sx > 0 else zs[i + 1]), (X, zs[i + 1] if sx > 0 else zs[i]), hs, yb + .01)
        for z in (z0 + .03, (z0 + z1) / 2, z1 - .03): box((X, yb + hs / 2, z), (.06, hs + .06, .06), DARK, 0, mesh=B, faces='xXYzZ')
        for z in np.linspace(z0 + .5, z1 - .5, 5): box((sx * (W / 2 + .004), yb - .02, z), (.02, .10, .05), DARK, 0, mesh=B, faces='xXyYzZ')
    board(B, (-(W / 2 - .05), z0 + .015), (W / 2 - .05, z0 + .015), hs, yb + .01); box((0, yb + .42, z1 - .02), (W, .86, .05), PAINT2, .008, mesh=B)
    for x in (-1.13, -.4, .4, 1.13): box((x, yb + .75, z1 - .02), (.05, 1.52, .06), DARK, 0, mesh=B, faces='xXYzZ')
    for yy in (yb + 1.15, yb + 1.50): box((0, yy, z1 - .02), (W, .05, .05), DARK, 0, mesh=B, faces='xXyYzZ')
    # cab details
    for sd, sg in (('L', 1), ('R', -1)):
        P = K.one(('s', 2.02, 1.30)); D = Mesh(); D.addm(pt.handle(P, normals(f, P[None])[0], (0, 0, 1), m=DARK)); ft = K.one(('s', 2.98, 2.10)); D.addm(bigmirror(ft, (1.36, 1.92, 3.10), (.21, .42, .13), DARK, arms=((0, .16), (-.05, -.16)))); g['door' + sd].addm(D if sg > 0 else D.mirrored())
        for yy, dx in ((.86, 0), (.56, .04)): box((sg * (.985 + dx), yy, 2.80 if False else 1.93), (.20, .035, .26), DARK, .008, mesh=B)
    q = K.one(('f', 0, .775)); g['bumperF'].addm(pt.plate(q + [0, 0, .012], (0, 0, 1), decals.uv('plate3'), depth=.012)); box((0, .66, z0 + .03), (.56, .14, .02), DARK, 0, mesh=B, faces='z'); pt.quad(B, (0, .66, z0 + .015), (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate3'))
    for a, b, s_ in (((.80, 1.53), (.06, 1.60), .40), ((-.06, 1.53), (-.80, 1.60), -.40)): L = K.cast('f', np.linspace(np.array(a), np.array(b), 6)); N = normals(f, L); tube(L + N * .013, .010, DARK, 4, mesh=B); m0 = K.one(('f', s_, 1.40)); tube([m0, m0 + [0, .03, .02], L[2] + N[2] * .024], .011, DARK, 4, mesh=B)
    for x in (-.62, 0, .62): P = c.T.to3(np.array([[x, -3.02]])); box(P[0] + [0, .012, 0], (.12, .035, .07), IND, .01, mesh=B, faces='xXYzZ')
    st, sm, r = cabin(B, (.60, 1.52, 2.36), 1.03, .98, 3.40, dash_h=.80, seats=((1, .52), (-1, .52)), wall=(1.83, 2.52), tilt=50); g['steer'] = st; c.meta['steering'] = sm; c.meta['seats'] = r
    grid(np.array([[(-.85, 2.56, z), (0, 2.60, z), (.85, 2.56, z)] for z in (3.05, 1.80)]), INTER + LOCK, flip=True, mesh=B); c.housings(xi=.62); c.underbody(.62)
    g['wheel'] = truckwheel(.48, .285, .286); g['wheelR'] = truckwheel(.48, .285, .286, dual=True, deep=True); c.meta['wheels'] = [dict(x=sx * (.965 if z > 0 else 1.000), y=.48, z=z, r=.48, w=.285, steer=z > 0, drive=z < 0, **({'mesh': 'wheelR'} if z < 0 else {})) for z in (2.30, -2.30) for sx in (1, -1)]; c.meta['exhaust'] = [-.55, .45, 1.30]
    tube([(-.50, .56, 1.75), (-.55, .47, 1.45), (-.75, .47, 1.30)], .05, METAL, 7, mesh=B)
    # ---- optional loads
    S = g['load'] = stage_load(yb + .014, z0, z1, W); X = g['boxbody'] = Mesh(); H = 2.18; zc, L = (z0 + z1) / 2 - .02, z1 - z0 - .06; box((0, yb + .02 + H / 2, zc), (W + .06, H, L), WHITE, .035, mesh=X); 
    for sx in (1, -1):
        for yy in (yb + .06, yb + H - .02): box((sx * (W / 2 + .032), yy, zc), (.02, .09, L - .02), METAL, 0, mesh=X, faces='xXyY')
        pt.quad(X, (sx * (W / 2 + .036), yb + 1.18, zc), (0, 0, -sx * 1.95), (0, .46, 0), DECAL + LOCK, decals.uv('truck'))
    for sx in (1, -1):
        box((sx * .60, yb + H / 2 + .02, zc - L / 2 - .006), (1.14, H - .14, .02), WHITE, .004, mesh=X, faces='xXyYz')
        for x in (.18, 1.02): tube([(sx * x, yb + .10, zc - L / 2 - .035), (sx * x, yb + H - .05, zc - L / 2 - .035)], .016, METAL, 5, mesh=X)
        box((sx * .18, yb + .75, zc - L / 2 - .045), (.04, .05, .06), DARK, 0, mesh=X)
    p = hinge(c, 3.02, 1.2, 1.2); s = sm; p['steer'] = dict(pivot=[s['x'], s['y'], s['z']], axis=[0, round(sin(radians(s['tilt'])), 4), round(-cos(radians(s['tilt'])), 4)], open=0); p['bumperF'] = dict(pivot=[0, .7, 3.5], axis=[0, 0, 1], mounts=[[1.0, .7, 3.0], [-1.0, .7, 3.0]]); p['load'] = dict(optional=True); p['boxbody'] = dict(optional=True)
    def lx(M):
        box((0, yb - .06, (z0 + z1) / 2), (W, .14, z1 - z0), METAL, 0, mesh=M, faces='xXyYzZ'); box((0, .82, (z0 + z1) / 2), (.90, .30, z1 - z0 + .4), DARK, 0, mesh=M, faces='xXyzZ'); box((.86, .66, .72), (.46, .46, .92), METAL, 0, mesh=M, faces='xXyzZ'); box((-.88, .66, .75), (.42, .42, 1.10), DARK, 0, mesh=M, faces='xXyzZ')
        for sx in (1, -1):
            box((sx * (W / 2 - .018), yb + .21, (z0 + z1) / 2), (.04, .42, z1 - z0), PAINT2, 0, mesh=M, faces='xXYzZ'); box((sx * 1.0, .80, z0 + .01), (.40, .13, .03), TAIL, 0, mesh=M, faces='xXyYz'); M.addm(pt.superbox((sx * 1.36, 1.92, 3.10), (.21, .42, .13), DARK, 6, 2, (.6, .6)))
        box((0, yb + .21, z0 + .015), (W - .08, .42, .04), PAINT2, 0, mesh=M, faces='zZY'); box((0, yb + .42, z1 - .02), (W, .86, .05), PAINT2, 0, mesh=M, faces='xXYzZ'); grid(np.array([[(-W / 2, yb + .014, z), (W / 2, yb + .014, z)] for z in (z0, z1)]), INTER + LOCK, flip=False, mesh=M)
        q = K.one(('f', 0, .775)); pt.quad(M, q + [0, 0, .03], (.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate3')); pt.quad(M, (0, .66, z0 - .01), (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate3'))
    out = finishbox(c, tree, inf, p, lx, ao=ao, extra_meta={'bed': dict(y=round(yb + .014, 3), z0=round(z0 + .06, 3), z1=round(z1 - .08, 3), w=round(W - .10, 3))}); return out


def stage_load(y, z0, z1, W):
    """sound system for a demonstration: two speaker towers, sub-woofers, generator, mixing table, rail"""
    M = Mesh(); uv_ = decals.uv('speaker')
    def cab(c, s, faces='z', m=DARK):
        box(c, s, m, .015, mesh=M)
        for fc in faces:
            sg = 1 if fc.isupper() else -1; k = fc.lower(); w = min(s[1], s[2] if k == 'x' else s[0]) * .44; n = max(1, int(round((s[2] if k == 'x' else s[0]) / (2.15 * w))))
            for i in range(n):
                o = ((i + .5) / n - .5) * (s[2] if k == 'x' else s[0])
                if k == 'x': pt.quad(M, (c[0] + sg * (s[0] / 2 + .003), c[1], c[2] + o), (0, 0, -sg * w), (0, w, 0), DECAL + LOCK, uv_)
                else: pt.quad(M, (c[0] + o, c[1], c[2] + sg * (s[2] / 2 + .003)), (sg * w, 0, 0), (0, w, 0), DECAL + LOCK, uv_)
    for sx in (1, -1):
        cab((sx * .72, y + .29, z0 + .50), (.86, .56, .70), 'z'); cab((sx * .72, y + .86, z0 + .50), (.86, .56, .70), 'z')
        for i in range(3): cab((sx * .74, y + 1.33 + .37 * i, z0 + .46 + .02 * i), (.72, .35, .50), 'z')
        cab((sx * .80, y + .29, z0 + 1.45), (.62, .56, .86), 'X' if sx > 0 else 'x'); cab((sx * .80, y + .79, z0 + 1.45), (.56, .42, .70), 'X' if sx > 0 else 'x')
    box((0, y + .42, z1 - .75), (1.30, .80, .78), PAINT2, .05, mesh=M); box((0, y + .84, z1 - .75), (.95, .05, .5), DARK, 0, mesh=M, faces='xXYzZ'); tube([(.45, y + .82, z1 - .60), (.45, y + 1.02, z1 - .60)], .03, METAL, 6, mesh=M)      # generator
    box((0, y + .78, z0 + 2.55), (1.40, .05, .62), DARK, .01, mesh=M); [box((x, y + .39, z0 + 2.55), (.04, .76, .50), DARK, 0, mesh=M, faces='xXzZ') for x in (-.62, .62)]; box((.10, y + .84, z0 + 2.55), (.80, .07, .44), INTER, .01, mesh=M); box((-.48, y + .92, z0 + 2.60), (.34, .22, .02), INTER, 0, R=rotx(-.25), mesh=M)      # mixing desk
    for sx in (1, -1):                                                           # hand rail around the free part
        X = sx * (W / 2 - .10); z = [z0 + 2.05, (z0 + z1) / 2 + .35, z1 - .30]
        for a in z: tube([(X, y, a), (X, y + 1.05, a)], .021, METAL, 6, mesh=M)
        for h in (.55, 1.05): tube([(X, y + h, z[0]), (X, y + h, z[-1])], .019, METAL, 6, mesh=M)
    return M


# ================================================================ water cannon: armoured police truck, turret on the roof
def facets(pts, r=.035, step=.012):
    """polyline -> densely sampled curve with small rounded corners (flat armour plates with soft edges)"""
    P = np.array(pts, float); q = resample(P, step=step); k = max(1, int(round(r / step))); w = np.hanning(2 * k + 3)[1:-1]; w /= w.sum(); e = np.vstack([q[0] * 2 - q[1:k + 1][::-1], q, q[-1] * 2 - q[-k - 1:-1][::-1]]); return np.stack([np.convolve(e[:, i], w, 'valid') for i in range(2)], 1)


def fpts(pts, r=.035):
    q = facets(pts, r); o = np.argsort(q[:, 0]); q = q[o]; k = np.concatenate([[True], np.diff(q[:, 0]) > 2e-3]); return [tuple(a) for a in q[k]]


WC = dict(axis=(2.70, -3.55), yc=1.75, R=1.0, wb=4.80, ytop=2.3, ncol=30, nrow=9, L0=.55, tol=.004, maxlen=.42, fill=(.34, .28), under=.72, wheel_xi=.66, hem=[(-4.6, .86), (-3.4, .80), (3.2, .78), (4.4, .74)], archF=dict(z=2.40, y=.60, a=.735, b=.700, p=2.6), archR=dict(z=-2.40, y=.60, a=.735, b=.700, p=2.6), arch_rows=(.05,), levels=(1.46, 1.54), lodrows=(1.5, 2.45), lodcols=11, lodtol=.026, lodmin=.03, roof_n=14,
    shape=dict(zf=fpts([(.5, 4.02), (.95, 4.22), (1.62, 4.20), (1.82, 4.08), (2.62, 3.62), (3.02, 3.32), (3.5, 2.9)]), bowf=[(0, 0), (.5, .03), (.9, .12), (1.27, .26)], zr=fpts([(.5, -4.42), (.9, -4.52), (2.5, -4.50), (3.1, -4.34), (3.4, -4.2)]), bowr=[(0, 0), (1.3, .02)],
        wm=[(-4.5, 1.255), (-3, 1.27), (2.6, 1.27), (3.4, 1.255), (4.2, 1.21)], side=fpts([(.5, .10), (.95, .012), (1.50, 0), (2.2, .055), (3.0, .20), (3.4, .29)]), roof=fpts([(-4.5, 2.98), (-3.6, 3.02), (.9, 3.02), (1.7, 3.02), (3.0, 2.98), (3.5, 2.90)], .1), floor=[(0, .55)], crown=.012, rf=[(1, .12)], rr=[(1, .07)], rt=[(0, .065)], rb=.05, p=2.1))


def wc_tree():
    sw = lambda n, z0, z1, side='B', y0=1.88, y1=2.52: dict(name=n, kind='window', view='s', side=side, r=.04, frit=.050, ri=.03, off=-.012, pts=[(z0, y0), (z0 - .03, y1), (z1, y1), (z1, y0)])
    lock = lambda n, z0, z1, y0=.96, y1=1.86, side='B': dict(name=n, kind='shut', view='s', side=side, r=.03, pts=[(z0, y0), (z0, y1), (z1, y1), (z1, y0)])
    return [dict(name='ws', kind='window', view='f', centre=True, r=.05, frit=.060, off=-.012, pts=[(-.2, 1.935), (.93, 1.935), (1.03, 2.00), (.965, 2.56), (.90, 2.64), (-.2, 2.645)]),
        dict(name='grille', kind='open', view='f', r=.03, pts=[(-.2, 1.23), (.50, 1.23), (.56, 1.29), (.53, 1.55), (.47, 1.60), (-.2, 1.60)], bars=[dict(t=t, h=.032) for t in (.12, .31, .5, .69, .88)]),
        dict(name='bumperF', kind='part', mesh='bumperF', band=('F', 3.02, .1, 1.075), mat=DARK, kids=[
            dict(name='lampF', kind='lamp', curve=[('f', .66, 1.00), ('f', .66, .84), ('f', 1.02, .84), ('f', 1.06, .88), ('f', 1.06, 1.00)], c=(0, 1, 2, 3, 4), lens=HEAD, depth=.05, front=True, meta='headlights', mods=[dict(s=.27, t=.5, w=.105, h=.105, yaw=.0), dict(s=.62, t=.5, w=.105, h=.105, yaw=.1)], drl=[dict(path=[(.86, .2), (.86, .8)], w=.05, d=.014, m=IND, vert=True, n=3)])]),
        dict(name='doorF', kind='door', view='s', r=.05, mesh='door*', thick=.075, pts=[(3.30, 1.36), (3.36, 1.78), (3.12, 2.14), (2.93, 2.62), (1.70, 2.62), (1.66, 2.55), (1.66, 1.36)], kids=[sw('winF', 3.06, 1.82, y0=1.90, y1=2.50)]),
        sw('port1', 1.18, .62), lock('lock1', 1.42, .66), lock('lock2', .56, -.42), lock('lock3', -.52, -1.52), lock('lock4', -3.30, -4.34, 1.0, 1.86), dict(name='upper1', kind='press', view='s', r=.03, depth=.012, pts=[(.30, 2.02), (.30, 2.78), (-1.60, 2.78), (-1.60, 2.02)]), dict(name='upper2', kind='press', view='s', r=.03, depth=.012, pts=[(-1.78, 2.02), (-1.78, 2.78), (-4.20, 2.78), (-4.20, 2.02)]),
        dict(name='bumperR', kind='part', mesh='bumperR', band=(-3.02, 'R', .1, 1.02), mat=DARK), dict(name='rdoor', kind='shut', view='r', split=True, r=.03, pts=[(-.2, 1.14), (.78, 1.14), (.78, 2.62), (-.2, 2.62)]), dict(name='lampR', kind='lamp', curve=[('r', .93, 1.14), ('r', .93, 1.62), ('r', 1.13, 1.62), ('r', 1.13, 1.14)], c=(0, 1, 2, 3), lens=TAIL, depth=.03, shrink=.92, meta='taillights', drl=[dict(path=[(.5, .58), (.5, .95)], w=.34, d=.012, m=TAIL, vert=True, n=3), dict(path=[(.5, .30), (.5, .52)], w=.34, d=.012, m=IND, vert=True, n=3), dict(path=[(.5, .05), (.5, .24)], w=.34, d=.012, m=WHITE, vert=True, n=3)])]


def mesh_guard(M, c, tag, x0, x1, y0, y1, off=.075, nx=7, ny=3, m=DARK, r=.007):
    """steel grid in front of a window (view plane coordinates of the skin cast)"""
    K = c.K; f = c.f
    def ln(a, b, n=4): P = K.cast(tag, np.linspace(np.array(a, float), np.array(b, float), n)); return P + normals(f, P) * off
    for t in np.linspace(0, 1, nx): tube(ln((x0[0] + (x0[1] - x0[0]) * t, y0), (x1[0] + (x1[1] - x1[0]) * t, y1), 3), r, m, 3, caps=False, mesh=M)
    for t in np.linspace(0, 1, ny + 2): y = y0 + (y1 - y0) * t; a = x0[0] + (x1[0] - x0[0]) * t; b = x0[1] + (x1[1] - x0[1]) * t; tube(ln((a, y), (b, y), 6), r * (1.9 if t in (0, 1) else 1), m, 4 if t in (0, 1) else 3, caps=False, mesh=M)
    for t, s_ in ((0, y0), (1, y1)):
        for u in (0, 1): a = np.array([[(x0 if t == 0 else x1)[u], s_]], float); P = K.cast(tag, a); tube([P[0], P[0] + normals(f, P)[0] * off], r * 1.9, m, 4, caps=False, mesh=M)


def watercannon(ao=True):
    from finish import overlay, rect
    c = Boxy(WC); tree = wc_tree(); c.skin(tree); c.roofpanel(); g = c.g; B = g['body']; K = c.K; f = c.f
    inf = {'mass': 17500, 'top': 96, 'accel': 26, 'class': 'watercannon', 'doorz': [2.35], 'comy': 1.35, 'colors': ['#5f7180'], 'paint2': '#22384f', 'plate': 'plate_police', 'cam': dict(dist=11.5, height=4.6)}
    # window grids, bull bar, plough blade, steps
    mesh_guard(B, c, 'f', (-1.00, 1.00), (-.90, .90), 1.90, 2.68, nx=11, ny=4); G = Mesh(); mesh_guard(G, c, 's', (1.78, 3.14), (1.78, 2.90), 1.86, 2.55, nx=7, ny=3, off=.06); g['doorL'].addm(G); g['doorR'].addm(G.mirrored()); G = Mesh(); mesh_guard(G, c, 's', (.58, 1.22), (.58, 1.20), 1.84, 2.56, nx=4, ny=3, off=.06); B.addm(G.both())
    F = g['bumperF']; S = []
    for y, z in ((.40, 4.62), (.46, 4.56), (.62, 4.50), (.86, 4.52), (1.04, 4.60), (1.10, 4.67)): S.append([(x, y, z - .16 * abs(x) / 1.28 * (abs(x) / 1.28)) for x in np.linspace(-1.28, 1.28, 9)])
    S = np.array(S); grid(S, PAINT2, flip=True, mesh=F); grid(S - [0, 0, .035], PAINT2, flip=False, mesh=F); e = np.vstack([S[0], S[-1][::-1]]); grid(np.stack([np.vstack([S[-1]]), S[-1] - [0, 0, .035]], 1), PAINT2, flip=False, mesh=F); grid(np.stack([S[0], S[0] - [0, 0, .035]], 1), RUBBER, flip=True, mesh=F)
    for sx in (1, -1):
        grid(np.stack([S[:, 0 if sx < 0 else -1], S[:, 0 if sx < 0 else -1] - [0, 0, .035]], 1), PAINT2, flip=sx < 0, mesh=F)
        for y in (.62, .92): tube([(sx * .62, y, 4.46), (sx * .62, y, 4.10)], .045, DARK, 6, mesh=F)
        box((sx * .62, .76, 4.30), (.07, .52, .20), DARK, 0, mesh=F)
        tube([(sx * .80, 1.10, 4.24), (sx * .82, 1.40, 4.33), (sx * .80, 1.74, 4.24)], .028, DARK, 6, mesh=B)
    tube([(-.81, 1.42, 4.33), (.81, 1.42, 4.33)], .024, DARK, 6, mesh=B); tube([(-.80, 1.74, 4.24), (.80, 1.74, 4.24)], .028, DARK, 6, mesh=B)
    for sd, sg in (('L', 1), ('R', -1)):
        D = Mesh(); P = K.one(('s', 1.86, 1.66)); D.addm(pt.handle(P, normals(f, P[None])[0], (0, 0, 1), m=DARK, L=.22)); ft = K.one(('s', 3.12, 2.35)); D.addm(bigmirror(ft, (1.56, 2.18, 3.36), (.22, .44, .14), DARK, arms=((0, .16), (-.05, -.16)))); g['door' + sd].addm(D if sg > 0 else D.mirrored())
        for yy, x in ((1.12, 1.20), (.80, 1.24)): box((sg * x, yy, 1.52 if False else 2.95 if False else 1.40), (.18, .03, .40), DARK, 0, mesh=B) if yy < 1 else None
        X = K.one(('s', 1.55, 1.9))[0] + .045; tube([(sg * X, 1.50, 1.56), (sg * (X + .01), 1.95, 1.56), (sg * (X - .05), 2.45, 1.56)], .016, DARK, 5, mesh=B)
        for z in (1.04, .07, -1.02, -3.82): P = K.one(('s', z, 1.40)); box(P * [sg, 1, 1] + [sg * .008, 0, 0], (.02, .05, .14), DARK, 0, mesh=B, faces='xXyYzZ')
        for z in (.3, -2.2, -4.0): P = K.one(('s', z, 2.90)); box(P * [sg, 1, 1] + [sg * .02, 0, 0], (.06, .07, .16), WHITE, .01, mesh=B)                     # flood lights
        box((sg * 1.18, .62, -.55), (.10, .28, 2.2), DARK, .01, mesh=B, faces='xXyYzZ')
        q = overlay(B, rect((-2.98 if sg > 0 else -2.98, 2.40), 1.98, .396), DECAL, 'side', decals.uv('water_he'), side=sg, nmin=.7); B.addm(q); q = overlay(B, [(4.3, 1.62), (-4.6, 1.62), (-4.6, 1.72), (4.3, 1.72)], PAINT2, 'side', side=sg, nmin=.7); B.addm(q)
        q = overlay(g['door' + sd], [(4.3, 1.62), (-4.6, 1.62), (-4.6, 1.72), (4.3, 1.72)], PAINT2, 'side', side=sg, nmin=.7); g['door' + sd].addm(q)
    B.addm(overlay(B, rect((0, 2.30), 1.36, .272), DECAL, 'rear', decals.uv('water_he'), nmin=.7))
    pt.quad(F, (0, .985, float(c.S.zf(.985)) + .012), (.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate_police')); pt.quad(g['bumperR'], (0, .94, float(c.S.zr(.94)) - .012), (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate_police'))
    # ladder, roof rail, beacons, horns, camera mast
    for x in (-.98, -.66): tube([(x, 1.05, -4.60), (x, 3.02, -4.60 if False else -4.56), (x, 3.16, -4.36)], .018, METAL, 5, mesh=B)
    for y in np.linspace(1.2, 2.9, 7): tube([(-.98, y, -4.585), (-.66, y, -4.585)], .013, METAL, 4, mesh=B)
    y0 = 3.02; from others import lightbar
    L, si = lightbar(y0 + .005, 2.62, 1.70, .26, .09); B.addm(L); si = [[.46, y0 + .10, 2.62], [-.46, y0 + .10, 2.62]]
    for sx in (1, -1): revolve([(0, .075), (.02, .075), (.10, .066), (.13, .035), (.135, 0)], [DARK, SBLUE, SBLUE, SBLUE], 10, 'y', (sx * .80, y0 - .02, -4.05), mesh=B); si.append([sx * .8, y0 + .06, -4.05]); revolve([(0, .035), (.16, .045), (.26, .10)], DARK, 9, 'z', (sx * .92, y0 + .10, 2.30), mesh=B)
    for sx in (1, -1): tube([(sx * .92, y0, 1.55), (sx * .92, y0 + .16, 1.50), (sx * .92, y0 + .16, -3.60), (sx * .92, y0, -3.65)], .016, DARK, 5, mesh=B)
    box((0, y0 + .06, -2.55), (1.30, .14, 1.60), PAINT2, .03, mesh=B); box((.52, y0 + .10, -.95), (.40, .20, .50), PAINT2, .02, mesh=B); tube([(-.62, y0, -1.2), (-.62, y0 + .62, -1.2)], .035, DARK, 6, mesh=B); B.addm(pt.superbox((-.62, y0 + .70, -1.2), (.17, .17, .22), WHITE, 8, 5, (.6, .6)))
    revolve([(0, .40), (.05, .40), (.07, .36)], DARK, 20, 'y', (0, y0 - .01, .95), mesh=B)
    g['turret'], pv, mz = turret((0, y0 + .055, .95)); tp = dict(pivot=[0, round(y0 + .055, 3), .95], axis=[0, 1, 0], open=0, pitchPivot=[round(float(a), 3) for a in pv], muzzle=[round(float(a), 3) for a in mz])
    st, sm, r = cabin(B, (.62, 1.98, 2.36), 1.28, 1.08, 3.52, dash_h=.70, seats=((1, .54), (-1, .54)), wall=(1.42, 2.90), tilt=50); g['steer'] = st; c.meta['steering'] = sm; c.meta['seats'] = r
    grid(np.array([[(-.92, 2.90, z), (0, 2.93, z), (.92, 2.90, z)] for z in (3.05, 1.40)]), INTER + LOCK, flip=True, mesh=B); c.housings(xi=.66); c.underbody(.72)
    g['wheel'] = truckwheel(.60, .37, .30, 26); g['wheelR'] = truckwheel(.60, .37, .30, 26, deep=True)
    P = g['wheel'].arrays(); 
    c.meta['wheels'] = [dict(x=sx * 1.03, y=.60, z=z, r=.60, w=.37, steer=z > 0, drive=True, **({'mesh': 'wheelR'} if z < 0 else {})) for z in (2.40, -2.40) for sx in (1, -1)]; c.meta['exhaust'] = [-1.20, .66, -.10]; c.meta['sirens'] = si; tube([(-1.0, .66, .1), (-1.26, .66, -.10)], .055, METAL, 7, mesh=B)
    tube([(-1.0, .60, 2.40), (1.0, .60, 2.40)], .09, DARK, 7, mesh=B); tube([(-1.0, .60, -2.40), (1.0, .60, -2.40)], .09, DARK, 7, mesh=B)
    p = hinge(c, 3.18, 1.6, 1.2); s = sm; p['steer'] = dict(pivot=[s['x'], s['y'], s['z']], axis=[0, round(sin(radians(s['tilt'])), 4), round(-cos(radians(s['tilt'])), 4)], open=0); p['turret'] = tp; p['bumperF'] = dict(pivot=[0, .8, 4.2], axis=[0, 0, 1], mounts=[[1.1, .8, 3.3], [-1.1, .8, 3.3]]); p['bumperR'] = dict(pivot=[0, .9, -4.5], axis=[0, 0, 1], mounts=[[1.1, .9, -3.4], [-1.1, .9, -3.4]])
    def lx(M):
        T = Mesh(); T.addm(g['turret']); q = turret((0, y0 + .055, .95), low=True)[0]; M.addm(q); box((0, y0 + .06, -2.55), (1.30, .14, 1.60), PAINT2, 0, mesh=M, faces='xXYzZ'); S_ = S[[0, 2, 5]][:, [0, 2, 4, 6, 8]]; grid(S_, PAINT2, flip=True, mesh=M); grid(S_ - [0, 0, .035], PAINT2, flip=False, mesh=M)
        for sx in (1, -1): box((sx * .46, y0 + .075, 2.62), (.80, .11, .26), SBLUE if sx > 0 else SRED, 0, mesh=M, faces='xXYzZ'); M.addm(pt.superbox((sx * 1.56, 2.18, 3.36), (.22, .44, .14), DARK, 6, 2, (.6, .6)))
        for sg in (1, -1): overlay(M, rect((-2.98, 2.40), 1.98, .396), DECAL, 'side', decals.uv('water_he'), side=sg, nmin=.7, mesh=M, off=.006)
        pt.quad(M, (0, .94, float(c.S.zr(.94)) - .03), (-.26, 0, 0), (0, .057, 0), DECAL + LOCK, decals.uv('plate_police'))
    return finishbox(c, tree, inf, p, lx, ao=ao)


def turret(c, low=False):
    """remote water monitor: rotating base, elevation arm, barrel with nozzle.  returns mesh, elevation pivot, muzzle"""
    M = Mesh(); c = np.array(c, float); n = 8 if low else 18; e = np.array([0, .46, .02])
    revolve([(0, .34), (.05, .34), (.09, .28), (.20, .25), (.24, .19), (.24, 0)], [DARK, METAL, PAINT2, PAINT2, PAINT2], n, 'y', c, mesh=M)
    for sx in (1, -1):
        box(c + [sx * .20, .36, .0], (.075, .36, .26), PAINT2, 0 if low else .02, mesh=M)
        if not low: revolve([(0, .11), (.035, .105), (.045, .06), (.05, 0)], METAL, 12, 'x', c + e + [.238 * sx, 0, 0], R=roty(0 if sx > 0 else pi), mesh=M)
    a = radians(8); R = rotx(-a); B = Mesh(); k = 6 if low else 14
    revolve([(-.34, .10), (-.30, .135), (-.05, .14), (.10, .115), (.60, .085), (.62, .10), (.78, .10), (.80, .078), (1.18, .066), (1.20, .088), (1.40, .098), (1.42, .080), (1.36, .055)] if not low else [(-.32, .12), (.10, .12), (.60, .085), (1.18, .068), (1.20, .09), (1.42, .095), (1.42, 0)], METAL if low else [PAINT2, PAINT2, PAINT2, METAL, METAL, DARK, DARK, METAL, METAL, DARK, DARK, DARK], k, 'z', (0, 0, 0), mesh=B)
    if not low:
        fan(np.array([[.056 * cos(t), .056 * sin(t), 1.35] for t in np.linspace(0, 2 * pi, 10)[:-1]]), DARK, B); box((0, -.02, -.36), (.26, .22, .10), DARK, .02, mesh=B); tube([(.17, .02, -.20), (.18, .03, .35), (.10, .03, .52)], .028, DARK, 6, mesh=B); tube([(-.17, .02, -.20), (-.18, .03, .35), (-.10, .03, .52)], .028, DARK, 6, mesh=B)
        box((0, .20, .16), (.15, .14, .24), WHITE, .025, mesh=B); pt.quad(B, (0, .20, .283), (.055, 0, 0), (0, .05, 0), GLASS + LOCK)                      # aiming camera
    M.addm(B.moved(c + e, R)); return M, c + e, c + e + R @ np.array([0, 0, 1.42])
