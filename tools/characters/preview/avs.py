from pv_common import *
import pack
CM,CB=pack.read_pack('/home/user/balagan/game/assets/chars/clips.pack.json')
def pose(name,sex,f,scale):
    c=[c for c in CM['clips'] if c['name']==name and c['sex']==sex] or [c for c in CM['clips'] if c['name']==name and c['sex']=='a']; c=c[0]; i=c['start']+int(round(f*(c['frames']-1))); return CB['rot'][i]/32767., CB['pos'][i]/1000.*scale
def full(b,label,ang,clip,f,w=250,h=520,tint=None,dist=5.2,mode=6,at=.93):
    r,p=pose(clip,b.rig.sex,f,b.rig.scale); t=np.radians(ang); e=np.array([np.sin(t),.1,np.cos(t)])*dist; cam=P.Cam([e[0],at+e[1],e[2]],[0,at,0],22); im=P.Img(w,h); im.ground(cam,1.5,.5); k={}
    if tint: k=dict(tint=tint,mode=7)
    else: k=dict(mode=mode)
    b.draw(im,cam,r,p,**k); return im.pil(label)
def face(b,label,ang,w=330,h=380,dist=1.0,clip='idle_neutral_1',f=0,fov=19,dy=.075,mode=6):
    r,p=pose(clip,b.rig.sex,f,b.rig.scale); wp,wq=K.fk(b.rig.T,r[None],p[None]); hd=wp[0,6]; t=np.radians(ang); e=np.array([np.sin(t),.05,np.cos(t)])*dist; cam=P.Cam(hd+[0,dy,.02]+e,hd+[0,dy,.02],fov); im=P.Img(w,h); b.draw(im,cam,r,p,mode=mode); return im.pil(label)
def load(a,d): return [P.body_from_pack(d+f'av_{a}.pack.json',d+f'av_{a}.webp',l) for l in range(3)]
if __name__=='__main__':
    d=sys.argv[1]; out=sys.argv[2]
    for a in sys.argv[3:]:
        L=load(a,d); ims=[full(L[0],a+' L0',20,'walk_neutral_1',.25),full(L[0],'L0',200,'walk_neutral_1',.25),full(L[1],'L1',20,'walk_neutral_1',.25),full(L[1],'L1',200,'walk_neutral_1',.25),full(L[2],'L2',20,'walk_neutral_1',.25),full(L[2],'L2',200,'walk_neutral_1',.25),full(L[0],'tint',35,'cheer_1',.5,tint=(1.6,.35,.3))]
        A1=P.sheet(ims,7,W+f'sheets/{out}_{a}_a.png'); ims=[face(L[0],'L0',0),face(L[0],'L0',50),face(L[0],'L0',160),face(L[1],'L1',0),face(L[1],'L1',50),face(L[2],'L2',10)]; P.sheet(ims,6,W+f'sheets/{out}_{a}_b.png')
        x=Image.open(W+f'sheets/{out}_{a}_a.png'); y=Image.open(W+f'sheets/{out}_{a}_b.png'); s=Image.new('RGB',(max(x.size[0],y.size[0]),x.size[1]+y.size[1])); s.paste(x,(0,0)); s.paste(y,(0,x.size[1])); s.save(W+f'sheets/{out}_{a}.png'); os.remove(W+f'sheets/{out}_{a}_a.png'); os.remove(W+f'sheets/{out}_{a}_b.png')
