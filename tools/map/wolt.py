#!/usr/bin/env python3
"""The public list of a delivery service (shops, bars, restaurants with name, address, metres, logo address; read on 31 Dec 2026) -> inputs/wolt.tsv, one row per place, for places.py.
usage: MAPDATA=<folder>/ python wolt.py <area_all.json>      with REGION=1 the strip along the sea -> inputs/wolt_strip.tsv      what the rules get wrong is corrected by hand in inputs/wolt_fix.txt (slug | column=value ...)"""
import csv, json, math, os, re, sys, unicodedata
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); sys.path.insert(0, H); SRC = sys.argv[1]; sys.argv = sys.argv[:1]
exec(open('places.py', encoding='utf8').read().split('# --- the list')[0].replace('__file__', repr(os.path.join(H, 'places.py'))))
DAY = '2026-12-31'; COLS = 'slug use he en kind street no x y off same logo note'.split()
nfc = lambda s: re.sub(r'\s+', ' ', ''.join(c for c in unicodedata.normalize('NFKC', s or '') if unicodedata.category(c) not in ('Cf', 'So', 'Sk', 'Mn'))).replace('׳', "'").replace('״', '"').replace('’', "'").strip()
FIX = {}
for l in open('inputs/wolt_fix.txt', encoding='utf8'):
    if l.strip() and l[0] != '#': s, *r = [t.strip() for t in l.rstrip('\n').split('|')]; FIX.setdefault(s, {}).update(dict(t.split('=', 1) for t in r if '=' in t))
PLACE = r"\b(tel|aviv|tlv|ibn|gabirol|gvirol|gavirol|gabriol|dizengoff|dizingof|king|george|sarona|azrieli|midtown|carlebach|karlibach|rothschild|hahashmonaim|hashmonaim|weizman|weizmann|ichilov|yigal|alon|sheinkin|shenkin|shinkin|bograshov|bugrashov|frishman|haarbaa|haarbaah|arbaa|menachem|begin|kosher|center|merkaz|street|branch|fashion|mall|gan|hair|israel|ta|toa|new|il|rabin|square|gordon|marmorek|lincoln|[0-9a-f]{4,6}|\d+)\b"
def english(slug, he): t = re.sub(r'\s+', ' ', re.sub(PLACE, ' ', slug.replace('-', ' '))).strip(); return t.title() if len(t) > 2 else slug.replace('-', ' ').title()
NAME = [(r'שווארמ', 'shawarma'), (r'פלאפל', 'falafel'), (r'חומוס|מסבח', 'hummus'), (r'פיצ', 'pizza'), (r'גלידה|גלידר|ג\'לאט|ג\'לט', 'gelato'), (r'בורגר|מקדונלד', 'burger'), (r'סושי|ראמן|ווק|אסיאת|נודל', 'asian'), (r'מאפי|בייקרי|בולנז|בייגל|לחמים|bakery', 'bakery'), (r'am:pm|מרקט|שופרסל|רמי לוי|ויקטורי|סופר יודה|טיב טעם|קרפור|אקספרס|מינימרקט|market', 'market'), (r'פארם|pharm', 'pharm'), (r'פרחים|פרחי|זר ', 'flowers'), (r'ספרים|סטימצקי', 'books'), (r'קצב', 'butcher'), (r'דגים|דייג', 'fish'), (r'מעדני', 'deli'), (r'אופטיק', 'optic'), (r'יין|wine', 'wineshop'), (r'קפה|קפ', 'cafe'), (r'בר$|קוקטיי', 'bar')]
TAG = [('פיצה', 'pizza'), ('סושי', 'asian'), ('אסיאתי', 'asian'), ('ויאטנמי', 'asian'), ('תאילנדי', 'asian'), ('אטריות', 'asian'), ('falafel', 'falafel'), ('שווארמה', 'shawarma'), ('המבורגר', 'burger'), ('בורגר', 'burger'), ('חומוס', 'hummus'), ('איטלקי', 'italian'), ('פסטה', 'italian'), ('גלידה', 'gelato'), ('מיץ', 'juice'), ('פירות', 'juice'), ('מאפיה', 'bakery'), ('מתוקים', 'sweet'), ('ממתק', 'sweet'), ('קינוח', 'sweet'), ('גריל', 'grill'), ('קפה', 'cafe'), ('ארוחות בוקר', 'cafe'), ("סנדוויץ'", 'street'), ('פיתה', 'street'), ('אוכל רחוב', 'street')]
GOODS = [('תכשיטים', 'jewels'), ('צמיד', 'jewels'), ('נעליים', 'shoes'), ('הלבשה תחתונה', 'clothes'), ('ביגוד', 'clothes'), ('בגדים', 'clothes'), ('ספרים', 'books'), ('ציוד ספורט', 'sport'), ('אביזרים', 'bags'), ('office supplies', 'print')]
LINE = dict(alcohol='wineshop', home_and_diy='home', health_and_beauty='cosmetics', electronics='electro', toys_games_and_kids='toys', pet_supply='pets', pharmacy='pharm', florist='flowers')
def kind(w, he):
    t = [nfc(q) for q in w['tags'] or []]; line = w['line']
    if line in LINE and line != 'alcohol': return LINE[line]
    k = next((k for r, k in NAME if re.search(r, nfc(w['name']), re.I)), None)
    if line == 'alcohol': return 'wineshop'
    if line == 'general_merchandise': return next((k for g, k in GOODS if g in t), None) or k or 'home'
    if line == 'grocery': return k or next((k for g, k in (('מעדניה', 'deli'), ('דגים', 'fish'), ('מתוקים', 'sweet'), ('ממתק', 'sweet'), ('מאפיה', 'bakery'), ('קפה', 'cafe'), ('פירות', 'greens'), ('מצרכים', 'market'), ('יין', 'wineshop')) if g in t), 'market')
    return k or next((k for g, k in TAG if g in t), 'rest')
def site(w, a):
    x, y, n = w['x'], w['y'], nfc(w['name'])
    if abs(x+1062) < 150 and abs(y-256) < 130 and (re.search(r'סנטר', a+n) or re.search(r'(דיזי?נגוף|Dizengoff)( Street| St)? 50\b|50 Dizengoff', a, re.I)): return 'center'
    if re.search(r'עזריאלי|בגין מנחם,? 132', a+n) and 420 < x < 620 and 60 < y < 300: return 'azrieli'
    if 'בגין מנחם 121' in a: return 'azrieli_sarona'
    if -30 < x < 210 and -260 < y < -90 and re.search(r'מגן קלמן אלוף,? 3|שרונה מרקט|Sarona Market', a+n): return 'sarona_market'
    return 'street'
def fixaddr(a):
    a = nfc(a); a = re.sub(r'דיזינגוף|דינזגוף', 'דיזנגוף', a); a = re.sub(r"קינג ג'?ורג'?|המלך ג'?ורג'?(?!')|המלך גורג|King George( Street| St)?|king george|המלך קינג ג'ורג'", "המלך ג'ורג'", a, flags=re.I); a = re.sub(r"המלך המלך", "המלך", a); a = re.sub(r"ג'ורג'+", "ג'ורג'", a)
    for p, q in ((r'שיינקין|שנקין', 'שינקין'), (r'שלמה אבן גבירול', 'אבן גבירול'), (r'(דרך )?מנחם בגין|דרך בגין|(Derech )?Mena[ck]hem Begin( Rd| Road)?', 'בגין מנחם'), (r'(נחום |האלוף |אלוף |Aluf )?(קלמן מגן|מגן קלמן|Kalman Magen)( St)?', 'מגן קלמן אלוף'), (r'כיכר צינה דיזנגוף|Dizengoff Square|(\d) כיכר צינה', 'צינה דיזנגוף'), (r'^(\d+),? (Bugrashov street|אבן גבירול|Dizengoff)', r'\2 \1'), (r'Bugrashov street', 'בוגרשוב'), (r'Dizengoff( Street| St)?', 'דיזנגוף'), (r'Carlebach( St)?', 'קרליבך'), (r"Shlomo Ibn Gabirol( St)?", 'אבן גבירול'), (r'HaHashmonaim( St)?', 'החשמונאים'), (r'Yigal Alon( St)?|יגאל אלון|אלון יגאל', 'אלון יגאל'), (r'Weizmann( St)?|וויצמן|וייצמן', 'ויצמן'), (r"Sderot Sha'ul HaMelech|שדרות שאול המלך|שד' שאול המלך", 'שאול המלך'), (r"Malkh?e?i Yi?sra'?e?l( St)?", 'מלכי ישראל'), (r'Frishman( St)?', 'פרישמן'), (r'Lincoln( St)?', 'לינקולן'), (r'Rothschild( Blvd)?', 'רוטשילד'), (r'Henrietta Szold( St)?|סולד הנרייטה', 'סולד הנרייטה'), (r'Eliezer Kaplan', 'קפלן אליעזר'), (r'Ester ha-Malka', 'אסתר המלכה'), (r'Kikar HaBima', 'הבימה'), (r"שד'|שדרות", ''), (r'ליאונרדו|לאונרדו', 'לאונרדו'), (r'רב אלוף דוד אלעזר|Rav Aluf David Elazar( St)?', 'אלעזר דוד'), (r'\s+', ' ')): a = re.sub(p, q, a, flags=re.I).strip()
    return a
STOP = r"\b(tel ?aviv|tlv|israel|restaurant|cafe|bar|the|wine|pizza|burger|sushi|shop|store|market|bakery|kosher)\b|תל[ -]?אביב|ת\"א|מסעדת|מסעדה|קפה|בר(?=\s|$)|פיצה|פיצריה|בורגר|סושי|מאפיית|מאפיה|חומוס|פלאפל|כשר|בע\"מ|סניף|גלידה|גלידריה|פרחים|פרחי"
plain = lambda s: re.sub(r'[^a-z0-9א-ת]', '', nfc(s).lower()); soft = lambda s: plain(re.sub(STOP, ' ', nfc(s).lower())) or plain(s); LAT = dict(zip('אבגדהוזחטיכךלמםנןסעפףצץקרשת', 'abgdhvzhtikklmmnnsappcckrst'))
def bones(s):      # rough skeleton of consonants, the same for Hebrew and Latin letters
    s = ''.join(LAT.get(c, c) for c in soft(s))
    for p, q in (('sh', 's'), ('ch', 'h'), ('ck', 'k'), ('th', 't'), ('ph', 'p'), ('tz', 'c'), ('f', 'p'), ('w', 'v'), ('q', 'k'), ('x', 'ks'), ('c', 'k'), ('j', 'g')): s = s.replace(p, q)
    return re.sub(r'[aeiouyhv]', '', s)
def alike(a, b):
    r = 0; R_ = lambda x, y: difflib.SequenceMatcher(None, x, y).ratio()
    for f in (plain, soft):
        x, y = f(a), f(b)
        if len(x) > 1 and len(y) > 1: r = max(r, 1 if x == y else .92 if min(len(x), len(y)) > 3 and (x in y or y in x) else R_(x, y)*.98)
    x, y = bones(a), bones(b); return max(r, .86 if x == y else R_(x, y)*.8 if min(len(x), len(y)) > 3 else 0) if len(x) > 2 and len(y) > 2 else r
def partner(w, he):      # rows that came from this very list (slug with a +) do not count
    L = [(max(alike(he, q) for q in (p['he'], p['en'], p['name']) if q)-d/1500, p['name']) for p in REG if not (p.get('slug') or '').startswith('+') for d in [math.dist((w['x'], w['y']), (float(p['x'] or 0), float(p['y'] or 0)))] if d < 150 and (p['he'] or p['en'] or p['name'])]; b = max(L, default=(0, '')); return b[1] if b[0] >= .75 else ''
REG = [r for f in ('places_list.tsv', 'regions/beach/places_list.tsv') for r in csv.DictReader(open(f, encoding='utf8'), delimiter='\t')]; W = json.load(open(SRC, encoding='utf8')); out = []; bad = []
for w in W:
    f = FIX.get(w['slug'], {}); a = fixaddr(f.get('addr') or w['addr']); n = nfc(w['name']); he = re.split(r'\s*\|\s*|\s+[-–]\s+', n)[0].strip(' !'); L = len(re.findall('[A-Za-z]', he)) > len(re.findall('[א-ת]', he)); u = f.get('use') or site(w, a)
    ss, no = address(a); at = None
    for s in ss:
        C = [q for q in AD.get((s, no), []) if BYK[q[0]]] or AD.get((s, no), [])
        if C: at = min(C, key=lambda q: math.dist(q[1:], (w['x'], w['y']))); st = s; break
    off = round(math.dist(at[1:], (w['x'], w['y']))) if at else -1
    sm = f.get('same') or (partner(w, he) if u == 'street' else ''); r = dict(slug=w['slug'], use=u, he='' if L else he, en=he if L else english(w['slug'], he), kind=kind(w, he), street=ST[st][0] if at else '', no=no if at else 0, x=w['x'], y=w['y'], off=off, same='' if sm == '-' else sm, logo=(w['logo'] or '').replace('https://imageproxy.wolt.com/', ''), note='' if at else a); r.update({k:v for k, v in f.items() if k in COLS and k != 'same'}); out.append(r)
out.sort(key=lambda r: (r['use'], r['street'], int(r['no']), r['slug'])); open('inputs/wolt_strip.tsv' if region.ID else 'inputs/wolt.tsv', 'w', encoding='utf8').write('\t'.join(COLS)+'\n'+'\n'.join('\t'.join(str(r[c]) for c in COLS) for r in out)+'\n')
import collections; print(collections.Counter(r['use'] for r in out)); print('no address of the city:', [(r['he'] or r['en'], r['note']) for r in out if r['use'] == 'street' and not r['street']]); print('far from its address:', [(r['he'] or r['en'], r['street'], r['no'], r['off']) for r in out if r['use'] == 'street' and int(r['off']) > 60])
