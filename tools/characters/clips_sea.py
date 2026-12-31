"""Clips of the beach: a football kept in the air, volleyball, matkot, surfing, swimming, loungers, fishing, yoga.  They have a pack of their own (game/assets/sea/clips.pack.json, written by
tools/beach/clips.py) which the game fetches when somebody comes near the sea.  Same conventions as pose.py; `hit` = the moment when the ball is met.
Clips on the water have their origin on the surface: 0 = top of the board or the water line.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pose import smooth, TAU
from clips_author import clip, H, B, breathe, on_ground
from clips_fight import act
from clips_hurt import EASY, hand, both
from clips_climb import F, PRONE
from clips_small import stand, lay

def foot(sg, x, y, z, yaw=12, pitch=0, roll=0): return (sg * x, y, z, yaw, pitch, roll)
def hands(l, r): return {**hand('lh', *l), **hand('rh', *r)}
OUT = ((.400, -.300, .130), (.15, -.45, .85), (-.35, -.90, .05), (.70, -.60, -.40))          # arms a little out, for balance
WIDE = ((.520, -.140, .060), (.75, -.20, .60), (-.10, -.98, .10), (.55, -.75, -.40))

# ================================================================ keeping a football in the air
READY = dict(EASY, pel=(0, -.055, 0), pelr=(5, 0, 0), chest=(7, 0, 0), head=(2, 0, 0), lf=foot(1, .165, 0, .03), rf=foot(-1, .170, 0, -.04, 16), **hands(OUT, OUT))
@clip
def ball_ready():
    """waits in the circle, light on the feet, eyes on the ball"""
    T = 1.3; c = act('ball_ready', T, READY, loop=True, fps=16); c.osc('pel', (.014, 0, 0), 1); c.osc('pel', (0, .013, 0), 2, .1); c.osc('chest', (0, 3, 0), 1, .1); c.osc('lh', (.01, .014, .01), 2, .1); c.osc('rh', (.01, .014, .01), 2, .3)
    for f, ph in (('lf', 0.), ('rf', .5)): c.add(f, lambda t, ph=ph: np.stack([0 * t, 0 * t, 0 * t, 0 * t, 11 * np.maximum(0, np.sin(TAU * (t / T + ph))), 0 * t], -1))
    return c
def _touch(name, T, hit, *keys, **kw): c = act(name, T, READY, *keys, fps=30, **kw); c.meta['hit'] = hit; return c
@clip
def ball_foot():
    """soft kick with the instep, straight up"""
    c = _touch('ball_foot', .72, .30, (.16, dict(pel=(.050, -.045, -.010), pelr=(2, -6, 0), chest=(8, 4, 0), head=(16, 0, 0), **hands(((.460, -.230, .10), (.55, -.35, .75), (-.2, -.97, .1), (.6, -.7, -.4)), ((.420, -.250, .02), (.4, -.5, .7), (-.3, -.95, 0), (.7, -.6, -.4))))),
        (.30, dict(pel=(.060, -.030, -.025), pelr=(-7, 5, -2), chest=(12, -8, 2), head=(20, 0, 0), **hands(((.500, -.200, .20), (.6, -.2, .75), (-.2, -.97, .1), (.6, -.7, -.4)), ((.480, -.250, -.12), (.6, -.5, .3), (-.3, -.95, 0), (.7, -.5, -.5))))), (.46, dict(pel=(.040, -.040, -.010), pelr=(0, 2, 0), chest=(8, -2, 0), head=(4, 0, 0))))
    c.ch['rf'] = F((0, READY['rf']), (.10, (-.165, .03, -.08, 14, 26, 0)), (.20, (-.135, .20, .10, 6, 22, 0)), (.30, (-.110, .40, .46, 2, 8, 0)), (.38, (-.115, .36, .42, 3, 6, 0)), (.52, (-.150, .08, .06, 12, 4, 0)), (.62, READY['rf']), (.72, READY['rf'])); return c
@clip
def ball_inside():
    """the ball falls short: inside of the foot, the knee turned out"""
    c = _touch('ball_inside', .72, .30, (.16, dict(pel=(.060, -.050, 0), pelr=(4, 6, 0), chest=(10, -6, 0), head=(20, -4, 0))), (.30, dict(pel=(.075, -.040, 0), pelr=(2, 10, -4), chest=(16, -10, 4), head=(26, -6, 0), **hands(WIDE, WIDE))), (.46, dict(pel=(.045, -.045, 0), pelr=(3, 4, 0), chest=(9, -4, 0), head=(6, 0, 0))))
    c.ch['rf'] = F((0, READY['rf']), (.12, (-.180, .05, -.05, 30, 18, 0)), (.30, (-.060, .50, .20, 66, 0, -38)), (.38, (-.070, .47, .19, 62, 0, -34)), (.54, (-.165, .06, 0, 26, 6, 0)), (.64, READY['rf']), (.72, READY['rf'])); c.k('rfk', (0, (0,)), (.30, (48,)), (.40, (44,)), (.60, (0,)), (.72, (0,))); return c
@clip
def ball_knee():
    """the thigh goes up under the ball"""
    c = _touch('ball_knee', .72, .30, (.16, dict(pel=(.045, -.050, -.010), pelr=(0, -3, 0), chest=(6, 0, 0), head=(14, 0, 0))), (.30, dict(pel=(.055, -.015, -.040), pelr=(-10, 3, 0), chest=(6, -4, 0), head=(18, 0, 0), **hands(WIDE, WIDE))), (.46, dict(pel=(.035, -.040, -.015), pelr=(0, 0, 0), chest=(8, 0, 0), head=(2, 0, 0))))
    c.ch['rf'] = F((0, READY['rf']), (.10, (-.160, .04, -.05, 12, 20, 0)), (.30, (-.110, .50, .19, 4, 30, 0)), (.38, (-.112, .46, .19, 4, 28, 0)), (.54, (-.155, .06, .02, 12, 8, 0)), (.63, READY['rf']), (.72, READY['rf'])); return c
@clip
def ball_chest():
    """takes it on the chest, leaning back, lets it drop"""
    return _touch('ball_chest', .85, .34, (.18, dict(pel=(0, -.110, .030), pelr=(0, 0, 0), chest=(-8, 0, 0), head=(4, 0, 0), **hands(WIDE, WIDE))), (.34, dict(pel=(0, -.070, .070), pelr=(-9, 0, 0), chest=(-20, 0, 0), head=(16, 0, 0), shl=(4, -10), shr=(4, -10), **hands(((.560, -.120, -.02), (.8, -.1, .5), (-.1, -.99, 0), (.4, -.8, -.4)), ((.560, -.120, -.02), (.8, -.1, .5), (-.1, -.99, 0), (.4, -.8, -.4))))),
        (.46, dict(pel=(0, -.130, .040), pelr=(-3, 0, 0), chest=(-6, 0, 0), head=(26, 0, 0))), (.66, dict(pel=(0, -.070, .010), pelr=(4, 0, 0), chest=(8, 0, 0), head=(12, 0, 0))))
@clip
def ball_head():
    """a small jump, the forehead meets the ball"""
    c = _touch('ball_head', .80, .36, (.18, dict(pel=(0, -.170, .010), pelr=(10, 0, 0), chest=(4, 0, 0), head=(-20, 0, 0), **hands(((.330, -.380, -.06), (.2, -.8, .5), (-.6, -.7, -.3), (.7, -.4, -.6)), ((.330, -.380, -.06), (.2, -.8, .5), (-.6, -.7, -.3), (.7, -.4, -.6))))), (.30, dict(pel=(0, .070, .010), pelr=(-3, 0, 0), chest=(-12, 0, 0), head=(-24, 0, 0))),
        (.36, dict(pel=(0, .095, .030), pelr=(2, 0, 0), chest=(4, 0, 0), head=(-4, 0, 0), **hands(((.420, -.180, .20), (.3, .1, .95), (-.3, -.95, 0), (.7, -.6, -.3)), ((.420, -.180, .20), (.3, .1, .95), (-.3, -.95, 0), (.7, -.6, -.3))))), (.44, dict(pel=(0, .060, .035), pelr=(6, 0, 0), chest=(12, 0, 0), head=(14, 0, 0))), (.56, dict(pel=(0, -.120, .010), pelr=(8, 0, 0), chest=(10, 0, 0), head=(-2, 0, 0))))
    for f, sg, a in (('lf', 1, READY['lf']), ('rf', -1, READY['rf'])): c.ch[f] = F((0, a), (.20, a), (.27, (a[0], .0, a[2], a[3], 32, 0)), (.36, (a[0], .085, a[2] - .04, a[3], 34, 0)), (.46, (a[0], .03, a[2] - .01, a[3], 18, 0)), (.52, a), (.80, a))
    return c

# ================================================================ volleyball
VOL = dict(EASY, pel=(0, -.150, -.030), pelr=(20, 0, 0), chest=(12, 0, 0), head=(-6, 0, 0), lf=foot(1, .250, 0, .06, 14, 6), rf=foot(-1, .250, 0, -.08, 16, 8), **both(((.170, -.300, .330), (-.10, .05, 1), (-.75, .60, .05), (.72, -.62, -.30))))
@clip
def vol_ready():
    """low on the sand, weight on the balls of the feet, hands before the knees"""
    T = 1.5; c = act('vol_ready', T, VOL, loop=True, fps=16); c.osc('pel', (.030, 0, 0), 1); c.osc('pel', (0, .014, 0), 2, .1); c.osc('pelr', (0, 3, 1), 1, .05); c.osc('lh', (.012, .015, .01), 2, .1); c.osc('rh', (.012, .015, .01), 2, .3); return c
def _vol(name, T, hit, *keys, **kw): c = act(name, T, VOL, *keys, fps=30, **kw); c.meta['hit'] = hit; return c
@clip
def vol_bump():
    """both forearms together, the legs lift the ball"""
    P = lambda y, z: both(((.020, y, z), (-.08, -.42, .90), (-.72, .66, .20), (.55, -.60, .10))); return _vol('vol_bump', .85, .36, (.18, dict(pel=(0, -.230, -.02), pelr=(24, 0, 0), chest=(16, 0, 0), head=(-10, 0, 0), shl=(4, 14), shr=(4, 14), **P(-.360, .430))), (.36, dict(pel=(0, -.110, .02), pelr=(14, 0, 0), chest=(8, 0, 0), head=(-14, 0, 0), shl=(8, 16), shr=(8, 16), **P(-.200, .520))), (.50, dict(pel=(0, -.080, .02), pelr=(10, 0, 0), chest=(6, 0, 0), head=(-20, 0, 0), **P(-.130, .530))))
@clip
def vol_set():
    """fingertips over the forehead"""
    P = lambda y, z, x=.095: both(((x, y, z), (-.32, .90, .15), (-.30, .10, .95), (.85, -.40, .20))); return _vol('vol_set', .90, .38, (.20, dict(pel=(0, -.150, 0), pelr=(6, 0, 0), chest=(-4, 0, 0), head=(-26, 0, 0), shl=(12, 0), shr=(12, 0), **P(.170, .230))), (.32, dict(pel=(0, -.110, 0), pelr=(3, 0, 0), chest=(-8, 0, 0), head=(-34, 0, 0), **P(.200, .200))), (.38, dict(pel=(0, -.050, .01), pelr=(2, 0, 0), chest=(-8, 0, 0), head=(-34, 0, 0), **P(.290, .230))), (.50, dict(pel=(0, .010, .02), pelr=(2, 0, 0), chest=(-6, 0, 0), head=(-32, 0, 0), shl=(16, 0), shr=(16, 0), **P(.470, .260, .14))))
@clip
def vol_spike():
    """two steps, up, the right hand hits from above"""
    T = 1.30; c = _vol('vol_spike', T, .66, (.30, dict(pel=(0, -.230, .02), pelr=(26, -10, 0), chest=(10, -6, 0), head=(-26, 0, 0), **hands(((.330, -.420, -.22), (.2, -.8, -.5), (-.6, -.3, -.7), (.7, -.2, -.7)), ((.330, -.420, -.22), (.2, -.8, -.5), (-.6, -.3, -.7), (.7, -.2, -.7))))), (.46, dict(pel=(0, .080, .06), pelr=(4, -18, 0), chest=(-10, -14, 0), head=(-34, 0, 0), **hands(((.190, .260, .340), (-.1, .9, .4), (-.2, -.4, .9), (.8, -.4, -.1)), ((.420, .120, -.05), (.1, .9, -.3), (-.2, .3, .9), (.9, -.1, -.3))))),
        (.58, dict(pel=(0, .300, .08), pelr=(-4, -22, 0), chest=(-16, -20, 0), head=(-30, 0, 0), shr=(18, -8), **hands(((.230, .330, .320), (-.1, .95, .3), (-.2, -.4, .9), (.8, -.4, -.1)), ((.350, .240, -.12), (-.2, .7, -.6), (-.1, .5, .85), (.9, .2, -.2))))), (.66, dict(pel=(0, .330, .10), pelr=(6, 8, 0), chest=(6, 14, 0), head=(-26, 0, 0), shr=(22, 6), **hands(((.330, .020, .240), (.1, .2, .95), (-.5, -.8, .1), (.8, -.5, -.2)), ((.170, .610, .150), (-.05, .96, .25), (.0, -.25, .96), (.9, -.2, .2))))),
        (.76, dict(pel=(0, .240, .11), pelr=(12, 16, 0), chest=(20, 18, 0), head=(-6, 0, 0), **hands(((.300, -.200, .060), (.2, -.5, .8), (-.6, -.7, 0), (.8, -.4, -.4)), ((.060, .060, .520), (-.1, -.1, 1), (0, -.99, .1), (.85, -.4, 0))))), (.94, dict(pel=(0, -.190, .08), pelr=(22, 6, 0), chest=(18, 6, 0), head=(-10, 0, 0), **hands(((.300, -.330, .160), (.1, -.6, .8), (-.7, -.6, 0), (.75, -.5, -.4)), ((.120, -.360, .340), (-.1, -.7, .7), (-.6, -.6, .3), (.8, -.5, -.2))))))
    for f, sg, a in (('lf', 1, VOL['lf']), ('rf', -1, VOL['rf'])): c.ch[f] = F((0, a), (.06 if sg > 0 else .14, a), (.16 if sg > 0 else .24, (sg * .17, .07, 0, 12, 18, 0)), (.26 if sg > 0 else .32, (sg * .15, 0, .06, 12, 0, 0)), (.40, (sg * .15, 0, .05, 12, 26, 0)), (.50, (sg * .14, .16, .0, 12, 40, 0)), (.62, (sg * .13, .33, -.16, 12, 46, 0)), (.76, (sg * .14, .22, -.02, 12, 30, 0)), (.86, (sg * .19, .02, .04, 13, 10, 0)), (.92, (sg * .21, 0, .04, 13, 0, 0)), (T, a))
    return c
@clip
def vol_serve():
    """throws the ball up with the left hand and hits it over the net with the right one"""
    T = 1.60; S = dict(EASY, pel=(0, -.030, 0), pelr=(2, -14, 0), chest=(2, 0, 0), head=(0, 0, 0), lf=foot(1, .110, 0, .20, 4), rf=foot(-1, .150, 0, -.18, 34), **hands(((.080, -.170, .360), (-.1, .1, 1), (0, 1, 0), (.7, -.7, -.1)), ((.130, -.150, .330), (-.4, .2, .9), (-.7, -.6, .3), (.8, -.6, -.1)))); c = act('vol_serve', T, S, (.34, dict(pel=(0, -.090, -.02), pelr=(10, -18, 0), chest=(8, 0, 0), head=(6, 0, 0), **hand('lh', (.110, -.340, .360), (0, -.1, 1), (0, 1, 0), (.7, -.7, -.1)))),
        (.56, dict(pel=(0, -.010, .02), pelr=(0, -26, 0), chest=(-8, -12, 0), head=(-34, 0, 0), shl=(14, 0), **hands(((.120, .400, .330), (0, .8, .6), (0, .5, .85), (.8, -.5, .1)), ((.420, .060, -.08), (.1, .9, -.3), (-.2, .3, .9), (.9, -.2, -.3))))), (.80, dict(pel=(0, -.050, -.03), pelr=(-4, -30, 0), chest=(-14, -18, 0), head=(-34, 0, 0), **hands(((.190, .340, .330), (0, .9, .4), (-.2, -.3, .9), (.8, -.5, .1)), ((.380, .200, -.16), (-.2, .7, -.6), (-.1, .5, .85), (.9, .1, -.3))))),
        (.94, dict(pel=(0, .010, .10), pelr=(6, 4, 0), chest=(4, 12, 0), head=(-24, 0, 0), shr=(20, 6), **hands(((.330, .020, .180), (.1, .1, 1), (-.5, -.8, .1), (.8, -.5, -.2)), ((.160, .600, .170), (-.05, .96, .25), (0, -.25, .96), (.9, -.2, .2))))), (1.08, dict(pel=(0, -.040, .16), pelr=(12, 16, 0), chest=(18, 18, 0), head=(-6, 0, 0), **hand('rh', (.040, .020, .520), (-.1, -.1, 1), (0, -.99, .1), (.85, -.4, 0)))), (1.30, dict(pel=(0, -.030, .10), pelr=(8, 4, 0), chest=(8, 4, 0), head=(-4, 0, 0), **hand('rh', (.130, -.380, .260), (0, -.8, .6), (-.6, -.6, .2), (.8, -.5, -.3)))), fps=30)
    c.ch['rf'] = F((0, S['rf']), (.92, S['rf']), (1.02, (-.145, .05, .02, 24, 26, 0)), (1.16, (-.150, 0, .30, 14, 0, 0)), (T, (-.150, 0, .30, 14, 0, 0))); c.ch['pel'][-1] = (T, np.array([0, -.030, .10])); c.meta['hit'] = .94; c.meta['toss'] = .50; return c

# ================================================================ matkot: thumb up, the face of the racket looks where the palm looks (thing `matka`: the blade lies between thumb and fingers)
MATP = lambda x, y, z, f, p, e=(.70, -.70, -.15): hand('rh', (x, y, z), f, p, e)
MAT = dict(EASY, pel=(0, -.110, -.010), pelr=(13, 0, 0), chest=(9, 0, 0), head=(-2, 0, 0), lf=foot(1, .215, 0, .08, 12, 4), rf=foot(-1, .215, 0, -.07, 18, 6), rhs=25.0, **hand('lh', (.270, -.250, .260), (-.1, .1, 1), (-.7, -.7, 0), (.72, -.62, -.30)), **MATP(.170, -.220, .340, (-.25, .30, .92), (-.95, .10, -.28)))
@clip
def mat_ready():
    """knees bent, the racket before the chest"""
    T = 1.1; c = act('mat_ready', T, MAT, loop=True, fps=16); c.osc('pel', (.028, 0, 0), 1); c.osc('pel', (0, .016, 0), 2, .1); c.osc('pelr', (0, 4, 1), 1, .05); c.osc('rh', (.012, .012, .008), 2, .2); c.osc('lh', (.012, .012, .01), 2, .1); return c
def _mat(name, T, hit, *keys): c = act(name, T, MAT, *keys, fps=30); c.meta['hit'] = hit; return c
@clip
def mat_fore():
    """forehand: short and hard, from the right"""
    return _mat('mat_fore', .52, .20, (.10, dict(pel=(-.030, -.120, -.030), pelr=(10, -18, 0), chest=(6, -14, 0), head=(0, 8, 0), **MATP(.400, -.170, .080, (.72, .35, .20), (-.20, -.05, .98)))), (.20, dict(pel=(.010, -.110, .030), pelr=(12, 8, 0), chest=(10, 8, 0), head=(0, 0, 0), shr=(4, 12), **MATP(.330, -.060, .450, (.55, .38, .74), (-.80, .0, .60)))), (.30, dict(pel=(.020, -.110, .030), pelr=(13, 14, 0), chest=(12, 14, 0), head=(0, -4, 0), **MATP(.090, .030, .480, (-.15, .55, .82), (-.97, .10, -.20)))))
@clip
def mat_back():
    """backhand: from the left, the back of the hand leads"""
    return _mat('mat_back', .52, .20, (.10, dict(pel=(.030, -.120, -.030), pelr=(10, 18, 0), chest=(6, 14, 0), head=(0, -8, 0), **MATP(-.100, -.150, .260, (-.80, .25, .50), (-.52, .0, -.85), (.80, -.55, .10)))), (.20, dict(pel=(-.010, -.110, .030), pelr=(12, -4, 0), chest=(10, -4, 0), head=(0, 0, 0), shr=(4, 10), **MATP(.070, -.060, .470, (-.42, .35, .84), (-.90, .05, -.45), (.85, -.50, .10)))), (.30, dict(pel=(-.020, -.110, .030), pelr=(13, -12, 0), chest=(12, -12, 0), head=(0, 4, 0), **MATP(.360, .010, .400, (.40, .45, .80), (-.90, .10, .40), (.80, -.60, -.05)))))
@clip
def mat_low():
    """a low ball, taken from under the knee"""
    return _mat('mat_low', .60, .22, (.10, dict(pel=(-.040, -.220, .0), pelr=(24, -14, 0), chest=(16, -8, 0), head=(-10, 4, 0), **MATP(.360, -.440, .120, (.45, -.80, .20), (-.45, -.05, .88)))), (.22, dict(pel=(0, -.230, .040), pelr=(26, 4, 0), chest=(18, 4, 0), head=(-14, 0, 0), shr=(0, 14), **MATP(.270, -.360, .420, (.35, -.35, .86), (-.80, .30, .50)))), (.36, dict(pel=(.010, -.160, .030), pelr=(16, 8, 0), chest=(12, 8, 0), head=(-6, 0, 0), **MATP(.140, -.060, .480, (-.10, .55, .82), (-.98, .10, -.10)))))

# ================================================================ on a board: origin = top of the board
def _prone(name, T, **kw):
    c = act(name, T, dict(EASY, pel=(0, -.775, -.10), pelr=(86, 0, 0), chest=(-26, 0, 0), headref=1.0, head=(-10, 0, 0), lf=(.110, .0, -1.075, 6, 84, 0), rf=(-.110, .0, -1.075, 6, 84, 0), lfk=0.0, rfk=0.0), loop=True, **kw); c.ground = on_ground(lambda t: np.ones_like(t), .014, 5, [B[n] for n in ('pelvis', 'thighL', 'thighR')]); return c
@clip
def surf_paddle():
    """flat on the board, the chest lifted, one arm after the other through the water"""
    T = 1.7; c = _prone('surf_paddle', T, fps=20, frame={'lh': 'up', 'rh': 'up', 'lhe': 'world', 'rhe': 'world'}); c.osc('pelr', (0, 0, 5), 1, .05); c.osc('chest', (0, 5, 0), 1, .1)
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)):
        K = [(0., (.200, -.050, .500), (0, -.25, .97), (0, -1, -.2)), (.16, (.240, -.330, .420), (0, -.85, .5), (0, -.4, -.9)), (.34, (.280, -.480, .080), (0, -1, 0), (0, 0, -1)), (.52, (.310, -.300, -.320), (0, -.7, -.7), (0, .6, -.8)), (.66, (.460, -.060, -.240), (.3, -.7, -.1), (-.5, 0, -.9)), (.82, (.470, .020, .180), (.2, -.4, .9), (-.3, -.9, -.3)), (1., (.200, -.050, .500), (0, -.25, .97), (0, -1, -.2))]
        q = sorted(((k + ph) % 1.0, i) for i, (k, *_) in enumerate(K[:-1])); q = q + [(q[0][0] + 1, q[0][1])] if q[0][0] == 0 else q
        for j, e in ((1, ''), (2, 'f'), (3, 'p')): c.ch[h + e] = [(k * T, np.array([sg * K[i][j][0], *K[i][j][1:]], float)) for k, i in q if k < 1] + ([(T, np.array([sg * K[q[0][1]][j][0], *K[q[0][1]][j][1:]], float))] if q[0][0] == 0 else [])
        c.k(h + 'e', (sg * .90, .40, .0))
    return c
SITB = dict(EASY, pel=(0, -.795, 0), pelr=(-4, 0, 0), chest=(14, 0, 0), headref=1.0, head=(0, 0, 0), lf=(.330, -.420, .130, 18, 24, 0), rf=(-.330, -.420, .130, 18, 24, 0), lfk=30.0, rfk=30.0)
@clip
def surf_sit():
    """astride on the board behind the waves, the legs in the water, looks for the next one"""
    T = 4.2; c = act('surf_sit', T, SITB, loop=True, fps=16, frame={'lh': 'pelvis', 'rh': 'pelvis'}); lay(c, 'lh', (.200, .070, .300), (-.30, -.25, .92), (-.15, -.97, -.2), (.85, -.10, -.50)); lay(c, 'rh', (.190, .070, .280), (-.30, -.25, .92), (-.15, -.97, -.2), (.85, -.10, -.50)); breathe(c, 1, 1.2)
    c.osc('head', (1, 20, 0), 1, .1); c.osc('chest', (0, 6, 1), 1, .05); c.osc('pelr', (1.5, 0, 2), 1, .2); c.osc('lf', (.02, .02, .06, 0, 10, 0), 2, .1); c.osc('rf', (-.02, .02, .06, 0, 10, 0), 2, .6); return c
RIDE = dict(EASY, pel=(.050, -.270, .02), pelr=(16, -66, 0), chest=(14, 22, 0), headref=1.0, head=(4, -8, 0), lf=(-.010, 0, .330, -62, 0, 0), rf=(-.010, 0, -.400, 78, 0, 0), lfk=0.0, rfk=0.0, lh=(.20, -.10, .60), lhf=(.10, -.10, 1), lhp=(-.1, -1, 0), lhe=(.5, -.6, -.1), rh=(-.42, -.06, -.36), rhf=(-.70, .05, -.70), rhp=(.0, -1, 0), rhe=(-.5, -.7, .1), frame={'lh': 'up', 'rh': 'up', 'lhe': 'world', 'rhe': 'world'})
@clip
def surf_ride():
    """sideways on the board, left foot in front, the arms look for balance"""
    T = 2.4; c = act('surf_ride', T, RIDE, loop=True, fps=20); c.osc('pel', (.020, 0, .015), 1); c.osc('pel', (0, .030, 0), 2, .1); c.osc('pelr', (3, 5, 0), 1, .1); c.osc('chest', (3, 6, 3), 1, .2); c.osc('lh', (.02, .06, .02), 1, .15); c.osc('rh', (.03, .07, .02), 1, .6); return c
@clip
def surf_up():
    """the hands push, the feet come under the body in one go"""
    T = 1.0; P = dict(pel=(0, -.700, -.10), pelr=(86, 0, 0), chest=(-26, 0, 0), headref=1.0, head=(-10, 0, 0), lf=(.110, .0, -1.075, 6, 84, 0), rf=(-.110, .0, -1.075, 6, 84, 0)); c = act('surf_up', T, dict(RIDE, frame={}), (.24, dict(pel=(0, -.610, -.06), pelr=(76, 0, 0), chest=(-30, 0, 0), head=(-8, 0, 0))), (.44, dict(pel=(.01, -.370, .02), pelr=(58, -26, 0), chest=(4, 6, 0), head=(-4, 0, 0))), (.62, dict(pel=(.040, -.420, .03), pelr=(34, -54, 0), chest=(20, 16, 0), head=(2, -4, 0))), start=P, fps=30, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'})
    c.ch['lf'] = F((0, P['lf']), (.26, P['lf']), (.44, (.06, .16, -.30, -20, 40, 0)), (.56, (-.010, .02, .300, -62, 0, 0)), (.60, RIDE['lf']), (T, RIDE['lf'])); c.ch['rf'] = F((0, P['rf']), (.24, P['rf']), (.40, (-.05, .10, -.62, 50, 40, 0)), (.50, (-.010, .01, -.400, 78, 0, 0)), (.55, RIDE['rf']), (T, RIDE['rf']))
    for h, sg in (('lh', 1), ('rh', -1)):
        c.frame[h + '2'] = 'up'; c.ch[h] = F((0, (sg * .240, .045, .190)), (T, (sg * .240, .045, .190))); c.ch[h + 'f'] = F((0, (sg * .05, -.02, 1)), (T, (sg * .05, -.02, 1))); c.ch[h + 'p'] = F((0, (0, -1, 0)), (T, (0, -1, 0))); c.ch[h + 'e'] = F((0, (sg * .6, .45, -.65)), (.45, (sg * .6, .45, -.65)), (.62, (sg * .55, -.6, 0)), (T, RIDE[h + 'e'])); c.ch[h + '2'] = F((0, RIDE[h]), (T, RIDE[h])); c.ch[h + '2f'] = F((0, RIDE[h + 'f']), (T, RIDE[h + 'f'])); c.ch[h + '2p'] = F((0, RIDE[h + 'p']), (T, RIDE[h + 'p'])); c.ch[h + 'm'] = F((0, (0,)), (.40 if sg > 0 else .46, (0,)), (.66, (1,)), (T, (1,)))
    return c
@clip
def surf_fall():
    """the board slips away under him: backwards into the water, arms in the air"""
    T = .95; c = act('surf_fall', T, dict(RIDE, frame={}), (.18, dict(pel=(.090, -.200, -.02), pelr=(0, -62, 8), chest=(-6, 20, 0), head=(0, -10, 0), lh=(.10, .34, .52), rh=(-.40, .30, -.30))), (.42, dict(pel=(.420, -.300, -.10), pelr=(-28, -64, 10), chest=(6, 10, 0), head=(8, -10, 0), lh=(.06, .46, .40), rh=(-.46, .34, -.10))), (.70, dict(pel=(.780, -.820, -.18), pelr=(-52, -66, 6), chest=(16, 0, 0), head=(20, -10, 0))), (T, dict(pel=(.900, -1.700, -.20), pelr=(-60, -66, 0), chest=(20, 0, 0), head=(24, -10, 0), lh=(.10, .50, .30), rh=(-.40, .44, .0))), fps=24, frame={'lh': 'up', 'rh': 'up', 'lhe': 'world', 'rhe': 'world'})
    c.ch['lf'] = F((0, RIDE['lf']), (.16, (-.04, .06, .34, -62, 0, 0)), (.42, (-.14, .30, .36, -60, -20, 0)), (.70, (.16, .02, .26, -60, -40, 0)), (T, (.20, -.90, .20, -60, -40, 0))); c.ch['rf'] = F((0, RIDE['rf']), (.20, (.0, .02, -.40, 78, -10, 0)), (.42, (-.06, .22, -.34, 78, -20, 0)), (.70, (.20, .0, -.30, 70, -40, 0)), (T, (.24, -.90, -.26, 70, -40, 0))); return c

# ================================================================ in the water: origin = the water line
@clip
def swim_crawl():
    """crawl, the face half in the water, breathes to the left"""
    T = 1.8; c = act('swim_crawl', T, dict(EASY, pel=(0, -1.060, 0), pelr=(84, 0, 0), chest=(-6, 0, 0), headref=.6, head=(6, 0, 0), lf=(.09, -.10, -.86, 4, 88, 0), rf=(-.09, -.10, -.86, 4, 88, 0)), loop=True, fps=20, frame={'lh': 'up', 'rh': 'up', 'lhe': 'world', 'rhe': 'world'}); w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c.add('pelr', lambda t: np.stack([0 * t, 0 * t, 24 * w(t, 1, .02)], -1)); c.add('head', lambda t: np.stack([0 * t, 34 * np.maximum(0, w(t, 1, -.10)) ** 2, 0 * t], -1))
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, .5)):
        K = [(0., (.150, -.040, .560), (0, -.2, .98), (0, -1, -.2)), (.18, (.170, -.330, .380), (-.1, -.85, .5), (0, -.4, -.9)), (.36, (.120, -.460, .020), (-.2, -1, 0), (0, 0, -1)), (.52, (.260, -.230, -.420), (.1, -.5, -.85), (-.2, .8, -.6)), (.66, (.360, .130, -.250), (.2, -.8, .2), (-.5, .2, -.85)), (.82, (.320, .200, .200), (0, -.5, .85), (-.2, -.8, -.5))]
        q = sorted(((k + ph) % 1.0, i) for i, (k, *_) in enumerate(K)); q0 = q[0][0] == 0
        for j, e in ((1, ''), (2, 'f'), (3, 'p')): c.ch[h + e] = [(k * T, np.array([sg * K[i][j][0], *K[i][j][1:]], float)) for k, i in q] + ([(T, np.array([sg * K[q[0][1]][j][0], *K[q[0][1]][j][1:]], float))] if q0 else [])
        c.k(h + 'e', (sg * .65, .75, .10))
    for f, ph in (('lf', 0.), ('rf', .5)): c.add(f, lambda t, ph=ph: np.stack([0 * t, .11 * w(t, 3, ph), 0 * t, 0 * t, -10 * w(t, 3, ph + .1), 0 * t], -1))
    return c
@clip
def swim_breast():
    """breaststroke, the head over the water"""
    T = 1.9; c = act('swim_breast', T, dict(EASY, pel=(0, -1.130, 0), pelr=(72, 0, 0), chest=(-10, 0, 0), headref=1.0, head=(4, 0, 0)), loop=True, fps=20, frame={'lh': 'up', 'rh': 'up', 'lhe': 'world', 'rhe': 'world'}); w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c.add('pel', lambda t: np.stack([0 * t, .030 * w(t, 1, .05), 0 * t], -1)); c.add('chest', lambda t: np.stack([-9 * np.maximum(0, w(t, 1, 0)), 0 * t, 0 * t], -1))
    for h, sg in (('lh', 1), ('rh', -1)):
        for e, j in (('', 1), ('f', 2), ('p', 3)): c.ch[h + e] = [(k * T, np.array([sg * v[j - 1][0], *v[j - 1][1:]], float)) for k, *v in [(0., (.060, -.130, .540), (0, -.05, 1), (-.1, -1, 0)), (.22, (.400, -.190, .400), (.5, -.2, .85), (.5, -.7, -.5)), (.40, (.330, -.330, .160), (.1, -.7, .7), (-.3, -.4, -.85)), (.54, (.090, -.280, .240), (-.3, .1, .95), (-.6, -.75, 0)), (.76, (.050, -.150, .520), (0, 0, 1), (-.1, -1, 0)), (1., (.060, -.130, .540), (0, -.05, 1), (-.1, -1, 0))]]
        c.k(h + 'e', (sg * .85, -.10, .20))
    for f, sg in (('lf', 1), ('rf', -1)): c.ch[f] = [(k * T, np.array([sg * x, y, z, a, p, 0], float)) for k, x, y, z, a, p in [(0., .10, -.34, -.80, 6, 84), (.30, .10, -.32, -.78, 6, 84), (.50, .16, -.30, -.40, 30, 60), (.60, .34, -.36, -.42, 60, 40), (.72, .40, -.38, -.64, 40, 60), (.84, .16, -.36, -.80, 10, 84), (1., .10, -.34, -.80, 6, 84)]]; c.k(f + 'k', 30.0)
    return c
@clip
def swim_tread():
    """upright in deep water, the hands scull"""
    T = 1.7; c = act('swim_tread', T, dict(EASY, pel=(0, -1.600, 0), pelr=(12, 0, 0), chest=(2, 0, 0), head=(-4, 0, 0)), loop=True, fps=16, frame={'lh': 'up', 'rh': 'up'}); w = lambda t, n, ph=0: np.sin(TAU * (n * t / T + ph)); c.add('pel', lambda t: np.stack([0 * t, .035 * w(t, 2), 0 * t], -1)); c.osc('head', (0, 9, 0), 1)
    for h, sg, ph in (('lh', 1, 0.), ('rh', -1, 0.)): lay(c, h, (.400, -.090, .300), (.25, 0, .97), (0, -1, 0), (.7, -.7, -.2)); c.add(h, lambda t, sg=sg: np.stack([sg * .15 * w(t, 2), .02 * w(t, 4), .03 * w(t, 2, .2)], -1)); c.add(h + 'p', lambda t, sg=sg: np.stack([sg * .5 * w(t, 2, .25), 0 * t, 0 * t], -1))
    for f, sg, ph in (('lf', 1, 0.), ('rf', -1, .5)): c.k(f, (sg * .20, -1.420, .02, 14, 40, 0)); c.add(f, lambda t, sg=sg, ph=ph: np.stack([sg * .10 * w(t, 1, ph), .13 * np.maximum(0, w(t, 1, ph)), .20 * w(t, 1, ph + .25), 0 * t, 14 * w(t, 1, ph + .3), 0 * t], -1))
    return c

# ================================================================ things of the beach
@clip
def lounge():
    """on a lounger with its back up (seat .33 m, hinge .36 m behind the middle), one arm behind the head"""
    T = 4.6; c = act('lounge', T, dict(EASY, pel=(0, -.495, -.190), pelr=(-64, 0, 0), chest=(14, 0, 0), headref=1.0, head=(-26, 0, 0), lf=(.110, .345, .700, 22, -56, 0), rf=(-.120, .345, .660, 26, -54, 0), lfk=6.0, rfk=10.0), loop=True, fps=14, frame={'lh': 'chest', 'rh': 'head'}); lay(c, 'lh', (.060, -.330, .190), (-.75, -.60, .10), (-.25, -.10, -.95), (.90, -.20, -.35)); lay(c, 'rh', (.090, .040, -.115), (-.92, .20, -.25), (.10, .15, 1), (.95, .15, -.10)); breathe(c, 1, 1.5); c.osc('head', (1, 8, 0), 1, .2); return c
@clip
def fish_hold():
    """the rod in both hands, the tip over the water"""
    T = 5.0; c = stand('fish_hold', T, (0, dict(pel=(.020, -.010, 0), pelr=(1, 0, -2), chest=(5, 0, 1), head=(3, 0, 0))), fps=14, frame={'lh': 'chest', 'rh': 'chest'}, grip=('rh',)); lay(c, 'lh', (.030, -.230, .420), (-.75, .20, .60), (-.30, .90, -.25), (.70, -.70, -.05)); c.k('rh', (-.110, -.360, .240)); c.k('rha', (.10, .52, .85)); c.k('rhp', (.95, -.10, -.15)); c.k('rhe', (-.70, -.60, -.40)); breathe(c, 1, 1.2); c.osc('head', (2, 10, 0), 1, .1); c.osc('rh', (0, .008, .004), 2); c.osc('lh', (0, .010, .004), 2)
    c.prop = dict(kind='rod', bone='handR', length=3.4); return c
@clip
def fish_cast():
    """swings the rod back over the right shoulder and throws the line far out"""
    T = 1.7; R = lambda p, a, q=(.95, -.10, -.15), e=(-.70, -.60, -.40): dict(rh=p, rha=a, rhp=q, rhe=e); c = act('fish_cast', T, dict(EASY, pel=(.020, -.010, 0), chest=(5, 0, 0), **hand('lh', (.030, -.230, .420), (-.75, .20, .60), (-.30, .90, -.25), (.70, -.70, -.05)), **R((-.110, -.360, .240), (.10, .52, .85))), (.55, dict(pel=(-.050, -.050, -.060), pelr=(-4, -22, 0), chest=(-8, -14, 0), head=(-4, 6, 0), **hand('lh', (-.010, .020, .330), (-.60, .75, .10), (-.70, -.10, -.70), (.75, -.50, .30)), **R((-.230, .180, .100), (.05, .45, -.90), (.95, .10, .1), (-.90, -.30, .1)))),
        (.66, dict(pel=(-.040, -.050, -.040), pelr=(-4, -22, 0), chest=(-10, -14, 0), head=(-4, 6, 0))), (.86, dict(pel=(.040, -.040, .080), pelr=(8, 8, 0), chest=(8, 10, 0), head=(-6, 0, 0), **hand('lh', (-.020, .060, .480), (-.60, .70, .30), (-.70, .30, -.60), (.75, -.50, .30)), **R((-.170, .230, .420), (.05, .92, .40), (.95, .0, -.1), (-.80, -.50, .1)))), (1.02, dict(pel=(.045, -.045, .090), pelr=(12, 14, 0), chest=(12, 12, 0), head=(-10, 0, 0), **hand('lh', (.020, -.120, .520), (-.65, .40, .60), (-.60, .60, -.40), (.75, -.60, .15)), **R((-.100, -.080, .440), (.05, .30, .95)))), fps=24, grip=('rh',))
    c.ch['lf'] = F((0, H), (.60, H), (.74, (.120, .05, .12, 10, 14, 0)), (.88, (.120, 0, .30, 8, 0, 0)), (1.30, (.120, 0, .30, 8, 0, 0)), (1.44, (.125, .04, .12, 10, 10, 0)), (1.58, H), (T, H)); c.prop = dict(kind='rod', bone='handR', length=3.4, time=.02); c.meta['hit'] = .92; return c
def _bar(c, at, f, p, e):
    """both hands hold something that does not move; f = direction of the fingers, or of the bar towards the thumb when they grip"""
    for h, sg in (('lh', 1), ('rh', -1)):
        for k, v in (('', at), ('a' if h in c.grip else 'f', f), ('p', p), ('e', e)): c.k(h + k, (sg * v[0], v[1], v[2]))
        if h in c.grip: c.ch.pop(h + 'f', 0)
    return c
FIX = {'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}
@clip
def gym_pull():
    """pull-up on a bar 2.20 m above the origin of the clip"""
    T = 2.6; lo = dict(pel=(0, .190, -.060), pelr=(2, 0, 0), chest=(-4, 0, 0), head=(-16, 0, 0), lf=(.085, .060, -.330, 6, 52, 0), rf=(-.075, .100, -.380, 6, 56, 0)); hi = dict(pel=(0, .690, -.200), pelr=(-10, 0, 0), chest=(-10, 0, 0), head=(-8, 0, 0), lf=(.085, .580, -.480, 6, 56, 0), rf=(-.075, .620, -.520, 6, 60, 0))
    c = act('gym_pull', T, dict(EASY, headref=.8, **lo), (.18, lo), (.95, hi), (1.20, hi), (2.15, lo), loop=True, fps=16, frame=FIX, grip=('lh', 'rh')); c.ch = {k: [(t, v) for t, v in l if t < T - 1e-6] for k, l in c.ch.items()}
    for k in ('pel', 'pelr', 'chest', 'head', 'lf', 'rf'): c.ch[k] = [(0., np.array(lo[k], float))] + [q for q in c.ch[k] if q[0] > 0] + [(T, np.array(lo[k], float))]
    return _bar(c, (.290, 2.200, 0), (-1, 0, 0), (0, -.30, .95), (.80, -.60, -.10))
@clip
def gym_dip():
    """dips between two bars 1.25 m high, .56 m apart"""
    T = 2.3; lo = dict(pel=(0, .040, -.060), pelr=(24, 0, 0), chest=(4, 0, 0), head=(-14, 0, 0), lf=(.080, .300, -.520, 6, 70, 0), rf=(-.070, .330, -.560, 6, 72, 0)); hi = dict(pel=(0, .350, -.010), pelr=(6, 0, 0), chest=(2, 0, 0), head=(-6, 0, 0), lf=(.080, .560, -.420, 6, 64, 0), rf=(-.070, .590, -.460, 6, 66, 0))
    c = act('gym_dip', T, dict(EASY, headref=.8, **hi), loop=True, fps=16, frame=FIX, grip=('lh', 'rh'))
    for k in ('pel', 'pelr', 'chest', 'head', 'lf', 'rf'): c.ch[k] = [(t, np.array(q[k], float)) for t, q in ((0., hi), (.30, hi), (1.05, lo), (1.20, lo), (1.90, hi), (T, hi))]
    return _bar(c, (.280, 1.250, 0), (0, 0, 1), (0, -1, 0), (.55, .05, -.85))
@clip
def gym_push():
    """push-ups on the ground"""
    T = 1.7; hi = dict(pel=(0, -.500, -.160), pelr=(72, 0, 0), chest=(-2, 0, 0), head=(-16, 0, 0)); lo = dict(pel=(0, -.690, -.120), pelr=(84, 0, 0), chest=(-4, 0, 0), head=(-14, 0, 0))
    c = act('gym_push', T, dict(EASY, headref=0.0, lf=(.085, .0, -.985, 4, 66, 0), rf=(-.085, .0, -.985, 4, 66, 0), lfk=0.0, rfk=0.0, **hi), loop=True, fps=16, frame=FIX)
    for k in ('pel', 'pelr', 'chest', 'head'): c.ch[k] = [(t, np.array(q[k], float)) for t, q in ((0., hi), (.15, hi), (.75, lo), (.90, lo), (1.45, hi), (T, hi))]
    c.hand_floor = True; return _bar(c, (.270, .050, .350), (.08, -.05, 1), (0, -1, -.05), (.75, .20, -.60))
@clip
def yoga_dog():
    """hands and feet on the mat, the hips up"""
    T = 5.0; c = act('yoga_dog', T, dict(EASY, pel=(0, -.115, -.215), pelr=(118, 0, 0), chest=(10, 0, 0), headref=0.0, head=(14, 0, 0), lf=foot(1, .110, 0, -.560, 2, 14), rf=foot(-1, .110, 0, -.560, 2, 14)), loop=True, fps=12, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'})
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .230, .050, .660)); c.k(h + 'f', (0, -.06, 1)); c.k(h + 'p', (0, -1, -.06)); c.k(h + 'e', (sg * .8, .1, -.4))
    c.osc('pel', (0, .012, -.008), 1); c.osc('chest', (2.5, 0, 0), 1, .1); c.hand_floor = True; return c
@clip
def yoga_warrior():
    """long step, the front knee bent, arms level to both sides"""
    T = 5.0; c = act('yoga_warrior', T, dict(EASY, pel=(0, -.300, .060), pelr=(0, -78, 0), chest=(0, 0, 0), head=(0, 0, 0), lf=(.0, 0, .520, 0, 0, 0), rf=(-.0, 0, -.560, 82, 0, 0)), loop=True, fps=12, frame={'lh': 'up', 'rh': 'up', 'lhe': 'world', 'rhe': 'world'})
    c.k('lh', (.02, .06, .84)); c.k('lhf', (0, .02, 1)); c.k('lhp', (0, -1, 0)); c.k('lhe', (.1, -1, 0)); c.k('rh', (-.02, .06, -.84)); c.k('rhf', (0, .02, -1)); c.k('rhp', (0, -1, 0)); c.k('rhe', (-.1, -1, 0)); breathe(c, 1, 1.4); c.osc('lh', (0, .010, 0), 1); c.osc('rh', (0, .010, 0), 1, .2); c.osc('pel', (0, .008, 0), 1); return c
@clip
def yoga_tree():
    """on the left leg, the right sole against the knee, the palms together over the head"""
    T = 5.0; c = act('yoga_tree', T, dict(EASY, pel=(.075, .004, 0), pelr=(0, 0, 1), chest=(-2, 0, 0), head=(-4, 0, 0), lf=foot(1, .070, 0, 0, 6), rf=(.000, .470, .030, 76, 62, -10), rfk=74.0, shl=(16, 0), shr=(16, 0), **both(((.026, .600, .040), (-.06, .99, 0), (-.99, -.06, 0), (.95, .05, .10)))), loop=True, fps=12); c.osc('pel', (.006, 0, .004), 1); c.osc('chest', (.8, 0, 1), 1, .2); breathe(c, 1, 1.2); return c
