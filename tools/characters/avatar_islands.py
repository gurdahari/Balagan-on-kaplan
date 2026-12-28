"""UV islands of a Rocketbox avatar + automatic guess of what each island is (used by build_avatars.py)."""
import numpy as np, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from PIL import Image

def components(n, a, b):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1]

def tex_files(folder, mats):
    """material name -> colour / normal map file"""
    out = {}
    for m in mats:
        c = sorted(f for f in glob.glob(folder + f'/Textures/{m}*color*.tga')); n = sorted(glob.glob(folder + f'/Textures/{m}_normal.tga'))
        if m.endswith('glasses') : c = sorted(glob.glob(folder + f'/Textures/{m}_opacity_color.tga'))
        c = [f for f in c if os.path.basename(f).startswith(m + '_color') or m.endswith('glasses')]
        out[m] = (c[0] if c else None, n[0] if n else None)
    return out

def islands(m):
    """m = avatar_mesh.load(...) -> tri->island id (int array), list of dicts"""
    T = len(m['tri']); uvq = np.round(m['uv'] * 32768).astype(np.int64)
    key = np.stack([np.repeat(m['mat'], 3).astype(np.int64), m['tri'].reshape(-1).astype(np.int64), uvq[..., 0].reshape(-1), uvq[..., 1].reshape(-1)], 1)
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1, 3); n = inv.max() + 1
    lab = components(n, np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])[inv[:, 0]]
    _, lab = np.unique(lab, return_inverse=True)
    P = m['v'][m['tri']]; ar3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    e1, e2 = m['uv'][:, 1] - m['uv'][:, 0], m['uv'][:, 2] - m['uv'][:, 0]; aruv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    # order: by material, then by uv area (largest first)
    k = lab.max() + 1; A = np.bincount(lab, aruv, k); mat = np.zeros(k, int); mat[lab] = m['mat']
    order = np.lexsort((-A, mat)); rank = np.empty(k, int); rank[order] = np.arange(k); lab = rank[lab]
    out = []
    for i in range(k):
        t = np.where(lab == i)[0]; w = (m['G'][m['tri'][t]].sum(1) * ar3[t, None]).sum(0); w /= w.sum() + 1e-12
        uv = m['uv'][t].reshape(-1, 2); b = np.argsort(-w)[:3]
        out.append(dict(id=i, mat=int(m['mat'][t[0]]), tris=len(t), area=float(ar3[t].sum()), uvarea=float(aruv[t].sum()), lo=uv.min(0), hi=uv.max(0),
                        c=(P[t].mean(1) * ar3[t, None]).sum(0) / (ar3[t].sum() + 1e-12), bones=[(K.BONES[j], float(w[j])) for j in b if w[j] > .03], w=w,
                        lo3=P[t].reshape(-1, 3).min(0), hi3=P[t].reshape(-1, 3).max(0)))
    return lab, out

def label_map(m, lab, k, W, H, reach=.02):
    """island id per texel of material k (image row 0 = top); gaps are filled with the nearest island up to `reach` of the map width, else -1"""
    import cv2; from scipy import ndimage
    out = np.full((H, W), -1, np.int32)
    for t in np.where(m['mat'] == k)[0]:
        q = m['uv'][t].copy(); q[:, 1] = 1 - q[:, 1]; cv2.fillConvexPoly(out, np.round(q * [W, H] * 16 - 8).astype(np.int32), int(lab[t]), cv2.LINE_8, 4)
    d, ind = ndimage.distance_transform_edt(out < 0, return_indices=True); f = out[ind[0], ind[1]]; f[d > reach * W] = -1
    return f

def paint_masks(m, lab, kinds, sizes):
    """-> function isl(letters or island numbers, material name) giving a float mask of that map"""
    cache = {}
    def isl(spec, mat=None):
        k = m['mats'].index(mat) if mat else 0; n = m['mats'][k]
        if n not in cache: w, h = sizes[n]; cache[n] = label_map(m, lab, k, w, h)
        L = cache[n]; ok = np.array([(kinds[i] in spec) if isinstance(spec, str) else (i in spec) for i in range(len(kinds))] + [False]); return ok[L].astype(np.float32)
    return isl
