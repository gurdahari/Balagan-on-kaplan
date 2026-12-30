"""Clips, part 11: two or more people: walking arm in arm, pulling, holding back, supporting, a kiss on the cheek, a whisper, taking what is handed over.

at = where the partner stands, [x, z, degrees] seen from this person; both start with the same phase.  Walks for two have the same length and stride for everybody, so that a couple stays in step.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, TAU
from clips_author import clip, H, B, breathe, life, step, prop, rods
from clips_fight import act, moving
from clips_hurt import E, EASY, steps, hand, both, bare, home
from clips_daily import arm

def stroll(name, speed=1.0, cycle=1.16, src='walk_neutral_01', **g): c = moving(name, src, speed, 0, cycle=cycle, **dict(dict(swing=.8), **g)); c.meta.pop('hipYaw', 0); c.k('headref', .9); return c
def put(c, h, *v, frame='chest'):
    """one hand, written for the left side"""
    c.frame[h] = frame
    for k, q in hand(h, *v).items(): c.k(k, q)
    return c
AX = .43
@clip
def walk_arm_l():
    """arm in arm: the own left arm is bent, the partner at the own left has a hand on it"""
    c = stroll('walk_arm_l'); c.meta.update(mate='walk_arm_r', at=[AX, 0, 0]); put(c, 'lh', (.090, -.345, .225), (-.90, .10, .42), (-.25, -.30, -.92), (.62, -.76, -.18)); c.osc('lh', (.004, .006, .006), 2, .1); c.k('head', (0, 9, 0)); c.osc('head', (1, 11, 0), 1, .2); return c
@clip
def walk_arm_r():
    """the partner at the own right offers an arm: the right hand lies on his forearm, the head leans over a little"""
    c = stroll('walk_arm_r'); c.meta.update(mate='walk_arm_l', at=[-AX, 0, 0]); put(c, 'rh', (.300, -.290, .185), (.55, -.10, .83), (-.10, -.97, .20), (.25, -.85, -.45)); c.osc('rh', (.004, .006, .006), 2, .1); c.k('chest', (1, 0, 2)); c.k('head', (1, -8, 6)); c.osc('head', (1, 10, 1), 1, .2); return c
HX = .40
@clip
def walk_hug_l():
    """the own left arm round the shoulders of the partner"""
    c = stroll('walk_hug_l'); c.meta.update(mate='walk_hug_r', at=[HX, 0, 0]); put(c, 'lh', (.560, -.010, .030), (.36, -.55, .76), (-.60, -.66, -.45), (.10, -.45, -1), frame='up'); c.k('shl', (8, 0)); c.k('chest', (2, 3, 2)); c.k('head', (2, 12, -4)); c.osc('head', (1, 10, 0), 1, .2); return c
@clip
def walk_hug_r():
    """under the arm of the partner, the own right arm round his waist"""
    c = stroll('walk_hug_r'); c.meta.update(mate='walk_hug_l', at=[-HX, 0, 0]); put(c, 'rh', (.480, -.400, -.120), (.80, .05, .55), (-.40, 0, .92), (.45, -.55, -.75), frame='up'); c.k('shr', (0, -6)); c.k('chest', (2, 0, 4)); c.k('head', (2, -10, 10)); c.osc('head', (1, 8, 1), 1, .2); return c
PZ_ = .88; PV = 1.25
@clip
def pull_along():
    """walks ahead and pulls somebody by the hand, looks back over the right shoulder"""
    c = stroll('pull_along', PV, 1.02, 'walk_fast_01', lean=6); c.meta.update(mate='pulled_along', at=[-.06, -PZ_, 0]); put(c, 'rh', (.200, .985, -.430), (.10, -.55, -.83), (-.75, .35, -.55), (.55, -.20, -.80), frame='world'); c.osc('rh', (0, .010, .014), 2, .15); c.k('shr', (0, -14)); c.k('chest', (4, -14, 0)); c.k('head', (4, -20, 0)); c.osc('head', (3, 26, 0), 1, .55); return c
@clip
def pulled_along():
    """is pulled by the left hand, leans back, not quite convinced"""
    c = stroll('pulled_along', PV, 1.02, 'walk_fast_01', lean=-6, swing=.7); c.meta.update(mate='pull_along', at=[.06, PZ_, 0]); put(c, 'lh', (.140, 1.005, PZ_ - .440), (-.05, .15, .98), (-.90, -.35, .10), (.60, -.75, -.20), frame='world'); c.osc('lh', (0, .010, .014), 2, .15); c.k('shl', (4, 16)); c.k('chest', (-2, 14, 0)); c.k('head', (3, 4, 3)); c.osc('head', (3, 5, 3), 1, .3); return c
BZ = .31
@clip
def hold_back():
    """from behind both arms round the chest of somebody who wants to fight, leans against him"""
    T = 3.2; c = act('hold_back', T, EASY, (0, dict(pel=(0, -.075, -.030), pelr=(-3, 0, 0), chest=(6, 0, 0), head=(4, 14, 8), shl=(4, 18), shr=(4, 18), lf=(.180, 0, .070, 12, 0, 0), rf=(-.180, 0, -.260, 34, 8, 0))), loop=True, fps=20, frame={'lh': 'world', 'rh': 'world'}, mate='held_back', at=[0, BZ, 0])
    for h, sg, d in (('lh', 1, .035), ('rh', -1, -.035)): c.k(h, (sg * .070, 1.120 + d, BZ + .235)); c.k(h + 'f', (-sg * .97, .05, .10)); c.k(h + 'p', (-sg * .08, 0, -1)); c.k(h + 'e', (sg * .92, -.35, .05)); c.osc(h, (0, .004, .022), 2, .10)
    c.osc('pel', (.012, 0, .012), 1, .2); c.osc('pel', (0, 0, .012), 2, .12); c.osc('chest', (2.5, 0, 0), 2, .12); breathe(c, 2, 1.4); c.osc('head', (3, 4, 2), 1, .3); c.fem = dict(pel=(0, 0, .030), chest=(3, 0, 0)); return c
@clip
def held_back():
    """leans into the arms that hold him, stabs the air with a finger, tries to loosen the grip with the left hand"""
    T = 3.2; c = act('held_back', T, EASY, (0, dict(pel=(0, -.050, .020), pelr=(9, 0, 0), chest=(13, 0, 0), head=(-2, 0, 0), shr=(6, 14), lf=(.150, 0, -.120, 12, 6, 0), rf=(-.150, 0, .120, 16, 0, 0))), loop=True, fps=24, frame={'lh': 'chest', 'rh': 'up'}, mate='hold_back', at=[0, -BZ, 0])
    for k, v in hand('rh', (.200, .100, .480), (-.05, .15, 1), (-.45, -.88, .10), (.75, -.62, -.10)).items(): c.k(k, v)
    for k, v in hand('lh', (.150, -.250, .235), (-.80, -.25, .45), (-.10, -.45, -.88), (.80, -.55, -.10)).items(): c.k(k, v)
    j = lambda t: np.clip(np.sin(TAU * t / T + .3) * 1.5, 0, 1); c.add('rh', lambda t: j(t)[:, None] * np.stack([.02 * np.sin(TAU * 5 * t / T), .05 * np.sin(TAU * 10 * t / T), .05 * np.sin(TAU * 10 * t / T + .8)], -1)); c.add('rh', lambda t: (1 - j(t))[:, None] * np.stack([-.06 + 0 * t, -.10 + 0 * t, -.05 + 0 * t], -1)); c.osc('pel', (.012, 0, .012), 1, .2); c.osc('pel', (0, 0, .020), 2, .10); c.osc('chest', (3, 0, 0), 2, .10); c.osc('chest', (0, 6, 2), 1, .1); c.osc('head', (3, 5, 2), 1, .15); c.osc('head', (3, 0, 0), 4, .1); breathe(c, 4, 1.6); return c
SX = .40; SV = .60; SC = 1.36
@clip
def walk_support():
    """carries half the weight of a friend at the own left: arm round his waist, his wrist in the right hand"""
    c = stroll('walk_support', SV, SC, 'walk_slow_01', lean=5, drop=.02); c.meta.update(mate='walk_supported', at=[SX, 0, 0]); put(c, 'lh', (.500, -.430, -.110), (.80, .10, .55), (-.35, 0, .94), (.45, -.55, -.75), frame='up'); put(c, 'rh', (.150, -.070, .175), (-.40, .80, .10), (-.35, .10, -.93), (.62, -.75, .15), frame='up'); c.k('chest', (6, 0, 4)); c.k('head', (6, 14, 0)); c.osc('head', (2, 9, 0), 1, .2); return c
@clip
def walk_supported():
    """hurt, limps on the right leg, the right arm over the shoulders of the friend at the own right"""
    c = stroll('walk_supported', SV, SC, 'walk_slow_01', lean=4); c.meta.update(mate='walk_support', at=[-SX, 0, 0]); put(c, 'rh', (.560, -.045, .165), (-.10, -.62, .75), (-.30, -.70, -.60), (.20, -.40, -1), frame='up'); put(c, 'lh', (.105, -.385, .200), (-.96, -.12, .12), (-.10, .05, -1), (.85, -.35, -.35)); c.k('shr', (12, 0)); c.k('chest', (12, 0, 4)); c.k('head', (16, -4, 6)); c.osc('head', (5, 5, 2), 1, .3); c.osc('chest', (3, 0, 2), 1, .1)
    # no weight on the right foot: the body drops to the left side of the step, the right knee stays stiff
    c.osc('pel', (0, .016, 0), 1, .02); c.osc('pelr', (0, 0, 4), 1, .02); return c

# ---------------------------------------------------------------- standing
KZ = .56
@clip
def cheek_kiss():
    """hello or goodbye: a hand on the arm of the other one, right cheek against right cheek; both play it"""
    T = 2.0; A = dict(pel=(.030, -.012, .075), pelr=(8, 2, 0), chest=(12, 4, 0), head=(3, 14, -7)); c = act('cheek_kiss', T, EASY, (.62, A), (1.02, dict(A, head=(4, 17, -8))), (1.45, dict(pel=(.010, -.005, .020), pelr=(2, 0, 0), chest=(3, 0, 0), head=(2, 2, 0))), (.50, {**hand('rh', (.185, -.210, .370), (-.30, .15, .94), (-.90, -.35, -.20), (.70, -.70, -.10)), **hand('lh', (.215, -.120, .380), (-.20, .30, .93), (-.65, -.70, .10), (.80, -.55, -.15))}), (1.05, {**hand('rh', (.185, -.210, .370), (-.30, .15, .94), (-.90, -.35, -.20), (.70, -.70, -.10)), **hand('lh', (.215, -.120, .380), (-.20, .30, .93), (-.65, -.70, .10), (.80, -.55, -.15))}),
        (1.42, both(((.26, -.40, .24), (0, -.4, .9), (-.7, -.7, 0), (.65, -.65, -.4)))), frame={'lh': 'up', 'rh': 'up'}, mate='cheek_kiss', at=[0, KZ, 180], hit=.80); steps(c, 'rf', (.10, .36, 0, .150, .035), (1.20, 1.50, 0, 0, .03)); return c
WZ = .40
@clip
def whisper():
    """says something into the right ear of somebody who stands in front of him, looking to the own right; a hand hides the mouth"""
    T = 3.6; c = act('whisper', T, EASY, (0, dict(pel=(0, -.010, .030), pelr=(6, 0, 0), chest=(11, 0, 0), head=(6, 4, -3), shr=(4, 10), rf=(-.114, 0, .060, 20, 0, 0))), loop=True, fps=20, frame={'lh': 'chest', 'rh': 'head'}, mate='whispered', at=[0, WZ, -90])
    for k, v in hand('rh', (.085, -.115, .150), (-.10, .95, .30), (-.95, .10, .28), (.55, -.82, .10)).items(): c.k(k, v)
    breathe(c, 1, 1); c.osc('head', (1.5, 2.5, 1.5), 2, .1); c.osc('head', (1.2, 0, 0), 7); c.osc('pel', (.004, 0, .006), 1); return c
@clip
def whispered():
    """is told something into the right ear: bends the head over, looks at nothing, nods, the eyes get bigger"""
    T = 3.6; c = act('whispered', T, EASY, (0, dict(pel=(-.020, 0, 0), pelr=(1, 0, 3), chest=(3, -5, 4), head=(5, -4, 9))), loop=True, fps=20, mate='whisper', at=[-WZ, 0, 90]); breathe(c, 1, 1); life(c, .6, 8); c.add('head', lambda t: np.stack([3.5 * np.sin(TAU * 4 * t / T) * np.clip(1.6 * np.sin(TAU * t / T), 0, 1), 5 * np.sin(TAU * t / T + 2), 0 * t], -1)); return c
@clip
def share_sound_l():
    """one song, two ears: heads together towards the own left, both nod with the beat; the left hand holds the phone low between them"""
    T = 4.0; c = act('share_sound_l', T, EASY, (0, dict(pel=(.020, -.010, 0), pelr=(1, 4, -3), chest=(6, 6, -5), head=(12, 12, -11))), loop=True, fps=20, mate='share_sound_r', at=[.40, 0, 0])
    for k, v in hand('lh', (.170, -.330, .270), (-.10, .45, .88), (-.75, .60, -.20), (.60, -.78, -.18)).items(): c.k(k, v)
    c.osc('head', (4.5, 0, 0), 8); c.osc('chest', (1.2, 0, 0), 8, .05); c.osc('pel', (.008, 0, 0), 2); c.osc('pel', (0, .005, 0), 8, .3); c.osc('pelr', (0, 0, 1.5), 2, .1); c.osc('lh', (0, .006, .003), 8, .1); return c
@clip
def selfie_lean_l():
    """leans in to the one at the own left who takes the picture, chin up, two fingers in the air"""
    T = 2.4; c = act('selfie_lean_l', T, EASY, (0, dict(pel=(.060, -.030, .010), pelr=(3, 8, -7), chest=(7, 8, -9), head=(-5, 2, -9), rf=(-.150, 0, .010, 20, 10, 0))), loop=True, fps=12, frame={'lh': 'up', 'rh': 'up'}, at=[.44, 0, 0])
    for k, v in {**hand('rh', (.255, -.010, .270), (-.10, .98, .10), (-.15, .10, .98), (.55, -.82, 0)), **hand('lh', (.330, -.160, -.060), (.70, -.20, .60), (-.40, -.50, -.75), (.55, -.55, -.60))}.items(): c.k(k, v)
    breathe(c, 1, .8); c.osc('head', (1, 3, 2), 1, .1); c.osc('rh', (.006, .008, 0), 2); c.osc('pel', (.006, 0, 0), 1); return c
@clip
def take_hand():
    """takes something from somebody who plays `give` 1.05 m away; the thing is in the hand from `hit` on"""
    T = 1.6; O = ((.075, -.225, .470), (-.10, .10, 1), (-.45, .88, 0), (.45, -.88, -.05)); c = act('take_hand', T, EASY, (.52, dict(pel=(0, -.012, .040), pelr=(3, 7, 0), chest=(6, 8, -1), head=(9, 0, 0))), (.86, dict(pel=(0, -.012, .035), pelr=(3, 6, 0), chest=(6, 7, -1), head=(13, 0, 0))), (1.15, dict(head=(14, -4, 0))), (1.40, dict(head=(2, 0, 0))), (.30, hand('rh', (.22, -.34, .30), (0, 0, 1), (-.8, .6, 0), (.5, -.85, -.2))), (.56, hand('rh', *O)), (.74, hand('rh', *O)), (1.10, hand('rh', (.150, -.270, .300), (-.15, .15, .97), (-.80, .60, 0), (.55, -.82, -.15))), frame={'lh': 'up', 'rh': 'up'}, hit=.62, mate='give', at=[0, 1.05, 180]); return prop(c, 'item', 'handR', time=.80)
