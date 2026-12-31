"""kit_door.py - entrances, garages and shop fronts: fill one 3.2 m bay (x -1.6..1.6), origin on the wall plane at ground level.
`hole` = opening the wall has to leave free (x0, y0, x1, y1); everything behind it is a closed box down to z = -3 at most. `clear` = the glass is transparent."""
from kit import *
from kit_mats import *
from kit_balcony import flat, fl
from kit_room import *
INX = M(SATIN, '#b4b5b2', var=.02, dust=.05); NOSE = M(MATT, '#3b3a38', dust=.25); GLZ = GLASS_C
def ent(name, hole=None, clear=True, **o):
    m = dict(kind='front', origin='ground', bay=3.2, dist=5., rays=160); m.update(o)
    if hole: m['hole'] = list(hole)
    if clear: m['clear'] = True
    return mod(name, **m)
def pull(g, x, y0, y1, z, m=INX, r=.014, d=.06):
    """long bar handle on two stand-offs; z = face of the door"""
    g.rod(m, (x, y0, z+d), (x, y1, z+d), r, 8, True); g.hi and [g.rod(m, (x, y, z+d), (x, y, z), r*.62, 5) for y in (y0+.09, y1-.09)]
def leaf(g, m, x0, y0, x1, y1, z, w=.06, wb=.12, glass=GLZ, d=.04, b=.003, gask=True):
    """glazed door wing from z to z + d"""
    g.ring(m, x0, y0, x1, y1, w, z, z+d, b, wb=wb, outer=g.hi); g.hi and gask and g.ring(GASKET, x0+w-.001, y0+wb-.001, x1-w+.001, y1-w+.001, .007, z+d*.4, z+d-.010, 0); pane(g, glass, x0+w-.003, y0+wb-.003, x1-w+.003, y1-w+.003, z+d*.45)
GASKET = M(MATT, '#2c2d2e', var=0, dust=.05)
def fixed(g, x0, y0, x1, y1, z, glass=GLZ):
    """fixed light with its black gasket"""
    if g.hi: g.ring(GASKET, x0-.001, y0-.001, x1+.001, y1+.001, .007, z, z+.012, 0)
    pane(g, glass, x0-.003, y0-.003, x1+.003, y1+.003, z)
def steps(g, m, x0, x1, n, rise, run, last, ends=True, nose=True):
    """n steps in front of the wall; the top one sticks out by `last`"""
    for i in range(n):
        d = last+run*(n-1-i); g.box(m, x0, rise*i, 0, x1, rise*(i+1), d, .008, 'zy', cell=.6)
        if g.hi and nose: [g.quad(NOSE, (x0+.03, rise*(i+1)+.0022, d-q), (x1-.03, rise*(i+1)+.0022, d-q), (x1-.03, rise*(i+1)+.0022, d-q-.012), (x0+.03, rise*(i+1)+.0022, d-q-.012)) for q in (.028, .052)]
def canopy(g, x0, x1, y, d, t=.12, r=0., m=PAINT, top=None, k=4, b=.012):
    """concrete slab over a door: rounded corners, small arris, drip groove"""
    k = k if g.hi else 2; b = b if g.hi else 0; P = [(x0, 0)]+(arc(x0+r, d-r, r, pi, pi/2, k)+arc(x1-r, d-r, r, pi/2, 0, k) if r else [(x0, d), (x1, d)])+[(x1, 0)]
    g.sweep(m, [(-b, y), (0, y+b), (0, y+t-b), (-b, y+t)] if b else [(0, y), (0, y+t)], P, closed=False); Q = Polygon(P); Q = Q.buffer(-b, join_style=2).union(sbox(x0+b, 0, x1-b, d*.5)) if b else Q; flat(g, m, Q, y, False, .5); flat(g, top or M(8, '#a59f93'), Q, y+t, True, 0)
    if g.hi: q = Polygon(P).buffer(-.05, join_style=2); w = q.difference(q.buffer(-.012, join_style=2)).difference(sbox(x0-1, -.1, x1+1, .06)); flat(g, m.k(.45), w, y-.0022, False, 0); g.stain(m, x0+(x1-x0)*.72, y+.012, y+t-.012, .5, d+.0022, .80, .8)
def bell(g, x, y, n=8, z=0., m=INX, cols=2):
    """panel with call buttons, blank name strips and a speaker"""
    h = .13+.030*n; g.box(m, x-.062, y, z, x+.062, y+h, z+.016, .003, 'z')
    if g.hi:
        for i in range(n):
            for c in ((-1, 1) if cols == 2 else (1,)): q = y+.022+.030*i; g.quad(M(SATIN, '#d8d5ca', var=.05), (x+c*.028-.020, q, z+.0182), (x+c*.028+.008, q, z+.0182), (x+c*.028+.008, q+.018, z+.0182), (x+c*.028-.020, q+.018, z+.0182)); g.box(INOX_S, x+c*.028+.011, q+.002, z+.016, x+c*.028+.023, q+.014, z+.0205, 0, 'z')
        [g.quad(VOID, (x-.030, y+h-.028-.012*i, z+.0182), (x+.030, y+h-.028-.012*i, z+.0182), (x+.030, y+h-.023-.012*i, z+.0182), (x-.030, y+h-.023-.012*i, z+.0182)) for i in range(5)]
def mat_(g, x0, x1, z0, z1, y): g.quad(M(MATT, '#37342f', dust=.12), (x0, y+.006, z0), (x1, y+.006, z0), (x1, y+.006, z1), (x0, y+.006, z1))
def surround(g, m, X, H, w=.13, z=.042, b=.010, y0=0., wt=None): g.ring(m, -X-w, y0, X+w, H+(wt or w), w, 0, z, b, wb=0, wt=wt or w)
def joints(g, m, xs, ys, x0, x1, y0, y1, z, w=.004):
    """thin dark lines between slabs or tiles"""
    if g.hi: [g.quad(m, (x-w/2, y0, z), (x+w/2, y0, z), (x+w/2, y1, z), (x-w/2, y1, z)) for x in xs]; [g.quad(m, (x0, y-w/2, z), (x1, y-w/2, z), (x1, y+w/2, z), (x0, y+w/2, z)) for y in ys]

@ent('door_bauhaus', (-1., 0, 1., 2.62), tint='paint', tags=['entrance', 'bauhaus'], steps=.30)
def door_bauhaus(g):
    h0, X, H, zd, zb = .30, 1.0, 2.62, -.62, -1.40; m = M(SATIN, '#4a534f', t=2, var=.02, dust=.12); yT = h0+2.02; xm = .24
    steps(g, TERRAZZO, -1.24, 1.24, 2, .15, .32, .60); surround(g, PAINT, X, H, .12)
    shell(g, -X, h0, X, H, 0, zd+.03, PAINT, PAINT, TERRAZZO, cell=.4)
    if g.hi:       # polished terrazzo dado along the sides, with its little cap
        for s in (-1, 1): g.box(TERRAZZO.k(.93), min(s*X, s*(X-.016)), h0, zd+.03, max(s*X, s*(X-.016)), h0+1.22, -.004, 0, 'yz'+('x' if s < 0 else 'X')); g.box(TERRAZZO.k(1.05), min(s*X, s*(X-.024)), h0+1.22, zd+.03, max(s*X, s*(X-.024)), h0+1.25, -.002, 0, 'z'+('x' if s < 0 else 'X'))
    g.ring(m, -X, h0, X, H, .050, zd-.03, zd+.035, .003, wb=.02); g.box(m, -X+.045, yT, zd-.02, X-.045, yT+.05, zd+.030, .003, 'zxX'); g.box(m, xm-.025, h0+.02, zd-.02, xm+.025, yT, zd+.030, .003, 'zyY')
    leaf(g, m, -X+.055, h0+.014, xm-.029, yT-.004, zd-.014, .062, .20); fixed(g, xm+.025, h0+.02, X-.05, yT, zd-.01); fixed(g, -X+.05, yT+.05, X-.05, H-.05, zd-.01)
    if g.hi:
        for y in (h0+.62, h0+1.02, h0+1.42): g.box(m, -X+.115, y, zd-.004, xm-.09, y+.018, zd+.018, 0, 'zxX')
        for y in (h0+.82, h0+1.42): g.box(m, xm+.025, y, zd-.008, X-.05, y+.018, zd+.018, 0, 'zxX')
        for x in (-.33, .33): g.box(m, x-.009, yT+.05, zd-.008, x+.009, H-.05, zd+.018, 0, 'zyY')
        g.box(M(SATIN, '#8f8c82', var=.02), -X+.13, h0+.035, zd+.026, xm-.10, h0+.195, zd+.0285, 0, 'z'); g.cyl(BRASS, xm-.060, h0+1.02, zd+.026, .014, .010, 8, 0, 'z')
        [g.box(m.k(.9), -X+.045, y, zd+.02, -X+.075, y+.09, zd+.042, 0, 'z') for y in (h0+.2, h0+1.75)]
    pull(g, xm-.13, h0+.78, h0+1.30, zd+.026, M(SATIN, '#a08a5c', var=.03, dust=.05), .015); mat_(g, -.86, .12, zd+.52, zd+.06, h0)
    g.lamps = [(.1, H-.16, -1.0, .55)]; shell(g, -X, h0, X, H, zd-.03, zb, R_('#d2c7ad', 0), R_WHITE, R_FLOOR, R_('#cdc3ab', 0), .45); g.quad(R_('#8d8168', 0), (-X, h0, zb+.003), (X, h0, zb+.003), (X, h0+1.15, zb+.003), (-X, h0+1.15, zb+.003), 4, 2)
    stairs_x(g, -.10, h0, -.98, zb, 5, .245, .165, R_('#a79f90', .03), R_WOODD); letterboxes(g, -.66, h0+1.0, zb+.004, 2, 4, .235, .115, .10); lamp_disc(g, .1, H, -1.0, .12)
    canopy(g, -1.42, 1.42, H+.20, 1.0, .11, .24); lamp_disc(g, 0, H+.20, .48, .11); bell(g, X+.30, 1.38, 6)
CERAM_G = M(29, '#a9b3a6', t=0, var=.02); CERAM_B = M(29, '#c9bfa8', var=.02)
@ent('door_block', (-1.45, 0, 1.45, 2.62), tint='paint', tags=['entrance', 'block'], steps=.15)
def door_block(g):
    h0, X, H, zd = .15, 1.45, 2.62, -.95; A = ALU_N; T = CERAM_B; steps(g, TERRAZZO, -1.58, 1.58, 1, h0, .3, .42); x0, x1 = -.28, 1.30; yT = h0+2.05
    shell(g, -X, h0, X, H, 0, zd, T, PAINT, TERRAZZO, T, .5); surround(g, PAINT, X, H, .10, .035); g.box(T.k(.9), X-.10, h0, zd, X, H, zd+.12, .004, 'zyYX') if g.hi else None
    # aluminium door with rippled glass that lets only light through
    FROST = R_('#8f9a92', 0); g.ring(A, x0, h0, x1, H-.12, .048, zd, zd+.075, .003, wb=.018); g.box(A, x0+.045, yT, zd+.002, x1-.045, yT+.045, zd+.068, .003, 'zxX'); xm = .74; g.box(A, xm-.022, h0+.018, zd+.002, xm+.022, yT, zd+.068, .003, 'zyY'); g.box(PAINT, x0, H-.12, zd, x1, H, zd+.05, 0, 'zYxX')
    g.lamps = [(.35, 2.5, zd+.9, .9), (.3, 2.0, zd+.5, .3)]; g.amb = .35
    def frost(a, b, c, d, z): g.quad(FROST, (a, b, z), (c, b, z), (c, d, z), (a, d, z), 2, 4); g.hi and g.ring(GASKET, a-.001, b-.001, c+.001, d+.001, .007, z, z+.014, 0)
    g.ring(A, x0+.052, h0+.022, xm-.026, yT-.004, .064, zd+.014, zd+.056, .003, wb=.24); g.box(A, x0+.112, h0+1.00, zd+.016, xm-.086, h0+1.085, zd+.054, .003, 'zxX'); frost(x0+.116, h0+.262, xm-.090, h0+1.0, zd+.026); frost(x0+.116, h0+1.085, xm-.090, yT-.068, zd+.026); frost(xm+.022, h0+.018, x1-.048, yT, zd+.022); frost(x0+.048, yT+.045, x1-.048, H-.168, zd+.022)
    pull(g, x0+.145, h0+.82, h0+1.32, zd+.056, INX); g.hi and (g.box(DARK, x0+.075, h0+.90, zd+.056, x0+.102, h0+1.06, zd+.062, .001, 'z'), g.box(A.k(.8), x0+.25, yT-.05, zd+.056, x0+.52, yT-.004, zd+.105, .004, 'z')); mat_(g, x0+.05, xm, zd+.62, zd+.12, h0)
    # letter boxes on the tiled wall, sunk half way into it
    BX = M(SATIN, '#aeb0ac', var=.05, dust=.08); g.box(BX.k(.75), -1.36, h0+.98, zd, -.42, h0+.98+.58, zd+.10, 0, 'z'); n = 0
    if g.lo: pane(g, BX, -1.35, h0+.99, -.43, h0+1.55, zd+.106); [pane(g, VOID.k(2), -1.33, h0+1.09+j*.14, -.45, h0+1.11+j*.14, zd+.112) for j in range(4)]; pane(g, M(MATT, '#c4c0b3', var=0), -1.02, h0+1.72, -.62, h0+2.08, zd+.02)
    for i in range(3) if g.hi else ():
        for j in range(4):
            a, b = -1.345+i*.305, h0+.995+j*.14
            if (i, j) == (2, 1): g.quad(VOID.k(2.5), (a, b, zd+.102), (a+.297, b, zd+.102), (a+.297, b+.132, zd+.102), (a, b+.132, zd+.102)); g.quad(BX, (a, b, zd+.104), (a+.25, b-.004, zd+.19), (a+.25, b+.128, zd+.19), (a, b+.132, zd+.104)); continue
            g.box(BX, a, b, zd+.10, a+.297, b+.132, zd+.109, .0015, 'z'); g.quad(VOID, (a+.03, b+.092, zd+.1105), (a+.267, b+.092, zd+.1105), (a+.267, b+.112, zd+.1105), (a+.03, b+.112, zd+.1105)); g.quad(M(MATT, '#d2cec0', var=.08), (a+.03, b+.030, zd+.1105), (a+.17, b+.030, zd+.1105), (a+.17, b+.058, zd+.1105), (a+.03, b+.058, zd+.1105)); g.poly(GALV_D, [(a+.25+.008*cos(q), b+.045+.008*sin(q), zd+.1108) for q in np.arange(6)*pi/3], (0, 0, 1))
            if (i, j) in ((0, 2), (1, 0)): g.quad(M(MATT, '#cfcabb', var=.1), (a+.05, b+.094, zd+.1115), (a+.22, b+.094, zd+.1115), (a+.215, b+.075, zd+.165), (a+.06, b+.080, zd+.170), two=True)
    if g.hi: g.box(M(SATIN, '#9b9a92'), -1.02, h0+1.72, zd, -.62, h0+2.08, zd+.02, .003, 'z'); g.quad(M(MATT, '#b9b4a4'), (-1.0, h0+1.74, zd+.0222), (-.64, h0+1.74, zd+.0222), (-.64, h0+2.06, zd+.0222), (-1.0, h0+2.06, zd+.0222)); g.quad(M(MATT, '#d8d4c8'), (-.97, h0+1.80, zd+.0245), (-.80, h0+1.79, zd+.0245), (-.80, h0+2.03, zd+.0245), (-.97, h0+2.03, zd+.0245)); g.quad(M(MATT, '#cfd0c4'), (-.77, h0+1.88, zd+.0245), (-.66, h0+1.885, zd+.0245), (-.66, h0+2.04, zd+.0245), (-.77, h0+2.04, zd+.0245))
    lamp_disc(g, .1, H, zd+.48, .13); canopy(g, -1.60, 1.60, H+.14, .75, .12)
    with g.at(X, 1.42, -.30, ry=-pi/2): bell(g, 0, 0, 9)
    for s in (-1, 1): g.box(T.k(.72), min(s*X, s*(X-.010)), h0, zd+.0, max(s*X, s*(X-.010)), h0+.10, 0, 0, 'yz'+('x' if s < 0 else 'X')) if g.hi else None

def pillar(g, m, x, z, r, y0, y1, n=14): g.lathe(m, x, 0, z, [(r, y0), (r, y1)], n if g.hi else 7, crease=80)
@ent('door_pilotis', (-1.6, 0, 1.6, 2.86), tint='paint', tags=['entrance', 'block', 'lobby'], steps=0.)
def door_pilotis(g):
    X, H, y0, zd, zb = 1.6, 2.86, .03, -1.35, -3.0; m = M(SATIN, '#5b5e5d', t=2, var=.02, dust=.12); yT = 2.16
    shell(g, -X, y0, X, H, 0, zd, PAINT, PAINT, TERRAZZO, cell=.55, lip=True); g.box(TERRAZZO.k(.9), -X, 0, 0, X, y0, .30, .006, 'zxX')
    for s in (-1, 1): pillar(g, PAINT, s*1.36, -.27, .17, y0, H); g.hi and g.lathe(TERRAZZO.k(.85), s*1.36, 0, -.27, [(.176, y0), (.176, y0+.10), (.171, y0+.105)], 14, crease=40)
    g.ring(m, -X, y0, X, H-.24, .05, zd-.03, zd+.05, .003, wb=.05); g.box(PAINT, -X, H-.24, zd-.03, X, H, zd+.07, 0, 'zYxX'); g.box(m, -X+.05, yT, zd-.02, X-.05, yT+.05, zd+.045, .003, 'zxX'); xs = (-.62, .40)
    for x in xs: g.box(m, x-.025, y0+.05, zd-.02, x+.025, yT, zd+.045, .003, 'zyY')
    leaf(g, m, xs[0]+.029, y0+.012, xs[1]-.029, yT-.004, zd-.010, .058, .11); fixed(g, -X+.05, y0+.05, xs[0]-.025, yT, zd); fixed(g, xs[1]+.025, y0+.05, X-.05, yT, zd); fixed(g, -X+.05, yT+.05, X-.05, H-.29, zd); pull(g, xs[1]-.12, .86, 1.56, zd+.030)
    if g.hi: g.box(m.k(.85), xs[0]+.10, yT-.055, zd+.030, xs[0]+.40, yT-.006, zd+.085, .004, 'z'); [g.quad(M(SATIN, '#c8c7c0', var=0), (a, 1.42, zd+.0135), (b, 1.42, zd+.0135), (b, 1.445, zd+.0135), (a, 1.445, zd+.0135)) for a, b in ((-X+.06, xs[0]-.035), (xs[1]+.035, X-.06))]
    g.lamps = [(-.7, H-.35, -2.1, .7), (.8, H-.35, -2.1, .7)]; shell(g, -X, y0, X, H-.24, zd-.03, zb, R_('#cbc4b4', 0), R_WHITE, R_('#aaa294', 0), R_('#c9c0ac', 0), .6)
    lift(g, .62, y0, zb+.002); letterboxes(g, -X+.002, .95, -2.12, 4, 4, .24, .13, .12, ry=pi/2); stairs_x(g, -.25, y0, -2.35, zb, 5, .27, .17, R_('#9c9486', .03), R_WOODD, s=-1)
    [lamp_disc(g, x, H-.24, -2.1, .12, R_WHITE) for x in (-.7, .8)]; [lamp_disc(g, x, H, -.75, .11) for x in ((0,) if g.lo else (-.62, .62))]; mat_(g, -.60, .38, zd+.75, zd+.12, y0)
    indoor_plant(g, 1.18, y0, -1.75, 1.15); foliage(g, -1.18, .64, zd+.42, .25, .34, .24, [LEAF[2], LEAF[0], LEAF[4]], .115, .8, low=.36); g.lathe(M(9, '#b7b0a1'), -1.18, 0, zd+.42, [(.13, y0), (.19, .40), (.175, .40), (0, .36)] if g.hi else [(.13, y0), (.19, .40)], 12 if g.hi else 6, crease=40)
    with g.at(X, 1.30, -.95, ry=-pi/2): bell(g, 0, 0, 10)

WCL = M(30, '#6e5c4b', var=.05, dust=.15); WCD = M(30, '#4b3b2e', var=0, dust=0)
def battens(g, m, x0, x1, y0, y1, z, n, d=.028, gap=.014, back=WCD, vertical=True):
    """wood-look cladding: narrow boards on a dark ground"""
    pane(g, back if g.hi else m.k(.85), x0, y0, x1, y1, z)
    if g.lo: [pane(g, back, x0+(x1-x0)*i/n-gap*.6, y0, x0+(x1-x0)*i/n+gap*.6, y1, z+.005) for i in range(1, n)]
    if g.hi: p = (x1-x0)/n; [g.box(m, x0+i*p+gap/2, y0, z, x0+(i+1)*p-gap/2, y1, z+d, 0, 'zyY') for i in range(n)]
@ent('door_modern', (-1.5, 0, 1.5, 3.0), tint='none', tags=['entrance', 'modern', 'lobby'], steps=0.)
def door_modern(g):
    X, H, y0, zd, zb = 1.5, 3.0, .03, -.80, -3.0; m = M(SATIN, '#3a3c3e', var=.02, dust=.12); F = M(29, '#b3aea4', var=.0); g.ring(m, -X-.10, 0, X+.10, H+.10, .10, 0, .10, .004, wb=0); g.box(F, -X-.094, 0, 0, X+.094, y0, .45, .004, 'z')
    n = 8; xs = -X+.86; g.quad(F, (-X, y0, 0), (X, y0, 0), (X, y0, zd), (-X, y0, zd), 5, 2); side(g, M(29, '#c9c5bb', var=0), X, y0, H, 0, zd, -1, 2, 5)
    with g.at(-X, 0, 0, ry=pi/2): battens(g, WCL, -zd*0, -zd, y0, H, .0, 8) if False else None
    with g.at(-X, 0, zd, ry=pi/2): battens(g, WCL, zd, 0, y0, H, .0, 8)      # left side of the niche
    with g.at(0, 0, zd): battens(g, WCL, -X+.03, xs, y0, H, .0, 8)          # panel beside the door
    g.quad(M(30, '#6e5c4b', var=0, dust=0), (-X, H, zd), (X, H, zd), (X, H, 0), (-X, H, 0), 5, 2); g.box(LAMP_W, -X+.15, H-.012, zd+.38, X-.15, H, zd+.42, 0, 'Y')
    if g.hi: [g.quad(WCD, (-X, H-.0022, z), (X, H-.0022, z), (X, H-.0022, z+.008), (-X, H-.0022, z+.008), n=(0, -1, 0)) for z in (zd+.14, zd+.27, zd+.55, zd+.68)]
    xm = xs+1.06; yT = 2.42; g.ring(m, xs, y0, X, H, .035, zd-.03, zd+.05, .003, wb=.03); g.box(m, xm-.018, y0, zd-.02, xm+.018, H-.03, zd+.045, 0, 'zyY'); g.box(m, xs+.035, yT, zd-.02, xm-.018, yT+.036, zd+.045, 0, 'zxX'); leaf(g, m, xs+.039, y0+.010, xm-.022, yT-.004, zd-.012, .040, .055); fixed(g, xm+.018, y0+.03, X-.035, H-.035, zd); fixed(g, xs+.035, yT+.036, xm-.018, H-.035, zd); pull(g, xm-.10, .55, 1.95, zd+.028, M(SATIN, '#26282a'), .016, .065)
    if g.hi: g.box(M(SATIN, '#1f2123', var=0, dust=.05), xs-.52, 1.28, zd+.028, xs-.36, 1.60, zd+.046, .004, 'z'); g.quad(LAMP_W.see_('#5f7f8c'), (xs-.50, 1.45, zd+.0482), (xs-.38, 1.45, zd+.0482), (xs-.38, 1.575, zd+.0482), (xs-.50, 1.575, zd+.0482)); [g.poly(INX, [(xs-.44+dx*.034+.011*cos(q), 1.32+dy*.034+.011*sin(q), zd+.0482) for q in np.arange(6)*pi/3], (0, 0, 1)) for dx in (-1, 0, 1) for dy in (0, 1, 2)]; g.box(PLASTIC_K, xs+.55, yT-.055, zd+.028, xs+.86, yT-.006, zd+.085, .004, 'z')
    g.lamps = [(-.8, H-.4, -1.9, .85), (.8, H-.4, -1.9, .85)]; W = R_('#d6d1c5', 0); shell(g, -X, y0, X, H-.12, zd-.03, zb, W, R_WHITE, R_('#aaa69b', 0), R_('#8f8a80', 0), .6); joints(g, R_('#6f6b63', 0), (-.75, .30), (.95, 1.9), -X, X, y0, H-.12, zb+.002); pane(g, R_WHITE, xs, H-.12, X, H, zd-.031)
    lift(g, .78, y0, zb+.006, .92, 2.12, R_('#a4a6a3', 0)); g.box(LAMP_W, -X+.25, H-.135, -1.92, X-.25, H-.12, -1.84, 0, 'Y')
    if 1:
        letterboxes(g, -X+.002, .85, -2.35, 4, 7, .24, .11, .05, m=R_('#c9c6bc', .02), ry=pi/2); battens(g, R_('#8a694c', .10), -.62, .10, y0, H-.12, zb+.006, 7, .03, .02, R_WOODD); rbox(g, R_WOOD, -.62, .42, zb+.04, .12, .47, zb+.46, 'z'); [rbox(g, R_BLACK, x-.02, y0, zb+.10, x+.02, .42, zb+.40, 'zyY') for x in (-.54, .04)]; indoor_plant(g, 1.18, y0, -1.35, 1.35, 1.1, R_('#55565a'))
@ent('door_office', (-1.5, 0, 1.5, 2.86), tint='none', tags=['entrance', 'office', 'lobby'], steps=0.)
def door_office(g):
    X, H, y0, zd, zb = 1.5, 2.86, .02, -.16, -3.0; S = M(26, '#c3c2be', var=.0, dust=.1); A = M(SATIN, '#6b6e70', var=.02, dust=.1); g.ring(S, -X-.10, 0, X+.10, H+.22, .16, -.0, .34, .006, wb=0, wt=.28); G_ = M(13, '#8f8b84', var=0); g.box(G_, -X-.094, 0, 0, X+.094, y0, .95, .004, 'z', cell=.7)
    a, yT = X-.06, 2.30; side(g, S, -a, y0, H-.06, 0, zd-.09, 1, 1, 3); side(g, S, a, y0, H-.06, 0, zd-.09, -1, 1, 3); g.quad(S, (-a, H-.06, zd-.09), (a, H-.06, zd-.09), (a, H-.06, 0), (-a, H-.06, 0), 3, 1); g.quad(G_, (-a, y0, 0), (a, y0, 0), (a, y0, zd-.09), (-a, y0, zd-.09), 3, 1)
    g.box(A, -a, yT, zd-.07, a, yT+.14, zd+.07, .004, 'zxX'); fixed(g, -a+.03, yT+.14, a-.03, H-.09, zd); g.ring(A, -a, y0, a, H-.06, .03, zd-.03, zd+.03, 0, wb=0)
    for x0, x1, z in ((-a+.03, -.70, zd-.055), (.70, a-.03, zd-.055), (-.74, -.055, zd-.005), (.055, .74, zd-.005)): leaf(g, A, x0, y0+.008, x1, yT, z, .036, .075, d=.030, b=.002)
    if g.lo: pane(g, M(SATIN, '#c9c8c2', var=0), -a+.07, 1.395, a-.07, 1.430, zd+.020)
    if g.hi: g.box(PLASTIC_K, -.13, yT+.035, zd+.07, .13, yT+.105, zd+.12, .008, 'z'); [g.quad(M(SATIN, '#c9c8c2', var=0), (q, 1.40, z+.0175), (w, 1.40, z+.0175), (w, 1.425, z+.0175), (q, 1.425, z+.0175)) for q, w, z in ((-a+.07, -.74, zd-.055), (-.70, -.095, zd-.005), (.095, .70, zd-.005), (.74, a-.07, zd-.055))]; mat_(g, -.78, .78, .72, .06, y0)
    canopy(g, -1.75, 1.75, H+.30, 1.25, .15, .0, S, S); [g.poly(LAMP_W, [(x+.055*cos(q), H+.2975, .72+.055*sin(q)) for q in np.arange(10)*pi/5], (0, -1, 0)) for x in (-1.05, 0, 1.05)]
    g.lamps = [(-.8, H-.35, -1.2, .8), (.8, H-.35, -1.2, .8), (0, H-.4, -2.4, .8)]; shell(g, -a, y0, a, H-.06, zd-.09, zb, R_('#b9b2a5', 0), R_WHITE, R_('#8e8a84', 0), R_('#6d5a48', 0), .6); joints(g, R_('#3d332a', 0), np.arange(-1.26, 1.3, .18), (), 0, 0, y0, H-.06, zb+.003, .010)
    spots_(g, (-.9, 0, .9), H-.06, (-.8, -1.7, -2.5)); rbox(g, R_('#d4d0c6', 0), -.80, y0, -2.45, .55, 1.08, -1.95); rbox(g, R_WOODD, -.86, 1.08, -2.50, .61, 1.12, -1.88, 'z'); g.box(LAMP_W, -.79, .10, -1.952, .54, .13, -1.944, 0, 'z')
    rbox(g, R_BLACK, -.35, 1.12, -2.2, .02, 1.40, -2.17, 'zy'); indoor_plant(g, 1.05, y0, -2.35, 1.6, 1.25, R_('#4b4c4e'))
    if g.hi: [g.rod(R_STEEL, (x, y0, -1.35), (x, 1.0, -1.35), .025, 6, True) for x in (-1.15, .95)]
@ent('door_wood', (-.63, 0, .63, 2.88), False, tint='free', tags=['entrance', 'stone'], steps=.30)
def door_wood(g):
    h0 = .30; r = .62; y = h0+1.95; zd = -.23; k = 16 if g.hi else 6; steps(g, STONE, -1.02, 1.02, 2, .15, .30, .46, nose=False); w = .31; A = arc(0, y, r, 0, pi, k); O = arc(0, y, r+w, 0, pi, k)
    g.plate(STONE, Polygon([(r+w, h0)]+O+[(-r-w, h0), (-r, h0)]+A[::-1]+[(r, h0)]), 0, .070, .010, bh=.010)
    # reveal: the thickness of the wall
    P = [(r, h0)]+A+[(-r, h0)]; V, N, I = [], [], []
    for i, p in enumerate(P):
        d = unit((-(p[0]), -(p[1]-y))) if p[1] > y+1e-6 else np.array([-np.sign(p[0]), 0]); V += [(*p, 0), (*p, zd)]; N += [(d[0], d[1], 0)]*2; I += [(2*i-2, 2*i+1, 2*i-1), (2*i-2, 2*i, 2*i+1)] if i else []
    g.mesh(STONE.k(.96), V, N, I); g.quad(STONE, (-r, h0, 0), (r, h0, 0), (r, h0, zd), (-r, h0, zd))
    if g.hi:       # joints between the wedge stones and the blocks of the jambs, key stone
        J = STONE_D.k(.55)
        for i in range(0, 10): a = pi*i/9; u = np.array([cos(a), sin(a)]); t = np.array([-u[1], u[0]])*.0025; q = [np.array([0, y])+u*b for b in (r+.012, r+w-.012)]; g.quad(J, (*(q[0]-t), .0745), (*(q[1]-t), .0745), (*(q[1]+t), .0745), (*(q[0]+t), .0745), n=(0, 0, 1))
        for s in (-1, 1): [g.quad(J, (s*(r+w/2)-w/2+.012, q-.0025, .0745), (s*(r+w/2)+w/2-.012, q-.0025, .0745), (s*(r+w/2)+w/2-.012, q+.0025, .0745), (s*(r+w/2)-w/2+.012, q+.0025, .0745)) for q in (h0+.32, h0+.70, h0+1.00, h0+1.40, h0+1.70)]
        g.plate(STONE, Polygon([(-.085, y+r-.035), (.085, y+r-.035), (.125, y+r+w+.05), (-.125, y+r+w+.05)]), .0, .115, .012); g.stain(STONE, r+w*.5, h0+.02, h0+.5, w*.9, .0721, .82, .8)
    m = M(SATIN, '#867a62', t=1, var=.05, dust=.15); g.box(m, -r, y-.035, zd, r, y+.045, zd+.085, .008, 'zxX')
    for s in (-1, 1):
        a, b = (-r+.004, -.003) if s < 0 else (.003, r-.004); g.ring(m, a, h0+.012, b, y-.035, .088, zd, zd+.050, .004, wb=.15); g.quad(m.k(.62), (a+.08, h0+.15, zd+.020), (b-.08, h0+.15, zd+.020), (b-.08, y-.12, zd+.020), (a+.08, y-.12, zd+.020)); g.box(m, a+.088, h0+.72, zd+.01, b-.088, h0+.82, zd+.049, .004, 'zxX')
        for c, d in ((h0+.185, h0+.69), (h0+.85, y-.155)): g.box(m, a+.115, c, zd+.02, b-.115, d, zd+.044, .020, 'z')
    g.box(m, -.028, h0+.012, zd+.048, .028, y-.04, zd+.066, .005, 'zyY'); g.poly(GLASS_D, [(px, max(y+.04, py), zd+.012) for px, py in arc(0, y, r, .05, pi-.05, k)], (0, 0, 1))
    if g.hi:
        for a in (pi*.2, pi*.4, pi*.6, pi*.8): g.bar(IRON, (.15*cos(a), y+.045+.15*sin(a), zd+.05), (r*cos(a), y+r*sin(a), zd+.05), .013, .013, up=(0, 0, 1), caps=False)
        for q in (.16, .40): g.tube(IRON, [(q*cos(a), y+.045+q*sin(a), zd+.05) for a in np.linspace(0, pi, 9)], .008, 4)
        g.cyl(BRASS, .085, h0+1.06, zd+.050, .026, .035, 10, .006, 'z'); g.box(BRASS, .064, h0+.88, zd+.049, .106, h0+1.13, zd+.053, 0, 'z'); g.box(BRASS, -.36, h0+1.15, zd+.0, -.16, h0+1.20, zd+.054, .002, 'z'); g.box(IRON, -.355, h0+1.166, zd+.0535, -.165, h0+1.184, zd+.0560, 0, 'z')
@ent('door_service', (-.49, 0, .49, 2.11), False, tint='none', tags=['service'], steps=0.)
def door_service(g):
    X, H, zd = .49, 2.11, -.10; m = M(SATIN, '#7e837f', t=2, var=.03); shell(g, -X, .02, X, H, 0, zd, PAINT, PAINT, CONC, None, .8); g.ring(m.k(.92), -X, .02, X, H, .045, zd, zd+.050, .003, wb=0); g.box(m, -X+.043, .032, zd-.005, X-.043, H-.043, zd+.034, .004, 'z'); g.ring(PAINT, -X-.06, 0, X+.06, H+.06, .06, 0, .012, .004, wb=0)
    if g.hi:
        for y0 in (.24, 1.62):
            g.quad(VOID.k(1.6), (-.30, y0, zd+.0362), (.30, y0, zd+.0362), (.30, y0+.27, zd+.0362), (-.30, y0+.27, zd+.0362)); [g.quad(m, (-.30, y0+.027*i+.002, zd+.050), (.30, y0+.027*i+.002, zd+.050), (.30, y0+.027*i+.027, zd+.038), (-.30, y0+.027*i+.027, zd+.038)) for i in range(10)]; g.ring(m, -.32, y0-.02, .32, y0+.29, .02, zd+.034, zd+.052, 0)
        [g.box(GALV_D, X-.062, y, zd+.030, X-.030, y+.11, zd+.062, .003, 'z') for y in (.25, 1.05, 1.80)]; g.quad(M(MATT, '#66635b', var=.0, dust=0), (-.42, .034, zd+.0358), (.42, .034, zd+.0358), (.36, .085, zd+.0358), (-.39, .11, zd+.0358), col=[1, .9, 1.15, 1.1])
    g.box(DARK, -.395, .97, zd+.034, -.335, 1.17, zd+.040, .002, 'z'); g.tube(INX, fillet([(-.365, 1.08, zd+.04), (-.365, 1.08, zd+.085), (-.25, 1.08, zd+.085)], .02, 2), .010, 6, True); g.box(CONC, -X-.08, 0, 0, X+.08, .02, .40, .004, 'z')
@ent('garage_ramp', (-1.5, 0, 1.5, 2.42), False, tint='none', tags=['garage'], steps=0.)
def garage_ramp(g):
    X, H, zd = 1.5, 2.42, -.26; m = M(SATIN, '#c0bcb0', t=2, var=.015, dust=.12); shell(g, -X, .015, X, H, 0, zd, CONC_L, CONC_L, CONC, None, .8); g.ring(CONC_L, -X-.10, 0, X+.10, H+.22, .10, 0, .055, .008, wb=0, wt=.22); g.box(CONC, -X-.094, 0, 0, X+.094, .015, .55, 0, 'z')
    n = 5 if g.hi else 1; pane(g, VOID.k(4), -X+.05, .03, X-.05, H, zd+.002)
    for i in range(n):       # sectional door: five panels, each with two pressed ribs
        a, b = .03+(H-.03)*i/n, .03+(H-.03)*(i+1)/n-(.005 if g.hi else 0); g.box(m, -X+.05, a, zd, X-.05, b, zd+.045, .004, 'zxX')
        if g.hi: [(g.quad(m.k(.72), (-X+.05, a+(b-a)*q-.010, zd+.0472), (X-.05, a+(b-a)*q-.010, zd+.0472), (X-.05, a+(b-a)*q, zd+.0472), (-X+.05, a+(b-a)*q, zd+.0472)), g.quad(m.k(1.08), (-X+.05, a+(b-a)*q, zd+.0472), (X-.05, a+(b-a)*q, zd+.0472), (X-.05, a+(b-a)*q+.006, zd+.0472), (-X+.05, a+(b-a)*q+.006, zd+.0472))) for q in (.25, .5, .75)]
    for s in (-1, 1): g.box(GALV, min(s*X, s*(X-.055)), .015, zd-.01, max(s*X, s*(X-.055)), H, zd+.075, 0, 'zyY'+('x' if s < 0 else 'X'))
    g.box(RUBBER, -X+.05, .012, zd, X-.05, .032, zd+.040, 0, 'zxX')
    if g.hi:
        g.stain(m, .35, .06, .5, 1.3, zd+.0476, .90, .6, top=False) if False else None; g.box(DARK, -.10, .93, zd+.044, .10, .985, zd+.055, .004, 'z'); L = 1.06
        with g.at(1.30, H+.10, .055): g.box(M(SATIN, '#3c3d3f'), -.055, -.02, 0, .055, .20, .07, .006, 'z'); [g.lathe(M(SATIN, c, var=0), 0, y, .07, [(.034, 0), (.030, .012), (0, .018)], 9, 'z') for c, y in (('#8c3430', .145), ('#4e7a52', .045))]
        for s in (-1, 1): g.box(RUBBER, s*(X+.05)-.035, .20, .055, s*(X+.05)+.035, 1.05, .085, .008, 'z'); [g.quad(M(SATIN, '#c4a94e', var=.03), (s*(X+.05)-.036, .25+.17*i, .0872), (s*(X+.05)+.036, .29+.17*i, .0872), (s*(X+.05)+.036, .36+.17*i, .0872), (s*(X+.05)-.036, .32+.17*i, .0872)) for i in range(4)]
def bands(g, m, x0, x1, y0, y1, z, pitch=.080):
    """rolled steel shutter: soft waves, dirt in the grooves"""
    n = round((y1-y0)/pitch); p = (y1-y0)/n
    if g.lo: g.quad(m.k(.94), (x0, y0, z+.01), (x1, y0, z+.01), (x1, y1, z+.01), (x0, y1, z+.01)); [pane(g, m.k(.60), x0, y0+i*p-.008, x1, y0+i*p+.010, z+.0125) for i in range(1, n)]; return
    for i in range(n): y = y0+i*p; k = 1+g.j(m.var); d = g.j(.0012); g.mesh(m, [(x, y+p*q, z+zz+d) for q, zz in ((0, 0), (.22, .013), (.74, .013), (1, 0)) for x in (x0, x1)], [n_ for n_ in ((0, -.75, .66), (0, -.2, .98), (0, .2, .98), (0, .6, .8)) for _ in (0, 1)], [t for j in range(3) for t in ((2*j, 2*j+1, 2*j+3), (2*j, 2*j+3, 2*j+2))], k, [c for c in (.62, .97, 1., .80) for _ in (0, 1)])
@ent('shop_shutter', (-1.5, 0, 1.5, 2.62), False, tint='none', tags=['shop', 'closed'], sign=[-1.5, 2.72, 1.5, 3.08, .345])
def shop_shutter(g):
    X, H, zd = 1.5, 2.62, -.09; m = M(SATIN, '#aaaba6', var=.025, dust=.15); shell(g, -X, .02, X, H, 0, zd, PAINT, PAINT, STONE_D, None, .9); g.box(STONE_D, -1.6, 0, 0, 1.6, .02, .16, .004, 'zxX'); bands(g, m, -X+.04, X-.04, .115, H, zd); g.box(m.k(.92), -X+.04, .025, zd-.01, X-.04, .118, zd+.030, .005, 'zxX')
    for s in (-1, 1): g.box(GALV_D, min(s*X, s*(X-.055)), .02, zd-.02, max(s*X, s*(X-.055)), H, zd+.045, .003, 'zyY'+('x' if s < 0 else 'X')); g.hi and g.quad(VOID.k(3), (s*(X-.028)-.008, .03, zd+.0472), (s*(X-.028)+.008, .03, zd+.0472), (s*(X-.028)+.008, H, zd+.0472), (s*(X-.028)-.008, H, zd+.0472))
    B_ = M(SATIN, '#c0beb5', var=.015); g.box(B_, -1.58, H, 0, 1.58, 3.12, .335, .008, 'z')
    if g.hi: [g.quad(B_.k(.6), (x-.002, H+.012, .3372), (x+.002, H+.012, .3372), (x+.002, 3.108, .3372), (x-.002, 3.108, .3372)) for x in (-.53, .53)]; [g.box(DARK, x-.05, .045, zd+.03, x+.05, .095, zd+.042, .003, 'z') for x in (-.95, .95)]; [g.box(GALV_D, x-.012, .022, zd+.028, x+.012, .060, zd+.058, .002, 'z') for x in (-.72, .72)]; g.stain(B_, .9, H+.03, 3.1, .6, .3374, .86, .8)
def shop_box(g, m, X, H, h, z=.20, lamp=True):
    """long flat box over the shop for the sign (painted by the game), side posts, sill"""
    g.box(m, -1.6, H, 0, 1.6, H+h, z, .008, 'zxX'); [g.box(m, min(s*1.6, s*X), 0, 0, max(s*1.6, s*X), H, .075, .005, 'zY'+('x' if s < 0 else 'X')) for s in (-1, 1)]
    if g.hi: g.box(m.k(1.04), -1.6, H+h, 0, 1.6, H+h+.022, z+.030, .004, 'zxX')
@ent('shop_glass_a', (-1.5, 0, 1.5, 2.62), tint='free', tags=['shop'], sign=[-1.5, 2.66, 1.5, 3.10, .206])
def shop_glass_a(g):      # things for the house: vases, books, lamps
    X, H, y0, zd, zb = 1.5, 2.62, .02, -.10, -2.60; m = M(SATIN, '#4a4c4e', var=.02, dust=.12); xm, yT, yP = .46, 2.08, .40; shop_box(g, M(SATIN, '#d2cfc6', t=1, var=.02), X, H, .52); g.box(STONE_D, -1.6, 0, 0, 1.6, y0, .20, .004, 'zxX')
    g.ring(m, -X, y0, X, H, .045, zd-.03, zd+.035, .003, wb=.0); g.box(m, xm-.022, y0, zd-.02, xm+.022, H-.045, zd+.030, .003, 'zyY'); g.box(m, xm+.022, yT, zd-.02, X-.045, yT+.045, zd+.030, .003, 'zxX'); g.box(M(29, '#8e8a83', var=0), -X, y0, zd-.03, xm-.022, yP, zd+.024, .004, 'zxX'); g.box(m, -X+.045, yP, zd-.02, xm-.022, yP+.045, zd+.045, .003, 'zxX'); g.hi and g.box(m, -.52, yP+.045, zd-.015, -.48, H-.045, zd+.022, 0, 'zyY')
    for a, b in (((-X+.045, -.52), (-.48, xm-.022)) if g.hi else ((-X+.045, xm-.022),)): fixed(g, a, yP+.045, b, H-.045, zd)
    leaf(g, m, xm+.026, y0+.010, X-.049, yT-.004, zd-.012, .058, .13); fixed(g, xm+.022, yT+.045, X-.045, H-.045, zd); pull(g, xm+.12, .82, 1.42, zd+.028)
    g.quad(STONE_D, (-X, y0, 0), (X, y0, 0), (X, y0, zd-.03), (-X, y0, zd-.03)); side(g, PAINT, -X+.002, y0, H, .02, zd-.03, 1, 1, 1); side(g, PAINT, X-.002, y0, H, .02, zd-.03, -1, 1, 1); g.quad(PAINT, (-X, H-.002, zd-.03), (X, H-.002, zd-.03), (X, H-.002, .02), (-X, H-.002, .02))
    g.lamps = [(-.8, 2.4, -.7, .55), (.8, 2.4, -.9, .55), (0, 2.4, -2.0, .8)]; shell(g, -X, y0, X, H, zd-.03, zb, R_('#d3cdbf', 0), R_WHITE, R_('#93795f', 0), R_('#cfc5b1', 0), .6); W = R_WOOD; C = [R_(c, .06) for c in ('#c9bfa9', '#7d8b87', '#a56a4f', '#4d5a66', '#d5cfc2', '#8c8a5e')]
    rbox(g, R_('#c3b59d', 0), -X+.01, yP, -.72, xm-.05, yP+.05, zd-.04, 'zx'); track(g, -1.3, 1.2, H, -.50, 4)
    Y = (.42, .86, 1.30, 1.74, 2.12); shelf(g, -1.40, .30, Y, zb+.30, zb, W, ends=g.hi)
    rr = np.random.default_rng(21)      # the same arrangement near and far
    y = yP+.05
    for x, z, h, r, k, c in ((-1.24, -.36, .44, .11, 0, 0), (-1.02, -.52, .26, .09, 2, 2), (-.78, -.32, .16, .13, 3, 1), (.08, -.40, .54, .10, 2, 5), (.24, -.60, .24, .10, 1, 4)): vase(g, C[c], x, y, z, h, r, k)
    stack(g, -.36, y, -.42, .30, .22, 4, C[1:], .034); vase(g, C[2], -.36, y+.136, -.42, .13, .07, 1); pendant(g, -.62, 1.62, -.45, H, .17, R_('#c9b48e'))
    for i, yy in enumerate(Y[:-1]):
        x = -1.34
        while x < .16:
            q = rr.integers(4); u = rr.uniform(.05, .09)
            if q == 0: row(g, x, x+.34, yy, zb+.26, .27, C[1:4]); x += .40
            elif q == 1: vase(g, C[int(rr.integers(6))], x+u, yy, zb+.15, rr.uniform(.14, .34), u, int(rr.integers(4)), 6); x += 2.6*u
            elif q == 2: stack(g, x+.13, yy, zb+.16, .24, .22, int(rr.integers(2, 6)), C, .04); x += .32
            else: [rbox(g, C[int(rr.integers(6))], x+.09*j, yy, zb+.06, x+.09*j+.075, yy+.10, zb+.2, 'zy' if g.hi else 'zyxXY') for j in range(2)]; x += .26
    table(g, .92, y0, -1.75, .62, .62, .76, W, R_BLACK); vase(g, C[4], .84, y0+.76, -1.72, .32, .10, 0); stack(g, 1.06, y0+.76, -1.62, .2, .16, 3, C, .03); pendant(g, .92, 1.78, -1.75, H, .20, R_('#565c5a'))
def glazed(g, m, box=None, kick=None):
    """front of glass from the floor to the sign with a double door in the middle"""
    X, H, y0, zd = 1.5, 2.72, .02, -.10; yT = 2.16; box = box or M(SATIN, '#c9c6bd', t=1, var=.02); kick = kick or M(29, '#cfccc3', var=0); shop_box(g, box, X, H, .44); g.box(STONE_D, -1.6, 0, 0, 1.6, y0, .20, .004, 'zxX'); g.ring(m, -X, y0, X, H, .040, zd-.03, zd+.035, .003, wb=0); a = .56
    for s in (-1, 1): g.box(m, s*a-.020, y0, zd-.02, s*a+.020, H-.04, zd+.030, .003, 'zyY'); x0, x1 = sorted((s*(a+.020), s*(X-.040))); g.box(kick, x0, y0, zd-.03, x1, .14, zd+.030, .003, 'zxX'); fixed(g, x0, .14, x1, H-.04, zd); b0, b1 = sorted((s*.003, s*(a-.023))); leaf(g, m, b0, y0+.010, b1, yT-.004, zd-.012, .042, .085); pull(g, s*.075, .72, 1.52, zd+.028)
    g.box(m, -a+.02, yT, zd-.02, a-.02, yT+.040, zd+.030, .003, 'zxX'); fixed(g, -a+.02, yT+.04, a-.02, H-.04, zd); g.quad(STONE_D, (-X, y0, 0), (X, y0, 0), (X, y0, zd-.03), (-X, y0, zd-.03)); side(g, PAINT, -X+.002, y0, H, .02, zd-.03, 1, 1, 1); side(g, PAINT, X-.002, y0, H, .02, zd-.03, -1, 1, 1); g.quad(PAINT, (-X, H-.002, zd-.03), (X, H-.002, zd-.03), (X, H-.002, .02), (-X, H-.002, .02))
def pane_ceiling(g, x, H): g.quad(LAMP_W, (x-.30, H-.004, -.45), (x+.30, H-.004, -.45), (x+.30, H-.004, -2.05), (x-.30, H-.004, -2.05), n=(0, -1, 0))
@ent('shop_glass_b', (-1.5, 0, 1.5, 2.72), tint='free', tags=['shop'], sign=[-1.5, 2.76, 1.5, 3.12, .206])
def shop_glass_b(g):      # clothes
    X, H, y0, zd, zb = 1.5, 2.72, .02, -.10, -2.60; a = .56; glazed(g, M(SATIN, '#b2b2ad', var=.02, dust=.12))
    g.lamps = [(-.9, 2.5, -.6, .7), (.9, 2.5, -.6, .7), (0, 2.5, -2.0, .8)]; shell(g, -X, y0, X, H, zd-.03, zb, R_('#d8d3c8', 0), R_WHITE, R_('#a8a29a', 0), R_('#8b9a92', 0), .6); track(g, -1.3, 1.3, H, -.55, 6); C = [R_(c, .08) for c in ('#b8a58a', '#5b6774', '#9c5a48', '#d2cbbd', '#7c8a70', '#3f4247', '#c08e6a')]
    for s in (-1, 1): x0, x1 = sorted((s*(a+.04), s*(X-.01))); rbox(g, R_('#bdb6a9', 0), x0, y0, -.86, x1, .16, zd-.04, 'zy')
    dressform(g, -1.18, .16, -.46, C[6], True, .3); dressform(g, -.80, .16, -.62, C[1], False, -.2); dressform(g, 1.04, .16, -.48, C[4], True, -.25)
    with g.at(-X+.24, 0, -1.7, ry=pi/2): clothes_rail(g, -.60, .60, 1.55, 0, 13, C)
    with g.at(X-.24, 0, -1.7, ry=-pi/2): clothes_rail(g, -.60, .60, 1.55, 0, 13, C[1:])
    g.ring(R_BRASS, -.42, .25, .10, 2.05, .03, zb+.002, zb+.035, 0); pane(g, R_('#9fb0ae', 0), -.39, .28, .07, 2.02, zb+.012); table(g, .72, y0, zb+.36, .95, .45, .92, R_('#c8c2b6', 0), t=.90); rbox(g, R_BLACK, .60, .94, zb+.38, .86, 1.16, zb+.41, 'zy'); [stack(g, x, .94, zb+.36, .22, .24, 3, C, .03) for x in (1.05,)]
@ent('shop_glass_f', (-1.5, 0, 1.5, 2.72), tint='free', tags=['shop', 'food'], sign=[-1.5, 2.76, 1.5, 3.12, .206])
def shop_glass_f(g):      # food over a counter: black frames, glowing menus, high tables along the window; front of the counter in the colour of the shop
    X, H, y0, zd, zb = 1.5, 2.72, .02, -.10, -2.60; m = M(SATIN, '#26282a', var=.02, dust=.12); glazed(g, m, M(SATIN, '#c9c6bd', t=1, var=.02), M(SATIN, '#303234', var=.02, dust=.15))
    g.lamps = [(-.9, 2.3, -.8, .6), (.9, 2.3, -.8, .6), (-.6, 2.3, -1.7, .8), (.7, 2.3, -1.7, .8)]; shell(g, -X, y0, X, H, zd-.03, zb, R_('#a79f92', 0), R_('#4a4744', 0), R_('#8d877d', 0), R_('#5d5751', 0), .6); track(g, -1.3, 1.3, H, -.60, 5); W = R_('#9a7450', .08); C = [R_(c, .08) for c in ('#c8872f', '#b3382a', '#e2c27a', '#5f7d3c', '#6b4427', '#d9d2c2')]
    rbox(g, R_('#c9c6bd', 0, t=1), -X+.01, y0, -2.02, .74, .96, -1.56, 'zy'); rbox(g, R_('#b9bab7', 0), -X+.01, .96, -2.05, .78, 1.0, -1.52, 'zX'); rbox(g, R_('#6b665f', 0), -X+.01, .86, zb+.01, X-.01, .90, zb+.36, 'zxX'); rbox(g, R_('#8d8f8d', 0), -X+.01, y0, zb+.01, X-.01, .86, zb+.34, 'zxXyY')
    for i in range(4):      # menus: light boxes with a picture and lines of text
        x = -1.38+.70*i; pane(g, R_('#17181a', 0), x-.02, 1.80, x+.66, 2.44, zb+.05); pane(g, R_('#f6ecd6', 0), x, 1.82, x+.64, 2.42, zb+.056); c = C[i % 3]
        g.poly(c, [(x+.17+.12*cos(q), 2.23+.09*sin(q), zb+.060) for q in np.arange(10 if g.hi else 6)*2*pi/(10 if g.hi else 6)], (0, 0, 1)); pane(g, C[3], x+.05, 2.20, x+.29, 2.225, zb+.062); [pane(g, R_('#3a322b', 0), x+.36, 2.34-.062*k, x+.36+(.24, .17, .21, .13, .22)[(k+i) % 5], 2.355-.062*k, zb+.060) for k in range(6 if g.hi else 3)]; [pane(g, C[1] if k == 0 else R_('#3a322b', 0), x+.05, 2.05-.07*k, x+.05+(.44, .52, .36)[k], 2.08-.07*k, zb+.060) for k in range(3 if g.hi else 2)]
    rbox(g, R_('#cfd6d6', 0), -1.30, 1.0, -1.90, -.50, 1.30, -1.56, 'z'); [rbox(g, C[(i*2+i//3) % 6], -1.26+.125*i, 1.05, -1.558, -1.17+.125*i, 1.13+.03*(i % 3), -1.545, 'z') for i in range(6)]      # glass case with food
    rbox(g, R_BLACK, .10, 1.0, -1.76, .42, 1.30, -1.71, 'zy'); pane(g, R_('#9fc4d8', 0), .12, 1.02, .40, 1.28, -1.705); [g.cyl(R_('#e8e4da', 0), -.30+.10*i, 1.0, -1.70, .036, .15, 8 if g.hi else 5, 0) for i in range(3)]; bottles(g, -1.3, -.3, .90, zb+.18, 6, C); [rbox(g, R_STEEL, .2+.42*i, .90, zb+.06, .56+.42*i, 1.28, zb+.32, 'zy') for i in range(2)]
    [pendant(g, x, 1.94, -1.62, H, .13, R_BLACK) for x in (-1.0, -.3, .4)]
    for s in (-1, 1):       # board along the window with stools
        x0, x1 = sorted((s*.62, s*(X-.02))); rbox(g, W, x0, 1.00, -.52, x1, 1.045, -.20, 'z'); rbox(g, R_BLACK, s*1.06-.02, y0, -.38, s*1.06+.02, 1.0, -.34, 'zyY')
        for x in (s*.84, s*1.26):
            g.cyl(R_BLACK if s < 0 else W, x, .72, -.80, .15, .04, 9 if g.hi else 5, 0)
            if g.hi: g.rod(R_STEEL, (x, y0, -.80), (x, .72, -.80), .022, 6); g.cyl(R_STEEL, x, y0, -.80, .16, .02, 9, 0)
            else: g.quad(R_STEEL, (x-.022, y0, -.80), (x+.022, y0, -.80), (x+.022, .72, -.80), (x-.022, .72, -.80))
    [rbox(g, C[k], s*.95-.05, 1.045, -.38, s*.95+.05, 1.12, -.30, 'zy') for s, k in ((-1, 1), (1, 3))]
@ent('shop_glass_c', (-1.5, 0, 1.5, 2.72), tint='free', tags=['shop', 'cafe'], sign=[-1.5, 2.76, 1.5, 3.12, .206])
def shop_glass_c(g):      # coffee, bread and cakes: warm walls, loaves on wooden shelves, a glass case full of pastries, chalk boards, espresso machine, a small table at the window
    X, H, y0, zd, zb = 1.5, 2.72, .02, -.10, -2.60; m = M(SATIN, '#26282a', var=.02, dust=.12); glazed(g, m, M(SATIN, '#c9c6bd', t=1, var=.02), M(SATIN, '#303234', var=.02, dust=.15)); k = lambda a, b: a if g.hi else b
    g.lamps = [(-.8, 2.2, -1.5, .8), (.2, 2.2, -1.5, .8), (.9, 2.3, -.7, .5), (-.9, 2.3, -.7, .5)]; shell(g, -X, y0, X, H, zd-.03, zb, R_('#cdbb9d', 0), R_('#e9e2d4', 0), R_('#8a6a49', .05), R_('#dccdb2', 0), .6); W = R_('#8f6640', .08); C = [R_(c, .10) for c in ('#c98a3c', '#a9642a', '#dcae68', '#8a4c22', '#e2c48a')]; D = [R_(c, .05) for c in ('#f3ece0', '#3a2216', '#c8322b', '#e7a7b5', '#d9a13c')]
    for j, y in enumerate((1.12, 1.44, 1.76)):      # bread
        rbox(g, W, -X+.06, y, zb+.01, .62, y+.03, zb+.30, 'zxX'); x = -X+.16; i = j
        while x < .56:
            w = (.20, .15, .26, .17)[i % 4]; r = (.060, .070, .050)[(i+j) % 3]; m_ = C[(i*2+j) % 5]; g.cyl(m_, x-w/2+.02, y+.03+r*.86, zb+.16, r, w-.03, 8, 0, axis='x', bottom=True) if g.hi else rbox(g, m_, x-w/2+.02, y+.03, zb+.10, x+w/2-.01, y+.03+r*1.7, zb+.21, 'zyxX'); x += w+.02; i += 1
    for i, x in enumerate((-1.34, -.36)):           # chalk boards
        pane(g, W, x-.03, 2.03, x+.87, 2.57, zb+.02); pane(g, R_('#1b1e1c', 0), x, 2.06, x+.84, 2.54, zb+.026); [pane(g, R_('#e9e4d6', 0), x+.07+.40*(q % 2), 2.44-.075*(q//2), x+.07+.40*(q % 2)+(.27, .20, .31, .24)[(q+i) % 4], 2.456-.075*(q//2), zb+.030) for q in range(k(10, 5))]; pane(g, C[2], x+.30, 2.485, x+.56, 2.51, zb+.030)
    rbox(g, R_('#c9c6bd', 0, t=1), -X+.01, y0, -2.02, .92, .52, -1.46, 'zy'); rbox(g, W, -X+.01, 1.12, -2.04, .92, 1.15, -1.44, 'zXY'); rbox(g, W, .92, y0, -2.04, .96, 1.15, -1.44, 'zX')      # counter with a glass case
    for j, (y, z) in enumerate(((.55, -1.52), (.82, -1.60))):
        rbox(g, R_('#eceae4', 0), -X+.02, y-.02, -1.98, .91, y, z+.04, 'z'); x = -X+.09; i = j*3
        while x < .84:
            q = (i//2+j) % 5; w = (.12, .09, .15, .10, .12)[q]
            if g.lo: rbox(g, (C if q in (0, 3) else D)[i % 5], x-w*.40, y, z-.14, x+w*.40, y+.06, z-.02, 'zyxX'); x += w+.015; i += 1; continue
            if q in (0, 3): [g.cyl(C[(i+n) % 5], x-w*.36, y+.034, z-.07-.13*n, .034, w*.74, 6, 0, axis='x', bottom=True) for n in range(2)]
            elif q == 1: [g.cyl(D[(i+n) % 5], x, y, z-.07-.13*n, .040, .055, 8, 0) for n in range(2)]
            else: [rbox(g, D[(i+n+1) % 5], x-w*.40, y, z-.12-.14*n, x+w*.40, y+.06, z-.02-.14*n, 'zyxX') for n in range(2)]
            x += w+.015; i += 1
    rbox(g, R_STEEL, -1.28, 1.15, -1.98, -.62, 1.50, -1.62, 'zyxX'); rbox(g, R_BLACK, -1.22, 1.20, -1.62, -.68, 1.34, -1.56, 'zy'); [g.cyl(D[0], -1.18+.10*i, 1.50, -1.76, .036, .07, k(8, 5), 0) for i in range(k(6, 0))]; rbox(g, R_BLACK, .42, 1.15, -1.74, .72, 1.42, -1.69, 'zy'); [g.cyl(R_('#e8e4da', 0), -.36+.11*i, 1.15, -1.62, .036, .13, k(8, 5), 0) for i in range(3)]; g.lathe(R_('#e8e4da', 0), .10, 1.15, -1.72, [(.12, 0), (.03, .02), (.03, .10), (.16, .115), (.16, .125), (0, .126)], k(12, 7)); g.cyl(D[1], .10, 1.276, -1.72, .125, .075, k(12, 7), 0); g.cyl(D[3], .10, 1.35, -1.72, .10, .03, k(10, 6), 0)
    [pendant(g, x, 1.98, -1.66, H, .12, R_BLACK) for x in (-1.0, -.25, .5)]
    for s, cup in ((-1, D[0]), (1, D[2])):          # small tables at the window
        x = s*1.04; g.cyl(W, x, .72, -.62, .27, .035, k(14, 12), 0, bottom=g.hi); g.rod(R_BLACK, (x, y0, -.62), (x, .72, -.62), .022, k(6, 4)); g.cyl(R_BLACK, x, y0, -.62, 0.19, .02, k(12, 9), 0); g.hi and g.cyl(cup, x-.07, .755, -.58, .034, .06, 8, 0); g.hi and g.cyl(C[0], x+.09, .755, -.66, .05, .03, 8, 0)
        for z in (-1.02,):
            g.cyl(W, x, .44, z, .17, .03, k(10, 9), 0); rbox(g, W, x-.16, .62, z-.17, x+.16, .82, z-.145, 'zZyY' if g.lo else 'yY'); [g.rod(R_BLACK, (x+a*.13, y0, z+b*.13), (x+a*.13, .82 if b < 0 else .44, z+b*.13), .011, 5) for a in (-1, 1) for b in (-1, 1) if g.hi]
@ent('shop_glass_m', (-1.5, 0, 1.5, 2.72), tint='free', tags=['shop', 'market'], sign=[-1.5, 2.76, 1.5, 3.12, .206])
def shop_glass_m(g):      # bright shop with goods on white shelves: supermarket, pharmacy, phones
    X, H, y0, zd, zb = 1.5, 2.72, .02, -.10, -2.60; m = M(SATIN, '#d3d4d2', var=.02, dust=.12); glazed(g, m, M(SATIN, '#c9c6bd', t=1, var=.02), M(SATIN, '#c9cac8', var=.02, dust=.15))
    g.lamps = [(-.8, 2.5, -.7, .9), (.8, 2.5, -.7, .9), (-.8, 2.5, -1.9, .9), (.8, 2.5, -1.9, .9)]; w = R_('#eceae4', 0); shell(g, -X, y0, X, H, zd-.03, zb, w, R_('#f2f1ec', 0), R_('#cfccc4', 0), w, .6); [pane_ceiling(g, x, H) for x in (-.75, .75)]; C = [R_(c, .06) for c in ('#c8322b', '#e9b52c', '#2f6fb0', '#e8e4da', '#3f8f4f', '#e07c2b', '#8c4a8f', '#5fb7c4')]; Y = (.20, .56, .92, 1.28, 1.64)
    for s in (-1, 1):       # shelves along both walls, boxes and bottles in rows
        with g.at(s*(X-.02), 0, -1.45, ry=-s*pi/2):
            shelf(g, -1.0, .95, Y, .34, .02, w)
            for j, y in enumerate(Y):
                x = -.98; k = j
                while x < .90:
                    q = float(g.r.uniform(.10, .20)) if g.hi else .31; h = float(g.r.uniform(.14, .28)); rbox(g, C[(k*3+j*2+(s > 0)) % 8], x, y, .05, min(x+q-.012, .94), y+h, .32, 'zyx' if g.hi else 'zyxX'); x += q; k += 1
            rbox(g, C[0] if s < 0 else C[2], -1.0, 1.94, .02, .95, 2.14, .30, 'z')
    rbox(g, R_('#3b3e40', 0), -1.02, y0, zb+.01, 1.02, 2.10, zb+.42, 'zy'); pane(g, R_('#eaf3f6', 0), -.98, .30, .98, 2.02, zb+.425); [rbox(g, R_('#3b3e40', 0), x-.02, .26, zb+.42, x+.02, 2.06, zb+.45, 'zyY') for x in (-.34, .34)]; [bottles(g, -.95, .95, y, zb+.46, 15 if g.hi else 9, C, .26, .042) for y in (.34, .74, 1.14, 1.54)]      # refrigerator
    rbox(g, w, .60, y0, -1.02, 1.20, .92, -.52, 'zy'); rbox(g, C[2], .60, .92, -1.04, 1.22, .955, -.50, 'z'); rbox(g, R_BLACK, .74, .955, -.84, 1.00, 1.20, -.79, 'zy'); [rbox(g, C[i], -1.04+.17*i, y0, -.66, -.90+.17*i, .26+.10*(i % 2), -.48, 'zy') for i in range(4)]
@ent('shop_glass_e', (-1.5, 0, 1.5, 2.72), tint='free', tags=['shop', 'electro'], sign=[-1.5, 2.76, 1.5, 3.12, .206])
def shop_glass_e(g):      # phones, glasses, watches, creams: bright room, small things in rows on low tables, lit pictures on the wall
    X, H, y0, zd, zb = 1.5, 2.72, .02, -.10, -2.60; m = M(SATIN, '#d3d4d2', var=.02, dust=.12); glazed(g, m, M(SATIN, '#c9c6bd', t=1, var=.02), M(SATIN, '#c9cac8', var=.02, dust=.15)); k = lambda a, b: a if g.hi else b
    g.lamps = [(-.8, 2.5, -.7, .9), (.8, 2.5, -.7, .9), (-.8, 2.5, -1.9, .9), (.8, 2.5, -1.9, .9)]; w = R_('#eeece7', 0); shell(g, -X, y0, X, H, zd-.03, zb, w, R_('#f3f2ee', 0), R_('#b9a78c', 0), R_('#dedcd6', 0), .6); [pane_ceiling(g, x, H) for x in (-.75, .75)]; W = R_('#c8a878', .05); C = [R_(c, .05) for c in ('#2f6fd0', '#e0453a', '#19b3a6', '#f0b43c', '#7a4fc0', '#e8e4da', '#f07fa6')]
    for i, x in enumerate((-1.36, -.42, .52)):      # lit pictures
        rbox(g, R_('#26282a', 0), x-.02, 1.30, zb+.01, x+.86, 2.42, zb+.06, 'z'); pane(g, C[(0, 5, 2)[i]], x, 1.32, x+.84, 2.40, zb+.064); pane(g, R_('#f6f4ee', 0), x+.10, 1.42, x+.56, 1.47, zb+.068); pane(g, R_('#f6f4ee', 0), x+.10, 1.52, x+.40, 1.55, zb+.068)
        if i == 1: g.poly(C[1], [(x+.42+.24*cos(q), 1.98+.24*sin(q), zb+.068) for q in np.arange(k(16, 9))*2*pi/k(16, 9)], (0, 0, 1)); g.poly(C[5], [(x+.42+.13*cos(q), 1.98+.13*sin(q), zb+.071) for q in np.arange(k(14, 7))*2*pi/k(14, 7)], (0, 0, 1))
        else: rbox(g, R_('#17181a', 0), x+.28, 1.68, zb+.064, x+.58, 2.28, zb+.09, 'z'); pane(g, C[(4, 0, 3)[i]], x+.30, 1.70, x+.56, 2.26, zb+.093)
    for s in (-1, 1):                               # shelves on both sides, small boxes in rows
        with g.at(s*(X-.02), 0, -1.50, ry=-s*pi/2):
            for j, y in enumerate((.95, 1.25, 1.55, 1.85)):
                rbox(g, W, -.95, y-.02, .02, .90, y, .26, 'z'); x = -.92; i = j
                while x < .84: q = (.10, .07, .13)[(i+j) % 3]; rbox(g, C[(i//4+j*2+(s > 0)) % 7], x, y, .06, x+q-.012, y+(.16, .11, .13)[(i//4) % 3], .20, 'zyx' if g.hi else 'zyxX'); x += q*k(1, 2.4); i += 1
            rbox(g, w, -.95, y0, .02, .90, .70, .34, 'z')
    for tx, tz in ((-1.04, -.62), (1.04, -.62), (-.02, -1.72)):      # tables
        a = .36 if tz > -1 else .62; rbox(g, W, tx-a, .84, tz-.26, tx+a, .89, tz+.26, ''); rbox(g, w, tx-a+.05, y0, tz-.20, tx+a-.05, .84, tz+.20, 'yY')
        for r in range(2):
            n = (4 if a < .5 else 7)-g.lo
            for i in range(n):
                x = tx-a+.09+i*(2*a-.18)/(n-1); z = tz-.12+.24*r; g.hi and rbox(g, R_('#dcdad4', 0), x-.02, .89, z-.02, x+.02, .93, z+.01, 'zyY')
                g.quad(R_('#17181a', 0), (x-.036, .925, z+.04), (x+.036, .925, z+.04), (x+.036, 1.045, z-.03), (x-.036, 1.045, z-.03)); g.hi and g.quad(C[(i+r*2) % 5], (x-.030, .937, z+.036), (x+.030, .937, z+.036), (x+.030, 1.037, z-.022), (x-.030, 1.037, z-.022))
    rbox(g, R_('#c9c6bd', 0, t=1), .40, y0, -2.36, 1.30, 1.02, -2.02, 'zy'); rbox(g, w, .36, 1.02, -2.40, 1.34, 1.06, -1.98, 'z'); rbox(g, R_BLACK, .62, 1.10, -2.22, .98, 1.34, -2.18, 'z'); rbox(g, R_BLACK, .78, 1.06, -2.24, .82, 1.12, -2.18, 'zyY')
@ent('shop_wood', (-1.5, 0, 1.5, 2.60), tint='free', tags=['shop', 'cafe'], sign=[-1.45, 2.66, 1.45, 3.02, .146])
def shop_wood(g):         # small cafe with a counter, painted timber front
    X, H, y0, zd, zb = 1.5, 2.60, .02, -.08, -2.40; m = M(SATIN, '#867a62', t=1, var=.05, dust=.15); g.box(m, -1.6, H, 0, 1.6, H+.46, .14, .010, 'zxX'); g.ext(m, [(H+.46, 0), (H+.55, 0), (H+.55, .215), (H+.52, .215), (H+.46, .15)], -1.6, 1.6, caps=(0, 0)); g.box(STONE_D, -1.6, 0, 0, 1.6, y0, .20, .004, 'zxX')
    for s in (-1, 1): g.box(m, min(s*X, s*1.6), 0, 0, max(s*X, s*1.6), H, .12, .007, 'zY'+('x' if s < 0 else 'X')); g.hi and g.box(m, min(s*(X-.01), s*1.6), 0, 0, max(s*(X-.01), s*1.6), .24, .140, .007, 'z'+('x' if s < 0 else 'X'))
    a0, a1 = -.52, .48; side(g, m, -X+.002, y0, H, .02, zd-.04, 1, 1, 1); side(g, m, X-.002, y0, H, .02, zd-.04, -1, 1, 1); g.quad(m, (-X, H-.002, zd-.04), (X, H-.002, zd-.04), (X, H-.002, .02), (-X, H-.002, .02)); g.quad(STONE_D, (-X, y0, 0), (X, y0, 0), (X, y0, zd-.04), (-X, y0, zd-.04)); yT = 2.10
    g.box(m, -X, yT, zd-.04, X, yT+.055, zd+.045, .005, 'zxX'); g.box(m, -X, H-.06, zd-.04, X, H, zd+.04, 0, 'zxXY'); [g.box(m, x-.030, y0, zd-.04, x+.030, H-.06, zd+.04, .004, 'zyY') for x in (a0, a1)]
    for a, b in ((-X, a0-.03), (a1+.03, X)):
        g.box(m, a, y0, zd-.04, b, .60, zd+.03, 0, 'zxXyY'); g.box(m, a-.0, .60, zd-.04, b, .65, zd+.075, .005, 'zxX'); g.hi and g.box(m, a+.10, .12, zd+.03, b-.10, .50, zd+.052, .012, 'z'); g.hi and g.box(m, (a+b)/2-.015, .65, zd-.02, (a+b)/2+.015, yT, zd+.03, 0, 'zyY'); fixed(g, a, .65, b, yT, zd-.01); fixed(g, a, yT+.055, b, H-.06, zd-.01)
    leaf(g, m, a0+.034, y0+.010, a1-.034, yT-.004, zd-.022, .088, .52, d=.045, b=.004); g.hi and g.box(m, a0+.15, .16, zd+.012, a1-.15, .44, zd+.036, .012, 'z'); fixed(g, a0+.03, yT+.055, a1-.03, H-.06, zd-.01); pull(g, a1-.115, .86, 1.26, zd+.023, M(SATIN, '#a08a5c', var=.03, dust=.05))
    if g.lo: [card(g, M(SATIN, '#4f514e', var=0), x, H+.36, .34, [(.085, 0), (.05, .08), (.01, .24)]) for x in (-1., 0, 1.)]
    if g.hi: [(g.lathe(M(SATIN, '#4f514e', var=0), x, H+.36, .34, [(.085, 0), (.078, .03), (.035, .10), (0, .12)], 9, crease=60), g.poly(LAMP_W, [(x+.074*cos(q), H+.362, .34+.074*sin(q)) for q in np.arange(9)*2*pi/9], (0, -1, 0)), g.tube(M(SATIN, '#4f514e', var=0), fillet([(x, H+.30, .13), (x, H+.62, .20), (x, H+.62, .34), (x, H+.46, .34)], .08, 2), .009, 5)) for x in (-1., 0, 1.)]
    g.lamps = [(-.9, 1.9, -.9, .45), (0, 1.9, -1.0, .45), (.8, 1.9, -1.2, .45), (0, 2.4, -2.0, .5)]; g.amb = .34; shell(g, -X, y0, X, H-.05, zd-.04, zb, R_('#c4b393', 0), R_('#8c8272', 0), R_('#8c8478', 0), R_('#4d5a52', 0), .6); W = R_WOOD; C = [R_(c, .1) for c in ('#5b3f2b', '#3f5145', '#b9b09c', '#8e5a3a', '#39424a')]
    rbox(g, R_('#6e5540', .02), -.30, y0, -1.95, X, 1.02, -1.45, 'zyX'); rbox(g, W, -.36, 1.02, -2.0, X, 1.06, -1.40, 'zX'); shelf(g, -.55, X-.05, (1.42, 1.80, 2.18), zb+.24, zb, W, ends=False)
    bottles(g, -.5, .75, 1.42, zb+.13, 6, C); bottles(g, .3, 1.4, 1.80, zb+.13, 5, C); [vase(g, C[2], -.42+.16*i, 1.80, zb+.12, .09, .045, 3, 5) for i in range(3)]; row(g, .85, 1.35, 1.42, zb+.2, .24, C); [rbox(g, C[(i+2) % 5], -.3+.3*i, 2.18, zb+.05, -.3+.3*i+.22, 2.30, zb+.2, 'zy') for i in range(4)]
    # espresso machine, grinder, cake dome, cups
    rbox(g, R_('#b7b8b4', 0), .55, 1.10, -1.90, 1.15, 1.46, -1.52, 'z'); rbox(g, R_BLACK, .60, 1.06, -1.88, 1.10, 1.10, -1.50, 'zy'); [g.rod(R_BLACK, (.70+.3*i, 1.22, -1.52), (.70+.3*i, 1.20, -1.40), .016, 5, True) for i in range(2)]; [rbox(g, C[2], .60, 1.46, -1.80, 1.08, 1.52, -1.62, 'zy')]; rbox(g, R_BLACK, .30, 1.06, -1.82, .44, 1.40, -1.64, 'zy'); g.lathe(R_('#a9b4b2'), .37, 1.40, -1.73, [(.04, 0), (.075, .16), (0, .17)], 7); g.lathe(R_('#b3bfbb'), -.06, 1.06, -1.68, [(.15, 0), (.15, .10), (.10, .17), (0, .20)], 9, crease=70)
    [pendant(g, x, 1.86, -1.22, H, .13, R_('#23272a')) for x in (-.15, .45, 1.05)]; [(g.cyl(W, x, .74, -1.12, .16, .035, 9 if g.hi else 5, 0, bottom=False), [g.quad(R_BLACK, (x+e-.012, y0, -1.12), (x+e+.012, y0, -1.12), (x+e*.6+.012, .74, -1.12), (x+e*.6-.012, .74, -1.12)) for e in (-.15, .15)] if g.lo else [g.rod(R_BLACK, (x+.11*cos(q), .74, -1.12+.11*sin(q)), (x+.17*cos(q), y0, -1.12+.17*sin(q)), .010, 4) for q in (.8, 2.4, 3.9, 5.5)]) for x in (.15, .72)]
    rbox(g, R_('#35383a', 0), -1.42, 1.15, zb+.004, -.72, 2.05, zb+.03, 'z'); [g.quad(R_('#b9b6aa', 0), (-1.34, 1.92-.09*i, zb+.032), (-1.34+.5*(.6+.4*sin(i*2.3)), 1.92-.09*i, zb+.032), (-1.34+.5*(.6+.4*sin(i*2.3)), 1.935-.09*i, zb+.032), (-1.34, 1.935-.09*i, zb+.032)) for i in range(7)]; table(g, -1.05, y0, -.85, .55, .55, .74, W, R_BLACK); vase(g, C[2], -1.10, y0+.74, -.80, .09, .04, 3, 6); indoor_plant(g, -1.2, y0, -2.05, 1.25)
HLV_ = [cl('#566140', occ=.6), cl('#434f33', occ=.6), cl('#6b7450', occ=.6)]
@mod('shop_terrace_deck', kind='ground', tint='none', tags=['shop', 'terrace'], origin='ground', bay=3.2, ghost=[(3.2, 0, 0), (-3.2, 0, 0)])
def shop_terrace_deck(g):      # raised deck of planks with a slim railing and two planters towards the street
    D = 2.0; T = .128; m = M(SATIN, '#3d4041', var=.02, dust=.25); w = M(12, '#8f8272', var=.13, dust=.10)
    if g.lo:
        g.quad(w, (-1.6, T, D), (1.6, T, D), (1.6, T, .02), (-1.6, T, .02)); g.quad(w.k(.75), (-1.6, 0, D), (1.6, 0, D), (1.6, T, D), (-1.6, T, D)); g.quad(m, (-1.6, 1.0, D-.02), (1.6, 1.0, D-.02), (1.6, 1.04, D-.02), (-1.6, 1.04, D-.02), two=True); [g.quad(m, (-1.6+.4*i+.19, .13, D-.02), (-1.6+.4*i+.21, .13, D-.02), (-1.6+.4*i+.21, 1.0, D-.02), (-1.6+.4*i+.19, 1.0, D-.02), two=True) for i in range(8)]
        for x in (-.8, .8): g.box(m.k(1.4), x-.55, T, D-.40, x+.55, T+.42, D-.12, 0, 'yY'); foliage(g, x, T+.52, D-.26, .55, .22, .17, HLV_, .10, .75, up=.4, droop=.2, bottom=-.4, low=T+.39)
        return
    n = 14; g.quad(VOID, (-1.6, .085, D), (1.6, .085, D), (1.6, .085, .02), (-1.6, .085, .02))
    for i in range(n):
        a, b = .02+(D-.02)*i/n+.004, .02+(D-.02)*(i+1)/n-.004; cut = (-1.6, (-.62, .35, .9, -.1)[i % 4], 1.6)
        for p, q in zip(cut, cut[1:]): g.box(w, p+(.0015 if p > -1.6 else 0), .10, a, q-(.0015 if q < 1.6 else 0), T+g.j(.0012), b, 0, 'xXy')
    g.box(w.k(.82), -1.6, .012, D+.003, 1.6, T-.006, D+.027, .003, 'xXz'); [g.lathe(GALV_D, x, .07, D+.027, [(.006, 0), (0, .002)], 6, 'z') for x in (-1.3, -.45, .45, 1.3)]
    for x in (-.8, .8):
        g.box(m, x-.020, T, D-.045, x+.020, 1.0, D-.005, .003, 'yY'); g.box(m, x-.055, T, D-.080, x+.055, T+.008, D-.0, .002, 'y')
        # planter between the posts
        xa, xb, zb, h = x-.57, x+.57, D-.10, .42; c = M(SATIN, '#5a5d5a', var=.02, dust=.3); g.box(c, xa, T+.012, zb-.30, xb, T+h, zb, .004, 'yY'); g.quad(SOIL, (xa+.01, T+h-.04, zb-.01), (xb-.01, T+h-.04, zb-.01), (xb-.01, T+h-.04, zb-.29), (xa+.01, T+h-.04, zb-.29))
        for i in range(3): foliage(g, x-.37+.37*i, T+h+.10+g.j(.02), zb-.15, .24, .21+g.j(.03), .17, [HLV_[i % 3], HLV_[1], HLV_[0]], .088, .50, up=.4, droop=.2, bottom=-.5, low=T+h-.03)
    g.box(m, -1.6, 1.0, D-.050, 1.6, 1.035, D+.0, .005, 'xX'); g.box(m, -1.6, .235, D-.034, 1.6, .255, D-.016, 0, 'xX')
    for i in range(24): x = -1.6+3.2*(i+.5)/24; g.box(m, x-.005, .255, D-.030, x+.005, 1.0, D-.020, 0, 'yY')
