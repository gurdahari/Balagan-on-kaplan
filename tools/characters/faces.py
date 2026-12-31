"""Faces of people who do not exist, laid on the heads of the figures (all heads share one layout, head_map.py).
python faces.py <raw figures *.npz> <face_landmarker.task of MediaPipe, Apache 2.0> <folder with Assets/Avatars, several with :> <out folder> [names]
Pictures: tools/characters/faces/<name>.webp, front view, drawn by an image model (CREDITS.md); table below. Writes <Name>_1024.png for build_heads.py."""
import sys, os, glob, numpy as np, cv2
from PIL import Image
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import head_map as M, preview as P
from build_heads import Source, fill, blur, cheek
N = 1024; VW = 720
# skin (linear, what the cheeks should have), as in game/js/actors/looks.js SKINS
TONE = dict(fair=(.545, .335, .245), light=(.470, .275, .190), olive=(.375, .212, .135), tan=(.300, .163, .099), brown=(.205, .105, .061), dark=(.120, .060, .037), deep=(.066, .034, .023))
def raw(d, n):
    z = np.load(f'{d}/{n}.npz', allow_pickle=True); k = np.flatnonzero(np.isin(z['mat'], [i for i, q in enumerate(z['mats']) if str(q).endswith('head')])); t = z['tri'][k]; uv = z['uv'][k].reshape(-1, 2).astype(np.float32).copy(); uv[:, 1] = 1 - uv[:, 1]; return z['v'][t].reshape(-1, 3).astype(np.float32), z['nrm'][k].reshape(-1, 3).astype(np.float32), uv
class Base:
    """one sex: where every point of the layout lies on the head, and where the 478 landmarks of a face lie in the layout"""
    def __init__(s, rawd, names, src, lm):
        s.L = []; first = None
        for n, tex in names:
            p, nr, uv = raw(rawd, n); eye = s.eye(p, nr, uv); cam = P.Cam((0, eye[1] - .012, eye[2] + 1.35), (0, eye[1] - .012, eye[2]), 13.5); im = P.Img(VW, VW, ss=1, bg=(.6, .6, .6)); im.mesh(cam, p, nr, np.arange(len(p)).reshape(-1, 3), uv, np.dstack([src(tex), np.full((N, N), 255, np.uint8)]), mode=6); a = np.asarray(im.pil().convert('RGB')); l = lm(a)
            if l is None: print('no face on', n); continue
            pos, nor = s.maps(p, nr, uv); q = cam.project(pos.reshape(-1, 3), VW, VW); view = np.array(cam.eye) - pos.reshape(-1, 3); view /= np.linalg.norm(view, axis=1, keepdims=True); f = (nor.reshape(-1, 3) * view).sum(1); x, u, v = M.grid(N); ok = np.flatnonzero((f > .12) & (x.ravel() < .27) & (v.ravel() > .06) & (v.ravel() < .56) & (np.abs(pos).sum(-1).ravel() > 0)); T = cKDTree(q[ok, :2]); d, i = T.query(l, 24); z = np.where(d < 3.2, q[ok][i, 2], 9.); j = ok[i[np.arange(len(l)), z.argmin(1)]]; s.L.append(np.stack([u.ravel()[j], v.ravel()[j]], 1)); s.view = a
            if first is None: first = 1; s.front = f.reshape(N, N)
        s.L = np.median(s.L, 0)
    @staticmethod
    def eye(p, n, uv): k = np.hypot(np.abs(uv[:, 0] - .5) - .07, uv[:, 1] - .278) < .03; return np.median(p[k], 0)
    @staticmethod
    def maps(p, n, uv):
        A = np.zeros((N, N, 3), np.float32); B = np.zeros((N, N, 3), np.float32); q = uv * N - .5
        for t in range(0, len(p), 3):
            a, b, c = q[t:t + 3]; lo = np.maximum(np.floor(q[t:t + 3].min(0)).astype(int), 0); hi = np.minimum(np.ceil(q[t:t + 3].max(0)).astype(int) + 1, N); D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(D) < 1e-6 or (hi <= lo).any(): continue
            y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]; w0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / D; w1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / D; w = np.stack([w0, w1, 1 - w0 - w1], -1); k = (w > -.02).all(-1)
            if k.any(): A[y[k], x[k]] = w[k] @ p[t:t + 3]; B[y[k], x[k]] = w[k] @ n[t:t + 3]
        return A, B / (np.linalg.norm(B, axis=-1, keepdims=True) + 1e-9)
def landmarker(path):
    import mediapipe as mp
    from mediapipe.tasks import python as tp
    from mediapipe.tasks.python import vision
    D = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=tp.BaseOptions(model_asset_path=path), num_faces=1, min_face_detection_confidence=.3))
    def f(a): r = D.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(a))); return np.array([(q.x * a.shape[1], q.y * a.shape[0]) for q in r.face_landmarks[0]]) if r.face_landmarks else None
    return f
def smooth(a, w, s): b = blur(w, s); return blur(a * w[..., None], s) / np.maximum(b, 1e-3)[..., None]
def lay(pic, L, B, base, sex, tone, R, opt):
    """picture + its landmarks -> head picture in the layout"""
    g = 96; v, u = np.mgrid[0:g, 0:g] / (g - 1.); k = np.r_[0:468]; f = RBFInterpolator(B.L[k], L[k], kernel='thin_plate_spline', smoothing=2e-4 * len(k)); m = f(np.stack([u.ravel(), v.ravel()], 1)).reshape(g, g, 2).astype(np.float32); q = (np.arange(N) + .5) / N * (g - 1); mx, my = np.meshgrid(q.astype(np.float32), q.astype(np.float32)); m = cv2.remap(m, mx, my, cv2.INTER_CUBIC); s = cv2.remap(pic, m[..., 0], m[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    x, v = R['x'], R['v']; top = opt.get('top', .150); inside = ((m[..., 0] > 4) & (m[..., 0] < pic.shape[1] - 4) & (m[..., 1] > 4) & (m[..., 1] < pic.shape[0] - 4)).astype(np.float32); w = M.step(blur(B.front, 6), .20, .52) * (1 - M.step(x, opt.get('side', .172), opt.get('side', .172) + .038)) * M.step(v, top - .012 + x * .25, top + .030 + x * .25) * (1 - M.step(v, .478 - x * .20, .515 - x * .20)) * blur(inside, 5); w = blur(w, 5)
    lg = lambda a: np.log(np.maximum(M.lin(a.astype(np.float32) / 255), 2.5e-3)); cp, cb = np.log(cheek(s, R)), np.log(cheek(base, R)); a, b = lg(s) - cp, lg(base) - cb; wm = (w > .35).astype(np.float32); A = smooth(a, wm, 26); Bl = smooth(b, wm, 26); k = opt.get('light', .6); k = (k + (.96 - k) * np.maximum(M.step(x, .095, .160), 1 - M.step(v, .150, .215)))[..., None]; h, _ = M.hairness(base, sex, opt.get('bald', 0), 0, 0); h = blur(h, 2)[..., None]
    t = np.log(np.array(TONE[tone])); t = t * .75 + (cp + (t.mean() - cp.mean())) * .25; face = (a - A) * opt.get('hard', .92) + A * (1 - k) + Bl * k; skin = np.exp(np.clip(face, -4, 1.2) + t); rest = np.exp(b + t) * (1 - h) + np.exp(lg(base)) * h * opt.get('dark', .6); o = skin * w[..., None] + rest * (1 - w[..., None]); return (np.clip(M.gam(o), 0, 1) * 255 + .5).astype(np.uint8), w
IRIS = dict(dark=(.075, .040, .022), brown=(.150, .078, .036), hazel=(.200, .150, .060), green=(.165, .190, .110), grey=(.200, .235, .260), blue=(.130, .205, .300)); EYES = dict(deep='dark', dark='dark', brown='dark')
def iris(o, kind):
    """another colour for the eye that belongs to the head of the source; pupil, streaks and glint stay"""
    y, x = np.mgrid[0:N, 0:N]; d = np.hypot((x + .5) / N - .2647, (y + .5) / N - .9326); k = (1 - M.step(d, .0148, .0176))[..., None]; a = M.lin(o.astype(np.float32) / 255); Y = (a @ np.array([.2126, .7152, .0722]))[..., None]; m = (d > .007) & (d < .015); q = Y / max(float(np.median(Y[m])), 1e-3); g = M.step(q, 1.7, 2.6); c = np.minimum(q, 1.5) * np.array(IRIS[kind]) * (.12 + .88 * M.step(d, .0048, .0066))[..., None] * (1 - g) + g * np.minimum(Y * 1.2, .8)
    return (np.clip(M.gam(a * (1 - k) + c * k), 0, 1) * 255 + .5).astype(np.uint8)
def main(rawd, model, dirs, out, *only):
    src = Source(dirs.split(':')); lm = landmarker(model); R = {s: M.regions(N, s) for s in 'mf'}; os.makedirs(out, exist_ok=True); from facelist import FACES as F
    BS = dict(m=Base(rawd, [('male_adult_16', 'Male_Adult_02'), ('male_adult_09', 'Male_Adult_07'), ('male_adult_16', 'Male_Adult_10')], src, lm), f=Base(rawd, [('female_adult_17', 'Female_Adult_02'), ('female_adult_12', 'Female_Adult_07'), ('female_adult_17', 'Female_Adult_11')], src, lm))
    for n, (sex, tone, base, opt, _) in F.items():
        if only and n not in only: continue
        p = np.asarray(Image.open(next(iter(glob.glob(f'{HERE}/faces/{n}.*') + glob.glob(f'{os.environ.get("PICS", ".")}/{n}.*')))).convert('RGB')); L = lm(p)
        if L is None: print('no face', n); continue
        o, w = lay(p, L, BS[sex], fill(src(base)), sex, tone, R[sex], opt); o = iris(o, opt.get('eyes', EYES.get(tone, 'brown'))); Image.fromarray(o).save(f'{out}/{n}_1024.png'); print(n, tone, 'tilt', round(float(np.degrees(np.arctan2(*(L[263] - L[33])[::-1]))), 1), 'turn', round(float((L[1, 0] - L[[234, 454], 0].mean()) / np.ptp(L[[234, 454], 0])), 3))
if __name__ == '__main__': main(*sys.argv[1:])
