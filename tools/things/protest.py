"""Protest, music and press. What a motion clip holds is modelled in the space of that clip (upright, forward = +Z) and then fitted: o.fit(clip)."""
from bake import *
import labels as A
from street import HANG, dirty

BLK, DK = '1a1b1e', '26282c'


# ---------------------------------------------------------------- signs and flags (material 2 = printed sheet, picture chosen by `cell`)
def _sign(o, w, h, y0=-.58, top=None, pole=True, r=.011):
    """board with the print in front, plain card behind, on a wooden lath"""
    y1 = top or .46 + h; c = y1 - h / 2; bw = 2 if not Q.lo else 1; bow = lambda P: P + np.c_[0 * P[:, 0], 0 * P[:, 1], -.10 * P[:, 0] ** 2 / w]
    f = lambda q: sheet(lambda u, v: np.stack([(u - .5) * w, c + (v - .5) * h, 0 * u + r + .004], -1), 4 if not Q.lo else 1, 1, (1, 1, 1), SHEET, (1, 1), two=False, uv=(0, 0, 1, 1)); g = f(0); b = sheet(lambda u, v: np.stack([(.5 - u) * w, c + (v - .5) * h, 0 * u + r], -1), 4 if not Q.lo else 1, 1, 'e4dfd2', FABRIC, (1, 1), two=False)
    e = 4 if not Q.lo else 1; x = np.linspace(-w / 2, w / 2, e + 1); rim = np.array([[(q, c - h / 2) for q in x] + [(q, c + h / 2) for q in x[::-1]]])[0]; k = len(rim); R = np.stack([np.c_[rim, np.full(k, r)], np.c_[rim, np.full(k, r + .004)]]); o.add(*[q.map(bow) for q in (g.ao(.4), b, G(R.reshape(-1, 3), quads(2, k, True), 'd8d2c4', FABRIC, 40))])
    if pole:
        o.add(rbox((.0210, y1 - .03 - y0, .0190), .002, lambda P: mix('c9a06a', 'dcb988', noise(P * [60, 7, 60], 3)), WOOD, c=(0, (y1 - .03 + y0) / 2, 0)))
        if not Q.lo: o.add(*[quad((0, c + q * h * .32, -.0100), (-.060, 0, 0), (0, .022, 0), None, 'b9b4a6', PLASTIC, off=.0004).map(lambda P: P + np.c_[0 * P[:, 0], 0 * P[:, 1], np.where(np.abs(P[:, 0]) > .03, r + .0094, 0)]) for q in (1, -1)])
        o.grip2 = (0, -.33, 0)
    o.tip = (0, y1, 0); o.ao = .5; o.fit('sign_pump')


@item('sign_stick', .75, 'sign protest twohand melee', 'box')
def sign_stick(o): _sign(o, .72, .56)
@item('sign_wide', .80, 'sign protest twohand melee', 'box')
def sign_wide(o): _sign(o, .94, .46)
@item('sign_tall', .80, 'sign protest twohand melee', 'box')
def sign_tall(o): _sign(o, .62, .78)
@item('sign_hand', .30, 'sign protest', 'box')
def sign_hand(o): _sign(o, .62, .44, top=.405, pole=False)


def _flag(o, y0, y1, w, h, r, pole, nu, nv, tie=True):
    o.add(lathe([(0, y0), (r, y0), (r, y1 + .02), (0, y1 + .02)], pole, PLASTIC, 7, 4)); 
    if not Q.lo: o.add(ball(r * 1.7, r * 1.7, r * 1.7, 'd8b04a', METAL, 6, 4, c=(0, y1 + .03, 0)))
    x0 = r + .001; o.add(sheet(lambda u, v: np.stack([x0 + u * w, y1 - h + v * h, 0 * u], -1), nu, nv, (1, 1, 1), SHEET, (3, 1), uv=(0, 0, 1, 1)).ao(0))
    o.box = ((w / 2, (y0 + y1) / 2, 0), (w / 2, (y1 - y0) / 2, .05)); o.tip = (0, y1, 0)


@item('flag_big', .9, 'flag protest twohand', 'box')
def flag_big(o): _flag(o, -.32, 1.72, 1.30, .92, .0125, 'd9dcdf', 7, 3); o.grip2 = (0, -.22, 0); o.fit('flag_big')
@item('flag_small', .07, 'flag protest', 'box')
def flag_small(o): _flag(o, -.075, .50, .34, .24, .0042, 'efe9da', 5, 2); o.fit('flag_small')


# ---------------------------------------------------------------- noise
@item('megaphone', 1.25, 'megaphone protest', 'box', tint=[.92, .91, .88])
def megaphone(o):
    """pistol grip in the hand, mouthpiece at the lips, horn to the front"""
    n = 20 if not Q.lo else 9; ax = lambda g: g.rx(90).mv(0, .108, 0)                       # lathe axis +Y -> +Z
    o.add(ax(lathe([(.0480, .055), (.0540, .060), (.0560, .110), (.0640, .160), (.0820, .205), (.1080, .240), (.1130, .245, .002), (.1130, .251, .002)] if not Q.lo else [(.048, .055), (.058, .12), (.082, .205), (.113, .25)], 'ffffff', TINT, n, n, 50)), ax(lathe([(.1130, .251), (.1060, .241), (.0800, .206), (.0620, .165), (.0400, .120), (0, .120)] if not Q.lo else [(.113, .25), (.062, .165), (0, .13)], 'a8a8a8', TINT, n, n, 50)))
    if not Q.lo: o.add(ax(lathe([(.0420, .118), (.0500, .150), (.0440, .176), (.0200, .186), (0, .188)], DK, PLASTIC, 14, 6, 60)), ax(lathe([(.1130, .2445), (.1160, .2460), (.1160, .2520), (.1125, .2535)], BLK, RUBBER, n)))
    o.add(ax(lathe([(.0510, -.070), (.0530, -.064), (.0530, .056), (.0480, .060)], BLK, PLASTIC, n, n, 40)), ax(lathe([(.0380, -.121), (.0400, -.115), (.0360, -.095), (.0400, -.075), (.0510, -.070)], BLK, RUBBER, 16, 7, 60)), ax(lathe([(0, -.108), (.0260, -.110), (.0380, -.121)], '101113', RUBBER, 16, 7)))
    o.add(sweep([(0, -.070, .004), (0, -.060, .004), (0, .010, 0), (0, .052, -.004), (0, .064, -.004)], [.0130, .0145, .0140, .0145, .0160], [.0180, .0195, .0180, .0195, .0230], BLK, PLASTIC, 8, 5, p=3), rbox((.0100, .0340, .0080), .002, 'b83226', PLASTIC, c=(0, .026, .0200)) if not Q.lo else None)
    if not Q.lo: o.add(tube(spl([(0, .060, -.030), (.012, -.02, -.055), (.006, -.150, -.040), (-.004, -.210, -.010), (-.010, -.130, .020), (0, -.072, .010)], 10), .0022, '15161a', FABRIC, 4, 3, False), lathe([(.0095, 0), (.0090, .010), (0, .011)], 'c0c4c8', PLASTIC, 9).rz(-90).mv(.0525, .112, -.030))
    o.box = ((0, .075, .065), (.115, .15, .19)); o.fit('megaphone'); o.tip = (0, .108, .25)


@item('drum', 4.2, 'drum protest music worn', 'cyl', tint=[.16, .30, .62], at='hip')
def drum(o):
    """big drum on the hips, skin on top; the strap is an item of its own: drum_strap"""
    n = 24 if not Q.lo else 10; R, H, c = .200, .330, (0, .110, .335)
    o.add(lathe([(R - .012, -H), (R - .012, -.012)], lambda P: mix('ffffff', 'd0d0d0', smooth(noise(P * [12, 3, 12], 3), .4, .9)), TINT, n, n).mv(c), lathe([(R - .004, -.0010), (0, -.0010)], lambda P: mix('efe8d8', 'b9ab92', smooth(noise(P * 11, 5), .45, .9) * (1 - smooth(np.hypot(P[:, 0], P[:, 2]), .06, .17))), PLASTIC, n, n).mv(c), lathe([(0, -H + .002), (R - .004, -H + .002)], 'e4dccb', PLASTIC, n, n).mv(c))
    for y0 in (-.030, -H): o.add(lathe([(R - .012, y0 - .001), (R + .003, y0), (R + .004, y0 + .003), (R + .004, y0 + .026), (R, y0 + .030, .002), (R - .006, y0 + .030), (R - .008, y0 + .022)] if not Q.lo else [(R - .012, y0), (R + .004, y0), (R + .004, y0 + .030), (R - .008, y0 + .030)], 'b8bcc0', METAL, n, n, 30).mv(c))
    if not Q.lo:
        for i in range(8): a = 2 * pi * (i + .5) / 8; d = np.array([sin(a), 0, cos(a)]) * (R + .006); o.add(tube([d + [0, -H + .015, 0], d + [0, -.012, 0]], .0032, 'c8ccd0', METAL, 5, 3).mv(c), rbox((.020, .055, .014), .003, 'a8acb0', METAL).ry(degrees(a)).mv(d * .985 + [0, -.165, 0]).mv(c))
        o.add(*[tube(np.array([[s_ * (R + .010 + .010 * cos(q)), -.022 + .010 * sin(q), 0] for q in np.arange(8) * pi / 4]), .0016, 'c8ccd0', METAL, 4, 3, closed=True).ry(-28 * s_).mv(c) for s_ in (1, -1)])
    o.tip = c; o.box = ((c[0], c[1] - H / 2, c[2]), (R, H / 2, R))


@item('drum_strap', .15, 'drum protest worn', 'box', at='chest')
def drum_strap(o):
    """two bands over the shoulders and crossed behind, down to the rings of the drum"""
    for s_ in (1, -1): P = spl([(.192 * s_, -.185, .235), (.165 * s_, -.02, .208), (.115 * s_, .110, .170), (.092 * s_, .205, .070), (.080 * s_, .220, .005), (.055 * s_, .140, -.112), (0, .02, -.142 - .004 * s_), (-.105 * s_, -.085, -.128), (-.190 * s_, -.165, -.020), (-.205 * s_, -.190, .110), (-.192 * s_, -.190, .235)], 18, 8); o.add(sweep(P, .0190, .0016, BLK, FABRIC, 4, 4, p=9, up=(.7, .7, 0), crease=30))
    o.tip = (0, .2, 0)


@item('drumstick', .05, 'drum music protest', 'box')
def drumstick(o): o.add(lathe([(0, -.0980), (.0065, -.0970, .002), (.0078, -.0800), (.0074, .1400), (.0045, .2650), (.0040, .2760), (.0062, .2850), (.0055, .2960), (0, .3000)] if not Q.lo else [(0, -.098), (.0075, -.09), (.0074, .14), (.0045, .28), (0, .30)], lambda P: mix('e6c48c', 'c99b5a', noise(P * [80, 9, 80], 3)), WOOD, 7, 4)); o.tip = (0, .30, 0)


@item('pot', .85, 'kitchen protest metal melee', 'box')
def pot(o):
    """in the left hand: long handle, bottom to one side, open to +Z"""
    n = 22 if not Q.lo else 9; c = lambda P: mix('b9bdc1', '7d8185', smooth(noise(P * 26, 5) * .7 + .5 * smooth(P[:, 1], .018, .0), .5, .95)); ax = lambda g: g.rx(90).mv(0, .150, 0)
    o.add(ax(lathe([(0, -.002), (.0940, -.002, .010), (.1040, .010), (.1050, .1060), (.1090, .1080), (.1090, .1100)] if not Q.lo else [(0, -.002), (.104, .002), (.109, .11)], c, METAL, n, n, 40)), ax(lathe([(.1090, .1100), (.1030, .1080), (.1020, .0060), (0, .0020)] if not Q.lo else [(.109, .11), (.101, .004), (0, .004)], lambda P: mix('a4a8ac', '55585c', smooth(noise(P * 22, 7), .4, .9)), METAL, n, n, 40)))
    o.add(sweep([(0, .046, .075), (0, .030, .050), (0, .005, .008), (0, -.060, -.004), (0, -.075, -.004)], [.0100, .0090, .0120, .0120, .0080], [.0045, .0045, .0085, .0085, .0060], BLK, PLASTIC, 7, 4, p=3)); o.fit('bang_pot'); o.meta['clip_hand'] = 'handL'; o.tip = (0, .15, 0)


@item('spoon', .07, 'kitchen protest wood', 'box')
def spoon(o):
    o.add(sweep([(0, -.090, 0), (0, -.084, 0), (0, .05, 0), (0, .175, 0), (0, .200, 0)], [.0060, .0080, .0070, .0062, .0100], [.0050, .0065, .0058, .0050, .0055], lambda P: mix('c99a5e', 'e0b87c', noise(P * [60, 9, 60], 4)), WOOD, 7, 4), ball(.0270, .0390, .0110, lambda P: mix('a87c46', 'd6ac70', smooth(P[:, 1], .20, .26)), WOOD, 10, 6, 6, 3, c=(0, .235, 0))); o.tip = (0, .27, 0)


@item('vuvuzela', .12, 'horn protest music plastic', 'box', tint=[.95, .72, .10])
def vuvuzela(o):
    n = 14 if not Q.lo else 7; p = [(.0060, .163), (.0120, .165), (.0135, .160), (.0080, .140), (.0095, .100), (.0125, -.100), (.0165, -.240), (.0165, -.245), (.0215, -.247), (.0290, -.360), (.0400, -.440), (.0560, -.476), (.0580, -.480)]; p = p if not Q.lo else [p[i] for i in (1, 3, 5, 9, 12)]
    o.add(lathe(p[::-1], 'ffffff', TINT, n, n, 40), lathe([(0, -.35), (.0270, -.360), (.0380, -.440), (.0540, -.474), (.0580, -.480)] if not Q.lo else [(0, -.38), (.058, -.48)], '9a9a9a', TINT, n, n).inv()); o.grip2 = (0, -.185, 0); o.tip = (0, -.48, 0)


@item('air_horn', .32, 'horn protest plastic', 'cyl')
def air_horn(o):
    n = 14 if not Q.lo else 7; o.add(lathe([(0, -.074), (.0230, -.075, .002), (.0250, -.070)], 'b8bcc0', METAL, n, n), lathe([(.0250, -.070), (.0250, .030)], (1, 1, 1), LABEL, n, n, uv=A.uv('airhorn')).ry(90), lathe([(.0250, .030), (.0225, .042, .003), (.0110, .046), (.0110, .056)], 'b8bcc0', METAL, n, n))
    o.add(lathe([(.0160, .052), (.0170, .056), (.0170, .078), (0, .082)], BLK, PLASTIC, 10, 6), lathe([(.0070, -.018), (.0090, .010), (.0110, .040), (.0180, .072), (.0330, .098), (.0350, .104), (.0310, .101), (.0150, .070), (0, .060)] if not Q.lo else [(.007, -.018), (.011, .04), (.034, .103), (0, .06)], 'd9261f', PLASTIC, 14, 7, 50).rx(90).mv(0, .068, 0)); o.tip = (0, .068, .10)
    if not Q.lo: o.add(rbox((.014, .006, .022), .002, 'd9261f', PLASTIC, c=(0, .084, -.004)))


@item('whistle', .02, 'whistle protest police small worn', 'box', at='head')
def whistle(o):
    """between the lips, on a cord round the neck"""
    c = np.array([.004, .035, .112]); K = 'c8ccd0'; o.add(lathe([(.0105, -.0085), (.0110, -.0080), (.0110, .0080), (.0105, .0085)], K, METAL, 12, 6).rz(90).mv(c + [0, -.006, .034]), *[lathe([(.0105, 0), (0, 0)], K, METAL, 12, 6).rz(-90 * s_).mv(c + [.0085 * s_, -.006, .034]) for s_ in (1, -1)], prism([(-.004, .0015), (.034, .0050), (.034, -.0040), (-.004, -.0035)], .0150, K, METAL, .001, 'x', c=c))
    if not Q.lo: o.add(quad(c + [0, .0055, .024], (.0055, 0, 0), (0, .0008, -.0030), None, '0a0a0b', MATTE), tube(np.array([[0, .0050 * sin(q) - .008, .0500 + .0050 * cos(q)] for q in np.arange(8) * pi / 4]) + c, .0009, K, METAL, 4, 3, closed=True)); 
    o.add(tube(spl([c + [0, -.010, .055], (.030, -.020, .150), (.062, -.075, .110), (.075, -.070, .020), (.050, -.030, -.070), (0, -.018, -.090), (-.050, -.030, -.070), (-.075, -.070, .020), (-.062, -.075, .110), (-.030, -.020, .150), c + [0, -.010, .055]], 18, 8), .0018, '1c1d20', FABRIC, 4, 3, False)); o.tip = tuple(c + [0, 0, .04])


# ---------------------------------------------------------------- light and smoke
@item('smoke_flare', .16, 'smoke protest', 'cyl', tint=[.85, .30, .55])
def smoke_flare(o):
    n = 12 if not Q.lo else 6; o.add(lathe([(0, -.082), (.0170, -.082, .002), (.0180, -.078), (.0180, -.060)], 'ffffff', TINT, n, n), lathe([(.0180, -.060), (.0180, .080)], (1, 1, 1), LABEL, n, n, uv=A.uv('flare')).ry(90), lathe([(.0180, .080), (.0180, .104), (.0165, .106), (.0100, .1055), (.0095, .098), (0, .098)] if not Q.lo else [(.018, .08), (.018, .106), (0, .104)], 'ffffff', TINT, n, n)); o.tip = (0, .106, 0)
    if not Q.lo: o.add(lathe([(.0095, .0985), (0, .0985)], '1a1412', MATTE, 10), lathe([(.0182, -.066), (.0190, -.064), (.0190, -.060), (.0182, -.058)], '26282c', PLASTIC, n))


@item('torch_light', .30, 'light protest', 'cyl')
def torch_light(o):
    """battery torch of the night marches: a flame of plastic that shines, no fire"""
    n = 12 if not Q.lo else 6; o.add(lathe([(0, -.160), (.0130, -.160, .003), (.0145, -.120), (.0160, .080), (.0260, .120), (.0420, .165), (.0440, .176), (.0400, .177), (.0250, .160), (0, .156)] if not Q.lo else [(0, -.16), (.014, -.15), (.016, .08), (.044, .175), (0, .16)], lambda P: mix('3a2a1c', '5a4028', noise(P * [40, 12, 40], 3)), PLASTIC, n, n, 45))
    a = np.arange(n) / n * 2 * pi; R = []
    for y, r, tw, q in ((.158, .0250, 0, .10), (.190, .0400, .5, .16), (.225, .0370, 1.1, .20), (.265, .0230, 1.9, .24), (.300, .0100, 2.7, .1), (.325, .0010, 3.2, 0)) if not Q.lo else ((.16, .026, 0, 0), (.20, .040, 0, 0), (.265, .023, 0, 0), (.32, .001, 0, 0)): k = r * (1 + q * np.cos(3 * a)); w = a + tw * .5; R.append(np.stack([k * np.sin(w) + .008 * sin(tw * 2), np.full(n, y), k * np.cos(w) + .006 * cos(tw * 2)], 1))
    o.add(loft(R, lambda P: mix('ff9a2e', 'fff0b0', smooth(P[:, 1], .30, .17)), GLOW, (False, True), 80).ao(0)); o.tip = (0, .24, 0)


# ---------------------------------------------------------------- press
@item('microphone', .32, 'press music', 'cyl')
def microphone(o):
    n = 12 if not Q.lo else 6; o.add(lathe([(0, -.105), (.0110, -.105, .002), (.0125, -.098), (.0145, .020), (.0190, .105), (.0215, .128, .002), (.0215, .136)], BLK, DARK, n, n, 45)); o.fit('mic_talk'); o.tip = (0, .165, 0); foam = ball(.0305, .0340, .0305, lambda P: mix('121315', '26282b', noise(P * 700, 3)), FABRIC, 12, 7, 7, 4, c=(0, .163, 0)); o.add(foam)
    if not Q.lo: o.add(rbox((.006, .014, .005), .001, '3a3d42', PLASTIC, c=(0, .045, .0165)))


def _cube(o, lab):
    h = .031; y = .100; o.add(rbox((2 * h, 2 * h, 2 * h), .003, A_COL[lab], PLASTIC, c=(0, y, 0)), *[quad((0, 0, h + .0004), (h - .0035, 0, 0), (0, h - .0035, 0), A.uv('mic_' + lab)).ry(90 * i).mv(0, y, 0) for i in range(4)]); o.fit('mic_talk')
A_COL = dict(dekel='0f5c4a', sdera='3c1450', mazgan='bfe6f2', doda='b8285a')
for _k in A_COL: item('mic_cube_' + _k, .03, 'press', 'box')(lambda o, k=_k: _cube(o, k))


@item('camera_video', 5.8, 'camera press', 'box')
def camera_video(o):
    """rests on the right shoulder, the hand sits on the lens grip"""
    o.add(rbox((.105, .165, .250), .008, '232529', PLASTIC, c=(0, .015, -.030)), rbox((.098, .140, .100), .006, '2f3237', PLASTIC, c=(0, .010, -.205)), rbox((.070, .020, .170), .006, BLK, RUBBER, c=(0, -.078, -.060)))
    n = 16 if not Q.lo else 8; z = lambda g: g.rx(90).mv(0, .020, 0); o.add(z(lathe([(.0400, .090), (.0420, .110), (.0420, .200), (.0520, .215), (.0540, .290), (.0600, .300), (.0600, .345), (.0560, .347)], BLK, PLASTIC, n, n, 35)), z(lathe([(.0560, .347), (.0520, .330), (.0480, .318), (0, .326)], '0e1420', METAL, n, n, 60)))
    o.add(rbox((.024, .022, .190), .006, BLK, PLASTIC, c=(0, .150, -.010)), rbox((.022, .050, .022), .003, BLK, PLASTIC, c=(0, .122, .072)), rbox((.022, .050, .022), .003, BLK, PLASTIC, c=(0, .122, -.092)))
    o.add(rbox((.110, .046, .060), .008, BLK, PLASTIC, c=(.070, .075, .115)), lathe([(.0200, 0), (.0240, .010), (.0240, .060), (.0200, .066), (0, .060)], BLK, RUBBER, 10, 6).rx(-90).mv(.098, .075, .090))
    if not Q.lo:
        o.add(z(lathe([(.0545, .232), (.0570, .234), (.0570, .272), (.0545, .274)], '33363b', RUBBER, n)), rbox((.036, .046, .080), .010, BLK, RUBBER, c=(-.056, .012, .170)), quad((.0530, .020, -.030), (0, 0, -.060), (0, .040, 0), None, '3a3e45', PLASTIC), quad((.0533, .045, -.030), (0, 0, -.034), (0, .0106, 0), A.uv('cam')), quad((-.0530, .055, -.060), (0, 0, .034), (0, .0106, 0), A.uv('cam')))
        o.add(tube([(-.005, .178, .080), (-.005, .178, .250)], .0100, BLK, PLASTIC, 8, 4), tube([(-.005, .178, .110), (-.005, .178, .230)], .0190, '3a3a3c', FABRIC, 9, 4, 'dome'), quad((.030, -.01, -.2555), (-.004, 0, 0), (0, .004, 0), None, 'ff3420', GLOW), *[rbox((.012, .008, .008), .001, '9a9da2', PLASTIC, c=(.054, -.030 - .018 * i, .02)) for i in range(2)])
    o.add(rbox((.120, .070, .024), .004, BLK, PLASTIC, c=(0, .225, .070)), quad((0, .225, .0826), (.054, 0, 0), (0, .029, 0), None, 'fff6e0', GLOW), rbox((.014, .040, .014), 0, BLK, PLASTIC, c=(0, .180, .070))); o.fit('camera_shoulder'); o.tip = (0, .02, .35)


@item('camera_photo', 1.35, 'camera press small', 'box')
def camera_photo(o):
    """right hand on the grip, lens to the front"""
    cx = .062; o.add(rbox((.132, .092, .052), .010, '1d1e21', PLASTIC, c=(cx, .004, .004)), rbox((.034, .094, .036), .012, '141517', RUBBER, c=(.012, .002, .022)), prism([(cx - .034, .048), (cx + .034, .048), (cx + .020, .080, .006), (cx - .020, .080, .006)], .046, '1d1e21', PLASTIC, .003, 'z', c=(0, 0, .004)))
    n = 16 if not Q.lo else 8; z = lambda g: g.rx(90).mv(cx + .008, -.002, 0); o.add(z(lathe([(.0360, .028), (.0370, .034), (.0370, .070), (.0400, .078), (.0400, .110), (.0420, .118), (.0420, .150), (.0385, .152)], '17181a', PLASTIC, n, n, 35)), z(lathe([(.0385, .152), (.0350, .136), (0, .142)], '101828', METAL, n, n, 60)))
    if not Q.lo: o.add(z(lathe([(.0402, .084), (.0416, .086), (.0416, .104), (.0402, .106)], '2c2e33', RUBBER, n)), z(lathe([(.0422, .121), (.0426, .122), (.0426, .124), (.0422, .125)], 'c4271c', PLASTIC, n)), lathe([(.0085, 0), (.0085, .008), (0, .009)], '3a3d42', METAL, 9).mv(.014, .050, .022), lathe([(.0110, 0), (.0110, .009), (0, .010)], '2a2c30', DARK, 10).mv(.110, .050, .004), quad((cx, .062, .0275), (.016, 0, 0), (0, .005, 0), A.uv('cam')), quad((cx, -.004, -.0224), (-.038, 0, 0), (0, .026, 0), None, '1a2430', METAL), rbox((.030, .016, .010), .004, '0e0f11', RUBBER, c=(cx, .064, -.022)))
    if not Q.lo: o.add(sweep(spl([(-.002, .036, .004), (-.040, -.030, -.030), (-.020, -.150, -.030), (.060, -.210, -.020), (.140, -.150, -.020), (.155, -.030, -.020), (.130, .036, .004)], 13), .0110, .0012, BLK, FABRIC, 4, 4, p=9, up=(0, 0, 1), crease=30))
    o.fit('mic_offer'); o.tip = (cx, 0, .15)


def _stand(o, h, r, spread=.42, hub=.62, col=BLK, y0=.0):
    """light three-legged stand"""
    o.add(tube([(0, .20, 0), (0, hub + .25, 0)], r, col, DARK, 7, 4), tube([(0, hub + .20, 0), (0, h, 0)], r * .72, 'a8acb0', METAL, 7, 4), lathe([(r * 1.7, hub + .20), (r * 1.9, hub + .21), (r * 1.9, hub + .25), (r * 1.7, hub + .26)], col, PLASTIC, 8, 5))
    for i in range(3): q = 120 * i + 30; o.add(tube([(0, hub, r), (0, .012, spread)], r * .62, col, DARK, 5, 3).ry(q), tube([(0, .22, r), (0, hub * .52, spread * .5)], r * .45, col, DARK, 4, 3, False).ry(q) if not Q.lo else None, rbox((.020, .020, .026), 0, '2a2c30', RUBBER, c=(0, .010, spread)).ry(q) if not Q.lo else None)
    o.add(lathe([(r * 1.6, hub - .03), (r * 1.9, hub - .02), (r * 1.9, hub + .02), (r * 1.6, hub + .03)], col, PLASTIC, 8, 5), lathe([(r * 1.5, .185), (r * 1.7, .19), (r * 1.7, .23), (r * 1.5, .235)], col, PLASTIC, 8, 5) if not Q.lo else None)


@item('tripod', 4.6, 'press camera', 'box')
def tripod(o):
    """stands on the floor; the camera goes on top (field `top`)"""
    _stand(o, 1.36, .0165, .46, .98); o.add(rbox((.080, .050, .080), .010, BLK, PLASTIC, c=(0, 1.385, 0)), rbox((.070, .018, .150), .004, '33363b', PLASTIC, c=(0, 1.420, 0)), tube([(.020, 1.385, -.03), (.055, 1.250, -.330)], .0075, BLK, METAL, 5, 3), tube([(.044, 1.292, -.236), (.057, 1.243, -.345)], .0130, BLK, RUBBER, 7, 4)); o.meta['top'] = [0, 1.43, 0]; o.hold((0, .80, 0), **HANG); o.tip = (0, 1.43, 0)


@item('light_panel', 3.4, 'light press', 'box')
def light_panel(o):
    """lamp of the television crews on its stand"""
    _stand(o, 1.98, .0125, .40, .55); y = 2.02; t = lambda g: g.rx(10, (0, y, 0)); o.add(t(rbox((.420, .300, .040), .006, BLK, PLASTIC, c=(0, y, .030))), t(quad((0, y, .0505), (.196, 0, 0), (0, .136, 0), None, 'fff4de', GLOW)))
    if not Q.lo:
        o.add(t(rbox((.460, .012, .012), .002, '3a3d42', METAL, c=(0, y - .160, .030))), *[t(rbox((.012, .170, .012), .002, '3a3d42', METAL, c=(.224 * s_, y - .080, .030))) for s_ in (1, -1)], t(rbox((.110, .130, .035), .005, '33363b', PLASTIC, c=(0, y - .02, -.006))))
        for s_ in (1, -1): o.add(t(sheet(lambda u, v, s_=s_: np.stack([s_ * (.212 + .075 * u), y + (v - .5) * (.29 + .06 * u), .052 + .085 * u], -1), 1, 1, BLK, PLASTIC)))
        o.add(tube(spl([(0, y - .08, -.03), (.03, 1.6, -.05), (.012, 1.0, -.03), (.03, .4, -.04), (.10, .02, -.12)], 10), .0035, '101113', RUBBER, 4, 3, False))
    o.hold((0, .95, 0), **HANG); o.tip = (0, y, .06)


@item('mic_boom', 1.4, 'press twohand', 'box')
def mic_boom(o):
    """long pole with a furry wind cover"""
    o.add(tube([(0, -.42, 0), (0, .45, 0)], .0130, BLK, PLASTIC, 8, 4), tube([(0, .45, 0), (0, 1.25, 0)], .0100, '33363b', PLASTIC, 7, 4), tube([(0, 1.25, 0), (0, 1.95, 0)], .0078, BLK, PLASTIC, 7, 4), *[lathe([(.0145, y), (.0160, y + .004), (.0160, y + .034), (.0130, y + .038)], '55585d', METAL, 8, 5) for y in (.43, 1.23)])
    n = 12 if not Q.lo else 6; r = np.random.default_rng(5); fur = lathe([(.0060, -.130), (.0360, -.112), (.0460, -.060), (.0470, .080), (.0400, .128), (.0140, .150), (0, .152)], lambda P: mix('6f6a62', 'a39c90', noise(P * [160, 40, 160], 3)), FABRIC, n, n, 80); fur = fur.map(lambda P: P * (1 + .12 * (noise(P * 60, 8) - .5))[:, None]) if not Q.lo else fur; o.add(fur.rx(68).mv(0, 1.97, .05), rbox((.018, .060, .018), .004, BLK, RUBBER, c=(0, 1.95, .012)))
    if not Q.lo: o.add(tube(np.stack([.0145 * np.sin(np.linspace(0, 38, 60)), np.linspace(-.40, .43, 60), .0145 * np.cos(np.linspace(0, 38, 60))], 1), .0022, '101113', RUBBER, 3, 3, False))
    o.grip2 = (0, -.36, 0); o.tip = (0, 1.97, .18); o.fit('flag_big')


@item('press_vest', 2.2, 'press worn vest', 'box', at='chest')
def press_vest(o):
    """dark blue vest with plates, large letters in front and behind"""
    K = lambda P: mix('17233f', '223358', smooth(noise(P * 24, 3), .35, .95)); w, y0, y1 = .300, -.255, .115
    def plate(z, s_, k, lab):
        f = lambda P: np.stack([P[:, 0] * s_, P[:, 1], s_ * (z + P[:, 2] - (k - np.sqrt(np.maximum(k * k - P[:, 0] ** 2, 1e-4))) - .018 * smooth(P[:, 1], -.02, .115) * (1 if s_ > 0 else .4))], 1)
        from shapely.geometry import Polygon; p = Polygon([(-w / 2, y0), (w / 2, y0), (w / 2, y1 - .070), (w / 2 - .038, y1), (-w / 2 + .038, y1), (-w / 2, y1 - .070)]); g = panel(p, .030, K, FABRIC, .062 if not Q.lo else .15, None, .006, 50).map(f); a, b = .132, .054; L_ = sheet(lambda u, v: np.stack([(u - .5) * 2 * a, -.045 + (v - .5) * 2 * b, 0 * u + .0165], -1), 5 if not Q.lo else 2, 1, (1, 1, 1), LABEL, (2, 1), two=False, uv=A.uv('press')).map(f).ao(1, False); o.add(g, L_)
        if not Q.lo: o.add(*[rbox((.074, .085, .026), .007, K, FABRIC, c=(x, y0 + .058, .028)).map(f) for x in ((-.092, 0, .092) if s_ > 0 else ())])
    plate(.196, 1, .26, 'press'); plate(.158, -1, .30, 'press')
    for s_ in (1, -1):
        o.add(sweep(spl([(.094 * s_, .085, .172), (.098 * s_, .160, .140), (.098 * s_, .222, .050), (.096 * s_, .226, -.020), (.094 * s_, .165, -.115), (.094 * s_, .090, -.142)], 9, 4), .0290, .0070, K, FABRIC, 6, 4, p=5, up=(1, 0, 0), crease=40))
        for y in (-.110, -.205) if not Q.lo else (-.16,): o.add(sweep(spl([(.140 * s_, y, .150), (.196 * s_, y, .085), (.212 * s_, y, .0), (.196 * s_, y, -.085), (.140 * s_, y, -.128)], 7, 4), .0330 if not Q.lo else .07, .0045, K, FABRIC, 6, 4, p=6, up=(0, 1, 0), crease=40))
    o.tip = (0, 0, .2); o.ao = .7


@item('live_backpack', 5.5, 'press worn backpack', 'box', at='back')
def live_backpack(o):
    """transmitter with a row of aerials"""
    o.add(rbox((.300, .420, .150), .020, BLK, FABRIC, c=(0, -.060, -.205)), rbox((.250, .160, .030), .010, DK, FABRIC, c=(0, -.150, -.292)), rbox((.180, .070, .018), .004, '33363b', PLASTIC, c=(0, .070, -.285)))
    for i in range(5 if not Q.lo else 3): x = (i - (2 if not Q.lo else 1)) * (.055 if not Q.lo else .11); o.add(tube([(x, .150, -.215), (x, .285, -.225)], .0075, '101113', PLASTIC, 6, 3))
    if not Q.lo: o.add(*[quad((-.060 + .024 * i, .078, -.2945), (-.0045, 0, 0), (0, .0045, 0), None, c, GLOW) for i, c in enumerate(('38d040', '38d040', '38d040', 'ff8a20'))], quad((.045, .072, -.2945), (-.026, 0, 0), (0, .018, 0), None, '2a6a8a', GLOW))
    _straps(o); o.tip = (0, 0, -.2)


def _straps(o, col=BLK, y0=-.215, zb=-.135):
    """shoulder straps of a backpack"""
    for s_ in (1, -1): o.add(sweep(spl([(.085 * s_, .110, zb + .005), (.088 * s_, .205, -.060), (.090 * s_, .222, .020), (.094 * s_, .170, .120), (.108 * s_, .060, .178), (.140 * s_, -.080, .175), (.180 * s_, -.180, .090), (.170 * s_, y0, -.060), (.125 * s_, y0 - .010, zb)], 14, 6), lambda d: np.interp(d, [0, .1, .55, .7, 1], [.026, .030, .028, .014, .013]), lambda d: np.interp(d, [0, .1, .55, .7, 1], [.006, .008, .007, .002, .002]), col, FABRIC, 6, 4, p=4, up=(1, 0, 0), crease=40))


@item('step_ladder', 4.2, 'press metal climb heavy', 'box')
def step_ladder(o):
    """aluminium step-ladder of the photographers"""
    AL = 'b8bcc0'; h = .86; W0, W1 = .235, .185
    for s_ in (1, -1): o.add(tube([(W0 * s_, .010, .260), (W1 * s_, h, -.020)], .0165, AL, METAL, 4, 4), tube([(W0 * .95 * s_, .010, -.330), (W1 * .95 * s_, h - .03, -.060)], .0130, AL, METAL, 4, 4), *([rbox((.036, .026, .044), .003, BLK, RUBBER, c=(W0 * s_, .013, .258)), rbox((.032, .026, .036), .003, BLK, RUBBER, c=(W0 * .95 * s_, .013, -.328)), tube([(W0 * .9 * s_, .40, .135), (W0 * .88 * s_, .40, -.195)], .0050, 'd8a820', METAL, 4, 3, False)] if not Q.lo else []))
    for i in range(3): t = (i + 1) / 3; y = h * t; w = W0 + (W1 - W0) * t; z = .260 - .280 * t; o.add(rbox((2 * w + (.02 if i < 2 else .06), .026, .085 if i < 2 else .200), .004, AL if i < 2 else '3a3d42', METAL if i < 2 else PLASTIC, c=(0, y, z - (0 if i < 2 else .030))))
    if not Q.lo: o.add(*[quad((0, h * (i + 1) / 3 + .0134, .260 - .280 * (i + 1) / 3 + .022), (.19 - .015 * i, 0, 0), (0, 0, -.004), None, 'b8285a', FABRIC) for i in range(2)])
    o.hold((-.0725, h + .004, -.145), (-1, 0, 0), (0, -1, 0)); o.grip2 = (.0725, h + .004, -.145); o.tip = (0, .02, .1)


@item('mic_cluster', 3.6, 'press', 'box')
def mic_cluster(o):
    """stand with the microphones of all outlets for a statement"""
    o.add(lathe([(0, 0), (.150, 0), (.150, .012, .004), (.030, .024), (.012, .030)], BLK, DARK, 16, 8), tube([(0, .02, 0), (0, 1.12, 0)], .0110, BLK, DARK, 7, 4)); r = [(-.085, 1.17, .01, 24, 'dekel'), (-.030, 1.20, .035, 9, 'sdera'), (.030, 1.18, .035, -8, 'mazgan'), (.088, 1.17, .01, -25, 'doda')]
    for x, y, z, a, k in r:
        h = .027; q = [lathe([(.0095, -.10), (.0130, .06), (.0180, .062)], BLK, DARK, 7, 4), rbox((2 * h,) * 3, 0, A_COL[k], PLASTIC, c=(0, .020, 0)), *[quad((0, .020, h + .0004), (h - .002, 0, 0), (0, h - .002, 0), A.uv('mic_' + k)).ry(b) for b in ((0, 90, 180, 270) if not Q.lo else (0,))], ball(.0270, .0310, .0270, '1a1b1e', FABRIC, 9, 6, 5, 3, c=(0, .086, 0))]; o.add(join(q).rz(a).rx(18).mv(x, y, z))
    if not Q.lo: o.add(*[tube(spl([(x * .8, y - .08, z), (x * .4, 1.0, -.02), (.012, .7, -.015), (-.012, .3, -.015), (x * 1.4, .02, -.12)], 8), .0028, '101113', RUBBER, 3, 3, False) for x, y, z, a, k in r], rbox((.20, .016, .030), .004, '3a3d42', PLASTIC, c=(0, 1.105, .005)))
    o.hold((0, .85, 0), **HANG); o.tip = (0, 1.25, .04)
