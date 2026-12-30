"""ZONOS3-Mini on this computer (free, for trying things out; the owner did not like its voices, nothing of it is shipped).
Needs the running server, address in SPEECH_SERVER (default http://127.0.0.1:1921). voices_zonos.json: person -> { a: speaker, b: second speaker to blend with, t: 0..1, k: controls }"""
import json, os, re, urllib.request, tape
class Engine:
    name, paid, lanes = 'zonos', False, 1
    def __init__(self, conf): self.conf, self.url, self.ids = conf, os.environ.get('SPEECH_SERVER', 'http://127.0.0.1:1921')+'/v2/', None
    def order(self, voice, text, mood=.3, shout=False, place=None, step=0, seed=1):
        """exactly what is asked for: equal orders are never made twice"""
        v = self.conf['people'][voice]; f = (1, .8, .4)[min(step, 2)]; c = dict(v.get('k') or {})
        for k, d in (('mood.arousal', 2*mood if mood > .45 or shout else 0), ('emotions.angry', 2*(mood-.5) if mood > .6 else 0), ('delivery.loud', 1.3 if shout else 0), ('delivery.conversational', 0 if shout else 1.5)): c[k] = round(c.get(k, 0)+d*f, 2)
        return dict(engine=self.name, voice={k:v[k] for k in ('a', 'b', 't') if k in v}, text=re.sub(r'\s*\.\.\.\s*', '... ', text).strip(), controls={k:d for k, d in c.items() if d}, seed=seed)
    def price(self, o): return 0
    def speak(self, o):
        if self.ids is None:
            self.ids = {}
            for s in json.load(urllib.request.urlopen(self.url+'speakers', timeout=20))['speakers']:
                for n in (s.get('original_name') or '', s['label']): self.ids[re.split(r'[_ /(.]', n.split('/')[-1])[0]] = s['id']
        v = o['voice']; q = dict(text=o['text'], speaker_mode='embedding', controls=o['controls'], seed=o['seed'], language='he', stream=False, format='wav', laci=True)
        q.update(dict(speaker_blend_embedding_id_a=self.ids[v['a']], speaker_blend_embedding_id_b=self.ids[v['b']], speaker_blend_t=v.get('t', .5)) if 'b' in v else dict(speaker_embedding_id=self.ids[v['a']]))
        x, sr = tape.read(urllib.request.urlopen(urllib.request.Request(self.url+'generate', json.dumps(q).encode(), {'content-type':'application/json'}), timeout=170).read()); return x, sr, dict(cost=0)
