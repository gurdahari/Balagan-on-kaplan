"""kit_clutter.py - what people hang on walls. Origin on the wall plane, x = middle, y = bottom of the part (coolers, boxes) or floor level (vertical runs, exactly 3.2 m, repeat in y)."""
from kit import *
from kit_mats import *
from kit_room import letterboxes, pane
CASE = M(SATIN, '#d6d2c6', var=.0, dust=.30); CASE_Y = M(SATIN, '#cfc6ae', var=.0, dust=.30); CASE_G = M(SATIN, '#c5c6c1', var=.0, dust=.28); FOAM = M(MATT, '#cfcbc0', var=.03); FOAM_K = M(MATT, '#3b3c3e', var=.05); FIN = M(SATIN, '#5d6162', var=0, dust=.05)
def fan(g, x, y, z, r, m=CASE, n=14, deep=.055, style=0, hub=PLASTIC_K, wall=True):
    """what one sees in the round opening of a cooler: dark drum, blades, guard. z = front face"""
    if g.lo: g.poly(M(SATIN, '#34373a', var=0, dust=0), [(*p, z+.005) for p in disc(x, y, r*1.02, 10)], (0, 0, 1)); g.poly(m.k(.60), [(*p, z+.010) for p in disc(x, y, r*.20, 4)], (0, 0, 1)); g.mesh(m.k(.55), [(*p, z+.0075) for p in disc(x, y, r*.60, 8)+disc(x, y, r*.67, 8)], (0, 0, 1), [t for i in range(8) for t in ((i, 8+i, 8+(i+1) % 8), (i, 8+(i+1) % 8, (i+1) % 8))]); return
    g.poly(VOID, [(*p, z-deep) for p in disc(x, y, r, n)], (0, 0, 1))
    if wall: P = disc(x, y, r, n); [g.quad(FIN.k(.8), (*P[(i+1) % n], z), (*P[i], z), (*P[i], z-deep), (*P[(i+1) % n], z-deep), n=(x-P[i][0]-.0, y-P[i][1], .0), tone=1) for i in range(n)]
    bl = M(SATIN, '#5b6166', var=0, dust=.0); a0 = g.r.uniform(0, 2)
    for i in range(3):
        a = 2*pi*i/3+a0; g.poly(bl, [(x+r*q*cos(a+da), y+r*q*sin(a+da), z-deep+.008+dz) for q, da, dz in ((.18, -.30, .0), (.90, -.48, .002), (.96, .0, .016), (.92, .32, .024), (.20, .35, .018))], tone=.8+.1*i)
    g.cyl(bl.k(.7), x, y, z-deep, r*.21, deep*.7, 8, 0, 'z'); G_ = m.k(.90)
    if style == 0:
        for q in (.42, .66, .91): hoop(g, G_, x, y, z+.0035, r*q, .0050, n)
        for i in range(8): spoke(g, G_, x, y, z+.0055, pi/4*i+.2, r*.18, r*1.04, .0050)
    else:       # guard of level wires with two rings
        for i in range(-5, 6): q = i/5.6; w = sqrt(1-q*q)*r*1.02; g.quad(G_, (x-w, y+q*r-.0024, z+.0035), (x+w, y+q*r-.0024, z+.0035), (x+w, y+q*r+.0024, z+.0035), (x-w, y+q*r+.0024, z+.0035))
        hoop(g, G_, x, y, z+.0055, r*.60, .006, n); [spoke(g, G_, x, y, z+.0055, pi/2*i, r*.15, r*1.04, .007) for i in range(4)]
    g.poly(G_, [(*p, z+.0078) for p in disc(x, y, r*.20, 8)], (0, 0, 1))
def split_unit(g, w=.80, h=.56, d=.285, z0=.09, m=CASE, side=1, style=0, n=18, feet=True, back=False):
    """outdoor unit standing on y = 0, back at z0. side = where the pipes leave (+1 right)"""
    zf = z0+d; r = h*.395; cx, cy = -side*(w/2-r-.045), h*.515; lid = .026; W = w/2
    if g.lo: g.box(m, -W, .0, z0, W, h, zf, 0, 'z' if not back else '', tone=1); fan(g, cx, cy, zf, r, m); q = side*(w*.5-.165); pane(g, M(SATIN, '#a3a69f', var=0, dust=0), q-.05, h*.62, q+.05, h*.71, zf+.004); q = side*(w*.5-.235); pane(g, m.k(.72), q-.004, .02, q+.004, h-.03, zf+.003); return
    f = lambda px, py: 1-.10*max(0, 1-py/(h*.35))
    g.box(m, -W, .018, z0, W, h-lid, zf-.014, 0, 'ZY' if back else 'zZY', tone=1)
    g.plate(m, Polygon([(-W, .018), (W, .018), (W, h-lid), (-W, h-lid)]).difference(Polygon(disc(cx, cy, r, n))), zf-.014, zf, .009, col=f, tone=1, bh=0)
    g.box(m, -W-.004, h-lid, z0-.0, W+.004, h, zf+.005, .006, 'z' if not back else '', tone=1.02); fan(g, cx, cy, zf, r, m, n, .055, style)
    sx = side*(w*.5-.235); g.box(m.k(.62), sx-.0016, .03, zf, sx+.0016, h-lid-.004, zf+.0022, 0, 'zyYxX')                      # seam of the service panel
    g.box(m.k(.96), side*W-side*.165-.060, h*.60, zf, side*W-side*.165+.060, h*.60+.075, zf+.0035, .002, 'z')                     # blank type plate and handle
    g.quad(M(SATIN, '#8d938f', var=0, dust=0), (side*W-side*.165-.050, h*.60+.012, zf+.0056), (side*W-side*.165+.050, h*.60+.012, zf+.0056), (side*W-side*.165+.050, h*.60+.063, zf+.0056), (side*W-side*.165-.050, h*.60+.063, zf+.0056))
    q = -side*(W+.0045); a = (z0+.03, zf-.05); P = [(q, .055, a[0]), (q, .055, a[1]), (q, h-.06, a[1]), (q, h-.06, a[0])]; g.quad(FIN, *(P if side > 0 else P[::-1])); [g.box(m.k(.9), min(q, q-side*.003), y, a[0], max(q, q-side*.003), y+.006, a[1], 0, ('zZyY'+('X' if side > 0 else 'x'))) for y in np.linspace(.12, h-.13, 5)]    # coil with wires
    g.box(m.k(.93), min(side*W, side*(W+.030)), .060, z0+.05, max(side*W, side*(W+.030)), .235, z0+.185, .008, 'x' if side > 0 else 'X')     # valve cover
    if back: g.quad(FIN, (W-.04, .05, z0-.0025), (-W+.04, .05, z0-.0025), (-W+.04, h-.06, z0-.0025), (W-.04, h-.06, z0-.0025)); [g.quad(m.k(.85), (W-.04, y, z0-.006), (-W+.04, y, z0-.006), (-W+.04, y+.007, z0-.006), (W-.04, y+.007, z0-.006)) for y in np.linspace(.05, h-.067, 7)]
    if feet: [g.box(GALV_D, x-.022, .0, z0-.012, x+.022, .020, zf+.020, 0, 'Yz') for x in (-W+.13, W-.13)]
def bracket(g, x, z1=.40, y=0., m=GALV, rub=True):
    """arm, wall plate, brace, bolts; the unit stands on y"""
    y -= .022 if rub else 0
    if g.lo: g.box(m, x-.016, y-.034, 0, x+.016, y, z1, 0, 'zxY'); g.bar(m, (x, y-.285, .012), (x, y-.036, z1-.06), .020, .012, caps=False); return
    g.box(m, x-.017, y-.032, 0, x+.017, y, z1, 0, 'z'); g.box(m, x-.0185, y-.325, 0, x+.0185, y-.030, .0065, 0, 'zY'); g.bar(m, (x, y-.288, .012), (x, y-.036, z1-.07), .024, .006, caps=False)
    for q in (-.265, -.085): g.poly(RUST if q < -.2 else GALV_D, [(*p, .0095) for p in disc(x, y+q, .010, 6)], (0, 0, 1))
    rub and [g.box(RUBBER, x-.026, y, z, x+.026, y+.022, z+.055, 0, 'yYz') for z in (.10, z1-.11)]
def duct(g, x, y0, y1, w=.068, d=.050, m=PVC_W, cap=True):
    """white plastic channel that hides the copper pipes, with its wall cap"""
    g.box(m, x-w/2, y0, 0, x+w/2, y1, d, .007, 'z'); 
    if g.hi: g.box(m.k(.80), x-w/2-.0015, y0+.55*(y1-y0)-.0015, 0, x+w/2+.0015, y0+.55*(y1-y0)+.0015, d+.0022, 0, 'zyY')
    if cap: g.box(m, x-w/2-.012, y1-.010, 0, x+w/2+.012, y1+.095, d+.010, 0 if w > .1 else .006, 'z')
def drip(g, x, y, z, xe, l=.42):
    """drain hose hanging free"""
    g.tube(M(MATT, '#b7b5aa', var=.03), fillet([(x, y, z), (x, y-.055, z), (xe, y-.12, .05), (xe+.01, y-l, .018)], .05, 1), .0085, 4)
@mod('ac_split_a', tags=['ac'], origin='part')
def ac_split_a(g):
    y = .33; m = CASE
    with g.at(0, y, 0):
        with g.at(0, 0, 0, rz=rad(-.35)): split_unit(g, .80, .555, .285, .10, m, 1)
        [bracket(g, x, .43) for x in (-.27, .27)]
        if g.hi:
            for i, (yy, r, mm) in enumerate(((.115, .0165, FOAM), (.165, .0125, FOAM), (.205, .006, CABLE))): g.tube(mm, fillet([(.425, yy, .19), (.505+.008*i, yy-.004, .175), (.512+.008*i, yy+.11, .028)], .07, 3 if i < 2 else 2), r, 5 if i < 2 else 3)
            drip(g, .12, .0, .24, .33)
        duct(g, .515, .215, 1.05)
@mod('ac_split_b', tags=['ac'], origin='part')
def ac_split_b(g):
    y = .33; m = CASE_Y
    with g.at(0, y, 0):
        with g.at(0, 0, 0, rz=rad(.55), ry=rad(-.6)): split_unit(g, .87, .64, .31, .095, m, -1, 1)
        [bracket(g, x, .45, m=GALV_D) for x in (-.30, .30)]
        if g.hi:       # no channel: the wrapped pipes run bare over the plaster, held by clips
            for i, (r, mm) in enumerate(((.0185, FOAM), (.0135, FOAM.k(.86)), (.0055, CABLE))): o = .031*i; g.tube(mm, fillet([(-.455, .13+.045*i, .19), (-.520, .125+.045*i, .18), (-.548-o, .30, r+.006), (-.540-o, .80+.01*i, r+.004), (-.552-o, 1.12, r+.004), (-.552-o, 1.16, -.01)], .05, 2), r, 5 if i < 2 else 3)
            [g.box(GALV_D, -.640, q, 0, -.520, q+.016, .046, .002, 'z') for q in (.52, .92)]; g.cyl(PVC_W, -.583, 1.155, 0, .075, .012, 10, .004, 'z'); drip(g, -.2, .0, .26, -.36, .50)
        else: g.box(FOAM.k(.94), -.60, .15, 0, -.53, 1.16, .035, 0, 'zyY'); pane(g, M(MATT, '#6f6c66', var=0), -.573, .15, -.562, 1.16, .038); pane(g, M(MATT, '#6f6c66', var=0), -.615, .30, -.603, 1.16, .020)
@mod('ac_split_c', tags=['ac'], origin='part')
def ac_split_c(g):     # twenty summers old: yellow grey case, rust along the bottom, on the arms and running down the plaster, pipes in tape that comes loose
    y = .33; m = M(SATIN, '#b7ab90', var=.05, dust=.55); r1 = M(MATT, '#7d5337', var=.12); r2 = M(MATT, '#96694a', var=.10); run = M(MATT, '#a58a6e', var=.05); zf = .3745
    with g.at(0, y, 0):
        with g.at(0, 0, 0, rz=rad(1.2), ry=rad(.8)):
            split_unit(g, .78, .53, .27, .10, m, 1)
            for x0, y0, x1, y1, k in ((-.385, .020, .385, .050, 0), (-.385, .050, -.300, .115, 1), (.200, .050, .385, .082, 1), (.330, .082, .385, .200, 1), (-.120, .050, .060, .068, 1), (.150, .478, .385, .500, 1)): pane(g, (r1, r2)[k], x0, y0, x1, y1, zf)
        [bracket(g, x, .42, m=r1) for x in (-.26, .26)]
        for x, w, l in ((-.262, .030, .62), (.258, .024, .46), (.10, .016, .80)): g.quad(run, (x-w*.35, -.30-l, .0035), (x+w*.35, -.30-l, .0035), (x+w, -.24, .0035), (x-w, -.24, .0035))      # stains on the wall
        if g.hi:
            for i, (r, mm) in enumerate(((.0200, FOAM_K), (.0150, M(MATT, '#8d8a80', var=.06)), (.0055, CABLE))): o = .032*i; g.tube(mm, fillet([(.40, .12+.045*i, .19), (.475, .115+.045*i, .18), (.505+o, .29, r+.008), (.492+o, .62, r+.030-.01*i), (.515+o, .98, r+.004), (.515+o, 1.02, -.01)], .05, 2), r, 5 if i < 2 else 3)
            g.tube(M(MATT, '#a9a69a', var=.04), fillet([(.49, .70, .04), (.545, .60, .085), (.525, .44, .11), (.560, .36, .10)], .04, 1), .0045, 3); g.box(GALV_D, .470, .80, 0, .590, .815, .046, .002, 'z'); drip(g, -.10, .0, .24, -.22, .60)
        else: g.box(M(MATT, '#6b6860', var=.05), .485, .14, 0, .555, 1.02, .035, 0, 'zyY')
@mod('ac_window', tags=['ac'], origin='part')
def ac_window(g):      # old window unit on an angle-iron shelf
    m = CASE_Y; w, h, d, y = .66, .42, .44, .30
    with g.at(0, y, 0):
        if g.lo: g.box(m, -w/2, 0, 0, w/2, h, d, 0, 'z', tone=.9); g.quad(m.k(.60), (-w/2+.035, .035, d+.003), (w/2-.035, .035, d+.003), (w/2-.035, h-.035, d+.003), (-w/2+.035, h-.035, d+.003)); [pane(g, m.k(.30), -w/2+.035, y_, w/2-.035, y_+.016, d+.006) for y_ in np.arange(.075, h-.06, .068)]
        else:
            g.box(m, -w/2, 0, 0, w/2, h, d-.03, .008, 'zZ', tone=1); g.ring(m, -w/2, 0, w/2, h, .034, d-.03, d, .005, tone=1); g.quad(FIN.k(.55), (-w/2+.03, .03, d-.026), (w/2-.03, .03, d-.026), (w/2-.03, h-.03, d-.026), (-w/2+.03, h-.03, d-.026)); n = 11; p = (h-.068)/n
            for i in range(n): yy = .034+i*p; g.quad(m, (-w/2+.034, yy, d-.004), (w/2-.034, yy, d-.004), (w/2-.034, yy+p*.62, d-.020), (-w/2+.034, yy+p*.62, d-.020), tone=.96+g.j(.04))
            for s in (-1, 1): [g.quad(VOID.k(2), *[(s*(w/2+.0022), a, b) for a, b in ((yy, .12), (yy, d-.10), (yy+.012, d-.10), (yy+.012, .12))][::-s]) for yy in np.arange(.11, .30, .034)]
        for s in (-1, 1):
            g.box(GALV_D, s*.26-.016, -.030, 0, s*.26+.016, -.002, d-.02, 0, 'z'); g.bar(GALV_D, (s*.26, -.285, .010), (s*.26, -.032, d-.10), .022, .006, caps=False)
            if g.hi: g.box(GALV_D, s*.26-.018, -.31, 0, s*.26+.018, -.028, .006, 0, 'zY'); g.cyl(RUST, s*.26, -.26, .006, .009, .007, 6, axis='z')
        g.hi and drip(g, .16, .0, d-.05, .22, .48)
@mod('ac_rack3', tags=['ac'], origin='part')
def ac_rack3(g):       # three neighbours, one shaft for the pipes
    S = ((CASE, 0, .80, .555, 0, -.2), (CASE_Y, 1, .80, .555, .012, .5), (CASE_G, 0, .76, .54, -.01, .1))
    for i, (m, st, w, h, dx, rz) in enumerate(S):
        with g.at(dx, .33+i*.80, 0):
            with g.at(0, 0, 0, rz=rad(rz)): split_unit(g, w, h, .285, .10, m, 1, st, 12)
            [bracket(g, x, .43) for x in (-.27, .27)]; g.hi and [g.tube(FOAM, fillet([(w/2+.02, yy, .19), (.505-dx, yy, .18), (.520-dx, yy+.06, .05)], .05, 2), r, 4) for yy, r in ((.115, .0165), (.165, .0125))]; g.hi and i != 1 and drip(g, .1, 0, .24, .30, .34)
    duct(g, .535, .40, 2.72, .115, .062)
def clip(g, m, x, y, r, z):
    """wall clamp of a pipe: rod into the wall, ring with two lugs"""
    [g.box(m, x+q*(r+.008)-.010, y-.011, z-.004, x+q*(r+.008)+.010, y+.011, z+.004, 0, 'x' if q > 0 else 'X') for q in (-1, 1)]; g.rod(m, (x, y, 0), (x, y, z-r*.9), .006, 3); g.lathe(m, x, y-.011, z, [(r+.0035, 0), (r+.0035, .022)], 9)
def socket(g, m, y, x, z, r, n=10):
    """push-fit collar of a plastic pipe with the bead of its rubber ring (0.087 high)"""
    g.lathe(m, x, y, z, [(r, 0), (r+.008, .004), (r+.008, .060), (r+.013, .069), (r+.010, .083), (r, .087)], n, crease=48)
def vpipe(g, m, x, z, r, ys, n=10):
    """plastic soil pipe over the height of a floor with collars at the heights ys; the pipe itself is left out inside the collars so that their shade does not run along it"""
    Y = [0]+[v for y in ys for v in (y, y+.087)]+[3.2]; [g.tube(m, [(x, a, z), (x, b, z)], r, n, tone=1+.03*(i % 2)) for i, (a, b) in enumerate(zip(Y[::2], Y[1::2]))]; [socket(g, m, y, x, z, r, n) for y in ys]
@mod('pipe_drain', tags=['run'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def pipe_drain(g):
    r, z = .055, .075; m = PVC_G
    if g.lo: g.tube(m, [(0, 0, z), (0, 3.2, z)], r, 10); return
    vpipe(g, m, 0, z, r, (.40, 1.95)); [clip(g, GALV_D, 0, y, r, z) for y in (1.02, 2.62)]
    P = fillet([(.43, .80, -.004), (.43, .80, .064), (.115, .665, z), (.0, .53, z)], .055, 2); g.tube(m, P, .030, 8, tone=1.03); g.lathe(m.k(.9), .43, .80, 0, [(.052, .0), (.052, .006), (.031, .010)], 9, 'z'); q = unit(P[-2]-np.array(P[-1])); a = np.array([0, .53, z])+q*.105; g.tube(m, [a, a+q*.055], .0355, 8, True)
    g.lathe(m.k(.92), 0, 2.30, z+.05, [(.034, .0), (.034, .012), (.024, .018), (0, .018)], 8, 'z', crease=30)      # cleaning eye
@mod('pipe_gas', tags=['run'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def pipe_gas(g):
    m = M(SATIN, '#ab9763', var=.03, dust=.1); z = .035
    if g.lo: g.tube(m, [(0, 0, z), (0, 3.2, z)], .016, 6); return
    g.tube(m, [(0, 0, z), (0, 3.2, z)], .0135, 7); [clip(g, GALV_D, 0, y, .0135, z) for y in (.62, 2.42)]
    y = 1.08; g.lathe(m, 0, y-.026, z, [(.0135, 0), (.019, .004), (.019, .048), (.0135, .052)], 8, crease=30); g.tube(m, [(0, y, z), (.075, y, z)], .0115, 7); g.tube(GALV_D, [(.075, y, z), (.135, y, z)], .017, 6, True); g.bar(M(SATIN, '#9c4a3f', var=.03), (.105, y+.016, z), (.105, y+.024, z), .012, .012); g.bar(M(SATIN, '#9c4a3f', var=.03), (.098, y+.028, z), (.172, y+.034, z+.004), .015, .006)
    g.tube(m, fillet([(.135, y, z), (.26, y, z), (.26, y+.13, z)], .03, 2), .0115, 6); g.lathe(M(SATIN, '#9a9c9c', var=.02), .26, y+.17, z-.012, [(.054, 0), (.058, .022), (.048, .031), (.020, .036), (.018, .052), (0, .054)], 10, 'z', crease=35); g.tube(m, fillet([(.26, y+.215, z), (.26, y+.30, z), (.26, y+.30, -.004)], .03, 2), .0115, 6)      # pressure regulator, then into the kitchen
@mod('pipe_bundle', tags=['run'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def pipe_bundle(g):
    if g.lo: g.tube(PVC_G, [(-.13, 0, .075), (-.13, 3.2, .075)], .055, 8); g.tube(GALV_D, [(.0, 0, .04), (.0, 3.2, .04)], .024, 4); g.tube(PVC_W, [(.075, 0, .03), (.075, 3.2, .03)], .020, 4); return
    vpipe(g, PVC_G, -.13, .075, .055, (1.28,)); g.tube(GALV_D, [(.0, 0, .04), (.0, 3.2, .04)], .022, 7); g.lathe(GALV_D.k(.9), 0, 2.02, .04, [(.022, 0), (.028, .003), (.028, .062), (.022, .065)], 7, crease=30); g.tube(PVC_W, [(.058, 0, .03), (.058, 3.2, .03)], .014, 6); g.tube(CABLE_W, [(.092, 0, .012), (.090, 1.1, .013), (.094, 2.0, .011), (.092, 3.2, .012)], .008, 4)
    for i, (x, r) in enumerate(((.112, .007), (.124, .005))): g.tube(CABLE, [(x+(0 if k in (0, 6) else g.j(.006)), 3.2*k/6, r+.002+(0 if k in (0, 6) else abs(g.j(.004)))) for k in range(7)], r, 4)
    for y in (.62, 2.42): clip(g, GALV_D, -.13, y, .055, .075); clip(g, GALV_D, .0, y+.05, .022, .04); g.box(GALV_D, .040, y+.12, 0, .076, y+.14, .047, 0, 'z'); g.tube(CABLE, [(.078, y+.3, .024), (.134, y+.3, .022)], .003, 4)
@mod('cable_run', tags=['run', 'cable'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def cable_run(g):
    n = 8 if g.hi else 1
    for i, (x, r) in enumerate(((0, .009), (.024, .006), (-.024, .005), (.011, .0045))[:4 if g.hi else 1]): z = r+.002+(.012 if i == 3 else 0); g.tube([CABLE, CABLE.k(1.3), CABLE_W, CABLE_W.k(.7)][i], [(x+(0 if k in (0, n) else g.j(.009)), 3.2*k/n, z+(0 if k in (0, n) else abs(g.j(.007)))) for k in range(n+1)], r if g.hi else .020, 4)
    if g.hi:
        for y in (.46, 1.50, 2.62): e = g.j(.03); g.box(CABLE_W.k(.9), -.034, y-.004+e, .0305, .036, y+.006+e, .0335, 0); [g.box(CABLE_W.k(.9), x-.0015, y-.004+e, 0, x+.0015, y+.006+e, .033, 0, 'zY') for x in (-.034, .036)]
        c = [(.024, 2.05, .012), (.10, 1.96, .02), (.13, 1.78, .012), (.09, 1.62, .010), (.024, 1.66, .02)]; g.tube(CABLE.k(1.2), fillet(c, .06, 3), .0045, 4)      # slack that nobody ever cut off
@mod('cable_box', tags=['cable'], origin='part')
def cable_box(g):
    m = PVC_W.k(.93); g.box(m, -.11, 0, 0, .11, .30, .085, .006, 'z')
    if g.hi:
        g.box(m.k(1.03), -.114, .006, .076, .114, .304, .096, .007, 'z'); g.lathe(DARK, .085, .15, .096, [(.009, 0), (.009, .003), (0, .003)], 7, 'z'); [g.lathe(GALV_D, x, y, .096, [(.006, 0), (.005, .002), (0, .003)], 6, 'z') for x in (-.095, .095) for y in (.022, .288)]; g.quad(M(MATT, '#a9a69a', dust=0), (-.07, .20, .0982), (-.005, .20, .0982), (-.005, .245, .0982), (-.07, .245, .0982))
        for i, x in enumerate((-.078, -.040, .010, .058)): g.cyl(PLASTIC_K, x, -.012, .04, .0105, .014, 5, top=False); g.tube([CABLE, CABLE_W, CABLE, CABLE.k(1.3)][i], fillet([(x, -.01, .04), (x+g.j(.01), -.10-.03*i, .045+g.j(.02)), (.011*(i-1.5), -.24, .010), (.012*(i-1.5), -.34, .008)], .04, 1), .0055, 3)
        g.tube(CABLE_W, fillet([(.112, .22, .05), (.155, .22, .05), (.165, .10, .012), (.150, -.10, .010), (.022, -.27, .012)], .05, 1), .005, 3)
@mod('meter_box', tags=['service'], origin='part')
def meter_box(g):
    m = M(SATIN, '#b1b0a7', var=.02, dust=.3); g.box(m, -.34, 0, 0, .34, .72, .17, .008, 'z'); g.box(m.k(.97), -.355, .72, 0, .355, .745, .20, .006, 'z')
    for s in (-1, 1):
        c = s*.168
        if g.lo: s < 0 and g.quad(GLASS_D, (c-.11, .47, .173), (c+.11, .47, .173), (c+.11, .62, .173), (c-.11, .62, .173)); continue
        g.box(m.k(1.02), c-.158, .016, .165, c+.158, .706, .182, .004, 'z')
        for x0, x1, y0, y1 in (((c-.115, c-.010, .47, .62), (c+.010, c+.115, .47, .62)) if s < 0 else ()):      # counters behind little windows
            g.ring(GALV_D, x0-.010, y0-.010, x1+.010, y1+.010, .010, .182, .187, 0); g.quad(M(SATIN, '#1d2124', var=0, dust=0), (x0, y0, .1842), (x1, y0, .1842), (x1, y1, .1842), (x0, y1, .1842)); g.quad(M(MATT, '#9fa198', dust=0), (x0+.014, y0+.02, .1862), (x1-.014, y0+.02, .1862), (x1-.014, y1-.03, .1862), (x0+.014, y1-.03, .1862)); g.quad(M(MATT, '#4d5a4c', dust=0), (x0+.024, y0+.066, .1885), (x1-.024, y0+.066, .1885), (x1-.024, y0+.096, .1885), (x0+.024, y0+.096, .1885))
        [g.quad(DARK, (c-.07, y, .1842), (c+.07, y, .1842), (c+.07, y+.008, .1842), (c-.07, y+.008, .1842)) for y in (.05, .07, .09)]; [g.box(m.k(.85), s*.326-.008, y, .17, s*.326+.008, y+.07, .188, .003, 'z') for y in (.08, .56)]
    if g.hi: g.box(GALV_D, -.030, .34, .182, .030, .356, .194, .002, 'z'); g.tube(BRASS_S, fillet([(-.012, .336, .19), (-.012, .37, .19), (.012, .37, .19), (.012, .336, .19)], .01, 2), .003, 4); g.box(BRASS_S, -.018, .302, .183, .018, .338, .199, .003)      # padlock
    g.tube(GALV_D, [(-.2, -.45, .06), (-.2, .01, .06)], .025, 7); g.tube(GALV_D, [(.1, -.45, .05), (.1, .01, .05)], .018, 6); g.hi and [clip(g, GALV, -.2, -.28, .025, .06), clip(g, GALV, .1, -.28, .018, .05)]
BRASS_S = M(SATIN, '#a08a5c', var=.03, dust=.05)
@mod('electric_cabinet', kind='front', tags=['service'], origin='ground')
def electric_cabinet(g):
    m = M(SATIN, '#aba793', var=.02, dust=.3); g.box(CONC, -.47, 0, 0, .47, .12, .36, .01, 'z'); g.box(m, -.45, .12, .0, .45, 1.45, .34, .008, 'z'); g.ext(m, [(1.45, 0), (1.45, .375), (1.475, .385), (1.525, .02), (1.525, 0)], -.48, .48, 'x', skip=(4,) if g.hi else ())
    if g.hi:
        for s in (-1, 1):
            c = s*.222; g.box(m.k(1.02), c-.213, .15, .335, c+.213, 1.42, .353, .005, 'z')
            for y0 in (.22, 1.20): [g.mesh(m, [(c-.13, y, .3535), (c+.13, y, .3535), (c+.13, y+.018, .368), (c-.13, y+.018, .368), (c+.13, y+.024, .3535), (c-.13, y+.024, .3535)], [(0, -.5, .8)]*2+[(0, .2, .98)]*2+[(0, 1, .2)]*2, [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)], None, [.35, .35, 1, 1, 1, 1]) for y in np.arange(y0, y0+.15, .033)]
            [g.box(m.k(.8), s*.440-.007, y, .33, s*.440+.007, y+.08, .362, .003, 'z') for y in (.28, .75, 1.22)]
        g.box(PLASTIC_K, .020, .72, .353, .048, .88, .372, .004, 'z'); g.box(PLASTIC_K, .024, .80, .372, .044, .87, .390, .004, 'z'); g.plate(M(SATIN, '#b59b52', var=.02), Polygon([(-.29, .84), (-.15, .84), (-.22, .96)]), .351, .3565); g.plate(M(MATT, '#2b2925', dust=0), Polygon([(-.226, .855), (-.216, .885), (-.222, .888), (-.214, .925), (-.231, .885), (-.223, .882)]), .356, .3585)
        g.quad(m.k(.72), (-.44, .1225, .3425), (.44, .1225, .3425), (.44, .20, .3425), (-.44, .20, .3425), 4, 1, col=[1, .9, 1.05, .95, 1, 1.38, 1.38, 1.38, 1.38, 1.38]) if False else None
@mod('gas_tanks', kind='front', tags=['service'], origin='ground')
def gas_tanks(g):
    m = M(SATIN, '#9b9c97', var=.03, dust=.35); g.box(CONC, -.52, 0, 0, .52, .07, .55, .008, 'z')
    for i, x in enumerate((-.225, .225)):
        q = m.k((1., .93)[i]); g.lathe(q, x, .07, .28, [(.158, 0), (.158, .060), (.180, .085), (.189, .13), (.189, .98), (.176, 1.055), (.135, 1.120), (.048, 1.155)] if g.hi else [(.18, 0), (.189, .95), (.09, 1.15), (0, 1.16)], 14, crease=62)
        if g.hi:
            [g.lathe(q.k(.80), x, y, .28, [(.1915, 0), (.1915, .011)], 14) for y in (.40, .82)]
            for a0, a1 in ((.35*pi, 1.25*pi), (1.45*pi, 2.15*pi)): g.lathe(q.k(.9), x, 1.19, .28, [(.108, 0), (.108, .175)], 7, a0=a0, a1=a1); g.lathe(q.k(.6), x, 1.19, .28, [(.105, .175), (.105, 0)], 7, a0=a0, a1=a1)      # collar with two gaps for the hands
            g.cyl(BRASS_S, x, 1.22, .28, .017, .075, 6, bottom=False); g.lathe(M(MATT, '#5b6a58', dust=.1), x, 1.295, .28, [(.033, 0), (.030, .020), (0, .024)], 7, crease=30); g.tube(RUBBER, fillet([(x, 1.262, .28), (x+(.10 if x < 0 else -.10), 1.262, .25), (x*.35, 1.47, .12), (x*.18, 1.50, .062)], .07, 2), .0085, 4)
    if g.hi: g.tube(M(SATIN, '#ab9763', var=.03), [(-.13, 1.50, .060), (.13, 1.50, .060)], .014, 6, True); g.lathe(M(SATIN, '#8b9390', var=.02), 0, 1.585, .035, [(.052, 0), (.055, .024), (.046, .032), (.018, .040), (0, .058)], 10, 'z', crease=35); g.tube(M(SATIN, '#ab9763', var=.03), fillet([(0, 1.50, .06), (0, 1.72, .06), (0, 1.72, -.004)], .03, 2), .0115, 6)
    c = M(SATIN, '#70757a', t=2, dust=.25); H = 1.62; zf = .535
    if g.lo: g.ring(c, -.51, .10, .51, H, .035, zf-.01, zf+.01, 0); [g.box(c, x-.008, .13, zf-.004, x+.008, H-.03, zf+.004, 0, 'yYzxX') for x in (-.3, -.1, .1, .3)]; [g.quad(c, *([(s*.505, .10, z), (s*.505, .10, z-.03), (s*.505, H, z-.03), (s*.505, H, z)] if s > 0 else [(s*.505, .10, z-.03), (s*.505, .10, z), (s*.505, H, z), (s*.505, H, z-.03)])) for s in (-1, 1) for z in (.30,)]; return
    for x in (-.50, .50): g.box(c, x-.018, .07, zf-.018, x+.018, H, zf+.018, .003, 'y'); g.box(c, x-.014, .07, .0, x+.014, H, .024, 0, 'yz')
    for y in (.13, H-.045): [g.box(c, s*.50-.011, y, .024, s*.50+.011, y+.026, zf-.018, 0, 'zZ') for s in (-1, 1)]
    for a, b in ((-.478, -.006), (.006, .478)):
        g.ring(c, a, .13, b, H-.02, .024, zf-.011, zf+.011, 0, back=True); g.box(c, a+.024, .86, zf-.008, b-.024, .880, zf+.008, 0, 'xX'); k = 7
        for i in range(1, k): x = a+.012+(b-a-.024)*i/k; g.box(c, x-.004, .15, zf-.004, x+.004, H-.044, zf+.004, 0, 'yY')
    [g.box(c, s*.5-.004, .156, .055+.085*i, s*.5+.004, H-.045, .063+.085*i, 0, 'yY') for i in range(6) for s in (-1, 1)]; g.box(GALV_D, -.034, .84, zf+.011, .034, .90, zf+.016, .001, 'z'); g.box(BRASS_S, -.017, .79, zf+.014, .017, .825, zf+.030, .003); g.tube(BRASS_S, fillet([(-.011, .825, zf+.022), (-.011, .862, zf+.022), (.011, .862, zf+.022), (.011, .825, zf+.022)], .009, 2), .003, 4)
def dish(g, x, y, z, R=.40, tilt=.62, yaw=.5, m=M(SATIN, '#bab9b1', var=.02, dust=.3)):
    """dish antenna: pressed bowl with a rolled rim, arm, receiver head, mount"""
    with g.at(x, y, z, ry=yaw):
        with g.at(0, 0, 0, rx=-tilt):
            k = 18 if g.hi else 14; m = m if g.hi else m.k(.78); f = lambda n: [(R*i/n, .16*(i/n)**2) for i in range(n+1)]; g.lathe(m, 0, 0, 0, f(3 if g.hi else 1)[::-1], k, 'z', crease=60); g.lathe(m.k(.72), 0, 0, -.006, f(2 if g.hi else 1), k, 'z', crease=60)
            if g.hi:
                g.lathe(m.k(.95), 0, 0, 0, [(R, .152), (R+.007, .154), (R, .162)], k, 'z', crease=30); g.tube(GALV_D, fillet([(0, -R*.90, .10), (0, -R*.92, .20), (0, -R*.26, .46)], .05, 1), .011, 5); g.lathe(M(SATIN, '#c2bfb3', var=.02), 0, -R*.16, .33, [(.0, .0), (.024, .0), (.028, .030), (.020, .046), (.020, .12)], 8, 'z', crease=35); g.box(M(SATIN, '#c2bfb3', var=.02), -.022, -R*.16-.055, .40, .022, -R*.16+.01, .455, .006); g.tube(CABLE, fillet([(0, -R*.16-.05, .43), (0, -R*.42, .435), (0, -R*.86, .24), (.01, -R*.80, -.02)], .05, 1), .0045, 3)
                g.box(GALV_D, -.055, -.055, -.028, .055, .055, -.008, .003)
        g.tube(GALV_D, [(0, 0, -.02), (0, -.05, -.10)], .025, 6)
@mod('satdish', tags=['dish'], origin='part')
def satdish(g):
    g.box(GALV_D, -.06, .10, 0, .06, .36, .008, .002, 'z'); g.hi and [g.lathe(GALV_D, sx*.04, y, .008, [(.010, 0), (.010, .007), (0, .007)], 6, 'z', crease=30) for sx in (-1, 1) for y in (.13, .33)]; g.tube(GALV_D, fillet([(0, .23, .0), (0, .23, .20), (0, .55, .20)], .05, 3), .019, 7, caps=True); dish(g, 0, .50, .31)
    if g.hi: g.tube(CABLE, fillet([(.012, .34, .235), (.02, .24, .17), (.03, .16, .03), (.045, .02, .010), (.045, -.30, .008)], .05, 1), .0045, 3)
@mod('antenna', kind='wall', tags=['dish'], origin='part')
def antenna(g):
    m = GALV_D
    for y in (.09, .59):
        if g.hi: g.box(m, -.045, y-.05, 0, .045, y+.05, .007, .001, 'z'); g.box(m, -.010, y-.014, .007, .010, y+.014, .135, 0, 'zZ'); g.lathe(m, 0, y-.018, .15, [(.0195, 0), (.0195, .036)], 8); g.lathe(m, 0, y-.018, .15, [(.0195, .036), (.015, .036)], 8)
    g.rod(m, (0, 0, .15), (0, 2.1, .15), .016, 7, True); t = lambda x: (x, 1.975+x*.045, .15); g.bar(m, t(-.55), t(.55), .016, .016)
    for i in range(10 if g.hi else 4): u = -.5+1.0*i/(9 if g.hi else 3); L = .30-.12*i/(9 if g.hi else 3); c = t(u); w = .0045 if g.hi else .009; g.bar(m, (c[0], c[1]+.010, .15-L), (c[0], c[1]+.010, .15+L), w*2, w, caps=False)
    if g.hi: g.box(PLASTIC_K, -.36, 1.90, .13, -.28, 1.955, .17, .005); g.ring(m, -.39, 1.93, -.25, 1.99, .006, .30, .306, 0, back=True) if False else None; g.tube(CABLE, fillet([(-.32, 1.90, .15), (-.20, 1.82, .16), (-.02, 1.70, .172), (.018, .7, .16), (.022, -.05, .012), (.022, -.35, .008)], .06, 2), .0045, 4)
PEGS = [M(SATIN, c, var=.05) for c in ('#a89255', '#758a99', '#b1ada1', '#8a6f52')]
def peg(g, x, y, z): m = PEGS[int(g.r.integers(4))]; g.box(m, x-.005, y-.034, z-.010, x+.005, y+.022, z+.010, 0, tone=1)
def hang(g, m, x, y, z, h, rows, pegs=(), folds=3., amp=.018, nx=8, sag=.018, tilt=.0, ph=None, k=1., bands=(), two=True, stripes=0, neck=None):
    """cloth hanging from a line. rows: [(v, left, right)..] outline, v = 0 at the line, 1 at the hem; pegs = where the clothes pegs hold it (the edge sags between them and the folds start there);
    bands: [(v0, v1, brightness)..] woven stripes across; stripes: number of stripes down the cloth; neck: (half width, depth) of a scoop in the upper edge"""
    ph = g.r.uniform(0, 6) if ph is None else ph; nx = nx if g.hi else (5 if nx > 9 else 2); amp = amp if g.hi else amp*.45; rows = rows if g.hi else [rows[0], max(rows, key=lambda r: r[2]-r[1]), rows[-1]] if len(rows) > 2 else rows; R = []; W = nx+1; pg = sorted(pegs)
    def top(u):      # sag of the upper edge between two pegs, 0..1
        if len(pg) < 2: return 0.
        if u <= pg[0] or u >= pg[-1]: d = max(pg[0]-u, u-pg[-1], 0); return min(1.4, d*7)
        i = max(q for q in range(len(pg)-1) if pg[q] <= u); a, b = pg[i], pg[i+1]; return 1-(2*(u-a)/(b-a)-1)**2
    def P(v, u, xl, xr):
        f = amp*(.35+.65*v)*(sin(u*folds*2*pi+ph)+.45*sin(u*folds*3.7+ph*2.3+1.6*v)+.30*sin(v*5+ph+u*2)); q = top(u)*sag*(1-.75*v)+(neck[1]*max(0, 1-((u-.5)/neck[0])**2)*max(0, 1-3.2*v) if neck else 0); return np.array([x+xl+(xr-xl)*u+.12*f*cos(ph+u*9), y-h*v*(1+.018*sin(u*6+ph))-q, z+f+tilt*v])
    V, C, N = [], [], []
    for v, xl, xr in rows:
        for i in range(W):
            u = i/nx; e = .012; p = P(v, u, xl, xr); du = P(v, u+e, xl, xr)-P(v, u-e, xl, xr); dv = P(v+e, u, xl, xr)-P(v-e, u, xl, xr); n = unit(np.cross(dv, du)); V.append(p); N.append(n if n[2] > 0 else -n); c = k*(1+5.*(p[2]-z-tilt*v)*(.5 if amp > .02 else 1))
            for a, b, q in bands: c *= q if a-1e-6 <= v <= b+1e-6 else 1
            if stripes and g.hi: c *= (1.03, .82)[int(u*stripes*.999+.5) % 2]
            if g.lo: c *= (1.02, .86)[i % 2] if nx > 2 else (.95, .90, .98)[i]
            C.append(max(.55, min(1.2, c)))
    I = [t for j in range(len(rows)-1) for i in range(nx) for t in ((j*W+i, j*W+W+i, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+i+1))]; t = 1+g.j(m.var); g.mesh(m, V, N, I, t, C)
    if two: g.mesh(m, np.array(V)-np.array(N)*.0025, -np.array(N), [q[::-1] for q in I], t*.86, C)
def rows_(L, n): v = sorted(set(L)|{i/n for i in range(n+1)}); return v
def tee(g, m, x, y, z, w=.46, h=.62, sl=.36, nx=8):
    """shirt pegged at the shoulders: scooped neck with the inside of the back behind it, sleeves hanging at the sides"""
    a = w*.47; hang(g, m, x, y, z, h, [(v, -a*k, a*k) for v, k in ((0, .98), (.10, 1), (.36, .98), (.68, 1), (.955, 1.03), (1, 1.03))], (.10, .90), 2.0, .015, nx, .010, bands=((.955, 1., .88),), neck=(.20, .085)); L = sl*h
    if g.hi: q = [(x+a*.44*cos(t), y-.004-.052*sin(t), z-.008) for t in np.linspace(pi, 2*pi, 7)]; g.mesh(m.k(.50), [(p[0], 2*(y-.004)-p[1], p[2]) for p in q]+[(x, y-.010, z-.008)], (0, 0, 1), [(7, (i+1), i) for i in range(6)]) if False else g.quad(m.k(.52), (x-a*.44, y-.100, z-.007), (x+a*.44, y-.100, z-.007), (x+a*.44, y-.014, z-.007), (x-a*.44, y-.014, z-.007))
    n = 3 if g.hi else 1; e = g.j(.03)
    for s in (-1, 1):
        A, B, C, D = (a*.96, -.006), (a*.98, -.36*h), (a*.98+L*.80, -.20*h-L*.62+e*s), (a*.98+L*.34, -.36*h-L*.42+e*s); V, N, Cc = [], [], []      # shoulder, armpit, cuff outside, cuff inside
        for i in range(n+1):
            for j in range(3):
                u, v = i/n, j/2; p = (1-u)*((1-v)*np.array(A)+v*np.array(B))+u*((1-v)*np.array(C)+v*np.array(D)); zz = z+.016*sin(pi*v)*(.4+u)-.012*u+.004*sin(9*u+s); V.append((x+s*p[0], y+p[1]-.012*sin(pi*u), zz)); N.append(unit((s*(.25-.7*(v-.5)*0+.35*(1-v)-.2*v), .35-.6*v, 1))); Cc.append((.80 if i == 0 else .90 if i == n else 1.04-.12*v))
        I = [t for i in range(n) for j in (0, 1) for t in ((3*i+j, 3*i+j+1, 3*i+j+4), (3*i+j, 3*i+j+4, 3*i+j+3))]; I = I if s > 0 else [t[::-1] for t in I]; I = [t[::-1] for t in I] if np.cross(np.subtract(V[I[0][1]], V[I[0][0]]), np.subtract(V[I[0][2]], V[I[0][0]]))[2] < 0 else I
        g.mesh(m, V, N, I, 1., Cc); g.mesh(m, np.array(V)-[0, 0, .003], -np.array(N), [t[::-1] for t in I], .86, Cc)
def trousers(g, m, x, y, z, w=.38, h=.96):
    if g.lo: [g.quad(m, (x+a, y-h, z+.004), (x+b, y-h, z+.004), (x+d, y, z), (x+c, y, z), two=True, tone=.94+.06*(a > 0)) for a, b, c, d in ((-w*.47, -.035, -w/2, 0), (.035, w*.47, 0, w/2))]; return
    for s in (-1, 1): a, b = (-w/2, .001) if s < 0 else (-.001, w/2); e = s*w*.5; hang(g, m, x, y, z+.004*s, h, [(0, a, b), (.10, a*1.03, b*1.03), (.30, *sorted((e*1.06, -s*.002))), (.36, *sorted((e*1.05, s*.012))), (1, *sorted((e*.96, s*.050)))], (.15, .85), 1.1, .013, 4, .012, bands=((0, .035, .80),), k=1+.03*s)
def towel(g, m, x, y, z, w=.5, h=.72, stripe=.80, nx=7, **o): hang(g, m, x, y, z, h, [(v, -w/2, w/2) for v in ((0, .40, .765, .83, .945, 1) if g.hi else (0, 1))], (.05, .5, .95) if w > .6 else (.07, .93), 1.6+w*2, .014, nx, .022, bands=((.765, .83, stripe), (.945, 1., .9)), **o)
def sheet(g, m, x, y, z, w=1.2, h=1.2, back=.8, stripes=0):
    """bed sheet laid over the line: long folds, the other half hangs behind"""
    hang(g, m, x, y+.004, z+.012, h, [(v, -w/2*(1-.03*v), w/2*(1-.02*v)) for v in ((0, .12, .45, .955, 1) if g.hi else (0, 1))], (.03, .35, .68, .97), 2.9, .033, 13, .024, .02, bands=((.955, 1, .88),), stripes=stripes); back and g.hi and hang(g, m.k(.93), x+.03, y+.004, z-.014, h*back, [(v, -w/2*.98, w/2*.97) for v in (0, .5, 1)], (.03, .5, .97), 2.2, .024, 6, .020, -.02)
def sock(g, m, x, y, z, s=1., L=.24):
    """pegged at the toe"""
    if g.lo: return
    P = [(-.028, 0), (.026, 0), (.034, -.10), (.045, -.145), (.034, -L), (-.030, -L), (-.034, -.12)]; a = g.j(.12); Q = [(x+s*(p*cos(a)-q*sin(a)), y+p*sin(a)*s+q*cos(a), z+.008*sin(q*30)) for p, q in P]; Q = Q if s < 0 else Q[::-1]; g.poly(m, Q, (0, 0, 1)); g.poly(m.k(.85), [(p[0], p[1], p[2]-.004) for p in Q[::-1]], (0, 0, -1))
def lines(g, W, zs, y=0., L=None):
    """two steel arms on the wall with the lines between them"""
    L = L or zs[-1]+.05
    for z in zs if g.hi else zs[-1:]: g.tube(CABLE_W, [(-W, y, z), (-W*.5, y-.012, z), (0, y-.016, z), (W*.5, y-.012, z), (W, y, z)] if g.hi else [(-W, y, z), (W, y, z)], .0022 if g.hi else .004, 3)
    for s in (-1, 1):
        g.box(GALV_D, s*W-.013, y-.012, 0, s*W+.013, y+.012, L, 0, 'z'); g.hi and (g.box(GALV_D, s*W-.022, y-.30, 0, s*W+.022, y+.05, .006, .001, 'z'), g.bar(GALV_D, (s*W, y-.27, .004), (s*W, y-.016, L*.70), .010, .016)); g.hi and [g.lathe(GALV, s*(W-.013), y, z, [(.009, 0), (.005, .006), (.009, .012)] if s < 0 else [(.009, -.012), (.005, -.006), (.009, 0)], 7, 'x', crease=20) for z in zs]
@mod('laundry_a', tags=['laundry'], origin='part', dist=.8)
def laundry_a(g):      # shirts, trousers, towels, socks on three lines
    y = .95; Z = [.15, .30, .45]; lines(g, .88, Z, y); f = lambda x, l: y-.016*(1-(x/.88)**2)
    tee(g, CLOTH[1], -.52, f(-.52, 2), Z[2], .44, .62); trousers(g, CLOTH[4], .02, f(0, 2), Z[2]+.004, .36, .80); towel(g, CLOTH[0], .54, f(.54, 2), Z[2], .50, .66)
    if g.lo: hang(g, CLOTH[2], -.40, f(-.4, 1), Z[1], .78, [(0, -.28, .28), (1, -.28, .28)], two=False); hang(g, CLOTH[9], .50, f(.5, 0), Z[0], .80, [(0, -.28, .28), (1, -.28, .28)], two=False)
    if g.hi:
        for x in (-.52-.165, -.52+.165, .02-.12, .02+.12, .54-.215, .54+.215): peg(g, x, f(x, 2), Z[2])
        towel(g, CLOTH[2], -.40, f(-.4, 1), Z[1], .56, .78, .88, nx=5); tee(g, CLOTH[7], .32, f(.32, 1), Z[1], .42, .58, nx=5); [sock(g, CLOTH[8 if i < 2 else 6], .66+.075*i, f(.6, 1), Z[1], (1, -1)[i % 2]) for i in range(3)]; towel(g, CLOTH[9], .50, f(.5, 0), Z[0], .56, .80, nx=4)
@mod('laundry_b', tags=['laundry'], origin='part', dist=.8)
def laundry_b(g):      # bed linen
    y = 1.35; Z = [.17, .37]; lines(g, .88, Z, y); f = lambda x: y-.016*(1-(x/.88)**2)
    sheet(g, CLOTH[0], -.20, f(-.2), Z[1], 1.16, 1.18, stripes=13); towel(g, CLOTH[5], .63, f(.63), Z[1], .38, .60, .86)
    if g.lo: hang(g, CLOTH[6], .12, f(.12), Z[0], .92, [(0, -.65, .65), (1, -.64, .64)], two=False)
    if g.hi: [peg(g, x, f(x)+.006, Z[1]) for x in (-.745, -.37, .01, .345, .47, .79)]; sheet(g, CLOTH[6], .12, f(.12), Z[0], 1.30, .92, 0); [sock(g, CLOTH[4], -.72+.07*i, f(-.7), Z[0], (1, -1)[i % 2]) for i in range(2)]
@mod('laundry_rack', kind='balcony', tags=['laundry', 'balcony_item'], origin='floor', dist=.8)
def laundry_rack(g):
    m = M(SATIN, '#b9b9b4', var=.02); y = .92; z0, z1 = .53, 1.07; W = .55; r = .008 if g.hi else .012
    for x in (-W, W): g.rod(m, (x, y, z0), (x, y, z1), r, 5); g.rod(m, (x-.012, 0, z0-.05), (x-.012, y, z1-.1), r, 5); g.rod(m, (x+.012, 0, z1+.05), (x+.012, y, z0+.1), r, 5)
    for z in (z0, z1): g.rod(m, (-W, y, z), (W, y, z), r, 5)
    if g.hi: [g.rod(m, (-W, y, z0+.54*i/8), (W, y, z0+.54*i/8), .0024, 3) for i in range(1, 8)]; [g.rod(m, (-W, .30, z), (W, .30, z), .006, 5) for z in (.69, .91)]; [g.box(PLASTIC_K, x+dx-.012, 0, z-.012, x+dx+.012, .025, z+.012, .003, 'y') for x in (-W, W) for dx, z in ((-.012, z0-.046), (.012, z1+.046))]
    towel(g, CLOTH[3], -.28, y+.008, z1+.004, .44, .50); tee(g, CLOTH[5], .27, y+.008, z1+.002, .36, .52)
    if g.lo: pane(g, CLOTH[1].k(.9), -.40, y-.46, .40, y, z0+.27); g.box(m, -W, .295, .90, W, .309, .912, 0, 'zyxX')
    if g.hi: towel(g, CLOTH[1], .0, y+.006, z0+.27, .80, .46, .9); [sock(g, CLOTH[(6, 4, 0, 7)[i]], -.36+.09*i, y+.002, z0+.405, (1, -1)[i % 2]) for i in range(4)]
def pot(g, x, z, r, h, y=0., m=None, n=11):
    m = m or TERRA; g.lathe(m, x, y, z, [(r*.68, 0), (r*.92, h*.78), (r*1.04, h*.80), (r*1.04, h), (r*.90, h), (r*.88, h*.92)] if g.hi else [(r*.7, 0), (r, h)], n if g.hi else 6, crease=30); g.poly(SOIL, [(x+r*.90*cos(q), y+h*.925, z-r*.90*sin(q)) for q in np.arange(8 if g.hi else 6)*2*pi/(8 if g.hi else 6)], (0, 1, 0)); g.hi and g.lathe(m.k(.9), x, y, z, [(r*.70, 0), (r*.92, .022), (r*.88, .022)], n, crease=30)
def bush(g, x, y, z, r, h, mats=None, size=.09, cov=.9, **o):
    """round foliage standing in a pot: y = lower end"""
    foliage(g, x, y+h*.5, z, r, h*.5, r, mats or LEAF[:2], size, cov, low=y-.02, **o)
def strap(g, x, y, z, L, a, w, m, up=1.45, sq=.62, tone=None):
    """one long arching leaf (dracaena, banana, agave), both sides"""
    dx, dz = cos(a), sin(a)*sq; P = [(x+dx*.02, y, z+dz*.02), (x+dx*L*.24, y+L*up*.62, z+dz*L*.24), (x+dx*L*.58, y+L*up*.95, z+dz*L*.58), (x+dx*L*.95, y+L*up*.80, z+dz*L*.95)] if g.hi else [(x, y, z), (x+dx*L*.4, y+L*up*.85, z+dz*L*.4), (x+dx*L*.95, y+L*up*.8, z+dz*L*.95)]; W = [w*.35, w, w*.86, w*.06] if g.hi else [w*.5, w*1.3, .01]; s = np.array([-dz, 0, dx])/(hypot(dx, dz) or 1)
    V, C = [], []
    for j, (p, ww) in enumerate(zip(P, W)): p = np.array(p); V += [p-s*ww+[0, ww*.35, 0], p, p+s*ww+[0, ww*.35, 0]]; C += [1.06, .80, 1.06]
    n = len(P); T = [t for j in range(n-1) for i in (0, 1) for t in ((3*j+i, 3*j+i+1, 3*j+i+4), (3*j+i, 3*j+i+4, 3*j+i+3))]; N = [unit((-dx*.8*j/n+(i-1)*-s[0]*.5, .8, -dz*.8*j/n+(i-1)*-s[2]*.5)) for j in range(n) for i in range(3)]; k = 1+g.j(m.var) if tone is None else tone; g.mesh(m, V, N, T, k, C); g.hi and g.mesh(m.k(.82), V, -np.array(N), [t[::-1] for t in T], k, C)
@mod('plants_a', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_a(g):       # three pots: herbs, a succulent, a small ficus
    pot(g, -.42, .24, .14, .25); bush(g, -.42, .22, .24, .185, .33, [LEAF[1], LEAF_OLIVE, LEAF[3]], .072, .62, up=.7, droop=-.4, wide=.42)
    pot(g, .0, .21, .115, .19, m=TERRA_D); [strap(g, .0, .17, .21, .19+g.j(.03), 2*pi*i/9+g.j(.2), .016, M(MATT, '#7f8f6d', var=.08, dust=.1, occ=.5), 1.15, .9) for i in range(9 if g.hi else 4)]
    pot(g, .39, .27, .165, .29, m=M(MATT, '#a7a295', var=.03, dust=.3)); g.hi and [g.rod(TWIG, (.39+.02*i, .26, .27), (.39+.05*i, .62, .27+.03*i), .010, 4) for i in (-1, 1)]; bush(g, .39, .50, .27, .225, .52, [LEAF[2], LEAF[0], LEAF[4]], .108, .85)
@mod('plants_b', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_b(g):       # long trough with rosemary and geranium
    m = M(SATIN, '#8b8d88', var=.03, dust=.25); g.box(m, -.46, .015, .08, .46, .27, .34, .010, 'Y'); g.box(m, -.475, .25, .065, .475, .285, .355, .005, 'Y'); g.quad(SOIL, (-.465, .2775, .345), (.465, .2775, .345), (.465, .2775, .075), (-.465, .2775, .075)) 
    for x, h, l, z, c, k in ((-.30, .30, [LEAF_OLIVE, LEAF[1]], .078, .6, dict(up=.8, droop=-.5, wide=.38)), (-.01, .44, [LEAF[0], LEAF[2], LEAF[4]], .095, .8, {}), (.29, .27, [LEAF[1], LEAF[0]], .085, .8, dict(wide=.95))): bush(g, x, .27, .21, .178, h, l, z, c, bottom=-.55, **k)
    if g.hi:
        for _ in range(5): umbel(g, RED_GER, .29+g.j(.13), .565+g.j(.04), .24+g.j(.10))
def umbel(g, m, x, y, z, n=6, r=.026, size=.036):
    """head of a geranium: a little ball of petals"""
    g.leaves(m, [(x+r*sqrt(1-u*u)*cos(i*GOLD), y+r*u, z+r*sqrt(1-u*u)*sin(i*GOLD), sqrt(1-u*u)*cos(i*GOLD), u, sqrt(1-u*u)*sin(i*GOLD)) for i in range(n) for u in (1-1.5*(i+.5)/n,)], size, .3, .1, wide=1.05, fold=.12)
@mod('plants_c', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_c(g):       # strelitzia with broad leaves in a glazed pot
    pot(g, 0, .29, .195, .34, m=M(SATIN, '#66716f', var=.05, dust=.2)); k = 11 if g.hi else 5
    for i in range(k): u = i/k; paddle(g, [LEAF[2], LEAF[0], LEAF[4]][i % 3], g.j(.03), .30, .29+g.j(.03), i*GOLD+.4, .12+.42*u, .62-.26*u+g.j(.05), .46-.06*u, .085-.012*u, LEAF[0].k(1.1))
@mod('plants_d', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_d(g):       # climber on a trellis
    m = M(MATT, '#94908a', var=.04, dust=.3); g.box(m, -.41, 0, .055, .41, .25, .30, .010, 'zY'); g.quad(SOIL, (-.39, .235, .285), (.39, .235, .285), (.39, .235, .07), (-.39, .235, .07)); [g.box(WOOD_G, x-.010, .2, .045, x+.010, 1.80, .058, 0, 'yz') for x in np.linspace(-.37, .37, 5 if g.hi else 3)]; [g.box(WOOD_G, -.40, y-.010, .060, .40, y+.010, .073, 0, 'z' if g.hi else 'zxXyY') for y in (np.linspace(.40, 1.74, 6) if g.hi else (.5, 1.5))]
    g.hi and [g.tube(TWIG, [(a, .23, .17), (a*.7, .45, .10), (b, .85, .075), (c, 1.3, .07)], .008, 3) for a, b, c in ((-.12, -.2, -.05), (.05, .16, .2))]
    climber(g, [(-.06, .50, .24, .22, .11), (.10, .78, .26, .24, .12), (-.12, 1.02, .24, .24, .11), (.04, 1.30, .28, .23, .12), (-.10, 1.58, .22, .20, .10), (.17, 1.60, .15, .14, .08)] if g.hi else [(.02, .65, .30, .38, .12), (-.02, 1.30, .30, .42, .12)], size=.105, cov=.62, z0=.05)
@mod('balcony_set', kind='balcony', tags=['balcony_item'], origin='floor')
def balcony_set(g):      # folding metal table and two chairs
    m = M(SATIN, '#c3c0b6', var=.02, dust=.35); t = M(SATIN, '#8a8d8c', var=.03); g.lathe(m, 0, .70, .55, [(0, 0), (.285, 0), (.300, .006), (.300, .020), (.292, .026), (0, .026)] if g.hi else [(.30, .0), (.30, .026), (0, .026)], 20 if g.hi else 18, crease=30); g.rod(t, (0, .02, .55), (0, .70, .55), .020, 6)
    if g.hi: [g.tube(t, fillet([(0, .16, .55), (.12*cos(a), .06, .55+.12*sin(a)), (.27*cos(a), .012, .55+.27*sin(a))], .08, 1), .011, 5, True) for a in (.5, 2.6, 4.7)]; g.lathe(M(MATT, '#8f8a7e', var=.05), .07, .726, .60, [(.032, 0), (.040, .045), (.036, .045), (0, .012)], 9, crease=40); g.lathe(M(SATIN, '#a9b0ac', var=.05), -.10, .726, .50, [(.026, 0), (.030, .085), (.027, .085), (0, .01)], 8, crease=40)
    for s, a in ((-1, .35), (1, -.5)):
        with g.at(s*.62, 0, .55, ry=a+(-pi/2 if s > 0 else pi/2)):
            c = M(SATIN, '#b9b5a8', var=.03, dust=.3); r = .010
            if g.lo: g.box(c, -.20, .425, -.20, .20, .445, .20, 0, 'z'); [g.quad(c, (-.18, y, -.215-(y-.45)*.21), (.18, y, -.215-(y-.45)*.21), (.18, y+.066, -.228-(y-.45)*.21), (-.18, y+.066, -.228-(y-.45)*.21), two=True) for y in (.54, .66, .78)]; [g.box(c, x-.012, .43, -.29, x+.012, .86, -.265, 0, 'yYz') for x in (-.18, .18)]; [g.box(c, x-.012, 0, z-.012, x+.012, .425, z+.012, 0, 'yYz') for x in (-.18, .18) for z in (.17, -.19)]; continue
            [g.box(c, -.205+.082*i, .432, -.20, -.205+.082*i+.072, .446, .205, .003, 'y') for i in range(5)]; [g.bar(c, (-.20, .423, z), (.20, .423, z), .020, .016) for z in (-.16, .17)]
            for x in (-.19, .19): g.tube(c, fillet([(x*1.05, 0, .23), (x, .42, .185), (x, .425, -.10)], .04, 1), r, 5); g.tube(c, [(x*1.05, 0, -.27), (x, .43, -.195), (x*.95, .86, -.285)], r, 5); g.box(PLASTIC_K, x*1.05-.014, 0, -.284, x*1.05+.014, .02, -.256, .003, 'y')
            for y in (.54, .66, .78): z = -.205-(y-.45)*.21; g.sweep(c, chamfer(-.004, y, .004, y+.062, 0), [(.185, z-.0), (.09, z-.022), (-.09, z-.022), (-.185, z)][::-1], caps=(0, 0))
@mod('bike_hung', tags=['balcony_item', 'bike'], origin='part', dist=.8)
def bike_hung(g):      # city bicycle on two wall hooks; the frame hangs 0.3 m in front of the wall
    m = M(SATIN, '#5b6f78', t=2, var=0, dust=.3); z = .30; R = .335; A, C, B = (-.515, .345), (.515, .345), (-.095, .285); S, H, F = (-.240, .765), (.302, .795), (.347, .665); K = M(SATIN, '#8d8f8f', var=.03); q = lambda p, d=0.: (*p, z+d)
    for x, y in (A, C):
        if g.lo: hoop(g, RUBBER, x, y, z, R-.012, .034, 11); continue
        n = 22; g.tube(RUBBER, [(x+(R-.014)*cos(2*pi*i/n), y+(R-.014)*sin(2*pi*i/n), z) for i in range(n)], .0165, 4, closed=True); hoop(g, K, x, y, z+.009, R-.040, .024, n); hoop(g, K.k(.6), x, y, z-.004, R-.040, .024, n)
        for i in range(14): a = 2*pi*i/14+.1; o = (.35, -.35)[i % 2]; p0, p1 = (x+.018*cos(a+o), y+.018*sin(a+o)), (x+(R-.05)*cos(a), y+(R-.05)*sin(a)); d = unit((p1[1]-p0[1], p0[0]-p1[0]))*.0012; g.quad(K, (p0[0]+d[0], p0[1]+d[1], z+.02), (p1[0]+d[0], p1[1]+d[1], z+.002), (p1[0]-d[0], p1[1]-d[1], z+.002), (p0[0]-d[0], p0[1]-d[1], z+.02), n=(0, 0, 1))
        g.lathe(K.k(.8), x, y, z-.05, [(.0, 0), (.012, 0), (.012, .022), (.021, .026), (.021, .074), (.012, .078), (.012, .10), (0, .10)], 7, 'z', crease=40)
    k = (lambda n: n) if g.hi else (lambda n: 3)
    for a, b, r in ((B, S, .0145), ((S[0]+.012, S[1]-.035), (H[0]+.004, H[1]-.016), .0135), (B, (F[0]-.006, F[1]+.022), .0165)): g.rod(m, q(a), q(b), r if g.hi else r*1.2, k(7))
    if g.lo: g.rod(m, q(B), q(A), .012, 3); g.rod(m, q((S[0]+.01, S[1]-.04)), q(A), .010, 3); g.rod(m, q(F), q(C), .014, 3); g.box(RUBBER, S[0]-.15, S[1]+.13, z-.07, S[0]+.12, S[1]+.165, z+.07, 0, 'z'); return
    g.rod(m, q((H[0]-.006, H[1]+.018)), q((F[0]+.006, F[1]-.018)), .0185, 8, True)
    for e in (-1, 1): g.tube(m, [q(B, e*.022), q((B[0]-.10, B[1]+.014), e*.036), q(A, e*.052)], .0085, 5); g.tube(m, [q((S[0]+.008, S[1]-.030), e*.014), q((S[0]-.05, S[1]-.11), e*.034), q(A, e*.052)], .007, 5); g.tube(m, [q(F, e*.018), q((F[0]+.028, F[1]-.06), e*.040), q((C[0]-.045, C[1]+.12), e*.048), q(C, e*.050)], [.013, .0125, .010, .008], 5)
    g.rod(K, q(S), q((S[0]-.034, S[1]+.135)), .0125, 7); g.mesh(RUBBER, *(lambda P: ([(S[0]+x, S[1]+y, z+w) for x, y, w in P], [unit(v) for v in ((-1, .5, 1), (-1, .5, -1), (0, .7, 1), (0, .7, -1), (0, 1, .5), (0, 1, -.5), (.4, .5, 1), (.4, .5, -1), (0, -1, 0), (0, -1, 0))], [(0, 2, 4), (0, 4, 5), (0, 5, 1), (1, 5, 3), (2, 6, 4), (4, 6, 7), (4, 7, 5), (5, 7, 3), (2, 0, 8), (0, 1, 8), (1, 3, 9), (8, 1, 9), (2, 8, 6), (8, 9, 6), (9, 7, 6), (9, 3, 7)]))([(-.155, .165, .062), (-.155, .165, -.062), (-.07, .125, .072), (-.07, .125, -.072), (-.06, .158, .030), (-.06, .158, -.030), (.115, .150, .014), (.115, .150, -.014), (-.10, .112, .03), (-.10, .112, -.03)]))
    g.tube(K, [q((H[0]-.006, H[1]+.018)), q((H[0]-.022, H[1]+.075)), q((H[0]+.045, H[1]+.088))], .0115, 6); hb = (H[0]+.045, H[1]+.088); g.tube(K, [(hb[0]-.075, hb[1]+.012, z-.275), (hb[0]-.03, hb[1]+.010, z-.10), (*hb, z), (hb[0]-.03, hb[1]+.010, z+.10), (hb[0]-.075, hb[1]+.012, z+.275)], .011, 6); [g.rod(RUBBER, (hb[0]-.050-.0, hb[1]+.011, z+s*.170), (hb[0]-.078, hb[1]+.012, z+s*.285), .0155, 6, True) for s in (-1, 1)]; [g.tube(K, [(hb[0]-.02, hb[1]+.0, z+s*.15), (hb[0]+.035, hb[1]-.012, z+s*.19), (hb[0]-.015, hb[1]-.016, z+s*.265)], .0045, 3) for s in (-1, 1)]
    g.lathe(K.k(.7), *B, z+.030, [(.0, -.006), (.080, -.006), (.086, 0), (.080, .003), (.060, .003), (.058, -.002), (0, -.002)], 14, 'z', crease=30); g.lathe(K.k(.6), *A, z+.028, [(0, 0), (.036, 0), (.036, .010), (0, .012)], 9, 'z', crease=30); g.lathe(K.k(.6), *B, z-.06, [(.0, 0), (.020, 0), (.020, .12), (0, .12)], 7, 'z', crease=30)
    [g.quad(M(MATT, '#3d3b38', dust=.1), *(lambda a, b: [(a[0], a[1]-w, z+.033), (b[0], b[1]-w, z+.033), (b[0], b[1]+w, z+.033), (a[0], a[1]+w, z+.033)])((A[0], A[1]+s*.036), (B[0], B[1]+s*.084)), n=(0, 0, 1)) for s in (-1, 1) for w in (.0035,)]
    for s, a in ((1, -.55), (-1, -.55+pi)): px, py = B[0]+.17*cos(a), B[1]+.17*sin(a); g.bar(K, (*B, z+s*.052), (px, py, z+s*.066), .024, .012, up=(0, 0, 1)); g.box(RUBBER, px-.040, py-.012, z+(.072 if s > 0 else -.150), px+.040, py+.012, z+(.150 if s > 0 else -.072), .004)
    for x in (S[0]+.14, H[0]-.10): y = S[1]-.035+(x-S[0]-.012)*(H[1]-S[1]+.019)/(H[0]-S[0]-.008); g.box(GALV_D, x-.022, y-.11, 0, x+.022, y+.03, .005, .001, 'z'); g.tube(RUBBER, fillet([(x, y-.07, .004), (x, y-.030, z-.03), (x, y-.030, z+.035), (x, y+.03, z+.045)], .02, 1), .009, 5, True)
@mod('camera_dome', tags=['small'], origin='part')
def camera_dome(g):
    m = M(SATIN, '#c4c1b6', var=.02, dust=.3); z = .165; g.box(m, -.055, .03, 0, .055, .15, .016, .003, 'z')
    if g.lo: g.box(m, -.055, .035, z-.055, .055, .115, z+.055, 0, 'y'); g.quad(M(SATIN, '#1b1e21', var=0), (-.045, .034, z-.045), (.045, .034, z-.045), (.045, .034, z+.045), (-.045, .034, z+.045)); return
    g.tube(m, fillet([(0, .10, .014), (0, .135, .10), (0, .135, z), (0, .095, z)], .035, 2), .016, 7); g.lathe(m, 0, .035, z, [(.052, 0), (.062, .004), (.062, .040), (.048, .058), (.020, .066)], 14, crease=50); g.lathe(M(SATIN, '#15181b', var=0, dust=.05), 0, .037, z, [(0, -.046), (.026, -.040), (.044, -.022), (.051, 0)], 12, crease=80); g.lathe(m.k(.8), 0, .035, z, [(.050, .001), (.062, 0)][::-1], 14); [g.lathe(GALV_D, sx*.040, y, .016, [(.007, 0), (.005, .004), (0, .005)], 6, 'z') for sx in (-1, 1) for y in (.045, .135)]
    g.tube(CABLE_W, fillet([(.03, .15, .008), (.03, .24, .008), (.03, .30, -.002)], .02, 1), .004, 3)
@mod('wall_lamp', tags=['lamp', 'small'], origin='part')
def wall_lamp(g):      # round bulkhead lamp with an opal cover
    c = M(SATIN, '#a5a5a0', var=.02, dust=.3)
    if g.lo: g.lathe(LAMP_W, 0, .115, 0, [(.112, 0), (.10, .055), (0, .085)], 10, 'z', crease=80); return
    g.lathe(c, 0, .115, 0, [(.118, 0), (.118, .018), (.112, .026), (.100, .029)], 18, 'z', crease=35); g.lathe(LAMP_W, 0, .115, .020, [(.100, .004), (.097, .030), (.078, .055), (.042, .071), (0, .076)], 16, 'z', crease=80); [g.box(c, .115*cos(a)*.93-.009, .115+.115*sin(a)*.93-.007, .024, .115*cos(a)*.93+.009, .115+.115*sin(a)*.93+.007, .036, .002, 'z') for a in (pi/2, pi/2+2*pi/3, pi/2-2*pi/3)]; g.tube(CABLE_W, [(.02, .228, .006), (.02, .32, .006), (.018, .42, -.003)], .005, 4)
@mod('number_plate', tags=['small', 'number'], origin='part', face=[-.16, .01, .16, .23, .0085])
def number_plate(g):      # blue enamel; the number is painted by the game on the flat face
    w = M(SATIN, '#cfcdc4', var=0, dust=.15); g.box(w, -.172, 0, 0, .172, .24, .006, .0025, 'z'); g.quad(M(SATIN, '#2f4a70', var=0, dust=.05), (-.16, .012, .0085), (.16, .012, .0085), (.16, .228, .0085), (-.16, .228, .0085))
    if g.hi: [g.lathe(GALV_D, x, .12, .0062, [(.005, 0), (.0045, .002), (0, .003)], 6, 'z') for x in (-.166, .166)]
@mod('intercom', tags=['small', 'door_item'], origin='part')
def intercom(g):      # call panel in a frame with a little hood
    m = M(SATIN, '#a8aaa9', var=.01, dust=.12); g.box(m.k(.72), -.076, -.010, 0, .076, .350, .020, .003, 'z'); g.box(m, -.065, 0, .018, .065, .340, .026, .003, 'z')
    if g.hi:
        g.box(m.k(.72), -.082, .350, 0, .082, .358, .050, .002, 'z'); g.lathe(M(SATIN, '#0f1113', var=0, dust=0), .035, .300, .026, [(.016, 0), (.016, .0035), (.010, .0035), (0, .0025)], 10, 'z', crease=30); [g.quad(VOID, (-.048, .272+.010*i, .0285), (.004, .272+.010*i, .0285), (.004, .2765+.010*i, .0285), (-.048, .2765+.010*i, .0285)) for i in range(5)]
        for r in range(6):
            y = .030+r*.037
            for c in (-1, 1): g.box(INOX_S.k(1.1), c*.031-.024, y, .026, c*.031-.010, y+.016, .0305, .001, 'z'); g.quad(M(MATT, '#cfcabb', var=.10, dust=0), (c*.031-.005, y+.001, .0282), (c*.031+.026, y+.001, .0282), (c*.031+.026, y+.015, .0282), (c*.031-.005, y+.015, .0282))
OUT = lambda c, v=.02: M(SATIN, c, var=v, dust=.15)
def boxes(g, nx, ny, w=.26, h=.13, d=.16, m=None): letterboxes(g, 0, .010, 0, nx, ny, w, h, d, m or M(SATIN, '#aeaca2', var=.04, dust=.2), mk=OUT)
@mod('mailboxes', tags=['door_item'], origin='part')
def mailboxes(g): boxes(g, 3, 4); g.ext(M(SATIN, '#96958c', var=.02), [(.545, 0), (.545, .185), (.552, .192), (.585, .0)], -.415, .415, 'x', skip=(3,) if g.hi else ())
@mod('bougainvillea_wall', kind='front', tags=['plants', 'climber'], origin='ground', dist=.6)
def bougainvillea_wall(g):
    """climber that spreads from three stems into uneven cushions; the bracts sit in bunches near the light, not everywhere"""
    [g.tube(TWIG, fillet(p, .2, 2 if g.hi else 1), r, 5 if g.hi else 3) for p, r in (([(.10, 0, .13), (.05, .55, .10), (-.08, 1.05, .09), (-.25, 1.8, .06)], .024), ([(.12, 0, .16), (.16, .6, .11), (.42, 1.2, .08), (.6, 2.0, .05)], .019), ([(.05, 0, .11), (-.12, .5, .07), (-.45, 1.1, .05), (-.75, 1.7, .04)], .012))[:3 if g.hi else 1]]
    E = [(-.66, 2.44, .50, .42, .24, .55), (.02, 2.58, .52, .38, .30, .35), (.70, 2.38, .46, .44, .26, .8), (-.24, 2.02, .48, .38, .24, .9), (.44, 1.90, .40, .36, .20, .3), (-.86, 1.86, .30, .38, .16, .2), (-.02, 1.52, .28, .30, .13, .7), (.66, 1.46, .22, .28, .11, .5)]
    if g.lo:
        climber(g, [e[:5] for e in E], [LEAF[2].k(.74), LEAF[0].k(.74)], .115, .36, droop=.4); [g.leaves(BOUG[i % 3], [(e[0]+e[2]*q*cos(f), e[1]+e[3]*q*sin(f), .05+e[4]*sqrt(max(.03, 1-q*q)), .7*q*cos(f), .3, 1) for q, f in [(sqrt(g.r.uniform(.02, .95)), g.r.uniform(-.5, pi+.5)) for _ in range(round(9*e[5]*e[2]/.45))]], .135, .5, .1, wide=1.) for i, e in enumerate(E)]; return
    climber(g, [e[:5] for e in E], [LEAF[2], LEAF[0], LEAF[4]], .135, .62, droop=.4)
    for e in E:      # bunches of three-leaved bracts
        for i in range(round(9*e[5]*e[2]/.45)):
            q, f = sqrt(g.r.uniform(.02, .95)), g.r.uniform(-.5, pi+.5); px, py = e[0]+e[2]*q*cos(f), e[1]+e[3]*q*sin(f); pz = .03+e[4]*sqrt(max(.03, 1-q*q)); r = g.r.uniform(.05, .10); k = int(g.r.integers(6, 10)); P = [(px+r*sqrt((j+.5)/k)*cos(j*GOLD), py+r*sqrt((j+.5)/k)*sin(j*GOLD), pz+.045*(1-(j+.5)/k)+g.j(.012), .7*cos(j*GOLD), .25+.7*sin(j*GOLD), 1) for j in range(k)]; g.leaves(BOUG[int(g.r.integers(3))], P, .072, .6, .1, wide=.95, fold=.30, tone=.18)
