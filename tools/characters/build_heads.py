"""Heads that every figure can wear, and what the shader paints onto them: python build_heads.py <folder with Assets/Avatars, several with :> <folder of av_*.webp> <out dir>
Writes heads_<n>.webp (1024 x 512, two heads each, same place as the head in av_*.webp; alpha = 1 - hair) and heads.pack.json (colours of the heads, regions, shapes).
All heads of the source share one layout (head_map.py), so a face, a beard or the folds of an old man fit on everybody."""
import sys, os, glob, json, zlib, numpy as np, cv2
from PIL import Image
from scipy.special import erf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import head_map as M, pack
N, HALF, HH = 1024, 512, 400
# name in the source: (kind of head, options). bald: scalp is hair only where it looks like it; beard: there is one; top = take everything above the forehead from another head (hats)
MEN = {'Business_Male_07': dict(bald=1, old=1), 'Medical_Male_03': dict(bald=1, beard=1, old=1), 'Male_Adult_13': dict(bald=1, old=1), 'Sports_Male_03': dict(), 'Male_Adult_15': dict(beard=1), 'Male_Adult_19': dict(beard=1, top='Business_Male_04'), 'Business_Male_05': dict(beard=1), 'Medical_Male_01': dict(beard=1), 'Male_Adult_07': dict(beard=1), 'Male_Adult_02': dict(), 'Pilot_Male_03': dict(beard=1), 'Male_Adult_10': dict()}
WOMEN = {'Business_Female_01': dict(), 'Business_Female_03': dict(old=1, bob=1), 'Female_Adult_02': dict(), 'Female_Adult_03': dict(bob=1), 'Female_Adult_07': dict(), 'Female_Adult_09': dict(old=1), 'Female_Adult_11': dict(), 'Female_Adult_14': dict(old=1), 'Medical_Female_02': dict(), 'Female_Party_02': dict()}
# invented people of Tel Aviv (facelist.py, faces.py) take the place of most of them; what stays of the source:
try:
    from facelist import FACES
    KEEP = ('Business_Male_07', 'Male_Adult_15', 'Medical_Male_03', 'Female_Adult_09', 'Female_Adult_14', 'Female_Adult_07')
    NEW = {n: dict(new=1, **{k: f[3][k] for k in ('bald', 'beard', 'old', 'bob') if k in f[3]}) for n, f in FACES.items() if os.path.exists(f'{os.path.dirname(os.path.abspath(__file__))}/faces/{n}.webp')}
    MEN = {**{n: o for n, o in NEW.items() if n[0] == 'm'}, **{n: o for n, o in MEN.items() if n in KEEP or sum(q[0] == 'm' for q in NEW) < 10}}; WOMEN = {**{n: o for n, o in NEW.items() if n[0] == 'f'}, **{n: o for n, o in WOMEN.items() if n in KEEP or sum(q[0] == 'f' for q in NEW) < 10}}
except ImportError: pass
YOUNG_M, YOUNG_F = ['Male_Adult_20', 'Male_Adult_02', 'Male_Adult_07', 'Male_Adult_11', 'Male_Adult_01', 'Male_Adult_06', 'Male_Adult_08', 'Business_Male_06'], ['Female_Adult_01', 'Female_Adult_07', 'Female_Adult_02', 'Business_Female_04', 'Female_Adult_11', 'Medical_Female_02', 'Female_Adult_17']
OLD_M = [('Business_Male_07', 1.), ('Security_Male_01', .55), ('Gardener_Male_01', .45), ('Medical_Male_03', .35)]
class Source:
    def __init__(s, dirs): s.dirs = dirs; s.c = {}
    def __call__(s, name):
        if name not in s.c: im = Image.open(next(p for d in s.dirs for p in glob.glob(f'{d}/{name}_{N}.png') + glob.glob(f'{d}/Assets/Avatars/*/{name}/Textures/*head_color.tga'))).convert('RGB'); s.c[name] = np.asarray(im if im.width == N else im.resize((N, N), Image.LANCZOS))
        return s.c[name]
def fill(rgb):
    """black surroundings take the colour of the nearest point of the head"""
    from scipy import ndimage
    bad = ndimage.binary_dilation(rgb.max(-1) < 8, iterations=3); i = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); return rgb[i[0], i[1]]
def blur(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def lab_log(rgb): return np.log(np.maximum(M.lin(rgb.astype(np.float32) / 255), 2e-3))
def folds(src, sex, R):
    """what age does to a face: ratio old : young per colour (fine lines, folds, bags, spots), 1 = nothing"""
    young = np.mean([blur(lab_log(fill(src(n))), 9) - np.log(cheek(src(n), R)) for n in (YOUNG_M if sex == 'm' else YOUNG_F)], 0); young = (young + young[:, ::-1]) / 2; x, v = R['x'], R['v']
    skin = 1 - np.clip(R['near'] * (v < .43) + R['none'] + R['brow'] * 1.2, 0, 1); skin = blur(np.minimum(skin, 1 - M.step(x, .24, .29)), 5); fine = 0; coarse = 0
    grey = lambda q, k: (q @ M.LUM)[..., None] * (1 - k) + q * k; cheeks = blur(M.step(v, .30, .36) * M.step(x, .07, .11), 8)[..., None]; low = blur(M.step(v, .185, .235), 6)[..., None]
    for n, w in OLD_M:
        rgb = fill(src(n)); a = lab_log(rgb); h, _ = M.hairness(rgb, 'm', 1., 1.); k = (1 - blur(h, 3))[..., None]; f = grey(blur(a, .8) * (1 - cheeks) + blur(a, 2.6) * cheeks - blur(a, 16), .3); f = np.clip(f, -.55, .30); fine = fine + w * f * k; c = blur(a, 9) - np.log(cheek(rgb, R)) - young; coarse = coarse + w * .5 * grey(c - blur(c, 70), .45) * k * low
    m = 1. if sex == 'm' else .82; o = fine * 1.05 * m + coarse * .55 * m; o = np.clip(o, -.65, .45); o *= skin[..., None]; return np.exp(o)
def cheek(rgb, R):
    x, v = R['x'], R['v']; s = ((x > .05) & (x < .125) & (v > .305) & (v < .36)); return np.maximum(np.median(M.lin(rgb[s].astype(np.float32) / 255), 0), 1e-3)
def wide(a, s):
    """a gaussian blur, quick also when it is a very wide one"""
    if s <= 12: return blur(a, s)
    f = int(s // 6); n = a.shape[0] // f; return cv2.resize(blur(cv2.resize(a.astype(np.float32), (n, n), interpolation=cv2.INTER_AREA), s / f), a.shape[1::-1], interpolation=cv2.INTER_LINEAR)
def shave(rgb, h, R, name, sex, new=0, bald=0):
    """takes the hair off a head -> the skin below it (linear; of a beard and of brows light and shade stay in it, as a relief) and how dense the hair stands, 0..1, with a border 6 to 10 mm wide.
    The hairs themselves are in strands(), one picture for all heads: the shader lets as many of them stand as the density says, so every edge ends in single hairs"""
    x, v, none = R['x'], R['v'], R['none']; c = M.lin(rgb.astype(np.float32) / 255); L = c @ M.LUM; grow = lambda a, k: cv2.dilate(np.asarray(a, np.float32), np.ones((k, k), np.uint8)); r = np.random.default_rng(zlib.crc32(name.encode()))
    w = (1 - M.step(grow(h, 11), .02, .15)) * (1 - np.clip(blur(grow(np.maximum(none, R['brow'] > .2), 7), 2) * 1.2, 0, 1)) * (1 - R['ear']) * (v < .66) + 1e-5; F = None
    for q in (150, 70, 34, 16, 8, 4): k = wide(w, q); f = wide(c * w[..., None], q) / k[..., None]; F = f if F is None else F + (f - F) * M.step(k, .04, .30)[..., None]
    skin = c + (F - c) * (np.maximum(M.step(grow(h, 7), .03, .25), M.step(blur(R['scalp'], 14), .04, .25) * (v < .30)) * (1 - M.step(none, .3, .9)))[..., None]
    hw = h * h + 1e-4; e = np.clip(L / np.maximum(blur(L * hw, 7) / blur(hw, 7), 1e-4), .35, 2.2) ** .85; face = np.clip(R['beard'] + R['side'] + R['brow'], 0, 1)
    skin = skin * (1 + (e - 1) * M.step(h, .35, .85) * blur(face * .95 + (1 - face) * (.2 if new else .6), 3))[..., None]
    bw = h * M.step(blur(np.abs(L / np.maximum(F @ M.LUM, 1e-3) - 1), 1.2), .10, .34)
    # shade on a temple is no hair: on a head with a full hair line only what lies next to it counts. A beard is as dense as it is around a place, so stubble is even and not in patches
    fb, fw, mo = blur(np.clip(R['beard'] + R['side'], 0, 1), 6), blur(R['brow'] > .15, 4), blur((v > .352) & (v < .402) & (x < .085), 5); hs = np.maximum(h, M.step(blur(h, 6), .5, .75) * R['scalp']) * (1 - fb)
    if bald: hs = hs * M.step(blur(h, 24), .16, .40)
    else: hs = np.maximum(hs * M.step(blur(R['scalp'], 9), .04, .20), R['scalp'] * (v < .44) * (1 - R['ear']))
    fine, soft_ = blur(hs, 5), blur(hs, 9); D = soft_ + (fine - soft_) * M.step(v, .20, .27); both = (h + h[:, ::-1]) / 2; lo = blur(both, 4) * mo + blur(both, 13) * (1 - mo); D += (np.clip(lo * 1.12, 0, 1) - D) * fb; D = np.clip(D * 1.05 - .05, 0, 1) * (1 - np.clip(blur(none, 1.5) * 1.3, 0, 1))
    # nobody has the same hair line: a small peak in the middle, temples further back, a little unrest
    if not bald:
        m = sex == 'm'; n = blur(r.standard_normal(x.shape), 26); n /= n.std(); d = r.uniform(-.004, .011) * np.exp(-(x / .034) ** 2) - r.uniform(0, .032 if m else .009) * np.exp(-((x - .105) / .036) ** 2) - r.uniform(-.004, .008 if m else .002) + .0032 * n
        Y, X = np.mgrid[0:N, 0:N].astype(np.float32); D = cv2.remap(D, X, (Y - d * N * (1 - M.step(v, .20, .27))).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return skin, np.clip(D + (bw - D) * fw, 0, 1)
def flow(a, du, dv, length, k=12):
    """noise drawn out along a field of directions"""
    Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); o = a.copy(); s = length / 2 / k; at = lambda q, p: cv2.remap(q, p[0], p[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    for z in (1, -1):
        p = [X, Y]
        for i in range(k): a0, b0 = at(du, p), at(dv, p); p = [p[0] + z * s * a0, p[1] + z * s * b0]; o += at(a, p) * (1 - i / k)
    return o
def strands(R):
    """the hairs of all heads, one picture for long ones (hair, a full beard) and one for short ones (a short beard, stubble, clipped sides) -> light and shade between them (mean 1), and the order in which they fall out (0 last, 1 first; every value equally often)"""
    x, v = R['x'], R['v']; side = np.sign(R['u'] - .5); r = np.random.default_rng(7); g = lambda s: (lambda q: q / q.std())(blur(r.standard_normal(x.shape), s)); one = lambda a: (a - blur(a, 30)) / np.sqrt(blur((a - blur(a, 30)) ** 2, 30))
    k = lambda a, s: blur(a, s); mid = np.clip(x / .03, 0, 1); front = 1 - M.step(x, .10, .20) * 1.; hx, hv = (.22 + .30 * M.step(x, .16, .30)) * mid * (1 - front) + side * .55 * front, np.ones_like(x)  # hair falls down and a little back, above the forehead to one side
    for a, dx, dv in ((k((x > .075) & (x < .235) & (v > .33), 9), -.24 * mid, 1.), (k((x <= .075) & (v > .41), 9), .12 * mid, 1.), (k((x < .085) & (v > .355) & (v < .400), 5), mid, .42), (k(R['brow'] > .1, 5), mid, .25 - .8 * np.clip(1 - x / .07, 0, 1))): hx = hx + (dx - hx) * a; hv = hv + (dv - hv) * a
    o = []
    for L, sg, cl in ((36, 1.4, .42), (9, 1.1, .12)):
        t = np.arctan2(hv, side * hx) + .20 * g(28) + .16 * g(9); du, dv = np.cos(t).astype(np.float32), np.sin(t).astype(np.float32); a = one(.85 * one(flow(g(sg), du, dv, L)) + cl * one(flow(g(4.2), du, dv, L * 1.5))); b = one(.8 * one(flow(g(sg * .9), du, dv, L)) - .6 * a)
        q = np.exp(.44 * b); o.append((q / q.mean(), .5 * (1 + erf(a / 2 ** .5))))
    return o
def order(R):
    """r: which hair a man loses first (1 crown and forehead .. 0 back and sides), g: a full beard, b: moustache and chin, a: where the hair of the head grows"""
    x, v = R['x'], R['v']; top = R['near'] * np.clip(1.15 - 1.55 * np.maximum(0, x - .10) / .4 - 2.4 * np.maximum(0, v - .10), 0, 1); mo = M.spot(x, v, 0, .378, .062, .017, .35) * (v < .392); mo = np.maximum(mo, M.spot(x, v, .055, .395, .016, .026, .4)); chin = np.maximum(M.spot(x, v, 0, .462, .052, .048, .3), M.spot(x, v, .060, .425, .014, .035, .4)) * (1 - R['none']); up = M.curve(x, [(0, .372), (.055, .372), (.078, .384), (.11, .390), (.15, .383), (.185, .360), (.21, .318), (.24, .298)]); so = M.curve(x, [(0, .006), (.06, .006), (.10, .017), (.20, .017), (.24, .010)])
    full = M.step(v, up - so, up + so) * (1 - M.step(x, .200, .243)) * (1 - M.step(v, .525, .600)) * (1 - np.clip(blur(R['none'], 2) * 1.25, 0, 1)) * (1 - .45 * M.spot(x, v, .037, .433, .013, .010, .6)); return top, np.clip(full, 0, 1), np.maximum(mo, chin), blur(R['scalp'] * (v < .60) * (1 - R['ear']), 4)
def shapes(R, n=64):
    """how a head changes, metres in the resting pose, in the layout of the finished picture: 0 an old man, 1 an old woman, 2 a long beard, 3 a heavy face -> int8 x 8000"""
    x, v = R['x'], R['v']; side = np.sign(R['u'] - .5); Z = np.zeros(x.shape + (3,), np.float32); L = []
    def bump(cx, cv_, rx, rv, d, s=1.): k = np.exp(-(((x - cx) / rx) ** 2 + ((v - cv_) / rv) ** 2)) * s; return np.stack([k * d[0] * side, k * d[1], k * d[2]], -1)
    old = bump(.115, .455, .045, .035, (.0035, -.0060, .0020)) + bump(.07, .500, .07, .035, (0, -.0070, .0010)) + bump(0, .530, .05, .05, (0, -.0050, .0035)) + bump(.070, .312, .030, .014, (0, -.0012, .0022)) + bump(.125, .325, .035, .035, (-.0035, 0, -.0045)) + bump(.170, .235, .035, .05, (-.0035, 0, -.0020)) + bump(0, .345, .030, .020, (0, -.0030, .0030)) + bump(.035, .350, .014, .014, (.0016, -.0005, .0008)) + bump(.247, .355, .040, .065, (.0045, 0, .0010)) + bump(.247, .405, .025, .025, (.0010, -.0055, 0)) + bump(0, .402, .045, .018, (0, 0, -.0030))
    L.append(old); L.append(old * .72)
    long = R['beard'] * np.clip((v - .40) / .07, 0, 1) * np.clip(1.25 - x / .17, 0, 1); L.append(np.stack([np.zeros_like(x), -.055 * long, .022 * long], -1) + np.stack([side * .006, 0 * x, .005 + 0 * x], -1) * (R['beard'] * np.clip((v - .39) / .03, 0, 1))[..., None])
    L.append(bump(.13, .42, .06, .05, (.0075, 0, .0045)) + bump(.05, .505, .09, .045, (0, -.0075, .0075)) + bump(.11, .36, .05, .04, (.0040, 0, .0040)) + bump(.2, .50, .10, .06, (.0085, 0, .0010)) + bump(0, .56, .10, .05, (0, 0, .0090)))
    w = M.warp(HALF, 0); out = []
    for q in L: g = M.resample(blur(q, 6).astype(np.float32), w, HALF, HH, 1); out.append(cv2.resize(g, (n, n), interpolation=cv2.INTER_AREA))
    return np.clip(np.round(np.stack(out) * 2000 * 1.), -127, 127).astype(np.int8)
def main(dirs, avd, out):
    src = Source(dirs.split(':')); w = M.warp(HALF, 0); R = {s: M.regions(N, s) for s in 'mf'}
    for s in 'mf': _, R[s]['u'], _ = M.grid(N)
    to = lambda a: M.resample(np.asarray(a, np.float32), w, HALF, HH, 2); eyes = {}
    for s, D in (('m', ['business_male_06', 'male_adult_03', 'male_adult_20', 'male_adult_12']), ('f', ['female_adult_05', 'female_adult_12', 'female_adult_15', 'female_adult_17'])):
        k = to(M.spot(R[s]['x'], R[s]['v'], .0705, .2785, .031, .0125, .22)); eyes[s] = (k[..., None], [np.asarray(Image.open(f'{avd}/av_{d}.webp').convert('RGBA'))[:HH, HALF:, :3].astype(np.float32) for d in D if os.path.exists(f'{avd}/av_{d}.webp')])
    H, meta = [], []
    for s, T in (('m', MEN), ('f', WOMEN)):
        for i, (n, o) in enumerate(T.items()):
            rgb = src(n)
            if 'top' in o:                                                         # no scalp of its own: from somebody else, in the same colour
                t = fill(src(o['top'])); k = blur(np.maximum(R[s]['near'] * (R[s]['v'] < .43), M.step(R[s]['v'], .135, .105)), 9)[..., None]; k = np.maximum(k, (rgb.max(-1, keepdims=True) < 8) * 1.); q = cheek(rgb, R[s]) / cheek(t, R[s]); t = M.gam(M.lin(t.astype(np.float32) / 255) * q) * 255; rgb = np.clip(fill(rgb) * (1 - k) + t * k, 0, 255).astype(np.uint8)
            rgb = fill(rgb); h, _ = M.hairness(rgb, s, o.get('bald', 0), o.get('beard', 0), o.get('bob', 0)); a, m = to(rgb), np.clip(to(h.astype(np.float32)), 0, 1); k, E = eyes[s]
            if E and not o.get('new'): e = E[i % len(E)]; a = a * (1 - k) + e * k
            c = cheek(rgb, R[s]); top = m * (to((R[s]['scalp'] > .5).astype(np.float32)) > .5); q, D = shave(rgb, h, R[s], n, s, o.get('new', 0), o.get('bald', 0)); q = M.gam(to(q.astype(np.float32))) * 255; m = np.clip(to(D.astype(np.float32)), 0, 1)
            if E and not o.get('new'): q = q * (1 - k) + a * k
            a = q; L = float(c @ M.LUM)                                              # hair is as bright as the skin in its place: the relief is all that counts
            H.append(np.dstack([np.clip(a, 0, 255), 255 * (1 - m * M.DEPTH)])); meta.append(dict(id=n.lower(), sex=s, skin=[round(float(q), 4) for q in c], scalp=round(L, 4), old=o.get('old', 0), bald=o.get('bald', 0), beard=o.get('beard', 0), new=o.get('new', 0), hair=round(float(top.sum() / (HALF * HH)), 3)))
    flat = np.full((HH, HALF, 1), 255.)
    assert len(H) % 2 == 0, f'{len(H)} heads: the shader wants folds_m and the long strands in the left half of their picture, so the number of heads has to be even'
    for s in 'mf': H.append(np.dstack([np.clip(to(np.clip(M.gam(folds(src, s, R[s]) * .2140), 0, 1).astype(np.float32)) * 255, 0, 255), flat])); meta.append(dict(id='folds_' + s))
    for q, a in strands(R['m']): H.append(np.dstack([np.repeat(M.gam(np.clip(to(q.astype(np.float32)), 0, 4.6) * .2140)[..., None] * 255, 3, 2), 255 * (.4 + .6 * np.clip(to(a.astype(np.float32)), 0, 1))])); meta.append(dict(id='strands' if len(meta) % 2 == 0 else 'strands_short'))
    while len(H) % 2: H.append(np.dstack([np.full((HH, HALF, 3), 128.), flat]))
    os.makedirs(out, exist_ok=True)
    for i in range(0, len(H), 2):
        im = np.zeros((HALF, 2 * HALF, 4), np.uint8); im[..., 3] = 255
        for k in (0, 1): q = np.clip(np.round(H[i + k]), 0, 255).astype(np.uint8); im[:HH, k * HALF:(k + 1) * HALF] = q; im[HH:, k * HALF:(k + 1) * HALF] = q[-1:]
        Image.fromarray(im).save(f'{out}/heads_{i // 2}.webp', quality=84, method=6, exact=True, alpha_quality=100 if i + 2 >= len(H) - 2 else 80)
    reg = np.stack([to(q.astype(np.float32)) for q in order(R['m'])], -1); reg = cv2.resize(reg, (128, 128), interpolation=cv2.INTER_AREA); pack.write_pack(f'{out}/heads.pack.json', dict(heads=meta, layers=len(H) // 2, shapeScale=1 / 2000), dict(reg=np.clip(np.round(reg * 255), 0, 255).astype(np.uint8), shape=shapes(R['m'])))
    print(len(meta), 'heads', len(H) // 2, 'layers', sum(os.path.getsize(f) for f in glob.glob(out + '/heads*')) // 1024, 'KB')
if __name__ == '__main__': main(*sys.argv[1:4])
