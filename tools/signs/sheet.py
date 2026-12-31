#!/usr/bin/env python3
"""Sheets of the real logos of shops: a folder of pictures (whatever the shop shows on its own page) -> game/assets/tex/logos_<name>.webp and its cells in game/assets/tex/logos.json.
usage: sheet.py <name> <folder> [--drop id,id] [--field id,id] [--pre c] [--px 15000] [--look sheet.jpg]        run with python -I: the pictures come from outside
  id = name of the file without its ending (with --pre in front). A mark on an even ground is cut out, the ground becomes the colour of the board; a picture without an even ground stays whole ("field").
  logos.json: { pad, sheets:{ <name>:{ w, h, cells:{ <id>:[x, y, w, h, ground, ink, field, cover] } } } }; alpha of the sheet = distance to the edge as in mark.py; cover = how much of its rectangle the mark fills, in per cent (below 50 its shape alone is readable: white on glass)"""
import glob, json, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
BANNED = {'62076', '80200', '62085', '69706', '62043'}      # numbers in the list of Dizengoff Center that never come into the game: shops for adults, the hemp leaf of a tobacco shop, the lottery
from PIL import Image
from mark import cell, PAD
G = os.path.join(D, '../../game/assets/tex/'); Image.MAX_IMAGE_PIXELS = 60_000_000
hexa = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in np.clip(np.round(c), 0, 255))
def lum(a): return a[..., 0]*.299+a[..., 1]*.587+a[..., 2]*.114
def box(a, t=40):
    """edges of what is not empty: x0 y0 x1 y1"""
    m = a[..., 3] > t; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]; return (xs[0], ys[0], xs[-1]+1, ys[-1]+1) if len(xs) else None
def clean(a):
    """specks and lines along the edge are no part of a mark: they go, so that it fills its board"""
    from scipy import ndimage as nd
    m = a[..., 3] > 60; L, n = nd.label(nd.binary_dilation(m, iterations=max(1, round(max(m.shape)*.006))))
    if n < 2: return a
    h, w = m.shape; S = nd.sum(m, L, range(1, n+1)); top = S.max(); bad = np.zeros(n+1, bool)
    for i, o in enumerate(nd.find_objects(L), 1):
        y, x = o; H, W = y.stop-y.start, x.stop-x.start; edge = x.start < w*.06 or x.stop > w*.94 or y.start < h*.06 or y.stop > h*.94
        bad[i] = S[i-1] < max(6, top*.0015) and S[i-1] < h*w*.0004 or edge and (H > h*.93 and W < w*.035 or W > w*.93 and H < h*.035)
    if bad[1:].all(): return a
    a[..., 3] = np.where(bad[L], 0, a[..., 3]); return a
def ring(a, f=.0):
    """pixels of the frame of a picture, f = how far inside"""
    h, w = a.shape[:2]; x, y = int(w*f), int(h*f); b = a[y:h-y, x:w-x]; return np.concatenate([b[0], b[-1], b[:, 0], b[:, -1]])[:, :3]
def even(a, f, t):
    r = ring(a, f); g = np.median(r, 0); return g, float((np.abs(r-g).max(1) < t).mean())
def read(path):
    im = Image.open(path); im.seek(0) if getattr(im, 'n_frames', 1) > 1 else None; im = im.convert('RGBA'); k = 1400/max(im.size)
    if k < 1: im = im.resize((round(im.width*k), round(im.height*k)), Image.LANCZOS)
    return im
def work(path, field=False):
    """picture -> (RGBA of the mark, ground, ink, field)"""
    im = read(path); a = np.asarray(im).astype(np.float32).copy()
    if (a[..., 3] < 200).mean() > .02 and not field:                                                         # transparent already
        b = box(a); a = a[b[1]:b[3], b[0]:b[2]]; k = a[..., 3] > 128; solid = float(k.mean())
        if solid > .93: return work_even(a, field)
        l = lum(a[k]); light, white, dark = (float(q.mean()) for q in (l > 205, l > 232, l < 70)); return a, '#141416' if light > .5 or white > .05 and dark < .10 else '#ffffff', hexa(np.median(a[k][:, :3], 0)), 0
    a[..., 3] = 255; return work_even(a, field)
def work_even(a, field):
    a[..., :3] = a[..., :3]*(a[..., 3:]/255)+255*(1-a[..., 3:]/255); a[..., 3] = 255
    for f in (0, .015, .03, .05):                                                                            # a thin frame round the picture goes
        g, s = even(a, f, 20)
        if s > .90: break
    else: field = True
    if field: g, _ = even(a, 0, 20); return a, hexa(g), '#ffffff' if lum(g) < 140 else '#111111', 1
    h, w = a.shape[:2]; x, y = int(np.ceil(w*f)), int(np.ceil(h*f)); a = a[y:h-y, x:w-x].copy() if f else a.copy()
    d = np.abs(a[..., :3]-g).max(-1); k = np.clip((d-10)/70, 0, 1); far = np.percentile(d[d > 60], 50) if (d > 60).sum() > 30 else 90; k = np.clip((d-8)/max(30, min(far*.75, 110)), 0, 1)
    a[..., :3] = np.where(k[..., None] > .02, (a[..., :3]-g*(1-k[..., None]))/np.maximum(k[..., None], .02), a[..., :3]).clip(0, 255); a[..., 3] = k*255; a = clean(a); b = box(a, 60)
    if b is None: return None
    m = max(1, int(.004*max(a.shape[:2]))); b = (max(0, b[0]-m), max(0, b[1]-m), b[2]+m, b[3]+m); a = a[b[1]:b[3], b[0]:b[2]]; q = a[..., 3] > 150; return a, hexa(g), hexa(np.median(a[q][:, :3], 0)) if q.any() else '#111111', 0
def pack(L, W):
    """shelves: [(id, picture)] -> places, height"""
    L = sorted(L, key=lambda q: -q[1].height); x = y = 0; sh = 0; o = {}
    for id, im in L:
        if x+im.width > W: x = 0; y += sh; sh = 0
        o[id] = (x, y); x += im.width; sh = max(sh, im.height)
    return o, y+sh
def main():
    A = sys.argv[1:]; opt = lambda k, d=None: A[A.index(k)+1] if k in A else d; name, src = A[0], A[1]; drop, field = set((opt('--drop') or '').split(',')), set((opt('--field') or '').split(',')); pre, px = opt('--pre', ''), float(opt('--px', 15000)); C, info, bad = [], {}, []
    for f in sorted(glob.glob(os.path.join(src, '*'))):
        i = os.path.splitext(os.path.basename(f))[0]
        if i in drop or i in BANNED or f.endswith(('.tsv', '.json', '.txt')): continue
        try:
            r = work(f, i in field)
            if r is None: bad.append((i, 'empty')); continue
            a, g, ink, fl = r; im = Image.fromarray(a.round().astype(np.uint8), 'RGBA'); q = im.width/im.height; w = min(320, max(24, (px*q)**.5)); w = min(w, 150*q, im.width*1.6); c = cell(im, max(12, round(w))); C.append((pre+i, c)); info[pre+i] = (g, ink, fl)
        except Exception as e: bad.append((i, str(e)[:60]))
    W = 2048; P, H = pack(C, W); H = (H+7)//8*8
    if H <= 1024 and W == 2048 and sum(c.width*c.height for _, c in C) < 900_000: W = 1024; P, H = pack(C, W); H = (H+7)//8*8
    S = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cells = {}
    for i, c in C: x, y = P[i]; S.paste(c, (x, y)); g, ink, fl = info[i]; m = np.asarray(c)[PAD:-PAD, PAD:-PAD, 3]; cells[i] = [x+PAD, y+PAD, c.width-2*PAD, c.height-2*PAD, g, ink, fl, int(round(float((m > 127).mean())*100))]
    S.save(f'{G}logos_{name}.webp', 'WEBP', quality=90, method=6, exact=True, alpha_quality=100); p = G+'logos.json'; J = json.load(open(p)) if os.path.exists(p) else {'pad':PAD, 'sheets':{}}
    J['sheets'][name] = {'w':W, 'h':H, 'cells':dict(sorted(cells.items()))}; json.dump(J, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(name, len(cells), 'marks,', sum(v[2] for v in info.values()), 'whole pictures,', f'{W}x{H},', os.path.getsize(f'{G}logos_{name}.webp')//1024, 'KB; without:', bad)
    if opt('--look'):                                                                                      # every logo on its board as the game shows it
        from PIL import ImageDraw
        n = 12; cw, ch = 170, 74; o = Image.new('RGB', (n*cw, ((len(C)-1)//n+1)*ch), (90, 92, 96)); d = ImageDraw.Draw(o); a = np.asarray(S).astype(np.float32)
        for k, (i, c) in enumerate(sorted(C)):
            x, y, w, h = cells[i][:4]; m = a[y:y+h, x:x+w]; al = np.clip((m[..., 3:]/255-.5)*6+.5, 0, 1); g = np.array([int(info[i][0][j:j+2], 16) for j in (1, 3, 5)], np.float32); r = Image.fromarray((m[..., :3]*al+g*(1-al)).astype(np.uint8)); s = min((cw-20)/w, (ch-(14 if info[i][2] else 30))/h); r = r.resize((max(1, round(w*s)), max(1, round(h*s))), Image.LANCZOS); X, Y = k%n*cw, k//n*ch
            d.rectangle((X+4, Y+4, X+cw-4, Y+ch-10), fill=info[i][0]); o.paste(r, (X+(cw-r.width)//2, Y+4+(ch-14-r.height)//2)); d.text((X+6, Y+ch-11), i, fill=(255, 255, 255))
        o.save(opt('--look'), quality=86)
if __name__ == '__main__': main()
