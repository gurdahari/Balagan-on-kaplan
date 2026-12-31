"""Hand-made facts about the 33 Rocketbox avatars: what every UV island is, tags for the game, texture edits (see avatar_paint.py).
Island numbers come from avatar_islands.islands().  Letters: S skin, T upper garment, B lower garment, F shoes, H headwear, R hair, X other
(never recoloured), D drop.  Islands that are not listed are guessed from the bones they follow (guess())."""

PART = {'S': 0, 'X': 6, 'T': 1, 'B': 2, 'H': 3, 'R': 4, 'F': 5, 'head': 7}          # value of the optional per-vertex buffer pt<i>

LABEL = {
 'business_female_02': 'T0,3,4,7,8,16,17,20 X11,12,15 B1,2,18,19 S5,6 F9,10,13,14',
 'business_male_04':   'T3,4,11-15,23,24 X2,5,6,16,17,20-22,25-29 B0,1 S7,8 F9,10,18,19',
 'business_male_06':   'T0,3,4,7,12-14 B1,2 S5,6 F8-11',
 'construction_male_07': 'T3,4,10,14-18,20,22 X2,5,6,19,23,24 D21 B0,1 S7,8 F9,11-13',
 'delivery_male_01':   'T0,3,4,7,15,16 X14 B1,2 S5,6 F8-13,17,18',
 'female_adult_01':    'T0,7,12,13,15,16 S3-6,14 B1,2 F8-11',
 'female_adult_04':    'T0,6,10,13,14,18,21,26,33 X5,7,22-25,27-32,34,35 S3,4,17 B1,2,19,20 F8,9,11,12,15,16',
 'female_adult_05':    'T0,3,4,9,12,13,18,19 X7,8,16,17,24,25 B1,2 S5,6,10,11 F14,15,20-23',
 'female_adult_06':    'T0-5,10,11 S6,7 F8,9,12,13',
 'female_adult_08':    'T0 S3-6 B1,2 F8-11,14,15,17,18 X7,12,13,16',
 'female_adult_12':    'T0,1,6,11,23,24 S4,5,7,8,18-20 B2,3,12-15 F9,10,16,17,21,22',
 'female_adult_13':    'T0,11-14,21,22 X7,8,15-17,23,24,27-32 S3-6,20 B1,2 F9,10,18,19,25,26',
 'female_adult_15':    'T0,3,18 S4-7,17 B1,2,14-16 F8-13,19-22 X23-26',
 'female_adult_17':    'T0,3,12,20 S4-7,13 B1,2,16,17 F8-11 X14,15,18,19',
 'male_adult_01':      'T0,7,8,13-15 S1,2,5,6,16,17 B3,4 F9-12',
 'male_adult_03':      'T0,3,4,12,13,15,16 X7,14 S5,6 B1,2 F8-11',
 'male_adult_04':      'T2-6 X9,12-16,21,22,24-27 B0,1,19,20 S7,8 F10,11,17,18,23,28-30',
 'male_adult_05':      'T3,4,7 X0,5,6,10,13-16,19,20,23-28 B1,2 S8,9 F11,12,17,18,21,22',
 'male_adult_06':      'T0,3,4 S5,6 B1,2 F7-10 X11-15',
 'male_adult_08':      'T0,3,4,9-11,15-18 X14 S5,6 B1,2 F7,8,12,13',
 'male_adult_09':      'T0,5,6 S3,4 B1,2 F7-10',
 'male_adult_11':      'T0,5,6,9 S3,4 B1,2 F7,8,10,11',
 'male_adult_12':      'T0,3-5,13,14 X8 B1,2 S6,7 F9-12',
 'male_adult_14':      'T0,3,4,9,10,13,14 B1,2 S5,6 F7,8,11,12',
 'male_adult_16':      'T0,5,6 B1,2 S3,4 F7-10 X11-15',
 'male_adult_17':      'T0,3,4,7,8 X13-20 B1,2 S5,6 F9-12 H22-24,35',
 'male_adult_18':      'T0,3-5,10,13-17 B1,2 S6,7 F8,9,11,12,18-22',
 'male_adult_20':      'T0,3,4,7,12-14 B1,2 S5,6 F8-11',
 'medical_male_02':    'T0,3,4,7,10-12 X15,16 B1,2 S5,6 F8,9,13,14,17-20',
 'police_female_01':   'S61-64 D119-126,129-140',                         # D: handcuffs
 'police_male_01':     'T0,3,4,8 B1,2 X5 S6,7,15,16 F9-14',
 'police_male_07':     'T2,3,8,11-13,16-18,23,24 X4,5,19-22,25-30 B0,1 S6,7 F9,10,14,15',
 'sports_male_04':     'T0 S1-4,9,10 B5,6,15,16 X11,12 F7,8,13,14',
}
# head-material islands besides the face: hair unless listed here
HEAD = {'female_adult_06': 'H', 'male_adult_17': 'H', 'police_male_01': 'H', 'police_female_01': 'X', 'female_adult_12': 'R'}
# materials: hair cards by default when the name ends in _opacity
MATS = {'f202_opacity': 'D', 'f015_glasses': 'X', 'm107_helmet': 'X', 'm157_helmet': 'X', 'm157_equipment': 'X', 'm220_equipment': 'X', 'm157_opacity': 'D',
        'm157_pistol': 'D', 'm157_shotgun': 'D', 'm157_machinegun': 'D', 'm220_pistol': 'D'}
BALD = dict.fromkeys(['business_male_04', 'male_adult_14', 'male_adult_03', 'male_adult_11'], 1)                       # scalp only where it looks like hair
BEARD = {'male_adult_04', 'male_adult_05', 'male_adult_17', 'male_adult_20', 'police_male_01', 'police_male_07', 'delivery_male_01', 'sports_male_04', 'business_male_04'}      # beard or stubble in the picture
BOB = {'female_adult_05', 'female_adult_03', 'business_female_03'}                     # painted hair hangs over the ears
UNIFORM = {'medical_male_02', 'police_female_01', 'police_male_01', 'police_male_07'}        # keep their colours: tint mask is 1.0 everywhere

# islands left out of the last level of detail (small gear inside or on top of bigger pieces), and islands moved back there by some metres
LAST_DROP = {'police_female_01': '69-103,106,108,109,111-115', 'police_male_01': '5,36-46'}
LAST_BACK = {'police_female_01': ('61-64', .009)}
# long garments with walking legs under them: covered legs are looked for further away and move inwards more (factor)
LONG = {'female_adult_06': 3.5, 'female_adult_15': 1.8}

TAGS = {
 'business_female_02': 'older business', 'business_male_04': 'older business bald', 'business_male_06': 'young business shirt', 'construction_male_07': 'worker hivis helmet',
 'delivery_male_01': 'young casual beard beanie worker', 'female_adult_01': 'young casual', 'female_adult_04': 'young casual jacket', 'female_adult_05': 'young casual business',
 'female_adult_06': 'older hijab long_dress long_skirt modest', 'female_adult_08': 'young casual', 'female_adult_12': 'young hoodie casual shorts', 'female_adult_13': 'older casual vest',
 'female_adult_15': 'young casual skirt', 'female_adult_17': 'young casual', 'male_adult_01': 'young casual shorts', 'male_adult_03': 'older business tweed', 'male_adult_04': 'young hoodie jacket casual beard',
 'male_adult_05': 'older casual vest beard', 'male_adult_06': 'young casual', 'male_adult_08': 'casual business shirt', 'male_adult_09': 'young casual', 'male_adult_11': 'young casual shirt',
 'male_adult_12': 'young casual jacket denim', 'male_adult_14': 'older casual shirt', 'male_adult_16': 'young casual', 'male_adult_17': 'young hoodie cap casual beard', 'male_adult_18': 'young hoodie hood_up casual',
 'male_adult_20': 'young hoodie casual', 'medical_male_02': 'medic uniform', 'police_female_01': 'police riot helmet uniform', 'police_male_01': 'police uniform cap', 'police_male_07': 'police detective vest uniform',
 'sports_male_04': 'young sport shorts',
}
LIDS = {}                                    # how far the upper eyelids are lowered, degrees (4.5 men, 2.5 women unless listed)
SHOWN_SEX = {'police_female_01': 'f'}       # built on the male skeleton, but the person is a woman

def parse(s):
    out = {}
    for w in s.split():
        k, r = w[0], w[1:]
        for p in r.split(','):
            a, _, b = p.partition('-')
            for i in range(int(a), int(b or a) + 1): out[i] = k
    return out

def numbers(s): return [i for p in s.split(',') if p for i in range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1)]

def guess(isl):
    w = dict(zip(('root','pelvis','spine','spine1','spine2','neck','head','clavL','armL','foreL','handL','clavR','armR','foreR','handR','thighL','calfL','footL','toeL','thighR','calfR','footR','toeR'), isl['w']))
    if w['footL'] + w['footR'] + w['toeL'] + w['toeR'] > .5 and isl['lo3'][1] < .13: return 'F'
    if w['handL'] + w['handR'] > .5 and isl['tris'] > 150: return 'S'
    if w['thighL'] + w['thighR'] + w['calfL'] + w['calfR'] > .5: return 'B'
    return 'T'
