from pv_common import *
from PIL import ImageDraw, ImageFont
import avatar_islands as I
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12)
S=640
def one(a,k):
    m=A.load(W+f'rawav/{a}.npz'); lab,L=I.islands(m); mn=m['mats'][k]; f=I.tex_files(m['folder'],m['mats'])[mn][0]; im=Image.open(f); w,h=im.size; im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(60,60,200,255)); bg.alpha_composite(im); im=bg.convert('RGB').resize((S,S*h//w),Image.LANCZOS)
    a_=np.array(im).astype(float); im=Image.fromarray((a_*.8+30).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); H=im.size[1]
    for i in L:
        if i['mat']!=k: continue
        t=np.where(lab==i['id'])[0]; e={}
        for q in m['uv'][t]:
            q=[(round(x*S*8),round((1-y)*H*8)) for x,y in q]
            for j in range(3):
                key=tuple(sorted((q[j],q[(j+1)%3]))); e[key]=e.get(key,0)+1
        for key,n in e.items():
            if n==1: d.line([(key[0][0]/8,key[0][1]/8),(key[1][0]/8,key[1][1]/8)],fill=(0,255,255) if i['id']%2 else (255,255,0),width=1)
    for i in L:
        if i['mat']!=k or i['uvarea']<1.2e-4: continue
        t=np.where(lab==i['id'])[0]; c=m['uv'][t].reshape(-1,2).mean(0); x,y=c[0]*S,(1-c[1])*H; s=str(i['id']); bb=d.textbbox((x,y),s,font=F,anchor='mm'); d.rectangle(bb,fill=(0,0,0)); d.text((x,y),s,font=F,fill=(255,90,255),anchor='mm')
    for g in range(1,10): d.line([(g*S/10,0),(g*S/10,5)],fill=(255,0,0)); d.line([(0,g*H/10),(5,g*H/10)],fill=(255,0,0))
    d.text((5,5),f'{a} {mn}',fill=(255,0,255),font=F); return im
def grid(ims,cols,path):
    sh=Image.new('RGB',(cols*S,((len(ims)+cols-1)//cols)*S)); [sh.paste(im,((i%cols)*S,(i//cols)*S)) for i,im in enumerate(ims)]; sh.save(path)
if __name__=='__main__':
    ids=[os.path.basename(f)[:-4] for f in sorted(glob.glob('rawav/*.npz'))]
    for g in range(0,len(ids),6): grid([one(a,0) for a in ids[g:g+6]],3,W+f'isl/body{g//6}.png')
