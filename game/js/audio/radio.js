// The car radio. Stations go on while nobody listens, there is a rustle between them, and the player's own music files make one more station (they stay on this computer).
import { base, clamp } from '../core/util.js';
import { lang, store, t } from '../core/i18n.js';
import { STATIONS } from '../../data/radio.js';
const MINE = { id:'my', he:'הרדיו שלי', en:'My Radio', list:[], own:true }, NO = /scooter|bike|bicycle|cart/;
/** a running piece of music. The browser reads the mp3 bit by bit (a song unpacked at once takes 50 MB); where that is not allowed it is unpacked after all */
export class Deck {
  constructor(R) { this.R = R; this.A = R.A; const c = this.A.ctx; this.g = c.createGain(); this.g.gain.value = 0; }
  async open(blob, at) {
    const c = this.A.ctx; if (!Deck.plain) try {
      const e = this.el = new Audio(); this.url = URL.createObjectURL(blob); e.preload = 'auto'; await new Promise((ok, no) => { e.onloadedmetadata = ok; e.onerror = no; setTimeout(no, 5000); e.src = this.url; }); if (this.dead) return false; this.dur = e.duration; if (at > this.dur-2) return true;
      this.s = c.createMediaElementSource(e); this.s.connect(this.g); if (at > .2) e.currentTime = at; await e.play(); this.t0 = c.currentTime-at; e.onended = () => this.onend?.(); this.look(at); return true;
    } catch { this.drop(); if (this.dead) return false; this.el = null; }
    const b = await c.decodeAudioData(await blob.arrayBuffer()).catch(() => null); if (!b || this.dead) return false; this.dur = b.duration; if (at > this.dur-2) return true; const s = this.s = c.createBufferSource(); s.buffer = b; s.connect(this.g); s.start(0, at); this.t0 = c.currentTime-at; s.onended = () => this.onend?.(); return true;
  }
  /** some browsers hand over silence for files of a closed frame: then the other way is taken */
  look(at) { if (Deck.seen) return; const a = this.A.ctx.createAnalyser(), d = new Float32Array(2048); this.s.connect(a); let n = 0, top = 0; const f = () => { if (this.dead) return; a.getFloatTimeDomainData(d); for (const v of d) top = Math.max(top, Math.abs(v)); if (top > 1e-4) { Deck.seen = true; a.disconnect(); return; } if (++n < 24 || this.el.currentTime < at+1) { if (n < 80) setTimeout(f, 100); return; } a.disconnect(); Deck.plain = true; this.R.again(); }; setTimeout(f, 250); }
  get time() { return this.el ? this.el.currentTime : this.A.ctx.currentTime-this.t0; }
  hold(on) { if (this.el) try { on ? this.el.pause() : this.el.play().catch(() => {}); } catch {} }
  drop() { try { this.s?.disconnect(); this.s?.stop?.(); } catch {} this.s = null; if (this.el) { this.el.onended = this.el.onerror = null; try { this.el.pause(); this.el.removeAttribute('src'); this.el.load(); } catch {} } if (this.url) URL.revokeObjectURL(this.url); this.url = null; }
  stop(t = .3) { if (this.dead) return; this.dead = true; this.onend = null; this.g.gain.cancelScheduledValues(0); this.g.gain.setTargetAtTime(0, this.A.ctx.currentTime, t/4); setTimeout(() => { this.drop(); this.g.disconnect(); }, t*1000+80); }
}
/** the player's files: kept in memory, and in the browser's store where there is one */
const box = {
  db:() => new Promise((ok, no) => { try { const q = indexedDB.open('radio', 1); q.onupgradeneeded = () => q.result.createObjectStore('f', { autoIncrement:true }); q.onsuccess = () => ok(q.result); q.onerror = no; } catch (e) { no(e); } }),
  async all() { try { const d = await box.db(); return await new Promise((ok, no) => { const q = d.transaction('f').objectStore('f').getAll(); q.onsuccess = () => ok(q.result); q.onerror = no; }); } catch { return []; } },
  async put(L) { try { const s = (await box.db()).transaction('f', 'readwrite').objectStore('f'); for (const f of L) s.put({ name:f.name, blob:f.blob }); } catch {} },
  async wipe() { try { (await box.db()).transaction('f', 'readwrite').objectStore('f').clear(); } catch {} },
};
export class Radio {
  constructor(g) {
    this.g = g; this.A = g.sound; this.id = 0; this.d = null; this.out = 0; this.S = [...STATIONS, MINE];
    // Older versions saved the dial position. Keep those choices, including My Radio and off.
    const saved = store.get('radio', null);
    const station = typeof saved === 'number' ? ['med','hiphop','techno','jazz','surf','my'][saved] : saved;
    this.k = saved === -1 ? -1 : Math.max(0, this.S.findIndex(q => q.id === station));
    this.blobs = new Map(); box.all().then(L => { for (const f of L) this.own(f.name, f.blob); });
  }
  tune(k) { this.k = k; store.set('radio', this.st?.id ?? -1); }
  get now() { return this.A.ctx.currentTime; }
  get st() { return this.S[this.k]; }
  // ------------------------------------------------------------------ the player's own music
  own(name, blob) { MINE.list.push({ name:name.replace(/\.\w+$/, '').replace(/_/g, ' '), blob }); }
  get count() { return MINE.list.length; }
  /** opens the file window of the computer; f is called when something was added */
  add(f) {
    const i = document.createElement('input'); i.type = 'file'; i.multiple = true; i.accept = 'audio/*,.mp3,.m4a,.ogg,.wav,.flac';
    i.onchange = () => {
      const L = [...i.files].filter(q => /^audio\//.test(q.type) || /\.(mp3|m4a|ogg|wav|flac|aac|opus)$/i.test(q.name)).map(q => ({ name:q.name, blob:q }));
      if (L.length) {
        this.stop(); MINE.i = MINE.list.length; MINE.at = 0;
        for (const q of L) this.own(q.name, q.blob);
        box.put(L); this.tune(this.S.indexOf(MINE));
        // The settings menu pauses the game. Start at the next driving update.
        if (this.g.player.car && !this.quiet) this.want = this.g.time+.01;
      }
      f?.(L.length);
    };
    i.click();
  }
  wipe() { if (this.st === MINE) this.stop(); MINE.list.length = 0; box.wipe(); }
  // ------------------------------------------------------------------ knob
  /** a press: short = next station, long = off (update looks how long) */
  turn() { if (!this.quiet) this.press = performance.now(); }
  next(n = 1) { const N = this.S.length; this.stop(.06); this.tune(this.k < 0 ? 0 : (this.k+n+N)%N); this.rustle(); this.start(); }
  nextTrack() {
    const q = this.st;
    if (this.quiet || !q?.list.length) return;
    this.stop(.1); q.i = ((q.i ?? 0)+1)%q.list.length; q.at = 0; q.left = this.now; this.want = 0;
    this.start();
  }
  off() { this.stop(.1); if (this.k >= 0) this.was = this.k; this.tune(-1); this.show(t('radio_off'), ''); }
  rustle() { this.A.play('radio_static', { vol:.5, bus:'radio', pri:8, rate:.9+Math.random()*.3 }); }
  /** the file behind a name, as it lies on the server or in the pack */
  blob(n) { if (typeof n === 'object') return Promise.resolve(n.blob); if (this.blobs.has(n)) return this.blobs.get(n); const A = this.A, e = A.idx[n]; if (!e) return Promise.resolve(null); let p; if (A.pack?.[n]) { const s = atob(A.pack[n]), u = new Uint8Array(s.length); for (let i = 0; i < u.length; i++) u[i] = s.charCodeAt(i); p = Promise.resolve(new Blob([u], { type:'audio/mpeg' })); } else p = fetch(new URL('assets/audio/'+e.file, base)).then(r => r.ok ? r.blob() : null).then(b => b && new Blob([b], { type:'audio/mpeg' })).catch(() => null); this.blobs.set(n, p); if (this.blobs.size > 4) this.blobs.delete(this.blobs.keys().next().value); return p; }
  title(n) { if (typeof n === 'object') return n.name; const e = this.A.idx[n] || {}; return lang() === 'en' ? e.title : e.titleHe; }
  start(show = true) { const q = this.st; if (!q || this.d || this.busy === this.id && this.busy || !this.A.ready) return; if (!q.list.length) { if (show) this.show(lang() === 'en' ? q.en : q.he, t('radio_empty')); return; } q.i = (q.i ?? 0)%q.list.length; q.at ??= q.own ? 0 : 6+Math.random()*40; q.left ??= this.now; this.play(q, q.own ? q.at : q.at+this.now-q.left, show); }
  async play(q, at, show) {
    const id = ++this.id, n = q.list[q.i], b = await this.blob(n); if (id !== this.id) return; this.at = at; const go = f => { q.i = (q.i+1)%q.list.length; this.play(q, f, !this.out); }; if (!b) { if ((this.tries = (this.tries || 0)+1) < 4) go(0); return; }
    const d = this.d = new Deck(this); this.pipe(d); const ok = await d.open(b, at); if (id !== this.id) { d.stop(.05); return; } if (!ok || !d.s) { this.d = null; d.stop(.01); if (!ok) { if ((this.tries = (this.tries || 0)+1) < 4) go(0); return; } go(clamp(at-d.dur, 0, 30)); return; } this.tries = 0;
    if (this.A.held) d.hold(true);
    d.g.gain.setTargetAtTime(this.gain(n), this.now, show ? .12 : .02); d.onend = () => { if (id !== this.id) return; this.d = null; d.stop(.02); go(0); }; if (show && !this.out) this.show(lang() === 'en' ? q.en : q.he, this.title(n));
  }
  /** foreign files are not levelled: a safe middle */
  gain(n) { return typeof n === 'object' ? .42 : this.A.idx[n]?.gain ?? .5; }
  /** starts the same piece again where it was, on the other way */
  again() { const q = this.st, d = this.d; if (!d || !q) return; const at = d.time; this.d = null; d.stop(.01); this.play(q, at, false); }
  stop(t = .3) { const q = this.st; this.id++; const d = this.d; if (!d) return; this.d = null; if (q) { q.at = d.time; q.left = this.now; } d.stop(t); }
  hold(on) { this.d?.hold(on); }
  // ------------------------------------------------------------------ in the car or beside it
  /** inside: straight to the ears. Outside: from the car, only what comes through the sheet metal */
  pipe(d) {
    const c = this.A.ctx; if (!this.inn) { this.inn = c.createGain(); this.inn.connect(this.A.bus.radio); this.oug = c.createGain(); this.oug.gain.value = 0; this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 520; this.lp.Q.value = .5; this.pan = c.createPanner(); this.pan.panningModel = 'equalpower'; this.pan.distanceModel = 'inverse'; this.pan.refDistance = 3; this.pan.rolloffFactor = 1.5; this.oug.connect(this.lp); this.lp.connect(this.pan); this.pan.connect(this.A.bus.cars); } d.g.connect(this.inn); d.g.connect(this.oug);
  }
  enter(car) { this.car = car; this.left = 0; this.side(false); if (NO.test(car.type)) { this.stop(.2); this.quiet = true; return; } this.quiet = false; if (this.k >= 0 && !this.d) this.want = this.g.time+1.1; }
  exit() { this.want = 0; this.press = 0; if (!this.d) { this.stop(); return; } this.side(true); this.left = this.g.time+45; }
  side(out) { this.out = out; if (!this.inn) return; const n = this.now; this.inn.gain.setTargetAtTime(out ? 0 : 1, n, out ? .18 : .1); this.oug.gain.setTargetAtTime(out ? .9 : 0, n, .15); }
  update(dt) {
    const g = this.g, I = g.input; if (this.press) { const held = I.is('radio'), T = performance.now()-this.press; if (!held && T < 480) { this.press = 0; if (!this.quiet) this.next(); } else if (T >= 480) { this.press = 0; if (this.k >= 0) this.off(); else { this.tune(this.was ?? 0); this.rustle(); this.start(); } } }
    if (this.want && g.time > this.want) { this.want = 0; if (g.player.car && !this.quiet) this.start(); } if (!this.out || !this.d) return; const c = this.car, P = this.A.space; if (!c || c.gone || g.time > this.left || P.dist(c.x, c.y, c.z) > 60) { this.stop(1); this.out = false; return; } this.pan.positionX.value = c.x; this.pan.positionY.value = c.y+.9; this.pan.positionZ.value = c.z; const o = g.time < this.left-43.5 || (c.doorT?.[0] || c.doorT?.[1]); if (o !== this.oo) { this.oo = o; this.lp.frequency.setTargetAtTime(o ? 6000 : 520, this.now, .12); }
  }
  /** name of the station at the upper edge, like a car display */
  show(a, b) { let e = this.e; if (!e) { e = this.e = document.createElement('div'); e.className = 'station'; e.appendChild(document.createElement('b')); e.appendChild(document.createElement('span')); document.getElementById('hud')?.appendChild(e); } e.firstChild.textContent = a; e.lastChild.textContent = b || ''; e.dir = lang() === 'en' ? 'ltr' : 'rtl'; e.classList.add('on'); clearTimeout(this.et); this.et = setTimeout(() => e.classList.remove('on'), 3200); }
}
