"""Redirected walks and runs: a mocap cycle (Rocketbox, MIT) whose stride points somewhere else than the chest (sideways, backwards, diagonal), longer, shorter, lower or in another tempo.

The balls of the feet follow the recorded path, turned and scaled as a whole, so a planted foot keeps moving with exactly -speed and never slides.  Hips turn part of the way
into the direction of travel, the spine turns back so that the chest looks forward.  The left foot always lands at a quarter of the cycle, the right foot at three quarters.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
B = K.BI
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def angles(q):
    """inverse of rig.euler: (pitch, yaw, roll) in degrees"""
    M = K.q2m(q); return np.degrees(np.stack([-np.arcsin(np.clip(M[..., 1, 2], -1, 1)), np.arctan2(M[..., 0, 2], M[..., 2, 2]), np.arctan2(M[..., 1, 0], M[..., 1, 1])], -1))
def strike(rig, rot, pos):
    """fraction of the cycle at which the left foot is furthest in front (just before it lands)"""
    W, _ = K.fk(rig.T, rot, pos); d = W[:-1, B['footL'], 2] - W[:-1, B['footR'], 2]; n = len(d); i = int(d.argmax()); a, b, c = d[i - 1], d[i], d[(i + 1) % n]; return ((i + .5 * (a - c) / (a - 2 * b + c + 1e-9)) / n) % 1

def build(s, src, turn=0.0, speed=None, cycle=None, cycles=1, back=False, hips=None, feet=None, drop=0.0, wide=0.0, heel=None, swing=1.0, bob=1.0, lean=0.0, fps=30.0, start=.235, cross=None, lift=1.0, knee=0.0, **_):
    """turn = direction of travel in degrees (+ = own left), back = use the cycle backwards in time (for travel to the rear), hips / feet = how far pelvis and toes turn,
    cross = distance between the two foot lines (default as recorded), heel = share of the recorded foot roll, swing = share of the arm swing, lift = share of the foot height in the air"""
    rig = s.rig; r0, p0, f0, v0 = s.loco(src); p0 = p0 - [0, s.sole_level(r0, p0), 0]; N0 = len(r0) - 1; T0 = N0 / f0; Tc = cycle or T0; v = v0 * T0 / Tc if speed is None else speed; k = v * Tc / (v0 * T0)
    th = turn - 180.0 * np.sign(turn if turn else 1) if back else turn                   # heading of the recorded forward direction
    hips = .42 * th if hips is None else hips; feet = .55 * th if feet is None else feet; heel = (1.0 if abs(th) < 20 else .55) if heel is None else heel
    F = max(2, int(round(Tc * cycles * fps))) + 1; u = np.linspace(0, cycles, F); sg = -1.0 if back else 1.0; ph = strike(rig, r0, p0)
    # backwards in time the foot that leaves the ground becomes the foot that lands
    if back:
        W, _ = K.fk(rig.T, r0, p0); d = W[:-1, B['footL'], 2] - W[:-1, B['footR'], 2]; ph = d.argmin() / N0
    x = np.mod(ph + sg * (u - start), 1.0) * N0; R, P = K.sample(r0, p0, x); W, Q = K.fk(rig.T, R, P); bind = rig.wq
    Sm = K.qmul(Q, K.qconj(np.broadcast_to(bind, Q.shape))); a = angles(Sm[:, 1]); keep = np.cos(np.radians(th - hips)) ** 2; mean = a[:-1].mean(0)
    pel = np.stack([mean[0] + (a[:, 0] - mean[0]) * keep + lean, hips + mean[1] * 0 + (a[:, 1] - mean[1]) * keep, (a[:, 2] - mean[2]) * keep], -1); Qn = Q.copy(); Sp = K.euler(*pel.T); Qn[:, 1] = K.qmul(Sp, np.broadcast_to(bind[1], (F, 4)))
    for j, f in ((B['spine'], .62), (B['spine1'], .28), (B['spine2'], .0), (B['neck'], .0), (B['head'], .0)):
        b = angles(Sm[:, j]); m = b[:-1].mean(0); q = .5 + .5 * keep; Qn[:, j] = K.qmul(K.euler(m[0] + (b[:, 0] - m[0]) * q + lean * (.5 + .5 * f), hips * f + (b[:, 1] - m[1]) * q, m[2] * .3 + (b[:, 2] - m[2]) * q), np.broadcast_to(bind[j], (F, 4)))
    D2 = K.qmul(Qn[:, B['spine2']], K.qconj(Q[:, B['spine2']]))
    for S in 'LR':
        for n in ('clav', 'arm', 'fore', 'hand'):
            j = B[n + S]; q = Q[:, j]; m = K.qnorm((K.qcontinuous(q[:, None])[:, 0])[:-1].mean(0)); q = K.slerp(np.broadcast_to(m, q.shape), q, np.full(F, swing)); Qn[:, j] = K.qmul(D2, q)
    c, sn = np.cos(np.radians(th)), np.sin(np.radians(th)); turnv = lambda X: np.stack([X[..., 0] * c + X[..., 2] * sn, X[..., 1], -X[..., 0] * sn + X[..., 2] * c], -1)
    ctr = P[:-1].mean(0); body = (P - ctr); hip = turnv(body * [1, 0, k]) * [bob, 0, bob] + ctr * [0, 1, 0] + body * [0, bob, 0] - [0, drop, 0]
    Wn = W.copy(); Wn[:, 1] = rig.wp[1] + hip; Wn[:, 0] = 0
    # the ball of the foot follows the turned path (a sole that points straight down has no yaw or roll of its own: faded out there)
    legs = {}; fl = {S: rig.T[B['toe'+S]] for S in 'LR'}
    for S, sd in (('L', 1), ('R', -1)):
        jf, jt = B['foot'+S], B['toe'+S]; e = angles(K.qmul(Q[:, jf], K.qconj(np.broadcast_to(s.foot_flat, (F, 4))))); w9 = np.clip((80 - np.abs(e[:, 0:1])) / 18, 0, 1); e[:, 1:] = np.clip((e[:, 1:] + 180) % 360 - 180, -40, 40) * w9 * w9 * (3 - 2 * w9); toe = W[:, jt].copy(); y0 = np.percentile(toe[:, 1], 5)
        pit = e[:, 0]; ball = float(fl[S] @ np.array([0, 1., 0])); p2 = np.where(pit < 0, pit * heel, pit * (1 - (1 - heel) * .35)); toe[:, 1] = np.maximum(toe[:, 1] - np.where(pit < 0, .13 * (np.sin(np.radians(-pit)) - np.sin(np.radians(-p2))), 0), y0); toe[:, 1] = y0 + (toe[:, 1] - y0) * lift
        mid = (W[:-1, B['toeL'], 0].mean() + W[:-1, B['toeR'], 0].mean()) / 2; off = toe[:, 0] - mid; own = off[:-1].mean(); off = off - own + (own if cross is None else sd * cross / 2) + sd * wide; tz = toe[:, 2] - p0[:-1, 2].mean()
        T = turnv(np.stack([off, toe[:, 1], tz * k], -1)); yaw = feet + e[:, 1] * (1 if abs(th) < 60 else .6); Rf = K.euler(p2, yaw, e[:, 2] * .6); Qf = K.qmul(Rf, np.broadcast_to(s.foot_flat, (F, 4)))
        lt = K.qmul(K.qconj(Q[:, jf]), Q[:, jt]); r = rig.R[jt]; lt = K.slerp(np.broadcast_to(r, lt.shape), lt, np.full(F, .8 if heel < 1 else 1.0)); legs[S] = (T - K.qrot(Qf, np.broadcast_to(fl[S], T.shape)), Qf, K.qmul(Qf, lt), yaw, W[:, B['calf'+S]], sd)
    # lower the hips where a leg would be too short, smoothly around the cycle
    need = np.zeros(F)
    for S in 'LR':
        A = Wn[:, 1] + K.qrot(Qn[:, 1], np.broadcast_to(rig.T[B['thigh'+S]], (F, 3))); C = legs[S][0]; L = sum(s.leg[S]) * .992; h = np.hypot(*(A - C)[:, [0, 2]].T); need = np.maximum(need, (A - C)[:, 1] - np.sqrt(np.maximum(L * L - h * h, 0)))
    if need.max() > 0:
        n = F - 1; g = np.exp(-.5 * (np.arange(-n, n + 1) / (.09 * n / cycles)) ** 2); y = need[:-1]; w = np.array([(g * np.roll(np.tile(y, 3), n - i)[:2 * n + 1]).max() for i in range(n)]); sm = np.real(np.fft.ifft(np.fft.fft(w) * np.exp(-.5 * (np.fft.fftfreq(n) * n / cycles / 2.2) ** 2))); sm = np.maximum(sm, 0) * max(1.0, 1.0); Wn[:, 1, 1] -= np.r_[sm, sm[:1]]
    for S in 'LR':
        P2, Qf, Qt, yaw, _, sd = legs[S]; jt, jk, jf, jo = [B[n + S] for n in ('thigh', 'calf', 'foot', 'toe')]; A = Wn[:, 1] + K.qrot(Qn[:, 1], np.broadcast_to(rig.T[jt], (F, 3)))
        y = np.radians(yaw * .55 + hips * .45 + sd * knee); pole = unit(np.cross(np.stack([np.cos(y), 0 * y, -np.sin(y)], -1), A - P2)); M, C2, _ = s.two_bone(A, P2, *s.leg[S], pole); q1, q2 = s.limb(A, M, C2, pole); Qn[:, jt] = q1; Qn[:, jk] = q2; Qn[:, jf] = Qf; Qn[:, jo] = Qt
    Qn[:, 0] = [0, 0, 0, 1]; rot = K.qcontinuous(K.world_to_local(Qn)); pos = Wn[:, 1] - rig.wp[1]; rot[-1] = rot[0] * np.where((rot[-1] * rot[0]).sum(-1, keepdims=True) < 0, -1, 1); pos[-1] = pos[0]
    return rot, pos, (F - 1) / (Tc * cycles), v
