"""ElevenLabs. Written from the fields of its official client package 2.86, NOT YET TRIED: the host was closed when this was written.
The key is put into the requests by the network of this computer: it is not here, not in the environment, and is never asked for.
voices_eleven.json: { model, limit (characters, hard), lanes, people: { person: { voice: id, stability, similarity, tag: words in [] before every line, rate: price factor of a library voice } } }"""
import base64, json, math, re, ssl, time, urllib.error, urllib.parse, urllib.request, numpy as np
API = 'https://api.elevenlabs.io/'
class Refused(Exception): """this text or voice is not accepted: no second try"""
class Stop(Exception): """no access or no credit: end the whole run"""
def call(path, body=None, tries=5, **q):
    u = API+path+('?'+urllib.parse.urlencode(q, doseq=True) if q else ''); r = urllib.request.Request(u, json.dumps(body).encode() if body is not None else None, {'content-type':'application/json', 'accept':'application/json'})
    for n in range(tries):
        try:
            with urllib.request.urlopen(r, timeout=180, context=ssl.create_default_context()) as a: return json.loads(a.read()), dict((k.lower(), v) for k, v in a.headers.items())
        except urllib.error.HTTPError as e:
            t = e.read().decode('utf8', 'replace')[:600]
            if e.code == 429 or e.code >= 500:
                if n+1 < tries: time.sleep(2**n+1); continue
            if e.code in (401, 402, 403) or 'quota' in t: raise Stop(f'{e.code}: {t}')
            raise Refused(f'{e.code}: {t}')
class Engine:
    name, paid = 'eleven', True
    def __init__(self, conf): self.conf = conf; self.lanes = conf.get('lanes', 3); self.model = conf.get('model', 'eleven_v4')
    def order(self, voice, text, mood=.3, shout=False, place=None, step=0, seed=1):
        """mood and shout become one short stage direction and the freedom of the voice. The third try is calmer and without directions"""
        v = self.conf['people'][voice]; tag = v.get('tag', '')
        way = '' if step >= 2 else 'shouting angrily' if shout and mood > .6 else 'shouting' if shout else 'angry' if mood > .75 else 'annoyed' if mood > .5 else ''
        st = v.get('stability', .5); st = min(1, st+.25) if step >= 2 else max(0, st-(.15 if shout or mood > .6 else 0))
        t = re.sub(r'\s*\.\.\.\s*', ' [short pause] ', text).strip() if self.conf.get('pauses') else text; way = ', '.join(w for w in (tag, way) if w)
        return dict(engine=self.name, model=self.model, voice=v['voice'], text=(f'[{way}] ' if way else '')+t, stability=round(st, 2), similarity=v.get('similarity', .75), seed=seed, rate=v.get('rate', 1))
    def price(self, o): return math.ceil(len(o['text'])*self.conf.get('factor', 1)*o.get('rate', 1))
    def speak(self, o):
        b = dict(text=o['text'], model_id=o['model'], language_code='he', voice_settings=dict(stability=o['stability'], similarity_boost=o['similarity']), seed=o['seed'])
        r, h = call(f"v1/text-to-speech/{urllib.parse.quote(o['voice'])}/with-timestamps", b, output_format='pcm_24000'); a = r.get('alignment') or {}; c = h.get('character-cost')
        return np.frombuffer(base64.b64decode(r['audio_base64']), '<i2').astype('f4')/32768, 24000, dict(cost=int(float(c)) if c else self.price(o), marks=[a.get('characters'), a.get('character_start_times_seconds'), a.get('character_end_times_seconds')] if a else None)
    # ---- for choosing voices, free of charge
    def models(self): return [dict(id=m['model_id'], max=m.get('maximum_text_length_per_request'), price=m.get('model_rates'), he=any(l.get('language_id', '').startswith('he') for l in m.get('languages') or [])) for m in call('v1/models')[0] if m.get('can_do_text_to_speech')]
    def credit(self): s = call('v1/user/subscription')[0]; return {k:s.get(k) for k in ('tier', 'character_count', 'character_limit', 'next_character_count_reset_unix')}
    def mine(self): return [dict(id=v['voice_id'], name=v.get('name'), kind=v.get('category'), labels=v.get('labels'), langs=[l.get('language') for l in v.get('verified_languages') or []]) for v in call('v1/voices')[0].get('voices', [])]
    def library(self, **q): r = call('v1/shared-voices', page_size=100, **q)[0]; return [{k:v.get(k) for k in ('voice_id', 'public_owner_id', 'name', 'gender', 'age', 'accent', 'language', 'locale', 'descriptive', 'use_case', 'category', 'rate', 'usage_character_count_1y', 'description', 'preview_url')} for v in r.get('voices', [])]
