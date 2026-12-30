"""Clips, part 13: what people do in the street besides walking: the kerb, a parked car, a sleeping dog, a trolley at the kerb, a wall to sit on.

kerb = [distance of the edge of the pavement in front of the start, how far the road lies below]; back = distance of the side of the car (or the wall) behind the start; seat = [height, distance of its front edge] of a wall behind the start.
Same conventions as pose.py; the root stays where the person stood (or goes the way `move`), so nothing has to be shifted while they play.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pose import Clip
from clips_author import clip, H, B, breathe, on_ground, rods
from clips_fight import act
from clips_hurt import EASY, hand
from clips_climb import F, go, box, END

WORLD = {k: 'world' for k in ('lh', 'rh', 'lhe', 'rhe')}; SEAT = [B['pelvis'], B['thighL'], B['thighR']]
def arm(c, h, *keys):
    """one hand in the world: (t, place, fingers, palm, elbow side) written for the left hand, 'home' = as one stands"""
    sg = 1 if h == 'lh' else -1; m = lambda v: v if isinstance(v, str) else (sg * v[0], v[1], v[2]); q = [k if len(k) > 2 else (k[0], H, H, H, (.6, -.6, -.5)) for k in keys]
    for i, k in ((1, ''), (2, 'f'), (3, 'p'), (4, 'e')): c.k(h + k, *[(a[0], m(a[i])) for a in q if len(a) > i])
def base(c, *D):
    for d in D:
        for k, v in d.items(): c.k(k, v)

# ================================================================ the kerb
R = -.14; ON = dict(lf=(.150, R, .570, 12, 0, 0), rf=(-.155, R, .500, 12, 0, 0)); SIT = dict(pel=(0, -.82, .070), pelr=(-9, 0, 0), chest=(33, 0, 0), head=(-6, 0, 0))
KL = (.060, .315, .590), (-.30, -.80, .52), (-.55, -.15, -.82), (.80, .10, -.55); KR = (.070, .335, .530), (-.45, -.70, .55), (-.40, -.25, -.88), (.80, .10, -.55)
def road(im, cam, s, rig, rot, pos, off, t): im.box(cam, np.array([-.9, R - .1, -1.]), np.array([.9, 0, .20]), (170, 165, 155))
@clip
def sit_kerb():
    """sits on the kerb with the feet on the road, forearms on the knees, looks up and down the street"""
    T = 5.0; c = Clip('sit_kerb', T, 20, True, frame=dict(WORLD), kerb=[.20, .14]); c.k('headref', 1.0); base(c, SIT, ON); c.k('lfk', 6.0); c.k('rfk', 6.0); arm(c, 'lh', (0, *KL)); arm(c, 'rh', (0, *KR))
    breathe(c, 1, 1.4); c.osc('head', (3, 24, 2), 1, .15); c.osc('chest', (1.2, 5, .8), 1, .10); c.osc('lh', (.008, .012, .006), 1, .3); c.osc('rh', (.006, .012, .008), 1, .25); c.ground = on_ground(lambda t: np.ones_like(t), .014, 6, SEAT); c.props = road; return c
@clip
def kerb_down():
    """steps down on to the road with one foot after the other, a hand goes back to the pavement, sits down on the kerb"""
    T = 2.30; c = act('kerb_down', T, EASY, (.22, dict(pel=(.055, -.020, .020), pelr=(4, 0, -2), chest=(10, 0, 3), head=(26, 0, 0))), (.52, dict(pel=(.020, -.120, .235), pelr=(9, 0, 1), chest=(12, 0, 0), head=(26, 0, 0))), (.74, dict(pel=(-.060, -.150, .390), pelr=(6, 0, 3), chest=(8, 0, -3), head=(18, 0, 0))), (1.00, dict(pel=(-.010, -.170, .420), pelr=(12, 0, 0), chest=(14, 0, 0), head=(14, 14, 0))),
        (1.30, dict(pel=(-.020, -.400, .300), pelr=(30, 0, 0), chest=(30, -4, -2), head=(16, 22, 0))), (1.62, dict(pel=(-.030, -.690, .140), pelr=(20, 0, -2), chest=(36, -8, -5), head=(12, 8, 0))), (1.84, dict(pel=(-.010, -.815, .078), pelr=(-3, 0, 0), chest=(33, -3, -2), head=(6, 0, 0))), frame=dict(WORLD), end=dict(SIT, lfk=6.0, rfk=6.0), kerb=[.20, .14], to='sit_kerb')
    c.ch['rf'] = F((0, H), (.14, H), (.26, (-.125, .05, .12, 14, 22, 0)), (.42, (-.125, -.03, .42, 12, -4, 0)), (.52, (-.130, R, .465, 12, 0, 0)), (1.02, (-.130, R, .465, 12, 0, 0)), (1.14, (-.142, R + .03, .480, 12, 6, 0)), (1.24, ON['rf']), (T, ON['rf']))
    c.ch['lf'] = F((0, H), (.50, H), (.62, (.125, .06, .08, 10, 34, 0)), (.78, (.135, -.02, .42, 10, 2, 0)), (.92, ON['lf']), (T, ON['lf']))
    arm(c, 'rh', (0,), (.45, (.30, .80, .30), (.2, -.8, .55), (-.75, -.35, -.4), (.6, -.4, -.6)), (1.05, (.36, .62, .36), (.4, -.8, .1), (-.5, -.7, .3), (.7, -.2, -.6)), (1.36, (.34, .24, .00), (.45, -.45, -.75), (.10, -1, .15), (.6, .0, -.8)), (1.54, (.285, .055, -.105), (.45, -.18, -.88), (.10, -1, .15), (.55, .10, -.85)), (1.86, (.285, .055, -.105), (.45, -.18, -.88), (.10, -1, .15), (.55, .10, -.85)), (2.06, (.22, .32, .26), (-.1, -.6, .7), (-.5, -.6, -.6), (.8, 0, -.6)), (T, *KR))
    arm(c, 'lh', (0,), (.45, (.30, .78, .36), (.2, -.75, .6), (-.75, -.35, -.4), (.6, -.4, -.6)), (1.05, (.31, .72, .66), (0, -.7, .7), (-.6, -.6, -.4), (.7, -.3, -.6)), (1.40, (.24, .56, .70), (-.1, -.7, .7), (-.6, -.5, -.6), (.8, -.2, -.6)), (1.80, (.12, .38, .62), (-.25, -.75, .6), (-.55, -.3, -.78), (.8, .1, -.55)), (T, *KL))
    c.ground = on_ground([(0, 0), (1.66, 0), (1.84, 1), (T, 1)], .014, 2.0, SEAT); c.props = road; return c
@clip
def kerb_up():
    """hands on the knees, the weight goes over the feet, up, and with a look back up to the pavement again"""
    T = 2.20; U = lambda x, z: ((x, .40, z), (-.25, -.35, .90), (-.10, -1, -.15), (.75, .25, -.6)); c = act('kerb_up', T, dict(EASY, **SIT, lfk=6.0, rfk=6.0), (.22, dict(pel=(0, -.815, .085), pelr=(6, 0, 0), chest=(40, 0, 0), head=(2, 0, 0))), (.48, dict(pel=(0, -.680, .250), pelr=(34, 0, 0), chest=(38, 0, 0), head=(2, 0, 0))), (.80, dict(pel=(0, -.360, .410), pelr=(32, 0, 0), chest=(26, 0, 0), head=(4, 0, 0), lfk=0.0, rfk=0.0)), (1.08, dict(pel=(.030, -.165, .450), pelr=(10, 0, 0), chest=(12, 0, 0), head=(6, -24, 0))),
        (1.36, dict(pel=(.040, -.110, .270), pelr=(10, -4, -1), chest=(14, -10, 0), head=(18, -40, 0))), (1.62, dict(pel=(-.040, -.050, .110), pelr=(8, -2, 2), chest=(10, -4, 0), head=(16, -16, 0))), (1.88, dict(pel=(-.010, -.006, .010), pelr=(1, 0, 0), chest=(3, 0, 0), head=(4, 0, 0))), frame=dict(WORLD), end=dict(pel=(0, 0, 0), pelr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), lfk=0.0, rfk=0.0), kerb=[.20, .14])
    c.ch['rf'] = F((0, ON['rf']), (1.06, ON['rf']), (1.18, (-.145, -.06, .40, 12, 26, 0)), (1.34, (-.130, .05, .10, 13, 10, 0)), (1.46, H), (T, H)); c.ch['lf'] = F((0, ON['lf']), (1.42, ON['lf']), (1.54, (.145, -.05, .46, 11, 28, 0)), (1.70, (.130, .06, .12, 9, 14, 0)), (1.82, H), (T, H))
    for h, K, x in (('lh', KL, .150), ('rh', KR, .150)): arm(c, h, (0, *K), (.24, *U(x, .50)), (.62, *U(x, .52)), (.86, (.24, .62, .52), (-.1, -.7, .7), (-.6, -.6, -.4), (.8, 0, -.6)), (1.20, (.30, .74, .46), (.2, -.8, .5), (-.75, -.4, -.3), (.7, -.4, -.5)), (1.62, (.29, .80, .22), (.1, -.9, .4), (-.8, -.3, -.3), (.6, -.5, -.6)), (T,))
    c.ground = on_ground([(0, 1), (.20, 1), (.36, 0), (T, 0)], .014, 2.0, SEAT); c.props = road; return c

# ================================================================ a parked car (or a wall) behind the back
LEAN = dict(pel=(0, -.045, -.205), pelr=(-7, 0, 0), chest=(9, 0, 0), head=(-2, 0, 0)); CROSS = (.075, .012, .075, -4, 46, 0); BACK = .315
SILL = lambda x, z=-.24: ((x, .865, z), (.55, -.30, .78), (-.20, -.97, -.10), (.55, .20, -.80))
def side(im, cam, s, rig, rot, pos, off, t): im.box(cam, np.array([-1.1, .22, -1.2]), np.array([1.1, .84, -BACK]), (90, 110, 150))
@clip
def lean_car():
    """hips against the side of a parked car, hands on its edge, one ankle over the other, looks about"""
    T = 6.0; c = Clip('lean_car', T, 20, True, frame=dict(WORLD), back=BACK); c.k('headref', 1.0); base(c, LEAN, dict(lf=H, rf=CROSS)); arm(c, 'lh', (0, *SILL(.300))); arm(c, 'rh', (0, *SILL(.310)))
    breathe(c, 1.2, 2); c.osc('head', (4, 26, 3), 1, .2); c.osc('head', (2, 8, 1), 3, .1); c.osc('chest', (.8, 5, 1), 1, .16); c.osc('pel', (.006, 0, 0), 1, .3); c.props = side; return c
@clip
def lean_in():
    """lets himself back against the car, hands find the edge, one foot goes over the other"""
    T = 1.35; c = act('lean_in', T, EASY, (.20, dict(pel=(.020, -.008, -.020), pelr=(-2, 0, 0), chest=(6, 10, 0), head=(14, 34, 0))), (.55, dict(pel=(.020, -.045, -.180), pelr=(-4, 0, 0), chest=(13, 4, 0), head=(14, 16, 0))), (.70, dict(LEAN, chest=(12, 0, 0), head=(12, 0, 0))), (1.0, dict(LEAN, head=(4, 0, 0))), frame=dict(WORLD), end=LEAN, back=BACK, to='lean_car')
    c.ch['lf'] = F((0, H), (T, H)); c.ch['rf'] = F((0, H), (.74, H), (.90, (-.060, .075, .055, 8, 30, 0)), (1.06, (.040, .060, .110, 0, 40, 0)), (1.20, CROSS), (T, CROSS))
    for h, x, d in (('lh', .300, 0.), ('rh', .310, .06)): arm(c, h, (0,), (.24 + d, (.33, .86, -.08), (.3, -.7, .2), (-.4, -.6, -.6), (.6, .1, -.8)), (.48 + d, *SILL(x)), (T, *SILL(x)))
    c.props = side; return c
@clip
def lean_out():
    """a push with the hips and hands, stands on both feet again"""
    T = 1.05; c = act('lean_out', T, dict(EASY, **LEAN), (.22, dict(pel=(0, -.055, -.200), pelr=(0, 0, 0), chest=(16, 0, 0), head=(6, 0, 0))), (.52, dict(pel=(0, -.030, -.080), pelr=(6, 0, 0), chest=(12, 0, 0), head=(4, 0, 0))), (.80, dict(pel=(0, -.004, .006), pelr=(2, 0, 0), chest=(3, 0, 0), head=(0, 0, 0))), frame=dict(WORLD), end=dict(pel=(0, 0, 0), pelr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0)), back=BACK)
    c.ch['lf'] = F((0, H), (T, H)); c.ch['rf'] = F((0, CROSS), (.06, CROSS), (.18, (.010, .070, .095, 2, 34, 0)), (.32, (-.085, .045, .040, 8, 16, 0)), (.42, H), (T, H))
    for h, x in (('lh', .300), ('rh', .310)): arm(c, h, (0, *SILL(x)), (.44, *SILL(x)), (.66, (.32, .84, -.02), (.2, -.8, .3), (-.6, -.5, -.4), (.6, 0, -.8)), (T,))
    c.props = side; return c

# ================================================================ a dog asleep on the pavement, a trolley that will not come up the kerb
@clip
def step_dog():
    """over something low that is asleep: slows down, looks at it, one long high step, the other foot well clear, a look back"""
    T = 1.75; Z = .90; c = go('step_dog', T, (.20, dict(pel=(.045, -.004, .01), pelr=(3, 0, -3), chest=(12, 0, 4), head=(34, 0, 0))), (.44, dict(pel=(.065, -.020, .12), pelr=(0, -4, -4), chest=(15, 4, 5), head=(36, 0, 0))), (.70, dict(pel=(.020, -.070, .42), pelr=(4, -5, 0), chest=(13, 4, 0), head=(34, 0, 0))), (.92, dict(pel=(-.050, -.050, .70), pelr=(6, 0, 4), chest=(12, 0, -4), head=(26, -8, 0))), (1.14, dict(pel=(-.065, -.012, .82), pelr=(7, 3, 5), chest=(10, -6, -5), head=(24, -40, 0))), (1.42, dict(pel=(-.015, -.004, .885), pelr=(2, 0, 1), chest=(5, -4, -1), head=(12, -30, 0))), to=(0, 0, Z), obstacle=dict(height=.32, near=.24, far=.66))
    c.ch['rf'] = F((0, H), (.14, H), (.24, (-.13, .05, .00, 18, 30, 0)), (.38, (-.145, .33, .14, 16, 30, 0)), (.52, (-.150, .46, .42, 14, 10, 0)), (.64, (-.135, .28, .74, 14, -8, 0)), (.74, (-.125, .03, .895, 14, -10, 0)), (.79, END), (T, END))
    c.ch['lf'] = F((0, H), (.70, H), (.84, (.125, .02, -.04, 9, 36, 0)), (.94, (.135, .24, .00, 9, 58, 0)), (1.05, (.155, .45, .24, 9, 50, 0)), (1.17, (.155, .44, .54, 9, 22, 0)), (1.29, (.135, .12, .82, 9, 0, 0)), (1.36, END), (T, END)); c.k('lfk', (0, (0,)), (.9, (0,)), (1.08, (16,)), (1.24, (8,)), (1.4, (0,)), (T, (0,)))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (0, H), (.44, (sg * .39, -.33, .14)), (.74, (sg * .37, -.35, .17)), (1.10, (sg * .40, -.31, .12)), (1.42, (sg * .28, -.47, .10)), (T, H)); c.k(h + 'f', (0, H), (.44, (sg * .6, -.55, .55)), (1.10, (sg * .6, -.5, .55)), (T, H)); c.k(h + 'p', (0, H), (.44, (-sg * .3, -.9, -.2)), (1.10, (-sg * .3, -.9, -.2)), (T, H))
    c.props = lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-.5, 0, .24]), np.array([.5, .30, .66]), (165, 125, 80)); return c
@clip
def trolley_kerb():
    """the wheels stay behind the kerb: a jerk in the arm, looks back at them, bends the knees, pulls, up it comes"""
    T = 1.90; G = lambda x, y, z: ((x, y, z), (.0, -.86, -.50), (-.96, -.05, .20), (.35, .1, -.95)); c = act('trolley_kerb', T, EASY, (.16, dict(pel=(0, -.015, -.045), pelr=(0, -10, 0), chest=(2, -16, 0), head=(4, -30, 0))), (.42, dict(pel=(-.020, -.060, -.030), pelr=(4, -18, 0), chest=(12, -24, -4), head=(26, -46, 0))), (.66, dict(pel=(-.010, -.105, .000), pelr=(10, -16, 0), chest=(16, -18, -5), head=(24, -44, 0), shr=(-6, -4))), (.92, dict(pel=(.020, -.030, .085), pelr=(8, -8, 2), chest=(6, -12, 6), head=(22, -44, 0), shr=(12, -8))), (1.20, dict(pel=(.010, -.012, .060), pelr=(3, -4, 0), chest=(4, -8, 1), head=(16, -30, 0), shr=(2, 0))), (1.55, dict(pel=(0, 0, .005), pelr=(0, 0, 0), chest=(1, -1, 0), head=(3, 0, 0))), frame=dict(rh='world', rhe='world'), kerb=[-.62, .14])
    c.ch['lf'] = F((0, H), (T, H)); c.ch['rf'] = F((0, H), (.26, H), (.36, (-.150, .05, -.10, 24, 16, 0)), (.48, (-.170, 0, -.190, 32, 0, 0)), (1.24, (-.170, 0, -.190, 32, 6, 0)), (1.36, (-.150, .05, -.09, 24, 20, 0)), (1.50, H), (T, H))
    arm(c, 'rh', (0, *G(.235, .845, -.285)), (.16, *G(.235, .835, -.345)), (.42, *G(.240, .800, -.370)), (.66, *G(.240, .775, -.375)), (.92, *G(.240, 1.015, -.235)), (1.20, *G(.240, .900, -.270)), (T, *G(.235, .845, -.285))); return c

# ================================================================ a wall to sit on, the legs in the air
@clip
def sit_wall():
    """sits on a wall of .8 m, hands beside the hips, the legs swing"""
    T = 4.0; c = Clip('sit_wall', T, 20, True, frame=dict(WORLD), seat=[.80, .30]); c.k('headref', 1.0); base(c, dict(pel=(0, -.030, -.360), pelr=(-3, 0, 0), chest=(14, 0, 0), head=(-4, 0, 0), lf=(.115, .330, .100, 8, 14, 0), rf=(-.115, .330, .100, 8, 14, 0)))
    for h in ('lh', 'rh'): arm(c, h, (0, (.285, .865, -.335), (.40, -.35, .85), (-.10, -1, -.05), (.60, .10, -.80)))
    breathe(c, 1, 1.4); c.osc('lf', (0, .018, .075, 0, 14, 0), 2, 0.); c.osc('rf', (0, .018, .075, 0, 14, 0), 2, .5); c.osc('head', (4, 24, 3), 1, .2); c.osc('chest', (1, 5, 1), 1, .12); c.ground = on_ground(lambda t: np.ones_like(t), -.786, 6, SEAT); c.props = lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-.9, 0, -1.0]), np.array([.9, .80, -.30]), (165, 160, 150)); return c
SWING = dict(lf=(.115, .330, .100, 8, 14, 0), rf=(-.115, .330, .100, 8, 14, 0)); TOP = ((.285, .865, -.335), (.40, -.35, .85), (-.10, -1, -.05), (.60, .10, -.80))
def wall(im, cam, s, rig, rot, pos, off, t): im.box(cam, np.array([-.9, 0, -1.0]), np.array([.9, .80, -.30]), (165, 160, 150))
@clip
def hop_up():
    """the back to the wall, both hands on its edge, a small jump, and he sits"""
    T = 1.60; c = act('hop_up', T, EASY, (.26, dict(pel=(.010, -.015, -.040), pelr=(6, 0, 0), chest=(12, 14, 0), head=(16, 40, 0))), (.52, dict(pel=(0, -.105, -.105), pelr=(14, 0, 0), chest=(20, 0, 0), head=(10, 6, 0))), (.66, dict(pel=(0, -.130, -.115), pelr=(16, 0, 0), chest=(20, 0, 0), head=(6, 0, 0))), (.92, dict(pel=(0, .065, -.225), pelr=(20, 0, 0), chest=(16, 0, 0), head=(2, 0, 0))), (1.10, dict(pel=(0, .045, -.340), pelr=(8, 0, 0), chest=(14, 0, 0), head=(0, 0, 0))), (1.26, dict(pel=(0, -.036, -.366), pelr=(-5, 0, 0), chest=(18, 0, 0), head=(0, 0, 0))), end=dict(pel=(0, -.030, -.360), pelr=(-3, 0, 0), chest=(14, 0, 0), head=(-4, 0, 0)), frame=dict(WORLD), seat=[.80, .30], to='sit_wall')
    for f, s in (('lf', 1), ('rf', -1)): c.ch[f] = F((0, H), (.70 - .02 * s, H), (.82 - .02 * s, (.110 * s, .07, .015, 9, 34, 0)), (1.02, (.112 * s, .27, .060, 8, 22, 0)), (1.24, (.115 * s, .345, .135, 8, 10, 0)), (1.42, (.115 * s, .325, .085, 8, 16, 0)), (T, SWING[f]))
    for h, d in (('lh', 0), ('rh', .05)): arm(c, h, (0,), (.20 + d, (.31, .84, -.10), (.2, -.7, -.7), (-.35, -.9, .1), (.7, -.1, -.7)), (.40 + d, *TOP), (T, *TOP))
    c.ground = on_ground([(0, 0), (1.16, 0), (1.28, 1), (T, 1)], -.786, 2.0, SEAT); c.props = wall; return c
@clip
def hop_down():
    """slides off the wall, lands softly on both feet, brushes past the edge with the hands"""
    T = 1.35; c = act('hop_down', T, dict(EASY, pel=(0, -.030, -.360), pelr=(-3, 0, 0), chest=(14, 0, 0), head=(-4, 0, 0)), (.22, dict(pel=(0, -.020, -.330), pelr=(6, 0, 0), chest=(24, 0, 0), head=(14, 0, 0))), (.46, dict(pel=(0, -.010, -.190), pelr=(10, 0, 0), chest=(18, 0, 0), head=(16, 0, 0))), (.62, dict(pel=(0, -.075, -.080), pelr=(8, 0, 0), chest=(16, 0, 0), head=(14, 0, 0))), (.78, dict(pel=(0, -.135, -.030), pelr=(12, 0, 0), chest=(18, 0, 0), head=(10, 0, 0))), (1.06, dict(pel=(0, -.030, -.005), pelr=(3, 0, 0), chest=(6, 0, 0), head=(4, 0, 0))), end=dict(pel=(0, 0, 0), pelr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0)), frame=dict(WORLD), seat=[.80, .30])
    for f, s in (('lf', 1), ('rf', -1)): c.ch[f] = F((0, SWING[f]), (.20, (.115 * s, .300, .040, 8, 18, 0)), (.46, (.112 * s, .160, .020, 9, 26, 0)), (.62 - .015 * s, H), (T, H))
    for h in ('lh', 'rh'): arm(c, h, (0, *TOP), (.44, *TOP), (.66, (.33, .80, -.10), (.2, -.8, -.5), (-.5, -.8, .1), (.7, -.2, -.7)), (.90, (.34, .74, .12), (.2, -.85, .4), (-.75, -.5, -.2), (.7, -.4, -.6)), (T,))
    c.ground = on_ground([(0, 1), (.26, 1), (.36, 0), (T, 0)], -.786, 2.0, SEAT); c.props = wall; return c
