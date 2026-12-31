#!/usr/bin/env python3
"""Real brands: tools/map/brands.tsv + the marks in tools/map/logos -> game/data/brands.js, game/assets/tex/brands.webp + .json (shops) and marks.webp + .json (brands_things.tsv: drinks, couriers, buses ...).
usage: brands.py [--names]     (--names: prints which real places get which brand)      needs numpy, scipy, pillow, resvg_py
Columns: kind = kind of shop; sign = box | letters | halo | panel | neon | awning | glass; board = ground of the sign, ink = letters, ink2 = second colour; word = lettering when there is no mark;
frame = colour of the shop front; blade = 1: small sign across the pavement too; floor "material #colour"; uniform "#shirt,#apron"; seen = photo or page where the look was checked, "-" = colours from the mark only."""
import csv, json, os, re, sys, unicodedata
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(D, '../../game/'); sys.path[:0] = [D, os.path.join(D, '../signs')]
def norm(s):
    s = unicodedata.normalize('NFD', (s or '').lower()); s = re.sub('[\u0300-\u036f\u0591-\u05c7]', '', s); s = re.sub("['\"\u05f3\u05f4`\u2019\u2018.]", '', s); return re.sub(r'[^0-9a-z\u05d0-\u05ea]+', ' ', s).strip()
rows = [r for r in csv.DictReader(open(D+'/brands.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)]
keys = {}
for r in rows:
    for n in [r['he'], r['en'], *filter(None, r['alias'].split(';'))]:
        k = norm(n); assert keys.setdefault(k, r['id']) == r['id'], (k, r['id'], keys[k])
# names of the real places that begin with or contain a known name: written as keys of their own, so that the game only has to compare
def places():
    for f in ('places_list.tsv', 'malls.tsv'):
        for r in csv.DictReader(open(f'{D}/{f}', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE): yield r.get('he') or r.get('name') or '', r.get('en') or '', r.get('kind') or ''
SAME = [set(x.split()) for x in ('cafe bakery rest burger street italian pizza asian juice gelato sweet hummus food', 'clothes shoes bags sport jewels home toys', 'pharm health optic cosmetics', 'market kiosk deli', 'electro', 'bank', 'books print', 'gym sport')]
NOT = json.load(open(D+'/inputs/brands_not.json', encoding='utf8')) if os.path.exists(D+'/inputs/brands_not.json') else []
hit = {}
for he, en, kind in places():
    for n in (he, en):
        k = norm(n)
        if not k or k in NOT: continue
        b = keys.get(k)
        if not b:
            for q in sorted(keys, key=len, reverse=True):
                if len(q) < 3 or not re.search(rf'(^| ){re.escape(q)}( |$)', k): continue
                r = next(x for x in rows if x['id'] == keys[q])
                if (k.startswith(q+' ') and len(q) > 4) or any(kind in s and r['kind'] in s for s in SAME): b = keys[q]; break
        if b: hit.setdefault(b, set()).add(k)
if '--names' in sys.argv:
    for b, s in sorted(hit.items()): print(b, '|', '; '.join(sorted(s)))
for b, s in hit.items():
    for k in s: keys.setdefault(k, b)
if '--dry' in sys.argv: sys.exit()
import numpy as np
from PIL import Image
from mark import cell, save, PAD
from brands_png import sources, load, trim, unground
src = sources(); mono = set(); things = [r for r in csv.DictReader(open(D+'/brands_things.tsv', encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE)]
STICK = {'wolt', 'tenbis', 'cibus', 'visa', 'mastercard', 'isracard', 'max', 'amex', 'bit', 'googlepay', 'applepay'}                     # stickers on the doors: small, in the atlas of the shops too
OFFICE = set('akamai checkpoint citi deloitte ey google jpmorgan kpmg meta microsoft okta paypal pwc tenable walmart waze wework workday'.split())      # boards in the lobbies of the towers (tenants.py, field m), as small as the stickers
def pack(ids, name, W, big, mid, low, small=()):
    """marks of `ids` (and their symbols id.s) into one atlas: width big for words, mid for short ones, height low for symbols; `small` = 64 px high"""
    cells = {}; at = {}; x = y = h = 0
    for id, f in src.items():
        if (id[:-2] if id.endswith('.s') else id) not in ids and id not in small: continue
        im = trim(unground(load(f, 1100))); q = im.width/im.height; cells[id] = cell(im, round(64*q) if id in small else big if q > 2.2 else mid if q > 1.3 else max(40, round(low*min(1, q)))); a = np.asarray(im); c = a[a[..., 3] > 250][:, :3].astype(int)
        if len(c) and (np.abs(c-np.median(c, 0)).max(1) < 40).mean() > .985: mono.add(id)                  # one colour only: the game may draw it in `ink`
    for id, c in sorted(cells.items(), key=lambda t: -t[1].height):
        if x+c.width > W: x = 0; y += h; h = 0
        at[id] = (x, y); x += c.width; h = max(h, c.height)
    H = 128*int(np.ceil((y+h)/128)); A = Image.new('RGBA', (W, H))
    for id, (x, y) in at.items(): A.paste(cells[id], (x, y))
    save(A, G+f'assets/tex/{name}.webp'); json.dump(dict(w=W, h=H, pad=PAD, cells={id:[x+PAD, y+PAD, cells[id].width-2*PAD, cells[id].height-2*PAD] for id, (x, y) in at.items()}), open(G+f'assets/tex/{name}.json', 'w'), separators=(',', ':'))
    print(name, len(at), 'marks,', W, 'x', H, os.path.getsize(G+f'assets/tex/{name}.webp')//1024, 'KB'); return at
at = pack({r['id'] for r in rows}, 'brands', 2048, 256, 200, 136, STICK | OFFICE); at2 = pack({r['id'] for r in things}, 'marks', 1024, 158, 128, 104)
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); out = []
for r in rows:
    fl, _, fc = r['floor'].partition(' '); o = dict(he=r['he'], en=r['en'], kind=r['kind'], sign=r['sign'], board=r['board'], ink=r['ink'], ink2=r['ink2'], word=r['word'] or r['en'], logo=r['id'] if r['id'] in at else None, mono=1 if r['id'] in mono else None, sym=r['id']+'.s' if r['id']+'.s' in at else None, frame=r['frame'], blade=int(r['blade']), seen=0 if r['seen'] in ('', '-') else 1)
    o['in'] = dict(floor=[fl, fc], wall=r['wall'], counter=r['counter'], shelf=r['shelf'], uniform=r['uniform'].split(','), accent=r['accent']); out.append(f"  {js(r['id'])}:{js({k:v for k, v in o.items() if v not in (None, '')})}")
by = {}
for k, b in keys.items(): by.setdefault(b, []).append(k)
tl = [f"  {js(r['id'])}:{js({k:v for k, v in dict(he=r['he'], en=r['en'], group=r['group'], ground=r['ground'], ink=r['ink'], ink2=r['ink2'], where=r['where'].split(), logo=r['id'] if r['id'] in at2 else None, sym=r['id']+'.s' if r['id']+'.s' in at2 else None, mono=1 if r['id'] in mono else None).items() if v})}" for r in things]
open(G+'data/brands.js', 'w', encoding='utf8').write('''// Real brands of Tel Aviv, December 2026: look of the sign, the front and the inside. Made by tools/map/brands.py from tools/map/brands.tsv, do not edit by hand.
// All trademarks belong to their owners; there is no connection and no endorsement. real:false = the game falls back to invented names everywhere.
// sign: box (light box) | letters (single lit letters on `board`) | halo | panel (painted, with lamps) | neon | awning | glass; board = ground, ink = letters, ink2 = second colour, word = text when there is no logo;
// logo / sym = cell of assets/tex/brands.webp (whole mark / symbol alone), alpha = distance to the edge (.5 = edge), see brands.json; mono = the mark has one colour, draw it in `ink`; in = colours inside; seen = 1: checked on a photo
// things = brands of what one holds, drinks, rides and sees in the street: marks in assets/tex/marks.webp (same format), ground / ink / ink2 = colours of the thing, where = what carries it; pictures for textures: tools/map/logos/png
const N = {'''+','.join(f'{js(b)}:{js("|".join(v))}' for b, v in by.items())+'''};
const K = new Map(); for (const id in N) for (const n of N[id].split('|')) K.set(n, id);
const norm = s => (s || '').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f\\u0591-\\u05c7]/g, '').replace(/['"\\u05f3\\u05f4`\\u2019\\u2018.]/g, '').replace(/[^0-9a-z\\u05d0-\\u05ea]+/g, ' ').trim();
export const BRANDS = { real:true, norm, of(he, en) { return this.real ? K.get(norm(he)) || K.get(norm(en)) || null : null; }, list:{
'''+',\n'.join(out)+'\n}, things:{\n'+',\n'.join(tl)+'\n} };\n')
print(len(rows), 'shops,', len(things), 'things,', os.path.getsize(G+'data/brands.js')//1024, 'KB data; shops without a mark:', *[r['id'] for r in rows if r['id'] not in at])
