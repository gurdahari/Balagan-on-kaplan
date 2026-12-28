"""Texture edits in the source maps: logos and lettering are removed, uniforms are recoloured, vests get the Hebrew word for police.
Boxes are (x0, y0, x1, y1) in 0..1 image coordinates, y down.  Hebrew strings are written in visual order for PIL (reversed), because the
basic layout engine draws strictly left to right."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def rtl(s): return s[::-1]
POLICE, MEDIC = rtl('משטרה'), rtl('חובש')

def px(im, b): h, w = im.shape[:2]; return [int(round(v)) for v in (b[0] * w, b[1] * h, b[2] * w, b[3] * h)]
def lum(c): return c[..., 0] * .299 + c[..., 1] * .587 + c[..., 2] * .114

def heal(im, dst, src, feather=.18, flip=False):
    """copy cloth from src over dst (same size) with gradient-domain blending"""
    x0, y0, x1, y1 = px(im, dst); sx, sy = px(im, src)[:2]; w, h = x1 - x0, y1 - y0; pad = 4
    m = np.zeros((h, w), np.uint8); r = int(min(w, h) * feather); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)): cv2.circle(m, (cx, cy), r, 255, -1)
    m[:pad] = 0; m[-pad:] = 0; m[:, :pad] = 0; m[:, -pad:] = 0
    s = im[sy:sy + h, sx:sx + w, :3].copy(); s = s[:, ::-1].copy() if flip else s; ys, xs = np.where(m > 0); c = (x0 + (xs.min() + xs.max() + 1) // 2, y0 + (ys.min() + ys.max() + 1) // 2)
    im[..., :3] = cv2.seamlessClone(s, im[..., :3].copy(), m, c, cv2.NORMAL_CLONE)

def wipe(im, box, thr=14, grow=5, whole=False, k=61, bright=None, mask=None):
    """inpaint lettering: pixels in the box that differ from the local median (or are brighter than `bright`, or a given mask, or the whole box)"""
    x0, y0, x1, y1 = px(im, box); m = np.zeros(im.shape[:2], np.uint8); q = 40; X0, Y0, X1, Y1 = max(x0 - q, 0), max(y0 - q, 0), x1 + q, y1 + q
    if whole: m[y0:y1, x0:x1] = 255
    elif mask is not None: m[y0:y1, x0:x1] = (mask[y0:y1, x0:x1] > 0) * 255
    elif bright is not None: m[y0:y1, x0:x1] = (im[y0:y1, x0:x1, :3].min(-1) > bright) * 255; m = cv2.dilate(m, np.ones((grow, grow), np.uint8)); m[:y0] = 0; m[y1:] = 0
    else:
        r = im[Y0:Y1, X0:X1, :3]; med = cv2.medianBlur(r.copy(), k); d = np.abs(r.astype(int) - med.astype(int)).max(-1) > thr; t = np.zeros_like(m); t[Y0:Y1, X0:X1] = d * 255; m[y0:y1, x0:x1] = t[y0:y1, x0:x1]; m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
    im[Y0:Y1, X0:X1, :3] = cv2.inpaint(im[Y0:Y1, X0:X1, :3].copy(), m[Y0:Y1, X0:X1], 7, cv2.INPAINT_TELEA)

def recolour(im, mask, rgb, gamma=.8, ref=None, lift=0.0):
    """keep folds and dirt (luminance), replace the hue.  mask 0..1"""
    c = im[..., :3].astype(np.float32) / 255; L = lum(c); w = mask > .5; ref = ref or float(np.median(L[w])); k = np.power(np.clip(L, .004, 1) / ref, gamma) * (1 - lift) + lift
    t = np.array(rgb, np.float32) / 255 * k[..., None]; t = t / np.maximum(t.max(-1, keepdims=True), 1); m = mask[..., None].astype(np.float32); im[..., :3] = np.clip((c * (1 - m) + t * m) * 255 + .5, 0, 255).astype(np.uint8)

def soft(mask, r=1.5): return cv2.GaussianBlur(mask.astype(np.float32), (0, 0), r)

def patch(im, box, bg, text=None, fg=(236, 238, 240), angle=0.0, shade=.55, border=None, round_=.12, size=.74, stretch=1.0, weave=.05, ellipse=False):
    """flat cloth patch, optional lettering, turned by angle degrees (clockwise in the image), shaded by the folds underneath"""
    x0, y0, x1, y1 = px(im, box); w, h = x1 - x0, y1 - y0; S = 4; T = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(T); b = tuple(bg) if bg is not None else None
    if ellipse: d.ellipse([0, 0, w * S - 1, h * S - 1], fill=b + (255,), outline=border, width=max(1, int(h * S * .05)))
    elif b is not None: d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], int(h * S * round_), fill=b + (255,), outline=border, width=max(1, int(h * S * .05)) if border else 0)
    if text:
        f = ImageFont.truetype(FONT, 400, layout_engine=ImageFont.Layout.BASIC); bb = f.getbbox(text, stroke_width=6); tw, th = bb[2] - bb[0], bb[3] - bb[1]; t = Image.new('L', (tw, th)); ImageDraw.Draw(t).text((-bb[0], -bb[1]), text, font=f, fill=255, stroke_width=6)
        k = min(h * S * size / th, w * S * .92 / (tw * stretch)); t = t.resize((max(1, int(tw * k * stretch)), max(1, int(th * k))), Image.LANCZOS); o = ((w * S - t.size[0]) // 2, (h * S - t.size[1]) // 2)
        L = Image.new('L', T.size); L.paste(t, o); c = Image.new('RGBA', T.size, tuple(fg) + (255,)); T = Image.composite(c, T, L) if b is not None else Image.merge('RGBA', c.split()[:3] + (L,))
    dg = int(np.ceil(np.hypot(w, h))) + 4; B = Image.new('RGBA', (dg * S, dg * S), (0, 0, 0, 0)); B.paste(T, ((dg * S - w * S) // 2, (dg * S - h * S) // 2)); B = B.rotate(-angle, Image.BICUBIC); a = np.array(B).astype(np.float32).reshape(dg, S, dg, S, 4)
    al = a[..., 3:].mean((1, 3)) / 255; col = (a[..., :3] * a[..., 3:]).mean((1, 3)) / np.maximum(a[..., 3:].mean((1, 3)), 1e-3)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; X, Y = cx - dg // 2, cy - dg // 2; H, W = im.shape[:2]; ax, ay = max(0, -X), max(0, -Y); bx, by = min(dg, W - X), min(dg, H - Y); R = im[Y + ay:Y + by, X + ax:X + bx, :3].astype(np.float32); al, col = al[ay:by, ax:bx], col[ay:by, ax:bx]
    L = lum(cv2.GaussianBlur(R, (0, 0), 9)); L = 1 + shade * np.clip(L / (np.median(L) + 1e-3) - 1, -.6, .6); rs = np.random.default_rng(3); g = 1 + weave * cv2.GaussianBlur(rs.standard_normal(L.shape).astype(np.float32), (0, 0), .7) * 1.6
    im[Y + ay:Y + by, X + ax:X + bx, :3] = np.clip(R * (1 - al) + col * L[..., None] * g[..., None] * al + .5, 0, 255).astype(np.uint8)

def plain(im, box, far=95):
    """embossed lettering on a plain light ground gets the colour of the ground; darker lines around it stay"""
    x0, y0, x1, y1 = px(im, box); r = im[y0:y1, x0:x1, :3]; L = lum(r.astype(np.float32)); g = np.median(r[L > np.percentile(L, 75)], 0); r[np.abs(r.astype(int) - g).max(-1) < far] = np.round(g).astype(np.uint8)
def unshade(im, box, f, blur=1.2):
    """painted shadow that darkens a box to the share f"""
    m = np.zeros(im.shape[:2], np.float32); x0, y0, x1, y1 = px(im, box); m[y0:y1, x0:x1] = 1; m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]; im[..., :3] = np.clip(im[..., :3] * (1 + (1 / f - 1) * m) + .5, 0, 255).astype(np.uint8)
def sole_label(im): plain(im, (.255, .780, .285, .812)); plain(im, (.715, .780, .745, .812))

# ------------------------------------------------------------------ per avatar.  maps: material -> uint8 image; isl(letters or numbers) -> soft mask of the body map
def male_adult_17(maps, isl): wipe(maps['m022_body'], (.519, .494, .563, .521), bright=52, grow=7)
def female_adult_08(maps, isl): im = maps['f008_body']; heal(im, (.42, .465, .575, .625), (.42, .07, .575, .23)); wipe(im, (.522, .818, .5375, .846), bright=34, grow=5)
def female_adult_17(maps, isl): im = maps['f006_body']; wipe(im, (.5295, .5625, .557, .5745), 6, 7); wipe(im, (.574, .763, .612, .784), 7, 7)
def female_adult_04(maps, isl): wipe(maps['f004_body'], (.866, .618, .897, .634), 12, 7)
def male_adult_04(maps, isl):
    im = maps['m006_body']; x0, y0, x1, y1 = px(im, (.45, .46, .55, .56)); r = im[y0:y1, x0:x1, :3].astype(np.float32); pink = (r[..., 0] > r[..., 1] + 22) & (r[..., 2] > r[..., 1] + 12); cyan = (r[..., 2] > r[..., 0] + 60)
    L = lum(r); t = np.median(r[cyan], 0) * np.power(L / np.median(L[pink]), .7)[..., None]; w = cv2.GaussianBlur(cv2.dilate(pink.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.2)[..., None]
    im[y0:y1, x0:x1, :3] = np.clip(r * (1 - w) + t * w, 0, 255).astype(np.uint8); m = np.zeros(im.shape[:2], np.uint8); e = cv2.morphologyEx(pink.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((9, 9), np.uint8)); m[y0:y1, x0:x1] = e; wipe(im, (.45, .46, .55, .56), mask=m); wipe(im, (.095, .036, .1175, .0475), 6, 7)
def male_adult_06(maps, isl): wipe(maps['m011_body'], (.596, .803, .622, .831), 30, 7)
def male_adult_09(maps, isl):
    im = maps['m017_body']; heal(im, (.054, .084, .1185, .129), (.17, .20, .2345, .245)); heal(im, (.8835, .086, .9435, .137), (.765, .20, .825, .251)); heal(im, (.405, .525, .625, .70), (.405, .13, .625, .305)); heal(im, (.525, .775, .625, .832), (.40, .775, .50, .832)); wipe(im, (.085, .735, .13, .835), 24, 11, k=151); sole_label(im)
def male_adult_11(maps, isl):
    im = maps['m001_body']; heal(im, (.058, .058, .1185, .110), (.20, .20, .2605, .252), .25); heal(im, (.8815, .058, .942, .110), (.7395, .20, .80, .252), .25)
def male_adult_12(maps, isl):
    im = maps['m007_body'];  heal(im, (.074, .056, .122, .108), (.075, .16, .123, .212), .25); heal(im, (.878, .056, .926, .108), (.877, .16, .925, .212), .25); heal(im, (.914, .067, .9505, .106), (.879, .067, .9155, .106), .2)
def female_adult_01(maps, isl): im = maps['f001_body']; heal(im, (.083, .632, .125, .672), (.10, .70, .142, .74), .3); heal(im, (.875, .632, .917, .672), (.858, .70, .90, .74), .3)
def male_adult_16(maps, isl):
    im = maps['m019_body']; heal(im, (.067, .068, .1235, .108), (.067, .150, .1235, .190)); heal(im, (.887, .070, .944, .109), (.887, .150, .944, .189)); heal(im, (.486, .417, .515, .447), (.44, .385, .469, .415)); heal(im, (.415, .515, .59, .74), (.415, .13, .59, .355)); plain(im, (.250, .775, .292, .812), 60); plain(im, (.708, .775, .750, .812), 60); wipe(im, (.315, .895, .345, .94), 40, 9); wipe(im, (.655, .895, .685, .94), 40, 9)
def male_adult_08(maps, isl): im = maps['m014_body']; wipe(im, (.0815, .010, .108, .028), 5, 7); heal(im, (.068, .072, .129, .111), (.068, .155, .129, .194)); heal(im, (.8835, .073, .9425, .115), (.8835, .155, .9425, .197))
def male_adult_14(maps, isl): wipe(maps['m012_body'], (.073, .0145, .1005, .0245), 9, 3)
def male_adult_18(maps, isl): im = maps['m023_body']; sole_label(im); wipe(im, (.0885, .0405, .1135, .0505), 8, 3); patch(im, (.266, .948, .322, 1.0), (40, 40, 37), shade=.2, round_=0); patch(im, (.678, .948, .734, 1.0), (40, 40, 37), shade=.2, round_=0)
def construction_male_07(maps, isl):
    im = maps['m107_body']; wipe(im, (.838, .124, .856, .15), whole=True); h, w = im.shape[:2]; c = im[..., :3].astype(int)                       # tag, lettering on the boots, shadow of the loose strap
    yellow = (c[..., 0] - c[..., 2] > 34) & (np.abs(c[..., 0] - c[..., 1]) < 60); yellow[:int(.90 * h)] = False; yellow = cv2.dilate(yellow.astype(np.uint8), np.ones((9, 9), np.uint8)); [wipe(im, b, mask=yellow) for b in ((.24, .93, .39, .995), (.61, .93, .76, .995))]
    unshade(im, (.4463, .5862, .4879, .5947), .51); unshade(im, (.5361, .5852, .5640, .5966), .44)

def police_male_07(maps, isl):
    im = maps['m176_body']; recolour(im, isl('T'), (142, 172, 210), .85)
    patch(im, (.449, .268, .557, .314), (20, 24, 44), POLICE, angle=180, border=(70, 78, 104), size=.70); patch(im, (.513, .565, .573, .595), (20, 24, 44), POLICE, border=(70, 78, 104), size=.72)
    recolour(im, isl([19, 20, 25]), (26, 32, 58), .7); patch(im, (.182, .012, .212, .052), (176, 142, 66), None, ellipse=True, border=(28, 26, 24), shade=.2)
def police_male_01(maps, isl):
    im = maps['m220_body']
    heal(im, (.104, .485, .188, .562), (.104, .585, .188, .662)); heal(im, (.806, .480, .890, .572), (.806, .590, .890, .682))
    recolour(im, isl('T'), (144, 175, 212), .9); recolour(im, isl('B'), (30, 37, 60), .85)
    navy = (24, 31, 58); rim = (120, 132, 160)
    patch(im, (.121, .500, .170, .552), navy, border=rim, round_=.2); patch(im, (.823, .498, .872, .550), navy, border=rim, round_=.2)
    patch(im, (.388, .362, .444, .396), navy, border=rim, round_=.1); patch(im, (.555, .362, .611, .396), navy, border=rim, round_=.1)
    h = maps['m220_head']; recolour(h, isl('H', 'm220_head'), (28, 35, 60), .85)
def medical_male_02(maps, isl):
    im = maps['m154_body']; c = cv2.GaussianBlur(im[..., :3], (0, 0), 1.2).astype(int); mx, mn = c.max(-1), c.min(-1); jacket, legs = isl('T') > .5, isl('B') > .5
    patch(im, (.392, .283, .605, .340), (212, 214, 216), shade=.5); heal(im, (.546, .482, .608, .545), (.392, .482, .454, .545), flip=True); heal(im, (.814, .500, .892, .600), (.108, .500, .186, .600), flip=True)
    c = cv2.GaussianBlur(im[..., :3], (0, 0), 1.2).astype(int); mx, mn = c.max(-1), c.min(-1); sat = (mx - mn) > 42; stripe = (~sat) & (mn > 105); dark = (~sat) & (mn <= 105)
    recolour(im, soft(jacket & stripe), (255, 122, 24), .9); recolour(im, soft(jacket & sat), (214, 217, 221), .42); recolour(im, soft(jacket & dark), (250, 116, 26), .55)
    recolour(im, soft(legs & ~stripe), (34, 40, 56), .8)
    patch(im, (.405, .290, .592, .333), (236, 238, 240), MEDIC, fg=(214, 84, 14), angle=180, size=.72, shade=.4)
def police_female_01(maps, isl):
    im = maps['m157_body']; g = (31, 32, 34)
    patch(im, (.432, .420, .520, .470), g, shade=.8, angle=4); patch(im, (.108, .515, .185, .555), g, shade=.8); patch(im, (.822, .515, .892, .555), g, shade=.8)
    patch(im, (.434, .424, .518, .464), (18, 19, 22), POLICE, angle=4, size=.74, border=(60, 62, 66)); patch(im, (.112, .517, .182, .551), (18, 19, 22), POLICE, size=.74, border=(60, 62, 66)); patch(im, (.824, .517, .890, .551), (18, 19, 22), POLICE, size=.74, border=(60, 62, 66))
    b = (.482, .868, .602, .938); patch(im, b, (27, 28, 30), shade=.2, angle=97, round_=.05); patch(im, b, None, POLICE, fg=(214, 217, 222), angle=97, size=.86)       # plate on the back
FIX = {k: v for k, v in list(globals().items()) if k.split('_')[-1].isdigit() and callable(v)}
