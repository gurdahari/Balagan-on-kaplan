from pv_common import *
import avatar_prep as AP
ims=[]
for a in sys.argv[2:]:
    im=np.array(Image.open(W+f'{sys.argv[1]}/av_{a}.webp').convert('RGB'))
    m=AP.prepare(a,W+'rawav'); 
    # face centre in the atlas: find via the pack
    import pack; mt,b=pack.read_pack(W+f'{sys.argv[1]}/av_{a}.pack.json'); p=b['p1']/1000.; uv=b['uv1']/65535.; e=np.array([m['isl'][i]['c'] for i in m['eyes']]).mean(0); d=np.linalg.norm(p-[0,e[1],e[2]+.01],axis=1); f=b['pt1']==0; k=np.argsort(np.where(f,d,9))[:6]; c=uv[k].mean(0)*[1024,512]; c[1]=512-c[1]
    x,y=int(c[0]),int(c[1]); y0=max(0,y-40); ims.append(Image.fromarray(im[y0:y0+80,max(512,x-80):max(512,x-80)+160]).resize((640,320),Image.LANCZOS))
P.sheet(ims,2,W+'sheets/eyes.png')
