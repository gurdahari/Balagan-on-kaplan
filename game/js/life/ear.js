// What somebody writes to a person, as numbers: letters in groups of two to five, whole words and pairs of words, hashed into a table (assets/brain/ear.json, made by tools/brain/ear/build.sh).
// read(text) → { what:'askway', sure:0..1, second, about:['rent'], tone:-1..1, v:64 numbers in the same space as the lines, place } in well under a millisecond. Nothing leaves the computer.
import { base, b64 } from '../core/util.js';
const FINAL = { 'ך':'כ', 'ם':'מ', 'ן':'נ', 'ף':'פ', 'ץ':'צ' };
/** one way of writing: no vowels, no final letters, no quotes, at most two equal letters in a row, one at the end of a word */
export const clean = s => s.toLowerCase().normalize('NFC').replace(/[\u0591-\u05c7]/g, '').replace(/[ךםןףץ]/g, c => FINAL[c]).replace(/["'`׳״’‘“”]/g, '').replace(/([a-zא-ת])\1+(?![a-zא-ת])/g, '$1').replace(/(.)\1{2,}/g, '$1$1').replace(/[0-9]+/g, '0').replace(/([?!])[?!]*/g, ' $1 ').replace(/[^a-z0א-ת?!]+/g, ' ').trim();
const mix = (h, c) => Math.imul(h^c, 16777619), text = (s, h = 2166136261) => { for (let i = 0; i < s.length; i++) h = mix(h, s.charCodeAt(i)); h ^= h>>>15; h = Math.imul(h, 2246822519); return (h^h>>>13)>>>0; };
/** the places in the table that a text touches (n = size of the table) */
export function touch(s, n) {
  const W = clean(s).split(' ').filter(Boolean).slice(0, 24), O = []; if (!W.length) return O;
  for (let i = 0; i < W.length; i++) { const w = W[i]; O.push(text('w'+w)%n); if (i) O.push(text('p'+W[i-1]+' '+w)%n); if (w.length > 1) { const q = '<'+w+'>'; for (let k = 2; k < 6; k++) for (let a = 0; a+k <= q.length; a++) O.push(text(q.slice(a, a+k))%n); } }
  O.push(text('first '+W[0])%n, text('last '+W[W.length-1])%n, text('long '+Math.min(6, W.length))%n); return O;
}
export class Ear {
  constructor() { this.M = null; }
  async load(url = new URL('assets/brain/ear.json', base)) { if (this.asked) return this.asked; return this.asked = (async () => { try { const r = await fetch(url); if (r.ok) this.open(await r.json()); } catch {} })(); }
  /** table (8 bits) n x d, then the weights that make questions, subjects and tone of the d numbers */
  open(J) { const u = b64(J.b64), i8 = new Int8Array(u.buffer, u.byteOffset, u.length), { n, d, what, about } = J, a = n*d, m = what.length+about.length+1; this.M = { n, d, what, about, places:J.places, W:i8.subarray(0, a), H:i8.subarray(a, a+m*d), b:J.bias, sw:J.sw, sh:J.sh }; this.e = new Float32Array(d); this.o = new Float32Array(m); }
  read(s) {
    const M = this.M; if (!M) return null; const F = touch(s, M.n), { d, W, H } = M, e = this.e.fill(0), o = this.o; if (!F.length) return null; for (const f of F) for (let k = 0, a = f*d; k < d; k++) e[k] += W[a+k]; const c = M.sw/Math.sqrt(F.length); for (let k = 0; k < d; k++) e[k] *= c;
    for (let i = 0; i < o.length; i++) { let q = 0; for (let k = 0, a = i*d; k < d; k++) q += H[a+k]*e[k]; o[i] = q*M.sh[i < M.what.length ? 0 : 1]+M.b[i]; }
    const nw = M.what.length; let t = 0, b = 0, z = -1, top = -1e9; for (let i = 0; i < nw; i++) if (o[i] > top) top = o[i]; for (let i = 0; i < nw; i++) { o[i] = Math.exp(o[i]-top); t += o[i]; if (o[i] > o[b]) b = i; } for (let i = 0; i < nw; i++) if (i !== b && (z < 0 || o[i] > o[z])) z = i;
    const about = []; for (let i = 0; i < M.about.length; i++) { const p = 1/(1+Math.exp(-o[nw+i])); if (p > .5) about.push([M.about[i], p]); } about.sort((x, y) => y[1]-x[1]); const v = new Float32Array(64); let l = 0; for (let k = 0; k < 64; k++) l += e[k]*e[k]; l = 1/(Math.sqrt(l) || 1); for (let k = 0; k < 64; k++) v[k] = e[k]*l;
    return { what:M.what[b], sure:o[b]/t, second:M.what[z], about:about.slice(0, 2).map(q => q[0]), tone:Math.tanh(o[o.length-1]), v, place:this.place(s) };
  }
  /** a place that he asks for, by its own word: 'cafe', 'azrieli' ... */
  place(s) { const q = ' '+clean(s)+' '; let b = null, n = 0; for (const [k, L] of Object.entries(this.M.places)) for (const w of L) if (w.length > n && new RegExp(`[ \\u05d1\\u05dc\\u05d4\\u05de\\u05e9]${w}[ ?!]`).test(q)) { b = k; n = w.length; } return b; }
}
