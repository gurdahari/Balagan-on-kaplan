"""Furniture and goods for rooms, terraces and market stalls (used by sarona.py and sarona_market.py). Local frame: x right, y up, front = +z."""
from sarona_house import *
STEEL, BRASS, COPPER, BLACK = lin('#c9cccd'), lin('#b8975a'), lin('#b87a58'), lin('#26282a'); MARBLE = lin('#f4efe6'); LEAF, LEAF2 = lin('#4d7a3a'), lin('#6c9148'); TERRA = lin('#b9785c'); CANVAS = lin('#f2ead9')
def chair(M, x, z, yaw, kind='bistro', col=None, y=0., spot=True, solid=False):
    c = col or PWOOD
    with M.push(x, y, z, yaw):                                                     # sitting person looks to +z
        if kind == 'bistro':                                                       # bent metal frame, slatted seat
            for sx in (-1, 1): M.tube('plain', (sx*.19, 0, .19), (sx*.17, .45, .15), .013, BLACK, 1, 3); M.tube('plain', (sx*.20, 0, -.21), (sx*.18, .86, -.20), .013, BLACK, 1, 3)
            M.box('plain', -.20, .44, -.19, .20, .465, .19, c, 0, 'xXYzZ'); [M.box('plain', -.18, .62+k*.10, -.215, .18, .68+k*.10, -.195, c, 0, 'YzZ') for k in (0, 1)]
        elif kind == 'wood':
            for sx in (-1, 1): M.box('world', sx*.18-.018, 0, .15, sx*.18+.018, .43, .186, WOOD, VN, 'xXZ'); M.box('world', sx*.18-.018, 0, -.20, sx*.18+.018, .88, -.166, WOOD, VN, 'xXzZ')
            M.box('world', -.21, .43, -.20, .21, .47, .20, sh(WOOD, 1.1), VN, 'xXYzZ'); M.box('world', -.18, .70, -.195, .18, .86, -.172, WOOD, VN, 'YyzZ')
        elif kind == 'arm':                                                          # upholstered armchair
            M.bbox('plain', -.36, .10, -.36, .36, .42, .36, c, 0, .04); M.bbox('plain', -.36, .42, -.36, .36, .84, -.20, c, 0, .05); [M.bbox('plain', s*.30-.07, .42, -.22, s*.30+.07, .60, .34, sh(c, .92), 0, .03) for s in (-1, 1)]
        else:                                                                        # shell chair
            for sx in (-1, 1): M.tube('plain', (sx*.20, 0, .20), (sx*.13, .43, .10), .014, PWOOD, 0, 3); M.tube('plain', (sx*.20, 0, -.20), (sx*.13, .43, -.10), .014, PWOOD, 0, 3)
            M.quad('plain', (-.21, .44, .20), (.21, .44, .20), (.19, .43, -.17), (-.19, .43, -.17), c, 1); M.quad('plain', (-.19, .43, -.17), (.19, .43, -.17), (.17, .80, -.25), (-.17, .80, -.25), c, 1)
    if spot: M.push(x, y, z, yaw); M.spot('seat', 0, 0 if kind != 'arm' else -.02, .0, 0); M.pop()
def stool(M, x, z, yaw=0., y=0., col=None, h=.74, spot=True):
    c = col or PWOOD
    with M.push(x, y, z, yaw):
        M.lathe('plain', 0, h-.05, 0, [(.15, 0), (.17, .03), (.165, .05)], 8, c, 0)
        for k in range(4): a = math.pi/4+k*math.pi/2; M.tube('plain', (.19*math.sin(a), 0, .19*math.cos(a)), (.10*math.sin(a), h-.05, .10*math.cos(a)), .012, BLACK, 1, 3)
        M.box('plain', -.13, .26, -.13, .13, .275, .13, BLACK, 1, 'xXzZ')
        if spot: M.spot('seat', 0, h-.45, 0, 0, high=True)
def table(M, x, z, yaw=0., kind='round', y=0., w=.7, d=.7, top=None, set_=True, seed=0):
    with M.push(x, y, z, yaw):
        if kind == 'round': M.lathe('plain', 0, .71, 0, [(w/2, 0), (w/2, .025)], 14, top or MARBLE, 4); M.lathe('plain', 0, 0, 0, [(.22, 0), (.20, .03), (.03, .06), (.026, .71)], 8, BLACK, 1, cap=False)
        elif kind == 'wood':
            M.box('world', -w/2, .70, -d/2, w/2, .745, d/2, top or WOOD, VN); [M.box('world', sx*(w/2-.07)-.03, 0, sz*(d/2-.07)-.03, sx*(w/2-.07)+.03, .70, sz*(d/2-.07)+.03, WOOD2, VN, 'xXzZ') for sx in (-1, 1) for sz in (-1, 1)]
        else: M.box('plain', -w/2, .70, -d/2, w/2, .735, d/2, top or LWHITE, 1); M.box('plain', -.03, .03, -.03, .03, .70, .03, BLACK, 1, 'xXzZ'); M.box('plain', -.24, 0, -.24, .24, .03, .24, BLACK, 1, 'xXYzZ')
        if set_: tabletop(M, .745, w, d, seed)
        M.solid(-w/2+.05, 0, -d/2+.05, w/2-.05, .75, d/2-.05)
def tabletop(M, y, w, d, seed=0):
    r = random.Random(seed*7+3); k = seed % 3
    M.lathe('plain', .02, y, .02, [(.035, 0), (.03, .10), (.035, .12)], 6, [STEEL, lin('#ddd6c8'), TERRA][k], 1)
    for sg in (-1, 1):
        a, b = sg*w*.27, sg*.05; M.lathe('plain', a, y+.002, b, [(.085, 0), (.105, .012)], 8, LWHITE, 1)
        if r.random() < .7: M.lathe('plain', a+.10, y, b+.14*sg, [(.032, 0), (.038, .075)], 6, [lin('#e9e2d6'), lin('#b8d0d2')][sg > 0], 1)
def parasol(M, x, z, y=0., r=1.6, h=2.5, col=CANVAS, n=8, square=False):
    n = 4 if square else n; a0 = math.pi/4 if square else 0; R = r*1.35 if square else r
    M.lathe('world', x, y, z, [(.30, 0), (.28, .09), (.06, .13)], 8, lin('#c9c4b8'), CO); M.tube('plain', (x, y+.1, z), (x, y+h+.35, z), .025, PWOOD, 0, 6); q = [(x+R*math.sin(a0+math.tau*k/n), y+h-.25, z+R*math.cos(a0+math.tau*k/n)) for k in range(n)]; t = (x, y+h+.30, z)
    for k in range(n):
        a, b = q[k], q[(k+1) % n]; c = sh(col, 1-.05*(k % 2)); M.poly3('world', [a, b, t], c, 23); M.poly3('world', [b, a, t], sh(c, .55), 23) if False else None; M.quad('world', (a[0], a[1]-.16, a[2]), (b[0], b[1]-.16, b[2]), b, a, sh(c, .96), 23); M.tube('plain', (x, y+h-.25, z), tuple((np.array(a)+np.array(t))/2), .010, PWOOD, 0, 3)
    M.lathe('plain', x, y+h+.30, z, [(.03, 0), (.035, .05), (.0, .09)], 6, PWOOD, 0)
def pot(M, x, z, y=0., s=1., kind='bush', col=TERRA, square=False):
    if square: M.box('world', x-.24*s, y, z-.24*s, x+.24*s, y+.42*s, z+.24*s, col, PL, 'xXYzZ')
    else: M.lathe('world', x, y, z, [(.15*s, 0), (.21*s, .34*s), (.235*s, .35*s), (.235*s, .40*s)], 9, col, PL)
    top = y+.40*s; r = random.Random(int(x*31+z*17))
    if kind == 'bush': blob(M, x, top+.24*s, z, .33*s, .30*s, 21, lin('#e8f0d8'), r)
    elif kind == 'ball': M.tube('world', (x, top, z), (x, top+.55*s, z), .022*s, WOOD2, 22, 4); blob(M, x, top+.80*s, z, .30*s, .30*s, 21, lin('#dfe9cc'), r)
    elif kind == 'spiky':
        for k in range(12): a = k*2.4; e = r.uniform(.5, .8)*s; q = .30*s+r.random()*.2*s; M.poly3('plain', [(x+.05*math.sin(a+1.2), top-.02, z+.05*math.cos(a+1.2)), (x+.05*math.sin(a-1.2), top-.02, z+.05*math.cos(a-1.2)), (x+q*math.sin(a), top+e, z+q*math.cos(a))], sh(LEAF, r.uniform(.8, 1.2)), 0)
    elif kind == 'flowers':
        blob(M, x, top+.10*s, z, .28*s, .16*s, 21, lin('#e8f0d8'), r); c = r.choice([lin('#c8506a'), lin('#e8c04a'), lin('#e9e4ea'), lin('#d2602f')]); [M.lathe('plain', x+.24*s*math.sin(k*2.4)*(.4+.6*(k % 3)/2), top+.20*s, z+.24*s*math.cos(k*2.4)*(.4+.6*(k % 3)/2), [(.028*s, 0), (.0, .03*s)], 4, c, 0) for k in range(9)]
def blob(M, x, y, z, rx, ry, l, col, r=None, seg=7, rows=4):
    """uneven round shape (shrubs, dough, heaps)"""
    r = r or random.Random(1); pts = []; idx = []
    for j in range(rows+1):
        t = math.pi*j/rows
        for i in range(seg): a = math.tau*i/seg+j*.4; k = r.uniform(.86, 1.12) if 0 < j < rows else 1; pts.append((x+rx*k*math.sin(t)*math.sin(a), y-ry*math.cos(t)*k, z+rx*k*math.sin(t)*math.cos(a)))
    for j in range(rows):
        for i in range(seg): a, b, c, d = j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+i, (j+1)*seg+(i+1) % seg; idx += [(a, b, d), (a, d, c)]
    M.mesh('world' if l is not None else 'plain', pts, idx, col, l or 0)
def lamp(M, x, z, ytop, drop, kind='dome', col=BLACK, y=0.):
    """pendant lamp hanging from ytop"""
    b = ytop-drop; M.tube('plain', (x, ytop, z), (x, b+.2, z), .006, BLACK, 0, 3)
    if kind == 'dome': M.lathe('plain', x, b, z, [(.19, 0), (.17, .09), (.09, .17), (.03, .21)], 10, col, 1, cap=False); M.lathe('glow', x, b+.02, z, [(.0, 0), (.10, .015), (.0, .06)], 8, lin('#ffe0b0'), 0)
    elif kind == 'globe': M.lathe('glow', x, b, z, [(.0, 0), (.09, .03), (.13, .12), (.09, .22), (.03, .25)], 9, lin('#ffe6c0'), 0)
    elif kind == 'bulb': M.lathe('glow', x, b+.05, z, [(.0, 0), (.035, .03), (.04, .07), (.018, .13)], 6, lin('#ffd598'), 0); M.lathe('plain', x, b+.18, z, [(.022, 0), (.018, .07)], 6, BRASS, 2)
    elif kind == 'basket':
        for k in range(12): a = math.tau*k/12; q = [(x+R*math.sin(a), b+h, z+R*math.cos(a)) for R, h in ((.10, 0), (.24, .12), (.24, .24), (.06, .40))]; M.path('plain', q, .006, lin('#c8a878'), 0, 3)
        M.lathe('glow', x, b+.12, z, [(.0, 0), (.06, .05), (.0, .12)], 6, lin('#ffe0b0'), 0)
BOT = [lin('#2f4a34'), lin('#3a2a22'), lin('#b9c4a0'), lin('#6b1f28'), lin('#d9dfe0'), lin('#8a5a2a')]
def bottle(M, x, y, z, kind=0, seg=6, h=.31, half=False):
    """bottle; half = only what one sees of it on a shelf"""
    c = BOT[kind % 6]; k2 = [lin('#7d1f2a'), lin('#c0a050'), BLACK][kind % 3]
    if half:
        A = (-1.35, 0, 1.35); R = lambda r, y_: [(x+r*math.sin(a), y+y_, z+r*math.cos(a)) for a in A]; q0, q1, q2, q3 = R(.037, 0), R(.037, h*.60), R(.014, h*.76), R(.014, h)
        for p, q, cc in ((q0, q1, c), (q1, q2, sh(c, 1.25)), (q2, q3, k2)):
            for i in (0, 1): M.quad('plain', p[i], p[i+1], q[i+1], q[i], cc, 4)
        M.quad('plain', (x-.030, y+h*.14, z+.0375), (x+.030, y+h*.14, z+.0375), (x+.030, y+h*.44, z+.0375), (x-.030, y+h*.44, z+.0375), [LWHITE, LWHITE, LWHITE, lin('#d9c9a0')] if kind % 2 else LWHITE, 0); return
    M.lathe('plain', x, y, z, [(.037, 0), (.037, h*.58), (.014, h*.74), (.014, h)], seg, c, 4, cap=False); M.lathe('plain', x, y+h*.82, z, [(.0155, 0), (.0155, h*.18), (0, h*.19)], seg, k2, 0, cap=False); M.quad('plain', (x-.028, y+h*.16, z+.034), (x+.028, y+h*.16, z+.034), (x+.028, y+h*.46, z+.034), (x-.028, y+h*.46, z+.034), LWHITE, 0)
def shelf(M, x0, x1, y0, y1, z, d=.30, n=4, col=WOOD, back=True, fill=None, l=VN):
    """wall shelving: back at z, front at z+d; fill(x0, x1, y, z) puts goods on a board"""
    t = .035; [M.box('world', a, y0, z, b, y1, z+d, col, l, 'xXYZ') for a, b in ((x0, x0+t), (x1-t, x1))]; m = max(1, round((x1-x0)/1.1))
    if back: M.quad('world', (x0, y0, z+.01), (x1, y0, z+.01), (x1, y1, z+.01), (x0, y1, z+.01), sh(col, .6), l)
    for i in range(1, m): X = x0+(x1-x0)*i/m; M.box('world', X-t/2, y0, z, X+t/2, y1, z+d-.01, col, l, 'xXZ')
    for j in range(n+1):
        y = y0+(y1-y0)*j/n; y = min(y, y1-t); M.box('world', x0, y, z, x1, y+t, z+d, col, l, 'YyZ')
        if fill and j < n: fill(x0+t+.03, x1-t-.03, y+t, z+d*.5, (y1-y0)/n-t)
def goods(M, x0, x1, y, z, h, r, kinds=('jar', 'box', 'bottle'), half=True):
    """row of things on a shelf (half: seen from the front only)"""
    x = x0+.04; H = math.pi*.52
    def turn(px, prof, col, l, seg=7):
        if half: M.lathe('plain', px, y, z, prof, 4, col, l, -H, H, cap=False); (R, h_) = prof[-1]; M.poly3('plain', [(px+R*math.sin(-H+2*H*i/4), y+h_, z+R*math.cos(-H+2*H*i/4)) for i in range(5)], sh(col, 1.1), l)
        else: M.lathe('plain', px, y, z, prof, seg, col, l)
    while x < x1-.05:
        k = r.choice(kinds)
        if k == 'jar': w = r.uniform(.08, .11); hh = min(h-.04, r.uniform(.11, .17)); c = r.choice([lin('#c98f3a'), lin('#7a8a3a'), lin('#a8442c'), lin('#e4d6b0'), lin('#5c3b2a'), lin('#c9b26a')]); turn(x+w/2, [(w*.46, 0), (w*.46, hh*.82), (w*.40, hh)], c, 4); x += w+.025
        elif k == 'box': w = r.uniform(.09, .18); hh = min(h-.04, r.uniform(.12, .24)); c = r.choice([lin('#d9c7a2'), lin('#b04a3a'), lin('#4f6f7f'), lin('#e8e2d2'), lin('#78865a'), lin('#d8a548')]); M.box('plain', x, y, z-.06, x+w, y+hh, z+.07, c, 0, 'xXYZ' if half else 'xXYzZ'); M.quad('plain', (x+.015, y+hh*.25, z+.0735), (x+w-.015, y+hh*.25, z+.0735), (x+w-.015, y+hh*.6, z+.0735), (x+.015, y+hh*.6, z+.0735), LWHITE if c[0]*c[1] < .4 else sh(c, .5), 0); x += w+.012
        elif k == 'book': w = r.uniform(.025, .05); hh = min(h-.03, r.uniform(.20, .28)); M.box('plain', x, y, z-.08, x+w, y+hh, z+.08, r.choice([lin('#7d3b32'), lin('#33506a'), lin('#5f6b45'), lin('#c8b58a'), lin('#ddd8cc'), lin('#8d6a45')]), 0, 'XYZ' if half else 'xXYzZ'); x += w+.003
        elif k == 'bottle': bottle(M, x+.05, y, z, r.randrange(6), 6, min(.31, h-.03), half); x += .116
        elif k == 'ceramic': s = r.uniform(.05, .10); hh = min(h-.04, r.uniform(.10, .28)); turn(x+s, [(s*.6, 0), (s, hh*.4), (s*.55, hh*.8), (s*.7, hh)], r.choice([LWHITE, lin('#8fa8a8'), lin('#c98d70'), lin('#3f4f5a'), lin('#d8cdb0')]), 1, 8); x += 2*s+.06
        elif k == 'basket': w = .26; M.box('world', x, y, z-.10, x+w, y+.12, z+.11, lin('#e8c890'), 31, 'xXYZ' if half else 'xXYzZ'); blob(M, x+w/2, y+.12, z, .11, .05, None, r.choice([lin('#c9a060'), lin('#a8442c'), lin('#8a9a4a')]), r, 6, 3); x += w+.04
        else: x += .12
def counter(M, x0, x1, z0, z1, h=1.02, front='wood', top=None, col=WOOD, glass=False, toe=True):
    """service counter along x, customers at +z"""
    L = {'wood': VN, 'tile': 29, 'painted': 24, 'stone': LS, 'brick': BR, 'steel': 26, 'plaster': PL}[front]; M.box('world', x0+.03, .10, z0, x1-.03, h-.05, z1-.04, col, L, 'xXzZ'); M.box('plain', x0+.06, 0, z0+.02, x1-.06, .10, z1-.10, BLACK, 0, 'xXzZ'); M.box('plain', x0, h-.05, z0-.02, x1, h, z1+.02, top or MARBLE, 4)
    if front == 'wood':
        n = max(1, round((x1-x0)/.62))
        for i in range(n): a, b = x0+.03+(x1-x0-.06)*i/n+.05, x0+.03+(x1-x0-.06)*(i+1)/n-.05; M.box('world', a, .20, z1-.045, b, h-.14, z1-.018, sh(col, .85), VN, 'xXyYZ')
    if glass:                                                                      # curved display case on the counter
        g = lin('#dfeef0'); M.quad('glass', (x0+.05, h, z1-.03), (x1-.05, h, z1-.03), (x1-.05, h+.34, z1-.10), (x0+.05, h+.34, z1-.10), g); M.quad('glass', (x0+.05, h+.34, z1-.10), (x1-.05, h+.34, z1-.10), (x1-.05, h+.36, z0+.12), (x0+.05, h+.36, z0+.12), g); M.box('plain', x0+.04, h+.33, z1-.115, x1-.04, h+.345, z1-.085, STEEL, 2); [M.box('plain', X-.01, h, z0+.10, X+.01, h+.35, z1-.05, STEEL, 2, 'xXZ') for X in (x0+.05, x1-.05)]
    M.solid(x0, 0, z0, x1, h+(.3 if glass else 0), z1)
def espresso(M, x, y, z):
    """coffee machine seen from the barista's side as well"""
    M.bbox('plain', x-.42, y+.05, z-.24, x+.42, y+.50, z+.24, STEEL, 2, .03); M.box('plain', x-.38, y+.30, z-.32, x+.38, y+.42, z-.24, BLACK, 1); M.box('plain', x-.40, y, z-.22, x+.40, y+.05, z+.2, BLACK, 0, 'xXzZ'); [M.lathe('plain', x+k*.22, y+.20, z-.30, [(.03, 0), (.035, .10)], 6, STEEL, 2) for k in (-1, 0, 1)]; [M.lathe('plain', x-.30+.12*k, y+.50, z+.05*(k % 2), [(.028, 0), (.036, .06)], 6, LWHITE, 1) for k in range(6)]
    M.box('plain', x+.50, y, z-.12, x+.70, y+.34, z+.12, BLACK, 1); M.lathe('plain', x+.60, y+.34, z, [(.05, 0), (.10, .20)], 6, lin('#5a3a28'), 4)
def register(M, x, y, z, yaw=math.pi):
    with M.push(x, y, z, yaw): M.box('plain', -.10, 0, -.08, .10, .04, .08, BLACK, 1); M.quad('plain', (-.15, .06, .04), (.15, .06, .04), (.15, .25, -.06), (-.15, .25, -.06), BLACK, 1); M.quad('glow', (-.135, .075, .036), (.135, .075, .036), (.135, .235, -.050), (-.135, .235, -.050), lin('#5f8fa0'), 0)
def cakes(M, x0, x1, y, z, r, n=None):
    n = n or max(1, int((x1-x0)/.36))
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n; k = r.randrange(4); M.lathe('plain', x, y, z, [(.05, 0), (.03, .05), (.14, .06), (.14, .07)], 9, LWHITE, 1)
        if k < 2: M.lathe('plain', x, y+.07, z, [(.115, 0), (.115, .075)], 10, [lin('#6a4632'), lin('#f0d9b0')][k], 0); M.lathe('plain', x, y+.145, z, [(.118, 0), (.10, .012)], 10, [lin('#f4ead8'), lin('#b0394a')][k], 1)
        elif k == 2: [M.lathe('plain', x+.06*math.sin(a), y+.07, z+.06*math.cos(a), [(.03, 0), (.04, .035), (.0, .06)], 6, lin('#c8904a'), 0) for a in (0, 2.1, 4.2)]
        else: [M.box('plain', x-.09+.065*j, y+.07, z-.06, x-.04+.065*j, y+.12, z+.06, lin(['#c98a4a', '#8a5a3a', '#e6cf9a'][j]), 0, 'xXYZ') for j in range(3)]
def picture(M, x, y, w, h, z=.02, kind='sepia', r=None, fc=DARKWOOD):
    """framed picture on a wall (wall frame). sepia = invented old photograph made of a few plain shapes"""
    r = r or random; t = .045; M.box('world', x-w/2-t, y-h/2-t, 0, x+w/2+t, y+h/2+t, z+.015, fc, VN, 'xXyY'); M.wallpoly('world', sbox(x-w/2-t, y-h/2-t, x+w/2+t, y+h/2+t).difference(sbox(x-w/2, y-h/2, x+w/2, y+h/2)), fc, VN, z+.015); q = lambda a, b, c, d, col, e: M.quad('plain', (x+a*w/2, y+b*h/2, z+e), (x+c*w/2, y+b*h/2, z+e), (x+c*w/2, y+d*h/2, z+e), (x+a*w/2, y+d*h/2, z+e), col, 0)
    P = [lin('#e4d3b0'), lin('#bfa27a'), lin('#8d6f4c'), lin('#5d452e'), lin('#d2ba92')]
    if kind == 'sepia':
        q(-1, -1, 1, 1, lin('#efe5cf'), 0.); q(-.88, -.84, .88, .84, P[0], .003); k = r.randrange(4); hz = r.uniform(-.35, -.1); q(-.88, -.84, .88, hz, P[1], .006)
        if k == 0: a = r.uniform(-.5, 0); q(a, hz-.1, a+.7, hz+.45, P[2], .009); M.poly3('plain', [(x+(a-.06)*w/2, y+(hz+.45)*h/2, z+.010), (x+(a+.76)*w/2, y+(hz+.45)*h/2, z+.010), (x+(a+.35)*w/2, y+(hz+.80)*h/2, z+.010)], P[3], 0); [q(a+.12+.22*j, hz+.1, a+.22+.22*j, hz+.3, P[3], .012) for j in range(3)]
        elif k == 1: [q(-.6+.25*j, hz-.2, -.48+.25*j, hz+.28+.06*(j % 2), P[3 if j % 2 else 2], .009) or M.poly3('plain', [(x+(-.54+.25*j+.055*math.cos(t_))*w/2, y+(hz+.36+.06*(j % 2))*h/2+.055*w/2*math.sin(t_), z+.010) for t_ in (0, 1.05, 2.1, 3.14, 4.2, 5.2)], P[3], 0) for j in range(5)]
        elif k == 2: [q(-.8+.34*j, hz, -.76+.34*j, hz+.5, P[3], .009) or M.poly3('plain', [(x+(-.78+.34*j+.15*math.cos(t_))*w/2, y+(hz+.62)*h/2+.13*w/2*math.sin(t_), z+.010) for t_ in np.arange(0, 6.2, 1.05)], P[2], 0) for j in range(5)]
        else: q(-.7, hz-.1, .7, hz+.3, P[2], .009); q(-.2, hz+.3, .15, hz+.75, P[2], .009); [q(-.6+.28*j, hz+.02, -.48+.28*j, hz+.18, P[3], .012) for j in range(5)]
    elif kind == 'art':
        q(-1, -1, 1, 1, lin('#f3efe6'), 0.); [q(max(-.9, a), max(-.9, b), min(.9, a+r.uniform(.4, 1.1)), min(.9, b+r.uniform(.3, .9)), r.choice([lin('#c8694a'), lin('#2f5a6a'), lin('#e0b04a'), lin('#6a7d52'), lin('#d9c9b0')]), .003+.003*j) for j, (a, b) in enumerate([(r.uniform(-.8, .2), r.uniform(-.8, .3)) for _ in range(4)])]
    else:                                                                             # info panel: headline and grey lines
        q(-1, -1, 1, 1, lin('#f4efe2'), 0.); q(-.88, .62, .3, .78, lin('#8a3a2a'), .003); [q(-.88, .42-.11*j, .88-.3*((j*5) % 3)/2, .47-.11*j, lin('#8f887c'), .003) for j in range(5)]; q(-.88, -.86, .88, -.18, P[1], .003); q(-.6, -.75, .2, -.35, P[3], .006)
def rug(M, x0, z0, x1, z1, col, y=.015): M.box('world', x0, 0, z0, x1, y, z1, col, 16, 'xXYzZ'); M.quad('plain', (x0+.12, y+.012, z1-.12), (x1-.12, y+.012, z1-.12), (x1-.12, y+.012, z1-.17), (x0+.12, y+.012, z1-.17), lin('#d9c49a'), 0); M.quad('plain', (x0+.12, y+.012, z0+.17), (x1-.12, y+.012, z0+.17), (x1-.12, y+.012, z0+.12), (x0+.12, y+.012, z0+.12), lin('#d9c49a'), 0)
def bench(M, x, z, yaw=0., w=1.8, y=0., spot=True, back=True):
    """park bench: iron ends, timber slats"""
    with M.push(x, y, z, yaw):
        for s in (-1, 1): X = s*(w/2-.12); M.path('plain', [(X, 0, .22), (X, .42, .24), (X, .42, -.20), (X, .84 if back else .42, -.32)], .022, IRON, 1, 4); M.tube('plain', (X, 0, -.22), (X, .42, -.20), .022, IRON, 1, 4)
        for k in range(4): M.box('world', -w/2, .425, -.20+k*.115, w/2, .455, -.105+k*.115, WOOD, VN, 'xXYZy' if k == 3 else 'xXY')
        if back: [M.quad('world', (-w/2, .55+k*.13, -.225-k*.04), (w/2, .55+k*.13, -.225-k*.04), (w/2, .65+k*.13, -.255-k*.04), (-w/2, .65+k*.13, -.255-k*.04), WOOD, VN) for k in (0, 1)]
        M.solid(-w/2, 0, -.25, w/2, .44, .24)
        if spot: [M.spot('seat', s*w*.25, 0, .02, 0) for s in (-1, 1)]
def string(M, a, b, sag=.5, n=None, bulbs=True):
    """string of bulbs between two points"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); n = n or max(4, round(L/.9)); f = lambda t: tuple(a+(b-a)*t-np.array((0, 4*sag*t*(1-t), 0))); m = max(4, n//2)
    for i in range(m): M.tube('plain', f(i/m), f((i+1)/m), .008, BLACK, 0, 3)
    if bulbs: [M.lathe('glow', *(lambda p: (p[0], p[1]-.10, p[2]))(f((i+.5)/n)), [(0, 0), (.032, .025), (.03, .06), (.012, .09)], 5, lin('#ffd598'), 0) for i in range(n)]
