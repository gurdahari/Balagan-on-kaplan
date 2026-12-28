"""Step 2d: the fighting system (fists, things as weapons, guns), moving while facing forward, being hit, giving up, helping.

Hand-keyed with the kit in pose.py; same conventions: metres / degrees for the reference man, +X own left, +Y up, +Z forward.
A motion is written as a list of (time, {channel: value}) on top of a stance: every channel starts and ends at its stance value,
'=' repeats the previous key (a hold), '.' returns to the stance.  The parts of the body get their own times: hips first, then chest, shoulder, hand.

Extra facts stored with a clip
  hit     [t0, t1] seconds in which `part` is dangerous (throws: the moment of release twice)
  part    handR handL footR kneeR elbowR head both      cancel   from here on the next attack may start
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
    for t, d in keys:
        for k, v in d.items():
            l = ch.setdefault(k, [(0., a0[k])] if t > 1e-6 and not loop else [])
            l.append((float(t), l[-1][1] if isinstance(v, str) and v == '=' else a0[k] if isinstance(v, str) and v == '.' else v))
    for k in set(a0) | set(a1) | set(ch):
        l = ch.get(k, [(0., a0[k])])
        if not loop and l[-1][0] < T - 1e-6 and (len(l) > 1 or k in a1 and a1[k] != a0[k]): l.append((T, a1[k]))
        c.ch[k] = [(t, np.atleast_1d(np.asarray(v, float)) if not isinstance(v, str) else v) for t, v in l]
    return c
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
