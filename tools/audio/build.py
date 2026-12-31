"""Rebuild the synthesised sounds of the game -> game/assets/audio/*.mp3 + audio.json

    pip install -r requirements.txt        (plus the programs ffmpeg with libmp3lame, and espeak-ng 1.51)
    python build.py                        everything (about 25 minutes of cpu time)
    python build.py radio crowd               only these modules
    python build.py engine_ horn_          only sounds whose name starts with ...
    python build.py --check                no rendering: measure what is there, list problems

The Israeli Mix tracks are finished MP3s kept in game/assets/audio. All other sounds use fixed seeds. Work files (tts cache, float masters, statistics)
go to $BALAGAN_AUDIO_WORK, default <tmp>/balagan-audio. $BALAGAN_AUDIO_OUT writes the result somewhere else (to compare).

    dsp.py fx.py drums.py inst.py voice.py   synthesis          bank.py   mp3 writer, loop points, loudness, index
    sfx_drive.py    engines, tyres, horns, sirens, crashes, street beds
    crowd.py        murmur, cheers, chants                      protest_drums.py   three drum loops at 125 bpm
    sfx_world.py    impacts, steps, shops, phone, interface, animals, interiors
    band.py radio.py score.py                                   songs, menu / tension / chase music, stings
    sfx_guns.py     guns, bullet hits, explosions, fire      sfx_melee.py   fists, bottles, tools, alarms, police radio
    sfx_voice.py    grunts, pain, screams, panic (no words)
    tests/          classifier checks and recipe tuning      speech/        Hebrew speech recogniser check, downloader
"""
import importlib
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES = ['sfx_drive', 'crowd', 'protest_drums', 'sfx_world', 'score', 'radio', 'sfx_guns', 'sfx_melee', 'sfx_voice', 'sfx_town']
LIMIT = 25_000_000
RECORDED = ['radio_tlv_1', 'radio_tlv_2', 'radio_tlv_3', 'radio_tlv_4']
JOBS = int(os.environ.get('JOBS', '2'))


def catalogue():
    return [(m, n) for m in MODULES for n in importlib.import_module(m).SOUNDS]


def render(job):
    m, n = job
    env = {**os.environ, 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'NUMBA_NUM_THREADS': '1'}
    p = subprocess.run([sys.executable, os.path.join(HERE, m + '.py'), n], env=env, capture_output=True, text=True)
    line = [q for q in p.stdout.splitlines() if q.startswith(n + ' ')]
    print(line[-1] if line and not p.returncode else f'FAILED {m}.{n}\n{p.stderr[-1500:]}', flush=True)
    return p.returncode


def check(names):
    """measure the finished folder; returns the number of problems"""
    import bank
    import dsp
    idx = json.load(open(os.path.join(bank.OUT, 'audio.json'), encoding='utf-8'))
    bad = [f'{n}: missing in audio.json' for n in names if n not in idx]
    bad += [f'{n}: not in the catalogue' for n in idx if n not in names]
    files = {f for f in os.listdir(bank.OUT) if f.endswith('.mp3')}
    bad += [f'{f}: file without entry' for f in files - {e['file'] for e in idx.values()}]
    for n, e in idx.items():
        p = os.path.join(bank.OUT, e['file'])
        if not os.path.exists(p):
            bad.append(f'{n}: no file')
            continue
        x = bank.decode(p, bank.channels(p))
        m = dsp.to_mono(x)
        d = len(m) / dsp.SR
        if np.abs(x).max() >= .99:
            bad.append(f'{n}: peak {np.abs(x).max():.2f}')
        if abs(m.mean()) > 2e-3:
            bad.append(f'{n}: dc {m.mean():.4f}')
        if 'loopStart' in e:
            a, b = e['loopStart'] * dsp.SR, e['loopEnd'] * dsp.SR
            if not 0 <= a < b <= len(m) or abs((b - a) / 147 - round((b - a) / 147)) > 1e-3:
                bad.append(f'{n}: loop points {a} {b}')
            s = bank.seam(x, int(round(a)), int(round(b)))
            if max(s) > (2.6 if e['kind'] in ('music', 'crowd') else 1.8):        # a drum hit on the first beat is not a click
                bad.append(f'{n}: loop join {s}')
        elif e['loop']:
            bad.append(f'{n}: loop without loop points')
        elif not e['loop']:
            v = np.abs(m)
            k = np.nonzero(v > .003 * v.max())[0]
            if k[0] > .06 * dsp.SR and e['kind'] not in ('radio', 'music', 'crowd'):
                bad.append(f'{n}: {k[0] / dsp.SR:.2f} s of silence at the start')
            if d - k[-1] / dsp.SR > (1.0 if e['kind'] == 'radio' else .5):
                bad.append(f'{n}: {d - k[-1] / dsp.SR:.2f} s of silence at the end')
    size = sum(os.path.getsize(os.path.join(bank.OUT, f)) for f in os.listdir(bank.OUT))
    if size > LIMIT:
        bad.append(f'folder is {size} bytes, limit {LIMIT}')
    print(f'{len(idx)} sounds, {size / 1e6:.2f} MB, {len(bad)} problems')
    print('\n'.join(bad))
    return len(bad)


def main():
    a = [q for q in sys.argv[1:] if not q.startswith('--')]
    jobs = catalogue()
    names = [n for _, n in jobs] + RECORDED
    fails = 0
    if '--check' not in sys.argv:
        pick = [j for j in jobs if not a or j[0] in a or any(j[1].startswith(q) for q in a)]
        with ThreadPoolExecutor(JOBS) as ex:
            fails = sum(1 for c in ex.map(render, pick) if c)
    import bank
    # An alternate render folder starts empty. Bring the finished recordings and their titles along.
    source = os.path.join(HERE, '../../game/assets/audio')
    recorded = {}
    if '--check' not in sys.argv and not os.path.samefile(source, bank.OUT):
        with open(os.path.join(source, 'audio.json'), encoding='utf-8') as f:
            index = json.load(f)
        for name in RECORDED:
            recorded[name] = index[name]
            shutil.copyfile(os.path.join(source, name + '.mp3'), os.path.join(bank.OUT, name + '.mp3'))
    bank.write_index(names, recorded)
    sys.exit(1 if fails + check(names) else 0)


if __name__ == '__main__':
    main()
