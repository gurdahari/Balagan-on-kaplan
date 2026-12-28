#!/usr/bin/env python3
"""Distance-field atlas of all sign letters and icons: one small picture, sharp at every distance, used for every text in the city.
usage: letters.py <folder with the fonts>  ->  game/assets/tex/letters.webp + letters.json
Fonts: Google Fonts (SIL Open Font License); icons: Material Icons (Apache-2.0)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt
from concurrent.futures import ProcessPoolExecutor
D = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex/'); EM = 46; PAD = 6; UP = 6; W = 2048
HE = 'אבגדהוזחטיךכלםמןנסעףפץצקרשת'; UPP = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; LOW = UPP.lower(); NUM = '0123456789'; PUN = ".,'\"&-!?:/()+%₪"; ACC = 'éèêàâôçñüöäíóúÉÈ'
F = [('heebo', 'Heebo.ttf', {'wght':900}), ('rubik', 'Rubik.ttf', {'wght':700}), ('secular', 'SecularOne-Regular.ttf', None), ('suez', 'SuezOne-Regular.ttf', None), ('frank', 'FrankRuhlLibre.ttf', {'wght':900}), ('karantina', 'Karantina-Bold.ttf', None), ('amatic', 'AmaticSC-Bold.ttf', None), ('varela', 'VarelaRound-Regular.ttf', None), ('fredoka', 'Fredoka.ttf', {'wght':600, 'wdth':100}), ('bellefair', 'Bellefair-Regular.ttf', None), ('miriam', 'MiriamLibre.ttf', {'wght':700}), ('solitreo', 'Solitreo-Regular.ttf', None), ('gveret', 'GveretLevin-Regular.ttf', None), ('assistant', 'Assistant.ttf', {'wght':500})]
IC = dict(rest='restaurant', italian='dinner_dining', pizza='local_pizza', burger='lunch_dining', grill='outdoor_grill', fish='set_meal', asian='ramen_dining', street='kebab_dining', falafel='kebab_dining', juice='blender', cafe='coffee', bakery='bakery_dining', sweet='cake', gelato='icecream', deli='egg', bar='sports_bar', wine='wine_bar', hummus='rice_bowl', shawarma='kebab_dining', clothes='checkroom', shoes='directions_walk', sport='sports_soccer', jewels='diamond', pharm='local_pharmacy', flowers='local_florist', market='shopping_cart', greens='grass', electro='smartphone', bikes='pedal_bike', home='chair', books='menu_book', pets='pets', optic='visibility', toys='toys', wineshop='liquor', health='eco', bags='local_mall', butcher='kebab_dining', kiosk='smoking_rooms', music='music_note', gallery='palette', bank='account_balance', cosmetics='spa', gym='fitness_center', print='print')
def glyph(a):
    path, var, ch, size = a; f = ImageFont.truetype(path, EM*UP, layout_engine=ImageFont.Layout.BASIC)
    if var:
        ax = f.get_variation_axes(); f.set_variation_by_axes([var.get({b'Weight':'wght', b'Width':'wdth'}.get(x['name'], ''), x['default']) for x in ax])
    x0, y0, x1, y1 = f.getbbox(ch, anchor='ls'); adv = f.getlength(ch); w, h = x1-x0, y1-y0
    if w <= 0 or h <= 0: return None, (0, 0, 0, 0, adv/EM/UP)
    P = PAD*UP; gw = (int(np.ceil((w+2*P)/UP))+1); gh = (int(np.ceil((h+2*P)/UP))+1); im = Image.new('L', (gw*UP, gh*UP)); ImageDraw.Draw(im).text((P-x0, P-y0), ch, font=f, fill=255, anchor='ls'); m = np.asarray(im) > 127
    if not m.any(): return None, (0, 0, 0, 0, adv/EM/UP)
    s = edt(m)-edt(~m); s = s.reshape(gh, UP, gw, UP).mean((1, 3))/UP; return np.clip(127.5+s/PAD*127.5, 0, 255).astype('u1'), ((x0-P)/UP/EM, (y0-P)/UP/EM, gw/EM, gh/EM, adv/EM/UP)
if __name__ == '__main__':
    from fontTools.ttLib import TTFont
    jobs, meta, fonts = [], [], []
    for n, p, v in F:
        cm = TTFont(os.path.join(D, p)).getBestCmap(); fonts.append(n)
        for c in HE+UPP+LOW+NUM+PUN+ACC+' ':
            if ord(c) in cm: jobs.append((os.path.join(D, p), v, c, 0)); meta.append((n, c))
    cp = dict(l.split() for l in open(os.path.join(D, 'MaterialIconsRound-Regular.codepoints'))); fonts.append('icon')
    for n in sorted(set(IC.values())): jobs.append((os.path.join(D, 'MaterialIconsRound-Regular.otf'), None, chr(int(cp[n], 16)), 0)); meta.append(('icon', n))
    with ProcessPoolExecutor(4) as X: G = list(X.map(glyph, jobs, chunksize=24))
    order = sorted([i for i, g in enumerate(G) if g[0] is not None], key=lambda i: -G[i][0].shape[0]); x = y = rh = 0; pos = {}
    for i in order:
        h, w = G[i][0].shape
        if x+w > W: x = 0; y += rh; rh = 0
        pos[i] = (x, y); x += w; rh = max(rh, h)
    H = 256*int(np.ceil((y+rh)/256)); A = np.zeros((H, W), 'u1')
    for i, (x, y) in pos.items(): g = G[i][0]; A[y:y+g.shape[0], x:x+g.shape[1]] = g
    R = {n:{} for n in fonts}
    for i, (n, c) in enumerate(meta):
        ox, oy, w, h, adv = G[i][1]; R[n][c] = [round(adv*1000)] if G[i][0] is None else [round(adv*1000), *pos[i], G[i][0].shape[1], G[i][0].shape[0], round(ox*1000), round(-oy*1000)]
    Image.fromarray(A).save(OUT+'letters.webp', quality=92, method=6); json.dump(dict(w=W, h=H, em=EM, pad=PAD, fonts=R, icons=IC, source='Google Fonts (OFL), Material Icons (Apache-2.0)'), open(OUT+'letters.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('glyphs', len(pos), 'atlas', W, H, os.path.getsize(OUT+'letters.webp'), os.path.getsize(OUT+'letters.json'))
