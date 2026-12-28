from pv_common import *
import pickle
def check(cl,rigs,names=None,thr=None):
    """max joint speed jump across the loop seam compared with the clip's own frame-to-frame changes"""
    rows=[]
    for c in cl:
        if names and c['name'] not in names: continue
        if not c['loop']: continue
        rg=rigs[c['sex'] if c['sex']!='a' else 'm']; wp,_=K.fk(rg.T,c['rot'],c['pos']); f=c['fps']
        e=np.abs(wp[0]-wp[-1]).max(); v=np.diff(wp,axis=0)*f; a=np.linalg.norm(np.diff(np.concatenate([v,v[:1]]),axis=0),axis=-1)*1
        seam=np.linalg.norm(v[0]-v[-1],axis=-1).max(); inner=a[:-1].max(); med=np.median(a[:-1].max(1))
        r=c['rot']; dq=K.qang(r[1:],r[:-1]).max()
        rows.append((c['sex']+'_'+c['name'],len(r),round(c['fps'],2),e,seam,inner,med,dq))
    for r in rows: print(f'{r[0]:24s} F{r[1]:4d} fps {r[2]:5.2f} close {r[3]*1000:.2f}mm seam dv {r[4]:.2f} m/s, inner max {r[5]:.2f} median {r[6]:.2f}  max step {r[7]:.1f}deg', '   <<<' if r[4]>max(r[5]*1.05,.15) else '')
if __name__=='__main__':
    cl=pickle.load(open(W+'mocap.pkl','rb')); check(cl,{'m':raw_body('male_adult_17').rig,'f':raw_body('female_adult_01').rig})
