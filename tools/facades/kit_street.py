"""kit_street.py - along the pavement: garden walls, gates, bins, steps. Origin on the ground, z = 0 is the plot line (fences: their street side is +z)."""
from kit import *
from kit_mats import *
from kit_clutter import boxes, bush
from kit_balcony import flat
RX = [(3.2, 0, 0), (-3.2, 0, 0)]
def wall(g, h=.75, t=.18, cap=True, m=PAINT):
    g.box(m, -1.6, 0, -t/2, 1.6, h, t/2, 0, 'xXy'+('Y' if cap else ''), cell=.8)
    if cap: g.ext(CONC_L, [(h, -t/2-.03), (h, t/2+.03), (h+.05, t/2+.03), (h+.062, t/2+.015), (h+.075, 0), (h+.062, -t/2-.015), (h+.05, -t/2-.03)] if g.hi else [(h, -t/2-.03), (h, t/2+.03), (h+.06, t/2+.03), (h+.06, -t/2-.03)], -1.6, 1.6, caps=(0, 0), crease=30)
@mod('fence_wall', kind='ground', tint='paint', tags=['fence', 'run_x'], origin='ground', ghost=RX, run_x=3.2)
def fence_wall(g): wall(g, .85)
@mod('fence_wall_bars', kind='ground', tint='paint', tags=['fence', 'run_x'], origin='ground', ghost=RX, run_x=3.2)
def fence_wall_bars(g):
    wall(g, .45); m = M(SATIN, '#4d5350', t=2, var=.03); n = 27 if g.hi else 9; r = .007 if g.hi else .013
    for y in (.62, 1.38): g.box(m, -1.6, y, -.012, 1.6, y+.03, .012, 0, 'xX')
    [g.box(m, -1.6+3.2*(i+.5)/n-r, .60, -r, -1.6+3.2*(i+.5)/n+r, 1.50, r, 0, 'y') for i in range(n)]; [g.box(m, x-.02, .50, -.02, x+.02, 1.45, .02, 0, 'y') for x in (-.8, .8)]
@mod('fence_hedge_box', kind='ground', tint='none', tags=['fence', 'plants', 'run_x'], origin='ground', ghost=RX, run_x=3.2)
def fence_hedge_box(g):
    g.box(CONC_L, -1.6, 0, -.30, 1.6, .42, -.22, .0, 'xXy'); g.box(CONC_L, -1.6, 0, .22, 1.6, .42, .30, .0, 'xXy'); g.box(SOIL, -1.6, .3, -.22, 1.6, .37, .22, 0, 'xXyzZ'); h = M(21, '#4d6432', var=0); n, k = (12, 4) if g.hi else (2, 1); f = lambda x, a: .012*sin(x*2*pi/3.2*5+a*3)+.018*sin(x*2*pi/3.2*3+a)
    prof = [(.36, -.26), (.95, -.30), (1.22, -.22), (1.28, 0), (1.22, .22), (.95, .30), (.36, .26)] if g.hi else [(.36, -.28), (1.2, -.28), (1.2, .28), (.36, .28)]; V, N, I = [], [], []; W = len(prof)
    for i in range(n+1): x = -1.6+3.2*i/n; V += [(x, y*(1+f(x, q)*.6), z*(1+f(x, q)*3)) for q, (y, z) in enumerate(prof)]; N += [unit((0, (y-.75)*.9, z*2.4)) for y, z in prof]
    for i in range(n): I += [t for q in range(W-1) for t in ((i*W+q, i*W+q+1, i*W+W+q+1), (i*W+q, i*W+W+q+1, i*W+W+q))]
    g.mesh(h, V, N, I); P = []
    for _ in range(160 if g.hi else 0): x = g.r.uniform(-1.55, 1.55); a = g.r.uniform(.0, pi); P.append((x, .82+.46*sin(a), .30*cos(a), 0, sin(a), cos(a)))
    g.leaves(LEAF[2], P[::2], .07); g.leaves(LEAF[0], P[1::2], .07)
@mod('gate_steel', kind='ground', tint='none', tags=['fence', 'gate'], origin='ground')
def gate_steel(g):
    m = M(SATIN, '#4d5350', t=2, var=.02); [g.box(m, s*.56-.035, 0, -.035, s*.56+.035, 1.75, .035, .004, 'y') for s in (-1, 1)]; g.ring(m, -.515, .08, .515, 1.68, .04, -.018, .018, .003, back=True); n = 8 if g.hi else 4; [g.box(m, -.475+.95*i/n-.007, .12, -.007, -.475+.95*i/n+.007, 1.64, .007, 0, 'yY') for i in range(1, n)]; g.box(m, -.475, .80, -.012, .475, .86, .012, 0, 'xX'); g.box(m.k(.95), .36, .92, -.025, .48, 1.12, .025, .003); g.tube(GALV, fillet([(.42, 1.04, .02), (.42, 1.04, .075), (.31, 1.04, .075)], .02, 2), .009, 6, True)
def wheelie(g, m, x=0., z=0., yaw=0., h=1.0, w=.56, d=.62):
    with g.at(x, 0, z, ry=yaw):
        V = []; b, t = .84, 1.; y0, y1 = .09, h*.90
        P0 = chamfer(-w/2*b, -d/2*b, w/2*b, d/2*b, .05); P1 = chamfer(-w/2, -d/2, w/2, d/2, .05); n = 8
        if g.hi:
            for i in range(n): j = (i+1) % n; a, c, e, f = P0[i], P0[j], P1[j], P1[i]; g.quad(m, (c[0], y0, c[1]), (a[0], y0, a[1]), (f[0], y1, f[1]), (e[0], y1, e[1]), tone=1)
        else:
            A = [(-w/2*b, -d/2*b), (w/2*b, -d/2*b), (w/2*b, d/2*b), (-w/2*b, d/2*b)]; [g.quad(m, (A[(i+1) % 4][0], y0, A[(i+1) % 4][1]), (A[i][0], y0, A[i][1]), (A[i][0]/b, y1, A[i][1]/b), (A[(i+1) % 4][0]/b, y1, A[(i+1) % 4][1]/b), tone=1) for i in range(4)]
        g.box(m, -w/2-.018, y1-.05, -d/2-.018, w/2+.018, y1, d/2+.018, .008, 'y'); g.bar(m, (0, y1+.018, -d/2-.03), (0, y1+.05, d/2+.03), w+.05, .03, .010, up=(0, 1, 0)); g.rod(m, (-w/2, y1-.03, -d/2-.07), (w/2, y1-.03, -d/2-.07), .014, 6, True); [g.cyl(RUBBER, s*(w/2+.005)-.025, .10, -d/2*b+.03, .10, .05, 14, .008, 'x', bottom=True) for s in (-1, 1)]; g.hi and [g.box(m, s*w*.3-.012, .2, d/2*b, s*w*.3+.012, y1-.06, d/2+.004, 0, 'z') for s in ()]
BING = M(SATIN, '#4a6048', var=.03, dust=.28); BINO = M(SATIN, '#b06a38', var=.03, dust=.25)
@mod('bin_green', kind='ground', tags=['bin'], origin='ground')
def bin_green(g): wheelie(g, BING)
@mod('bin_orange', kind='ground', tags=['bin'], origin='ground')
def bin_orange(g): wheelie(g, BINO, h=1.05)
@mod('bins_niche', kind='front', tint='paint', tags=['bin'], origin='ground')
def bins_niche(g):
    for x in (-1.5, 1.5): g.box(PAINT, x-.07, 0, 0, x+.07, 1.45, .95, .012, 'zy')
    g.box(PAINT, -1.6, 1.45, 0, 1.6, 1.55, 1.0, .012, 'z'); [wheelie(g, m, x, .45, a) for x, a, m in ((-.92, .06, BING), (-.05, -.05, BING), (.88, .10, BINO))] if g.hi else [g.box(m, x-.29, .06, .14, x+.29, .98, .78, 0, 'yz') for x, m in ((-.92, BING), (-.05, BING), (.88, BINO))]; g.box(CONC, -1.43, 0, 0, 1.43, .03, .95, 0, 'zyxX')
@mod('letterbox_row', kind='ground', tags=['door_item'], origin='ground')
def letterbox_row(g):
    with g.at(0, .85, -.08): boxes(g, 6, 2, .26, .17, .16)
    [g.box(GALV_D, x-.02, 0, -.02, x+.02, .86, .02, 0, 'yY') for x in (-.62, .62)]
def steps(n):
    def f(g):
        for i in range(n): d = .30*(n-i); g.box(TERRAZZO, -1.6, .16*i, 0, 1.6, .16*(i+1), d+.0, .010, 'zy'); g.hi and g.box(DARK.k(2.2), -1.55, .16*(i+1), d-.055, 1.55, .16*(i+1)+.003, d-.02, 0, 'y')
    return f
for n in (1, 2, 3): mod(f'step_{n}', kind='front', tags=['steps'], origin='ground', rise=.16*n)(steps(n))
