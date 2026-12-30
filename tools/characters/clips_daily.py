"""Clips, part 7: daily life on a Tel Aviv street: walking with something in the hands, standing about, cafe tables, buskers, folk dance.
Most of them lie over a mocap loop of the pack (`on`): legs, hips and spine move as recorded, only arms and head are posed; key times are shares of the loop.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, pchip, TAU
from clips_author import clip, H, B, breathe, life, prop, rods, on_ground
from clips_fight import moving
from clips_protest import wave, bump, drive

def on(name, src, **meta): c = Clip(name, 1.0, 20, True, **meta); c.on = src; return c
def seat(c, src='sit_chair', share=0.0):
    """sits still like one moment of a mocap loop, with a length of its own"""
    def base(s, t): o = s.loop(src); i = int(share * (len(o['rot']) - 1)); return np.repeat(o['rot'][i:i+1], len(t), 0), np.repeat(o['pos'][i:i+1], len(t), 0)
    c.base = base; c.follow = True; return c
def arm(c, h, frame, pos, f, p, e, auto=None):
    c.frame[h] = frame; c.frame[h + 'e'] = 'chest'; c.k(h, pos); c.k(h + 'f', f); c.k(h + 'p', p); c.k(h + 'e', e); return c
def pair(c, frame, pos, f, p, e):
    """both arms, given for the left one"""
    m = lambda v: (-v[0],) + tuple(v[1:]); arm(c, 'lh', frame, pos, f, p, e); return arm(c, 'rh', frame, m(pos), m(f), m(p), m(e))
def shift(c, h, *keys):
    """blend to the second track of a hand: (share, 0..1) ..."""
    c.ch[h + 'm'] = [(q, [float(v)]) for q, v in keys]; return c
def second(c, h, frame, pos, f, p): c.frame[h + '2'] = frame; c.k(h + '2', pos); c.k(h + '2f', f); c.k(h + '2p', p); return c
def lazy(c, f): return lambda t: f(np.asarray(t) / c.T)          # a function of the share of the loop

# ---------------------------------------------------------------- walking (whoever walks like this keeps the hands where they are)
POCKET = ('pelvis', (.198, .035, .030), (-.30, -.86, .42), (-.92, .16, -.35), (.74, .12, -.66))
BACK = dict(lh=((.050, .075, -.178), (-.82, -.54, -.18), (-.05, .28, -.96), (.86, -.10, -.50)), rh=((-.036, .110, -.196), (.84, -.52, -.16), (.05, .20, -.98), (-.86, -.10, -.50)))
def pockets(c): c.k('shl', (3, 2)); c.k('shr', (3, 2)); return pair(c, *POCKET)
def behind(c):
    for h, v in BACK.items(): arm(c, h, 'pelvis', *v)
    c.k('shl', (0, -9)); c.k('shr', (0, -9)); c.k('chest', (-2, 0, 0)); return c
def bags(c, a=.016):
    pair(c, 'chest', (.302, -.548, .030), (.06, -1, .10), (-1, -.04, 0), (.30, -.10, -.95)); c.k('shl', (-3, 1)); c.k('shr', (-3, 1)); c.osc('lh', (.003, 0, a), 1, .52); c.osc('rh', (-.003, 0, a), 1, .02); c.prop = None; return c
@clip
def walk_pockets():
    """both hands in the pockets"""
    return pockets(on('walk_pockets', 'walk_neutral_2'))
@clip
def walk_phone():
    """reads the phone while walking: right hand in front of the chest, eyes down"""
    c = on('walk_phone', 'walk_neutral_2'); arm(c, 'rh', 'chest', (-.125, -.205, .285), (.17, .44, .88), (.36, .78, -.48), (-.55, -.80, -.25)); c.osc('rh', (.003, .004, 0), 2, .1); c.k('headref', 1.0); c.k('head', (25, -7, 0)); c.k('chest', (3, 0, 0)); return prop(c, 'phone', 'handR')
@clip
def walk_call():
    """walks with the phone at the right ear"""
    c = on('walk_call', 'walk_neutral_3'); arm(c, 'rh', 'head', (-.150, -.072, .062), (.10, .97, -.22), (.97, -.12, .10), (-.62, -.76, .18)); c.k('shr', (6, 4)); c.k('headref', .9); c.k('head', (3, -4, 5)); return prop(c, 'phone', 'handR')
@clip
def walk_bags():
    """a shopping bag in each hand"""
    c = bags(on('walk_bags', 'walk_neutral_2', props=[])); c.extra = [dict(kind='bag', bone='handL'), dict(kind='bag', bone='handR')]; c.meta.pop('props'); return c
@clip
def walk_strap():
    """right hand on the strap of a rucksack or shoulder bag"""
    c = on('walk_strap', 'walk_neutral_1'); arm(c, 'rh', 'chest', (-.140, -.105, .150), (.60, .76, -.20), (.16, -.24, -.95), (-.46, -.88, -.02)); c.k('shr', (2, 3)); return c
@clip
def walk_backhands():
    """an unhurried older walk, hands clasped behind the back"""
    c = behind(on('walk_backhands', 'walk_stroll_2')); c.k('chest', (6, 0, 0)); c.k('headref', .9); c.k('head', (4, 0, 0)); c.osc('head', (0, 7, 0), 1, .1); return c
@clip
def walk_old():
    """short careful steps, bent back, hands a little in front"""
    c = moving('walk_old', 'walk_slow_02', .62, 0, cycle=1.20, drop=.030, lean=7, swing=.35, bob=.8); c.meta.pop('hipYaw', 0); c.k('chest', (13, 0, 0)); c.k('headref', .9); c.k('head', (6, 0, 0)); c.osc('head', (1, 5, 1), 1, .1); c.k('shl', (2, 8)); c.k('shr', (2, 8))
    for h, sg, ph in (('lh', 1, .5), ('rh', -1, .0)): arm(c, h, 'up', (sg * .235, -.485, .130), (-sg * .10, -.86, .50), (-sg * .86, -.10, -.45), (sg * .62, -.10, -.78)); c.osc(h, (0, .010, .045), 1, ph)
    return c
@clip
def walk_coffee():
    """a paper cup in the right hand"""
    c = on('walk_coffee', 'walk_neutral_3'); c.grip.add('rh'); c.frame.update(rh='up', rhe='chest'); c.k('rh', (-.135, -.270, .300)); c.k('rha', (.04, 1, .06)); c.k('rhp', (.78, 0, -.55)); c.k('rhe', (-.50, -.82, -.25)); c.osc('rh', (0, .004, 0), 2, .15); return prop(c, 'cup', 'handR')
@clip
def push_cart():
    """both hands on the handle of a pram or a shopping trolley (`handle` = height and distance), 1.0 m/s"""
    c = moving('push_cart', 'walk_neutral_01', 1.0, 0, lean=5, bob=.8); c.meta.pop('hipYaw', 0); c.meta['handle'] = [1.00, .44, .20]; return _handle(c)
def _handle(c):
    c.grip.update(('lh', 'rh')); c.frame.update(lh='world', rh='world', lhe='chest', rhe='chest'); c.k('headref', 1.0); c.fem = dict(pel=(0, 0, .060))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .20, 1.00, .44)); c.k(h + 'a', (-sg, .05, .10)); c.k(h + 'p', (0, -.85, .52)); c.k(h + 'e', (sg * .55, -.80, -.30))
    return c
@clip
def push_idle():
    """stands behind the pram or the trolley"""
    c = _handle(on('push_idle', 'idle_neutral_4', handle=[1.00, .44, .20])); c.k('chest', (4, 0, 0)); return c
@clip
def walk_leash():
    """a dog lead in the right hand, held low in front"""
    c = on('walk_leash', 'walk_neutral_2'); arm(c, 'rh', 'chest', (-.225, -.400, .235), (.10, -.30, .95), (.95, .16, -.05), (-.55, -.70, -.45)); c.osc('rh', (.006, .008, .022), 2, .2); c.k('headref', .9); c.k('head', (5, -4, 0)); c.meta['lead'] = [-.20, .95, .32]; return c
def _hand(name, h, sg):
    """walking hand in hand; same length and stride for man and woman, so that a couple stays in step"""
    c = moving(name, 'walk_neutral_01', 1.0, 0, cycle=1.16, swing=.9); c.meta.pop('hipYaw', 0); c.meta.update(mate='walk_hand_' + ('r' if sg > 0 else 'l'), at=[round(sg * .60, 2), 0, 0]); arm(c, h, 'world', (sg * .292, .885, .030), (sg * .10, -1, .12), (0, .12, -sg), (sg * .30, -.05, -.95)); c.osc(h, (0, .006, .050), 1, .30)
    c.k('headref', .9); c.k('head', (0, sg * 10, 0)); c.osc('head', (1, 12, 0), 1, .2); return c
@clip
def walk_hand_l(): return _hand('walk_hand_l', 'lh', 1)
@clip
def walk_hand_r(): return _hand('walk_hand_r', 'rh', -1)

# ---------------------------------------------------------------- standing
@clip
def idle_pockets():
    """waits with the hands in the pockets, shifts the weight"""
    return pockets(on('idle_pockets', 'idle_waiting'))
@clip
def idle_backhands():
    """stands and watches, hands clasped behind the back"""
    return behind(on('idle_backhands', 'idle_neutral_4'))
@clip
def idle_bags():
    c = bags(on('idle_bags', 'idle_neutral_5', props=[]), .003); c.extra = [dict(kind='bag', bone='handL'), dict(kind='bag', bone='handR')]; c.meta.pop('props'); return c
@clip
def smoke():
    """one drag on a cigarette per loop, breathed out slowly with the chin up; also good as an upper body layer"""
    c = on('smoke', 'idle_neutral_5'); arm(c, 'rh', 'chest', (-.190, -.285, .235), (.30, .22, .93), (.86, .28, -.42), (-.58, -.78, -.22)); second(c, 'rh', 'head', (-.088, -.078, .172), (.56, .74, -.36), (.42, .06, -.90)); shift(c, 'rh', (0, 0), (.08, 0), (.18, 1), (.29, 1), (.40, 0), (1, 0))
    c.add('rh', lazy(c, lambda q: (bump(1., .74, .02, .01, .03)(q) + bump(1., .79, .02, .01, .03)(q))[:, None] * [0, -.018, .010]))
    c.k('headref', .8); c.k('head', (0, (0, 0, 0)), (.18, (3, -3, 0)), (.29, (1, -3, 0)), (.42, (-9, 9, 0)), (.60, (-6, 10, 0)), (.80, (0, 0, 0)), (1, (0, 0, 0))); c.k('shr', (0, (0, 0)), (.20, (6, 4)), (.30, (6, 4)), (.45, (0, 0)), (1, (0, 0))); c.meta['smoke'] = [.36, .58]; return prop(c, 'cigarette', 'handR')
@clip
def lean_rail():
    """bent forward with both forearms on a railing or a counter (`rail` = height and distance), one foot on its tip"""
    T = 6.4; c = Clip('lean_rail', T, 20, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}, rail=[1.05, .30]); c.k('pel', (.015, -.030, -.150)); c.k('pelr', (17, 0, 2)); c.k('chest', (24, 0, -2)); c.k('headref', 1.0); c.k('head', (4, 0, 0))
    pair(c, 'world', (.050, 1.088, .455), (-.72, -.12, .68), (-.10, -1, -.10), (.72, -.68, .10)); c.frame.update(lhe='world', rhe='world'); c.k('shl', (8, 6)); c.k('shr', (8, 6)); c.k('lf', (.125, 0, -.060, 12, 0, 0)); c.k('rf', (-.060, .012, -.300, 6, 46, 0)); c.k('lfk', 4.0)
    c.osc('head', (0, 24, 0), 1, .1); c.osc('head', (2.5, 6, 2), 2, .3); c.osc('pel', (.012, 0, 0), 1, .35); breathe(c, 2, .8); return c
@clip
def map_look():
    """a tourist: map or phone in both hands, looks up and around, down again"""
    c = on('map_look', 'idle_look_around'); pair(c, 'chest', (.100, -.225, .285), (-.38, .36, .85), (-.32, .78, -.54), (.62, -.78, -.10)); c.k('headref', .9); c.k('head', (0, (22, 0, 0)), (.18, (22, 0, 0)), (.32, (0, 0, 0)), (.66, (0, 0, 0)), (.80, (22, 0, 0)), (1, (22, 0, 0))); return prop(c, 'map', 'handR')
@clip
def give_flyer():
    """holds a stack of flyers on the left forearm and offers one to each side"""
    T = 5.2; c = Clip('give_flyer', T, 20, True); arm(c, 'lh', 'chest', (.120, -.265, .235), (-.62, .10, .78), (-.05, 1, -.10), (.70, -.68, -.20)); arm(c, 'rh', 'up', (0, 0, 0), (0, 0, 1), (.6, .7, 0), (-.62, -.76, -.15)); c.k('headref', .9)
    out = lambda a: (np.sin(np.radians(a)) * .56 - .12, -.135, np.cos(np.radians(a)) * .52); c.k('rh', (0, (.035, -.190, .275)), (.45, (.035, -.190, .275)), (1.05, out(-18)), (1.75, out(-20)), (2.45, (.035, -.190, .275)), (2.95, (.035, -.190, .275)), (3.60, out(22)), (4.35, out(20)), (5.0, (.035, -.190, .275)), (T, (.035, -.190, .275)))
    c.k('rhf', (0, (.80, .10, .58)), (.45, (.80, .10, .58)), (1.05, (-.20, .16, .97)), (1.75, (-.20, .16, .97)), (2.45, (.80, .10, .58)), (2.95, (.80, .10, .58)), (3.60, (.36, .16, .92)), (4.35, (.36, .16, .92)), (5.0, (.80, .10, .58)), (T, (.80, .10, .58))); c.k('rhp', (0, (.25, -.90, -.20)), (.45, (.25, -.90, -.20)), (1.05, (.72, .66, .05)), (1.75, (.72, .66, .05)), (2.45, (.25, -.90, -.20)), (2.95, (.25, -.90, -.20)), (3.60, (.68, .70, -.25)), (4.35, (.68, .70, -.25)), (5.0, (.25, -.90, -.20)), (T, (.25, -.90, -.20)))
    c.k('chest', (0, (2, 0, 0)), (1.05, (7, -14, 0)), (1.75, (7, -15, 0)), (2.6, (2, 0, 0)), (3.60, (7, 15, 0)), (4.35, (7, 15, 0)), (T, (2, 0, 0))); c.k('head', (0, (12, 4, 0)), (.40, (4, -12, 0)), (1.05, (-2, -20, 3)), (1.75, (3, -20, 3)), (2.45, (12, 4, 0)), (2.95, (4, 14, 0)), (3.60, (-2, 22, -3)), (4.35, (3, 22, -3)), (4.95, (12, 4, 0)), (T, (12, 4, 0))); c.k('pelr', (0, (0, 0, 0)), (1.3, (1, -8, 0)), (2.6, (0, 0, 0)), (3.9, (1, 8, 0)), (T, (0, 0, 0)))
    c.k('pel', (0, (0, -.012, 0)), (1.3, (-.018, -.014, .02)), (2.6, (0, -.012, 0)), (3.9, (.018, -.014, .02)), (T, (0, -.012, 0))); breathe(c, 2, .7); c.meta['offer'] = [[.9, 1.8], [3.5, 4.4]]; return prop(c, 'flyer', 'handR')
@clip
def sell_call():
    """calls out his goods: right hand holds something up, left hand beside the mouth"""
    c = on('sell_call', 'idle_neutral_5'); arm(c, 'rh', 'chest', (-.245, .105, .245), (.10, .82, .56), (.35, -.50, .79), (-.70, -.70, .05)); c.osc('rh', (.018, .022, 0), 3, .1); arm(c, 'lh', 'head', (.150, -.055, .150), (-.34, .86, .38), (-.88, -.34, .30), (.62, -.75, .10)); shift(c, 'lh', (0, 0), (.45, 0), (.55, 1), (.88, 1), (1, 0)); second(c, 'lh', 'chest', (.285, -.300, .300), (-.05, .15, .98), (-.40, .90, -.12))
    c.k('headref', .9); c.k('head', (0, (-5, -16, 0)), (.22, (-9, -14, 0)), (.45, (-5, 14, 0)), (.75, (-9, 18, 0)), (1, (-5, -16, 0))); c.k('chest', (-3, 0, 0)); c.k('shr', (8, 4)); return c

# ---------------------------------------------------------------- at the table and on the bench (table top .76 m)
@clip
def sit_eat():
    """eats from a plate: two bites per loop"""
    c = on('sit_eat', 'sit_table', table=.76, plate=[0, .78, .42]); c.fem = dict(chest=(10, 0, 0)); arm(c, 'rh', 'world', (-.105, .855, .355), (.62, -.42, .66), (.55, -.35, -.75), (-.72, -.66, -.10)); second(c, 'rh', 'head', (-.105, -.060, .185), (.70, .62, -.32), (.30, .12, -.94)); shift(c, 'rh', (0, 0), (.10, 0), (.19, 1), (.24, 1), (.35, 0), (.60, 0), (.69, 1), (.74, 1), (.85, 0), (1, 0))
    c.add('rh', lazy(c, lambda q: (np.sin(TAU * 11 * q) * (bump(1., .42, .04, .10, .05)(q) + bump(1., .92, .04, .10, .05)(q)))[:, None] * [.012, .006, .010])); arm(c, 'lh', 'world', (.185, .800, .330), (-.45, -.05, .89), (0, -1, -.05), (.66, -.72, -.10)); c.k('chest', (0, (6, 0, 0)), (.19, (11, 0, 0)), (.38, (6, 0, 0)), (.69, (11, 0, 0)), (.88, (6, 0, 0)), (1, (6, 0, 0)))
    c.k('headref', .8); c.k('head', (0, (17, -3, 0)), (.10, (16, -3, 0)), (.20, (4, 0, 0)), (.34, (2, 8, 0)), (.50, (8, 9, 0)), (.60, (17, -3, 0)), (.70, (4, 0, 0)), (.86, (6, -8, 0)), (1, (17, -3, 0))); c.add('head', lazy(c, lambda q: (np.sin(TAU * 13 * q) * (bump(1., .28, .03, .16, .06)(q) + bump(1., .78, .03, .12, .06)(q)))[:, None] * [1.3, 0, 0])); return prop(c, 'fork', 'handR')
@clip
def sit_coffee():
    """a cup on the table, one sip per loop"""
    c = on('sit_coffee', 'sit_table', table=.76, cup=[-.150, .81, .40]); c.fem = dict(chest=(8, 0, 0)); c.grip.add('rh'); c.frame.update(rh='world', rhe='chest'); c.k('rh', (-.150, .815, .400)); c.k('rha', (0, 1, 0)); c.k('rhp', (.84, 0, -.30)); c.k('rhe', (-.66, -.74, -.10))
    second(c, 'rh', 'head', (-.092, -.122, .200), (.42, .82, .38), (.89, -.40, -.20)); shift(c, 'rh', (0, 0), (.24, 0), (.40, 1), (.54, 1), (.70, 0), (1, 0))
    c.k('headref', .85); c.k('head', (0, (0, 10, 0)), (.24, (5, 0, 0)), (.40, (3, -2, 0)), (.50, (-7, -2, 0)), (.62, (2, 4, 0)), (.80, (0, 14, 0)), (1, (0, 10, 0))); return prop(c, 'cup', 'handR')
@clip
def sit_phone():
    """on a bench, both thumbs on the phone"""
    c = on('sit_phone', 'sit_chair'); pair(c, 'chest', (.068, -.300, .275), (-.42, .38, .82), (-.42, .74, -.52), (.66, -.74, -.10)); c.osc('rh', (.003, .003, 0), 9, .1); c.osc('lh', (.003, .003, 0), 7, .4); c.k('headref', .9); c.k('head', (26, 0, 0)); c.k('chest', (6, 0, 0)); return prop(c, 'phone', 'handR')
@clip
def sit_chess():
    """bends over the board, chin in the right hand, then makes a move"""
    c = on('sit_chess', 'sit_table', table=.76, board=[0, .78, .50]); c.fem = dict(chest=(11, 0, 0)); arm(c, 'rh', 'head', (-.075, -.130, .125), (.40, .90, .14), (.55, -.18, -.81), (-.46, -.86, .10)); second(c, 'rh', 'world', (-.055, .915, .400), (.28, -.42, .86), (.12, -.90, -.42)); shift(c, 'rh', (0, 0), (.52, 0), (.63, 1), (.86, 1), (.97, 0), (1, 0))
    c.k('rh2', (0, (-.055, .915, .400)), (.62, (-.085, .905, .395)), (.68, (-.085, .870, .400)), (.73, (-.050, .925, .425)), (.79, (.000, .872, .465)), (.85, (.000, .920, .440)), (1, (-.055, .915, .400))); arm(c, 'lh', 'world', (.175, .800, .335), (-.55, -.05, .83), (0, -1, -.05), (.66, -.72, -.10)); c.k('chest', (0, (12, 0, 0)), (.55, (12, 0, 0)), (.72, (17, 4, 0)), (.9, (12, 0, 0)), (1, (12, 0, 0)))
    c.k('headref', .8); c.k('head', (0, (16, 0, 0)), (.30, (16, 8, 2)), (.55, (17, -4, 0)), (.75, (20, 2, 0)), (.92, (2, 0, 0)), (1, (16, 0, 0))); return c
@clip
def sit_darbuka():
    """a busker on a stool, the drum lies on the left thigh: D D-T T D-T over 1.92 s; `drum` = middle of the skin and direction it faces"""
    T = 1.92; c = seat(Clip('sit_darbuka', T, 25, True, beats=4, drum=[-.020, .780, .350, .25, .35, .90], hits=[0, .24, .72, .96, 1.44]), 'sit_chair'); r = lambda t: np.maximum.reduce([bump(T, q, .13, .0, .14)(t) for q in (0, .96)]); hi = lambda t, L, a=.10: np.minimum.reduce([np.clip(np.abs(np.mod(np.asarray(t) - q + T / 2, T) - T / 2) / a, 0, 1) for q in L]) ** .8
    arm(c, 'rh', 'world', (-.120, .800, .380), (.72, -.10, .10), (.10, -.30, -.95), (-.72, -.66, .10)); c.add('rh', lambda t: hi(t, (0, .72, .96))[:, None] * [-.045, .040, .085]); arm(c, 'lh', 'world', (.085, .915, .290), (-.62, -.42, .52), (-.10, -.80, -.50), (.80, -.58, .05)); c.add('lh', lambda t: hi(t, (.24, 1.20, 1.44), .09)[:, None] * [.012, .050, .025])
    c.fem = dict(chest=(7, 0, 0)); c.k('chest', (15, -3, 0)); c.osc('chest', (2.5, 0, 0), 4, .25); c.osc('chest', (0, 3, 2), 1, .1); c.k('headref', .6); c.k('head', (6, 0, 0)); c.osc('head', (4.5, 0, 0), 4, .20); c.osc('head', (0, 9, 4), 1, .2); c.osc('shl', (1.5, 0), 4, .2); return prop(c, 'darbuka', 'pelvis')

# ---------------------------------------------------------------- folk dance in the square
def _hora(name, d):
    """a round dance: everybody faces the middle, hands joined; side step, cross in front, side step, cross behind, 0.5 m/s, 4 steps in 1.92 s; `spacing` = distance of the neighbours"""
    T = 1.92; v = .50; c = Clip(name, T, 25, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'chest', 'rhe': 'chest'}, speed=v); c.meta.update(dir=90 * d, beats=4, spacing=.86); S = v * T / 2; du = .62
    def foot(ph, x0, zs, toe):
        """two steps per loop, planted at zs[0] and zs[1] in front of the hips"""
        def f(t):
            q = (t / T - ph) * 2; k = np.floor(q).astype(int); u = q - k; a = np.clip((u - du) / (1 - du), 0, 1); e = a * a * (3 - 2 * a); z = np.asarray(zs)[k % 2]; n = np.asarray(zs)[(k + 1) % 2]
            return np.stack([d * (x0 + S * du / 2 - np.minimum(u, du) * S + e * du * S), .060 * np.sin(np.pi * a) ** 2, z + (n - z) * e, toe + 0 * t, 14 * np.sin(np.pi * a) + 16 * smooth(u, du - .22, du) * (1 - smooth(u, du, 1)), 0 * t], -1)
        return f
    lead, trail = ('lf', 'rf') if d > 0 else ('rf', 'lf'); c.k(lead, (0., 0, 0, 0, 0, 0)); c.add(lead, foot(0.0, .075, (-.01, .01), 14)); c.k(trail, (0., 0, 0, 0, 0, 0)); c.add(trail, foot(.25, -.050, (.155, -.135), 10)); b = wave(T, 4, .55); tw = lambda t: np.cos(TAU * (t / T - .40))
    drive(c, 'pel', (0, -.050, 0), ((0, .018, 0), b), ((.012, 0, 0), wave(T, 2, .1))); drive(c, 'pelr', (2, 0, 0), ((0, 13 * d, 0), tw), ((0, 0, 1.5), wave(T, 2, .1))); drive(c, 'chest', (-3, 0, 0), ((0, -12 * d, 0), tw), ((1.5, 0, 0), b)); c.k('headref', 1.0); drive(c, 'head', (-3, 0, 0), ((0, 11, 0), wave(T, 1, .4)), ((2, 0, 0), b))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .425, .985, .115)); c.k(h + 'f', (sg * .80, -.30, .50)); c.k(h + 'p', (sg * .10, -.35, -1 if sg * d > 0 else 1)); c.k(h + 'e', (sg * .45, -.85, -.25)); c.osc(h, (0, .030, .045), 2, .05)
    return c
@clip
def hora_l(): return _hora('hora_l', 1)
@clip
def hora_r(): return _hora('hora_r', -1)
