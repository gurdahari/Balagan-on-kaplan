"""notes/*.py (compact notes per house) -> tools/facades/survey/<street>.json. Position, id, municipal facts and street fronts are filled in from the municipal layers."""
import sys, os, json, glob, collections, urllib.parse as up
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fronts import BY, fronts
OUT='/home/user/balagan/tools/facades/survey/'; W='/tmp/claude-0/s/565722510795/scratchpad/survey/'
OKB={'solid','rail','bars','glass','closed','none','curved','auto','stone',None}; OKG={'shops','pilotis','lobby','garden','blank','arcade',None}; ERA={'eclectic','international','b50','b70','b90','new','tower','stone','public','office','office_new','shed','army',None}; FIN={'plaster','spritz','stone','tiles','concrete','metal',None}
EN={'קפלן אליעזר':'Kaplan','אבן גבירול':'Ibn Gabirol','רוטשילד':'Rothschild','דיזנגוף':'Dizengoff','תרס"ט':'Tarsat','בן ציון':'Ben Zion','הוברמן':'Huberman','מרמורק':'Marmorek','לסקוב חיים':'Laskov','אחד העם':"Ahad Ha'am",'הבימה':'Habima Square','החשמונאים':'HaHashmonaim','מזא"ה':'Mazeh','נחמני':'Nahmani','בלפור':'Balfour',"מלצ'ט":'Melchett','קרליבך':'Carlebach','הארבעה':"HaArba'a",'בגין מנחם':'Begin Road',"דה וינצ'י לאונרדו":'Leonardo da Vinci','שפרינצק':'Shprinzak','חיסין':'Chissin','יהודה הלוי':'Yehuda HaLevi','שינקין מנחם':'Sheinkin',"המלך ג'ורג'":'King George','דובנוב':'Dubnov','פריש דניאל':'Daniel Frisch','שאול המלך':'Shaul HaMelech','ח"ן':'Chen','לוין שמריהו':'Shmaryahu Levin','כרמיה':'Cremieux','בר אילן':'Bar Ilan','ביל"ו':'Bilu','אנגל':'Engel','המגיד':'HaMagid','לונץ':'Lunz',"ברדיצ'בסקי":'Berdyczewski','טוסקניני':'Toscanini','יוסף אליהו':'Yosef Eliyahu','רוזנבאום':'Rosenbaum','האלקושי':'HaAlkoshi','הנביאים':"HaNevi'im",'פולד ברכה':'Bracha Fuld',"איתמר בן אב\"י":'Itamar Ben-Avi','הפטמן':'Heftman','לינקולן':'Lincoln','ורבורג':'Warburg','חיות פרץ':'Peretz Hayut','מיכ"ל':'Michal','לב אברהם':'Lev Avraham','גולדברג':'Goldberg','פינסקר':'Pinsker','בוגרשוב':'Bograshov','צינה דיזנגוף':'Zina Dizengoff Square','זמנהוף':'Zamenhof','ריינס':'Reines','בן עמי':'Ben Ami','נצח ישראל':'Netzah Israel','השופטים':'HaShoftim','שפירא צבי הרמן':'Zvi Shapira','צייטלין':'Zeitlin','מאנה':'Manne','אימבר':'Imber','יבנה':'Yavne','מונטיפיורי':'Montefiore','גליקסון':'Glickson','טיומקין':'Tiomkin','לילינבלום':'Lilienblum','פייבל':'Feivel','יהודית':'Yehudit','סעדיה גאון':"Sa'adia Gaon",'ילין מור נתן':'Natan Yellin-Mor','המסגר':'HaMasger','שדה יצחק':'Yitzhak Sadeh','גבעון':"Giv'on",'דוד המלך':'David HaMelech','ויצמן':'Weizmann'}
import re
ren=lambda s: EN.get(s) or next((e for h,e in EN.items() if h==s.strip()),None)
url=lambda t: 'https://commons.wikimedia.org/wiki/File:'+up.quote(t.replace(' ','_'),safe="(),!*'")
REC=collections.OrderedDict(); ERR=[]; WARN=[]
def R(file,id,addr=None,**k):
    at=k.pop('at',None)
    if id is None and at:
        r=collections.OrderedDict(at=list(at),id=None,addr=addr)
        if k.get('name'): r['name']=k.pop('name')
        if k.get('year'): r['year']=k.pop('year')
        finish(file,id,r,k,None); return
    b=BY.get(id)
    if not b: ERR.append(f'{id} {addr}: no such building'); return
    c=b['g'].representative_point(); ad=collections.OrderedDict()
    for s,n,d,*_ in sorted(b['addr'],key=lambda a:(a[2]>3,a[1] or 0)): ad.setdefault(s,[]).append(n)
    r=collections.OrderedDict(at=[round(c.x,1),round(c.y,1)],id=id,addr=addr or '; '.join(f"{ren(s) or s} {n[0]}" for s,n in ad.items()),addr_he='; '.join(f"{s} {','.join(str(x) for x in sorted(set(n)))}" for s,n in ad.items()))
    if k.get('name') or b['nm']: r['name']=k.pop('name',None) or b['nm']
    k.pop('name',None)
    y=k.pop('year',None) or (b['year'] if b['year'] and b['year']>1900 else None)
    if y: r['year']=y
    finish(file,id,r,k,b)
def finish(file,id,r,k,b):
    for q in ('style','era','finish','wall','wall2','trim','renovated','added','balcony','balconyColumns','railing','ground','shutters','door','crown','floors_visible'):
        if q in k:
            v=k.pop(q); r[q]=list(v) if isinstance(v,tuple) else v
    fr=k.pop('fronts',{}) or {}; E=[]
    if b: r['floors_city']=b['f']
    for f in (fronts(b) if b else [dict(street=t,en=t,**{q:v for q,v in d.items() if q in('bearing','length','setback')}) for t,d in fr.items()]):
        en=ren(f['street']) or f['en'] or f['street']; e=collections.OrderedDict(street=en,bearing=f.get('bearing'),length=f.get('length'),setback=f.get('setback')); q=next((v for s,v in fr.items() if s.lower() in en.lower()),None)
        if q is not None and not any(x['street']==en and 'bays' in x for x in E):
            if isinstance(q,dict): e.update(q)
            else: e['bays']=q
        E.append(e)
    if E: r['edges']=E
    for s in fr:
        if not any(s.lower() in e['street'].lower() for e in E): E.append({'street':s,'bearing':None,**(fr[s] if isinstance(fr[s],dict) else {'bays':fr[s]})}); r['edges']=E; WARN.append(f"{id} {r['addr']}: front {s} is not a street front of the municipal data")
    for q in ('roofline','materials','colour_accents','distinct','notes','certain'):
        if k.get(q): r[q]=k.pop(q)
    src=k.pop('src',[]); r['sources']=[url(t) for t in src]; r['basis']=k.pop('basis','photo' if src else 'knowledge'); r['sure']=k.pop('sure',r['basis']=='photo')
    if k: ERR.append(f'{id}: unknown keys {list(k)}')
    if r.get('balcony') not in OKB or r.get('ground') not in OKG or r.get('era') not in ERA or r.get('finish') not in FIN: ERR.append(f"{id} {r['addr']}: bad word {r.get('balcony')},{r.get('ground')},{r.get('era')},{r.get('finish')}")
    for q in ('wall','wall2','trim'):
        if q in r and r[q] and (len(r[q])!=3 or not all(0<=v<=255 for v in r[q])): ERR.append(f'{id}: colour {q}')
    for f0,l in REC.items():
        for j,x in enumerate(l):
            if id is None or x['id']!=id: continue
            rank=lambda v:{'photo':2,'aerial':0}.get(v['basis'],1)
            if rank(x)==rank(r): ERR.append(f"{id} {r['addr']}: twice"); return
            hi,lo=(r,x) if rank(r)>rank(x) else (x,r); certain=lo.get('certain') or []
            m=collections.OrderedDict(hi)
            for q in ('roofline','year','added','ground','floors_visible'):          # proven facts of the aerial photo stay when the street photo says nothing
                if q not in m and lo.get(q) is not None and (q in certain or q in('year','roofline')): m[q]=lo[q]
            if lo.get('notes') and lo['notes'] not in (m.get('notes') or ''): m['notes']='; '.join(t for t in (m.get('notes'),'from the air: '+lo['notes']) if t)
            del l[j]; (REC[f0] if hi is x else REC.setdefault(file,[])).append(m); return
    REC.setdefault(file,[]).append(r)
def A(file,id,addr=None,**k):
    """record read from the official aerial photo of 2026 and the municipal facts: no facade photo, so sure is false and `certain` names the fields that are proven"""
    k.setdefault('basis','aerial'); k.setdefault('sure',False); R(file,id,addr,**k)
if __name__=='__main__':
    for f in sorted(glob.glob(W+'notes/*.py')): exec(compile(open(f).read(),f,'exec'),dict(R=R,A=A))
    os.makedirs(OUT,exist_ok=True)
    for f,l in REC.items():
        t='[\n'+',\n'.join(json.dumps(r,ensure_ascii=False) for r in l)+'\n]\n'; json.loads(t); open(OUT+f+'.json','w').write(t)
    n=collections.Counter((f,r['basis']) for f,l in REC.items() for r in l); print({f:len(l) for f,l in REC.items()}); print(dict(collections.Counter(r['basis'] for l in REC.values() for r in l)),'total',sum(len(l) for l in REC.values()))
    for e in WARN: print('note',e)
    for e in ERR: print('!!',e)
