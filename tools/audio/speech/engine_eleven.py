"""ElevenLabs. The key is put into the requests by the network of this computer: it is not here, not in the environment, and is never asked for.
voices_eleven.json: { limit: credits, hard; people: { person: { voice: id, name, tag: stage direction before every line, stability, similarity } } }
Two models: 'v4' (0.4 credits a character, tags included) and 'turbo' (half of it). What was really charged stands in the header Character-Cost."""
import base64, contextlib, fcntl, json, os, subprocess, tempfile, time, numpy as np
API, MODEL, PRICE = 'https://api.elevenlabs.io/', dict(v4='eleven_v4', turbo='eleven_v4_turbo'), dict(v4=.4, turbo=.2)
class Refused(Exception): """this text or voice is not accepted: no second try with it"""
class Stop(Exception): """no access or no credit: end the whole run"""
@contextlib.contextmanager
def lane(n=3):
    """at most n requests at the same moment, whatever number of programs is running"""
    d = os.environ.get('SPEECH_WORK', tempfile.gettempdir())+'/lanes'; os.makedirs(d, exist_ok=True)
    while True:
        for i in range(n):
            f = open(f'{d}/{i}', 'w')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError: f.close(); continue
            try: yield
            finally: f.close()
            return
        time.sleep(.1)
def call(path, body=None, tries=5, **q):
    """-> (answer, headers). curl, because it knows the way out of this computer"""
    from urllib.parse import urlencode; url = API+path+('?'+urlencode(q, doseq=True) if q else '')
    for n in range(tries):
        with tempfile.TemporaryDirectory() as d, lane():
            r = subprocess.run(['curl', '-sS', '-m', '170', '-D', d+'/h', '-o', d+'/b', '-w', '%{http_code}', '-H', 'content-type: application/json']+(['-X', 'POST', '--data-binary', '@-'] if body is not None else [])+[url], input=json.dumps(body, ensure_ascii=False).encode() if body is not None else None, capture_output=True)
            code = r.stdout.decode()[-3:]; b = open(d+'/b', 'rb').read() if os.path.exists(d+'/b') else b''; H = {}
            for l in (open(d+'/h', encoding='latin1') if os.path.exists(d+'/h') else []): k, _, v = l.partition(':'); H[k.strip().lower()] = v.strip()
        if code == '200': return json.loads(b), H
        t = b.decode('utf8', 'replace')[:500] or r.stderr.decode()[:300]
        if code == '000': raise ConnectionError(t)                       # the answer may have been made and charged: not asked again by itself
        if (code == '429' or code[0] == '5') and n+1 < tries: time.sleep(2**n+1); continue
        raise (Stop if code in ('401', '402') or 'quota' in t or 'credit' in t else Refused)(f'{code}: {t}')
sound = lambda r: np.frombuffer(base64.b64decode(r['audio_base64']), '<i2').astype('f4')/32768
class Engine:
    name, paid, lanes = 'eleven', True, 3
    def __init__(self, conf): self.conf = conf; self.price_of = {**PRICE, **conf.get('price', {})}
    def person(self, p): return self.conf['people'][p]
    def order(self, voice, text, model='v4', seed=1, stability=None):
        """what is asked for, exactly: equal orders are never paid for twice"""
        v = self.person(voice); return dict(engine=self.name, model=model, voice=v['voice'], text=text, stability=v.get('stability', .5) if stability is None else stability, similarity=v.get('similarity', .75), seed=seed, **{k:v[k] for k in ('speed', 'style') if k in v})
    def scene(self, turns, model='v4', seed=1, stability=.5): return dict(engine=self.name, model=model, turns=[[self.person(p)['voice'], t] for p, t in turns], stability=stability, seed=seed)
    @staticmethod
    def letters(o): return sum(len(t) for _, t in o['turns']) if 'turns' in o else len(o['text'])
    def price(self, o): return round(self.letters(o)*self.price_of[o['model']]+1, 1)
    def speak(self, o):
        """-> samples, rate, { cost, marks: [letters, from, to], parts: [[turn, from s, to s], ...] }"""
        fmt = dict(output_format='pcm_24000')
        if 'turns' in o: r, h = call('v1/text-to-dialogue/with-timestamps', dict(inputs=[dict(voice_id=v, text=t) for v, t in o['turns']], model_id=MODEL[o['model']], language_code='he', settings=dict(stability=o['stability']), seed=o['seed']), **fmt)
        else: r, h = call(f"v1/text-to-speech/{o['voice']}/with-timestamps", dict(text=o['text'], model_id=MODEL[o['model']], language_code='he', voice_settings=dict(stability=o['stability'], similarity_boost=o['similarity'], **{k:o[k] for k in ('speed', 'style') if k in o}), seed=o['seed']), **fmt)
        a, c = r.get('alignment') or {}, h.get('character-cost'); return sound(r), 24000, dict(cost=float(c) if c else self.price(o), measured=bool(c), marks=[a.get('characters'), a.get('character_start_times_seconds'), a.get('character_end_times_seconds')], parts=[[s.get('dialogue_input_index'), s['start_time_seconds'], s['end_time_seconds']] for s in r.get('voice_segments') or []] or None)
    # ---- free of charge, for choosing voices
    def credit(self): s = call('v1/user/subscription')[0]; return {k:s.get(k) for k in ('tier', 'character_count', 'character_limit', 'max_character_limit_extension', 'next_character_count_reset_unix')}
    def library(self, **q): r = call('v1/shared-voices', page_size=100, **q)[0]; return r.get('voices', [])
