"""kit_struct.py - columns, edges, cornices, screens."""
from kit import *
from kit_mats import *
RX = [(3.2, 0, 0), (-3.2, 0, 0)]; RY = [(0, 3.2, 0), (0, -3.2, 0)]; R1 = [(1, 0, 0), (-1, 0, 0)]
@mod('col_round', kind='ground', tint='paint', tags=['column'], origin='ground')
def col_round(g): g.lathe(PAINT, 0, 0, 0, [(.18, 0), (.18, .10), (.18, 3.2)] if g.hi else [(.18, 0), (.18, 3.2)], 20); g.hi and g.lathe(PAINT_D, 0, 0, 0, [(.186, 0), (.186, .10), (.18, .104)], 20)
@mod('col_square', kind='ground', tint='paint', tags=['column'], origin='ground')
def col_square(g): g.box(PAINT, -.17, 0, -.17, .17, 3.2, .17, .014, 'yY'); g.hi and g.box(PAINT_D, -.178, 0, -.178, .178, .10, .178, .006, 'y')
@mod('col_v', kind='ground', tint='paint', tags=['column'], origin='ground')
def col_v(g):
    for s in (-1, 1): g.ext(PAINT, chamfer(-.16, -.13, .16, .13, .012), 0, 3.2, 'y', caps=(0, 0)) if False else g.bar(PAINT, (s*.10, 0, 0), (s*.78, 3.2, 0), .30, .24, .012, caps=False, up=(0, 0, 1))
    g.box(PAINT, -.30, 0, -.19, .30, .14, .19, .012, 'y')
@mod('beam_edge', tint='paint', tags=['run_x'], origin='part', ghost=R1, run_x=1.)
def beam_edge(g): g.ext(PAINT, chamfer(0, -.02, .30, .06, .012, (0, 1, 1, 0)), -.5, .5, caps=(0, 0))
@mod('parapet_cap', kind='free', tint='paint', tags=['run_x'], origin='part', ghost=R1, run_x=1.)
def parapet_cap(g): g.ext(PAINT, [(0, .035), (.052, .035), (.065, .022), (.085, -.10), (.065, -.222), (.052, -.235), (0, -.235), (0, -.222), (.018, -.215), (.018, .015), (0, .022)] if g.hi else [(0, .035), (.052, .035), (.085, -.10), (.052, -.235), (0, -.235)], -.5, .5, caps=(0, 0), crease=30)
@mod('cornice_stone', tint='none', tags=['run_x', 'stone'], origin='part', ghost=R1, run_x=1.)
def cornice_stone(g):
    p = [(0, 0), (0, .03), (.05, .035), (.06, .055), (.09, .09), (.13, .11), (.14, .13), (.17, .13), (.18, .20), (.27, .21), (.30, .235), (.32, .24), (.32, 0)] if g.hi else [(0, 0), (.02, .035), (.14, .12), (.18, .20), (.32, .24), (.32, 0)]; g.ext(STONE, p, -.5, .5, caps=(0, 0), crease=35); g.hi and [g.box(STONE, x-.045, .095, .02, x+.045, .175, .185, .005, 'zY') for x in (-.375, -.125, .125, .375)]
@mod('stringcourse', tint='paint', tags=['run_x'], origin='part', ghost=R1, run_x=1.)
def stringcourse(g): g.ext(PAINT, [(0, 0), (0, .035), (.025, .05), (.085, .055), (.095, .05), (.115, 0)] if g.hi else [(0, 0), (0, .04), (.095, .05), (.115, 0)], -.5, .5, caps=(0, 0))
@mod('corner_quoin', kind='free', tint='none', tags=['stone'], origin='part', ghost=[(0, .5, 0), (0, -.5, 0)], run=.5)
def corner_quoin(g):   # at the corner of two walls: x to the left, z out of the first wall; the second wall looks to +x
    g.box(STONE, -.42, .004, -.24, .022, .246, .022, .010, 'xz') if g.hi else g.box(STONE, -.42, .004, -.24, .022, .246, .022, 0, 'xzyY'); g.box(STONE, -.24, .254, -.42, .022, .496, .022, .010 if g.hi else 0, 'xz' if g.hi else 'xzyY')
@mod('fin_vertical', tint='none', tags=['office', 'run'], origin='floor', ghost=RY, run=3.2)
def fin_vertical(g): g.box(ALU_G, -.035, 0, .02, .035, 3.2, .32, .008, 'yYz'); g.hi and [g.box(GALV_D, -.05, y, 0, .05, y+.10, .024, .003, 'z') for y in (.5, 2.6)]
@mod('ledge_window', tint='none', tags=['office', 'run_x'], origin='part', ghost=RX, run_x=3.2)
def ledge_window(g): g.ext(CONC_L, [(0, 0), (.0, .16), (.02, .18), (.10, .18), (.13, .16), (.16, 0)] if g.hi else [(0, 0), (0, .18), (.10, .18), (.16, 0)], -1.6, 1.6, caps=(0, 0), crease=30, cuts=4); g.hi and [g.box(CONC_D.k(.6), x-.005, .0, .1795, x+.005, .10, .1815, 0, 'z') for x in (-.8, .8)]
@mod('louver_panel', tint='none', tags=['service'], origin='part')
def louver_panel(g):
    m = M(SATIN, '#a6a69f', t=2, var=.02); w, h = .60, .45; g.ring(m, -w/2, 0, w/2, h, .035, 0, .045, .003); g.quad(VOID, (-w/2+.03, .03, .003), (w/2-.03, .03, .003), (w/2-.03, h-.03, .003), (-w/2+.03, h-.03, .003)); n = 9 if g.hi else 3; p = (h-.07)/n
    for i in range(n): y = .035+i*p; g.quad(m, (-w/2+.034, y, .040), (w/2-.034, y, .040), (w/2-.034, y+p*.9, .010), (-w/2+.034, y+p*.9, .010))
@mod('brise_soleil', tint='paint', tags=['block', 'run'], origin='floor', ghost=RY, run=3.2, dist=.7)
def brise_soleil(g):   # precast blocks 0.4 x 0.4 with a round-cornered opening
    n, k, s, d = 4, 8, .40, .14; X0 = -n*s/2; m = PAINT
    if g.lo: g.quad(DARK, (X0, 0, .02), (-X0, 0, .02), (-X0, 3.2, .02), (X0, 3.2, .02)); [g.box(m, X0+i*s-.03, 0, .02, X0+i*s+.03, 3.2, d, 0, 'yYz') for i in range(n+1)]; [g.quad(m.k(.9), (X0, j*s-.03, d-.01), (-X0, j*s-.03, d-.01), (-X0, j*s+.03, d-.01), (X0, j*s+.03, d-.01)) for j in range(1, k)]; return
    g.quad(VOID, (X0, 0, .004), (-X0, 0, .004), (-X0, 3.2, .004), (X0, 3.2, .004))
    for i in range(n):
        for j in range(k): x, y = X0+i*s, j*s; q = Polygon([(x, y), (x+s, y), (x+s, y+s), (x, y+s)]).difference(Polygon(chamfer(x+.045, y+.045, x+s-.045, y+s-.045, .09))); g.plate(m, q, .01, d+g.j(.0015), 0, tone=1+g.j(.03))
    g.box(m, X0-.05, 0, 0, X0, 3.2, d+.02, .008, 'yYz'); g.box(m, -X0, 0, 0, -X0+.05, 3.2, d+.02, .008, 'yYz')
@mod('stair_glass', tint='paint', tags=['bauhaus', 'run'], origin='floor', ghost=RY, run=3.2, dist=.7)
def stair_glass(g):
    w = .62; m = M(SATIN, '#5a625f', t=2, var=.02); [g.box(PAINT, s*(w+.06)-.06, 0, 0, s*(w+.06)+.06, 3.2, .11, .010, 'yYz') for s in (-1, 1)]; g.quad(GLASS_D, (-w, 0, .018), (w, 0, .018), (w, 3.2, .018), (-w, 3.2, .018)); [g.box(m, x-.016, 0, .004, x+.016, 3.2, .055, .003, 'yYz') for x in (-w+.016, 0, w-.016)]; n = 8 if g.hi else 4
    for i in range(n): y = 3.2*(i+.5)/n; g.box(m, -w+.03, y-.013, .010, w-.03, y+.013, .050, .003 if g.hi else 0, 'zxX')
@mod('scaffold', kind='wall', tint='none', tags=['site', 'run', 'run_x'], origin='floor', ghost=RX+RY, run=3.2, run_x=3.2)
def scaffold(g):
    z0, z1 = .30, 1.15; m = GALV
    for x in (-1.2, 1.2): [g.tube(m, [(x, 0, z), (x, 3.2, z)], .024, 8) for z in (z0, z1)]; g.tube(m, [(x, 1.02, z0), (x, 1.02, z1)], .020, 6); g.tube(m, [(x, 3.0, z0), (x, 3.0, z1)], .020, 6)
    for y in (.95, 1.95, 1.48): g.tube(m, [(-1.6, y, z1+.03), (1.6, y, z1+.03)], .018 if y != 1.95 else .022, 6)
    g.rod(m, (-1.2, 1.02, z1+.055), (1.2, 2.95, z1+.055), .018, 6); [g.box(WOOD_G.k(1.1), -1.6, 1.06, z0+.02+i*.28, 1.6, 1.10, z0+.29+i*.28, .003, 'xX') for i in range(3)]; g.box(WOOD_G, -1.6, 1.10, z1-.05, 1.6, 1.25, z1-.025, .002, 'xX')
    net = M(23, '#8fa594', var=.03); n, k = (8, 6) if g.hi else (2, 2); f = lambda x, y: .035*sin(x*pi*2/3.2*2)*sin(y*2*pi/3.2)+.02*sin(x*2*pi/3.2*3)
    for sg in (1, -1): V = [(-1.6+3.2*i/n, 3.2*j/k, z1+.10+f(-1.6+3.2*i/n, 3.2*j/k)-(.003 if sg < 0 else 0)) for j in range(k+1) for i in range(n+1)]; W = n+1; I = [t for j in range(k) for i in range(n) for t in ((j*W+i, j*W+i+1, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+W+i))]; N = [unit((-(f(x+.02, y)-f(x-.02, y))/.04*sg, -(f(x, y+.02)-f(x, y-.02))/.04*sg, sg)) for x, y, z in V]; g.mesh(net, V, N, I if sg > 0 else [t[::-1] for t in I], 1. if sg > 0 else .8)
