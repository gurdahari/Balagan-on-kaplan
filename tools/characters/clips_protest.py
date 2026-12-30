"""Step 2e: the Saturday evening protest: people moving with the drums, speakers on the stage, the street around it.

Everything marked (beat) lasts 0.96 s or 1.92 s (125 beats per minute, one beat = 0.48 s) at 25 frames per second, the strong moment is at t = 0.
Hand-keyed with the kit in pose.py; same conventions: metres / degrees for the reference man, +X own left, +Y up, +Z forward.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, TAU
from clips_author import clip, H, B, breathe, life, prop, step, rods, on_ground, held_pole, walking, tilt_axis, MOUTH, DRUM, TRUNK, ARMS, Y
from clips_more import both, SH
BEAT = .48

def beat(name, n=2, **k):
    """loop of n beats"""
    c = Clip(name, BEAT * n, 25, True, frame=dict({'lh': 'up', 'rh': 'up'}, **k.pop('frame', {})), **k); c.meta['beats'] = n; c.k('headref', .8); return c
def bump(T, at, up, hold, down):
    """periodic pulse: rises during `up` seconds, is 1 from `at` for `hold` seconds, falls during `down`"""
    def f(t): d = np.mod(np.asarray(t, float) - at + up, T); return np.where(d < up, smooth(d / up), np.where(d < up + hold, 1.0, 1 - smooth((d - up - hold) / down)))
    return f
def drive(c, ch, *terms):
    """channel = sum of vectors times functions of time; a term is a vector or (vector, function)"""
    d = len(terms[0][0] if isinstance(terms[0], tuple) and callable(terms[0][-1]) else terms[0]); c.k(ch, tuple([0.] * d))
    for q in terms:
        v, f = q if isinstance(q, tuple) and callable(q[-1]) else (q, lambda t: np.ones(len(t))); c.add(ch, lambda t, v=v, f=f: np.asarray(f(t), float)[:, None] * np.asarray(v, float))
    return c
def wave(T, n=1, ph=0.0): return lambda t: np.sin(TAU * (n * np.asarray(t, float) / T + ph))
def hanging(c, h, a=1.0, n=1, ph=.3):
    """a loose arm at the side, swinging a little"""
    sg = 1 if h == 'lh' else -1; c.frame[h] = 'chest'; c.k(h, (sg * .275, -.495, .085)); c.osc(h, (sg * .008 * a, .012 * a, .030 * a), n, ph); return c

# ================================================================ demonstrators on the beat
@clip
def chant_fist():
    """right fist punched high above the head once per loop, knees and head give on both beats"""
    c = beat('chant_fist'); T = c.T; up = bump(T, 0, .20, .10, .40); late = bump(T, .05, .22, .08, .40); load = bump(T, .72, .22, .02, .14); d = wave(T, 2, .25)
    drive(c, 'rh', (-.215, -.100, .285), ((.015, .665, .055), up), ((-.02, -.055, -.060), load), ((.0, .010, .0), wave(T, 6))); drive(c, 'rhf', (.06, .90, .42), ((.02, -.02, .06), up)); drive(c, 'rhp', (.80, -.20, .50), ((-.35, -.05, .25), up)); drive(c, 'rhe', (-.42, -.90, -.18), ((-.20, .25, .05), up)); c.k('rhs', 30.0); drive(c, 'shr', (0, 0), ((9, 4), up))
    drive(c, 'lh', (.255, -.375, .170), ((.015, .045, .035), late), ((0, .02, -.01), load)); c.k('lhf', (-.12, -.30, .95)); c.k('lhp', (-.93, -.10, -.10)); c.k('lhe', (.55, -.75, -.40))
    drive(c, 'pel', (0, -.028, 0), ((0, .020, 0), d), ((.030, .012, .012), up), ((-.022, -.012, -.010), load)); drive(c, 'pelr', (1, 0, 0), ((-2, 7, -2.5), up), ((3, -5, 1.5), load)); drive(c, 'chest', (3, 0, 0), ((-9, 8, -7), late), ((5, -6, 3), load), ((1.2, 0, 0), wave(T, 2, .1)))
    drive(c, 'head', (0, 0, 0), ((-11, 3, 3), late), ((7, 0, 0), load), ((2.0, 0, 0), wave(T, 2, .05))); c.k('lf', (.105, 0, .02, 10, 0, 0)); drive(c, 'rf', (-.150, 0, -.02, 24, 0, 0), ((0, 0, 0, 0, 20, 0), late)); return c
@clip
def chant_both():
    """both fists up, down, up; the second time a little higher and with a longer hold"""
    c = beat('chant_both', 4); T = c.T; a = lambda o: (lambda t: np.maximum(.90 * bump(T, o, .19, .08, .36)(t), bump(T, .96 + o, .20, .30, .38)(t))); L, R = a(.035), a(0.); m = a(.06); lo = lambda t: 1 - m(t); sh = lambda t: bump(T, 1.06, .08, .12, .12)(t) * np.sin(TAU * 5 * t)
    for h, sg, f in (('lh', 1, L), ('rh', -1, R)):
        drive(c, h, (sg * .215, -.110, .285), ((sg * .015, .685, .045), f), ((sg * .012, .012, 0), sh)); drive(c, h + 'f', (-sg * .06, .90, .42), ((0, .02, .02), f)); drive(c, h + 'p', (-sg * .80, -.20, .50), ((sg * .30, -.05, .25), f)); drive(c, h + 'e', (sg * .42, -.90, -.18), ((sg * .20, .25, .05), f)); c.k(h + 's', 30.0); drive(c, 'sh' + h[0], (0, 0), ((8, 3), f))
    drive(c, 'pel', (0, -.052, -.004), ((0, .052, .010), m), ((.022, 0, 0), wave(T, 1, .05))); drive(c, 'pelr', (4, 0, 0), ((-7, 0, 0), m), ((0, 5, -1.5), wave(T, 1, .0))); drive(c, 'chest', (7, 0, 0), ((-15, 0, 0), m), ((0, 4, 2.5), wave(T, 1, .1))); drive(c, 'head', (4, 0, 0), ((-16, 0, 0), m), ((0, 7, 1), wave(T, 1, .15)))
    c.k('lf', (.120, 0, .03, 14, 0, 0)); c.k('rf', (-.155, 0, -.01, 24, 0, 0)); c.add('lf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (13 * L(t))[:, None]); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (13 * m(t))[:, None]); return c
@clip
def clap_high():
    """hands meet above the head at t = 0 and open wide"""
    c = beat('clap_high'); T = c.T; cl = bump(T, 0, .22, .05, .34); cl2 = bump(T, .02, .24, .05, .34); d = wave(T, 2, .25)
    for h, sg, f in (('lh', 1, cl2), ('rh', -1, cl)):
        drive(c, h, (sg * .390, .310, .260), ((-sg * .348, .180, .030), f)); drive(c, h + 'f', (sg * .50, .80, .34), ((-sg * .54, .14, -.02), f)); drive(c, h + 'p', (-sg * .75, .10, .60), ((-sg * .25, -.10, -.56), f)); c.k(h + 'e', (sg * .72, -.68, -.05)); c.k(h + 's', 25.0); drive(c, 'sh' + h[0], (4, 0), ((9, 5), f))
    drive(c, 'pel', (0, -.030, 0), ((0, .018, 0), d), ((0, .010, .012), cl), ((.022, 0, 0), wave(T, 1, .1))); drive(c, 'pelr', (1, 0, 0), ((-3, 0, 0), cl), ((0, 4, -1.5), wave(T, 1, .05))); drive(c, 'chest', (2, 0, 0), ((-7, 0, 0), cl2), ((0, 5, 3), wave(T, 1, .15))); drive(c, 'head', (0, 0, 0), ((-8, 0, 0), cl2), ((3, 0, 0), wave(T, 2, .1)), ((0, 5, 2), wave(T, 1, .2)))
    c.k('lf', (.115, 0, .02, 12, 0, 0)); c.k('rf', (-.150, 0, .0, 24, 0, 0)); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (6 + 6 * d(t))[:, None]); return c
@clip
def clap_chest():
    """applause at chest height, one clap on every beat (two in the loop), the right hand does more of the way"""
    c = beat('clap_chest'); T = c.T; f = bump(BEAT, 0, .13, .03, .20); g = bump(BEAT, .01, .14, .03, .20); s = wave(T, 1, .1); n = bump(BEAT, .03, .16, .03, .24)
    drive(c, 'lh', (.200, -.150, .335), ((-.162, .020, .030), g), ((0, .010, 0), s)); c.k('lhf', (-.28, .62, .74)); drive(c, 'lhp', (-.86, .20, -.45), ((0, .0, .10), g)); c.k('lhe', (.80, -.65, -.05))
    drive(c, 'rh', (-.275, -.085, .320), ((.228, -.050, .035), f), ((0, .010, 0), s)); c.k('rhf', (.34, .66, .68)); drive(c, 'rhp', (.88, -.10, -.42), ((0, .0, .10), f)); c.k('rhe', (-.88, -.55, -.05))
    drive(c, 'pel', (0, -.022, 0), ((0, -.012, .004), n), ((.026, 0, 0), s)); drive(c, 'pelr', (2, 0, 0), ((0, 4, -2), s)); drive(c, 'chest', (4, 0, 0), ((3, 0, 0), n), ((0, 4, 3), s)); drive(c, 'head', (-3, 0, 0), ((6, 0, 0), n), ((0, 7, 2), wave(T, 1, .2)))
    c.k('lf', (.110, 0, .02, 12, 0, 0)); drive(c, 'rf', (-.150, 0, .01, 24, 0, 0), ((0, 0, 0, 0, 9, 0), n)); return c
@clip
def jump_chant():
    """hopping on both feet, one hop per beat, the ground is hit at t = 0 and .48; right arm up"""
    c = beat('jump_chant'); T = c.T; G = .15; A = BEAT - G; g = 9.81; v = g * A / 2; k = v * G / np.pi
    def y(t):                                       # ballistic in the air, a spring on the ground (ground contact from -.05 to +.10 s around the beat)
        d = np.mod(np.asarray(t, float) + .05, BEAT); return np.where(d < G, -k * np.sin(np.pi * d / G), v * (d - G) - .5 * g * (d - G) ** 2)
    air = lambda t: np.maximum(y(t), 0) / (v * v / 2 / g); dip = lambda t: np.maximum(-y(t), 0) / k; e = lambda t: air(np.asarray(t) - .035); s = wave(T, 1, .05)
    c.k('pel', (0., 0, 0)); c.add('pel', lambda t: np.stack([.012 * s(t), y(t) - .035, .006 * dip(t)], -1)); drive(c, 'pelr', (3, 0, 0), ((6, 0, 0), dip), ((0, 5, 1), s)); drive(c, 'chest', (3, 0, 0), ((7, 0, 0), lambda t: dip(np.asarray(t) - .03)), ((-5, 0, 0), e), ((0, 6, -4), s)); drive(c, 'head', (-3, 0, 0), ((9, 0, 0), lambda t: dip(np.asarray(t) - .05)), ((-6, 0, 0), e), ((0, 5, 2), wave(T, 1, .2)))
    drive(c, 'rh', (-.215, .480, .300), ((.01, .080, .02), e), ((0, -.07, -.02), lambda t: dip(np.asarray(t) - .04))); c.k('rhf', (.06, .90, .42)); c.k('rhp', (.45, -.20, .80)); c.k('rhe', (-.70, -.70, .0)); c.k('rhs', 25.0); c.k('shr', (9, 3))
    c.frame['lh'] = 'chest'; drive(c, 'lh', (.300, -.330, .165), ((.05, .115, .02), lambda t: e(np.asarray(t) - .03)), ((0, -.03, 0), dip)); c.k('lhf', (.15, -.35, .93)); c.k('lhp', (-.85, -.45, -.10)); c.k('lhe', (.65, -.60, -.45))
    for f, sg, o in (('lf', 1, .0), ('rf', -1, .012)):
        c.k(f, (0., 0, 0, 0, 0, 0)); c.add(f, lambda t, sg=sg, o=o: np.stack([sg * .108 + 0 * t, np.maximum(y(np.asarray(t) - o), 0) * .92, -.015 + .015 * sg + 0 * t, 13 + 4 * (sg < 0) + 0 * t, 4 + 32 * air(np.asarray(t) - o) ** .6 + 16 * np.maximum(0, np.sin(TAU * (np.mod(t + .05 - o, BEAT) / G - .5) / 2)) * (np.mod(t + .05 - o, BEAT) < G), 0 * t], -1)); c.k(f + 'k', 6.0)
    c.meta['hop'] = round(float(v * v / 2 / g), 3); return c
@clip
def sway():
    """singing: the weight goes from one foot to the other, both arms loosely up"""
    c = beat('sway', 4); T = c.T; s = wave(T, 1, .25); q = wave(T, 1, .17); r = wave(T, 1, .11); b = wave(T, 2, .25)
    drive(c, 'pel', (0, -.030, 0), ((.070, 0, 0), s), ((0, .010, 0), b)); drive(c, 'pelr', (0, 0, 0), ((0, 4, -4.5), s)); drive(c, 'chest', (-3, 0, 0), ((0, 5, 9.0), q), ((1.5, 0, 0), b)); drive(c, 'head', (-6, 0, 0), ((0, 4, 6), r), ((2, 0, 0), wave(T, 2, .1)))
    for h, sg, ph in (('lh', 1, .15), ('rh', -1, .09)):
        w = wave(T, 1, ph); drive(c, h, (sg * .215, .545, .245), ((.120, -.016 * sg, .0), w), ((0, .022, 0), wave(T, 2, ph))); drive(c, h + 'f', (sg * .02, .94, .34), ((.42, 0, 0), w)); drive(c, h + 'p', (-sg * .55, -.10, .80)); c.k(h + 'e', (sg * .72, -.62, .0)); c.k(h + 's', 25.0)
    c.k('lf', (.125, 0, .01, 14, 0, 0)); c.k('rf', (-.155, 0, .01, 22, 0, 0)); c.add('lf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (9 * np.maximum(0, -s(t)))[:, None]); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (11 * np.maximum(0, s(t)))[:, None]); return c
@clip
def phone_light():
    """right arm straight up with the lamp of the phone, slowly swaying"""
    c = beat('phone_light', 4); T = c.T; s = wave(T, 1, .25); q = wave(T, 1, .18); r = wave(T, 1, .12); c.grip.add('rh')
    drive(c, 'pel', (0, -.014, 0), ((.040, 0, 0), s), ((0, .005, 0), wave(T, 2, .25))); drive(c, 'pelr', (0, 0, 0), ((0, 3, -2.4), s)); drive(c, 'chest', (-3, 3, -6), ((0, 3, 4.5), q)); drive(c, 'head', (-9, 0, -2), ((0, 3, 4), r))
    drive(c, 'rh', (-.165, .665, .060), ((.125, -.012, 0), r)); drive(c, 'rha', (1, .10, 0), ((0, -.22, 0), wave(T, 1, .10))); c.k('rhp', (0, -.10, 1)); c.k('rhe', (-.90, -.35, -.05)); c.k('shr', (16, 3))
    hanging(c, 'lh', .8); c.k('lf', (.105, 0, .0, 11, 0, 0)); c.k('rf', (-.150, 0, .02, 23, 0, 0)); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (6 * np.maximum(0, s(t)))[:, None]); return prop(c, 'phone', 'handR', fwd=(0, 0, -1), light=[0, 0, -1])
@clip
def flag_big():
    """a big flag on a pole of 2.5 - 3 m: right hand low, left hand high, sweeping wide from the left (t = 0) to the right, hips and shoulders lead the pole"""
    c = beat('flag_big', 4); T = c.T; G = .40; lead = wave(T, 1, .33); s = wave(T, 1, .25); axis = lambda t: tilt_axis(2 + 43 * s(t), 15 + 11 * wave(T, 2, .18)(t)); base = lambda t: np.stack([.005 + .075 * wave(T, 1, .29)(t), 1.055 + .030 * wave(T, 2, .25)(t), .335 + .025 * wave(T, 2, .1)(t)], -1)
    held_pole(c, base, axis, {'rh': 0.0, 'lh': G}); c.frame['rhe'] = c.frame['lhe'] = 'chest'; c.k('rhp', (.60, .10, .75)); c.k('lhp', (-.70, 0, .70)); c.k('rhe', (-.80, -.55, -.25)); c.k('lhe', (.85, -.50, .10)); c.k('rhs', 30.0); c.k('lhs', 35.0)
    drive(c, 'pel', (0, -.075, .0), ((.070, 0, 0), lead), ((0, .014, 0), wave(T, 2, .30))); drive(c, 'pelr', (3, 0, 0), ((0, 15, -2.5), lead)); drive(c, 'chest', (2, 0, 0), ((0, 15, 4.0), wave(T, 1, .28)), ((2.5, 0, 0), wave(T, 2, .1))); drive(c, 'head', (-9, 0, 0), ((0, 16, 3), wave(T, 1, .24))); c.k('headref', 1.0); drive(c, 'shl', (4, 6), ((3, -6), s))
    c.k('lf', (.185, 0, .05, 18, 0, 0)); c.k('rf', (-.200, 0, -.04, 28, 0, 0)); c.add('lf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (13 * np.maximum(0, -lead(t)))[:, None]); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (15 * np.maximum(0, lead(t)))[:, None]); c.props = None; del c.props; return prop(c, 'pole', 'handR', length=2.6)
@clip
def flag_small():
    """a little hand flag beside the head, one way and back per beat"""
    c = beat('flag_small'); T = c.T; w = wave(T, 2, .25); q = wave(T, 2, .20); s = wave(T, 1, .15); c.grip.add('rh'); drive(c, 'rh', (-.275, .275, .170), ((.095, -.020, 0), q), ((0, .020, 0), s)); drive(c, 'rha', (-.05, 1, .10), ((.52, -.05, .05), w)); c.k('rhp', (.55, 0, .85)); c.k('rhauto', 1.0); c.k('rhe', (-.80, -.62, .05)); c.k('rhs', 25.0); c.k('shr', (6, 2))
    c.frame['lh'] = 'chest'; c.k('lh', (.225, -.330, .235)); c.osc('lh', (.012, .022, .012), 2, .1); c.k('lhf', (-.35, -.05, .93)); c.k('lhp', (-.80, -.50, .0)); c.k('lhe', (.65, -.70, -.35))
    drive(c, 'pel', (0, -.026, 0), ((0, .014, 0), wave(T, 2, .30)), ((.026, 0, 0), s)); drive(c, 'pelr', (1, 0, 0), ((0, 4, -2), s)); drive(c, 'chest', (0, 2, -2), ((1.8, 0, 0), wave(T, 2, .1)), ((0, 5, 3), s)); drive(c, 'head', (-3, -4, 0), ((3, 0, 0), wave(T, 2, .05)), ((0, 5, 3), wave(T, 1, .25))); c.k('lf', (.110, 0, .02, 12, 0, 0)); drive(c, 'rf', (-.150, 0, .01, 24, 0, 0), ((0, 0, 0, 0, 6, 0), wave(T, 2, .3)), (0, 0, 0, 0, 6, 0)); return prop(c, 'flag', 'handR', length=.55, below=.06)
@clip
def sign_pump():
    """a sign on a stick is pushed up on the first beat and a little on the second"""
    c = beat('sign_pump'); T = c.T; up = lambda t: np.maximum(bump(T, 0, .18, .08, .34)(t), .42 * bump(T, .48, .16, .05, .22)(t)); la = lambda t: up(np.asarray(t) - .035); s = wave(T, 1, .1)
    base = lambda t: np.stack([-.01 + .012 * s(t), 1.035 + .235 * up(t), .325 + .01 * up(t)], -1); axis = lambda t: tilt_axis(4 * wave(T, 1, .05)(t), 6 - 5 * up(t)); held_pole(c, base, axis, {'lh': 0.0, 'rh': .33}); del c.props; c.k('lhp', (-.75, -.1, .65)); c.k('rhp', (.80, 0, .60)); c.k('lhe', (.62, -.75, -.25)); c.k('rhe', (-.75, -.60, -.15)); c.k('lhs', 25.0); c.k('rhs', 25.0)
    drive(c, 'pel', (0, -.045, 0), ((0, .038, .008), up), ((.016, 0, 0), s)); drive(c, 'pelr', (2, 0, 0), ((-3, 0, 0), up), ((0, 3, -1.5), s)); drive(c, 'chest', (3, 0, 0), ((-8, 0, 0), la), ((0, 3, 2), s)); drive(c, 'head', (-2, 0, 0), ((-8, 0, 0), la), ((0, 6, 1), s)); drive(c, 'shl', (0, 2), ((6, 3), up)); drive(c, 'shr', (0, 2), ((9, 3), up))
    c.k('lf', (.110, 0, .03, 11, 0, 0)); drive(c, 'rf', (-.150, 0, -.02, 24, 0, 0), ((0, 0, 0, 0, 14, 0), la)); return prop(c, 'pole', 'handR')

# ================================================================ music and noise
SKIN = DRUM - [0, .875, 0]                          # middle of the drum skin seen from the pelvis joint: the drum hangs on the hips
def _drum(c, T, hits_r, hits_l, up=.27):
    """two sticks on a drum at the belly; hits = [(time, height of the swing before it)], the tips touch the skin exactly at these times"""
    def height(hits, period):
        def f(t):
            t = np.asarray(t, float); y = np.full(len(t), 9.0); ts = [h for h, _ in hits]; n = len(ts)
            for i, (h, a) in enumerate(hits):
                nx, an = hits[(i + 1) % n]; gap = np.mod(nx - h, period) or period; d = np.mod(t - h, period); k = d < gap - 1e-9; r = np.maximum(gap - d, 0); y = np.where(k, an * np.minimum(smooth(d / (gap * .52)), 1 - (1 - np.minimum(r / (gap * .36), 1)) ** 1.7), y)
            return y
        return f
    for h, sg, hits in (('rh', -1, hits_r), ('lh', 1, hits_l)):
        f = height(hits, T); c.grip.add(h); c.frame[h] = 'pelvis'; L = .30; A0, A1 = unit(np.array([-sg * .42, -.30, .86])), unit(np.array([sg * .06, .97, .02])); tip = SKIN + [sg * .055, .012, .025]
        ax = lambda t, f=f, A0=A0, A1=A1: unit(A0 + (A1 - A0) * np.minimum(f(t), 1.15)[:, None] ** .8)
        def pos(t, f=f, ax=ax, A0=A0, tip=tip, sg=sg): y = f(t)[:, None]; return tip - A0 * L + y * np.array([sg * .050, up, .060]) - (ax(t) - A0) * .03
        c.k(h, (0., 0, 0)); c.add(h, pos); c.k(h + 'a', (0., 0, 0)); c.add(h + 'a', ax); c.k(h + 'p', (-sg * .75, -.60, .10)); c.k(h + 'auto', .6); c.k(h + 's', 20.0); c.frame[h + 'e'] = 'chest'; c.k(h + 'e', (sg * .62, -.62, -.50))
        c.extra.append(dict(kind='drumstick', bone='hand' + h[0].upper(), length=L))
    c.meta['drum'] = dict(skin_centre=DRUM.tolist(), radius=.20); c.meta['hits'] = sorted(round(t, 3) for t, _ in hits_r + hits_l); return prop(c, 'drum', 'pelvis', local=SKIN)
@clip
def drum_march():
    """drum on a strap at the belly, right and left stick in turn every 0.24 s, accents on the first beat"""
    c = beat('drum_march', 4); T = c.T; _drum(c, T, [(0, 1.25), (.48, .85), (.96, 1.05), (1.44, .85)], [(.24, .80), (.72, .95), (1.20, .80), (1.68, 1.0)]); b = wave(T, 4, .25); s = wave(T, 2, .25); one = bump(T, .02, .16, .03, .40)
    drive(c, 'pel', (0, -.030, .0), ((0, -.012, 0), b), ((.020, 0, 0), wave(T, 1, .1)), ((0, -.012, .008), one)); drive(c, 'pelr', (1, 0, 0), ((0, 2.5, -1.2), wave(T, 1, .1))); drive(c, 'chest', (0, 0, 0), ((3.0, 0, 0), wave(T, 4, .20)), ((0, 7, 3.5), wave(T, 4, .75)), ((7, 0, 0), one), ((0, 4, 3), wave(T, 1, .15)))
    drive(c, 'head', (-2, 0, 0), ((6.0, 0, 0), wave(T, 4, .17)), ((0, 9, 2.5), wave(T, 1, .3)), ((5, 0, 0), one)); drive(c, 'shr', (2, 0), ((6, 0), wave(T, 4, .75))); drive(c, 'shl', (2, 0), ((6, 0), wave(T, 4, .25))); c.k('lf', (.135, 0, .03, 14, 0, 0)); c.k('rf', (-.155, 0, .01, 22, 0, 0)); return c
@clip
def drum_march_walk():
    """the same while marching: one step on every beat, the left foot lands at t = 0"""
    c = beat('drum_march_walk', 2); T = c.T; c.gait = dict(src='walk_neutral_01', cycle=T, speed=.92, start=-.02, swing=0, bob=1.25, wide=.012); _drum(c, T, [(0, 1.15), (.48, .90)], [(.24, .85), (.72, .95)]); c.meta['strike'] = [0, .5]
    drive(c, 'chest', (0, 0, 0), ((2.6, 0, 0), wave(T, 2, .20)), ((0, 6, 3), wave(T, 2, .75)), ((0, 4, 0), wave(T, 1, .2))); drive(c, 'head', (-2, 0, 0), ((5, 0, 0), wave(T, 2, .17)), ((0, 5, 2), wave(T, 1, .1))); return c
@clip
def horn_blow():
    """long plastic horn: a breath, then a long blow leaning back, horn swinging a little"""
    T = 3.0; c = Clip('horn_blow', T, 25, True, frame={'rh': 'head', 'lh': 'head', 'rhe': 'chest', 'lhe': 'chest'}); c.k('headref', .55); b = lambda t: smooth(t, .42, .72) * (1 - smooth(t, 2.45, 2.80)); sh = lambda t: b(t) * np.sin(TAU * 6 * t); sw = lambda t: b(t) * np.sin(TAU * (t - .5) / 1.95)
    M = MOUTH + [0, -.055, .012]; A = unit(np.array([.02, .10, 1.]))                       # mouthpiece and direction of the horn in the frame of the head
    for h, d, sg in (('rh', .165, -1), ('lh', .350, 1)):
        c.grip.add(h); drive(c, h, tuple(M + A * d), ((0, .003, 0), sh)); c.k(h + 'a', tuple(-A)); c.k(h + 'p', (-sg * .92, .30, 0)); c.k(h + 'auto', 1.0); c.k(h + 's', 25.0); c.k(h + 'e', (sg * .62, -.78, .05))
    drive(c, 'pel', (0, -.020, .0), ((0, .012, .045), b), ((.018, 0, 0), sw)); drive(c, 'pelr', (3, 0, 0), ((-7, 0, 0), b), ((0, 6, -1.5), sw)); drive(c, 'chest', (6, 0, 0), ((-20, 0, 0), b), ((.5, 0, 0), sh), ((0, 9, 3), sw)); drive(c, 'head', (2, 0, 0), ((-17, 0, 0), b), ((0, 5, 2), sw)); drive(c, 'shr', (2, 0), ((5, 2), b)); drive(c, 'shl', (2, 0), ((6, 3), b))
    c.k('lf', (.130, 0, .10, 12, 0, 0)); c.k('rf', (-.150, 0, -.06, 26, 0, 0)); c.meta['sound'] = [.50, 2.60]; return prop(c, 'horn', 'handR', mouth=.165, bell=-.48)
@clip
def whistle():
    """two whistles on the fingers: right hand at the lips, elbow out, the left arm swings with it"""
    T = 2.4; c = Clip('whistle', T, 25, True, frame={'rh': 'head', 'rhe': 'chest', 'lh': 'chest'}); a, b2 = [(lambda t, u=u, v=v: smooth(t, u, u + .14) * (1 - smooth(t, v, v + .22))) for u, v in ((.26, .74), (1.12, 1.92))]; b = lambda t: a(t) + b2(t); sh = lambda t: b(t) * np.sin(TAU * 7.5 * t)
    drive(c, 'rh', (-.082, .012, .170), ((.004, .002, -.006), b)); c.k('rhf', (.92, .28, -.18)); c.k('rhp', (.20, -.30, -.93)); drive(c, 'rhe', (-.92, -.30, .20), ((0, .22, 0), b)); drive(c, 'shr', (4, 2), ((7, 2), b))
    drive(c, 'lh', (.300, -.42, .15), ((.05, .10, .06), b)); c.k('lhf', (.05, -.45, .90)); c.k('lhp', (-.95, -.2, -.1)); c.k('lhe', (.65, -.65, -.4))
    drive(c, 'pel', (0, -.020, -.010), ((0, -.018, .035), b)); drive(c, 'pelr', (0, 0, 0), ((2, 6, 0), b)); drive(c, 'chest', (-5, -3, 0), ((12, 8, -2), b), ((.5, 0, 0), sh)); drive(c, 'head', (-6, 0, 0), ((3, -4, 0), b), ((.7, 0, 0), sh)); c.k('lf', (.120, 0, .10, 12, 0, 0)); drive(c, 'rf', (-.145, 0, -.07, 26, 0, 0), ((0, 0, 0, 0, 12, 0), b)); c.meta['sound'] = [[.28, .84], [1.16, 2.04]]; return c
@clip
def boo():
    """thumb down in the outstretched right hand, left hand cupped at the mouth"""
    c = beat('boo', 4, frame={'lh': 'head', 'lhe': 'chest'}); T = c.T; d = lambda t: np.maximum(bump(T, .10, .16, .06, .30)(t), .85 * bump(T, 1.00, .16, .06, .30)(t)); s = wave(T, 1, .1); v = lambda t: .5 - .5 * np.cos(TAU * 2 * (np.asarray(t) - .02) / T); sh = lambda t: np.sin(TAU * 8 * t)
    drive(c, 'rh', (-.300, .165, .480), ((.020, -.190, .025), d), ((.02, 0, .01), s)); drive(c, 'rhf', (.0, .22, .98), ((0, -.30, 0), d)); c.k('rhp', (-.98, .0, .05)); c.k('rhe', (-.80, -.55, -.25)); c.k('rhs', 30.0); drive(c, 'shr', (5, 5), ((-5, 2), d))
    c.k('lh', (.105, -.050, .080)); c.k('lhf', (-.16, .52, .84)); c.k('lhp', (-1, .05, .10)); c.k('lhe', (.50, -.86, .05)); c.k('lhs', 20.0)
    drive(c, 'pel', (0, -.026, .015), ((0, -.014, .012), d), ((.018, 0, 0), s)); drive(c, 'pelr', (2, 6, 0), ((0, 5, -1.5), s)); drive(c, 'chest', (6, 6, -2), ((5, 4, 0), d), ((0, 4, 2), s)); drive(c, 'head', (-3, -4, 4), ((-4, 0, 0), v), ((.6, 0, 0), sh), ((0, 5, 1.5), s)); c.k('lf', (.120, 0, .0, 14, 0, 0)); c.k('rf', (-.150, 0, .10, 18, 0, 0)); return c
@clip
def mega_chant():
    """leading a chant: megaphone in the right hand, the left fist beats 1, 2, 3 and opens towards the crowd on 4"""
    c = beat('mega_chant', 4, frame={'rh': 'head', 'rhe': 'chest'}); T = c.T; f = lambda t: np.maximum(np.maximum(bump(T, 0, .17, .05, .24)(t), .72 * bump(T, .48, .17, .04, .24)(t)), .86 * bump(T, .96, .17, .06, .22)(t)); o = bump(T, 1.46, .20, .10, .22); s = wave(T, 1, .1); b = wave(T, 4, .25)
    c.grip.add('rh'); c.k('rh', (-.008, -.075, .245)); c.k('rha', (0, 1, .10)); c.k('rhp', (.9, 0, -.35)); c.k('rhauto', .8); c.k('rhe', (-.85, -.5, -.15))
    drive(c, 'lh', (.225, -.070, .295), ((-.010, .610, .035), f), ((.205, .185, .075), o)); drive(c, 'lhf', (-.06, .90, .42), ((0, .06, -.06), f), ((.36, -.55, .55), o)); drive(c, 'lhp', (-.60, -.05, .60), ((-.1, 0, .2), f), ((.45, 1.05, -.45), o)); drive(c, 'lhe', (.46, -.88, -.10), ((.20, .25, .05), f), ((.30, .30, .10), o)); c.k('lhs', 30.0); drive(c, 'shl', (0, 0), ((9, 3), f), ((3, 4), o))
    drive(c, 'pel', (0, -.032, .01), ((0, .016, 0), b), ((.024, 0, 0), s), ((.020, 0, .020), o)); drive(c, 'pelr', (2, 0, 0), ((0, 4, -2), s), ((0, 8, 0), o)); drive(c, 'chest', (6, -5, 0), ((-7, 5, -2), f), ((0, 9, 3), o), ((1.2, 0, 0), wave(T, 4, .1))); drive(c, 'head', (-3, 4, 0), ((2.5, 0, 0), wave(T, 4, .1)), ((0, 9, 1.5), wave(T, 1, .72)))
    c.k('lf', (.130, 0, .06, 14, 0, 0)); c.k('rf', (-.155, 0, -.03, 24, 0, 0)); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (12 * f(t))[:, None]); return prop(c, 'megaphone', 'handR')
@clip
def bang_pot():
    """a spoon on the bottom of a pot, one hit on every beat, the pot jumps a little"""
    c = beat('bang_pot'); T = c.T; near = bump(BEAT, 0, .13, .0, .21); k = bump(BEAT, .02, .05, .02, .20); s = wave(T, 1, .1); c.grip.update(('lh', 'rh')); n = unit(np.array([-.72, .38, .20])); C = np.array([.045, -.030, .400]); P = np.array([.195, -.130, .330])
    # pot: left hand on the long handle, the bottom looks to the own right and up; the spoon meets the middle of the bottom
    drive(c, 'lh', tuple(P), ((.018, -.022, 0), k), ((0, .014, 0), s)); c.k('lha', tuple(unit(C - P))); c.k('lhp', (-.35, .35, -.85)); c.k('lhauto', .9); c.k('lhe', (.75, -.70, -.05)); c.k('lhs', 25.0)
    L = .25; A0, A1 = unit(np.array([.62, .30, .50])), unit(np.array([.05, 1.0, -.05])); ax = lambda t: unit(A1 + (A0 - A1) * near(t)[:, None]); hit = C + n * .035
    c.k('rh', (0., 0, 0)); c.add('rh', lambda t: hit - A0 * L + (1 - near(t))[:, None] * np.array([-.115, .055, -.030]) + s(t)[:, None] * [0, .010, 0]); c.k('rha', (0., 0, 0)); c.add('rha', ax); c.k('rhp', (.50, -.10, .60)); c.k('rhauto', .8); c.k('rhe', (-.80, -.60, -.10)); c.k('rhs', 25.0)
    drive(c, 'pel', (0, -.030, 0), ((0, -.014, 0), bump(BEAT, .03, .14, .02, .26)), ((.024, 0, 0), s)); drive(c, 'pelr', (1, 0, 0), ((0, 4, -2), s)); drive(c, 'chest', (0, 0, 0), ((4, 3, 0), near), ((0, 4, 3), s)); drive(c, 'head', (-3, 0, 0), ((6, 0, 0), bump(BEAT, .03, .14, .02, .26)), ((0, 6, 3), wave(T, 1, .2)))
    c.k('lf', (.120, 0, .03, 14, 0, 0)); drive(c, 'rf', (-.150, 0, .0, 24, 0, 0), ((0, 0, 0, 0, 10, 0), bump(BEAT, .03, .14, .02, .26))); c.meta['hits'] = [0, .48]; c.extra = [dict(kind='spoon', bone='handR', length=.27)]
    return prop(c, 'pot', 'handL', fwd=tuple(-n), base=[0, .150, 0], open=[0, 0, 1], radius=.105, depth=.11)

# ================================================================ on the stage
LECTERN = dict(top=1.09, near=.27, far=.62, width=.56, mic=[.0, 1.43, .40])            # the reader stands at the origin; desk slopes a little towards him
def lectern(c, foot=0.0):
    f, n, t, w = LECTERN['far'], LECTERN['near'], LECTERN['top'], LECTERN['width'] / 2; m = LECTERN['mic']; c.meta['lectern'] = dict(LECTERN)
    c.props = lambda im, cam, s, rig, rot, pos, off, tt: (im.box(cam, np.array([-w, 0, n + .10]), np.array([w, t - .03, f]), (120, 90, 65)), im.box(cam, np.array([-w, t - .03, n]), np.array([w, t, f + .02]), (150, 115, 80)), im.rod(cam, np.array([.1, t, f - .05]), np.array([m[0], m[1], m[2] + .03]), .008, (40, 40, 40)), im.rod(cam, np.array([m[0], m[1], m[2] + .03]), np.array(m), .018, (30, 30, 30))); return c
def rest_on_desk(c, h):
    sg = 1 if h == 'lh' else -1; c.frame[h] = 'world'; c.k(h, (sg * .205, LECTERN['top'] + .048, .335)); c.k(h + 'f', (-sg * .18, -.10, 1)); c.k(h + 'p', (0, -1, -.05)); c.k(h + 'e', (sg * .75, -.55, -.35)); return c
@clip
def speech_calm():
    """at the lectern: the left hand lies on the desk, the right hand explains, the look goes over the crowd"""
    T = 6.72; c = Clip('speech_calm', T, 20, True, frame={'rh': 'chest'}); lectern(c); rest_on_desk(c, 'lh'); c.k('headref', .9)
    c.k('rh', (0, (-.205, -.190, .330)), (.55, (-.215, -.115, .385)), (.95, (-.200, -.190, .375)), (1.35, (-.225, -.105, .390)), (1.75, (-.205, -.185, .370)), (2.30, (-.345, -.120, .330)), (2.85, (-.360, -.135, .320)), (3.40, (-.190, -.150, .360)), (3.85, (-.130, -.095, .400)), (4.25, (-.140, -.135, .390)), (4.75, (-.260, -.070, .370)), (5.30, (-.300, -.110, .350)), (6.10, (-.215, -.200, .325)), (T, (-.205, -.190, .330)))
    c.k('rhf', (0, (.10, .15, 1)), (.55, (.05, .50, .86)), (.95, (.10, .10, 1)), (1.35, (.05, .50, .86)), (1.75, (.10, .10, 1)), (2.30, (-.45, .25, .86)), (2.85, (-.50, .20, .84)), (3.40, (.20, .45, .86)), (3.85, (.25, .60, .76)), (4.25, (.20, .35, .90)), (4.75, (-.20, .55, .80)), (5.30, (-.30, .35, .88)), (6.10, (.05, .10, 1)), (T, (.10, .15, 1)))
    c.k('rhp', (0, (.90, .40, 0)), (.95, (.92, .30, 0)), (1.75, (.88, .45, 0)), (2.30, (.35, .92, -.10)), (2.85, (.30, .94, -.05)), (3.40, (.85, .20, -.45)), (3.85, (.85, -.10, -.50)), (4.25, (.88, .15, -.40)), (4.75, (.45, .85, -.25)), (5.30, (.35, .92, -.15)), (6.10, (.88, .45, 0)), (T, (.90, .40, 0))); c.k('rhe', (-.55, -.82, -.12))
    c.k('pel', (0, -.012, .035)); c.osc('pel', (.016, 0, 0), 1, .2); c.k('pelr', (3, 0, 0)); c.k('chest', (0, (6, -3, 0)), (.95, (8, -1, 0)), (1.75, (8, 1, 1)), (2.6, (4, -9, -2)), (3.85, (9, 4, 1)), (4.9, (5, -6, -1)), (T, (6, -3, 0)))
    c.k('head', (0, (2, 4, 0)), (.55, (6, 5, 0)), (.75, (1, 6, 0)), (1.35, (7, 4, 0)), (1.6, (2, 2, 0)), (2.3, (-1, -20, -2)), (3.0, (2, -22, -2)), (3.7, (6, -2, 0)), (4.2, (8, 2, 1)), (4.8, (0, 22, 2)), (5.7, (2, 20, 2)), (6.3, (4, 6, 0)), (T, (2, 4, 0))); breathe(c, 2, .8); life(c, .5, 51); c.k('lf', (.115, 0, .0, 12, 0, 0)); c.k('rf', (-.145, 0, -.03, 22, 0, 0)); return c
@clip
def speech_fire():
    """leaning into the microphone: finger, fist, looks to the left and to the right"""
    T = 5.76; c = Clip('speech_fire', T, 25, True, frame={'rh': 'up'}); lectern(c); rest_on_desk(c, 'lh'); c.k('headref', .9); c.k('rhs', 30.0)
    up, dn = (-.235, .300, .270), (-.215, .040, .440); fist, down = (.05, .95, .15), (.05, .30, .95)
    c.k('rh', (0, dn), (.22, up), (.40, dn), (.70, (-.250, .310, .260)), (.88, (-.215, .030, .445)), (1.25, (-.260, .370, .230)), (1.95, (-.270, .390, .215)), (2.20, (-.225, .060, .430)), (2.55, (-.300, .150, .440)), (3.05, (-.330, .160, .450)), (3.35, (-.255, .310, .265)), (3.53, (-.215, .035, .440)), (3.85, (-.250, .320, .260)), (4.02, (-.210, .025, .445)), (4.45, (-.420, .150, .330)), (5.05, (-.430, .165, .320)), (5.45, (-.235, .260, .300)), (T, dn))
    c.k('rhf', (0, down), (.22, fist), (.40, down), (.70, fist), (.88, down), (1.25, (.0, 1, .05)), (1.95, (.0, 1, .0)), (2.20, down), (2.55, (.05, .28, .96)), (3.05, (-.05, .26, .96)), (3.35, fist), (3.53, down), (3.85, fist), (4.02, down), (4.45, (-.55, .50, .66)), (5.05, (-.60, .50, .62)), (5.45, fist), (T, down))
    c.k('rhp', (0, (.92, -.35, .10)), (.40, (.92, -.35, .10)), (1.25, (.55, .0, .83)), (1.95, (.55, .0, .83)), (2.55, (.60, -.80, .20)), (3.05, (.60, -.80, .20)), (3.53, (.92, -.35, .10)), (4.45, (.60, .75, .20)), (5.05, (.60, .75, .20)), (T, (.92, -.35, .10))); c.k('rhe', (-.78, -.62, -.05))
    ht = [(0, 1.), (.22, 0.), (.40, 1.), (.70, 0.), (.88, 1.), (1.25, .1), (1.95, .0), (2.20, .9), (2.55, .6), (3.05, .6), (3.35, 0.), (3.53, 1.), (3.85, 0.), (4.02, 1.), (4.45, .3), (5.05, .2), (5.45, 0.), (T, 1.)]; import pose as PS
    k = lambda t: PS.pchip([a for a, _ in ht], [np.array([b]) for _, b in ht], t, T)[:, 0]; kl = lambda t: k(np.mod(np.asarray(t) - .04, T))
    c.k('pel', (0., 0, 0)); drive(c, 'pel', (0, -.030, .050), ((0, -.018, .022), k)); c.osc('pel', (.020, 0, 0), 1, .1); drive(c, 'pelr', (8, 2, 0), ((4, 5, 0), k)); drive(c, 'chest', (8, -4, 0), ((11, 9, -4), k)); c.osc('chest', (0, 8, 2), 1, .05); drive(c, 'shr', (4, 0), ((4, 4), k))
    c.k('head', (0, (4, 6, 0)), (.55, (0, 12, 1)), (.95, (6, 14, 1)), (1.4, (-8, 4, 0)), (1.95, (-6, -10, -1)), (2.6, (3, -26, -3)), (3.1, (3, -30, -3)), (3.6, (5, -12, 0)), (4.1, (6, 4, 0)), (4.6, (-2, 28, 3)), (5.1, (0, 30, 3)), (T, (4, 6, 0))); c.add('head', lambda t: np.stack([6 * kl(t) + .7 * np.sin(TAU * 7 * t), 0 * t, 0 * t], -1)); c.k('lf', (.125, 0, .08, 12, 0, 0)); drive(c, 'rf', (-.150, 0, -.12, 22, 16, 0), ((0, 0, 0, 0, 16, 0), k)); return c
@clip
def speech_wave():
    """one step back from the lectern, both arms up to the crowd, waving, then back to the microphone"""
    T = 5.76; c = Clip('speech_wave', T, 25, True, frame={'lh': 'up', 'rh': 'up'}); lectern(c); c.k('headref', .9); D = np.array([.205, LECTERN['top'] + .048 - SH, .335]); o = lambda t: smooth(t, .62, 1.30) * (1 - smooth(t, 4.20, 4.85)); w = lambda t: o(t) * np.sin(TAU * (t - 1.2) / .72)
    for h, sg, d in (('lh', 1, 0.), ('rh', -1, .05)):
        O = lambda t, d=d: o(np.asarray(t) - d); drive(c, h, tuple(D * [sg, 1, 1] + [0, .02, -.02]), ((sg * .165, .775, -.300), O), ((.055, -.012 * sg, 0), w)); drive(c, h + 'f', (-sg * .18, -.10, 1), ((sg * .36, 1.05, -.86), O), ((.20, 0, 0), w)); drive(c, h + 'p', (0, -1, -.05), ((-sg * .10, .95, 1.0), O)); drive(c, h + 'e', (sg * .75, -.55, -.35), ((sg * .10, .0, .30), O)); c.k(h + 's', 25.0); drive(c, 'sh' + h[0], (0, 0), ((10, 0), O))
    c.k('pel', (0, (0, -.018, .040)), (.45, (-.020, -.030, .020)), (.80, (.035, -.030, -.10)), (1.15, (-.030, -.030, -.24)), (1.50, (0, -.016, -.30)), (4.05, (0, -.016, -.30)), (4.45, (.035, -.030, -.24)), (4.85, (-.030, -.030, -.10)), (5.25, (.010, -.026, .02)), (T, (0, -.018, .040))); c.osc('pel', (.014, .006, 0), 4, .1)
    c.k('lf', (0, (.115, 0, .0, 12, 0, 0)), (.55, (.115, 0, .0, 12, 14, 0)), (.75, (.120, .05, -.15, 12, 20, 0)), (.95, (.125, 0, -.30, 14, 0, 0)), (4.35, (.125, 0, -.30, 14, 0, 0)), (4.60, (.125, 0, -.30, 14, 22, 0)), (4.80, (.120, .05, -.14, 13, 8, 0)), (5.02, (.115, 0, .0, 12, 0, 0)), (T, (.115, 0, .0, 12, 0, 0)))
    c.k('rf', (0, (-.145, 0, -.03, 22, 0, 0)), (.92, (-.145, 0, -.03, 22, 10, 0)), (1.12, (-.150, .05, -.19, 23, 18, 0)), (1.34, (-.160, 0, -.35, 24, 0, 0)), (3.95, (-.160, 0, -.35, 24, 0, 0)), (4.18, (-.150, .05, -.18, 23, 4, 0)), (4.40, (-.145, 0, -.03, 22, 0, 0)), (T, (-.145, 0, -.03, 22, 0, 0)))
    drive(c, 'pelr', (4, 0, 0), ((-7, 0, 0), o)); drive(c, 'chest', (6, 0, 0), ((-15, 0, 0), o)); c.add('chest', lambda t: np.stack([0 * t, 9 * o(t) * np.sin(TAU * (t - 1.3) / 2.9), 2.5 * w(np.asarray(t) - .05)], -1)); drive(c, 'head', (4, 0, 0), ((-13, 0, 0), o)); c.add('head', lambda t: np.stack([0 * t, 26 * o(t) * np.sin(TAU * (t - 1.3) / 2.9), 0 * t], -1)); breathe(c, 3, .8); return c
@clip
def host_hype():
    """host with a hand microphone: two steps to the own left, asks for noise, listens with a hand at the ear, two steps back"""
    T = 5.76; c = Clip('host_hype', T, 25, True, frame={'rh': 'head', 'rhe': 'chest', 'lh': 'up'}); c.grip.add('rh'); c.k('rh', (-.022, -.090, .185)); c.k('rha', (.06, .80, -.42)); c.k('rhp', (.80, .10, -.45)); c.k('rhauto', .8); c.k('rhe', (-.62, -.80, -.05)); c.k('headref', .9)
    pump = lambda t: smooth(t, .10, .35) * (1 - smooth(t, 2.35, 2.65)); lift = lambda t: np.maximum(0, np.sin(np.pi * np.mod(np.asarray(t) - .02, .48) / .48)) ** 1.3
    c.k('lh', (0, (.340, -.040, .300)), (.36, (.375, .020, .285)), (2.40, (.385, .030, .270)), (2.95, (.215, .165, .060)), (4.10, (.215, .170, .055)), (4.50, (.300, .330, .230)), (5.05, (.300, .420, .180)), (5.45, (.360, .140, .280)), (T, (.340, -.040, .300))); c.add('lh', lambda t: (pump(t) * lift(t))[:, None] * [.01, .235, -.03])
    c.k('lhf', (0, (.28, .20, .94)), (2.40, (.30, .30, .90)), (2.95, (-.30, .95, -.05)), (4.10, (-.30, .95, -.05)), (4.50, (.05, .95, .30)), (5.05, (.05, 1, .10)), (T, (.28, .20, .94))); c.k('lhp', (0, (-.25, .96, -.10)), (2.40, (-.25, .96, -.10)), (2.95, (.0, .15, 1)), (4.10, (.0, .15, 1)), (4.50, (-.60, 0, .80)), (5.05, (-.60, 0, .80)), (T, (-.25, .96, -.10))); c.k('lhe', (.78, -.60, -.10)); c.k('lhs', 30.0)
    X = .46; c.k('pel', (0, (-.03, -.028, .01)), (.30, (.03, -.040, .01)), (.62, (.24, -.036, .02)), (.95, (.42, -.040, .02)), (1.25, (X, -.026, .02)), (2.5, (X + .02, -.028, .03)), (3.0, (X + .05, -.040, .04)), (4.05, (X + .05, -.040, .04)), (4.45, (X - .04, -.040, .02)), (4.80, (.22, -.036, .01)), (5.12, (.04, -.040, .01)), (T, (-.03, -.028, .01)))
    c.k('lf', (0, (.115, 0, .02, 16, 0, 0)), (.10, (.115, 0, .02, 16, 12, 0)), (.32, (.32, .055, .03, 24, 6, 0)), (.54, (.52, 0, .03, 26, 0, 0)), (1.95, (.52, 0, .03, 26, 0, 0)), (4.62, (.52, 0, .03, 26, 0, 0)), (4.74, (.51, 0, .03, 25, 14, 0)), (4.94, (.30, .055, .03, 20, 8, 0)), (5.16, (.115, 0, .02, 16, 0, 0)), (T, (.115, 0, .02, 16, 0, 0)))
    c.k('rf', (0, (-.150, 0, .0, 22, 0, 0)), (.50, (-.150, 0, .0, 22, 0, 0)), (.64, (-.140, 0, .0, 20, 20, 0)), (.86, (.10, .055, .01, 16, 10, 0)), (1.08, (.31, 0, .0, 18, 0, 0)), (4.14, (.31, 0, .0, 18, 0, 0)), (4.28, (.30, 0, .0, 18, 12, 0)), (4.48, (.06, .055, .0, 22, 4, 0)), (4.68, (-.150, 0, .0, 22, 0, 0)), (T, (-.150, 0, .0, 22, 0, 0)))
    c.k('pelr', (0, (1, -2, 0)), (.45, (3, 14, -2)), (1.2, (2, 6, -2)), (2.95, (6, 14, 3)), (4.05, (6, 14, 3)), (4.6, (3, -12, 2)), (T, (1, -2, 0))); c.k('chest', (0, (-2, -2, 0)), (.8, (3, 4, 0)), (2.4, (0, 6, 2)), (2.95, (12, 16, 9)), (4.05, (12, 16, 9)), (4.55, (-4, -4, 0)), (5.05, (-7, 4, 0)), (T, (-2, -2, 0))); c.add('chest', lambda t: (pump(t) * lift(t))[:, None] * [-6, 0, -3.])
    c.k('head', (0, (-3, 6, 0)), (.7, (0, 16, 0)), (1.3, (-4, 26, 2)), (2.1, (-4, -8, 0)), (2.95, (2, -24, 8)), (3.5, (2, -30, 8)), (4.05, (2, -20, 8)), (4.6, (-6, -6, 0)), (5.05, (-9, 6, 0)), (T, (-3, 6, 0))); c.add('head', lambda t: (pump(t) * lift(t))[:, None] * [-5, 0, 0.]); breathe(c, 3, .6); c.meta['reach_x'] = X
    c.frame['lh2'] = 'head'; c.k('lh2', (.152, -.050, -.035)); c.k('lh2f', (-.12, .95, -.22)); c.k('lh2p', (-.55, .05, .85)); c.ch['lhm'] = [(q, [v]) for q, v in ((0., 0.), (2.50, 0.), (2.95, 1.), (4.08, 1.), (4.46, 0.), (T, 0.))]; return prop(c, 'mic', 'handR')          # the listening hand stays at the ear whatever the head does
