"""Cutting room for recorded speech: trim, shorten pauses, loudness (ITU-R BS.1770), limiter, resampling, mp3. Mono float arrays in, mono float arrays out."""
import io, math, os, subprocess, tempfile, numpy as np, soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import lfilter, resample_poly, firwin
RATE = 24000
db = lambda v: 20*math.log10(max(float(v), 1e-9)); un = lambda d: 10**(d/20)

def read(src):
    """any sound file or bytes -> (mono float32, rate); what soundfile does not know goes through ffmpeg"""
    try: x, sr = sf.read(io.BytesIO(src) if isinstance(src, (bytes, bytearray)) else src, dtype='float32')
    except Exception:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-' if isinstance(src, (bytes, bytearray)) else str(src), '-f', 'f32le', '-ac', '1', '-ar', '44100', '-'], input=src if isinstance(src, (bytes, bytearray)) else None, capture_output=True, check=True); x, sr = np.frombuffer(p.stdout, 'f4'), 44100
    return (x if x.ndim == 1 else x.mean(1)).astype('f4'), sr
def rate(x, a, b=RATE):
    if a == b: return x.astype('f4')
    g = math.gcd(int(a), int(b)); up, dn = b//g, a//g; m = max(up, dn); return resample_poly(x, up, dn, window=firwin(2*24*m+1, .94/m, window=('kaiser', 9))).astype('f4')

_K = {}
def weight(x, sr):
    """K weighting: the ear's view of loudness"""
    if sr not in _K:
        def shelf(f, g, q):
            k = math.tan(math.pi*f/sr); vh = 10**(g/20); vb = vh**.4996667741545416; a = 1+k/q+k*k; return [(vh+vb*k/q+k*k)/a, 2*(k*k-vh)/a, (vh-vb*k/q+k*k)/a], [1, 2*(k*k-1)/a, (1-k/q+k*k)/a]
        def high(f, q): k = math.tan(math.pi*f/sr); a = 1+k/q+k*k; return [1, -2, 1], [1, 2*(k*k-1)/a, (1-k/q+k*k)/a]
        _K[sr] = shelf(1681.974450955533, 3.999843853973347, .7071752369554196), high(38.13547087602444, .5003270373238773)
    for b, a in _K[sr]: x = lfilter(b, a, x)
    return x
def lufs(x, sr=RATE):
    """gated loudness; lines shorter than one block are measured whole"""
    y = weight(np.asarray(x, 'f8'), sr)**2; n = int(.4*sr); L = lambda p: -.691+10*np.log10(np.maximum(p, 1e-12))
    if len(y) <= n: return float(L(y.mean() if len(y) else 0))
    c = np.concatenate([[0], np.cumsum(y)]); s = np.arange(0, len(y)-n+1, n//4); p = (c[s+n]-c[s])/n; p = p[L(p) > -70]
    if not len(p): return -99.
    p = p[L(p) > L(p.mean())-10]; return float(L(p.mean()))

def frames(x, sr, ms=10):
    n = int(sr*ms/1000); m = len(x)//n; return 10*np.log10((x[:m*n].reshape(m, n).astype('f8')**2).mean(1)+1e-12) if m else np.full(1, -120.)
def declip(x):
    """peaks that hit the ceiling for a few samples get their round top back"""
    from scipy.interpolate import CubicSpline
    p = np.abs(x).max() if len(x) else 0
    if p < .96: return x
    m = np.flatnonzero(np.abs(x) >= .985*p); y = x.astype('f8').copy()
    for r in np.split(m, np.flatnonzero(np.diff(m) > 1)+1) if len(m) else []:
        a, b = r[0], r[-1]+1
        if b-a < 2 or b-a > 24 or a < 4 or b > len(x)-4: continue
        i = np.r_[a-3:a, b:b+3]; q = CubicSpline(i, x[i])(np.arange(a, b)); g = np.sign(x[a]); y[a:b] = g*np.clip(np.maximum(g*q, g*x[a:b]), 0, 1.7*p)
    return y.astype('f4')
def spans(x, sr, down=None):
    """(first, last) sample of every stretch with a voice in it, and the level of the background in dB below the speech"""
    f = frames(x, sr); n = int(sr/100); top = np.percentile(f, 92); low = np.percentile(f, 4); g = max(top-(down or 38), min(low+9, top-14)); v = f > g; out = []; i = 0
    while i < len(v):
        if not v[i]: i += 1; continue
        j = i
        while j < len(v) and v[j:j+7].any(): j += 1
        if j-i >= 4 and f[i:j].max() > top-24: out.append([i*n, min(j*n, len(x))])
        i = j+1
    return out, float(top-low)
def trim(x, sr, keep=.75, gap=.5, lead=.02, tail=.07):
    """cuts silence at both ends; pauses inside longer than `keep` become `gap` seconds. Soft edges, nothing clicks"""
    S, _ = spans(x, sr)
    if not S: return x[:0]
    a, z = int(lead*sr), int(tail*sr); y = x.copy(); J = []
    for s, e in S:
        s, e = max(0, s-a), min(len(x), e+z)
        if J and s-J[-1][1] < keep*sr: J[-1][1] = e
        else: J.append([s, e])
    out = []
    for i, (s, e) in enumerate(J):
        p = y[s:e].copy(); k = min(len(p)//2, int(.006*sr)); w = np.sin(np.linspace(0, np.pi/2, k))**2; p[:k] *= w; k = min(len(p)//2, int(.03*sr)); w = np.sin(np.linspace(np.pi/2, 0, k))**2; p[-k:] *= w
        if i: out.append(np.zeros(int(gap*sr)-a//2, 'f4'))
        out.append(p)
    return np.concatenate(out)
def limit(x, sr, top=-2.4, ms=3):
    """look-ahead limiter: never above `top` dBFS"""
    t = un(top); g = np.minimum(1, t/np.maximum(np.abs(x), 1e-9)); n = max(3, int(sr*ms/1000))|1; g = minimum_filter1d(g, n); g = uniform_filter1d(g, n); r = 1-math.exp(-1/(.05*sr)); h = g.copy(); c = 1.
    if h.min() > .9999: return x.astype('f4')
    for i in range(len(h)): c = min(h[i], c+(1-c)*r); h[i] = c   # falls at once, comes back slowly
    return np.clip(x*uniform_filter1d(h, n), -t, t).astype('f4')
def level(x, sr, target=-18., top=-3.):
    """to `target` LUFS; twice, because the limiter takes a little away"""
    for _ in range(2): x = limit(x*un(np.clip(target-lufs(x, sr), -40, 40)), sr, top)
    return x

def mp3(x, sr, path, kbit=48):
    with tempfile.NamedTemporaryFile(suffix='.wav') as f: sf.write(f.name, x, sr, subtype='FLOAT'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-c:a', 'libmp3lame', '-b:a', f'{kbit}k', '-ar', str(sr), '-ac', '1', '-compression_level', '0', '-map_metadata', '-1', '-id3v2_version', '0', '-fflags', '+bitexact', '-flags:a', '+bitexact', path], check=True)
def play(path, sr=RATE):
    """what a browser gets: decoded with the delay of the encoder taken off"""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True, check=True); return np.frombuffer(p.stdout, 'f4')
def tempo(x, sr, k):
    """k times faster at the same pitch (overlapping pieces of the wave, as every player does it). For answers in passing, which have to fit into the moment"""
    if k <= 1.01: return x
    pad = np.zeros(int(.2*sr), 'f4'); p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-'], input=np.concatenate([pad, x, pad]).astype('f4').tobytes(), capture_output=True, check=True); return trim(np.frombuffer(p.stdout, 'f4'), sr)
def join(clips, path, sr=RATE, gap=.14, kbit=48):
    """clips [array] -> one mp3 and the place of every clip [(start, length)], measured on the decoded file"""
    parts, at, t = [np.zeros(int(.05*sr), 'f4')], [], int(.05*sr)
    for c in clips: at.append((t, len(c))); g = np.zeros(int(gap*sr), 'f4'); parts += [c, g]; t += len(c)+len(g)
    src = np.concatenate(parts); mp3(src, sr, path, kbit); d = play(path, sr); n = min(len(src), len(d)); s0 = max(range(-60, 61), key=lambda k: float(np.dot(src[2000:n-2000:3], d[2000+k:n-2000+k:3]))); return [((s+s0)/sr, k/sr) for s, k in at], d

def colour(x, sr):
    """the sound of a voice as a few numbers: middle spectrum of its loud moments in 24 bands (dB, own mean removed)"""
    n = int(.03*sr); m = len(x)//n
    if m < 8: return None
    X = np.abs(np.fft.rfft(x[:m*n].reshape(m, n)*np.hanning(n)))**2; e = X.sum(1); X = X[e > np.percentile(e, 60)]; f = np.fft.rfftfreq(n, 1/sr); b = np.geomspace(120, 9000, 25); Y = np.array([X[:, (f >= a) & (f < z)].mean() if ((f >= a) & (f < z)).any() else np.nan for a, z in zip(b, b[1:])]); Y = 10*np.log10(np.where(np.isnan(Y), np.nanmin(Y), Y)+1e-12); return Y-Y.mean()
