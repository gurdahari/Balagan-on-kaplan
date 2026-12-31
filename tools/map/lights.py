#!/usr/bin/env python3
"""Every street lamp of the whole map in one small file, for the view from afar and the halos (game/js/world/farlights.js): game/assets/city/lights.pack.json.
Runs after quarters.py; the lamps come from the finished quarters.   python tools/map/lights.py
  p: int16 [x*10, z*10] of the lamp head in the game's own axes, k: uint8 kind (KINDS) + 8 for a warm lamp"""
import os, sys, glob, json, math
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pack
KINDS = {'lamp': 0, 'lamp2': 1, 'lampH': 2, 'pole': 3, 'busstop': 4}         # high lamp over the road, lamp of a path, mast with a crown, lamp on a signal pole, lit poster
OUT = {'lamp': 1.84, 'pole': 1.62}                                            # metres from the pole to the head

def hash1(a, b):                                                                # hash() of game/js/core/util.js: which high lamps are warm (nightlights.js)
    M = 0xffffffff; h = (a*374761393 + b*668265263) & M; h = ((h ^ (h >> 13))*1274126177) & M; return (h ^ (h >> 16))/4294967296

def main():
    P, K = [], []
    for f in sorted(glob.glob(os.path.join(ROOT, 'game/assets/city/q/b*.pack.json'))):
        for key, q in json.load(open(f)).items():
            meta, b = pack.unpack(q)
            if 'pp' not in b: continue
            i, j = meta['i'], meta['j']; pp, pa = b['pp'].reshape(-1).astype(float), b['pa'].reshape(-1).astype(float)
            for name, off, n in meta.get('props') or []:
                if name not in KINDS: continue
                for e in range(off, off + n):
                    x, z, yaw = pp[e*2]/20 + i*256, -pp[e*2+1]/20 - j*256, math.pi/2 + pa[e*2]/1000; r = OUT.get(name, 0)
                    P += [x + math.sin(yaw)*r, z + math.cos(yaw)*r]; K.append(KINDS[name] + (8 if name in ('lamp', 'pole') and pa[e*2+1] < 2000 and hash1(int(b['pk'].reshape(-1)[e]), 3) >= .55 else 0))
    return np.array(P, float), np.array(K, np.uint8)

if __name__ == '__main__':
    P, K = main(); pack.write_pack(os.path.join(ROOT, 'game/assets/city/lights.pack.json'), {'kinds': list(KINDS)}, {'p': np.round(P*10).astype('<i2'), 'k': K}); print(len(K), 'lamps', np.bincount(K), 'x', P[0::2].min(), P[0::2].max(), 'z', P[1::2].min(), P[1::2].max())
