"""Driving directions of the streets: Overture's one-way signs, corrected by the municipality's street layer (507: k_kivun 1 = along the line, 2 = against it, 0 = both ways
or two carriageways) and, inside the traced regions, by the painted lanes."""
import math, collections
from shapely import STRtree
import gis
def heading(g, s): a = g.interpolate(max(0, s-1.5)); b = g.interpolate(min(g.length, s+1.5)); return math.atan2(b.y-a.y, b.x-a.x)
def turn(a, b): return abs((math.degrees(a-b)+180) % 360-180)
def fix(roads, TR, area):
    """sets fw / bw of every drivable street; prints what changed"""
    MS = [a for a in gis.layer(507) if a['g'].length > 6]; mt = STRtree([a['g'] for a in MS]); LN = TR['lane']; lt = STRtree([l['g'] for l in LN]) if LN else None; REG = TR['REG']
    S = [r for r in roads if r['lanes'] > 0 and r['k'] not in ('motorway', 'service') and r['g'].length >= 8 and r['g'].intersects(area)]; st = STRtree([r['g'] for r in S]); done = []
    def twin(r):                                             # the other carriageway of the same street runs beside it
        p = r['g'].interpolate(.5, normalized=True); h = heading(r['g'], r['g'].length/2)
        for j in st.query(p.buffer(26)):
            o = S[j]
            if o is not r and o['g'].distance(p) < 26 and turn(heading(o['g'], o['g'].project(p)), h) > 140: return True
        return False
    for r in S:
        g = r['g']; votes = collections.Counter(); same = opp = 0
        for f in (.2, .35, .5, .65, .8):
            s = g.length*f; p = g.interpolate(s); h = heading(g, s); best = None
            for j in mt.query(p.buffer(12)):
                m = MS[j]['g']; d = m.distance(p); a = turn(heading(m, m.project(p)), h)
                if d < 12 and min(a, 180-a) < 25 and (best is None or d < best[0]): best = (d, MS[j]['k_kivun'], a < 90)
            if best: votes[best[1:]] += 1
            if lt is not None and REG.contains(p):
                for j in lt.query(p.buffer(9)):
                    q = LN[j]['g']
                    if q.distance(p) < 9: a = turn(heading(q, q.project(p)), h); same += a < 30; opp += a > 150
        now = 'two' if r['fw'] and r['bw'] else 'fwd' if r['fw'] else 'bwd'; new = None
        if votes:
            k, along = votes.most_common(1)[0][0]
            if k in (1, 2): new = 'fwd' if (k == 1) == along else 'bwd'
        t = '' if not same+opp else 'fwd' if opp <= .2*same else 'bwd' if same <= .2*opp else 'two'
        if t in ('fwd', 'bwd'): new = t
        elif t == 'two': new = None
        if new and new != now and not twin(r): r['fw'], r['bw'] = new != 'bwd', new != 'fwd'; done.append((r['name'] or r['k'], now, new, round(g.centroid.x), round(g.centroid.y)))
    print('directions corrected', len(done), done)
