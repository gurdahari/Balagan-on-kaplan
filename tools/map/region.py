"""Which piece of the map is built: REGION=0 the centre (default), 1 the strip along the sea. Limits, folders and special rules of every region stand here and nowhere else.
Metres of the city: x east, y north. `data` = everything that gets ground and houses, `play` = where furniture, walking lines and cars are, `own` = what this region is responsible for (the rest belongs
to its neighbour), `fetch` = lon/lat of the downloads, `relief` = the frame that topo_all.png really has: the server keeps the scale equal in degrees and so shows more in the north and south than was asked
(333 m here; 199 m in the centre, which nobody noticed when it was built: its relief points lie up to 199 m beside their place there, the measured houses held it; corrected only with a rebuild of everything). A region with a neighbour reads the neighbour's data too, as far as its own `data` reaches: so both see the same at the line between them."""
import os, math
from shapely.geometry import box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); CITY = os.path.join(HERE, '../../game/assets/city/'); S = '/tmp/claude-0/s/565722510795/scratchpad/'
SEAM = -1184.                                                # line between the regions 0 and 1, on the 32 m grid of the terrain: the ground is cut there anyway
ALL = {0: dict(name='centre', fetch=(34.7709, 32.0641, 34.7996, 32.0846), data=[(-1440, -960, 1260, 1310)], play=(-1190, -610, 1040, 1070), own=(SEAM, -610, 1040, 1070), pack=(-1440, -960, 1260, 1310), roads=(-1260, -680, 1110, 1140),
               grid=(-1440., -960., 86, 73), relief=(-1440, -960, 1260, 1310), photo=(34.7709, 32.0641, 34.7996, 32.0846), centre=(-120, 20), gis=S+'gis/', map=S+'mapdata/', work=S+'agents/city/work/', out=CITY, city=True, next=None),
       1: dict(name='beach', fetch=(34.7575, 32.0573, 34.7736, 32.0915), data=[(-2700, -1716, -1184, 2068), (-1200, -960, -1080, 1310)], play=(-2700, -1690, -1130, 2040), own=(-2700, -1716, SEAM, 2068), pack=(-2700, -1716, SEAM, 2068), roads=(-2700, -1716, -1080, 2068),
               grid=(-2816., -1792., 60, 123), relief=(-2708, -2053, -1188, 2405), photo=(34.7575, 32.0573, 34.7764, 32.0915), centre=(-1500, 500), gis=S+'agents/city/r1/gis/', map=S+'agents/city/r1/map/', work=S+'agents/city/r1/work/', out=os.path.join(HERE, 'regions/beach/'), city=False, next=0)}
# 2: the centre once more, with streets, lanes, kerbs, lamps and parked cars up to the edge of its ground. The build draws its random numbers one after the other: a larger centre would change every street in it.
# So the centre stays as it is and only what lies north and south of it is taken from here (regions.json: the first region whose `own` holds a thing gets it).
ALL[2] = dict(ALL[0], name='edge', play=(-1190, -944, 1040, 1294), own=(SEAM, -960, 1040, 1310), roads=(-1260, -960, 1110, 1310), work=S+'agents/city/r2/work/', out=os.path.join(HERE, 'regions/edge/'))
ID = int(os.environ.get('REGION', '0')); R = ALL[ID]; NEXT = ALL[R['next']] if R['next'] is not None else None
DATA = unary_union([box(*b) for b in R['data']]); PLAY = R['play']; OWN = R['own']; BOX = DATA.bounds; CENTRE = R['city']
if __name__ == '__main__':                                   # for build_all.sh: the folders of this region
    print('export GISDATA=${GISDATA:-%s} MAPDATA=${MAPDATA:-%s} WORK=${WORK:-%s} CITYOUT=${CITYOUT:-%s}' % (R['gis'], R['map'], R['work'], R['out']))
