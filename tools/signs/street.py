#!/usr/bin/env python3
"""Sheets of the logos of the streets, one per quarter of the city: only the logos of the shops that stand there, loaded when one comes near.
usage: street.py <folder with the pictures> <folder for finished marks> [--px 12800] [--look sheet.jpg]        run with python -I
  reads tools/signs/logos.tsv (state logo, kind not photo; a chain with a mark in tools/map/brands.tsv is left out) and the businesses in game/assets/city/q/b*.pack.json
  writes game/assets/tex/q/<i>_<j>.webp and into game/assets/tex/logos.json: sheets["<i>_<j>"] and names { spelling as in game/data/brands.js: key }. Run it again after every map build and after new rows in logos.tsv."""
import csv, glob, json, os, re, sys, unicodedata
from concurrent.futures import ProcessPoolExecutor
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from PIL import Image
from mark import cell, PAD
from sheet import work, pack
G = os.path.join(D, '../../game/assets/'); PX = 12800
def norm(s):
    """norm() of game/data/brands.js"""
    s = unicodedata.normalize('NFD', (s or '').lower()); s = re.sub('[\u0300-\u036f\u0591-\u05c7]', '', s); s = re.sub("['\"\u05f3\u05f4`\u2019\u2018.]", '', s); return re.sub('[^0-9a-z\u05d0-\u05ea]+', ' ', s).strip()
def one(q):
    """one picture -> finished mark, kept in the work folder until the picture or the size changes"""
    key, src, field, out, px = q; o = f'{out}/{key}'
    try:
        if os.path.exists(o+'.json') and os.path.getmtime(o+'.json') > os.path.getmtime(src):
            j = json.load(open(o+'.json'))
            if j['px'] == px and j['field'] == field: return key, j['i']
        r = work(src, field)
        if r is None: return key, None
        a, g, ink, fl = r; im = Image.fromarray(a.round().astype(np.uint8), 'RGBA'); k = im.width/im.height; w = min(320, max(24, (px*k)**.5), 150*k, im.width*1.6); c = cell(im, max(12, round(w))); c.save(o+'.png'); m = np.asarray(c)[PAD:-PAD, PAD:-PAD, 3]
        i = [g, ink, fl, int(round(float((m > 127).mean())*100))]; json.dump(dict(px=px, field=field, i=i), open(o+'.json', 'w')); return key, i
    except Exception as e: return key, str(e)[:80]
def main():
    A = sys.argv[1:]; opt = lambda k, d=None: A[A.index(k)+1] if k in A else d; src, out = A[0], A[1]; px = int(opt('--px', PX)); os.makedirs(out, exist_ok=True); F = {}
    for f in glob.glob(src+'/*'): F[os.path.splitext(os.path.basename(f))[0]] = f
    R = {}; names = {}; no = []
    for r in csv.DictReader(open(D+'/logos.tsv', encoding='utf8'), delimiter='\t'):
        if r['state'] != 'logo' or r['kind'] == 'photo' or r.get('mark'): continue
        f = F.get(r.get('file') or r['key'])
        if not f: no.append(r['key']); continue
        R[r['key']] = (f, r['kind'] == 'field')
        for s in (r['he']+';'+r['en']).split(';'):
            if norm(s): names.setdefault(norm(s), r['key'])
    with ProcessPoolExecutor(3) as X: I = dict(X.map(one, [(k, f, fl, out, px) for k, (f, fl) in sorted(R.items())], chunksize=4))
    bad = {k:v for k, v in I.items() if not isinstance(v, list)}; I = {k:v for k, v in I.items() if isinstance(v, list)}
    Q = {}; n = 0; hit = 0; plain = []
    for p in glob.glob(G+'city/q/b*.pack.json'):
        for q, v in json.load(open(p, encoding='utf8')).items():
            for b in v['meta'].get('biz') or []:
                n += 1; k = names.get(norm(b[4])) or names.get(norm(b[5]))
                if k in I: Q.setdefault(q, set()).add(k); hit += 1
    J = json.load(open(G+'tex/logos.json')); J['sheets'] = {k:v for k, v in J['sheets'].items() if not re.fullmatch(r'-?\d+_-?\d+', k)}; used = set().union(*Q.values()) if Q else set(); J['names'] = {k:v for k, v in sorted(names.items()) if v in used}; os.makedirs(G+'tex/q', exist_ok=True); size = 0; keep = set()
    for q, K in sorted(Q.items()):
        C = [(k, Image.open(f'{out}/{k}.png')) for k in sorted(K)]; area = sum(c.width*c.height for _, c in C); W = 512 if area < 180_000 else 1024 if area < 900_000 else 2048; W = max(W, *(c.width for _, c in C)); P, H = pack(C, W); H = (H+7)//8*8; S = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cells = {}
        for k, c in C: x, y = P[k]; S.paste(c, (x, y)); cells[k] = [x+PAD, y+PAD, c.width-2*PAD, c.height-2*PAD, *I[k]]
        f = f'{G}tex/q/{q}.webp'; S.save(f, 'WEBP', quality=88, method=6, exact=True, alpha_quality=95); size += os.path.getsize(f); keep.add(os.path.basename(f)); J['sheets'][q] = {'w':W, 'h':H, 'cells':cells}
    for f in glob.glob(G+'tex/q/*.webp'):
        if os.path.basename(f) not in keep: os.remove(f)
    json.dump(J, open(G+'tex/logos.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(R)} logos, {len(used)} of them stand in the city; {hit} of {n} businesses carry one; {len(Q)} sheets, {size/1e6:.2f} MB; no picture: {no[:12]}; not readable: {bad}')
    if opt('--look'):
        from PIL import ImageDraw
        L = sorted(I); c0 = 12; cw, ch = 170, 74; o = Image.new('RGB', (c0*cw, ((len(L)-1)//c0+1)*ch), (90, 92, 96)); d = ImageDraw.Draw(o)
        for i, k in enumerate(L):
            m = np.asarray(Image.open(f'{out}/{k}.png')).astype(np.float32)[PAD:-PAD, PAD:-PAD]; al = np.clip((m[..., 3:]/255-.5)*6+.5, 0, 1); g = np.array([int(I[k][0][j:j+2], 16) for j in (1, 3, 5)], np.float32); r = Image.fromarray((m[..., :3]*al+g*(1-al)).astype(np.uint8)); s = min((cw-20)/r.width, (ch-(14 if I[k][2] else 30))/r.height); r = r.resize((max(1, round(r.width*s)), max(1, round(r.height*s))), Image.LANCZOS); X, Y = i%c0*cw, i//c0*ch
            d.rectangle((X+4, Y+4, X+cw-4, Y+ch-10), fill=I[k][0]); o.paste(r, (X+(cw-r.width)//2, Y+4+(ch-14-r.height)//2)); d.text((X+6, Y+ch-11), k, fill=(255, 255, 255))
        o.save(opt('--look'), quality=86)
if __name__ == '__main__': main()
