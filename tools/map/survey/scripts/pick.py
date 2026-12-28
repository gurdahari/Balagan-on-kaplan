"""pick.py <prio> <size> : reads titles (one per line, without File:) from stdin, queues image downloads; keeps data/imgmap.json (short name -> title)"""
import sys,json,hashlib,urllib.parse as u,os,re
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'; M=W+'data/imgmap.json'; m=json.load(open(M)) if os.path.exists(M) else {}
inv={v:k for k,v in m.items()}; p=int(sys.argv[1]); s=int(sys.argv[2]) if len(sys.argv)>2 else 960; n=0
with open(W+'data/jobs.txt','a') as J:
    for t in sys.stdin:
        t=t.strip().replace('File:','')
        if not t or t in inv: continue
        f=t.replace(' ','_'); f=f[0].upper()+f[1:]; h=hashlib.md5(f.encode()).hexdigest(); q=u.quote(f,safe="()!,'*~")
        q=u.quote(f); ext=f.rsplit('.',1)[-1].lower()
        if ext not in('jpg','jpeg','png'): continue
        k=f'{len(m):04d}.jpg'; m[k]=t; inv[t]=k; n+=1
        J.write(json.dumps(dict(k='img',u=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{s}px-{q}',f=k,p=p))+'\n')
json.dump(m,open(M,'w'),ensure_ascii=False,indent=0); print('queued',n,'total',len(m))
