from pv_common import *
import avatar_lod as L, avatar_islands as I, avatar_labels as AL, pack, time
clips=pack.read_pack('/home/user/balagan/game/assets/chars/clips.pack.json')
for a in sys.argv[1:]:
    m=A.load(W+f'rawav/{a}.npz'); lab,isl=I.islands(m); t0=time.time()
    _,weld=np.unique(np.round(m['v']*20000).astype(int),axis=0,return_inverse=True); weld=weld.reshape(-1)
    keep,vis=L.visible(m['v'],m['tri'],m['G'],m['rig'],clips,weld); print(a,len(m['tri']),'visible',vis.sum(),'kept',keep.sum(),round(time.time()-t0,1),'s')
    for i in isl:
        t=lab==i['id']; 
        if (~keep[t]).mean()>.3 and i['tris']>15: print('   mostly hidden: island',i['id'],m['mats'][i['mat']],i['tris'],'hidden',int((~keep[t]).sum()),'at',np.round(i['c'],2))
