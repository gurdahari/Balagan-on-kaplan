"""Clips, part 10: more blows, two people who hold or throw each other, holding what hurts.

Pairs start together with the same phase; at = where the partner stands, [x, z, degrees] seen from this person.  hurt_* and hop_leg are loops; the hurt_* ones also work as upper body layer while walking.
Same conventions as clips_fight.py and clips_hurt.py.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, pchip, TAU
from clips_author import clip, H, B, breathe, life, step, on_ground, rods, walking, TRUNK, ARMS, LIE
from clips_fight import act, moving, GUARD
from clips_hurt import E, EASY, steps, hand, both, bare, home, BELLY, FLUNG, THIGH, knees, _turn
from clips_climb import F, shifted, rest, END

# ================================================================ blows
@clip
def backhand():
    """the back of the right hand, from the left shoulder outwards"""
    c = act('backhand', .86, EASY, (.16, dict(pel=(.020, -.030, -.020), pelr=(3, 16, 0), chest=(6, 22, -4), head=(4, -16, 0), shr=(4, 18))), (.29, dict(pel=(0, -.040, .050), pelr=(5, -8, 0), chest=(8, -10, 3), head=(5, 4, 0), shr=(6, 10))), (.42, dict(pel=(-.010, -.040, .040), pelr=(4, -16, 0), chest=(7, -22, 4), head=(5, 12, 0), shr=(4, 0))), (.62, dict(pel=(0, -.015, .01), pelr=(2, -6, 0), chest=(4, -8, 1), head=(2, 4, 0))),
            (.16, hand('rh', (-.130, .010, .250), (-.60, .62, .30), (-.40, .10, -.90), (.70, -.30, .45))), (.29, hand('rh', (.060, .070, .545), (-.10, .28, .95), (-.98, .05, -.10), (.80, -.50, .10))), (.36, hand('rh', (.330, .070, .440), (.50, .25, .80), (-.80, .05, .55), (.75, -.60, -.10))), (.46, hand('rh', (.520, -.020, .200), (.90, .05, .35), (-.35, -.10, .92), (.60, -.70, -.30))), (.64, hand('rh', (.36, -.36, .16), (.35, -.75, .50), (-.80, -.40, -.30), (.55, -.75, -.40))),
            (.16, hand('lh', (.30, -.40, .16), (.2, -.7, .6), (-.8, -.4, -.3), (.6, -.7, -.4))), (.42, hand('lh', (.31, -.36, .10), (.2, -.7, .6), (-.8, -.4, -.3), (.6, -.7, -.4))), hit=[.23, .36], part='handR', cancel=.55)
    steps(c, 'rf', (.08, .27, 0, .230, .045), (.56, .78, 0, 0, .04)); return c
@clip
def swing_miss():
    """a wild right that meets nothing: the own weight pulls him round, one step to catch it"""
    return act('swing_miss', 1.25, GUARD, (.18, dict(pel=(-.025, -.090, -.060), pelr=(4, -48, 2), chest=(8, -18, 4), head=(5, 6, 0))), (.18, dict(rh=(-.300, .020, -.020), rhf=(-.30, .70, .60), rhp=(.80, .30, -.50), rhe=(-.85, -.30, -.40))), (.31, dict(pel=(.050, -.105, .130), pelr=(11, 10, -4), chest=(14, 30, -7), head=(6, 0, -2), shr=(6, 18))), (.31, dict(rh=(-.030, .060, .570), rhf=(.55, .10, .80), rhp=(-.05, -1, .10), rhe=(-.80, -.35, .20))),
        (.44, dict(pel=(.140, -.180, .270), pelr=(18, 50, -9), chest=(24, 34, -12), head=(12, 16, -4))), (.43, dict(rh=(.400, -.080, .360), rhf=(.96, -.10, .10), rhp=(0, -.95, -.30), rhe=(-.50, -.60, .55))), (.64, dict(pel=(.190, -.205, .350), pelr=(24, 46, -5), chest=(28, 14, -2), head=(8, 4, 0))), (.66, dict(rh=(-.120, -.300, .420), rhf=(.10, -.30, .95), rhp=(.30, -.92, 0), rhe=(-.70, -.55, -.20))), (.92, dict(pel=(.070, -.110, .130), pelr=(10, -8, 0), chest=(14, 8, 0))),
        (.31, dict(lh=(.300, -.080, .180), lhf=(.10, .60, .75), lhp=(-.70, -.60, .10))), (.50, dict(lh=(.440, .020, .060), lhf=(.75, .35, .40), lhp=(-.10, -.95, .20), lhe=(.6, -.7, -.35))), (.80, dict(lh=(.360, -.160, .260), lhf=(.30, .20, .90), lhp=(-.45, -.88, 0))), (1.02, dict(lh='.', lhf='.', lhp='.', lhe='.')),
        (.16, dict(rf=(-.155, 0, -.205, 44, 26, 0))), (.32, dict(rf=(-.120, .06, .06, 20, 26, 0))), (.46, dict(rf=(.010, .02, .500, -10, -4, 0))), (.50, dict(rf=(.015, 0, .520, -12, 0, 0))), (.76, dict(rf='=')), (.90, dict(rf=(-.080, .06, .160, 20, 10, 0))), (1.05, dict(rf='.')), (.40, dict(lf=(.105, 0, .19, 20, 0, 0))), (.74, dict(lf=(.105, 0, .19, 20, 4, 0))), (.92, dict(lf='.')), hit=[.26, .38], part='handR', miss=1, cancel=.90)
@clip
def trip_kick():
    """hooks the right foot behind the leg of the other one, both hands push"""
    c = act('trip_kick', .88, EASY, (.14, dict(pel=(.045, -.045, -.010), pelr=(0, -10, -3), chest=(8, -4, 3), head=(14, 0, 0))), (.30, dict(pel=(.060, -.075, .030), pelr=(-6, 10, -4), chest=(16, 0, 4), head=(10, 0, 0))), (.44, dict(pel=(.050, -.060, .040), pelr=(-4, 18, -3), chest=(16, -10, 2), head=(8, 0, 0))), (.66, dict(pel=(.020, -.020, .010), pelr=(0, 4, 0), chest=(6, 0, 0))),
            (.16, both(((.230, -.180, .300), (0, .40, .90), (-.30, -.60, .75), (.75, -.6, -.3)))), (.32, both(((.190, -.030, .500), (0, .80, .60), (0, -.45, .90), (.80, -.55, 0)))), (.44, both(((.200, -.050, .480), (0, .75, .65), (0, -.45, .90), (.80, -.55, 0)))), (.64, both(((.27, -.40, .22), (0, -.5, .85), (-.7, -.7, 0), (.65, -.65, -.4)))), hit=[.25, .42], part='footR', cancel=.62)
    c.ch['rf'] = F((0, H), (.05, H), (.14, (-.200, .05, -.06, 24, 34, 0)), (.24, (-.260, .07, .34, 10, 4, 0)), (.33, (-.060, .05, .58, -20, -4, 24)), (.42, (.140, .06, .42, -34, 6, 24)), (.58, (.020, .06, .16, 0, 14, 8)), (.72, H), (.88, H)); return c
@clip
def swing_bag():
    """a bag by its strap from behind the shoulder, round and down; the bag hangs along the fingers and comes a little later than the hand"""
    c = act('swing_bag', 1.05, EASY, (.24, dict(pel=(-.030, -.050, -.040), pelr=(2, -26, 3), chest=(4, -26, 5), head=(2, 30, 0))), (.44, dict(pel=(.020, -.060, .070), pelr=(8, 8, -1), chest=(12, 14, -4), head=(6, -8, 0), shr=(8, 16))), (.60, dict(pel=(.040, -.075, .080), pelr=(14, 24, -3), chest=(20, 26, -8), head=(8, -18, 0), shr=(4, 16))), (.82, dict(pel=(.010, -.030, .020), pelr=(5, 6, 0), chest=(8, 6, -1), head=(3, -4, 0))),
            (.12, hand('rh', (.36, -.40, -.10), (.35, -.85, -.40), (-.80, -.3, .3), (.6, -.6, -.5))), (.25, hand('rh', (.40, .02, -.20), (.45, -.20, -.87), (-.60, -.60, -.15), (.85, -.15, -.50))), (.35, hand('rh', (.43, .20, .10), (.70, .45, -.55), (-.50, -.10, -.85), (.80, -.45, -.30))), (.44, hand('rh', (.20, .16, .47), (.75, .45, .50), (-.60, .10, .80), (.80, -.55, .10))), (.52, hand('rh', (-.04, .02, .54), (.05, .10, 1), (-.98, 0, .1), (.75, -.62, .20))), (.64, hand('rh', (-.27, -.20, .36), (-.75, -.35, .55), (-.55, -.10, -.85), (.60, -.70, .35))), (.84, hand('rh', (.12, -.44, .28), (-.10, -.97, .20), (-.80, -.10, -.55), (.60, -.70, -.35))),
            (.26, hand('lh', (.28, -.16, .34), (-.1, .4, .9), (-.5, -.85, 0), (.7, -.6, -.4))), (.60, hand('lh', (.36, -.34, .02), (.3, -.7, .5), (-.8, -.4, -.3), (.6, -.6, -.5))), hit=[.42, .58], part='handR', reach=.45, cancel=.75)
    steps(c, 'lf', (.14, .34, .010, .240, .05), (.72, .92, 0, 0, .04)); return c
TRAY = dict(EASY, **both(((.200, -.300, .330), (-.30, .10, .95), (-.90, .30, -.10), (.70, -.65, -.40))))
@clip
def swing_tray():
    """holds a tray with both hands, lifts it over the right shoulder and brings it down flat"""
    c = act('swing_tray', 1.05, TRAY, (.26, dict(pel=(-.010, -.030, -.040), pelr=(-3, -16, 2), chest=(-6, -16, 4), head=(6, 24, 0), shl=(14, 14), shr=(16, 4))), (.42, dict(pel=(.010, -.060, .080), pelr=(10, 2, 0), chest=(16, 4, -2), head=(8, -4, 0), shl=(4, 16), shr=(4, 16))), (.54, dict(pel=(.010, -.110, .090), pelr=(18, 6, 0), chest=(24, 6, -2), head=(6, -6, 0))), (.80, dict(pel=(0, -.030, .020), pelr=(4, 0, 0), chest=(8, 0, 0))),
            (.14, hand('lh', (.090, .000, .330), (-.40, .70, .60), (-.90, -.10, -.30), (.75, -.60, .10))), (.14, hand('rh', (.270, -.020, .260), (-.15, .75, .60), (-.95, .10, .10), (.80, -.55, -.20))), (.26, hand('lh', (-.020, .300, .190), (-.45, .85, .05), (-.75, -.35, -.50), (.75, -.25, .50))), (.26, hand('rh', (.330, .270, .020), (-.10, .90, -.35), (-.95, 0, .20), (.90, -.10, .10))), (.42, hand('lh', (.150, .110, .520), (-.10, .45, .90), (-.95, -.20, 0), (.80, -.50, .10))), (.42, hand('rh', (.190, .110, .510), (-.10, .45, .90), (-.95, -.20, 0), (.80, -.50, .10))),
            (.54, both(((.185, -.200, .500), (-.05, -.35, .95), (-.95, 0, -.1), (.75, -.55, -.20)))), (.80, both(((.200, -.290, .350), (-.30, .05, .95), (-.90, .25, -.10), (.70, -.65, -.40)))), hit=[.36, .52], part='both', cancel=.72)
    steps(c, 'rf', (.14, .36, 0, .230, .05), (.70, .92, 0, 0, .04)); return c
@clip
def kick_ground():
    """on the back, on the elbows: draws the right knee up and kicks at the one who stands over him"""
    c = act('kick_ground', 1.05, {**EASY, **LIE, 'headref': 0.0}, (.20, dict(pel=(0, -.785, -.52), pelr=(-78, 0, 4), chest=(24, 0, 0), head=(30, 0, 0))), (.38, dict(pel=(0, -.755, -.50), pelr=(-84, 0, 6), chest=(30, 0, 0), head=(36, 0, 0))), (.50, dict(pel=(0, -.760, -.50), pelr=(-84, 0, 6), chest=(28, 0, 0), head=(34, 0, 0))), (.76, dict(pel=(0, -.785, -.52), pelr=(-86, 0, 0), chest=(10, 0, 0), head=(14, 0, 0))),
            (.20, both(((.33, -.36, -.13), (.30, -.10, .95), (-.15, -.40, -.90), (.70, -.20, -.70)))), (.52, both(((.33, -.36, -.13), (.30, -.10, .95), (-.15, -.40, -.90), (.70, -.20, -.70)))), hit=[.31, .46], part='footR', cancel=.80, to='lie_back'); c.hand_floor = True
    c.ch['rf'] = F((0, LIE['rf']), (.20, (-.13, .36, -.16, 14, -30, 0)), (.27, (-.12, .52, -.08, 10, -40, 0)), (.38, (-.09, .60, .16, 6, -44, 0)), (.46, (-.09, .60, .16, 6, -44, 0)), (.62, (-.13, .34, .02, 14, -30, 0)), (.82, (-.16, .05, .30, 34, -52, 0)), (.92, LIE['rf']), (1.05, LIE['rf'])); c.ch['lf'] = F((0, LIE['lf']), (.18, (.15, .04, .16, 18, -14, 0)), (.24, (.15, 0, .10, 16, 0, 0)), (.60, (.15, 0, .10, 16, 0, 0)), (.86, LIE['lf']), (1.05, LIE['lf']))
    c.ground = on_ground(lambda t: np.ones_like(t), .014, 2, TRUNK + ARMS); return c

# ================================================================ two people
TZ = 1.25
@clip
def tackle():
    """runs in low, arms round the hips of the other one, both go down; gets up again behind his feet.  Partner tackled"""
    T = 2.45; Z = .98; c = act('tackle', T, EASY, (0, dict(pel=(0, -.040, .020), pelr=(12, 0, 0), chest=(8, 0, 0), head=(0, 0, 0))), (.15, dict(pel=(0, -.150, .400), pelr=(34, 0, 0), chest=(14, 0, 0), head=(-6, 0, 0))), (.30, dict(pel=(-.02, -.280, .740), pelr=(56, 0, 6), chest=(16, 0, 0), head=(4, 24, 0))), (.48, dict(pel=(-.03, -.420, 1.060), pelr=(70, 0, 8), chest=(10, 0, 0), head=(4, 30, 0))), (.64, dict(pel=(-.03, -.530, 1.300), pelr=(80, 0, 6), chest=(2, 0, 0), head=(0, 30, 0))), (.95, dict(pel=(-.02, -.520, 1.300), pelr=(78, 0, 4), chest=(4, 0, 0), head=(-6, 16, 0))),
            (1.30, dict(pel=(0, -.430, 1.220), pelr=(66, 0, 0), chest=(8, 0, 0), head=(-10, 0, 0))), (1.62, dict(pel=(.01, -.330, 1.120), pelr=(48, 0, 2), chest=(18, 0, 0), head=(-6, 0, 0))), (1.95, dict(pel=(0, -.130, 1.020), pelr=(24, 0, 0), chest=(14, 0, 0), head=(6, 0, 0))), (2.20, dict(pel=(0, -.03, Z), pelr=(8, 0, 0), chest=(6, 0, 0), head=(8, 0, 0))), end=dict(pel=(0, 0, Z), lf=END, rf=END), hit=[.27, .40], part='both', mate='tackled', at=[0, TZ, 180]); c.meta['path'] = [[0, 0, 0], [.30, 0, .70], [.64, 0, 1.24], [1.0, 0, 1.24], [2.0, 0, Z], [T, 0, Z]]
    c.ch['lf'] = F((0, (.11, .03, -.22, 8, 34, 0)), (.09, (.11, .10, .10, 6, 26, 0)), (.18, (.12, 0, .50, 4, 0, 0)), (.32, (.12, 0, .50, 4, 34, 0)), (.44, (.14, .06, .60, 4, 58, 0)), (.60, (.24, .02, .74, 10, 78, 0)), (1.30, (.22, .01, .74, 8, 80, 0)), (1.60, (.16, .01, .72, 6, 78, 0)), (1.78, (.13, .06, .80, 8, 46, 0)), (1.92, END), (T, END)); c.ch['rf'] = F((0, (-.12, 0, .10, 10, 0, 0)), (.12, (-.12, 0, .10, 10, 34, 0)), (.24, (-.13, .10, .50, 8, 40, 0)), (.36, (-.14, .02, .78, 8, 44, 0)), (.60, (-.24, .02, .72, 10, 78, 0)), (1.10, (-.22, .01, .74, 8, 80, 0)), (1.28, (-.20, .10, .92, 12, 40, 0)), (1.42, (-.15, .02, 1.02, 18, 4, 0)), (1.50, END), (T, END)); c.k('lft', (0, (0,)), (.5, (50,)), (.65, (78,)), (1.6, (78,)), (1.9, (0,)), (T, (0,))); c.k('rft', (0, (0,)), (.4, (40,)), (.65, (78,)), (1.1, (78,)), (1.35, (0,)), (T, (0,)))
    # round the hips, down with him, then on the ground beside him
    for h, sg in (('lh', 1), ('rh', -1)):
        rest(c, h, .28, 1.46, [(0, (.17, .86, 1.36)), (.28, (.17, .86, 1.36)), (.48, (.18, .52, 1.70)), (.66, (.24, .20, 1.92)), (.86, (.27, .10, 1.84)), (1.02, (.27, .072, 1.78)), (T, (.27, .072, 1.78))], [(0, (-.75, -.15, .65)), (.48, (-.75, -.2, .6)), (.90, (-.2, -.1, 1)), (T, (-.2, -.1, 1))], p=[(0, (-.60, .20, -.75)), (.48, (-.6, .1, -.75)), (.90, (0, -1, 0)), (T, (0, -1, 0))], free=[(.15, (.36, -.18, .38), (.1, .1, 1), (-.7, -.7, 0)), (1.46, (.24, -.40, .30), (0, -.5, .85), (-.3, -.9, 0)), (1.70, (.20, -.44, .30), (-.05, -.8, .55), (-.6, -.45, -.6)), (2.05, (.25, -.52, .14), (0, -.9, .35), (-.85, -.2, -.4))], e=(.85, .1, -.4), a=.12, b=.2)
    c.hand_floor = True; return c
@clip
def tackled():
    """is taken at the hips, folds over the shoulder of the other one, down on the back"""
    T = 1.40; Z = -.36; L = shifted(LIE, Z); c = act('tackled', T, dict(EASY, headref=0.0), (.24, dict(pel=(0, -.030, -.015), pelr=(-3, 0, 0), chest=(8, 0, 0), head=(10, 0, 0))), (.36, dict(pel=(0, -.060, -.140), pelr=(4, 0, 0), chest=(30, 0, 0), head=(16, 0, 0))), (.48, dict(pel=(0, -.280, -.420), pelr=(-14, 0, 0), chest=(38, 0, 0), head=(30, 0, 0))), (.62, dict(pel=(0, -.720, -.740), pelr=(-40, 0, 0), chest=(34, 0, 0), head=(34, 0, 0))), (.76, dict(pel=(0, -.780, -.840), pelr=(-76, 0, 0), chest=(14, 0, 0), head=(26, 0, 0))), (.88, dict(pel=L['pel'], pelr=(-90, 0, 0), chest=(-3, 0, 0), head=(-8, 6, 0))), (.98, dict(head=(-18, 8, 0))),
            (.20, both(((.32, -.20, .32), (.3, .3, .9), (-.3, -.9, .2), (.75, -.5, -.4)))), (.38, both(((.24, -.24, .44), (.1, -.3, .95), (-.2, -.95, -.2), (.8, -.4, -.3)))), (.60, both(((.42, -.18, .14), (.7, -.2, .6), (-.1, -.9, .3), (.8, .2, -.6)))), (.80, both(((.47, -.20, -.08), (.7, -.7, .1), (-.5, -.3, -.8), (.9, .1, -.3)))), end=shifted(dict(LIE, headref=0.0), Z), hit=.30, to='lie_back', mate='tackle', at=[0, TZ, 180]); c.meta['path'] = [[0, 0, 0], [.30, 0, 0], [.76, 0, Z], [T, 0, Z]]; c.hand_floor = True
    c.ch['lf'] = F((0, H), (.30, H), (.44, (.130, .05, -.02, 12, -20, 0)), (.60, (.150, .22, .02, 18, -30, 0)), (.78, (.155, .10, .02, 28, -52, 0)), (.90, L['lf']), (T, L['lf'])); c.ch['rf'] = F((0, H), (.34, H), (.48, (-.130, .06, 0, 24, -16, 0)), (.64, (-.150, .20, .00, 30, -30, 0)), (.82, (-.160, .08, -.02, 36, -52, 0)), (.94, L['rf']), (T, L['rf'])); c.ground = on_ground([(0, 0), (.54, 0), (.66, 1), (T, 1)], .014, 1.6, TRUNK + ARMS); return c
CZ = .54; SH = lambda t, T: .034 * np.sin(TAU * 6 * t / T) * np.clip(1.6 * np.sin(TAU * t / T - .4), 0, 1)      # the shaking, the same for both
@clip
def collar():
    """holds somebody by the collar with both hands, face close, shakes him now and then.  Partner collared"""
    T = 3.0; c = act('collar', T, EASY, (0, dict(pel=(0, -.030, .030), pelr=(6, 0, 0), chest=(9, 0, 0), head=(6, 0, 0), shl=(8, 14), shr=(8, 14), lf=(.120, 0, .120, 6, 0, 0), rf=(-.130, 0, -.140, 26, 6, 0))), loop=True, fps=20, frame={'lh': 'world', 'rh': 'world'}, mate='collared', at=[0, CZ, 180])
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .085, 1.335, CZ - .125)); c.k(h + 'f', (-sg * .45, .62, .64)); c.k(h + 'p', (-sg * .55, -.70, .30)); c.k(h + 'e', (sg * .80, -.60, -.05)); c.add(h, lambda t: np.stack([0 * t, .3 * SH(t, T), SH(t, T)], -1))
    c.add('chest', lambda t: np.stack([50 * SH(t, T), 0 * t, 0 * t], -1)); c.add('pel', lambda t: np.stack([0 * t, 0 * t, .3 * SH(t, T)], -1)); breathe(c, 2, 1.5); c.osc('head', (3, 4, 2), 1, .2); c.osc('head', (2, 0, 0), 3); c.fem = dict(pel=(0, 0, .035), chest=(3, 0, 0)); return c
@clip
def collared():
    """is held by the collar: leans away, both hands on the wrists of the other one"""
    T = 3.0; c = act('collared', T, EASY, (0, dict(pel=(0, -.025, -.020), pelr=(-6, 0, 0), chest=(-5, 0, 0), head=(-7, 8, 5), shl=(12, 6), shr=(12, 6), lf=(.130, 0, .030, 10, 0, 0), rf=(-.125, 0, -.130, 24, 8, 0))), loop=True, fps=20, frame={'lh': 'world', 'rh': 'world'}, mate='collar', at=[0, CZ, 180])
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .165, 1.215, .150)); c.k(h + 'f', (-sg * .55, .55, .62)); c.k(h + 'p', (-sg * .70, .10, -.70)); c.k(h + 'e', (sg * .70, -.70, -.25)); c.add(h, lambda t: np.stack([0 * t, .2 * SH(t, T), -.8 * SH(t, T)], -1))
    c.add('chest', lambda t: np.stack([-90 * SH(t, T), 0 * t, 0 * t], -1)); c.add('head', lambda t: np.stack([170 * SH(t, T), 0 * t, 0 * t], -1)); c.add('pel', lambda t: np.stack([0 * t, 0 * t, -.4 * SH(t, T)], -1)); breathe(c, 3, 1.6); c.osc('head', (2, 6, 3), 1, .5); return c
AZ = .36
@clip
def arm_lock():
    """stands behind somebody: his right wrist twisted up between the shoulder blades, the left hand on his shoulder.  Partner arm_locked"""
    T = 3.0; c = act('arm_lock', T, EASY, (0, dict(pel=(.020, -.050, -.010), pelr=(5, -4, 0), chest=(10, -4, 0), head=(14, 4, 0), shl=(4, 12), shr=(4, 10), lf=(.170, 0, .100, 10, 0, 0), rf=(-.170, 0, -.170, 28, 8, 0))), loop=True, fps=20, frame={'lh': 'world', 'rh': 'world'}, mate='arm_locked', at=[0, AZ, 0]); w = TAU / T
    c.k('rh', (-.075, 1.165, AZ - .100)); c.k('rhf', (.55, .10, .83)); c.k('rhp', (.55, -.80, -.20)); c.k('rhe', (-.80, -.60, -.25)); c.k('lh', (.185, 1.330, AZ + .050)); c.k('lhf', (-.15, .10, 1)); c.k('lhp', (-.20, -.97, .1)); c.k('lhe', (.75, -.65, -.10)); c.osc('rh', (0, .010, .006), 1); c.osc('lh', (0, .006, .010), 1); c.osc('pel', (.012, 0, .006), 1, .1); breathe(c, 2, 1.4); c.osc('head', (2, 8, 0), 1, .3); return c
@clip
def arm_locked():
    """bent forward, the right arm twisted up behind the back, the left one feels for a hold"""
    T = 3.0; c = act('arm_locked', T, EASY, (0, dict(pel=(0, -.060, -.020), pelr=(16, 0, -2), chest=(12, -4, -5), headref=.8, head=(4, 10, 4), shr=(12, -6), lf=(.140, 0, .110, 8, 0, 0), rf=(-.140, 0, -.030, 22, 6, 0))), loop=True, fps=20, mate='arm_lock', at=[0, -AZ, 0])
    c.k('rh', (-.040, -.245, -.165)); c.k('rhf', (.80, .55, -.05)); c.k('rhp', (.05, -.10, -1)); c.k('rhe', (-.75, -.45, -.45)); c.k('lh', (.330, -.330, .260)); c.k('lhf', (.30, -.35, .88)); c.k('lhp', (-.25, -.95, -.05)); c.k('lhe', (.75, -.55, -.30)); c.osc('rh', (0, .012, 0), 1); c.osc('lh', (.02, .03, .02), 1, .2); c.osc('pel', (.012, .006, .006), 1, .1); c.osc('chest', (2, 2, 3), 1, .2); breathe(c, 3, 2.0); c.osc('head', (4, 7, 3), 1, .4); return c
HZ = .62; TH = 1.75
@clip
def hip_throw():
    """turns in, the hip under the other one, throws him over it; faces the way he flew.  Partner hip_thrown"""
    T = TH; tr = [[0, 0], [.10, 0], [.42, 180], [T, 180]]; c = act('hip_throw', T, EASY, (.12, dict(pel=(0, -.040, .060), pelr=(6, 20, 0), chest=(8, 16, 0))), (.30, dict(pel=(-.02, -.150, .230), pelr=(10, 110, 0), chest=(12, 16, 0))), (.44, dict(pel=(-.02, -.200, .270), pelr=(20, 186, 0), chest=(20, 4, 0))), (.62, dict(pel=(0, -.130, .250), pelr=(52, 192, 0), chest=(26, 10, 0))), (.82, dict(pel=(0, -.150, .240), pelr=(60, 204, 0), chest=(30, 24, 0))), (1.05, dict(pel=(0, -.140, .240), pelr=(46, 200, 0), chest=(26, 20, 0))), (1.36, dict(pel=(0, -.060, .220), pelr=(18, 186, 0), chest=(12, 6, 0))), (T, dict(pel=(0, 0, .200), pelr=(0, 180, 0), chest=(0, 0, 0))), turn=tr, mate='hip_thrown', at=[0, HZ, 180], hit=.62)
    for k in ('head', 'headref'): c.ch.pop(k)
    c.k('headref', 0.0); c.k('head', (0, (4, 0, 0)), (.30, (4, 20, 0)), (.62, (10, 0, 0)), (1.05, (6, -10, 0)), (T, (0, 0, 0))); c.meta['path'] = [[0, 0, 0], [.10, 0, 0], [.42, 0, .20], [T, 0, .20]]; r = lambda x, z, y=0, yaw=0, p=0: (x, y, z, yaw, p, 0)
    # right foot in between the feet of the other one, turn on it, left foot follows; stands with the back to him
    c.ch['rf'] = F((0, H), (.05, H), (.12, r(-.05, .20, .06, 10, 14)), (.19, r(.10, .38, 0, -20, 0)), (.24, r(.12, .38, 0, -60, 12)), (.40, r(.150, .20, 0, -168, 10)), (.48, r(.150, .20, 0, -170, 0)), (T, r(.150, .185, 0, -158, 0))); c.ch['lf'] = F((0, H), (.20, H), (.24, r(.12, -.02, .03, 60, 20)), (.34, r(-.06, .16, .07, 130, 16)), (.44, r(-.160, .26, 0, 186, 0)), (T, r(-.127, .242, 0, 190, 0)))
    c.k('lh', (0, H), (.12, (.18, -.06, .48)), (.30, (.10, -.02, .48)), (.62, (-.02, -.30, .44)), (.82, (.02, -.46, .34)), (1.05, (.10, -.48, .30)), (1.36, (.25, -.50, .12)), (T, H)); c.k('lhf', (0, H), (.12, (0, .2, 1)), (.62, (-.2, -.5, .85)), (1.05, (0, -.8, .55)), (T, H)); c.k('lhp', (0, H), (.12, (-.8, -.5, 0)), (.62, (-.5, -.7, -.5)), (1.05, (-.7, -.4, -.5)), (T, H))
    c.k('rh', (0, H), (.14, (-.30, -.10, .44)), (.30, (-.46, -.12, .22)), (.44, (-.46, -.20, -.16)), (.62, (-.40, -.10, -.20)), (.82, (-.34, -.20, .28)), (1.05, (-.24, -.42, .30)), (1.36, (-.26, -.50, .12)), (T, H)); c.k('rhf', (0, H), (.14, (-.2, .1, 1)), (.44, (-.3, -.2, -.9)), (.62, (-.2, -.2, -.95)), (.86, (.2, -.4, .9)), (1.05, (.1, -.8, .55)), (T, H)); c.k('rhp', (0, H), (.14, (.7, -.6, .2)), (.44, (.4, -.9, 0)), (.62, (.3, -.9, .3)), (.86, (.3, -.9, -.2)), (1.05, (.7, -.4, -.5)), (T, H)); return c
@clip
def hip_thrown():
    """goes over the hip of the other one, head first, lands flat on the back in front of him"""
    T = TH; Z = 1.66; L = shifted(LIE, Z); t0 = [0, .20, .36, .50, .64, .78, .92, 1.02, 1.12, T]; c = act('hip_thrown', T, dict(EASY, headref=0.0), end=shifted(dict(LIE, headref=0.0), Z), hit=1.04, to='lie_back', mate='hip_throw', at=[0, HZ, 180]); c.meta['path'] = [[0, 0, 0], [.30, 0, 0], [1.05, 0, Z], [T, 0, Z]]; c.hand_floor = True
    c.k('pel', *zip(t0, [(0, 0, 0), (0, -.02, .02), (0, .02, .14), (0, .16, .30), (0, .27, .52), (0, .16, .78), (0, -.30, 1.02), (0, -.70, 1.12), L['pel'], L['pel']])); c.k('pelr', *zip(t0, [(a, 0, 0) for a in (0, 6, 22, 62, 118, 180, 232, 258, 270, 270)])); c.k('chest', *zip(t0, [(a, 0, 0) for a in (0, 12, 26, 32, 30, 22, 14, 8, -2, 1)])); c.k('head', *zip(t0, [(a, b, 0) for a, b in ((0, 0), (6, 0), (16, 0), (26, 0), (30, 0), (32, 0), (30, 0), (24, 0), (-8, 4), (-15, 9))]))
    for h, sg in (('lh', 1), ('rh', -1)):
        m = lambda v: (sg * v[0], v[1], v[2]); c.k(h, (0, H), (.20, m((.24, -.16, .40))), (.50, m((.30, .02, .42))), (.78, m((.40, .16, .26))), (.98, m((.50, -.10, .06))), (1.12, LIE[h]), (T, LIE[h])); c.k(h + 'f', (0, H), (.20, m((0, .2, 1))), (.60, m((.2, .6, .8))), (.98, m((.8, -.5, 0))), (1.14, LIE[h + 'f']), (T, LIE[h + 'f'])); c.k(h + 'p', (0, H), (.20, m((-.6, -.8, 0))), (.60, m((-.4, -.6, .7))), (.98, m((-.2, -.3, -.9))), (1.14, LIE[h + 'p']), (T, LIE[h + 'p'])); c.k(h + 'e', (0, m((.45, -.8, -.45))), (.6, m((.8, -.3, -.3))), (1.0, LIE[h + 'e']), (T, LIE[h + 'e']))
    c.ch['lf'] = F((0, H), (.24, H), (.32, (.127, .02, -.02, 10, 34, 0)), (1.0, L['lf']), (T, L['lf'])); c.ch['rf'] = F((0, H), (.28, H), (.36, (-.114, .02, .03, 20, 34, 0)), (1.04, L['rf']), (T, L['rf']))
    for f, sg, b in (('lf', 1, 0), ('rf', -1, .05)): c.k(f + '2', (0, (sg * .10, -.78, 0, 8, 30)), (.50, (sg * .11, -.72, .10, 8, 40)), (.72, (sg * .12, -.60 - b, .32, 8, 40)), (.96, (sg * .14, -.70 - b, .30, 12, 30)), (T, (sg * .15, -.78, .05, 20, 20))); step(f + 'm', c, (0, 0), (.32, 0), (.44, 1), (.98, 1), (1.12, 0), (T, 0))
    c.ch['lfk'] = [(0, [0.]), (.9, [10.]), (T, [18.])]; c.ch['rfk'] = [(0, [0.]), (.9, [16.]), (T, [34.])]; c.ground = on_ground([(0, 0), (.96, 0), (1.08, 1), (T, 1)], .014, 1.6, TRUNK + ARMS); return c

# ================================================================ holding what hurts
def ache(name, T, keys, hands, **kw):
    c = act(name, T, EASY, (0, keys), loop=True, fps=20, **kw)
    for h, v in hands.items():
        for k, q in hand(h, *v).items(): c.k(k, q)
    breathe(c, 2, 1.9); life(c, .7, 4); return c
@clip
def hurt_rib(): return ache('hurt_rib', 3.2, dict(pel=(0, -.020, 0), pelr=(4, 0, 3), chest=(10, 2, -9), head=(10, 4, 4), shl=(6, 6), shr=(0, 12)), dict(lh=((.215, -.330, .130), (-.50, -.20, .85), (-.80, -.30, -.50), (.70, -.72, -.10)), rh=((-.085, -.290, .165), (-.93, .12, -.10), (-.20, .02, -.98), (.75, -.62, .10))))
@clip
def hurt_belly(): return ache('hurt_belly', 3.0, dict(pel=(0, -.045, -.030), pelr=(14, 0, 0), chest=(20, 0, 0), head=(20, 0, 0), shl=(4, 12), shr=(4, 12)), dict(lh=(BELLY[0], *BELLY[1:]), rh=((.075, -.330, .235), (-.96, .12, .10), (-.10, -.05, -1), (.85, -.35, -.30))))
@clip
def hurt_head():
    """one hand on the forehead, the other one holds the elbow"""
    c = ache('hurt_head', 3.6, dict(pel=(0, -.015, 0), pelr=(3, 0, 1), chest=(10, 0, 2), head=(17, 0, 7), shr=(4, 10)), dict(lh=((-.115, -.300, .270), (-.90, .20, .10), (.10, .92, -.30), (.80, -.55, -.10))), frame={'lh': 'chest', 'rh': 'head'})
    for k, v in hand('rh', (.090, .075, .150), (-.35, .92, -.15), (-.35, .0, -.93), (.45, -.88, .25)).items(): c.k(k, v)
    c.osc('head', (2, 5, 3), 1, .1); return c
@clip
def hurt_knee():
    """bent over, both hands round the right knee, the weight on the left leg"""
    c = ache('hurt_knee', 3.0, dict(pel=(.055, -.090, -.090), pelr=(38, 0, -3), chest=(24, -4, 2), head=(14, 0, 0), lf=(.120, 0, -.030, 10, 0, 0), rf=(-.130, .012, .120, 14, 26, 0)), {}, frame={'lh': 'world', 'rh': 'world'})
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (-.130 + sg * .085, .560, .195)); c.k(h + 'f', (-sg * .35, -.70, .62)); c.k(h + 'p', (-sg * .92, .05, -.35)); c.k(h + 'e', (sg * .85, -.10, -.50)); c.osc(h, (0, .010, .004), 2, .1)
    c.fem = dict(pelr=(6, 0, 0), chest=(5, 0, 0)); c.osc('pel', (.006, .008, 0), 2, .1); return c
@clip
def hop_leg():
    """hops on the left leg, both hands round the right shin; 0.75 m/s"""
    T = .62; v = .75; c = act('hop_leg', T, EASY, loop=True, fps=30, speed=v); u = lambda t: np.mod(t / T, 1); air = lambda t: np.clip((u(t) - .46) / .54, 0, 1)
    c.k('pel', (.045, -.055, -.02)); c.add('pel', lambda t: np.stack([0 * t, np.where(u(t) < .46, -.055 * np.sin(np.pi * u(t) / .46), .085 * np.sin(np.pi * air(t))), 0 * t], -1)); c.k('pelr', (6, 0, -5)); c.osc('pelr', (5, 0, 0), 1, .1); c.k('chest', (18, 0, 4)); c.osc('chest', (-5, 0, 0), 1, .15); c.k('head', (4, 0, 0)); c.osc('head', (3, 0, 0), 1, .3)
    s = v * T * .46; c.k('lf', (.070, 0, -.01, 8, 0, 0)); c.add('lf', lambda t: np.stack([0 * t, .055 * np.sin(np.pi * air(t)), np.where(u(t) < .46, .5 - u(t) / .46, -.5 + smooth(air(t))) * s, 0 * t, np.where(u(t) < .46, 26 * smooth(u(t), .26, .46), 26 * (1 - smooth(air(t), 0, .7))), 0 * t], -1))
    c.k('rf', H); c.k('rf2', (-.075, -.300, .200, 6, 34)); c.k('rfm', 1.0); c.k('rfk', 14.0)
    for h, sg, dy in (('lh', 1, -.02), ('rh', -1, .03)): c.frame[h] = 'pelvis'; c.k(h, (-.100 + sg * .075, .010 + dy, .390)); c.k(h + 'f', (-sg * .60, -.45, .55)); c.k(h + 'p', (-sg * .55, .10, -.82)); c.k(h + 'e', (sg * .85, -.45, -.30))
    c.meta['strike'] = [0.0]; return c
