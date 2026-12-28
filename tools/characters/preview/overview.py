from pv_common import *
import clips_mocap as C
B={'m':raw_body('male_adult_17',size=256),'f':raw_body('female_adult_01',size=256)}
def ov(names,out,step=0.4,cols=22,w=80,h=125,ang=25):
    ims=[]
    for n in names:
        s=n[0]; b=B[s]; rot,pos=C.load(W+'rawclips',n,b.rig); T=(len(rot)-1)/30; ts=np.arange(0,T,step); k=len(ts); pad=(-k)%cols
        a=np.radians(ang); cam=P.Cam([5.2*np.sin(a),1.3,5.2*np.cos(a)],[0,.98,0],24)
        for i,t in enumerate(ts):
            im=P.Img(w,h,ss=1); f=int(round(t*30)); b.draw(im,cam,rot[f],pos[f]); ims.append(im.pil((n[:12] if i==0 else f'{t:.1f}')))
        ims+=[Image.new('RGB',(w,h),(20,20,20))]*pad
    P.sheet(ims,cols,W+f'sheets/{out}.png')
ov(['m_gestic_laugh_loud','f_gestic_laugh_loud','m_cell_phone_talk_01','m_claphands_01','m_claphands_02','f_claphands_01','m_drink_drinking','f_drink_drinking'],'ov1')
ov(['m_cheer_01','m_cheer_02','f_cheer_01','f_cheer_02','m_dancing_neutral','f_dancing_neutral'],'ov2')
