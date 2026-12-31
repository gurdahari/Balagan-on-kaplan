"""Clips, part 12: small life: shoes, sneezes, sun and heat, coins and cigarettes, jackets and hair, telling stories, laughing, praying, stretching, dancing.  Same conventions as pose.py."""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, pchip, TAU
from clips_author import clip, H, B, breathe, life, step, on_ground, prop
from clips_fight import act, moving
from clips_hurt import E, EASY, steps, hand, both, bare, home, knees
from clips_climb import F, rest
from clips_pairs import stroll

def stand(name, T, *keys, fps=20, frame=None, **kw):
    """loop on the spot"""
    return act(name, T, EASY, *keys, loop=True, fps=fps, frame=dict({'lh': 'chest', 'rh': 'chest'}, **(frame or {})), **kw)
def lay(c, h, *v):
    for k, q in hand(h, *v).items(): c.k(k, q)
    return c
def win(t, a, b, r=.12): return smooth(t, a, a + r) * (1 - smooth(t, b - r, b))

# ================================================================ with the own body
@clip
def tie_shoe():
    """down on the left knee, ties the right shoe, up again"""
    T = 4.8; D = dict(pel=(-.010, -.470, -.150), pelr=(30, 0, 0), chest=(44, -6, 4), head=(44, -4, 0)); c = act('tie_shoe', T, EASY, (.42, dict(pel=(0, -.220, -.050), pelr=(26, 0, 0), chest=(24, 0, 0), head=(30, 0, 0))), (.92, D), (1.80, dict(D, chest=(46, -5, 3))), (2.60, dict(D, chest=(43, -7, 4))), (3.60, D), (4.02, dict(pel=(0, -.260, -.060), pelr=(30, 0, 0), chest=(24, 0, 0), head=(14, 0, 0))), (4.46, dict(pel=(0, -.040, -.005), pelr=(8, 0, 0), chest=(7, 0, 0), head=(2, 0, 0))), frame={'lhe': 'world', 'rhe': 'world'})
    c.ch['rf'] = F((0, H), (.16, H), (.32, (-.125, .06, .13, 14, 10, 0)), (.50, (-.120, 0, .240, 8, 0, 0)), (4.02, (-.120, 0, .240, 8, 0, 0)), (4.22, (-.118, .05, .10, 14, 14, 0)), (4.40, H), (T, H)); c.ch['lf'] = F((0, H), (.36, (.127, 0, -.042, 8, 20, 0)), (.62, (.125, .03, -.24, 5, 62, 0)), (.86, (.125, .010, -.470, 4, 80, 0)), (3.66, (.125, .010, -.470, 4, 80, 0)), (3.90, (.126, .05, -.30, 6, 58, 0)), (4.16, H), (T, H)); c.k('lft', (0, (0,)), (.40, (20,)), (.86, (80,)), (3.66, (80,)), (4.1, (0,)), (T, (0,)))
    w = lambda t: win(t, 1.0, 3.45, .2); z = [(0, ())]; q = lambda sg, ph: (lambda t: w(t)[:, None] * np.stack([sg * (.030 * np.sin(TAU * 1.1 * t + ph) + .018), .034 * np.abs(np.sin(TAU * .55 * t + ph)), .010 * np.sin(TAU * 1.1 * t + 1)], -1))
    for h, sg, ph in (('lh', 1, .2), ('rh', -1, .9)):
        P = lambda x: (x, .155, .285); rest(c, h, .98, 3.50, (.0, .155, .285), (-.35, -.80, .45), p=(-.88, .05, -.30), e=(.85, -.05, -.50), a=.45, b=.40, free=[(.45, (.24, -.44, .28), (0, -.7, .7), (-.7, -.5, -.4)), (3.50, (.16, -.46, .34), (0, -.7, .7), (-.7, -.5, -.4)), (3.95, (.22, -.46, .24), (0, -.8, .55), (-.7, -.4, -.5))]); c.ch[h] = [(0., np.array([-.120 + sg * .050, .175, .285]))]; c.add(h, q(sg, ph))
    c.fem = dict(pelr=(6, 0, 0), chest=(5, 0, 0)); c.ground = on_ground([(0, 0), (.80, 0), (.92, 1), (3.62, 1), (3.76, 0), (T, 0)], .003, 2.0, [B['calfL'], B['thighL']]); return c
@clip
def drop_thing():
    """something slips out of the right hand: a grab too late, looks after it.  Goes on with pickup"""
    T = 1.35; c = act('drop_thing', T, EASY, (.20, dict(pel=(0, -.045, .010), pelr=(6, 0, 0), chest=(12, -6, 2), head=(20, -10, 0), shl=(10, 6), shr=(10, 6))), (.42, dict(pel=(-.010, -.090, .030), pelr=(16, -4, 0), chest=(20, -8, 3), head=(38, -10, 0))), (.80, dict(pel=(0, -.030, .010), pelr=(5, 0, 0), chest=(10, -3, 1), head=(36, -8, 0), shl=(12, 4), shr=(12, 4))),
        (0, hand('rh', (.165, -.300, .300), (-.10, .20, .98), (-.75, .65, 0), (.55, -.82, -.15))), (.10, hand('rh', (.185, -.290, .310), (.05, .10, 1), (-.60, .80, 0), (.55, -.82, -.15))), (.24, hand('rh', (.200, -.380, .400), (0, -.25, .97), (-.30, .95, 0), (.60, -.78, -.15))), (.42, hand('rh', (.215, -.480, .360), (0, -.75, .65), (-.70, -.2, -.5), (.65, -.65, -.35))), (.82, hand('rh', (.330, -.330, .240), (.45, .05, .90), (-.10, .98, 0), (.65, -.72, -.25))), (.24, hand('lh', (.230, -.330, .300), (-.05, .30, .95), (-.60, -.78, 0), (.70, -.65, -.25))), (.82, hand('lh', (.330, -.330, .240), (.45, .05, .90), (-.10, .98, 0), (.65, -.72, -.25))), start=hand('rh', (.165, -.300, .300), (-.10, .20, .98), (-.75, .65, 0), (.55, -.82, -.15)), hit=.10, to='pickup'); return c
NOSE = (.060, .045, .195), (-.55, .82, .05), (-.10, .10, -1), (.70, -.68, .15)
@clip
def sneeze():
    """the head goes back, waits .. and bends him over; into the elbow, as one should"""
    T = 2.3; c = act('sneeze', T, EASY, (.55, dict(pel=(0, .004, -.015), pelr=(-3, 0, 0), chest=(-9, 0, 0), head=(-18, 0, 0), shl=(12, -6), shr=(12, -6))), (.95, dict(pel=(0, .006, -.020), pelr=(-4, 0, 0), chest=(-12, 0, 0), head=(-24, 0, 0), shl=(16, -8), shr=(16, -8))), (1.08, dict(pel=(0, -.080, .010), pelr=(18, -6, 0), chest=(28, -12, 0), head=(26, -14, 0), shl=(10, 14), shr=(10, 14))), (1.24, dict(pel=(0, -.085, .012), pelr=(19, -6, 0), chest=(29, -12, 0), head=(30, -14, 0))), (1.62, dict(pel=(0, -.020, 0), pelr=(4, 0, 0), chest=(8, 0, 0), head=(12, 0, 0), shl=(3, 0), shr=(3, 0))), (1.95, dict(head=(4, 0, 0))),
        (.50, hand('rh', (.170, -.200, .300), (-.40, .80, .40), (-.40, -.10, -.90), (.70, -.70, .10))), (.92, hand('rh', (.120, -.060, .300), (-.75, .62, .15), (-.25, -.10, -.96), (.85, -.35, .35))), (1.06, hand('rh', (-.120, .060, .235), (-.94, .25, -.20), (-.15, .10, -.98), (.55, .10, .85))), (1.28, hand('rh', (-.120, .060, .235), (-.94, .25, -.20), (-.15, .10, -.98), (.55, .10, .85))), (1.62, hand('rh', (.090, -.060, .230), (-.60, .75, 0), (-.10, .10, -1), (.75, -.62, .20))), (1.84, hand('rh', (.100, -.080, .240), (-.60, .75, 0), (-.10, .10, -1), (.75, -.62, .20))), hit=1.06); return c
@clip
def fan_self():
    """too hot: the right hand fans the face, blows air up"""
    T = 2.4; c = stand('fan_self', T, (0, dict(pel=(.015, 0, 0), pelr=(0, 0, -2), chest=(2, 0, 2), head=(-6, 4, 3))), fps=24, frame={'rh': 'chest'}); lay(c, 'rh', (.120, .010, .300), (-.45, .85, .10), (-.30, .10, -.95), (.75, -.65, .10)); lay(c, 'lh', (.215, -.455, -.020), (-.45, -.80, .35), (-.80, .30, -.45), (.75, -.20, -.65))
    c.add('rhf', lambda t: np.stack([0 * t, .25 * np.sin(TAU * 8 * t / T), .75 * np.sin(TAU * 8 * t / T)], -1)); c.add('rh', lambda t: np.stack([0 * t, .012 * np.sin(TAU * 8 * t / T), .028 * np.sin(TAU * 8 * t / T)], -1)); breathe(c, 1, 1.6); c.osc('head', (3, 7, 2), 1, .1); return c
@clip
def shade_eyes():
    """a hand over the eyes against the sun, searches the distance"""
    T = 4.4; c = stand('shade_eyes', T, (0, dict(pel=(-.012, 0, .010), pelr=(3, 0, 1), chest=(4, 0, -1), head=(-3, 0, 0), shr=(8, 6))), fps=16, frame={'rh': 'head'}); lay(c, 'rh', (.105, .110, .120), (-.90, .20, .32), (-.10, -.92, .30), (.70, -.45, .55)); lay(c, 'lh', H, H, H, E['lhe']) if 0 else None
    c.osc('head', (1, 17, 0), 1); c.osc('head', (2, 5, 0), 2, .3); c.osc('chest', (0, 6, 0), 1, -.04); breathe(c, 1, 1); return c
@clip
def bite_nails():
    """nervous: the right hand at the teeth, the left one holds the elbow, looks around"""
    T = 4.0; c = stand('bite_nails', T, (0, dict(pel=(.018, -.006, 0), pelr=(0, 0, -2), chest=(9, 0, 2), head=(9, 0, 2), shl=(5, 8), shr=(7, 8))), fps=20, frame={'rh': 'head'}); lay(c, 'rh', (.052, -.140, .165), (-.45, .75, -.35), (-.30, .10, -.95), (.55, -.82, .12)); lay(c, 'lh', (-.085, -.300, .230), (-.95, .10, .15), (.05, .92, -.35), (.78, -.60, -.10))
    c.osc('rh', (.004, .004, .002), 10); c.osc('head', (1.2, 0, 0), 10, .2); c.add('head', lambda t: np.stack([0 * t, 26 * (win(t, .6, 1.5, .25) - win(t, 2.3, 3.3, .25)), 0 * t], -1)); c.osc('pel', (.008, 0, 0), 1); breathe(c, 2, 1.2); return c

# ================================================================ with small things
@clip
def count_coins():
    """a few coins on the left palm, the right finger pushes them one by one, the lips count"""
    T = 3.0; c = stand('count_coins', T, (0, dict(chest=(7, 0, 0), head=(31, 6, 0))), fps=20); lay(c, 'lh', (.075, -.250, .300), (-.35, .05, .94), (-.12, .98, 0), (.60, -.78, -.15)); lay(c, 'rh', (.030, -.165, .335), (-.40, -.62, .50), (-.45, -.50, -.72), (.80, -.55, 0)); b = lambda t: np.abs(np.sin(TAU * 3 * t / T))
    c.add('rh', lambda t: np.stack([.022 * np.sin(TAU * t / T), -.020 * b(t), .016 * np.sin(TAU * 3 * t / T)], -1)); c.osc('head', (1.5, 2, 0), 3, .1); breathe(c, 1, .8); return prop(c, 'item', 'handL', time=.1)
@clip
def light_up():
    """a cigarette between the lips, the left hand keeps the wind away, two clicks of the lighter, the first puff.  Goes on with smoke"""
    T = 2.8; c = act('light_up', T, EASY, (.50, dict(pel=(0, -.006, 0), chest=(9, 0, 0), head=(16, 0, 0), shl=(9, 8), shr=(9, 8))), (1.75, dict(chest=(9, 0, 0), head=(17, 0, 0), shl='=', shr='=')), (2.05, dict(chest=(2, 0, 0), head=(-4, 0, 0))), (2.45, dict(chest=(0, 0, 0), head=(-10, 4, 0))),
        (.55, hand('rh', (.055, -.105, .235), (-.50, .80, .10), (-.55, -.10, -.82), (.72, -.68, .10))), (1.75, hand('rh', (.055, -.105, .235), (-.50, .80, .10), (-.55, -.10, -.82), (.72, -.68, .10))), (2.30, hand('rh', (.230, -.380, .260), (-.05, -.10, .99), (-.80, -.55, 0), (.60, -.75, -.25))), (.55, hand('lh', (.085, -.080, .245), (-.62, .78, .05), (-.40, .05, -.92), (.78, -.60, .15))), (1.80, hand('lh', (.085, -.080, .245), (-.62, .78, .05), (-.40, .05, -.92), (.78, -.60, .15))), frame={'lh': 'chest', 'rh': 'chest'}, hit=1.35, to='smoke')
    k = lambda t: np.exp(-((t - .85) / .045) ** 2) + np.exp(-((t - 1.25) / .045) ** 2); c.add('rh', lambda t: np.stack([0 * t, -.014 * k(t), 0 * t], -1)); return c
@clip
def vape():
    """a long pull at an e-cigarette, a longer cloud into the sky"""
    T = 6.0; c = stand('vape', T, (0, dict(pel=(-.014, 0, 0), pelr=(0, 0, 1), chest=(2, 0, 0), head=(2, 0, 0))), (.9, dict(head=(3, 0, 0), chest=(4, 0, 0))), (1.9, dict(head=(-3, 0, 0), chest=(-2, 0, 0))), (2.6, dict(head=(0, 8, 0))), (3.0, dict(head=(-20, 12, 0), chest=(-3, 0, 0))), (4.0, dict(head=(-18, 14, 0), chest=(2, 0, 0))), (4.8, dict(head=(2, 4, 0), chest=(2, 0, 0))),
        fps=16); K1 = ((.200, -.390, .230), (-.15, .05, .98), (-.80, .55, 0), (.58, -.78, -.25)); K2 = ((.055, .000, .195), (-.45, .80, -.10), (-.45, .10, -.90), (.68, -.72, .10))
    for i, n in enumerate(('', 'f', 'p', 'e')): sg = np.array([-1, 1, 1]); a, b = np.array(K1[i]) * sg, np.array(K2[i]) * sg; c.k('rh' + n, (0, a), (.35, a), (.85, b), (1.95, b), (2.5, a), (5.6, a))
    c.points['prop'] = 'handR'; return prop(c, 'item', 'handR', time=1.2)
UMB = (.135, -.160, .270), (-.15, .85, .50), (-.95, -.10, -.25), (.62, -.76, -.15)
@clip
def open_umbrella():
    """points it at the sky, pushes, there it is.  Goes on with stand_umbrella or walk_umbrella"""
    T = 1.5; c = act('open_umbrella', T, EASY, (.35, dict(chest=(7, 0, 0), head=(18, 4, 0))), (.70, dict(chest=(-2, 0, 0), head=(-8, 0, 0))), (1.0, dict(chest=(0, 0, 0), head=(-10, 0, 0))), (.35, hand('rh', (.110, -.330, .300), (-.35, .35, .87), (-.90, .10, -.35), (.60, -.78, -.15))), (.35, hand('lh', (.015, -.230, .345), (-.55, .55, .62), (-.55, .10, -.82), (.75, -.62, -.10))), (.62, hand('rh', (.120, -.230, .300), (-.25, .70, .66), (-.93, 0, -.30), (.62, -.76, -.15))), (.62, hand('lh', (-.020, .070, .370), (-.50, .78, .35), (-.60, .10, -.78), (.75, -.60, .15))), (.80, hand('lh', (-.010, .100, .360), (-.40, .85, .30), (-.60, .10, -.78), (.75, -.60, .15))), (1.0, hand('rh', *UMB)), end=hand('rh', *UMB), frame={'lh': 'chest', 'rh': 'chest'}, hit=.66, to='stand_umbrella'); return c

# ================================================================ clothes and hair
@clip
def jacket_on():
    """right sleeve, a swing round the back, left sleeve, a pull at the front"""
    T = 3.6; c = act('jacket_on', T, EASY, (.45, dict(chest=(8, -10, 0), head=(14, -16, 0), pel=(0, -.010, 0))), (.95, dict(chest=(2, -20, 4), head=(4, -24, 0), pelr=(0, -10, 0), shr=(4, -10))), (1.40, dict(chest=(4, 14, -5), head=(8, 30, 0), pelr=(0, 6, 0), shl=(6, -14))), (1.95, dict(chest=(8, 18, -4), head=(12, 24, 0), pelr=(0, 8, 0), shl=(4, -8))), (2.45, dict(chest=(-4, 0, 0), head=(4, 0, 0), pelr=(0, 0, 0), shl=(12, 6), shr=(12, 6))), (2.95, dict(chest=(3, 0, 0), head=(20, 0, 0), shl=(3, 4), shr=(3, 4))), (3.25, dict(head=(8, 0, 0))),
        (.45, hand('lh', (.060, -.180, .380), (-.60, .15, .78), (-.55, -.40, -.73), (.75, -.62, -.10))), (.45, hand('rh', (.230, -.260, .330), (-.10, -.20, .97), (-.85, -.50, 0), (.65, -.70, -.25))), (.92, hand('rh', (.500, -.080, .180), (.80, .05, .58), (-.30, -.92, .20), (.55, -.75, -.35))), (.92, hand('lh', (-.150, -.080, .280), (-.90, .20, .30), (-.25, -.40, -.88), (.70, -.55, .30))), (1.40, hand('rh', (.260, .060, .260), (-.30, .85, .40), (-.80, .10, -.55), (.80, -.55, -.10))), (1.40, hand('lh', (.330, -.400, -.180), (.25, -.75, -.60), (-.40, -.60, .68), (.70, -.10, -.75))), (1.95, hand('lh', (.480, -.160, .150), (.70, .05, .70), (-.35, -.92, .15), (.55, -.70, -.45))),
        (1.95, hand('rh', (.150, -.070, .230), (-.55, .75, .30), (-.40, -.15, -.90), (.78, -.60, .05))), (2.42, both(((.110, -.080, .235), (-.45, .82, .20), (-.45, .10, -.88), (.78, -.60, .10)))), (2.92, both(((.075, -.370, .235), (-.50, -.45, .70), (-.55, -.20, -.80), (.78, -.55, -.20)))), frame={'lh': 'chest', 'rh': 'chest'}); return c
@clip
def tie_hair():
    """both hands behind the head: gathers the hair, three turns of the band, a check"""
    T = 4.2; N = ((.055, -.015, -.115), (-.55, .55, -.45), (-.35, .10, .92), (.90, .10, -.15)); c = act('tie_hair', T, EASY, (.70, dict(chest=(5, 0, 0), head=(13, 0, 0), shl=(12, -4), shr=(12, -4))), (3.10, dict(chest=(5, 0, 0), head=(14, 0, 0), shl='=', shr='=')), (3.60, dict(chest=(1, 0, 0), head=(-2, 8, 3))), frame={'lh': 'head', 'rh': 'head', 'lh2': 'chest', 'rh2': 'chest', 'lhe': 'chest', 'rhe': 'chest'})
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, np.pi)):
        m = lambda v: (sg * v[0], v[1], v[2]); a = [(0, m(N[0])), (.75, m((.105, .080, -.020))), (1.15, m(N[0])), (T, m(N[0]))]; c.k(h, *a); c.k(h + 'f', m(N[1])); c.k(h + 'p', m(N[2])); c.k(h + 'e', (0, m((.6, -.7, -.3))), (.7, m((.92, .25, .10))), (3.2, m((.92, .25, .10))), (T, m((.45, -.8, -.45)))); c.add(h, lambda t, sg=sg, ph=ph: (win(t, 1.2, 3.1, .2))[:, None] * np.stack([.022 * np.cos(TAU * 1.6 * t + ph), .022 * np.sin(TAU * 1.6 * t + ph), .012 * np.sin(TAU * 1.6 * t)], -1))
        c.k(h + '2', (0, H), (.45, m((.26, .04, .30))), (3.45, m((.27, .06, .24))), (3.85, m((.27, -.38, .18))), (T, H)); c.k(h + '2f', (0, H), (.45, m((-.2, .9, .2))), (3.45, m((-.2, .8, .4))), (3.9, m((0, -.8, .5))), (T, H)); c.k(h + '2p', (0, H), (.45, m((-.9, 0, -.3))), (3.45, m((-.8, -.3, 0))), (3.9, m((-.9, -.2, 0))), (T, H)); step(h + 'm', c, (0, 1), (.40, 1), (.74, 0), (3.12, 0), (3.48, 1), (T, 1))
    return c

# ================================================================ talking and feeling
@clip
def walk_back_tell():
    """walks backwards in front of the others and tells the whole story with both hands; 0.85 m/s"""
    c = moving('walk_back_tell', 'walk_slow_01', .85, 180, back=True, cycle=1.24, cycles=3, swing=.2, lean=1); c.meta.pop('hipYaw', 0); c.k('headref', 1.0); c.k('head', (-2, 0, 0)); w = lambda t, n, ph=0: np.sin(TAU * (n * t / c.T + ph)); c.osc('head', (3, 13, 3), 2, .1); c.osc('head', (3, 0, 0), 5); c.k('chest', (2, 0, 0)); c.osc('chest', (2, 6, 0), 2, .05)
    lay(c, 'lh', (.250, -.200, .330), (-.10, .45, .88), (-.55, .70, -.10), (.68, -.70, -.20)); lay(c, 'rh', (.250, -.170, .330), (-.10, .45, .88), (-.55, .70, -.10), (.68, -.70, -.20))
    c.add('lh', lambda t: np.stack([.075 * w(t, 3, .1), .085 * w(t, 4, .2) + .04 * w(t, 7), .055 * w(t, 5, .4)], -1)); c.add('rh', lambda t: np.stack([-.085 * w(t, 2, .3), .100 * w(t, 5, .6) + .04 * w(t, 6, .3), .060 * w(t, 4, .1)], -1)); c.add('lhp', lambda t: np.stack([.3 * w(t, 2), .5 * w(t, 3, .2), 0 * t], -1)); c.add('rhp', lambda t: np.stack([-.3 * w(t, 2, .5), .5 * w(t, 4, .1), 0 * t], -1)); return c
@clip
def mimic():
    """does somebody's walk and somebody's voice: chest out, elbows out, a duck's beak with the hand, bows to his public"""
    T = 4.2; w = lambda t, n, a, b: win(t, a, b, .2) * np.sin(TAU * n * t); c = act('mimic', T, EASY, (.45, dict(pel=(0, -.030, .030), pelr=(-9, 0, 0), chest=(-7, 0, 0), head=(-8, 0, 0), shl=(12, -6), shr=(12, -6))), (1.85, dict(pel=(0, -.030, .030), pelr=(-9, 0, 0), chest=(-7, 0, 0), head=(-8, 0, 0), shl='=', shr='=')), (2.25, dict(pel=(0, -.010, 0), pelr=(2, 0, 0), chest=(4, 0, 0), head=(2, -16, 6), shl=(2, 0), shr=(4, 0))), (3.25, dict(head=(4, -14, 6))), (3.62, dict(pel=(0, -.030, -.040), pelr=(20, 0, 0), chest=(16, 0, 0), head=(16, 0, 0))), (.45, both(((.345, -.330, .060), (.10, -.95, .25), (-.70, -.10, -.70), (.80, -.45, -.40)))), (1.85, both(((.345, -.330, .060), (.10, -.95, .25), (-.70, -.10, -.70), (.80, -.45, -.40)))),
        (2.25, hand('rh', (.240, .040, .330), (-.35, .30, .88), (-.45, -.88, .10), (.72, -.68, -.10))), (3.25, hand('rh', (.240, .040, .330), (-.35, .30, .88), (-.45, -.88, .10), (.72, -.68, -.10))), (3.62, hand('rh', (.050, -.300, .280), (-.85, -.20, .45), (-.20, -.10, -.97), (.75, -.60, -.10))), (3.62, hand('lh', (.420, -.300, -.060), (.75, -.55, -.20), (-.50, -.70, .30), (.70, -.50, -.50))))
    c.add('pel', lambda t: np.stack([.045 * w(t, 1.4, .35, 1.95), .012 * np.abs(w(t, 1.4, .35, 1.95)), 0 * t], -1)); c.add('pelr', lambda t: np.stack([0 * t, 9 * w(t, 1.4, .35, 1.95), -6 * w(t, 1.4, .35, 1.95)], -1)); c.add('chest', lambda t: np.stack([0 * t, -10 * w(t, 1.4, .35, 1.95), 8 * w(t, 1.4, .35, 1.95)], -1)); c.add('head', lambda t: np.stack([5 * w(t, 3.2, 2.2, 3.3), 0 * t, -4 * w(t, 1.4, .35, 1.95) + 5 * w(t, 1.6, 2.2, 3.3)], -1)); c.add('rhf', lambda t: np.stack([0 * t, .55 * w(t, 3.2, 2.2, 3.3), 0 * t], -1)); return c
@clip
def laugh_bent():
    """cannot stand upright for laughing: a hand on the knee, one on the belly, a slap on the thigh now and then"""
    T = 3.6; c = stand('laugh_bent', T, (0, dict(pel=(0, -.110, -.060), pelr=(30, 0, 0), chest=(28, 0, 0), head=(10, 0, 4), shl=(8, 8), shr=(8, 8), lf=(.150, 0, .020, 12, 0, 0), rf=(-.150, 0, -.030, 24, 0, 0))), fps=24); lay(c, 'rh', (.195, -.455, .300), (-.10, -.75, .65), (-.45, -.60, -.65), (.80, -.35, -.45)); lay(c, 'lh', (.100, -.375, .215), (-.95, -.12, .15), (-.10, .05, -1), (.85, -.35, -.35)); g = lambda t: .55 + .45 * np.sin(TAU * t / T)
    c.add('chest', lambda t: np.stack([3.4 * g(t) * np.sin(TAU * 14 * t / T) - 7 * np.sin(TAU * t / T), 0 * t, 2.5 * np.sin(TAU * 2 * t / T)], -1)); c.add('pel', lambda t: np.stack([.012 * np.sin(TAU * t / T), .009 * g(t) * np.sin(TAU * 14 * t / T + 1), 0 * t], -1)); c.add('head', lambda t: np.stack([4 * g(t) * np.sin(TAU * 14 * t / T + .7) - 16 * np.sin(TAU * t / T), 9 * np.sin(TAU * 2 * t / T + .5), 4 * np.sin(TAU * 2 * t / T)], -1)); s = lambda t: win(t, 1.2, 2.2, .1) * np.maximum(0, np.sin(TAU * 2.5 * (t - 1.2))); c.add('rh', lambda t: np.stack([-.03 * s(t), .16 * s(t), .02 * s(t)], -1)); return c
@clip
def pray_sway():
    """in prayer: feet together, an open book in both hands, sways quietly forwards and back"""
    T = 2.6; c = stand('pray_sway', T, (0, dict(pelr=(1, 0, 0), chest=(6, 0, 0), head=(20, 0, 0), lf=(.075, 0, -.015, 6, 0, 0), rf=(-.075, 0, -.015, 6, 0, 0))), fps=20)
    for h in ('lh', 'rh'): lay(c, h, (.090, -.195, .270), (-.40, .72, .56), (-.35, .55, -.75), (.55, -.82, -.15))
    c.osc('pelr', (4.5, 0, 0), 1); c.osc('pel', (0, -.004, .022), 1, .02); c.osc('chest', (5, 0, 0), 1, -.05); c.osc('head', (3, 0, 0), 1, -.10); c.osc('head', (0, 2, 0), 1, .3); return prop(c, 'book', 'handL', time=.2)
@clip
def pray_bow():
    """knees, a bow from the hips, upright again; the book stays in the hands"""
    T = 3.0; b = dict(pelr=(1, 0, 0), chest=(6, 0, 0), head=(20, 0, 0), lf=(.075, 0, -.015, 6, 0, 0), rf=(-.075, 0, -.015, 6, 0, 0)); c = act('pray_bow', T, dict(EASY, **b, **{k: v for h in ('lh', 'rh') for k, v in hand(h, (.090, -.195, .270), (-.40, .72, .56), (-.35, .55, -.75), (.55, -.82, -.15)).items()}), (.45, dict(pel=(0, -.060, 0), pelr=(6, 0, 0), chest=(12, 0, 0))), (1.05, dict(pel=(0, -.030, -.120), pelr=(48, 0, 0), chest=(30, 0, 0), head=(56, 0, 0))), (1.70, dict(pel=(0, -.030, -.120), pelr=(48, 0, 0), chest=(30, 0, 0), head=(56, 0, 0))), (2.45, dict(pel=(0, 0, 0), pelr=(1, 0, 0), chest=(5, 0, 0), head=(12, 0, 0))), fps=20); return prop(c, 'book', 'handL', time=.2)

# ================================================================ before the run
@clip
def stretch_leg():
    """stands on the left leg, pulls the right heel to the seat of the trousers, the left arm keeps the balance"""
    T = 5.2; Q = dict(pel=(.055, -.012, .010), pelr=(3, 0, -2), chest=(3, -6, 2), head=(0, 6, 0)); c = act('stretch_leg', T, EASY, (.55, dict(pel=(.050, -.030, 0), pelr=(12, -6, -2), chest=(12, -14, 4), head=(20, -10, 0))), (1.05, Q), (2.6, dict(Q, pel=(.060, -.010, .012), pelr=(5, 0, -2))), (4.0, Q), (4.45, dict(pel=(.040, -.020, 0), pelr=(4, 0, 0), chest=(5, 0, 0), head=(6, 0, 0))), fps=20)
    c.ch['rf'] = F((0, H), (.20, H), (.60, (-.130, .30, -.34, 12, 62, 0)), (1.05, (-.125, .52, -.28, 8, 96, 0)), (4.05, (-.125, .52, -.28, 8, 96, 0)), (4.45, (-.130, .22, -.22, 12, 60, 0)), (4.80, H), (T, H)); c.k('rf2', (-.095, -.340, -.300, 6, 100)); step('rfm', c, (0, 0), (.45, 0), (.95, 1), (4.05, 1), (4.40, 0), (T, 0)); c.k('rft', 0.0); c.k('rfk', (0, (0,)), (T, (0,)))
    c.k('rh', (0, H), (.55, (-.250, -.500, -.120)), (1.00, (-.200, -.560, -.260)), (4.05, (-.200, -.560, -.260)), (4.45, (-.270, -.500, -.060)), (T, H)); c.k('rhf', (0, H), (.55, (0, -.8, -.6)), (1.0, (.15, -.80, -.55)), (4.05, (.15, -.80, -.55)), (T, H)); c.k('rhp', (0, H), (1.0, (.90, -.10, .35)), (4.05, (.90, -.10, .35)), (T, H)); c.k('rhe', (0, E['rhe']), (1.0, (-.70, .10, -.70)), (4.05, (-.70, .10, -.70)), (T, E['rhe']))
    c.k('lh', (0, H), (.70, (.420, -.220, .200)), (1.10, (.520, -.050, .140)), (4.00, (.520, -.050, .140)), (4.50, (.380, -.340, .140)), (T, H)); c.k('lhf', (0, H), (1.1, (.92, .05, .30)), (4.0, (.92, .05, .30)), (T, H)); c.k('lhp', (0, H), (1.1, (0, -1, 0)), (4.0, (0, -1, 0)), (T, H)); return c
@clip
def stretch_side():
    """hands together over the head, long to the left, long to the right"""
    T = 4.6; U = both(((.060, .500, .040), (-.20, .97, 0), (-.95, -.10, .10), (.90, .10, -.20))); c = act('stretch_side', T, EASY, (.75, dict(pel=(0, .004, 0), chest=(-4, 0, 0), head=(-6, 0, 0), shl=(16, 0), shr=(16, 0), lf=(.190, 0, 0, 12, 0, 0), rf=(-.190, 0, 0, 16, 0, 0))), (1.55, dict(pel=(-.050, -.010, 0), pelr=(0, 0, -5), chest=(0, 0, -24), head=(0, 0, -12))), (2.10, dict(pel=(-.050, -.010, 0), pelr=(0, 0, -5), chest=(0, 0, -26), head=(0, 0, -12))), (2.95, dict(pel=(.050, -.010, 0), pelr=(0, 0, 5), chest=(0, 0, 24), head=(0, 0, 12))), (3.50, dict(pel=(.050, -.010, 0), pelr=(0, 0, 5), chest=(0, 0, 26), head=(0, 0, 12), shl='=', shr='=')), (4.05, dict(pel=(0, 0, 0), pelr=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), shl=(4, 0), shr=(4, 0))),
        (.40, both(((.380, -.050, .160), (.70, .50, .40), (-.10, -.40, .90), (.75, -.55, -.35)))), (.78, U), (3.50, U), (4.02, both(((.430, -.060, .080), (.85, .10, .30), (-.10, -.98, 0), (.70, -.60, -.40)))), fps=20)
    c.ch['lf'] = F((0, H), (.15, H), (.40, (.165, .035, -.02, 12, 4, 0)), (.62, (.190, 0, 0, 12, 0, 0)), (3.95, (.190, 0, 0, 12, 0, 0)), (4.15, (.155, .035, -.02, 11, 4, 0)), (4.35, H), (T, H)); c.ch['rf'] = F((0, H), (T, H)); return c

# ================================================================ dancing, 120 beats a minute = 0.5 s
@clip
def dance_mizrahi():
    """arms up, the wrists turn, the hips answer, small steps from side to side"""
    T = 4.0; w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c = stand('dance_mizrahi', T, (0, dict(pel=(0, -.045, 0), chest=(-3, 0, 0), head=(-4, 0, 0), shl=(10, 0), shr=(10, 0))), fps=24)
    c.add('pel', lambda t: np.stack([.075 * w(t, 2), .018 * w(t, 8, .1), 0 * t], -1)); c.add('pelr', lambda t: np.stack([0 * t, 9 * w(t, 2, .1), 8 * w(t, 4, .05)], -1)); c.add('chest', lambda t: np.stack([2 * w(t, 8), -8 * w(t, 2, .1), -8 * w(t, 4, .02)], -1)); c.add('head', lambda t: np.stack([2 * w(t, 8, .2), 14 * w(t, 1), 6 * w(t, 2, .1)], -1))
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)): lay(c, h, (.300, .200, .180), (-.20, .95, .20), (-.60, 0, .75), (.85, -.50, .05)); c.add(h, lambda t, sg=sg, ph=ph: np.stack([sg * .05 * w(t, 2, ph), .075 * w(t, 2, ph + .25), .045 * w(t, 4, ph)], -1)); c.add(h + 'p', lambda t, sg=sg, ph=ph: np.stack([sg * .9 * w(t, 4, ph), 0 * t, .7 * w(t, 4, ph + .25)], -1)); c.add(h + 'f', lambda t, sg=sg, ph=ph: np.stack([sg * .35 * w(t, 4, ph + .1), 0 * t, .35 * w(t, 4, ph + .35)], -1))
    for f, sg, ph in (('lf', 1, .0), ('rf', -1, .5)): u = lambda t, ph=ph: np.mod(2 * t / T + ph, 1); c.k(f, (sg * .135, 0, .010, 14, 0, 0)); c.add(f, lambda t, sg=sg, u=u: np.stack([sg * .045 * np.sin(TAU * u(t)), .045 * np.maximum(0, np.sin(TAU * u(t))) ** 2, .02 * np.sin(TAU * u(t)), 0 * t, 18 * np.maximum(0, np.sin(TAU * u(t) + .4)), 0 * t], -1))
    c.meta['beats'] = 8; return c
@clip
def dance_techno():
    """step and close, fists in front, the head on every beat"""
    T = 2.0; w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c = stand('dance_techno', T, (0, dict(pel=(0, -.070, 0), pelr=(6, 0, 0), chest=(10, 0, 0), head=(2, 0, 0))), fps=30)
    c.add('pel', lambda t: np.stack([.085 * w(t, 1), .030 * w(t, 4, .1), 0 * t], -1)); c.add('pelr', lambda t: np.stack([0 * t, 10 * w(t, 1, .1), -3 * w(t, 1)], -1)); c.add('chest', lambda t: np.stack([5 * w(t, 4, .05), -14 * w(t, 2, .1), 4 * w(t, 1)], -1)); c.add('head', lambda t: np.stack([8 * w(t, 4, .15), 6 * w(t, 1), 0 * t], -1))
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)): lay(c, h, (.185, -.120, .330), (-.25, .55, .80), (-.80, -.45, -.10), (.75, -.65, -.15)); c.add(h, lambda t, sg=sg, ph=ph: np.stack([-sg * .03 * w(t, 2, ph), .105 * w(t, 2, ph), .080 * w(t, 2, ph + .15)], -1))
    for f, sg, ph in (('lf', 1, .0), ('rf', -1, .5)): u = lambda t, ph=ph: np.mod(t / T + ph, 1); c.k(f, (sg * .170, 0, -.01, 14, 0, 0)); c.add(f, lambda t, sg=sg, u=u: np.stack([sg * .075 * np.cos(TAU * u(t)), .055 * np.maximum(0, -np.sin(TAU * u(t))) ** 1.5, 0 * t, 0 * t, 20 * np.maximum(0, -np.sin(TAU * u(t) - .5)), 0 * t], -1))
    c.meta['beats'] = 4; return c
@clip
def dance_slow():
    """eyes closed, arms loose, sways from foot to foot"""
    T = 6.0; w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c = stand('dance_slow', T, (0, dict(pel=(0, -.030, 0), chest=(3, 0, 0), head=(-7, 0, 0))), fps=16)
    c.add('pel', lambda t: np.stack([.095 * w(t, 2), -.018 * np.abs(w(t, 2)), .02 * w(t, 1)], -1)); c.add('pelr', lambda t: np.stack([0 * t, 7 * w(t, 1, .1), 5 * w(t, 2, .02)], -1)); c.add('chest', lambda t: np.stack([2 * w(t, 2, .2), 6 * w(t, 1, .2), -7 * w(t, 2, -.04)], -1)); c.add('head', lambda t: np.stack([5 * w(t, 2, .3), 9 * w(t, 1, .3), 9 * w(t, 2, -.08)], -1))
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .4)): lay(c, h, (.360, -.230, .200), (.25, .15, .95), (-.35, -.92, 0), (.75, -.60, -.30)); c.add(h, lambda t, sg=sg, ph=ph: np.stack([sg * .06 * w(t, 2, ph), .120 * w(t, 1, ph), .07 * w(t, 2, ph + .2)], -1)); c.add(h + 'f', lambda t, sg=sg, ph=ph: np.stack([sg * .3 * w(t, 2, ph), .45 * w(t, 1, ph - .1), 0 * t], -1))
    for f, sg, ph in (('lf', 1, .0), ('rf', -1, .5)): c.k(f, (sg * .165, 0, -.01, 14, 0, 0)); c.add(f, lambda t, ph=ph: np.stack([0 * t, 0 * t, 0 * t, 0 * t, 22 * np.maximum(0, -w(t, 2, ph)) ** 2, 0 * t], -1))
    c.meta['beats'] = 8; return c
@clip
def dance_jump():
    """both arms up, both feet off the ground on every second beat"""
    T = 1.0; u = lambda t: np.mod(t / T, 1); a = lambda t: np.clip((u(t) - .42) / .58, 0, 1); c = stand('dance_jump', T, (0, dict(pel=(0, -.050, 0), pelr=(4, 0, 0), chest=(2, 0, 0), head=(-8, 0, 0), shl=(14, 0), shr=(14, 0))), fps=30)
    c.add('pel', lambda t: np.stack([0 * t, np.where(u(t) < .42, -.130 * np.sin(np.pi * u(t) / .42), .185 * np.sin(np.pi * a(t))), 0 * t], -1)); c.add('chest', lambda t: np.stack([np.where(u(t) < .42, 6 * np.sin(np.pi * u(t) / .42), -6 * np.sin(np.pi * a(t))), 0 * t, 0 * t], -1)); c.osc('head', (4, 0, 0), 1, .3)
    for h, sg in (('lh', 1), ('rh', -1)): lay(c, h, (.270, .340, .160), (-.05, .95, .30), (-.55, -.15, .80), (.85, -.35, -.10)); c.add(h, lambda t, sg=sg: np.stack([sg * .03 * np.sin(TAU * u(t)), np.where(u(t) < .42, -.055 * np.sin(np.pi * u(t) / .42), .075 * np.sin(np.pi * a(t))), 0 * t], -1))
    for f, sg in (('lf', 1), ('rf', -1)): c.k(f, (sg * .120, 0, -.01, 12, 0, 0)); c.add(f, lambda t, sg=sg: np.stack([0 * t, .130 * np.sin(np.pi * a(t)) ** 1.4, -.02 * np.sin(np.pi * a(t)), 0 * t, np.where(u(t) < .42, 22 * (1 - smooth(u(t), 0, .16)) + 30 * smooth(u(t), .27, .42), 30 - 8 * smooth(a(t), .3, .9)), 0 * t], -1))
    c.meta['beats'] = 2; return c
@clip
def dance_old():
    """the uncle at the wedding: elbows, thumbs up, half a step left, half a step right, never quite on the beat"""
    T = 4.0; w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c = stand('dance_old', T, (0, dict(pel=(0, -.060, -.010), pelr=(7, 0, 0), chest=(8, 0, 0), head=(-4, 0, 0))), fps=24)
    c.add('pel', lambda t: np.stack([.060 * w(t, 2), .016 * w(t, 8, .15), 0 * t], -1)); c.add('pelr', lambda t: np.stack([0 * t, 7 * w(t, 2, .15), 4 * w(t, 2, .05)], -1)); c.add('chest', lambda t: np.stack([3 * w(t, 8), 8 * w(t, 2, .4), -5 * w(t, 2)], -1)); c.add('head', lambda t: np.stack([3 * w(t, 8, .2), 17 * w(t, 1, .1), 5 * w(t, 2)], -1))
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)): lay(c, h, (.245, -.130, .270), (-.20, .60, .75), (-.85, -.20, -.40), (.88, -.42, -.10)); c.add(h, lambda t, sg=sg, ph=ph: np.stack([sg * .035 * w(t, 4, ph), .085 * w(t, 4, ph), .040 * w(t, 4, ph + .2)], -1)); c.add(h + 'e', lambda t, sg=sg, ph=ph: np.stack([0 * t, .35 * w(t, 4, ph), 0 * t], -1))
    for f, sg, ph in (('lf', 1, .0), ('rf', -1, .5)): u = lambda t, ph=ph: np.mod(2 * t / T + ph, 1); c.k(f, (sg * .150, 0, -.01, 18, 0, 0)); c.add(f, lambda t, sg=sg, u=u: np.stack([sg * .035 * np.sin(TAU * u(t)), .030 * np.maximum(0, np.sin(TAU * u(t))), 0 * t, 0 * t, 10 * np.maximum(0, np.sin(TAU * u(t) + .4)), 0 * t], -1))
    c.meta['beats'] = 8; return c
