"""tune.py: evolve the numbers of any generator against the classifier (QA only), inside bounds that keep it physical.

    from tune import tune
    best = tune(fn, dict(level=(.2, .1, .6), fc=(2000, 900, 4000)), 'Cheering=1,Crowd=.5', 'Vehicle,Explosion', 60, loop=False)

fn(p) returns a signal, p is the dict of numbers; every bound is (start, low, high). Prints the verdict before and after.
"""
import os, sys, time; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(_d), _d]
import numpy as np, dsp, tag
from scipy.signal import resample_poly

SR = 44100
low = [n.lower() for n in tag.NAMES]


def cls(w):
    w = w.strip().lower()
    for fit in (lambda n: n == w, lambda n: n.split(',')[0] == w, lambda n: n.startswith(w), lambda n: w in n):
        for k, n in enumerate(low):
            if fit(n):
                return k
    raise SystemExit('no such class: ' + w)


def hear(x, loop=False, every=.7):
    """mean over windows of the class scores, on top of a trace of town noise; short sounds are placed twice in the window"""
    x = np.asarray(x, float)
    x = x if x.ndim == 1 else x.mean(0)
    x = x - x.mean()
    if tag._i is None:
        tag.scores(np.random.default_rng(0).normal(0, 1, SR))
    I = tag._i
    a, b = I.get_input_details()[0], I.get_output_details()[0]
    y = resample_poly(x, 160, 441)
    y = y / max(np.abs(y).max(), 1e-9) * .5
    W = 15600
    bed = dsp.undb(-54) * dsp.shaped(W * 2, dsp.rng('town'), [(50, 0), (200, -3), (1000, -12), (4000, -22), (7900, -36)])[:W]
    if len(y) < W * 1.25:
        fr = []
        for o in (.06, .24):
            f = np.zeros(W)
            k = int(o * 16000)
            m = min(len(y), W - k)
            f[k:k + m] = y[:m]
            fr.append(f)
    else:
        if loop:
            y = np.concatenate([y, y[:W]])
        fr = [y[s:s + W] for s in range(0, len(y) - W + 1, int(every * 16000))]
    out = []
    for f in fr:
        if np.sqrt(np.mean(f ** 2)) < 2e-3:
            continue
        I.set_tensor(a['index'], (f + bed).astype('f4').reshape(a['shape']))
        I.invoke()
        out.append(I.get_tensor(b['index'])[0].astype(float))
    return np.array(out)


def top(z, k=6):
    m = np.mean(z, 0)
    return ' | '.join('%s %.2f' % (tag.NAMES[i][:18], m[i]) for i in np.argsort(-m)[:k])


def tune(fn, space, goal, bad='', T=60, loop=False, seed=7, extra=None, name='', quiet=False):
    G = {cls(q.split('=')[0]): float(q.split('=')[1]) for q in goal.split(',')}
    B = [cls(q) for q in bad.split(',') if q.strip()]
    r = np.random.default_rng(seed)
    p = {k: v[0] for k, v in space.items()}

    def val(p):
        z = hear(fn(p), loop)
        s = sum(w * z[:, k] for k, w in G.items()) - (.7 * z[:, B].max(1) if B else 0)
        return .6 * s.mean() + .4 * s.min() - (extra(p) if extra else 0), z
    v0, z0 = val(p)
    vb, zb, best = v0, z0, p
    t0, step, n, good = time.time(), .30, 0, 0
    while time.time() - t0 < T:
        c = dict(best)
        ks = [k for k in space if r.random() < .3] or [list(space)[r.integers(len(space))]]
        for k in ks:
            _, a, b = space[k]
            if a > 0 and b / a > 3:
                c[k] = float(np.clip(c[k] * np.exp(r.normal(0, step * np.log(b / a) * .5)), a, b))
            else:
                c[k] = float(np.clip(c[k] + r.normal(0, step * (b - a) * .6), a, b))
        v, z = val(c)
        n += 1
        if v > vb:
            best, vb, zb = c, v, z
            good += 1
            step = min(step * 1.12, .5)
        else:
            step = max(step * .99, .06)
    if not quiet:
        print(f'## {name}: {v0:.2f} -> {vb:.2f} ({n} tries, {good} steps)\n   before: {top(z0)}\n   after:  {top(zb)}')
        print('   ' + ', '.join(f'{k}={float("%.3g" % v)}' for k, v in best.items()), flush=True)
    return best
