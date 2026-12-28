"""kit_struct.py - columns, edges, cornices, screens. Pieces marked run / run_x repeat without a seam."""
from kit import *
from kit_mats import *
RX = [(3.2, 0, 0), (-3.2, 0, 0)]; RY = [(0, 3.2, 0), (0, -3.2, 0)]; R1 = [(1, 0, 0), (-1, 0, 0)]
COL = M(MATT, MEAN[9], t=1, var=0, dust=.1)      # smooth painted concrete: the plaster texture would be smeared over a round shaft
def shaft(g, prof, ys, cs, m=COL, crease=50., noise=.022):
    """upright prism over the plan `prof` [(x, z)..] counter-clockwise seen from above; ys = heights, cs = brightness there (dirt at the foot, shade under the ceiling)"""
    n = len(prof); P = [np.array(p, float) for p in prof]; S = g.segs(prof, True, crease); ph = g.r.uniform(0, 6, 3)
    for a, b, na, nb in S:
        V, N, C = [], [], []
        for y, c in zip(ys, cs):
            for p, q in ((a, na), (b, nb)): V.append((p[0], y, p[1])); N.append((q[0], 0, q[1])); f = math.atan2(p[1], p[0]); C.append(c*(1+(noise*(sin(2*f+ph[0]+y*2.1)+.7*sin(3*f+ph[1]-y*3.7)) if g.hi and .01 < y < 3.19 else 0)))
        g.mesh(m, V, N, [t for j in range(len(ys)-1) for t in ((2*j, 2*j+2, 2*j+3), (2*j, 2*j+3, 2*j+1))], 1., C)
YS, CS = (0, .10, .45, 1.7, 2.95, 3.2), (.74, .86, .97, 1., 1., .97)
def ring_(r, n): return [(r*cos(2*pi*i/n), -r*sin(2*pi*i/n)) for i in range(n)][::-1]
@mod('col_round', kind='ground', tint='paint', tags=['column'], origin='ground')
def col_round(g): shaft(g, ring_(.18, 14 if g.hi else 8), *((YS[::1], CS) if g.hi else ((0, 3.2), (.95, 1.))))
@mod('col_square', kind='ground', tint='paint', tags=['column'], origin='ground')
def col_square(g): p = chamfer(-.17, -.17, .17, .17, .014 if g.hi else 0); shaft(g, p, *((YS, CS) if g.hi else ((0, 3.2), (.95, 1.))), crease=30)
@mod('col_v', kind='ground', tint='paint', tags=['column'], origin='ground')
def col_v(g):      # two legs that spread from one foot to the beam
    for s in (-1, 1):
        w, d = .118 if s > 0 else .122, .145 if s > 0 else .150; b = .012 if g.hi else 0; p = chamfer(-w, -d, w, d, b); f = lambda y: s*(.095+.70*y/3.2); Y, C = ((0, .3, 1.7, 2.9, 3.2), (.80, .95, 1., 1., .97)) if g.hi else ((0, 3.2), (.95, 1.)); k = s*.70/3.2
        for a, q, na, nq in g.segs(p, True, 30):
            V, N, Cc = [], [], []
            for y, c in zip(Y, C):
                for o, m_ in ((a, na), (q, nq)): V.append((f(y)+o[0], y, o[1])); N.append(unit((m_[0], -k*m_[0], m_[1]))); Cc.append(c)
            g.mesh(COL, V, N, [t for j in range(len(Y)-1) for t in ((2*j, 2*j+2, 2*j+3), (2*j, 2*j+3, 2*j+1))], 1., Cc)
    if g.hi: g.box(COL.k(.86), -.27, 0, -.18, .27, .12, .18, .012, 'y')
@mod('beam_edge', tint='paint', tags=['run_x'], origin='part', ghost=R1, run_x=1.)
def beam_edge(g): g.ext(PAINT, chamfer(0, -.02, .30, .06, .012, (0, 1, 1, 0)), -.5, .5, caps=(0, 0))
@mod('parapet_cap', kind='free', tint='paint', tags=['run_x'], origin='part', ghost=R1, run_x=1.)
def parapet_cap(g):
    g.ext(PAINT, [(0, .035), (.052, .035), (.065, .022), (.085, -.10), (.065, -.222), (.052, -.235), (0, -.235), (0, -.222), (.018, -.215), (.018, .015), (0, .022)] if g.hi else [(0, .035), (.052, .035), (.085, -.10), (.052, -.235), (0, -.235)], -.5, .5, caps=(0, 0), crease=30)
    if g.hi: g.stain(PAINT, .21, .002, .050, .34, .0372, .84, .8) if False else None
@mod('cornice_stone', tint='none', tags=['run_x', 'stone'], origin='part', ghost=R1, run_x=1.)
def cornice_stone(g):
    p = [(0, 0), (0, .03), (.05, .035), (.06, .055), (.09, .09), (.13, .11), (.14, .13), (.17, .13), (.18, .20), (.27, .21), (.30, .235), (.32, .24), (.32, 0)] if g.hi else [(0, 0), (.02, .035), (.14, .12), (.18, .20), (.32, .24), (.32, 0)]; g.ext(STONE, p, -.5, .5, caps=(0, 0), crease=35)
    if g.hi: [g.ext(STONE, [(.172, .02), (.172, .186), (.150, .192), (.108, .150), (.098, .090), (.098, .02)], x-.045, x+.045, 'x', skip=(5,) if False else ()) for x in (-.375, -.125, .125, .375)]
@mod('stringcourse', tint='paint', tags=['run_x'], origin='part', ghost=R1, run_x=1.)
def stringcourse(g): g.ext(PAINT, [(0, 0), (0, .035), (.025, .05), (.085, .055), (.095, .05), (.115, 0)] if g.hi else [(0, 0), (0, .04), (.095, .05), (.115, 0)], -.5, .5, caps=(0, 0))
@mod('corner_quoin', kind='free', tint='none', tags=['stone'], origin='part', ghost=[(0, .5, 0), (0, -.5, 0)], run=.5)
def corner_quoin(g):   # at the corner of two walls: x to the left, z out of the first wall; the second wall looks to +x
    g.box(STONE, -.42, .004, -.24, .022, .246, .022, .010, 'xz') if g.hi else g.box(STONE, -.42, .004, -.24, .022, .246, .022, 0, 'xzyY'); g.box(STONE, -.24, .254, -.42, .022, .496, .022, .010 if g.hi else 0, 'xz' if g.hi else 'xzyY')
@mod('fin_vertical', tint='none', tags=['office', 'run'], origin='floor', ghost=RY, run=3.2)
def fin_vertical(g):
    g.box(ALU_G, -.035, 0, .02, .035, 3.2, .32, .008, 'yYz')
    if g.hi: [g.box(GALV_D, -.05, y, 0, .05, y+.10, .024, .003, 'z') for y in (.5, 2.6)]; g.box(ALU_G.k(.45), -.0372, 0, .160, .0372, 3.2, .166, 0, 'yYzZ')
@mod('ledge_window', tint='none', tags=['office', 'run_x'], origin='part', ghost=RX, run_x=3.2)
def ledge_window(g):
    g.ext(CONC_L, [(0, 0), (0, .16), (.012, .175), (.10, .18), (.13, .155), (.16, 0)] if g.hi else [(0, 0), (0, .18), (.10, .18), (.16, 0)], -1.6, 1.6, caps=(0, 0), crease=30, cuts=3)
    if g.hi: [g.quad(CONC_D.k(.55), (x-.005, .012, .1785), (x+.005, .012, .1785), (x+.005, .098, .1825), (x-.005, .098, .1825)) for x in (-.8, .8)]; [g.quad(CONC_D.k(.55), (x-.005, .1335, .1575), (x+.005, .1335, .1575), (x+.005, .1625, .004), (x-.005, .1625, .004)) for x in (-.8, .8)]
@mod('louver_panel', tint='none', tags=['service'], origin='part')
def louver_panel(g):
    m = M(SATIN, '#9d9d96', t=2, var=.02, dust=.3); w, h = .60, .45
    if g.lo: g.box(m, -w/2, 0, 0, w/2, h, .040, 0, 'zyYxX'); g.quad(m.k(.55), (-w/2+.04, .04, .043), (w/2-.04, .04, .043), (w/2-.04, h-.04, .043), (-w/2+.04, h-.04, .043)); return
    g.ring(m, -w/2, 0, w/2, h, .035, 0, .045, .003); g.quad(VOID, (-w/2+.03, .03, .003), (w/2-.03, .03, .003), (w/2-.03, h-.03, .003), (-w/2+.03, h-.03, .003)); n = 9; p = (h-.07)/n
    for i in range(n): y = .035+i*p; g.quad(m, (-w/2+.034, y, .040), (w/2-.034, y, .040), (w/2-.034, y+p*.86, .012), (-w/2+.034, y+p*.86, .012)); g.quad(m.k(.6), (-w/2+.034, y+.0, .0375), (-w/2+.034, y+p*.86, .0095), (w/2-.034, y+p*.86, .0095), (w/2-.034, y+.0, .0375)) if False else None
    [g.lathe(GALV_D, x, y, .045, [(.007, 0), (.005, .003), (0, .004)], 6, 'z') for x in (-w/2+.018, w/2-.018) for y in (.018, h-.018)]
def behind(g, X, z, dark=VOID):
    """what one guesses of the stairs behind a screen: landing and the slab of a flight, both in deep shade"""
    g.quad(dark, (-X, 0, z), (X, 0, z), (X, 3.2, z), (-X, 3.2, z)); s = M(MATT, '#3c3a35', var=0, dust=0)
    if g.hi: g.quad(s, (-X, 1.52, z+.003), (X, 1.52, z+.003), (X, 1.74, z+.003), (-X, 1.74, z+.003)); g.quad(s.k(.8), (-X, .02, z+.0025), (X, 1.30, z+.0025), (X, 1.52, z+.0025), (-X, .24, z+.0025)); g.quad(s.k(.65), (-X, 2.92, z+.0025), (X, 1.74, z+.0025), (X, 1.92, z+.0025), (-X, 3.14, z+.0025))
@mod('brise_soleil', tint='paint', tags=['block', 'run'], origin='floor', ghost=RY, run=3.2, dist=.7)
def brise_soleil(g):   # screen of precast square blocks, each a little out of line with its neighbour
    n, k, s, d = 5, 10, .32, .145; X0 = n*s/2; m = PAINT; w = .026
    if g.lo:
        behind(g, X0, .02, DARK); [g.quad(m.k(.92), (-X0+i*s-.03, 0, d), (-X0+i*s+.03, 0, d), (-X0+i*s+.03, 3.2, d), (-X0+i*s-.03, 3.2, d)) for i in range(n+1)]; [g.quad(m.k(.9), (-X0, j*s-.03, d-.006), (X0, j*s-.03, d-.006), (X0, j*s+.03, d-.006), (-X0, j*s+.03, d-.006)) for j in range(k)]
        [g.quad(m, *([(q*(X0+.05), 0, d), (q*(X0+.05), 0, 0), (q*(X0+.05), 3.2, 0), (q*(X0+.05), 3.2, d)] if q > 0 else [(q*(X0+.05), 0, 0), (q*(X0+.05), 0, d), (q*(X0+.05), 3.2, d), (q*(X0+.05), 3.2, 0)])) for q in (-1, 1)]; return
    behind(g, X0, .004)
    for i in range(n):
        for j in range(k):
            x, y = -X0+i*s, j*s; z = d+g.j(.0025); t = 1+g.j(.035); g.ring(m, x+.0015, y+.0015, x+s-.0015, y+s-.0015, w, .004, z, 0, tone=t, outer=False)
    for q in (-1, 1): a, b = sorted((q*X0, q*(X0+.055))); g.box(m, a, 0, 0, b, 3.2, d+.022, .008, 'yYz')
@mod('stair_glass', tint='paint', tags=['bauhaus', 'run'], origin='floor', ghost=RY, run=3.2, dist=.7)
def stair_glass(g):    # the "thermometer" of a Bauhaus stairwell: tall strip of small steel panes in a plaster frame
    w = .60; m = M(SATIN, '#59625e', t=2, var=.02, dust=.12)
    for s in (-1, 1): a, b = sorted((s*w, s*(w+.13))); g.box(PAINT, a, 0, 0, b, 3.2, .115, .010, 'yYz')
    n = 8 if g.hi else 4; p = 3.2/n
    if g.lo: g.quad(GLASS_D, (-w, 0, .02), (w, 0, .02), (w, 3.2, .02), (-w, 3.2, .02)); [g.quad(m, (x-.014, 0, .045), (x+.014, 0, .045), (x+.014, 3.2, .045), (x-.014, 3.2, .045)) for x in (0,)]; [g.quad(m, (-w, p*i-.014, .043), (w, p*i-.014, .043), (w, p*i+.014, .043), (-w, p*i+.014, .043)) for i in range(n)]; return
    g.box(DARK, -w, 0, 0, w, 3.2, .004, 0, 'yYzxX'); [g.box(m, x-.013, 0, .010, x+.013, 3.2, .052, .003, 'yYz') for x in (-w+.013, 0, w-.013)]
    for i in range(n):
        for a, b in ((-w+.026, -.013), (.013, w-.026)):
            y0, y1 = p*i+.013, p*(i+1)-.013; op = (i in (2, 6)) and a > 0; e, f = g.j(.0035), g.j(.0035); c = GLASS_D.k(g.r.uniform(.75, 1.5))
            if op:      # top-hung light, pushed open by a hand's breadth
                q = .085; g.quad(VOID, (a, y0, .006), (b, y0, .006), (b, y1, .006), (a, y1, .006)); A = [(a+.004, y0+.004, .050+q), (b-.004, y0+.004, .050+q), (b-.004, y1-.004, .050), (a+.004, y1-.004, .050)]; g.quad(c, *A); L = [np.array(v) for v in A]; [g.bar(m, L[j], L[(j+1) % 4], .024, .018, up=(0, .24, 1)) for j in range(4)]; g.bar(GALV_D, (a+.03, y0+.05, .045), (a+.03, y0+.03, .050+q), .008, .004)
            else: g.quad(c, (a, y0, .024+e), (b, y0, .024-e), (b, y1, .024+f), (a, y1, .024-f))
        g.box(m, -w+.026, p*i-.013, .012, w-.026, p*i+.013, .050, .003, 'zxX')
@mod('scaffold', kind='wall', tint='none', tags=['site', 'run', 'run_x'], origin='floor', ghost=RX+RY, run=3.2, run_x=3.2)
def scaffold(g):       # one storey and one bay: two rows of tubes, planks at floor level, rails, debris net tied to the outer row
    z0, z1 = .28, 1.08; m = GALV; net = M(MATT, '#8f9b90', t=2, var=.0, dust=.12); Xs = (-.8, .8)
    f = lambda x, y: .040*sin(pi*(x+.8)/1.6)**2*(1 if True else 0)*(.35+.65*sin(pi*max(0, min(1, (y-.30)/2.75))))+.016*sin(x*2*pi/3.2*5+y*1.7)*sin(y*2.1)
    if g.lo:
        [g.quad(m, (x-.03, 0, z1), (x+.03, 0, z1), (x+.03, .35, z1), (x-.03, .35, z1)) for x in Xs]; g.box(WOOD_G, -1.6, -.02, z0, 1.6, .20, z1+.02, 0, 'xXzY'); g.quad(net, (-1.6, .32, z1+.10), (1.6, .32, z1+.10), (1.6, 3.02, z1+.10), (-1.6, 3.02, z1+.10)); g.quad(net.k(.7), (1.6, .32, z1+.09), (-1.6, .32, z1+.09), (-1.6, 3.02, z1+.09), (1.6, 3.02, z1+.09)); return
    for x in Xs:
        [g.tube(m, [(x, 0, z), (x, 3.2, z)], .024, 7) for z in (z0, z1)]; g.tube(m, [(x, -.055, z0-.10), (x, -.055, z1+.08)], .022, 6); [g.box(GALV_D, x-.034, y-.026, z-.034, x+.034, y+.026, z+.034, .006) for z in (z0, z1) for y in (-.03+.0,)]; g.tube(m, [(x+.03, 1.95, z0), (x+.03, 1.95, .0)], .020, 5) if x < 0 else None
    for y, r in ((.52, .019), (1.05, .021), (-.012, .021)): g.tube(m, [(-1.6, y, z1+.045), (1.6, y, z1+.045)], r, 6)
    g.rod(m, (-.76, .05, z1+.043), (.76, 3.1, z1+.043), .018, 6); g.tube(m, [(-1.6, -.012, z0-.045), (1.6, -.012, z0-.045)], .021, 5)
    for i in range(3): a = z0+.045+i*.255; [g.box(WOOD_G, x0+.004, -.030+g.j(.003), a, x1-.004, .008+g.j(.004), a+.245, .004, '') for x0, x1 in (((-1.6, .3), (.3, 1.6)) if i % 2 else ((-1.6, 1.6),))]
    g.box(WOOD_G.k(1.05), -1.6, .012, z1-.052, 1.6, .165, z1-.026, .003, 'xX')
    nx, ny = 12, 5; Y = [.30, .75, 1.35, 2.0, 2.6, 3.04]; W = nx+1; e = lambda x, y: (y-.30)/2.74
    def P(i, j): x = -1.6+3.2*i/nx; y = Y[j]; t = sin(pi*((x+.8) % 1.6)/1.6); y += (.085*t*(j == 0) - .07*t*(j == ny)); return (x, y, z1+.094+f(x, y)+.006*(j in (0, ny)))
    V = [P(i, j) for j in range(ny+1) for i in range(W)]; N = [unit((-(f(x+.02, y)-f(x-.02, y))/.04*2.4, -(f(x, y+.02)-f(x, y-.02))/.04*2.4, 1)) for x, y, z in V]; C = [(1+3.4*(f(x, y)-.02))*(.86 if abs(abs(x)-.8) < .05 else 1)*(1-.10*((k//W) in (0, ny)))*(1+.05*sin(x*5.89+k//W*2)) for k, (x, y, z) in enumerate(V)]; I = [t for j in range(ny) for i in range(nx) for t in ((j*W+i, j*W+i+1, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+W+i))]
    g.mesh(net, V, N, I, 1., C); g.mesh(net.k(.72), np.array(V)-[0, 0, .003], -np.array(N), [t[::-1] for t in I], 1., C); [g.tube(CABLE_W, [(x+.02, y, z1+.02), (x+.03, y, z1+.110)], .006, 3) for x in Xs for y in (.36, 1.7, 2.94)]
