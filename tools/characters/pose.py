"""Procedural animation kit for the 23-bone skeleton: key-framed channels + two-bone IK, solved with numpy.

A clip is a set of channels, each with its own keys  [(time, value), ...]  interpolated by a shape-preserving cubic
(eases in and out at extremes, never overshoots), periodic for loops.  All angles in degrees, all lengths in metres
for the reference man; the woman's version is solved on her own skeleton.

Semantic axes: +X the character's left, +Y up, +Z forward.  Rotations are (pitch, yaw, roll) = (lean forward, turn left, tilt right).

Channels
  pel   pelvis offset from the idle pose, or from meta `hip` (absolute pelvis position of seated clips)   pelr  pelvis rotation                chest  chest relative to pelvis
  head  head relative to `headref` (0 = chest, 1 = world) neck share is automatic              shl/shr extra shoulder (raise, forward)
  lh/rh hand target position   lhf/rhf finger direction   lhp/rhp palm direction               lhe/rhe elbow pole   lhw/rhw IK weight 0..1
        frame of lh.. = clip.frame['lh'] : chest | up (chest position, world axes) | pelvis | head | world ; `grip` clips give the grip centre instead of the wrist (hands in `exact`: lhp/rhp = the x axis bodies.js gives to a thing in this hand) and
        lha/rha = axis of the held pole (towards the thumb) instead of the finger direction
        lh2, lh2f, lh2p + lhm: a second track in clip.frame['lh2'], blended in by lhm (0..1); e.g. first track planted in the world, second relative to the chest
        lhs/rhs = elbow freedom in degrees: the elbow is turned around the line shoulder - hand by up to this angle to untwist the forearm
        lhauto/rhauto 0..1 = let the hand turn around the held pole so that the wrist stays straight
  lf/rf foot (x, y, z, toe-out yaw, pitch, roll): x,z = where the ankle would be if the foot stood flat; pitch>0 rolls over the ball, <0 over the heel; roll>0 sole faces outward
  lft/rft toe bend, lfk/rfk knee pole yaw offset, lfw/rfw foot IK weight
        lf2/rf2 + lfm/rfm: a second track in the pelvis frame (ankle x, y, z, toe-out yaw, pitch), blended in by lfm (0..1)
`clip.ends` = [('start' or 'end', loop, seconds)]: the clip leaves (until ..) or reaches (from ..) exactly the first picture of that mocap loop
feet may have the value 'end' = the ordinary stance at the end of the way (`move`, `path`); `clip.spin` = f(t) -> quaternions that turn the whole body in world axes on top of `pelr`
`clip.on` = name of a mocap loop of the pack (standing, walking or sitting) that moves everything without a channel; then all key times are shares of the loop (0..1)
Meta `move` [x, y, z] (linear over the clip) or `path` [[t, x, z], ...] (piecewise linear): way of the root; all keys are then written in fixed ground coordinates;
meta `turn` [[t, degrees], ...]: the same for the direction the person looks in (+ = to the own left)
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
B = K.BI
TAU = 2 * np.pi

def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def smooth(x, a=0., b=1.):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def pchip(ts, vs, t, period=None):
    """shape preserving cubic through keys; ts [n], vs [n,d]"""
    ts = np.asarray(ts, float); vs = np.asarray(vs, float)
    if vs.ndim == 1: vs = vs[:, None]
    if len(ts) == 1: return np.repeat(vs, len(t), 0)
    if period:
        # drop a duplicate closing key, wrap two keys on each side
        if abs(ts[-1] - ts[0] - period) < 1e-6: ts, vs = ts[:-1], vs[:-1]
        n = len(ts)
        if n == 1: return np.repeat(vs, len(t), 0)
        k = np.arange(-3, n + 3); ts2 = ts[k % n] + period * (k // n); vs2 = vs[k % n]
        ts, vs = ts2, vs2; t = ts[3] + np.mod(np.asarray(t) - ts[3], period)
    h = np.diff(ts)[:, None]; d = np.diff(vs, axis=0) / h; m = np.zeros_like(vs)
    w1 = 2 * h[1:] + h[:-1]; w2 = h[1:] + 2 * h[:-1]
    with np.errstate(divide='ignore', invalid='ignore'):
        mm = np.where(d[1:] * d[:-1] > 0, (w1 + w2) / (w1 / d[:-1] + w2 / d[1:]), 0.0)
    m[1:-1] = np.nan_to_num(mm)
    i = np.clip(np.searchsorted(ts, t, side='right') - 1, 0, len(ts) - 2); H = h[i]; u = np.clip((np.asarray(t)[:, None] - ts[i][:, None]) / H, 0, 1)
    u2 = u * u; u3 = u2 * u
    return (2*u3 - 3*u2 + 1) * vs[i] + (u3 - 2*u2 + u) * H * m[i] + (-2*u3 + 3*u2) * vs[i+1] + (u3 - u2) * H * m[i+1]

class Clip:
    def __init__(s, name, T, fps=24, loop=False, frame=None, speed=0.0, **meta):
        s.name, s.T, s.fps, s.loop, s.speed = name, T, fps, loop, speed; s.ch = {}; s.fn = {}; s.meta = meta
        s.frame = {'lh': 'chest', 'rh': 'chest'}; s.frame.update(frame or {}); s.base = None; s.ends = []; s.grip = set(); s.exact = set(); s.ground = None; s.scale_world = False; s.hand_floor = False; s.walk = None; s.gait = None; s.prop = None; s.extra = []; s.points = {}; s.fem = {}; s.spin = None; s.on = None; s.follow = False
    def k(s, ch, *keys):
        """keys: (t, value) pairs or a single constant value"""
        if len(keys) == 1 and not (isinstance(keys[0], tuple) and len(keys[0]) == 2 and np.ndim(keys[0][1]) > 0): keys = [(0.0, keys[0])]
        s.ch[ch] = [(float(t), v) for t, v in keys]; return s
    def add(s, ch, f): s.fn.setdefault(ch, []).append(f); return s          # f(t) -> [F,d] added on top
    def osc(s, ch, amp, n=1, ph=0.0):
        """amp * sin(2 pi (n t/T + ph)), n whole cycles per loop"""
        a = np.asarray(amp, float); return s.add(ch, lambda t: np.sin(TAU * (n * t / s.T + ph))[:, None] * a)
    def has(s, ch): return ch in s.ch or ch in s.fn
    def get(s, ch, t, default=None, res=None):
        if ch in s.ch:
            ks = [(q, res(v) if (res and isinstance(v, str)) else v) for q, v in s.ch[ch]]
            v = pchip([q for q, _ in ks], [np.atleast_1d(np.asarray(x, float)) for _, x in ks], t, s.T if s.loop else None)
        elif default is None: return None
        else: v = np.repeat(np.atleast_1d(np.asarray(default, float))[None], len(t), 0)
        for f in s.fn.get(ch, []): v = v + f(t)
        return v

def frame_from(x, y):
    """columns [x, y', x*y'] with y' the part of y orthogonal to x -> quaternion"""
    x = unit(x); y = unit(y - (y * x).sum(-1, keepdims=True) * x); return K.m2q(np.stack([x, y, np.cross(x, y)], -1))

class Solver:
    def __init__(s, rig, base_rot, base_pos, grip, arm_scale=1.0):
        """base = natural idle pose (local quats [23,4], pelvis offset [3]) ; grip = {'L':{'p','axis'},'R':..}"""
        s.rig, s.grip, s.arm_scale = rig, grip, arm_scale; s.base_rot, s.base_pos = base_rot, base_pos
        wp, wq = K.fk(rig.T, base_rot[None], base_pos[None]); s.bp, s.bq = wp[0], wq[0]
        s.sh0 = (s.bp[B['armL']] + s.bp[B['armR']]) / 2                       # origin of the chest frame
        s.leg = {}; s.arm = {}
        for S in 'LR': s.leg[S] = (np.linalg.norm(rig.T[B['calf'+S]]), np.linalg.norm(rig.T[B['foot'+S]])); s.arm[S] = (np.linalg.norm(rig.T[B['fore'+S]]), np.linalg.norm(rig.T[B['hand'+S]]))
        s.ankle_h = rig.wp[B['footL']][1] - 0.0005; s.ball = rig.T[B['toeL']][1]; s.heel = 0.06
        s.foot_flat = frame_from(np.array([0, -1., 0]), np.array([0, 0, 1.]))      # bone X down, Y forward
        s.toe_flat = frame_from(np.array([0, 0, 1.]), np.array([0, 1., 0]))
        s.foot0 = {S: s.read_foot(s.bp, s.bq, S) for S in 'LR'}
        s.log = []; s.body = None
    def calibrate(s, body):
        """body = light skinned mesh (v, wi, wv): used for floor contact; also puts the soles exactly on y = 0"""
        s.body = body; q = np.repeat(s.bq[None], 1, 0).copy()
        for S in 'LR': q[:, B['foot'+S]] = s.foot_flat; q[:, B['toe'+S]] = s.toe_flat
        dom = body.wi[np.arange(len(body.v)), body.wv.argmax(1)]; lo = []
        for S in 'LR':
            k = np.isin(dom, [B['foot'+S], B['toe'+S]]); d = K.qmul(s.foot_flat, K.qconj(s.rig.wq[B['foot'+S]])); y = K.qrot(np.broadcast_to(d, (k.sum(), 4)), body.v[k] - s.rig.wp[B['foot'+S]])[:, 1]; lo.append(y.min())
        s.ankle_h = -min(lo) - .001; s.hands = {S: np.flatnonzero(np.isin(dom, [B['hand'+S]])) for S in 'LR'}; s.palm_r = .018
    def read_foot(s, wp, wq, S):
        """world pose -> (x, y, z, toe-out yaw, pitch, roll) of the foot channel; flat feet only"""
        y = K.qrot(wq[..., B['foot'+S], :], np.array([0, 1., 0])); yaw = np.degrees(np.arctan2(y[..., 0], y[..., 2])) * (1 if S == 'L' else -1)
        p = wp[..., B['foot'+S], :]; return np.stack([p[..., 0], p[..., 1] * 0, p[..., 2], yaw, yaw * 0, yaw * 0], -1)

    # ---- frames
    def frames(s, W, Q, Sm):
        return {'world': (np.zeros_like(W[:, 0]), np.broadcast_to([0, 0, 0, 1.], Q[:, 0].shape)),
                'pelvis': (W[:, 1], Sm[:, 1]), 'head': (W[:, B['head']], Sm[:, B['head']]),
                'chest': (W[:, B['spine2']] + K.qrot(Sm[:, B['spine2']], np.broadcast_to(s.sh0 - s.bp[B['spine2']], W[:, 0].shape)), Sm[:, B['spine2']]),
                'up': (W[:, B['spine2']] + K.qrot(Sm[:, B['spine2']], np.broadcast_to(s.sh0 - s.bp[B['spine2']], W[:, 0].shape)), np.broadcast_to([0, 0, 0, 1.], Q[:, 0].shape))}
    def home(s, S, what, frame, legless=False):
        """base-pose hand expressed in a frame: 'pos', 'f' (fingers), 'p' (palm), 'grip' (centre of a held pole) or 'a' (its axis)"""
        W, Q = s.bp[None], s.bq[None]; Sm = np.broadcast_to([0, 0, 0, 1.], Q.shape); o, q = s.frames(W, Q, Sm)[frame]; j = B['hand'+S]
        v = W[:, j] - o if what == 'pos' else s.palm(W, Q, S) - o if what == 'grip' else K.qrot(Q[:, j], np.array([[1., 0, 0]] if what == 'f' else [[0, 1., 0]] if what == 'p' else [s.grip[S]['axis']]))
        return K.qrot(K.qconj(q), v)[0]

    def sole_level(s, rot, pos):
        b = s.body; lo = K.skin(b.v, None, b.wi, b.wv, s.rig, rot, pos)[..., 1].min(1); return float(np.percentile(lo[:-1], 12))
    def palm(s, W, Q, S):
        j = B['hand'+S]; return W[:, j] + K.qrot(Q[:, j], np.broadcast_to(s.grip[S]['p'], W[:, j].shape))
    def prop_transform(s, c, W, Q, o):
        """rigid attachment (p, q) of a thing in the local space of its bone, averaged over the clip (or at its 'time'); 'local' = fixed place in the axes of the resting bone"""
        o = dict(o); bone = o['bone']; j = B[bone]; F = len(W); f = slice(None) if 'time' not in o else slice(int(round(o['time'] / c.T * (F - 1))), None); f = f if 'time' not in o else slice(f.start, f.start + 1)
        z = np.broadcast_to(np.asarray(o.pop('fwd', (0, 0, 1.)), float), (F, 3)); y = np.broadcast_to(np.asarray(o.pop('up', (0, 1., 0)), float), (F, 3)); at = o.pop('at', None); o.pop('time', None)
        if bone in ('handL', 'handR'):
            S = bone[-1]; p = np.asarray(s.grip[S]['p'], float)
            if ('lh' if S == 'L' else 'rh') in c.grip and not o.pop('free', False): y = K.qrot(Q[:, j], np.broadcast_to(s.grip[S]['axis'], (F, 3)))
            if 'offset' in o: p = p + np.asarray(o.pop('offset'), float)
            if 'mid' in o:                                                            # held by both hands: offset from the point between the palms, in chest axes
                D = K.qmul(Q[:, B['spine2']], K.qconj(np.broadcast_to(s.bq[B['spine2']], (F, 4)))); m = (s.palm(W, Q, 'L') + s.palm(W, Q, 'R')) / 2 + K.qrot(D, np.broadcast_to(np.asarray(o.pop('mid'), float), (F, 3)))
                p = K.qrot(K.qconj(Q[:, j]), m - W[:, j])[f].mean(0); y, z = K.qrot(D, y), K.qrot(D, z)
            if at is not None:                                                        # fixed offset from the palm in world axes, e.g. a camera on the shoulder
                p = K.qrot(K.qconj(Q[:, j]), s.palm(W, Q, S) + np.asarray(at, float) - W[:, j])[f].mean(0)
        elif 'local' in o:
            D = K.qmul(Q[:, j], K.qconj(np.broadcast_to(s.rig.wq[j], (F, 4)))); p = K.qrot(K.qconj(np.broadcast_to(s.rig.wq[j], (F, 4))), np.broadcast_to(np.asarray(o.pop('local'), float), (F, 3)))[0]; y, z = K.qrot(D, y), K.qrot(D, z)
        elif at is None:                                                              # something carried between both hands
            m = (s.palm(W, Q, 'L') + s.palm(W, Q, 'R')) / 2; up = K.qrot(K.qmul(Q[:, B['spine2']], K.qconj(np.broadcast_to(s.bq[B['spine2']], (F, 4)))), np.broadcast_to(np.asarray(o.pop('lift', (0, 0, 0)), float), (F, 3)))
            y = K.qrot(K.qmul(Q[:, B['spine2']], K.qconj(np.broadcast_to(s.bq[B['spine2']], (F, 4)))), y); z = K.qrot(K.qmul(Q[:, B['spine2']], K.qconj(np.broadcast_to(s.bq[B['spine2']], (F, 4)))), z)
            p = K.qrot(K.qconj(Q[:, j]), m + up - W[:, j])[f].mean(0); o['span'] = float(np.linalg.norm(s.palm(W, Q, 'L') - s.palm(W, Q, 'R'), axis=-1)[f].mean())
        else: p = K.qrot(K.qconj(Q[:, j]), np.asarray(at, float) - W[:, j])[f].mean(0)
        yl = unit(K.qrot(K.qconj(Q[:, j]), y)[f].mean(0)); zl = unit(K.qrot(K.qconj(Q[:, j]), z)[f].mean(0))
        if o['kind'] in ('launcher', 'pistol', 'megaphone'): yl = unit(yl - (zl @ yl) * zl)       # the barrel points exactly forward, the handle may lean
        else: zl = unit(zl - (zl @ yl) * yl)
        q = K.m2q(np.stack([np.cross(yl, zl), yl, zl], -1))
        o.update(p=p.tolist(), q=q.tolist()); return o

    def two_bone(s, A, C, l1, l2, pole, X1=None):
        """A root joint, C target; returns mid joint, reached target, stretch ratio"""
        d = C - A; L = np.linalg.norm(d, axis=-1, keepdims=True); mx = (l1 + l2) * 0.9985; st = L / (l1 + l2)
        # soft limit: ease into full extension instead of popping
        k = 0.96 * (l1 + l2); over = L > k; Ls = np.where(over, k + (mx - k) * (1 - np.exp(-(L - k) / (mx - k + 1e-9))), L); Ls = np.maximum(Ls, abs(l1 - l2) * 1.05 + .02)
        d = d / (L + 1e-9); C2 = A + d * Ls
        a = (l1 * l1 - l2 * l2 + Ls * Ls) / (2 * Ls); h = np.sqrt(np.maximum(l1 * l1 - a * a, 0))
        p = pole - (pole * d).sum(-1, keepdims=True) * d; p = unit(p)
        return A + d * a + p * h, C2, st[..., 0]
    def shoulder(s, Wc, Ssp, Bc, P, S, ex):
        """shoulder joint after the scapula has followed the hand target P"""
        ja = B['arm'+S]; sg = 1 if S == 'L' else -1; r = np.broadcast_to(s.rig.T[ja], P.shape); sh = Wc + K.qrot(K.qmul(Ssp, Bc), r); dl = K.qrot(K.qconj(Ssp), P - sh) / sum(s.arm[S])
        up = 24 * smooth(dl[:, 1], -.45, 1.0) + ex[:, 0]; fw = 13 * np.clip(dl[:, 2], -.6, 1.0) + 8 * smooth(-sg * dl[:, 0], 0, .8) + (ex[:, 1] if ex.shape[1] > 1 else 0)
        return Wc + K.qrot(K.qmul(K.qmul(Ssp, K.qmul(K.qaxis([0, 1., 0], -sg * fw), K.qaxis([0, 0, 1.], sg * up))), Bc), r)
    def limb(s, A, M, C, pole):
        """bone rotations of a hinge limb: X along the bone, Z = hinge axis (same rule for elbows and knees in this rig)"""
        z = np.cross(unit(C - A), unit(pole)); q = []
        for x in (unit(M - A), unit(C - M)):
            zz = unit(z - (z * x).sum(-1, keepdims=True) * x); q.append(K.m2q(np.stack([x, np.cross(zz, x), zz], -1)))
        return q

    def relax(s, sh, P0, l1, l2, pole, hq0, S, most, loop, ax=None, gp=None):
        """Natural arm for a hand whose place is fixed.  The elbow may turn around the line shoulder - hand by `most` degrees and, when the hand holds a
        pole (`ax` = its axis, `gp` = grip centre in hand space), the hand may turn around the pole.  Best smooth way through all sampled combinations:
        little forearm twist, little wrist bend, no sudden changes; both ends stay close to the best standing pose.  Returns hand rotation, wrist position, elbow pole"""
        F = len(sh); ph = np.linspace(-most, most, 13); th = np.arange(0, 360, 7.5) if ax is not None else np.zeros(1); nt = len(th); C = np.zeros((F, nt, 13)); hr = s.rig.R[B['hand'+S]]
        def arm(a, b):
            hq = K.qmul(K.qaxis(ax, a), hq0) if ax is not None else hq0; P = P0 - K.qrot(hq, np.broadcast_to(gp, (F, 3))) if ax is not None else P0; d = unit(P - sh); p0 = unit(pole - (pole * d).sum(-1, keepdims=True) * d); return hq, P, K.qrot(K.qaxis(d, b), p0)
        for i, a in enumerate(th):
            for j, b in enumerate(ph):
                hq, P, pl = arm(np.full(F, a), np.full(F, b)); M, C2, _ = s.two_bone(sh, P, l1, l2, pl); q = K.qmul(K.qconj(s.limb(sh, M, C2, pl)[1]), hq)
                tw = np.degrees(2 * np.arctan2(q[:, 0], q[:, 3]) - 2 * np.arctan2(hr[0], hr[3])); tw = np.abs((tw + 180) % 360 - 180); x = K.qrot(q, np.array([1., 0, 0]))[:, 0]; be = np.degrees(np.arccos(np.clip(x, -1, 1)))
                C[:, i, j] = (np.maximum(tw - 30, 0) / 40) ** 2 + (np.maximum(be - 15, 0) / 35) ** 2 + .6 * (b / 45) ** 2
        if not loop: C[0] *= 25; C[-1] *= 25
        dt = (th[:, None] - th[None] + 180) % 360 - 180; Dt = (dt / 22.) ** 2; Dp = ((ph[:, None] - ph[None]) / 9.) ** 2; X = np.concatenate([C] * 3) if loop else C; cost = X[0].copy(); bk = []
        for r in X[1:]:
            m = cost[:, :, None] + Dp[None]; k1 = m.argmin(1); c1 = m.min(1); m = c1[:, None, :] + Dt[:, :, None]; k0 = m.argmin(0); cost = m.min(0) + r; bk.append((k0, k1))
        i, j = np.unravel_index(cost.argmin(), cost.shape); path = [(i, j)]
        for k0, k1 in bk[::-1]: i2 = k0[i, j]; j2 = k1[i2, j]; i, j = i2, j2; path.append((i, j))
        path = np.array(path[::-1]); a = np.degrees(np.unwrap(np.radians(th[path[:, 0]]))); b = ph[path[:, 1]]; k = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2); k /= k.sum()
        sm = lambda v: np.convolve(np.pad(v, 4, 'edge'), k, 'valid'); a, b = sm(a), sm(b)
        if loop: a, b = a[F:2 * F], b[F:2 * F]; a[-1] = a[0]; b[-1] = b[0]
        return arm(a, b)

    def solve(s, c, verbose=True):
        rig = s.rig
        if c.on:
            # laid over a finished mocap loop of the pack: what has no channel moves as recorded; the keys are shares of the loop (0..1); hand frames follow the recorded chest and head
            o = s.loop(c.on); r0, p0, f0 = o['rot'], o['pos'], o['fps']; c.T = (len(r0) - 1) / f0; c.fps = f0; c.speed = o['speed']; c.follow = True; c.base = lambda s_, t_: K.sample(r0, p0, np.minimum(t_ * f0, len(r0) - 1)); c.ch = {k: [(q * c.T, v) for q, v in ks] for k, ks in c.ch.items()}
        if c.walk:
            # legs, hips and spine come from a mocap walk cycle of this skeleton
            wr, wpos, wf, wv = s.loco(c.walk); c.T = (len(wr) - 1) / wf; c.fps = wf; c.speed = wv; wpos = wpos - [0, s.sole_level(wr, wpos), 0]; c.base = lambda s_, t_: K.sample(wr, wpos, t_ * wf)
        if c.gait:
            # the same with a redirected stride (clips_gait.py)
            import clips_gait
            gait = dict(dict(fps=c.fps), **c.gait)
            if rig.sex == 'f': gait.update({k: gait.get(k, 0) + v for k, v in c.fem.get('gait', {}).items()})
            wr, wpos, wf, wv = clips_gait.build(s, **gait); c.T = (len(wr) - 1) / wf; c.fps = wf; c.speed = wv; c.base = lambda s_, t_: K.sample(wr, wpos, np.minimum(t_ * wf, len(wr) - 1))
        F = max(2, int(round(c.T * c.fps)) + 1); t = np.linspace(0, c.T, F); fps = (F - 1) / c.T; I4 = np.array([0, 0, 0, 1.])
        # ---- base motion (static idle or a mocap loop)
        if c.base is None: rot0 = np.repeat(s.base_rot[None], F, 0); pos0 = np.repeat(s.base_pos[None], F, 0)
        else: rot0, pos0 = c.base(s, t)
        BW, BQ = K.fk(rig.T, rot0, pos0); warn = {}
        # keys of clips with `move` are written in fixed ground coordinates; the game moves the root linearly by `move`
        trav = (t / c.T)[:, None] * np.asarray(c.meta.get('move', (0, 0, 0)), float)
        if 'path' in c.meta: q = np.asarray(c.meta['path'], float); trav = trav + np.stack([np.interp(t, q[:, 0], q[:, 1]), 0 * t, np.interp(t, q[:, 0], q[:, 2])], -1)
        fem = c.fem if rig.sex == 'f' else {}                                                            # corrections for the shorter arms and the longer legs of a woman, {channel: offset or function of time}
        def g(ch, d=None, **k): v = c.get(ch, t, d, **k); return v if v is None or ch not in fem else v + np.asarray(fem[ch](t) if callable(fem[ch]) else fem[ch], float)
        E = lambda a: K.euler(a[:, 0], a[:, 1], a[:, 2])
        lift = {'lh': 0.0, 'rh': 0.0}; need = c.ground is not None or c.hand_floor
        for it in range(5 if need else 1):
            dy = 0 if it == 0 else dy
            Sm = np.broadcast_to(I4, (F, K.NB, 4)).copy(); W = np.zeros((F, K.NB, 3)); Q = BQ.copy()
            pel = g('pel', (0, 0, 0)) - trav; W[:, 1] = (np.asarray(c.meta['hip'], float) if 'hip' in c.meta else BW[:, 1]) + pel + np.array([0, 1., 0]) * (dy if it else 0)
            Sm[:, 1] = E(g('pelr', (0, 0, 0))); Sm[:, 1] = K.qmul(c.spin(t), Sm[:, 1]) if c.spin else Sm[:, 1]; Q[:, 1] = K.qmul(Sm[:, 1], BQ[:, 1])
            chest = g('chest', (0, 0, 0)); par = 1
            for b, w in (('spine', .30), ('spine1', .35), ('spine2', .35)):
                j = B[b]; Sm[:, j] = K.qmul(Sm[:, par], E(chest * w)); Q[:, j] = K.qmul(Sm[:, j], BQ[:, j]); W[:, j] = W[:, par] + K.qrot(Q[:, par], np.broadcast_to(rig.T[j], (F, 3))); par = j
            hr = np.clip(g('headref', 0.7), 0, 1)[:, 0]; ref = K.slerp(Sm[:, par], np.broadcast_to(I4, (F, 4)), hr)
            H = K.qmul(ref, E(g('head', (0, 0, 0)))); jn, jh = B['neck'], B['head']
            Sm[:, jn] = K.slerp(Sm[:, par], H, np.full(F, .45)); Sm[:, jh] = H
            for j in (jn, jh): Q[:, j] = K.qmul(Sm[:, j], BQ[:, j]); W[:, j] = W[:, K.PARENTS[j]] + K.qrot(Q[:, K.PARENTS[j]], np.broadcast_to(rig.T[j], (F, 3)))
            fr = s.frames(W, Q, K.qmul(Q, K.qconj(np.broadcast_to(s.bq, Q.shape))) if c.follow else Sm)
            for S, sg, h in (('L', 1, 'lh'), ('R', -1, 'rh')):
                jc, ja, jf, jw = [B[n+S] for n in ('clav', 'arm', 'fore', 'hand')]; sp = B['spine2']; Ssp = Sm[:, sp]
                # arm that simply follows the chest
                W[:, jc] = W[:, sp] + K.qrot(Q[:, sp], np.broadcast_to(rig.T[jc], (F, 3)))
                fk = {}
                for j in (jc, ja, jf, jw): fk[j] = K.qmul(Ssp, BQ[:, j])
                ik = c.has(h); ex = g('sh'+h[0], (0, 0))
                if ik:
                    o, q = fr[c.frame[h]]; sc = s.arm_scale if (c.frame[h] != 'world') else (s.arm_scale if c.scale_world else 1.0)
                    fc = c.frame.get(h+'d', c.frame[h]); qd = fr[fc][1]
                    ps = g(h, res=lambda v: s.home(S, 'grip' if h in c.grip else 'pos', c.frame[h]) / sc); P = o + K.qrot(q, ps * sc) - (trav if c.frame[h] == 'world' else 0) + np.array([0, 1., 0]) * lift[h]
                    palm = K.qrot(qd, unit(g(h+'p', res=lambda v: s.home(S, 'p', fc)))) if c.has(h+'p') else None
                    if h in c.grip:
                        ax = K.qrot(qd, unit(g(h+'a', res=lambda v: s.home(S, 'a', fc)))); gp, ga = s.grip[S]['p'], s.grip[S]['axis']; lq = frame_from(ga, np.cross(ga, [1., 0, 0]) if h in c.exact else np.array([0, 1., 0])); hq = K.qmul(frame_from(ax, palm), K.qconj(lq))
                        P0 = P; P = P0 - K.qrot(hq, np.broadcast_to(gp, (F, 3))); aw = g(h+'auto', 0.0)[:, 0]
                        if aw.max() > 0 and c.has(h+'s'):
                            hq0 = hq
                            for _ in range(2):                                      # the shoulder follows the wrist a little
                                sh = s.shoulder(W[:, jc], Ssp, BQ[:, jc], P, S, ex); hq, P, rp = s.relax(sh, P0, *s.arm[S], K.qrot(fr[c.frame.get(h+'e', 'chest')][1], unit(g(h+'e', (sg * .45, -.8, -.45)))), hq0, S, float(g(h+'s').max()), c.loop, ax, np.asarray(gp, float))
                        elif aw.max() > 0:
                            # the hand may turn around the pole: pick the turn that keeps the wrist straight
                            sh = W[:, jc] + K.qrot(K.qmul(Ssp, BQ[:, jc]), np.broadcast_to(rig.T[ja], (F, 3))); pole = K.qrot(fr[c.frame.get(h+'e', 'chest')][1], unit(g(h+'e', (sg * .45, -.8, -.45)))); hq0 = hq
                            for _ in range(4):
                                Mj, C2, _s = s.two_bone(sh, P, *s.arm[S], pole); fd = unit(C2 - Mj); x0 = K.qrot(hq0, np.array([1., 0, 0])); xp = x0 - ax * (x0 * ax).sum(-1, keepdims=True)
                                th = np.degrees(np.arctan2((fd * np.cross(ax, xp)).sum(-1), (fd * xp).sum(-1))) * aw; hq = K.qmul(K.qaxis(ax, th), hq0); P = P0 - K.qrot(hq, np.broadcast_to(gp, (F, 3)))
                    elif palm is not None: hq = frame_from(K.qrot(qd, unit(g(h+'f', res=lambda v: s.home(S, 'f', fc)))), palm)
                    else: hq = None
                    if c.has(h+'m'):
                        # second track in another frame, blended by h+'m' (0 = first track, 1 = second track)
                        f2 = c.frame[h+'2']; o2, q2_ = fr[f2]; sc2 = s.arm_scale if f2 != 'world' else 1.0; m2 = np.clip(g(h+'m'), 0, 1)
                        P2 = o2 + K.qrot(q2_, g(h+'2', res=lambda v: s.home(S, 'pos', f2) / sc2) * sc2) - (trav if f2 == 'world' else 0)
                        P2 = P2 + np.array([0, 1., 0]) * lift[h]; P = P * (1 - m2) + P2 * m2
                        hq2 = frame_from(K.qrot(q2_, unit(g(h+'2f', res=lambda v: s.home(S, 'f', f2)))), K.qrot(q2_, unit(g(h+'2p', res=lambda v: s.home(S, 'p', f2)))))
                        hq = K.slerp(hq, hq2, m2[:, 0])
                    # scapula: raise and protract with the reach
                    sh = W[:, jc] + K.qrot(K.qmul(Ssp, BQ[:, jc]), np.broadcast_to(rig.T[ja], (F, 3))); L = sum(s.arm[S]); dl = K.qrot(K.qconj(Ssp), P - sh) / L
                    up = 24 * smooth(dl[:, 1], -.45, 1.0) + ex[:, 0]; fw = 13 * np.clip(dl[:, 2], -.6, 1.0) + 8 * smooth(-sg * dl[:, 0], 0, .8) + (ex[:, 1] if ex.shape[1] > 1 else 0)
                else: up = ex[:, 0]; fw = ex[:, 1] if ex.shape[1] > 1 else ex[:, 0] * 0
                D = K.qmul(K.qaxis([0, 1., 0], -sg * fw), K.qaxis([0, 0, 1.], sg * up)); Sc = K.qmul(Ssp, D); wt = np.clip(g(h+'w', 1.0), 0, 1)[:, 0] if ik else np.zeros(F)
                if ik: Sc = K.slerp(Ssp, Sc, wt)
                Q[:, jc] = K.qmul(Sc, BQ[:, jc]); W[:, ja] = W[:, jc] + K.qrot(Q[:, jc], np.broadcast_to(rig.T[ja], (F, 3)))
                if ik:
                    pole = K.qrot(fr[c.frame.get(h+'e', 'chest')][1], unit(g(h+'e', (sg * .45, -.8, -.45))))
                    l1, l2 = s.arm[S]
                    if c.has(h+'s') and hq is not None: pole = rp if h in c.grip and aw.max() > 0 else s.relax(W[:, ja], P, l1, l2, pole, hq, S, float(g(h+'s').max()), c.loop)[2]
                    Mj, C2, st = s.two_bone(W[:, ja], P, l1, l2, pole); q1, q2 = s.limb(W[:, ja], Mj, C2, pole)
                    if hq is None: hq = K.qmul(q2, np.broadcast_to(K.qmul(K.qconj(s.bq[jf]), s.bq[jw]), (F, 4)))
                    if h not in c.grip:
                        # soft wrist limit: hands never fold further than about 85 degrees
                        xf = K.qrot(q2, np.array([1., 0, 0])); xh = K.qrot(hq, np.array([1., 0, 0])); an = np.degrees(np.arccos(np.clip((xf * xh).sum(-1), -1, 1))); lim = np.where(an > 58, 58 + 27 * (1 - np.exp(-(an - 58) / 27)), an)
                        axw = np.cross(xh, xf); axw = np.where(np.linalg.norm(axw, axis=-1, keepdims=True) > 1e-6, axw, np.array([0, 1., 0])); hq = K.qmul(K.qaxis(axw, an - lim), hq)
                    if (st * (wt > .9)).max() > 1.0: warn[h+' reach'] = round(float((st * (wt > .9)).max()), 3)
                    for j, qq in ((ja, q1), (jf, q2), (jw, hq)): Q[:, j] = K.slerp(fk[j], qq, wt)
                else:
                    for j in (ja, jf, jw): Q[:, j] = fk[j]
                W[:, jf] = W[:, ja] + K.qrot(Q[:, ja], np.broadcast_to(rig.T[jf], (F, 3))); W[:, jw] = W[:, jf] + K.qrot(Q[:, jf], np.broadcast_to(rig.T[jw], (F, 3)))
            for S, sg, f in (('L', 1, 'lf'), ('R', -1, 'rf')):
                jt, jk, ja, jo = [B[n+S] for n in ('thigh', 'calf', 'foot', 'toe')]
                W[:, jt] = W[:, 1] + K.qrot(Q[:, 1], np.broadcast_to(rig.T[jt], (F, 3)))
                if c.has(f):
                    v = g(f, res=lambda x: s.foot0[S] + (np.r_[trav[-1], 0, 0, 0] if x == 'end' else 0)); yaw = v[:, 3] * sg; qy = K.qaxis([0, 1., 0], yaw); rl = v[:, 5] * sg
                    R = K.qmul(qy, K.qmul(K.qaxis([1., 0, 0], v[:, 4]), K.qaxis([0, 0, 1.], rl)))
                    piv = np.where(v[:, 4:5] >= 0, np.array([[0, -s.ankle_h, s.ball]]), np.array([[0, -s.ankle_h, -s.heel]]))
                    flat = np.stack([v[:, 0], v[:, 1] + s.ankle_h, v[:, 2]], -1) - trav
                    P = flat + K.qrot(qy, piv) - K.qrot(R, piv); fq = K.qmul(R, np.broadcast_to(s.foot_flat, (F, 4)))
                    tb = g(f+'t', 0.0)[:, 0] if c.has(f+'t') else np.where(v[:, 1] < .03, np.maximum(v[:, 4], 0), np.minimum(np.maximum(v[:, 4], 0), 25) * np.clip(1 - v[:, 1] * 6, .25, 1))
                    tq = K.qmul(K.qmul(R, K.qaxis([1., 0, 0], -tb)), np.broadcast_to(s.toe_flat, (F, 4)))
                    kd = K.qaxis([0, 1., 0], (yaw * .6 + (g(f+'k', 0.0)[:, 0] * sg)))
                    pole = K.qrot(K.slerp(kd, K.qmul(Sm[:, 1], K.qaxis([0, 1., 0], g(f+'k', 0.0)[:, 0] * sg)), np.full(F, .5)), np.array([0, 0.05, 1.]))
                    if c.has(f+'m'):
                        # second track carried by the pelvis (tucked or chambered legs): ankle x, y, z, toe-out yaw and pitch in the pelvis frame
                        m2 = np.clip(g(f+'m'), 0, 1); v2 = g(f+'2'); Sp = Sm[:, 1]; R2 = K.qmul(Sp, K.qmul(K.qaxis([0, 1., 0], v2[:, 3] * sg), K.qaxis([1., 0, 0], v2[:, 4])))
                        P = P * (1 - m2) + (W[:, 1] + K.qrot(Sp, v2[:, :3])) * m2; fq = K.slerp(fq, K.qmul(R2, np.broadcast_to(s.foot_flat, (F, 4))), m2[:, 0]); tq = K.slerp(tq, K.qmul(R2, np.broadcast_to(s.toe_flat, (F, 4))), m2[:, 0])
                        pole = unit(unit(pole) * (1 - m2) + unit(K.qrot(K.qmul(Sp, K.qaxis([0, 1., 0], g(f+'k', 0.0)[:, 0] * sg)), np.array([0, .6, 1.]))) * m2)
                else:
                    # keep the base foot where it was while the pelvis moves
                    P = BW[:, ja]; fq = BQ[:, ja]; tq = BQ[:, jo]; pole = unit(BW[:, jk] - (BW[:, jt] + BW[:, ja]) / 2) + .35 * K.qrot(Sm[:, 1], np.array([0, 0, 1.]))
                l1, l2 = s.leg[S]; Mj, C2, st = s.two_bone(W[:, jt], P, l1, l2, pole); q1, q2 = s.limb(W[:, jt], Mj, C2, pole)
                wt = np.clip(g(f+'w', 1.0), 0, 1)[:, 0]
                if (st * (wt > .9)).max() > 1.0: warn[f+' reach'] = round(float((st * (wt > .9)).max()), 3)
                for j, qq in ((jt, q1), (jk, q2), (ja, fq), (jo, tq)): Q[:, j] = K.slerp(K.qmul(Sm[:, 1], BQ[:, j]), qq, wt)
                for j in (jk, ja, jo): W[:, j] = W[:, K.PARENTS[j]] + K.qrot(Q[:, K.PARENTS[j]], np.broadcast_to(rig.T[j], (F, 3)))
            if not need or it == 4: break
            if c.ground is not None: dy = (dy if it else 0) + c.ground(s, c, t, K.world_to_local(Q), W[:, 1] - rig.wp[1])[:, None]
            if c.hand_floor:
                # lift hands that would go through the floor
                for S, h in (('L', 'lh'), ('R', 'rh')):
                    j = B['hand'+S]; v = s.body.v[s.hands[S]] - rig.wp[j]; d = K.qmul(Q[:, j], K.qconj(np.broadcast_to(rig.wq[j], (F, 4)))); y = np.einsum('fi,vi->fv', K.q2m(d)[:, 1], v).min(1) + W[:, j, 1] + trav[:, 1]
                    up = np.maximum(0, .002 - y); kk = np.exp(-.5 * (np.arange(-4, 5) / 1.2) ** 2); kk /= kk.sum(); up = np.maximum(up, np.convolve(np.pad(up, 4, 'edge'), kk, 'valid')); lift[h] = lift[h] + up[:, None]
        rot = K.qcontinuous(K.world_to_local(Q)); rot[:, 0] = I4; pos = W[:, 1] - rig.wp[1]
        if 'turn' in c.meta:                                                                            # written in ground coordinates, stored in the space of the person, whom the game turns
            a = -np.interp(t, *np.asarray(c.meta['turn'], float).T); q = E(np.stack([0 * a, a, 0 * a], -1)); rot[:, 1] = K.qmul(q, rot[:, 1]); rot = K.qcontinuous(rot); pos = K.qrot(q, W[:, 1]) - rig.wp[1]
        for q, src, u in c.ends:                                                                        # the first / last picture is exactly the first picture of a mocap loop
            o = s.loop(src); k = 1 - smooth(t, 0, u) if q == 'start' else smooth(t, u, c.T); r1 = o['rot'][0]; r1 = r1 * np.where((rot[0 if q == 'start' else -1] * r1).sum(-1, keepdims=True) < 0, -1, 1)
            rot = K.qcontinuous(K.slerp(rot, np.broadcast_to(r1, rot.shape), np.broadcast_to(k[:, None], rot.shape[:2]))); pos = pos + (o['pos'][0] - pos) * k[:, None]
        if c.loop: rot[-1] = rot[0]; pos[-1] = pos[0]
        # ---- diagnostics
        for S in 'LR':
            a = K.qrot(Q[:, B['fore'+S]], np.array([1., 0, 0])); b = K.qrot(Q[:, B['hand'+S]], np.array([1., 0, 0])); w = np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))
            tw = twist_x(rot[:, B['hand'+S]], rig.R[B['hand'+S]])
            if w.max() > 72: warn['wrist'+S] = round(float(w.max()))
            if np.abs(tw).max() > 112: warn['twist'+S] = round(float(tw[np.abs(tw).argmax()]))
        s.last = dict(W=W, Q=Q, t=t, warn=warn)
        for n, b in c.points.items(): c.meta.setdefault('points', {})[n] = np.round((W[:, B[b]] if b in B else (s.palm(W, Q, 'L') + s.palm(W, Q, 'R')) / 2)[:-1].mean(0), 3).tolist()      # mean places in the space of the person
        if c.prop: c.meta['prop'] = s.prop_transform(c, W + trav[:, None], Q, c.prop)
        if c.extra: c.meta['props'] = ([c.meta['prop']] if c.prop else []) + [s.prop_transform(c, W + trav[:, None], Q, o) for o in c.extra]
        if verbose: print(f'{c.name:16s} {F:4d}f {fps:5.2f}fps', warn if warn else '')
        return dict(name=c.name, sex=rig.sex, rot=rot, pos=pos, fps=fps, loop=c.loop, speed=c.speed, meta=c.meta)

def twist_x(q, rest):
    """rotation about the bone axis of a hand relative to its rest pose, degrees, unwrapped along frames"""
    a = np.degrees(2 * np.arctan2(q[:, 0], q[:, 3])) - np.degrees(2 * np.arctan2(rest[0], rest[3])); a = (a + 180) % 360 - 180
    return np.degrees(np.unwrap(np.radians(a)))
def share_twist(rot, rig, k=0.5):
    """the source rig keeps all forearm rotation in the wrist; move part of it into the forearm bone (hand orientation is unchanged)"""
    rot = np.array(rot)
    for S in 'LR':
        f, h = B['fore'+S], B['hand'+S]; a = twist_x(rot[:, h], rig.R[h]) * k; q = K.qaxis([1., 0, 0], a)
        rot[:, f] = K.qmul(rot[:, f], q); rot[:, h] = K.qmul(K.qconj(q), rot[:, h])
    return K.qcontinuous(rot)
