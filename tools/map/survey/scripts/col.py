"""col.py name.jpg x0,y0,x1,y1 [..] : median colour of patches (fractions 0..1 of the picture, or pixels)"""
import sys; from PIL import Image, ImageOps; import numpy as np
W='/tmp/claude-0/s/565722510795/scratchpad/survey/img/'; im=ImageOps.exif_transpose(Image.open(W+sys.argv[1])).convert('RGB'); w,h=im.size; A=np.asarray(im)
for a in sys.argv[2:]:
    v=[float(t) for t in a.split(',')]
    if max(v)<=1: v=[v[0]*w,v[1]*h,v[2]*w,v[3]*h]
    p=A[int(v[1]):int(v[3])+1,int(v[0]):int(v[2])+1].reshape(-1,3); print(a,'median',np.median(p,0).astype(int),'p85',np.percentile(p,85,0).astype(int),'p15',np.percentile(p,15,0).astype(int))
