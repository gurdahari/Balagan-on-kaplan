#!/usr/bin/env python3
"""Puts the many small sounds of a staged game into one file, so the page needs one request instead of a hundred, and the voices of each chant (near, far, call) into one file per chant.
usage: pack_sounds.py <staged game folder>   (the repo itself keeps the separate mp3 files; audio.js accepts both)"""
import base64, json, os, sys
d = os.path.join(sys.argv[1], 'assets/audio'); idx = json.load(open(os.path.join(d, 'audio.json'))); out = {}; seen = set()
for name, e in idx.items():
    p = os.path.join(d, e['file'])
    if os.path.exists(p) and os.path.getsize(p) < 235000 and e.get('kind') not in ('music', 'radio'): out[name] = base64.b64encode(open(p, 'rb').read()).decode(); seen.add(p)
json.dump(out, open(os.path.join(d, 'sfx.pack.json'), 'w'), separators=(',', ':'))
v = os.path.join(sys.argv[1], 'assets/voice'); f = os.path.join(v, 'crowd.json'); S = {}
if os.path.exists(f):
    C = json.load(open(f))
    for name, e in C.items():
        p = os.path.join(v, os.path.basename(e['file']))
        if os.path.exists(p): k = '_'.join(name.split('_')[:2]) if name.startswith('chant_') else 'crowd_all'; S.setdefault(k, {})[name] = base64.b64encode(open(p, 'rb').read()).decode(); e['pack'] = f'voice/{k}.json'; seen.add(p)
    for k in S: json.dump(S[k], open(os.path.join(v, k+'.json'), 'w'), separators=(',', ':'))
    json.dump(C, open(f, 'w'), separators=(',', ':'))
for p in seen: os.remove(p)
print(len(out), 'sounds packed,', sum(map(len, S.values())), 'voices of the crowd in', len(S), 'files')
