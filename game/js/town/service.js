// Whoever stops in the street for somebody: buses at their stops where people get off and on, taxis that are waved down or let somebody out, vans that deliver in the second row with hazard lights. How often: SERVICE in data/traffic.js.
// c.stopAt = { l, s, k, lat, t, dwell } is all the driver needs (Cars.wish): where on his street he stops and how far he pulls over; here it is given, ended, and people come and go.
import { SERVICE } from '../../data/traffic.js';
import { goTo } from '../combat/brains.js';
import { clamp, damp } from '../core/util.js';
const R = Math.random, of = ([a, b]) => a+R()*(b-a), one = L => L[Math.floor(R()*L.length)], A = {}, { hypot, min, max, abs, sin, cos } = Math;
export class Service {
  constructor(g) { this.g = g; this.t = 0; this.L = []; this.last = new Map(); this.taxiT = 6; this.vanT = 10; this.n = 0; }
  /** bus stops by street: the street on whose right side they stand */
  stops() {
    const g = this.g, S = g.props?.all('busstop') || []; if (S.length === this.n) return; this.n = S.length; this.by = new Map(); for (const b of S) { if (b.on === undefined) { b.on = null; let bd = 11; for (const l of g.graph.near(b.x, b.z, 26)) { if (!l.go || l.len < 24) continue; const q = g.graph.project(l, b.x, b.z); if (q.o < 0 || q.d > bd || q.s < 8 || q.s > (l.stop || l.len)-4) continue; bd = q.d; b.on = { l, s:q.s }; } } if (b.on) { let L = this.by.get(b.on.l); if (!L) this.by.set(b.on.l, L = []); L.push(b); } }
  }
  /** how far to the side the middle of a vehicle stands when it has pulled over */
  over(c, l, gap = .3) { return l.mid+l.w/2-this.g.cars.eyes.wide(c)-gap-l.off[c.lane]; }
  /** enough way left to brake gently */
  can(c, l, s) { return s > c.s+c.speed*c.speed/3+3 && s < (l.stop || l.len)-3-this.g.cars.eyes.half(c); }
  update(dt) {
    const g = this.g, K = g.cars, T = g.town; if (!K || !T.L || dt <= 0) return; for (const c of K.traffic) if (c.haz) c.blink = g.time*1.45%1 < .5 ? 1 : 0; for (let i = this.L.length-1; i >= 0; i--) { const c = this.L[i], S = c.stopAt; if (c.gone || !c.ai || !S || c.link !== S.l || c.s > S.s+5) { this.end(c); this.L.splice(i, 1); continue; } if (c.speed < .3 && abs(c.s-S.s) < 3.5) { S.on = true; S.t += dt; if (S.step?.(c, S, dt) || S.t > S.dwell) { this.end(c); this.L.splice(i, 1); } } else if ((S.way = (S.way || 0)+dt) > 40) { this.end(c); this.L.splice(i, 1); } }
    if ((this.t -= dt) > 0) return; this.t = .3; this.stops(); const P = g.player.pos;
    for (const c of K.traffic) { if (c.stopAt || c.rider || c.whim || c.piled || !c.link || c.type !== 'bus' && c.type !== 'sherut') continue; const l = c.link, L = this.by?.get(l); if (!L || c.lane !== l.off.length-1) continue; for (const b of L) { const s = b.on.s+2; if (c.past === b || !this.can(c, l, s) || s-c.s > 60 || (b.busT || 0) > g.time) continue; c.past = b; this.stop(c, { l, s, k:'bus', b, lat:this.over(c, l), dwell:of(SERVICE.bus), step:this.bus }); break; } }
    if ((this.taxiT -= .3) <= 0) { this.taxiT = of(SERVICE.taxi); this.taxi(P); } if ((this.vanT -= .3) <= 0) { this.vanT = of(SERVICE.van); this.van(P); }
  }
  stop(c, S) { S.t = 0; c.stopAt = S; this.L.push(c); }
  end(c) { c.stopAt = null; if (c.haz) { c.haz = false; c.blink = 0; } }
  /** the point beside a vehicle where one gets on: along = metres before its middle */
  door(c, along) { const w = this.g.cars.eyes.wide(c)+.3, s = sin(c.yaw), k = cos(c.yaw); return [c.x+s*along-k*w, c.z+k*along+s*w]; }
  // ------------------------------------------------------------------ buses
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
  board = (p, dt) => { const J = p.job, c = J.c, [x, z] = this.door(c, J.along); J.t += dt; if (goTo(this.g.combat, p, x, z, 1.7, dt, .55)) { this.g.people.remove(p); return; } if (c.gone || c.speed > 1 || J.t > 16) { p.job = null; p.brain = null; p.own = null; p.keep = p.onRoad = false; p.state = 'walk'; p.edge = null; p.until = 0; } };
  /** somebody gets out and goes his way */
  letOut(x, z, c, n = R() < .7 ? 1 : 2) { const g = this.g, T = g.town, W = T.ways, k = W.near(x, z, 50); if (k < 0) return null; const q = T.company(T.rhythm.pick(T.rhythm.area(x, z), R()), n); if (!q) return null; const y = W.y(k); q.goal = T.goals.pick(q.type, k, T.rhythm.day, T.rhythm.hour); q.h = -1; q.node = k; q.m.forEach((m, i) => { m.x0 = x+i*.4; m.z0 = z; m.y0 = y; m.t0 = T.t; m.tx = W.X[k]+m.lat; m.tz = W.Z[k]; m.ty = y; }); T.aim(q, T.t); for (const m of q.m) m.dyaw = m.yaw; return q; }
  // ------------------------------------------------------------------ taxis
  /** a free taxi and somebody at the kerb ahead of it who wants to go home; or it lets somebody out */
  taxi(P) {
    const g = this.g, G = g.graph, T = g.town, near = c => (c.x-P.x)**2+(c.z-P.z)**2 < 130*130, X = g.cars.traffic.filter(c => c.type === 'taxi' && !c.stopAt && !c.whim && !c.piled && c.link && c.lane === c.link.off.length-1 && c.speed > 2 && near(c)); if (!X.length) return; const c = one(X), l = c.link; if (l.off.length < 2 && !l.two && l.w < 5) return;
    if (c.fare === undefined) c.fare = R() < .5; if (c.fare) { const s = c.s+c.speed*c.speed/3+10+R()*20; if (!this.can(c, l, s)) return; this.stop(c, { l, s, k:'taxi', lat:this.over(c, l, .4), dwell:of(SERVICE.pay), step:(c, S) => { if (S.t > S.dwell-1.5 && !S.out) { S.out = true; const [x, z] = this.door(c, -.5); this.letOut(x, z, c); g.sound.play('car_door_close', { x:c.x, y:c.y+1, z:c.z, vol:.6, ref:4 }); c.fare = false; } return false; } }); return; }
    let b = null, bs = 1e9; for (const q of T.list) { if (q.st !== 'walk' || q.n > 3 || q.run || q.boards || q.leg === 'in' || (q.d2 ?? 0) > 150*150) continue; const m = q.m[0], e = G.project(l, m.x0, m.z0); if (e.o < l.mid+l.w/2-.3 || e.o > l.mid+l.w/2+4.2 || e.s < c.s+c.speed*c.speed/3+12 || e.s > min(c.s+75, (l.stop || l.len)-8) || e.s > bs) continue; bs = e.s; b = q; } if (!b) return;
    const t = T.t; T.now(b, t); T.stand(b, t, 30); const e = b.m[0]; e.p.pose = 'hail'; for (const m of b.m) { m.yaw = Math.atan2(c.x-m.x0, c.z-m.z0); T.put(m); } this.stop(c, { l, s:bs, k:'taxi', lat:this.over(c, l, .4), dwell:9, q:b, step:(c, S, dt) => { const q = S.q; if (!T.list.includes(q) || q.st === 'whole') { const p = q.m?.[0]?.p; if (p && !p.gone && !S.w && T.loose(p)) { S.w = true; this.walkIn(p, c, -.6); } return S.t > 7; } if (!q.boards) { this.getOn(q, ...this.door(c, -.6)); S.dwell = S.t+q.tt-T.t+1.6; c.fare = true; } return false; } });
  }
  // ------------------------------------------------------------------ vans
  /** by day in front of a shop, where the others still get past */
  van(P) {
    const g = this.g, h = g.sky.hours; if (h < SERVICE.hours[0] || h > SERVICE.hours[1] || g.life?.day === 6 || this.L.filter(c => c.stopAt?.k === 'van').length >= SERVICE.vans) return; const X = g.cars.traffic.filter(c => /^(van|truck|pickup)$/.test(c.type) && !c.stopAt && !c.whim && !c.piled && c.link && c.link.off.length > 1 && c.lane === c.link.off.length-1 && (c.x-P.x)**2+(c.z-P.z)**2 < 180*180); if (!X.length) return; const c = one(X), l = c.link, D = g.town.riders.doors(l), q = D && [...D.food, ...D.house].map(q => q[0]).filter(s => this.can(c, l, s)), s = q?.length ? one(q) : c.s+c.speed*c.speed/3+14; if (!this.can(c, l, s)) return;
    this.stop(c, { l, s, k:'van', lat:this.over(c, l, .15), dwell:of(SERVICE.unload), step:(c, S) => { c.haz = true; return false; } });
  }
}
