"""Clips, part 5: people who are hit, stagger, crawl, give up, get help, land and turn.

One-shots start and end in the ordinary standing pose, the strongest picture comes 0.06-0.15 s after the blow (fade them in within 0.04 s).
Meta: path as in clips_fight; turn = [[t, degrees], ...] the game turns the person along this track (+ = to the own left), the clip itself stays in the person's own space;
to = clip that follows (its first picture is this one's last); mate = the clip of the other person of a pair, at = where that one stands: [x, z, degrees] seen from this one.
Same conventions as pose.py: +X own left, +Z forward, (pitch, yaw, roll) = (lean forward, turn left, tilt right).
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, pchip, TAU
from clips_author import clip, H, B, breathe, life, prop, step, rods, on_ground, walking, TRUNK, ARMS, LIE
from clips_fight import act, mir, moving, _roll, GUARD

E = dict(lhe=(.45, -.8, -.45), rhe=(-.45, -.8, -.45))
EASY = dict(frame={'lh': 'chest', 'rh': 'chest'}, pel=(0, 0, 0), pelr=(0, 0, 0), chest=(0, 0, 0), headref=1.0, head=(0, 0, 0), shl=(0, 0), shr=(0, 0), lh=H, lhf=H, lhp=H, rh=H, rhf=H, rhp=H, lf=H, rf=H, lfk=0.0, rfk=0.0, **E)
def steps(c, f, *S):
    """foot f starts where it stands in the idle pose; every step = (start, end, x, z measured from there, lift, extra toe-out)"""
    ks = [(0., np.zeros(6))]
    for t0, t1, x, z, *r in S:
        p = ks[-1][1]; n = np.array([x, 0, z, r[1] if len(r) > 1 else 0, 0, 0], float); m = (p + n) / 2; m[1] = r[0] if r else .06; d = n[2] - p[2]; m[4] = 16 if d > -.05 else 10
        ks += [(t0, p.copy()), (t0 + .5 * (t1 - t0), m), (t1 - .12 * (t1 - t0), n + [0, .006, 0, 0, -10 if d > .15 else 12 if d < -.15 else 0, 0]), (t1 + .02, n)]
    ts = np.array([k[0] for k in ks]); vs = np.array([k[1] for k in ks]); i = np.r_[True, np.diff(ts) > 1e-4]; c.k(f, H); c.add(f, lambda t: pchip(ts[i], vs[i], np.clip(t, ts[i][0], ts[i][-1]))); return c
def mirrored(name, f, **meta):
    """the clip for the other side of the body; feet keep the idle stance of their own side"""
    c = f(); m = {'l': 'r', 'r': 'l'}; new = Clip(name, c.T, c.fps, c.loop, frame={m[k[0]] + k[1:] if k[:2] in ('lh', 'rh') else k: v for k, v in c.frame.items()}, **{**c.meta, **meta}); new.grip = {m[g[0]] + g[1:] for g in c.grip}
    sg = lambda k, n: np.array([-1, 1, 1]) if k[:2] in ('lh', 'rh') and n == 3 or k == 'pel' else np.array([-1, 1, 1, 1, 1, 1]) if n == 6 else np.array([1, -1, -1]) if k in ('pelr', 'chest', 'head') else np.array([-1.]) if k in () else np.ones(n)
    nk = lambda k: m[k[0]] + k[1:] if k[:2] in ('lh', 'rh', 'lf', 'rf') else {'shl': 'shr', 'shr': 'shl'}.get(k, k)
    for k, l in c.ch.items(): new.ch[nk(k)] = [(t, v if isinstance(v, str) else np.asarray(v, float) * sg(k, len(np.atleast_1d(v)))) for t, v in l]
    for k, fs in c.fn.items(): new.fn[nk(k)] = [(lambda t, g=g, k=k: (lambda v: v * sg(k, v.shape[-1]))(np.asarray(g(t)))) for g in fs]
    if 'path' in new.meta: new.meta['path'] = [[t, -x, z] for t, x, z in new.meta['path']]
    return new
def hand(h, pos, f, p, e=None):
    """one hand pose written for the left side; for the right hand x is mirrored"""
    s = 1 if h == 'lh' else -1; m = lambda v: (s * v[0], v[1], v[2]); d = {h: m(pos), h + 'f': m(f), h + 'p': m(p)}
    if e: d[h + 'e'] = m(e)
    return d
bare = lambda d: {k: v for k, v in d.items() if k not in ('frame', 'grip')}
home = lambda *hs: {k: v for h in hs for k, v in ((h, H), (h + 'f', H), (h + 'p', H), (h + 'e', E[h + 'e']))}
FACE = (.080, .020, .235), (-.30, .92, -.10), (-.15, 0, -1), (.75, -.62, .20)
BELLY = (.105, -.400, .205), (-.96, -.12, .12), (-.10, .05, -1), (.85, -.35, -.35)
FLUNG = (.40, -.300, .130), (.62, -.50, .50), (-.25, -.80, -.45), (.70, -.45, -.50)
DOWN = (.200, -.230, .300), (-.15, .10, 1), (-.80, -.55, -.05), (.70, -.65, -.20)      # half way between the face and hanging
THIGH = (.165, -.500, .240), (-.12, -.82, .55), (-.55, -.45, -.70), (.75, -.30, -.55)
def both(pose): return {**hand('lh', *pose), **hand('rh', *pose)}

# ================================================================ D: blows that hurt
@clip
def hit_head_l():
    """a blow from the own left into the face: the head flies to the right, one step to catch it, hand to the cheek"""
    c = act('hit_head_l', .80, EASY, (.07, dict(pel=(-.030, -.010, -.010), pelr=(-2, -6, 4), chest=(-3, -13, 8), head=(-6, -34, 18), shl=(4, 2))), (.16, dict(pel=(-.075, -.035, -.015), pelr=(3, -13, 5), chest=(5, -20, 9), head=(8, -40, 20), shl=(6, 6))),
            (.36, dict(pel=(-.090, -.060, -.005), pelr=(6, -10, 3), chest=(12, -12, 7), head=(16, -22, 12))), (.55, dict(pel=(-.045, -.030, 0), pelr=(3, -4, 1), chest=(8, -4, 3), head=(9, -6, 5))),
            (.13, {**hand('lh', *FLUNG), **hand('rh', (.42, -.330, .050), *FLUNG[1:])}), (.24, hand('lh', (.270, -.130, .320), (.10, .40, .90), (-.70, -.55, -.35), (.75, -.55, -.25))), (.34, hand('lh', *FACE)), (.52, hand('lh', *FACE)), (.65, hand('lh', *DOWN)), (.38, hand('rh', (.36, -.44, .10), (.40, -.80, .40), (-.60, -.50, -.60), (.70, -.5, -.5))))
    steps(c, 'rf', (.06, .22, -.190, -.050, .05, 8), (.50, .70, 0, 0, .04)); return c
@clip
def hit_head_r(): return mirrored('hit_head_r', hit_head_l)
@clip
def hit_head_f():
    """straight into the face: head and chest snap back, one step back, both hands to the nose"""
    c = act('hit_head_f', .85, EASY, (.07, dict(pel=(0, -.010, -.030), pelr=(-6, 0, 0), chest=(-10, 3, 0), head=(-30, 4, 2), shl=(4, 8), shr=(4, 8))), (.17, dict(pel=(-.010, -.045, -.105), pelr=(-7, -4, 0), chest=(-7, -3, 0), head=(-22, 0, 3))),
            (.36, dict(pel=(-.010, -.075, -.115), pelr=(8, -4, 0), chest=(20, -2, 0), head=(26, 0, 0))), (.58, dict(pel=(0, -.045, -.060), pelr=(6, 0, 0), chest=(14, 0, 0), head=(18, 0, 0))),
            (.12, both(((.300, -.180, .330), (.25, .30, .90), (-.30, -.90, .10), (.75, -.50, -.40)))), (.31, both(FACE)), (.58, both(FACE)), (.71, both(DOWN)))
    steps(c, 'rf', (.05, .20, -.020, -.270, .05, 10), (.58, .76, 0, 0, .04)); return c
@clip
def hit_gut():
    """a blow into the belly: folded over both arms, out of breath, slowly up again"""
    c = act('hit_gut', 1.05, EASY, (.07, dict(pel=(0, -.040, -.080), pelr=(13, 0, 0), chest=(20, 0, 0), head=(6, 0, 0), shl=(3, 12), shr=(3, 12))), (.18, dict(pel=(0, -.115, -.130), pelr=(24, 0, 0), chest=(38, 0, 0), head=(38, 0, 0), shl=(4, 14), shr=(4, 14))),
            (.42, dict(pel=(0, -.150, -.125), pelr=(27, 0, 0), chest=(40, 3, 0), head=(46, 4, 0))), (.70, dict(pel=(0, -.090, -.075), pelr=(17, 0, 0), chest=(28, 0, 0), head=(22, 0, 0))), (.10, both(((.21, -.350, .300), (-.60, -.30, .75), (-.70, 0, -.70), BELLY[3]))), (.19, both(BELLY)), (.72, both(BELLY)), (.90, {**home('rh')}))
    steps(c, 'rf', (.08, .24, -.030, -.100, .04), (.72, .90, 0, 0, .04)); return c
@clip
def hit_back():
    """from behind between the shoulders: the chest is pushed out, the arms stay behind, one step forward"""
    c = act('hit_back', .85, EASY, (.07, dict(pel=(0, -.010, .060), pelr=(-9, 0, 0), chest=(-18, 0, 0), head=(-24, 0, 0), shl=(3, -10), shr=(3, -10))), (.18, dict(pel=(.010, -.050, .160), pelr=(0, 5, 0), chest=(-8, 6, 0), head=(-14, 0, 0))),
            (.36, dict(pel=(.010, -.085, .200), pelr=(12, 5, 0), chest=(16, 6, 0), head=(4, 0, 0))), (.58, dict(pel=(0, -.045, .110), pelr=(6, 0, 0), chest=(8, 0, 0), head=(4, 10, 0))),
            (.12, both(((.400, -.260, -.150), (.55, -.50, -.55), (-.10, -.75, .50), (.75, -.20, -.70)))), (.34, both(((.300, -.330, .300), (.20, -.10, 1), (-.30, -.95, 0), (.80, -.50, -.40)))), (.36, {}))
    steps(c, 'lf', (.06, .24, .010, .330, .05), (.56, .76, 0, 0, .05)); return c
@clip
def hit_leg_l():
    """the left leg gives way for a moment, a hand goes to the thigh"""
    c = act('hit_leg_l', .95, EASY, (.08, dict(pel=(.030, -.070, .010), pelr=(4, 0, -5), chest=(8, 4, -6), head=(8, 6, -4))), (.20, dict(pel=(.050, -.190, .020), pelr=(12, 4, -8), chest=(22, 10, -10), head=(26, 14, -8))),
            (.45, dict(pel=(.010, -.150, -.010), pelr=(14, 2, -3), chest=(24, 8, -6), head=(24, 12, -6))), (.70, dict(pel=(-.020, -.060, -.005), pelr=(8, 0, 1), chest=(12, 3, -2), head=(10, 6, -2))),
            (.12, {**hand('lh', (.36, -.40, .20), (.4, -.5, .7), (-.4, -.8, -.3), (.8, -.3, -.5)), **hand('rh', *FLUNG)}), (.24, hand('lh', *THIGH)), (.62, hand('lh', *THIGH)), (.45, hand('rh', (.36, -.42, .16), (.3, -.7, .6), (-.6, -.6, -.4), (.8, -.3, -.5))), (.20, dict(lfk=-16.0)), (.55, dict(lfk=-4.0)))
    c.k('lf', H); c.add('lf', lambda t: pchip([0, .06, .18, .45, .72, .95], [[0]*6, [0, 0, 0, 0, 8, 0], [0, 0, 0, -4, 26, 0], [0, 0, 0, 0, 20, 0], [0, 0, 0, 0, 6, 0], [0]*6], t)); return c
@clip
def hit_leg_r(): return mirrored('hit_leg_r', hit_leg_l)

def way(c, *p):
    """the person ends somewhere else: [t, x, z] ..., keys are in ground coordinates"""
    c.meta['path'] = [list(q) for q in p]; return c
@clip
def stagger_back():
    """a hard push from the front: three quick steps backwards, arms rowing for balance; ends 0.85 m further back"""
    Z = -.85; c = act('stagger_back', 1.10, EASY, (.08, dict(pel=(0, -.010, -.080), pelr=(-11, 0, 0), chest=(-10, 0, 0), head=(6, 0, 0), shl=(4, 10), shr=(4, 10))), (.20, dict(pel=(-.010, -.070, -.270), pelr=(-10, -5, 0), chest=(4, -4, 0), head=(10, 0, 0))),
            (.38, dict(pel=(.010, -.095, -.540), pelr=(2, 5, 0), chest=(16, 5, 0), head=(8, 0, 0))), (.58, dict(pel=(-.005, -.090, -.760), pelr=(9, -4, 0), chest=(20, -3, 0), head=(4, 0, 0))), (.80, dict(pel=(0, -.045, Z), pelr=(5, 0, 0), chest=(9, 0, 0), head=(0, 0, 0))), (1.10, dict(pel=(0, 0, Z))),
            (.10, both(((.270, -.150, .420), (.20, .25, .95), (-.30, -.92, .20), (.75, -.55, -.30)))), (.26, {**hand('lh', (.480, -.020, .150), (.85, .35, .35), (.10, -.80, .55), (.60, -.40, -.60)), **hand('rh', (.470, -.120, .200), (.85, .05, .50), (0, -.95, .20), (.60, -.40, -.60))}),
            (.46, {**hand('lh', (.440, -.220, .120), (.80, -.35, .45), (-.25, -.90, -.20), (.60, -.40, -.60)), **hand('rh', (.480, -.010, .130), (.85, .35, .30), (.10, -.80, .55), (.60, -.40, -.60))}), (.70, both(((.340, -.390, .180), (.40, -.65, .60), (-.60, -.65, -.35), (.70, -.55, -.50)))))
    steps(c, 'rf', (.03, .18, -.030, -.390, .06, 6), (.38, .54, -.030, Z - .040, .07, 4), (.86, 1.0, 0, Z, .03)); steps(c, 'lf', (.19, .36, .020, -.690, .07), (.60, .76, 0, Z, .05)); return way(c, [0, 0, 0], [.08, 0, -.06], [.20, 0, -.25], [.38, 0, -.53], [.58, 0, -.76], [.80, 0, Z], [1.10, 0, Z])
@clip
def stagger_l():
    """pushed to the own left: a wide step, one across, one more; ends 0.60 m further to the left"""
    X = .60; c = act('stagger_l', 1.0, EASY, (.08, dict(pel=(.075, -.015, 0), pelr=(0, 0, -7), chest=(0, 4, -10), head=(0, 6, 10), shl=(6, 0))), (.20, dict(pel=(.250, -.085, .010), pelr=(3, 5, -6), chest=(7, 6, 6), head=(3, 4, -4))),
            (.40, dict(pel=(.450, -.080, .010), pelr=(6, 6, 2), chest=(10, 3, 9), head=(3, 0, -8))), (.60, dict(pel=(.580, -.060, 0), pelr=(5, 0, 2), chest=(9, 0, 4), head=(2, 0, -4))), (1.0, dict(pel=(X, 0, 0))),
            (.12, {**hand('lh', (.440, -.260, .180), (.80, -.35, .45), (-.2, -.9, -.2), (.60, -.45, -.60)), **hand('rh', (.480, -.020, .080), (.90, .35, .20), (.10, -.85, .45), (.55, -.45, -.65))}), (.30, {**hand('lh', (.500, .010, .100), (.90, .35, .20), (.10, -.85, .45), (.55, -.45, -.65)), **hand('rh', (.460, -.240, .150), (.75, -.45, .45), (-.3, -.85, -.3), (.60, -.45, -.60))}),
            (.56, both(((.350, -.370, .180), (.45, -.62, .60), (-.55, -.70, -.35), (.70, -.55, -.50)))))
    steps(c, 'lf', (.02, .17, .420, .010, .06, 8), (.42, .58, X + .030, 0, .05), (.80, .92, X, 0, .03)); steps(c, 'rf', (.18, .37, .500, .150, .08, -10), (.60, .78, X, 0, .06)); return way(c, [0, 0, 0], [.08, .05, 0], [.20, .23, 0], [.40, .44, 0], [.60, .57, 0], [.75, X, 0], [1.0, X, 0])
@clip
def stagger_r(): return mirrored('stagger_r', stagger_l)

# ---------------------------------------------------------------- on the knees, on all fours, sitting hurt
LEGS = [B[n] for n in ('thighL', 'thighR', 'calfL', 'calfR')]
def knees(c, *contact): c.ground = on_ground(list(contact) or (lambda t: np.ones_like(t)), .003, 2.0, LEGS); return c          # the knees rest exactly on the ground
KNEES = dict(lf=(.125, .010, -.500, 4, 80, 0), rf=(-.125, .010, -.500, 4, 80, 0), lfk=4.0, rfk=4.0)          # both knees on the ground below the hips, toes tucked under
KNEEL = dict(EASY, pel=(0, -.445, .010), pelr=(0, 0, 0), **KNEES)
HURT = dict(KNEEL, pel=(0, -.560, -.130), pelr=(14, 0, 0), chest=(26, 0, 0), head=(26, 0, 0), **{**hand('lh', *BELLY), **hand('rh', (.170, -.480, .290), (-.10, -.55, .85), (-.35, -.80, -.45), (.80, -.40, -.45))})
@clip
def kneel_hurt():
    """on both knees, sunk back on the heels, one arm across the belly, breathing hard"""
    c = act('kneel_hurt', 2.4, HURT, loop=True); breathe(c, 2, 2.6); life(c, .8, 5); c.osc('head', (4, 5, 2), 1, .2); c.osc('pel', (.006, .004, .003), 1, .1); return knees(c)
@clip
def knees_down():
    """the strength is gone: both knees hit the ground, the trunk sinks forward; goes on as kneel_hurt"""
    T = 1.30; c = act('knees_down', T, EASY, (.12, dict(pel=(0, -.070, -.020), pelr=(6, 0, 0), chest=(14, 0, 0), head=(14, 0, 0))), (.34, dict(pel=(0, -.270, -.005), pelr=(8, 0, 0), chest=(20, 3, 0), head=(20, 4, 0))), (.50, dict(pel=(0, -.445, .030), pelr=(2, 0, 0), chest=(14, 2, 0), head=(4, 0, 0))),
            (.60, dict(pel=(0, -.452, .035), pelr=(8, 0, 0), chest=(24, 0, 0), head=(30, 0, 0))), (.92, dict(pel=(0, -.560, -.115), pelr=(17, 0, 0), chest=(31, 0, 0), head=(36, 0, 0))), (.16, hand('lh', (.22, -.36, .28), (-.6, -.3, .75), (-.7, 0, -.7), BELLY[3])), (.30, hand('lh', *BELLY)), (.30, hand('rh', (.33, -.40, .20), (.35, -.60, .70), (-.45, -.80, -.30), (.75, -.50, -.45))),
            (.52, hand('rh', (.340, -.300, .260), (.40, -.20, .90), (-.30, -.95, 0), (.75, -.50, -.45))), (.92, hand('rh', (.170, -.480, .290), (-.10, -.55, .85), (-.35, -.80, -.45), (.80, -.40, -.45))), end=bare(HURT), to='kneel_hurt')
    F = lambda s, b: [(0, np.array(b, float)), (.16, np.array([s * .122, 0, b[2], b[3], 18, 0], float)), (.34, np.array([s * .124, .02, -.24, 8, 62, 0], float)), (.48, np.array([s * .125, .010, -.500, 4, 80, 0], float)), (T, np.array([s * .125, .010, -.500, 4, 80, 0], float))]
    c.ch['lf'] = F(1, (.127, 0, -.042, 10, 0, 0)); c.ch['rf'] = F(-1, (-.114, 0, .015, 21.8, 0, 0)); return knees(c, (0, 0), (.45, 0), (.50, 1), (T, 1))
@clip
def sit_hurt():
    """sitting on the ground after a fall, one hand props behind, the other holds the head"""
    T = 3.6; c = Clip('sit_hurt', T, 20, True, frame={'rh': 'world', 'lh': 'head'}); c.k('pel', (0, -.80, -.06)); c.k('pelr', (-24, 0, -4)); c.k('chest', (24, 4, 2)); c.k('headref', 1.0); c.k('head', (20, 6, 6)); c.k('lf', (.150, 0, .440, 16, 0, 0)); c.k('rf', (-.175, 0, .640, 30, -26, 0)); c.k('lfk', 10.0); c.k('rfk', 22.0)
    c.k('rh', (-.290, .095, -.330)); c.k('rhf', (-.45, -.25, -.85)); c.k('rhp', (-.10, -1, .20)); c.k('rhe', (-.60, .10, -.80)); c.k('lh', (.150, .085, .110)); c.k('lhf', (-.50, .80, -.30)); c.k('lhp', (-.75, -.25, -.60)); c.k('lhe', (.75, -.60, .20))
    breathe(c, 2, 2.0); c.osc('chest', (1.5, 1, 1), 1, .1); c.osc('head', (4, 6, 4), 1, .2); c.ground = on_ground(lambda t: np.ones_like(t), .014, 6, [B['pelvis'], B['thighL'], B['thighR']]); return c
@clip
def hold_arm():
    """standing, the right hand presses on the left upper arm (upper body layer: also while walking)"""
    c = Clip('hold_arm', 3.2, 20, True); c.k('headref', 1.0); c.k('chest', (9, 6, -5)); c.k('head', (10, 16, -6)); c.k('shl', (5, 4)); c.k('shr', (0, 12)); c.k('pel', (0, -.012, 0)); c.k('pelr', (3, 0, 0)); c.k('lf', H); c.k('rf', H)
    c.k('lh', (.190, -.430, .200)); c.k('lhf', (-.30, -.70, .62)); c.k('lhp', (-.85, -.20, -.50)); c.k('lhe', (.75, -.55, -.35)); c.k('rh', (.120, -.195, .175)); c.k('rhf', (.88, .10, -.42)); c.k('rhp', (.42, .05, .90)); c.k('rhp', (.35, -.05, -.93)); c.k('rhe', (-.45, -.88, .10)); breathe(c, 2, 1.8); life(c, .8, 3); c.osc('head', (3, 5, 2), 1, .2); return c
@clip
def dizzy():
    """on both feet but not quite there: swaying in a slow circle, hand to the temple"""
    T = 4.0; c = Clip('dizzy', T, 20, True, frame={'rh': 'head', 'lh': 'chest'}); w = TAU / T; c.k('headref', .7); c.k('pel', (0, -.035, 0)); c.k('pelr', (3, 0, 0)); c.k('chest', (9, 0, 0)); c.k('head', (12, 0, 0)); c.k('lf', (.150, 0, .030, 14, 0, 0)); c.k('rf', (-.150, 0, -.020, 24, 0, 0))
    c.add('pel', lambda t: np.stack([.040 * np.sin(w * t), -.008 * np.abs(np.sin(w * t)), .030 * np.cos(w * t)], -1)); c.add('chest', lambda t: np.stack([5 * np.cos(w * t + .5), 4 * np.sin(w * t), 6 * np.sin(w * t + .5)], -1)); c.add('head', lambda t: np.stack([6 * np.cos(w * t + 1), 7 * np.sin(w * t + .7), 8 * np.sin(w * t + 1.1)], -1))
    c.k('rh', (-.140, .100, .110)); c.k('rhf', (.45, .85, -.25)); c.k('rhp', (.75, -.20, -.62)); c.k('rhe', (-.75, -.60, .20)); c.k('lh', (.330, -.380, .200)); c.k('lhf', (.35, -.45, .80)); c.k('lhp', (-.35, -.92, -.10)); c.k('lhe', (.72, -.50, -.48)); c.osc('lh', (.02, .035, .02), 1, .15); return c

def lp(p, phase, duty): return np.where(np.mod(p + phase, 1) < duty, np.mod(p + phase, 1) / duty, (np.mod(p + phase, 1) - duty) / (1 - duty) + 1)          # 0..1 on the ground, 1..2 in the air
def track_(c, ch, base, phase, duty, stride, lift, extra=None):
    """planted point that travels backwards under a moving person and swings forward again"""
    n = len(base); c.k(ch, tuple(base))
    def f(t):
        u = lp(t / c.T, phase, duty); a = np.clip(u - 1, 0, 1); z = np.where(u <= 1, .5 - u, -.5 + a * a * (3 - 2 * a)) * stride; o = np.zeros((len(t), n)); o[:, 2] = z; o[:, 1] = lift * np.sin(np.pi * a) ** 2; return o
    c.add(ch, f); return c
@clip
def crawl():
    """hurt, on hands and knees, 0.35 m/s, the head hangs"""
    T = 1.7; v = .35; c = Clip('crawl', T, 24, True, frame={'lh': 'world', 'rh': 'world'}, speed=v); c.k('headref', 1.0); c.hand_floor = True; w = TAU / T
    c.k('pel', (0, -.452, 0)); c.add('pel', lambda t: np.stack([.022 * np.sin(w * t + .4), .008 * np.cos(2 * w * t), .012 * np.sin(2 * w * t)], -1)); c.k('pelr', (74, 0, 0)); c.osc('pelr', (0, 0, 4), 1, .10); c.osc('pelr', (2, 0, 0), 2, .1); c.k('chest', (10, 0, 0)); c.osc('chest', (0, 0, -6), 1, .10); c.osc('chest', (0, 5, 0), 1, .3)
    c.k('head', (50, 0, 0)); c.osc('head', (7, 0, 0), 2, .3); c.osc('head', (0, 6, 4), 1, .2); s = v * T; d = .66
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)): track_(c, h, (sg * .175, .070, .475), ph, d, s * d, .055); c.k(h + 'f', (-sg * .12, -.10, 1)); c.k(h + 'p', (0, -1, -.10)); c.k(h + 'e', (sg * .60, .10, -.80))
    c.fem = dict(pel=(0, .012, 0), pelr=(9, 0, 0), lh=(0, 0, -.055), rh=(0, 0, -.055))
    for f, sg, ph in (('lf', 1, .5), ('rf', -1, 0.)): track_(c, f, (sg * .125, .010, -.505, 4, 80, 0), ph + .06, d, s * d, .012); c.k(f + 'k', 3.0)
    return knees(c)

# ================================================================ E: fear and giving up
@clip
def cower():
    """squatting small, both arms over the head, trembling"""
    c = act('cower', 2.4, EASY, (0, dict(pel=(0, -.560, -.060), pelr=(20, 0, 0), chest=(38, 0, 0), head=(58, 0, 0), shl=(14, 8), shr=(14, 8), lf=(.115, 0, .080, 8, 22, 0), rf=(-.120, 0, -.110, 14, 42, 0), lfk=6.0, rfk=8.0)), loop=True, frame={'lh': 'head', 'rh': 'head'})
    for h, sg in (('lh', 1), ('rh', -1)):
        for k, v in hand(h, (.055, .155, -.055), (-.55, .30, -.80), (-.10, -.92, -.30), (.65, -.30, .70)).items(): c.k(k, v)
    breathe(c, 3, 1.6); c.osc('pel', (.0025, .001, 0), 18); c.osc('head', (0, .9, .5), 18, .2); c.osc('head', (2, 5, 1), 1, .1); return c
@clip
def hands_up_walk():
    c = walking('hands_up_walk', 'walk_slow_01'); c.k('headref', 1.0); c.k('head', (-2, 0, 0))
    for h, sg, ph in (('lh', 1, .1), ('rh', -1, .6)): c.k(h, (sg * .350, .235, .110)); c.k(h + 'f', (sg * .12, 1, .10)); c.k(h + 'p', (-sg * .15, 0, 1)); c.k(h + 'e', (sg * .75, -.85, -.10)); c.osc(h, (.004, .010, .008), 2, ph); c.osc(h, (0, 0, .012), 1, ph)
    return c
NAPE = (.075, .030, -.115), (-.92, .30, -.25), (.10, .25, 1), (.95, .05, -.20)          # hands behind the head, elbows wide
UPK = dict(KNEEL, frame={'lh': 'head', 'rh': 'head'}, chest=(4, 0, 0), head=(14, 0, 0), shl=(12, 0), shr=(12, 0), **both(NAPE))
@clip
def kneel_surrender():
    """on both knees, hands behind the head"""
    c = act('kneel_surrender', 3.6, UPK, loop=True); breathe(c, 2, 1.4); life(c, .8, 9); c.osc('head', (2, 4, 1), 1, .3); return knees(c)
@clip
def kneel_down():
    """from standing with the hands up (`hands_up`) down on both knees; goes on as kneel_surrender"""
    T = 1.5; hu = both(((.345, .255, .10), (.10, 1, .10), (-.15, 0, 1), (.75, -.85, -.10))); c = act('kneel_down', T, dict(EASY, **hu), (.40, dict(pel=(0, -.200, -.050), pelr=(12, 0, 0), chest=(14, 0, 0), head=(12, 0, 0))), (.72, dict(pel=(0, -.440, -.040), pelr=(12, 0, 0), chest=(14, 0, 0), head=(16, 0, 0))),
            (.95, dict(pel=(0, -.450, .005), pelr=(4, 0, 0), chest=(8, 0, 0), head=(14, 0, 0))), end={k: v for k, v in bare(UPK).items() if k[:2] not in ('lh', 'rh')}, to='kneel_surrender')
    F = lambda s, b, *m: [(q, np.array(v, float)) for q, v in ((0, b), *m, (T, (s * .125, .010, -.500, 4, 80, 0)))]
    c.ch['lf'] = F(1, (.127, 0, -.042, 10, 0, 0), (.62, (.125, 0, -.042, 8, 14, 0)), (.76, (.125, .075, -.26, 6, 50, 0)), (.95, (.125, .010, -.500, 4, 80, 0))); c.ch['rf'] = F(-1, (-.114, 0, .015, 21.8, 0, 0), (.10, (-.114, 0, .015, 20, 14, 0)), (.28, (-.122, .070, -.26, 10, 50, 0)), (.46, (-.125, .010, -.500, 4, 80, 0)))
    for h, sg in (('lh', 1), ('rh', -1)):          # second track: behind the head
        c.frame[h + '2'] = 'head'; n = hand(h, *NAPE); c.k(h + '2', n[h]); c.k(h + '2f', n[h + 'f']); c.k(h + '2p', n[h + 'p']); c.ch[h + 'm'] = [(0., [0.]), (.75, [0.]), (1.25, [1.]), (T, [1.])]; c.ch[h + 'e'] = [(0., np.array([sg * .75, -.85, -.10])), (.80, np.array([sg * .85, -.60, -.10])), (1.25, np.array(n[h + 'e'], float)), (T, np.array(n[h + 'e'], float))]
    c.ch['shl'] = c.ch['shr'] = [(0., np.array([0., 0])), (.75, np.array([0., 0])), (1.25, np.array([12., 0])), (T, np.array([12., 0]))]; return knees(c, (0, 0), (.42, 0), (.48, 1), (T, 1))
@clip
def run_scared():
    """running for safety, bent, both hands over the head"""
    c = moving('run_scared', 'run_fast_01', 4.6, 0, drop=.05, lean=9); c.meta.pop('hipYaw', 0); c.k('headref', 1.0); c.k('head', (20, 0, 0)); c.k('shl', (12, 6)); c.k('shr', (12, 6)); c.frame.update(lh='head', rh='head')
    for h, sg in (('lh', 1), ('rh', -1)):
        for k, v in hand(h, (.075, .135, .010), (-.55, .45, -.70), (-.20, -.90, -.35), (.70, -.40, .60)).items(): c.k(k, v)
        c.osc(h, (0, .012, sg * .014), 1, .25)
    return c

# ================================================================ G: help
@clip
def cpr():
    """heart massage, 112 a minute, kneeling at the side of somebody who lies on the back (`lie_back`), head to the own right"""
    T = 16 / 30; c = act('cpr', T, KNEEL, (0, dict(pel=(0, -.468, .015), pelr=(36, 0, 0), chest=(24, 0, 0), head=(58, 0, 0), shl=(0, 8), shr=(0, 8), lhe=(.55, -.30, -.40), rhe=(-.55, -.30, -.40))), loop=True, frame={'lh': 'world', 'rh': 'world'}, mate='lie_back', at=[.95, .46, 90], beats=1)
    c.fem = dict(pelr=(7, 0, 0), chest=(5, 0, 0), pel=(0, 0, .035)); dn = lambda t: np.cos(TAU * t / T)[:, None]          # 1 = pressed down
    c.k('lh', (.020, .262, .468)); c.k('lhf', (-.75, -.12, .66)); c.k('lhp', (0, -1, -.05)); c.k('rh', (-.012, .285, .455)); c.k('rhf', (.75, -.12, .66)); c.k('rhp', (0, -1, -.05)); c.add('lh', lambda t: dn(t) * [0, -.026, 0]); c.add('rh', lambda t: dn(t) * [0, -.026, 0])
    c.add('pelr', lambda t: dn(t) * [1.6, 0, 0]); c.add('chest', lambda t: dn(t) * [1.8, 0, 0]); c.add('pel', lambda t: dn(t) * [0, -.004, .004]); c.add('head', lambda t: dn(t) * [1.5, 0, 0]); return knees(c)
ONEKNEE = dict(KNEEL, pel=(-.015, -.450, -.020), lf=(.150, 0, .330, 6, 0, 0), rf=(-.130, .010, -.500, 6, 80, 0), lfk=4.0, rfk=6.0)
@clip
def bandage():
    """on one knee, winding a bandage around an arm or a leg that rests on the own knee"""
    T = 1.6; c = act('bandage', T, ONEKNEE, (0, dict(pelr=(9, 8, 0), chest=(27, 10, -3), head=(42, 14, 0))), loop=True, frame={'lh': 'world', 'rh': 'world'}); w = TAU / T; C = np.array([.115, .600, .440])
    c.k('lh', tuple(C + [.115, .020, -.045])); c.k('lhf', (-.80, -.25, .50)); c.k('lhp', (-.25, -.85, -.10)); c.k('lhe', (.80, -.45, -.40)); c.k('rh', tuple(C + [-.110, 0, -.060])); c.add('rh', lambda t: np.stack([.012 * np.sin(w * t), .070 * np.cos(w * t), .075 * np.sin(w * t)], -1))
    c.k('rhf', (.80, -.10, .55)); c.k('rhp', (.10, -.85, -.10)); c.add('rhp', lambda t: np.stack([0 * t, -.25 * np.cos(w * t), .75 * np.sin(w * t)], -1)); c.k('rhe', (-.80, -.45, -.40)); c.osc('head', (2, 2, 1), 1); c.osc('chest', (1, 1.5, 0), 1, .2); return knees(c)
@clip
def check_pulse():
    """kneeling at the side of somebody who lies on the back, head to the own right: two fingers at the neck, the other hand on the shoulder"""
    c = act('check_pulse', 3.6, KNEEL, (0, dict(pel=(-.040, -.475, .020), pelr=(33, 8, 4), chest=(27, 12, 4), head=(52, 26, 10), rhe=(-.60, .10, -.70), lhe=(.80, -.10, -.50))), loop=True, frame={'lh': 'world', 'rh': 'world'}, mate='lie_back', at=[.95, .46, 90])
    c.fem = dict(pelr=(8, 0, 0), chest=(5, 0, 0), pel=(0, 0, .035)); c.k('rh', (-.215, .235, .410)); c.k('rhf', (-.10, -.42, .92)); c.k('rhp', (.20, -.90, -.35)); c.k('lh', (.020, .270, .420)); c.k('lhf', (-.30, -.25, .92)); c.k('lhp', (0, -1, -.15)); breathe(c, 1, .8); c.osc('head', (2, 5, 3), 1, .2); return knees(c)
@clip
def kneel_help():
    """the same place, both hands on chest and shoulder: calming somebody, calling for help over the shoulder"""
    c = act('kneel_help', 4.8, KNEEL, (0, dict(pel=(-.030, -.490, -.010), pelr=(29, 6, 3), chest=(24, 10, 3), rhe=(-.70, 0, -.70), lhe=(.80, -.10, -.55))), (0, dict(head=(48, 24, 8))), (1.9, dict(head=(46, 20, 8))), (2.5, dict(head=(4, -38, -4))), (3.4, dict(head=(2, -46, -4))), (4.1, dict(head=(46, 24, 8))), loop=True, frame={'lh': 'world', 'rh': 'world'}, mate='lie_back', at=[.95, .46, 90])
    c.fem = dict(pelr=(8, 0, 0), chest=(5, 0, 0), pel=(0, 0, .035)); c.k('rh', (-.150, .262, .400)); c.k('rhf', (-.25, -.25, .93)); c.k('rhp', (.05, -1, -.15)); c.k('lh', (.110, .255, .420)); c.k('lhf', (-.20, -.20, .95)); c.k('lhp', (0, -1, -.15)); c.osc('lh', (.012, .008, .010), 3, .1); c.osc('chest', (2, 2, 0), 2, .1); breathe(c, 2, 1.2); return knees(c)
# the two hands of help_up / helped_up meet here (space of the person who is pulled up; the helper stands 0.70 m in front, face to face)
PULL = [(.40, (.0, .700, -.170)), (.60, (.0, .770, -.060)), (.82, (.0, .890, .190)), (1.05, (.0, 1.000, .310)), (1.26, (.0, 1.040, .350))]
@clip
def help_up():
    """gives somebody on the ground a hand and pulls; partner clip helped_up"""
    T = 1.7; c = act('help_up', T, EASY, (.20, dict(pel=(0, -.110, .070), pelr=(20, 6, 0), chest=(20, 14, 0), head=(26, 0, 0))), (.40, dict(pel=(.010, -.250, .160), pelr=(34, 10, 0), chest=(26, 18, 0), head=(38, 0, 0), shr=(0, 16))), (.60, dict(pel=(.010, -.245, .120), pelr=(28, 8, 0), chest=(20, 12, 0), head=(34, 0, 0), shr=(0, 16))),
            (.85, dict(pel=(0, -.150, .010), pelr=(12, 2, 0), chest=(10, 4, 0), head=(22, 0, 0), shr=(0, 10))), (1.08, dict(pel=(0, -.070, -.030), pelr=(3, 0, 0), chest=(6, 0, 0), head=(12, 0, 0), shr=(0, 5))), (1.30, dict(pel=(0, -.025, 0), pelr=(1, 0, 0), chest=(4, 0, 0), head=(6, 0, 0))), frame={'rh2': 'world'}, mate='helped_up', at=[0, .70, 180])
    P = [(t, (-p[0], p[1], .70 - p[2])) for t, p in PULL]; c.k('rh2', *P); c.k('rh2f', (.40, (.10, -.45, .90)), (.82, (.10, -.10, 1)), (1.26, (.05, .10, 1))); c.k('rh2p', (.40, (.80, -.35, -.10)), (.82, (.95, -.15, 0)), (1.26, (.98, -.05, .05))); c.ch['rhm'] = [(0., [0.]), (.12, [0.]), (.38, [1.]), (1.27, [1.]), (1.55, [0.]), (T, [0.])]
    for k, v in {**hand('lh', (.330, -.420, .190), (.25, -.60, .75), (-.55, -.80, -.10), (.75, -.45, -.50))}.items(): c.ch[k] = [(0., H if k != 'lhe' else np.array(E['lhe'])), (.40, np.array(v, float)), (.85, np.array(v, float)), (T, H if k != 'lhe' else np.array(E['lhe']))]
    steps(c, 'lf', (.06, .30, -.005, .330, .06), (1.05, 1.32, 0, 0, .05)); return c
@clip
def helped_up():
    """lying on the back, takes the hand that is offered and is pulled to the feet"""
    T = 1.7; L = LIE; c = Clip('helped_up', T, 30, frame={'lh': 'chest', 'rh': 'chest', 'rh2': 'world'}, mate='help_up', at=[0, .70, 180]); c.k('headref', 0.0); c.hand_floor = True
    pull = lambda t: (smooth(t, .14, .38) * (1 - smooth(t, 1.05, 1.35)))[:, None]; c.fem = dict(chest=lambda t: pull(t) * [12., 0, 0], shr=lambda t: pull(t) * [0, 8.], pel=lambda t: pull(t) * [0, 0, .065])
    c.k('pel', (0, L['pel']), (.20, (0, -.785, -.52)), (.42, (0, -.780, -.50)), (.62, (.010, -.710, -.44)), (.84, (.010, -.500, -.300)), (1.06, (0, -.250, -.140)), (1.28, (0, -.080, -.030)), (T, (0, 0, 0))); c.k('pelr', (0, L['pelr']), (.18, (-76, 0, 0)), (.42, (-36, 6, 0)), (.62, (-16, 8, 0)), (.84, (12, 6, 0)), (1.06, (15, 3, 0)), (1.28, (6, 0, 0)), (T, (0, 0, 0)))
    c.k('chest', (0, L['chest']), (.16, (24, 6, 0)), (.42, (30, 12, 0)), (.62, (20, 10, 0)), (.84, (15, 6, 0)), (1.06, (11, 3, 0)), (1.28, (6, 0, 0)), (T, (0, 0, 0))); c.k('head', (0, L['head']), (.14, (22, 0, 0)), (.42, (10, 0, 0)), (.70, (-14, 0, 0)), (1.0, (-16, 0, 0)), (1.3, (-4, 0, 0)), (T, (0, 0, 0))); c.k('shr', (0, (0, 0)), (.40, (2, 16)), (.80, (4, 14)), (1.2, (0, 4)), (T, (0, 0)))
    c.k('rh', (0, L['rh']), (.40, (-.20, -.10, .45)), (1.26, (-.18, -.30, .40)), (T, H)); c.k('rhf', (0, L['rhf']), (.40, (0, .1, 1)), (1.26, (.05, -.1, 1)), (T, H)); c.k('rhp', (0, L['rhp']), (.40, (.9, -.2, 0)), (1.26, (.95, -.1, 0)), (T, H)); c.k('rhe', (0, L['rhe']), (.30, (-.7, -.4, -.4)), (T, (-.45, -.8, -.45)))
    c.k('rh2', *PULL); c.k('rh2f', (.40, (.05, .55, .85)), (.82, (.05, .25, 1)), (1.26, (.05, 0, 1))); c.k('rh2p', (.40, (.95, -.05, .05)), (1.26, (.98, -.05, 0))); c.ch['rhm'] = [(0., [0.]), (.12, [0.]), (.38, [1.]), (1.27, [1.]), (1.55, [0.]), (T, [0.])]
    c.k('lh', (0, L['lh']), (.25, (.36, -.36, -.12)), (.55, (.33, -.47, -.14)), (.80, (.32, -.42, .10)), (1.06, (.30, -.42, .22)), (1.3, (.28, -.50, .12)), (T, H)); c.k('lhf', (0, L['lhf']), (.30, (.4, -.7, -.5)), (.55, (.35, -.7, -.6)), (.85, (.2, -.7, .6)), (T, H)); c.k('lhp', (0, L['lhp']), (.30, (-.1, -.7, .5)), (.55, (-.1, -.7, .7)), (.85, (-.6, -.6, -.3)), (T, H)); c.k('lhe', (0, L['lhe']), (.5, (.8, .1, -.6)), (1.0, (.8, -.4, -.5)), (T, (.45, -.8, -.45)))
    c.k('lf', (0, L['lf']), (.14, (.15, .02, .34, 28, -36, 0)), (.34, (.130, .04, .10, 14, -8, 0)), (.48, (.127, 0, .010, 10, 0, 0)), (1.10, (.127, 0, -.010, 10, 0, 0)), (1.35, H), (T, H)); c.k('rf', (0, L['rf']), (.18, (-.16, .02, .31, 32, -34, 0)), (.42, (-.14, .04, .08, 24, -8, 0)), (.56, (-.120, 0, .010, 22, 0, 0)), (T, H))
    c.ch['lfk'] = [(0, [18.]), (.5, [8.]), (T, [0.])]; c.ch['rfk'] = [(0, [30.]), (.5, [12.]), (T, [0.])]; c.ground = on_ground([(0, 1), (.52, 1), (.66, 0), (T, 0)], .012, 2); return c
@clip
def drag_body():
    """walking backwards bent over, pulling somebody by the wrists out of danger (partner clip dragged)"""
    c = moving('drag_body', 'walk_slow_01', .8, 180, back=True, drop=.10, lean=22, swing=.7); c.meta.update(mate='dragged', at=[0, 1.90, 0]); c.k('headref', 1.0); c.k('chest', (20, 0, 0)); c.k('head', (16, 0, 0)); c.osc('head', (0, 10, 0), 1, .3); c.frame.update(lh='world', rh='world'); c.k('shl', (0, 14)); c.k('shr', (0, 14))
    c.fem = dict(gait=dict(lean=14, drop=.04), chest=(14, 0, 0), shl=(0, 6), shr=(0, 6))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .150, .640, .440)); c.k(h + 'f', (-sg * .15, -.90, .42)); c.k(h + 'p', (-sg * .85, .05, -.45)); c.k(h + 'e', (sg * .60, -.20, -.75)); c.osc(h, (0, .012, .010), 2, .1)
    return c
@clip
def dragged():
    """lying on the back, pulled along by both wrists, head first"""
    T = 2.0; c = Clip('dragged', T, 20, True, frame={'lh': 'world', 'rh': 'world'}, mate='drag_body', at=[0, -1.90, 0]); c.k('headref', 0.0); L = LIE; c.k('pel', L['pel']); c.k('pelr', (-88, 0, 0)); c.k('chest', (9, 0, 0)); c.k('head', (14, 12, 8)); c.osc('head', (2, 5, 3), 2, .1); c.osc('chest', (1.5, 0, 2), 2, .2); c.osc('pelr', (0, 0, 2.5), 2); c.k('shl', (26, 0)); c.k('shr', (26, 0))
    c.k('lf', L['lf']); c.k('rf', L['rf']); c.k('lfk', 14.0); c.k('rfk', 28.0)
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .150, .600, -1.480)); c.k(h + 'f', (0, .85, -.45)); c.k(h + 'p', (-sg * .85, -.2, -.3)); c.k(h + 'e', (sg * .7, .1, -.3)); c.osc(h, (0, .012, .010), 2, .1)
    c.ground = on_ground(lambda t: np.ones_like(t), .014, 6); return c

# ================================================================ H: climbing, landing, turning
@clip
def ladder_up():
    """climbing a ladder, 0.9 m/s; rungs 0.30 m apart, their plane 0.30 m in front of the origin"""
    T = 2 / 3; v = .9; d = .60; c = Clip('ladder_up', T, 30, True, frame={'lh': 'world', 'rh': 'world'}, climb=v, ladder=.30); w = TAU / T; c.k('headref', 1.0); c.k('head', (-24, 0, 0)); c.k('pel', (0, .02, -.03)); c.k('pelr', (7, 0, 0)); c.k('chest', (6, 0, 0)); c.osc('pel', (.018, 0, 0), 1, .10); c.osc('pelr', (0, 5, 3), 1, .1); c.osc('chest', (0, -8, -5), 1, .1); c.osc('head', (0, 3, 0), 1, .3); c.osc('shl', (9, 0), 1, .55); c.osc('shr', (9, 0), 1, .05)
    s = v * T * d
    def limb(ph, y0, z0, off):
        def f(t):
            u = lp(t / T, ph, d); a = np.clip(u - 1, 0, 1); return np.where(u <= 1, .5 - u, -.5 + a * a * (3 - 2 * a)) * s + y0, z0 - off * np.sin(np.pi * a) ** 2
        return f
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)):
        f = limb(ph, 1.60, .285, .085); c.grip.add(h); c.k(h, (0., 0, 0)); c.add(h, lambda t, f=f, sg=sg: np.stack([0 * t + sg * .195, *f(t)], -1)); c.k(h + 'a', (-sg, 0, .05)); c.k(h + 'p', (0, -.35, .95)); c.k(h + 'auto', .7); c.k(h + 'e', (sg * .70, -.75, -.15))
    for q, sg, ph in (('lf', 1, .5), ('rf', -1, 0.)):
        f = limb(ph + .04, .36, .175, .095); c.k(q, (0., 0, 0, 4, 0, 0)); c.add(q, lambda t, f=f, sg=sg: np.stack([0 * t + sg * .125, *f(t), 0 * t, 10 + 14 * np.sin(np.pi * np.clip(lp(t / T, ph + .04, d) - 1, 0, 1)), 0 * t], -1)); c.k(q + 'k', 10.0)
    c.meta['strike'] = [.0, .5]; c.props = rods(lambda t: [((x, 0, .30), (x, 2.5, .30), .02, (120, 120, 125)) for x in (-.23, .23)]); return c
STANDN = dict(frame={'lh': 'up', 'rh': 'up'}, pel=(0, -.015, 0), pelr=(2, 0, 0), chest=(4, 0, 0), headref=1.0, head=(0, 0, 0), shl=(0, 0), shr=(0, 0), lh=(.272, -.520, .100), lhf=(.04, -.93, .36), lhp=(-.90, -.15, -.38), lhe=(.45, -.8, -.45), rh=(-.268, -.515, .105), rhf=(-.04, -.93, .36), rhp=(.90, -.15, -.38), rhe=(-.45, -.8, -.45),
              lf=(.125, 0, -.035, 10, 0, 0), rf=(-.118, 0, .010, 20, 0, 0), lfk=0.0, rfk=0.0)
@clip
def land_roll():
    """comes down from a height with speed: knees give, forward roll over the shoulder, up again; 2.1 m"""
    A = dict(lh=(.42, .08, .22), lh2=(.42, .08, .22), rh2=(-.42, .06, .22), lh2f=(.75, .35, .55), rh2f=(-.75, .35, .55), lh2p=(-.1, -.95, .2), rh2p=(.1, -.95, .2), lh2e=None, pel=(0, -.050, -.040), pelr=(4, 0, 0), chest=(8, 0, 0), lf=(.120, 0, .050, 8, 6, 0), rf=(-.120, 0, -.020, 12, 8, 0)); A.pop('lh2e'); A.pop('lh')
    c = _roll('land_roll', 1.05, .34, STANDN, [(.12, dict(pel=(0, -.390, .080), pelr=(34, -6, 0), chest=(34, 0, 0), head=(10, 6, 0))), (.24, dict(pel=(0, -.400, .400), pelr=(84, -10, 0), chest=(38, 0, 0), head=(40, 0, 0))), (.12, dict(lf=(.120, 0, .050, 6, 14, 0), rf=(-.125, 0, -.020, 14, 22, 0))), (.19, dict(lf=(.110, .020, .050, 4, 32, 0))), (.21, dict(rf=(-.140, .12, .05, 16, 60, 0))), (.235, dict(lf=(.110, .105, .080, 4, 50, 0))), (.29, dict(lf=(.110, .18, .16, 4, 60, 0)))],
              [[0, 0, 0], [.10, 0, .10], [.21, 0, .40], [.34, 0, .80], [.56, 0, 1.36], [.70, 0, 1.68], [.84, 0, 1.94], [.96, 0, 2.06], [1.05, 0, 2.1]], start=A)
    return c
@clip
def slide_stop():
    """stops out of a run: heels in, leaning back, one more half step"""
    c = act('slide_stop', .75, EASY, (0, dict(pel=(0, -.050, -.010), pelr=(6, 0, 0), chest=(10, 0, 0), head=(0, 0, 0))), (.12, dict(pel=(0, -.120, -.110), pelr=(-9, -8, 0), chest=(8, -6, 0), head=(6, 0, 0))), (.34, dict(pel=(0, -.150, -.080), pelr=(-3, -8, 0), chest=(18, -6, 0), head=(6, 0, 0))), (.56, dict(pel=(0, -.060, .010), pelr=(6, -2, 0), chest=(10, 0, 0), head=(2, 0, 0))),
            (0, {**hand('lh', (.300, -.300, .240), (.10, -.10, 1), (-.85, -.50, 0), (.60, -.60, -.55)), **hand('rh', (.290, -.420, -.130), (.10, -.80, .20), (-.85, -.20, -.30), (.60, -.40, -.70))}), (.14, both(((.430, -.200, .200), (.70, -.15, .65), (-.10, -.98, 0), (.65, -.40, -.60)))), (.36, both(((.420, -.260, .260), (.60, -.30, .72), (-.25, -.92, -.10), (.65, -.45, -.60)))))
    c.ch['lf'] = [(q, np.array(v, float)) for q, v in ((0, (.115, .05, .240, 6, -16, 0)), (.08, (.120, .010, .330, 6, -20, 0)), (.14, (.120, 0, .330, 6, -14, 0)), (.42, (.122, 0, .240, 8, 0, 0)), (.50, (.122, 0, .230, 8, 10, 0)), (.60, (.125, .035, .080, 9, 8, 0)))] + [(.70, H), (.75, H)]
    c.ch['rf'] = [(q, np.array(v, float)) for q, v in ((0, (-.110, .05, -.300, 10, 50, 0)), (.12, (-.115, .06, -.100, 14, 30, 0)), (.22, (-.125, 0, .010, 20, 0, 0)))] + [(.30, H), (.75, H)]; return c
def _turn(name, sg):
    """half a turn on the spot, quick: the head goes first, the feet follow"""
    T = .62; a = lambda x: (sg * x); c = act(name, T, EASY, (.14, dict(pel=(0, -.045, .015), pelr=(4, a(18), a(-3)), chest=(6, a(26), 0))), (.32, dict(pel=(0, -.060, 0), pelr=(5, a(96), a(-4)), chest=(7, a(24), 0))), (.48, dict(pel=(0, -.035, 0), pelr=(3, a(164), 0), chest=(5, a(8), 0))), (T, dict(pel=(0, 0, 0), pelr=(0, a(180), 0), chest=(0, 0, 0))), turn=[[0, 0], [.08, 0], [.50, sg * 180], [T, sg * 180]])
    c.ch.pop('head'); c.ch.pop('headref'); c.k('headref', 0.0); c.k('head', (0, (0, 0, 0)), (.12, (2, a(28), 0)), (.32, (2, a(18), 0)), (.50, (0, 0, 0)), (T, (0, 0, 0)))
    # feet in ground coordinates: the foot of the turning side steps back and around, the other one closes
    def spin(v, d): x, z = v[0], v[2]; r = np.radians(d); return (x * np.cos(r) + z * np.sin(r), v[1], -x * np.sin(r) + z * np.cos(r))
    L0, R0 = (.127, 0, -.042), (-.114, 0, .015); near, far = ('lf', 'rf') if sg > 0 else ('rf', 'lf'); N0, F0 = (L0, R0) if sg > 0 else (R0, L0); yn, yf = (10, 21.8) if sg > 0 else (21.8, 10); s = 1 if sg > 0 else -1
    foot = lambda p, y0, d, lift, pitch, side: (*[p[0], lift, p[2]], y0 + side * d, pitch, 0)
    n1 = spin(N0, sg * 150); f1 = spin(F0, sg * 180); m = spin((N0[0] * 1.25, 0, N0[2] - .10), sg * 60); fm = spin((F0[0] * 1.15, 0, F0[2]), sg * 100)
    c.ch[near] = [(q, np.array(v, float)) for q, v in ((0, foot(N0, yn, 0, 0, 0, 1)), (.10, foot(N0, yn, 8, 0, 12, 1)), (.20, foot(m, yn, 80, .05, 10, 1)), (.30, foot(n1, yn, 150, 0, 4, 1)), (.44, foot(n1, yn, 158, 0, 6, 1)), (.54, foot(spin(N0, sg * 180), yn, 180, .02, 0, 1)), (.60, foot(spin(N0, sg * 180), yn, 180, 0, 0, 1)), (T, foot(spin(N0, sg * 180), yn, 180, 0, 0, 1)))]
    c.ch[far] = [(q, np.array(v, float)) for q, v in ((0, foot(F0, yf, 0, 0, 0, -1)), (.12, foot(F0, yf, 10, 0, 14, -1)), (.28, foot(F0, yf, 70, 0, 30, -1)), (.38, foot(fm, yf, 130, .06, 12, -1)), (.50, foot(f1, yf, 180, 0, 0, -1)), (T, foot(f1, yf, 180, 0, 0, -1)))]; return c
@clip
def turn_l180(): return _turn('turn_l180', 1)
@clip
def turn_r180(): return _turn('turn_r180', -1)
