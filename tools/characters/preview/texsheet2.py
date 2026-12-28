from pv_common import *
from PIL import ImageDraw
R='/tmp/claude-0/s/565722510795/scratchpad/ext/rb/files/Assets/Avatars'
def mk(L,name,S,cols,rows,alpha=False):
    n=cols*rows
    for k in range(0,len(L),n):
        sh=Image.new('RGB',(cols*S,rows*S),(30,30,30))
        for i,f in enumerate(L[k:k+n]):
            im=Image.open(f); w,h=im.size; sc=(S-4)/max(w,h)
            if alpha:
                a=im.convert('RGBA'); bg=Image.new('RGBA',a.size,(60,60,200,255)); bg.alpha_composite(a); im=bg
            im=im.convert('RGB').resize((int(w*sc),int(h*sc)),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((4,4),f.split('/')[-3]+' '+f.split('/')[-1]+f' {w}x{h}',fill=(255,0,255)); sh.paste(im,((i%cols)*S,(i//cols)*S))
        sh.save(W+f'tex/{name}{k//n}.png')
H=sorted(glob.glob(R+'/*/*/Textures/*_head_color*.tga')); mk(H,'head',460,4,3)
O=sorted(glob.glob(R+'/*/*/Textures/*opacity_color*.tga')); print(len(O)); mk(O,'opac',460,4,3,True)
E=[f for f in sorted(glob.glob(R+'/*/*/Textures/*_color*.tga')) if any(k in f for k in('helmet','equipment'))]; mk(E,'equip',900,2,1)
