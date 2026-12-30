// Spoken lines. Three ways, the first that works: the recorded line (assets/voice), the computer's own Hebrew or English voice, or mumbling at the place where the person stands. The text is always in the bubble above the head.
import { base, clamp, hash } from '../core/util.js';
import { lang, store } from '../core/i18n.js';
import { gender } from './lines.js';
import { maybe } from './audio.js';
const FEMALE = /female|woman|carmit|hila|zira|samantha|jenny|aria|karen|moira|tessa|victoria|susan|hazel|google uk english female/i, MALE = /\bmale|asaf|avri|david|mark|guy|daniel|alex|fred|george|james|ryan/i;

const SAME = /^(hero|stage|dj)/;
const HORN = Float32Array.from({ length:257 }, (_, i) => Math.tanh((i/128-1)*5)*.6);
/** one recorded file: kept as compressed mp3, single lines are cut out of it and decoded when they are needed */
class Reel {
  constructor(V, name) { this.V = V; this.name = name; this.lines = new Map(); }
  load() { return this.p ||= fetch(new URL(`assets/voice/${this.name}.mp3`, base)).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(b => { this.b = new Uint8Array(b); this.scan(); return this; }).catch(() => { this.bad = true; return null; }); }
  /** where every mp3 frame starts */
  scan() {
    const b = this.b, BR = [[0,32,40,48,56,64,80,96,112,128,160,192,224,256,320], [0,8,16,24,32,40,48,56,64,80,96,112,128,144,160]], HZ = [44100, 48000, 32000]; let i = b[0] === 73 && b[1] === 68 && b[2] === 51 ? 10+((b[6]&127)<<21|(b[7]&127)<<14|(b[8]&127)<<7|b[9]&127) : 0; const F = []; let info = false;
    while (i+4 < b.length) { if (b[i] !== 255 || (b[i+1]&0xE0) !== 0xE0) { i++; continue; } const v = b[i+1]>>3&3, br = BR[v === 3 ? 0 : 1][b[i+2]>>4]*1000, sr = HZ[b[i+2]>>2&3]/(v === 3 ? 1 : v === 2 ? 2 : 4), n = v === 3 ? 1152 : 576, size = Math.floor(n/8*br/sr)+(b[i+2]>>1&1); if (!br || !sr || size < 24) { i++; continue; } if (!F.length && !info) { this.sr = sr; this.n = n; const s = String.fromCharCode(...b.subarray(i+4, i+44)); if (/Xing|Info/.test(s)) { info = true; i += size; continue; } } F.push(i); i += size; } F.push(Math.min(i, b.length)); this.F = F; }
  /** the line from `at` for `len` seconds: a few frames more on both sides, because mp3 frames lean on their neighbours */
  async cut(at, len) {
    const k = at.toFixed(2); if (this.lines.has(k)) return this.lines.get(k); if (!await this.load() || this.F.length < 8) return null; const { sr, n, F } = this, lag = 1105, f = Math.floor((at*sr+lag)/n), a = Math.max(0, f-4), z = Math.min(F.length-1, Math.ceil(((at+len)*sr+lag)/n)+3), p = this.V.A.ctx.decodeAudioData(this.b.slice(F[a], F[z]).buffer).then(buf => ({ buf, off:Math.max(0, (at*sr+lag-a*n)/sr-.03), len:len+.07 })).catch(() => null); this.lines.set(k, p); const G = this.V.kept; G.push([this.lines, k]); if (G.length > 18) { const [L, q] = G.shift(); L.delete(q); } return p;
  }
}
export class Voices {
  constructor(g) { this.g = g; this.A = g.sound; this.on = []; this.q = []; this.reels = {}; this.rec = null; this.who = {}; this.packs = {}; this.kept = []; maybe('assets/voice/voice.json').then(j => { if (j) this.index(j); }); try { window.speechSynthesis?.getVoices(); window.speechSynthesis?.addEventListener?.('voiceschanged', () => { this.list = null; }); } catch {} }
  index(j) { this.who = j.voices || {}; this.packs = j.packs || {}; this.rec = j; }
  /** the kinds of lines that this moment needs, best first */
  wanted() { const g = this.g; return g.rally?.on ? ['protest','people','short'] : g.heat?.level ? ['police','short','people'] : g.player.car ? ['road','people','short'] : g.combat?.me?.tense > 0 ? ['fight','short','people'] : ['short','sounds','people','hero']; }
  /** packs come one after the other while the game runs, first those of the moment, then in the order of voice.json. A weak device keeps 10 MB, so what the moment does not need goes again. What is not here yet is only shown as text, nobody waits for his voice */
  next() {
    if (!this.rec || lang() !== 'he' || !this.A.ready || this.A.asleep || navigator.connection?.saveData) return; for (const n in this.reels) { const r = this.reels[n]; if (r.p && !r.F && !r.bad) return; }
    const now = this.wanted(), rank = n => { const i = now.indexOf(n.replace(/_\d+$/, '')); return i < 0 ? 99 : i; }; let mb = this.g.R.preset === 'low' ? 10 : 60; const keep = Object.keys(this.packs).filter(n => !this.reels[n]?.bad).sort((a, b) => rank(a)-rank(b)).filter(n => (mb -= this.packs[n]) > 0), n = keep.find(n => !this.reels[n]?.F);
    if (!n) return; for (const m in this.reels) if (this.reels[m].F && !keep.includes(m)) delete this.reels[m]; this.reel(n).load();
  }
  here(q) { return !!this.reels[q[0]]?.F; }
  /** all lines of a conversation are here */
  have(T) { return T.lines.every((l, i) => { const q = this.rec?.[`${T.id}.${i}`]; return !q || q.some(t => this.here(t)); }); }
  /** how much one voice sounds like another: 1 = the same, 0 = not at all */
  alike(v, own) { if (v === own) return 1; const i = this.who[own]?.near?.indexOf(v) ?? -1; return i < 0 ? 0 : .7-i*.1; }
  /** how well a voice suits somebody who may have spoken before */
  suits(v, p) { return p.vid === undefined ? this.fit(v, p) : this.alike(v, p.vid)*3; }
  /** what a recording adds to the choice of a line: most in the person's own voice, a lot in a similar one */
  worth(id, p) { const t = this.take(id, p, true); if (!t) return 0; const h = this.here(t) ? .8 : 0; if (p.vid === undefined) return .9+h; const a = this.alike(t[3], p.vid); return a === 1 ? 8+h : a > .25 ? 4.5+a+h : h*.2; }
  /** the sex in which the lines of a part are recorded, null = not recorded */
  sexOf(ids) { if (!this.rec || lang() !== 'he') return null; for (const id of ids) { const q = this.rec[id]?.[0]; if (q) return this.who[q[3]]?.sex || null; } return null; }
  /** 0 = another sex, 1 = could be, 2 = the right age too */
  fit(v, p) { const w = this.who[v]; if (!w || w.sex === 'f' !== (p.sex === 'f')) return 0; return /old|senior|elder|^[6-9]\d/.test(String(w.age)) === !!(p.av?.tags?.includes?.('older') || p.old) ? 2 : 1; }
  /** recording of a line for a person, or null. Whoever has spoken once keeps that voice; loose = better a similar voice than none */
  take(id, p, loose, you = 'm') { const T = id && this.rec?.[id]; if (!T || lang() !== 'he') return null; const h = hash((p.id ?? 1)|0, 91)*97; let b = null, bs = 0; for (let i = 0; i < T.length; i++) { const v = T[i][3]; if (T[i][4] && T[i][4] !== you) continue; let s = p.vid === undefined ? this.fit(v, p) : v === p.vid ? 9 : loose && this.fit(v, p) ? this.fit(v, p)*.4+this.alike(v, p.vid)*2 : 0; if (!s) continue; s += (h+i*.37)%1*.5+(this.here(T[i]) ? .8 : 0); if (s > bs) { bs = s; b = T[i]; } } return b; }
  /** the voices that have recorded all lines of speaker i of a conversation; null = there are no recordings of it */
  cover(T, i) { if (!this.rec || lang() !== 'he') return null; const M = T.vs ||= []; if (M[i] !== undefined) return M[i]; let S = null; T.lines.forEach((l, k) => { if (typeof l[0] === 'number' && l[0] !== i) return; const V = new Set((this.rec[`${T.id}.${k}`] || []).map(q => q[3])); S = S ? new Set([...S].filter(v => V.has(v))) : V; }); return M[i] = S?.size ? [...S] : null; }
  /** how fast the recordings of a person are played: a little slower is deeper too, as from a bigger body. One voice becomes many people that way, without a trace of a machine. The hero, the stage and the radio stay as they were recorded, and so does whoever speaks from no place (missions) */
  pace(p, v) { return p.x === undefined || p.id === undefined || SAME.test(v) ? 1 : p.pace ??= clamp(1+(.985-(p.s ?? .985))*.8+(hash(p.id|0, 57)-.5)*.17, .9, 1.11); }
  /** seconds a line takes */
  length(text, id, p, you) { const t = this.take(id, p, true, you); return t ? t[2]/this.pace(p, t[3]) : .75+text.length*(lang() === 'en' ? .056 : .072); }
  /** how long the recording of a line is, 0 = there is none */
  lasts(id) { const q = lang() === 'he' && this.rec?.[id]?.[0]; return q ? q[2] : 0; }
  /** p: x,y,z (without: not in space), d2 = squared distance to the player, sex, id; o: id of the line, shout, flat = not in space, vol */
  say(p, text, o = {}) {
    const A = this.A; if (!A.ready || A.asleep || !text) return; if (p.x === undefined) o = { ...o, flat:true }; const d = Math.sqrt(p.d2 ?? 0), far = o.shout ? 34 : 17; if (d > far) return; const v = o.vol ?? 1, t = this.take(o.id, p, true, o.you); if (t) { if (p.vid === undefined) p.vid = t[3]; this.play(p, t, o, d); return; }
    const secs = o.secs || this.length(text); if (d < (o.shout ? 20 : 10.5) && this.computer(p, text, o, d, secs)) return; this.mumble(p, secs, v*(d < 7 ? 1 : .8), o);
  }
  /** a sound without words from somebody near: laugh, sigh, cough, yawn, sneeze, whistle, gasp, scream, tss, shh, nu, wow, aha, yo, oy, mhm. Never in the way of a line; returns its length, 0 = nothing was heard */
  noise(p, kind, vol = 1) {
    const A = this.A; if (!A.ready || A.asleep || !p || p.gone || !(p.d2 < 15*15)) return 0; const t = this.take('n_'+kind, p, true); if (!t) return 0; if (!this.here(t)) return 0; let n = 0; for (const q of this.on) if (!q.dead) { if (q.p === p) return 0; n++; } if (n >= (this.g.R.preset === 'low' ? 2 : 3)) return 0;
    this.play(p, t, { vol, shout:kind === 'scream' }, Math.sqrt(p.d2)); return t[2]/this.pace(p, t[3]);
  }
  room(d) { const max = this.g.R.preset === 'low' ? 2 : 3; for (let i = this.on.length-1; i >= 0; i--) if (this.on[i].dead) this.on.splice(i, 1); if (this.on.length < max) return true; let w = null; for (const q of this.on) if (!w || q.d > w.d) w = q; if (w.d <= d) return false; this.drop(w); return true; }
  drop(q) { if (q.dead) return; q.dead = true; const t = this.A.ctx.currentTime; for (const s of q.S) { s.g.gain.setTargetAtTime(0, t, .03); try { s.stop(t+.15); } catch {} } }
  source(p, buf, vol, o) { const c = this.A.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = buf; s.base = 1; g.gain.value = vol; if (o.fx === 'mega') { const b = c.createBiquadFilter(), w = c.createWaveShaper(); b.type = 'bandpass'; b.frequency.value = 1500; b.Q.value = .7; w.curve = HORN; s.connect(b); b.connect(w); w.connect(g); s.fx = [b, w]; } else s.connect(g); s.g = g; this.A.chain(s, g, o.flat ? { bus:'voice', echo:.06 } : { x:p.x, y:(p.y ?? 0)+1.6, z:p.z, ref:o.shout ? 6 : 2.7, roll:o.shout ? 1.1 : 1.35, bus:'voice', echo:o.shout ? .3 : .12, move:true }); return s; }
  reel(n) { return this.reels[n] ||= new Reel(this, n); }
  /** recorded line */
  async play(p, t, o, d) {
    const r = this.reel(t[0]); r.t = this.A.ctx.currentTime; const at = this.A.ctx.currentTime, h = p.hushed, q = await r.cut(t[1], t[2]), c = this.A.ctx; if (!q) { r.bad && this.mumble(p, t[2], 1, o); return; } if (c.currentTime-at > .9 || p.gone || p.hushed !== h || !this.room(d)) return; const s = this.source(p, q.buf, 0, o), n = c.currentTime+.01, v = (o.vol ?? 1)*1.1, k = this.pace(p, t[3]), L = q.len/k; s.playbackRate.value = k; s.g.gain.setValueAtTime(0, n); s.g.gain.linearRampToValueAtTime(v, n+.012); s.g.gain.setValueAtTime(v, n+Math.max(.03, L-.03)); s.g.gain.linearRampToValueAtTime(0, n+L); s.start(n, q.off, q.len+.02);
    const e = { p, d, S:[s], dead:false, end:n+L, flat:o.flat, buf:q.buf, t0:n, off:q.off, k }; this.on.push(e); s.onended = () => { e.dead = true; this.A.cut(s); };
  }
  /** no words, but a voice from the right place: phrases of an invented language, as long as the line */
  async mumble(p, secs, vol, o) {
    const A = this.A, d = Math.sqrt(p.d2 ?? 0); if (o.flat || !this.room(d)) return; const e = { p, d, S:[], dead:false, end:A.ctx.currentTime+secs }; this.on.push(e); const f = p.sex === 'f' ? 'f' : 'm', id = Math.abs((p.id ?? 1)|0); let t = 0, k = id%4; const rate = .92+hash(id, 5)*.16+(o.shout ? .06 : 0);
    while (t < secs-.25 && e.S.length < 4) { const n = `mumble_${f}_${k%4+1}`; k += 1+(e.S.length&1); const b = await A.get(n); if (!b || e.dead || p.gone) break; const L = Math.min(b.duration/rate, secs-t+.15), s = this.source(p, b, 0, o), c = A.ctx, n0 = Math.max(c.currentTime+.01, e.end-secs+t), v = vol*(A.idx[n]?.gain ?? .3)*(o.shout ? 1.7 : 1); s.playbackRate.value = rate; s.g.gain.setValueAtTime(0, n0); s.g.gain.linearRampToValueAtTime(v, n0+.03); s.g.gain.setValueAtTime(v, n0+Math.max(.05, L-.08)); s.g.gain.linearRampToValueAtTime(0, n0+L); s.start(n0); s.stop(n0+L+.05); s.onended = () => { A.cut(s); if (s === e.S[e.S.length-1]) e.dead = true; }; e.S.push(s); t += L+.12; }
    if (!e.S.length) e.dead = true;
  }
  /** the best voices of this computer for the language of the game, women and men apart */
  voices() {
    const L = lang() === 'en' ? 'en' : 'he'; if (this.list?.L === L && this.list.n) return this.list; let V = []; try { V = window.speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().replace(/^iw/, 'he').startsWith(L)); } catch {} V.sort((a, b) => /natural|neural|premium|enhanced|online|google/i.test(b.name)-/natural|neural|premium|enhanced|online|google/i.test(a.name)); const f = V.filter(v => FEMALE.test(v.name)), m = V.filter(v => !FEMALE.test(v.name) && MALE.test(v.name)); return this.list = { L, n:V.length, all:V, f, m };
  }
  get speaks() { return !!window.speechSynthesis && store.get('voices', true) && this.voices().n > 0; }
  /** at most two lines wait; the nearest goes first, old ones are forgotten */
  computer(p, text, o, d, secs) { if (!this.speaks) return false; const now = performance.now(); this.q = this.q.filter(q => now-q.t < 1300 && !q.p.gone); if (this.talking) { if (this.q.length >= 2) { const w = this.q[1]; if (w.d <= d) return false; this.q.pop(); } this.q.push({ p, text, o, d, secs, t:now }); this.q.sort((a, b) => a.d-b.d); return true; } this.utter({ p, text, o, d, secs }); return true; }
  utter({ p, text, o, d, secs }) {
    try {
      const S = window.speechSynthesis, L = this.voices(), W = p.sex === 'f' ? L.f : L.m, own = W.length > 0, u = new SpeechSynthesisUtterance(text), r = hash((p.id ?? 1)|0, 33), P = this.A.space, dx = o.flat ? 0 : P.dist(p.x ?? P.x, (p.y ?? P.y)+1.5, p.z ?? P.z); u.voice = own ? W[Math.floor(r*W.length)] : L.all[0]; u.lang = u.voice.lang; u.pitch = clamp((p.sex === 'f' ? (own ? 1 : 1.4) : (own ? .86 : .55))+(r-.5)*.36+(o.shout ? .12 : 0), .1, 2); u.rate = clamp((o.rate || 1.04)+(p.temper ?? .4)*.22+(o.shout ? .08 : 0), .6, 1.6);
      u.volume = clamp(this.A.vol.master*(this.A.vol.voice ?? 1)*(o.vol ?? 1)*(o.flat ? 1 : 1/(1+Math.max(0, dx-(o.shout ? 7 : 3))*.13))*(1-.45*P.shut)); const id = this.uid = (this.uid || 0)+1; this.talking = true; this.now = p; const done = () => { if (id !== this.uid) return; this.talking = false; this.now = null; clearTimeout(this.ut); const t = performance.now(); let n; while ((n = this.q.shift())) if (t-n.t < 1300 && !n.p.gone) { this.utter(n); break; } }; u.onend = u.onerror = done; clearTimeout(this.ut); this.ut = setTimeout(() => { if (id === this.uid) { try { S.cancel(); } catch {} done(); } }, 2500+secs*1900); S.speak(u);
    } catch { this.talking = false; }
  }
  hush() { this.q.length = 0; this.uid = (this.uid || 0)+1; this.talking = false; this.now = null; clearTimeout(this.ut); try { window.speechSynthesis?.cancel(); } catch {} if (this.A.ctx) for (const q of this.on) this.drop(q); }
  /** one person stops in the middle of a line: at the next short pause if there is one within s seconds, else he fades out in that time. Whoever is not talking yet does not begin. Returns whether anything was to be heard */
  cease(p, s = .35) {
    const A = this.A, c = A.ctx; this.q = this.q.filter(q => q.p !== p); if (this.now === p) { this.uid = (this.uid || 0)+1; this.talking = false; this.now = null; clearTimeout(this.ut); try { window.speechSynthesis?.cancel(); } catch {} return true; } if (!c) return false; const t = c.currentTime; p.hushed = (p.hushed || 0)+1; let was = false;
    for (const e of this.on) { if (e.p !== p || e.dead) continue; was = true; let T = s, soft = s*.8; if (e.buf && t > e.t0) { const D = e.buf.getChannelData(0), sr = e.buf.sampleRate, i0 = Math.floor((e.off+(t-e.t0)*e.k)*sr), w = Math.floor(.03*sr), N = Math.floor(s*e.k*sr/w); let top = 0, b = -1; for (let j = 0; j < N; j++) { let q = 0; for (let i = i0+j*w; i < i0+(j+1)*w && i < D.length; i += 3) q += Math.abs(D[i]); q /= w/3; if (q > top) top = q; if (j > 1 && q < .006 && b < 0) b = j; } if (b > 0) { T = b*w/sr/e.k+.02; soft = .05; } }
      for (const q of e.S) { const g = q.g.gain; g.cancelScheduledValues(t); g.setValueAtTime(Math.max(g.value, .0001), t); g.setValueAtTime(Math.max(g.value, .0001), t+T-Math.min(soft, T)); g.linearRampToValueAtTime(0, t+T); try { q.stop(t+T+.03); } catch {} } e.end = t+T; }
    return was;
  }
  /** voices move with their owners; music and crowd step back a little while somebody close speaks */
  update(dt) {
    if ((this.lt = (this.lt ?? 5)-dt) < 0) { this.lt = 1; this.next(); } const A = this.A, now = A.ctx.currentTime; let near = this.talking && (this.now?.d2 ?? 0) < 90 ? 1 : 0; for (let i = this.on.length-1; i >= 0; i--) { const q = this.on[i]; if (q.dead || now > q.end+3) { this.on.splice(i, 1); continue; } const p = q.p; q.d = Math.sqrt(p.d2 ?? 0); if (p.gone || p.state === 'down' || q.d > 40) { this.drop(q); continue; } if (q.d < 9) near = 1; if (!q.flat) for (const s of q.S) if (s.pan) { s.pan.positionX.value = p.x; s.pan.positionY.value = (p.y ?? 0)+1.6; s.pan.positionZ.value = p.z; } }
    if (near !== this.near) { this.near = near; A.space.speech = near ? .8 : 1; A.lean('music', near ? .72 : 1, .25); A.lean('radio', near ? .6 : 1, .25); A.lean('amb', near ? .82 : 1, .3); }
  }
}
export { gender };
