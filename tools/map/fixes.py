"""Corrections to the municipal building list (heights, split footprints, outlines that are no houses). Map metres, x east, y north.
DATA ONLY: not yet used by the build. See docs/handover/city_build.md for where to plug it in. Run it to print the list of ids to drop."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); LM = os.path.join(HERE, '../../game/assets/landmarks')
# id -> dict(h, f) for the whole footprint, or dict(parts=[(polygon, h, floors)], rest=(h, floors) or None = open ground). measured=False: first reading only
FIX = {
 31064: dict(parts=[([(-397.9,18.0),(-380.2,17.7),(-380.5,55.5),(-399.2,55.6)], 49, 13)], rest=(5, 1), why='Kaplan 2: one 13-floor tower on both outlines 31064 and 36732, mean height 41 m agrees with the city; the 5 m of the low east strip are a guess', measured=True),
 43566: dict(parts=[([(-390.5,345.2),(-355.5,346.1),(-354.1,324.7),(-389.0,323.2)], 105, 28),
                    ([(-424.8,375.0),(-406.8,375.8),(-405.1,360.3),(-410.1,359.6),(-408.4,343.3),(-403.7,343.8),(-403.5,342.3),(-401.3,322.5),(-416.1,321.9)], 16, 4)], rest=None, why='Ibn Gabirol 32: tower at the back, low wing on the street, open yard between (ground must continue there)', measured=True),
 68235: dict(parts=[([(685.8,578.1),(701.0,572.1),(697.9,563.7),(703.5,561.6),(706.6,569.8),(720.3,564.8),(709.1,533.9),(674.3,546.5)], 182, 50)], rest=(14, 4), why='Begin 144: two slabs joined by a core on a podium; inset walls .3 m against coplanar faces', measured=True),
 15643: dict(h=152, f=42, why='Begin 156: the whole footprint is the tower (floor count is an estimate from the height)', measured=True),
 15670: dict(parts=[([(882.4,695.5),(867.8,716.5),(872.7,724.5),(882.0,731.0),(894.5,735.2),(898.3,729.7),(909.2,714.1),(898.6,700.7),(893.4,699.1)], 92, 25)], rest=(13, 3), why='Begin 154: tower on the southern part, podium terrace in the north-west (floors estimated)', measured=True),
 65515: dict(h=25, f=6, site=True, why='HaHashmonaim 98: bare concrete frame about 25 m high in the 2026 photo, 127 m in the city record is the plan', measured=True),
 # first readings from the 2026 aerial photo; polygons still to be corrected for the lean of the photo (about -.087,-.097 m per metre of height at 16780/16797)
 16797: dict(parts=[([(707,-470),(745,-479.5),(732.5,-526.5),(695,-517)], 160, 40)], rest=(14, 3), why='tower on the west part, roof garden on the east part; tower reaches about 12 m past the city outline in the south', measured=False),
 16780: dict(parts=[], rest=(14, 3), why='twin of 16797, 160 m tower on the west part x 702..757; polygon NOT measured, do not use yet', measured=False),
 43377: dict(parts=[], rest=(14, 3), why='Dizengoff 102: 108 m tower on the east part (about x -1127..-1091), podium with pool x -1149..-1129; polygon NOT measured', measured=False),
 31784: dict(parts=[], rest=(8, 2), why='King George 38: 51 m tower on the south-west part, low flat part x -1066..-1046, y 5..24; polygon NOT measured', measured=False),
 23817: dict(h=100, f=28, why='whole footprint is a tower, mean surface height 85 m, photo agrees (floors estimated)', measured=True),
 28897: dict(h=100, f=28, why='tower on the whole footprint in the photo, outside the play area (floors estimated)', measured=False),
 68154: dict(h=141, f=36, why='tower in the photo, outside the play area (floors estimated)', measured=False),
 68156: dict(h=141, f=36, why='tower in the photo, outside the play area (floors estimated)', measured=False),
 69370: dict(h=8, f=2, why='common base under 68154 and 68156, 24 m in the game (height is a guess)', measured=False),
 16732: dict(parts=[], rest=(10, 2), why='87 m slab on the north part, terrace in the south, outside the play area; polygon NOT measured', measured=False),
}
MERGED = {36732: 31064}                                     # outline lies inside the other one: drop it
# general rule: dsm_max > 45 and gova_simplex_2019 > 45 and dsm_mean > .25*dsm_max while the floor count gives less than half -> take dsm_max-3. Right as they are in the game:
RULE_EXCEPT = {31607, 23976, 7510, 66150, 19151, 43128, 29495, 51322}
# roofs, slabs and shade structures, no solid houses (coordinator's list): generate nothing. 36633 = museum link, stands in the Habima models
NOT_SOLID = {36166, 36738, 43568, 43569, 1743, 1759, 5540, 5541, 5647, 66347, 36141, 36142, 36143}
GONE = {43569, 43568, 36633}
TRIM_WEST = {44258: -56, 68762: -56, 68764: -56}            # outlines about 3 m too wide on the west: real facade at this x
CHECK = {68714: 'game 134 m, surface model 25 m, but the 2026 photo shows a high tower with a crane still on its roof: keep', 15733: 'game 86 m, photo shows a concrete frame with cranes: mark as site', 43895: 'open concrete frame on the footprint, building site', 29428: 'court house, 7.6 m in the game, tower part belongs to 71216'}
def replaced():
    """numeric ids listed in meta.replaces of every registered landmark pack (the game itself honours only the names, so these houses are drawn twice today)"""
    ids = set(); ix = json.load(open(os.path.join(LM, 'index.json')))
    for n in (ix if isinstance(ix, list) else ix.get('packs') or list(ix)):
        f = os.path.join(LM, n+'.pack.json')
        if not os.path.exists(f): print('no pack', n); continue
        for r in (json.load(open(f)).get('meta') or {}).get('replaces') or []:
            if isinstance(r, int) or str(r).isdigit(): ids.add(int(r))
    return ids
def drop(): return replaced() | GONE | NOT_SOLID | set(MERGED)
if __name__ == '__main__': d = drop(); print(len(d), 'ids to drop', sorted(d)); print('measured', [k for k, v in FIX.items() if v['measured']], 'open', [k for k, v in FIX.items() if not v['measured']])
