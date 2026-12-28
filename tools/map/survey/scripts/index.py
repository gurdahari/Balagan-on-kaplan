"""footprint <-> address index for the survey (scratch only)"""
import sys, json, pickle, collections, math
sys.path.insert(0,'/home/user/balagan/tools/map')
import gis, shapely
from geo import proj
from shapely.geometry import Point, box
from shapely import STRtree
W='/tmp/claude-0/s/565722510795/scratchpad/survey/data/'
B=[]
for b in gis.layer(513):
    if b['g'].area<20: continue
    B.append(dict(id=b['id_binyan'],g=b['g'],t=b['t_sug_mivne'],f=b['ms_komot'],nm=(b['shem_mivne'] or '').strip(),pil=b['t_amudim'],year=b['year'],dsm=b['dsm_max'],simplex=b['gova_simplex_2019'],addr=[],pres=None))
tr=STRtree([b['g'] for b in B])
A=[]
for a in gis.layer(527):
    A.append((a['g'].x,a['g'].y,(a['t_rechov'] or '').strip(),a['ms_bayit'],a['ms_zavit'],(a['t_rechov_eng'] or '').strip()))
miss=0
for x,y,s,n,z,e in A:
    p=Point(x,y); j=list(tr.query(p,predicate='within')); d=0
    if not j:
        k=int(tr.nearest(p)); d=B[k]['g'].distance(p); j=[k] if d<18 else []
    if not j: miss+=1; continue
    j=max(j,key=lambda i:B[i]['g'].area); B[j]['addr'].append((s,n,round(d,1),round(x,1),round(y,1),z,e))
P=gis.layer(682)
for p in P:
    for j in tr.query(p['g']):
        if B[j]['g'].intersection(p['g']).area>.5*min(p['g'].area,B[j]['g'].area): B[j]['pres']=(p['t_hatraa'],(p['ktovot'] or '').strip(),(p['shem_mivne'] or '').strip())
pickle.dump((B,A),open(W+'index.pkl','wb'))
print('buildings',len(B),'addresses',len(A),'unmatched',miss,'with address',sum(bool(b['addr']) for b in B),'preserved',sum(bool(b['pres']) for b in B))
print(collections.Counter(type(b['f']).__name__ for b in B))
