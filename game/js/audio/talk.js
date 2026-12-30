// The director of small talk. Most people say nothing while one walks past them; now and then, by chance, a talk is heard, then the street has only its noises again; when something happens somebody may say what he thinks of it.
import { clamp, dist2, hash } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { KINDS } from './lines.js';
import { Brain, IDLE } from '../life/brain.js';
/** the owner, 30 Dec 2026: "not everybody has to talk when I walk past him, it has to be random, as in GTA 6". Share of people and of companies whose words are heard at all (drawn anew every minute or two), share of remarks when something happens */
<<<<<<< HEAD
/** what a type of the street says first (life/types.js, data/dialogue/types.js) */
export const TYPED = { greet:['ty_hi'], near:['ty_you'], bump:['ty_bump'], film:['ty_film'], praise:['ty_nice'], flirt:['ty_nice'] };
const TELL = { one:.22, company:.34, react:.5 }, IDLE_ = /^(table|bar|wait|rain|weather|mutter)$/;
=======
const TELL = { one:.22, company:.45, react:.5 }, FULL = .3 /* share of the last minute with words close by, above it nothing new begins by itself */, IDLE_ = /^(table|bar|wait|rain|weather|mutter)$/;
>>>>>>> origin/work/join
const R = Math.random, HEAR = 13, LOST = 19, TWO = /scooter|motor|bike|bicycle/, any = s => { const L = s.split(' '); return L[R()*L.length|0]; };
/** what one hears together with a gesture, and how often */
const WITH = { laugh:['laugh', .8], laugh_hard:['laugh', 1], laugh_low:['laugh', .45], yawn:['yawn', 1], stretch:['yawn', .4], whistle:['whistle', .8], hands_mouth:['gasp oy', .8], scared:['gasp scream', .5], facepalm:['oy sigh tss', .7], cover_nose:['tss', .4] };
/** what the people around let out when something happens, before anybody finds words */
const AROUND = { crash:['oy gasp yo wow', .5], hurt:['gasp oy gasp scream', .6], gun:['scream gasp', .8], bump:['tss oy', .2], horn:['tss sigh', .2] };
/** kinds of lines a driver may use for a moment, by vehicle */
/** a sound instead of words, when no line fits this moment or all of them have just been heard */
const HUFF = { near:'gasp oy tss', bump:'tss oy', hitme:'oy gasp', horn:'tss sigh', crash:'oy wow', hurt:'gasp oy', greet:'mhm aha yo', police:'tss' };
const ATME = /^(near|bump|hitme|greet)$/, DRIVER = c => /taxi/.test(c.type) ? ['taxi'] : /bus/.test(c.type) ? ['bus_driver'] : /sherut/.test(c.type) ? ['sherut'] : /truck/.test(c.type) ? ['truck'] : TWO.test(c.type) ? ['scooter'] : /van/.test(c.type) ? ['delivery'] : [];
/** somebody behind a wheel: looks like a person to the bubbles and to the voices */
class Driver { constructor(c, g) { this.c = c; this.g = g; this.id = c.id+5000; this.sex = c.drv?.av?.sex || (hash(c.id, 3) < .68 ? 'm' : 'f'); this.temper = c.mood ?? .5; this.mood = .7; this.height = /bus|truck/.test(c.type) ? 2.2 : 1.25; this.role = /taxi/.test(c.type) ? 'taxi' : 'neutral'; this.say = 0; } get x() { return this.c.x; } get y() { return this.c.y; } get z() { return this.c.z; } get gone() { return this.c.gone; } get d2() { const p = this.g.player.pos; return dist2(this.c.x, this.c.z, p.x, p.z); } }
/** the hero. He never says anything by himself (the owner, 30 Dec 2026): he opens his mouth only when the player makes him, and in the scenes of a mission */
class Me { constructor(g) { this.g = g; this.id = 0; this.sex = 'm'; this.temper = .5; this.mood = .4; this.height = 1.8; this.d2 = 0; this.say = 0; this.role = 'hero'; } get x() { const c = this.g.player.car; return c ? c.x : this.g.player.pos.x; } get y() { const c = this.g.player.car; return c ? c.y-.3 : this.g.player.pos.y; } get z() { const c = this.g.player.car; return c ? c.z : this.g.player.pos.z; } }
export class Talk {
  constructor(g, V, L) {
    this.g = g; this.V = V; this.L = L; L.mind = new Brain(g, L); this.S = []; this.t = 0; this.cool = {}; this.wait = []; this.me = new Me(g); this.quiet = 0; this.rest = 0; const on = (e, f) => g.on(e, f);
    on('bump', p => this.react('bump', p.x, p.z, 3, .2, null, p)); on('horn', c => { this.react('horn', c.x, c.z, 15, .5); if (c === g.player.car) this.hooted(c); });
    on('crash', (c, e) => { if (e.dv < 1.6) return; const me = g.player.car, o = e.o?.parent?.()?.userData?.car; if (me && (c === me || o === me)) { const q = c === me ? o : c; if (q && q !== me && (q.ai || q.drv)) this.shout(q, e.dv > 4.5 ? ['crash_big','crash_small'] : ['crash_small'], .7); } this.react('crash', e.x, e.z, 24, .9); });
    on('smash', (k, x, z) => this.react('crash', x, z, 15, .8)); on('harm', e => { if (!e?.p) return; const p = e.p; if (p.sex) g.sound.event(e.dead || e.d > 45 ? 'voice.scream' : 'voice.pain', { x:p.x, y:(p.y ?? 0)+1.5, z:p.z, sex:p.sex, id:p.id, k:clamp((e.d || 10)/50, .4, 1) }); this.react('hurt', p.x, p.z, 20, 1.2, p); if (R() < .35) g.sound.event('voice.gasp', { x:p.x, y:(p.y ?? 0)+1.5, z:p.z, delay:.25 }); });
    on('crime', e => { if (/gun|shot|shoot/.test(e?.kind || '')) this.react('gun', e.x, e.z, 26, .6); });
  }
  get T() { return this.g.people.time; }
  /** what the choice of a line has to know; to = who is meant */
  ctx(p, to) { const g = this.g, z = g.landmarks.zone?.(p.x, (p.y ?? 0)+1, p.z); return { night:g.sky.isNight, era:g.rally?.on ? g.rally.R?.era : undefined, camp:p.camp ?? (g.rally?.on ? g.rally.R?.camp : undefined), place:g.rally?.on && p.state === 'crowd' ? 'rally' : z?.sound, you:'m', mood:p.mood, to }; }
  /** is he, or are they, one of the few who are heard */
  tells(o, share = TELL.one) { const T = this.T; if (!(o.tellT > T)) { o.tellT = T+45+R()*90; o.tell = R() < share; } return o.tell; }
  company(C) { return this.tells(C, TELL.company); }
  /** after somebody was heard near the player nobody begins for a while: from a to a+2b seconds, mostly short */
  calm(a = 12, b = 42) { this.rest = Math.max(this.rest, this.T+a+R()*R()*b*2); }
  /** a street is mostly quiet: how much of the last minute somebody was heard within about ten metres (0 to 1); street scenes ask for it too (life/director.js) */
  listen(dt) { let on = 0; for (const b of this.g.bubbles?.l || []) if ((b.d ?? 99) < 14 && !b.p.mission) { on = 1; break; } this.air = (this.air || 0)+(on-(this.air || 0))*Math.min(1, dt/45); if (this.air > FULL) this.rest = Math.max(this.rest, this.T+2+R()*4); }
  ok(p) { return p && !p.gone && p.alive !== false && !p.rag && !/flee|down|fight|up/.test(p.state) && !(p.busy > this.T); }
  /** one spoken line of a person; q = [id, he, en, options], to = who is meant (null = nobody), o = see present.word; returns its length in seconds, 0 = there was nobody to say it to */
  line(p, q, you, to, o) {
    const text = this.L.words(q, p, you), s = o?.s || this.V.length(text, q[0], p, you), ms = Math.max(1300, s*1000+500), shout = q[3]?.shout || p.mood > .85, G = this.g.present, M = p.scene?.m, say = () => { if (p === this.me || p.d2 < 81) { this.nowP = p; this.nowE = this.T+s; } if (p.speak) p.speak(text, ms, { id:q[0], shout, secs:s, you, me:!!to && G?.who(to) === this.me }); else { p.say = this.T+s+1; if (p !== this.me) this.g.bubbles?.say(p, text, ms); this.V.say(p, text, { id:q[0], shout, secs:s, you }); } if (p === this.me) this.under(p, text, ms); };
    if (to === undefined && M?.length > 1) to = M[(M.indexOf(p)+1)%M.length]; if (to && G) return G.word(p, to, s, say, shout && !o?.loud ? { ...o, loud:'loud' } : o); say(); return s; // life/present.js: is he near enough, face to face, in time?
  }
  /** one voice at a time near the player: until when somebody speaks there who is none of L; 0 = nobody. Talks wait for him, idle remarks are left out */
  other(L) { return this.nowE > this.T && !L.includes(this.nowP) ? this.nowE : 0; }
  /** what the player says: text at the bottom of the screen, unless something more important stands there; everybody else has a bubble */
  under(p, text, ms) { const H = this.g.hud, d = Math.sqrt(p.d2 ?? 0); if (!H || d > 7.5 || H.sub?.classList.contains('on') && !(this.subT > performance.now())) return; this.subT = performance.now()+ms; H.subtitle('', text, ms); }
  /** short remark of a passer-by, asked for by people.js; true if it is settled: a line, a sound, or nothing because nothing fits this moment */
<<<<<<< HEAD
  bark(p, kind) { if (IDLE_.test(kind) && (this.T < this.rest || !this.tells(p))) return true; if (/^(near|bump|horn|crash)$/.test(kind) && R() > TELL.react) { if (R() < .5) this.breath(p, any(HUFF[kind] || 'tss'), 0, .8); return true; } const K = [...(p.ty && TYPED[kind] || []), ...(KINDS[kind] || [kind]), 'b_'+kind]; if (this.held(p, kind)) return true; const q = this.L.pick(K, p, this.ctx(p, ATME.test(kind) ? this.me : null), this.V); if (!q) { if (!this.L.full) return false; if (R() < .5) this.breath(p, any(HUFF[kind] || 'mhm sigh tss'), 0, .8); return true; } this.cool['b_'+kind] = this.T; this.last = this.T; this.line(p, q, 'm', ATME.test(kind) ? this.me : null, ATME.test(kind) ? { loose:true, loud:/greet/.test(kind) ? 'normal' : 'loud' } : null); return true; }
=======
  bark(p, kind) { if (IDLE_.test(kind) && (this.T < this.rest || !this.tells(p))) return true; if (/^(near|bump|horn|crash)$/.test(kind) && R() > TELL.react) { if (R() < .5) this.breath(p, any(HUFF[kind] || 'tss'), 0, .8); return true; } const K = [...(KINDS[kind] || [kind]), 'b_'+kind]; if (this.held(p, kind) || p.d2 < 81 && !ATME.test(kind) && this.other([p])) return true; const q = this.L.pick(K, p, this.ctx(p, ATME.test(kind) ? this.me : null), this.V); if (!q) { if (!this.L.full) return false; if (R() < .5) this.breath(p, any(HUFF[kind] || 'mhm sigh tss'), 0, .8); return true; } this.cool['b_'+kind] = this.T; this.last = this.T; this.line(p, q, 'm', ATME.test(kind) ? this.me : null, ATME.test(kind) ? { loose:true, loud:/greet/.test(kind) ? 'normal' : 'loud', asked:kind !== 'greet' } : null); return true; }
>>>>>>> origin/work/join
  /** not everybody at once: the same remark only every second and a half; idle talk waits while a conversation runs near the player */
  held(p, kind) { const T = this.T; if (/^(table|bar|greet|wait|rain|weather|mutter)$/.test(kind)) { if (p.scene) return true; for (const S of this.S) if (S.d < HEAR) return true; } return T-(this.cool['b_'+kind] ?? -9) < 1.4 && p.d2 > 9; }
  // ------------------------------------------------------------------ something happens
  /** the nearest witness has an opinion */
  react(kind, x, z, r, delay = .6, not, one) { const T = this.T; if (T < (this.cool[kind] ?? -9)) return; this.cool[kind] = T+4; if (!one && R() > TELL.react+.2) { this.around(kind, x, z, r, not); return; } this.wait.push({ t:T+delay, kind, x, z, r, not, one, s:T }); this.around(kind, x, z, r, one || not); }
  around(kind, x, z, r, not) { const A = AROUND[kind]; if (!A) return; let n = 0; for (const p of this.g.people.near) { if (p === not || p.d2 > 190 || p.say > this.T || !this.ok(p) || dist2(p.x, p.z, x, z) > r*r*.5 || R() > A[1]) continue; this.breath(p, any(A[0]), .1+R()*.5); if (++n > 2) return; } }
  /** a sound without words in a moment; nobody makes one every second */
  breath(p, kind, delay = 0, vol = 1) { const T = this.T; if (T < (p.puff ?? -9)) return; p.puff = T+5; this.wait.push({ t:T+delay, f:() => this.V.noise(p, kind, vol) }); }
  gest(p, clip) { const q = WITH[clip]; if (q && p.d2 < 190 && R() < q[1]) this.breath(p, any(q[0]), .1+R()*.3); }
  /** somebody near coughs, yawns, whistles, has no patience left */
  body(T) {
    this.puffs = T+16+R()*34; let b = null, n = 0; for (const p of this.g.people.near) if (p.d2 < 81 && p.sex && this.ok(p) && !p.scene && !p.brain && p.say < T && R() < 1/++n) b = p; if (!b) return; const r = R(), late = this.g.sky.isNight || this.g.sky.hours < 8, k = /wait|stand|queue/.test(b.state) && r < .4 ? any('nu tss sigh') : late && r < .6 ? 'yawn' : r < .75 ? 'cough' : r < .85 ? 'sneeze' : r < .95 || b.group ? 'sigh' : 'whistle';
    if (k === 'yawn') b.gesture?.('yawn', { w:.9, fade:.3 }); this.breath(b, k, 0, .8);
  }
  witness(w) { if ((this.last ?? -9) > w.s-.1 && !w.one) return; let b = null, bd = w.r*w.r; if (w.one) b = this.ok(w.one) && w.one.say < this.T ? w.one : null; else for (const p of this.g.people.near) { if (p === w.not || !this.ok(p) || p.say > this.T+.4) continue; const d = dist2(p.x, p.z, w.x, w.z)+(p.d2 > 300 ? 400 : 0); if (d < bd) { bd = d; b = p; } } if (!b) return; for (const S of this.S) if (S.m.includes(b)) S.t = Math.max(S.t, this.T+3); b.mood = Math.min(1, (b.mood || 0)+(/crash|hurt|bump|near/.test(w.kind) ? .45 : .25)); if (b.lookAt) b.lookAt(w.x, (b.y ?? 0)+1.3, w.z, 2.5); b.bark ? b.bark(w.kind, 1) : this.bark(b, w.kind); }
  driver(c) { return c.voice ||= new Driver(c, this.g); }
  /** a driver leans out of the window */
  shout(c, kinds, delay = .4, chance = 1) { const p = this.driver(c), T = this.T; if (R() > chance*.6 || p.say > T || T < (this.cool.driver ?? -9)) return; this.cool.driver = T+7; this.wait.push({ t:T+delay, f:() => { if (c.gone || p.d2 > 30*30) return; const q = this.L.pick([...kinds], p, { ...this.ctx(p, this.me), role:DRIVER(c)[0], mood:.75 }, this.V); if (q) this.line(p, q, 'm'); } }); }
  hooted(c) { const v = c.v; if (!v) return; let b = null, bd = 17*17; for (const o of this.g.cars.active) { if (o === c || !o.ai) continue; const dx = o.x-c.x, dz = o.z-c.z, d = dx*dx+dz*dz; if (d < bd && dx*v.fx+dz*v.fz > 0) { bd = d; b = o; } } if (b) this.shout(b, [...DRIVER(b), 'horn'], .8, .6); }
  /** drivers who have to wait for the player, or brake because of him */
  drivers() {
    const g = this.g, P = g.player, me = P.car, T = this.T; for (const c of g.cars.active) { if (!c.ai || c === me || c.gone) continue; const x = me ? me.x : P.pos.x, z = me ? me.z : P.pos.z, dx = x-c.x, dz = z-c.z, d = Math.hypot(dx, dz); if (d > 15) { c.sp0 = undefined; continue; } const v = c.v, sp = Math.abs(v?.speed ?? c.speed ?? 0), ah = v ? (dx*v.fx+dz*v.fz)/Math.max(d, .1) : 0, drop = c.sp0 === undefined ? 0 : (c.sp0-sp)/.3; c.sp0 = sp; if (ah < .7) continue;
      if (me && me.v.speed > 3 && drop > 5.5 && d < 11) this.shout(c, ['cutoff', ...DRIVER(c)], .4, .8); else if (c.blocked > 3.5 && d < 10 && (c.hmT || 0) < T && (!c.link || g.graph.light(c.link) === 0)) { c.hmT = T+9+R()*8; this.shout(c, [me ? (c.link?.sig ? 'green' : 'blocked') : 'blocked', 'blocked'], .3, .85); } }
  }
  // ------------------------------------------------------------------ small talk
  update(dt) {
    if (!(dt > 0)) return; const g = this.g, T = this.T; for (let i = 0; i < this.wait.length; i++) { const w = this.wait[i]; if (w.t > T) continue; this.wait.splice(i--, 1); if (w.f) w.f(); else this.witness(w); }
    this.listen(dt); for (let i = this.S.length-1; i >= 0; i--) if (!this.step(this.S[i], T)) this.S.splice(i, 1); if ((this.t -= dt) > 0) return; this.t = .3; this.L.mind?.warm(KINDS); this.drivers(); if (T < this.quiet) return; if (T > (this.puffs ??= T+9)) this.body(T); if (T < this.rest) return;
    const P = g.player, sp = P.car ? P.car.v?.speed || 0 : 0, loud = g.crowd?.hear && /cheer|chant|boo|sing|panic/.test(g.crowd.hear.mode); if (sp > 3.5 || P.alive === false || loud && R() < .8) return; let n = 0; for (const S of this.S) if (S.d < HEAR) n++; const max = g.R.preset === 'low' ? 1 : 2; if (n >= max || n > 0 && R() < .85) return; this.begin(T);
  }
  begin(T) {
    const g = this.g, N = g.people.near, L = this.cand ||= []; L.length = 0; for (const p of N) if (p.d2 < HEAR*HEAR && this.ok(p) && p.say < T && !(p.talked > T) && !p.scene && !p.co && this.tells(p) && Math.abs((p.y ?? 0)-g.player.pos.y) < 2.5) L.push(p); if (!L.length) return; L.sort((a, b) => a.d2-b.d2);
    for (const p of L) { const M = p.group?.m?.filter(q => this.ok(q) && !q.scene && dist2(p.x, p.z, q.x, q.z) < 16); if (M?.length > 1) { if (this.chat(M, p, T)) return; } if (p.state === 'crowd' || p.state === 'watch' || p.state === 'stand') { const o = L.find(q => q !== p && q.state === p.state && dist2(p.x, p.z, q.x, q.z) < 2.9); if (o && this.chat([p, o], p, T)) return; } }
    // somebody who walks past has a word about the player: wet, hurt, out of breath, with a sign
    if (T > (this.seen || 0) && this.strange()) for (const p of L) { if (p.d2 > 20) break; if (p.home || p.brain || p.arms || p.state === 'crowd' || Math.sin(p.yaw)*(g.player.pos.x-p.x)+Math.cos(p.yaw)*(g.player.pos.z-p.z) < 0) continue; const l = this.L.pick(['to_you'], p, this.ctx(p, this.me), this.V); if (!l) { this.seen = T+2; break; } this.seen = T+110; p.talked = T+30; this.line(p, l, 'm', this.me, { loose:true }); this.S.push({ m:[p], L:[], i:0, t:T+3, d:Math.sqrt(p.d2) }); return; }
    for (const p of L) { if (p.state === 'crowd' || p.home || p.brain) continue; const a = p.arms; if (a && a !== 'phone_talk' && a !== 'phone_text') continue; const C = this.ctx(p), q = R() < .75 || a === 'phone_talk' ? this.L.call(p, C, this.V) : null; if (q) { const was = p.arms, S = { m:[p], L:q.lines.map((l, i) => [0, [`${q.id}.${i}`, l[0], l[1], {}]]), i:0, t:T+.2, d:0, phone:true, was, id:q.id }; if (was !== 'phone_talk') p.hold?.('phone_talk', 'upper'); this.open(S, T); return; } if (T > (this.mut || 0) && R() < .5) { this.mut = T+1.5; const l = this.L.pick(KINDS.mutter, p, C, this.V); if (l) { this.mut = T+9+R()*15; p.talked = T+30; this.line(p, l, 'm'); this.S.push({ m:[p], L:[], i:0, t:T+3, d:Math.sqrt(p.d2) }); return; } } }
  }
  /** is there anything about the player that a stranger would remark on? */
  strange() { const g = this.g, P = g.player, w = g.combat?.arms?.cur?.D; if (P.sit) return false; return P.health < 45 || g.minds?.me?.wet > g.minds?.M?.t || !!g.life?.held.get(P) || !!w && (w.gun || w.slot === 'melee') || Math.hypot(P.vx || 0, P.vz || 0) > 3.4 || !!P.car && TWO.test(P.car.type) || !!this.L.mind.X?.deeds(this.T); }
  open(S, T) { for (const p of S.m) { p.scene = S; p.talked = T+45; } this.S.push(S); if (this.g.crowd) this.g.crowd.chat = T+8; }
  /** a conversation: written ones first, else remarks and answers in turn */
  chat(M, p, T) {
    const C = this.ctx(p), k = this.L.talk(M, C, this.V); if (k) { this.open({ m:k.order, L:k.lines.map((l, i) => [l[0], [`${k.id}.${i}`, l[1], l[2], {}]]), i:0, t:T+.1, d:0, G:p.group, id:k.id }, T); return true; }
    const kinds = p.state === 'sit' && p.group?.tb ? [/^(bar|wine)$/.test(p.group.tb.kind) ? 'bar' : 'table', 'b_table'] : this.g.sky.rain > .3 ? ['rain', 'b_rain'] : ['mutter', 'b_wait'], n = 2+(R()*3|0), Q = []; let a = R()*M.length|0; for (let i = 0; i < n; i++) { const l = this.L.pick(kinds.flatMap(q => KINDS[q] || [q]).concat(kinds), M[a], C, this.V); if (!l) break; Q.push([a, l]); a = (a+1+(R()*(M.length-1)|0))%M.length; } if (!Q.length) return false; this.open({ m:M, L:Q, i:0, t:T+.1, d:0, G:p.group, loose:true }, T); return true;
  }
  /** plays the next line when it is time; false = the scene is over */
  step(S, T) {
    let d = 1e9; for (const p of S.m) { if (!this.ok(p) || S.m.length > 1 && dist2(p.x, p.z, S.m[0].x, S.m[0].z) > 30) return this.close(S); d = Math.min(d, p.d2); } S.d = Math.sqrt(d); if (S.d > LOST) return this.close(S); if (S.G) S.G.t = Math.max(S.G.t || 0, T+4); if (T < S.t) return true; if (S.i >= S.L.length) return this.close(S); const e = S.d < 9 && this.other(S.m); if (e) { S.t = e+.2; return true; }
    const [w, q] = S.L[S.i++], p = S.m[w] || S.m[0], o = S.m.length > 1 ? S.m[(S.m.indexOf(p)+1)%S.m.length] : null; if (p.say > T+2) { S.i--; S.t = T+.6; return true; } p.say = 0; const s = this.line(p, q, o ? o.sex : 'm'); if (o && s > 2.2 && R() < .3) this.breath(o, R() < .75 ? 'mhm' : 'aha', s*(.4+R()*.35), .6); S.t = T+s+(S.phone ? 1.1+R()*1.9 : S.loose ? .9+R()*1.6 : .25+R()*.45);
    if (p.state === 'chat') for (const m of S.m) { m.act?.(m === p ? ['talk_neutral_1','talk_neutral_2','talk_excited'][R()*3|0] : R() < .16 ? 'laugh' : 'listen', { fade:.35, mute:true }); } else if (p.state === 'sit') p.hold?.(['talk_neutral_1','talk_neutral_2','talk_excited'][R()*3|0], 'arms'); if (o) { p.lookAt?.(o.x, (o.y ?? 0)+(o.state === 'sit' ? 1.28 : 1.6), o.z, s+1); for (const m of S.m) if (m !== p) m.lookAt?.(p.x, (p.y ?? 0)+(p.state === 'sit' ? 1.28 : 1.6), p.z, s+1.2); } return true;
  }
  /** friends go on with the next thing after a moment; whoever has talked on the phone is quiet for a while */
  close(S) { const w = this.T+(S.phone ? 45 : S.loose ? 9+R()*9 : 2.5+R()*5); for (const p of S.m) if (p.scene === S) { p.scene = null; p.talked = w; if (S.phone && !p.gone && p.arms === 'phone_talk' && S.was !== 'phone_talk') { p.hold?.(null); p.arms = null; } } if (S.G) S.G.t = this.T+1; if (S.d < LOST+6) this.calm(); return false; }
  clear() { for (const S of this.S) this.close(S); this.S.length = 0; this.wait.length = 0; }
}
