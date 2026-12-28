"""python sh.py out.png frame(h|m) x y z tx ty tz [fov] [hours]     h = theatre axes, m = map metres; page model viewer, model id from last build.  -c = city page"""
import sys, json, math, urllib.request
a = sys.argv[1:]; city = '-c' in a; a = [q for q in a if q != '-c']; out, fr = a[:2]; v = [float(q) for q in a[2:]]
SW = (-705.5, -28.3); AX = math.radians(-13.62); O2 = (-630.2, 33.3); A2 = math.radians(-13.308); glo = lambda u, w: (SW[0]+u*math.cos(AX)-w*math.sin(AX), SW[1]+u*math.sin(AX)+w*math.cos(AX)); gl2 = lambda u, w: (O2[0]+u*math.cos(A2)-w*math.sin(A2), O2[1]+u*math.sin(A2)+w*math.cos(A2))
p, t = v[:3], v[3:6]; fov = v[6] if len(v) > 6 else 45; hr = v[7] if len(v) > 7 else 10.5
if fr in 'hc': G = glo if fr == 'h' else gl2; p = [*G(*p[:2]), p[2]]; t = [*G(*t[:2]), t[2]]
if city: cam = [p[0], p[2], -p[1], t[0], t[2], -t[1]]
else:
    id_ = {'h':'habima','c':'heichal'}.get(fr, fr)
    if fr == 'm': id_ = open('cur').read().strip()
    o = json.load(open(f'/home/user/balagan/game/assets/landmarks/{id_}.pack.json'))['meta']['origin']; cam = [p[0]-o[0], p[2], -(p[1]-o[1]), t[0]-o[0], t[2], -(t[1]-o[1])]
u = f'http://localhost:8795/shot?out={__import__("os").path.abspath(out)}&cam='+','.join(f'{c:.2f}' for c in cam)+f',{fov},{hr},clear'; print(urllib.request.urlopen(u, timeout=110).read().decode()[:600])
