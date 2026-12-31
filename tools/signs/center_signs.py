#!/usr/bin/env python3
"""Signs of five shops of Dizengoff Center whose page in the Center's list shows a photo of the front instead of a logo: drawn by hand after these photos (looked at on 31 Dec 2026; the photos are not used).
    python3 tools/signs/center_signs.py <folder with the fonts> <folder with the logos of the list>      writes <item id>.png there, for sheet.py
62098, 62099 Fix Mobile (shop: lit letters on green pegboard; stand: green on white) · 129084 Buy Digital (blue lit letters on plaster) · 62058 New Lab (red box with white and blue edges) · 62046 Daisy (neon) · 80292 Memez (metal plate)"""
import os, sys
from PIL import ImageFilter
OUT_ = sys.argv[2]; here = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(here, '..', 'rooms', 'goods.py')
exec(compile(open(G, encoding='utf8').read().split('\ncells, sets, items = ')[0].replace('__file__', repr(G)), 'goods.py', 'exec'))
W, K = '#ffffff', '#16161a'
def glow(c, r, k, f):
    """draws f on a copy, blurs it by r and lays it under the next strokes, k times"""
    a = c.im.copy(); f(c); b = c.im.filter(ImageFilter.GaussianBlur(r)); c.im.paste(Image.blend(a, b, k)); c.d = ImageDraw.Draw(c.im)
F_ = [(24, 38), (100, 38), (96, 53), (46, 53), (48, 64), (84, 64), (80, 78), (50, 78), (56, 110), (34, 110)]; I_ = [(82, 74), (97, 74), (99, 110), (82, 110)]; D_ = [(81, 68), (98, 58), (98, 68)]; X_ = [(103, 35), (131, 35), (143, 55), (159, 35), (182, 35), (156, 71), (182, 110), (153, 110), (141, 89), (125, 110), (98, 110), (128, 71)]
def fix(c, x, y, k, a, out=None):
    P = lambda L: [(x+(u-24)*k, y+(v-35)*k) for u, v in L]
    for L in (F_, X_, I_, D_):
        if out: c.line(P(L)+P(L)[:2], out, 4*k)
    for L in (F_, X_): c.poly(P(L), a)
    for L in (I_, D_): c.line(P(L)+P(L)[:2], out or W, 3*k); c.poly(P(L), a)
c = C(600, 150, '#0f8a42'); [c.oval(6+i*9, 6+j*9, 1.3, 1.3, '#0a6a32') for i in range(66) for j in range(17)]; halo = '#7af0a0'
glow(c, 16, .75, lambda c: (fix(c, 26, 24, 1.32, halo, halo), c.word(410, 80, 'mobile', 'rubik', 96, halo, out=(5, halo), maxw=330))); fix(c, 26, 24, 1.32, '#6cbf3a', '#d8f8d0'); c.word(410, 80, 'mobile', 'rubik', 96, '#2a3c48', maxw=330); c.done().save(os.path.join(OUT_, '62098.png'))
c = C(300, 300, '#eceaf0'); c.box(8, 14, 284, 34, '#e0dce8'); c.box(8, 10, 284, 3, '#3a4a6a'); c.box(8, 48, 284, 3, '#3a4a6a'); c.txt(222, 31, 'פיקס מובייל', 'heebo', 24, '#26262b', maxw=124); fix(c, 34, 78, 1.45, '#6cc84a', '#dff4d8'); c.word(150, 240, 'mobile', 'rubik', 62, '#1f7a52', maxw=236); c.done().save(os.path.join(OUT_, '62099.png'))
c = C(560, 170, '#cdc7ba'); glow(c, 10, .7, lambda c: c.txt(280, 72, 'Buy Digital', 'heebo', 92, '#5a7af0', 500, maxw=520)); c.txt(280, 72, 'Buy Digital', 'heebo', 92, '#a8bcff', 400, maxw=520); [c.txt(500-i*24.2, 140, t, 'heebo', 24, '#26262b') for i, t in enumerate('מעבדת מחשבים סלולר')]; c.done().save(os.path.join(OUT_, '129084.png'))
c = C(420, 200, '#d8182c'); [(c.box(a, 0, 18, 200, '#2a3aa8'), c.box(b, 0, 20, 200, W)) for a, b in ((0, 18), (402, 382))]; c.word(210, 62, 'NEW LAB', 'heebo', 84, W, maxw=300); c.txt(210, 144, 'מעבדת מחשבים', 'heebo', 60, W, maxw=320); c.done().save(os.path.join(OUT_, '62058.png'))
c = C(720, 220, '#231d1a')
def frame(c, a, w): c.d.rounded_rectangle([v*3 for v in (20, 16, 700, 136)], 30, outline=a, width=int(w*3))
def neon(c, a, w): c.word(360, 78, 'מרכז מתנות דיזי', 'heebo', 74, '#231d1a', out=(w, a), maxw=620)
glow(c, 14, .85, lambda c: (frame(c, '#ffc02a', 7), neon(c, '#ff4a1a', 5))); frame(c, '#ffe27a', 4); neon(c, '#ff7a4a', 2.4); c.box(0, 150, 720, 70, '#0c0c0e')
c.txt(360, 169, 'מתנות לגבר - לאשה - למשרד - ארנקים - ומציתי zippo', 'heebo', 27, W, 500, maxw=690); c.txt(480, 202, 'שעונים - פסלים שונים - שחמט - ששבש', 'heebo', 26, W, 500, maxw=440); c.txt(130, 202, 'Israel Souvenirs', 'frank', 26, '#f2e23a', maxw=230); c.done().save(os.path.join(OUT_, '62046.png'))
c = C(360, 200, '#e4e8ea'); c.box(20, 20, 320, 160, '#8fa3b0', 4); c.box(20, 20, 320, 160, '#a8bac4', 4); c.box(26, 26, 308, 148, '#8a9eac', 3); c.word(180, 100, 'מימז', 'heebo', 128, '#f0f4f6', out=(3, '#5c707e'), maxw=280); c.done().save(os.path.join(OUT_, '80292.png'))
