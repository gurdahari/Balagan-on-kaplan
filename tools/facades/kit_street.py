"""kit_street.py - along the pavement: garden walls, gates, bins, steps. Origin on the ground, z = 0 is the plot line (fences: their street side is +z)."""
from kit import *
from kit_mats import *
from kit_clutter import boxes, bush
from kit_balcony import flat
RX = [(3.2, 0, 0), (-3.2, 0, 0)]; TAU = 2*pi
wave = lambda x, p, a=0.: sin(TAU*p*x/3.2+a)      # everything along a run repeats after 3.2 m
def dirty(g, m, y1, z, s, ph=0., foot=1., drip=1.):
    """plastered face that looks to s*z: damp and splashed soil at the foot, darker runs under the cap"""
    Y = [0, .06, .17, .34, max(.36, y1-.20), y1] if g.hi else [0, y1]; nx = 12 if g.hi else 1; V, C = [], []; W = nx+1
    for j, y in enumerate(Y):
        for i in range(W):
            x = -1.6+3.2*i/nx; n = .5+.25*wave(x, 3, ph)+.25*wave(x, 5, ph*2+1); d = foot*max(0, 1-y/(.16+.26*n))*(.30+.12*n)+(drip*max(0, 1-(y1-y)/.22)*(.05+.17*max(0, wave(x, 4, ph*3)+.2*wave(x, 7, ph))) if g.hi else .03); V.append((x, y, z)); C.append((1-d, 1-d*1.06, 1-d*1.20))
    I = [t for j in range(len(Y)-1) for i in range(nx) for t in ((j*W+i, j*W+i+1, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+W+i))]; g.mesh(m, V, (0, 0, s), I if s > 0 else [t[::-1] for t in I], 1., C)
def wall(g, h=.75, t=.18, cap=True, m=PAINT, back=True):
    dirty(g, m, h, t/2, 1, 1.); back and dirty(g, m, h, -t/2, -1, 2.6)
    if not cap: g.quad(m, (-1.6, h, t/2), (1.6, h, t/2), (1.6, h, -t/2), (-1.6, h, -t/2)); return
    o = t/2+.032; P = [(h-.004, -t/2+.02), (h-.004, o-.010), (h, o), (h+.046, o), (h+.055, o-.010), (h+.066, 0), (h+.055, -o+.010), (h+.046, -o), (h, -o)] if g.hi else [(h, -o), (h, o), (h+.058, o), (h+.058, -o)]
    if g.lo: g.ext(CONC_L, P, -1.6, 1.6, caps=(0, 0), crease=30); return
    for i in range(4): x = -1.6+.8*i; e = g.j(.0015); g.ext(CONC_L, [(y+e, z+e) for y, z in P], x+.003, x+.797, caps=(0, 0), crease=30, col=None)
    [g.ext(CONC_D.k(.62), [(y-.003 if y > h else y+.003, z*.975) for y, z in P], -1.6+.8*i-(.004 if i else 0), -1.6+.8*i+(.004 if i < 4 else 0), caps=(0, 0), crease=30) for i in range(5)]
@mod('fence_wall', kind='ground', tint='paint', tags=['fence', 'run_x'], origin='ground', ghost=RX, run_x=3.2)
def fence_wall(g): wall(g, .85)
FEN = M(SATIN, '#4b524f', t=2, var=.03, dust=.25)
@mod('fence_wall_bars', kind='ground', tint='paint', tags=['fence', 'run_x'], origin='ground', ghost=RX, run_x=3.2)
def fence_wall_bars(g):
    wall(g, .45); m = FEN; n = 28
    if g.lo:
        for y in (.62, 1.38): g.quad(m, (-1.6, y, .016), (1.6, y, .016), (1.6, y+.035, .016), (-1.6, y+.035, .016), two=True)
        [g.quad(m, (-1.6+3.2*(i+.5)/9-.013, .60, 0), (-1.6+3.2*(i+.5)/9+.013, .60, 0), (-1.6+3.2*(i+.5)/9+.013, 1.50, 0), (-1.6+3.2*(i+.5)/9-.013, 1.50, 0), two=True) for i in range(9)]; return
    for y in (.615, 1.375): g.box(m, -1.6, y, -.020, 1.6, y+.009, .020, 0, 'xX')
    for i in range(n):
        x = -1.6+3.2*(i+.5)/n+g.j(.0015); r = .0068; g.box(m, x-r, .590, -r, x+r, 1.445, r, 0, 'yY'); V = [(x-r, 1.445, r), (x+r, 1.445, r), (x+r, 1.445, -r), (x-r, 1.445, -r)]; [g.poly(m, (V[k], V[(k+1) % 4], (x, 1.478, 0))) for k in range(4)]
    for x in (-.8-3.2/n*0, .8): x += 0; g.box(m, x-.019, .515, -.019, x+.019, 1.374, .019, .003, 'yY'); g.box(m, x-.055, .512, -.055, x+.055, .522, .055, .002, 'y'); [g.lathe(GALV_D, x+a*.040, .522, b*.040, [(.009, 0), (.007, .006), (0, .007)], 6) for a in (-1, 1) for b in (-1, 1)]
HED = M(21, '#353f27', var=0, dust=.0, occ=.85); HLV = [cl('#566140', occ=.6), cl('#434f33', occ=.6), cl('#6b7450', occ=.6)]
@mod('fence_hedge_box', kind='ground', tint='none', tags=['fence', 'plants', 'run_x'], origin='ground', ghost=RX, run_x=3.2)
def fence_hedge_box(g):   # clipped hedge behind a low kerb
    for s in (-1, 1): a, b = sorted((s*.27, s*.35)); g.box(CONC, -1.6, 0, a, 1.6, .24, b, .008, 'xXy')
    g.quad(SOIL, (-1.6, .20, .27), (1.6, .20, .27), (1.6, .20, -.27), (-1.6, .20, -.27)); nx = 16 if g.hi else 1
    def bump(x, u): return .030*wave(x, 2, 1+u*2)+.024*wave(x, 5, u*5)+.020*wave(x, 9, 2+u*8)+.018*sin(u*9+wave(x, 3)) if g.hi else 0
    def F(s, x, y): return np.array([x, y, s*(.20+.085*min(1, (y-.22)/.30)-.05*max(0, (y-1.12)/.12)**2+bump(x+s*.7, y*1.3)*min(1, (y-.20)/.25))])      # side
    def T(x, u): return np.array([x, 1.235+.7*bump(x, u+4)-.055*u*u*u*u, 0+u*F(1, x, 1.24)[2] if u > 0 else -u*F(-1, x, 1.24)[2]])      # top
    for s in (-1, 1):
        Y = (.205, .40, .75, 1.05, None) if g.hi else (.205, None); V = [F(s, x, y) if y else T(x, s) for y in Y for x in np.linspace(-1.6, 1.6, nx+1)]; W = nx+1; C = [(.42, .70, .95, 1.05, 1.0)[k//W if g.hi else 3*(k//W)]*(1+3.2*bump(v[0]+s*.7, v[1]*1.3)) for k, v in enumerate(V)]
        I = [t for q in range(len(Y)-1) for i in range(nx) for t in ((q*W+i, q*W+i+1, q*W+W+i+1), (q*W+i, q*W+W+i+1, q*W+W+i))]; g.mesh(HED, V, unit((0, .10, s)), I if s > 0 else [t[::-1] for t in I], 1., C)
    U = (-1, -.45, .45, 1) if g.hi else (-1, 1); W = nx+1; V = [T(x, u) for u in U for x in np.linspace(-1.6, 1.6, nx+1)]; g.mesh(HED, V, (0, 1, 0), [t[::-1] for q in range(len(U)-1) for i in range(nx) for t in ((q*W+i, q*W+i+1, q*W+W+i+1), (q*W+i, q*W+W+i+1, q*W+W+i))], 1., [1.1+3*bump(v[0], v[2]*3+4) for v in V])
    if g.lo: return
    Q = []; n = 330
    for i in range(n):
        x = -1.6+3.2*(i+.5)/n+g.j(.02); a = (i*.6180339) % 1
        if a < .34: u = (a/.34)**.62; y = .30+.92*u; p, d = F(1, x, y), unit((0, .25, 1))
        elif a < .56: u = ((a-.34)/.22)**.62; y = .30+.92*u; p, d = F(-1, x, y), unit((0, .25, -1))
        else: u = 2*(a-.56)/.44-1; u = math.copysign(abs(u)**.55, u); p, d = T(x, u), unit((0, 1, u*.6))
        Q.append((*(p+d*g.r.uniform(-.004, .030)), *d))
    for i, m in enumerate(HLV): g.leaves(m, Q[i::3], .072, .8, .22, wide=.60, droop=.25)
@mod('gate_steel', kind='ground', tint='none', tags=['fence', 'gate'], origin='ground')
def gate_steel(g):
    m = FEN; H = 1.62
    for s in (-1, 1):
        g.box(m, s*.56-.035, 0, -.035, s*.56+.035, 1.76, .035, .004, 'yY'); g.box(m, s*.56-.042, 1.76, -.042, s*.56+.042, 1.772, .042, .003, 'y' if g.lo else '')
        if g.hi: g.box(CONC, s*.56-.10, 0, -.10, s*.56+.10, .035, .10, .008, 'y')
    if g.lo: g.quad(m, (-.51, .08, 0), (.51, .08, 0), (.51, .46, 0), (-.51, .46, 0), two=True); [g.quad(m, (x-.02, .46, 0), (x+.02, .46, 0), (x+.02, H, 0), (x-.02, H, 0), two=True) for x in (-.49, -.24, 0, .24, .49)]; g.quad(m, (-.51, H-.03, .002), (.51, H-.03, .002), (.51, H+.02, .002), (-.51, H+.02, .002), two=True); return
    x0, x1 = -.508, .512; g.ring(m, x0, .075, x1, H+.02, .040, -.020, .020, .003, back=True); g.box(m, x0+.04, .455, -.018, x1-.04, .490, .018, .002, 'xX'); g.box(m.k(1.06), x0+.04, .115, -.002, x1-.04, .455, .003, 0, 'xXyY'); [g.box(m, x0+.09, .165, .003, x1-.09, .405, .0065, .002, 'z'), g.box(m, x0+.09, .165, -.0055, x1-.09, .405, -.002, .002, 'Z')]
    n = 9; [g.box(m, x0+.04+(x1-x0-.08)*i/n-.0065, .490, -.0065, x0+.04+(x1-x0-.08)*i/n+.0065, H-.02, .0065, 0, 'yY') for i in range(1, n)]
    for y in (.24, 1.42): g.cyl(GALV_D, -.517, y, .026, .011, .10, 8, .002, bottom=True); g.box(m, -.525, y+.03, .015, -.40, y+.07, .024, .002, 'z')
    g.box(m.k(.95), .395, .93, -.026, .485, 1.13, .026, .004); [g.tube(GALV, fillet([(.440, 1.07, s*.024), (.440, 1.07, s*.072), (.325, 1.066, s*.074)], .020, 2), .0085, 6, True) for s in (-1, 1)]; g.lathe(GALV_D, .440, .985, .026, [(.013, 0), (.013, .004), (.006, .005), (0, .003)], 9, 'z', crease=30); g.box(GALV_D, .512, .99, -.014, .524, 1.10, .014, 0, 'x')
def loft(g, m, plan, L, cap=True, crease=50., base=False):
    """body with the plan `plan` (counter-clockwise seen from above, x right, z towards the street = down in the plan) through the levels L = [(y, sx, sz, ox, oz, brightness)..]"""
    S = g.segs(plan, True, crease)
    for a, b, na, nb in S:
        V, N, C = [], [], []
        for i, (y, sx, sz, ox, oz, c) in enumerate(L):
            p, q = L[max(0, i-1)], L[min(len(L)-1, i+1)]; dy = q[0]-p[0] or 1e-6
            for o, n in ((a, na), (b, nb)): sl = -((q[1]-p[1])*abs(o[0]*n[0])+(q[2]-p[2])*abs(o[1]*n[1]))/dy; V.append((o[0]*sx+ox, y, o[1]*sz+oz)); N.append(unit((n[0], np.clip(sl, -3, 3), n[1]))); C.append(c)
        g.mesh(m, V, N, [t for j in range(len(L)-1) for t in ((2*j, 2*j+2, 2*j+3), (2*j, 2*j+3, 2*j+1))], 1., C)
    if cap: y, sx, sz, ox, oz, c = L[-1]; g.poly(m, [(p[0]*sx+ox, y, p[1]*sz+oz) for p in plan][::-1], (0, 1, 0), c)
def wheelie(g, m, x=0., z=0., yaw=0., h=1.07, w=.58, d=.70, simple=False):
    """two-wheeled 240 l bin: tapered body with a pressed panel, comb rim, domed lid, handle and wheels at the back"""
    with g.at(x, 0, z, ry=yaw):
        lid = m.k(.90); b = .84
        if g.lo:
            A = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; F = [(-w/2*b, d/2*b), (w/2*b, d/2*b), (w/2, d/2), (-w/2, d/2)]; y1 = h-.09
            P = [(-w/2, d/2), (w/2, d/2), (w/2, -d/2), (-w/2, -d/2)]; [g.quad(m, (P[i][0]*b, .03, P[i][1]*b), (P[(i+1) % 4][0]*b, .03, P[(i+1) % 4][1]*b), (P[(i+1) % 4][0], y1, P[(i+1) % 4][1]), (P[i][0], y1, P[i][1]), tone=.92) for i in range(4)]; T = [(p[0]*1.05, y1, p[1]*1.05) for p in P]; g.poly(lid, [(0, h, 0)]+T+[T[0]], (0, 1, 0)); return
        pl = [(px, -pz) for px, pz in chamfer(-w/2, -d/2, w/2, d/2, .055)][::-1]; pl = pl if sum(pl[i-1][0]*pl[i][1]-pl[i][0]*pl[i-1][1] for i in range(len(pl))) > 0 else pl[::-1]
        y1 = h-.115; loft(g, m, pl, [(.035, b*.97, b*.97, 0, .012, .66), (.12, b, b, 0, .010, .84), (.50, .92, .92, 0, .004, .97), (y1-.05, .995, .995, 0, 0, 1.)], False); g.poly(m.k(.5), [(p[0]*b*.97, .035, p[1]*b*.97+.012) for p in pl], (0, -1, 0))
        loft(g, m, pl, [(y1-.052, .99, .99, 0, 0, .55), (y1-.052, 1.055, 1.05, 0, 0, .8), (y1-.010, 1.06, 1.055, 0, 0, 1.)], True)
        for i in range(-3, 4) if not simple else (): g.box(m, i*.068-.008, y1-.125, d/2*.985-.012, i*.068+.008, y1-.052, d/2*1.045, .002, 'zY')      # comb that the lorry grips
        # pressed panel on the front, one rib on each flank
        t = math.atan2(d/2*(1-b), y1-.06); f = lambda y: d/2*(b+(1-b)*(y-.10)/(y1-.15))+.006
        g.ext(m.k(.93), [(.26, f(.26)-.004), (.27, f(.27)+.008), (y1-.22, f(y1-.22)+.008), (y1-.21, f(y1-.21)-.004)], -w*.31, w*.31, 'x', closed=False, caps=(0, 0), crease=20); [g.quad(m.k(.92), *([(s*w*.31, .27, f(.27)+.008), (s*w*.31+s*.008, .26, f(.26)-.004), (s*w*.31+s*.008, y1-.21, f(y1-.21)-.004), (s*w*.31, y1-.22, f(y1-.22)+.008)][::s])) for s in (-1, 1)]
        Yl = y1-.004; loft(g, lid, pl, [(Yl, 1.075, 1.075, 0, .004, .72), (Yl+.040, 1.085, 1.085, 0, .004, .95), (Yl+.062, 1.03, 1.03, 0, .002, 1.03), (Yl+.098, .80, .80, 0, -.012, 1.05), (Yl+.112, .45, .45, 0, -.02, 1.05)], True, 70)
        g.box(lid.k(.92), -.10, Yl+.012, d/2*1.085-.004, .10, Yl+.032, d/2*1.085+.030, .005, 'z')
        if simple: return
        for s in (-1, 1): g.box(m, s*w*.30-.022, y1-.10, -d/2*1.055-.055, s*w*.30+.022, y1+.022, -d/2*1.0, .006, 'Z'); g.lathe(RUBBER, s*(w/2-.004)-(.048 if s > 0 else 0), .10, -d/2*b-.012, [(0, 0), (.070, 0), (.096, .006), (.100, .014), (.100, .036), (.096, .043), (.070, .048), (0, .044)], 14, 'x', crease=45); g.lathe(m.k(.8), s*(w/2+(-.004 if s < 0 else -.004)), .10, -d/2*b-.012, ([(.055, 0), (.050, .006), (.018, .010), (0, .010)] if s > 0 else [(0, -.010), (.018, -.010), (.050, -.006), (.055, 0)]), 10, 'x', crease=30)
        g.tube(m, [(-w*.40, y1+.002, -d/2-.082), (w*.40, y1+.002, -d/2-.082)], .015, 7, True)
BING = M(SATIN, '#56614f', var=.03, dust=.30); BINO = M(SATIN, '#9f7a63', var=.03, dust=.30)
@mod('bin_green', kind='ground', tags=['bin'], origin='ground')
def bin_green(g): wheelie(g, BING)
@mod('bin_orange', kind='ground', tags=['bin'], origin='ground')
def bin_orange(g): wheelie(g, BINO, h=1.09)
@mod('bins_niche', kind='front', tint='paint', tags=['bin'], origin='ground')
def bins_niche(g):
    for s in (-1, 1): a, b = sorted((s*1.6, s*1.47)); g.box(PAINT, a, 0, 0, b, 1.46, .96, .012, 'zyY')
    g.box(PAINT, -1.6, 1.46, 0, 1.6, 1.56, 1.02, .012, 'z')
    if g.hi:
        c = [(.62, .59, .53)]*2; [g.mesh(PAINT, [(s*1.4685, 0, .02), (s*1.4685, 0, .955), (s*1.4685, .34, .955), (s*1.4685, .34, .02)], (-s, 0, 0), [(0, 1, 2), (0, 2, 3)][::1] if s < 0 else [(0, 2, 1), (0, 3, 2)], 1., c+[(1, 1, 1)]*2) for s in (-1, 1)]; [g.stain(PAINT, x, 1.20, 1.458, .13, .9615, .74, 1.) for x in ()]
        for x, a, m in ((-.92, .07, BING), (-.10, -.05, BING), (.80, .12, BINO)): wheelie(g, m, x, .47, a, simple=True)
    else: [g.box(m, x-.29, .06, .14, x+.29, 1.0, .80, 0, 'yz') for x, m in ((-.92, BING), (-.10, BING), (.80, BINO))]
    g.quad(CONC.k(.82), (-1.47, .012, .99), (1.47, .012, .99), (1.47, .012, .004), (-1.47, .012, .004), 5, 2); g.quad(CONC.k(.75), (-1.47, 0, .99), (1.47, 0, .99), (1.47, .012, .99), (-1.47, .012, .99))
@mod('letterbox_row', kind='ground', tags=['door_item'], origin='ground')
def letterbox_row(g):
    with g.at(0, .85, -.08): boxes(g, 6, 2, .26, .17, .16)
    g.ext(M(SATIN, '#96958c', var=.02, dust=.3), [(1.215, -.105), (1.228, -.105), (1.246, .10), (1.236, .112), (1.225, .108)] if g.hi else [(1.215, -.10), (1.23, -.10), (1.246, .11), (1.225, .108)], -.83, .83, 'x')
    for x in (-.62, .62):
        g.box(GALV_D, x-.02, 0, -.02, x+.02, .86, .02, .003, 'yY')
        if g.hi: g.box(GALV_D, x-.06, 0, -.06, x+.06, .008, .06, .002, 'y'); [g.lathe(GALV, x+a*.042, .008, b*.042, [(.009, 0), (.007, .007), (0, .008)], 6) for a in (-1, 1) for b in (-1, 1)]
def steps(n):
    def f(g):
        H = .16; P = []; C = []
        for i in range(n):
            d = .30*(n-i); y = H*i
            P += [(y, d), (y+H-.012, d), (y+H-.003, d-.003), (y+H, d-.012)] if g.hi else [(y, d), (y+H, d)]
        P += [(H*n, 0)]; m = TERRAZZO
        if g.lo: g.ext(m, P, -1.6, 1.6, 'x', closed=False, crease=20, caps=(0, 0)); [g.poly(m, [(s*1.6, y, z) for y, z in P[::-s]], (s, 0, 0)) if n == 1 else [g.quad(m, *[(s*1.6, *q) for q in ((H*i, 0), (H*i, .30*(n-i)), (H*i+H, .30*(n-i)), (H*i+H, 0))][::-s], n=(s, 0, 0)) for i in range(n)] for s in (-1, 1)]; return
        for i in range(n):
            d = .30*(n-i); y = H*i; k = 4
            for a in range(k):      # riser: splashed at the foot; nosing worn bright; tread
                x0, x1 = -1.6+3.2*a/k, -1.6+3.2*(a+1)/k; g.quad(m, (x0, y, d), (x1, y, d), (x1, y+H-.012, d), (x0, y+H-.012, d), n=(0, 0, 1), tone=1., col=[(.74, .72, .67)]*2+[(1, 1, 1)]*2); g.mesh(m, [(x0, y+H-.012, d), (x1, y+H-.012, d), (x0, y+H-.0035, d-.0035), (x1, y+H-.0035, d-.0035), (x0, y+H, d-.012), (x1, y+H, d-.012)], [(0, 0, 1)]*2+[unit((0, 1, 1))]*2+[(0, 1, 0)]*2, [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)], 1.); e = 0 if i == n-1 else d-.30
                g.quad(m, (x0, y+H, d-.012), (x1, y+H, d-.012), (x1, y+H, e), (x0, y+H, e), n=(0, 1, 0), tone=1., col=[(1, 1, 1)]*2+[(.80, .78, .74)]*2)
            [g.quad(DARK.k(3.0), (-1.55, y+H+.002, d-q), (1.55, y+H+.002, d-q), (1.55, y+H+.002, d-q-.011), (-1.55, y+H+.002, d-q-.011)) for q in (.034, .055)]
            for s in (-1, 1): g.quad(m, *[(s*1.6, *q) for q in ((y, 0), (y, d), (y+H-.006, d), (y+H, 0))][::-s], n=(s, 0, 0), tone=.93)
    return f
for n in (1, 2, 3): mod(f'step_{n}', kind='front', tags=['steps'], origin='ground', rise=.16*n)(steps(n))
