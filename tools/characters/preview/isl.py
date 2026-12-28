from pv_common import *
from PIL import ImageDraw, ImageFont
import avatar_islands as I
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
S=900
def sheet(a):
    m=A.load(W+f'rawav/{a}.npz'); lab,L=I.islands(m); tf=I.tex_files(m['folder'],m['mats']); out=open(W+f'isl/{a}.txt','w'); ims=[]
    for k,mn in enumerate(m['mats']):
        f=tf[mn][0]
        if f is None: im=Image.new('RGB',(S,S),(90,0,90)); w,h=1,1
        else:
            im=Image.open(f); w,h=im.size; im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(60,60,200,255)); bg.alpha_composite(im); im=bg.convert('RGB').resize((S,S*h//w),Image.LANCZOS)
        d=ImageDraw.Draw(im); H=im.size[1]
        for t in np.where(m['mat']==k)[0]:
            q=m['uv'][t]; q=[(x*S,(1-y)*H) for x,y in q]; d.line(q+[q[0]],fill=(0,255,255) if lab[t]%2 else (255,255,0),width=1)
        for i in L:
            if i['mat']!=k: continue
            t=np.where(lab==i['id'])[0]; c=m['uv'][t].reshape(-1,2).mean(0); x,y=c[0]*S,(1-c[1])*H; s=str(i['id'])
            if i['uvarea']<2e-5: continue
            bb=d.textbbox((x,y),s,font=F,anchor='mm'); d.rectangle(bb,fill=(0,0,0)); d.text((x,y),s,font=F,fill=(255,80,255),anchor='mm')
        d.text((5,5),f'{a} {mn} {w}x{h}',fill=(255,0,255),font=F); ims.append(im)
    for i in L:
        out.write(f"{i['id']:3d} {m['mats'][i['mat']]:16s} tris {i['tris']:5d} area {i['area']*1e4:7.0f}cm2 uv {i['uvarea']:.4f} box {i['lo'][0]:.2f},{1-i['hi'][1]:.2f}..{i['hi'][0]:.2f},{1-i['lo'][1]:.2f} at {i['c'][0]:.2f},{i['c'][1]:.2f},{i['c'][2]:.2f} "+' '.join(f'{b}:{w:.2f}' for b,w in i['bones'])+'\n')
    out.close(); W2=sum(i.size[0] for i in ims[:2]); 
    sh=Image.new('RGB',(S*2,S)); 
    for j,i in enumerate(ims[:2]): sh.paste(i,(j*S,0))
    sh.save(W+f'isl/{a}_0.png')
    if len(ims)>2:
        sh=Image.new('RGB',(S*min(3,len(ims)-2),S*((len(ims)-2+2)//3)))
        for j,i in enumerate(ims[2:]): sh.paste(i,((j%3)*S,(j//3)*S))
        sh.save(W+f'isl/{a}_1.png')
for a in sys.argv[1:]: sheet(a); print(a, sum(1 for _ in open(W+f'isl/{a}.txt')))
