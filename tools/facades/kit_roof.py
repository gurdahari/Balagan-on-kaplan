"""kit_roof.py - what stands on roofs. Origin on the roof surface, middle of the part; +z = the side it looks to (collectors: +z is where the sun is, turn it south)."""
from kit import *
from kit_mats import *
from kit_clutter import dish, split_unit, fan, pot, bush, boxes
def tank(g, y, z, L, r, m=None):
    """insulated drum lying along x"""
    m = m or M(SATIN, '#d3d1c8', var=.015); n = 16; p = [(0, 0), (r*.80, .0), (r*.97, .018), (r, .05), (r, L-.05), (r*.97, L-.018), (r*.80, L), (0, L)] if g.hi else [(0, 0), (r, 0), (r, L), (0, L)]; g.lathe(m, -L/2, y, z, [(a, b) for a, b in p][::-1] if False else p, n, 'x', crease=50)
    if g.hi: [g.lathe(GALV, x, y, z, [(r+.003, -.018), (r+.006, -.014), (r+.006, .014), (r+.003, .018)], n, 'x', crease=0) for x in (-L*.30, L*.30)]; g.cyl(DARK, L/2-.002, y-.03, z, .055, .016, 10, axis='x') if False else g.lathe(DARK, L/2, y-.02, z, [(.06, 0), (.06, .014), (0, .016)], 10, 'x')
def collector(g, x, w=.95, L=1.90, tilt=.72, y0=.22, z0=.55):
    """flat plate leaning back; its lower edge is at z0"""
    with g.at(x, y0, z0, rx=-(pi/2-tilt)):
        g.box(ALU_G, -w/2, 0, -.045, w/2, L, .045, .006); g.quad(M(SATIN, '#191d24', var=.05, dust=.35), (-w/2+.03, .03, .048), (w/2-.03, .03, .048), (w/2-.03, L-.03, .048), (-w/2+.03, L-.03, .048))
        if g.hi: [g.box(M(SATIN, '#2b3038', var=0), -w/2+.03+(w-.06)*i/8-.002, .03, .047, -w/2+.03+(w-.06)*i/8+.002, L-.03, .0505, 0, 'zyY') for i in range(1, 8)]
def heater_at(g, x=0., n=1, L=1.25, r=.26):
    w = .95; W = n*w/2+.04; m = GALV; t = .72; cz, cy = .62, .20; top = (cy+1.9*sin(t), cz-1.9*cos(t)); ty = 1.62; tz = -.68; C = [(-w*(n-1)/2+w*i*1.02) for i in range(n)]
    for i, c in enumerate(C): collector(g, x+c, w-.02, 1.90, t, cy, cz)
    for s in (-1, 1):
        q = x+s*(W-.10); g.bar(m, (q, .02, cz+.02), (q, .02, tz-.22), .035, .035, up=(0, 1, 0)); g.bar(m, (q, .02, tz+.20), (q, ty-.24, tz+.20), .035, .035); g.bar(m, (q, .02, tz-.20), (q, ty-.24, tz-.20), .035, .035); g.bar(m, (q, .04, cz), (q, cy+.0, cz-.02), .035, .035); g.bar(m, (q, top[0]-.10, top[1]+.02), (q, .04, tz-.18), .025, .025); g.box(m, q-.02, ty-.27, tz-.24, q+.02, ty-.235, tz+.24, 0); [g.box(CONC, q-.10, 0, z-.10, q+.10, .05, z+.10, .006, 'y') for z in (cz, tz-.12)]
    g.hi and g.bar(m, (x-W+.10, .35, tz-.22), (x+W-.10, ty-.35, tz-.22), .025, .008); LL = L if n == 1 else 1.55
    with g.at(x, 0, 0): tank(g, ty, tz, LL, r)
    if g.hi:
        P = PVC_W.k(.8); g.tube(M(MATT, '#3a3b3d'), fillet([(x+W-.05, top[0]-.03, top[1]+.0), (x+W+.06, top[0]+.02, top[1]), (x+W+.06, ty+.02, tz+.08), (x+LL/2, ty+.05, tz+.05)], .05, 2), .019, 6); g.tube(M(MATT, '#3a3b3d'), fillet([(x-W+.05, cy+.06, cz), (x-W-.06, cy+.05, cz), (x-W-.06, .70, tz), (x-LL/2, ty-.12, tz)], .06, 2), .019, 6); g.tube(P, fillet([(x-LL/2+.2, ty-.24, tz), (x-LL/2+.2, .06, tz-.05), (x-LL/2+.2, .03, tz-.60)], .06, 2), .016, 5); g.tube(P, fillet([(x-LL/2+.32, ty-.24, tz), (x-LL/2+.32, .06, tz-.05), (x-LL/2+.32, .03, tz-.60)], .06, 2), .016, 5); g.cyl(BRASS, x+.1, ty+r-.005, tz, .02, .08, 8, .003)
@mod('heater', kind='roof', tags=['heater'], origin='roof')
def heater(g): heater_at(g, 0, 1)
@mod('heater_double', kind='roof', tags=['heater'], origin='roof')
def heater_double(g): heater_at(g, 0, 2)
@mod('heater_modern', kind='roof', tags=['heater', 'modern'], origin='roof')
def heater_modern(g):
    m = GALV; collector(g, -.5, .98, 1.95, .55, .12, .85); collector(g, .52, .98, 1.95, .55, .12, .85); g.cyl(M(SATIN, '#cfcdc4', var=.01), 0, .10, -1.15, .29, 1.35, 20, .04); [g.box(m, s*.22-.03, 0, -1.15-.03, s*.22+.03, .12, -1.15+.03, 0, 'yY') for s in (-1, 1)]
    for x in (-.85, .85): g.bar(m, (x, .03, .85), (x, .03, -.85), .035, .035); g.bar(m, (x, .03, -.72), (x, 1.08, -.72), .035, .035)
    g.hi and [g.tube(M(MATT, '#3a3b3d'), p, .02, 6) for p in (fillet([(.95, 1.10, -.78), (.45, 1.16, -.95), (.10, 1.10, -1.15)], .06, 2), fillet([(-.98, .15, .78), (-1.06, .10, -.6), (-.2, .25, -1.15)], .08, 2))]
@mod('roof_ac_big', kind='roof', tags=['ac'], origin='roof')
def roof_ac_big(g):
    m = M(SATIN, '#c3c1b7', var=.02); W, H, D = 2.2, 1.25, 1.1; [g.box(GALV_D, -W/2, 0, z-.05, W/2, .12, z+.05, 0, 'y') for z in (-.40, .40)]; g.box(m, -W/2, .12, -D/2, W/2, .12+H, D/2, .012, 'y'); y = .12+H
    for x in (-.55, .55):
        with g.at(x, y, 0, rx=-pi/2): fan(g, 0, 0, .05, .40, STEEL_G) if g.hi else fan(g, 0, 0, .052, .40, STEEL_G, deep=0); g.lathe(m, 0, 0, 0, [(.45, 0), (.43, .05), (.405, .05)], 20, 'z', crease=20)
    for s in (1, -1):
        z = s*(D/2+.003)
        for x in (-.55, .55): a, b = (x-.48, x+.48) if s > 0 else (x+.48, x-.48); g.quad(DARK, (a, .24, z), (b, .24, z), (b, y-.12, z), (a, y-.12, z)); g.hi and [g.box(m.k(.85), min(a, b), q, min(z, z+s*.008), max(a, b), q+.010, max(z, z+s*.008), 0, 'zxX' if s > 0 else 'ZxX') for q in np.arange(.28, y-.14, .085)]
@mod('roof_ac_row', kind='roof', tags=['ac'], origin='roof')
def roof_ac_row(g):
    for i in range(3):
        with g.at(-1.05+1.05*i, .12, -.19, ry=rad(g.j(2))): split_unit(g, .82, .60, .30, .04, PVC_W if i != 2 else M(SATIN, '#cbc4b2'), 1)
    [g.box(GALV_D, -1.5, .07, z-.02, 1.5, .11, z+.02, 0) for z in (-.09, .09)]; [g.box(CONC, x-.12, 0, -.16, x+.12, .07, .16, .006, 'y') for x in (-1.3, 0, 1.3)]; g.hi and [g.tube(PVC_W.k(.85), fillet([(-1.05+1.05*i+.40, .28, -.02), (-1.05+1.05*i+.47, .28, -.05), (-1.05+1.05*i+.47, .03, -.30), (1.6, .03, -.30-.03*i)], .05, 2), .016, 5) for i in range(3)]
@mod('vent_pipe', kind='roof', tags=['small'], origin='roof')
def vent_pipe(g): g.cyl(CONC, 0, 0, 0, .13, .06, 12, .01, r2=.09); g.tube(PVC_G, [(0, .0, 0), (0, .95, 0)], .055, 12); g.cyl(PVC_G, 0, .99, 0, .085, .05, 12, .01, bottom=True); g.hi and g.cyl(PVC_G, 0, .92, 0, .035, .08, 6, top=False)
@mod('vent_mushroom', kind='roof', tags=['small'], origin='roof')
def vent_mushroom(g): g.cyl(GALV_D, 0, 0, 0, .18, .42, 16, top=False); g.lathe(GALV, 0, .40, 0, [(0, .0), (.30, .0), (.31, .03), (.27, .12), (.15, .19), (0, .21)], 18, crease=50); g.hi and g.lathe(GALV_D, 0, 0, 0, [(.24, 0), (.235, .03), (.18, .035)], 16)
@mod('roof_hatch', kind='roof', tags=['small'], origin='roof')
def roof_hatch(g): g.box(CONC_L, -.50, 0, -.50, .50, .28, .50, .012, 'y'); g.box(GALV, -.55, .27, -.55, .55, .35, .55, .010, 'y'); g.hi and [g.box(GALV_D, x-.05, .30, -.60, x+.05, .36, -.54, .004) for x in (-.3, .3)]; g.box(GALV_D, -.07, .29, .549, .07, .32, .575, .003, 'z')
@mod('stairhouse_door', kind='front', tags=['door'], origin='roof')
def stairhouse_door(g):
    m = M(SATIN, '#8d9390', t=2, var=.03); g.box(CONC, -.62, 0, 0, .62, .10, .40, .008, 'z'); g.ring(m.k(.9), -.48, .10, .48, 2.18, .05, 0, .06, .004, wb=0); g.box(m, -.43, .11, .004, .43, 2.13, .04, .004, 'z'); g.box(CONC_L, -.70, 2.32, 0, .70, 2.40, .45, .010, 'z'); g.box(m.k(.96), -.32, .25, .038, .32, .95, .046, .006, 'z'); g.box(m.k(.96), -.32, 1.12, .038, .32, 1.98, .046, .006, 'z'); g.tube(GALV, fillet([(-.35, 1.05, .04), (-.35, 1.05, .085), (-.24, 1.05, .085)], .02, 2), .010, 6, True)
@mod('antenna_mast', kind='roof', tags=['dish'], origin='roof')
def antenna_mast(g):
    m = GALV; g.cyl(CONC, 0, 0, 0, .20, .12, 10, .01); g.tube(m, [(0, .1, 0), (0, 2.2, 0), (0, 4.0, 0)], [.026, .024, .018], 7)
    for y, a, L, n in ((3.85, .3, 1.5, 11), (3.2, 1.7, 1.0, 7)):
        with g.at(0, y, 0, ry=a): g.rod(m, (-L*.35, 0, .03), (L*.65, 0, .03), .009, 4, True); k = n if g.hi else n//2; [g.rod(m, (-L*.33+L*.96*i/(k-1), 0, .03-.34+.14*i/(k-1)), (-L*.33+L*.96*i/(k-1), 0, .03+.34-.14*i/(k-1)), .004 if g.hi else .008, 3) for i in range(k)]
    [g.tube(M(MATT, '#6b6c6c'), [(0, 2.6, 0), (1.5*cos(a), .02, 1.5*sin(a))], .0025 if g.hi else .005, 3) for a in (.4, 2.5, 4.6)]; dish(g, .10, 1.5, .16, .34, .62, .5)
@mod('water_tank', kind='roof', tags=['tank'], origin='roof')
def water_tank(g): m = M(SATIN, '#cbc9bf', var=.02); [g.box(CONC, x-.10, 0, -.55, x+.10, .35, .55, .008, 'y') for x in (-.45, .45)]; g.lathe(m, 0, .35, 0, [(0, 0), (.62, 0), (.64, .03), (.64, 1.35), (.60, 1.42), (.30, 1.52), (.22, 1.52), (.22, 1.58), (0, 1.58)] if g.hi else [(0, 0), (.64, 0), (.64, 1.37), (.22, 1.55), (0, 1.55)], 22, crease=35); g.hi and [g.lathe(m, 0, .35+y, 0, [(.64, 0), (.655, .02), (.655, .05), (.64, .07)], 22, crease=60) for y in (.30, .65, 1.0)]; g.tube(GALV_D, fillet([(.60, .50, .2), (.80, .50, .25), (.80, .03, .27), (1.2, .03, .3)], .05, 2), .022, 6)
@mod('pergola', kind='roof', tags=['pergola'], origin='roof')
def pergola(g):
    m = WOOD; H = 2.35; [g.box(m, x-.05, 0, z-.05, x+.05, H, z+.05, .006, 'yY') for x in (-1.45, 1.45) for z in (-1.45, 1.45)]; [g.box(m, -1.6, H, z-.03, 1.6, H+.15, z+.03, .005) for z in (-1.45, 1.45)]; n = 9 if g.hi else 5; [g.box(m, -1.5+3.0*i/(n-1)-.02, H+.15, -1.65, -1.5+3.0*i/(n-1)+.02, H+.25, 1.65, .004) for i in range(n)]; k = 8 if g.hi else 3; f = lambda x, z: H+.262-.05*abs(sin(x/3*pi*(n-1)))*.6; c = M(23, '#cfc5ab', var=.02)
    for sg in (1, -1): V = [(-1.5+3.0*i/k, f(0, 0)+.012*sin(i*2.1)-(.004 if sg < 0 else 0), -1.4+2.2*j/3) for j in range(4) for i in range(k+1)]; W = k+1; I = [t for j in range(3) for i in range(k) for t in ((j*W+i, j*W+W+i, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+i+1))]; g.mesh(c, V, (0, sg, 0), I if sg > 0 else [t[::-1] for t in I], 1 if sg > 0 else .8)
@mod('roof_rail', kind='roof', tags=['run_x'], origin='roof', ghost=[(3.2, 0, 0), (-3.2, 0, 0)], run_x=3.2)
def roof_rail(g):
    m = STEEL_G; [g.tube(m, [(-1.6, y, 0), (1.6, y, 0)], r, 7) for y, r in ((1.05, .021), (.72, .014), (.40, .014))]; [(g.tube(m, [(x, 0, 0), (x, 1.05, 0)], .018, 6), g.hi and g.box(m, x-.05, 0, -.05, x+.05, .010, .05, .002, 'y')) for x in (-.8, .8)]
@mod('roof_planter', kind='roof', tags=['plants'], origin='roof')
def roof_planter(g):
    g.box(M(30, '#7d6650'), -.70, .03, -.22, .70, .48, .22, .010, 'y'); g.box(SOIL, -.67, .40, -.19, .67, .483, .19, 0, 'xXyzZ')
    for i in range(3): bush(g, -.42+.42*i, .42, 0, .27, .62+.25*(i == 1), 90, [LEAF[i], LEAF_OLIVE], .09)
@mod('roof_chairs', kind='roof', tags=['chairs'], origin='roof')
def roof_chairs(g):
    c = M(SATIN, '#cfccc1', var=.02); m = M(SATIN, '#a5a6a1')
    for s, a in ((-1, .25), (1, -.35)):
        with g.at(s*.55, 0, 0, ry=a): g.bar(c, (0, .38, .32), (0, .34, -.18), .50, .02, .004, up=(0, 1, 0)); g.bar(c, (0, .34, -.18), (0, .92, -.50), .50, .02, .004, up=(0, 0, 1)); [(g.rod(m, (x, 0, .30), (x, .60, -.28), .013, 5), g.rod(m, (x, 0, -.35), (x, .58, .25), .013, 5), g.box(m, x-.025, .58, -.30, x+.025, .60, .30, .004)) for x in (-.27, .27)]
    g.cyl(c, 0, .42, .25, .22, .02, 16, .004, bottom=True); g.rod(m, (0, 0, .25), (0, .42, .25), .02, 6)
@mod('pv_row', kind='roof', tags=['solar', 'run_x'], origin='roof', ghost=[(3.2, 0, 0), (-3.2, 0, 0)], run_x=3.2)
def pv_row(g):
    t = .22; c = M(SATIN, '#1d2733', var=.03, dust=.25)
    for i in range(3):
        x = -1.6+3.2*(i+.5)/3
        with g.at(x, .16, .82, rx=-(pi/2-t)):
            w, L = 1.045, 1.70; g.box(ALU_N, -w/2, 0, -.018, w/2, L, .018, .003); g.quad(c, (-w/2+.012, .012, .0205), (w/2-.012, .012, .0205), (w/2-.012, L-.012, .0205), (-w/2+.012, L-.012, .0205))
            if g.hi: [g.box(M(SATIN, '#5b6670', var=0), -w/2+.012, L*j/10-.0012, .020, w/2-.012, L*j/10+.0012, .0225, 0, 'zxX') for j in range(1, 10)]; [g.box(M(SATIN, '#5b6670', var=0), -w/2+w*j/6-.0012, .012, .020, -w/2+w*j/6+.0012, L-.012, .0225, 0, 'zyY') for j in range(1, 6)]
    for x in (-1.1, 1.1): g.bar(GALV, (x, .04, .85), (x, .04, -.90), .04, .04); g.bar(GALV, (x, .04, -.80), (x, .50, -.80), .04, .04); g.bar(GALV, (x, .06, .80), (x, .12, .80), .04, .04); [g.box(CONC, x-.12, 0, z-.12, x+.12, .05, z+.12, .006, 'y') for z in (.7, -.75)]
    g.box(GALV, -1.6, .10, .55, 1.6, .14, .59, 0, 'xX'); g.box(GALV, -1.6, .42, -.62, 1.6, .46, -.58, 0, 'xX')
@mod('chimney_steel', kind='roof', tags=['kitchen'], origin='roof')
def chimney_steel(g): g.box(GALV_D, -.24, 0, -.24, .24, .22, .24, .008, 'y'); g.tube(INOX, [(0, .2, 0), (0, 2.4, 0)], .16, 18); g.lathe(INOX, 0, 2.42, 0, [(0, .06), (.23, .0), (.23, .015), (0, .16)] if False else [(.23, 0), (.23, .015), (0, .14)], 18, crease=20); g.lathe(GALV_D, 0, 2.42, 0, [(0, .001), (.229, .0)], 18) if False else None; g.hi and [g.lathe(GALV, 0, y, 0, [(.16, -.02), (.168, -.015), (.168, .015), (.16, .02)], 18, crease=0) for y in (.8, 1.6, 2.3)]; g.hi and [g.tube(GALV_D, [(.15*cos(a), 1.62, .15*sin(a)), (.9*cos(a), .02, .9*sin(a))], .004, 3) for a in (.4, 2.5, 4.6)]
