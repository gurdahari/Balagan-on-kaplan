"""Fast contact sheets of the built items: a small software renderer with the usual game shading (sun, sky light, blurred reflections).
python view.py out.png [--size 600] [--cols 4] [--views 35,20/215,15] [--lod 0] [--back] [--hands 1] [--zoom 2 --at x,y,z] name ...
--back paints back faces red, --hands 1/2 adds the hero's right / both hands, --wear hero,male_adult_03 [--joint back] puts the thing on people. Items come from the build cache: this is what the game gets."""
import os, sys, pickle, argparse
os.environ.setdefault('NUMBA_NUM_THREADS', '2')
import numpy as np, numba as nb
from kit import Rx
from math import radians, sin, cos, pi, sqrt
from PIL import Image, ImageDraw, ImageFont
WORK = os.environ.get('BALAGAN_THINGS_WORK', '/tmp/claude-0/s/565722510795/scratchpad/things'); UNIT = 1e-4; HERE = os.path.dirname(os.path.abspath(__file__))
#             metal, rough
LOOK = np.array([(0, .85), (0, .8), (0, .75), (1, .2), (.7, .42), (0, .45), (0, .95), (0, .7), (0, .06), (0, .5), (0, .3), (0, .55), (0, .2), (0, .5), (0, .2)], np.float32)
TINT = np.array([.045, .22, .36], np.float32); SUN = np.array([.45, .72, .53]); SUN /= np.linalg.norm(SUN); SUNC = np.array([2.9, 2.75, 2.45], np.float32)


def lin(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def environment():
    """sky, a street of blocks and ground; blurred versions for rough reflections, last one = diffuse light"""
    fn = WORK + '/env2.npy'
    if os.path.exists(fn): return np.load(fn)
    H, W = 64, 128; el = (.5 - (np.arange(H) + .5) / H) * pi; az = (np.arange(W) + .5) / W * 2 * pi; e = el[:, None]; t = np.clip(e / (pi / 2), 0, 1) ** .55; im = (np.array([.95, .97, 1.]) * (1 - t[..., None]) + np.array([.25, .40, .70]) * t[..., None]) * np.ones((1, W, 1)); r = np.random.default_rng(3); x = 0
    while x < W:
        w = int(r.integers(3, 9)); h = radians(r.uniform(3, 24)); g = r.uniform(.18, .75); m = (el > 0) & (el < h); im[np.ix_(m, np.arange(x, min(W, x + w)))] = np.array([g, g * .96, g * .88]); x += w
    im = np.where((e > 0)[..., None], im, np.array([.20, .19, .18]) * (1 - .35 * np.clip(-e / 1.5, 0, 1))[..., None]); D = np.stack([np.cos(e) * np.sin(az), np.sin(e) * np.ones(W), np.cos(e) * np.cos(az)], -1).reshape(-1, 3); w = (np.cos(e) * np.ones(W)).ravel(); F = im.reshape(-1, 3); out = [im]
    for ro in (.15, .3, .5, .75, 1., None):
        c = np.clip(D @ D.T, 0, 1); K = (c if ro is None else c ** (2 / max(ro, .05) ** 4 * .25 + 1)) * w; out.append((K @ F / K.sum(1, keepdims=True)).reshape(H, W, 3))
    out = np.array(out, np.float32); np.save(fn, out); return out


@nb.njit(cache=True, fastmath=True)
def raster(S, T, W, H, Z, I, B, cull):
    """S: x, y, 1/w per vertex. writes nearest triangle and barycentrics"""
    for t in range(len(T)):
        a, b, c = S[T[t, 0]], S[T[t, 1]], S[T[t, 2]]
        if a[2] <= 0 or b[2] <= 0 or c[2] <= 0: continue
        ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if ar == 0 or (cull and ar > 0): continue
        x0 = max(0, int(np.floor(min(a[0], b[0], c[0]) - .5))); x1 = min(W - 1, int(np.ceil(max(a[0], b[0], c[0])))); y0 = max(0, int(np.floor(min(a[1], b[1], c[1]) - .5))); y1 = min(H - 1, int(np.ceil(max(a[1], b[1], c[1])))); ia = 1 / ar
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; u = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) * ia; v = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) * ia; w = 1 - u - v
                if u < 0 or v < 0 or w < 0: continue
                iw = u * a[2] + v * b[2] + w * c[2]
                if iw > Z[y, x]: Z[y, x] = iw; I[y, x] = t if ar < 0 else -2 - t; B[y, x, 0] = u * a[2] / iw; B[y, x, 1] = v * b[2] / iw


@nb.njit(cache=True, fastmath=True)
def look(E, l, d):
    H, W = E.shape[1], E.shape[2]; n = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) + 1e-9; v = (.5 - np.arcsin(max(-1., min(1., d[1] / n))) / pi) * H - .5; u = (np.arctan2(d[0], d[2]) / (2 * pi)) % 1. * W - .5; iu, iv = int(np.floor(u)), int(np.floor(v)); fu, fv = u - iu, v - iv; r0 = r1 = r2 = 0.
    for j in (0, 1):
        for i in (0, 1):
            w = (fu if i else 1 - fu) * (fv if j else 1 - fv); q = E[l, min(H - 1, max(0, iv + j)), (iu + i) % W]; r0 += w * q[0]; r1 += w * q[1]; r2 += w * q[2]
    return np.array([r0, r1, r2])


@nb.njit(cache=True, fastmath=True)
def lit(alb, N, V, me, ro, E, L, Lc, sh):
    n = N; nv = max(1e-3, n[0] * V[0] + n[1] * V[1] + n[2] * V[2]); nl = max(0., n[0] * L[0] + n[1] * L[1] + n[2] * L[2]) * sh; h = V + L; h = h / (sqrt((h * h).sum()) + 1e-9); nh = max(0., (n * h).sum()); vh = max(0., (V * h).sum()); a = ro * ro; a2 = a * a; dd = nh * nh * (a2 - 1) + 1; D = a2 / (pi * dd * dd); k = a / 2 + 1e-4; G = .25 / ((nl * (1 - k) + k) * (nv * (1 - k) + k)); R = 2 * nv * n - V
    f = (0., .15, .3, .5, .75, 1.); i = 0
    while i < 4 and f[i + 1] < ro: i += 1
    t = (ro - f[i]) / (f[i + 1] - f[i]); sp = look(E, i, R) * (1 - t) + look(E, i + 1, R) * t; ir = look(E, 6, n); c0, c1, c2, c3 = ro * -1. + 1., ro * -.0275 + .0425, ro * -.572 + 1.04, ro * .022 - .04; a004 = min(c0 * c0, 2 ** (-9.28 * nv)) * c0 + c1; A, Bb = -1.04 * a004 + c2, 1.04 * a004 + c3; o = np.empty(3)
    for q in range(3): f0 = .04 * (1 - me) + alb[q] * me; F = f0 + (1 - f0) * (1 - vh) ** 5; o[q] = alb[q] * (1 - me) * (ir[q] * .95 + Lc[q] * nl / pi) + sp[q] * (f0 * A + Bb) + Lc[q] * nl * min(D * G, 60.) * F
    return o


@nb.njit(cache=True, fastmath=True, parallel=True)
def shade(I, Bc, T, P, N, C, U, M, eye, E, L, Lc, tex, sheet, TL, look_, SM, SR, sm, out, red):
    H, W = I.shape
    for y in nb.prange(H):
        for x in range(W):
            t = I[y, x]
            if t == -1: continue
            back = t < 0; t = -2 - t if back else t; u, v = Bc[y, x, 0], Bc[y, x, 1]; w = 1 - u - v; a, b, c = T[t, 0], T[t, 1], T[t, 2]; p = P[a] * u + P[b] * v + P[c] * w; n = N[a] * u + N[b] * v + N[c] * w; n = n / (sqrt((n * n).sum()) + 1e-9); V = eye - p; V = V / sqrt((V * V).sum())
            if red and back: out[y, x, 0] = 1; out[y, x, 1] = 0; out[y, x, 2] = 0; continue
            if back: n = -n
            al = C[a] * u + C[b] * v + C[c] * w; m = M[a]
            if m == 1: al = al * TL
            elif m == 5 or m == 2 or m == 14:
                q = U[a] * u + U[b] * v + U[c] * w; X = sheet if m == 2 else tex; h_, w_ = X.shape[0], X.shape[1]; fx, fy = q[0] * w_ - .5, (1 - q[1]) * h_ - .5; ix, iy = int(np.floor(fx)), int(np.floor(fy)); s0 = s1 = s2 = 0.
                for j in (0, 1):
                    for i in (0, 1): g = X[min(h_ - 1, max(0, iy + j)), min(w_ - 1, max(0, ix + i))]; k = (fx - ix if i else 1 - fx + ix) * (fy - iy if j else 1 - fy + iy); s0 += g[0] * k; s1 += g[1] * k; s2 += g[2] * k
                al = al * np.array([s0, s1, s2])
            if m == 9 or m == 14: out[y, x] = al * 1.3; continue
            q = SR @ p; sx, sy, sz = q[0], q[1], q[2]; sh = 0.; ks = SM.shape[0]; e = .012 * sm + .0004
            for j in range(-1, 2):
                for i in range(-1, 2):
                    ii, jj = int((sx / sm * .5 + .5) * ks) + i * 2, int((sy / sm * .5 + .5) * ks) + j * 2; sh += 1. if ii < 0 or jj < 0 or ii >= ks or jj >= ks or sz + e > SM[jj, ii] else 0.
            out[y, x] = lit(al, n, V, look_[m, 0], look_[m, 1], E, L, Lc, .15 + .85 * sh / 9)


@nb.njit(cache=True, fastmath=True)
def glass(S, T, order, P, N, C, eye, E, L, Lc, Z, out, red):
    """blended pass, back to front, front faces only"""
    H, W = Z.shape
    for t in order:
        a, b, c = S[T[t, 0]], S[T[t, 1]], S[T[t, 2]]; ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if ar == 0 or (ar > 0 and not red): continue
        x0 = max(0, int(np.floor(min(a[0], b[0], c[0]) - .5))); x1 = min(W - 1, int(np.ceil(max(a[0], b[0], c[0])))); y0 = max(0, int(np.floor(min(a[1], b[1], c[1]) - .5))); y1 = min(H - 1, int(np.ceil(max(a[1], b[1], c[1])))); ia = 1 / ar
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; u = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) * ia; v = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) * ia; w = 1 - u - v
                if u < 0 or v < 0 or w <= 0: continue
                iw = u * a[2] + v * b[2] + w * c[2]
                if iw <= Z[y, x]: continue
                u, v = u * a[2] / iw, v * b[2] / iw; w = 1 - u - v; i, j, k = T[t, 0], T[t, 1], T[t, 2]; p = P[i] * u + P[j] * v + P[k] * w; n = N[i] * u + N[j] * v + N[k] * w; n = n / (sqrt((n * n).sum()) + 1e-9); V = eye - p; V = V / sqrt((V * V).sum()); al = C[i] * u + C[j] * v + C[k] * w
                if red and ar > 0: out[y, x, 0] = .7; continue
                sp = lit(np.zeros(3), n, V, 0., .06, E, L, Lc, 1.); out[y, x] = out[y, x] * al * .96 + sp + al * .02


_K = {}
def data():
    if not _K:
        _K['env'] = environment().astype(np.float64); p = WORK + '/labels.png'; _K['tex'] = lin(np.asarray(Image.open(p).convert('RGB')) / 255.).astype(np.float64) if os.path.exists(p) else np.ones((2, 2, 3)); im = Image.new('RGB', (512, 640), (250, 248, 240)); d = ImageDraw.Draw(im); f = ImageFont.truetype(HERE + '/ttf/heebo-900.ttf', 120); d.text((256, 180), 'למעלה', font=f, fill=(200, 30, 30), anchor='mm', direction='rtl'); d.text((256, 400), 'UP F', font=f, fill=(20, 40, 120), anchor='mm'); d.rectangle([6, 6, 505, 633], outline=(20, 20, 20), width=6); _K['sheet'] = lin(np.asarray(im) / 255.).astype(np.float64)
    return _K


def render(meshes, eye, at, fov, w, h, ss=2, red=False, tex=None, tint=None, bg=(.165, .185, .205), sun=SUN):
    """meshes: compiled arrays (p in units or P in metres). returns a PIL image"""
    K = data(); W, H = w * ss, h * ss; eye, at = np.array(eye, float), np.array(at, float); f = at - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 1., 0]); r /= np.linalg.norm(r); up = np.cross(r, f); fl = H / 2 / np.tan(radians(fov) / 2); L = []
    for a in meshes:
        P = a['P'] if 'P' in a else a['p'] * UNIT; N = a['n'] / np.maximum(np.linalg.norm(a['n'].astype(float), axis=1, keepdims=True), 1e-9); L.append((P.astype(float), N.astype(float), lin(a['c'] / 255.).astype(float), a['uv'] / 65535., a['m'].astype(int), a['ix'].astype(int).reshape(-1, 3)))
    o = np.cumsum([0] + [len(q[0]) for q in L]); P, N, C, U, M = (np.concatenate([q[i] for q in L]) for i in range(5)); T = np.concatenate([q[5] + k for q, k in zip(L, o)]); d = P - eye; z = np.maximum(d @ f, 1e-3); S = np.stack([W / 2 + d @ r / z * fl, H / 2 - d @ up / z * fl, 1 / z], 1)
    gl = M[T[:, 0]] == 8; To, Tg = T[~gl], T[gl]; Z = np.zeros((H, W)); I = np.full((H, W), -1, np.int64); B = np.zeros((H, W, 2)); raster(S, To, W, H, Z, I, B, False)
    c = (P.min(0) + P.max(0)) / 2; R = np.linalg.norm(P - c, axis=1).max() * 1.02; sx = np.cross([0, 1., 0], sun); sx /= np.linalg.norm(sx); SR = np.stack([sx, np.cross(sun, sx), sun]); Q = (P - c) @ SR.T; ks = 700; SS = np.stack([(Q[:, 0] / R * .5 + .5) * ks, (Q[:, 1] / R * .5 + .5) * ks, Q[:, 2] + R * 1.5], 1); SZ = np.zeros((ks, ks)); raster(SS, To, ks, ks, SZ, np.full((ks, ks), -1, np.int64), np.zeros((ks, ks, 2)), False); SM = SZ - R * 1.5
    out = np.empty((H, W, 3)); out[:] = np.array(bg) * np.linspace(1.35, .72, H)[:, None, None]; tl = np.asarray(TINT if tint is None else tint, float)
    shade(I, B, To, P - c, N, C, U, M, eye - c, K['env'], sun, SUNC.astype(float), K['tex'] if tex is None else tex, K['sheet'], tl, LOOK.astype(float), SM, SR, R, out, red)
    if len(Tg): dz = S[Tg][:, :, 2].mean(1); glass(S, Tg, np.argsort(dz), P - c, N, C, eye - c, K['env'], sun, SUNC.astype(float), Z, out, red)
    out = out.reshape(h, ss, w, ss, 3).mean((1, 3)) * .92; out = np.where(out > .7, .7 + .3 * (1 - np.exp(-(out - .7) / .3)), out); return Image.fromarray((srgb(out) * 255).astype(np.uint8))


def load(name): return pickle.load(open(f'{WORK}/cache/{name}.pkl', 'rb'))


def hand(left=None):
    """the hero's right hand in item space (written by hand.py); left = grip2: mirrored copy at that place"""
    d = np.load(HERE + '/handR.npz'); P, N, T = d['P'], d['N'], d['T']
    if left is not None: P = P * [-1, 1, 1] + np.array(left); N = N * [-1, 1, 1]; T = T[:, ::-1]
    n = len(P); return dict(P=P, n=N * 127, c=np.tile([196, 142, 108], (n, 1)), m=np.zeros(n, np.uint8), uv=np.zeros((n, 2)), ix=T.ravel())


_P = {}
WOMAN = (-.040, -.027, 8.)                                                      # y, z, lean of the women's chest seen from the men's
def person(av, at='head', hero=False):
    """an avatar in its rest pose in the space of a joint (head, back, chest, hip): for things that are worn"""
    if (av, at) in _P: return _P[av, at]
    sys.path[:0] = [HERE + '/..', HERE + '/../characters']; from pack import read_pack; import rig as K
    d = HERE + '/../../game/assets/chars/'; m, b = read_pack(d + ('hero' if av == 'hero' else 'av_' + av) + '.pack.json'); r = K.Rig(m['restT'], m['restR'], m['sex']); o = r.wp[K.BI[dict(head='head', back='spine2', chest='spine2', hip='pelvis')[at]]]; T = np.asarray(Image.open(d + ('hero_c' if av == 'hero' else 'av_' + av) + '.webp').convert('RGB')); h, w = T.shape[:2]; uv = b['uv0'] / 65535.; v = 1 - uv[:, 1] if m.get('uvFlip') else uv[:, 1]
    c = T[np.clip((v * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1)]; n = len(c); P0, N0 = b['p0'] / 1000. - o, b['n0'].astype(float)
    if m['sex'] == 'f' and at in ('chest', 'back'): M = Rx(WOMAN[2]); P0 = (P0 - [0, *WOMAN[:2]]) @ M.T; N0 = N0 @ M.T      # the women's chest joint sits differently
    _P[av, at] = dict(P=P0, n=N0, c=c, m=np.zeros(n, np.uint8), uv=np.zeros((n, 2)), ix=b['ix0']); return _P[av, at]


def orbit(c, az, el, d): a, e = radians(az), radians(el); return np.array(c) + d * np.array([sin(a) * cos(e), sin(e), cos(a) * cos(e)])


def contact(names, out, size=600, cols=4, views=((35, 20), (215, 15)), lod=0, red=False, aspect=1.0, zoom=1., at=None, hands=0, fov=24, wear=(), joint=None):
    f = ImageFont.truetype(HERE + '/ttf/heebo-500.ttf', 14); ims = []; h = int(size * aspect)
    for n, who in [(n, w) for n in names for w in (wear or [None])]:
        d = load(n); a = d['lod'][lod]; ms = [a] + ([hand()] if hands else []) + ([hand(d['meta']['grip2'])] if hands > 1 and d['meta'].get('grip2') else []) + ([person(who, joint or d['meta'].get('at', 'head'))] if who else []); P = a['p'] * UNIT; b = d['meta']['box']; mid = (P.min(0) + P.max(0)) / 2 if at is None else np.array(at)
        for az, el in views:
            v = orbit((0, 0, 0), az, el, 1); r = np.cross(-v, [0, 1., 0]); r /= np.linalg.norm(r); u = np.cross(r, -v); q = P - mid; dist = 0; t = np.tan(radians(fov) / 2)
            if zoom == 1. and at is None:                                         # centre and fit the projected box
                c = r * (np.ptp(q @ r) / 2 + (q @ r).min()) + u * (np.ptp(q @ u) / 2 + (q @ u).min()); mid2 = mid + c; q = P - mid2; dist = max((np.abs(q @ r) / t / (size / h) + q @ v).max(), (np.abs(q @ u) / t + q @ v).max()) * 1.10
            else: mid2 = mid; dist = np.linalg.norm(P.max(0) - P.min(0)) / 2 / t / zoom
            im = render(ms, orbit(mid2, az, el, dist), mid2, fov, size, h, 2, red, tint=d['meta'].get('tint')); ImageDraw.Draw(im).text((5, 3), f"{n}  {az:.0f}/{el:.0f}  {len(a['ix']) // 3}t {len(a['p'])}v  {(b[3] - b[0]) * 100:.1f}x{(b[4] - b[1]) * 100:.1f}x{(b[5] - b[2]) * 100:.1f}cm", font=f, fill=(255, 255, 190)); ims.append(im)
    rows = (len(ims) + cols - 1) // cols; S = Image.new('RGB', (cols * size, rows * h), (40, 40, 40)); [S.paste(im, ((i % cols) * size, (i // cols) * h)) for i, im in enumerate(ims)]; S.save(out); return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('names', nargs='+'); p.add_argument('--size', type=int, default=500); p.add_argument('--cols', type=int, default=4); p.add_argument('--views', default='35,20/215,15'); p.add_argument('--lod', type=int, default=0); p.add_argument('--back', action='store_true'); p.add_argument('--aspect', type=float, default=1.); p.add_argument('--zoom', type=float, default=1.); p.add_argument('--at'); p.add_argument('--hands', type=int, default=0); p.add_argument('--fov', type=float, default=24); p.add_argument('--wear', default=''); p.add_argument('--joint'); a = p.parse_args()
    contact(a.names, a.out if '/' in a.out else f'{WORK}/{a.out}', a.size, a.cols, [tuple(float(x) for x in v.split(',')) for v in a.views.split('/')], a.lod, a.back, a.aspect, a.zoom, [float(x) for x in a.at.split(',')] if a.at else None, a.hands, a.fov, [w for w in a.wear.split(',') if w], a.joint)
