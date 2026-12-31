"""Cells of the brand atlas (game/assets/tex/brands.webp): colour as it is, alpha = distance to the edge of the mark, so that the outline stays sharp from two metres although the cell is small.
from mark import cell, save
  cell(big, w)     big = PIL picture RGBA, at least four times as wide as the cell; w = width of the mark in the atlas -> RGBA of (w+2*PAD) x (h+2*PAD), the mark sits PAD pixels from every side
  save(atlas, path)     WebP that keeps the colours under transparent places
alpha = .5 on the edge, 0 and 1 at PAD pixels outside and inside. brands.json: cells[id] = [x, y, w, h] of the mark itself without the margin, and "pad": PAD."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
PAD = 6
def trim(im, t=24):
    """cut away empty margins"""
    a = np.asarray(im.convert('RGBA'))[..., 3] > t; ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]; return im.crop((xs[0], ys[0], xs[-1]+1, ys[-1]+1))
def cell(big, w, h=None):
    big = trim(big.convert('RGBA')); h = h or max(1, round(w*big.height/big.width)); k = 4; W, H = w*k, h*k
    if big.size != (W, H): # colours premultiplied, or dark seams appear at the edge
        a = np.asarray(big, np.float32)/255; a[..., :3] *= a[..., 3:]; a = np.stack([np.asarray(Image.fromarray(a[..., i]).resize((W, H), Image.LANCZOS)) for i in range(4)], -1).clip(0, 1); a[..., :3] = (a[..., :3]/np.maximum(a[..., 3:], 1e-3)).clip(0, 1)
    else: a = np.asarray(big, np.float32)/255
    a = np.pad(a, ((PAD*k, PAD*k), (PAD*k, PAD*k), (0, 0))); m = a[..., 3] > .5
    d = nd.distance_transform_edt(m)-nd.distance_transform_edt(~m); d = np.where(m, d-.5, d+.5)/k                       # pixels of the cell, + inside
    ix = nd.distance_transform_edt(~(a[..., 3] > .9), return_distances=False, return_indices=True); c = a[..., :3][tuple(ix)]     # colour of the nearest full pixel goes outwards
    box = lambda q: q.reshape(q.shape[0]//k, k, q.shape[1]//k, k, *q.shape[2:]).mean((1, 3)); o = np.dstack([box(c), box((.5+d/(2*PAD)).clip(0, 1))]); return Image.fromarray((o*255+.5).astype(np.uint8), 'RGBA')
def save(im, path, q=92): im.save(path, 'WEBP', quality=q, method=6, exact=True, alpha_quality=100)
