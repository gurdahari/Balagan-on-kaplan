from pv_common import *
import pickle
def strip(b,c,n=10,w=120,h=170,ang=30,dist=5.2,fov=24,at=(0,.9,0),label=True,props=None,eye_y=1.35,ss=2):
    """n evenly spaced frames of a clip; last one is the last frame"""
    ims=[]; F=len(c['rot']); fr=np.linspace(0,F-1,n); s=b.rig.scale*(1 if c.get('raw',True) else 1)
    a=np.radians(ang); cam=P.Cam([at[0]+dist*np.sin(a),eye_y,at[2]+dist*np.cos(a)],at,fov)
    r,p=K.sample(c['rot'],c['pos'],fr)
    for k in range(n):
        im=P.Img(w,h,ss=ss); im.ground(cam,1.5,.5); b.draw(im,cam,r[k],p[k]*b.rig.scale if c.get('norm') else p[k])
        if props: props(im,cam,b,r[k],p[k],fr[k]/c['fps'])
        ims.append(im.pil((f"{c['sex']}_{c['name']}" if k==0 else f"{fr[k]/c['fps']:.2f}") if label else None))
    return ims
if __name__=='__main__':
    cl=pickle.load(open(W+'mocap.pkl','rb')); B={'m':raw_body('male_adult_17',size=256),'f':raw_body('female_adult_01',size=256)}
    pat=sys.argv[1].split(','); out=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 12; ang=float(sys.argv[4]) if len(sys.argv)>4 else 30
    ims=[]
    for q in pat:
        for c in cl:
            if c['name']==q or (q.endswith('*') and c['name'].startswith(q[:-1])): ims+=strip(B[c['sex']],c,n,ang=ang)
    P.sheet(ims,n,W+f'sheets/{out}.png')
