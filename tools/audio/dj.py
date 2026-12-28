"""Stage 4c: Golem, the robot host of Radio Balagan. Twelve short idents, six in English and six in Hebrew.

    python dj.py [names]

espeak-ng -> WORLD (stepped monotone, bigger skull) -> channel vocoder with a growling carrier -> tin and stone resonances.
He is plainly a machine and imitates nobody. `title` / `titleHe` in audio.json carry the spoken line for subtitles.
"""
import sys

import numpy as np
import pyworld as pw

import drums as D
import dsp
import fx
import inst as I
import voice as vc
from bank import put, write_index
from dsp import SR, TAU, conv, dec, eq, fade, hp, lp, norm, place, reverb_ir, rng, sat, secs, seg, tt, undb, unit, white

SOUNDS = {}
FS = vc.FS

# name: (what is spoken, language, english subtitle, hebrew subtitle, opening, closing)
LINES = {
    'dj_en_1': ("You are listening to, Radio [[bala#g'A:n]]... I am, Golem... I was built from clay, spare parts, and, unpaid parking tickets.", 'en',
                "You are listening to Radio Balagan. I am Golem. I was built from clay, spare parts, and unpaid parking tickets.",
                "אתם מאזינים לרדיו בלגן. אני גולם. בנו אותי מחימר, חלקי חילוף ודוחות חניה שלא שולמו.", 'motif', 'thunk'),
    'dj_en_2': ("Traffic report... [[kapl'an]]: not moving... [[aja#l'0n]]: not moving... My left knee: also, not moving.", 'en',
                "Traffic report. Kaplan: not moving. Ayalon: not moving. My left knee: also not moving.",
                "דיווח תנועה. קפלן: לא זז. איילון: לא זז. הברך השמאלית שלי: גם לא זזה.", 'beeps', 'servo'),
    'dj_en_3': ("It is thirty nine degrees, in the shade... There is no shade... Here is some music.", 'en',
                "It is thirty-nine degrees in the shade. There is no shade. Here is some music.",
                "שלושים ותשע מעלות בצל. אין צל. הנה קצת מוזיקה.", 'motif', 'tek'),
    'dj_en_4': ("Parking tip... There is one free spot, in Tel Aviv... It has been occupied, since nineteen eighty four.", 'en',
                "Parking tip. There is one free spot in Tel Aviv. It has been occupied since nineteen eighty-four.",
                "טיפ חניה. יש מקום פנוי אחד בתל אביב. הוא תפוס מאז אלף תשע מאות שמונים וארבע.", 'beeps', 'thunk'),
    'dj_en_5': ("Golem tried falafel today... Golem has no mouth... The tahini, is now, in my motherboard.", 'en',
                "Golem tried falafel today. Golem has no mouth. The tahini is now in my motherboard.",
                "גולם ניסה היום פלאפל. לגולם אין פה. הטחינה עכשיו בלוח האם שלי.", 'darb', 'glitch'),
    'dj_en_6': ("Breaking news... A scooter, has stopped, at a red light... Scientists, are on the way.", 'en',
                "Breaking news: a scooter has stopped at a red light. Scientists are on the way.",
                "מבזק: קורקינט עצר ברמזור אדום. מדענים בדרך למקום.", 'alarm', 'tek'),
    'dj_he_1': ("k'an g'olem _:_: Q\"'adjo balag'an _:_:_: an'i l'o ben ad'am _: av'al g'am an'i meXap'es Xanaj'a", 'he',
                "Golem here, Radio Balagan. I am not human, but I am also looking for parking.",
                "כאן גולם, רדיו בלגן. אני לא בן אדם, אבל גם אני מחפש חניה.", 'motif', 'thunk'),
    'dj_he_2': ("div'uaX tnu'a _:_:_: pk'ak _:_:_:_: veaXS'av _: hataXaz'it _:_:_: pk'ak _: im laX'ut", 'he',
                "Traffic report: jam. And now the forecast: jam, with humidity.",
                "דיווח תנועה: פקק. ועכשיו התחזית: פקק עם לחות.", 'beeps', 'tek'),
    'dj_he_3': ("X'am li bameab'ed _:_:_:_: m'iSehu s'am al'aj _: lim'on _: ven'ana", 'he',
                "My processor is hot. Somebody put lemon and mint on me.",
                "חם לי במעבד. מישהו שם עליי לימון ונענע.", 'servo', 'glitch'),
    'dj_he_4': ("Seel'a kijum'it _:_:_: im mats'ati Xanaj'a _: veaf eX'ad l'o Q\"a'a _:_:_: hi beem'et _: kaj'emet", 'he',
                "An existential question: if I found parking and nobody saw it, does it really exist?",
                "שאלה קיומית: אם מצאתי חניה ואף אחד לא ראה, היא באמת קיימת?", 'motif', 'servo'),
    'dj_he_5': ("hizm'anti fal'afel _: bl'i XaQ\"'if _:_:_:_: hamoX'eQ\" bik'eS mim'eni _: teud'at zeh'ut", 'he',
                "I ordered falafel without hot sauce. The man asked to see my ID.",
                "הזמנתי פלאפל בלי חריף. המוכר ביקש ממני תעודת זהות.", 'darb', 'tek'),
    'dj_he_6': ("hakoQ\"kin'et SelaX'em _: Xon'e li _: al haQ\"'egel _:_:_:_: tod'a _: Sehe:z'antem _: leQ\"'adjo balag'an", 'he',
                "Your scooter is parked on my foot. Thank you for listening to Radio Balagan.",
                "הקורקינט שלכם חונה לי על הרגל. תודה שהאזנתם לרדיו בלגן.", 'alarm', 'thunk'),
}


def speak(text, lang):
    if lang == 'en':
        return vc.say(text, 'en-gb', 'm3', 146, 38, gap=1)
    return vc.say(f'[[{text}]]', 'he', 'm3', 136, 38)


def shorten(x, longest=.36):
    """keep the comic pauses but never longer than `longest` seconds"""
    w = int(.01 * FS)
    e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same'))
    q = e < .012 * e.max()
    out, i, n = [], 0, len(x)
    while i < n:
        j = i
        while j < n and q[j] == q[i]:
            j += 1
        s = x[i:j]
        if q[i] and len(s) > longest * FS:
            h = int(longest * FS / 2)
            s = np.concatenate([s[:h], s[-h:]])
        out.append(s)
        i = j
    return np.concatenate(out)


def bands_of(x, edges):
    return [dsp.bp(x, a, b, 2) for a, b in zip(edges[:-1], edges[1:])]


def robot(x, r, base=92.0):
    """-> 44.1 kHz mono"""
    x = shorten(vc.trim(x, .004, 200))
    f, t = pw.harvest(x, FS, f0_floor=55, f0_ceil=300, frame_period=5.0)
    f = pw.stonemask(x, f, t, FS)
    sp, ap = pw.cheaptrick(x, f, t, FS), pw.d4c(x, f, t, FS)
    v = f > 0
    med = np.median(f[v])
    # pitch steps: one value per voiced run, whole tones only
    st = np.zeros(len(f))
    k = np.nonzero(v)[0]
    last = 0.0
    for run in np.split(k, np.nonzero(np.diff(k) > 1)[0] + 1):
        for a in range(0, len(run), 26):
            q = run[a:a + 26]
            last = float(np.clip(np.round(12 * np.log2(np.median(f[q]) / med) / 2) * 2, -4, 4))
            st[q[0]:] = last
    fc = base * 2 ** (st / 12)
    big = vc.warp_env(sp, .95, 1.04)
    flat = pw.synthesize(np.ascontiguousarray(np.where(v, fc, 0.0)), np.ascontiguousarray(big), np.ascontiguousarray(ap), FS, 5.0)
    flat = vc.up2(flat)
    n = len(flat)
    # carrier: two saws a hair apart, a growl an octave down, hiss for consonants
    ff = np.interp(np.arange(n) / SR, t, fc)
    vv = lp(np.interp(np.arange(n) / SR, t, v.astype(float)), 40, 1)
    car = dsp.saw(ff) + .7 * dsp.saw(ff * 1.006, ph=.4) + .5 * dsp.pulse(ff * .5, pw=.3)
    car = unit(car) * (.12 + .88 * vv) + unit(white(n, r)) * (.05 + 1.0 * (1 - vv))
    edges = np.geomspace(110, 10500, 33)
    out = np.zeros(n)
    for m, c in zip(bands_of(flat, edges), bands_of(car, edges)):
        env = np.maximum(lp(np.abs(m), 58, 2), 0)
        lev = np.sqrt(np.maximum(lp(c ** 2, 20, 1), 1e-10))
        out += c / lev * env
    y = .42 * unit(out) + .78 * unit(flat)          # enough of the plain voice to keep every word clear
    # tin box, stone chest, a trace of ring modulation
    y = y * (1 + .14 * np.sin(TAU * 52 * tt(n)))
    d = secs(.0037)
    c = y.copy()
    for g, m in ((.20, 1), (-.09, 2), (.04, 3)):
        c[m * d:] += g * y[:-m * d]
    c += .5 * dsp.reson(y, 178, 3) + .25 * dsp.reson(y, 1240, 5)
    c = eq(hp(c, 85, 2), ('peak', 320, -3, .9), ('peak', 2900, 5, .8), ('high', 7000, 2))
    c = dsp.compress(unit(c) * .2, -20, 4, .004, .10, 6)
    return sat(c * 2.2, 1.7, .1) / 2.2


# ---------------------------------------------------------------- little noises around the voice
def servo(d, r, up=True):
    n = secs(d)
    f = np.interp(np.linspace(0, 1, n), [0, .25, .8, 1], [210, 420, 470, 250] if up else [430, 380, 200, 90])
    f = f * (1 + .012 * lp(white(n, r), 60, 1) * 8)
    y = dsp.reson(dsp.saw(f), 900, 1.2) + .5 * dsp.reson(dsp.pulse(f * 6.0, pw=.3), 2400, 4) + .10 * dsp.bp(white(n, r), 1500, 6000, 1)
    return fade(unit(y) * np.sin(np.linspace(0, np.pi, n)) ** .5, .01, .03)


def thunk(r, v=1.0):
    """a clay chest is knocked"""
    n = secs(.28)
    return v * (fx.thump(n, 170, 92, .11) + .5 * norm(dsp.modal(n, [236, 392, 610, 1010], [.10, .07, .05, .03], [1, .8, .6, .4])) + .3 * D.click(n, r, 600, 3500, .01))


def opening(kind, r):
    n = secs(1.5)
    y = np.zeros(n)
    if kind == 'motif':                                   # three-note station motif
        for t, m, v in ((0, 74, .8), (.14, 75, .7), (.28, 81, 1.0)):
            place(y, I.bell(m, 1.0, v, r, 2.76, 1.4), secs(t), .55)
        place(y, thunk(r, .7), secs(.28))
        return y[:secs(.98)]
    if kind == 'beeps':
        for i, m in enumerate((81, 81, 86)):
            q = secs(.075 if i < 2 else .16)
            place(y, fade(np.sin(TAU * dsp.mtof(m) * tt(q)) + .3 * np.sin(2 * TAU * dsp.mtof(m) * tt(q)), .003, .01), secs(.13 * i), .42)
        return y[:secs(.62)]
    if kind == 'darb':
        for t, k, v in ((0, 'doum', 1), (.16, 'tek', .8), (.24, 'ka', .6), (.32, 'tek', .9), (.48, 'doum', 1), (.64, 'sak', 1)):
            place(y, D.darbuka(k, v, r), secs(t), .8)
        return y[:secs(.95)]
    if kind == 'alarm':
        for i in range(4):
            q = secs(.10)
            place(y, fade(dsp.lp(dsp.pulse(np.full(q, (740, 988)[i % 2]), pw=.3), 3000, 1), .003, .012), secs(.115 * i), .32)
        return y[:secs(.66)]
    place(y, servo(.45, r), 0, .28)
    place(y, thunk(r, .8), secs(.44))
    return y[:secs(.80)]


def closing(kind, r):
    y = np.zeros(secs(.8))
    if kind == 'thunk':
        place(y, thunk(r), 0, .8)
    elif kind == 'servo':
        place(y, servo(.5, r, False), 0, .28)
        place(y, thunk(r, .5), secs(.5))
    elif kind == 'tek':
        for t, k, v in ((0, 'doum', 1), (.15, 'tek', .9)):
            place(y, D.darbuka(k, v, r), secs(t), .8)
    else:                                                 # something wet inside the electronics
        for i in range(9):
            q = secs(r.uniform(.012, .045))
            place(y, fade(dsp.crush(np.sin(TAU * r.uniform(300, 2600) * tt(q)) * .8, 4, 6000), .001, .002), secs(.055 * i + r.uniform(0, .02)), .30)
        place(y, thunk(r, .6), secs(.55))
    return y


def make(name):
    text, lang, en, he, a, z = LINES[name]
    r = rng('dj', name)
    v = robot(speak(text, lang), r)
    v = v * undb(-19 - dsp.lufs(v))
    o, c = opening(a, r), closing(z, r)
    o, c = o * undb(-23 - dsp.lufs_m(o)), c * undb(-23 - dsp.lufs_m(c))
    n = len(o) + len(v) + len(c) + secs(.5)
    y = np.zeros(n)
    place(y, o, 0)
    place(y, v, len(o) + secs(.05))
    place(y, c, len(o) + len(v) + secs(.16))
    ir = reverb_ir({250: .28, 1000: .24, 4000: .14}, rng('dj-room'), pre=.006, er=6, er_len=.02, ch=1)
    y = dsp.verb(y, ir, .05, 1.0, tail=False)
    y = dsp.limiter(y * undb(3), -1.6, .003, .06)
    put(name, y, 'dj', br=64, file_lufs=-16, peak=-1.3, title=en, titleHe=he, gain=.7)


for _k in LINES:
    SOUNDS[_k] = lambda k=_k: make(k)

if __name__ == '__main__':
    for nm_ in (sys.argv[1:] or SOUNDS):
        SOUNDS[nm_]()
    write_index()
