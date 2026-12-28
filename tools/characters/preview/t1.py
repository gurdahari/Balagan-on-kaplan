from pv_common import *
import clips_mocap as C
b=raw_body('male_adult_17',size=256)
rot,pos=C.load(W+'rawclips','m_cheer_02',b.rig); wp,_=K.fk(b.rig.T,rot,pos)
np.set_printoptions(precision=2,suppress=True,linewidth=230)
f=np.arange(0,686,3)
print('t   ',(f/30)[:75]); print('pelY',pos[f,1][:75]); print('toeL',wp[f,K.BI['toeL'],1][:75]); print('hndL',wp[f,K.BI['handL'],1][:75]); print('hndR',wp[f,K.BI['handR'],1][:75])
print('t   ',(f/30)[75:150]); print('pelY',pos[f,1][75:150]); print('toeL',wp[f,K.BI['toeL'],1][75:150]); print('hndL',wp[f,K.BI['handL'],1][75:150]); print('hndR',wp[f,K.BI['handR'],1][75:150])
for rng in ((0.3,5),(9.4,13),(5.4,13)):
    for d in ((.9,1.3),(1.3,2),(2,3),(3,4)):
        try: print(rng,d,[round(x,3) for x in C.find_loop(b.rig,rot,pos,d[0],d[1],0.3,rng)])
        except Exception as e: print(e)
