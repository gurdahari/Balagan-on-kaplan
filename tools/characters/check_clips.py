"""Re-reads clips.pack.json and tests it with the documented maths:  python check_clips.py <rawav dir> <out dir> [name patterns]"""
import numpy as np, os, sys, fnmatch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import rig as K
from build_clips import light_body
class Pack:
    def __init__(s, path):
        s.meta, b = K.read_clips(path); s.rot = b['rot'] / 32767.; s.pos = b['pos'] / 1000.; s.clips = s.meta['clips']
    def get(s, name, sex='m'):
        c = next((c for c in s.clips if c['name'] == name and c['sex'] == sex), None) or next((c for c in s.clips if c['name'] == name and c['sex'] == 'a'), None) or next(c for c in s.clips if c['name'] == name); return c
    def data(s, c, height): a = slice(c['start'], c['start'] + c['frames']); return s.rot[a], s.pos[a] * height / K.REF_H
def foot_slide(rig, rot, pos, speed, fps, turn=0):
    """mean horizontal slip (m/s) of the planted foot of an in-place gait that travels in direction `turn` (degrees, + = own left)"""
    wp, _ = K.fk(rig.T, rot, pos); out = []; a = np.radians(turn); vx, vz = speed * np.sin(a), speed * np.cos(a)
    for S in 'LR':
        q = wp[:, K.BI['toe'+S]]; v = np.diff(q, axis=0) * fps; h = (q[1:, 1] + q[:-1, 1]) / 2; pl = h < h.min() + .012; out.append(np.hypot(v[pl, 2] + vz, v[pl, 0] + vx).mean() if pl.any() else np.nan)
    return out
if __name__ == '__main__':
    P = Pack(os.path.join(sys.argv[2], 'clips.pack.json')); pats = sys.argv[3:] or ['*']; body = {x: light_body(sys.argv[1], x) for x in 'mf'}; bad = 0
    qn = np.abs(np.linalg.norm(P.rot, axis=-1) - 1).max(); print('quaternion norm error', qn, ' nan', np.isnan(P.rot).any())
    for c in P.clips:
        if not any(fnmatch.fnmatch(c['name'], p) for p in pats): continue
        b = body['f' if c['sex'] == 'f' else 'm']; r, p = P.data(c, K.HEIGHT[b.rig.sex]); wp, _ = K.fk(b.rig.T, K.qnorm(r), p); f = c['fps']; v = np.diff(wp, axis=0) * f; a = np.linalg.norm(np.diff(v, axis=0), axis=-1)
        lo = K.skin(b.v, None, b.wi, b.wv, b.rig, K.qnorm(r), p)[..., 1].min(1); hem = (r[1:] * r[:-1]).sum(-1).min(); s = ''
        if hem < 0: s += ' HEMISPHERE'
        if c['loop']:
            e = np.abs(wp[0] - wp[-1]).max() * 1000; sv = np.linalg.norm(v[0] - v[-1], axis=-1).max(); s += f' close {e:.2f}mm seam {sv:.2f} (inner {a.max():.2f})'
            if e > .05 or sv > max(a.max() * 1.25, .5): s += ' <<< LOOP'          # beat clips have their strongest moment at the seam on purpose
        if c['speed'] and c['frames'] > 10: s += ' slip %.2f/%.2f m/s' % tuple(foot_slide(b.rig, K.qnorm(r), p, c['speed'], f, c.get('dir', 0)))
        mxv = np.linalg.norm(v, axis=-1).max(); s += f' vmax {mxv:.1f}'
        print(f"{c['sex']}_{c['name']:18s} F{c['frames']:4d} {f:5.2f}fps {(c['frames']-1)/f:5.2f}s sp {c['speed']:.2f}  floor {lo.min()*1000:6.1f}..{lo.max()*1000:6.1f} mm (median {np.median(lo)*1000:5.1f}){s}"); bad += '<<<' in s or 'HEMI' in s
    print('problems:', bad)
