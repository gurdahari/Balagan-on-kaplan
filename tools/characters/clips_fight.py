"""Step 2d: the fighting system (fists, things as weapons, guns), moving while facing forward, being hit, giving up, helping.

Hand-keyed with the kit in pose.py; same conventions: metres / degrees for the reference man, +X own left, +Y up, +Z forward.
A motion is written as a list of (time, {channel: value}) on top of a stance: every channel starts and ends at its stance value,
'=' repeats the previous key (a hold), '.' returns to the stance.  The parts of the body get their own times: hips first, then chest, shoulder, hand.

Extra facts stored with a clip
  hit     [t0, t1] seconds in which `part` is dangerous (throws: the moment of release twice)
  part    handR handL footR kneeR elbowR head both      cancel   from here on the next attack may start
  dir     direction of travel in degrees, + = own left, 180 = backwards      hipYaw  how far the pelvis is turned towards it
  path    [[t, x, z], ...] way of the person while the clip runs, in metres along own left / forward; follow it and the feet do not slide
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, TAU
from clips_author import clip, H, B, breathe, life, prop, step, rods, on_ground, walking, TRUNK, ARMS

def turned(v, yaw): a = np.radians(yaw); return (v[0] * np.cos(a) + v[2] * np.sin(a), v[1], -v[0] * np.sin(a) + v[2] * np.cos(a))
def act(name, T, base, *keys, fps=30, loop=False, frame=None, grip=(), start=None, end=None, world='', **meta):
    """motion on top of the stance `base`; `start` / `end` replace single stance values at the two ends (chained attacks);
    world='l', 'r' or 'lr': the elbow poles of these arms are written in world axes (big turns of the chest)"""
    base = dict(base); frame = dict(frame or {})
    for h in world: base[h + 'he'] = turned(base[h + 'he'], base['pelr'][1] + base['chest'][1]); frame[h + 'he'] = 'world'
    c = Clip(name, T, fps, loop, frame=dict(base.get('frame', {}), **(frame or {})), **meta); c.grip |= set(grip) | set(base.get('grip', ()))
    st = {k: v for k, v in base.items() if k not in ('frame', 'grip')}; a0, a1 = dict(st, **(start or {})), dict(st, **(end or {})); ch = {}
    if 'path' in meta:                              # the person ends somewhere else: shift the closing stance
        _, x, z = meta['path'][-1]
        for k in ('pel', 'lf', 'rf'): a1[k] = tuple(np.add(a1[k], (x, 0, z, 0, 0, 0)[:len(a1[k])]))
    for t, d in keys:
        for k, v in d.items():
            if k in ('lfm', 'rfm'): a0.setdefault(k, 0.0); a1.setdefault(k, 0.0)
            l = ch.setdefault(k, [(0., a0[k])] if t > 1e-6 and not loop and k in a0 else [])
            l.append((float(t), l[-1][1] if isinstance(v, str) and v == '=' else a1[k] if isinstance(v, str) and v == '.' else v))
    for k in set(a0) | set(a1) | set(ch):
        l = ch.get(k) or [(0., a0[k])]
        if not loop and k in a1 and l[-1][0] < T - 1e-6 and (len(l) > 1 or k in a1 and a1[k] != a0[k]): l.append((T, a1[k]))
        c.ch[k] = [(t, np.atleast_1d(np.asarray(v, float)) if not isinstance(v, str) else v) for t, v in l]
    return c
def chest_turn(b): q = K.euler(*map(float, b['pelr'])); a = np.array(b['chest'], float); return K.qmul(K.qmul(K.qmul(q, K.euler(*(a * .30))), K.euler(*(a * .35))), K.euler(*(a * .35)))
def in_chest(b, h):
    """position, finger and palm direction of a stance's hand, given in the `up` frame, as values for the `chest` frame"""
    q = K.qconj(chest_turn(b)); return [tuple(K.qrot(q, np.array(b[h + e], float))) for e in ('', 'f', 'p')]
def mir(d):
    """the same pose for the other side of the body"""
    o = {}
    for k, v in d.items():
        a = np.array(v, float) if not isinstance(v, str) else v
        if isinstance(a, str): o[k] = a; continue
        q = {'l': 'r', 'r': 'l'}.get(k[0], k[0]) + k[1:] if k[:2] in ('lh', 'rh', 'lf', 'rf') else k
        if k[:2] in ('lh', 'rh') and a.shape == (3,): a = a * [-1, 1, 1]
        elif k in ('lf', 'rf'): a = a * [-1, 1, 1, 1, 1, 1]
        elif k == 'pel': a = a * [-1, 1, 1]
        elif k in ('pelr', 'chest', 'head'): a = a * [1, -1, -1]
        elif k in ('shl', 'shr'): q = {'shl': 'shr', 'shr': 'shl'}[k]
        o[q] = a
    return o

# ================================================================ unarmed: left foot in front, fists up
GUARD = dict(frame={'lh': 'up', 'rh': 'up'}, pel=(0, -.075, -.01), pelr=(4, -30, 0), chest=(10, 5, 0), headref=1.0, head=(7, 0, 0), shl=(3, 4), shr=(3, 0),
             lh=(.095, .035, .345), lhf=(-.22, .78, .58), lhp=(-.80, -.12, -.58), lhe=(.42, -.90, .10), rh=(-.085, .030, .225), rhf=(.22, .86, .44), rhp=(.80, -.15, -.58), rhe=(-.50, -.86, -.05),
             lf=(.105, 0, .19, -4, 0, 0), rf=(-.155, 0, -.205, 44, 12, 0), lfk=0.0, rfk=0.0)
@clip
def guard_idle():
    T = 1.4; c = act('guard_idle', T, GUARD, loop=True)
    c.osc('pel', (0, .013, 0), 2, .25); c.osc('pel', (.012, 0, .020), 1, .0); c.osc('pelr', (0, 3.0, .8), 1, .10); c.osc('chest', (1.6, 0, 0), 2, .05); c.osc('chest', (0, 3.0, -1.0), 1, .30); c.osc('head', (0, 1.5, 2.0), 1, .2)
    c.osc('lh', (.006, .014, .016), 2, .10); c.osc('lh', (.012, .004, .010), 1, .3); c.osc('rh', (.004, .013, .010), 2, .30); c.osc('rh', (.008, .005, .006), 1, .55); c.osc('lf', (0, 0, 0, 0, 5, 0), 2, -.02); c.add('lf', lambda t: np.array([[0, 0, 0, 0, 5, 0.]]) * np.ones((len(t), 1))); c.osc('rf', (0, 0, 0, 0, 5, 0), 2, .48)
    return c
FIST = dict(rhf=(.02, .04, 1), rhp=(.15, -1, .02), lhf=(-.02, .04, 1), lhp=(-.15, -1, .02))      # straight punch, palm down
@clip
def jab_l():
    """quick straight left from the shoulder, small step on the front foot"""
    return act('jab_l', .48, GUARD,
        (.05, dict(pel=(-.005, -.085, -.025), pelr=(4, -26, 0), chest=(9, 8, 0))), (.05, dict(lh=(.115, .015, .315), lhf=(-.18, .7, .65))),
        (.12, dict(pel=(.005, -.085, .055), pelr=(7, -37, 0))), (.14, dict(chest=(9, -16, 3), shl=(7, 17), head=(8, 3, -3))), (.145, dict(lh=(-.02, .085, .635), lhf=(-.03, .03, 1), lhp=(-.25, -1, .02), lhe=(.80, -.60, .05))),
        (.17, dict(pel=(.005, -.085, .065), pelr=(7, -38, 0), chest=(9, -17, 3), shl=(7, 17))), (.185, dict(lh=(-.02, .08, .625), lhf=(-.03, .03, 1), lhp=(-.25, -1, .02), lhe=(.80, -.60, .05))),
        (.08, dict(rh=(-.080, .035, .20))), (.18, dict(rh=(-.070, .045, .17))), (.30, dict(rh='.')),
        (.29, dict(lh=(.085, .025, .33), lhf='.', lhp='.', lhe='.', shl='.')), (.30, dict(pelr=(5, -31, 0), chest=(9, 3, 0), head=(7, 1, 0))), (.32, dict(pel=(0, -.082, .012))), (.38, dict(lh=(.10, .028, .34), chest=(10, 5.5, 0))),
        (.04, dict(lf=(.105, 0, .19, -4, 6, 0))), (.09, dict(lf=(.105, .022, .235, -4, -4, 0))), (.13, dict(lf=(.105, 0, .26, -4, 0, 0))), (.27, dict(lf='=')), (.33, dict(lf=(.105, .018, .225, -4, 6, 0))), (.40, dict(lf='.')),
        (.13, dict(rf=(-.155, 0, -.205, 42, 24, 0))), (.24, dict(rf='=')), (.40, dict(rf='.')), hit=[.10, .19], part='handL', cancel=.28)
@clip
def cross_r():
    """straight right: the back heel turns out, hips and shoulder follow through"""
    return act('cross_r', .62, GUARD,
        (.07, dict(pel=(-.020, -.095, -.035), pelr=(5, -35, 1))), (.09, dict(chest=(11, -4, 3), rh=(-.115, .005, .185), rhf=(.16, .75, .65))),
        (.17, dict(pel=(.030, -.100, .075), pelr=(9, 12, -1))), (.20, dict(chest=(12, 26, -5), shr=(8, 18), head=(9, 4, -5))), (.205, dict(rh=(.015, .085, .640), rhf=(.03, .02, 1), rhp=(.22, -1, .02), rhe=(-.82, -.56, .05))),
        (.24, dict(pel=(.034, -.102, .092), pelr=(9, 17, -1), chest=(13, 30, -6), shr=(8, 19))), (.25, dict(rh=(.025, .070, .640), rhf=(.05, -.02, 1), rhp=(.28, -1, .0), rhe=(-.82, -.56, .05))), (.27, dict(head=(9, 4, -5))),
        (.10, dict(lh=(.085, .035, .30))), (.21, dict(lh=(.105, .055, .165), lhf=(-.30, .90, .30), lhp=(-.75, -.1, -.65))), (.34, dict(lh='=', lhf='=', lhp='=')), (.48, dict(lh='.', lhf='.', lhp='.')),
        (.33, dict(rh=(-.045, .015, .43), rhf=(.10, .45, .9), rhp=(.65, -.70, -.2), rhe=(-.60, -.80, 0))), (.42, dict(rh=(-.100, .010, .25), rhf='.', rhp='.', rhe='.', shr='.')),
        (.38, dict(pelr=(6, -14, 0), chest=(11, 10, -1), head=(8, 1, 0))), (.42, dict(pel=(.008, -.088, .020))), (.52, dict(pelr=(4.5, -29, 0), chest=(10, 5, 0), rh=(-.09, .026, .23))),
        (.06, dict(rf=(-.155, 0, -.205, 40, 16, 0))), (.18, dict(rf=(-.155, 0, -.205, 2, 40, 0), rfk=0.0)), (.27, dict(rf=(-.155, 0, -.205, -2, 42, 0))), (.42, dict(rf=(-.155, 0, -.205, 32, 20, 0))), (.52, dict(rf='.')),
        (.16, dict(lf=(.105, 0, .19, 4, 0, 0))), (.30, dict(lf='=')), (.46, dict(lf='.')), hit=[.15, .26], part='handR', cancel=.40)
@clip
def hook_l():
    """left hook to the head: weight on the front leg, then hips and front foot turn in, elbow at shoulder height"""
    return act('hook_l', .64, GUARD,
        (.10, dict(pel=(.045, -.110, .035), pelr=(7, -12, -3))), (.12, dict(chest=(11, 15, -7), lh=(.225, -.035, .235), lhf=(-.05, .55, .85), lhp=(-.95, -.1, -.05), lhe=(.75, -.60, -.20), head=(9, -4, -3))),
        (.20, dict(pel=(.010, -.095, .030), pelr=(5, -58, 2))), (.225, dict(chest=(9, -20, 7), shl=(14, 12))), (.19, dict(lh=(.200, .070, .440), lhf=(-.70, .08, .70), lhp=(-.50, -.85, -.15), lhe=(.95, -.12, .10))),
        (.245, dict(lh=(-.070, .105, .455), lhf=(-.99, .05, .10), lhp=(-.05, -.92, -.38), lhe=(.95, .10, .30))), (.29, dict(lh=(-.185, .070, .365), lhf=(-.95, -.05, -.25), lhp=(.10, -.92, -.38), lhe=(.80, .05, .60), pelr=(5, -62, 2), chest=(9, -25, 7), shl=(12, 14))), (.27, dict(head=(8, 3, 3))),
        (.12, dict(rh=(-.085, .035, .19))), (.26, dict(rh=(-.055, .055, .165))), (.42, dict(rh='.')),
        (.40, dict(lh=(-.020, -.030, .30), lhf=(-.55, .55, .5), lhp=(-.55, -.6, -.5), lhe=(.60, -.65, .45), shl='.')), (.44, dict(pelr=(5, -40, 0), chest=(10, -3, 1), pel=(0, -.085, .01))), (.50, dict(lh=(.080, .015, .33), lhf='.', lhp='.', lhe='.')), (.52, dict(pelr=(4, -31, 0), chest=(10, 4, 0))),
        (.10, dict(lf=(.105, 0, .19, 6, 0, 0))), (.21, dict(lf=(.105, 0, .19, -38, 26, 0))), (.31, dict(lf=(.105, 0, .19, -42, 28, 0))), (.48, dict(lf=(.105, 0, .19, -10, 8, 0))), (.56, dict(lf='.')),
        (.12, dict(rf=(-.155, 0, -.205, 42, 22, 0))), (.24, dict(rf=(-.155, 0, -.205, 56, 2, 0))), (.36, dict(rf='=')), (.52, dict(rf='.')), world='l', hit=[.17, .28], part='handL', cancel=.44)
@clip
def hook_r():
    """wide right hook, the whole body turns behind it"""
    return act('hook_r', .72, GUARD,
        (.11, dict(pel=(-.050, -.115, -.030), pelr=(7, -46, 4))), (.135, dict(chest=(11, -14, 7), rh=(-.245, -.045, .150), rhf=(.05, .55, .85), rhp=(.95, -.1, -.05), rhe=(-.80, -.55, -.35), head=(9, 4, 3))),
        (.22, dict(pel=(.030, -.105, .070), pelr=(8, 22, -3))), (.255, dict(chest=(12, 28, -9), shr=(14, 14))), (.215, dict(rh=(-.245, .070, .420), rhf=(.70, .08, .70), rhp=(.50, -.85, -.15), rhe=(-.95, -.12, .0))),
        (.275, dict(rh=(.050, .110, .490), rhf=(.99, .03, .14), rhp=(.05, -.92, -.38), rhe=(-.95, .10, .30))), (.33, dict(rh=(.205, .050, .390), rhf=(.95, -.10, -.25), rhp=(-.10, -.92, -.38), rhe=(-.80, .05, .60), pelr=(9, 30, -3), chest=(13, 34, -9), pel=(.036, -.108, .080), shr=(12, 16))), (.30, dict(head=(9, 2, -5))),
        (.13, dict(lh=(.080, .040, .28))), (.27, dict(lh=(.095, .060, .165), lhf=(-.30, .90, .30), lhp=(-.75, -.1, -.65))), (.42, dict(lh='=', lhf='=', lhp='=')), (.56, dict(lh='.', lhf='.', lhp='.')),
        (.46, dict(rh=(.030, -.040, .33), rhf=(.55, .50, .55), rhp=(.55, -.6, -.5), rhe=(-.60, -.65, .45), shr='.')), (.50, dict(pelr=(6, -8, -1), chest=(11, 12, -3), pel=(.01, -.09, .02), head=(8, 0, -1))), (.58, dict(rh=(-.075, .010, .24), rhf='.', rhp='.', rhe='.')), (.62, dict(pelr=(4, -29, 0), chest=(10, 5, 0))),
        (.10, dict(rf=(-.155, 0, -.205, 46, 6, 0))), (.23, dict(rf=(-.155, 0, -.205, -4, 40, 0))), (.36, dict(rf=(-.155, 0, -.205, -12, 46, 0))), (.52, dict(rf=(-.155, 0, -.205, 26, 24, 0))), (.62, dict(rf='.')),
        (.22, dict(lf=(.105, 0, .19, 10, 0, 0))), (.38, dict(lf='=')), (.56, dict(lf='.')), world='r', hit=[.19, .31], part='handR', cancel=.48)
@clip
def uppercut_r():
    """dips under, then the legs push the right fist up in front of the body"""
    return act('uppercut_r', .74, GUARD,
        (.13, dict(pel=(-.045, -.205, .000), pelr=(13, -40, 4))), (.15, dict(chest=(17, -8, 8), rh=(-.200, -.270, .130), rhf=(.10, .30, .95), rhp=(.65, .60, -.35), rhe=(-.65, -.60, -.45), head=(2, 2, 2))),
        (.25, dict(pel=(.030, -.075, .060), pelr=(3, 10, -1))), (.24, dict(rh=(-.080, -.120, .400), rhf=(.10, .45, .90), rhp=(.30, .85, -.40), rhe=(-.45, -.85, -.10))), (.28, dict(chest=(1, 20, -4), shr=(10, 10), head=(-2, 3, -4))),
        (.30, dict(rh=(.030, .165, .400), rhf=(.0, .97, .25), rhp=(.02, .22, -1), rhe=(-.30, -.92, .15))), (.36, dict(rh=(.055, .290, .290), rhf=(-.02, 1, .0), rhp=(.02, -.02, -1), rhe=(-.35, -.80, .45), pel=(.034, -.055, .066), pelr=(1, 14, -1), chest=(-3, 24, -5), shr=(16, 10))),
        (.14, dict(lh=(.090, .010, .30))), (.28, dict(lh=(.110, .030, .19))), (.44, dict(lh='=')), (.60, dict(lh='.')),
        (.49, dict(rh=(-.020, .120, .300), rhf=(.10, .95, .30), rhp=(.50, .0, -.85), rhe=(-.45, -.88, .05), shr='.')), (.52, dict(pelr=(4, -14, 0), chest=(8, 9, -1), pel=(.008, -.075, .015), head=(6, 0, 0))), (.62, dict(rh='.', rhf='.', rhp='.', rhe='.', pelr=(4, -29, 0), chest=(10, 5, 0))),
        (.13, dict(rf=(-.155, 0, -.205, 42, 20, 0))), (.27, dict(rf=(-.155, 0, -.205, 4, 44, 0))), (.40, dict(rf=(-.155, 0, -.205, 2, 46, 0))), (.56, dict(rf=(-.155, 0, -.205, 32, 20, 0))), (.65, dict(rf='.')),
        (.13, dict(lf=(.105, 0, .19, -2, 0, 0))), (.30, dict(lf=(.105, 0, .19, 2, 6, 0))), (.45, dict(lf='=')), (.6, dict(lf='.')), hit=[.22, .34], part='handR', cancel=.52)
@clip
def elbow_r():
    """short step in, the right elbow comes round at head height"""
    return act('elbow_r', .60, GUARD,
        (.08, dict(pel=(-.020, -.095, -.020), pelr=(5, -40, 2), chest=(10, -8, 4))), (.10, dict(rh=(-.150, .045, .175), rhf=(.45, .75, .45), rhp=(.65, -.55, -.5), rhe=(-.90, -.30, -.35))),
        (.17, dict(pel=(.030, -.095, .100), pelr=(8, 16, -2))), (.175, dict(rh=(-.070, .100, .190), rhf=(.92, .20, .20), rhp=(.15, -.90, -.35), rhe=(-.85, .12, .55))), (.205, dict(chest=(12, 34, -8), shr=(16, 16), head=(8, 4, -4))),
        (.215, dict(rh=(.100, .085, .175), rhf=(.98, .02, .0), rhp=(.0, -.92, -.38), rhe=(-.30, .16, .95))), (.27, dict(rh=(.150, .050, .145), rhf=(.94, -.08, -.25), rhp=(-.1, -.92, -.30), rhe=(-.05, .10, 1.0), pelr=(9, 24, -2), chest=(13, 40, -8), pel=(.034, -.096, .110))),
        (.10, dict(lh=(.090, .040, .33))), (.21, dict(lh=(.120, .040, .180))), (.34, dict(lh='=')), (.50, dict(lh='.')),
        (.38, dict(rh=(.010, .040, .200), rhf=(.60, .65, .30), rhp=(.60, -.45, -.5), rhe=(-.65, -.65, .30), shr='.')), (.41, dict(pelr=(6, -10, 0), chest=(11, 10, -1), pel=(.01, -.085, .035), head=(7, 0, 0))), (.49, dict(rh='.', rhf='.', rhp='.', rhe='.')), (.52, dict(pelr=(4, -29, 0), chest=(10, 5, 0))),
        (.05, dict(lf=(.105, 0, .19, -4, 8, 0))), (.11, dict(lf=(.105, .03, .27, 0, -4, 0))), (.16, dict(lf=(.105, 0, .315, 4, 0, 0))), (.33, dict(lf='=')), (.41, dict(lf=(.105, .02, .25, 0, 8, 0))), (.48, dict(lf='.')),
        (.18, dict(rf=(-.155, 0, -.205, 2, 40, 0))), (.30, dict(rf=(-.155, 0, -.205, -2, 44, 0))), (.44, dict(rf=(-.155, 0, -.205, 34, 20, 0))), (.52, dict(rf='.')), world='r', hit=[.15, .26], part='elbowR', cancel=.40)
@clip
def knee_r():
    """grabs and pulls down while the right knee comes up"""
    return act('knee_r', .80, GUARD,
        (.13, dict(pel=(.035, -.085, .045), pelr=(9, -20, 0), chest=(8, 2, 0), lh=(.125, .055, .470), lhf=(-.25, .35, .9), lhp=(-.55, -.80, .1), rh=(-.125, .060, .450), rhf=(.25, .35, .9), rhp=(.55, -.80, .1), rhe=(-.60, -.75, .0))), (.19, dict(lh='=', rh='=')),
        (.24, dict(pel=(.075, -.030, .130), pelr=(-9, 4, -3))), (.31, dict(pel=(.080, -.020, .185), pelr=(-17, 14, -4), chest=(24, 0, 2), head=(10, 0, 0))), (.33, dict(lh=(.155, -.235, .270), lhf=(-.25, -.20, .95), lhp=(-.60, -.75, .1), rh=(-.155, -.225, .250), rhf=(.25, -.20, .95), rhp=(.60, -.75, .1), rhe=(-.75, -.60, -.3))),
        (.40, dict(pel=(.080, -.030, .175), pelr=(-13, 10, -3), chest=(20, 0, 2), lh='=', rh='=')),
        (.10, dict(rf=(-.155, 0, -.205, 36, 24, 0))), (.17, dict(rf=(-.150, .02, -.20, 26, 46, 0), rfm=0.0, rf2=(-.09, -.52, -.05, 6, 46))), (.25, dict(rfm=1.0, rf2=(-.085, -.40, .18, 4, 40))), (.315, dict(rf2=(-.075, -.290, .330, 0, 34))), (.39, dict(rf2=(-.075, -.320, .300, 0, 34), rfm=1.0)), (.49, dict(rf=(-.150, .10, .04, 20, 18, 0), rfm=0.0)), (.60, dict(rf=(-.155, 0, -.205, 42, 18, 0))),
        (.18, dict(lf=(.105, 0, .19, 8, 0, 0))), (.31, dict(lf=(.105, 0, .19, 18, 20, 0))), (.42, dict(lf=(.105, 0, .19, 16, 8, 0))), (.62, dict(lf='.')),
        (.50, dict(lh=(.115, -.060, .34), lhf='.', lhp='.', rh=(-.105, -.060, .25), rhf='.', rhp='.', rhe='.')), (.52, dict(pel=(.040, -.080, .070), pelr=(2, -12, -1), chest=(12, 3, 1))), (.66, dict(pel='.', pelr='.', chest='.', head='.', lh='.', rh='.')), hit=[.24, .38], part='kneeR', cancel=.56)
@clip
def kick_front():
    """push kick with the back leg: knee to the chest, the hip drives the sole forward at belly height"""
    return act('kick_front', .88, GUARD,
        (.13, dict(pel=(.050, -.085, .050), pelr=(7, -20, 0))), (.23, dict(pel=(.085, -.040, .110), pelr=(-6, -4, -4), chest=(16, 2, 2))), (.355, dict(pel=(.085, -.050, .200), pelr=(-26, 14, -7), chest=(17, -8, 5), head=(9, 0, 0))), (.41, dict(pel=(.085, -.050, .190), pelr=(-24, 13, -6), chest=(17, -8, 5))),
        (.10, dict(rf=(-.155, 0, -.205, 36, 24, 0))), (.17, dict(rf=(-.150, .03, -.20, 22, 44, 0), rfm=0.0, rf2=(-.09, -.50, .0, 5, 40))), (.25, dict(rfm=1.0, rf2=(-.085, -.255, .325, 2, 6))), (.27, dict(rfm=1.0)), (.335, dict(rfm=0.0, rf=(-.060, .880, .905, 0, -70, 0))), (.355, dict(rf=(-.055, .900, .955, 0, -72, 0))), (.41, dict(rf=(-.055, .890, .930, 0, -68, 0), rfm=0.0)), (.53, dict(rf=(-.085, .46, .42, 4, -10, 0))), (.66, dict(rf=(-.140, .06, -.10, 30, 12, 0))), (.72, dict(rf=(-.155, 0, -.205, 44, 16, 0))),
        (.16, dict(lf=(.105, 0, .19, 10, 0, 0))), (.36, dict(lf=(.105, 0, .19, 34, 10, 0))), (.50, dict(lf=(.105, 0, .19, 26, 4, 0))), (.72, dict(lf='.')),
        (.18, dict(rh=(-.115, .010, .22))), (.36, dict(rh=(-.330, -.250, .060), rhf=(-.20, -.55, .80), rhp=(.85, -.30, .10), rhe=(-.75, -.45, -.45))), (.43, dict(rh='=', rhf='=', rhp='=', rhe='=')), (.36, dict(lh=(.130, .020, .270))), (.60, dict(rh=(-.130, -.040, .23), rhf='.', rhp='.', rhe='.', lh='.')),
        (.55, dict(pel=(.060, -.060, .110), pelr=(-4, -2, -2), chest=(14, 2, 1), head=(8, 0, 0))), (.72, dict(pel='.', pelr='.', chest='.', head='.', rh='.')), hit=[.30, .42], part='footR', cancel=.62)
@clip
def kick_low():
    """low round kick with the right shin against the leg"""
    return act('kick_low', .80, GUARD,
        (.12, dict(pel=(.050, -.100, .040), pelr=(7, -34, 0), chest=(10, 8, 0))), (.21, dict(pel=(.090, -.080, .100), pelr=(4, 14, -8))), (.285, dict(pel=(.100, -.075, .130), pelr=(0, 52, -13))), (.31, dict(chest=(11, -22, 6), head=(9, 6, -2))), (.36, dict(pel=(.100, -.080, .125), pelr=(1, 62, -12), chest=(11, -26, 6))),
        (.12, dict(rf=(-.165, 0, -.205, 40, 26, 0), rfk=0.0)), (.18, dict(rf=(-.260, .10, -.200, 30, 40, 10), rfk=-10.0)), (.235, dict(rf=(-.360, .300, .190, 0, 34, 36), rfk=-50.0)), (.285, dict(rf=(-.040, .395, .700, -22, 30, 62), rfk=-80.0)), (.345, dict(rf=(.260, .340, .640, -52, 28, 58), rfk=-80.0)), (.45, dict(rf=(.160, .250, .420, -40, 24, 36), rfk=-60.0)), (.56, dict(rf=(-.100, .110, .060, 0, 18, 10), rfk=-20.0)), (.66, dict(rf=(-.155, 0, -.205, 42, 16, 0), rfk=0.0)),
        (.12, dict(lf=(.105, 0, .19, 12, 6, 0))), (.29, dict(lf=(.105, 0, .19, 62, 16, 0))), (.40, dict(lf=(.105, 0, .19, 66, 6, 0))), (.56, dict(lf=(.105, 0, .19, 24, 10, 0))), (.68, dict(lf='.')),
        (.15, dict(rh=(-.150, .010, .260))), (.30, dict(rh=(-.420, -.280, .060), rhf=(-.35, -.60, .60), rhp=(.80, -.35, .10), rhe=(-.75, -.35, -.55))), (.38, dict(rh='=', rhf='=', rhp='=', rhe='=')), (.56, dict(rh=(-.150, -.060, .23), rhf='.', rhp='.', rhe='.')), (.20, dict(lh=(.090, .050, .30))), (.32, dict(lh=(.075, .060, .200))), (.46, dict(lh='=')), (.60, dict(lh='.')),
        (.48, dict(pel=(.075, -.085, .070), pelr=(3, 22, -5), chest=(11, -8, 2))), (.66, dict(pel='.', pelr='.', chest='.', head='.', rh='.')), hit=[.23, .34], part='footR', cancel=.58)
@clip
def kick_round():
    """round kick to the ribs or the head: the standing foot turns out, the hip rolls over, the body leans away"""
    return act('kick_round', 1.0, GUARD,
        (.14, dict(pel=(.050, -.105, .040), pelr=(7, -36, 0), chest=(10, 10, 0))), (.25, dict(pel=(.090, -.050, .100), pelr=(0, 18, -18), chest=(12, 2, 2))), (.355, dict(pel=(.095, -.035, .120), pelr=(-6, 78, -38))), (.375, dict(chest=(12, -26, 2), head=(10, 14, -6))), (.44, dict(pel=(.095, -.040, .115), pelr=(-5, 90, -36), chest=(12, -30, 3))),
        (.13, dict(rf=(-.165, 0, -.205, 40, 26, 0), rfk=0.0)), (.20, dict(rf=(-.250, .16, -.180, 26, 40, 14), rfk=-14.0)), (.275, dict(rf=(-.360, .620, .180, 0, 36, 50), rfk=-60.0)), (.355, dict(rf=(-.010, 1.120, .775, -10, 28, 80), rfk=-88.0)), (.415, dict(rf=(.330, 1.060, .660, -46, 26, 78), rfk=-88.0)), (.53, dict(rf=(.260, .640, .430, -40, 24, 48), rfk=-70.0)), (.67, dict(rf=(-.060, .200, .100, -4, 20, 14), rfk=-24.0)), (.80, dict(rf=(-.155, 0, -.205, 42, 16, 0), rfk=0.0)),
        (.14, dict(lf=(.105, 0, .19, 16, 8, 0))), (.36, dict(lf=(.105, 0, .19, 92, 16, 0))), (.48, dict(lf=(.105, 0, .19, 96, 8, 0))), (.70, dict(lf=(.105, 0, .19, 28, 10, 0))), (.84, dict(lf='.')),
        (.17, dict(rh=(-.150, .010, .260))), (.36, dict(rh=(-.400, -.230, .150), rhf=(-.35, -.65, .60), rhp=(.80, -.35, .10), rhe=(-.80, -.30, -.40))), (.48, dict(rh='=', rhf='=', rhp='=', rhe='=')), (.70, dict(rh=(-.150, -.060, .23), rhf='.', rhp='.', rhe='.')), (.22, dict(lh=(.090, .050, .30))), (.36, dict(lh=(.060, .060, .230))), (.52, dict(lh='=')), (.74, dict(lh='.')),
        (.60, dict(pel=(.080, -.060, .080), pelr=(2, 34, -12), chest=(11, -8, 2), head=(9, 4, -2))), (.82, dict(pel='.', pelr='.', chest='.', head='.', rh='.')), hit=[.31, .43], part='footR', cancel=.72)
@clip
def stomp():
    """on somebody lying in front: the knee goes up, then the whole weight comes down"""
    return act('stomp', .90, GUARD,
        (.14, dict(pel=(.045, -.080, .040), pelr=(8, -16, 0), chest=(12, 2, 0), head=(16, 0, 0))), (.30, dict(pel=(.085, -.010, .100), pelr=(-4, 0, -4), chest=(16, 0, 3), head=(26, 0, 0))), (.44, dict(pel=(.010, -.120, .230), pelr=(16, 8, 1), chest=(20, 4, -2), head=(30, 0, 0))), (.52, dict(pel=(.008, -.128, .235), pelr=(17, 8, 1), chest=(21, 4, -2))),
        (.10, dict(rf=(-.155, 0, -.205, 36, 24, 0))), (.18, dict(rf=(-.140, .06, -.12, 20, 40, 0))), (.30, dict(rf=(-.080, .500, .260, 4, 4, 0))), (.34, dict(rf=(-.080, .480, .310, 4, -4, 0))), (.415, dict(rf=(-.085, .010, .430, 6, 0, 0))), (.56, dict(rf=(-.085, 0, .430, 6, 0, 0))), (.66, dict(rf=(-.120, .08, .130, 24, 16, 0))), (.76, dict(rf=(-.155, 0, -.205, 44, 16, 0))),
        (.16, dict(lf=(.105, 0, .19, 8, 0, 0))), (.30, dict(lf=(.105, 0, .19, 16, 12, 0))), (.42, dict(lf=(.105, 0, .19, 14, 0, 0))), (.70, dict(lf='.')),
        (.26, dict(lh=(.300, -.060, .250), lhf=(.20, .10, 1), lhp=(-.40, -.90, 0), lhe=(.75, -.60, -.1), rh=(-.300, -.050, .180), rhf=(-.20, .10, 1), rhp=(.40, -.90, 0), rhe=(-.75, -.60, -.2))), (.44, dict(lh=(.290, -.280, .100), rh=(-.300, -.300, .040), lhf=(.20, -.50, .8), rhf=(-.20, -.50, .8))), (.54, dict(lh='=', rh='=', lhf='=', rhf='=', lhp='=', rhp='=', lhe='=', rhe='=')), (.74, dict(lh='.', rh='.', lhf='.', rhf='.', lhp='.', rhp='.', lhe='.', rhe='.')),
        (.66, dict(pel=(.020, -.095, .090), pelr=(8, -12, 0), chest=(14, 4, 0), head=(16, 0, 0))), (.80, dict(pel='.', pelr='.', chest='.', head='.')), hit=[.35, .46], part='footR', cancel=.64)
@clip
def headbutt():
    """both hands hold on, the forehead snaps forward"""
    return act('headbutt', .70, GUARD, (.02, dict(headref=0.6)),
        (.10, dict(lh=(.150, .040, .440), lhf=(-.20, .45, .85), lhp=(-.70, -.65, .1), rh=(-.150, .040, .420), rhf=(.20, .45, .85), rhp=(.70, -.65, .1), rhe=(-.60, -.75, .0))),
        (.16, dict(pel=(-.005, -.080, -.045), pelr=(-4, -16, 0))), (.18, dict(chest=(-8, 4, 0), head=(-20, 4, 0), lh=(.150, .010, .470), rh=(-.150, .010, .450))),
        (.265, dict(pel=(.010, -.100, .110), pelr=(16, -6, 0))), (.285, dict(chest=(24, 6, 0), head=(26, 0, 0), headref=0.4)), (.30, dict(lh=(.160, -.060, .250), rh=(-.160, -.060, .230), lhf=(-.15, .15, 1), rhf=(.15, .15, 1))), (.34, dict(chest=(24, 6, 0), head=(24, 0, 0), pel=(.010, -.100, .110), pelr=(16, -6, 0), headref=0.4)),
        (.06, dict(lf=(.105, 0, .19, -2, 6, 0))), (.14, dict(lf=(.105, .02, .230, 0, -4, 0))), (.21, dict(lf=(.105, 0, .290, 2, 0, 0))), (.40, dict(lf='=')), (.49, dict(lf=(.105, .02, .23, 0, 6, 0))), (.56, dict(lf='.')), (.27, dict(rf=(-.155, 0, -.205, 24, 34, 0))), (.36, dict(rf='=')), (.56, dict(rf='.')),
        (.45, dict(lh=(.120, -.010, .32), rh=(-.110, -.010, .24), lhf='.', rhf='.', lhp='.', rhp='.', rhe='.')), (.47, dict(pelr=(6, -20, 0), chest=(10, 6, 0), head=(8, 0, 0), headref=.9, pel=(.005, -.085, .035))), (.58, dict(lh='.', rh='.', pelr='.', chest='.', head='.', headref=1.0, pel='.')), hit=[.22, .32], part='head', cancel=.46)
@clip
def shove():
    """both palms against the chest of the other person, legs and hips behind it"""
    return act('shove', .80, GUARD,
        (.15, dict(pel=(.0, -.110, -.055), pelr=(4, -14, 0), chest=(8, 4, 0))), (.16, dict(lh=(.150, -.080, .235), lhf=(-.05, .85, .35), lhp=(-.10, -.40, .92), lhe=(.70, -.65, -.45), rh=(-.150, -.080, .225), rhf=(.05, .85, .35), rhp=(.10, -.40, .92), rhe=(-.70, -.65, -.45))),
        (.29, dict(pel=(.005, -.120, .150), pelr=(17, -6, 0), chest=(12, 5, 0), shl=(4, 16), shr=(4, 16), head=(7, 0, 0))), (.30, dict(lh=(.135, .010, .575), lhf=(-.04, .93, .35), lhp=(.0, -.28, .96), lhe=(.75, -.60, .0), rh=(-.135, .010, .565), rhf=(.04, .93, .35), rhp=(.0, -.28, .96), rhe=(-.75, -.60, .0))),
        (.38, dict(pel=(.005, -.120, .160), pelr=(18, -6, 0), chest=(12, 5, 0), shl='=', shr='=', lh='=', rh='=', lhf='=', rhf='=', lhp='=', rhp='=')),
        (.06, dict(lf=(.105, 0, .19, -2, 8, 0))), (.16, dict(lf=(.105, .035, .28, 0, -4, 0))), (.23, dict(lf=(.105, 0, .355, 2, 0, 0))), (.46, dict(lf='=')), (.56, dict(lf=(.105, .025, .26, 0, 8, 0))), (.65, dict(lf='.')), (.28, dict(rf=(-.155, 0, -.205, 20, 40, 0))), (.42, dict(rf='=')), (.64, dict(rf='.')),
        (.54, dict(lh=(.120, -.060, .34), rh=(-.110, -.060, .25), lhf='.', rhf='.', lhp='.', rhp='.', lhe='.', rhe='.', shl='.', shr='.')), (.56, dict(pel=(.0, -.095, .050), pelr=(8, -20, 0), chest=(10, 5, 0))), (.69, dict(pel='.', pelr='.', chest='.', head='.', lh='.', rh='.')), hit=[.22, .38], part='both', cancel=.56)
@clip
def block_hit():
    """the forearms take a blow in front of the face"""
    return act('block_hit', .36, GUARD, (.03, dict(headref=.8)),
        (.045, dict(lh=(.075, .080, .270), lhf=(-.12, .97, .15), lhp=(-.55, .0, -.83), rh=(-.070, .080, .235), rhf=(.12, .97, .15), rhp=(.55, .0, -.83))), (.05, dict(head=(16, 0, 0), chest=(16, 4, 0))),
        (.105, dict(lh=(.080, .060, .185), rh=(-.070, .060, .160), pel=(-.004, -.105, -.075), pelr=(-3, -32, 0), chest=(13, 0, 2), head=(12, -4, 0))), (.15, dict(pel=(-.004, -.110, -.080), chest=(17, 1, 1))),
        (.25, dict(lh=(.090, .045, .310), rh=(-.080, .040, .215), lhf='.', rhf='.', lhp='.', rhp='.', pel=(0, -.085, -.020), pelr=(3, -31, 0), chest=(12, 4, 0), head=(9, 0, 0))),
        (.12, dict(rf=(-.155, 0, -.205, 44, 0, 0))), (.12, dict(lf=(.105, 0, .19, -4, -4, 0))), (.27, dict(lf='.', rf='.')))
@clip
def dodge_l():
    """quick hop to the own left, fists stay up"""
    D = .85; return act('dodge_l', .50, GUARD, path=[[0, 0, 0], [.05, .015, 0], [.12, .17, 0], [.26, .73, 0], [.33, .83, 0], [.40, D, 0], [.50, D, 0]], *[
        (.07, dict(pel=(.020, -.160, -.010), pelr=(7, -28, -5))), (.10, dict(chest=(17, 6, -13), head=(9, 0, 6))), (.17, dict(pel=(.36, -.105, .0), pelr=(8, -26, -16))), (.28, dict(pel=(.79, -.165, .0), pelr=(7, -30, -2), chest=(14, 4, 5))), (.32, dict(head=(8, 0, -3))), (.38, dict(pel=(.875, -.125, -.005), pelr=(6, -31, 3), chest=(12, 5, 3))), (.45, dict(chest='.', pelr='.', head='.')),
        (.04, dict(lf=(.105, .0, .19, 0, 16, 0))), (.12, dict(lf=(.33, .070, .19, 4, 14, 0))), (.235, dict(lf=(.955, .0, .19, 4, 4, 0))), (.30, dict(lf=(.955, .0, .19, 0, 0, 0))), (.40, dict(lf='.')), (.08, dict(rf=(-.155, 0, -.205, 40, 14, 0))), (.17, dict(rf=(-.155, 0, -.205, 24, 46, 0))), (.25, dict(rf=(.24, .080, -.21, 34, 26, 0))), (.335, dict(rf=(.695, .0, -.205, 44, 18, 0))), (.42, dict(rf='.')),
        (.16, dict(lh=(.120, .020, .33), rh=(-.110, .020, .23))), (.30, dict(lh=(.085, .010, .33), rh=(-.075, .010, .23)))])
@clip
def dodge_r():
    """quick hop to the own right"""
    D = -.85; return act('dodge_r', .50, GUARD, path=[[0, 0, 0], [.05, -.015, 0], [.12, -.17, 0], [.26, -.73, 0], [.33, -.83, 0], [.40, D, 0], [.50, D, 0]], *[
        (.07, dict(pel=(-.020, -.160, -.010), pelr=(7, -31, 5))), (.10, dict(chest=(17, 2, 13), head=(9, 0, -6))), (.17, dict(pel=(-.36, -.105, .0), pelr=(8, -30, 16))), (.28, dict(pel=(-.79, -.165, .0), pelr=(7, -30, 2), chest=(14, 4, -5))), (.32, dict(head=(8, 0, 3))), (.38, dict(pel=(-.875, -.125, -.005), pelr=(6, -29, -3), chest=(12, 5, -3))), (.45, dict(chest='.', pelr='.', head='.')),
        (.04, dict(rf=(-.155, .0, -.205, 44, 20, 0))), (.12, dict(rf=(-.38, .070, -.205, 46, 18, 0))), (.235, dict(rf=(-1.005, .0, -.205, 46, 10, 0))), (.30, dict(rf=(-1.005, .0, -.205, 44, 4, 0))), (.40, dict(rf='.')), (.08, dict(lf=(.105, 0, .19, -2, 8, 0))), (.17, dict(lf=(.105, 0, .19, 4, 44, 0))), (.25, dict(lf=(-.29, .080, .20, 0, 22, 0))), (.335, dict(lf=(-.745, .0, .19, -4, 6, 0))), (.42, dict(lf='.')),
        (.16, dict(lh=(.080, .020, .33), rh=(-.075, .020, .23))), (.30, dict(lh=(.110, .010, .33), rh=(-.105, .010, .23)))])
@clip
def dodge_back():
    """hop backwards out of reach"""
    D = -.80; return act('dodge_back', .50, GUARD, path=[[0, 0, 0], [.05, 0, -.02], [.12, 0, -.18], [.26, 0, -.69], [.33, 0, -.78], [.40, 0, D], [.50, 0, D]], *[
        (.06, dict(pel=(.0, -.145, -.010), pelr=(0, -29, 0))), (.09, dict(chest=(2, 5, 0), head=(0, 0, 0))), (.17, dict(pel=(.0, -.095, -.34), pelr=(-12, -30, 0), chest=(0, 4, 0))), (.28, dict(pel=(0, -.150, -.735), pelr=(2, -31, 0), chest=(20, 4, 0), head=(12, 0, 0))), (.38, dict(pel=(0, -.115, -.815), pelr=(7, -30, 0), chest=(13, 5, 0))), (.45, dict(chest='.', pelr='.', head='.')),
        (.04, dict(rf=(-.155, 0, -.205, 44, 24, 0))), (.12, dict(rf=(-.155, .060, -.42, 44, 26, 0))), (.225, dict(rf=(-.155, 0, -1.005, 44, 26, 0))), (.32, dict(rf=(-.155, 0, -1.005, 44, 8, 0))), (.42, dict(rf='.')), (.09, dict(lf=(.105, 0, .19, -4, 0, 0))), (.17, dict(lf=(.105, .0, .19, -4, -26, 0))), (.24, dict(lf=(.105, .075, -.15, -4, -12, 0))), (.335, dict(lf=(.105, 0, -.61, -4, 6, 0))), (.42, dict(lf='.')),
        (.14, dict(lh=(.110, .010, .40), rh=(-.110, .010, .33), lhf=(-.10, .75, .65), rhf=(.10, .75, .65))), (.24, dict(lh='=', rh='=')), (.38, dict(lh='.', rh='.', lhf='.', rhf='.'))])
@clip
def counter_r():
    """the left hand knocks a punch aside, then the right answers"""
    return act('counter_r', .84, GUARD,
        (.11, dict(pel=(-.045, -.105, -.030), pelr=(5, -40, 6))), (.13, dict(chest=(11, -8, 7), head=(8, 0, 7), lh=(.040, .075, .430), lhf=(-.45, .80, .35), lhp=(-.70, -.10, .70), lhe=(.80, -.60, .10))), (.19, dict(lh=(-.120, .020, .385), lhf=(-.75, .60, .20), lhp=(-.50, -.40, .75), pel=(-.050, -.110, -.035), pelr=(6, -44, 6), chest=(12, -11, 7))), (.20, dict(rh=(-.130, .000, .170), rhf=(.16, .75, .65))),
        (.30, dict(pel=(.035, -.105, .085), pelr=(10, 14, -2))), (.335, dict(chest=(13, 27, -6), shr=(8, 18), head=(9, 4, -6), rh=(.015, .085, .640), rhf=(.03, .02, 1), rhp=(.22, -1, .02), rhe=(-.82, -.56, .05))), (.38, dict(pel=(.040, -.107, .100), pelr=(10, 19, -2), chest=(14, 31, -7), shr=(8, 19), rh=(.025, .070, .640), rhf=(.05, -.02, 1), rhp=(.28, -1, .0), rhe=(-.82, -.56, .05))),
        (.33, dict(lh=(.100, .045, .170), lhf=(-.30, .90, .30), lhp=(-.75, -.1, -.65), lhe='.')), (.48, dict(lh='=', lhf='=', lhp='=')), (.64, dict(lh='.', lhf='.', lhp='.')),
        (.48, dict(rh=(-.045, .015, .43), rhf=(.10, .45, .9), rhp=(.65, -.70, -.2), rhe=(-.60, -.80, 0))), (.58, dict(rh=(-.100, .010, .25), rhf='.', rhp='.', rhe='.', shr='.')), (.54, dict(pelr=(6, -14, 0), chest=(11, 10, -1), head=(8, 1, 0), pel=(.010, -.088, .020))), (.72, dict(pelr='.', chest='.', head='.', pel='.', rh='.')),
        (.14, dict(rf=(-.155, 0, -.205, 50, 0, 0))), (.32, dict(rf=(-.155, 0, -.205, 2, 40, 0))), (.41, dict(rf=(-.155, 0, -.205, -2, 42, 0))), (.58, dict(rf=(-.155, 0, -.205, 32, 20, 0))), (.70, dict(rf='.')), (.14, dict(lf=(.105, 0, .19, -8, 6, 0))), (.31, dict(lf=(.105, 0, .19, 4, 0, 0))), (.46, dict(lf='=')), (.64, dict(lf='.')), hit=[.28, .39], part='handR', cancel=.54)
def _roll(name, T, k, base, first, path, start=None, **meta):
    """forward roll: hands down, over the rounded back, up on the right foot; `k` = time of the moment the back touches the ground"""
    Z = path[-1][2]; G = base; L, R = in_chest(G, 'lh'), in_chest(G, 'rh'); s = lambda t: k + (t - .30) * (T - k) / .60
    b = {q: v for q, v in G.items() if q[:2] not in ('lh', 'rh') and q not in ('frame', 'headref', 'head')}; b.update(headref=0.0, head=(4, 25, 0)); st = dict(start or {})
    c = act(name, T, b, *first, *[(s(t), d) for t, d in [
        (.30, dict(pel=(0, -.300, Z * .345), pelr=(132, -10, 0), chest=(36, 0, 0), head=(46, 0, 0))), (.42, dict(pel=(0, -.560, Z * .52), pelr=(208, 0, 0), chest=(42, 0, 0), head=(46, 0, 0))), (.52, dict(pel=(0, -.760, Z * .645), pelr=(266, 0, 0), chest=(40, 0, 0), head=(40, 0, 0))),
        (.61, dict(pel=(0, -.700, Z * .755), pelr=(312, -4, 0), chest=(38, 0, 0), head=(22, 0, 0))), (.71, dict(pel=(.0, -.470, Z * .885), pelr=(352, -14, 0), chest=(30, 2, 0), head=(-14, 10, 0))), (.81, dict(pel=(0, -.200, Z * .965), pelr=(368, -24, 0), chest=(18, 4, 0), head=(-4, 20, 0))),
        (.52, dict(rfm=1.0, lfm=1.0, rf=(-.150, .05, Z - .205, 40, -20, 0), lf=(.110, .12, Z + .06, 0, -20, 0))), (.60, dict(rfm=0.0, rf=(-.155, 0, Z - .205, 44, -8, 0))), (.66, dict(lfm=0.0, rf=(-.155, 0, Z - .205, 44, 0, 0))), (.70, dict(lf=(.105, .05, Z + .13, -2, -12, 0))), (.77, dict(lf=(.105, 0, Z + .19, -4, 0, 0)))]],
        end=dict(pelr=(364, G['pelr'][1], G['pelr'][2])), start=st, path=path, **meta)
    tk = s(.28); c.k('lf2', (.115, -.365, .335, 4, 24)); c.k('rf2', (-.115, -.375, .310, 6, 24))
    c.ch['rfm'] = [(t, [v]) for t, v in ((0., 0.), (tk - .13 * k / .3, 0.), (tk, 1.), (s(.52), 1.), (s(.60), 0.), (T, 0.))]; c.ch['lfm'] = [(t, [v]) for t, v in ((0., 0.), (tk - .15 * k / .3, 0.), (tk - .02, 1.), (s(.55), 1.), (s(.67), 0.), (T, 0.))]
    for h, sg, g in (('lh', 1, L), ('rh', -1, R)):
        c.frame[h] = 'world'; c.frame[h + '2'] = 'chest'; c.k(h, (sg * .185, .040, Z * .315)); c.k(h + 'f', (-sg * .35, -.05, 1)); c.k(h + 'p', (0, -1, -.03)); c.k(h + 'e', (0, G[h + 'e']), (k * .8, (sg * .85, .30, -.45)), (s(.45), (sg * .7, -.5, -.3)), (s(.70), (sg * .7, -.6, -.3)), (T, G[h + 'e']))
        # carried by the chest: guard, beside the ears while the body passes over the planted hands, in front of the face, around the shins, guard again
        ear = (sg * .22, .250, .060), (0, .56, -.83), (0, .83, .56); face = (sg * .24, .140, .330), (-sg * .10, .90, .42), (-sg * .45, -.30, .85); tu = (sg * .19, -.250, .345), (-sg * .30, -.35, .88), (-sg * .75, -.60, -.05)
        for e, q, i in (('2', 'pos', 0), ('2f', 'f', 1), ('2p', 'p', 2)): c.k(h + e, (0., g[i] if not start else start[h + e]), (k * .60, ear[i]), (k * .86, ear[i]), (s(.375), face[i]), (s(.47), tu[i]), (s(.62), tu[i]), (s(.84), g[i]), (T, g[i]))
        step(h + 'm', c, (0, 1), (k * .15, 1), (k * .55, 0), (k * .76, 0), (k * .98, 1), (T, 1))
    c.hand_floor = False; g0 = on_ground([(0, 0), (k * .97, 0), (s(.34), 1), (s(.55), 1), (s(.68), 0), (T, 0)], .010, 1.4, TRUNK); c.ground = g0; return c
@clip
def roll():
    """forward roll from the fighting stance"""
    return _roll('roll', .92, .28, GUARD, [(.10, dict(pel=(0, -.390, .15), pelr=(40, -20, 0), chest=(34, 0, 0), head=(6, 10, 0))), (.20, dict(pel=(0, -.390, .40), pelr=(84, -14, 0), chest=(38, 0, 0), head=(40, 0, 0))),
        (.10, dict(lf=(.105, 0, .19, 0, 10, 0), rf=(-.155, 0, -.205, 30, 40, 0))), (.15, dict(lf=(.105, .015, .19, 2, 28, 0))), (.17, dict(rf=(-.150, .12, -.12, 20, 60, 0))), (.195, dict(lf=(.105, .105, .195, 2, 48, 0))), (.24, dict(lf=(.105, .17, .22, 2, 60, 0)))], [[0, 0, 0], [.06, 0, .05], [.16, 0, .36], [.28, 0, .72], [.50, 0, 1.28], [.62, 0, 1.58], [.74, 0, 1.84], [.84, 0, 1.96], [.92, 0, 2.0]])

# ================================================================ something in the right hand (bottle, stick, pan ...).  rh = centre of the grip, rha = where the free end points, both in the `up` frame
def stick(c, length=.60, below=.10): return prop(c, 'stick', 'handR', length=length, below=below)
ONE = dict(frame={'lh': 'up', 'rh': 'up'}, grip={'rh'}, pel=(0, -.065, -.015), pelr=(4, -28, 0), chest=(9, 2, 0), headref=1.0, head=(5, 0, 0), shl=(2, 4), shr=(3, 0), rhauto=1.0,
           lh=(.120, -.030, .365), lhf=(-.15, .60, .78), lhp=(-.65, -.45, -.10), lhe=(.45, -.88, .10), rh=(-.255, -.015, .150), rha=(-.18, .95, -.22), rhp=(.75, 0, .65), rhe=(-.45, -.85, -.27), rhs=50.0, lhs=35.0,
           lf=(.110, 0, .18, 0, 0, 0), rf=(-.155, 0, -.20, 44, 10, 0), lfk=0.0, rfk=0.0)
@clip
def hold_1h():
    T = 2.4; c = act('hold_1h', T, ONE, loop=True, fps=20); breathe(c, 1, 1.1); c.osc('pel', (.014, 0, .016), 1, .0); c.osc('pel', (0, .009, 0), 2, .25); c.osc('pelr', (0, 2.5, .8), 1, .10); c.osc('chest', (0, 2.5, -1.0), 1, .3); c.osc('head', (0, 2.5, 1.5), 1, .2)
    c.osc('rha', (.10, 0, .16), 1, .1); c.osc('rha', (0, 0, .08), 3, .4); c.osc('rh', (.006, .012, .012), 1, .35); c.osc('lh', (.012, .012, .010), 1, .6); c.osc('lh', (.004, .008, .004), 2, .2); return stick(c)
LEFT_UP = dict(lh=(.110, .040, .190), lhf=(-.30, .90, .30), lhp=(-.75, -.1, -.65))
END_1 = dict(rh=(.235, -.060, .270), rha=(.30, .66, -.69), rhe=(-.45, -.80, .40), pel=(.034, -.095, .070), pelr=(8, 23, -1), chest=(13, 36, -7), shr=(6, 16), head=(6, 5, -3), rf=(-.155, 0, -.20, 0, 40, 0), lf=(.110, 0, .235, 6, 0, 0), **LEFT_UP)
@clip
def swing_1():
    """from the right outside to the inside, about shoulder height; ends beside the left hip"""
    return stick(act('swing_1', .66, ONE,
        (.11, dict(pel=(-.035, -.080, -.050), pelr=(5, -46, 2))), (.13, dict(chest=(8, -18, 4), rh=(-.350, .110, -.060), rha=(-.35, .80, -.55), rhe=(-.85, -.45, -.45), head=(6, 2, 0))),
        (.205, dict(pel=(.020, -.090, .050), pelr=(7, 6, -1))), (.205, dict(rh=(-.360, .085, .270), rha=(-.84, .52, -.15), rhe=(-.80, -.60, -.10))), (.24, dict(chest=(11, 22, -5), shr=(7, 16), head=(6, 5, -3))),
        (.255, dict(rh=(-.110, .055, .540), rha=(-.30, .52, .80), rhe=(-.70, -.72, .0))), (.31, dict(rh=(.170, -.030, .430), rha=(.62, .64, .45), rhe=(-.60, -.75, .15), pel=(.034, -.095, .075), pelr=(8, 20, -1), chest=(13, 33, -7), shr=(6, 18))), (.385, {k: END_1[k] for k in ('rh', 'rha', 'rhe', 'pelr', 'chest')}),
        (.14, dict(lh=(.130, -.010, .330))), (.27, LEFT_UP), (.40, dict(lh='=', lhf='=', lhp='=')), (.56, dict(lh='.', lhf='.', lhp='.')),
        (.50, dict(rh=(-.030, -.120, .360), rha=(.25, .88, .35), rhe=(-.60, -.75, .10), pelr=(6, -6, 0), chest=(11, 14, -2), pel=(.01, -.08, .02), shr='.', head=(5, 2, -1))), (.60, dict(pelr=(4, -26, 0), chest=(9, 3, 0), rhe='.')),
        (.12, dict(rf=(-.155, 0, -.20, 48, 2, 0))), (.25, dict(rf=(-.155, 0, -.20, 4, 36, 0))), (.38, dict(rf=(-.155, 0, -.20, 0, 40, 0))), (.56, dict(rf='.')), (.08, dict(lf=(.110, .015, .20, 2, 4, 0))), (.16, dict(lf=(.110, 0, .235, 6, 0, 0))), (.42, dict(lf='=')), (.52, dict(lf=(.110, .015, .20, 2, 5, 0))), (.59, dict(lf='.')), world='r', hit=[.18, .32], part='handR', cancel=.38))
@clip
def swing_2():
    """back again with the back of the hand, from the inside to the right; starts where swing_1 can be interrupted"""
    return stick(act('swing_2', .60, ONE,
        (.07, dict(pel=(.030, -.105, .030), pelr=(8, 28, 1), chest=(14, 38, -4), rh=(.250, -.030, .230), rha=(.26, .66, -.71), rhe=(-.45, -.75, .50))),
        (.15, dict(pel=(-.010, -.095, .050), pelr=(6, -8, 1))), (.155, dict(rh=(.155, -.010, .430), rha=(.78, .60, .15), rhe=(-.50, -.75, .45))), (.19, dict(chest=(9, 2, 3), shr=(8, 8), head=(6, 1, 2))),
        (.205, dict(rh=(-.100, .030, .560), rha=(.30, .50, .82), rhe=(-.60, -.80, .10))), (.265, dict(rh=(-.390, .030, .410), rha=(-.72, .45, .53), rhe=(-.65, -.75, -.15), pel=(-.030, -.090, .035), pelr=(5, -34, 2), chest=(6, -20, 6))), (.34, dict(rh=(-.470, -.010, .140), rha=(-.80, .45, -.40), rhe=(-.70, -.65, -.35), pelr=(5, -42, 2), chest=(6, -24, 6))),
        (.08, dict(lh=(.105, .030, .20))), (.22, dict(lh=(.170, -.060, .300), lhf=(-.05, .50, .85), lhp=(-.70, -.60, .0))), (.34, dict(lh=(.240, -.090, .230), lhf=(.10, .35, .93), lhp=(-.70, -.70, .0))), (.50, dict(lh='.', lhf='.', lhp='.')),
        (.46, dict(rh=(-.330, -.030, .130), rha=(-.35, .90, -.30), rhe=(-.70, -.70, -.30), pel=(-.008, -.072, .0), pelr=(4, -32, 0), chest=(9, -4, 1), shr='.', head='.')), (.55, dict(pelr='.', chest='.', rhe='.')),
        (.08, dict(rf=(-.155, 0, -.20, 2, 38, 0))), (.21, dict(rf=(-.155, 0, -.20, 40, 14, 0))), (.32, dict(rf=(-.155, 0, -.20, 50, 0, 0))), (.50, dict(rf='.')), (.20, dict(lf=(.110, 0, .235, 0, 0, 0))), (.36, dict(lf=(.110, 0, .235, -8, 0, 0))), (.45, dict(lf=(.110, .015, .205, -4, 5, 0))), (.53, dict(lf='.')), world='r', start=END_1, hit=[.12, .28], part='handR', cancel=.38))
@clip
def swing_down():
    """overhead, straight down on the head or the shoulder"""
    return stick(act('swing_down', .78, ONE,
        (.15, dict(pel=(-.010, -.035, -.045), pelr=(-4, -38, 0))), (.18, dict(chest=(-9, -8, 2), rh=(-.190, .345, -.020), rha=(.10, .10, -1), rhe=(-.75, .20, .10), shr=(14, 0), head=(2, 2, 0))),
        (.26, dict(pel=(.015, -.090, .080), pelr=(11, -4, 0))), (.265, dict(rh=(-.150, .360, .270), rha=(.06, .85, -.52), rhe=(-.80, .0, .35))), (.31, dict(chest=(24, 10, -3), shr=(6, 14), head=(4, 2, 0))),
        (.32, dict(rh=(-.050, .110, .560), rha=(.02, .62, .78), rhe=(-.60, -.80, .10))), (.39, dict(rh=(.020, -.260, .480), rha=(.08, -.18, 1), rhe=(-.50, -.80, -.20), pel=(.020, -.150, .110), pelr=(17, 0, 0), chest=(31, 14, -4), head=(-2, 2, 0))), (.46, dict(rh=(.060, -.370, .330), rha=(.16, -.55, .80), rhe=(-.50, -.70, -.45), pel=(.020, -.158, .110), pelr=(18, 1, 0), chest=(32, 15, -4))),
        (.16, dict(lh=(.110, .060, .400), lhf=(-.05, .70, .72))), (.32, dict(lh=(.210, -.170, .180), lhf=(.0, .10, 1), lhp=(-.80, -.55, 0))), (.46, dict(lh='=', lhf='=', lhp='=')), (.66, dict(lh='.', lhf='.', lhp='.')),
        (.58, dict(rh=(-.130, -.200, .290), rha=(-.05, .80, .55), rhe=(-.65, -.75, -.15), pel=(.005, -.100, .040), pelr=(9, -16, 0), chest=(16, 6, -1), shr='.', head=(4, 1, 0))), (.70, dict(rhe='.', pelr='.', chest='.', head='.')),
        (.08, dict(lf=(.110, 0, .18, 0, 12, 0))), (.17, dict(lf=(.110, .045, .22, 0, -6, 0))), (.25, dict(lf=(.110, 0, .30, 4, 0, 0))), (.52, dict(lf='=')), (.62, dict(lf=(.110, .02, .23, 2, 8, 0))), (.70, dict(lf='.')), (.17, dict(rf=(-.155, 0, -.20, 46, 0, 0))), (.32, dict(rf=(-.155, 0, -.20, 16, 36, 0))), (.48, dict(rf=(-.155, 0, -.20, 14, 38, 0))), (.66, dict(rf='.')), world='r', hit=[.25, .39], part='handR', cancel=.54))
@clip
def stab():
    """short thrust from the hip"""
    return stick(act('stab', .54, ONE,
        (.09, dict(pel=(-.015, -.085, -.045), pelr=(4, -42, 1), chest=(10, -10, 2), rh=(-.285, -.250, .010), rha=(-.05, .42, .90), rhe=(-.55, -.30, -.90), head=(5, 1, 0))),
        (.165, dict(pel=(.020, -.095, .080), pelr=(8, 4, -1))), (.19, dict(chest=(12, 22, -4), shr=(2, 20), rh=(-.030, -.120, .575), rha=(.05, .40, .92), rhe=(-.75, -.60, -.15), head=(6, 3, -2))), (.235, dict(rh=(-.025, -.120, .575), rha=(.05, .38, .93), pel=(.022, -.096, .085), pelr=(8, 7, -1), chest=(12, 24, -4), shr=(2, 20))),
        (.10, dict(lh=(.110, .010, .330))), (.19, dict(lh=(.130, .030, .190), lhf=(-.30, .85, .40), lhp=(-.75, -.2, -.6))), (.28, dict(lh='=', lhf='=', lhp='=')), (.44, dict(lh='.', lhf='.', lhp='.')),
        (.33, dict(rh=(-.200, -.160, .250), rha=(-.10, .70, .55), rhe=(-.60, -.60, -.50), shr='.')), (.38, dict(pel=(.0, -.075, .010), pelr=(5, -20, 0), chest=(10, 4, 0), head=(5, 0, 0))), (.46, dict(pelr='.', chest='.', rhe='.')),
        (.05, dict(lf=(.110, 0, .18, 0, 10, 0))), (.10, dict(lf=(.110, .025, .25, 0, -4, 0))), (.15, dict(lf=(.110, 0, .29, 2, 0, 0))), (.29, dict(lf='=')), (.37, dict(lf=(.110, .02, .23, 0, 8, 0))), (.44, dict(lf='.')), (.18, dict(rf=(-.155, 0, -.20, 14, 34, 0))), (.27, dict(rf='=')), (.42, dict(rf='.')), hit=[.13, .24], part='handR', cancel=.32))
@clip
def swing_heavy():
    """long wind-up, a step, the whole weight in a falling blow from the right shoulder to the left knee"""
    return stick(act('swing_heavy', 1.16, ONE,
        (.20, dict(pel=(-.055, -.095, -.090), pelr=(4, -54, 4))), (.30, dict(pel=(-.065, -.090, -.110), pelr=(2, -64, 5))), (.30, dict(chest=(-2, -28, 8), rh=(-.300, .285, -.200), rha=(.25, .30, -.90), rhe=(-.90, .10, -.30), shr=(12, -4), head=(4, 4, 2))), (.38, dict(rh=(-.310, .300, -.215), rha=(.30, .20, -.92), chest=(-3, -30, 8))),
        (.47, dict(pel=(.020, -.105, .110), pelr=(9, 2, -1))), (.475, dict(rh=(-.340, .270, .150), rha=(-.45, .82, -.30), rhe=(-.75, -.60, .05))), (.53, dict(chest=(18, 26, -6), shr=(8, 18), head=(6, 5, -3))),
        (.535, dict(rh=(-.120, .100, .530), rha=(-.15, .74, .66), rhe=(-.55, -.82, .10))), (.60, dict(rh=(.170, -.210, .430), rha=(.82, .20, .50), rhe=(-.55, -.80, .10), pel=(.050, -.180, .160), pelr=(17, 24, -2), chest=(30, 40, -8))), (.70, dict(rh=(.280, -.360, .170), rha=(.92, .12, -.34), rhe=(-.50, -.80, .20), pel=(.055, -.200, .170), pelr=(19, 30, -2), chest=(33, 44, -8), head=(0, 6, -4))),
        (.30, dict(lh=(.090, .070, .430), lhf=(-.10, .60, .80))), (.54, dict(lh=(.250, -.130, .130), lhf=(.05, -.10, 1), lhp=(-.85, -.50, 0))), (.72, dict(lh=(.290, -.230, .060), lhf=(.10, -.30, .95), lhp=(-.90, -.40, 0))), (.98, dict(lh='.', lhf='.', lhp='.')),
        (.86, dict(rh=(-.020, -.280, .330), rha=(.10, .70, .60), rhe=(-.65, -.75, -.05), pel=(.030, -.140, .110), pelr=(12, 6, 0), chest=(20, 18, -3), shr='.', head=(2, 3, -1))), (1.04, dict(rhe='.', pelr=(5, -24, 0), chest=(10, 3, 0), head='.', pel=(.003, -.070, .0))),
        (.20, dict(lf=(.110, 0, .18, 0, 20, 0))), (.31, dict(lf=(.110, .070, .20, 0, 6, 0))), (.41, dict(lf=(.115, .035, .38, 2, -10, 0))), (.46, dict(lf=(.115, 0, .41, 6, 0, 0))), (.84, dict(lf='=')), (.95, dict(lf=(.110, .035, .28, 2, 10, 0))), (1.05, dict(lf='.')), (.24, dict(rf=(-.155, 0, -.20, 56, 0, 0))), (.38, dict(rf='=')), (.54, dict(rf=(-.155, 0, -.20, 6, 42, 0))), (.74, dict(rf=(-.155, 0, -.20, 0, 48, 0))), (.98, dict(rf='.')), world='r', hit=[.46, .61], part='handR', cancel=.82))

# ================================================================ something long in both hands (bat, chair, sign pole): right hand above, left hand `gap` below it on the same shaft
def two(c, gap=.145, length=.62, below=.24, kind='bat'):
    ax = lambda t: unit(c.get('rha', t)); c.frame['lh'] = c.frame['rh']; c.grip |= {'lh', 'rh'}; c.k('lh', (0., 0, 0)); c.add('lh', lambda t: c.get('rh', t) - gap * ax(t)); c.k('lha', (0., 0, 0)); c.add('lha', ax); c.k('lhauto', 1.0)
    c.meta['grip2'] = gap; return prop(c, kind, 'handR', length=length, below=below)
TWO = dict(frame={'rh': 'up'}, grip={'rh'}, pel=(0, -.075, -.02), pelr=(4, -30, 0), chest=(8, -2, 0), headref=1.0, head=(5, 0, 0), shl=(2, 10), shr=(3, 0), rhauto=1.0, rhs=45.0, lhs=45.0,
           rh=(-.170, -.055, .225), rha=(-.22, .93, -.30), rhp=(.75, 0, .65), rhe=(-.62, -.72, -.30), lhp=(-.75, 0, .65), lhe=(.40, -.90, .15),
           lf=(.115, 0, .19, 2, 0, 0), rf=(-.165, 0, -.21, 48, 8, 0), lfk=0.0, rfk=0.0)
@clip
def hold_2h():
    T = 2.6; c = act('hold_2h', T, TWO, loop=True, fps=20); breathe(c, 1, 1.0); c.osc('pel', (.016, 0, .018), 1, .0); c.osc('pel', (0, .008, 0), 2, .25); c.osc('pelr', (0, 2.5, .8), 1, .10); c.osc('chest', (0, 2.5, -1.0), 1, .3); c.osc('head', (0, 2.5, 1.0), 1, .2)
    c.osc('rha', (.07, 0, .10), 1, .1); c.osc('rha', (.04, 0, .05), 2, .4); c.osc('rh', (.006, .012, .008), 1, .3); return two(c)
WRAP = dict(rh=(.195, .035, .245), rha=(.34, .62, -.70), rhe=(-.55, -.60, .55), lhe=(.80, -.55, .10), pel=(.050, -.110, .090), pelr=(8, 34, -2), chest=(12, 40, -8), shr=(6, 20), shl=(4, 0), head=(5, 6, -3), lf=(.115, 0, .27, 14, 0, 0), rf=(-.165, 0, -.21, -4, 46, 0))
@clip
def swing2_1():
    """full swing from the right shoulder to the left: weight back, step, hips, shoulders, hands; the bat ends over the left shoulder"""
    return two(act('swing2_1', .86, TWO,
        (.15, dict(pel=(-.050, -.095, -.075), pelr=(4, -48, 3))), (.18, dict(chest=(7, -26, 5), rh=(-.260, .050, .060), rha=(-.10, .80, -.60), rhe=(-.85, -.35, -.40), lhe=(.55, -.80, .25), head=(5, 2, 0))),
        (.265, dict(pel=(.010, -.105, .040), pelr=(7, -2, 0))), (.275, dict(rh=(-.265, -.015, .270), rha=(-.72, .52, -.46), rhe=(-.75, -.65, -.15), lhe=(.45, -.85, .30))), (.31, dict(chest=(11, 18, -4), shr=(4, 16), head=(5, 6, -2))),
        (.325, dict(rh=(-.110, -.030, .445), rha=(-.62, .42, .66), rhe=(-.70, -.70, .0), lhe=(.55, -.80, .15))), (.375, dict(rh=(.080, .000, .440), rha=(.55, .46, .70), rhe=(-.70, -.70, .20), lhe=(.70, -.70, .0), pel=(.040, -.110, .085), pelr=(8, 26, -2), chest=(12, 34, -7), shr=(5, 20), shl=(4, 2))), (.47, {k: WRAP[k] for k in ('rh', 'rha', 'rhe', 'lhe', 'pel', 'pelr', 'chest')}),
        (.68, dict(rh=(.010, -.110, .330), rha=(.10, .95, .10), rhe=(-.62, -.76, .10), lhe=(.55, -.82, .10), pel=(.012, -.085, .025), pelr=(6, -6, 0), chest=(10, 12, -2), shr='.', shl='.', head=(5, 2, -1))), (.79, dict(pelr=(4, -27, 0), chest=(8, 0, 0), rhe='.', lhe='.')),
        (.13, dict(lf=(.115, 0, .19, 2, 14, 0))), (.20, dict(lf=(.115, .045, .22, 4, -6, 0))), (.27, dict(lf=(.115, 0, .27, 10, 0, 0))), (.44, dict(lf=(.115, 0, .27, 14, 0, 0))), (.58, dict(lf='=')), (.67, dict(lf=(.115, .025, .23, 6, 8, 0))), (.75, dict(lf='.')),
        (.16, dict(rf=(-.165, 0, -.21, 54, 0, 0))), (.32, dict(rf=(-.165, 0, -.21, 6, 38, 0))), (.45, dict(rf=(-.165, 0, -.21, -4, 46, 0))), (.72, dict(rf='.')), world='rl', hit=[.27, .41], part='both', cancel=.50))
@clip
def swing2_2():
    """back again from over the left shoulder; starts where swing2_1 can be interrupted"""
    return two(act('swing2_2', .74, TWO,
        (.08, dict(rh=(.215, .050, .205), rha=(.26, .66, -.72), pel=(.052, -.120, .070), pelr=(8, 38, 1), chest=(12, 44, -4))),
        (.165, dict(pel=(.0, -.110, .070), pelr=(7, 4, 1))), (.175, dict(rh=(.160, -.010, .400), rha=(.80, .50, .10), rhe=(-.60, -.65, .45), lhe=(.75, -.65, .10))), (.215, dict(chest=(10, 4, 3), shl=(6, 16), shr=(4, 8), head=(5, 1, 2))),
        (.23, dict(rh=(-.010, .000, .490), rha=(.24, .42, .86), rhe=(-.65, -.75, .15), lhe=(.65, -.75, .15))), (.285, dict(rh=(-.230, .000, .400), rha=(-.76, .46, .48), rhe=(-.75, -.65, -.10), lhe=(.45, -.85, .25), pel=(-.035, -.105, .040), pelr=(6, -34, 2), chest=(7, -22, 6))), (.37, dict(rh=(-.330, .050, .150), rha=(-.50, .60, -.62), rhe=(-.85, -.45, -.35), lhe=(.45, -.80, .35), pelr=(5, -46, 3), chest=(6, -30, 6), shl=(8, 16))),
        (.54, dict(rh=(-.235, -.030, .190), rha=(-.28, .90, -.34), rhe=(-.70, -.65, -.32), lhe=(.42, -.88, .20), pel=(-.012, -.082, -.012), pelr=(4, -34, 1), chest=(8, -8, 1), shr='.', head='.')), (.66, dict(rhe='.', lhe='.', pelr='.', chest='.')),
        (.08, dict(rf=(-.165, 0, -.21, -2, 44, 0))), (.23, dict(rf=(-.165, 0, -.21, 42, 14, 0))), (.36, dict(rf=(-.165, 0, -.21, 54, 0, 0))), (.60, dict(rf='.')), (.22, dict(lf=(.115, 0, .27, 2, 0, 0))), (.40, dict(lf=(.115, 0, .27, -8, 0, 0))), (.50, dict(lf=(.115, .025, .23, -4, 6, 0))), (.59, dict(lf='.')), world='rl', start=WRAP, hit=[.13, .30], part='both', cancel=.44))
@clip
def swing2_down():
    """both hands over the head, then straight down"""
    return two(act('swing2_down', .96, TWO,
        (.20, dict(pel=(-.010, -.020, -.050), pelr=(-8, -22, 0))), (.24, dict(chest=(-12, 6, 0), rh=(-.040, .400, -.030), rha=(.04, -.10, -1), rhe=(-.90, .10, .35), lhe=(.90, .10, .35), shr=(16, 4), shl=(16, 4), head=(0, 0, 0))), (.28, dict(rh=(-.040, .400, -.045), rha=(.04, -.22, -1))),
        (.36, dict(pel=(.010, -.095, .095), pelr=(10, -6, 0))), (.365, dict(rh=(-.030, .385, .230), rha=(.02, .82, -.57), rhe=(-.85, -.20, .30), lhe=(.85, -.20, .30))), (.41, dict(chest=(24, 6, 0), shr=(6, 14), shl=(6, 14), head=(6, 0, 0))),
        (.42, dict(rh=(-.010, .130, .500), rha=(.0, .68, .73), rhe=(-.75, -.65, .10), lhe=(.75, -.65, .10))), (.49, dict(rh=(.0, -.230, .490), rha=(.0, .02, 1), rhe=(-.70, -.70, -.10), lhe=(.70, -.70, -.10), pel=(.012, -.190, .130), pelr=(20, -2, 0), chest=(33, 4, 0), head=(-2, 0, 0))), (.56, dict(rh=(.0, -.330, .400), rha=(.0, -.22, .97), pel=(.012, -.205, .130), pelr=(21, -2, 0), chest=(34, 4, 0))),
        (.76, dict(rh=(-.085, -.170, .300), rha=(-.08, .86, .40), rhe=(-.62, -.74, -.20), lhe=(.50, -.85, .0), pel=(.006, -.110, .045), pelr=(10, -18, 0), chest=(16, 2, 0), shr='.', shl='.', head=(4, 0, 0))), (.88, dict(rhe='.', lhe='.', pelr='.', chest='.', head='.')),
        (.14, dict(lf=(.115, 0, .19, 2, 14, 0))), (.24, dict(lf=(.115, .055, .22, 4, -6, 0))), (.35, dict(lf=(.115, 0, .32, 6, 0, 0))), (.66, dict(lf='=')), (.77, dict(lf=(.115, .025, .25, 4, 8, 0))), (.85, dict(lf='.')), (.22, dict(rf=(-.165, 0, -.21, 50, 0, 0))), (.42, dict(rf=(-.165, 0, -.21, 20, 36, 0))), (.60, dict(rf='=')), (.82, dict(rf='.')), world='rl', hit=[.35, .50], part='both', cancel=.66))
@clip
def swing2_heavy():
    """winds up far, steps in and swings through with the whole body; needs a moment to stand again"""
    F = dict(rh=(.255, -.090, .170), rha=(.50, .50, -.71), rhe=(-.50, -.65, .60), lhe=(.80, -.55, -.10))
    return two(act('swing2_heavy', 1.30, TWO,
        (.22, dict(pel=(-.060, -.105, -.100), pelr=(4, -58, 4))), (.36, dict(pel=(-.070, -.100, -.125), pelr=(3, -72, 5))), (.36, dict(chest=(4, -38, 8), rh=(-.275, .130, -.110), rha=(.12, .62, -.78), rhe=(-.90, -.15, -.40), lhe=(.45, -.70, .55), head=(5, 6, 2))), (.43, dict(chest=(3, -40, 8), rh=(-.280, .135, -.120), rha=(.16, .56, -.82))),
        (.53, dict(pel=(.010, -.120, .100), pelr=(9, 0, 0))), (.535, dict(rh=(-.290, .030, .200), rha=(-.62, .60, -.50), rhe=(-.80, -.55, -.10), lhe=(.45, -.85, .30))), (.58, dict(chest=(15, 22, -5), shr=(5, 16), head=(6, 6, -3))),
        (.59, dict(rh=(-.120, -.020, .450), rha=(-.58, .44, .68), rhe=(-.70, -.70, .0), lhe=(.55, -.80, .15))), (.645, dict(rh=(.095, -.050, .440), rha=(.58, .34, .74), rhe=(-.68, -.70, .25), lhe=(.70, -.70, .0), pel=(.050, -.150, .165), pelr=(13, 34, -3), chest=(19, 44, -9), shr=(5, 20), shl=(4, 2))), (.74, F), (.78, dict(pel=(.075, -.185, .180), pelr=(16, 48, -4), chest=(23, 54, -11), head=(4, 14, -5))), (.86, dict(pel=(.078, -.190, .180), pelr=(16, 49, -4), chest=(23, 55, -11), **F)),
        (1.08, dict(rh=(.030, -.170, .310), rha=(.15, .90, .15), rhe=(-.62, -.76, .10), lhe=(.55, -.82, .10), pel=(.030, -.125, .080), pelr=(9, 6, -1), chest=(13, 20, -3), shr='.', shl='.', head=(5, 5, -1))), (1.21, dict(pelr=(5, -25, 0), chest=(9, 1, 0), rhe='.', lhe='.', head='.', pel=(.004, -.082, -.004))),
        (.20, dict(lf=(.115, 0, .19, 2, 18, 0))), (.34, dict(lf=(.115, .080, .17, 2, 10, 0))), (.46, dict(lf=(.120, .040, .38, 6, -10, 0))), (.52, dict(lf=(.120, 0, .42, 14, 0, 0))), (.70, dict(lf=(.120, 0, .42, 24, 0, 0))), (.94, dict(lf='=')), (1.05, dict(lf=(.115, .035, .30, 10, 10, 0))), (1.16, dict(lf='.')),
        (.26, dict(rf=(-.165, 0, -.21, 62, 0, 0))), (.45, dict(rf='=')), (.60, dict(rf=(-.165, 0, -.21, 0, 44, 0))), (.80, dict(rf=(-.165, 0, -.21, -14, 52, 0))), (.92, dict(rf='=')), (1.12, dict(rf='.')), world='rl', hit=[.52, .68], part='both', cancel=.94))

# ================================================================ walking while the chest looks forward (the left foot lands at a quarter of the loop, the right foot at three quarters)
def moving(name, src, speed, turn=0.0, **g):
    c = Clip(name, 1.0, 30, True); c.gait = dict(src=src, turn=turn, speed=speed, **g); c.meta.update(dir=round(turn), strike=[.25, .75], hipYaw=round(.42 * (turn - 180 * np.sign(turn) if g.get('back') else turn), 1)); return c
@clip
def strafe_l(): return moving('strafe_l', 'walk_fast_01', 1.5, 90, swing=.45)
@clip
def strafe_r(): return moving('strafe_r', 'walk_fast_01', 1.5, -90, swing=.45)
@clip
def walk_back(): return moving('walk_back', 'walk_fast_01', 1.5, 180, back=True, swing=.6, lean=3)
