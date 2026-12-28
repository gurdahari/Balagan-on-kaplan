import sys, pickle, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters')
import rig as K, avatar_lod as L, build_avatars as BA
for a in sys.argv[1:]:
    S=pickle.load(open(f'surf/{a}.pkl','rb')); m=S['m']; kt=S['kt']; two=S['two']; q=BA.LEVELS['crowd'][2]; k=BA.pick(S,*q['pick']); t=np.where((k&~two&(kt!='E')&~S['cut'])|S['cap'])[0]; c=L.parts(m['tri'][t],S['weld']); n=np.bincount(c); area=np.bincount(c,S['share'][t]); g=L.budgets(n,area,q['target'],10)
    P=m['v'][m['tri'][t]]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    print(a, 'cards',(k&two).sum()); [print('  piece',i,'kind',''.join(sorted(set(kt[t][c==i]))),'tris',n[i],'share',round(area[i],3),'area',round(ar[c==i].sum(),3),'goal',g[i],'y',P[c==i][...,1].min().round(2),P[c==i][...,1].max().round(2)) for i in np.argsort(-area)[:14]]
