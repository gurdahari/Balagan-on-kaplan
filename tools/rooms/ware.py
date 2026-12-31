#!/usr/bin/env python3
"""Goods of special shops, for the painted fronts of Dizengoff Center and the rooms behind them: LEGO boxes, comics, games, shoes, glasses, jewels, bags, plants, sweets, guitars ...
What each shop sells is written on its own page in the list of the Center (www.dizengof-center.co.il/shops, 31 Dec 2026). Drawn here with the pen of goods.py; names of makers and titles are the real ones,
covers and packets are not copied. Fonts: Google Fonts, SIL OFL 1.1; icons: Material Icons, Apache 2.0.
    python3 tools/rooms/ware.py <folder with the fonts> [folder for the result = game/assets/tex]
writes ware.webp (2048 wide) and ware.json: h = height in pixels, cells = name -> [x, y, w, h] in pixels, sets = group -> [[name, width, height, depth in cm, main colour], ...] as in goods.json,
row = group -> [height of one shelf in m, 1 = things without a box on white: the wall shows through]."""
import os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'goods.py'), encoding='utf8').read().split('\ncells, sets, items = ')[0], 'goods.py', 'exec'))
R = random.Random(7); items, sets, row = [], {}, {}
FD_ = {'anton': 'anton-400', 'black': 'archivo-black-400', 'bowlby': 'bowlby-one-400', 'cinzel': 'cinzel-800', 'mont': 'montserrat-800', 'monti': 'montserrat-800i', 'mont5': 'montserrat-500', 'play9': 'playfair-display-900', 'titan1': 'titan-one-400', 'rok': 'rokkitt-700', 'paci': 'pacifico-400', 'lob': 'lobster-400', 'dirt': 'rubik-dirt-400', 'amat': 'amatic-sc-700', 'yellow': 'yellowtail-400'}
FILES |= {k: (os.path.join(TTF, f+'.ttf'), 0) for k, f in FD_.items()}
def put(group, c, cm, h=None, see=0, col=None):
    """one more picture of a group; h = height of its shelf, see = the wall shows through the white"""
    im = c.done(); n = group+str(len(sets.get(group, []))); items.append((n, im)); sets.setdefault(group, []).append([n, *cm, col or '#%02x%02x%02x' % im.resize((1, 1), Image.BOX).getpixel((0, 0))])
    if h: row[group] = [h, see]
W, K, INK = '#ffffff', '#16161a', '#26262b'
cos, sin, pi = math.cos, math.sin, math.pi
def star(c, x, y, r, col, n=5, q=.42, a=-pi/2): return c.poly([(x+cos(a+i*pi/n)*r*(q if i%2 else 1), y+sin(a+i*pi/n)*r*(q if i%2 else 1)) for i in range(2*n)], col)
def sm(P, n=7):
    """closed soft line through the points"""
    o = []; L = len(P)
    for i in range(L):
        a, b, d, e = P[i-1], P[i], P[(i+1) % L], P[(i+2) % L]
        for j in range(n): t = j/n; o.append(tuple(.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(3*b[k]-a[k]-3*d[k]+e[k])*t**3) for k in (0, 1)))
    return o
def arcp(x, y, rx, ry, a, b, n=18): return [(x+cos(a+(b-a)*i/n)*rx, y+sin(a+(b-a)*i/n)*ry) for i in range(n+1)]
def skyline(c, y0, w, col, lit='#ffe08a', s=5):
    q = random.Random(s); x = 0
    while x < w: a = q.randint(6, 13); h = q.randint(12, 34); c.box(x, y0-h, a, h+40, col); [c.box(x+1.6+i*3, y0-h+3+j*4, 1.5, 2, lit) for i in range(int(a/3)-1) for j in range(int(h/4)-1) if q.random() < .45]; x += a+1
def skull(c, x, y, r, col=W, eye=K): c.oval(x, y, r, r*.92, col); c.box(x-r*.52, y+r*.5, r*1.04, r*.62, col, r*.12); [c.oval(x+s*r*.38, y+r*.08, r*.25, r*.28, eye) for s in (-1, 1)]; c.poly([(x, y+r*.32), (x-r*.12, y+r*.56), (x+r*.12, y+r*.56)], eye); [c.line([(x+k*r*.22, y+r*.78), (x+k*r*.22, y+r*1.1)], eye, r*.05) for k in (-1, 0, 1)]
# ---------------------------------------------------------------- LEGO: what the box shows is built of bricks
PAL = dict(r='#d8262c', y='#f7c81e', b='#1c62b8', g='#3aa24a', n='#1f6a34', w='#f4f4f2', k='#1b1c1f', s='#a3a8ac', d='#5c6166', o='#f07c1e', t='#8a5a34', c='#e6cfa0', p='#f39ac0', l='#a8dcf2', m='#c82a86', v='#7a4ab8')
def bricks(c, G, x, y, u):
    L = G.strip('\n').split('\n'); w = max(map(len, L)); x -= w*u/2; y -= len(L)*u*.92/2
    for j, l in enumerate(L):
        for i, ch in enumerate(l):
            if ch == ' ': continue
            a = PAL[ch]; X, Y = x+i*u, y+j*u*.92; c.box(X, Y, u+.2, u*.92+.2, a); c.box(X, Y+u*.78, u+.2, u*.14, dark(a, .8)); c.box(X+u-.5, Y, .5, u*.92, dark(a, .86))
            if j == 0 or i >= len(L[j-1]) or L[j-1][i] == ' ': c.box(X+u*.2, Y-u*.2, u*.6, u*.24, light(a, .18))
def legologo(c, x, y, s): c.box(x, y, s, s, '#d8131b', s*.06); c.word(x+s/2, y+s*.52, 'LEGO', 'titan1', s*.38, W, out=(s*.035, '#111111'), maxw=s*.9, skew=.12)
CAR = '    kkkkk\n   kllkllk\n rrrrrrrrrrr\nyrrrrrrrrrrrr\n ddkkrrrrkkdd\n  kk    kk'; HOUSE = '     tt\n   rrrrrr\n  rrrrrrrr\n  cclcclcc  n\n  cccccccc nnn\n  cctclccc  t\n ggggggggggggg'; SHIP = 's         s\nsd  www  ds\nrwwwwlwwwwwr\nsd  www  ds\ns   oyo   s'
FLOWER = '  pp mm\n ppyypmm yy\n  pp mmy oyy\n   n  n  yy\n n n nn n\n  nnnnnn\n   tttt\n   tttt'; DRAGON = '         gg\n  g    gggrg\n gg gg gggggy\nggggggggg\n ggggggg\n gg  gg\n yy  yy'; CASTLE = 's s   s s\nsss s sss\nslssssslss\nsssskksssb\nsssskkssss\nggggggggggg'; TRAIN = '      dd\n  kkk  d\n  klkbbbbbb\n  kkkbbbbbb\n rrrrrrrrrrr\n kk kk kk kk'
ROBOT = '    y\n   sss\n   lsl\n bbbbbbb\n b bbb b\n s bsb s\n   s s\n  dd dd'; RACER = '      vvv\n kk  vvllv   k\n vvvvvvvvvvvvk\nyvvwwvvvvwwvvv\n  kkk    kkk\n  ksk    ksk'; ROCKET = '     w\n    www\n    wlw\n    www\n    wrw\n   rwwwr\n   r oo r\n     y'
for t, a, b, G, n, age in (('CITY', '#1f7fd0', '#8fd0f2', CAR, 317, '6+'), ('CREATOR 3in1', '#2a9a8a', '#c8ecd0', HOUSE, 564, '9+'), ('STAR WARS', '#0d1020', '#2b3a6a', SHIP, 761, '9+'), ('BOTANICALS', '#1b1b1e', '#3a3a40', FLOWER, 756, '18+'), ('NINJAGO', '#8a1420', '#f0862a', DRAGON, 820, '9+'), ('ICONS', '#17171a', '#46464e', CASTLE, 4514, '18+'), ('CITY', '#1a5aa8', '#bfe2f4', TRAIN, 764, '7+'), ('TECHNIC', '#20242a', '#7a828a', ROBOT, 933, '10+'), ('SPEED CHAMPIONS', '#e23a1c', '#f7b32a', RACER, 292, '9+'), ('CITY SPACE', '#1c1c5a', '#7a4ab8', ROCKET, 422, '7+'), ('DUPLO', '#f4b81c', '#fbe28a', HOUSE.replace('c', 'g').replace('n', 'b'), 58, '2+'), ('FRIENDS', '#8a4ab0', '#f2a8d0', HOUSE.replace('c', 'p').replace('r', 'v'), 688, '8+')):
    c = C(116, 84); c.grad(0, 0, 116, 84, a, b); c.oval(66, 74, 46, 9, mix(b, '#000000', .18)); bricks(c, G, 66, 47, 5.4); legologo(c, 4, 4, 23); c.word(14 if len(t) < 9 else 30, 35 if len(t) < 9 else 11, t, 'black', 7.5 if len(t) < 9 else 8, W, out=(.7, dark(a, .55)), maxw=24 if len(t) < 9 else 80) if len(t) < 9 else c.word(72, 11, t, 'black', 9, W, out=(.7, dark(a, .55)), maxw=80)
    c.box(4, 62, 17, 9, dark(a, .5), 1.5); c.txt(12.5, 66.5, age, 'mont', 6.5, W); c.txt(12.5, 77, str(n), 'mont', 6, W, maxw=20); put('lego', c, [35, 25.4, 7], .33)
# ---------------------------------------------------------------- comics and manga
def bat(c, x, y, r, col): c.poly(sm([(x, y-r*.18), (x+r*.12, y-r*.34), (x+r*.2, y-r*.12), (x+r*.5, y-r*.30), (x+r, y-r*.36), (x+r*.78, y+r*.06), (x+r*.5, y+r*.02), (x+r*.28, y+r*.22), (x, y+r*.42), (x-r*.28, y+r*.22), (x-r*.5, y+r*.02), (x-r*.78, y+r*.06), (x-r, y-r*.36), (x-r*.5, y-r*.30), (x-r*.2, y-r*.12), (x-r*.12, y-r*.34)], 4), col)
def web(c, x, y, r, col, a0=0, a1=pi/2): n = 6; [c.line([(x, y), (x+cos(a0+(a1-a0)*i/n)*r, y+sin(a0+(a1-a0)*i/n)*r)], col, .7) for i in range(n+1)]; [c.line([(x+cos(a0+(a1-a0)*i/n)*r*k, y+sin(a0+(a1-a0)*i/n)*r*k) for i in range(n+1)], col, .6) for k in (.25, .45, .65, .85)]
def hero(c, x, y, h, suit, cape, skin='#e2b48c', mask=None):
    """somebody of nobody's making: legs apart, fists at the hips, a cape"""
    u = h/10; c.poly(sm([(x-u*1.0, y-u*7.6), (x+u*1.0, y-u*7.6), (x+u*3.0, y-u*.6), (x, y-u*1.6), (x-u*3.0, y-u*.2)], 5), cape); [c.poly([(x+s*u*.15, y-u*4.4), (x+s*u*1.0, y-u*4.4), (x+s*u*1.9, y), (x+s*u*.9, y)], suit) for s in (-1, 1)]; c.poly([(x-u*1.5, y-u*7.7), (x+u*1.5, y-u*7.7), (x+u*.95, y-u*4.2), (x-u*.95, y-u*4.2)], suit)
    for s in (-1, 1): c.line([(x+s*u*1.35, y-u*7.3), (x+s*u*2.5, y-u*5.9), (x+s*u*1.2, y-u*4.7)], suit, u*.72)
    c.oval(x, y-u*8.7, u*.85, u*1.05, skin); c.box(x-u*.85, y-u*9.2, u*1.7, u*.7, mask or suit); c.poly([(x-u*.9, y-u*8.9), (x-u*.7, y-u*9.9), (x+u*.7, y-u*9.9), (x+u*.9, y-u*8.9)], mask or '#2a1a10')
def burst(c, x, y, r, a, b, n=14): star(c, x, y, r, a, n, .72); star(c, x, y, r*.8, b, n, .74)
def m_bat(c): c.oval(31, 52, 22, 22, '#f2c61e'); bat(c, 31, 52, 19, K); skyline(c, 94, 62, '#0c0c12')
def m_web(c): web(c, 62, 26, 78, '#5a0a10', pi/2, pi); hero(c, 24, 90, 48, '#c21a22', '#1c3a8a', mask='#c21a22')
def m_x(c): c.oval(31, 58, 25, 25, '#111111', 4); c.line([(15, 40), (47, 76)], '#111111', 5); c.line([(47, 40), (15, 76)], '#111111', 5)
def m_pow(c): burst(c, 31, 58, 29, '#f2c61e', '#d8262c'); c.word(31, 58, 'POW!', 'bowlby', 15, W, out=(1.2, '#111111'), turn=10, maxw=44)
def m_smile(c): c.oval(31, 60, 23, 23, '#f7d21e'); [c.oval(31+s*8, 53, 2.6, 5, K) for s in (-1, 1)]; c.line(arcp(31, 58, 14, 14, .25, pi-.25), K, 2.2); c.poly(sm([(17, 40), (24, 47), (27, 58), (22, 55), (17, 47)]), '#c21a22')
def m_moon(c): c.oval(42, 46, 13, 13, '#f4ecd0'); c.oval(37, 43, 11.5, 11.5, '#33256a'); hero(c, 28, 92, 38, '#111118', '#1b1440', '#d8d2e8')
def m_shield(c): [c.oval(31, 58, r, r, k) for r, k in ((26, '#c21a22'), (20, W), (14.5, '#c21a22'), (9.5, '#1c4aa0'))]; star(c, 31, 58, 9, W)
def m_bolt(c): c.oval(31, 58, 24, 24, W); c.poly([(37, 34), (17, 62), (29, 60), (23, 84), (46, 53), (33, 55)], '#f2b41e')
def m_skull(c): skull(c, 31, 56, 19)
def m_space(c): [c.oval(R.uniform(2, 60), R.uniform(24, 90), .6, .6, W) for _ in range(40)]; c.ball(38, 74, 17, '#e07a4a'); c.line(arcp(38, 74, 26, 6, .1, 2*pi, 30), '#f2d08a', 1.4); c.icon(20, 44, 'rocket_launch', 22, W)
def m_two(c): hero(c, 20, 90, 44, '#1c4aa0', '#c21a22'); hero(c, 43, 90, 38, '#2a7a3a', '#f2c61e', mask='#2a7a3a')
def m_fire(c): c.oval(31, 66, 24, 24, '#7a0f14'); c.icon(31, 60, 'local_fire_department', 44, '#f0862a'); c.icon(31, 66, 'local_fire_department', 24, '#f7d24a')
def m_dog(c): c.box(0, 74, 62, 20, '#4a8a3a'); c.oval(40, 72, 9, 6, W); c.oval(48, 64, 5, 5, W); c.oval(51, 61, 2, 3, K); hero(c, 20, 88, 34, '#3a78c0', '#3a78c0', mask='#e08a2a')
def m_city(c): c.oval(31, 50, 15, 15, '#e8e0c8'); skyline(c, 80, 62, '#0f0f14', '#e8323a', 9)
for t, f, z, tc, a, b, m in (('BATMAN', 'black', 13, '#f2c61e', '#1a1d2c', '#3a4a72', m_bat), ('SPIDER-MAN', 'bowlby', 11, W, '#1c4aa0', '#6aa8e8', m_web), ('X-MEN', 'black', 15, '#f2c61e', '#d23a1e', '#f2a02a', m_x), ('BOOM!', 'bowlby', 14, W, '#1a8a9a', '#a8e0d8', m_pow), ('WATCHMEN', 'anton', 14, '#f7d21e', '#111111', '#2a2a2a', m_smile), ('THE SANDMAN', 'cinzel', 9, '#e8dcf8', '#1a1440', '#5a3a8a', m_moon),
        ('CAPTAIN AMERICA', 'black', 8.5, W, '#1c2a5a', '#5a7ab8', m_shield), ('THE FLASH', 'monti', 11, '#f2c61e', '#a8141c', '#e84a2a', m_bolt), ('PUNK ROCK', 'dirt', 11, '#e8e2d0', '#1c1c1e', '#4a1a1e', m_skull), ('SAGA', 'cinzel', 17, W, '#0c1230', '#3a2a6a', m_space), ('AVENGERS', 'black', 11, W, '#5a1a7a', '#c86ab0', m_two), ('HELLBOY', 'anton', 15, '#f2c61e', '#1b0c0c', '#5a1414', m_fire), ('TINTIN', 'titan1', 14, '#d8262c', '#bfe4f2', '#f4f0d8', m_dog), ('SIN CITY', 'anton', 15, '#d8262c', '#26262a', '#0c0c0e', m_city)):
    c = C(62, 94); c.grad(0, 0, 62, 94, a, b); m(c); c.word(31, 13, t, f, z, tc, out=(1, '#111111' if tc != '#d8262c' or a == '#26262a' else W), maxw=56); c.box(3, 84, 9, 7, W); [c.box(4+i*1.4, 85, .8, 5, K) for i in range(5)]; put('comic', c, [17, 26, .6], .30)
def hair(c, x, y, r, col, k):
    n = 9; c.poly([(x+cos(pi+i*pi/(n-1))*r*(1.55 if i%2 else 1.02), y+sin(pi+i*pi/(n-1))*r*(1.6 if i%2 else 1.05)) for i in range(n)], col) if k else c.poly(sm([(x-r*1.1, y+r*.9), (x-r*1.15, y-r*.5), (x, y-r*1.25), (x+r*1.15, y-r*.5), (x+r*1.1, y+r*.9), (x+r*.8, y-r*.05), (x, y-r*.3), (x-r*.8, y-r*.05)]), col)
def face(c, x, y, r, hc, k, eye='#1a1a1a', skin='#f6d3b2'):
    if not k: c.oval(x, y-r*.1, r*1.15, r*1.2, hc)
    c.oval(x, y, r*.9, r, skin); hair(c, x, y-r*.25, r*.98, hc, k); [(c.oval(x+s*r*.38, y+r*.15, r*.17, r*.24, W), c.oval(x+s*r*.38, y+r*.18, r*.12, r*.2, eye), c.oval(x+s*r*.34, y+r*.08, r*.05, r*.06, W), c.line([(x+s*r*.6, y-r*.18), (x+s*r*.2, y-r*.10)], hc, r*.08)) for s in (-1, 1)]; c.line([(x-r*.15, y+r*.62), (x+r*.15, y+r*.62)], '#8a4a3a', r*.06)
for t, a, tc, hc, k, coat in (('ONE PIECE', '#3aa8e0', '#f2c61e', '#17171a', 1, '#d8262c'), ('NARUTO', '#f29a2a', '#d8262c', '#f7d24a', 1, '#f07c1e'), ('BERSERK', '#1a1a1c', '#d8262c', '#26262a', 1, '#3a3a40'), ('DEATH NOTE', '#0e0e10', W, '#7a4a2a', 0, '#26262a'), ('DEMON SLAYER', '#1f7a6a', W, '#5a1a20', 1, '#3aa06a'), ('JUJUTSU KAISEN', '#5a3a9a', W, '#f29ab0', 1, '#17172a'), ('CHAINSAW MAN', '#f2d21e', '#d8262c', '#e8b03a', 1, W), ('SPY×FAMILY', '#f4ece0', '#1f6a4a', '#f29ab8', 0, '#26262a'), ('BLEACH', '#f4f4f2', '#17171a', '#f0862a', 1, '#17171a'), ('SAILOR MOON', '#f7c8da', '#c82a86', '#f7dc6a', 0, '#2a4aa0')):
    c = C(52, 78, a); star(c, 26, 50, 44, light(a, .28) if a != '#0e0e10' else '#2a2a30', 16, .3); c.poly(sm([(6, 80), (11, 62), (26, 57), (41, 62), (46, 80), (26, 84)]), coat); face(c, 26, 47, 13, hc, k); c.box(0, 0, 52, 14, W if a not in ('#f4f4f2', '#f4ece0') else a); c.word(26, 7.5, t, 'black', 8.5, tc if tc != W else K, maxw=48); c.box(0, 71, 52, 7, dark(a, .75)); c.txt(26, 74.6, 'VOL. %d' % R.randint(1, 38), 'mont', 4.6, W); put('manga', c, [12, 18, 2], .25)
# ---------------------------------------------------------------- video games, old machines
def g_kart(c): c.oval(28, 66, 20, 5, '#3a3a40'); c.box(12, 54, 32, 9, '#d8262c', 3); [c.oval(x, 63, 5, 5, K) for x in (17, 40)]; c.oval(28, 48, 7, 7, '#f6d3b2'); c.poly(arcp(28, 46, 8, 7, pi, 2*pi), '#d8262c')
def g_sword(c): c.poly([(28, 22), (31, 27), (31, 62), (25, 62), (25, 27)], '#cfe4ea'); c.box(17, 61, 22, 4, '#3a5ab8', 1); c.box(26, 64, 4, 13, '#3a5ab8'); c.oval(28, 79, 3, 3, '#f2c61e')
def g_ball(c): c.oval(28, 54, 17, 17, W); c.poly(arcp(28, 54, 17, 17, pi, 2*pi), '#e0262c'); c.box(11, 52.5, 34, 3, K); c.oval(28, 54, 5, 5, K); c.oval(28, 54, 3.2, 3.2, W)
def g_block(c): c.box(12, 38, 32, 32, '#7a5230'); [c.box(12+i*4, 38+j*4, 4, 4, mix('#7a5230', '#4a3018', R.random()*.6)) for i in range(8) for j in range(8)]; [c.box(12+i*4, 38, 4, 4*R.randint(1, 3), '#5aa83a') for i in range(8)]
def g_leaf(c): leaf_(c, 28, 74, 34, -pi/2-.35, '#5ac06a'); c.oval(16, 72, 5, 5, '#f2c61e')
def leaf_(c, x, y, l, a, col): p = [(x+cos(a)*l*t-sin(a)*l*.30*sin(t*pi)*s, y+sin(a)*l*t+cos(a)*l*.30*sin(t*pi)*s) for s, T in ((1, range(11)), (-1, range(10, -1, -1))) for t in [q/10 for q in T]]; c.poly(p, col); c.line([(x, y), (x+cos(a)*l*.95, y+sin(a)*l*.95)], dark(col, .75), .7)
for t, a, b, m, sysn in (('MARIO KART WORLD', '#2a9ae0', '#8ae06a', g_kart, 0), ('ZELDA', '#2a6a4a', '#e8d08a', g_sword, 0), ('POKÉMON', '#f2b41e', '#e0562a', g_ball, 0), ('MINECRAFT', '#7ab8f0', '#cfe8f8', g_block, 0), ('ANIMAL CROSSING', '#7ad0c8', '#f4f0c8', g_leaf, 0), ('SPLATOON 3', '#7a2ad0', '#e8f02a', lambda c: [c.oval(28+cos(i*1.3)*13, 54+sin(i*1.3)*13, 7+i%3*3, 7+i%3*3, '#e8f02a' if i%2 else '#4a1aa0') for i in range(7)], 0), ('GOD OF WAR', '#1c2a38', '#8a2a1e', lambda c: skull(c, 28, 54, 14, '#d8dce0'), 1), ('SPIDER-MAN 2', '#a8141c', '#1a1a2a', lambda c: web(c, 28, 30, 46, '#f4f4f4', .2, pi-.2), 1), ('GRAN TURISMO 7', '#26262b', '#8a96a2', lambda c: c.icon(28, 54, 'directions_car', 34, '#d8262c'), 1), ('EA SPORTS FC 27', '#0f3a2a', '#3ae07a', lambda c: c.icon(28, 54, 'sports_soccer', 34, W), 1), ('HALO', '#1a4a3a', '#a8d0a0', lambda c: (c.oval(28, 54, 17, 17, '#d8f0e0', 3), c.icon(28, 54, 'shield', 18, '#f2c61e')), 2), ('FORZA', '#e0362a', '#f2a02a', lambda c: c.icon(28, 54, 'directions_car', 36, W), 2)):
    c = C(56, 90); c.grad(0, 0, 56, 90, a, b); m(c); bar_ = ['#e60012', W, '#107c10'][sysn]; c.box(0, 0, 56, 11, bar_); c.txt(28, 5.8, ['NINTENDO SWITCH 2', 'PS5', 'XBOX'][sysn], 'mont', [5, 8, 7][sysn], '#0a3a8a' if sysn == 1 else W, maxw=50); c.word(28, 21, t, 'black', 9, W, out=(.8, dark(a, .5)), maxw=50); c.box(0, 0, 1.6, 90, dark(a, .6)); put('game', c, [10.5, 17, 1.2], .23)
def cart(c, a, lab, t, w=52, h=46): x, y = 40-w/2, 36-h/2; c.box(x, y, w, h, a, 3); c.box(x+3, y+h-6, w-6, 6, dark(a, .8)); [c.box(x+2, y+4+i*4, 4, 1.4, dark(a, .8)) for i in range(5)]; c.box(x+9, y+4, w-16, h-14, lab, 1.5); c.word(x+1+w/2, y+h*.40, t, 'black', 8, W, out=(.6, K), maxw=w-20)
def gameboy(c): c.box(23, 4, 34, 60, '#c9c8c0', 4); c.box(27, 9, 26, 22, '#5a5e72', 2); c.box(31, 12, 18, 16, '#9ab03a'); c.box(29, 40, 10, 3.4, '#26262b'); c.box(32.3, 36.7, 3.4, 10, '#26262b'); c.oval(46, 43, 2.6, 2.6, '#a01a4a'); c.oval(52, 40, 2.6, 2.6, '#a01a4a'); [c.box(36+i*5, 53, 3.6, 1.4, '#8a8a88') for i in range(2)]; c.box(36, 15, 3, 3, '#3a4a14'); c.box(40, 21, 5, 2, '#3a4a14')
def console(c, a, b): c.box(8, 30, 64, 20, a, 3); c.box(8, 42, 64, 3, b); c.box(16, 25, 30, 6, dark(a, .82), 1); c.oval(62, 36, 4, 4, dark(a, .75)); c.box(12, 46, 9, 2.4, '#d8262c'); c.box(20, 54, 40, 11, light(a, .25), 5); c.oval(28, 59.5, 3, 3, K); [c.oval(48+i*5, 59.5, 2, 2, k) for i, k in enumerate(('#d8262c', '#f2c61e'))]
def joystick(c): c.box(16, 40, 48, 22, '#1b1b1e', 3); c.box(19, 43, 42, 3, '#e07a1e'); c.oval(25, 52, 4, 4, '#d8262c'); c.box(38, 12, 5, 30, '#1b1b1e', 2); c.oval(40.5, 12, 5.5, 5.5, '#1b1b1e'); c.oval(40.5, 41, 10, 4, '#2c2c30')
for f in (lambda c: cart(c, '#9a9c9e', '#d8262c', 'SUPER MARIO'), gameboy, lambda c: cart(c, '#1b1b1e', '#1c4aa0', 'SONIC', 48, 40), lambda c: console(c, '#d2d2cc', '#26262b'), joystick, lambda c: cart(c, '#b8b6c4', '#5a3a9a', 'STREET FIGHTER II', 54, 38), lambda c: console(c, '#26262b', '#d8262c'), lambda c: cart(c, '#e8c21e', '#2a7a3a', 'ZELDA')):
    c = C(80, 70); f(c); put('retro', c, [26, 22, 8], .27, 1)
# ---------------------------------------------------------------- board games, cards, figures
for t, a, b, tc, ic, f in (('CATAN', '#c8321e', '#f2a02a', '#f7e08a', 'landscape', 'play9'), ('MONOPOLY', '#d8262c', '#f4f0e0', W, 'location_city', 'black'), ('DIXIT', '#3a78b8', '#f2c8d8', W, 'cruelty_free', 'paci'), ('טאקי', '#f2c61e', '#e0562a', '#1c4aa0', 'style', 'fred'), ('רמיקוב', '#1c5ab0', '#e8f0f8', W, 'grid_view', 'secular'), ('CARCASSONNE', '#6aa04a', '#e8dca0', '#7a1a1a', 'fort', 'cinzel'), ('TICKET TO RIDE', '#8a2a1e', '#f0d8a0', '#f7e08a', 'train', 'rok'), ('PANDEMIC', '#1c2a4a', '#6ab8c8', W, 'coronavirus', 'anton'), ('AZUL', '#1a6a9a', '#f4f0e0', W, 'apps', 'play9'), ('WINGSPAN', '#f0e8d8', '#a8c8b8', '#3a4a5a', 'flutter_dash', 'mont'), ('DUNGEONS & DRAGONS', '#1a0f10', '#8a1a1a', '#e8d8b0', 'whatshot', 'cinzel'), ('WARHAMMER 40,000', '#101418', '#3a4a5a', '#e8c86a', 'shield', 'cinzel')):
    c = C(96, 96); c.grad(0, 0, 96, 96, a, b); c.icon(48, 60, ic, 50, mix(a, W, .35)); c.icon(49.5, 61.5, ic, 48, dark(a, .55)); c.icon(48, 60, ic, 48, light(tc, .2)); c.word(48, 20, t, f, 20, tc, out=(1.4, dark(a, .45)), maxw=84); c.box(0, 86, 96, 10, dark(a, .6)); c.txt(48, 91, '%s · 8+ · 60′' % R.choice(('2-4', '3-4', '2-5', '1-4')), 'mont', 5.5, W); put('board', c, [29.5, 29.5, 7], .36)
for t, a, b, ic, tc in (('POKÉMON', '#f2b41e', '#d8262c', 'catching_pokemon', '#f7e03a'), ('MAGIC', '#1a1a2a', '#c8681e', 'auto_awesome', '#e8d8b0'), ('YU-GI-OH!', '#5a1a7a', '#e88a2a', 'visibility', W), ('ONE PIECE', '#1c6ab8', '#8ae0f0', 'sailing', '#f7e03a'), ('LORCANA', '#2a1a5a', '#c89a4a', 'castle', '#f4e8c8'), ('POKÉMON', '#2a4ab8', '#8a5ad0', 'bolt', '#f7e03a'), ('MAGIC', '#0f3a2a', '#8ac04a', 'forest', '#e8d8b0'), ('POKÉMON', '#1a8a8a', '#d0f0a0', 'local_fire_department', '#f7e03a'), ('PANINI', '#d8262c', '#f2c61e', 'sports_soccer', W), ('DIGIMON', '#1c4ae0', '#f07c1e', 'smart_toy', W)):
    c = C(46, 78); c.grad(0, 0, 46, 78, light(a, .15), b); c.poly([(46, 0), (46, 34), (0, 70), (0, 48)], light(b, .35)); star(c, 23, 44, 21, light(b, .5), 10, .6); c.icon(24, 45.5, ic, 32, K); c.icon(23, 44, ic, 32, dark(a, .8)); [c.box(i*2, y, 1, 5, light(a, .55)) for i in range(23) for y in (0, 73)]; c.word(23, 14, t, 'black', 9, tc, out=(.9, '#101a4a'), maxw=42); put('tcg', c, [6.6, 11.5, .5], .19)
def popfig(c, x, y, r, hc, k, coat): c.box(x-r*.55, y+r*.8, r*1.1, r*1.0, coat, 2); [c.box(x+s*r*.28-r*.2, y+r*1.7, r*.4, r*.55, K) for s in (-1, 1)]; [c.line([(x+s*r*.5, y+r*1.0), (x+s*r*.8, y+r*1.5)], coat, r*.26) for s in (-1, 1)]; c.box(x-r, y-r*.8, 2*r, r*1.7, '#f2cfae', r*.5); [c.oval(x+s*r*.46, y+r*.15, r*.2, r*.22, K) for s in (-1, 1)]; hair(c, x, y-r*.2, r*.98, hc, k)
for t, a, hc, k, coat, no in (('NARUTO', '#f07c1e', '#f7d24a', 1, '#f07c1e', 71), ('HARRY', '#7a1a2a', '#2a1a10', 0, '#1b1b1e', 158), ('LUFFY', '#d8262c', '#17171a', 1, '#d8262c', 98), ('WEDNESDAY', '#26262b', '#0e0e10', 0, '#26262b', 1309), ('GOKU', '#1c62b8', '#17171a', 1, '#f07c1e', 9), ('ELEVEN', '#a8141c', '#7a5230', 0, '#f39ac0', 421), ('MIKU', '#1aa0a0', '#3ac8c8', 0, '#5c6166', 39), ('GERALT', '#4a5058', '#e4e4e2', 0, '#5a4030', 149), ('TANJIRO', '#2a7a5a', '#5a1a20', 1, '#3aa06a', 867), ('BARBIE', '#e83a92', '#f7dc6a', 0, '#f39ac0', 1445)):
    c = C(66, 90, W); c.box(0, 0, 66, 90, '#eceae6'); c.poly([(0, 0), (66, 0), (66, 13), (0, 24)], a); c.word(17, 9, 'POP!', 'titan1', 11, W, out=(.8, K), turn=8, maxw=26); c.txt(56, 7, str(no), 'mont', 7, W, maxw=16); c.box(7, 23, 52, 49, mix(a, W, .72), 3); popfig(c, 33, 39, 13, hc, k, coat); c.box(0, 75, 66, 15, a); c.txt(33, 82.5, t, 'black', 7.5, W, maxw=58); put('figure', c, [11.5, 16, 9], .24)
def mini(c, k, a, b):
    c.oval(30, 61, 17, 5, '#1c1c1f'); c.oval(30, 59, 16, 4.6, '#4a5a34'); c.poly([(22, 58), (25, 36), (36, 36), (39, 58)], a); c.oval(30, 29, 5.5, 6.5, '#e2b48c' if k % 3 else b); c.poly([(22, 40), (38, 40), (44, 54), (39, 56), (30, 44), (21, 56), (16, 54)], b)
    if k % 4 == 0: c.line([(43, 14), (43, 58)], '#cfd4d8', 1.8); c.poly([(43, 6), (46, 15), (40, 15)], '#e8ecf0')
    elif k % 4 == 1: c.line([(44, 20), (44, 58)], '#7a5230', 2); c.oval(44, 18, 4, 4, '#6ad0f0')
    elif k % 4 == 2: c.line([(17, 44), (6, 26)], '#cfd4d8', 2.4); c.oval(40, 47, 6.5, 8, '#8a2a1e'); star(c, 40, 47, 4, '#f2c61e')
    else: c.poly([(14, 40), (4, 18), (24, 34)], '#8a1a1e'); c.poly([(46, 40), (56, 18), (36, 34)], '#8a1a1e'); [c.poly([(30+s*3, 24), (30+s*8, 15), (30+s*6, 26)], '#e8dcc0') for s in (-1, 1)]
for k, (a, b) in enumerate((('#1c4aa0', '#8a96a2'), ('#5a3a9a', '#2a1a4a'), ('#7a5230', '#8a1420'), ('#a01a1e', '#3a1010'), ('#2a6a4a', '#c8a03a'), ('#8a96a2', '#e8ecf0'), ('#1b1b1e', '#5a5e62'), ('#4a7a2a', '#2a4a1a'))): c = C(60, 68); mini(c, k, a, b); put('mini', c, [3, 4, 3], .17, 1)
# ---------------------------------------------------------------- toys, plush, puzzles, robots, babies
def beast(c, x, y, r, a, b, kind):
    c.oval(x, y+r*1.0, r*.82, r*.80, a); c.oval(x, y+r*1.1, r*.48, r*.52, b); [c.oval(x+s*r*.72, y+r*1.55, r*.34, r*.26, a) for s in (-1, 1)]; [c.oval(x+s*r*.82, y+r*.75, r*.24, r*.38, a) for s in (-1, 1)]
    if kind == 'bunny': [(c.oval(x+s*r*.36, y-r*1.2, r*.2, r*.62, a), c.oval(x+s*r*.36, y-r*1.2, r*.10, r*.46, b)) for s in (-1, 1)]
    elif kind == 'cat': [c.poly([(x+s*r*.12, y-r*.62), (x+s*r*.62, y-r*1.2), (x+s*r*.82, y-r*.34)], a) for s in (-1, 1)]
    elif kind == 'uni': c.poly([(x-r*.12, y-r*.7), (x+r*.12, y-r*.7), (x, y-r*1.5)], '#f2c61e'); [c.oval(x-r*.75, y-r*.4+i*r*.4, r*.26, r*.26, k) for i, k in enumerate(('#f39ac0', '#7a8af0', '#6ad0c8'))]
    elif kind == 'dino': [c.poly([(x-r*.2+i*r*.3, y-r*.75+abs(i-1)*r*.1), (x+r*.0+i*r*.3-r*.05, y-r*1.15+abs(i-1)*r*.1), (x+r*.15+i*r*.3, y-r*.7+abs(i-1)*r*.1)], b) for i in range(3)]
    elif kind == 'frog': [(c.oval(x+s*r*.5, y-r*.72, r*.3, r*.3, a), c.oval(x+s*r*.5, y-r*.74, r*.18, r*.18, W)) for s in (-1, 1)]
    else: [(c.oval(x+s*r*.66, y-r*.66, r*.32, r*.32, a if kind != 'panda' else K), c.oval(x+s*r*.66, y-r*.62, r*.17, r*.17, b if kind != 'panda' else K)) for s in (-1, 1)]
    c.oval(x, y, r*.95, r*.86, a); c.oval(x, y+r*.28, r*.44, r*.34, b); [c.oval(x+s*r*.36, y-r*.04, r*.24, r*.26, K) for s in (-1, 1)] if kind == 'panda' else None; [(c.oval(x+s*r*.36, y-r*.04, r*.11, r*.13, W if kind == 'panda' else K)) for s in (-1, 1)]; c.oval(x, y+r*.16, r*.12, r*.09, '#5a3a3a')
for a, b, k in (('#b07a44', '#ecd2a8', 'bear'), ('#f0e4e8', '#f39ac0', 'bunny'), ('#8a8e96', '#e4e6ea', 'cat'), ('#f4f2ee', '#fbfaf6', 'panda'), ('#5ab04a', '#d8ecA0'.lower(), 'dino'), ('#f4f0f8', '#f8d8e8', 'uni'), ('#6ac05a', '#e8f4c0', 'frog'), ('#a8743c', '#caa06a', 'bear'), ('#e8a8c0', '#f8dce6', 'cat'), ('#6a9ad0', '#dcebf8', 'bunny')): c = C(74, 84); beast(c, 37, 36, 21, a, b, k); put('plush', c, [26, 32, 20], .34, 1)
for t, a, b, ic, f in (('PLAYMOBIL', '#1c62c8', '#8ad0f4', 'castle', 'black'), ('Barbie', '#e8368f', '#f9b8d8', 'checkroom', 'paci'), ('HOT WHEELS', '#1c3a9a', '#f07c1e', 'directions_car', 'monti'), ('PLAY-DOH', '#f7c81e', '#d8262c', 'cake', 'titan1'), ('BRIO', '#c8202a', '#f4e8d8', 'train', 'black'), ('NERF', '#f07c1e', '#1c62c8', 'bolt', 'monti'), ('FISHER-PRICE', '#d8262c', '#f8e0c0', 'toys', 'titan1'), ('PAW PATROL', '#1c4aa0', '#f2c61e', 'pets', 'titan1'), ('CRAYOLA', '#1f8a3a', '#f7dc4a', 'brush', 'titan1'), ('MATCHBOX', '#e0861e', '#f7dc6a', 'local_shipping', 'black')):
    c = C(104, 76); c.grad(0, 0, 104, 76, a, b); c.box(8, 24, 88, 42, light(b, .55), 5); c.icon(53, 46.5, ic, 36, dark(b, .5)); c.icon(52, 45, ic, 36, a); c.word(52, 13, t, f, 14, W, out=(1.1, dark(a, .5)), maxw=92); c.txt(14, 71, '%d+' % R.randint(3, 7), 'mont', 6, W); put('kidbox', c, [32, 23.4, 9], .30)
def scape(c, i, x, y, w, h):
    a, b = [('#7ac0f0', '#f4e8c8'), ('#f29a5a', '#f7dc8a'), ('#2a3a6a', '#8a6ab0'), ('#9ad8e8', '#e8f8f0'), ('#f2c0c8', '#f8ecd0'), ('#4a9ad0', '#cfeaf4')][i % 6]; c.grad(x, y, w, h, a, b); c.oval(x+w*.75, y+h*.28, h*.11, h*.11, '#f8f0c0')
    if i % 6 in (0, 5): c.box(x, y+h*.62, w, h*.38, '#1f7ab0'); [c.poly([(x+w*k, y+h*.66), (x+w*(k+.12), y+h*.66), (x+w*(k+.05), y+h*.36)], W) for k in (.2, .5)]; c.box(x, y+h*.86, w, h*.14, '#ecd8a0')
    elif i % 6 in (1, 3): c.poly([(x, y+h), (x+w*.3, y+h*.3), (x+w*.55, y+h*.75), (x+w*.75, y+h*.42), (x+w, y+h*.8), (x+w, y+h)], '#5a6a8a'); c.poly([(x+w*.3, y+h*.3), (x+w*.38, y+h*.45), (x+w*.22, y+h*.45)], W); c.box(x, y+h*.84, w, h*.16, '#4a8a4a')
    else: [c.box(x+w*k/9, y+h*(.35+.3*R.random()), w/9.6, h, mix('#3a2a4a', '#c86a5a', R.random())) for k in range(9)]
for i, (t, a, n) in enumerate((('Ravensburger', '#1c4aa0', 1000), ('Clementoni', '#d8262c', 1500), ('TREFL', '#e07a1e', 500), ('EDUCA', '#c81e2a', 2000), ('Ravensburger', '#1c4aa0', 3000), ('SCHMIDT', '#1f6a3a', 1000), ('JUMBO', '#e8368f', 500), ('EUROGRAPHICS', '#17171a', 1000))):
    c = C(100, 72, a); scape(c, i, 3, 3, 94, 54); [c.line([(3+94*k/8, 3), (3+94*k/8+(1.5 if k % 2 else -1.5), 57)], mix('#ffffff', '#808080', .5), .35) for k in range(1, 8)]; [c.line([(3, 3+54*k/5), (97, 3+54*k/5)], mix('#ffffff', '#808080', .5), .35) for k in range(1, 5)]; c.txt(30, 65, t, 'black', 8, W, maxw=52); c.txt(84, 65, str(n), 'mont', 9, W); put('puzzle', c, [37, 27, 5.5], .33)
def bot(c, k, a):
    if k % 3 == 0: c.box(18, 46, 60, 16, '#26262b', 8); [c.oval(26+i*14.5, 54, 5, 5, '#8a9096') for i in range(4)]; c.box(26, 28, 44, 19, a, 3); c.box(36, 13, 24, 15, light(a, .4), 4); [c.oval(43+i*10, 20, 3, 3, K) for i in range(2)]
    elif k % 3 == 1: [c.line([(48, 32), (48+x, 18)], '#26262b', 3) for x in (-32, 32)]; [c.oval(48+x, 15, 17, 3, '#b8c0c8') for x in (-32, 32)]; c.box(34, 26, 28, 15, a, 5); c.oval(48, 44, 5, 5, K); [c.line([(38+i*20, 40), (33+i*30, 56)], '#26262b', 2) for i in range(2)]
    else: c.box(32, 26, 32, 22, a, 3); c.box(37, 9, 22, 15, light(a, .5), 3); [c.oval(43+i*10, 16, 2.6, 2.6, '#1ac8e8') for i in range(2)]; c.line([(48, 9), (48, 4)], K, 1.4); [c.line([(48+s*18, 30), (48+s*28, 40), (48+s*24, 48)], '#8a9096', 4) for s in (-1, 1)]; [c.box(36+i*14, 48, 9, 13, '#5c6166', 2) for i in range(2)]
for k, a in enumerate(('#1c8ae0', '#f4f4f2', '#f07c1e', '#3aa24a', '#d8262c', '#f2c61e')): c = C(96, 68); bot(c, k, a); put('robot', c, [24, 17, 14], .30, 1)
def baby(c, k):
    if k == 0: c.poly(arcp(38, 34, 24, 24, pi, 1.75*pi)+[(38, 34)], '#3a4a5a'); c.poly([(16, 36), (62, 36), (54, 54), (24, 54)], '#5a7a8a'); c.line([(62, 36), (74, 20)], K, 2.6); [c.oval(x, 66, 7, 7, K) for x in (24, 54)]; [c.oval(x, 66, 3, 3, '#c8ccd0') for x in (24, 54)]; c.line([(28, 54), (52, 64)], '#8a9096', 2); c.line([(50, 54), (26, 64)], '#8a9096', 2)
    elif k == 1: c.poly([(24, 16), (32, 12), (44, 12), (52, 16), (62, 26), (54, 34), (51, 31), (51, 54), (44, 62), (32, 62), (25, 54), (25, 31), (22, 34), (14, 26)], '#f7dc8a'); star(c, 38, 38, 7, '#f07c1e')
    elif k == 2: c.box(28, 26, 20, 42, '#dcecf4', 5); c.box(28, 44, 20, 24, '#f8f8f4', 5); c.box(26, 20, 24, 8, '#5ab0d8', 2); c.oval(38, 15, 6, 7, '#f0d0a8'); [c.box(30, 32+i*7, 6, 1, '#8a96a2') for i in range(4)]
    elif k == 3: c.oval(38, 40, 25, 25, '#f39ac0'); c.oval(38, 40, 13, 13, W); [c.oval(38+cos(i*1.257)*19, 40+sin(i*1.257)*19, 4, 4, q) for i, q in enumerate(('#f7dc4a', '#6ad0c8', '#7a8af0', '#f07c1e', '#6ac05a'))]
    elif k == 4: c.box(14, 24, 48, 6, '#d8b888', 2); [c.box(14+i*7.2, 28, 2.4, 34, '#d8b888') for i in range(7)]; c.box(14, 60, 48, 6, '#d8b888', 2); c.box(17, 46, 42, 12, '#cfe4ec', 3)
    else: [c.box(24+i*4, 58-i*13, 30-i*8, 11, q, 5) for i, q in enumerate(('#d8262c', '#f2c61e', '#3aa24a', '#1c62b8'))]; c.oval(38, 14, 6, 6, '#f07c1e')
for k in range(6): c = C(78, 76); baby(c, k); put('baby', c, [40, 39, 30], .42, 1)
# ---------------------------------------------------------------- shoes, glasses, jewels, watches, bags, caps, shirts
def shoe(c, k, a, b, sole='#f4f2ec'):
    if k == 'boot': c.poly(sm([(20, 4), (46, 4), (48, 26), (66, 32), (90, 38), (96, 46), (94, 50), (14, 50), (13, 30)], 5), a); c.box(12, 48, 85, 7, '#26221e', 2); c.box(12, 50, 22, 8, '#26221e', 1); [c.line([(40, 12+i*6), (50, 14+i*6)], b, 1.5) for i in range(3)]; c.line([(20, 10), (46, 10)], b, 1.4); return
    if k == 'heel': c.poly(sm([(8, 20), (20, 24), (44, 38), (70, 46), (96, 50), (94, 54), (66, 54), (40, 48), (16, 36), (8, 28)], 5), a); c.poly([(9, 28), (18, 34), (15, 57), (12, 57)], dark(a, .8)); return
    if k == 'sandal': c.poly(sm([(4, 46), (30, 43), (60, 47), (95, 46), (96, 52), (50, 55), (5, 54)], 5), sole); c.box(5, 51, 90, 4, '#3a2e24', 2); [c.line(p, a, 6) for p in ([(52, 47), (66, 28), (84, 46)], [(14, 45), (24, 22), (34, 44)])]; c.line([(24, 22), (66, 28)], a, 4); c.box(20, 27, 6, 5, b, 1); return
    if k == 'clog': c.poly(sm([(6, 30), (24, 24), (44, 14), (72, 14), (92, 28), (96, 42), (90, 48), (10, 48)], 6), a); [c.oval(56+i*9+(j % 2)*4, 21+j*6, 1.8, 1.8, dark(a, .6)) for i in range(4) for j in range(3)]; c.box(5, 45, 91, 9, light(a, .15), 4); c.line([(10, 32), (30, 20), (44, 24)], dark(a, .85), 5); c.oval(42, 24, 3, 3, W); return
    if k == 'high': c.poly(sm([(16, 4), (44, 6), (50, 24), (66, 32), (88, 36), (96, 46), (12, 48), (13, 26)], 5), a); c.oval(29, 24, 7, 7, W); star(c, 29, 24, 5, b); [c.line([(42+i*5, 10+i*6), (52+i*5, 12+i*6)], W, 1.6) for i in range(4)]; c.box(9, 45, 88, 9, sole, 3); c.box(9, 49, 88, 1.4, b); return
    if k == 'flat': c.poly(sm([(8, 34), (22, 32), (40, 42), (62, 40), (86, 40), (96, 48), (92, 52), (12, 52)], 5), a); c.box(9, 50, 86, 4, dark(sole, .5), 2); c.oval(78, 42, 4, 2.6, b); return
    c.poly(sm([(9, 20), (18, 16), (28, 22), (42, 12), (50, 12), (62, 26), (84, 32), (97, 42), (95, 48), (8, 48), (7, 32)], 6), a); c.poly(sm([(74, 32), (90, 36), (97, 44), (76, 46)], 4), b) if k in ('run', 'low') else None; [c.line([(43+i*5, 16+i*4), (52+i*5, 15+i*4)], sole, 1.5) for i in range(4)]
    if k == 'three': [c.line([(38+i*8, 28+i*2), (30+i*8, 45)], b, 3.4) for i in range(3)]
    elif k == 'wave': c.line(sm([(12, 40), (30, 30), (52, 40), (78, 38), (60, 41), (30, 34)], 5)[:22], b, 2.6)
    elif k == 'run': c.poly(sm([(26, 40), (42, 38), (66, 26), (50, 40), (34, 46)], 5), b)
    else: c.box(12, 22, 9, 12, b, 2)
    c.box(5, 45, 93, 8.5, sole, 4); c.box(5, 51, 93, 2.6, dark(sole, .8) if k != 'wave' else '#8a5a34', 1.3)
def shoes(group, L):
    for k, a, b, *o in L: c = C(102, 60); shoe(c, k, a, b, *o); put(group, c, [29, 17, 11], .28, 1)
def oxford(c, a, b): c.poly(sm([(9, 22), (18, 18), (30, 24), (46, 14), (58, 22), (78, 32), (97, 42), (96, 48), (8, 48), (7, 32)], 6), a); c.line(sm([(66, 27), (72, 36), (80, 44), (70, 38), (62, 30)], 4)[:14], b, 1.2); [c.line([(46+i*4, 18+i*3), (53+i*4, 17+i*3)], b, 1.2) for i in range(4)]; c.box(6, 47, 92, 4, '#1c1713', 1); c.box(6, 47, 22, 10, '#1c1713', 1)
shoes('sneaker', (('run', '#f4f4f2', '#d8262c'), ('three', '#f4f4f2', '#17171a'), ('wave', '#17171a', '#f4f4f2'), ('high', '#c81e2a', '#1c3a8a'), ('run', '#26262b', '#3ae0c0'), ('low', '#e8dcc8', '#8a6a4a'), ('three', '#1c4aa0', '#f4f4f2'), ('run', '#6ad0c8', '#e8368f'), ('low', '#f4f4f2', '#1f7a4a'), ('high', '#17171a', '#c81e2a')))
shoes('clog', (('clog', '#6ac05a', W), ('clog', '#f39ac0', W), ('clog', '#1c4aa0', W), ('clog', '#f7c81e', W), ('clog', '#f4f4f2', W), ('clog', '#17171a', W), ('clog', '#d8262c', W), ('clog', '#a88ad0', W)))
shoes('sandal', (('sandal', '#5a3a24', '#d8b46a'), ('sandal', '#17171a', '#c4cad0'), ('sandal', '#a8683a', '#d8b46a'), ('flat', '#17171a', '#d8b46a'), ('sandal', '#c81e2a', '#d8b46a'), ('flat', '#c8a078', '#8a5a34'), ('sandal', '#d8c8a8', '#8a5a34'), ('boot', '#8a5a30', '#e8c88a')))
shoes('ladyshoe', (('heel', '#a01a2a', W), ('heel', '#17171a', W), ('flat', '#17171a', '#d8b46a'), ('sandal', '#d8ac42', '#d8b46a'), ('heel', '#e8c8b0', W), ('boot', '#1b1b1e', '#8a8e92'), ('heel', '#c4cad0', W), ('flat', '#f39ac0', W)))
for a, b in (('#17171a', '#5c5c62'), ('#5a3018', '#a87a4a'), ('#8a4a20', '#d8a060'), ('#26304a', '#6a7a9a'), ('#3a2418', '#8a6a4a'), ('#6a1a20', '#b86a6a')): c = C(102, 60); oxford(c, a, b); put('oxford', c, [29, 17, 11], .28, 1)
shoes('kidshoe', (('low', '#f39ac0', '#f7dc4a'), ('three', '#1c62b8', '#f7dc4a'), ('clog', '#6ac05a', W), ('high', '#f07c1e', '#1c62b8'), ('run', '#7a4ab8', '#6af0c8'), ('sandal', '#3a8ad0', '#f7dc4a'), ('low', '#d8262c', W), ('boot', '#f7c81e', '#17171a')))
shoes('skateshoe', (('low', '#17171a', W), ('wave', '#c81e2a', W), ('high', '#17171a', W), ('low', '#1c3a6a', W), ('wave', '#17171a', W), ('low', '#7a5a34', W)))
def specs(c, a, lens, k):
    for s in (-1, 1): X = 48+s*21; P = sm([(X-15, 12), (X+15, 12 if k != 2 else 8 if s > 0 else 12), (X+15, 28), (X+4, 35), (X-6, 35), (X-15, 27)], 6) if k else arcp(X, 23, 15, 13.5, 0, 2*pi, 26); c.poly(P, a); c.poly([(X+(x-X)*.80, 23+(y-23)*.78) for x, y in P], lens); c.poly([(X-7, 15), (X-2, 15), (X-9, 30), (X-12, 28)], light(lens, .4)); c.line([(X+s*14, 16), (X+s*22, 14)], a, 3)
    c.line(arcp(48, 22, 7, 6, pi, 2*pi, 8), a, 2.6)
for a, l, k in (('#17171a', '#dfe9ee', 1), ('#8a5a2a', '#e8e4da', 0), ('#17171a', '#3a4048', 1), ('#c9a24a', '#6a8a6a', 0), ('#c81e2a', '#e4ecf0', 2), ('#3a5a8a', '#dfe9f0', 1), ('#5a3a24', '#7a5a3a', 2), ('#d8d8d6', '#4a5a7a', 0), ('#e8a8b8', '#eee4e8', 2), ('#26262b', '#c87a3a', 1)): c = C(96, 44); specs(c, a, l, k); put('glasses', c, [14.5, 6.6, 3], .15, 1)
GOLD, SILV = '#d8ac42', '#c4cad0'
def jewel(c, k, m, gem):
    if k == 0: c.poly(sm([(14, 70), (17, 44), (26, 34), (27, 16), (41, 16), (42, 34), (51, 44), (54, 70)], 6), '#d9d2c6'); c.line(arcp(34, 26, 14, 24, .1, pi-.1), m, 1.6); c.oval(34, 51, 3.6, 4.6, m); c.oval(34, 51, 2.4, 3.2, gem)
    elif k == 1: c.box(9, 34, 50, 32, '#2a2230', 3); [(c.oval(20+i*14, 46, 5, 5.4, m, 1.7), star(c, 20+i*14, 39.5, 3.4, gem, 4, .6)) for i in range(3)]; c.box(9, 58, 50, 8, '#1c1622', 3)
    elif k == 2: c.box(17, 10, 34, 54, '#f0ebe2', 3); [(c.line([(27+i*14, 20), (27+i*14, 32)], m, 1.2), c.oval(27+i*14, 38, 4, 5.6, gem), c.oval(27+i*14, 20, 1.8, 1.8, m)) for i in range(2)]; c.box(24, 54, 20, 2, '#b8b0a4')
    elif k == 3: c.oval(34, 50, 25, 11, '#3a2a34'); c.oval(34, 45, 21, 9, m, 3); [c.oval(34+cos(i*.7)*21, 45+sin(i*.7)*9, 2.2, 2.2, gem) for i in range(9)]
    else: c.poly([(12, 66), (20, 40), (48, 40), (56, 66)], '#1e2a3a'); c.oval(34, 34, 12, 12.5, m, 2.6); c.poly([(34, 12), (42, 19), (34, 29), (26, 19)], gem); c.poly([(34, 12), (38, 19), (34, 29), (30, 19)], light(gem, .5))
for k, m, g_ in ((0, GOLD, '#c81e3a'), (4, SILV, '#d8f0fa'), (1, GOLD, '#e8f4fa'), (2, SILV, '#2a8a7a'), (3, GOLD, '#f4ecdc'), (0, SILV, '#3a6ad0'), (4, GOLD, '#8a3ab0'), (2, GOLD, '#e07a5a'), (1, SILV, '#6ad0d8'), (3, SILV, '#7a5ad0')): c = C(68, 72); jewel(c, k, m, g_); put('jewel', c, [17, 18, 8], .24, 1)
for a, d_, m in (('#17171a', '#f4f4f0', SILV), ('#7a4a24', '#f0e8d4', GOLD), (SILV, '#1c3a6a', SILV), ('#26262b', '#17171a', '#26262b'), (GOLD, '#1f5a3a', GOLD), ('#c81e2a', W, '#d8d8d6')): c = C(48, 76); c.box(16, 4, 16, 68, a, 3); [c.box(16, 8+i*5, 16, .8, dark(a, .8)) for i in range(13)]; c.oval(24, 38, 17, 17, m); c.oval(24, 38, 14, 14, d_); [c.box(24+cos(i*pi/6)*11.5-.6, 38+sin(i*pi/6)*11.5-.6, 1.3, 1.3, m) for i in range(12)]; c.line([(24, 38), (24, 29)], m, 1.4); c.line([(24, 38), (31, 41)], m, 1.2); c.box(40, 36, 3, 4, m); put('watch', c, [7, 11, 6], .18, 1)
def bag(c, k, a, b):
    if k == 'case': c.box(24, 20, 44, 60, a, 6); [c.box(29+i*7.4, 24, 2, 52, dark(a, .86)) for i in range(5)]; c.line([(36, 20), (36, 6), (56, 6), (56, 20)], '#8a9096', 2.6); [c.oval(30+i*32, 82, 3.6, 3.6, K) for i in range(2)]; c.box(42, 34, 8, 4, b, 1); return
    if k == 'back': c.box(24, 20, 44, 58, a, 13); c.box(30, 48, 32, 25, dark(a, .85), 5); c.line([(30, 54), (62, 54)], b, 1.6); c.line(arcp(46, 20, 8, 9, pi, 2*pi), a, 3.4); c.box(41, 34, 10, 7, b, 1); [c.line([(24+i*44, 40), (18+i*56, 62)], dark(a, .7), 3.4) for i in range(2)]; return
    if k == 'wallet': c.box(20, 40, 52, 34, a, 4); c.box(20, 40, 52, 14, dark(a, .86), 4); c.oval(46, 54, 3, 3, b); c.box(28, 64, 18, 2, dark(a, .8)); return
    w = 32 if k == 'tote' else 28; c.poly([(46-w, 38), (46+w, 38), (46+w*(.86 if k == 'tote' else 1.12), 80), (46-w*(.86 if k == 'tote' else 1.12), 80)], a); c.line(arcp(46, 40, 16, 27, pi, 2*pi), dark(a, .72), 3.6)
    if k == 'flap': c.poly([(46-w, 38), (46+w, 38), (46+w*1.03, 56), (46, 64), (46-w*1.03, 56)], dark(a, .85)); c.box(41, 58, 10, 8, b, 2)
    else: c.oval(46, 60, 7, 7, b, 1.6)
for k, a, b in (('flap', '#8a4a2a', GOLD), ('tote', '#17171a', GOLD), ('back', '#3a4a5a', '#d8262c'), ('case', '#c81e2a', W), ('flap', '#e8d8c0', '#8a5a34'), ('case', '#2a4a6a', W), ('wallet', '#5a3420', GOLD), ('tote', '#c8a880', '#5a3a24'), ('back', '#17171a', '#8a9096'), ('case', '#d8b8a8', W), ('flap', '#7a1a2a', GOLD), ('wallet', '#26262b', SILV)): c = C(92, 88); bag(c, k, a, b); put('bag', c, [34, 32, 14], .42, 1)
for t, a, b in (('NY', '#14213f', W), ('LA', '#1c4aa0', W), ('B', '#14213f', '#c81e2a'), ('NY', '#17171a', '#17171a'), ('CHI', '#17171a', '#c81e2a'), ('SF', '#17171a', '#f07c1e'), ('NY', '#e8dcc4', '#8a5a34'), ('LA', '#f4f4f2', '#1c4aa0'), ('TLV', '#6aa8d8', W), ('OAK', '#1f5a3a', '#f2c61e')): c = C(72, 50); c.poly(sm([(10, 36), (12, 16), (30, 5), (50, 8), (58, 20), (58, 36)], 6), a); c.poly(sm([(8, 34), (34, 32), (62, 34), (71, 42), (52, 41), (14, 41)], 6), dark(a, .78)); c.word(30, 22, t, 'black', 14, light(b, .15) if b == a else b, maxw=26); c.oval(33, 6, 2.4, 1.6, dark(a, .8)); c.line([(33, 7), (12, 34)], dark(a, .85), .7); put('cap', c, [22, 15.5, 16], .22, 1)
def tee(c, a, f): c.poly([(26, 10), (36, 14), (48, 14), (58, 10), (80, 24), (70, 38), (62, 33), (62, 82), (22, 82), (22, 33), (14, 38), (4, 24)], a); c.line(arcp(42, 10, 9, 6, .1, pi-.1), dark(a, .75), 1.6); [c.line([(28+i*9, 70), (30+i*9, 81)], dark(a, .9), .8) for i in range(4)]; f(c)
for a, f in (('#17171a', lambda c: skull(c, 42, 42, 11)), ('#f4f4f2', lambda c: c.word(42, 44, 'TLV', 'black', 15, '#1c4aa0')), ('#c81e2a', lambda c: star(c, 42, 46, 13, '#f7dc4a')), ('#14213f', lambda c: c.icon(42, 46, 'rocket_launch', 26, W)), ('#e8dcc4', lambda c: (c.oval(42, 44, 12, 12, '#f07c1e'), c.box(28, 47, 28, 2, '#e8dcc4'), c.box(28, 51, 28, 2, '#e8dcc4'))), ('#3a7a5a', lambda c: c.word(42, 44, '1977', 'rok', 16, '#f4ecd0')), ('#7a4ab8', lambda c: c.icon(42, 46, 'sports_esports', 28, '#6af0c8')), ('#8a96a2', lambda c: c.word(42, 44, 'NYC', 'monti', 14, '#17171a'))): c = C(84, 90); tee(c, a, f); put('tshirt', c, [44, 47, 2], .56, 1)
# ---------------------------------------------------------------- for the home: linen, crockery, presents
for i, P_ in enumerate((('#f4f1ea', '#c9b79a', '#8a9a8a'), ('#2a4a6a', '#8ab0c8', '#e8eef0'), ('#c86a5a', '#f0c8b8', '#f8ece0'), ('#5a5e66', '#a8acb0', '#e4e4e2'), ('#7a8a5a', '#c8d0a8', '#f0ecd8'), ('#b88a4a', '#e8d0a0', '#fbf4e4'), ('#6a4a7a', '#c0a8d0', '#f0e8f4'), ('#1f6a6a', '#8ac8c0', '#e8f4f0'))):
    c = C(88, 58)
    for j in range(5): a = P_[j % 3]; c.box(8+(j % 2), 46-j*9.4, 72-(j % 2)*2, 9, a, 4); c.box(8+(j % 2), 50-j*9.4, 72-(j % 2)*2, .9, dark(a, .8)); c.box(70, 46.6-j*9.4, 9, 8, light(a, .25), 3)
    if i % 2: c.box(40, 8, 7, 47, '#e8d8b8'); c.box(36, 26, 15, 9, W, 1)
    put('linen', c, [34, 22, 28], .27, 1)
def crock(c, k, a, b):
    if k == 0: [c.oval(42, 56-j*4.6, 32, 5, dark(a, .86) if j % 2 else a) for j in range(7)]; c.oval(42, 28, 26, 3.4, light(a, .3))
    elif k == 1: c.box(16, 26, 52, 34, a, 5); c.box(13, 22, 58, 6, dark(a, .85), 2); c.oval(42, 19, 5, 3, dark(a, .7)); [c.box(6+i*62, 32, 10, 6, dark(a, .75), 2) for i in range(2)]
    elif k == 2: c.poly(sm([(28, 18), (26, 34), (20, 48), (26, 62), (52, 62), (58, 48), (50, 32), (50, 18), (39, 14)], 6), a); c.line(arcp(56, 34, 10, 13, -pi/2, pi/2), a, 4); c.box(26, 40, 28, 3, b)
    elif k == 3: [(c.poly(arcp(20+i*22, 20, 9, 18, 0, pi)+[(11+i*22, 12), (29+i*22, 12)], '#dcebf0'), c.poly(arcp(20+i*22, 24, 7.6, 13, 0, pi), '#8a1a34') if i == 1 else None, c.box(19+i*22, 38, 2, 20, '#c8dce4'), c.oval(20+i*22, 60, 8, 2, '#c8dce4')) for i in range(3)]
    elif k == 4: c.oval(36, 40, 26, 22, K); c.oval(36, 40, 22, 18.4, '#3a3c40'); c.box(60, 37, 22, 6, K, 3)
    elif k == 5: c.poly(sm([(20, 34), (30, 22), (50, 22), (60, 34), (58, 54), (22, 54)], 6), a); c.oval(40, 20, 4, 3, b); c.line([(60, 40), (72, 28)], a, 5); c.line(arcp(20, 40, 10, 9, pi/2, 1.5*pi), a, 3.4); c.box(24, 38, 32, 2.4, b)
    elif k == 6: c.box(14, 48, 50, 10, a, 4); c.box(50, 18, 12, 34, a, 4); c.box(18, 14, 44, 13, a, 6); c.poly(arcp(30, 34, 15, 15, 0, pi), '#d8dce0'); c.box(28, 26, 4, 12, '#8a9096'); c.oval(56, 20, 2.4, 2.4, b)
    else: c.box(20, 30, 44, 30, a, 4); c.oval(42, 30, 22, 5, light(a, .3)); c.oval(42, 31, 18, 3.6, b); c.line(arcp(66, 44, 8, 9, -pi/2, pi/2), a, 4)
for k, a, b in ((0, '#f4f1ea', W), (1, '#c81e2a', W), (2, '#5a8aa0', '#f4f1ea'), (3, W, W), (4, K, K), (5, '#e8c84a', '#8a5a2a'), (6, '#c81e2a', W), (7, '#7ab0a0', '#5a3a24'), (0, '#8ab0c0', W), (1, '#3a4a5a', W)): c = C(84, 68); crock(c, k, a, b); put('crockery', c, [30, 24, 24], .33, 1)
def gift(c, k):
    if k == 0: c.box(18, 30, 34, 40, '#f07c5a', 5); c.line(arcp(54, 48, 9, 11, -pi/2, pi/2), '#f07c5a', 5); c.icon(35, 50, 'favorite', 20, W)
    elif k == 1: c.box(20, 34, 32, 36, '#f4ecd8', 3); c.box(24, 44, 24, 14, '#c9a35a', 1); c.line([(36, 34), (36, 27)], K, 1.4); c.poly(sm([(36, 12), (40, 21), (36, 28), (32, 21)], 5), '#f7a83a')
    elif k == 2: c.poly([(22, 52), (50, 52), (46, 72), (26, 72)], '#c86a4a'); c.oval(36, 40, 10, 17, '#4a9a5a'); c.oval(24, 38, 5, 8, '#4a9a5a'); [c.line([(36+x, 28+abs(x)), (36+x, 54)], '#8ac89a', .8) for x in (-5, 0, 5)]; star(c, 38, 22, 5, '#f39ac0', 6)
    elif k == 3: c.oval(36, 36, 24, 24, '#dcf0f8'); c.poly([(36, 20), (26, 46), (46, 46)], '#2f8a4a'); [c.oval(20+(i*17) % 33, 20+(i*11) % 32, 1.4, 1.4, W) for i in range(14)]; c.poly([(16, 56), (56, 56), (60, 70), (12, 70)], '#8a1a2a')
    elif k == 4: c.box(8, 16, 56, 50, '#1b1b22', 6); c.word(36, 41, 'love', 'paci', 20, '#ff6ab0', out=(1.4, '#7a1a4a'), maxw=46)
    elif k == 5: c.oval(36, 44, 23, 23, '#6ad0c8'); c.oval(36, 44, 18, 18, W); c.line([(36, 44), (36, 32)], K, 2); c.line([(36, 44), (45, 48)], K, 2); [c.oval(36+s*15, 20, 7, 6, '#4ab0a8') for s in (-1, 1)]; [c.line([(36+s*14, 62), (36+s*18, 70)], '#4ab0a8', 3.4) for s in (-1, 1)]
    elif k == 6: c.box(16, 14, 40, 56, '#f7dc4a', 3); c.box(16, 14, 6, 56, '#e0b82a'); [c.oval(19, 20+i*7, 1.4, 1.4, W) for i in range(7)]; c.word(39, 38, 'HELLO', 'fred', 11, '#e0562a', maxw=30)
    elif k == 7: c.oval(37, 44, 23, 18, '#f39ac0'); c.oval(56, 42, 6, 6, '#e07aa8'); [c.oval(55+s*2, 42, 1, 1.6, '#8a3a5a') for s in (-1, 1)]; c.oval(46, 36, 1.8, 1.8, K); [c.box(24+i*18, 58, 7, 10, '#e07aa8', 2) for i in range(2)]; c.box(30, 27, 12, 2, '#a83a6a')
    elif k == 8: c.poly([(24, 14), (48, 14), (58, 38), (14, 38)], '#f0c84a'); c.box(34, 38, 4, 26, '#8a5a34'); c.oval(36, 66, 14, 4, '#8a5a34'); c.box(16, 36, 40, 2, light('#f0c84a', .5))
    else: c.box(27, 24, 18, 46, '#3a78c8', 5); c.box(31, 14, 10, 11, '#d8dce0', 2); c.word(36, 48, 'TLV', 'black', 9, W, turn=90, maxw=34)
for k in range(10): c = C(72, 76); gift(c, k); put('gift', c, [16, 17, 14], .27, 1)
# ---------------------------------------------------------------- scents, make-up, soaps
for t, a, tc, f, l in (("CHANEL", '#f4f1ea', K, 'mont', 'N°5'), ('DIOR', '#f4e4e0', '#8a6a4a', 'play9', "J'adore"), ('VERSACE', '#1c2a6a', '#d8b04a', 'cinzel', 'Eros'), ('BOSS', '#26262b', '#c8ccd0', 'mont', 'Bottled'), ('GUCCI', '#7a1a2a', '#e8c86a', 'mont5', 'Flora'), ('ARMANI', '#17171a', '#e8a8b8', 'mont5', 'Sì'), ('CK one', '#e4e4e0', '#3a3a3a', 'mont5', 'eau de toilette'), ('YSL', '#1b1b1e', '#d8b04a', 'play9', 'Libre'), ('LANCÔME', '#f0c8c8', '#5a2a3a', 'mont5', 'La vie est belle'), ('DOLCE&GABBANA', '#8ab8d8', '#14213f', 'mont5', 'Light Blue')):
    c = C(48, 66); c.grad(0, 0, 48, 66, light(a, .12), dark(a, .88)); c.box(3, 3, 42, 60, mix(a, tc, .35), 1); c.box(3.8, 3.8, 40.4, 58.4, a, 1); c.txt(24, 26, t, f, 9, tc, maxw=37); c.txt(24, 38, l, 'play9', 6, tc, maxw=36); c.txt(24, 57, '100 ml', 'heebo', 4.6, tc, 500); put('perfume', c, [9, 12.4, 5], .18)
def lips(c, k):
    if k % 3 == 0: [(c.box(6+i*11, 26, 8, 20, K, 1), c.box(7+i*11, 18, 6, 9, GOLD), c.poly([(7.6+i*11, 18), (12.4+i*11, 18), (12.4+i*11, 5), (7.6+i*11, 9)], q)) for i, q in enumerate((('#c81e3a', '#e85a7a', '#8a1a3a', '#f08a7a', '#a83a5a', '#6a1a2a') if k else ('#e0483a', '#d83a8a', '#b8604a', '#f07aa0', '#7a1a2a', '#c86a5a')))]
    elif k % 3 == 1: c.box(4, 10, 64, 36, K, 3); [c.box(8+i*11.6, 14+j*14.5, 9.6, 12, mix(q, W, .2*j), 1) for j in range(2) for i, q in enumerate(('#e8c8a8', '#c88a6a', '#a8604a', '#7a3a2a', '#4a2a2a') if k < 3 else ('#f0c8d8', '#d87aa8', '#8a4ab0', '#4a6ad0', '#3ab0a0'))]
    else: [(c.box(8+i*20, 14, 15, 32, '#e4c8a8' if i % 2 else '#f0dcc8', 3), c.box(8+i*20, 8, 15, 9, K, 2), c.box(11+i*20, 28, 9, 7, W, 1)) for i in range(3)]
for k in range(6): c = C(72, 52); lips(c, k); put('makeup', c, [15, 10.8, 5], .17, 1)
for i, (a, cap_, t) in enumerate((('#f0e0c8', '#8a5a34', 'BODY'), ('#c8dce0', W, 'SOAP'), ('#e8b8c0', GOLD, 'ROSE'), ('#a8c0a0', K, 'OLIVE'), ('#f4e8a8', '#8a5a34', 'HONEY'), ('#8a7ab0', W, 'LAVENDER'), ('#7a5a44', GOLD, 'MUD'), ('#f0a878', W, 'PEACH'))):
    c = C(48, 78)
    if i % 4 == 3: c.box(8, 34, 32, 40, light(a, .3), 5); c.box(6, 26, 36, 10, cap_, 3); c.box(12, 46, 24, 14, W, 1); c.txt(24, 53, t, 'mont5', 5.4, K, maxw=22)
    elif i % 4 == 1: c.box(6, 40, 36, 34, a, 4); c.box(6, 40, 36, 6, light(a, .5), 3); c.box(13, 50, 22, 14, W, 1); c.txt(24, 57, t, 'mont5', 5.4, K, maxw=20); [c.line([(16+j*8, 40), (16+j*8, 34)], K, 1) for j in range(3)]; [c.poly(sm([(16+j*8, 26), (18+j*8, 31), (16+j*8, 35), (14+j*8, 31)], 4), '#f7a83a') for j in range(3)]
    else: c.box(10, 24, 28, 50, a, 6); c.box(14, 38, 20, 20, W, 1); c.txt(24, 48, t, 'mont5', 5.4, K, maxw=18); c.box(20, 15, 8, 10, cap_, 1); c.box(12, 12, 16, 4, cap_, 2) if i % 2 == 0 else None
    put('soap', c, [7.5, 12.2, 6], .20, 1)
# ---------------------------------------------------------------- to eat: sweets in tubes, pastry, nuts, cheese and olives
SW = (('#d8262c', '#f7dc4a', '#3aa24a', '#f07c1e', '#7a4ab8'), ('#f39ac0', '#f8e4ec', '#e86aa0'), ('#5a2a1a', '#8a5030', '#3a1a10'), ('#6ad0f0', '#f8f8f4', '#3a8ad0'), ('#f07c1e', '#f7c81e', '#d8262c'), ('#6ac05a', '#d8f08a', '#3a8a3a'), ('#17171a', '#3a3a3e', '#5a5a5e'), ('#f7dc4a', '#fbf0a8', '#e8b81e'))
for i, P_ in enumerate(SW):
    c = C(52, 96); c.box(4, 2, 44, 80, '#e4eef2', 4); q = random.Random(i); [c.oval(q.uniform(8, 44), q.uniform(22, 78), 4.4, 3.6 if i % 2 else 4.4, dark(q.choice(P_), q.uniform(.78, 1.05) if q.random() < .5 else 1)) for _ in range(150)]; c.box(4, 2, 44, 9, '#d8262c' if i % 2 else '#e8368f', 4); c.box(4, 74, 44, 9, '#c8d4da', 2); c.box(16, 82, 20, 12, '#d8262c' if i % 2 else '#e8368f', 3); c.poly([(9, 14), (14, 14), (14, 72), (9, 72)], light('#c8dce4', .5)) if i % 3 == 0 else None; put('candy', c, [15, 28, 18], .40, 1)
def cakes(c, k):
    c.box(2, 40, 92, 8, '#c8ccd0', 2); c.box(4, 37, 88, 5, '#f4f1ea')
    if k == 0: [(c.poly(sm([(8+i*18, 38), (10+i*18, 24), (18+i*18, 20), (24+i*18, 24), (26+i*18, 38), (17+i*18, 33)], 5), '#c8843a'), [c.line([(12+i*18+j*4, 24), (12+i*18+j*4, 34)], '#8a5220', .9) for j in range(3)]) for i in range(5)]
    elif k == 1: [(c.oval(15+i*22, 30, 10, 8, '#d89a4a'), c.oval(15+i*22, 26, 8, 4.6, ('#f39ac0', '#5a2a1a', '#f8f4ec', '#8ad0c8')[i]), c.oval(15+i*22, 26, 2.6, 1.6, '#a86a2a'), [c.box(9+i*22+j*3.4, 23.5+j % 2*3, 1.8, 1, ('#f7dc4a', '#d8262c', '#3a8ad0')[j % 3]) for j in range(4)]) for i in range(4)]
    elif k == 2: [(c.box(6+i*22, 18, 19, 19, '#f0dcb0', 1), c.box(6+i*22, 23, 19, 3, '#e0483a'), c.box(6+i*22, 30, 19, 3, '#f8f4ec'), c.oval(15+i*22, 16, 3.4, 3.6, '#d8262c')) for i in range(4)]
    elif k == 3: [(c.oval(14+i*17, 32, 8, 6.4, '#c8a06a'), [c.oval(11+i*17+(j*5) % 8, 29+(j*3) % 6, 1.2, 1.1, '#4a2a18') for j in range(5)]) for i in range(5)]; [(c.oval(22+i*17, 26, 8, 6, '#b88a52'), [c.oval(19+i*17+(j*5) % 8, 23+(j*3) % 6, 1.2, 1.1, '#4a2a18') for j in range(5)]) for i in range(4)]
    elif k == 4: c.box(10, 12, 74, 25, '#5a2f1c', 2); c.box(10, 12, 74, 7, '#3a1a10', 2); [c.box(26+i*16, 12, 1, 25, '#f0dcb0') for i in range(4)]; [c.oval(18+i*16, 11, 3, 2.6, '#f8f4ec') for i in range(5)]
    elif k == 5: [(c.oval(16+i*21, 30, 9.5, 8, '#d08a3a'), c.oval(16+i*21, 26, 6, 3.4, W), c.oval(16+i*21, 24, 2, 1.6, '#c81e2a')) for i in range(4)]
    elif k == 6: [c.poly(sm([(6+i*20, 36), (4+i*20, 24), (14+i*20, 14), (24+i*20, 24), (22+i*20, 36)], 5), '#b87a3a') for i in range(4)]; [c.line([(8+i*20, 27+j*4), (20+i*20, 23+j*4)], '#e8c88a', 1.2) for i in range(4) for j in range(2)]
    else: [(c.box(7+i*17, 24, 13, 13, '#f0c8a0', 1), c.box(7+i*17, 20, 13, 5, ('#8ac05a', '#f7dc4a', '#f39ac0', '#f8f4ec', '#8a5a34')[i], 2)) for i in range(5)]
for k in range(8): c = C(96, 50); cakes(c, k); put('pastry', c, [40, 21, 30], .24, 1)
for i, (a, b) in enumerate((('#c8a06a', '#a87a44'), ('#8a4a24', '#6a3418'), ('#e8d4a0', '#cfb478'), ('#a8b85a', '#7a8a3a'), ('#5a2a1a', '#3a1a10'), ('#d8783a', '#b85a24'), ('#f4e8c8', '#d8c89a'), ('#7a2a2a', '#5a1a1a'))): c = C(72, 54); c.box(2, 14, 68, 38, '#a87a4a', 2); c.box(5, 6, 62, 40, '#5a3a20', 2); q = random.Random(40+i); [c.oval(q.uniform(8, 64), q.uniform(9, 43), 3.4, 2.4 if i % 2 else 3, mix(a, b, q.random())) for _ in range(170)]; c.box(20, 40, 32, 12, W, 1); c.txt(36, 46, ('שקדים', 'אגוזי לוז', 'קשיו', 'פיסטוק', 'תמרים', 'משמש', 'גרעינים', 'חמוציות')[i], 'heebo', 8, K, maxw=28); put('nutbin', c, [30, 22, 30], .30)
def cheese(c, k):
    c.box(2, 40, 88, 8, '#c8ccd0', 2)
    if k == 0: c.oval(46, 36, 34, 7, '#d8a83a'); c.box(12, 20, 68, 16, '#f0cc5a'); c.oval(46, 20, 34, 7, '#f7dc7a'); [c.oval(30+i*13, 20+i % 2*2, 3, 1.4, '#d8a83a') for i in range(3)]; c.poly([(46, 20), (80, 22), (80, 38), (46, 40)], '#fbe89a')
    elif k == 1: [(c.box(6+i*28, 18, 24, 22, '#e4e8ea', 3), c.oval(18+i*28, 19, 12, 4, '#8a9096'), [c.oval(10+i*28+(j*5) % 17, 17+(j*3) % 5, 2.2, 1.7, (('#3a4a1a', '#5a6a2a'), ('#1b1b1e', '#3a2a2e'), ('#c81e2a', '#e05a3a'))[i][j % 2]) for j in range(12)]) for i in range(3)]
    elif k == 2: [c.oval(14+i*16, 30, 8, 11, '#a83a34') for i in range(5)]; [c.oval(14+i*16+(j*4) % 7-3, 26+(j*5) % 11, 1, 1, '#f0d0c0') for i in range(5) for j in range(6)]
    elif k == 3: [c.box(8+i*19, 20, 16, 20, W, 2) for i in range(4)]; [c.line([(8+i*19, 20+j*4), (24+i*19, 20+j*4)], '#d8dcd8', .7) for i in range(4) for j in range(5)]
    elif k == 4: c.poly([(8, 38), (40, 16), (40, 38)], '#e8c86a'); c.box(8, 36, 32, 3, '#c89a3a'); c.poly([(46, 38), (84, 22), (84, 38)], '#dce4d8'); [c.oval(56+i*6, 34-i*2, 1.8, 1.4, '#4a7a8a') for i in range(5)]
    else: [c.oval(18+i*18, 26, 9, 13, ('#b0482a', '#8a2a24')[i % 2]) for i in range(4)]; [c.line([(18+i*18, 13), (18+i*18, 4)], '#e8dcc0', 1.6) for i in range(4)]
for k in range(6): c = C(92, 50); cheese(c, k); put('delicacy', c, [38, 20.6, 30], .26, 1)
# ---------------------------------------------------------------- music, pictures, tattoos, artists' colours, pens, cameras
def guitar(c, a, e):
    P = sm([(26, 64), (11, 72), (12, 88), (18, 94), (10, 108), (12, 128), (28, 136), (44, 128), (46, 108), (38, 94), (44, 88), (45, 72), (30, 64)], 6) if not e else sm([(24, 78), (12, 66), (14, 86), (18, 96), (10, 112), (14, 130), (32, 134), (46, 124), (42, 104), (38, 94), (46, 76), (36, 70), (32, 78)], 6)
    c.poly(P, dark(a, .6)); c.poly([(28+(x-28)*.92, 102+(y-102)*.95) for x, y in P], a); c.oval(28, 96, 7, 7, '#1c1410') if not e else [c.box(20, 92+i*12, 16, 4, K, 1) for i in range(2)]; c.box(25, 20, 6, 74 if not e else 70, '#4a2c18'); [c.box(25, 24+i*6, 6, .7, '#c8ccd0') for i in range(10)]; c.poly([(23, 20), (33, 20), (34, 4), (22, 4)], a if e else '#4a2c18'); [c.oval(21+i*14, 7+j*5, 1.6, 1.6, '#d8dce0') for i in range(2) for j in range(3)]; c.box(20, 114, 16, 3, K); c.line([(28, 20), (28, 114)], '#e8e4da', .6)
for a, e in (('#d8984a', 0), ('#c81e2a', 1), ('#8a4a20', 0), ('#6ac0d8', 1), ('#e8c88a', 0), ('#17171a', 1)): c = C(56, 140); guitar(c, a, e); put('guitar', c, [40, 100, 10], 1.12, 1)
for i, (t, a, b, tc, f) in enumerate((('ABBEY ROAD', '#7ab0d0', '#d8e8d0', K, 'mont'), ('THE DARK SIDE', '#0c0c10', '#1a1a22', W, 'mont5'), ('NEVERMIND', '#1c7ac0', '#6ad0f0', W, 'mont5'), ('כוורת', '#f2b41e', '#e0562a', '#1c2a5a', 'fred'), ('צד א׳ צד ב׳', '#5a3a24', '#c89a5a', W, 'frank'), ('KIND OF BLUE', '#14284a', '#2a5a8a', W, 'play9'), ('BACK TO BLACK', '#e8e4da', '#b8b0a4', K, 'play9'), ('שבלול', '#3a5a4a', '#a8c0a0', W, 'frank'), ('DISCOVERY', '#17171a', '#c81e8a', W, 'anton'), ('LONDON', '#e8d8d0', '#3a3a3e', '#e83a92', 'anton'))):
    c = C(62, 56); c.box(0, 0, 62, 56, '#dfe4e8'); c.box(6, 0, 56, 56, a); c.grad(6, 0, 56, 56, a, b); c.box(0, 0, 5, 56, '#26262b'); q = random.Random(i)
    [lambda: c.poly([(34, 18), (20, 42), (48, 42)], '#e8f0f8'), lambda: c.oval(34, 34, 13, 13, light(b, .3)), lambda: [c.box(12+j*9, 26+q.randint(0, 9), 5, 28, dark(b, .7)) for j in range(5)], lambda: c.oval(34, 48, 24, 16, dark(a, .8))][i % 4](); c.txt(34, 10, t, f, 8.5, tc, maxw=48); put('cd', c, [14.2, 12.5, 1], .17)
for i, (t, a, b, tc, f, ic) in enumerate((('PULP FICTION', '#f2c61e', '#c81e2a', '#17171a', 'black', 'local_bar'), ('STAR WARS', '#06060c', '#1a2a5a', '#f7dc4a', 'black', 'rocket_launch'), ('THE BEATLES', '#f4ecd8', '#d8c8a0', '#17171a', 'play9', 'music_note'), ('NIRVANA', '#17171a', '#26262b', '#f7dc1e', 'play9', 'sentiment_very_satisfied'), ('PINK FLOYD', '#0c0c10', '#1a1a26', W, 'mont5', 'change_history'), ('JAWS', '#1c7ab8', '#0c2a4a', '#d8262c', 'anton', 'sailing'), ('CASABLANCA', '#8a6a44', '#e8d0a0', '#2a1a10', 'play9', 'flight'), ('BLADE RUNNER', '#1a0c2a', '#e8368f', '#6af0f0', 'anton', 'location_city'), ('TEL AVIV', '#f07c5a', '#f7dc8a', W, 'mont', 'beach_access'), ('BAUHAUS', '#e8dcc0', '#d8262c', '#17171a', 'mont', 'category'))):
    c = C(74, 104); c.grad(0, 0, 74, 104, a, b); c.oval(37, 52, 26, 26, mix(b, tc, .25)); c.icon(37, 52, ic, 42, tc if ic != 'sentiment_very_satisfied' else '#f7dc1e'); c.word(37, 90, t, f, 12, tc, maxw=66); c.lines(16, 98, 42, 1, mix(b, tc, .5)); c.box(0, 0, 74, 2, dark(a, .8)); put('filmposter', c, [50, 70, 0], .84)
def flash(c, k):
    G = '#1f3a34'; A = '#b8232a'; Y = '#d8a42a'; L = '#2a6a4a'
    def rose(x, y, r): [c.oval(x+cos(i*1.05)*r*.55, y+sin(i*1.05)*r*.55, r*.55, r*.55, dark(A, .8+.04*i)) for i in range(6)]; c.oval(x, y, r*.5, r*.5, A); c.line(arcp(x, y, r*.3, r*.3, 0, 4.5), G, 1); [leaf_(c, x+s*r*.7, y+r*.6, r*1.0, pi/2-s*.9, L) for s in (-1, 1)]
    def anchor(x, y, r): c.line([(x, y-r), (x, y+r)], G, r*.22); c.oval(x, y-r*1.15, r*.25, r*.25, G, 2); c.line([(x-r*.5, y-r*.55), (x+r*.5, y-r*.55)], G, r*.18); c.line(arcp(x, y+r*.2, r*.85, r*.8, .15, pi-.15), G, r*.22)
    def swallow(x, y, r, s): c.poly(sm([(x-s*r, y-r*.7), (x-s*r*.1, y-r*.1), (x+s*r*.9, y-r*.9), (x+s*r*.4, y+r*.1), (x+s*r*.2, y+r*.5), (x-s*r*.7, y+r*.9), (x-s*r*.3, y+r*.2)], 5), '#1f4a7a'); c.oval(x+s*r*.15, y+r*.1, r*.18, r*.14, A)
    def dagger(x, y, r): c.poly([(x-r*.16, y-r*.3), (x+r*.16, y-r*.3), (x, y+r*1.3)], '#a8b0b4'); c.box(x-r*.5, y-r*.45, r, r*.16, Y); c.box(x-r*.1, y-r*1.0, r*.2, r*.56, A)
    def heart(x, y, r): c.poly(sm([(x, y+r), (x-r*1.05, y-r*.1), (x-r*.6, y-r*.85), (x, y-r*.4), (x+r*.6, y-r*.85), (x+r*1.05, y-r*.1)], 6), A); c.poly([(x-r*1.3, y-r*.05), (x+r*1.3, y-r*.25), (x+r*1.3, y+r*.25), (x-r*1.3, y+r*.45)], '#f0dca8'); c.txt(x, y+r*.1, ('MOM', 'אמא')[k % 2], 'kar', r*.62, G)
    F_ = [lambda: (rose(24, 26, 13), swallow(66, 24, 15, 1), anchor(24, 82, 14), heart(66, 84, 15)), lambda: (skull(c, 45, 34, 17, '#e8e2d0', G), dagger(20, 88, 17), rose(68, 90, 12)), lambda: (swallow(24, 28, 15, 1), swallow(68, 28, 15, -1), heart(46, 80, 20)), lambda: (anchor(46, 34, 22), rose(24, 92, 11), star(c, 68, 92, 13, Y, 5)), lambda: (dagger(46, 40, 26), rose(46, 60, 12), swallow(20, 98, 11, 1), swallow(72, 98, 11, -1)), lambda: (star(c, 26, 28, 15, A), skull(c, 68, 30, 12, '#e8e2d0', G), rose(46, 84, 17))]; F_[k]()
for k in range(6): c = C(92, 122, '#efe6d2'); flash(c, k); c.box(2, 2, 88, 1, '#8a7a5a'); c.box(2, 119, 88, 1, '#8a7a5a'); put('flash', c, [42, 56, 0], .68)
def paint(c, k):
    if k < 3: q = (('#1c4aa0', '#c81e2a', '#f2c61e', '#1f7a4a'), ('#e07a1e', '#7a4ab8', '#1b1b1e', '#f4f4f2'), ('#3ab0c8', '#e8368f', '#8a5a34', '#a8b85a'))[k]; [(c.poly([(6+i*20, 8), (20+i*20, 8), (22+i*20, 52), (4+i*20, 52)], '#e4e6e8'), c.box(6+i*20, 22, 15, 20, a), c.box(8+i*20, 52, 10, 8, '#26262b', 1)) for i, a in enumerate(q)]
    elif k == 3: [(c.line([(14+i*9, 60), (12+i*10, 24)], ('#c8843a', '#17171a', '#c81e2a')[i % 3], 2.6), c.box(9.6+i*10, 18, 5, 7, '#c8ccd0'), c.poly([(9.6+i*10, 18), (14.6+i*10, 18), (12+i*10, 4)], '#6a4a2a')) for i in range(7)]; c.box(14, 46, 56, 18, '#8ab0c0', 3)
    elif k == 4: c.box(12, 6, 58, 56, '#26262b', 1); c.box(17, 11, 48, 40, '#f0e8d4'); c.txt(41, 57, 'SKETCHBOOK', 'mont5', 5.4, W); c.line([(24, 42), (34, 24), (46, 36), (58, 18)], '#8a8a88', 1.6)
    else: c.poly(sm([(10, 36), (24, 12), (54, 10), (72, 30), (60, 50), (44, 46), (34, 58), (16, 54)], 6), '#d8a868'); [c.oval(x, y, 5, 4.4, a) for x, y, a in ((26, 24, '#c81e2a'), (40, 19, '#f2c61e'), (54, 22, '#1c4aa0'), (60, 34, '#1f7a4a'), (22, 38, W))]; c.oval(32, 48, 4, 3.4, '#8a6a3a')
for k in range(6): c = C(84, 66); paint(c, k); put('paint', c, [22, 17, 5], .26, 1)
def pens(c, k):
    if k == 0: c.box(18, 30, 44, 30, '#3a78c8', 3); [c.line([(24+i*6, 34), (22+i*7, 6+i % 3*4)], a, 3) for i, a in enumerate(('#d8262c', '#f2c61e', '#3aa24a', '#17171a', '#e8368f', '#7a4ab8'))]; c.box(18, 34, 44, 26, '#3a78c8', 3)
    elif k == 1: [(c.box(10+i*4, 10+i*6, 52, 34, a, 2), c.box(10+i*4, 10+i*6, 6, 34, dark(a, .8))) for i, a in enumerate(('#c81e2a', '#1f7a4a', '#17171a'))]; c.box(32, 34, 24, 8, W, 1)
    elif k == 2: c.poly(sm([(8, 40), (14, 22), (64, 18), (72, 38), (66, 52), (14, 54)], 5), '#e8368f'); c.line([(12, 32), (70, 28)], '#f2c61e', 2.4); c.oval(66, 28, 3, 3, W)
    elif k == 3: [c.box(12+i*2, 12+i*9, 54, 8, a, 1) for i, a in enumerate(('#f39ac0', '#f7dc4a', '#6ad0c8', '#8ab8f0', '#f0a878'))]
    elif k == 4: c.box(14, 14, 50, 46, '#26262b', 4); c.box(18, 18, 42, 12, '#a8c0a0', 1); [c.box(19+i*10.6, 34+j*8, 8, 6, W if i < 3 else '#f07c1e', 1) for i in range(4) for j in range(3)]
    else: c.box(12, 16, 54, 42, W, 1); c.box(12, 16, 54, 10, '#1c4aa0'); [c.box(18, 32+i*6, 42, 1, '#8ab0d8') for i in range(4)]; c.txt(39, 21, 'A4 · 80 g', 'mont', 6, W)
for k in range(6): c = C(80, 64); pens(c, k); put('pens', c, [22, 17.6, 6], .26, 1)
def cam(c, t, a, tele, k):
    if k: c.box(20, 14, 52, 46, a, 9); c.oval(46, 38, 15, 15, '#26262b'); c.oval(46, 38, 9, 9, '#3a4a5a'); c.box(26, 18, 12, 8, '#dce8ee', 2); c.box(56, 18, 10, 7, '#f4f4f2', 2); c.txt(46, 56, t, 'black', 5.4, K, maxw=30); return
    c.box(12, 20, 68, 38, a, 5); c.poly([(32, 20), (38, 9), (56, 9), (62, 20)], a); c.oval(47, 40, 18, 18, '#0e0e10'); c.oval(47, 40, 14, 14, '#2a2c30'); c.oval(47, 40, 9, 9, '#3a5a7a'); c.oval(43, 36, 3, 3, '#a8c8e0'); c.txt(47, 15, t, 'mont', 6, W, maxw=20); c.box(16, 24, 9, 30, dark(a, .7) if a != K else '#26262b', 3); c.oval(72, 17, 4, 2.6, '#5c6166'); c.box(38, 54, 18, 6, '#0e0e10', 2) if tele else None
for t, a, tl, k in (('Canon', K, 0, 0), ('Nikon', K, 1, 0), ('SONY', '#1c1c20', 0, 0), ('FUJIFILM', '#8a8e92', 0, 0), ('instax', '#a8e0d8', 0, 1), ('Leica', '#2a2a2c', 0, 0), ('instax', '#f39ac0', 0, 1), ('Kodak', '#5a4a3a', 1, 0)): c = C(92, 66); cam(c, t, a, tl, k); put('camera', c, [14, 10, 8], .22, 1)
# ---------------------------------------------------------------- telephones' covers, sport, camping, boards, plants, tubs
for i, (a, f) in enumerate((('#f39ac0', 'favorite'), ('#17171a', None), ('#6ad0c8', 'cruelty_free'), ('#f2c61e', 'sentiment_very_satisfied'), ('#1c3a8a', 'star'), ('#dce8ee', 'local_florist'), ('#8a4ab8', 'auto_awesome'), ('#c81e2a', 'bolt'), ('#8ab86a', 'eco'), ('#e8dcc8', 'pets'))): c = C(42, 78, W); c.box(5, 2, 32, 74, '#eef0f0', 3); c.oval(21, 7, 3, 3, '#9aa0a4'); c.box(9, 14, 24, 52, a, 5); c.box(11, 16, 10, 11, dark(a, .7), 3); [c.oval(14+j*4, 19+j*4, 1.8, 1.8, K) for j in range(2)]; c.icon(21, 46, f, 15, light(a, .6) if a != '#f2c61e' else K) if f else None; put('case', c, [8.5, 16, 1.4], .21, 1)
def ball(c, k):
    if k == 0: c.ball(36, 38, 27, '#e07a2a'); c.line([(36, 11), (36, 65)], K, 1.4); c.line([(9, 38), (63, 38)], K, 1.4); [c.line(arcp(36+s*36, 38, 22, 26, pi/2 if s > 0 else -pi/2, 1.5*pi if s > 0 else pi/2), K, 1.4) for s in (-1, 1)]
    elif k == 1: c.ball(36, 38, 27, '#f4f4f2'); star(c, 36, 38, 9, K, 5, .8); [star(c, 36+cos(-pi/2+i*1.257)*23, 38+sin(-pi/2+i*1.257)*23, 7, K, 5, .8) for i in range(5)]
    elif k == 2: [(c.oval(14+i*44, 40, 9, 17, '#26262b'), c.oval(14+i*44, 40, 5, 12, '#5c6166')) for i in range(2)]; c.box(14, 36, 44, 8, '#8a9096', 3); c.txt(14, 40, '10', 'mont', 7, W); c.txt(58, 40, '10', 'mont', 7, W)
    elif k == 3: c.oval(36, 28, 19, 23, '#c81e2a', 4); [c.line([(20+i*5, 12+abs(3-i)*2), (20+i*5, 44-abs(3-i)*2)], '#dce0e4', .7) for i in range(7)]; [c.line([(18, 14+i*5), (54, 14+i*5)], '#dce0e4', .7) for i in range(6)]; c.box(33.6, 50, 5, 22, K, 2)
    elif k == 4: c.box(6, 26, 60, 20, '#1c62b8', 9); [c.oval(23+i*26, 36, 9, 7.6, '#8ad0f4') for i in range(2)]; c.line([(6, 36), (1, 30)], '#1c62b8', 4); c.line([(66, 36), (71, 30)], '#1c62b8', 4)
    elif k == 5: c.box(10, 22, 52, 36, '#7a4ab8', 17); [c.oval(36, 40, r, r, '#5a2a98', 1.4) for r in (16, 11, 6)]
    elif k == 6: c.ball(36, 38, 25, '#d8e83a'); [c.line(arcp(36+s*30, 38, 18, 24, pi/2 if s > 0 else -pi/2, 1.5*pi if s > 0 else pi/2), W, 2) for s in (-1, 1)]
    else: c.poly(sm([(20, 22), (36, 10), (54, 22), (56, 46), (44, 62), (26, 62), (16, 44)], 6), '#c81e2a'); c.box(24, 56, 26, 12, W, 2); c.line([(26, 24), (48, 24)], W, 2)
for k in range(8): c = C(72, 76); ball(c, k); put('sport', c, [24, 25, 20], .32, 1)
def camp(c, k):
    if k in (0, 3): a = '#d8562a' if k == 0 else '#2a6a8a'; c.box(24, 14, 36, 62, a, 9); c.box(20, 10, 44, 13, dark(a, .8), 6); c.box(28, 44, 28, 26, dark(a, .88), 4); [c.line([(28+i*24, 24), (28+i*24, 74)], K, 1.8) for i in range(2)]; c.box(22, 78, 40, 9, '#5a6a4a', 4)
    elif k == 1: c.poly([(6, 78), (42, 26), (80, 78)], '#e8a02a'); c.poly([(42, 26), (30, 78), (52, 78)], '#3a2a1a'); c.poly([(42, 26), (80, 78), (60, 78)], '#c8801e')
    elif k == 2: c.box(14, 44, 58, 30, '#1f6a4a', 14); c.oval(24, 59, 9, 14, '#2f8a5a'); [c.oval(24, 59, r, r*1.5, '#1f6a4a', 1.2) for r in (3, 6)]; [c.box(40+i*18, 43, 3, 32, K) for i in range(2)]
    elif k == 4: c.box(30, 26, 24, 54, '#4a90c0', 5); c.box(35, 14, 14, 13, K, 3); c.word(42, 54, 'H2O', 'black', 9, W, turn=90)
    else: c.oval(42, 60, 24, 7, '#3a3c40'); c.box(20, 40, 44, 20, '#c8ccd0', 3); c.oval(42, 40, 22, 6, '#e4e6e8'); c.poly(sm([(36, 32), (42, 14), (48, 32), (42, 38)], 5), '#f07c1e')
for k in range(6): c = C(86, 92); camp(c, k); put('camp', c, [38, 40, 24], .52, 1)
for i, (a, b, ic) in enumerate((('#17171a', '#d8262c', 'whatshot'), ('#f2c61e', '#17171a', 'bolt'), ('#1c62b8', W, 'surfing'), ('#e8368f', '#6af0f0', 'favorite'), ('#c8984a', '#17171a', 'skateboarding'), ('#2a7a4a', '#f7dc4a', 'forest'))): c = C(40, 136); c.box(5, 4, 30, 128, a, 15); c.icon(20, 66, ic, 27, b, 90); [c.oval(14+x*12, y+j*7, 1.2, 1.2, '#c8ccd0') for x in range(2) for y in (22, 108) for j in range(2)]; [c.box(5, y, 30, 3, b) for y in (36, 98)]; put('deck', c, [20.5, 80, 3], .92, 1)
def plant(c, k):
    q = random.Random(k); pot = ('#b8674a', '#e6e0d4', '#3a4a4a', '#c9a35a', '#8ab0b0')[k % 5]; g_ = ('#3a7a3a', '#5a9a4a', '#2a6a4a', '#7aa84a')[k % 4]
    if k in (2, 6): [(c.box(33+x, 58-h, 13, h, g_, 6), [c.line([(35+x+j*3.4, 60-h), (35+x+j*3.4, 58)], light(g_, .4), .7) for j in range(4)]) for x, h in ((0, 40), (-12, 20), (12, 26))]; star(c, 39, 16, 5, '#f39ac0', 7)
    elif k == 4: [c.line([(40, 60), (40+cos(-pi/2+(i-5)*.26)*(38+i % 3*5), 60+sin(-pi/2+(i-5)*.26)*(40+i % 3*6))], g_, 3.4) for i in range(11)]
    else: [leaf_(c, 40, 60, q.uniform(26, 44), -pi/2+(i-6)*.24+q.uniform(-.1, .1), mix(g_, '#1a4a2a' if i % 2 else '#a8c86a', q.random()*.4)) for i in range(13)]; [star(c, 40+q.uniform(-22, 22), 24+q.uniform(-12, 18), 5, a, 5, .55) for a in (('#d8262c', '#f39ac0', '#f7dc4a', W) if k in (1, 5) else ())]
    c.poly([(24, 58), (56, 58), (51, 84), (29, 84)], pot); c.box(22, 55, 36, 6, light(pot, .15), 1.5)
for k in range(8): c = C(80, 88); plant(c, k); put('plant', c, [30, 33, 24], .46, 1)
for t, a, b, tc in (('WHEY PROTEIN', '#17171a', '#d8262c', W), ('CREATINE', '#f4f4f2', '#1c62b8', '#1c62b8'), ('BCAA', '#1c3a8a', '#6af0f0', W), ('MASS GAINER', '#c81e2a', '#17171a', W), ('ISO 100', '#e8b81e', '#17171a', K), ('PRE-WORKOUT', '#26262b', '#a8f02a', '#a8f02a')): c = C(64, 86); c.box(8, 16, 48, 66, a, 6); c.box(6, 4, 52, 15, K, 4); [c.box(9+i*4, 5, 1.4, 13, '#3a3a3e') for i in range(12)]; c.box(8, 34, 48, 30, b); c.word(32, 44, t, 'black', 10, tc if b != tc else W, maxw=42); c.txt(32, 56, '2.27 kg', 'mont', 6, W if b != '#6af0f0' and b != '#a8f02a' else K); put('tubs', c, [21, 28, 21], .36, 1)
# ---------------------------------------------------------------- telephones, computers, sound, household machines, tools
for t, a, k in (('Galaxy', '#26262b', 3), ('Galaxy', '#a8b8d8', 3), ('iPhone', '#e8e4dc', 2), ('iPhone', '#c86a3a', 2), ('Xiaomi', '#3a5a4a', 1), ('Pixel', '#8ab0c8', 4), ('Galaxy', '#d8c0e0', 3), ('iPhone', '#2a3a5a', 2)): c = C(64, 78); c.box(8, 5, 32, 68, a, 6); [c.oval(15, 13+i*8, 3.4, 3.4, K) if k == 3 else c.oval(15+i*8, 14+i*6, 3.8, 3.8, K) for i in range(3 if k > 2 else 2)] if k < 4 else c.box(8, 14, 32, 8, K, 4); c.box(28, 8, 30, 66, K, 5); c.grad(30, 11, 26, 60, mix(a, '#3a6ad0', .5), mix(a, '#f0a0c0', .5)); c.txt(43, 24, '9:41', 'mont5', 7, W); [c.box(33+i*6, 60, 4, 4, q, 1) for i, q in enumerate(('#3aa24a', '#1c8ae0', '#f07c1e', '#f4f4f2'))]; put('mobile', c, [15, 18, 6], .23, 1)
def pc(c, k):
    if k in (0, 4): a = ('#c8ccd0', '#26262b')[k > 0]; c.box(18, 10, 62, 40, a, 3); c.grad(20.5, 12.5, 57, 35, '#1c3a8a' if k else '#6ab0e8', '#e8368f' if k else '#f0c8a0'); c.poly([(10, 54), (88, 54), (92, 59), (6, 59)], dark(a, .85)); c.box(18, 50, 62, 4, dark(a, .7))
    elif k == 1: c.box(8, 6, 82, 44, K, 2); c.grad(10, 8, 78, 39, '#0f1a3a', '#3ab0c8'); c.poly([(10, 47), (40, 22), (58, 38), (72, 26), (88, 47)], '#1c4a5a'); c.box(44, 50, 10, 8, '#3a3c40'); c.box(32, 57, 34, 3, '#3a3c40', 1)
    elif k == 2: c.box(4, 24, 90, 30, '#1b1b1e', 3); [c.box(7+i*6.7, 27+j*6, 5.4, 4.8, ('#e8368f', '#3a8ae0', '#3ae0a0')[(i+j) % 3] if k == 2 and (i*j) % 4 == 1 else '#4a4c52', 1) for i in range(13) for j in range(4)]
    elif k == 3: c.poly(sm([(38, 12), (60, 12), (66, 34), (58, 56), (40, 56), (32, 34)], 6), '#26262b'); c.line([(49, 13), (49, 30)], '#5c6166', 1.2); c.box(46.5, 18, 5, 9, '#3ae0a0', 2)
    elif k == 5: c.box(14, 20, 70, 34, '#e4e6e8', 4); c.box(24, 8, 50, 14, W, 1); c.box(24, 8, 50, 1, '#a8acb0'); c.box(22, 38, 54, 6, K, 2); c.box(28, 40, 42, 17, W); [c.box(31, 45+i*3.4, 36, 1, '#8ab0d8') for i in range(3)]; c.oval(78, 27, 2, 2, '#3aa24a')
    elif k == 6: c.box(22, 32, 54, 18, K, 4); [c.box(27+i*14, 8, 3, 26, K, 1) for i in range(4)]; [c.oval(30+i*7, 41, 1.6, 1.6, '#3ae0a0') for i in range(5)]
    else: c.box(28, 6, 42, 54, '#c8ccd0', 4); c.grad(31, 9, 36, 48, '#f0a0c0', '#3a6ad0'); [c.box(35+i % 3*10, 30+i//3*9, 7, 7, W, 2) for i in range(6)]
for k in range(8): c = C(98, 64); pc(c, k); put('computer', c, [40, 26, 20], .34, 1)
def audio(c, k):
    if k in (0, 5): a = ('#17171a', '#e8e4dc')[k > 0]; c.line(arcp(38, 36, 23, 27, pi, 2*pi, 24), a, 6); [c.box(38+s*23-7, 32, 14, 25, dark(a, .85), 7) for s in (-1, 1)]; [c.box(38+s*17-4, 33, 8, 23, '#3a3c40' if k == 0 else '#c8b8a0', 4) for s in (-1, 1)]
    elif k == 1: c.box(18, 6, 40, 64, '#3a2418', 2); c.oval(38, 22, 9, 9, K); c.oval(38, 22, 4, 4, '#8a9096'); c.oval(38, 49, 16, 16, K); c.oval(38, 49, 11, 11, '#4a4c52'); c.oval(38, 49, 4, 4, '#8a9096')
    elif k == 2: c.box(6, 26, 64, 30, '#1c4aa0', 14); [c.oval(38+s*17, 41, 10, 10, '#14306a') for s in (-1, 1)]; c.box(30, 21, 16, 5, '#26262b', 2)
    elif k == 3: c.box(4, 22, 68, 36, '#c8ccd0', 3); c.box(8, 27, 38, 12, '#0f2a3a', 1); c.txt(27, 33, 'FM 91.8', 'mont', 7, '#6af0f0', maxw=34); c.oval(59, 38, 9, 9, '#8a9096'); c.line([(59, 38), (64, 31)], K, 1.6); [c.oval(12+i*9, 48, 2.6, 2.6, '#5c6166') for i in range(4)]
    elif k == 4: c.box(5, 20, 66, 38, '#6a4226', 3); c.oval(30, 39, 17, 15, K); c.oval(30, 39, 5, 4.6, '#d8262c'); c.line([(58, 26), (56, 42), (44, 48)], '#dce0e4', 2.4); c.oval(58, 26, 4, 4, '#8a9096')
    elif k == 6: c.box(3, 34, 70, 13, K, 5); [c.oval(12+i*7.4, 40.5, 2.4, 2.4, '#3a3c40') for i in range(8)]
    else: [c.oval(28+i*20, 34, 7, 7, W) for i in range(2)]; [c.box(26+i*20-(i*0), 36, 5, 18, '#e4e6e8', 2) for i in range(2)]; [c.oval(28+i*20, 34, 6, 6, '#d8dce0', 1.6) for i in range(2)]; c.box(18, 56, 40, 14, '#e4e6e8', 6)
for k in range(8): c = C(76, 74); audio(c, k); put('audio', c, [26, 25, 18], .34, 1)
def machine(c, k):
    if k == 0: c.box(20, 4, 36, 78, '#dce0e4', 2); c.box(20, 30, 36, 1.4, '#8a9096'); [c.box(50, 12+i*24, 2, 13, '#8a9096') for i in range(2)]
    elif k == 1: c.box(10, 20, 56, 60, W, 2); c.box(10, 20, 56, 60, '#c8ccd0', 2); c.box(12, 22, 52, 56, W, 1); c.oval(38, 54, 20, 20, '#8a9096'); c.oval(38, 54, 15, 15, '#2a3a4a'); c.box(15, 25, 22, 6, '#e4e6e8'); c.oval(58, 28, 3.4, 3.4, '#5c6166')
    elif k == 2: c.box(10, 26, 56, 52, '#26262b', 2); c.box(15, 42, 46, 28, '#4a3a2a', 1); c.box(15, 36, 46, 2.4, '#c8ccd0'); [c.oval(18+i*13.4, 31, 2.8, 2.8, '#c8ccd0') for i in range(4)]
    elif k == 3: c.poly([(24, 30), (54, 30), (60, 76), (18, 76)], '#c8ccd0'); c.box(18, 72, 42, 6, K, 2); c.line(arcp(58, 50, 11, 15, -pi/2, pi/2), K, 5); c.oval(39, 28, 9, 4, K); c.poly([(24, 34), (12, 28), (24, 44)], '#c8ccd0')
    elif k == 4: c.oval(38, 32, 26, 26, '#c8ccd0', 1.6); [c.poly(sm([(38, 32), (38+cos(a)*20-sin(a)*9, 32+sin(a)*20+cos(a)*9), (38+cos(a)*23, 32+sin(a)*23)], 4), '#6ab0d0') for a in (0, 2.09, 4.19)]; c.oval(38, 32, 5, 5, '#3a3c40'); c.box(36, 58, 4, 18, '#c8ccd0'); c.oval(38, 78, 15, 3.6, '#3a3c40')
    elif k == 5: c.oval(38, 58, 28, 13, K); c.oval(38, 55, 28, 12, '#3a3c40'); c.oval(38, 52, 7, 3.4, '#8a9096'); c.oval(58, 56, 2, 1.4, '#3ae0a0')
    elif k == 6: c.box(4, 18, 68, 44, K, 2); c.grad(6, 20, 64, 39, '#f07c5a', '#3a2a8a'); [c.box(18+i*36, 62, 4, 6, K) for i in range(2)]
    else: c.box(12, 32, 52, 40, '#d8262c', 6); c.box(18, 27, 40, 8, '#3a1a1a', 2); c.box(62, 42, 5, 9, K, 2); [c.box(22+i*18, 18, 14, 12, '#d8a058', 3) for i in range(2)]
for k in range(8): c = C(76, 84); machine(c, k); put('machine', c, [44, 48.6, 40], .58, 1)
def tool(c, k):
    if k == 0: c.box(8, 18, 48, 17, '#f2b41e', 5); c.poly([(28, 32), (42, 32), (48, 62), (32, 62)], '#26262b'); c.box(56, 22, 12, 8, '#5c6166', 1); c.box(68, 25, 9, 2.4, '#c8ccd0'); c.box(26, 60, 26, 9, '#26262b', 2)
    elif k == 1: c.box(36, 22, 8, 50, '#c8843a', 2); c.box(20, 10, 34, 14, '#5c6166', 3); c.poly([(54, 12), (66, 20), (54, 22)], '#5c6166')
    elif k in (2, 5): a = ('#1c62b8', '#3aa24a')[k > 2]; c.box(16, 22, 48, 48, '#e4e6e8', 3); c.box(16, 34, 48, 24, a); c.word(40, 46, 'PAINT', 'black', 10, W, maxw=40); c.oval(40, 22, 24, 5, a); c.line(arcp(40, 26, 25, 20, pi, 2*pi), '#8a9096', 1.6)
    elif k == 3: c.box(8, 34, 64, 34, '#d8262c', 3); c.box(8, 34, 64, 11, '#8a1a1e', 3); c.line(arcp(40, 34, 14, 13, pi, 2*pi), K, 4); [c.box(20+i*34, 42, 7, 7, '#c8ccd0', 1) for i in range(2)]
    elif k == 4: c.poly([(6, 50), (62, 26), (62, 40), (14, 58)], '#c8ccd0'); [c.poly([(12+i*5, 58-i*1.8), (15+i*5, 61-i*1.8), (17+i*5, 56-i*1.8)], '#c8ccd0') for i in range(9)]; c.poly(sm([(58, 22), (76, 20), (78, 38), (62, 44)], 5), '#c8843a')
    elif k == 6: c.oval(40, 32, 15, 17, '#fbe8a8'); c.box(33, 48, 14, 14, '#c8ccd0', 2); [c.line([(33, 52+i*4), (47, 53+i*4)], '#8a9096', 1.2) for i in range(3)]; c.box(37, 62, 6, 4, K, 2)
    else: c.box(10, 26, 60, 10, '#f2c61e', 5); c.box(36, 34, 7, 14, '#8a9096'); c.box(33, 46, 13, 26, '#d8262c', 4)
for k in range(8): c = C(80, 76); tool(c, k); put('tool', c, [28, 26.6, 12], .32, 1)
# ---------------------------------------------------------------- linen to wear, small sizes, costumes
def under(c, k):
    if k in (0, 4): a = ('#17171a', '#e8b8c0')[k > 0]; [c.poly(sm([(38+s*3, 34), (38+s*8, 24), (38+s*24, 22), (38+s*28, 36), (38+s*14, 44)], 6), a) for s in (-1, 1)]; [c.line([(38+s*20, 23), (38+s*14, 6)], a, 2) for s in (-1, 1)]; c.box(8, 33, 60, 4, a, 1); c.poly([(12, 56), (64, 56), (62, 62), (44, 76), (32, 76), (14, 62)], a)
    elif k == 1: c.poly(sm([(26, 6), (30, 24), (46, 24), (50, 6), (56, 8), (56, 44), (62, 62), (44, 74), (32, 74), (14, 62), (20, 44), (20, 8)], 5), '#1c4aa0'); c.line([(20, 40), (56, 40)], '#6ad0f0', 3)
    elif k == 2: c.poly([(22, 8), (54, 8), (68, 24), (60, 32), (56, 28), (56, 44), (20, 44), (20, 28), (16, 32), (8, 24)], '#8ab0d8'); c.poly([(20, 46), (56, 46), (60, 82), (42, 82), (38, 58), (34, 82), (16, 82)], '#8ab0d8'); [c.oval(18+(i*13) % 42, 14+(i*17) % 62, 1.6, 1.6, W) for i in range(18)]; c.line([(38, 8), (38, 44)], '#5a80a8', 1)
    elif k == 3: [c.poly(sm([(12+i*20, 12), (24+i*20, 12), (24+i*20, 42), (32+i*20, 52), (28+i*20, 60), (12+i*20, 50)], 5), a) for i, a in enumerate(('#d8262c', '#17171a', '#6ad0c8'))]
    elif k == 5: c.poly([(24, 8), (52, 8), (64, 30), (56, 34), (58, 82), (18, 82), (20, 34), (12, 30)], '#f4e8e0'); c.poly([(32, 8), (44, 8), (38, 40)], '#d8a8a0'); c.box(18, 42, 40, 5, '#d8a8a0')
    elif k == 6: c.poly([(12, 30), (64, 30), (66, 62), (42, 62), (38, 48), (34, 62), (10, 62)], '#26304a'); c.box(12, 28, 52, 7, W); c.txt(38, 31.8, 'COTTON', 'mont', 4.6, K)
    else: c.poly([(14, 26), (62, 26), (64, 60), (40, 60), (38, 46), (36, 60), (12, 60)], '#f07c1e'); [c.oval(20+i*9, 40+i % 2*9, 3.4, 3.4, '#f7dc4a') for i in range(5)]; c.line([(34, 28), (36, 38)], W, 1.4); c.line([(42, 28), (40, 38)], W, 1.4)
for k in range(8): c = C(76, 88); under(c, k); put('under', c, [38, 44, 4], .52, 1)
def kid(c, k):
    A = ('#f7c81e', '#f39ac0', '#6ab0e8', '#6ac05a', '#e8dcc4', '#d8262c')[k]
    if k in (0, 3): c.poly([(24, 12), (50, 12), (66, 26), (58, 34), (53, 30), (53, 62), (21, 62), (21, 30), (16, 34), (8, 26)], A); c.icon(37, 40, ('pets', 'directions_car')[k > 0], 20, W)
    elif k in (1, 5): c.poly([(28, 8), (46, 8), (48, 30), (64, 66), (10, 66), (26, 30)], A); c.box(26, 28, 22, 4, W); [c.oval(18+i*9, 54+i % 2*5, 2, 2, W) for i in range(5)]
    elif k == 2: c.poly([(20, 14), (54, 14), (54, 34), (58, 70), (40, 70), (37, 46), (34, 70), (16, 70), (20, 34)], A); [c.line([(26+i*22, 14), (28+i*18, 4)], A, 4) for i in range(2)]; c.box(28, 22, 18, 12, dark(A, .85), 2)
    else: c.poly(sm([(24, 14), (32, 10), (42, 10), (50, 14), (62, 26), (54, 33), (51, 30), (51, 50), (44, 60), (30, 60), (23, 50), (23, 30), (20, 33), (12, 26)], 5), A); star(c, 37, 36, 7, '#6ab0a0')
for k in range(6): c = C(74, 74); kid(c, k); put('kidwear', c, [32, 32, 3], .42, 1)
def costume(c, k):
    if k == 0: c.poly(sm([(8, 30), (24, 22), (38, 30), (52, 22), (68, 30), (62, 48), (46, 50), (38, 42), (30, 50), (14, 48)], 6), '#7a4ab8'); [c.oval(38+s*15, 36, 7, 4.4, W) for s in (-1, 1)]; [leaf_(c, 38+s*24, 28, 24, -pi/2+s*.5, a) for s, a in ((-1, '#f2c61e'), (1, '#6ad0c8'))]
    elif k == 1: c.poly([(12, 56), (10, 22), (24, 40), (38, 14), (52, 40), (66, 22), (64, 56)], '#f2c61e'); c.box(12, 54, 52, 9, '#d8a42a', 1); [c.oval(20+i*18, 58, 3, 3, a) for i, a in enumerate(('#d8262c', '#1c62b8', '#d8262c'))]
    elif k == 2: c.poly(sm([(8, 46), (24, 40), (30, 18), (46, 18), (52, 40), (68, 46), (56, 56), (20, 56)], 6), '#1b1b1e'); skull(c, 38, 32, 8)
    elif k == 3: [c.oval(38+cos(i*.7)*21, 34+sin(i*.7)*19, 11, 11, ('#d8262c', '#f07c1e', '#f7dc4a')[i % 3]) for i in range(9)]; c.oval(38, 36, 17, 18, '#f6d3b2'); c.oval(38, 40, 5, 5, '#d8262c'); [c.oval(38+s*7, 32, 2, 3, K) for s in (-1, 1)]; c.line(arcp(38, 42, 9, 8, .3, pi-.3), '#d8262c', 2.4)
    elif k == 4: c.poly([(38, 4), (56, 54), (20, 54)], '#2a1a5a'); c.oval(38, 55, 32, 7, '#2a1a5a'); c.poly([(22, 48), (54, 48), (56, 54), (20, 54)], '#f07c1e'); star(c, 38, 32, 5, '#f7dc4a')
    elif k == 5: c.poly(sm([(26, 8), (50, 8), (58, 40), (68, 72), (8, 72), (18, 40)], 5), '#c81e2a'); c.box(28, 6, 20, 5, '#f2c61e', 2); bat(c, 38, 42, 15, K)
    elif k == 6: c.poly(sm([(20, 16), (38, 8), (56, 16), (62, 50), (54, 70), (46, 40), (30, 40), (22, 70), (14, 50)], 6), '#e8368f'); c.poly(sm([(24, 24), (38, 16), (52, 24), (48, 34), (28, 34)], 5), '#f07ab8')
    else: c.poly([(24, 8), (30, 14), (46, 14), (52, 8), (56, 30), (50, 44), (58, 72), (18, 72), (26, 44), (20, 30)], '#17171a'); [c.line([(34, 18+i*7), (42, 23+i*7)], '#d8262c', 1.4) for i in range(7)]; [c.line([(42, 18+i*7), (34, 23+i*7)], '#d8262c', 1.4) for i in range(7)]
for k in range(8): c = C(76, 78); costume(c, k); put('costume', c, [32, 33, 12], .42, 1)
# ---------------------------------------------------------------- stamps and coins, crystals and cards, irises, flowers in a bunch
for k in range(8):
    c = C(84, 60, '#26262b' if k % 2 else '#f4f0e4'); q = random.Random(60+k)
    if k % 2: [(c.oval(13+i*14.6, 16+j*15, 6, 6, a := mix(('#c8903a', '#c4cad0', '#a8683a')[q.randint(0, 2)], K, q.random()*.2)), c.oval(13+i*14.6, 16+j*15, 4.4, 4.4, dark(a, .82), .8)) for i in range(5) for j in range(3)]
    else: [(c.box(6+i*19, 5+j*27, 16, 22, W), c.box(7.4+i*19, 6.4+j*27, 13.2, 19.2, a := q.choice(('#c81e2a', '#1c4aa0', '#1f7a4a', '#e07a1e', '#7a4ab8', '#3ab0c8'))), c.icon(14+i*19, 15+j*27, q.choice(('flight', 'local_florist', 'account_balance', 'sailing', 'pets', 'star', 'train')), 10, light(a, .7)), c.txt(14+i*19, 23+j*27, str(q.choice((2, 5, 10, 20, 50))), 'mont', 3.6, W)) for i in range(4) for j in range(2)]
    put('stamp', c, [28, 20, 2], .26)
def magic(c, k):
    if k < 3: a = ('#9a6ad8', '#f0a8c0', '#6ac0d8')[k]; [c.poly([(x, 62), (x+w*.1, 62-h*.75), (x+w*.5, 62-h), (x+w*.9, 62-h*.7), (x+w, 62)], light(a, i*.16)) or c.poly([(x+w*.5, 62-h), (x+w*.9, 62-h*.7), (x+w, 62), (x+w*.5, 62)], dark(a, .75+i*.06)) for i, (x, w, h) in enumerate(((10, 18, 34), (42, 17, 38), (24, 22, 56), (34, 14, 24)))]; c.oval(36, 63, 28, 5, '#5a4a5a')
    elif k == 3: [(c.poly([(px+x*cos(t)-y*sin(t), py+x*sin(t)+y*cos(t)) for x, y in ((-10, -18), (10, -18), (10, 18), (-10, 18))], '#2a1a5a'), star(c, px, py, 7, '#f2c61e', 8, .4)) for px, py, t in ((20, 42, -.35), (36, 36, 0), (52, 42, .35))]
    elif k == 4: c.box(10, 58, 52, 5, '#8a5a34', 2); [c.line([(20+i*8, 58), (30+i*8, 20)], '#5a3a2a', 1.6) for i in range(3)]; [c.line(sm([(30+i*8, 20), (26+i*8, 14), (33+i*8, 9), (30+i*8, 3)], 4)[:14], '#b8b8c0', 1.2) for i in range(3)]
    elif k == 5: c.poly([(20, 66), (52, 66), (46, 54), (26, 54)], '#8a5a34'); c.oval(36, 34, 23, 23, '#8a9ae0'); c.oval(36, 34, 18, 18, '#b8b0f0'); c.oval(28, 26, 6, 5, W); star(c, 42, 42, 5, W, 4, .3)
    elif k == 6: c.box(14, 12, 44, 54, '#1f3a5a', 3); c.oval(36, 36, 15, 15, '#f2c61e', 2); c.poly(arcp(36, 36, 10, 10, .9, 5.4), '#f2c61e'); c.oval(40, 36, 8, 9, '#1f3a5a')
    else: c.box(16, 30, 40, 34, '#b8743a', 4); c.oval(36, 30, 20, 6, '#8a4a20'); c.oval(36, 30, 14, 4, '#e8d8b0'); c.line([(56, 20), (38, 32)], '#c8843a', 4)
for k in range(8): c = C(72, 70); magic(c, k); put('mystic', c, [18, 17.5, 10], .27, 1)
for a, b, d_ in (('#4a8ad8', '#c8e0f8', '#1c3a6a'), ('#5a9a4a', '#d8e88a', '#2a4a1a'), ('#8a5a24', '#e8b85a', '#3a1f0c'), ('#7a8a9a', '#e4e8f0', '#3a4450'), ('#3aa0a0', '#f0d88a', '#14484a'), ('#a86a2a', '#6ab06a', '#3a2410')):
    c = C(74, 74, '#0a0a0c'); q = random.Random(a); c.oval(37, 37, 30, 30, d_); [c.line([(37+cos(t)*11, 37+sin(t)*11), (37+cos(t+q.uniform(-.06, .06))*q.uniform(20, 29), 37+sin(t+q.uniform(-.06, .06))*q.uniform(20, 29))], mix(a, b, q.random()), .9) for t in [i*2*pi/150 for i in range(150)]]; c.oval(37, 37, 13, 13, b, 2); c.oval(37, 37, 10.5, 10.5, '#050506'); put('iris', c, [50, 50, 2], .62)
for i, P_ in enumerate((('#d8262c', '#a81a24'), ('#f7c81e', '#f0a01e'), ('#f39ac0', '#e86aa0'), ('#f4f4f2', '#e8dcc4'), ('#a88ad0', '#7a4ab8'), ('#f07c1e', '#f7c81e'), ('#d8262c', '#f4f4f2'), ('#f0b8a8', '#f8e0d8'))): c = C(72, 92); q = random.Random(80+i); c.poly([(12, 40), (60, 40), (44, 88), (28, 88)], ('#d8c8a8', '#e8e4dc', '#c8d8c8')[i % 3]); [leaf_(c, 36, 48, q.uniform(24, 34), -pi/2+(j-4)*.34, '#4a8a4a') for j in range(9)]; [(c.oval(x := 36+q.uniform(-21, 21), y_ := 28+q.uniform(-16, 14), 7.4, 7, a := q.choice(P_)), c.oval(x, y_, 4.2, 4, dark(a, .85)), c.oval(x, y_, 1.8, 1.8, dark(a, .68))) for _ in range(17)]; c.box(27, 62, 18, 4, '#c81e2a', 1); put('bouquet', c, [32, 41, 26], .54, 1)
for i, (a, b) in enumerate((('#d8302a', '#f06a4a'), ('#7a5a34', '#5a8a2a'), ('#f0e8dc', '#d8ccb8'), ('#2f4a24', '#4a6a34'), ('#f2d24a', '#f7e48a'), ('#f07c1e', '#f0a04a'), ('#6a2a5a', '#8a4a7a'), ('#5aa03a', '#8ac05a'))): c = C(88, 60); c.box(3, 26, 82, 32, '#b8864a', 2); [c.box(3, 34+j*11, 82, 1.2, '#8a5f2c') for j in range(2)]; c.box(8, 14, 72, 22, '#6a4a24', 2); q = random.Random(90+i); [c.ball(q.uniform(13, 75), q.uniform(10, 30), 6.6, mix(a, b, q.random())) for _ in range(46)]; c.box(3, 34, 82, 24, '#b8864a', 1); [c.box(3, 41+j*8, 82, 1.2, '#8a5f2c') for j in range(2)]; c.box(28, 40, 32, 13, W, 1); c.txt(44, 47, ('עגבניות', 'קיווי', 'פטריות', 'אבוקדו', 'תירס', 'קלמנטינות', 'חצילים', 'תפוחים')[i], 'heebo', 7.6, K, maxw=29); put('crate', c, [40, 27, 34], .40, 1)
# ---------------------------------------------------------------- after the texts of single shops: Nintendo only, what a tattoo studio needs, prints of one's own photos, swimwear
def g_cap(c): c.box(16, 34, 24, 24, '#e8a01e', 2); c.box(18, 36, 20, 20, '#f7c81e', 1); c.word(28, 46.5, '?', 'black', 17, W, out=(1, '#a86a10')); star(c, 28, 73, 9, '#fff0a0', 5, .5)
def g_barrel(c): c.oval(28, 54, 15, 19, '#8a4a1c'); [c.box(13.5, y, 29, 3, '#c8ccd0', 1) for y in (42, 62)]; [c.line([(28+k*6, 37), (28+k*6, 71)], '#6a3410', .9) for k in (-1, 0, 1)]; c.word(28, 54, 'DK', 'black', 11, '#f7c81e', out=(.8, '#7a1a10'))
def g_splat(c): [c.oval(28+cos(i*1.3)*13, 54+sin(i*1.3)*13, 7+i % 3*3, 7+i % 3*3, '#e8f02a' if i % 2 else '#4a1aa0') for i in range(7)]
for t, a, b, m in (('SUPER MARIO', '#2a8ae0', '#a8e0f8', g_cap), ('POKÉMON', '#f2b41e', '#e0562a', g_ball), ('MARIO KART WORLD', '#2a9ae0', '#8ae06a', g_kart), ('ZELDA', '#2a6a4a', '#e8d08a', g_sword), ('DONKEY KONG', '#e8a01e', '#3a8a2a', g_barrel), ('ANIMAL CROSSING', '#7ad0c8', '#f4f0c8', g_leaf), ('SPLATOON 3', '#7a2ad0', '#e8f02a', g_splat), (None, '#f4f4f2', '#dcdcd8', None)):
    c = C(56, 90); c.grad(0, 0, 56, 90, a, b); c.box(0, 0, 56, 11, '#e60012'); c.txt(28, 5.8, 'NINTENDO SWITCH 2', 'mont', 5, W, maxw=50)
    if t: m(c); c.word(28, 21, t, 'black', 9, W, out=(.8, dark(a, .5)), maxw=50); c.box(0, 0, 1.6, 90, dark(a, .6))
    else: c.box(5, 38, 46, 25, '#1b1c1f', 3); c.box(13, 40.5, 30, 20, '#3a6ad8', 1); c.poly([(13, 60.5), (13, 54), (22, 47), (30, 54), (43, 45), (43, 60.5)], '#3aa24a'); c.box(5, 38, 6.4, 25, '#5ad0f0', 2.6); c.box(44.6, 38, 6.4, 25, '#f2584a', 2.6); [c.oval(x, y, 1.8, 1.8, K) for x, y in ((8.2, 45), (47.8, 54))]; c.box(0, 79, 56, 11, '#e60012')
    put('switch', c, [10.5, 17, 1.2], .23)
def ink(c, k):
    if k < 5: a, t = (('#16161a', 'BLACK'), ('#c81e2a', 'RED'), ('#1c5ac8', 'BLUE'), ('#2a8a3a', 'GREEN'), ('#f2b41e', 'YELLOW'))[k]; c.poly([(26, 24), (34, 24), (32, 6), (28, 6)], '#2a2a2c'); c.box(18, 24, 24, 60, a, 5); c.box(18, 40, 24, 30, '#f4f1ea'); c.txt(30, 48, 'TATTOO INK', 'mont', 3.8, K, maxw=22); c.txt(30, 57, t, 'mont', 5.4, K if k == 4 else a, maxw=21); c.txt(30, 65, '30 ml', 'mont5', 3.6, '#666666')
    elif k == 5: c.box(4, 34, 52, 50, '#17171a', 1); c.box(4, 34, 52, 12, '#8a1a24'); c.txt(30, 40.4, 'CARTRIDGES', 'mont', 6, W, maxw=48); [(c.box(10+i*11, 54, 7, 18, '#c8ccd0', 1.5), c.box(13+i*11, 72, 1, 6, '#e8e8ea')) for i in range(4)]
    elif k == 6: c.box(24, 10, 12, 44, '#26262b', 5); c.box(24, 24, 12, 3, '#c8a24a'); c.box(25.5, 54, 9, 14, '#8a9096', 2); c.poly([(27, 68), (33, 68), (31, 80), (29, 80)], '#c8ccd0'); c.box(29.6, 80, .9, 5, '#8a9096')
    else: c.box(3, 44, 54, 40, '#2f5ab8', 1); c.oval(30, 58, 12, 5, '#17171a'); c.poly(sm([(24, 58), (22, 38), (27, 40), (30, 34), (33, 40), (38, 38), (36, 58)], 4), '#26262b'); c.txt(30, 74, 'GLOVES', 'mont', 8, W, maxw=46)
for k in range(8): c = C(60, 88); ink(c, k); put('ink', c, [9, 13.2, 6], .20, 1)
def view(c, x, y, w, h, k):
    if k == 0: c.grad(x, y, w, h*.6, '#f07c4a', '#f7d48a'); c.oval(x+w*.6, y+h*.52, w*.10, w*.10, '#fff0b8'); c.grad(x, y+h*.58, w, h*.42, '#d8785a', '#1c4a6a')
    elif k == 1: c.grad(x, y, w, h, '#1b2350', '#c86a8a'); [c.box(x+w*a, y+h*(1-b), w*.13, h*b, '#0d1020') for a, b in ((.04, .4), (.2, .62), (.36, .34), (.52, .74), (.68, .5), (.84, .36))]; [c.box(x+w*(.55+i*.035), y+h*(.34+j*.09), w*.014, h*.03, '#ffe08a') for i in range(2) for j in range(6)]
    elif k == 2: c.grad(x, y, w, h, '#8ac8a0', '#3a7a4a'); [c.oval(x+w/2+cos(i*pi/4)*w*.2, y+h/2+sin(i*pi/4)*w*.2, w*.13, w*.13, '#f4f4f2') for i in range(8)]; c.oval(x+w/2, y+h/2, w*.12, w*.12, '#f2c61e')
    else: c.grad(x, y, w, h, '#5ab4e8', '#d8f0fa'); c.box(x, y+h*.72, w, h*.28, '#e8d0a0'); c.box(x, y+h*.62, w, h*.11, '#2a8ab8'); c.poly([(x+w*.2, y+h*.6), (x+w*.5, y+h*.3), (x+w*.8, y+h*.6)], '#d8262c'); c.line([(x+w*.5, y+h*.3), (x+w*.5, y+h*.86)], '#7a5a3a', 1.4)
def photo(c, k):
    if k in (0, 1, 2, 3): a = ('#17171a', '#8a5a34', '#c8a24a', W)[k]; c.box(4, 4, 56, 76, a); c.box(8, 8, 48, 68, '#f7f5f0'); view(c, 12, 14, 40, 56, k)
    elif k == 4: c.oval(49, 52, 10, 13, '#dfe3e6', 4); c.box(10, 30, 38, 46, '#f0f2f3', 3); view(c, 14, 38, 30, 28, 0)
    elif k == 5: c.box(4, 20, 56, 44, '#8a5a34'); view(c, 6, 22, 52, 40, 3); [c.line([(6, 22+i*10), (58, 22+i*10)], '#5a7a8a', .6) for i in range(1, 4)]; [c.line([(6+i*10.4, 22), (6+i*10.4, 62)], '#5a7a8a', .6) for i in range(1, 5)]
    elif k == 6: c.oval(32, 20, 9, 9, '#a8aeb4', 2.4); c.line([(32, 29), (32, 38)], '#a8aeb4', 2); c.box(16, 38, 32, 40, '#dfe3e6', 4); view(c, 19, 42, 26, 32, 2)
    else: c.poly(sm([(6, 22), (32, 18), (58, 22), (61, 48), (58, 74), (32, 78), (6, 74), (3, 48)], 5), '#e8e2d8'); view(c, 13, 28, 38, 40, 1)
for k in range(8): c = C(64, 84); photo(c, k); put('photo', c, [25, 33, 2], .42, 1)
def swim(c, k):
    if k in (0, 3): a, b = (('#1c2a5a', '#d8262c'), ('#17171a', '#3a3a40'))[k > 0]; c.poly(sm([(17, 6), (21, 24), (37, 24), (41, 6), (46, 8), (45, 42), (51, 60), (34, 74), (24, 74), (7, 60), (13, 42), (12, 8)], 5), a); c.line([(13.4, 42), (44.6, 42)], b, 3)
    elif k in (1, 4): a = ('#e86aa0', '#1f9a9a')[k > 1]; [c.poly([(29+s*2, 32), (29+s*11, 12), (29+s*20, 32)], a) for s in (-1, 1)]; c.line([(8, 32), (50, 32)], a, 1.4); [c.line([(29+s*11, 13), (29+s*5, 3)], a, 1.2) for s in (-1, 1)]; c.poly([(9, 52), (49, 52), (33, 74), (25, 74)], a); [c.oval(14+(i*11) % 32, 24+(i*17) % 7 if i % 2 else 55+(i*7) % 9, 1.4, 1.4, W) for i in range(9)] if k > 1 else None
    elif k == 2: c.poly([(8, 20), (50, 20), (54, 66), (32, 66), (29, 44), (26, 66), (4, 66)], '#2a9ae0'); c.box(8, 19, 42, 5, W); [leaf_(c, x, y, 13, -1.2+x*.05, '#f7dc4a') for x, y in ((14, 44), (40, 40), (12, 62), (44, 62), (30, 36))]
    elif k == 5: c.poly([(11, 14), (47, 14), (47, 62), (33, 62), (29, 34), (25, 62), (11, 62)], '#17171a'); [c.poly([(x, 20), (x+3, 20), (x+3, 60), (x, 60)], '#d8262c') for x in (13, 42)]
    else: c.poly(arcp(29, 36, 22, 24, pi, 2*pi), '#d8262c'); c.box(7, 35, 44, 4, '#b81a22', 1); [c.oval(29+s*11, 60, 9.5, 6.4, '#1b1c1f') or c.oval(29+s*11, 60, 6.6, 4, '#5ab4e8') for s in (-1, 1)]; c.box(26, 58.6, 6, 2.6, '#1b1c1f', 1)
for k in range(7): c = C(58, 80); swim(c, k); put('swim', c, [34, 47, 3], .54, 1)
put('blank', C(24, 24, W), [10, 10, 0])
# ---------------------------------------------------------------- the sheet: rows by height, 3 px of its own edge around every picture
P, N = 3, 2048; L_, cells, y, rows_, by = [], {}, 0, [], dict(items)          # every set lies in one row: the painted fronts step from one picture to the next
for k in sorted(sets, key=lambda k: (-by[sets[k][0][0]].height, -len(sets[k]))):
    I_ = [(q[0], by[q[0]]) for q in sets[k]]; w, h = sum(im.width+2*P for _, im in I_), I_[0][1].height+2*P; r = next((r for r in rows_ if r[2] >= h and r[0]+w <= N), None)
    if not r: r = [0, y, h]; rows_.append(r); y += h
    for n, im in I_: L_.append((n, im, r[0]+P, r[1]+P)); r[0] += im.width+2*P
H_ = (y+63)//64*64; sheet = Image.new('RGB', (N, H_), (128, 128, 128))
for n, im, x, y in L_:
    w, h = im.width+2*P, im.height+2*P; big = im.resize((w, h)); big.paste(im, (P, P)); [big.paste(im.crop((0, 0, 1, im.height)), (k, P)) or big.paste(im.crop((im.width-1, 0, im.width, im.height)), (w-1-k, P)) for k in range(P)]
    top, bot = big.crop((0, P, w, P+1)), big.crop((0, h-1-P, w, h-P)); [big.paste(top, (0, k)) or big.paste(bot, (0, h-1-k)) for k in range(P)]; sheet.paste(big, (x-P, y-P)); cells[n] = [x+.5, y+.5, im.width-1, im.height-1]
sheet.save(os.path.join(OUT, 'ware.webp'), quality=78, method=6); json.dump(dict(h=H_, cells=cells, sets=sets, row=row), open(os.path.join(OUT, 'ware.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(items), 'pictures in', len(sets), 'sets, 2048 x', H_, 'px,', os.path.getsize(os.path.join(OUT, 'ware.webp'))//1024, 'KB')
