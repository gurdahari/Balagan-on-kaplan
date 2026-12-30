// How hot the evening gets. The temperature of a rally (data/rally.js: .35 in 2023, .80 in 2026), the part of the evening and what has just happened decide how often somebody near the player loses his temper: a quarrel, a crush at
// the barriers, a flare, rockets, a bottle, stones, once an evening a burning patrol car. 97 of 100 stay peaceful on both evenings: trouble comes from single people drawn by chance, never by origin or camp, and from one small gang.
// Everything shows about three seconds before it happens. The police answer with a warning, a squad, men in plain clothes, and now and then they take the wrong one. Whoever steps in between is thanked by everybody.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, dist2 } from '../core/util.js';
import { HEAT, WARMTH, PEACE } from '../../data/rally.js';
import { lang } from '../core/i18n.js';
import { FS } from './far.js';
import { AT, HOLD, OFF } from './flow.js';
import { CAMP } from './crowd.js';
import { MV } from './moves.js';
const rnd = Math.random, fr = v => v-Math.floor(v), any = L => L[Math.floor(rnd()*L.length)], tr = q => q[lang() === 'en' ? 1 : 0], Q1 = new THREE.Quaternion(), AX = new THREE.Vector3(.6, .2, .77).normalize();
const COL = [[1,.32,.18],[1,.82,.35],[.40,.72,1],[.45,1,.50],[1,1,1],[.92,.42,1]], REL = .42, HAND = w => !/^hand/.test(w[1]);
export class Heat {
  constructor(r) {
    this.r = r; this.g = r.g; this.L = []; this.fly = []; this.air = []; this.pops = []; this.Q = { i:new Int32Array(2400), d:new Float32Array(2400) }; this.T = 0; this.clear(); const at = (x, z) => r.on && r.crowd.near2(x, z, 14);
    this.g.on('harm', e => { if (at(e.p.x, e.p.z)) this.x = Math.min(.4, this.x+(e.dead ? .15 : .04)); }); this.g.on('weapon', e => { if (e?.kind && at(e.x, e.z)) this.x = Math.min(.4, this.x+.1); }); // whoever helps in one of the scenes of the evening (data/scenes/kaplan.js) is remembered by the street, too
    this.g.on('event', e => { if (e.who === 'player' && e.kind === 'help' && e.scene && at(e.x, e.z)) { this.x = Math.max(-.2, this.x-.04); r.join.fame = Math.min(1, r.join.fame+.12); r.join.temper = 0; } });
  }
  begin() { this.clear(); this.T = this.r.R.temperature || 0; }
  clear() { for (const e of this.L) this.done(e); this.L.length = this.fly.length = this.air.length = this.pops.length = 0; this.x = this.k = this.tt = 0; this.n = {}; this.next = {}; this.wait = 14; this.med = null; if (this.wreck) { this.g.emit('fire', { id:'patrol', x:0, y:0, z:0, on:false }); this.wreck = null; } }
  // ------------------------------------------------------------------ who
  /** a peaceful person who is just standing there */
  calm(a) { const C = this.r.crowd; return C.camp[a] < 2 && C.st[a] === AT && !(C.busy[a] > C.t) && !C.fig[a] && C.role[a] < .5 && C.bi[a] < 0; }
  /** one of the few who look for trouble: the gang, or one in a hundred (2026: three), drawn by the number everybody carries */
  rough(a) { const C = this.r.crowd, H = C.fig[a] ? C.hab.get(a) : null; return C.camp[a] < 2 && C.old[a] < 2 && !(C.busy[a] > C.t) && (C.st[a] === AT || C.st[a] === HOLD) && (H ? H.F.d.trouble === 'gang' : fr(C.F[a*FS+10]*91.3) < this.r.R.trouble); }
  /** somebody gets a part: a full person, and nobody else asks for him until rest() */
  who(a) { const C = this.r.crowd; C.busy[a] = C.t+30; return C.up[a] ? C.full.find(p => p.crowd === a) : C.raise(a); }
  /** somebody between r0 and r1 metres from the player, in front of the camera if there is one */
  near(r0, r1, ok) {
    const C = this.r.crowd, P = this.g.player.pos, Q = this.Q, n = C.find(P.x, P.z, r1, Q), e = this.g.R.cam.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1; let b = -1, bw = 1e9;
    for (let i = 0; i < n; i++) { const a = Q.i[i], d = Math.sqrt(Q.d[i]); if (d < r0 || !ok(a)) continue; const f = -((C.px(a)-P.x)*e[8]+(C.pz(a)-P.z)*e[10])/(d*l), w = d*.12+(f > .5 ? 0 : f > 0 ? 2 : 5)+rnd()*2; if (w < bw) { bw = w; b = a; } } return b;
  }
  /** the nearest one to a point */
  by(x, z, r, ok) { const C = this.r.crowd, Q = this.Q, n = C.find(x, z, r, Q); let b = -1, bd = 1e9; for (let i = 0; i < n; i++) if (Q.d[i] < bd && ok(Q.i[i])) { bd = Q.d[i]; b = Q.i[i]; } return b; }
  /** those around turn to it, a share of them films */
  stare(x, z, r, secs, film = .3) { const C = this.r.crowd, Q = this.Q, n = C.find(x, z, r, Q); for (let i = 0; i < n; i++) { const a = Q.i[i]; if (!this.calm(a) || rnd() > .75) continue; const u = rnd(); C.flow.hold(a, secs*(.6+rnd()*.6), x, z, u < film ? MV.film+1 : u < film+.25 ? MV.arms+1 : u < film+.4 ? MV.talk+1 : 0); } }
  /** a raised person walks to a point; true = is there */
  to(p, x, z, dt, v = 1.2) { const dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz); if (d < .14) { p.v = 0; return true; } if (p.pose) p.act(null, { fade:.2 }); const s = Math.min(v, d*3+.2); p.v = damp(p.v, s, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 8, dt); p.x += dx/d*s*dt; p.z += dz/d*s*dt; return false; }
  look(p, x, z, dt) { p.v = 0; p.yaw = dampAngle(p.yaw, Math.atan2(x-p.x, z-p.z), 7, dt); }
  /** back into the crowd */
  rest(p) { if (!p || p.gone || p.state !== 'crowd') return; this.r.crowd.busy[p.crowd] = 0; p.busy = 0; p.mv = -1; p.v = 0; p.wear = p.wear.filter(HAND); if (p.life?.heat) p.life = null; }
  start(e) { e.t = 0; e.i ??= 0; e.at ??= 0; this.L.push(e); return true; }
  done(e) { e.ok = true; for (const p of [e.p, e.q, e.m]) if (p?.brain !== undefined) this.rest(p); for (const w of e.W || []) if (w.p) this.rest(w.p); }
  // ------------------------------------------------------------------ two people quarrel
  to_quarrel() {
    const C = this.r.crowd, a = this.near(3, 12, a => this.calm(a)); if (a < 0) return false; const b = this.by(C.px(a), C.pz(a), 2.6, c => c !== a && this.calm(c)); if (b < 0) return false; const p = this.who(a), q = this.who(b); if (!p || !q) return false;
    const e = { do:'quarrel', p, q, m:null, x:(p.x+q.x)/2, z:(p.z+q.z)/2, hot:C.old[a] < 2 && C.old[b] < 2 && rnd() < clamp((this.k-.16)*1.15), at:.2 }, acts = [{ id:'heat_part', he:PEACE.part[0], en:PEACE.part[1], best:97, kind:'help', k:.4, if:() => !e.ok && e.i > 0, run:L => { this.part(e, L); return 1.5; } }];
    p.life = { heat:true, name:PEACE.pair, tags:'quarrel', acts }; q.life = { ...p.life }; return this.start(e);
  }
  quarrel(e, dt) {
    const g = this.g, C = this.r.crowd, P = g.people, T = P.time, { p, q, m } = e; if (p.gone || q.gone || p.state !== 'crowd' || q.state !== 'crowd') return false; /* a fall, the player or the police have taken over */ p.busy = q.busy = T+.5; if (m) m.busy = T+.5;
    if (!e.near) { this.look(q, p.x, p.z, dt); if (this.to(p, q.x-Math.sin(e.w ??= Math.atan2(q.x-p.x, q.z-p.z))*.86, q.z-Math.cos(e.w)*.86, dt, 1.05) || e.t > 3.4) { e.near = true; p.act('idle_angry', { fade:.25 }); q.act('listen_angry', { fade:.3 }); } } else if (!e.off) { this.look(p, q.x, q.z, dt); this.look(q, p.x, p.z, dt); }
    if (m && !e.there) { const s = Math.sin(e.w), c = Math.cos(e.w), k = (m.x-e.x)*c-(m.z-e.z)*s > 0 ? .62 : -.62; e.there = this.to(m, (p.x+q.x)/2+c*k, (p.z+q.z)/2-s*k, dt) || e.t > e.tm+4; } else if (m) this.look(m, p.x, p.z, dt); if (e.t < e.at) return true;
    const say = (o, kind) => { o.say = 0; o.mood = e.ok ? .2 : .95; const ok = o.bark(kind); e.at = e.t+(ok ? clamp(o.say-T-1.6, 1.3, 4.6) : .5); };
    switch (e.i++) {
      case 0: say(p, 'k_open'); this.stare(e.x, e.z, 3.6, 8, .15); break;
      case 1: q.act('idle_angry_2', { fade:.3 }); say(q, 'k_back'); break;
      case 2: say(p, rnd() < .5 ? 'p_quarrel' : 'k_open'); if (!e.hot && rnd() < .4) e.i = 10; break;
      case 3: say(q, 'k_back'); if (!e.hot) e.i = 10; break;
      case 4: { const f = e.f = p.temper > q.temper ? p : q; say(f, 'k_last'); C.flow.avoid(e.x, e.z, 2.3, 15); this.stare(e.x, e.z, 5, 9, .5); g.sound.event?.('crowd.gasp', { x:e.x, y:p.y+1.5, z:e.z, k:.6 }); e.at = e.t+2.9; break; }
      case 5: e.f.act('shove', { once:true, fade:.1 }); e.at = e.t+.34; break;
      case 6: { const f = e.f, o = f === p ? q : p; e.off = true; o.act('stumble', { once:true, fade:.08 }); g.sound.event?.('hit.block', { x:o.x, y:o.y+1.2, z:o.z, k:.6 }); o.x += Math.sin(f.yaw)*.3; o.z += Math.cos(f.yaw)*.3; e.at = e.t+1.1; break; }
      case 7: { const f = e.f, o = f === p ? q : p, a = this.by(e.x, e.z, 5, a => this.calm(a)), s = a >= 0 && this.who(a); this.rest(p); this.rest(q); P.fight(o, f); P.fight(f, o); this.r.trouble('fight', e.x, e.z, .6); this.x = Math.min(.4, this.x+.03); if (s) { s.say = 0; s.bark('k_part'); s.act('stop_hand', { fade:.2 }); s.busy = T+17; this.med = { p:s, t:C.t }; } return false; }
      case 10: { const a = this.by(e.x, e.z, 5, a => this.calm(a) && C.old[a] > 0); if (a < 0) { e.i = 12; break; } e.m = this.who(a); e.tm = e.t; break; }
      case 11: if (!e.there) { e.i = 11; break; } m.act('stop_hand', { fade:.2 }); say(m, 'k_part'); break;
      case 12: e.ok = true; p.act('idle_neutral_1', { fade:.4 }); q.act('idle_pockets', { fade:.4 }); say(rnd() < .5 ? p : q, 'k_after'); break;
      case 13: e.at = e.t+1.2; break;
      default: return false;
    }
    return true;
  }
  /** the player steps in between */
  part(e, L) { if (e.ok) return; e.ok = true; e.i = 12; e.at = e.t+1.1; e.off = false; const { p, q } = e; L.move('player', 'stop_hand', { arms:1 }); for (const o of [p, q]) { L.like(o, .35); if (o.state === 'crowd') o.act('listen', { fade:.3 }); } L.event('settle', e.x, e.z, { who:'player', to:p, k:.5, r:14 }); this.thanks(e.x, e.z, PEACE.thanks); }
  /** whoever helps is thanked by all who stand around; the street remembers it: more people join in when the player starts a chant */
  thanks(x, z, L) { const g = this.g, J = this.r.join, T = g.people.time; this.x = Math.max(-.2, this.x-.05); J.fame = Math.min(1, J.fame+.12); J.temper = 0; g.after(1.6, () => { for (const p of this.r.crowd.full) if (p.crole < .5 && dist2(p.x, p.z, x, z) < 64) p.join = { m:MV.clap, t:T+5+rnd()*2 }; g.hud?.toast(tr(any(L)), 4600, 'good'); }); }
  /** the squad is there: now and then it takes the one who has stepped in between */
  wrong(b) {
    const m = this.med; this.med = null; if (!m || m.p.gone || m.p.state !== 'crowd' || this.r.crowd.t-m.t > 45 || dist2(m.p.x, m.p.z, b.tx, b.tz) > 100 || rnd() > .4) return null; const e = { do:'mistake', p:m.p, at:2.4, T:null };
    m.p.life = { heat:true, name:PEACE.led, tags:'quarrel', acts:[{ id:'heat_wit', he:PEACE.witness[0], en:PEACE.witness[1], best:97, kind:'help', k:.4, if:() => !e.ok, run:L => { e.ok = true; e.i = 2; e.at = e.t+1.2; L.move('player', 'point', { arms:1 }); L.like(e.p, .5); this.thanks(e.p.x, e.p.z, PEACE.freed); return 1.4; } }] }; this.start(e); return m.p;
  }
  mistake(e) {
    const p = e.p; e.T ||= this.r.cops.trio.find(q => q.p === p); if (p.gone || e.t > 4 && !e.T) return false; if (e.t < e.at) return true; p.say = 0;
    if (e.i < 2) { p.bark('k_wrong'); e.at = e.t+5; } else if (e.i === 2) { const o = e.T?.O[0]; if (o && !o.gone) { o.say = 0; o.bark('k_sorry'); } e.at = e.t+2.6; } else { if (e.T) e.T.end = true; p.life = null; return false; } e.i++; return true;
  }
  // ------------------------------------------------------------------ at the barriers
  to_push() {
    const C = this.r.crowd, P = this.g.player.pos; let G = null, bd = 44*44; for (const q of this.r.edge.G) { if (!q.big) continue; const d = dist2(q.x, q.z, P.x, P.z); if (d < bd) { bd = d; G = q; } } if (!G) return false; const s = Math.sin(G.yaw), c = Math.cos(G.yaw), Q = this.Q, n = C.find(G.x-s*4, G.z-c*4, 9, Q), N = Math.min(14, Math.floor(G.w/.62)*2), ids = [];
    for (let i = 0; i < n && ids.length < N; i++) if (this.calm(Q.i[i]) && C.old[Q.i[i]] < 2) ids.push(Q.i[i]); if (ids.length < 6) return false; const cops = []; for (let a = C.n0; a < C.n; a++) if (C.camp[a] === CAMP.POLICE && C.st[a] === AT && dist2(C.px(a), C.pz(a), G.x, G.z) < 36) cops.push(a); return this.start({ do:'push', G, ids, cops, s, c, x:G.x-s*2.4, z:G.z-c*2.4 });
  }
  push(e) {
    if (e.t < e.at) return true; const g = this.g, C = this.r.crowd, { G, s, c, ids } = e, n = ids.length, P = g.player; if (e.i++ === 0) { this.r.cops.order('aside', G.x, G.z); this.stare(e.x, e.z, 7, 6, .2); for (const a of e.cops) C.flow.send(a, C.px(a), C.pz(a), G.yaw+Math.PI, MV.line+1, 17, 1); e.at = e.t+3; return true; }
    if (e.i === 2) { ids.forEach((a, i) => { const o = ((i>>1)-((n>>1)-1)/2)*.62+rnd()*.12, f = -2.05-(i&1)*.6; C.flow.send(a, G.x+c*o+s*f, G.z-s*o+c*f, G.yaw+(rnd()-.5)*.2, MV.push+1, 11, 1); }); e.at = e.t+2.6; this.r.trouble('push', e.x, e.z, .4); return true; }
    g.sound.event?.('barrier.push', { x:G.x, y:C.level(G.x, G.z)+.8, z:G.z, k:.4+rnd()*.5 }); if (!P.car && dist2(P.pos.x, P.pos.z, e.x, e.z) < 9) { P.vx += s*1.3; P.vz += c*1.3; g.rig.kick(.05); } if (e.i > 6) { if (this.k > .5) this.r.cops.rush(e.x-s*2, e.z-c*2, { secs:13, R:3 }); return false; } e.at = e.t+1.3+rnd(); return true;
  }
  // ------------------------------------------------------------------ something flies
  to_bottle() { return this.hurl(any(['water_bottle','water_bottle','soda_bottle','can']), 1, this.near(4.5, 18, a => this.rough(a))); }
  to_stones() { return this.hurl('stone', 2+Math.floor(rnd()*3), this.near(4.5, 28, a => this.rough(a))); }
  hurl(item, n, a) {
    if (a < 0) return false; const C = this.r.crowd, x = C.px(a), z = C.pz(a); let b = -1, bd = 30*30; for (let c = C.n0; c < C.n; c++) { if (C.camp[c] !== CAMP.UNIT && C.camp[c] !== CAMP.POLICE || C.st[c] === OFF) continue; const d = dist2(C.px(c), C.pz(c), x, z); if (d > 25 && d < bd) { bd = d; b = c; } } if (b < 0) return false;
    const L = [a], Q = this.Q, m = n > 1 ? C.find(x, z, 12, Q) : 0; for (let i = 0; i < m && L.length < n; i++) if (Q.i[i] !== a && this.rough(Q.i[i])) L.push(Q.i[i]); const W = L.map(a => ({ a, p:this.who(a), i:0 })).filter(w => w.p); return W.length > 0 && this.start({ do:'hurling', item, W, to:b, x, z });
  }
  /** he looks at the officers, he has something in his hand, those next to him step aside; then it flies. Afterwards he has no idea who it was */
  hurling(e, dt) {
    const g = this.g, C = this.r.crowd, T = g.people.time, X = C.px(e.to), Z = C.pz(e.to), stone = e.item === 'stone'; let n = 0; for (let j = 0; j < e.W.length; j++) {
      const w = e.W[j], p = w.p, t = e.t-j*.8; if (w.i > 3) continue; if (p.gone || p.state !== 'crowd') { w.i = 9; continue; } n++; p.busy = T+.5; if (w.i < 3) this.look(p, X, Z, dt);
      if (w.i === 0 && t > 0) { w.i = 1; p.act('idle_angry', { fade:.3 }); p.wear = [...p.wear.filter(HAND), [e.item, 'handR']]; if (!j) { this.stare(p.x, p.z, 2.6, 4, .15); C.flow.avoid(p.x, p.z, 1.5, 6); } }
      else if (w.i === 1 && t > 2.5) { w.i = 2; p.act('throw', { once:true, fade:.12 }); g.sound.event?.('voice.effort', { x:p.x, y:p.y+1.6, z:p.z, k:.5, sex:p.sex }); }
      else if (w.i === 2 && t > 2.5+REL) { w.i = 3; p.wear = p.wear.filter(HAND); this.toss(e.item, p.x+Math.sin(p.yaw)*.4, p.y+1.9, p.z+Math.cos(p.yaw)*.4, X+(rnd()-.5)*1.4, C.F[e.to*FS+1]+1.15, Z+(rnd()-.5)*1.4, e.to); }
      else if (w.i === 3 && t > 3.6) { w.i = 4; if (j) { this.rest(p); C.flow.run(w.a, X, Z, 2.5+rnd()*2); } else if (stone && this.r.cops.rush(p.x, p.z, { lead:p, R:3.2, secs:22 })) { this.r.cops.order('fight', p.x, p.z); this.rest(p); p.busy = T+17; p.act('look_up', { fade:.4 }); } else if (rnd() > .3+this.k*.5 || !this.plain(p)) { this.rest(p); C.flow.run(w.a, X, Z, 3); if (!stone) this.r.cops.order('fight', p.x, p.z); } this.r.trouble(stone ? 'stones' : 'bottle', p.x, p.z, stone ? .8 : .4); w.p = null; }
    } return n > 0;
  }
  toss(n, x, y, z, X, Y, Z, to) { const T = .5+Math.hypot(X-x, Z-z)*.045; if (this.fly.length > 13) this.fly.shift(); this.fly.push({ n, x, y, z, vx:(X-x)/T, vy:(Y-y)/T+4.9*T, vz:(Z-z)/T, t:0, T, to, hit:false, r:rnd()*6 }); this.g.sound.event?.('swing', { x, y, z, k:.5 }); }
  flying(dt) {
    const g = this.g, C = this.r.crowd, L = this.fly; for (let i = L.length-1; i >= 0; i--) {
      const q = L[i]; q.t += dt; if (q.t > 24) { L.splice(i, 1); continue; } if (q.lie) continue; q.vy -= 9.8*dt; q.x += q.vx*dt; q.y += q.vy*dt; q.z += q.vz*dt; q.r += dt*9; const snd = k => g.sound.event?.(q.n === 'stone' ? 'impact.plastic' : q.n === 'can' ? 'drop.metal' : 'drop.plastic', { x:q.x, y:q.y, z:q.z, k });
      if (!q.hit && q.t >= q.T) { q.hit = true; q.vx *= -.22; q.vz *= -.22; q.vy = 1.1; snd(.9); const o = C.up[q.to] ? C.full.find(p => p.crowd === q.to) : null; o?.gesture('hit_react', { mask:'upper' }); if (dist2(q.x, q.z, g.player.pos.x, g.player.pos.z) < 24*24 && rnd() < .7) { const o = this.who(q.to); if (o) { o.say = 0; o.mood = .9; o.bark('k_bottle'); } } }
      const y = C.level(q.x, q.z)+.04; if (q.y < y) { q.y = y; if (q.vy < -1.4) { q.vy *= -.35; q.vx *= .5; q.vz *= .5; snd(.4); } else { q.vx = q.vz = 0; q.lie = true; } }
    }
  }
  // ------------------------------------------------------------------ officers in plain clothes
  /** two lads in hoodies who have stood there all evening */
  plain(p) { const C = this.r.crowd, L = [], ok = a => this.calm(a) && C.who[a].sex === 'm' && C.old[a] < 2 && !L.includes(a) && a !== p.crowd; for (let k = 0; k < 2; k++) { const a = this.by(p.x, p.z, 12, ok); if (a < 0) return false; L.push(a); } p.act('look_up', { fade:.4 }); L.forEach((a, i) => C.flow.send(a, p.x+(i ? .8 : -.8), p.z+.25, Math.atan2(i ? -1 : 1, 0), MV.arms+1, 9, 1)); return this.start({ do:'snatch', p, two:L, at:1 }); }
  snatch(e) {
    const C = this.r.crowd, T = this.g.people.time, p = e.p; if (e.i === 0) { if (p.gone || p.state !== 'crowd') return false; p.busy = T+.5; if (e.t < e.at || e.t < 7 && !e.two.every(a => dist2(C.px(a), C.pz(a), p.x, p.z) < 1.7)) return true; e.T = this.r.cops.lead(p, e.two); if (!e.T) return false; e.i = 1; e.at = e.t+1.1; this.stare(p.x, p.z, 5, 8, .5); return true; }
    if (e.t < e.at) return true; if (e.i++ === 1) { const o = e.T.O[0]; if (o && !o.gone) { o.say = 0; o.bark('k_plain'); } e.at = e.t+2.6; return true; } p.say = 0; if (!p.gone) p.bark('k_caught'); return false;
  }
  // ------------------------------------------------------------------ light and noise
  to_rocket() { const C = this.r.crowd, a = this.near(6, 32, a => this.rough(a)); if (a < 0) return false; const w = C.F[a*FS+3], x = C.px(a)+Math.sin(w)*.7, z = C.pz(a)+Math.cos(w)*.7; C.flow.avoid(x, z, 1.4, 7); this.stare(x, z, 3, 5, .3); return this.start({ do:'rocket', x, z, y:C.level(x, z), n:this.k > .6 ? 3+Math.floor(rnd()*4) : 1, at:2.1 }); }
  /** a fuse that hisses for two seconds, then one after the other */
  rocket(e, dt) {
    const P = this.g.particles; if (e.t < e.at) { if (rnd() < dt*34) P?.emit('spark', e.x, e.y+.35, e.z, 1, [0, 1.4, 0], 1.1, { life:.8, c:[1,.85,.5] }); if (rnd() < dt*7) P?.emit('smoke', e.x, e.y+.4, e.z, 1, [0, .5, 0], .3, { size:.5, o:.5 }); return true; }
    this.air.push({ x:e.x, y:e.y+.5, z:e.z, vx:(rnd()-.5)*5, vy:25+rnd()*5, vz:(rnd()-.5)*5, t:0, T:1.1+rnd()*.35, c:any(COL) }); this.g.sound.event?.('swing.heavy', { x:e.x, y:e.y+1, z:e.z, k:.8 }); P?.emit('smoke', e.x, e.y+.4, e.z, 4, [0, .8, 0], .8, { size:.8, o:.7 }); e.at = e.t+.35+rnd()*.5; return --e.n > 0;
  }
  sky(dt) {
    const g = this.g, P = g.particles, L = this.air; for (let i = L.length-1; i >= 0; i--) { const q = L[i]; q.t += dt; q.vy -= 9*dt; q.x += q.vx*dt; q.y += q.vy*dt; q.z += q.vz*dt; if (rnd() < dt*60) P?.emit('spark', q.x, q.y, q.z, 1, [0, -3, 0], 1, { size:2.6, life:.9, c:[1,.8,.45], fall:60 }); if (q.t < q.T) continue; L.splice(i, 1); this.pops.push({ x:q.x, y:q.y, z:q.z, c:q.c, t:0 }); const lite = P?.cap < 600; P?.emit('spark', q.x, q.y, q.z, lite ? 46 : 90, [0, 1, 0], 24, { size:8, life:2.9, c:q.c, fall:90 }); P?.emit('smoke', q.x, q.y, q.z, 5, [0, 0, 0], 3, { size:2.6, o:.4, life:1.6 }); g.sound.event?.('firework', { x:q.x, y:q.y, z:q.z, k:.9 }); }
    for (let i = this.pops.length-1; i >= 0; i--) if ((this.pops[i].t += dt) > .9) this.pops.splice(i, 1);
  }
  to_flare() {
    const C = this.r.crowd, P = this.g.player.pos; let a = -1; for (const F of this.r.cast.L) if (F.d.trouble === 'flare' && !F.calm && dist2(F.x, F.z, P.x, P.z) < 50*50 && C.st[F.ids[0]] === AT) a = F.ids[0]; if (a < 0) a = this.near(4, 26, a => this.rough(a)); if (a < 0) return false;
    const s = 14+rnd()*6; C.flow.hold(a, s, undefined, undefined, MV.torch+1); C.busy[a] = C.t+s; this.stare(C.px(a), C.pz(a), 2.6, 6, .3); return this.start({ do:'flare', a, s, at:3 });
  }
  flare(e, dt) {
    const g = this.g, C = this.r.crowd, a = e.a, P = g.particles; if (e.t > e.s || C.st[a] === OFF) { g.sound.event?.('flare', { key:'flare', on:false }); return false; } const w = C.F[a*FS+3], s = Math.sin(w), c = Math.cos(w), h = C.F[a*FS+9]; e.x = C.px(a)-c*.24+s*.16; e.y = C.F[a*FS+1]+2.12*h; e.z = C.pz(a)+s*.24+c*.16; e.on = true;
    if (rnd() < dt*13) P?.emit('flare', e.x, e.y+.12, e.z, 1, [.3, .8, .12], .35, { size:.8, life:1.1 }); if (rnd() < dt*16) P?.emit('spark', e.x, e.y+.1, e.z, 1, [0, 1.2, 0], 1.3, { c:[1,.35,.2] }); if (rnd() < dt*4) P?.emit('smoke', e.x, e.y+.5, e.z, 1, [.4, 1, .15], .3, { size:1.1, o:.6, life:1.5 }); if (e.i === 0) { e.i = 1; g.sound.event?.('flare', { key:'flare', on:true, x:e.x, y:e.y, z:e.z, k:.7 }); }
    if (e.i === 1 && e.t > e.at) { e.i = 2; const b = this.by(e.x, e.z, 3.5, b => b !== a && this.calm(b) && C.old[b] > 0), q = b >= 0 && dist2(e.x, e.z, g.player.pos.x, g.player.pos.z) < 18*18 && this.who(b); if (q) { q.busy = g.people.time+3; q.yaw = Math.atan2(e.x-q.x, e.z-q.z); q.say = 0; q.act('point', { once:true, fade:.2 }); q.bark('k_flare'); } } return true;
  }
  // ------------------------------------------------------------------ once an evening: a patrol car nobody has kept an eye on
  to_burn() {
    const C = this.r.crowd, P = this.g.player.pos; let b = null, bd = 58*58; for (const L of [this.r.edge.cars, this.r.course.cars]) for (const c of L) { if (c.type !== 'police' || c.gone || c.burnt || c === this.g.player.car) continue; const d = dist2(c.x, c.z, P.x, P.z); if (d > 11*11 && d < bd) { bd = d; b = c; } } if (!b) return false;
    const L = [], Q = this.Q, n = C.find(b.x, b.z, 42, Q); for (let i = 0; i < n && L.length < 4; i++) if (this.rough(Q.i[i])) L.push(Q.i[i]); if (!L.length) return false; const s = Math.sin(b.yaw), c = Math.cos(b.yaw); L.forEach((a, i) => { const e = i&1 ? -1.45 : 1.45, f = (i>>1)*1.3-.5; C.flow.send(a, b.x+c*e+s*f, b.z-s*e+c*f, Math.atan2(-c*e, s*e), MV.push+1, 11, 2); }); return this.start({ do:'burn', c:b, ids:L, at:3, n:0, f:0, te:0 });
  }
  burn(e, dt) {
    const g = this.g, C = this.r.crowd, c = e.c, x = c.v ? c.v.x : c.x, y = (c.v ? c.v.y : c.y), z = c.v ? c.v.z : c.z, P = g.particles; if (c.gone) return false; const s = Math.sin(c.yaw), o = Math.cos(c.yaw);
    if (e.i === 0) { if (e.t < e.at) return true; const near = e.ids.some(a => dist2(C.px(a), C.pz(a), x, z) < 9); if (near) { e.n++; const k = e.n&1 ? 1 : -1, M = 900; if (c.v) c.v.body.applyTorqueImpulse({ x:s*k*M, y:0, z:o*k*M }, true); g.sound.event?.('impact.metal.metal', { x, y:y+1, z, k:.6 }); if (e.n === 1) { this.stare(x, z, 9, 8, .45); this.r.cops.order('fight', x, z); } } e.at = e.t+.75; if (e.n < 8 && e.t < 26) return true; e.i = 1; e.at = e.t+2.6; g.sound.event?.('glass.shatter', { x, y:y+1, z, k:.9 }); P?.emit('glass', x, y+1.1, z, 14, [0, 1, 0], 3); for (const a of e.ids) { C.busy[a] = 0; C.flow.run(a, x, z, 4+rnd()*3); } C.flow.avoid(x, z, 7.5, 170); this.r.trouble('burn', x, z, .9); return true; }
    if (e.i === 1) { if (rnd() < dt*14) P?.emit('dark', x+s*1.2, y+1, z+o*1.2, 1, [.2, 1.2, .1], .5, { size:.8, w:.8 }); if (e.t < e.at) return true; e.i = 2; this.wreck = e; c.burnt = true; c.c1 = [.94, .94, .94]; c.c2 = [.02, .02, .02]; C.scare(x, z, 11, .6); this.r.cops.order('aside', x, z); this.r.cops.rush(x, z, { R:6.4, secs:75 }); e.t0 = e.t; }
    const a = e.t-e.t0, wet = this.r.course.cannon.wets(x, z, 3.5); e.f = clamp(e.f+dt*(wet ? -.25 : a < 110 ? .09 : -.03), a < 30 ? 0 : .06, 1); const f = e.f, k = clamp(1-a/26, .035, 1); c.c1[0] = c.c1[1] = c.c1[2] = .94*k; c.dirt = Math.min(1, .1+a*.04); c.lights = c.siren = c.brake = 0; if (c.v) { c.v.health = 0; c.v.engineOn = false; }
    const d = Math.hypot(g.R.cam.position.x-x, g.R.cam.position.z-z); if (P && d < 140) { if (rnd() < dt*44*f) P.emit('fire', x+s*(rnd()*3-1), y+.8+rnd()*.5, z+o*(rnd()*3-1), 1, [.15, 1.6+rnd()*1.2, .05], .6, { size:2.3, w:1.3 }); if (rnd() < dt*7*(f+.15)) P.emit('dark', x+s*.4, y+1.9, z+o*.4, 1, [.5, 2.1, .2], .5, { size:2, w:1, o:.4+.5*f, life:1.5 }); if (rnd() < dt*5*f) P.emit('spark', x, y+1.4, z, 1, [0, 2.4, 0], 1.6, { life:2.4 }); }
    if ((e.te -= dt) <= 0) { e.te = .3; g.emit('fire', { id:'patrol', x, y:y+1, z, on:f > .1 }); const p = g.player; if (f > .35 && !p.car && p.alive && dist2(p.pos.x, p.pos.z, x, z) < 5.3) p.hurt(3); } e.x = x; e.y = y; e.z = z; return true;
  }
  /** what glows in the dark */
  glow(n) { const t = this.g.time; for (const q of this.pops) { const k = Math.exp(-q.t*6)*7; n.add(q.x, q.y, q.z, 6, q.c[0]*k, q.c[1]*k, q.c[2]*k); } for (const e of this.L) if (e.do === 'flare' && e.on) { const k = .8+.2*Math.sin(t*31)*Math.sin(t*17); n.add(e.x, e.y+.1, e.z, 1.5, 4.4*k, .75*k, .42*k); } const e = this.wreck; if (e?.x !== undefined && e.f > .08) { const k = (.8+.2*Math.sin(t*13)*Math.sin(t*7.3))*e.f; n.add(e.x, e.y+1.3, e.z, 4.4, 3.6*k, 1.4*k, .34*k); } }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    const r = this.r, g = this.g, C = r.crowd, T = C.t; this.x *= Math.exp(-dt/90); const w = WARMTH[r.phase] || 0, k = this.k = clamp(this.T+this.x)*w; C.heat = damp(C.heat || 0, k*.8, .8, dt); if ((this.tt -= dt) <= 0) { this.tt = 2; g.emit('temperature', { k, T:clamp(this.T+this.x) }); }
    for (let i = this.L.length-1; i >= 0; i--) { const e = this.L[i]; e.t += dt; if (this[e.do](e, dt) === false) { this.done(e); this.L.splice(i, 1); } } this.flying(dt); this.sky(dt);
    if (!g.started || (this.wait -= dt) > 0) return; if (C.fear > .35 || r.act === 'stop' || r.cops.jail || !C.inside(g.player.pos.x, g.player.pos.z) || !C.near2(g.player.pos.x, g.player.pos.z, 14)) { this.wait = 3; return; } const A = []; for (const n in HEAT) { const h = HEAT[n]; if (k >= h.from && h.in.includes(r.phase) && (this.n[n] || 0) < h.max && T > (this.next[n] || 0)) A.push(n); }
    while (A.length) { let s = 0; for (const n of A) s += HEAT[n].w; let t = rnd()*s, i = 0; while (i < A.length-1 && (t -= HEAT[A[i]].w) > 0) i++; const n = A.splice(i, 1)[0]; if (this.make(n)) return; } this.wait = 3;
  }
  /** lets one of them happen now; also for tests: rally.heat.make('burn') */
  make(n) { if (!this['to_'+n]()) return false; const h = HEAT[n]; this.n[n] = (this.n[n] || 0)+1; this.next[n] = this.r.crowd.t+h.rest*(.7+rnd()*.6); this.wait = (8+60*(1-this.k))*(.65+rnd()*.6); return true; }
  draw() { const T = this.g.things; if (!T?.items) return; for (const q of this.fly) T.put(q.n, q.x, q.y, q.z, Q1.setFromAxisAngle(AX, q.r), 1); }
}
