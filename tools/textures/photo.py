"""The surfaces of the game from photographs: scans of real asphalt, paving, plaster, bark ... of Poly Haven (ph_<name>) and ambientCG (acg_<name>).
Both libraries give everything away under CC0 (https://polyhaven.com/license, https://docs.ambientcg.com/license/); every scan used here is named in CREDITS.md.

  python photo.py fetch               loads the scans (1K) into $PHOTO
  python photo.py mat [numbers ...]   -> $TEX_WORK/mat/NN.npz; afterwards `python materials.py atlas` writes mat_c.webp, mat_n.webp, mat.json
  python photo.py bark                -> game/assets/tex/bark.webp (nine barks, height in the alpha channel) and the widths for plants.js
  python photo.py sheet OUT.jpg       all surfaces side by side, lit

What stays drawn: the patterns (carpet 16, ceiling 17, painted tiles 24), the hedge (21), brushed steel (26) and cardboard (31); `materials.py build 16 17 21 24 26 31`.
"""
import io, json, os, sys, urllib.request, zipfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from texlib import *

TMP = '/tmp/claude-0/s/565722510795/scratchpad/work/'
RAW = os.environ.get('PHOTO', TMP + 'photo/raw')
WORK = os.environ.get('TEX_WORK', TMP + 'tex')
OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex'))
N = 1024

# number: scan, metres one picture covers, mean colour it is brought to, saturation, contrast (1 = as photographed), relief, roughness (mean; None = as measured), turned by a quarter
MAT = {
    0: ('asphalt', 'acg_Asphalt031', 2.2, '#5b5a57', .6, .80, 1., .90, 0),
    1: ('asphalt_worn', 'ph_asphalt_04', 4.0, '#66645f', .9, 1.25, 1.3, .88, 0),
    2: ('pavers_grey', 'acg_PavingStones109', 2.0, '#8d8981', .9, .85, 1., .88, 0),
    3: ('pavers_mixed', 'ph_herringbone_brick_03', 2.0, '#8f7a69', .72, 1.15, 1.15, .88, 0),
    4: ('plaza_limestone', 'ph_marble_01', 2.4, '#bdaf96', .72, 1.1, 1.1, .72, 0),
    5: ('sandy_gravel', 'ph_stadium_limestone_gravel_floor', 2.0, '#a99a80', .9, 1., 1., None, 0),
    6: ('grass', 'ph_grass_ground', 2.5, '#5a6236', 1.25, 1.25, 1.5, .90, 0),
    7: ('soil_leaves', 'ph_forest_leaves_03', 2.3, '#5f5342', .85, .95, 1., None, 0),
    8: ('concrete', 'ph_concrete_wall_007', 2.6, '#9d988d', .55, 1.2, 1.1, .85, 0),
    9: ('plaster', 'ph_white_stucco_02', 1.8, '#dad6cf', .6, .90, .65, .90, 0),
    10: ('roof_whitewash', 'ph_dirty_concrete', 4.0, '#bdbab4', .8, .55, .9, .82, 0),
    11: ('roof_tiles', 'ph_clay_roof_tiles_03', 2.6, '#8f5f4a', .82, .95, 1.1, .86, 0),
    12: ('deck', 'ph_wooden_planks', 2.0, '#84715c', .85, 1.1, 1., .78, 0),
    13: ('terrazzo', 'ph_terrazzo_tiles', 2.0, '#b1a89a', .35, .85, .8, .36, 0),
    14: ('mall_marble', 'ph_large_floor_tiles_02', 2.4, '#cabfab', .35, .42, .35, .17, 0),
    15: ('parquet', 'ph_laminate_floor_02', 2.0, '#a07a53', .95, 1.1, .8, .42, 0),
    18: ('rough_stone', 'ph_sandstone_blocks_05', 2.2, '#ab9d86', .95, 1., 1., .92, 0),
    19: ('ballast', 'ph_gravel_floor_02', 2.0, '#8a8478', .9, 1.35, 1.2, .93, 0),
    20: ('corrugated_metal', 'ph_corrugated_iron_03', 2.0, '#9b9c9b', .35, 1.1, 1., .48, 0),
    22: ('bark', 'ph_bark_willow_02', 2.0, '#7b7062', .9, 1., 1., .93, 0),
    23: ('canvas', 'acg_Fabric045', 1.6, '#cdc7b9', .5, .55, .7, .92, 0),
    25: ('rubber_play', 'ph_rubberized_track', 2.0, '#93604c', .95, 1.6, 1.2, .92, 0),
    27: ('black_stone', 'ph_granite_tile_03', 1.8, '#29292a', .5, .75, .30, .10, 0),
    28: ('brick', 'ph_brick_wall_006', 3.0, '#96695a', .85, .95, 1., .90, 0),
    29: ('ceramic_white', 'ph_long_white_tiles', 1.6, '#d6d4cb', .7, .75, .8, .20, 0),
    30: ('veneer', 'ph_oak_veneer_01', 1.8, '#8a6a4c', .85, .95, .6, .46, 0),
}

# bark: scan, metres the picture covers, mean colour, saturation, contrast, depth of the relief as a share of the picture's width, share of the scan's own shade in the colour
BARK = [
    ('acg_Bark010', 1.2, '#918b80', .30, 1.25, .020, .5),          # ficus: smooth, grey, blotched
    ('acg_Bark002', 1.0, '#71675a', .75, 1.10, .036, .8),          # sissoo, jacaranda, bauhinia
    ('ph_bark_willow_02', 1.5, '#64594c', .80, 1.10, .034, .8),    # tipuana
    ('ph_pine_bark', 1.5, '#74614f', .48, .95, .034, .8),          # pine
    ('ph_japanese_camphor_bark', 1.1, '#7b7266', .45, 1.15, .034, .9),   # olive, cypress
    ('acg_Bark015', 1.2, '#7c7767', .55, 1.0, .018, .7),           # brachychiton
    ('ph_japanese_sycamore', 1.1, '#a79a86', .85, 1.0, .012, .5),  # eucalyptus: sheds in patches
    (None, 1.0, None, 1, 1, .055, 1),                              # date palm: the stubs of the leaves stay drawn, their fibre is the photograph of a trunk
    ('ph_palm_tree_bark', 1.0, '#83796d', .75, .85, .020, .8),     # washingtonia
]


def pic(name, k, grey=False):
    p = f'{RAW}/{name}/{k}.jpg'
    if not os.path.exists(p):
        return None
    im = Image.open(p)
    if grey and im.mode.startswith('I'):
        a = np.asarray(im, np.float32); a = a / max(a.max(), 1)
    else:
        a = np.asarray(im.convert('L' if grey else 'RGB'), np.float32) / 255
    if a.shape[0] != a.shape[1]:                                      # a strip twice as long as wide: its upper half would not close, squeeze it
        im = Image.open(p).convert('L' if grey else 'RGB').resize((N, N), Image.LANCZOS); a = np.asarray(im, np.float32) / 255
    if a.shape[0] != N:
        im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS); a = np.asarray(im, np.float32) / 255
    return a


def tone(c, mean, sa, con):
    """brings a photograph to a mean colour without touching its structure"""
    c = np.clip(c, .002, 1)
    m = c.mean((0, 1))
    c = sat(c / m * lum(m), sa)
    c = np.clip(c, .0015, None)
    g = lum(c); g0 = np.exp(np.log(g).mean())
    c = c * ((g / g0) ** (con - 1))[..., None]
    t = hexl(mean)
    c = c * (t / c.mean((0, 1)))
    hi = .86                                                          # nothing in the city is whiter than fresh paint: bend the brightest spots instead of cutting them
    return np.where(c > .7 * hi, .7 * hi + .3 * hi * (1 - np.exp(-(c - .7 * hi) / (.3 * hi))), c).astype(np.float32)


def quarter(a, k):
    return np.rot90(a, k).copy() if k else a


def even(c, k=.75):
    """takes the large bright and dark clouds out of a picture: they are what the eye finds again in every repetition"""
    g = lum(c); b = np.exp(ndi.gaussian_filter(np.log(np.clip(g, .003, 1)), N / 7, mode='wrap'))
    return c * ((b.mean() / b) ** k)[..., None]


def surface(i):
    name, src, metres, mean, sa, con, rel, rough, q = MAT[i]
    c, n, r, a = s2l(pic(src, 'c')), pic(src, 'n') * 2 - 1, pic(src, 'r', True), pic(src, 'a', True)
    if a is not None:                                                 # gaps are dark in daylight as well
        c = c * (np.clip(a / np.percentile(a, 80), 0, 1.05) ** .7)[..., None]
    c = tone(even(c, .85 if i in (0, 1, 2, 3, 5, 6, 7, 9, 10, 18, 19, 28) else .5), mean, sa, con)
    if i == 6:                                                        # a real lawn: watered green, worn straw; the scan was taken at the end of a dry summer
        g = lum(c); k = smooth(-.02, .05, (c[..., 1] - c[..., 0]) / np.clip(g, .01, 1) * .5 + (g.mean() - g) * .2)
        c = mix(g[..., None] * hexl('#a3935f') / lum(hexl('#a3935f')), g[..., None] * hexl('#5f7a33') / lum(hexl('#5f7a33')), k * .8 + .12)
        c = tone(c, mean, 1., 1.)
    n = n * np.array([rel, rel, 1], np.float32)
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    if q:
        c, r = quarter(c, q), quarter(r, q)
        n = quarter(n, q); n = np.stack([-n[..., 1], n[..., 0], n[..., 2]], -1) if q == 1 else n
    if rough is not None:
        s = min(1., .10 / max(r.std(), 1e-3)); r = rough + (r - r.mean()) * s * (.5 if rough < .3 else 1)
    r = np.clip(r, .05, 1)
    c, n, r = down(c, 2), down(n, 2), down(r, 2)
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    os.makedirs(f'{WORK}/mat', exist_ok=True)
    np.savez(f'{WORK}/mat/{i:02d}.npz', c=c.astype(np.float16), n=n.astype(np.float16), r=r.astype(np.float16), metres=metres)
    print(f'{i:2d} {name:17s} {src:36s} {metres} m  lum {lum(c).mean():.3f} sd {lum(c).std():.3f}  rough {r.mean():.2f}  slope {np.degrees(np.arccos(np.clip(n[..., 2], -1, 1))).mean():.1f} deg', flush=True)


def bark():
    import bark as old
    rows, wide = [], []
    for k, (src, metres, mean, sa, con, dep, own) in enumerate(BARK):
        if src is None:
            c, h = old.date()                                         # colour linear, height 0..1 at 512
            f = down(s2l(pic('ph_palm_tree_bark', 'c')), 2); f = np.roll(f, 130, 0); g = lum(even_small(f)); g = g / g.mean()
            c = c * np.clip(g, .35, 1.8)[..., None] ** .8
            fibre = down(pic('ph_bark_willow_02', 'h', True), 2)
            h = np.clip(h + (fibre - fibre.mean()) * .10, 0, 1)
            c = tone(c, '#6b5e4e', .85, 1.)
        else:
            c, h, a = s2l(pic(src, 'c')), pic(src, 'h', True), pic(src, 'a', True)
            if a is not None:
                c = c * (np.clip(a / np.percentile(a, 80), 0, 1.05) ** own)[..., None]
            c = tone(even(c, .6), mean, sa, con)
            h = h - ndi.gaussian_filter(h, N / 18, mode='wrap')           # the trunk's own curve and bumps are in the scan, the mesh is round already
            lo, hi = np.percentile(h, [.5, 99.5]); h = np.clip((h - lo) / (hi - lo), 0, 1)
            c, h = down(c, 2), down(h, 2)
        rows.append(np.dstack([enc_c(c), dither8(h)])); wide.append((metres, dep))
        print(k, src, 'lum %.3f' % lum(c).mean(), 'h %.2f +- %.2f' % (h.mean(), h.std()))
    im = np.concatenate(rows, 0)
    Image.fromarray(im, 'RGBA').save(f'{OUT}/bark.webp', quality=82, method=6, exact=True, alpha_quality=80)
    print('bark.webp', os.path.getsize(f'{OUT}/bark.webp') // 1024, 'kB; widths', [w for w, _ in wide], 'relief', [d for _, d in wide])


def even_small(c):
    g = lum(c); b = np.exp(ndi.gaussian_filter(np.log(np.clip(g, .003, 1)), 60, mode='wrap'))
    return c * (b.mean() / b)[..., None]


def sheet(path):
    W = []
    for i in range(32):
        p = f'{WORK}/mat/{i:02d}.npz'
        if not os.path.exists(p):
            W.append(np.zeros((512, 512, 3), np.float32)); continue
        z = np.load(p); W.append(lit(z['c'].astype(np.float32), z['n'].astype(np.float32), z['r'].astype(np.float32)))
    im = np.concatenate([np.concatenate(W[k:k + 8], 1) for k in range(0, 32, 8)], 0)
    Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).resize((2048, 1024), Image.LANCZOS).save(path, quality=90)


def fetch():
    """one folder per scan: c colour, n normal (OpenGL), r roughness, a occlusion, h height"""
    names = sorted({m[1] for m in MAT.values()} | {b[0] for b in BARK if b[0]})
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'texture-fetch/1.0'}), timeout=60).read()
    for n in names:
        d = f'{RAW}/{n}'
        if os.path.exists(d + '/c.jpg'):
            continue
        os.makedirs(d, exist_ok=True)
        if n.startswith('ph_'):
            J = json.loads(get(f'https://api.polyhaven.com/files/{n[3:]}'))
            for k, m in dict(c='Diffuse', n='nor_gl', r='Rough', a='AO', h='Displacement').items():
                if m in J:
                    open(f'{d}/{k}.jpg', 'wb').write(get(J[m]['1k']['jpg']['url']))
        else:
            z = zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n[4:]}_1K-JPG.zip')))
            for f in z.namelist():
                for k, m in dict(c='_Color', n='_NormalGL', r='_Roughness', a='_AmbientOcclusion', h='_Displacement').items():
                    if f.endswith(m + '.jpg'):
                        open(f'{d}/{k}.jpg', 'wb').write(z.read(f))
        print(n, sorted(os.listdir(d)), flush=True)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'fetch':
        fetch()
    elif cmd == 'mat':
        for i in [int(a) for a in sys.argv[2:]] or sorted(MAT):
            surface(i)
    elif cmd == 'bark':
        bark()
    elif cmd == 'sheet':
        sheet(sys.argv[2])
