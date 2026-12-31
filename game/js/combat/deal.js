// Where guns and toys come from, first part: two people who sell (a table in the afternoon, "Nobody" in a yard at night), and what the player owns after loading. Words, prices and places are in data/deal.js, robbery and the guard's case in holdup.js.
import { THREE } from '../render/shared.js';
import { dampAngle, dist2 } from '../core/util.js';
import { tr } from './status.js';
import { SELLERS, WORD } from '../../data/deal.js';
import { ITEMS, KEYS } from '../../data/weapons.js';
const R = Math.random, any = L => L[R()*L.length|0], QT = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), LIE = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.PI/2);
export class Deals {
  constructor(C) { this.C = C; const g = this.g = C.g; this.t = 0; this.on = {}; this.sig = ''; g.on('spawn', () => this.load()); }
  get save() { return this.g.missions?.save?.d; }
  // ------------------------------------------------------------------ the memory: guns and rounds stay in the saved game
  load() { const d = this.save, A = this.C.arms; if (!d) return; for (const s of ['pistol','smg','shotgun','rifle','special']) A.bag[s].length = 0; for (const [n, mag, am] of d.arms || []) if (ITEMS[n]?.gun) A.give(A.thing(n, { mag, am }), true); this.sig = ''; for (const k in this.on) this.off(k); }
  keep() { const d = this.save, B = this.C.arms.bag; let s = ''; for (const k in B) for (const w of B[k]) if (w.D.gun) s += w.n+w.mag+','+w.am+';'; if (s === this.sig) return; this.sig = s; d.arms = []; for (const k in B) for (const w of B[k]) if (w.D.gun) d.arms.push([w.n, w.mag, w.am]); }
  // ------------------------------------------------------------------ who is there and when
  open(S, h = this.g.sky.hours) { const [a, b] = S.hours; return a < b ? h >= a && h < b : h >= a || h < b; }
  /** nothing of this while a mission runs, at a rally or with the police behind the player */
  get calm() { const g = this.g, M = g.missions; return !!M && !M.run && !M.busy && !M.dark && !(M.quiet > 0) && !g.heat.level && !g.police.scene && !(g.rally?.on && g.rally.crowd.inside(g.player.pos.x, g.player.pos.z, 150)); }
  spot(k, S = SELLERS[k]) { const q = this.save.deal?.[k]; return q && S.at.length ? S.at[q.i%S.at.length] : null; }
  street(p) { const n = this.g.graph.streetAt(p[0], p[1]); return n || ['הכיכר', 'the square']; }
  update(dt) {
    if (dt <= 0) return; for (const k in this.on) this.table(this.on[k]); if ((this.t -= dt) > 0) return; this.t = .5; const g = this.g, d = this.save; if (!d || !g.started || g.state !== 'play') return; this.keep(); for (const k in SELLERS) this.seller(k, SELLERS[k], d);
  }
  seller(k, S, d) {
    const g = this.g, P = g.player.pos, D = d.deal ||= {}, q = D[k], T = d.stats.time, A = this.on[k], open = this.open(S); if (A) { const r = Math.hypot(A.p.x-P.x, A.p.z-P.z); if (A.p.gone || r > 105) this.off(k); else if (!open && r > 14 && !A.left) this.leave(A); return; }
    if (!open || !this.calm || !S.at.length) return; if (!q || T > q.next) { if (T < S.after || g.player.money < S.money || Object.keys(d.done).length < S.done || R() > .05) return; this.write(k, S, D, T); return; }
    if (T < (q.sore || 0)) return; const at = this.spot(k); if (at && dist2(at[0], at[1], P.x, P.z) < 58*58) this.come(k, S, at, q);
  }
  /** the message with the place; from now on he stands there in his hours */
  write(k, S, D, T) { const g = this.g, q = D[k] ||= { i:R()*S.at.length|0, n:0 }; const t = q.n ? S.again : S.sms; if (q.n) q.i++; q.next = T+S.every; q.n++; q.sore = 0; q.seed = R(); const at = this.spot(k), n = this.street(at); g.missions.sms(S.who, { he:t.he.replace('{st}', n[0]), en:t.en.replace('{st}', n[1]) }); if (!g.missions.nav) g.missions.lead({ x:at[0], z:at[1] }, 'deal'); }
  // ------------------------------------------------------------------ the person
  /** a free place to stand near a point, null = none */
  fit(x, z, r = .9) { const g = this.g, P = g.phys, one = (x, z) => { const t = g.city.T(x, z), y = P.floor(x, z, t+1.6, 3.4); if (y === null || Math.abs(y-t) > 1.2) return null; for (let i = 0; i < 8; i++) { const a = i*Math.PI/4, s = Math.sin(a), c = Math.cos(a); if (P.cast(x, y+.55, z, s, 0, c, r) < r || P.cast(x, y+1.35, z, s, 0, c, r) < r) return null; } return y; }; for (let k = 0; k < 7; k++) for (let i = 0; i < (k ? 8 : 1); i++) { const a = i*Math.PI/4+k*.4, X = x+Math.sin(a)*k*1.1, Z = z+Math.cos(a)*k*1.1, y = one(X, Z); if (y !== null) return { x:X, y, z:Z }; } return null; }
  /** the longest free view from a point: in a yard that is where somebody comes from */
  way(f) { let b = 0, l = 0; for (let a = 0; a < 6.28; a += .35) { const d = this.g.phys.cast(f.x, f.y+1, f.z, Math.sin(a), 0, Math.cos(a), 16); if (d > l) { l = d; b = a; } } return b; }
  person(id, at, yaw, o) { const g = this.g, B = g.bodies, av = B.av[id] || B.ready[0]; if (!av.state) B.need([av.id]); const p = g.people.add(av, { state:'stand', keep:true, courage:.55, curious:.2, temper:.35, jay:false, ...o }); p.x = at.x; p.z = at.z; p.y = at.y; p.yaw = yaw; p.own = 'scene'; p.walk = g.people.lib.get('walk_neutral_1', av.sex) || p.walk; return p; }
  come(k, S, at, q) {
    const f = this.fit(at[0], at[1]); if (!f) { q.i++; return; } const Y = at[2] ?? this.way(f), p = this.person(S.av, f, Y), A = this.on[k] = { k, S, p, q, y:Y, t:0, aim:0, sold:0, hi:0 }; let G = S.goods; if (S.tonight) { const n = Math.floor((q.seed ?? R())*G.length); G = G.filter((_, i) => (i-n+G.length)%G.length < S.tonight); } A.goods = G;
    if (S.table) { const T = this.g.things, h = T.item?.('table_round')?.box[4] || .75, s = Math.sin(A.y), c = Math.cos(A.y); A.tab = { x:f.x+s*.72, y:f.y, z:f.z+c*.72, h }; } p.life = { name:S.name, tags:'seller', acts:() => A.left ? [] : [{ id:'deal', he:WORD.hear.he, en:WORD.hear.en, best:98, kind:'talk', k:.1, run:() => { this.offer(A); return 1; } }] }; p.brain = (_, dt) => this.think(A, dt);
  }
  off(k) { const A = this.on[k]; if (!A) return; delete this.on[k]; this.g.missions?.marks.clear('deal:'+k); if (!A.p.gone && !A.left) this.g.people.remove(A.p); }
  /** goes back to being somebody of the street */
  leave(A, run) { if (A.left) return; A.left = true; const g = this.g, p = A.p, P = g.player.pos; A.q.sore = this.save.stats.time+(run ? 1800 : 500); if (g.missions.nav?.key === 'deal') g.missions.lead(null); g.missions.marks.clear('deal:'+A.k); if (p.gone) return; p.life = null; p.brain = null; p.own = null; p.keep = false; p.hold(null); if (p.rag || !p.alive) return; if (run) g.people.flee(p, { x:P.x, z:P.z }, 16); else { p.state = 'walk'; p.edge = null; g.people.attach(p); } }
  say(A, k) { const L = A.S[k]; if (L) this.C.tell(A.p, tr(any(L))); }
  think(A, dt) {
    const g = this.g, C = this.C, p = A.p, S = A.S, P = g.player, D = Math.hypot(P.pos.x-p.x, P.pos.z-p.z), T = g.time; p.v = 0; if (p.hp < 95) { this.leave(A, true); return; } if (S.shy && D < 50 && (g.heat.level > 0 || (A.look = (A.look || 0)-dt) <= 0 && (A.look = 1, g.people.near.some(q => (q.duty || q.squad) && q.alive && Math.hypot(q.x-p.x, q.z-p.z) < 34)))) { this.say(A, 'blue'); this.leave(A); return; }
    const w = C.arms.cur, gun = w?.D.gun && w.D.look !== 'toy'; if (gun && C.guns.on && C.guns.T?.V?.o === p && D < 16) { if ((A.aim += dt) > .45) { this.say(A, 'aimed'); this.leave(A, true); return; } } else A.aim = 0; const to = D < 9 && !P.car ? Math.atan2(P.pos.x-p.x, P.pos.z-p.z) : A.y; p.yaw = dampAngle(p.yaw, to, 5, dt); if (D < 9) p.lookAt(P.pos.x, P.pos.y+1.55, P.pos.z, .6); if (D < 7.5 && !P.car && !A.hi) { A.hi = T; this.say(A, gun ? 'drawn' : 'hello'); p.gesture(S.shy ? 'stop_hand' : 'wave_1', { w:.9 }); if (g.missions.nav?.key === 'deal') g.missions.lead(null); }
    if (D < 60 && !A.hi) g.missions.marks.set('deal:'+A.k, { shape:'arrow', x:p.x, y:(p.y ?? 0)+2.15, z:p.z }); else g.missions.marks.clear('deal:'+A.k); if (A.bye && T > A.bye) this.leave(A); if ((A.t -= dt) <= 0) { A.t = 6+R()*7; if (D > 4) p.act(S.shy ? any(['look_watch','idle_look_around','phone_text']) : any(['arms_crossed','fid_stretch','fan_self','idle_look_around']), { once:true, next:'loco', fade:.4 }); }
  }
  // ------------------------------------------------------------------ buying
  offer(A) {
    const g = this.g, S = A.S, arms = this.C.arms, w = arms.cur; if (w?.D.gun && w.D.look !== 'toy') { this.say(A, 'drawn'); return; } const B = [], add = (l, nis, run) => B.push({ he:`${l.he}, ${nis} ₪`, en:`${l.en}, ₪${nis}`, run }), put = (W, n, k) => ({ he:W.he.replace('{n}', ITEMS[n].he).replace('{k}', k), en:W.en.replace('{n}', ITEMS[n].en).replace('{k}', k) });
    for (const [n, nis, mag, am] of A.goods) { const own = arms.bag[ITEMS[n].slot].find(q => q.n === n), m = S.more[n]; if (!own) add(put(ITEMS[n].free || ITEMS[n].kind === 'spray' ? WORD.thing : WORD.line, n, mag+am), nis, () => this.sell(A, n, nis, mag, am)); else if (m && own.am+own.mag < own.D.max) add(put(ITEMS[n].kind === 'spray' ? WORD.refill : WORD.rounds, n, m[1]), m[0], () => this.sell(A, n, m[0], 0, m[1], true)); }
    g.life.ask([WORD.ask.he, WORD.ask.en], [...B, { ...WORD.no, run:() => { this.say(A, 'bye'); if (S.shy) A.bye = g.time+3.5; } }], { s:18, at:A.p });
  }
  sell(A, n, nis, mag, am, more) {
    const g = this.g, C = this.C, p = A.p, D = ITEMS[n]; if (p.gone || A.left) return; if (!g.life.pay(nis)) { this.say(A, 'poor'); return; } p.gesture('give', { w:.95 }); g.after(.35, () => C.me.act?.('give', { rate:1.3 })); g.after(.95, () => { if (more) { const w = C.arms.bag[D.slot].find(q => q.n === n); if (w) w.am = Math.min(D.max, w.am+am); C.status.arm(); } else C.arms.give(C.arms.thing(n, { mag, am }), true); C.play('ui.pickup', null, .6); this.keep(); g.missions.save.write(); if (!more) g.hud.toast(tr(D.look === 'toy' ? WORD.toy : WORD.bag, { n:tr(D), key:KEYS[g.input.device === 'pad' ? 'pad' : 'letters'].holster }), 5200); }); A.sold++; g.after(1.5, () => { if (!A.left && !p.gone) this.say(A, 'sold'); }); if (A.S.shy && A.sold > 1) A.bye = g.time+6; g.emit('event', { kind:'deal', x:p.x, z:p.z, k:.1, r:5, who:p, to:'player', what:n, tags:A.S.shy ? ['secret'] : ['trade'] });
  }
  // ------------------------------------------------------------------ the table with the toys
  table(A) { const t = A.tab, T = this.g.things, c = this.g.R.cam.position; if (!t || A.left || !T.items || dist2(t.x, t.z, c.x, c.z) > 60*60) return; QT.setFromAxisAngle(UP, A.y); T.put('table_round', t.x, t.y, t.z, QT); A.S.table.forEach((n, i) => { const I = T.item(n); if (!I) return; QT.setFromAxisAngle(UP, A.y+.5+i*2.1).multiply(LIE); T.put(n, t.x+Math.sin(i*2.1+A.y)*.17, t.y+t.h+Math.max(.02, I.box[3]), t.z+Math.cos(i*2.1+A.y)*.17, QT); }); }
}
