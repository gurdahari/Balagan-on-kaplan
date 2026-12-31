"""kit_build.py - builds game/assets/landmarks/facade_kit.pack.json. Usage: python tools/facades/kit_build.py [-q] [-w] [name or family prefix ..]
With names only these parts are built and checked; -w also writes the pack, all other parts then come from the last build (cache in the temp folder); -a writes too, but takes the others from the pack that is there."""
import sys, os, time, json, pickle, tempfile
import numpy as np
from kit import *
import kit, kit_balcony, kit_window, kit_clutter, kit_room, kit_door, kit_struct, kit_roof, kit_street
from pack import write_pack, read_pack
OUT = os.path.join(HERE, '..', '..', 'game', 'assets', 'landmarks', 'facade_kit.pack.json')
CACHE = os.environ.get('KIT_CACHE') or os.path.join(tempfile.gettempdir(), 'facade_kit_cache.pkl')
def write(R, path=OUT):
    M_, B = {}, {k: [] for k in 'pnclta'}; X = []; v0 = i0 = 0
    for n, L in R.items():
        d = MODS[n]; e = dict(size=None, lods=[], tint=d['tint'], tags=d['tags'], kind=d['kind']); a = L[0]['p']; lo, hi = a.min(0), a.max(0); e['size'] = [round(float(v)/1000, 3) for v in hi-lo]; e['box'] = [round(float(v)/1000, 3) for v in (*lo, *hi)]; e.update(d['meta'])
        for l in L:
            ix = l['ix']; gl = l['l'][ix[:, 0]] == GLASS; ix = np.concatenate([ix[~gl], ix[gl]]); e['lods'].append(dict(v0=v0, v=len(l['p']), i0=i0, i=int(ix.size), g=int((~gl).sum()*3))); v0 += len(l['p']); i0 += int(ix.size); X.append(ix.reshape(-1)); [B[k].append(l[k]) for k in 'pnclta']
        M_[n] = e
    c = {k: np.concatenate(v) for k, v in B.items()}
    meta = dict(id='facade_kit', modules=M_, unit=1, colour='c = linear albedo multiplier / 255 (same convention as the landmark packs), multiplies the texture of layer l', axes='+X = to the right seen from outside, +Y up, +Z out of the wall; _l = left end seen from outside', layers={'200':'matt', '201':'satin', '202':'metal', '203':'chrome', '204':'glass', '205':'lamp diffuser: glows at night, emissive = c*(uNight*4.5+.04), else like 201', '206':'surface of a lit room behind glass: emissive = c*(uNight*.6+.03), else like 200'},
        t='1 = multiply with the wall colour (tint paint) or with a free colour (tint free); 2 = trim that may be multiplied with a second free colour (default white)', lods='g = first index (relative to i0) of the glass triangles, they come last and can be skipped or drawn transparent', hole='[x0, y0, x1, y1] opening that the wall must leave free; the part closes it with a box behind the wall', clear='glass triangles of this part are to be drawn transparent, there is a modelled room behind them', origin='floor | ground | roof | part (bottom of the part) | opening (bottom centre of the window opening; boxes and awnings are modelled where they belong above it)')
    tmp = path+'.tmp'; write_pack(tmp, meta, dict(p=c['p'].astype('<i2'), n=c['n'].astype('i1'), c=c['c'].astype('u1'), l=c['l'].astype('u1'), t=c['t'].astype('u1'), a=c['a'].astype('u1'), ix=np.concatenate(X).astype('<u4'))); os.replace(tmp, path); return os.path.getsize(path)
def parts(path=OUT):
    """the parts of the pack that is there, as kit.build gives them"""
    m, b = read_pack(path); return {n: [{**{k: b[k][l['v0']:l['v0']+l['v']] for k in 'pnclta'}, 'ix': b['ix'][l['i0']:l['i0']+l['i']].reshape(-1, 3), 'hidden': 0} for l in e['lods']] for n, e in m['modules'].items()}
if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if v[0] != '-']; quiet = '-q' in sys.argv; names = [n for n in MODS if not a or any(n.startswith(p) for p in a)]; t = time.time(); R = {}
    for n in names:
        R[n] = L = kit.build(n); k0, k1 = len(L[0]['ix']), len(L[1]['ix'])
        if not quiet or k1 > max(.25*k0, 12): s = L[0]['p'].max(0)-L[0]['p'].min(0); print(f"{n:24s} {k0:5d} {k1:5d} {'!' if k1 > max(.25*k0, 12) else ' '} v {len(L[0]['p']):5d} hidden {L[0]['hidden']:4d}  {s[0]/1000:.2f} x {s[1]/1000:.2f} x {s[2]/1000:.2f}")
    print(len(names), 'modules', sum(len(L[0]['ix']) for L in R.values()), '+', sum(len(L[1]['ix']) for L in R.values()), 'triangles', f'{time.time()-t:.1f}s')
    if '-a' in sys.argv: old = parts(); old.update(R); R = {n: old[n] for n in MODS if n in old}; print('written', f'{write(R)/1e6:.2f} MB', len(R), 'parts')
    elif not a or '-w' in sys.argv:
        old = pickle.load(open(CACHE, 'rb')) if a and os.path.exists(CACHE) else {}; old.update(R)
        for n in MODS:
            if n not in old: old[n] = kit.build(n)
        R = {n: old[n] for n in MODS}; pickle.dump(R, open(CACHE+'.tmp', 'wb')); os.replace(CACHE+'.tmp', CACHE); print('written', f'{write(R)/1e6:.2f} MB', sum(len(L[0]['ix']) for L in R.values()), '+', sum(len(L[1]['ix']) for L in R.values()), 'triangles')
