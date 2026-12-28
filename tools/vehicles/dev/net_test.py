import sys, time
sys.path.insert(0, '/home/user/balagan/tools/vehicles'); sys.path.append('/tmp/claude-0/s/565722510795/scratchpad/work/venv/lib/python3.13/site-packages')
t=time.time()
from geom import *; from bodyshape import *; from panels import *; from carnet import *; import preview as pv, cars
spec = getattr(cars, sys.argv[1] if len(sys.argv) > 1 else 'SEDAN')
n = Net(spec); print('net', time.time()-t)
for k, v in n.p.items():
    if hasattr(v, 'area'): print(k, v.geom_type, round(v.area, 4), len(v.interiors) if v.geom_type == 'Polygon' else '')
d = n.debug(); me = dense(n.f, -1.6, 1.5, nu=160, nv=90, cap=40); print('dense', time.time()-t)
wh = Mesh()
st = pv.Stage(720, 440, 12, 'street'); st.add(me.arrays(), colors={0: (.10, .14, .20)}); st.add(d.arrays())
fs = []
for i, (az, el, dd, fov, tg) in enumerate([(38, 9, 7.2, 34, (0, .65, 0)), (142, 12, 7.2, 34, (0, .65, 0)), (90, 3, 11, 25, (0, .7, 0)), (12, 14, 5.5, 30, (0, .6, 1))]):
    fs.append(st.shoot(pv.SCR + '/n%d.png' % i, az, el, dd, tg, fov))
pv.sheet(fs, pv.SCR + '/net.png'); print('done', time.time() - t)
