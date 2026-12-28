"""air.py out.jpg x0 y0 x1 y1 [size] [z] : official aerial photo of a map rectangle with thin footprints and house numbers (street initial + number)"""
import sys, os, pickle, subprocess
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box
W='/tmp/claude-0/s/565722510795/scratchpad/survey/'; B,A=pickle.load(open(W+'data/index.pkl','rb'))
out,x0,y0,x1,y1=sys.argv[1],*map(float,sys.argv[2:6]); size=sys.argv[6] if len(sys.argv)>6 else '1500'; z=sys.argv[7] if len(sys.argv)>7 else '20'
EN={'קפלן אליעזר':'Kap','אבן גבירול':'IG','רוטשילד':'Ro','דיזנגוף':'Dz','תרס"ט':'Ta','בן ציון':'BZ','הוברמן':'Hub','מרמורק':'Mar','לסקוב חיים':'Las','אחד העם':'AH','הבימה':'Hab','החשמונאים':'Hash','מזא"ה':'Maz','נחמני':'Nah','בלפור':'Bal',"מלצ'ט":'Mel','קרליבך':'Car','הארבעה':'Arb','בגין מנחם':'Beg',"דה וינצ'י לאונרדו":'Leo','שפרינצק':'Shp','חיסין':'Chi','יהודה הלוי':'YH','שינקין מנחם':'She',"המלך ג'ורג'":'KG','דובנוב':'Dub','פריש דניאל':'Fri','שאול המלך':'SH','ח"ן':'Chen','לוין שמריהו':'Lev','כרמיה':'Cre','ביל"ו':'Bilu',"ברדיצ'בסקי":'Ber','טוסקניני':'Tos','יוסף אליהו':'YE','צינה דיזנגוף':'ZD','פולד ברכה':'Fuld'}
subprocess.run([sys.executable,'/home/user/balagan/tools/map/aerial.py',*(str(v) for v in (x0,y0,x1,y1)),out,'--z',z,'--size',size,'--grid','0'],check=False)
im=Image.open(out).convert('RGB'); D=ImageDraw.Draw(im,'RGBA'); w,h=im.size; P=lambda p:((p[0]-x0)/(x1-x0)*w,(y1-p[1])/(y1-y0)*h); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',12); R=box(x0,y0,x1,y1)
for b in B:
    if not b['g'].intersects(R): continue
    D.line([P(p) for p in b['g'].exterior.coords],fill=(255,0,255,200),width=1); c=b['g'].representative_point(); q=P((c.x,c.y)); L=[]
    for s,n,d,*_ in sorted(b['addr'],key=lambda a:a[2]):
        t=EN.get(s,s[:3])+str(n)
        if t not in L: L.append(t)
    t='/'.join(L[:2])+(f" {b['id']}" if b['g'].area>0 else ''); D.text((q[0]-22,q[1]-6),t,fill=(255,255,0),font=f,stroke_width=2,stroke_fill=(0,0,0))
im.save(out,quality=88); print(im.size)
