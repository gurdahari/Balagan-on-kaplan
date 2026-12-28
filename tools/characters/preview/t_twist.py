"""compare wrists with and without shared twist"""
from pv_common import *
import pickle, pose
clips={(c['sex'],c['name']):c for c in pickle.load(open(W+'mocap.pkl','rb'))}
b=raw_body('male_adult_12',size=1024)
rows=[]
for nm,side in (('phone_talk','R'),('talk_neutral_1','R'),('clap_1','L'),('cheer_1','R'),('drink','R'),('wave_1','R')):
    c=clips[('m',nm)]
    tw=pose.twist_x(c['rot'][:,K.BI['hand'+side]],b.rig.R[K.BI['hand'+side]]); f=int(np.abs(tw).argmax())
    for k in (0,.5,.65):
        r=pose.share_twist(c['rot'],b.rig,k) if k else c['rot']
        wp,wq=K.fk(b.rig.T,r[f:f+1],c['pos'][f:f+1]); e=(wp[0,K.BI['fore'+side]]+wp[0,K.BI['hand'+side]])/2
        for ang in (20,-60 if side=='R' else 60):
            a=np.radians(ang); cam=P.Cam(e+[1.6*np.sin(a),.1,1.6*np.cos(a)],e,17); im=P.Img(300,300,ss=2); b.draw(im,cam,r[f],c['pos'][f]); rows.append(im.pil(f'{nm} tw{tw[f]:.0f} k{k}'))
P.sheet(rows,6,W+'sheets/twist.png')
