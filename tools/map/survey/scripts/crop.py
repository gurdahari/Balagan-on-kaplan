"""crop.py out.jpg width name.jpg x0,y0,x1,y1 [name x0,y0,x1,y1 ..] : enlarged crops (fractions of the picture) stacked in one sheet, for looking only"""
import sys; from PIL import Image, ImageOps, ImageDraw
W='/tmp/claude-0/s/565722510795/scratchpad/survey/img/'; out,w=sys.argv[1],int(sys.argv[2]); a=sys.argv[3:]; P=[]
for n,r in zip(a[::2],a[1::2]):
    im=ImageOps.exif_transpose(Image.open(W+n)).convert('RGB'); v=[float(t) for t in r.split(',')]; c=im.crop((int(v[0]*im.width),int(v[1]*im.height),int(v[2]*im.width),int(v[3]*im.height))); k=min(w/c.width,1100/c.height); c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS); ImageDraw.Draw(c).text((4,4),n+' '+r,fill=(255,255,0)); P.append(c)
S=Image.new('RGB',(w,sum(c.height+6 for c in P)),(20,20,20)); y=0
for c in P: S.paste(c,(0,y)); y+=c.height+6
S.save(out,quality=92); print(S.size)
