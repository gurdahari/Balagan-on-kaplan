"""walk.py surface...: puts the variants of a step into a walk and a run and asks the classifier (single steps are too short for it)"""
import os, sys; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(_d), _d]
import importlib, numpy as np, bank, dsp
from tune import hear, top, SR


def sequence(variants, pace=.54, sec=7.0, seed=3, wet=.25):
    r = np.random.default_rng(seed)
    y = np.zeros(int(SR * (sec + 1)))
    last = -1
    for k in range(int(sec / pace)):
        i = r.integers(len(variants))
        i = (i + 1) % len(variants) if i == last else i
        last = i
        v = variants[i]
        rate = r.uniform(.93, 1.07)
        v = np.interp(np.arange(0, len(v), rate), np.arange(len(v)), v)
        dsp.place(y, v, int(SR * (k * pace + r.normal(0, .012) + .05)), r.uniform(.7, 1))
    from ctx import A
    w = dsp.conv(y, A)[:len(y)]
    return y + wet * w * np.sqrt((y ** 2).sum() / (w ** 2).sum())


if __name__ == '__main__':
    import json
    idx = json.load(open(os.path.join(bank.OUT, 'audio.json')))
    for a in sys.argv[1:]:
        V = [dsp.to_mono(bank.load(n)) * idx.get(n, {}).get('gain', 1) for n in sorted(os.path.splitext(f)[0] for f in os.listdir(bank.OUT) if f.startswith(a + '_') and f.endswith('.mp3'))]
        print('%-14s walk %s' % (a, top(hear(sequence(V)))))
        print('%-14s run  %s' % (a, top(hear(sequence(V, .33)))))
