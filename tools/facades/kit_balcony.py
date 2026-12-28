"""kit_balcony.py - balconies. Every type has four pieces: _l (left end, x -1.5..1.6), _m (x -1.6..1.6, repeats), _r (right end) and _1 (alone, 3.0 m wide). Slab top y = 0, underside y = -0.16."""
from kit import *
from kit_mats import *
B = 1.6; E = 1.5; D = 1.2

def flat(g, m, poly, y, up=True, cell=.62, tone=None):
    """horizontal face from a polygon in (x, z)"""
    for p in polys(poly):
        Q = [p]
        if cell and g.hi:
            x0, z0, x1, z1 = p.bounds; nx, nz = max(1, round((x1-x0)/cell)), max(1, round((z1-z0)/cell)); Q = [q for i in range(nx) for j in range(nz) for q in polys(p.intersection(sbox(x0+(x1-x0)*i/nx, z0+(z1-z0)*j/nz, x0+(x1-x0)*(i+1)/nx, z0+(z1-z0)*(j+1)/nz)))]
        k = 1+g.j(m.var) if tone is None else tone
        for q in Q: v, t = triangulate(q); g.mesh(m, np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1 if up else -1, 0), t[:, ::-1] if up else t, k)

class Bal:
    def __init__(s, v, D=D, w=3.0):
        s.v = v; s.L, s.R = v in 'l1', v in 'r1'; s.x0 = (-w/2 if v == '1' else -E) if s.L else -B; s.x1 = (w/2 if v == '1' else E) if s.R else B; s.D = D
    def path(s, r=0., k=5, ins=0., back=0.):
        """outline in plan from the wall round the front, moved inwards by `ins`"""
        x0, x1, d = s.x0+(ins if s.L else 0), s.x1-(ins if s.R else 0), s.D-ins; r = max(0, r-ins) if r else 0; p = []
        if s.L: p += [(x0, back)]+([(x, z) for x, z in arc(x0+r, d-r, r, pi, pi/2, k)] if r else [(x0, d)])
        else: p += [(x0, d)]
        if s.R: p += ([(x, z) for x, z in arc(x1-r, d-r, r, pi/2, 0, k)] if r else [(x1, d)])+[(x1, back)]
        else: p += [(x1, d)]
        return p
    def poly(s, r=0., k=5, ins=0.):
        p = s.path(r, k, ins); a = ([(p[-1][0], 0)] if not s.R else [])+([(p[0][0], 0)] if not s.L else []); return Polygon(list(p)+a)
    def ends(s): return (not s.L and False, not s.R and False)
def bal(name, D=D, w=3.0, **o):
    def deco(f):
        for v in 'lmr1':
            gh = {'l':[(3.2, 0, 0, name+'_m')], 'm':[(3.2, 0, 0), (-3.2, 0, 0)], 'r':[(-3.2, 0, 0, name+'_m')], '1':[]}[v]; q = Bal(v, D, w)
            mod(f'{name}_{v}', kind='balcony', tint=o.get('tint', 'paint'), tags=['balcony', name[4:]]+o.get('tags', []), ghost=gh, dist=1.5, origin='floor', span=[q.x0, q.x1], ends=[q.L, q.R], **o.get('meta', {}))(lambda g, v=v: f(g, Bal(v, D, w)))
        return f
    return deco
def spots(b, step, edge=.0):
    """evenly spaced positions along the front, seamless over the repeating border"""
    x0, x1 = b.x0+(edge if b.L else 0), b.x1-(edge if b.R else 0)
    if not b.L and not b.R: n = max(1, round(3.2/step)); return [-B+3.2*(i+.5)/n for i in range(n)]
    n = max(1, round((x1-x0)/step)); a = 0 if b.L else .5; e = 0 if b.R else .5; m = n+(1 if b.L and b.R else 0); s = (x1-x0)/(n if b.L and b.R else n-.5 if False else n); 
    if b.L and b.R: return [x0+(x1-x0)*i/n for i in range(n+1)]
    s = (x1-x0)/(n+.5); return [x0+s*i for i in range(n+1)] if b.L else [x1-s*i for i in range(n+1)][::-1]
RAIL = M(SATIN, '#cfcdc5', t=2, var=.02, dust=.12); UNDER = PAINT.k(.97); LIP = .018
def slab(g, b, r=0., k=5, y0=-.16, under=UNDER, floor=TILE_FLOOR, ins=.0, cell=.55):
    P = b.poly(r, k, ins); flat(g, under, P, y0, False, cell); flat(g, floor, P, 0, True, 0)
def scupper(g, b, x, y=.030, drop=.13, m=PAINT, z=None):
    """drain spout with the dirty run below it"""
    z = b.D if z is None else z
    if g.lo: return
    g.tube(PVC_G.k(.9), [(x, y+.012, z-.02), (x, y-.004, z+.085)], .021, 6); g.poly(VOID.k(3), [(x+.018*cos(2*pi*i/6), y-.005+.018*sin(2*pi*i/6), z+.0862) for i in range(6)], (0, 0, 1)); g.stain(m, x, y-drop-.03, y-.012, .15, z+.0022, .74, 1.)
def fl(g, m, x, y, z, r=.032, ax='z', t=.006):
    """round foot of a post or rail"""
    if g.hi: P = [(r*cos(2*pi*i/8), r*sin(2*pi*i/8)) for i in range(8)]; g.poly(m, [(x+p, y+q, z+t) for p, q in P], (0, 0, 1)) if ax == 'z' else g.poly(m, [(x+p, y+t, z-q) for p, q in P], (0, 1, 0))
def rail(g, b, m, y, r, ins, n=8, fil=.09, k=3):
    p = [(x, y, z) for x, z in b.path(0, 1, ins, 0)]; g.tube(m, fillet(p, fil, k) if g.hi and fil else p, r, n if g.hi else 3)
    for on, q in ((b.L, p[0]), (b.R, p[-1])):
        if on: fl(g, m, q[0], q[1], 0, r*2.1)
def bpair(b, ins): return [(on, x, s) for on, x, s in ((b.L, b.x0+ins, -1), (b.R, b.x1-ins, 1)) if on]
def mid(b, l=.35): return {'m':(-.8, .8), '1':(b.x0+l, b.x1-l), 'l':(b.x0+l, .8), 'r':(-.8, b.x1-l)}[b.v]

@bal('bal_curve', tags=['bauhaus'])
def bal_curve(g, b):     # rounded corners, long slot under the top band
    r, k = .60, (7 if g.hi else 2); slab(g, b, r, k, ins=.05); p = b.path(r, k)
    g.sweep(PAINT, chamfer(-.105, -.16-LIP, 0, .625, .012, (0, 1, 1, 1)) if g.hi else [(-.10, -.17), (0, -.17), (0, .625), (-.10, .625)], p, caps=(0, 0)); g.sweep(PAINT, chamfer(-.115, .775, .010, .985, .016), p, caps=(0, 0))
    for x in spots(b, .8 if g.hi else 1.6, r+.04): g.box(PAINT_D, x-.040, .62, b.D-.088, x+.040, .78, b.D-.016, 0, 'yY')
    if g.hi:
        for on, x, s in bpair(b, .0525): g.box(PAINT_D, x-.034, .62, .24, x+.034, .78, .32, 0, 'yY')
        for x in ((-.8, .8) if b.v == 'm' else (.35,) if b.v == '1' else (.75*(1 if b.L else -1),)): scupper(g, b, x)
        g.stain(PAINT, spots(b, .8, r+.04)[-1]+.02, .24, .62, .10, b.D+.0022, .90, .5)
@bal('bal_solid', tags=['bauhaus', 'block'])
def bal_solid(g, b):     # thin slab that shows as a nose, solid wall, steel pipe on short posts
    slab(g, b, ins=.03); p = b.path(); g.sweep(PAINT, chamfer(-.10, -.16-LIP, .028, -.012, .009, (0, 1, 1, 0)), p, caps=(0, 0)); g.sweep(PAINT, chamfer(-.092, -.02, 0, .775, .011, (0, 0, 1, 1)), p, caps=(0, 0), skip=(0,)); rail(g, b, RAIL, .985, .0215, .046)
    for x in spots(b, .8 if g.hi else 1.6, .10): g.rod(RAIL, (x, .77, b.D-.046), (x, .968, b.D-.046), .011, 6); fl(g, RAIL, x, .775, b.D-.046, .027, 'y')
    for on, x, s in bpair(b, .046) if g.hi else (): g.rod(RAIL, (x, .77, .55), (x, .968, .55), .011, 6); fl(g, RAIL, x, .775, .55, .027, 'y')
    if g.hi: scupper(g, b, -.72 if b.v != 'r' else .72, .055, .10); g.stain(PAINT, .42, .36, .765, .22, b.D+.0042, .90, .4); g.patch(PAINT, -.15 if b.v in 'm1' else .5, .33, .42, .22, b.D+.002, 1. if False else .955)
@bal('bal_pipe', tags=['bauhaus'])
def bal_pipe(g, b):      # ship's railing: low wall and three pipes
    slab(g, b, ins=.05); g.sweep(PAINT, chamfer(-.11, -.16-LIP, 0, .30, .013, (0, 1, 1, 1)), b.path(), caps=(0, 0))
    for y in (.485, .725, .975): rail(g, b, RAIL, y, .0175 if y < .9 else .024, .055, 7 if y < .9 else 8, .10, 3)
    for x in spots(b, 1.05, .16):
        g.box(RAIL, x-.005, .30, b.D-.080, x+.005, .960, b.D-.034, 0, 'yY' if g.hi else 'yYzZ'); fl(g, RAIL, x, .30, b.D-.055, .042, 'y')
        if g.hi: [g.tube(RAIL.k(.97), [(x-.016, y, b.D-.055), (x+.016, y, b.D-.055)], .0255, 7) for y in (.485, .725)]; [g.poly(RUST, [(x+dx+.005*cos(q), .3085, b.D-.055+dz-.005*sin(q)) for q in np.arange(5)*2*pi/5], (0, 1, 0)) for dx in (-.026, .026) for dz in (-.012, .012)]
    for on, x, s in bpair(b, .055): g.box(RAIL, x-.022, .30, .52, x+.022, .960, .53, 0, 'yY')
    if g.hi: scupper(g, b, .52 if b.v != 'l' else .9, .035)
def pickets(g, b, m, y0, y1, step, w, i, lo=.215, wl=.0140):
    """square bars all round, evenly divided"""
    st, w = (step, w) if g.hi else (lo, wl-.002); zf = b.D-i
    for x in spots(b, st, i+st*.5 if g.hi else i+.1): g.box(m, x-w, y0, zf-w, x+w, y1, zf+w, 0, 'yYz' if g.hi else 'yYzxX')
    for on, x, s in bpair(b, i):
        n = max(2, round((zf-.03)/st))
        for j in range(1, n): z = zf*j/n; g.box(m, x-w, y0, z-w, x+w, y1, z+w, 0, 'yYz' if g.hi else 'yYzZ'+('X' if s < 0 else 'x'))
@bal('bal_bars', tags=['block'])
def bal_bars(g, b):      # the bent steel railing of the sixties
    slab(g, b, ins=.03); p0 = b.path(); g.sweep(PAINT, chamfer(-.075, -.16-LIP, 0, .040, .010, (0, 1, 1, 1)), p0, caps=(0, 0)); m = RAIL; i = .045; p = b.path(0, 1, i)
    if g.lo: g.sweep(m.k(.92), [(-.029, 1.040), (.029, 1.040), (.029, 1.004)][::-1], p, closed=False); g.sweep(m, [(.015, .090), (.015, .112)], p, closed=False)
    else: g.sweep(m, chamfer(-.024, 1.006, .024, 1.018, 0), p, caps=(0, 0)); g.sweep(m.k(.92), [(-.029, 1.016), (-.029, 1.030), (-.018, 1.040), (.018, 1.040), (.029, 1.030), (.029, 1.016)], p, caps=(0, 0)); g.sweep(m, chamfer(-.015, .095, .015, .107, 0), p, caps=(0, 0))
    pickets(g, b, m, .105, 1.008, .108, .0065, i)
    for x in () if g.lo else ((-1.2, 0., 1.2) if b.v == 'm' else (0.,) if b.v == '1' else (.4, 1.2) if b.L else (-1.2, -.4)): g.box(m, x-.013, .04, b.D-i-.030, x+.013, 1.008, b.D-i-.006 if False else b.D-i+.010, 0, 'yY'); fl(g, m, x, .040, b.D-i-.01, .034, 'y')
    for on, x, s in bpair(b, i): g.box(m, x-.019, .04, b.D-i-.019, x+.019, 1.008, b.D-i+.019, 0, 'yY')
    if g.hi: g.stain(PAINT, mid(b)[0]+.4, -.155, .03, .30, b.D+.0022, .84, 1.); g.stain(PAINT, mid(b)[1]-.1, -.155, .03, .20, b.D+.0022, .88, 1.)
@bal('bal_glass', tags=['modern'], meta=dict(clear=True))
def bal_glass(g, b):     # new house: thin clad edge, laminated glass between flat steel posts
    slab(g, b, ins=.012, floor=M(29, '#b9b5ab')); g.sweep(PAINT, chamfer(-.06, -.165, 0, .012, .004), b.path(), caps=(0, 0)); g.sweep(ALU_G, chamfer(-.07, .010, .008, .028, .003), b.path(), caps=(0, 0)); i = .060; zf = b.D-i; xs = spots(b, 1.07, .075); S = INOX_S; p = b.path(0, 1, i); g.sweep(S, chamfer(-.026, 1.045, .026, 1.070, .006), p, caps=(0, 0))
    def pane(a, c):      # a -> c runs to the right seen from outside
        a, c = np.array(a, float), np.array(c, float); t = unit(c-a); n = np.array([-t[2], 0, t[0]]); u = np.array([0, 1, 0]); q = n*.0065; y0, y1 = .085, 1.018
        g.quad(GLASS_C, a+u*y0+q, c+u*y0+q, c+u*y1+q, a+u*y1+q); g.hi and g.quad(GLASS_C, c+u*y0-q, a+u*y0-q, a+u*y1-q, c+u*y1-q)
        if g.hi: g.quad(GLASS_E, a+u*y1+q, c+u*y1+q, c+u*y1-q, a+u*y1-q); g.quad(GLASS_E, c+u*y0+q, a+u*y0+q, a+u*y0-q, c+u*y0-q); [g.box(S, *(np.minimum(v, w)-[.0]*3), *np.maximum(v, w), 0) for e, sg in ((a, 1), (c, -1)) for h in (.20, .86) for v, w in [(e-t*.018*sg-n*.016+u*h, e+t*.030*sg+n*.016+u*(h+.045))]]
    X = ([(b.x0, 0)] if not b.L else [])+[(x, .022) for x in xs]+([(b.x1, 0)] if not b.R else [])
    for (a, da), (c, dc) in zip(X, X[1:]): pane((a+da, 0, zf), (c-dc, 0, zf))
    for x in xs: g.box(S, x-(.006 if g.hi else .010), .026, zf-.030, x+(.006 if g.hi else .010), 1.046, zf+.030, 0, 'yY' if g.hi else 'yYz'); g.hi and g.box(S, x-.045, .026, zf-.045, x+.045, .036, zf+.045, 0, 'y')
    for on, x, s in bpair(b, i): pane((x, 0, .035) if s < 0 else (x, 0, zf-.05), (x, 0, zf-.05) if s < 0 else (x, 0, .035)); g.box(S, x-.022, .026, .004, x+.022, 1.046, .014, 0, 'yYz')
CB = M(8, '#a8a296', var=.03, dust=.12)
@bal('bal_block', tags=['block', 'office'])
def bal_block(g, b):     # heavy ribbed precast parapet of the seventies
    slab(g, b, ins=.05, under=CB, y0=-.17); p = b.path(); m = CB; g.sweep(m if g.hi else m.k(.90), chamfer(-.10, -.34, 0 if g.hi else .030, .885, .010, (1, 1, 0, 0)), p, caps=(0, 0)); g.sweep(m, chamfer(-.135, .88, .062, 1.015, .014), p, caps=(0, 0)); g.hi and g.sweep(m, chamfer(-.004, -.342, .052, -.225, .009, (0, 1, 1, 0)), p, caps=(0, 0))
    st = .152; w = .040
    if g.lo:      # the grooves between the ribs as dark stripes
        for x in spots(b, .30, .10): g.quad(m.k(.52), (x-.042, -.215, b.D+.034), (x+.042, -.215, b.D+.034), (x+.042, .87, b.D+.034), (x-.042, .87, b.D+.034))
    for x in spots(b, st, .07) if g.hi else (): g.ext(m, [(b.D, x-w), (b.D+.046, x-w*.62), (b.D+.046, x+w*.62), (b.D, x+w)], -.226, .881, 'y', closed=False, caps=(0, 0), crease=0)
    if g.hi:
        for on, x, s in bpair(b, 0):
            for j in range(7): z = .10+j*.152; P = [(b.x0-.046 if s < 0 else b.x1+.046, z+w*.62), (b.x0-.046 if s < 0 else b.x1+.046, z-w*.62)]; q = b.x0 if s < 0 else b.x1; R = [(q, z-w), P[1], P[0], (q, z+w)]; g.ext(m, [(zz, xx) for xx, zz in (R if s < 0 else R[::-1])], -.226, .881, 'y', closed=False, caps=(0, 0), crease=0)
        g.stain(m, mid(b)[1]-.35, -.335, -.235, .5, b.D+.0545, .75, 1.); g.stain(m, mid(b)[0]+.5, .89, 1.0, .35, b.D+.0645, .80, 1.)
H0, H1 = 2.60, 3.035     # closed balconies: lintel from H0 to the next slab
def lintel(g, b, t=.12, ins=.015):
    p = b.path(0, 1, ins); g.sweep(PAINT, chamfer(-t, H0, 0, H1, .010, (1, 1, 0, 0)), p, caps=(0, 0)); flat(g, PAINT_D, b.poly(0, 1, .10), H1-.04, False, .8)
def inside(g, b, c='#5d574e'):
    """dark room behind the gaps: back wall just in front of the facade"""
    x0, x1 = b.x0+(.10 if b.L else 0), b.x1-(.10 if b.R else 0); g.quad(M(MATT, c, var=0, dust=0), (x0, 0, .012), (x1, 0, .012), (x1, H1-.04, .012), (x0, H1-.04, .012), 4, 3)
def louvre(g, x0, x1, y0, y1, z, m, ang, pitch=.056, tone=1., loose=.0):
    """tilting plastic slats; ang(t) = opening angle at height t 0..1"""
    n = max(1, round((y1-y0)/pitch)); p = (y1-y0)/n; w = p*1.17
    if g.lo: a = ang(.5); g.quad(m.k(.90-.30*a), (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), tone=tone); return
    for i in range(n):
        t = (i+.5)/n; a = max(.10, ang(t)+g.j(.05)); h, d = .5*w*cos(a), .5*w*sin(a); y = y0+(i+.5)*p; k = tone*(1+g.j(m.var)); dy = g.j(.0016) if g.r.uniform() > loose else g.j(.016); f = lambda e: (0, sin(a+e), cos(a+e))
        g.mesh(m, [(x0, y-h-dy, z+d), (x1, y-h+dy, z+d), (x1, y+h+dy, z-d), (x0, y+h-dy, z-d)], [f(-.42), f(-.42), f(.30), f(.30)], [(0, 1, 2), (0, 2, 3)], k)
def tracks(g, b, m, y0, y1, w=.085):
    """aluminium channels the panels run in, bottom and top"""
    p = b.path(0, 1, .058)
    if g.hi: g.sweep(m, [(-w/2, y0), (w/2, y0), (w/2, y0+.034), (w/2-.005, y0+.034), (w/2-.005, y0+.012), (.003, y0+.012), (.003, y0+.030), (-.003, y0+.030), (-.003, y0+.012), (-w/2, y0+.012)][::1], p, caps=(0, 0), crease=20); g.sweep(m, chamfer(-w/2, y1-.045, w/2, y1, 0), p, caps=(0, 0))
    else: g.sweep(m, [(w/2, y0), (w/2, y0+.03)], p, closed=False); g.sweep(m, [(w/2, y1-.045), (w/2, y1)], p, closed=False)
def closed_base(g, b, h=.88):
    slab(g, b, ins=.05); g.sweep(PAINT, chamfer(-.105, -.16-LIP, 0, h, .011, (0, 1, 1, 1)), b.path(), caps=(0, 0)); lintel(g, b); inside(g, b)
def corner_post(g, b, m, y0, y1):
    for on, x, s in bpair(b, .058): g.box(m, x-.038, y0, b.D-.096, x+.038, y1, b.D-.020, .004, 'yY'); g.box(m, x-.030, y0, .012, x+.030, y1, .052, 0, 'yYz')
TR_F = M(SATIN, '#b9b8b2', t=0, var=.02)
@bal('bal_trissim', tags=['block', 'closed'], meta=dict(closed=True))
def bal_trissim(g, b):   # old balcony closed with sliding panels of plastic slats
    y0, y1 = .88, H0; closed_base(g, b, y0); tracks(g, b, TR_F, y0, y1); corner_post(g, b, TR_F, y0+.012, y1); zf = b.D-.058; xa = b.x0+(.10 if b.L else 0); xb = b.x1-(.10 if b.R else 0); w = (xb-xa)/4
    ST = {'l':[.16, .95, .14, None], 'm':[.62, .15, None, .13], 'r':[.14, None, .80, .15], '1':[.15, .14, .75, None]}[b.v]; SH = {'l':3, 'm':2, 'r':1, '1':3}[b.v]
    def panel(x0, x1, z, a, tone):
        g.ring(TR_F, x0, y0+.030, x1, y1-.040, .034, z-.012, z+.012, 0); f = (lambda t: a if a < .3 else (a if .30 < t < .80 else .2)); louvre(g, x0+.030, x1-.030, y0+.066, y1-.076, z, TRIS, f, .056, tone, .07 if a > .3 else .0)
    if g.lo:
        for i, a in enumerate(ST): x = xa+i*w; k = 1.08-.10*((a or 0) > .3); e = 0 if a is not None else w*.42*(1 if i else -1); u0, u1 = x-min(e, 0), x+w-max(e, 0); g.quad(TRIS, (u0, y0+.02, zf), (u1, y0+.02, zf), (u1, y1-.04, zf), (u0, y1-.04, zf), tone=k); e and g.quad(M(MATT, '#5d574e', var=0, dust=0).k(.55), *[(p, q, zf) for p, q in ((u1 if e > 0 else x, y0+.02), (x+w if e > 0 else u0, y0+.02), (x+w if e > 0 else u0, y1-.04), (u1 if e > 0 else x, y1-.04))]); R_ = x+w-.05 if i > 2 or ST[i+1] is not None else x+w*.52; (a or 0) > .3 and [g.quad(TRIS.k(.30), (x+.05, y, zf+.003), (R_, y, zf+.003), (R_, y+.022, zf+.003), (x+.05, y+.022, zf+.003)) for y in np.linspace(y0+(y1-y0)*.32, y0+(y1-y0)*.76, 7)]; (i or not b.L) and g.quad(TR_F, (x-.030, y0+.02, zf+.02), (x+.030, y0+.02, zf+.02), (x+.030, y1-.04, zf+.02), (x-.030, y1-.04, zf+.02))
        for on, x, s in bpair(b, .058):
            if on: P = [(x, y0+.03, .05), (x, y0+.03, b.D-.1), (x, y1-.04, b.D-.1), (x, y1-.04, .05)]; g.quad(TRIS, *(P if s < 0 else P[::-1]), tone=.95)
        return
    for i, a in enumerate(ST):
        x = xa+i*w; z = zf+(.020 if i % 2 else -.020)
        if a is None:     # this one is pushed behind its neighbour
            q = -1 if i else 1; panel(x+q*w*.55-.015, x+q*w*.55+w+.015, z+.0, .15, .93); continue
        panel(x-(.015 if i else 0), x+w+(.015 if i < 3 else 0), z, a, 1+(-.06, .03, .0, .05)[(i+len(b.v)+ord(b.v)) % 4])
    for on, x, s in bpair(b, .058):
        with g.at(x, 0, 0, ry=pi/2*s): X = sorted((-.055*s, -(b.D-.10)*s)); g.ring(TR_F, X[0], y0+.030, X[1], y1-.040, .034, -.012, .012, 0); louvre(g, X[0]+.030, X[1]-.030, y0+.066, y1-.076, 0, TRIS, lambda t: .16, .056 if g.hi else 1, .98)
    if g.hi: g.stain(PAINT, mid(b)[0]+.25, .40, .87, .34, b.D+.0022, .84, .8); g.stain(PAINT, mid(b)[1]-.3, .55, .87, .20, b.D+.0022, .86, .8); scupper(g, b, .15, .04)
@bal('bal_alu', tags=['block', 'closed'], meta=dict(closed=True))
def bal_alu(g, b):       # closed later with sliding aluminium windows, fixed lights above
    y0, y1, yt = .88, H0, 2.12; closed_base(g, b, y0); m = M(SATIN, '#d9d6cc', t=2, var=.012); tracks(g, b, m, y0, y1); corner_post(g, b, m, y0+.012, y1); zf = b.D-.058; p = b.path(0, 1, .058); g.sweep(m, chamfer(-.040, yt-.022, .040, yt+.022, .003), p, caps=(0, 0)); xa = b.x0+(.096 if b.L else 0); xb = b.x1-(.096 if b.R else 0); w = (xb-xa)/4; op = {'l':2, 'm':1, 'r':2, '1':2}[b.v]
    if g.lo:
        for s in range(-1, 2):
            if s == 0: g.quad(GLASS_D, (xa, y0+.03, zf), (xb, y0+.03, zf), (xb, y1-.04, zf), (xa, y1-.04, zf)); [g.box(m, xa+i*w-.034, y0+.03, zf-.01, xa+i*w+.034, y1-.04, zf+.03, 0, 'yYz') for i in range(0 if not b.L else 1, 4)]; e = xa+op*w+w*.60; g.quad(M(MATT, '#5d574e', var=0, dust=0).k(.34), (e, y0+.05, zf+.012), (e+w*.36, y0+.05, zf+.012), (e+w*.36, yt-.03, zf+.012), (e, yt-.03, zf+.012))
            elif (b.L if s < 0 else b.R): x = (b.x0+.058) if s < 0 else (b.x1-.058); P = [(x, y0+.03, .05), (x, y0+.03, b.D-.1), (x, y1-.04, b.D-.1), (x, y1-.04, .05)]; g.quad(GLASS_D, *(P if s < 0 else P[::-1]))
        return
    for i in range(4):
        x = xa+i*w; z = zf+(.018 if i % 2 else -.018); q = -w*.42 if i == op else 0; a, c = x-(.018 if i else 0)+q, x+w+(.018 if i < 3 else 0)+q
        g.ring(m, a, y0+.018, c, yt-.020, .044, z-.012, z+.012, .003 if g.hi else 0); g.quad(GLASS_D, (a+.040, y0+.058, z), (c-.040, y0+.058, z), (c-.040, yt-.060, z), (a+.040, yt-.060, z)); g.quad(GLASS_D, (x+.012, yt+.020, zf), (x+w-.012, yt+.020, zf), (x+w-.012, y1-.043, zf), (x+.012, y1-.043, zf))
        if i: g.box(m, x-.014, yt+.02, zf-.02, x+.014, y1-.04, zf+.022, 0, 'yYz')
        if g.hi: e = c-.022 if i % 2 == 0 else a+.022; g.box(RUBBER, e-.008, 1.42, z+.010, e+.008, 1.54, z+.020, 0, 'z')
    for on, x, s in bpair(b, .058):
        with g.at(x, 0, 0, ry=pi/2*s): X = sorted((-.055*s, -(b.D-.10)*s)); [(g.ring(m, X[0], u, X[1], v, .040, -.012, .012, 0), g.quad(GLASS_D, (X[0]+.035, u+.035, 0), (X[1]-.035, u+.035, 0), (X[1]-.035, v-.035, 0), (X[0]+.035, v-.035, 0))) for u, v in ((y0+.018, yt-.020), (yt+.020, y1-.040))]
    if g.hi: g.stain(PAINT, mid(b)[0]+.35, .45, .87, .26, b.D+.0022, .87, .8); g.stain(PAINT, mid(b)[1]-.15, .60, .87, .18, b.D+.0022, .88, .8); scupper(g, b, -.3, .04)
def iron_panel(g, b, i, y0=.08, y1=1.0, step=.115, m=IRON, curls=True):
    p = b.path(0, 1, i); g.sweep(m, chamfer(-.020, y1-.012, .020, y1, .003), p, caps=(0, 0)); w = .0065 if g.hi else .0110; st = step if g.hi else .20
    if g.hi: g.sweep(m, chamfer(-.011, y1-.13, .011, y1-.118, 0), p, caps=(0, 0)); g.sweep(m, chamfer(-.012, y0, .012, y0+.012, 0), p, caps=(0, 0))
    else: [g.sweep(m, [(.022, y), (.022, y+.018)], p, closed=False) for y in (y0, y1-.13)]
    for x in spots(b, st, i+.05): g.box(m, x-w, y0, b.D-i-w, x+w, y1-.012, b.D-i+w, 0, 'yYz' if g.hi else 'yYzxX')
    for on, x in ((b.L, b.x0+i), (b.R, b.x1-i)):
        if on:
            n = max(2, round((b.D-i)/st)) if g.hi else 1
            for j in range(n+1): z = max(.01, (b.D-i)*j/n); g.box(m, x-w, y0-(.08 if j in (n,) else 0), z-w, x+w, y1-.012, z+w, 0, 'yY' if g.hi else 'yYz')
    if g.hi and curls:
        for x in spots(b, st*2, i+.05+st/2): hoop(g, m, x, y1-.071, b.D-i+.0035, .044, .009, 10)
@bal('bal_french', D=.35, w=2.0, tags=['stone', 'french'])
def bal_french(g, b):
    flat(g, STONE, b.poly(0, 1, .0), 0, True, 0); flat(g, STONE, b.poly(0, 1, .0), -.09, False, 0); g.sweep(STONE, [(-.03, -.09), (-.02, -.055), (0, -.045), (0, 0)], b.path(), closed=False); iron_panel(g, b, .035)
def baluster(g, m, x, z, y0, y1, n=6):
    h = y1-y0; g.lathe(m, x, y0, z, [(.046, 0), (.046, .06*h), (.030, .10*h), (.054, .34*h), (.025, .76*h), (.046, .92*h), (.046, h)] if g.hi else [(.046, 0), (.034, h)], n, crease=64)
@bal('bal_stone', tags=['stone'])
def bal_stone(g, b):
    flat(g, STONE, b.poly(0, 1, .0), 0, True, 0); flat(g, PAINT, b.poly(0, 1, .06), -.16, False); g.sweep(STONE, [(-.06, -.16), (-.02, -.12), (.0, -.075), (.03, -.05), (.03, 0)], b.path(), closed=False)
    g.sweep(STONE, chamfer(-.13, 0, .0, .09, .008), b.path(), caps=(0, 0)); g.sweep(STONE, chamfer(-.155, .86, .025, .97, .014), b.path(), caps=(0, 0)); z = b.D-.065
    xs = [x for x in spots(b, .32 if g.hi else .36, .20)]
    for x in xs: baluster(g, STONE, x, z, .09, .865)
    for on, x in ((b.L, b.x0+.065), (b.R, b.x1-.065)):
        if on:
            g.box(STONE, x-.075, .085, z-.075, x+.075, .865, z+.075, .008, 'yY')
            for j in range(3 if g.hi else 2): baluster(g, STONE, x, z-.25-j*(.31 if g.hi else .46), .09, .865)
    for x in ([-.8, .8] if b.v == 'm' else [b.x0+.35, b.x1-.35] if b.v == '1' else [b.x0+.35, .8] if b.L else [-.8, b.x1-.35]): g.ext(STONE, [(-.16, .02), (-.16, .95), (-.22, .95), (-.26, .80), (-.30, .45), (-.42, .20), (-.55, .10), (-.58, .02)], x-.07, x+.07, 'x', crease=50)
