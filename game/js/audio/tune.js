// Small sounds made on the spot, without a recording: strings of a guitar, the buzzer at the door, water, the signature tunes of the television channels. All melodies are our own.
const B = new Map(), rate = 32000;
/** a plucked string, computed once per note (Karplus and Strong) */
function string(c, f, bright = .5) {
  const k = Math.round(f*10)+'/'+bright; let b = B.get(k); if (b) return b; const n = Math.floor(rate*1.9), P = rate/f, N = Math.max(2, Math.floor(P)), fr = P-N, d = new Float32Array(n), q = new Float32Array(N+2); let l = 0; for (let i = 0; i < N+2; i++) { const w = Math.random()*2-1; l += (w-l)*bright; q[i] = l; }
  const loss = Math.pow(.001, 1/(f*(f < 160 ? 3.4 : 2.4))); let i0 = 0, last = 0; for (let i = 0; i < n; i++) { const i1 = (i0+1)%(N+1), a = q[i0]*(1-fr)+q[i1]*fr, v = (a+last)*.5*loss; last = a; d[i] = a*Math.min(1, i/40)*(i > n-900 ? (n-i)/900 : 1); q[i0] = v; i0 = i1; }
  b = c.createBuffer(1, n, rate); b.copyToChannel(d, 0); B.set(k, b); return b;
}
const on = S => S.ready && S.ctx && !S.asleep;
function send(S, node, vol, bus = 'body') { const g = S.ctx.createGain(); g.gain.value = vol; node.connect(g); g.connect(S.bus[bus] || S.bus.body); return g; }
export function pluck(S, f, vol = .5, delay = 0) { if (!on(S)) return; const c = S.ctx, s = c.createBufferSource(); s.buffer = string(c, f); const g = send(S, s, vol); s.onended = () => { s.disconnect(); g.disconnect(); }; s.start(c.currentTime+delay); }
const hz = n => 440*Math.pow(2, (n-69)/12);
/** chords as midi notes from the lowest string */
const CH = { Am:[45,52,57,60,64], F:[41,48,53,57,60], C:[48,52,55,60,64], G:[43,50,55,59,62], Em:[40,47,52,55,59], Dm:[50,57,62,65,69], E:[40,47,52,56,59], D:[50,57,62,66,69] };
export const SONGS = [['Am','F','C','G'], ['Dm','Am','E','Am'], ['G','D','Em','C'], ['Em','C','G','D']];
/** one bar of accompaniment: way 0 strummed, 1 picked, 2 with a beat between */
export function bar(S, name, way, vol = .3) {
  const N = CH[name]; if (!N) return; if (way === 1) { [0,2,3,4,3,2,3,2].forEach((i, k) => pluck(S, hz(N[i]), vol*(k ? .8 : 1.1), k*.25)); return; }
  const T = way === 2 ? [[0,1],[.75,.6],[1,.9],[1.5,.7]] : [[0,1],[.5,.55],[.75,.7],[1.25,.65],[1.5,.85]]; T.forEach(([t, v], j) => { const L = j%2 ? [...N].reverse() : N; L.forEach((n, i) => pluck(S, hz(n), vol*v*(.75+Math.random()*.25), t+i*.014)); });
}
/** the buzzer of the intercom */
export function buzz(S, vol = .16) { if (!on(S)) return; const c = S.ctx, t = c.currentTime; for (const [a, d] of [[0, .42], [.62, .5]]) { const o = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(); o.type = 'sawtooth'; o.frequency.value = 118; f.type = 'bandpass'; f.frequency.value = 900; f.Q.value = .8; o.connect(f); f.connect(g); g.connect(S.bus.body); g.gain.setValueAtTime(0, t+a); g.gain.linearRampToValueAtTime(vol, t+a+.01); g.gain.setValueAtTime(vol, t+a+d-.02); g.gain.linearRampToValueAtTime(0, t+a+d); o.start(t+a); o.stop(t+a+d); o.onended = () => { o.disconnect(); f.disconnect(); g.disconnect(); }; } }
/** the lock of the entrance that hums while it is open, a finished washing machine, a microwave */
export function beep(S, f = 1900, n = 3, vol = .07) { if (!on(S)) return; const c = S.ctx, t = c.currentTime; for (let i = 0; i < n; i++) { const o = c.createOscillator(), g = c.createGain(); o.frequency.value = f; o.connect(g); g.connect(S.bus.body); const a = t+i*.42; g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(vol, a+.01); g.gain.setValueAtTime(vol, a+.2); g.gain.linearRampToValueAtTime(0, a+.22); o.start(a); o.stop(a+.25); o.onended = () => { o.disconnect(); g.disconnect(); }; } }
/** water: k = 'shower' | 'tap' | 'can'; returns stop() */
export function water(S, k = 'tap', vol = .2) {
  if (!on(S)) return () => {}; const c = S.ctx; let b = B.get('noise'); if (!b) { b = c.createBuffer(1, rate*2, rate); const d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random()*2-1; B.set('noise', b); } const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; s.loop = true; f.type = 'bandpass'; f.frequency.value = k === 'shower' ? 3200 : k === 'can' ? 1700 : 2400; f.Q.value = k === 'shower' ? .35 : .9; s.connect(f); f.connect(g); g.connect(S.bus.body); g.gain.value = 0; g.gain.setTargetAtTime(vol, c.currentTime, .08); s.start(); return () => { g.gain.setTargetAtTime(0, c.currentTime, .12); s.stop(c.currentTime+.6); s.onended = () => { s.disconnect(); f.disconnect(); g.disconnect(); }; };
}
/** signature tune: L = [[note, beat, length, loudness]…], o: { type, beat, bus, drum } */
export function tune(S, L, vol = .12, o = {}) {
  if (!on(S)) return; const c = S.ctx, t0 = c.currentTime+.03, B0 = o.beat || .16, out = c.createGain(), f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.cut || 2600; out.gain.value = vol; out.connect(f); f.connect(S.bus[o.bus || 'body']); let end = 0;
  for (const [n, b, l = 1, v = 1] of L) for (const [k, w] of o.type === 'bell' ? [[1, 1], [2.76, .35], [5.4, .12]] : [[1, 1], [1.004, .6]]) { const s = c.createOscillator(), g = c.createGain(), a = t0+b*B0, e = a+l*B0*1.15; s.type = o.type === 'bell' ? 'sine' : o.type || 'triangle'; s.frequency.value = hz(n)*k; s.connect(g); g.connect(out); g.gain.setValueAtTime(0, a); g.gain.linearRampToValueAtTime(v*w, a+.012); g.gain.exponentialRampToValueAtTime(.001, e+(o.type === 'bell' ? .9 : .12)); s.start(a); s.stop(e+(o.type === 'bell' ? 1 : .2)); s.onended = () => { s.disconnect(); g.disconnect(); }; end = Math.max(end, e); }
  setTimeout(() => { try { out.disconnect(); f.disconnect(); } catch {} }, (end-c.currentTime+2.5)*1000); return end-t0;
}
