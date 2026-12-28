"""NOT IN THE PACK YET - written but never previewed: protest drop items 20-28 and 30 (street around the stage).  Preview with preview/au.py, correct, then import this file in build_clips.py.

Needs in clips_protest.py nothing but the helpers below; `c.points` = {name: bone or 'hands'} asks the solver for the mean place of a bone (see HANDOVER in docs/handover/characters.md).
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips_protest import *
from clips_protest import _drum
def _linked(c, y=-.300, z=.235, spacing=.56):
    """arms hooked with the neighbours at both sides, hands folded in front; the left elbow lies in front of the neighbour's right elbow"""
    c.frame.update(lh='chest', rh='chest'); c.k('lh', (.050, y, z + .012)); c.k('lhf', (-.93, .10, .36)); c.k('lhp', (-.30, -.35, -.88)); c.k('lhe', (.92, -.22, .02)); c.k('rh', (-.060, y - .045, z)); c.k('rhf', (.93, .14, .34)); c.k('rhp', (.28, -.30, -.90)); c.k('rhe', (-.92, -.42, -.38)); c.k('shl', (4, 5)); c.k('shr', (3, 0)); c.meta['spacing'] = spacing; return c
@clip
def link_arms_stand():
    """a chain of people: arms hooked at 0.56 m distance, everybody sways together (play all neighbours with the same phase)"""
    T = BEAT * 8; c = Clip('link_arms_stand', T, 20, True); _linked(c); s = wave(T, 2, .25); a = wave(T, 1, .1); drive(c, 'pel', (0, -.040, .005), ((.030, 0, 0), s), ((0, .008, 0), wave(T, 4, .25)), ((0, 0, .022), a)); drive(c, 'pelr', (2, 0, 0), ((0, 1.0, -2.0), s), ((2, 0, 0), a)); drive(c, 'chest', (0, 0, 0), ((0, 0, 3.0), wave(T, 2, .18)), ((3, 0, 0), wave(T, 1, .15)))
    c.k('headref', .9); c.k('head', (0, (0, -4, 0)), (.8, (-4, -24, 0)), (1.35, (-3, -22, 0)), (1.95, (2, 6, 0)), (2.5, (-4, 26, 2)), (3.1, (-5, 22, 2)), (T, (0, -4, 0))); breathe(c, 2, .8); c.k('lf', (.135, 0, .09, 12, 0, 0)); c.k('rf', (-.150, 0, -.10, 24, 0, 0)); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (6 + 6 * a(t))[:, None]); return c
@clip
def link_arms_sit():
    """the same sitting on the road with the knees up"""
    T = BEAT * 8; c = Clip('link_arms_sit', T, 20, True); _linked(c, -.215, .235); s = wave(T, 2, .25); a = wave(T, 1, .1); drive(c, 'pel', (0, -.82, -.16)); drive(c, 'pelr', (-20, 0, 0), ((2, 0, 0), a), ((0, 0, -1.5), s)); drive(c, 'chest', (30, 0, 0), ((0, 0, 4.0), wave(T, 2, .18)), ((3, 0, 0), wave(T, 1, .15)))
    c.k('headref', 1.0); c.k('head', (0, (-6, 4, 0)), (.7, (-10, 26, 2)), (1.3, (-9, 24, 2)), (1.95, (-4, -2, 0)), (2.6, (-9, -28, -2)), (3.2, (-8, -25, -2)), (T, (-6, 4, 0))); breathe(c, 2, .8); c.k('lf', (.120, 0, .40, 14, 0, 0)); c.k('rf', (-.115, 0, .47, 12, 0, 0)); c.k('lfk', 8.0); c.k('rfk', 8.0); c.osc('lfk', (3.0,), 2, .2); c.osc('rfk', (-3.0,), 2, .2)
    c.ground = on_ground(lambda t: np.ones_like(t), .014, 6, [B['pelvis'], B['thighL'], B['thighR']]); return c
@clip
def walk_flag():
    """walking, the pole of the flag lies on the right shoulder, right hand in front of the ribs"""
    c = walking('walk_flag', 'walk_neutral_01'); c.frame['rh'] = 'chest'; c.grip.add('rh'); c.k('rh', (-.165, -.315, .215)); c.k('rha', (.02, .870, -.490)); c.k('rhp', (.90, 0, .15)); c.k('rhauto', 1.0); c.k('rhe', (-.45, -.72, -.55)); c.k('shr', (5, 2)); c.osc('rh', (0, .006, .004), 2, .1); c.osc('rha', (.012, 0, .012), 2, .2); c.k('chest', (0, 0, -1.5)); return prop(c, 'pole', 'handR', length=2.2, below=.28)
@clip
def walk_sign():
    """walking with a sign held up in both hands"""
    c = walking('walk_sign', 'walk_neutral_01'); f = lambda n, ph: (lambda t: np.sin(TAU * (n * np.asarray(t) / c.T + ph)))
    base = lambda t: np.stack([-.010 + .008 * f(1, .1)(t), -.215 + .014 * f(2, .1)(t), .300 + 0 * t], -1); axis = lambda t: tilt_axis(2.5 * f(1, .2)(t), 5 + 1.5 * f(2, .3)(t))
    held_pole(c, base, axis, {'lh': 0.0, 'rh': .33}); del c.props; c.frame.update(lh='up', rh='up'); c.k('lhp', (-.75, -.1, .65)); c.k('rhp', (.80, 0, .60)); c.k('lhe', (.62, -.75, -.25)); c.k('rhe', (-.75, -.60, -.15)); return prop(c, 'pole', 'handR')
@clip
def torch_up():
    """a burning flare in the raised right hand, slow sway"""
    T = BEAT * 8; c = Clip('torch_up', T, 20, True, frame={'rh': 'up', 'lh': 'chest'}); s = wave(T, 2, .25); a = wave(T, 1, .1); c.grip.add('rh'); drive(c, 'rh', (-.330, .555, .135), ((.040, -.008, 0), wave(T, 2, .14)), ((.03, .012, .03), a)); drive(c, 'rha', (-.16, .93, .33), ((.10, 0, 0), wave(T, 2, .10)), ((.10, 0, .08), a)); c.k('rhp', (.80, .10, .60)); c.k('rhauto', 1.0); c.k('rhe', (-.88, -.42, .10)); c.k('rhs', 25.0); c.k('shr', (14, 3)); c.k('headref', .9)
    drive(c, 'pel', (0, -.020, 0), ((.034, 0, 0), s), ((0, .006, 0), wave(T, 4, .2)), ((0, 0, .012), a)); drive(c, 'pelr', (0, 0, 0), ((0, 3, -2.2), s)); drive(c, 'chest', (-4, 3, -5), ((0, 4, 4), wave(T, 2, .18)), ((2, 5, 0), a)); drive(c, 'head', (-8, 4, 0), ((0, 5, 3), wave(T, 2, .1)), ((3, 13, 0), wave(T, 1, .3)))
    hanging(c, 'lh', 1.0, 2, .2); c.k('lh', (.300, -.455, .120)); c.k('lf', (.130, 0, .05, 12, 0, 0)); c.k('rf', (-.155, 0, -.06, 25, 0, 0)); c.add('rf', lambda t: np.array([[0, 0, 0, 0, 1., 0]]) * (8 * np.maximum(0, s(t)))[:, None]); return prop(c, 'flare', 'handR')
@clip
def ears():
    """hands over the ears, shoulders up, flinching at two bangs"""
    T = 2.4; c = Clip('ears', T, 24, True, frame={'lh': 'head', 'rh': 'head', 'lhe': 'chest', 'rhe': 'chest'}); f = lambda t: np.maximum(bump(T, .06, .06, .10, .50)(t), .75 * bump(T, 1.26, .06, .08, .45)(t)); g = lambda t: f(np.asarray(t) - .04); tr = lambda t: f(np.asarray(t) - .10) * np.sin(TAU * 9 * t)
    both(c, '', (.150, -.022, .030)); both(c, 'f', (-.10, .98, -.10)); both(c, 'p', (-1, -.04, .06)); both(c, 'e', (.82, -.30, .48)); c.osc('lhe', (0, .06, 0), 1, .1); c.k('shl', (10, 4)); c.k('shr', (10, 4)); c.add('shl', lambda t: f(t)[:, None] * [5, 3.]); c.add('shr', lambda t: f(t)[:, None] * [5, 3.])
    drive(c, 'pel', (0, -.085, -.030), ((0, -.075, -.035), f), ((.012, 0, 0), wave(T, 1, .1)), ((.002, .002, 0), tr)); drive(c, 'pelr', (10, -6, 0), ((7, -3, 0), f)); drive(c, 'chest', (20, -8, 3), ((14, -4, 2), g), ((.8, .5, 0), tr), ((1.5, 2, 0), wave(T, 1, .2))); c.k('headref', .5); drive(c, 'head', (12, -8, 4), ((10, -5, 2), g), ((.6, .8, 0), tr), ((2, 5, 1), wave(T, 1, .4))); c.k('lf', (.145, 0, .05, 6, 0, 0)); c.k('rf', (-.150, 0, -.08, 14, 8, 0)); c.meta['bang'] = [.04, 1.24]; return c
@clip
def crouch_wet():
    """turned away from a water jet that comes from the front (+Z): right shoulder and back take it, arms before the face, pushed back twice and struggling forward again"""
    T = 2.88; c = Clip('crouch_wet', T, 25, True, frame={'lh': 'head', 'rh': 'head', 'lhe': 'chest', 'rhe': 'chest'}); Yw = 112.; p = lambda t: np.maximum(bump(T, .18, .14, .06, .60)(t), .8 * bump(T, 1.50, .14, .06, .60)(t)); q = lambda t: p(np.asarray(t) - .06)
    c.k('lh', (-.030, .085, .235)); c.k('lhf', (-.62, .76, .05)); c.k('lhp', (.05, -.10, 1)); c.k('lhe', (.85, -.50, .25)); c.k('rh', (.010, -.010, .285)); c.k('rhf', (.70, .70, .10)); c.k('rhp', (.10, -.15, 1)); c.k('rhe', (-.90, -.35, .30)); c.k('shl', (8, 6)); c.k('shr', (12, 6))
    c.k('pel', (0, (.01, -.165, .055)), (.20, (.0, -.190, -.05)), (.50, (.02, -.215, -.155)), (.95, (.0, -.180, -.105)), (1.35, (.01, -.165, .010)), (1.55, (0, -.190, -.075)), (1.85, (-.02, -.215, -.165)), (2.30, (.0, -.185, -.085)), (2.65, (.01, -.165, .035)), (T, (.01, -.165, .055)))
    drive(c, 'pelr', (13, Yw, 7), ((-2, 9, -15), p)); drive(c, 'chest', (26, 6, 9), ((8, 10, -13), q)); c.k('headref', .35); drive(c, 'head', (16, 10, 4), ((6, 8, -8), q))
    for n, a, ph in ((7, 1.0, .0), (11, .8, .3), (17, .45, .7)): c.osc('chest', (.8 * a, .9 * a, .9 * a), n, ph); c.osc('pel', (.002 * a, .002 * a, .004 * a), n, ph + .2); c.osc('head', (.9 * a, 1.1 * a, .8 * a), n, ph + .1)
    L = lambda x, z, y=0., pt=0.: (x, y, z, Yw + 12, pt, 0); R = lambda x, z, y=0., pt=0.: (x, y, z, -Yw + 24, pt, 0)
    c.k('lf', (0, L(.06, -.17)), (.10, L(.06, -.17, 0, 10)), (.26, L(.03, -.29, .05, 12)), (.42, L(.02, -.40)), (.98, L(.02, -.40)), (1.10, L(.02, -.39, 0, 10)), (1.22, L(.04, -.27, .035, 8)), (1.36, L(.06, -.17)), (1.46, L(.06, -.17, 0, 10)), (1.62, L(.03, -.30, .05, 12)), (1.78, L(.01, -.42)), (2.36, L(.01, -.42)), (2.48, L(.01, -.41, 0, 10)), (2.60, L(.04, -.28, .035, 8)), (2.74, L(.06, -.17)), (T, L(.06, -.17)))
    c.k('rf', (0, R(-.04, .21)), (.44, R(-.04, .21, 0, 6)), (.54, R(-.03, .14, .035, 10)), (.68, R(-.02, .02)), (.76, R(-.02, .02)), (.86, R(-.03, .12, .03, 6)), (.98, R(-.04, .21)), (1.80, R(-.04, .21, 0, 6)), (1.90, R(-.05, .13, .035, 10)), (2.04, R(-.05, .00)), (2.14, R(-.05, .00)), (2.24, R(-.05, .11, .03, 6)), (2.36, R(-.04, .21)), (T, R(-.04, .21))); c.meta['push'] = [.05, 1.36]; return c
CARRY_T = 1.44
@clip
def carried_by_4():
    """limp body in the air, face up, head to the back (-Z): four people pull at the wrists and the ankles; lowest point about 0.55 m above the ground"""
    T = CARRY_T; c = Clip('carried_by_4', T, 25, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}); s = wave(T, 1, .1); b = wave(T, 2, .2); c.k('pel', (0., 0, 0)); c.add('pel', lambda t: np.stack([.028 * s(t), -.225 + .016 * b(t), .012 * b(t - .1)], -1)); drive(c, 'pelr', (-76, 0, 0), ((1.5, 0, 0), b), ((0, 3, 2), s)); drive(c, 'chest', (15, 0, 0), ((2, 0, 0), wave(T, 2, .1)), ((0, 4, 3), wave(T, 1, .0)))
    c.k('headref', 0.0); drive(c, 'head', (-27, 9, 6), ((4, 0, 0), wave(T, 2, .05)), ((0, 9, 7), wave(T, 1, .95))); c.k('lh', (.500, 1.000, -.860)); c.k('rh', (-.485, .985, -.880)); c.osc('lh', (.006, .012, .006), 2, .15); c.osc('rh', (.006, .012, .006), 2, .30)
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h + 'f', (sg * .62, .42, -.66)); c.k(h + 'p', (-sg * .1, .8, .6)); c.k(h + 'e', (sg * .35, -.9, .1)); c.k('sh' + h[0], (12, 0))
    for f, sg, x in (('lf', 1, 0.), ('rf', -1, .02)): c.k(f, 'home'); c.k(f + 'm', 1.0); drive(c, f + '2', (sg * .300 + x, -.640 + x, .345 - x, 8, 22), ((.01, 0, .014, 0, 0), wave(T, 2, .25 + .05 * sg))); c.k(f + 'k', 6.0)
    c.meta['partners'] = 4; c.points = {n: n for n in ('handL', 'handR', 'footL', 'footR')}; return c
def _carry_limb(name, turn):
    """one of four carriers: walks slowly backwards and to one side, facing the carried person, both hands around a wrist or an ankle at hip height"""
    T = CARRY_T; c = Clip(name, T, 25, True, frame={'lh': 'up', 'rh': 'up'}); c.gait = dict(src='walk_slow_01', turn=turn, back=True, cycle=T, speed=.55, swing=0, drop=.035, lean=-3); c.meta.update(dir=turn, strike=[.25, .75]); s = wave(T, 1, .1); b = wave(T, 2, .2); ax = unit(np.array([0, .10, 1.]))
    c.grip.update(('lh', 'rh')); base = lambda t: np.stack([.010 * s(t), -.445 + .010 * b(t), .285 + .008 * b(t + .1)], -1)
    for h, d, p in (('rh', 0., (.55, .80, 0)), ('lh', .145, (-.75, -.60, 0))): c.k(h, (0., 0, 0)); c.add(h, lambda t, d=d: base(t) + ax * d); c.k(h + 'a', tuple(ax)); c.k(h + 'p', p); c.k(h + 'auto', .5); c.k(h + 's', 20.0)
    c.k('rhe', (-.60, -.60, -.55)); c.k('lhe', (.75, -.55, -.35)); c.k('shl', (-3, 6)); c.k('shr', (-3, 4)); drive(c, 'chest', (5, 0, 0), ((1.5, 0, 0), b), ((0, 2, 1.5), s)); c.k('headref', .9); drive(c, 'head', (13, 0, 0), ((2, 0, 0), b)); c.k('head', (0, (13, 0, 0)), (.5, (10, -14 * np.sign(turn) * -1, 0)), (.9, (9, -16 * np.sign(turn) * -1, 0)), (T, (13, 0, 0))); c.points = dict(hold='hands'); return prop(c, 'limb', 'handR')
@clip
def carry_limb(): return _carry_limb('carry_limb', 135)
@clip
def carry_limb_r(): return _carry_limb('carry_limb_r', -135)
@clip
def look_up():
    """pointing at a helicopter that passes slowly from the own right to the left"""
    T = 4.8; c = Clip('look_up', T, 20, True, frame={'rh': 'up', 'lh': 'chest'}); yaw = lambda t: -4 - 24 * np.cos(TAU * np.asarray(t) / T); el = 50.
    d = lambda t: np.stack([np.sin(np.radians(yaw(t))) * np.cos(np.radians(el)), 0 * t + np.sin(np.radians(el)), np.cos(np.radians(yaw(t))) * np.cos(np.radians(el))], -1); jab = lambda t: np.maximum(bump(T, .70, .16, .05, .30)(t), bump(T, 1.35, .16, .05, .30)(t))
    c.k('rh', (0., 0, 0)); c.add('rh', lambda t: np.array([-.200, .045, 0]) + d(t) * (.500 + .035 * jab(t))[:, None] + np.sin(TAU * 3 * t / T)[:, None] * [0, .010, 0]); c.k('rhf', (0., 0, 0)); c.add('rhf', d); c.k('rhp', (.80, -.45, .10)); c.k('rhe', (-.70, -.70, -.10)); c.k('shr', (11, 4)); c.k('rhs', 25.0)
    c.k('headref', 1.0); c.k('head', (0., 0, 0)); c.add('head', lambda t: np.stack([-34 + 2 * np.sin(TAU * 2 * t / T), .95 * yaw(np.asarray(t) + .10), 4 * np.sin(TAU * t / T)], -1)); c.k('chest', (0., 0, 0)); c.add('chest', lambda t: np.stack([-9 + 0 * t, .42 * yaw(np.asarray(t) + .05), -3 + 0 * t], -1)); c.k('pelr', (0., 0, 0)); c.add('pelr', lambda t: np.stack([-2 + 0 * t, .30 * yaw(t), 0 * t], -1))
    c.k('pel', (0, -.012, -.012)); c.osc('pel', (.022, 0, 0), 1, .2); breathe(c, 2, .8); hanging(c, 'lh', .8, 1, .1); c.k('lf', (.120, 0, .06, 12, 0, 0)); c.k('rf', (-.150, 0, -.05, 24, 0, 0)); return c
