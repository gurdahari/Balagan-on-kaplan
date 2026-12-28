"""prio.py < lines 'prio size title' : (re)queue pictures with a priority and a size. sizes: 500 960 1280 1920 3840"""
import sys,json,hashlib,urllib.parse as u,os
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'; M=W+'data/imgmap.json'; m=json.load(open(M)) if os.path.exists(M) else {}; inv={v:k for k,v in m.items()}
raw=[l.strip() for l in open(W+'data/jobs.txt') if l.strip()]; new=[]; drop=set()
for l in sys.stdin:
    l=l.strip()
    if not l: continue
    p,s,t=l.split(' ',2); t=t.replace('File:','').strip()
    if t in inv: k=inv[t]
    else: k=f'{len(m):04d}.jpg'; m[k]=t; inv[t]=k
    if os.path.exists(W+'img/'+k): continue
    f=t.replace(' ','_'); f=f[0].upper()+f[1:]; h=hashlib.md5(f.encode()).hexdigest(); q=u.quote(f); drop.add(k)
    new.append(json.dumps(dict(k='img',u=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{s}px-{q}',f=k,p=float(p))))
keep=[]
for l in raw:
    j=json.loads(l)
    if j['k']=='img' and j['f'] in drop: continue
    keep.append(l)
open(W+'data/jobs.tmp','w').write('\n'.join(keep+new)+'\n'); os.replace(W+'data/jobs.tmp',W+'data/jobs.txt'); json.dump(m,open(M,'w'),ensure_ascii=False,indent=0); print('queued',len(new),'pictures; jobs',len(keep)+len(new))
