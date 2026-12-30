"""Builds the things pack: python build.py make [names]  |  labels  |  pack  |  check  |  list
make   models the named items (default: all) into the cache, two at a time
labels draws things.webp
pack   collects the cache into game/assets/things/things.pack.json
add    models the named items and appends them to the pack that is there (no uv, no parts), the rest stays bit for bit
Items live in guns.py police.py melee.py bottles.py street.py protest.py daily.py food.py head.py body.py medic.py; needs numpy, scipy, shapely, numba, mapbox_earcut, pillow."""
import os, sys, json, pickle, time
os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, '..'))
import numpy as np, importlib
import kit, labels
from bake import ITEMS, ALIAS, UNIT, compile_item, lie, qrot
from pack import write_pack, read_pack
WORK = os.environ.get('BALAGAN_THINGS_WORK', '/tmp/claude-0/s/565722510795/scratchpad/things'); CACHE = os.path.join(WORK, 'cache'); OUT = os.path.join(HERE, '../../game/assets/things')
MODULES = ['guns', 'police', 'melee', 'bottles', 'street', 'protest', 'daily', 'food', 'head', 'body', 'medic', 'bikes', 'scenes', 'moving', 'body']
for _m in MODULES:
    if os.path.exists(os.path.join(HERE, _m + '.py')): importlib.import_module(_m)
MATERIALS = ['matte', 'tint', 'sheet', 'polished_metal', 'dark_metal', 'label', 'fabric', 'rubber', 'glass', 'glow', 'plastic', 'wood', 'food', 'leather', 'screen']


def safe(name):
    try: return make(name)
    except Exception as e: import traceback; f = traceback.extract_tb(e.__traceback__); f = [x for x in f if 'things' in x.filename][-3:]; return f'!! {name}: {type(e).__name__} {e} ' + ' < '.join(f'{os.path.basename(x.filename)}:{x.lineno}' for x in f[::-1])


def make(name):
    t = time.time(); r = {'lod': []}
    for lo in (False, True):
        a, o = compile_item(name, lo); r['lod'].append(a)
        if not lo:
            P = a['p'].astype(float) * UNIT; lo_, hi = P.min(0), P.max(0); d = ITEMS[name]; tip = o.tip if o.tip is not None else (0, float(hi[1]), 0); c, h = (lo_ + hi) / 2, (hi - lo_) / 2
            if o.box is not None: c, h = np.array(o.box[0], float), np.array(o.box[1], float)
            k = d['col'].split(':'); ax = k[1] if len(k) > 1 else 'y'
            if k[0] == 'ball': h = np.full(3, h.max())
            if k[0] == 'cyl': i = 'xyz'.index(ax); q = max(h[j] for j in range(3) if j != i); h = np.array([h[j] if j == i else q for j in range(3)])
            col = dict(t=k[0], c=c.tolist(), h=h.tolist()); col.update({'ax': ax} if k[0] == 'cyl' and ax != 'y' else {})
            mt = {**d['meta'], **o.meta}; st = mt.pop('stand', None); rest = lie(P) if st is None else [0, 0, 0, 1, float(-lo_[1])] if st is True else list(st)
            r['meta'] = dict(rest=rest, box=lo_.tolist() + hi.tolist(), mass=d['mass'], col=col, grip2=None if o.grip2 is None else list(map(float, o.grip2)), tip=list(map(float, tip)), tags=d['tags'], **mt)
    os.makedirs(CACHE, exist_ok=True); fn = f'{CACHE}/{name}.pkl'; pickle.dump(r, open(fn + '.tmp', 'wb')); os.replace(fn + '.tmp', fn); a, b = r['lod']
    return f"{name:18s} {len(a['ix']) // 3:5d} t {len(a['p']):5d} v | {len(b['ix']) // 3:4d} t {len(b['p']):4d} v | {np.round((np.array(r['meta']['box'][3:]) - r['meta']['box'][:3]) * 100, 1)} cm {time.time() - t:.1f}s"


def rnd(x, k=4):
    if isinstance(x, dict): return {a: rnd(b, k) for a, b in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)): return [rnd(b, k) for b in x]
    if isinstance(x, (bool, np.bool_)): return bool(x)
    if isinstance(x, (float, np.floating)): return round(float(x), k)
    if isinstance(x, np.integer): return int(x)
    return x


NOTES = {
    'unit': 'position in metres = p * unit', 'space': '+Y up along the gripped axis towards the thumb, +Z where the stretched fingers point, +X out of the palm of the right hand; origin = centre of the grip, worn things: the joint named in `at`',
    'lod': 'v0, nv: range in p n c m uv; i0, ni: range in ix (values relative to v0); g0: number of indices before the first glass triangle',
    'parts': 'moving parts are contiguous sub-ranges of lod[0] at rest (v0, i0 absolute; index values relative to lod[0].v0). slide: move along axis by travel; turn: rotate about axis through pivot by angle (radians)',
    'rest': 'x y z w height: turned by this quaternion and with its origin this high above the floor the thing lies or stands by itself', 'of': 'same model as another item (same lod ranges), points have to be turned by `turn` (quaternion) and then shifted by `shift`',
    'uv': 'only for the vertices of material 2, 5 and 14, in their order. v = 0 at the bottom of the picture. material 5: rectangle in things.webp, colour = texture * c. material 2: 0..1 over the printed sheet, front and back both upright', 'c': 'sRGB, ambient occlusion multiplied in'}


def pack(names=None):
    B = {k: [] for k in ('p', 'n', 'c', 'm', 'uv', 'ix')}; nv = ni = 0; items = {}; seen = {}
    for name in ITEMS:
        fn = f'{CACHE}/{name}.pkl'
        if not os.path.exists(fn) or (names and name not in names): continue
        r = pickle.load(open(fn, 'rb')); L = []
        for a in r['lod']:
            key = b''.join(a[k].tobytes() for k in B)
            if key in seen: v0, i0 = seen[key]
            else:
                v0, i0 = nv, ni; seen[key] = (v0, i0); nv += len(a['p']); ni += len(a['ix'])
                for k in B: B[k].append(a[k])
            L.append(dict(v0=v0, nv=len(a['p']), i0=i0, ni=len(a['ix']), g0=a['g0']))
        q = r['lod'][0]['parts']; m = dict(r['meta']); it = dict(lod=L, **m)
        if q: it['parts'] = {k: {**p, 'v0': p['v0'] + L[0]['v0'], 'i0': p['i0'] + L[0]['i0']} for k, p in q.items()}
        items[name] = rnd(it)
    for name, a in ALIAS.items():
        if a['of'] not in items: continue
        it = {k: v for k, v in items[a['of']].items() if k not in ('parts', 'neck', 'at', 'rest')}; T = lambda p: qrot(a['turn'], p) + a['shift']; b = np.array(it['box']); P = T(np.array([[b[3 * i], b[3 * j + 1], b[3 * k + 2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])); c = dict(it['col']); c['c'] = T(c['c']); h = np.abs(qrot(a['turn'], np.eye(3) * c['h'])).sum(0); c['h'] = h
        if c['t'] == 'cyl': c['ax'] = 'xyz'[int(np.argmax(np.abs(qrot(a['turn'], np.eye(3)['xyz'.index(c.get('ax', 'y'))]))))]
        q, r = np.array(items[a['of']]['rest'][:4]), np.array(a['turn']) * [-1, -1, -1, 1]; q = np.r_[q[3] * r[:3] + r[3] * q[:3] + np.cross(q[:3], r[:3]), q[3] * r[3] - q[:3] @ r[:3]]; rest = [*q, items[a['of']]['rest'][4] - qrot(q, a['shift'])[1]]
        it.update({**dict(box=np.r_[P.min(0), P.max(0)], col=c, tip=T(it['tip']), grip2=None if it['grip2'] is None else T(it['grip2']), rest=rest, of=a['of'], turn=a['turn'], shift=a['shift']), **a['meta']}); items[name] = rnd({k: v for k, v in it.items() if v is not None or k == 'grip2'})
    os.makedirs(OUT, exist_ok=True); fn = os.path.join(OUT, 'things.pack.json'); B = {k: np.concatenate(v) for k, v in B.items()}
    write_pack(fn, {'version': 1, 'unit': UNIT, 'labels': 'things.webp', 'materials': MATERIALS, 'notes': NOTES, 'items': items}, {**B, 'uv': B['uv'][np.isin(B['m'], (2, 5, 14))]})
    print(len(items), 'items,', nv, 'vertices,', ni // 3, 'triangles,', round(os.path.getsize(fn) / 1e6, 3), 'MB'); return items


def add(names):
    fn = os.path.join(OUT, 'things.pack.json'); m, b = read_pack(fn); B = {k: [v] for k, v in b.items()}; nv, ni = len(b['p']), len(b['ix'])
    for name in names:
        print(make(name)); r = pickle.load(open(f'{CACHE}/{name}.pkl', 'rb')); L = []; assert not r['lod'][0]['parts'], name; name in m['items'] and print(name, 'replaced (its old vertices stay in the file until the next full pack)')
        for a in r['lod']:
            L.append(dict(v0=nv, nv=len(a['p']), i0=ni, ni=len(a['ix']), g0=a['g0'])); nv += len(a['p']); ni += len(a['ix'])
            for k in B:
                B[k].append((a['uv'][np.isin(a['m'], (2, 5, 14))] if k == 'uv' else a[k]).astype(b[k].dtype))     # only printed vertices carry uv in the file
        m['items'][name] = rnd(dict(lod=L, **r['meta']))
    write_pack(fn, m, {k: np.concatenate(v) for k, v in B.items()}); print(len(m['items']), 'items', round(os.path.getsize(fn) / 1e6, 3), 'MB')


def check():
    m, b = read_pack(os.path.join(OUT, 'things.pack.json')); bad = 0
    def say(*a):
        nonlocal bad; bad += 1; print('  !!', *a)
    n = b['n'].astype(float); l = np.linalg.norm(n, axis=1) / 127
    if (np.abs(l - 1) > .02).any(): say('normals not unit length', int((np.abs(l - 1) > .02).sum()))
    if b['m'].max() > 14: say('material id')
    for name, it in m['items'].items():
        for i, q in enumerate(it['lod']):
            ix = b['ix'][q['i0']:q['i0'] + q['ni']].astype(int); p = b['p'][q['v0']:q['v0'] + q['nv']].astype(float) * m['unit']; mt = b['m'][q['v0']:q['v0'] + q['nv']]; T = ix.reshape(-1, 3)
            if len(ix) == 0 or ix.max() >= q['nv'] or q['i0'] + q['ni'] > len(b['ix']): say(name, i, 'indices out of range'); continue
            if len(np.unique(ix)) != q['nv']: say(name, i, 'unused vertices')
            if (mt[T] != mt[T[:, :1]]).any(): say(name, i, 'mixed materials in a triangle')
            g = mt[T[:, 0]] == 8
            if g[:q['g0'] // 3].any() or not g[q['g0'] // 3:].all(): say(name, i, 'glass order')
            a = p[T]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); nn = n[q['v0']:q['v0'] + q['nv']][T].mean(1); w = (fn * nn).sum(1) < 0
            if w.mean() > .002: say(name, i, f'{w.mean():.1%} of the triangles look against their normals')
            if i == 0:
                p = p if 'of' not in it else qrot(it['turn'], p) + it['shift']; bx = np.r_[p.min(0), p.max(0)]
                if np.abs(bx - it['box']).max() > 2e-3: say(name, 'box')
                hi = int(q['ni'] // 3)
            elif q['ni'] // 3 > 330 or q['ni'] // 3 > hi * .75: say(name, 'lod 1 has', q['ni'] // 3, 'of', hi)
        for k, t in it.get('parts', {}).items():
            q = it['lod'][0]; ix = b['ix'][t['i0']:t['i0'] + t['ni']].astype(int)
            if ix.min() < t['v0'] - q['v0'] or ix.max() >= t['v0'] - q['v0'] + t['nv']: say(name, k, 'part range')
    miss = [n for n in WANT if n not in m['items']]; extra = [n for n in m['items'] if n not in WANT]; print(len(m['items']), 'items', 'missing:', miss, 'extra:', extra, 'problems:', bad); return bad


WANT = '''pistol revolver smg shotgun rifle marksman taser flaregun paintgun gas_launcher mag_pistol mag_rifle shell_box casing baton riot_shield handcuffs stun_grenade smoke_grenade
police_radio flashlight pepper_spray metal_detector bat pipe crowbar wrench hammer broom umbrella_closed umbrella_open cane frying_pan kitchen_knife golf_club plank broken_bottle matkot skateboard guitar
beer_bottle beer_green wine_bottle arak_bottle water_bottle soda_bottle can coffee_cup juice_cup tumbler mug chair_plastic chair_cafe stool table_round cone barrier sandwich_board crate box_card
trash_bag bin_lid brick stone tyre flowerpot fire_extinguisher jerrycan gas_bottle parcel sign_stick sign_wide sign_tall sign_hand flag_small flag_big megaphone drum drum_strap drumstick pot spoon vuvuzela air_horn whistle smoke_flare torch_light
camera_photo camera_video microphone mic_cube_dekel mic_cube_sdera mic_cube_mazgan mic_cube_doda mic_cluster mic_boom tripod light_panel press_vest live_backpack step_ladder phone tablet laptop headphones book newspaper backpack_hand shopping_bag tote suitcase handbag wallet cash coins keys cigarette
lighter sunglasses_hand football basketball yoga_mat guitar_case leash first_aid_kit stretcher defibrillator screwdriver spray_can paint_bucket mop tray pita_falafel sabich challah baguette
watermelon watermelon_slice tomato egg orange banana popsicle ice_cream pizza_slice hummus_plate cake fish candle bouquet milk_carton rope_piece hoist_beam kippah_knit kippah_black hat_black hat_straw cap bucket_hat beanie headscarf
sunglasses glasses headphones_on helmet_bike helmet_moto helmet_open helmet_riot helmet_riot_down police_cap face_mask hard_hat press_helmet backpack delivery_bag delivery_bag_10bis handbag_worn sling_bag
mattress market_trolley sofa_two door_old picture_big pram_goods guitar_case_worn tallit_fringes lock_u lock_chain lock_cable lock_u_cut lock_chain_cut lock_cable_cut bolt_cutter angle_grinder pick_wire fork wine_glass shot_glass beer_glass menu_card bill_folder card_terminal remote_control kettle toothbrush watering_can phone_film phone_selfie phone_light envelope letter bill_glass table_knife tablespoon plate iced_coffee pilates_mat pilates_ring leash_six bucket rose ring_box cake_slice balloon_heart wedding_dress towel piano piano_sling piano_wreck folding_chair backgammon milk_jug cup_stack espresso_machine coffee_grinder cookie_jar plant_pot wall_chunk_1 wall_chunk_2 wall_chunk_3 glass_shard_1 glass_shard_2 glass_shard_3 glass_crumbs'''.split()

if __name__ == '__main__':
    cmd, names = (sys.argv[1] if len(sys.argv) > 1 else 'list'), sys.argv[2:]
    if cmd == 'make':
        names = [n for n in (names or ITEMS) if n in ITEMS or print('unknown', n)]
        if len(names) < 4: [print(safe(n)) for n in names]
        else:
            from multiprocessing import Pool
            with Pool(2) as p: [print(s, flush=True) for s in p.imap(safe, names)]
    elif cmd == 'labels': labels.draw(os.path.join(OUT, 'things.webp'), os.path.join(WORK, 'labels.png')); print(round(os.path.getsize(os.path.join(OUT, 'things.webp')) / 1e3), 'kB')
    elif cmd == 'pack': pack(names or None)
    elif cmd == 'add': add(names)
    elif cmd == 'check': sys.exit(1 if check() else 0)
    else: print(len(ITEMS), 'of', len(WANT), 'modelled; missing:', [n for n in WANT if n not in ITEMS])
