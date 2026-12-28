"""palette.json: typical colours per era. Tones marked n>0 were measured in photos (n = houses), n=0 are from knowledge. Shares are estimates."""
import json, glob, os
OUT = '/home/user/balagan/tools/facades/survey/'
R = [r for f in glob.glob(OUT + '*.json') if os.path.basename(f) != 'palette.json' for r in json.load(open(f)) if isinstance(r, dict)]
P = [r for r in R if str(r.get('basis', '')).startswith('photo') and r.get('wall')]
T = [r for r in R if r.get('wall') and not str(r.get('basis', '')).startswith('photo')]

def near(era, tones, tol=26):
    """how many photo houses of the era have this wall tone as their closest one (each house counts once)"""
    n = [0] * len(tones); miss = []
    for r in P:
        if r.get('era') != era: continue
        d = [max(abs(x - y) for x, y in zip(r['wall'], t[1])) for t in tones]; j = d.index(min(d))
        if d[j] <= tol: n[j] += 1
        else: miss.append((r['addr'], r['wall']))
    return n, miss

# name, rgb, share. Shares per list add up to 1
W = dict(
 eclectic=[('pale yellow', (236, 221, 172), .24), ('cream', (233, 218, 186), .22), ('off-white', (235, 228, 212), .18), ('faded pink', (224, 192, 172), .14), ('peach / light terracotta', (208, 160, 130), .08), ('pale green', (198, 206, 188), .06), ('white', (240, 238, 231), .05), ('pale blue-grey', (196, 206, 210), .03)],
 international=[('restored white', (236, 236, 233), .34), ('old off-white', (233, 230, 223), .26), ('cream', (230, 219, 198), .14), ('dirty light grey', (172, 170, 166), .13), ('sand', (212, 197, 168), .07), ('pale yellow', (234, 218, 170), .03), ('faded pink', (224, 196, 180), .03)],
 b50=[('off-white', (234, 230, 221), .33), ('cream', (231, 222, 204), .24), ('yellow-beige', (225, 208, 183), .18), ('light grey', (196, 192, 184), .11), ('sooty brown-grey', (156, 147, 138), .06), ('restored white', (238, 238, 234), .05), ('pale green or pink', (206, 204, 188), .03)],
 b70=[('grey spray render', (190, 185, 176), .30), ('off-white', (229, 223, 210), .24), ('beige', (212, 198, 172), .18), ('light concrete', (198, 194, 186), .10), ('white', (236, 234, 228), .08), ('brown strips or tiles', (150, 126, 104), .06), ('cream', (230, 218, 192), .04)],
 b90=[('sawn limestone', (222, 206, 176), .32), ('off-white', (233, 226, 211), .24), ('white', (238, 236, 230), .20), ('cream', (230, 217, 188), .13), ('light grey', (204, 200, 192), .07), ('peach', (226, 200, 180), .04)],
 new=[('white', (236, 235, 231), .58), ('light grey', (206, 204, 199), .17), ('off-white', (230, 224, 211), .14), ('anthracite parts', (96, 95, 95), .07), ('light stone', (219, 206, 182), .04)],
 tower=[('white bands, frames or grid', (238, 239, 236), .52), ('light beige bands', (227, 220, 206), .16), ('light grey', (200, 201, 196), .16), ('blue-grey glass skin', (116, 150, 178), .11), ('warm stone', (212, 197, 184), .05)],
 office=[('light plaster or stone', (229, 223, 213), .30), ('beige concrete', (216, 199, 175), .18), ('light grey', (196, 194, 190), .18), ('brown-grey', (142, 122, 114), .12), ('white cladding', (238, 236, 231), .12), ('worn brown-beige', (190, 163, 140), .06), ('dark brown', (134, 103, 90), .04)],
 stone=[('local sandstone', (206, 176, 136), .45), ('cream render', (232, 220, 194), .30), ('white wash', (238, 235, 226), .15), ('brick red', (168, 86, 64), .10)],
)
E = dict(
 trim=dict(eclectic=[('white mouldings', (242, 240, 233), .62), ('cream', (232, 220, 194), .22), ('same as the wall', None, .16)],
   international=[('same as the wall', None, .72), ('white', (238, 238, 235), .16), ('dark steel frames', (48, 48, 50), .07), ('grey-green', (120, 128, 118), .05)],
   b50=[('same as the wall', None, .44), ('white plastic panels', (240, 240, 238), .34), ('lighter slab edge', (236, 230, 218), .12), ('brown-grey', (110, 103, 97), .10)],
   b70=[('exposed slab edge, light grey', (204, 200, 192), .46), ('white panels', (238, 238, 235), .28), ('brown strip', (146, 116, 92), .14), ('same as the wall', None, .12)],
   b90=[('white bands', (240, 239, 234), .55), ('same as the wall', None, .30), ('light stone', (224, 210, 184), .15)],
   new=[('dark grey metal', (74, 75, 78), .46), ('white', (238, 238, 236), .30), ('wood-look slats', (156, 114, 78), .14), ('anodised aluminium', (160, 162, 164), .10)],
   tower=[('dark glass between the bands', (72, 78, 88), .62), ('grey aluminium', (110, 118, 128), .26), ('bronze', (96, 84, 72), .12)],
   office=[('dark brown window strips', (76, 64, 58), .45), ('grey aluminium', (150, 152, 154), .35), ('white', (236, 234, 229), .20)]),
 shutters=dict(eclectic=[('green wooden leaves', (74, 98, 78), .34), ('brown wood', (122, 84, 58), .24), ('white or cream wood', (232, 226, 210), .26), ('grey-blue', (118, 134, 142), .16)],
   international=[('white plastic roller', (238, 239, 236), .52), ('old cream or grey plastic', (208, 202, 190), .22), ('grey aluminium', (164, 166, 166), .10), ('wooden slats, brown', (136, 98, 68), .10), ('grey-green wood', (128, 138, 124), .06)],
   b50=[('white plastic roller or panels', (238, 239, 236), .64), ('yellowed plastic', (216, 207, 186), .18), ('grey', (172, 172, 168), .10), ('brown', (128, 98, 74), .08)],
   b70=[('white plastic', (236, 236, 232), .52), ('yellowed plastic', (214, 204, 182), .22), ('grey', (170, 170, 166), .14), ('brown', (120, 92, 72), .12)],
   b90=[('white', (238, 238, 235), .66), ('aluminium', (172, 174, 174), .22), ('beige', (218, 208, 186), .12)],
   new=[('dark grey aluminium', (86, 87, 90), .48), ('light grey aluminium', (184, 186, 186), .32), ('white', (238, 238, 236), .20)]),
 railing=dict(eclectic=[('black or dark green wrought iron', (44, 50, 48), .60), ('white balusters', (238, 235, 226), .40)],
   international=[('solid wall, no railing', None, .62), ('steel tubes in white or grey', (206, 208, 206), .20), ('dark thin bars', (62, 62, 62), .18)],
   b50=[('solid wall or closed by panels', None, .52), ('thin upright steel bars, dark', (72, 68, 64), .24), ('thin steel bars, white or grey', (206, 206, 202), .24)],
   b70=[('solid concrete or rendered', None, .58), ('brown or black flat bars', (78, 66, 58), .24), ('white bars', (222, 222, 218), .18)],
   b90=[('solid with a tube on top', None, .50), ('white tubes', (232, 232, 230), .30), ('glass', (176, 196, 200), .20)],
   new=[('clear glass', (182, 202, 206), .56), ('dark grey flat bars', (70, 71, 74), .34), ('solid', None, .10)]),
 door=dict(eclectic=[('brown or dark green wood with glass and iron grille', (92, 70, 52), .70), ('grey steel', (120, 122, 122), .30)],
   international=[('wood and glass, varnished', (124, 84, 54), .40), ('white or grey steel with narrow glass', (206, 206, 202), .34), ('dark steel frame, restored', (48, 48, 50), .26)],
   b50=[('anodised aluminium with glass', (166, 166, 162), .46), ('white aluminium', (232, 232, 228), .26), ('brown aluminium or wood', (108, 80, 60), .28)],
   b70=[('anodised aluminium with glass', (160, 160, 156), .50), ('brown aluminium', (94, 72, 58), .32), ('white aluminium', (230, 230, 226), .18)],
   b90=[('white aluminium with glass', (234, 234, 231), .55), ('bronze aluminium', (104, 86, 70), .25), ('aluminium', (168, 170, 170), .20)],
   new=[('dark grey frame, full glass', (62, 63, 66), .78), ('wood look', (148, 108, 74), .22)]),
)
def pack(l, n=None): return [dict(name=t[0], rgb=list(t[1]) if t[1] else None, share=t[2], **({'photos': n[j]} if n else {})) for j, t in enumerate(l)]
out = {'about': 'Typical colours per era, sRGB 0-255 as seen in even daylight. "photos" = houses of that era whose main wall was measured in a photo and is closest to this tone (each house counts once). All shares are estimates from general knowledge steered by the few photos, not counts. rgb null = same colour as the wall.', 'sure': False, 'eras': {}}
for era, l in W.items():
    assert abs(sum(x[2] for x in l) - 1) < 1e-6, era
    n, miss = near(era, l); d = dict(photo_houses=sum(1 for r in P if r.get('era') == era), aerial_tones=sum(1 for r in T if r.get('era') == era), wall=pack(l, n))
    if miss: d['other_measured'] = [dict(addr=a, rgb=c) for a, c in miss]
    for k, v in E.items():
        if era in v: assert abs(sum(x[2] for x in v[era]) - 1) < 1e-6, (k, era); d[k] = pack(v[era])
    out['eras'][era] = d
out['measured'] = [dict(id=r.get('id'), addr=r['addr'], era=r.get('era'), wall=r['wall'], wall2=r.get('wall2'), renovated=r.get('renovated')) for r in sorted(P, key=lambda r: (r.get('era') or '', r['addr']))]
out['wear'] = {'share of clearly renovated houses': {'eclectic': .55, 'international': .40, 'b50': .15, 'b70': .08, 'b90': .05}, 'sure': False}
out['accents'] = {'measured': {'green cycle lane': [92, 140, 96], 'sandstone garden wall': [198, 166, 126]}, 'sure': False}
json.dump(out, open(OUT + 'palette.json', 'w'), ensure_ascii=False, indent=1)
print({e: (d['photo_houses'], [(x['name'][:14], x['photos']) for x in d['wall']]) for e, d in out['eras'].items()})
