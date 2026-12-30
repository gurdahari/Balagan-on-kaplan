"""lt.py <out dir> ids… : levels of detail from cached surfaces (surf/<id>.pkl; SURF=1 rebuilds them)"""
import sys, os, pickle, time; sys.path.insert(0,'/home/user/balagan/tools/characters'); sys.path.insert(0,'/home/user/balagan/tools')
import build_avatars as BA, pack, rig as K
W='/tmp/claude-0/s/565722510795/scratchpad/chars/'; os.makedirs(W+'surf',exist_ok=True); out=sys.argv[1]; os.makedirs(W+out,exist_ok=True); clips=None
for a in sys.argv[2:]:
    f=W+f'surf/{a}.pkl'; t=time.time()
    if not os.path.exists(f) or os.environ.get('SURF'):
        clips=clips or K.read_clips('/home/user/balagan/game/assets/chars/clips.pack.json'); S=BA.surface(a,W+'rawav',clips); pickle.dump(S,open(f,'wb'),-1); print(a,'surface',round(time.time()-t,1),flush=True)
    else: S=pickle.load(open(f,'rb'))
    t=time.time(); l=BA.levels(S,W+'mo'); BA.write(S['m'],l,S['c8'],S['a8'],W+out,False); print(a,[len(r['ix']) for r in l],[len(r['v']) for r in l],'skull',None if S['skull'] is None else len(S['skull']),round(time.time()-t,1),'s',flush=True)
