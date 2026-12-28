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
def sash(g, m, x0, y0, x1, y1, z, w=.042, glass=GLASS_D): g.ring(m, x0, y0, x1, y1, w, z, z+.026, .0035); g.quad(glass, (x0+w-.004, y0+w-.004, z+.012), (x1-w+.004, y0+w-.004, z+.012), (x1-w+.004, y1-w+.004, z+.012), (x0+w-.004, y1-w+.004, z+.012))

@win('win_frame', tint='free')
def win_frame(g, w, h, k):
    m = M(SATIN, '#dedbd1', t=1, var=.012); f = .042; g.ring(m, -w/2, 0, w/2, h, f, .0, .056, .004); n = 1 if k == 'n' else 2; W = (w-2*f)/n
    for i in range(n): a = -w/2+f+i*W; sash(g, m, a-(.02 if i else 0), f-.006, a+W+(.02 if i < n-1 else 0), h-f+.006, .006+(.020 if i % 2 else 0) if n > 1 else .012)
    if g.hi and n > 1: g.box(RUBBER, -.030, h*.45, .050, -.018, h*.45+.13, .060, .002, 'z')
@win('win_sill', tint='none')
def win_sill(g, w, h, k):
    g.ext(MARBLE, [(0, 0), (-.002, .062), (-.006, .068), (-.034, .068), (-.038, .064), (-.038, 0)], -w/2-.05, w/2+.05, 'x', skip=(5,))
def slats(g, m, x0, x1, y0, y1, z, pitch=.050, gap=.005, bulge=.0085, tilt=0., back=True):
    """roller shutter curtain: convex slats with narrow dark slots, no two exactly alike"""
    if g.lo: g.quad(m.k(.88), (x0, y0, z+.004), (x1, y0, z+.004), (x1, y1, z+.004), (x0, y1, z+.004)); return
    n = max(1, round((y1-y0)/pitch)); p = (y1-y0)/n
    if back: g.quad(TRIS_B, (x0, y0, z-.004), (x1, y0, z-.004), (x1, y1, z-.004), (x0, y1, z-.004))
    for i in range(n):
        y = y1-(i+1)*p; d = g.j(.0012); s = g.j(.0012); k = 1+g.j(m.var); V, N, I = [], [], []
        for q, (yy, zz, ny, nz) in enumerate(((y+gap, 0, -.62, .78), (y+gap+(p-gap)*.5, bulge, 0, 1), (y+p, .001, .55, .83))): V += [(x0, yy-s, z+zz+d), (x1, yy+s, z+zz+d)]; N += [(0, ny, nz)]*2; I += [(2*q-2, 2*q-1, 2*q+1), (2*q-2, 2*q+1, 2*q)] if q else []
        g.mesh(m, V, N, I, k)
def roller(g, w, h, part, z=.060, ajar=False):
    G = .030; x = w/2
    for s in (-1, 1): g.box(TRIS_G, s*x-(0 if s < 0 else G), 0, z-.016, s*x+(G if s < 0 else 0), h, z+.022, .003, 'yz')
    y0 = h*(1-part)
    if part < 1: g.box(TRIS_G, -x+G-.004, y0, z-.010, x-G+.004, y0+.045, z+.014, .004, 'xX')
    else: y0 = .004; g.box(TRIS_G, -x+G-.004, y0, z-.010, x-G+.004, y0+.045, z+.014, .004, 'xX')
    slats(g, TRIS, -x+G-.003, x-G+.003, y0+.047, h, z, .050 if h < 2 else .055, .0085 if ajar else .005)
@win('tris_half', tint='none')
def tris_half(g, w, h, k): roller(g, w, h, .46)
@win('tris_full', tint='none')
def tris_full(g, w, h, k): roller(g, w, h, 1.)
@win('tris_low', tint='none')
def tris_low(g, w, h, k): roller(g, w, h, .82, ajar=True)
@win('tris_box', tint='none')
def tris_box(g, w, h, k):
    m = TRIS_G; x = w/2+.02; H = .235; g.box(m, -x, h, 0, x, h+H, .078, .006, 'z')
    if g.hi:
        for i in range(2): y = h+H*(i+1)/3; g.box(m.k(.62), -x+.01, y-.0025, .070, x-.01, y+.0025, .0805, 0, 'zxX')
@win('awning_fold', tint='free')
def awning_fold(g, w, h, k):
    m = M(23, MEAN[23], t=1, var=.02); W = w/2+.14; d = .78; y1 = h+.20; y0 = h-.22; n = 6 if g.hi else 2; V, C = [], []
    g.box(ALU_WD, -W, y1-.02, 0, W, y1+.075, .085, .012, 'z')
    for s in (1, -1):
        V = [(-W+2*W*i/n, y1+(y0-y1)*j/3-(.012*sin(pi*j/3) if s > 0 else .012*sin(pi*j/3)+.003), .08+(d-.08)*j/3) for j in range(4) for i in range(n+1)]; w_ = n+1; I = [t for j in range(3) for i in range(n) for t in ((j*w_+i, j*w_+w_+i, j*w_+w_+i+1), (j*w_+i, j*w_+w_+i+1, j*w_+i+1))]; N = unit((0, d, y1-y0))*s; g.mesh(m, V, N, I if s > 0 else [t[::-1] for t in I], 1. if s > 0 else .8)
    nv = 12 if g.hi else 1
    for i in range(nv):
        a, c = -W+2*W*i/nv, -W+2*W*(i+1)/nv; k_ = 1+(.05 if i % 2 else -.03); z = d+.004
        g.quad(m, (a, y0-.17, z+.006), (c, y0-.17, z+.006), (c, y0+.012, z), (a, y0+.012, z), two=True, tone=k_)
    g.rod(ALU_WD, (-W, y0, d), (W, y0, d), .013, 6)
    for s in (-1, 1): g.rod(ALU_WD, (s*(W-.03), y0, d-.01), (s*(W-.03), h-.42, .012), .011, 6); g.hi and g.box(ALU_WD, s*(W-.03)-.025, h-.47, 0, s*(W-.03)+.025, h-.37, .016, .003, 'z')
@win('awning_plastic', tint='free')
def awning_plastic(g, w, h, k):
    m = M(SATIN, '#cfcabb', t=1, var=.03); W = w/2+.12; d = .62; y1 = h+.17; n = 6 if g.hi else 3; P = [(y1-.34*(1-cos(pi/2*i/n)), .01+d*sin(pi/2*i/n)) for i in range(n+1)]; ribs = round(2*W/.18) if g.hi else 1
    for s in (1, -1): g.ext(m if s > 0 else m.k(.8), [(p[0]-(0 if s > 0 else .004), p[1]) for p in P][::s], -W, W, 'x', closed=False, crease=60)
    if g.hi:
        for i in range(ribs+1): x = -W+2*W*i/ribs; g.ext(m.k(.93), [(p[0]+.006, p[1]+.003) for p in P], x-.008, x+.008, 'x', closed=False, crease=60)
    for x in (-W+.05, W-.05): g.bar(GALV, (x, y1-.33, d-.02), (x, h-.24, .01), .012, .022); g.bar(GALV, (x, y1-.015, .02), (x, y1-.33, d-.02), .012, .016) if False else None
@win('bars_a', tint='none', tags=['bars'])
def bars_a(g, w, h, k):
    m = M(SATIN, '#cfccc2', t=2, var=.03); x = w/2-.01; z = .055; st = .105 if g.hi else .30; r = .0062 if g.hi else .011; n = round(2*x/st)
    for y in ([.05, h/2, h-.05] if h < 2 else [.05, h*.35, h*.67, h-.05]): g.box(m, -x-.03, y-.011, z-.004, x+.03, y+.011, z+.004, 0, 'xX')
    for i in range(n+1): a = -x+2*x*i/n; g.box(m, a-r, .01, z-r+.001, a+r, h-.01, z+r+.001, 0, 'yYz')
    for s in (-1, 1):
        for y in (.05, h-.05): g.box(m, s*(x+.02)-.010, y-.010, 0, s*(x+.02)+.010, y+.010, z+.004, 0, 'z')
@win('bars_b', tint='none', tags=['bars'])
def bars_b(g, w, h, k):
    m = M(SATIN, '#4a4c4c', t=2, var=.03); x = w/2+.02; z = .24; r = .006 if g.hi else .010; Y = [.0, h*.36, h*.72, h]; st = .125 if g.hi else .34; n = round(2*x/st)
    for y in (0, h): g.box(m, -x, y-.010, z-.006, x, y+.010, z+.006, 0); [g.box(m, s*x-.006, y-.010, 0, s*x+.006, y+.010, z, 0, 'zZ') for s in (-1, 1)]
    for i in range(n+1): a = -x+2*x*i/n; g.box(m, a-r, .0, z-r, a+r, h, z+r, 0, 'yYz')
    for y in Y[1:3]: g.box(m, -x, y-.007, z-.004, x, y+.007, z+.004, 0, 'z')
    for s in (-1, 1): [g.box(m, s*x-r, 0, q-r, s*x+r, h, q+r, 0, 'yY') for q in ((.08, .16) if g.hi else (.12,))]
@win('flowerbox', tint='none', tags=['plants'])
def flowerbox(g, w, h, k):
    W = w/2-.03; g.ext(TERRA, [(.0, .05), (.0, .19), (.17, .215), (.17, .03)], -W, W, 'x', crease=0); g.box(TERRA, -W-.012, .165, .02, W+.012, .19, .225, .004); g.box(SOIL, -W+.01, .15, .035, W-.01, .192, .21, 0, 'xXyzZ'); n = int(46*w/1.2) if g.hi else 12
    P = [(g.r.uniform(-W, W), .19+abs(g.r.normal(0, .085)), .12+g.r.uniform(-.09, .13), 0, .5, 1) for _ in range(n)]; g.leaves(LEAF[0], P[::2], .085 if g.hi else .16); g.leaves(LEAF[1], P[1::2], .085 if g.hi else .16); q = [(p[0]+.02, p[1]+.05, p[2]+.03, 0, .6, 1) for p in P[::3]]; g.leaves(RED_GER if k in 'sd' else PINK, q, .06 if g.hi else .1, wide=.9)
    for s in (-1, 1): g.box(IRON, s*W*.8-.008, -.03, 0, s*W*.8+.008, .0, .20, 0, 'z')
def louvre_leaf(g, m, w, h, z=.0, n=None, t=.036, sg=1):
    g.ring(m, 0, 0, w, h, .055, z, z+t, .004, wb=.075); ym = h*.48; g.box(m, .054, ym-.03, z+.002, w-.054, ym+.03, z+t-.002, .003, 'xXz')
    for a, b in ((.075, ym-.03), (ym+.03, h-.055)):
        k = max(3, round((b-a)/.052)) if g.hi else 1; p = (b-a)/k
        if g.lo: g.quad(m.k(.8), (.05, a, z+t*.5), (w-.05, a, z+t*.5), (w-.05, b, z+t*.5), (.05, b, z+t*.5)); continue
        g.quad(m.k(.35), (.05, a, z+.004), (w-.05, a, z+.004), (w-.05, b, z+.004), (.05, b, z+.004))
        for i in range(k): y = a+i*p; q = 1+g.j(.04); g.quad(m, (.052, y-.002, z+t*.86), (w-.052, y-.002, z+t*.86), (w-.052, y+p*1.02, z+t*.22), (.052, y+p*1.02, z+t*.22), tone=q)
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
