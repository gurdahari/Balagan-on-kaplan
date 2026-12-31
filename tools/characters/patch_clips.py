"""Solves a few hand-keyed clips again and puts them into the pack (new names go to the end); every other clip stays bit for bit the same.

usage: python patch_clips.py <rawclips dir> <rawav dir> <pack in> <pack out> name [name ...]        (the whole pack: build_clips.py)
"""
import numpy as np, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import rig as K, build_clips as BC, clips_mocap as M, pose
from pack import read_pack, write_pack
import clips_author as AU, clips_more, clips_fight, clips_protest, clips_guns, clips_hurt, clips_street, clips_daily, clips_scene, clips_climb, clips_holds, clips_pairs, clips_small, clips_habits

def main(raw, rawav, src, dst, names):
    new = {}
    for x in 'mf':
        b = BC.light_body(rawav, x); s = BC.make_solver(b, raw, x); ref = pose.share_twist(M.load(raw, x + '_idle_neutral_01', b.rig)[0][:2], b.rig)[0]
        for n in names:
            c = AU.REG[n](); o = s.solve(c, False); o = BC.settle(b, o) if c.on else o; r = pose.share_twist(o['rot'], b.rig); r = r * np.where((r[:1] * ref).sum(-1, keepdims=True) < 0, -1.0, 1.0); o['rot'] = K.qcontinuous(r)
            if o['loop']: o['rot'][-1] = o['rot'][0]
            o['skel'] = x; BC.thin(o, b.rig); new[n, 'a' if x == 'm' else 'f'] = o
    P = read_pack(src); meta, buf = P[0], P[1]; R, Q = np.asarray(buf['rot3']), np.asarray(buf['pos']); rot, pos, s = [], [], 0
    for c in meta['clips']:
        o = new.pop((c['name'], c['sex']), None); a, n = c['start'], c['frames']
        if o is None: rot.append(R[a:a + n]); pos.append(Q[a:a + n])
        else:
            rot.append(K.pack_rot(o['rot'])); pos.append(np.round(o['pos'] * K.REF_H / K.HEIGHT[o['skel']] * 1000).astype(np.int16)); n = len(o['rot']); keep = dict(name=c['name'], sex=c['sex'], start=s, frames=n, fps=round(o['fps'], 5), loop=bool(o['loop']), speed=round(o['speed'], 3), **BC.num(o['meta'])); c.clear(); c.update(keep)
        c['start'] = s; s += n
    for (n, x), o in new.items():                                                      # names the pack does not have yet go to the end
        rot.append(K.pack_rot(o['rot'])); pos.append(np.round(o['pos'] * K.REF_H / K.HEIGHT[o['skel']] * 1000).astype(np.int16)); f = len(o['rot']); meta['clips'].append(dict(name=n, sex=x, start=s, frames=f, fps=round(o['fps'], 5), loop=bool(o['loop']), speed=round(o['speed'], 3), **BC.num(o['meta']))); s += f
    write_pack(dst, meta, dict(rot3=np.concatenate(rot).astype(R.dtype), pos=np.concatenate(pos).astype(Q.dtype))); print(len(meta['clips']), 'clips', s, 'frames', os.path.getsize(dst) / 1e6, 'MB')

if __name__ == '__main__': main(*sys.argv[1:5], sys.argv[5:])
