import sys, os, pickle, numpy as np; sys.path.insert(0,'/home/user/balagan/tools/characters')
import avatar_prep as AP
for a in sys.argv[1:]:
    m=pickle.load(open(f'surf/{a}.pkl','rb'))['m']; f=m['lab']==m['face']; fv=np.unique(m['tri'][f]); V=m['v']
    for e in m['eyes']:
        b=V[np.unique(m['tri'][m['lab']==e])]; lo,hi=b.min(0),b.max(0); 
        # sphere fit
        A=np.c_[2*b,np.ones(len(b))]; x=np.linalg.lstsq(A,(b**2).sum(1),rcond=None)[0]; c=x[:3]; r=np.sqrt(x[3]+c@c); res=np.abs(np.linalg.norm(b-c,axis=1)-r).max()
        p=V[fv]-c; d=np.linalg.norm(p,axis=1); near=(d<1.6*r)&(p[:,2]>0); el=np.degrees(np.arctan2(p[:,1],p[:,2])); mid=near&(np.abs(p[:,0])<.004)
        up=mid&(el>0); dn=mid&(el<0); o=np.argsort(el[up]); print(a,'ball size',np.round((hi-lo)*1000,1),'centre',np.round(c*1000,1),'r',round(r*1000,1),'residual',round(res*1000,2),'| upper:',[(int(q),round(z,2)) for q,z in zip(el[up][o][:6],(d[up]/r)[o][:6])],'lower:',[(int(q),round(z,2)) for q,z in sorted(zip(el[dn],d[dn]/r),reverse=True)[:4]])
