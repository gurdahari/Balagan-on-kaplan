import sys, pickle, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters')
import rig as K, avatar_lod as L, build_avatars as BA
for a in sys.argv[1:]:
    S=pickle.load(open(f'surf/{a}.pkl','rb')); m=S['m']; f=m['lab']==m['face']; c=m['v'][m['tri']].mean(1); hd=m['rig'].wp[K.BI['head']]
    tri=np.where((S['kt']!='D')&~m['drop'])[0]; nk=np.zeros(len(f)); nk[tri]=L.bare(m['v'],m['tri'][tri],m['rig'],BA.card_info(m,tri)); up=c[:,1]>hd[1]-.01
    print(a,'hair cards kept',(S['keep']&S['two']&(S['kt']=='R')).sum(),'R body',(S['keep']&~S['two']&(S['kt']=='R')).sum(),'face tris',f.sum(),'up',(f&up).sum(),'hidden',(f&up&(S['ratio']<.1)).sum(),'naked',(f&up&(S['ratio']<.1)&(nk>.12)).sum(),'max y face',m['v'][m['tri'][f]][...,1].max(),'joint',hd[1], 'top of all', m['v'][m['tri'][S['keep']]][...,1].max())
