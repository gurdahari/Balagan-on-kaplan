# third part of center.py (run by center_top.py): the ecological garden on the roof of building B, behind the round roof over the spiral. Place, eight beds, greenhouse and hedge after the aerial photograph 2026;
# beehives, insect hotel, compost, young trees and the learning farm in water after the pages of the Center. Their exact place in the garden, the stair hut (gate 10) and the signs are ours
import furniture as fu
gd = m.group('garden', far=150); g_ = fu.rng('garden'); GA = rad(-17.5); GO = (-996.5, 325.0, DECK_B)          # frame: x along the hedge to the east, y away from the beds to the north, z 0 = roof deck
def pl(h, k=1., l=0): return plain(l, tuple(v*k for v in srgb(h)))
TIMB = pl('#a27a4c'); GREENS_ = ['#4d7a34', '#5e8f3c', '#3f6b2e', '#7aa04a', '#6b8b52']
def text(x, y, z, a, he, en, w, h, bg, fg='#ffffff', posts=True):
    """wooden board on two posts, a = where it looks to (in the frame)"""
    gd.box(pl(bg), x, y, z, w, .05, h, a+pi/2); q = m.pt((x+cos(a)*.035, y+sin(a)*.035, z)); BO.append(dict(he=he, en=en, p=[round(q[0]-m.ox, 2), round(q[2], 2), round(m.oy-q[1], 2)], a=m.yaw(m.ang+a), w=round(w-.24, 2), h=h, bg=None, fg=fg, font='heebo', st=0))
    if posts: [gd.box(pl('#7d5c39'), x-cos(a)*.055-sin(a)*s_*(w/2-.08), y-sin(a)*.055+cos(a)*s_*(w/2-.08), 0, .06, .06, z+h-.03, a+pi/2) for s_ in (-1, 1)]
void = HB.buffer(1.0); inv = lambda P: shapely.affinity.translate(shapely.affinity.rotate(P, -GA, (GO[0], GO[1]), True), -GO[0], -GO[1]); room = inv(pb.buffer(-.1).difference(void))
with m.at(*GO, GA):
    yard = Polygon([(-.6, .1), (24.6, .1), (24.6, -7.6), (-.6, -7.6)]).intersection(room); gd.flat(world(14, srgb('#d8cfbd')), yard, .02); gd.flat(pl('#4c7f42', .72), Polygon([(20.0, -.7), (24.2, -.7), (24.2, -7.2), (20.0, -7.2)]).intersection(yard), .035)
    for i in range(6): fu.planter(gd, g_, 2.05+i*4.05, -.25, 0, 3.95, .55, .42, TIMB, .85, 17)
    for i in range(2): fu.planter(gd, g_, 24.3, -2.4-i*3.2, pi/2, 3.0, .5, .42, TIMB, .85, 15)
    # eight beds: herbs, vegetables, flowers for butterflies
    for i in range(8):
        x = 8.7+i*1.45; fu.planter(gd, g_, x, -2.9, pi/2, 3.4, .95, .40, TIMB, .30+.25*(i % 3 == 1), 16); fl = [['#e8c02a', '#f0e6d2'], ['#c8322a'], ['#8a4ac0', '#d870a8'], ['#e8862a']][i % 4]
        for k in range(16): gd.cyl(pl(g_.choice(fl)), x+g_.uniform(-.38, .38), -2.9+g_.uniform(-1.55, 1.55), .56+g_.uniform(0, .16), .035, .03, 5) if i in (2, 3, 6, 7) or k < 5 else None
        gd.box(pl('#efe9da'), x, -4.66, .42, .22, .02, .14)
    # learning farm: greenhouse with plants that grow in tubes of water
    X0, X1, Y0, Y1, HG = .9, 6.7, -3.9, -.75, 2.5; gl = glass((205, 222, 214))
    for a, b in (((X0, Y0), (X1, Y0)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0)), ((X1, Y0), (X1, -3.65)), ((X1, -2.35), (X1, Y1))):
        gd.quad(gl, (*a, .35), (*b, .35), (*b, HG), (*a, HG), two=True); l = hypot(b[0]-a[0], b[1]-a[1]); an = math.atan2(b[1]-a[1], b[0]-a[0]); gd.box(pl('#e9e9e4'), (a[0]+b[0])/2, (a[1]+b[1])/2, 0, l, .06, .35, an); m.cwall((a[0]+b[0])/2, (a[1]+b[1])/2, 0, l, .08, HG, an); n = max(1, round(l/1.4))
        for j in range(n+1): gd.box(pl('#f4f4f0'), a[0]+(b[0]-a[0])*j/n, a[1]+(b[1]-a[1])*j/n, .3, .06, .06, HG-.3, an, 'nsew')
    for k in range(4): gd.quad(world(20, srgb('#e6e8e6')), (X0-.2+k*(X1-X0+.4)/4, Y0-.2, HG), (X0-.2+(k+.94)*(X1-X0+.4)/4, Y0-.2, HG), (X0-.2+(k+.94)*(X1-X0+.4)/4, Y1+.2, HG+.35), (X0-.2+k*(X1-X0+.4)/4, Y1+.2, HG+.35), two=True)
    for y in (-1.45,):
        for s_ in (-1, 1):
            for j in range(4):
                yy, zz = y+s_*(.14+.11*(3-j)), .55+j*.36; gd.beam(pl('#f2f3f1', 1., 1), (X0+.5, yy, zz), (X1-.9, yy, zz), .08, .08)
                for k in range(10): gd.cyl(pl(g_.choice(['#6fa43c', '#86b84e', '#5b8f36', '#8a4a5a'])), X0+.72+k*.43, yy, zz+.04, .085, .09, 6, .13)
        for x in (X0+.5, X1-.9): gd.beam(DARKSTEEL, (x, y-.50, 0), (x, y, 1.85), .04, .04); gd.beam(DARKSTEEL, (x, y+.50, 0), (x, y, 1.85), .04, .04)
        m.cbox((X0+X1-.4)/2, y, 0, X1-X0-1.3, .95, 1.75); gd.cyl(pl('#2b5f9a'), X1-.45, y+.2, 0, .22, .55, 12, solid=True)
    text(X1+.06, -1.5, 1.65, 0., 'חוות לימוד במים', 'HYDROPONIC FARM', 1.2, .40, '#1f5f7a', posts=False)
    # beehives in the corner behind a low fence: the bees fly out over the hedge
    for i, c in enumerate(('#f2f0e8', '#e8c44a', '#7fb0cc', '#e9e4d6', '#9cc08a')):
        x = 20.75+i*.72; y = -1.15; n = 2+i % 2; [gd.box(pl('#6a4c2e'), x+dx, y, 0, .06, .42, .24, 0, 'nsew') for dx in (-.16, .16)]
        for j in range(n): gd.box(pl(c, .94+.06*(j % 2)), x, y, .24+j*.25, .42, .50, .24); gd.box(pl('#3a2c1e'), x, y+.256, .33+j*.25, .10, .012, .03, 0, 'n')
        gd.box(pl('#6a4c2e'), x, y+.30, .24, .36, .10, .02); gd.box(plain(2, srgb('#b9bec1')), x, y, .24+n*.25, .48, .56, .06); m.cbox(x, y, 0, .44, .52, .24+n*.25)
    for a, b in (((20.1, -2.35), (24.0, -2.35)), ((20.1, -.6), (20.1, -2.35))):
        l = hypot(b[0]-a[0], b[1]-a[1]); an = math.atan2(b[1]-a[1], b[0]-a[0]); m.cwall((a[0]+b[0])/2, (a[1]+b[1])/2, 0, l, .06, .95, an)
        for z in (.35, .75): gd.beam(TIMB, (*a, z), (*b, z), .03, .07)
        for j in range(int(l/.16)+1): t = j*.16/l; gd.box(pl('#c9a67a', .9+.1*(j % 2)), a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, .08, .07, .02, .85, an, 'nsewt')
    text(22.0, -2.42, .36, -pi/2, 'דבורים בעבודה. לא להפריע', 'BEES AT WORK. DO NOT DISTURB', 1.9, .40, '#d8a01e', '#241a0c', posts=False)
    # hotel for insects: compartments with reeds, logs, bricks and cones
    hx, hy = 21.6, -6.4; gd.box(pl('#6a4c2e'), hx, hy-.16, .3, 1.5, .03, 1.5); m.cbox(hx, hy, 0, 1.55, .36, 1.9)
    for x in (-.75, -.25, .25, .75): gd.box(TIMB, hx+x, hy, 0 if abs(x) > .5 else .3, .05, .32, 1.8 if abs(x) > .5 else 1.5, 0)
    for z in (.3, .8, 1.3, 1.8): gd.box(TIMB, hx, hy, z, 1.55, .32, .04)
    gd.quad(pl('#8c3a2a'), (hx-.95, hy-.3, 1.84), (hx+.95, hy-.3, 1.84), (hx+.95, hy, 2.15), (hx-.95, hy, 2.15), two=True); gd.quad(pl('#8c3a2a', .8), (hx+.95, hy+.3, 1.84), (hx-.95, hy+.3, 1.84), (hx-.95, hy, 2.15), (hx+.95, hy, 2.15), two=True)
    for i in range(3):
        for j in range(3):
            cx, cz = hx-.5+i*.5, .34+j*.5; k = (i+j*2) % 3
            if k == 0: [gd.beam(pl(g_.choice(['#d8b878', '#c9a25e', '#e2c890'])), (cx-.18+.075*u, hy-.12, cz+.05+.075*v), (cx-.18+.075*u, hy+.13, cz+.05+.075*v), .05, .05) for u in range(6) for v in range(6)]
            elif k == 1: [gd.beam(pl(g_.choice(['#8a6238', '#7a5230', '#a07848'])), (cx-.13+.13*u, hy-.12, cz+.09+.14*v), (cx-.13+.13*u, hy+.14, cz+.09+.14*v), .11, .11) for u in range(3) for v in range(3)]
            else: [gd.box(pl('#b5593a', g_.uniform(.85, 1.1)), cx, hy, cz+.01+v*.105, .42, .26, .09) for v in range(4)]
    text(hx, hy+.21, 1.86, pi/2, 'מלון חרקים', 'INSECT HOTEL', .9, .20, '#6d3a24', posts=False)
    # compost, water, young trees in pots, benches along the path
    for i in range(2): gd.cyl(pl('#2c2f2c'), 7.35, -1.2-i*1.0, 0, .42, .95, 14, .34, solid=True); gd.cyl(pl('#3f6b3a'), 7.35, -1.2-i*1.0, .95, .36, .06, 14)
    for i in range(9): x = 9.0+i*1.25; (fu.plant(gd, g_, x, -7.0, 0, h=1.5+.25*(i % 3), pot='#2e2e2c', rad=.19, kind='ficus', n=40) if room.contains(Point(x, -7.0).buffer(.35)) else None)
    for x in (11.2, 16.4): fu.bench(gd, x, -5.75, pi/2, L=1.8)
    text(-.35, -5.6, 1.15, pi, 'הגינה האקולוגית', 'ECOLOGICAL GARDEN', 1.9, .50, '#2f5a34')
    # stair hut, gate 10: down to floor 3 of the house (the door below is made by center_in.py, the way between by world/inside.js)
    cx, cy, w, d, h = -4.3, -2.2, 3.2, 2.7, 2.75; gd.box(world(9, srgb('#efe0c4')), cx, cy, 0, w, d, h); gd.box(COPE, cx, cy, h, w+.24, d+.24, .16); m.cbox(cx, cy, 0, w, d, h); gd.box(DARKSTEEL, cx+w/2+.02, cy, 0, .06, 1.75, 2.28); gd.box(glow((90, 235, 120)), cx+w/2+.06, cy, 2.34, .03, .55, .2, 0, 'nsewtb')
    for s_ in (-1, 1): gd.box(plain(2, srgb('#a9adb0')), cx+w/2+.05, cy+s_*.41, .03, .04, .79, 2.18); gd.box(DARKSTEEL, cx+w/2+.09, cy+s_*.12, .95, .03, .04, .30)
    text(cx, cy-d/2-.03, 1.6, -pi/2, 'שער 10 · לסנטר', 'GATE 10 · TO THE MALL', 2.3, .55, '#6a1b4a', posts=False); text(cx+w/2+.05, cy, 2.58, 0., 'שער 10', 'GATE 10', 1.3, .30, '#6a1b4a', posts=False)
# the elephant on the upper gallery of the south bridge, its trunk is a slide (that it stands there is told, how it looks in detail is ours)
el = m.group('elephant', far=90, indoor=1.); ep = SS.at(SS.L*.45, -1.75); ea = SS.ang(SS.L*.45)+pi/2
with m.at(ep[0], ep[1], C.SB[1], ea):
    GRY, GR2, ORA, WHE = pl('#7f93a8', .9, 1), pl('#6b7f95', .85, 1), pl('#e8862a', .95, 1), pl('#f4f0e6', .95, 1)
    for x in (-.62, .55):
        for y in (-.36, .36): el.cyl(GR2, x, y, 0, .19, .85, 12, .17); el.cyl(WHE, x, y, 0, .20, .07, 12)
    for x, r_, z_ in ((-.45, .66, 1.18), (0., .70, 1.22), (.42, .64, 1.20)): el.ball(GRY, x, 0, z_, r_, 16, r_*.86)
    el.ball(GRY, 1.12, 0, 1.62, .46, 16, .48); el.ball(GR2, -1.14, 0, 1.15, .07, 8)
    for s_ in (-1, 1):                                             # ears, eyes, tusks
        E_ = [(1.02-.10*cos(t)*0-.34*cos(t), s_*(.44+.16+.20*sin(abs(t-pi)/2)), 1.62+.46*sin(t)) for t in [2*pi*i/14 for i in range(14)]]; c_ = (1.02, s_*.46, 1.62)
        for i in range(14): p_, q_ = E_[i], E_[(i+1) % 14]; el.mesh(GR2, [c_, p_, q_], (0, s_, 0), ((0, 1, 2), (0, 2, 1)))
        el.ball(pl('#16181a', 1., 1), 1.44, s_*.24, 1.78, .045, 8); el.pipe(WHE, [(1.45, s_*.20, 1.40), (1.66, s_*.24, 1.26), (1.84, s_*.25, 1.30)], .045, 7)
    T_ = [(1.38, 1.62), (1.62, 1.50), (1.95, 1.22), (2.35, .82), (2.75, .46), (3.10, .26), (3.45, .20)]                      # trunk = slide
    for (x0, z0), (x1, z1) in zip(T_[:-1], T_[1:]):
        el.quad(ORA, (x0, -.27, z0), (x1, -.27, z1), (x1, .27, z1), (x0, .27, z0), two=True)
        for s_ in (-1, 1): el.quad(GRY, (x0, s_*.27, z0-.05), (x1, s_*.27, z1-.05), (x1, s_*.31, z1+.18), (x0, s_*.31, z0+.18), two=True)
    for x, z_ in ((2.35, .80), (3.2, .22)): el.cyl(DARKSTEEL, x, 0, 0, .04, z_, 8)
    for i in range(5): el.box(ORA, -1.72+i*.17, 0, .26+i*.27, .20, .52, .05)                                                # steps up at its back
    for s_ in (-1, 1): el.beam(DARKSTEEL, (-1.80, s_*.27, .05), (-.95, s_*.27, 1.50), .04, .05); el.pipe(ORA, [(-1.62, s_*.29, .95), (-.85, s_*.29, 2.28), (-.3, s_*.29, 2.38), (.5, s_*.29, 2.30)], .022, 6)
    m.cbox(-.1, 0, 0, 2.5, 1.2, 2.0); m.cbox(2.35, 0, 0, 2.3, .62, .75); m.cbox(1.35, 0, 1.1, .6, .9, 1.0); m.cbox(-1.55, 0, 0, .5, .6, .9)
    text(-2.5, .1, 1.35, pi/2, 'גשר הפיל', 'ELEPHANT BRIDGE', 1.3, .36, '#2b6a8a')
print('garden', round(yard.area), 'm2', sum(len(p.I) for p in gd.parts.values()), 'triangles')
