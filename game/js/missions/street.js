// Steps for the pavement: a sofa that two people carry, a parking space that is kept with the body, a car that has to go into it.
import { clamp, wrap, dist2 } from '../core/util.js';
import { t } from '../core/i18n.js';
import { KIND } from './steps.js';
import { COL } from './marks.js';
import { Actor } from './actors.js';
const still = P => !P.car && !P.seq && P.alive && !P.hero.rag && !P.up, any = L => L[Math.floor(Math.random()*L.length)], sin = Math.sin, cos = Math.cos, PI = Math.PI;
/** from the player to the middle of the sofa, half its length */
const REACH = 1.40, HALF = .99;
/** how far the long thing can go in a direction before something solid is in the way (never more than top); measured from the player */
function room(g, x, z, yaw, top) { const s = sin(yaw), c = cos(yaw), y = g.city.T(x, z); let b = top; for (const [o, h] of [[0, .50], [-.44, .62], [.44, .62], [0, 1.15]]) { const d = g.phys.cast(x+s*.55+c*o, y+h, z+c*.55-s*o, s, 0, c, top-.55); if (d < Infinity) b = Math.min(b, d+.55); } return b; }
/** a free way of so many metres from a point, away from the camera if possible */
export function comes(g, x, z, r) { const back = g.rig.yaw+PI; let b = null, bk = -1; for (let i = 0; i < 14; i++) { const a = back+(i%2 ? 1 : -1)*Math.ceil(i/2)*.42, X = x+sin(a)*r, Z = z+cos(a)*r, T = g.city.T(x, z); if (Math.abs(g.city.T(X, Z)-T) > .8) continue; const d = g.phys.cast(x, T+1, z, sin(a), 0, cos(a), r), k = Math.min(d, r)-i*.25; if (k > bk) { bk = k; b = d >= r ? [X, Z, a+PI] : [x+sin(a)*Math.max(1.5, d-.8), z+cos(a)*Math.max(1.5, d-.8), a+PI]; } if (d >= r) break; } return b; }
Object.assign(KIND, {
  /** two carry a sofa: the player behind, the other one in front and backwards. E lifts it and puts it down; the arms get tired, and whenever it stands on the pavement somebody sits down on it.
      thing, with, to, r, tire: seconds in the arms, v: speed 0..1, tells: [[metres left, lines]], bump: [lines], drop: [lines], sit: [{ who, lines, up }], pass: [lines of people who have to step aside] */
  haul:{
    start(m, s) { m.film = null; const a = m.A[s.thing]; m.hl = { up:false, Y:a.yaw+PI/2, grip:1, n:0, wait:0, bl:0, hit:0, said:new Set(), k:0, lift:0, left:0, pas:0, first:1 }; m.A[s.with].stay(null); },
    stop(m, s) { if (m.hl?.up && m.A[s.thing]) this.down(m, s); else if (m.hl?.up) m.g.player.hero.an.layer('arms', null, { mask:'arms', fade:.25 }); /* given up: the things are gone already */ m.g.player.heavy = 0; m.load = null; m.ms.panel.unstat('grip'); m.ms.marks.clear('r:goal'); m.ms.marks.clear('a:sofa'); m.hl = null; },
    /** the two ends: where one stands who holds it */
    ends(m, s) { const a = m.A[s.thing], h = m.hl, q = d => [a.x-sin(h.Y)*REACH*d, a.z-cos(h.Y)*REACH*d]; return [q(1), q(-1)]; },
    up(m, s) {
      const g = m.g, P = g.player, h = m.hl, a = m.A[s.thing], b = m.A[s.with]; let [e, f] = this.ends(m, s); if (dist2(P.x, P.z, f[0], f[1]) < dist2(P.x, P.z, e[0], e[1])) { h.Y = wrap(h.Y+PI); [e, f] = [f, e]; }
      if (a.box) { g.phys.drop(a.box); a.box = null; } h.up = true; h.lift = .5; h.from = [P.pos.x, P.pos.z, b.p.x, b.p.z, a.y]; m.load = s.thing; P.hero.an.layer('arms', 'carry', { mask:'arms', fade:.3 }); P.hero.an.play('pickup', { fade:.12, rate:1.5, next:'loco' }); b.mode = 'led'; b.p.act(null, { fade:.2 }); b.p.hold('carry'); g.sound.play('cloth_2', { vol:.5 }); if (h.first) { h.first = 0; } else if (!m.ms.talk.busy && s.again) m.ms.talk.say([s.again[h.k++%s.again.length]]);
    },
    down(m, s, hard) {
      const g = m.g, P = g.player, h = m.hl, a = m.A[s.thing], b = m.A[s.with]; h.up = false; h.wait = 0; h.guest = null; m.load = null; P.heavy = 0; P.hero.an.layer('arms', null, { mask:'arms', fade:.25 }); a.o.rotation.set(0, a.yaw, 0); a.set(); if (b?.p) { b.p.hold(null); b.p.act(null, { fade:.25 }); b.stay(null); if (!hard) b.act('fid_stretch'); }
      g.sound.play(hard ? 'crate_break_1' : 'hit_wood_1', { x:a.x, y:a.y, z:a.z, vol:hard ? .9 : .5, rate:hard ? .7 : .6 });
    },
    tick(m, s, dt) {
      const g = m.g, P = g.player, ms = m.ms, h = m.hl, a = m.A[s.thing], b = m.A[s.with], p = P.pos, to = m.at(s.to); if (m.film === 'done') return !ms.talk.busy; const left = Math.hypot(to.x-a.x, to.z-a.z); h.left = left;
      ms.panel.stat('grip', { label:'m_arms', v:h.grip, col:h.grip < .3 ? '#ff6a4d' : '#ffb52e', warn:h.grip < .2 }); m.ring(to, { r:1.9, h:1.3 }); m.way(to);
      if (h.up && !still(P)) { this.down(m, s, true); return false; }
      if (h.up && h.lift > 0) { // both take their ends
        h.lift -= dt; const k = 1-clamp(h.lift/.5), e = this.ends(m, s), q = h.from; P.heavy = .02; P.place(q[0]+(e[0][0]-q[0])*k, q[1]+(e[0][1]-q[1])*k, h.Y); b.p.x = q[2]+(e[1][0]-q[2])*k; b.p.z = q[3]+(e[1][1]-q[3])*k; b.p.yaw = h.Y+PI; a.o.position.y = a.y+.30*k; if (h.lift <= 0) { P.yaw = h.Y; } return false;
      }
      if (h.up) {
        const I = g.input.move(), l = Math.hypot(I[0], I[1]), dir = Math.atan2(-I[0], I[1])+g.rig.yaw, f = cos(wrap(dir-h.Y)), TOP = REACH*2+.34, now = room(g, p.x, p.z, h.Y, TOP+.5), shut = now < TOP; let turned = 0;
        // it turns slowly, and only where there is room for it; backwards it follows like a trailer
        if (l > .1) { const want = f > -.35 ? wrap(dir-h.Y) : wrap(dir+PI-h.Y), st = clamp(want, -(f > -.35 ? 1.05 : .5)*dt, (f > -.35 ? 1.05 : .5)*dt), n = room(g, p.x, p.z, h.Y+st, TOP+.5); if (n > TOP || n >= now-.01) { h.Y = wrap(h.Y+st); turned = Math.abs(st)/dt; } else h.bl += dt*.5; }
        const push = l > .1 && f > .15; P.heavy = shut && push ? .02 : (s.v || .62)*(f < -.35 ? .75 : 1)*(turned > .8 ? .7 : 1); P.yaw = h.Y;
        if (shut && push) { h.bl += dt; if (P.speed > .75 && h.hit <= 0) { h.hit = 1.4; h.grip -= .10; m.F.knocks = (m.F.knocks || 0)+1; g.sound.play('hit_wood_1', { x:a.x, y:a.y+.5, z:a.z, vol:.7 }); if (!ms.talk.busy) ms.talk.say([s.bump[h.k++%s.bump.length]]); } } else if (l > .1 && turned < .2 && Math.hypot(p.x-(h.lx ?? 1e9), p.z-(h.lz ?? 0)) < .2*dt) h.bl += dt; /* backwards against a wall */ else h.bl = Math.max(0, h.bl-dt*2); h.lx = p.x; h.lz = p.z; h.hit -= dt;
        const moving = P.speed > .25; h.st = (h.st || 0)+P.speed*dt; const w = sin(h.st*3.4)*.012, s0 = sin(h.Y), c0 = cos(h.Y); a.x = p.x+s0*REACH; a.z = p.z+c0*REACH; a.yaw = h.Y-PI/2; a.y = p.y; a.o.position.set(a.x, p.y+.30+Math.abs(w), a.z); a.o.rotation.set(w, a.yaw, w*.8); b.p.x = p.x+s0*REACH*2; b.p.z = p.z+c0*REACH*2; b.p.yaw = h.Y+PI; const back = moving && f > -.35 ? 'walk_back' : null; if (h.clip !== (moving ? back || 'fwd' : 'st')) { h.clip = moving ? back || 'fwd' : 'st'; b.p.act(back, { fade:.25, loop:true }); } b.v = b.p.v = moving && !back ? P.speed : 0;
        // whoever stands there steps aside
        h.pas -= dt; for (const q of g.people.near) { if (q === b.p || q.rag || q.state === 'sit') continue; const dx = q.x-p.x, dz = q.z-p.z, u = dx*s0+dz*c0, v = dx*c0-dz*s0; if (u < .4 || u > REACH*2+.9 || Math.abs(v) > .85) continue; g.people.nudge(q, c0*(v < 0 ? -1 : 1)*1.7*dt, -s0*(v < 0 ? -1 : 1)*1.7*dt); if (moving && h.pas <= 0 && !ms.talk.busy && s.pass && Math.random() < .5) { h.pas = 16; q.speak?.(t({ he:any(s.pass)[0], en:any(s.pass)[1] }), 2600); } else if (h.pas <= 0) h.pas = 2; }
        h.grip -= dt/((s.tire || 34)*(2-m.ease))*(moving ? 1 : .55); for (const [n, L] of s.tells || []) if (left < n && !h.said.has(n) && !ms.talk.busy) { h.said.add(n); ms.talk.say(L); break; }
        const end = Math.min(left, Math.hypot(to.x-p.x, to.z-p.z)+.3, Math.hypot(to.x-b.p.x, to.z-b.p.z)+.3), r = s.r || 2.3; h.nr = end < r+1.7 ? (h.nr || 0)+dt : 0; if (end < r || h.nr > 2.2) { /* one end is there, or it has stood before the door for two seconds and goes no further: that will do */ this.down(m, s); m.film = 'done'; ms.marks.clear('r:goal'); g.route = null; return false; }
        if (h.grip <= 0) { h.grip = .02; m.F.drops = (m.F.drops || 0)+1; this.down(m, s, true); if (s.drop) { ms.talk.stop(); ms.talk.say([s.drop[(m.F.drops-1)%s.drop.length]]); } return false; }
        m.goal(h.bl > 2 ? 'm_haulback' : h.grip < .28 ? 'm_haultired' : s.goal); m.tip = [['E', t('m_putdown')]]; if (m.use()) this.down(m, s); return false;
      }
      // it stands on the pavement: the arms rest, and a sofa never stays empty for long
      h.grip = Math.min(1, h.grip+dt/3.6); h.wait += dt; const q = h.guest, G = q && m.A[q.k], seat = o => { const y = a.yaw; return { x:a.x+cos(y)*o+sin(y)*.10, y:a.y+.02, z:a.z-sin(y)*o+cos(y)*.10, yaw:y }; };
      if (!q && s.sit?.[h.n] && h.wait > 1.4 && left > 7) { const w = s.sit[h.n], c = comes(g, a.x, a.z, 9); h.n++; if (c) { const k = 'guest'+h.n; m.spawn({ [k]:{ who:w.who, at:c, fixed:1 } }); const e = seat(w.o ?? .42), A = m.A[k]; h.guest = { k, w, st:0 }; A.go(e.x+sin(a.yaw)*.55, e.z+cos(a.yaw)*.55, { direct:true, v:2.1, then:() => { const h = m.hl; if (!h || h.up || h.guest?.k !== k || m.A[k] !== A) return; h.guest.st = 1; A.sitOn(e); m.F.sat = (m.F.sat || 0)+1; ms.talk.stop(); ms.talk.say(w.lines); } }); } }
      if (q && !G) h.guest = null; if (q && G && q.st === 0 && h.wait > 14) { q.st = 3; m.free(q.k); h.guest = null; }
      if (q?.st === 1) { m.arrow(q.k, COL.goal); m.goal('m_sat'); if (m.dist(a) > 3.2 || !still(P)) return false; m.tip = [['E', t('m_shoo')]]; if (!m.use()) return false; q.st = 2; ms.marks.clear('a:'+q.k); ms.talk.stop(); ms.talk.say(q.w.up, () => { const h = m.hl; if (!h || h.guest !== q) return; const A = m.A[q.k]; if (A?.p) { A.p.state = 'stand'; A.pose(null); const c = comes(g, A.x, A.z, 7) || [A.x+2, A.z+2]; A.go(c[0], c[1], { direct:true, v:1.5 }); } g.after(2.5, () => m.A[q.k] === A && m.free(q.k)); h.guest = null; h.wait = -6; }); return false; }
      if (q?.st === 2) return false; const [e, f] = this.ends(m, s), d = Math.min(Math.hypot(e[0]-p.x, e[1]-p.z), Math.hypot(f[0]-p.x, f[1]-p.z)); m.goal(h.first ? s.goal0 || s.goal : 'm_haulup'); if (m.dist(a) > 4) { ms.marks.set('a:sofa', { shape:'arrow', x:a.x, y:a.y+1.5, z:a.z, col:COL.friend }); m.way(a); } else ms.marks.clear('a:sofa');
      if (d > 1.5 && m.dist(a) > 1.9 || !still(P)) return false; m.tip = [['E', t('m_haullift')]]; if (m.use()) { if (q) { m.A[q.k]?.stay(null); m.free(q.k); h.guest = null; } ms.marks.clear('a:sofa'); this.up(m, s); } return false;
    },
  },
  /** a parking space that is kept with the body: whoever wants in is stopped by standing before his bonnet, then he argues. at: [x, z, yaw] the middle, len, of: [{ who, car, c1, from: 1 | -1 (the end he comes from) | nothing: on foot, ask, ways: [{ t, lines, ok, f }] }], tells: [[number of visitors done, lines]] (not `say`: that is spoken when a step begins) */
  reserve:{
    start(m, s) { m.film = null; m.rs = { i:0, st:'wait', t:2, away:0, said:-1 }; const S = m.at(s.at); clearing(m, S, s.len || 6.4); m.ms.road(S.x, S.z, 95); }, stop(m) { m.ms.marks.clear('r:box'); m.ms.marks.wipe('a:'); m.ms.panel.unstat('space'); if (m.ms.panel.P) m.ms.panel.shut(); m.rs = null; },
    /** place in the space: a metres along it, b metres towards the road */
    pt(S, a, b) { const s = sin(S.yaw), c = cos(S.yaw), r = S.side || 1; return [S.x+s*a+c*b*r, S.z+c*a-s*b*r]; },
    ask(m, s, q) { const ms = m.ms, R = m.rs, ok = () => !m.over && m.s === s && m.rs === R && R.q === q, L = q.ways.filter(w => !R.used.has(w)); ms.panel.choose(L.map(w => t(w.t)), n => { const w = L[n]; R.used.add(w); if (!w.ok) s.wrong?.(m); ms.talk.say(w.lines, () => { if (!ok()) return; if (w.ok) { w.f?.(m); R.st = 'leave'; R.t = 0; } else if (q.car) { R.st = 'push'; R.hold = 0; R.n++; } else this.ask(m, s, q); }); }, t(m.A[R.k]?.C || q.head || '')); },
    tick(m, s, dt) {
      const g = m.g, P = g.player, ms = m.ms, R = m.rs, S = m.at(s.at), L = s.len || 6.4, d = m.dist(S); if (m.film === 'done') return !ms.talk.busy; if (!S.side) { const n = g.graph.nearest(S.x, S.z, undefined, 20); S.side = 1; if (n) { const q = g.graph.at(n.l, n.s, 0); S.side = (q.x-S.x)*cos(S.yaw)-(q.z-S.z)*sin(S.yaw) < 0 ? -1 : 1; } if (Array.isArray(s.at)) { const o = s.at; s.at = { x:o[0], z:o[1], yaw:o[2] || 0, side:S.side }; } }
      ms.marks.set('r:box', { shape:'box', x:S.x, z:S.z, yaw:S.yaw, w:2.3, l:L, h:.55, col:R.st === 'push' && !R.ok ? [1,.35,.18] : [1,.71,.18] }); ms.panel.stat('space', { label:'m_space', text:Math.min(R.i, s.of.length)+'/'+s.of.length });
      if (d > 13 || P.car) { m.way(S); m.goal('m_spaceback'); if ((R.away += dt) > 14) m.fail('m_spacelost'); return false; } R.away = 0; g.route = null; for (const k in R.gone || {}) { const a = m.A[k]; if (!a) delete R.gone[k]; else if ((R.gone[k] += dt) > 6 && m.dist(a) > 34 || R.gone[k] > 22) { m.drop(k); delete R.gone[k]; } }
      if (R.st === 'wait') { m.goal(s.goal); if (R.said !== R.i && !ms.talk.busy) { R.said = R.i; const e = (s.tells || []).find(e => e[0] === R.i); if (e) ms.talk.say(e[1]); } if (ms.talk.busy || (R.t -= dt) > 0) return false; const q = R.q = s.of[R.i]; if (!q) { m.film = 'done'; return false; } R.used = new Set(); R.hold = R.n = 0; R.ok = false; R.k = 'rv'+R.i; const f = q.from || 1;
        if (q.car) { const e = this.pt(S, -f*40, 2.7), o = this.pt(S, -f*(L/2+4.2), 2.6); m.spawn({ [R.k]:{ car:q.car, at:[e[0], e[1], S.yaw+(f > 0 ? 0 : PI)], c1:q.c1, drive:1, name:q.head } }); const a = m.A[R.k]; a.drive([this.pt(S, -f*22, 2.7), o], { raw:1, v:8.5, then:() => { if (m.rs === R && R.q === q) R.st = 'push'; } }); }
        else { const c = comes(g, S.x, S.z, 11); m.spawn({ [R.k]:{ who:q.who, at:c || this.pt(S, -9, -3) } }); m.A[R.k].follow(P.pos, 1.7, 1.9); }
        R.st = 'come'; R.t = 0; return false; }
      const q = R.q, a = m.A[R.k]; if (!a) { R.i++; R.st = 'wait'; R.t = 1; return false; }
      if (R.st === 'come') { m.arrow(R.k, COL.goal); m.goal(q.car ? 'm_carcomes' : s.goal); if (!q.car && m.dist(a) < 2.3 && still(P)) { a.stay(); a.face(P); R.st = 'talk'; ms.talk.say(q.ask, () => { if (!m.over && m.s === s && m.rs === R) this.ask(m, s, q); }); } else if (q.car && (R.t += dt) > 14) { const e = Math.hypot(a.x-S.x, a.z-S.z); if (e < 13) R.st = 'push'; else if (R.t > 26) { /* stuck somewhere in the traffic: the next one */ R.ok = true; R.st = 'leave'; R.t = 0; } } return false; }
      if (R.st === 'push') { // he creeps in; whoever stands before the bonnet stops him
        const f = q.from || 1, v = a.c.v, fx = v ? v.fx : sin(a.yaw), fz = v ? v.fz : cos(a.yaw), dx = P.x-a.x, dz = P.z-a.z, u = dx*fx+dz*fz, w = dx*fz-dz*fx, len = g.look.model(a.c.type).len/2; R.ok = still(P) && u > 0 && u < len+2.3 && Math.abs(w) < 1.75; if (!R.pil || R.pil !== a.pilot) { R.pil = a.drive([this.pt(S, -f*(L/2+.9), 1.5), this.pt(S, -f*1.2, .15), this.pt(S, 0, 0)], { raw:1, v:1.5+.25*R.n, hold:() => R.ok || R.st !== 'push' }); }
        m.arrow(R.k, COL.foe); m.goal('m_block'); const in_ = Math.hypot(a.x-S.x, a.z-S.z); if (in_ < 1.5 || R.pil?.done && in_ < 2.6) { m.fail('m_spacelost'); return false; } if (R.ok) { if (!R.hold) { g.sound.play('horn_'+(1+R.i%4), { x:a.x, y:a.y+1, z:a.z, vol:.6 }); } R.hold += dt; } else R.hold = Math.max(0, R.hold-dt);
        if (R.hold > 1 && !ms.talk.busy) { R.st = 'talk'; ms.marks.clear('a:'+R.k); const go = () => { if (!m.over && m.s === s && m.rs === R) this.ask(m, s, q); }; R.n ? go() : ms.talk.say(q.ask, go); } return false; }
      if (R.st === 'leave') { ms.marks.clear('a:'+R.k); if (!R.t) { R.t = 1; (R.gone ||= {})[R.k] = 0; if (q.car) { const f = q.from || 1; a.drive([this.pt(S, -f*(L/2+1.4), 2.8), this.pt(S, f*4, 2.9), this.pt(S, f*48, 2.7)], { raw:1, v:7.5, end:7 }); if (!R.ok) R.ok = true; } else { const c = comes(g, S.x, S.z, 16) || this.pt(S, -14, -3); a.go(c[0], c[1], { v:1.7 }); } R.i++; R.st = 'wait'; R.t = 3.2; } }
      return false;
    },
  },
  /** a car that goes round the block and has given up looking: stand near its way and wave (E). car, round: corners, v */
  flag:{
    start(m, s) { m.film = null; this.go(m, s); }, stop(m) { m.film = null; m.ms.marks.wipe('a:'); }, go(m, s) { const a = m.A[s.car]; a.drive(s.round, { v:s.v || 6.5, end:4 }); },
    tick(m, s) { const a = m.A[s.car], P = m.g.player, d = m.dist(a); if (m.film) return m.film === 'done'; if (!a.pilot || a.pilot.done) this.go(m, s); m.arrow(s.car, COL.goal); m.way(s.car, { live:1 }); m.goal(s.goal); if (d > 13) return false; m.tip = [['E', t('m_wave')]]; if (!(m.use() || d < 3.4 && a.speed < 1.5)) return false; m.film = 'on'; a.stop(); P.hero.an.play('wave_1', { fade:.15, next:'loco' }); m.g.sound.play('horn_2', { x:a.x, y:a.y+1, z:a.z, vol:.5 }); m.g.route = null; m.g.after(1.4, () => { if (m.s === s) m.film = 'done'; }); return false; },
  },
  /** into the space with the vehicle, between two others. in, at: [x, z, yaw], len, tells: [lines while he waves one in], done: { along, side, turn } */
  parkin:{
    start(m) { m.pk = { t:0, k:0, n:0, b:m.dents || 0 }; }, stop(m) { m.ms.marks.clear('r:box'); m.ms.panel.unstat('space'); m.pk = null; },
    tick(m, s, dt) {
      const v = m.g.player.car?.v, S = m.at(s.at), q = m.pk, ms = m.ms; if (!v) return false; const c = cos(S.yaw), n = sin(S.yaw), dx = v.x-S.x, dz = v.z-S.z, a = Math.abs(dx*n+dz*c), b = Math.abs(dx*c-dz*n), w = Math.abs(sin(wrap(Math.atan2(v.fx, v.fz)-S.yaw))), T = { along:1.0, side:.55, turn:.17, ...s.done }, k = 2-m.ease, near = a < 7 && b < 4, ok = a < T.along*k && b < T.side*k && w < T.turn*k;
      ms.marks.set('r:box', { shape:'box', x:S.x, z:S.z, yaw:S.yaw, w:2.3, l:s.len || 6.4, h:.6, col:ok ? [.3,.9,.42] : [1,.71,.18] }); m.to = S; m.tc = COL.goal; m.way(near ? null : S); m.goal(near && ok ? 'm_stopnow' : s.goal); ms.panel.stat('space', { label:'m_space', text:Math.hypot(dx, dz).toFixed(1)+' '+t('m_metre'), v:Math.max(0, 1-Math.hypot(dx, dz)/8), col:ok ? '#4fd36b' : '#ffb52e' });
      if (near && !ms.talk.busy && (q.t -= dt) < 0 && s.tells?.length) { q.t = 5.5; ms.talk.say([s.tells[q.k++%s.tells.length]]); } q.n = ok && v.speed < .35 ? q.n+dt : 0; return q.n > .7;
    },
  },
});
/** the space is really empty: whatever is parked there by the city goes */
export function clearing(m, S, L) { const C = m.g.cars, out = []; C.nearParked(S.x, S.z, L/2+4, o => { const dx = o.x-S.x, dz = o.z-S.z, a = Math.abs(dx*sin(S.yaw)+dz*cos(S.yaw)), b = Math.abs(dx*cos(S.yaw)-dz*sin(S.yaw)); if (a < L/2+2.2 && b < 2.2 && !o.mission && o !== m.g.player.car) out.push(o); }); for (const o of out) C.remove(o); if (out.length) C.redo = true; }
