"""Writes finished sounds: normalise -> 16 bit dither -> LAME mp3 -> decode again -> measure -> audio.json.

Loops: the file holds [tail of the loop | loop | head of the loop], so the join stays seamless even when a
browser does not strip the mp3 encoder delay. Loop length is a multiple of 147 samples (1/300 s), which is a whole
number of samples at 44.1 and at 48 kHz. loopStart / loopEnd are measured on the decoded mp3 and sit where the two
copies of the join agree best; chants, drums and music keep loopStart exactly on their first beat.

`gain` is a mix-ready linear volume: it brings the sound to its target loudness (`level`, loudest 400 ms in LUFS)
relative to all the others.
"""
import json
import os
import subprocess
import tempfile

import numpy as np
import soundfile as sf

import dsp
from dsp import SR, lufs, lufs_m, rng, true_peak

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('BALAGAN_AUDIO_OUT') or os.path.normpath(os.path.join(HERE, '../../game/assets/audio'))
WORK = os.environ.get('BALAGAN_AUDIO_WORK') or os.path.join(tempfile.gettempdir(), 'balagan-audio')
META = os.path.join(WORK, 'meta')
SRC = os.path.join(WORK, 'src')
for d in (OUT, META, SRC):
    os.makedirs(d, exist_ok=True)

PRE, POST = 4410, 6615          # loop pre-roll / post-roll in samples (0.10 s, 0.15 s)
Q = 147                         # loop length quantum


def loop_len(seconds):
    """nearest loop length in samples that is exact at 44.1 and 48 kHz"""
    return max(1, int(round(seconds * SR / Q))) * Q


def _ff(args, data=None):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-nostdin', '-y', '-threads', '1'] + args,
                       input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode:
        raise RuntimeError(p.stderr.decode()[-800:])
    return p.stdout


def decode(path, ch):
    raw = np.frombuffer(_ff(['-i', path, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-']), '<f4').astype(float)
    return raw if ch == 1 else raw.reshape(-1, ch).T


def channels(path):
    """channel count from the first mp3 frame header"""
    b = open(path, 'rb').read(65536)
    i = 10 + ((b[6] & 127) << 21 | (b[7] & 127) << 14 | (b[8] & 127) << 7 | b[9] & 127) if b[:3] == b'ID3' else 0
    while not (b[i] == 0xFF and b[i + 1] & 0xE0 == 0xE0):
        i += 1
    return 1 if b[i + 3] >> 6 == 3 else 2


def entry(name):
    return json.load(open(os.path.join(OUT, 'audio.json'), encoding='utf-8'))[name]


def load(name):
    """a finished sound as the game will hear it"""
    p = os.path.join(OUT, entry(name)['file'])
    return decode(p, channels(p))


def encode(x, path, br, abr=False, tags=None):
    r = rng('dither', os.path.basename(path))
    d = (r.random(x.shape) - r.random(x.shape)) / 32768
    pcm = np.clip(np.round((x + d) * 32767), -32768, 32767).astype('<i2')
    ch = 1 if pcm.ndim == 1 else 2
    raw = (pcm if ch == 1 else pcm.T).tobytes()
    a = ['-f', 's16le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame', '-compression_level', '0']
    a += (['-abr', '1'] if abr else []) + ['-b:a', f'{br}k', '-map_metadata', '-1', '-fflags', '+bitexact',
                                           '-flags:a', '+bitexact']
    if tags:
        for k, v in tags.items():
            a += ['-metadata', f'{k}={v}']
    else:
        a += ['-id3v2_version', '0']
    _ff(a + [path], raw)


def put(name, x, kind, level=-22, loop=False, br=64, abr=False, peak=-1.5, file_lufs=None, cap_m=None,
        hold=None, title=None, titleHe=None, station=None, extra=None, trim=True, gain=None):
    """x: finished signal. loop=True means x is exactly one period.
    file_lufs: normalise the file to this integrated loudness (peak still wins); default is peak normalisation.
    hold: (start, end) seconds of a loopable steady part inside a one-shot (horns).
    gain: fixed volume instead of the one computed from `level` (music: already mastered to a common loudness).
    """
    x = np.asarray(x, float)
    x = x - x.mean(axis=-1, keepdims=True)
    if loop:
        assert x.shape[-1] % Q == 0, (name, x.shape[-1], x.shape[-1] % Q)
        full = np.concatenate([x[..., -PRE:], x, x[..., :POST]], axis=-1)
    else:
        if trim:
            x = trim_silence(x)
        full = x
    g = dsp.undb(peak) / true_peak(full)
    if file_lufs is not None:
        g = min(g, dsp.undb(file_lufs - lufs(full)))
    if cap_m is not None:
        g = min(g, dsp.undb(cap_m - lufs_m(full)))
    ch = 1 if full.ndim == 1 else 2
    fn = f'{name}.mp3'
    path = os.path.join(OUT, fn)
    tags = {'title': title, 'artist': 'Radio Balagan'} if title and kind == 'radio' else None
    for _ in range(4):
        y = full * g
        encode(y, path, br, abr, tags)
        dec = decode(path, ch)
        pk = float(np.max(np.abs(dec)))
        if pk < .905:
            break
        g *= .87 / pk
    # where did our first sample land in the decoded file?
    m0, d0 = dsp.to_mono(y), dsp.to_mono(dec)
    k = min(len(m0), SR * 2)
    c = np.correlate(np.pad(d0[:k + 3000], (2000, 0)), m0[:k] - 0.0, 'valid') if k < 4000 else \
        dsp.sg.correlate(np.pad(d0[:k + 3000], (2000, 0)), m0[:k], 'valid')
    off = int(np.argmax(c)) - 2000
    e = {'file': fn, 'loop': bool(loop), 'gain': 1.0, 'kind': kind}
    st = {'name': name, 'ch': ch, 'dur': dec.shape[-1] / SR, 'src_dur': x.shape[-1] / SR, 'offset': off,
          'peak': pk, 'tp': true_peak(dec), 'lufs': lufs(dec), 'lufs_m': lufs_m(dec), 'dc': float(np.mean(d0)),
          'bytes': os.path.getsize(path), 'br': br, 'level': level}
    e['gain'] = gain or round(float(min(1.0, dsp.undb(level - st['lufs_m']))), 3)
    if loop:
        L = x.shape[-1]
        a = PRE + off if on_grid(name, kind) else best_join(dec, PRE + off, L)
        e['loopStart'], e['loopEnd'] = round(a / SR, 9), round((a + L) / SR, 9)
        st['seam'] = seam(dec, a, a + L)
    elif hold:
        L = loop_len(hold[1] - hold[0])
        a = best_join(dec, dsp.secs(hold[0]) + off, L, 6)
        e['loopStart'], e['loopEnd'] = round(a / SR, 9), round((a + L) / SR, 9)
        st['seam'] = seam(dec, a, a + L)
    for k_, v in (('title', title), ('titleHe', titleHe), ('station', station)):
        if v:
            e[k_] = v
    if extra:
        e.update(extra)
    sf.write(os.path.join(SRC, name + '.wav'), (y if ch == 1 else y.T).astype('f4'), SR, subtype='FLOAT')
    json.dump({'entry': e, 'stat': st}, open(os.path.join(META, name + '.json'), 'w'), ensure_ascii=False)
    s = f"{name:22s} {st['dur']:6.2f}s ch{ch} {st['bytes'] / 1024:7.1f}k  LUFS {st['lufs']:6.1f} M {st['lufs_m']:6.1f} pk {dsp.db(pk):5.1f} off {off:4d} gain {e['gain']:.3f}"
    if 'seam' in st:
        s += f"  seam {st['seam'][0]:5.2f}/{st['seam'][1]:5.2f}"
    print(s, flush=True)
    return e


def trim_silence(x, thr=-62):
    v = np.abs(x) if x.ndim == 1 else np.abs(x).max(0)
    k = np.nonzero(v > dsp.undb(thr) * v.max())[0]
    a, b = max(k[0] - 20, 0), min(k[-1] + 400, len(v))
    y = x[..., a:b].copy()
    m = min(400, b - a)
    y[..., -m:] *= np.linspace(1, 0, m)
    return y


def on_grid(name, kind):
    """loops that are played in time with others start exactly on the first beat"""
    return kind in ('music', 'chant') or name.startswith(('drums_', 'crowd_clap'))


def best_join(dec, a, n, reach=12):
    """The mp3 codec adds different noise to the two copies of the join. Move both loop points together, by whole
    quanta (still exact at 44.1 and 48 kHz), to where the two copies agree best."""
    x = np.atleast_2d(dec)
    c = [a + k * Q for k in sorted(range(-reach, reach + 1), key=abs) if a + k * Q >= 8 and a + k * Q + n + 8 <= x.shape[-1]]
    return min(c, key=lambda p: float(np.mean((x[:, p - 3:p + 3] - x[:, p + n - 3:p + n + 3]) ** 2)))


def seam(dec, a, b):
    """how audible is the jump b -> a in the decoded file?
    (1) sample step at the join relative to the typical step around it, (2) same for 3 ms band energy above 3 kHz"""
    x = dsp.to_mono(dec)
    n = 1024
    j = np.concatenate([x[b - n:b], x[a:a + n]])
    d = np.abs(np.diff(j))
    s1 = d[n - 1] / (np.percentile(np.delete(d, n - 1), 99) + 1e-9)
    h = dsp.hp(np.concatenate([x[b - 8 * n:b], x[a:a + 8 * n]]), 3000, 4)
    w = 132
    e = np.sqrt(np.convolve(h ** 2, np.ones(w) / w, 'same'))
    s2 = e[8 * n - w:8 * n + w].max() / (np.percentile(e[2 * n:-n], 98) + 1e-9)
    return [round(float(s1), 3), round(float(s2), 3)]


def write_index(order=None, recorded=None):
    """update audio.json with everything rendered in this work folder; other entries stay, dead ones go"""
    p = os.path.join(OUT, 'audio.json')
    idx = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    if recorded:
        idx.update(recorded)
    stats = []
    for f in sorted(os.listdir(META)):
        if f.endswith('.json'):
            m = json.load(open(os.path.join(META, f)))
            idx[f[:-5]] = m['entry']
            stats.append(m['stat'])
    idx = {n: e for n, e in idx.items() if os.path.exists(os.path.join(OUT, e['file']))}
    order = order or list(idx)
    idx = {n: idx[n] for n in sorted(idx, key=lambda n: (order.index(n) if n in order else 9999, n))}
    tmp = os.path.join(OUT, 'audio.json.tmp')
    with open(tmp, 'w') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(k)}:{json.dumps(v, ensure_ascii=False, separators=(",", ":"))}'
                                   for k, v in idx.items()) + '\n}\n')
    os.replace(tmp, os.path.join(OUT, 'audio.json'))
    return idx, stats
