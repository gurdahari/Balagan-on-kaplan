"""kit_clutter.py - what people hang on walls. Origin on the wall plane, x = middle, y = bottom of the part (coolers, boxes) or floor level (vertical runs, exactly 3.2 m, repeat in y)."""
from kit import *
from kit_mats import *
CASE = M(SATIN, '#d6d2c6', var=.0, dust=.30); CASE_Y = M(SATIN, '#cfc6ae', var=.0, dust=.30); CASE_G = M(SATIN, '#c5c6c1', var=.0, dust=.28); FOAM = M(MATT, '#cfcbc0', var=.03); FOAM_K = M(MATT, '#3b3c3e', var=.05); FIN = M(SATIN, '#5d6162', var=0, dust=.05)
def disc(x, y, r, n, e=.5): return [(x+r*cos(2*pi*(i+e)/n), y+r*sin(2*pi*(i+e)/n)) for i in range(n)]
def hoop(g, m, x, y, z, r, w=.0045, n=14, e=.5, tone=None):
    """flat ring facing out: wire of a guard"""
    A, B = disc(x, y, r-w/2, n, e), disc(x, y, r+w/2, n, e); g.mesh(m, [(*p, z) for p in A+B], (0, 0, 1), [t for i in range(n) for t in ((i, n+i, n+(i+1) % n), (i, n+(i+1) % n, (i+1) % n))], tone)
def spoke(g, m, x, y, z, a, r0, r1, w=.0045, tone=None): c, s = cos(a), sin(a); g.quad(m, *[(x+q*c-e*s, y+q*s+e*c, z) for q, e in ((r0, -w/2), (r1, -w/2), (r1, w/2), (r0, w/2))], n=(0, 0, 1), tone=tone)
def fan(g, x, y, z, r, m=CASE, n=14, deep=.055, style=0, hub=PLASTIC_K, wall=True):
    """what one sees in the round opening of a cooler: dark drum, blades, guard. z = front face"""
    if g.lo: g.poly(VOID.k(2.2), [(*p, z+.0025) for p in disc(x, y, r*.96, 8)], (0, 0, 1)); return
    g.poly(VOID, [(*p, z-deep) for p in disc(x, y, r, n)], (0, 0, 1))
    if wall: P = disc(x, y, r, n); [g.quad(FIN.k(.8), (*P[(i+1) % n], z), (*P[i], z), (*P[i], z-deep), (*P[(i+1) % n], z-deep), n=(x-P[i][0]-.0, y-P[i][1], .0), tone=1) for i in range(n)]
    bl = M(SATIN, '#5b6166', var=0, dust=.0); a0 = g.r.uniform(0, 2)
    for i in range(3):
        a = 2*pi*i/3+a0; g.poly(bl, [(x+r*q*cos(a+da), y+r*q*sin(a+da), z-deep+.008+dz) for q, da, dz in ((.18, -.30, .0), (.90, -.48, .002), (.96, .0, .016), (.92, .32, .024), (.20, .35, .018))], tone=.8+.1*i)
    g.cyl(bl.k(.7), x, y, z-deep, r*.21, deep*.7, 8, 0, 'z'); G_ = m.k(.90)
    if style == 0:
        for q in (.38, .56, .74, .92): hoop(g, G_, x, y, z+.0035, r*q, .0050, n)
        for i in range(8): spoke(g, G_, x, y, z+.0055, pi/4*i+.2, r*.18, r*1.04, .0050)
    else:       # guard of level wires with two rings
        for i in range(-5, 6): q = i/5.6; w = sqrt(1-q*q)*r*1.02; g.quad(G_, (x-w, y+q*r-.0024, z+.0035), (x+w, y+q*r-.0024, z+.0035), (x+w, y+q*r+.0024, z+.0035), (x-w, y+q*r+.0024, z+.0035))
        hoop(g, G_, x, y, z+.0055, r*.60, .006, n); [spoke(g, G_, x, y, z+.0055, pi/2*i, r*.15, r*1.04, .007) for i in range(4)]
    g.poly(G_, [(*p, z+.0078) for p in disc(x, y, r*.20, 8)], (0, 0, 1))
def split_unit(g, w=.80, h=.56, d=.285, z0=.09, m=CASE, side=1, style=0, n=14, feet=True, back=False):
    """outdoor unit standing on y = 0, back at z0. side = where the pipes leave (+1 right)"""
    zf = z0+d; r = h*.395; cx, cy = -side*(w/2-r-.045), h*.515; lid = .026; W = w/2
    if g.lo: g.box(m, -W, .0, z0, W, h, zf, 0, 'z' if not back else '', tone=1); fan(g, cx, cy, zf, r, m); return
    f = lambda px, py: 1-.10*max(0, 1-py/(h*.35))
    g.box(m, -W, .018, z0, W, h-lid, zf-.014, 0, 'ZY' if back else 'zZY', tone=1)
    g.plate(m, Polygon([(-W, .018), (W, .018), (W, h-lid), (-W, h-lid)]).difference(Polygon(disc(cx, cy, r, n))), zf-.014, zf, .009, col=f, tone=1)
    g.box(m, -W-.004, h-lid, z0-.0, W+.004, h, zf+.005, .006, 'z' if not back else '', tone=1.02); fan(g, cx, cy, zf, r, m, n, .055, style)
    sx = side*(w*.5-.235); g.box(m.k(.62), sx-.0016, .03, zf, sx+.0016, h-lid-.004, zf+.0022, 0, 'zyYxX')                      # seam of the service panel
    g.box(m.k(.96), side*W-side*.165-.060, h*.60, zf, side*W-side*.165+.060, h*.60+.075, zf+.0035, .002, 'z')                     # blank type plate and handle
    g.quad(M(SATIN, '#8d938f', var=0, dust=0), (side*W-side*.165-.050, h*.60+.012, zf+.0056), (side*W-side*.165+.050, h*.60+.012, zf+.0056), (side*W-side*.165+.050, h*.60+.063, zf+.0056), (side*W-side*.165-.050, h*.60+.063, zf+.0056))
    q = -side*(W+.0022); a = (z0+.03, zf-.05); P = [(q, .055, a[0]), (q, .055, a[1]), (q, h-.06, a[1]), (q, h-.06, a[0])]; g.quad(FIN, *(P if side > 0 else P[::-1])); [g.box(m.k(.9), min(q, q-side*.003), y, a[0], max(q, q-side*.003), y+.006, a[1], 0, ('zZyY'+('X' if side > 0 else 'x'))) for y in np.linspace(.12, h-.13, 5)]    # coil with wires
    g.box(m.k(.93), min(side*W, side*(W+.030)), .060, z0+.05, max(side*W, side*(W+.030)), .235, z0+.185, .008, 'x' if side > 0 else 'X')     # valve cover
    if feet: [g.box(GALV_D, x-.022, .0, z0-.012, x+.022, .020, zf+.020, 0, 'Yz') for x in (-W+.13, W-.13)]
def bracket(g, x, z1=.40, y=0., m=GALV, rub=True):
    """arm, wall plate, brace, bolts; the unit stands on y"""
    y -= .022 if rub else 0
    if g.lo: g.box(m, x-.016, y-.034, 0, x+.016, y, z1, 0, 'zxY'); g.bar(m, (x, y-.285, .012), (x, y-.036, z1-.06), .020, .012, caps=False); return
    g.box(m, x-.017, y-.032, 0, x+.017, y, z1, .003, 'z'); g.box(m, x-.0185, y-.325, 0, x+.0185, y-.030, .0065, 0, 'zY'); g.bar(m, (x, y-.288, .012), (x, y-.036, z1-.07), .024, .006, caps=False, up=(1, 0, 0) if False else (0, 1, 0)); [g.cyl(RUST if q < -.2 else GALV_D, x, y+q, .0065, .0095, .008, 6, axis='z') for q in (-.265, -.085)]
    rub and [g.box(RUBBER, x-.028, y, z, x+.028, y+.022, z+.055, 0, 'yY') for z in (.10, z1-.11)]
def duct(g, x, y0, y1, w=.068, d=.050, m=PVC_W, cap=True):
    """white plastic channel that hides the copper pipes, with its wall cap"""
    g.box(m, x-w/2, y0, 0, x+w/2, y1, d, .007, 'z'); 
    if g.hi: g.box(m.k(.80), x-w/2-.0015, y0+.55*(y1-y0)-.0015, 0, x+w/2+.0015, y0+.55*(y1-y0)+.0015, d+.0022, 0, 'zyY')
    if cap: g.box(m, x-w/2-.012, y1-.010, 0, x+w/2+.012, y1+.095, d+.010, .010, 'z')
def drip(g, x, y, z, xe, l=.42):
    """drain hose hanging free"""
    g.tube(M(MATT, '#b7b5aa', var=.03), fillet([(x, y, z), (x, y-.055, z), (xe, y-.12, .05), (xe+.01, y-l, .018)], .05, 2), .0085, 5)
@mod('ac_split_a', tags=['ac'], origin='part')
def ac_split_a(g):
    y = .33; m = CASE
    with g.at(0, y, 0):
        with g.at(0, 0, 0, rz=rad(-.35)): split_unit(g, .80, .555, .285, .10, m, 1)
        [bracket(g, x, .43) for x in (-.27, .27)]
        if g.hi:
            for i, (yy, r, mm) in enumerate(((.115, .0165, FOAM), (.165, .0125, FOAM), (.205, .006, CABLE))): g.tube(mm, fillet([(.425, yy, .19), (.485, yy-.004, .185), (.512+.012*i-.012, yy+.02, .10), (.515+.012*i-.012, yy+.10, .028)], .045, 3), r, 5 if i < 2 else 4)
            drip(g, .12, .0, .24, .33)
        duct(g, .515, .215, 1.05)
@mod('ac_split_b', tags=['ac'], origin='part')
def ac_split_b(g):
    y = .33; m = CASE_Y
    with g.at(0, y, 0):
        with g.at(0, 0, 0, rz=rad(.55), ry=rad(-.6)): split_unit(g, .87, .64, .31, .095, m, -1, 1)
        [bracket(g, x, .45, m=GALV_D) for x in (-.30, .30)]
        if g.hi:       # no channel: the wrapped pipes run bare over the plaster, held by clips
            for i, (r, mm) in enumerate(((.0185, FOAM), (.0135, FOAM.k(.86)), (.0055, CABLE))): o = .031*i; g.tube(mm, fillet([(-.455, .13+.045*i, .19), (-.520, .125+.045*i, .18), (-.545-o, .17, .07), (-.548-o, .34, r+.006), (-.540-o, .80+.01*i, r+.004), (-.552-o, 1.12, r+.004), (-.552-o, 1.16, -.01)], .05, 2), r, 5 if i < 2 else 4)
            [g.box(GALV_D, -.640, q, 0, -.520, q+.016, .046, .002, 'z') for q in (.52, .92)]; g.cyl(PVC_W, -.583, 1.155, 0, .075, .012, 10, .004, 'z'); drip(g, -.2, .0, .26, -.36, .50)
        else: g.box(FOAM, -.60, .15, 0, -.53, 1.16, .035, 0, 'zyY')
@mod('ac_window', tags=['ac'], origin='part')
def ac_window(g):      # old window unit on an angle-iron shelf
    m = CASE_Y; w, h, d, y = .66, .42, .44, .30
    with g.at(0, y, 0):
        if g.lo: g.box(m, -w/2, 0, 0, w/2, h, d, 0, 'z', tone=.9); g.quad(FIN, (-w/2+.04, .04, d+.003), (w/2-.04, .04, d+.003), (w/2-.04, h-.05, d+.003), (-w/2+.04, h-.05, d+.003))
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
            [bracket(g, x, .43) for x in (-.27, .27)]; g.hi and [g.tube(FOAM, fillet([(w/2+.02, yy, .19), (.475-dx, yy, .18), (.512-dx, yy+.05, .05)], .04, 2), r, 5) for yy, r in ((.115, .0165), (.165, .0125))]; g.hi and i != 1 and drip(g, .1, 0, .24, .30, .34)
    duct(g, .535, .40, 2.72, .115, .062)
def clip(g, m, x, y, r, z): g.box(m, x-r-.018, y-.012, 0, x+r+.018, y+.012, .005, 0, 'z'); g.tube(m, [(x+(r+.003)*cos(a), y, z+(r+.003)*sin(a)) for a in np.linspace(-.3, pi+.3, 7)], .006, 4)
@mod('pipe_drain', tags=['run'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def pipe_drain(g):
    r, z = .055, .075; g.tube(PVC_G, [(0, 0, z), (0, 3.2, z)], r, 12)
    if g.hi:
        for y in (.35, 1.95): g.cyl(PVC_G.k(.95), 0, y, z, r+.007, .07, 12, .004, bottom=True); 
        for y in (.9, 2.6): clip(g, GALV, 0, y, r, z)
        g.tube(PVC_G, fillet([(.42, .62, .0), (.42, .62, .072), (.10, .50, z), (0, .44, z)], .05, 3), .030, 8); g.cyl(PVC_G.k(.9), .42, .62, 0, .05, .008, 10, axis='z')
@mod('pipe_gas', tags=['run'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def pipe_gas(g):
    m = M(SATIN, '#b89f5a', var=.03); g.tube(m, [(0, 0, .035), (0, 3.2, .035)], .0135, 6)
    if g.hi:
        for y in (.5, 1.6, 2.7): clip(g, GALV, 0, y, .0135, .035)
        g.tube(m, [(0, 1.1, .035), (.22, 1.1, .035), (.22, 1.1, .0)], .011, 6); g.cyl(m, 0, 1.075, .035, .021, .05, 8, .003, bottom=True); g.bar(M(SATIN, '#a93a2c'), (.09, 1.125, .035), (.15, 1.125, .035), .010, .008); g.cyl(BRASS, .10, 1.1, .02, .016, .03, 8, axis='z')
@mod('pipe_bundle', tags=['run'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def pipe_bundle(g):
    g.tube(PVC_G, [(-.13, 0, .075), (-.13, 3.2, .075)], .055, 10); g.tube(GALV_D, [(.0, 0, .04), (.0, 3.2, .04)], .022, 6); g.tube(PVC_W, [(.06, 0, .03), (.06, 3.2, .03)], .014, 5); g.hi and g.tube(CABLE, [(.11, 0, .01), (.107, .8, .012), (.113, 1.9, .010), (.11, 3.2, .01)], .007, 4)
    if g.hi:
        for y in (.7, 2.3): g.cyl(PVC_G, -.13, y+.5, .075, .062, .07, 10, .004, bottom=True); clip(g, GALV, -.13, y, .055, .075); g.box(GALV, -.035, y-.01, 0, .09, y+.01, .068, 0, 'z') if False else clip(g, GALV, .0, y, .022, .04)
@mod('cable_run', tags=['run', 'cable'], origin='floor', ghost=[(0, 3.2, 0), (0, -3.2, 0)], run=3.2)
def cable_run(g):
    n = 7 if g.hi else 1
    for i, (x, r) in enumerate(((0, .008), (.022, .006), (-.026, .005))): g.tube(CABLE if i < 2 else CABLE_W, [(x+(0 if k in (0, n) else g.j(.010)), 3.2*k/n, r+.002+(0 if k in (0, n) else abs(g.j(.006)))) for k in range(n+1)], r, 4)
    if g.hi: [g.box(CABLE_W, -.036, y, 0, .034, y+.014, .019, .002, 'z') for y in (.45, 1.5, 2.6)]
@mod('cable_box', tags=['cable'], origin='part')
def cable_box(g):
    g.box(PVC_W.k(.95), -.11, 0, 0, .11, .30, .085, .008, 'z')
    if g.hi: g.box(PVC_W.k(.9), -.10, .012, .08, .10, .288, .092, .004, 'z'); g.cyl(DARK, .07, .15, .091, .008, .004, 8, axis='z'); [g.tube(CABLE, fillet([(x, .005, .04), (x, -.08-.03*i, .04), (x-.02+.02*i, -.22, .012)], .03, 2), .006, 4) for i, x in enumerate((-.07, -.03, .03, .06))]
@mod('meter_box', tags=['service'], origin='part')
def meter_box(g):
    m = M(SATIN, '#b9b8ae', var=.02); g.box(m, -.34, 0, 0, .34, .72, .17, .010, 'z')
    if g.hi:
        for s in (-1, 1): g.box(m.k(.96), s*.168-.158, .02, .165, s*.168+.158, .70, .182, .004, 'z'); g.box(GLASS_D, s*.168-.09, .42, .18, s*.168+.09, .60, .1845, 0, 'z'); g.box(DARK, s*.02-.006, .33, .18, s*.02+.006, .39, .192, .002, 'z')
    g.tube(GALV_D, [(-.2, -.45, .06), (-.2, .01, .06)], .025, 6); g.tube(GALV_D, [(.1, -.45, .05), (.1, .01, .05)], .018, 6)
@mod('electric_cabinet', kind='front', tags=['service'], origin='ground')
def electric_cabinet(g):
    m = M(SATIN, '#b9b39d', var=.02); g.box(CONC, -.47, 0, 0, .47, .12, .36, .01, 'z'); g.box(m, -.45, .12, .0, .45, 1.45, .34, .010, 'z'); g.box(m, -.475, 1.44, 0, .475, 1.485, .375, .008, 'z')
    if g.hi:
        for s in (-1, 1): g.box(m.k(.97), s*.222-.212, .15, .335, s*.222+.212, 1.42, .353, .004, 'z'); [g.box(DARK, s*.222-.13, y, .352, s*.222+.13, y+.012, .3555, 0, 'zxX') for y in list(np.arange(.24, .40, .032))+list(np.arange(1.20, 1.36, .032))]
        g.box(PLASTIC_K, .02, .74, .35, .045, .88, .372, .004, 'z'); g.plate(M(SATIN, '#d3a92f', var=.02), Polygon([(-.30, .80), (-.14, .80), (-.22, .94)]), .351, .3565)
@mod('gas_tanks', kind='front', tags=['service'], origin='ground')
def gas_tanks(g):
    m = M(SATIN, '#a9aaa6', var=.03); g.box(CONC, -.52, 0, 0, .52, .07, .55, .008, 'z')
    for x in (-.215, .215):
        g.lathe(m, x, .07, .29, [(.15, 0), (.165, .02), (.165, .05), (.185, .07), (.185, 1.02), (.165, 1.10), (.10, 1.15), (.05, 1.16)] if g.hi else [(.18, 0), (.185, 1.0), (.10, 1.14), (0, 1.16)], 14, crease=50); g.lathe(m.k(.9), x, 1.19, .29, [(.09, 0), (.092, .16)], 12)
        if g.hi: g.cyl(BRASS, x, 1.20, .29, .018, .08, 6); g.tube(RUBBER, fillet([(x, 1.27, .29), (x*.5, 1.42, .22), (0, 1.45, .03)], .06, 2), .009, 5); g.cyl(m.k(.8), x, .55, .29, .187, .012, 14, bottom=True)
    c = M(SATIN, '#8d8f8c', t=2)
    for x in (-.50, .50): g.box(c, x-.015, .07, .52, x+.015, 1.62, .55, 0, 'yY'); g.box(c, x-.015, .07, .0, x+.015, 1.62, .02, 0, 'yYz')
    for y in (.16, .85, 1.60): g.box(c, -.50, y, .525, .50, y+.025, .545, 0, 'xX'); [g.box(c, s*.50-.010, y, .02, s*.50+.010, y+.025, .53, 0, 'zZ') for s in (-1, 1)]
    k = 14 if g.hi else 5; r = .005 if g.hi else .009; [g.box(c, -.5+1.0*i/k-r, .16, .53, -.5+1.0*i/k+r, 1.60, .54, 0, 'yYz') for i in range(1, k)]; [g.box(c, s*.5-r, .16, .55*i/5-r, s*.5+r, 1.60, .55*i/5+r, 0, 'yY') for i in (range(1, 5) if g.hi else (2,)) for s in (-1, 1)]
def dish(g, x, y, z, R=.40, tilt=.62, yaw=.5, m=M(SATIN, '#c6c5be', var=.02)):
    with g.at(x, y, z, ry=yaw):
        with g.at(0, 0, 0, rx=-tilt):
            n = 3 if g.hi else 1; pr = [(R*i/n, .16*(i/n)**2) for i in range(n+1)]; g.lathe(m, 0, 0, 0, pr[::-1], 20, 'z', crease=60); g.lathe(m.k(.75), 0, 0, -.004, pr, 20, 'z', crease=60)
            if g.hi: g.tube(GALV, fillet([(0, -R*.95, .15), (0, -R*.8, .36), (0, -R*.22, .46)], .08, 2), .010, 5); g.cyl(PVC_W, 0, -R*.16, .40, .024, .10, 8, .004, 'z', bottom=True)
        g.tube(GALV, [(0, 0, -.02), (0, -.06, -.10)], .025, 6)
@mod('satdish', tags=['dish'], origin='part')
def satdish(g):
    g.box(GALV, -.05, .12, 0, .05, .34, .008, .002, 'z'); g.tube(GALV, fillet([(0, .23, .0), (0, .23, .20), (0, .52, .20)], .05, 3), .019, 7, caps=True); dish(g, 0, .50, .31)
    if g.hi: g.tube(CABLE, [(.02, .30, .20), (.03, .18, .10), (.05, .05, .012), (.05, -.25, .010)], .005, 4)
@mod('antenna', kind='wall', tags=['dish'], origin='part')
def antenna(g):
    m = GALV; g.box(m, -.04, .05, 0, .04, .13, .008, 0, 'z'); g.box(m, -.04, .55, 0, .04, .63, .008, 0, 'z'); [g.box(m, -.012, y, 0, .012, y+.02, .14, 0, 'z') for y in (.08, .58)]; g.rod(m, (0, 0, .15), (0, 2.1, .15), .016, 6, True); g.rod(m, (-.55, 1.95, .15), (.55, 2.0, .15), .009, 4, True)
    for i in range(9 if g.hi else 5): t = -.5+1.0*i/(8 if g.hi else 4); L = .30-.10*i/(8 if g.hi else 4); g.rod(m, (t, 1.975+t*.045, .15-L), (t, 1.975+t*.045, .15+L), .004 if g.hi else .007, 3)
def peg(g, x, y, z): g.box(M(SATIN, ['#c9a24c', '#7391a6', '#b9b5a8'][int(g.r.integers(3))]), x-.005, y-.03, z-.007, x+.005, y+.012, z+.007, 0)
def garment(g, m, x, y, z, w, h, kind):
    if kind == 'shirt':
        g.cloth(m, x-w/2, x+w/2, y, h, z, 1.5, .012, 5, 3); [g.cloth(m, x+s*w/2-(.0 if s > 0 else .13), x+s*w/2+(.13 if s > 0 else .0), y-.01, h*.42, z+.004, .5, .008, 2, 2) for s in (-1, 1)]
    elif kind == 'pants': [g.cloth(m, x+s*w*.27-w*.23, x+s*w*.27+w*.23, y, h, z+.004*s, 1, .010, 3, 3) for s in (-1, 1)]; g.cloth(m, x-w/2, x+w/2, y+.002, h*.25, z+.006, 1, .004, 3, 1)
    else: g.cloth(m, x-w/2, x+w/2, y, h, z, w*5, .014, 7, 3)
def lines(g, W, zs, y=0.):
    for z in zs: g.tube(CABLE_W, [(-W, y, z), (0, y-.014, z), (W, y, z)], .0025, 3)
    for s in (-1, 1): g.bar(GALV_D, (s*W, y, .0), (s*W, y, zs[-1]+.05), .022, .022); g.bar(GALV_D, (s*W, y-.24, .005), (s*W, y-.012, zs[-1]-.02), .012, .016)
@mod('laundry_a', tags=['laundry'], origin='part', dist=.8)
def laundry_a(g):
    y = .95; Z = [.16, .30, .44]; lines(g, .85, Z, y); it = [(-.55, 2, .46, .62, 'shirt', 1), (.0, 2, .36, .82, 'pants', 4), (.52, 2, .50, .70, 'towel', 0), (-.42, 1, .55, .74, 'towel', 2), (.22, 1, .44, .60, 'shirt', 6), (-.62, 0, .36, .45, 'towel', 9), (.5, 0, .44, .58, 'shirt', 8)]
    for x, l, w, h, k, c in (it if g.hi else it[:3]): garment(g, CLOTH[c], x, y-.006, Z[l], w, h, k); g.hi and l == 2 and [peg(g, x+s*w*.36, y, Z[l]) for s in (-1, 1)]
@mod('laundry_b', tags=['laundry'], origin='part', dist=.8)
def laundry_b(g):
    y = 1.35; Z = [.18, .36]; lines(g, .85, Z, y); it = [(-.18, 1, 1.15, 1.22, 'towel', 0), (.62, 1, .36, .66, 'towel', 5), (.0, 0, 1.35, .95, 'towel', 6)]
    for x, l, w, h, k, c in (it if g.hi else it[:2]): garment(g, CLOTH[c], x, y-.006, Z[l], w, h, k); g.hi and l == 1 and [peg(g, x+s*w*.42, y, Z[l]) for s in (-1, 0, 1)]
@mod('laundry_rack', kind='balcony', tags=['laundry', 'balcony_item'], origin='floor', dist=.8)
def laundry_rack(g):
    m = M(SATIN, '#c9c8c3'); y = .92; z0, z1 = .55, 1.05
    for z in (z0, z1): g.rod(m, (-.55, y, z), (.55, y, z), .008, 5)
    for x in (-.55, .55): g.rod(m, (x, y, z0), (x, y, z1), .008, 5); g.rod(m, (x, 0, z0-.05), (x, y, z1-.1), .008, 5); g.rod(m, (x, 0, z1+.05), (x, y, z0+.1), .008, 5)
    if g.hi: [g.rod(m, (-.55, y, z0+.5*i/6), (.55, y, z0+.5*i/6), .0025, 3) for i in range(1, 6)]
    for x, z, w, c in ((-.3, z1, .40, 3), (.25, z1, .5, 5), (.0, z0+.17, .7, 1)) if g.hi else ((0, z1, .9, 3),): g.cloth(CLOTH[c], x-w/2, x+w/2, y+.004, .48, z, w*4, .010, 6, 3)
def pot(g, x, z, r, h, y=0., m=None):
    m = m or TERRA; g.lathe(m, x, y, z, [(r*.68, 0), (r*.94, h*.80), (r*1.04, h*.80), (r*1.04, h), (r*.92, h), (r*.90, h*.93), (0, h*.93)] if g.hi else [(r*.7, 0), (r, h), (0, h*.95)], 12, crease=30)
def bush(g, x, y, z, r, h, n, mats=None, size=.08, up=.35):
    """round loose foliage"""
    mats = mats or LEAF[:2]; n = n if g.hi else max(5, n//5); size = size if g.hi else size*2.1; P = []
    for i in range(n): u, v = g.r.uniform(-1, 1), g.r.uniform(0, 2*pi); q = sqrt(1-u*u); d = np.array([q*cos(v), u, q*sin(v)]); k = g.r.uniform(.55, 1.)**.6; P.append((x+d[0]*r*k, y+h/2+d[1]*h/2*k, z+d[2]*r*k, *d))
    for i, m in enumerate(mats): g.leaves(m, P[i::len(mats)], size, .6, up)
@mod('plants_a', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_a(g):
    for x, z, r, h, H, c in ((-.42, .24, .15, .27, .55, 0), (.02, .20, .12, .20, .32, 1), (.36, .26, .17, .30, .85, 2)): pot(g, x, z, r, h); bush(g, x, h*.8, z, r*1.55, H, int(60*H+22), LEAF[c:c+2], .10 if c else .085)
@mod('plants_b', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_b(g):
    g.box(M(SATIN, '#8b8f8c'), -.45, 0, .08, .45, .28, .36, .012); g.box(SOIL, -.42, .2, .11, .42, .283, .33, 0, 'xXyzZ'); n = 3
    for i in range(n): x = -.28+.28*i; bush(g, x, .25, .22, .20, .50+.18*(i == 1), 60, [LEAF[i], LEAF_OLIVE], .075)
@mod('plants_c', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_c(g):
    pot(g, 0, .28, .20, .34, m=M(SATIN, '#6f7a78', var=.05)); k = 9 if g.hi else 5
    for i in range(k):   # large strap leaves (dracaena, banana)
        a = 2*pi*i/k+g.j(.3); L = .62+g.j(.16); dx, dz = cos(a), sin(a)*.6; P = [(0+dx*.02, .32, .28+dz*.02), (dx*L*.28, .32+L*1.05, .28+dz*L*.28), (dx*L*.62, .32+L*1.45, .28+dz*L*.62), (dx*L*.95, .32+L*1.28, .28+dz*L*.95)]; w = [.02, .075, .070, .004]; sd = np.array([-dz, 0, dx])/(hypot(dx, dz) or 1); V = [q for p, ww in zip(P, w) for q in (np.array(p)-sd*ww, np.array(p)+sd*ww)]; T = [t for j in range(3) for t in ((2*j, 2*j+1, 2*j+3), (2*j, 2*j+3, 2*j+2))]; m = LEAF[i % 3]
        N = [unit((-dx*.6*(j/3)-.0, .7, .3-dz*.6*(j/3))) for j in range(4) for _ in (0, 1)]; g.mesh(m, V, N, T); g.mesh(m.k(.8), V, -np.array(N), [t[::-1] for t in T])
@mod('plants_d', kind='balcony', tags=['plants', 'balcony_item'], origin='floor')
def plants_d(g):   # climber on a trellis
    g.box(TERRA, -.40, 0, .06, .40, .24, .30, .010); [g.box(WOOD_G, x-.010, .2, .05, x+.010, 1.75, .065, 0, 'yz') for x in np.linspace(-.36, .36, 5 if g.hi else 3)]; [g.box(WOOD_G, -.40, y-.010, .065, .40, y+.010, .078, 0, 'z') for y in (np.linspace(.35, 1.7, 6) if g.hi else (.5, 1.5))]
    n = 150 if g.hi else 26; P = [(g.r.normal(0, .19), .25+1.5*g.r.uniform(0, 1)**.8, .09+abs(g.r.normal(0, .07)), 0, .3, 1) for _ in range(n)]; s = .085 if g.hi else .19; g.leaves(LEAF[0], P[::2], s); g.leaves(LEAF[2], P[1::2], s)
@mod('balcony_set', kind='balcony', tags=['balcony_item'], origin='floor')
def balcony_set(g):
    m = M(SATIN, '#d3d0c6'); t = M(SATIN, '#8a8d8c'); g.cyl(m, 0, .70, .55, .30, .022, 20, .005, bottom=True); g.rod(t, (0, .02, .55), (0, .70, .55), .022, 6); [g.rod(t, (0, .10, .55), (.26*cos(a), .012, .55+.26*sin(a)), .012, 5) for a in (.5, 2.6, 4.7)]
    for s, a in ((-1, .35), (1, -.5)):
        with g.at(s*.62, 0, .55, ry=a+(-pi/2 if s > 0 else pi/2)):
            c = M(SATIN, '#c9c4b4', var=.02); g.box(c, -.21, .42, -.20, .21, .445, .21, .008)
            for x in (-.19, .19): g.rod(c, (x, 0, .22), (x*.95, .43, .18), .014, 5); g.rod(c, (x, 0, -.25), (x*.95, .43, -.17), .014, 5); g.rod(c, (x*.95, .43, -.18), (x*.9, .86, -.27), .014, 5)
            [g.box(c, -.185, y, -.215-(y-.45)*.2-.01, .185, y+.075, -.215-(y-.45)*.2+.008, .004) for y in ((.52, .63, .74) if g.hi else (.6,))]
@mod('bike_hung', tags=['balcony_item', 'bike'], origin='part', dist=.8)
def bike_hung(g):
    m = M(SATIN, '#5b7480', t=2, var=0); z = .20; R = .335; A, C = (-.52, .36), (.52, .36)
    for x, y in (A, C):
        n = 22 if g.hi else 9; g.tube(RUBBER, [(x+R*cos(2*pi*i/n), y+R*sin(2*pi*i/n), z) for i in range(n)], .018, 6, closed=True)
        if g.hi: g.tube(GALV, [(x+(R-.025)*cos(2*pi*i/n), y+(R-.025)*sin(2*pi*i/n), z) for i in range(n)], .008, 4, closed=True); [g.rod(GALV, (x, y, z), (x+(R-.02)*cos(2*pi*i/14), y+(R-.02)*sin(2*pi*i/14), z), .0012, 3) for i in range(14)]; g.cyl(GALV, x, y, z-.03, .018, .06, 8, axis='z', bottom=True)
    P = {'bb':(-.10, .33), 'seat':(-.24, .82), 'head':(.36, .80), 'headb':(.39, .70)}; q = lambda k: (*P[k], z); [g.rod(m, a, b, r, 7) for a, b, r in ((q('bb'), q('seat'), .015), (q('seat'), q('head'), .015), (q('bb'), q('headb'), .019), (q('bb'), (*A, z), .010), ((-.21, .74, z), (*A, z), .008), (q('headb'), (*C, z), .012))]
    g.rod(CHROM, (-.24, .82, z), (-.265, .92, z), .012, 6); g.box(RUBBER, -.40, .92, z-.06, -.14, .955, z+.06, .015); g.tube(CHROM, [(.35, .82, z), (.345, .93, z), (.40, .96, z-.26)], .011, 5) if False else [g.tube(CHROM, fillet([(.36, .80, z), (.345, .93, z), (.36, .95, z+s*.27)], .03, 2), .011, 5) for s in (1, -1) if s > 0 or True and z-.27 > 0]
    if g.hi: g.cyl(GALV_D, -.10, .33, z+.03, .085, .006, 14, axis='z', bottom=True); [g.box(GALV, x-.012, .80, 0, x+.012, .83, z+.03, 0, 'z') for x in (-.05, .22)]
@mod('camera_dome', tags=['small'], origin='part')
def camera_dome(g):
    g.box(PVC_W, -.055, .02, 0, .055, .13, .02, .004, 'z'); g.bar(PVC_W, (0, .09, .01), (0, .09, .17), .04, .035, .006); g.cyl(PVC_W, 0, .035, .15, .062, .045, 14, .006, bottom=True); g.lathe(M(GLASS, '#22262a'), 0, .037, .15, [(0, -.045), (.030, -.036), (.048, -.014), (.050, 0)], 12, crease=80)
@mod('wall_lamp', tags=['lamp', 'small'], origin='part')
def wall_lamp(g):
    g.cyl(ALU_G, 0, .115, 0, .115, .022, 18, .004, 'z'); g.lathe(LAMP_W, 0, .115, .020, [(.100, 0), (.098, .030), (.075, .058), (.038, .072), (0, .076)], 16, 'z', crease=80); g.hi and g.lathe(ALU_G, 0, .115, .022, [(.112, 0), (.112, .022), (.102, .026)], 18, 'z', crease=20)
@mod('number_plate', tags=['small', 'number'], origin='part', face=[-.16, .01, .16, .23, .0085])
def number_plate(g):
    g.box(M(SATIN, '#dcdbd4', var=0), -.172, 0, 0, .172, .24, .006, .002, 'z'); g.quad(M(SATIN, '#2c4a72', var=0, dust=0), (-.16, .012, .0085), (.16, .012, .0085), (.16, .228, .0085), (-.16, .228, .0085)); g.hi and [g.cyl(GALV, x, y, .006, .005, .005, 6, axis='z') for x in (-.166, .166) for y in (.006, .234) if False]
@mod('intercom', tags=['small', 'door_item'], origin='part')
def intercom(g):
    g.box(INOX, -.065, 0, 0, .065, .34, .022, .004, 'z'); g.box(DARK, -.04, .27, .021, .04, .315, .0245, 0, 'z')
    if g.hi: [g.box(CHROM, -.042+.060*c, .035+r*.036, .021, -.018+.060*c, .053+r*.036, .027, .002, 'z') for r in range(6) for c in range(2)]
def boxes(g, nx, ny, w=.26, h=.13, d=.16, m=None):
    m = m or M(SATIN, '#c2bfb4', var=.03)
    g.box(m.k(.8), -nx*w/2-.012, 0, 0, nx*w/2+.012, ny*h+.024, d, .003, 'z')
    if g.hi:
        for i in range(nx):
            for j in range(ny): x = -nx*w/2+i*w; y = .012+j*h; g.box(m, x+.005, y+.004, d, x+w-.005, y+h-.004, d+.008, .002, 'z'); g.box(DARK, x+.04, y+h*.62, d+.007, x+w-.04, y+h*.76, d+.0095, 0, 'zxX'); g.box(CHROM, x+w-.05, y+.03, d+.007, x+w-.036, y+.044, d+.012, 0, 'z')
@mod('mailboxes', tags=['door_item'], origin='part')
def mailboxes(g): boxes(g, 3, 4)
@mod('bougainvillea_wall', kind='front', tags=['plants', 'climber'], origin='ground', dist=.6)
def bougainvillea_wall(g):
    n = 620 if g.hi else 120; P = []; g.tube(TWIG, [(.10, 0, .12), (.06, .5, .10), (-.05, 1.0, .08), (-.2, 1.7, .06)], [.028, .024, .018, .010], 6); g.tube(TWIG, [(.06, .5, .10), (.30, 1.1, .08), (.6, 1.9, .05)], [.018, .014, .008], 5)
    blobs = [(-.55, 2.35, .62, .50), (.35, 2.45, .70, .48), (-.1, 1.75, .60, .50), (.75, 1.85, .42, .55), (-.85, 1.65, .33, .55), (.1, 1.15, .34, .45), (.9, 2.6, .28, .3)]; W = np.array([b[2]*b[3] for b in blobs]); W /= W.sum()
    for i in range(n): b = blobs[int(g.r.choice(len(blobs), p=W))]; a, q = g.r.uniform(0, 2*pi), sqrt(g.r.uniform(0, 1)); x, y = b[0]+b[2]*q*cos(a), b[1]+b[3]*q*sin(a); P.append((min(1.2, max(-1.2, x)), min(3., y), .05+.26*(1-q*q)*g.r.uniform(.5, 1), .5*q*cos(a), .4*q*sin(a)+.2, 1))
    s = .11 if g.hi else .26; P.sort(key=lambda p: p[2]); k = int(n*.55); g.leaves(LEAF[2], P[:k:2], s); g.leaves(LEAF[0], P[1:k:2], s); g.leaves(BOUG[0], P[k::3], s*.8, wide=.8); g.leaves(BOUG[1], P[k+1::3], s*.8, wide=.8); g.leaves(LEAF[1], P[k+2::3], s)
