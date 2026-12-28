"""Raw Rocketbox avatar (npz from extract_avatars.py) -> 23-bone mesh: fingers posed into a relaxed curl and merged into the hand."""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K

def reduced_index(names, parents):
    """source bone index -> reduced bone index (nearest ancestor that we keep)"""
    names = [n.replace('Bip01 ', '') for n in names]
    keep = {n: i for i, n in enumerate(K.SRC) if n}
    out = np.zeros(len(names), int)
    for i in range(len(names)):
        j = i
        while names[j] not in keep: j = parents[j]
        out[i] = keep[names[j]]
    return out, names

# curl per joint in degrees: (knuckle, middle joint, end joint); index..little finger, slightly more curl towards the little finger
CURL = {'relaxed': {'1': (34, 46, 26), '2': (40, 50, 30), '3': (44, 52, 32), '4': (46, 54, 34), 'spread': 0.75, 'thumb': (10, 12, 22)},
        'open':    {'1': (4, 6, 4), '2': (6, 8, 5), '3': (8, 10, 6), '4': (10, 12, 8), 'spread': 1.0, 'thumb': (0, 0, 0)}}

def curl_fingers(z, names, parents, style='relaxed'):
    """returns 4x4 deltas per source bone (posed_world * inv(rest_world)) and posed finger joint positions"""
    B = z['B'].astype(float); n = len(B); W = B.copy(); ix = {k: i for i, k in enumerate(names)}; C = CURL[style]
    R = np.eye(4)[None].repeat(n, 0)
    for s in 'LR':
        for f in '1234':
            for k, suf in enumerate(('', '1', '2')):
                j = ix[f'{s} Finger{f}{suf}']; x = B[j][:3, 0]
                nxt = ix.get(f'{s} Finger{f}{("1", "2", "2")[k]}'); 
                # sign of the hinge: the way the finger is already slightly bent
                a, b = B[ix[f'{s} Finger{f}']][:3, 0], B[ix[f'{s} Finger{f}2']][:3, 0]
                sg = np.sign(np.dot(np.cross(a, b), B[j][:3, 2]))
                have = 0
                q = K.qaxis([0, 0, 1], sg * (C[f][k] - have)); M = np.eye(4); M[:3, :3] = K.q2m(q); R[j] = M
        # thumb: swing towards the palm (opposition) and flex
        j0, j1, j2 = [ix[f'{s} Finger0{t}'] for t in ('', '1', '2')]
        a, b = B[j0][:3, 0], B[j2][:3, 0]; sg = np.sign(np.dot(np.cross(a, b), B[j0][:3, 2]))
        for j, d in zip((j0, j1, j2), C['thumb']):
            M = np.eye(4); M[:3, :3] = K.q2m(K.qaxis([0, 0, 1], sg * d)); R[j] = M
    for i in range(n):                        # parents come first in the file order
        p = parents[i]
        W[i] = (W[p] @ np.linalg.inv(B[p]) @ B[i] @ R[i]) if p >= 0 else B[i] @ R[i]
    return W @ np.linalg.inv(B), W

def fit_circle(P):
    c = P.mean(0); u, s, vt = np.linalg.svd(P - c); e1, e2, nrm = vt; q = np.stack([(P - c) @ e1, (P - c) @ e2], 1)
    A = np.c_[2 * q, np.ones(len(q))]; x = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]
    return c + x[0] * e1 + x[1] * e2, np.sqrt(x[2] + x[0] ** 2 + x[1] ** 2), nrm

def load(path, style='relaxed', body_rest=None):
    z = np.load(path); names0 = [str(b) for b in z['bones']]; par = z['parents']
    red, names = reduced_index(names0, par)
    D, W = curl_fingers(z, names, par, style)
    v, tri, nrm = z['v'].astype(float), z['tri'], z['nrm'].astype(float)
    wi, wv = z['wi'], np.nan_to_num(z['wv']).astype(float)
    bad = wv.sum(1) < 1e-6
    M = np.einsum('vkij,vk->vij', D[wi], wv); M[bad] = np.eye(4)
    v2 = np.einsum('vij,vj->vi', M[:, :3, :3], v) + M[:, :3, 3]
    n2 = np.einsum('tcij,tcj->tci', M[tri][..., :3, :3], nrm); n2 /= np.linalg.norm(n2, axis=-1, keepdims=True) + 1e-12
    # merge weights to 23 bones
    G = np.zeros((len(v), K.NB)); np.add.at(G, (np.arange(len(v))[:, None], red[wi]), wv)
    if bad.any():
        from scipy.spatial import cKDTree
        good = np.where(~bad)[0]; G[bad] = G[good[cKDTree(v[good]).query(v[bad])[1]]]
    G /= G.sum(1, keepdims=True)
    # reduced rest skeleton
    P = np.zeros((K.NB, 3)); Q = np.zeros((K.NB, 4)); Q[0, 3] = 1; ix = {k: i for i, k in enumerate(names)}
    for j in range(1, K.NB): m = z['B'][ix[K.SRC[j]]]; P[j] = m[:3, 3]; Q[j] = K.m2q(m[:3, :3])
    sex = 'f' if P[1, 1] > 0.91 else 'm'
    rg = K.rig_from_world(P, Q, sex)
    # grip frames: circle through each finger's joints -> the axis of a pole held in this hand
    grip = {}
    for s, hb in (('L', 'handL'), ('R', 'handR')):
        C = []; r = []
        for f in '1234':
            J = [W[ix[f'{s} Finger{f}{t}']] for t in ('', '1', '2')]; tip = J[2][:3, 3] + J[2][:3, 0] * 0.022
            c, rad, _ = fit_circle(np.array([j[:3, 3] for j in J] + [tip])); C.append(c); r.append(rad)
        C = np.array(C); ax = C[0] - C[3]; ax /= np.linalg.norm(ax)          # towards the thumb side
        q = Q[K.BI[hb]]; c = C.mean(0)
        grip[s] = dict(p=K.qrot(K.qconj(q), c - P[K.BI[hb]]), axis=K.qrot(K.qconj(q), ax), r=float(np.mean(r)))
    mats = [str(m) for m in z['mats']]
    return dict(v=v2, tri=tri, uv=z['uv'].astype(float), nrm=n2, mat=z['mat'], mats=mats, G=G, rig=rg, sex=sex, grip=grip, folder=str(z['folder']), rest_v=v, W=W, names=names)

def split(m, keep=None):
    """corner data -> unique vertices (position, uv, normal); returns v,n,uv,ix,vid,mat"""
    T = np.arange(len(m['tri'])) if keep is None else np.where(keep)[0]
    vid = m['tri'][T].reshape(-1); uv = m['uv'][T].reshape(-1, 2); n = m['nrm'][T].reshape(-1, 3); mt = np.repeat(m['mat'][T], 3)
    key = np.c_[vid, mt, np.round(uv * 16384).astype(int), np.round(n * 40).astype(int)]
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    # keep the original order for vertex cache friendliness
    order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); first = first[order]; inv = rank[inv.reshape(-1)]
    return dict(v=m['v'][vid[first]], n=n[first], uv=uv[first], mat=mt[first], vid=vid[first], ix=inv.reshape(-1, 3), tmat=m['mat'][T])

def top_weights(G, k=4):
    """dense weights [V,23] -> indices u8, weights u8 summing to 255"""
    i = np.argsort(-G, 1)[:, :k]; w = np.take_along_axis(G, i, 1); w = w / w.sum(1, keepdims=True)
    q = np.floor(w * 255).astype(int); rem = 255 - q.sum(1); fr = w * 255 - q; o = np.argsort(-fr, 1)
    for c in range(k): q[np.arange(len(q)), o[:, c]] += (rem > c)
    i = np.where(q > 0, i, 0)
    return i.astype(np.uint8), q.astype(np.uint8)
