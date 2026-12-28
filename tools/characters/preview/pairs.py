"""two characters playing the same social clip face to face"""
from au import *
S={x:solver(x) for x in 'mf'}; ims=[]
for n,times in (('handshake',(.5,.8,1.2)),('hug',(.45,.8,1.4))):
    for a,b in (('m','m'),('m','f'),('f','f')):
        A_=S[a].solve(AU.REG[n](),False); B_=S[b].solve(AU.REG[n](),False); D=A_['meta']['partner']
        for t in times:
            for ang in (90,20):
                an=np.radians(ang); at=np.array([0,1.05,D/2]); cam=P.Cam(at+[4.4*np.sin(an),.35,4.4*np.cos(an)],at,24); im=P.Img(230,250,ss=2); im.ground(cam,2,.5)
                for s,o,rot,off in ((S[a],A_,None,None),(S[b],B_,180,(0,0,D))):
                    r,p=K.sample(pose.share_twist(o['rot'],s.rig),o['pos'],[t*o['fps']])
                    if rot: q=K.qaxis([0,1.,0],180.); r=r.copy(); r[:,0]=q; s.view.draw(im,cam,r[0],p[0],off)
                    else: s.view.draw(im,cam,r[0],p[0])
                ims.append(im.pil(f'{n} {a}{b} {t}'))
P.sheet(ims,6,W+'sheets/pairs.png')
