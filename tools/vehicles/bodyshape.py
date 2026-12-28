"""Implicit car body: lower body (side/front/rear/top/bottom surfaces blended together) + greenhouse."""
from geom import *

VK = [-.10, 0, .12, .25, .40, .55, .70, .82, .92, 1.0, 1.12, 1.30]      # knots of the side section (0 = sill, 1 = belt)
SEC = {  # inset from the maximum width at those knots
    'door': [.115, .078, .050, .030, .013, .003, .000, .007, .024, .046, .092, .18],
    'arch': [.070, .045, .024, .010, .002, .000, .003, .014, .036, .062, .112, .20],
    'nose': [.100, .062, .034, .013, .001, .002, .014, .040, .075, .112, .17, .27],
    'tail': [.110, .072, .044, .018, .003, .000, .007, .022, .044, .070, .115, .20]}


class Shape:
    def __init__(s, **k):
        s.k = k; g = k.get
        s.zfw, s.zrw = k['wb'] / 2, -k['wb'] / 2
        s.zf, s.zr = Sp(k['zf']), Sp(k['zr'])                            # nose / tail profile: y -> z
        s.bf, s.br = Sp(k['bowf']), Sp(k['bowr'])                        # plan bow: |x| -> setback
        s.hc, s.he = Sp(k['hc']), Sp(k['he'])                            # deck height at the centre / at |x| = xe
        s.xe, s.hp = g('xe', .8), g('hp', 2.2)
        s.wm = Sp(k['wm']); s.belt = Sp(k['belt']); s.sill = Sp(k['sill'])
        st = k['sec']; s.D = Sp2(VK, [a for a, _ in st], np.array([SEC[n] if isinstance(n, str) else n for _, n in st]).T)
        s.rf, s.rr, s.rt, s.rb = Sp(g('rf', [(0, .34)])), Sp(g('rr', [(0, .26)])), Sp(g('rt', [(0, .06)])), g('rb', .05)
        s.pf, s.pr = g('pf', 2.3), g('pr', 2.3)
        s.y0 = Sp(k['floor'])
        s.creases = [dict(c, y=Sp(c['y']), a=Sp(c['a'], kind='pchip', hold=True)) for c in g('creases', [])]
        s.domes = [dict(c, x=Sp(c['x']), a=Sp(c['a'], kind='pchip', hold=True)) for c in g('domes', [])]
        s.archs = g('archs', []); s.bumps = g('bumps', [])
        G = k['gh']; s.G = G
        s.gb = Sp(G.get('base', [(0, .8)])); s.gt = Sp(G['top']); s.t1, s.t2 = G['t1'], G['t2']
        s.gbf, s.gbr, s.gcr = Sp(G['bowf']), Sp(G['bowr']), Sp(G['crown'])
        s.gzm = G.get('zmid', -.4); s.gr = Sp(G['r'], kind='pchip', hold=True); s.gp = G.get('p', 2.2); s.jk = Sp(G['join'], kind='pchip', hold=True)
        s.goff = Sp(G['off'], hold=True) if 'off' in G else None               # greenhouse foot = belt width - off(z)

    # ---- lower body
    def W(s, y, z):
        """half width of the body side"""
        b, a = s.belt(z), s.sill(z)
        v = (y - a) / (b - a)
        w = s.wm(z) - s.D(v, np.clip(z, s.D.v0, s.D.v1))
        for c in s.creases:
            t = y - c['y'](z); A = c['a'](z); e = c.get('e', .006)
            up, dn = c['up'], c['dn']
            # ridge: amplitude A at the line, decaying over 'up' above and 'dn' below
            wd = np.where(t > 0, up, dn)
            w = w + A * np.exp(-sabs(t, e) / wd)
        for q in s.archs:
            d = np.hypot((z - q['z']), (y - q['y']) * q.get('sy', 1))
            w = w + q['a'] * (1 - smooth(d, q['r0'], q['r1'])) * smooth(y, q.get('y0', -1), q.get('y0', -1) + .12)
        return w

    def H(s, x, z):
        x = np.abs(x); hc, he = s.hc(z), s.he(z)
        h = hc + (he - hc) * (x / s.xe) ** s.hp
        for c in s.domes:
            h = h + c['a'](z) * (1 - smooth(x, c['x'](z) - c['w'] / 2, c['x'](z) + c['w'] / 2))
        return h

    def side(s, P): return np.abs(P[:, 0]) - s.W(P[:, 1], P[:, 2])
    def front(s, P):
        r = P[:, 2] - s.zf(P[:, 1]) + s.bf(np.abs(P[:, 0]))
        for q in s.bumps:
            if q['on'] == 'f': r = r - s.bump(q, np.abs(P[:, 0]), P[:, 1])
        return r
    def rear(s, P):
        r = -P[:, 2] + s.zr(P[:, 1]) + s.br(np.abs(P[:, 0]))
        for q in s.bumps:
            if q['on'] == 'r': r = r - s.bump(q, np.abs(P[:, 0]), P[:, 1])
        return r

    @staticmethod
    def bump(q, x, y):
        """smooth rounded-rectangle bump, amplitude a (+ = outward)"""
        ix = 1 - smooth(np.abs(x - q['x']), q['w'], q['w'] + q['sw'])
        iy = 1 - smooth(np.abs(y - q['y'] - q.get('tilt', 0) * x), q['h'], q['h'] + q['sh'])
        return q['a'] * ix * iy

    def lower(s, P):
        P = np.asarray(P, float); x, y, z = P[:, 0], P[:, 1], P[:, 2]
        g = comb(s.side(P), s.front(P), s.rf(y), s.pf)
        g = comb(g, s.rear(P), s.rr(y), s.pr)
        g = comb(g, y - s.H(x, z), s.rt(z), 2.3)
        return comb(g, s.y0(z) - y, s.rb, 2.0)

    # ---- greenhouse
    def GW(s, y, z):
        t = y - s.belt(z); u = np.maximum(t, 0); return s.foot(z) - u * s.t1 - u * u * s.t2 + np.minimum(t, 0) * .3

    def foot(s, z):
        if s.goff is None: return s.gb(z)
        return s.wm(z) - s.D(np.ones_like(z), np.clip(z, s.D.v0, s.D.v1)) - s.goff(z)

    def GT(s, x, z):
        x = np.abs(x); m = smooth(z, s.gzm - .45, s.gzm + .45)
        zz = z + s.gbf(x) * m - s.gbr(x) * (1 - m)
        return s.gt(zz) - s.gcr(z) * x * x, zz

    def gh(s, P):
        P = np.asarray(P, float); x, y, z = P[:, 0], P[:, 1], P[:, 2]
        h, zz = s.GT(x, z)
        e = 1e-3; sl = (s.gt(zz + e) - s.gt(zz - e)) / (2 * e)
        top = (y - h) / np.sqrt(1 + sl * sl)
        g = comb((np.abs(x) - s.GW(y, z)) / sqrt(1 + s.t1 ** 2), top, s.gr(z), s.gp)
        return np.maximum(g, s.belt(z) - .16 - y)

    def f(s, P):
        P = np.asarray(P, float)
        return join(s.lower(P), s.gh(P), s.jk(P[:, 2]))


def dense(f, z0, z1, yc=.6, nu=260, nv=120, cap=60, m=PAINT):
    """fast full-skin sampling for shape review"""
    z = np.concatenate([np.full(cap, z0), np.linspace(z0, z1, nu), np.full(cap, z1)])
    ph = np.concatenate([np.linspace(-pi / 2 + 1e-3, 0, cap, endpoint=False), np.zeros(nu), np.linspace(0, pi / 2 - 1e-3, cap + 1)[1:]])
    th = np.linspace(-pi / 2 + 1e-3, pi / 2 - 1e-3, nv)
    Z, T = np.meshgrid(z, th, indexing='ij'); H = np.broadcast_to(ph[:, None], T.shape)
    O = np.stack([0 * Z, 0 * Z + yc, Z], -1).reshape(-1, 3)
    D = np.stack([np.cos(T) * np.cos(H), np.sin(T), np.cos(T) * np.sin(H)], -1).reshape(-1, 3)
    P = raycast(f, O, D, 0, 4.0, 30); N = normals(f, P)
    me = grid(P.reshape(len(z), nv, 3), m, N, flip=True)
    return me.both()
