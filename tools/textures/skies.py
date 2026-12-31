# Clouds of real skies: three photographed skies of Poly Haven (CC0) are taken apart into "how much cloud" and "how bright is the cloud"; the game puts its own sky behind them and its own sun, moon
# and city light on them, turned so that the sun of the photograph stands where the sun of the game stands.
#   python tools/textures/skies.py fetch          4k panoramas -> $SKY_WORK/<name>.npy (upper half, linear light)
#   python tools/textures/skies.py make [look]    -> game/assets/tex/sky_{day,low,grey}.webp: 4096 x 2048 grey, upper half brightness (root of a third), lower half cover; "look" also writes a sheet
import json, os, sys, urllib.request, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
WORK = os.environ.get('SKY_WORK', '/tmp/sky4/'); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/assets/tex/')
SKIES = {'day':'kloofendal_48d_partly_cloudy_puresky', 'low':'kloppenheim_06_puresky', 'grey':'overcast_soil_puresky'}
LUM = np.array([.2126, .7152, .0722], np.float32)

def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'texture-fetch/1.0'}), timeout=90).read()
def rgbe(b):
    import re
    i = b.index(b'\n\n')+2; j = b.index(b'\n', i); m = re.match(rb'-Y (\d+) \+X (\d+)', b[i:j]); h, w = int(m[1]), int(m[2]); d = np.frombuffer(b, np.uint8, offset=j+1); raw = d.tobytes(); p = 0; o = np.empty((h, 4, w), np.uint8)
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0; row = o[y, c]
            while x < w:
                n = raw[p]; p += 1
                if n > 128: n -= 128; row[x:x+n] = raw[p]; p += 1
                else: row[x:x+n] = d[p:p+n]; p += n
                x += n
    return o[:, :3].transpose(0, 2, 1).astype(np.float32)*np.exp2(o[:, 3].astype(np.float32)-136.)[..., None]
def fetch():
    os.makedirs(WORK, exist_ok=True)
    for n in SKIES.values():
        if not os.path.exists(WORK+n+'.npy'): a = rgbe(get(json.loads(get('https://api.polyhaven.com/files/'+n))['hdri']['4k']['hdr']['url'])); np.save(WORK+n+'.npy', a[:a.shape[0]//2].astype(np.float16)); print(n)

def blur(a, s): return gaussian_filter(a, (s, s), mode=('nearest', 'wrap'))
def basis(E, g):   # smooth functions of height and of the angle to the sun, both in radians
    e = E/(np.pi/2); c = np.cos(g); L = [np.ones_like(e), e, e*e, c, c*c, e*c, np.exp(-E/.07), np.exp(-E/.25), np.exp(-g/.15), np.exp(-g/.5), np.exp(-E/.12)*c]
    return np.stack([x.ravel() for x in L], 1)
def quantile_fit(B, y, tau, w, n=26):   # smooth lower (or upper) edge of the values
    k = np.linalg.lstsq(B*w[:, None], y*w, rcond=None)[0]
    for _ in range(n): r = y-B@k; v = w*np.where(r > 0, tau, 1-tau)/np.maximum(np.abs(r), .01); s = np.sqrt(v); k = np.linalg.lstsq(B*s[:, None], y*s, rcond=None)[0]
    return k
def take_apart(n, kind):
    a = np.nan_to_num(np.load(WORK+n+'.npy').astype(np.float32), posinf=6e4); H, W = a.shape[:2]; L = a@LUM; sy, sx = divmod(int(blur(np.minimum(L, 400), 6).argmax()), W); az, el = (sx+.5)/W*2*np.pi, (1-(sy+.5)/H)*np.pi/2
    a = np.roll(a, -sx, 1); L = np.roll(L, -sx, 1)   # the sun of the photograph at u = 0
    A = (np.arange(W)+.5)/W*2*np.pi; E = (1-(np.arange(H)+.5)/H)*np.pi/2; AA, EE = np.meshgrid(A, E); cg = np.sin(EE)*np.sin(el)+np.cos(EE)*np.cos(el)*np.cos(AA); G = np.arccos(np.clip(cg, -1, 1))
    print(n, 'sun', round(np.degrees(el), 1), 'deg high')
    if kind == 'grey':
        w = np.cos(E)[:, None]; m = np.exp((np.log(np.maximum(L, 1e-3))*w).sum()/w.sum()/W); T = L/m; T *= 1/np.maximum(blur(T, 180), .3)**.35; return T*.62, np.ones_like(L), el
    f = 4; q = np.log(np.maximum(blur(a[..., 0], 1.5), 1e-4)/np.maximum(blur(a[..., 2], 1.5), 1e-4)); s = (slice(None, None, f),)*2; B = basis(EE[s], G[s]); w = np.sqrt(np.cos(EE[s])).ravel(); BB = basis(EE, G)
    lo = (BB@quantile_fit(B, q[s].ravel(), .10, w)).reshape(H, W); hi = np.full_like(lo, np.percentile(q[(EE > .08) & (G > .5)], 97)) if kind == 'day' else (BB@quantile_fit(B, q[s].ravel(), .93, w)).reshape(H, W)
    al = (q-lo)/np.maximum(hi-lo, .06); clear = al < .22; sk = np.empty_like(a)
    for c in range(3): y = np.log(np.maximum(a[..., c], 1e-4)); m = (clear & (G > .06))[s].ravel(); sk[..., c] = np.exp(np.minimum(BB@quantile_fit(B[m], y[s].ravel()[m], .5, w[m], 12), 9)).reshape(H, W)
    SL = sk@LUM; dl = L/np.maximum(SL, 1e-4)
    if kind == 'day': cov = np.clip((al-.10)/.62, 0, 1); cov = np.maximum(cov, np.clip((dl-1.18)/.7, 0, 1)*np.clip(al*3, 0, 1))
    else: cov = np.clip((al-.16)/.55, 0, 1); cov = np.maximum(cov, np.clip((np.abs(np.log(np.maximum(dl, 1e-3)))-.10)/.42, 0, 1)*np.clip(al*2.2+.25, 0, 1))
    cov = cov*cov*(3-2*cov); near = np.clip((G-.05)/.07, 0, 1); cov *= near*(1 if kind == 'day' else np.clip((1.31-EE)/.2, 0, 1))
    T = np.clip((L-(1-cov)*SL)/np.maximum(cov, .25), .02, 60); k = np.clip((cov-.72)*4, 0, 1)   # the rim of a cloud is mixed with sky: its brightness is taken from further inside
    fill = blur(T*k, 60)/np.maximum(blur(k, 60), 1e-3)
    for s1 in (24, 10, 4): b = blur(k, s1); v = np.clip(b*8, 0, 1); fill = fill*(1-v)+blur(T*k, s1)/np.maximum(b, 1e-3)*v
    T = T*k+fill*(1-k)
    m = (cov > .8) & (G > .7) & (EE > .1); white = np.percentile(T[m], 90); return T/white, cov, el
def make(look=False):
    sheet = []
    for kind, n in SKIES.items():
        T, cov, el = take_apart(n, kind); im = np.concatenate([np.sqrt(np.clip(T/3, 0, 1)), cov], 0); Image.fromarray((im*255+.5).astype(np.uint8)).save(OUT+f'sky_{kind}.webp', quality=84, method=6)
        print(kind, 'height of the sun', round(float(np.degrees(el)), 1), 'cover', round(float(cov.mean()), 3), 'brightness', np.percentile(T[cov > .7], [2, 25, 50, 75, 98]).round(2), os.path.getsize(OUT+f'sky_{kind}.webp')//1024, 'KB'); sheet += [np.sqrt(np.clip(T/3, 0, 1)), cov]
    if look: Image.fromarray((np.concatenate([zoom(x, .46875, order=1) for x in sheet], 0)*255).astype(np.uint8)).save(look, quality=88)
if __name__ == '__main__':
    if sys.argv[1] == 'fetch': fetch()
    else: make(sys.argv[2] if len(sys.argv) > 2 else False)
