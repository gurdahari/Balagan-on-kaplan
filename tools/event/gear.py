"""Show equipment for the rally stages: lamps, loudspeakers, band gear, lectern, flight cases. All invented, no maker's marks."""
from kit_event import *
WARM, COOL, LILA, AMB = (1., .80, .55), (.80, .90, 1.), (.62, .55, 1.), (1., .62, .25); LENS = (.92, .95, 1.)
def dot(K, p, d, r, col=LENS):
    """far away only the bright lens is left"""
    with K.aim(p, d): K.quad('glow', (-r, 0, r), (r, 0, r), (r, 0, -r), (-r, 0, -r), col, 0)
# ================================================================ lamps. p = clamp point, up = +1 stands on the floor, -1 hangs
def movinghead(K, p, d, up=-1, col=(.75, .85, 1.), cone=6., kind='beam', scale=1.):
    """moving head: base with display, yoke, drum shaped head aiming along d; the head's middle lies .42 m from the clamp"""
    k = scale; yaw = math.atan2(d[0], d[2]) if abs(d[0])+abs(d[2]) > .05 else 0.
    if K.q == 2: return dot(K, add(p, (0, up*.40*k, 0)), d, .11*k)
    with K.push(*p, yaw, 0, 0 if up > 0 else pi):
        if up < 0 and K.q == 0: K.box('plain', -.05*k, -.06*k, -.03*k, .05*k, .0, .03*k, MID, 2); K.tube('plain', (-.03, -.05*k, 0), (.03, -.05*k, 0), .034, GAL2, 2, 8, cap=True)
        if K.q < 2:
            K.bbox('plain', -.17*k, 0, -.13*k, .17*k, .10*k, .13*k, BLK, 1, .018); 
            if K.q == 0: K.box('plain', -.06, .03, .131*k, .06, .075, .135*k, lin('#24425e'), 4, 'Z'); K.box('plain', -.15*k, .10*k, -.05*k, .15*k, .135*k, .05*k, BLK2, 1)
            for sx in (1, -1): K.box('plain', sx*.185*k, .115*k, -.06*k, sx*.145*k, .46*k, .06*k, BLK2, 1, 'xXYzZ')
        if K.q == 0: K.cyl('plain', 0, .10*k, 0, .09*k, .03, 10, BLK2, 1)
        c = K.pt((0, .40*k, 0)); D = norm(d)
    R, t = K.st[-1]; inv = lambda v: (R[0]*v[0]+R[3]*v[1]+R[6]*v[2], R[1]*v[0]+R[4]*v[1]+R[7]*v[2], R[2]*v[0]+R[5]*v[1]+R[8]*v[2]); q = inv(add(c, t, -1))
    with K.aim(q, d):
        if K.q: K.lathe('plain', 0, 0, 0, [(.05*k, -.20*k), (.122*k, -.12*k), (.122*k, .16*k)], 7, BLK, 1)
        else:
            K.lathe('plain', 0, 0, 0, [(0, -.20*k), (.085*k, -.195*k), (.118*k, -.15*k), (.125*k, -.02*k), (.118*k, .10*k), (.128*k, .115*k), (.128*k, .165*k), (.108*k, .165*k), (.104*k, .148*k)], 12, BLK, 1, cap=False)
            if K.q == 0:
                K.lathe('plain', 0, -.09*k, 0, [(.119*k, 0), (.131*k, .004), (.131*k, .03), (.119*k, .034)], 12, BLK2, 1, cap=False)
        K.poly3('glow', [(.104*k*math.sin(math.tau*i/n), .150*k, .104*k*math.cos(math.tau*i/n)) for n in (K.L(12, 6, 4),) for i in range(n)], LENS, 0)
        K.light(kind, (0, .16*k, 0), (0, 1, 0), col, cone)
def par(K, p, d, up=-1, col=(.9, .92, 1.), cone=34., kind='wash', r=.13, dots=True):
    """LED wash lamp: short can in a stirrup with lenses in a ring"""
    s = -1 if up < 0 else 1; h = .27; c = (p[0], p[1]+s*h, p[2])
    if K.q == 2: return dot(K, c, d, r)
    if K.q < 2:
        a = math.atan2(d[0], d[2]) if abs(d[0])+abs(d[2]) > .05 else 0.; X = (math.cos(a), 0, -math.sin(a))
        for sx in (1, -1): K.bar('plain', add(add(p, (0, s*.06, 0)), X, sx*.12), add(c, X, sx*(r+.02)), .011, BLK2, 1, 4)
        K.bar('plain', add(add(p, (0, s*.06, 0)), X, -.12), add(add(p, (0, s*.06, 0)), X, .12), .011, BLK2, 1, 4)
        if K.q == 0: K.box('plain', p[0]-.03, p[1]+(s*.065), p[2]-.03, p[0]+.03, p[1]-s*.0, p[2]+.03, MID, 2)
    with K.aim(c, d):
        K.lathe('plain', 0, 0, 0, [(0, -.15), (r*.72, -.145), (r*.9, -.09), (r, -.02), (r, .10), (r-.014, .10), (r-.018, .075)], 12, BLK, 1, cap=False)
        if K.q == 0 and dots:
            K.poly3('plain', [((r-.017)*math.sin(math.tau*i/12), .074, (r-.017)*math.cos(math.tau*i/12)) for i in range(12)], BLK2, 1); R = [(0, 0)]+[(r*.60*math.sin(math.tau*i/6), r*.60*math.cos(math.tau*i/6)) for i in range(6)]
            for x, z in R: K.poly3('glow', [(x+r*.24*math.sin(math.tau*i/7), .094, z+r*.24*math.cos(math.tau*i/7)) for i in range(7)], LENS, 0)
        else: K.poly3('glow', [((r-.017)*math.sin(math.tau*i/n), .076, (r-.017)*math.cos(math.tau*i/n)) for n in (K.L(10, 6, 4),) for i in range(n)], LENS, 0)
        K.light(kind, (0, .10, 0), (0, 1, 0), col, cone)
def profile(K, p, d, up=-1, col=WARM, cone=16.):
    """follow/key light: long barrel with a lens tube and barn frame"""
    c = (p[0], p[1]-.24, p[2])
    if K.q == 2: return dot(K, c, d, .09)
    if K.q < 2: K.bar('plain', p, add(p, (0, -.12, 0)), .014, BLK2, 1, 4)
    with K.aim(c, d):
        K.lathe('plain', 0, 0, 0, [(0, -.30), (.09, -.295), (.105, -.24), (.105, -.06), (.075, -.05), (.075, .16), (.098, .17), (.098, .34), (.085, .34), (.082, .315)] if K.q == 0 else [(.10, -.29), (.10, -.05), (.075, .33)], 10, BLK, 1, cap=False); K.poly3('glow', [(.082*math.sin(math.tau*i/n), .318, .082*math.cos(math.tau*i/n)) for n in (K.L(10, 6, 4),) for i in range(n)], LENS, 0)
        if K.q == 0: K.box('plain', -.12, -.12, -.02, .12, -.06, .02, BLK2, 1)
        K.light('wash', (0, .34, 0), (0, 1, 0), col, cone)
def blinder(K, p, d, n=(2, 2)):
    """audience blinder: box with round reflector lamps"""
    w, h = n[0]*.21, n[1]*.21
    if K.q == 2: return dot(K, add(p, (0, -.3, 0)), d, .18, (1., .84, .62))
    if K.q < 2: K.bar('plain', p, add(p, (0, -.14, 0)), .014, BLK2, 1, 4)
    with K.aim((p[0], p[1]-.14-h/2, p[2]), d, (0, 1, 0)):
        K.box('plain', -w/2-.02, -.12, -h/2-.02, w/2+.02, .0, h/2+.02, BLK, 1)
        for i in range(n[0]):
            for j in range(n[1]):
                x, z = (i-(n[0]-1)/2)*.21, (j-(n[1]-1)/2)*.21
                if K.q == 0: K.lathe('plain', x, .0, z, [(.098, .002), (.098, .022), (.088, .022), (.05, .006)], 10, STEEL, 3, cap=False)
                K.poly3('glow', [(x+.086*math.sin(math.tau*i/m), .012, z+.086*math.cos(math.tau*i/m)) for m in (K.L(10, 6, 4),) for i in range(m)], (1., .84, .62), 0)
        K.light('blinder', (0, .03, 0), (0, 1, 0), (1., .82, .58), 70)
def flood(K, p, d, w=.42, h=.32, kind='flood', col=(1., .97, .90), cone=95., arm=True):
    """LED floodlight: flat die-cast body with cooling fins, glass and stirrup; p = pivot"""
    with K.aim(p, d, (0, 1, 0)):
        K.box('plain', -w/2, -.045, -h/2, w/2, .03, h/2, DRK, 1)
        if K.q == 0:
            for i in range(9): x = -w/2+.03+i*(w-.06)/8; K.box('plain', x-.006, -.10, -h/2+.03, x+.006, -.045, h/2-.03, MID, 2, 'xXyzZ')
            for sx in (1, -1): K.box('plain', sx*(w/2+.022), -.03, -.02, sx*(w/2+.01), .0, .30, MID, 1)
            K.box('plain', -w/2-.02, -.03, .285, w/2+.02, 0, .30, MID, 1); nx, nz = 4, 3
            K.box('plain', -w/2+.012, .03, -h/2+.012, w/2-.012, .032, h/2-.012, STEEL, 3, 'Y')
            for i in range(nx):
                for j in range(nz): x, z = -w/2+.05+(i+.5)*(w-.10)/nx, -h/2+.045+(j+.5)*(h-.09)/nz; K.box('glow', x-.036, .03, z-.036, x+.036, .036, z+.036, (1., .97, .90), 0, 'Y')
        else: K.box('glow', -w/2+.02, .03, -h/2+.02, w/2-.02, .036, h/2-.02, (.9, .88, .82), 0, 'Y')
        K.light(kind, (0, .05, 0), (0, 1, 0), col, cone)
def stagelamp(K, p, col=(1., .85, .6)):
    """small working lamp in a wire cage"""
    K.lathe('glow', *p, [(0, -.06), (.03, -.05), (.04, -.01), (.03, .03)], 8, (1., .85, .6), 0, cap=False)
    if K.q == 0: K.lathe('plain', *p, [(.03, .03), (.035, .05), (.02, .09)], 8, BLK, 1)
    K.light('lamp', p, (0, -1, 0), col, 160)
# ================================================================ loudspeakers
def array(K, p, n=8, yaw=0., w=.98, h=.285, d=.52, a0=0., curve=(0, 1, 1, 2, 3, 4, 6, 8, 9, 10, 10), top=None, hook=True):
    """hanging line array: p = hook of the flying frame; elements bend towards the audience below. top = height of the beam it hangs from"""
    if K.q == 2: curve = tuple(sum(curve[min(i*2+j, len(curve)-1)] for j in (0, 1)) for i in range(n//2)); n, h = n//2, h*2; hook = False
    with K.push(*p, yaw):
        if hook:
            if K.q == 0:
                K.tube('plain', (0, 0, -.06), (0, .05, -.06), .028, STEEL, 2, 8)                      # shackle, load cell, chain hoist
                K.bbox('plain', -.12, .14, -.17, .12, .46, .05, YEL, 1, .03); K.cyl('plain', 0, .46, -.06, .035, .06, 8, STEEL, 2); K.box('plain', -.09, .02, -.10, .09, .14, -.02, STEEL, 2); K.box('plain', .121, .2, -.13, .16, .40, .01, BLK, 1)
            if top is not None: K.bar('plain', (0, .5, -.06), (0, top-p[1], -.06), .014, STEEL, 2, 5); K.q or K.bar('plain', (.05, .5, -.06), (.05, top-p[1]-.3, -.05), .010, STEEL, 2, 4)
        for sx in (1, -1): K.box('plain', sx*(w/2-.10), -.14, -d*.72, sx*(w/2-.03), -.02, d*.42, BLK2, 1)
        if K.q < 2:
            for z in (-d*.6, d*.25): K.box('plain', -w/2+.05, -.12, z-.03, w/2-.05, -.05, z+.03, BLK2, 1)
            for sx in (1, -1): K.bar('plain', (0, .02, -.06), (sx*(w/2-.07), -.05, -.06), .012, STEEL, 2, 4)
        a = a0; y, z = -.16, d*.36
        for i in range(n):
            a += math.radians(curve[min(i, len(curve)-1)])
            with K.push(0, y, z, 0, a):                                                             # local: front face at z = 0, going down
                b, s_ = h-.012, .055                                                                  # the cabinet is lower at the back
                F = [(-w/2, 0), (w/2, 0)]; K.quad('plain', (-w/2, 0, -.02), (w/2, 0, -.02), (w/2, -s_, -d), (-w/2, -s_, -d), BLK, 1); K.quad('plain', (-w/2, -b+s_, -d), (w/2, -b+s_, -d), (w/2, -b, -.02), (-w/2, -b, -.02), BLK, 1); K.quad('plain', (w/2, -b+s_, -d), (-w/2, -b+s_, -d), (-w/2, -s_, -d), (w/2, -s_, -d), BLK2, 1)
                for sx in (1, -1): q = [(sx*w/2, 0, -.02), (sx*w/2, -b, -.02), (sx*w/2, -b+s_, -d), (sx*w/2, -s_, -d)]; K.poly3('plain', q if sx < 0 else q[::-1], BLK, 1)
                if K.q < 2:                                                                          # grille: two slanted halves and the horn slot in the middle
                    g = lin('#131315')
                    for sx in (1, -1): q = [(sx*(w/2-.012), -.012, -.018), (sx*.085, -.012, .006), (sx*.085, -b+.012, .006), (sx*(w/2-.012), -b+.012, -.018)]; K.poly3('plain', q[::-1] if sx > 0 else q, g, 0); K.box('plain', sx*(w/2+.002), -b*.86, -d*.62, sx*(w/2+.022), -b*.12, -.10, BLK2, 2, 'xXYyzZ') if K.q == 0 else None
                    K.quad('plain', (-.085, -b+.012, .006), (.085, -b+.012, .006), (.085, -.012, .006), (-.085, -.012, .006), lin('#1c1c1f'), 1)
                    if K.q == 0:
                        for sx in (1, -1): K.box('plain', sx*(w/2-.02), -b*.75, -d-.02, sx*(w/2-.14), -b*.25, -d-.002, BLK, 0, 'xXYyz')
                        K.tube('plain', (.1, -b*.5, -d-.02), (.1, -b*1.2, -d-.06), .012, RUB, 0, 4)
                else: K.quad('plain', (-w/2, -b, -.01), (w/2, -b, -.01), (w/2, 0, -.01), (-w/2, 0, -.01), lin('#131315'), 0)
            y -= h*math.cos(a); z -= h*math.sin(a)
        if K.q == 0: K.path('plain', [(.12, .3, -.2), (.13, -.2, -d*.95), (.1, y+.1, z-d-.08)], .016, RUB, 0, 5)
def sub(K, x, y, z, w=1.1, h=.56, d=.78, yaw=0.):
    """bass cabinet with a grille, corner feet and side handles"""
    with K.push(x, y, z, yaw):
        K.bbox('plain', -w/2, 0, -d/2, w/2, h, d/2-.02, BLK, 1, .015); K.box('plain', -w/2+.02, .025, d/2-.02, w/2-.02, h-.025, d/2, lin('#131315'), 0, 'xXYyZ' if K.q == 0 else 'Z')
        if K.q == 0:
            for sx in (1, -1): K.box('plain', sx*w/2, h*.38, -.12, sx*(w/2+.006), h*.62, .06, DRK, 0, 'xXYyzZ'); K.box('plain', sx*(w/2-.13), .04, d/2, sx*(w/2-.06), h-.04, d/2+.006, BLK2, 1, 'xXZ')
            K.box('plain', -.05, h*.30, d/2, .05, h*.36, d/2+.005, STEEL, 2, 'Z')
        K.solid(-w/2, 0, -d/2, w/2, h, d/2)
def fill(K, x, y, z, yaw=0., w=.46, h=.25, d=.30):
    if K.q < 2:
     with K.push(x, y, z, yaw): K.bbox('plain', -w/2, 0, -d/2, w/2, h, d/2-.015, BLK, 1, .012); K.box('plain', -w/2+.015, .015, d/2-.015, w/2-.015, h-.015, d/2, lin('#131315'), 0, 'xXYyZ')
def wedge(K, x, y, z, yaw=0., w=.62):
    """floor monitor: slanted grille looks up at the artist (towards local +Z)"""
    with K.push(x, y, z, yaw):
        pr = [(.24, 0), (.24, .07), (-.10, .38), (-.24, .33), (-.24, 0)]; K.extrude('plain', pr, w, BLK, 1); n = norm((0, .34, .31))
        a, b = (.225, .087), (-.085, .37); K.quad('plain', *[(sx*(w/2-.03), yy+.006, zz+.006) for sx, (zz, yy) in ((-1, a), (1, a), (1, b), (-1, b))], lin('#121214'), 0)
        if K.q == 0: K.box('plain', -.10, .15, -.262, .10, .20, -.24, DRK, 0); K.tube('plain', (.15, .08, -.24), (.22, .012, -.55), .008, RUB, 0, 4)
        K.solid(-w/2, 0, -.24, w/2, .34, .24)
# ================================================================ stands, microphones, lectern
def mic(K, p, d, col=BLK, foam=None, cube=None, s=1.):
    """hand microphone lying along d: grip, ring, basket or foam ball, reporter's cube without any mark"""
    with K.aim(p, d):
        if K.q == 0: K.lathe('plain', 0, 0, 0, [(.009*s, -.17*s), (.013*s, -.16*s), (.0165*s, -.02*s), (.019*s, 0)], 7, col, 1, cap=2)
        c = foam or lin('#6a6d70'); R = (.038 if foam else .026)*s; K.lathe('plain', 0, .012*s if foam else .0, 0, [(0, 0), (R*.75, .004), (R, R*.9), (R*.8, R*1.8), (R*.35, R*2.25), (0, R*2.35)], K.L(9, 6, 4), c, 0 if foam else 2, cap=False)
        if cube and K.q < 2: K.box('plain', -.036*s, -.075*s, -.036*s, .036*s, -.012*s, .036*s, cube, 1)
def micstand(K, x, y, z, yaw=0., h=1.5, boom=.0, base='round', m=True, col=BLK):
    """microphone stand; boom > 0 = arm reaching along local +Z... the singer stands at +Z of the frame turned by yaw"""
    if K.q == 2: return
    with K.push(x, y, z, yaw):
        if base == 'round': K.lathe('plain', 0, 0, 0, [(.14, 0), (.14, .012), (.10, .024), (.02, .032)], 12, BLK2, 1)
        elif K.q < 2:
            for i in range(3): a = i*math.tau/3+.5; K.bar('plain', (0, .22, 0), (.27*math.sin(a), .012, .27*math.cos(a)), .009, col, 1, 4); K.q or K.bar('plain', (0, .10, 0), (.15*math.sin(a), .10, .15*math.cos(a)), .005, col, 1, 4)
        K.bar('plain', (0, .02, 0), (0, h if not boom else h-.25, 0), .0125, col, 1, 6)
        if boom:
            a, b = (0, h-.42, -.36*boom), (0, h, .42*boom); K.bar('plain', a, b, .008, col, 1, 5); K.q or K.cyl('plain', 0, h-.29, 0, .022, .07, 7, BLK2, 1); K.q or K.cyl('plain', *a, .024, .05, 7, col, 1)
        t = (0, h, .42*boom) if boom else (0, h, 0)
        if m: mic(K, add(t, (0, .06, .10)), (0, .42, .91))
        if K.q == 0 and m: K.path('plain', [add(t, (0, .0, -.05)), add(t, (.012, -.35, -.04)), (.016, .35, .01), (.05, .012, -.12), (.4, .012, -.5)], .0045, RUB, 0, 4)
FOAMS = ('#1b1b1d', '#b3262a', '#1f4f9a', '#d9731e', '#1b1b1d', '#2d7a46', '#1b1b1d', '#6b2d80', '#c9a41f', '#1b1b1d', '#87898c')
CUBES = ('#e9e9e6', '#c2322c', '#2458a8', '#f0f0ee', '#d98324', '#2a2a2d', '#3a8a54', '#7d3a92')
def bouquet(K, x, y, z, n=9, yaw=0., spread=.44, seed=2):
    """reporters' microphones taped side by side, aiming at the speaker (local -Z)"""
    r = random.Random(seed)
    with K.push(x, y, z, yaw):
        if K.q == 0: K.box('plain', -spread/2, -.10, -.012, spread/2, -.075, .012, BLK2, 1); K.tube('plain', (0, -.28, .02), (0, -.08, 0), .012, BLK2, 1, 6)
        for i in range(n):
            u = (i/(n-1)-.5)*spread if n > 1 else 0; h = .03+.10*(1-abs(u)/spread*1.6)+r.uniform(-.03, .035); dz = r.uniform(-.05, .05); mic(K, (u, h, dz-.03), (u*.55, .62, -.78), BLK, lin(FOAMS[i % len(FOAMS)]) if i % 4 != 3 else None, lin(CUBES[i % len(CUBES)]) if i % 3 != 2 else None, 1.12)
            if K.q == 0: K.path('plain', [(u*.98, h-.13, dz+.10), (u*.8, -.09, .05), (u*.4, -.36, .07), (u*.25, -.62, .10)], .0042, RUB, 0, 4)
def lectern(K, x, y, z, yaw=0., pic='lectern', n=9, col=lin('#17171a')):
    """speaker's desk: front board for the game's print towards local +Z, slanted top, shelf, paper, microphones. The speaker stands .55 m behind (local -Z)"""
    with K.push(x, y, z, yaw):
        W, H = .66, 1.14
        if K.q == 2: K.box('plain', -W/2, 0, -.2, W/2, H, .2, col, 1, 'xXYzZ'); return
        K.bbox('plain', -W/2-.05, 0, -.26, W/2+.05, .045, .27, col, 1, .012)
        for sx in (1, -1): K.extrude_at(sx*(W/2-.02), [(.20, .045), (.24, H-.10), (-.20, H+.02), (-.10, .045)], .04, col, 1)
        K.quad('plain', (-W/2+.04, .06, .19), (W/2-.04, .06, .19), (W/2-.04, H-.13, .228), (-W/2+.04, H-.13, .228), sh(col, 1.3), 1)
        K.sheet('print', lambda u, v: (-.27+.54*u, .20+.78*v, .20+.0337*(.20+.78*v)+.012), 1, 1, (1., 1., 1.), 0, pic, .54/.78)
        if K.q == 0: K.box('plain', -.285, .185, .185, .285, .20, .222, ALU, 1); K.box('plain', -.285, .985, .212, .285, 1.0, .25, ALU, 1); K.box('plain', -W/2+.04, .55, -.12, W/2-.04, .57, .18, col, 1)
        with K.push(0, H-.045, .02, 0, .27):                                                       # top falls towards the speaker? no: rises towards the audience
            K.bbox('plain', -W/2-.03, 0, -.27, W/2+.03, .03, .27, col, 1, .01)
            if K.q == 0:
                K.box('plain', -W/2-.03, .03, -.27, W/2+.03, .055, -.25, col, 1)
                for i, (a, b, c) in enumerate(((-.12, .0, .04), (.11, .01, -.06))):
                    with K.push(a, .031+i*.003, b, c): K.box('plain', -.105, 0, -.148, .105, .004, .148, OFFW, 0, 'xXYzZ'); [K.box('plain', -.08, .0045, -.12+j*.028, .08 if j % 3 else .03, .005, -.112+j*.028, MID, 0, 'Y') for j in range(8)]
                K.cyl('glass', .30, .03, -.10, .034, .11, 10, (.8, .9, .95), 0); K.cyl('plain', .30, .032, -.10, .030, .07, 10, lin('#9fb7c4'), 4)
        bouquet(K, 0, H+.16, .25, n)
        for sx in (1, -1):
            if K.q < 2: K.path('plain', [(sx*.17, H-.02, .12), (sx*.16, H+.15, .10), (sx*.12, H+.27, .02), (sx*.10, H+.31, -.05)], .0055, BLK, 1, 5)
            mic(K, (sx*.10, H+.31, -.05), (-sx*.12, .15, -.9), BLK, lin('#1b1b1d'), None, .62)
        K.solid(-W/2-.03, 0, -.24, W/2+.03, H+.05, .27)
def _extrude_at(K, x, pts, d, col, l):
    with K.push(x, 0, 0): K.extrude('plain', [(z, y) for z, y in pts], d, col, l)
Kit.extrude_at = _extrude_at
# ================================================================ the band
def drum(K, p, d, r, h, shell, seg=16, head=OFFW, hoop=STEEL):
    """drum with hoops, lugs and skins, axis along d, middle at p"""
    with K.aim(p, d):
        K.lathe('plain', 0, -h/2, 0, [(r*.98, .012), (r, .02), (r, h-.02), (r*.98, h-.012)], seg, shell, 4, cap=False)
        for y in (-h/2, h/2-.022): K.lathe('plain', 0, y, 0, [(r*1.03, 0), (r*1.045, .004), (r*1.045, .018), (r*1.03, .022)], seg, hoop, 3, cap=False)
        m = seg if K.q == 0 else 6
        for y, s_ in ((h/2-.004, 1), (-h/2+.004, -1)): K.poly3('plain', [(r*1.03*math.sin(math.tau*i/m)*s_, y, r*1.03*math.cos(math.tau*i/m)) for i in range(m)], head, 1)
        if K.q == 0:
            for i in range(6): a = math.tau*(i+.5)/6; K.tube('plain', (r*1.045*math.sin(a), -h/2+.02, r*1.045*math.cos(a)), (r*1.045*math.sin(a), h/2-.02, r*1.045*math.cos(a)), .006, hoop, 3, 4)
def cymbal(K, p, r, h0, tilt=(0, 1, .16), stand=True, col=lin('#c89a3c')):
    """cymbal on a tripod, foot height h0"""
    with K.aim(p, tilt): K.lathe('plain', 0, 0, 0, [(r, -.012), (r*.6, .006), (r*.24, .016), (r*.17, .034), (0, .042)], 16, col, 3, cap=False)
    if stand and K.q < 2:
        K.bar('plain', (p[0], h0+.25, p[2]), (p[0], p[1]+.07, p[2]), .010, STEEL, 3, 6)
        for i in range(3): a = i*math.tau/3; K.bar('plain', (p[0], h0+.32, p[2]), (p[0]+.26*math.sin(a), h0+.01, p[2]+.26*math.cos(a)), .009, STEEL, 3, 4)
def drumkit(K, x, y, z, yaw=0., shell=lin('#8d1c20')):
    """five drums and four cymbals; the drummer sits at local -Z and looks along +Z"""
    with K.push(x, y, z, yaw):
        if K.q == 2: K.box('plain', -.6, .1, -.3, .6, .8, .3, shell, 1, 'xXYzZ'); return
        drum(K, (0, .29, .22), (0, 0, 1), .28, .40, shell, 18, lin('#1a1a1c')); drum(K, (-.19, .80, .26), (.10, .92, -.38), .135, .20, shell); drum(K, (.19, .80, .26), (-.10, .92, -.38), .15, .22, shell); drum(K, (.52, .42, -.22), (0, 1, -.06), .20, .38, shell); drum(K, (-.36, .62, -.16), (0, 1, -.05), .178, .14, STEEL)
        if K.q == 0:
            K.tube('plain', (0, .57, .2), (0, .78, .26), .014, STEEL, 3, 6)
            for sx in (1, -1): K.tube('plain', (0, .74, .25), (sx*.11, .80, .26), .011, STEEL, 3, 5); K.tube('plain', (sx*.24, .16, .32), (sx*.37, .01, .40), .008, STEEL, 3, 5)
            for i in range(3): a = i*math.tau/3+.4; K.tube('plain', (.52+.21*math.sin(a), .50, -.22+.21*math.cos(a)), (.52+.225*math.sin(a), .0, -.22+.225*math.cos(a)), .008, STEEL, 3, 5); K.tube('plain', (-.36, .30, -.16), (-.36+.22*math.sin(a), .01, -.16+.22*math.cos(a)), .009, STEEL, 3, 5)
            K.tube('plain', (-.36, .28, -.16), (-.36, .56, -.16), .011, STEEL, 3, 6); K.box('plain', -.05, .01, -.12, .05, .035, .06, STEEL, 3); K.tube('plain', (0, .03, .04), (0, .30, .0), .007, STEEL, 3, 4)
        cymbal(K, (-.64, .92, -.02), .18, 0, (0, 1, 0)); 
        if K.q == 0:
            with K.aim((-.64, .885, -.02), (0, -1, 0)): K.lathe('plain', 0, 0, 0, [(.18, -.012), (.10, .006), (.03, .02), (0, .03)], 16, lin('#c89a3c'), 3, cap=False)
        cymbal(K, (-.44, 1.20, .38), .21, 0, (.10, .94, -.30)); cymbal(K, (.50, 1.24, .36), .23, 0, (-.12, .94, -.30)); cymbal(K, (.70, 1.0, .02), .26, 0, (-.16, .95, -.22))
        K.lathe('plain', 0, 0, -.56, [(.012, .10), (.014, .44), (.15, .46), (.17, .49), (.16, .535), (.05, .545), (0, .545)], 14, BLK, 1, cap=False)
        if K.q == 0:
            for i in range(3): a = i*math.tau/3+.9; K.tube('plain', (0, .28, -.56), (.24*math.sin(a), .01, -.56+.24*math.cos(a)), .010, STEEL, 3, 5)
        for q, d in (((-.36, .83, .06), (0, -.75, -.4)), ((.0, .34, .62), (0, .1, -1))): mic(K, q, d, BLK, None, None, .9) if K.q == 0 else None
        K.solid(-.72, 0, -.35, .74, .95, .46)
def amp(K, x, y, z, yaw=0., cab=(.74, .74, .36), head=True, cloth=lin('#3b3a38')):
    """guitar or bass amplifier: cabinet with speaker cloth, head with knobs"""
    w, h, d = cab
    with K.push(x, y, z, yaw):
        K.bbox('plain', -w/2, .04, -d/2, w/2, .04+h, d/2-.015, BLK, 0, .02); K.box('plain', -w/2+.035, .075, d/2-.015, w/2-.035, h+.005, d/2-.004, cloth, 0, 'Z')
        if K.q == 0:
            for a, b, c, e in ((-w/2+.02, .06, w/2-.02, .075), (-w/2+.02, h+.005, w/2-.02, h+.02)): K.box('plain', a, b, d/2-.015, c, e, d/2, OFFW, 1, 'xXYyZ')
            for sx in (1, -1): K.box('plain', sx*w/2, h*.55, -.06, sx*(w/2+.008), h*.68, .06, STEEL, 2); [K.lathe('plain', sx*(w/2-.07), 0, sz*(d/2-.07), [(.02, 0), (.024, .02), (.02, .045)], 6, RUB, 0) for sz in (1, -1)]
        if head:
            t = .05+h; K.bbox('plain', -w/2+.02, t, -d/2+.03, w/2-.02, t+.25, d/2-.07, BLK, 0, .015); K.box('plain', -w/2+.05, t+.04, d/2-.07, w/2-.05, t+.12, d/2-.058, lin('#b99b56'), 2, 'Z'); K.box('plain', -w/2+.05, t+.13, d/2-.07, w/2-.05, t+.225, d/2-.062, cloth, 0, 'Z')
            if K.q == 0: [K.disc('plain', (-w/2+.10+i*.062, t+.08, d/2-.046), (0, 0, 1), .014, BLK, 1, 7) for i in range(8)]; K.box('glow', w/2-.09, t+.07, d/2-.057, w/2-.075, t+.085, d/2-.052, (1., .12, .05), 0, 'Z'); K.tube('plain', (-.09, t+.255, 0), (.09, t+.255, 0), .012, BLK2, 1, 5)
        K.solid(-w/2, 0, -d/2, w/2, h+(.30 if head else .04), d/2)
def keyboard(K, x, y, z, yaw=0., w=1.28):
    """stage piano on a crossed stand; the player stands at local -Z"""
    with K.push(x, y, z, yaw):
        t = .90; K.bbox('plain', -w/2, t, -.15, w/2, t+.095, .16, BLK2, 1, .012); K.box('plain', -w/2+.05, t+.097, -.148, w/2-.05, t+.104, -.02, OFFW, 4, 'xXYzZ')
        if K.q == 0:
            n = 36; kw = (w-.10)/n
            for i in range(n):
                if i: K.box('plain', -w/2+.05+i*kw-.0012, t+.1045, -.147, -w/2+.05+i*kw+.0012, t+.1052, -.02, DRK, 0, 'Y')
                if i % 7 not in (2, 6) and i < n-1: X = -w/2+.05+(i+1)*kw; K.box('plain', X-.0062, t+.104, -.098, X+.0062, t+.115, -.02, BLK, 4, 'xXYz')
            K.box('plain', -.12, t+.096, .03, .12, t+.101, .11, lin('#1d3a52'), 4, 'Y'); [K.cyl('plain', sx*(.2+i*.045), t+.095, .06, .010, .012, 7, STEEL, 2) for sx in (1, -1) for i in range(5)]
        for sz in (1, -1): K.bar('plain', (-w*.36, .02, sz*.14), (w*.30, t-.01, sz*.14), .013, BLK, 1, 6); K.bar('plain', (w*.36, .02, sz*.14), (-w*.30, t-.01, sz*.14), .013, BLK, 1, 6)
        for sx in (1, -1): K.bar('plain', (sx*w*.36, .02, -.24), (sx*w*.36, .02, .24), .013, BLK, 1, 6)
        K.solid(-w/2, 0, -.16, w/2, 1., .17)
def guitar(K, x, y, z, yaw=0., col=lin('#b5521c'), bass=False):
    """electric guitar on a folding stand, leaning back"""
    k = 1.14 if bass else 1.
    with K.push(x, y, z, yaw):
        if K.q == 0:
            for sx in (1, -1): K.tube('plain', (0, .55, -.10), (sx*.17, .01, .12), .009, BLK, 1, 5); K.tube('plain', (sx*.12, .16, .06), (sx*.12, .17, .17), .010, BLK, 1, 5)
            K.tube('plain', (0, .55, -.10), (0, .01, -.24), .009, BLK, 1, 5)
        with K.push(0, .20, .10, 0, -.16):
            B = [(0, 0), (.10, .005), (.165, .06), (.17, .13), (.125, .20), (.125, .25), (.17, .33), (.15, .40), (.10, .375), (.05, .33), (-.05, .33), (-.09, .37), (-.135, .375), (-.15, .31), (-.115, .24), (-.12, .19), (-.165, .12), (-.155, .05), (-.09, .005)]; B = [(a*k, b*k) for a, b in B]
            if K.q: B = B[::3]
            P = Polygon(B); K.wallpoly('plain', P, col, 4, .02); K.wallpoly('plain', P, col, 4, -.02, back=True)
            for (a, b), (c, d) in zip(B, B[1:]+B[:1]): K.quad('plain', (a, b, .02), (a, b, -.02), (c, d, -.02), (c, d, .02), sh(col, .7), 4)
            K.box('plain', -.026, .22*k, .018, .026, .82*k, .036, lin('#4a2f1b'), 1); K.poly3('plain', [(-.03, .82*k, .03), (.03, .82*k, .03), (.05, .97*k, .02), (-.02, .99*k, .02)], col, 4); K.poly3('plain', [(-.02, .99*k, .012), (.05, .97*k, .012), (.03, .82*k, .012), (-.03, .82*k, .012)], col, 4)
            if K.q == 0: K.wallpoly('plain', Polygon([(.02, .07), (.10, .06), (.14, .13), (.10, .22), (.05, .24), (-.05, .24), (-.03, .12)]), OFFW, 1, .023); [K.box('plain', -.035, yy, .024, .035, yy+.022, .032, BLK, 1) for yy in (.12, .17)]; K.box('plain', -.03, .06, .024, .03, .075, .034, STEEL, 3); [K.box('plain', -.017+i*.0068, .07, .038, -.0162+i*.0068, .84*k, .0395, STEEL, 2, 'Z') for i in range(6)]
        K.solid(-.17, 0, -.2, .17, .9, .18)
# ================================================================ boxes and barriers of the crew
def case(K, x, y, z, w, h, d, yaw=0., col=lin('#22262c'), wheels=True, solid=True):
    """flight case: laminated panels, aluminium edges, ball corners, butterfly locks, castors"""
    g = .13 if wheels else 0.
    with K.push(x, y, z, yaw):
        K.box('plain', -w/2, g, -d/2, w/2, g+h, d/2, col, 1); e = .018
        if K.q == 0:
            for sx in (1, -1):
                for sz in (1, -1): K.box('plain', sx*(w/2+.004), g, sz*(d/2+.004), sx*(w/2-e), g+h, sz*(d/2-e), ALU, 2, 'xXzZ')
                for yy in (g-.004, g+h-e+.004): K.box('plain', sx*(w/2+.004), yy, -d/2, sx*(w/2-e), yy+e, d/2, ALU, 2, 'xXYy')
            for sz in (1, -1):
                for yy in (g-.004, g+h-e+.004): K.box('plain', -w/2, yy, sz*(d/2+.004), w/2, yy+e, sz*(d/2-e), ALU, 2, 'zZYy')
            for sx in (1, -1):
                for sz in (1, -1):
                    for yy in (g, g+h): K.lathe('plain', sx*(w/2-.008), yy-.026, sz*(d/2-.008), [(0, 0), (.032, .016), (.032, .036), (0, .052)], 5, GAL, 2, cap=False)
            m = g+h*.70; K.box('plain', -w/2-.006, m-.012, -d/2-.006, w/2+.006, m+.012, d/2+.006, ALU, 2, 'xXzZYy')
            for sx in (-.28, .28):
                for sz in (1, -1): K.box('plain', sx*w-.055, m-.07, sz*(d/2+.007), sx*w+.055, m+.045, sz*(d/2+.011), GAL2, 2); K.box('plain', sx*w-.022, m-.03, sz*(d/2+.011), sx*w+.022, m+.012, sz*(d/2+.022), STEEL, 3)
            for sx in (1, -1): K.box('plain', sx*(w/2+.007), g+h*.36, -.09, sx*(w/2+.012), g+h*.52, .09, GAL2, 2); K.tube('plain', (sx*(w/2+.025), g+h*.42, -.06), (sx*(w/2+.025), g+h*.42, .06), .009, BLK, 1, 5)
        if wheels and K.q < 2:
            for sx in (1, -1):
                for sz in (1, -1):
                    X, Z = sx*(w/2-.10), sz*(d/2-.10)
                    if K.q == 0:
                        with K.aim((X-.018, .05, Z), (1, 0, 0)): K.lathe('plain', 0, 0, 0, [(.05, 0), (.05, .036)], 9, lin('#2f4f7c'), 1, cap=2)
                        K.box('plain', X-.035, .095, Z-.045, X+.035, g, Z+.045, STEEL, 2, 'xXzZ'); K.box('plain', X-.026, .045, Z-.012, X-.021, .10, Z+.02, STEEL, 2, 'xzZ'); K.box('plain', X+.021, .045, Z-.012, X+.026, .10, Z+.02, STEEL, 2, 'XzZ')
                    else: K.box('plain', X-.02, 0, Z-.05, X+.02, g, Z+.05, BLK, 0, 'xXzZ')
        if solid: K.solid(-w/2, 0, -d/2, w/2, g+h, d/2)
def pitfence(K, a, b, col=lin('#b9bec1')):
    """crowd control barrier in front of a stage from a to b (x, z): one metre modules with sheet panel, round top rail, tread plate and braces. The crowd stands on the left of a -> b... panel side = local +Z"""
    L = math.dist(a, b); n = max(1, round(L)); w = L/n; yaw = math.atan2(-(b[1]-a[1]), b[0]-a[0])
    with K.push(a[0], 0, a[1], yaw):
        if K.q == 2: K.box('plain', 0, 0, -.03, L, 1.15, .03, sh(col, .8), 1, 'xXYzZ'); return
        for i in range(n):
            x0, x1 = i*w+.006, (i+1)*w-.006
            if K.q == 0:
                for x in (x0+.025, x1-.025): K.tube('plain', (x, .02, 0), (x, 1.10, 0), .024, col, 2, 7); K.tube('plain', (x, .72, -.02), (x, .06, -.92), .020, col, 2, 6); K.box('plain', x-.03, .008, -1.0, x+.03, .05, .02, col, 2, 'xXYzZ')
                K.box('plain', x0+.05, .10, -.006, x1-.05, .98, .010, sh(col, .62), 2, 'xXYyzZ'); [K.box('plain', x0+.09+k*(w-.18)/5, .14, .010, x0+.09+k*(w-.18)/5+.035, .94, .016, sh(col, .74), 2, 'xXYyZ') for k in range(6)]
                for y in (.36, .66): K.box('plain', x0+.05, y-.014, .010, x1-.05, y+.014, .022, sh(col, .9), 2, 'YyZ')
                K.box('plain', x0, .0, .03, x1, .018, .95, sh(col, .55), 1, 'xXYZ'); K.box('plain', x0, .018, .02, x1, .06, .035, col, 2, 'YZz'); K.tube('plain', (x0, 1.13, 0), (x1, 1.13, 0), .037, col, 2, 8, cap=True)
                for y in (.30, .85): K.cyl('plain', x1, y, 0, .016, .10, 6, STEEL, 2)
            else: K.box('plain', x0, .08, -.01, x1, .98, .015, sh(col, .95), 1, 'xXYzZ'); K.box('plain', x0, 1.09, -.035, x1, 1.16, .035, col, 2); K.box('plain', x0, 0, .03, x1, .018, .95, sh(col, .7), 1, 'YZ'); K.strip('plain', (x0+.03, .72, -.02), (x0+.03, .06, -.92), .04, (1, 0, 0), col, 2)
        K.solid(0, 0, -.10, L, 1.18, .06)
def flagpole(K, x, y, z, h, w=1.5, fh=1.05, yaw=0., wave=0., name='flag', base=True, col=OFFW, seed=1):
    """pole with a hanging, softly folded flag; the flags of one item share one print"""
    with K.push(x, y, z, yaw):
        K.tube('plain', (0, .02, 0), (0, h, 0), .022, col, 1, 8, r1=.016); K.lathe('plain', 0, h, 0, [(0, -.01), (.03, .012), (.034, .035), (.02, .06), (0, .068)], 8, lin('#c9a13a'), 3, cap=False)
        if base: K.lathe('plain', 0, 0, 0, [(.24, 0), (.24, .02), (.20, .05), (.05, .07), (.035, .16)], 12, BLK2, 1)
        r = random.Random(seed); a, b, c = r.uniform(0, 6), r.uniform(.8, 1.2), r.uniform(-.3, .3)
        def f(u, v):                                                                                # hangs from the pole and falls into folds towards the free end
            s_ = u*w; fall = .62*u*u*w*(1-wave); lean = 1-.52*u*(1-wave); return (.02+s_*lean, h-.05-(1-v)*fh-fall*(.9+.1*v), (.10*math.sin(u*9*b+a+v*1.3)+.05*math.sin(u*17+c+v*2))*min(1, u*3)*(1.25-.35*v))
        K.sheet('print', f, 14, 6, (1., 1., 1.), 0, name, w/fh)
