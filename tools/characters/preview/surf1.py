import sys, os, pickle, time; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import build_avatars as BA, pack, rig as K
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'; clips=K.read_clips('/home/user/balagan/game/assets/chars/clips.pack.json')
for a in sys.argv[1:]:
    f=W+f'surf/{a}.pkl'
    if os.environ.get('ONLY')=='missing' and os.path.exists(f): continue
    t=time.time(); S=BA.surface(a,W+'rawav',clips); pickle.dump(S,open(f+'.tmp','wb'),-1); os.replace(f+'.tmp',f); print(a,round(time.time()-t,1),flush=True)
