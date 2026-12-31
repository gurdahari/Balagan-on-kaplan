"""What is printed on shirts: python prints.py <folder with fonts (OFL)> <game/assets/chars>
Writes prints_0.webp to prints_3.webp (1024 x 512, eight pictures of 256 x 256 each, see-through). All slogans, bands, courses and clubs are invented; the two words of delivery companies come from tools/brands. Numbers 27 and 28 of the list are tattoos (looks.js ink), 25 and 26 badges on a string."""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F, OUT = sys.argv[1], sys.argv[2]; N, K = 256, 4; W, D = (236, 232, 222), (26, 27, 31); font = lambda n, s, w=None: _var(ImageFont.truetype(f'{F}/{n}.ttf', int(s * K)), w)
def _var(f, w):
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
class T:
    def __init__(s): s.im = Image.new('RGBA', (N * K, N * K), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def text(s, t, y, f, c, x=128, rtl=None, wide=None):
        rtl = any('\u0590' < q < '\u05ff' for q in t) if rtl is None else rtl; k = dict(direction='rtl') if rtl else {}; b = s.d.textbbox((0, 0), t, font=f, **k); w, h = b[2] - b[0], b[3] - b[1]; q = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - b[0], 4 - b[1]), t, font=f, fill=c, **k)
        if wide and w > wide * K or wide and wide < 0: q = q.resize((int(abs(wide) * K), int(q.height * (abs(wide) * K / w if wide > 0 else 1))), Image.LANCZOS)
        s.im.alpha_composite(q, (int(x * K - q.width / 2), int(y * K))); return s
    def arc(s, t, cx, cy, r, f, c, a0=0, step=1.):
        """letters on a circle, a0 = angle of the middle, 0 = top"""
        rtl = any('\u0590' < q < '\u05ff' for q in t); t = t[::-1] if rtl else t; ws = [s.d.textlength(q, font=f) * step + 2 * K for q in t]; tot = sum(ws); a = -tot / 2
        for q, w in zip(t, ws):
            m = Image.new('RGBA', (int(120 * K), int(120 * K)), (0, 0, 0, 0)); ImageDraw.Draw(m).text((60 * K, 60 * K), q, font=f, fill=c, anchor='mm'); an = (a + w / 2) / (r * K) + a0; m = m.rotate(-math.degrees(an), Image.BICUBIC); s.im.alpha_composite(m, (int((cx + r * math.sin(an)) * K - 60 * K), int((cy - r * math.cos(an)) * K - 60 * K))) if 0 <= (cx + r * math.sin(an)) * K - 60 * K and 0 <= (cy - r * math.cos(an)) * K - 60 * K else s.im.paste(m, (int((cx + r * math.sin(an)) * K - 60 * K), int((cy - r * math.cos(an)) * K - 60 * K)), m); a += w
        return s
    def e(s, x, y, rx, ry, c, w=0): s.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=None if w else c, outline=c if w else None, width=int(w * K)); return s
    def p(s, L, c): s.d.polygon([(x * K, y * K) for x, y in L], fill=c); return s
    def l(s, L, c, w): s.d.line([(x * K, y * K) for x, y in L], fill=c, width=int(w * K), joint='curve'); return s
    def r(s, x0, y0, x1, y1, c, rad=0): s.d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], rad * K, fill=c); return s
def course(c, top, mid, low, draw):
    t = T(); f = font('SecularOne-Regular', 30); t.text(top, 14, font('SecularOne-Regular', 34), c, wide=232); draw(t, c); t.text(mid, 178, font('SecularOne-Regular', 26), c, wide=230); t.text(low, 212, font('Assistant', 22, 700), c, wide=236); return t
def snail(t, c): t.e(138, 112, 40, 40, c, 7).e(138, 112, 24, 24, c, 6).e(138, 112, 8, 8, c); t.l([(62, 150), (190, 150), (206, 138)], c, 9).l([(62, 150), (50, 128)], c, 8).l([(50, 128), (42, 108)], c, 4).l([(54, 126), (58, 106)], c, 4); t.r(34, 86, 78, 100, c, 6)
def tent(t, c): t.p([(40, 158), (118, 72), (196, 158)], c); t.p([(100, 158), (118, 104), (136, 158)], (0, 0, 0, 0)); t.e(200, 86, 22, 22, c); t.e(209, 80, 19, 19, (0, 0, 0, 0)); t.text('z z z', 74, font('Fredoka', 24, 600), c, x=60)
def skyline(t, c, y=126):
    for x, w, h in ((22, 20, 40), (46, 14, 62), (64, 24, 30), (92, 18, 84), (114, 18, 70), (136, 22, 92), (162, 16, 48), (182, 26, 60), (212, 20, 34)): t.r(x, y - h, x + w, y, c)
    t.e(147, y - 92, 11, 11, c)
def build():
    L = []; A = L.append
    A(course(W, 'קורס מש״קי אפסנאות', 'מחזור נובמבר 25', 'לאט, אבל לא היום', snail)); A(course(D, 'פלוגה ב׳ · מסלול 25', 'מי שנרדם, הפסיד', 'היה שווה. כמעט.', tent))
    t = T(); skyline(t, W); t.text('TLV', 132, font('Rubik', 118, 800), W, wide=-224); A(t)
    t = T(); [t.r(28, 62 + i * 13, 228, 62 + i * 13 + 10 - i, c) for i, c in enumerate([(214, 88, 44), (222, 122, 48), (232, 160, 62), (240, 196, 92), (74, 140, 150), (44, 98, 122)])]; t.e(128, 74, 46, 46, (228, 92, 52)); t.r(60, 100, 196, 122, (0, 0, 0, 0)); t.text('תל אביב', 142, font('SuezOne-Regular', 66), D, wide=214); t.text('עיר ללא הפסקת חשמל', 214, font('Heebo', 20, 600), D, wide=210); A(t)
    t = T(); t.e(128, 122, 88, 88, (40, 112, 140)); t.e(128, 108, 34, 34, (240, 180, 70)); t.d.pieslice([40 * K, 34 * K, 216 * K, 210 * K], 8, 172, fill=(232, 236, 232)); [t.d.arc([(54 + i * 50) * K, 118 * K, (104 + i * 50) * K, 158 * K], 0, 180, fill=(40, 112, 140), width=7 * K) for i in range(3)]; t.text('GORDON BEACH', 216, font('Rubik', 24, 800), (214, 96, 52), wide=214); t.text('SURF & HUMMUS', 8, font('Rubik', 18, 600), (214, 96, 52), wide=200); A(t)
    t = T(); t.text('מרתון תל אביב', 24, font('Heebo', 40, 800), W, wide=232); t.text('42.2', 74, font('Rubik', 92, 800), (240, 150, 50), wide=-206); t.text('סיימתי. הלכתי חצי.', 178, font('Heebo', 28, 600), W, wide=226); t.r(22, 216, 234, 222, (240, 150, 50)); A(t)
    t = T(); t.text('10', 10, font('Rubik', 250, 800), D, wide=-196); A(t); t = T(); t.text('7', 10, font('Rubik', 250, 800), W, wide=-128); A(t)
    t = T(); t.l([(74, 40), (38, 82), (74, 124)], (110, 214, 190), 11).l([(182, 40), (218, 82), (182, 124)], (110, 214, 190), 11).l([(146, 32), (112, 132)], W, 11); t.text('SHAKSHUKA LABS', 150, font('Rubik', 40, 700), W, wide=232); t.text('we fry your data', 200, font('Rubik', 24, 400), (110, 214, 190), wide=200); A(t)
    t = T(); t.r(30, 50, 226, 150, D, 14); t.text('בסטלת׳', 66, font('Heebo', 64, 800), W, wide=176); t.text('אל תשאלו מה אנחנו עושים', 164, font('Heebo', 24, 600), D, wide=226); t.text('גם אנחנו לא יודעים', 198, font('Heebo', 22, 400), D, wide=190); A(t)
    t = T(); o, b = (222, 138, 58), (120, 66, 28); t.e(128, 150, 66, 56, o); t.e(128, 88, 46, 40, o); t.p([(86, 70), (90, 26), (118, 54)], o); t.p([(170, 70), (166, 26), (138, 54)], o); [t.l([(100 + i * 28, 104), (96 + i * 30, 128)], b, 5) for i in range(3)]; t.e(110, 88, 8, 10, (236, 226, 150)); t.e(146, 88, 8, 10, (236, 226, 150)); t.e(110, 88, 3, 9, D); t.e(146, 88, 3, 9, D); t.p([(122, 101), (134, 101), (128, 108)], (90, 40, 40)); [t.l([(100, 100 + i * 7), (62, 94 + i * 12)], (240, 232, 214), 2).l([(156, 100 + i * 7), (194, 94 + i * 12)], (240, 232, 214), 2) for i in range(3)]; t.l([(190, 176), (222, 150), (214, 116)], o, 15); t.text('הבוס של הרחוב', 212, font('SecularOne-Regular', 30), o, wide=214); A(t)
    t = T(); t.text('הצפירה', 16, font('Karantina-Bold', 92), (226, 60, 48), wide=-226); t.text('הרביעית', 84, font('Karantina-Bold', 92), W, wide=-226); t.p([(140, 158), (96, 200), (124, 198), (108, 236), (162, 188), (134, 188), (156, 158)], (240, 200, 60)); t.text('סיבוב', 172, font('Assistant', 24, 700), W, x=206); t.text('2026', 172, font('Assistant', 24, 700), W, x=48); A(t)
    t = T(); t.text('יהיה', 26, font('GveretLevin-Regular', 104), D, wide=200); t.text('בסדר', 118, font('GveretLevin-Regular', 112), D, wide=224); A(t); t = T(); t.text('נשמה', 58, font('Karantina-Bold', 150), W, wide=-232); t.text('NESHAMA', 194, font('Rubik', 26, 400), W, wide=-228); A(t)
    t = T(); g1, g2 = (58, 104, 48), (176, 204, 108); t.e(128, 142, 66, 78, g1); t.p([(70, 116), (100, 38), (156, 38), (186, 116)], g1); t.e(128, 60, 33, 32, g1); t.e(128, 142, 54, 66, g2); t.p([(82, 116), (106, 48), (150, 48), (174, 116)], g2); t.e(128, 158, 28, 30, (120, 74, 40)); t.e(110, 100, 5, 6, D); t.e(146, 100, 5, 6, D); t.d.arc([112 * K, 100 * K, 144 * K, 122 * K], 10, 170, fill=D, width=4 * K); t.text('הבשלתי', 226, font('Fredoka', 28, 600), g1, wide=150); A(t)
    t = T(); q = (92, 196, 196); [t.r(x, y, x + w, 150, q, w / 2) for x, y, w in ((78, 60, 22), (103, 34, 22), (131, 34, 22), (156, 60, 22))]; t.r(76, 110, 180, 196, q, 40); t.e(62, 138, 14, 32, q).e(194, 138, 14, 32, q); t.e(128, 142, 30, 20, W); t.e(128, 142, 13, 13, (40, 90, 160)); t.e(128, 142, 6, 6, D); t.text('נשימה עמוקה', 210, font('PlaypenSansHebrew', 26, 600), W, wide=200); A(t)
    B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brands')
    for n, w in (('wolt', 246), ('10bis', 246)):  # words of real companies, white, for their couriers
        t = T(); q = Image.open(f'{B}/{n}.png').convert('RGBA'); a = q.getchannel('A'); q = Image.merge('RGBA', (*Image.new('RGB', q.size, (250, 250, 248)).split(), a)); q = q.resize((w * K, int(q.height * w * K / q.width)), Image.LANCZOS); t.im.alpha_composite(q, (int((N * K - q.width) / 2), int((N * K - q.height) / 2))); A(t)
    t = T(); t.text('אבטחה', 66, font('Heebo', 84, 800), W, wide=-236); t.text('SECURITY', 156, font('Rubik', 44, 700), W, wide=-236); A(t)
    t = T(); t.text('מציל', 60, font('Heebo', 110, 800), W, wide=-220); t.text('LIFEGUARD', 176, font('Rubik', 36, 700), W, wide=-220); A(t)
    t = T(); t.text('צוות', 60, font('Rubik', 120, 700), W, wide=-226); t.r(20, 190, 236, 200, (240, 190, 60)); A(t)
    t = T(); t.r(70, 96, 176, 196, W, 26); t.r(70, 84, 176, 124, W); t.d.arc([160 * K, 108 * K, 214 * K, 164 * K], -90, 90, fill=W, width=11 * K); [t.l([(98 + i * 25, 72), (90 + i * 25, 52), (102 + i * 25, 34)], W, 6) for i in range(3)]; t.r(46, 206, 200, 216, W, 5); A(t)
    t = T(); t.text('מנקים.', 40, font('Heebo', 84, 800), W, wide=-226); t.text('שיהיה נעים', 142, font('Heebo', 46, 600), (170, 220, 120), wide=-226); A(t)
    t = T(); t.r(14, 40, 242, 122, (226, 230, 232), 6); t.text('מודיעין אזרחי', 54, font('Heebo', 46, 800), (22, 46, 104), wide=-212); t.text('אבטחה', 138, font('Heebo', 70, 800), W, wide=-200); A(t)  # the vest of a guard, name only
    import math
    def lanyard(strap, head):
        t = T(); t.l([(52, 0), (126, 156)], strap, 9); t.l([(204, 0), (130, 156)], strap, 9); t.r(120, 146, 136, 166, (150, 150, 155), 3); t.r(88, 164, 168, 254, (244, 244, 240), 7); t.r(88, 164, 168, 186, head, 7); t.r(98, 194, 126, 230, (176, 160, 146), 3); t.d.ellipse([105 * K, 198 * K, 119 * K, 214 * K], fill=(92, 70, 58)); [t.r(134, 196 + i * 12, 160 - i * 6, 201 + i * 12, (120, 124, 130)) for i in range(3)]; t.r(98, 238, 158, 243, (170, 172, 176)); A(t)
    lanyard((30, 96, 190), (30, 96, 190)); lanyard((26, 28, 32), (222, 92, 40))
    I = (12, 12, 14)
    def ring(t, x, y, r, w=3): t.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], outline=I, width=int(w * K))
    def leaf(t, x, y, a, n): dx, dy = math.cos(a), math.sin(a); t.d.polygon([((x + dx * n * u - dy * v) * K, (y + dy * n * u + dx * v) * K) for u, v in ((0, 0), (.35, n * .22), (1, 0), (.35, -n * .22))], fill=I)
    t = T(); [ring(t, 128, 46, r) for r in (8, 20, 40)]; [leaf(t, 128 + 20 * math.cos(i * .5236), 46 + 20 * math.sin(i * .5236), i * .5236, 19) for i in range(12)]; [t.d.ellipse([(128 + 47 * math.cos(i * .2618) - 3) * K, (46 + 47 * math.sin(i * .2618) - 3) * K, (128 + 47 * math.cos(i * .2618) + 3) * K, (46 + 47 * math.sin(i * .2618) + 3) * K], fill=I) for i in range(24)]
    t.l([(30 + 20 * math.sin(i * .35), 10 + i * 9) for i in range(20)], I, 4); [leaf(t, 30 + 20 * math.sin(i * .35), 10 + i * 9, .5 if i % 2 else 2.6, 22) for i in range(1, 20)]; t.l([(214 + 14 * math.sin(i * .5), 20 + i * 9) for i in range(18)], I, 3); [leaf(t, 214 + 14 * math.sin(i * .5), 20 + i * 9, .3 if i % 2 else 2.8, 17) for i in range(1, 18)]
    [t.l([(x, 128 + j * 13 + 7 * math.sin(x * .098 + j)) for x in range(66, 192, 4)], I, 4 if j % 2 else 7) for j in range(5)]; t.l([(80, 214), (110, 196), (128, 208), (152, 190), (180, 214)], I, 5); [t.r(0, y, 256, y + h, I) for y, h in ((224, 9), (239, 4), (248, 3))]; A(t)
    t = T(); t.text('יהיה', 22, font('Gveret Levin', 74, 400) if 0 else font('Heebo', 54, 300), I, x=70); t.d.polygon([(a * K, b * K) for a, b in ((150, 78), (186, 14), (222, 78))], outline=I, width=5 * K); t.l([(166, 50), (178, 60), (190, 46), (206, 52)], I, 4); ring(t, 206, 24, 10, 4); [t.l([(10 + 34 * i, 96), (27 + 34 * i, 112), (44 + 34 * i, 96)], I, 5) for i in range(7)]; t.d.ellipse([84 * K, 126 * K, 172 * K, 164 * K], outline=I, width=5 * K); ring(t, 128, 145, 11, 5); t.d.ellipse([123 * K, 140 * K, 133 * K, 150 * K], fill=I); [t.l([(128 + 52 * math.cos(a), 145 + 28 * math.sin(a)), (128 + 66 * math.cos(a), 145 + 38 * math.sin(a))], I, 4) for a in [i * .5236 for i in range(12)]]
    t.l([(20, 190), (52, 150), (84, 196)], I, 5); t.l([(40, 196), (52, 176), (64, 196)], I, 4); t.l([(196, 128), (214, 146), (196, 164), (178, 146), (196, 128)], I, 5); t.l([(228, 170 + i * 4) if i % 2 else (218, 170 + i * 4) for i in range(12)], I, 4); [t.r(0, y, 256, y + h, I) for y, h in ((208, 5), (220, 14), (240, 5))]; A(t)
    t = T(); t.text('קורס טבחים 26׳', 14, font('Heebo', 34, 700), W, wide=-236); t.d.pieslice([56 * K, 62 * K, 200 * K, 196 * K], 0, 180, fill=(210, 200, 180)); t.r(44, 122, 212, 134, W, 5); [t.l([(100 + i * 28, 112), (92 + i * 28, 94), (106 + i * 28, 76)], W, 5) for i in range(3)]; t.text('מי שאכל, אכל.', 208, font('Heebo', 32, 700), (240, 170, 60), wide=-230); A(t)
    t = T(); t.text('סוף מסלול', 16, font('Rubik', 50, 800), W, wide=-236); t.r(40, 104, 170, 160, (120, 134, 84), 8); t.r(172, 118, 220, 160, (120, 134, 84), 8); t.r(184, 124, 212, 140, (190, 210, 220), 3); [ring(t, x, 166, 15, 9) for x in (68, 104, 194)]; t.text('נהגי משאית · מחזור אוגוסט', 78, font('Heebo', 22, 600), W, wide=-220); t.text('הגענו. בערך.', 198, font('Heebo', 42, 800), (240, 190, 60), wide=-226); A(t)
    t = T(); t.text('מחלקה 3', 18, font('Heebo', 64, 800), W, wide=-226); [t.l([(44 + i * 14 + (i // 5) * 14, 108), (44 + i * 14 + (i // 5) * 14, 156)], W, 5) for i in range(10) if i % 5 != 4]; [t.l([(36 + g * 84, 150), (96 + g * 84, 114)], W, 5) for g in (0, 1)]; t.text('סופרים ימים, מאבדים גרביים', 190, font('Heebo', 30, 700), (150, 210, 230), wide=-236); A(t)
    t = T(); t.text('סבתא', 28, font('Rubik', 92, 800), (236, 90, 90), wide=-226); t.text('צדקה', 134, font('Rubik', 92, 800), W, wide=-226); A(t)
    return L
if __name__ == '__main__':
    L = build(); assert len(L) == 32, len(L)
    for s in range(4):
        im = Image.new('RGBA', (4 * N, 2 * N), (0, 0, 0, 0))
        for i, t in enumerate(L[s * 8:s * 8 + 8]):
            q = t.im.resize((N, N), Image.LANCZOS); m = Image.new('L', (N, N), 0); m.paste(255, (5, 5, N - 5, N - 5)); a = q.getchannel('A'); a = Image.composite(a, Image.new('L', (N, N), 0), m); base = q.convert('RGB'); far = Image.merge('RGBA', (*q.split()[:3], a)); bl = far.filter(ImageFilter.GaussianBlur(3)); w = Image.new('RGB', (N, N)); px = w.load(); P = bl.load(); O = far.load()
            for y in range(N):
                for x in range(N): r, g, b, al = O[x, y]; R = P[x, y]; px[x, y] = (r, g, b) if al > 128 else (R[0], R[1], R[2]) if R[3] else (128, 128, 128)
            im.paste(Image.merge('RGBA', (*w.split(), a)), ((i % 4) * N, (i // 4) * N))
        im.save(f'{OUT}/prints_{s}.webp', quality=84, method=6, exact=True); print(s, os.path.getsize(f'{OUT}/prints_{s}.webp') // 1024, 'KB')
    sh = Image.new('RGB', (8 * 134, 4 * 134), (120, 124, 120))
    for i, t in enumerate(L): q = t.im.resize((130, 130), Image.LANCZOS); bg = Image.new('RGB', (130, 130), (60, 66, 60) if i in (0, 2, 5, 7, 8, 11, 13, 15) or 15 < i < 24 or i > 27 else (200, 200, 196)); bg.paste(q, (0, 0), q); sh.paste(bg, (i % 8 * 134, i // 8 * 134))
    if len(sys.argv) > 3: sh.save(sys.argv[3])
