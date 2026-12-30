"""Bark of nine kinds of tree: colour + height, one square metre each (palms: a third of the way round), tileable.

  python bark.py            -> game/assets/tex/bark.webp   (9 pictures of 512 x 512 on top of each other, height in the alpha channel)
  python bark.py preview OUT.png
Order: 0 ficus, 1 sissoo and others, 2 tipuana, 3 pine, 4 olive and cypress, 5 brachychiton, 6 eucalyptus, 7 date palm, 8 washingtonia
"""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from texlib import *

OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex'))
N = 512
MPP = 1 / N
DEPTH = [.035, .032, .026, .045, .040, .020, .016, .055, .020]                # metres from black to white in the height picture; game/js/world/plants.js knows them too
yy, xx = (np.mgrid[0:N, 0:N].astype(np.float32) + .5) / N


def fissures(seed, gx, gy, wob=.35, w=.30, soft=.5):
    """long plates between cracks that run up the trunk: 0 in the crack, 1 on the plate, and a number per plate"""
    d = (spec(N, seed, 2, 14, 1.5, ay=2.2) * wob + spec(N, seed + 5, 12, 60, 1.0, ay=2.) * wob * .16, spec(N, seed + 1, 2, 14, 1.5) * wob * .5)
    f1, f2, i, _, _ = worley(N, gx, gy, seed + 2, .95, warpxy=d)
    return smooth(.02, w, (f2 - f1)) ** soft, i


def fin(col, h, depth, ao=1.0):
    """height in metres -> colour with dark gaps, height 0..1"""
    q = horizon_ao(h, MPP, .05)
    q = q / np.percentile(q, 85)
    k = np.clip(q, 0, 1.08) ** (1.5 * ao)
    return np.clip(col * k[..., None], 0, 1), np.clip((h - h.min()) / depth, 0, 1)


def ficus():
    big = spec(N, 1, 1, 6, 1.2)
    wr = spec(N, 2, 8, 70, .9, ax=4.)                                   # faint wrinkles across
    fine = spec(N, 3, 30, 160, .6)
    f1, _, i, dx, dy = worley(N, 22, 26, 4, 1.0)
    lent = smooth(.16, .05, np.hypot(dx * .55, dy * 1.7)) * (pick(i, 5) < .55)
    h = .0050 * big + .0008 * wr + .00025 * fine + .0014 * lent
    c = ramp(n01(big * .5 + wr * .28 + fine * .18, .30), [(0, '#6d675f'), (.45, '#8b857b'), (.75, '#a19a8e'), (1, '#b5afa3')])
    c = mix(c, hexl('#b9b9a8'), smooth(.84, .93, uni(spec(N, 6, 3, 40, 1.3))) * .5)
    c = mix(c, hexl('#70705c'), smooth(.80, .97, uni(spec(N, 7, 2, 30, 1.3))) * .45)
    c = mix(c, hexl('#5f564b'), lent * .40)
    return fin(c, h, DEPTH[0], .8)


def sissoo():
    p, i = fissures(11, 12, 3, .55, .40, .7)
    s = spec(N, 14, 8, 120, .8, ay=6.)
    f = spec(N, 15, 40, 200, .5)
    h = .010 * p + .0016 * s * p + .0003 * f + .004 * pick(i, 16) * p
    c = ramp(n01(s * .5 + f * .2 + (pick(i, 17) - .5) * 1.4, .30), [(0, '#5e5145'), (.4, '#7c6e5f'), (.75, '#978978'), (1, '#ada08e')])
    c = mix(hexl('#4a3f35'), c, smooth(0, .7, p))
    return fin(c, h, DEPTH[1])


def tipuana():
    p, i = fissures(21, 19, 5, .60, .42, .8)
    s = spec(N, 24, 8, 140, .8, ay=5.)
    f = spec(N, 25, 40, 200, .5)
    h = .008 * p + .0014 * s * p + .0003 * f
    c = ramp(n01(s * .4 + f * .25 + (pick(i, 27) - .5) * 1.0, .30), [(0, '#4b433b'), (.5, '#6a6157'), (1, '#8d8476')])
    c = mix(hexl('#3a322b'), c, smooth(0, .75, p))
    c = mix(c, hexl('#8f9078'), smooth(.86, .96, uni(spec(N, 28, 3, 50, 1.2))) * .5)
    return fin(c, h, DEPTH[2])


def pine():
    p, i = fissures(31, 7, 4, .50, .34, .6)
    f1, f2, j, _, _ = worley(N, 20, 30, 34, .9, warpxy=(spec(N, 35, 3, 20, 1.3) * .5, spec(N, 36, 3, 20, 1.3) * .4))
    flake = smooth(.0, .22, f2 - f1)
    lay = pick(j, 37)
    f = spec(N, 38, 40, 200, .5)
    h = .020 * p + (.0016 * flake + .0030 * lay) * p + .0003 * f
    c = ramp(np.clip(.30 + .45 * lay + f * .05 + (pick(i, 39) - .5) * .35, 0, 1), [(0, '#6b4a38'), (.35, '#8c6a54'), (.65, '#a48876'), (1, '#b3a296')])
    c = mix(hexl('#3f2c22'), c, smooth(.05, .85, p) * (.80 + .20 * flake))
    return fin(c, h, DEPTH[3])


def olive():
    k = n01(spec(N, 45, 1, 6, 1.3), .4)
    sway = spec(N, 41, 1, 4, 1.5) * 26
    a = warp(spec(N, 42, 5, 26, 1.0, ay=5.), sway, 0)
    r = np.clip(np.abs(a) * 1.1, 0, 1) ** .7                           # strings that meet and part
    s = warp(spec(N, 43, 16, 160, .8, ay=8.), sway, 0)
    f = spec(N, 44, 40, 200, .5)
    h = .010 * r * (.5 + .5 * k) + .0016 * s + .0003 * f + .012 * k
    c = ramp(n01(s * .5 + f * .15 + (r - .5) * .8, .30), [(0, '#5a5248'), (.45, '#7d756a'), (.8, '#9b9488'), (1, '#b2ab9e')])
    c = mix(hexl('#463e35'), c, smooth(.02, .45, r) * .75 + .25)
    return fin(c, h, DEPTH[4])


def brachy():
    big = spec(N, 51, 1, 6, 1.3)
    st = spec(N, 52, 10, 90, .8, ay=12.)
    f = spec(N, 53, 40, 200, .5)
    u = uni(st)
    h = .003 * big + .0010 * st + .0002 * f
    c = ramp(n01(big * .45 + f * .10 - st * .35, .30), [(0, '#605f50'), (.5, '#7e7c6b'), (1, '#9a9788')])
    c = mix(c, hexl('#b0ab97'), smooth(.72, .92, u) * .55)
    c = mix(c, hexl('#4a463a'), smooth(.93, .99, u) * .7)
    for q in (.17, .62):                                                # scars of old branches
        w = np.abs(yy - q + .012 * np.sin(xx * TAU * 2 + q * 9))
        c = mix(c, hexl('#57523f'), smooth(.012, .003, w) * .45)
        h = h - .0015 * smooth(.014, .003, w)
    return fin(c, h, DEPTH[5], .8)


def eucalypt():
    a = uni(spec(N, 61, 1, 9, 1.4, ay=2.2))
    b = uni(spec(N, 62, 2, 12, 1.4, ay=2.4))
    f = spec(N, 63, 30, 160, .6)
    s = spec(N, 64, 8, 90, .9, ay=5.)
    c = np.broadcast_to(hexl('#c3b8a4'), (N, N, 3)).copy()
    c = mix(c, hexl('#9d9889'), smooth(.40, .43, a))
    c = mix(c, hexl('#b08f76'), smooth(.68, .70, a) * .9)
    c = mix(c, hexl('#7d7a6c'), smooth(.80, .82, b) * .85)
    c = c * np.exp((f * .02 + s * .05)[..., None])
    h = .0022 * smooth(.40, .43, a) - .002 * smooth(.68, .70, a) + .002 * smooth(.80, .82, b) + .0002 * f + .0008 * s
    return fin(c, h, DEPTH[6], .7)


def date():
    """leaf bases in a spiral: pointed stubs over each other, brown fibre between them"""
    gx, gy = 6, 9
    c, h = np.zeros((N, N, 3), np.float32), np.full((N, N), -1., np.float32)
    f = spec(N, 71, 16, 160, .8, ay=4.)
    col0 = ramp(n01(f, .30), [(0, '#3f3226'), (.5, '#5d4b39'), (1, '#7c684f')])
    c[:] = col0
    h[:] = .002 * f
    r = np.random.default_rng(7)
    wx, wy = spec(N, 72, 2, 20, 1.1) * .10, spec(N, 73, 2, 20, 1.1) * .08
    for j in range(gy + 1, -2, -1):                                     # lower rows lie over the upper ones? no: a stub hides the foot of the one above
        for i in range(gx):
            jj, ii = j % gy, i
            q = np.random.default_rng(1000 + jj * 37 + ii * 101)
            cx, cy = i + .5 * (jj % 2) + q.normal(0, .05), j + q.normal(0, .05)
            u = (xx * gx - cx + wx + gx * 1.5) % gx - gx * .5
            v = yy * gy - cy + wy
            if v.min() > 1.6 or v.max() < -1.6:
                continue
            w = .52 * np.clip((v + .75) / 1.35, 0, 1) ** .75 * np.where(v > .60, np.clip((.98 - v) / .38, 0, 1) ** .5, 1)
            m = smooth(w, w - .10, np.abs(u)) * (v > -.75) * (v < .98)
            hh = .012 + .030 * np.clip((.98 - (v + .75)) / 1.6 + .55, 0, 1) - .018 * (u / .5) ** 2 + .0025 * f
            tip = smooth(-.42, -.70, v)
            cc = ramp(np.clip(.45 + f * .16 + q.normal(0, .14) - .25 * smooth(.2, .9, v), 0, 1), [(0, '#4f4234'), (.45, '#7d6b55'), (.8, '#9f8d74'), (1, '#b3a289')])
            cc = mix(cc, hexl('#b9a98c'), tip * .5)
            k = (m > .5) & (hh > h)
            c[k], h[k] = cc[k], hh[k]
    return fin(c, h, DEPTH[7], 1.15)


def washi():
    n = 17
    ph = yy * n + spec(N, 81, 1, 7, 1.3, ax=.7) * .16
    t = ph % 1
    s = spec(N, 82, 10, 140, .8, ay=8.)
    f = spec(N, 83, 40, 200, .5)
    cr = smooth(.93, .985, uni(spec(N, 84, 7, 50, 1.0, ay=9.)))
    ring = smooth(.0, .10, t) * smooth(1., .86, t)
    h = .0055 * ring * (.6 + .4 * t) + .0012 * s + .0002 * f - .006 * cr
    c = ramp(n01(s * .55 + f * .15 + spec(N, 85, 1, 6, 1.2) * .5, .30), [(0, '#5c5146'), (.45, '#7e7265'), (.8, '#998d7f'), (1, '#aea395')])
    c = mix(hexl('#40362d'), c, .30 + .70 * ring)
    c = mix(c, hexl('#33291f'), cr * .8)
    return fin(c, h, DEPTH[8])


ALL = [ficus, sissoo, tipuana, pine, olive, brachy, eucalypt, date, washi]

if __name__ == '__main__':
    P = [f() for f in ALL]
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        o = []
        for (c, a), d in zip(P, DEPTH):
            n = normal(a * d, MPP)
            q = lit(np.tile(c, (1, 1, 1)), n, np.full((N, N), .85, np.float32), sun=(-.65, .45, .6))
            o.append(np.clip(q, 0, 1))
        W = np.concatenate([np.concatenate(o[k:k + 3], 1) for k in (0, 3, 6)], 0)
        Image.fromarray((np.clip(W, 0, 1) * 255).astype(np.uint8)).resize((1080, 1080), Image.LANCZOS).save(sys.argv[2])
    else:
        im = np.concatenate([np.dstack([enc_c(c), dither8(a)]) for c, a in P], 0)
        Image.fromarray(im, 'RGBA').save(f'{OUT}/bark.webp', quality=78, method=6, exact=True, alpha_quality=70)
        print('bark.webp', os.path.getsize(f'{OUT}/bark.webp') // 1024, 'kB')
