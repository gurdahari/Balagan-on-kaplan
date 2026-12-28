"""kit_door.py - entrances, garages and shop fronts: fill one 3.2 m bay (x -1.6..1.6), origin on the wall plane at ground level. Everything stands in front of z = 0."""
from kit import *
from kit_mats import *
def handle_bar(g, x, y0, y1, z, m=INOX): g.rod(m, (x, y0, z), (x, y1, z), .013, 8, True); [g.rod(m, (x, y, z), (x, y, z-.045), .008, 6) for y in (y0+.08, y1-.08)]
def pane(g, m, x0, y0, x1, y1, z): g.quad(m, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
def leaf(g, m, x0, y0, x1, y1, z, w=.06, wb=.12, glass=GLASS_D, d=.04): g.ring(m, x0, y0, x1, y1, w, z, z+d, .004, wb=wb); pane(g, glass, x0+w-.005, y0+wb-.005, x1-w+.005, y1-w+.005, z+d*.4)
def step(g, m, x0, x1, y0, y1, z1, nose=.0): g.box(m, x0, y0, 0, x1, y1, z1, .008, 'zy')
@mod('door_bauhaus', kind='front', tint='paint', tags=['entrance', 'bauhaus'], origin='ground', bay=3.2, steps=.30)
def door_bauhaus(g):
    h0 = .30; [step(g, TERRAZZO, -.95-.0, .95+.0, .15*i, .15*(i+1), .95-.32*i) for i in range(2)]; m = M(SATIN, '#4c5552', t=2, var=.02); H = h0+2.15; g.ring(m, -.80, h0, .80, H+.45, .05, 0, .09, .004, wb=.0)
    g.box(m, -.75, H, .02, .75, H+.05, .085, .003, 'zxX'); g.box(m, .28, h0, .02, .33, H, .085, .003, 'zyY'); leaf(g, m, -.745, h0+.012, .275, H-.004, .030, .055, .16); pane(g, GLASS_D, .335, h0+.02, .745, H, .035); pane(g, GLASS_F, -.75, H+.05, .75, H+.40, .035)
    if g.hi: [g.box(m, -.69, y, .045, .22, y+.016, .062, 0, 'zxX') for y in (h0+.62, h0+1.08, h0+1.54)]; [g.box(m, .33, y, .036, .75, y+.016, .056, 0, 'zxX') for y in (h0+.72, h0+1.44)]
    handle_bar(g, .18, h0+.85, h0+1.35, .115, BRASS); g.box(PAINT, -1.25, H+.55, 0, 1.25, H+.67, 1.05, .012, 'z'); g.box(PAINT, -1.24, H+.525, 1.0, 1.24, H+.56, 1.04, 0, 'zY')
    g.ring(PAINT, -.98, 0, .98, H+.55, .18, 0, .055, .010, wb=0, wt=.10); g.cyl(ALU_G, 0, H+.515, .55, .13, .035, 16, bottom=True, top=False); g.cyl(LAMP_W, 0, H+.500, .55, .11, .016, 14, bottom=True, top=False)
    with g.at(1.16, 1.42, 0): boxes(g, 1, 1, .20, .34, .03, INOX) if False else (g.box(INOX, -.06, 0, 0, .06, .30, .02, .003, 'z'), g.hi and [g.box(CHROM, -.036+.045*c, .03+.034*r, .019, -.010+.045*c, .046+.034*r, .025, 0, 'z') for r in range(6) for c in range(2)])
@mod('door_block', kind='front', tint='paint', tags=['entrance', 'block'], origin='ground', bay=3.2, steps=.15)
def door_block(g):
    h0 = .15; step(g, TERRAZZO, -1.55, 1.55, 0, h0, .55); H = 2.75; g.box(CERAM, -1.58, h0, 0, -.52, H, .022, .003, 'z', cell=.9); g.box(CERAM, 1.02, h0, 0, 1.58, H, .022, .003, 'z', cell=.9); g.box(CERAM, -.52, 2.50, 0, 1.02, H, .022, 0, 'zxX'); g.ring(ALU_N, -.52, h0, 1.02, 2.50, .05, 0, .085, .004, wb=0)
    g.box(ALU_N, .47, h0, .01, .52, 2.45, .080, .003, 'zyY'); g.box(ALU_N, -.47, 2.18, .01, .97, 2.225, .080, .003, 'zxX'); leaf(g, ALU_N, -.465, h0+.012, .465, 2.175, .025, .065, .22, GLASS_F); g.box(ALU_N, -.40, 1.02, .03, .40, 1.12, .066, .003, 'zxX'); leaf(g, ALU_N, .525, h0+.012, .965, 2.175, .02, .04, .22, GLASS_F); pane(g, GLASS_D, -.47, 2.225, .97, 2.45, .03); handle_bar(g, -.36, .85, 1.45, .115)
    with g.at(-1.06, 1.05, .022): boxes(g, 3, 4, .27, .135, .13)
    g.box(CONC_L, -1.6, H, 0, 1.6, H+.12, .70, .010, 'zxX'); g.cyl(LAMP_W, .25, H-.05, .40, .10, .05, 14, bottom=True, top=False)
    with g.at(1.28, 1.35, .022): g.box(INOX, -.06, 0, 0, .06, .30, .02, .003, 'z'); g.hi and [g.box(CHROM, -.036+.045*c, .03+.034*r, .019, -.010+.045*c, .046+.034*r, .025, 0, 'z') for r in range(7) for c in range(2)]
from kit_clutter import boxes
@mod('door_pilotis', kind='front', tint='paint', tags=['entrance', 'block', 'lobby'], origin='ground', bay=3.2, steps=0.)
def door_pilotis(g):
    H = 2.75; m = ALU_D; g.ring(m, -1.6, 0, 1.6, H, .05, 0, .10, .004, wb=.06); g.box(m, -1.55, 2.22, .01, 1.55, 2.27, .095, .003, 'zxX')
    for x in (-.80, .42): g.box(m, x-.025, .05, .01, x+.025, H-.05, .095, .003, 'zyY')
    leaf(g, m, -.775, .02, .395, 2.215, .03, .055, .10); pane(g, GLASS_D, -1.55, .05, -.82, 2.22, .04); pane(g, GLASS_D, .44, .05, 1.55, 2.22, .04); pane(g, GLASS_D, -1.55, 2.27, 1.55, H-.05, .04); handle_bar(g, .30, .80, 1.60, .115); step(g, TERRAZZO, -1.6, 1.6, 0, .02, .9)
@mod('door_modern', kind='front', tint='none', tags=['entrance', 'modern', 'lobby'], origin='ground', bay=3.2, steps=0.)
def door_modern(g):
    H = 3.1; m = STEEL_K; W = M(30, '#8a6a4c', var=.05); n = 9 if g.hi else 1; g.box(W.k(.35), -1.6, 0, 0, -.72, H, .02, 0, 'z'); [g.box(W, -1.6+i*.88/n+.004, .02, .018, -1.6+(i+1)*.88/n-.004, H, .055, .004, 'z') for i in range(n)]
    g.ring(m, -.72, 0, 1.6, H, .05, 0, .12, .004, wb=.03); g.box(m, .38, .03, .01, .42, H-.05, .11, .003, 'zyY'); leaf(g, m, -.665, .02, .375, 2.45, .05, .045, .06); g.box(m, -.67, 2.45, .01, .38, 2.50, .11, .003, 'zxX'); pane(g, GLASS_D, -.67, 2.50, .38, H-.05, .05); pane(g, GLASS_D, .42, .03, 1.55, H-.05, .05); handle_bar(g, .27, .55, 1.95, .14); g.box(LAMP_W, -1.55, H-.045, .056, -.76, H-.02, .07, 0, 'z'); g.box(m, -1.6, H, 0, 1.6, H+.10, .85, .008, 'zxX'); g.box(LAMP_W, -1.4, H-.012, .70, 1.4, H+.002, .74, 0, 'zY')
    with g.at(-1.14, 1.35, .055): g.box(DARK, -.07, 0, 0, .07, .28, .018, .003, 'z')
@mod('door_office', kind='front', tint='none', tags=['entrance', 'office', 'lobby'], origin='ground', bay=3.2, steps=0.)
def door_office(g):
    H = 2.95; m = INOX; g.ring(M(26, '#bdbcb9'), -1.6, 0, 1.6, H, .22, 0, .42, .008, wb=0); g.box(ALU_D, -1.38, 2.32, .02, 1.38, 2.42, .16, .003, 'zxX'); pane(g, GLASS_D, -1.38, 2.42, 1.38, H-.22, .06)
    for a, b, z in ((-1.38, -.68, .05), (.68, 1.38, .05), (-.70, .002, .09), (-.002, .70, .09)): leaf(g, ALU_D, a, .015, b, 2.32, z, .035, .07, d=.03)
    g.box(m, -1.75, H, 0, 1.75, H+.16, 1.25, .010, 'z'); [g.cyl(LAMP_W, x, H-.006, .75, .055, .008, 10, bottom=True, top=False) for x in (-1.0, 0, 1.0)]; g.box(PLASTIC_K, -.16, 2.33, .155, .16, 2.41, .20, .008, 'z'); step(g, M(27, '#3a3b3d'), -1.6, 1.6, 0, .02, 1.0)
@mod('door_wood', kind='front', tint='free', tags=['entrance', 'stone'], origin='ground', bay=3.2, steps=.30)
def door_wood(g):
    h0 = .30; [step(g, STONE, -1.0+.0*i, 1.0, .15*i, .15*(i+1), .85-.32*i) for i in range(2)]; r = .62; y = h0+1.95; k = 14 if g.hi else 6; A = arc(0, y, r, 0, pi, k); O = arc(0, y, r+.24, 0, pi, k); g.plate(STONE, Polygon([(r+.24, h0)]+O+[(-r-.24, h0), (-r, h0)]+A[::-1]+[(r, h0)]), 0, .075, .010)
    if g.hi:
        for i in range(0, 9): a = pi*i/8; g.bar(STONE_D.k(.6), ((r+.012)*cos(a), y+(r+.012)*sin(a), .0755), ((r+.23)*cos(a), y+(r+.23)*sin(a), .0755), .006, .003, up=(0, 0, 1)) 
        for s in (-1, 1): [g.box(STONE_D.k(.6), s*(r+.12)-.108, q-.003, .070, s*(r+.12)+.108, q+.003, .0775, 0, 'z') for q in np.arange(h0+.33, y, .33)]
        g.plate(STONE, Polygon([(-.09, y+r-.03), (.09, y+r-.03), (.13, y+r+.30), (-.13, y+r+.30)]), 0, .11, .010)
    m = M(SATIN, '#8b7a64', t=1, var=.03); m = M(30, '#8c6d50', t=1, var=.05); g.box(m, -r, y-.03, .012, r, y+.03, .06, .004, 'zxX')
    for s in (-1, 1):
        x0, x1 = (-r+.004, -.004) if s < 0 else (.004, r-.004); g.ring(m, x0, h0+.01, x1, y-.03, .085, .008, .046, .004, wb=.14); g.quad(m.k(.75), (x0+.08, h0+.14, .020), (x1-.08, h0+.14, .020), (x1-.08, y-.11, .020), (x0+.08, y-.11, .020))
        for a, b in ((h0+.19, h0+.72), (h0+.86, y-.17)): g.box(m, x0+.12, a, .018, x1-.12, b, .038, .014, 'z')
        g.box(m, x0+.08, h0+.75, .018, x1-.08, h0+.83, .046, .003, 'zxX')
    pane(g, GLASS_D, -r, y+.03, r, y+.03, .02) if False else g.poly(GLASS_D, [(px, max(y+.03, py), .020) for px, py in arc(0, y, r, .04, pi-.04, k)], (0, 0, 1)); g.hi and [g.bar(m, (0, y+.03, .030), (r*.98*cos(a), y+r*.98*sin(a), .030), .022, .022, up=(0, 0, 1)) for a in (pi*.25, pi*.5, pi*.75)]
    g.cyl(BRASS, .075, h0+1.02, .046, .028, .03, 10, .006, 'z'); g.hi and g.box(BRASS, .055, h0+.86, .044, .095, h0+1.12, .050, .002, 'z')
@mod('door_service', kind='front', tint='none', tags=['service'], origin='ground', bay=3.2, steps=0.)
def door_service(g):
    m = M(SATIN, '#7e837f', t=2, var=.03); g.ring(m.k(.9), -.55, 0, .55, 2.18, .06, 0, .055, .004, wb=0); g.box(m, -.488, .012, .004, .488, 2.115, .038, .004, 'z')
    if g.hi: [g.box(m.k(.55), -.30, y, .037, .30, y+.012, .0405, 0, 'zxX') for y in list(np.arange(.28, .55, .034))+list(np.arange(1.62, 1.90, .034))]; [g.box(GALV, .49, y, .03, .52, y+.11, .062, .003, 'z') for y in (.25, 1.05, 1.80)]
    g.box(DARK, -.42, .98, .037, -.36, 1.16, .044, .002, 'z'); g.tube(GALV, fillet([(-.39, 1.08, .04), (-.39, 1.08, .085), (-.28, 1.08, .085)], .02, 2), .010, 6, True); step(g, CONC, -.65, .65, 0, .02, .45)
@mod('garage_ramp', kind='front', tint='none', tags=['garage'], origin='ground', bay=3.2, steps=0.)
def garage_ramp(g):
    H = 2.45; g.ring(CONC_L, -1.6, 0, 1.6, H+.28, .10, 0, .16, .010, wb=0, wt=.28); m = M(SATIN, '#bdb9ac', t=2, var=.02); n = 5
    for i in range(n): y0 = .03+(H-.03)*i/n; y1 = .03+(H-.03)*(i+1)/n-.006; g.box(m, -1.5, y0, .012, 1.5, y1, .05, .005, 'zxX'); g.hi and [g.box(m.k(.80), -1.49, y0+(y1-y0)*q-.004, .049, 1.49, y0+(y1-y0)*q+.004, .0525, 0, 'zxX') for q in (.33, .66)]
    g.box(RUBBER, -1.5, 0, .012, 1.5, .03, .048, 0, 'zxX'); g.box(M(SATIN, '#c9a43a'), 1.12, H+.06, .16, 1.24, H+.18, .23, .012, 'z') if g.hi else None; g.box(DARK, -.10, .95, .049, .10, 1.0, .058, .004, 'z'); [g.box(M(SATIN, '#c7ac4c' if i % 2 else '#3b3b3b', var=0), s*1.55-.052, .02+.16*i, .158, s*1.55+.052, .02+.16*(i+1), .1635, 0, 'zyY') for i in (range(6) if g.hi else range(0)) for s in (-1, 1)]
def bands(g, m, x0, x1, y0, y1, z, pitch=.075):
    """corrugated shop shutter"""
    n = round((y1-y0)/pitch) if g.hi else 1; p = (y1-y0)/n
    if g.lo: g.quad(m.k(.9), (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)); return
    P = []
    for i in range(n): y = y0+i*p; P += [(y, z), (y+p*.22, z+.014), (y+p*.72, z+.014), (y+p*.94, z)]
    g.ext(m, (P+[(y1, z)])[::-1], x0, x1, 'x', closed=False, crease=30)
def shop_frame(g, m, H=2.62, sign=.52, pl=.10):
    """side pillars, plinth and the box for the sign"""
    for s in (-1, 1): g.box(m, s*1.55-.05, 0, 0, s*1.55+.05, H, .12, .006, 'z')
    g.box(m, -1.6, H, 0, 1.6, H+sign, .20, .012, 'z')
@mod('shop_shutter', kind='front', tint='none', tags=['shop', 'closed'], origin='ground', bay=3.2)
def shop_shutter(g):
    m = M(SATIN, '#a9aaa5', var=.02); [g.box(GALV_D, s*1.52-.035, 0, 0, s*1.52+.035, 2.62, .085, .004, 'z') for s in (-1, 1)]; bands(g, m, -1.49, 1.49, .09, 2.62, .030); g.box(GALV_D, -1.49, .0, .02, 1.49, .095, .058, .004, 'zxX'); g.box(M(SATIN, '#b9b8b0'), -1.58, 2.62, 0, 1.58, 3.02, .34, .010, 'z'); [g.box(DARK, x-.05, .03, .055, x+.05, .07, .066, .003, 'z') for x in (-.9, .9)]; g.hi and [g.box(M(SATIN, '#b9b8b0').k(.7), x-.004, 2.63, .338, x+.004, 3.01, .343, 0, 'z') for x in (-.53, .53)]; step(g, STONE_D, -1.6, 1.6, 0, .03, .20)
@mod('shop_glass_a', kind='front', tint='free', tags=['shop'], origin='ground', bay=3.2, sign=[-1.5, 2.66, 1.5, 3.10, .206])
def shop_glass_a(g):
    m = ALU_D; shop_frame(g, M(SATIN, '#d2cfc6', t=1), 2.62, .52); g.box(M(27, '#4a4b4d'), -1.5, 0, 0, .42, .38, .10, .006, 'z'); g.ring(m, -1.5, .38, .42, 2.62, .05, .02, .09, .004); g.box(m, -.56, .43, .03, -.52, 2.57, .085, .003, 'zyY'); pane(g, GLASS_D, -1.45, .43, .37, 2.57, .05); g.ring(m, .42, 0, 1.5, 2.62, .05, .02, .09, .004, wb=0); leaf(g, m, .475, .012, 1.445, 2.10, .03, .06, .14); g.box(m, .47, 2.10, .03, 1.45, 2.15, .085, .003, 'zxX'); pane(g, GLASS_D, .47, 2.15, 1.45, 2.57, .05); handle_bar(g, .58, .8, 1.5, .115); step(g, STONE_D, -1.6, 1.6, 0, .02, .22)
@mod('shop_glass_b', kind='front', tint='free', tags=['shop'], origin='ground', bay=3.2, sign=[-1.5, 2.76, 1.5, 3.12, .206])
def shop_glass_b(g):
    m = ALU_N; shop_frame(g, M(SATIN, '#c9c6bd', t=1), 2.72, .44); g.ring(m, -1.5, .10, 1.5, 2.72, .05, .02, .10, .004); g.box(M(29, '#cfccc3'), -1.5, 0, 0, 1.5, .10, .10, .004, 'zxX')
    for x in (-.52, .52): g.box(m, x-.022, .15, .03, x+.022, 2.67, .095, .003, 'zyY')
    pane(g, GLASS_D, -1.45, .15, -.54, 2.67, .05); pane(g, GLASS_D, .54, .15, 1.45, 2.67, .05); [leaf(g, m, a, .15, b, 2.18, .035, .045, .10) for a, b in ((-.495, -.003), (.003, .495))]; g.box(m, -.5, 2.18, .03, .5, 2.23, .09, .003, 'zxX'); pane(g, GLASS_D, -.5, 2.23, .5, 2.67, .05); [handle_bar(g, s*.07, .8, 1.6, .12) for s in (-1, 1)]
@mod('shop_wood', kind='front', tint='free', tags=['shop', 'cafe'], origin='ground', bay=3.2, sign=[-1.45, 2.66, 1.45, 3.02, .146])
def shop_wood(g):
    m = M(30, '#8d6e51', t=1, var=.05); H = 2.60; g.box(m, -1.6, H, 0, 1.6, H+.48, .14, .014, 'z'); g.ext(m, [(H+.48, 0), (H+.56, 0), (H+.56, .22), (H+.52, .22), (H+.48, .15)], -1.62, 1.62); [g.box(m, s*1.55-.05, 0, 0, s*1.55+.05, H, .13, .008, 'z') for s in (-1, 1)]
    for a, b, door in ((-1.5, -.50, 0), (-.50, .50, 1), (.50, 1.5, 0)):
        if door: g.ring(m, a, .0, b, H, .05, .02, .10, .005, wb=0); leaf(g, m, a+.055, .012, b-.055, 2.08, .03, .09, .55); g.box(m, a+.16, .14, .05, b-.16, .46, .074, .010, 'z'); g.box(m, a+.05, 2.08, .03, b-.05, 2.14, .095, .004, 'zxX'); pane(g, GLASS_D, a+.05, 2.14, b-.05, H-.05, .05); handle_bar(g, b-.15, .85, 1.35, .115, BRASS)
        else: g.box(m, a, 0, 0, b, .62, .09, .006, 'z'); g.box(m, a+.10, .10, .085, b-.10, .52, .105, .012, 'z'); g.ring(m, a, .62, b, H, .06, .02, .10, .005); pane(g, GLASS_D, a+.06, .68, b-.06, H-.06, .05); g.box(m, a+.05, 2.05, .035, b-.05, 2.09, .09, .003, 'zxX'); g.box(m, (a+b)/2-.018, .68, .035, (a+b)/2+.018, H-.06, .085, .003, 'zyY')
    [(g.cyl(BRASS, x, H+.44, .30, .055, .07, 10, .005, bottom=True, r2=.03), g.tube(BRASS, fillet([(x, H+.40, .14), (x, H+.62, .24), (x, H+.50, .30)], .05, 2), .007, 5)) for x in (-.9, 0, .9)] if g.hi else None; step(g, STONE_D, -1.6, 1.6, 0, .02, .2)
@mod('shop_terrace_deck', kind='ground', tint='none', tags=['shop', 'terrace'], origin='ground', bay=3.2, ghost=[(3.2, 0, 0), (-3.2, 0, 0)])
def shop_terrace_deck(g):
    n = 14 if g.hi else 1; D = 2.0; [g.box(WOOD_G, -1.6, .10, .03+D*i/n+(.003 if n > 1 else 0), 1.6, .128, .03+D*(i+1)/n-(.003 if n > 1 else 0), .003, 'xX' if n > 1 else 'xXzy') for i in range(n)]; g.box(WOOD_G.k(.8), -1.6, 0, D+.0, 1.6, .10, D+.028, .003, 'xXz'); m = STEEL_K
    for x in (-1.2, .4): g.box(m, x-.02, .128, D-.03, x+.02, 1.0, D+.01, .003, 'y')
    g.box(m, -1.6, 1.0, D-.035, 1.6, 1.04, D+.015, .004, 'xX'); g.box(m, -1.6, .22, D-.02, 1.6, .24, D, 0, 'xX'); [g.box(m, -1.6+3.2*(i+.5)/(20 if g.hi else 7)-.005, .24, D-.015, -1.6+3.2*(i+.5)/(20 if g.hi else 7)+.005, 1.0, D-.005, 0, 'yYz') for i in range(20 if g.hi else 7)]
