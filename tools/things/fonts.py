"""Fonts for the label sheet: joins the Hebrew and Latin halves of the npm packages @fontsource/* (all SIL OFL 1.1) into plain TTF files.
usage: python fonts.py <node_modules/@fontsource folder> <output folder>   (needs fontTools and brotli)"""
import sys, os, tempfile
if os.environ.get('BALAGAN_PYLIB'): sys.path.insert(0, os.environ['BALAGAN_PYLIB'])
from fontTools.ttLib import TTFont
from fontTools.merge import Merger
SETS = (('heebo', (400, 500, 700, 800, 900)), ('karantina', (400, 700)), ('secular-one', (400,)), ('amatic-sc', (700,)), ('rubik-dirt', (400,)))


def main(src, out):
    os.makedirs(out, exist_ok=True)
    for fam, ws in SETS:
        for w in ws:
            t = []
            for sub in ('latin', 'hebrew'):
                f = TTFont(f'{src}/{fam}/files/{fam}-{sub}-{w}-normal.woff2'); f.flavor = None; p = tempfile.mktemp('.ttf'); f.save(p); t.append(p)
            m = Merger().merge(t); m.save(f'{out}/{fam}-{w}.ttf')
            for p in t: os.remove(p)
            print(fam, w, len(m.getGlyphOrder()))


if __name__ == '__main__': main(*sys.argv[1:3])
