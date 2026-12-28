"""shadow widths across a roof edge: for points along a line, brightness along the normal; prints where the shadow begins and ends"""
import air, numpy as np, sys, math
def prof(p, q, n, L0=-3., L1=7., side=1, year=2026, avg=.8):
    (x0,y0),(x1,y1)=p,q; d=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/d,(y1-y0)/d; nx,ny=(-uy*side,ux*side)
    b=(min(x0,x1)-9,min(y0,y1)-9,max(x0,x1)+9,max(y0,y1)+9); w=int((b[2]-b[0])*16); im=np.asarray(air.crop(*b,year,21,w).convert('L'),float); k=im.shape[1]/(b[2]-b[0])
    S=lambda x,y: im[min(im.shape[0]-1,max(0,int((b[3]-y)*k))),min(im.shape[1]-1,max(0,int((x-b[0])*k)))]
    out=[]
    for i in range(n):
        t=d*(i+.5)/n; v=[np.median([S(x0+ux*(t+a)+nx*s,y0+uy*(t+a)+ny*s) for a in np.linspace(-avg,avg,9)]) for s in np.arange(L0,L1,.0625)]
        out.append((t,np.array(v)))
    return np.arange(L0,L1,.0625),out
if __name__=='__main__':
    a=list(map(float,sys.argv[1:5])); n=int(sys.argv[5]); side=int(sys.argv[6]); year=int(sys.argv[7]) if len(sys.argv)>7 else 2026
    s,o=prof(a[:2],a[2:],n,side=side,year=year)
    for t,v in o:
        dark=v<70; r=[]; i=0
        while i<len(dark):
            if dark[i]:
                j=i
                while j<len(dark) and dark[j]: j+=1
                if j-i>8: r.append((round(float(s[i]),2),round(float(s[j-1]),2)))
                i=j
            else: i+=1
        print(round(t,1),r)
