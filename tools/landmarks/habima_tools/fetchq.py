"""background queue for reference photos: one request at a time, own adaptive spacing per host (doubles on 429). Lines: outname|width|File name   or  api|out.json|url"""
import sys,time,subprocess,os,hashlib,urllib.parse as up
Q='tmp/queue.txt'; LOG='tmp/fetch.log'; UA='map-reference-tool/1.0'; done=set(); gap={'api':60.,'img':14.}; nxt={'api':time.time()+45,'img':0.}; end=time.time()+float(sys.argv[1])
def url(name,w):
    n=name.replace(' ','_'); h=hashlib.md5(n.encode()).hexdigest(); q=up.quote(n,safe="(),!*':;@"); return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}'
while time.time()<end:
    L=[l.strip() for l in open(Q) if l.strip()] if os.path.exists(Q) else []; todo=[l for l in L if l not in done and not os.path.exists('ref/'+l.split('|')[0]) and not os.path.exists('tmp/'+l.split('|')[1])]
    todo=[l for l in todo if nxt['api' if l.startswith('api|') else 'img']<=time.time()]
    if not todo: time.sleep(2); continue
    l=todo[0]; a=l.split('|',2); h='api' if a[0]=='api' else 'img'
    if h=='api': u=a[2]; o='tmp/'+a[1]
    else: u=url(a[2],a[1]); o='ref/'+a[0]
    r=subprocess.run(['curl','-sS','-L','-m','45','-A',UA,'-w','%{http_code} %{header_json}','-o','tmp/part',u],capture_output=True,text=True); c=r.stdout[:3]
    ra=''
    try:
        import json; H=json.loads(r.stdout[4:]); ra=(H.get('retry-after') or [''])[0]
    except Exception: pass
    if c=='200': os.replace('tmp/part',o); gap[h]=max(5.,gap[h]*.75)
    elif c in('404','400','403'): done.add(l)
    else: gap[h]=min(150.,max(gap[h]*1.6,float(ra) if ra.isdigit() else 0))
    nxt[h]=time.time()+gap[h]; open(LOG,'a').write(f'{time.strftime("%H:%M:%S")} {c} retry-after {ra} next in {gap[h]:.0f}s {l[:110]}\n'); time.sleep(4)
