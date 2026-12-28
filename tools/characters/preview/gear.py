from pv_common import *
import avatar_prep as AP, avatar_lod as L
aid=sys.argv[1]; m=AP.prepare(aid,W+'rawav'); k=np.array(m['kinds'])[m['lab']]; t=np.where((k!='D')&~m['drop'])[0]; w=AP.weld_ids(m['v']); c=L.parts(m['tri'][t],w)
A=np.linalg.norm(np.cross(m['v'][m['tri'][t,1]]-m['v'][m['tri'][t,0]],m['v'][m['tri'][t,2]]-m['v'][m['tri'][t,0]]),axis=1)/2
for q in sorted(set(c),key=lambda q:-A[c==q].sum())[:60]:
    s=t[c==q]; P_=m['v'][m['tri'][s]].reshape(-1,3); print('part',q,'tris',len(s),'area %.4f'%A[c==q].sum(),'c',np.round(P_.mean(0),2),'size',np.round(np.ptp(P_,axis=0),2),'isl',[(int(i),m['kinds'][i],m['mats'][m['isl'][i]['mat']].split('_')[1][:4]) for i in sorted(set(m['lab'][s]))][:14])
B=raw_body(aid,size=2048) if len(sys.argv)<3 else None
