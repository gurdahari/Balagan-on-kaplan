from pv_common import *
for aid in ('male_adult_17','female_adult_01'):
    b=raw_body(aid,force=True); print(aid,b.rig.sex,len(b.v),len(b.ix),{k:(v['p'].round(3),v['axis'].round(2),round(v['r'],3)) for k,v in b.grip.items()})
    rot=b.rig.R; pos=np.zeros(3); ims=[]
    for ang in (0,90,180,270):
        a=np.radians(ang); im=P.Img(300,460); c=P.Cam([4.6*np.sin(a),1.1,4.6*np.cos(a)],[0,.92,0],24); im.ground(c,1.5); b.draw(im,c,rot,pos); ims.append(im.pil(f'{aid} {ang}'))
    wp,wq=K.fk(b.rig.T,rot[None],pos[None])
    for s,h in (('L','handL'),('R','handR')):
        j=K.BI[h]; g=b.grip[s]; c0=wp[0,j]+K.qrot(wq[0,j],g['p']); ax=K.qrot(wq[0,j],g['axis'])
        for d in ([1,0.2,0.2],[0,0.1,1],[-1,0.1,0.1],[0,-1,.3],[0.2,1,.2]):
            im=P.Img(300,300); e=c0+np.array(d)/np.linalg.norm(d)*0.75; c=P.Cam(e,c0,20); b.draw(im,c,rot,pos); im.rod(c,c0-ax*.15,c0+ax*.15,g['r']-0.010,(220,200,60)); ims.append(im.pil(f'{s} {d}').resize((300,460)))
    P.sheet(ims,7,W+f'sheets/hand_{aid}.png')
