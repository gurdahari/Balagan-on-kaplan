#!/usr/bin/env python3
"""Register of the logos of the businesses in the streets and in the malls -> logos.tsv: one row per business, not per branch. The pictures themselves stay outside the repo; sheet.py makes the sheets of the game out of them.
  logos.py rows <work> [sites.json] [list.json]   names from tools/map/places_list.tsv (centre and strip), malls.tsv and inputs/wolt*.tsv + where a picture of the logo may be -> <work>/cand.json      (sites.json: pictures on the own sites, list.json: places.py --list, several with a comma between)
  logos.py get <work> <folder> [n]                fetches what is missing, four at a time, as <folder>/<key>.<ending>; what a server refuses is not asked again
  logos.py next <work> <folder> key key ..        these pictures were not the logo: the next one on the same page
  logos.py look <work> <folder> [key key ..]      contact sheets with the keys, <work>/look_*.jpg
  logos.py table <work> <folder>                  -> logos.tsv
columns: key · he · en (spellings separated by ;) · source · picture · date · state (logo; plain = real name, no logo found: plain letters on a plain board; unseen = the business itself was found nowhere, same treatment) · file (in the folder, without ending)
  · kind (mark = logo on an even or transparent ground, field = the picture fills the board, photo = not a logo) · mark (id in tools/map/brands.tsv: the chain has its mark already) · area (ibn, diz, east, rest, malls or several) · n (branches)
logos_fix.txt: what was decided by eye.   photo|field|mark|drop|ban: key key ... (ban = its own logo, but the game does not show it: tobacco, vape, cannabis, gambling, adult shop, party)      key | column=value | ...      same: key = key (two names of one business)      bad: host (the page belongs to somebody else today)"""
import collections, concurrent.futures as cf, csv, glob, io, json, math, os, re, subprocess, sys, unicodedata, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(D, '../map/'); UA = 'Mozilla/5.0 (compatible; map-research/1.0)'; DAY = '2026-12-31'
tsv = lambda f: list(csv.DictReader(open(f, encoding='utf8'), delimiter='\t')); plain = lambda s: re.sub(r'[^a-z0-9א-ת]', '', unicodedata.normalize('NFKD', s or '').lower())
LAT = dict(zip('אבגדהוזחטיכךלמםנןסעפףצץקרשת', 'a b g d h v z h t i k k l m m n n s a p f tz tz k r sh t'.split()))
def slug(s): s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode() if not re.search('[א-ת]', s) else ''.join(LAT.get(c, c if c.isascii() else '') for c in s); return re.sub('[^a-z0-9]+', '_', re.sub("['\"`]", '', s.lower())).strip('_')[:28].strip('_')
def fixes():
    F = dict(kind={}, drop=set(), col={}, same=[], bad=set())
    for l in open(os.path.join(D, 'logos_fix.txt'), encoding='utf8') if os.path.exists(os.path.join(D, 'logos_fix.txt')) else []:
        l = l.split('#')[0].strip()
        if not l: continue
        m = re.match(r'(photo|field|mark|drop|ban|same|bad):\s*(.*)', l)
        if not m: k, *c = [q.strip() for q in l.split('|')]; F['col'].setdefault(k, {}).update(dict(q.split('=', 1) for q in c if '=' in q))
        elif m[1] == 'same': F['same'].append([q.strip() for q in m[2].split('=')])
        elif m[1] in ('drop', 'ban', 'bad'): F['bad' if m[1] == 'bad' else 'drop'] |= set(m[2].split())
        else: F['kind'].update({k:m[1] for k in m[2].split()})
    return F
def brand(names):      # the lookup of the game itself
    js = "import(process.argv[1]).then(async m=>{let s='';for await(const c of process.stdin)s+=c;console.log(JSON.stringify(JSON.parse(s).map(([h,e])=>(i=>i&&(m.BRANDS.list[i].logo||m.BRANDS.list[i].sym)?i:'')(m.BRANDS.of(h,e)))))})"
    return json.loads(subprocess.run(['node', '-e', js, os.path.join(D, '../../game/data/brands.js')], input=json.dumps(names), capture_output=True, text=True, check=True).stdout)
def rows(work, sites='', lst=''):
    F = fixes(); W = {r['slug']:r for f in ('wolt.tsv', 'wolt_strip.tsv') for r in tsv(M+'inputs/'+f)}; O = json.load(open(sites, encoding='utf8')) if sites else {}; U = {}
    for q in [q for f in lst.split(',') if f for q in json.load(open(f, encoding='utf8'))]: U[(q['street'], str(q['no'] or ''), q['name'])] = q.get('url') or []
    R = []      # he, en, area, place, state, candidates
    def area(p):
        x = float(p['x'] or 0); return 'ibn' if p['street'] == 'אבן גבירול' else 'east' if x > 130 else 'diz' if x < -690 else 'rest'
    def own(u):
        u = 'https://'+u.split('://')[-1] if u else ''; s = {} if urllib.parse.urlsplit(u).netloc.lower().removeprefix('www.') in F['bad'] else O.get(u) or {}; P = [] if s.get('skip') or s.get('code') != '200' else s.get('pics', []); o = [q for q in P if q[0] in ('img', 'ld')]
        t = ' '.join([s.get('title', ''), s.get('text', '')])
        return [[urllib.parse.urlsplit(u).netloc.removeprefix('www.'), q[1], q[0]] for q in o[:2]]+([[urllib.parse.urlsplit(u).netloc.removeprefix('www.'), s['svg'], 'svg']] if s.get('svg') and P is not None and not s.get('skip') and s.get('code') == '200' else [])+[[urllib.parse.urlsplit(u).netloc.removeprefix('www.'), q[1], q[0]] for q in P if q[0] in ('touch', 'og')][:2]
    wl = lambda w: [['wolt.com', 'https://imageproxy.wolt.com/'+w['logo'], 'wolt']] if w and w['logo'] else []
    for p in tsv(M+'places_list.tsv')+[q for q in tsv(M+'regions/beach/places_list.tsv') if q['state'] in ('open', 'listed')]:          # of the strip along the sea only what was checked
        w = W.get(p['slug'].lstrip('+')); R.append(dict(he=p['he'], en=p['en'], raw=p['name'], area=area(p), at='%s %s' % (p['street'], p['no']), state=p['state'], kind=p['kind'], cand=wl(w)+[c for u in U.get((p['street'], p['no'], p['name']), [])[:1] for c in own(u)]))
    for w in W.values():
        if w['use'] in ('azrieli', 'azrieli_sarona', 'sarona_market', 'tlv_mall'): R.append(dict(he=w['he'], en=w['en'], raw='', area='malls', at=w['use'], state='open', kind=w['kind'], cand=wl(w)))
    x = os.path.join(work, 'malls.json'); J = json.load(open(x, encoding='utf8')) if os.path.exists(x) else []      # [[mall, name, address of the logo on the mall's own page]]
    for m in tsv(M+'malls.tsv'):
        if m['mall'] == 'center' or m['name'].startswith(('מתחם', 'מלון')): continue
        n = m['name']; h = bool(re.search('[א-ת]', n)); c = [[urllib.parse.urlsplit(u).netloc.removeprefix('www.'), u, 'mall'] for a, b, u in J if a == m['mall'] and (plain(b) == plain(n) or min(len(plain(b)), len(plain(n))) > 3 and (plain(b) in plain(n) or plain(n) in plain(b)))]
        R.append(dict(he=n if h else '', en='' if h else n, raw='', area='malls', at=m['mall'], state='open', kind=m['kind'], cand=c))
    B = brand([[r['he'], r['en'] or r['raw']] for r in R]); up = list(range(len(R)))
    def top(i):
        while up[i] != i: i = up[i]
        return i
    seen = {}
    for i, r in enumerate(R):
        r['mark'] = B[i]
        for k in {('b', B[i])} if B[i] else {('n', plain(r['he'])), ('n', plain(r['en']))} - {('n', '')}:
            if k in seen: up[top(i)] = top(seen[k])
            else: seen[k] = i
    G = collections.defaultdict(list)
    for i, r in enumerate(R): G[top(i)].append(r)
    out = {}; pick = lambda L: [k for k, _ in collections.Counter(q for q in L if q).most_common()]
    for L in G.values():
        he, en = pick(r['he'] for r in L), pick(r['en'] for r in L); en.sort(key=len); c = []; k = L[0]['mark'] or slug(en[0] if en else he[0] if he else L[0]['raw']) or 'x'
        while k in out: k += '_2'
        for r in L:
            for q in r['cand']:
                if q[1] not in [z[1] for z in c]: c.append(q)
        c.sort(key=lambda q: q[2] not in ('wolt', 'mall')); A = {r['area'] for r in L}
        out[k] = dict(he=he[:3], en=en[:3], mark=L[0]['mark'], area=A.pop() if len(A) == 1 else 'several', n=len(L), state='unseen' if all(r['state'] in ('unseen', 'unknown') for r in L) else '', kinds=pick(r['kind'] for r in L)[:2], at=[r['at'] for r in L][:4], cand=c[:6])
    for a, b in F['same']:
        if a in out and b in out: q = out.pop(b); o = out[a]; o['he'] += [z for z in q['he'] if z not in o['he']]; o['en'] += [z for z in q['en'] if z not in o['en']]; o['cand'] += q['cand']; o['n'] += q['n']; o['area'] = o['area'] if o['area'] == q['area'] else 'several'
    x = os.path.join(work, 'extra.json')      # {key:[[source, address of a picture, how]]}: found in other public lists
    for k, L in (json.load(open(x, encoding='utf8')) if os.path.exists(x) else {}).items():
        if k in out: out[k]['cand'] += L
    json.dump(out, open(os.path.join(work, 'cand.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0); print(len(R), 'places,', len(out), 'businesses, with the mark of a chain', sum(bool(o['mark']) for o in out.values()), ', with a picture to try', sum(bool(o['cand']) and not o['mark'] for o in out.values()), ', unseen', sum(o['state'] == 'unseen' and not o['mark'] for o in out.values()))
def kindof(b): return 'png' if b[:8] == b'\x89PNG\r\n\x1a\n' else 'jpg' if b[:3] == b'\xff\xd8\xff' else 'webp' if b[:4] == b'RIFF' and b[8:12] == b'WEBP' else 'gif' if b[:4] == b'GIF8' else 'ico' if b[:4] == b'\0\0\1\0' else 'svg' if b'<svg' in b[:3000].lower() else ''
def fetch(u):
    if u.startswith('<svg'): return u.encode(), '200'
    if 'imageproxy.wolt.com' in u: u += '?w=600'
    p = subprocess.run(['curl', '-sS', '-L', '--max-redirs', '4', '--proto', '=https,http', '--proto-redir', '=https,http', '--max-time', '25', '--max-filesize', '6000000', '-A', UA, '-w', '\n@@%{http_code}', '--url', u], capture_output=True); b, c = p.stdout.rsplit(b'\n@@', 1) if b'\n@@' in p.stdout else (b'', b'000'); return b, c.decode()
def raster(b):         # vector -> png 900 wide with the converter named in RESVG (folder of node_modules/@resvg/resvg-js)
    b = re.sub(rb'<svg\b(?![^>]*xmlns=)', b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"', b, count=1); js = "const{Resvg}=require(process.argv[1]);let b=[];process.stdin.on('data',c=>b.push(c)).on('end',()=>{const r=new Resvg(Buffer.concat(b).toString('utf8'),{fitTo:{mode:'width',value:900}});process.stdout.write(r.render().asPng())})"
    p = subprocess.run(['node', '-e', js, os.environ.get('RESVG', '@resvg/resvg-js')], input=b, capture_output=True, timeout=40); return p.stdout if p.returncode == 0 and p.stdout[:4] == b'\x89PNG' else b''
def get(work, folder, n='9999'):
    from PIL import Image; Image.MAX_IMAGE_PIXELS = 60_000_000; os.makedirs(folder, exist_ok=True); C = json.load(open(os.path.join(work, 'cand.json'), encoding='utf8')); F = fixes(); g = os.path.join(work, 'got.json'); T = json.load(open(g, encoding='utf8')) if os.path.exists(g) else {}
    for k in [k for k in T if k not in C]:      # a key of an earlier run: its picture goes too
        for f in glob.glob(os.path.join(folder, k+'.*')):
            if 'picture' in T[k] and not f.endswith('.img'): os.remove(f)
        T.pop(k)
    have = {os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(folder, '*'))} & {k for k, r in T.items() if 'picture' in r}
    def one(k):
        c = C[k]['cand']; o = F['col'].get(k, {}).get('picture'); c = [[urllib.parse.urlsplit(o).netloc, o, 'hand']]+c if o else c; no = set(T.get(k, {}).get('no', [])); err = ''
        for s, u, t in c:
            if u in no: continue
            b, code = fetch(u); e = kindof(b) if code == '200' else ''
            if e == 'svg':
                try: b, e = raster(b), 'png'
                except Exception: b = b''
            try:
                im = Image.open(io.BytesIO(b)); im.load(); w, h = im.size
                if max(w, h) < 100 or min(w, h) < 24: raise ValueError('small %dx%d' % (w, h))
                x = F['col'].get(k, {}).get('crop')      # parts of the picture that belong to the mark: left, top, right, bottom from 0 to 1
                if x: q = [float(v) for v in x.split(',')]; im = im.convert('RGBA').crop((round(q[0]*w), round(q[1]*h), round(q[2]*w), round(q[3]*h))); e = 'gif'
                if e in ('ico', 'gif') or im.mode not in ('RGB', 'RGBA', 'P', 'L', 'LA'): im.convert('RGBA').save(os.path.join(folder, k+'.png'))
                else: open(os.path.join(folder, k+'.'+e), 'wb').write(b)
                return k, dict(source=s, picture=u if not u.startswith('<svg') else 'inline drawing of the page', how=t, size=[w, h], no=sorted(no))
            except Exception as x: no.add(u if len(u) < 300 else u[:60]); err = '%s %s' % (code, str(x)[:50])
        return k, dict(no=sorted(no), err=err or 'refused before')
    L = [k for k, o in C.items() if (o['cand'] or F['col'].get(k, {}).get('picture')) and not o['mark'] and k not in have and k not in F['drop']][:int(n)]
    with cf.ThreadPoolExecutor(4) as X:
        for k, r in X.map(one, L): T[k] = r
    json.dump(T, open(g, 'w', encoding='utf8'), ensure_ascii=False, indent=0); print('asked for', len(L), 'got', sum('picture' in T[k] for k in L), 'not:', [(k, T[k].get('err')) for k in L if 'picture' not in T[k]][:40])
def nxt(work, folder, *keys):      # the picture was not the logo: try the next one
    g = os.path.join(work, 'got.json'); T = json.load(open(g, encoding='utf8')); C = json.load(open(os.path.join(work, 'cand.json'), encoding='utf8'))
    for k in keys:
        r = T.get(k, {}); u = r.get('picture', ''); r['no'] = [] if 'picture' in fixes()['col'].get(k, {}) else sorted(set(r.get('no', [])) | {u} | ({q[1] for q in C[k]['cand'] if q[2] == 'svg'} if u.startswith('inline') else set())); r.pop('picture', 0); T[k] = r
        for f in glob.glob(os.path.join(folder, k+'.*')):
            if not f.endswith('.img'): os.remove(f)
    json.dump(T, open(g, 'w', encoding='utf8'), ensure_ascii=False, indent=0); get(work, folder)
def look(work, folder, *keys):
    from PIL import Image, ImageDraw, ImageFont; L = sorted(glob.glob(os.path.join(folder, '*')), key=os.path.basename); T = json.load(open(os.path.join(work, 'got.json'), encoding='utf8')); L = [f for f in L for k in [os.path.splitext(os.path.basename(f))[0]] if (k in keys if keys else 'picture' in T.get(k, {}))]; w, h, nx, ny = 118, 104, 12, 11; ft = ImageFont.load_default(11); n = 0
    for i in range(0, len(L), nx*ny):
        S = Image.new('RGB', (nx*w, ny*h), '#8a8f98'); d = ImageDraw.Draw(S)
        for j, f in enumerate(L[i:i+nx*ny]):
            im = Image.open(f).convert('RGBA'); im.thumbnail((w-6, h-18)); x, y = j%nx*w+3, j//nx*h+2; S.paste(im, (x+(w-6-im.width)//2, y+(h-18-im.height)//2), im); d.text((x, y+h-17), os.path.splitext(os.path.basename(f))[0][:19], fill='#000000', font=ft)
        S.save(os.path.join(work, 'look_%d.jpg' % n), quality=86); n += 1
    print(len(L), 'pictures on', n, 'sheets')
def table(work, folder):
    C = json.load(open(os.path.join(work, 'cand.json'), encoding='utf8')); T = json.load(open(os.path.join(work, 'got.json'), encoding='utf8')); F = fixes(); have = {os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(folder, '*'))}; out = []
    for k, o in C.items():
        t = T.get(k, {}); f = k in have and k not in F['drop']; kd = F['kind'].get(k, 'mark') if f else ''; o['mark'] = '' if k in F['drop'] else o['mark']; st = 'logo' if o['mark'] or f and kd != 'photo' else 'unseen' if o['state'] == 'unseen' else 'plain'
        r = dict(key=k, he=';'.join(o['he']), en=';'.join(o['en']), source='tools/map/brands.tsv' if o['mark'] else t.get('source', '') if f else '', picture=t.get('picture', '') if f and not o['mark'] else '', date=DAY, state=st, file=k if f and not o['mark'] else '', kind=kd, mark=o['mark'], area=o['area'], n=o['n']); r.update({a:b for a, b in F['col'].get(k, {}).items() if a in r}); out.append(r)
    out.sort(key=lambda r: r['key'])
    with open(os.path.join(D, 'logos.tsv'), 'w', encoding='utf8', newline='') as f: w = csv.DictWriter(f, list(out[0]), delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_NONE, quotechar=None, escapechar='\\'); w.writeheader(); w.writerows(out)
    print(len(out), collections.Counter((r['state'], r['kind'] if not r['mark'] else 'chain') for r in out))
if __name__ == '__main__': {'rows':rows, 'get':get, 'look':look, 'next':nxt, 'table':table}[sys.argv[1]](*sys.argv[2:])
