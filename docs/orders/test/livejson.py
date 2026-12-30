# after a publish: livejson.py <new version> writes what is live now (sha256 per file) from build/web without the files left out
import sys, json, hashlib, os
S='/tmp/claude-0/s/565722510795/scratchpad/gis/'; B='/home/user/balagan/build/web/'; v=sys.argv[1]; skip=sys.argv[2:]
old=json.load(open(S+'live.json'))['files']; up=[f['as'] for n in ('pub1','pub2') for f in (lambda d: d if isinstance(d, list) else d['files'])(json.load(open(S+n+'.json')))]
F=dict(old)
for a in up: F[a]=hashlib.sha256(open(B+a,'rb').read()).hexdigest()
json.dump({'version':v,'files':F}, open(S+'live.json','w')); print(v, len(F), 'files')
