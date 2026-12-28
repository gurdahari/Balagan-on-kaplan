"""Polite Commons queue. One request at a time, >=3.3 s apart over everything. Two lanes (api, img): when one lane is told to wait, the other goes on.
Jobs: data/jobs.txt, one JSON per line (append only). Results: data/tree.json, data/info.json, img/."""
import os, json, time, sys, re, html, hashlib, urllib.request, urllib.parse, urllib.error
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'; D=W+'data/'; C=D+'api/'; J=D+'jobs.txt'
for d in (C,W+'img'): os.makedirs(d,exist_ok=True)
open(J,'a').close(); UA={'User-Agent':'map-reference-tool/1.0','Accept-Encoding':'identity'}; GAP=3.3
def log(*a): print(time.strftime('%H:%M:%S'),*a,file=sys.stderr,flush=True)
def load(f,d): return json.load(open(D+f)) if os.path.exists(D+f) else d
def save(f,o): json.dump(o,open(D+f+'.tmp','w'),ensure_ascii=False); os.replace(D+f+'.tmp',D+f)
tree=load('tree.json',{}); info=load('info.json',{}); geo=load('geo.json',{}); done=set(load('done.json',[]))
def strip(s): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',str(s or '')))).strip()
def U(**k): return 'https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(sorted(dict(k,format='json',formatversion=2).items()))
def facts(p):
    ii=(p.get('imageinfo') or [{}])[0]; m=ii.get('extmetadata') or {}; g=lambda k: strip((m.get(k) or {}).get('value'))
    return dict(url=ii.get('url'),thumb=ii.get('thumburl'),w=ii.get('width'),h=ii.get('height'),desc=g('ImageDescription')[:700],date=g('DateTimeOriginal')[:40],lic=g('LicenseShortName'),lat=g('GPSLatitude'),lon=g('GPSLongitude'),cats=g('Categories')[:900],page=ii.get('descriptionurl'))
II=dict(prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='ImageDescription|DateTimeOriginal|LicenseShortName|GPSLatitude|GPSLongitude|Categories',iiurlwidth=960)
def take(j):
    n=0
    for p in j.get('query',{}).get('pages',[]):
        if p.get('imageinfo'): info[p['title']]=facts(p); n+=1
    return n
def g_info(T):
    T=[t for t in dict.fromkeys(T) if t not in info]
    for i in range(0,len(T),50):
        c={}
        while True:
            j=yield U(action='query',titles='|'.join(T[i:i+50]),**II,**c); take(j)
            if 'continue' not in j: break
            c={k:v for k,v in j['continue'].items() if k!='continue'}
        save('info.json',info); log('info',len(info))
def g_cat(c,depth=0,skip='',inf=False):
    c=c.replace('Category:','')
    if c not in tree:
        out=[]; k={}
        while True:
            j=yield U(action='query',list='categorymembers',cmtitle='Category:'+c,cmtype='file|subcat',cmlimit=500,**k); out+=[m['title'] for m in j.get('query',{}).get('categorymembers',[])]
            if 'continue' not in j: break
            k={'cmcontinue':j['continue']['cmcontinue']}
        tree[c]=dict(sub=[t[9:] for t in out if t.startswith('Category:')],files=[t for t in out if t.startswith('File:')]); save('tree.json',tree); log('cat',c,len(tree[c]['sub']),'subcats',len(tree[c]['files']),'files')
    if inf: yield from g_info(tree[c]['files'])
    if depth>0:
        for s in list(tree[c]['sub']):
            if skip and re.search(skip,s): continue
            yield from g_cat(s,depth-1,skip,inf)
def g_search(q,ns=6,n=500,inf=False):
    j=yield U(action='query',list='search',srsearch=q,srnamespace=ns,srlimit=n,srinfo='totalhits',srprop=''); r=j.get('query',{}).get('search',[]); key=f'search{ns}:'+q
    tree[key]=dict(sub=[m['title'][9:] for m in r if m['title'].startswith('Category:')],files=[m['title'] for m in r if m['title'].startswith('File:')]); save('tree.json',tree); log(key,len(r),'of',j.get('query',{}).get('searchinfo'))
    if inf: yield from g_info(tree[key]['files'])
def g_geo(lat,lon,r,inf=False):
    j=yield U(action='query',list='geosearch',gscoord=f'{lat}|{lon}',gsradius=r,gslimit=500,gsnamespace=6); L=j.get('query',{}).get('geosearch',[])
    for m in L: geo[m['title']]=[m['lat'],m['lon']]
    save('geo.json',geo); log('geo',lat,lon,r,len(L),'total',len(geo),'far',max([m['dist'] for m in L] or [0]))
    if inf: yield from g_info([m['title'] for m in L])
def g_par(T):
    j=yield U(action='query',titles='|'.join(T),prop='categories',cllimit=500)
    for p in j.get('query',{}).get('pages',[]): tree['parents:'+p['title'][9:]]=dict(sub=[c['title'][9:] for c in p.get('categories',[])],files=[]); log('parents',p['title'],[c['title'][9:] for c in p.get('categories',[])],'missing' if p.get('missing') else '')
    save('tree.json',tree)
def g_img(u,f):
    p=W+'img/'+f
    if not os.path.exists(p):
        b=yield u
        open(p,'wb').write(b); log('img',f,len(b))
def start(j):
    k=j['k']
    if k=='cat': return g_cat(j['c'],j.get('depth',0),j.get('skip',''),j.get('info',False))
    if k=='info': return g_info(j['t'])
    if k=='search': return g_search(j['q'],j.get('ns',6),j.get('n',500),j.get('info',False))
    if k=='geo': return g_geo(j['lat'],j['lon'],j['r'],j.get('info',False))
    if k=='par': return g_par(j['t'])
    if k=='img': return g_img(j['u'],j['f'])
OTHER='/tmp/claude-0/s/565722510795/scratchpad/lm_habima/tmp/fetch.log'; STOP=D+'STOP'; MAXPIC=150
def other_busy(now):
    """True when the Habima helper has a request running, had one less than 3.3 s ago or will have one within 4 s"""
    try:
        for p in os.listdir('/proc'):
            if p.isdigit():
                try: c=open(f'/proc/{p}/cmdline','rb').read()
                except OSError: continue
                if c.startswith(b'curl') and b'wikimedia' in c: return True
        if not any(b'fetchq.py' in open(f'/proc/{p}/cmdline','rb').read() for p in os.listdir('/proc') if p.isdigit() and os.path.exists(f'/proc/{p}/cmdline')): return False
        L=open(OTHER,encoding='utf8').read().strip().split('\n')[-14:]; day=time.strftime('%Y-%m-%d '); nx={}
        for l in L:
            m=re.match(r'(\d\d:\d\d:\d\d) (\S+) .*?next in (\d+)s (api\|)?',l)
            if m: t=time.mktime(time.strptime(day+m.group(1),'%Y-%m-%d %H:%M:%S')); nx['api' if m.group(4) else 'img']=(t,t+int(m.group(3)))
        return any(now-a<3.3 or -1<b-now<4 for a,b in nx.values())
    except Exception as e: log('other?',repr(e)[:100]); return False
lane=lambda j: 'img' if j['k']=='img' else 'api'
st={'api':[0,0],'img':[0,0]}; lastlog=0.; nb={'api':0.,'img':0.}; act={}; last=0.; lapi=0.; bad={'api':0,'img':0}; idle=time.time()
def step(l,val):
    """advance a job; answers already on disk do not cost a request"""
    G=act[l]['g']
    while True:
        try: u=G.send(val)
        except StopIteration: act.pop(l); done.add(l); save('done.json',sorted(done)); return
        except Exception as e: log('FAIL',l[:120],repr(e)[:200]); act.pop(l); done.add(l); save('done.json',sorted(done)); return
        f=C+hashlib.md5(u.encode()).hexdigest()+'.json'
        if 'api.php' in u and os.path.exists(f): val=json.load(open(f)); continue
        act[l]['u']=u; return
ref=0; pause=0.; mins=[]
try: _s=json.load(open(D+'state.json')); ref=_s['ref']; pause=_s['pause']; last=_s['last']      # a restart must not shorten the waiting time
except Exception: pass
while True:
    if os.path.exists(STOP): log('STOP file: no more requests'); break
    L=[l.strip() for l in open(J) if l.strip()]; L=[l for l in dict.fromkeys(L) if l not in done]
    if len([f for f in os.listdir(W+'img') if f[:4].isdigit()])>=MAXPIC: L=[l for l in L if '"img"' not in l]
    if not L:
        if time.time()-idle>3000: break
        time.sleep(2); continue
    idle=time.time(); jobs=[]
    for l in L:
        try: jobs.append((json.loads(l).get('p',5),l,json.loads(l)))
        except Exception as e: log('bad job',l[:100]); done.add(l)
    jobs.sort(key=lambda t:(t[0],L.index(t[1]))); now=time.time(); pick=None; mins=[t for t in mins if int(t//60)==int(now//60)]
    if now<pause: time.sleep(min(2.,pause-now)); continue
    for p,l,j in jobs:
        w=lane(j)
        if nb[w]>now: continue
        if w=='api' and (len(mins)>=3 or now%60<.7 or (p>=.04 and jobs[0][0]<.9 and lane(jobs[0][2])=='img')): continue   # pictures first while there are any          # the API gives this line three answers per clock minute: do not ask for a fourth
        pick=(l,j); break
    if not pick: time.sleep(.6); continue
    l,j=pick; w=lane(j)
    if l not in act: act[l]=dict(g=start(j)); step(l,None)
    if l not in act: continue
    d=time.time()-last
    if d<GAP: time.sleep(GAP-d)
    if other_busy(time.time()): time.sleep(1.1); continue
    u=act[l]['u']; code=0; ra=None; b=b''; why=''
    try: b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read(); code=200
    except urllib.error.HTTPError as e:
        code=e.code; ra=e.headers.get('retry-after'); t_=e.read().decode('utf8','replace'); open(D+'refusal_'+w+'.txt','w').write(time.ctime()+'\n'+str(e.headers)+'\n'+t_); m_=re.search(r'<p>(.{0,200})',t_,re.S) or re.search(r'(.{0,200})',t_,re.S); why=re.sub(r'\s+',' ',m_.group(1))[:160]
    except Exception as e: code=-1; log('net',repr(e)[:100])
    last=time.time(); open(D+'req.log','a').write(f"{time.strftime('%H:%M:%S')} {w} {code} ra={ra} b={len(b)}\n")
    if w=='api': mins.append(last)
    if code==403 or re.search(r'\b(blocked|banned|forbidden|stop)\b',why,re.I): open(STOP,'w').write(f'{time.ctime()} {code} {why} {u}'); log('SERVER SAYS STOP',code,why); break
    if code==200: st[w][0]+=1; ref=0; nb['img']=max(nb['img'],last+(12. if w=='img' else 3.3))
    if code==200 and w=='api':
        r=json.loads(b)
        if 'error' in r:
            log('api error',r['error'].get('code')); act[l]['n']=act[l].get('n',0)+1
            if 'busy' in r['error'].get('code','') and act[l]['n']<8: nb['api']=last+25; continue
        else: json.dump(r,open(C+hashlib.md5(u.encode()).hexdigest()+'.json','w'),ensure_ascii=False)
        step(l,r)
    elif code==200: step(l,b)
    elif code in (404,400): log('http',code,u[:140]); act.pop(l,None); done.add(l); save('done.json',sorted(done))
    else:
        ref+=1; st[w][1]+=1;  t=float(ra) if (ra or '').isdigit() else 30.; nb[w]=last+t+.5
        if ref>=2: pause=last+max(t if w=='img' else 0,30. if ref==2 else 60.)
        if time.time()-lastlog>120 or ref in(3,8): log('refused',w,code,'retry-after',ra,'in a row',ref,'ok/refused',st,why[:60]); lastlog=time.time()
    json.dump(dict(ref=ref,pause=pause,last=last),open(D+'state.json','w'))
log('worker ends')
