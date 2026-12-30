"""inputs/institutions.json.xz (the city's public lists) + inputs/institutions_fix.txt (by hand) -> institutions.tsv and ../../game/data/institutions.js
One record per site: kind, sign text, address, building numbers of the city's map (as `bid` in city.pack), lot outline, gate, usual hours, who is there, and how our map shows it now.
Run through institutions.py build. STRIP = folder with the raw city files of the sea strip (513, 527, 837 ...), FRONTS = shop fronts per house (from tools/rooms/houses.mjs), both optional."""
import collections, json, lzma, math, os, re, sys
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dna, gis
S = '/tmp/claude-0/s/565722510795/scratchpad/agents/'; STRIP = os.environ.get('STRIP', S+'city/r1/gis/'); FRONTS = os.environ.get('FRONTS', S+'today/inst/fronts.json')
KX, KY = math.cos(math.radians(32.0728))*111319.49, 110902.; PLAY = box(-1190, -610, 1040, 1070); SEA = box(-2736, -1747, -1190, 2096); DATE = '2026-12-30'
NAME = {461:'shem_mosad', 460:'shem_mosad', 596:'shem', 576:'type', 568:'name_bet_cneset', 545:'shem_mikve', 634:'shem_mosad', 404:'NAME', 745:'NAME', 695:'shem', 553:'shem', 436:'Name', 936:'facility_name', 938:'facility_name', 939:'facility_name',
        943:'facility_name', 565:'shem_mosad', 563:'shem', 564:'shem', 561:'shem_thana', 560:'shem_tahana', 583:'NAME', 582:'shem', 600:'NAME', 595:'shem_mitkan', 593:'shem_tahana', 482:'NAME', 558:'medina', 592:'shem'}
KIND = {461:'school', 460:'kindergarten', 596:'youth', 576:'youth', 568:'synagogue', 545:'mikveh', 634:'religious', 404:'museum', 695:'tourist', 558:'embassy', 553:'community', 436:'memorial', 936:'sport', 938:'sport', 939:'pool', 943:'playcourt',
        565:'clinic', 563:'healthfund', 564:'pharmacy', 561:'babyclinic', 560:'ambulance', 583:'welfare', 482:'welfare', 582:'seniorshome', 600:'seniorsclub', 592:'shelter', 595:'police', 593:'fire'}
SUG = [('מוזיאון','museum'), ('תיאטרון','theatre'), ('אולם מופעים','theatre'), ('ספרייה','library'), ('גלריה','gallery'), ('סינמטק','cinema'), ('פארק','')]
LOTK = ('school','kindergarten','youth','synagogue','community','culture','religious','mikveh','mosque','hospital','clinic','seniorshome','seniorsclub','fire','police','museum','theatre','library','court','gov','cityhall','babyclinic','healthfund','college','sport')
YARD = ('school','kindergarten','youth','community','seniorshome','fire','hospital')
txt = lambda v: re.sub(r'\s+', ' ', str(v if v is not None else '')).strip(' ,.')
NOISE = {'רחוב','רח','שדרות','שד','דרך','אלוף','ד"ר','הרב','סמטת','רב'}
words = lambda s: {w for w in re.sub(r"[^\w ]", '', txt(s).replace('-', ' ')).split() if w not in NOISE and len(w) > 1}
def raw(i):                                                                                # play area and, when the files are there, the sea strip
    L = list(gis.layer(i)); p = f'{STRIP}l{i}.json'
    if os.path.exists(p):
        G = json.load(open(p)); G = G.get('features', []) if isinstance(G, dict) else G; seen = {(round(a['g'].centroid.x), round(a['g'].centroid.y)) for a in L}
        for f in G:
            q = gis.geom(f['geometry']) or []
            for g in q if isinstance(q, list) else [q]:
                k = (round(g.centroid.x), round(g.centroid.y))
                if k not in seen: seen.add(k); L.append({**f['attributes'], 'g':g})
    return L
def table():
    en, drop, add, fix = {}, {}, [], {}
    for l in open(os.path.join(HERE, 'inputs/institutions_fix.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        c = [x.strip() for x in l.lstrip('+-= ').split('|')]
        if l.startswith('+'): c += ['']*(9-len(c)); add.append(dict(k=c[0], he=c[1], en=c[2], st=c[3], no=c[4], src=c[5], state=c[6] or 'ok', note=c[7], ids=[int(x) for x in c[8].split()]))
        elif l.startswith('-'): drop[c[0]] = c[1]
        elif l.startswith('='): c += ['']*(5-len(c)); fix[c[0]] = dict(ids=[int(x) for x in c[1].split()], xy=[float(x) for x in c[2].split()], state=c[3], note=c[4])
        else: en[c[0]] = (c[1], c[2] if len(c) > 2 else '')
    return en, drop, add, fix
def rows(en, drop):
    D = json.load(lzma.open(os.path.join(HERE, 'inputs/institutions.json.xz'))); out = []; cut = collections.Counter()
    for i, L in D.items():
        i = int(i)
        for r in L:
            oid = next((r[k] for k in r if k.startswith('oid') or k == 'OBJECTID'), ''); key = f'{i}:{oid}'
            if 'x' not in r: continue
            x, y = (r['x']-34.7862)*KX, (r['y']-32.0728)*KY; z = 'play' if PLAY.contains(Point(x, y)) else 'sea' if SEA.contains(Point(x, y)) else ''
            if not z: continue
            if key in drop: cut[drop[key]] += 1; continue
            he = txt(r.get(NAME[i])); k = KIND.get(i, ''); st = txt(r.get('shem_rechov') or r.get('shem_recho') or r.get('name_str') or r.get('Street') or r.get('street_name')); no = txt(r.get('ms_bait') or r.get('bait') or r.get('house_number') or r.get('house_num')); full = txt(r.get('KTOVET') or r.get('address') or r.get('Full_Address') or r.get('Address'))
            if not st and full and i != 558: m = re.match(r'(.+?)\s*(\d+)?$', full); st, no = m.group(1), m.group(2) or ''
            st = re.sub(r'\s+\d+$', '', st); no = '' if no in ('-1', '0') else re.sub(r'\D.*', '', no); o = dict(key=key, src=f'city list {i}', k=k, he=he, en=txt(r.get('NAME_ENG') or r.get('medina_anglit') or (r.get('name') if i == 695 else '')), st=st, no=no, x=x, y=y, z=z, state='ok', note='', ids=[], h='')
            if i == 745:
                o['k'] = next((v for w, v in SUG if w in txt(r.get('SUG'))+' '+he), 'culture'); o['sat'] = txt(r.get('SAT_OP'))
                if not o['k']: cut['park, no institution'] += 1; continue
            if i == 461: o['lvl'] = txt(r.get('t_shlav_chinuch')); o['zerem'] = txt(r.get('t_zerem'))
            if i == 568: o['h'] = '; '.join(b+': '+txt(r[a]) for a, b in (('daily_shaharit','weekday'), ('sat_shaharit','Shabbat')) if txt(r.get(a))); o['note'] = txt(r.get('nosah'))
            if i == 695: o['h'] = txt(r.get('opening_hours') or r.get('opening_hour'))
            if i == 634 and ('מסגד' in he or 'איסל' in txt(r.get('t_dat'))): o['k'] = 'mosque'
            if i == 565: t = txt(r.get('t_sug_mosad')); o['note'] = t; o['k'] = 'seniorshome' if 'סיעוד' in t or 'גריאטר' in t else 'hospital' if 'חולים' in t or oid in (1, 2, 3) else 'clinic'
            if i in (596, 576): o['note'] = txt(r.get('sug'))
            if i == 553 and txt(r.get('t_sug_rashi')) == 'מרכז תרבות': o['k'] = 'culture'
            if i == 592: o['note'] = txt(r.get('t_sug')); o['h'] = txt(r.get('opening_times')); o['num'] = r.get('ms_miklat')
            if i in (938, 939, 943): o['note'] = txt(r.get('facility_sport'))
            if i == 558: o['he'] = 'שגרירות '+he if 'שגרירות' in txt(r.get('t_sug')) else txt(r.get('t_sug'))+' '+he; o['en'] = 'Embassy of '+re.sub(r'^(Republic|Federal|Kingdom|Democratic|Socialist)', r'the \1', o['en'])
            if key in en: o['en'] = en[key][0]; o['he'] = en[key][1] or o['he']
            out.append(o)
    return out, cut
KINDS = {  # Hebrew, English, usual hours (weekday, Friday, Shabbat; [from, to] in hours, 0 = shut), who is there: weekday, evening, Shabbat (grown-ups only, pupils are never shown)
 'school': ('בית ספר', 'School', [7.5, 16], [7.5, 12.5], 0, 'guard teacher caretaker', 'guard eveningclass ballplayer', 'ballplayer'),
 'kindergarten': ('גן ילדים', 'Kindergarten', [7.25, 16.5], [7.25, 12.5], 0, 'caretaker', '', ''),
 'youth': ('תנועת נוער', 'Youth movement', [16, 20], 0, [10, 18], 'leader caretaker', 'leader alumni', 'leader alumni'),
 'synagogue': ('בית כנסת', 'Synagogue', [6, 9], [6, 9], [8, 12], 'gabbai worshipper', 'worshipper', 'rabbi gabbai worshipper greeter'),
 'mosque': ('מסגד', 'Mosque', [4.5, 21], [11, 14], [4.5, 21], 'worshipper', 'worshipper', 'worshipper'),
 'mikveh': ('מקווה', 'Mikveh', [17, 22], 0, [19, 22], 'attendant', 'attendant', ''),
 'religious': ('מוסד דת', 'Religious institution', [8, 15.5], 0, 0, 'guard clerk rabbi visitor', '', ''),
 'community': ('מרכז קהילתי', 'Community centre', [8, 22], [8, 13], 0, 'clerk member instructor', 'instructor member', ''),
 'culture': ('בית תרבות', 'Culture house', [10, 22], [10, 14], [10, 14], 'clerk visitor', 'audience usher', 'visitor'),
 'library': ('ספרייה', 'Library', [10, 19], [9, 13], 0, 'librarian reader guard', 'reader', ''),
 'museum': ('מוזיאון', 'Museum', [10, 18], [10, 14], [10, 18], 'guard cashier tourist visitor', '', 'guard cashier tourist visitor'),
 'gallery': ('גלריה', 'Gallery', [11, 18], [10, 14], [11, 14], 'curator visitor', 'visitor', 'curator visitor'),
 'theatre': ('תיאטרון', 'Theatre', [10, 23], [10, 14], [19, 23], 'cashier caretaker', 'usher audience actor', 'usher audience actor'),
 'cinema': ('קולנוע', 'Cinema', [11, 24], [10, 24], [11, 24], 'cashier audience', 'usher cashier audience', 'usher cashier audience'),
 'college': ('מכללה', 'College', [8, 21], [8, 13], 0, 'guard lecturer student', 'student lecturer', ''),
 'music': ('בית ספר למוזיקה', 'Music school', [12, 21], [9, 13], 0, 'musician clerk', 'musician', ''),
 'embassy': ('שגרירות', 'Embassy', [9, 15], [9, 12], 0, 'guard clerk visitor', 'guard', 'guard'),
 'healthfund': ('קופת חולים', 'Health fund clinic', [7.5, 19], [7.5, 12], 0, 'clerk nurse doctor patient', 'patient', ''),
 'clinic': ('מרפאה', 'Clinic', [8, 19], [8, 12], 0, 'clerk doctor patient', 'patient', ''),
 'babyclinic': ('טיפת חלב', 'Mother and child clinic', [8, 15], 0, 0, 'nurse parent', '', ''),
 'hospital': ('בית חולים', 'Hospital', [0, 24], [0, 24], [0, 24], 'guard doctor nurse patient visitor', 'guard doctor nurse visitor', 'guard doctor nurse visitor'),
 'pharmacy': ('בית מרקחת', 'Pharmacy', [8.5, 21], [8.5, 15], [18, 22], 'pharmacist customer', 'pharmacist customer', 'pharmacist customer'),
 'ambulance': ('מגן דוד אדום', 'Magen David Adom', [0, 24], [0, 24], [0, 24], 'medic', 'medic', 'medic'),
 'seniorshome': ('בית הורים', 'Home for the elderly', [0, 24], [0, 24], [0, 24], 'guard nurse senior visitor', 'nurse senior', 'nurse senior visitor'),
 'seniorsclub': ('מועדון ותיקים', 'Seniors club', [8, 13], 0, 0, 'senior instructor', '', ''),
 'welfare': ('שירותים חברתיים', 'Social services', [8, 15], 0, 0, 'guard clerk visitor', '', ''),
 'court': ('בית משפט', 'Court', [8, 16], 0, 0, 'guard lawyer judge visitor journalist', 'guard', 'guard'),
 'gov': ('משרד ממשלתי', 'Government office', [8, 16], 0, 0, 'guard clerk visitor queue', 'guard', 'guard'),
 'cityhall': ('עירייה', 'City hall', [8, 18], 0, 0, 'guard clerk visitor protester', 'guard protester', 'guard protester'),
 'police': ('משטרה', 'Police', [0, 24], [0, 24], [0, 24], 'police visitor', 'police visitor', 'police'),
 'fire': ('כבאות והצלה', 'Fire station', [0, 24], [0, 24], [0, 24], 'firefighter', 'firefighter', 'firefighter'),
 'post': ('דואר', 'Post office', [8, 18], [8, 12], 0, 'clerk queue', '', ''),
 'party': ('מפלגה', 'Party house', [9, 18], 0, 0, 'guard clerk activist', 'activist journalist', ''),
 'org': ('ארגון', 'Organisation', [8.5, 16.5], 0, 0, 'guard clerk member', 'member', ''),
 'sport': ('אולם ספורט', 'Sports hall', [8, 22], [8, 15], [9, 15], 'attendant player', 'player', 'player'),
 'pool': ('בריכת שחיה', 'Swimming pool', [6, 21], [6, 17], [7, 17], 'lifeguard swimmer', 'swimmer', 'lifeguard swimmer'),
 'playcourt': ('מגרש ספורט', 'Sports court', [6, 23], [6, 23], [6, 23], 'ballplayer', 'ballplayer', 'ballplayer'),
 'tourist': ('מידע לתיירים', 'Tourist information', [9, 18], [9, 14], [9, 17], 'clerk tourist', '', 'clerk tourist'),
 'memorial': ('אנדרטה', 'Memorial', [0, 24], [0, 24], [0, 24], 'passerby', 'passerby', 'passerby'),
 'shelter': ('מקלט ציבורי', 'Public shelter', 0, 0, 0, '', '', '')}
WHOLE = ('school', 'kindergarten', 'youth', 'synagogue', 'mosque', 'religious', 'community', 'library', 'museum', 'theatre', 'hospital', 'seniorshome', 'court', 'gov', 'cityhall', 'fire', 'police')   # kinds that fill a house of their own
SIDES = ['east', 'north-east', 'north', 'north-west', 'west', 'south-west', 'south', 'south-east']
def slug(t): return re.sub(r'[^a-z0-9]+', '-', t.lower().replace("'", '')).strip('-')
def title(t): return re.sub(r"(^|[\s\-(])([a-z])", lambda m: m.group(1)+m.group(2).upper(), txt(t).lower())
def main():
    en, drop, add, fix = table(); R, cut = rows(en, drop); A = raw(527); AT = STRtree([a['g'] for a in A]); ST = raw(507); SW = [words(a.get('t_rechov')) for a in ST]; log = collections.Counter()
    def fit(W, w): return len(W & w)/max(1, min(len(W), len(w)))
    def addr(st, no, p=None, far=160):
        W = words(st); best = None
        for a in (A if p is None else [A[int(i)] for i in AT.query(p.buffer(far))]):
            if txt(a.get('ms_bayit')) != txt(no) or (p is None and not PLAY.contains(a['g'])): continue
            k = fit(W, words(a.get('t_rechov')))
            if k >= .5 and (best is None or (-k, a['g'].distance(p) if p else 0) < best[0]): best = ((-k, a['g'].distance(p) if p else 0), a)
        return best and best[1]
    LOT = [a for a in raw(837) if 'מוסד' in txt(a.get('t_yeud_rashi')) or re.search('בנייני? ציבור|מבני ציבור|מוסד', txt(a.get('t_yeud_karka')))]; LT = STRtree([a['g'] for a in LOT])
    H = [a for a in raw(513) if a['g'].area > 12]; HT = STRtree([a['g'] for a in H]); hid = collections.defaultdict(list)
    for a in H: hid[a['id_binyan']].append(a)
    m, G = dna.city(); gid = collections.defaultdict(list)
    for b in G: gid[b['id']].append(b)
    fr = json.load(open(FRONTS)) if os.path.exists(FRONTS) else {}
    import numpy as np
    from pack import read_pack
    fn = np.array(read_pack(dna.GAME+'city/city.pack.json')[1]['fn']).reshape(-1, 6); FT = STRtree([Point(p) for p in (fn[:, :2]+fn[:, 2:4])/2]); REG = box(-1440, -960, 1260, 1310)
    for a in add:
        q = addr(a['st'], a['no']); g = [h['g'] for i in a['ids'] for h in hid.get(i, [])]
        if not q and not g: print('! no such address', a['he'], a['st'], a['no']); continue
        p = q['g'] if q else unary_union(g).representative_point(); R.append({**a, 'key':'hand:'+slug(a['en']), 'x':p.x, 'y':p.y, 'z':'play' if PLAY.contains(p) else 'sea', 'h':''})
    for r in R:
        f = fix.get(r['key'])
        if f: r['ids'] = f['ids'] or r['ids']; r['state'] = f['state'] or r['state']; r['note'] = f['note'] or r['note']; r['x'], r['y'] = f['xy'] or (r['x'], r['y'])
    site = {}; out = []                                                                    # schools and kindergartens at one address are one place
    for r in R:
        k = (r['k'], frozenset(words(r['st'])), r['no']) if r['k'] in ('school', 'kindergarten') and r['no'] else None
        if k and k in site: site[k]['more'].append(r); continue
        r['more'] = []; out.append(r)
        if k: site[k] = r
    names = collections.Counter(); res = []; share = collections.defaultdict(list)
    for r in out:                                                                          # address, lot
        P = Point(r['x'], r['y']); q = addr(r['st'], r['no'], P) if r['no'] and r['st'] else None; p = r['p'] = q['g'] if q and q['g'].distance(P) < 60 else P; k = r['k']; r['ae'] = ''; r['gate'] = r['yard'] = None; r['in'] = ''
        if q: r['ae'] = title(q.get('t_rechov_eng'))+' '+r['no']; r['a'] = txt(q.get('t_rechov'))+' '+r['no']
        else: r['a'] = (r['st']+' '+r['no']).strip()
        L = sorted(((LOT[int(i)]['g'].distance(p), LOT[int(i)]['g'].area, int(i)) for i in LT.query(p.buffer(14))), key=lambda t: (t[0] > 6, t[1] if t[0] <= 6 else t[0])); L = [t for t in L if t[0] <= 14 and t[1] > 60]
        r['lot'] = L[0][2] if L and k in LOTK else None
        if r['lot'] is not None: share[r['lot']].append(r)
    named = {i for r in out for i in r['ids']}; rank = {k: n for n, k in enumerate(('school', 'hospital', 'court', 'fire', 'museum', 'theatre', 'library', 'community', 'seniorshome', 'youth', 'culture', 'synagogue', 'kindergarten'))}
    for i, rs in share.items():                                                            # several institutions on one public lot: every house to the nearest one
        g = LOT[i]['g']; hs = [H[int(j)] for j in HT.query(g) if H[int(j)]['g'].area > 30 and H[int(j)]['g'].representative_point().within(g) and H[int(j)]['id_binyan'] not in named]
        free = [r for r in rs if not r['ids']]
        for h in hs:
            if free: min(free, key=lambda r: (round(max(0, h['g'].distance(r['p'])-3)/6), rank.get(r['k'], 20)))['ids'].append(h['id_binyan'])
        own = [r for r in rs if r['ids'] and r['k'] in YARD+('synagogue', 'culture', 'court', 'library')]; own.sort(key=lambda r: rank.get(r['k'], 20))
        for r in rs:
            if not r['ids'] and own: r['in'] = min(own, key=lambda o: o['p'].distance(r['p']))['key']
        if not own: continue
        cells = {}
        if len(own) > 1:                                                                   # and the ground between them by the nearest house
            from shapely.ops import voronoi_diagram
            from shapely.geometry import MultiPoint
            pts = []; who = []
            for n, r in enumerate(own):
                for h in (h for j in r['ids'] for h in hid.get(j, [])):
                    e = h['g'].exterior
                    for t in np.arange(0, e.length, 3.): q = e.interpolate(t); pts.append((round(q.x, 2), round(q.y, 2))); who.append(n)
            V = STRtree([Point(t) for t in pts]); part = collections.defaultdict(list)
            for c in voronoi_diagram(MultiPoint(pts), envelope=g.buffer(20)).geoms:
                j = [int(t) for t in V.query(c, predicate='contains')]
                if j: part[who[j[0]]].append(c)
            cells = {n: unary_union(c).intersection(g).buffer(-.2).buffer(.2) for n, c in part.items()}
        for n, r in enumerate(own):
            y = cells.get(n, g) if len(own) > 1 else g; y = max(getattr(y, 'geoms', [y]), key=lambda t: t.area) if not y.is_empty else None
            hu = unary_union([h['g'] for j in r['ids'] for h in hid.get(j, [])]); r['free'] = y.area-y.intersection(hu).area if y is not None else 0
            if r['k'] in YARD and y is not None and r['free'] > 70: r['yard'] = y.simplify(.5)
    for r in out:
        k = r['k']; p = r['p']; hs = [h for i in r['ids'] for h in hid.get(i, [])]
        if not hs and not r['in'] and k not in ('memorial', 'playcourt', 'shelter'):
            c = sorted((H[int(i)]['g'].distance(p), -H[int(i)]['g'].area, int(i)) for i in HT.query(p.buffer(26)))
            if c and c[0][0] <= 26: hs = [H[c[0][2]]]
        ids = list(dict.fromkeys(h['id_binyan'] for h in hs)); U = unary_union([h['g'] for h in hs]) if hs else None; yard = r['yard']; base = yard if yard is not None else U; gate = None
        if base is not None and not base.is_empty:
            ln = [ST[i]['g'] for i in range(len(ST)) if fit(words(r['a']), SW[i]) >= .5 and ST[i]['g'].distance(base) < 45]; tgt = unary_union(ln) if ln else p
            a, b = nearest_points(base.boundary, tgt); d = a.distance(b)
            if d > .3: gate = [a.x, a.y, (b.x-a.x)/d, (b.y-a.y)/d]
        r.update(ids=ids, gate=gate, U=U)
        if r['z'] == 'play':                                                               # how our map shows it now
            gs = [b for i in ids for b in gid.get(i, [])]; big = [h for h in hs if h['g'].area > 60 and h['id_binyan'] not in gid]; f = []; lm = sorted({b['lm'] for b in gs if b['lm']}); r['lm'] = lm
            if hs and not gs: f.append('house missing')
            elif big and k in WHOLE: f.append(f'{len(big)} of {len(ids)} houses missing')
            un = [u for i in ids for e in fr.get(str(i), []) for u in e['u']]; r['fronts'] = un
            if k in WHOLE and un and not lm: f.append('shop fronts on it: '+', '.join(dict.fromkeys((u[2] or u[1] or u[0])+('' if u[3] else ' (invented)') for u in un)))
            st = collections.Counter(b['st'] for b in gs); r['style'] = dict(st)
            if k in WHOLE and gs and not lm and 'public' not in st: f.append('looks like a '+st.most_common(1)[0][0]+' house')
            if yard is not None and REG.contains(yard):
                e = yard.exterior; n = 0
                for i in FT.query(e.buffer(2.5), predicate='intersects'): n += math.hypot(*(fn[int(i)][2:4]-fn[int(i)][:2]))
                r['fence'] = min(1, n/e.length); f += ['yard without fence'] if r['fence'] < .5 else []
            if not lm: f.append('no sign')
            r['map'] = f; log.update(x.split(':')[0] if ':' in x else re.sub(r'\d+ of \d+', 'some', x) for x in f)
        kn = KINDS[k]; base_en = r['en'] or f"{kn[1]}, {r['ae'] or 'Tel Aviv'}"; r['en'] = base_en; i = slug(base_en) or slug(k); names[i] += 1; r['id'] = i if names[i] == 1 else f'{i}-{names[i]}'; res.append(r)
    byk = {r['key']: r['id'] for r in res}
    for r in res: r['in'] = byk.get(r['in'], ''); r.pop('p')
    pickle_ = [{**{k: v for k, v in r.items() if k not in ('yard', 'U')}, 'yard':[list(map(lambda v: round(v, 1), c)) for c in r['yard'].exterior.coords[:-1]] if r['yard'] is not None else None} for r in res]
    json.dump(pickle_, open(S+'today/inst/built.json', 'w'), ensure_ascii=False, default=str); print('sites', len(res), dict(collections.Counter(r['z'] for r in res)), 'on our map:', dict(log)); print('fence sample', fn[0].tolist())
    return res
if __name__ == '__main__': main()
