"""uvat.py aid x,y,z [x,y,z ...]: island, material and image coordinates of the surface point closest to each position (rest pose), with a crop of the repainted source map"""
from pv_common import *
import avatar_prep as AP, avatar_lod as L
aid=sys.argv[1]; m=AP.prepare(aid,W+'rawav'); k=np.array(m['kinds'])[m['lab']]; t=np.where((k!='D')&~m['drop'])[0]; ims=[]
for q in sys.argv[2:]:
    p=np.array([[float(x) for x in q.split(',')]]); a,b,c=[m['v'][m['tri'][t,i]] for i in range(3)]; j,bar=L.closest(p,a,b,c); j=t[j[0]]; uv=(m['uv'][j]*bar[0][:,None]).sum(0); n=m['mats'][m['mat'][j]]; im=m['maps'][n]; H,Wd=im.shape[:2]; x,y=uv[0]*Wd,(1-uv[1])*H
    print(q,'tri',j,'isl',m['lab'][j],m['kinds'][m['lab'][j]],n,'img (%.4f, %.4f)'%(uv[0],1-uv[1]),'size',Wd,H,'dist %.3f'%np.linalg.norm((m['v'][m['tri'][j]]*bar[0][:,None]).sum(0)-p[0]))
    r=int(Wd*.06); X0,Y0=int(np.clip(x-r,0,Wd-2*r)),int(np.clip(y-r,0,H-2*r)); cr=Image.fromarray(im[Y0:Y0+2*r,X0:X0+2*r,:3]).resize((480,480),Image.LANCZOS); ims.append(cr); print('   crop box img (%.4f..%.4f, %.4f..%.4f)'%(X0/Wd,(X0+2*r)/Wd,Y0/H,(Y0+2*r)/H))
P.sheet(ims,4,W+'sheets/uvat.png')
