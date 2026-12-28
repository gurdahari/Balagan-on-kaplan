"""kit_roof.py - what stands on roofs. Origin on the roof surface, middle of the part; +z = the side it looks to (collectors: +z is where the sun is, turn it south)."""
from kit import *
from kit_mats import *
from kit_clutter import dish, split_unit, fan, pot, bush, boxes, CASE, CASE_Y, FIN, FOAM
TANK = M(SATIN, '#dcdad1', var=.012, dust=.42); INS = M(MATT, '#3b3b3b', var=.06, dust=.25); TAPE = M(SATIN, '#9b9c99', var=.05); ABS = M(SATIN, '#161a22', var=.04, dust=.05); FOOT = M(8, '#a19b8f', var=.05)
def tank(g, y, z, L, r, m=TANK, n=14, cap=1):
    """insulated drum lying along x: domed ends, two steel straps, plastic cover of the heating element"""
    n = n if g.hi else 7; g.lathe(m, 0, y, z, [(0, -L/2-.040), (r*.62, -L/2-.028), (r*.93, -L/2), (r, -L/2+.035), (r, L/2-.035), (r*.93, L/2), (r*.62, L/2+.028), (0, L/2+.040)] if g.hi else [(0, -L/2-.02), (r, -L/2), (r, L/2), (0, L/2+.02)], n, 'x', crease=62 if g.hi else 40)
    if g.hi:
        for x in (-L*.30, L*.30): g.lathe(GALV, x, y, z, [(r+.004, -.016), (r+.004, .016)], n, 'x')
        for x in (-L*.47, L*.47): g.lathe(m.k(.72), x, y, z, [(r+.0025, -.004), (r+.0025, .004)], n, 'x')      # rolled seam near the ends
        q = cap*(L/2+.024); g.lathe(M(SATIN, '#4a4b4c', var=0), q, y-.02, z, ([(.070, 0), (.066, .034), (0, .038)] if cap > 0 else [(0, -.038), (.066, -.034), (.070, 0)]), 9, 'x', crease=40)
def collector(g, w=.94, L=1.90):
    """flat plate in its local frame: x sideways, y up along the plate, z = towards the sun; aluminium tray, glass, black absorber with its risers"""
    g.box(ALU_G, -w/2, 0, -.045, w/2, L, .034 if g.hi else .040, 0, 'Z' if g.hi else '')
    if g.lo: g.quad(ABS, (-w/2+.03, .03, .043), (w/2-.03, .03, .043), (w/2-.03, L-.03, .043), (-w/2+.03, L-.03, .043)); return
    g.ring(ALU_N, -w/2, 0, w/2, L, .030, .034, .044, 0); x, y0, y1 = w/2-.03, .03, L-.03; q = [1.9, 1.15, 1., 1.05]; Y = [y0, y0+.10, y0+.8, y1]
    g.mesh(ABS, [(s*x, v, .0352) for v in Y for s in (-1, 1)], (0, 0, 1), [t for i in range(3) for t in ((2*i, 2*i+1, 2*i+3), (2*i, 2*i+3, 2*i+2))], 1., [c for c in q for _ in (0, 1)])
    for i in range(1, 9): u = -x+2*x*i/9; g.quad(ABS.k(2.0), (u-.0045, y0, .0384), (u+.0045, y0, .0384), (u+.0045, y1, .0384), (u-.0045, y1, .0384), tone=1.)
def angle(g, p, q, w=.036, m=None, up=(0, 1, 0)): g.bar(m or GALV, p, q, w, w, caps=False, up=up)
def heater_at(g, n=1, L=1.22, r=.265, seed=0):
    """thermosiphon unit: collector(s) leaning at 45 degrees, drum on top behind them, frame of galvanised angles on concrete feet"""
    w = .95; W = n*w/2+(n-1)*.02; t = .74; y0, z0 = .16, .66; top = np.array([y0+1.9*sin(t), z0-1.9*cos(t)]); tz = top[1]-.20; ty = top[0]+.20; X = W-.12; zb = tz-.20; zf = tz+.20
    for i in range(n):
        with g.at((i-(n-1)/2)*(w+.03), y0, z0, rx=-(pi/2-t)): collector(g, w-.02)
    for s in (-1, 1):
        x = s*X; angle(g, (x, .068, z0+.04), (x, .068, zb-.05)); yb = ty-r-.018
        for z in (zf, zb): angle(g, (x, .0868, z), (x, yb, z), .034)
        angle(g, (x-s*.037, .072, z0-.01), (x-s*.037, y0+.02, z0-.03)) if g.hi else None; angle(g, (x-s*.037, y0+.02, z0-.06), (x-s*.037, top[0]-.06, top[1]-.045), .034); g.box(GALV, x-.020, yb-.004, zb-.02, x+.020, yb+.032, zf+.02, 0)
        if g.hi: angle(g, (x+s*-.02, .10, zf), (x+s*-.02, yb-.10, zb), .024); [g.box(FOOT, x-.10, 0, z-.10, x+.10, .050, z+.10, 0, 'y') for z in (z0-.02, zb+.02)]
    if g.hi: angle(g, (-X, .42, zb-.018), (X, ty-r-.12, zb-.018), .024)
    LL = L if n == 1 else 1.50; tank(g, ty, tz, LL, r)
    if g.hi:
        e = LL/2; P = INS
        g.tube(P, fillet([(W-.10, top[0]-.055, top[1]+.02), (W+.075, top[0]-.03, top[1]+.02), (W+.085, ty+.02, tz+.05), (e+.02, ty+.06, tz+.02)], .07, 1), .024, 6); g.tube(P, fillet([(-W+.10, y0+.05, z0-.02), (-W-.075, y0+.05, z0-.03), (-W-.085, .62, tz+.10), (-e-.02, ty-.13, tz+.02)], .08, 1), .024, 6)
        g.tube(TAPE, [(-W-.079, .30, z0-.31), (-W-.082, .37, z0-.41)], .0262, 6); g.tube(TAPE, [(W+.079, top[0]+.05, top[1]+.022), (W+.081, top[0]+.11, top[1]+.02)], .0262, 6)
        for q, l in ((.18, .36), (.30, .52)): g.tube(P if q < .2 else PVC_G, fillet([(-e+q, ty-r+.02, tz-.02), (-e+q, .05, tz-.03), (-e+q, .035, tz-.25-l)], .07, 1), .017, 5)
        g.cyl(BRASS, -e+.30, ty-r-.13, tz-.021, .026, .05, 6, top=False); g.box(RED_GER, -e+.255, ty-r-.112, tz-.012, -e+.345, ty-r-.100, tz+.004, 0); g.tube(GALV_D, fillet([(e-.22, ty+r-.01, tz), (e-.22, ty+r+.10, tz), (e-.22, ty+r+.10, tz-.12)], .03, 1), .009, 4)
@mod('heater', kind='roof', tags=['heater'], origin='roof')
def heater(g): heater_at(g, 1)
@mod('heater_double', kind='roof', tags=['heater'], origin='roof')
def heater_double(g): heater_at(g, 2)
@mod('heater_modern', kind='roof', tags=['heater', 'modern'], origin='roof')
def heater_modern(g):      # standing boiler behind two low collectors
    t = .52; y0, z0 = .13, .95; top = (y0+1.9*sin(t), z0-1.9*cos(t)); r, H = .285, 1.42; cz = top[1]-.42
    for x in (-.495, .495):
        with g.at(x, y0, z0, rx=-(pi/2-t)): collector(g, .96)
    g.lathe(TANK, 0, .13, cz, [(0, 0), (r*.95, .0), (r, .03), (r, H-.05), (r*.90, H), (r*.55, H+.028), (0, H+.038)] if g.hi else [(r, 0), (r, H-.02), (0, H+.02)], 16 if g.hi else 14, crease=60)
    for s in (-1, 1): x = s*.80; angle(g, (x, .068, z0+.02), (x, .068, top[1]-.08)); angle(g, (x-s*.037, .054, top[1]-.04), (x-s*.037, top[0]-.05, top[1]-.04)); g.hi and angle(g, (x, y0+.0, z0-.05), (x, top[0]-.07, top[1]-.035), .034)
    if g.hi:
        [g.box(FOOT, s*.80-.10, 0, z-.10, s*.80+.10, .050, z+.10, 0, 'y') for s in (-1, 1) for z in (z0-.06, top[1]-.02)]; [g.box(GALV_D, a-.03, 0, cz+b-.03, a+.03, .135, cz+b+.03, 0, 'yY') for a, b in ((-.18, .14), (.18, .14), (0, -.21))]; [g.lathe(TANK.k(.74), 0, y, cz, [(r+.0025, -.004), (r+.0025, .004)], 16) for y in (.19, .13+H-.09)]
        g.tube(INS, fillet([(.86, top[0]-.04, top[1]+.03), (1.04, top[0]-.02, top[1]+.02), (1.04, 1.22, cz+.05), (.10, 1.22, cz+.02)], .08, 1), .024, 6); g.tube(INS, fillet([(-.86, y0+.05, z0-.02), (-1.05, y0+.05, z0-.03), (-1.05, .11, cz+.05), (-.10, .30, cz+.02)], .08, 1), .024, 6)
        g.box(M(SATIN, '#4a4b4c', var=0), -.075, .42, cz+r-.02, .075, .60, cz+r+.030, .008, 'z'); g.tube(CABLE, fillet([(0, .43, cz+r+.01), (.0, .05, cz+r+.05), (.4, .012, cz+.2), (.55, .012, cz-.5)], .06, 1), .007, 4); g.tube(PVC_G, fillet([(-.15, .32, cz-.18), (-.15, .035, cz-.25), (-.15, .035, cz-.75)], .06, 1), .017, 5)
def vrf(g, w=1.18, h=1.52, d=.76, seed=0):
    """big outdoor unit that blows upwards: service panels in front, coils behind wire on the other sides"""
    m = CASE; W, D = w/2, d/2; y0 = .16; y1 = y0+h; r = .325
    if g.lo: g.box(m, -W, y0, -D, W, y1, D, 0, 'y'); g.poly(VOID.k(2.2), [(r*cos(a), y1+.004, -r*sin(a)) for a in np.arange(8)*pi/4], (0, 1, 0)); [g.quad(FIN.k(1.1), *P) for P in ([(W-.06, y0+.45, -D-.004), (-W+.06, y0+.45, -D-.004), (-W+.06, y1-.1, -D-.004), (W-.06, y1-.1, -D-.004)],)]; return
    g.box(m, -W, y0, -D, W, y1, D, .010, 'yY')
    with g.at(0, y1, 0, rx=-pi/2): g.plate(m, sbox(-W-.004, -D-.004, W+.004, D+.004).difference(Polygon(disc(0, 0, r+.02, 18))), -.022, .004, .004, bh=0); g.lathe(m.k(.96), 0, 0, 0, [(r+.055, .003), (r+.040, .075), (r+.012, .080), (r, .070), (r, -.10)], 18, 'z', crease=45); fan(g, 0, 0, .072, r, STEEL_G, 18, .15, 0, wall=False)
    for x in (0.,): g.box(m.k(.55), x-.002, y0+.02, D, x+.002, y1-.03, D+.0022, 0, 'zyYxX')
    g.box(m.k(.55), -W+.02, y0+h*.42-.002, D, W-.02, y0+h*.42+.002, D+.0022, 0, 'zyYxX'); [g.box(PLASTIC_K, x-.03, y0+h*.42+.05, D, x+.03, y0+h*.42+.08, D+.012, .003, 'z') for x in (-W+.10, W-.10)]
    zf = lambda sd: [(W+.0025, -D+.05, D-.10), (-W-.0025, -D+.05, D-.10)][sd]
    a, b = y0+h*.36, y1-.10
    for P, ax in (([(W-.05, a, -D-.0025), (-W+.05, a, -D-.0025), (-W+.05, b, -D-.0025), (W-.05, b, -D-.0025)], 0), ([(W+.0025, a, D-.12), (W+.0025, a, -D+.05), (W+.0025, b, -D+.05), (W+.0025, b, D-.12)], 1), ([(-W-.0025, a, -D+.05), (-W-.0025, a, D-.12), (-W-.0025, b, D-.12), (-W-.0025, b, -D+.05)], 2)):
        g.quad(FIN, *P); P = [np.array(p) for p in P]; k = 8
        for i in range(k+1):
            y = a+(b-a)*i/k; o = np.array([(0, 0, -.008), (.008, 0, 0), (-.008, 0, 0)][ax]); p, q = P[0].copy(), P[1].copy(); p[1] = q[1] = y; g.quad(m.k(.80), p+o, q+o, q+o+[0, .008, 0], p+o+[0, .008, 0])
@mod('roof_ac_big', kind='roof', tags=['ac'], origin='roof')
def roof_ac_big(g):
    [g.box(GALV_D, -1.28, 0, z-.05, 1.28, .10, z+.05, 0, 'y') for z in (-.28, .28)]; g.hi and [g.box(RUBBER, x-.05, .10, z-.05, x+.05, .16, z+.05, 0, 'yY') for z in (-.28, .28) for x in (-1.14, -.10, .10, 1.14)]
    for x in (-.62, .62):
        with g.at(x, 0, 0): vrf(g)
    if g.hi: [g.tube(INS if i < 2 else CABLE, fillet([(-1.0+.10*i, .30, .36), (-1.0+.10*i, .30, .47), (-1.0+.10*i, .05, .50), (-1.0+.10*i, .05, .85)], .05, 1), .028-.007*i, 6) for i in range(3)]
@mod('roof_ac_row', kind='roof', tags=['ac'], origin='roof')
def roof_ac_row(g):
    for i, (m, st, w, h) in enumerate(((CASE, 0, .80, .56), (CASE_Y, 1, .84, .62), (CASE, 0, .80, .56))):
        with g.at(-1.05+1.05*i, .13, -.19, ry=rad((1.2, -.8, .4)[i])): split_unit(g, w, h, .30, .04, m, 1, st, 12, back=True)
    [g.box(GALV_D, -1.5, .085, z-.02, 1.5, .128, z+.02, 0, 'xX' if g.lo else '') for z in (-.09, .09)]; [g.box(FOOT, x-.10, 0, -.17, x+.10, .085, .17, 0, 'y') for x in ((-1.3, 0, 1.3) if g.hi else (0,))]
    if g.hi: [g.tube(FOAM if i != 1 else INS, fillet([(-1.05+1.05*i+.40, .28, -.02), (-1.05+1.05*i+.49, .28, -.05), (-1.05+1.05*i+.49, .03, -.41+.05*i), (1.62, .03, -.41+.05*i)], .06, 1), .019, 5) for i in range(3)]
@mod('vent_pipe', kind='roof', tags=['small'], origin='roof')
def vent_pipe(g):      # plastic breather of a drain with its hood, in a collar of mortar
    if g.lo: g.lathe(PVC_G, 0, 0, 0, [(.10, 0), (.057, .08), (.057, .98), (.085, 1.0), (0, 1.04)], 6); return
    g.lathe(CONC, 0, 0, 0, [(.135, 0), (.125, .035), (.075, .075), (.056, .078)], 11, crease=30); g.tube(PVC_G, [(0, .06, 0), (0, .50, 0), (0, .95, 0)], .055, 11); g.lathe(PVC_G.k(.97), 0, .56, 0, [(.056, 0), (.0625, .004), (.0625, .055), (.056, .060)], 11, crease=30)
    g.lathe(PVC_G, 0, .985, 0, [(0, -.004), (.080, -.012), (.088, -.010), (.088, .012), (.070, .032), (.03, .044), (0, .046)], 12, crease=50); [g.box(PVC_G.k(.8), .046*cos(a)-.005, .945, .046*sin(a)-.005, .046*cos(a)+.005, .985, .046*sin(a)+.005, 0, 'yY') for a in (0, 1.57, 3.14, 4.71)]
@mod('vent_mushroom', kind='roof', tags=['small'], origin='roof')
def vent_mushroom(g):      # spun sheet cowl over a kitchen shaft
    if g.lo: g.lathe(GALV_D, 0, 0, 0, [(.18, 0), (.18, .42)], 6); g.lathe(GALV, 0, .40, 0, [(.31, 0), (.27, .12), (0, .21)], 9); return
    g.lathe(GALV_D, 0, 0, 0, [(.25, 0), (.245, .028), (.186, .034), (.180, .040), (.180, .40)], 16, crease=35); g.lathe(GALV_D.k(.94), 0, .22, 0, [(.181, 0), (.186, .004), (.186, .020), (.181, .024)], 16, crease=30); g.lathe(GALV, 0, .40, 0, [(.10, .012), (.300, .0), (.312, .006), (.312, .030), (.270, .120), (.150, .190), (0, .210)], 18, crease=50)
@mod('roof_hatch', kind='roof', tags=['small'], origin='roof')
def roof_hatch(g): g.box(CONC_L, -.50, 0, -.50, .50, .28, .50, .012, 'y'); g.box(GALV, -.55, .27, -.55, .55, .35, .55, .010, 'y'); g.hi and [g.box(GALV_D, x-.05, .30, -.60, x+.05, .36, -.54, .004) for x in (-.3, .3)]; g.box(GALV_D, -.07, .29, .549, .07, .32, .575, .003, 'z')
@mod('stairhouse_door', kind='front', tags=['door'], origin='roof')
def stairhouse_door(g):      # steel door of the stairhouse: raised sill against the rain, small canopy, louvre, padlock hasp
    m = M(SATIN, '#8d9390', t=2, var=.02, dust=.12); f = m.k(.88); g.box(CONC, -.62, 0, 0, .62, .10, .38, .008, 'z'); g.box(CONC_L, -.70, 2.30, 0, .70, 2.38, .46, .010, 'z')
    if g.lo: g.box(f, -.48, .10, 0, .48, 2.18, .045, 0, 'zyY'); g.quad(m, (-.43, .11, .047), (.43, .11, .047), (.43, 2.13, .047), (-.43, 2.13, .047)); return
    g.ring(f, -.48, .10, .48, 2.18, .05, 0, .060, .004, wb=.012); g.box(m, -.426, .118, .004, .426, 2.124, .040, .004, 'z', .30, tone=1.)
    for a, b in ((.62, 1.02), (1.16, 2.0)): g.ring(m.k(.97), -.33, a, .33, b, .016, .038, .046, .003)
    g.quad(VOID, (-.30, .22, .0415), (.30, .22, .0415), (.30, .52, .0415), (-.30, .52, .0415)); g.ring(m.k(.97), -.325, .195, .325, .545, .026, .038, .052, .003)
    for i in range(7): y = .222+i*.0425; g.quad(m, (-.300, y, .0505), (.300, y, .0505), (.300, y+.034, .0425), (-.300, y+.034, .0425), tone=1., col=[1, 1, .6, .6])
    g.box(GALV_D, -.385, 1.02, .040, -.335, 1.20, .046, .002, 'z'); g.tube(GALV, fillet([(-.36, 1.13, .044), (-.36, 1.13, .092), (-.235, 1.128, .094)], .022, 2), .0095, 6, True); g.lathe(GALV_D, -.36, 1.055, .046, [(.012, 0), (.011, .003), (0, .002)], 8, 'z')
    [g.cyl(GALV_D, .438, y, .062, .010, .10, 7, bottom=True) for y in (.40, 1.12, 1.86)]
    for x, y0, y1, w in ((-.20, .12, .20, .10), (.26, .55, .62, .08)): g.stain(m, x, y0, y1, w, .0424, .80, 3.)
    g.stain(m, .12, 1.25, 2.12, .22, .0424, .90, .8); g.lathe(LAMP_W, 0, 2.215, .012, [(.055, 0), (.050, .035), (0, .055)], 10, 'z', crease=80); g.lathe(ALU_G, 0, 2.215, 0, [(.066, 0), (.066, .014), (.055, .018)], 12, 'z')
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
    m = WOOD_G; H = 2.35; [g.box(m, x-.05, 0, z-.05, x+.05, H, z+.05, .006, 'yY') for x in (-1.45, 1.45) for z in (-1.45, 1.45)]; [g.box(m, -1.6, H, z-.03, 1.6, H+.15, z+.03, .005) for z in (-1.45, 1.45)]; n = 9 if g.hi else 5; [g.box(m, -1.5+3.0*i/(n-1)-.02, H+.15, -1.65, -1.5+3.0*i/(n-1)+.02, H+.25, 1.65, .004) for i in range(n)]; k = 8 if g.hi else 3; f = lambda x, z: H+.270; c = M(23, '#cfc5ab', var=.02)
    for sg in (1, -1): V = [(-1.5+3.0*i/k, f(0, 0)+.012*sin(i*2.1)-(.004 if sg < 0 else 0), -1.4+2.2*j/3) for j in range(4) for i in range(k+1)]; W = k+1; I = [t for j in range(3) for i in range(k) for t in ((j*W+i, j*W+W+i, j*W+W+i+1), (j*W+i, j*W+W+i+1, j*W+i+1))]; g.mesh(c, V, (0, sg, 0), I if sg > 0 else [t[::-1] for t in I], 1 if sg > 0 else .8)
@mod('roof_rail', kind='roof', tags=['run_x'], origin='roof', ghost=[(3.2, 0, 0), (-3.2, 0, 0)], run_x=3.2)
def roof_rail(g):
    m = STEEL_G; [g.tube(m, [(-1.6, y, 0), (1.6, y, 0)], r, 7) for y, r in ((1.05, .021), (.72, .014), (.40, .014))]; [(g.tube(m, [(x, 0, 0), (x, 1.05, 0)], .018, 6), g.hi and g.box(m, x-.05, 0, -.05, x+.05, .010, .05, .002, 'y')) for x in (-.8, .8)]
@mod('roof_planter', kind='roof', tags=['plants'], origin='roof')
def roof_planter(g):
    if g.lo: g.box(WOOD_G, -.70, .03, -.22, .70, .48, .22, 0, 'y')
    else:
        for i in range(3): y = .045+.146*i; [g.box(WOOD_G, -.695, y, s*.20-.011, .695, y+.140, s*.20+.011, .004, 'xX'+('z' if s > 0 else 'Z')) for s in (-1, 1)]; [g.box(WOOD_G, s*.685-.011, y, -.189, s*.685+.011, y+.140, .189, .004, 'zZ'+('x' if s > 0 else 'X')) for s in (-1, 1)]
        [g.box(WOOD_G.k(.9), s*.665-.035, 0, t*.215-.012+t*.004, s*.665+.035, .492, t*.215+.012+t*.004, .004, 'y') for s in (-1, 1) for t in (-1, 1)]
    g.quad(SOIL, (-.68, .45, .19), (.68, .45, .19), (.68, .45, -.19), (-.68, .45, -.19))
    for i in range(3): bush(g, -.42+.42*i, .44, 0, .25, .60+.25*(i == 1), [LEAF[i], LEAF_OLIVE, LEAF[1]], .098, .75, up=.6, droop=(.4, -.3, .2)[i], wide=(.6, .42, .6)[i])
@mod('roof_chairs', kind='roof', tags=['chairs'], origin='roof')
def roof_chairs(g):      # two deck chairs with a sagging sling, low table
    m = M(SATIN, '#a5a6a1', dust=.3)
    for s, a, c in ((-1, .25, '#b9b2a0'), (1, -.35, '#8d9790')):
        with g.at(s*.58, 0, 0, ry=a):
            c = M(23, c, var=.02, dust=.15); P = [(.395, .40), (.345, .22), (.30, .02), (.325, -.16), (.50, -.30), (.74, -.42), (.98, -.545)] if g.hi else [(.39, .40), (.30, -.05), (.98, -.545)]; k = [(1., .93, .84, .80, .92, 1., 1.), (1., .84, 1.)][g.lo]; W = .235
            N = [unit((P[min(i+1, len(P)-1)][1]-P[max(i-1, 0)][1], P[min(i+1, len(P)-1)][0]-P[max(i-1, 0)][0])) for i in range(len(P))]      # (y, z) profile from the knees up to the head
            for sg in (1, -1): V = [(x, y-(.004 if sg < 0 else 0), z) for y, z in P for x in (-W, W)]; g.mesh(c, V, [(0, -n[0]*sg, n[1]*sg) for n in N for _ in (0, 1)], [t[::sg] for i in range(len(P)-1) for t in ((2*i, 2*i+1, 2*i+3), (2*i, 2*i+3, 2*i+2))], 1. if sg > 0 else .72, [q for q in k for _ in (0, 1)])
            if g.lo: [g.bar(m, *p, .022, .022) for x in (-.26, .26) for p in (((x, .0, .36), (x, .62, -.32)), ((x, 0, -.42), (x, .60, .20)))]; continue
            for x in (-.262, .262):
                g.tube(m, [(x, .400, .415), (x, .375, .30), (x, .345, -.15), (x*.98, .995, -.555)], .0125, 6, True); g.tube(m, [(x*1.06, .0, .34), (x*1.06, .60, -.30)], .0115, 6, True); g.tube(m, [(x*1.06, .0, -.44), (x*1.06, .60, .22)], .0115, 6, True); g.box(PLASTIC_K, x*1.06-.024, .600, -.32, x*1.06+.024, .622, .27, .006)
            g.tube(m, [(-.262, .400, .415), (.262, .400, .415)], .0125, 6); g.tube(m, [(-.257, .995, -.555), (.257, .995, -.555)], .0125, 6); [g.tube(m, [(-.278, y, z), (.278, y, z)], .010, 5) for y, z in ((.05, .287), (.05, -.385))]
    t = M(SATIN, '#c4c0b4', dust=.4); g.lathe(t, 0, .42, .25, [(0, -.004), (.205, -.004), (.222, .0), (.222, .016), (.214, .022), (0, .022)] if g.hi else [(.222, 0), (.222, .022), (0, .022)], 16 if g.hi else 9, crease=30); g.rod(m, (0, 0, .25), (0, .42, .25), .02, 6 if g.hi else 4); g.hi and g.lathe(m, 0, 0, .25, [(.16, 0), (.16, .008), (.03, .022)], 14)
@mod('pv_row', kind='roof', tags=['solar', 'run_x'], origin='roof', ghost=[(3.2, 0, 0), (-3.2, 0, 0)], run_x=3.2)
def pv_row(g):
    t = .22; c = M(SATIN, '#161f2d', var=.04, dust=.05)
    for i in range(3):
        x = -1.6+3.2*(i+.5)/3
        with g.at(x, .16, .82, rx=-(pi/2-t)):
            w, L = 1.045, 1.70
            if g.lo: g.quad(ALU_N, (-w/2, 0, .018), (w/2, 0, .018), (w/2, L, .018), (-w/2, L, .018)); g.quad(c, (-w/2+.03, .03, .024), (w/2-.03, .03, .024), (w/2-.03, L-.03, .024), (-w/2+.03, L-.03, .024)); continue
            g.box(ALU_N, -w/2, 0, -.018, w/2, L, .018, .003); g.quad(c, (-w/2+.012, .012, .0205), (w/2-.012, .012, .0205), (w/2-.012, L-.012, .0205), (-w/2+.012, L-.012, .0205))
            if g.hi: [g.box(M(SATIN, '#56616c', var=0, dust=0), -w/2+.012, L*j/10-.0012, .020, w/2-.012, L*j/10+.0012, .0225, 0, 'zxX') for j in range(1, 10)]; [g.box(M(SATIN, '#56616c', var=0, dust=0), -w/2+w*j/6-.0012, .012, .020, -w/2+w*j/6+.0012, L-.012, .0225, 0, 'zyY') for j in range(1, 6)]
    if g.lo: g.quad(GALV_D.k(.6), (1.6, .10, -.84), (-1.6, .10, -.84), (-1.6, .53, -.84), (1.6, .53, -.84)); [g.box(CONC, x-.12, 0, z-.12, x+.12, .14 if z > 0 else .5, z+.12, 0, 'yY') for x in (-1.1, 1.1) for z in (.68, -.70)]; return
    for x in (-1.1, 1.1): g.bar(GALV, (x, .04, .85), (x, .04, -.90), .04, .04); g.bar(GALV, (x, .061, -.80), (x, .50, -.80), .036, .036); g.bar(GALV, (x, .061, .80), (x, .12, .80), .036, .036); [g.box(CONC, x-.12, 0, z-.12, x+.12, .05, z+.12, .006, 'y') for z in (.7, -.75)]
    g.box(GALV, -1.6, .10, .55, 1.6, .14, .59, 0, 'xX'); g.box(GALV, -1.6, .42, -.62, 1.6, .46, -.58, 0, 'xX')
@mod('chimney_steel', kind='roof', tags=['kitchen'], origin='roof')
def chimney_steel(g): g.box(GALV_D, -.24, 0, -.24, .24, .22, .24, .008, 'y'); g.tube(INOX_S, [(0, .2, 0), (0, 2.4, 0)], .16, 16); g.lathe(INOX_S, 0, 2.44, 0, [(.0, .004), (.225, -.004), (.23, 0), (.23, .015), (0, .14)], 18, crease=20); g.hi and [g.box(GALV_D, .158*cos(a)-.012, 2.36, .158*sin(a)-.012, .158*cos(a)+.012, 2.45, .158*sin(a)+.012, 0, 'yY') for a in (.3, 2.4, 4.5)]; g.hi and [g.lathe(GALV, 0, y, 0, [(.16, -.02), (.168, -.015), (.168, .015), (.16, .02)], 18, crease=0) for y in (.8, 1.6, 2.3)]; g.hi and [g.tube(GALV_D, [(.15*cos(a), 1.62, .15*sin(a)), (.9*cos(a), .02, .9*sin(a))], .004, 3) for a in (.4, 2.5, 4.6)]
