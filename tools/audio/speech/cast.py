"""The people of the game who are heard, and who of them says which line. Knows nothing about speech programs: how a program makes the
voice `m3` stands in voices_<engine>.json. Lines come from tools/dialogue/spoken.mjs (one entry per id and way of saying it)."""
import hashlib, math

P = {}   # id -> sex, age, what to look for in a voice, the roles it suits (names of game/data/dialogue/cast.js), loud = can shout, w = how often it says lines that anybody can say
def _p(id, sex, age, sound, roles='', loud=1, w=1., extra=False): P[id] = dict(id=id, sex=sex, age=age, sound=sound, roles=set(roles.split()), loud=loud, w=w, extra=extra)
_p('m1', 'm', 'young', 'quick, light, a grin in it', 'student delivery scooter_rider waiter barista tel_aviv_hipster first_timer cyclist passenger olim_en influencer')
_p('m2', 'm', 'young', 'hoarse, cocky, from the chest', 'thug delivery scooter_rider soldier_on_leave drummer rider_police activist_for')
_p('m3', 'm', 'adult', 'sharp, nervous, high for a man', 'driver hitech resident neighbour cyclist customer photographer passer haredi wheelchair')
_p('m4', 'm', 'adult', 'deep, broad, never in a hurry', 'driver truck guard bus_driver yasam medic garage passer ethiopian_israeli ambulance stage_hand')
_p('m5', 'm', 'adult', 'dry, clear, ironic', 'driver hitech detective inspector reporter pharmacist cashier organiser passer activist_against customer')
_p('m6', 'm', 'adult', 'gravel, cigarettes, market', 'taxi truck sherut garage shawarma falafel trader seller flag_seller thug parking_attendant builder')
_p('m7', 'm', 'old', 'warm, slow, dry, a tractor man from a kibbutz', 'grandpa veteran resident neighbour pedestrian dog_walker homeless', w=.5)
_p('m8', 'm', 'old', 'hoarse, short of breath, impatient', 'taxi sherut kiosk falafel_rival phone_repair bus_driver barber', w=.5)
_p('f1', 'f', 'young', 'bright, fast, going up at the end', 'student influencer waiter barista first_timer passenger scooter_rider tourist clothes')
_p('f2', 'f', 'young', 'low, cool, a little bored', 'tel_aviv_hipster delivery cyclist busker rider_police soldier_on_leave dog_walker drummer olim_ru')
_p('f3', 'f', 'adult', 'sharp, cutting, very awake', 'driver neighbour hitech inspector resident customer reporter passer arab_israeli activist_against wheelchair')
_p('f4', 'f', 'adult', 'low and hoarse, smokes, laughs easily', 'driver bus_driver kiosk seller corn_seller thug passer sabich olim_ru')
_p('f5', 'f', 'adult', 'calm, dry, clear', 'driver medic pharmacist detective dispatcher organiser cashier water_volunteer passer guard ethiopian_israeli')
_p('f6', 'f', 'adult', 'big, loud, from the balcony to the street', 'driver truck neighbour trader seller baker resident yasam passer activist_for religious_zionist cleaner')
_p('f7', 'f', 'old', 'warm and deadly, every word an order', 'grandma baker neighbour', w=.5)
_p('f8', 'f', 'old', 'thin, precise, never raises her voice', 'homeless olim_fr veteran customer pedestrian', loud=0, w=.4)
# people with one job: only for lines of these roles
_p('hero', 'm', 'adult', 'the player: around thirty, dry, quick, tired of everything, likeable', 'hero', extra=True)
_p('cop_m', 'm', 'adult', 'officer: official on top, tired underneath, gets through a megaphone', 'police yasam dispatcher inspector', extra=True)
_p('cop_f', 'f', 'adult', 'officer: firm, quick, dry', 'police dispatcher inspector rider_police', extra=True)
_p('stage_f', 'f', 'adult', 'host and speaker on a big stage, carries a street', 'host speaker', extra=True)
_p('stage_m', 'm', 'adult', 'host and speaker on a big stage, warm and big', 'host speaker', extra=True)
_p('dj', 'm', 'adult', 'late-night radio: deep, close to the microphone, amused', 'dj radio_host', extra=True)

# how often a line of this kind is heard = in how many voices it is wanted: 4 all the time ... 1 rarely. A kind that is not here: 2 for anybody's lines, 1 for lines of a role
OFTEN = dict(cutoff=4, horn=3, green=3, crash_small=3, retort=3, steal=3, bump=4, near=4, greet=3, fight_before=3, fight_during=4, fight_lose=3, fight_watch=4, fight_weapon=3, fight_gun=3,
  pol_stop=2, pol_chase=2, pol_mega=2, pol_barrier=2, scooter=2)

def h(*a): return (int.from_bytes(hashlib.sha1('|'.join(map(str, a)).encode()).digest()[:7], 'big')+.5)/2**56
def anybody(u): return not [w for w in u['who'] if w != 'neutral']
def wanted(u): return 1 if u['file'] == 'hero' else OFTEN.get(u['kind'], 2 if anybody(u) and u['type'] == 'line' else 1)

def fit(p, who, sex, age, shout, roles):
    """how well a person suits a line, 0 = not at all. roles = cast.js, for roles that nobody in P has"""
    if sex and p['sex'] != sex or shout and not p['loud']: return 0
    who = [w for w in who if w != 'neutral']
    if not who: return 0 if p['extra'] or age == 'old' and p['age'] != 'old' or age == 'young' and p['age'] != 'young' else p['w']
    if p['roles'] & set(who): return (3 if p['extra'] else 1)*(1 if not age or p['age'] == age else .3)
    return 0 if p['extra'] or any(set(who) & q['roles'] for q in P.values()) else .5 if any(roles.get(w, {}).get('age', p['age']) == p['age'] for w in who) else .05
def rank(key, who, sex=None, age=None, shout=False, roles={}, taken=()):
    """everybody who could say it, best first. The order hangs only on the line and the person: new lines never move old ones"""
    C = [(fit(p, who, sex, age, shout, roles), p) for p in P.values() if p['id'] not in taken]
    if not any(k for k, _ in C): C = [(1 if not p['extra'] and (not sex or p['sex'] == sex) else 0, p) for p in P.values() if p['id'] not in taken]
    return [p for _, p in sorted(((math.log(h(key, p['id']))/k, p) for k, p in C if k), key=lambda q: -q[0])]

def takes(units, roles={}, files=None):
    """the list of recordings [{ id, voice, to, level, u }]: level 1 = every line once, 2 = the other sex and the other person addressed, 3 and 4 = more voices for what is heard often"""
    ways, talks, out = {}, {}, []
    for u in units:
        if not files or u['file'] in files or u['kind'] in files: ways.setdefault(u['id'], []).append(u)
    def way(id, sex, to): return next((u for u in ways[id] if u['sex'] in (sex, 'any') and u['to'] in (to, 'any')), None)
    def put(id, p, to, level):
        u = way(id, p['sex'], to); two = u and u['to'] != 'any' and any(q['to'] not in ('any', to) and q['sex'] in (p['sex'], 'any') for q in ways[id])
        if u: out.append(dict(id=id, voice=p['id'], to=to if two else None, level=level, u=u))
        return two
    for id, L in ways.items():
        u = L[0]
        if u['type'] in ('talk', 'ad') and u.get('people', 2) > 1: talks.setdefault(u['kind'], []).append(id); continue
        sexes = {q['sex'] for q in L}; sex = None if len(sexes) > 1 or 'any' in sexes else u['sex']; age = u['age'] if u['age'] != 'adult' else None; n = wanted(u)
        R = [P['hero']] if u['file'] == 'hero' else rank(u['kind'] if u['type'] in ('phone', 'speech') else id, u['who'], sex, age, u.get('shout'), roles); j = 0; last = None
        while R and j < n:
            p = R.pop(next((i for i, q in enumerate(R) if not last or q['sex'] != last), 0)); j += 1; last = p['sex']; to = 'm' if way(id, p['sex'], 'm') else 'f'
            if put(id, p, to, j) and j < 3: put(id, p, 'f', j+1)
    for kind, ids in talks.items():
        cast = {}
        for id in ids:
            u = ways[id][0]; k = u.get('person', 0)
            if k in cast: continue
            sexes = {q['sex'] for i in ids for q in ways[i] if q.get('person', 0) == k and q['sex'] != 'any'}; sex = sexes.pop() if len(sexes) == 1 else None
            cast[k] = P['hero'] if 'hero' in u['who'] else rank(f'{kind}/{k}', u['who'], sex, u['age'] if u['age'] != 'adult' else None, any(ways[i][0].get('shout') for i in ids), roles, [p['id'] for p in cast.values()])[0]
        for id in ids:
            k = ways[id][0].get('person', 0); others = [p for q, p in cast.items() if q != k]; to = others[0]['sex'] if len(others) == 1 else 'm'
            u = way(id, cast[k]['sex'], to) or way(id, cast[k]['sex'], 'm') or way(id, cast[k]['sex'], 'f') or ways[id][0]; out.append(dict(id=id, voice=cast[k]['id'], to=None, level=1, u=u))
    return out
