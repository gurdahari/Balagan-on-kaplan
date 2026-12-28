"""photo titles -> address -> municipal building. Writes data/match.json {id: {addr, at, files:[...]}} and prints a compact table"""
import json, re, pickle, collections, sys, os, math
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'; D=W+'data/'
B,A=pickle.load(open(D+'index.pkl','rb'))
tree=json.load(open(D+'tree.json')); geo=json.load(open(D+'geo.json')); info=json.load(open(D+'info.json')) if os.path.exists(D+'info.json') else {}
S={'רוטשילד':['rothschild','rotschild','rothshild','rotchild','rothchild','rothschildboulevard','רוטשילד','roths'],'אחד העם':['ahad ha.?am','ehad ha.?am','one ha.?am','ehadhaam','ahad haam','ehadhaam','אחד העם'],'דיזנגוף':['dizengoff','dizengof','dizingof','dizingoff','דיזנגוף','דיזינגוף'],'אבן גבירול':['ibn gabirol','ibn gvirol','אבן גבירול'],'קפלן אליעזר':['kaplan','קפלן'],
'מזא"ה':['mazeh','maze','mazze','מזא.?.?ה'],'בלפור':['balfour','balfur','בלפור'],'נחמני':['nahmani','nachmani','נחמני'],'שינקין מנחם':['sheinkin','shenkin','shenkin','שינקין'],"המלך ג'ורג'":['king george','hamelekh george','melech george',"המלך ג.?ורג","קינג ג.?ורג"],'מלצ\'ט':['melchett','melchet','מלצ.?ט'],'החשמונאים':['hahashmonaim','hashmonaim','החשמונאים'],
'מרמורק':['marmorek','מרמורק'],'קרליבך':['carlebach','karlibach','קרליבך'],'הארבעה':["ha.?arba.?a",'הארבעה'],'בגין מנחם':['begin','בגין'],'דה וינצ\'י לאונרדו':['leonardo','da vinci','לאונרדו'],'יהודה הלוי':['yehuda ha.?levi','yehuda halevy','יהודה הלוי'],'אנגל':['engel','אנגל'],'תרס"ט':['tarsat','תרס.?ט'],'בן ציון':['ben.?zion','ben.?tsiyon','בן ציון'],
'פינסקר':['pinsker','פינסקר'],'בוגרשוב':['bograshov','bugrashov','bugrashov','בוגרשוב'],'ביל"ו':['bilu','ביל.?ו'],'נחלת בנימין':['nahalat binyamin','נחלת בנימין'],'יבנה':['yavne','יבנה'],'מונטיפיורי':['montefiore','מונטיפיורי'],'אלנבי':['allenby','אלנבי'],'נצח ישראל':['netsach israel','netzah israel','נצח ישראל'],'שלמה המלך':['shlomo ha.?melech','שלמה המלך'],
'פרישמן':['frishman','פרישמן'],'גורדון יהודה ליב':['gordon','גורדון'],'חיסין':['chissin','hissin','חיסין'],'דוד המלך':['david hamelech','דוד המלך'],'שאול המלך':['shaul hamelech','sha.?ul ha.?melech','שאול המלך'],'רש"י':['rashi','רש.?י'],'הנביאים':['ha.?nevi.?im','haneviim','הנביאים'],'זמנהוף':['zamenhof','zamenhoff','זמנהוף'],'יהודית':['yehudit','יהודית'],'שמריהו לוין':['shmaryahu levin'],
'בר כוכבא':['bar kochva','bar kokhba','בר כוכבא'],'הס':['hess','הס'],'גולדברג':['goldberg','גולדברג'],'פרוג':['frug','פרוג'],'ריינס':['reines','ריינס'],'ח"ן':['chen','hen'],'לינקולן':['lincoln','לינקולן'],'טשרניחובסקי':['tchernichovsky','טשרניחובסקי'],'ביאליק':['bialik','ביאליק'],'מלאכי':['malachi'],'שפרינצק':['shprintzak','שפרינצק'],'דובנוב':['dubnov','דובנוב'],'לסקוב חיים':['laskov','לסקוב'],'הוברמן':['huberman','הוברמן'],'אנטוקולסקי':['antokolsky'],'האחים מסלאויטה':['slavuta'],'מאפו':['mapu','מאפו'],'אידלסון':['idelson','אידלסון'],'רמב"ם':['rambam'],'ברדיצ\'בסקי':['berdichevsky','berdyczewski',"ברדיצ"],'כרמיה':['cremieux','crémieux','כרמיה'],'פייבל':['feivel','פייבל'],'ליליאן':['lilien'],'סמולנסקין':['smolenskin','סמולנסקין'],'בן גוריון':['ben gurion','ben.?gurion','בן גוריון'],'ארלוזורוב':['arlozorov','ארלוזורוב'],'בן יהודה':['ben yehuda','בן יהודה']}
adr=collections.defaultdict(list)
for b in B:
    for s,n,d,*_ in b['addr']:
        if n: adr[(s,int(n))].append((d,b))
def find(t):
    """address from a title or description"""
    q=re.sub(r'pikiwiki israel \d+|\d{5,} |5-?000-?\d+|3-5000-\d+|WLM ?\d+|(19|20)\d\d|\(\d+\)|SEG[- ]\d+|IMG[_ ]\d+',' ',t.lower(),flags=re.I); out=[]
    for he,al in S.items():
        for a in al:
            for m in re.finditer(a,q):
                r=q[m.end():m.end()+34]; l=q[max(0,m.start()-14):m.start()]
                x=re.match(r"(?:\s*(?:st\.?|street|str\.?|blvd\.?|boulevard|avenue|ave\.?|road|no\.?|,|'|\"|-|_|#|מס'?|מספר|bo?u?levard)\s*)*\s*(\d{1,3})(?!\d)",r)
                y=re.search(r"(?<!\d)(\d{1,3})\s*[,_ -]*\s*(?:sderot|sderoth|sd\.?|rehov|שד'?|שדרות|רחוב|רח')?\s*$",l)
                n=int(x.group(1)) if x else int(y.group(1)) if y else None
                if n and (he,n) in adr: out.append((he,n))
    return list(dict.fromkeys(out))
if __name__=='__main__':
    allf=set(geo)|{f for v in tree.values() for f in v['files']}|set(info); M={}; na=0
    catof=collections.defaultdict(list)
    for c,v in tree.items():
        for f in v['files']: catof[f].append(c)
    for f in allf:
        i=info.get(f,{}); a=find(f[5:]) or find(' '.join(c for c in catof[f] if not c.startswith('search'))) or find(i.get('desc','')[:200])
        for k in a[:2]:
            d,b=min(adr[k],key=lambda t:(t[0],-t[1]['g'].area)); c=b['g'].representative_point(); m=M.setdefault(str(b['id']),dict(addr=[],at=[round(c.x),round(c.y)],files=[],year=b['year'],f=b['f'])); s=f'{k[0]} {k[1]}'
            if s not in m['addr']: m['addr'].append(s)
            if f[5:] not in m['files']: m['files'].append(f[5:])
        na+=bool(a)
    json.dump(M,open(D+'match.json','w'),ensure_ascii=False,indent=0); print('files',len(allf),'with address',na,'buildings',len(M))
    for k,m in sorted(M.items(),key=lambda t:t[1]['addr'][0]): print(k,'/'.join(m['addr']),f"@{m['at'][0]},{m['at'][1]}",len(m['files']),end=' ; ')
