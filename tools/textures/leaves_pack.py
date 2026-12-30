"""Pack the rendered foliage pictures: leaves.webp (colour + cut-out), leaves_n.webp (leaf normals + rank in the light), leaves.json (where each picture lies).

  python leaves_pack.py preview OUT.png [names..]    pictures over a sky-coloured backdrop
  python leaves_pack.py
"""
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from texlib import *
from plants import CARDS

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')
OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex'))
R = 2048


def fit(q, w, h):
    from PIL import Image
    g = lambda c: np.asarray(Image.fromarray(c.astype(np.float32)).resize((w, h), Image.BOX))
    return g(q) if q.ndim == 2 else np.stack([g(q[..., i]) for i in range(q.shape[2])], -1)


def finish(name):
    """-> linear colour * alpha, alpha, normal * alpha, rank * alpha at the final size. Rank: 0 = the leaf lies deepest in the shade of the others, 1 = on top;
    evenly spread, so the game can put any share of the leaves into the sun"""
    z = np.load(f'{WORK}/leaf/{name}.npz')
    c = CARDS[name]
    w, h = c['px'] if isinstance(c['px'], tuple) else (c['px'], c['px'])
    a = np.clip(z['a'].astype(np.float32), 0, 1)
    ia = 1 / np.maximum(a, 1e-3)[..., None]
    alb = z['alb'].astype(np.float32) * ia
    irr = np.clip(z['irr'].astype(np.float32) * ia[..., 0], 0, 1.6)
    n = z['nrm'].astype(np.float32)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4)
    n *= np.sign(n[..., 2:3] + 1e-6)                                      # the side one sees
    ao = np.clip(irr / 1.15, 0, 1.05) ** 1.1
    rank = np.zeros_like(a)
    m = a > .5
    if m.any():
        q = blur(irr, 1.5)[m] + np.random.default_rng(3).normal(0, 1e-4, int(m.sum()))
        rank[m] = np.argsort(np.argsort(q)) / max(q.size - 1, 1)
    f = lambda q: fit(q, w, h)
    return f(toned(name, alb, a) * (.55 + .45 * ao[..., None]) * a[..., None]), f(a), f(n * a[..., None]), f(rank * a)


# what leaves really reflect, linear (dusty olive green, as measured in street photos: green/red 1.2-1.35, green/blue 1.8-2.4); blossoms keep their colour
LEAF = dict(ficus=(.060, .079, .034), citrus=(.058, .079, .030), sissoo=(.080, .104, .045), tipuana=(.080, .103, .044), jacaranda=(.072, .095, .043), poinciana=(.076, .099, .041), bauhinia=(.080, .102, .051),
            brachy=(.066, .089, .037), eucalypt=(.108, .121, .082), pine=(.060, .073, .038), cypress=(.040, .053, .027), olive=(.100, .115, .078), oleander=(.082, .101, .056), hibiscus=(.068, .092, .036),
            bougain=(.072, .094, .042), palm=(.095, .115, .060), grass=(.100, .125, .046), weeds=(.092, .115, .046), bed=(.066, .092, .036))


def toned(n, c, a):
    """moves the mean leaf colour to the measured one, keeps the differences between leaves"""
    k = LEAF.get(n.split('_')[0])
    if k is None:
        return c * .74
    if n == 'palm_date':
        k = (.104, .120, .078)
    r, g, b = [c[..., q] for q in range(3)]
    leaf = np.clip((g - np.maximum(r * .93, b * 1.02)) / np.maximum(g, 1e-4) * 9, 0, 1)
    m = [(c[..., q] * leaf * a).sum() / max((leaf * a).sum(), 1e-6) for q in range(3)]
    t = c * (np.array(k) / m)
    y = t @ np.array([.2126, .7152, .0722])
    t = y[..., None] * np.array(k) / (np.array(k) @ np.array([.2126, .7152, .0722])) * .45 + t * .55      # leaves differ in brightness more than in hue
    return t * leaf[..., None] + c * (1 - leaf)[..., None] * .80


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
        q = np.clip(a1 * 4, 0, 1)[..., None]
        f = (c1 / np.maximum(a1, 1e-4)[..., None]) * q + f * (1 - q)
    return f


def layout():
    """places the pictures in columns of a square: largest first, on a grid of 16 px"""
    G = R // 16
    used = np.zeros((G, G), bool)
    out = {}
    sz = {n: (c['px'] if isinstance(c['px'], tuple) else (c['px'], c['px'])) for n, c in CARDS.items()}
    for n in sorted(sz, key=lambda n: (-sz[n][1], -sz[n][0], n)):
        w, h = [q // 16 for q in sz[n]]
        free = np.cumsum(np.cumsum(np.pad(used, ((1, 0), (1, 0))).astype(int), 0), 1)
        s = free[h:, w:] - free[:-h, w:] - free[h:, :-w] + free[:-h, :-w]
        if w * 16 == 320:
            s[:, 61:] = 1                                                    # four columns of the large ones, three of the 256 beside them: 4 x 320 + 3 x 256 = 2048
        ys, xs = np.nonzero(s == 0)
        if not len(ys):
            raise SystemExit(f'no room for {n}, {int((~used).sum())} of {G * G} cells free')
        i = np.lexsort((xs, ys))[0]
        used[ys[i]:ys[i] + h, xs[i]:xs[i] + w] = True
        out[n] = (int(xs[i]) * 16, int(ys[i]) * 16, w * 16, h * 16)
    print(f'atlas {used.mean() * 100:.0f} % used')
    return out


def pack():
    from PIL import Image
    L = layout()
    C, A, N, S = np.zeros((R, R, 3), np.float32), np.zeros((R, R), np.float32), np.zeros((R, R, 3), np.float32), np.zeros((R, R), np.float32)
    js = []
    for n, (x, y, w, h) in L.items():
        c, a, nn, s = finish(n)
        C[y:y + h, x:x + w], A[y:y + h, x:x + w], N[y:y + h, x:x + w], S[y:y + h, x:x + w] = c, a, nn, s
        m = c.sum((0, 1)) / max(a.sum(), 1)
        js.append(dict(name=n, x=x, y=y, w=w, h=h, metres=[round(CARDS[n]['w'], 3), round(CARDS[n]['h'], 3)], cover=round(float((a > .45).mean()), 3), col=[round(float(q), 4) for q in m]))
    c = bleed(C, A)
    a8 = np.round(np.clip(A, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(np.dstack([enc_c(np.clip(c, 0, 1)), a8]), 'RGBA')
    im.save(f'{OUT}/leaves.webp', quality=82, method=6, exact=True, alpha_quality=80)
    q = down(np.dstack([N * .5 + .5 * A[..., None], S]), 2)
    a2 = down(A, 2)
    f = bleed(q[..., [0, 3, 1]], a2)                                        # red: normal to the right, green: rank, blue: normal upwards
    Image.fromarray(np.round(np.clip(f, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/leaves_n.webp', quality=90, method=6, use_sharp_yuv=True)
    with open(f'{OUT}/leaves.json', 'w') as o:
        o.write('[\n' + ',\n'.join(json.dumps(q) for q in js) + '\n]\n')
    for f in ('leaves.webp', 'leaves_n.webp'):
        print(f, os.path.getsize(f'{OUT}/{f}') // 1024, 'kB')


def preview(out, names):
    from PIL import Image
    T = 360
    todo = [n for n in CARDS if not names or any(n == q or n.startswith(q + '_') for q in names)]
    col = min(4, len(todo))
    W = np.zeros((((len(todo) + col - 1) // col) * T, col * T, 3), np.float32) + np.array([.30, .47, .75], np.float32)
    L = np.array([-.35, .62, .70], np.float32)
    L /= np.linalg.norm(L)
    for i, n in enumerate(todo):
        if not os.path.exists(f'{WORK}/leaf/{n}.npz'):
            continue
        c, a, nn, s = finish(n)
        nn = nn / np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-4)
        d = np.clip(nn @ L, 0, 1)
        c = c * (.35 + 2.6 * d[..., None])
        a = (a > .42).astype(np.float32) if '--hard' in sys.argv else a
        k = T / max(a.shape)
        h, w = int(a.shape[0] * k), int(a.shape[1] * k)
        g = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((w, h), Image.BILINEAR))
        y, x = (i // col) * T, (i % col) * T
        al = g(a)[..., None]
        W[y:y + h, x:x + w] = W[y:y + h, x:x + w] * (1 - al) + np.stack([g(c[..., q]) for q in range(3)], -1)
    Image.fromarray(enc_c(np.clip(W, 0, 1))).save(out)


if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]
    preview(a[1], a[2:]) if a and a[0] == 'preview' else pack()
