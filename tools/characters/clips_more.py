"""Step 2c: more hand-keyed clips for street life (chanting, filming, busking, cleaning, repairing, cycling, news crews ...).

Same kit and conventions as clips_author.py: metres / degrees for the reference man, +X own left, +Y up, +Z forward.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, TAU
from clips_author import clip, H, B, breathe, life, prop, step, rods, on_ground, held_pole, walking, MOUTH, tilt_axis
SH = 1.418                                      # height of the point between the shoulder joints (origin of the chest frame)
def both(c, ch, l, *more):
    """key a hand channel for both sides at once, mirrored: values are written for the left hand"""
    m = lambda v: v if isinstance(v, str) else tuple(np.array(v, float) * [-1, 1, 1])
    keys = [l, *more]
    if len(keys) == 1 and not (isinstance(keys[0], tuple) and len(keys[0]) == 2 and np.ndim(keys[0][1]) > 0): keys = [(0., keys[0])]
    c.k('lh' + ch, *keys); c.k('rh' + ch, *[(t, m(v)) for t, v in keys]); return c

# ================================================================ demonstrators
@clip
def chant():
    """right fist pumping, one shout per pump"""
    T = 1.5; c = Clip('chant', T, 24, True, frame={'lh': 'chest', 'rh': 'up'}); up = lambda t: smooth(.5 - .5 * np.cos(2 * TAU * t / T), .02, .90)
    lo, hi = np.array([-.265, .115, .20]), np.array([-.215, .445, .13]); c.k('rh', (0., 0, 0)); c.add('rh', lambda t: lo + (hi - lo) * up(t)[:, None]); c.k('rhf', (0., 0, 0)); c.add('rhf', lambda t: np.array([.10, 1, .16]) + np.array([.02, 0, -.12]) * up(t)[:, None]); c.k('rhp', (.62, .05, .60)); c.k('rhe', (-.80, -.70, .05))
    c.k('lh', (.255, -.40, .16)); c.k('lhf', (-.10, -.55, .85)); c.k('lhp', (-.95, .1, -.1)); c.osc('lh', (.01, .035, .025), 2, .30)
    c.k('pel', (0, -.022, .01)); c.osc('pel', (0, .016, .004), 2, -.22); c.osc('pel', (.018, 0, 0), 1, .05); c.osc('pelr', (0, 3, -1.2), 1, .05); c.k('chest', (1, 4, 2)); c.osc('chest', (-3, 0, 0), 2, -.20); c.osc('chest', (0, 3, 1.5), 1, .1); c.k('head', (-5, 0, 0)); c.osc('head', (-4, 0, 0), 2, -.18); c.osc('head', (0, 6, 1), 1, .2); return c
@clip
def shout():
    """calling with cupped hands"""
    T = 2.6; c = Clip('shout', T, 24, True, frame={'lh': 'head', 'rh': 'head', 'lhe': 'chest', 'rhe': 'chest'}); burst = lambda t: smooth(np.mod(t, T / 2), .10, .28) * (1 - smooth(np.mod(t, T / 2), .72, 1.05))
    both(c, '', (.098, -.055, .070)); both(c, 'f', (-.10, .56, .82)); both(c, 'p', (-1, .05, .12)); both(c, 'e', (.72, -.72, .0))
    c.k('pel', (0, -.015, 0)); c.add('pel', lambda t: np.stack([0 * t, -.012 * burst(t), .030 * burst(t)], -1)); c.k('chest', (-4, 0, 0)); c.add('chest', lambda t: np.stack([9 * burst(t), 0 * t, 0 * t], -1)); c.k('headref', .8); c.k('head', (-7, 0, 0)); c.add('head', lambda t: np.stack([-5 * burst(t) + .8 * burst(t) * np.sin(TAU * 7 * t), 0 * t, 0 * t], -1)); c.osc('head', (0, 9, 0), 1, .1); c.osc('chest', (0, 5, 0), 1, .08); return c
@clip
def film():
    """filming with the phone held sideways in both hands, slowly panning"""
    T = 5.0; c = Clip('film', T, 20, True, frame={'lh': 'chest', 'rh': 'chest'}); both(c, '', (.128, .075, .335)); both(c, 'f', (-.10, .86, .42)); both(c, 'p', (-.90, -.05, .28)); both(c, 'e', (.62, -.80, -.1))
    c.k('pel', (0, -.012, 0)); c.osc('pelr', (0, 7, 0), 1, .05); c.k('chest', (-2, 0, 0)); c.osc('chest', (0, 8, 0), 1); c.osc('chest', (1.2, 0, .8), 1, .3); breathe(c, 2, .6); c.osc('pel', (.012, 0, .004), 1, .2); c.k('headref', 0.0); c.k('head', (5, 0, 0)); c.osc('head', (.8, 1.5, .8), 2, .4)
    return prop(c, 'phone', 'handR', mid=(0, .035, .012), up=(1, 0, 0), fwd=(0, 0, 1))
@clip
def brace():
    """holding out against a water jet from the front"""
    T = 3.0; c = Clip('brace', T, 24, True, frame={'lh': 'chest', 'rh': 'chest'}); c.k('pel', (0, -.13, .02)); c.k('pelr', (18, 10, 0)); c.k('chest', (16, 6, -3)); c.k('headref', .75); c.k('head', (24, 26, 8))
    c.k('lh', (-.055, .275, .285)); c.k('lhf', (-.74, .66, -.10)); c.k('lhp', (.15, .12, 1)); c.k('lhe', (.90, -.10, .40)); c.k('rh', (.03, .150, .345)); c.k('rhf', (.80, .60, .0)); c.k('rhp', (.05, -.10, 1)); c.k('rhe', (-.88, -.35, .35))
    c.k('lf', (.13, 0, .24, 8, 0, 0)); c.k('rf', (-.16, 0, -.30, 30, 14, 0)); c.k('lfk', 4.0)
    for n, a, p in ((5, 1.0, .0), (8, .8, .3), (13, .45, .7)): c.osc('chest', (.9 * a, 1.1 * a, .5 * a), n, p); c.osc('pel', (.003 * a, .002 * a, .005 * a), n, p + .2); c.osc('head', (1.0 * a, 1.2 * a, .6 * a), n, p + .1); c.osc('lh', (.003 * a, .005 * a, .003 * a), n, p + .3); c.osc('rh', (.003 * a, .005 * a, .003 * a), n, p + .5)
    c.osc('pel', (0, .010, -.028), 1); c.osc('chest', (-3, 2, 0), 1, .05); return c
@clip
def cover_nose():
    """bad smell or gas: right hand over nose and mouth, left hand fans the air away"""
    T = 2.4; c = Clip('cover_nose', T, 24, True, frame={'lh': 'up', 'rh': 'head', 'rhe': 'chest'}); c.k('rh', (-.088, -.045, .150)); c.k('rhf', (.74, .66, .02)); c.k('rhp', (.35, -.25, -.90)); c.k('rhe', (-.62, -.80, .0))
    c.k('lh', (.13, .135, .39)); c.osc('lh', (.085, -.012, .022), 4); c.k('lhf', (-.30, .78, .52)); c.osc('lhf', (.42, 0, -.10), 4, -.10); c.k('lhp', (-.45, -.15, -.85)); c.osc('lhp', (-.1, 0, .3), 4, -.1); c.k('lhe', (.70, -.75, .0))
    c.k('pel', (0, -.03, -.03)); c.k('pelr', (3, -6, 0)); c.k('chest', (9, -8, 2)); c.k('headref', .9); c.k('head', (11, -15, 7)); c.osc('head', (2, 4, 1), 1); c.osc('chest', (1.5, 2, 0), 1, .1); c.osc('chest', (.5, .8, 0), 4, .1); c.osc('pel', (.012, .004, 0), 1, .3); return c
@clip
def block():
    """arms spread, nobody passes"""
    T = 3.0; c = Clip('block', T, 20, True, frame={'lh': 'up', 'rh': 'up'}); both(c, '', (.515, -.075, .13)); both(c, 'f', (.80, .42, .42)); both(c, 'p', (.12, -.30, .95)); both(c, 'e', (.35, -.90, -.25))
    c.k('pel', (0, -.055, .01)); c.k('pelr', (3, 0, 0)); c.k('chest', (4, 0, 0)); c.k('headref', 1.0); c.k('head', (2, 0, 0)); c.k('lf', (.20, 0, .02, 16, 0, 0)); c.k('rf', (-.21, 0, .0, 20, 0, 0))
    c.osc('pel', (.050, 0, 0), 1); c.osc('pel', (0, .010, 0), 2, .25); c.osc('pelr', (0, 4, 1.5), 1, .05); c.osc('chest', (0, 5, -2.5), 1, .1); c.osc('head', (0, -6, 0), 1, .1); c.osc('lh', (.01, .035, 0), 1, .2); c.osc('rh', (.01, -.035, 0), 1, .2); breathe(c, 2, .6); return c
@clip
def stop_hand():
    """police or road worker: stop!"""
    T = 3.0; c = Clip('stop_hand', T, 20, True, frame={'lh': 'pelvis', 'rh': 'up', 'lhe': 'chest'}); c.k('rh', (-.145, .055, .515)); c.k('rhf', (.03, 1, .06)); c.k('rhp', (.05, -.02, 1)); c.k('rhe', (-.60, -.80, .0))
    c.k('lh', (.205, .045, .015)); c.k('lhf', (-.55, -.45, .70)); c.k('lhp', (-.75, .10, -.62)); c.k('lhe', (.85, -.1, -.55)); c.k('pel', (0, -.012, .01)); c.k('pelr', (1, 6, 0)); c.k('chest', (0, 7, 0)); c.k('headref', 1.0); c.k('head', (2, 0, 0)); c.k('rf', (-.144, 0, .13, 14, 0, 0)); c.k('lf', (.12, 0, -.07, 26, 0, 0))
    breathe(c, 1, .9); c.osc('rh', (.003, .006, .004), 1, .1); c.osc('rh', (-.002, .003, 0), 2, .4); c.osc('head', (1, 7, 0), 1, .2); return c
@clip
def arms_crossed():
    T = 4.0; c = Clip('arms_crossed', T, 20, True); crossed(c); c.k('pel', (0, -.014, 0)); c.k('pelr', (0, 3, -2)); c.k('chest', (-2, 0, 1)); c.k('head', (2, 0, 0)); breathe(c, 1, 1.1); life(c, .8, 31); c.osc('head', (0, 13, 1), 1, .1); return c
def crossed(c):
    """right hand under the left upper arm, left hand on the right upper arm"""
    c.k('rh', (.075, -.262, .175)); c.k('rhf', (.93, .16, -.25)); c.k('rhp', (-.10, .10, -1)); c.k('rhe', (-.70, -.70, .10)); c.k('lh', (-.105, -.215, .232)); c.k('lhf', (-.90, .28, -.22)); c.k('lhp', (.05, -.15, -1)); c.k('lhe', (.70, -.72, .15)); return c
@clip
def lean_wall():
    """back against a wall, left sole on the wall, arms crossed; `wall` = distance of the wall behind the origin"""
    T = 5.0; c = Clip('lean_wall', T, 20, True); crossed(c); c.meta['wall'] = .30; c.k('pel', (0, -.055, -.115)); c.k('pelr', (-9, 0, 0)); c.k('chest', (5, 0, 0)); c.k('headref', .9); c.k('head', (3, 0, 0))
    c.k('rf', (-.115, 0, .13, 14, 0, 0)); c.k('lf', (.105, .30, -.425, 4, 88, 0)); c.k('lft', 0.0); breathe(c, 1, 1.1); c.osc('head', (1.5, 17, 1.5), 1, .1); c.osc('head', (0, 5, 0), 2, .3); c.osc('lfk', (3.0,), 1, .2)
    c.props = lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-.9, 0, -.7]), np.array([.9, 2.1, -.30]), (150, 135, 110)); return c

# ================================================================ meeting people
@clip
def give():
    """hands something over; `hit` = the other person can take it"""
    T = 1.6; c = Clip('give', T, 24, frame={'lh': 'up', 'rh': 'up'}, hit=.60, partner=1.05); c.k('headref', 1.0); c.k('pel', (0, (0, 0, 0)), (.50, (0, -.015, .045)), (1.0, (0, -.015, .045)), (T, (0, 0, 0))); c.k('pelr', (0, (0, 0, 0)), (.50, (3, 8, 0)), (1.0, (3, 8, 0)), (T, (0, 0, 0)))
    c.k('chest', (0, (0, 0, 0)), (.50, (7, 9, -1)), (1.0, (7, 9, -1)), (T, (0, 0, 0))); c.k('head', (0, (0, 0, 0)), (.35, (8, 0, 0)), (.62, (3, 0, 0)), (.80, (8, 0, 0)), (1.1, (0, 0, 0)), (T, (0, 0, 0)))
    c.k('rh', (0, H), (.22, (-.25, -.33, .20)), (.52, (-.075, -.215, .475)), (.60, (-.07, -.205, .485)), (1.0, (-.07, -.205, .485)), (1.25, (-.22, -.36, .26)), (T, H)); c.k('rhf', (0, H), (.22, (0, -.10, 1)), (.52, (.10, .08, 1)), (1.0, (.10, .08, 1)), (1.25, (.05, -.35, .9)), (T, H)); c.k('rhp', (0, H), (.22, (.80, .55, 0)), (.52, (.45, .90, 0)), (1.0, (.45, .90, 0)), (1.25, (.9, .2, 0)), (T, H))
    c.k('rhe', (0, (-.45, -.8, -.45)), (.5, (-.45, -.88, -.05)), (1.0, (-.45, -.88, -.05)), (T, (-.45, -.8, -.45))); c.k('rf', (0, H), (.14, H), (.28, (-.14, .045, .10, 18, 10, 0)), (.42, (-.135, 0, .16, 14, 0, 0)), (1.02, (-.135, 0, .16, 14, 0, 0)), (1.18, (-.14, .04, .10, 18, 8, 0)), (1.34, H), (T, H)); c.k('lf', H); return prop(c, 'item', 'handR', time=.60)
@clip
def high_five():
    """two people `partner` metres apart, the palms meet halfway above eye level"""
    T = 1.2; c = Clip('high_five', T, 30, frame={'rh': 'world', 'rh2': 'up'}, hit=.44, partner=.86); c.k('headref', 1.0); c.k('pel', (0, (0, 0, 0)), (.20, (-.01, -.03, -.02)), (.42, (0, .004, .045)), (.60, (0, 0, .03)), (T, (0, 0, 0))); c.k('pelr', (0, (0, 0, 0)), (.20, (0, -10, 0)), (.43, (2, 12, 0)), (.60, (1, 8, 0)), (T, (0, 0, 0)))
    c.k('chest', (0, (0, 0, 0)), (.20, (-5, -14, 4)), (.43, (4, 14, -7)), (.60, (2, 8, -3)), (T, (0, 0, 0))); c.k('head', (0, (0, 0, 0)), (.22, (-10, 0, 0)), (.5, (-8, 0, 0)), (T, (0, 0, 0)))
    c.k('rh', (0, (-.02, 1.70, .395)), (T, (-.02, 1.70, .395))); c.k('rhf', (0, (.05, 1, .12)), (T, (.05, 1, .12))); c.k('rhp', (0, (.02, -.1, 1)), (T, (.02, -.1, 1))); c.k('rh2', (0, H), (.21, (-.30, .28, .0)), (.52, (-.22, .30, .28)), (.70, (-.30, .06, .26)), (.95, (-.27, -.42, .14)), (T, H)); c.k('rh2f', (0, H), (.21, (-.1, 1, -.25)), (.52, (0, 1, .1)), (.70, (0, .8, .5)), (.95, (0, -.6, .7)), (T, H)); c.k('rh2p', (0, H), (.21, (.3, .2, 1)), (.52, (.1, -.1, 1)), (.70, (.4, -.6, .6)), (.95, (.9, -.4, 0)), (T, H))
    step('rhm', c, (0, 1), (.22, 1), (.42, 0), (.47, 0), (.60, 1), (T, 1)); c.k('rhe', (0, (-.45, -.8, -.45)), (.22, (-.85, -.5, -.1)), (.45, (-.75, -.65, .1)), (.7, (-.7, -.7, -.1)), (T, (-.45, -.8, -.45))); c.k('lh', (0, H), (.22, (.27, -.45, .14)), (.45, (.30, -.50, -.04)), (T, H)); return c
@clip
def use():
    """presses a button, pays at a counter, rings a bell; `contact` = finger tip"""
    T = 1.15; c = Clip('use', T, 24, frame={'rh': 'world', 'rh2': 'up'}, hit=.42, contact=dict(x=-.10, y=1.17, z=.56)); c.k('headref', 1.0); c.k('pel', (0, (0, 0, 0)), (.40, (0, -.01, .02)), (.62, (0, -.01, .02)), (T, (0, 0, 0))); c.k('chest', (0, (0, 0, 0)), (.40, (4, 8, -1)), (.62, (4, 8, -1)), (T, (0, 0, 0))); c.k('head', (0, (0, 0, 0)), (.28, (13, 0, 0)), (.60, (14, 0, 0)), (T, (0, 0, 0)))
    c.k('rh', (0, (-.135, 1.15, .355)), (.34, (-.135, 1.15, .355)), (.42, (-.13, 1.155, .385)), (.52, (-.13, 1.155, .385)), (.62, (-.135, 1.15, .345)), (T, (-.135, 1.15, .345))); c.k('rhf', (.18, .08, 1)); c.k('rhp', (.35, -.93, .1)); c.k('rh2', (0, H), (.25, (-.23, -.38, .20)), (.75, (-.22, -.38, .20)), (T, H)); c.k('rh2f', (0, H), (.25, (.05, -.25, 1)), (.75, (.05, -.3, 1)), (T, H)); c.k('rh2p', (0, H), (.25, (.7, -.7, 0)), (.75, (.7, -.7, 0)), (T, H))
    step('rhm', c, (0, 1), (.10, 1), (.34, 0), (.62, 0), (.95, 1), (T, 1)); c.k('rhe', (0, (-.45, -.8, -.45)), (.42, (-.55, -.83, -.05)), (.6, (-.55, -.83, -.05)), (T, (-.45, -.8, -.45))); return c
@clip
def stumble():
    """caught toe, three quick steps, balance regained"""
    T = 1.3; Z = 1.25; c = Clip('stumble', T, 30, move=[0, 0, Z], hit=.10, frame={'lh': 'up', 'rh': 'up'}); c.k('headref', .9); c.k('pel', (0, (0, 0, 0)), (.12, (0, -.03, .20)), (.30, (0, -.11, .52)), (.52, (.01, -.15, .84)), (.76, (0, -.11, 1.09)), (1.0, (0, -.05, 1.21)), (T, (0, 0, Z)))
    c.k('pelr', (0, (0, 0, 0)), (.12, (12, 4, 0)), (.30, (27, -5, 0)), (.52, (27, 6, 0)), (.76, (12, -3, 0)), (1.0, (3, 0, 0)), (T, (0, 0, 0))); c.k('chest', (0, (0, 0, 0)), (.12, (10, 0, 0)), (.30, (22, -8, 3)), (.52, (18, 8, -3)), (.76, (3, -4, 0)), (1.0, (-2, 0, 0)), (T, (0, 0, 0))); c.k('head', (0, (0, 0, 0)), (.12, (-4, 0, 0)), (.30, (14, 0, 0)), (.55, (10, 0, 0)), (.80, (-2, 0, 0)), (1.05, (12, 0, 0)), (T, (0, 0, 0)))
    c.k('lh', (0, H), (.12, (.34, -.30, .28)), (.30, (.30, -.05, .50)), (.52, (.44, .06, .30)), (.76, (.46, -.06, .16)), (1.0, (.34, -.36, .14)), (T, H)); c.k('rh', (0, H), (.12, (-.34, -.36, .18)), (.30, (-.40, .08, .40)), (.52, (-.30, -.08, .48)), (.76, (-.47, -.02, .14)), (1.0, (-.34, -.38, .12)), (T, H))
    c.k('lhf', (0, H), (.12, (.2, -.2, 1)), (.30, (.1, .5, .9)), (.52, (.6, .4, .7)), (.76, (.85, .1, .4)), (1.0, (.3, -.6, .6)), (T, H)); c.k('lhp', (0, H), (.12, (-.4, -.9, 0)), (.30, (-.1, -.8, .6)), (.52, (0, -.9, .4)), (.76, (0, -1, 0)), (1.0, (-.6, -.7, 0)), (T, H)); c.k('rhf', (0, H), (.12, (-.2, -.2, 1)), (.30, (-.5, .5, .7)), (.52, (-.1, .4, .9)), (.76, (-.85, .1, .4)), (1.0, (-.3, -.6, .6)), (T, H)); c.k('rhp', (0, H), (.12, (.4, -.9, 0)), (.30, (0, -.9, .4)), (.52, (.1, -.8, .6)), (.76, (0, -1, 0)), (1.0, (.6, -.7, 0)), (T, H))
    c.k('lf', (0, H), (.08, (.098, 0, .0, 10, 20, 0)), (.17, (.10, .10, .22, 8, 30, 0)), (.27, (.11, .05, .70, 6, -8, 0)), (.32, (.11, 0, .74, 6, 0, 0)), (.50, (.11, 0, .74, 6, 26, 0)), (.60, (.11, .09, .90, 6, 24, 0)), (.72, (.105, .03, 1.19, 9, -4, 0)), (.78, (.098, 0, Z - .017, 10, 0, 0)), (T, (.098, 0, Z - .017, 10, 0, 0)))
    c.k('rf', (0, H), (.06, (-.144, .02, .10, 20, 14, 0)), (.12, (-.14, .02, .16, 16, 30, 0)), (.30, (-.14, 0, .18, 12, 48, 0)), (.40, (-.13, .12, .56, 8, 34, 0)), (.50, (-.13, .04, 1.00, 8, -8, 0)), (.55, (-.13, 0, 1.03, 8, 0, 0)), (.86, (-.13, 0, 1.03, 10, 12, 0)), (.97, (-.14, .05, 1.17, 16, 12, 0)), (1.08, (-.144, 0, Z + .04, 21.7, 0, 0)), (T, (-.144, 0, Z + .04, 21.7, 0, 0))); return c
def _escort(name, sg):
    """walking beside somebody, the near hand holds the other person's upper arm; same walk cycle as cuffed_walk"""
    c = walking(name, 'walk_slow_01'); h = 'lh' if sg > 0 else 'rh'; c.frame[h] = 'world'; c.grip.add(h); c.k(h, (sg * .325, 1.145, .265)); c.k(h + 'a', (0, 1, .10)); c.k(h + 'p', (sg * .90, 0, .42)); c.k(h + 'auto', .6); c.k(h + 'e', (sg * .55, -.8, -.35)); c.k('head', (2, 7 * sg, 0)); c.meta['beside'] = [.52 * sg, 0, .25]
    c.props = rods(lambda t: [([sg * .325, .97, .28], [sg * .325, 1.36, .24], .043, (70, 90, 130))]); return c
@clip
def escort_l(): return _escort('escort_l', 1)
@clip
def escort_r(): return _escort('escort_r', -1)

# ================================================================ working and playing
@clip
def spray():
    """spray can at a wall about 0.75 m in front"""
    T = 3.6; c = Clip('spray', T, 20, True, frame={'rh': 'world', 'lh': 'chest'}); c.grip.add('rh'); w = TAU / T; c.k('rh', (0., 0, 0)); c.add('rh', lambda t: np.stack([-.13 + .20 * np.sin(w * t), 1.46 + .085 * np.sin(2 * w * t + .5) + .03 * np.sin(3 * w * t), .475 - .03 * np.sin(w * t) ** 2], -1)); c.k('rha', (.04, 1, -.08)); c.osc('rha', (-.10, 0, 0), 1, .05); c.k('rhp', (.95, 0, .20)); c.k('rhauto', .55); c.k('rhe', (-.62, -.78, -.05))
    c.k('lh', (.275, -.49, .075)); c.osc('lh', (.012, .005, .02), 1, .4); c.k('pel', (0, -.015, .01)); c.osc('pel', (.035, 0, 0), 1, -.05); c.osc('pelr', (0, 5, -1), 1, -.02); c.k('chest', (1, 7, 0)); c.osc('chest', (0, 6, -2.5), 1, .02); c.osc('chest', (-1.5, 0, 0), 2, .1); c.k('headref', 1.0); c.k('head', (2, 0, 0)); c.osc('head', (0, 9, 2), 1, .02); c.osc('head', (-3, 0, 0), 2, .1); c.k('lf', (.12, 0, .06, 10, 0, 0)); c.k('rf', (-.15, 0, -.05, 22, 0, 0)); return prop(c, 'can', 'handR')
@clip
def sweep():
    """broom: the brush goes from the right to the left on the floor and swings back in the air"""
    T = 1.8; c = Clip('sweep', T, 24, True); x = lambda t: .30 * -np.cos(TAU * smooth(np.mod(t, T) / T, 0, 1) * 1.0) * 1.0
    def path(t):
        u = np.mod(t, T) / T; f = u / .60; b = (u - .60) / .40; q = np.where(u < .60, smooth(f), 1 - smooth(b)); lift = np.where(u < .60, 0, .075 * np.sin(np.pi * np.clip(b, 0, 1)) ** 1.2); return q, lift
    head = lambda t: np.stack([-.34 + .66 * path(t)[0], .035 + path(t)[1], .62 + .06 * np.sin(np.pi * path(t)[0])], -1); piv = lambda t: np.stack([-.075 + .06 * path(t)[0], 1.28 + .3 * path(t)[1], .315 + 0 * t], -1); axis = lambda t: unit(piv(t) - head(t)); top = lambda t: np.linalg.norm(piv(t) - head(t), axis=-1, keepdims=True)
    for h, u in (('rh', 0.0), ('lh', -.22)):
        c.grip.add(h); c.frame[h] = 'world'; c.k(h, (0., 0, 0)); c.add(h, lambda t, u=u: piv(t) + axis(t) * u); c.k(h + 'a', (0., 0, 0)); c.add(h + 'a', axis); c.k(h + 'auto', .8)
    c.k('rhp', (.80, -.30, .50)); c.k('lhp', (-.80, .10, .55)); c.k('rhe', (-.80, -.40, -.45)); c.k('lhe', (.95, -.30, -.15)); q = lambda t: path(t)[0] - .5
    c.k('pel', (0, -.045, 0)); c.add('pel', lambda t: np.stack([.05 * q(t), 0 * t, .01 * q(t)], -1)); c.k('pelr', (8, 0, 0)); c.add('pelr', lambda t: np.stack([0 * t, 14 * q(t), 0 * t], -1)); c.k('chest', (15, -9, 0)); c.add('chest', lambda t: np.stack([0 * t, 20 * q(t), -4 * q(t)], -1)); c.k('headref', 1.0); c.k('head', (23, 0, 0)); c.add('head', lambda t: np.stack([0 * t, 14 * q(t), 0 * t], -1))
    c.k('lf', (.13, 0, .13, 12, 0, 0)); c.k('rf', (-.15, 0, -.10, 26, 0, 0)); c.props = rods(lambda t: [(head(np.array([t]))[0], piv(np.array([t]))[0] + axis(np.array([t]))[0] * .10, .013, (190, 150, 90)), (head(np.array([t]))[0] - [.16, 0, 0], head(np.array([t]))[0] + [.16, 0, 0], .035, (70, 110, 160))]); return prop(c, 'broom', 'handR', length=1.305)
@clip
def repair():
    """on the right knee, both hands at work on something 0.45 m high (a wheel, a door, a pump)"""
    T = 3.2; c = Clip('repair', T, 24, True, frame={'lh': 'world', 'rh': 'world'}); c.k('pel', (0, -.455, -.02)); c.k('pelr', (11, -4, 0)); c.k('chest', (28, 4, 0)); c.k('shl', (0, 9)); c.k('shr', (0, 9)); c.k('headref', 1.0); c.k('head', (30, 0, 0)); c.k('lf', (.135, 0, .30, 10, 0, 0)); c.k('rf', (-.125, 0, -.56, 6, 62, 0)); c.k('rfk', 6.0); w = TAU / T
    turn = lambda t: 2 * TAU * t / T; c.k('rh', (0., 0, 0)); c.add('rh', lambda t: np.stack([-.055 + .055 * np.sin(turn(t)), .545 + .045 * np.cos(turn(t)), .39 + .012 * np.sin(2 * turn(t))], -1)); c.k('rhf', (.40, -.22, .90)); c.osc('rhf', (.18, 0, 0), 2, .0); c.osc('rhf', (0, .18, 0), 2, .25); c.k('rhp', (.55, -.80, .05)); c.osc('rhp', (0, .15, .15), 2, .2); c.k('rhe', (-.80, -.45, -.3)); c.k('lh', (.150, .470, .375)); c.k('lhf', (-.35, -.05, .95)); c.k('lhp', (-.85, .30, .15)); c.k('lhe', (.75, -.6, -.2)); c.osc('lh', (.006, .012, .004), 2, .3)
    c.osc('chest', (1.2, 2.2, 1.2), 2, .1); c.osc('head', (2, 4, 1), 1, .2); c.osc('pel', (.004, .002, .006), 2, .15); return c
@clip
def work_counter():
    """behind a counter (top about 0.95 m): chopping, wrapping, a look at the customer"""
    T = 4.0; c = Clip('work_counter', T, 24, True, frame={'lh': 'world', 'rh': 'world'}); chop = lambda t: smooth(t, .05, .25) * (1 - smooth(t, 1.95, 2.15)); beat = lambda t: np.maximum(0, np.sin(TAU * 2.5 * t)) ** .8
    c.k('rh', (0, (-.12, 1.075, .33)), (1.9, (-.03, 1.075, .34)), (2.4, (-.20, 1.09, .40)), (2.8, (-.24, 1.07, .42)), (3.4, (-.12, 1.10, .34)), (T, (-.12, 1.075, .33))); c.add('rh', lambda t: np.stack([0 * t, .05 * beat(t) * chop(t), 0 * t], -1)); c.k('rhf', (.38, -.22, .90)); c.k('rhp', (.62, -.76, .05)); c.k('rhe', (-.75, -.60, -.3))
    c.k('lh', (0, (.095, 1.06, .36)), (1.9, (.145, 1.06, .36)), (2.4, (.12, 1.07, .40)), (2.8, (.05, 1.075, .40)), (3.4, (.12, 1.07, .35)), (T, (.095, 1.06, .36))); c.k('lhf', (-.52, -.22, .83)); c.k('lhp', (-.40, -.90, 0)); c.k('lhe', (.78, -.60, -.2))
    c.k('pel', (0, -.02, .02)); c.k('pelr', (3, 0, 0)); c.k('chest', (13, 0, 0)); c.k('headref', 1.0); c.k('head', (0, (26, 0, 0)), (1.9, (27, 0, 0)), (2.25, (4, 4, 0)), (2.95, (3, -3, 0)), (3.35, (25, 0, 0)), (T, (26, 0, 0))); c.osc('chest', (1, 3, 1), 1, .1); c.osc('pel', (.018, 0, 0), 1, .2); c.osc('pel', (0, .003, 0), 5, .1)
    c.props = lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-.8, 0, .24]), np.array([.8, .95, .8]), (140, 110, 80)); return c
@clip
def guitar():
    """busker: `prop` +Y runs along the neck, +Z is the face with the strings, origin = middle of the body"""
    T = 2.4; c = Clip('guitar', T, 24, True, frame={'lh': 'chest', 'rh': 'chest'}); C = np.array([-.085, 1.045, .205]); d = unit(np.array([.90, .40, .10])); n = unit(np.array([-.08, -.10, 1.])); loc = lambda p: np.asarray(p) - [0, SH, 0]; up = unit(np.cross(n, d)); up = up if up[1] > 0 else -up
    c.grip.add('lh'); c.k('lh', loc(C + d * .52 - n * .005)); c.add('lh', lambda t: d * (.045 * (smooth(np.mod(t, T), .5, .7) - smooth(np.mod(t, T), 1.1, 1.3) * 2 + smooth(np.mod(t, T), 1.7, 1.9)))[:, None]); c.k('lha', d); c.k('lhp', (-.05, .72, -.62)); c.k('lhauto', .35); c.k('lhe', (.55, -.80, .10))
    st = lambda t: np.sin(TAU * 4 * t / T); c.k('rh', loc(C + d * .045 + up * .105 + n * .075)); c.add('rh', lambda t: up * (.050 * st(t))[:, None] + d * (.008 * st(t))[:, None]); c.k('rhf', d * .55 - up * .80 + n * -.05); c.add('rhf', lambda t: up * (.30 * st(t))[:, None]); c.k('rhp', -n + up * -.1); c.k('rhe', (-.85, -.35, -.35))
    c.k('pel', (0, -.02, 0)); c.osc('pel', (0, .008, 0), 4, .2); c.osc('pel', (.020, 0, 0), 1); c.osc('pelr', (0, 3, 1.5), 1, .02); c.k('chest', (1, 0, 0)); c.osc('chest', (1, 0, 0), 4, .1); c.osc('chest', (0, 3, -2), 1, .05); c.k('headref', .9); c.k('head', (9, 10, 0)); c.osc('head', (3.0, 0, 0), 4, .05); c.osc('head', (0, 12, 3), 1, .1); c.k('rf', (-.15, 0, .07, 18, 0, 0)); c.osc('rf', (0, 0, 0, 0, -6, 0), 4, .25); c.add('rf', lambda t: np.stack([0 * t] * 4 + [-6 + 0 * t, 0 * t], -1))
    c.props = rods(lambda t: [(C - d * .13, C + d * .17, .15, (170, 105, 50)), (C, C + d * .74, .022, (80, 50, 30))]); return prop(c, 'guitar', 'spine2', at=C, up=tuple(d), fwd=tuple(n))
@clip
def read_book():
    """small open book or prayer book in both hands, swaying gently"""
    T = 4.0; c = Clip('read_book', T, 20, True, frame={'lh': 'chest', 'rh': 'chest'}); both(c, '', (.098, -.225, .275)); both(c, 'f', (-.30, .42, .85)); both(c, 'p', (-.45, .80, -.40)); both(c, 'e', (.62, -.78, -.1))
    c.k('pel', (0, -.01, 0)); c.osc('pelr', (1.8, 0, 0), 2); c.osc('pel', (0, 0, .012), 2, .02); c.k('chest', (3, 0, 0)); c.osc('chest', (1.6, 0, 0), 2, -.04); c.osc('chest', (0, 1.5, .8), 1); c.k('headref', .4); c.k('head', (22, 0, 0)); c.osc('head', (1.5, 0, 0), 2, -.1); c.osc('head', (0, 3.5, 0), 1, .1)
    return prop(c, 'book', 'handR', mid=(0, .035, .015), up=(0, .78, .62), fwd=(0, -.62, .78))
@clip
def sleep_side():
    """asleep on the left side, knees drawn up, across the origin: head towards the own left, face to the front"""
    T = 5.0; c = Clip('sleep_side', T, 20, True, frame={'lh': 'head', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}); c.k('pel', (0, -.80, -.12)); c.k('pelr', (0, -4, -84)); c.k('chest', (22, -8, -6)); c.k('shl', (0, 32)); c.k('headref', 0.0); c.k('head', (14, -6, -34))
    c.k('lh', (.150, -.030, .085)); c.k('lhf', (.06, .92, -.34)); c.k('lhp', (-1, .06, 0)); c.k('lhe', (-.2, .25, .95)); c.k('rh', (.365, .055, .305)); c.k('rhf', (.80, -.12, .50)); c.k('rhp', (.05, -1, 0)); c.k('rhe', (-.75, .35, .25))
    c.k('lf', (-.44, .062, -.03, 0, 30, -82)); c.k('rf', (-.50, .150, .08, 0, 30, 78)); c.k('lft', 0.0); c.k('rft', 0.0); c.k('rfk', 4.0)
    c.osc('chest', (-1.6, 0, .8), 1); c.osc('shr', (2.0, 1.0), 1, -.03); c.osc('head', (.5, 0, 0), 1, .1); c.osc('rh', (0, .004, .003), 1, .02); c.hand_floor = True; c.ground = on_ground(lambda t: np.ones_like(t), .016, 6, [B['pelvis'], B['thighL'], B['spine'], B['spine1'], B['spine2'], B['clavL'], B['armL'], B['foreL'], B['handL']]); return c

# ================================================================ moving
@clip
def sneak():
    c = walking('sneak', 'walk_slow_01'); c.k('pel', (0, -.150, .02)); c.k('pelr', (15, 0, 0)); c.k('chest', (17, 0, 0)); c.k('headref', 1.0); c.k('head', (4, 0, 0)); c.osc('head', (0, 9, 0), 1, .1)
    both(c, '', (.215, -.265, .235)); both(c, 'f', (-.15, .05, 1)); both(c, 'p', (-.45, -.88, 0)); both(c, 'e', (.70, -.50, -.5)); c.osc('lh', (0, .02, .055), 1, .30); c.osc('rh', (0, -.02, -.055), 1, .30); return c
@clip
def cycle():
    """pedalling: `crank` centre and radius relative to the hip point; at t = 0 the right pedal is on top and moves forward, one turn per loop"""
    T = 1.0; hip = np.array([0, .98, 0]); Cr = np.array([0, -.685, .20]); R = .165; g = np.array([.275, .115, .50]); c = Clip('cycle', T, 24, True, frame={'lh': 'world', 'rh': 'world'}, speed=4.2, hip=hip.tolist(), handlebar=dict(grip_from_hip=g.tolist()), crank=dict(centre_from_hip=Cr.tolist(), radius=R, pedal_x=.115))
    c.grip |= {'lh', 'rh'}; c.k('pel', (0, 0, 0)); c.k('pelr', (6, 0, 0)); c.k('chest', (15, 0, 0)); c.k('headref', 1.0); c.k('head', (3, 0, 0)); w = TAU / T
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, hip + g * [sg, 1, 1]); c.k(h + 'a', (-sg * .93, .0, .36)); c.k(h + 'p', (0, -.80, .60)); c.k(h + 'e', (sg * .72, -.62, -.25))
    for f, sg, ph in (('lf', 1, np.pi), ('rf', -1, 0.0)):
        P = lambda t, ph=ph, sg=sg: np.stack([0 * t + sg * .115, hip[1] + Cr[1] + R * np.cos(w * t + ph) + .012, hip[2] + Cr[2] + R * np.sin(w * t + ph)], -1); pit = lambda t, ph=ph: 9 - 11 * np.sin(w * t + ph + .5)
        c.k(f, (0., 0, 0, 0, 0, 0)); c.add(f, lambda t, P=P, pit=pit: np.concatenate([P(t) - np.array([0, 0, .125]), np.stack([4 + 0 * t, pit(t), 0 * t], -1)], -1)); c.k(f + 'k', 2.0); c.k(f + 't', 0.0)
    c.osc('pel', (.010, .004, 0), 1, .0); c.osc('pelr', (0, 3, 2.2), 1, .02); c.osc('chest', (0, -2.5, -2.6), 1, .02); c.osc('pel', (0, .003, 0), 2, .1); c.osc('head', (.8, 0, .6), 2, .2)
    c.props = rods(lambda t: [(hip + [0, -.11, .06], hip + [0, -.12, -.17], .05, (40, 40, 40)), (hip + Cr, hip + Cr + [0, R * np.cos(w * t), R * np.sin(w * t)], .012, (90, 90, 90)), (hip + Cr, hip + Cr - [0, R * np.cos(w * t), R * np.sin(w * t)], .012, (90, 90, 90)), (hip + g + [.06, 0, 0], hip + g * [-1, 1, 1] + [-.06, 0, 0], .013, (60, 60, 60)), (hip + Cr, hip + [0, -.14, -.05], .018, (40, 120, 90)), (hip + Cr, hip + g * [0, 1, 1] - [0, .1, .02], .018, (40, 120, 90))]); return c

# ================================================================ press
@clip
def camera_shoulder():
    """news camera on the right shoulder"""
    T = 4.0; c = Clip('camera_shoulder', T, 20, True, frame={'lh': 'chest', 'rh': 'chest'}); c.k('rh', (-.205, .055, .235)); c.k('rhf', (.12, .42, .90)); c.k('rhp', (.95, .10, -.20)); c.k('rhe', (-.66, -.75, .0)); c.k('lh', (-.065, .055, .395)); c.k('lhf', (-.55, .60, .55)); c.k('lhp', (-.35, .85, -.30)); c.k('lhe', (.50, -.85, .05))
    c.k('pel', (0, -.02, 0)); c.k('pelr', (0, 4, 0)); c.k('chest', (-1, 3, -2)); c.k('headref', 0.0); c.k('head', (4, -2, 9)); breathe(c, 1, .7); c.osc('pelr', (0, 5, 0), 1); c.osc('chest', (0, 5, 0), 1, .02); c.osc('pel', (.010, 0, 0), 1, .2); c.k('lf', (.13, 0, .10, 8, 0, 0)); c.k('rf', (-.16, 0, -.06, 24, 0, 0)); return prop(c, 'camera', 'handR', at=(.075, .035, -.17))
@clip
def mic_talk():
    """reporter with a hand microphone, left hand explains"""
    T = 4.0; c = Clip('mic_talk', T, 24, True, frame={'rh': 'head', 'lh': 'chest', 'rhe': 'chest'}); c.grip.add('rh'); c.k('rh', (-.022, -.090, .185)); c.k('rha', (.06, .80, -.42)); c.k('rhp', (.80, .10, -.45)); c.k('rhauto', .8); c.k('rhe', (-.60, -.82, -.05))
    c.k('lh', (0, (.20, -.235, .30)), (.5, (.27, -.15, .34)), (1.0, (.21, -.24, .30)), (1.45, (.33, -.12, .30)), (1.9, (.30, -.14, .32)), (2.4, (.20, -.25, .28)), (3.0, (.25, -.18, .33)), (3.4, (.19, -.25, .30)), (T, (.20, -.235, .30))); c.k('lhf', (0, (-.10, .20, 1)), (.5, (.15, .35, .9)), (1.45, (.45, .35, .8)), (2.4, (-.1, .15, 1)), (T, (-.10, .20, 1))); c.k('lhp', (0, (-.60, .75, 0)), (.5, (-.25, .95, -.2)), (1.45, (-.05, .95, -.2)), (2.4, (-.7, .6, 0)), (T, (-.60, .75, 0))); c.k('lhe', (.55, -.82, -.1))
    c.k('pel', (0, -.012, 0)); breathe(c, 1, .8); life(c, .9, 41); c.k('headref', .9); c.osc('head', (2.0, 0, 0), 3, .2); c.osc('head', (1.0, 5, 1.5), 2, .1); return prop(c, 'mic', 'handR')
@clip
def mic_offer():
    """holding the microphone out to the person in front (0.95 m away)"""
    T = 3.6; c = Clip('mic_offer', T, 20, True, frame={'rh': 'world', 'lh': 'chest'}, partner=.95); c.grip.add('rh'); c.k('rh', (-.05, 1.405, .60)); c.k('rha', (.0, .72, .62)); c.k('rhp', (.90, -.10, .15)); c.k('rhauto', .7); c.k('rhe', (-.60, -.80, .0)); c.osc('rh', (.004, .007, .003), 1, .1); c.k('lh', (.265, -.47, .10)); c.k('pel', (0, -.012, .02)); c.k('pelr', (2, 10, 0)); c.k('chest', (3, 11, 0)); c.k('headref', 1.0); c.k('head', (3, -2, 3))
    breathe(c, 1, .8); life(c, .6, 43); c.osc('head', (2.6, 0, 0), 2, .1); c.k('rf', (-.135, 0, .14, 12, 0, 0)); c.k('lf', (.11, 0, -.05, 20, 0, 0)); return prop(c, 'mic', 'handR')
