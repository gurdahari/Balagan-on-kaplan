import sys
from PIL import Image
o,*f=sys.argv[1:]; a=[Image.open(x).convert('RGB') for x in f]; n=2 if len(a)>1 else 1; w,h=a[0].size; r=(len(a)+n-1)//n; S=Image.new('RGB',(w*n,h*r))
for i,m in enumerate(a): S.paste(m.resize((w,h)),((i%n)*w,(i//n)*h))
S.save(o,quality=86); print(S.size)
