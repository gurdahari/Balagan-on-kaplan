"""Step 2a: Rocketbox mocap (npz from extract_clips.py) -> trimmed seamless clips on the 23-bone skeleton.

Every loop ends on a copy of its first frame:  duration = (frames-1)/fps, sample with t % duration.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
SRC_FPS = 30.0

# name in the game -> (source name without m_/f_, options)
LOCO = {'walk_neutral_1': 'walk_neutral', 'walk_neutral_2': 'walk_neutral_01', 'walk_neutral_3': 'walk_neutral_02', 'walk_fast': 'walk_fast_01',
        'walk_slow': 'walk_slow_01', 'walk_stroll': 'walk_stroll_01', 'walk_cool': 'walk_cool_01', 'walk_drunk': 'walk_drunk', 'walk_injured': 'walk_injured',
        'run_neutral_1': 'run_neutral', 'run_neutral_2': 'run_neutral_01', 'run_fast': 'run_fast_01', 'run_slow': 'run_slow_01', 'run_injured': 'run_injured',
        # so that not everybody walks alike (three of them exist only for women)
        'walk_neutral_4': 'walk_neutral_03', 'walk_neutral_5': 'walk_neutral_04', 'walk_fast_2': 'walk_fast_02', 'walk_fast_3': 'walk_fast_03', 'walk_slow_2': 'walk_slow_02',
        'walk_stroll_2': 'walk_stroll_02', 'walk_cool_2': 'walk_cool_02', 'walk_proud': 'walk_self-assured', 'walk_bruised': 'walk_bruised'}
# static clips: (source, min seconds, max seconds, activity weight); None = keep the whole take
STATIC = {
 'idle_neutral_1': ('idle_neutral_01', 5, 7, 0), 'idle_neutral_2': ('idle_neutral_03', 5, 7, 0), 'idle_neutral_3': ('idle_neutral_05', 5, 7, 0),
 'idle_look_around': ('idle_look_around_01', None), 'idle_breathe': ('idle_breathe_01', None), 'idle_waiting': ('idle_waiting_01', 6, 8, .2), 'idle_angry': ('idle_angry_01', 5, 7, .3),
 'talk_neutral_1': ('gestic_talk_neutral_01', 5, 7, .5), 'talk_neutral_2': ('gestic_talk_neutral_02', 5, 7, .5), 'talk_excited': ('gestic_talk_excited_01', 4, 7, .6), 'talk_angry': ('gestic_talk_angry_01', 4, 7, .6),
 'listen': ('gestic_listen_accept_01', None), 'laugh': ('gestic_laugh_loud', 3, 5, .6), 'phone_talk': ('cell_phone_talk_01', 5, 7, .1), 'phone_text': ('cell_phone_textmessage', 4, 6, .1),
 'cheer_1': ('cheer_01', 3, 5, .8), 'cheer_2': ('cheer_02', 3, 5, .8), 'cheer_3': ('cheer_03', None), 'cheer_4': ('cheer_04', None), 'cheer_5': ('cheer_05', None),
 'clap_1': ('claphands_01', 2, 4, .8), 'clap_2': ('claphands_02', 2, 4, .8), 'wave_1': ('wave_01', None), 'wave_2': ('wave_02', None),
 'dance_neutral': ('dancing_neutral', 4, 8, .5), 'dance_cool': ('dancing_cool', 4, 8, .5), 'dance_aggressive': ('dancing_aggressive', 4, 8, .5),
 'take_picture': ('take_picture', None), 'sit_chair': ('sit_chair_idle_neutral_01', 5, 7, .2), 'sit_table': ('sit_table_idle_neutral_01', 5, 7, .2), 'crouch_idle': ('crouch_idle', 3, 5, 0),
 'drink': ('drink_drinking', 3.5, 6, .6),
 'idle_neutral_4': ('idle_neutral_02', 6, 9, .1), 'idle_neutral_5': ('idle_neutral_09', None), 'talk_relaxed': ('gestic_talk_relaxed_01', 6, 9, .6), 'listen_2': ('gestic_listen_neutral_02', 6, 9, .4), 'think': ('gestic_thoughtful_01', 4, 7, .2),
 'laugh_low': ('gestic_laugh_low', 4, 6, .4), 'phone_listen': ('cell_phone_listen_01', 6, 9, .3), 'bag_idle': ('hold_bag_idle', 6, 9, .2), 'drink_idle': ('drink_idle', 6, 9, .2), 'work_table': ('work_table', 5, 8, .6), 'work_mid': ('work_mid', 5, 8, .5),
 # people who talk: neutral, excited, angry, cool, to somebody at the left or right, nervous, relaxed, sad, sure of themselves; and people who listen: nodding, shaking the head, cross, keen, sad
 'talk_neutral_3': ('gestic_talk_neutral_03', 6, 9, .7), 'talk_neutral_4': ('gestic_talk_neutral_04', 6, 9, .7), 'talk_neutral_5': ('gestic_talk_neutral_05', 6, 9, .7), 'talk_excited_2': ('gestic_talk_excited_02', 5, 8, .7), 'talk_angry_2': ('gestic_talk_angry_02', 5, 8, .7), 'talk_cool': ('gestic_talk_cool', 6, 9, .7),
 'talk_left': ('gestic_talk_left_01', 5, 8, .6), 'talk_right': ('gestic_talk_right_01', 5, 8, .6), 'talk_nervous': ('gestic_talk_nervous_01', 5, 8, .6), 'talk_relaxed_2': ('gestic_talk_relaxed_02', 6, 9, .6), 'talk_sad': (dict(m='gestic_talk_sad_01', f='gestic_listen_sad_01'), 5, 8, 1.), 'talk_sure': ('gestic_talk_self_assured_01', 6, 9, .7), 'talk_sure_2': ('gestic_talk_self_assured_02', 6, 9, .7),
 'talk_stressed': ('gestic_talk_femalestressed_01', 5, 8, .7), 'bag_talk': ('hold_bag_talk', 5, 8, .5), 'bag_listen': ('hold_bag_listen', 5, 8, .3), 'listen_3': ('gestic_listen_accept_03', 4, 7, .5), 'listen_4': ('gestic_listen_accept_04', 4, 7, .5), 'listen_no': (dict(m='gestic_listen_deny_03', f='gestic_listen_deny_02'), None),
 'listen_angry': ('gestic_listen_angry_01', 4, 7, .4), 'listen_excited': ('gestic_listen_excited_01', 4, 7, .5), 'listen_sad': ('gestic_listen_sad_01', 4, 7, .3), 'laugh_hard': ('gestic_laugh_extreme', 4, 7, .6), 'idle_angry_2': ('idle_angry_02', 5, 8, .5),
 'sit_relaxed': ('sit_chair_idle_relaxed_01', 7, 10, .3), 'sit_look': ('sit_chair_idle_look_around', None), 'sit_think': ('sit_chair_gestic_thoughtful', 4, 7, .2), 'sit_table_look': ('sit_table_idle_look_around', None)}
# small things people do while they stand: played once, from the neutral pose back to the neutral pose (source, first second, last second)
FIDGET = {
 'fid_scratch': ('idle_scratch_head_01', 0, 9), 'fid_stretch': ('idle_stretch_arms_01', 0, 9), 'fid_yawn': ('idle_yawn_01', dict(m=(1.6, 7.4), f=(0, 9))), 'fid_leg': ('idle_shake_leg_01', 0, 9), 'fid_face': ('idle_touch_face_01', 0, 9),
 'fid_neck': ('idle_roll_head_01', 0, 9), 'fid_hair': ('idle_touch_hair_01', 0, 9), 'fid_shift': ('idle_move_01', 0, 9), 'fid_leg2': ('idle_move_leg_01', dict(m=(0, 9), f=(1.6, 8.6))),
 'fid_look_1': ('idle_look_around_02', 0, 9), 'fid_look_2': ('idle_look_around_03', dict(m=(0, 6.2), f=(0, 9))), 'fid_shrug': ('gestic_shrug_01', 0, 9), 'fid_shrug_2': ('gestic_shrug_02', 0, 9), 'shake_head': ('gestic_listen_deny_01', .2, 2.2), 'fid_think': ('gestic_thoughtful_01', dict(m=(0, 6), f=(0, 9.5)))}

def there(raw, f):
    """the name of the npz of a take or None; some names have a suffix or a hyphen in one of the two sexes"""
    return next((q for q in (f, f + '_01', f.replace('self_a', 'self-a')) if os.path.exists(os.path.join(raw, q + '.npz'))), None)
def load(raw, name, rig):
    z = np.load(os.path.join(raw, name + '.npz')); M = z['M'].astype(float); F = len(M)
    wq = np.zeros((F, K.NB, 4)); wq[:, 0, 3] = 1; wq[:, 1:] = K.m2q(M[..., :3, :3])
    loc = K.qcontinuous(K.world_to_local(wq)); pos = M[:, 0, :3, 3] - rig.wp[1]
    return loc, pos

def center_feet(rig, rot, pos):
    """shift so the point between the feet sits where it is in the rest pose"""
    wp, _ = K.fk(rig.T, rot, pos); f = [K.BI[b] for b in ('footL', 'toeL', 'footR', 'toeR')]
    d = wp[:, f].mean(1).mean(0) - rig.wp[f].mean(0); return pos - d * [1, 0, 1]

def loco(raw, src, rig):
    rot, pos = load(raw, src, rig); F = len(rot); P = (F - 1) / SRC_FPS
    v = (pos[-1] - pos[0]) / P
    pos = pos - np.linspace(0, 1, F)[:, None] * (pos[-1] - pos[0]) * [1, 1, 1]
    pos[:, [0, 2]] -= pos[:-1, [0, 2]].mean(0)
    pos[-1] = pos[0]; rot[-1] = rot[0]
    return rot, pos, SRC_FPS, float(np.hypot(v[0], v[2]))

def cyc(rot, pos, f):
    """sample a take that is itself a closed loop at fractional (wrapping) frames"""
    F = len(rot) - 1; return K.sample(rot, pos, np.mod(np.asarray(f, float), F))

def find_loop(rig, rot, pos, dmin, dmax, act, rng=None):
    F = len(rot) - 1; wp, _ = K.fk(rig.T, rot[:F], pos[:F]); X = wp[:, 1:]
    V = (np.roll(X, -2, 0) - np.roll(X, 2, 0)) / (4 / SRC_FPS)
    w = np.ones(22); w[[16, 17, 20, 21]] = 3; w[[8, 9, 12, 13]] = 1.5          # planted feet matter most, then hands
    hs = np.linalg.norm(V[:, [9, 13]], axis=-1).mean(1); hs = np.convolve(np.r_[hs, hs, hs], np.ones(9) / 9, 'same')[F:2 * F]
    mean = hs.mean() + 1e-6; cs = np.r_[0, np.cumsum(np.r_[hs, hs])]
    best = None
    for D in range(int(dmin * SRC_FPS), min(int(dmax * SRC_FPS), F) + 1):
        dx = (np.linalg.norm(X - np.roll(X, -D, 0), axis=-1) * w).mean(1); dv = (np.linalg.norm(V - np.roll(V, -D, 0), axis=-1) * w).mean(1)
        a = (cs[np.arange(F) + D] - cs[np.arange(F)]) / D / mean
        c = dx + 0.12 * dv - act * 0.05 * np.minimum(a, 2.0)
        if rng is not None: c = np.where((np.arange(F) >= rng[0] * SRC_FPS) & (np.arange(F) + D <= rng[1] * SRC_FPS), c, 9)
        i = int(c.argmin())
        if best is None or c[i] < best[0]: best = (float(c[i]), i, D, float(dx[i]), float(dv[i]), float(a[i]))
    return best

def cut_loop(rot, pos, i, D, fps, blend=0.5):
    """section [i, i+D] of a closed take, cross-faded so that it is itself a closed loop"""
    P = D / SRC_FPS; n = max(2, int(round(P * fps))); t = np.arange(n + 1) * D / n
    r, p = cyc(rot, pos, i + t); W = min(blend * SRC_FPS, D / 3)
    k = np.clip((t - (D - W)) / W, 0, 1); k = k * k * (3 - 2 * k)
    r2, p2 = cyc(rot, pos, i + t - D)
    r = K.slerp(r, r2, np.broadcast_to(k[:, None], r.shape[:2])); p = p + (p2 - p) * k[:, None]
    r[-1] = r[0]; p[-1] = p[0]
    return r, p, n / P

# hand-picked windows (seconds in the source take) after looking at the overview sheets
PICK = {
 ('laugh','m'): dict(range=(6, 12), dur=(3.5, 5), act=.8), ('laugh','f'): dict(range=(1, 8.6), dur=(3, 5), act=1.2),
 ('phone_talk','m'): dict(range=(13.8, 29.4), dur=(5, 7), act=.3),
 ('clap_1','m'): dict(range=(.8, 4.7), dur=(2, 3.4), act=.5), ('clap_2','m'): dict(range=(1.2, 12.8), dur=(2, 4), act=.5), ('clap_1','f'): dict(range=(1.2, 14.4), dur=(2, 4), act=.5),
 ('drink','m'): dict(splice=((2.9, 5.7), (8.5, 10.7))), ('drink','f'): dict(splice=((1.7, 4.5), (6.8, 9.0))),
 ('cheer_2','m'): dict(range=(1.1, 3.0), dur=(.95, 1.7), act=.3), ('cheer_2','f'): dict(range=(5.0, 8.4), dur=(1.0, 2.6), act=.6),
 ('cheer_3','m'): dict(range=(.9, 2.9), dur=(1.0, 1.9), act=.6), ('cheer_3','f'): dict(range=(0, 3.17), dur=(2.4, 3.0), act=.6),
 ('cheer_4','m'): dict(range=(.9, 3.9), dur=(1.4, 2.8), act=.6), ('cheer_4','f'): dict(range=(1.2, 5.0), dur=(2.4, 3.6), act=.6),
 ('cheer_5','m'): dict(range=(.4, 6.0), dur=(3, 5), act=.8), ('cheer_5','f'): dict(range=(.9, 4.9), dur=(2.4, 3.8), act=.6),
 ('wave_1','f'): dict(range=(0, 3.6), dur=(2.8, 3.4), act=.2), ('wave_2','m'): dict(range=(1.2, 5.0), dur=(1.6, 3.4), act=.6), ('wave_2','f'): dict(range=(4.3, 7.0), dur=(1.2, 2.4), act=.6),
 ('dance_neutral','m'): dict(range=(3, 19.6), dur=(4, 7), act=1.2), ('dance_neutral','f'): dict(range=(2.4, 19.2), dur=(4, 7), act=1.2),
 ('take_picture','m'): dict(range=(1.8, 4.6), dur=(1.8, 2.6), act=0), ('take_picture','f'): dict(range=(1.9, 5.6), dur=(2, 3), act=0),
 ('idle_angry','f'): dict(range=(0, 23.8), dur=(4, 7), act=.8),
 ('talk_angry_2','f'): dict(range=(0, 99), dur=(4, 7), act=2.2), ('talk_excited_2','m'): dict(range=(0, 99), dur=(4, 7), act=2.2), ('talk_neutral_3','m'): dict(range=(0, 99), dur=(5, 8), act=1.6), ('talk_sure_2','f'): dict(range=(0, 99), dur=(4, 7), act=2.2),
 ('idle_neutral_5','m'): dict(range=(0, 21.6), dur=(6, 9), act=.2), ('think','m'): dict(range=(2.9, 10.8), dur=(4, 7), act=.2), ('think','f'): dict(range=(1.8, 6.0), dur=(3, 4), act=.1), ('sit_think','m'): dict(range=(3.2, 13.4), dur=(4, 7), act=.2),
 ('sit_think','f'): dict(range=(1.8, 7.3), dur=(3.4, 5), act=.1), ('work_table','m'): dict(range=(2.0, 9.6), dur=(4, 7), act=.6), ('work_table','f'): dict(range=(4.0, 24), dur=(5, 8), act=.6), ('work_mid','m'): dict(range=(3.6, 10.0), dur=(4, 6), act=.5),
 ('work_mid','f'): dict(range=(4.0, 19), dur=(5, 8), act=.5), ('phone_listen','m'): dict(range=(5, 33), dur=(6, 9), act=.3)}

def splice(rot, pos, a, b, fps, w=0.4):
    """two windows of a take joined with a cross-fade, then closed into a loop"""
    ta = np.arange(a[0], a[1], 1 / SRC_FPS) * SRC_FPS; tb = np.arange(b[0], b[1], 1 / SRC_FPS) * SRC_FPS; n = int(w * SRC_FPS)
    ra, pa = cyc(rot, pos, ta); rb, pb = cyc(rot, pos, tb); k = (np.arange(n) + .5) / n; k = k * k * (3 - 2 * k)
    rm = K.slerp(ra[-n:], rb[:n], np.broadcast_to(k[:, None], (n, K.NB))); pm = pa[-n:] * (1 - k[:, None]) + pb[:n] * k[:, None]
    r = np.concatenate([ra[:-n], rm, rb[n:]]); p = np.concatenate([pa[:-n], pm, pb[n:]])
    # close: fade the tail into the frames before the start
    m = int(.5 * SRC_FPS); r0, p0 = cyc(rot, pos, a[0] * SRC_FPS + np.arange(-m, 1)); k = np.arange(m + 1) / m; k = k * k * (3 - 2 * k)
    r[-m-1:] = K.slerp(r[-m-1:], r0, np.broadcast_to(k[:, None], (m + 1, K.NB))); p[-m-1:] = p[-m-1:] * (1 - k[:, None]) + p0 * k[:, None]
    r[-1] = r[0]; p[-1] = p[0]; P = (len(r) - 1) / SRC_FPS; N = int(round(P * fps)); r, p = K.sample(r, p, np.arange(N + 1) * (len(r) - 1) / N)
    r[-1] = r[0]; p[-1] = p[0]
    return r, p, N / P

def build(raw, rigs, log=print, fps=20, only=None):
    out = []; pick = lambda d: [(n, o) for n, o in d.items() if only is None or n in only]
    for sex, rg in rigs.items():
        for name, src in pick(LOCO):
            f = f'{sex}_{src}'
            if not os.path.exists(os.path.join(raw, f + '.npz')): log('missing', f); continue
            r, p, fp, sp = loco(raw, f, rg); out.append(dict(name=name, sex=sex, rot=r, pos=p, fps=fp, loop=True, speed=sp))
        for name, o in pick(FIDGET):
            f = f'{sex}_{o[0]}'
            if not os.path.exists(os.path.join(raw, f + '.npz')): continue
            rot, pos = load(raw, f, rg); T = (len(rot) - 1) / SRC_FPS; a, b = o[1][sex] if isinstance(o[1], dict) else o[1:]; b = min(b, T); n = int(round((b - a) * fps)); t = a + np.arange(n + 1) * (b - a) / n; r, p = K.sample(rot, pos, t * SRC_FPS)
            for k, e in ((np.clip((t - a) / .4, 0, 1), 0), (np.clip((b - t) / (.4 if b == T else .9), 0, 1), len(rot) - 1)):          # a shortened take begins and ends in the neutral pose as well
                k = k * k * (3 - 2 * k); r = K.slerp(np.broadcast_to(rot[e], r.shape), r, np.broadcast_to(k[:, None], r.shape[:2])); p = pos[e] + (p - pos[e]) * k[:, None]
            out.append(dict(name=name, sex=sex, rot=K.qcontinuous(r), pos=p - p[0] * [1, 0, 1] if name.startswith('sit') else center_feet(rg, r, p), fps=n / (b - a), loop=False, speed=0.0)); log(f'{sex}_{name:18s} from {o[0]:28s} {b-a:5.2f}s once')
        for name, o in pick(STATIC):
            f = there(raw, f'{sex}_{o[0][sex] if isinstance(o[0], dict) else o[0]}')
            if not f: log('missing', sex, o[0]); continue
            rot, pos = load(raw, f, rg); F = len(rot) - 1; pk = PICK.get((name, sex))
            if pk and 'splice' in pk: r, p, fp = splice(rot, pos, *pk['splice'], fps); info = f"splice {pk['splice']}"
            elif pk is None and (o[1] is None or F / SRC_FPS < o[1]):
                n = int(round(F / SRC_FPS * fps)); r, p = cyc(rot, pos, np.arange(n) * F / n); r = np.concatenate([r, r[:1]]); p = np.concatenate([p, p[:1]]); fp = n / (F / SRC_FPS); info = 'whole take'
            else:
                d = pk['dur'] if pk else (o[1], o[2]); b = find_loop(rg, rot, pos, d[0], d[1], pk['act'] if pk else o[3], pk['range'] if pk else None)
                r, p, fp = cut_loop(rot, pos, b[1], b[2], fps); info = f'at {b[1]/SRC_FPS:.2f}s  pose {b[3]:.3f} vel {b[4]:.3f} act {b[5]:.2f}'
            p = p - p[:-1].mean(0) * [1, 0, 1] if name.startswith('sit') else center_feet(rg, r, p)
            log(f'{sex}_{name:18s} from {f:28s} {(len(r)-1)/fp:5.2f}s of {F/SRC_FPS:5.1f}  {info}')
            out.append(dict(name=name, sex=sex, rot=r, pos=p, fps=fp, loop=True, speed=0.0))
    return out
