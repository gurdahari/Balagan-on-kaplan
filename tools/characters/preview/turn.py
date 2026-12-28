from pv_common import *
# turn.py out ids.. : raw avatars from 4 sides in the idle pose
import au
C=None
def views(aid, angs=(0,60,130,180,-90), w=330, h=640, drop=()):
    b=raw_body(aid,size=2048); m,bf=__import__('pack').read_pack('/home/user/balagan/game/assets/chars/clips.pack.json'); c=[c for c in m['clips'] if c['name']=='idle_neutral_1' and c['sex']==b.rig.sex][0]
    rot=bf['rot'][c['start']]/32767.; pos=bf['pos'][c['start']]/1000.*b.rig.scale; ims=[]
    for a in angs:
        t=np.radians(a); e=np.array([np.sin(t),.12,np.cos(t)])*4.6; cam=P.Cam([e[0],1.0+e[1],e[2]],[0,.93,0],24); im=P.Img(w,h); im.ground(cam,1.5,.5); b.draw(im,cam,rot,pos); ims.append(im.pil(aid))
    return ims
if __name__=='__main__':
    ims=[]
    for a in sys.argv[2:]: ims+=views(a)
    P.sheet(ims,5,W+'sheets/'+sys.argv[1]+'.png')
