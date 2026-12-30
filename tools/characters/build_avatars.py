"""Crowd avatars and the stand-in hero from Microsoft Rocketbox (MIT licence, github.com/microsoft/Microsoft-Rocketbox).
usage: python build_avatars.py <raw avatars from extract_avatars.py> <clips.pack.json> <out dir> [ids ...] [--hero male_adult_17] [--meshopt <dir with node_modules/meshoptimizer>]
Writes av_<id>.pack.json + av_<id>.webp (three LODs, 1024x512 atlas) and, with --hero, hero.pack.json + hero_c.webp + hero_n.webp (2048x1024).
Needs numpy, scipy, pillow, opencv, node + meshoptimizer.  A new main character only needs a raw npz, a line in avatar_labels.LABEL and --hero <id>."""
import sys, os, time, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image
from scipy import ndimage
import rig as K, avatar_mesh as A, avatar_labels as AL, avatar_atlas as AT, avatar_lod as L, avatar_prep as AP, avatar_hair as H, head_map as HM, pack

img = lambda uv: np.stack([uv[..., 0], 1 - uv[..., 1]], -1)          # uv (v up) <-> image coordinates (y down)

def area2(p): a, b = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; return float(np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum()) / 2

def groups(m, tris):
    """islands that share texels (mirrored or doubled cards, both eyes) travel together -> lists of triangle numbers"""
    out = []
    for k in sorted(set(m['mat'][tris])):
        ids = sorted(set(m['lab'][t] for t in tris if m['mat'][t] == k)); par = {i: i for i in ids}; own = np.full((1024, 1024), -1, np.int32)
        def root(i):
            while par[i] != i: i = par[i]
            return i
        for i in ids:
            t = tris[(m['lab'][tris] == i)]; k2 = AT.poly_mask(img(m['uv'][t]) * 1024, 1024, 1024) > 0; hit, n = np.unique(own[k2], return_counts=True)
            for h, c in zip(hit, n):
                if h >= 0 and c > max(6, .04 * k2.sum()): par[root(h)] = root(i)
            own[k2] = i
        for r in sorted(set(root(i) for i in ids)): out.append(tris[np.isin(m['lab'][tris], [i for i in ids if root(i) == r])])
    return out

def layout(m, tri, half, hero=False):
    """placement of everything: body map 1:1 on the left, on the right the magnified face and the packed rest. same = in the crowd every head lies at
    the same place of its picture, so that heads can be exchanged"""
    kinds = np.array(m['kinds']); mat_body = [k for k, n in enumerate(m['mats']) if n.endswith('_body')][0]; places = []
    tb = tri[m['mat'][tri] == mat_body]; places.append(dict(map=AT.Affine((0, 0), (1, 1), (half, half), (0, 0)), t=tb, mat=mat_body, kind='body'))
    tf = tri[m['lab'][tri] == m['face']]; q = img(m['uv'][tf]); lo, hi = q.min((0, 1)), q.max((0, 1))
    vf = m['tri'][tf].reshape(-1); z = m['v'][vf]; e = np.array([m['isl'][i]['c'] for i in m['eyes']]).mean(0); nose = np.where((np.abs(z[:, 0]) < .012) & (z[:, 1] < e[1]) & (z[:, 1] > e[1] - .07))[0]; nose = nose[z[nose, 2].argmax()]; c = q.reshape(-1, 2)[nose] - [0, .02]
    rest = tri[(m['mat'][tri] != mat_body) & (m['lab'][tri] != m['face'])]; items = []
    for g in groups(m, rest):
        k = m['mat'][g[0]]; h, w = m['maps'][m['mats'][k]].shape[:2]; p = img(m['uv'][g]); a, b = p.min((0, 1)), p.max((0, 1)); kd = kinds[m['lab'][g[0]]]; imp = {'R': 1.0, 'H': .85, 'E': 1.0, 'X': .62}.get(kd, .8)
        items.append(dict(t=g, k=k, a=a, b=b, base=np.array([w, h]) / 2048 * half * imp, p=p, kind=kd))
    amp, wid = (1.3, .95), (.2, .15); best = None; same = not hero and m['aid'] != 'police_female_01'; cand = []; cell = max(1, half // 256); G = half // cell; dil = lambda k: cv2.dilate(k, np.ones((3, 3), np.uint8)).astype(np.float32)
    left = dil(AT.poly_mask(places[0]['map'].fwd(img(m['uv'][tb])) / cell, G, G)); room = (left < .5).sum() * cell * cell                              # the unused corners of the body map take pieces too
    for gy in [1.] if same else np.arange(1.40, .74, -.05):
        for f in np.arange(1.45, .29, -.05): cand.append((np.log(gy) + .75 * np.log(f), gy, f))
    need = sum(area2(i['p']) * i['base'][0] * i['base'][1] for i in items)
    for _, gy, f in sorted(cand, reverse=True):
        W, H = half - 4, min(half - 4, (hi[1] - lo[1] - .5 * max(0, hi[1] - c[1] - .21)) * half * gy); w = HM.warp(half, 0) if same else AT.Warp(lo, hi - lo, (W, H), (2, 2), c, wid, amp, c[1] + .21); fq = w.fwd(q); area = area2(fq)
        if area + need * f * f * .5 > .97 * half * half + room * .6: continue
        O = np.concatenate([left, dil(AT.poly_mask(fq / cell, G, G))], 1)
        r, _ = AT.pack([((i['p'] - i['a']) * i['base'] * f, *((i['b'] - i['a']) * i['base'] * f)) for i in items], 2 * half, half, O, cell) if items else ([], None)
        if r is not None: best = (w, r, f, gy); break
    if best is None: raise SystemExit(m['aid'] + ': atlas does not fit')
    w, r, f, gy = best; w.pos = w.pos + [half, 0]; places.append(dict(map=w, t=tf, mat=m['mat'][tf[0]], kind='face'))
    for i, (x, y, rot) in zip(items, r): places.append(dict(map=AT.Affine(i['a'], i['b'] - i['a'], i['base'] * f, (x, y), rot), t=i['t'], mat=i['k'], kind={'R': 'hair', 'E': 'eye'}.get(i['kind'], 'gear')))
    print(f"   atlas: face height x{gy:.2f}, extras x{f:.2f}, {len(items)} pieces", flush=True); return places

def eye_front(m, e, N=160):
    """depth and uv of one eyeball seen from the front, on an N x N grid -> centre, radius, z buffer, uv buffer, point -> grid function"""
    te = np.where(m['lab'] == e)[0]; P = m['v'][m['tri'][te]]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); te = te[n[:, 2] > 0]; P = m['v'][m['tri'][te]]; lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); r = (hi[0] - lo[0]) / 2; cen = (lo + hi) / 2
    zb = np.full((N, N), -9.); uvm = np.zeros((N, N, 2)); gx = lambda p: (p[..., :2] - cen[:2]) / (2.1 * r) * [1, -1] * N + N / 2
    for t, p in zip(te, P):
        q = gx(p); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), N - 1); yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; b = bary(q, xx + .5, yy + .5)
        if b is None: continue
        ok = (b > -1e-3).all(-1); z = b @ p[:, 2]; s = np.s_[y0:y1 + 1, x0:x1 + 1]; ok &= z > zb[s]; zb[s][ok] = z[ok]; uvm[s][ok] = (b @ m['uv'][t])[ok]
    return cen, r, zb, uvm, gx

def eye_caps(m):
    """LOD1/2 have no eyeballs: the socket behind each eyeball is cut out and its rim closed with a low dome that lies on the eyeball.  Appends the
    dome triangles to the mesh -> cut (socket triangles), cap (dome triangles) masks, vertex positions with the rim lifted onto the eyeball"""
    T = len(m['tri']); w = AP.weld_ids(m['v']); cut = np.zeros(T, bool); add = dict(tri=[], uv=[], nrm=[], lab=[]); v = m['v'].copy(); V, GG = [], []; hb = K.BI['head']
    for e in m['eyes']:
        cen, r, zb, _, gx = eye_front(m, e); N = len(zb); fa = np.where((m['mat'] == m['isl'][m['face']]['mat']) & np.isin(np.array(m['kinds'])[m['lab']], ['N', 'S']))[0]; fa = fa[(m['v'][m['tri'][fa]][..., 2].mean(1) > cen[2] - 5 * r) & (np.linalg.norm(m['v'][m['tri'][fa]].mean(1)[:, :2] - cen[:2], axis=-1) < r * 1.6)]; ball = np.where(m['lab'] == e)[0]
        def surf(p): g = np.clip(gx(p).astype(int), 0, N - 1); return zb[g[..., 1], g[..., 0]]
        both = np.r_[fa, ball]; seen, poss = np.zeros(len(both), np.int64), np.zeros(len(both)); L._ids(m['v'], m['tri'][both], cen, np.array([0, 0, 1.]), 1.7 * r, 900, 900, seen, poss, (np.zeros(len(both), np.uint8), np.zeros((len(both), 6), np.float32), np.full((4, 4), 255, np.uint8), np.ones(len(both))))
        hid = (seen < .4 * poss)[:len(fa)] | (poss[:len(fa)] < 1); near = np.linalg.norm(m['v'][m['tri'][fa]].mean(1)[:, :2] - cen[:2], axis=1) < 1.05 * r; hid &= near; deep = np.argmin(m['v'][m['tri'][fa]][..., 2].mean(1) + 9 * ~hid); tw = w[m['tri'][fa]]
        c = np.full(len(fa), -1); c[hid] = L.parts(m['tri'][fa][hid], w); S = c == c[deep]
        def outside(S): c = L.parts(m['tri'][fa][~S], w); n = np.bincount(c); o = np.zeros(len(fa), bool); o[~S] = c == n.argmax(); return o
        for _ in range(12):
            S = ~outside(S); c = np.full(len(fa), -1); c[S] = L.parts(m['tri'][fa][S], w); S = c == c[deep]; E = {(tw[t, i], tw[t, (i + 1) % 3]) for t in np.where(S)[0] for i in range(3)}; cnt = {}
            for x, y in E:
                if (y, x) not in E: cnt[x] = cnt.get(x, 0) + 1
            bad = [x for x, n in cnt.items() if n > 1]
            if not bad: break
            S |= np.isin(tw, bad).any(1) & near                                                                         # rim touches itself: take the triangles between
        f = fa[S]; E = {}
        for t in f:
            for i in range(3): E[(w[m['tri'][t, i]], w[m['tri'][t, (i + 1) % 3]])] = (t, i)
        rim = {a: (b, E[(a, b)]) for a, b in E if (b, a) not in E}; s = next(iter(rim)); loop = [s]
        while rim[loop[-1]][0] != s and len(loop) <= len(rim): loop.append(rim[loop[-1]][0])
        if len(loop) != len(rim): raise SystemExit(m['aid'] + f': eye socket rim is not one loop ({len(loop)} of {len(rim)})')
        cut[f] = True; q = np.array([v[m['tri'][rim[a][1]]] for a in loop]); z = surf(q); q[:, 2] = np.where(z > -8, np.maximum(q[:, 2], z), q[:, 2]); uv = np.array([m['uv'][rim[a][1]] for a in loop]); n = len(loop)
        for a, p in zip(loop, q): v[w == a, 2] = p[2]
        A = np.linalg.lstsq(np.c_[q[:, :2], np.ones(n)], uv, rcond=None)[0]; c2 = (q[:, :2].min(0) + q[:, :2].max(0)) / 2; top = np.array([*c2, surf(np.array([*c2, 0]))]); uvc = np.array([*c2, 1]) @ A
        vid = [m['tri'][rim[a][1]] for a in loop]; ci = len(v) + len(V); V.append(top); GG.append(np.eye(K.NB)[hb]); nr = lambda p: (p - cen + [0, 0, .6 * r]) / np.linalg.norm(p - cen + [0, 0, .6 * r])
        for i in range(n): j = (i + 1) % n; add['tri'].append([vid[i], vid[j], ci]); add['uv'].append([uv[i], uv[j], uvc]); add['nrm'].append([nr(q[i]), nr(q[j]), nr(top)]); add['lab'].append(m['lab'][f[0]])
    n = len(add['tri']); m['v'] = np.concatenate([m['v'], V]); m['G'] = np.concatenate([m['G'], GG]); v = np.concatenate([v, V])
    for k in add: m[k] = np.concatenate([m[k], np.array(add[k])])
    m['mat'] = np.concatenate([m['mat'], np.full(n, m['mat'][np.where(m['lab'] == m['face'])[0][0]])]); m['two'] = np.concatenate([m['two'], np.zeros(n, bool)]); m['drop'] = np.concatenate([m['drop'], np.ones(n, bool)])
    return np.concatenate([cut, np.zeros(n, bool)]), np.arange(T + n) >= T, v

def paint_eyes(m, atlas, uvpx, cap, v):
    """the domes of LOD1/2 show the eye as seen from the front (at LOD0 this part of the map is hidden behind the eyeball)"""
    tri = m['tri']; src = m['maps'][m['mats'][m['isl'][m['eyes'][0]]['mat']]][..., :3].astype(np.float32) / 255; sh, sw = src.shape[:2]; H, W = atlas.shape[:2]; S = 4; acc = np.zeros((H, W, 3)); wt = np.zeros((H, W))
    for e in m['eyes']:
        cen, r, zb, uvm, gx = eye_front(m, e); N = len(zb); fill = ndimage.distance_transform_edt(zb < -8, return_distances=False, return_indices=True); uvf = uvm[fill[0], fill[1]]
        for t in np.where(cap)[0]:
            p = v[tri[t]]
            if np.sign(p[2, 0]) != np.sign(cen[0]): continue
            q = uvpx[t]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, [W - 1, H - 1]); yy, xx = np.mgrid[y0 * S:(y1 + 1) * S, x0 * S:(x1 + 1) * S]; b = bary(q, (xx + .5) / S, (yy + .5) / S)
            if b is None: continue
            ins = (b > -1e-6).all(-1); pos = b @ p; g = np.clip(gx(pos).astype(int), 0, N - 1); uv = uvf[g[..., 1], g[..., 0]]; col = AT.lin(src[np.clip(((1 - uv[..., 1]) * sh).astype(int), 0, sh - 1), np.clip((uv[..., 0] * sw).astype(int), 0, sw - 1)])
            shade = np.clip(1 - .5 * np.clip((pos[..., 1] - cen[1] - .001) / .006, 0, 1), .5, 1)[..., None]                     # the upper lid throws a shadow
            rd = lambda a: a.reshape(y1 + 1 - y0, S, x1 + 1 - x0, S, -1).mean((1, 3)); s = np.s_[y0:y1 + 1, x0:x1 + 1]; acc[s] += rd(col * shade * ins[..., None]); wt[s] += rd(ins.astype(float))[..., 0]
    a = np.minimum(wt, 1)[..., None]; atlas[:] = atlas * (1 - a) + acc / np.maximum(wt, 1e-6)[..., None] * a

def bary(q, x, y):
    d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
    if abs(d) < 1e-9: return None
    b = ((x - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (y - q[0, 1])) / d; c = ((q[1, 0] - q[0, 0]) * (y - q[0, 1]) - (x - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
    return np.stack([1 - b - c, b, c], -1)

def hair_normals(m, tri):
    """hair cards and tufts are lit like one round volume, both sides the same"""
    kinds = np.array(m['kinds'])[m['lab'][tri]]; t = tri[(kinds == 'R') & np.array([n.endswith('_opacity') for n in m['mats']])[m['mat'][tri]]]
    if not len(t): return
    c = m['rig'].wp[K.BI['head']] + [0, .075, .01]; p = m['v'][m['tri'][t]]; o = p - c; o[..., 1] *= .6; o /= np.linalg.norm(o, axis=-1, keepdims=True) + 1e-9; n = m['nrm'][t]; n = n * np.where((n * o).sum(-1, keepdims=True) < 0, -1, 1); r = .75 * o + .25 * n
    m['nrm'][t] = r / (np.linalg.norm(r, axis=-1, keepdims=True) + 1e-9)

def atlas(m, places, half, hero):
    """-> linear colour, alpha, sources; m gets labmap (island that owns each texel) and strict (the same, -2 away from the islands)"""
    W, H = 2 * half, half; src = []
    for p in places:
        im = m['maps'][m['mats'][p['mat']]].astype(np.float32) / 255; c = AT.lin(im[..., :3]); hair = p['kind'] in ('hair', 'gear') and im.shape[2] == 4
        src.append(dict(map=p['map'], tris=img(m['uv'][p['t']]), img=np.dstack([c, im[..., 3]]) if im.shape[2] == 4 else c, hair=hair)); p['cut'] = hair
    col, hal, hcov, own = AT.render(src, W, H, ss=4 if not hero else 3, margin=4 if not hero else 7)
    kinds = np.array(m['kinds']); uniform = m['aid'] in AL.UNIFORM; lab = np.full((H, W), -1, np.int32); cut = np.array([p['cut'] for p in places])
    for pi, p in enumerate(places):
        q = np.round(p['map'].fwd(img(m['uv'][p['t']])) * 16 - 8).astype(np.int32)
        for t, a in zip(p['t'], q): cv2.fillConvexPoly(lab, a, int(m['lab'][t]), cv2.LINE_8, 4)
    far, ind = ndimage.distance_transform_edt(lab < 0, return_indices=True); lab = lab[ind[0], ind[1]]
    alpha = np.where(np.isin(kinds[lab], ['T', 'H']) & (not uniform), .5, 1.0); zone = cut[own]
    if zone.any(): a, thr = AT.binarise(hal, hcov > .02); alpha = np.where(zone, np.where(hcov > .02, a, 0), alpha)
    head = (lab == m['face']) & ~zone if not hero else None; h = HM.on_atlas(m['maps'][m['mats'][places[1]['mat']]][..., :3], m['rig'].sex, AL.BALD.get(m['aid'], 0), m['aid'] in AL.BEARD, m['aid'] in AL.BOB, half) if head is not None and head.any() and m['aid'] != 'police_female_01' else None
    m['cols'] = mean_colours(m, col, np.where(zone, hcov, 1), alpha, lab, kinds, own, places)
    if h is not None: alpha = np.where(head, 1 - h * HM.DEPTH, alpha); m['cols']['lum'] = HM.lums(col, np.where(zone, hcov, 1) * (kinds[lab] == 'R') * (alpha > .5), h * head, kinds[lab] == 'B', half)
    m['labmap'], m['strict'] = lab, np.where(far > 2.5 * half / 512, -2, lab); return col, alpha, src

def mean_colours(m, col, cov, alpha, lab, kinds, own, places):
    """mean sRGB colour per part, so that the game can recolour towards an exact colour (new = texel / mean * wanted)"""
    k = kinds[lab]; o = {}; ok = (cov > .5) & (alpha >= .5); mean = lambda s: [int(round(x)) for x in AT.gam(col[s].mean(0)) * 255]
    for n, c in dict(top='T', bottom='B', headwear='H', hair='R', shoes='F').items():
        s = ok & (k == c)
        if s.sum() > 60: o[n] = mean(s)
    f = places[1]; v = m['v'][m['tri'][f['t']]]; e = np.array([m['isl'][i]['c'] for i in m['eyes']]); q = f['map'].fwd(img(m['uv'][f['t']])); H, W = lab.shape
    def patch(sel): r = np.zeros((H, W), np.uint8); [cv2.fillConvexPoly(r, np.round(a).astype(np.int32), 1) for a in q[sel]]; return r > 0
    c = v.mean(1); cheek = (np.abs(np.abs(c[:, 0]) - .036) < .014) & (c[:, 1] < e[:, 1].mean() - .018) & (c[:, 1] > e[:, 1].mean() - .045) & (c[:, 2] > e[:, 2].mean() - .02); o['skin'] = mean(patch(cheek) if m['aid'] != 'police_female_01' else ok & (k == 'S'))
    top = patch(c[:, 1] > e[:, 1].mean() + .095)
    if 'hair' not in o and 'headwear' not in o and top.sum() > 40 and m['aid'] != 'police_female_01': o['hair'] = mean(top)
    return o

def normal_atlas(m, places, half):
    """same layout as the colour atlas.  Rocketbox normal maps: x right, y up (OpenGL), blue is constant and is rebuilt here"""
    src = []
    for p in places:
        f = m['nmaps'][m['mats'][p['mat']]]; n = np.array(Image.open(f).convert('RGB')).astype(np.float32) / 127.5 - 1 if f else np.zeros((64, 64, 3), np.float32); l = np.minimum(1, .97 / np.maximum(np.hypot(n[..., 0], n[..., 1]), 1e-6))
        n[..., 0] *= l; n[..., 1] *= l; n[..., 2] = np.sqrt(1 - n[..., 0] ** 2 - n[..., 1] ** 2); src.append(dict(map=p['map'], tris=img(m['uv'][p['t']]), img=n))
    n = AT.render(src, 2 * half, half, ss=3, margin=7, normals=True)[0]; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; return n

def tangents(r):
    """per-vertex tangent (+u) and handedness for v up: bitangent = cross(n, t) * w"""
    v, uv, ix, n = r['v'], r['uv'], r['ix'], r['n']; e1, e2 = v[ix[:, 1]] - v[ix[:, 0]], v[ix[:, 2]] - v[ix[:, 0]]; d1, d2 = uv[ix[:, 1]] - uv[ix[:, 0]], uv[ix[:, 2]] - uv[ix[:, 0]]; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; s = np.sign(det)[:, None]
    T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * s; B = (e2 * d1[:, :1] - e1 * d2[:, :1]) * s; tt, bb = np.zeros_like(v), np.zeros_like(v)
    for k in range(3): np.add.at(tt, ix[:, k], T); np.add.at(bb, ix[:, k], B)
    t = tt - n * (n * tt).sum(1, keepdims=True); l = np.linalg.norm(t, axis=1, keepdims=True); alt = np.cross(n, [0, 1., .01]); t = np.where(l > 1e-12, t / np.maximum(l, 1e-12), alt / (np.linalg.norm(alt, axis=1, keepdims=True) + 1e-9)); w = np.where((np.cross(n, t) * bb).sum(1) < 0, -1, 1); return np.c_[t, w]

def lod_mesh(m, tri, uvn, v=None):
    """unique vertices of the triangles, atlas uv, seam marks"""
    d = dict(m); d['uv'] = uvn; d['v'] = m['v'] if v is None else v; keep = np.zeros(len(m['tri']), bool); keep[tri] = True; s = A.split(d, keep); s['G'] = m['G'][s['vid']]
    t = np.where(keep)[0]; own = np.empty(len(s['v']), int); own[s['ix'].reshape(-1)] = np.repeat(m['lab'][t], 3); s['isl'] = own
    _, w = np.unique(np.round(s['v'] * 20000).astype(int), axis=0, return_inverse=True); w = w.reshape(-1); q = np.round(s['uv'] * 4096).astype(np.int64); key = q[:, 0] * 8192 + q[:, 1]; o = np.lexsort((key, w)); same = (w[o][1:] == w[o][:-1]) & (key[o][1:] != key[o][:-1]); bad = np.zeros(w.max() + 1, bool); bad[w[o][1:][same]] = True
    s['seam'] = np.where(bad[w], 2, 0).astype(np.uint8); s['face'] = (own == m['face']).astype(float); return s

def card_info(m, tri):
    """what avatar_lod.visible needs to see through the gaps of hair cards"""
    op = [k for k, n in enumerate(m['mats']) if n in m['maps'] and m['maps'][n].shape[2] == 4]; n = len(op); al = np.full((4, 4), 255, np.uint8); uv = img(m['uv'][tri]).reshape(-1, 3, 2); test = np.isin(m['mat'][tri], op)
    if n: al = np.ascontiguousarray(np.concatenate([cv2.resize(m['maps'][m['mats'][k]][..., 3], (1024, 1024), interpolation=cv2.INTER_AREA) for k in op], 1))
    for i, k in enumerate(op): t = m['mat'][tri] == k; uv[t, :, 0] = (np.clip(uv[t, :, 0], .0005, .9995) + i) / n
    uv = np.ascontiguousarray(uv.reshape(-1, 6), np.float32); cov = np.ones(len(tri)); rng = np.random.default_rng(1); b = rng.dirichlet([1, 1, 1], 64); p = np.einsum('sk,tkc->tsc', b, uv.reshape(-1, 3, 2)); h, w = al.shape
    hit = al[np.clip((p[..., 1] * h).astype(int), 0, h - 1), np.clip((p[..., 0] * w).astype(int), 0, w - 1)] >= 110; cov[test] = hit.mean(1)[test]
    return np.ascontiguousarray(test * 1 + m['two'][tri] * 2, np.uint8), uv, al, cov

def join(body, h, one=None):
    """all pieces plus the hair cards; every card gets its reversed twin (same vertices), so the whole avatar can be drawn with front faces only.
    one = centre of the hair: coarse level, only the side that faces outwards is kept"""
    if h and one is not None: v, ix = h['v'], h['ix']; a, b, c = v[ix[:, 0]], v[ix[:, 1]], v[ix[:, 2]]; f = (np.cross(b - a, c - a) * ((a + b + c) / 3 - one)).sum(1) < 0; h = dict(h, ix=np.where(f[:, None], ix[:, [0, 2, 1]], ix))
    all_ = body + ([h] if h else []); off = np.r_[0, np.cumsum([len(r['v']) for r in all_])]; o = {k: np.concatenate([r[k] for r in all_]) for k in ('v', 'n', 'uv', 'G', 'part')}; ix = [r['ix'] + d for r, d in zip(all_, off)]
    if h and one is None: ix.append(ix[-1][:, [0, 2, 1]])
    o['ix'] = np.concatenate(ix); o['err'] = max(r['err'] for r in all_); return o

def flat_uv(m, uvn, c8, lab, tri, most=40):
    """gear-laden dark uniforms have so many uv islands that their seams block any strong reduction: for the last level islands of nearly one
    dark colour all point to a single texel of that colour"""
    ids = sorted(set(m['lab'][tri])); u = uvn.copy()
    if len(ids) <= most: return u
    c = c8.astype(float); st = {i: (c[lab == i].mean(0), c[lab == i].std(0).max(), (lab == i).sum()) for i in ids if (lab == i).any()}; pick = sorted((i for i in st if st[i][0].max() < 62 and st[i][1] < 17 and i != m['face']), key=lambda i: -st[i][2])
    if not pick: return u
    b = cv2.blur(c, (7, 7)); groups = []
    for i in pick:                                                                                            # greedy colour groups, the biggest islands first
        g = next((g for g in groups if np.abs(st[g[0]][0] - st[i][0]).max() < 14), None); groups.append([i]) if g is None else g.append(i)
    for g in groups:
        mean = sum(st[i][0] * st[i][2] for i in g) / sum(st[i][2] for i in g); inner = ndimage.binary_erosion(lab == g[0], iterations=4); inner = inner if inner.any() else lab == g[0]; d = np.abs(b - mean).sum(-1) + 999 * ~inner; y, x = np.unravel_index(d.argmin(), d.shape); u[np.isin(m['lab'], g)] = [(x + .5) / c8.shape[1], 1 - (y + .5) / c8.shape[0]]
    print(f'   {len(pick)} of {len(ids)} dark islands share {len(groups)} texels at the last level'); return u

def surface(aid, rawav, clips, hero=False):
    """everything that does not depend on the level of detail: mesh, what can be seen of it, what lies under what, atlas -> dict"""
    m = AP.prepare(aid, rawav); cut, cap, flat = eye_caps(m); kinds = np.array(m['kinds']); half = 1024 if hero else 512; T = len(m['tri']); kt = kinds[m['lab']]; tri = np.where((kt != 'D') & ~m['drop'])[0]; weld = AP.weld_ids(m['v'])
    ratio, share, naked = np.zeros(T), np.zeros(T), np.zeros(T); info = card_info(m, tri); ratio[tri], share[tri] = L.visible(m['v'], m['tri'][tri], m['G'], m['rig'], clips, info); sk = tri[kt[tri] != 'R']; naked[sk] = L.bare(m['v'], m['tri'][sk], m['rig'], card_info(m, sk))
    two = m['two']; sewn = (np.arange(T) >= T - m['sewn'] - cap.sum()) & ~cap; body = np.isin(np.arange(T), tri) & ~two; S = dict(m=m, half=half, hero=hero, cut=cut, cap=cap, flat=flat, weld=weld, ratio=ratio, share=share, two=two, sewn=sewn, body=body, kt=kt)
    if not hero and aid not in AL.UNIFORM and (kt[tri] == 'R').any():                                            # hair may be taken off in the game: the scalp under it stays at every level
        up = (m['lab'] == m['face']) & (m['v'][m['tri']].mean(1)[:, 1] > m['rig'].wp[K.BI['head']][1] - .03) & ~cap & ~cut; hid = up & (naked > ratio); fa = L.areas(m['v'], m['tri']); see = up & ~hid & (share > 0); per = share[see].sum() / max(fa[see].sum(), 1e-9); ratio[hid] = np.maximum(ratio[hid], .6 * naked[hid]); share[hid] = np.maximum(share[hid], .45 * per * fa[hid] * np.minimum(1, 2 * naked[hid])); S['open'] = True
    keep = S['keep'] = pick(S, .006, .02, 0); m['keep'] = keep; tri = np.where(keep)[0]
    hair_normals(m, tri); places = layout(m, tri, half, hero); uvpx = np.zeros((T, 3, 2))
    for p in places: uvpx[p['t']] = p['map'].fwd(img(m['uv'][p['t']]))
    where = {l: p['map'] for p in places for l in set(m['lab'][p['t']])}
    for t in np.where(cap)[0]: uvpx[t] = where[m['lab'][t]].fwd(img(m['uv'][t]))
    col, alpha, src = atlas(m, places, half, hero); paint_eyes(m, col, uvpx, cap, flat)
    c8 = np.clip(AT.gam(col) * 255 + .5, 0, 255).astype(np.uint8)
    if not hero: b = cv2.GaussianBlur(c8.astype(np.float32), (0, 0), .8); c8 = np.clip(c8 + .35 * (c8 - b) + .5, 0, 255).astype(np.uint8)          # small unsharp mask after the 4x reduction
    a8 = np.clip(alpha * 255 + .5, 0, 255).astype(np.uint8); uvn = np.clip(img(uvpx / [2 * half, half]), 0, 1); part = np.array([AL.PART.get(k, 0) for k in kinds]); part[m['face']] = 0 if hero or aid == 'police_female_01' else AL.PART['head']
    vr = np.zeros(weld.max() + 1); np.maximum.at(vr, weld[m['tri'][tri]].reshape(-1), np.repeat(ratio[tri], 3)); inward = L.towards_bone(m['v'], m['G'], m['rig'])
    bt = np.where(keep & body)[0]; cover = L.covered(m['v'], m['tri'][bt], L.parts(m['tri'][bt], weld), -inward, .13 if aid in AL.LONG else .075); cw = np.zeros(weld.max() + 1, int); np.maximum.at(cw, weld, cover)
    S.update(places=places, uvn=uvn, c8=c8, a8=a8, part=part, vr=vr, inward=inward, cover=cw[weld], skull=skull(m, S, naked)); return S

def pick(S, limit, cards, least):
    """triangles of one level of detail: seen often enough, plus their neighbours; pieces that hardly show are left out"""
    m, two, body, weld, ratio = S['m'], S['two'], S['body'], S['weld'], S['ratio']; k = np.zeros(len(two), bool); b = np.where(body)[0]; k[b] = L.ring(ratio[b] > np.where(m['lab'][b] == m['face'], .006, limit), m['tri'][b], weld); k |= S['sewn']; k |= two & (ratio > cards)
    for g in (k & ~two, k & two):
        i = np.where(g)[0]
        if not len(i): continue
        c = L.parts(m['tri'][i], weld); a = np.bincount(c, S['share'][i]); k[i[a[c] < least]] = False
    return k

def skull(m, S, naked):
    """avatars with hair cards: the scalp that the cards hide at the first level, drawn in one dark hair colour under the coarser hair of the next levels"""
    f = m['lab'] == m['face']; c = m['v'][m['tri']].mean(1); hd = m['rig'].wp[K.BI['head']]
    if (S['keep'] & (S['kt'] == 'R')).sum() < 40 or m['aid'] in AL.UNIFORM: return None
    t = f & (S['ratio'] < .10) & (naked > .12) & (c[:, 1] > hd[1] - .01) & ~S['cap'] & ~S['cut']
    if t.sum() < 30: return None
    t = np.where(f)[0][L.ring(t[f], m['tri'][f], S['weld'])]; return t[c[t, 1] > hd[1] - .02]

PICK = pick
LEVELS = dict(                                                                    # settings per level, see levels()
    hero=[dict(pick=None), dict(pick=(.01, .03, 0), target=2600, hair=260, deep=.006, job=dict(stretch=dict(head=1.7, neck=1.2, handL=1.15, handR=1.15), flags=['RegularizeLight'], face=2), hjob={})],
    crowd=[dict(pick=None, target=4900, hair=480, eyes=True, under=.008, job=dict(stretch=dict(head=1.7, neck=1.2, handL=1.15, handR=1.15), flags=['RegularizeLight']), hjob={}),
           dict(pick=(.03, .06, .0004), target=1480, hair=130, deep=.012, under=.018, fit=.008, soft=.008, skull=(34, .004), job=dict(stretch=dict(head=2.1, neck=1.2, handL=1.15, handR=1.15), flags=['RegularizeLight', 'Permissive'], wuv=1.6, ww=.35, face=3), hjob={}),
           dict(pick=(.08, .12, .004), target=495, hair=60, deep=.02, under=.05, fit=.035, soft=.02, skull=(22, .008), least=10, sides=1, last=True, job=dict(stretch=dict(head=3.2), flags=['Permissive'], wuv=1.0, wn=.2, ww=.25, face=1.3), hjob={})])
HAIR = dict(flags=['Permissive'], wuv=.6, wn=.15, ww=.2)

def levels(S, meshopt, table=None):
    table = table or LEVELS['hero' if S['hero'] else 'crowd']; return [level(S, meshopt, **q) for q in table]

def level(S, meshopt, pick=None, target=10 ** 6, hair=10 ** 6, eyes=None, deep=0, under=0, fit=0, soft=0, skull=None, least=8, sides=2, last=False, job=None, hjob=None):
    """one level of detail: hair cards, then every connected piece of the body, each reduced to its own budget.
    deep: hardly visible layers (shirt tails, waistbands) move inwards by up to so many metres, under: the same for everything right under another garment, so that it cannot
    poke through once the cloth above gets coarse; fit: how far refit() may move a vertex; soft: radius of soft_normals(); skull: triangles and depth of the scalp under hair cards"""
    m, two, kt, cap, cut, weld = (S[k] for k in ('m', 'two', 'kt', 'cap', 'cut', 'weld')); aid = m['aid']; eyes = pick is None if eyes is None else eyes; k = S['keep'] if pick is None else PICK(S, *pick); uvs = S['uvn']; job = job or {}; hb = K.BI['head']; hd = m['rig'].wp[hb]
    shell = H.shell(S) if last else None                                                                      # last level: one closed shell instead of all loose hair
    if shell: k = k & (kt != 'R'); k[shell[2]] = False; target -= shell[1]
    if last: k = k & ~np.isin(m['lab'], AL.numbers(AL.LAST_DROP.get(aid, ''))); uvs = flat_uv(m, uvs, S['c8'], m['labmap'], np.where(S['keep'])[0])
    t = np.where((k & ~two & (eyes | (kt != 'E') & ~cut)) | (cap & (not eyes)))[0]; h = np.where(k & two)[0]; work = []; out = []
    if len(h): work.append(('cards', lod_mesh(m, h, uvs), dict(HAIR, target=min(hair, len(h)), **hjob))); target -= sides * min(hair, len(h))
    v = (m['v'] if eyes else S['flat']) + S['inward'] * np.maximum(deep * np.clip(1 - S['vr'][weld] / .15, 0, 1) * (m['G'][:, hb] < .5), under * AL.LONG.get(aid, 1) * np.array([0, .25, 1])[S['cover']])[:, None]
    if last and aid in AL.LAST_BACK: a, d = AL.LAST_BACK[aid]; v[np.unique(m['tri'][np.isin(m['lab'], AL.numbers(a))]), 2] -= d
    if shell: work.append(('shell', shell[0], dict(job, target=shell[1], stretch={}, face=1, wuv=0, wn=.3)))
    elif skull and S['skull'] is not None:
        g = lod_mesh(m, S['skull'], hair_texel(S, uvs), m['v'] + S['inward'] * skull[1]); g['seam'][:] = 0; g['face'][:] = 0; work.append(('scalp', g, dict(job, target=skull[0], stretch={}, face=1))); target -= skull[0]
    c = L.parts(m['tri'][t], weld); n = np.bincount(c); area = np.bincount(c, S['share'][t]); floor = np.zeros(len(n), int)
    for side in (-1, 1):                                                                       # one shoe per foot is always there
        x = np.where((kt[t] == 'F') & (np.sign(m['v'][m['tri'][t]][..., 0].mean(1)) == side))[0]
        if len(x): floor[np.bincount(c[x], S['share'][t[x]], len(n)).argmax()] = 14 if last else 24
    goal = L.budgets(n, area, target, least, floor); ball = np.bincount(c, kt[t] == 'E') > 0
    if ball.any(): want = np.minimum(n[ball], 84); goal[goal.argmax()] -= (want - goal[ball]).sum(); goal[ball] = want                                       # round eyes at the first level
    for i in np.argsort(-goal): work += [('body', lod_mesh(m, t[c == i], uvs, v), dict(target=int(goal[i]), **job))] if goal[i] else []
    same = [j['target'] >= len(g['ix']) for _, g, j in work]; todo = [w[1:] for w, s in zip(work, same) if not s]; res = iter(L.reduce(todo, m['rig'], meshopt) if todo else []); cards = None
    for (what, g, j), s in zip(work, same):
        r = dict(g, src=np.arange(len(g['v'])), err=0) if s else next(res); r['part'] = S['part'][g['isl'][r['src']]] if what in ('body', 'cards') else np.full(len(r['v']), AL.PART['R'])
        if what == 'shell': r = H.wrap(L.soft_normals(L.refit(r, g, .012, skull=.012), g, .03), S, g)
        elif what == 'cards': r = r if eyes else L.no_needles(r); cards = L.big_only(r) if last else r; continue
        elif not eyes: r = L.refit(r, g, fit) if fit and not s else r; r = L.mend_normals(r) if not soft or s else L.soft_normals(r, g, soft); r = L.tidy(r, *(.0016, 9) if last else ()); r = r if s else L.mend_uv(r, g, m['strict'])
        out.append(r)
    return join(out, cards, None if sides == 2 else hd + [0, .04, -.01])

def hair_texel(S, uvs):
    """uv in which everything shows one opaque texel of a rather dark hair colour"""
    m = S['m']; zone = np.array(m['kinds'])[m['labmap']] == 'R'; solid = ndimage.binary_erosion(zone & (S['a8'] > 240), iterations=2); solid = solid if solid.any() else zone & (S['a8'] > 240); b = cv2.blur(S['c8'].astype(np.float32), (5, 5)); want = b[solid].mean(0) * .8; d = np.abs(b - want).sum(-1) + 999 * ~solid; y, x = np.unravel_index(d.argmin(), d.shape); H, W = zone.shape
    u = uvs.copy(); u[S['skull']] = [(x + .5) / W, 1 - (y + .5) / H]; return u

def build(aid, rawav, clips, out, meshopt, hero=False):
    t0 = time.time(); S = surface(aid, rawav, clips, hero); t1 = time.time(); lods = levels(S, meshopt); m = S['m']; write(m, lods, S['c8'], S['a8'], out, hero)
    if hero:                                                                      # slopes with constant blue: the same directions as a common normal map after normalising, a quarter smaller
        n = normal_atlas(m, S['places'], S['half']); x = np.clip(np.round(n[..., :2] / np.maximum(n[..., 2:], .05) * .6 * 63.75) * 2, -126, 126); Image.fromarray(np.dstack([x + 128, np.full(x.shape[:2], 204)]).astype(np.uint8)).save(os.path.join(out, 'hero_n.webp'), lossless=True, quality=100, method=6)
    print(f"{aid}: {len(m['tri'])} -> {S['keep'].sum()} triangles, LODs {[len(r['ix']) for r in lods]} vertices {[len(r['v']) for r in lods]} err {[round(float(r['err']), 4) for r in lods]}  {t1 - t0:.1f} + {time.time() - t1:.1f} s", flush=True); return S, lods

def write(m, lods, c8, a8, out, hero):
    rg = m['rig']; aid = m['aid']; kinds = np.array(m['kinds']); buf = {}; meta = dict(id=aid, sex=rg.sex, height=K.HEIGHT[rg.sex], posScale=round(rg.scale, 5), restT=np.round(rg.T, 5).tolist(), restR=np.round(rg.R, 6).tolist(), uvFlip=True, lods=[])
    for i, r in enumerate(lods):
        j, w = A.top_weights(r['G'])
        if hero: buf[f'tg{i}'] = np.round(tangents(r) * 127).astype(np.int8)
        buf |= {f'p{i}': np.round(r['v'] * 1000).astype(np.int16), f'n{i}': np.round(r['n'] * 127).astype(np.int8), f'uv{i}': np.round(r['uv'] * 65535).astype(np.uint16), f'ji{i}': j, f'jw{i}': w, f'pt{i}': r['part'].astype(np.uint8), f'ix{i}': r['ix'].astype(np.uint16)}; meta['lods'].append(dict(v=len(r['v']), t=len(r['ix'])))
    v = lods[0]['v']; meta['top'] = round(float(v[:, 1].max()), 3); meta['sole'] = round(float(v[:, 1].min()), 4)
    meta['grip'] = {s: dict(p=np.round(g['p'], 4).tolist(), axis=np.round(g['axis'], 4).tolist()) for s, g in m['grip'].items()}
    meta['cols'] = m['cols']
    name = 'hero' if hero else 'av_' + aid; pack.write_pack(os.path.join(out, name + '.pack.json'), meta, buf)
    Image.fromarray(np.dstack([c8, a8])).save(os.path.join(out, (name + '_c.webp') if hero else name + '.webp'), quality=88 if hero else 86, method=6, exact=True, alpha_quality=100)

if __name__ == '__main__':
    a = sys.argv[1:]; opt = {}
    for k in ('--hero', '--meshopt'):
        if k in a: i = a.index(k); opt[k] = a[i + 1]; del a[i:i + 2]
    rawav, cl, out = a[:3]; ids = a[3:]; clips = K.read_clips(cl); mo = opt.get('--meshopt') or os.environ.get('MESHOPT', '.'); os.makedirs(out, exist_ok=True)
    if '--hero' in opt: build(opt['--hero'], rawav, clips, out, mo, True)
    elif not ids: ids = sorted(f[:-4] for f in os.listdir(rawav) if f.endswith('.npz'))
    for i in ids: build(i, rawav, clips, out, mo)
