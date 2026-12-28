from pv_common import *
from PIL import ImageDraw
R='/tmp/claude-0/s/565722510795/scratchpad/ext/rb/files/Assets/Avatars'
def crop(spec,cell=420,cols=5,out='crops'):
    ims=[]
    for f,(x0,y0,x1,y1) in spec:
        p=glob.glob(R+f'/*/*/Textures/{f}.tga')[0]; im=Image.open(p).convert('RGB'); w,h=im.size; c=im.crop((int(x0*w),int(y0*h),int(x1*w),int(y1*h))); s=cell/max(c.size); c=c.resize((max(1,int(c.size[0]*s)),max(1,int(c.size[1]*s))),Image.LANCZOS)
        o=Image.new('RGB',(cell,cell+14)); o.paste(c,(0,14)); ImageDraw.Draw(o).text((2,1),f'{f} {x0:.2f},{y0:.2f},{x1:.2f},{y1:.2f}',fill=(255,255,0)); ims.append(o)
    P.sheet(ims,cols,W+f'tex/{out}.png')
if __name__=='__main__':
    crop([('m022_body_color',(.42,.44,.64,.56)),('m022_body_color',(.60,.82,.80,1)),('f008_body_color',(.40,.46,.60,.62)),('m006_body_color',(.44,.36,.56,.62)),('m006_body_color',(.22,.80,.40,1)),
      ('m017_body_color',(.40,.53,.62,.70)),('m017_body_color',(.50,.78,.62,.86)),('m017_body_color',(.06,.72,.16,.84)),('m019_body_color',(.42,.52,.58,.74)),('m019_body_color',(.22,.84,.42,1)),
      ('f012_body_color',(.48,.55,.66,.72)),('f012_body_color',(.18,.10,.36,.30)),('m011_body_color',(.54,.76,.64,.86)),('m011_body_color',(.22,.86,.40,1)),('f006_body_color',(.50,.52,.62,.60)),
      ('m001_body_color',(.02,.02,.20,.14)),('m007_body_color',(.03,.02,.17,.14)),('m007_body_color',(.24,.80,.42,.98)),('f001_body_color',(.04,.60,.18,.72)),('m107_body_color',(.80,.08,.90,.18)),
      ('m026_body_color',(.22,.84,.42,1)),('m176_body_color',(.16,.0,.24,.06)),('m027_body_color',(.60,.84,.80,1)),('m002_body_color',(.20,.84,.42,1)),('m023_body_color',(.20,.80,.42,1))],out='crops0')
