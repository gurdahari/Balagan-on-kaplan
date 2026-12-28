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
def slab(g, b, r=0., k=5, y0=-.16, under=PAINT, floor=TILE_FLOOR, ins=.0, lip=.0):
    P = b.poly(r, k, ins); flat(g, under, P, y0, False); flat(g, floor, P.buffer(-.004) if False else P, 0, True, 0)
def scupper(g, x, z, y=.03):
    if g.hi: g.tube(PVC_G, [(x, y+.01, z-.02), (x, y-.006, z+.075)], .021, 7); g.cyl(VOID, x, y-.0065, z+.0755, .017, .001, 7, axis='z')
def parapet(g, b, m, h, t, r=0., k=5, y0=-.175, bev=.014, cap=None):
    g.sweep(m, chamfer(-t, y0, 0, h, bev, (0, 1, 1, 1)), b.path(r, k), caps=(False, False))
def rail(g, b, m, y, r, ins, n=8, fil=.09):
    p = [(x, y, z) for x, z in b.path(0, 1, ins)]; g.tube(m, fillet(p, fil, 3) if g.hi else p, r, n)
    for on, q, sg in ((b.L, p[0], 1), (b.R, p[-1], 1)):
        if on and g.hi: g.cyl(m, q[0], q[1], .002, r*2.0, .008, 10, axis='z')
def side_spots(b, step, ins):
    n = max(1, round((b.D-ins)/step)); return [(b.D-ins)*(i)/n for i in range(1, n)]

@bal('bal_curve', tags=['bauhaus'])
def bal_curve(g, b):
    r, k = .62, (6 if g.hi else 2); slab(g, b, r, k, ins=.04)
    g.sweep(PAINT, chamfer(-.10, -.178, 0, .655, .014, (0, 1, 1, 1)), b.path(r, k), caps=(0, 0)); g.sweep(PAINT, chamfer(-.115, .80, .012, 1.0, .018), b.path(r, k), caps=(0, 0))
    for x in spots(b, .8, r+.05): g.box(PAINT_D, x-.045, .65, b.D-.085, x+.045, .805, b.D-.018, 0, 'yY')
    for on, x in ((b.L, b.x0+.05), (b.R, b.x1-.05)):
        if on: g.box(PAINT_D, x-.033, .65, .22, x+.033, .805, .31, 0, 'yY')
    for x in ([-.9, .9] if b.v == 'm' else [.4]): scupper(g, x, b.D)
@bal('bal_solid', tags=['bauhaus', 'block'])
def bal_solid(g, b):
    slab(g, b, ins=.03); g.sweep(PAINT, chamfer(-.10, -.16, .025, -.005, .008), b.path(), caps=(0, 0)); g.sweep(PAINT, chamfer(-.09, -.01, 0, .80, .012), b.path(), caps=(0, 0)); rail(g, b, STEEL_K, 1.0, .021, .045)
    for x in spots(b, .8, .12):
        g.rod(STEEL_K, (x, .79, b.D-.045), (x, .985, b.D-.045), .011, 6)
        if g.hi: g.cyl(STEEL_K, x, .80, b.D-.045, .028, .006, 8)
    scupper(g, -.7, b.D-.005)
@bal('bal_pipe', tags=['bauhaus'])
def bal_pipe(g, b):
    slab(g, b, ins=.03); g.sweep(PAINT, chamfer(-.11, -.175, 0, .30, .014, (0, 1, 1, 1)), b.path(), caps=(0, 0))
    for y in (.50, .74, .98): rail(g, b, STEEL_K, y, .019 if y < .9 else .024, .055)
    for x in spots(b, 1.0, .10): g.box(STEEL_K, x-.006, .29, b.D-.085, x+.006, .985, b.D-.035, 0, 'yY')
    for on, x in ((b.L, b.x0+.055), (b.R, b.x1-.055)):
        if on: g.box(STEEL_K, x-.025, .29, b.D*.45, x+.025, .985, b.D*.45+.012, 0, 'yY')
    scupper(g, .5, b.D)
@bal('bal_bars', tags=['block'])
def bal_bars(g, b):
    slab(g, b, ins=.02); g.sweep(PAINT, chamfer(-.06, -.16, 0, .045, .010), b.path(), caps=(0, 0)); m = M(SATIN, '#5b5f61', t=2, var=.03); i = .05
    p = b.path(0, 1, i); top = [(x, 1.03, z) for x, z in p]; low = [(x, .11, z) for x, z in p]
    g.sweep(m, chamfer(-.022, 1.015, .022, 1.032, .004), p, caps=(0, 0)); g.sweep(m, chamfer(-.012, .10, .012, .112, 0), p, caps=(0, 0)); step = .112 if g.hi else .4; w = .0065 if g.hi else .013
    xs = spots(b, step, i+.06)
    for x in xs: g.box(m, x-w, .11, b.D-i-w, x+w, 1.016, b.D-i+w, 0, 'yYz' if g.hi else 'yYzx')
    for on, x in ((b.L, b.x0+i), (b.R, b.x1-i)):
        if on:
            n = round((b.D-i)/step)
            for j in range(1, n): z = (b.D-i)*j/n; g.box(m, x-w, .11, z-w, x+w, 1.016, z+w, 0, 'yY'+('X' if x < 0 else 'x'))
            g.box(m, x-.014, .04, b.D-i-.014, x+.014, 1.016, b.D-i+.014, 0, 'yY')
    for x in ([-.8, .8] if b.v == 'm' else [.05]): g.box(m, x-.014, .04, b.D-i-.014, x+.014, 1.016, b.D-i+.014, 0, 'yY')
@bal('bal_glass', tags=['modern'])
def bal_glass(g, b):
    slab(g, b, ins=.01); g.sweep(PAINT, chamfer(-.05, -.16, 0, .03, .006), b.path(), caps=(0, 0)); i = .055; xs = spots(b, 1.07, .06); zf = b.D-i
    p = b.path(0, 1, i); g.sweep(INOX, chamfer(-.024, 1.03, .024, 1.055, .005), p, caps=(0, 0))
    def pane(a, c):
        a, c = np.array(a, float), np.array(c, float); t = unit(c-a); n = np.array([-t[2], 0, t[0]]); a, c = a+t*.03, c-t*.03; u = np.array([0, 1, 0]); q = n*.006
        g.quad(GLASS_C, a+u*.07+q, c+u*.07+q, c+u*1.015+q, a+u*1.015+q); g.quad(GLASS_C, c+u*.07-q, a+u*.07-q, a+u*1.015-q, c+u*1.015-q)
        if g.hi: g.quad(GLASS_E, a+u*1.015+q, c+u*1.015+q, c+u*1.015-q, a+u*1.015-q); g.quad(GLASS_E, c+u*.07+q, a+u*.07+q, a+u*.07-q, c+u*.07-q)
    X = ([b.x0] if not b.L else [])+xs+([b.x1] if not b.R else [])
    for a, c in zip(X, X[1:]): pane((a+(.0 if a in xs else -.03), 0, zf), (c+(.0 if c in xs else .03), 0, zf))
    for x in xs: g.box(INOX, x-.006, .03, zf-.025, x+.006, 1.031, zf+.025, 0, 'yY'); g.hi and g.box(INOX, x-.04, .03, zf-.045, x+.04, .042, zf+.045, .003, 'y')
    for on, x, sg in ((b.L, b.x0+i, 1), (b.R, b.x1-i, -1)):
        if on: pane((x, 0, .02) if sg > 0 else (x, 0, zf), (x, 0, zf) if sg > 0 else (x, 0, .02)); g.box(INOX, x-.02, .03, .01, x+.02, 1.031, .022, 0, 'yYz')
@bal('bal_block', tags=['block', 'office'])
def bal_block(g, b):
    slab(g, b, ins=.05, under=CONC_L); m = CONC_L; g.sweep(m, chamfer(-.10, -.32, 0, .90, .010), b.path(), caps=(0, 0)); g.sweep(m, chamfer(-.13, .895, .055, 1.02, .014), b.path(), caps=(0, 0)); g.sweep(m, chamfer(-.0, -.32, .045, -.20, .008), b.path(), caps=(0, 0))
    for x in spots(b, .16 if g.hi else .8, .05): g.ext(m, [(x-.035, b.D-.002), (x+.035, b.D-.002), (x+.022, b.D+.042), (x-.022, b.D+.042)] if False else [(b.D-.002, x-.035), (b.D+.042, x-.022), (b.D+.042, x+.022), (b.D-.002, x+.035)], -.20, .895, 'y', closed=False, caps=(0, 0), crease=0)
def closed_top(g, b, h=3.03):
    flat(g, PAINT, b.poly(0, 1, .02), h-.05, False, 0); flat(g, PAINT, b.poly(0, 1, .02), h, True, 0); g.sweep(PAINT, [(0, h-.05), (0, h)][::-1] if False else [(0, h), (0, h-.05)], b.path(0, 1, .02), closed=False)
@bal('bal_trissim', tags=['block', 'closed'])
def bal_trissim(g, b):
    slab(g, b, ins=.03); g.sweep(PAINT, chamfer(-.10, -.172, 0, .88, .012, (0, 1, 1, 1)), b.path(), caps=(0, 0)); closed_top(g, b); m, z = TRIS_G, b.D-.05
    y0, y1 = .88, 2.98; g.sweep(m, chamfer(-.045, y0, .035, y0+.035, .004), b.path(0, 1, .045), caps=(0, 0)); g.sweep(m, chamfer(-.045, y1-.05, .035, y1, .004), b.path(0, 1, .045), caps=(0, 0))
    def panel(x0, x1, zz, ajar):
        g.ring(m, x0, y0+.035, x1, y1-.05, .042, zz-.012, zz+.012, .003, back=False); tone = 1+g.j(.05); n = 34 if g.hi else 1; ya, yb = y0+.077, y1-.092; p = (yb-ya)/n
        if g.lo: g.quad(TRIS.k(.9), (x0+.04, ya, zz), (x1-.04, ya, zz), (x1-.04, yb, zz), (x0+.04, yb, zz)); return
        for i in range(n):
            y = ya+i*p; a = ajar(i/n); d = .018*sin(a); h = .5*p*1.12*cos(a); ym = y+p/2; k = tone*(1+g.j(.03))
            g.quad(TRIS, (x0+.04, ym-h, zz+d+.002), (x1-.04, ym-h, zz+d+.002), (x1-.04, ym+h, zz-d+.002), (x0+.04, ym+h, zz-d+.002), tone=k)
    x = b.x0+(.06 if b.L else 0); e = b.x1-(.06 if b.R else 0); w = (e-x)/4; op = {'l':2, 'm':1, 'r':0, '1':3}[b.v]
    for i in range(4):
        a = x+i*w; sh = 0
        if i == op: continue
        if i == (op+1) % 4: sh = -w*.35 if i else w*.35
        panel(a+sh-.02, a+sh+w+.02, z+(.013 if i % 2 else -.013), (lambda t: 1.0 if .35 < t < .72 else .25) if i % 2 else (lambda t: .22))
    for on, xx, sg in ((b.L, b.x0+.05, 1), (b.R, b.x1-.05, -1)):
        if on:
            g.box(TRIS_G, xx-.025, y0, .002, xx+.025, y1, .04, .003, 'yYz'); g.box(TRIS_G, xx-.03, y0, z-.03, xx+.03, y1, z+.03, .004, 'yY')
            with g.at(xx, 0, 0, ry=-pi/2*sg):
                n = 17 if g.hi else 1; ya, yb = y0+.04, y1-.05; p = (yb-ya)/n; X0, X1 = (.04, z-.03) if sg > 0 else (-z+.03, -.04)
                for i in range(n): g.quad(TRIS if g.hi else TRIS.k(.9), (X0, ya+i*p, .006), (X1, ya+i*p, .006), (X1, ya+i*p+p*.96, -.002), (X0, ya+i*p+p*.96, -.002))
@bal('bal_alu', tags=['block', 'closed'])
def bal_alu(g, b):
    slab(g, b, ins=.03); g.sweep(PAINT, chamfer(-.10, -.172, 0, .88, .012, (0, 1, 1, 1)), b.path(), caps=(0, 0)); closed_top(g, b); m, z = ALU_W, b.D-.05; y0, y1 = .88, 2.98
    g.sweep(m, chamfer(-.045, y0, .040, y0+.045, .005), b.path(0, 1, .045), caps=(0, 0)); g.sweep(m, chamfer(-.045, y1-.05, .040, y1, .005), b.path(0, 1, .045), caps=(0, 0)); yt = 2.45; g.sweep(m, chamfer(-.03, yt-.025, .030, yt+.025, .004), b.path(0, 1, .045), caps=(0, 0))
    x = b.x0+(.06 if b.L else 0); e = b.x1-(.06 if b.R else 0); w = (e-x)/4
    for i in range(4):
        a, c, zz = x+i*w, x+(i+1)*w, z+(.014 if i % 2 else -.012); g.ring(m, a-.015, y0+.045, c+.015, yt-.025, .045, zz-.012, zz+.012, .003); g.quad(GLASS_D, (a+.028, y0+.088, zz), (c-.028, y0+.088, zz), (c-.028, yt-.068, zz), (a+.028, yt-.068, zz)); g.quad(GLASS_F, (a, yt+.02, z-.002), (c, yt+.02, z-.002), (c, y1-.045, z-.002), (a, y1-.045, z-.002))
        if i % 2 == 0 and i: g.box(m, a-.02, yt, z-.02, a+.02, y1-.04, z+.02, .003, 'yYz')
    for on, xx, sg in ((b.L, b.x0+.05, 1), (b.R, b.x1-.05, -1)):
        if on:
            g.box(m, xx-.03, y0, z-.03, xx+.03, y1, z+.03, .004, 'yY'); g.box(m, xx-.025, y0, .002, xx+.025, y1, .04, .003, 'yYz'); q = [(xx, y0+.04, .04), (xx, y0+.04, z-.03), (xx, y1-.04, z-.03), (xx, y1-.04, .04)]; g.quad(GLASS_D, *(q if sg < 0 else q[::-1]), n=(-sg, 0, 0)) if False else g.quad(GLASS_D, *(q[::-1] if sg < 0 else q))
def iron_panel(g, b, i, y0=.08, y1=1.0, step=.115, m=IRON, curls=True):
    p = b.path(0, 1, i); g.sweep(m, chamfer(-.020, y1-.012, .020, y1, .003), p, caps=(0, 0)); g.sweep(m, chamfer(-.008, y1-.13, .008, y1-.118, 0), p, caps=(0, 0)); g.sweep(m, chamfer(-.010, y0, .010, y0+.012, 0), p, caps=(0, 0)); w = .007 if g.hi else .012; st = step if g.hi else .4
    for x in spots(b, st, i+.05): g.box(m, x-w, y0, b.D-i-w, x+w, y1-.012, b.D-i+w, 0, 'yYz' if g.hi else 'yYzx')
    for on, x in ((b.L, b.x0+i), (b.R, b.x1-i)):
        if on:
            n = max(2, round((b.D-i)/st))
            for j in range(n+1): z = max(.01, (b.D-i)*j/n); g.box(m, x-w, y0-(.08 if j in (n,) else 0), z-w, x+w, y1-.012, z+w, 0, 'yY')
    if g.hi and curls:
        for x in spots(b, st*2, i+.05+st/2): g.tube(m, [(x+.045*cos(a), y1-.071+.045*sin(a), b.D-i) for a in np.linspace(0, 2*pi, 9)[:-1]], .0045, 3, closed=True)
@bal('bal_french', D=.35, w=2.0, tags=['stone', 'french'])
def bal_french(g, b):
    flat(g, STONE, b.poly(0, 1, .0), 0, True, 0); flat(g, STONE, b.poly(0, 1, .0), -.09, False, 0); g.sweep(STONE, [(0, 0), (0, -.045), (-.02, -.055), (-.03, -.09)], b.path(), closed=False); iron_panel(g, b, .035)
def baluster(g, m, x, z, y0, y1, n=7):
    h = y1-y0; g.lathe(m, x, y0, z, [(.045, 0), (.045, .05*h), (.030, .09*h), (.052, .30*h), (.048, .42*h), (.024, .72*h), (.030, .88*h), (.045, .93*h), (.045, h)] if g.hi else [(.042, 0), (.036, h)], n, crease=60)
@bal('bal_stone', tags=['stone'])
def bal_stone(g, b):
    flat(g, STONE, b.poly(0, 1, .0), 0, True, 0); flat(g, PAINT, b.poly(0, 1, .06), -.16, False); g.sweep(STONE, [(.03, 0), (.03, -.05), (.0, -.075), (-.02, -.12), (-.06, -.16)], b.path(), closed=False)
    g.sweep(STONE, chamfer(-.13, 0, .0, .09, .008), b.path(), caps=(0, 0)); g.sweep(STONE, chamfer(-.155, .86, .025, .97, .014), b.path(), caps=(0, 0)); z = b.D-.065
    xs = [x for x in spots(b, .29 if g.hi else .4, .20)]
    for x in xs: baluster(g, STONE, x, z, .09, .865)
    for on, x in ((b.L, b.x0+.065), (b.R, b.x1-.065)):
        if on:
            g.box(STONE, x-.075, .085, z-.075, x+.075, .865, z+.075, .008, 'yY')
            for j in range(3 if g.hi else 2): baluster(g, STONE, x, z-.24-j*(.29 if g.hi else .4), .09, .865)
    for x in ([-.8, .8] if b.v == 'm' else [b.x0+.35, b.x1-.35] if b.v == '1' else [b.x0+.35, .8] if b.L else [-.8, b.x1-.35]): g.ext(STONE, [(-.16, .02), (-.16, .95), (-.22, .95), (-.26, .80), (-.30, .45), (-.42, .20), (-.55, .10), (-.58, .02)], x-.07, x+.07, 'x', crease=50)
