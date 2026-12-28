"""Bake the facade tiles with Blender (run with the bpy python).

  python facade_render.py [--draft] [ids..]      -> $TEX_WORK/fac/NN.npz
"""
import json, os, sys, time, zlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from bkit import Geo, render
from facade_tiles import TILES

WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex')


def bake(i, draft):
    t = time.time()
    d = TILES[i]
    S = Geo(1000 + i, clip=(3.2, 3.2))
    d['f'](S)
    res, spp = (512, 10) if draft else (1024, int(os.environ.get('SPP', 10)))
    r = render(S, 3.2, res, spp, repeat=(1, 0) if d['style'] == 'street' else (1, 1), threads=int(os.environ.get('TH', 2)), tmp=WORK, bounces=2 if draft else 3)
    os.makedirs(f'{WORK}/fac', exist_ok=True)
    f = lambda a: a.astype(np.float16)
    u = lambda a: np.clip(np.round(a * 255), 0, 255).astype(np.uint8)
    np.savez_compressed(f'{WORK}/fac/{i:02d}.npz', irr=f(r['irr']), nrm=f(r['nrm']), y=f(r['pos'][..., 1]), alb=f(r['alb']), prm=u(r['prm']), msk=u(r['msk'] * np.array([1, 1, 0.5])),
                        ka=u(r['ka']), kb=u(r['kb']), kc=u(r['kc']), hints=np.frombuffer(json.dumps(S.hints, ensure_ascii=False, default=float).encode(), np.uint8))
    print(f'{i:2d} {d["name"]:26s} {sum(map(len, S.Q)):7d} faces  {time.time() - t:5.1f}s', flush=True)


if __name__ == '__main__':
    draft = '--draft' in sys.argv
    ids = [int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(TILES)
    for i in ids:
        bake(i, draft)
