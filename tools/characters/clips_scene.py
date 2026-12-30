"""Clips, part 8: small dramas between people (sitting down, crying, hugging, a proposal, a drink in the face) and the hands of people who talk.

Talking hands (`g_...`, `rega`, `shrug`, `wave_off`): short upper-body gestures that start and end in the ordinary standing pose; played as a layer over any stance, one after the other, they make a conversation.
Meta: ends as in pose.py; phase = share of the loop by which the second person of a pair is ahead when both play the same clip; mate / at / to as in clips_hurt.py; path / turn as in clips_fight.py / clips_hurt.py.
"""
import numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as K
from pose import Clip, unit, smooth, pchip, TAU
from clips_author import clip, H, B, breathe, life, prop, step, rods, on_ground
from clips_fight import act
from clips_hurt import EASY, E, steps, hand, both, home, knees
from clips_daily import on, seat, arm, shift, second
from clips_protest import wave, bump, drive
D = .40                                                      # from the middle of the seat to where one stands in front of it
UP = {'lh': 'up', 'rh': 'up'}
def gest(name, T, *keys, fps=30, frame=None, **meta): return act(name, T, dict(EASY, frame=dict(UP, **(frame or {}))), *keys, fps=fps, **meta)
def sob(c, bursts, f=3.4, a=1.0):
    """the shoulders shake while somebody weeps; bursts = [(start, end), ...] in seconds"""
    T = c.T; env = lambda t: sum(smooth(t, p, p + .25) * (1 - smooth(t, q - .35, q)) for p, q in bursts); s = lambda t, ph=0: np.sin(TAU * f * (np.asarray(t) + ph)) * env(t)
    for k, v in (('shl', (3.2, 1.6)), ('shr', (3.2, 1.6)), ('chest', (1.5, 0, 0)), ('head', (1.8, 0, 0))): c.add(k, lambda t, v=v: (a * s(t, .03 if k == 'head' else 0))[:, None] * np.asarray(v))
    c.add('chest', lambda t: (a * 2.2 * env(t))[:, None] * np.array([1., 0, 0])); return c

# ================================================================ chairs
@clip
def sit_down():
    """from standing in front of a chair (seat 0.45 m high) onto it: a glance back, the hips go back and down, the back straightens"""
    T = 1.35; c = act('sit_down', T, EASY, (.26, dict(pel=(0, -.030, -.050), pelr=(12, 0, 0), chest=(14, 6, 0), head=(8, 22, 0))), (.58, dict(pel=(0, -.150, -.215), pelr=(25, 0, 0), chest=(27, 2, 0), head=(6, 8, 0))), (.88, dict(pel=(0, -.285, -.385), pelr=(15, 0, 0), chest=(27, 0, 0), head=(2, 0, 0))),
            (.40, both(((.230, -.440, .230), (0, -.55, .85), (-.80, -.55, -.10), (.60, -.60, -.50)))), (.80, both(((.165, -.420, .315), (-.10, -.50, .85), (-.30, -.88, -.30), (.75, -.45, -.45)))), end=dict(pel=(0, -.295, 0), pelr=(2, 0, 0), chest=(6, 0, 0), lf=(.119, 0, .443, 10, 0, 0), rf=(-.115, 0, .339, 20, 0, 0)), path=[[0, 0, 0], [.20, 0, 0], [.95, 0, -D], [T, 0, -D]], to='sit_chair')
    c.ch['lf'] = [(0, H), (.45, H), (.60, (.120, .030, 0, 10, 0, 0)), (.75, (.119, 0, .043, 10, 0, 0)), (T, (.119, 0, .043, 10, 0, 0))]; c.ch['rf'] = [(0, H), (.10, H), (.24, (-.115, .030, -.030, 20, 0, 0)), (.38, (-.115, 0, -.061, 20, 0, 0)), (T, (-.115, 0, -.061, 20, 0, 0))]; c.ends = [('end', 'sit_chair', .72)]; return c
@clip
def stand_up():
    """from the chair onto the feet: leans forward, hands push on the thighs"""
    T = 1.35; sit = dict(pel=(0, -.295, 0), pelr=(-2, 0, 0), chest=(5, 0, 0)); th = both(((.165, -.420, .315), (-.10, -.50, .85), (-.30, -.88, -.30), (.75, -.45, -.45)))
    c = act('stand_up', T, EASY, (.30, dict(pel=(0, -.292, .020), pelr=(17, 0, 0), chest=(29, 0, 0), head=(-2, 0, 0))), (.46, dict(pel=(0, -.265, .070), pelr=(27, 0, 0), chest=(30, 0, 0), head=(-6, 0, 0))), (.78, dict(pel=(0, -.110, .250), pelr=(22, 0, 0), chest=(20, 0, 0), head=(-4, 0, 0))), (1.05, dict(pel=(0, -.015, .390), pelr=(6, 0, 0), chest=(6, 0, 0), head=(0, 0, 0))),
            (.25, th), (.62, both(((.180, -.430, .300), (-.05, -.55, .80), (-.40, -.85, -.25), (.75, -.45, -.45)))), start={**sit, **th}, end=dict(lf=(.127, 0, -.042, 10, 0, 0), rf=(-.114, 0, .015, 21.8, 0, 0)), path=[[0, 0, 0], [.32, 0, 0], [1.05, 0, D], [T, 0, D]])
    z = D - .02; c.ch['lf'] = [(0, (.119, 0, .443, 10, 0, 0)), (.90, (.119, 0, .443, 10, 0, 0)), (1.04, (.124, .035, .40, 10, 8, 0)), (1.20, (.127, 0, .358, 10, 0, 0)), (T, (.127, 0, .358, 10, 0, 0))]; c.ch['rf'] = [(0, (-.115, 0, .339, 20, 0, 0)), (.10, (-.115, 0, .339, 20, 0, 0)), (.24, (-.115, .025, .375, 20, 0, 0)), (.36, (-.114, 0, .415, 21.8, 0, 0)), (T, (-.114, 0, .415, 21.8, 0, 0))]
    c.ends = [('start', 'sit_chair', .42)]; return c

# ================================================================ sad and moved
WEEP = (.066, .002, .186), (-.34, .93, -.12), (-.16, 0, -1), (.62, -.86, .12)
@clip
def cry_sit():
    """bent over on a chair, the face in both hands, the shoulders shake"""
    c = seat(Clip('cry_sit', 4.4, 24, True, frame={'lh': 'head', 'rh': 'head'})); c.frame.update(lhe='world', rhe='world'); c.k('pelr', (9, 0, 0)); c.k('chest', (37, 2, 0)); c.k('headref', .15); c.k('head', (19, 0, 3)); c.k('shl', (5, 9)); c.k('shr', (5, 9)); c.ground = None
    for h in ('lh', 'rh'):
        for k, v in hand(h, WEEP[0], WEEP[1], WEEP[2], (.42, -.95, .10)).items(): c.k(k, v)
    breathe(c, 2, 1.6); c.osc('chest', (1.2, 0, 1.0), 1, .1); return sob(c, [(.35, 1.75), (2.35, 3.95)])
@clip
def cry_stand():
    """weeps standing: one hand over the eyes, the other arm around the belly"""
    c = act('cry_stand', 4.6, EASY, (0, dict(pel=(0, -.030, -.010), pelr=(3, 0, 0), chest=(17, -3, 2), headref=.35, head=(25, 0, 4), shl=(5, 9), shr=(6, 9))), loop=True, frame={'rh': 'head', 'lh': 'chest'}, fps=24)
    for k, v in {**hand('rh', *WEEP), **hand('lh', (.045, -.330, .205), (-.97, .02, .10), (-.10, -.05, -1), (.72, -.62, .10))}.items(): c.k(k, v)
    breathe(c, 2, 1.6); c.osc('pel', (.012, 0, 0), 1); c.osc('chest', (1.5, 1.2, 1.2), 1, .15); return sob(c, [(.30, 1.70), (2.30, 4.05)])
@clip
def hands_mouth():
    """both hands before the mouth: surprised, moved, cannot believe it"""
    c = act('hands_mouth', 4.0, EASY, (0, dict(pel=(0, -.012, -.022), pelr=(-1, 0, 0), chest=(2, 0, 0), head=(3, 0, 3), shl=(9, 8), shr=(9, 8))), loop=True, frame={'lh': 'head', 'rh': 'head'}, fps=24)
    for h, d in (('lh', .012), ('rh', -.004)):
        for k, v in hand(h, (.070, -.095 + d, .178 + d), (-.52, .84, -.10), (-.28, -.02, -.96), (.62, -.86, .10)).items(): c.k(k, v)
    breathe(c, 2, 1.8); c.osc('head', (1.5, 5, 2), 1, .1); c.osc('pel', (.010, 0, 0), 1); c.add('pel', lambda t: np.stack([0 * t, .008 * np.sin(TAU * 2.5 * t) ** 2 * bump(4.0, 1.0, .2, .6, .3)(t), 0 * t], -1)); return c

# ================================================================ two people
HUG = dict(pel=(.035, -.012, .075), pelr=(4, -4, -2), chest=(9, -6, -4), head=(11, -14, -10))
def _hug(name, T, **meta):
    c = Clip(name, T, 24, True, frame={'lh': 'world', 'rh': 'world', 'lhe': 'world', 'rhe': 'world'}, **meta); c.k('headref', 1.0)
    for k, v in HUG.items(): c.k(k, v)
    c.k('rh', (-.055, 1.385, .555)); c.k('rhf', (.95, -.25, -.05)); c.k('rhp', (-.05, -.15, -1)); c.k('rhe', (-.95, .15, .1)); c.k('lh', (.02, 1.135, .52)); c.k('lhf', (-.95, .15, -.05)); c.k('lhp', (.05, 0, -1)); c.k('lhe', (.95, -.35, .1)); return c
@clip
def hug_long():
    """held embrace with a little rocking; both people play it half a loop apart (`phase`), then they rock together. Leads in and out through `hug` (its seconds 0.80 and 1.90 show the same pose)"""
    c = _hug('hug_long', 4.8, partner=.38, mate='hug_long', at=[0, .38, 180], phase=.5)
    for ch in ('pel', 'lh', 'rh'): c.osc(ch, (.024, 0, 0), 1)
    c.osc('pelr', (0, 0, -1.6), 1); c.osc('chest', (0, 0, -1.4), 1, -.05); c.osc('chest', (.9, 0, 0), 2, .1); c.osc('head', (1.0, 0, -1.0), 1, -.08); c.osc('rh', (0, .016, 0), 2, .2); c.osc('shl', (1.2, 0), 2, .1); c.osc('shr', (1.2, 0), 2, .1); return c
KISS = .46
def _kiss(name, T, hands, **meta):
    """the lips of both meet half way at a height of 1.585 m, the heads tilted to the own right"""
    c = act(name, T, EASY, (.55, dict(pel=(0, -.006, .030), pelr=(2, 0, 0), chest=(5, 0, 1), head=(3, 0, 8))), (.86, dict(pel=(0, -.004, .052), pelr=(3, 0, 0), chest=(7, 0, 2), head=(3, 3, 13))), (1.46, dict(pel=(0, -.004, .052), pelr=(3, 0, 0), chest=(7, 0, 2), head=(4, 4, 14))), (1.80, dict(pel=(0, -.008, .020), pelr=(2, 0, 0), chest=(4, 0, 0), head=(5, 0, 5))),
            *[(t, {**hands[0], **hands[1]}) for t in (.55, 1.72)], frame={'lh': 'world', 'rh': 'world'}, partner=KISS, hit=[.86, 1.46], at=[0, KISS, 180], **meta)
    c.ch['lf'] = [(0, H)]; c.ch['rf'] = [(0, H), (.12, H), (.28, (-.114, .030, .040, 20, 8, 0)), (.42, (-.114, 0, .070, 18, 0, 0)), (1.66, (-.114, 0, .070, 18, 0, 0)), (1.86, (-.114, .030, .040, 20, 4, 0)), (2.05, H), (T, H)]
    up = lambda *v: lambda t: (smooth(t, .40, .80) * (1 - smooth(t, 1.5, 1.85)))[:, None] * np.asarray(v, float)          # the woman is shorter: she comes up on her toes
    c.fem = dict(pel=up(0, .030, .028), chest=up(5, 0, 0), head=up(-11, 0, 0), lf=up(0, 0, 0, 0, 12, 0), rf=up(0, 0, 0, 0, 12, 0)); return c
@clip
def kiss():
    """a short kiss, the hands on the shoulders of the other one; the other one plays `kiss_b`"""
    W = [hand(h, (.215, 1.435, .400), (-.10, .10, 1), (-.15, -1, .10), (.80, -.50, -.10)) for h in ('lh', 'rh')]; return _kiss('kiss', 2.4, W, mate='kiss_b')
@clip
def kiss_b():
    """the same kiss with the hands at the waist of the other one"""
    W = [hand(h, (.185, 1.060, .385), (-.62, .05, .78), (-.80, .05, -.55), (.75, -.62, -.25)) for h in ('lh', 'rh')]; return _kiss('kiss_b', 2.4, W, mate='kiss')
@clip
def arm_shoulder():
    """(upper body) left arm around the shoulders of somebody 0.5 m to the own left, a little rub now and then"""
    c = act('arm_shoulder', 4.2, dict(EASY, frame={'lh': 'up', 'rh': 'chest'}), (0, dict(chest=(4, 7, -4), head=(9, 26, -7), shl=(6, 0), pel=(.016, 0, 0), pelr=(0, 3, -1))), loop=True, fps=24, mate='', at=[.50, 0, 0])
    for k, v in hand('lh', (.615, .020, .020), (.36, -.50, .79), (-.55, -.72, -.36), (.10, -.45, -1)).items(): c.k(k, v)
    r = bump(4.2, .8, .3, .7, .4); c.add('lh', lambda t: r(t)[:, None] * np.stack([0 * t, .012 * np.cos(TAU * 1.6 * t), .022 * np.sin(TAU * 1.6 * t)], -1)); breathe(c, 1, 1); c.osc('head', (1.5, 3, 1), 1, .1); return c
@clip
def comfort():
    """strokes the upper arm of somebody who stands 0.62 m in front, turned towards one; nods"""
    c = act('comfort', 3.6, dict(EASY, frame={'lh': 'up', 'rh': 'up'}), (0, dict(pel=(0, -.010, .035), pelr=(4, 4, 0), chest=(8, 7, 0), head=(9, 0, 5), shr=(0, 8))), loop=True, fps=24, at=[0, .62, 180])
    c.k('rh', (-.215, -.115, .470)); c.k('rhf', (.10, .22, .97)); c.k('rhp', (.90, -.28, -.05)); c.k('rhe', (-.55, -.84, -.10)); r = bump(3.6, .5, .3, 1.5, .4); c.add('rh', lambda t: r(t)[:, None] * np.stack([0 * t, .055 * np.sin(TAU * .95 * t) - .02, 0 * t], -1))
    breathe(c, 1, 1); c.add('head', lambda t: (bump(3.6, 2.2, .2, .7, .3)(t) * 4 * np.sin(TAU * 1.5 * t))[:, None] * np.array([1., 0, 0])); return c
@clip
def tug():
    """two people pull at one thing between them, back and forth; both play it half a loop apart"""
    T = 1.7; c = act('tug', T, EASY, (0, dict(pel=(0, -.085, -.035), pelr=(2, 0, 0), chest=(9, 0, 0), head=(4, 0, 0), shl=(0, 8), shr=(0, 8), lf=(.120, 0, .200, 4, 0, 0), rf=(-.150, 0, -.215, 34, 10, 0))), loop=True, frame={'lh': 'world', 'rh': 'world'}, mate='tug', at=[0, .90, 180], phase=.5)
    c.grip.update(('lh', 'rh')); c.fem = dict(pel=(0, 0, .035), chest=(4, 0, 0))
    for h, sg in (('lh', 1), ('rh', -1)): c.k(h, (sg * .085, .995, .450)); c.osc(h, (0, .010, -.075), 1, .02); c.k(h + 'a', (sg * -.93, .12, .30)); c.k(h + 'p', (0, -.35, -.95)); c.k(h + 'e', (sg * .62, -.72, -.30))
    c.osc('pel', (0, -.020, -.060), 1, 0); c.osc('pelr', (-5, 3, 0), 1, 0); c.osc('chest', (-7, 5, 0), 1, .04); c.osc('chest', (2, 0, 0), 3, .1); c.osc('head', (3, 0, 2), 1, .1); c.osc('rf', (0, 0, 0, 0, -8, 0), 1, 0); return prop(c, 'thing', 'handR')
@clip
def slap():
    """a slap with the open right hand"""
    c = act('slap', .85, dict(EASY, frame=UP), (.15, dict(pel=(-.010, -.015, -.010), pelr=(0, -13, 0), chest=(-2, -18, 1), head=(0, 12, 0), rh=(-.440, .060, .060), rhf=(-.25, .75, .55), rhp=(.72, -.05, .68), rhe=(-.75, -.60, -.35))), (.25, dict(pel=(.010, -.020, .035), pelr=(2, 9, 0), chest=(4, 13, 0), head=(2, -8, 0), rh=(-.060, .165, .500), rhf=(.10, .55, .83), rhp=(.98, -.05, -.10), rhe=(-.80, -.50, .10))),
            (.36, dict(pelr=(2, 15, 0), chest=(6, 24, 0), rh=(.200, .080, .370), rhf=(.75, .30, .55), rhp=(.55, -.35, -.72), rhe=(-.55, -.75, .30))), (.60, dict(chest=(4, 10, 0), pelr=(1, 6, 0), rh=(-.020, -.240, .330), rhf=(.30, -.15, .92), rhp=(.45, -.85, -.10), rhe=(-.62, -.75, -.10))), fps=30, hit=[.21, .29], part='handR'); return steps(c, 'lf', (.08, .24, .010, .110, .04), (.55, .74, 0, 0, .04))

# ================================================================ the ring
RING = dict(pel=(.010, -.415, -.020), pelr=(2, 0, 0), chest=(3, 0, 0), head=(-13, 0, 0), lf=(.120, 0, .285, 6, 0, 0), rf=(-.125, .010, -.395, 6, 78, 0), lfk=4.0, rfk=4.0)
BOX = {**hand('lh', (.050, -.075, .400), (-.30, .10, .95), (-.55, .80, .10), (.55, -.84, -.05)), **hand('rh', (.042, -.095, .390), (-.30, .10, .95), (-.55, .80, .10), (.55, -.84, -.05))}
@clip
def propose_down():
    """goes down on the right knee, takes a small box out of the pocket and holds it up with both hands"""
    T = 1.75; c = act('propose_down', T, dict(EASY, frame=UP), (.30, dict(pel=(0, -.080, .010), pelr=(9, 0, 0), chest=(9, 0, 0), head=(6, 0, 0))), (.66, dict(pel=(.005, -.300, .010), pelr=(9, 0, 0), chest=(11, 0, 0), head=(4, 0, 0))), (.92, dict(pel=RING['pel'], pelr=(5, 0, 0), chest=(8, 0, 0), head=(4, 0, 0))),
            (.45, hand('rh', (.205, -.480, .110), (.10, -.95, .25), (-.95, -.05, -.20), (.60, -.50, -.62))), (.75, hand('rh', (.200, -.470, .120), (.10, -.90, .35), (-.95, -.05, -.20), (.60, -.50, -.62))), (1.12, {**hand('rh', (.080, -.230, .270), *BOX_R[1:]), **hand('lh', (.130, -.250, .270), (-.20, .05, .98), (-.70, .65, .10), (.55, -.84, -.05))}), (1.45, BOX), end={**RING, **BOX}, to='propose')
    c.ch['lf'] = [(0, H), (.06, H), (.24, (.122, .050, .130, 8, 6, 0)), (.42, (.120, 0, .285, 6, 0, 0)), (T, (.120, 0, .285, 6, 0, 0))]; c.ch['rf'] = [(0, H), (.40, H), (.62, (-.118, .012, -.120, 14, 52, 0)), (.90, (-.125, .010, -.395, 6, 78, 0)), (T, (-.125, .010, -.395, 6, 78, 0))]; c.ground = on_ground([(0, 0), (.80, 0), (.95, 1), (T, 1)], .003, 2.0, [B['calfR'], B['thighR']]); return prop(c, 'ringbox', 'handR', take=.75)
BOX_R = (.080, -.230, .270), (-.30, .10, .95), (-.55, .80, .10), (.55, -.84, -.05)
@clip
def propose():
    """on one knee, the open box in both hands, looks up and waits"""
    c = act('propose', 4.0, dict(EASY, **dict(RING, **BOX), frame=UP) if False else {**EASY, **RING, **BOX, 'frame': UP}, loop=True, fps=24); breathe(c, 2, 1.4); c.osc('lh', (0, .006, .004), 1, .1); c.osc('rh', (0, .006, .004), 1, .1); c.osc('head', (2, 3, 2), 1, .2); c.ground = on_ground([(0, 1), (4.0, 1)], .003, 2.0, [B['calfR'], B['thighR']]); return prop(c, 'ringbox', 'handR')

# ================================================================ a drink in the face
@clip
def throw_drink():
    """flicks the cup in the right hand forward; `hit` = the moment the drink flies"""
    c = act('throw_drink', 1.1, dict(EASY, frame=UP), (.20, dict(pel=(-.010, -.012, -.020), pelr=(0, -7, 0), chest=(-3, -11, 0), head=(2, 8, 0), rh=(-.235, -.190, .185), rhf=(.20, .10, .97), rhp=(.95, .05, -.20), rhe=(-.62, -.74, -.28))), (.38, dict(pel=(.010, -.020, .040), pelr=(4, 7, 0), chest=(8, 11, 0), head=(3, -5, 0), rh=(-.125, .070, .530), rhf=(.10, .42, .90), rhp=(.62, -.76, .20), rhe=(-.72, -.70, .05))),
            (.50, dict(pel=(.010, -.020, .040), chest=(9, 13, 0), rh=(-.100, .085, .525), rhf=(.10, .25, .96), rhp=(.45, -.88, .10), rhe=(-.72, -.70, .05))), (.76, dict(chest=(3, 4, 0), pelr=(1, 3, 0), rh=(-.240, -.330, .270), rhf=(0, -.50, .86), rhp=(.92, -.35, 0), rhe=(-.52, -.78, -.35))), (.40, hand('lh', (.300, -.430, .060), (.20, -.85, .45), (-.80, -.45, -.30), (.6, -.6, -.55))), hit=.38); steps(c, 'rf', (.18, .36, .020, .150, .045), (.70, .90, 0, 0, .04)); return prop(c, 'cup', 'handR')
@clip
def wipe_face():
    """has just got it in the face: starts back, arms out, looks down at the shirt, wipes the face with the hand and shakes it off"""
    c = act('wipe_face', 2.4, dict(EASY, frame=UP), (.12, dict(pel=(0, -.030, -.060), pelr=(-3, 0, 0), chest=(-8, 0, 0), head=(-12, 14, 4), shl=(9, 4), shr=(9, 4))), (.42, dict(pel=(0, -.030, -.050), pelr=(2, 0, 0), chest=(9, 0, 0), head=(27, 0, 0), shl=(5, 0), shr=(5, 0))), (.95, dict(pel=(0, -.030, -.050), pelr=(2, 0, 0), chest=(9, 0, 0), head=(29, 6, 0))),
            (1.15, dict(chest=(7, 0, 0), head=(9, 0, 0))), (1.60, dict(chest=(8, -2, 0), head=(12, -6, 3))), (1.95, dict(chest=(4, -4, 0), head=(6, -4, 0))),
            (.16, both(((.410, -.150, .270), (.45, .20, .87), (-.30, .66, -.65), (.70, -.65, -.30)))), (.45, both(((.375, -.290, .235), (.52, .06, .85), (-.36, .86, -.32), (.62, -.72, -.32)))), (.90, both(((.360, -.300, .230), (.52, .06, .85), (-.36, .86, -.32), (.62, -.72, -.32)))),
            (1.95, hand('rh', (.330, -.330, .240), (.30, -.62, .72), (-.35, -.76, -.45), (.62, -.70, -.35))), (1.55, hand('lh', (.300, -.360, .200), (.25, -.35, .90), (-.60, .55, -.40), (.55, -.76, -.35))))
    second(c, 'rh', 'head', (-.070, .040, .185), (.40, .91, -.10), (.20, -.02, -1)); c.ch['rh2'] = [(1.18, (-.062, .060, .182)), (1.62, (-.078, -.105, .185))]; shift(c, 'rh', (0, 0), (.92, 0), (1.18, 1), (1.62, 1), (1.88, 0), (2.4, 0)); c.add('rh', lambda t: (bump(9, 1.92, .08, .12, .15)(t) * .045 * np.sin(TAU * 5 * t))[:, None] * np.array([.3, 1., .3])); return steps(c, 'lf', (.04, .20, .012, -.115, .035), (1.65, 1.90, 0, 0, .04))
@clip
def search_pockets():
    """pats the trousers, the jacket and the back pockets, looks around: where is it?"""
    T = 4.8; c = act('search_pockets', T, dict(EASY, frame={'lh': 'pelvis', 'rh': 'pelvis', 'lh2': 'chest', 'rh2': 'chest'}), (0, dict(pel=(0, -.010, 0), chest=(6, 0, 0), head=(22, 10, 0))), (.9, dict(chest=(8, 4, 0), head=(24, -10, 0))), (1.7, dict(chest=(4, -3, 0), head=(16, 4, 2))), (2.5, dict(chest=(2, 5, 0), head=(5, 30, 0))), (3.2, dict(chest=(0, 10, 0), head=(4, 38, 0))), (4.0, dict(chest=(2, -9, 0), head=(6, -30, 0))), loop=True, fps=24)
    pat = lambda t, a, b: smooth(t, a, a + .15) * (1 - smooth(t, b - .15, b)) * np.sin(TAU * 2.1 * t) ** 2
    for h, sg in (('lh', 1), ('rh', -1)):
        fr = (sg * .190, -.055, .120); bk = (sg * .150, -.050, -.165); c.k(h, (0, fr), (1.10, fr), (2.55, bk), (3.85, bk), (4.35, fr), (T, fr)); c.k(h + 'f', (0, (sg * -.15, -.95, .22)), (1.10, (sg * -.15, -.95, .22)), (2.55, (sg * -.10, -.97, -.10)), (3.85, (sg * -.10, -.97, -.10)), (4.35, (sg * -.15, -.95, .22)), (T, (sg * -.15, -.95, .22)))
        c.k(h + 'p', (0, (sg * -.72, -.10, -.68)), (1.10, (sg * -.72, -.10, -.68)), (2.55, (sg * -.25, 0, .97)), (3.85, (sg * -.25, 0, .97)), (4.35, (sg * -.72, -.10, -.68)), (T, (sg * -.72, -.10, -.68))); c.k(h + 'e', (0, (sg * .70, -.35, -.62)), (1.3, (sg * .85, -.45, -.25)), (2.55, (sg * .62, -.05, -.78)), (3.85, (sg * .62, -.05, -.78)), (T, (sg * .70, -.35, -.62)))
        c.k(h + '2', (sg * -.045 if h == 'rh' else .100, -.215 if h == 'rh' else -.235, .200)); c.k(h + '2f', (sg * -.88, .42, -.05)); c.k(h + '2p', (sg * -.05, .02, -1)); c.ch[h + 'm'] = [(0., [0.]), (1.10, [0.]), (1.42, [1.]), (2.10, [1.]), (2.45, [0.]), (T, [0.])]
        c.add(h, lambda t, sg=sg: np.stack([sg * .035 * (pat(t, 0, 1.1) + pat(t, 4.3, 4.8) * 0), 0 * t, .030 * pat(t, 0, 1.1) - .035 * pat(t, 2.6, 3.85)], -1)); c.add(h + '2', lambda t: np.stack([0 * t, 0 * t, .040 * pat(t, 1.40, 2.15)], -1))
    return c
@clip
def look_watch():
    """raises the left wrist and looks at the watch"""
    return gest('look_watch', 1.7, (.42, {**hand('lh', (-.055, -.205, .300), (-.94, .16, .28), (.10, -.95, -.28), (.72, -.66, .16)), 'chest': (5, 3, 0), 'head': (23, 9, 3), 'shl': (3, 6)}), (1.15, {**hand('lh', (-.055, -.200, .300), (-.94, .16, .28), (.10, -.95, -.28), (.72, -.66, .16)), 'chest': (5, 3, 0), 'head': (25, 9, 3), 'shl': (3, 6)}), part='upper')

# ================================================================ talking hands
PURSE = (.150, -.085, .355), (-.12, .94, .32), (-.30, .28, -.91), (.42, -.90, -.10)
@clip
def rega():
    """"one moment": the fingertips together, palm up, a small shake"""
    c = gest('rega', 1.5, (.24, {**hand('rh', *PURSE), 'chest': (3, 5, 0), 'head': (-4, 0, 5), 'shr': (3, 3)}), (1.12, {**hand('rh', *PURSE), 'chest': (3, 5, 0), 'head': (-3, 0, 6), 'shr': (3, 3)}), part='upper'); c.add('rh', lambda t: (smooth(t, .22, .34) * (1 - smooth(t, 1.0, 1.15)) * .034 * np.sin(TAU * 2.9 * (t - .24)))[:, None] * np.array([0, 1., .25])); return c
OPEN = (.345, -.185, .290), (.46, .20, .86), (-.34, .84, -.40), (.52, -.80, -.30)
@clip
def shrug():
    """no idea: shoulders up, both hands open"""
    return gest('shrug', 1.35, (.34, {**both(OPEN), 'chest': (1, 0, 0), 'head': (3, 0, 11), 'shl': (17, 3), 'shr': (17, 3), 'pel': (0, -.008, 0)}), (.78, {**both(((.360, -.175, .280), *OPEN[1:])), 'chest': (1, 0, 0), 'head': (5, 4, 12), 'shl': (17, 3), 'shr': (17, 3), 'pel': (0, -.008, 0)}), part='upper')
@clip
def wave_off():
    """leave it: the right hand is thrown down and away, the head turns off"""
    return gest('wave_off', 1.15, (.26, dict(rh=(-.200, .085, .300), rhf=(.10, .90, .42), rhp=(.35, -.30, .88), rhe=(-.62, -.76, -.16), chest=(-1, 6, 0), head=(-3, 0, 4), shr=(6, 2))), (.46, dict(rh=(-.330, -.130, .455), rhf=(-.20, -.05, .98), rhp=(-.10, -.99, .02), rhe=(-.72, -.62, -.30), chest=(6, -3, 0), head=(4, 14, 3))), (.62, dict(rh=(-.410, -.330, .300), rhf=(-.40, -.62, .68), rhp=(-.10, -.74, -.66), rhe=(-.72, -.55, -.42), chest=(6, -6, 0), head=(3, 26, 3))), (.86, dict(head=(1, 20, 2))), part='upper')
@clip
def g_what():
    """what?! both palms up towards the other one, the head comes forward"""
    c = gest('g_what', 1.6, (.24, {**both(((.225, -.060, .400), (.22, .52, .82), (-.12, .80, -.58), (.48, -.86, -.16))), 'chest': (9, 0, 0), 'head': (-5, 0, 7), 'shl': (9, 6), 'shr': (9, 6)}), (1.10, {**both(((.240, -.075, .400), (.24, .48, .84), (-.12, .82, -.56), (.48, -.86, -.16))), 'chest': (10, 0, 0), 'head': (-5, 0, 9), 'shl': (9, 6), 'shr': (9, 6)}), part='upper')
    for h in ('lh', 'rh'): c.add(h, lambda t: (smooth(t, .24, .36) * (1 - smooth(t, .95, 1.1)) * .022 * np.sin(TAU * 2.6 * (t - .24)))[:, None] * np.array([0, 1., .4]))
    return c
@clip
def g_enough():
    """that's it, finished: both flat hands cut outwards"""
    return gest('g_enough', 1.25, (.24, {**hand('lh', (.020, -.185, .330), (-.86, .10, .50), (-.05, -.98, -.20), (.70, -.70, .05)), **hand('rh', (-.030, -.155, .345), (-.86, .10, .50), (-.05, -.98, -.20), (.70, -.70, .05)), 'chest': (6, 0, 0), 'head': (2, 0, 0)}), (.50, {**both(((.420, -.180, .330), (.30, .02, .95), (.05, -.98, -.10), (.72, -.62, -.28))), 'chest': (2, 0, 0), 'head': (4, -12, 0)}), (.78, {**both(((.410, -.200, .320), (.30, -.05, .95), (.05, -.98, -.10), (.72, -.62, -.28))), 'chest': (3, 0, 0), 'head': (3, 8, 0)}), part='upper')
@clip
def g_count():
    """counts the reasons on the fingers of the left hand"""
    c = gest('g_count', 2.5, (.32, {**hand('lh', (.085, -.180, .330), (-.40, .62, .68), (-.55, .30, -.78), (.55, -.82, -.10)), 'chest': (6, 3, 0), 'head': (13, 5, 0)}), (2.05, {**hand('lh', (.085, -.175, .330), (-.40, .62, .68), (-.55, .30, -.78), (.55, -.82, -.10)), 'chest': (6, 3, 0), 'head': (3, 0, 0)}), (.30, hand('rh', (.170, -.060, .330), (-.66, -.05, .75), (-.55, -.80, -.20), (.70, -.68, -.05))), (2.05, hand('rh', (.150, -.075, .330), (-.66, -.05, .75), (-.55, -.80, -.20), (.70, -.68, -.05))), part='upper')
    tap = lambda t: sum(np.exp(-((t - q) / .085) ** 2) for q in (.55, 1.10, 1.65)); c.add('rh', lambda t: tap(t)[:, None] * np.array([.085, -.055, .012])); c.add('lh', lambda t: tap(t)[:, None] * np.array([0, -.014, 0])); c.add('head', lambda t: (smooth(t, .5, .7) * (1 - smooth(t, 1.7, 2.0)) * 4 * np.sin(TAU * 1.8 * (t - .55)))[:, None] * np.array([1., 0, 0])); return c
@clip
def g_chop():
    """to the point: the edge of the right hand chops into the left palm, twice"""
    c = gest('g_chop', 1.6, (.28, {**hand('lh', (.075, -.260, .330), (-.62, .05, .78), (-.10, .98, -.05), (.62, -.76, -.15)), 'chest': (6, 2, 0), 'head': (4, 0, 0)}), (1.20, {**hand('lh', (.075, -.260, .330), (-.62, .05, .78), (-.10, .98, -.05), (.62, -.76, -.15)), 'chest': (7, 2, 0), 'head': (5, 0, 0)}), (.26, dict(rh=(-.125, -.060, .345), rhf=(.42, .46, .78), rhp=(.90, -.05, -.44), rhe=(-.55, -.82, -.10))), (1.20, dict(rh=(-.120, -.110, .350), rhf=(.42, .30, .85), rhp=(.90, -.05, -.44), rhe=(-.55, -.82, -.10))), part='upper')
    hit = lambda t: sum(np.exp(-((t - q) / .075) ** 2) for q in (.46, .90)); c.add('rh', lambda t: hit(t)[:, None] * np.array([.030, -.115, .0])); c.add('rhf', lambda t: hit(t)[:, None] * np.array([0, -.42, .1])); c.add('lh', lambda t: hit(t)[:, None] * np.array([0, -.020, 0])); c.add('chest', lambda t: hit(t)[:, None] * np.array([2.5, 0, 0])); c.add('head', lambda t: hit(t)[:, None] * np.array([4., 0, 0])); return c
@clip
def g_me():
    """me?! the flat hand on the own chest"""
    c = gest('g_me', 1.6, (.30, {**hand('rh', (.040, -.165, .190), (-.93, .26, .02), (-.10, .02, -1), (.70, -.70, .10)), 'chest': (-3, 0, 0), 'head': (-5, 0, 6), 'shr': (5, 4), 'shl': (4, 0)}), (1.12, {**hand('rh', (.040, -.165, .190), (-.93, .26, .02), (-.10, .02, -1), (.70, -.70, .10)), 'chest': (-2, 0, 0), 'head': (-4, 0, 7), 'shr': (5, 4), 'shl': (4, 0)}), part='upper'); pat = lambda t: np.exp(-((t - .48) / .07) ** 2) + np.exp(-((t - .82) / .07) ** 2); c.add('rh', lambda t: pat(t)[:, None] * np.array([-.01, .0, .060])); return c
@clip
def g_crazy():
    """he is out of his mind: the hand circles at the temple"""
    P = (-.170, .020, .095), (.22, .92, .30), (.80, .02, -.60), (-.62, -.76, .16); c = gest('g_crazy', 1.7, (.32, dict(rh=P[0], rhf=P[1], rhp=P[2], rhe=P[3], chest=(1, 3, 2), head=(2, 0, -7), shr=(5, 3))), (1.25, dict(rh=P[0], rhf=P[1], rhp=P[2], rhe=P[3], chest=(1, 3, 2), head=(2, 0, -8), shr=(5, 3))), frame={'rh': 'head', 'rhe': 'up'}, part='upper')
    c.ch['rh'] = [(0, H), (.32, P[0]), (1.25, P[0]), (1.7, H)]; e = lambda t: smooth(t, .28, .42) * (1 - smooth(t, 1.12, 1.27)); c.add('rh', lambda t: e(t)[:, None] * np.stack([0 * t, .030 * np.sin(TAU * 1.9 * t), .030 * np.cos(TAU * 1.9 * t)], -1)); return c
@clip
def g_tasty():
    """delicious: a kiss on the fingertips, then the hand opens"""
    c = gest('g_tasty', 1.5, (.34, dict(rh=(-.062, -.085, .180), rhf=(.40, .82, -.32), rhp=(.30, .05, -.95), rhe=(-.62, -.80, .10), head=(5, 0, 0))), (.52, dict(rh=(-.062, -.085, .178), rhf=(.40, .82, -.32), rhp=(.30, .05, -.95), rhe=(-.62, -.80, .10), head=(6, 0, 0))), (.78, dict(rh=(-.150, -.105, .420), rhf=(.05, .62, .78), rhp=(.10, .62, -.78), rhe=(-.60, -.80, -.05), head=(-7, 0, 5), chest=(2, 5, 0))), (1.02, dict(rh=(-.160, -.120, .420), rhf=(.0, .60, .80), rhp=(.10, .62, -.78), rhe=(-.60, -.80, -.05), head=(-6, 0, 6), chest=(2, 5, 0))), frame={'rh': 'head', 'rhe': 'up'}, part='upper'); return c
@clip
def g_soso():
    """so-so: the flat hand wobbles"""
    c = gest('g_soso', 1.5, (.28, dict(rh=(-.195, -.175, .400), rhf=(.18, .06, .98), rhp=(.05, -1, .05), rhe=(-.58, -.80, -.15), chest=(3, 4, 0), head=(3, 0, 8))), (1.15, dict(rh=(-.195, -.175, .400), rhf=(.18, .06, .98), rhp=(.05, -1, .05), rhe=(-.58, -.80, -.15), chest=(3, 4, 0), head=(3, 0, -7))), part='upper'); c.add('rhp', lambda t: (smooth(t, .26, .40) * (1 - smooth(t, 1.0, 1.15)) * .62 * np.sin(TAU * 2.6 * (t - .28)))[:, None] * np.array([1., 0, 0])); return c
@clip
def g_beg():
    """please, do me a favour: the palms together, rocking"""
    c = gest('g_beg', 1.9, (.36, {**both(((.030, -.120, .320), (-.05, .92, .38), (-1, 0, 0), (.62, -.76, -.10))), 'chest': (8, 0, 0), 'head': (-4, 0, 9), 'shl': (5, 5), 'shr': (5, 5)}), (1.45, {**both(((.030, -.120, .320), (-.05, .92, .38), (-1, 0, 0), (.62, -.76, -.10))), 'chest': (9, 0, 0), 'head': (-4, 0, 9), 'shl': (5, 5), 'shr': (5, 5)}), part='upper')
    for h in ('lh', 'rh'): c.add(h, lambda t: (smooth(t, .34, .5) * (1 - smooth(t, 1.3, 1.45)) * .038 * np.sin(TAU * 2.2 * (t - .36)))[:, None] * np.array([0, -.35, 1.]))
    return c
@clip
def g_come():
    """come here: the arm goes out, the hand sweeps in twice"""
    c = gest('g_come', 1.7, (.32, dict(rh=(-.240, -.055, .470), rhf=(.05, .15, .99), rhp=(.35, .92, -.15), rhe=(-.62, -.76, -.10), chest=(3, 5, 0), head=(-2, 0, 0))), (1.22, dict(rh=(-.230, -.060, .440), rhf=(.10, .45, .89), rhp=(.35, .82, -.45), rhe=(-.62, -.76, -.10), chest=(3, 5, 0), head=(2, 0, 0))), part='upper')
    q = lambda t: np.exp(-((t - .60) / .11) ** 2) + np.exp(-((t - 1.02) / .11) ** 2); c.add('rh', lambda t: q(t)[:, None] * np.array([.060, .085, -.165])); c.add('rhf', lambda t: q(t)[:, None] * np.array([.25, .75, -.75])); c.add('rhp', lambda t: q(t)[:, None] * np.array([0, -.35, -.7])); c.add('head', lambda t: q(t)[:, None] * np.array([-4., 0, 0])); return c
@clip
def g_there():
    """over there: the right arm points far ahead and to the right, the eyes follow, then back to the other one"""
    A = dict(rh=(-.435, .110, .400), rhf=(-.52, .16, .84), rhp=(.45, -.88, .15), rhe=(-.55, -.80, -.20)); return gest('g_there', 2.1, (.40, dict(A, chest=(2, -12, 0), pelr=(0, -5, 0), head=(-2, -30, 0), shr=(6, 4))), (.62, dict(A, rh=(-.420, .095, .380))), (.80, dict(A, rh=(-.440, .115, .410))), (1.05, dict(A, chest=(2, -12, 0), pelr=(0, -5, 0), head=(-2, -30, 0), shr=(6, 4))), (1.40, dict(A, rh=(-.425, .095, .395), chest=(3, -9, 0), head=(3, 6, 0))), part='upper')
@clip
def g_big():
    """this big: both hands show the size"""
    c = gest('g_big', 1.7, (.32, {**both(((.300, -.150, .390), (-.05, .28, .96), (-.98, .05, .0), (.62, -.76, -.16))), 'chest': (3, 0, 0), 'head': (-3, 0, 0), 'shl': (4, 3), 'shr': (4, 3)}), (1.25, {**both(((.315, -.150, .390), (-.05, .28, .96), (-.98, .05, .0), (.62, -.76, -.16))), 'chest': (4, 0, 0), 'head': (4, 0, 4), 'shl': (4, 3), 'shr': (4, 3)}), part='upper')
    for h, sg in (('lh', 1), ('rh', -1)): c.add(h, lambda t, sg=sg: (smooth(t, .30, .42) * (1 - smooth(t, 1.1, 1.25)) * .026 * np.sin(TAU * 2.4 * (t - .3)))[:, None] * np.array([sg * .5, -1., 0]))
    return c
@clip
def g_oy():
    """oy: both hands to the head, the head shakes"""
    HOLD = both(((.122, .055, .075), (-.22, .88, -.42), (-.94, -.26, -.10), (.84, -.52, .18))); MID = both(((.165, -.230, .270), (-.10, .82, .55), (-.86, -.05, -.45), (.62, -.78, .05)))
    c = gest('g_oy', 2.3, (.20, MID), (.42, {**HOLD, 'chest': (6, 0, 0), 'head': (11, 0, 0), 'shl': (8, 5), 'shr': (8, 5)}), (1.72, {**HOLD, 'chest': (7, 0, 0), 'head': (13, 0, 0), 'shl': (8, 5), 'shr': (8, 5)}), (1.97, MID), frame={'lh': 'head', 'rh': 'head', 'lhe': 'up', 'rhe': 'up'}, part='upper')
    c.add('head', lambda t: (smooth(t, .45, .6) * (1 - smooth(t, 1.5, 1.7)) * np.sin(TAU * 1.35 * (t - .45)))[:, None] * np.array([0, 11., 2.])); return c
@clip
def g_tap():
    """my friend, listen: taps the upper arm of somebody 0.6 m in front"""
    c = gest('g_tap', 1.5, (.30, dict(rh=(-.235, -.045, .430), rhf=(.12, .35, .92), rhp=(.92, -.30, .0), rhe=(-.62, -.76, -.12), chest=(7, 6, 0), head=(5, 0, 5), shr=(3, 6))), (1.02, dict(rh=(-.235, -.045, .430), rhf=(.12, .35, .92), rhp=(.92, -.30, .0), rhe=(-.62, -.76, -.12), chest=(7, 6, 0), head=(5, 0, 5), shr=(3, 6))), at=[0, .60, 180], part='upper'); q = lambda t: sum(np.exp(-((t - k) / .06) ** 2) for k in (.44, .68, .92)); c.add('rh', lambda t: q(t)[:, None] * np.array([.045, -.015, .055])); return c
@clip
def g_dust():
    """done with it: the hands brush each other off, then open"""
    W = (.030, -.190, .335), (-.42, .35, .84), (-.90, -.05, -.42), (.62, -.76, -.12); c = gest('g_dust', 1.9, (.30, {**both(W), 'chest': (5, 0, 0), 'head': (6, 0, 0)}), (1.15, {**both(W), 'chest': (5, 0, 0), 'head': (5, 0, 0)}), (1.42, {**both(((.300, -.200, .310), (.42, .12, .90), (-.05, .86, -.50), (.55, -.80, -.25))), 'chest': (1, 0, 0), 'head': (0, 0, 7), 'shl': (8, 0), 'shr': (8, 0)}), part='upper')
    for h, sg in (('lh', 1), ('rh', -1)): c.add(h, lambda t, sg=sg: (smooth(t, .28, .36) * (1 - smooth(t, 1.08, 1.18)) * .055 * sg * np.sin(TAU * 2.5 * (t - .3)))[:, None] * np.array([0, .75, .65]))
    return c
@clip
def g_swear():
    """I swear: the right hand up, the left on the heart"""
    return gest('g_swear', 1.9, (.38, {**hand('rh', (.265, .115, .225), (.02, .98, .10), (-.10, .08, .99), (.60, -.78, .10)), **hand('lh', (.020, -.150, .185), (-.92, .30, .02), (-.10, .02, -1), (.72, -.68, .10)), 'chest': (-2, 0, 0), 'head': (-3, 0, 4), 'shr': (4, 0)}), (1.42, {**hand('rh', (.265, .120, .225), (.02, .98, .10), (-.10, .08, .99), (.60, -.78, .10)), **hand('lh', (.020, -.150, .185), (-.92, .30, .02), (-.10, .02, -1), (.72, -.68, .10)), 'chest': (-1, 0, 0), 'head': (4, 0, 5), 'shr': (4, 0)}), part='upper')
@clip
def g_stop():
    """stop right there: the flat right hand"""
    P = dict(rh=(-.150, -.005, .490), rhf=(.08, .97, .16), rhp=(.02, -.10, 1), rhe=(-.62, -.77, -.10), chest=(5, 8, 0), head=(3, 0, 0), shr=(4, 8)); return gest('g_stop', 1.4, (.24, P), (.40, dict(rh=(-.150, -.015, .470))), (.98, P), part='upper')
@clip
def g_heaven():
    """God give me patience: both hands and the eyes go up"""
    U = both(((.300, .150, .270), (.10, .90, .42), (-.32, .42, -.85), (.66, -.74, .05))); return gest('g_heaven', 1.9, (.42, {**U, 'chest': (-7, 0, 0), 'head': (-24, 0, 3), 'shl': (9, 0), 'shr': (9, 0)}), (1.10, {**U, 'chest': (-7, 0, 0), 'head': (-25, 0, 4), 'shl': (9, 0), 'shr': (9, 0)}), (1.42, dict(head=(12, 0, 2), chest=(3, 0, 0))), part='upper')
@clip
def g_nod():
    """yes, yes: nods three times"""
    c = gest('g_nod', 1.5, (.2, dict(chest=(2, 0, 0))), (1.2, dict(chest=(2, 0, 0))), part='upper'); c.add('head', lambda t: (smooth(t, 0, .18) * (1 - smooth(t, 1.2, 1.5)))[:, None] * np.stack([5 + 8 * np.sin(TAU * 2.1 * t - .6), 0 * t, 2 + 0 * t], -1)); return c
@clip
def argue():
    """a heated argument with both hands: thrown out, at the own chest, chopping, at the head, palms up; leans in and out"""
    T = 6.0; out = both(((.360, -.060, .380), (.40, .48, .78), (-.08, .80, -.60), (.60, -.78, -.18))); chest = both(((.060, -.150, .215), (-.80, .55, .10), (-.15, .05, -.98), (.76, -.64, .05))); chop = {**hand('rh', (.150, -.150, .440), (-.10, .25, .96), (-.95, -.20, .10), (.58, -.80, -.12)), **hand('lh', (.270, -.330, .230), (.05, -.10, .99), (-.75, .55, -.30), (.52, -.80, -.30))}
    up = both(((.250, .165, .260), (-.05, .95, .30), (-.62, .25, -.74), (.72, -.68, .05))); low = both(((.255, -.300, .300), (.05, .10, .99), (-.55, .74, -.35), (.55, -.80, -.25))); point = {**hand('rh', (.120, .020, .500), (-.08, .08, .99), (-.50, -.86, 0), (.62, -.78, 0)), **hand('lh', (.290, -.380, .160), (.05, -.45, .88), (-.85, .10, -.30), (.5, -.8, -.35))}
    body = lambda p, y, r, h: dict(chest=(p, y, r), head=h); c = act('argue', T, {**EASY, **low, 'frame': UP}, (0, {**low, **body(6, 0, 0, (0, 0, 0)), 'pel': (0, -.014, .010)}), (.40, {**out, **body(10, 4, 0, (-6, 0, 6))}), (.78, {**out, **body(9, 3, 0, (-3, 0, 8))}), (1.15, {**chest, **body(-1, -3, 0, (-3, 4, 0)), 'pel': (0, -.010, -.025)}), (1.50, {**chest, **body(0, -3, 0, (4, 4, 0))}), (1.85, {**chop, **body(9, 8, 0, (4, 0, 0)), 'pel': (.010, -.016, .030)}), (2.75, {**chop, **body(10, 9, 0, (5, 0, 0)), 'pel': (.010, -.016, .030)}),
            (3.20, {**up, **body(-5, 0, 0, (-14, 0, -5)), 'pel': (0, -.010, -.030)}), (3.65, {**up, **body(-4, -4, 0, (-10, -12, -4))}), (4.05, {**out, **body(6, -4, 0, (4, 6, 0)), 'pel': (-.008, -.012, .005)}), (4.45, {**point, **body(12, 10, 0, (3, 0, 0)), 'pel': (.010, -.018, .040)}), (5.10, {**point, **body(12, 10, 0, (6, 0, 0)), 'pel': (.010, -.018, .040)}), (5.55, {**low, **body(6, 0, 0, (2, 0, 6)), 'pel': (0, -.014, .010)}), loop=True)
    q = lambda t: sum(np.exp(-((t - k) / .075) ** 2) for k in (2.02, 2.32, 2.62)); c.add('rh', lambda t: q(t)[:, None] * np.array([0, -.120, .020])); c.add('rhf', lambda t: q(t)[:, None] * np.array([0, -.35, 0])); j = lambda t: sum(np.exp(-((t - k) / .07) ** 2) for k in (4.62, 4.90)); c.add('rh', lambda t: j(t)[:, None] * np.array([0, .010, .045])); c.add('head', lambda t: (q(t) + j(t))[:, None] * np.array([4., 0, 0])); c.add('chest', lambda t: q(t)[:, None] * np.array([2., 0, 0])); return c

# ================================================================ lifted for joy: half a turn, the other one hangs on
SPIN = [[.95 + 1.35 * i / 12, round(float(180 * smooth(i / 12)), 2)] for i in range(13)]; SPIN = [[0, 0.]] + SPIN + [[3.0, 180.]]
theta = lambda t: np.interp(t, *np.asarray(SPIN).T)
def round_(v, a): a = np.radians(a); return np.stack([v[0] * np.cos(a) + v[2] * np.sin(a), v[1] + 0 * a, -v[0] * np.sin(a) + v[2] * np.cos(a)], -1)
@clip
def hug_lift():
    """lifts the other one, turns half round with small steps, puts her or him down; the other one plays `hug_lifted`"""
    T = 3.0; c = act('hug_lift', T, dict(EASY, frame={'lh': 'chest', 'rh': 'chest'}), (.35, dict(pel=(0, -.015, .010), pelr=(3, 0, 0), chest=(4, 0, 0), head=(4, 0, 0))), (.62, dict(pel=(0, -.070, .045), pelr=(9, 0, 0), chest=(8, 0, 0), head=(9, -10, -8))), (.92, dict(pel=(0, -.010, .015), pelr=(-6, 0, 0), chest=(-6, 0, 0), head=(-2, -8, -8))), (2.20, dict(pel=(0, -.018, .015), pelr=(-6, 0, 0), chest=(-6, 0, 0), head=(-2, -8, -8))),
            (2.48, dict(pel=(0, -.060, .040), pelr=(8, 0, 0), chest=(8, 0, 0), head=(7, -4, -4))), (2.70, dict(pel=(0, -.015, .010), pelr=(3, 0, 0), chest=(3, 0, 0), head=(2, 0, 0))), turn=SPIN, mate='hug_lifted', at=[0, .38, 180])
    A = {**hand('rh', (.030, -.180, .470), (-.95, .10, .05), (.05, .05, -1), (.92, -.35, .10)), **hand('lh', (.010, -.285, .465), (-.95, .10, .05), (.05, .05, -1), (.90, -.42, .10))}; O = both(((.380, -.260, .330), (-.20, .10, .97), (-.90, -.05, -.20), (.85, -.45, -.10)))
    for k in A: c.ch[k] = [(0, H if k[2:] != 'e' else np.array(E[k])), (.30, np.array(O[k])), (.60, np.array(A[k])), (2.45, np.array(A[k])), (2.70, np.array(O[k])), (T, H if k[2:] != 'e' else np.array(E[k]))]
    c.add('pelr', lambda t: theta(t)[:, None] * np.array([0, 1., 0]))
    def feet(x0, z0, toe, S):                                       # planted while the body turns above, then a quick step to the next place
        ts = [0.] + [q for a, b, _ in S for q in (a, b)] + [T]; an = [0.] + [q for i, (_, _, v) in enumerate(S) for q in ((S[i-1][2] if i else 0.), v)] + [180.]
        def f(t): a = pchip(np.array(ts), np.array(an, float), t)[:, 0]; u = sum((np.clip((t - p) / (q - p), 0, 1) for p, q, _ in S), 0 * t) % 1.0; w = round_((x0, 0, z0), a); w[:, 1] = .055 * np.sin(np.pi * u) ** 2; return np.concatenate([w, (toe + a)[:, None], (10 * np.sin(np.pi * u))[:, None], 0 * a[:, None]], 1)
        return f
    c.ch['lf'] = [(0, np.zeros(6))]; c.ch['rf'] = [(0, np.zeros(6))]; c.add('lf', feet(.127, -.042, 10, [(1.02, 1.22, 62), (1.46, 1.64, 132), (1.90, 2.12, 180)])); c.add('rf', feet(-.114, .015, 21.8, [(1.22, 1.44, 98), (1.66, 1.88, 164), (2.14, 2.34, 180)])); return c
@clip
def hug_lifted():
    """hangs on the neck of `hug_lift`, feet in the air, is turned half round and put down"""
    T = 3.0; R = .38; p = np.array([[t, -R * np.sin(np.radians(a)), R - R * np.cos(np.radians(a))] for t, a in SPIN]); up = lambda t: smooth(t, .62, .95) * (1 - smooth(t, 2.18, 2.46))
    c = act('hug_lifted', T, dict(EASY, frame={'lh': 'chest', 'rh': 'chest'}), (.35, dict(pelr=(3, 0, 0), chest=(4, 0, 0), head=(-4, 0, 0))), (.62, dict(pelr=(4, 0, 0), chest=(6, 0, 0), head=(5, -12, -9))), (.95, dict(pelr=(9, 0, 0), chest=(6, 0, 0), head=(8, -14, -10))), (2.20, dict(pelr=(9, 0, 0), chest=(6, 0, 0), head=(8, -14, -10))), (2.50, dict(pelr=(3, 0, 0), chest=(5, 0, 0), head=(3, -6, -5))), turn=SPIN, mate='hug_lift', at=[0, R, 180])
    c.meta['path'] = np.round(p, 4).tolist(); c.k('pel', (0, 0, 0)); c.add('pel', lambda t: np.stack([np.interp(t, p[:, 0], p[:, 1]), .145 * up(t), np.interp(t, p[:, 0], p[:, 2])], -1) + round_((.03, 0, .045), theta(t)) * (smooth(t, .3, .62) * (1 - smooth(t, 2.45, 2.75)))[:, None] * [1, 0, 1]); c.add('pelr', lambda t: theta(t)[:, None] * np.array([0, 1., 0]))
    A = {**hand('rh', (.045, .005, .455), (-.95, .12, .05), (.05, -.10, -1), (.92, -.10, .25)), **hand('lh', (.020, -.045, .445), (-.95, .12, .05), (.05, -.10, -1), (.92, -.25, .20))}; O = both(((.360, -.020, .360), (-.15, .40, .90), (-.90, -.10, -.20), (.88, -.42, .05)))
    for k in A: c.ch[k] = [(0, H if k[2:] != 'e' else np.array(E[k])), (.32, np.array(O[k])), (.62, np.array(A[k])), (2.45, np.array(A[k])), (2.70, np.array(O[k])), (T, H if k[2:] != 'e' else np.array(E[k]))]
    at = lambda x0, z0, toe: lambda t: np.concatenate([round_((x0, 0, z0), theta(t)) + np.stack([np.interp(t, p[:, 0], p[:, 1]), 0 * t, np.interp(t, p[:, 0], p[:, 2])], -1), (toe + theta(t))[:, None], (18 * smooth(t, .55, .66) * (1 - smooth(t, 2.38, 2.55)))[:, None], 0 * t[:, None]], 1)
    c.ch['lf'] = [(0, np.zeros(6))]; c.ch['rf'] = [(0, np.zeros(6))]; c.add('lf', at(.127, -.042, 10)); c.add('rf', at(-.114, .015, 21.8)); c.k('lf2', (.095, -.770, -.170, 6, 42)); c.k('rf2', (-.090, -.690, -.300, 8, 58)); c.osc('lf2', (0, .01, .02, 0, 4), 2, .1); m = lambda t: (smooth(t, .60, .95) * (1 - smooth(t, 2.15, 2.44)))[:, None]
    for h in ('lfm', 'rfm'): c.ch[h] = [(0, [0.])]; c.add(h, m)
    return c
@clip
def air_guitar():
    """plays a guitar that is not there: wide legs, big strumming, the head goes with it; four beats of 0.48 s"""
    T = 1.92; c = Clip('air_guitar', T, 25, True, frame={'lh': 'up', 'rh': 'up', 'lhe': 'up', 'rhe': 'up'}, beats=4); d = wave(T, 4, .25); s = wave(T, 1, .1); c.k('headref', .8)
    drive(c, 'pel', (0, -.105, -.02), ((0, .028, 0), d), ((.045, 0, 0), s)); drive(c, 'pelr', (-6, 6, 0), ((0, 8, -3), s)); drive(c, 'chest', (-6, 4, 0), ((0, 9, 5), wave(T, 1, .16)), ((5, 0, 0), wave(T, 4, .1))); drive(c, 'head', (4, 0, 0), ((15, 0, 0), wave(T, 4, .18)), ((0, 10, 6), s)); c.k('lf', (.255, 0, .10, 24, 0, 0)); c.k('rf', (-.235, 0, -.10, 34, 0, 0))
    drive(c, 'lh', (.430, -.090, .300), ((.050, .030, 0), wave(T, 1, .3)), ((.012, .008, .010), wave(T, 8))); c.k('lhf', (-.20, .78, .60)); c.k('lhp', (-.52, .40, -.76)); c.k('lhe', (.62, -.76, -.10)); drive(c, 'rh', (-.075, -.330, .235), ((-.030, .105, .010), wave(T, 4, .25)), ((0, .010, 0), s)); c.k('rhf', (.72, -.55, .30)); c.k('rhp', (.15, -.10, -.98)); c.k('rhe', (-.85, -.35, -.35)); return c
