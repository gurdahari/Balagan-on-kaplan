import sys, os, time
import pyarrow as pa, pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.parquet as pq
import pyarrow.fs as fs
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import region      # REGION=1 python fetch_overture.py [folder]
out=sys.argv[1] if len(sys.argv)>1 else region.R['map']; os.makedirs(out,exist_ok=True)
W,S,E,N = region.R['fetch']
REL='release/2026-12-16.0'
kw=dict(anonymous=True, region='us-west-2')
from urllib.parse import urlparse
p=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
if p:
    u=urlparse(p); po={'scheme':u.scheme or 'http','host':u.hostname,'port':u.port}
    if u.username: po['username']=u.username; po['password']=u.password or ''
    kw['proxy_options']=po
try:
    s3=fs.S3FileSystem(tls_ca_file_path='/root/.ccr/ca-bundle.crt', **kw)
except TypeError as e:
    print('no tls arg',e); s3=fs.S3FileSystem(**kw)
def get(theme,typ):
    t=time.time()
    path=f'overturemaps-us-west-2/{REL}/theme={theme}/type={typ}/'
    d=ds.dataset(path, filesystem=s3, format='parquet')
    f=(pc.field('bbox','xmin')<E)&(pc.field('bbox','xmax')>W)&(pc.field('bbox','ymin')<N)&(pc.field('bbox','ymax')>S)
    tb=d.to_table(filter=f,columns=[c for c in d.schema.names if c not in('phones','emails')])      # nobody's telephone or mail address
    pq.write_table(tb, f'{out}/{typ}.parquet')
    print(theme,typ,tb.num_rows, round(time.time()-t,1),'s', flush=True)
for th,ty in [('buildings','building'),('buildings','building_part'),('transportation','segment'),('transportation','connector'),('base','land_use'),('base','land'),('base','water'),('base','infrastructure'),('places','place'),('addresses','address')]:
    try: get(th,ty)
    except Exception as e: print('ERR',th,ty,repr(e)[:400], flush=True)
