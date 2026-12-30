"""The people of the game who are heard, who of them says which line, how it is meant, and how often it is heard. Knows nothing about speech programs:
which voice of the library speaks for `m3` stands in voices_eleven.json and can be changed there at any time.
Lines come from tools/dialogue/spoken.mjs (one entry per id and way of saying it)."""
import hashlib, math

P = {}   # id -> sex, age, sound, roles it suits (names of game/data/dialogue/cast.js), w = how often it says what anybody can say, clean = its owner wants no curses, extra = only for its roles
def _p(id, sex, age, sound, roles='', w=1., clean=False, extra=False): P[id] = dict(id=id, sex=sex, age=age, sound=sound, roles=set(roles.split()), w=w, clean=clean, extra=extra)
_p('m1', 'm', 'young', 'quick, warm, sure of himself', 'student delivery scooter_rider waiter barista first_timer passenger influencer drummer phone_repair')
_p('m2', 'm', 'young', 'friendly, open, a little lazy', 'tel_aviv_hipster soldier_on_leave cyclist busker dog_walker clothes water_volunteer scooter_rider')
_p('m3', 'm', 'adult', 'an ordinary man from the street', 'driver neighbour resident customer passer pedestrian wheelchair barber activist_for')
_p('m4', 'm', 'adult', 'deep, in no hurry', 'driver truck guard bus_driver yasam garage passer stage_hand thug')
_p('m5', 'm', 'adult', 'strong, a man who hosts his own podcast', 'driver hitech detective reporter customer passer organiser activist_against')
_p('m6', 'm', 'adult', 'dark, from the market', 'taxi sherut truck shawarma falafel trader seller flag_seller builder thug kiosk')
_p('m7', 'm', 'old', 'old, calm, dry', 'grandpa taxi veteran homeless resident pedestrian', w=.5, clean=True)
_p('m8', 'm', 'old', 'old and cranky', 'falafel_rival kiosk homeless sherut veteran neighbour', w=.5)
_p('m9', 'm', 'adult', 'middle voice, talks as in the lift', 'driver passenger neighbour parking_attendant customer passer resident cyclist sabich')
_p('m10', 'm', 'adult', 'polished, sells', 'driver hitech trader seller corn_seller phone_repair host_shop influencer passer')
_p('m11', 'm', 'adult', 'crisp, exact', 'inspector pharmacist cashier dispatcher reporter photographer driver passer haredi')
_p('m12', 'm', 'adult', 'calm, helpful', 'medic ambulance guard cleaner ethiopian_israeli organiser passer water_volunteer')
_p('m13', 'm', 'adult', 'kind', 'religious_zionist dog_walker baker tourist passer', w=.5, clean=True)
_p('f1', 'f', 'young', 'warm, fast', 'student influencer waiter barista passenger scooter_rider driver first_timer')
_p('f2', 'f', 'young', 'natural, talks to everybody', 'delivery cyclist dog_walker drummer clothes water_volunteer soldier_on_leave passer')
_p('f3', 'f', 'adult', 'charming, cutting', 'driver neighbour resident customer cashier passer wheelchair activist_against pharmacist')
_p('f4', 'f', 'adult', 'grown-up, lively, loud from the balcony', 'driver neighbour trader seller baker resident corn_seller kiosk passer activist_for sabich thug truck')
_p('f5', 'f', 'adult', 'calm, caring', 'medic ambulance dispatcher organiser cleaner passer ethiopian_israeli guard')
_p('f6', 'f', 'young', 'light, exact', 'hitech reporter inspector photographer passenger customer detective passer')
_p('f7', 'f', 'old', 'warm old lady, every word an order', 'grandma neighbour baker', w=.5, clean=True)
_p('f8', 'f', 'old', 'old, thin, awake', 'homeless veteran customer pedestrian kiosk', w=.5)
_p('f9', 'f', 'young', 'soft, everything matters', 'tel_aviv_hipster busker', w=.4, clean=True)
_p('f10', 'f', 'adult', 'clear, friendly', 'driver parking_attendant bus_driver garage stage_hand religious_zionist passer yasam rider_police')
# people who grew up with another language: any job, any opinion
_p('ar_m', 'm', 'adult', 'from Jaffa', 'shawarma garage barber builder pharmacist', w=.5)
_p('ar_f', 'f', 'adult', 'from Haifa, quick, ironic, warm', 'arab_israeli pharmacist', w=.5)
_p('ru_m', 'm', 'adult', 'from Kharkiv, thirty years here', 'guard driver', w=.4)
_p('ru_f', 'f', 'adult', 'low, flat, nothing surprises her', 'olim_ru cashier', w=.4)
_p('fr_f', 'f', 'old', 'from Lyon, elegant', 'olim_fr', w=.2)
_p('en_m', 'm', 'young', 'from Toronto, polite', 'olim_en tourist', w=.2)
# one job only
_p('hero', 'm', 'adult', 'the player: around thirty, dry, quick, tired of everything, likeable', 'hero', extra=True)
_p('cop_m', 'm', 'adult', 'official on top, tired underneath, gets through a megaphone', 'police yasam dispatcher rider_police', extra=True)
_p('cop_f', 'f', 'adult', 'firm, clear, calms people', 'police dispatcher rider_police', extra=True)
_p('stage_f', 'f', 'adult', 'carries a street', 'host speaker', extra=True)
_p('stage_m', 'm', 'adult', 'carries a street, warm', 'host speaker', extra=True)
_p('dj', 'm', 'adult', 'late-night radio, amused', 'dj radio_host', extra=True)

# how often a line of this kind is heard in an hour of play, roughly; it is shared by all lines of the kind. Not here: 1.5, a conversation 1
HEARD = dict(near=12, bump=12, horn_foot=9, witness=8, hurt_seen=8, hit_me=8, fight_watch=7, fight_during=7, cutoff=7, horn=7, blocked=6, p_tease=5, p_chat=6, h_crash=6, h_hurt=5, re_greet=5, re_insult=5, green=4, crash_small=5, crash_big=3,
  retort=4, steal=4, fight_before=4, fight_lose=3, fight_weapon=3, fight_gun=3, parking=3, siren=3, pol_stop=4, pol_chase=5, pol_arrest=3, pol_mega=3, pol_radio=3, h_steal=4, h_drive=4, h_idle=3, h_fall=3, h_police=3, say_greet=3, say_insult=3, say_curse=3, greet=5, scooter=3, taxi=2)
RARE = {'pmg_07', 'pmg_13', 'pmg_14'}       # long, once in an evening
SHY = 40                                    # a line longer than this many letters counts less

def h(*a): return (int.from_bytes(hashlib.sha1('|'.join(map(str, a)).encode()).digest()[:7], 'big')+.5)/2**56
def anybody(u): return not [w for w in u['who'] if w != 'neutral']
def hot(u): return bool(u.get('shout')) or (u.get('mood') or 0) >= .6
def model(u):
    """v4 for what carries the game: hero, police, stage, radio, curses and shouts; Turbo, half the price, for the talk of passers-by"""
    return 'v4' if u['file'] in ('hero', 'police', 'fight', 'speeches', 'radio', 'songs') or u['type'] == 'speech' or u['type'] == 'line' and hot(u) else 'turbo'
def direct(u, v):
    """the text with its stage directions. The writer's own word (act) wins; else mood and shout. v = entry of the voice table"""
    m, a = u.get('mood') or 0, u.get('act')
    how = a or ('shouting furiously' if u.get('shout') and m >= .8 else 'shouting angrily' if u.get('shout') and m >= .5 else 'shouting' if u.get('shout') else 'furious' if m >= .8 else 'angry' if m >= .6 else 'annoyed' if m >= .45 else '')
    tag = ', '.join(w for w in (v.get('tag'), how) if w); return (f'[{tag}] ' if tag else '')+(u.get('say') or u['he'])

def fit(p, who, sex, age, hot_, roles):
    """how well a person suits a line, 0 = not at all. roles = cast.js, for roles that nobody in P has"""
    if sex and p['sex'] != sex or hot_ and p['clean']: return 0
    who = [w for w in who if w != 'neutral']
    if not who: return 0 if p['extra'] or age and p['age'] != age or not age and p['age'] == 'old' and p['w'] < .5 else p['w']
    if p['roles'] & set(who): return (3 if p['extra'] else 1)*(1 if not age or p['age'] == age else .3)
    return 0 if p['extra'] or any(set(who) & q['roles'] for q in P.values()) else .5 if any(roles.get(w, {}).get('age', p['age']) == p['age'] for w in who) else .05
def rank(key, who, sex=None, age=None, hot_=False, roles={}, taken=()):
    """everybody who could say it, best first. The order hangs only on the line and the person: new lines never move old ones"""
    C = [(fit(p, who, sex, age, hot_, roles), p) for p in P.values() if p['id'] not in taken]
    if not any(k for k, _ in C): C = [(1 if not p['extra'] and not (hot_ and p['clean']) and (not sex or p['sex'] == sex) else 0, p) for p in P.values() if p['id'] not in taken]
    return [p for _, p in sorted(((math.log(h(key, p['id']))/k, p) for k, p in C if k), key=lambda q: -q[0])]

def takes(units, roles={}):
    """the list of recordings [{ id, voice, to, level, u, heard }]: level 1 = every line once, as said to a man (the player is one), 2 to 4 = further voices for what is heard often, the other sex first, 9 = as said to a woman"""
    ways, talks, out, size = {}, {}, [], {}
    for u in units: ways.setdefault(u['id'], []).append(u); size.setdefault(u['kind'], set()).add(u['id'])
    def way(id, sex, to): return next((u for u in ways[id] if u['sex'] in (sex, 'any') and u['to'] in (to, 'any')), None)
    def put(id, p, to, level):
        u = way(id, p['sex'], to)
        if not u: return False
        two = u['to'] != 'any' and any(q['to'] not in ('any', to) and q['sex'] in (p['sex'], 'any') for q in ways[id])
        f = HEARD.get(u['kind'], 1 if u['type'] == 'talk' else 1.5)/(1 if u['type'] == 'talk' else len(size[u['kind']]))*(.15 if id in RARE else 1)*min(1, (SHY/max(1, len(u['he'])))**.5); out.append(dict(id=id, voice=p['id'], to=to if two else None, level=level, u=u, heard=f*(.05 if level == 9 else .3**(level-1)))); return two
    for id, L in ways.items():
        u = L[0]
        if u['type'] in ('talk', 'ad') and u.get('people', 2) > 1: talks.setdefault(u['kind'], []).append(id); continue
        sexes = {q['sex'] for q in L}; sex = None if len(sexes) > 1 or 'any' in sexes else u['sex']; age = u['age'] if u['age'] != 'adult' else None; n = 1 if u['file'] == 'hero' or u['type'] != 'line' else 4 if HEARD.get(u['kind'], 0) >= 7 else 3 if HEARD.get(u['kind'], 0) >= 4 else 2 if anybody(u) or 'police' in u['who'] else 1
        R = [P['hero']] if u['file'] == 'hero' else rank(u['kind'] if u['type'] in ('phone', 'speech') else id, u['who'], sex, age, hot(u), roles); j = 0; last = None
        while R and j < n:
            p = R.pop(next((i for i, q in enumerate(R) if not last or q['sex'] != last), 0)); j += 1; last = p['sex']; to = 'm' if way(id, p['sex'], 'm') else 'f'
            if put(id, p, to, j) and j == 1 and to == 'm': put(id, p, 'f', 9)
    for kind, ids in talks.items():
        cast = {}
        for id in ids:
            u = ways[id][0]; k = u.get('person', 0)
            if k in cast: continue
            mine = [i for i in ids if ways[i][0].get('person', 0) == k]; sexes = {q['sex'] for i in mine for q in ways[i] if q['sex'] != 'any'}; sex = sexes.pop() if len(sexes) == 1 else None
            cast[k] = P['hero'] if 'hero' in u['who'] else rank(f'{kind}/{k}', u['who'], sex, u['age'] if u['age'] != 'adult' else None, any((ways[i][0].get('mood') or 0) >= .6 for i in mine), roles, [p['id'] for p in cast.values()])[0]
        for id in ids:
            k = ways[id][0].get('person', 0); others = [p for q, p in cast.items() if q != k]; to = others[0]['sex'] if len(others) == 1 else 'm'
            u = way(id, cast[k]['sex'], to) or way(id, cast[k]['sex'], 'm') or way(id, cast[k]['sex'], 'f') or ways[id][0]; out.append(dict(id=id, voice=cast[k]['id'], to=None, level=1, u=u, heard=HEARD.get(kind, 1)*.5))
    return out
