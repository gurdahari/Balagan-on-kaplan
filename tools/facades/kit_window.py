"""kit_window.py - parts around windows. Origin of everything with a size suffix: bottom centre of the OPENING on the wall plane (also boxes and awnings, they are modelled where they belong).
_s 1.2x1.2, _m 1.6x1.2, _n 0.6x1.2, _d 1.6x2.2 m."""
from kit import *
from kit_mats import *
SZ = {'s':(1.2, 1.2), 'm':(1.6, 1.2), 'n':(.6, 1.2), 'd':(1.6, 2.2)}
def win(name, **o):
    def deco(f):
        for k, (w, h) in SZ.items(): mod(f'{name}_{k}', kind='wall', tint=o.get('tint', 'none'), tags=['window']+o.get('tags', []), dist=o.get('dist', .6), origin='opening', opening=[w, h])(lambda g, w=w, h=h, k=k: f(g, w, h, k))
        return f
    return deco
FR = M(SATIN, '#dedbd1', t=1, var=.012); GASK = M(MATT, '#2f3031', var=0, dust=.05)
def sash(g, m, x0, y0, x1, y1, z, w=.042, glass=GLASS_D, t=.024):
    """sliding wing: profile frame, black gasket, glass set back"""
    g.ring(m, x0, y0, x1, y1, w, z, z+t, .003); q = .005 if g.hi else -.004
    if g.hi: g.ring(GASK, x0+w-.001, y0+w-.001, x1-w+.001, y1-w+.001, .007, z+.008, z+t-.009, 0)
    g.quad(glass, (x0+w+q, y0+w+q, z+.009), (x1-w-q, y0+w+q, z+.009), (x1-w-q, y1-w-q, z+.009), (x0+w+q, y1-w-q, z+.009))

@win('win_frame', tint='free')
def win_frame(g, w, h, k):
    m = FR; f = .040; n = 1 if k == 'n' else 2; W = (w-2*f)/n
    if g.lo: g.quad(GLASS_D, (-w/2+.02, .02, .012), (w/2-.02, .02, .012), (w/2-.02, h-.02, .012), (-w/2+.02, h-.02, .012)); [g.box(m, x0, y0, 0, x1, y1, .05, 0, 'z'+s) for x0, y0, x1, y1, s in ((-w/2, 0, w/2, .075, 'xXy'), (-w/2, h-.075, w/2, h, 'xXY'), (-w/2, .075, -w/2+.075, h-.075, 'xyY'), (w/2-.075, .075, w/2, h-.075, 'XyY'))]; n > 1 and g.quad(m, (-.03, .07, .046), (.03, .07, .046), (.03, h-.07, .046), (-.03, h-.07, .046)); return
    g.ring(m, -w/2, 0, w/2, h, f, .0, .058, .004)
    if n == 1: sash(g, m, -w/2+f-.004, f-.006, w/2-f+.004, h-f+.006, .014, .040)
    else:      # two wings on two tracks, the front one a hand's breadth open now and then
        o = .0 if k != 'd' else .035
        for i in range(2): a = -w/2+f+i*W; sash(g, m, a-(.022 if i else .004), f-.004, a+W+(.022 if not i else .004), h-f+.004, .004+(.026 if i else 0), .044)
    if g.hi:
        if n > 1: g.box(GASK, -.014, h*.46, .050, .006, h*.46+.115, .0605, .002, 'z'); [g.box(m.k(.45), -w/2+f+.02, y, .0575 if False else .044, w/2-f-.02, y+.003, .0592, 0, 'zxXyY') for y in ()]
        for x in (-w*.30, w*.30) if n > 1 else (0,): g.box(VOID.k(2.5), x-.018, .012, .0572, x+.018, .020, .0602, 0, 'zxXyY')       # drain slots of the bottom track
@win('win_sill', tint='none')
def win_sill(g, w, h, k):
    x = w/2+.05; g.ext(MARBLE, [(0, 0), (.0, .070), (-.006, .076), (-.030, .076), (-.036, .070), (-.038, 0)], -x, x, 'x', skip=(5,) if g.hi else ())
    if g.hi: g.quad(MARBLE.k(.45), (-x+.03, -.040, .058), (x-.03, -.040, .058), (x-.03, -.039, .066), (-x+.03, -.039, .066)); g.quad(MARBLE.k(.6), (w*.11-.0012, -.034, .0785), (w*.11+.0012, -.034, .0785), (w*.11+.0012, -.006, .0785), (w*.11-.0012, -.006, .0785)); g.quad(MARBLE.k(.6), (w*.11-.0012, .0025, .068), (w*.11+.0012, .0025, .068), (w*.11+.0012, .0025, .004), (w*.11-.0012, .0025, .004))      # drip groove, joint of two slabs
def slats(g, m, x0, x1, y0, y1, z, pitch=.050, bulge=.0075, ajar=False, gapat=None, tilt=0., dark=.60):
    """roller shutter curtain: convex plastic slats that throw a soft line of shade on the next one; no two exactly alike"""
    if g.lo: g.quad(m.k(.95 if not ajar else .84), (x0, y0, z+.004), (x1, y0, z+.004), (x1, y1, z+.004), (x0, y1, z+.004)); return
    n = max(1, round((y1-y0)/pitch)); p = (y1-y0)/n; e = .10 if not ajar else .17
    if gapat is not None: g.quad(TRIS_B, (x0, y0, z-.0022), (x1, y0, z-.0022), (x1, y1, z-.0022), (x0, y1, z-.0022))
    for i in range(n):
        y = y1-(i+1)*p; d = g.j(.0010); s = g.j(.0010)+tilt*(1-i/n); k = 1+g.j(m.var)-(.05 if g.r.uniform() < .08 else 0); lift = .013 if gapat == i else 0; V, N, I, C = [], [], [], []
        for q, (yy, zz, ny, nz, c) in enumerate(((y+lift, .0, -.75, .66, dark if not ajar else dark*.6), (y+lift+(p-lift)*e, bulge*.72, -.35, .93, .97), (y+p, .0010, .38, .92, .93))): V += [(x0, yy-s, z+zz+d), (x1, yy+s, z+zz+d)]; N += [(0, ny, nz)]*2; C += [c, c]; I += [(2*q-2, 2*q-1, 2*q+1), (2*q-2, 2*q+1, 2*q)] if q else []
        g.mesh(m, V, N, I, k, C)
def roller(g, w, h, part, z=.063, ajar=False, tilt=0., gapat=None):
    """guide rails, curtain down over `part` of the height, bottom bar with its two stops"""
    G = .032; x = w/2; full = part >= 1
    for s in (-1, 1):
        a, b = (s*x, s*(x-G)); g.box(TRIS_G, min(a, b), 0, z-.018, max(a, b), h, z+.022, .003, 'yz')
        if g.hi: q = s*(x-G*.5); g.quad(TRIS_G.k(.55), (q-.0016, .01, z+.0242), (q+.0016, .01, z+.0242), (q+.0016, h-.01, z+.0242), (q-.0016, h-.01, z+.0242))
    y0 = .003 if full else h*(1-part); A, B = (-x+G-.002, y0-tilt), (x-G+.002, y0+tilt)
    if g.lo: g.quad(TRIS_G, (A[0], y0, z+.012), (B[0], y0, z+.012), (B[0], y0+.045, z+.012), (A[0], y0+.045, z+.012))
    else:
        g.bar(TRIS_G, (A[0], A[1]+.0225, z+.001), (B[0], B[1]+.0225, z+.001), .024, .045, .005, caps=False)
        for s in (-1, 1): X = s*(x-G-.13); Y = y0+s*tilt*.7; g.box(RUBBER, X-.017, Y+.006, z+.010, X+.017, Y+.034, z+.026, .003, 'z')
    slats(g, TRIS, A[0], B[0], y0+.043, h, z, .050 if h < 2 else .055, .0075, ajar, gapat, tilt)
TILT = {'s':.004, 'm':-.0055, 'n':.0015, 'd':.0035}
@win('tris_half', tint='none')
def tris_half(g, w, h, k): roller(g, w, h, {'s':.46, 'm':.40, 'n':.52, 'd':.38}[k], tilt=TILT[k])
@win('tris_full', tint='none')
def tris_full(g, w, h, k): roller(g, w, h, 1.)
@win('tris_low', tint='none')
def tris_low(g, w, h, k): roller(g, w, h, {'s':.82, 'm':.86, 'n':.78, 'd':.90}[k], ajar=True, tilt=-.6*TILT[k], gapat={'s':7, 'm':12, 'n':None, 'd':19}[k])
@win('tris_box', tint='none')
def tris_box(g, w, h, k):
    m = TRIS_G; x = w/2+.022; H = .235; g.box(m, -x, h+.002, 0, x, h+H, .080, .007, 'z')
    if g.hi:
        for y in (h+.062, h+H-.045): g.box(m.k(.58), -x+.008, y-.0018, .070, x-.008, y+.0018, .0822, 0, 'zxXyY')
        for sx in (-1, 1): [g.poly(m.k(.5), [(sx*(x-.05)+.006*cos(q), h+H*.5+.006*sin(q), .0822) for q in np.arange(6)*pi/3], (0, 0, 1))]
        g.stain(m, x*.3, h+.07, h+H-.05, w*.4, .0821, .90, .6)
@win('awning_fold', tint='free')
def awning_fold(g, w, h, k):
    m = M(23, MEAN[23], t=1, var=.02); W = w/2+.14; d = .78; y1 = h+.20; y0 = h-.22; n = 6 if g.hi else 2; V, C = [], []
    g.box(ALU_WD, -W, y1-.02, 0, W, y1+.075, .085, .012, 'z')
    for s in (1, -1):
        V = [(-W+2*W*i/n, y1+(y0-y1)*j/3-(.012*sin(pi*j/3) if s > 0 else .012*sin(pi*j/3)+.003), .08+(d-.08)*j/3) for j in range(4) for i in range(n+1)]; w_ = n+1; I = [t for j in range(3) for i in range(n) for t in ((j*w_+i, j*w_+w_+i, j*w_+w_+i+1), (j*w_+i, j*w_+w_+i+1, j*w_+i+1))]; N = unit((0, d, y1-y0))*s; g.mesh(m, V, N, I if s > 0 else [t[::-1] for t in I], 1. if s > 0 else .8)
    sc = g.hi and k in 'sn'; nv = max(4, round(2*W/.21)) if sc else 12 if g.hi else 1
    if sc:      # scalloped valance with a darker border
        for i in range(nv):
            a, b = -W+2*W*i/nv, -W+2*W*(i+1)/nv; P = [(a, y0+.012), (a, y0-.105)]+[((a+b)/2-(b-a)/2*cos(pi*u/4), y0-.105-.055*sin(pi*u/4)) for u in (1, 2, 3)]+[(b, y0-.105), (b, y0+.012)]; zf = [d+.004+.006*(y0+.012-y)/.17+.006*sin(x*9) for x, y in P]
            for sg in (1, -1): V = [(x, y, z-(.0 if sg > 0 else .0025)) for (x, y), z in zip(P, zf)]; g.poly(m, V if sg > 0 else V[::-1], (0, 0, sg), 1.02 if sg > 0 else .8)
        nv = 0
    for i in range(nv):
        a, c = -W+2*W*i/nv, -W+2*W*(i+1)/nv; k_ = 1+(.05 if i % 2 else -.03); z = d+.004
        g.quad(m, (a, y0-.17, z+.006), (c, y0-.17, z+.006), (c, y0+.012, z), (a, y0+.012, z), two=True, tone=k_)
    g.rod(ALU_WD, (-W, y0, d), (W, y0, d), .013, 6)
    for s in (-1, 1): g.rod(ALU_WD, (s*(W-.03), y0, d-.01), (s*(W-.03), h-.42, .012), .011, 6); g.hi and g.box(ALU_WD, s*(W-.03)-.025, h-.47, 0, s*(W-.03)+.025, h-.37, .016, .003, 'z')
@win('awning_plastic', tint='free')
def awning_plastic(g, w, h, k):
    m = M(SATIN, '#cfcabb', t=1, var=.03); W = w/2+.12; d = .62; y1 = h+.17; n = 6 if g.hi else 2; P = [(y1-.34*(1-cos(pi/2*i/n)), .01+d*sin(pi/2*i/n)) for i in range(n+1)]; ribs = round(2*W/.18) if g.hi else 1
    for s in (1, -1): g.ext(m if s > 0 else m.k(.8), [(p[0]-(0 if s > 0 else .004), p[1]) for p in P][::s], -W, W, 'x', closed=False, crease=60)
    if g.hi:
        for i in range(ribs+1): x = -W+2*W*i/ribs; g.ext(m.k(.93), [(p[0]+.006, p[1]+.003) for p in P], x-.008, x+.008, 'x', closed=False, crease=60)
    for x in (-W+.05, W-.05): g.bar(GALV, (x, y1-.33, d-.02), (x, h-.24, .01), .012, .022); g.bar(GALV, (x, y1-.015, .02), (x, y1-.33, d-.02), .012, .016) if False else None
GRL = M(SATIN, '#cfccc2', t=2, var=.03); GRD = M(SATIN, '#4b4d4d', t=2, var=.03)
@win('bars_a', tint='none', tags=['bars'])
def bars_a(g, w, h, k):      # flat grille: square bars pushed through two or three flat ones, held by lugs in the plaster
    m = GRL; x = w/2+.03; z = .060; st = .108 if g.hi else .16; r = .0062 if g.hi else .0095; n = round((2*x-.06)/st); Y = [.055, h/2, h-.055] if h < 2 else [.055, h*.35, h*.67, h-.055]
    if g.lo: Y = [Y[0], Y[-1]]
    for y in Y: g.box(m, -x, y-.0125, z-.004, x, y+.0125, z+.0035, 0, '' if g.hi else 'xXyYz')
    for i in range(n+1): a = -(x-.03)+(2*x-.06)*i/n; g.box(m, a-r, .008, z-r, a+r, h-.008, z+r, 0, 'yYz' if g.hi else 'yYzxX')
    if g.hi:
        for s in (-1, 1):
            for y in (Y[0], Y[-1]): X = s*(x-.022); g.box(m, X-.011, y-.011, 0, X+.011, y+.011, z-.0045, 0, 'zZ'); g.poly(RUST, [(X+.034*cos(q)*.8, y+.030*sin(q), .0022) for q in np.arange(8)*pi/4], (0, 0, 1), tone=1.15)
@win('bars_b', tint='none', tags=['bars'])
def bars_b(g, w, h, k):      # basket: stands off the wall, belly bars at the bottom, room for pots
    m = GRD; x = w/2+.03; z = .245; st = .125 if g.hi else .15; r = .0062 if g.hi else .0095; n = round(2*x/st); Y = [-.02, h*.30, h*.70, h+.02]
    if g.lo:
        for y in Y: g.box(m, -x, y-.011, z-.01, x, y+.011, z+.0125, 0, 'xXyYz')
        for i in range(n+1): a = -x+2*x*i/n; g.box(m, a-r, Y[0], z-r, a+r, Y[-1], z+r, 0, 'yYzxX')
        for s in (-1, 1): g.box(m, s*x-.01, h*.5-.012, 0, s*x+.01, h*.5+.012, z, 0, 'zZyY')
        return
    for y in Y: q = .0105 if y in (Y[0], Y[-1]) else .0085; g.sweep(m, chamfer(-.004, y-q, .004, y+q, 0), [(-x, 0), (-x, z), (x, z), (x, 0)], caps=(0, 0))
    for i in range(1, n): a = -x+2*x*i/n; g.box(m, a-r, Y[0], z-r-.0045, a+r, Y[-1], z+r-.0045-.0055, 0, 'yYz')
    for s in (-1, 1):
        for q in (.085, .165): g.box(m, s*x-r+s*-.010, Y[0], q-r, s*x+r+s*-.010, Y[-1], q+r, 0, 'yY')
        g.box(m, s*x-.0085, Y[0], z-.0085, s*x+.0085, Y[-1], z+.0085, 0, 'yY')
        for y in Y[::3]: g.box(GALV_D, s*(x+.006)-.022, y-.028, 0, s*(x+.006)+.022, y+.028, .0045, 0, 'z')
    for i in range(3): zz = .06+.065*i; g.box(m, -x, Y[0]-.0105-.004, zz-.0085, x, Y[0]-.0105, zz+.0085, 0, 'xX')
@win('flowerbox', tint='none', tags=['plants'])
def flowerbox(g, w, h, k):      # clay troughs on two iron angles; geraniums that lean out over the rim
    m = {'s':M(MATT, '#86695a', var=.06, dust=.45), 'm':M(MATT, '#a39f94', var=.05, dust=.35), 'n':M(MATT, '#7d6153', var=.06, dust=.45), 'd':M(MATT, '#86695a', var=.06, dust=.45)}[k]; W = w/2-.03; n = {'s':2, 'm':2, 'n':1, 'd':2}[k]; L = 2*W/n; F = {'s':RED_GER, 'm':PINK, 'n':WHITE_F, 'd':RED_GER}[k]
    for i in range(n):
        a, b = -W+i*L+.006, -W+(i+1)*L-.006
        with g.at(0, g.j(.002), g.j(.004)):
            g.ext(m, [(.180, .035), (.180, .172), (.040, .165), (.040, .055)], a+.010, b-.010, 'x', crease=0, skip=(0,) if g.hi else ()); g.box(m, a, .158, .020, b, .192, .187, .005, 'Y'); g.quad(SOIL, (a+.004, .184, .183), (b-.004, .184, .183), (b-.004, .184, .024), (a+.004, .184, .024))
    q = max(1, round(w/.24)); L_ = [LEAF[1], LEAF[0], LEAF[2]]
    if g.lo: [g.blob(HEDGE, -W+2*W*(i+.5)/n, .22, .115, L*.45, .10, .09, 5, .3, low=.17) for i in range(n)]; [g.leaves(L_[i % 3], [(-W+2*W*(i+.5)/(5*q)+g.j(.03), .235+.075*(i*.618 % 1), .115+.10*(i*.37 % 1), 0, .6, 1)], .125, .7, .3, wide=1., droop=.3) for i in range(5*q)]; [g.leaves(F, [(-W+2*W*(i+.5)/(2*q)+g.j(.03), .345+g.j(.03), .13+g.j(.04), 0, .5, 1)], .062, wide=1.) for i in range(2*q)]; return
    for i in range(q):       # one geranium after the other, some thin, some lean out
        x = -W+(2*W)*(i+.5)/q+g.j(.02); s = g.r.uniform(.78, 1.12)*(.55 if i == q//2 and q > 3 and k != 'm' else 1); o = g.r.uniform() < .45
        foliage(g, x, .19+.05*s, .110+(.035 if o else .0), .125*s, .105*s, .100*s, L_, .082, .62, low=.15, up=.5, wide=1.0, droop=.3, bottom=-.35, core=CORE if s > .7 else None)
        if o: g.leaves(LEAF[1], [(x+g.j(.09), .16-g.r.uniform(0, .10), .205+g.j(.018), 0, .1, 1) for _ in range(6)], .070, .5, .1, wide=.95)
        for _ in range(max(1, round(2.4*s))): px, py, pz = x+g.j(.085)*s, .19+.16*s+g.r.uniform(-.015, .045), .13+g.j(.05)+(.045 if o else 0); umbel(g, F, px, py, pz, 6 if k != 'n' else 5); g.rod(LEAF[0], (px, py-.07*s, pz-.02), (px, py-.01, pz), .0022, 3)
    for s_ in (-1, 1): g.box(IRON, s_*W*.72-.011, .014, 0, s_*W*.72+.011, .030, .19, 0, 'z'); g.bar(IRON, (s_*W*.72, -.10, .006), (s_*W*.72, .016, .17), .020, .006, caps=False)
def umbel(g, m, x, y, z, n=6, r=.026, size=.036):
    """head of a geranium: a little ball of petals"""
    g.leaves(m, [(x+r*sqrt(1-u*u)*cos(i*GOLD), y+r*u, z+r*sqrt(1-u*u)*sin(i*GOLD), sqrt(1-u*u)*cos(i*GOLD), u, sqrt(1-u*u)*sin(i*GOLD)) for i in range(n) for u in (1-1.5*(i+.5)/n,)], size, .3, .1, wide=1.05, fold=.12)
def louvre_leaf(g, m, w, h, z=.0, n=None, t=.036, sg=1):
    g.ring(m, 0, 0, w, h, .055, z, z+t, .004, wb=.075); ym = h*.48; g.box(m, .054, ym-.03, z+.002, w-.054, ym+.03, z+t-.002, .003, 'xXz')
    for a, b in ((.075, ym-.03), (ym+.03, h-.055)):
        k = max(3, round((b-a)/.052)) if g.hi else 1; p = (b-a)/k
        if g.lo: g.quad(m.k(.98), (.05, a, z+t*.5), (w-.05, a, z+t*.5), (w-.05, b, z+t*.5), (.05, b, z+t*.5)); continue
        g.quad(m.k(.35), (.05, a, z+.004), (w-.05, a, z+.004), (w-.05, b, z+.004), (.05, b, z+.004))
        for i in range(k):      # each slat: light lower lip, falling back into the shade of the one above
            y = a+i*p; q = 1+g.j(.05); e = g.j(.0012); V = [(x, yy, z+zz+e) for yy, zz in ((y-.004, t*.80), (y+.004, t*.90), (y+p*.55, t*.58), (y+p*1.0, t*.24)) for x in (.052, w-.052)]; g.mesh(m, V, [(0, -.6, .8)]*2+[(0, .35, .94)]*2+[(0, .45, .89)]*4, [t_ for j in range(3) for t_ in ((2*j, 2*j+1, 2*j+3), (2*j, 2*j+3, 2*j+2))], q, [.55]*2+[1.]*2+[.84]*2+[.34]*2)
@win('shutter_wood_open', tint='free', tags=['stone'])
def shutter_wood_open(g, w, h, k):
    lw = w/2 if k != 'n' else w
    for s in ((-1, 1) if k != 'n' else (1,)):
        with g.at(s*(w/2+.02), 0, .030, ry=-s*rad(4+g.r.uniform(0, 5))):
            with g.at(0 if s > 0 else -lw, 0, 0): louvre_leaf(g, WOODP, lw, h)
        if g.hi:
            for y in (.18, h-.18): g.box(IRON, s*(w/2+.005)-.03 if s < 0 else w/2+.005, y-.018, .0, s*(w/2+.005) if s < 0 else w/2+.035, y+.018, .05, .003, 'z'); 
@win('shutter_wood_closed', tint='free', tags=['stone'])
def shutter_wood_closed(g, w, h, k):
    for a, b in (((-w/2, 0), (0, w/2)) if k != 'n' else ((-w/2, w/2),)):
        with g.at(a+.003, .004, .004+(.004 if a < 0 else 0)): louvre_leaf(g, WOODP, b-a-.006, h-.008)
    if g.hi:
        for s in (-1, 1): [g.box(IRON, s*(w/2-.02)-.045, y-.014, .03, s*(w/2-.02)+.045, y+.014, .048, .002, 'z') for y in (.16, h-.16)]
