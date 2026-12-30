"""Writes game/data/center.js: every shop of Dizengoff Center with its front, its room and its look, from center_plan.py and center_shops.py."""
import json, math, os, sys
import center_plan as C
HERE = os.path.dirname(os.path.abspath(__file__)); U, _ = C.place(); R = []
for i, u in enumerate(U):
    x, y = (u.a[0]+u.c[0])/2, (u.a[1]+u.c[1])/2; s = u.s; yaw = math.atan2(u.n[0], -u.n[1])
    R.append([u.key, u.b, u.k, s['kind'], s['he'], s['en'], s['sign'], s['bg'], s['fg'], int(s['open']), round(x-C.OX, 2), round(u.z, 2), round(C.OY-y, 2), round(yaw, 4), round(u.W, 2), round(u.w, 2), round(u.d, 2), int(u.street), 'street' if u.street else u.edge])
for b, v in C.STALLS.items():
    for k, w in v.items():
        for q in w.split(): s = C.SHOPS[q]; R.append([q, b, k, s['kind'], s['he'], s['en'], s['sign'], s['bg'], s['fg'], 2])
f = os.path.join(HERE, '..', '..', 'game', 'data', 'center.js'); open(f, 'w', encoding='utf8').write('// The shops of Dizengoff Center, December 2026. Made by tools/landmarks/center_data.py, do not edit by hand.\n// key, building, floor (-1 0 1 2), kind of room, name he, en, what stands on the sign, board, letters, open (0 lit window, 1 yes, 2 stall in the open), middle of the front x h z from the origin of the place, yaw, width of the front, width and depth of the room, own door to the street, edge of the plan\nexport const ORIGIN = '+json.dumps([C.OX, C.OY, C.H0])+';\nexport const SHOPS = [\n'+',\n'.join('  '+json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in R)+'\n];\n')
print(len(R), 'shops', os.path.getsize(f)//1024, 'kB')
