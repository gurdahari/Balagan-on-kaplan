"""solve authored clips and draw strips: au.py <names or *> <out> [n] [angles] [sex]"""
from pv_common import *
import clips_mocap as C, clips_author as AU, clips_more, clips_fight, clips_protest, clips_guns, clips_hurt, clips_street, clips_daily, clips_scene, pose, pickle, importlib
import build_clips as BC
def solver(sex):
    aid={'m':'male_adult_17','f':'female_adult_01'}[sex]; b=raw_body(aid,size=256)
    lb=P.Body(b.v[::2],b.n[::2],None,None,b.wi[::2],b.wv[::2],b.rig); lb.grip=b.grip; s=BC.make_solver(lb,W+'rawclips',sex); s.view=b; return s
def draw_props(im,cam,s,c,r,off): pass
def draw_prop_meta(im,cam,s,o,rot,pos):
    """draw the prop from its exported attachment data only"""
    if o['meta'].get('props'):
        for p in o['meta']['props']: draw_prop_meta(im,cam,s,dict(meta=dict(prop=p)),rot,pos)
        return
    p=o['meta'].get('prop')
    if not p: return
    Wp,Wq=K.fk(s.rig.T,rot[None],pos[None]); j=K.BI[p['bone']]; q=K.qmul(Wq[0,j],np.array(p['q'])); c0=Wp[0,j]+K.qrot(Wq[0,j],np.array(p['p'])); T=lambda *v:c0+K.qrot(q,np.array(v,float)); k=p['kind']
    if k=='pole':
        L=p.get('length',1.3); im.rod(cam,T(0,-.35,0),T(0,L,0),.016,(200,170,120))
        if L>2: [im.rod(cam,T(0,y,0),T(.9,y,0),.05,(60,90,200) if i%5 in(0,4) else (235,235,240)) for i,y in enumerate(np.linspace(L-.9,L-.05,10))]
        else: im.rod(cam,T(-.30,1.15,.03),T(.30,1.15,.03),.05,(230,230,230))
    elif k=='flag':
        L=p['length']; im.rod(cam,T(0,-.06,0),T(0,L,0),.009,(220,200,160)); [im.rod(cam,T(0,y,0),T(.26,y,0),.02,(60,90,200) if i in(0,5) else (235,235,240)) for i,y in enumerate(np.linspace(L-.2,L-.01,6))]
    elif k=='horn': im.rod(cam,T(0,p['mouth'],0),T(0,p['bell']+.12,0),.012,(200,160,60)); im.rod(cam,T(0,p['bell']+.12,0),T(0,p['bell'],0),.040,(220,180,70))
    elif k=='flare': im.rod(cam,T(0,-.08,0),T(0,.18,0),.016,(170,40,40)); im.rod(cam,T(0,.20,0),T(0,.26,0),.05,(255,150,70))
    elif k=='spoon': im.rod(cam,T(0,-.06,0),T(0,.22,0),.010,(150,150,155)); im.rod(cam,T(0,.22,0),T(0,.27,0),.025,(170,170,175))
    elif k=='limb': im.rod(cam,T(0,-.25,0),T(0,.25,0),.045,(90,110,150))
    elif k=='stick': im.rod(cam,T(0,-p.get('below',.1),0),T(0,p['length']-.12,0),.018,(150,105,60)); im.rod(cam,T(0,p['length']-.14,0),T(0,p['length'],0),.030,(190,60,40))
    elif k=='bat': im.rod(cam,T(0,-p.get('below',.24),0),T(0,.20,0),.017,(170,130,80)); im.rod(cam,T(0,.20,0),T(0,p['length'],0),.032,(190,150,95))
    elif k in ('gun','gun1'): im.rod(cam,T(0,-.05,-.012),T(0,.04,.006),.017,(40,40,40)); im.rod(cam,T(0,.055,-.035),T(0,.055,.165),.018,(60,60,65))
    elif k=='rifle': im.rod(cam,T(0,-.05,-.012),T(0,.04,.006),.017,(40,40,40)); im.rod(cam,T(0,.06,-.10),T(0,.06,.42),.026,(60,60,65)); im.rod(cam,T(0,.035,-.30),T(0,.055,-.10),.022,(50,50,52)); im.rod(cam,T(0,.06,.42),T(0,.06,.62),.010,(40,40,45)); im.rod(cam,T(0,.125,-.05),T(0,.125,.05),.010,(200,60,40)); im.rod(cam,T(0,-.08,.12),T(0,.04,.09),.016,(35,35,38))
    elif k=='megaphone': im.rod(cam,T(0,-.05,0),T(0,.06,0),.017,(40,40,40)); im.rod(cam,T(0,.09,-.11),T(0,.09,.10),.035,(220,220,220)); im.rod(cam,T(0,.09,.10),T(0,.09,.24),.085,(200,40,40))
    elif k=='launcher': im.rod(cam,T(0,-.06,0),T(0,.06,0),.018,(40,40,40)); im.rod(cam,T(0,.10,-.34),T(0,.10,.62),.035,(60,60,65))
    elif k=='pistol': im.rod(cam,T(0,-.05,0),T(0,.05,0),.016,(40,40,40)); im.rod(cam,T(0,.055,-.03),T(0,.055,.17),.018,(60,60,65))
    elif k=='box':
        h=np.array([p['span']/2-.012,.14,.14])
        for a in range(3):
            for u in (-1,1):
                for v in (-1,1): e=np.zeros(3); e[a]=h[a]; o_=np.zeros(3); o_[(a+1)%3]=u*h[(a+1)%3]; o_[(a+2)%3]=v*h[(a+2)%3]; im.rod(cam,T(*(o_-e)),T(*(o_+e)),.012,(180,140,90))
    elif k=='pot': im.rod(cam,T(0,-.05,0),T(0,.05,0),.012,(40,40,40)); im.rod(cam,T(*p['base']),T(*(np.array(p['base'])+np.array(p['open'])*.11)),.105,(165,165,175))
    elif k=='drumstick': im.rod(cam,T(0,-.06,0),T(0,p['length'],0),.011,(230,200,150)); im.rod(cam,T(0,p['length']-.03,0),T(0,p['length'],0),.018,(240,220,180))
    elif k=='drum': im.rod(cam,T(0,-.30,0),T(0,-.004,0),.19,(150,60,50))
    elif k=='phone': im.rod(cam,T(0,-.07,0),T(0,.07,0),.022,(30,30,30)); im.rod(cam,T(0,.05,0),T(0,.05,.03*(-1 if p.get('light') else 1)),.012,(255,250,200) if p.get('light') else (255,60,60))
    elif k=='broom': L=p['length']; im.rod(cam,T(0,-L,0),T(0,.12,0),.013,(190,150,90)); im.rod(cam,T(-.17,-L,0),T(.17,-L,0),.035,(70,110,160))
    elif k=='can': im.rod(cam,T(0,-.07,0),T(0,.07,0),.03,(200,60,60)); im.rod(cam,T(0,.085,0),T(0,.085,.05),.008,(30,30,30))
    elif k=='book': [im.rod(cam,T(x,-.075,0),T(x,.075,0),.012,(235,235,225)) for x in np.linspace(-.10,.10,9)]
    elif k=='guitar': im.rod(cam,T(0,-.14,0),T(0,.17,0),.13,(170,105,50)); im.rod(cam,T(0,.15,.03),T(0,.74,.03),.02,(80,50,30)); im.rod(cam,T(0,.02,.05),T(0,.02,.14),.045,(20,20,20))
    elif k=='camera': im.rod(cam,T(0,0,-.20),T(0,0,.16),.065,(45,45,50)); im.rod(cam,T(0,0,.16),T(0,0,.30),.045,(25,25,25)); im.rod(cam,T(-.06,.09,-.1),T(-.06,.09,.05),.02,(90,90,90))
    elif k=='mic': im.rod(cam,T(0,-.07,0),T(0,.09,0),.014,(30,30,30)); im.rod(cam,T(0,.10,0),T(0,.145,0),.026,(70,70,75))
    else: im.rod(cam,T(0,-.03,0),T(0,.03,0),.03,(200,150,60))
def strip(s,c,o,n=12,w=150,h=190,angs=(35,),fov=26,dist=5.0,at=None,ss=2,times=None,cy=.45):
    b=s.view; ims=[]; F=len(o['rot']); fr=np.linspace(0,F-1,n) if times is None else np.array(times)*o['fps']; r,p=K.sample(o['rot'],o['pos'],fr); mv=np.array(o['meta'].get('move',(0,0,0)),float)
    for ang in angs:
        a=np.radians(ang)
        for k in range(n):
            off=mv*fr[k]/(F-1); A=np.array(at if at is not None else (0,.9,0),float); cam=P.Cam(A+[dist*np.sin(a),cy,dist*np.cos(a)],A,fov); im=P.Img(w,h,ss=ss); im.ground(cam,2.0,.5)
            if o['meta'].get('prop') or o['meta'].get('props'): draw_prop_meta(im,cam,s,o,r[k],p[k])
            if hasattr(c,'props'): c.props(im,cam,s,b.rig,r[k],p[k],off,fr[k]/o['fps'])
            b.draw(im,cam,r[k],p[k],off); ims.append(im.pil(f"{o['sex']}_{c.name}" if k==0 else f"{fr[k]/o['fps']:.2f}"))
    return ims
if __name__=='__main__':
    names=sys.argv[1].split(','); out=sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 12; angs=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else [35]; sex=sys.argv[5] if len(sys.argv)>5 else 'm'
    kw={}
    if len(sys.argv)>6: kw=eval('dict(%s)'%sys.argv[6])
    s=solver(sex); ims=[]
    if names==['*']: names=list(AU.REG)
    for q in names:
        c=AU.REG[q](); o=s.solve(c); o['rot']=pose.share_twist(o['rot'],s.rig); ims+=strip(s,c,o,n,angs=angs,**kw)
    P.sheet(ims,int(os.environ.get("COLS",n)),W+f'sheets/{out}.png')
