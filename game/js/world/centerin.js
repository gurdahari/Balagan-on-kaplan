// Life inside Dizengoff Center: near the player every open shop is a real room of world/rooms (the painted one goes meanwhile), all other fronts stop a body; opening hours, grilles on Shabbat,
// how full the house is by the hour, the look into the bag at the gates. Geometry: tools/landmarks/center_in.py, shops: data/center.js, people: world/inside.js, texts: data/mall.js. docs/CENTER.md
import { THREE, std } from '../render/shared.js';
import { GR } from '../phys/world.js';
import { hash, dist2 } from '../core/util.js';
import { gapOf, H } from './center.js';
import { OUT, GRILLES } from '../../data/center.js';
import { Folk } from './centerfolk.js';
const NEAR = 42;                                                             // metres round the player where fronts are solid
/** front of a shop without a door: glass with a thin frame on both sides of the opening (used by rooms/make.js) */
export function openFront(u, col) {
  const [gx, gw] = gapOf(u), w = u.W/2, panes = [], bars = [], side = (a, b) => { if (b-a < .16) { bars.push([a, 0, b, H]); return; } panes.push([a+.035, .09, b-.035, H-.05]); bars.push([a, 0, a+.035, H], [b-.035, 0, b, H], [a+.035, 0, b-.035, .09], [a+.035, H-.05, b-.035, H]); };
  side(-w, gx-gw); side(gx+gw, w); bars.push([gx-gw, H-.05, gx+gw, H]); return { z:-.035, H, W:u.W, col, gap:[gx-gw, gx+gw], doors:[], panes, bars, out:[] };
}
const inside = (P, x, z) => { let c = false; for (let i = 0, j = P.length-1; i < P.length; j = i++) { const a = P[i], b = P[j]; if (a[1] > z !== b[1] > z && x < (b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]) c = !c; } return c; };
/** the lower floor reaches out under the street: the house whose outline it is, or the nearer one */
const side = (x, z) => inside(OUT.A, x, z) ? 'A' : inside(OUT.B, x, z) ? 'B' : Math.hypot(x+1066, z+270) < Math.hypot(x+1004, z+292) ? 'A' : 'B';
export class CenterIn {
  constructor(C) {
    const g = this.g = C.g; this.C = C; this.t = 0; this.solid = new Map(); this.L = { A:g.landmarks.list.find(l => l.id === 'center_a'), B:g.landmarks.list.find(l => l.id === 'center_b') }; this.place = {}; for (const b of ['A', 'B']) { const q = this.place[b] = this.L[b] && g.inside.places.find(p => p.L === this.L[b]); if (q) { q.busy = () => this.busy(); q.center = this; } }
    for (const z of g.landmarks.zones) for (const b of ['A', 'B']) if (z.L && z.L === this.L[b] && z.name === 'mall') { const P = OUT[b], low = z.L.h-.9, top = z.L.h+(b === 'A' ? 12.8 : 13.1); z.in = (x, y, zz) => y < top && inside(P, x, zz) || y < low && side(x, zz) === b; }
    // the shops as rooms
    const F = g.rooms.plan; for (const u of C.units) {
      if (!u.open || !this.L[u.b]) continue; const c = Math.cos(u.yaw), s = Math.sin(u.yaw), B = this['B'+u.b] ||= { id:9e6+(u.b === 'A' ? 1e5 : 2e5), gf:4.45, fh:4.45, y0:0, rings:[], mall:true }, G = { mall:u, o:{ name:'mall', t:0 }, B }, F0 = openFront(u, C.frame(u));
      const e = u.e = { id:u.id, mall:this, m:u, unit:{ y:u.y, B, a:0, b:u.W }, u:{ id:u.id, kind:u.kind, he:u.he, en:u.en, real:true }, kind:u.kind, B, gates:[], x:u.x, z:u.z, room:null, house:{ done:true, l:[] }, plan:{ mall:u, yaw:u.yaw, c, s, x:u.x, z:u.z, w:u.w, d:u.d, want:u.d, h:3.25, y:u.y, nx:s, nz:c, holes:[{ G, F:F0, x:0, sx:1, sy:1 }] } };
      F.list.push(e); const k = F.key(u.x, u.z); (F.cells.get(k) || F.cells.set(k, []).get(k)).push(e);
    }
    this.grilles(); this.folk = new Folk(this);
  }
  // ------------------------------------------------------------------ the shops
  /** may this shop have its real room now? closed ones stay painted and shut, except round the player */
  live(e, P) { return Math.abs(e.unit.y-P.y) < 2.2 && this.L[e.m.b].there && (this.C.open(e.m, this.g.life?.day ?? 4, this.g.sky.hours) || e.room && e.room === this.g.rooms.at); }
  opens(e) { return this.C.open(e.m, this.g.life?.day ?? 4, this.g.sky.hours); }
  /** the real room stands: the painted one goes, the front opens (R = room or null) */
  swap(e, R) { const u = e.m, A = this.C.A?.[1]; u.room = R; if (A) { A.setX(u.i, R ? 0 : u.W); A.needsUpdate = true; } if (R) this.bar(u, false); else this.bar(u, true); }
  bar(u, on) { let c = this.solid.get(u); if (on && !c && !u.room) { const s = Math.sin(u.yaw), k = Math.cos(u.yaw); c = this.g.phys.box(u.x-s*.10, u.y+H/2, u.z-k*.10, u.W/2, H/2, .10, u.yaw, { groups:GR.static, tag:'building' }); c.mat = 'glass'; this.solid.set(u, c); } else if (!on && c) { this.g.phys.w.removeCollider(c, false); this.solid.delete(u); } }
  // ------------------------------------------------------------------ people who go in and out of the shops
  lend(p) { const q = p.home; if (!q?.center) return; const i = q.list.indexOf(p); if (i >= 0) q.list.splice(i, 1); q.leave(p); p.goal = p.seg = p.way = p.lead = null; }
  back(p, b) { const q = this.place[b]; if (!q || q.list.length > q.cap*1.15) { this.g.people.remove(p); return; } p.home = q; p.brain = q.brain; p.keep = true; p.k.room = 1; p.goal = p.seg = p.way = p.last = null; if (p.state !== 'flee') { p.state = 'walk'; p.act(null); } q.list.push(p); }
  // ------------------------------------------------------------------ hours
  /** 0 the house is shut, 1 as full as it gets */
  busy(d = this.g.life?.day ?? 4, h = this.g.sky.hours) { const at = L => { for (let i = 1; i < L.length; i += 2) if (h < L[i+1]) { const t = (h-L[i-1])/(L[i+1]-L[i-1]); return L[i]+(L[i+2]-L[i])*Math.max(0, Math.min(1, t)); } return L[L.length-1]; }; return d === 5 ? at([0, 0, 7, 0, 9.5, .7, 12, 1, 14.5, .8, 15.5, .4, 16.8, .25, 17.4, .04, 24, .03]) : d === 6 ? at([0, .02, 9, .04, 19.2, .05, 20, .7, 22, .85, 24, .5]) : at([0, .03, 6, .03, 8.5, .15, 10.5, .4, 13, .65, 16, .8, 18.5, 1, 20.5, .8, 21.8, .35, 22.3, .06, 24, .03]); }
  /** may one walk through the whole house? */
  shut(d = this.g.life?.day ?? 4, h = this.g.sky.hours) { return d === 5 ? h < 7 || h >= 17.4 : d === 6 ? h < 19 : h < 6.5 && h >= (d === 0 ? 1.5 : 0) || h >= 22.5; }
  /** gate 5 and the way to gate 7: Sunday to Thursday 6-24, Friday 6-1, Saturday 9-1 */
  night(d = this.g.life?.day ?? 4, h = this.g.sky.hours) { return d === 6 ? h >= 1 && h < 9 : h < 6 && !(d === 0 && h < 1); }
  /** who of the staff is on duty: at gate 5 always when it is open, at the others with the house */
  duty(q) { return q.fair ? this.fair() : q.gate === 5 ? !this.night() : !this.shut(); }
  /** the house empties when it closes: a few leave at a time, those nobody is looking at first */
  thin() {
    for (const b of ['A', 'B']) { const q = this.place[b]; if (!q) continue; let n = Math.min(3, Math.ceil(q.list.length-q.cap*1.15)); for (let i = q.list.length; i-- > 0 && n > 0;) { const p = q.list[i]; if (p.post || p.gone || q.seen(p.x, p.y, p.z)) continue; q.drop(p); n--; } for (const s of q.posts) if (s.p && !this.duty(s) && !q.seen(s.x, s.y, s.z)) { const p = s.p; s.p = null; q.drop(p); } }
  }
  // ------------------------------------------------------------------ food market in the hall of building B
  /** Thursday 12-20, Friday 10-17 */
  fair(d = this.g.life?.day ?? 4, h = this.g.sky.hours) { return d === 4 ? h >= 12 && h < 20 : d === 5 && h >= 10 && h < 17; }
  /** the stands come and go only while nobody stands among them, or when the clock has jumped */
  market(me) {
    const L = this.L.B, M = L?.meta.market, q = this.place.B, C = this.C.in?.M; if (!M) return; const h = this.g.sky.hours, want = this.fair(), jump = Math.abs(h-(this.was ?? -9)) > .25; this.was = h;
    if (want !== this.fairOn && (jump || this.fairOn === undefined || dist2(me.x, me.z, L.x, L.z) > 34*34 || Math.abs(me.y-L.h+4.6) > 3)) {
      this.fairOn = want; for (const c of this.tables || []) this.g.phys.w.removeCollider(c, false); this.tables = want ? M.boxes.map(b => this.g.phys.box(b[0]+L.x, b[1]+L.h, b[2]+L.z, b[3], b[4], b[5], b[6], { groups:GR.static, tag:'building' })) : null;
      if (q) { for (const s of q.spots) if (s.fair) s.occ = want ? 0 : 1; if (!want) for (const s of q.posts) if (s.fair && s.p) { const p = s.p; s.p = null; q.drop(p); } }
    }
    for (const p of L.parts) if (p.o.name === 'market') { p.spin = 0; p.far = this.fairOn ? 75 : -1; } if (C) C.userData.far = this.fairOn ? 60 : 0;
  }
  // ------------------------------------------------------------------ grilles that close the galleries when the house is shut: [building, x, y, z, yaw, width]
  grilles() {
    this.gr = []; this.lots = [0, 1].map(() => ({ P:[], N:[], I:[] })); const box = (P, N, I, a, x, y, z, X, Y, Z) => { const [ox, oy, oz, yaw] = a, C = Math.cos(yaw), S = Math.sin(yaw), q = [[x,y,z],[X,y,z],[X,Y,z],[x,Y,z],[x,y,Z],[X,y,Z],[X,Y,Z],[x,Y,Z]].map(p => [ox+p[0]*C+p[2]*S, oy+p[1], oz-p[0]*S+p[2]*C]); for (const [i, j, k, l, n] of [[4,5,6,7,[0,0,1]],[1,0,3,2,[0,0,-1]]]) { const v = P.length/3; for (const m of [i, j, k, l]) { P.push(...q[m]); N.push(n[2]*S, 0, n[2]*C); } I.push(v, v+1, v+2, v, v+2, v+3); } };
    for (const [b, x, y, z, yaw, w, late] of GRILLES) { const P = this.lots[late].P, N = this.lots[late].N, I = this.lots[late].I; const a = [x, y, z, yaw]; for (let h = .06; h < 3.6; h += .115) box(P, N, I, a, -w/2, h, -.012, w/2, h+.022, .012); for (let i = 0, n = Math.ceil(w/.42); i <= n; i++) box(P, N, I, a, -w/2+i*w/n-.011, .02, -.014, -w/2+i*w/n+.011, 3.62, .014); this.gr.push({ b, x, y, z, yaw, w, late, col:null, on:false }); }
    const mat = std({ color:0x9a9ea2, roughness:.42, metalness:.7, side:THREE.DoubleSide }, { key:'centergrille', indoor:1 }); for (const q of this.lots) { const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(q.P, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(q.N, 3)); G.setIndex(q.I); const m = q.m = new THREE.Mesh(G, mat); m.name = 'center grilles'; m.matrixAutoUpdate = false; m.visible = false; this.C.group.add(m); q.P = q.N = q.I = null; }
  }
  close(late, on) { const q = this.lots[late]; if (q.on === on) return; q.on = q.m.visible = on; for (const r of this.gr) { if (r.late !== late) continue; if (on && !r.col) r.col = this.g.phys.box(r.x, r.y+1.8, r.z, r.w/2, 1.8, .06, r.yaw, { groups:GR.static, tag:'building' }); else if (!on && r.col) { this.g.phys.w.removeCollider(r.col, false); r.col = null; } } }
  /** twice a second */
  update(dt) {
    if (this.near) this.folk.update(dt, this.g.player.pos);
    if ((this.t -= dt) > 0) return; this.t = .4; const g = this.g, P = g.player.pos, me = { x:P.x, y:P.y, z:P.z }; let n = 0; if (this.near === false && dist2(P.x, P.z, this.C.L.x, this.C.L.z) > 260*260) return; this.near = dist2(P.x, P.z, this.C.L.x, this.C.L.z) < 240*240;
    for (const u of this.C.units) { const want = this.near && this.L[u.b]?.there !== false && dist2(u.x, u.z, me.x, me.z) < (NEAR+u.W/2)**2, has = this.solid.has(u); if (want !== has && !u.room && (want || dist2(u.x, u.z, me.x, me.z) > (NEAR+12)**2) && n++ < 40) this.bar(u, want); }
    if (this.near) { this.market(me); this.thin(); }
    // the grilles go down only behind the last ones, and never before the eyes of somebody who stands in them
    if (this.near) for (const late of [0, 1]) { const s = late ? this.night() : this.shut(); if (s !== this.lots[late].on && !(s && this.gr.some(r => r.late === late && Math.abs(r.y-me.y) < 3 && dist2(r.x, r.z, me.x, me.z) < 2.2*2.2))) this.close(late, s); }
  }
}
