"""kit_room.py - what one sees behind the glass of entrances and shop fronts: closed boxes, stairwells, shelves, goods. Everything original and without labels.
Layer ROOM is shaded by g.lamps here and glows at night, so a room is dim by day and lit after dark. The wall in front has an opening (`hole` of the module)."""
from kit import *
from kit_mats import *
from kit_balcony import flat
def R_(c, var=.02, **o): return M(ROOM, c, var=var, **o)
R_WALL = R_('#cfc6b2', 0); R_WHITE = R_('#d8d5cb', 0); R_FLOOR = R_('#a0988a', 0); R_DARK = R_('#3a3734'); R_WOOD = R_('#8a694c', .08); R_WOODD = R_('#5d4735', .06); R_STEEL = R_('#9da09e'); R_BLACK = R_('#1d1d1f', .05); R_BRASS = R_('#a98b52')
def side(g, m, x, y0, y1, z0, z1, s, nz=2, ny=2):
    """upright face from z0 (front) to z1 (back) at x; s = +1: looks to the right"""
    P = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)] if s > 0 else [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)]; g.quad(m, *P, nz, ny)
def shell(g, x0, y0, x1, y1, z0, z1, wall, ceil=None, floor=None, back=None, cell=.6, right=None, lip=False):
    """inner faces of a box from z0 (front) to z1 (back). Rooms (layer ROOM) also get a second skin 0.1 m behind ceiling and walls: nobody sees it, it stops the sun from leaking in along the edges of the shadow map"""
    zf = z0; z0 = .003 if lip else z0      # lip: laps 3 mm over the edge of the wall where no frame hides it
    if wall and wall.l == ROOM:
        K = R_('#101010', 0, occ=1.25); e = .10; g.quad(K, (x0-e, y1+e, z1-e), (x1+e, y1+e, z1-e), (x1+e, y1+e, z0+.02), (x0-e, y1+e, z0+.02), n=(0, -1, 0)); side(g, K, x0-e, y0, y1+e, z0+.02, z1-e, 1, 1, 1); side(g, K, x1+e, y0, y1+e, z0+.02, z1-e, -1, 1, 1)
    nz, ny, nx = max(1, round((z0-z1)/cell)), max(1, round((y1-y0)/cell)), max(1, round((x1-x0)/cell)); wall and side(g, wall, x0, y0, y1, z0, z1, 1, nz, ny); (right or wall) and side(g, right or wall, x1, y0, y1, z0, z1, -1, nz, ny)
    if ceil: g.quad(ceil, (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), nx, nz)
    if floor: g.quad(floor, (x0, y0, zf), (x1, y0, zf), (x1, y0, z1), (x0, y0, z1), nx, nz)
    if back: g.quad(back, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), nx, ny)
def pane(g, m, x0, y0, x1, y1, z): g.quad(m, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
def rbox(g, m, x0, y0, z0, x1, y1, z1, skip='zy', **o): g.box(m, x0, y0, z0, x1, y1, z1, 0, skip, **o)
def lamp_disc(g, x, y, z, r=.11, m=ALU_WD, n=12):
    """round ceiling lamp"""
    if g.hi: g.lathe(m, x, y-.045, z, [(r, .0), (r+.012, .012), (r+.012, .045)], n, crease=30)
    g.poly(LAMP_W, [(x+(r+.001)*cos(a), y-.044, z+(r+.001)*sin(a)) for a in np.arange(n if g.hi else 6)*2*pi/(n if g.hi else 6)], (0, -1, 0))
def spots_(g, xs, y, zs, r=.045):
    for x in xs:
        for z in zs: g.poly(LAMP_W, [(x+r*cos(a), y-.004, z+r*sin(a)) for a in np.arange(8 if g.hi else 4)*2*pi/(8 if g.hi else 4)], (0, -1, 0))
def track(g, x0, x1, y, z, n):
    """rail with little lamps that look at the goods"""
    g.box(R_BLACK, x0, y-.03, z-.015, x1, y, z+.015, 0, 'Yz'); 
    if g.lo: [pane(g, R_BLACK, x0+(x1-x0)*(i+.5)/n-.03, y-.15, x0+(x1-x0)*(i+.5)/n+.03, y-.03, z+.02) for i in range(n)]; return
    for i in range(n): x = x0+(x1-x0)*(i+.5)/n; g.box(R_BLACK, x-.028, y-.15, z-.06, x+.028, y-.04, z+.02, 0, 'Yz'); g.quad(LAMP_W, (x-.022, y-.1515, z-.055), (x+.022, y-.1515, z-.055), (x+.022, y-.1515, z+.015), (x-.022, y-.1515, z+.015), n=(0, -1, 0))
def card(g, m, x, y, z, P, tone=1.):
    """turned body seen from far away: its outline, shaded round"""
    V = [(x+s*r, y+h, z+(r*.6 if s == 0 else 0)) for r, h in P for s in (-1, 0, 1)]; g.mesh(m, V, [unit((-.8, 0, .6)), (0, 0, 1), unit((.8, 0, .6))]*len(P), [t for j in range(len(P)-1) for i in (0, 1) for t in ((3*j+i, 3*j+i+1, 3*j+i+4), (3*j+i, 3*j+i+4, 3*j+i+3))], tone)
def pendant(g, x, y, z, top, r=.10, m=None, cup=None):
    m = m or R_BLACK
    if g.lo: card(g, m, x, y-r*1.05, z, [(r, 0), (r*.85, r*.5), (.004, r*1.05)]); g.quad(R_BLACK, (x-.005, y, z), (x+.005, y, z), (x+.005, top, z), (x-.005, top, z)); g.poly(LAMP_W, [(x+r*.9*cos(a), y-r*1.02, z+r*.9*sin(a)) for a in np.arange(4)*pi/2], (0, -1, 0)); return
    g.hi and g.rod(R_BLACK, (x, y, z), (x, top, z), .003, 3); g.lathe(m, x, y-r*1.05, z, [(r, 0), (r*.92, r*.35), (r*.45, r*.95), (0, r*1.05)], 9 if g.hi else 8, crease=70); g.poly(LAMP_W, [(x+r*.9*cos(a), y-r*1.02, z+r*.9*sin(a)) for a in np.arange(8)*pi/4], (0, -1, 0))
def stairs_x(g, x0, y0, z0, z1, n, dx, dy, m, rail=None, s=1):
    """flight that climbs sideways (s = +1 to the right), seen from its side"""
    for i in range(n):
        a, b = x0+s*i*dx, x0+s*(i+1)*dx; y = y0+(i+1)*dy; l, r = min(a, b), max(a, b); g.quad(m, (l, y0, z0), (r, y0, z0), (r, y, z0), (l, y, z0)); g.quad(m.k(1.15), (l, y, z0+.012), (r, y, z0+.012), (r, y, z1), (l, y, z1)); q = a; g.quad(m.k(.85), *([(q, y-dy, z1), (q, y-dy, z0), (q, y, z0), (q, y, z1)] if s > 0 else [(q, y-dy, z0), (q, y-dy, z1), (q, y, z1), (q, y, z0)]))
        if g.hi: g.box(m.k(1.2), l-.001, y-.028, z0, r+.001, y+.003, z0+.014, 0, 'z')
    if rail and g.lo: f = lambda x: y0+dy*.6+(x-x0)*dy/dx*s; X = sorted((x0+s*.06, x0+s*n*dx)); g.quad(rail, (X[0], f(X[0])+.88, z0+.016), (X[1], f(X[1])+.88, z0+.016), (X[1], f(X[1])+.93, z0+.016), (X[0], f(X[0])+.93, z0+.016)); [pane(g, R_BLACK, x-.008, f(x)-.05, x+.008, f(x)+.89, z0+.0145) for x in np.linspace(X[0]+.05, X[1]-.05, max(3, n//2))]
    if rail and g.hi:
        k = dy/dx*s; f = lambda x: y0+dy*.6+(x-x0)*k; X0, X1 = x0+s*.06, x0+s*n*dx; g.bar(rail, (X0, f(X0)+.90, z0-.04), (X1, f(X1)+.90, z0-.04), .045, .03, caps=False)
        for i in range(2*n): x = x0+s*dx*(i+.5)/2; g.box(R_BLACK, x-.006, f(x)-.05, z0-.046, x+.006, f(x)+.89, z0-.034, 0, 'yYz')
def letterboxes(g, x, y, z, nx, ny, w=.25, h=.125, d=.14, m=None, ry=0., pin=True, mk=None):
    """steel letter boxes: doors with slot, blank name card and lock; one is left ajar, mail sticks out of another"""
    mk = mk or R_; m = m or mk('#a9a89f', .05); black = mk('#1d1d1f', .05)
    with g.at(x, y, z, ry=ry):
        g.box(m.k(.72), -nx*w/2-.010, -.010, 0, nx*w/2+.010, ny*h+.010, d, 0, 'z')
        if g.lo: g.quad(m, (-nx*w/2, 0, d+.004), (nx*w/2, 0, d+.004), (nx*w/2, ny*h, d+.004), (-nx*w/2, ny*h, d+.004)); [g.quad(black, (-nx*w/2+.02, (i+.66)*h, d+.008), (nx*w/2-.02, (i+.66)*h, d+.008), (nx*w/2-.02, (i+.84)*h, d+.008), (-nx*w/2+.02, (i+.84)*h, d+.008)) for i in range(ny)]; return
        op, ma = int(g.r.integers(nx*ny)), int(g.r.integers(nx*ny))
        for i in range(nx*ny):
            a, b = -nx*w/2+(i % nx)*w+.004, (i//nx)*h+.004; W, H = w-.008, h-.008
            if i == op and pin: g.quad(black, (a, b, d+.002), (a+W, b, d+.002), (a+W, b+H, d+.002), (a, b+H, d+.002)); g.quad(m, (a, b, d+.004), (a+W*.88, b, d+.075), (a+W*.88, b+H, d+.075), (a, b+H, d+.004)); continue
            g.box(m, a, b, d, a+W, b+H, d+.008, 0, 'z'); e = d+.0105; g.quad(black, (a+.03, b+H*.66, e), (a+W-.03, b+H*.66, e), (a+W-.03, b+H*.82, e), (a+.03, b+H*.82, e)); g.quad(mk('#c9c5b6', .08), (a+.03, b+H*.22, e), (a+W*.62, b+H*.22, e), (a+W*.62, b+H*.44, e), (a+.03, b+H*.44, e))
            if i == ma: g.quad(mk('#cbc7ba'), (a+.05, b+H*.68, d+.013), (a+W-.07, b+H*.68, d+.013), (a+W-.06, b+H*.58, d+.080), (a+.06, b+H*.60, d+.085), two=True)
def lift(g, x, y, z, w=.90, h=2.08, m=None):
    """lift door: steel frame, two leaves, call button"""
    m = m or R_STEEL; g.ring(m.k(.8), x-w/2-.07, y, x+w/2+.07, y+h+.07, .07, z, z+.03, 0, wb=0); pane(g, m, x-w/2, y, x, y+h, z+.010); pane(g, m.k(.94), x+.006, y, x+w/2, y+h, z+.010); pane(g, R_BLACK, x, y, x+.006, y+h, z+.009)
    g.hi and (g.box(m, x+w/2+.16, y+1.0, z, x+w/2+.24, y+1.2, z+.012, 0, 'z'), g.quad(LAMP_W.see_('#d9b26a'), (x+w/2+.185, y+1.12, z+.0135), (x+w/2+.215, y+1.12, z+.0135), (x+w/2+.215, y+1.15, z+.0135), (x+w/2+.185, y+1.15, z+.0135)))
# ---------------------------------------------------------------- goods
def vase(g, m, x, y, z, h, r, kind=0, n=8):
    P = [[(r*.55, 0), (r, h*.35), (r*.80, h*.70), (r*.38, h*.86), (r*.52, h)], [(r*.7, 0), (r*.95, h*.12), (r, h*.6), (r*.92, h)], [(r*.4, 0), (r*.95, h*.45), (r, h*.62), (r*.55, h*.94), (r*.6, h)], [(r*.35, 0), (r*.45, h*.25), (r, h*.85), (r*1.02, h)]][kind]
    if g.lo: card(g, m, x, y, z, P[:1]+P[1:][::2] if len(P) > 4 else P); return
    g.lathe(m, x, y, z, P, n, crease=70); g.poly(m.k(.35), [(x+P[-1][0]*.94*cos(a), y+h*.985, z-P[-1][0]*.94*sin(a)) for a in np.arange(6)*pi/3], (0, 1, 0))
def stack(g, x, y, z, w, d, n, cols, h=.045):
    """folded things or books lying on each other"""
    for i in range(n if g.hi else 1): e = g.j(.012); hh = h if g.hi else h*n; rbox(g, cols[i % len(cols)], x-w/2+e, y+i*h, z-d/2, x+w/2+e, y+i*h+hh-.003, z+d/2, 'zy' if g.hi else 'zyxX')
def row(g, x0, x1, y, z, h, cols, d=.16, w=(.022, .055), lean=.3):
    """books or records standing in a row"""
    x = x0
    if g.lo: n = max(2, round((x1-x0)/.11)); [pane(g, cols[i % len(cols)].k(.94), x0+(x1-x0)*i/n, y, x0+(x1-x0)*(i+1)/n, y+h*(.92, .80, .88)[i % 3], z) for i in range(n)]; return
    while x < x1-.02:
        q = min(g.r.uniform(*w), x1-x); hh = h*g.r.uniform(.72, 1); rbox(g, cols[int(g.r.integers(len(cols)))], x, y, z-d, x+q-.002, y+hh, z-g.r.uniform(0, .02), 'zyx'); x += q
        if g.r.uniform() < lean*.2: x += g.r.uniform(.03, .12)
def bottles(g, x0, x1, y, z, n, cols, h=.27, r=.034):
    if g.lo: [pane(g, cols[(i*2+1) % len(cols)], x0+(x1-x0)*(i+.5)/n-r*.9, y, x0+(x1-x0)*(i+.5)/n+r*.9, y+h*.72, z) for i in range(n)]; return
    for i in range(n): x = x0+(x1-x0)*(i+.5)/n+g.j(.008); k = g.r.uniform(.8, 1.08); m = cols[int(g.r.integers(len(cols)))]; g.lathe(m, x, y, z+g.j(.02), [(r, 0), (r, h*.58*k), (r*.36, h*.76*k), (r*.36, h*k), (0, h*k)], 6, crease=50)
def shelf(g, x0, x1, ys, z0, z1, m, t=.028, ends=True):
    """open shelf unit with a back, front at z0"""
    for y in ys: rbox(g, m, x0, y-t, z1, x1, y, z0, 'zxX' if g.hi else 'zxXy')
    if ends: [rbox(g, m, x, ys[0]-t, z1, x+t, ys[-1], z0, 'zyY') for x in (x0-t, x1)]
def dressform(g, x, y, z, cloth, skirt=None, yaw=0., s=1., stand=True):
    """tailor's bust on a turned stand, with a dress"""
    with g.at(x, y, z, ry=yaw):
        if g.lo:
            card(g, cloth, 0, 0, 0, [(.235, .50), (.180, .92), (.130, 1.12), (.178, 1.32), (.150, 1.468)] if skirt else [(.172, .92), (.136, 1.12), (.180, 1.32), (.150, 1.47)]); card(g, R_('#c7b699', 0), 0, 0, 0, [(.13, 1.468), (.055, 1.52), (.03, 1.59)]); stand and g.quad(R_BLACK, (-.018, .02, 0), (.018, .02, 0), (.018, .92, 0), (-.018, .92, 0)); stand and rbox(g, R_WOODD, -.14, 0, -.12, .14, .03, .12, 'zy'); return
        if stand: g.cyl(R_WOODD, 0, 0, 0, .15, .025, 10 if g.hi else 5, 0); g.rod(R_BLACK, (0, .02, 0), (0, .95, 0), .013, 5)
        with g.at(0, .0, 0, s_=(1, 1, .66)):
            n = 11 if g.hi else 6; b = R_('#c7b699', 0); g.lathe(b, 0, 1.36, 0, [(.165, 0), (.185, .06), (.150, .115), (.060, .145), (.052, .20), (.060, .205), (0, .235)], n, crease=70)
            g.lathe(cloth, 0, .0, 0, ([(.235, .50), (.215, .72), (.178, .92), (.128, 1.08), (.138, 1.16), (.176, 1.29), (.172, 1.36), (.192, 1.42), (.158, 1.468)] if skirt else [(.170, .92), (.178, .98), (.136, 1.10), (.138, 1.16), (.180, 1.29), (.176, 1.36), (.196, 1.42), (.156, 1.47)]), n, crease=80)
def clothes_rail(g, x0, x1, y, z, n, cols, h=.78, axis='x'):
    """garments on hangers, seen from the side"""
    if g.lo: [rbox(g, cols[i % len(cols)], x0+(x1-x0)*i/4+.01, y-h*(.95, .8, 1., .86)[i], z-.17, x0+(x1-x0)*(i+1)/4-.01, y-.05, z+.18, 'zyY') for i in range(4)]; return
    g.rod(R_STEEL, (x0-.03, y, z), (x1+.03, y, z), .012, 5, True)
    for i in range(n):
        x = x0+(x1-x0)*(i+.5)/n+g.j(.012); w = g.r.uniform(.020, .036); H = h*g.r.uniform(.72, 1.05); m = cols[int(g.r.integers(len(cols)))]; g.ext(m, [(y-.035, -.03+z), (y-.075, .20+z), (y-H, .17+z), (y-H, -.17+z), (y-.075, -.20+z)], x-w/2, x+w/2, 'x', caps=(True, True), skip=(), crease=0)
def table(g, x, y, z, w, d, h, m, legs=None, t=.03):
    rbox(g, m, x-w/2, y+h-t, z-d/2, x+w/2, y+h, z+d/2, 'z'); [rbox(g, legs or m, x+sx*(w/2-.04)-.018, y, z+sz*(d/2-.04)-.018, x+sx*(w/2-.04)+.018, y+h-t, z+sz*(d/2-.04)+.018, 'yYz') for sx in (-1, 1) for sz in ((-1, 1) if g.hi else (1,))]
def indoor_plant(g, x, y, z, h=1.1, s=1., m=None):
    """pot with a tall plant with broad leaves"""
    g.lathe(m or R_('#b9b2a3'), x, y, z, [(.13*s, 0), (.175*s, .30*s), (.16*s, .30*s), (0, .28*s)] if g.hi else [(.13*s, 0), (.175*s, .30*s)], 10 if g.hi else 5, crease=40); L = [R_('#4f6338', .1), R_('#5f7440', .1), R_('#42562f', .1)]; k = 10 if g.hi else 7
    for i in range(k): u = i/k; paddle(g, L[i % 3], x+g.j(.03), y+.26*s, z+g.j(.03), i*GOLD+.4, .10+.42*u, (h-.26*s)*(.74-.36*u)+g.j(.04), .44*s*(1-.15*u), .085*s, R_('#6f7f4c'), 1.)
