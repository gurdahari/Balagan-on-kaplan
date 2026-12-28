import json,math,sys
J=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'w.json'))
def turn(a,b,c):
    t1=math.atan2(b[1]-a[1],b[0]-a[0]); t2=math.atan2(c[1]-b[1],c[0]-b[0]); return (math.degrees(t2-t1)+180)%360-180
for key,lim in (('lane',28),('line',30),('lowlane',35),('lowline',30)):
    for i,l in enumerate(J[key]):
        P=l['p']
        for a,b,c in zip(P,P[1:],P[2:]):
            t=turn(a,b,c)
            if abs(t)>lim: print(key,i,l.get('k',''),b,'turn',round(t),'len',round(math.dist(a,b),1),round(math.dist(b,c),1))
for i,o in enumerate(J['road']):
    for n,r in enumerate([o['r']]+o.get('h',[])):
        m=len(r)
        for j in range(m):
            a,b,c=r[j-1],r[j],r[(j+1)%m]; t=turn(a,b,c)
            if abs(t)>75 and min(math.dist(a,b),math.dist(b,c))<4: print('road',i,'ring',n,'pt',j,b,'turn',round(t),'len',round(math.dist(a,b),1),round(math.dist(b,c),1))
