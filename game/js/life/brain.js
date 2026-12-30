// The light AI of the street: which of the written lines belongs to this moment. It writes nothing, it chooses.
// Every line and every fact of a situation has a place in a space of 64 numbers (assets/brain/lines.json, made by tools/brain/build.sh with a sentence model); what belongs together lies near each other.
// score = is tied to something that is true here (data/brain/truth.js) + nearness of meaning + fits the character + not heard lately + is recorded. What is not true here and now is out, whatever its score.
// Whoever has nothing to say to the place, the hour or what has just happened keeps his mouth shut: null. Until the numbers are loaded the old choice of audio/lines.js works.
import { base, b64 } from '../core/util.js';
import { needs, cut, SEEN } from '../../data/brain/truth.js';
import { Senses, fact, MAX, DONE } from './situation.js';
import { Fame } from './fame.js';
import { TalkBack } from './talkback.js';
import { Whims } from './whims.js';
/** what is switched on: memory of places, writing to people, odd things around the hero (which of them: DO in whims.js). false = the game runs as if it had never been there */
export const ON = { fame:true, typed:true, whims:true };
/** talk for its own sake: here silence is better than a sentence that could be said anywhere */
export const IDLE = new Set('mutter wait table bar rain weather night drunk prices rent date hitech renovation phone_zombie to_you b_table b_bar b_rain b_wait'.split(' '));
/** called out in passing: rather a sound than the same line again */
export const LOOSE = new Set('near horn_foot bump witness hurt_seen greet police_seen'.split(' '));
/** weights of the score */
export const K = { tie:1.7, near:.55, mood:1.2, kind:.4, who:.3, wild:1.5, tame:.5, noise:.8, own:1.1, voice:.5, here:.25, other:-.55, floor:.22, clear:1.7, same:.74, hot:.6, again:600 }; // hot: when something like this has just happened nobody talks of parking spaces
const code = c => c.map(c => c.map(s => s[0] === '!' ? -fact(s.slice(1))-1 : fact(s)+1)), SIGHT = {}; for (const k in SEEN) SIGHT[k] = code(cut(SEEN[k])); // as numbers: 5 = fact 4 is true, -5 = it is not
const VIGIL = fact('vigil'), clamp = (v, a, b) => v < a ? a : v > b ? b : v;
export class Brain {
  constructor(g, L) { this.g = g; this.L = L; this.X = g ? new Senses(g) : null; if (g) { if (ON.fame) new Fame(g, this.X); if (ON.typed) new TalkBack(g, this.X); if (ON.whims) new Whims(g, this.X); } this.row = new Map(); this.ix = new Map(); this.last = new Map(); this.talk = []; this.V = null; this.D = 64; this.U = new Float32Array(64); this.R = Math.random; this.top = []; this.stats = { n:0, none:0, ms:0 }; this.idle = IDLE; }
  get T() { return this.g?.people?.time ?? 0; }
  /** the numbers come after the first thing somebody says, so no picture waits for them. Bytes as text (base64), because the page service hands out nothing else to people from outside */
  async load(url = new URL('assets/brain/lines.json', base)) { if (this.asked) return; this.asked = true; try { const r = await fetch(url); if (r.ok) this.read(b64((await r.json()).b64).buffer); } catch {} }
  /** 'BRN1', length of the header, header (JSON), vectors of the lines, vectors of the facts, how odd each line is among its kind */
  read(buf) {
    const d = new DataView(buf); if (d.getUint32(0) !== 0x42524e31) return; const h = d.getUint32(4), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, h))), D = this.D = H.dims, ids = H.ids.split(' '), n = ids.length, m = H.facts.length; let o = 8+h; const lines = new Int8Array(buf, o, n*D); o += n*D; const facts = new Int8Array(buf, o, m*D); o += m*D; this.odd = new Uint8Array(buf, o, n); ids.forEach((s, i) => this.ix.set(s, i));
    this.fv = new Int16Array(MAX).fill(-1); this.fw = new Float32Array(MAX); H.facts.forEach((s, i) => { const k = fact(s); this.fv[k] = i; this.fw[k] = H.w[i]; }); this.facts = facts; this.U = new Float32Array(D); this.V = lines; this.scale = H.scale; this.row.clear();
  }
  /** a few lines at a time while the street runs, so that the first word of somebody costs no more than the hundredth */
  warm(K) { if (this.hot === true || !this.L.full) return; this.load(); if (this.V === null && (this.tries = (this.tries || 0)+1) < 40) return; const W = this.hot ||= [...new Set(Object.values(K).flat())].flatMap(k => (this.L.L[k] || []).map(q => [q, k])); for (let i = 0; i < 25 && W.length; i++) { const w = W.pop(); this.of(w[0], w[1]); } if (!W.length) this.hot = true; }
  /** what a line needs, and where it lies */
  of(q, kind) { let r = this.row.get(q[0]); if (!r) { r = { c:code(needs(q[0], kind, q[2], q[3])), i:this.ix.get(q[0]) ?? -1 }; r.odd = r.i < 0 ? .5 : this.odd[r.i]/255; this.row.set(q[0], r); } return r; }
  /** is it true here and now? < 0 = no, else how much it hangs on what is here */
  tie(c, S) { let t = 0; for (const o of c) { let b = -1; for (const a of o) { if (a > 0 ? S.on[a-1] : !S.on[-a-1]) { const w = a > 0 ? Math.max(.12, S.w[a-1]*(this.fw ? Math.max(this.fw[a-1], .15) : .6)) : 0; if (w > b) b = w; } } if (b < 0) return -1; t += b; } return t; }
  /** does it speak of something that has just happened */
  after(c, S) { for (const o of c) for (const a of o) if (a > 0 && DONE[a-1] && S.on[a-1]) return true; return false; }
  /** the middle of everything that is true here */
  middle(S) { const U = this.U, D = this.D, F = this.facts; U.fill(0); for (const i of S.L) { const f = this.fv[i], w = f < 0 ? 0 : S.w[i]*this.fw[i]; if (w > 0) for (let k = 0, o = f*D; k < D; k++) U[k] += F[o+k]*w; } let l = 0; for (let k = 0; k < D; k++) l += U[k]*U[k]; l = 1/(Math.sqrt(l) || 1); for (let k = 0; k < D; k++) U[k] *= l; }
  /** what the hero has just written to him counts for more than the street around them */
  lean(v) { const U = this.U, D = this.D; let l = 0; for (let k = 0; k < D; k++) { U[k] = U[k]*.4+v[k]*.9; l += U[k]*U[k]; } l = 1/(Math.sqrt(l) || 1); for (let k = 0; k < D; k++) U[k] *= l; }
  /** nearness of a line to the middle, in steps of chance: 0 = like any line, 2 = clearly about this */
  near(i) { if (i < 0) return 0; const V = this.V, U = this.U, D = this.D; let s = 0; for (let k = 0, o = i*D; k < D; k++) s += V[o+k]*U[k]; return s*this.scale; }
  /** two lines that say the same: 1 */
  same(a, b) { if (a < 0 || b < 0) return 0; const V = this.V, D = this.D; let s = 0; for (let k = 0, x = a*D, y = b*D; k < D; k++) s += V[x+k]*V[y+k]; return s/16129; }
  /** a line of these kinds for this person at this moment, or null. C.S = the situation if somebody has worked it out already, C.to = who is meant, C.short = seconds it may take */
  pick(kinds, p, C = {}, V) {
    const at = performance.now(), L = this.L, S = C.S || this.X.of(p, C.to, C), idle = this.idle.has(kinds[0]), T = this.T, mind = this.V !== null, m = C.mood ?? p.mood ?? 0, A = this.top; A.length = 0; if (!idle) for (const k of kinds) if (SIGHT[k]) for (const c of SIGHT[k]) if (c[0] > 0) S.set(c[0]-1); if (!mind) this.load(); else { this.middle(S); if (S.typed?.v) this.lean(S.typed.v); } if (idle && S.on[VIGIL]) return null; // nobody chats beside a silent row with candles
   
    const I = p.av && this.g?.minds ? this.g.minds.of(p) : null, fun = clamp((I?.funny ?? .5)*.7+(p.temper ?? .5)*.3, 0, 1), rec = !!V?.rec && V.sexOf !== undefined, own = rec && p.vid !== undefined; let hot = 0; if (idle) for (const i of S.L) if (DONE[i] && S.w[i] > hot) hot = S.w[i]; let n = 0;
    for (let k = 0; k < kinds.length; k++) {
      const Q = L.L[kinds[k]], G = SIGHT[kinds[k]]; if (!Q) continue; let t0 = 0; if (G && idle && (t0 = this.tie(G, S)) < 0) continue; for (let j = 0; j < Q.length; j++) {
        const q = Q[j], o = q[3]; if (!L.fits(o, p, C)) continue; const r = this.of(q, kinds[k]); let t = this.tie(r.c, S); if (t < 0) continue; t = Math.max(t, t0); const z = mind ? clamp(this.near(r.i), -2, 3.5) : 0; if (idle && (t < K.floor && z < K.clear || hot > K.hot && z < 1 && !this.after(r.c, S))) continue; n++;
        let s = K.tie*Math.min(t, 1.5)+K.near*z-(idle ? 0 : k*K.kind)-(o?.mood !== undefined ? Math.abs(o.mood-m)*K.mood : .3)+(o?.who ? K.who : 0)+this.R()*K.noise; s += t > .45 || z > 1.4 ? r.odd*(fun-.3)*K.wild : -r.odd*K.tame;
        const u = this.last.get(q[0]); if (u !== undefined) { const d = Math.max(0, T-u); s -= 3.2*Math.exp(-d/200)+(d < 600 ? 1.1 : 0); } if (rec) { const w = V.worth(q[0], p); s += own ? w >= 8 ? K.own : w >= 4 ? K.own*.6 : K.other : w > 0 ? K.voice+(w > 1.2 ? K.here : 0) : 0; } if (C.short) s -= Math.max(0, (V?.lasts(q[0]) || .25+q[1].length*.06)-C.short)*2;
        if (A.length < 6) A.push({ q, k:kinds[k], s, i:r.i, t, z, odd:r.odd }); else { let w = 0; for (let a = 1; a < 6; a++) if (A[a].s < A[w].s) w = a; if (s > A[w].s) { const e = A[w]; e.q = q; e.k = kinds[k]; e.s = s; e.i = r.i; e.t = t; e.z = z; e.odd = r.odd; } }
      }
    }
    // the same thought in other words is not said twice in a row either
    if (mind) for (const a of A) for (const b of this.talk) { const c = this.same(a.i, b); if (c > K.same) a.s -= (c-K.same)*6; } A.sort((a, b) => b.s-a.s); const b = A[0]; this.stats.n++; this.stats.ms += performance.now()-at; if (!b) { this.stats.none++; return null; } if ((idle || LOOSE.has(kinds[0])) && T-(this.last.get(b.q[0]) ?? -999) < K.again) { this.stats.none++; return null; }
    this.last.set(b.q[0], T); if (this.last.size > 900) for (const k of this.last.keys()) { this.last.delete(k); if (this.last.size < 700) break; } if (b.i >= 0) { this.talk.push(b.i); if (this.talk.length > 10) this.talk.shift(); } L.kind = b.k; this.log?.(kinds, p, C, S, A); return b.q;
  }
  /** how well a written conversation or a phone call belongs to this place and hour: .4 .. 2.6 times as likely, 0 = something in it is not true now. middle(S) comes first */
  begins(id, S) { const r = this.row.get(id) || this.of([id, '', '', null], 'talk'); return S && this.tie(r.c, S) < 0 ? 0 : r.i < 0 || this.V === null ? 1 : clamp(Math.exp(this.near(r.i)*.45), .4, 2.6); }
}
