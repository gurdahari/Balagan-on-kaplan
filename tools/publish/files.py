#!/usr/bin/env python3
"""Writes files.json, the list of everything the game needs, into a finished page of the game: by it the program for Windows and Mac loads the game and finds out what is new (tools/desktop/load.cjs).
usage: files.py <folder with index.html>      always the last step, index.html must not change any more
{ v:1, version:"<UTC time>", bytes, files:{ "<path>":[size, "<sha256>"] } }; what only the web page needs (tools/publish/site/*) stays out"""
import hashlib, json, os, re, sys, time
NEED = None # '0.4.0' as soon as the game no longer runs in older programs: they then ask for a new one instead of loading it
d = sys.argv[1]; web = set(os.listdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site'))) | {'files.json'}; F = {}
for at, dirs, names in os.walk(d):
    dirs[:] = sorted(x for x in dirs if x[0] != '.')
    for p in (os.path.join(at, n) for n in sorted(names) if n[0] != '.'):
        r = os.path.relpath(p, d).replace(os.sep, '/')
        if r in web: continue
        if not re.fullmatch(r'[\w-][\w.-]*(/[\w-][\w.-]*)*', r, re.A): sys.exit(f'files.py: only plain Latin names without spaces: {r}')
        with open(p, 'rb') as f: b = f.read()
        F[r] = [len(b), hashlib.sha256(b).hexdigest()]
if 'index.html' not in F: sys.exit(f'files.py: no index.html in {d}')
n = sum(s for s, _ in F.values()); v = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
with open(os.path.join(d, 'files.json'), 'w') as f: json.dump({'v': 1, **({'need': NEED} if NEED else {}), 'version': v, 'bytes': n, 'files': F}, f, separators=(',', ':'))
print(f'files.json: {len(F)} files, {n/1048576:.0f} MB, version {v}')
