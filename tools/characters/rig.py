"""Shared maths for the 23-bone reduced skeleton: quaternions (xyzw), forward kinematics, clip sampling.

The game does exactly this:   world[j] = world[parent] * (T_rest[j] * R_clip[j])     skin[j] = world[j] * inverse(world_rest[j])
"""
import numpy as np

BONES = ['root','pelvis','spine','spine1','spine2','neck','head','clavL','armL','foreL','handL','clavR','armR','foreR','handR',
         'thighL','calfL','footL','toeL','thighR','calfR','footR','toeR']
PARENTS = [-1,0,1,2,3,4,5,4,7,8,9,4,11,12,13,1,15,16,17,1,19,20,21]
BI = {n: i for i, n in enumerate(BONES)}
NB = len(BONES)
# matching Biped names in the source files (index 0 = our added ground root)
SRC = [None,'Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand',
       'R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0']
HEIGHT = {'m': 1.80, 'f': 1.74}      # nominal body heights of the two source skeletons
REF_H = 1.78                         # `pos` in the clips is stored for this body height

# ---- quaternions, xyzw, arrays [...,4]
def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qconj(q): return q * np.array([-1, -1, -1, 1.0])
def qnorm(q): return q / np.linalg.norm(q, axis=-1, keepdims=True)
def qrot(q, v):
    u = q[..., :3]; w = q[..., 3:]
    t = 2 * np.cross(u, v)
    return v + w * t + np.cross(u, t)
def qaxis(axis, deg):
    axis = np.asarray(axis, float); axis = axis / np.linalg.norm(axis, axis=-1, keepdims=True)
    h = np.radians(np.asarray(deg, float))[..., None] / 2
    return np.concatenate([axis * np.sin(h), np.broadcast_to(np.cos(h), axis.shape[:-1] + (1,)) if h.ndim == axis.ndim else np.cos(h)], -1)
def q2m(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1),
                     np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1),
                     np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def m2q(M):
    M = np.asarray(M, float); m00, m11, m22 = M[..., 0, 0], M[..., 1, 1], M[..., 2, 2]
    q = np.empty(M.shape[:-2] + (4, 4))
    q[..., 0, :] = np.stack([1+m00-m11-m22, M[..., 0, 1]+M[..., 1, 0], M[..., 0, 2]+M[..., 2, 0], M[..., 2, 1]-M[..., 1, 2]], -1)
    q[..., 1, :] = np.stack([M[..., 0, 1]+M[..., 1, 0], 1-m00+m11-m22, M[..., 1, 2]+M[..., 2, 1], M[..., 0, 2]-M[..., 2, 0]], -1)
    q[..., 2, :] = np.stack([M[..., 0, 2]+M[..., 2, 0], M[..., 1, 2]+M[..., 2, 1], 1-m00-m11+m22, M[..., 1, 0]-M[..., 0, 1]], -1)
    q[..., 3, :] = np.stack([M[..., 2, 1]-M[..., 1, 2], M[..., 0, 2]-M[..., 2, 0], M[..., 1, 0]-M[..., 0, 1], 1+m00+m11+m22], -1)
    k = np.stack([m00, m11, m22, m00+m11+m22], -1).argmax(-1)
    out = np.take_along_axis(q, k[..., None, None], -2)[..., 0, :]
    return qnorm(out)
def slerp(a, b, t):
    t = np.asarray(t, float)[..., None]
    d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1)
    th = np.arccos(d); s = np.sin(th)
    small = s < 1e-5
    s = np.where(small, 1, s)
    wa = np.where(small, 1 - t, np.sin((1 - t) * th) / s); wb = np.where(small, t, np.sin(t * th) / s)
    return qnorm(wa * a + wb * b)
def qcontinuous(q):
    """flip signs along axis 0 so neighbouring frames lie in the same hemisphere"""
    q = np.array(q)
    for f in range(1, len(q)):
        d = (q[f] * q[f-1]).sum(-1); q[f][d < 0] *= -1
    return q
def qang(a, b): return np.degrees(2 * np.arccos(np.clip(np.abs((a * b).sum(-1)), 0, 1)))
def euler(pitch=0, yaw=0, roll=0):
    """semantic body rotation, degrees: yaw about +Y (+ = turn to own left), then pitch about X (+ = lean/look forward-down), then roll about Z (+ = tilt to own right)"""
    p, y, r = [np.asarray(v, float) for v in (pitch, yaw, roll)]
    return qmul(qaxis([0, 1, 0], y), qmul(qaxis([1, 0, 0], p), qaxis([0, 0, 1], r)))

# ---- rig
class Rig:
    """rest pose of one body"""
    def __init__(s, restT, restR, sex='m'):
        s.T = np.asarray(restT, float); s.R = np.asarray(restR, float); s.sex = sex
        s.wp, s.wq = fk(s.T, s.R[None], np.zeros((1, 3))); s.wp = s.wp[0]; s.wq = s.wq[0]
        s.scale = HEIGHT[sex] / REF_H
def rig_from_world(P, Q, sex):
    """P [23,3], Q [23,4] world rest -> Rig"""
    T = np.zeros((NB, 3)); R = np.zeros((NB, 4)); R[0, 3] = 1
    for j in range(1, NB):
        p = PARENTS[j]
        T[j] = qrot(qconj(Q[p]), P[j] - P[p]); R[j] = qmul(qconj(Q[p]), Q[j])
    return Rig(T, R, sex)
def fk(T, rot, pos):
    """T [23,3], rot [F,23,4], pos [F,3] metres (pelvis offset, already scaled) -> world pos [F,23,3], quat [F,23,4]"""
    F = len(rot); wp = np.zeros((F, NB, 3)); wq = np.zeros((F, NB, 4))
    for j in range(NB):
        p = PARENTS[j]; t = T[j] + (pos if j == 1 else 0)
        if p < 0: wp[:, j] = T[j]; wq[:, j] = rot[:, j]
        else: wp[:, j] = wp[:, p] + qrot(wq[:, p], np.broadcast_to(t, (F, 3))); wq[:, j] = qmul(wq[:, p], rot[:, j])
    return wp, wq
def world_to_local(wq):
    out = np.zeros_like(wq); out[..., 0, :] = [0, 0, 0, 1]
    for j in range(1, NB): out[..., j, :] = qmul(qconj(wq[..., PARENTS[j], :]), wq[..., j, :])
    return out
def skin_mats(rig, rot, pos):
    """-> R [F,23,3,3], t [F,23,3] mapping rest-space vertices to world"""
    wp, wq = fk(rig.T, rot, pos)
    dq = qmul(wq, qconj(np.broadcast_to(rig.wq, wq.shape)))
    return q2m(dq), wp - qrot(dq, np.broadcast_to(rig.wp, wp.shape))
def skin(v, n, wi, wv, rig, rot, pos):
    """linear blend skinning of all frames: v [V,3] -> [F,V,3]"""
    R, t = skin_mats(rig, rot, pos)
    M = np.concatenate([R, t[..., None]], -1)                       # F,23,3,4
    B = np.einsum('fvkij,vk->fvij', M[:, wi], wv)
    p = np.einsum('fvij,vj->fvi', B[..., :3], v) + B[..., 3]
    if n is None: return p
    m = np.einsum('fvij,vj->fvi', B[..., :3], n); m /= np.linalg.norm(m, axis=-1, keepdims=True) + 1e-9
    return p, m
def sample(rot, pos, x):
    """sample a clip at fractional frames x (no wrapping)"""
    x = np.clip(np.asarray(x, float), 0, len(rot) - 1); i = np.minimum(np.floor(x).astype(int), len(rot) - 2); i = np.maximum(i, 0); f = x - i
    j = np.minimum(i + 1, len(rot) - 1)
    return slerp(rot[i], rot[j], np.broadcast_to(f[:, None], (len(x), rot.shape[1]))), pos[i] * (1 - f[:, None]) + pos[j] * f[:, None]

# ---- rotations in clips.pack.json: the three smaller numbers of every quaternion, 15 bits each; the lowest bits of the first two words tell which one is missing; the root never turns and is not stored
def pack_rot(q):
    """[n, 23, 4] unit quaternions -> uint16 [n, 66]; one row per frame, so that tools/publish/squeeze.py can store differences between frames"""
    q = np.asarray(q, float)[:, 1:]; q = q / np.linalg.norm(q, axis=-1, keepdims=True); i = np.abs(q).argmax(-1); q = q * np.where(np.take_along_axis(q, i[..., None], -1) < 0, -1.0, 1.0)
    o = np.array([[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]])[i]; v = np.round(np.take_along_axis(q, o, -1) * np.sqrt(2) * 16383).astype(int) + 16384; v = v * 2; v[..., 0] += i & 1; v[..., 1] += i >> 1; return v.astype(np.uint16).reshape(len(v), -1)
def unpack_rot(a):
    a = np.asarray(a).astype(int).reshape(len(a), -1, 3); i = (a[..., 0] & 1) + 2 * (a[..., 1] & 1); v = ((a >> 1) - 16384) / 16383 / np.sqrt(2); o = np.array([[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]])[i]; q = np.zeros(a.shape[:2] + (4,))
    np.put_along_axis(q, o, v, -1); np.put_along_axis(q, i[..., None], np.sqrt(np.maximum(0, 1 - (v * v).sum(-1, keepdims=True))), -1); return np.concatenate([np.broadcast_to([0, 0, 0, 1.], (len(a), 1, 4)), q], 1)
def read_clips(path):
    """meta and buffers of clips.pack.json with `rot` as [n, 23, 4] numbers from -32767 to 32767"""
    from pack import read_pack
    m, b = read_pack(path); b = dict(b)
    if 'rot3' in b:
        r = b['rot'] = unpack_rot(b.pop('rot3')) * 32767
        for c in m['clips']: i = slice(c['start'], c['start'] + c['frames']); r[i] = qcontinuous(r[i])
    return m, b
