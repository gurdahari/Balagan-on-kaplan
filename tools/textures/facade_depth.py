"""Relief of every facade tile as a small atlas: facade_h.webp (8x8 tiles of 256 px, grey).

  value = 128 is the wall plane, larger = deeper into the wall, smaller = sticks out; 1 step = 4 mm, range -0.5 .. +0.5 m
  Input: the depth pass that facade_render.py leaves in $TEX_WORK/fac/NN.npz
"""
import os, sys
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image
WORK = os.environ.get('TEX_WORK', '/tmp/claude-0/s/565722510795/scratchpad/tex'); OUT = os.environ.get('TEX_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex')); S = 256
A = np.full((8 * S, 8 * S), 128, np.uint8)
for i in range(64):
    f = f'{WORK}/fac/{i:02d}.npz'
    if not os.path.exists(f): print('missing', i); continue
    y = np.load(f)['y'].astype(np.float32); k = y.shape[0] // S; q = np.sort(y.reshape(S, k, S, k).transpose(0, 2, 1, 3).reshape(S, S, k * k), -1)[..., k * k // 2]   # median keeps edges sharp
    r, c = divmod(i, 8); A[r * S:(r + 1) * S, c * S:(c + 1) * S] = np.clip(np.round(128 + q / .004), 0, 255)
Image.fromarray(A).convert('RGB').save(f'{OUT}/facade_h.webp', quality=90, method=6); print('facade_h.webp', os.path.getsize(f'{OUT}/facade_h.webp') // 1024, 'kB')
