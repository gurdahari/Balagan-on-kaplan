// What a full place sounds like: voices, a laugh, glasses, the coffee machine, the grill, and in bars a song out of the loudspeaker. One hears the room one stands in and, muffled, the open bar one passes.
// All of it follows the people who really sit there and the hour: a bar is quiet at five and loud at ten.
import { clamp, damp, hash } from '../../core/util.js';
import { Dining } from '../dining.js';
import { Deck } from '../../audio/radio.js';
const R = Math.random, BAR = /^(bar|wine)$/, EAT = /^(cafe|bakery|sweet|rest|italian|asian|grill|pizza|burger|hummus|fish|falafel|shawarma|street|juice|gelato|deli)$/, FIRE = /^(burger|grill|shawarma|street)$/, CUPS = /^(cafe|bakery|sweet)$/;
/** the loudspeaker of a bar plays one of the kinds of music of the town */
const SONGS = [['radio_jazz_1','radio_jazz_2'],['radio_surf_1','radio_surf_2'],['radio_hiphop_1','radio_hiphop_2'],['radio_med_1','radio_med_2'],['radio_techno_1','radio_techno_2']];
export class Noise {
  constructor(Q) { this.Q = Q; this.g = Q.g; this.bed = {}; this.full = this.song = this.t = 0; this.next = { laugh:6, glass:3, cups:8 }; this.wish = 0; this.R = null; this.deck = null; this.id = 0; }
  /** 0..1: how lively a room is now */
  life(q) { if (!q.open || !q.home) return 0; let n = 0; for (const p of q.home.list) if (p.state === 'sit') n++; return clamp(.55*Dining.busy(q.kind, this.g.sky.hours)+.08*n); }
  lay(n, v) { let q = this.bed[n]; if (!q) { if (v < .02) return; q = this.bed[n] = { v:0, h:this.g.sound.loop(n, { vol:0, bus:'amb' }) }; } if (Math.abs(q.v-v) > .01 || !v && q.v) { q.v = v; q.h.vol(v, .2); } }
  /** the room one hears: where one stands, else an open bar whose door is near */
  pick() {
    const Q = this.Q, c = this.g.R.cam.position; let b = null, d = 0, far = 11; if (Q.at && (BAR.test(Q.at.kind) || EAT.test(Q.at.kind))) b = Q.at; else if (!Q.at) for (const q of Q.list) if (BAR.test(q.kind) && q.open && q.door) { const e = Math.hypot(q.door.x-c.x, q.door.y+1.5-c.y, q.door.z-c.z); if (e < far) { far = d = e; b = q; } }
    this.R = b; this.inn = b === Q.at; this.wish = b ? this.life(b)*(this.inn ? 1 : .30*clamp(1.15-d/11)) : 0; const h = this.g.sky.hours; this.tune = b && BAR.test(b.kind) && b.open && !this.g.player.car ? (h > 19 || h < 3 ? .34 : .20)*(this.inn ? 1 : .42*clamp(1.15-d/11)) : 0;
  }
  update(dt) {
    const g = this.g, A = g.sound; if (!A?.ready || !(dt > 0)) return; if ((this.t -= dt) <= 0) { this.t = .25; this.pick(); } const q = this.R, bar = q && BAR.test(q.kind), f = this.full = damp(this.full, this.wish, 1.8, dt); this.lay('amb_cafe', f < .01 ? 0 : f*(bar ? 2.3 : 1.7)); this.lay('crowd_murmur_loop', f < .01 ? 0 : f*(bar ? 1.5 : .5));
    this.lay('grill_loop', q && this.inn && q.open && FIRE.test(q.kind) ? .28 : 0); this.play(dt); if (!q || !this.inn || f < .12) return; const N = this.next;
    if ((N.glass -= dt) <= 0) { N.glass = (bar ? 1.6 : 3)+R()*7*(1.2-f); this.at(q, R() < .5 ? 'bottle_clonk_1' : 'bottle_clonk_2', .95, .05+R()*.05, 1.5+R()*.4); } if (f > .45 && (N.laugh -= dt) <= 0) { N.laugh = 8+R()*24; this.at(q, R() < .5 ? 'crowd_laugh_1' : 'crowd_laugh_2', 1.3, (bar ? .34 : .16)*f, .96+R()*.1); }
    if (CUPS.test(q.kind) && q.counter && (N.cups -= dt) <= 0) { N.cups = 22+R()*40; A.play('coffee_machine', { x:q.counter.x, y:q.y+1.1, z:q.counter.z, vol:.45, ref:1.8, pri:3 }); }
  }
  /** a small sound somewhere in the room */
  at(q, n, y, vol, rate) { const p = q.at((R()-.5)*q.w*.8, .6+R()*(q.d-1.2), y); this.g.sound.play(n, { x:p[0], y:p[1], z:p[2], vol, rate, ref:1.6, pri:3 }); }
  /** the song: it goes on while one stands outside, only duller; another bar plays something else */
  play(dt) {
    const A = this.g.sound, w = this.tune || 0, q = w ? this.R : null; this.song = damp(this.song, q && this.deck?.id === q.id ? w : 0, 2, dt); if (this.deck && this.song < .004 && (!q || this.deck.id !== q.id)) { this.deck.d.stop(.1); this.deck = null; }
    if (q && !this.deck && !this.busy) this.open(q); const D = this.deck; if (!D) return; if (Math.abs(D.v-this.song) > .004) { D.v = this.song; D.g.gain.setTargetAtTime(this.song, A.ctx.currentTime, .1); } const cut = this.inn && q ? 14000 : 620; if (D.cut !== cut) { D.cut = cut; D.lp.frequency.setTargetAtTime(cut, A.ctx.currentTime, .25); }
  }
  async open(q) {
    const radio = this.g.scape?.radio, A = this.g.sound, c = A.ctx; if (!radio?.blob || !c) return; this.busy = true; try { const L = SONGS[Math.floor(hash(q.id, 41)*SONGS.length)], n = L[(this.id++)%L.length], b = await radio.blob(n); if (!b) { this.busy = 'none'; return; } const d = new Deck({ A, again() {} }), g = c.createGain(), lp = c.createBiquadFilter(); g.gain.value = 0; lp.type = 'lowpass'; lp.frequency.value = 620; d.g.gain.value = 1; d.g.connect(lp); lp.connect(g); g.connect(A.bus.music); const D = { d, g, lp, id:q.id, v:0, cut:620 };
      d.onend = () => { if (this.deck === D) { d.stop(.05); this.deck = null; } }; if (await d.open(b, R()*40)) this.deck = D; else d.stop(.01); this.busy = false; } catch { this.busy = 'none'; }
  }
  stop() { for (const n in this.bed) this.bed[n].h.stop(.3); this.bed = {}; this.deck?.d.stop(.2); this.deck = null; this.full = 0; this.R = null; }
}
