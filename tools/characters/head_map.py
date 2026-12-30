"""What is where on the head pictures of the Rocketbox figures. All heads share one layout (same picture coordinates for the same place of the
face, eyes of all men and of all women at the same point in space), so regions, folds and hair can be described once, in picture coordinates
u v (0..1, v down): eyes at (.5 -+ .07, .278), nose tip (.5, .34), mouth .40, chin .475, ears around .5 -+ .255, hairline .16."""
import os, numpy as np, cv2
from scipy import ndimage

def grid(n, vmax=1.):
    """-> x = distance from the middle line, u, v of every picture point; n = width"""
    v, u = np.mgrid[0:int(round(n * vmax)), 0:n].astype(np.float32); u = (u + .5) / n; v = (v + .5) / n; return np.abs(u - .5), u, v
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def spot(x, v, cx, cv_, rx, rv, soft=.35): d = np.hypot((x - cx) / rx, (v - cv_) / rv); return 1 - step(d, 1 - soft, 1 + soft)
def curve(v, pts): p = np.asarray(pts, float); return np.interp(v, p[:, 0], p[:, 1])
def regions(n, sex):
    """where hair can grow: scalp (with the usual hairline), brows, beard; none = eyes, lips, nostrils, ears"""
    x, u, v = grid(n); f = sex == 'f'
    # half width of the bare forehead and temple above the ear, by height
    face = curve(v, [(0, 0), (.125, 0), (.15, .06), (.175, .115), (.20, .143), (.24, .163), (.285, .178), (.32, .200)] if f else [(0, 0), (.120, 0), (.145, .05), (.165, .10), (.20, .135), (.24, .155), (.285, .178), (.32, .200)])
    nape = curve(x, [(.28, .30), (.31, .44), (.36, .50), (.42, .535), (.5, .55)])                                          # lower edge of the hair behind the ear
    behind = step(x, .285, .305) * (1 - step(v, nape - .02, nape + .02)); scalp = np.where(v < .32, step(x, face - .018, face + .016), behind); near = np.where(v < .32, step(x, face - .070, face - .040), behind)
    side = spot(x, v, .205, .345, .030, .085)                                                                             # sideburns in front of the ear
    beard = (1 - step(x, .195, .23)) * step(v, curve(x, [(0, .362), (.06, .362), (.10, .385), (.15, .385), (.19, .33)]) - .012, curve(x, [(0, .362), (.06, .362), (.10, .385), (.15, .385), (.19, .33)]) + .012) * (1 - step(v, .56, .62))
    brow = spot(x, v, .072, .247, .056, .024, .3)
    ear = spot(x, v, .247, .368, .040, .058, .15); none = np.maximum.reduce([spot(x, v, .070, .279, .040, .017, .2), spot(x, v, .0, .404, .050, .022, .25), spot(x, v, 0, .355, .030, .014, .3)]); return dict(ear=ear, near=near, scalp=scalp, side=side, beard=beard, brow=brow, none=none, x=x, v=v)
SHADE = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'head_shade.npy'))                     # usual Lab difference to the cheeks (chin shadow, neck), 64 x 64, mean of twelve women
def hairness(rgb, sex, bald=0., beard=1., bob=0, R=None):
    """rgb uint8 picture of a head (square, whole layout) -> 0..1 how much hair (scalp, brows, beard, stubble) and the colour of the cheeks.
    bald 0 = everything behind the hairline is hair, 1 = only where it looks like hair; beard 0 = a chin that is only in the shade; bob = hair hangs over the ears"""
    n = rgb.shape[1]; R = R or regions(n, sex); x, v = R['x'], R['v']; im = rgb.astype(np.float32) / 255; lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); lab = cv2.GaussianBlur(lab, (0, 0), n / 1400)
    sure = ((x > .05) & (x < .125) & (v > .305) & (v < .36)) | ((x < .09) & (v > .185) & (v < .222)); s = lab[sure]; m = np.median(s, 0); s = s[np.abs(s[:, 0] - m[0]) < 14]; m = s.mean(0); sd = np.maximum(s.std(0), [3.2, 1.6, 1.8])
    sh = cv2.resize(SHADE, (n, n), interpolation=cv2.INTER_LINEAR) * min(1., m[0] / 62) * step(v, .42, .455)[..., None]; d = lab - m - np.minimum(sh, [0, 9, 9])
    dark = np.clip(-d[..., 0], 0, None) / (sd[0] * 1.15); hue = np.hypot(d[..., 1] / (sd[1] * 1.7), d[..., 2] / (sd[2] * 1.7)); grey = np.clip(-(d[..., 1] + d[..., 2]), 0, None) / 7.; k = np.sqrt(dark ** 2 + hue ** 2 + grey ** 2)
    h = step(k, 2.0, 5.2); fine = np.clip(R['near'] + R['side'] * (.9 if sex == 'm' else .5) + R['beard'] * (sex == 'm') * beard + R['brow'] + step(k, 5, 8) * (v < .232) * (1 - bald) + (sex == 'f') * step(k, 6, 9) * step(x, .13 if bob else .205, .155 if bob else .225) * (v > .28) * (1 - step(v, .55, .62)), 0, 1) * (1 - R['none']) * (1 - (0 if bob else 1) * R['ear']); h = h * fine
    big = cv2.GaussianBlur(h, (0, 0), n / 160); h = np.where(R['scalp'] > .5, np.maximum(h, step(big, .55, .85) * R['scalp']), h); h = np.maximum(h, (1 - bald) * step(cv2.GaussianBlur(R['scalp'].astype(np.float32), (0, 0), n / 45), .80, .97) * (v < .44))
    # at the edge of the hair skin shines through: as much hair as the brightness lies between that of the skin and that of the hair around it
    L = lab[..., 0]; w = (h > .9).astype(np.float32); hl = cv2.GaussianBlur(L * w, (0, 0), n / 60) / np.maximum(cv2.GaussianBlur(w, (0, 0), n / 60), 1e-3); hl = np.where(w + cv2.GaussianBlur(w, (0, 0), n / 60) > .02, hl, m[0] - 25); gap = m[0] + np.minimum(sh[..., 0], 0) - hl; matte = np.clip((m[0] + np.minimum(sh[..., 0], 0) - L) / np.maximum(gap, 6) * 1.12, 0, 1); full = cv2.GaussianBlur(w, (0, 0), n / 40)
    edge = 1 - step(full, .72, .95); trust = step(gap, 7, 16) * edge; h = h * (1 - trust) + np.minimum(h, matte) * trust; return h * (rgb.max(-1) > 6) * (1 - .3 * R['brow'] * (v > .225)), m
def lin(c): c = np.asarray(c, np.float32); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def gam(c): c = np.clip(c, 0, None); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
LUM = np.array([.2126, .7152, .0722], np.float32)
def dye(rgb, h, want, k=None, mean=None):
    """the same picture with hair of another colour (what the shader does); want = sRGB 0..255. Light hair has less contrast between its strands"""
    c = lin(rgb.astype(np.float32) / 255); L = c @ LUM; m = mean or float((L * h).sum() / max(h.sum(), 1e-6)); t = lin(np.asarray(want, np.float32) / 255); k = k or .85 - .62 * float(t @ LUM) ** .5; t = t * np.clip((L / m) ** k, 0, 1.9 - .8 * float(t @ LUM) ** .5)[..., None]; o = c * (1 - h[..., None]) + t * h[..., None]; return (np.clip(gam(o), 0, 1) * 255 + .5).astype(np.uint8), m
DEPTH = 95 / 255                                                                                                   # hair is written into the alpha of the head picture as 1 - DEPTH * hair
def warp(half, x=None):
    """place of a head in a picture of 2 half x half points: right half (x = half) or left half (x = 0); the face is magnified"""
    import avatar_atlas as AT
    k = half / 512; return AT.Warp((0, 0), (1, .88), (508 * k, 398 * k), (2 * k + (half if x is None else x), 2 * k), (.5, .32), (.2, .15), (1.3, .95), .53)
def resample(im, w, W, H, ss=3):
    """picture in common coordinates -> picture of W x H points through the placement w"""
    y, x = np.mgrid[0:H * ss, 0:W * ss]; q = w.inv(np.stack([(x + .5) / ss, (y + .5) / ss], -1)); n = im.shape[1]; o = cv2.remap(im, (q[..., 0] * n - .5).astype(np.float32), (q[..., 1] * im.shape[0] - .5).astype(np.float32), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.resize(o, (W, H), interpolation=cv2.INTER_AREA)
def on_atlas(rgb, sex, bald, beard, bob, half):
    h, _ = hairness(cv2.resize(rgb, (1024, 1024), interpolation=cv2.INTER_AREA), sex, bald, beard, bob); return np.clip(resample(h.astype(np.float32), warp(half), 2 * half, half), 0, 1)
def lums(col, card, scalp, bottom, half):
    """mean brightness (linear) of loose hair, of hair painted on the head and of the trousers"""
    L = col @ LUM.astype(col.dtype); f = lambda w, d: round(float((L * w).sum() / w.sum()), 4) if w.sum() > 40 else d; s = f(scalp, .05); return dict(card=f(card.astype(float), s), scalp=s, bottom=f(bottom.astype(float), .1))
