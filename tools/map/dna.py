"""Building DNA: one compact record of facts per building -> game/assets/city/dna.pack.json, and the openings of the 64 facade tiles.

  python dna.py openings      facade_m/h.webp -> game/assets/tex/facade_open.json (run again when the tiles are rendered again)
  python dna.py roofs [n]     measures the roofs on the 2026 aerial photo (numbers only) -> $WORK/roofs.pkl ; resumes where it stopped
  python dna.py pack          facts + roofs + photo survey -> game/assets/city/dna.pack.json

Sources: municipal GIS layers 513 buildings, 527 addresses, 682 preservation, 499 building permits, 514 land use, the municipal aerial photo 2026
(credit "עיריית תל אביב-יפו"), tools/facades/survey/*.json (what street photos show). No picture is stored, layer 925 is never used.
"""
import collections, glob, json, math, os, pickle, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
GAME = os.path.join(HERE, '../../game/assets/'); WORK = os.environ.get('FACWORK', '/tmp/claude-0/s/565722510795/scratchpad/fac/')


# ------------------------------------------------------------------------------------------------ openings of the facade tiles
def openings():
    """rectangles in metres from the lower left corner of the tile: `open` = holes in the wall (d = depth), glass inside them, `out` = things that stick out"""
    from PIL import Image
    from scipy import ndimage as nd
    T = GAME + 'tex/'; info = json.load(open(T + 'facade.json')); H = np.asarray(Image.open(T + 'facade_h.webp').convert('L')).astype(float); M = np.asarray(Image.open(T + 'facade_m.webp').convert('RGB')).astype(float) / 255
    S = H.shape[0] // 8; K = M.shape[0] // 8; px = 3.2 / S; out = []
    M = M.reshape(8, K, 8, K, 3).transpose(0, 2, 1, 3, 4).reshape(64, K, K, 3); k = K // S; M = M.reshape(64, S, k, S, k, 3).mean((2, 4)); H = H.reshape(8, S, 8, S).transpose(0, 2, 1, 3).reshape(64, S, S)
    rect = lambda s: [float(round(v, 3)) for v in (s[1].start * px, 3.2 - s[0].stop * px, s[1].stop * px, 3.2 - s[0].start * px)]
    for t in info:
        i = t['i']; d = (H[i] - 128) * .004; gl = M[i, ..., 0] > .2; e = dict(i=i, name=t['name'], style=t['style'], kind=t['kind'], open=[], out=[])
        # holes: deeper than 2.5 cm, or glass; small bars inside a window do not split it
        hole = nd.binary_closing((d > .025) | gl, np.ones((9, 9))) if t['kind'] not in ('curtain',) else gl | (d > .025); lab, n = nd.label(hole)
        for j, s in enumerate(nd.find_objects(lab)):
            w, h = (s[1].stop - s[1].start) * px, (s[0].stop - s[0].start) * px
            if w * h < .05 or min(w, h) < .16: continue
            m = lab[s] == j + 1; r = rect(s); q = dict(r=r, d=round(float(np.median(d[s][m])), 3), f=round(float(m.mean()), 2)); g = gl[s] & m
            if g.sum() > 12:
                a = np.argwhere(g); q['g'] = rect((slice(s[0].start + a[:, 0].min(), s[0].start + a[:, 0].max() + 1), slice(s[1].start + a[:, 1].min(), s[1].start + a[:, 1].max() + 1))); q['gd'] = round(float(np.median(d[s][g])), 3)
            e['open'].append(q)
        e['open'].sort(key=lambda q: -(q['r'][2] - q['r'][0]) * (q['r'][3] - q['r'][1])); e['open'] = e['open'][:8]
        lab, n = nd.label(nd.binary_closing(d < -.05, np.ones((3, 3))))
        for j, s in enumerate(nd.find_objects(lab)):
            w, h = (s[1].stop - s[1].start) * px, (s[0].stop - s[0].start) * px
            if w * h < .012: continue
            m = lab[s] == j + 1; z = float(-np.percentile(d[s][m], 20)); kind = 'pipe' if h > 1.2 and w < .7 else 'ledge' if w > 4 * h else 'box' if z > .2 else 'part'; e['out'].append(dict(r=rect(s), d=round(z, 3), k=kind))
        e['out'].sort(key=lambda q: -(q['r'][2] - q['r'][0]) * (q['r'][3] - q['r'][1])); e['out'] = e['out'][:6]; out.append(e)
    # openings of the entrances and shop fronts of the kit: x0, y0, x1, y1, height of the whole part, depth of the room behind the wall
    from pack import read_pack
    try: mod = read_pack(GAME + 'landmarks/facade_kit.pack.json')[0]['modules']; holes = {k: [*e['hole'], round(e['box'][4], 2), round(-e['box'][2], 2)] for k, e in mod.items() if e.get('hole')}
    except Exception as e: print('no kit', e); holes = json.load(open(T + 'facade_open.json')).get('holes', {})
    json.dump(dict(tile=3.2, tiles=out, holes=holes), open(T + 'facade_open.json', 'w'), separators=(',', ':')); print('facade_open.json', os.path.getsize(T + 'facade_open.json'), 'bytes')
    for e in out: print(e['i'], e['name'], ' '.join(f"{q['r']}d{q['d']}" + (f"g{q['g']}" if 'g' in q else '') for q in e['open'][:3]), '| out', ' '.join(f"{q['k']}{q['r']}d{q['d']}" for q in e['out'][:4]))


# ------------------------------------------------------------------------------------------------ facts
ERA = ['none', 'eclectic', 'international', 'b50', 'b70', 'b90', 'new', 'tower', 'stone', 'public', 'office', 'office_new', 'shed', 'army']; EI = {k: i for i, k in enumerate(ERA)}
FIN = ['plaster', 'spritz', 'stone', 'tiles', 'concrete', 'metal']          # wall finish
BAL = ['auto', 'curve', 'solid', 'pipe', 'bars', 'glass', 'stone', 'closed', 'none']
PRES, ECL, RENO, SCAF, ARCADE, ARMY, SURVEY, HOTEL = (1 << i for i in range(8))
# wall colours (sRGB, as seen in even daylight): Tel Aviv is off-white, cream and warm grey with a little sand, pale yellow and faded pink
WHITE = [(243, 241, 236), (240, 237, 229), (236, 234, 228), (245, 243, 240)]; OFF = [(236, 229, 214), (231, 223, 206), (238, 232, 219), (229, 222, 209)]; CREAM = [(232, 219, 190), (236, 224, 198), (226, 212, 182), (233, 215, 184)]
GREY = [(203, 198, 188), (192, 187, 177), (212, 207, 198), (181, 176, 167), (199, 190, 176)]; SAND = [(214, 197, 166), (205, 187, 155), (222, 206, 178), (196, 178, 149)]; YELL = [(238, 223, 172), (232, 213, 156), (241, 229, 188)]; PINK = [(226, 194, 176), (219, 182, 163), (233, 207, 194)]
GREEN = [(199, 207, 190), (188, 199, 184)]; BLUE = [(197, 209, 214)]; TERRA = [(196, 142, 114), (184, 128, 104)]; BROWN = [(158, 134, 110), (142, 122, 102)]; JSTONE = [(224, 207, 176), (216, 198, 168), (230, 216, 190), (208, 192, 164)]; DARK = [(112, 110, 108), (94, 92, 91)]
MIX = dict(eclectic=[(YELL, 24), (PINK, 20), (CREAM, 24), (OFF, 14), (GREEN, 6), (TERRA, 6), (BLUE, 4)], international=[(OFF, 36), (WHITE, 19), (GREY, 20), (CREAM, 16), (SAND, 4), (YELL, 3), (PINK, 2)], b50=[(GREY, 31), (OFF, 31), (CREAM, 14), (WHITE, 11), (SAND, 7), (GREEN, 2), (PINK, 2), (YELL, 2)],
    b70=[(GREY, 34), (OFF, 26), (SAND, 16), (WHITE, 9), (CREAM, 8), (BROWN, 7)], b90=[(JSTONE, 34), (OFF, 22), (WHITE, 18), (CREAM, 14), (GREY, 8), (PINK, 4)], new=[(WHITE, 58), (GREY, 18), (OFF, 16), (DARK, 5), (JSTONE, 3)], tower=[(WHITE, 60), (GREY, 25), (JSTONE, 15)], stone=[(CREAM, 30), (OFF, 40), (JSTONE, 30)],
    public=[(GREY, 45), (OFF, 25), (WHITE, 20), (SAND, 10)], office=[(GREY, 40), (SAND, 22), (OFF, 22), (WHITE, 8), (BROWN, 8)], office_new=[(WHITE, 40), (GREY, 34), (DARK, 12), (JSTONE, 14)], shed=[(GREY, 60), (OFF, 25), (SAND, 15)], army=[(SAND, 45), (GREY, 30), (CREAM, 25)], none=[(OFF, 30), (GREY, 30), (CREAM, 25), (SAND, 15)], clean=[(WHITE, 66), (OFF, 22), (CREAM, 7), (GREY, 5)])


def city():
    """the building list exactly as the game reads it"""
    from pack import read_pack
    from shapely.geometry import Polygon
    m, b = read_pack(GAME + 'city/city.pack.json'); bm, bn, bv, be = b['bm'], b['bn'], b['bv'].reshape(-1, 2) / 20., b['be']; ir = iv = 0; out = []
    for k in range(len(bm)):
        nr = int(bn[ir]); ir += 1; rs = []; ee = []
        for _ in range(nr): c = int(bn[ir]); ir += 1; rs.append(bv[iv:iv + c]); ee.append(be[iv:iv + c]); iv += c
        fl = int(bm[k][3]); p = Polygon(rs[0], [h for h in rs[1:]]); p = p if p.is_valid else p.buffer(0)
        out.append(dict(k=k, ring=rs[0], rings=rs, e=ee[0], g=p, h=float(bm[k][0]), f=int(bm[k][1]), st=m['styles'][int(bm[k][2])], fl=fl, play=fl & 1, shops=fl & 2, tiles=fl & 4, on=fl & 8, com=fl & 32, pil=fl & 64, site=fl & 256, id=int(b['bid'][k]), year=int(b['by'][k]), roof=b['br'][k]))
    lm = {v: k for k, v in m['landmarks'].items()}
    for b in out: b['lm'] = lm.get(b['k'])
    return m, out


def h01(*a):
    x = 2166136261
    for v in a:
        for c in str(v).encode(): x = ((x ^ c) * 16777619) & 0xffffffff
    x ^= x >> 13; x = (x * 0x5bd1e995) & 0xffffffff; x ^= x >> 15; return x / 4294967296.


def facts():
    import gis, shapely
    from shapely.geometry import Point, Polygon
    from shapely import STRtree
    m, B = city(); C = [b['g'].representative_point() for b in B]; T = STRtree([b['g'] for b in B]); raw = {a['id_binyan']: a for a in gis.layer(513) if a['id_binyan']}
    P = gis.layer(682); pt = STRtree([a['g'] for a in P]); Z = [a for a in gis.layer(514) if a['t_yeud_rashi'] not in ('תחבורה', 'שטחים פתוחים')]; zt = STRtree([a['g'] for a in Z]); mil = [Polygon(r) for r in m.get('mil', [])]
    yr = [(b['year'], c) for b, c in zip(B, C) if b['year'] and b['g'].area > 80]; yt = STRtree([c for _, c in yr])
    for b, c in zip(B, C):
        b['x'], b['y'] = c.x, c.y; q = zt.query(c, predicate='within'); b['zone'] = Z[int(q[0])]['t_yeud_rashi'] if len(q) else ''; b['zone2'] = Z[int(q[0])]['t_yeud_karka'] if len(q) else ''; b['raw'] = raw.get(b['id'], {}); q = pt.query(c, predicate='within'); b['pres'] = P[int(q[0])]['t_hatraa'] if len(q) else ''; b['army'] = any(g.contains(c) for g in mil)
        y = b['year']
        if not y: v = sorted((yr[int(j)][1].distance(c), yr[int(j)][0]) for j in yt.query(c.buffer(90)))[:7]; y = sorted(t for _, t in v)[len(v) // 2] if v else 1962
        b['y2'] = y; f = b['f']; home = 'מגורים' in b['zone'] and 'תעסוקה' not in b['zone']; area = b['g'].area; r = h01(b['id'], round(c.x), 'e')
        if b['st'] == 'stone': e = 'stone'
        elif b['army'] and not b['lm']: e = 'army'
        elif b['st'] == 'shed' or area < 45 and f < 2: e = 'shed'
        elif f >= 14 or b['h'] > 48: e = 'tower'
        elif b['raw'].get('t_sug_mivne') == 'מבנה ציבור' or b['st'] in ('public',) or b['zone'] == 'מבנים ומוסדות ציבור': e = 'public'
        elif 'אקלקטי' in b['pres'] or 1900 < y < 1929 and f <= 4 and not b['com']: e = 'eclectic'
        elif (b['com'] or b['zone'] in ('תעסוקה', 'מסחר')) and not b['pres'] and (y >= 1950 or area > 700) and (area > 260 or f > 4): e = 'office' if y < 1992 else 'office_new'
        elif y < 1950: e = 'international'
        elif y < 1970: e = 'b50'
        elif y < 1990: e = 'b70'
        elif y < 2010: e = 'b90'
        else: e = 'new'
        b['era'] = e
    # building permits: finished additions = renovated, works in progress on an existing house = scaffolding
    n = collections.Counter()
    for a in gis.layer(499):
        s, st, t = a['sug_bakasha'] or '', a['matzav_bniya'] or '', a['tochen_bakasha'] or ''; add = 'תוספ' in s or 'תוספת קומות' in t; new = 'בניה חדשה/' in s and not add
        q = re.search(r'כמות קומות לתוספת: ([\d.]+)', t); q = float(q.group(1)) if q else 0
        for j in T.query(a['g'], predicate='intersects'):
            b = B[int(j)]; k = a['g'].intersection(b['g']).area / max(b['g'].area, 1)
            if k < .45 or b['g'].area < 60: continue
            b.setdefault('permits', []).append((st, add, new, q, s[:60]))
            if add and st == 'גמר בניה': b['reno'] = 1; n['finished'] += 1
            if add and st in ('תחילת עבודות', 'גמר יסודות', 'גמר שלד') and ('תמ"א' in s or q >= 1 or 'שונות' in s) and b['f'] < 12: b['scaf'] = 1; n['scaffold'] += 1
    print('permits', n)
    for b in B:
        e, r = b['era'], h01(b['id'], round(b['x']), 'r'); old = b['y2'] < 1965 and e in ('international', 'b50', 'eclectic', 'none'); lim = 3 if e in ('international', 'eclectic') else 4
        if b['pil']: lim += 1
        b['add'] = 0
        if old and b['f'] > lim + (1 if b['y2'] >= 1950 else 0) and b['f'] < 9 and not b['on']: b['add'] = min(3, b['f'] - lim - (1 if b['y2'] >= 1950 else 0))
        p = .66 if b['pres'] else .20 if e in ('international', 'eclectic') else .10 if e == 'b50' else .12 if e == 'b70' else .06
        b['ren'] = int(bool(b.get('reno')) or b['add'] > 0 and r < .8 or r < p); w = h01(b['id'], round(b['y']), 'w')
        lo, hi = dict(eclectic=(.45, .9), international=(.45, .98), b50=(.45, .98), b70=(.35, .85), b90=(.2, .55), new=(0, .14), tower=(0, .12), stone=(.15, .5), public=(.2, .7), office=(.35, .9), office_new=(.05, .3), shed=(.5, 1), army=(.4, .9)).get(e, (.4, .9))
        if b['ren']: lo, hi = .03, .22
        b['wear'] = lo + (hi - lo) * w
    colours(B); address(B, C, T); survey(B, T); return m, B


def calm(c, k=.60):
    """wall colours in the sun look far stronger than on a chart: keep only a part of the chroma, warm it slightly"""
    c = np.array(c, float); g = c.mean(-1, keepdims=True); return np.clip(g + (c - g) * k + (g - 128) * .03, 0, 250)


def colours(B):
    """every building gets a colour of its era that differs from the neighbours it is seen with"""
    from shapely import STRtree
    ok = [b for b in B]; T = STRtree([b['g'] for b in ok])
    def pick(mix, r):
        s = sum(w for _, w in mix) * r
        for fam, w in mix:
            s -= w
            if s <= 0: return fam
        return mix[-1][0]
    for b in sorted(ok, key=lambda b: -b['g'].area):
        mix = MIX['clean' if b['ren'] and b['era'] in ('international', 'b50', 'none') else b['era']]; near = [ok[int(j)]['c1'] for j in T.query(b['g'].buffer(16), predicate='intersects') if 'c1' in ok[int(j)]]; best = None
        for t in range(7):
            fam = pick(mix, h01(b['id'], round(b['x']), 'c', t)); c = np.array(fam[int(h01(b['id'], round(b['y']), 'd', t) * len(fam))], float); L = 1 + (h01(b['id'], 'l', t, round(b['x'])) - .5) * .07; c = np.clip(c * L + (np.array([h01(b['id'], i, t, round(b['x'])) for i in 'rgb']) - .5) * 5, 0, 250)
            d = min([np.abs(c - np.array(n)).sum() for n in near] or [99]); s = min(d, 24) - t * 1.5
            if best is None or s > best[0]: best = (s, c, fam)
            if d > 24: break
        b['c1'] = [int(v) for v in calm(best[1])]; e = b['era']; r = h01(b['id'], round(b['x']), '2'); lum = np.array(b['c1'], float)
        # second colour: balcony fronts, stairwell, added floors
        if b['ren'] or e == 'new': c2 = np.array([(244, 242, 238), (238, 236, 230), (206, 203, 197), (120, 116, 112), (176, 138, 98)][min(4, int(r * r * 6))], float)
        elif e in ('b50', 'b70', 'office'): c2 = lum * .82 if r < .3 else np.array(OFF[int(r * 97) % 4], float) if r < .62 else lum * 1.0
        elif e == 'eclectic': c2 = np.array((243, 238, 226), float)
        else: c2 = lum * 1.0 if r < .72 else np.minimum(lum * 1.06, 246)
        b['c2'] = [int(v) for v in np.clip(c2, 0, 250)]
        r = h01(b['id'], round(b['y']), 'f'); b['fin'] = dict(b50='spritz' if r < .66 else 'plaster', b70='spritz' if r < .42 else 'tiles' if r < .60 else 'stone' if r < .80 else 'plaster', b90='stone' if r < .48 else 'plaster', international='plaster' if r < .84 else 'spritz', tower='plaster' if r < .5 else 'stone', office='stone' if r < .34 else 'concrete' if r < .58 else 'tiles' if r < .72 else 'plaster', office_new='stone' if r < .3 else 'metal' if r < .6 else 'plaster', public='concrete' if r < .5 else 'stone' if r < .72 else 'plaster', new='plaster' if r < .85 else 'stone', army='plaster' if r < .7 else 'concrete', shed='metal' if r < .5 else 'plaster').get(e, 'plaster')
        if b['ren'] and b['fin'] == 'spritz': b['fin'] = 'plaster'


def address(B, C, T):
    """house numbers of the municipal address layer (527) and the place on the wall where the entrance is"""
    import gis
    names = {}; n = collections.Counter()
    for b in B: b['adr'] = []
    for a in gis.layer(527):
        q = T.query(a['g'], predicate='within'); j = int(min(q, key=lambda i: B[int(i)]['g'].area)) if len(q) else None
        if j is None:
            i, d = T.query_nearest(a['g'], return_distance=True)
            if not len(i) or d[0] > 5: n['far'] += 1; continue
            j = int(i[0])
        b = B[j]; R = b['ring']; best = None; x, y = a['g'].x, a['g'].y
        for i in range(len(R)):
            p, q = R[i], R[(i + 1) % len(R)]; L = math.hypot(q[0] - p[0], q[1] - p[1])
            if L < 2 or b['e'][i] == 1: continue
            u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); t = min(max((x - p[0]) * u[0] + (y - p[1]) * u[1], min(1.4, L / 2)), max(L - 1.4, L / 2)); d = math.hypot(p[0] + u[0] * t - x, p[1] + u[1] * t - y) + {2: 0, 3: .8, 0: 7}.get(int(b['e'][i]), 7) + max(0, 4 - L)
            if best is None or d < best[0]: best = (d, i, t)
        if not best or not a['ms_bayit']: n['no edge'] += 1; continue
        s = (a['t_rechov'] or '').strip(); names.setdefault(s, (a['t_rechov_eng'] or '').strip().title()); b['adr'].append((s, int(a['ms_bayit']), best[1], round(best[2], 1))); n['ok'] += 1
    B[0]['names'] = names; print('addresses', n, 'streets', len(names))


def survey(B, T):
    """what street photos show wins over every guess"""
    from shapely.geometry import Point
    by = {b['id']: b for b in B if b['id'] not in (0, 4294967295)}; k = 0
    F = {'bauhaus': 'international', 'international': 'international', 'eclectic': 'eclectic', 'block': 'b50', 'brutalist': 'office', 'modern': 'b90', 'new': 'new', 'office': 'office', 'stone': 'stone', 'public': 'public'}
    for f in sorted(glob.glob(os.path.join(HERE, '../facades/survey/*.json'))):
        try: J = json.load(open(f))
        except Exception as e: print('survey', f, e); continue
        for r in (J if isinstance(J, list) else J.get('buildings', [J])):
            b = by.get(r.get('id'))
            if not b and r.get('at'): q = T.query(Point(r['at']), predicate='within'); q = q if len(q) else T.query_nearest(Point(r['at']), max_distance=9); b = B[int(q[0])] if len(q) else None
            if not b: continue
            k += 1; b['sv'] = r; ok3 = lambda v: isinstance(v, (list, tuple)) and len(v) == 3
            if ok3(r.get('wall')): b['c1'] = [int(v) for v in r['wall']]; b['c2'] = [int(v) for v in (r['wall2'] if ok3(r.get('wall2')) else r['wall'])]
            if isinstance(r.get('year'), int): b['y2'] = r['year']
            s = str(r.get('style') or '').lower(); e = r.get('era') if r.get('era') in EI else next((v for q, v in F.items() if q in s), None)
            if e and b['era'] != 'army': b['era'] = e
            w = b['c1']; tr = r.get('trim') if ok3(r.get('trim')) else None
            if tr and not ok3(r.get('wall2')): b['c2'] = [int(v) for v in tr]
            if r.get('finish') in FIN: b['fin'] = r['finish']
            if isinstance(r.get('added'), int): b['add'] = r['added']
            if r.get('renovated') is not None: b['ren'] = int(bool(r['renovated'])); b['wear'] = min(b['wear'], .2) if b['ren'] else max(b['wear'], .5)
    print('survey records used', k)


def pack():
    from pack import write_pack
    m, B = facts(); n = len(B); names = B[0]['names']; NL = sorted(names); NI = {s: i for i, s in enumerate(NL)}; roofs = pickle.load(open(WORK + 'roofs.pkl', 'rb')) if os.path.exists(WORK + 'roofs.pkl') else {}
    fl = np.zeros(n, np.uint16); ad = []; bl = np.zeros(n, np.uint8); ri = []; ro = np.zeros(n + 1, np.uint32)
    for k, b in enumerate(B):
        s = b.get('sv', {}); arc = str(s.get('ground') or '') == 'arcade'
        fl[k] = PRES * bool(b['pres']) | ECL * (b['era'] == 'eclectic') | RENO * b['ren'] | SCAF * bool(b.get('scaf')) | ARCADE * arc | ARMY * b['army'] | SURVEY * bool(s) | HOTEL * ('מלון' in (b['raw'].get('shem_mivne') or ''))
        gnd = str(s.get('ground') or ''); fl[k] |= (256 if gnd == 'pilotis' else 512 if gnd in ('garden', 'shops', 'lobby', 'blank', 'arcade') else 0)   # photo survey: open ground floor yes / no
        q = str(s.get('balcony') or ''); bl[k] = {'curved': 1, 'solid': 2, 'rail': 4, 'bars': 4, 'glass': 5, 'closed': 7, 'none': 8}.get(q, 0)
        for s, no, e, t in b['adr'][:4]: ad.append([k, NI[s], no, e, int(t * 10)])
        for it in roofs.get((b['id'], round(b['x']), round(b['y'])), {}).get('items', []): ri.append(it)
        ro[k + 1] = len(ri)
    u8 = lambda v: np.clip(np.round(np.array(v, float)), 0, 255).astype(np.uint8)
    bufs = dict(id=np.array([b['id'] for b in B], np.uint32), at=np.array([[round(b['x'] * 10), round(b['y'] * 10)] for b in B], np.int16), era=u8([EI[b['era']] for b in B]), fl=fl, add=u8([b['add'] for b in B]), wear=u8([b['wear'] * 255 for b in B]), fin=u8([FIN.index(b['fin']) for b in B]), yr=np.array([b['y2'] for b in B], np.uint16), c1=u8([b['c1'] for b in B]), c2=u8([b['c2'] for b in B]), bal=bl,
                ad=np.array(ad, np.uint16).reshape(-1, 5), ro=ro, ri=np.array(ri, np.int16).reshape(-1, 7))
    meta = dict(n=n, eras=ERA, finishes=FIN, balconies=BAL, flags=['preserved', 'eclectic', 'renovated', 'scaffold', 'arcade', 'army', 'survey', 'hotel', 'pilotis yes', 'pilotis no'], streets=[[s, names[s]] for s in NL], roof=['type', 'x cm', 'z cm', 'w cm', 'd cm', 'yaw 0.1 deg', 'h cm / count'], attribution='Tel Aviv-Yafo Municipality GIS')
    write_pack(GAME + 'city/dna.pack.json', meta, bufs); print('dna.pack.json', os.path.getsize(GAME + 'city/dna.pack.json') // 1024, 'kB', {k: v.shape for k, v in bufs.items()})
    print(collections.Counter(b['era'] for b in B if b['play']).most_common()); print('renovated', sum(b['ren'] for b in B if b['play']), 'added', collections.Counter(b['add'] for b in B if b['play']), 'scaffold', sum(bool(b.get('scaf')) for b in B if b['play']), 'preserved', sum(bool(b['pres']) for b in B if b['play']), 'with address', sum(bool(b['adr']) for b in B if b['play']))


if __name__ == '__main__':
    c = sys.argv[1] if len(sys.argv) > 1 else 'pack'
    globals()[c]()
