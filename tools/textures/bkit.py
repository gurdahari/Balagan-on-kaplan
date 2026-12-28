"""Tiny modelling + baking kit on top of bpy (Cycles, CPU) used for facade tiles, scatter materials and leaf cards.

Space: x right, z up, the viewer looks along +y (so smaller y = closer to the viewer). Units are metres.
Geometry is collected in numpy (class Geo) with per-face attributes, turned into one mesh and rendered once with an
orthographic camera. Passes come out as numpy arrays: albedo, roughness/glass/light, masks, normals, depth and the
sky-lit irradiance of white clay (= soft ambient occlusion with inter-reflection, denoised).
"""
import os, struct, sys, zlib
from collections import namedtuple
import numpy as np

CLASSES = ['plaster', 'concrete', 'stone', 'metal', 'plastic', 'woodv', 'woodh', 'fabric', 'plain']


def _s2l(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(_s2l([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
    return tuple(c) if hasattr(c, '__len__') else (c, c, c)


_Mat = namedtuple('Mat', 'col rough cls glass light paint decal dirt var')


def M(col, rough=0.6, cls='plain', glass=0.0, light=0.0, paint=0.0, decal=0.0, dirt=1.0, var=0.0):
    """surface description. col: '#srgb' or linear. var: random brightness per part"""
    return _Mat(lin(col), rough, cls, glass, light, paint, decal, dirt, var)


class Geo:
    NA = 18

    def __init__(s, seed=0, clip=None):
        """clip=(W, H): keep everything inside the tile; parts that cross a border end there without bevel or cap, so the
        instanced neighbours (and the neighbouring tiles in the game) meet exactly and nothing lies on top of anything"""
        s.V, s.Q, s.A, s.S = [], [], [], []
        s.n = 0
        s.r = np.random.default_rng(seed)
        s.hints = []
        s.clip = clip

    def _in(s, x, z):
        return s.clip is None or (-1e-4 <= x < s.clip[0] - 1e-4 and -1e-4 <= z < s.clip[1] - 1e-4)

    # -- raw
    def emit(s, v, f, m, smooth=False, col=None):
        """v (k,3); f (n,4) quads, a triangle repeats its last index"""
        v = np.asarray(v, np.float32).reshape(-1, 3)
        f = np.asarray(f, np.int64)
        if f.shape[1] == 3:
            f = np.concatenate([f, f[:, 2:3]], 1)
        a = np.zeros((len(f), s.NA), np.float32)
        k = 1 + (s.r.normal(0, m.var) if m.var else 0)
        a[:, :3] = (np.asarray(m.col) * k if col is None else np.asarray(col, np.float32))
        a[:, 3:9] = (m.rough, m.glass, m.light, m.paint, m.decal, m.dirt)
        a[:, 9 + CLASSES.index(m.cls)] = 1
        s.V.append(v)
        s.Q.append(f + s.n)
        s.A.append(a)
        s.S.append(np.full(len(f), bool(smooth)))
        s.n += len(v)

    def hint(s, kind, **k):
        s.hints.append(dict(kind=kind, **k))

    # -- flat things
    def quad(s, x0, x1, z0, z1, y, m, col=None):
        if s.clip:
            x0, x1, z0, z1 = max(x0, 0), min(x1, s.clip[0]), max(z0, 0), min(z1, s.clip[1])
            if x1 <= x0 or z1 <= z0: return
        s.emit([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], m, col=col)

    def box(s, x0, x1, z0, z1, y0, y1, m, bev=0.004):
        """box with chamfered front edges, no back face"""
        if x1 < x0: x0, x1 = x1, x0
        if z1 < z0: z0, z1 = z1, z0
        op = [False] * 4                      # bottom, right, top, left end on the tile border?
        if s.clip:
            CW, CH = s.clip
            if x1 <= 1e-4 or x0 >= CW - 1e-4 or z1 <= 1e-4 or z0 >= CH - 1e-4: return
            op = [z0 <= 1e-4, x1 >= CW - 1e-4, z1 >= CH - 1e-4, x0 <= 1e-4]
            x0, x1, z0, z1 = max(x0, 0), min(x1, CW), max(z0, 0), min(z1, CH)
        y0 -= s.r.uniform(0, 4e-4)            # parts that share a plane must not coincide (black speckles in the AO)
        b = min(bev, (x1 - x0) * 0.45, (z1 - z0) * 0.45, (y1 - y0) * 0.9)
        B, R, T, L = [0.0 if o else 1.0 for o in op]
        v = []
        for (a, y) in ((0, y1), (0, y0 + b), (b, y0)):
            v += [(x0 + a * L, y, z0 + a * B), (x1 - a * R, y, z0 + a * B), (x1 - a * R, y, z1 - a * T), (x0 + a * L, y, z1 - a * T)]
        f = [(8, 9, 10, 11)]
        for r in (0, 4):
            for i in range(4):
                if op[i]: continue
                j = (i + 1) % 4
                f.append((r + i, r + j, r + 4 + j, r + 4 + i))
        s.emit(v, f, m)

    def frame(s, x0, x1, z0, z1, w, y0, y1, m, bev=0.004, bottom=None, top=None):
        """rectangular frame of four bars (w wide, inside the given outer rectangle)"""
        b = w if bottom is None else bottom
        t = w if top is None else top
        s.box(x0, x0 + w, z0, z1, y0, y1, m, bev)
        s.box(x1 - w, x1, z0, z1, y0, y1, m, bev)
        if b: s.box(x0 + w, x1 - w, z0, z0 + b, y0, y1, m, bev)
        if t: s.box(x0 + w, x1 - w, z1 - t, z1, y0, y1, m, bev)

    def wall(s, x0, x1, z0, z1, m, holes=(), y=0.0, depth=0.2, bev=0.008, reveal=None, back=None):
        """wall plane with rectangular openings (x0,x1,z0,z1[,depth]) incl. chamfer and reveals"""
        hs = [tuple(h) + ((depth,) if len(h) == 4 else ()) for h in holes]
        xs = sorted({x0, x1, *[q for h in hs for q in (h[0] - bev, h[1] + bev)]})
        zs = sorted({z0, z1, *[q for h in hs for q in (h[2] - bev, h[3] + bev)]})
        xs = [q for q in xs if x0 <= q <= x1]
        zs = [q for q in zs if z0 <= q <= z1]
        for i in range(len(xs) - 1):
            for j in range(len(zs) - 1):
                cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
                if any(h[0] - bev < cx < h[1] + bev and h[2] - bev < cz < h[3] + bev for h in hs):
                    continue
                s.quad(xs[i], xs[i + 1], zs[j], zs[j + 1], y, m)
        for h in hs:
            v = []
            for a, yy in ((bev, y), (0, y + bev), (0, y + h[4])):
                v += [(max(h[0] - a, x0), yy, max(h[2] - a, z0)), (min(h[1] + a, x1), yy, max(h[2] - a, z0)),
                      (min(h[1] + a, x1), yy, min(h[3] + a, z1)), (max(h[0] - a, x0), yy, min(h[3] + a, z1))]
            f = []
            for r in (0, 4):
                for i in range(4):
                    j = (i + 1) % 4
                    f.append((r + i, r + 4 + i, r + 4 + j, r + j))
            s.emit(v, f, reveal or m)
            if back is not None:
                s.quad(h[0], h[1], h[2], h[3], y + h[4], back)

    # -- extrusions
    def exx(s, prof, x0, x1, m, smooth=False, closed=False, caps=True, col=None):
        """extrude a (y, z) profile along x"""
        if s.clip:
            caps = caps and x0 > 1e-4 and x1 < s.clip[0] - 1e-4
            x0, x1 = max(x0, 0), min(x1, s.clip[0])
        p = np.asarray(prof, np.float32)
        k = len(p)
        v = np.zeros((2 * k, 3), np.float32)
        v[:k, 0], v[k:, 0] = x0, x1
        v[:k, 1:] = v[k:, 1:] = p
        i = np.arange(k if closed else k - 1)
        j = (i + 1) % k
        f = np.stack([i, i + k, j + k, j], 1)
        s.emit(v, f, m, smooth, col)
        if caps and closed and k <= 24:
            c = [(0, a, a + 1) for a in range(1, k - 1)]
            s.emit(v[:k], c, m)
            s.emit(v[k:], c, m)

    def exz(s, prof, z0, z1, m, smooth=False, closed=False, col=None):
        """extrude an (x, y) profile along z"""
        cap = True
        if s.clip:
            cap = z0 > 1e-4 and z1 < s.clip[1] - 1e-4
            z0, z1 = max(z0, 0), min(z1, s.clip[1])
        p = np.asarray(prof, np.float32)
        k = len(p)
        v = np.zeros((2 * k, 3), np.float32)
        v[:k, 2], v[k:, 2] = z0, z1
        v[:k, :2] = v[k:, :2] = p
        i = np.arange(k if closed else k - 1)
        j = (i + 1) % k
        s.emit(v, np.stack([i, j, j + k, i + k], 1), m, smooth, col)
        if closed and cap and k <= 24:
            c = [(0, a, a + 1) for a in range(1, k - 1)]
            s.emit(v[:k], c, m)
            s.emit(v[k:], c, m)

    def sheet(s, x0, x1, z0, z1, nx, nz, fy, m, smooth=True, fx=None, fz=None, col=None):
        """displaced grid: y = fy(X, Z)"""
        X, Z = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1))
        Y = np.broadcast_to(fy(X, Z), X.shape)
        X2 = X + (fx(X, Z) if fx else 0)
        Z2 = Z + (fz(X, Z) if fz else 0)
        v = np.stack([X2, Y, Z2], -1).reshape(-1, 3)
        i = (np.arange(nz)[:, None] * (nx + 1) + np.arange(nx)[None]).reshape(-1)
        f = np.stack([i, i + 1, i + nx + 2, i + nx + 1], 1)
        c = None
        if col is not None:
            Xc, Zc = (X[:-1, :-1] + X[1:, 1:]) / 2, (Z[:-1, :-1] + Z[1:, 1:]) / 2
            c = np.broadcast_to(col(Xc, Zc), Xc.shape + (3,)).reshape(-1, 3)
        s.emit(v, f, m, smooth, c)

    # -- round things
    def tube(s, pts, r, m, n=10, smooth=True, caps=True):
        p = np.array(pts, float)
        if s.clip:                            # runs that leave the tile stop on its border
            p[:, 2] = np.clip(p[:, 2], 0, s.clip[1])
            p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]
            if len(p) < 2: return
            if np.ndim(r) and len(r) != len(p): r = float(np.mean(r))
        r = np.broadcast_to(np.asarray(r, float), (len(p),))
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        up = np.where(np.abs(t @ np.array([0, 1., 0]))[:, None] > 0.95, np.array([[1., 0, 0]]), np.array([[0, 1., 0]]))
        a = np.cross(t, up)
        a /= np.linalg.norm(a, axis=1, keepdims=True)
        b = np.cross(t, a)
        th = np.linspace(0, 2 * np.pi, n, endpoint=False)
        v = p[:, None] + r[:, None, None] * (a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None])
        k = len(p)
        i = np.arange(k - 1)[:, None] * n
        j = np.arange(n)[None]
        j2 = (j + 1) % n
        f = np.stack([i + j, i + j2, i + n + j2, i + n + j], -1).reshape(-1, 4)
        s.emit(v.reshape(-1, 3), f, m, smooth)
        if caps:
            for q in (0, k - 1):
                s.emit(v[q], [(0, c, c + 1) for c in range(1, n - 1)], m)

    def disc(s, cx, cz, y, r, m, n=24, rz=None):
        if not s._in(cx, cz): return
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        v = np.stack([cx + r * np.cos(t), np.full(n, y), cz + (rz or r) * np.sin(t)], 1)
        s.emit(v, [(0, a, a + 1) for a in range(1, n - 1)], m)

    def ring(s, cx, cz, y, R, r, m, n=40, k=6):
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        q = np.linspace(0, 2 * np.pi, k, endpoint=False)
        T, Q = np.meshgrid(t, q, indexing='ij')
        rr = R + r * np.cos(Q)
        v = np.stack([cx + rr * np.cos(T), y + r * np.sin(Q), cz + rr * np.sin(T)], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(n), np.arange(k), indexing='ij')
        f = np.stack([i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k], -1).reshape(-1, 4)
        s.emit(v, f, m, True)

    def dome(s, cx, cz, y, r, h, m, n=20, k=6, rz=None):
        """ellipsoid cap bulging towards the viewer"""
        if not s._in(cx, cz): return
        rz = rz or r
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        a = np.linspace(0, np.pi / 2, k)
        v = [(cx + r * np.cos(q) * np.cos(p), y - h * np.sin(q), cz + rz * np.cos(q) * np.sin(p)) for q in a for p in t]
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
        s.emit(v, f, m, True)

    def prism(s, poly, y0, y1, m, bev=0.0):
        """extruded convex polygon in the x-z plane (counter-clockwise), front at y0"""
        p = np.asarray(poly, float)
        k = len(p)
        c = p.mean(0)
        front = p + (c - p) * (bev / np.maximum(np.linalg.norm(c - p, axis=1, keepdims=True), 1e-6)) if bev else p
        rows = [(front, y0), (p, y0 + bev), (p, y1)] if bev else [(p, y0), (p, y1)]
        v = np.concatenate([np.stack([q[:, 0], np.full(k, y), q[:, 1]], 1) for q, y in rows])
        f = [(0, a, a + 1, a + 1) for a in range(1, k - 1)]
        for r in range(len(rows) - 1):
            for i in range(k):
                j = (i + 1) % k
                f.append((r * k + i, r * k + j, (r + 1) * k + j, (r + 1) * k + i))
        s.emit(v, f, m)

    def leaves(s, P, D, N, L, W, m, cols, fold=0.25, curl=0.25, seg=4, shape=None, sweep=0.0, cols2=None, tp=2.0, twist=0.0):
        """leaf blades: base points P, directions D, normals N (k,3), lengths L, widths W, colours cols (k,3).
        shape: function t(0..1) -> half width factor. sweep: sideways bend (sickle leaves). cols2: colour at the tip (power tp).
        twist: rotation of the blade about its axis from base to tip (radians)"""
        P, D, N = [np.asarray(q, float) for q in (P, D, N)]
        k = len(P)
        D = D / np.linalg.norm(D, axis=1, keepdims=True)
        N = N - (N * D).sum(1, keepdims=True) * D
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        S = np.cross(D, N)
        L, W = np.broadcast_to(L, (k,)), np.broadcast_to(W, (k,))
        t = np.linspace(0, 1, seg + 1)
        w = shape(t) if shape else np.sin(np.pi * t ** 0.8) ** 0.75
        w = np.maximum(w, 0.02)
        fold = np.broadcast_to(fold, (k,))
        curl = np.broadcast_to(curl, (k,))
        sweep = np.broadcast_to(sweep, (k,))
        c = P[:, None] + D[:, None] * (t[None, :, None] * L[:, None, None]) - N[:, None] * ((curl[:, None] * t[None] ** 2 * L[:, None])[..., None])
        c = c + S[:, None] * ((sweep[:, None] * t[None] ** 2 * L[:, None])[..., None])
        tw = np.broadcast_to(twist, (k,))[:, None] * t[None]
        Sa = S[:, None] * np.cos(tw)[..., None] + N[:, None] * np.sin(tw)[..., None]
        Na = N[:, None] * np.cos(tw)[..., None] - S[:, None] * np.sin(tw)[..., None]
        off = Sa * (w[None, :, None] * W[:, None, None] * 0.5)
        up = Na * ((fold[:, None] * w[None] * W[:, None] * 0.5)[..., None])
        v = np.stack([c - off + up, c, c + off + up], 2)  # k, seg+1, 3, 3
        base = np.arange(k)[:, None, None] * (seg + 1) * 3
        i = np.arange(seg)[None, :, None] * 3
        j = np.array([0, 1])[None, None]
        q = base + i + j
        f = np.stack([q, q + 1, q + 4, q + 3], -1).reshape(-1, 4)
        col = np.repeat(np.asarray(cols, float), seg * 2, 0)
        if cols2 is not None:
            q = np.tile(np.repeat(((np.arange(seg) + 0.5) / seg) ** tp, 2), k)[:, None]
            col = col * (1 - q) + np.repeat(np.asarray(cols2, float), seg * 2, 0) * q
        s.emit(v.reshape(-1, 3), f, m, True, col)

    def data(s):
        return np.concatenate(s.V), np.concatenate(s.Q), np.concatenate(s.A), np.concatenate(s.S)


# ------------------------------------------------------------------ EXR reader (scanline, zip / zips / none, half + float)
def read_exr(path):
    b = open(path, 'rb').read()
    assert struct.unpack('<I', b[:4])[0] == 20000630
    ver = struct.unpack('<I', b[4:8])[0]
    assert not ver & 0x1000, 'multipart exr not supported'
    o = 8
    hdr = {}
    while b[o]:
        e = b.index(b'\0', o)
        name = b[o:e].decode()
        o = e + 1
        e = b.index(b'\0', o)
        typ = b[o:e].decode()
        o = e + 1
        n = struct.unpack('<I', b[o:o + 4])[0]
        o += 4
        hdr[name] = (typ, b[o:o + n])
        o += n
    o += 1
    ch = []
    c = hdr['channels'][1]
    q = 0
    while c[q]:
        e = c.index(b'\0', q)
        ch.append((c[q:e].decode(), struct.unpack('<I', c[e + 1:e + 5])[0]))
        q = e + 17
    x0, y0, x1, y1 = struct.unpack('<4i', hdr['dataWindow'][1])
    w, h = x1 - x0 + 1, y1 - y0 + 1
    comp = hdr['compression'][1][0]
    lines = {0: 1, 2: 1, 3: 16}[comp]
    size = {1: 2, 2: 4, 0: 4}
    dt = {1: '<f2', 2: '<f4', 0: '<u4'}
    row = sum(size[t] for _, t in ch) * w
    out = {n: np.zeros((h, w), np.float32) for n, _ in ch}
    cnt = (h + lines - 1) // lines
    offs = struct.unpack(f'<{cnt}Q', b[o:o + 8 * cnt])
    for of in offs:
        y, n = struct.unpack('<2i', b[of:of + 8])
        d = b[of + 8:of + 8 + n]
        k = min(lines, h - (y - y0))
        if comp and n < row * k:
            a = np.frombuffer(zlib.decompress(d), np.uint8).astype(np.int64)
            a = ((np.cumsum(a) - 128 * np.arange(len(a))) & 255).astype(np.uint8)
            half = (len(a) + 1) // 2
            r = np.empty(len(a), np.uint8)
            r[0::2] = a[:half]
            r[1::2] = a[half:]
            d = r.tobytes()
        p = 0
        for j in range(k):
            for nme, t in ch:
                m = size[t] * w
                out[nme][y - y0 + j] = np.frombuffer(d, dt[t], w, p)
                p += m
    return out


# ------------------------------------------------------------------ render
_AOV = ['alb', 'prm', 'msk', 'ka', 'kb', 'kc']


def _material(bpy, clay):
    mt = bpy.data.materials.new('bk')
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    d = nt.nodes.new('ShaderNodeBsdfDiffuse')
    d.inputs['Color'].default_value = (clay, clay, clay, 1)
    nt.links.new(d.outputs[0], out.inputs['Surface'])
    for a in _AOV:
        at = nt.nodes.new('ShaderNodeAttribute')
        at.attribute_name = a
        ao = nt.nodes.new('ShaderNodeOutputAOV')
        ao.aov_name = a
        nt.links.new(at.outputs['Vector'], ao.inputs['Color'])
    return mt


def render(geo, size=3.2, res=1024, spp=24, repeat=(1, 1), clay=0.62, up=0.16, threads=2, transparent=False, height=None, bounces=3, tmp=None, sx=None, origin=(0, 0)):
    """-> dict of arrays (row 0 = top). size: tile height in metres, sx: width (default square).
    up: extra sky brightness from above (soft, keeps sill undersides darker). repeat: wrap-around copies in x / z."""
    import bpy
    sx = sx or size
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    V, Q, A, S = geo.data()
    me = bpy.data.meshes.new('m')
    tri = Q[:, 2] == Q[:, 3]
    tot = np.where(tri, 3, 4).astype(np.int32)
    keep = np.ones(Q.shape, bool)
    keep[tri, 3] = False
    loops = Q[keep].astype(np.int32)
    start = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.reshape(-1))
    me.loops.add(len(loops))
    me.loops.foreach_set('vertex_index', loops)
    me.polygons.add(len(Q))
    me.polygons.foreach_set('loop_start', start)
    me.polygons.foreach_set('use_smooth', S)
    for i, a in enumerate(_AOV):
        at = me.attributes.new(a, 'FLOAT_VECTOR', 'FACE')
        at.data.foreach_set('vector', A[:, i * 3:i * 3 + 3].astype(np.float32).reshape(-1))
    me.update(calc_edges=True)
    me.validate(clean_customdata=False)
    me.materials.append(_material(bpy, clay))
    for ix in range(-repeat[0], repeat[0] + 1):
        for iz in range(-repeat[1], repeat[1] + 1):
            ob = bpy.data.objects.new(f'o{ix}{iz}', me)
            ob.location = (ix * sx, 0, iz * size)
            sc.collection.objects.link(ob)
    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    cam.ortho_scale = max(size, sx)
    cam.clip_start, cam.clip_end = 0.01, 100
    co = bpy.data.objects.new('c', cam)
    co.location = (origin[0] + sx / 2, -30, origin[1] + size / 2)
    co.rotation_euler = (np.pi / 2, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    nt.links.new(bg.outputs[0], o.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    ma = nt.nodes.new('ShaderNodeMath')
    ma.operation = 'MULTIPLY_ADD'
    nt.links.new(sp.outputs['Z'], ma.inputs[0])
    ma.inputs[1].default_value = up * 2
    ma.inputs[2].default_value = 1.0
    nt.links.new(ma.outputs[0], bg.inputs['Strength'])
    bg.inputs['Color'].default_value = (1, 1, 1, 1)
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    cy.device = 'CPU'
    cy.samples = spp
    cy.use_adaptive_sampling = False
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.max_bounces = bounces
    cy.diffuse_bounces = bounces
    cy.pixel_filter_type = 'BOX'
    cy.filter_width = 1.0
    cy.sampling_pattern = 'BLUE_NOISE' if 'BLUE_NOISE' in [e.identifier for e in cy.bl_rna.properties['sampling_pattern'].enum_items] else cy.sampling_pattern
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = threads
    sc.render.resolution_x = int(round(res * sx / size)) if sx < size else res
    sc.render.resolution_y = res if sx <= size else int(round(res * size / sx))
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Raw' if 'Raw' in [e.identifier for e in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else sc.view_settings.view_transform
    vl = sc.view_layers[0]
    vl.use_pass_normal = True
    vl.use_pass_position = True
    for a in _AOV:
        q = vl.aovs.add()
        q.name = a
        q.type = 'COLOR'
    im = sc.render.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format = 'OPEN_EXR_MULTILAYER'
    im.color_depth = '32'
    im.exr_codec = 'ZIP'
    if hasattr(im, 'use_exr_interleave'):
        im.use_exr_interleave = True
    path = (tmp or '/tmp') + f'/bk_{os.getpid()}.exr'
    sc.render.filepath = path
    sc.render.use_file_extension = False
    old = os.dup(1)
    dn = os.open(os.devnull, os.O_WRONLY)
    os.dup2(dn, 1)
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        os.dup2(old, 1)
        os.close(dn)
        os.close(old)
    e = read_exr(path)
    os.remove(path)
    pre = sorted({k.rsplit('.', 2)[0] for k in e if k.endswith('.X')})[0]

    def g(name, comps):
        return np.stack([e[f'{pre}.{name}.{c}'] for c in comps], -1)
    keys = {k.rsplit('.', 1)[0].split('.', 1)[-1] for k in e}
    comb = g('Combined', 'RGBA')
    out = dict(alpha=comb[..., 3], irr=comb[..., 0] / clay)
    n = g('Normal', 'XYZ')
    out['nrm'] = np.stack([n[..., 0], n[..., 2], -n[..., 1]], -1)
    out['pos'] = g('Position', 'XYZ')
    for a in _AOV:
        comps = 'RGB' if f'{pre}.{a}.R' in e else 'XYZ'
        out[a] = g(a, comps)
    return out
