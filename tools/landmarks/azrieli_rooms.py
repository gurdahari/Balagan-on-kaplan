"""Plan of the shopping centre inside Azrieli: public floors, openings, shop fronts and rooms per level, all in map metres.
PUB[l] public area, VOID[l] openings in the floor of level l, UNITS[l] shops placed along lines, checked against the outer walls and against each other."""
from azrieli_plan import *
from furniture import WOODL, WOODM, WOODD
from real_shops import real, AZRIELI
Z = {1: L1, 2: L2, 3: L3, 4: L4}; S30 = rad(30); HP = 4.4                                                  # HP = height of the public ceilings
def sw(s, n): return (.8660254*s-.5*n, .5*s+.8660254*n)                                                    # frame of the south-west promenade: s along (to the rotunda), n to the north-west
def se(d, n): return (.8660254*d+.5*n, -.5*d+.8660254*n)                                                    # frame of the south-east wing: d along (away from the rotunda), n to the north-east
def fr(f, *p): return Polygon([f(*q) for q in p])
def bx(f, a0, b0, a1, b1): return fr(f, (a0, b0), (a1, b0), (a1, b1), (a0, b1))
xy = lambda x, y: (x, y); cx, cy = C0
TOWERS = unary_union([circle(*RC, RR, 72), Polygon(SQ), Polygon(TR)])
ROT = Polygon([(cx+R_RING*cos(rad(a)), cy+R_RING*sin(rad(a))) for a in (62.6, 117.4, 139.6, 161.8, 184, 236, 261.3, 286.7, 312, 348)]); RV = [(cx+R_RING*cos(rad(a)), cy+R_RING*sin(rad(a))) for a in (62.6, 117.4, 139.6, 161.8, 184, 236, 261.3, 286.7, 312, 348)]
PLAZA = Polygon([RV[0], (555.5, 178.), (555.5, 200.), (556., 200.), (573.0, 166.66), RV[-1], C0])
XW, XE, SN, SS = 538.5, 555.5, -124.3, -140.6
HV = [(HALL[0]+R_HALL/cos(rad(15))*cos(rad(270+30*k)), HALL[1]+R_HALL/cos(rad(15))*sin(rad(270+30*k))) for k in range(12)]; HALLP = Polygon(HV)
CUBEP = Polygon(CUBE); LINK = fr(sw, (469.6, -121.2), (482., SN), (482., SS), (461.4, -140.8)).union(Polygon([CUBE[0], CUBE[2], CUBE[3]]).intersection(fr(sw, (461., -141.), (478., -141.), (478., -119.), (469.6, -119.)))).difference(CUBEP)
NPROM = sbox(XW, 176., XE, 266.5); SPROM = bx(sw, 481.9, SS, 540., SN); TRI = Polygon([E_WALL[1], E_WALL[2], E_WALL[3]])
E2L, E4L = sbox(526.0, 259.2, XW+.1, 271.), sbox(XE-.1, 250.2, 566.8, 258.6)                               # entrance halls west and east
PUB = {1: [ROT, PLAZA, NPROM, HALLP, SPROM, LINK, CUBEP.buffer(-.30, join_style='mitre'), CUBEP.intersection(LINK.buffer(.6, join_style='mitre')), bx(se, 409.5, 410., 438.7, 421.5), bx(se, 427.5, 394.2, 438.7, 421.5), E2L, E4L],
       2: [ROT, PLAZA, NPROM, HALLP, SPROM, LINK, bx(se, 409.5, 410., 450.9, 421.5), sbox(521.75, 242.6, XW+.1, 249.2)],
       3: [ROT, PLAZA, NPROM, HALLP, SPROM, LINK, bx(se, 409.5, 410., 426., 421.5), bx(se, 425., 402.5, 446., 430.5)]}
PUB = {l: polys(unary_union([p.buffer(.004, join_style='mitre') for p in P]).difference(TOWERS.buffer(.32, join_style='mitre')).buffer(-.004, join_style='mitre').simplify(.01))[0] for l, P in PUB.items()}
# openings
EX = (5.65, 9.35)                                            # escalators of the rotunda between these distances left and right of the middle
_r = lambda x0, x1, y0, y1: sbox(cx+x0, cy+y0, cx+x1, cy+y1)
_c = circle(cx, cy, R_VOID, 48).union(_r(EX[0], EX[1], -6.2, 6.2)).union(_r(-EX[1], -EX[0], -6.2, 6.2)); LIFTB = _r(-3.6, 3.6, -11., -9.86)
RVOID = {2: _c.difference(_r(EX[0], EX[1], 6.2, 9.4)).difference(_r(-EX[1], -EX[0], 6.2, 9.4)).difference(LIFTB), 3: _c.difference(_r(EX[0], EX[1], -9.4, -6.2)).difference(_r(-EX[1], -EX[0], -9.4, -6.2)).difference(LIFTB), 4: _c.difference(_r(EX[0], EX[1], 6.2, 9.4)).difference(LIFTB)}
NV = [sbox(547.-3.7, y-6.3, 547.+3.7, y+6.3) for y in (190.0, 207.9, 225.8, 243.7)]; SV = [bx(sw, s-L/2, -132.3-3.7, s+L/2, -132.3+3.7) for s, L in ((527.6, 11.4), (510.6, 11.4), (492.9, 12.6))]
VOID = {2: unary_union([RVOID[2]]+NV+SV), 3: unary_union([RVOID[3]]+NV+SV), 4: RVOID[4]}
# walls the rooms may not cross
_arc = lambda path, d: LineString(path).buffer(d, join_style='mitre')
OUT = {1: PODIUM.buffer(-.55).difference(_arc(W_WALL, 4.65)).difference(_arc(NW_WALL, 6.05)).difference(_arc(S_WALL, 3.05)).difference(_arc(SE_WALL[1:], 4.05)).difference(TRI.buffer(.3)), 2: PODIUM.buffer(-.75)}
OUT = {l: OUT[min(l, 2)].difference(TOWERS.buffer(.40)).difference(CUBEP.buffer(.3)) for l in (1, 2, 3)}
UNITS = {1: [], 2: [], 3: []}; FRONT = {1: [], 2: [], 3: []}                                               # FRONT = parts of the boundary of PUB that are not closed with a wall
def place(l, a, b, depth, id=None, he=None, en=None, kind=None, **o):
    """one shop between a and b (public side on the right); makes it as deep as fits, at most depth"""
    he, en, kind, o = real(AZRIELI, id, he, en, kind, o); depth = min(depth, 4.6) if kind == 'stall' else depth; L = hypot(b[0]-a[0], b[1]-a[1]); t = ((b[0]-a[0])/L, (b[1]-a[1])/L); n = (-t[1], t[0]); FRONT[l].append((a, b)); need = {'closed': .5, 'display': 1.4, 'soon': .5, 'art': .4}.get(kind)
    R = lambda d: Polygon([(a[0]+t[0]*u+n[0]*v, a[1]+t[1]*u+n[1]*v) for u, v in ((.02, .25), (L-.02, .25), (L-.02, d), (.02, d))])
    if need is None:
        free = OUT[l].difference(PUB[l].buffer(-.02)).difference(unary_union([u['room'].buffer(-.01) for u in UNITS[l]]) if UNITS[l] else Polygon()); d = depth
        while d > 1.2 and R(d).difference(free).area > .02: d -= .1
        need = round(d, 2)
    u = dict(l=l, a=a, b=b, w=L, d=need, id=id, he=he, en=en, kind=kind, o=({('style' if k == 'art' else k): v for k, v in o.items()}), room=R(need)); UNITS[l].append(u); return u
def row(l, a, b, depth, units, f=xy):
    """shops side by side from a to b; unit = (weight, id, he, en, kind, {options}) or a number for a piece of wall"""
    a, b = f(*a), f(*b); W = sum(u if isinstance(u, (int, float)) else u[0] for u in units); s = 0.
    for u in units:
        w = u if isinstance(u, (int, float)) else u[0]; p, q = lerp(a, b, s/W), lerp(a, b, (s+w)/W); s += w
        if not isinstance(u, (int, float)): place(l, p, q, (u[5] if len(u) > 5 else {}).pop('depth', depth) if len(u) > 5 else depth, *u[1:5], **(u[5] if len(u) > 5 else {}))
DEN = ['#2f4a6d', '#1f2f4a', '#6f8fb0', '#e8e4da', '#8a5a3a', '#20242c', '#a9bccb']; MEN = ['#20242c', '#3a4452', '#6b6f73', '#8a7a68', '#f0ece4', '#5a3a2e', '#2f4038']; KID = ['#f2b632', '#ef7fa8', '#5bb0d8', '#7cc27a', '#e8743b', '#f6f6f2', '#a884c8']; SILK = ['#f0d8d8', '#20202a', '#a83a52', '#f4ede4', '#c9a0b0', '#4a3a58']
# ---------------------------------------------------------------- level 1
row(1, (482., SN), (538., SN), 11., [(9.6, 'lumari', 'לומארי', 'Lumari', 'fashion', dict(accent='#c9a08a')), (9.0, 'pairs', 'שני זוגות', 'Two Pairs', 'shoes'), (9.2, 'vered', 'ורד ואגוז', 'Vered & Egoz', 'cosmetics'), (9.2, 'cellulariko', 'סלולריקו', 'Cellulariko', 'tech'), (10., 'haglima', 'הגלימה', 'HaGlima', 'display', dict(what='fashion', accent='#23303a', bg='#1c1f26', fg='#e8d8b8')), (9.0, 'tiktuk', 'תקתוק', 'Tiktuk', 'display', dict(what='bottles', bg='#101c2a', fg='#d8e4ee', accent='#1c2f44'))], sw)
row(1, (538.6, SS), (482.2, SS), 5.4, [(8.0, 'zgugit', 'זגוגית', 'Zgugit Optics', 'optic'), (7.6, 'netif', 'נטיף זהב', 'Netif Zahav', 'jewel'), (12.4, 'lobby_tri', 'המגדל המשולש', 'Triangle Tower', 'lobby'), (7.6, 'perach', 'פרח בר', 'Perach Bar', 'flowers'), (8.0, 'tavlin', 'עלה ותבלין', 'Leaf & Spice', 'tea'), (8.2, 'penguin', 'גלידה פינגווין ורוד', 'Pink Penguin', 'icecream')], sw)
row(1, (481.6, SS), (464.2, SS), 12.5, [(11.2, 'marathon', 'מרתון 43', 'Marathon 43', 'sport', dict(depth=11.)), (6.2, 'art21', None, None, 'art', dict(art='posters'))], sw)
def facet(l, i, depth, *u, **o): return place(l, RV[(i+1) % 10], RV[i], depth, *u, **o)                       # side i of the rotunda
def face(l, k, depth, *u, **o): return place(l, HV[(k+1) % 12], HV[k], depth, *u, **o)                       # side k of the round hall, its middle looks to 285 + 30 k degrees
facet(1, 1, 4.2, 'nichoach', 'ניחוח', 'Nichoach', 'display', what='bottles', accent='#3a2a4a', bg='#1c1424', fg='#e8c8f0'); facet(1, 2, 4.3, 'lobby_round', 'המגדל העגול', 'Round Tower', 'lobby'); facet(1, 3, 4.2, 'kisui', 'כיסוי לכל', 'Case for All', 'display', what='bags', accent='#d9a13b', bg='#f2b632', fg='#22252b')
facet(1, 5, 1., 'art0', None, None, 'art', art='green'); facet(1, 6, 10.5, 'bokeror', 'קפה בוקר-אור', 'Boker-Or', 'cafe'); facet(1, 7, 7.4, 'lahmania', 'הלחמנייה החמה', 'The Warm Bun', 'bakery')
row(1, (XW, 181.4), (XW, 259.), 11., [(8.4, 'lollipop', 'סוכרייה על מקל', 'Lollipop', 'sweets', dict(depth=6.4)), (8.4, 'neyar', 'נייר ודבק', 'Paper & Glue', 'display', dict(what='books', accent='#c25b34', bg='#355e48', fg='#f4ead2')), 0.4, (10.4, 'hadaf', 'הדף המקופל', 'The Folded Page', 'books'), (9.6, 'kokoriko', 'קוקו ריקו צעצועים', 'Kokoriko Toys', 'toys'), (9.2, 'pitzpon', "פיצפון ושות'", 'Pitzpon & Co', 'display', dict(what='kids', accent='#8ad0f0', bg='#ffe08a', fg='#c0392b')), (9.2, 'tchelet', 'תכלת דנים', 'Tchelet Denim', 'fashion', dict(pal=DEN, bg='#22405e', fg='#ffffff', accent='#2f4a6d', head='#d9dee2', post=WOODM)), (8.0, 'soon1', 'בקרוב', 'Opening soon', 'soon'), (11.8, 'sir', 'סיר וקרש', 'Pot & Board', 'home')])
row(1, (XE, 250.), (XE, 206.6), 11., [(10.4, 'volt', 'וולט ואמפר', 'Volt & Amper', 'tech', dict(phones=False, bg='#c0392b', fg='#ffffff', accent='#c0392b', stripe='#ff7a60')), (8.6, 'pixel', 'פיקסל', 'Pixel Games', 'display', dict(what='screens', accent='#46207a', bg='#1a1030', fg='#ff7ad9')), (8.6, 'art17', None, None, 'art', dict(art='mural')), (8.0, 'ketze', 'מספרת הקצה', 'HaKatze Hair', 'salon', dict(depth=8.6)), (7.8, 'win1', 'לומארי', 'Lumari', 'display', dict(what='fashion', accent='#c9a08a', bg='#f3f0ea', fg='#1c1c20'))])
row(1, (XE, 266.3), (XE, 258.9), 9., [(7.4, 'art18', None, None, 'art', dict(art='posters'))])
face(1, 1, 9., 'win2', 'מזוודה קלה', 'Light Suitcase', 'display', what='bags', accent='#22405e', bg='#22405e', fg='#f2b632'); face(1, 2, 9.4, 'migdalbank', 'בנק המגדל', 'Bank HaMigdal', 'bank'); face(1, 3, 9., 'wc1', 'שירותים', 'Toilets', 'wc'); face(1, 4, 9., 'soon2', 'בקרוב', 'Opening soon', 'soon')
face(1, 5, 11., 'tiyul', 'טיסה נעימה', 'Pleasant Flight', 'agency'); face(1, 6, 11., 'win3', 'בית פשתן', 'Beit Pishtan', 'display', what='home', accent='#c8b08a', bg='#f4f0e6', fg='#5a4a3a'); face(1, 7, 9., 'hatul', 'חתול ושק', 'Cat & Sack', 'display', what='toys', accent='#3da35d', bg='#3da35d', fg='#ffffff'); face(1, 8, 6., 'closed1', 'סגור לרגל שיפוצים', 'Closed', 'closed'); face(1, 9, 5.4, 'win4', 'מרתון 43', 'Marathon 43', 'display', what='sport', accent='#e23b3b', bg='#e23b3b', fg='#ffffff')
row(1, (419.8, 421.5), (438.7, 421.5), 19.4, [(18.9, 'agala', 'העגלה המלאה', 'The Full Cart', 'market')], se)
row(1, (427.4, 410.), (411., 410.), 12., [(9.8, 'briuta', 'בריאותא פארם', 'Briuta Pharm', 'pharmacy', dict(depth=11.)), (6.6, 'art19', None, None, 'art', dict(art='posters'))], se)
row(1, (438.7, 421.5), (438.7, 399.5), 11., [(12.4, 'art20', None, None, 'art', dict(art='mural')), (9.6, 'soon3', 'בקרוב', 'Opening soon', 'soon')], se)
# ---------------------------------------------------------------- level 2
row(2, (482., SN), (538., SN), 11., [(9.4, 'mizvada', 'מזוודה קלה', 'Light Suitcase', 'travel'), (9.4, 'kfitza', 'קפיצה', 'Kfitza Sneakers', 'display', dict(what='sport', accent='#c6ccd2', bg='#1f2229', fg='#c6f03a')), (9.4, 'art22', None, None, 'art', dict(art='green')), (9.4, 'dune', 'דיונה', 'Dune Outdoor', 'display', dict(what='sport', accent='#5b6f4a', bg='#4a5a3a', fg='#f2e6c8')), (9.2, 'soon4', 'בקרוב', 'Opening soon', 'soon'), (9.2, 'win6', 'תקתוק', 'Tiktuk', 'display', dict(what='bottles', accent='#1c2f44', bg='#101c2a', fg='#d8e4ee'))], sw)
row(2, (538.6, SS), (482.2, SS), 5.4, [(8.4, 'win7', 'ורד ואגוז', 'Vered & Egoz', 'display', dict(what='bottles', accent='#e9b7c4', bg='#f7dfe4', fg='#8a2f4c')), (9., 'perah2', 'פעמון', "Pa'amon Gifts", 'display', dict(what='home', accent='#7a3440', bg='#7a3440', fg='#f4ead2')), (12., 'art1', None, None, 'art'), (9., 'win8', 'סוליה', 'Sulya', 'display', dict(what='bags', accent='#8a5a3a', bg='#3a2418', fg='#f2d8b0')), (9., 'closed2', 'סגור', 'Closed', 'closed'), (8.4, 'art25', None, None, 'art', dict(art='posters'))], sw)
row(2, (481.6, SS), (464.2, SS), 12.5, [(8.7, 'meshi', 'משי לילה', 'Meshi Layla', 'display', dict(what='fashion', bg='#2a1a26', fg='#f0c8d8', accent='#7a3a52')), (8.7, 'art23', None, None, 'art', dict(art='mural'))], sw)
facet(2, 1, 4., 'art24', None, None, 'art', art='slats'); facet(2, 2, 4., 'win11', 'דיונה', 'Dune Outdoor', 'display', what='fashion', accent='#5b6f4a', bg='#4a5a3a', fg='#f2e6c8'); facet(2, 3, 4., 'win12', 'זגוגית', 'Zgugit', 'display', what='bags', accent='#2f5d82', bg='#ffffff', fg='#2f5d82')
facet(2, 5, 8., 'closed3', 'סגור', 'Closed', 'closed'); facet(2, 6, 9., 'tzlil', 'צליל זך', 'Tzlil Zach', 'display', what='screens', bg='#f4f4f0', fg='#22252b', accent='#3a3f48'); facet(2, 7, 8., 'win13', 'קוקו ריקו', 'Kokoriko', 'display', what='toys', accent='#f2b632', bg='#f2b632', fg='#b3261e')
row(2, (XW, 181.4), (XW, 242.5), 11., [(8.2, 'closed4', 'סגור', 'Closed', 'closed'), (8.2, 'win14', 'תכלת', 'Tchelet', 'display', dict(what='fashion', accent='#2f4a6d', bg='#22405e', fg='#ffffff')), (8.0, 'art2', None, None, 'art'), (9.2, 'savta', 'של סבתא', "Savta's Attic", 'gifts', dict(bg='#8a5a3a', fg='#fff0d8')), (9.2, 'win15', 'בית פשתן', 'Beit Pishtan', 'display', dict(what='home', accent='#c8b08a', bg='#f4f0e6', fg='#5a4a3a')), (9.2, 'zohar', 'זוהר', 'Zohar Lighting', 'display', dict(what='home', accent='#3a3f48', bg='#22252b', fg='#ffd98a')), (9.1, 'soon5', 'בקרוב', 'Opening soon', 'soon')])
row(2, (XW, 249.3), (XW, 266.3), 10., [(8.5, 'win16', 'קפיצה', 'Kfitza', 'display', dict(what='sport', accent='#c6f03a', bg='#1f2229', fg='#c6f03a')), (8.5, 'art3', None, None, 'art')])
row(2, (XE, 266.3), (XE, 206.6), 11., [(8.5, 'closed5', 'סגור', 'Closed', 'closed'), (8.6, 'yareach', 'ירח מלא', 'Full Moon Baby', 'display', dict(what='kids', accent='#a8c8e8', bg='#f4f8fc', fg='#3a5a8a')), (8.5, 'win17', 'הדף המקופל', 'The Folded Page', 'display', dict(what='books', accent='#d9c9ae', bg='#22405e', fg='#f6e7c1')), (8.5, 'art4', None, None, 'art'), (8.5, 'win18', 'וולט ואמפר', 'Volt & Amper', 'display', dict(what='screens', accent='#2b2f36', bg='#c0392b', fg='#ffffff')), (8.5, 'soon6', 'בקרוב', 'Opening soon', 'soon'), (8.6, 'art26', None, None, 'art', dict(art='mural'))])
for k, u in ((1, ('closed6', 'סגור', 'Closed', 'closed')), (2, ('win20', 'מיתר', 'Meitar', 'display')), (3, ('wc2', 'שירותים', 'Toilets', 'wc')), (4, ('soon7', 'בקרוב', 'Opening soon', 'soon')), (5, ('oto', 'אוטו מתנות', 'Gift Truck', 'display')), (6, ('win21', 'אוטו מתנות', 'Gift Truck', 'display')), (7, ('closed7', 'סגור', 'Closed', 'closed')), (8, ('closed22', 'סגור', 'Closed', 'closed')), (9, ('soon8', 'בקרוב', 'Opening soon', 'soon')), (10, ('win23', 'שני זוגות', 'Two Pairs', 'display'))): face(2, k, 9., *u, **{'win20': dict(what='books', accent='#3a3440', bg='#1f2229', fg='#f2b632'), 'oto': dict(what='toys', accent='#8a55b5', bg='#8a55b5', fg='#ffffff'), 'win21': dict(what='toys', accent='#355e48', bg='#355e48', fg='#f4ead2'), 'win22': dict(what='fashion', accent='#23303a', bg='#1c1f26', fg='#e8d8b8'), 'win23': dict(what='bags', accent='#7c2d2d', bg='#7c2d2d', fg='#fff4e0')}.get(u[0], {}))
row(2, (411., 421.5), (450.8, 421.5), 11., [8.6, (9.4, 'win24', 'מיתר', 'Meitar', 'display', dict(what='screens', accent='#46207a', bg='#1a1030', fg='#ff7ad9')), (9.4, 'closed8', 'סגור', 'Closed', 'closed'), (9.4, 'soon9', 'בקרוב', 'Opening soon', 'soon'), 3.], se)
row(2, (450.8, 410.), (410.4, 410.), 11., [3., (9.4, 'soon25', 'בקרוב', 'Opening soon', 'soon'), (9.4, 'art5', None, None, 'art'), (9.4, 'win26', 'פרח בר', 'Perach Bar', 'display', dict(what='plants', accent='#3f6b4a', bg='#2f5a3f', fg='#f7e3c8')), 9.2], se)
# ---------------------------------------------------------------- level 3: food court in the round hall, cinema, cafe
FOOD = [('falafel', 'פלאפל הסבתא של גדי', "Gadi's Grandma Falafel", dict(bg='#2f7a3f', fg='#ffe9a8', accent='#2f7a3f', tiles='#e8f0d8', what='fry')), ('burger', 'בורגר בלגן', 'Balagan Burger', dict(bg='#c0392b', fg='#ffe08a', accent='#c0392b', tiles='#f4e6d0', what='grill')), ('sushi', 'סושי צפרדע', 'Frog Sushi', dict(bg='#1f2a22', fg='#9be07a', accent='#24382a', tiles='#dfe8dc', what='sushi')), ('mitz', 'מיץ פצץ', 'Mitz Patzatz', dict(bg='#f2902a', fg='#ffffff', accent='#f2902a', tiles='#fdf0d8', what='juice')),
        ('pizza', 'פיצה מגדל', 'Tower Pizza', dict(bg='#1f6f3f', fg='#ffffff', accent='#b3261e', tiles='#f6efe2', what='pizza')), ('shawarma', 'שווארמה מסתובבת', 'Round & Round', dict(bg='#8a2f1c', fg='#ffd98a', accent='#8a2f1c', tiles='#f2e2c4', what='spit')), ('wok', 'ווק שמח', 'Happy Wok', dict(bg='#d9a13b', fg='#7a1c1c', accent='#7a1c1c', tiles='#f4e0c0', what='wok')), ('salad', 'ירוק בקערה', 'Green Bowl', dict(bg='#e6f2d4', fg='#2f6a34', accent='#7cb342', tiles='#eef6e2', what='salad')), ('hummus', 'חומוס הגרגר', 'The Chickpea', dict(bg='#c9a45a', fg='#3a2418', accent='#c9a45a', tiles='#f6ecd2', what='fry')), ('schnitzel', 'שניצל אלוף', 'Schnitzel Aluf', dict(bg='#22405e', fg='#ffd23a', accent='#22405e', tiles='#e8e6da', what='fry'))]
for k, (i, h, e, o) in enumerate(FOOD): face(3, k+1, 4.6, i, h, e, 'stall', front=world(30, srgb('#ffe2c4')) if k % 3 == 0 else world(29, srgb(o['tiles'])) if k % 3 == 1 else plain(1, srgb(o['accent'])), pal={'falafel': ('#8a5a26', '#7cb342', '#e23b3b', '#f4efe4'), 'burger': ('#c98a3e', '#7cb342', '#c0392b', '#f2d23a'), 'sushi': ('#f4efe4', '#1f2a22', '#e8743b', '#ef8f8f'), 'mitz': ('#f2902a', '#e23b5a', '#7cb342', '#f2d23a'), 'pizza': ('#e8743b', '#f2d23a', '#c0392b', '#7cb342'), 'shawarma': ('#8a4a26', '#e8d3a0', '#7cb342', '#e23b3b'), 'wok': ('#c9762c', '#7cb342', '#e23b3b', '#f0d9a8'), 'salad': ('#7cb342', '#4f8040', '#e23b3b', '#f2d23a'), 'hummus': ('#e8d3a0', '#d9b06a', '#7cb342', '#c0392b'), 'schnitzel': ('#d99a3e', '#c98a3e', '#f4efe4', '#7cb342')}[i], **o)
row(3, (482., SN), (538., SN), 10., [(9.4, 'win27', 'מרתון 43', 'Marathon 43', 'display', dict(what='sport', accent='#e23b3b', bg='#e23b3b', fg='#ffffff')), (9.4, 'soon10', 'בקרוב', 'Opening soon', 'soon'), (9.4, 'art6', None, None, 'art'), (9.4, 'closed10', 'סגור', 'Closed', 'closed'), (9.2, 'soon28', 'בקרוב', 'Opening soon', 'soon'), (9.2, 'art7', None, None, 'art')], sw)
row(3, (538.6, SS), (482.2, SS), 5.2, [(9.4, 'closed11', 'סגור', 'Closed', 'closed'), (9.4, 'art8', None, None, 'art'), (9.4, 'win29', 'סלולריקו', 'Cellulariko', 'display', dict(what='screens', accent='#2b6cb0', bg='#101820', fg='#7fe0ff')), (9.4, 'soon11', 'בקרוב', 'Opening soon', 'soon'), (9.4, 'art9', None, None, 'art'), (9.4, 'closed12', 'סגור', 'Closed', 'closed')], sw)
row(3, (481.6, SS), (464.2, SS), 12.5, [(17.4, 'gym', 'מועדון גובה 17', 'Height 17 Gym', 'gym', dict(depth=9.))], sw)
facet(3, 1, 4., 'art10', None, None, 'art'); facet(3, 2, 4., 'win30', 'ניחוח', 'Nichoach', 'display', what='bottles', accent='#3a2a4a', bg='#1c1424', fg='#e8c8f0'); facet(3, 3, 4., 'art11', None, None, 'art')
facet(3, 5, 9., 'closed13', 'סגור', 'Closed', 'closed'); facet(3, 6, 9.5, 'mirpeset', 'קפה המרפסת', 'Balcony Cafe', 'cafe', bg='#2f5a3f', fg='#f7e3c8', accent='#d8a08a'); facet(3, 7, 9., 'closed14', 'סגור', 'Closed', 'closed')
row(3, (XW, 181.4), (XW, 266.3), 10., [(8.4, 'win31', 'הדף המקופל', 'The Folded Page', 'display', dict(what='books', accent='#d9c9ae', bg='#22405e', fg='#f6e7c1')), (8.4, 'art12', None, None, 'art'), (8.5, 'closed15', 'סגור', 'Closed', 'closed'), (8.5, 'win32', 'קוקו ריקו', 'Kokoriko', 'display', dict(what='toys', accent='#f2b632', bg='#f2b632', fg='#b3261e')), (8.5, 'soon12', 'בקרוב', 'Opening soon', 'soon'), (8.5, 'art13', None, None, 'art'), (8.5, 'soon33', 'בקרוב', 'Opening soon', 'soon'), (8.5, 'closed16', 'סגור', 'Closed', 'closed'), (8.5, 'wc3', 'שירותים', 'Toilets', 'wc'), (8.6, 'art14', None, None, 'art')])
row(3, (XE, 266.3), (XE, 206.6), 10., [(8.5, 'art15', None, None, 'art'), (8.6, 'closed17', 'סגור', 'Closed', 'closed'), (8.5, 'win34', 'עלה ותבלין', 'Leaf & Spice', 'display', dict(what='bottles', accent='#8a4a2a', bg='#5a2a1a', fg='#f2d08a')), (8.5, 'soon13', 'בקרוב', 'Opening soon', 'soon'), (8.5, 'art16', None, None, 'art'), (8.5, 'win35', 'שני זוגות', 'Two Pairs', 'display', dict(what='bags', accent='#7c2d2d', bg='#7c2d2d', fg='#fff4e0')), (8.6, 'closed18', 'סגור', 'Closed', 'closed')])
row(3, (411., 421.5), (425., 421.5), 9., [14.], se); 
FLOOR = {l: PUB[l].difference(VOID[l]) if l in VOID else PUB[l] for l in (1, 2, 3)}
if __name__ == '__main__':                                       # drawing of the three levels
    from PIL import Image, ImageDraw
    k = 7.; W, H = int((612-452)*k), int((316-84)*k); im = Image.new('RGB', (W*3, H), 'white')
    for q, l in enumerate((1, 2, 3)):
        d = ImageDraw.Draw(im); X = lambda p: (q*W+(p[0]-452)*k, (316-p[1])*k); dp = lambda g, **o: [d.polygon([X(c) for c in p.exterior.coords], **o) for p in polys(g)]
        dp(PODIUM, fill='#e6e6e6', outline='black'); dp(TOWERS, fill='#c8d4e6', outline='black'); dp(OUT[l], fill='#f2f2ea'); dp(PUB[l], fill='#ffe9c0', outline='#c08000')
        if l in VOID: dp(VOID[l], fill='#ffffff', outline='#0060c0')
        for u in UNITS[l]:
            c = {'closed': '#999', 'display': '#8fd0f0', 'art': '#e0b0e0', 'soon': '#bbb', 'lobby': '#c0a080', 'wc': '#60a0ff'}.get(u['kind'], '#9fe08f'); dp(u['room'] if u['kind'] not in ('art',) else LineString([u['a'], u['b']]).buffer(.3), fill=c, outline='#333'); m = X(u['room'].centroid.coords[0]); d.text((m[0]-22, m[1]-5), f"{u['id']} {u['w']:.0f}x{u['d']:.0f}", fill='black')
    im.save(sys.argv[1]); print({l: (len(UNITS[l]), round(PUB[l].area), round(FLOOR[l].area)) for l in (1, 2, 3)})
    for l in (1, 2, 3):
        for u in UNITS[l]:
            if u['kind'] not in ('art', 'closed', 'display', 'soon') and u['d'] < 5: print('shallow', l, u['id'], round(u['w'], 1), u['d'])
        R = [u for u in UNITS[l] if u['kind'] != 'art']
        for i in range(len(R)):
            for j in range(i):
                a = R[i]['room'].intersection(R[j]['room']).area
                if a > .05: print('overlap', l, R[i]['id'], R[j]['id'], round(a, 2))
            a = R[i]['room'].difference(OUT[l].buffer(.02)).area
            if a > .1: print('outside', l, R[i]['id'], round(a, 2))
