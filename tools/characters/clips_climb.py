"""Clips, part 9: over, under and along things, on the ground, falling and getting up.

obstacle = height of the thing and where it begins and ends in front of the start; edge = [height, distance] of the ledge or branch a person hangs from; side = way to the own left in m/s;
hang.pel is the first picture of pull_up; PRONE (lie_belly) is the last picture of trip_fall and the first of get_up_belly, LIE (lie_back) the last of slip_fall and faint and the first of get_up_hurt.
Same conventions as pose.py.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, pchip, TAU
from clips_author import clip, H, B, breathe, life, step, on_ground, rods, climb_up, TRUNK, ARMS, LIE
from clips_fight import act
from clips_hurt import E, EASY, hand, both, bare, home, LEGS, knees, lp, track_

END = 'end'; LEGS4 = LEGS + [B[n] for n in ('footL', 'footR')]
def go(name, T, *keys, to=None, path=None, fps=30, base=EASY, **kw):
    """stands, does something, stands at the end of the way"""
    way = to or (path[-1][1], 0, path[-1][2]); c = act(name, T, base, *keys, fps=fps, end=dict(pel=tuple(way), lf=END, rf=END), **kw); c.meta['move' if to else 'path'] = [list(q) if path else q for q in (path or to)]; return c
def ks(v, sg=1):
    """one value or [(t, v), ..], x mirrored for the right hand"""
    v = v if isinstance(v, list) else [(0., v)]; return [(t, q if isinstance(q, str) else (sg * q[0], q[1], q[2])) for t, q in v]
def rest(c, h, on, off, at, f, free=(), p=(0, -1, 0), e=(.75, -.4, -.4), a=.12, b=.16, start=(H, H, H), end=(H, H, H)):
    """hand h lies on something of the world from `on` to `off`; before and after it moves freely in the frame of the chest: free = [(t, place, fingers, palm), ..]; everything written for the left hand"""
    T = c.T; sg = 1 if h == 'lh' else -1; c.frame[h] = 'world'; c.frame[h + '2'] = 'chest'; c.frame[h + 'e'] = 'world'
    for k, v in (('', at), ('f', f), ('p', p), ('e', e)): c.ch.pop(h + k, 0); c.k(h + k, *ks(v, sg))
    fr = [(0., *start)] + list(free) + ([(T, *end)] if not free or free[-1][0] < T else [])
    for i, k in ((1, '2'), (2, '2f'), (3, '2p')): c.k(h + k, *ks([(q[0], q[i]) for q in fr], sg))
    step(h + 'm', c, *([(0, 1), (on - a, 1), (on, 0)] if on > 0 else [(0, 0)]), *([(off, 0), (off + b, 1), (T, 1)] if off < T else [(T, 0)])); return c
def lane(c, ch, base, phase, duty, stride, lift):
    """planted point that travels to the own right under a person who moves to the own left"""
    n = len(base); c.k(ch, tuple(base))
    def f(t): u = lp(t / c.T, phase, duty); a = np.clip(u - 1, 0, 1); o = np.zeros((len(t), n)); o[:, 0] = np.where(u <= 1, .5 - u, -.5 + a * a * (3 - 2 * a)) * stride; o[:, 1] = lift * np.sin(np.pi * a) ** 2; return o
    c.add(ch, f); return c
def F(*k): return [(t, v if isinstance(v, str) else np.array(v, float)) for t, v in k]
def box(y, z0, z1, x=.42): return lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-x, 0, z0]), np.array([x, y, z1]), (150, 120, 90))
FREE = [(.26, -.46, .26), (.05, -.60, .80), (-.80, -.55, -.10)]

# ================================================================ up
@clip
def climb_low():
    """on to a wall of 1 m: both hands on top, a push, one foot up, stands"""
    T = 1.35; X = (0, 1.0, .74); c = go('climb_low', T, (.14, dict(pel=(0, -.15, .06), pelr=(20, 0, 0), chest=(14, 0, 0), head=(8, 0, 0))), (.30, dict(pel=(.01, .16, .20), pelr=(32, 0, 4), chest=(18, 0, 0), head=(16, 0, 0))), (.46, dict(pel=(.03, .34, .30), pelr=(44, 0, 7), chest=(24, 0, 0), head=(24, 0, 0))),
            (.66, dict(pel=(.03, .47, .50), pelr=(42, 0, 3), chest=(24, 0, 0), head=(22, 0, 0))), (.88, dict(pel=(-.02, .70, .66), pelr=(26, 0, -2), chest=(18, 0, 0), head=(10, 0, 0))), (1.10, dict(pel=(0, .92, .73), pelr=(8, 0, 0), chest=(8, 0, 0), head=(2, 0, 0))), to=X, obstacle=dict(height=1.0, near=.40))
    c.ch['lf'] = F((0, H), (.12, H), (.22, (.125, .03, -.01, 9, 48, 0)), (.32, (.125, .20, .02, 8, 50, 0)), (.48, (.13, .44, .09, 8, 42, 0)), (.64, (.13, .84, .16, 8, 48, 0)), (.77, (.13, 1.12, .42, 9, 38, 0)), (.90, (.128, 1.05, .66, 10, 6, 0)), (.97, END), (T, END))
    c.ch['rf'] = F((0, H), (.10, H), (.18, (-.13, .12, .06, 16, 46, 0)), (.30, (-.17, .60, .14, 14, 34, 0)), (.42, (-.18, 1.08, .32, 14, 22, 0)), (.50, (-.16, 1.05, .60, 18, 0, 0)), (.55, (-.15, 1.0, .64, 18, 0, 0)), (1.06, (-.15, 1.0, .64, 18, 4, 0)), (1.15, (-.135, 1.03, .69, 20, 8, 0)), (1.23, END), (T, END))
    for h, x in (('lh', 0.), ('rh', .05)): rest(c, h, .19, .72 + x, (.25, 1.065, .60), (-.25, -.05, 1), a=.17, free=[(.10, (.24, -.12, .42), (0, .1, 1), (0, -1, 0)), (.72 + x, (.26, -.34, .20), (0, -.4, 1), (-.4, -.9, 0)), (.92, *FREE)], e=[(0, (.6, -.5, -.6)), (.4, (.85, .1, -.5)), (T, (.6, -.6, -.5))])
    c.props = box(1.0, .40, 1.5); return c
@clip
def climb_mid():
    """on to a wall of 1.6 m (or the roof of a van): jump, press up over straight arms, one knee and foot, stands"""
    T = 1.80; X = (0, 1.6, .72); c = go('climb_mid', T, (.16, dict(pel=(0, -.20, .02), pelr=(18, 0, 0), chest=(12, 0, 0), head=(-14, 0, 0))), (.34, dict(pel=(0, .28, .14), pelr=(6, 0, 0), chest=(4, 0, 0), head=(-6, 0, 0))), (.50, dict(pel=(.01, .58, .15), pelr=(22, 0, 4), chest=(16, 0, 0), head=(8, 0, 0))), (.70, dict(pel=(.04, .82, .20), pelr=(42, 0, 9), chest=(24, 0, 0), head=(20, 0, 0))),
            (.90, dict(pel=(.06, .96, .32), pelr=(48, -8, 9), chest=(26, 0, 0), head=(24, 0, 0))), (1.12, dict(pel=(.03, 1.10, .53), pelr=(42, -4, 3), chest=(24, 0, 0), head=(20, 0, 0))), (1.36, dict(pel=(-.01, 1.34, .67), pelr=(22, 0, -2), chest=(14, 0, 0), head=(8, 0, 0))), (1.58, dict(pel=(0, 1.54, .71), pelr=(6, 0, 0), chest=(6, 0, 0), head=(2, 0, 0))), to=X, obstacle=dict(height=1.6, near=.38))
    c.ch['lf'] = F((0, H), (.16, H), (.26, (.125, .06, -.02, 8, 52, 0)), (.40, (.12, .36, .04, 6, 34, 0)), (.55, (.12, .64, .09, 6, 14, 0)), (.76, (.12, .86, .06, 6, 26, 0)), (.96, (.12, 1.08, .02, 6, 44, 0)), (1.14, (.13, 1.48, .10, 8, 52, 0)), (1.27, (.13, 1.72, .40, 9, 34, 0)), (1.38, (.128, 1.64, .64, 10, 6, 0)), (1.45, END), (T, END))
    c.ch['rf'] = F((0, H), (.14, H), (.25, (-.13, .08, .00, 16, 50, 0)), (.42, (-.13, .50, .08, 10, 26, 0)), (.60, (-.16, .84, .08, 12, 30, 0)), (.76, (-.24, 1.26, .10, 24, 40, 0)), (.90, (-.25, 1.66, .42, 26, 24, 0)), (1.00, (-.20, 1.63, .58, 24, 4, 0)), (1.05, (-.19, 1.6, .60, 24, 0, 0)), (1.50, (-.19, 1.6, .60, 24, 4, 0)), (1.60, (-.15, 1.63, .68, 22, 8, 0)), (1.69, END), (T, END)); c.k('rfk', (0, (0,)), (.60, (4,)), (.85, (8,)), (1.15, (10,)), (1.5, (0,)), (T, (0,)))
    for h, x in (('lh', 0.), ('rh', .06)): rest(c, h, .25, 1.16 + x, (.25, 1.665, .56), (-.25, -.05, 1), a=.20, free=[(.14, (.24, .14, .40), (0, .4, 1), (0, -1, .1)), (1.16 + x, (.26, -.34, .20), (0, -.4, 1), (-.4, -.9, 0)), (1.40, *FREE)], e=[(0, (.6, -.6, -.4)), (.34, (.8, -.4, -.3)), (.60, (.85, .1, -.5)), (T, (.6, -.6, -.5))])
    c.props = box(1.6, .38, 1.5); return c
EDGE = dict(at=(.225, 2.03, .42), f=(-.10, .12, 1), e=(.75, -.55, -.20))
HANG = dict(pel=(0, .105, .240), pelr=(-3, 0, 0), chest=(-2, 0, 0), head=(-20, 0, 0), lf=(.085, .095, .110, 6, 38, 0), rf=(-.095, .060, .130, 12, 38, 0))
def _hang(name, T, **kw):
    c = Clip(name, T, 24, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}, edge=[2.0, .38], **kw); c.k('headref', .8); c.fem = dict(pel=(0, .060, .015), lf=(0, .020, 0, 0, 0, 0), rf=(0, .020, 0, 0, 0, 0)); c.props = box(2.0, .38, 1.4)
    for k, v in HANG.items(): c.k(k, v)
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, *ks(EDGE['at'], sg)); c.k(h + 'f', *ks(EDGE['f'], sg)); c.k(h + 'p', (0, -1, .05)); c.k(h + 'e', *ks(EDGE['e'], sg))
    return c
@clip
def hang():
    """hangs from a ledge with both hands, legs dangle"""
    c = _hang('hang', 2.8); c.osc('pel', (.018, 0, .008), 1); c.osc('pel', (0, .006, 0), 2, .2); c.osc('pelr', (1.5, 3, 2.5), 1, -.05); c.osc('chest', (0, -2, -1.5), 1, .02); c.osc('head', (4, 7, 0), 1, .3); c.osc('lf', (.030, .004, .030, 0, 3, 0), 1, -.12); c.osc('rf', (.026, .012, -.035, 0, 4, 0), 1, -.15); return c
@clip
def hang_l():
    """hand over hand along the ledge to the own left"""
    v = .40; T = 1.10; d = .64; c = _hang('hang_l', T, side=v)
    for h, sg, ph in (('lh', 1, .5), ('rh', -1, 0.)): lane(c, h, (sg * .235, 2.03, .42), ph, d, v * T * d, .045)
    c.osc('pel', (.022, 0, 0), 1, .30); c.osc('pel', (0, .010, 0), 2, .1); c.osc('pelr', (0, 5, 6), 1, .20); c.osc('chest', (0, -4, -6), 1, .24); c.k('head', (-14, 26, 0)); c.osc('head', (3, 6, 0), 1); c.osc('shl', (7, 0), 1, .3); c.osc('shr', (7, 0), 1, .8)
    c.osc('lf', (.055, .012, .025, 0, 4, 0), 1, .12); c.osc('rf', (.060, .012, -.030, 0, 4, 0), 1, .09); return c
@clip
def pull_up():
    """out of hanging: arms, feet against the wall, over the edge, stands on top"""
    c = climb_up(); h = HANG; D = .50; ch = {}
    for k, l in c.ch.items():
        if k[2:3] in ('2', 'm') and k[:2] in ('lh', 'rh'): ch[k] = [(max(0., t - D), v) for t, v in l if t >= D] if k[2:3] == 'm' else [(t - D, v) for t, v in l if t > D]; continue
        sg = 1 if k[:2] == 'lh' else -1; v0 = np.array(h[k], float) if k in h else (np.array(ks(EDGE[{'': 'at', 'f': 'f', 'e': 'e'}[k[2:]]], sg)[0][1], float) if k[:2] in ('lh', 'rh') and k[2:] in ('', 'f', 'e') else None)
        ch[k] = ([(0., v0)] if v0 is not None else []) + [(t - D, v) for t, v in l if t > D + (.16 if v0 is not None else 0)] or l
    for q in ('lh', 'rh'): ch[q + 'm'] = [(0., np.array([0.]))] + [k for k in ch[q + 'm'] if k[0] > 0]
    c.name = 'pull_up'; c.T -= D; c.ch = ch; c.meta = dict(move=[0, 2.0, .68], obstacle=dict(height=2.0, near=.38)); f = c.fem; c.fem = dict(pel=lambda t: np.array([[0, .060, .015]]) * (1 - smooth(t, 0, .6))[:, None]); return c

# ================================================================ over
@clip
def vault_both():
    """both hands on top, hips high, the legs come through between the arms; 1 m high, 0.4 m deep"""
    T = 1.25; Z = 2.35; c = go('vault_both', T, (0, dict(pel=(0, -.03, .02), pelr=(8, 0, 0), chest=(8, 0, 0), head=(4, 0, 0))), (.14, dict(pel=(0, -.10, .26), pelr=(18, 0, 0), chest=(12, 0, 0), head=(8, 0, 0))), (.26, dict(pel=(0, -.02, .48), pelr=(32, 0, 0), chest=(16, 0, 0), head=(4, 0, 0))), (.38, dict(pel=(0, .28, .62), pelr=(60, 0, 0), chest=(14, 0, 0), head=(4, 0, 0))),
            (.49, dict(pel=(0, .53, .80), pelr=(74, 0, 0), chest=(14, 0, 0), head=(8, 0, 0))), (.60, dict(pel=(0, .64, 1.08), pelr=(56, 0, 0), chest=(22, 0, 0), head=(14, 0, 0))), (.72, dict(pel=(0, .44, 1.40), pelr=(18, 0, 0), chest=(22, 0, 0), head=(16, 0, 0))), (.84, dict(pel=(0, .10, 1.68), pelr=(4, 0, 0), chest=(14, 0, 0), head=(12, 0, 0))), (.93, dict(pel=(0, -.14, 1.86), pelr=(16, 0, 0), chest=(18, 0, 0), head=(10, 0, 0))), (1.06, dict(pel=(0, -.10, 2.10), pelr=(12, 0, 0), chest=(10, 0, 0), head=(4, 0, 0))), to=(0, 0, Z), obstacle=dict(height=1.0, near=.75, far=1.15))
    c.k('headref', .85); c.ch['lf'] = F((0, (.10, .02, -.20, 8, 30, 0)), (.08, (.10, .12, .10, 6, 20, 0)), (.18, (.10, 0, .36, 6, 0, 0)), (.28, (.10, .02, .36, 6, 40, 0)), (.36, (.10, .28, .30, 6, 60, 0)), (.76, (.12, .40, 1.72, 8, 10, 0)), (.88, (.12, .02, 1.84, 8, 4, 0)), (.92, (.12, 0, 1.85, 8, 0, 0)), (1.04, (.12, 0, 1.85, 8, 24, 0)), (1.12, (.12, .08, 2.10, 9, 16, 0)), (1.19, END), (T, END))
    c.ch['rf'] = F((0, (-.12, 0, .12, 10, 0, 0)), (.12, (-.12, .01, .12, 10, 30, 0)), (.20, (-.13, .14, .26, 10, 40, 0)), (.27, (-.13, .03, .42, 10, 44, 0)), (.36, (-.12, .34, .34, 8, 60, 0)), (.76, (-.12, .44, 1.84, 10, 0, 0)), (.90, (-.12, .06, 2.06, 12, -8, 0)), (.97, (-.12, 0, 2.10, 14, 0, 0)), (1.08, (-.12, 0, 2.10, 16, 8, 0)), (1.16, (-.115, .05, 2.28, 20, 8, 0)), (1.23, END), (T, END))
    for f, sg in (('lf', 1), ('rf', -1)): c.k(f + '2', (0, (sg * .10, -.44, .16, 4, 40)), (.38, (sg * .10, -.42, .22, 4, 40)), (.52, (sg * .10, -.29, .33, 4, 24)), (.62, (sg * .10, -.31, .36, 4, 10)), (.74, (sg * .10, -.52, .26, 4, 0)), (T, (sg * .10, -.60, .20, 4, 0))); step(f + 'm', c, (0, 0), (.28, 0), (.38, 1), (.70, 1), (.84, 0), (T, 0))
    for h in ('lh', 'rh'): rest(c, h, .25, .53, (.20, 1.065, .92), (-.10, -.05, 1), [(.12, (.27, -.16, .38), (0, .2, 1), (-.3, -.9, 0)), (.53, (.25, -.46, -.04), (.2, -.7, .4), (-.5, -.6, .5)), (.72, (.42, -.20, .16), (.7, -.2, .6), (-.2, -.95, 0)), (.92, (.38, -.26, .26), (.4, -.2, .85), (-.4, -.9, 0)), (1.08, *FREE)], start=((.28, -.40, .10), (.1, -.7, .6), (-.9, -.3, 0)), e=(.85, -.2, -.4))
    c.props = box(1.0, .75, 1.15); return c
def _over(name, h):
    """from standing over something high and thin (a fence, a railing, a gate): jump, press up, both legs swing over on the right side, drops on the other side"""
    k = (h - 1.4) / .5; a, b = .12 * k, .30 * k; T = 1.90 + b; Z = 1.12; q = h - .87; t = lambda x: round(x if x < .2 else x + a if x < 1.0 else x + b, 3); Y = lambda y: (H if y == 'H' else y)
    c = go(name, T, (.16, dict(pel=(0, -.21, .02), pelr=(18, 0, 0), chest=(12, 0, 0), head=(-12, 0, 0))), (t(.30), dict(pel=(0, q * .46, .12), pelr=(8, 0, 0), chest=(6, 0, 0), head=(-4, 0, 0))), (t(.48), dict(pel=(0, q - .02, .13), pelr=(28, 0, 0), chest=(16, 0, 0), head=(10, 0, 0))), (t(.68), dict(pel=(.02, q + .12, .20), pelr=(54, 0, -8), chest=(16, 0, 4), head=(14, 0, 0))), (t(.86), dict(pel=(.05, q + .27, .42), pelr=(56, 0, -20), chest=(14, 0, 10), head=(14, 0, 6))),
           (t(1.02), dict(pel=(.04, q + .16, .74), pelr=(34, 0, -14), chest=(18, 0, 8), head=(16, 0, 4))), (t(1.18), dict(pel=(.01, q * .42 + .02, .94), pelr=(12, 0, -4), chest=(16, 0, 2), head=(16, 0, 0))), (t(1.32), dict(pel=(0, -.09, 1.02), pelr=(6, 0, 0), chest=(14, 0, 0), head=(12, 0, 0))), (t(1.42), dict(pel=(0, -.27, 1.04), pelr=(20, 0, 0), chest=(20, 0, 0), head=(8, 0, 0))), (t(1.62), dict(pel=(0, -.10, 1.08), pelr=(10, 0, 0), chest=(10, 0, 0), head=(2, 0, 0))), to=(0, 0, Z), obstacle=dict(height=h, near=.40, far=.45, thin=1))
    c.k('headref', .85)
    c.ch['lf'] = F((0, H), (.15, H), (t(.26), (.125, .07, -.02, 8, 52, 0)), (t(.42), (.12, q * .72, .02, 6, 26, 0)), (t(.62), (.06, q * .92, -.10, 4, 40, 0)), (t(.78), (-.10, h - .14, -.02, 0, 50, 0)), (t(.92), (-.30, h + .17, .24, -6, 34, 0)), (t(1.03), (-.22, h + .08, .66, 0, 10, 0)), (t(1.16), (.02, h * .52, .98, 6, 10, 0)), (t(1.30), (.12, .06, 1.02, 8, 12, 0)), (t(1.36), (.125, 0, 1.03, 8, 0, 0)), (t(1.60), (.125, 0, 1.03, 8, 6, 0)), (t(1.70), (.126, .03, 1.06, 9, 8, 0)), (t(1.80), END), (T, END))
    c.ch['rf'] = F((0, H), (.13, H), (t(.24), (-.13, .09, 0, 14, 50, 0)), (t(.42), (-.16, q * .80, .02, 10, 24, 0)), (t(.58), (-.36, h - .34, -.08, 10, 34, 0)), (t(.74), (-.50, h + .16, .20, 14, 26, 0)), (t(.88), (-.38, h + .16, .66, 14, 6, 0)), (t(1.02), (-.20, h * .62, .98, 14, 4, 0)), (t(1.16), (-.13, h * .30, 1.06, 14, 8, 0)), (t(1.28), (-.12, .05, 1.10, 14, 6, 0)), (t(1.34), (-.12, 0, 1.11, 14, 0, 0)), (t(1.74), (-.12, 0, 1.11, 16, 4, 0)), (t(1.82), END), (T, END))
    for hd, on, off in (('lh', t(.25), t(1.02)), ('rh', t(.24), t(.84))): rest(c, hd, on, off, (.23, h + .065, .425), (-.20, -.05, 1), a=.16, b=.14, free=[(.12, (.25, -.06, .23), (0, .6, .8), (0, -.8, .6)), (.20, (.24, .16, .27), (0, .7, .7), (0, -.7, .7)), (off, (.30, -.34, .14), (.2, -.5, .8), (-.4, -.9, 0)), (t(1.24), (.44, -.16, .22), (.6, -.1, .7), (-.1, -1, 0)), (t(1.42), (.36, -.30, .30), (.3, -.3, .9), (-.4, -.9, 0)), (t(1.66), *FREE)], e=[(0, (.6, -.6, -.4)), (t(.34), (.8, -.4, -.3)), (t(.60), (.85, .1, -.5)), (T, (.6, -.6, -.5))])
    c.props = box(h, .40, .45); return c
@clip
def climb_over(): return _over('climb_over', 1.4)
@clip
def climb_over_2(): return _over('climb_over_2', 1.9)
@clip
def step_up():
    """on to something knee-high (a bench, a low wall, a bonnet): right foot on top, a push, the left one follows"""
    T = 1.0; c = go('step_up', T, (.18, dict(pel=(-.02, -.03, .06), pelr=(14, 0, 0), chest=(8, 0, 0), head=(14, 0, 0))), (.36, dict(pel=(-.045, .03, .30), pelr=(28, 0, 0), chest=(14, 0, 0), head=(12, 0, 0))), (.56, dict(pel=(-.04, .27, .52), pelr=(26, 0, 0), chest=(12, 0, 0), head=(4, 0, 0))), (.78, dict(pel=(-.015, .52, .62), pelr=(10, 0, 0), chest=(6, 0, 0), head=(0, 0, 0))), to=(0, .55, .62), obstacle=dict(height=.55, near=.36))
    c.ch['rf'] = F((0, H), (.05, H), (.15, (-.12, .20, .08, 16, 34, 0)), (.26, (-.12, .63, .42, 16, 8, 0)), (.34, END), (T, END)); c.ch['lf'] = F((0, H), (.36, (.127, 0, -.042, 10, 14, 0)), (.44, (.126, .05, .0, 10, 48, 0)), (.60, (.126, .46, .22, 9, 46, 0)), (.72, (.126, .66, .48, 9, 18, 0)), (.84, END), (T, END))
    for h, t, z in (('lh', .30, .34), ('rh', .58, .30)): c.k(h, *ks([(0, H), (t, (.25, -.40, z)), (.86, (.255, -.52, .10)), (T, H)], 1 if h == 'lh' else -1)); c.k(h + 'f', *ks([(0, H), (t, (0, -.55, .85)), (.86, (0, -.9, .3)), (T, H)], 1 if h == 'lh' else -1))
    c.props = box(.55, .36, 1.4); return c
@clip
def slide_bonnet():
    """over the bonnet of a car on the seat of the trousers, one hand behind; 0.95 m high, 1.7 m wide"""
    T = 1.50; Z = 3.05; c = go('slide_bonnet', T, (0, dict(pel=(0, -.03, .02), pelr=(8, 0, 0), chest=(8, 0, 0), head=(4, 0, 0))), (.14, dict(pel=(0, -.12, .26), pelr=(10, 6, 0), chest=(12, 0, 0), head=(6, 0, 0))), (.28, dict(pel=(0, .16, .56), pelr=(-10, 12, 4), chest=(14, 0, 0), head=(6, 0, 0))), (.42, dict(pel=(0, .23, .92), pelr=(-26, 16, 6), chest=(16, -4, -4), head=(8, 0, 0))), (.52, dict(pel=(0, .185, 1.14), pelr=(-32, 16, 6), chest=(18, -4, -4), head=(8, 0, 0))),
            (.84, dict(pel=(0, .185, 1.86), pelr=(-28, 14, 4), chest=(20, -4, -4), head=(10, 0, 0))), (1.00, dict(pel=(0, .17, 2.20), pelr=(-14, 10, 2), chest=(20, 0, 0), head=(12, 0, 0))), (1.14, dict(pel=(0, -.08, 2.56), pelr=(6, 4, 0), chest=(20, 0, 0), head=(10, 0, 0))), (1.24, dict(pel=(0, -.13, 2.74), pelr=(14, 0, 0), chest=(16, 0, 0), head=(6, 0, 0))), to=(0, 0, Z), obstacle=dict(height=.95, near=.65, far=2.35))
    c.ch['lf'] = F((0, (.10, .02, -.20, 8, 30, 0)), (.08, (.10, .16, .02, 6, 24, 0)), (.16, (.10, .52, .32, 6, 14, 0)), (.23, (.11, .97, .52, 8, -6, 0)), (.30, (.11, 1.08, .98, 8, -22, 0)), (.40, (.12, 1.05, 1.50, 10, -34, 0)), (.52, (.13, 1.00, 1.80, 12, -48, 0)), (.86, (.13, .99, 2.52, 12, -46, 0)), (1.00, (.13, .62, 2.78, 10, -20, 0)), (1.12, (.13, .03, 2.86, 10, -8, 0)), (1.16, (.13, 0, 2.86, 10, 0, 0)), (1.30, (.13, 0, 2.86, 10, 10, 0)), (1.38, (.128, .05, 2.96, 10, 8, 0)), (1.45, END), (T, END))
    c.ch['rf'] = F((0, (-.12, 0, .14, 10, 0, 0)), (.12, (-.12, 0, .14, 10, 24, 0)), (.18, (-.12, .06, .16, 10, 46, 0)), (.27, (-.14, .62, .28, 12, 34, 0)), (.34, (-.15, 1.05, .56, 14, 14, 0)), (.42, (-.15, 1.10, 1.06, 16, -8, 0)), (.52, (-.15, 1.00, 1.48, 18, -20, 0)), (.86, (-.15, .99, 2.20, 18, -20, 0)), (1.00, (-.14, .86, 2.52, 16, -10, 0)), (1.14, (-.13, .26, 2.86, 16, 0, 0)), (1.24, (-.12, .02, 3.02, 20, -6, 0)), (1.29, END), (T, END)); c.k('rf2', (0, (-.10, -.60, .10, 8, 20)), (.30, (-.10, -.48, .24, 8, 24)), (.42, (-.11, -.33, .38, 8, 28)), (.86, (-.11, -.32, .39, 8, 26)), (1.02, (-.11, -.50, .30, 8, 16)), (T, (-.11, -.60, .20, 8, 0))); step('rfm', c, (0, 0), (.34, 0), (.46, 1), (.96, 1), (1.12, 0), (T, 0))
    rest(c, 'rh', .34, .98, [(0, (.36, 1.01, .80)), (.34, (.36, 1.005, .82)), (.52, (.36, 1.005, .92)), (.98, (.34, 1.005, 1.90)), (T, (.34, 1.005, 1.95))], (.55, -.05, -.85), [(.16, (.36, -.36, .06), (.4, -.7, .3), (-.5, -.6, -.3)), (.98, (.34, -.44, -.18), (.3, -.7, -.5), (-.4, -.5, .7)), (1.16, (.40, -.24, .20), (.6, -.2, .7), (-.2, -.95, 0)), (1.32, *FREE)], start=((.28, -.44, -.10), (.1, -.8, -.2), (-.9, 0, -.2)), e=(.6, .2, -.8))
    c.frame['lh'] = 'chest'; c.k('lh', (0, (.28, -.34, .24)), (.16, (.34, -.20, .34)), (.34, (.46, -.02, .30)), (.60, (.48, -.10, .24)), (.96, (.46, -.12, .24)), (1.16, (.42, -.18, .24)), (1.34, FREE[0]), (T, H)); c.k('lhf', (0, (.1, -.4, .9)), (.34, (.75, .25, .6)), (.96, (.75, .1, .6)), (1.34, FREE[1]), (T, H)); c.k('lhp', (0, (-.9, -.3, 0)), (.34, (0, -.95, .3)), (.96, (0, -.98, .1)), (1.34, FREE[2]), (T, H)); c.props = box(.95, .65, 2.35); return c
@clip
def step_over():
    """over a chain or a low fence of 0.55 m, one leg after the other, looking down"""
    T = 1.50; Z = .82; c = go('step_over', T, (.16, dict(pel=(.050, -.005, .02), pelr=(2, 0, -3), chest=(8, 0, 4), head=(24, 0, 0))), (.36, dict(pel=(.075, -.015, .10), pelr=(-4, -4, -6), chest=(14, 4, 6), head=(26, 0, 0))), (.58, dict(pel=(.030, -.060, .34), pelr=(2, -4, 0), chest=(14, 4, 0), head=(26, 0, 0))), (.76, dict(pel=(-.050, -.050, .60), pelr=(4, 0, 4), chest=(12, 0, -4), head=(18, 0, 0))), (.96, dict(pel=(-.080, -.012, .74), pelr=(8, 4, 7), chest=(12, -4, -7), head=(16, 12, 0))), (1.18, dict(pel=(-.030, -.008, .79), pelr=(3, 0, 2), chest=(6, 0, -2), head=(6, 0, 0))), to=(0, 0, Z), obstacle=dict(height=.55, near=.40, far=.42))
    c.ch['rf'] = F((0, H), (.08, H), (.16, (-.13, .06, .00, 20, 34, 0)), (.28, (-.15, .46, .10, 18, 34, 0)), (.40, (-.16, .68, .34, 16, 12, 0)), (.50, (-.15, .56, .60, 18, 0, 0)), (.60, (-.125, .10, .80, 20, -8, 0)), (.65, END), (T, END))
    c.ch['lf'] = F((0, H), (.56, H), (.70, (.125, .02, -.04, 9, 34, 0)), (.80, (.14, .26, -.06, 10, 60, 0)), (.90, (.17, .62, .10, 10, 62, 0)), (1.00, (.18, .70, .36, 10, 40, 0)), (1.10, (.16, .42, .62, 10, 16, 0)), (1.20, (.13, .06, .76, 10, 0, 0)), (1.26, END), (T, END)); c.k('lfk', (0, (0,)), (.8, (0,)), (.95, (22,)), (1.1, (12,)), (1.3, (0,)), (T, (0,)))
    c.k('lh', (0, H), (.36, (.40, -.34, .14)), (.60, (.36, -.36, .18)), (.96, (.44, -.26, .12)), (1.25, (.29, -.46, .10)), (T, H)); c.k('rh', (0, H), (.36, (-.44, -.26, .16)), (.60, (-.36, -.34, .16)), (.96, (-.38, -.36, .14)), (1.25, (-.28, -.48, .10)), (T, H))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h + 'f', (0, H), (.36, (sg * .6, -.5, .6)), (.96, (sg * .6, -.45, .6)), (T, H)); c.k(h + 'p', (0, H), (.36, (-sg * .3, -.9, -.2)), (.96, (-sg * .3, -.9, -.2)), (T, H))
    c.props = rods(lambda t: [((-.9, .55, .41), (.9, .55, .41), .015, (180, 180, 185))]); return c

# ================================================================ under and through
@clip
def duck_under():
    """under a barrier or a tape of 1.15 m: one hand lifts it, the back stays low; 1.7 m in four steps"""
    T = 2.0; Z = 1.7; c = go('duck_under', T, (.25, dict(pel=(0, -.10, .14), pelr=(16, 0, 0), chest=(16, 0, 0), head=(4, 0, 0))), (.52, dict(pel=(0, -.29, .40), pelr=(44, 0, 0), chest=(26, 0, 0), head=(16, 0, 0))), (.80, dict(pel=(0, -.36, .70), pelr=(56, 0, 0), chest=(28, 0, 0), head=(26, 0, 0))), (1.10, dict(pel=(0, -.34, 1.02), pelr=(52, 0, 0), chest=(26, 0, 0), head=(20, 0, 0))), (1.42, dict(pel=(0, -.15, 1.36), pelr=(26, 0, 0), chest=(18, 0, 0), head=(6, 0, 0))), (1.72, dict(pel=(0, -.03, 1.60), pelr=(6, 0, 0), chest=(7, 0, 0), head=(0, 0, 0))), to=(0, 0, Z), obstacle=dict(height=1.15, near=.80, far=.80, under=1))
    c.ch['rf'] = F((0, H), (.06, H), (.16, (-.125, .06, .14, 18, 26, 0)), (.34, (-.13, .04, .50, 16, -6, 0)), (.40, (-.13, 0, .53, 16, 0, 0)), (.86, (-.13, 0, .53, 16, 26, 0)), (1.00, (-.13, .07, .86, 16, 26, 0)), (1.18, (-.13, .03, 1.34, 16, -6, 0)), (1.24, (-.13, 0, 1.36, 16, 0, 0)), (1.60, (-.13, 0, 1.36, 18, 20, 0)), (1.72, (-.125, .05, 1.56, 20, 16, 0)), (1.84, END), (T, END))
    c.ch['lf'] = F((0, H), (.38, (.127, 0, -.042, 10, 24, 0)), (.54, (.13, .07, .34, 8, 28, 0)), (.74, (.13, .03, .92, 8, -6, 0)), (.80, (.13, 0, .95, 8, 0, 0)), (1.24, (.13, 0, .95, 8, 26, 0)), (1.38, (.13, .07, 1.28, 9, 24, 0)), (1.54, (.128, .02, 1.63, 10, -6, 0)), (1.60, END), (T, END))
    rest(c, 'rh', .48, .88, [(0, (.30, 1.10, .74)), (.48, (.30, 1.10, .74)), (.70, (.30, 1.14, .74)), (.88, (.30, 1.13, .76)), (T, (.30, 1.13, .76))], [(0, (-.25, .30, .92)), (.60, (-.25, .40, .88)), (.88, (-.45, .75, .45)), (T, (-.45, .75, .45))], [(.24, (.28, -.20, .36), (-.05, .05, 1), (-.75, .65, 0)), (.88, (.34, .10, .16), (-.1, .8, .5), (-.4, .4, -.75)), (1.12, (.38, -.18, .26), (.1, .1, 1), (-.95, .2, 0)), (1.45, *FREE)], p=[(0, (0, .95, -.30)), (.60, (0, .92, -.40)), (.88, (-.3, .5, -.8)), (T, (-.3, .5, -.8))], e=(.8, -.5, .2), a=.20, b=.22)
    c.k('lh', (0, H), (.30, (.27, -.42, .22)), (.80, (.25, -.42, .26)), (1.20, (.26, -.44, .22)), (1.65, FREE[0]), (T, H)); c.k('lhf', (0, H), (.80, (-.05, -.85, .5)), (1.65, FREE[1]), (T, H)); c.k('lhp', (0, H), (.80, (-.7, -.5, -.4)), (1.65, FREE[2]), (T, H)); c.props = rods(lambda t: [((-.9, 1.15, .80), (.9, 1.15, .80), .02, (210, 60, 50))]); return c
@clip
def crawl_knees():
    """on hands and knees, quick, looks where he is going; 0.62 m/s"""
    T = 1.10; v = .62; c = Clip('crawl_knees', T, 24, True, frame={'lh': 'world', 'rh': 'world'}, speed=v); c.k('headref', 1.0); c.hand_floor = True
    c.k('pel', (0, -.440, 0)); c.osc('pel', (.026, 0, 0), 1, .06); c.osc('pel', (0, .010, .010), 2, .2); c.k('pelr', (70, 0, 0)); c.osc('pelr', (0, 3, 5), 1, .10); c.k('chest', (4, 0, 0)); c.osc('chest', (0, 0, -8), 1, .10); c.osc('chest', (0, 5, 0), 1, .3); c.k('head', (16, 0, 0)); c.osc('head', (2, 0, 0), 2, .3); c.osc('head', (0, 5, 0), 1, .2); d = .62; s = v * T * d
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)): track_(c, h, (sg * .180, .070, .500), ph, d, s, .075); c.k(h + 'f', (-sg * .10, -.10, 1)); c.k(h + 'p', (0, -1, -.10)); c.k(h + 'e', (sg * .60, .10, -.80))
    c.fem = dict(pel=(0, .012, 0), pelr=(9, 0, 0), lh=(0, 0, -.055), rh=(0, 0, -.055))
    for f, sg, ph in (('lf', 1, .5), ('rf', -1, 0.)): track_(c, f, (sg * .125, .010, -.505, 4, 80, 0), ph + .04, d, s, .030); c.k(f + 'k', 3.0)
    return knees(c)
@clip
def crawl_flat():
    """flat on the belly, elbows and the inside of the knees push; 0.36 m/s"""
    T = 1.30; v = .36; c = Clip('crawl_flat', T, 24, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}, speed=v); c.k('headref', .75); c.hand_floor = True; d = .62; s = v * T * d
    c.k('pel', (0, -.745, 0)); c.osc('pel', (.030, 0, 0), 1, .05); c.osc('pel', (0, 0, .012), 2, .2); c.k('pelr', (87, 0, 0)); c.osc('pelr', (0, 7, 0), 1, .05); c.osc('pelr', (0, 0, 8), 1, .05); c.k('chest', (-15, 0, 0)); c.osc('chest', (0, 0, -13), 1, .08); c.k('head', (-4, 0, 0)); c.osc('head', (0, 6, 0), 1, .3)
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)): track_(c, h, (sg * .150, .050, .800), ph, d, s, .060); c.k(h + 'f', (-sg * .25, -.03, 1)); c.k(h + 'p', (-sg * .35, -.92, 0)); c.k(h + 'e', (sg * .85, -.35, -.10))
    for f, sg, ph in (('lf', 1, .5), ('rf', -1, 0.)): track_(c, f, (sg * .260, .0, -.640, 62, 80, 0), ph + .02, d, s * 1.0, .02); c.k(f + 'k', 66.0)
    c.fem = dict(lh=(0, 0, -.05), rh=(0, 0, -.05)); c.ground = on_ground(lambda t: np.ones_like(t), .016, 3, [B[n] for n in ('pelvis', 'spine', 'spine1', 'thighL', 'thighR')]); return c
@clip
def squeeze_l():
    """sideways through a gap, the back along a wall, belly in; to the own left"""
    v = .40; T = 1.10; d = .64; c = Clip('squeeze_l', T, 24, True, side=v, wall=-.20); c.k('headref', 1.0); c.k('pel', (0, -.045, .02)); c.osc('pel', (.030, 0, 0), 1, .30); c.osc('pel', (0, -.012, 0), 2, .1); c.k('pelr', (-3, 0, 0)); c.osc('pelr', (0, 0, -3), 1, .30); c.k('chest', (-5, 0, 0)); c.osc('chest', (0, 0, 4), 1, .30); c.k('head', (0, 62, 0)); c.osc('head', (2, 5, 0), 1, .1)
    for f, sg, ph in (('lf', 1, .5), ('rf', -1, 0.)): lane(c, f, (sg * .155, 0, -.01, 16, 0, 0), ph, d, v * T * d, .045)
    for h, sg, ph in (('lh', 1, .5), ('rh', -1, 0.)): c.k(h, (sg * .420, -.385, -.030)); c.osc(h, (.030, .020, 0), 1, ph + .1); c.k(h + 'f', (sg * .70, -.70, .02)); c.k(h + 'p', (0, -.05, -1)); c.k(h + 'e', (sg * .5, -.55, -.60)); c.k('sh' + h[0], (4, -8))
    c.props = lambda im, cam, s, rig, rot, pos, off, t: im.box(cam, np.array([-1.2, 0, -.40]), np.array([1.2, 2.2, -.20]), (150, 120, 90)); return c
@clip
def swing_branch():
    """both hands on a branch, the whole body swings to and fro"""
    T = 2.10; L = 1.12; c = Clip('swing_branch', T, 24, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}, edge=[2.08, 0], hit=.52); w = TAU / T; c.k('headref', .4); A = np.radians(27); c.grip |= {'lh', 'rh'}
    a = lambda t: A * np.sin(w * t); c.k('pel', (0, 0, 0)); c.add('pel', lambda t: np.stack([0 * t, .055 + L * (1 - np.cos(a(t))), .02 + L * np.sin(a(t))], -1)); c.k('pelr', (0, 0, 0)); c.add('pelr', lambda t: np.stack([-np.degrees(a(t)) * 1.05 - 9 * np.sin(w * t - .5), 0 * t, 0 * t], -1)); c.k('chest', (4, 0, 0)); c.add('chest', lambda t: np.stack([8 * np.sin(w * t - .7), 0 * t, 0 * t], -1)); c.k('head', (-6, 0, 0)); c.add('head', lambda t: np.stack([12 * np.sin(w * t - .3), 0 * t, 0 * t], -1))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .215, 2.08, 0)); c.k(h + 'a', (-sg, 0, 0)); c.k(h + 'p', (0, -.1, 1)); c.k(h + 'auto', .8); c.k(h + 'e', (sg * .75, -.6, -.15))
    for f, sg in (('lf', 1), ('rf', -1)):
        c.k(f, (sg * .09, .1, 0, 6, 20, 0)); c.k(f + '2', (sg * .085, -.76, .02, 5, 40)); c.add(f + '2', lambda t, sg=sg: np.stack([0 * t, .05 + .05 * np.cos(w * t - .9 + sg * .2), .20 * np.sin(w * t - .9 + sg * .2), 0 * t, 8 * np.sin(w * t)], -1)); c.k(f + 'm', 1.0)
    c.fem = dict(pel=(0, .075, 0)); c.props = rods(lambda t: [((-.9, 2.08, 0), (.9, 2.08, 0), .035, (110, 85, 60))]); return c

# ================================================================ on the ground
PZ = .10; PRONE = dict(EASY, pel=(0, -.775, PZ), pelr=(90, 0, 0), chest=(-3, 0, 0), headref=0.0, head=(-8, 60, 0), **both(((.330, .080, .120), (-.25, .95, 0), (0, .05, 1), (.80, -.50, -.30))), lf=(.130, .0, PZ - .995, 14, 82, 0), rf=(-.150, .0, PZ - .975, 20, 82, 0), lfk=10.0, rfk=12.0)
BELLYB = [B[n] for n in ('pelvis', 'spine', 'spine1', 'spine2', 'thighL', 'thighR')]
@clip
def lie_belly():
    """on the belly, cheek on the ground, breathing"""
    c = act('lie_belly', 3.6, PRONE, loop=True, fps=20); c.osc('chest', (-1.2, 0, 0), 1); c.osc('shl', (1.5, 0), 1, -.03); c.osc('shr', (1.5, 0), 1, -.03); c.osc('head', (.6, 1.6, 0), 1, .15); c.hand_floor = True; c.fem = dict(lh=(0, 0, .115), rh=(0, 0, .115)); c.ground = on_ground(lambda t: np.ones_like(t), .016, 6, BELLYB); return c
def about_z(a): return K.qaxis([0, 0, 1.], a)
@clip
def roll_side():
    """lying on the back, once over the belly to the own left, on the back again"""
    T = 1.15; X = 1.10; c = act('roll_side', T, {**EASY, **LIE, 'headref': 0.0}, fps=30); c.meta['path'] = [[0, 0, 0], [.12, .03, 0], [.35, X * .30, 0], [.62, X * .62, 0], [.88, X * .92, 0], [T, X, 0]]; t_ = np.array(c.meta['path'])
    c.ch['pel'] = [(q, np.array([x, LIE['pel'][1], LIE['pel'][2]])) for q, x, _ in t_]; c.spin = lambda t: about_z(-pchip([0, .10, .34, .62, .90, T], [0, 8, 110, 226, 344, 360], t)[:, 0]); step('lfm', c, (0, 0), (.16, 1), (.92, 1), (T, 0)); step('rfm', c, (0, 0), (.16, 1), (.92, 1), (T, 0))
    c.ch['lf'] = F((0, LIE['lf']), (.5, LIE['lf']), (T, np.add(LIE['lf'], (X, 0, 0, 0, 0, 0)))); c.ch['rf'] = F((0, LIE['rf']), (.5, LIE['rf']), (T, np.add(LIE['rf'], (X, 0, 0, 0, 0, 0)))); c.k('lf2', (.085, -.79, .02, 6, 30)); c.k('rf2', (-.085, -.78, .05, 6, 30))
    for f in ('lf2', 'rf2'): c.add(f, lambda t: np.stack([.17 * np.sin(np.radians(pchip([0, .10, .34, .62, .90, T], [0, 8, 110, 226, 344, 360], t)[:, 0]))] + [0 * t] * 4, -1))      # the legs hang down to the ground while he lies on his side
    for h, sg in (('lh', 1), ('rh', -1)): L = [LIE[h + k] for k in ('', 'f', 'p', 'e')]; c.k(h, (0, L[0]), (.20, (sg * .245, -.500, .010)), (.90, (sg * .245, -.500, .010)), (T, L[0])); c.k(h + 'f', (0, L[1]), (.20, (-sg * .05, -1, .02)), (.90, (-sg * .05, -1, .02)), (T, L[1])); c.k(h + 'p', (0, L[2]), (.20, (-sg, 0, 0)), (.90, (-sg, 0, 0)), (T, L[2])); c.k(h + 'e', (0, L[3]), (.20, (sg * .7, 0, -.7)), (.90, (sg * .7, 0, -.7)), (T, L[3]))
    c.k('head', (0, LIE['head']), (.20, (10, 0, 0)), (.90, (10, 0, 0)), (T, LIE['head'])); c.ground = on_ground(lambda t: np.ones_like(t), .014, 1.4, TRUNK + ARMS + LEGS4); return c
def shifted(p, z): return dict({k: v for k, v in p.items() if k not in ('frame', 'grip')}, pel=tuple(np.add(p['pel'], (0, 0, z))), lf=tuple(np.add(p['lf'], (0, 0, z, 0, 0, 0))), rf=tuple(np.add(p['rf'], (0, 0, z, 0, 0, 0))))
def down(name, T, z, pose, way, *keys, **kw):
    """falls out of standing into a lying pose z metres in front"""
    c = act(name, T, dict(EASY, headref=0.0), *keys, end=shifted(dict(pose, headref=0.0), z), **kw); c.meta['path'] = way; c.hand_floor = True; return c
@clip
def slip_fall():
    """a wet stone, a banana, a dropped falafel: both feet go forward, down on the back"""
    Z = .44; L = shifted(LIE, Z); c = down('slip_fall', 1.30, Z, LIE, [[0, 0, 0], [.10, 0, 0], [.50, 0, Z], [1.30, 0, Z]], (.09, dict(pel=(0, -.015, -.010), pelr=(-8, 3, 0), chest=(10, 4, 0), head=(8, 0, 0))), (.21, dict(pel=(0, -.085, -.040), pelr=(-24, 4, 0), chest=(20, 4, 0), head=(18, 0, 0))), (.35, dict(pel=(0, -.40, -.070), pelr=(-40, 4, 0), chest=(28, 0, 0), head=(28, 0, 0))), (.47, dict(pel=(0, -.745, -.080), pelr=(-48, 2, 0), chest=(32, 0, 0), head=(34, 0, 0))), (.60, dict(pel=(0, -.760, -.080), pelr=(-72, 0, 0), chest=(16, 0, 0), head=(32, 0, 0))), (.74, dict(pel=L['pel'], pelr=(-90, 0, 0), chest=(-4, 0, 0), head=(0, 2, 0))), (.84, dict(pel=L['pel'], head=(-17, 4, 0), chest=(2, 0, 0), pelr=(-90, 0, 0))), (.94, dict(head=(-11, 6, 0))),
            (.12, both(((.38, -.16, .32), (.5, .3, .8), (-.1, -.9, .3), (.8, -.3, -.5)))), (.28, both(((.47, .06, .16), (.8, .5, .3), (.2, -.8, .5), (.8, .1, -.6)))), (.46, both(((.44, -.22, -.14), (.6, -.6, -.4), (0, -.7, .7), (.8, .3, -.5)))), (.66, both(((.46, -.22, -.09), (.7, -.7, .1), (-.5, -.3, -.8), (.9, .1, -.3)))), hit=.47, to='lie_back')
    c.ch['rf'] = F((0, H), (.05, (-.114, 0, .06, 20, -6, 0)), (.12, (-.125, .06, .36, 16, -18, 0)), (.24, (-.14, .38, .72, 14, -30, 0)), (.36, (-.15, .60, .84, 16, -36, 0)), (.50, (-.16, .48, .86, 24, -44, 0)), (.66, (-.165, .12, .80, 34, -58, 0)), (.76, L['rf']), (1.30, L['rf'])); c.ch['lf'] = F((0, H), (.08, H), (.16, (.125, .01, .10, 10, -14, 0)), (.28, (.13, .20, .46, 12, -26, 0)), (.42, (.14, .36, .70, 18, -34, 0)), (.58, (.15, .22, .84, 26, -48, 0)), (.74, (.155, .03, .82, 32, -62, 0)), (.82, L['lf']), (1.30, L['lf']))
    c.ground = on_ground([(0, 0), (.38, 0), (.48, 1), (1.30, 1)], .014, 1.6, TRUNK + ARMS); return c
@clip
def trip_fall():
    """the left foot stays behind: one step too late, both hands break the fall, flat on the belly"""
    Z = 1.05; T = 1.20; P = shifted(PRONE, Z); c = down('trip_fall', T, Z, PRONE, [[0, 0, 0], [.12, 0, .12], [.55, 0, .90], [.75, 0, Z], [T, 0, Z]], (.12, dict(pel=(0, -.010, .140), pelr=(12, 3, 0), chest=(14, 0, 0), head=(-4, 0, 0))), (.27, dict(pel=(0, -.120, .420), pelr=(32, -4, 0), chest=(16, 0, 0), head=(-16, 0, 0))), (.42, dict(pel=(0, -.400, .760), pelr=(58, 0, 0), chest=(6, 0, 0), head=(-26, 0, 0))), (.56, dict(pel=(0, -.690, 1.030), pelr=(80, 0, 0), chest=(-6, 0, 0), head=(-26, 10, 0))), (.68, dict(pel=P['pel'], pelr=(90, 0, 0), chest=(-10, 0, 0), head=(-22, 26, 0))), (.90, dict(pel=P['pel'], pelr=(90, 0, 0), chest=(-3, 0, 0), head=(-12, 52, 0))), hit=.50, to='lie_belly')
    c.ch['lf'] = F((0, H), (.06, (.127, .02, .02, 10, 18, 0)), (.16, (.127, .03, .06, 8, 36, 0)), (.34, (.13, .02, .10, 8, 62, 0)), (.52, (.13, .04, .26, 8, 76, 0)), (.68, P['lf']), (T, P['lf'])); c.ch['rf'] = F((0, H), (.06, H), (.15, (-.12, .08, .28, 16, 24, 0)), (.27, (-.13, .01, .66, 14, 2, 0)), (.31, (-.13, 0, .67, 14, 8, 0)), (.44, (-.13, .01, .60, 14, 62, 0)), (.60, (-.135, .03, .42, 14, 80, 0)), (.72, P['rf']), (T, P['rf'])); c.k('lft', (0, (0,)), (.3, (60,)), (T, (82,))); c.k('rft', (0, (0,)), (.3, (0,)), (.5, (70,)), (T, (82,)))
    for h, x in (('lh', 0.), ('rh', .03)): rest(c, h, .47 + x, .80, [(0, (.26, .070, 1.52)), (.47, (.26, .070, 1.52)), (T, (.30, .050, 1.62))], (-.15, .10, 1), [(.12, (.34, -.28, .28), (.2, -.1, 1), (-.3, -.95, 0)), (.28, (.27, .06, .46), (0, .7, .7), (0, -.7, .7)), (.45, (.25, .16, .42), (0, .9, .3), (0, -.2, 1)), (.80, PRONE['lh'], PRONE['lhf'], PRONE['lhp'])], end=(PRONE['lh'], PRONE['lhf'], PRONE['lhp']), e=(.85, .1, -.4), a=.10, b=.25)
    c.fem = dict(lh2=lambda t: np.array([[0, 0, .115]]) * smooth(t, .5, .8)[:, None], rh2=lambda t: np.array([[0, 0, .115]]) * smooth(t, .5, .8)[:, None]); c.ground = on_ground([(0, 0), (.54, 0), (.68, 1), (T, 1)], .016, 1.6, BELLYB); return c
@clip
def faint():
    """the lights go out: the head sinks, the knees give, down on the back without a hand to help"""
    Z = .16; T = 1.75; L = shifted(LIE, Z); c = down('faint', T, Z, LIE, [[0, 0, 0], [.55, 0, 0], [1.10, 0, Z], [T, 0, Z]], (.30, dict(pel=(.020, -.012, -.010), pelr=(2, 3, 2), chest=(5, 5, 5), head=(10, 8, 10))), (.52, dict(pel=(.035, -.080, -.015), pelr=(3, 6, 5), chest=(14, 8, 8), head=(24, 10, 12))), (.72, dict(pel=(.040, -.300, -.050), pelr=(-4, 8, 6), chest=(24, 8, 6), head=(34, 8, 10))), (.90, dict(pel=(.030, -.620, -.180), pelr=(-22, 6, 4), chest=(30, 4, 2), head=(36, 6, 6))), (1.00, dict(pel=(.020, -.755, -.250), pelr=(-38, 4, 2), chest=(28, 2, 0), head=(34, 6, 4))), (1.18, dict(pel=(0, -.785, -.340), pelr=(-74, 2, 0), chest=(12, 0, 0), head=(22, 6, 2))), (1.32, dict(pel=L['pel'], pelr=(-90, 0, 0), chest=(-2, 0, 0), head=(-6, 8, 0))), (1.42, dict(head=(-17, 10, 0))), (1.52, dict(head=(-13, 9, 0))),
            (.50, both(((.285, -.520, .060), (.08, -.95, .28), (-.88, -.15, -.40), (.45, -.8, -.45)))), (.90, both(((.34, -.46, .02), (.3, -.9, .1), (-.8, -.3, -.4), (.8, -.3, -.5)))), (1.16, both(((.44, -.24, -.04), (.6, -.75, .1), (-.5, -.3, -.8), (.9, .1, -.3)))), hit=1.0, to='lie_back')
    c.ch['lf'] = F((0, H), (.50, H), (.72, (.13, 0, -.02, 14, 8, 0)), (.92, (.15, .02, .10, 24, -14, 0)), (1.12, (.155, .06, .36, 32, -46, 0)), (1.26, L['lf']), (T, L['lf'])); c.ch['rf'] = F((0, H), (.56, H), (.76, (-.13, 0, .02, 24, 10, 0)), (.96, (-.15, .02, .14, 32, -12, 0)), (1.16, (-.16, .06, .36, 38, -44, 0)), (1.30, L['rf']), (T, L['rf'])); c.k('lfk', (0, (0,)), (.8, (18,)), (T, (18,))); c.k('rfk', (0, (0,)), (.8, (24,)), (T, (34,)))
    c.ground = on_ground([(0, 0), (.92, 0), (1.02, 1), (T, 1)], .014, 1.8, TRUNK + ARMS); return c
@clip
def get_up_belly():
    """from the belly: hands beside the chest, up on the knees, one foot, stands"""
    T = 2.30; c = act('get_up_belly', T, PRONE, (.30, dict(pel=(0, -.775, .10), pelr=(90, 0, 0), chest=(-8, 0, 0), head=(-18, 22, 0))), (.68, dict(pel=(0, -.700, .06), pelr=(72, 0, 0), chest=(-10, 0, 0), head=(-26, 0, 0))), (1.02, dict(pel=(0, -.440, -.10), pelr=(68, 0, 0), chest=(4, 0, 0), head=(-20, 0, 0))), (1.30, dict(pel=(.02, -.400, -.10), pelr=(58, 0, 4), chest=(12, 0, 0), head=(-16, 0, 0))), (1.56, dict(pel=(-.02, -.300, -.05), pelr=(44, 0, 0), chest=(18, 0, 0), head=(-18, 0, 0))), (1.84, dict(pel=(-.01, -.110, -.015), pelr=(22, 0, 0), chest=(14, 0, 0), head=(-10, 0, 0))), (2.08, dict(pel=(0, -.02, 0), pelr=(6, 0, 0), chest=(5, 0, 0), head=(-2, 0, 0))), end=dict(bare(EASY), headref=0.0), fps=24); c.k('headref', 0.0); c.hand_floor = True; P = PRONE
    c.ch['lf'] = F((0, P['lf']), (.55, P['lf']), (1.00, (.125, .010, -.580, 4, 80, 0)), (1.50, (.125, .010, -.580, 4, 78, 0)), (1.64, (.126, .06, -.40, 6, 56, 0)), (1.80, (.127, .05, -.12, 9, 18, 0)), (1.90, H), (T, H)); c.ch['rf'] = F((0, P['rf']), (.55, P['rf']), (1.00, (-.125, .010, -.580, 4, 80, 0)), (1.10, (-.125, .010, -.580, 4, 80, 0)), (1.24, (-.17, .10, -.30, 12, 50, 0)), (1.38, (-.14, .05, -.04, 20, 6, 0)), (1.46, H), (T, H)); c.k('lft', (0, (82,)), (1.5, (78,)), (1.85, (0,)), (T, (0,))); c.k('rft', (0, (82,)), (1.1, (80,)), (1.35, (0,)), (T, (0,)))
    for h, x in (('lh', 0.), ('rh', .08)): rest(c, h, .32, 1.34 + x, (.250, .070, .440), (-.15, -.05, 1), [(.18, (.30, -.02, .16), (-.1, .9, .2), (0, 0, 1)), (1.34 + x, (.24, -.40, .30), (0, -.5, .85), (-.3, -.9, 0)), (1.58 + x, (.20, -.44, .30), (-.05, -.8, .55), (-.6, -.45, -.6)), (1.92, (.25, -.52, .14), (0, -.9, .35), (-.85, -.2, -.4))], start=(P['lh'], P['lhf'], P['lhp']), e=[(0, (.9, .2, -.2)), (.6, (.8, .2, -.6)), (T, (.6, -.3, -.7))], a=.16, b=.2)
    c.fem = dict(lh=(-.01, 0, -.02), rh=(.01, 0, -.02), lh2=lambda t: np.array([[0, 0, .115]]) * (1 - smooth(t, .05, .30))[:, None], rh2=lambda t: np.array([[0, 0, .115]]) * (1 - smooth(t, .05, .30))[:, None]); c.ground = on_ground([(0, 1), (.35, 1), (.62, 0), (T, 0)], .016, 2, BELLYB); return c
@clip
def get_up_hurt():
    """slowly and with pain: sits first, one hand on the belly, up from a squat, a rest with the hands on the thighs, straightens at last"""
    T = 4.40; L = LIE; c = act('get_up_hurt', T, {**EASY, **LIE, 'headref': 0.0}, (.50, dict(pel=(0, -.785, -.52), pelr=(-84, 0, 0), chest=(16, 4, -4), head=(20, 6, 0))), (1.05, dict(pel=(0, -.775, -.50), pelr=(-54, 4, -5), chest=(32, 6, -8), head=(26, 0, 0))), (1.50, dict(pel=(.01, -.765, -.47), pelr=(-24, 4, -6), chest=(30, 4, -6), head=(18, -4, 0))), (1.95, dict(pel=(.01, -.755, -.45), pelr=(-14, 4, -6), chest=(36, 4, -6), head=(28, -4, 4))), (2.30, dict(pel=(.03, -.620, -.35), pelr=(14, 0, -6), chest=(34, 0, -4), head=(6, 0, 0))), (2.62, dict(pel=(.02, -.420, -.20), pelr=(36, 0, -2), chest=(30, 0, 0), head=(4, 0, 0))),
            (2.95, dict(pel=(.01, -.270, -.13), pelr=(46, 0, 1), chest=(28, 0, 0), head=(14, 0, 0))), (3.30, dict(pel=(-.01, -.245, -.12), pelr=(46, 0, 1), chest=(32, 0, 0), head=(26, 0, 2))), (3.68, dict(pel=(-.01, -.130, -.05), pelr=(28, 0, 0), chest=(26, 0, 0), head=(12, 0, 0))), (4.06, dict(pel=(0, -.030, -.005), pelr=(8, 0, 0), chest=(13, 0, 0), head=(8, 0, 0))), end=dict(bare(EASY), headref=0.0), fps=24); c.k('headref', 0.0); c.hand_floor = True
    c.ch['rf'] = F((0, L['rf']), (.80, L['rf']), (1.20, (-.17, .04, .20, 32, -14, 0)), (1.50, (-.15, 0, .05, 24, 0, 0)), (1.80, (-.15, 0, .03, 24, 0, 0)), (3.5, (-.15, 0, .03, 24, 0, 0)), (3.62, (-.13, .03, .02, 22, 6, 0)), (3.74, H), (T, H)); c.ch['lf'] = F((0, L['lf']), (1.10, L['lf']), (1.55, (.155, .04, .16, 20, -14, 0)), (1.85, (.145, 0, -.01, 14, 0, 0)), (3.85, (.145, 0, -.01, 14, 0, 0)), (3.96, (.135, .03, -.03, 12, 6, 0)), (4.08, H), (T, H))
    c.ch['lfk'] = [(0, [18.]), (1.6, [10.]), (3.5, [8.]), (T, [0.])]; c.ch['rfk'] = [(0, [34.]), (1.4, [14.]), (3.5, [8.]), (T, [0.])]
    c.k('lh', (0, L['lh']), (.45, (.36, -.34, -.10)), (1.00, (.40, -.42, -.18)), (1.50, (.37, -.52, -.14)), (2.05, (.35, -.55, -.06)), (2.40, (.30, -.50, .18)), (2.75, (.205, -.445, .320)), (3.40, (.200, -.440, .320)), (3.75, (.215, -.470, .260)), (4.10, (.25, -.52, .13)), (T, H)); c.k('lhf', (0, L['lhf']), (.60, (.4, -.75, -.4)), (1.50, (.35, -.70, -.6)), (2.05, (.3, -.85, -.4)), (2.40, (.1, -.90, .3)), (2.75, (-.10, -.72, .68)), (3.40, (-.10, -.72, .68)), (3.75, (-.05, -.85, .5)), (T, H))
    c.k('lhp', (0, L['lhp']), (.60, (-.2, -.6, .3)), (1.50, (-.1, -.7, .7)), (2.05, (-.2, -.4, .85)), (2.40, (-.6, -.5, -.2)), (2.75, (-.5, -.6, -.6)), (3.40, (-.5, -.6, -.6)), (3.75, (-.6, -.4, -.6)), (T, H)); c.k('lhe', (0, L['lhe']), (1.0, (.8, .2, -.6)), (2.1, (.8, .1, -.6)), (2.75, (.85, -.3, -.4)), (3.4, (.85, -.3, -.4)), (T, E['lhe']))
    c.k('rh', (0, L['rh']), (.45, (-.20, -.36, .16)), (1.05, (-.11, -.38, .20)), (2.30, (-.11, -.38, .20)), (2.75, (-.18, -.44, .32)), (3.10, (-.18, -.445, .32)), (3.55, (-.11, -.39, .20)), (4.00, (-.13, -.41, .19)), (T, H)); c.k('rhf', (0, L['rhf']), (.60, (.9, -.2, .2)), (2.30, (.9, -.2, .2)), (2.75, (.10, -.72, .68)), (3.10, (.10, -.72, .68)), (3.55, (.9, -.2, .2)), (3.95, (.75, -.6, .2)), (T, H))
    c.k('rhp', (0, L['rhp']), (.60, (.1, .05, -1)), (2.30, (.1, .05, -1)), (2.75, (.5, -.6, -.6)), (3.10, (.5, -.6, -.6)), (3.55, (.1, .05, -1)), (3.95, (.3, .0, -.95)), (T, H)); c.k('rhe', (0, L['rhe']), (.8, (-.85, -.35, -.3)), (T, E['rhe']))
    c.ground = on_ground([(0, 1), (1.95, 1), (2.20, 0), (T, 0)], .012, 2); return c
