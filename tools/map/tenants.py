#!/usr/bin/env python3
"""inputs/tenants.txt (by hand) -> ../../game/data/tenants.js: who sits in the office buildings, for the doors, lobbies and lifts of the towers.
A building number 0 is looked up by its address in the city's address list."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dna, gis
# English name in tenants.txt -> mark in assets/tex/brands.webp (OFFICE in brands.py)
MARK = {'Meta':'meta', 'Workday':'workday', 'Tenable':'tenable', 'Walmart Israel':'walmart', 'J.P. Morgan':'jpmorgan', 'Okta':'okta', 'Google':'google', 'PayPal':'paypal', 'Samsung':'samsung', 'WeWork':'wework', 'PwC Israel':'pwc', 'EY Israel':'ey', 'Deloitte Israel':'deloitte', 'KPMG Somekh Chaikin':'kpmg', 'Check Point':'checkpoint', 'Waze':'waze', 'Microsoft Reactor':'microsoft', 'Citibank':'citi', 'Akamai':'akamai'}
txt = lambda v: re.sub(r'\s+', ' ', str(v or '')).strip()
def main():
    S = {}; T = []; O = {}; bad = []; at = None
    for l in open(os.path.join(HERE, 'inputs/tenants.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'): continue
        c = [x.strip() for x in l[1:].split('|')]
        if l[0] == 'S': S[int(c[0])] = [c[1], c[2]]
        elif l[0] == 'T': c += ['']*(8-len(c)); T.append(dict(b=[int(x) for x in c[0].split()], he=c[1], en=c[2], a=c[3], ae=c[4], use=c[5], st=c[6], note=c[7], t=[])); at = T[-1]['t']
        elif l[0] == 'H': at = O.setdefault(int(c[0]), [])
        else: c += ['']*(9-len(c)); at.append(dict(k=c[0], he=c[1], en=c[2], w=[c[3], c[4]], fl=c[5], st=c[6], src=[int(x) for x in c[7].split()], note=c[8], m=MARK.get(c[2], '')))
    m, G = dna.city(); gid = {}
    for b in G: gid.setdefault(b['id'], b)
    H = {a['id_binyan']: a for a in gis.layer(513)}
    for t in T:
        if t['b'] == [0]:
            st, no = t['a'].rsplit(' ', 1); q = [a for a in gis.layer(527) if txt(a['t_rechov']) == st and txt(a['ms_bayit']) == no]
            if q: h = min(H.values(), key=lambda h: h['g'].distance(q[0]['g'])); t['b'] = [h['id_binyan']]
        g = [gid[i] for i in t['b'] if i in gid]
        if not g: bad.append(t['en']); continue
        c = g[0]['g'].centroid; t['x'] = round(c.x, 1); t['y'] = round(c.y, 1); t['floors'] = max(b['f'] for b in g); t['real'] = H.get(t['b'][0], {}).get('ms_komot') or 0
        for r in t['t']:
            if any(i not in S for i in r['src']): bad.append(r['en']+': source')
    js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); clean = lambda d: {k: v for k, v in d.items() if v not in ('', [], None)}
    out = ["// Who sits in the office buildings of the area, 30 Dec 2026. Made by tools/map/tenants.py from tools/map/inputs/tenants.txt (sources there), do not edit by hand.",
           "// b = building numbers of the city (bid in city.pack), x east, y north (z = -y in the game), use: office | homes | state | hotel | site (not open yet).",
           "// t: k = kind of work place (WORK in citylogic.js), w = what it is [he, en], fl = floors, st: ok | old (older report, may have moved) | soon (contract signed, comes later) | leaving | listed (only in the open map data); src = numbers of SRC.",
           "// Names in plain letters are for the board in the lobby and for talk; what happens inside is invented (docs/CITY_LOGIC.md).", "export const SRC = {"]
    out += [f' {k}:{js(v)},' for k, v in S.items()]+['};', 'export const TOWERS = [']
    for t in T:
        L = t.pop('t'); t.pop('real', None); head = js(clean(t)); out.append(' '+(head[:-1]+', t:[\n'+',\n'.join('  '+js(clean(r)) for r in L)+'] },' if L else head+','))
    out += ['];', '// firms in ordinary houses with a lobby: building number -> the same rows as t above', 'export const OFFICES = {']+[f' {b}:{js([clean(r) for r in L])},' for b, L in O.items() if b in gid or bad.append(b)]
    out += ['};', 'export const TOWER = Object.fromEntries(TOWERS.flatMap(t => t.b.map(b => [b, t])));   // by building number', '']
    open(os.path.join(HERE, '../../game/data/tenants.js'), 'w', encoding='utf-8').write('\n'.join(out))
    print('towers', len(T), 'tenants', sum(len(t.get('t', [])) for t in T) or '-', 'houses', len(O), 'not found:', bad)
if __name__ == '__main__': main()
