from pv_common import *
from PIL import ImageDraw
R='/tmp/claude-0/s/565722510795/scratchpad/ext/rb/files/Assets/Avatars'
L=sorted(glob.glob(R+'/*/*/Textures/*_body_color*.tga')); print(len(L))
os.makedirs(W+'tex',exist_ok=True)
S=620
for k in range(0,len(L),6):
    sh=Image.new('RGB',(3*S,2*S))
    for i,f in enumerate(L[k:k+6]):
        im=Image.open(f).convert('RGB').resize((S-4,S-4),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((4,4),f.split('/')[-3],fill=(255,0,255)); sh.paste(im,((i%3)*S,(i//3)*S))
    sh.save(W+f'tex/body{k//6}.png')
