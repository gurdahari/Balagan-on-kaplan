// The crowd of a rally: tens of thousands of people close together. This file knows where everybody stands and what everybody does at this moment, and decides who is drawn how:
// far away as a picture (far.js), nearby as a simple moving figure, within arm's reach as a full person (people.js). All three show the same human being in the same moment.
// Who walks, runs or makes room is in flow.js; officers and the counter rally stand in the same tables (camp).
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle, rng, dist2, wrap, smooth } from '../core/util.js';
import { CLOTHES } from '../../data/people.js';
import { PLACE, KIPPOT, BEANIES, FLAGS, SHOVES, BANDS, COPS, AGES } from '../../data/rally.js';
import { PropGeo } from '../actors/bodies.js';
import { Faces, covered } from '../actors/looks.js';
import { CrowdAtlas } from './atlas.js';
import { FarCrowd, crowdSet, stepOf, FS, ZT } from './far.js';
import { Banners, sheet } from './banners.js';
import { Flow, AT, OFF, HOLD, PATH } from './flow.js';
import { MV, PAIR } from './moves.js';
import { Folk } from './folk.js';
const fr = v => v-Math.floor(v), CELL = 4, RS = .5, PG = 8, WALK = new Set([0,1,2,3,4,5,6,7,8,12,25,32]), ROAD = new Set([0,1,32]);
const looks2 = (L, B) => [...L].sort((a, b) => b[1]-a[1]).map(([i, w]) => [B.av[i], w]).filter(q => q[0]?.hair && q[0].slots); // figures of older people, the most frequent first
const VF = new THREE.Frustum(), VM = new THREE.Matrix4(), QY = { x:0, y:0, z:0, w:1 }, K = { girth:0, tone:1, tint:[1,1,1,0], seed:0, hair:0, look:[0,0,0,0] }, pool = n => ({ i:new Int32Array(n), d:new Float32Array(n) });
const DRUM = [['drum','hip',[0,.10,.30],[.03,.14,.55]]], MEGA = [['mega','head',[-.02,-.075,.17],[.80,.80,.78]]], TORCH = [['smoke_flare','handR']];
/** share of the flags and signs that move instead of being held still, per mood */
const LIVE = { calm:.04, listen:.08, clap:.35, cheer:.92, chant:.86, jump:.95, light:.10, sing:.45, boo:.7 };
/** whose side somebody is on: the rally, the counter rally, officers, the special patrol unit, medics and cleaners */
export const CAMP = { OURS:0, THEIRS:1, POLICE:2, UNIT:3, HELP:4 };
/** what a crowd does: shares of people per motion for front, middle, back and edge. Whoever is left over stands, looks around or folds the arms */
const MODES = {
  calm:  [['listen',.16,'arms',.10,'talk',.10,'film',.05,'text',.08], ['listen',.10,'arms',.10,'talk',.18,'film',.04,'text',.10], ['arms',.09,'talk',.26,'text',.11,'film',.03], ['arms',.12,'talk',.26,'text',.12,'film',.05]],
  listen:[['listen',.34,'arms',.14,'film',.15,'light',.02], ['listen',.28,'arms',.15,'film',.10,'talk',.05], ['listen',.18,'arms',.14,'film',.07,'talk',.14,'text',.05], ['listen',.12,'arms',.15,'film',.08,'talk',.18,'text',.07]],
  clap:  [['clap',.58,'clap2',.16,'cheer',.06,'film',.10], ['clap',.52,'clap2',.12,'film',.08], ['clap',.40,'clap2',.06,'film',.06,'arms',.08], ['clap',.26,'film',.08,'arms',.12,'talk',.12]],
  cheer: [['cheer',.40,'clap2',.20,'chant',.12,'jump',.08,'film',.08], ['cheer',.34,'clap2',.20,'clap',.14,'film',.08], ['cheer',.26,'clap',.26,'film',.07,'clap2',.08], ['clap',.24,'cheer',.12,'film',.10,'talk',.10]],
  chant: [['chant',.56,'jump',.12,'clap2',.12,'film',.07,'clap',.05], ['chant',.48,'clap2',.12,'clap',.12,'film',.07,'jump',.04], ['chant',.36,'clap',.18,'film',.06,'arms',.08], ['chant',.18,'clap',.16,'film',.10,'arms',.12,'talk',.10]],
  jump:  [['jump',.62,'chant',.18,'clap2',.08,'film',.06], ['jump',.42,'chant',.22,'clap2',.12,'film',.06], ['jump',.20,'chant',.24,'clap',.18,'film',.06], ['clap',.22,'chant',.12,'film',.12,'talk',.08]],
  light: [['light',.86], ['light',.80], ['light',.66,'arms',.06], ['light',.42,'film',.10,'talk',.12]],
  sing:  [['sway',.60,'light',.14,'clap',.10], ['sway',.54,'light',.12,'clap',.08], ['sway',.40,'light',.08,'listen',.10,'arms',.08], ['sway',.18,'listen',.14,'arms',.14,'film',.08,'talk',.10]],
  boo:   [['chant',.40,'cheer',.14,'hands',.06,'film',.08], ['chant',.34,'cheer',.10,'film',.07,'arms',.08], ['chant',.22,'arms',.16,'film',.06], ['chant',.10,'arms',.20,'film',.09,'talk',.12]],
};
/** what the moods are called for the sound system */
const HEAR = { calm:'talk', listen:'listen', clap:'clap', cheer:'cheer', chant:'chant', jump:'chant', light:'silence', sing:'sing', boo:'boo' };
/** while one voice calls, the others clap along and wait for their turn */
MODES.call = [['clap',.40,'chant',.10,'listen',.18], ['clap',.34,'chant',.08,'listen',.16,'film',.06], ['clap',.22,'chant',.05,'listen',.18,'arms',.12,'film',.06], ['clap',.08,'listen',.18,'arms',.16,'talk',.12,'film',.07]];
/** the junction behind the stage belongs to the rally too */
const SQ = PLACE.square; export const onSquare = (x, z, m = 0) => x > SQ.x0-m && x < SQ.x1+m && z > SQ.z0-m && z < SQ.z1+m;
const ramp = (D, d) => { for (let i = 1; i < D.length; i++) if (d < D[i][0]) { const a = D[i-1], b = D[i]; return a[1]+(b[1]-a[1])*(d-a[0])/(b[0]-a[0]); } return 0; };
export const DENS = d => { const D = PLACE.density; for (let i = 1; i < D.length; i++) if (d < D[i][0]) { const a = D[i-1], b = D[i]; return a[1]+(b[1]-a[1])*(d-a[0])/(b[0]-a[0]); } return D[D.length-1][1]*Math.max(0, 1-(d-740)/60); };
export class Crowd {
  fc = new Faces();
  /** G = [west edge, north edge, cells of four metres to the east, to the south] of the ground these people live on; small = a few dozen somewhere in the city (small.js): no ears of its own on the whole street, short lists */
  constructor(g, G = [-704, -424, 392, 136], small = false) {
    this.g = g; this.small = small; this.CELL = CELL; this.ground(...G); this.shoves = SHOVES; this.n = 0; this.t = 0; this.beat = 0; this.fear = 0; this.on = false; this.full = []; this.near = { low:13, medium:17, high:23, ultra:28 }[g.R.preset] || 17; this.cap = { low:22, medium:36, high:56, ultra:74 }[g.R.preset] || 36; this.reach = 4; this.fine = { low:2.4, medium:3.2, high:4.6, ultra:6 }[g.R.preset] || 3.2; /* metres up to which figures are drawn with all their triangles */ this.mode = 'calm'; this.r = Math.random; this.hush = 0; this.hear = { dir:new Float32Array(8), near:0, all:0, heat:0, mode:'talk', chant:null, t0:0, t1:0, lead:null }; this.song = null; this.flow = new Flow(this); this.folk = new Folk(this); this.wk = { n:0, m:0, a:new Float32Array(48), b:new Float32Array(48) }; /* who walks through the crowd near the camera: place and direction, now and in the last frame */ this.cu = crowdSet(); this.live = [0, 0]; this.lively = [0, 0]; this.sx = this.sz = 0; this.QA = pool(small ? 160 : 4096); this.QB = pool(small ? 160 : 8192); this.QC = pool(small ? 160 : 4096); this.ur = []; this.bl = { x:0, z:0, l:0, k:1 }; this.dens = small ? null : new Uint16Array((this.NX>>1)*(this.GZ>>1)); this.sum = new Float32Array(8);
    this.brain = (p, dt) => this.mind(p, dt); if (small) return; g.on('harm', e => { if (this.on && this.inside(e.p.x, e.p.z)) this.scare(e.p.x, e.p.z, e.dead ? 16 : e.how === 'fist' ? 3.5 : 8, e.how === 'fist' ? .4 : .8); }); g.on('crash', (c, e) => { if (this.on && e.dv > 2.4 && this.inside(e.x, e.z)) this.scare(e.x, e.z, 9, .7); });
  }
  /** the grid that says who stands where */
  ground(x, z, nx, nz) { this.GX = x; this.GZ0 = z; this.NX = nx; this.GZ = nz; }
  /** is anybody of the crowd close to this spot? */
  near2(x, z, r = 8) { return this.on && this.find(x, z, r, this.QC) > 2; }
  inside(x, z, m = 0) { return x > PLACE.x0-m && x < PLACE.x1+20+m && z > PLACE.z0-m && z < PLACE.z1+m || onSquare(x, z, m) || this.low && x > 598-m && x < 706+m && z > -346-m && z < -60+m; }
  // ------------------------------------------------------------------ setting up
  /** half-metre map of the places where somebody can stand: 0 no, 1 pavement and square, 2 roadway */
  raster(keep = [], box = null) {
    const P = PLACE, g = this.g, x0 = this.x0 = box ? box[0] : P.x0-20, z0 = this.z0 = box ? box[1] : SQ.z0-6, W = this.W = Math.ceil(((box ? box[2] : SQ.x1+6)-x0)/RS), H = this.H = Math.ceil(((box ? box[3] : SQ.z1+6)-z0)/RS), R = this.R = new Uint8Array(W*H);
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = x0+(i+.5)*RS, z = z0+(j+.5)*RS; if (!box && !(x < P.x1+34 && z > P.z0-24 && z < P.z1+24) && !onSquare(x, z, 6)) continue; const s = g.ground.surface(x, z); R[j*W+i] = WALK.has(s) ? (ROAD.has(s) ? 2 : 1) : 0; }
    const cut = (x, z, hx, hz, yaw, m) => { const r = Math.hypot(hx, hz)+m, c = Math.cos(yaw), s = Math.sin(yaw); for (let j = Math.max(0, Math.floor((z-r-z0)/RS)); j <= Math.min(H-1, Math.floor((z+r-z0)/RS)); j++) for (let i = Math.max(0, Math.floor((x-r-x0)/RS)); i <= Math.min(W-1, Math.floor((x+r-x0)/RS)); i++) { const dx = x0+(i+.5)*RS-x, dz = z0+(j+.5)*RS-z, a = Math.abs(dx*c-dz*s), b = Math.abs(dx*s+dz*c); if (a < hx+m && b < hz+m) R[j*W+i] = 0; } };
    for (const c of g.phys.scells.values()) { if (c.x < x0-64 || c.x > x0+W*RS+64 || c.z < z0-64 || c.z > z0+H*RS+64) continue; for (const e of c.l) { if (e.off) continue; const [x, y, z, p, q, r] = e.a, T = g.city.T(x, z); if (y-q > T+2.1 || y+q < T+.06) continue; /* too high, or a wall under the road */ e.kind === 'cyl' ? cut(x, z, p*.8, p*.8, 0, .28) : cut(x, z, p, r, e.yaw, .28); } }
    const deep = []; for (const l of g.graph.links) if (l.low) for (let s = 0; s <= l.len; s += 1.5) { const p = g.graph.at(l, s, l.mid); if (p.x < x0-12 || p.x > x0+W*RS+12 || p.z < z0-12 || p.z > z0+H*RS+12 || Math.abs(p.y-g.city.T(p.x, p.z)) < .35) continue; if (p.x < 352) cut(p.x, p.z, l.w/2+.6, 1, p.yaw, .2); else deep.push([p.x, p.z, l.w/2+4]); } if (box) this.hs = null; if (deep.length) this.holes(deep); for (const k of keep) cut(...k, .2);
  }
  /** the junction has a lid over the underpass, its ramps are open: nobody stands where there is no floor at the height of the street. Looked up once, a square metre at a time */
  holes(P) {
    const g = this.g, W = this.W, H = this.H, x0 = this.x0, z0 = this.z0; if (!this.hs) { const D = new Set(), L = this.hs = []; g.phys.w.step(); for (const [x, z, r] of P) for (let i = Math.floor(x-r); i <= x+r; i++) for (let j = Math.floor(z-r); j <= z+r; j++) { const k = i*4096+j; if (D.has(k) || i+1 < x0 || i > x0+W*RS || j+1 < z0 || j > z0+H*RS) continue; D.add(k); if (![[.5,.5],[.1,.1],[.9,.1],[.1,.9],[.9,.9]].some(([a, b]) => g.phys.floor(i+a, j+b, g.city.T(i+a, j+b)+1.1, 1.6) === null)) continue; for (let u = Math.max(0, Math.floor((i-x0)/RS)); u < Math.min(W, (i+1-x0)/RS); u++) for (let v = Math.max(0, Math.floor((j-z0)/RS)); v < Math.min(H, (j+1-z0)/RS); v++) L.push(v*W+u); } }
    for (const k of this.hs) this.R[k] = 0;
  }
  free(x, z) { const i = Math.floor((x-this.x0)/RS), j = Math.floor((z-this.z0)/RS); return i < 0 || j < 0 || i >= this.W || j >= this.H ? 0 : this.R[j*this.W+i]; }
  /** this spot was only kept free while the crowd was placed */
  allow(x, z) { const i = Math.floor((x-this.x0)/RS), j = Math.floor((z-this.z0)/RS); if (i >= 0 && j >= 0 && i < this.W && j < this.H && !this.R[j*this.W+i]) { const s = this.g.ground.surface(x, z); if (WALK.has(s)) this.R[j*this.W+i] = ROAD.has(s) ? 2 : 1; } }
  /** can somebody go there? in the closed street from the exact map, elsewhere by the kind of ground */
  open(x, z) { const i = Math.floor((x-this.x0)/RS), j = Math.floor((z-this.z0)/RS); return i >= 0 && j >= 0 && i < this.W && j < this.H ? this.R[j*this.W+i] > 0 : WALK.has(this.g.ground.surface(x, z)); }
  /** height of the feet, good enough for everybody who is on the way */
  level(x, z) { if (x > 597 && x < 789 && z < -62 && z > -420) return this.deep(x, z); const f = this.free(x, z); return this.g.city.T(x, z)+(f === 2 || !f && ROAD.has(this.g.ground.surface(x, z)) ? .02 : .13); }
  /** the same down on the Ayalon and its ramp, where the map of the terrain is of no use: floor heights every two metres, looked up once */
  deep(x, z) {
    const g = this.g, D = this.dp || (g.phys.w.step() /* rays see the ground only after a first step, and the evening may be the first thing that is played */, this.dp = new Float32Array(97*180).fill(1e9)), u = (x-596)/2, v = (z+420)/2, i = Math.floor(u), j = Math.floor(v), a = u-i, b = v-j, h = (i, j) => { const k = i*180+j; if (D[k] > 1e8) D[k] = (g.phys.floor(596+i*2, j*2-420, g.city.T(596+i*2, j*2-420)+1.5, 30) ?? g.city.T(596+i*2, j*2-420))+.01; return D[k]; }; return (h(i, j)*(1-a)+h(i+1, j)*a)*(1-b)+(h(i, j+1)*(1-a)+h(i+1, j+1)*a)*b;
  }
  /** finds a place for n people: dense at the stage, looser towards Ibn Gabirol, never closer than two shoulders */
  place(N, seed) {
    const P = PLACE, r = rng(seed), S = P.stage, L = [], n = N*(1-SQ.share), g = this.g, wave = (x, z) => .86+.24*Math.sin(x*.11+Math.sin(z*.17)*2)*Math.sin(z*.23+x*.031); let sum = 0;
    // the closed ends of the side streets: people as far as the barrier, not between the cars that stand there
    const G = (this.gates || []).filter(q => q.x < P.x1 && (q.z < P.z0-8 || q.z > P.z1+8)), K = g.cars ? [...g.cars.parked, ...g.cars.loose].filter(c => !c.gone && c.x > P.x0-9 && c.x < P.x1+9 && c.z > P.z0-34 && c.z < P.z1+34) : [], side = (x, z) => G.some(q => Math.abs(q.x-x) < q.w*.5+6 && (q.z < z) === (z < S.z) && Math.abs(q.z-z) > 1.6) && !K.some(c => dist2(c.x, c.z, x, z) < 6.5);
    for (let x = P.x0; x < P.x1; x++) for (let z = P.z0-23; z < P.z1+23; z++) { const f = this.free(x+.5, z+.5); if (!f) continue; const o = Math.max(P.z0-z, z+1-P.z1, 0); if (o && (f !== 2 || o > 7) && !side(x+.5, z+.5)) continue; const d = S.x-x; if (d < 11) continue; const q = DENS(d)*(o ? .5*Math.exp(-o/11) : f === 2 ? 1 : .6)*wave(x, z); L.push([x, z, q, d]); sum += q; }
    // a smaller crowd stays dense at the stage and gets thinner towards the end of the street
    if (sum > n) { const b = .74*n/sum, tot = l => L.reduce((a, q) => a+q[2]*(b+(1-b)*Math.exp(-q[3]/l)), 0); let lo = 5, hi = 5000; for (let i = 0; i < 22; i++) { const m = Math.sqrt(lo*hi); tot(m) > n ? hi = m : lo = m; } for (const q of L) q[2] *= b+(1-b)*Math.exp(-q[3]/lo); sum = n; }
    const k = Math.min(1.12, n/sum), M = []; this.full0 = sum; for (const q of L) q[2] *= k; sum = 0; for (let x = SQ.x0; x < SQ.x1; x++) for (let z = SQ.z0; z < SQ.z1; z++) { const f = this.free(x+.5, z+.5); if (!f) continue; const q = ramp(SQ.density, Math.hypot(x+.5-SQ.x, z+.5-SQ.z))*(f === 2 ? 1 : .6)*wave(x, z); if (q > .01) { M.push([x, z, q, 0]); sum += q; } } const k2 = Math.min(1.1, (N-n)/sum); for (const q of M) { q[2] *= k2; L.push(q); }
    const W = this.W, O = new Int32Array(W*this.H).fill(-1), X = [], Z = []; const near = (x, z, m) => { const i = Math.floor((x-this.x0)/RS), j = Math.floor((z-this.z0)/RS); for (let b = j-1; b <= j+1; b++) for (let a = i-1; a <= i+1; a++) { const o = O[b*W+a]; if (o >= 0 && (X[o]-x)**2+(Z[o]-z)**2 < m*m) return true; } return O[j*W+i] >= 0; };
    for (const [x, z, q] of L) { let c = Math.floor(q+r()); for (; c > 0; c--) for (let t = 0; t < 7; t++) { const px = x+r(), pz = z+r(); if (!this.free(px, pz) || near(px, pz, .44)) continue; O[Math.floor((pz-this.z0)/RS)*W+Math.floor((px-this.x0)/RS)] = X.length; X.push(px); Z.push(pz); break; } } return [X, Z];
  }
  /** who came together (data: come): couples, three to six friends, big groups of ten to twenty-five. Everybody gets the number of a group (-1 = alone) and an age; the groups are in `sets` */
  groups(X, Z, id, key, R, r) {
    const n = id.length, NX = this.NX, NZ = this.GZ, G = this.grp, L = this.sets = [], S = new Int32Array(NX*NZ+1), B = [], D = [], y = R.age.young, o = 1-R.age.old, era = t => t < y ? 0 : t < o ? 1 : 2, rel = clamp((R.kippa-.05)/.85), lay = Math.min(.05, R.kippa); for (let i = 0; i < n; i++) S[key[id[i]]+1]++; for (let i = 0; i < NX*NZ; i++) S[i+1] += S[i]; for (let i = 0; i < n; i++) this.old[i] = era(r());
    const make = (i, k, reach, big) => { const x = X[id[i]], z = Z[id[i]], ci = this.ci(x), cj = this.cj(z); B.length = D.length = 0; for (let a = Math.max(0, ci-1); a <= Math.min(NX-1, ci+1); a++) for (let b = Math.max(0, cj-1); b <= Math.min(NZ-1, cj+1); b++) { const c = a*NZ+b; for (let j = S[c]; j < S[c+1]; j++) { if (G[j] >= 0 || j === i) continue; const d = dist2(X[id[j]], Z[id[j]], x, z); if (d > reach*reach) continue; if (B.length < k-1) { B.push(0); D.push(0); } else if (d >= D[k-2]) continue; let p = B.length-1; for (; p > 0 && D[p-1] > d; p--) { B[p] = B[p-1]; D[p] = D[p-1]; } B[p] = j; D[p] = d; } }
      if (!B.length) return; const g = L.length, age = this.old[i]; L.push({ n:B.length+1, a:i, big, rel:r() < rel ? .9 : lay, shirt:big && r() < .5 ? Math.floor(r()*r()*R.shirts.length) : -1, flags:big ? 2+Math.floor(r()*3) : 0 }); G[i] = g; for (const j of B) { G[j] = g; if (!big && r() < .8) this.old[j] = age; } }, some = (share, k, reach, big) => { for (let c = Math.round(n*share/(k[0]+k[1])*2); c > 0; c--) { const i = Math.floor(r()*n); if (G[i] < 0) make(i, k[0]+Math.floor(r()*(k[1]-k[0]+1)), reach, big); } };
    some(R.come.big, [10, 25], 5, true); some(R.come.friends*1.25 /* some places are taken already */, [3, 6], 2.6, false); for (let i = 0; i < n; i++) if (G[i] < 0 && r() < .42) make(i, 2, 1.3, false); return L;
  }
  /** what somebody at x, z looks at: the stage, behind it the nearer of the two screens there */
  eye(x, z) { const S = PLACE.stage; if (x < S.x+8) return S; let b = S, d = 1e9; for (const q of this.walls || []) { const e = Math.abs(q.z-z)+(q.x > x-1 ? 40 : 0); if (e < d) { d = e; b = q; } } return b; }
  /** tables for N people */
  room(N) {
    const f = () => new Float32Array(N), b = () => new Uint8Array(N), i = () => new Int32Array(N); this.N = N; this.n = 0; this.F = new Float32Array(N*FS); this.T = new Uint8Array(N*8); this.who = new Array(N).fill(null); this.zone = b(); this.camp = b(); this.ds = f(); this.role = f(); this.girth = f(); this.kip = b(); this.hair = b(); this.look = new Float32Array(N*4); this.old = b().fill(1); /* 0 up to 25, 1 between, 2 from 55 on */ this.fig = b(); /* 1 = somebody with habits of their own (cast.js) */ this.hand = b(); this.mate = i(); /* walks hand in hand (1 left, 2 right) or arm in arm (3, 4) with whom */ this.grp = i().fill(-1); this.bi = i().fill(-1); this.page = new Uint8Array((N>>PG)+2);
    this.st = b(); this.up = b(); this.hx = f(); this.hy = f(); this.hz = f(); this.hw = f(); this.tm = f(); this.busy = f(); this.sid = new Int8Array(N); this.next = i(); this.prev = i(); this.ce = i().fill(-1); this.head = new Int32Array(this.NX*this.GZ).fill(-1); this.ya = f(); this.yt = f().fill(-9); this.m0 = b(); this.m1 = b(); this.mt = f().fill(-9); this.flow.reset(N);
  }
  ci(x) { const i = Math.floor((x-this.GX)/CELL), n = this.NX; return i < 0 ? 0 : i >= n ? n-1 : i; } cj(z) { const j = Math.floor((z-this.GZ0)/CELL), n = this.GZ; return j < 0 ? 0 : j >= n ? n-1 : j; } cx(i) { return this.GX+(i+.5)*CELL; } cz(j) { return this.GZ0+(j+.5)*CELL; }
  /** who stands in which cell of the ground */
  link(a, x, z) { const k = this.ci(x)*this.GZ+this.cj(z); if (k === this.ce[a]) return; this.unlink(a); const h = this.head[k]; this.next[a] = h; this.prev[a] = -1; if (h >= 0) this.prev[h] = a; this.head[k] = a; this.ce[a] = k; }
  unlink(a) { const k = this.ce[a]; if (k < 0) return; const n = this.next[a], p = this.prev[a]; if (p >= 0) this.next[p] = n; else this.head[k] = n; if (n >= 0) this.prev[n] = p; this.ce[a] = -1; }
  /** puts one more person into the tables; o: role, zone, camp, size, seed, tone, girth, tint [r,g,b], kip (1-6 kippa, 7-9 knitted hat), hair (bodies.js, hairOf), y */
  add(av, x, z, yaw, o = {}) {
    if (this.n >= this.N) return -1; const a = this.n++, F = this.F, T = this.T, k = a*FS, y = o.y ?? this.g.phys.floor(x, z, this.g.city.T(x, z)+1.1, 1.6) ?? this.level(x, z), sd = o.seed ?? this.r(), S = this.stage || PLACE.stage; this.who[a] = av; this.zone[a] = o.zone ?? 5; this.camp[a] = o.camp ?? CAMP.POLICE; this.ds[a] = Math.hypot(x-S.x, z-S.z); this.role[a] = o.role || 0; this.girth[a] = o.girth || 0; this.kip[a] = o.kip || 0; this.hair[a] = o.hair || av.hairOwn || 0; this.hx[a] = x; this.hy[a] = y; this.hz[a] = z; this.hw[a] = yaw; this.st[a] = AT;
    F[k] = x; F[k+1] = y; F[k+2] = z; F[k+3] = yaw; F[k+7] = this.role[a]; F[k+8] = (o.look && ((o.look[1]>>4&15) > 7 || (o.look[1]>>12&15) > 5) ? this.at.layer.get(av.id+'+') : undefined) ?? this.at.layer.get(av.id) ?? 0; F[k+9] = o.size ?? (av.sex === 'f' ? .945 : .965)+sd*.06; F[k+10] = sd; F[k+11] = av.lum; const t = o.tint, q = a*8; if (t) { T[q] = t[0]; T[q+1] = t[1]; T[q+2] = t[2]; } T[q+4] = (o.tone ?? 1)*127.5; T[q+5] = clamp(this.girth[a]*1.6)*255; T[q+6] = this.zone[a]*ZT; const lk = o.look, w = a*4; T[q+7] = this.kip[a]+16*(lk && (lk[0]>>8&3) > 1 ? 0 : this.hair[a]); this.look[w] = lk ? lk[0] : 0; this.look[w+1] = lk ? lk[1] : 0; this.look[w+2] = lk ? lk[2] : 0; this.look[w+3] = lk ? lk[3] : 0; T[q+3] = (t ? 128 : 0)+((lk ? lk[2]&15 : 0) || av.pantsOwn || 0); this.link(a, x, z); this.page[a>>PG] = 1; this.dT = true; if (o.age !== undefined) this.old[a] = o.age; this.far?.count(this.n); return a;
  }
  /** which figures suit a gathering (R.age, R.figures), the most fitting first: [[index entry of bodies.js, weight], ...], at most max; T = weights per age */
  types(R, max) {
    const B = this.g.bodies, SH = [R.age.young, 1-R.age.young-R.age.old, R.age.old], T = ['young','mid','old'].map(k => { const L = new Map(), T = AGES[k]; let s = 0; for (const a of B.idx) { const w = (T[a.id] ?? (R.figures?.[a.id] ? .4 : 0))*(R.figures?.[a.id] ?? 1)*(R.women === undefined ? 1 : a.sex === 'f' ? R.women : 1-R.women); if (w > 0) { L.set(a.id, w); s += w; } } for (const [i, w] of L) L.set(i, w/s); return L; }); let W = B.idx.map(a => [a, T.reduce((s, L, k) => s+(L.get(a.id) || 0)*SH[k], 0)]).filter(q => q[1] > 0).sort((a, b) => b[1]-a[1]); const q = R.women; if (q !== undefined) { const n = clamp(Math.round(max*q), q > .04 ? 1 : 0, max-(q < .96 ? 1 : 0)); W = [...W.filter(w => w[0].sex === 'f').slice(0, n), ...W.filter(w => w[0].sex !== 'f').slice(0, max-n)]; } return { SH, T, women:q, W:W.slice(0, max) };
  }
  /** from now on pick(random number, age) gives one of the figures ids; the age is left in for (const [a, w] of looks2(AG[2], B)) if (w > .02 && this.at.list.length < this.at.max-3) { this.at.take(a, g.R.preset === 'low' ? 2 : 1, true); await step(); } this.age */
  faces({ SH, T, women:W }, ids) { const B = this.g.bodies, looks = this.looks = T.map(L => { let q = ids.filter(i => L.has(i)).map(i => [B.av[i], L.get(i)]); if (W !== undefined) { let f = 0, m = 0; for (const [a, w] of q) a.sex === 'f' ? f += w : m += w; if (f && m) q = q.map(([a, w]) => [a, a.sex === 'f' ? w/f*W : w/m*(1-W)]); } return [q, q.reduce((a, b) => a+b[1], 0)]; }), era = t => t < SH[0] ? 0 : t < SH[0]+SH[1] ? 1 : 2, some = looks.find(l => l[0].length); return this.pick = (t, k = era(this.r())) => { const [L, s] = looks[k][0].length ? looks[k] : some; this.age = k; t *= s; for (const q of L) if ((t -= q[1]) <= 0) return q[0]; return L[0][0]; }; }
  /** what people wear: kippot, hats, and cloth(figure, may wear the shirts of the gathering, number of the shirt of the group) = a tint for the figures that can change colour, or null */
  wardrobe(R, r) {
    this.g.bodies.un.uKp.value.forEach((v, i) => { const c = KIPPOT[i-1] || BEANIES[i-7]; c ? v.set(...c.map(q => q**2.2), i > 6 ? .30 : .83) : v.set(-1, 0, 0, .83); }); const warm = R.warm, bulk = (L, own) => { const W = L.map(c => { const l = c[1]*.3+c[2]*.59+c[3]*.11, s = 1-Math.min(c[1], c[2], c[3])/Math.max(c[1], c[2], c[3]), loud = s > .55 && Math.max(c[1], c[2], c[3]) > 110; return c[0]*(own ? 1 : warm ? (l > 140 ? 1.5 : .8)*(loud ? .4 : 1) : (l < 45 ? 1.9 : l < 105 ? 1.4 : l > 200 ? .5 : .75)*(loud ? .4 : 1)); }); return [L, W, W.reduce((a, b) => a+b, 0)]; }, SH = bulk(R.shirts, true), CL = bulk(CLOTHES), one = ([L, W, s]) => { let t = r()*s; for (let i = 0; i < L.length; i++) if ((t -= W[i]) <= 0) return i; return 0; }, mine = R.own ?? .36;
    this.cloth = (av, own, same) => { this.shade = 99; if (!av.tintable) return null; const mate = same >= 0 && r() < .8; if (!mate && r() >= Math.max(.88, mine)) return null; const L = mate || own && r() < mine ? SH : CL, i = mate ? same : one(L), q = L[0][i], v = .86+r()*.28; this.shade = (L === SH ? 40 : 0)+i; return [clamp(q[1]*v, 0, 255), clamp(q[2]*v, 0, 255), clamp(q[3]*v, 0, 255)]; };
  }
  /** loads figures, takes their pictures and fills the street; `step` lets the game draw in between, `spare` = places kept for officers, the counter rally and helpers */
  async build(R, n, step = async () => {}, keep, spare = 0) {
    const g = this.g, B = g.bodies, max = { low:17, medium:20, high:25, ultra:27 }[g.R.preset] || 20, K3 = this.types(R, max), W = K3.W; if (!this.at) { this.at = CrowdAtlas.of(g); this.ban = new Banners(g.R, B.lib, this.cu); } const cops = ['police_male_01','police_female_01','police_male_07','medical_male_02']; await B.need(cops); for (const c of cops) if (B.av[c]?.slots) { this.at.take(B.av[c], g.R.preset === 'low' ? 2 : 1); await step(); }
    for (let i = 0; i < W.length; i += 4) { await B.need(W.slice(i, i+4).map(q => q[0].id)); for (const [a] of W.slice(i, i+4)) { if (B.av[a.id].slots) { this.at.take(B.av[a.id], g.R.preset === 'low' ? 2 : 1); await step(); } } } this.at.finish(); const ids = W.map(q => q[0].id).filter(i => this.at.layer.has(i)), pick = this.faces(K3, ids);
    this.raster(keep); await step(); const [X, Z] = this.place(n, R.era); n = X.length; await step(); const id = Array.from({ length:n }, (_, i) => i), key = X.map((x, i) => this.ci(x)*this.GZ+this.cj(Z[i])); id.sort((a, b) => key[a]-key[b]); this.room(n+spare);
    this.fc = new Faces(); const r = this.rr = rng(R.era+5), S = PLACE.stage, bans = [], { t:tex, size, own, len } = await sheet(R), fl = Object.entries(R.mix), sy = g.city.T(S.x, S.z), CU = this.cu; this.signs = { size, own }; CU.uSt.value.set(S.x, sy, S.z, 0); this.stage = S; let tick = performance.now(); this.wardrobe(R, r);
    // nobody has a twin close by: of four suggestions the one that looks least like the neighbours
    const col = new Uint8Array(n+spare), pair = new Uint8Array(n+spare), Q = this.QC, twin = (av, c, m) => { let s = 0; for (let k = 0; k < m; k++) { const b = Q.i[k], w = 1/(Q.d[k]+.4); if (this.who[b] === av) s += col[b] === c ? w*5 : w; else if (col[b] === c && c < 99) s += w*.4; } return s; };
    const sets = this.groups(X, Z, id, key, R, r); await step();
    for (let i = 0; i < n; i++) {
      const x = X[id[i]], z = Z[id[i]], base = g.city.T(x, z), m = this.find(x, z, 3.4, Q), gq = sets[this.grp[i]], age = this.old[i]; let av = null, tint = null, best = 1e9, shade = 0; for (let k = 0; k < 4 && best > .12; k++) { const a = pick(r(), age), t = this.cloth(a, true, gq?.shirt), s = twin(a, this.shade, m)+this.fc.same(g.bodies, a, x, z)*2; if (s < best) { best = s; av = a; tint = t; shade = this.shade; } } const y = g.phys.floor(x, z, base+1.1, 1.6) ?? base+.02, d = Math.hypot(x-S.x, z-S.z), edge = this.free(x, z) === 1, u0 = r(), E = this.eye(x, z), face = Math.atan2(E.x-x, E.z-z), zone = edge && d > 60 ? 3 : d < 70 && x < S.x ? 0 : d < 260 ? 1 : 2, seed = r(), s = (av.sex === 'f' ? .92 : .925)+(r()+r())*.066-(age === 2 ? .018 : 0), how = r(), out = zone === 3 ? 2.6 : d < 90 ? .5 : 1; const u = gq?.flags > 0 ? (gq.flags--, r()*R.flags) : u0; let role = 0, bi = -1, yaw = face+(r()+r()-1)*(.42+d*.0008);
      // most look at the stage; the others talk to somebody next to them, look at their telephone or around
      if (how < .06*out) { let b = -1, bd = 1; for (let k = 0; k < m; k++) if (Q.d[k] > .16 && Q.d[k] < bd && !pair[Q.i[k]] && this.role[Q.i[k]] === 0) { bd = Q.d[k]; b = Q.i[k]; } if (b >= 0) { const w = Math.atan2(this.hx[b]-x, this.hz[b]-z); pair[b] = pair[this.n] = 1; yaw = w+(r()-.5)*.5; this.hw[b] = this.F[b*FS+3] = w+Math.PI+(r()-.5)*.5; if (r() < .6) role = MV.talk+1; if (r() < .4) this.role[b] = this.F[b*FS+7] = MV.talk+1; } } else if (how < .075*out) { role = MV.text+1; yaw += (r()-.5)*2; } else if (how < .10*out) { role = MV.film+1; yaw += (r()-.5)*2.4; } else if (how < .14*out) yaw = r()*6.283;
      if (role === 0 && u < R.flags*(d < 260 ? 1 : .7)) { const up = r() < (edge ? .45 : .8); role = (up ? MV.sign : MV.flag)+1; let t = r(), c = 0; for (const [k2, w] of fl) if ((t -= w) <= 0) { c = +k2; break; } const w = .95+r()*.5, h = w*(c === FLAGS.IL || c === FLAGS.BLUE ? .727 : .66); bi = bans.length; bans.push({ x, y, z, yaw, size:s, seed, ds:d, kind:up ? 2 : 0, cell:c, w, h, pole:h+1.0+r()*(up ? 1.1 : .5) }); } else if (role === 0 && u < R.flags+R.signs && own) { role = MV.sign+1; let c = Math.floor(r()*own); for (let i = 0; i < 3 && r() < (len[c]-2)*.16; i++) c = Math.floor(r()*own); /* short slogans are more common than long ones */ const [w, h] = size[c]; bi = bans.length; bans.push({ x, y, z, yaw, size:s, seed, ds:d, kind:1, cell:8+c, w, h, pole:.60+r()*.16 }); }
      const kip = covered(av) ? 0 : av.sex === 'm' && r() < (gq?.rel ?? R.kippa) ? 1+Math.floor(r()*r()*KIPPOT.length) : r() < (av.sex === 'f' ? R.hat*.6 : R.hat*(age === 2 ? 3 : 1)) ? 7+Math.floor(r()*BEANIES.length) : 0;
      const a = this.add(av, x, z, yaw, { ...this.fc.look(g.bodies, av, age, r, { hat:kip > 6 }, x, z), age:undefined, role, zone, camp:0, size:s, seed, y, tone:.80+r()*.34, girth:age === 2 ? .004+r()*r()*.042 : age ? r()*r()*.030-.004 : r()*r()*.014-.005, tint, kip }); this.bi[a] = bi; col[a] = shade; if (performance.now()-tick > 12) { await step(); tick = performance.now(); }
    }
    this.bands = this.band(); this.n0 = n; this.bans = bans; this.folk.settle(this.things || [], r); this.cast?.settle(r); this.n0 = this.n; /* up to here: who came for the rally; police and helpers follow */ this.far = new FarCrowd(g.R, this.at, this.F, this.T, [...this.ban.hand('phone_light'), ...this.ban.hand('film')], CU); this.far.count(this.n); this.tex = tex; this.t = 0; this.beat = 0; this.fear = 0; for (const v of CU.uMd.value) v.set(-1, 0, -1, 0); this.set('calm'); this.set('calm'); this.set('calm', true); this.set('calm', true); return this.n0;
  }
  /** somebody of a group added later carries a flag or a sign; only before begin() */
  carry(a, o) { const F = this.F, k = a*FS; this.role[a] = F[k+7] = (o.sign ? MV.sign : MV.flag)+1; this.bi[a] = this.bans.length; this.bans.push({ x:F[k], y:F[k+1], z:F[k+2], yaw:F[k+3], size:F[k+9], seed:F[k+10], ds:this.ds[a], ...o }); }
  /** everybody has a place: from now on the crowd lives */
  begin() { const L = this.bans; this.own = L.length; L.push({ x:0, y:-50, z:0, yaw:0, size:0, seed:.37, ds:-1, sign:false, cell:FLAGS.IL, w:1.25, h:.91, pole:2.3 }); this.ban.build(L, this.tex); this.ban.size[this.own] = 1; this.bans = null; this.on = true; }
  /** rings of drummers with somebody who leads the chants through a megaphone */
  band() {
    const S = PLACE.stage, F = this.F, n = this.n, out = [], put = (a, x, z, yaw) => { this.hx[a] = F[a*FS] = x; this.hz[a] = F[a*FS+2] = z; if (yaw !== null) this.hw[a] = F[a*FS+3] = yaw; this.link(a, x, z); }; this.gear(); for (const [dx, cz] of BANDS) { const cx = S.x+dx, L = []; for (let a = 0; a < n; a++) { const o = a*FS, d = (F[o]-cx)**2+(F[o+2]-cz)**2; if (d < 30 && this.role[a] === 0) L.push([d, a]); } if (L.length < 12) continue; L.sort((p, q) => p[0]-q[0]); L.slice(0, 8).forEach(([, a], i) => { const lead = i === 0; this.role[a] = F[a*FS+7] = (lead ? MV.mega : MV.drum)+1; const A = i*.8976, R = lead ? 0 : 1.35; put(a, cx+Math.sin(A)*R, cz+Math.cos(A)*R, lead ? Math.atan2(S.x-cx, S.z-cz) : A+Math.PI); }); for (const [d, a] of L.slice(8)) if (d < 4.6) { const o = a*FS, k = 2.25/Math.max(.3, Math.sqrt(d)), x = cx+(F[o]-cx)*k, z = cz+(F[o+2]-cz)*k; put(a, x, z, this.role[a] === 0 ? Math.atan2(cx-x, cz-z) : null); } out.push({ x:cx, z:cz, y:this.g.city.T(cx, cz)+1.1, ids:L.slice(0, 8).map(q => q[1]) }); } this.megas = out.map(b => b.ids[0]); return out;
  }
  /** drum on a strap and megaphone */
  gear() {
    const B = this.g.bodies; if (B.props.drum) return; const chrome = [.72,.73,.75], skin = [.90,.88,.82]; let p = new PropGeo(); p.tube([0,-.13,0], [0,.13,0], .185, .185, [1,1,1], 1, 18, false); for (const y of [-.13, .118]) p.tube([0,y,0], [0,y+.022,0], .195, .195, chrome, 3, 18, false); p.tube([0,.128,0], [0,.131,0], .184, .184, skin, 0, 18); for (let i = 0; i < 6; i++) { const a = i*1.047; p.tube([Math.sin(a)*.196,-.12,Math.cos(a)*.196], [Math.sin(a)*.196,.125,Math.cos(a)*.196], .006, .006, chrome, 3, 4, false); } p.tube([-.17,.12,-.08], [-.13,.50,-.17], .014, .014, [.05,.05,.055], 0, 5, false); p.tube([.17,.12,-.08], [.10,.52,-.17], .014, .014, [.05,.05,.055], 0, 5, false); B.prop('drum', p);
    p = new PropGeo(); p.tube([0,0,-.02], [0,0,.10], .045, .045, [.08,.08,.085], 0, 12); p.tube([0,0,.09], [0,.012,.31], .045, .125, [1,1,1], 1, 16, false); p.tube([0,.012,.312], [0,0,.10], .118, .04, [.16,.16,.17], 0, 16, false); p.tube([0,.012,.305], [0,.012,.318], .128, .128, [.10,.10,.11], 0, 16, false); p.tube([0,-.02,.03], [0,-.13,.02], .016, .018, [.08,.08,.085], 0, 8); B.prop('mega', p);
  }
  /** what somebody with this role carries */
  carries(role) { return role === MV.drum+1 ? DRUM : role === MV.mega+1 ? MEGA : role === MV.torch+1 ? TORCH : null; }
  /** what somebody with habits of their own does at this moment, as long as nothing else keeps them busy (m = their motion) */
  now(H, m) { return H && H.base === m && H.L.length ? H.L[H.i] : null; }
  /** drum, megaphone, or the things of officers (cops.js) */
  wears(a) { const r = this.role[a]; return r > .5 && (this.carries(r) || r === MV.eat+1 && this.folk.hold.get(a)) || this.camp[a] > 1 && this.kit?.(a) || null; }
  /** how somebody nearby makes this motion: the plain clip or a variation of it that belongs to the person */
  how(m, sex, sd) { const M = this.at.mv[m], L = M.near?.[sex]; if (L) { let h = fr(sd*77.7+m*.37); for (let i = 0; i < L.length; i++) if ((h -= L[i].p) < 0) return L[i]; } return M[sex]; }
  /** whoever has a way before him walks in his own manner, the whole way long; null = like everybody. along = the moment of it: metres of the way by the length of his stride */
  manner(a, sex, sd) {
    const G = this.st[a] === PATH ? this.at.mv[MV.walk].gait : null, L = G?.[sex]; if (!L) return null; const H = this.hand[a]; if (H && this.together(a)) { const q = G.pair[H-1]?.[sex]; if (q) return q; }
    const w = this.girth[a] > .34 ? 3 : this.old[a] > 1 ? 2 : 1; let h = fr(sd*53.3); for (let i = 0; i < L.length; i++) { const q = L[i]; if (q.who ? q.who !== w : w > 2) continue; if ((h -= q.p) < 0) return q; } return null; }
  along(q, a, sd) { const F = this.F; if (q.two) { sd = .5; if (this.hand[a]%2 === 0) a = this.mate[a]; } const o = a*FS; return fr((this.flow.rs[a]+clamp(this.t-F[o+6], 0, 2)*Math.hypot(F[o+4], F[o+5]))/q.L+sd*7); }
  /** a couple goes hand in hand (1), an old couple or two friends arm in arm (2), if they have their hands free */
  bond(a, b) { for (const p of [a, b]) { const r = this.role[p]-1; if (this.bi[p] >= 0 || this.fig[p] || r === MV.flag || r === MV.sign || r === MV.mega || r === MV.drum || r === MV.bar) return 0; } if (this.sets[this.grp[a]]?.rel > .5) return 0; const s = this.who[a].sex+this.who[b].sex, u = fr(a*.618+b*.37), old = this.old[a] > 1 && this.old[b] > 1; return s === 'mf' || s === 'fm' ? old ? 2 : u < .62 ? 1 : 0 : s === 'ff' ? u < .34 ? 2 : u < .4 ? 1 : 0 : u < .05 ? 1 : 0; }
  /** a on the left, b on the right of the same line of a route */
  pair(a, b, k) { const W = this.flow; this.hand[a] = k*2-1; this.hand[b] = k*2; this.mate[a] = b; this.mate[b] = a; W.ro[a] = k > 1 ? .215 : .3; W.ro[b] = -W.ro[a]; }
  together(a) { const b = this.mate[a], W = this.flow; return this.st[a] === PATH && this.st[b] === PATH && W.rt[a] === W.rt[b] && this.mate[b] === a && dist2(this.px(a), this.pz(a), this.px(b), this.pz(b)) < .62; }
  /** the moment of that motion, 0..1 */
  when(q, m, sd, ds, a) { return q.p === undefined ? fr(this.cyc(m, sd, ds, a)) : q.beat ? fr(this.beat*q.beat+sd*.13-ds*.0011) : fr(this.t/q.c.dur*(.92+sd*.16)+sd*7); }
  clear() { this.on = this.g.bodies.dim = false; this.g.bodies.lens.value = 1.15; for (const p of [...this.full]) this.g.people.remove(p); this.full.length = 0; this.far?.clear(); this.far = null; this.ban?.clear(); this.n = 0; }
  // ------------------------------------------------------------------ what everybody does
  /** a new mood; it travels through the street from the stage like the sound does. other = the counter rally */
  set(mode, other) {
    const N = this.cu.uMd.value, M = MODES[mode], q = this.cu.uCr2.value; if (mode !== 'call') this.lively[other ? 1 : 0] = LIVE[mode]; if (other) { this.mode2 = mode; q.y = this.tc2 = this.t; } else { if (mode !== 'call') { this.mode = mode; if (mode !== 'chant') this.bars = null; } q.x = this.tc = this.t; } for (let z = other ? 4 : 0, e = other ? 5 : 4; z < e; z++) { const m = M[other ? 0 : z]; let s = 0; for (let i = 0; i < 8; i++) { const v = N[z*8+i], name = m[i*2]; v.z = v.x; v.w = v.y; if (name) { s += m[i*2+1]; v.x = s; v.y = MV[name]; } else { v.x = -1; v.y = 0; } } }
  }
  /** a chant from beat b0 on (a bar line): bars = [length of the call, length of the answer], lead = who calls */
  sing(id, b0, bars, lead) { this.song = id; this.b0 = b0; this.lead = lead; this.bc = 1; this.bars = null; this.set('chant'); this.set('call'); this.bars = bars; }
  /** call and answer: the street follows the caller bar by bar */
  follow() { const [c, n] = this.bars, k = this.beat-this.b0, on = k < 0 ? 1 : c < 1 ? 0 : +(k%((c+n)*4) < c*4-.25); if (on !== this.bc) { this.bc = on; this.set(on ? 'call' : 'chant'); } }
  move(role, sd, zone, ds) { const b = zone === 4; if (role > .5) { const m = role-1; return (m === MV.sign || m === MV.flag) && fr(sd*43.1) > this.live[b ? 1 : 0] ? MV.hold : m; } const h = fr(sd*61.7+Math.floor((this.t+sd*50)/(6+sd*5))*.6180339)*(b ? 1 : 1.35-.65*Math.exp(-ds/70)), nw = b ? this.t-sd*.5 > this.tc2 : this.t-ds*.003-sd*.35 > this.tc, T = this.cu.uMd.value, z = zone*8; for (let i = 0; i < 8; i++) { const v = T[z+i]; if (h < (nw ? v.x : v.z)) return nw ? v.y : v.w; } const q = fr(sd*17.3); return q < .36 ? 0 : q < .66 ? 1 : q < .84 ? 2 : q < .94 ? 3 : 4; }
  cyc(m, sd, ds, a) { const q = this.at.mv[m]; if (q.cpm && a !== undefined) { const F = this.F, o = a*FS, v = Math.hypot(F[o+4], F[o+5]); if (v > .05) return fr(F[o+8])*1.0101+clamp(this.t-F[o+6], 0, 2)*v*q.cpm/F[o+9]; } return q.beat ? this.beat*q.rate+sd*.13-ds*.0011 : this.t*q.rate*(.92+sd*.16)+sd*7; }
  /** where somebody is now */
  px(a) { const o = a*FS, F = this.F, s = this.t-F[o+6]; return F[o]+F[o+4]*(s < 0 ? 0 : s > 2 ? 2 : s); } pz(a) { const o = a*FS, F = this.F, s = this.t-F[o+6]; return F[o+2]+F[o+5]*(s < 0 ? 0 : s > 2 ? 2 : s); }
  /** everybody around a point -> Q.i (who) and Q.d (squared distance); returns how many */
  find(x, z, r, Q = this.QA) {
    const F = this.F, H = this.head, N = this.next, NZ = this.GZ, t = this.t, r2 = r*r, I = Q.i, D = Q.d, max = I.length, m = r+1.4, i1 = this.ci(x+m), j0 = this.cj(z-m), j1 = this.cj(z+m); let n = 0;
    for (let i = this.ci(x-m); i <= i1; i++) for (let j = j0; j <= j1; j++) for (let a = H[i*NZ+j]; a >= 0; a = N[a]) { const o = a*FS; let s = t-F[o+6]; s = s < 0 ? 0 : s > 2 ? 2 : s; const dx = F[o]+F[o+4]*s-x, dz = F[o+2]+F[o+5]*s-z, d = dx*dx+dz*dz; if (d < r2 && n < max) { I[n] = a; D[n++] = d; } } return n;
  }
  // ------------------------------------------------------------------ changes to one person
  /** from now on: this place, this speed, this motion (role = motion+1, 0 = like the others) */
  steer(a, x, z, vx, vz, role, yaw) { const F = this.F, o = a*FS, st = vx || vz ? stepOf(F, o, this.t, this.at.mv) : 0; F[o+8] = Math.floor(F[o+8])+.99*st; F[o] = x; F[o+2] = z; F[o+4] = vx; F[o+5] = vz; F[o+6] = this.t; F[o+7] = this.up[a] ? -1-role : role; if (yaw !== undefined) F[o+3] = yaw; else if (vx || vz) F[o+3] = Math.atan2(vx, vz); this.link(a, x, z); this.page[a>>PG] = 1; if (this.bi[a] >= 0) this.ban.move(this.bi[a], x, F[o+1], z, F[o+3], vx, vz, this.t, st); }
  /** back at the own place */
  sit(a) { this.flow.state(a, AT); this.F[a*FS+1] = this.hy[a]; this.steer(a, this.hx[a], this.hz[a], 0, 0, this.role[a], this.hw[a]); }
  /** a new place to belong to */
  seat(a, x, z, yaw, role) { this.hx[a] = x; this.hz[a] = z; this.hy[a] = this.level(x, z); if (yaw !== undefined) this.hw[a] = yaw; if (role !== undefined) this.role[a] = role; }
  /** not there (yet, or any more) / there again at x, z */
  off(a) { this.flow.state(a, OFF); this.unlink(a); const F = this.F, o = a*FS; F[o+4] = F[o+5] = 0; F[o+7] = -99; this.page[a>>PG] = 1; if (this.bi[a] >= 0) this.ban.hide(this.bi[a]); if (this.up[a]) { this.up[a] = 0; const i = this.full.findIndex(p => p.crowd === a); if (i >= 0) { const p = this.full[i]; this.full.splice(i, 1); if (p.state === 'crowd' && !p.gone) this.g.people.remove(p); } } }
  back(a, x, z) { this.F[a*FS+1] = this.level(x, z); if (this.bi[a] >= 0) this.ban.hide(this.bi[a], false); this.flow.state(a, HOLD); this.tm[a] = this.t; this.steer(a, x, z, 0, 0, 0, this.hw[a]); }
  /** throws flag or sign away */
  drop(a) { if (this.bi[a] >= 0) { this.ban.hide(this.bi[a]); this.bi[a] = -1; this.role[a] = 0; } }
  /** fright: people around a spot run off, some stay and stare; returns how many are within reach of it */
  scare(x, z, r, k = .9) { if (!this.on) return 0; this.flow.wave(x, z, r, k); return this.find(x, z, Math.min(r, 25)); }
  /** the flag in the hands of the player */
  mine(on) { if (this.ban?.mesh) this.ban.hide(this.own, !on); }
  wield(x, y, z, yaw) { this.ban.move(this.own, x, y, z, yaw); }
  // ------------------------------------------------------------------ the people within reach
  promote(dt) {
    const g = this.g, P = g.player, pos = P.pos, v = P.car?.v, L = this.full, F = this.F; if ((this.pt = (this.pt || 0)-dt) > 0) return; this.pt = .08; let x = pos.x, z = pos.z, R = this.reach; if (v && v.speed > 1) { x += v.vx*.5; z += v.vz*.5; R += 1.6; } const Q = this.QA, I = Q.i, D = Q.d, n = this.find(x, z, R, Q); let want = 0; for (let i = 0; i < n; i++) if (F[I[i]*FS+7] > -.5) want++; else D[i] = 1e9; const room = this.cap-L.length;
    for (let k = Math.min(room, want); k > 0; k--) { let b = -1, bd = 1e8; for (let i = 0; i < n; i++) if (D[i] < bd) { bd = D[i]; b = i; } if (b < 0) break; D[b] = 1e9; this.raise(I[b]); } this.reach = clamp(this.reach+(want > room ? -.35 : .06), 1.6, 4.4); const out = (this.reach+(v ? 4 : 1.3))**2;
    for (let i = L.length-1; i >= 0; i--) { const p = L[i]; if (p.gone || p.state !== 'crowd') { this.leave(p); continue; } if (dist2(p.x, p.z, x, z) > out && !(p.busy > g.people.time) && !(p.kept > g.people.time) && p.say < g.people.time) this.lower(p); }
  }
  /** this person becomes a full Person of people.js and is returned */
  raise(a) {
    const g = this.g, F = this.F, o = a*FS, T = this.T, k = a*8, av = this.who[a], p = g.people.add(av, { state:'crowd' }), role = F[o+7]; p.crowd = a; p.mob = this; p.crole = role; p.side = this.camp[a]; p.camp = p.side > 1 ? undefined : p.side ? this.foes : this.ours; /* 'for' | 'against', like in the written lines */ p.x = p.lx = this.px(a); p.z = p.lz = this.pz(a); p.ox = p.oz = 0; p.y = p.yT = F[o+1]; p.yaw = F[o+3]; p.v = Math.hypot(F[o+4], F[o+5]); p.s = F[o+9]; p.k = { girth:this.girth[a], tone:T[k+4]/127.5+10*this.kip[a], tint:T[k+3] > 127 ? [T[k]/255, T[k+1]/255, T[k+2]/255, 3] : [1, 1, 1, 2], seed:F[o+10], hair:this.hair[a], look:[...this.look.subarray(a*4, a*4+4)] }; p.keep = true; p.sd = F[o+10]; p.czone = this.zone[a]; p.cds = this.ds[a]; p.brain = this.brain; p.mv = -1; p.wear = [...this.wears(a) || []]; p.arms = null; p.temper = fr(p.sd*31.7); p.courage = fr(p.sd*57.3); p.curious = fr(p.sd*77.9); if (p.side === 2 || p.side === 3) p.cop = true; if (this.fig[a]) { p.wear = [...this.hab.get(a).on]; this.cast.meet(p, a); } this.s?.greet(p);
    this.full.push(p); this.up[a] = 1; F[o+7] = -1-role; this.page[a>>PG] = 1; return p;
  }
  /** back into the table */
  lower(p) { const a = p.crowd, F = this.F, o = a*FS, i = this.full.indexOf(p); if (i >= 0) this.full.splice(i, 1); this.up[a] = 0; const role = -1-F[o+7]; F[o+1] = p.y ?? F[o+1]; if (this.st[a] !== AT) this.steer(a, p.x, p.z, F[o+4], F[o+5], role, F[o+3]); else if (dist2(p.x, p.z, this.hx[a], this.hz[a]) < .02) this.sit(a); else { this.steer(a, p.x, p.z, 0, 0, role, p.yaw); this.flow.home(a); } this.ya[a] = p.yaw; this.yt[a] = this.t; this.g.people.remove(p); }
  /** somebody who has fallen, fights or was taken away does not belong to the crowd any more */
  leave(p) { const a = p.crowd, i = this.full.indexOf(p); if (i >= 0) this.full.splice(i, 1); if (p.brain === this.brain) p.brain = null; p.keep = !!p.stay; this.up[a] = 0; this.drop(a); this.off(a); p.crowd = undefined; this.lost?.(p, a); }
  /** somebody next to the player: the same motion as in the table, but aware of what happens around */
  mind(p, dt) {
    const P = this.g.people, a = p.crowd, F = this.F, o = a*FS, T = P.time; if (p.state !== 'crowd') { this.leave(p); return; } if (p.busy > T) { p.mv = -1; p.lx = p.x; p.lz = p.z; return; } const s = this.st[a], role = p.crole = -1-F[o+7], H = this.fig[a] ? this.hab.get(a) : null; let vx = 0, vz = 0;
    if (s !== AT || H?.spin) { const k = Math.exp(-dt*1.4); vx = F[o+4]; vz = F[o+5]; p.ox = clamp((p.ox+p.x-p.lx)*k, -1.5, 1.5); p.oz = clamp((p.oz+p.z-p.lz)*k, -1.5, 1.5); p.x = this.px(a)+p.ox; p.z = this.pz(a)+p.oz; }
    else { const dx = this.hx[a]-p.x, dz = this.hz[a]-p.z, d = Math.hypot(dx, dz); if (d > .34 && !this.crush(p)) p.back = true; if (p.back) { if (d < .08) p.back = false; else { const v = Math.min(1.1, .25+d); vx = dx/d*v; vz = dz/d*v; p.x += vx*dt; p.z += vz*dt; } } }
    p.lx = p.x; p.lz = p.z; if (this.bi[a] >= 0) this.ban.move(this.bi[a], p.x, p.y, p.z, p.yaw, vx, vz, this.t); const v = Math.hypot(vx, vz), G = p.gz && p.gz.t > T && p.mood > .5; p.mood = damp(p.mood, 0, .05, dt);
    if (v > .28 && !(H?.spin && s === AT)) { p.v = damp(p.v, v, 8, dt); if (v > .6 || s === AT) p.yaw = dampAngle(p.yaw, Math.atan2(vx, vz), 7, dt); if (p.mv !== -2) { p.mv = -2; p.act(null, { fade:.25 }); if (this.role[a] === MV.bar+1) p.hold('carry_walk', 'arms'); else if (this.hand[a] && this.together(a)) { p.two = true; p.hold(PAIR[this.hand[a]-1], 'arms'); } } return; }
    p.v = 0; p.yaw = dampAngle(p.yaw, G ? Math.atan2(p.gz.x-p.x, p.gz.z-p.z) : F[o+3], G ? 5 : s === AT ? 2.5 : 6, dt); const m = role > .5 ? role-1 : p.join?.t > T ? p.join.m : this.move(0, p.sd, p.czone, p.cds), own = this.now(H, m), q = own || this.how(m, p.sex, p.sd), mk = own ? 64+H.i : m; if (mk !== p.mv) { if (p.two) { p.two = false; p.hold(null); } p.mv = mk; p.act(q.c.name, { fade:.3 }); p.wear = [...(own ? own.wear : H ? H.on : this.wears(a) || q.wear || [])]; p.k.tint[3] = p.k.tint[3]%2+2+(m === MV.text ? q.p ? 0 : 4 : m === MV.film ? 8 : 0); } const f = (own ? fr((this.t-q.t0)/q.c.dur) : this.when(q, m, p.sd, p.cds))*q.span*q.c.dur; p.t = f; if (p.an) p.an.t = f-dt;
    if (p.d2 < 14 && p.say < T && (this.chat || 0) < T && Math.random() < dt*.35) { const own = this.own2?.get(a), kind = H ? H.say : own || p.side > 1 ? null : this.topic?.(p, m); if (kind && p.bark(kind)) { this.chat = T+4+Math.random()*5; return; } const L = H ? null : own || (p.side === 3 && s !== AT ? this.unit : p.cop ? COPS : p.side === 1 ? this.lines2 : p.side ? null : this.lines); if (L?.length) { this.chat = T+3.5+Math.random()*5; let i; do i = Math.floor(Math.random()*L.length); while (i === this.li && L.length > 1); this.li = i; p.speak(L[i]); } }
  }
  // ------------------------------------------------------------------ interfaces for the other systems
  /** who stands first in the line of a blow or a shot: from x, z towards dx, dz, at most `reach` metres away. This person becomes a full Person (or is one already) and is returned, null when nobody is hit; `crowd.hitD` = how far away.
   *  force (0 nothing, 1 a hard blow, 3 a shot) = how many of the others start to run; y, dy = height of the line and its slope per metre, for shots that may pass over the heads */
  strike(x, z, dx, dz, force = 0, reach = 1.6, y, dy = 0) {
    this.hitD = 0; if (!this.on) return null; const l = Math.hypot(dx, dz) || 1, F = this.F, Q = this.QC; dx /= l; dz /= l; let who = null, best = reach; const test = (px, py, pz, s) => { const X = px-x, Z = pz-z, f = X*dx+Z*dz; if (f < .05 || f >= best || Math.abs(X*dz-Z*dx) > .27) return false; if (y !== undefined) { const h = y+dy*f-py; if (h < 0 || h > 1.88*s) return false; } best = f; return true; };
    for (const p of this.full) if (!p.gone && !p.rag && test(p.x, p.y, p.z, p.s)) who = p; for (let s = 0; s < best+1.4; s += 2) { const n = this.find(x+dx*s, z+dz*s, 1.45, Q); for (let i = 0; i < n; i++) { const a = Q.i[i], o = a*FS; if (F[o+7] > -.5 && test(this.px(a), F[o+1], this.pz(a), F[o+9])) who = a; } }
    if (who === null) return null; this.hitD = best; const p = typeof who === 'number' ? this.raise(who) : who; p.busy = Math.max(p.busy || 0, this.g.people.time+.4); if (force > .2) this.scare(p.x, p.z, 1.6+force*2.2, Math.min(.95, .3+force*.4)); return p;
  }
  /** what the ears get, five times a second: people per eighth of the circle (0 = +Z, then towards +X), how close they stand, how big the crowd is, what it does and on which beat */
  listen(dt) {
    const H = this.hear, g = this.g; H.t0 = g.time-this.beat*60/(this.bpm || 125); if ((this.ht = (this.ht || 0)-dt) > 0) return; this.ht = .2; const N = this.dens, NZ = this.GZ, GX = this.GX, GZ0 = this.GZ0, DZ = NZ>>1, DX = this.NX>>1; if ((this.dq = (this.dq || 0)-1) <= 0) { this.dq = 14; N.fill(0); const C = this.ce; for (let a = 0; a < this.n; a++) { const k = C[a]; if (k >= 0 && this.camp[a] < 2) N[((k/NZ|0)>>1)*DZ+(k%NZ>>1)]++; } }
    const c = g.R.cam.position, D = this.sum, S = 8; D.fill(0); let near = 0, all = 0;
    for (let i = 0; i < DX; i++) for (let j = 0; j < DZ; j++) { const n = N[i*DZ+j]; if (!n) continue; const x = GX+(i+.5)*S-c.x, z = GZ0+(j+.5)*S-c.z, d2 = x*x+z*z, w = n/(1+d2/420); all += w; if (d2 < 256) near += n; if (d2 < 30) { for (let k = 0; k < 8; k++) D[k] += w/8; continue; } D[Math.round(Math.atan2(x, z)/.7853982+8)&7] += w; }
    for (let k = 0; k < 8; k++) H.dir[k] = 1-Math.exp(-D[k]/70); H.near = clamp(near/900); H.all = 1-Math.exp(-all/420); this.tell();
  }
  /** what they do, for the ears */
  tell() {
    const H = this.hear, g = this.g; H.heat = clamp(Math.max(this.fear, this.heat || 0)); H.mode = this.fear > .55 ? 'panic' : HEAR[this.mode] || 'talk'; H.chant = this.mode === 'sing' || this.mode === 'chant' || this.mode === 'jump' ? this.song || null : null; H.t1 = H.chant && this.bars ? g.time-(this.beat-this.b0)*60/(this.bpm || 125) : H.t0; H.lead = H.chant && this.bars ? this.lead : null;
  }
  crush(p) { const c = this.g.player; return !c.car && dist2(p.x, p.z, c.pos.x, c.pos.z) < .9; }
  // ------------------------------------------------------------------ one frame
  update(dt) {
    if (!this.on) return; const g = this.g, cam = g.R.cam; g.bodies.dim = g.sky.night > .8; this.t += dt; if (!this.audio) this.beat += dt*(this.bpm || 125)/60; this.fear = Math.max(0, this.fear-dt*.04); if (this.bars) this.follow(); if (dt > 0) { this.flow.update(dt); if (g.started) this.promote(dt); this.folk.update(dt); this.listen(dt); }
    const u = this.cu, L = this.live, k = 1-Math.exp(-dt*1.3); L[0] += (this.lively[0]-L[0])*k; L[1] += (this.lively[1]-L[1])*k; u.uCr.value.set(this.t, this.beat, this.near, L[1]); u.uSt.value.w = L[0]; this.far.view(cam, g.R.r.domElement.height); if (/light|sing/.test(this.mode)) this.lit = this.t+4; this.far.l.visible = this.t < (this.lit || 0); this.skinned(cam); this.flush(); this.ban.flush();
  }
  /** sends the changed parts of the table to the graphics card: whole pages, neighbours together */
  flush() { const G = this.page, n = (this.n>>PG)+1, I = this.far.F, L = I.updateRanges; let k = 0, i = 0; L.length = 0; while (i < n) { if (!G[i]) { i++; continue; } let j = i; while (j < n && (G[j] || G[j+1])) G[j++] = 0; const q = this.ur[k] ||= { start:0, count:0 }; q.start = (i<<PG)*FS; q.count = Math.min(this.N, j<<PG)*FS-q.start; L.push(q); k++; i = j; } if (k) I.needsUpdate = true; if (this.dT) { this.dT = false; this.far.T.needsUpdate = true; } }
  /** simple figures between arm's reach and the pictures */
  skinned(cam) {
    const g = this.g, B = g.bodies, F = this.F, T = this.T, c = cam.position, near = this.near, zk = g.R.zk || 1, pl = VF.planes, P = g.player, fx = P.pos.x-c.x, fz = P.pos.z-c.z, fl = Math.hypot(fx, fz) || 1, foot = g.started && !P.car && fl < 7, t = this.t, Q = this.QB, I = Q.i, b = this.bl, bn = this.ban, bA = bn.A; VM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); VF.setFromProjectionMatrix(VM); let cnt = 0; b.x = fx/fl; b.z = fz/fl; b.l = foot ? fl : 0; b.k = 1-smooth(2.2, 2.75, c.y-this.level(c.x, c.z)); this.cu.uLk.value.set(b.x, b.z, b.l, 0); this.cu.uCr2.value.z = foot ? (P.pos.y+1.5-c.y)/fl : 0; if (!this.small) B.lens.value = this.inside(c.x, c.z) ? .62 : 1.15; const n = this.find(c.x, c.z, near*1.06, Q); bn.start(near); bn.take(this.own); const wk = this.wk, W = wk.a; wk.a = wk.b; wk.b = W; wk.m = wk.n; wk.n = 0;
    for (let u = 0; u < n; u++) {
      const a = I[u], o = a*FS, role = F[o+7], bi = this.bi[a], vv = F[o+4]*F[o+4]+F[o+5]*F[o+5], go = vv > .06; if (go && wk.n < 12 && Q.d[u] < 121) { const j = wk.n++*4, v = Math.sqrt(vv); W[j] = this.px(a); W[j+1] = this.pz(a); W[j+2] = F[o+4]/v; W[j+3] = F[o+5]/v; } if (bi >= 0 && Q.d[u] < bn.r2) { this.shift(bA[bi*16], bA[bi*16+2], c, go); bn.take(bi, this.sx, this.sz); } if (role < -.5) continue; let x = this.px(a), z = this.pz(a); if (Q.d[u] < 121) { this.shift(x, z, c, go); x += this.sx; z += this.sz; } const y = F[o+1], dx = x-c.x, dy = y+.95-c.y, dz = z-c.z, D = Math.sqrt(dx*dx+dy*dy+dz*dz), sd = F[o+10]; if (D >= near*(.94+.12*fr(sd*91.7))) continue; let out = false; for (let i = 0; i < 4; i++) { const N = pl[i].normal; if (N.x*x+N.y*(y+.95)+N.z*z+pl[i].constant < -1.15) { out = true; break; } } if (out) continue;
      const av = this.who[a], m = this.move(role, sd, this.zone[a], this.ds[a]), H = this.fig[a] ? this.hab.get(a) : null, own = this.now(H, m), mk = own ? 64+H.i : m, seen = t-this.yt[a] < .3, k = a*8, lod = D < this.fine*zk ? 0 : D < this.fine*3.2*zk ? 1 : 2; let yaw = F[o+3]; if (seen) { yaw = this.ya[a]+wrap(yaw-this.ya[a])*Math.min(1, (t-this.yt[a])*7); if (mk !== this.m1[a]) { this.m0[a] = this.m1[a]; this.mt[a] = t; } } this.ya[a] = yaw; this.yt[a] = t; this.m1[a] = mk;
      const q = own || m === MV.walk && this.manner(a, av.sex, sd) || this.how(m, av.sex, sd), w = own ? fr((t-q.t0)/q.c.dur) : q.L ? this.along(q, a, sd) : this.when(q, m, sd, this.ds[a], a), f = w*q.span*(q.c.frames-1), i = f|0, mix = (t-this.mt[a])*3.6; let fa = q.c.start+i, fb = fa+1, fm = lod < 2 ? f-i : 0; if (mix < 1) { const m0 = this.m0[a], h0 = m0 > 63 ? H?.L[m0-64] : null, m2 = m0 > 63 ? 0 : m0, q0 = h0 || this.how(m2, av.sex, sd); fb = fa; fa = q0.c.start+((h0 ? fr((t-h0.t0)/h0.c.dur) : this.when(q0, m2, sd, this.ds[a], a))*q0.span*(q0.c.frames-1)|0); fm = mix; } const h = yaw/2; QY.y = Math.sin(h); QY.w = Math.cos(h);
      K.girth = this.girth[a]; K.tone = T[k+4]/127.5+10*this.kip[a]; K.seed = sd; K.hair = this.hair[a]; for (let e = 0; e < 4; e++) K.look[e] = this.look[a*4+e]; K.tint[0] = T[k]/255; K.tint[1] = T[k+1]/255; K.tint[2] = T[k+2]/255; K.tint[3] = (T[k+3] > 127 ? 3 : 2)+(m === MV.text ? q.p ? 0 : 4 : m === MV.film ? 8 : 0); B.push(av.slots[lod], x, y+(m === MV.jump ? Math.abs(Math.sin(w*Math.PI))*.16 : 0), z, F[o+9], QY, fa, fb, fm, av.i, av.lum, K); const wear = own ? own.wear : H ? H.on : this.wears(a) || q.wear; if (wear) for (let e = 0; e < wear.length; e++) { const W = wear[e]; B.attach(W[0], av.sex, W[1], x, y, z, F[o+9], QY, fa, fb, fm, W[2], W[3], 0, sd); } cnt++;
    } this.drawn = cnt;
  }
  /** people make room for the view: a lane stays open between the camera and the player, and nobody stands at the lens while it is as low as their heads. sx, sz = how far somebody at x, z steps aside */
  shift(x, z, c, go) {
    const b = this.bl; let dx = x-c.x, dz = z-c.z, X = 0, Z = 0; if (b.l > 0) { const f = dx*b.x+dz*b.z, u = dx*b.z-dz*b.x, a = Math.abs(u); if (a < 1.6 && f > -1.2 && f < b.l-.25) { const k = smooth(-1.2, -.2, f)*(1-smooth(b.l-1.1, b.l-.25, f))*Math.max(.5, .32+.42*f/b.l)*(1-a/1.6)*(u < 0 ? -1 : 1); X = b.z*k; Z = -b.x*k; dx += X; dz += Z; } }
    const r = Math.hypot(dx, dz); if (r < 1.8) { const k = .95*(1-r/1.8)*b.k/Math.max(r, .05); X += dx*k; Z += dz*k; }
    // and for whoever squeezes past
    if (!go) { const W = this.wk.a; for (let i = 0, n = this.wk.m*4; i < n; i += 4) { const ux = x-W[i], uz = z-W[i+1], f = ux*W[i+2]+uz*W[i+3], s = ux*W[i+3]-uz*W[i+2], a = Math.abs(s); if (a < .60 && f > -.55 && f < 1.15) { const k = (.60-a)*smooth(1.15, .35, f)*smooth(-.55, -.1, f)*(s < 0 ? -1 : 1); X += W[i+3]*k; Z -= W[i+2]*k; } } }
    this.sx = X; this.sz = Z;
  }
  /** the same for somebody who is a full person at the moment: moved aside while being drawn */
  part(p) { this.shift(p.x, p.z, this.g.R.cam.position, this.st[p.crowd] !== AT); p.x += this.sx; p.z += this.sz; }
}
