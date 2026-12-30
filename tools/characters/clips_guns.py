"""Step 2f: throws, moving while facing forward (jogging, crouching), generic guns and cover.  Kit and conventions: pose.py, clips_fight.py.

Upper body clips (aim_*, ready_*, draw, holster, reload_*, pump, throw_grenade) are meant for the game's `upper` mask on top of walking, crouching or standing legs: their pelvis is never
turned (pelr yaw = 0), the chest alone turns the shoulders.  The gun sits in the right hand (meta `prop`), the barrel points along +Z when the mask is applied to a body that looks along +Z.
  release   the moment (s) at which a thrown thing leaves the hand (= hit[0])      mag [out, in]   the magazine leaves / enters the gun (s)      shot, rack   the moment of a sound
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, TAU
from clips_author import clip, H, B, breathe, life, prop, step, rods, on_ground, walking, TRUNK, ARMS
from clips_fight import act, moving, GUARD, mir, turned

# ================================================================ jogging and crouching while the chest looks forward (strike = [.25, .75], direction of travel = meta `dir`)
@clip
def jog_strafe_l(): return moving('jog_strafe_l', 'run_neutral_01', 3.2, 90, swing=.55, drop=.03)
@clip
def jog_strafe_r(): return moving('jog_strafe_r', 'run_neutral_01', 3.2, -90, swing=.55, drop=.03)
@clip
def jog_back(): return moving('jog_back', 'run_neutral_01', 3.2, 180, back=True, swing=.7, lean=4, drop=.03)
def crouching(name, turn, **g):
    """low walk, 0.27 m lower than standing; loose arms, ready to grab or to fight"""
    c = moving(name, 'walk_neutral', 1.3, turn, **dict(dict(drop=.27, lean=17, knee=6, wide=.02), **g)); c.k('headref', 1.0); c.k('head', (-7, 0, 0))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .245, -.375, .205)); c.k(h + 'f', (-sg * .14, -.32, .94)); c.k(h + 'p', (-sg * .86, -.45, -.10)); c.k(h + 'e', (sg * .62, -.55, -.56)); c.osc(h, (0, .012, sg * .045), 1, .27); c.osc(h, (0, .008, 0), 2, .1)
    return c
@clip
def crouch_walk(): return crouching('crouch_walk', 0)
@clip
def crouch_strafe_l(): return crouching('crouch_strafe_l', 90)
@clip
def crouch_strafe_r(): return crouching('crouch_strafe_r', -90)
@clip
def crouch_back(): return crouching('crouch_back', 180, back=True)

# ================================================================ guns: places in the frame `up` (middle of the shoulders, world axes); hand poses = (centre of the grip, axis towards the thumb, palm)
from pose import pchip
def track(keys, T, loop):
    """[(t, vector), ...] -> f(t) [F,d]"""
    ts = [k[0] for k in keys]; vs = np.array([np.asarray(k[1], float) for k in keys]); return lambda t: pchip(ts, vs, np.atleast_1d(np.asarray(t, float)), T if loop else None)
class Gun:
    """moving frame of a gun: grip centre and (pitch = muzzle down, yaw = muzzle to the own left, roll = top to the own right) at keys (t, place, angles)"""
    def __init__(s, T, loop, *keys): s.T, s.loop = T, loop; s.p = track([(k[0], k[1]) for k in keys], T, loop); s.a = track([(k[0], k[2] if len(k) > 2 else (0, 0, 0)) for k in keys], T, loop); s.extra = []
    def at(s, t):
        t = np.atleast_1d(np.asarray(t, float)); p, a = s.p(t), s.a(t)
        for f in s.extra: dp, da = f(t); p = p + dp; a = a + da
        return p, K.euler(*a.T)
    def dir(s, v): return lambda t: K.qrot(s.at(t)[1], np.broadcast_to(np.asarray(v, float), (len(np.atleast_1d(t)), 3)))
    def world(s, t, pose):
        """hand pose given in the axes of the gun -> frame `up` at time t"""
        p, q = s.at(t); return (p + K.qrot(q, np.array(pose[0], float)[None]))[0], *[K.qrot(q, np.array(v, float)[None])[0] for v in pose[1:3]]
    def sway(s, a=1.0):
        """breathing hands: the muzzle wanders by a few tenths of a degree"""
        w = lambda t, n, ph: np.sin(TAU * (n * t / s.T + ph)); s.extra.append(lambda t: (a * np.stack([.0016 * w(t, 1, .3), .0035 * w(t, 1, .05) + .001 * w(t, 3, .2), 0 * t], -1), a * np.stack([.35 * w(t, 1, .1), .25 * w(t, 2, .4), .3 * w(t, 1, .6)], -1))); return s
def zero(c, ch, f): c.k(ch, (0., 0, 0)); c.add(ch, f)
def weight(c, h, *keys): c.ch[h + 'w'] = [(float(t), [float(v)]) for t, v in keys]
E1, E2, F1, F2 = (-.36, -.93, -.05), (-.55, -.83, -.08), (.36, -.93, -.05), (.30, -.95, .05)     # elbow poles while aiming: right hand pistol / long gun, left hand pistol / long gun
def right(c, gun, pole=E1):
    """right hand on the grip; the hand frame of the game (bodies.js `handR`) then has its z axis along the barrel"""
    c.frame['rh'] = 'up'; c.grip.add('rh'); c.exact.add('rh'); zero(c, 'rh', lambda t: gun.at(t)[0]); zero(c, 'rha', gun.dir((0, 1, 0))); zero(c, 'rhp', gun.dir((1, 0, 0))); c.k('rhe', *(pole if isinstance(pole, list) else [pole])); return c
def left(c, gun, *keys, pole=F1):
    """left hand: keys (t, pose) in the frame `up`, ('g', t, pose) in the axes of the gun, ('g', t0, t1, pose) = stays on the gun"""
    q = []
    for k in keys:
        if k[0] != 'g': q.append((k[0], *k[1]))
        else: q += [(t, *gun.world(t, k[-1])) for t in ([k[1]] if len(k) == 3 else np.linspace(k[1], k[2], max(2, int((k[2] - k[1]) * 30) + 1)))]
    c.frame['lh'] = 'up'; c.grip.add('lh'); f = [track([(k[0], k[i]) for k in q], c.T, c.loop) for i in (1, 2, 3)]; zero(c, 'lh', f[0]); zero(c, 'lha', f[1]); zero(c, 'lhp', f[2]); c.k('lhe', *(pole if isinstance(pole, list) else [pole])); return c
STAND = dict(pel=(-.010, -.040, .005), lf=(.135, 0, .13, 4, 0, 0), rf=(-.150, 0, -.11, 34, 0, 0))
def upper(name, T, fps=30, loop=False, item='pistol', kind='gun1', **meta):
    c = Clip(name, T, fps, loop, **meta); c.k('headref', 1.0)
    for n, v in STAND.items(): c.k(n, v)
    return prop(c, kind, 'handR', item=item)
AIM1, AIM2, HIP = (-.018, .162, .490), (-.140, .056, .250), (-.205, -.300, .100)
L_PIST = (.010, -.055, -.006), (.120, .784, .608), (-.856, .404, -.322); L_FORE = (-.012, .040, .280), (.604, .503, .618), (-.222, .862, -.456)       # around the right hand; under the fore-end
@clip
def aim_pistol():
    """pistol in both hands before the eyes, arms nearly stretched, chest square to the target"""
    T = 3.0; c = upper('aim_pistol', T, 20, True); g = Gun(T, True, (0, AIM1)).sway(); right(c, g); left(c, g, ('g', 0, T, L_PIST)); c.k('chest', (4, -3, 0)); c.k('head', (4, 1, 3)); c.k('shl', (3, 6)); c.k('shr', (3, 4)); return breathe(c, 1, .5)
@clip
def aim_rifle():
    """long gun at the right shoulder, cheek on the stock, left hand under the fore-end"""
    T = 3.0; c = upper('aim_rifle', T, 20, True, 'rifle', 'rifle'); g = Gun(T, True, (0, AIM2)).sway(); right(c, g, E2); left(c, g, ('g', 0, T, L_FORE), pole=F2); c.k('chest', (6, -26, 2)); c.k('head', (7, 1, 12)); c.k('shl', (2, 8)); c.k('shr', (4, 6)); return breathe(c, 1, .5)
@clip
def aim_hip():
    """long gun fired from the hip, the stock under the forearm"""
    T = 3.0; c = upper('aim_hip', T, 20, True, 'rifle', 'rifle'); g = Gun(T, True, (0, HIP)).sway(2.0); right(c, g, (-.45, -.35, -.85)); left(c, g, ('g', 0, T, L_FORE), pole=(.75, -.66, -.05)); c.k('chest', (9, -20, 2)); c.k('head', (3, 1, 0)); c.k('shl', (0, 6)); c.k('shr', (-2, -4)); return breathe(c, 1, .8)
@clip
def ready_pistol():
    """pistol low in both hands, muzzle to the ground in front"""
    T = 4.0; c = upper('ready_pistol', T, 20, True); g = Gun(T, True, (0, (-.030, -.255, .300), (46, 6, 0))).sway(2.0); right(c, g, (-.78, -.58, -.22)); left(c, g, ('g', 0, T, L_PIST), pole=(.78, -.58, -.22)); c.k('chest', (4, -2, 0)); c.k('head', (2, 0, 0)); breathe(c, 1, 1.0); return life(c, .7, 21)
@clip
def ready_rifle():
    """long gun across the body, stock at the shoulder, muzzle down to the own left"""
    T = 4.0; c = upper('ready_rifle', T, 20, True, 'rifle', 'rifle'); g = Gun(T, True, (0, (-.130, -.225, .205), (48, 30, -4))).sway(2.0); right(c, g, (-.85, -.50, -.15)); left(c, g, ('g', 0, T, L_FORE), pole=(.72, -.62, -.30)); c.k('chest', (4, -12, 1)); c.k('head', (2, 0, 0)); breathe(c, 1, 1.0); return life(c, .7, 22)
HOLSTER = (-.222, -.470, .010); HE = (-.30, -.25, -.92)
@clip
def draw():
    """from the belt on the right hip into both hands; `gun` = seconds in which the pistol is in the hand"""
    T = .45; c = upper('draw', T, 40, gun=[.13, T], take=.13); g = Gun(T, False, (0, HOLSTER, (86, 0, 0)), (.10, HOLSTER, (86, 0, 0)), (.15, HOLSTER, (86, 0, 0)), (.24, (-.215, -.310, .070), (74, 2, 0)), (.33, (-.085, -.030, .300), (24, 4, 0)), (.41, AIM1), (T, AIM1))
    right(c, g, [(0, HE), (.20, HE), (.32, (-.70, -.55, -.30)), (T, E1)]); weight(c, 'rh', (0, 0), (.10, 1), (T, 1)); left(c, g, (0, ((.250, -.380, .150), (.0, .30, .95), (-.95, 0, 0))), (.18, ((.075, -.215, .185), (.35, .88, .30), (-.75, .1, -.60))), (.27, ((.045, -.130, .230), (.20, .85, .50), (-.80, .30, -.45))), ('g', .37, T, L_PIST)); weight(c, 'lh', (0, 0), (.13, 1), (T, 1))
    c.k('chest', (0, (0, 0, 0)), (.12, (6, -9, 4)), (.28, (6, -6, 1)), (T, (4, -3, 0))); c.k('head', (0, (0, 0, 0)), (.12, (8, -7, 1)), (.28, (6, 0, 2)), (T, (4, 1, 3))); c.k('shr', (0, (0, 0)), (.12, (5, -10)), (.30, (3, 2)), (T, (3, 4))); c.k('shl', (0, (0, 0)), (.3, (2, 4)), (T, (3, 6))); return c
@clip
def holster():
    """back into the holster; `gun` = as long as the pistol is still in the hand"""
    T = .50; c = upper('holster', T, 40, gun=[0, .36], put=.36); g = Gun(T, False, (0, AIM1), (.11, (-.090, -.080, .290), (32, 4, 0)), (.22, (-.215, -.300, .080), (76, 2, 0)), (.32, HOLSTER, (86, 0, 0)), (.38, HOLSTER, (86, 0, 0)), (T, HOLSTER, (86, 0, 0)))
    right(c, g, [(0, E1), (.12, (-.70, -.55, -.30)), (.24, HE), (T, HE)]); weight(c, 'rh', (0, 1), (.38, 1), (T, 0)); left(c, g, ('g', 0, .05, L_PIST), (.18, ((.120, -.260, .200), (.2, .7, .6), (-.85, .2, -.40))), (.34, ((.245, -.420, .130), (.0, .35, .93), (-.95, 0, 0))), (T, ((.262, -.470, .100), (.0, .20, .97), (-.95, 0, 0)))); weight(c, 'lh', (0, 1), (.18, 1), (.42, 0), (T, 0))
    c.k('chest', (0, (4, -3, 0)), (.20, (5, -8, 3)), (.36, (6, -8, 4)), (T, (0, 0, 0))); c.k('head', (0, (4, 1, 3)), (.18, (10, -9, 1)), (.34, (10, -9, 1)), (T, (0, 0, 0))); c.k('shr', (0, (3, 4)), (.24, (5, -10)), (.38, (5, -10)), (T, (0, 0))); c.k('shl', (0, (3, 6)), (.3, (0, 0)), (T, (0, 0))); return c
BELT = (.185, -.455, .105), (-.15, .25, .95), (-.95, .10, -.20)                     # spare magazines on the left side of the belt
@clip
def reload_pistol():
    """old magazine falls, new one from the belt, slide pulled; `mag` = [falls out, new one in the hand, is in], `rack` = slide moves"""
    T = 1.5; c = upper('reload_pistol', T, 30, item2='mag_pistol', mag=[.20, .46, .90], rack=[1.10, 1.20], left=[.46, .90]); W = (-.050, .020, .330), (-14, 12, 24); d = np.array([0, .951, .309])
    g = Gun(T, False, (0, AIM1), (.20, (-.045, .045, .350), (-10, 10, 20)), (.32, *W), (.80, *W), (.89, (-.050, .032, .328), (-17, 12, 24)), (.97, *W), (1.09, (-.045, .030, .335), (-4, 10, 4)), (1.20, (-.040, .040, .355), (-7, 9, 3)), (1.40, AIM1), (T, AIM1))
    m = lambda u, z=0.0: (tuple(-d * u + [0, 0, z]), (.05, .94, .33), (-.77, .20, -.60)); sl = lambda z: ((.010, .074, z), (-.45, .10, -.89), (-.15, -.98, -.05))
    right(c, g, [(0, E1), (.30, (-.72, -.68, .0)), (1.2, (-.72, -.68, .0)), (T, E1)])
    left(c, g, ('g', 0, .04, L_PIST), (.20, ((.120, -.180, .260), (.1, .6, .8), (-.90, .2, -.30))), (.42, BELT), (.50, BELT), (.66, ((.110, -.230, .260), (.05, .80, .55), (-.80, .1, -.50))), ('g', .77, m(.200, -.01)), ('g', .90, .92, m(.075)), ('g', .96, m(.090)), ('g', 1.04, sl(-.005)), ('g', 1.10, sl(-.012)), ('g', 1.19, sl(-.062)), ('g', 1.25, ((.045, .050, -.070), (-.30, .60, -.74), (-.70, -.70, -.15))), ('g', 1.35, T, L_PIST), pole=[(0, F1), (.42, (.55, -.40, -.72)), (.80, (.70, -.70, -.05)), (1.12, (.85, -.40, .25)), (T, F1)])
    c.k('chest', (0, (4, -3, 0)), (.42, (6, 4, -3)), (.80, (6, -2, 0)), (1.20, (6, -4, 0)), (T, (4, -3, 0))); c.k('head', (0, (4, 1, 3)), (.24, (15, 4, 3)), (.44, (17, 10, 0)), (.75, (15, 4, 3)), (1.0, (12, 2, 3)), (1.30, (5, 1, 3)), (T, (4, 1, 3))); c.k('shl', (0, (3, 6)), (.45, (-3, -4)), (.80, (2, 4)), (T, (3, 6))); c.k('shr', (3, 4)); return c
@clip
def reload_rifle():
    """magazine of a long gun changed at the shoulder, bolt pulled on the way back; meta as reload_pistol"""
    T = 2.1; c = upper('reload_rifle', T, 30, item='rifle', kind='rifle', item2='mag_rifle', mag=[.42, .84, 1.28], rack=[1.60, 1.72], left=[.30, .56]); c.meta['left2'] = [.84, 1.28]; W = (-.150, -.045, .225), (-15, 14, 20)
    g = Gun(T, False, (0, AIM2), (.26, *W), (.40, (-.150, -.050, .222), (-13, 14, 22)), (.80, *W), (1.18, *W), (1.28, (-.150, -.032, .224), (-18, 14, 20)), (1.38, *W), (1.56, (-.145, -.010, .235), (-7, 9, 8)), (1.70, (-.146, -.006, .222), (-9, 9, 8)), (1.95, AIM2), (T, AIM2))
    m = lambda u: ((0., -.050 - u, .111 - .1 * u), (.03, .985, .10), (-.80, .05, -.60)); ch = lambda z: ((.030, .112, z), (.10, .10, -.97), (-.15, -.98, -.08))
    right(c, g, [(0, E2), (.3, (-.75, -.66, -.10)), (1.7, (-.75, -.66, -.10)), (T, E2)])
    left(c, g, ('g', 0, .05, L_FORE), ('g', .16, ((.060, -.030, .230), (.40, .80, .40), (-.75, .35, -.55))), ('g', .28, .34, m(.0)), ('g', .44, m(.130)), (.60, ((.180, -.300, .220), (-.05, .60, .80), (-.92, .1, -.30))), (.76, BELT), (.86, BELT), (1.02, ((.090, -.260, .280), (.05, .85, .50), (-.80, .1, -.55))), ('g', 1.14, m(.170)), ('g', 1.27, 1.32, m(.0)), ('g', 1.40, ((.070, .010, .100), (.45, .75, .50), (-.80, .1, -.55))), ('g', 1.54, ch(-.040)), ('g', 1.60, ch(-.050)), ('g', 1.71, ch(-.115)), ('g', 1.79, ((.075, .060, .020), (.10, .95, -.20), (-.92, -.05, -.40))), ('g', 1.95, T, L_FORE),
         pole=[(0, F2), (.40, (.60, -.80, .0)), (.80, (.55, -.40, -.72)), (1.2, (.60, -.80, .0)), (1.62, (.85, -.45, .20)), (T, F2)])
    c.k('chest', (0, (6, -26, 2)), (.40, (7, -20, 0)), (.80, (8, -10, -4)), (1.25, (7, -18, 0)), (1.65, (6, -22, 1)), (T, (6, -26, 2))); c.k('head', (0, (7, 1, 12)), (.26, (18, 6, 5)), (.80, (22, 14, 1)), (1.15, (19, 7, 5)), (1.45, (13, 3, 6)), (1.85, (8, 1, 11)), (T, (7, 1, 12))); c.k('shl', (0, (2, 8)), (.80, (-3, -4)), (1.2, (2, 4)), (T, (2, 8))); c.k('shr', (4, 6)); return c
@clip
def reload_shell():
    """one shell per loop from the belt into the port under a pump gun; `mag` = [shell in the hand, is in]"""
    T = .55; c = upper('reload_shell', T, 30, True, 'shotgun', 'rifle', mag=[.30, .56]); g = Gun(T, True, (0, (-.150, -.105, .205), (-22, 16, 26)), (.07, (-.150, -.096, .208), (-24, 16, 26)), (.30, (-.150, -.110, .203), (-20, 16, 26))); right(c, g, (-.78, -.60, -.18))
    left(c, g, ('g', 0, ((.0, -.005, .150), (.25, .85, .45), (-.35, .80, -.45))), ('g', .06, ((.0, .010, .190), (.25, .85, .45), (-.35, .80, -.45))), (.17, ((.090, -.260, .240), (.1, .70, .70), (-.85, .25, -.40))), (.29, ((.175, -.420, .130), (-.1, .40, .90), (-.93, .15, -.25))), (.42, ((.080, -.280, .260), (.1, .75, .60), (-.75, .45, -.40))), pole=(.62, -.70, -.35))
    c.k('chest', (8, -14, -1)); c.k('head', (17, 7, 4)); c.osc('head', (1.2, 0, 0), 1, .0); c.osc('chest', (.8, 1.5, -.8), 1, .4); c.k('shr', (3, 4)); c.k('shl', (-1, 0)); c.osc('shl', (-3, -4), 1, .75); return c
@clip
def pump():
    """left hand pulls the fore-end back by 7.5 cm and pushes it forward again; `rack` = [back, forward]"""
    T = .45; c = upper('pump', T, 30, item='shotgun', kind='rifle', rack=[.10, .24]); g = Gun(T, False, (0, AIM2), (.14, (-.140, .034, .246), (-6, 1, 3)), (.30, (-.140, .046, .254), (-2, 0, 1)), (T, AIM2)); right(c, g, E2); f = lambda z: ((-.012, .042, z), *L_FORE[1:])
    left(c, g, ('g', 0, f(.300)), ('g', .06, f(.300)), ('g', .16, .19, f(.225)), ('g', .29, T, f(.300)), pole=F2); c.k('chest', (0, (6, -26, 2)), (.16, (4, -28, 3)), (T, (6, -26, 2))); c.k('head', (7, 1, 12)); c.k('shl', (2, 8)); c.k('shr', (4, 6)); return c

# ================================================================ throws (`release` = hit[0]) and cover
def both(c, ch, *keys):
    """the same keys mirrored for both hands, written for the left one"""
    m = lambda v: v if isinstance(v, str) else tuple(np.array(v, float) * [-1, 1, 1]); c.k('lh' + ch, *keys); c.k('rh' + ch, *[(t, m(v)) for t, v in keys]); return c
@clip
def throw_low():
    """underhand throw with one step: a bottle rolled, a canister tossed, keys to a friend"""
    T = .95; c = Clip('throw_low', T, 30, frame={'lh': 'up', 'rh': 'up'}, hit=[.36, .36], part='handR', release=.36, cancel=.62); c.k('headref', 1.0)
    c.k('pel', (0, (0, 0, 0)), (.16, (-.035, -.055, -.060)), (.36, (.020, -.125, .170)), (.50, (.022, -.115, .180)), (.70, (.010, -.040, .090)), (T, (0, 0, 0))); c.k('pelr', (0, (0, 0, 0)), (.16, (5, -26, 0)), (.35, (14, 6, 0)), (.50, (14, 13, 0)), (.72, (5, 4, 0)), (T, (0, 0, 0)))
    c.k('chest', (0, (0, 0, 0)), (.17, (9, -24, 5)), (.36, (22, 4, -5)), (.50, (17, 15, -3)), (.72, (5, 4, 0)), (T, (0, 0, 0))); c.k('head', (0, (0, 0, 0)), (.18, (3, 0, 0)), (.38, (7, 0, -2)), (.70, (1, 0, 0)), (T, (0, 0, 0)))
    c.k('rh', (0, H), (.17, (-.300, -.400, -.350)), (.27, (-.265, -.570, .030)), (.36, (-.130, -.400, .450)), (.46, (-.060, -.040, .550)), (.58, (-.070, .010, .470)), (.78, (-.230, -.400, .170)), (T, H)); c.k('rhf', (0, H), (.17, (-.10, -.62, -.78)), (.27, (-.02, -1, .05)), (.36, (.05, -.30, .95)), (.46, (.06, .62, .78)), (.60, (.05, .75, .60)), (.78, (0, -.60, .75)), (T, H))
    c.k('rhp', (0, H), (.17, (.30, -.70, .60)), (.27, (.15, .05, 1)), (.36, (.12, .95, .30)), (.46, (.15, .72, -.62)), (.60, (.30, .55, -.72)), (.78, (.80, -.30, -.40)), (T, H)); c.k('rhe', (0, (-.45, -.8, -.45)), (.17, (-.55, .10, -.80)), (.36, (-.55, -.80, -.15)), (.55, (-.60, -.78, -.05)), (T, (-.45, -.8, -.45)))
    c.k('lh', (0, H), (.17, (.240, -.260, .340)), (.36, (.340, -.360, -.060)), (.52, (.350, -.400, -.120)), (.75, (.300, -.500, .020)), (T, H)); c.k('lhf', (0, H), (.17, (-.10, -.10, 1)), (.36, (.30, -.85, .30)), (T, H)); c.k('lhp', (0, H), (.17, (-.60, -.78, 0)), (.36, (-.85, -.25, -.30)), (T, H))
    c.k('lf', (0, H), (.07, H), (.17, (.115, .070, .080, 8, -6, 0)), (.28, (.120, .015, .360, 7, -14, 0)), (.33, (.120, 0, .375, 7, 0, 0)), (.60, (.120, 0, .375, 7, 0, 0)), (.72, (.120, .050, .170, 9, 8, 0)), (.84, H), (T, H)); c.k('rf', (0, H), (.16, (-.130, 0, .015, 40, 0, 0)), (.36, (-.130, 0, .015, 22, 40, 0)), (.54, (-.130, 0, .015, 18, 44, 0)), (.76, (-.125, 0, .015, 24, 10, 0)), (.86, H), (T, H)); return prop(c, 'ball', 'handR')
@clip
def throw_2h():
    """a chair, a bin or a parking sign over the head: starts like `carry`, one step into the throw"""
    T = 1.30; c = Clip('throw_2h', T, 30, frame={'lh': 'chest', 'rh': 'chest'}, hit=[.66, .66], part='both', release=.66, cancel=.95); c.k('headref', .9)
    c.k('pel', (0, (0, -.015, 0)), (.13, (0, -.095, -.010)), (.34, (0, .005, -.035)), (.50, (0, -.050, -.050)), (.66, (0, -.075, .210)), (.86, (0, -.080, .230)), (1.06, (0, -.025, .090)), (T, (0, 0, 0))); c.k('pelr', (0, (0, 0, 0)), (.13, (9, 0, 0)), (.36, (-4, 0, 0)), (.50, (-9, 0, 0)), (.66, (8, 0, 0)), (.84, (17, 0, 0)), (1.05, (6, 0, 0)), (T, (0, 0, 0)))
    c.k('chest', (0, (-5, 0, 0)), (.13, (9, 0, 0)), (.36, (-10, 0, 0)), (.51, (-20, 0, 0)), (.66, (12, 0, 0)), (.82, (27, 0, 0)), (1.05, (10, 0, 0)), (T, (0, 0, 0))); c.k('head', (0, (5, 0, 0)), (.13, (8, 0, 0)), (.40, (-3, 0, 0)), (.66, (2, 0, 0)), (.84, (5, 0, 0)), (T, (0, 0, 0)))
    both(c, '', (0, (.205, -.448, .315)), (.12, (.205, -.430, .330)), (.23, (.200, -.080, .400)), (.35, (.180, .420, .120)), (.50, (.180, .420, -.130)), (.58, (.175, .490, .120)), (.66, (.170, .380, .420)), (.78, (.180, -.040, .510)), (.96, (.250, -.400, .230)), (T, H))
    both(c, 'f', (0, (-.28, -.05, 1)), (.23, (-.25, .45, .87)), (.35, (-.15, .93, .10)), (.50, (-.12, .55, -.82)), (.58, (-.12, .98, -.10)), (.66, (-.08, .62, .78)), (.78, (0, -.25, .97)), (.96, (.05, -.75, .60)), (T, H)); both(c, 'p', (0, (-.90, .55, 0)), (.23, (-.90, .38, .10)), (.35, (-.92, .10, .30)), (.50, (-.92, .25, .25)), (.66, (-.85, -.25, .45)), (.78, (-.55, -.80, -.10)), (.96, (-.75, -.45, -.40)), (T, H))
    both(c, 'e', (0, (.50, -.80, -.40)), (.25, (.75, -.60, .0)), (.40, (.72, .10, .60)), (.55, (.75, .10, .60)), (.68, (.80, -.40, .20)), (T, (.45, -.80, -.45))); c.k('shl', (0, (0, 0)), (.40, (9, 2)), (.66, (8, 8)), (.90, (0, 2)), (T, (0, 0))); c.k('shr', (0, (0, 0)), (.40, (9, 2)), (.66, (8, 8)), (.90, (0, 2)), (T, (0, 0)))
    c.k('lf', (0, H), (.42, (.120, 0, -.030, 10, 10, 0)), (.51, (.120, .080, .140, 8, -4, 0)), (.60, (.125, .010, .400, 8, -14, 0)), (.64, (.125, 0, .415, 8, 0, 0)), (.92, (.125, 0, .415, 8, 0, 0)), (1.03, (.125, .050, .200, 9, 8, 0)), (1.14, H), (T, H)); c.k('rf', (0, H), (.50, (-.130, 0, .015, 24, 6, 0)), (.68, (-.130, 0, .015, 20, 38, 0)), (.90, (-.130, 0, .015, 18, 42, 0)), (1.12, H), (T, H)); return prop(c, 'box', 'handR', mid=(0, .05, .02), span=.43)
@clip
def throw_grenade():
    """overhand throw with the arms and the chest alone (upper body layer): gas canister, smoke, paint"""
    T = 1.0; c = Clip('throw_grenade', T, 30, frame={'lh': 'up', 'rh': 'up'}, hit=[.50, .50], part='handR', release=.50, cancel=.75, pin=.16); c.k('headref', 1.0); c.k('pel', (0, (0, 0, 0)), (.30, (-.030, -.030, -.040)), (.50, (.020, -.040, .060)), (.72, (.015, -.035, .055)), (T, (0, 0, 0))); c.k('lf', H); c.k('rf', H)
    c.k('chest', (0, (0, 0, 0)), (.14, (7, 4, 0)), (.32, (-9, -40, 8)), (.42, (-6, -14, -2)), (.51, (12, 24, -9)), (.66, (22, 32, -6)), (.84, (7, 8, 0)), (T, (0, 0, 0))); c.k('head', (0, (0, 0, 0)), (.13, (14, -3, 0)), (.30, (-4, 0, 0)), (.55, (5, 0, 0)), (T, (0, 0, 0)))
    c.k('rh', (0, H), (.13, (-.060, -.190, .260)), (.18, (-.075, -.185, .250)), (.31, (-.395, .110, -.220)), (.38, (-.360, .230, -.190)), (.44, (-.240, .360, .080)), (.50, (-.120, .310, .420)), (.57, (.020, .040, .520)), (.70, (.150, -.280, .340)), (.86, (-.140, -.440, .200)), (T, H)); c.k('rhf', (0, H), (.14, (.55, .55, .62)), (.18, (.50, .60, .62)), (.31, (-.10, .90, -.40)), (.38, (0, .80, -.60)), (.45, (.10, 1, .10)), (.50, (.10, .75, .70)), (.57, (.20, -.20, 1)), (.72, (.50, -.80, .50)), (T, H))
    c.k('rhp', (0, H), (.14, (.60, -.70, .10)), (.18, (.60, -.70, .10)), (.31, (.30, .40, .90)), (.38, (.20, .70, .80)), (.45, (.10, -.20, 1)), (.50, (.10, -.80, .70)), (.57, (.10, -1, -.20)), (.72, (.40, -.50, -.80)), (T, H)); c.k('rhe', (0, (-.45, -.8, -.45)), (.14, (-.80, -.60, -.10)), (.31, (-.80, -.30, -.50)), (.42, (-.85, -.10, .10)), (.50, (-.80, -.40, .20)), (.62, (-.80, -.20, .10)), (T, (-.45, -.8, -.45)))
    c.k('lh', (0, H), (.13, (.030, -.185, .270)), (.18, (.085, -.200, .270)), (.30, (.150, .060, .490)), (.38, (.180, .030, .470)), (.50, (.280, -.190, .170)), (.68, (.300, -.340, -.060)), (.88, (.285, -.480, .010)), (T, H)); c.k('lhf', (0, H), (.14, (-.70, .35, .60)), (.18, (-.60, .40, .68)), (.30, (-.10, .25, 1)), (.50, (.10, .20, 1)), (.68, (.20, -.70, .40)), (T, H)); c.k('lhp', (0, H), (.14, (-.50, -.80, -.10)), (.30, (-.30, -1, .20)), (.50, (-.70, -.70, 0)), (.70, (-.90, 0, .10)), (T, H)); return prop(c, 'ball', 'handR')
UPGUN = (-.045, -.120, .235), (-62, 10, 6)                                          # pistol close to the chest, muzzle up
LOW = dict(pel=(0, -.565, -.060), pelr=(16, 0, 0), chest=(20, 0, 0), lf=(.150, 0, .190, 14, 10, 0), rf=(-.140, 0, -.150, 22, 50, 0), lfk=14.0, rfk=10.0)
def low_gun(c, T, loop, *keys): g = Gun(T, loop, *keys); right(c, g, (-.72, -.68, -.10)); return g
@clip
def cover_low():
    """squatting behind something about a metre high (in front, `wall` = distance of its face), pistol up before the chest, eyes over the edge and to both sides; top of the head at 1.13 m"""
    T = 4.0; c = Clip('cover_low', T, 20, True, wall=.42, top=1.13); c.k('headref', 1.0); g = low_gun(c, T, True, (0, *UPGUN)).sway(1.5); left(c, g, ('g', 0, T, L_PIST), pole=(.72, -.68, -.10))
    for n, v in LOW.items(): c.k(n, v)
    c.k('head', (0, (-6, 0, 0)), (.7, (-9, 22, 2)), (1.5, (-8, 20, 2)), (2.1, (-5, 0, 0)), (2.7, (-9, -24, -2)), (3.4, (-8, -21, -2)), (T, (-6, 0, 0))); breathe(c, 2, 1.0); c.osc('pel', (.006, .004, .004), 1, .2); return prop(c, 'gun1', 'handR', item='pistol')
@clip
def take_cover():
    """dropping behind the cover: ends in the first picture of cover_low"""
    T = .40; c = Clip('take_cover', T, 30, wall=.42, frame={'lh': 'up', 'rh': 'up'}); c.k('headref', 1.0); g = low_gun(c, T, False, (0, (-.100, -.330, .220), (-5, 8, 0)), (.26, (-.050, -.150, .240), (-58, 10, 6)), (T, *UPGUN)); weight(c, 'rh', (0, 0), (.20, 1), (T, 1)); left(c, g, (0, ((.170, -.350, .200), (.1, .5, .85), (-.9, .1, -.4))), ('g', .26, T, L_PIST), pole=(.72, -.68, -.10)); weight(c, 'lh', (0, 0), (.20, 1), (T, 1))
    c.k('pel', (0, (0, 0, 0)), (.14, (0, -.210, -.010)), (.30, (0, -.585, -.055)), (T, LOW['pel'])); c.k('pelr', (0, (0, 0, 0)), (.15, (24, 0, 0)), (.30, (18, 0, 0)), (T, LOW['pelr'])); c.k('chest', (0, (0, 0, 0)), (.15, (22, 0, 0)), (.30, (25, 0, 0)), (T, LOW['chest'])); c.k('head', (0, (0, 0, 0)), (.16, (10, 0, 0)), (.30, (4, 0, 0)), (T, (-6, 0, 0)))
    c.k('lf', (0, H), (.05, (.130, .030, .010, 12, 10, 0)), (.15, (.150, .045, .150, 14, 0, 0)), (.22, LOW['lf']), (T, LOW['lf'])); c.k('rf', (0, H), (.08, (-.120, 0, .010, 22, 24, 0)), (.18, (-.135, .035, -.110, 22, 44, 0)), (.25, LOW['rf']), (T, LOW['rf'])); c.k('lfk', (0, 0.0), (T, 14.0)); c.k('rfk', (0, 0.0), (T, 10.0)); c.ch['lfk'] = [(0., [0.]), (T, [14.])]; c.ch['rfk'] = [(0., [0.]), (T, [10.])]; return prop(c, 'gun1', 'handR', item='pistol')
@clip
def cover_high():
    """standing with the back pressed to a wall (`wall` = its distance BEHIND the origin), pistol up before the chest, looking along the wall to both sides"""
    T = 4.0; c = Clip('cover_high', T, 20, True, wall=-.255); c.k('headref', 1.0); g = low_gun(c, T, True, (0, (-.050, -.130, .235), (-66, 8, 4))).sway(1.5); left(c, g, ('g', 0, T, L_PIST), pole=(.72, -.68, -.10)); c.k('pel', (0, -.030, -.085)); c.k('pelr', (-3, 0, 0)); c.k('chest', (3, 0, 0)); c.k('lf', (.150, 0, .060, 16, 0, 0)); c.k('rf', (-.145, 0, .020, 20, 0, 0))
    c.k('head', (0, (-2, 40, 0)), (.9, (-2, 46, 0)), (1.6, (0, 34, 0)), (2.1, (0, -38, 0)), (2.9, (-2, -46, 0)), (3.6, (0, -30, 0)), (T, (-2, 40, 0))); breathe(c, 2, 1.1); c.osc('pel', (.005, 0, 0), 1, .2); c.props = lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-.7, 0, -.6]), np.array([.7, 2.1, -.255]), (150, 135, 110)); return prop(c, 'gun1', 'handR', item='pistol')
def _peek(name, sg):
    """aiming past the edge of the cover: the trunk leans to one side, the pistol stays level before the eyes (upper body layer; long guns: Animator.aim with roll)"""
    T = 3.0; c = upper(name, T, 20, True); c.k('pel', (sg * .085, -.055, .010)); c.k('pelr', (3, 0, -sg * 7)); g = Gun(T, True, (0, (AIM1[0] + sg * .030, AIM1[1] - .020, AIM1[2] - .020), (0, 0, -sg * 14))).sway(); right(c, g); left(c, g, ('g', 0, T, L_PIST)); c.k('chest', (5, 0, -sg * 24)); c.k('head', (3, 0, -sg * 14)); c.k('lf', (.150, 0, .09, 8, 0, 0)); c.k('rf', (-.155, 0, -.06, 26, 0, 0)); c.k('shl', (3, 6)); c.k('shr', (3, 4)); c.meta['lean'] = sg * 24; return breathe(c, 1, .5)
@clip
def peek_l(): return _peek('peek_l', 1)
@clip
def peek_r(): return _peek('peek_r', -1)
