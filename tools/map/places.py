#!/usr/bin/env python3
"""Real street-level businesses for the game: Overture Maps places (CDLA-Permissive-2.0) put on the right house.
usage: places.py  ->  game/assets/city/places.json and places_list.tsv (the same as a table to read)      env: MAPDATA (folder with place.parquet)
places_fix.json holds what was checked by hand (closed, moved, rename, new, open, upper, unknown; each row with source and day) and is applied last.
Only the name and the type are used, as a map does; the game writes them in its own lettering. No logos, no phone numbers, no reviews.
Left out on purpose: lawyers, doctors, beauty and tattoo studios and other businesses that carry the name of a private person."""
import base64, collections, csv, difflib, json, math, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from shapely.geometry import box, Point, LineString
from geo import load, name
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/city/')
FOOD = {'restaurant':'rest','mediterranean_restaurant':'rest','middle_eastern_restaurant':'rest','israeli_restaurant':'rest','kosher_restaurant':'rest','french_restaurant':'rest','italian_restaurant':'italian','pizza_restaurant':'pizza','burger_restaurant':'burger','american_restaurant':'burger','steakhouse':'grill','bar_and_grill_restaurant':'grill','barbecue_restaurant':'grill','seafood_restaurant':'fish','fish_and_chips_restaurant':'fish','asian_restaurant':'asian','japanese_restaurant':'asian','sushi_restaurant':'asian','thai_restaurant':'asian','ramen_restaurant':'asian','chinese_restaurant':'asian','dim_sum_restaurant':'asian','korean_restaurant':'asian','vietnamese_restaurant':'asian','indian_restaurant':'asian','mexican_restaurant':'rest','vegetarian_restaurant':'rest','vegan_restaurant':'rest','breakfast_and_brunch_restaurant':'cafe','diner':'rest','theme_restaurant':'rest','buffet_restaurant':'rest','turkish_restaurant':'grill','fast_food_restaurant':'street','falafel_restaurant':'falafel','chicken_restaurant':'street','hot_dog_restaurant':'street','sandwich_shop':'street','salad_bar':'juice','coffee_shop':'cafe','cafe':'cafe','tea_room':'cafe','bakery':'bakery','bagel_shop':'bakery','pancake_house':'sweet','dessert_shop':'sweet','donut_shop':'sweet','ice_cream_shop':'gelato','frozen_yogurt_shop':'gelato','chocolatier':'sweet','candy_store':'sweet','smoothie_juice_bar':'juice','bubble_tea_shop':'juice','delicatessen':'deli','bar':'bar','pub':'bar','wine_bar':'wine','cocktail_bar':'bar','lounge':'bar','beer_bar':'bar','brewery':'bar','food_and_drink':'rest'}
SHOP = {'clothing_store':'clothes','womens_clothing_store':'clothes','mens_clothing_store':'clothes','childrens_clothing_store':'clothes','fashion_boutique':'clothes','bridal_shop':'clothes','lingerie_store':'clothes','sportswear_store':'sport','shoe_store':'shoes','jewelry_store':'jewels','pharmacy':'pharm','flowers_and_gifts_store':'flowers','florist':'flowers','grocery_store':'market','supermarket':'market','convenience_store':'market','produce_store':'greens','electronics_store':'electro','mobile_phone_store':'electro','computer_store':'electro','camera_and_photography_store':'electro','video_game_store':'electro','bike_store':'bikes','furniture_store':'home','home_goods_store':'home','hardware_store':'home','bookstore':'books','pet_store':'pets','eyewear_store':'optic','toy_store':'toys','liquor_store':'wineshop','sporting_goods_store':'sport','health_food_store':'health','vitamin_and_supplement_store':'health','luggage_store':'bags','fashion_accessories_store':'bags','butcher_shop':'butcher','tobacco_shop':'kiosk','music_and_dvd_store':'music','musical_instrument_store':'music','art_gallery':'gallery','bank':'bank','bank_or_credit_union':'bank','cosmetics_and_fragrance_store':'cosmetics','gym':'gym','printing_service':'print'}
WORDS = [(r'חומוס|hummus|humus', 'hummus'), (r'פלאפל|falafel', 'falafel'), (r'שווארמה|shawarma|שוורמה', 'shawarma'), (r'סושי|sushi|ramen|ראמן|noodle|נודלס|wok|ווק|poke|פוקה', 'asian'), (r'פיצ|pizz', 'pizza'), (r'בורגר|burger', 'burger'), (r'גלידה|גלידר|gelat|ice ?cream', 'gelato'), (r'בורקס|bourek', 'bakery'), (r'כנאפה|knaf', 'sweet'), (r'מאפי|bakery|לחם', 'bakery'), (r'קפה|cafe|caffe|coffee|espresso|אספרסו|ארומה|aroma', 'cafe'), (r'\bbar\b|(?<![א-ת])בר(?![א-ת])|pub|פאב', 'bar')]
SWORDS = [(r'ספרים|books|steimat|סטימצקי', 'books'), (r'פארם|pharm|מרקחת', 'pharm'), (r'שופרסל|מינימרקט|מרקט(?!ינג)|סופר(?!-| ?פארם)|ampm|am:pm|טיב טעם|מכולת', 'market'), (r'בנק|bank', 'bank'), (r'אופטיק|optic', 'optic'), (r'פרחים|flower', 'flowers'), (r'נעלי|shoes', 'shoes'), (r'אופניים|bike', 'bikes'), (r'צעצוע|toys', 'toys'), (r'קרביץ|kravitz', 'print')]
DROP = r"\b(tlv|t\.l\.v|tel[ -]?aviv(-| )?(yafo|jaffa)?|israel|official|ltd|kosher|sarona|dizengoff( center)?|ibn (gabirol|gvirol)|rothschild|branch)\b|תל[ -]אביב([ -]יפו)?|ת\"א|ת״א|בע\"מ|הרשמי|(?<![א-ת])(כשרה?|ישראל|סניף|שרונה|דיזנגוף סנטר|אבן גבירול|דיזנגוף|רוטשילד|כיכר רבין|כיכר הבימה|דרום|מרכז|קניון עזריאלי|עזריאלי|לונדון מיניסטור|מתחם)(?![א-ת])"
def tidy(s):
    s = unicodedata.normalize('NFKC', s or ''); s = ''.join(c for c in s if unicodedata.category(c)[0] not in 'SC' or c in '+&|$€'); s = s.replace('״', '"').replace('׳', "'").replace('’', "'").replace('`', "'"); return re.sub(r'\s+', ' ', s).strip()
def clean(s):
    s = re.sub(DROP, ' ', s, flags=re.I); s = re.sub(r'\s+', ' ', s).strip(" -–—,.|:/&'\"*"); return s
def cut(s, n=24):
    if len(s) <= n: return s
    w = s.split(' '); o = ''
    while w and len(o)+len(w[0])+1 <= n: o = (o+' '+w.pop(0)).strip()
    return o or s[:n]
def names(n):
    n = tidy(n); parts = [p for p in re.split(r'\s[-–—]\s|[|()•·:/]|\s[-–—]|[-–—]\s|,\s', n) if p.strip()]; he = en = None
    for p in parts:
        q = clean(p); q = re.sub(r'\s(של|by|של השף)\s\S+(\s\S+)?$', '', q)
        if len(q) < 2: continue
        H = len(re.findall('[א-ת]', q)); L = len(re.findall('[A-Za-z]', q))
        if H and L > 2 and H > 1:      # both scripts in one part: split it
            a = clean(' '.join(w for w in q.split() if re.search('[א-ת]', w))); b = clean(' '.join(w for w in q.split() if re.search('[A-Za-z]', w))); he = he or cut(a); en = en or cut(b)
        elif H: he = he or cut(q)
        elif L or re.search(r'\d', q): en = en or cut(q)
    return he, en
def key(s): return re.sub(r'[^a-z0-9א-ת]', '', (s or '').lower())
# --- houses and addresses of the game's own map
def pack(f):
    J = json.load(open(ROOT+f)); D = {'f32':'<f4','i16':'<i2','u16':'<u2','i8':'i1','u8':'u1','u32':'<u4','i32':'<i4'}; return J['meta'], {k:np.frombuffer(base64.b64decode(b['b64']), D[b['dtype']]) for k, b in J['buffers'].items()}
CM, C = pack('city.pack.json'); DM, D = pack('dna.pack.json'); B = []; ir = iv = ie = 0
for k in range(len(C['bm'])//6):
    nr = int(C['bn'][ir]); ir += 1; ring = None
    for r in range(nr):
        c = int(C['bn'][ir]); ir += 1; P = [(C['bv'][(iv+i)*2]/20, C['bv'][(iv+i)*2+1]/20) for i in range(c)]; E = [int(e) for e in C['be'][ie:ie+c]]; iv += c; ie += c
        if r == 0: ring = (P, E)
    fl = int(C['bm'][k*6+3]); B.append(dict(k=k, p=ring[0], e=ring[1], h=float(C['bm'][k*6]), f=int(C['bm'][k*6+1]), play=fl & 1, mid=int(C['bid'][k]) if 'bid' in C else 0))
AD = collections.defaultdict(list); ST = DM['streets']
for i in range(0, len(D['ad']), 5):
    k, s, no, e, t = (int(v) for v in D['ad'][i:i+5]); b = B[k]; a, c = b['p'][e], b['p'][(e+1) % len(b['p'])]; L = math.dist(a, c) or 1; q = t/10/L; AD[(s, no)].append((k, a[0]+(c[0]-a[0])*q, a[1]+(c[1]-a[1])*q))
EN = lambda s: re.sub(r"[^a-z ]", '', re.sub(r"\b(st|street|str|blvd|boulevard|ave|avenue|rd|road|sderot|sderoth|derech|derekh|rehov|rechov|shlomo|king|the)\b\.?", ' ', s.lower().replace("'", ''))).split()
SHE = [(i, [w for w in re.sub(r"[\"'׳״]", '', a).split()]) for i, (a, b) in enumerate(ST)]; SEN = [(i, ''.join(EN(b))) for i, (a, b) in enumerate(ST) if b]
def street(s):
    h = [w for w in re.sub(r"[\"'׳״.]", '', re.sub(r"\b(רחוב|רח|שדרות|שד|דרך|סמטת)\b", ' ', s)).split() if re.search('[א-ת]', w)]
    if h:
        best = [(len(set(h) & set(w)), -abs(len(w)-len(h)), i) for i, w in SHE if set(h) <= set(w) or set(w) <= set(h) and len(w) > 0]
        if best: return [i for n, _, i in sorted(best, reverse=True)[:4]]
    e = ''.join(EN(s))
    if len(e) > 3: r = sorted(((difflib.SequenceMatcher(None, e, v).ratio(), i) for i, v in SEN), reverse=True)[:3]; return [i for q, i in r if q > .78]
    return []
def address(a):
    for m in re.finditer(r"([א-תA-Za-z'\"׳״ .]+?)\s*(\d{1,3})(?![\d])", a): 
        s = street(m[1]); n = int(m[2])
        if s: return s, n
    m = re.match(r"\s*(\d{1,3})\s+([A-Za-z' .]+)", a)
    if m: return street(m[2]), int(m[1])
    return [], 0
from shapely import STRtree
EDG = []; EK = []
for m, x, y, why in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places_fix.json'))).get('front', []):      # a wall that carries shops although it stands back from the street line (tools/rooms/houses.mjs does the same)
    b, i = min(((b, i) for b in B if b['mid'] == m and b['play'] for i in range(len(b['p']))), key=lambda q: LineString([q[0]['p'][q[1]], q[0]['p'][(q[1]+1) % len(q[0]['p'])]]).distance(Point(x, y))); b['e'][i] = 2
for b in B:
    if not b['play']: continue
    n = len(b['p'])
    for i in range(n):
        if b['e'][i] == 2 and math.dist(b['p'][i], b['p'][(i+1) % n]) > 1.5: EDG.append(LineString([b['p'][i], b['p'][(i+1) % n]])); EK.append((b['k'], i))
TR = STRtree(EDG); BYK = collections.defaultdict(list)
for j, (k, i) in enumerate(EK): BYK[k].append(j)
def snap(k, x, y):
    p = Point(x, y); j = min(BYK[k], key=lambda j: EDG[j].distance(p)); q = EDG[j].interpolate(EDG[j].project(p)); return q.x, q.y, EDG[j].distance(p)
# --- the list
fix = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places_fix.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places_fix.json')) else {'drop':[], 'name':{}}
LOST = []; play = CM['play']; A = box(play[0], play[1], play[2], play[3]); out = []; stat = collections.Counter()
for r in load('place'):
    if not A.contains(r['g']): continue
    H = (r.get('taxonomy') or {}).get('hierarchy') or []; c = H[-1] if H else ''; n = name(r) or ''; food = c in FOOD; kind = FOOD.get(c) or SHOP.get(c); T = next((t for t in fix.get('take', []) if n.startswith(t[0])), None) if not kind else None
    if T: kind = T[1]
    if not kind: continue
    a = (r.get('addresses') or [{}])[0].get('freeform') or ''; x, y = r['g'].x, r['g'].y; ss, no = address(a); at = None; ig = any('אבן גבירול' in ST[s][0] for s in ss)
    if r['confidence'] < (.25 if ig and food else .42 if food else .5): stat['low'] += 1; continue
    for s in ss:
        L = [q for q in AD.get((s, no), []) if math.dist(q[1:], (x, y)) < 260 and BYK[q[0]]]
        if L: at = min(L, key=lambda q: math.dist(q[1:], (x, y))); break
    if food and kind in ('rest', 'street', 'grill', 'cafe', 'deli'):
        for w, k in WORDS:
            if re.search(w, n, re.I) and not (kind == 'cafe' and k == 'bar'): kind = k; break
    if n in fix.get('at', {}) and ig: at = AD[(next(i for i, (a_, b_) in enumerate(ST) if a_ == 'אבן גבירול'), fix['at'][n])][0]; x, y = at[1:]
    if at: k = at[0]; px, py = (x, y) if snap(k, x, y)[2] < 28 else at[1:]; X, Y, d = snap(k, px, py); src = 'addr'
    else:
        j, d = TR.query_nearest(Point(x, y), return_distance=True, all_matches=False)
        if not len(j) or d[0] > 24:
            stat['no house'] += 1; LOST.append((round(r['confidence'], 2), kind, n[:40], a[:36], round(x), round(y))); continue
        k = EK[int(j[0])][0]; X, Y, d = snap(k, x, y); src = 'near'
    he, en = names(n); o = fix['name'].get(n) or T and [T[2] or None, T[3] or None, T[1]]
    if n in fix['drop'] or any(w in n for w in fix.get('dropWords', [])) or not (he or en): stat['dropped'] += 1; continue
    if not food:      # shops are often filed under the wrong type: the words of the name decide
        w = next((k for r_, k in SWORDS if re.search(r_, n, re.I)), None)
        if kind == 'pharm' and w != 'pharm' and not w: stat['no pharmacy'] += 1; continue
        kind = kind if T else w or kind
    en = en if en and len(re.findall('[A-Za-z]', en)) > 1 else (en if he is None and en and len(en) < 6 else None)
    if o: he, en, kind = o[0], o[1], o[2] or kind
    ph = set(r.get('phones') or []); web = {re.sub(r'^https?://(www\.)?|/.*$', '', w) for w in (r.get('websites') or [])} - {'facebook.com', 'instagram.com', 'wolt.com', 'linktr.ee', ''}
    out.append(dict(url=(r.get('websites') or [])[:2], k=k, mid=B[k]['mid'], x=X, y=Y, kind=kind, food=food, he=he, en=en, c=r['confidence'], src=src, ph=ph, web=web, raw=n, ig=ig, no=no, adr=a, chain=max([(q.get('update_time') or '')[:10] for q in r['sources'] or [] if q['dataset'] in ('AllThePlaces', 'PinMeTo', 'Uberall')] or ['']), soc=r.get('socials') or [], upd=max([(q.get('update_time') or '')[:10] for q in r['sources'] or [] if q['dataset'] != 'Overture'] or ['']), st=r.get('operating_status'))); stat[src] += 1
# the same business listed twice: same name, phone or site close by
out.sort(key=lambda p: -p['c']-(.3 if p['src'] == 'addr' else 0)); keep = []
for p in out:
    dup = None
    for q in keep:
        d = math.dist((p['x'], p['y']), (q['x'], q['y']))
        if d > 90: continue
        same = {key(p['he']), key(p['en'])} & {key(q['he']), key(q['en'])} - {''}; a, b = key(p['en'] or p['he']), key(q['en'] or q['he'])
        if same or p['ph'] & q['ph'] or (p['web'] & q['web'] and p['food'] == q['food']) or d < 60 and len(a) > 3 and len(b) > 3 and (a in b or b in a or difflib.SequenceMatcher(None, a, b).ratio() > .78): dup = q; break
    if dup: dup['he'] = dup['he'] or p['he']; dup['en'] = dup['en'] or p['en']; dup['chain'] = max(dup['chain'], p['chain']); stat['double'] += 1; continue
    keep.append(p)
# --- checked by hand: closed, moved, rename, new, open, upper, unknown of places_fix.json, one row per line (columns: "tables" in that file)
WEAK = {k for k, v in fix.get('sources', {}).items() if 'no date' in v[2]}; how = lambda src: dict(c=.95, state='listed') if set(src.split('+')) <= WEAK else dict(c=1, state='open')      # only pages without a date: listed, not surely open
SN = {a: i for i, (a, _) in enumerate(ST)}; bare = lambda s: re.sub(r'\s*[-,|]?\s*\+?\d[\d\- ]{6,}\d', '', s).strip()      # no phone numbers in the table
same = lambda p, n: n in (p['raw'].strip(), bare(p['raw']), p['he'], p['en'])
def spot(s, no, front=False): L = [q for q in AD.get((SN.get(s, -1), no), []) if BYK[q[0]] or not front]; return L[0] if L else None
def near(s, no): return next((n for d in (0, 2, -2, 4, -4) for n in [no+d] if n > 0 and spot(s, n)), None)      # a number that the municipality does not have: the next one on the same side
def who(t, s, no, n, far=130):
    q = spot(s, no); c = [p for p in keep if same(p, n) and (not q or math.dist((p['x'], p['y']), q[1:]) < far)]; c.sort(key=lambda p: math.dist((p['x'], p['y']), q[1:]) if q else 0)
    if not c: print('  ! %s: nothing called %r at %s %d any more' % (t, n, s, no))
    return c[0] if c else None
def put(p, s, no, i=0):      # on the front of an address, the i-th newcomer some steps beside the first
    q = spot(s, no, True) or spot(s, no)
    if not q: print('  ! no such address: %s %d' % (s, no)); return False
    k = q[0] if BYK[q[0]] else EK[int(TR.query_nearest(Point(q[1:]), all_matches=False)[0])][0]; X, Y, d = snap(k, *q[1:])
    if i: e = min(BYK[k], key=lambda j: EDG[j].distance(Point(X, Y))); a, b = EDG[e].coords; L = EDG[e].length; t = ((i+1)//2)*(4.5 if i%2 else -4.5)/L; X, Y, d = snap(k, X+(b[0]-a[0])*t, Y+(b[1]-a[1])*t)
    p.update(k=k, mid=B[k]['mid'], x=X, y=Y, src='hand'); return True
for s, no, n, why, src, day in fix.get('closed', []):
    p = who('closed', s, no, n)
    if p: keep.remove(p); stat['closed'] += 1
for s, no, n, s2, no2, src, day in fix.get('moved', []):
    p = who('moved', s, no, n)
    if not p: continue
    stat['moved'] += 1; no2 = int(no2 or 0); want = no2; no2 = near(s2, no2) if no2 else 0
    if want and no2 != want: print('  ! moved: no such address: %s %d, %r %s' % (s2, want, n, 'stands at %d' % no2 if no2 else 'is left out'))
    if no2 and spot(s2, no2): put(p, s2, no2); p.update(**how(src), chk=day, by=src)
    else: keep.remove(p)
for s, no, n, he, en, kind, src, day in fix.get('rename', []):
    p = who('rename', s, no, n)
    if p: p.update(he=he or None, en=en or None, kind=kind or p['kind'], food=(kind or p['kind']) in set(FOOD.values()), c=max(p['c'], .9), state='listed', chk=day, by=src); stat['renamed'] += 1
at_ = collections.Counter()
for s, no, he, en, kind, since, src, day in fix.get('new', []):
    if not spot(s, no) and near(s, no): print('  ! new: no such address: %s %d, %r stands at %d' % (s, no, he or en, near(s, no))); no = near(s, no)
    q = spot(s, no); p = next((p for p in keep if q and math.dist((p['x'], p['y']), q[1:]) < 90 and {key(p['he']), key(p['en'])} & {key(he), key(en)} - {''}), None)
    if not p:
        p = dict(raw=he or en, ph=set(), web=set(), ig=False, no=no, food=kind in set(FOOD.values()))
        if not put(p, s, no, at_[s, no]): continue
        at_[s, no] += 1; keep.append(p); stat['new'] += 1
    p.update(he=he or p.get('he'), en=en or p.get('en'), kind=kind or p['kind'], **how(src), chk=day, by=src)
for s, no, n, sure, src, day in fix.get('open', []):
    p = who('open', s, no, n)
    if p: p.update(c=1 if sure == 'a' else max(p['c'], .9), state='open' if sure == 'a' else 'listed', chk=day, by=src); stat['open '+sure] += 1
for s, no, n, floor, src, day in fix.get('upper', []):      # upstairs in a tower: no sign at street level, stays in places_list.tsv for the rooms
    p = who('upper', s, no, n)
    if p: p.update(floor=floor, state='upper', chk=day, by=src); stat['upper'] += 1
for s, no, n, why, day in fix.get('unknown', []):
    p = who('unknown', s, no, n)
    if p: p.update(state='unknown', chk=day, by=why); stat['unknown'] += 1
# --- the public list of a delivery service, read on 31 Dec 2026 (inputs/wolt.tsv, made by wolt.py): who is there today, with address and metres; it moves what we have and adds what we lack
wf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs/wolt.tsv'); WD = '2026-12-31'
def lay(p, s, no, x, y):      # on the house of the address, as near to the metres as its fronts allow; without an address on the nearest front
    L = [q for q in AD.get((SN.get(s, -1), no), []) if BYK[q[0]]] if s else []; q = min(L, key=lambda q: math.dist(q[1:], (x, y))) if L else None
    j, d0 = TR.query_nearest(Point(x, y), return_distance=True, all_matches=False); j, d0 = int(j[0]), float(d0[0])
    if q and snap(q[0], x, y)[2] < 45: k = q[0]; X, Y, d = snap(k, x, y)
    elif d0 < 32: k = EK[j][0]; X, Y, d = snap(k, x, y)
    elif q: k = q[0]; X, Y, d = snap(k, *q[1:])
    else: return False
    p.update(k=k, mid=B[k]['mid'], x=X, y=Y, src='hand'); return True
for r in csv.DictReader(open(wf, encoding='utf8'), delimiter='\t') if os.path.exists(wf) else []:
    if r['use'] != 'street': continue
    x, y, no = float(r['x']), float(r['y']), int(r['no']); c = sorted([p for p in keep if r['same'] and (same(p, r['same']) or re.sub(r'\s+', ' ', bare(p['raw'])) == r['same']) and not p.get('wolt') and math.dist((p['x'], p['y']), (x, y)) < 180], key=lambda p: math.dist((p['x'], p['y']), (x, y))); p = c[0] if c else None
    if not p: p = next((q for q in keep if not q.get('wolt') and any(z and same(q, z) for z in (r['he'], r['en'])) and math.dist((q['x'], q['y']), (x, y)) < 60), None)
    if r['same'] and not p: print('  ! list of the delivery service: nothing called %r near %s %d any more, %r is new' % (r['same'], r['street'], no, r['he'] or r['en']))
    food = r['kind'] in set(FOOD.values()) | {'gelato', 'juice', 'sweet', 'bakery', 'cafe'}
    if not p:
        p = dict(raw=r['he'] or r['en'], ph=set(), web=set(), ig=False, no=no, food=food, adr='')
        if not lay(p, r['street'], no, x, y): stat['listed, no front'] += 1; print('  ! list of the delivery service: no front for %r, %s %d (%d, %d)' % (r['he'] or r['en'], r['street'], no, x, y)); LOST.append((1, r['kind'], r['he'] or r['en'], '%s %d' % (r['street'], no), round(x), round(y))); continue
        keep.append(p); stat['listed, new'] += 1; p.update(plus='+', he=r['he'] or None, en=r['en'] or None, kind=r['kind'])
    else: lay(p, r['street'], no, x, y); stat['listed, known'] += 1; p.update(he=r['he'] or p.get('he') or None, en=r['en'] if not p.get('en') or 'en=' in r['note'] else p['en'])
    p.update(c=1, state='open', chk=WD, by='wolt31', wolt=r['slug'], adr='%s %d' % (r['street'], no) if r['street'] else p.get('adr', ''))
# what the rest shows of itself (inputs/seen.tsv: own site or a public directory, looked up on the day given); whoever is found nowhere is 'unseen': its name comes from the map data alone, so it gets plain letters and no look of its own
sf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'inputs/seen.tsv'); SEEN = {}
for r in csv.DictReader(open(sf, encoding='utf8'), delimiter='\t') if os.path.exists(sf) else []: SEEN[(r['street'], r['no'], r['name'])] = r
for s, no, n, x, y, src, day in fix.get('pos', []):      # the exact place of a front: a long house has one number for everybody in it
    p = who('pos', s, no, n, 300)
    if p: j = int(TR.query_nearest(Point(x, y), all_matches=False)[0]); q = EDG[j].interpolate(EDG[j].project(Point(x, y))); p.update(k=EK[j][0], mid=B[EK[j][0]]['mid'], x=q.x, y=q.y, pos=1); stat['exact place'] += 1
for p in keep:      # the branch list of the chain itself inside the map data: as good as a check by hand, on the day of that list
    if p.get('chain') and not p.get('state'): p.update(state='open', chk=p['chain'], by='chain'); stat['open by list of the chain'] += 1
print(dict(stat), 'kept', len(keep), 'food', sum(p['food'] for p in keep)); print(collections.Counter(p['kind'] for p in keep).most_common())
KINDS = sorted({p['kind'] for p in keep}); json.dump(dict(source='Overture Maps places 2026-12-16 (CDLA-Permissive-2.0): Meta, Microsoft, Foursquare; house numbers: Tel Aviv-Yafo Municipality', kinds=KINDS, list=[[p['mid'], round(p['x'], 1), round(p['y'], 1), KINDS.index(p['kind']), p['he'] or '', p['en'] or '', round(p['c']*100)] for p in sorted(keep, key=lambda p: (p['y'], p['x'])) if not p.get('floor')]), open(ROOT+'places.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(ROOT+'places.json'), 'bytes')
# --- the same as a table to read: street, number, state (open, listed, upper = on a higher floor and without a sign, unseen = looked for in vain, empty = never checked), day of the check; fresh.py and the next audit work from it
PT = [(s, no, q) for (s, no), L in AD.items() for q in L]; TA = STRtree([Point(q[1:]) for _, _, q in PT]); L = []
for p in keep:
    c = [PT[int(i)] for i in TA.query(Point(p['x'], p['y']).buffer(45))]; c.sort(key=lambda t: math.dist(t[2][1:], (p['x'], p['y']))+(0 if t[2][0] == p['k'] else 14)); s, no = (c[0][0], c[0][1]) if c else (None, 0)
    r = SEEN.get((ST[s][0] if s is not None else '', str(no or ''), re.sub(r'\s+', ' ', bare(p['raw']))))
    if r and p.get('state') not in ('open', 'upper'): p.update(state=r['state'], chk=r['day'], by=r['source']); stat['seen'] += 1
    elif not r and p.get('state') in (None, '', 'unknown') and SEEN: p.update(state='unseen', chk=WD, by='nothing found'); stat['unseen'] += 1
    L.append(dict(street=ST[s][0] if s is not None else '', no=no, kind=p['kind'], he=p['he'] or '', en=p['en'] or '', name=bare(p['raw']), trust=round(p['c'], 2), state=p.get('state', ''), floor=p.get('floor', ''), checked=p.get('chk', ''), by=p.get('by', ''), x=round(p['x']), y=round(p['y']), slug=p.get('plus', '')+p.get('wolt', ''), address=bare(re.sub(r'[\s\u200e\u200f\u202a-\u202e]+', ' ', (p.get('adr') or '').replace('\\n', ' ')))[:44]))
L.sort(key=lambda q: (q['street'], q['no'], q['name'])); open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places_list.tsv'), 'w').write('\n'.join(['\t'.join(L[0])]+['\t'.join(re.sub(r'\s+', ' ', str(v)) for v in q.values()) for q in L])+'\n')
if '--list' in sys.argv: json.dump([dict(q, raw=p['raw'], c=round(p['c'], 2), adr=p.get('adr', ''), web=sorted(p['web']), url=p.get('url', []), soc=p.get('soc', []), upd=p.get('upd', ''), st=p.get('st')) for q, p in ((q, next(p for p in keep if bare(p['raw']) == q['name'] and round(p['x']) == q['x'] and round(p['y']) == q['y'])) for q in L)], open(sys.argv[sys.argv.index('--list')+1], 'w'), ensure_ascii=False, indent=0)
if '-v' in sys.argv:
    for p in sorted([p for p in keep if p['ig']], key=lambda p: p['y']): print('%5d %6.0f %6.0f %-8s %.2f no %-3d %-26s| %-26s <- %s' % (p['mid'], p['x'], p['y'], p['kind'], p['c'], p['no'], p['he'], p['en'], p['raw']))
if '--lost' in __import__('sys').argv: print(*sorted(LOST, reverse=True), sep='\n')      # businesses without a front within 24 m
