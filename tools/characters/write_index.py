"""chars.json: what the game needs to know before it loads any pack.  usage: python write_index.py <chars folder>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pack, avatar_labels as AL
d = sys.argv[1]; av = []
for a in sorted(AL.LABEL):
    p = os.path.join(d, f'av_{a}.pack.json')
    if not os.path.exists(p): print('missing', a); continue
    m, _ = pack.read_pack(p); e = dict(id=a, sex=m['sex'], tags=AL.TAGS[a].split(), height=m['height'], top=m['top'], tint=a not in AL.UNIFORM, lods=[l['t'] for l in m['lods']])
    if a in AL.SHOWN_SEX: e['person'] = AL.SHOWN_SEX[a]
    if m.get('cols'): e['cols'] = m['cols']
    av.append(e)
c, _ = pack.read_pack(os.path.join(d, 'clips.pack.json')); clips = [dict(name=k['name'], sex=k['sex'], fps=k['fps'], loop=k['loop'], speed=k['speed'], seconds=round((k['frames'] - 1) / k['fps'], 3)) for k in c['clips']]
o = dict(source='Microsoft Rocketbox avatars and motion capture (MIT licence), reduced, repainted and extended for Balagan on Kaplan', hero=dict(pack='hero.pack.json', color='hero_c.webp', normal='hero_n.webp'), avatars=av, clips=clips)
with open(os.path.join(d, 'chars.json'), 'w') as f: f.write('{"source":%s,\n"hero":%s,\n"avatars":[\n%s\n],\n"clips":[\n%s\n]}\n' % (json.dumps(o['source']), json.dumps(o['hero']), ',\n'.join(json.dumps(a, separators=(',', ':')) for a in av), ',\n'.join(json.dumps(a, separators=(',', ':')) for a in clips)))
print(len(av), 'avatars', len(clips), 'clips')
