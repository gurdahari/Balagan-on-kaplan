// The Gordon pool: people who swim their lanes, catch their breath at the wall, climb out, lie on the dark loungers under the parasols and go back in. One stands at the counter and tells the price.
import { clamp, damp, dampAngle } from '../core/util.js';
import { POOL } from '../../data/marina.js';
import { map2uv } from '../../data/beach.js';
import { WORDS, SUNNY } from '../../data/beach_people.js';
import { grow, inPool, poolTop, SWIM } from '../world/marina.js';
import { Group, place } from './shorebase.js';
const R = Math.random, PI = Math.PI, DEG = PI/180, LANE = 2.5, CAPS = [[.90,.90,.92,1],[.08,.20,.55,1],[.74,.08,.10,1],[.93,.72,.10,1],[.05,.05,.06,1],[.10,.48,.54,1]];
export class Pool extends Group {
  constructor(S, d) {
    super(S, d); this.least = 1; const P = POOL, g = S.g, [u0, v0, an] = P.lane, c = Math.cos(an*DEG), s = Math.sin(an*DEG); this.top = poolTop((x, z) => g.city.T(x, z)); this.wet = this.top-.13; this.f = [u0, v0, c, s]; this.ahead = Math.atan2(.95186*c+.30650*s, .30650*c-.95186*s); this.W = grow(P.main, 1.05);
    const q = P.main.map(([u, v]) => [-(u-u0)*s+(v-v0)*c, (u-u0)*c+(v-v0)*s]), xs = q.map(p => p[0]), a = Math.min(...xs), b = Math.max(...xs); this.lanes = [];
    for (let x = Math.floor(a/LANE)*LANE+LANE/2; x < b; x += LANE) { if (x < a+.9 || x > b-.9) continue; const Y = []; q.forEach((p, i) => { const r = q[(i+1)%q.length]; if ((p[0] > x) !== (r[0] > x)) Y.push(p[1]+(r[1]-p[1])*(x-p[0])/(r[0]-p[0])); }); Y.sort((a, b) => a-b); let e = null; for (let i = 0; i+1 < Y.length; i += 2) if (!e || Y[i+1]-Y[i] > e[1]-e[0]) e = [Y[i], Y[i+1]]; if (e && e[1]-e[0] > 18) this.lanes.push({ x, a:e[0], b:e[1], m:[] }); }
    this.beds = (g.beach?.L?.bed || []).filter(b => b.vv === 1 && inPool(b.u, b.v)); const n = d.want, wet = g.sky.rain > .12, sun = SUNNY[S.month-1], lie = wet ? 0 : Math.round(n*clamp(.22+sun*.45)); for (let i = 0; i < n; i++) { const p = this.man(this.x, this.z, 0); if (!p) break; p.fixed = true; p.y = this.top; if (R() < .8) { p.wear = p.wear.filter(w => w[1] !== 'head'); p.wear.push(['swimcap', 'head', null, CAPS[R()*CAPS.length|0]]); } p.sh.v = .75+R()*.55; if (i < lie && this.bed(p)) { p.x = p.sh.bed.x; p.z = p.sh.bed.z; this.lie(p); p.sh.t *= R(); } else if (!this.lane(p, true)) { this.m.pop(); S.lose(p, true); break; } }
    const [du, dv, da] = P.desk, [x, z] = place(du, dv), yaw = Math.atan2(-.30650, .95186)+da*DEG, k = g.sky.hours, D = this.desk = [x, z]; { const p = this.man(x-Math.sin(yaw)*.72, z-Math.cos(yaw)*.72, yaw, { f:R() < .5 ? 1 : 0 }); if (p) { p.fixed = true; p.y = this.top; p.sh.desk = 1; p.wear = p.wear.filter(w => w[0] !== 'swimcap'); p.act('idle_neutral_1', { at:R()*2 }); this.clerk = p; } }
    this.door = g.life?.spot({ x:D[0]+Math.sin(yaw)*.8, z:D[1]+Math.cos(yaw)*.8, y:this.top, r:1.5, name:WORDS.pool, tags:'sport', pull:1, acts:[{ id:'pool_ask', he:WORDS.pool_ask[0], en:WORDS.pool_ask[1], best:60, kind:'talk', k:.1, run:() => { this.S.said = 0; this.say(this.clerk, g.life.day === 6 ? 'sea_pool_sat' : 'sea_pool_day', 1, 'player'); return 1; } }] });
  }
  /** lane coordinates (across, along) -> world */
  xz(x, y) { const [u0, v0, c, s] = this.f; return place(u0+y*c-x*s, v0+y*s+x*c); }
  uv(x, y) { const [u0, v0, c, s] = this.f; return [u0+y*c-x*s, v0+y*s+x*c]; }
  /** a lounger that is free */
  bed(p) { const L = this.beds.filter(b => !b.by); if (!L.length) return null; const b = L[R()*L.length|0]; b.by = p; return p.sh.bed = b; }
  lie(p) { const h = p.sh, b = h.bed; h.st = 'bed'; h.t = 50+R()*130; p.yaw = b.yaw; p.y = this.top; p.act('lounge', { fade:.5, at:R()*3 }); }
  /** the lane with the fewest people; now = he is already swimming */
  lane(p, now) { const L = this.lanes.filter(l => l.m.length < 3).sort((a, b) => a.m.length-b.m.length || R()-.5)[0], h = p.sh; if (!L) return null; L.m.push(p); h.lane = L; h.dir = R() < .5 ? 1 : -1; h.laps = 3+(R()*9|0); h.clip = R() < .62 ? 'swim_crawl' : 'swim_breast'; if (h.clip === 'swim_breast') h.v *= .72; h.x = L.x+h.dir*.55; h.y = now ? L.a+2+R()*(L.b-L.a-4) : h.dir > 0 ? L.a+.5 : L.b-.5; if (now) this.swim(p); return L; }
  swim(p) { const h = p.sh; h.st = 'swim'; p.yaw = this.ahead+(h.dir > 0 ? 0 : PI); p.act(h.clip, { fade:.45, at:R()*1.7 }); }
  out(p) { const h = p.sh, m = h.lane?.m, i = m ? m.indexOf(p) : -1; if (i >= 0) m.splice(i, 1); h.lane = null; }
  /** the way on the boards round the basin, corner by corner; a, b = [u, v] */
  path(a, b) {
    const W = this.W, n = W.length, near = p => { let k = 0, t = 0, d = 1e9; for (let i = 0; i < n; i++) { const o = W[i], q = W[(i+1)%n], x = q[0]-o[0], y = q[1]-o[1], e = clamp(((p[0]-o[0])*x+(p[1]-o[1])*y)/(x*x+y*y)), f = Math.hypot(o[0]+x*e-p[0], o[1]+y*e-p[1]); if (f < d) { d = f; k = i; t = e; } } const o = W[k], q = W[(k+1)%n]; return [k, [o[0]+(q[0]-o[0])*t, o[1]+(q[1]-o[1])*t]]; }, [i, p] = near(a), [j, q] = near(b), len = L => { let s = 0; for (let m = 1; m < L.length; m++) s += Math.hypot(L[m][0]-L[m-1][0], L[m][1]-L[m-1][1]); return s; };
    const go = w => { const L = [p]; for (let k = i, m = 0; k !== j && m <= n; m++) { L.push(W[w > 0 ? (k+1)%n : k]); k = (k+w+n)%n; } L.push(q); return L; }, A = go(1), B = go(-1); return [...(i === j ? [p, q] : len(A) < len(B) ? A : B), b].map(e => place(...e));
  }
  walk(p, to, then) { const h = p.sh; h.st = 'walk'; h.way = undefined; h.go = this.path(map2uv(p.x, -p.z), to); h.then = then; p.act(null, { fade:.3 }); }
  /** out of the water over the edge, or into it; k = place at the end of the lane */
  edge(p, k) { const h = p.sh, L = h.lane; h.st = k; h.t = 0; h.end9 = h.y > (L.a+L.b)/2 ? 1 : -1; p.v = 0; if (k === 'climb') p.act('swim_tread', { fade:.2 }); }
  step(p, dt) {
    const h = p.sh; if (h.desk) { p.v = 0; return; } const L = h.lane, fast = this.bye;
    if (h.st === 'swim') {
      const v = h.v*(fast ? 1.35 : 1); h.y += h.dir*v*dt; h.x = damp(h.x, L.x+h.dir*.55, 1.5, dt); const left = h.dir > 0 ? L.b-h.y : h.y-L.a; p.v = 0; p.yaw = dampAngle(p.yaw, this.ahead+(h.dir > 0 ? 0 : PI), 5, dt); p.y = this.wet+.05+Math.sin(this.S.time*1.3+h.i)*.015;
      if (left < 1.0) { if (fast || --h.laps <= 0) this.edge(p, 'climb'); else if (R() < .3) { h.st = 'rest'; h.t = 5+R()*11; p.act('swim_tread', { fade:.4 }); if (R() < .5) this.say(p, 'sea_pool', .6); } else h.dir = -h.dir; } else if (p.d2 < 144 && (h.sp = (h.sp || 0)-dt) < 0) { h.sp = h.clip === 'swim_crawl' ? .9 : 1.9; this.S.sound('step_wet_1', p.x, this.wet, p.z, .12, 1.25); } }
    else if (h.st === 'rest') { p.v = 0; const e = h.dir > 0 ? L.b-.45 : L.a+.45; h.y = damp(h.y, e, 2, dt); p.y = this.wet+.03; if ((h.t -= dt) < 0 || fast) { h.dir = -h.dir; h.st = 'swim'; p.act(h.clip, { fade:.5 }); } }
    else if (h.st === 'climb') { h.t += dt; const k = clamp((h.t-.35)/1.15), e = h.end9 > 0 ? L.b : L.a; h.y = e+h.end9*(-.45+1.5*k); p.y = this.wet+(this.top-this.wet)*clamp(k*2.2)-.62*Math.sin(clamp(k*1.25)*PI)*.35; p.yaw = dampAngle(p.yaw, this.ahead+(h.end9 > 0 ? 0 : PI), 7, dt); if (h.t > .4 && !h.up) { h.up = 1; p.act(null, { fade:.45 }); } p.v = h.up ? 1.0 : 0; if (k >= 1) { h.up = 0; const w = this.uv(h.x, h.y); [p.x, p.z] = place(...w); this.out(p); if (fast) this.leave(p); else if (this.S.g.sky.rain > .12 || !this.bed(p)) this.leave(p); else this.walk(p, [h.bed.u, h.bed.v], 'bed'); return; } }
    else if (h.st === 'dip') { h.t += dt; const k = clamp(h.t/1.0), e = h.end9 > 0 ? L.b : L.a; h.y = e+h.end9*(1.05-1.5*k); p.y = this.top+(this.wet-this.top)*k*k; p.v = k < .5 ? .8 : 0; if (k > .5 && !h.up) { h.up = 1; p.act('swim_tread', { fade:.3 }); this.S.sound('step_wet_1', p.x, this.wet, p.z, .4, .7); } if (k >= 1) { h.up = 0; h.dir = -h.end9; this.swim(p); } }
    else if (h.st === 'bed') { p.v = 0; if ((h.t -= dt) < 0 || fast) { h.bed.by = null; h.bed = null; if (fast) { this.leave(p); return; } if (this.lane(p)) { const l = h.lane; this.walk(p, this.uv(h.x, h.dir > 0 ? l.a-1.05 : l.b+1.05), 'dip'); } else this.leave(p); } return; }
    else if (h.st === 'walk') { const w = h.go[0]; if (!w || this.S.to(p, dt, w[0], w[1], fast ? 3.8 : 1.15+h.i%3*.1) < .3) { h.go.shift(); if (h.go.length < 1) { p.v = 0; if (h.then === 'bed') { p.x = h.bed.x; p.z = h.bed.z; this.lie(p); } else if (h.then === 'dip') { h.y = h.dir > 0 ? h.lane.a : h.lane.b; this.edge(p, 'dip'); } else this.gone(p); return; } } const [u, v] = map2uv(p.x, -p.z); p.y = damp(p.y, inPool(u, v) ? this.top : this.S.floor(p.x, p.z), 9, dt); return; }
    if (h.lane) { const [x, z] = this.xz(h.x, h.y); p.x = x; p.z = z; }
  }
  /** through the gate and away */
  leave(p) { const [u, v] = POOL.gate, h = p.sh; if (h.bed) { h.bed.by = null; h.bed = null; } this.walk(p, [u+.9, v+1.6], 'gone'); h.go.push(place(u, v), place(u-1.6, v-3.4)); }
  gone(p) { const i = this.m.indexOf(p); if (i >= 0) this.m.splice(i, 1); this.S.home(p); if (!this.m.some(q => !q.sh?.desk)) this.over ||= this.bye && (this.close(), true); }
  /** closing time, or danger: they swim to the wall, climb out and go through the gate */
  end() { if (this.over) return; if (!this.m.length) { this.drop(); return; } this.bye = true; if (this.clerk && this.m.length < 2) this.drop(); }
  close() { this.done(); for (const p of [...this.m]) this.S.home(p); this.m.length = 0; }
  update(dt) {
    let n = 0; for (const p of this.m) { const h = p.sh; if (!h?.lane || n >= SWIM.value.length || h.st === 'walk') continue; SWIM.value[n++].set(h.x, h.y, h.dir, h.st === 'swim' ? h.clip === 'swim_crawl' ? 1 : .55 : .32); } while (n < SWIM.value.length && SWIM.value[n].w) SWIM.value[n++].w = 0;
    if ((this.k = (this.k || 9)-dt) < 0) { this.k = 16+R()*20; this.say(this.m[R()*this.m.length|0], 'sea_pool', .6); }
  }
  /** somebody is struck: those beside him stop and look, the others swim on */
  hurt(p) { for (const q of this.m) if (q !== p && q.sh?.st === 'swim' && Math.hypot(q.x-p.x, q.z-p.z) < 9) { q.sh.st = 'rest'; q.sh.t = 4+R()*4; q.act('swim_tread', { fade:.3 }); this.S.look(q, p.x, this.top+.5, p.z); } this.say(this.m.find(q => q !== p && Math.hypot(q.x-p.x, q.z-p.z) < 20), 'sea_bump', .7, 'player'); }
  bumped(p) { if (this.calm > this.S.time) return; this.calm = this.S.time+9; this.say(p, 'sea_pool', 1, 'player'); }
  left(p) { if (!p) return; for (const b of this.beds) if (b.by === p) b.by = null; for (const l of this.lanes) { const i = l.m.indexOf(p); if (i >= 0) l.m.splice(i, 1); } }
  done() { this.door?.end(); this.door = null; for (const b of this.beds) b.by = null; for (const v of SWIM.value) v.w = 0; }
}
