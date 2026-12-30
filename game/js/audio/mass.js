// A rally as a body of sound around the player. What people talk, shout, clap and sing comes from where they stand (crowd.hear, five times a second); the loudspeaker towers follow each other with the time sound needs; drums, chants and megaphones keep one common beat.
import { clamp, damp } from '../core/util.js';
import { lang } from '../core/i18n.js';
const R = Math.random, AIR = 340, SING = /chant|sing/;
/** what each mood of the crowd is made of: talk, roar, chant, claps on the beat, applause, horns, drums, whistles per second */
const MIX = {
  talk:   { talk:1,   roar:.22, clap:0,   app:0,   horn:.05, drum:.55, wh:.12 },
  listen: { talk:.30, roar:.07, clap:0,   app:0,   horn:0,   drum:0,   wh:.02 },
  laugh:  { talk:.95, roar:.26, clap:0,   app:.35, horn:0,   drum:0,   wh:.25 },
  clap:   { talk:.35, roar:.30, clap:0,   app:1,   horn:.05, drum:.2,  wh:.35 },
  cheer:  { talk:.40, roar:1,   clap:0,   app:.8,  horn:.45, drum:.6,  wh:.9 },
  chant:  { talk:.30, roar:.35, clap:.55, app:0,   horn:.25, drum:1,   wh:.4 },
  sing:   { talk:.18, roar:.15, clap:.15, app:0,   horn:0,   drum:.35, wh:.05 },
  boo:    { talk:.55, roar:.55, clap:0,   app:0,   horn:.35, drum:.2,  wh:.9 },
  silence:{ talk:.03, roar:.015, clap:0,  app:0,   horn:0,   drum:0,   wh:0 },
  panic:  { talk:.15, roar:.35, clap:0,   app:0,   horn:.05, drum:0,   wh:.05 },
};
/** a sound that follows a wish and only touches the mixer when it matters */
class Bed { constructor(A, n, o) { this.h = A.loop(n, { vol:0, bus:'crowd', ...o }); this.v = 0; this.s = 0; } to(v, dt, up = 3.2, down = 1.7) { this.v = damp(this.v, v, v > this.v ? up : down, dt); if (Math.abs(this.v-this.s) > .01 || v === 0 && this.v < .004 && this.s) { this.s = this.v < .004 ? 0 : this.v; this.h.vol(this.s, .1); } } }
export class Mass {
  constructor(g, V, L) { this.g = g; this.A = g.sound; this.V = V; this.L = L; this.on = false; this.t = 0; g.on('panic', e => { if (this.on) this.fright(e); }); }
  start() {
    const A = this.A, low = this.g.R.preset === 'low', n = this.n = low ? 4 : 8, sing = low ? 3 : 5; this.on = true; this.mode = null; this.song = null; this.T0 = A.ctx.currentTime; this.S = [];
    for (let i = 0; i < n; i++) { const a = low ? i*Math.PI/2+Math.PI/8 : i*Math.PI/4; this.S.push({ sx:Math.sin(a), cz:Math.cos(a), d:0, b:new Bed(A, 'crowd_murmur_loop', { x:0, y:0, z:0, ref:11, roll:.8, echo:.12, clear:true, rate:.93+i*.137%.14 }) }); }
    const side = (nm, k) => Array.from({ length:k }, () => new Bed(A, nm, { x:0, y:0, z:0, ref:14, roll:.8, echo:.25, clear:true, sync:this.T0 })); this.app = side('crowd_applause_loop', 2); this.clap = side('crowd_clap_loop', 2); this.horn = new Bed(A, 'crowd_horns_loop', { x:0, y:0, z:0, ref:16, roll:.8, echo:.3, clear:true }); this.roar = new Bed(A, 'crowd_roar_loop', { x:0, y:0, z:0, ref:30, roll:.7, echo:.3, clear:true }); this.fear = side('crowd_panic_loop', 2); this.cho = Array.from({ length:sing }, () => null); this.dr = Array.from({ length:low ? 1 : 2 }, () => null); this.O = [0,1,2,3,4,5,6,7].slice(0, n);
  }
  stop() { if (!this.on) return; this.on = false; for (const q of [...this.S.map(s => s.b), ...this.app, ...this.clap, this.horn, this.roar, ...this.fear, ...this.cho, ...(this.lead || []), ...this.dr.map(d => d?.b)]) q?.h.stop(.8); this.S.length = 0; this.cho.length = this.dr.length = 0; this.lead = null; this.pa(null); }
  update(dt) {
    const g = this.g, H = g.crowd?.hear, A = this.A; if (!H) { this.stop(); return; } if (!this.on) this.start(); if (!(dt > 0)) return; const P = A.space, n = this.n, S = this.S, now = A.ctx.currentTime, m = MIX[H.mode] ? H.mode : 'talk', M = MIX[m], all = H.all; if (H.t0 !== undefined) this.T0 = now-(g.time-H.t0);
    if (m !== this.mode) { this.turn(m, this.mode); this.mode = m; }
    // sectors: where people are, that is where it comes from
    let best = 0; for (let i = 0; i < n; i++) { const s = S[i], d = n === 8 ? H.dir[i] : 1-(1-H.dir[i*2])*(1-H.dir[i*2+1]); s.d = damp(s.d, d, 3, dt); const k = clamp((s.d-.03)*1.25); s.b.h.at(P.x+s.sx*11, P.y+.2, P.z+s.cz*11); s.b.h.cap = 900+9500*k*k; s.b.to(M.talk*Math.pow(k, .8)*(n === 8 ? .62 : .85)*(1+.25*H.near), dt); if (s.d > best) best = s.d; }
    this.O.sort((a, b) => S[b].d-S[a].d); const at = (h, k, r) => { const s = S[this.O[k%n]]; h.at(P.x+s.sx*r, P.y+1, P.z+s.cz*r); h.cap = 1500+9000*s.d; return s.d; };
    for (let k = 0; k < 2; k++) { const v = at(this.app[k].h, k*2+k, 14); this.app[k].to(M.app*v*1.1, dt, 4, 1.3); at(this.clap[k].h, k*2, 14); this.clap[k].to(M.clap*v*.9, dt, 2.5, 2); at(this.fear[k].h, k*2, 14); this.fear[k].to(m === 'panic' ? v*(.5+.7*H.heat) : 0, dt, 5, .8); } this.horn.to(M.horn*at(this.horn.h, 1, 18), dt, 2, 1); const big = at(this.roar.h, 0, 30-26*all); this.roar.h.cap = 700+7000*all*(.3+.7*M.roar); this.roar.to(M.roar*(.25+.75*big)*all*1.15+.05*all, dt, 3, .9);
    this.sing(H, m, dt); this.drums(M, m, dt); this.extras(M, m, dt, all, best); this.speech(dt);
  }
  /** the chant runs through the crowd: single voices close by, the rows behind a moment later, the whole street as a dull wall. It hangs on the first beat of the caller (t1), who stands at the lectern or has a megaphone */
  sing(H, m, dt) {
    const g = this.g, A = this.A, c = SING.test(m) ? H.chant : null, P = A.space, S = this.S, now = A.ctx.currentTime, t1 = H.t1 === undefined ? this.T0 : now-(g.time-H.t1); if (c !== this.song || c && Math.abs(t1-this.T1) > .5 && t1 > now) { for (const q of this.cho) q?.h.stop(.9); this.lead?.forEach(q => q.h.stop(.5)); this.lead = null; this.cho.fill(null); this.song = c; this.T1 = t1; if (c && A.idx[c]) this.begin(c, H, t1); } if (!c) return; const go = now >= this.T1-.05 ? 1 : 0;
    for (let k = 0; k < this.cho.length; k++) { const q = this.cho[k]; if (!q) continue; const s = S[this.O[q.far ? 0 : (k*2+(k > 1 ? 1 : 0))%this.n]], r = q.far ? 24 : 10+k*4; q.h.at(P.x+s.sx*r, P.y+.8, P.z+s.cz*r); q.h.cap = q.near ? 0 : 2200+9000*s.d; this.hit(q, go, (m === 'sing' ? .75 : 1)*(q.near ? clamp(H.near*1.6) : q.far ? .35+.65*H.all : s.d)*q.g, dt); }
    for (const q of this.lead || []) this.hit(q, go, q.g, dt);
  }
  /** silent until the first beat, then there at once */
  hit(q, go, v, dt) { if (go && !q.go) { q.go = 1; q.v = q.s = v; q.h.vol(v, .012); } else q.to(go*v, dt, 2.6, 1.6); }
  begin(c, H, t1) {
    const A = this.A, I = A.idx, n = this.cho.length, bed = (f, late, g, o) => { A.get(f); const b = new Bed(A, f, { x:0, y:0, z:0, ref:13, roll:.8, echo:.35, clear:true, sync:t1+late, fade:.01, ...o }); b.g = g; return b; }; let k = 0; if (I[c+'_near']) { const b = this.cho[k++] = bed(c+'_near', .01, 1, { echo:.15 }); b.near = true; } if (I[c+'_far'] && n > 2) { const b = this.cho[n-1] = bed(c+'_far', .14, 1, { ref:30, echo:.2 }); b.far = true; } for (let j = 0; k < n; k++, j++) if (!this.cho[k]) this.cho[k] = bed(c, .02+j*.05+R()*.02, 1-j*.14);
    const L = H.lead, f = I[c+'_lead'] ? c+'_lead' : I[c+'_call'] ? c+'_call' : null; if (!L || !f) return; A.get(f); this.lead = L.pa && this.g.event?.pa ? this.towers().map(x => { const b = new Bed(A, f, { x:x.t.x, y:x.t.y, z:x.t.z, ref:x.t === x.st ? 26 : 16, roll:1, echo:.4, clear:true, sync:t1+x.late, fade:.01, cone:x.t }); b.g = 1; return b; }) : [Object.assign(new Bed(A, f, { x:L.x, y:(L.y ?? A.space.y)+1.7, z:L.z, ref:7, roll:1.1, echo:.35, sync:t1, fade:.01 }), { g:1 })];
  }
  /** rings of drummers have a place of their own */
  drums(M, m, dt) {
    const g = this.g, L = g.crowd.bands || [], P = this.A.space; if ((this.bt = (this.bt || 0)-dt) <= 0) { this.bt = .8; const U = [...L].map((b, i) => [(b.x-P.x)**2+(b.z-P.z)**2, b, i]).sort((a, b) => a[0]-b[0]); for (let k = 0; k < this.dr.length; k++) { const w = U[k]?.[0] < 95*95 ? U[k] : null, d = this.dr[k]; if (d && d.p === w?.[1]) continue; if (w && this.dr.some(q => q?.p === w[1])) continue; d?.b.h.stop(.6); this.dr[k] = w ? { p:w[1], b:new Bed(this.A, 'drums_protest_'+(w[2]%3+1), { x:w[1].x, y:w[1].y+1, z:w[1].z, ref:6, roll:1.3, echo:.3, sync:this.T0 }) } : null; } }
    for (const d of this.dr) if (d) { d.b.h.at(d.p.x, (d.p.y ?? 0)+1, d.p.z); d.b.to(M.drum, dt, 2.4, 2); }
  }
  /** single voices of the many: whistles, horns, somebody with a megaphone */
  extras(M, m, dt, all, best) {
    const A = this.A, P = A.space, g = this.g; if (R() < dt*M.wh*clamp(all*1.4)) { const s = this.S[this.O[R()*R()*this.n|0]], r = 8+R()*30, x = P.x+s.sx*r+(R()-.5)*r*.6, z = P.z+s.cz*r+(R()-.5)*r*.6; A.event(R() < .62 ? 'crowd.whistle' : 'crowd.airhorn', { x, y:P.y+.5, z, vol:.5+.5*best }); }
    if (/listen|silence|panic/.test(m) || (this.mt = (this.mt ?? 6)-dt) > 0) return; this.mt = 9+R()*12; const d = this.dr[0]; if (!d || P.dist(d.p.x, P.y, d.p.z) > 32) return; const p = d.p.lead ||= { x:d.p.x, y:d.p.y ?? P.y, z:d.p.z, sex:R() < .6 ? 'm' : 'f', id:7000+(d.p.x|0), temper:.7, height:1.9 }; p.d2 = P.dist(p.x, P.y, p.z)**2; const era = g.rally?.R?.era, q = this.L.pick(['megaphone','chant_call'], p, { era, camp:g.rally?.R?.camp, mood:.8 }, this.V); if (q && this.V.take(q[0], p, true)) this.V.say(p, this.L.words(q, p, 'm'), { id:q[0], shout:true, fx:'mega' }); else if (R() < .3) A.event('megaphone.squeal', { x:p.x, y:p.y+1.5, z:p.z, vol:.5 });
  }
  /** the mood changes: that starts in one corner and runs through the street */
  turn(m, was) {
    if (!was) return; const A = this.A, P = A.space, wave = (n, k, v, r0 = .12) => { for (let i = 0; i < k; i++) { const s = this.S[this.O[i%this.n]], r = 12+i*16+R()*10; if (s.d < .06) continue; A.event(n, { x:P.x+s.sx*Math.min(r, 34), y:P.y+1, z:P.z+s.cz*Math.min(r, 34), vol:v*s.d*(1-i*.12), delay:r0+R()*.35+r/AIR+i*.13, rate:.94+R()*.12 }); } };
    if (m === 'cheer') { wave('crowd.cheer', 4, 1); } else if (m === 'boo') wave('crowd.boo', 4, 1); else if (m === 'clap') wave('crowd.cheer', 1, .5, .3); else if (m === 'laugh') wave('crowd.laugh', 3, 1); else if (m === 'panic') wave('crowd.gasp', 2, 1, .05);
  }
  fright(e) { const g = this.g, A = this.A, k = clamp((e.n || 1)/12, .3, 1); for (let i = 0; i < 1+k*2; i++) A.event('voice.scream', { x:e.x+(R()-.5)*6, y:A.space.y, z:e.z+(R()-.5)*6, sex:R() < .6 ? 'f' : 'm', id:R()*99|0, delay:i*.25+R()*.2, k }); }
  // ------------------------------------------------------------------ loudspeakers
  /** somebody speaks on the stage; q = {id, text, sex, length} */
  say(q) { this.want = q; this.wt = 0; }
  speech() {
    const g = this.g, q = this.want; if (!q) { if (this.play && !g.event?.speech && this.play.end < this.A.ctx.currentTime) this.pa(null); return; } this.want = null; const V = this.V, p = { id:q.sex === 'f' ? 4001 : 4002, sex:q.sex, d2:0, temper:.3 }, t = V.take(q.id, p, true), pres = g.rally?.presence ?? 1; if (pres < .04) return;
    if (t) { V.reel(t[0]).cut(t[1], t[2]).then(b => { if (b && g.event) this.pa({ buf:b.buf, off:b.off, len:b.len }, 1); }); return; } if (pres > .35 && lang() && V.computer(p, q.text, { flat:true, vol:.35+.65*pres, rate:.92 }, 0, q.length)) return;
    // no voice at all: one hears that somebody speaks, but not what
    const n = `mumble_${q.sex === 'f' ? 'f' : 'm'}_${1+(R()*4|0)}`; this.A.get(n).then(b => { if (b && g.event) this.pa({ buf:b, off:0, len:Math.min(b.duration, q.length), next:q.length }, (this.A.idx[n]?.gain ?? .3)*2.2, q); });
  }
  /** the loudspeakers that are loudest here (they point down the street, behind them it is quiet); late = seconds after the first of them */
  towers() {
    const E = this.g.event, P = this.A.space, st = E.pa[E.pa.length-1], T = E.pa.map(t => { const d = P.dist(t.x, t.y, t.z), a = ((P.x-t.x)*t.dirx+(P.z-t.z)*t.dirz)/Math.max(d, 1), ref = t === st ? 26 : 16; return { t, st, d, w:ref/Math.max(ref, d)*(a > .42 ? 1 : a < -.64 ? .3 : .3+.7*(a+.64)/1.06), late:(Math.hypot(t.x-st.x, t.z-st.z)+d)/AIR }; }).sort((a, b) => b.w-a.w).slice(0, this.g.R.preset === 'low' ? 2 : 4), t0 = Math.min(...T.map(x => x.late)); for (const x of T) x.late -= t0; return T;
  }
  /** one line through the nearest towers. Each tower waits until the sound of the stage has come by, so near the stage everything is one voice and further back it trails off */
  pa(o, gain = 1, q) {
    const A = this.A, c = A.ctx; if (this.play) { for (const s of this.play.L) { try { s.g.gain.setTargetAtTime(0, c.currentTime, .06); s.stop(c.currentTime+.3); } catch {} } this.play = null; } if (!o) return; const E = this.g.event; if (!E?.pa?.length) return; const T = this.towers(), L = [], n0 = c.currentTime+.04; let k = 0, end = 0;
    const once = (buf, off, len, t1, x) => { const s = c.createBufferSource(), g = c.createGain(), hp = c.createBiquadFilter(); s.buffer = buf; s.connect(hp); hp.type = 'highpass'; hp.frequency.value = 170; hp.connect(g); s.g = g; s.hp = hp; g.gain.value = gain; A.chain(s, g, { x:x.t.x, y:x.t.y, z:x.t.z, ref:x.t === x.st ? 26 : 16, roll:1, bus:'crowd', echo:.4, move:true, clear:true, cone:x.t }); s.start(t1, off, len+.05); s.onended = () => { try { hp.disconnect(); } catch {} A.cut(s); }; L.push(s); end = Math.max(end, t1+len); };
    for (const x of T) { let t = 0; do { once(o.buf, o.off, o.len, n0+x.late+t, x); t += o.len+.1; } while (o.next && t < o.next-.5 && ++k < 12); } this.play = { L, end };
  }
}
