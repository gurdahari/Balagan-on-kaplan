"""Solves the motions of the beach (tools/characters/clips_sea.py) for a man and a woman and writes them into a pack of their own.

usage: python clips.py <rawclips dir> <rawav dir> <pack out> [name ...]      with names: only these are solved again, the rest is taken from the pack that is there
"""
import numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, '..', 'characters'); sys.path[:0] = [C, os.path.join(HERE, '..')]
import rig as K, build_clips as BC, clips_mocap as M, pose, clips_author as AU
from pack import read_pack, write_pack
BEFORE = set(AU.REG)
import clips_sea
NAMES = [n for n, f in AU.REG.items() if f.__module__ == 'clips_sea']
def main(raw, rawav, dst, names):
    old = {}
    if names:
        m, b = read_pack(dst)[:2]; R, Q = np.asarray(b['rot3']), np.asarray(b['pos'])
        for c in m['clips']: old[c['name'], c['sex']] = (c, R[c['start']:c['start'] + c['frames']], Q[c['start']:c['start'] + c['frames']])
    clips, rot, pos, s = [], [], [], 0
    for x in 'mf':
        b = BC.light_body(rawav, x); so = BC.make_solver(b, raw, x); ref = pose.share_twist(M.load(raw, x + '_idle_neutral_01', b.rig)[0][:2], b.rig)[0]; sex = 'a' if x == 'm' else 'f'
        for n in NAMES:
            if names and n not in names and (n, sex) in old: c, r, p = old[n, sex]; c = dict(c)
            else:
                k = AU.REG[n](); o = so.solve(k, False); r = pose.share_twist(o['rot'], b.rig); r = r * np.where((r[:1] * ref).sum(-1, keepdims=True) < 0, -1.0, 1.0); o['rot'] = K.qcontinuous(r)
                if o['loop']: o['rot'][-1] = o['rot'][0]
                o['skel'] = x; BC.thin(o, b.rig); r = K.pack_rot(o['rot']); p = np.round(o['pos'] * K.REF_H / K.HEIGHT[x] * 1000).astype(np.int16); c = dict(name=n, sex=sex, frames=len(r), fps=round(o['fps'], 5), loop=bool(o['loop']), speed=round(o['speed'], 3), **BC.num(o['meta']))
            c['start'] = s; s += len(r); clips.append(c); rot.append(r); pos.append(p)
    write_pack(dst, dict(clips=clips, source='original hand-keyed clips'), dict(rot3=np.concatenate(rot), pos=np.concatenate(pos))); print(len(clips), 'clips', s, 'frames', os.path.getsize(dst) // 1000, 'kB')
if __name__ == '__main__': main(*sys.argv[1:4], sys.argv[4:])
