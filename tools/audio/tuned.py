"""Sounds as small models with a table of numbers. The listening test (tests/tune.py) turns the numbers until the classifier hears what is meant.

    from tuned import Kit
    K = Kit(); made, SOUNDS = K.made, K.SOUNDS
    @made('glass_break', 'impact', -18, 'Shatter=1,Breaking=.7', 'Chime,Bell', dict(ck=(.8, .3, 1.6), ...))
    def glass_break(p, r): ...                          p = numbers, r = random generator; returns the finished signal
    K.found(glass_break=dict(ck=1.1, ...))              numbers found so far; without them the first of every triple counts
    if __name__ == '__main__': K.main()

    python sfx_xyz.py [names or beginnings]             render
    python sfx_xyz.py --tune seconds [names]            look for better numbers and print them (copy them into K.found)
"""
import os
import sys

import numpy as np

import dsp
from bank import put, write_index
from dsp import rng, secs


class Kit:
    def __init__(self):
        self.M, self.SOUNDS, self.F = {}, {}, {}

    def made(self, name, kind, level, goal, bad, space, count=0, loop=False, br=64, **kw):
        """fn(p, r) -> signal; space = {number: (start, low, high)}; goal and bad = classes of the listening test; kw goes to bank.put"""
        def reg(fn):
            self.M[name] = dict(fn=fn, count=count, goal=goal, bad=bad, space=space, loop=loop)
            for i in range(1, count + 1) if count else (0,):
                nm = f'{name}_{i}' if i else name
                self.SOUNDS[nm] = lambda nm=nm, i=i: put(nm, self.take(name, i), kind, level, loop=loop, br=br, **kw)
            return fn
        return reg

    def found(self, **kw):
        self.F.update(kw)

    def take(self, name, i=0, p=None):
        q = self.M[name]
        return q['fn'](p or {k: v[0] for k, v in q['space'].items()} | self.F.get(name, {}), rng('tuned', name, i))

    def scene(self, name, p):
        """what is judged: the variants one after the other in a street, loops as they are"""
        from ctx import A as AIR
        q = self.M[name]
        if q['loop']:
            return self.take(name, 0, p)
        y = np.concatenate([np.pad(dsp.to_mono(self.take(name, i, p)), (secs(.12), secs(.35))) for i in (range(1, min(q['count'], 4) + 1) if q['count'] > 1 else (q['count'], 9))])
        w = dsp.conv(y, AIR)[:len(y)]
        return y + .25 * w * np.sqrt((y ** 2).sum() / (w ** 2).sum())

    def main(self):
        a = sys.argv[1:]
        tuning = a[:1] == ['--tune']
        sec, a = (float(a[1]), a[2:]) if tuning else (0, a)
        names = [n for n in (self.M if tuning else self.SOUNDS) if not a or any(n.startswith(q) for q in a)]
        if not tuning:
            for n in names:
                self.SOUNDS[n]()
            write_index()
            return
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tests'))
        from tune import tune
        for n in names:
            q, f = self.M[n], self.F.get(n, {})
            b = tune(lambda p: self.scene(n, p), {k: (f.get(k, v[0]), v[1], v[2]) for k, v in q['space'].items()}, q['goal'], q['bad'], sec, q['loop'], name=n)
            print('    %s=dict(%s),' % (n, ', '.join('%s=%s' % (k, float('%.3g' % v)) for k, v in b.items())), flush=True)
