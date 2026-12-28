from pv_common import *
import avatar_prep as AP2
from PIL import ImageDraw
def show(aid, mat, box, cell=460):
    im=M[aid]['maps'][mat][...,:3]; h,w=im.shape[:2]; x0,y0,x1,y1=box; c=Image.fromarray(im[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]); s=cell/max(c.size); c=c.resize((max(1,int(c.size[0]*s)),max(1,int(c.size[1]*s))),Image.LANCZOS); o=Image.new('RGB',(cell,cell+14)); o.paste(c,(0,14)); ImageDraw.Draw(o).text((2,1),f'{aid} {mat}',fill=(255,255,0)); return o
SPEC=[('male_adult_17','m022_body',(.42,.44,.64,.56)),('female_adult_08','f008_body',(.36,.40,.64,.66)),('male_adult_04','m006_body',(.40,.36,.60,.62)),('male_adult_09','m017_body',(.36,.48,.66,.86)),('male_adult_09','m017_body',(.02,.60,.28,.95)),
 ('male_adult_16','m019_body',(.36,.46,.64,.78)),('male_adult_16','m019_body',(.22,.84,.42,1)),('male_adult_06','m011_body',(.54,.76,.68,.88)),('female_adult_17','f006_body',(.45,.50,.65,.62)),('male_adult_11','m001_body',(.0,.0,.26,.26)),
 ('male_adult_12','m007_body',(.0,.0,.26,.26)),('female_adult_01','f001_body',(.0,.56,.30,.80)),('construction_male_07','m107_body',(.76,.06,.96,.24)),('male_adult_18','m023_body',(.20,.80,.42,1)),
 ('police_male_07','m176_body',(.0,.0,1,1)),('police_male_01','m220_body',(0,0,1,1)),('police_male_01','m220_head',(0,0,1,1)),('medical_male_02','m154_body',(0,0,1,1)),('police_female_01','m157_body',(0,0,1,1)),('police_male_07','m176_body',(.42,.25,.62,.62)),('police_female_01','m157_body',(.38,.78,.70,1)),('police_male_01','m220_body',(.06,.44,.24,.62)),('medical_male_02','m154_body',(.32,.40,.68,.66)),('medical_male_02','m154_body',(.72,.44,.98,.72)),('police_male_01','m220_body',(.36,.34,.64,.46))]
M={}
for a in dict.fromkeys(s[0] for s in SPEC): M[a]=AP2.prepare(a,W+'rawav'); print(a,''.join(M[a]['kinds']))
P.sheet([show(*s) for s in SPEC],5,W+'tex/painted.png')
