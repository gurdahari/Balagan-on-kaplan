"""crop.py aid:x0,y0,x1,y1 ...: enlarged crops of the repainted body map (0..1, y down)"""
from pv_common import *
import avatar_prep as AP
C={}; ims=[]
for s in sys.argv[1:]:
    a,b=s.split(':')[:2]; b=[float(x) for x in b.split(',')]
    if a not in C: m=AP.prepare(a,W+'rawav'); C[a]=m['maps']
    n=s.split(':')[2] if s.count(':')>1 else '_body'; n=[x for x in C[a] if x.endswith(n)][0]; im=C[a][n][...,:3]; H,Wd=im.shape[:2]; c=im[int(b[1]*H):int(b[3]*H),int(b[0]*Wd):int(b[2]*Wd)]; k=min(620/c.shape[1],470/c.shape[0]); o=Image.new('RGB',(620,470)); o.paste(Image.fromarray(c).resize((int(c.shape[1]*k),int(c.shape[0]*k)),Image.LANCZOS)); ims.append(o)
P.sheet(ims,3,W+'sheets/crop.png')
