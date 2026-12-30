"""Pictures of event kit items without a browser:  python soft.py out.png item [--cam x,y,z,tx,ty,tz,fov/...] [--lod 0] [--size 550x400] [--cols 2] [--man x,z/...] [--pack file]
Reads /tmp/event_part.pack.json (python tools/event/build.py names...). Without --cam: from the front left and from behind at eye level. A grey figure of 1.75 m stands at every --man."""
import os, sys, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', '..', 'things'), os.path.join(HERE, '..', '..')]
import numpy as np
import view as V
from kit import lathe
from pack import read_pack
from PIL import Image, ImageDraw
LAY = {0: 0, 1: 10, 2: 4, 3: 3, 4: 12}                                            # finish of the plain layer -> look of the renderer


def arrays(M, B, name, lod):
    out = []
    for p in M['items'][name]['lods'][lod]['parts']:
        a, b = p['v0'], p['v0'] + p['v']; pic = p['kind'] in ('print', 'screen'); n = p['v']; l = B['l'][a:b].astype(int); c = V.srgb(B['c'][a:b] / 255.) * 255
        m = np.full(n, 2) if pic else np.full(n, 9) if p['kind'] == 'glow' else np.full(n, 8) if p['kind'] == 'glass' else np.array([LAY.get(int(x), 0) for x in l]) if p['kind'] == 'plain' else np.zeros(n, int)
        out.append(dict(P=B['p'][a:b] * M['unit'], n=B['n'][a:b], c=c, m=m.astype(np.uint8), uv=np.clip(B['f'][a:b] / 16384., 0, 1) * 65535 if pic else np.zeros((n, 2)), ix=B['ix'][p['i0']:p['i0'] + p['i']].astype(int)))
    return out


def man(x, z):
    g = lathe([(0, 0), (.17, .02), (.19, .8), (.23, 1.30), (.20, 1.45), (.07, 1.50), (.10, 1.60), (.09, 1.72), (0, 1.75)], '8a8d92', 0, 12); P = g.P[g.T].reshape(-1, 3) + [x, 0, z]
    return dict(P=P, n=np.repeat(g.fn, 3, 0) * 127, c=np.full((len(P), 3), 150.), m=np.zeros(len(P), np.uint8), uv=np.zeros((len(P), 2)), ix=np.arange(len(P)))


def ground(g, n=40):
    x = np.linspace(-g, g, n + 1); X, Z = np.meshgrid(x, x, indexing='ij'); P = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], 1); i = np.arange(n)[:, None] * (n + 1) + np.arange(n); i = i.ravel(); k = len(P)
    return dict(P=P, n=np.tile([0, 127, 0], (k, 1)), c=np.tile([112., 111, 108], (k, 1)), m=np.zeros(k, np.uint8), uv=np.zeros((k, 2)), ix=np.stack([i, i + 1, i + n + 2, i, i + n + 2, i + n + 1], 1).ravel())


def front(m, c):
    """without the triangles that reach behind the camera"""
    e = np.array(c[:3]); f = np.array(c[3:6]) - e; d = (m['P'] - e) @ (f / np.linalg.norm(f)); T = m['ix'].reshape(-1, 3); return dict(m, ix=T[(d[T] > .06).all(1)].ravel())


if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('out'); q.add_argument('names', nargs='+'); q.add_argument('--cam', default=''); q.add_argument('--lod', default='0'); q.add_argument('--size', default='550x400'); q.add_argument('--cols', type=int, default=2); q.add_argument('--man', default=''); q.add_argument('--pack', default='/tmp/event_part.pack.json'); a = q.parse_args()
    M, B = read_pack(a.pack); w, h = map(int, a.size.split('x')); ims = []
    for n in a.names:
        for lod in map(int, a.lod.split(',')):
            b = M['items'][n]['box']; R = max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 1.6); cy = (b[1] + b[4]) / 2; G = arrays(M, B, n, lod) + [man(*map(float, m.split(','))) for m in a.man.split('/') if m]; G.append(ground(R * 3))
            for c in ([tuple(map(float, s.split(','))) for s in a.cam.split('/')] if a.cam else [(-R * .9, max(1.7, cy * 1.3), R * 1.35, 0, cy, 0, 42), (R * .9, max(1.7, cy * 1.3), -R * 1.35, 0, cy, 0, 42)]):
                im = V.render([front(m, c) for m in G], c[:3], c[3:6], c[6], w, h, 2, bg=(.36, .46, .58)); ImageDraw.Draw(im).text((4, 3), f"{n} L{lod} {M['items'][n]['tris'][lod]} t", fill=(255, 255, 190)); ims.append(im)
    r = (len(ims) + a.cols - 1) // a.cols; S = Image.new('RGB', (a.cols * w, r * h)); [S.paste(im, ((i % a.cols) * w, (i // a.cols) * h)) for i, im in enumerate(ims)]; S.save(a.out)
