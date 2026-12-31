"""Dizengoff Center from outside: both houses, the two bridges over Dizengoff Street, the office tower and the zigzag tower, roofs, car ramp, gates, shop recesses. Plan: center_plan.py; what the pictures show: docs/CENTER.md
python center.py [-out=_try]   writes game/assets/landmarks/center.pack.json"""
from center_kit import *
UN, BLANK = C.place(); G = {'1': C.G1, '2': C.G2, '3': C.G3, '4': C.G4, '5': C.G5, '6': C.G6, '7': C.G7}
DECK_A, DECK_B = 12.9, 13.2                                       # heights of the roof decks
ground = lambda x, y: st(x, y)-.25                                # walls start a little under the pavement
m = Model('center', C.OX, C.OY, C.H0, replaces=[31607, 36122, 36119, 30957], seed=50)
sh = m.group('shell', far=560); de = m.group('detail', far=330); lo = m.group('gate', far=230); ro = m.group('roof', far=560); rd = m.group('roofs', far=420); tw = m.group('tower', far=560); td = m.group('towers', far=560); ni = m.group('night', far=560); jo = m.group('joints', far=48, cast=False); fa = m.group('from_far', near=560)
BO = []                                                           # boards for the game: dict(key | he en, p, a, w, h, bg, fg, st)
def board(F, u, z, w, h, out=.06, **k): p = F.at(u, out); BO.append(dict(p=[round(p[0]-m.ox, 2), round(z, 2), round(m.oy-p[1], 2)], a=m.yaw(math.atan2(*F.n(u)[1::-1])), w=w, h=h, **k))
# ------------------------------------------------------------------ recess with shops along the street
REC = C.SET
def recess(F, u0, u1, soff, units, gates=(), piers=(), blind=GRANITE, ends=(True, True)):
    """ground floor standing back under the upper floors: shop openings where the plan has them, plain wall between, soffit with lamps, piers at the edge"""
    X = []
    for k in units: q = next(v for v in UN if v.key == k and v.street); X.append((F.u(q.a), F.u(q.c), 'u', q))
    for k in gates: u = F.u(G[k]); X.append((u-2.6, u+2.6, 'g', k))
    X.sort(key=lambda t: t[0]); f = lambda x, y: st(x, y)+.03; P = lambda u: F.at(u, -REC); at = u0
    def plain_(a, b):
        if b-a < .03: return
        F.quad(lo, blind, a, b, ground, soff, -REC); F.solid(m, a, b, ground, soff) if False else None
        for c, d in zip(F.cut(a, b)[:-1], F.cut(a, b)[1:]): p, q = P(c), P(d); w = hypot(q[0]-p[0], q[1]-p[1]); n = F.n((c+d)/2); m.cwall((p[0]+q[0])/2-n[0]*.15, (p[1]+q[1])/2-n[1]*.15, min(st(*p), st(*q))-.3, w, .3, 5., math.atan2(q[1]-p[1], q[0]-p[0]))
    for a, b, t, q in X:
        plain_(at, a); at = b
        if t == 'g': gate(F, a, b, q, soff); continue
        z0 = q.z-.06; zt = q.z+OPEN; p, r = q.a, q.c; g = lo; ang = math.atan2(q.t[1], q.t[0]); o = lambda s, d: (p[0]+q.t[0]*s+q.n[0]*d, p[1]+q.t[1]*s+q.n[1]*d)
        for c, d in ((P(a), p), (r, P(b))):                       # what is left between the wall line and the straight front
            if hypot(d[0]-c[0], d[1]-c[1]) > .02: g.quad(blind, (*c, z0-.3), (*d, z0-.3), (*d, soff), (*c, soff))
        g.quad(DARK, (*p, zt+.86), (*r, zt+.86), (*r, soff), (*p, soff)) if soff > zt+.88 else None
        s = shopcol(q); fr = plain(1, s); y = min(zt+.86, soff); g.quad(fr, (*o(0, .10), zt), (*o(q.W, .10), zt), (*o(q.W, .10), y), (*o(0, .10), y)); g.quad(fr, (*o(0, 0), zt), (*o(q.W, 0), zt), (*o(q.W, .10), zt), (*o(0, .10), zt)); g.quad(fr, (*o(0, .10), y), (*o(q.W, .10), y), (*o(q.W, 0), y), (*o(0, 0), y))      # sign band
        for e in (0., q.W): g.box(fr, *o(e+(.07 if e == 0 else -.07), .04), z0, .14, .16, zt-z0, ang, 'nsew')
        g.quad(PAVERS, (*o(0, .0), q.z), (*o(q.W, .0), q.z), (*o(q.W, .14), st(*o(q.W, .14))+.0), (*o(0, .14), st(*o(0, .14))+.0)) if False else None
        BO.append(dict(key=q.key, p=[round(o(q.W/2, .11)[0]-m.ox, 2), round(zt+.05, 2), round(m.oy-o(q.W/2, .11)[1], 2)], a=m.yaw(math.atan2(q.n[1], q.n[0])), w=round(q.W-.1, 2), h=round(min(.76, soff-zt-.1), 2)))
    plain_(at, u1); F.ledge(lo, SOFFIT, u0, u1, -REC, 0, soff, False)
    if ends[0]: F.end(lo, blind, u0, -REC, 0, ground, soff, True)
    if ends[1]: F.end(lo, blind, u1, -REC, 0, ground, soff, False)
    n = max(1, round((u1-u0)/2.4)); lo.lamps([F.at(u0+(u1-u0)*(i+.5)/n, -.75) for i in range(n)], soff, .10, mat=LAMP)
    for u in piers:
        p = F.at(u, -.30); lo.box(PIER, p[0], p[1], st(*p)-.3, .62, .56, soff-st(*p)+.3, F.ang(u)+pi/2, 'nsew', True)
OPEN = 3.0
def shopcol(q):
    c = srgb(q.s['bg'][0] if isinstance(q.s['bg'], tuple) else q.s['bg']); return c
def gate(F, a, b, k, soff):
    """gate k: portal in the dark red of the house, four glass leaves standing open, round badge with the number, guard"""
    d = -REC; z = st(*F.at((a+b)/2, d-.3))+.03; p, q = F.at(a, d), F.at(b, d); W = hypot(q[0]-p[0], q[1]-p[1]); t = ((q[0]-p[0])/W, (q[1]-p[1])/W); n = (t[1], -t[0]); ang = math.atan2(t[1], t[0]); o = lambda s, e: (p[0]+t[0]*s+n[0]*e, p[1]+t[1]*s+n[1]*e); h = 2.9; g = lo
    for s in (.2, W-.2): g.box(PURPLE, *o(s, -.1), z-.3, .4, .5, h+.3, ang, 'nsew', True)
    g.box(PURPLE, *o(W/2, -.1), z+h, W, .5, min(1., soff-z-h), ang, 'nstb'); g.quad(DARK, (*o(0, .0), z+h+1.), (*o(W, 0), z+h+1.), (*o(W, 0), soff), (*o(0, 0), soff)) if soff > z+h+1.02 else None
    for s0, s1 in ((.42, 1.45), (W-1.45, W-.42)):                 # fixed panes; the sliding leaves stand open in front of them
        for e in (-.12, -.2): x0, x1 = o(s0, e), o(s1, e); g.quad(SMOKE, (*x0, z+.04), (*x1, z+.04), (*x1, z+h-.12), (*x0, z+h-.12)); g.beam(DARKSTEEL, (*x0, z+.03), (*x1, z+.03), .05, .06); g.beam(DARKSTEEL, (*x0, z+h-.1), (*x1, z+h-.1), .05, .08); [g.box(DARKSTEEL, *o(s, e), z, .05, .05, h-.1, ang, 'nsew') for s in (s0, s1)]
        m.cwall(*o((s0+s1)/2, -.16), z, s1-s0, .16, h, ang)
    g.box(LAMP, *o(W/2, -.1), z+h-.02, W-1.2, .12, .02, ang, 'b'); m.link(m.node(*o(W/2, 1.2), z), m.node(*o(W/2, -1.4), z)); m.spot('gate', *o(W/2, 0), z, math.atan2(n[1], n[0]), n=int(k)); m.spot('guard', *o(1.05, -1.0), z, math.atan2(n[1], n[0]))
    BO.append(dict(gate=int(k), p=[round(o(W/2, .16)[0]-m.ox, 2), round(z+h+.1, 2), round(m.oy-o(W/2, .16)[1], 2)], a=m.yaw(math.atan2(n[1], n[0])), w=round(W-.3, 2), h=round(min(.8, soff-z-h-.16), 2)))
# ------------------------------------------------------------------ outer walls. All heights above floor 1 of the north end of A (street there = 0)
def seams(F, u0, u1, z0, z1, holes, dz=1.2, du=2.4):
    """thin joints of the stone panels"""
    n = int((z1-z0)/dz); Z = [z0+dz*(i+1) for i in range(n) if z0+dz*(i+1) < z1-.3]
    for z in Z:
        x = u0
        for a, b in sorted((h[0], h[1]) for h in holes if not callable(h[2]) and h[2]-.05 < z < h[3]+.05)+[(u1, u1)]:
            if a-x > .05: F.quad(jo, JOINT, x, a, z-.007, z+.007, .008)
            x = max(x, b)
    for i in range(1, int((u1-u0)/du)):
        u = u0+i*du; lo_ = z0
        for a, b in sorted((h[2], h[3]) for h in holes if not callable(h[2]) and h[0]-.05 < u < h[1]+.05)+[(z1, z1)]:
            if a-lo_ > .05: F.quad(jo, JOINT, u-.007, u+.007, lo_, a, .008)
            lo_ = max(lo_, b)
def front(F, z0, top, deck, holes=(), wins=(), u0=0., u1=None, t=.35, joints=True):
    """clad wall with ribbon windows and slits, coping, inner side of the parapet"""
    u1 = F.L if u1 is None else u1; F.wall(sh, CLAD, z0, top, holes, t, u0, u1, solid=False)
    for u, v, a, b, kw in wins: F.ribbon(sh, de, u, v, a, b, t-.03, **kw)
    for h in holes:                                               # panes of the slits
        if h[1]-h[0] < 2.9 and not any(w[0] == h[0] for w in wins): F.quad(sh, Tile(29, (255, 255, 255), 2.*(h[1]-h[0]), h[3]-h[2]+.001), h[0], h[1], h[2], h[3], -t+.05)
    if joints: seams(F, u0, u1, z0(*F.at(u0)) if callable(z0) else z0, top, holes)
    F.ledge(sh, COPE, u0, u1, -.42, .05, top+.10); F.quad(de, COPE, u0, u1, top, top+.10, .05); F.ledge(de, COPE, u0, u1, 0, .05, top, False); F.quad(sh, STONE, u0, u1, deck-.05, top+.10, -.42, True); F.solid(m, u0, u1, (lambda x, y: deck-1.), top)
def slits(u0, u1, z0, z1, w, gap): n = int((u1-u0)/(w+gap)); s = (u1-u0-n*(w+gap)+gap)/2+u0; return [(s+i*(w+gap), s+i*(w+gap)+w, z0, z1) for i in range(n)]
def rib(*q, **k): return (*q, k)
def horizon(F, u0, u1, z, d=.03, h=.05): F.quad(de, JOINT, u0, u1, z, z+h, .012)
A, B = C.A_OUT, C.B_OUT
# A: King George Street, round corner with Castro and the Lev cinema, Dizengoff Street up to the south bridge
F1 = Front([A[11]]+fillet(A[11], (-989.32, 216.78), A[15], 6.5, 9)+[A[15]]); uc0, uc1 = 17.6, 53.5
front(F1, 5.4, 16.4, DECK_A, [(20., 40., 12.9, 13.8)]+slits(41., F1.L-1., 13.2, 13.75, .55, .75)+[(58.5, 69., 6.4, 7.8), (uc0, uc1, 5.0, 9.6)], [rib(20., 40., 12.9, 13.8, bay=1.25), rib(58.5, 69., 6.4, 7.8, bay=1.5)])
recess(F1, 0, uc0, 5.4, ['nursery', 'newdeli'], ['7'], [10.9, 16.9]); recess(F1, uc1, F1.L, 5.4, ['twentyfour'], (), [58.2, F1.L-.6])
def castro():
    """black glass round the corner, slanted glass visor above it, lamps on arms; behind the glass the shop window"""
    g, d = lo, de; F = F1; f = ground; z1, z2 = 6.1, 9.55; T = Tile(29, (255, 255, 255), 3.0, z1-1.); n = round((uc1-uc0)/1.5)
    F.quad(sh, plain(1, srgb('#101113')), uc0, uc1, f, lambda x, y: st(x, y)+.35, -.9); F.quad(sh, Tile(42, (190, 190, 195), 3.6, 4.3), uc0, uc1, lambda x, y: st(x, y)+.35, z1-.55, -.95); F.quad(sh, DARK, uc0, uc1, z1-.55, z1, -.35); F.ledge(sh, DARK, uc0, uc1, -.95, -.35, z1-.55, False); F.solid(m, uc0, uc1, f, z1)
    F.quad(d, SMOKE, uc0, uc1, lambda x, y: st(x, y)+.3, z1-.55, -.42)
    for i in range(n+1): u = min(max(uc0+(uc1-uc0)*i/n, uc0+.05), uc1-.05); p = F.at(u, -.42); d.box(DARKSTEEL, p[0], p[1], st(*p), .07, .12, z1-st(*p)-.5, F.ang(u)+pi/2, 'nsew')
    U = [uc0+(uc1-uc0)*i/n for i in range(n+1)]; o0, o1 = .10, 1.35
    for a, b in zip(U[:-1], U[1:]):
        k = F.i((a+b)/2); V = [(*F.at(a, o0), z1), (*F.at(b, o0), z1), (*F.at(b, o1), z2-.25), (*F.at(a, o1), z2-.25)]; na, nb = F.n(a, k), F.n(b, k); N = [(v[0]*.94, v[1]*.94, -.34) for v in (na, nb, nb, na)]; sh.mesh(plain(4, srgb('#0d0f12')), V, N, ((0, 1, 2), (0, 2, 3)))
    F.ledge(sh, DARK, uc0, uc1, -.35, o1, z2-.05); F.quad(sh, DARK, uc0, uc1, z2-.25, z2-.05, o1); F.ledge(sh, DARK, uc0, uc1, -.36, o0, z1, False); F.quad(sh, CLAD, uc0, uc1, z2-.06, 9.62, -.02)
    for u, s_ in ((uc0, False), (uc1, True)): a, b, c, e = (*F.at(u, 0), z1), (*F.at(u, o0), z1), (*F.at(u, o1), z2-.05), (*F.at(u, 0), z2-.05); d.quad(DARK, *([a, e, c, b] if s_ else [a, b, c, e]))
    for i, u in enumerate(U):
        a, b = (*F.at(u, o0+.03), z1+.02), (*F.at(u, o1+.03), z2-.24); d.beam(DARKSTEEL, a, b, .07, .05)
        if i % 2 == 0: q, r = F.at(u, o1), F.at(u, o1+.85); d.beam(DARKSTEEL, (*q, z2-.1), (*r, z2+.15), .04, .04); ni.ball(LAMP, r[0], r[1], z2+.10, .09, 6)
    mid = F1.S[1]+4.3; board(F1, mid, 7.05, 11.5, 1.75, .92, he='', en='C A S T R O', fg='#ffffff', bg=None, font='assistant', st=4, tilt=.33); board(F1, mid+1.2, 9.95, 15.5, 1.75, .12, lev=1)
castro()
# A: Dizengoff Street between the bridges
F2 = Front(A[16:22]); s2 = 4.25
front(F2, s2, 15.4, DECK_A, [(7., 20., 6.7, 8.2), (24., 54., 6.7, 8.2)]+slits(3., F2.L-3., 13.2, 13.75, .55, 1.2), [rib(7., 20., 6.7, 8.2), rib(24., 54., 6.7, 8.2)])
recess(F2, 0, F2.L, s2, ['goodpharm', 'roladin', 'april', 'golbary', 'dynamica'], ['3'], [.6, 9.2, 18., 27., 36., 45.4, 54., F2.L-.6])
# A: north end, gate 1
F3 = Front(A[22:24]+fillet(A[23], (-1087.0, 347.6), A[28], 4.5, 6)+A[28:31]); s3 = 4.2; g3 = F3.u(C.G1)
front(F3, s3, 14.7, DECK_A, [(3., 18., 6.4, 8.1), (g3-12., g3-3.4, 6.4, 7.9)]+slits(20., F3.L-2., 10.6, 11.4, .8, 1.6), [rib(3., 18., 6.4, 8.1), rib(g3-12., g3-3.4, 6.4, 7.9)])
recess(F3, 0, F3.L, s3, ['photocenter', 'sacara', 'chihuahua'], ['1'], [.6, 9.4, 17.6, 37.5, 49.6, F3.L-.6])
# A: along the ramp, tip in the west, back side
F4 = Front(A[30:34]); front(F4, ground, 14.0, DECK_A)
F5 = Front([A[33], A[0]]); front(F5, ground, 14.0, DECK_A)
F6 = Front(A[0:12]); front(F6, ground, 14.2, DECK_A, slits(88., 146., 9.6, 10.5, 1.4, 2.6)+slits(88., 146., 5.2, 6.1, 1.4, 2.6)+slits(4., 60., 6.4, 7.3, 1.4, 3.4))
for F, a, b in ((F4, 0, F4.L), (F5, 0, F5.L), (F6, 0, F6.L)): F.solid(m, a, b, ground, 12.)
# B: corner of Dizengoff and King George streets (Be), King George Street
F7 = Front([B[4]]+fillet(B[4], (-975.6, 243.9), B[7], 5.2, 9)+[B[7]]); ub = F7.S[-2]; e7 = F7.u((-958.4, 276.3)); s7 = 5.6; k0 = F7.S[-2]+5.
front(F7, 6.8, 17.0, 14.6, [(2., k0-1.4, 6.95, 9.4), (4., k0-3., 12.4, 14.4)]+[(a, b, 9.2, 10.7) for a, b in ((k0+1.6, k0+11.), (k0+12.6, k0+22.), (k0+24., k0+36.))]+slits(k0+2., F7.L-3., 14.1, 14.9, .7, 1.3),
      [rib(2., k0-1.4, 6.95, 9.4, bay=2.1, tile=29, frame=DARKSTEEL), rib(4., k0-3., 12.4, 14.4, bay=1.7)]+[rib(a, b, 9.2, 10.7, bay=1.55, tile=25) for a, b in ((k0+1.6, k0+11.), (k0+12.6, k0+22.), (k0+24., k0+36.))])
F7.quad(sh, plain(4, srgb('#131316')), 0, k0+.2, s7, 6.82, .10); F7.ledge(sh, DARK, 0, k0+.2, -.4, .10, s7, False); F7.ledge(de, DARK, 0, k0+.2, 0, .10, 6.82); recess(F7, 0, k0+.2, s7, ['be'], (), [], blind=GLS)
F7.quad(sh, CLAD, k0+.2, F7.L, 6.1, 6.81); recess(F7, k0+.2, F7.L, 6.1, ['happyhour', 'luzz', 'pingpong', 'tabac', 'triangle', 'aminach'], ['6'], [k0+.9, e7-3.6, e7+3.4, F7.L-.6], blind=BRONZE)
board(F7, F7.S[2]+3.2, 9.75, 7.6, 1.5, .10, be=1)
# B: back side (north-east)
F8 = Front(B[7:11]+fillet(B[10], B[11], B[13], 6., 4)[:1]); front(F8, ground, 14.8, DECK_B, slits(4., F8.L-4., 6.2, 7.1, 1.4, 3.0)+slits(4., F8.L-4., 10.4, 11.3, 1.4, 3.0)); F8.solid(m, 0, F8.L, ground, 12.)
# B: north corner with Kley Zemer, gate 2 under the bridge
F9 = Front(fillet(B[10], B[11], B[13], 6., 4)+B[13:14]+fillet(B[13], (-1061.6, 351.8), B[20], 5.2, 9)+[B[20], B[21], B[0]]); u9 = F9.u(B[20]); s9 = 4.3
front(F9, s9, 18.2, DECK_B, [(16.2, 20.2, 9.6, 13.4)], [rib(16.2, 20.2, 9.6, 13.4, bay=1., tile=29, frame=DARKSTEEL)], 0, u9); front(F9, s9, 14.2, DECK_B, [(u9+3., F9.L-5., 6.6, 8.2)]+slits(u9+1., F9.L-1., 12.3, 13.1, .75, 1.), [rib(u9+3., F9.L-5., 6.6, 8.2)], u9, F9.L)
F9.end(sh, CLAD if False else STONE, u9, -.42, 0, 14.2, 18.3, True)
recess(F9, F9.u((-1057.6, 340.6))-14., F9.L, s9, ['kleyzemer'], (), [u9+.4, F9.L-.6], blind=GLS); F9.quad(sh, STONE, 0, F9.u((-1057.6, 340.6))-14., ground, s9); F9.solid(m, 0, F9.u((-1057.6, 340.6))-14., ground, s9)
board(F9, u9-3.2, 14.6, 7., 2.3, .10, key='kleyzemer', he='כלי זמר', en='', fg='#ff5a1f', bg=None, font='karantina', st=4); board(F9, u9+7.5, 4.5, 4.6, 1.5, .10, key='kleyzemer', he='כלי זמר', en='', fg='#ff5a1f', bg=None, font='karantina', st=4)
# B: Dizengoff Street between the bridges
F10 = Front(B[1:4]); s10 = 4.35
front(F10, s10, 15.4, DECK_B, [(4., 28., 6.7, 8.2), (33., 57., 6.7, 8.2)]+slits(3., F10.L-3., 13.2, 13.75, .55, 1.2), [rib(4., 28., 6.7, 8.2), rib(33., 57., 6.7, 8.2)])
recess(F10, 0, F10.L, s10, ['hapoalim', 'israelbody', 'campy', 'ricochet', 'mesudarot', 'steimatzky', 'leumi'], (), [.6, 11., 20., 29.5, 38.5, 47.5, 56., F10.L-.6])
exec(open(os.path.join(HERE, 'center_top.py'), encoding='utf8').read())
if __name__ == '__main__':
    o = next((a[5:] for a in sys.argv if a.startswith('-out=')), ''); m.extra = {'boards': BO}; m.save(os.path.join(OUT, f'center{o}.pack.json')); print(len(BO), 'boards')
    if not o: register('center')
