// Whoever stops in the street for somebody: buses at their stops where people get off and on, taxis that are waved down or let somebody out, vans that deliver in the second row with hazard lights, drivers who only run into a shop. How often: SERVICE in data/traffic.js; how the streets are driven at this hour: TEMPER there, now in this.mood.
// c.stopAt = { l, s, k, lat, t, dwell } is all the driver needs (Cars.wish): where on his street he stops and how far he pulls over; here it is given, ended, and people come and go.
import { SERVICE, TEMPER } from '../../data/traffic.js';
import { goTo } from '../combat/brains.js';
import { clamp, damp } from '../core/util.js';
const R = Math.random, of = ([a, b]) => a+R()*(b-a), one = L => L[Math.floor(R()*L.length)], A = {}, { hypot, min, max, abs, sin, cos } = Math;
export class Service {
  constructor(g) { this.g = g; this.t = 0; this.L = []; this.last = new Map(); this.taxiT = 6; this.vanT = 10; this.dashT = 4; this.n = 0; this.mood = TEMPER[TEMPER.length-1]; }
  /** the row of TEMPER for this hour */
  temper() { const g = this.g, h = g.sky.hours, L = g.town.rhythm.live, d = String(L.holiday > 0 ? 6 : g.life?.day ?? 4); this.mood = TEMPER.find(q => q.on ? L[q.on] > 0 : !q.d || q.d.includes(d) && h >= q.h[0] && h < q.h[1]); }
  /** bus stops by street: the street on whose right side they stand */
  stops() {
    const g = this.g, S = g.props?.all('busstop') || []; if (S.length === this.n) return; this.n = S.length; this.by = new Map(); for (const b of S) { if (b.on === undefined) { b.on = null; let bd = 11; for (const l of g.graph.near(b.x, b.z, 26)) { if (!l.go || l.len < 24) continue; const q = g.graph.project(l, b.x, b.z); if (q.o < 0 || q.d > bd || q.s < 8 || q.s > (l.stop || l.len)-4) continue; bd = q.d; b.on = { l, s:q.s }; } } if (b.on) { let L = this.by.get(b.on.l); if (!L) this.by.set(b.on.l, L = []); L.push(b); } }
  }
  /** how far to the side the middle of a vehicle stands when it has pulled over at s: to the kerb, or beside the cars that are parked there */
  over(c, l, s, gap = .3) { const G = this.g.graph, E = this.g.cars.eyes, e = G.at(l, s, 0, A), hl = E.half(c)+5, Z = E.posts(e.x, e.z, hl+6, e.y); let r = l.mid+l.w/2-gap; for (let i = 0; i < Z.length; i += 3) { const q = G.project(l, Z[i], Z[i+1]); if (abs(q.s-s) < hl && q.o > l.off[c.lane] && q.d < q.o+1) r = min(r, q.o-Z[i+2]-.3); } return clamp(r-E.wide(c)-l.off[c.lane]-E.swerve(l, c.lane, s, E.wide(c)), 0, 4); }
  /** enough way left to brake gently */
  can(c, l, s) { return s > c.s+c.speed*c.speed/3+3 && s < (l.stop || l.len)-3-this.g.cars.eyes.half(c); }
  update(dt) {
    const g = this.g, K = g.cars, T = g.town; if (!K || !T.L || dt <= 0) return; for (const c of K.traffic) if (c.haz) c.blink = g.time*1.45%1 < .5 ? 1 : 0; for (let i = this.L.length-1; i >= 0; i--) { const c = this.L[i], S = c.stopAt; if (c.gone || !c.ai || !S || c.link !== S.l || c.s > S.s+5) { this.end(c); this.L.splice(i, 1); continue; } if (c.speed < .3 && abs(c.s-S.s) < 3.5) { S.on = true; S.t += dt; if (S.step?.(c, S, dt) || S.t > S.dwell) { this.end(c); this.L.splice(i, 1); } } else if ((S.way = (S.way || 0)+dt) > 40) { this.end(c); this.L.splice(i, 1); } }
    if ((this.t -= dt) > 0) return; this.t = .3; this.temper(); this.stops(); const P = g.player.pos;
    for (const c of K.traffic) { if (c.stopAt || c.rider || c.whim || c.piled || !c.link || c.type !== 'bus' && c.type !== 'sherut') continue; const l = c.link, L = this.by?.get(l); if (!L || c.lane !== l.off.length-1) continue; for (const b of L) { const s = b.on.s+2; if (c.past === b || !this.can(c, l, s) || s-c.s > 60 || (b.busT || 0) > g.time) continue; c.past = b; this.stop(c, { l, s, k:'bus', b, lat:this.over(c, l, s), dwell:of(SERVICE.bus), step:this.bus }); break; } }
    this.waiters(P); if ((this.taxiT -= .3) <= 0) { this.taxiT = of(SERVICE.taxi); this.taxi(P); } if ((this.vanT -= .3) <= 0) { this.vanT = of(SERVICE.van); this.van(P); } if ((this.dashT -= .3) <= 0) { this.dashT = of(SERVICE.dash); this.dash(P); }
  }
  stop(c, S) { S.t = 0; c.stopAt = S; this.L.push(c); }
  end(c) { c.stopAt = null; if (c.haz) { c.haz = false; c.blink = 0; } }
  /** the point beside a vehicle where one gets on: along = metres before its middle */
  door(c, along) { const w = this.g.cars.eyes.wide(c)+.3, s = sin(c.yaw), k = cos(c.yaw); return [c.x+s*along-k*w, c.z+k*along+s*w]; }
  // ------------------------------------------------------------------ buses
  /** people stand at the stops already when he comes round the corner, as many as the hour says; others walk there by themselves (town/goals.js) */
  waiters(P) {
    const g = this.g, T = g.town, W = T.ways, h = g.sky.hours; if (!this.by || !W || T.first) return; let want = 0; for (const [a, b, n] of SERVICE.wait[this.mood.k === 'shabbat' ? 'shabbat' : 'day']) if (h >= a && h < b) want = n;
    for (const L of this.by.values()) for (const b of L) { if ((b.fill || 0) > g.time || !b.go || (b.x-P.x)**2+(b.z-P.z)**2 > 190*190) continue; b.fill = g.time+25+R()*30; const y = b.y ?? g.city.T(b.x, b.z); if ((b.go.wait || 0) >= Math.round(want*(.5+(b.lot ??= R()))) || (b.x-P.x)**2+(b.z-P.z)**2 < 14*14 || b.had && T.seen(b.x, y, b.z, 3, 120)) continue; const first = !b.had; b.had = true; const k = W.near(b.x, b.z, 40); if (k < 0) continue;
      for (let e = first ? Math.round(want*(.5+b.lot)) : 1; e > 0; e--) { const q = T.company(T.rhythm.pick(T.rhythm.area(b.x, b.z), R()), R() < .75 ? 1 : 2); if (!q) return; const s = sin(b.yaw), c = cos(b.yaw), o = (R()-.5)*4.6, f = (R()-.3)*.8; q.m.forEach((m, i) => { m.x0 = b.go[0]+c*(o+i*.5)+s*f; m.z0 = b.go[1]-s*(o+i*.5)+c*f; m.y0 = W.y(k); m.t0 = T.t; }); q.h = -1; q.node = k; q.face = b.yaw+(R()-.5)*1.4; q.stop = b.go; b.go.wait = (b.go.wait || 0)+1; T.stand(q, T.t, of(SERVICE.stay)); } return; }
  }
  bus = (c, S, dt) => {
    const g = this.g, T = g.town, near = (c.x-g.player.pos.x)**2+(c.z-g.player.pos.z)**2 < 150*150; if (S.out === undefined) { S.out = near ? 1+Math.floor(R()*3) : 0; S.at = .9; S.b.busT = g.time+14; if (near) g.sound.play('car_door_open', { x:c.x, y:c.y+1.4, z:c.z, vol:.6, rate:.6, ref:5 }); return false; }
    if ((S.at -= dt) > 0) return false; if (S.out > 0) { S.out--; S.at = 1.1+R()*.7; const [x, z] = this.door(c, -1.4); this.letOut(x, z, c); return false; }
    const [x, z] = this.door(c, 4.1), q = T.list.find(q => q.stop === S.b.go && q.st === 'stand' && !q.boards); if (q) { S.at = .8+q.n*.7; this.getOn(q, x, z); S.t = min(S.t, S.dwell-3.5); return false; }
    for (const p of g.people.near) { if (p.job || !T.loose(p) || !/stand|chat|watch/.test(p.state) || hypot(p.x-S.b.x, p.z-S.b.z) > 4.5) continue; this.walkIn(p, c, 4.1); S.at = 1.3; S.t = min(S.t, S.dwell-5); return false; } return S.t > 6 && !this.g.people.near.some(p => p.job?.c === c);
  };
  /** a light company goes to the door and is gone */
  getOn(q, x, z) { const T = this.g.town, t = T.t; q.boards = true; T.now(q, t); if (q.stop) { q.stop.wait--; q.stop = null; } for (const m of q.m) { m.p.pose = null; m.tx = x; m.tz = z; m.ty = m.y0; } q.st = 'walk'; q.leg = 'in'; q.goal = null; T.aim(q, t); }
  /** the same for a whole person near the player */
  walkIn(p, c, along) { this.g.people.calm?.(p); p.group = null; p.own = 'scene'; p.state = 'scene'; p.keep = true; p.onRoad = true; p.hold(null); p.act(null); p.job = { c, along, t:0 }; p.brain = this.board; }
  board = (p, dt) => { const J = p.job, c = J.c, [x, z] = this.door(c, J.along); J.t += dt; if (goTo(this.g.combat, p, x, z, 1.7, dt, .55)) { this.g.people.remove(p); return; } if (c.gone || c.speed > 1 || J.t > 16) this.free(p); };
  /** somebody gets out and goes his way */
  letOut(x, z, c, n = R() < .7 ? 1 : 2) { const g = this.g, T = g.town, W = T.ways, k = W.near(x, z, 50); if (k < 0) return null; const q = T.company(T.rhythm.pick(T.rhythm.area(x, z), R()), n); if (!q) return null; const y = W.y(k); q.goal = T.goals.pick(q.type, k, T.rhythm.day, T.rhythm.hour); q.h = -1; q.node = k; q.m.forEach((m, i) => { m.x0 = x+i*.4; m.z0 = z; m.y0 = y; m.t0 = T.t; m.tx = W.X[k]+m.lat; m.tz = W.Z[k]; m.ty = y; }); T.aim(q, T.t); for (const m of q.m) m.dyaw = m.yaw; return q; }
  // ------------------------------------------------------------------ taxis
  /** a free taxi and somebody at the kerb ahead of it who wants to go home; or it lets somebody out */
  taxi(P) {
    const g = this.g, G = g.graph, T = g.town, near = c => (c.x-P.x)**2+(c.z-P.z)**2 < 130*130, X = g.cars.traffic.filter(c => c.type === 'taxi' && !c.stopAt && !c.whim && !c.piled && c.link && c.lane === c.link.off.length-1 && c.speed > 2 && near(c)); if (!X.length) return; const c = one(X), l = c.link; if (l.off.length < 2 && !l.two && l.w < 5) return;
    if (c.fare === undefined) c.fare = R() < (this.mood.out ?? .5); if (c.fare) { const s = c.s+c.speed*c.speed/3+10+R()*20; if (!this.can(c, l, s)) return; this.stop(c, { l, s, k:'taxi', lat:this.over(c, l, s, .4), dwell:of(SERVICE.pay), step:(c, S) => { if (S.t > S.dwell-1.5 && !S.out) { S.out = true; const [x, z] = this.door(c, -.5); this.letOut(x, z, c); g.sound.play('car_door_close', { x:c.x, y:c.y+1, z:c.z, vol:.6, ref:4 }); c.fare = false; } return false; } }); return; }
    let b = null, bs = 1e9; for (const q of T.list) { if (q.st !== 'walk' || q.n > 3 || q.run || q.boards || q.leg === 'in' || (q.d2 ?? 0) > 150*150) continue; const m = q.m[0], e = G.project(l, m.x0, m.z0); if (e.o < l.mid+l.w/2-.3 || e.o > l.mid+l.w/2+4.2 || e.s < c.s+c.speed*c.speed/3+12 || e.s > min(c.s+75, (l.stop || l.len)-8) || e.s > bs) continue; bs = e.s; b = q; } if (!b) return;
    const t = T.t; T.now(b, t); T.stand(b, t, 30); const e = b.m[0]; e.p.pose = 'hail'; for (const m of b.m) { m.yaw = Math.atan2(c.x-m.x0, c.z-m.z0); T.put(m); } this.stop(c, { l, s:bs, k:'taxi', lat:this.over(c, l, bs, .4), dwell:9, q:b, step:(c, S, dt) => { const q = S.q; if (!T.list.includes(q) || q.st === 'whole') { const p = q.m?.[0]?.p; if (p && !p.gone && !S.w && T.loose(p)) { S.w = true; this.walkIn(p, c, -.6); } return S.t > 7; } if (!q.boards) { this.getOn(q, ...this.door(c, -.6)); S.dwell = S.t+q.tt-T.t+1.6; c.fare = true; } return false; } });
  }
  // ------------------------------------------------------------------ vans
  /** by day in front of a shop, where the others still get past */
  van(P) {
    const g = this.g, h = g.sky.hours; if (h < SERVICE.hours[0] || h > SERVICE.hours[1] || g.life?.day === 6 || this.L.filter(c => c.stopAt?.k === 'van').length >= SERVICE.vans) return; const X = g.cars.traffic.filter(c => /^(van|truck|pickup)$/.test(c.type) && !c.stopAt && !c.whim && !c.piled && c.link && c.link.off.length > 1 && c.lane === c.link.off.length-1 && (c.x-P.x)**2+(c.z-P.z)**2 < 180*180); if (!X.length) return; const c = one(X), l = c.link, D = g.town.riders.doors(l), q = D && [...D.food, ...D.house].map(q => q[0]).filter(s => this.can(c, l, s)), s = q?.length ? one(q) : c.s+c.speed*c.speed/3+14; if (!this.can(c, l, s)) return;
    this.stop(c, { l, s, k:'van', lat:this.over(c, l, s, .15), dwell:of(SERVICE.unload), step:(c, S) => { c.haz = true; return false; } });
  }
  // ------------------------------------------------------------------ "only a minute"
  /** a private car stops in front of a shop, hazard lights on, the driver runs in and comes back with something */
  dash(P) {
    const g = this.g, h = g.sky.hours, M = this.mood; if (!M.row2 || h < 6.5 && h > 3 || this.L.filter(c => c.stopAt?.k === 'dash').length >= M.row2 || !g.people?.ok) return; const X = g.cars.traffic.filter(c => /^(hatch|sedan|suv|ev|sport|pickup)$/.test(c.type) && !c.stopAt && !c.whim && !c.piled && !c.duty && !c.mission && c.link && (c.link.off.length > 1 || c.link.w > 5.4 && !c.link.two) && c.lane === c.link.off.length-1 && (c.x-P.x)**2+(c.z-P.z)**2 < 150*150);
    for (let i = 0; i < 4 && X.length; i++) { const c = X.splice(Math.floor(R()*X.length), 1)[0], l = c.link, D = g.town.riders.doors(l), q = D?.food.filter(q => this.can(c, l, q[0]) && q[0]-c.s < 90); if (!q?.length) continue; const [s, x, z] = one(q); this.stop(c, { l, s, k:'dash', x, z, lat:this.over(c, l, s, .15), dwell:120, step:this.run }); return; }
  }
  run = (c, S) => {
    const g = this.g, near = (c.x-g.player.pos.x)**2+(c.z-g.player.pos.z)**2 < 90*90; c.haz = true; if (S.p) return !!S.back; if (S.far !== undefined || !near) { S.far ??= of(SERVICE.shop)+12; return S.t > S.far; } if (S.t < .9) return false;
    const w = c.drv || g.people.newDriver(c), v = c.v; if (!w || !v) { S.far = 20; return false; } const p = S.p = g.people.add(w.av, { state:'watch' }), m = v.model, W = m.wid/2+.5, H = m.len/2+.7, at = (a, b) => [c.x+sin(c.yaw)*a+cos(c.yaw)*b, c.z+cos(c.yaw)*a-sin(c.yaw)*b]; Object.assign(p, { k:w.k, wear:(w.wear || []).slice(), keep:true, own:'scene', state:'scene', onRoad:true, yaw:c.yaw+1.2, brain:this.shop }); [p.x, p.z] = at(.3, W); p.y = g.phys.floor(p.x, p.z, c.y+1.4, 3) ?? c.y;
    c.drv = w; c.out = p; if (c.doorT) { c.doorT[0] = 1; g.after(.7, () => { c.doorT[0] = 0; }); } g.sound.play('car_door_open', { x:c.x, y:c.y+1, z:c.z, vol:.5, ref:4 }); p.job = { c, S, W:[at(.3, W), at(-H, W), at(-H, -W), [S.x, S.z]], i:1, d:1, t:0, in:0, x:c.x, z:c.z }; return false;
  };
  shop = (p, dt) => {
    const g = this.g, J = p.job, c = J.c; if (c.gone || c === g.player.car || hypot((c.v?.x ?? c.x)-J.x, (c.v?.z ?? c.z)-J.z) > 3) { J.S.back = true; if (c.out === p) c.out = null; if (!J.lost) { J.lost = true; J.t = 0; p.inside = false; p.mood = 1; p.bark('ride_gone', 1); if (c === g.player.car) g.emit('crime', { kind:'theft', x:p.x, z:p.z, by:'player', p }); } if ((J.t += dt) < 6 && goTo(g.combat, p, c.v?.x ?? c.x, c.v?.z ?? c.z, 5, dt, 1.6) || J.t >= 6) this.free(p); return; }
    if (J.in > 0) { p.v = 0; if ((J.in -= dt) <= 0) { p.inside = false; J.d = -1; J.i--; const L = this.mood.take || [['shopping_bag', 1]]; let t = R()*L.reduce((a, q) => a+q[1], 0), k = L[0][0]; for (const q of L) if ((t -= q[1]) <= 0) { k = q[0]; break; } p.wear.push([k, 'handR']); } return; }
    const q = J.W[J.i]; J.t += dt; if (!goTo(g.combat, p, q[0], q[1], J.d > 0 ? 2.1 : 2.4, dt, .5) && J.t < 13) return; J.t = 0; if (J.d > 0 && J.i === 3) { p.inside = true; J.in = of(SERVICE.shop); return; } J.i += J.d; if (J.i >= 0) return; J.S.back = true; c.out = null; g.people.remove(p); g.sound.play('car_door_close', { x:c.x, y:c.y+1, z:c.z, vol:.55, ref:4 });
  };
  free(p) { p.job = null; p.brain = null; p.own = null; p.keep = p.onRoad = false; p.state = 'walk'; p.edge = null; p.until = 0; }
}
