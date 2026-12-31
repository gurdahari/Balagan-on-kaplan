"""Finds the moment at which every vowel of a known phrase begins. A small speech model (one sound = three states, each a bell curve over the spectrum) is trained on the shouts
themselves: first the sounds are spread evenly, then model and borders improve each other in turns. Knows nothing but the sounds of every phrase."""
import numpy as np
HOP, SR16 = .005, 16000
VOWELS = set('aeiou'); SOUNDS = ['Q"', 'a', 'e', 'i', 'o', 'u', 'b', 'd', 'f', 'h', 'j', 'k', 'l', 'm', 'n', 'p', 's', 'S', 't', 'v', 'X', 'z']
def sounds(ph):
    """"kQ\"'at" -> ['k', 'Q"', 'a', 't']"""
    out = []
    for c in ph.replace("'", '').replace(' ', ''): out.append(c) if c != '"' else out.__setitem__(-1, out[-1]+'"')
    return out
def _mel(n, sr, bands=26, lo=150, hi=7000):
    m = lambda f: 1127*np.log(1+f/700); e = 700*(np.exp(np.linspace(m(lo), m(hi), bands+2)/1127)-1); f = np.fft.rfftfreq(n, 1/sr); return np.maximum(0, np.minimum((f-e[:-2, None])/(e[1:-1, None]-e[:-2, None]), (e[2:, None]-f)/(e[2:, None]-e[1:-1, None])))
MEL = _mel(1024, SR16); DCT = np.cos(np.pi*np.outer(np.arange(1, 13), np.arange(26)+.5)/26)*np.sqrt(2/26)
def features(x):
    """16 kHz -> 5 ms steps: 12 cepstra, loudness against the loudest moment, and how both change"""
    n, h = 400, 80; y = np.concatenate([np.zeros(n//2), x, np.zeros(n)]); y = np.append(y[:1], y[1:]-.95*y[:-1]); m = max(8, len(x)//h); X = np.stack([y[i*h:i*h+n] for i in range(m)])*np.hamming(n); M = np.log(np.abs(np.fft.rfft(X, 1024))**2 @ MEL.T+1e-8); e = np.log((X**2).sum(1)+1e-8); top = np.percentile(e, 96); M = np.maximum(M, np.percentile(M.max(1), 96)-13)
    loud = e > top-6; C = M @ DCT.T; C = C-C[loud].mean(0); E = np.maximum(e-top, -9)[:, None]/2; F = np.concatenate([C, E], 1); P = np.pad(F, ((4, 4), (0, 0)), 'edge'); d = (P[6:-2]-P[2:-6])+2*(P[8:]-P[:-8]); return np.concatenate([F, d*.35], 1)
class Model:
    """states: every sound has 3, silence 1; one bell curve per state, narrow ones are held open"""
    def __init__(self): self.n = len(SOUNDS)*3+1; self.mu = None
    def path(self, S): return [self.n-1]+[SOUNDS.index(s)*3+k for s in S for k in range(3)]+[self.n-1]
    def learn(self, data, borders):
        F = np.concatenate([f for f, _ in data]); L = np.concatenate([np.repeat(self.path(S), np.diff(b)) for (_, S), b in zip(data, borders)]); g, v = F.mean(0), F.var(0); self.mu = np.zeros((self.n, F.shape[1])); self.va = np.zeros_like(self.mu)
        for s in range(self.n): X = F[L == s]; w = len(X)/(len(X)+20); self.mu[s] = (X.mean(0) if len(X) else g)*w+g*(1-w); self.va[s] = (X.var(0) if len(X) > 1 else v)*w+v*(1-w); self.va[s] = np.maximum(self.va[s], .12*v)
        self.c = -.5*np.log(self.va).sum(1)
    def score(self, f): return self.c-.5*(((f[:, None]-self.mu)**2)/self.va).sum(2)
    def fit(self, f, S):
        """best borders of all states -> (borders in steps, score per step)"""
        P = self.path(S); B = self.score(f)[:, P]; T, N = B.shape; D = np.full(N, -1e9); D[0] = 0; D[1] = -1; W = np.zeros((T, N), bool); D = D+B[0]
        for t in range(1, T): go = np.append(-1e9, D[:-1]); W[t] = go > D; D = np.maximum(D, go)+B[t]
        s = N-1 if D[N-1] >= D[N-2]-1 else N-2; e = D[s]; b = [T]*(N+1); q = s
        for i in range(s+1, N+1): b[i] = T
        for t in range(T-1, 0, -1):
            if W[t, q]: b[q] = t; q -= 1
        for i in range(q+1): b[i] = 0
        return np.array(b), e/T
def train(data, rounds=14, tell=None):
    """data = [(features, sounds)]"""
    M = Model(); B = []
    for f, S in data:                                    # start: silence at both ends by loudness, the rest evenly, vowels longer
        e = f[:, 12]; on = np.flatnonzero(e > -2.2); a, z = on[0], on[-1]+1; w = np.array([1.5 if s in VOWELS else 1. for s in S for k in range(3)]); c = a+np.concatenate([[0], np.cumsum(w)/w.sum()])*(z-a); B.append(np.concatenate([[0], np.round(c).astype(int), [len(f)]]))
    for r in range(rounds):
        M.learn(data, B); R = [M.fit(f, S) for f, S in data]; B = [b for b, _ in R]
        if tell: tell(r, float(np.mean([s for _, s in R])))
    return M, B, [s for _, s in R]
def syllables(b, S):
    """[(first consonant, vowel, end)] in seconds; of several consonants between two vowels the last one opens the next syllable, at the beginning all of them do"""
    v = [i for i, s in enumerate(S) if s in VOWELS]; at = lambda i: b[1+3*i]*HOP; o = [0]+[max(j-1, i+1) if j > i+1 else j for i, j in zip(v, v[1:])]; return [(at(a), at(i), at(e)) for a, i, e in zip(o, v, o[1:]+[len(S)])]
