// What the hand holds: picking up, putting away, the bag, aiming and throwing. Swinging is done by combat.js, what lies about by loose.js, the numbers are in data/weapons.js.
import { THREE } from '../render/shared.js';
import { HARD } from './aim.js';
import { clamp } from '../core/util.js';
import { Loose } from './loose.js';
import { Wheel } from './wheel.js';
import { tr } from './status.js';
import { ITEMS, AS, LIFT, TXT } from '../../data/weapons.js';
const Q = new THREE.Quaternion(), Q1 = new THREE.Quaternion(), V = new THREE.Vector3(), V1 = new THREE.Vector3(), UP = new THREE.Vector3(0,1,0), SLOTS = ['melee','throw','pistol','smg','shotgun','rifle','special'], NONE = { mat:'plastic' }, BIG = /^(chair|table|stool|sandwich|barrier|crate|box|tyre|flower|gas|jerry|trash|fire)/;
export class Arms {
  constructor(C) { this.C = C; this.g = C.g; this.loose = new Loose(C); this.bag = Object.fromEntries(SLOTS.map(s => [s, []])); this.cur = null; this.near = null; this.scan = 0; this.segs = new Map(); this.wheel = new Wheel(this); }
  /** one single thing: what it is, how much it still stands, how many of them */
  thing(n, o) { const D = ITEMS[n] || NONE; return { n, D, life:D.life ?? 1e9, q:1, tint:undefined, cell:0, ...(D.gun && { mag:D.mag, am:0 }), ...o }; }
  name(w) { return w ? tr(w.D.he ? w.D : TXT.fists) : tr(TXT.fists); }
  /** the part of a thing that hits: two ends and a radius in the space of the hand */
  seg(w) {
    let s = this.segs.get(w.n); if (s) return s; const I = this.g.things?.item(w.n); if (!I) return null; const b = I.box, t = I.tip, d = [b[3]-b[0], b[4]-b[1], b[5]-b[2]].sort((a, c) => a-c), k = w.D.blade ? .55 : .3; s = { a:t.map(v => v*k), b:t, r:clamp(d[1]*.3, .03, .16), len:Math.hypot(...t), ext:Math.max(0, Math.hypot(...t)*.8-.08) }; if (w.D.hand === 'b') { s.a = [t[0], t[1], t[2]*.4]; s.r = .16; } this.segs.set(w.n, s); return s;
  }
  // ------------------------------------------------------------------ in the hand
  /** shows a thing in the hand of somebody, null = empty hand */
  hold(o, w) {
    const me = o === this.g.player, L = me ? o.hero.wear : o.wear, i = L.findIndex(q => q.arm), f = me ? this.C.me : this.C.of(o), a = f.an; if (i >= 0) L.splice(i, 1); f.item = w || null; if (w) { const e = [w.n, w.n === 'bin_lid' ? 'handL' : 'handR', null, w.tint, w.cell || 0]; e.arm = 1; f.held = e; L.push(e); } else f.held = null;
    a.layer('hold', w?.D.hand === 'b' ? 'carry' : null, { mask:'arms', once:false, fade:.15 }); const p = me ? null : o, A = f.at; this.g.emit('weapon', { kind:!w || w.D.look === 'toy' ? null : w.D.look || (w.D.gun ? 'gun' : 'melee'), item:w?.n || null, p, x:A.x, z:A.z }); // a toy frightens nobody
  }
  /** whatever somebody had in the hands falls to the ground */
  empty(p, all) { const T = this.g.things; if (!T?.buf) return; const w = p.f?.item; if (w && all) { this.hold(p, null); if (!w.cord) this.fling(p, w, 1); /* a service pistol hangs on a cord */ } for (let i = p.wear.length-1; i >= 0; i--) { const e = p.wear[i]; if (!/^hand/.test(e[1]) || e.arm || !T.has(e[0])) continue; p.wear.splice(i, 1); this.fling(p, this.thing(AS[e[0]] || e[0], { tint:e[3], cell:e[4] || 0 }), 1.2); } if (p.arms) p.hold(null); }
  /** where the grip sits on the bone of the hand: turn and shift (bodies.js keeps it in the space of the rest pose) */
  mount(sk, sex, side = 'handR') { const k = side+sex, M = this.mounts ||= {}; if (M[k]) return M[k]; const B = this.g.bodies, U = B.pu, i = B.att[k], b = U.uBn.value[i], q = U.uAq.value[i], t = U.uAt.value[i], r = sk.bind, o = b*7, c = new THREE.Quaternion(-r[o], -r[o+1], -r[o+2], r[o+3]); return M[k] = { b:o, q:new THREE.Quaternion(q.x, q.y, q.z, q.w).premultiply(c), t:new THREE.Vector3(t.x-r[o+4], t.y-r[o+5], t.z-r[o+6]).applyQuaternion(c) }; }
  /** place and turn of the thing in the hand, in the world */
  inHand(f, out = V, turn = Q, side = 'handR') { const a = f.an, M = this.mount(a.sk, a.sex, side), b = M.b, G = a.G, A = f.at; Q1.set(G[b], G[b+1], G[b+2], G[b+3]); out.copy(M.t).applyQuaternion(Q1); out.x += G[b+4]; out.y += G[b+5]; out.z += G[b+6]; turn.copy(M.q).premultiply(Q1); Q1.setFromAxisAngle(UP, A.yaw); out.multiplyScalar(f.s).applyQuaternion(Q1); out.x += A.x; out.y += A.y; out.z += A.z; turn.premultiply(Q1); return out; }
  /** lets go of a thing with a little push */
  fling(o, w, v = 1) { const f = o === this.g.player ? this.C.me : this.C.of(o), A = f.at, p = this.inHand(f), s = Math.sin(A.yaw), c = Math.cos(A.yaw); return this.loose.toss(w, p.x, p.y, p.z, Q, [s*v+(o.vx || 0)*.5, .6, c*v+(o.vz || 0)*.5], [Math.random()*4-2, Math.random()*3, Math.random()*4-2]); }
  /** a hit costs the thing something; in the end it breaks, a bottle leaves a sharp neck */
  wear(f, w, k = 1) {
    if ((w.life -= k) > 0) return; const D = w.D, p = this.inHand(f), F = this.g.particles, t = w.tint || this.g.things.item(w.n)?.tint, into = D.into; if (D.mat === 'glass') { F.emit('glass', p.x+Math.sin(f.at.yaw)*.12, p.y+.12, p.z+Math.cos(f.at.yaw)*.12, 20, [Math.sin(f.at.yaw)*1.6, .9, Math.cos(f.at.yaw)*1.6], 2.2, { c:D.c, size:.42, w:.12, h:.14, fall:1.1 }); this.C.play('break.bottle', f, .9); this.C.remark('fight_bottle', f.at.x, f.at.z, 9, null, 25); } else { F.emit('splinter', p.x, p.y+.1, p.z, 14, [Math.sin(f.at.yaw)*1.4, 1, Math.cos(f.at.yaw)*1.4], 1.7, { fall:1.1, c:t }); this.C.play(D.snd === 'chair' ? 'break.chair' : 'break.wood', f, .8); }
    if (!f.me) { this.hold(f.o, into ? this.thing(into, { tint:w.tint }) : null); return; } if (w.q > 1) { w.q--; w.life = D.life; } else { for (const s of SLOTS) { const i = this.bag[s].indexOf(w); if (i >= 0) this.bag[s].splice(i, 1); } } this.cur = into ? this.thing(into, { tint:w.tint }) : w.q > 1 ? w : null; this.hold(this.g.player, this.cur); this.C.status.arm?.();
  }
  // ------------------------------------------------------------------ the player's bag
  get any() { if (this.cur) return true; for (const s of SLOTS) if (this.bag[s].length) return true; return false; }
  get list() { const L = [null]; for (const s of SLOTS) L.push(...this.bag[s]); if (this.cur && !L.includes(this.cur)) L.push(this.cur); return L; }
  /** takes something: into the hand, and into the bag if it fits there */
  give(w, quiet) {
    if (typeof w === 'string') w = this.thing(AS[w] || w); const D = w.D, S = this.bag[D.slot]; if (D.stack || D.gun) { const e = S?.find(q => q.n === w.n) || D.stack && this.cur?.n === w.n && this.cur; if (e) { if (D.gun) { e.am = Math.min(D.max, e.am+w.am+w.mag); if (!quiet) this.equip(e); } else { e.q = Math.min(D.stack, e.q+w.q); if (!quiet) this.equip(e); } return e; } }
    if (this.cur && !this.stays(this.cur)) this.drop(); if (this.stays(w)) { if (D.slot === 'melee' && S.length >= 4) this.lay(S.shift()); S.push(w); } if (!quiet || !this.stays(w)) this.equip(w); return w;
  }
  stays(w) { return !!(w.D.keep || w.D.stack || w.D.gun); }
  lay(w) { const P = this.g.player; if (w === this.cur) this.equip(null); this.loose.lay(w, P.x-Math.sin(P.yaw)*.5, P.z-Math.cos(P.yaw)*.5, P.yaw+1, { lie:true }); }
  /** changes what is in the hand; things that fit nowhere are put down */
  equip(w) {
    const was = this.cur, P = this.g.player, f = this.C.me; if (was === w || w && this.C.alarm?.hush(w)) return; if (was && !this.stays(was) && was.life > 0 && was.q > 0) this.fling(P, was, .5); this.cur = w; f.wish = null; if (!P.car && !P.hero.rag) { const n = w ? this.stays(w) && 'draw' : was?.D.gun && this.stays(was) && 'holster'; if (n) f.an.layer('hand', n, { mask:'armR', once:true, fade:.08, restart:true, rate:1.25 }); } if (w?.D.gun) this.C.guns.drawn(w); this.hold(P, null); if (w) { const show = () => { if (this.cur === w) this.hold(P, w); }; if (this.stays(w)) this.g.after(.12, show); else show(); } this.C.play(w ? 'ui.equip.'+(w.D.gun ? 'gun' : 'hand') : 'ui.tick', null, .5); this.C.status.arm?.();
  }
  /** one of a stack is used up, or the thing is broken */
  spend(w) { if (--w.q > 0) { w.life = w.D.life ?? 1e9; this.hold(this.g.player, null); this.g.after(.28, () => { if (this.cur === w) this.hold(this.g.player, w); }); this.C.status.arm?.(); return; } this.forget(w); }
  forget(w) { for (const s of SLOTS) { const i = this.bag[s].indexOf(w); if (i >= 0) this.bag[s].splice(i, 1); } if (this.cur === w) { w.q = 0; this.equip(this.bag[w.D.slot]?.find(q => q !== w && w.D.slot === 'throw') || null); } }
  drop() { const w = this.cur; if (!w) return; const P = this.g.player; if (w.D.stack && w.q > 1) { w.q--; this.fling(P, { ...w, q:1 }, 1); this.C.status.arm?.(); return; } this.fling(P, w, 1); w.q = 0; const q = w; this.forget(q); }
  /** hospital or arrest: weapons are gone */
  lose() { for (const s of SLOTS) this.bag[s].length = 0; if (this.cur) { this.cur.q = 0; this.equip(null); } }
  /** next thing with the mouse wheel */
  next(d) { const L = this.list, i = L.indexOf(this.cur); this.equip(L[(i+d+L.length)%L.length]); }
  // ------------------------------------------------------------------ picking up
  /** the best thing within reach: on the ground, wreckage, furniture that can be lifted */
  find() {
    const g = this.g, P = g.player, y = P.y, fx = Math.sin(P.yaw), fz = Math.cos(P.yaw), T = g.things; if (!T?.buf) return null; let b = null, bs = 1.75; const see = (x, z, h, o) => { const dx = x-P.x, dz = z-P.z, d = Math.hypot(dx, dz); if (d > 1.7 || Math.abs(h-y) > 1.4) return; const s = d-(d > .3 ? (dx*fx+dz*fz)/d*.6 : .4); if (s < bs) { bs = s; b = o; } };
    for (const e of this.loose.list) if (!e.fly && !e.hide) see(e.x, e.z, e.y, e); for (const d of g.breakables.live) if (LIFT[d.brk] && d.t > .4) { const t = d.b.translation(); see(t.x, t.z, t.y, { x:t.x, y:t.y, z:t.z, wreck:d, n:LIFT[d.brk], c:d.c }); }
    const a0 = Math.floor((P.x-2)/64), a1 = Math.floor((P.x+2)/64), b0 = Math.floor((P.z-2)/64), b1 = Math.floor((P.z+2)/64); for (let i = a0; i <= a1; i++) for (let j = b0; j <= b1; j++) { const c = g.phys.scells.get(i*4096+j); if (c) for (const e of c.l) { const n = !e.off && LIFT[e.o.brk]; if (!n || Math.abs(e.a[0]-P.x) > 1.8 || Math.abs(e.a[2]-P.z) > 1.8) continue; see(e.a[0], e.a[2], e.a[1]-.4, { x:e.a[0], y:e.a[1]-.4, z:e.a[2], fix:e, n, c:e.o.K.items[e.o.i]?.c }); } } return b;
  }
  /** key E: takes what is near; true = something is being picked up */
  grab() {
    const e = this.near, C = this.C, f = C.me, P = this.g.player; if (!e || f.busy) return false; const low = (e.w ? e.y-P.y : .5) < .45; f.act('pickup', { rate:low ? 2 : 2.5, at:.52, face:[e.x, e.z], fn:() => { const w = this.take(e); if (w) { this.give(w); C.play('ui.pickup', null, .5); C.play('grab', f, .5); } } }); this.near = null; return true;
  }
  /** removes a thing from the world and returns it */
  take(e) {
    const g = this.g; if (e.w) { if (e.off) return null; this.loose.gone(e); if (e.place && !this.loose.list.some(q => q.place === e.place)) this.loose.known.set(e.place, 2); return e.w; } const tint = /chair_plastic/.test(e.n) && e.c ? e.c.slice(0, 3) : undefined; if (e.wreck) { const i = g.breakables.live.indexOf(e.wreck); if (i < 0) return null; g.breakables.kill(e.wreck); g.breakables.live.splice(i, 1); return this.thing(e.n, { tint }); }
    const q = e.fix; if (q.off) return null; g.phys.drop(q); g.people.upset(q.a[0], q.a[2]); g.fields.hide(q.o.K, q.o.i); this.loose.known.set(q, 2); return this.thing(e.n, { tint });
  }
  // ------------------------------------------------------------------ throwing
  /** where a throw goes: at = fighter (his chest, a little ahead of where he runs), point, or nothing = where the player looks */
  goal(p, w, at) {
    const q = this.to ||= { x:0, y:0, z:0, far:false }; if (at?.at) { const A = at.at, o = at.o, C = at.caps(), d = Math.hypot(A.x-p.x, A.z-p.z)/w.D.fly, v = at.me ? 0 : (o.v || 0)*d, y = o.yaw || 0; q.x = (C[7]+C[10])/2+(at.me ? (o.vx || 0)*d : Math.sin(y)*v); q.y = (C[8]+C[11])/2; q.z = (C[9]+C[12])/2+(at.me ? (o.vz || 0)*d : Math.cos(y)*v); q.far = false; return q; }
    const t = at || this.C.aim.point(this.reach(w)); q.x = t.x; q.y = t.y; q.z = t.z; q.far = !!t.far; return q;
  }
  /** velocity that carries a thing from p to t with speed v (flat way), or as far as it goes */
  arc(p, t, v, out) { if (t.far) { const A = this.C.aim, y = Math.min(.95, A.dy+.09), h = Math.hypot(A.dx, A.dz) || 1, k = Math.sqrt(1-y*y)*v/h; out[0] = A.dx*k; out[1] = y*v; out[2] = A.dz*k; return out; } const dx = t.x-p.x, dz = t.z-p.z, h = t.y-p.y, d = Math.hypot(dx, dz) || .01, g = 9.81, v2 = v*v, D = v2*v2-g*(g*d*d+2*h*v2), a = D >= 0 ? Math.atan2(v2-Math.sqrt(D), g*d) : Math.PI/4, k = Math.cos(a)*v; out[0] = dx/d*k; out[1] = Math.sin(a)*v; out[2] = dz/d*k; return out; }
  /** may the thing in the hand be thrown with the right button? */
  lobs(w = this.cur) { return !!w && !!w.D.fly && !w.D.keep; }
  /** starts the throw: at = point or person that is meant */
  throwAt(o, w, at) {
    const me = o === this.g.player, f = me ? this.C.me : this.C.of(o), two = w.D.hand === 'b' || BIG.test(w.n), n = two ? 'throw_2h' : 'throw', T = two ? .66 : .5; if (f.hand) return false; f.hand = { t:0, at:(T-(two ? .30 : .16))/1.35, end:(two ? 1.05 : .85)/1.35, fn:() => this.release(o, w, at) }; this.C.hands.add(f); f.an.layer('hold', null); f.an.layer('hand', n, { mask:'upper', once:true, fade:.07, restart:true, rate:1.35, at:two ? .30 : .16 }); if (me) this.g.after(.05, () => this.C.voice('effort', f, .4)); return true;
  }
  release(o, w, at) {
    const g = this.g, me = o === g.player, f = me ? this.C.me : this.C.of(o); if (f.item !== w || f.lying) return; const p = this.inHand(f), v = this.arc(p, this.goal(p, w, at), w.D.fly, [0,0,0]); if (!me) { const k = .06+.05*(1-(o.courage || .5)); v[0] *= 1+(Math.random()-.5)*k*2; v[1] *= 1+(Math.random()-.5)*k*2; v[2] *= 1+(Math.random()-.5)*k*2; }
    const s = Math.sin(f.at.yaw), c = Math.cos(f.at.yaw), big = BIG.test(w.n) ? 3 : 9; this.loose.toss({ ...w, q:1 }, p.x+s*.12, p.y, p.z+c*.12, Q, v, [c*big, Math.random()*2-1, -s*big], me ? 'player' : o); if (me && at?.at && this.loose.list.length) { const e = this.loose.list[this.loose.list.length-1]; if (e.fly) e.fly.to = at.o; } this.C.play('swing.light', f, .5); f.tense = Math.max(f.tense, 1.5); if (me) { this.spend(w); g.people.stim('fight', f.at.x, f.at.z, 9, null, .5); } else this.hold(o, null);
  }
  // ------------------------------------------------------------------ frame by frame
  /** on foot, before the fight looks at its buttons */
  control(dt, len = 0, way = 0) {
    const g = this.g, I = g.input, f = this.C.me, P = g.player, w = this.cur, W = this.wheel, busy = g.missions?.busy; if (busy) W.shut(); else if (I.press('weapon')) { if (W.open) W.shut(); else W.show(); } else if (W.open && !I.glass && !I.is('weapon')) W.shut(true); if (W.open) { W.step(dt); f.wish = null; I.mbHit[0] = I.mbHit[2] = 0; }
    if ((this.scan -= dt) <= 0) { this.scan = .12; this.near = this.find(); } if (!busy && !W.open) { if (I.press('drop') && !f.hand) { if (this.C.police.near) this.C.police.force.surrender(); else if (w && !f.mv) this.drop(); } if (I.wheel && !P.aiming && this.list.length > 1) this.next(I.wheel > 0 ? 1 : -1); }
    { const l = f.an.layer2('lob', this.lob && !f.hand ? w.D.hand === 'b' || BIG.test(w.n) ? 'throw_2h' : 'throw' : null, .1); if (l && this.lob) { l.t = /2h/.test(l.c.name) ? .30 : .16; l.rate = 1e-4; } }
    this.lob = this.lobs() && I.is('guard') && !busy && !W.open && f.stun <= 0 && !f.mv; if (this.lob) { const A = this.C.aim, q = A.blind ? A.lock(dt, this.reach(w)*.8, !P.aiming, len, way) : null; if (!P.aiming && A.thumb) A.snap(this.reach(w)*.8); P.aiming = true; const F = this.mark = q || A.line().near(this.reach(w), .5, .035); if (F) f.foe = F; if (I.press('hit') && !f.hand) this.throwAt(P, w, F); } else if (P.aiming && !this.C.guns?.on) P.aiming = false;
  }
  reach(w) { return w.D.fly*w.D.fly/9.81+3; }
  /** the way a thing will fly, as dots, and a ring where it comes down */
  path() {
    const w = this.cur, on = this.lob && w && !this.C.me.hand; if (!on) { if (this.dots) this.dots.visible = this.ring.visible = false; return; } if (!this.dots) { const m = new THREE.MeshBasicMaterial({ color:0xffe9b0, transparent:true, opacity:.92, depthWrite:false, fog:false }); this.dots = new THREE.InstancedMesh(new THREE.SphereGeometry(.034, 8, 6), m, 30); this.dots.frustumCulled = false; this.ring = new THREE.Mesh(new THREE.RingGeometry(.20, .26, 32).rotateX(-Math.PI/2), m); for (const o of [this.dots, this.ring]) { o.renderOrder = 5; this.g.R.scene.add(o); } this.m4 = new THREE.Matrix4(); }
    const P = this.inHand(this.C.me), F = this.mark?.alive ? this.mark : null, v = this.arc(P, this.goal(P, w, F), w.D.fly, this.vv ||= [0,0,0]), s = .05; let x = P.x, y = P.y, z = P.z, vy = v[1], n = 0, end = null; for (let i = 0; i < 60 && n < 30; i++) { const nx = x+v[0]*s, ny = y+vy*s-.5*9.81*s*s, nz = z+v[2]*s, d = Math.hypot(nx-x, ny-y, nz-z), h = i > 1 ? this.g.phys.castN(x, y, z, (nx-x)/d, (ny-y)/d, (nz-z)/d, d, HARD) : null; if (F && (F.at.x-nx)**2+(F.at.z-nz)**2 < .12) break; if (h) { const k = h.timeOfImpact/d; end = [x+(nx-x)*k, y+(ny-y)*k, z+(nz-z)*k, h.normal]; break; } x = nx; y = ny; z = nz; vy -= 9.81*s; if (i%2) { const c = this.g.R.cam.position, q = clamp(Math.hypot(x-c.x, y-c.y, z-c.z)*.24, .55, 4); this.m4.makeScale(q, q, q).setPosition(x, y, z); this.dots.setMatrixAt(n++, this.m4); } }
    this.dots.count = n; this.dots.instanceMatrix.needsUpdate = true; this.dots.visible = n > 0; this.ring.visible = !!end; if (end) { this.ring.position.set(end[0]+end[3].x*.02, end[1]+end[3].y*.02, end[2]+end[3].z*.02); this.ring.quaternion.setFromUnitVectors(UP, V1.set(end[3].x, end[3].y, end[3].z)); }
  }
  /** is a thing on the ground nearer than what the place offers (a seller, a seat, a lift)? */
  first() { return !!this.near && !this.g.inside?.at?.strip; }
  hint() { const e = this.near; if (!e || this.C.me.busy || this.g.player.aiming) return null; return [['E', tr(TXT.grab, { n:tr(ITEMS[e.w ? e.w.n : e.n] || TXT.fists) })]]; }
  update(dt) { this.loose.update(dt); this.path(); }
}
