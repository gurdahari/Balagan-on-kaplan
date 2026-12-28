"""sheet.py out.jpg cols cellw cellh name.jpg ... : contact sheet with labels (short name, title, camera position, nearest addresses)"""
import sys, json, os, math, pickle
from PIL import Image, ImageDraw, ImageFont, ImageOps
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'
M=json.load(open(W+'data/imgmap.json')); G=json.load(open(W+'data/geo.json')) if os.path.exists(W+'data/geo.json') else {}; I=json.load(open(W+'data/info.json')) if os.path.exists(W+'data/info.json') else {}
KX=math.cos(math.radians(32.0728))*111319.49; KY=110902.0
def font(s):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f,s)
    return ImageFont.load_default(s)
F=font(13)
def pos(t):
    g=G.get('File:'+t)
    if not g:
        i=I.get('File:'+t) or {}
        try: g=[float(i['lat']),float(i['lon'])]
        except Exception: return None
    return (g[1]-34.7862)*KX,(g[0]-32.0728)*KY
def main(out,cols,cw,ch,names):
    rows=math.ceil(len(names)/cols); S=Image.new('RGB',(cols*cw,rows*(ch+34)),(20,20,20)); d=ImageDraw.Draw(S)
    for k,n in enumerate(names):
        x,y=(k%cols)*cw,(k//cols)*(ch+34); p=W+'img/'+n
        if not os.path.exists(p): d.text((x+4,y+4),n+' missing',fill=(255,80,80),font=F); continue
        try: im=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
        except Exception as e: d.text((x+4,y+4),n+' broken',fill=(255,80,80),font=F); continue
        im.thumbnail((cw-4,ch-2),Image.LANCZOS); S.paste(im,(x+(cw-im.width)//2,y+34)); t=M.get(n,'?'); q=pos(t); i=I.get('File:'+t) or {}
        d.text((x+3,y+1),f"{n[:-4]} {t.rsplit('.',1)[0]}"[:cw//7],fill=(255,255,0),font=F); d.text((x+3,y+17),(f"@{q[0]:.0f},{q[1]:.0f} " if q else '')+(i.get('date') or '')[:10]+' '+(i.get('desc') or '')[:cw//8],fill=(160,220,255),font=F)
    S.save(out,quality=90); print(S.size,out)
if __name__=='__main__': main(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5:])
