"""The people of the game who are heard, who of them says which line, how it is meant, and how often it is heard. Knows nothing about speech programs:
which voice of the library speaks for `m3` stands in voices_eleven.json and can be changed there at any time.
Lines come from tools/dialogue/spoken.mjs (one entry per id and way of saying it)."""
import collections, hashlib, math, re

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
_p('m13', 'm', 'adult', 'kind', 'religious_zionist dog_walker baker tourist passer', w=.5)
_p('f1', 'f', 'young', 'warm, fast', 'student influencer waiter barista passenger scooter_rider driver first_timer')
_p('f2', 'f', 'young', 'natural, talks to everybody', 'delivery cyclist dog_walker drummer clothes water_volunteer soldier_on_leave passer')
_p('f3', 'f', 'adult', 'charming, cutting', 'driver neighbour resident customer cashier passer wheelchair activist_against pharmacist')
_p('f4', 'f', 'adult', 'grown-up, lively, loud from the balcony', 'driver neighbour trader seller baker resident corn_seller kiosk passer activist_for sabich thug truck')
_p('f5', 'f', 'adult', 'calm, caring', 'medic ambulance dispatcher organiser cleaner passer ethiopian_israeli guard')
_p('f6', 'f', 'young', 'light, exact', 'hitech reporter inspector photographer passenger customer detective passer')
_p('f7', 'f', 'old', 'warm old lady, every word an order', 'grandma neighbour baker', w=.5, clean=True)
_p('f8', 'f', 'old', 'old, thin, awake', 'homeless veteran customer pedestrian kiosk', w=.5)
_p('f9', 'f', 'young', 'soft, everything matters', 'tel_aviv_hipster busker', w=.4)
_p('f10', 'f', 'adult', 'clear, friendly', 'driver parking_attendant bus_driver garage stage_hand religious_zionist passer yasam rider_police')
# people who grew up with another language: any job, any opinion
_p('ar_m', 'm', 'adult', 'from Jaffa', 'shawarma garage barber builder pharmacist', w=.5)
_p('ar_f', 'f', 'adult', 'from Haifa, quick, ironic, warm', 'arab_israeli pharmacist', w=.5)
_p('ru_m', 'm', 'adult', 'from Kharkiv, thirty years here', 'guard driver', w=.4)
_p('ru_f', 'f', 'adult', 'low, flat, nothing surprises her', 'olim_ru cashier', w=.4)
_p('fr_f', 'f', 'old', 'from Lyon, elegant', 'olim_fr', w=.2)
_p('en_m', 'm', 'young', 'from Toronto, polite', 'olim_en tourist', w=.2)
# the second cast: 46 more people of the city. Most of them speak with a voice of another language, so their Hebrew has an accent
_p('mo_f', 'f', 'old', 'Moroccan grandmother, warm, a little rough', 'grandma neighbour trader customer', w=0.7)
_p('mo_m', 'm', 'old', 'Moroccan grandfather, gentle', 'grandpa resident neighbour', w=0.7)
_p('ye_m', 'm', 'old', 'Yemenite grandfather from Kerem HaTeimanim', 'grandpa baker veteran resident', w=0.7)
_p('po_f', 'f', 'old', 'Polish grandmother, over eighty', 'grandma customer resident', w=0.7)
_p('po_m', 'm', 'old', 'Polish grandfather, tired, hoarse', 'grandpa pedestrian veteran', w=0.6)
_p('iq_m', 'm', 'old', 'Iraqi grandfather from Ramat Gan, backgammon', 'grandpa trader kiosk falafel_rival', w=0.7)
_p('fa_f', 'f', 'old', 'Persian grandmother, cooks for twenty', 'grandma customer seller', w=0.6)
_p('ro_m', 'm', 'old', 'Romanian pensioner on his bench', 'grandpa resident pedestrian', w=0.6)
_p('tu_f', 'f', 'old', 'grandmother from Izmir, lives in Jaffa', 'grandma seller trader neighbour', w=0.6)
_p('de_m', 'm', 'old', 'Yekke, always on time', 'pedestrian resident customer veteran', w=0.6)
_p('hu_m', 'm', 'old', 'chairman of the house committee, from Budapest', 'neighbour resident inspector', w=0.6)
_p('es_f', 'f', 'old', 'grandmother from Buenos Aires', 'grandma customer', w=0.5)
_p('es_m', 'm', 'young', 'from Rosario, grills on the roof', 'waiter busker cyclist musician tourist', w=0.7)
_p('bb_f', 'f', 'old', 'Russian grandmother', 'grandma neighbour olim_ru', w=0.6)
_p('en_g', 'm', 'old', 'Russian engineer on pension', 'grandpa guard veteran', w=0.5)
_p('fr_y', 'f', 'young', 'French, new here', 'olim_fr first_timer waiter customer florist', w=0.6)
_p('fr_m', 'm', 'adult', 'French baker', 'baker olim_fr waiter', w=0.6)
_p('us_f', 'f', 'adult', 'American, three years here', 'olim_en dog_walker hitech caller', w=0.6)
_p('fi_f', 'f', 'adult', 'carer from the Philippines', 'customer passer resident', w=0.5)
_p('in_f', 'f', 'adult', 'carer from India', 'customer passer resident', w=0.5)
_p('er_m', 'm', 'adult', 'washes dishes in three kitchens, from Asmara', 'cleaner builder waiter', w=0.6)
_p('pa_m', 'm', 'adult', 'pharmacist from Jaffa', 'pharmacist driver medic', w=0.7)
_p('ja_m', 'm', 'young', 'cook of a fish restaurant in Jaffa', 'shawarma waiter arab_israeli falafel', w=0.7)
_p('dr_f', 'f', 'adult', 'doctor from Nazareth', 'medic ambulance arab_israeli customer', w=0.7)
_p('ge_m', 'm', 'adult', 'Georgian host', 'kiosk baker trader driver', w=0.7)
_p('uz_m', 'm', 'adult', 'Bukharian barber', 'barber resident trader', w=0.7)
_p('yi_m', 'm', 'young', 'religious, sings his sentences', 'haredi passer customer student', w=0.6)
_p('m14', 'm', 'young', 'young man from Bat Yam', 'scooter_rider delivery fan student')
_p('m15', 'm', 'young', 'young man from Holon', 'delivery phone_repair student fan')
_p('m16', 'm', 'young', 'soldier on leave', 'soldier_on_leave student first_timer passenger')
_p('m17', 'm', 'adult', 'reservist, deep', 'guard organiser builder driver')
_p('m18', 'm', 'adult', 'taxi driver', 'taxi sherut driver bus_driver')
_p('m19', 'm', 'adult', 'stall holder of the Carmel market, rough throat', 'trader seller flag_seller corn_seller fan', w=0.7)
_p('m20', 'm', 'young', 'DJ at five in the morning', 'musician busker tel_aviv_hipster drummer', w=0.7)
_p('m21', 'm', 'adult', 'bachelor, tipsy', 'customer resident passenger caller', w=0.8)
_p('m22', 'm', 'adult', 'fan without a voice', 'fan thug driver', w=0.7)
_p('m23', 'm', 'adult', 'estate agent', 'hitech resident host_shop parking_attendant')
_p('m24', 'm', 'adult', 'leads a team in hi-tech', 'hitech customer resident')
_p('m25', 'm', 'old', 'professor of Ramat Aviv', 'veteran customer resident detective', w=0.6, clean=True)
_p('m26', 'm', 'old', 'old man of a kibbutz', 'veteran grandpa pedestrian', w=0.6)
_p('f11', 'f', 'adult', 'hairdresser, sharp', 'clothes seller customer resident')
_p('f12', 'f', 'young', 'law student', 'student reporter activist_for', clean=True)
_p('f13', 'f', 'young', 'waitress after a double shift', 'waiter barista passenger')
_p('f14', 'f', 'adult', 'yoga teacher', 'tel_aviv_hipster florist busker', w=0.8)
_p('f15', 'f', 'adult', 'Pilates teacher without mercy', 'customer organiser inspector resident')
_p('f16', 'f', 'young', 'student, parents from Gondar', 'student ethiopian_israeli organiser')
# one job only
_p('hero', 'm', 'adult', 'the player: around thirty, dry, quick, tired of everything, likeable', 'hero', extra=True)
_p('cop_m', 'm', 'adult', 'official on top, tired underneath, gets through a megaphone', 'police yasam dispatcher rider_police', extra=True)
_p('cop_f', 'f', 'adult', 'firm, clear, calms people', 'police dispatcher rider_police', extra=True)
_p('stage_f', 'f', 'adult', 'carries a street', 'host speaker', extra=True)
_p('stage_m', 'm', 'adult', 'carries a street, warm', 'host speaker', extra=True)
_p('dj', 'm', 'adult', 'late-night radio, amused', 'dj radio_host', extra=True)

# how often a line of this kind is heard in an hour of play, roughly; it is shared by all lines of the kind. Not here: 1.5. b_ = short remarks of data/people.js, wt_ eat_ nb_ pol_ fr_ me_ = in restaurants (data/menu.js)
HEARD = dict(near=12, bump=12, horn_foot=9, witness=8, hurt_seen=8, hit_me=8, b_near=12, b_bump=12, b_horn=9, b_crash=8, b_hurt=8, b_hitme=8, b_fight=6, b_greet=6, b_table=12, b_bar=8, b_wait=6, b_steal=5, b_terrace=3, b_rain=3,
  fight_watch=7, fight_during=7, cutoff=9, horn=7, blocked=8, green=6, crash_small=6, crash_big=4, retort=5, steal=4, parking=3, siren=3, scooter=3, taxi=2, greet=5, p_tease=5, p_chat=6, h_crash=6, h_hurt=5, re_greet=5, re_insult=5,
  fight_before=5, fight_lose=3, fight_weapon=3, fight_gun=3, pol_stop=4, pol_chase=5, pol_arrest=3, pol_mega=3, pol_radio=3, h_steal=4, h_drive=4, h_idle=3, h_fall=3, h_police=3, say_greet=3, say_insult=3, say_curse=3,
  wt_menu=3, wt_order=3, wt_food=3, wt_drink=2, wt_check=2, wt_bill=3, wt_tip_ok=2, wt_tip_none=2, wt_dash=2, wt_wait=2, eat_free=3, eat_full=2, togo=3)
CIRCLE = 'm1 m3 m5 m9 m10 m2 f1 f3 f4 f2 f6 f10'.split()   # the voices most people in the street get. Whoever has spoken keeps his voice, so each of these needs something to say at every everyday moment
DAILY = 5                                   # heard this often = everyday: every voice of the circle gets a line of the kind
RARE = {'pmg_07', 'pmg_13', 'pmg_14'}       # long, once in an evening
SHY = 40                                    # a line longer than this many letters counts less

def h(*a): return (int.from_bytes(hashlib.sha1('|'.join(map(str, a)).encode()).digest()[:7], 'big')+.5)/2**56
def anybody(u): return not [w for w in u['who'] if w != 'neutral']
def hot(u): return bool(u.get('shout')) or (u.get('mood') or 0) >= .6
CALM = {'road', 'people', 'menu'}          # drivers, passers-by, waiters
def model(u, crowd=()):
    """v4 for what carries the game: hero, missions, stage, fights, whatever is shouted or cried; Turbo, half the price, for passers-by, drivers, shops, phones and announcements. crowd = the other lines of a conversation, it gets one model as a whole"""
    L = [u, *crowd]; mood = sum(q.get('mood') or 0 for q in L)/len(L); loud = sum(bool(q.get('shout')) for q in L)/len(L)
    if u['type'] in ('phone', 'ad'): return 'turbo'
    if u['type'] == 'talk': return 'v4' if any('hero' in q['who'] for q in L) or mood >= .6 or loud >= .34 or any(re.search('cry|sob|scream', q.get('act') or '') for q in L) else 'turbo'
    return 'v4' if u['file'] in ('hero', 'missions', 'fight', 'speeches', 'songs') or 'hero' in u['who'] or u['type'] == 'speech' or u['file'] not in CALM and u['kind'] != 'pol_mega' and loud and mood >= .5 else 'turbo'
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

# the people of the missions: one voice for each, the same in every chapter (names of game/data/missions/cast.js; me = hero). radio = the woman who reads the news, blue and white = calls from the crowd
PART = dict(me='hero', mazal='f7', dubi='m7', rita='f4', gabi='m5', moti='m6', tal='m4', tomer='m9', nati='m1', shira='f1', yair='m2', gadi='m8', rafi='m3', hana='f3', shimon='m13', roni='f5', ofer='ru_m', sigal='f6', dor='m12', noa='f2', boaz='m10', zvika='m11', radio='f10', stage='stage_m', blue='f9', white='ar_m', cop='cop_m', extra='m3', samira='ar_f', doc='dj', cop2='cop_f')
def takes(units, roles={}, done=(), rates={}, scenes=None):
    """the list of recordings [{ id, voice, to, level, u, heard }]: level 1 = every line once, as said to a man (the player is one); 2 = everyday lines a second time, until every voice of the circle has one of the kind; 9 = as said to a woman.
    Lines of a kind are dealt evenly over all who suit them. done = names of recordings that exist, id|voice|to: those keep their voice"""
    ways, talks, kinds, out, has, weight, old = {}, {}, collections.OrderedDict(), [], collections.Counter(), collections.Counter(), {}
    for u in units: ways.setdefault(u['id'], []).append(u)
    def way(id, sex, to): return next((u for u in ways[id] if u['sex'] in (sex, 'any') and u['to'] in (to, 'any')), None)
    def put(id, v, to, level):
        u = way(id, P[v]['sex'], to)
        if not u: return False
        two = u['to'] != 'any' and any(q['to'] not in ('any', to) and q['sex'] in (P[v]['sex'], 'any') for q in ways[id]); talk = u['type'] == 'talk' and u.get('people', 2) > 1
        f = HEARD.get(u['kind'], 1.5)/len(kinds[u['kind']])*(.15 if id in RARE else 1)*min(1, (SHY/max(1, len(u['he'])))**.5) if not talk else .1+rates.get(u['kind'], .5)**3*.4
        out.append(dict(id=id, voice=v, to=to if two else None, level=level, u=u, heard=f*{1:1, 2:.6, 9:.03}[level])); return two
    scenes = scenes or dict(cast={}, lines={}); part = {i:q for i, q in scenes['lines'].items() if i in ways}
    for id, L in ways.items():
        if id not in part: (talks if L[0]['type'] in ('talk', 'ad') and L[0].get('people', 2) > 1 else kinds).setdefault(L[0]['kind'], []).append(id)
    for n in sorted(done):
        id, v, to = n.split('|')
        if id in ways and v in P and not to == 'f' and v not in old.setdefault(id, []): old[id].append(v); k = ways[id][0]['kind']; has[k, v] += 1; weight[v] += len(ways[id][0]['he'])
    for kind, ids in kinds.items():
        one = ways[ids[0]][0]['type'] in ('phone', 'speech')                          # one voice for all of it
        for id in ids:
            L = ways[id]; u = L[0]; sexes = {q['sex'] for q in L}; sex = None if len(sexes) > 1 or 'any' in sexes else u['sex']; age = u['age'] if u['age'] != 'adult' else None; loud = hot(u) and u['file'] not in CALM
            if u.get('part') in PART: V = [PART[u['part']]]
            elif u['file'] == 'hero' or 'hero' in u['who']: V = ['hero']
            elif one: V = old.get(ids[0]) or [rank(kind, u['who'], sex, age, any(hot(ways[i][0]) for i in ids), roles)[0]['id']]
            elif id in old: V = old[id]
            else:
                C = [(fit(p, u['who'], sex, age, loud, roles), v) for v, p in P.items()]; C = [q for q in C if q[0]] or [(1, p['id']) for p in rank(id, u['who'], sex, age, loud, roles)]; top = max(k for k, _ in C); C = [q for q in C if q[0] > top*.12]
                V = [min(C, key=lambda q: ((has[kind, q[1]]+1)/q[0], weight[q[1]]/q[0], h(id, q[1])))[1]]
            for j, v in enumerate(V):
                if id not in old: has[kind, v] += 1; weight[v] += len(u['he'])
                to = 'm' if way(id, P[v]['sex'], 'm') else 'f'
                if put(id, v, to, 1 if j == 0 else 2) and j == 0 and to == 'm': put(id, v, 'f', 9)
        if one or HEARD.get(kind, 0) < DAILY or not all(anybody(ways[i][0]) for i in ids[:3]) or ways[ids[0]][0]['file'] in ('hero', 'protest'): continue
        n = collections.Counter(t['id'] for t in out if t['u']['kind'] == kind)
        for v in CIRCLE:
            if has[kind, v]: continue
            C = [i for i in ids if anybody(ways[i][0]) and way(i, P[v]['sex'], 'm') and ways[i][0]['age'] in ('adult', P[v]['age'])]
            if C: i = min(C, key=lambda i: (n[i], len(ways[i][0]['he']) > 60, h(i, v))); n[i] += 1; has[kind, v] += 1; weight[v] += len(ways[i][0]['he']); put(i, v, 'm', 2)
    parts = collections.Counter()
    def choose(key, who, sex, age, loud, taken, letters, part=False):
        """of the nine who suit best the one with the least to say so far; part = in a street scene: whoever has had one steps back"""
        L = rank(key, who, sex, age, loud, roles, taken)[:9]; v = min(L, key=lambda p: ((weight[p['id']]+(3000 if part else 400))*(1+parts[p['id']]*part)/((fit(p, who, sex, age, loud, roles) or .02)**(.5 if part else 1)), p['id']))['id']; weight[v] += letters; parts[v] += part; return v
    for sc, C in scenes['cast'].items():                                                # street scenes: every part has one voice of its own
        mine = [i for i, q in part.items() if q[0] == sc]; V = {'me':'hero'}; words = {r:sum(len(ways[i][0]['he']) for i in mine if part[i][1] == r) for r in C}; heat = sum(ways[i][0].get('mood') or 0 for i in mine)/max(1, len(mine)); loud = sum(bool(ways[i][0].get('shout')) for i in mine)/max(1, len(mine)); md = 'v4' if heat >= .42 or loud >= .2 else 'turbo'
        for r in sorted(C, key=lambda r: C[r]['sex'][0] in '!='):
            c = C[r]; s = c['sex']; o = P[V[s[1:]]]['sex'] if s[0] in '!=' and s[1:] in V else None; sex = s if s in ('m', 'f') else o if o and s[0] == '=' else {'m':'f', 'f':'m'}.get(o); own = [i for i in mine if part[i][1] == r]
            was = next((v for i in own for v in old.get(i, [])), None); parts[was] += 1; V[r] = was or choose(f'{sc}/{r}', [c['who']] if c.get('who') else ['neutral'], sex, c.get('age') if c.get('age') != 'adult' else None, any(hot(ways[i][0]) for i in own), V.values(), words[r], True)
        for n, i in enumerate(mine):
            r, t = part[i][1:]; v = V.get(r) or V.setdefault('*', None) or choose(f'{sc}/*', ['neutral'], None, None, False, [x for x in V.values() if x], 40); V[r] = v; to = P[V[t]]['sex'] if V.get(t) else 'm'; u = way(i, P[v]['sex'], to) or ways[i][0]
            two = u['to'] != 'any' and len({q['to'] for q in ways[i] if q['sex'] in (P[v]['sex'], 'any')}) > 1; out.append(dict(id=i, voice=v, to=u['to'] if two else None, level=1, u=u, heard=.45, scene=None if v == 'hero' else sc, n=n, model='v4' if v == 'hero' else md))
    for kind, ids in talks.items():
        cast = {}
        for id in ids:
            u = ways[id][0]; k = u.get('person', 0)
            if k in cast: continue
            mine = [i for i in ids if ways[i][0].get('person', 0) == k]; sexes = {q['sex'] for i in mine for q in ways[i] if q['sex'] != 'any'}; sex = sexes.pop() if len(sexes) == 1 else None; was = next((v for i in mine for v in old.get(i, []) if v not in cast.values()), None)
            cast[k] = 'hero' if 'hero' in u['who'] else was or choose(f'{kind}/{k}', u['who'], sex, u['age'] if u['age'] != 'adult' else None, any((ways[i][0].get('mood') or 0) >= .6 for i in mine), cast.values(), sum(len(ways[i][0]['he']) for i in mine))
        for id in ids:
            k = ways[id][0].get('person', 0); others = [v for q, v in cast.items() if q != k]; to = P[others[0]]['sex'] if len(others) == 1 else 'm'; v = cast[k]; u = way(id, P[v]['sex'], to) or way(id, P[v]['sex'], 'm') or way(id, P[v]['sex'], 'f') or ways[id][0]
            out.append(dict(id=id, voice=v, to=None, level=1, u=u, heard=.1+rates.get(kind, .5)**3*.4))
    for t in out: t['model'] = t.get('model') or model(t['u'], [ways[i][0] for i in talks.get(t['u']['kind'], ()) if i != t['id']] if t['u']['type'] == 'talk' else ())
    return out
