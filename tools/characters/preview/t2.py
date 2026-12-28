from pv_common import *
import clips_mocap as C
np.set_printoptions(precision=3,suppress=True,linewidth=200)
for s,a in (('m','male_adult_17'),('f','female_adult_01')):
    b=raw_body(a,size=256); ref=None
    for n in ['idle_neutral_01','idle_neutral_03','idle_neutral_05','idle_breathe_01','gestic_talk_neutral_01','wave_01','cheer_03','take_picture','cell_phone_talk_01','drink_drinking','turn_left_90','run_stop','dancing_cool','crouch_idle']:
        rot,pos=C.load(W+'rawclips',s+'_'+n,b.rig)
        if ref is None: ref=rot[0]; wp,wq=K.fk(b.rig.T,rot[:1],pos[:1])
        print(s,n,'max diff to idle01 f0 %.2f deg at %s'%(K.qang(rot[0],ref).max(),K.BONES[K.qang(rot[0],ref).argmax()]),'pos',pos[0])
    print({n:wp[0,i] for i,n in enumerate(K.BONES)})
    # local elbow rotation: how much x twist does the source put in the forearm / calf?
    for n in ('gestic_talk_excited_01','dancing_cool','drink_drinking'):
        rot,pos=C.load(W+'rawclips',s+'_'+n,b.rig)
        for j in ('foreL','foreR','calfL','calfR','handL','handR','armL','armR'):
            q=rot[:,K.BI[j]]; tw=np.degrees(2*np.arctan2(q[:,0],q[:,3])); tw=(tw+180)%360-180
            print('  ',n,j,'x-twist range %.0f..%.0f'%(tw.min(),tw.max()),'hinge z %.0f..%.0f'%tuple(np.percentile(np.degrees(2*np.arctan2(q[:,2],q[:,3])),[0,100])))
