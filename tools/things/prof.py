"""python prof.py [--lo] names: triangles per piece of an item"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(1, H + '/..')
import build, numpy as np
from bake import *
lo = '--lo' in sys.argv
for name in [a for a in sys.argv[1:] if a[0] != '-']:
    Q.lo = lo; o = Item(name, lo); ITEMS[name]['f'](o); o.finish(); Q.lo = False; L_ = [('', g) for g in o.g if g is not None] + [(k, g) for k, (g, _) in o.parts.items()]
    flat = []
    for k, g in L_:
        if isinstance(g, (list, tuple)): flat += [(k, x) for x in g if x is not None]
        else: flat.append((k, g))
    flat = [(k, g) for k, g in flat if len(g.T)]; print(name, sum(len(g.T) for _, g in flat))
    for i, (k, g) in enumerate(flat):
        if len(g.T) >= (12 if lo else 60): a, b = g.bb; print('  %3d %-9s %5d  m%d  %s .. %s' % (i, k, len(g.T), g.M[0], np.round(a * 100, 1), np.round(b * 100, 1)))
