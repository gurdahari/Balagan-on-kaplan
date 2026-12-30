// The director of small talk: near the player somebody is always in the middle of something, and when something happens somebody says what he thinks of it.
import { clamp, dist2, hash } from '../core/util.js';
import { lang } from '../core/i18n.js';
import { KINDS } from './lines.js';
const R = Math.random, HEAR = 13, LOST = 19, TWO = /scooter|motor|bike|bicycle/;
/** what people at a rally talk about, by part of the evening */
const RALLY = { arrive:['p_arrive','p_friends','p_organise'], stage:['p_chat','p_friends','p_film','p_first','p_veteran','p_quarrel','p_lost','p_flags'], march:['p_ayalon','p_chat','p_friends'], sit:['p_ayalon','p_fire','p_chat','p_friends'], clear:['p_police','p_ayalon'], home:['p_home'], after:['p_home','p_cleaner'] };
/** kinds of lines a driver may use for a moment, by vehicle */
const DRIVER = c => /taxi/.test(c.type) ? ['taxi'] : /bus/.test(c.type) ? ['bus_driver'] : /sherut/.test(c.type) ? ['sherut'] : /truck/.test(c.type) ? ['truck'] : TWO.test(c.type) ? ['scooter'] : /van/.test(c.type) ? ['delivery'] : [];
/** somebody behind a wheel: looks like a person to the bubbles and to the voices */
class Driver { constructor(c, g) { this.c = c; this.g = g; this.id = c.id+5000; this.sex = c.drv?.av?.sex || (hash(c.id, 3) < .68 ? 'm' : 'f'); this.temper = c.mood ?? .5; this.mood = .7; this.height = /bus|truck/.test(c.type) ? 2.2 : 1.25; this.role = /taxi/.test(c.type) ? 'taxi' : 'neutral'; this.say = 0; } get x() { return this.c.x; } get y() { return this.c.y; } get z() { return this.c.z; } get gone() { return this.c.gone; } get d2() { const p = this.g.player.pos; return dist2(this.c.x, this.c.z, p.x, p.z); } }
/** the hero, for remarks to himself and answers through the window */
class Me { constructor(g) { this.g = g; this.id = 0; this.sex = 'm'; this.temper = .5; this.mood = .4; this.height = 1.8; this.d2 = 0; this.say = 0; this.role = 'hero'; } get x() { const c = this.g.player.car; return c ? c.x : this.g.player.pos.x; } get y() { const c = this.g.player.car; return c ? c.y-.3 : this.g.player.pos.y; } get z() { const c = this.g.player.car; return c ? c.z : this.g.player.pos.z; } }
export class Talk {
  constructor(g, V, L) {
    this.g = g; this.A = g.sound; this.V = V; this.L = L; this.S = []; this.t = 0; this.cool = {}; this.wait = []; this.me = new Me(g); this.quiet = 0; const on = (e, f) => g.on(e, f);
    on('bump', p => this.react('bump', p.x, p.z, 3, .2, null, p)); on('horn', c => { this.react('horn', c.x, c.z, 15, .5); if (c === g.player.car) this.hooted(c); });
    on('crash', (c, e) => { if (e.dv < 1.6) return; const me = g.player.car, o = e.o?.parent?.()?.userData?.car; if (me && (c === me || o === me)) { const q = c === me ? o : c; if (q && q !== me && (q.ai || q.drv)) this.shout(q, e.dv > 4.5 ? ['crash_big','crash_small'] : ['crash_small'], .7); this.remark('h_crash', 1.6, e.dv > 4.5 ? .6 : .2); } this.react('crash', e.x, e.z, 24, .9); });
    on('smash', (k, x, z) => this.react('crash', x, z, 15, .8)); on('harm', e => { if (!e?.p) return; const p = e.p; if (p.sex) g.sound.event(e.dead || e.d > 45 ? 'voice.scream' : 'voice.pain', { x:p.x, y:(p.y ?? 0)+1.5, z:p.z, sex:p.sex, id:p.id, k:clamp((e.d || 10)/50, .4, 1) }); this.react('hurt', p.x, p.z, 20, 1.2, p); if (R() < .35) g.sound.event('voice.gasp', { x:p.x, y:(p.y ?? 0)+1.5, z:p.z, delay:.25 }); });
    on('orders', e => this.orders(e)); on('jet', e => { if (e.on && R() < .02) this.react('water', e.x, e.z, 22, .5); }); on('fire', e => { if (e.on && R() < .01) this.react('fire', e.x, e.z, 12, .5); });
    on('crime', e => { if (/gun|shot|shoot/.test(e?.kind || '')) this.react('gun', e.x, e.z, 26, .6); }); on('carjack', c => { this.remark('h_steal', 3, .5); }); on('hurt', d => { if (d > 12) this.remark('h_hurt', .9, .35); });
  }
  get T() { return this.g.people.time; }
  /** the kinds of the moment, in a new order every time */
  rally() { const g = this.g, K = g.event?.speech && R() < .5 ? ['p_speech'] : RALLY[g.rally.phase] || RALLY.stage, k = R()*K.length|0; return [...K.slice(k), ...K.slice(0, k), 'p_chat']; }
  /** the police speak through a loudspeaker; the people have an answer */
  orders(e) { const g = this.g, P = this.A.space, d = P.dist(e.x, e.y, e.z); if (d > 130) return; const p = { x:e.x, y:e.y-1.7, z:e.z, sex:'m', id:6100+(String(e.k).length*7+(e.x/40|0))%5, d2:d*d, temper:.35 }; if (R() < .4) this.A.event('megaphone.squeal', { x:e.x, y:e.y, z:e.z, vol:.6 }); this.V.say(p, e.text, { id:this.L.id(e.text), fx:'mega', secs:1.2+e.text.length*.07 }); this.react('orders', P.x, P.z, 14, 2.2+e.text.length*.05); }
  ctx(p) { const g = this.g, z = g.landmarks.zone?.(p.x, (p.y ?? 0)+1, p.z); return { night:g.sky.isNight, era:g.rally?.on ? g.rally.R?.era : undefined, camp:p.camp ?? (g.rally?.on ? g.rally.R?.camp : undefined), place:g.rally?.on && p.state === 'crowd' ? 'rally' : z?.sound, you:'m', mood:p.mood }; }
  ok(p) { return p && !p.gone && p.alive !== false && !p.rag && !/flee|down|fight|up/.test(p.state) && !(p.busy > this.T); }
  /** one spoken line of a person; q = [id, he, en, options]; returns its length in seconds */
  line(p, q, you) {
    const text = this.L.words(q, p, you), s = this.V.length(text, q[0], p, you), ms = Math.max(1300, s*1000+500), shout = q[3]?.shout || p.mood > .85; if (p.speak) p.speak(text, ms, { id:q[0], shout, secs:s, you }); else { p.say = this.T+s+1; this.g.bubbles?.say(p, text, ms); this.V.say(p, text, { id:q[0], shout, secs:s, you }); } this.under(p, text, ms); return s;
  }
  /** text at the bottom of the screen for voices close by, unless something more important stands there */
  under(p, text, ms) { const H = this.g.hud, d = Math.sqrt(p.d2 ?? 0); if (!H || d > 7.5 || H.sub?.classList.contains('on') && !(this.subT > performance.now())) return; this.subT = performance.now()+ms; H.subtitle('', text, ms); }
  /** short remark of a passer-by, asked for by people.js; true if a line was found */
  bark(p, kind) { const K = [...(KINDS[kind] || [kind]), 'b_'+kind]; if (this.held(p, kind)) return true; const q = this.L.pick(K, p, this.ctx(p), this.V); if (!q) return false; this.cool['b_'+kind] = this.T; this.last = this.T; this.line(p, q, 'm'); return true; }
  /** not everybody at once: the same remark only every second and a half; idle talk waits while a conversation runs near the player */
  held(p, kind) { const T = this.T; if (/^(table|bar|greet|wait|rain|weather|mutter)$/.test(kind)) { if (p.scene) return true; for (const S of this.S) if (S.d < HEAR) return true; } return T-(this.cool['b_'+kind] ?? -9) < 1.4 && p.d2 > 9; }
  // ------------------------------------------------------------------ something happens
  /** the nearest witness has an opinion */
  react(kind, x, z, r, delay = .6, not, one) { const T = this.T; if (T < (this.cool[kind] ?? -9)) return; this.cool[kind] = T+2.2; this.wait.push({ t:T+delay, kind, x, z, r, not, one, s:T }); }
  witness(w) { if ((this.last ?? -9) > w.s-.1 && !w.one) return; let b = null, bd = w.r*w.r; if (w.one) b = this.ok(w.one) && w.one.say < this.T ? w.one : null; else for (const p of this.g.people.near) { if (p === w.not || !this.ok(p) || p.say > this.T+.4) continue; const d = dist2(p.x, p.z, w.x, w.z)+(p.d2 > 300 ? 400 : 0); if (d < bd) { bd = d; b = p; } } if (!b) return; for (const S of this.S) if (S.m.includes(b)) S.t = Math.max(S.t, this.T+3); b.mood = Math.min(1, (b.mood || 0)+(/crash|hurt|bump|near/.test(w.kind) ? .45 : .25)); if (b.lookAt) b.lookAt(w.x, (b.y ?? 0)+1.3, w.z, 2.5); b.bark ? b.bark(w.kind, 1) : this.bark(b, w.kind); }
  driver(c) { return c.voice ||= new Driver(c, this.g); }
  /** a driver leans out of the window */
  shout(c, kinds, delay = .4, chance = 1) { const p = this.driver(c), T = this.T; if (R() > chance || p.say > T || T < (this.cool.driver ?? -9)) return; this.cool.driver = T+3; this.wait.push({ t:T+delay, f:() => { if (c.gone || p.d2 > 30*30) return; const q = this.L.pick([...kinds], p, { ...this.ctx(p), role:DRIVER(c)[0], mood:.75 }, this.V); if (!q) return; const s = this.line(p, q, 'm'); const re = this.L.answer(this.L.kind); if (re && R() < .4) this.wait.push({ t:this.T+s+.5, f:() => this.say(this.L.pick([re], this.me, this.ctx(p), this.V), p.sex) }); } }); }
  say(q, you) { if (q && this.me.say < this.T) this.line(this.me, q, you); }
  /** the hero talks to himself now and then */
  remark(kind, delay, chance) { const T = this.T; if (!this.L.L[kind] || T < (this.cool.me ?? -9) || R() > chance) return; this.cool.me = T+16; this.wait.push({ t:T+delay, f:() => { if (this.g.player.alive !== false) this.say(this.L.pick([kind], this.me, this.ctx(this.me), this.V)); } }); }
  hooted(c) { const v = c.v; if (!v) return; let b = null, bd = 17*17; for (const o of this.g.cars.active) { if (o === c || !o.ai) continue; const dx = o.x-c.x, dz = o.z-c.z, d = dx*dx+dz*dz; if (d < bd && dx*v.fx+dz*v.fz > 0) { bd = d; b = o; } } if (b) this.shout(b, [...DRIVER(b), 'horn'], .8, .6); }
  /** drivers who have to wait for the player, or brake because of him */
  drivers() {
    const g = this.g, P = g.player, me = P.car, T = this.T; for (const c of g.cars.active) { if (!c.ai || c === me || c.gone) continue; const x = me ? me.x : P.pos.x, z = me ? me.z : P.pos.z, dx = x-c.x, dz = z-c.z, d = Math.hypot(dx, dz); if (d > 15) { c.sp0 = undefined; continue; } const v = c.v, sp = Math.abs(v?.speed ?? c.speed ?? 0), ah = v ? (dx*v.fx+dz*v.fz)/Math.max(d, .1) : 0, drop = c.sp0 === undefined ? 0 : (c.sp0-sp)/.3; c.sp0 = sp; if (ah < .7) continue;
      if (me && me.v.speed > 3 && drop > 5.5 && d < 11) this.shout(c, ['cutoff', ...DRIVER(c)], .4, .8); else if (c.blocked > 3.5 && d < 10 && (c.hmT || 0) < T && (!c.link || g.graph.light(c.link) === 0)) { c.hmT = T+9+R()*8; this.shout(c, [me ? (c.link?.sig ? 'green' : 'blocked') : 'blocked', 'blocked'], .3, .85); } }
  }
  // ------------------------------------------------------------------ small talk
  update(dt) {
    if (!(dt > 0)) return; const g = this.g, T = this.T; for (let i = 0; i < this.wait.length; i++) { const w = this.wait[i]; if (w.t > T) continue; this.wait.splice(i--, 1); if (w.f) w.f(); else this.witness(w); }
    for (let i = this.S.length-1; i >= 0; i--) if (!this.step(this.S[i], T)) this.S.splice(i, 1); if ((this.t -= dt) > 0) return; this.t = .3; this.drivers(); if (T < this.quiet) return;
    const P = g.player, sp = P.car ? P.car.v?.speed || 0 : 0, loud = g.crowd?.hear && /cheer|chant|boo|sing|panic/.test(g.crowd.hear.mode); if (sp > 3.5 || P.alive === false || loud && R() < .8) return; let n = 0; for (const S of this.S) if (S.d < HEAR) n++; const max = g.R.preset === 'low' ? 1 : 2; if (n >= max || n > 0 && R() < .85) return; this.begin(T);
  }
  begin(T) {
    const g = this.g, N = g.people.near, L = this.cand ||= []; L.length = 0; for (const p of N) if (p.d2 < HEAR*HEAR && this.ok(p) && p.say < T && !(p.talked > T) && !p.scene && Math.abs((p.y ?? 0)-g.player.pos.y) < 2.5) L.push(p); if (!L.length) return; L.sort((a, b) => a.d2-b.d2);
    for (const p of L) { const M = p.group?.m?.filter(q => this.ok(q) && !q.scene && dist2(p.x, p.z, q.x, q.z) < 16); if (M?.length > 1) { if (this.chat(M, p, T)) return; } if (p.state === 'crowd' || p.state === 'watch' || p.state === 'stand') { const o = L.find(q => q !== p && q.state === p.state && dist2(p.x, p.z, q.x, q.z) < 2.9); if (o && this.chat([p, o], p, T)) return; } }
    for (const p of L) { if (p.state === 'crowd' || p.home || p.brain) continue; const a = p.arms; if (a && a !== 'phone_talk' && a !== 'phone_text') continue; const C = this.ctx(p), q = R() < .75 || a === 'phone_talk' ? this.L.call(p, C, this.V) : null; if (q) { const was = p.arms, S = { m:[p], L:q.lines.map((l, i) => [0, [`${q.id}.${i}`, l[0], l[1], {}]]), i:0, t:T+.2, d:0, phone:true, was, id:q.id }; if (was !== 'phone_talk') p.hold?.('phone_talk', 'upper'); this.open(S, T); return; } if (R() < .5) { const l = this.L.pick(KINDS.mutter, p, C, this.V); if (l) { p.talked = T+30; this.line(p, l, 'm'); this.S.push({ m:[p], L:[], i:0, t:T+3, d:Math.sqrt(p.d2) }); return; } } }
  }
  open(S, T) { for (const p of S.m) { p.scene = S; p.talked = T+45; } this.S.push(S); if (this.g.crowd) this.g.crowd.chat = T+8; }
  /** a conversation: written ones first, else remarks and answers in turn */
  chat(M, p, T) {
    const C = this.ctx(p), k = this.L.talk(M, C, this.V); if (k) { this.open({ m:k.order, L:k.lines.map((l, i) => [l[0], [`${k.id}.${i}`, l[1], l[2], {}]]), i:0, t:T+.1, d:0, G:p.group, id:k.id }, T); return true; }
    const kinds = p.state === 'crowd' || this.g.rally?.on && C.camp && p.state !== 'sit' ? this.rally() : p.state === 'sit' ? [/^(bar|wine)$/.test(p.group?.tb?.kind) ? 'bar' : 'table', 'b_table'] : this.g.sky.rain > .3 ? ['rain', 'b_rain'] : ['b_table', 'b_wait'], n = 2+(R()*3|0), Q = []; let a = R()*M.length|0; for (let i = 0; i < n; i++) { const l = this.L.pick(kinds.flatMap(q => KINDS[q] || [q]).concat(kinds), M[a], C, this.V); if (!l) break; Q.push([a, l]); a = (a+1+(R()*(M.length-1)|0))%M.length; } if (!Q.length) return false; this.open({ m:M, L:Q, i:0, t:T+.1, d:0, G:p.group, loose:true }, T); return true;
  }
  /** plays the next line when it is time; false = the scene is over */
  step(S, T) {
    let d = 1e9; for (const p of S.m) { if (!this.ok(p)) return this.close(S); d = Math.min(d, p.d2); } S.d = Math.sqrt(d); if (S.d > LOST) return this.close(S); if (S.G) S.G.t = Math.max(S.G.t || 0, T+4); if (T < S.t) return true; if (S.i >= S.L.length) return this.close(S);
    const [w, q] = S.L[S.i++], p = S.m[w] || S.m[0], o = S.m.length > 1 ? S.m[(S.m.indexOf(p)+1)%S.m.length] : null; if (p.say > T+2) { S.i--; S.t = T+.6; return true; } p.say = 0; const s = this.line(p, q, o ? o.sex : 'm'); S.t = T+s+(S.phone ? 1.1+R()*1.9 : S.loose ? .9+R()*1.6 : .25+R()*.45);
    if (p.state === 'chat') for (const m of S.m) { m.act?.(m === p ? ['talk_neutral_1','talk_neutral_2','talk_excited'][R()*3|0] : R() < .16 ? 'laugh' : 'listen', { fade:.35 }); } else if (p.state === 'sit') p.hold?.(['talk_neutral_1','talk_neutral_2','talk_excited'][R()*3|0], 'arms'); if (o) { p.lookAt?.(o.x, (o.y ?? 0)+(o.state === 'sit' ? 1.28 : 1.6), o.z, s+1); for (const m of S.m) if (m !== p) m.lookAt?.(p.x, (p.y ?? 0)+(p.state === 'sit' ? 1.28 : 1.6), p.z, s+1.2); } return true;
  }
  /** friends go on with the next thing after a moment; whoever has talked on the phone is quiet for a while */
  close(S) { const w = this.T+(S.phone ? 45 : S.loose ? 9+R()*9 : 2.5+R()*5); for (const p of S.m) if (p.scene === S) { p.scene = null; p.talked = w; if (S.phone && !p.gone && p.arms === 'phone_talk' && S.was !== 'phone_talk') { p.hold?.(null); p.arms = null; } } if (S.G) S.G.t = this.T+1; return false; }
  clear() { for (const S of this.S) this.close(S); this.S.length = 0; this.wait.length = 0; }
}
