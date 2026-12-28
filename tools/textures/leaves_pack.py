"""Pack the rendered plant cards into leaves.webp + leaves.json.

  python leaves_pack.py preview [names..]    cards over a neutral backdrop
  python leaves_pack.py pack
"""
import json, os, sys
sys.dont_write_bytecode = True
import numpy as np
from texlib import *
from plants import CARDS, ORDER, RECT

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex'))
GLOSS = dict(ficus_a=0.030, ficus_b=0.030, ficus_c=0.030, hibiscus=0.028, potted_ficus=0.045, strelitzia=0.022, palm_date=0.02, palm_fan=0.02)


def finish(name):
    """-> premultiplied linear colour, alpha at the final size"""
    z = np.load(f'{WORK}/leaf/{name}.npz')
    a = np.clip(z['a'].astype(np.float32), 0, 1)
    ia = 1 / np.maximum(a, 1e-3)[..., None]
    alb = z['alb'].astype(np.float32) * ia
    irr = z['irr'].astype(np.float32) * ia[..., 0]
    n = z['nrm'].astype(np.float32)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4)
    L = np.array([-0.30, 0.78, 0.55]) / np.linalg.norm([0.30, 0.78, 0.55])
    d = np.clip(n @ L.astype(np.float32), 0, 1)
    H = L + np.array([0, 0, 1.0])
    H /= np.linalg.norm(H)
    sp = np.clip(n @ H.astype(np.float32), 0, 1) ** 14
    ao = np.clip(irr / 1.12, 0, 1.15) ** 1.15
    c = alb * (ao * (0.80 + 0.34 * d))[..., None] + (GLOSS.get(name, 0.012) * sp * ao)[..., None] * np.array((0.95, 1.0, 1.0), np.float32)
    c = np.clip(c, 0, 1) * a[..., None]
    x, y, w, h = RECT[name]
    k = max(1, a.shape[0] // h)
    a, c = a[:h * k, :w * k], c[:h * k, :w * k]
    return down(c, k), down(a, k)


def bleed(c, a):
    """fill transparent texels with the colour of the nearest leaves (push-pull pyramid); returns straight colour"""
    lv = [(c, a)]
    while min(lv[-1][1].shape) > 1:
        c1, a1 = lv[-1]
        c2, a2 = down(c1, 2), down(a1, 2)
        k = np.minimum(1.0, 4 * a2) / np.maximum(a2, 1e-6)       # push: any coverage counts
        lv.append((c2 * k[..., None], a2 * k))
    c1, a1 = lv[-1]
    f = c1 / np.maximum(a1, 1e-6)[..., None]
    for c1, a1 in lv[-2::-1]:
        f = np.repeat(np.repeat(f, 2, 0), 2, 1)
        f = np.stack([blur(f[..., q], 0.7) for q in range(3)], -1) if min(a1.shape) > 8 else f
        f = c1 + f * (1 - a1)[..., None]
        f = np.where(a1[..., None] > 0.02, (c1 / np.maximum(a1, 1e-4)[..., None]) * np.clip(a1 * 4, 0, 1)[..., None] + f * (1 - np.clip(a1 * 4, 0, 1))[..., None], f)
    return f


def pack():
    R = 2048
    C = np.zeros((R, R, 3), np.float32)
    A = np.zeros((R, R), np.float32)
    js = []
    for i, name in enumerate(ORDER):
        x, y, w, h = RECT[name]
        c, a = finish(name)
        a[[0, -1]], a[:, [0, -1]] = 0, 0
        c = c * (a > 0)[..., None]
        C[y:y + h, x:x + w] = bleed(c, a)
        A[y:y + h, x:x + w] = a
        d = CARDS[name]
        sc = 1 + 8 / min(w, h)
        js.append(dict(i=i, name=name, kind=d['kind'], x=x, y=y, w=w, h=h, metres=[round(d['w'] * sc, 3), round(d['h'] * sc, 3)], anchor=d['anchor'], cover=round(float((a > 0.5).mean()), 2)))
    im = np.concatenate([enc_c(np.clip(C, 0, 1)), np.round(A * 255).astype(np.uint8)[..., None]], -1)
    os.makedirs(OUT, exist_ok=True)
    f = f'{OUT}/leaves.webp'
    Image.fromarray(im, 'RGBA').save(f + '.tmp', 'WEBP', quality=int(os.environ.get('QL', 90)), alpha_quality=int(os.environ.get('QA', 92)), method=6, exact=True)
    os.replace(f + '.tmp', f)
    with open(f'{OUT}/leaves.json', 'w') as o:
        o.write('[\n' + ',\n'.join(json.dumps(q) for q in js) + '\n]\n')
    print('leaves %.2f MB' % (os.path.getsize(f) / 1e6))


def preview(names):
    cells = []
    for q in names:
        c, a = finish(q)
        g = np.linspace(0, 1, a.shape[0])[:, None, None]
        bg = np.array((0.42, 0.52, 0.62)) * (1 - g) + np.array((0.50, 0.47, 0.42)) * g
        p = l2s(c * 2.3 + bg * (1 - a)[..., None])
        cells.append(np.clip(p, 0, 1).astype(np.float32))
    H = 512
    cols = [np.pad(p, ((0, H - p.shape[0]), (0, 6), (0, 0)), constant_values=1) for p in cells]
    rows, cur, wd = [], [], 0
    for p in cols:
        if wd + p.shape[1] > 1600 and cur:
            rows.append(cur)
            cur, wd = [], 0
        cur.append(p)
        wd += p.shape[1]
    rows.append(cur)
    mw = max(sum(p.shape[1] for p in q) for q in rows)
    im = [np.pad(np.concatenate(q, 1), ((0, 6), (0, mw - sum(p.shape[1] for p in q)), (0, 0)), constant_values=1) for q in rows]
    save_png(f'{WORK}/prev/leaves.png', np.concatenate(im, 0))


if __name__ == '__main__':
    a = sys.argv[2:]
    if sys.argv[1] == 'pack':
        pack()
    else:
        preview(a or [q for q in ORDER if os.path.exists(f'{WORK}/leaf/{q}.npz')])
