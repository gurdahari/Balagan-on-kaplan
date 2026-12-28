"""crops of the municipal aerial photos of several years (reference only, scratch folder)"""
import sys, math, subprocess, os
from PIL import Image, ImageDraw, ImageFont
LAT0, LON0 = 32.0728, 34.7862; KX = math.cos(math.radians(LAT0))*111319.49; KY = 110902.0
G='/tmp/claude-0/s/565722510795/scratchpad/gis/'
def crop(x0,y0,x1,y1,year=2026,z=21,w=400):
    def tile(x,y):
        lo,la=x/KX+LON0,y/KY+LAT0; k=2**z; return (lo+180)/360*k,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*k
    tx0,ty1=tile(x0,y0); tx1,ty0=tile(x1,y1); X0,X1,Y0,Y1=int(tx0),int(tx1),int(ty0),int(ty1); d=f'{G}tiles/{year}/{z}'; os.makedirs(d,exist_ok=True)
    T=[(x,q) for x in range(X0,X1+1) for q in range(Y0,Y1+1)]; need=[t for t in T if not(os.path.exists(f'{d}/{t[0]}_{t[1]}') and os.path.getsize(f'{d}/{t[0]}_{t[1]}'))]
    if need:
        cfg='\n'.join(f'url="https://gisn.tel-aviv.gov.il/arcgis/rest/services/WM/IView2Ortho{year}WM/MapServer/tile/{z}/{q}/{x}"\noutput="{d}/{x}_{q}"' for x,q in need)
        subprocess.run(['curl','-sS','--parallel','--parallel-max','4','-m','50','--retry','1','-K','-'],input=cfg,text=True)
    im=Image.new('RGB',((X1-X0+1)*256,(Y1-Y0+1)*256))
    for x,q in T:
        try: im.paste(Image.open(f'{d}/{x}_{q}').convert('RGB'),((x-X0)*256,(q-Y0)*256))
        except Exception: pass
    im=im.crop((int(round((tx0-X0)*256)),int(round((ty0-Y0)*256)),int(round((tx1-X0)*256)),int(round((ty1-Y0)*256)))); return im.resize((w,int(w*(y1-y0)/(x1-x0))),Image.LANCZOS)
def grid(im,x0,y0,x1,y1,g=1.,big=5,lab=True,al=70):
    D=ImageDraw.Draw(im,'RGBA'); f=ImageFont.load_default(12); W,H=im.size; a=math.ceil(x0/g)*g
    while a<x1:
        X=(a-x0)/(x1-x0)*W; k=round(a/g)%big==0; D.line([(X,0),(X,H)],fill=(255,255,0,al*2 if k else al)); 
        if k and lab: D.text((X+2,1),f'{a:g}',fill=(255,255,0,255),font=f)
        a+=g
    a=math.ceil(y0/g)*g
    while a<y1:
        Y=(y1-a)/(y1-y0)*H; k=round(a/g)%big==0; D.line([(0,Y),(W,Y)],fill=(255,255,0,al*2 if k else al)); 
        if k and lab: D.text((2,Y+1),f'{a:g}',fill=(255,255,0,255),font=f)
        a+=g
    return im
if __name__=='__main__':
    out=sys.argv[1]; R=float(sys.argv[2]); pts=[tuple(map(float,a.split(','))) for a in sys.argv[3:]]; Y=(2021,2023,2024,2025,2026); w=300; o=Image.new('RGB',(len(Y)*(w+4),len(pts)*(w+4)))
    for j,(x,y) in enumerate(pts):
        for i,yr in enumerate(Y):
            b=(x-R,y-R,x+R,y+R); o.paste(grid(crop(*b,yr,21,w),*b),(i*(w+4),j*(w+4)))
            if j==0: ImageDraw.Draw(o).text((i*(w+4)+w-40,4),str(yr),fill=(255,60,60))
    o.save(out,quality=88); print(o.size)
