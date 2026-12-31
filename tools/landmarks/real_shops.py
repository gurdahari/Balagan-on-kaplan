"""Which real business stands behind which front of the Azrieli mall and of Sarona Market: lists of the centres of 30 Dec 2026 (tools/map/malls.tsv), floors as there as far as the model has them.
Where a shop lies within its floor or its hall is not known, so the kind of the room decides. b(id) = a row of tools/map/brands.tsv (mark, colours, floor and walls come from there), n(...) = a name in letters.
The second argument changes the kind of the unit (shops.py); shutters and hoardings became windows and food counters, for the real mall is let."""
import csv, json, os
_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map'); _T = os.path.join(_D, '..', '..', 'game', 'assets', 'tex')
ROW = {r['id']: r for r in csv.DictReader(open(os.path.join(_D, 'brands.tsv'), encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)}; CELL = json.load(open(os.path.join(_T, 'brands.json')))['cells']
def b(id, kind=None, he=None, en=None, **o): return dict(id=id, kind=kind, o=o, he=he or ROW[id]['he'], en=en or ROW[id]['en'])
def n(he, en, board, ink, kind=None, accent=None, **o): return dict(id=None, kind=kind, o=o, he=he, en=en, board=board, ink=ink, accent=accent)
W, K = '#ffffff', '#141416'; win = lambda what: dict(kind='display', what=what); eat = lambda what: dict(kind='stall', what=what)
AZRIELI = dict(
    # entrance floor
    lumari=b('mango'), pairs=b('aldo'), vered=b('mac'), cellulariko=b('samsung'), haglima=b('renuar'), tiktuk=b('ilmakiage'), zgugit=b('erroca'), netif=b('pandora'), perach=n('פרח נוחות', 'Perach Nohut', '#2f5a3f', W),
    tavlin=n('T LAB', 'T LAB', W, K), penguin=b('vaniglia'), marathon=b('megasport'), nichoach=b('yvesrocher'), kisui=b('topten'), bokeror=b('roladin'), lahmania=b('lehamim'), lollipop=n('עולם הממתקים', 'World of Sweets', '#d9147c', W),
    neyar=b('kravitz'), hadaf=b('steimatzky'), kokoriko=n('הפנינג', 'Happening', W, '#e4002b'), pitzpon=n('Shugis', 'Shugis', '#eaf6fb', '#ef5fa0'), tchelet=b('americaneagle'), soon1=b('delta', **win('fashion')), sir=b('foxhome'), volt=b('bug'), pixel=b('machsanei'),
    ketze=n('yullia', 'yullia', '#f7dfe4', '#8a2f4c'), win1=b('aerie'), win2=n('PARFOIS', 'PARFOIS', W, K), migdalbank=b('mercantile'), soon2=b('laline', **win('bottles')), tiyul=b('partner', 'tech'), win3=b('minimax'), hatul=b('lego'),
    closed1=b('sacara', he='SACARA · סגור לשיפוץ'), win4=b('adidas'), agala=n('Sogood', 'Sogood', '#1f8a4c', W), briuta=b('superpharm'), soon3=b('pelephone', **win('screens')), case2=b('dynamica'), mazal=b('pais'), agalat=b('aroma'),
    # second floor
    mizvada=b('samsonite'), kfitza=b('footlocker'), dune=b('northface'), soon4=b('twentyfourseven', **win('fashion')), win6=n('בובי בראון', 'Bobbi Brown', K, W), win7=b('kiko'), perah2=n('H&M HOME', 'H&M HOME', W, '#cc071e'), win8=b('weshoes'),
    closed2=b('femina', **win('fashion')), meshi=b('change'), win11=b('fox'), win12=b('carolinalemke'), closed3=b('bershka', **win('fashion')), tzlil=b('idigital'), win13=b('shilav', **win('kids')), closed4=b('pullbear', **win('fashion')), win14=b('levis'),
    savta=b('flyingtiger'), win15=n('held', 'held', W, K), zohar=b('zara', **win('fashion')), soon5=b('stradivarius', **win('fashion')), win16=b('nike'), closed5=b('oysho', **win('fashion')), yareach=n('KIWI', 'KIWI', W, '#e8743b'), win17=b('tzomet'),
    win18=b('mobicell'), soon6=b('fix', **win('fashion')), closed6=b('hm', **win('fashion')), win20=n('IMPRESS', 'IMPRESS', K, '#e8c874', what='bottles'), soon7=n('& other stories', '& other stories', W, K, **win('fashion')), oto=n('POP STATION', 'POP STATION', '#e4002b', W),
    win21=n("ג'נטלמן", 'Gentleman', '#1c1f26', '#e8d8b8', what='bottles'), closed7=b('bathbodyworks', **win('bottles')), closed22=b('naot', **win('bags')), soon8=b('decathlon', **win('sport')), win23=b('timberland'), win24=n('RED', 'RED', '#d8121c', W),
    closed8=b('ricochet', **win('sport')), soon9=b('urbanica', **win('fashion')), soon25=b('hoodies', **win('fashion')), win26=n('NAUTICA', 'NAUTICA', '#12284f', W, what='fashion'), yogurt=n('minimelts', 'minimelts', W, '#d9147c'),
    # third floor: food, sport club
    falafel=n('פלאפל בריבוע', 'Falafel BaRibua', '#c65a28', W), burger=b('mcdonalds'), sushi=b('oshioshi'), mitz=b('rebar'), pizza=b('pastabasta', what='wok'), shawarma=n('פיתה בשר', 'Pita Basar', '#8a2f1c', '#ffd98a'), wok=n('GO', 'GO', '#efe9d6', '#3a7d4a'),
    salad=n('MR GREEN', 'MR GREEN', '#2f6a34', W), hummus=b('hummuseliyahu'), schnitzel=b('newdeli'), gym=b('holmesplace'), mirpeset=b('landwer'), migdalor=n('קולנוע', 'CINEMA', '#d8283a', '#ffecbe'),
    closed13=b('magnolia', **win('bags')), closed14=b('burgersbar', **eat('grill')), closed15=b('zalmans', **eat('grill')), soon12=b('pikansin', **eat('wok')), soon33=b('burgerranch', **eat('grill')), closed16=b('justbeef', **eat('grill')),
    closed17=n('BROASTER CHICKEN', 'BROASTER CHICKEN', '#c8102e', '#ffd400', **eat('fry')), soon13=n('puzzle burger', 'puzzle burger', K, '#ffd400', **eat('grill')), closed18=n('דיאנא בעיר', "Diana Ba'ir", '#1f6f3f', W, **eat('spit')), win32=n('Sweetime', 'Sweetime', '#ff4fa0', W),
    win27=n('PANTA REI', 'PANTA REI', K, W), soon10=n('PrOfil', 'PrOfil', W, K, **win('fashion')), closed10=b('vans', **win('sport')), soon28=b('billabong', **win('sport')), closed11=n('RUBY BAY', 'RUBY BAY', '#efe9d8', '#3f5a7a', **win('fashion')), win29=n('OPATRA LONDON', 'OPATRA LONDON', W, K),
    soon11=b('opticana', **win('bags')), closed12=n('S. WEAR', 'S. WEAR', '#c8102e', W, **win('sport')), win30=b('burgerking', **eat('grill')), win31=b('danon', what='bottles'), win34=n('תמרה', 'Tamara', '#4a8f3a', W), win35=n('ROBERTO', 'ROBERTO', K, W),
    # roof
    gag=b('arcaffe'), roofkiosk=n('קיוסק', 'Kiosk', '#7a3f33', '#ffecbe'))
def real(T, id, he, en, kind, o):
    """name, kind, options and look of the unit `id`"""
    t = T.get(id)
    if not t: return he, en, kind, o
    r = ROW.get(t['id']) if t['id'] else None; x = dict(id=t['id'], board=r['board'], ink=r['ink'], accent=r['accent'], floor=r['floor'].split(), wall=r['wall'], frame=r['frame']) if r else dict(id=None, board=t['board'], ink=t['ink'], accent=t['accent'], floor=None, wall=None, frame=None)
    c = CELL.get(t['id']); x['q'] = c[2]/c[3] if c else None; k = t['kind'] or kind; o = dict(o) if k == kind else {}; o.update(t['o']); o['brand'] = x
    if k in ('display', 'stall', 'fashion', 'tech', 'cafe', 'cosmetics', 'shoes'): o['bg'], o['fg'] = x['board'], x['ink']
    if k in ('display', 'stall'): o['accent'] = x['accent'] or (x['board'] if sum(int(x['board'][i:i+2], 16) for i in (1, 3, 5)) < 700 else x['ink'])
    return t['he'], t['en'], k, o
# stalls of Sarona Market: number, names, board, letters. Colours are ours where no brand row is named; what sells flowers and kitchen things there is not known: a plain word.
MARKET = {1: n('נוי השדה', 'Noy HaSade', '#2f7a35', W), 2: n('באשר', 'Basher', '#efe6d0', '#3a2c20'), 3: n('לאה צרפתי', 'Lea Tzarfati', '#4d5a2e', '#f0ead0'), 4: n('פישופ', 'FISHOP', '#24485a', '#eef4f4'), 5: n('מיטמן', 'MeatMan', '#17181a', '#f2e2cc'), 6: n("לה פורמז'רי", 'La Fromagerie', '#f0d27a', '#3a2418'),
    7: n('פרחים', 'Flowers', '#e9e2d6', '#3f5a42'), 8: n('סופט קוקי', 'Soft Cookie', '#c9737f', '#fff6ee'), 9: n("ג'ורנו בייקרי", 'Jorno Bakery', '#e8dcc2', '#5a3a22'), 10: n('מקס ברנר', 'MAX BRENNER', '#3a241a', '#f2e6d0'), 11: n('עולם הממתקים', 'World of Sweets', '#d9147c', W), 12: n('מזרח ומערב', 'Mizrah uMaarav', '#7a3a22', '#f3dca8'),
    13: n('מזרח ומערב', 'Mizrah uMaarav', '#7a3a22', '#f3dca8'), 14: n('ניצת הדובדבן', 'Nitzat HaDuvdevan', W, '#3b7a2a'), 15: n('פלה דה תה', 'Palais des Thés', '#1c2f33', '#f0e8d0'), 16: n('כלי מטבח', 'Kitchen', '#33454f', '#f3ede0'), 17: n('יין בשוק', 'Yain BaShuk', '#4a1c2a', '#f0dcc0'), 18: n('פסטה פיורי', 'Pasta Fiori', '#2f5a48', '#f6ecd2'),
    19: n('ווק טו ווק', 'Wok to Wok', '#8f2a22', '#fbeed2'), 20: b('hummuseliyahu'), 21: n('פיתה בסטה', 'Pita Basta', '#d9a02a', '#2f2a22'), 22: n('מיטבר', 'MEAT BAR', '#26282a', '#f0b04a'), 23: n('פיצה הר סיני', 'Pizza Har Sinai', '#8a2f24', '#f6e6c4'), 24: n("אוג'ק דונר", 'Ojak Doner', '#c8662a', '#fff2d8'), 25: n('בורקס הבולגרי', 'Bourekas HaBulgari', '#b8842f', '#fff6e2'),
    26: n('אוטלו', 'Otello Gelato', '#17181a', '#fffaf0'), 27: n('B-fresh', 'B-fresh', '#e08a2a', '#fff8e6'), 28: n('מיקסי', 'MIXI', '#5c7a3a', '#f8f4e0'), 29: n('בירה בשוק', 'Beer BaShuk', '#2a2a28', '#e6b85a'), 30: b('arcaffe'), 31: n('טומו', 'TOMO', '#1f2a30', '#f2efe6'), 32: n('פישבר', 'FISHBAR', '#2f4f5a', '#eef4f4'), 33: n('מידלבר', 'MIDDLE BAR', '#2a2f2c', '#f0dca8'), 34: n('אלוהה', 'ALOHA', '#e8743b', W)}
def stand(k, he, en, bg, fg):
    """names, colours and mark of stall k of the market"""
    t = MARKET.get(k)
    if not t: return he, en, bg, fg, {}
    return look(t)
# houses of Sarona. ROOMS = the six one can enter and the kiosk: who is really there where that is known (McDonald's Arania 6, Tasting Room Kaplan 36), otherwise only what it is; the visitor centre stands really at Mendler 14.
ROOMS = dict(cafe=b('mcdonalds'), wine=n('Tasting Room', 'Tasting Room', '#2a1a1e', '#e8d2a0'), restaurant=n('מסעדה', 'Restaurant', '#5a2a22', '#f2e2c0'), visitors=n('מרכז מבקרים שרונה', 'Sarona Visitor Center', '#2c4656', '#f4efe2'),
    museum=n('המועצה לשימור אתרי מורשת', 'Heritage Sites Council', '#e9dfc6', '#4a3424'), design=n('סטודיו לעיצוב', 'Design Studio', '#f1ede4', '#2a2d2f'), kiosk=n('קיוסק', 'Kiosk', '#5a3a26', '#f3e6c8'))
# house: [(number of the door, who)] = boards over the doors of the houses that stay shut (tools/map/places_list.tsv)
TENANTS = {1764: [(0, n('Vineria', 'Vineria', '#3c1f2a', '#f0dfc0'))], 5623: [(0, n('BROOKS', 'BROOKS', '#1c4fa1', W)), (2, n('דסקלידס', 'Daskalidès', '#3a1f14', '#e9c98a'))], 1749: [(0, n("Molly Bloom's", "Molly Bloom's", '#12402b', '#e8cf8a'))], 1732: [(0, n('DIESEL', 'DIESEL', '#c8102e', W))],
    1731: [(0, n('קפה נמרוד', 'Cafe Nimrod', '#ece4d2', '#33302a'))], 1725: [(0, n('אניטה', 'Anita', '#f6ead6', '#8a2f3c'))], 1742: [(0, n('Mae Cafe', 'Mae Cafe', '#efe9dc', '#3a4a3c'))], 5615: [(0, n('קפה בית הבד', 'Cafe Beit HaBad', '#4d5a2e', '#f0ead0'))], 5626: [(0, b('landwer'))], 1733: [(0, n('מזרח ומערב', 'Mizrah uMaarav', '#7a3a22', '#f3dca8'))],
    1735: [(0, n('ASSOS', 'ASSOS', K, W))], 43676: [(0, n('Akiko', 'Akiko Sushi Bar', '#17181a', '#f2e6da'))], 43671: [(0, n('PAULANER', 'Paulaner Biergarten', '#0f2f5f', W))]}
def look(t):
    """he, en, board, letters and what the sign needs besides"""
    r = ROW[t['id']] if t['id'] else t; return t['he'], t['en'], r['board'], r['ink'], dict(brand=t['id']) if t['id'] else {}
