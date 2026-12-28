"""repainted body maps of all avatars, 3 per sheet"""
from pv_common import *
import avatar_prep as AP
ids=sorted(f[:-4] for f in os.listdir('rawav') if f.endswith('.npz')); a,b=int(sys.argv[1]),int(sys.argv[2]); S=960
for i in range(a,b):
    q=ids[i*2:i*2+2]; o=Image.new('RGB',(S*2,S),(0,0,0))
    for j,aid in enumerate(q):
        m=AP.prepare(aid,W+'rawav'); n=[x for x in m['maps'] if x.endswith('_body')][0]; im=m['maps'][n][...,:3]; H=im.shape[0]; o.paste(Image.fromarray(im).resize((S,S),Image.LANCZOS),(j*S,0))
    o.save(W+f'sheets/maps_{i:02d}.png'); print(i,q)
