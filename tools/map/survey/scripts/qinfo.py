"""queue metadata jobs (50 titles per call) for photos that look like buildings or streets and are near or on our streets"""
import json,re,os,sys,math
D='/tmp/claude-0/s/565722510795/scratchpad/survey/data/'
tree=json.load(open(D+'tree.json')); geo=json.load(open(D+'geo.json')); info=json.load(open(D+'info.json')) if os.path.exists(D+'info.json') else {}
BAD=re.compile(r"demonstr|protest|bring them|Kol Israel|GLAM|Remembrance|הפגנ|interview|Orchestra|concert|אולפן|איפור|sticker|menu|food|salad|cake|bread|wine|graffiti|Iron Swords|hostage|Bibas|Hadani|Purim|marathon|plaque|לוחית|שלט זיכרון|sculpture|statue|פסל|Weizmann Institute|\.ogv|\.webm|\.ogg|\.pdf|\.svg|\.tif|Airbus|Arkia|Ford|Harley|T-shirt|She Codes|Hackathon|Prime Minister|Herzog|Netanyahu|Gay|Pride|גאווה|street sign|Street sign|vigil|Fire and Water|אש ומים|fountain|teddy|Slutwalk|IPhO|Flower People|Ukraine|Empty Beds|yellow chairs|Danny Gidi|musical|dog|goose|bench|FL\d{6}|Dan \d{3,5},|Mapillary|Kidnap|חטופ|מחאה|street art|mural|קיר|Tamuz|stencil|poster|bicycle|scooter|Interior|Memorial|memorial|Fullmoon|mosaic",re.I)
used=set()
for l in open(D+'jobs.txt'):
    if '"info"' in l:
        j=json.loads(l); used|=set(j.get('t',[]) if j['k']=='info' else [])
def want(f): return f not in info and f not in used and not BAD.search(f) and re.search(r'\.(jpe?g|png)$',f,re.I)
KX=math.cos(math.radians(32.0728))*111319.49; KY=110902.0
def inbox(f):
    g=geo.get(f)
    if not g: return True
    x,y=(g[1]-34.7862)*KX,(g[0]-32.0728)*KY; return -1240<x<1080 and -950<y<1100
pat=re.compile(sys.argv[2] if len(sys.argv)>2 else '.'); p=int(sys.argv[1]); T=[]
for c,v in tree.items():
    if pat.search(c):
        for f in v['files']:
            if want(f) and inbox(f) and f not in T: T.append(f)
if len(sys.argv)>3 and sys.argv[3]=='geo': T+=[f for f in geo if want(f) and inbox(f) and f not in T]
with open(D+'jobs.txt','a') as J:
    for i in range(0,len(T),50): J.write(json.dumps(dict(k='info',t=T[i:i+50],p=p),ensure_ascii=False)+'\n')
print(len(T),'titles in',math.ceil(len(T)/50),'calls')
