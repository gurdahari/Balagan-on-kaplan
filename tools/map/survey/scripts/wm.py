"""Polite Wikimedia Commons client: one request at a time (file lock), >=3.2 s apart, disk cache; after 'too many requests' wait as long as the server says (at least), a full extra minute from the second refusal on."""
import sys, os, json, time, fcntl, hashlib, urllib.request, urllib.parse, urllib.error
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'
C=W+'data/api/'; os.makedirs(C,exist_ok=True)
UA={'User-Agent':'map-reference-tool/1.0','Accept-Encoding':'identity'}
GAP=3.3
def log(*a): print(time.strftime('%H:%M:%S'),*a,file=sys.stderr,flush=True)
def fetch(url,tries=12):
    L=open(W+'data/.lock','a+'); fcntl.flock(L,fcntl.LOCK_EX)
    try:
        for i in range(tries):
            L.seek(0); s=L.read().strip(); last=float(s) if s else 0; d=time.time()-last
            if d<GAP: time.sleep(GAP-d)
            ra=None
            try:
                r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60); b=r.read(); ok=1
            except urllib.error.HTTPError as e:
                ok=0; code=e.code; ra=e.headers.get('retry-after')
            except Exception as e:
                ok=0; code=str(e)[:80]
            L.seek(0); L.truncate(); L.write(str(time.time())); L.flush()
            if ok: return b
            log('http',code,'retry-after',ra,url[:120])
            if code in (404,400,403): raise RuntimeError(f'http {code}')
            time.sleep(float(ra or 30)+1+(60 if i>0 else 0))
        raise RuntimeError('gave up')
    finally: fcntl.flock(L,fcntl.LOCK_UN); L.close()
def key(k):
    k=dict(k,format='json',formatversion=2); u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(sorted(k.items())); return u,C+hashlib.md5(u.encode()).hexdigest()+'.json'
def api(**k):
    u,f=key(k)
    if os.path.exists(f): return json.load(open(f))
    j=json.loads(fetch(u))
    if 'error' in j: log('api error',j['error']); return j
    json.dump(j,open(f,'w'),ensure_ascii=False); return j
def members(cat,kind='file|subcat'):
    out=[]; c={}
    while True:
        j=api(action='query',list='categorymembers',cmtitle=cat if cat.startswith('Category:') else 'Category:'+cat,cmtype=kind,cmlimit=500,**c); out+=[m['title'] for m in j.get('query',{}).get('categorymembers',[])]
        if 'continue' not in j: return out
        c={'cmcontinue':j['continue']['cmcontinue']}
