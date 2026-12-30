# Vectors of all texts with an ONNX sentence model: python -I embed.py <model folder> <texts.json> <out.npz> <en|he> [threads]
# Lines are 'documents', atoms of a situation are 'queries' with an instruction (multilingual-e5-large-instruct, MIT). What is in <out> already is not computed again; it is saved every two minutes.
import sys, json, os, time, hashlib
import numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
folder, src, out, lang = sys.argv[1:5]; threads = int(sys.argv[5]) if len(sys.argv) > 5 else 3
TASK = 'Given a moment in the street, retrieve what somebody there would say about it'
T = json.load(open(src)); texts = [f'Instruct: {TASK}\nQuery: {t[lang]}' if t['kind'] == 'atom' else t[lang] for t in T]
key = lambda s: hashlib.md5(s.encode()).hexdigest()
have = {}
if os.path.exists(out): z = np.load(out); have = dict(zip(z['k'].tolist(), z['v']))
def save():
    ks = list(have); np.savez(out+'.tmp.npz', k=np.array(ks), v=np.stack([have[k] for k in ks])); os.replace(out+'.tmp.npz', out)
todo = sorted({t for t in texts if key(t) not in have}, key=len); print(lang, len(todo), 'to do of', len(texts), flush=True)
if todo:
    tok = Tokenizer.from_file(folder+'/tokenizer.json'); tok.no_padding(); tok.no_truncation(); o = ort.SessionOptions(); o.intra_op_num_threads = threads
    s = ort.InferenceSession(folder+'/model.onnx', o, providers=['CPUExecutionProvider']); names = {i.name for i in s.get_inputs()}; t0 = last = time.time()
    for b in range(0, len(todo), 16):
        I = todo[b:b+16]; E = [tok.encode(t).ids for t in I]; L = max(map(len, E)); ids = np.ones((len(I), L), np.int64); mask = np.zeros((len(I), L), np.int64)
        for r, e in enumerate(E): ids[r, :len(e)] = e; mask[r, :len(e)] = 1
        F = {'input_ids': ids, 'attention_mask': mask}
        if 'token_type_ids' in names: F['token_type_ids'] = np.zeros_like(ids)
        h = s.run([s.get_outputs()[0].name], F)[0]; v = (h*mask[..., None]).sum(1)/mask.sum(1)[:, None]; v = v/np.linalg.norm(v, axis=1, keepdims=True)
        for r, t in enumerate(I): have[key(t)] = v[r].astype(np.float16)
        if time.time()-last > 120: save(); last = time.time(); print(b+len(I), 'of', len(todo), 'secs %d' % (last-t0), flush=True)
    save(); print('finished', len(todo), 'secs %d' % (time.time()-t0), flush=True)
