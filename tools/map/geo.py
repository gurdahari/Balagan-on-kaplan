import math, pyarrow.parquet as pq
from shapely import wkb
from shapely.ops import transform
import os
D=os.environ.get('MAPDATA','/tmp/claude-0/s/565722510795/scratchpad/mapdata/')
W=os.environ.get('WORK','/tmp/claude-0/s/565722510795/scratchpad/work/')          # intermediate pickles
OUT=os.environ.get('CITYOUT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../game/assets/city/'))
LAT0,LON0=32.0728,34.7862
KX=math.cos(math.radians(LAT0))*111319.49; KY=110902.0
def proj(x,y,z=None):
    return ((x-LON0)*KX, (y-LAT0)*KY)
def load(t):
    tb=pq.read_table(D+t+'.parquet'); rows=tb.to_pylist()
    for r in rows: r['g']=transform(proj, wkb.loads(r['geometry'])); r['geometry']=None
    return rows
def name(r):
    n=r.get('names'); return n.get('primary') if n else None

import shapely
def cut(g,x0,y0,x1,y1):
    """fast clip to a rectangle, with the exact but slower way as a fallback"""
    try: q=shapely.clip_by_rect(g,x0,y0,x1,y1)
    except shapely.errors.GEOSException: q=shapely.make_valid(g).intersection(shapely.box(x0,y0,x1,y1))
    return q if q.is_empty or q.is_valid else shapely.make_valid(q)
