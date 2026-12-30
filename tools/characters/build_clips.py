"""Step 2: all clips -> game/assets/chars/clips.pack.json

usage: python build_clips.py <rawclips dir> <rawav dir> <out dir> [--only-mocap] [--quiet]

Mocap (Microsoft Rocketbox, MIT licence, trimmed and looped by clips_mocap.py) plus hand-keyed clips (clips_author.py).
The two source skeletons (man / woman) differ in proportions, so every hand-keyed clip is solved twice: the man's version is
stored with sex 'a' (usable by everybody), the woman's version with sex 'f'.  Look-up rule for the game: same name and the avatar's sex,
otherwise sex 'a', otherwise any.
"""
import numpy as np, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import rig as K, avatar_mesh as A, clips_mocap as M, pose
from pack import write_pack
REF = {'m': 'male_adult_17', 'f': 'female_adult_01'}          # bodies used for ground contact tests
FAST = {'cheer', 'clap', 'wave', 'dance'}                     # quick motions keep 24 fps, calm ones 20

class LightBody: pass
def light_body(rawav, sex, every=2):
    m = A.load(os.path.join(rawav, REF[sex] + '.npz'), 'relaxed'); s = A.split(m); i, w = A.top_weights(m['G'][s['vid']])
    b = LightBody(); b.v = s['v'][::every]; b.wi = i[::every].astype(int); b.wv = w[::every] / 255.; b.rig = m['rig']; b.grip = m['grip']; return b
def min_y(b, rot, pos): return np.concatenate([K.skin(b.v, None, b.wi, b.wv, b.rig, rot[i:i+64], pos[i:i+64])[..., 1].min(1) for i in range(0, len(rot), 64)])

def seam_smooth(rot, pos, fps, w=.2):
    """remove a velocity jump at the loop point: low-pass the frames around the seam"""
    F = len(rot) - 1; n = max(2, int(round(w * fps))); r, p = rot[:F].copy(), pos[:F].copy(); r0, p0 = r.copy(), p.copy()
    for k in range(-n, n + 1):
        a = .5 * (1 + np.cos(np.pi * k / (n + 1))); j = k % F; acc = np.zeros_like(r[0]); pa = np.zeros(3); W = 0
        for h in range(-2, 3):
            g = np.exp(-.5 * (h / 1.1) ** 2); q = r0[(j + h) % F]; q = q * np.where((q * r0[j]).sum(-1, keepdims=True) < 0, -1, 1); acc += g * q; pa += g * p0[(j + h) % F]; W += g
        q = K.qnorm(acc); r[j] = K.slerp(r0[j], q, np.full(K.NB, a)); p[j] = p0[j] * (1 - a) + pa / W * a
    return np.concatenate([r, r[:1]]), np.concatenate([p, p[:1]])

def make_solver(b, raw, sex):
    rot, pos = M.load(raw, sex + '_idle_neutral_01', b.rig); pos = M.center_feet(b.rig, rot[:1], pos[:1]); pos = pos - [0, min_y(b, rot[:1], pos)[0], 0]
    s = pose.Solver(b.rig, rot[0], pos[0], b.grip, 1.0 if sex == 'm' else .493 / .557); s.calibrate(b)
    s.loco = lambda n: M.loco(raw, f'{sex}_{n}', b.rig); s.take = lambda n: M.load(raw, f'{sex}_{n}', b.rig); s.cache = {}
    def loop(n):
        if n not in s.cache: s.cache[n] = settle(b, M.build(raw, {sex: b.rig}, lambda *a: None, 20, only={n})[0])
        return s.cache[n]
    s.loop = loop; return s
def settle(b, c):
    """last touches to a mocap clip: seams, soles exactly on the floor (the takes float or sink by a few millimetres)"""
    if c['name'] in ('idle_look_around', 'dance_neutral', 'wave_2', 'clap_1'): c['rot'], c['pos'] = seam_smooth(c['rot'], c['pos'], c['fps'])
    if (c['sex'], c['name']) in (('f', 'run_neutral_1'), ('m', 'walk_stroll_2'), ('f', 'walk_bruised')): c['rot'], c['pos'] = seam_smooth(c['rot'], c['pos'], c['fps'], .07)
    if not c['name'].startswith('sit'):
        lo = min_y(b, c['rot'][:-1], c['pos'][:-1]); d = np.percentile(lo, 12 if c['speed'] else 50); c['pos'] = c['pos'] - [0, d, 0]; c['ground'] = float(d)
    return c

def collect(raw, rawav, log=print, mocap=True, author=True, only=None):
    body = {x: light_body(rawav, x) for x in 'mf'}; rigs = {x: body[x].rig for x in 'mf'}; out = []
    if mocap:
        slow = [c for c in M.build(raw, rigs, log, 20) if c['name'].split('_')[0] not in FAST]
        quick = [c for c in M.build(raw, rigs, lambda *a: None, 24) if c['name'].split('_')[0] in FAST]
        for c in slow + quick:
            settle(body[c['sex']], c)
            c['meta'] = {}; c['src'] = 'mocap'; out.append(c)
        order = list(M.LOCO) + list(M.STATIC) + list(M.FIDGET); out.sort(key=lambda c: (order.index(c['name']), 'mf'.index(c['sex'])))
    if author:
        import clips_author as AU, clips_more, clips_fight, clips_protest, clips_guns, clips_hurt, clips_street, clips_daily, clips_scene, clips_climb, clips_holds, clips_pairs, clips_small, clips_habits
        for x in 'mf':
            s = make_solver(body[x], raw, x)
            for n, f in AU.REG.items():
                if only and n not in only: continue
                c = f(); o = s.solve(c, log is print); o = settle(body[x], o) if c.on else o; o['src'] = 'keyed'; o['sex'] = 'a' if x == 'm' else 'f'; o['skel'] = x; out.append(o)
    ref = {}
    for c in out:
        x = c.get('skel', c['sex']); c['skel'] = x; r = pose.share_twist(c['rot'], rigs[x])
        # same quaternion hemisphere for all clips, so that plain lerps between clips behave
        if x not in ref: ref[x] = pose.share_twist(M.load(raw, x + '_idle_neutral_01', rigs[x])[0][:2], rigs[x])[0]
        r = r * np.where((r[:1] * ref[x]).sum(-1, keepdims=True) < 0, -1.0, 1.0); c['rot'] = K.qcontinuous(r)
        if c['loop']: c['rot'][-1] = c['rot'][0]
        thin(c, rigs[x])
    return out, body

def thin(c, rig, tol=.0035, feet=.0025):
    """fewer frames where nobody can see it: the game blends neighbouring frames, so a calm clip keeps only as many as it needs for all joints to stay within `tol` metres (`feet`: soles must not creep); quick clips keep all"""
    rot, pos, n = c['rot'], c['pos'], len(c['rot']) - 1; W = K.fk(rig.T, rot, pos)[0]; i = np.arange(n + 1.); lim = np.full(K.NB, tol); lim[[K.BI[b] for b in ('footL', 'footR', 'toeL', 'toeR')]] = feet
    def cut(m): return K.sample(rot, pos, np.linspace(0, n, m + 1))
    def fits(m):
        r, p = cut(m); u = i * m / n; a = np.minimum(u.astype(int), m - 1); f = (u - a)[:, None]; w = K.fk(rig.T, r, p)[0]; q = K.qcontinuous(r); q = K.qnorm(q[a] * (1 - f[..., None]) + q[a + 1] * f[..., None])
        return all((np.linalg.norm(e - W, axis=-1).max(0) < lim).all() for e in (K.fk(rig.T, q, p[a] * (1 - f) + p[a + 1] * f)[0], w[a] * (1 - f[..., None]) + w[a + 1] * f[..., None]))
    lo, hi = max(3, int(n * .33)), n
    while lo < hi:
        m = (lo + hi) // 2
        if fits(m): hi = m
        else: lo = m + 1
    if hi < n * .95: T = n / c['fps']; c['rot'], c['pos'] = cut(hi); c['rot'] = K.qcontinuous(c['rot']); c['fps'] = hi / T
    if c['loop']: c['rot'][-1] = c['rot'][0]; c['pos'][-1] = c['pos'][0]
    return c

def num(x, n=4):
    if isinstance(x, dict): return {k: num(v, n) for k, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [num(v, n) for v in x]
    if isinstance(x, (float, np.floating)): return round(float(x), n)
    return x
def write(out, path):
    rot = np.concatenate([c['rot'] for c in out]); pos = np.concatenate([c['pos'] * K.REF_H / K.HEIGHT[c['skel']] for c in out]); cl = []; s = 0
    for c in out:
        F = len(c['rot']); cl.append(dict(name=c['name'], sex=c['sex'], start=s, frames=F, fps=round(c['fps'], 5), loop=bool(c['loop']), speed=round(c['speed'], 3), **num(c['meta']))); s += F
    meta = dict(bones=K.BONES, parents=K.PARENTS, refHeight=K.REF_H, sampling='duration=(frames-1)/fps; loops: the last frame equals the first, use t % duration; pos is multiplied by avatar.height/refHeight',
                lookup="avatar sex first, then 'a', then any", source='Microsoft Rocketbox mocap (MIT) + original hand-keyed clips', clips=cl)
    write_pack(path, meta, dict(rot3=K.pack_rot(rot), pos=np.round(pos * 1000).astype(np.int16)))
    return cl

if __name__ == '__main__':
    raw, rawav, dst = sys.argv[1:4]; log = (lambda *a: None) if '--quiet' in sys.argv else print
    only = [a[7:].split(',') for a in sys.argv if a.startswith('--only=')]                          # --only=name,name: a small pack with these authored clips, to check them quickly
    out, _ = collect(raw, rawav, log, not only, '--only-mocap' not in sys.argv, only[0] if only else None); cl = write(out, os.path.join(dst, 'clips.pack.json'))
    print(len(cl), 'clips', sum(c['frames'] for c in cl), 'frames', os.path.getsize(os.path.join(dst, 'clips.pack.json')) / 1e6, 'MB')
