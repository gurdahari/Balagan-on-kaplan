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
            for g in gis.geom(f['geometry']) or []:
                k = (round(g.centroid.x), round(g.centroid.y))
                if k not in seen: seen.add(k); L.append({**f['attributes'], 'g':g})
    return L
def table():
    en, drop, add = {}, {}, []
    for l in open(os.path.join(HERE, 'inputs/institutions_fix.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        c = [x.strip() for x in l.lstrip('+- ').split('|')]
        if l.startswith('+'): c += ['']*(9-len(c)); add.append(dict(k=c[0], he=c[1], en=c[2], st=c[3], no=c[4], src=c[5], state=c[6] or 'ok', note=c[7], ids=[int(x) for x in c[8].split()]))
        elif l.startswith('-'): drop[c[0]] = c[1]
        else: en[c[0]] = (c[1], c[2] if len(c) > 2 else '')
    return en, drop, add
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
def main():
    en, drop, add = table(); R, cut = rows(en, drop); print('rows', len(R), 'left out', dict(cut)); json.dump(R, open(S+'today/inst/rows.json', 'w'), ensure_ascii=False, default=str)
    print(collections.Counter((r['z'], r['k']) for r in R).most_common(70))
if __name__ == '__main__': main()
