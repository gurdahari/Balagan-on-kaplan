// People in the rooms: somebody behind the counter, passers-by who come in, look around, pay and go again, guests who sit. Every room has a Home; index.js calls update.
import { clamp, damp, dampAngle, dist2, wrap, hash } from '../../core/util.js';
import { PropGeo } from '../../actors/bodies.js';
import { GR } from '../../phys/world.js';
import { Dining } from '../dining.js';
import { SAY, TALK, DO } from '../../../data/rooms.js';
import { clothes } from './brand.js';
import * as MALL from '../../../data/mall.js';
import { gendered } from '../../actors/people.js';
import { DESK, RECEPTION } from '../../../data/desk.js';
import { into, out } from './plan.js';
import { share, typeOf } from './firms.js';
import { fullness, isTown, WALKIN, WHO } from '../../../data/town.js';
import { covered } from '../../actors/looks.js';
import { KIPPOT } from '../../../data/rally.js';
import { MIX } from '../../../data/people.js';
const any = L => L[Math.random()*L.length|0], BAGS = [[.86,.84,.79],[.93,.93,.92],[.12,.12,.13],[.70,.16,.15],[.20,.42,.34],[.94,.72,.24]];
/** kinds of data/mall.js that speak for a kind of room */
const LIKE = { market:'market', clothes:'fashion', shoes:'shoes', sport:'sport', cosmetics:'cosmetics', electro:'tech', optic:'optic', jewels:'jewel', flowers:'flowers', books:'books', toys:'toys', home:'home', hair:'salon', bank:'bank', pharm:'pharmacy', gym:'gym', greens:'greens', deli:'deli', fish:'fish', butcher:'meat', nuts:'nuts', wineshop:'wine', wine:'wine', bar:'any', cafe:'cafe', bakery:'bakery', juice:'juice', gelato:'icecream', falafel:'falafel', shawarma:'shawarma', hummus:'hummus', pizza:'pizza', burger:'burger', rest:'restaurant', italian:'restaurant', grill:'restaurant', asian:'wok', street:'schnitzel', sweet:'sweets', kiosk:'kiosk' };
export const lines = (kind, what) => { const own = SAY[kind]?.[what], base = what === 'hi' ? MALL.HI[LIKE[kind]] : null; return own && base && Math.random() < .5 ? base : own || base || SAY.any[what]; };
/** people at once: customers in the room next to the player and in every other one, guests on seats, staff here and there, at work on an upper floor */
const PUB = /^(bar|wine)$/;
const CAP = { low:[4, 1, 8, 3, 1, 13], medium:[5, 2, 12, 4, 1, 17], high:[7, 2, 18, 6, 2, 22], ultra:[9, 3, 26, 8, 3, 28] }, BREAK = /^(brew|print|sink|board2|booth|servers)$/;
const SIT = ['sit_chair','sit_chair','sit_relaxed','sit_look'], IDLE = ['idle_waiting','phone_text','arms_crossed','idle_neutral_4'];
/** how high somebody at this place is above the floor: a seat (the clips sit .55 high), a belt, a step */
export const lift = s => s ? (s.seat || s.sit ? (s.h || .46)-.55 : s.up || 0) : 0;
/** trades that wear an apron, and its colours */
const APRON = /^(cafe|bakery|sweet|gelato|juice|street|falafel|shawarma|hummus|pizza|burger|rest|italian|asian|grill|bar|wine|greens|deli|butcher|fish|nuts|flowers|hair|print|bikes|locks)$/, CLOTH = [[.10,.10,.11],[.84,.82,.77],[.13,.20,.30],[.34,.10,.11],[.16,.25,.17],[.45,.33,.20]];
const apron = (R, cook) => { const c = cook ? [.88,.87,.83] : R.apron ||= (R.br || R.m.in) && clothes(R.br, R.m.in).apron || CLOTH[Math.floor(hash(R.id, 77)*CLOTH.length)]; return [['apron','hip',null,c], ['bib','chest',null,c]]; };
class Home {
  constructor(F, R) { this.F = F; this.R = R; this.g = F.g; this.list = []; this.keep = []; this.t = Math.random()*2; this.brain = (p, dt, near) => this.mind(p, dt, near); }
  // ------------------------------------------------------------------ who is here
  add(av, o) { const p = this.g.people.add(av, { home:this, keep:true, ...o }); p.brain = this.brain; p.k = { ...p.k, room:1 }; this.cover(p, true); this.list.push(p); this.F.list.push(p); return p; }
  drop(p, gone) { p.ev?.lost(p); let i = this.list.indexOf(p); if (i >= 0) this.list.splice(i, 1); i = this.F.list.indexOf(p); if (i >= 0) this.F.list.splice(i, 1); this.leave(p); if (gone && !p.gone) this.g.people.remove(p); }
  leave(p) { const s = p.at; if (s) { s.occ = Math.max(0, (s.occ || 1)-1); p.at = null; } }
  /** back to the pavement as a normal passer-by */
  free(p) { p.been = [this.R.e.id, this.g.people.time+240]; this.cover(p, false); this.drop(p); p.pairOf = null; p.goal = null; p.home = null; p.brain = null; p.keep = false; p.k.room = 0; p.way = null; if (p.state !== 'flee') { p.state = 'walk'; p.act(null); } p.edge = null; if (this.R.e.mall) { this.R.e.mall.back(p, this.R.e.m.b); return; } p.y = this.g.city.T(p.x, p.z)+.14; this.g.people.attach(p); }
  clear() { this.shut = true; for (const p of [...this.list]) { const a = into(this.R.p, p.x, this.R.y, p.z); if (a[2] > .4 && !p.job && p.alive && !p.rag) this.free(p); else if (p.rag || !p.alive || p.state === 'down') { this.drop(p); p.home = null; p.brain = null; p.keep = false; } else this.drop(p, true); } }
  /** staff at their places */
  staff() {
    const { R, g } = this, A = g.bodies.ready; if (!A?.length) return; let n = 0; for (const p of this.list) if (p.job && p.job !== 'lead') n++; const fl = R.n > 0, part = fl ? share(R.firm.kind, g.life?.day ?? 4, g.sky.hours) : 1, max = fl ? Math.ceil(Math.min(R.m.staff || 4, this.F.cap[5])*part) : this.F.cap[R === this.F.next ? 3 : 4]; for (const s of R.m.spots) { if (s.name !== 'keep' && s.name !== 'staff' || s.p || s.off > g.people.time || fl && s.name === 'keep' && part < .4) continue; if (s.name === 'staff' && n >= max) continue; n++; let L = s.cast ? A.filter(a => s.cast.test(a.id) && (!s.sex || a.sex === s.sex)) : []; if (!L.length) L = A.filter(a => a.tintable && !/police|medical|construction|sports|adult_18/.test(a.id) && (!s.sex || a.sex === s.sex)); const av = L[Math.floor((s.u ??= Math.random())*L.length)]; if (!av) return; const p = this.add(av, { state:'post', job:'keeper', post:s, next:0, swap:0 }), q = R.at(s.x, -s.z); p.x = q[0]; p.y = R.y+lift(s); p.z = q[2]; p.yaw = R.yaw+s.yaw; s.p = p; const C = (R.br || R.m.in) && (R.cloth ??= clothes(R.br, R.m.in)); if (s.tint) p.k.tint = s.tint; else if (C?.shirt && av.tintable) p.k.tint = [...C.shirt, 1]; if (Array.isArray(s.wear)) p.wear = s.wear.map(w => [...w]); else if (!s.seat && (s.wear === 'cook' || APRON.test(R.kind))) p.wear = apron(R, s.wear === 'cook'); this.idle(p); if (s.name === 'keep' && !R.keeper) R.keeper = p; if (fl) { p.rest = g.people.time+8+Math.random()*110; g.minds?.live?.(p, { at:{ key:typeOf(R.B)[0]+R.B.id+'.'+R.n, kind:R.firm.kind, x:p.x, z:p.z } }); } }
  }
  idle(p) { const s = p.post, c = s.serve && (s.of2 ??= this.R.m.spots.find(q => q.id === s.serve) || 0), busy = !c || c.occ || this.F.Q.acts.now?.s === c; p.act(s.seat ? any(s.clips || ['sit_table']) : any(busy ? s.clips || ['work_counter','work_counter','idle_waiting','phone_text','arms_crossed'] : IDLE), { fade:.4 }); }
  /** hands something over, sitting or standing */
  hand(p) { if (p.post?.seat) { p.hold('give', 'arms'); this.g.after(1.4, () => { if (!p.gone) p.hold(null); }); } else p.act('give', { once:true, fade:.2 }); }
  // ------------------------------------------------------------------ ways
  /** world points of the way to a point of the room (x, z <= 0) or to the pavement in front of the door */
  route(p, x, z) {
    const R = this.R, a = into(R.p, p.x, R.y, p.z), d = R.gate(a[0]), W = []; let sx = a[0], sz = a[2]; const outside = z > .1; if (sz <= .1 && (Math.abs(sx) > R.w/2+.35 || sz < -R.d-.35)) return false; /* behind or beside the house */ if (sz > .1) { W.push([d, Math.max(.7, Math.min(sz, .85))], [d, -.45]); sx = d; sz = -.45; if (outside) { W.length = 0; W.push([x, z]); } } if (!(outside && a[2] > .1)) { const tx = outside ? R.gate(sx) : x, tz = outside ? -.45 : z, L = R.ways.find(sx, sz, tx, tz); if (!L) return false; W.push(...L); if (outside) W.push([R.gate(sx), .75], [x, z]); } p.way = W.map(q => { const c = R.at(q[0], -q[1]); return [c[0], c[2]]; }); p.stuck = 0; return true;
  }
  /** one step along the way; true = arrived */
  step(p, dt, v) {
    const W = p.way, q = W?.[0]; if (!q) { p.v = damp(p.v, 0, 8, dt); return true; } const dx = q[0]-p.x, dz = q[1]-p.z, d = Math.hypot(dx, dz) || 1e-4; if (d < (W.length > 1 ? .16 : .05)) { W.shift(); return !W.length; }
    let k = Math.min(v, W.length > 1 ? v : d*2.4+.2); const P = this.g.player; if (!P.car) { const ax = P.x-p.x, az = P.z-p.z, f = (ax*dx+az*dz)/d, s = Math.abs(ax*dz-az*dx)/d; if (f > 0 && f < .75 && s < .42) k = 0; } for (const o of this.list) if (o !== p && o.state !== 'sit' && !o.rag) { const ax = o.x-p.x, az = o.z-p.z, f = (ax*dx+az*dz)/d, s = Math.abs(ax*dz-az*dx)/d; if (f > 0 && f < .6 && s < .3 && (o.way?.length ? o.id < p.id : true)) k = Math.min(k, .12); }
    p.v = damp(p.v, k, 6, dt); const m = Math.min(d, p.v*dt); p.x += dx/d*m; p.z += dz/d*m; if (p.v > .1) p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 8, dt); if ((p.stuck = p.v < .12 ? p.stuck+dt : 0) > 3.5) { p.stuck = 0; const n = W[1] || q, e = Math.min(1, .5/d); p.x += dx*e; p.z += dz*e; if (n !== q) W.shift(); } return false;
  }
  /** height of the feet: floor of the room, step at the door, pavement */
  ground(p, dt) { const R = this.R, a = into(R.p, p.x, R.y, p.z); let y = R.y; if (a[2] > -.05) { if ((p.fy = (p.fy || 0)-dt) <= 0) { p.fy = .1; const b = R.e.mall ? R.y : this.g.city.T(p.x, p.z)+.14, f = this.g.phys.feet(p.x, p.z, Math.max(b, R.y)+1, 2.8); p.yT = f !== null && Math.abs(f-b) < 1.5 ? f : b; } y = p.yT ?? R.y; } p.k.room = a[2] < 0 ? 1 : 0; p.y = p.y === undefined || Math.abs(p.y-y) > 2 ? y : damp(p.y, y, 13, dt); }
  /** the mixture of people for this kind of place */
  who() { const w = WHO[this.R.kind]; return w && (this.R.mix ||= { ...MIX.street, ...w }); }
  /** what somebody says in here who is not at his post */
  words(p) { if (p.ev) return p.job ? p.ev.D.says : p.ev.D.folk; const k = this.R.kind; return p.job || k === 'floor' || k === 'lobby' ? lines(k, 'idle') : SAY[k]?.folk || TALK; }
  /** the head is covered in here: on = coming in, false = out again. The bodies paint it: tone + 10 * number of the colour */
  cover(p, on) { if (this.R.kind !== 'synagogue' || p.sex !== 'm') return; const t = (p.k.tone ?? 1)%10; if (!on) { p.k.tone = t; return; } if (covered(p.av)) return; const U = this.g.bodies.un.uKp?.value; if (!U) return; if (U[1].x < 0) KIPPOT.forEach((c, i) => U[i+1].set(...c.map(q => q**2.2), .83)); p.k = { ...p.k, tone:t+10+10*Math.floor(Math.random()*Math.random()*KIPPOT.length) }; }
  // ------------------------------------------------------------------ customers
  /** somebody from the street comes in, or somebody is already here (first) */
  guest(first) {
    const g = this.g, P = g.people, R = this.R; let p; if (first) { const av = P.pick(this.who()); if (!av) return; p = this.add(av, { state:'stay' }); if (WALKIN.test(R.kind)) p.paid = true; const s = this.spot(p); if (!s) { this.drop(p, true); return; } const q = R.at(s.x, -s.z); p.x = q[0]; p.y = R.y+lift(s); p.z = q[2]; p.yaw = R.yaw+s.yaw; p.at = s; s.occ = (s.occ || 0)+1; this.browse(p, s); }
    else { const d = R.at(R.gate(0), .8); let bd = 12*12; for (const q of P.near) { if (q.state !== 'walk' || (R.e.mall ? !q.home?.center || q.job || q.lead || Math.abs(q.y-R.y) > 1.2 : q.home || q.keep || q.brain) || q.own || q.f?.busy || q.edge?.t || q.lead || this.been(q) || q.co && !this.fits(q.co)) continue; const e = dist2(q.x, q.z, d[0], d[2]); if (e < bd && e > 1.5) { bd = e; p = q; } } /* everybody who comes along sees the door: nobody walks through the house */ const see = q => { const e = Math.hypot(d[0]-q.x, d[2]-q.z) || 1; return into(R.p, q.x, R.y, q.z)[2] > .2 && (e < .5 || g.phys.cast(q.x, (q.y ?? R.y)+.9, q.z, (d[0]-q.x)/e, 0, (d[2]-q.z)/e, e-.3, GR.cam) === Infinity); }; if (!p || !g.phys || !see(p) || p.co && !p.co.m.every(see)) return; const C = p.co; if (C) { const m = [...C.m]; C.end(); for (const q of m) if (q !== p) { this.take(q); if (this.go(q)) this.plan(q); else this.free(q); } if (m.length > 1) this.F.Q.hours.party(this, m, C.tie); } this.take(p); if (!this.go(p)) { this.free(p); return; } g.emit('event', { kind:'enter', x:p.x, z:p.z, k:.05, who:p, to:null, what:R.kind, tags:['room'], r:5 }); }
    this.plan(p);
  }
  /** what he has in mind: so many places to look at, then the till */
  plan(p) { p.todo = 1+(Math.random()*3|0); p.bag = 0; if (WALKIN.test(this.R.kind)) p.paid = true; }
  /** somebody from the street belongs to this room from here on */
  take(p) { this.R.e.mall?.lend(p); p.home = this; p.keep = true; p.brain = this.brain; p.k = { ...p.k }; this.cover(p, true); p.edge = null; p.goal = null; this.list.push(p); this.F.list.push(p); p.hold(null); p.arms = null; }
  /** would a whole company come in here? two or three who have nothing else in mind */
  fits(C) { return !C.over && !C.visit && !C.conv?.on && C.state === 'walk' && C.m.length < 4 && C.m.every(p => !C.busy(p) && p.state === 'walk' && !p.join && !this.been(p)); }
  /** has he just come out of here? */
  been(p) { return p.been?.[0] === this.R.e.id && p.been[1] > this.g.people.time; }
  spot(p) { const L = this.R.m.spots.filter(s => (!s.sex || s.sex === p.sex) && (s.name === 'look' || s.folk || s.do && DOES.test(s.do)) && !s.occ); return L.length ? any(L) : null; }
  /** somebody gets up from the desk: coffee, printer, window, a word at the board */
  pause(p) { const L = this.R.m.spots.filter(s => !s.occ && (s.folk || BREAK.test(s.do || '')) && !s.p), s = L.length && any(L); if (!s) return false; p.act(null); if (!this.route(p, s.x, s.z)) { this.idle(p); return false; } s.occ = 1; p.at = s; p.state = 'walk'; p.goal = 'break'; return true; }
  // ------------------------------------------------------------------ the lift
  /** to the lift; it comes when they stand in front of it (lift.js lets them in) */
  toLift(p) { const R = this.R, l = R.m.lift; if (!l || !this.route(p, l.x+(Math.random()-.5)*.9, l.front+.62+Math.random()*.4)) return false; p.state = 'walk'; p.goal = 'lift'; p.act(null); return true; }
  /** one or two step out of the lift: on a floor to the desks, in the lobby out into the street */
  come() { const R = this.R, l = R.m.lift, N = R.n || Math.random() < .6 ? 1 : 2; for (let i = 0; i < N; i++) { const av = this.g.people.pick(); if (!av) return; const p = this.add(av, { state:'watch' }), q = R.at(l.x+(N > 1 ? i*.7-.35 : 0), -l.z); p.x = q[0]; p.z = q[2]; p.y = R.y; p.yaw = R.yaw; this.step1(p, 1.3+i*.8); } }
  /** just out of the cabin */
  step1(p, s) { const R = this.R; p.state = 'watch'; p.until = this.g.people.time+s; p.face = null; p.paid = true; p.todo = R.n ? 1+(Math.random()*2|0) : 0; p.inn = 0; p.down = !R.n; }
  /** on to the next thing: another shelf, the till, a seat, the street */
  go(p) {
    const R = this.R; if (R.m.lift && !p.down && (p.todo === undefined || p.todo <= 0) && (R.n || R.open && R.lift && !this.g.rooms?.lifts.ride) && Math.random() < (R.n ? 1 : .8)) { this.leave(p); if (this.toLift(p)) return true; } this.leave(p); p.act(null); const to = (s, st) => { if (!this.route(p, s.x, s.z)) return false; s.occ = (s.occ || 0)+1; p.at = s; p.state = 'walk'; p.goal = st; return true; }; if (p.todo === undefined || p.todo-- > 0) { const s = this.spot(p); if (s && to(s, 'look')) return true; } if (!p.paid) { const t = R.m.spots.find(s => s.name === 'till' && !s.occ); if (t && R.keeper && to(t, 'pay')) return true; }
    this.F.Q.hours.pair(this, p); const s = p.pairOf?.spot(p), e = s ? [s[0], 0, s[1]] : R.at(R.gate(0)+(Math.random()-.5)*.4, 1.1); const a = into(R.p, e[0], R.y, e[2]); if (this.route(p, a[0], a[2])) { p.state = 'walk'; p.goal = 'out'; return true; } return false;
  }
  browse(p, s) { if (p.ev) { p.ev.settle(p); return; } const long = s.sit || s.do && s.folk; p.state = 'stay'; p.v = 0; p.until = this.g.people.time+(long ? 24+Math.random()*50 : 5+Math.random()*11); p.act(any(s.clips || (s.sit ? SIT : s.do && (DO[s.do] || DESK[s.do])?.clip && Math.random() < .6 ? [(DO[s.do] || DESK[s.do]).clip] : ['idle_look_around','think','phone_text','idle_neutral_4','fid_think','pickup'])), { fade:.4 }); }
  mind(p, dt, near) {
    const g = this.g, P = g.people, T = P.time, S = p.state, R = this.R; if (S === 'post') { this.duty(p, dt); return; } if (S === 'sit') { p.v = 0; if (p.group && near) P.tableTalk(p, p.d2); else if (T > (p.until || 1e9)) { p.hold(null); p.arms = null; const s = p.at, q = R.at(s.x+Math.sin(s.yaw)*.5, -(s.z+Math.cos(s.yaw)*.5)); p.x = q[0]; p.z = q[2]; p.y = R.y; p.todo = 0; if (!this.go(p)) this.drop(p, true); } return; }
    const h = S === 'stay' ? lift(p.at) : 0; if (h) { p.y = damp(p.y, R.y+h, 10, dt); p.k.room = 1; } else this.ground(p, dt); if (S === 'hunt') { this.hunt(p, dt); return; } if (S === 'walk' || S === 'flee') { if (S === 'flee' && !p.way?.length) this.run(p); if (this.step(p, dt, S === 'flee' ? 3.6 : p.v0*.86)) this.arrive(p); if (S === 'walk' && p.d2 < 16) this.F.chat(p, this.words(p), .03*dt); return; }
    p.v = damp(p.v, 0, 8, dt); if (S === 'stay') { const s = p.at; if (s) { const q = R.at(s.x, -s.z), k = Math.min(1, dt*3); p.x += (q[0]-p.x)*k; p.z += (q[2]-p.z)*k; if (!this.F.turned(p)) p.yaw = dampAngle(p.yaw, R.yaw+s.yaw, 5, dt); } if (p.d2 < 9) this.F.chat(p, this.words(p), .05*dt); if (p.inn) { this.F.Q.lifts.queue(this, p, dt); return; } if (T > p.until) { p.act(null); if (p.job) { this.leave(p); this.post(p); } else if (!this.go(p)) this.drop(p, true); } } else if (S === 'watch') { if (p.face) p.yaw = dampAngle(p.yaw, Math.atan2(p.face[0]-p.x, p.face[1]-p.z), 5, dt); if (T > p.until) { if (p.job) this.post(p); else if (!this.go(p)) this.drop(p, true); } }
  }
  arrive(p) {
    const R = this.R, T = this.g.people.time, k = this.R.keeper; if (p.job) { if (p.state === 'flee') { p.state = 'watch'; p.until = T+7+Math.random()*6; p.face = [this.g.player.x, this.g.player.z]; } else if (p.goal === 'post') { p.goal = null; p.state = 'post'; p.rest = T+30+Math.random()*120; this.idle(p); } else if (p.goal === 'break' && p.at) this.browse(p, p.at); else if (p.goal === 'visit') { p.goal = null; p.state = 'watch'; p.until = T+11; p.face = [this.g.player.x, this.g.player.z]; p.act(null); this.F.say(p, RECEPTION.host, 6); } else this.post(p); return; } if (p.goal === 'lift' || p.goal === 'cabin') { p.inn = p.goal === 'lift' ? 1 : 2; p.state = 'stay'; p.goal = null; p.until = T+40; p.act(p.inn === 1 ? any(IDLE) : null, { fade:.4 }); if (p.inn === 1) this.F.Q.lifts.call(R, true); return; } if (p.goal === 'hall') { if (p.into) p.into.inn++; this.drop(p, true); return; } if (p.goal === 'out' && p.pairOf) { p.pairOf.came(p); return; } if (p.state === 'flee' || p.goal === 'out') { this.free(p); return; }
    if (p.goal === 'pay') { p.state = 'stay'; p.until = T+4+Math.random()*3; p.paid = true; p.act('use', { once:true, fade:.2 }); if (k && !k.gone && k.state === 'post') { k.swap = T+4; this.g.after(1.3, () => { if (k.gone || p.gone) return; this.hand(k); if (isTown(R.kind)) return; if (p.d2 < 64) { this.g.sound.play('cash_register', { x:k.x, y:R.y+1, z:k.z, vol:.35 }); this.F.chat(k, lines(R.kind, 'sell'), .6); } if (!p.wear.length) p.wear = [['bag','handL',null,any(BAGS)]]; }); } this.g.emit('event', { kind:isTown(R.kind) ? 'ask' : 'buy', x:p.x, z:p.z, k:.05, who:p, to:k || null, what:R.kind, tags:['room'], r:5 }); return; }
    if (p.at) this.browse(p, p.at); else if (!this.go(p)) this.drop(p, true);
  }
  duty(p, dt) {
    const g = this.g, T = g.people.time, s = p.post, R = this.R, P = g.player, q = R.at(s.x, -s.z), k = Math.min(1, dt*3), dx = P.x-p.x, dz = P.z-p.z, close = R === this.F.Q.at && !P.car && p.d2 < 30, a = Math.atan2(dx, dz), base = R.yaw+s.yaw; if (dist2(p.x, p.z, q[0], q[2]) > 1) { this.post(p); return; } p.v = 0; if (T > p.rest && R.n && s.seat) { p.rest = T+45+Math.random()*130; if (this.pause(p)) return; } p.x += (q[0]-p.x)*k; p.z += (q[2]-p.z)*k; const up = lift(s); if (up) { p.y = damp(p.y, R.y+up, 10, dt); p.k.room = 1; } else this.ground(p, dt); const talk = close && T < (p.with || 0); if (!this.F.turned(p)) p.yaw = dampAngle(p.yaw, talk && Math.abs(wrap(a-base)) < 1.7 ? a : base, 4, dt); if (close && p.d2 < 16) p.lookAt(P.x, P.y+1.6, P.z, .6);
    if (close && !R.met && p === R.keeper && T > (R.since || 0)+.7) { R.met = true; p.with = T+5; p.swap = T+5; if (!s.seat) p.act(null); this.F.say(p, lines(R.kind, 'hi'), 4); if (Math.random() < .4) p.gesture('wave_1'); return; } if (T > p.swap) { p.swap = T+7+Math.random()*9; if (!talk) this.idle(p); } if (p.d2 < 40 && close) this.F.chat(p, p.ev ? p.ev.D.says : lines(R.kind, 'idle'), .02*dt, 14);
  }
  // ------------------------------------------------------------------ trouble
  /** runs after somebody who did not pay, at most a few houses far */
  chase(p, v) { p.state = 'hunt'; p.until = this.g.people.time+9; p.owes = v; p.act(null); p.way = null; }
  hunt(p, dt) {
    const g = this.g, R = this.R, P = g.player, T = g.people.time, a = into(R.p, p.x, R.y, p.z), d = Math.hypot(P.x-p.x, P.z-p.z); if (T > p.until || P.car || !P.alive || Math.hypot(a[0], a[2]) > 26) { this.post(p); return; } if (d < 1.15) { this.post(p); this.F.Q.acts.caught(p, p.owes); return; } if ((p.rt = (p.rt || 0)-dt) <= 0) { p.rt = .35; const b = into(R.p, P.x, R.y, P.z); if (a[2] < .1) { if (!this.route(p, b[0], b[2] < 0 ? b[2] : Math.max(.7, b[2])) && b[2] < 0) p.way = [[P.x, P.z]]; } else p.way = [[P.x, P.z]]; } this.step(p, dt, 4.4+p.r*.6);
  }
  /** back behind the counter */
  post(p) { const s = p.post; p.goal = 'post'; p.state = 'walk'; if (!this.route(p, s.x, s.z)) { const q = this.R.at(s.x, -s.z); p.x = q[0]; p.z = q[2]; p.y = this.R.y; p.way = [[p.x, p.z]]; } }
  flee(p) { p.at && this.leave(p); p.way = null; p.act(null); }
  run(p) { const R = this.R, P = this.g.player, a = into(R.p, P.x, R.y, P.z), me = into(R.p, p.x, R.y, p.z), back = R.m.spots.find(s => s.name === 'hide'); if (back && a[2] > me[2]-.2 && a[2] < .5) this.route(p, back.x, back.z); else this.route(p, R.gate(me[0]), 1.4); if (!p.way) p.way = [[p.x, p.z]]; }
  /** the player hurt somebody in here */
  alarm(x, y, z) { const g = this.g, T = g.people.time; if (this.cry > T) return; this.cry = T+6; const k = this.R.keeper; for (const p of this.list) if (p.alive && !p.rag && !p.foe && p !== k && p.state !== 'down') g.people.flee(p, { x, z }, 9); if (k?.alive && !k.rag) { this.F.say(k, SAY.any.hurt, 5, 'self'); if (!k.post?.seat) k.act('hands_up'); k.swap = T+9; } }
  // ------------------------------------------------------------------ guests at tables
  tables() {
    const g = this.g, R = this.R, P = g.people, h = g.sky.hours, F = this.F, cap = F.cap[2]*(R === F.Q.at ? 1 : .5), pub = PUB.test(R.kind); let n = 0; for (const p of this.list) if (p.state === 'sit') n++; if (pub) n = this.stools(n, cap, h, 1); for (const tb of R.tables) { if (n >= cap) return; if (tb.own || tb.shut > P.time || tb.u > Dining.busy(R.kind, h)*.9 || tb.seats.some(s => s.occ)) continue; const N = tb.seats.length, m = Math.min(N, tb.u*37%1 < .3 ? 1 : 2+(tb.u*91%1 < .35 ? 1 : 0)), gr = m > 1 ? { m:[], t:P.time+Math.random()*3, k:0, tb:{ kind:R.kind } } : null; for (let i = 0; i < m; i++) { const av = P.pick(this.who()); if (!av) return; this.sit(this.add(av, {}), tb.seats[i], gr); n++; } }
    if (!pub) this.stools(n, cap, h, .8);
  }
  /** guests at the counter; in a bar they come first */
  stools(n, cap, h, k) { const R = this.R; for (const s of R.bar) { if (n >= cap) break; if (s.occ || s.own || (s.u ??= Math.random()) > Dining.busy(R.kind, h)*k) continue; const av = this.g.people.pick(this.who()); if (!av) break; this.sit(this.add(av, {}), s, null); n++; } return n; }
  sit(p, s, gr) { const R = this.R; p.at = s.r; s.occ = 1; p.seat = s; p.state = 'sit'; p.yaw = s.yaw; p.x = s.x+Math.sin(s.yaw)*.03; p.z = s.z+Math.cos(s.yaw)*.03; p.y = s.y+s.h-.55; p.cup = R.kind === 'wine' ? 'wine_glass' : PUB.test(R.kind) ? 'beer_glass' : undefined; p.pose = s.h > .6 || Math.random() < .3 ? 'sit_chair' : any(['sit_table','sit_table','sit_table_look']); p.t = Math.random()*5; p.until = 1e9; if (gr) { p.group = gr; gr.m.push(p); } else p.hold(any(PUB.test(R.kind) ? ['drink','drink','phone_text'] : ['phone_text','phone_text','drink']), 'arms'); }
}
const DOES = /^(art|mirror|page|flats|sniff|fishes|wait|look)$/;
export class Folk {
  constructor(Q) { this.Q = Q; this.g = Q.g; this.list = []; this.cap = CAP[Q.g.R.preset] || CAP.medium; this.quiet = 0; this.gear(); }
  /** an apron in two pieces: skirt on the hips, bib on the chest */
  gear() {
    const B = this.g.bodies, P = (n, f) => { if (B.props[n]) return; const p = new PropGeo(); f(p); B.prop(n, p, false); }, bow = (p, w, z, y0, y1, a, W) => { for (const s of [1, -1]) p.grid(8, 3, (u, v) => { const q = (u-.5)*a*s, k = w+(W-w)*v; return [Math.sin(q)*k, y0+(y1-y0)*v, Math.cos(q)*(z+.018*v)-(s < 0 ? .004 : 0)]; }, [1,1,1], 1); };
    P('apron', p => { bow(p, .178, .165, .09, -.40, 2.3, .205); p.tube([-.17,.075,.03], [.17,.075,.03], .008,.008, [1,1,1], 1, 5, false); }); P('bib', p => bow(p, .125, .150, .10, -.22, 1.7, .165));
  }
  get n() { return this.list.length; }
  /** nobody talks at the same time as somebody else in here */
  chat(p, L, chance, gap = 7) { const T = this.g.people.time, I = this.g.inside; if (this.quiet > T || I?.quiet > T || p.say > T || Math.random() > chance) return false; this.say(p, L, gap, 'self'); return true; }
  /** p says one of the lines L. how = 'self': to himself or to the whole room; 'loud': called across the shop; 'must': has to be said (price, order); otherwise said to the player, who has to be near, faced and still there (life/present.js turns p first or lets him keep silent). Returns seconds, 0 = not said */
  say(p, L, gap = 4, how) {
    const g = this.g, N = g.present, t = gendered(any(L), p.sex), wait = () => { const T = g.people.time; this.quiet = T+gap; if (g.inside) g.inside.quiet = T+Math.min(gap, 4); }; if (how === 'self' || !N?.word) { wait(); p.speak(t); return gap; }
    const o = { loud:how === 'loud' ? 'loud' : 'normal', must:how === 'must', why:'room' }, s = N.text(p, t, 'player', o); if (s) wait(); return s;
  }
  /** is somebody turned by a conversation just now? then his place does not turn him back */
  turned(p) { const L = this.g.present?.T0; return !!L?.length && L.some(q => q.p === p); }
  /** closing time: a word of the keeper, whoever sits gets up, those who work here walk home, too */
  close(R) { const H = R.home, T = this.g.people.time, k = R.keeper; if (!H) return; if (k?.alive && !k.rag && R === this.Q.at) this.say(k, SAY.any.shut, 5, 'must'); [...H.list].forEach((p, i) => { if (!p.alive || p.rag || p.ev || p.pairOf || p.state === 'flee' || p.foe) return; p.todo = 0; p.paid = true; p.group = null; if (p.job) { if (p.post) p.post.p = null; p.job = p.post = p.at = null; p.act(null); p.state = 'stay'; p.until = T+4+i*1.6; } else if (p.state === 'stay' || p.state === 'sit') p.until = Math.min(p.until || 1e9, T+1+Math.random()*4); }); R.keeper = null; }
  up(R) { R.home = new Home(this, R); R.home.t = R.n ? 0 : Math.random()*.4; }
  down(R) { R.home?.clear(); R.home = null; R.keeper = null; for (const s of R.m.spots) { s.p = null; s.occ = 0; } }
  update(dt) {
    const g = this.g, P = g.people, Q = this.Q; if (!P.ok || !(dt > 0)) return; this.next = Q.at || null; if (!this.next) { let d = 11; for (const R of Q.list) if (R.e.dist < d) { d = R.e.dist; this.next = R; } } for (const R of Q.list) { const H = R.home; if (!H) continue; if ((H.t -= dt) > 0) continue; H.t = .5+Math.random()*.4; for (const p of [...H.list]) if (p.gone) H.drop(p); else if (!p.job && p.state === 'down' && p.d2 > 900) H.drop(p, true); for (const s of R.m.spots) if (s.p && (s.p.gone || !s.p.alive)) { s.p = null; s.off = P.time+90; if (R.keeper?.gone || !R.keeper?.alive) R.keeper = null; }
      if (!R.open) { if (P.time > (R.dawn ||= P.time+28)) for (const p of [...H.list]) if (!p.ev && !p.pairOf && p.d2 > 9) H.drop(p, true); continue; } R.dawn = 0; H.staff(); if (R.tables.length || R.bar.length) (g.eat?.guests || Q.guests)?.(R) || H.tables(); const at = R === Q.at, cap = Math.round(this.cap[R === this.next ? 0 : 1]*(R.m.crowd ?? 1)*(Q.hours.of(R) ? .2 : fullness(R.kind, g.life?.day ?? 4, g.sky.hours))); let n = 0; for (const p of H.list) if (!p.job && p.state !== 'sit') n++; if (!at && (H.filled || 0) < cap) { const k = H.filled || 0; H.filled = cap; if (!R.n) for (let i = k; i < cap; i++) if (Math.random() < .65) H.guest(true); } else if (!R.n && n < cap && Math.random() < (at ? .10 : .05)) H.guest(false); }
  }
}
