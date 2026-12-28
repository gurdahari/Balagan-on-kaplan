"""Contact-sheet renderer for checking the character assets on the CPU (numpy skinning + raster.c)."""
import numpy as np, ctypes, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get('CHARS_WORK', '/tmp/claude-0/s/565722510795/scratchpad/chars')
_so = os.path.join(WORK, 'raster.so')
if not os.path.exists(_so) or os.path.getmtime(_so) < os.path.getmtime(os.path.join(HERE, 'raster.c')):
    subprocess.check_call(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', _so + str(os.getpid()), os.path.join(HERE, 'raster.c'), '-lm']); os.replace(_so + str(os.getpid()), _so)
_L = ctypes.CDLL(_so)
def _p(a, t): return None if a is None else a.ctypes.data_as(ctypes.POINTER(t))
F32, I32, U8 = ctypes.c_float, ctypes.c_int, ctypes.c_ubyte

class Cam:
    def __init__(s, eye, at, fov=28, up=(0, 1, 0)):
        s.eye = np.array(eye, float); s.at = np.array(at, float); f = s.at - s.eye; f /= np.linalg.norm(f)
        r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); s.R = np.stack([r, u, -f]); s.f = 1 / np.tan(np.radians(fov) / 2)
    def project(s, p, W, H):
        c = (p - s.eye) @ s.R.T; w = -c[..., 2]; iw = np.where(w > 0.02, 1 / np.maximum(w, 1e-6), -1)
        return np.stack([W / 2 + c[..., 0] * s.f * iw * H / 2, H / 2 - c[..., 1] * s.f * iw * H / 2, w, iw], -1).astype(np.float32)
class Img:
    def __init__(s, W, H, bg=(0.33, 0.36, 0.40), ss=2):
        s.W, s.H, s.ss = W * ss, H * ss, ss; s.z = np.full((s.H, s.W), 1e9, np.float32); s.c = np.empty((s.H, s.W, 3), np.float32); s.c[:] = bg
    def mesh(s, cam, p, n, ix, uv=None, tex=None, tint=(1, 1, 1), mode=2, cut=0.35, light=(0.45, 0.75, 0.55), nmap=None, tan=None):
        l = np.array(light, float); l = (l / np.linalg.norm(l)).astype(np.float32)
        p = np.ascontiguousarray(p, np.float32); n = np.ascontiguousarray(n, np.float32); ix = np.ascontiguousarray(ix, np.int32)
        sc = np.ascontiguousarray(cam.project(p.astype(float), s.W, s.H)); e = cam.eye.astype(np.float32); ti = np.array(tint, np.float32)
        if uv is not None: uv = np.ascontiguousarray(uv, np.float32)
        else: uv = np.zeros((len(p), 2), np.float32)
        th, tw = (tex.shape[:2] if tex is not None else (0, 0))
        if tex is not None: tex = np.ascontiguousarray(tex, np.uint8)
        if tan is not None: tan = np.ascontiguousarray(tan, np.float32)
        _L.raster(s.W, s.H, len(ix), _p(ix, I32), _p(sc, F32), _p(n, F32), _p(p, F32), _p(uv, F32), tw, th, _p(tex, U8), _p(nmap, U8), _p(tan, F32), _p(ti, F32),
                  mode, ctypes.c_float(cut), _p(l, F32), _p(e, F32), _p(s.z, F32), _p(s.c, F32))
    def ground(s, cam, size=3.0, step=0.5, y=0.0, col=((.30, .30, .30), (.36, .36, .36)), z0=0.0, x0=0.0):
        k = int(size / step)
        for i in range(-k, k):
            for j in range(-k, k):
                a = np.array([[i, y, j], [i + 1, y, j], [i + 1, y, j + 1], [i, y, j + 1]], float) * [step, 1, step] + [x0, 0, z0]
                t = np.full((2, 2, 4), 255, np.uint8); t[..., :3] = int(255 * col[(i + j) & 1][0])
                s.mesh(cam, a, np.tile([0, 1., 0], (4, 1)), np.array([[0, 2, 1], [0, 3, 2]]), np.zeros((4, 2)) + .5, t, mode=0)
    def box(s, cam, lo, hi, rgb=(150, 120, 90)):
        lo = np.array(lo, float); hi = np.array(hi, float); P = []; N = []; I = []
        for ax in range(3):
            for sg in (0, 1):
                u, v = (ax + 1) % 3, (ax + 2) % 3; q = np.zeros((4, 3)); q[:, ax] = hi[ax] if sg else lo[ax]
                q[:, u] = [lo[u], hi[u], hi[u], lo[u]]; q[:, v] = [lo[v], lo[v], hi[v], hi[v]]
                nn = np.zeros(3); nn[ax] = 1 if sg else -1; b = len(P) * 4
                P.append(q); N.append(np.tile(nn, (4, 1))); I += [[b, b+1, b+2], [b, b+2, b+3]] if sg else [[b, b+2, b+1], [b, b+3, b+2]]
        t = np.full((2, 2, 4), 255, np.uint8); t[..., :3] = rgb
        s.mesh(cam, np.concatenate(P), np.concatenate(N), np.array(I), np.zeros((24, 2)) + .5, t, mode=0)
    def rod(s, cam, a, b, r=0.02, rgb=(190, 170, 120), seg=8):
        a = np.array(a, float); b = np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L
        u = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u)
        an = np.linspace(0, 2 * np.pi, seg, endpoint=False); n = np.cos(an)[:, None] * u + np.sin(an)[:, None] * w
        P = np.concatenate([a + n * r, b + n * r]); N = np.concatenate([n, n]); I = []
        for i in range(seg): j = (i + 1) % seg; I += [[i, j, seg + j], [i, seg + j, seg + i]]
        t = np.full((2, 2, 4), 255, np.uint8); t[..., :3] = rgb
        s.mesh(cam, P, N, np.array(I), np.zeros((2 * seg, 2)) + .5, t, mode=0)
    def ring(s, cam, c, nrm, R, r=0.015, rgb=(40, 40, 45), seg=24):
        c = np.array(c, float); n = np.array(nrm, float); n /= np.linalg.norm(n); u = np.cross(n, [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(n, u)
        an = np.linspace(0, 2 * np.pi, seg + 1); q = c + R * (np.cos(an)[:, None] * u + np.sin(an)[:, None] * w)
        for i in range(seg): s.rod(cam, q[i], q[i + 1], r, rgb, 6)
    def pil(s, label=None, gamma=True):
        c = s.c.reshape(s.H // s.ss, s.ss, s.W // s.ss, s.ss, 3).mean((1, 3)); c = np.clip(c, 0, 1)
        c = np.sqrt(c) if gamma else c
        im = Image.fromarray((c * 255).astype(np.uint8))
        if label: ImageDraw.Draw(im).text((4, 3), label, fill=(255, 255, 120))
        return im
def sheet(ims, cols, path, pad=2, title=None):
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols; top = 16 if title else 0
    S = Image.new('RGB', (cols * (w + pad), rows * (h + pad) + top), (20, 20, 20))
    if title: ImageDraw.Draw(S).text((4, 2), title, fill=(255, 255, 255))
    for i, im in enumerate(ims): S.paste(im, ((i % cols) * (w + pad), top + (i // cols) * (h + pad)))
    S.save(path); return path

class Body:
    """skinned mesh for previews"""
    def __init__(s, v, n, uv, ix, wi, wv, rig, tex=None):
        s.v, s.n, s.uv, s.ix, s.wi, s.wv, s.rig, s.tex = v, n, uv, ix, wi, wv, rig, tex; s.nmap = None; s.tan = None
    def posed(s, rot, pos): return K.skin(s.v, s.n, s.wi, s.wv, s.rig, rot, pos)
    def draw(s, im, cam, rot, pos, off=(0, 0, 0), **k):
        p, n = s.posed(rot[None], pos[None]); im.mesh(cam, p[0] + np.array(off), n[0], s.ix, s.uv, s.tex, **k); return p[0]
def body_from_pack(path, webp, lod=0):
    sys.path.insert(0, os.path.join(HERE, '..')); import pack
    m, b = pack.read_pack(path); L = str(lod)
    r = K.Rig(m['restT'], m['restR'], m['sex'])
    uv = b['uv' + L].astype(np.float32) / 65535
    if m.get('uvFlip'): uv = np.stack([uv[:, 0], 1 - uv[:, 1]], 1)
    n = b['n' + L].astype(np.float32); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return Body(b['p' + L] / 1000., n, uv, b['ix' + L].reshape(-1, 3).astype(np.int32), b['ji' + L].astype(int), b['jw' + L] / 255., r, np.array(Image.open(webp).convert('RGBA')))
