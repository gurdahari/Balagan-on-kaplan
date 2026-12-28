"""cam3: camera from facade boundaries with roof and ground rows (all in px). fit(points, W, Hpic) points: (x,y,px,roof_row,ground_row,H or None)"""
import numpy as np, math
from scipy.optimize import least_squares
def fit(P,W=1280,Hp=960,guess=(-480,960),fr=(.6,2.2),Hroof=(21,2.),c=(7.5,2.),hor=(451,25),verbose=1):
    best=None
    def model(q,x,y):
        cx,cy,h,f=q[:4]; dx,dy=x-cx,y-cy; fw=dx*math.sin(h)+dy*math.cos(h); rt=dx*math.cos(h)-dy*math.sin(h); return W/2+f*W*rt/max(fw,1.),max(fw,1.)
    def res(q):
        r=[]
        for x,y,px,ro,gr in P:
            p,z=model(q,x,y); r.append((p-px)/8)
            if ro is not None: r.append((q[6]-(q[5]-q[4])*q[3]*W/z-ro)/10)
            if gr is not None: r.append((q[6]+q[4]*q[3]*W/z-gr)/12)
        r+=[(q[4]-c[0])/c[1],(q[5]-Hroof[0])/Hroof[1],(q[6]-hor[0])/hor[1]]
        return r
    for f0 in (.75,1.,1.4,1.9):
        for g in ((0,0),(10,-15),(-15,15)):
            x0=[guess[0]+g[0],guess[1]+g[1],math.radians(165),f0,c[0],Hroof[0],hor[0]]
            s=least_squares(res,x0,loss='soft_l1')
            if best is None or s.cost<best.cost: best=s
    q=best.x; print(f'cost {best.cost:.2f} camera {q[0]:.0f},{q[1]:.0f} heading {math.degrees(q[2])%360:.0f} focal {q[3]:.2f}W ({q[3]*36:.0f} mm eq) eye {q[4]:.1f} m, roof {q[5]:.1f} m, horizon {q[6]:.0f}')
    if verbose:
        for x,y,px,ro,gr in P:
            p,z=model(q,x,y); print(f'   ({x},{y}) px {px} model {p:.0f}  roof {ro} model {q[6]-(q[5]-q[4])*q[3]*W/z:.0f}  dist {z:.0f}')
    return q
if __name__=='__main__':
    rows={55:(-32,693),178:(25,665),345:(100,640),555:(187,600),585:(200,592)}
    hyp={'A 78|76|74|72|70 whole row to the boulevard':[(948,55),(935,178),(914,345),(850,585)],
         'B 78|76|74 then wrapped 72':[(948,55),(935,178),(914,345),(893,585)],
         'C 78|76|74, end at 555':[(948,55),(935,178),(914,345),(893,555)],
         'D row after David HaMelech: 66-68 | 64':[(803,55),(770,345),(752,585)],
         'E 78 | 76+74 | 72':[(948,55),(935,178),(893,555),(874,585)]}
    for n,l in hyp.items(): print(n); fit([(-447,y,px,*rows[px]) for y,px in l],guess=(-482,960 if 'D' not in n else 850))
