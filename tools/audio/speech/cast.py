"""The people of the game who are heard, who of them says which line, how it is meant, and how often it is heard. Knows nothing about speech programs:
which voice of the library speaks for `m3` stands in voices_eleven.json and can be changed there at any time.
Lines come from tools/dialogue/spoken.mjs (one entry per id and way of saying it)."""
import collections, hashlib, math, re

P = {}   # id -> sex, age, sound, roles it suits (names of game/data/dialogue/cast.js), w = how often it says what anybody can say, clean = its owner wants no curses, extra = only for its roles
def _p(id, sex, age, sound, roles='', w=1., clean=False, extra=False, base=None): P[id] = dict(id=id, sex=sex, age=age, sound=sound, roles=set(roles.split()), w=w, clean=clean, extra=extra, base=base or id)
_p('m1', 'm', 'young', 'quick, warm, sure of himself', 'student delivery scooter_rider waiter barista first_timer passenger influencer drummer phone_repair')
_p('m2', 'm', 'young', 'friendly, open, a little lazy', 'tel_aviv_hipster soldier_on_leave cyclist busker dog_walker clothes water_volunteer scooter_rider')
_p('m3', 'm', 'adult', 'an ordinary man from the street', 'driver neighbour resident customer passer pedestrian wheelchair barber activist_for')
_p('m4', 'm', 'adult', 'deep, in no hurry', 'driver truck guard bus_driver yasam garage passer stage_hand thug')
_p('m5', 'm', 'adult', 'strong, a man who hosts his own podcast', 'driver hitech detective reporter customer passer organiser activist_against')
_p('m6', 'm', 'adult', 'dark, from the market', 'taxi sherut truck shawarma falafel trader seller flag_seller builder thug kiosk')
_p('m7', 'm', 'old', 'old, calm, dry', 'grandpa taxi veteran homeless resident pedestrian', w=.5, clean=True)
_p('m8', 'm', 'old', 'old and cranky; keeps the lines recorded in December, gets no new ones', extra=True)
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
_p('f8', 'f', 'old', 'old, thin, awake; keeps the lines recorded in December, gets no new ones', extra=True)
_p('f9', 'f', 'young', 'soft, everything matters', 'tel_aviv_hipster busker', w=.4)
_p('f10', 'f', 'adult', 'clear, friendly', 'driver parking_attendant bus_driver garage stage_hand religious_zionist passer yasam rider_police')
# people who grew up with another language: any job, any opinion
_p('ar_m', 'm', 'adult', 'from Jaffa', 'shawarma garage barber builder pharmacist', w=.5)
_p('ar_f', 'f', 'adult', 'from Haifa, quick, ironic, warm', 'arab_israeli pharmacist', w=.5)
_p('ru_m', 'm', 'adult', 'from Kharkiv, thirty years here', 'guard driver', w=.4)
_p('ru_f', 'f', 'adult', 'low, flat, nothing surprises her; keeps the lines recorded in December, gets no new ones', extra=True)
_p('fr_f', 'f', 'old', 'from Lyon, elegant; keeps the lines recorded in December, gets no new ones', extra=True)
_p('en_m', 'm', 'young', 'from Toronto, polite; keeps the lines recorded in December, gets no new ones', extra=True)
# the rest of the Hebrew voices, and real accents: the voice comes from the same country as the person. Few lines each
_p('ye_m', 'm', 'old', 'Yemenite grandfather from Kerem HaTeimanim', 'grandpa baker veteran resident', w=0.7)
_p('iq_m', 'm', 'old', 'Iraqi grandfather from Ramat Gan, backgammon', 'grandpa trader kiosk falafel_rival', w=0.7)
_p('es_m', 'm', 'young', 'from Rosario, grills on the roof', 'waiter busker cyclist musician tourist', w=0.7)
_p('bb_f', 'f', 'old', 'Russian grandmother', 'grandma neighbour olim_ru', w=0.6)
_p('fr_y', 'f', 'young', 'French, new here', 'olim_fr first_timer waiter customer florist', w=0.6)
_p('us_f', 'f', 'adult', 'American, three years here', 'olim_en dog_walker hitech caller', w=0.6)
_p('fi_f', 'f', 'adult', 'carer from the Philippines', 'customer passer resident', w=0.5)
_p('m14', 'm', 'young', 'young man from Bat Yam', 'scooter_rider delivery fan student')
_p('m25', 'm', 'old', 'professor of Ramat Aviv', 'veteran customer resident detective', w=0.6, clean=True)
_p('f12', 'f', 'young', 'law student', 'student reporter activist_for', clean=True)
# more people out of the same Israeli voices: another way of speaking (tag in voices_eleven.json) and another pace, which also makes the voice deeper or higher. Two people of one voice never meet in a scene
_p('m1b', 'm', 'adult', 'fan who shouted for ninety minutes', 'fan thug driver customer', base='m1')
_p('m1c', 'm', 'young', 'plays records until five in the morning', 'busker musician tel_aviv_hipster drummer', w=0.6, base='m1')
_p('m2b', 'm', 'young', 'soldier on leave', 'soldier_on_leave student passenger first_timer', base='m2')
_p('m2c', 'm', 'young', 'always late, always explaining', 'student delivery first_timer customer caller', base='m2')
_p('m3b', 'm', 'adult', 'chairman of the house committee', 'neighbour resident inspector parking_attendant', base='m3')
_p('m4b', 'm', 'adult', 'taxi driver, knows a shorter way', 'taxi sherut driver bus_driver', base='m4')
_p('m4c', 'm', 'old', 'kibbutz man who moved to the city', 'veteran grandpa pedestrian resident', w=0.8, base='m4')
_p('m5b', 'm', 'adult', 'estate agent', 'hitech host_shop trader seller resident', base='m5')
_p('m5c', 'm', 'adult', 'reservist, two hundred days', 'guard organiser builder driver', base='m5')
_p('m6b', 'm', 'adult', 'stall holder of the Carmel market', 'trader seller flag_seller corn_seller fan', base='m6')
_p('m6c', 'm', 'old', 'grandfather from the Hatikva quarter', 'grandpa baker neighbour resident', w=0.8, base='m6')
_p('m7b', 'm', 'old', 'ninety, remembers the sand dunes', 'grandpa veteran', w=0.5, clean=True, base='m7')
_p('m9b', 'm', 'adult', 'bachelor after the third glass', 'customer passenger', w=0.25, base='m9')
_p('m9c', 'm', 'old', 'pensioner on the bench', 'grandpa veteran pedestrian customer', w=0.8, base='m9')
_p('m10b', 'm', 'adult', 'leads a team in hi-tech', 'hitech customer', base='m10')
_p('m11b', 'm', 'adult', 'worries about everything', 'customer resident passenger caller parking_attendant', base='m11')
_p('m12b', 'm', 'adult', 'nurse on the way home from the night shift', 'medic cleaner resident ambulance', base='m12')
_p('m13b', 'm', 'old', 'plays matkot every morning', 'grandpa veteran falafel_rival trader', w=0.8, base='m13')
_p('m15', 'm', 'adult', 'gardener of the city', 'resident driver builder cleaner passer', base='stage_m')
_p('m16', 'm', 'adult', 'sells wine and opinions', 'waiter trader host_shop customer passer', base='dj')
_p('f1b', 'f', 'young', 'finished with dating', 'waiter barista student customer', base='f1')
_p('f2b', 'f', 'young', 'waitress after a double shift', 'waiter barista cashier passenger', base='f2')
_p('f3b', 'f', 'adult', 'Pilates teacher without mercy', 'customer organiser inspector resident', base='f3')
_p('f3c', 'f', 'old', 'widow who still corrects everybody', 'grandma resident neighbour customer', w=0.8, base='f3')
_p('f4b', 'f', 'adult', 'hairdresser', 'clothes seller customer resident cashier', base='f4')
_p('f4c', 'f', 'old', 'grandmother with a pot on the stove', 'grandma neighbour trader', w=0.9, base='f4')
_p('f5b', 'f', 'adult', 'yoga teacher', 'tel_aviv_hipster florist busker', w=0.8, base='f5')
_p('f5c', 'f', 'old', 'pensioner with two shopping bags', 'grandma customer pedestrian', w=0.8, base='f5')
_p('f6b', 'f', 'young', 'new manager of everything', 'hitech reporter organiser first_timer caller', base='f6')
_p('f7b', 'f', 'old', 'owns the balcony', 'grandma neighbour', w=0.5, clean=True, base='f7')
_p('f9b', 'f', 'young', 'first week in Tel Aviv', 'first_timer tourist influencer customer', base='f9')
_p('f10b', 'f', 'young', 'on the way to something better', 'delivery scooter_rider driver passenger', base='f10')
_p('f11', 'f', 'adult', 'lawyer, never loses', 'hitech customer resident driver', base='stage_f')
_p('f12b', 'f', 'young', 'works in the clothes shop', 'clothes cashier student', w=0.8, clean=True, base='f12')
# only laughs, coughs and the like, never a word
_p('s_m1', 'm', 'young', 'sounds', extra=True)
_p('s_m2', 'm', 'young', 'sounds', extra=True)
_p('s_m3', 'm', 'adult', 'sounds', extra=True)
_p('s_m4', 'm', 'adult', 'sounds', extra=True)
_p('s_m5', 'm', 'old', 'sounds', extra=True)
_p('s_f1', 'f', 'adult', 'sounds', extra=True)
_p('s_f2', 'f', 'young', 'sounds', extra=True)
_p('s_f3', 'f', 'adult', 'sounds', extra=True)
_p('s_f4', 'f', 'old', 'sounds', extra=True)
_p('s_f5', 'f', 'old', 'sounds', extra=True)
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
def model(u=None, crowd=()): return 'v4'    # the owner, 30 December: every new line in v4. Lines recorded in Turbo before that stay until somebody hears a reason to replace them
def direct(u, v):
    """the text with its stage directions. The writer's own word (act) wins; else mood and shout. v = entry of the voice table"""
    m, a = u.get('mood') or 0, u.get('act')
    how = a or ('shouting furiously' if u.get('shout') and m >= .8 else 'shouting angrily' if u.get('shout') and m >= .5 else 'shouting' if u.get('shout') else 'furious' if m >= .8 else 'angry' if m >= .6 else 'annoyed' if m >= .45 else '')
    tag = ', '.join(w for w in (v.get('tag'), how) if w); return (f'[{tag}] ' if tag else '')+(u.get('say') or u['he'])

WAIT = {p['id'] for p in P.values() if p['base'] != p['id'] and p['id'] not in ('m15', 'm16')}      # get no lines yet: the owner has to hear them first (listen5.mp3). Empty = everybody works
ACCENT = set('ye_m iq_m es_m bb_f fr_y us_f fi_f'.split())     # come from somewhere else: only for figures who do so too, never for anybody in the street
# types of the city (game/data/dialogue/types.js, pulse.js): who may say their lines, chosen by hand. The owner wants no foreign voice where nobody comes from abroad
SUIT = {k: v.split() for k, v in dict(ty_snob='f3 f12 f6', ty_north='m25 f10 m10 f3', ty_poser='f1', ty_snapper='m2', ty_hipster='m2 m16', ty_tech='m1 m10 f6', ty_mat='f9 f5', ty_gym='m14', ty_walker='f2 f1',
    ty_slipper='m4', ty_savta='f7', ty_courier='m1 m14', ty_agent='m10', ty_kid='m2 f12 f9', ty_exkid='m6 m16', ty_soldier='m2', ty_french='fr_y m13', ty_taglit='us_f f2', ty_guide='m9', ty_surfer='m2', ty_winer='f4 m16',
    ty_dj='m16', ty_date='m1 f6', ty_bride='f1', ty_groom='m2', ty_photog='m5', ty_winter='f10', ty_summer='m2', ty_voice='f4', ty_warden='m4 m15', ty_smoker='f4', ty_investor='m5 m10', ty_catlady='f7', ty_blower='m6', ty_vegan='f9', ty_shawarma='m6').items()}
def fit(p, who, sex, age, hot_, roles):
    """how well a person suits a line, 0 = not at all. roles = cast.js, for roles that nobody in P has"""
    if sex and p['sex'] != sex: return 0
    own = next((SUIT[w] for w in who if w in SUIT), None)
    if own: return max(0, 1-.25*own.index(p['id'])) if p['id'] in own else 0
    if hot_ and p['clean'] or p['id'] in WAIT: return 0
    who = [w for w in who if w != 'neutral']
    if p['id'] in ACCENT and not p['roles'] & set(who): return 0
    if not who: return 0 if p['extra'] or p['id'] in ACCENT or age and p['age'] != age or not age and p['age'] == 'old' and p['w'] < .5 else p['w']
    if p['roles'] & set(who): return (3 if p['extra'] else 1)*(1 if not age or p['age'] == age else .3)
    return 0 if p['extra'] or any(set(who) & q['roles'] for q in P.values()) else .5 if any(roles.get(w, {}).get('age', p['age']) == p['age'] for w in who) else .05
def rank(key, who, sex=None, age=None, hot_=False, roles={}, taken=()):
    """everybody who could say it, best first. The order hangs only on the line and the person: new lines never move old ones"""
    taken = {P[t]['base'] for t in taken if t in P}; C = [(fit(p, who, sex, age, hot_, roles), p) for p in P.values() if p['base'] not in taken]
    if not any(k for k, _ in C): C = [(1 if not p['extra'] and not (hot_ and p['clean']) and (not sex or p['sex'] == sex) else 0, p) for p in P.values() if p['base'] not in taken]
    return [p for _, p in sorted(((math.log(h(key, p['id']))/k, p) for k, p in C if k), key=lambda q: -q[0])]

# the people of the missions: one voice for each, the same in every chapter (names of game/data/missions/cast.js; me = hero). radio = the woman who reads the news, blue and white = calls from the crowd
PART = dict(me='hero', mazal='f7', dubi='m7', rita='f4', gabi='m5', moti='m6', tal='m4', tomer='m9', nati='m1', shira='f1', yair='m2', gadi='m8', rafi='m3', hana='f3', shimon='m13', roni='f5', ofer='ru_m', sigal='f6', dor='m12', noa='f2', boaz='m10', zvika='m11', radio='f10', stage='stage_m', blue='f9', white='ar_m', cop='cop_m', extra='m3', samira='ar_f', doc='dj', cop2='cop_f')
def takes(units, roles={}, done=(), rates={}, scenes=None):
    """the list of recordings [{ id, voice, to, level, u, heard }]: level 1 = every line once, as said to a man (the player is one); 2 = everyday lines a second time, until every voice of the circle has one of the kind; 9 = as said to a woman.
    Lines of a kind are dealt evenly over all who suit them. done = names of recordings that exist, id|voice|to: those keep their voice"""
    ways, talks, kinds, out, has, weight, old = {}, {}, collections.OrderedDict(), [], collections.Counter(), collections.Counter(), {}
    noise = [u for u in units if u['type'] == 'sound']; units = [u for u in units if u['type'] != 'sound']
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
            L = ways[id]; u = L[0]; sexes = {q['sex'] for q in L}; sex = None if len(sexes) > 1 or 'any' in sexes else u['sex']; age = u['age'] if u['age'] != 'adult' else None; loud = hot(u) and u['file'] not in ('road', 'people', 'menu')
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
        mine = [i for i, q in part.items() if q[0] == sc]; V = {'me':'hero'}; words = {r:sum(len(ways[i][0]['he']) for i in mine if part[i][1] == r) for r in C}
        for r in sorted(C, key=lambda r: C[r]['sex'][0] in '!='):
            c = C[r]; s = c['sex']; o = P[V[s[1:]]]['sex'] if s[0] in '!=' and s[1:] in V else None; sex = s if s in ('m', 'f') else o if o and s[0] == '=' else {'m':'f', 'f':'m'}.get(o); own = [i for i in mine if part[i][1] == r]
            was = next((v for i in own for v in old.get(i, [])), None); parts[was] += 1; V[r] = was or choose(f'{sc}/{r}', [c['who']] if c.get('who') else ['neutral'], sex, c.get('age') if c.get('age') != 'adult' else None, any(hot(ways[i][0]) for i in own), V.values(), words[r], True)
        for n, i in enumerate(mine):
            r, t = part[i][1:]; v = V.get(r) or V.setdefault('*', None) or next((q for j in mine if part[j][1] not in C for q in old.get(j, []) if q not in V.values()), None) or choose(f'{sc}/*', ['neutral'], None, None, False, [x for x in V.values() if x], 40); V[r] = v; to = P[V[t]]['sex'] if V.get(t) else 'm'; u = way(i, P[v]['sex'], to) or ways[i][0]
            two = u['to'] != 'any' and len({q['to'] for q in ways[i] if q['sex'] in (P[v]['sex'], 'any')}) > 1; out.append(dict(id=i, voice=v, to=u['to'] if two else None, level=1, u=u, heard=.45, scene=None if v == 'hero' else sc, n=n, model='v4'))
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
    out[:0] = [dict(id=u['id'], voice=v, to=None, level=1, u=u, heard=20., model='turbo' if u['file'] == 'sounds' else 'v4') for u in noise for v in u['voices']]
    for t in out: t['model'] = t.get('model') or model(t['u'], [ways[i][0] for i in talks.get(t['u']['kind'], ()) if i != t['id']] if t['u']['type'] == 'talk' else ())
    return out
