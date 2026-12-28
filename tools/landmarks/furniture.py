"""furniture.py - things that fill rooms: shelves, goods, clothes, mannequins, counters, seats, plants, screens. Built on kit.py.
FRAMES  wall things: with g.m.at(x, y, 0, ang) x runs along the wall, y points into the room, goods face +y (helper: wallframe).
        free things: x, y, z, ang with ang = the direction in which the thing or person looks.
        r = random.Random of the room, pal = list of '#colours' as seen on a screen."""
import zlib
from kit import *
DET = [1.]                                                   # width of goods on shelves: 1 = fine, 1.3 = a quarter fewer triangles
def C(h): return srgb(h)
def P(h, l=1): return plain(l, srgb(h))
def rng(name): return random.Random(zlib.crc32(name.encode()))
WOODL, WOODM, WOODD = world(23, srgb('#e6c49a')), world(30, srgb('#ffe2c4')), world(30, srgb('#a88468')); BLK, WHT, CREAM = P('#202225'), P('#f1f1ee'), P('#e9e1d2'); INOX = plain(2, srgb('#c3c7cb')); DINOX = plain(2, srgb('#6a6e73')); GOLD = plain(3, srgb('#d9b25a'))
SHOPGLASS = glass((34, 40, 42)); PAPER = P('#f4efe4', 0); GREENS = ['#3d6b35', '#4f8040', '#2f5a2f', '#6a9a4c', '#58803a']
CLOTH = ['#20242c', '#f0ece4', '#c8bca8', '#8a3b3b', '#3a4f72', '#6f7f6a', '#d8a9a0', '#4a4a4e', '#b98d5e', '#e4d6c4', '#7d6a8c', '#2f5d62']
BRIGHT = ['#e23b3b', '#f2b632', '#2f86d0', '#3da35d', '#e8743b', '#8a55b5', '#ef7fa8', '#25b3b0', '#f4e04d', '#f6f6f2']
BOOKC = ['#7c2d2d', '#22405e', '#d9c79a', '#e8e2d2', '#355e48', '#c25b34', '#1f1f24', '#8f7aa8', '#d9a13b', '#a8b9c4', '#5a3a28', '#c94f63']
def wallframe(m, side, w, d, off=0.):
    """frame for things standing against a wall of a room w x d: 'l' from the back to the front, 'r' from the front to the back, 'b' from right to left, 'f' the inside of the front"""
    return {'l': m.at(off, d, 0, -pi/2), 'r': m.at(w-off, 0, 0, pi/2), 'b': m.at(w, d-off, 0, pi), 'f': m.at(0, off, 0, 0)}[side]
def slab(g, mat, c, w, h, a, tilt=0., th=.02, front=None, C_=None):
    """plate centred at c looking along a, leaning back by tilt (screens, books, boards). C_ = 4 colours for the front (lower left, lower right, upper right, upper left)"""
    ca, sa, ct, st = cos(a), sin(a), cos(tilt), sin(tilt); n = (ca*ct, sa*ct, st); u = (-sa*w/2, ca*w/2, 0); v = (-ca*st*h/2, -sa*st*h/2, ct*h/2); q = lambda i, j, k: tuple(c[e]+u[e]*i+v[e]*j-n[e]*k for e in range(3)); F = [q(-1, -1, 0), q(1, -1, 0), q(1, 1, 0), q(-1, 1, 0)]
    f = front or mat; g.mesh(f, F, n, ((0, 1, 2), (0, 2, 3)), C=C_)
    if th: B = [q(-1, -1, th), q(1, -1, th), q(1, 1, th), q(-1, 1, th)]; [g.quad(mat, F[j], F[i], B[i], B[j]) for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]; g.quad(mat, B[1], B[0], B[3], B[2])
def screen(g, r, c, w, h, a, tilt=0., pal=('#2b6cb0', '#7fd0e8', '#f0a94a', '#e0567a', '#3a2c70', '#7ecb8f'), bezel=.02, dim=.55):
    """switched-on display with a soft abstract picture"""
    slab(g, BLK, c, w+bezel*2, h+bezel*2, a, tilt, .025); ct = cos(tilt); p = (c[0]+cos(a)*ct*.014, c[1]+sin(a)*ct*.014, c[2]+sin(tilt)*.014); k = [tuple(v*dim for v in C(r.choice(pal))) for _ in range(4)]; slab(g, glow(), p, w, h, a, tilt, 0, C_=k)
# ------------------------------------------------------------------ goods (front at y, looking to +y)
def cartons(g, r, x0, x1, y, z, dep, h, pal=BRIGHT, w=(.09, .20), hh=(.55, .95), face=3, l=1):
    """packages with labels, several of the same kind side by side"""
    L = []; x = x0+.01; W = '#f6f4ee'; pal = list(pal); top = z+g.m.fr[2] % 5.7 < 1.75
    while x < x1-.05:
        a = r.uniform(*w)*DET[0]; k = h*r.uniform(*hh); c = C(r.choice(pal)); c2 = C(r.choice(pal+[W, W])); e = r.uniform(.25, .4); q = r.uniform(.6, .8); d = dep*r.uniform(.8, .98); n = min(r.randint(1, face), int((x1-x)/a))
        if n < 1: break
        L.append((x, x+a*n-.006, y-d, y, z, z+k, c, 'new'+('t' if top else ''))); L += [(x+a*i+a*.10, x+a*i+a*.90, y, y+.012, z+k*e, z+k*q, c2, 'n') for i in range(n)]; x += a*n+r.choice((0, 0, .012, .03))
    g.boxes(L, l)
def books(g, r, x0, x1, y, z, dep, h, pal=BOOKC):
    L = []; x = x0+.01; q = r.uniform(.008, .02); hi = 0.
    while x < x1-.06:
        if r.random() < .07:                                 # a pile lying flat
            k = z; a = .17
            if x+a > x1: break
            for _ in range(r.randint(2, 4)): t = r.uniform(.028, .045); L.append((x+r.uniform(0, .02), x+a-r.uniform(0, .02), y-.15, y-r.uniform(0, .02), k, k+t, C(r.choice(pal)), 'nt')); k += t
            x += a+.01; continue
        a = r.uniform(.055, .135)*DET[0]; k = h*r.uniform(.66, .92); hi = max(hi, k); L.append((x, x+a-.004, y-dep*.7, y-r.uniform(0, .025), z, z+k, C(r.choice(pal)), 'nt' if z+g.m.fr[2] % 5.7 < 1.6 else 'n')); x += a
    g.boxes(L, 0)
def folded(g, r, x0, x1, y, z, dep, h, pal=CLOTH, w=.27):
    """piles of folded clothes: soft layers, dark lines between them"""
    V, N, K, T, L = [], [], [], [], []; n = max(1, int((x1-x0)/(w*(.7+.3*DET[0])+.05))); s = (x1-x0)/n; w = min(w*(.8+.2*DET[0]), s-.03)
    for i in range(n):
        k = z; c = C(r.choice(pal)); top = z+h*r.uniform(.35, .85); mix = r.random() < .45; a, b = x0+s*i+(s-w)/2, x0+s*i+(s+w)/2
        while k < top:
            t = r.uniform(.036, .056)*(.4+.6*DET[0]); q = tuple(v*r.uniform(.86, 1.08) for v in (C(r.choice(pal)) if mix else c)); e, f_, o = r.uniform(0, .010), r.uniform(0, .010), len(V); Y = y-r.uniform(0, .014)
            V += [(b-f_, Y, k+.004), (a+e, Y, k+.004), (a+e, Y, k+t), (b-f_, Y, k+t)]; N += [(0, .9, -.4)]*2+[(0, .8, .6)]*2; K += [tuple(v*.55 for v in q)]*2+[q]*2; T += [(o, o+1, o+2), (o, o+2, o+3)]; k += t
        L.append((a+.003, b-.003, y-dep*.9, y-.030, z, k, q, 't')); L.append((a+.003, b-.003, y-dep*.9, y-.030, z, k-.004, tuple(v*.45 for v in q), 'new'))
    g.mesh(plain(0, (255, 255, 255)), V, N, T, C=K); g.boxes(L, 0)
def bottles(g, r, x0, x1, y, z, pal, rad=(.028, .042), h=(.17, .27), cap='#e8e6e0', l=4, gap=.014):
    """bottles, jars and flacons (front halves only)"""
    V, N, K, T = [], [], [], []; k = C(cap); x = x0+.02; pal = list(pal); B = [(-.95, .1, 0), (0, 1, 0), (.95, .1, 0)]
    while x < x1-.06:
        a = r.uniform(*rad)*1.15*DET[0]; e = r.uniform(*h); c = C(r.choice(pal)); q = r.uniform(.35, .6)
        for _ in range(r.randint(2, 4)):
            if x+2*a > x1: break
            X, Y = x+a, y-a; o = len(V)
            for R, Z, cc in ((a, 0, c), (a, e*.70, c), (a*q*.8, e, k)):
                for u, v, n in ((1, 0, (.9, .43, 0)), (0, 1, (0, 1, 0)), (-1, 0, (-.9, .43, 0))): V.append((X+R*u, Y+R*v, z+Z)); N.append(n); K.append(cc)
            T += [t for i in range(2) for j in range(2) for t in ((o+i*3+j, o+i*3+j+1, o+i*3+j+4), (o+i*3+j, o+i*3+j+4, o+i*3+j+3))]; x += 2*a+gap
        x += .012
    if V: g.mesh(plain(l, (255, 255, 255)), V, N, T, C=K)
def shoe(g, x, y, z, ang, c, sole='#f2f0ea', k=1., l=1, heel=0., lite=False, stripe=None):
    """one shoe, toe towards ang; lite = only the side on the left of the toe and the top (for shelves)"""
    c, s = C(c) if isinstance(c, str) else c, C(sole); O = [(-.135, .026, .030), (-.138, .080, .030), (-.112, .094, .026), (-.060, .076, .024), (-.018, .106, .018), (.030, .080, .024), (.085, .055, .034), (.124, .043, .026), (.143, .026, .014)]; W = [.030, .032, .031, .032, .034, .040, .043, .034, .016]; V, N, K, T = [], [], [], []; up = lambda u: heel*max(0, (.03-u)/.16)
    if lite: q = (0, 1, 3, 4, 6, 8); O, W = [O[i] for i in q], [W[i] for i in q]
    n = len(O)
    for sg in ((1,) if lite else (1, -1)):
        o = len(V); V += [(u*k, sg*w*k, (.024+up(u))*k) for (u, h, t), w in zip(O, W)]+[(u*k, sg*t*k, (h+up(u))*k) for u, h, t in O]; N += [(-.5 if i == 0 else .6 if i == n-1 else 0, sg*.9, .05) for i in range(n)]+[(0, sg*.6, .75)]*n; K += [tuple(v*.8 for v in c)]*n+[c]*n
        for i in range(n-1): q = ((o+i+1, o+i, o+n+i), (o+i+1, o+n+i, o+n+i+1)); T += q if sg > 0 else [t[::-1] for t in q]
        o = len(V); q = [(-.142, .034), (.085, .048), (.150, .016)] if lite else [(-.142, .034), (.0, .038), (.085, .048), (.150, .016)]; e_ = len(q); V += [(u*k, sg*w*k, (up(u) if u < -.05 or not heel else up(u)*.75)*k) for u, w in q]+[(u*k, sg*w*k, (.026+up(u))*k) for u, w in q]; N += [(0, sg, 0)]*2*e_; K += [s]*2*e_
        for i in range(e_-1): e = ((o+i+1, o+i, o+e_+i), (o+i+1, o+e_+i, o+e_+1+i)); T += e if sg > 0 else [t[::-1] for t in e]
    o = len(V); V += [(u*k, sg*t*k, (h+up(u))*k) for sg in (1, -1) for u, h, t in O]; N += [(-.3 if i < 2 else .35, 0, .9) for _ in (0, 1) for i in range(n)]; K += [tuple(v*.22 for v in c) if i in ((2,) if lite else (2, 3)) else c for _ in (0, 1) for i in range(n)]
    T += [t for i in range(n-1) for t in ((o+i, o+n+i, o+n+i+1), (o+i, o+n+i+1, o+i+1))]
    with g.m.at(x, y, z, ang):
        g.mesh(plain(l, (255, 255, 255)), V, N, T, C=K)
        if stripe: g.quad(P(stripe, l), (.045*k, .048*k, .034*k), (.015*k, .047*k, .034*k), (-.030*k, .040*k, .082*k), (.0, .040*k, .082*k), (0, 1, .2))
def handbag(g, x, y, z, ang, w=.30, h=.22, d=.12, c='#8a4b32', l=1):
    """bag looking along ang"""
    m = P(c, l); W, D = w/2, d/2; t = .78
    with g.m.at(x, y, z, ang-pi/2):                           # local: front +y
        a = [(-W, -D, 0), (W, -D, 0), (W, D, 0), (-W, D, 0)]; b = [(-W*t, -D*.55, h), (W*t, -D*.55, h), (W*t, D*.55, h), (-W*t, D*.55, h)]
        for i in range(4): j = (i+1) % 4; g.quad(m, a[i], a[j], b[j], b[i])
        g.quad(m, *b); g.box(GOLD, 0, D*.8, h*.62, .05, .02, .03, faces='nt'); A = [(-W*.45, h-.005), (-W*.36, h+.09), (-W*.1, h+.13), (W*.1, h+.13), (W*.36, h+.09), (W*.45, h-.005)]
        for (u0, z0), (u1, z1) in zip(A[:-1], A[1:]): g.quad(m.k(.8), (u0, -.012, z0), (u0, .012, z0), (u1, .012, z1), (u1, -.012, z1))
def suitcase(g, x, y, ang, c, h=.62, w=.42, d=.26, z=0., lite=False):
    m = P(c, 1)
    with g.m.at(x, y, z, ang-pi/2):
        g.box(m, 0, 0, .05, w, d, h, faces='newt') if lite else g.bevel(m, 0, 0, .05, w, d, h, .045); q = m.k(.72)
        for u in (-.24, .24) if lite else (-.28, 0, .28): g.quad(q, (u*w+.012, d/2+.012, .13), (u*w-.012, d/2+.012, .13), (u*w-.012, d/2+.012, h-.03), (u*w+.012, d/2+.012, h-.03), (0, 1, 0))
        for u in (-1, 1): g.box(BLK, u*(w/2-.05), 0, 0, .04, d-.06, .05, faces='n' if lite else 'ns')
        g.box(BLK, 0, 0, h+.05, .16, .03, .03, faces='nt')
def phone(g, r, x, y, z, ang, w=.075, h=.155):
    """phone on a small stand, looking along ang"""
    slab(g, BLK, (x, y, z+.085), w, h, ang, .5, .01); k = [tuple(v*.5 for v in C(r.choice(('#3a7bd5', '#f2a65a', '#ef5da8', '#6ee7b7', '#b794f4')))) for _ in range(4)]; slab(g, glow(), (x+cos(ang)*.011, y+sin(ang)*.011, z+.092), w*.9, h*.93, ang, .5, 0, C_=k); g.box(INOX, x-cos(ang)*.03, y-sin(ang)*.03, z, .05, .05, .05, ang, 'newst')
def laptop(g, r, x, y, z, ang):
    """open laptop, screen looking along ang"""
    with g.m.at(x, y, z, ang): g.box(plain(2, srgb('#b9bdc2')), .06, 0, 0, .24, .34, .016, faces='newst'); g.quad(BLK, (.05, -.14, .028), (.17, -.14, .028), (.17, .14, .028), (.05, .14, .028)); screen(g, r, (-.075, 0, .125), .31, .20, 0., .22, bezel=.012)
def tv(g, r, x, y, z, w, ang): screen(g, r, (x, y, z), w, w*.56, ang, 0., bezel=.012, dim=.8)
def round_goods(g, r, x0, x1, y0, y1, z, rad, pal, seg=5, l=1, fill=1., nmax=5):
    """fruit, rolls, balls lying in a crate"""
    nx, ny = max(1, min(nmax, int((x1-x0)/(rad*2*DET[0])))), max(1, min(nmax, int((y1-y0)/(rad*2*DET[0])))); rad = min((x1-x0)/nx, (y1-y0)/ny)*.54; pal = list(pal); V, N, K, T = [], [], [], []
    for i in range(nx):
        for j in range(ny):
            if r.random() > fill: continue
            c = tuple(v*r.uniform(.88, 1.08) for v in C(r.choice(pal))); X, Y = x0+(i+.5)*(x1-x0)/nx, y0+(j+.5)*(y1-y0)/ny; q = rad*r.uniform(.92, 1.06); e = r.uniform(0, pi); o = len(V); a = [e+2*pi*k/seg for k in range(seg)]
            V += [(X+q*cos(t), Y+q*sin(t), z+q*.4) for t in a]+[(X+q*.62*cos(t), Y+q*.62*sin(t), z+q*1.08) for t in a]; N += [(cos(t), sin(t), .25) for t in a]+[(.55*cos(t), .55*sin(t), .83) for t in a]; K += [tuple(v*.8 for v in c)]*seg+[c]*seg; T += [t for k in range(seg) for t in ((o+k, o+(k+1) % seg, o+seg+(k+1) % seg), (o+k, o+seg+(k+1) % seg, o+seg+k))]+[(o+seg, o+seg+k, o+seg+k+1) for k in range(1, seg-1)]
    if V: g.mesh(plain(l, (255, 255, 255)), V, N, T, C=K)
def pots(g, r, x0, x1, y, z, pal, h=(.10, .22), rad=(.05, .10), l=1, half=True):
    """vases, pots, bowls (front halves only when they stand on a shelf)"""
    x = x0+.03; rad = (rad[0]*1.25, rad[1]*1.15)
    while True:
        a, e = r.uniform(*rad), r.uniform(*h)
        if x+2*a > x1: break
        k = r.random(); prof = [(a*.6, 0), (a, e*.45), (a*.8, e*.8), (a*.45, e)] if k < .45 else [(a*.85, 0), (a, e), (a*.86, e*.97), (a*.3, e*.85)] if k < .75 else [(a*.5, 0), (a, e*.6), (a*.86, e*.57), (a*.2, e*.4)]
        g.lathe(P(r.choice(pal), l), x+a, y-a-.02, prof, 3 if half else 7, z, 0, pi if half else 2*pi); x += 2*a+r.uniform(.10, .26)
# ------------------------------------------------------------------ clothes
def garments(g, r, x0, x1, y, z, pal=CLOTH, length=(.62, .92), d=.44, step=.074, rail=True, group=4):
    """clothes on hangers along x; z = height of the rail; one colour repeats a few times"""
    V, N, K, T = [], [], [], []; x = x0+.05; q = 0
    def F(pts, n, c): o = len(V); V.extend(pts); N.extend([n]*4); K.extend([c]*4); T.extend([(o, o+1, o+2), (o, o+2, o+3)])
    while x < x1-.05:
        if q == 0: c = C(r.choice(pal)); q = n0 = r.randint(2, group); Lh = r.uniform(*length); ext = r.uniform(.8, 1.)
        k = tuple(v*r.uniform(.86, 1.06) for v in c); t = step*(.5+.5*DET[0])*.62; D = d/2*ext; o = r.uniform(-.015, .015); zs, zb = z-.13, z-.06-Lh; a, b = x-t/2, x+t/2
        F([(b, y+D+o, zb), (a, y+D+o, zb), (a, y+D+o, zs), (b, y+D+o, zs)], (0, 1, 0), k); F([(b, y+D+o, zs), (a, y+D+o, zs), (a, y+.05, z-.06), (b, y+.05, z-.06)], (0, .4, .9), k); F([(a, y-D+o, zs), (b, y-D+o, zs), (b, y-.05, z-.06), (a, y-.05, z-.06)], (0, -.4, .9), k)
        F([(a, y-D, zb), (a, y+D+o, zb), (a, y+D+o, zs), (a, y-D, zs)][::-1], (-1, 0, 0), tuple(v*.9 for v in k)) if q == n0 else None; F([(b, y-D, zb), (b, y+D+o, zb), (b, y+D+o, zs), (b, y-D, zs)], (1, 0, 0), tuple(v*.9 for v in k)) if q == 1 else None
        x += step*(.5+.5*DET[0])*r.uniform(.9, 1.2)+(.03 if q == 1 else 0); q -= 1
    if V: g.mesh(plain(0, (255, 255, 255)), V, N, T, C=K)
    if rail: g.tube(INOX, (x0, y, z), (x1, y, z), .014, 6)
def shirt(g, x, y, z, c, w=.40, h=.62, l=0, collar=True):
    """garment hanging flat, seen from the front (+y); z = hem"""
    m = P(c, l) if isinstance(c, str) else c; W = w/2; q = lambda a, b, e=0.: (x+a, y+e, z+b)
    g.mesh(m, [q(W*.92, 0), q(-W*.92, 0), q(-W, h*.80), q(W, h*.80), q(-W*.38, h, -.02), q(W*.38, h, -.02)], (0, 1, 0), ((0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)))
    for s in (-1, 1): a = [q(s*W, h*.80), q(s*W, h*.56, -.01), q(s*W*1.55, h*.40, -.03), q(s*W*1.72, h*.52, -.03)]; g.quad(m.k(.88), *(a if s < 0 else a[::-1])); b = [q(s*W*.38, h, -.02), q(s*W, h*.80), q(s*W*1.72, h*.52, -.03)]; g.tri(m.k(.94), *(b if s > 0 else b[::-1]))
    if collar: g.tri(m.k(.45), q(W*.3, h, .004), q(-W*.3, h, .004), q(0, h*.86, .004))
def mannequin(g, r, x, y, z, ang, top='#8a3b3b', low='#2a2d36', kind='dress', skin='#e9e5dc', base=True, k=1.):
    """stylised figure looking along ang; kind: dress skirt pants long"""
    S, U, Lw = C(skin), C(top), C(low); j = r.uniform(-.05, .05)
    with g.m.at(x, y, z, ang):
        if base: g.poly(INOX, [(.15*k*cos(2*pi*j/8), .15*k*sin(2*pi*j/8), .012) for j in range(8)], (0, 0, 1))
        f = lambda a: [(p[0]*k, p[1]*k, p[2]*k, p[3]*k, p[4]*k) for p in a]
        g.loft(P(top), f([(0, 0, .90, .098, .165), (0, 0, 1.08, .082, .122), (.012, 0, 1.27, .112, .152), (0, 0, 1.39, .078, .182), (0, 0, 1.455, .046, .062), (.005, 0, 1.46, .040, .046), (.012, 0, 1.55, .038, .042)]), 7, cap1=False, C=[U, U, U, U, U, S, S])
        g.loft(P(skin), f([(.02, 0, 1.54, .050, .045), (.025, 0, 1.60, .088, .068), (.02, 0, 1.68, .100, .078), (.01, 0, 1.77, .070, .056), (0, 0, 1.80, .022, .02)]), 7, cap1=False)
        for s in (-1, 1):
            sk = kind in ('dress', 'skirt'); g.pipe(P(low if not sk else skin), [(0, s*.088*k, .94*k), (.015*k, s*.080*k, .50*k), (0, s*.074*k, .07*k)], (.078 if not sk else .066)*k, 5, r2=(.052 if not sk else .034)*k); g.box(P('#1d1d20'), .05*k, s*.074*k, .012, .23*k, .075*k, .06*k, faces='nsewt')
            e = s*(.235+j*s); hand = (.07+j, s*.235, .90) if r.random() < .6 else (.14, s*.16, 1.02); g.pipe(P(top), [(0, s*.165*k, 1.395*k), (-.02*k, s*.205*k, 1.24*k)], .052*k, 5); g.pipe(P(skin), [(-.018*k, s*.203*k, 1.26*k), (-.03*k, e*k, 1.12*k), tuple(v*k for v in hand)], .035*k, 5, r2=.024*k)
        if kind in ('dress', 'skirt', 'long'): h = .56 if kind != 'long' else .22; q = U if kind != 'skirt' else Lw; g.loft(P(top), f([(0, 0, h, .175, .24), (0, 0, .78, .135, .205), (0, 0, .95, .108, .172), (0, 0, 1.07, .086, .127)]), 8, cap1=False, C=[q]*4)
OUTFITS = [('#8a2f3c', '#22252d', 'dress'), ('#1f2229', '#c9b79c', 'pants'), ('#e8e2d4', '#33415c', 'pants'), ('#2f5d62', '#1f2229', 'long'), ('#d9a441', '#2b2d33', 'skirt'), ('#f3efe6', '#7c2d3a', 'skirt'), ('#3b4a6b', '#d8d0c0', 'pants'), ('#c97b63', '#2b2d33', 'dress')]
def family(g, r, x0, x1, y, z, ang, n, outfits=OUTFITS, skin='#e9e5dc', k=1.):
    """n mannequins in a row"""
    for i in range(n): t, l, q = r.choice(outfits); mannequin(g, r, x0+(x1-x0)*(i+.5)/n+r.uniform(-.08, .08), y+r.uniform(-.1, .1), z, ang+r.uniform(-.5, .5), t, l, q, skin, k=k)
# ------------------------------------------------------------------ shelves, racks, tables
def shelf(g, x0, x1, dep, h, n, mat, back=None, fill=None, bay=1.1, base=.10, led=None, solid=True, th=.028, sides=True, crown=.10):
    """wall shelving in a wall frame. fill(k, a, b, z, clear) puts the goods on board k between a and b"""
    B = max(1, round((x1-x0)/bay)); s = (x1-x0)/B; step = (h-crown-base)/n; back = back or mat; L = x1-x0; cx = (x0+x1)/2
    g.quad(back, (x1, .02, 0), (x0, .02, 0), (x0, .02, h), (x1, .02, h), (0, 1, 0), 1.2); g.box(mat, cx, dep/2, 0, L, dep*.94, base, faces='n'); g.box(mat, cx, dep/2, h-crown, L, dep, crown, faces='nbt')
    for i in range(B+1):
        if 0 < i < B or sides: X = min(max(x0+s*i, x0+th/2), x1-th/2); g.box(mat, X, dep/2, 0, th, dep, h-crown, faces='n'+('e' if i < B else '')+('w' if i else '')+('w' if i == 0 else '')+('e' if i == B else ''))
    for k in range(n):
        z = base+step*k
        g.box(mat, cx, dep/2, z, L, dep-.012, th, faces='ntb' if k else 'nt')
        if led and k: g.quad(led, (x0+.03, dep-.025, z-.012), (x1-.03, dep-.025, z-.012), (x1-.03, dep-.05, z-.012), (x0+.03, dep-.05, z-.012), (0, 0, -1))
        if fill:
            for i in range(B): fill(k, x0+s*i+th, x0+s*(i+1)-th, z+th, step-th)
    if solid: g.m.cbox(cx, dep/2, 0, L, dep, h)
def gondola(g, x, y, ang, L, h, n, mat, fill, dep=.38, ends=None, back=None):
    """double-sided shelving in the middle of a room, x along ang"""
    for s in (0, 1):
        with g.m.at(x, y, 0, ang+pi*s):
            with g.m.at(-L/2, 0, 0, 0): shelf(g, 0, L, dep, h, n, mat, back, fill, solid=False, crown=.04)
    with g.m.at(x, y, 0, ang):
        g.m.cbox(0, 0, 0, L, dep*2, h)
        for s in (-1, 1): g.box(ends or mat, s*(L/2+.012), 0, 0, .024, dep*2+.02, h+.05, faces='ewnst')
def rack(g, r, x, y, ang, L, pal=CLOTH, h=1.42, length=(.6, .85), solid=True):
    """free clothes rail"""
    with g.m.at(x, y, 0, ang):
        garments(g, r, -L/2+.06, L/2-.06, 0, h, pal, length)
        for s in (-1, 1): g.box(DINOX, s*L/2, 0, 0, .03, .03, h, faces='nsew'); g.box(DINOX, s*L/2, 0, 0, .04, .46, .03, faces='nsewt')
        g.box(WHT, 0, 0, h+.02, .30, .01, .20, faces='nsewt')
        if solid: g.m.cbox(0, 0, 0, L, .46, h)
def table(g, x, y, ang, w, d, h=.78, mat=WOODL, leg=DINOX, solid=True, shelf_=False):
    """display table"""
    with g.m.at(x, y, 0, ang):
        g.box(mat, 0, 0, h-.05, w, d, .05)
        for a in (-1, 1):
            for b in (-1, 1): g.box(leg, a*(w/2-.05), b*(d/2-.05), 0, .05, .05, h-.05, faces='nsew')
        if shelf_: g.box(mat, 0, 0, .18, w-.08, d-.08, .03, faces='nsewt')
        if solid: g.m.cbox(0, 0, 0, w, d, h)
def round_table(g, x, y, rad=.38, h=.74, top=WHT, leg=INOX, z=0., seg=12, solid=True):
    g.cyl(top, x, y, z+h-.03, rad, .03, seg, bottom=True); g.cyl(leg, x, y, z+.02, .03, h-.05, 6, top=False); g.cyl(leg, x, y, z, .22, .02, 8)
    if solid: g.m.cbox(x, y, z, rad*1.4, rad*1.4, h)
def chair(g, x, y, ang, seat=WOODL, leg=INOX, z=0., h=.45, back=.40, solid=False, spot=None):
    """chair whose sitter looks along ang"""
    with g.m.at(x, y, z, ang):
        g.box(seat, 0, 0, h-.03, .40, .41, .03); g.quad(seat, (-.17, -.20, h+.10), (-.17, .20, h+.10), (-.23, .19, h+back), (-.23, -.19, h+back)); g.quad(seat, (-.19, .20, h+.10), (-.19, -.20, h+.10), (-.25, -.19, h+back), (-.25, .19, h+back)); g.quad(seat, (-.23, -.19, h+back), (-.23, .19, h+back), (-.25, .19, h+back), (-.25, -.19, h+back))
        for a, b in ((.17, -.18), (.17, .18), (-.18, .18), (-.18, -.18)): g.box(leg, a, b, 0, .026, .026, h-.03 if a > 0 else h+.12, faces='nsew')
        if solid: g.m.cbox(0, 0, 0, .42, .42, h+.1)
        if spot is not None: g.m.spot('seat', 0, 0, h, 0, **spot)
def stool(g, x, y, z=0., h=.68, c='#e8743b', spot=None, ang=0.): g.cyl(P(c), x, y, z+h-.06, .17, .06, 10); g.cyl(INOX, x, y, z+.02, .025, h-.08, 6, top=False); g.cyl(INOX, x, y, z, .19, .02, 8); (g.m.spot('seat', x, y, z+h, ang, **spot) if spot is not None else None)
def pouf(g, x, y, w, d, c, ang=0., h=.42): g.bevel(P(c, 0), x, y, .05, w, d, h-.05, .05, ang, solid=True); g.box(BLK, x, y, 0, w-.12, d-.12, .05, ang, 'nsew')
def bench(g, x, y, ang, L=1.8, back=False, wood=WOODM, z=0., spots=True):
    """bench of wooden slats, sitters look along ang"""
    with g.m.at(x, y, z, ang):
        for i in range(4): g.box(wood, -.17+i*.115, 0, .41, .095, L, .04)
        for s in (-1, 1): g.box(DINOX, 0, s*(L/2-.18), 0, .44, .05, .41, faces='nsew')
        if back:
            for i in range(3): g.quad(wood, (-.235-.02*i, -L/2, .55+.12*i), (-.235-.02*i, L/2, .55+.12*i), (-.253-.02*i, L/2, .64+.12*i), (-.253-.02*i, -L/2, .64+.12*i)); g.quad(wood, (-.26-.02*i, L/2, .55+.12*i), (-.26-.02*i, -L/2, .55+.12*i), (-.278-.02*i, -L/2, .64+.12*i), (-.278-.02*i, L/2, .64+.12*i))
            for s in (-1, 1): g.beam(DINOX, (-.20, s*(L/2-.18), .40), (-.31, s*(L/2-.18), .90), .05, .03)
        g.m.cbox(0, 0, 0, .46, L, .45)
        if spots:
            for i in range(max(1, int(L/.7))): n = max(1, int(L/.7)); g.m.spot('seat', .02, L*((i+.5)/n-.5), .45, 0)
def counter(g, r, x, y, ang, w=1.8, front=None, top=None, d=.62, h=.98, shop=None, till=True, led=WARM, keeper=True, stuff=True, solid=True):
    """service desk: x along ang, customers at -y, keeper at +y"""
    front, top = front or WOODM, top or P('#f3f1ec', 4)
    with g.m.at(x, y, 0, ang):
        g.box(BLK, 0, .02, 0, w-.08, d-.10, .09, faces='nsew'); g.box(front, 0, 0, .09, w, d, h-.13, faces='nsew'); g.box(top, 0, -.02, h-.04, w+.06, d+.08, .04, faces='nsewtb')
        if led: g.quad(led, (-w/2+.03, -d/2-.014, h-.075), (w/2-.03, -d/2-.014, h-.075), (w/2-.03, -d/2-.014, h-.055), (-w/2+.03, -d/2-.014, h-.055), (0, -1, 0))
        u = w*.22
        if till: g.box(BLK, u, .05, h, .30, .26, .05); g.box(BLK, u, .02, h+.05, .05, .05, .16, faces='nsew'); screen(g, r, (u, .03, h+.30), .30, .22, pi/2, .18); g.box(BLK, u, -.03, h+.16, .24, .015, .14, faces='nsewt'); g.box(BLK, u-.32, -.14, h, .08, .16, .05); g.quad(glow(C('#8fd6c0')), (u-.35, -.20, h+.062), (u-.29, -.20, h+.062), (u-.29, -.14, h+.062), (u-.35, -.14, h+.062), (0, 0, 1))
        if stuff and w > 1.3: g.box(P(r.choice(BRIGHT)), -w*.33, .05, h, .16, .12, .20, r.uniform(-.3, .3)); g.lathe(P('#e9e5dc'), -w*.18, -.12, [(.04, 0), (.05, .02), (.045, .10), (.04, .10)], 8, h)
        if solid: g.m.cbox(0, 0, 0, w, d, h+.02)
        if keeper: g.m.spot('keeper', u-.1, d/2+.38, 0, -pi/2, **({'shop': shop} if shop else {})); g.m.spot('customer', u-.1, -d/2-.45, 0, pi/2, **({'shop': shop} if shop else {}))
def vitrine(g, r, x, y, ang, w, d=.55, h=1.30, base=.45, mat=None, fill=None, lit='#fff1d8', boards=1, solid=True):
    """glass show case on a base, customers at -y; fill(k, x0, x1, y0, y1, z)"""
    mat = mat or WOODD; F = DINOX
    with g.m.at(x, y, 0, ang):
        g.box(mat, 0, 0, 0, w, d, base); g.box(P('#e8e2d6', 0), 0, 0, base, w-.05, d-.05, .02, faces='t'); W, D = w/2, d/2
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g.box(F, a*(W-.012), b*(D-.012), base, .024, .024, h-base, faces='nsew')
        g.box(F, 0, 0, h-.03, w, d, .03, faces='nsewt'); g.quad(glow(tuple(v*.75 for v in C(lit))), (-W+.03, D-.03, h-.042), (W-.03, D-.03, h-.042), (W-.03, -D+.03, h-.042), (-W+.03, -D+.03, h-.042), (0, 0, -1)); g.m.light(0, 0, h-.05, C(lit), .35)
        for a, b in (((-W, -D), (W, -D)), ((W, -D), (W, D)), ((W, D), (-W, D)), ((-W, D), (-W, -D))): g.quad(SHOPGLASS, (*a, base), (*b, base), (*b, h-.03), (*a, h-.03))
        for k in range(boards):
            z = base+.02+(h-base)*k/boards
            if k: g.quad(glass(C('#cfe0e0')), (-W+.02, -D+.02, z), (W-.02, -D+.02, z), (W-.02, D-.02, z), (-W+.02, D-.02, z), (0, 0, 1))
            if fill: fill(k, -W+.05, W-.05, -D+.06, D-.06, z+.005)
        if solid: g.m.cbox(0, 0, 0, w, d, h)
def glassy(g, x, y, z, w, h, ang, k=1.):
    """mirror surface: a pale gradient, lighter at the top"""
    a, b = (tuple(v*k for v in C(c)) for c in ('#8f9da3', '#dbe4e8')); slab(g, plain(4, (255, 255, 255)), (x, y, z), w, h, ang, 0, 0, C_=[a, tuple(v*.8 for v in a), b, tuple(v*.86 for v in b)])
def mirror(g, x, y, z, w, h, ang, frame=BLK): slab(g, frame, (x, y, z+h/2), w+.06, h+.06, ang, 0, .03); glassy(g, x+cos(ang)*.014, y+sin(ang)*.014, z+h/2, w, h, ang)
def fitting(g, r, x, y, ang, n=2, w=.95, d=1.05, h=2.25, c='#7a3440', mat=WOODL):
    """changing cubicles in a wall frame: x from the start, against the wall, curtains to the room"""
    with g.m.at(x, y, 0, ang):
        for i in range(n+1): g.box(mat, w*i, d/2, 0, .04, d, h, faces='newt')
        for i in range(n):
            open_ = r.random() < .5; a, b = w*i+.04, w*(i+1)-.04; e = a+(b-a)*(.32 if open_ else .98); k = 7; Z = [(a+(e-a)*j/k, d-.02+(.03 if j % 2 else -.02)) for j in range(k+1)]
            for p, q in zip(Z[:-1], Z[1:]): g.quad(world(23, C(c)), (q[0], q[1], .12), (p[0], p[1], .12), (p[0], p[1], h-.12), (q[0], q[1], h-.12))
            glassy(g, w*(i+.5), .035, 1.15, w-.25, 1.7, pi/2); g.box(mat, w*(i+.5), .20, .42, w-.1, .34, .04, faces='nt')
        g.box(INOX, w*n/2, d, h-.12, w*n, .03, .03, faces='nstb'); g.m.cbox(w*n/2, d/2, 0, w*n+.04, d, h)
def gates(g, x, y, ang, w):
    """pair of anti-theft pillars on both sides of a door"""
    with g.m.at(x, y, 0, ang):
        for s in (-1, 1): g.box(P('#e6e8ea'), s*w/2, 0, 0, .06, .36, .08); g.box(P('#e6e8ea'), s*w/2, -.15, .08, .03, .035, 1.42, faces='nsewt'); g.box(P('#e6e8ea'), s*w/2, .15, .08, .03, .035, 1.42, faces='nsewt'); g.box(P('#e6e8ea'), s*w/2, 0, 1.42, .03, .3, .08); g.quad(glass(C('#cfe3ee')), (s*w/2, -.14, .1), (s*w/2, .14, .1), (s*w/2, .14, 1.42), (s*w/2, -.14, 1.42)); g.m.cbox(s*w/2, 0, 0, .08, .38, 1.5)
def plant(g, r, x, y, z=0., h=1.7, pot='#d9d5cc', rad=.26, kind='ficus', n=26, solid=True):
    """potted plant"""
    g.lathe(P(pot, 1), x, y, [(rad*.72, 0), (rad, .5), (rad*1.02, .54), (rad*.9, .54), (rad*.88, .48)], 8, z); g.poly(world(7), [(x+rad*.9*cos(2*pi*j/8), y+rad*.9*sin(2*pi*j/8), z+.48) for j in range(8)], (0, 0, 1)); V, N, K, T = [], [], [], []
    if kind == 'ficus': g.pipe(world(22), [(x, y, z+.46), (x+.03, y-.02, z+h*.52), (x-.02, y+.02, z+h*.72)], .028, 5)
    for i in range(n):
        a = i*2.399+r.uniform(-.3, .3); c = tuple(v*r.uniform(.7, 1.2) for v in C(r.choice(GREENS)))
        if kind == 'palm': b, L, w, up = (x, y, z+.5), h*r.uniform(.75, 1.05), .045, r.uniform(.55, 1.15)
        elif kind == 'snake': b, L, w, up = (x+cos(a)*rad*.4*r.random(), y+sin(a)*rad*.4*r.random(), z+.48), h*r.uniform(.4, .75), .035, r.uniform(1.25, 1.5)
        else: q = r.uniform(.45, 1.); b, L, w, up = (x+cos(a)*.10*q, y+sin(a)*.10*q, z+h*(.42+.50*q*r.random())), h*r.uniform(.16, .28), .055*h/1.7, r.uniform(-.1, .9)
        d = (cos(a), sin(a)); s = (-d[1]*w, d[0]*w); pts = []; o = len(V); m = 3 if kind != 'ficus' else 2
        for k in range(m+1): t = k/m; e = L*t; hh = L*t*sin(up)-(L*t*t*.55 if kind == 'palm' else L*t*t*.25 if kind == 'ficus' else 0); f = (1-t)**.6*(1. if k else .5); X, Y, Z = b[0]+d[0]*e*cos(up), b[1]+d[1]*e*cos(up), b[2]+hh; V += [(X-s[0]*f, Y-s[1]*f, Z), (X+s[0]*f, Y+s[1]*f, Z)]; N += [(-d[0]*.35, -d[1]*.35, .9)]*2; K += [tuple(v*(.75+.4*t) for v in c)]*2
        for k in range(m): T += [(o+2*k, o+2*k+1, o+2*k+3), (o+2*k, o+2*k+3, o+2*k+2)]
    g.mesh(plain(1, (255, 255, 255)), V, N, T, C=K)
    if solid: g.m.cbox(x, y, z, rad*1.7, rad*1.7, .8)
def planter(g, r, x, y, ang, w, d, h=.5, mat=None, grow=.45, leaves=22, solid=True):
    """long box with dense green"""
    mat = mat or P('#e4e0d6')
    with g.m.at(x, y, 0, ang):
        g.bevel(mat, 0, 0, 0, w, d, h, .02); g.box(world(21), 0, 0, h-.02, w-.10, d-.10, grow*.62); V, N, K, T = [], [], [], []
        for i in range(int(leaves*w)):
            X, Y = r.uniform(-w/2+.05, w/2-.05), r.uniform(-d/2+.05, d/2-.05); a = r.uniform(0, 2*pi); L = grow*r.uniform(.5, 1.1); q = r.uniform(.4, .9)*L; c = tuple(v*r.uniform(.8, 1.35) for v in C(r.choice(GREENS))); o = len(V); s = (-sin(a)*.035, cos(a)*.035); z = h+grow*.35
            V += [(X-s[0], Y-s[1], z), (X+s[0], Y+s[1], z), (X+cos(a)*q*.5+s[0]*1.3, Y+sin(a)*q*.5+s[1]*1.3, z+L*.6), (X+cos(a)*q*.5-s[0]*1.3, Y+sin(a)*q*.5-s[1]*1.3, z+L*.6), (X+cos(a)*q, Y+sin(a)*q, z+L*.78)]; N += [(-cos(a)*.3, -sin(a)*.3, .9)]*5; K += [tuple(v*.7 for v in c)]*2+[c]*3; T += [(o, o+1, o+2), (o, o+2, o+3), (o+3, o+2, o+4)]
        g.mesh(plain(1, (255, 255, 255)), V, N, T, C=K)
        if solid: g.m.cbox(0, 0, 0, w, d, h+grow*.5)
def bin_(g, x, y, z=0.): g.cyl(INOX, x, y, z+.0, .20, .76, 10, top=False); g.lathe(BLK, x, y, [(.205, .76), (.205, .81), (.10, .81), (.10, .70)], 10, z); g.m.cbox(x, y, z, .36, .36, .8)
def spots_row(g, x0, y0, x1, y1, z, n, c='#ffe6c0', I=1., body=BLK, tilt=None):
    """track with spot lamps"""
    L = hypot(x1-x0, y1-y0); a = math.atan2(y1-y0, x1-x0); g.box(body, (x0+x1)/2, (y0+y1)/2, z-.05, L, .035, .03, a, 'nsb')
    for i in range(n):
        x, y = lerp((x0, y0), (x1, y1), (i+.5)/n); g.cyl(body, x, y, z-.22, .045, .16, 6, top=False); g.poly(glow(C(c)), [(x+.04*cos(-2*pi*j/6), y+.04*sin(-2*pi*j/6), z-.215) for j in range(6)], (0, 0, -1)); g.m.light(x, y, z-.24, C(c), I)
def panels(g, x0, y0, x1, y1, z, nx, ny, w=.6, d=.6, c='#fff6e8', I=1.):
    """flat square ceiling lights"""
    for i in range(nx):
        for j in range(ny):
            x, y = x0+(x1-x0)*(i+.5)/nx, y0+(y1-y0)*(j+.5)/ny; g.quad(glow(C(c)), (x-w/2, y+d/2, z-.012), (x+w/2, y+d/2, z-.012), (x+w/2, y-d/2, z-.012), (x-w/2, y-d/2, z-.012), (0, 0, -1)); g.m.light(x, y, z-.05, C(c), I)
            for e in range(4):
                with g.m.at(x, y, 0, e*pi/2): W, D = (w/2, d/2) if e % 2 == 0 else (d/2, w/2); g.quad(WHT, (-W-.04, -D, z-.03), (-W-.04, -D-.04, z-.03), (W+.04, -D-.04, z-.03), (W+.04, -D, z-.03), (0, 0, -1)); g.quad(WHT, (-W-.04, -D-.04, z-.03), (-W-.04, -D-.04, z), (W+.04, -D-.04, z), (W+.04, -D-.04, z-.03), (0, -1, 0))
def pendant(g, x, y, z, top, c='#ffd9a0', shade=BLK, rad=.16, I=.8, kind='cone'):
    """hanging lamp; z = lower edge"""
    g.box(BLK, x, y, z+.16, .012, .012, top-z-.16, faces='nsew')
    if kind == 'cone': g.lathe(shade, x, y, [(rad, 0), (rad*.35, .15)], 8, z); g.poly(glow(C(c)), [(x+rad*.8*cos(-2*pi*j/8), y+rad*.8*sin(-2*pi*j/8), z+.03) for j in range(8)], (0, 0, -1))
    else: g.ball(glow(C(c)), x, y, z+rad, rad, 8)
    g.m.light(x, y, z-.02, C(c), I, 0 if kind == 'cone' else 1)
def mural(g, r, x0, x1, z0, z1, y, pal, n=9, back=None):
    """abstract wall picture looking to +y; overlapping pieces lie on top of each other"""
    if back: g.quad(P(back, 0), (x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), (0, 1, 0))
    D = []
    for i in range(n):
        c = P(r.choice(pal), 0); w, h = r.uniform(.08, .4)*(x1-x0), r.uniform(.1, .5)*(z1-z0); x, z = r.uniform(x0, x1-w), r.uniform(z0, z1-h); k = r.random(); q = min(w, h)/2
        if .4 <= k < .75: w = h = 2*q
        v = 1+max([l for a, b, e, f, l in D if a < x+w and x < b and e < z+h and z < f], default=0); D.append((x, x+w, z, z+h, v)); e = y+.012*v
        if k < .4: g.quad(c, (x+w, e, z), (x, e, z), (x, e, z+h), (x+w, e, z+h), (0, 1, 0))
        elif k < .75: g.poly(c, [(x+q-q*cos(2*pi*j/14), e, z+q+q*sin(2*pi*j/14)) for j in range(14)], (0, 1, 0))
        else: g.tri(c, (x+w, e, z), (x, e, z), (x+w*r.random(), e, z+h), (0, 1, 0))
def menu(g, r, x0, x1, z0, z1, y, n=3, back='#26201c', c='#f0b45a'):
    """lit menu boards looking to +y: pictures of dishes and lines"""
    w = (x1-x0)/n
    for i in range(n):
        a, b = x0+w*i+.03, x0+w*(i+1)-.03; slab(g, BLK, ((a+b)/2, y, (z0+z1)/2), b-a, z1-z0, pi/2, .06, .04); k = tuple(v*.55 for v in C(back)); slab(g, glow(), ((a+b)/2, y+.014, (z0+z1)/2), b-a-.05, z1-z0-.05, pi/2, .06, 0, C_=[k]*4); e = y+.028; H = z1-z0
        q = tuple(v*.8 for v in C(r.choice(('#e8743b', '#d9a13b', '#8ab54a', '#c94f3b', '#f0d9a8')))); X = a+(b-a)*.27; R = min(H*.33, (b-a)*.2); g.poly(glow(tuple(v*.75 for v in C('#f4efe4'))), [(X-R*cos(2*pi*j/12), e+.0, (z0+z1)/2+R*sin(2*pi*j/12)) for j in range(12)], (0, 1, 0)); g.poly(glow(q), [(X-R*.68*cos(2*pi*j/10), e+.013, (z0+z1)/2+R*.68*sin(2*pi*j/10)) for j in range(10)], (0, 1, 0))
        for j in range(4): zz = z0+H*(.2+.17*j); L = (b-a)*r.uniform(.22, .36); xx = a+(b-a)*.92; g.quad(glow(tuple(v*.7 for v in C('#f4efe4' if j < 3 else c))), (xx, e, zz), (xx-L, e, zz), (xx-L, e, zz+H*.05), (xx, e, zz+H*.05), (0, 1, 0))
