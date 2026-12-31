// The people of the beach: who plays, dances, trains or lies in the sun where, on which day, at which hour and in which weather (data/beach_people.js).
// One group = one object with its people. They are there when the player comes near, go home on foot when their time is over, run when there is danger, and answer when somebody walks through their game.
//   shore.js the engine and everything that needs no ball · shoreball.js football, volleyball, matkot (the player may join) · shoresea.js surfers and their waves · shorepool.js the Gordon pool
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, hash, loadPack } from '../core/util.js';
import { B, NQ, PN } from '../actors/anim.js';
import { dressAs, Faces } from '../actors/looks.js';
import { THINGS, BEACHES, FLOOR, map2uv } from '../../data/beach.js';
import { GROUPS, COURTS, FOOT, GUARDS, SUNSET, SUNNY, LOOKS, CAST } from '../../data/beach_people.js';
import { gear } from './gear.js';
import { Group, place, sea, edge, LV } from './shorebase.js';
import { Circle, Volley, Matkot, Join } from './shoreball.js';
import { Surf } from './shoresea.js';
import { Pool } from './shorepool.js';
const R = Math.random, PI = Math.PI, TAU = PI*2, UP = new THREE.Vector3(0, 1, 0), T0 = new Float32Array(PN);
/** no kind takes more than this share of the people there can be */
const SHARE = { dance:.38, drums:.38, sun:.2, dusk:.2, yoga:.25, circle:.3, pool:.34 };
const CLOTH = [.86,.84,.78], DARK = [.09,.09,.10], STEEL = [.7,.71,.73];
/** how far the things of the beach reach: a game keeps away from them */
const WIDE = { bed:1, para:.7, tent:2.4, hex:3.3, hut:5, roof:8, vpost:8.6, light:.3, cloth:0, hasake:2, swing:3.5, climb:4.5, ship:4.5, sign:.8, cabana:2, pile:1.4, lounge:1.2 };
/** things that are not in the pack: origin = grip of the right hand, +Y thumb, +Z fingers, +X out of the palm */
const THING = {
  volleyball(p) { for (const [a, b, c] of [[0, 1.05, [.93,.74,.10]], [1.05, 2.09, [.93,.92,.88]], [2.09, PI, [.10,.26,.56]]]) p.dome(0, 0, 0, .105, .105, .105, a, b, c, 0, 14, 4); },
  matball(p) { p.dome(0, 0, 0, .024, .024, .024, 0, PI, [.05,.06,.10], 0, 8, 6); },
  board(p) { const W = [.93,.92,.87]; p.dome(0, -.035, 0, .265, .036, 1.12, 0, PI, W, 0, 20, 8); p.dome(0, -.0345, 0, .035, .037, 1.08, 0, PI, [1,1,1], 1, 14, 6); p.dome(0, -.034, .52, .20, .0365, .34, 0, PI, [1,1,1], 1, 14, 6); for (const x of [-.09, 0, .09]) p.box(x, -.11, -.86, .006, .10, .10, DARK); },
  rod(p) { p.tube([0,-.50,0], [0,.20,0], .013, .011, [.13,.12,.12], 0, 7); p.tube([0,.20,0], [0,2.9,.10], .008, .0025, [.22,.10,.08], 0, 5); p.dome(.02, .14, .05, .025, .032, .032, 0, PI, STEEL, 3, 9, 6); p.box(.055, .14, .05, .05, .008, .008, STEEL); },
  seatowel(p) { p.box(0, .012, 0, .78, .014, 1.72, [1,1,1], 1); for (const z of [-.70, -.62, .62, .70]) p.box(0, .0195, z, .78, .0022, .045, CLOTH); },
  swimcap(p) { p.dome(0, .120, .002, .0995, .124, .1235, 0, 1.92, [1,1,1], 1, 18, 9); },
  speaker(p) { p.box(0, .33, 0, .38, .64, .34, DARK); for (const [y, r] of [[.20, .145], [.50, .075]]) { p.dome(0, y, .160, r, r, .022, 0, PI, [.16,.16,.17], 0, 14, 6); p.dome(0, y, .176, r*.36, r*.36, .014, 0, PI, [.05,.05,.05], 0, 9, 4); } p.box(0, .665, 0, .16, .03, .04, [.2,.2,.21]); },
};
/** folk dancing on the floor of Gordon: a ring that goes left and right in step, a smaller one, some by themselves, a loudspeaker, people on the low wall who watch and clap */
class Dance extends Group {
  constructor(S, d) {
    super(S, d); const n = d.want, a = clamp(Math.round(n*.46), 6, 14), b = n-a > 11 ? Math.round(n*.24) : 0, ring = (c, u, v, dir) => { const [x, z] = place(u, v), q = { n:c, r:Math.max(.95, c*.87/TAU), x, z, a:R()*TAU, dir, m:[] }; for (let i = 0; i < c; i++) { const a = i/c*TAU+q.a, p = this.man(x+Math.sin(a)*q.r, z+Math.cos(a)*q.r, a+PI); if (!p) break; p.sh.ring = q; p.sh.a = i/c*TAU; q.m.push(p); } return q; };
    this.k = 2; this.next = 0; this.rings = [ring(a, 110.9, 1292.4, 1)]; if (b) this.rings.push(ring(b, 110.7, 1281.6, -1)); const O = [[108.1,1287.2],[113.4,1286.6],[107.9,1298.6],[113.8,1299.4]], alone = Math.min(4, Math.round((n-a-b)*.4)); for (let i = 0; i < alone; i++) { const [x, z] = place(...O[i]), p = this.man(x, z, R()*TAU); if (!p) break; p.sh.solo = 1; p.sh.until = 0; }
    const [w] = FLOOR.wall, N = n-this.m.length; for (let i = 0; i < N; i++) { const [x, z] = place(w+.1, 1278.6+(i+.5)/N*21+(R()-.5)), p = this.man(x, z, S.yawOf(180)+(R()-.5)*.2); if (!p) break; p.fixed = true; p.y = S.floor(x, z)-.08; p.sh.sit = 1; p.sh.until = 4+R()*12; p.act(['sit_look','sit_chair','sit_relaxed'][i%3], { at:R()*3 }); }
    this.music = null; this.box = place(107.2, 1276.6); this.turn(0);
  }
  /** all in step: to the left, on the spot, to the right */
  turn(dt) { if ((this.next -= dt) > 0) return; const L = [['hora_l', 11.52, -1], ['clap_high', 3.2, 0], ['hora_r', 11.52, 1], ['dance_mizrahi', 7.6, 0]]; this.k = (this.k+1)%L.length; const [c, s, w] = L[this.k]; this.next += s; this.w = w; for (const q of this.rings) { const v = w*q.dir; for (const p of q.m) p.act(v > 0 ? 'hora_r' : v < 0 ? 'hora_l' : c, { fade:.35 }); } if (w) this.say(this.m[R()*this.m.length|0], 'sea_dance', .5); }
  on() { this.next = 0; }
  update(dt) {
    if (!this.halt) { this.turn(dt); for (const q of this.rings) q.a += this.w*q.dir*.5/q.r*dt; } const [x, z] = this.box, S = this.S, near = !this.halt && Math.hypot(this.g.player.pos.x-x, this.g.player.pos.z-z) < 75; if (this.near) S.put('speaker', x, S.floor(x, z), z, S.quat(Math.atan2(this.x-x, this.z-z)));
    if (near !== !!this.music) { if (near) this.music = this.g.sound.loop?.('radio_med_1', { x, y:S.floor(x, z)+1, z, vol:.55, rate:.97, ref:7 }) || null; else { this.music?.stop?.(); this.music = null; } }
  }
  step(p, dt) {
    const h = p.sh, q = h.ring; p.v = 0; if (q) { const a = h.a+q.a; p.x = q.x+Math.sin(a)*q.r; p.z = q.z+Math.cos(a)*q.r; p.yaw = a+PI; return; } if ((h.until -= dt) > 0) return;
    if (h.solo) { h.until = 6+R()*8; p.act(['dance_mizrahi','dance_neutral','dance_mizrahi','clap_high'][R()*4|0], { fade:.4 }); } else { h.until = 7+R()*14; p.act(['sit_look','sit_chair','sit_relaxed','sit_phone'][R()*4|0], { fade:.6 }); if (R() < .4) p.gesture?.('clap_1', { mask:'upper' }); }
  }
  left(p) { for (const q of this.rings) { const i = q.m.indexOf(p); if (i >= 0) q.m.splice(i, 1); } p.fixed = false; }
  done() { this.music?.stop?.(); this.music = null; for (const p of this.m) if (p.sh?.sit) { p.fixed = false; p.y = undefined; } }
}
/** the bars: pull-ups, dips, press-ups on the ground, long rests and good advice */
class Gym extends Group {
  constructor(S, d) {
    super(S, d); this.least = 1; const [u0, v0] = d.at; this.bars = THINGS.bars.filter(b => Math.hypot(b[0]-u0, b[1]-v0) < 9 && b[3] !== 2).flatMap(([u, v, deg, kind]) => { const [x, z] = place(u, v), yaw = S.yawOf(deg), c = Math.cos(yaw), s = Math.sin(yaw); return kind === 1 ? [{ x, z, yaw:yaw+PI/2, y:-.03, clip:'gym_dip' }] : [-.3, 1.3].map((lx, i) => ({ x:x+lx*c, z:z-lx*s, yaw, y:i ? -.15 : .17, clip:'gym_pull' })); });
    for (let i = 0; i < d.want; i++) { const a = R()*TAU, r = 1.6+R()*2.4, p = this.man(this.x+Math.sin(a)*r, this.z+Math.cos(a)*r, a+PI); if (p) { p.sh.t = R()*6; p.sh.do = 'rest'; p.act('stretch_side', { at:R()*3 }); } }
  }
  step(p, dt) {
    const h = p.sh; p.v = 0; if (h.do === 'go') { const b = h.bar; if (this.S.to(p, dt, b.x, b.z, 1.3) < .16) { h.do = 'bar'; p.x = b.x; p.z = b.z; p.yaw = b.yaw; p.fixed = true; p.y = this.S.floor(b.x, b.z)+b.y*1; p.v = 0; p.act(b.clip, { fade:.35 }); h.t = 9+R()*9; } return; } if ((h.t -= dt) > 0) return;
    if (h.do === 'bar') { h.bar.by = null; h.bar = null; p.fixed = false; } const free = this.bars.filter(b => !b.by), k = R(); if (h.do !== 'bar' && free.length && k < .6) { const b = free[R()*free.length|0]; b.by = p; h.bar = b; h.do = 'go'; p.act(null); return; }
    const c = k < .72 ? 'gym_push' : k < .82 ? 'stretch_leg' : k < .92 ? 'stretch_side' : 'idle_breathe'; h.do = 'rest'; h.t = c === 'gym_push' ? 10+R()*6 : 8+R()*10; p.act(c, { fade:.5 }); this.say(p, 'sea_gym', .25);
  }
  left(p) { for (const b of this.bars) if (b.by === p) b.by = null; if (p) p.fixed = false; }
}
/** towels and loungers; and those who only came for the sunset */
class Sun extends Group {
  constructor(S, d) {
    super(S, d); this.least = 1; this.cloth = []; const dusk = d.kind === 'dusk', T = [[.82,.22,.20],[.16,.42,.66],[.90,.72,.22],[.24,.55,.47],[.86,.84,.80],[.70,.34,.52]], [u0, v0] = d.uv; let v = v0-d.wide/2+R()*4, left = d.want, k = 0;
    while (left > 0 && k++ < 30) { const n = Math.min(left, 1+(R() < .5)+(R() < .15)), u = u0+(hash(d.i, k, S.day)-.5)*(dusk ? 12 : 16); for (let i = 0; i < n; i++) { const [x, z] = place(u+(hash(k, i)-.5)*.5, v+i*1.15); if (S.floor(x, z) < -19.15 || S.blocked(x, z)) continue; const yaw = sea+(hash(k, i, 3)-.5)*.5, p = this.man(x, z, yaw); if (!p) continue; left--; this.pose(p, dusk); if (!dusk || hash(k, 9) < .4) this.cloth.push([x, z, yaw, T[Math.floor(hash(k, i, 5)*T.length)], S.floor(x, z)]); } v += 3+n*1.2+hash(k, 7)*4; if (v > v0+d.wide/2) { v = v0-d.wide/2+R()*6; } }
    // loungers of the blocks nearby, some of them taken
    if (!dusk && d.beds) for (const b of d.beds) { const p = this.man(b.x, b.z, b.yaw); if (!p) break; p.fixed = true; p.y = b.y; p.sh.bed = 1; p.act('lounge', { at:R()*3 }); p.sh.t = 1e9; }
  }
  pose(p, dusk) { const k = R(), c = dusk ? k < .62 ? 'sit_ground' : k < .8 ? 'idle_look_around' : 'shade_eyes' : k < .34 ? 'lie_back' : k < .56 ? 'lie_belly' : 'sit_ground'; p.act(c, { fade:.6, at:p.pose ? 0 : R()*3 }); p.sh.t = 25+R()*60; if (/idle|shade/.test(c)) { p.sh.t = 6+R()*10; if (c === 'shade_eyes' && R() < .5) { p.hold('film', 'upper'); p.armsEnd = p.P.time+6; } } }
  update() { const S = this.S; if (this.near) for (const [x, z, yaw, c, y] of this.cloth) S.put('seatowel', x, y, z, S.quat(yaw), c); if ((this.n = (this.n || 0)+1)%240 === 7) this.say(this.m[R()*this.m.length|0], this.d.kind === 'dusk' ? 'sea_dusk' : 'sea_sun', .5); }
  step(p, dt) { p.v = 0; const h = p.sh; if (!h.bed && (h.t -= dt) < 0) this.pose(p, this.d.kind === 'dusk'); }
  bumped(p) { if (this.calm > this.S.time) return; this.calm = this.S.time+9; this.say(p, 'sea_sun', 1, 'player'); }
}
/** those who stand (or sit) at one place and do one thing: fishing, yoga, drums, the lifeguard */
class Still extends Group {
  constructor(S, d) {
    super(S, d); this.least = 1; const k = d.kind, n = d.want; for (let i = 0; i < n; i++) {
      let x = this.x, z = this.z, yaw = 0, y = null, c = 'idle_neutral_1';
      if (k === 'fish') { [x, z] = place(d.uv[0]+(R()-.5)*3, d.uv[1]+(i-(n-1)/2)*5.5); yaw = sea+(R()-.5)*.4; c = 'fish_hold'; } else if (k === 'yoga') { const q = Math.ceil(Math.sqrt(n)); [x, z] = place(d.uv[0]+Math.floor(i/q)*2.2, d.uv[1]+(i%q-(q-1)/2)*2.3); yaw = sea; c = 'yoga_warrior'; } else if (k === 'drums') { const a = i/n*TAU, r = 1.2+n*.16, far = i%3 === 2; x += Math.sin(a)*(far ? r+1.6 : r); z += Math.cos(a)*(far ? r+1.6 : r); yaw = a+PI; c = far ? ['dance_neutral','clap_1','dance_mizrahi','sway'][R()*4|0] : 'sit_darbuka'; } else if (k === 'guard') { y = 2.55; yaw = sea; c = 'idle_look_around'; }
      const p = this.man(x, z, yaw); if (!p) continue; if (y !== null) { p.fixed = true; p.y = S.floor(x, z)-.14+y; } p.sh.c = c; p.act(c, { at:R()*2 }); p.sh.t = 8+R()*14; if (k === 'fish') p.wear.push(['rod', 'handR', null, null]); }
    this.music = null;
  }
  update() { const k = this.d.kind; if (k === 'drums') { const near = this.d2 < 90*90; if (near !== !!this.music) { if (near) this.music = this.g.sound.loop?.('drums_protest_2', { x:this.x, y:this.S.floor(this.x, this.z)+.6, z:this.z, vol:.5, rate:.92, ref:9 }) || null; else { this.music?.stop?.(); this.music = null; } } } }
  step(p, dt) {
    const h = p.sh, k = this.d.kind; p.v = 0; if ((h.t -= dt) > 0) return;
    if (k === 'fish') { if (p.pose === 'fish_cast') { p.act('fish_hold', { fade:.4 }); h.t = 14+R()*20; } else { h.t = p.act('fish_cast', { fade:.3 }) || 2; this.say(p, 'sea_fish', .3); } }
    else if (k === 'yoga') { const Y = ['yoga_dog','yoga_warrior','yoga_tree','stretch_side']; this.yk = (this.yk || 0)+(p === this.m[0]); for (const q of this.m) if (q.pose !== Y[this.yk%4]) { q.act(Y[this.yk%4], { fade:1.1 }); q.sh.t = 12; } h.t = 12; }
    else if (k === 'guard') { const c = R(); if (c < .45) { p.act('megaphone', { fade:.4 }); h.t = 4; if (!p.wear.some(w => w[0] === 'megaphone')) p.wear.push(['megaphone', 'handR', null, null]); this.say(p, 'sea_guard', .9); } else { p.act(c < .7 ? 'shade_eyes' : 'idle_look_around', { fade:.5 }); h.t = 7+R()*12; } } else h.t = 9;
  }
  done() { this.music?.stop?.(); this.music = null; }
}
/** the beach where dogs run free: people with their dogs */
class Dogs extends Group {
  constructor(S, d) { super(S, d); this.least = 1; this.dogs = []; for (let i = 0; i < d.want; i++) { const a = R()*TAU, r = 2+R()*7, x = this.x+Math.sin(a)*r, z = this.z+Math.cos(a)*r; if (S.g.city.T(x, z) < LV+.25) continue; const p = this.man(x, z, R()*TAU); if (!p) continue; p.act(['idle_look_around','talk_neutral_1','arms_crossed','shade_eyes'][i%4], { at:R()*3 }); p.sh.t = 7+R()*9; const q = S.g.life?.pets?.put?.('dog', x+1.2, z+.6, { owner:p, keep:true, yaw:R()*TAU }); if (q) { this.dogs.push(q); q.home = [this.x, this.z]; } } }
  step(p, dt) { const h = p.sh; if (h.go) { if (this.S.to(p, dt, h.go[0], h.go[1], 1.1) < .4) { h.go = null; h.t = 6+R()*10; p.act('idle_look_around', { fade:.4 }); } return; } p.v = 0; if ((h.t -= dt) > 0) return; const a = R()*TAU, r = R()*9, x = this.x+Math.sin(a)*r, z = this.z+Math.cos(a)*r; if (this.g.city.T(x, z) > LV+.3 && !this.S.blocked(x, z)) h.go = [x, z]; else h.t = 2; }
  update(dt) { for (const q of this.dogs) if (!q.gone && (q.shT = (q.shT || R()*3)-dt) < 0) { q.shT = 2+R()*5; const a = R()*TAU, r = R()*13, x = this.x+Math.sin(a)*r, z = this.z+Math.cos(a)*r; if (this.g.city.T(x, z) > LV-.25) try { q.go?.(x, z, 2+R()*4.5); } catch { q.gone = true; } } }
  done() { for (const q of this.dogs) if (!q.gone) try { this.g.life.pets.drop(q); } catch { /* gone already */ } this.dogs.length = 0; }
}
const KIND = { circle:Circle, volley:Volley, matkot:Matkot, dance:Dance, gym:Gym, sun:Sun, dusk:Sun, surf:Surf, pool:Pool, fish:Still, yoga:Still, drums:Still, guard:Still, dogs:Dogs };
// ------------------------------------------------------------------ the engine
export class Shore {
  constructor(g) {
    this.g = g; g.shore = this; this.all = new Set(); this.fear = { x:0, z:0, r:0, t:0 }; this.time = 0; this.k = 0; this.day = 0; this.live = new Map(); this.F = new Faces(); this.max = { low:18, medium:40, high:64, ultra:80 }[g.R.preset] || 40; this.far = g.R.preset === 'low' ? 110 : 145; this.q = new THREE.Quaternion(); this.loaded = 0; this.list = this.table();
    g.on('bump', p => p.sh?.g?.bumped?.(p)); g.on('harm', e => e.p?.sh?.g?.hurt(e.p, e.by)); g.on('shot', e => { this.danger(e.x, e.z, 130, 150); this.spread(e, 130, .6); });
  }
  /** how many people of the beach there are */
  get n() { return this.all.size; }
  /** a gun or a shot: nobody new comes near for a while, and whoever goes home runs */
  danger(x, z, r, s) { const F = this.fear; if (F.t > this.time && r < F.r && Math.hypot(x-F.x, z-F.z) < F.r) { F.t = Math.max(F.t, this.time+s); return; } F.x = x; F.z = z; F.r = r; F.t = Math.max(F.t, this.time+s); }
  afraid(x, z) { const F = this.fear; return F.t > this.time && Math.hypot(x-F.x, z-F.z) < F.r; }
  /** one group runs, those near by see it and run, too */
  spread(o, r = 48, t = 1.2) { for (const q of this.live.values()) if (q !== o && q.d.kind !== 'surf' && !q.over && !q.warned) { const d = Math.hypot(q.x-o.x, q.z-o.z); if (d > r || !this.afraid(q.x, q.z)) continue; q.warned = true; this.g.after(t+d*.012+R()*1.4, () => { q.halt = 0; q.end(); }); } }
  yawOf(deg) { return sea+deg*PI/180; }
  /** all groups with their places in the world */
  table() {
    const L = GROUPS.map(d => ({ ...d })); THINGS.vpost.forEach(([u, v, deg], i) => { L.push({ id:'court'+i, kind:'volley', at:[u, v], deg, court:i, foot:FOOT.includes(i), n:[4, 4], row:2, beach:this.beach(v) }); }); for (const [i, mo, a, b] of GUARDS) { const h = THINGS.hut[i]; L.push({ id:'guard'+i+'_'+mo[0], kind:'guard', hut:i, at:[h[0], h[1]], deg:h[2], d:'0123456', mo, h:[a, b], n:[1, 1], row:0 }); }
    L.forEach((d, i) => { d.i = i; if (d.map) { d.x = d.at[0]; d.z = -d.at[1]; d.uv = map2uv(...d.at); } else { d.uv = d.w ? null : d.at; if (d.uv) [d.x, d.z] = place(...d.uv); else [d.x, d.z] = place(d.at[0]+20, d.at[1]); } if (d.deg !== undefined) d.yaw = this.yawOf(d.deg); }); return L;
  }
  beach(v) { return BEACHES.find(b => v >= b.v[0] && v < b.v[1])?.id || ''; }
  /** the water line, looked for from the land */
  water(v) { const T = this.g.city; let u = 60; for (let k = 0; k < 40 && T.T(...place(u, v)) < LV; k++) u += 2; for (; u > -150; u -= .5) if (T.T(...place(u, v)) < LV+.02) return u; return 20; }
  /** first use: the numbers that need the ground */
  fix(d) { if (d.ok) return; if (!d.uv) { d.uv = [this.water(d.at[1])+d.at[0], d.at[1]]; [d.x, d.z] = place(...d.uv); } if (!this.g.beach?.L) return; d.ok = true; const r = { circle:3, matkot:4.3, yoga:4, drums:4 }[d.kind]; if (r) for (let k = 0; k < 90; k++) { const a = k*2.4, e = 1.5*Math.sqrt(k), x = d.x+Math.sin(a)*e, z = d.z+Math.cos(a)*e; if (this.g.city.T(x, z) > LV+.2 && this.open(x, z, r)) { d.x = x; d.z = z; d.uv = map2uv(x, -z); return; } } }
  /** is the sand free there? */
  open(x, z, r) { const L = this.g.beach.L; for (const k in L) { const e = r+(WIDE[k] ?? 1); for (const t of L[k]) if ((t.x-x)**2+(t.z-z)**2 < e*e) return false; } return true; }
  // ------------------------------------------------------------------ when
  hour(h, m) { if (typeof h === 'number') return h; const s = SUNSET[m-1], [, k, o] = /^(dusk|dawn)([+-][\d.]+)?$/.exec(h); return (k === 'dusk' ? s : s > 18.5 ? 5.6 : 6.4)+(+o || 0); }
  get month() { return this.g.pulse?.date?.[0] || 12; }
  /** is the group there now? answers with the number of people, 0 = no */
  due(d) {
    const g = this.g, h = g.sky.hours, m = this.month, day = g.life?.day ?? 6, wet = g.sky.rain || 0; if (wet > .12 && !d.wet) return 0; if (d.mo && !d.mo.includes(m)) return 0;
    if (d.court !== undefined) { const r = (COURTS[d.beach] || []).find(r => r[0].includes(day) && h >= this.hour(r[1], m) && h < this.hour(r[2], m)); return r && hash(d.court, day, 4) < r[3] ? 4 : 0; }
    if (!d.d.includes(day) || h < this.hour(d.h[0], m) || h >= this.hour(d.h[1], m)) return 0; if (d.p && hash(d.i, day, 7) > d.p) return 0; let k = .35+.65*hash(d.i, day, 2);
    if (d.kind === 'sun') { const s = SUNSET[m-1]; k *= SUNNY[m-1]*(day > 4 ? 1.5 : .8)*clamp((s-h)/1.6, .15, 1)*(1-.6*(g.sky.clouds ?? 0)); } else if (d.kind === 'surf' && (h > 10 && h < 14)) k *= .6; if (this.max < 30) k *= .6; return Math.round(d.n[0]+(d.n[1]-d.n[0])*clamp(k));
  }
  // ------------------------------------------------------------------ people
  /** are the figures there that this kind needs? they are loaded one after the other */
  able(kind) { const c = this.can ||= {}; if (c[kind]) return true; const C = CAST[kind] || CAST.sun, B = this.g.bodies; return c[kind] = [0, 1].every(i => { const on = LOOKS[C[i]].on, n = B.list.filter(a => on[a.id]).length; return n && B.list.filter(a => a.slots && on[a.id]).length >= Math.min(n, 2); }); }
  /** a new person of the beach in clothes that fit */
  man(kind, x, z, yaw, o = {}) {
    const P = this.g.people, C = CAST[kind] || CAST.sun, K = LOOKS[C[o.f ?? R() < C[2] ? 1 : 0]], L = this.g.bodies.ready || P.B.ready || []; let s = 0, b = null, bn = 1e9; for (const a of L) if (a.slots && K.on[a.id]) s += K.on[a.id]; if (!s) return null;
    for (let k = 0; k < 3; k++) { let t = R()*s, a = null; for (const q of L) if (q.slots && K.on[q.id] && (t -= K.on[q.id]) <= 0) { a = q; break; } if (!a) continue; let n = 0; for (const p of P.list) if (p.av === a && p.sh) n++; if (n < bn) { bn = n; b = a; } } if (!b) return null;
    const g = this.g, D = g.dress; g.dress = p => { dressAs(g, p, K, this.F); }; let p; try { p = P.add(b, { state:'post', keep:true, own:'life' }); } finally { g.dress = D; } p.x = x; p.z = z; p.yaw = yaw; p.y = this.floor(x, z); p.sh = { end:0 }; p.brain = this.brain; p.jay = false; this.all.add(p); return p;
  }
  brain = (p, dt, near) => {
    const h = p.sh, G = h?.g; if (!h) { p.brain = null; return; } if (p.state !== 'post') { this.off(p); return; } if (h.way) { this.walk(p, dt); return; } if (G.halt) { p.v = 0; if (p.d2 < 900) this.look(p, G.at[0], this.floor(G.at[0], G.at[1])+.6, G.at[1]); return; } if (h.end && this.time >= h.end) { h.end = 0; if (h.next) p.act(h.next, { fade:.22 }); } G.step(p, dt, near);
  };
  /** he has something better to do now (fled, fell, was hit, somebody else leads him): the engine lets go of him */
  off(p) { const G = p.sh?.g, run = p.state === 'flee' && p.alive && !p.rag && !p.gone; this.lose(p); if (run && !p.edge) this.home(p, true); G?.lost(p); }
  lose(p, gone) { const mine = !p.brain || p.brain === this.brain; this.all.delete(p); p.sh = null; if (mine) { p.brain = null; p.own = null; p.keep = false; p.fixed = false; } this.bare(p); if (gone && !p.gone) this.g.people.remove(p); }
  bare(p) { if (p.wear) p.wear = p.wear.filter(w => !THING[w[0]] && !/matkot|megaphone/.test(w[0])); }
  /** to the promenade on foot, then he is an ordinary passer-by; run = away from danger */
  home(p, run) {
    if (p.gone || p.rag) { this.lose(p); return; } const F = this.fear, [u, v] = map2uv(p.x, -p.z), scared = run || this.afraid(p.x, p.z), away = scared && F.t > this.time ? (v > map2uv(F.x, -F.z)[1] ? 1 : -1)*(45+R()*40) : (R()-.5)*40, w = clamp(v+away, -1580, 2150), e = v > 1700 ? u+30 : edge(w); p.sh ||= {}; this.all.add(p); p.sh.way = this.up(p, e+4+R()*4, w); p.sh.run = scared; p.sh.t = 0; p.sh.g = null; p.keep = true; p.own = 'life'; p.brain = this.brain; p.state = 'post'; p.fixed = false; p.hold(null); p.act(null, { fade:.4 }); this.bare(p);
  }
  /** from the sand up to the promenade: the straight way with the smallest step, of some that lie near */
  up(p, u, v) {
    const T = this.g.city; let b = null, bs = 1e9; for (let k = 0; k < 9; k++) { const [x, z] = place(u, v+(k%2 ? 1 : -1)*((k+1)>>1)*6), dx = x-p.x, dz = z-p.z, n = Math.max(1, Math.ceil(Math.hypot(dx, dz))); let y = T.T(p.x, p.z), s = 0; for (let i = 1; i <= n; i++) { const q = T.T(p.x+dx*i/n, p.z+dz*i/n); s = Math.max(s, Math.abs(q-y)); y = q; } s = Math.max(0, s-.3)+k*.02; if (s < bs) { bs = s; b = [x, z]; } } return b;
  }
  walk(p, dt) { const h = p.sh; { const y = this.floor(p.x, p.z); if ((p.y ?? y) < y-.5) p.y = y-.5; } const d = this.to(p, dt, h.way[0], h.way[1], h.run ? 4.2 : p.v0); h.t = (h.t || 0)+dt; if (d < .6 || h.t > 90 || p.d2 > 170*170) { const far = p.d2 > 150*150; this.lose(p, far); if (!far) { p.state = 'walk'; p.edge = null; } } }
  /** walks to a place; answers with the metres that are left */
  to(p, dt, x, z, v) { const dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz); if (d < .1) { p.v = damp(p.v, 0, 9, dt); return d; } if (p.pose && !(p.sh?.end > this.time)) p.act(null, { fade:.2 }); p.v = damp(p.v, Math.min(v, d*2.4+.35), 6, dt); const s = Math.min(d, p.v*dt); p.x += dx/d*s; p.z += dz/d*s; p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt); return d; }
  /** a motion that is played once; afterwards `next` */
  play(p, clip, next, fade = .12, at = 0) { const c = this.g.people.lib.get(clip, p.sex); if (!c) return 0; if (p.an) p.act(clip, { once:true, next, fade, at }); else p.act(clip, { at }); p.v = 0; p.sh.next = next; p.sh.end = this.time+c.dur-at; return c.dur; }
  look(p, x, y, z) { const q = p.gz ||= { x:0, y:0, z:0, t:0 }; q.x = x; q.y = y; q.z = z; q.t = p.P.time+.3; }
  // ------------------------------------------------------------------ ground and things
  /** where feet stand */
  floor(x, z) { return this.g.city.T(x, z)+.14; }
  /** a place where nobody should lie: posts, tables, huts, loungers */
  blocked(x, z) { const P = this.g.phys, y = this.floor(x, z)+.5; return P.cast ? P.cast(x-.6, y, z, 1, 0, 0, 1.2) < 1.2 || P.cast(x, y, z-.6, 0, 0, 1, 1.2) < 1.2 : false; }
  quat(yaw) { return this.q.setFromAxisAngle(UP, yaw); }
  put(name, x, y, z, q, tint) { const T = this.g.things; if (T?.has(name)) T.put(name, x, y, z, q, 1, tint); }
  /** world place of a bone while this motion plays */
  bone(p, clip, t, b, out) { const L = this.g.people.lib, c = L.get(clip, p.sex); if (!c) return null; L.sample(c, t, T0); const G = c.sk.fk(T0, [T0[NQ], T0[NQ+1], T0[NQ+2]]), k = B[b]*7, a = Math.cos(p.yaw), s = Math.sin(p.yaw), x = G[k+4]*p.s, z = G[k+6]*p.s; out.x = p.x+x*a+z*s; out.y = (p.y ?? this.floor(p.x, p.z))+G[k+5]*p.s; out.z = p.z-x*s+z*a; return out; }
  /** the way from the hand to the middle of the racket */
  sound(n, x, y, z, vol, rate = 1) { const c = this.g.R.cam.position; if (Math.abs(c.x-x)+Math.abs(c.z-z) < 90) this.g.sound.play(n, { x, y, z, vol, rate:rate*(.95+R()*.1), ref:5 }); }
  /** the player steps into a game */
  enter(q) { const P = this.g.player; if (this.join || P.held || P.car || P.sit || P.seq || !P.alive || P.hero.rag) return; this.join = new Join(this, q); }
  /** and out of it; q = only out of this one */
  quit(q) { const j = this.join; if (!j || q && j.group !== q) return; this.join = null; j.end(); }
  // ------------------------------------------------------------------ frame
  /** the motions of the beach are fetched when somebody comes near for the first time */
  fetch() { if (this.loaded) return this.loaded === 2; this.loaded = 1; loadPack('assets/sea/clips.pack.json').then(p => { if (this.g.people.lib.more(p)) { const wait = () => { if (this.g.things.items && Object.keys(this.g.things.items).length) { gear(this.g.things, THING); this.loaded = 2; this.first = true; } else setTimeout(wait, 300); }; wait(); } else this.g.fault(new Error('no room for the motions of the beach'), 'shore'); }, e => { this.loaded = 0; this.wait = this.time+20; console.warn('shore', e); }); return false; }
  update(dt, force) {
    const g = this.g, P = g.player.pos, e = g.R.cam.position, c = g.started || g.state === 'play' ? P : e; this.time += dt; if ((this.k -= dt) <= 0 || force) { this.k = .45; this.choose(c); }
    for (const p of this.all) if (p.gone || p.brain !== this.brain || p.state !== 'post' || p.rag) this.off(p);
    for (const [id, q] of this.live) { if (q.over) { this.live.delete(id); continue; } if (q.halt && q.halt < this.time) q.resume(); q.t += dt; q.d2 = Math.min((q.x-c.x)**2+(q.z-c.z)**2, (q.x-e.x)**2+(q.z-e.z)**2); q.near = q.d2 < 75*75; try { q.update(dt); } catch (e) { g.fault(e, 'shore '+id); q.drop(); this.live.delete(id); } } if (this.join) this.join.frame?.(dt);
  }
  /** who has to come, who has to go */
  choose(c) {
    const g = this.g; if (c.x > -1180 || (this.wait || 0) > this.time) { if (this.live.size) for (const [k, q] of this.live) { q.drop(); this.live.delete(k); } return; } if (!this.fetch()) return; this.day = this.g.life?.day ?? 6; const jump = !this.was || Math.hypot(c.x-this.was.x, c.z-this.was.z) > 60, first = this.first || jump; this.first = false; this.was = { x:c.x, z:c.z }; const L = this.C ||= []; L.length = 0;
    for (const [id, q] of this.live) { if (q.over || Math.hypot(q.x-c.x, q.z-c.z) > this.far+45) { if (!q.over) q.drop(); this.live.delete(id); } else if (q !== this.join?.group && !this.due(q.d)) { q.end(); if (q.over) this.live.delete(id); } }
    const P = g.player.pos, had = {}; if (g.combat?.alarm?.bare) this.danger(P.x, P.z, 75, 45); for (const q of this.live.values()) had[q.d.kind] = (had[q.d.kind] || 0)+1;
    for (const d of this.list) { if (Math.abs(d.x-c.x)+Math.abs(d.z-c.z) > 420 || this.live.has(d.id)) continue; this.fix(d); const D = Math.hypot(d.x-c.x, d.z-c.z); if (D > this.far) continue; if ((d.shut || 0) > this.time || this.afraid(d.x, d.z)) continue; const n = this.due(d); if (n) { d.want = n; d.D = D+d.row*22+(had[d.kind] || 0)*70; L.push(d); } }
    L.sort((a, b) => a.D-b.D); let made = 0; for (const d of L) { if (!this.able(d.kind)) { if (first) this.first = true; continue; } const kinds = [...this.live.values()].filter(q => q.d.kind === d.kind).length; if (this.n+Math.min(d.want, 4) > this.max || kinds >= (d.kind === 'volley' ? Math.max(1, this.max/14|0) : d.kind === 'matkot' ? 4 : 3)) continue; if (!first && Math.hypot(d.x-c.x, d.z-c.z) < 45 && this.seen(d)) continue; d.want = Math.min(d.want, this.max-this.n, Math.ceil(this.max*(SHARE[d.kind] || 1))); const q = this.make(d); if (q) { this.live.set(d.id, q); if (++made > (first ? 2 : 1)) { if (first) { this.first = true; this.k = .03; } break; } } }
  }
  /** nobody appears out of thin air before the eyes of the player */
  seen(d) { const c = this.g.R.cam, e = c.matrixWorld.elements; return (d.x-c.position.x)*-e[8]+(d.z-c.position.z)*-e[10] > 0; }
  make(d) {
    const g = this.g; if (d.kind === 'guard') { const [x, z] = [d.x, d.z], yaw = d.yaw, c = Math.cos(yaw), s = Math.sin(yaw); d.x = x+1.6*s; d.z = z+1.6*c; const q = new KIND.guard(this, d); d.x = x; d.z = z; q.x = x; q.z = z; return q.m.length ? q : null; } if (d.kind === 'sun' && g.beach?.L?.bed) { const L = g.beach.L.bed; d.beds = L.filter(b => Math.hypot(b.x-d.x, b.z-d.z) < 26 && b.y !== undefined && hash(b.i ?? b.x, this.day, 3) < SUNNY[this.month-1]*.35).slice(0, 5); }
    try { const q = new KIND[d.kind](this, d); if (q.m.length >= Math.min(d.want, q.least ?? 2)) return q; q.drop(); d.shut = this.time+3; return null; } catch (e) { g.fault(e, 'shore '+d.id); d.shut = this.time+60; return null; }
  }
}
