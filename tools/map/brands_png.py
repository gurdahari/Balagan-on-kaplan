#!/usr/bin/env python3
"""Pictures of the marks: every logos/*.svg and logos/src/*.(svg|png|jpg) -> logos/png/<id>.png (own colours, 320 px wide) and <id>.w.png (one colour, white); with a second folder also large ones for the atlas.
usage: brands_png.py [folder for the large ones] [id ...]     needs resvg_py, pillow, numpy"""
import glob, io, os, re, sys
import numpy as np, resvg_py
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logos/'); BIG = 1100
FIELD = set('cafecafe lehamim shilav steimatzky holmesplace mobicell superpharm superpharm.s pelephone sunglasshut swarovski victoriassecret celio hasbro illy milka twix bounty budweiser tictac nescafe jackdaniels tommy loccitane leumi levis tenbis dan xiaomi ikea amex lego kfc.s toblerone snickers smirnoff kitkat elite prigat osem danone haribo doritos pepsi pizzahut converse cibus bathbodyworks cinnabon lime lime.s paz meieden tapuchips telma elitecoffee elitearak maccabeer goldstar goldstarhe hot bamba bissli xl lotto'.split())      # marks with their own field: in the white version the white parts become holes
def sources():
    r = {}
    for f in sorted(glob.glob(D+'src/*'))+sorted(glob.glob(D+'*.svg')): r[os.path.splitext(os.path.basename(f))[0]] = f
    return r
def load(f, w=BIG):
    if f.endswith('.svg'):
        s = re.sub(r'<\?xml.*?\?>|<!DOCTYPE.*?>', '', open(f, encoding='utf8').read(), flags=re.S); t = re.search(r'<svg[^>]*>', s)[0]
        if 'viewBox' in t: s = s.replace(t, re.sub(r'\s(width|height)="[^"]*"', '', t), 1)      # sizes in mm or per cent are not understood
        im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=w))))
    else: im = Image.open(f)
    return im.convert('RGBA')
def trim(im): a = np.asarray(im)[..., 3] > 20; y, x = np.where(a.any(1))[0], np.where(a.any(0))[0]; return im.crop((x[0], y[0], x[-1]+1, y[-1]+1))
def unground(im, t=26):
    """a picture without transparency: its even ground (colour of the corner) becomes transparent"""
    a = np.asarray(im).astype(np.float32).copy()
    if a[..., 3].min() < 250: return im
    g = a[2, 2, :3]; d = np.abs(a[..., :3]-g).max(-1); k = np.clip((d-6)/(t+40), 0, 1); a[..., :3] = np.where(k[..., None] > .02, (a[..., :3]-g*(1-k[..., None]))/np.maximum(k[..., None], .02), a[..., :3]).clip(0, 255); a[..., 3] = k*255; return Image.fromarray(a.astype(np.uint8), 'RGBA')
def white(im, id):
    a = np.asarray(im).copy()
    if id in FIELD: lum = a[..., :3].min(-1).astype(np.float32); a[..., 3] = (a[..., 3]*np.clip((235-lum)/60, 0, 1)).astype(np.uint8)
    a[..., :3] = 255; return Image.fromarray(a, 'RGBA')
if __name__ == '__main__':
    big = sys.argv[1] if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]) else None; only = sys.argv[2 if big else 1:]; os.makedirs(D+'png', exist_ok=True); n = 0
    for id, f in sources().items():
        if only and id not in only: continue
        im = trim(unground(load(f))); w = im
        for q, s in ((im, id), (white(im, id), id+'.w')):
            if big: q.save(f'{big}/{s}.png')
            h = min(320, round(320*q.height/q.width)); w = max(1, round(h*q.width/q.height)); q.resize((w, h), Image.LANCZOS).quantize(16 if s.endswith('.w') else 80, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(f'{D}png/{s}.png', optimize=True)
        n += 1
    print(n, 'marks')
