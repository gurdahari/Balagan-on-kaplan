// Sound: loading, the mixer, one-shots and loops. What an event sounds like is written in data/sound.js, how sound behaves in space in space.js.
//
//   source -> gain -> (low-pass) -> panner -> bus [ in -> low-pass -> duck -> level ] -> master -> ears -> glue -> limiter
//                 \-> echo of the place (space.js) ----------------------------------/
import { base, loadJSON, b64, clamp } from '../core/util.js';
import { MIX, VOICES } from '../../data/sound.js';
import { Space } from './space.js';
import { Events } from './events.js';
import { EngineSound, KIND } from './engine.js';
export { KIND };
/** outside things are dulled in a closed car and indoors; the rest belongs to the player */
export const OUTSIDE = ['world', 'cars', 'crowd', 'voice', 'amb'], INSIDE = ['body', 'ui', 'music', 'radio'];
const GROUP = { world:'sfx', cars:'sfx', body:'sfx', ui:'sfx', crowd:'town', amb:'town', voice:'voice', music:'music', radio:'music' }, ALIAS = { out:'world', sfx:'body' }, WORLD = [...OUTSIDE, 'body', 'radio'];
/** a file that need not exist: asked for once, null if it is not there */
export const maybe = u => fetch(new URL(u, base)).then(r => r.ok ? r.json() : null).catch(() => null);
const SMALL = 3e6;                                                  // decoded sounds above this many bytes may be thrown away again

/** a running sound that can be moved and changed; while it is silent it costs nothing */
class Loop {
  constructor(A, name, o) { this.A = A; this.name = name; this.o = o; this.v = o.vol ?? 1; this.r = o.rate ?? 1; this.x = o.x; this.y = o.y; this.z = o.z; this.s = null; this.dead = false; this.still = 0; this.wait = false; A.loops.add(this); if (this.v > .0015) this.wake(); }
  wake() {
    if (this.wait || this.s || this.dead) return; this.wait = true;
    this.A.get(this.name).then(b => {
      this.wait = false; if (!b || this.dead || this.s || this.v <= .0015) return; const A = this.A, c = A.ctx, o = this.o, e = A.idx[this.name] || {}, s = A.node(this.name, b, { ...o, x:this.x, y:this.y, z:this.z, vol:0, rate:this.r, loop:true, move:o.x !== undefined }), a = e.loopStart || 0, L = (e.loopEnd || b.duration)-a;
      s.start(0, o.sync !== undefined && e.loopEnd ? a+(((c.currentTime-o.sync)*this.r)%L+L)%L : o.offset ?? a+Math.random()*L*.98); this.s = s; s.g.gain.setTargetAtTime(this.v*s.base, c.currentTime, o.fade ?? .03);
    });
  }
  vol(v, t = .06) { this.v = v; if (v > .0015) { this.still = 0; if (!this.s) { this.wake(); return; } } if (this.s) this.s.g.gain.setTargetAtTime(v*this.s.base, this.A.ctx.currentTime, t); }
  rate(r, t = .035) { this.r = r; if (this.s) this.s.playbackRate.setTargetAtTime(clamp(r, .2, 3.6), this.A.ctx.currentTime, t); }
  at(x, y, z) { this.x = x; this.y = y; this.z = z; const p = this.s?.pan; if (p) { p.positionX.value = x; p.positionY.value = y; p.positionZ.value = z; } }
  /** dulled by distance and by houses in between; called a few times a second for things that move */
  veil() { const s = this.s; if (!s?.pan) return; const q = this.A.space.look(this.x, this.y, this.z, this.o.clear), t = this.A.ctx.currentTime; if (s.lp) s.lp.frequency.setTargetAtTime(this.cap ? Math.min(q.cut, this.cap) : q.cut, t, .12); if (s.w) s.w.gain.setTargetAtTime(this.A.space.send(this.o.echo, q, this.o), t, .2); this.dim = q.dim; }
  sleep() { const s = this.s; if (!s) return; this.s = null; try { s.stop(); } catch {} this.A.cut(s); }
  stop(t = .12) { if (this.dead) return; this.dead = true; this.A.loops.delete(this); const s = this.s; if (!s) return; const n = this.A.ctx.currentTime; s.g.gain.setTargetAtTime(0, n, t/3); s.onended = () => this.A.cut(s); s.stop(n+t*2); }
}
const NONE = { vol(){}, rate(){}, at(){}, stop(){}, veil(){}, v:0, r:1, s:null, dead:true };

export class Sound {
  constructor() { this.buf = {}; this.idx = {}; this.ready = false; this.vol = { master:.9, sfx:1, music:.6, voice:1, town:.9 }; this.loops = new Set(); this.live = []; this.big = new Map(); this.bus = {}; this.ch = {}; this.max = VOICES.high; this.held = false; this.space = new Space(this); this.ev = new Events(this); this.t = 0; }
  /** the game hands itself over once it exists */
  attach(g) { this.g = g; this.max = VOICES[g.R.preset] || VOICES.medium; this.space.attach(g); this.ev.attach(g); }
  /** must be called from a click or key press */
  async start() {
    if (this.ctx) { if (!this.asleep) this.ctx.resume?.(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; this.build(new C({ latencyHint:'interactive' }));
    try { const [idx, pack, crowd] = await Promise.all([loadJSON('assets/audio/audio.json'), maybe('assets/audio/sfx.pack.json'), maybe('assets/voice/crowd.json')]); this.idx = { ...idx, ...crowd }; this.pack = pack; this.ready = true; this.onready?.(); for (const f of this.wait || []) f(); this.wait = null; } catch (e) { console.warn('audio', e); }
  }
  /** calls f now or as soon as the sounds can be played */
  when(f) { if (this.ready) f(); else (this.wait ||= []).push(f); }
  /** the mixer; the tests build it on an OfflineAudioContext too */
  build(c) {
    this.ctx = c; const G = v => { const g = c.createGain(); g.gain.value = v; return g; }; this.master = G(this.vol.master); const pre = this.pre = G(1);
    this.dull = c.createBiquadFilter(); this.dull.type = 'lowpass'; this.dull.frequency.value = 20000; this.dull.Q.value = .4; const glue = this.glue = c.createDynamicsCompressor(); glue.threshold.value = -16; glue.knee.value = 14; glue.ratio.value = 3; glue.attack.value = .006; glue.release.value = .2; const lim = this.lim = c.createDynamicsCompressor(); lim.threshold.value = -7; lim.knee.value = 2; lim.ratio.value = 20; lim.attack.value = .001; lim.release.value = .09;
    const half = G(.36), clip = c.createWaveShaper(), n = 1025, k = new Float32Array(n); for (let i = 0; i < n; i++) { const x = (i/(n-1)*2-1)*2, a = Math.abs(x); k[i] = a < .72 ? x : Math.sign(x)*(.72+.25*Math.tanh((a-.72)/.25)); } clip.curve = k; this.end = G(1);
    this.master.connect(pre); pre.connect(this.dull); this.dull.connect(glue); glue.connect(lim); lim.connect(half); half.connect(clip); clip.connect(this.end); this.end.connect(c.destination);
    for (const b of [...OUTSIDE, ...INSIDE]) { const q = this.ch[b] = { in:G(1), lp:null, dk:G(1), out:G(0), lean:1 }; let a = q.in; if (OUTSIDE.includes(b) || b === 'radio') { q.lp = c.createBiquadFilter(); q.lp.type = 'lowpass'; q.lp.frequency.value = 20000; q.lp.Q.value = .3; a.connect(q.lp); a = q.lp; } a.connect(q.dk); q.dk.connect(q.out); q.out.connect(this.master); this.bus[b] = q.in; q.out.gain.value = this.level(b); }
    this.bus.out = this.bus.world; this.bus.sfx = this.bus.body; this.space.start(c);
  }
  level(b) { return (MIX[b] ?? 1)*(this.vol[GROUP[b]] ?? 1)*this.ch[b].lean*(this.held && WORLD.includes(b) ? 0 : 1); }
  trim(b, t = .08) { const q = this.ch[b]; if (q) q.out.gain.setTargetAtTime(this.level(b), this.ctx.currentTime, t); }
  /** sliders of the settings: master, music, voice, town (street and crowd), sfx; also a single bus */
  set(b, v) { this.vol[b] = v; if (!this.ctx) return; if (b === 'master') this.master.gain.setTargetAtTime(v, this.ctx.currentTime, .05); else for (const k in this.ch) if (GROUP[k] === b) this.trim(k, .05); }
  /** lasting change of one bus on top of the slider, e.g. music steps back while somebody speaks */
  lean(b, f, t = .3) { const q = this.ch[b]; if (!q || Math.abs(q.lean-f) < .01) return; q.lean = f; this.trim(b, t); }
  /** low-pass of a bus: the town behind closed windows */
  veil(b, hz, t = .15) { const q = this.ch[b]; if (!q?.lp || Math.abs((q.hz || 20000)-hz) < hz*.03) return; q.hz = hz; q.lp.frequency.setTargetAtTime(hz, this.ctx.currentTime, t); }
  /** a blast: everything but `keep` steps back by `depth` (0..1) for `hold` seconds */
  duck(depth, hold, keep = 'world', rel = .35) { const t = this.ctx.currentTime; if (t < (this.dkT || 0) && depth < this.dkD) return; this.dkT = t+hold; this.dkD = depth; for (const b in this.ch) { if (b === keep || b === 'ui') continue; const p = this.ch[b].dk.gain; p.cancelScheduledValues(t); p.setTargetAtTime(1-depth, t, .012); p.setTargetAtTime(1, t+hold, rel); } }
  /** ringing ears: k 0..1, the world comes back over a few seconds */
  ears(k) { if (k < .08) return; const t = this.ctx.currentTime, p = this.dull.frequency, q = this.pre.gain; p.cancelScheduledValues(t); q.cancelScheduledValues(t); p.setTargetAtTime(20000-19500*Math.min(1, k*1.3), t, .01); p.setTargetAtTime(20000, t+.5+1.6*k, 1.1+k); q.setTargetAtTime(1-.6*k, t, .02); q.setTargetAtTime(1, t+.5+1.6*k, 1); this.event('ears', { k, vol:k }); }
  /** the game stands still: the world falls silent, the menu can still be heard; after a while the whole engine sleeps */
  pause(on) { this.held = on; if (!this.ctx) return; for (const b of WORLD) this.trim(b, on ? .06 : .12); clearTimeout(this.pt); if (on) this.pt = setTimeout(() => this.sleep(true), document.hidden ? 300 : 90000); else this.sleep(false); }
  sleep(on) { this.asleep = on; try { on ? this.ctx?.suspend?.() : this.ctx?.resume?.(); } catch {} }

  // ------------------------------------------------------------------ files
  /** in the published game what is always heard together (all voices of one chant) lies in one file: tools/publish/pack_sounds.py */
  shelf(url) { const S = this.files ||= {}; return S[url] ||= loadJSON(url).finally(() => setTimeout(() => { delete S[url]; }, 20000)); }
  get(name) {
    if (this.buf[name]) return this.buf[name]; const e = this.idx[name]; if (!e || !this.ctx) return Promise.resolve(null); const keep = b => { if (b && b.length*b.numberOfChannels*4 > SMALL) this.big.set(name, performance.now()); return b; };
    if (this.pack?.[name] && !/voice\//.test(this.idx[name]?.file)) { const s = atob(this.pack[name]), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); return this.buf[name] = this.ctx.decodeAudioData(u.buffer).then(keep).catch(() => null); }
    return this.buf[name] = (e.pack ? this.shelf('assets/'+e.pack).then(d => b64(d[name]).buffer) : fetch(new URL('assets/audio/' + e.file, base)).then(r => r.arrayBuffer())).then(b => this.ctx.decodeAudioData(b)).then(keep).catch(() => { this.buf[name] = null; return null; });
  }
  preload(list) { if (!this.ready) { this.when(() => this.preload(list)); return; } let i = 0; const f = () => { for (let k = 0; k < 3 && i < list.length; k++) this.get(list[i++]); if (i < list.length) setTimeout(f, 60); }; f(); }

  // ------------------------------------------------------------------ playing
  /** one source with everything behind it; s.g = its volume, s.base = level of the file, s.pan = its place */
  node(name, buf, o) {
    const c = this.ctx, e = this.idx[name] || {}, s = c.createBufferSource(), g = c.createGain(); s.buffer = buf; s.playbackRate.value = o.rate || 1; if (o.loop ?? e.loop) { s.loop = true; if (e.loopEnd) { s.loopStart = e.loopStart; s.loopEnd = e.loopEnd; } } s.base = e.gain ?? 1; g.gain.value = s.base*(o.vol ?? 1); s.connect(g); s.g = g; return this.chain(s, g, o);
  }
  /** gain -> low-pass -> panner -> bus, and the share that goes into the echo */
  chain(s, g, o) {
    const c = this.ctx, bus = this.bus[ALIAS[o.bus] || o.bus || 'world'] || this.bus.world; let out = g; if (o.x === undefined) { out.connect(bus); if (o.echo > 0) { const w = s.w = c.createGain(); w.gain.value = o.echo*.5; g.connect(w); w.connect(this.space.in); } return s; }
    const q = this.space.look(o.x, o.y, o.z, o.clear); if (o.move || q.cut < 14000) { const f = s.lp = c.createBiquadFilter(); f.type = 'lowpass'; f.Q.value = .3; f.frequency.value = q.cut; g.connect(f); out = f; } if (o.echo > 0) { const w = s.w = c.createGain(); w.gain.value = this.space.send(o.echo, q, o); out.connect(w); w.connect(this.space.in); }
    const p = s.pan = c.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = o.ref || 5; p.rolloffFactor = o.roll || 1.1; p.maxDistance = 1500; p.positionX.value = o.x; p.positionY.value = o.y; p.positionZ.value = o.z; if (o.cone) { p.coneInnerAngle = 130; p.coneOuterAngle = 260; p.coneOuterGain = .3; p.orientationX.value = o.cone.dirx; p.orientationY.value = -.1; p.orientationZ.value = o.cone.dirz; } out.connect(p); p.connect(bus); return s;
  }
  /** takes a finished source out of the graph */
  cut(s) { s.onended = null; try { s.disconnect(); s.g.disconnect(); s.lp?.disconnect(); s.pan?.disconnect(); s.w?.disconnect(); s.hp?.disconnect(); s.fx?.forEach(q => q.disconnect()); } catch {} }
  running() { let n = 0; for (const l of this.loops) if (l.s) n++; return n; }
  /** room for one more? if not, the least important sound makes way, or the new one is not played */
  room(pri, loud) { if (this.live.length+(this.lc ?? this.running()) < this.max) return true; let w = null; for (const v of this.live) if (!w || v.pri < w.pri || v.pri === w.pri && v.loud < w.loud) w = v; if (!w || w.pri > pri || w.pri === pri && w.loud >= loud) return false; this.end1(w); return true; }
  end1(v) { const i = this.live.indexOf(v); if (i >= 0) this.live.splice(i, 1); const t = this.ctx.currentTime, s = v.s; s.g.gain.setTargetAtTime(0, t, .012); s.onended = () => { this.cut(s); v.end?.(); }; try { s.stop(t+.06); } catch {} }
  /** one-shot; o: vol, rate, x,y,z, ref, roll, delay, bus, echo, pri 1..9, end() */
  play(name, o = {}) {
    if (!this.ready || this.asleep) return; if (o.x !== undefined && !Number.isFinite(o.x+o.y+o.z)) { if (!(o.y > -99 && o.y < 999) && Number.isFinite(o.x+o.z)) o = { ...o, y:this.space.y ?? 1.6 }; else { console.warn('sound without a place', name); o.end?.(); return; } } if (Array.isArray(name)) name = name[Math.floor(Math.random()*name.length)]; const T = this.ctx.currentTime+(o.delay || 0), f = b => {
      if (!b) { o.end?.(); return; } const now = this.ctx.currentTime; if (now > T+.6) { o.end?.(); return; } const pri = o.pri ?? 4, loud = (o.vol ?? 1)*(this.idx[name]?.gain ?? 1)*(o.x === undefined ? 1 : this.space.fall(o.x, o.y, o.z, o.ref || 5, o.roll || 1.1)); if (loud < .0025 || !this.room(pri, loud)) { o.end?.(); return; }
      const s = this.node(name, b, o.echo === undefined && o.x !== undefined && !o.bus ? { ...o, loop:false, echo:.16 } : { ...o, loop:false }), v = { s, pri, loud, n:o.ev || name, end:o.end }; this.live.push(v); s.start(Math.max(T, now)); s.onended = () => { this.cut(s); const i = this.live.indexOf(v); if (i >= 0) this.live.splice(i, 1); v.end?.(); }; };
    const b = this.get(name); b.then(f);
  }
  /** loop handle: vol(), rate(), at(), stop(); starts silent when vol is 0. o.sync = audio time of beat 0 */
  loop(name, o = {}) { return this.ready ? new Loop(this, name, o) : NONE; }
  event(name, o) { this.ev.fire(name, o); }
  /** sound of the vehicle the player drives */
  engine(type, s) { return new EngineSound(this, type, s); }
  listener(cam) {
    if (!this.ctx) return; const l = this.ctx.listener, e = cam.matrixWorld.elements; this.space.move(e[12], e[13], e[14], -e[8], -e[10]);
    if (l.positionX) { l.positionX.value = e[12]; l.positionY.value = e[13]; l.positionZ.value = e[14]; l.forwardX.value = -e[8]; l.forwardY.value = -e[9]; l.forwardZ.value = -e[10]; l.upX.value = e[4]; l.upY.value = e[5]; l.upZ.value = e[6]; } else { l.setPosition(e[12], e[13], e[14]); l.setOrientation(-e[8], -e[9], -e[10], e[4], e[5], e[6]); }
  }
  /** housekeeping, once a frame */
  update(dt) {
    if (!this.ready) return; this.space.update(dt); if ((this.t -= dt) > 0) return; this.t = .2; let n = 0; const now = performance.now();
    for (const l of this.loops) { if (l.s) { n++; if (l.v <= .0015) { if ((l.still += .2) > 1.2) l.sleep(); } else if (l.s.pan) l.veil(); } } this.lc = n;
    if (this.big.size > 14 && !(this.sweepT > now)) { this.sweepT = now+5000; const used = new Set(); for (const l of this.loops) if (l.s || l.wait) used.add(l.name); for (const v of this.live) used.add(v.n); for (const [k, t] of this.big) { if (used.has(k)) this.big.set(k, now); else if (now-t > 60000 && this.idx[k]?.kind !== 'gun') { this.buf[k] = null; this.big.delete(k); } } }
  }
}
