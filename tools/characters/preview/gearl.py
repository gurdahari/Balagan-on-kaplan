import sys, pickle, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters')
import rig
for a in sys.argv[1:]:
    S=pickle.load(open(f'surf/{a}.pkl','rb')); m=S['m']; P=m['v'][m['tri']]; ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
    for i in m['isl']:
        t=(m['lab']==i['id'])&S['keep']
        if t.sum() and m['kinds'][i['id']] in 'XH': print(a,i['id'],m['kinds'][i['id']],m['mats'][i['mat']],'tris',t.sum(),'area %.4f'%ar[t].sum(),'share %.4f'%S['share'][t].sum(),'y %.2f..%.2f'%(P[t][...,1].min(),P[t][...,1].max()),'x %.2f..%.2f'%(P[t][...,0].min(),P[t][...,0].max()))
