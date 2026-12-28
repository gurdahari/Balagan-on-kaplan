"""permits.py id [id..] : building permits (layer 499) that overlap a building"""
import sys, json, pickle
sys.path.insert(0,'/home/user/balagan/tools/map')
import gis
from shapely import STRtree
W='/tmp/claude-0/s/565722510795/scratchpad/survey/data/'
import os
if not os.path.exists(W+'permits.pkl'):
    P=gis.layer(499); pickle.dump(P,open(W+'permits.pkl','wb'))
P=pickle.load(open(W+'permits.pkl','rb')); B,_=pickle.load(open(W+'index.pkl','rb')); by={b['id']:b for b in B}; T=STRtree([p['g'] for p in P])
if len(sys.argv)==1:
    print(len(P)); print({k:v for k,v in P[0].items() if k!='g'}); print({k:v for k,v in P[7].items() if k!='g'}); sys.exit()
for i in sys.argv[1:]:
    b=by[int(i)]; print('##',i,[f'{a[0]} {a[1]}' for a in b['addr']][:4])
    for j in T.query(b['g'],predicate='intersects'):
        p=P[int(j)]; k=p['g'].intersection(b['g']).area/b['g'].area
        if k>.4: print('  ',round(k,2),p.get('sug_bakasha'),'|',p.get('matzav_bniya'),'|',(p.get('tochen_bakasha') or '')[:330].replace('\n',' '))
