"""Common first half of the avatar and hero builds: mesh with labelled islands and cleaned, repainted source maps."""
import numpy as np, os
from PIL import Image
import avatar_mesh as A, avatar_islands as I, avatar_labels as AL, avatar_paint as AP

def kinds_of(aid, m, isl):
    """letter per island (see avatar_labels)"""
    lab = AL.parse(AL.LABEL.get(aid, '')); eyes = eye_islands(m, isl); face = max((i for i in isl if m['mats'][i['mat']].endswith('_head')), key=lambda i: i['uvarea'])['id']; eye_c = [isl[e]['c'] for e in eyes]; out = []
    for i in isl:
        n = m['mats'][i['mat']]; k = i['id']
        if n.endswith('_body'): c = lab.get(k) or AL.guess(i)
        elif k == face: c = 'N'                                                            # face and scalp
        elif k in eyes: c = 'E'
        elif n.endswith('_head'):
            mouth = i['hi'][0] < .215 and 1 - i['hi'][1] > .59 and aid != 'police_female_01'          # lower left corner of the head map = mouth interior
            c = 'D' if mouth else lab.get(k) or AL.HEAD.get(aid, 'R')
        else:
            c = AL.MATS.get(n) or lab.get(k) or 'R'
            if lab.get(k) == 'D': c = 'D'
            if c == 'R' and min(np.linalg.norm(i['c'] - e) for e in eye_c) < .034 and i['area'] < 12e-4: c = 'D'                                 # eyelashes
        out.append(c)
    return out, face, eyes

def eye_islands(m, isl):
    return [i['id'] for i in isl if m['mats'][i['mat']].endswith('_head') and i['tris'] > 60 and abs(abs(i['c'][0]) - .032) < .012 and (i['hi3'] - i['lo3']).max() < .05]

def weld_ids(v): return np.unique(np.round(v * 20000).astype(int), axis=0, return_inverse=True)[1].reshape(-1)

def close_mouth(m):
    """the mouth interior is dropped: sew the lips together (a strip over the 16-vertex loop between them)"""
    k = np.array(m['kinds'])[m['lab']]; f = np.where(k == 'N')[0]; w = weld_ids(m['v']); al = np.where(k != 'D')[0]; E = {}
    for t in al:
        for i in range(3): e = (w[m['tri'][t, i]], w[m['tri'][t, (i + 1) % 3]]); E[tuple(sorted(e))] = E.get(tuple(sorted(e)), 0) + 1
    c = {}; nb = {}
    for t in f:
        for i in range(3):
            j = (i + 1) % 3; a, b = w[m['tri'][t, i]], w[m['tri'][t, j]]
            if E[tuple(sorted((a, b)))] == 1: c.setdefault(a, (t, i)); c.setdefault(b, (t, j)); nb.setdefault(a, set()).add(b); nb.setdefault(b, set()).add(a)
    # loops of open edges; the mouth is 4-5 cm wide and flat
    best = None; todo = set(nb)
    while todo:
        q = [todo.pop()]; L = set(q)
        while q:
            for n in nb[q.pop()]:
                if n not in L: L.add(n); q.append(n)
        todo -= L; A = np.array([m['v'][m['tri'][c[a]]] for a in L])
        if np.ptp(A[:, 1]) < .006 and .02 < np.ptp(A[:, 0]) < .07 and abs(A[:, 0].mean()) < .006: best = L
    if best is None: return 0
    P = {a: m['v'][m['tri'][c[a]]] for a in best}
    ks = sorted(P, key=lambda a: P[a][0]); lo, hi = ks[0], ks[-1]
    # follow the loop from one corner to the other: two chains
    ch = []
    for s in nb[lo]:
        q = [lo, s]
        while q[-1] != hi: q.append(next(n for n in nb[q[-1]] if n != q[-2]))
        ch.append(q)
    T = []; a, b = ch; i = j = 0
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or (i < len(a) - 1 and P[a[i + 1]][0] <= P[b[j + 1]][0]): T.append((a[i], a[i + 1], b[j])); i += 1
        else: T.append((b[j], a[i], b[j + 1])); j += 1
    add = []
    for t in T:
        if len(set(t)) < 3: continue
        q = [P[x] for x in t]; n = np.cross(q[1] - q[0], q[2] - q[0]); add.append(t if n[2] >= 0 or abs(n).sum() < 1e-12 else t[::-1])
    n = len(add); g = lambda x: c[x]
    m['tri'] = np.concatenate([m['tri'], [[m['tri'][g(x)] for x in t] for t in add]]); m['uv'] = np.concatenate([m['uv'], [[m['uv'][g(x)] for x in t] for t in add]]); m['nrm'] = np.concatenate([m['nrm'], [[m['nrm'][g(x)] for x in t] for t in add]])
    m['mat'] = np.concatenate([m['mat'], np.full(n, m['mat'][f[0]])]); m['lab'] = np.concatenate([m['lab'], np.full(n, m['face'])]); return n

def relax_lids(m, deg=4.5):
    """the source faces stare: the upper lids are turned down a little around the eyeballs, fading out towards the brows and the corners of the eyes"""
    fv = np.unique(m['tri'][m['lab'] == m['face']]); v = m['v'] = m['v'].copy(); ss = lambda x: x * x * (3 - 2 * x)
    for e in m['eyes']:
        b = v[np.unique(m['tri'][m['lab'] == e])]; x = np.linalg.lstsq(np.c_[2 * b, np.ones(len(b))], (b ** 2).sum(1), rcond=None)[0]; c = x[:3]; r = np.sqrt(x[3] + c @ c)                  # sphere through the front half of the eyeball
        p = v[fv] - c; el = np.degrees(np.arctan2(p[:, 1], p[:, 2])); d = np.linalg.norm(p, axis=1) / r; w = ss(np.clip((el + 2) / 7, 0, 1)) * (1 - ss(np.clip((el - 17) / 26, 0, 1))) * np.clip(1 - (p[:, 0] / (.86 * r)) ** 2, 0, 1) ** .7 * np.clip((1.75 - d) / .3, 0, 1) * (d > .8) * (p[:, 2] > 0)
        a = -np.radians(deg) * w; y, z = p[:, 1].copy(), p[:, 2].copy(); v[fv, 1], v[fv, 2] = c[1] + y * np.cos(a) + z * np.sin(a), c[2] + z * np.cos(a) - y * np.sin(a)

def single_cards(m):
    """hair cards come as two sheets back to back: drop the second one (build_avatars turns every kept triangle into two again) -> two-sided flag, dropped triangles"""
    k = np.array(m['kinds'])[m['lab']]; w = weld_ids(m['v']); T = w[m['tri']]; r = np.argmin(T, 1); C = np.stack([np.take_along_axis(T, ((r + i) % 3)[:, None], 1)[:, 0] for i in range(3)], 1); two = np.zeros(len(T), bool); drop = np.zeros(len(T), bool); seen = {}
    head = m['rig'].wp[6] + [0, .075, .0]
    for t in np.where(np.isin(k, ['R', 'X']))[0]:
        key = tuple(sorted(C[t])); l = seen.setdefault(key, []); c = tuple(C[t])
        for q in l:
            if tuple(C[q]) == c: drop[t] = True; break                                     # exact copy
            if not two[q]:                                                                 # reversed copy: keep the one that looks outward
                P = m['v'][m['tri'][t]]; o = np.dot(np.cross(P[1] - P[0], P[2] - P[0]), P.mean(0) - head) > 0; a, b = (t, q) if o else (q, t); two[a] = True; two[b] = False; drop[b] = True; drop[a] = False; break
        l.append(t)
    return two & ~drop, drop

def prepare(aid, rawav):
    m = A.load(os.path.join(rawav, aid + '.npz')); lab, isl = I.islands(m); kinds, face, eyes = kinds_of(aid, m, isl); tf = I.tex_files(m['folder'], m['mats']); maps, nmaps, sizes = {}, {}, {}
    used = {m['mats'][i['mat']] for i, k in zip(isl, kinds) if k != 'D'}
    for n in m['mats']:
        if n not in used: continue
        if tf[n][0] is None: raise SystemExit(f'{aid}: no colour map for {n}')
        im = Image.open(tf[n][0]); im = np.array(im.convert('RGBA' if im.mode == 'RGBA' else 'RGB')); maps[n] = im.copy(); sizes[n] = (im.shape[1], im.shape[0]); nmaps[n] = tf[n][1]
    if aid in AP.FIX: AP.FIX[aid](maps, I.paint_masks(m, lab, kinds, sizes))
    m.update(lab=lab, isl=isl, kinds=kinds, face=face, eyes=eyes, maps=maps, nmaps=nmaps, aid=aid); relax_lids(m, AL.LIDS.get(aid, 4.5 if m['rig'].sex == 'm' else 2.5)); m['sewn'] = close_mouth(m); m['two'], m['drop'] = single_cards(m); return m
