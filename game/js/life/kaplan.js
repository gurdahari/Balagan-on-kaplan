// The minds in the middle of a rally. The thousands are rows of a table (js/crowd); whoever takes part in something near the player becomes a full person, does it and goes back to his place.
// Strong things spread: heads turn, people step back into a ring, some film, the evening gets hotter, the police come. What can happen there: data/kaplan.js. Explained in docs/MINDS.md
import { FS } from '../crowd/far.js';
import { AT, HOLD, PATH, OFF } from '../crowd/flow.js';
import { MV } from '../crowd/moves.js';
import { SLOGANS } from '../../data/slogans.js';
import { ROLES } from '../../data/minds.js';
import { Mind, KIND, tie } from './minds.js';
import { clamp, damp, dist2, hash } from '../core/util.js';
const R = Math.random, BS = 16, OTHER = { for:'against', against:'for' }, buf = n => ({ i:new Int32Array(n), d:new Float32Array(n) });
export class Square {
  constructor(L) { this.L = L; this.g = L.g; this.Q = buf(2400); this.N = buf(700); this.minds = new Map(); this.groups = new Map(); this.x = this.spot = this.t = this.ringT = this.lookT = 0; this.k = null; this.way = []; this.crowd = []; this.guests = []; L.g.on('temperature', e => { this.k = e.k; }); }
  /** the crowd around the player: the rally, a small gathering (C.small, js/crowd/small.js) or null */
  get C() { const c = this.g.crowd; return c?.on ? c : null; }
  /** does the player stand among the people? */
  here() { const C = this.C, P = this.g.player.pos; return !!C && !this.g.player.car && C.inside(P.x, P.z, 4) && C.find(P.x, P.z, 7, this.Q) > 5; }
  /** how hot it is here, 0..1: the evening, what has just happened, and where the hotheads or both camps stand close together */
  heatAt(x, z) { const C = this.C; if (!C || !C.inside(x, z, 6)) return 0; return clamp((C.small ? .05 : this.k ?? (this.g.rally.R.temperature || 0)*.8)+this.x+this.spot, 0, 1); }
  // ------------------------------------------------------------------ who
  /** somebody who stands there and has nothing else to do */
  calm(a) { const C = this.C; return C.camp[a] < 2 && (C.st[a] === AT || C.st[a] === HOLD) && !(C.busy[a] > C.t) && (C.up[a] || C.F[a*FS+7] > -.5); }
  /** a full person for this row, kept for some seconds however far the player goes */
  raise(a, s = 5) { const C = this.C, p = C.up[a] ? C.full.find(q => q.crowd === a) : C.raise(a); if (p) p.kept = this.g.people.time+s; return p; }
  /** cannot leave the spot: a flag or sign in the hands, part of a ring that dances, sitting, on duty */
  tied(p) { const C = this.C, a = p.crowd; return !C || a === undefined || C.bi[a] >= 0 || p.side > 1 || !!(C.fig[a] && C.hab.get(a)?.spin) || /sit|lie|kneel/.test(p.pose || ''); }
  role(p) {
    const C = this.C, a = p.crowd, id = p.av.id || ''; if (!C || a === undefined) return null; if (p.side > 1) return /^medical/.test(id) ? 'nurse' : 'police'; const H = C.fig[a] ? C.hab.get(a) : null;
    if (H) { const f = 'fig_'+H.F.d.id, o = f+'_old'; return ROLES[o] && C.old[a] === 2 ? o : ROLES[f] ? f : null; } if (C.bi[a] >= 0) return C.ban.A[C.bi[a]*BS+7] === 1 ? 'signer' : 'flagman'; return p.crole-1 === MV.drum ? 'drummer' : p.crole-1 === MV.mega ? 'caller' : null;
  }
  /** all texts of the signs in the order of the picture sheet (crowd/banners.js) */
  texts() { if (this.C?.texts) return this.C.texts; const q = this.g.rally.R; if (this.year !== q.era) { this.year = q.era; const of = c => SLOGANS.filter(s => s.era === q.era && s.camp === c && s.kind.some(k => k === 'sign' || k === 'banner') && s.len <= 13 && !s.names), own = of(q.camp).slice(0, 32); this.own = own.length; this.said = [...own, ...of(OTHER[q.camp])].slice(0, 56); } return this.said; }
  /** whoever holds a sign is called by what it says */
  name(p) {
    const C = this.C, a = p.crowd, b = C ? C.bi[a] : -1; if (!(b >= 0) || C.fig[a]) return null; const f = p.sex === 'f', old = C.old[a] === 2, he = old ? f ? 'האישה' : 'האיש' : f ? 'הבחורה' : 'הבחור', en = 'the '+(old ? '' : 'young ')+(f ? 'woman' : 'man'), kind = C.ban.A[b*BS+7]; if (kind !== 1) return [he+' עם הדגל', en+' with the flag']; const s = this.texts()[C.ban.A[b*BS+6]-8]; return !s || s.he.length > 30 ? [he+' עם השלט הגדול', en+' with the big sign'] : [`${he} עם השלט ״${s.he.replace(/[.!]+$/, '')}״`, `${en} with the sign "${s.en.replace(/[.!]+$/, '')}"`];
  }
  /** the mind belongs to the place in the crowd: whoever becomes a full person again remembers */
  mind(p, make) {
    const C = this.C, a = p.crowd; if (this.F !== C.F) { this.F = C.F; this.minds.clear(); this.groups.clear(); } let m = this.minds.get(a); if (m) { if (m.p !== p) { m.p = p; m.act = null; m.wait = 0; } return m; } m = make(); this.minds.set(a, m); if (p.camp) { m.tags.add('camp'); m.tags.add(p.camp); } if (C.bi[a] >= 0) m.has.push(C.ban.A[C.bi[a]*BS+7] === 1 ? 'sign' : 'flag');
    const g = C.grp[a], S = C.sets[g]; if (S && S.n > 1 && p.side < 2) { const L = this.groups.get(g); if (!L) this.groups.set(g, [m]); else { for (const n of L) { const pair = S.n === 2 && n.sex !== m.sex && hash(g, 5) < .5; tie(m, n, pair ? 'couple' : S.n < 7 ? 'friend' : 'colleague'); if (pair) { m.tags.delete('single'); n.tags.delete('single'); } } if (L.length < 9) L.push(m); } } return m;
  }
  /** people around a place in front of the player step out of the table: they are the first who see it and answer */
  crew(n = 6, X, Z) {
    const C = this.C, P = this.g.player.pos, e = this.g.R.cam.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, Q = this.Q, L = this.crowd; L.length = 0;
    if (X === undefined) { let b = -1, bw = 1e9; const m = C.find(P.x, P.z, 8, Q); for (let i = 0; i < m; i++) { const a = Q.i[i], d = Math.sqrt(Q.d[i]); if (d < 2 || !this.calm(a)) continue; const f = -((C.px(a)-P.x)*e[8]+(C.pz(a)-P.z)*e[10])/(d*l); if (f < .3) continue; const w = Math.abs(d-4)+(1-f)*2+R()*3; if (w < bw) { bw = w; b = a; } } if (b < 0) return L; X = C.px(b); Z = C.pz(b); }
    const m = C.find(X, Z, 3.4, Q); for (let k = 0; k < n; k++) { let b = -1, bd = 1e8; for (let i = 0; i < m; i++) if (Q.d[i] < bd && this.calm(Q.i[i])) { bd = Q.d[i]; b = i; } if (b < 0) break; Q.d[b] = 1e9; const p = this.raise(Q.i[b], 6); if (p) L.push(p); } return L;
  }
  // ------------------------------------------------------------------ out of the crowd and back
  take(p) { const C = this.C; C.busy[p.crowd] = C.t+20; p.kept = this.g.people.time+3; p.v = 0; p.act(null, { fade:.25 }); p.hold(null); p.arms = null; }
  /** the crowd leads him home by itself */
  back(p) { const C = this.C, a = p.crowd; p.own = null; if (!C || a === undefined) { p.brain = null; p.keep = false; p.state = 'walk'; p.edge = null; return; } p.brain = C.brain; p.mv = -1; p.lx = p.x; p.lz = p.z; if (C.st[a] !== AT) { p.ox = clamp(p.x-C.px(a), -1.5, 1.5); p.oz = clamp(p.z-C.pz(a), -1.5, 1.5); } C.busy[a] = C.t+1; p.hold(null); p.arms = null; }
  /** whoever walks through a crowd: the others give way */
  part(p, o, dt) { for (const q of this.g.people.near) if (q !== p && q !== o && q.state === 'crowd') { const dx = q.x-p.x, dz = q.z-p.z, d = Math.hypot(dx, dz); if (d > .62 || d < .01) continue; const s = Math.sin(p.yaw), c = Math.cos(p.yaw), k = dx*c-dz*s > 0 ? 1 : -1, v = (.62-d)*7*dt; q.x += (dx/d*.4+c*k*.8)*v; q.z += (dz/d*.4-s*k*.8)*v; } }
  run(p, f) { const C = this.C; if (C && p.crowd !== undefined) C.flow.run(p.crowd, f.x, f.z, 3+R()*3); }
  /** walks off: some metres away from it, for a while */
  away(p, x, z, s = 25) { const C = this.C, a = p.crowd; if (!C || a === undefined || this.tied(p)) return; let dx = p.x-x, dz = p.z-z; const d = Math.hypot(dx, dz) || 1; dx /= d; dz /= d; for (let k = 0; k < 6; k++) { const w = (R()-.5)*(1+k*.5), r = 4+R()*4, X = p.x+(dx*Math.cos(w)-dz*Math.sin(w))*r, Z = p.z+(dx*Math.sin(w)+dz*Math.cos(w))*r; if (C.open(X, Z)) { C.flow.send(a, X, Z, Math.atan2(X-p.x, Z-p.z), 0, s+R()*s); return; } } }
  /** two who found each other stay together and talk */
  chat(p, q) { const C = this.C; for (const [a, b] of [[p, q], [q, p]]) if (a.crowd !== undefined && !this.tied(a)) C.flow.hold(a.crowd, 14+R()*14, b.x, b.z, MV.talk+1); }
  // ------------------------------------------------------------------ somebody comes
  /** a mother, a cousin, an officer: walks here through the crowd, then f(mind) */
  come(role, m, f) {
    const C = this.C, Q = this.Q, cop = role === 'police', n = C.find(m.x, m.z, cop ? 30 : 13, Q); let b = -1, bd = 1e9; for (let i = 0; i < n; i++) { const a = Q.i[i], d = Math.sqrt(Q.d[i]); if (cop ? C.camp[a] < 2 || /^medical/.test(C.who[a].id) || C.st[a] !== AT || C.busy[a] > C.t : !this.calm(a) || d < 5 || C.fig[a] || C.bi[a] >= 0 || (role === 'mum' ? C.who[a].sex !== 'f' || C.old[a] !== 2 : C.old[a] === 2) || this.minds.has(a)) continue; const w = d+R()*4; if (w < bd) { bd = w; b = a; } }
    if (b < 0) { f(null); return null; } this.call(b, m, () => { const p = this.raise(b, 20), q = p && this.L.of(p); if (!q) { f(null); return; } if (!cop) { q.role = role; q.name = null; q.tags.delete('single'); if (role === 'mum') q.tags.add('old'); } f(q); }, () => f(null)); return null;
  }
  call(a, m, ok, no) { const C = this.C, x = C.px(a), z = C.pz(a), d = Math.hypot(x-m.x, z-m.z) || 1, X = m.x+(x-m.x)/d*1.1, Z = m.z+(z-m.z)/d*1.1; C.flow.send(a, X, Z, Math.atan2(m.x-X, m.z-Z), 0, 40, d > 14); this.way.push({ a, x:X, z:Z, t:0, ok, no }); }
  /** somebody of the other camp, sign in the hand, takes the wrong turning */
  stray(s) {
    const C = this.C, Q = this.Q, P = this.g.player.pos, e = this.g.R.cam.matrixWorld.elements, l = Math.hypot(e[8], e[10]) || 1, fx = -e[8]/l, fz = -e[10]/l, n = C.find(P.x, P.z, 18, Q), T = this.texts(), A = C.ban.A; let b = -1, bd = 1e9; if (C.small || this.way.some(w => w.s) || T.length <= this.own) return false;
    for (let i = 0; i < n; i++) { const a = Q.i[i], d = Math.sqrt(Q.d[i]); if (C.bi[a] < 0 || A[C.bi[a]*BS+7] !== 1 || !this.calm(a) || C.fig[a] || this.minds.has(a)) continue; const f = ((C.px(a)-P.x)*fx+(C.pz(a)-P.z)*fz)/d; if (f > -.1 && d < 9) continue; const w = d+(f > .6 ? 6 : 0)+R()*3; if (w < bd) { bd = w; b = a; } } if (b < 0) return false;
    let x, z, k = 0; do { const w = (R()-.5)*1.1, r = 3+R()*1.2; x = P.x+(fx*Math.cos(w)-fz*Math.sin(w))*r; z = P.z+(fx*Math.sin(w)+fz*Math.cos(w))*r; } while (!C.open(x, z) && ++k < 9); if (k > 8) return false;
    const o = C.bi[b]*BS, c = this.own+(R()*(T.length-this.own)|0), [w, h] = C.signs.size[c]; this.guests.push([b, A[o+6], A[o+8], A[o+9], C.t]); A[o+6] = 8+c; A[o+8] = w; A[o+9] = h; C.ban.dirt(C.bi[b]); C.flow.send(b, x, z, Math.atan2(P.x-x, P.z-z), MV.sign+1, 45);
    this.way.push({ a:b, x, z, t:0, s, ok:() => { this.crew(6, x, z); const p = this.raise(b, 20), m = p && this.L.of(p); if (!m || m.act || m.p !== p || p.state !== 'crowd') return; const own = C.ours; m.tags.delete(own); m.tags.add(OTHER[own]); p.camp = OTHER[own]; if (this.L.M.chains.length < this.L.max+1) this.L.start(s, m, null, null); }, no() {} }); return true;
  }
  /** back to the others, with company */
  escort(A) { const C = this.C, p = A.m.p, q = A.to?.p; if (!C || p?.crowd === undefined || q?.crowd === undefined) return; let n = 0, x = 0, z = 0; for (let a = 0; a < C.n && n < 40; a += 7) if (C.camp[a] === 1) { x += C.px(a); z += C.pz(a); n++; } const dx = n ? x/n-q.x : R()-.5, dz = n ? z/n-q.z : R()-.5, d = Math.hypot(dx, dz) || 1; this.g.after(5, () => { if (this.C !== C || q.gone || p.gone) return; let r = Math.min(d, 16); while (r > 3 && !C.open(q.x+dx/d*r, q.z+dz/d*r)) r -= 1.5; const X = q.x+dx/d*r, Z = q.z+dz/d*r, w = Math.atan2(dx, dz); C.flow.send(q.crowd, X, Z, w, C.bi[q.crowd] >= 0 ? MV.sign+1 : 0, 90); if (!this.tied(p)) C.flow.send(p.crowd, X+dz/d*.7, Z-dx/d*.7, w, 0, 6); }); }
  // ------------------------------------------------------------------ it spreads
  /** how much of a show it is: heads turn, a ring opens, telephones go up; quarrels heat the evening, songs and hugs cool it */
  spread(e) {
    const C = this.C; if (!C || !C.inside(e.x, e.z)) return; const v = e.v || KIND[e.kind].v, bad = v[0]*.7+v[2]*.5+v[4]*.5+v[5]*.6, good = v[3]*.4+v[6]*.35+v[9]*.4, s = e.k*(v[7]+v[8]*.4+v[0]*.4+v[5]*.4), T = C.t; this.x = clamp(this.x+e.k*(bad*.05-good*.02), -.12, .3); const H = !C.small && this.g.rally.heat; if (H && bad*e.k > .3) H.x = Math.min(.4, H.x+.02); if (s < .12) return;
    if (s > .3 && T > this.ringT) { this.ringT = T+9; const n = C.find(e.x, e.z, 2, this.Q); for (let i = 0; i < n; i++) { const a = this.Q.i[i]; if (!this.calm(a) || C.fig[a] || this.minds.get(a)?.act) continue; const x = C.px(a), z = C.pz(a), dx = x-e.x, dz = z-e.z, d = Math.hypot(dx, dz) || 1, r = 2+R()*.5, X = e.x+dx/d*r, Z = e.z+dz/d*r; if (C.open(X, Z)) C.flow.send(a, X, Z, Math.atan2(-dx, -dz), R() < .35 ? MV.film+1 : 0, 8+R()*7); } }
    if (T > this.lookT) { this.lookT = T+2.5; const n = C.find(e.x, e.z, 2+s*7, this.Q), role = good > bad ? [MV.clap+1, 0, MV.film+1] : [MV.film+1, 0, MV.arms+1]; for (let i = 0; i < n; i++) { const a = this.Q.i[i]; if (!this.plain(a) || R() > .3+s) continue; const u = R(); C.flow.hold(a, 3+R()*4+s*5, e.x, e.z, u < s*.45 ? role[0] : u < s*.8 ? role[2] : 0); } }
    if (!C.small && bad*e.k > .42 && e.v[4] > .1 && R() < .2+this.heatAt(e.x, e.z)*.5) { const c = this.g.rally.cops; c.order('fight', e.x, e.z); if (R() < .5) c.rush(e.x, e.z, { R:3, secs:16 }); }
  }
  /** nobody who holds something or belongs to a chain */
  plain(a) { const C = this.C; return this.calm(a) && !C.fig[a] && C.role[a] < .5 && C.bi[a] < 0; }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    const C = this.C, F = C?.F; if (F !== this.was) { this.was = F; this.minds.clear(); this.groups.clear(); this.way.length = this.guests.length = 0; this.x = this.spot = 0; this.k = null; } if (!C) return; const T = this.g.people.time, M = this.L.M; this.x *= Math.exp(-dt/80);
    for (const c of M.chains) for (const m of c.who.keys()) { const p = m.p; if (p?.crowd !== undefined && !p.gone && dist2(p.x, p.z, c.x, c.z) < 900) { p.kept = T+2.5; C.busy[p.crowd] = Math.max(C.busy[p.crowd], C.t+2.5); } }
    for (let i = this.way.length-1; i >= 0; i--) { const w = this.way[i]; w.t += dt; const d = dist2(C.px(w.a), C.pz(w.a), w.x, w.z); if (C.st[w.a] === OFF || w.t > 20) { this.way.splice(i, 1); d < 9 && C.st[w.a] !== OFF ? w.ok() : w.no(); } else if (d < .5 || C.st[w.a] === HOLD && d < 2) { this.way.splice(i, 1); w.ok(); } }
    if ((this.t -= dt) > 0) return; this.t = 1.5; const P = this.g.player.pos; for (let i = this.guests.length-1; i >= 0; i--) { const [a, c, w, h, t] = this.guests[i], o = C.bi[a]*BS, A = C.ban.A; if (C.t-t < 60 || C.up[a] || o < 0 || dist2(C.px(a), C.pz(a), P.x, P.z) < 200) continue; A[o+6] = c; A[o+8] = w; A[o+9] = h; C.ban.dirt(C.bi[a]); C.flow.home(a); this.minds.delete(a); this.guests.splice(i, 1); } // unseen the visitor becomes who he was
    const n = C.find(P.x, P.z, 11, this.Q); let gang = 0, own = 0, foe = 0; for (let i = 0; i < n; i++) { const a = this.Q.i[i], c = C.camp[a]; if (c === 0) own++; else if (c === 1) foe++; if (C.fig[a] && /gang|flare/.test(C.hab.get(a)?.F.d.trouble || '')) gang++; } this.spot = (gang ? .14 : 0)+(own > 4 && foe > 4 ? .16 : 0);
    // the squad has come between two who fought: for the rules that is an officer who does something
    const K = this.g.rally.cops; for (const c of M.chains) { if (c.police) continue; const s = K.sq?.find(b => b.state === 'ring' && dist2(b.tx, b.tz, c.x, c.z) < 16), l = K.trio?.find(q => c.who.has(this.L.minds.get(q.p) || this.minds.get(q.p.crowd))); if (!s && !l) continue; c.police = true; const x = l ? l.p.x : s.tx, z = l ? l.p.z : s.tz, cop = this.cop ||= new Mind('police', 'm'); cop.px = x; cop.pz = z; const e = c.log[c.log.length-1], to = l ? this.L.minds.get(l.p) : c.peak?.e.who; if (to?.mind) M.event({ kind:l ? 'arrest' : 'settle', x, z, k:.5, who:cop, to, by:e }); }
  }
}
