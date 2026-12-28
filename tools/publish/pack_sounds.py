#!/usr/bin/env python3
"""Puts the many small sounds of a staged game into one file, so the page needs one request instead of a hundred.
usage: pack_sounds.py <staged game folder>   (the repo itself keeps the separate mp3 files; audio.js accepts both)"""
import base64, json, os, sys
d = os.path.join(sys.argv[1], 'assets/audio'); idx = json.load(open(os.path.join(d, 'audio.json'))); out = {}; seen = set()
for name, e in idx.items():
    p = os.path.join(d, e['file'])
    if os.path.exists(p) and os.path.getsize(p) < 235000 and e.get('kind') not in ('music', 'radio'): out[name] = base64.b64encode(open(p, 'rb').read()).decode(); seen.add(p)
json.dump(out, open(os.path.join(d, 'sfx.pack.json'), 'w'), separators=(',', ':'))
for p in seen: os.remove(p)
print(len(out), 'sounds packed')
