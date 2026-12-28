"""the sunken road under the junction: open cut north, covered part, open cut south (street level at y 243.5 in the north and at station 100 = y -74 in the south)"""
from zn import *
import zn, zs
from zs import b1, b2, b3, bx, SBE_, SLW, MSW, MSE, EWW, WFS
from lines import SV
n6=V(440,205,500,250); c0=SV('bx',0,-20,20)
def Y(*parts, gap=1.0):
    P = sorted([p for q in parts for p in q], key=lambda p: -p[1]); out = [P[0]]
    for p in P[1:]:
        if out[-1][1]-p[1] >= gap: out.append(p)
    return out
def X(P): P = sorted(P, key=lambda p: p[1]); return np.array([p[1] for p in P]), np.array([p[0] for p in P])
def at(P, y): a, b = X(P); return float(np.interp(y, a, b))
def cl(A, B_, ys, f=.5): return [(at(A, y)*(1-f)+at(B_, y)*f, y) for y in ys]
def ys(a, b, st=5): n = max(1, int(round(abs(b-a)/st))); return [a+(b-a)*i/n for i in range(n+1)]
inn = lambda P, a, b: [p for p in P if min(a, b) <= p[1] <= max(a, b)]
lo = lambda s: float(b1.at(0, s)[1])
# ------------------------------------------------------------------ edges, whole length
n8=V(455,245,515,290); z4=V(450,225,490,255)
WF = Y(inn(WALLW, 95, 262), M('391.9,94.9 369.8,32.8'), inn(zs.clipS(WFS, 0, 104), -90, 32))
EF = Y(inn(LEN, 95, 282), M('417.1,94.9 392.9,32.75'), inn(zs.clipS(EWW, 0, 104), -90, 32))
KW = Y(inn(LWN, 95.5, 262), c0('382,300 380,600 378,1000'), inn(zs.clipS(SLW, 8, 125), -130, 12)); MWL = Y(inn(MW, 95.5, 282), c0('805,150 795,500 783,800 775,1200'), inn(zs.clipS(MSW, 14, 125), -130, 8)); MEL = Y(inn(ME, 95.5, 282), c0('880,110 862,500 852,800 848,1200'), inn(zs.clipS(MSE, 14, 125), -130, 8))
S1 = Y(n5('1387,1130 1423,1035 1460,930 1497,825'), n3('1258,1170 1293,1075 1330,973 1365,873 1402,770 1437,670 1475,570 1508,470 1545,370 1580,268'), n1('1130,1195 1170,1095 1205,1000 1235,905 1270,805 1308,690 1347,600 1382,498 1420,390 1455,295'), j6('1160,825 1195,725 1228,625 1262,525 1295,430 1330,325 1365,220 1400,130'), c0('480,270 483,440 485,590 487,760 487,1070 487,1390'), b1('661,200 661,330 660,455 662,700 664,900 665,1100'), b2('664,300 665,500 666,700 669,900'))
S2 = Y(z4('320,70 285,160 245,250 205,350'), n6('15,1150 47,1060 72,980 113,880 150,770 187,670 222,575 258,475 282,400 303,345 343,255 380,155'), n4('25,795 60,700 95,600 130,500 163,400 193,320 210,245'), n3('1418,1000 1455,890 1490,793 1527,700'), n1('1255,1130 1297,1005 1337,900 1375,790 1412,690 1447,590 1480,490 1515,395 1548,315'), j6('1278,770 1310,675 1345,570 1375,480 1410,385 1440,290 1487,165'), c0('663,200 658,330 652,490 647,640 641,790 637,940 633,1100'), b1('724,400 725,800 725,1100'), b2('726,60 725,400 725,700 724,900 724,1140'))
T1 = Y(n8('380,870 455,665'), z4('410,840 443,740 482,640 515,535 548,445 585,370 608,290 637,215 675,130 715,50'), n6('268,1145 318,1015 372,880 418,755'), n4('145,1165 187,1045 230,925 268,810 312,695 352,575 397,450 437,335 477,235 515,125'), n2('20,1180 58,1080 95,970 133,860 170,760 207,655 243,555 283,455 328,330 370,205'), j7('35,850 62,745 85,680 110,595 137,530 158,480 190,385 210,330 230,275 265,165'), c0('1015,120 1003,440 997,660 992,870 987,1065 985,1270'), b1('882,60 882,500 882,1100'), b2('881,200 882,640 881,1100'))
T2S = Y(j7('127,845 147,790 180,685 215,570 270,470'), c0('1145,70 1138,290 1131,505 1126,705 1120,920 1116,1125 1113,1330'), b1('940,60 939,500 936,1100'), b2('935,200 936,640 940,1100'))
T2N = Y(n8('475,830 515,740'), z4('525,900 545,840 572,770 597,700 622,640 655,550 687,470 728,360 765,260 815,140 852,40'), n6('352,1165 395,1040 440,930'), n4('235,1180 275,1055 318,940 363,815 402,705 445,585 487,465 552,290 588,200 623,100'), n2('380,455 423,333 462,220 500,110'))
S = lambda q: float(b1.at(0, q)[1])
# ------------------------------------------------------------------ pieces of the trench: depth at both ends
ax = lambda y: ((at(MWL, y)+at(MEL, y))/2, y)
def piece(kind, ya, yb, za, zb):
    """part of the trench between two cuts square to the street (y on the axis); za at ya, zb at yb"""
    def end(P, y, side):
        # the cut runs square to the street: one metre to the east is .42 m to the south
        x = at(P, y); u, v = ax(y-4), ax(y+4); tg = (v[0]-u[0])/(v[1]-u[1])
        for _ in range(8): yy = y-(x-ax(y)[0])*tg; x = at(P, yy)
        return x, yy
    A, B_ = (ya, yb) if ya > yb else (yb, ya); wa, wb = (end(WF, A, 0), end(WF, B_, 0)); ea, eb = (end(EF, A, 1), end(EF, B_, 1))
    r = [wa]+[p for p in WF if wb[1]+.3 < p[1] < wa[1]-.3]+[wb, eb]+[p for p in EF if eb[1]+.3 < p[1] < ea[1]-.3][::-1]+[ea]
    a, b = ax(ya), ax(yb); low(kind, r, za, zb, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))); return r
def portal(kind, y0, y1, z0, z1, north):
    """piece that ends at the straight east-west edge of the deck"""
    r = piece(kind, y0, y1, z0, z1); LOW.pop(); q = Polygon(r).buffer(0); e = 94.9 if north else 32.78
    q = q.union(Polygon([(at(WF, e), e), (at(EF, e), e), (at(EF, e+(14 if north else -14)), e+(14 if north else -14)), (at(WF, e+(14 if north else -14)), e+(14 if north else -14))])).intersection(box(300, 94.9, 600, 400) if north else box(300, -200, 600, 32.78))
    a, b = ax(y0), ax(e); low(kind, ringof(q), z0, z1, math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])))
sn = 22.5
r0 = ringof(half(Polygon(WF[:]+EF[::-1]).buffer(0), P0, CUT, -1).difference(half(Polygon(WF[:]+EF[::-1]).buffer(0), ax(216), CUT, -1))); low('open', r0, 0, 1.5, -112.5)
piece('open', 216, 176, 1.5, 3.0); piece('open', 176, 131, 3.0, 3.9); portal('open', 131, 104, 3.9, 6.2, True)
low('covered', M('391.9,94.9 369.8,32.78 392.9,32.78 417.1,94.9'), 6.2, 5.9, -111.5)
y100, y75, y50, y20, y0 = S(100), S(75), S(50), S(20), S(0)
portal('open', y20, 26, 3.9, 5.9, False); LOW[-1]['z0'], LOW[-1]['z1'], LOW[-1]['dir'] = 3.9, 5.9, 69.5
piece('open', y50, y20, 2.4, 3.9); piece('open', y75, y50, 1.1, 2.4); piece('open', y100, y75, 0, 1.1)
LUZ = unary_union([Polygon(l['r']).buffer(.02) for l in LOW if l['k'] != 'ramp'])
# ------------------------------------------------------------------ asphalt down there
def pave(A, B_): return Polygon(A+B_[::-1]).buffer(0).intersection(LUZ)
for A, B_ in ((KW, MWL), (MEL, EF)):
    q = pave(A, B_)
    for g in (q.geoms if hasattr(q, 'geoms') else [q]):
        if g.area > 3: lowroad(ringof(g))
# what lies between the carriageways in the covered part (the open parts follow from the areas of the two neighbouring zones)
lowarea('stone', ringof(Polygon(MWL+MEL[::-1]).buffer(0).intersection(box(300, 32.78, 600, 94.9)))); lowarea('concrete', ringof(Polygon(WF+KW[::-1]).buffer(0).intersection(box(300, 32.78, 600, 94.9))))
# ------------------------------------------------------------------ lines and lanes: written in one piece, then divided at the ends of the cut into lower level and street level
LUT = LUZ.union(Polygon([(at(EF, 96)-1, 96), (at(EF, 150)-1, 150), (at(EF, 150)+16, 150), (at(EF, 96)+16, 96)])).union(Polygon([b1.at(-11, 24), b1.at(-11, 66), b1.at(-26, 66), b1.at(-26, 24)]))      # with the first metres of the tunnels
def split(P):
    P = list(P); g = LineString(P); out = []
    for q in (g.intersection(LUT), g.difference(LUT)):
        L = []
        for h in getattr(q, 'geoms', [q]):
            if h.geom_type != 'LineString' or h.length < .6: continue
            c = list(h.coords); L.append(c if g.project(Point(c[0])) < g.project(Point(c[-1])) else c[::-1])
        out.append(L)
    return out
def ln(k, P, **kw):
    a, b = split(P)
    for q in a: lowline(k, q, **kw)
    for q in b: line(k, q, **kw)
def la(P, up=False, **kw):
    a, b = split(P); k2 = {k: v for k, v in kw.items() if k in ('turn', 'bus')}
    for q in a: LOWLANE.append(dict(p=q, **kw))
    if up:
        for q in b: lane(q, **k2)
def L_(P, a, b): a = min(a, max(p[1] for p in P)-.1); b = max(b, min(p[1] for p in P)+.1); return [(at(P, a), a)]+[p for p in P if b+.4 < p[1] < a-.4]+[(at(P, b), b)]
Ye = S(100)-3; ga = b1.p(660, 455)
ln('dash', L_(S1, 219, ga[1])); ln('dash', L_(S2, 250, Ye)) if False else [lowline('dash', q) for q in split(L_(S2, 250, Ye))[0]]
[lowline('dash', q) for q in split(L_(T1, 266, Ye))[0]+split(L_(T2S, 112, Ye))[0]+split(L_(T2N, 264, 152))[0]]; [line('dash', q) for q in split(L_(T1, 268, 200))[1]+split(L_(T2N, 264, 200))[1]]
G1 = n2('110,1204 140,1120 190,980 230,880 265,770 290,700 330,600 365,490'); lowline('solid', [j7.p(270,470)]+G1); lowline('solid', [n2.p(365,490)]+n2('345,560 318,640 292,712 285,760'))
GW = [(at(EF, y), y) for y in (149, 142, 134, 126, 118, 113)]; LOWPAINT.append(dict(k='hatch', r=[j7.p(270,470)]+G1+GW[1:]))
g1 = b1('655,520 640,580 612,650'); g2 = b1('662,700 664,900 665,1000 664,1156')+b2('664,300 665,500 666,700'); g3 = b1('608,855 625,890 640,930 650,980 660,1030 664,1080')
lowline('solid', [ga]+g1); lowline('solid', [ga]+g2); lowline('solid', g3); LOWPAINT.append(dict(k='hatch', r=[ga]+g1+b1('640,680 647,760 650,850 611,856')+g3[1:]+rev(b1('662,700 664,900 665,1000'))))
lowarea('stone', zs.GOI)
def chain(A, B_, a, b): return cl(A, B_, ys(a, b, 6))
wex = [b1.at(o, s) for o, s in ((-9.6, 2), (-9.65, 10), (-9.6, 20), (-9.5, 28), (-9.6, 32), (-9.95, 36.2), (-10.85, 40.6), (-12.1, 43.2), (-14.2, 44.9), (-17, 45.2), (-20, 43.8))]
la([(at(S2, y)-5.0, y) for y in (238, 232, 226)]+chain(KW, S1, 219, 34)+wex, turn='R', to='tunnel W')
la([(at(S2, y)-1.9, y) for y in (250, 243, 236, 229)]+chain(S1, S2, 218, Ye)); la(chain(S2, MWL, 250, Ye))
la(chain(MEL, T1, Ye, 260)+M('470.5,265.3 475.4,277 477.6,282'), up=True, turn='S'); la(chain(T1, T2S, Ye, 110)+chain(T1, T2N, 152, 259)+M('473.8,265 478.7,276.8'), up=True, turn='S')
la(chain(T2S, EF, Ye, 98)+M('418.6,101.6 421.2,106.6 425.4,111.4 430.6,115.2'), turn='R', to='tunnel E'); la(M('427.5,131 430.6,138.2 434.2,147.4')+chain(T2N, EF, 154, 258)+M('477,264.5 481.9,275.8'), up=True, turn='S', frm='tunnel E')
wen = [b1.at(o, s) for o, s in ((-17.5, 47.5), (-14.6, 49.8), (-12.7, 52.8), (-11.3, 56.5), (-10.3, 62), (-9.7, 70), (-9.6, 80), (-9.0, 90), (-7.7, 98), (-6.5, 106), (-6.05, 115))]; la(wen, up=True, turn='S', frm='tunnel W')
# ------------------------------------------------------------------ arrows
lowarrow(j6('1380,60 1230,510 1125,820')+n1('1405,315 1262,715 1110,1130')+n3('1480,460')+b1('628,275')+c0('420,550 420,1490'), -112, 'R'); lowarrow(j6('1458,92 1305,530 1210,845 1545,125 1385,555')+n1('1490,350 1570,380 1428,770 1278,1185')+n3('1548,482')+n4('80,480 163,520')+c0('585,550 710,550 685,1510')+b1('749,280')+b2('695,445 756,445'), -111, 'S')
lowarrow(j7('10,765 97,795 103,490 187,520')+n2('205,535 287,560 380,592')+n4('262,692 343,728 425,757')+n6('380,755 458,778 536,808')+b1('850,488 911,485 852,840 912,838')+b2('845,308 911,305')+c0('925,770 1065,765'), 69, 'S'); lowarrow(j7('165,830')+b1('972,487 968,840')+b2('969,312')+c0('1200,770'), 69, 'R'); lowarrow(b1('617,940')+b2('640,427 640,465 637,512'), -80, 'M')
arrows(n8('350,810 430,840 500,885'), 66, 'S'); arrows(z5('895,1010 973,1040'), 66, 'S')
# ------------------------------------------------------------------ walls and tunnel mouths
mouth([b1.at(-11.4, s) for s in (30, 43.5)], 3.1, 3.2, 190, 'out'); mouth([b1.at(-11.4, s) for s in (51, 61.5)], 2.2, 3.0, -50, 'in')
mouth([(at(EF, y), y) for y in (100, 112)], 5.6, 3.6, 45, 'out'); mouth([(at(EF, y), y) for y in (133, 146.5)], 3.7, 3.4, 67, 'in')
