from pv_common import *
import clips_mocap as C, pickle, time
t=time.time()
rigs={'m':raw_body('male_adult_17').rig,'f':raw_body('female_adult_01').rig}
cl=C.build(W+'rawclips',rigs)
pickle.dump(cl,open(W+'mocap.pkl','wb')); print(len(cl),sum(len(c['rot']) for c in cl),time.time()-t)
