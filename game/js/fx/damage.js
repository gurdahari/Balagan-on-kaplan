// Everything can break, it only depends on the energy: joules of the hit against the strength of the material (numbers: data/materials.js, look: fx/marks.js, who is it: fx/spot.js).
//   hit(x, y, z, nx, ny, nz, { E, r, how, by, dx, dy, dz, thing, col }) -> null: nothing drawn here | { mat, broke, open }   open = it goes on behind (a shot through a pane)
//     x y z = the point, n = away from the wall, E = J, r = radius of what hits (m, HOW has one for each), how = fist | foot | body | thing | bullet | car | lorry | blast, by = 'player' | person | car | null, d = way it flies, thing = its name, col = collider that was hit
//     The older form hit({ x,y,z, nx,ny,nz, dx,dy,dz, e, kind:'blow|bat|throw|shot|blast', by, thing, col }) works as well.
//   crash(car, e) and sweep(car): vehicles. blast(x, y, z, r, E, by): a pressure wave. near(x, z, r): what is broken there. clean(x, z, r): sweeps the splinters away. state(x, y, z): 0 whole, 1 cracked, 2 gone, for the pane at a point
// Every break sends one g.emit('event', { kind:'broken', x,y,z, k, r, who, to, tags, mat, value, B, shop, id }); it stays for the day, see `log`.
import { Q as QU } from '../render/shared.js';
import { sub } from '../render/multi.js';
import { Buildings } from '../world/buildings.js';
import { clamp, dist2, hash } from '../core/util.js';
import { MAT, GLASS, CORE, PRICE, PARTS, HOW, WIDE, NOSE, crater, stage } from '../../data/materials.js';
import { FRONT } from '../world/rooms/plan.js';
import { front } from '../world/places.js';
import { Marks, Bits, MK, LAYER } from './marks.js';
import { Spot, FINISH } from './spot.js';
import { Aftermath } from './aftermath.js';
const on = Buildings.on, R = Math.random, pick = a => a[Math.floor(R()*a.length)], rnd = (a, b) => a+(b-a)*R(), S9 = 10;
/** parts of the facade kit by name: what they are made of; layers of the kit: 0..31 plaster and stone, 200 201 paint, 202 203 metal, 204 glass, 205 206 lamps and rooms */
const PART = [[/^(shop_shutter|garage)/, 'shutter'], [/^(shutter_wood|pergola|shop_wood|door_wood|door_service)/, 'wood'], [/^(ac_|roof_|electric|meter|gas_|satdish|vent|heater|antenna|water|pipe|cable|camera|mail|intercom|bars_|bal_bars|bal_french|scaffold|shop_|door_)/, 'metal'], [/^(plants|flowerbox|bougain)/, 'leaf'], [/^(awning|laundry)/, 'cloth']];
const OLD = { blow:'fist', bat:'thing', throw:'thing', shot:'bullet', blast:'blast', body:'body' }, GOODS = [[.55,.30,.16],[.75,.72,.64],[.16,.28,.42],[.45,.08,.06]], EMPTY = [];
export class Damage {
  constructor(g) {
    this.g = g; this.low = g.R.q.detail < .7; this.spot = new Spot(g); this.marks = new Marks(g); this.bits = new Bits(g); this.panes = new Map(); this.chips = []; this.tears = []; this.log = []; this.pend = []; this.floor = []; this.n = 0; this.shops = new Map(); this.gates = new Map(); this.posts = new Map(); this.bells = new Map();
    this.marks.lost = S => this.whole(S); g.on('crash', (c, e) => this.crash(c, e)); g.on('quarter', (q, there, name) => { if (name === 'houses') there ? this.come(q) : this.go(q); }); g.on('room', (Q, w) => { if (w === 'up' || w === 'down') this.room(Q, w === 'up'); });
    for (const q of new Set(g.buildings.list.map(B => B.quarter))) if (q?.built) this.come(q); this.after = new Aftermath(this);
  }
  /** houses come and go by quarters of 256 m */
  come(q) { const put = (m, k, v) => (m.get(k) || m.set(k, []).get(k)).push(v); for (const u of q.built.units) put(this.shops, u.B.id, u); for (const G of q.built.gates) put(this.gates, G.B.id, G); for (const e of q.built.posts || []) this.posts.set(e, q); }
  go(q) {
    const S = new Set(q.houses.map(B => B.id)), stay = o => !(o.B && S.has(o.B.id)); for (const id of S) { this.shops.delete(id); this.gates.delete(id); } for (const e of q.built?.posts || []) this.posts.delete(e); for (const G of q.built?.gates || []) if (G.solid) this.unshell(G); this.spot.forget(S);
    for (const [k, s] of this.panes) if (!stay(s.p)) this.panes.delete(k); this.marks.leave(S); for (const k of ['chips', 'tears', 'log', 'pend']) if (this[k].length) this[k] = this[k].filter(stay);
  }
  shopAt(B, x, z) { let r = null, d = 16; for (const u of this.shops.get(B?.id) || EMPTY) { const q = dist2(u.x, u.z, x, z)-((u.b-u.a)/2)**2; if (q < d) { d = q; r = u; } } return r; }
  gateOf(o) { if (o.k || !o.f || !o.B) return null; for (const G of this.gates.get(o.B.id) || EMPTY) if (G.f.k === o.f.k && o.t > G.o.a-.02 && o.t < G.o.b+.02 && o.y < G.y-o.B.y0+G.h) return G; return null; }
  // ------------------------------------------------------------------------------------------ the one entrance
  hit(x, y, z, nx, ny, nz, o) {
    let h = x; if (typeof x === 'object') h = { ...x, E:x.e, how:x.kind === 'blow' && x.e > 120 ? 'foot' : OLD[x.kind] || x.kind }; else h = { ...o, x, y, z, nx, ny, nz };
    h.how ||= 'thing'; h.r ??= HOW[h.how]?.[0] ?? .05; h.E ||= 0; if (h.dx === undefined) { h.dx = -h.nx; h.dy = -(h.ny || 0); h.dz = -h.nz; } else { const l = 1/(Math.hypot(h.dx, h.dy, h.dz)||1); h.dx *= l; h.dy *= l; h.dz *= l; } return this.run(h);
  }
  run(h) {
    const g = this.g, { dx, dy, dz } = h, c = h.col, it = c?.item; if (h.ny > .6 || h.ny < -.75) return null; if (it) return this.item(h, it); if (c?.room && c.mat !== 'glass') return c.shell ? this.chip(h, h, 'plaster', null) : null;
    const o = this.spot.place(h.x, h.y, h.z, h.nx, h.nz), B = o.B; if (h.r >= WIDE) return o.f ? this.wide(o, h) : null;
    if (B) { const e = g.facades.E.get(B.id); if (e?.on && e.D) { const back = h.how === 'bullet' ? 3 : h.how === 'thing' ? .9 : .5, r = this.spot.ray(e, h.x-dx*back, h.y-dy*back, h.z-dz*back, dx, dy, dz, back+.4, this.broken); if (r) return this.part(h, e, r); const q = this.openAt(o); if (q) { const s = this.spot.ray(e, h.x, h.y, h.z, dx, dy, dz, 3.4, this.broken); return s ? this.part(h, e, s) : { mat:'glass', broke:false, open:true }; } } }
    if (c?.room) return null; if (!o.f || Math.abs(o.out) > .3) return this.chip(h, h, B ? B.house ? 'plaster' : 'concrete' : 'concrete', o.f ? o : null);
    const p = this.spot.pane(o); if (p) return this.glass(p, h); return this.chip(h, h, this.spot.matter(o), o);
  }
  /** a shop opening whose front is out at this place of a side */
  openAt(o) { const G = this.gateOf(o); return G && G.open && (G.hurt || G.room) ? G : null; }
  /** pillars of an arcade answer like walls; posts, trunks and other small things break in breakables.js */
  item(h, e) { if (!this.posts.has(e)) return null; return h.r >= WIDE ? this.pillar(e, h) : this.chip(h, h, 'column', null); }
  // ------------------------------------------------------------------------------------------ glass
  /** is there no glass any more at this point of a part? (asked by spot.ray) */
  broken = (key, lx, ly, lz) => { const S = this.panes.get(key); if (!S) return false; const b = S.p.part[2], a = S.sc, side = b[3]-b[0] < .06, u = side ? (lz-(b[2]+b[5])/2)*a[2] : (lx-(b[0]+b[3])/2)*a[0]; return this.gone(S.p, S, u, (ly-(b[1]+b[4])/2)*a[1]); }
  /** is there no glass left at a point (metres from the middle)? the same sums as in the shader */
  gone(p, S, x, y) { const how = GLASS[p.g].how, lv = S.lv; if (how === 1) return lv > .5; if (how === 2) return lv > .75 && Math.hypot(x-S.bx, y-S.by) < p.h*(.10+.9*(lv-.75)); return .31+1.5*Math.min(p.w-Math.abs(x), p.h-y, (y+p.h)*.55)/p.h > 1.6-lv*1.65; }
  /** a blow on a pane. S.lv = how far it is gone, S.e = share of the energy it can take that it got so far */
  glass(p, h) {
    const g = this.g, G = GLASS[p.g], S = this.panes.get(p.key) || { p, lv:0, e:0, m:0, bx:0, by:0, sc:null, t:g.time }, area = 4*p.w*p.h, old = S.lv, shot = h.how === 'bullet', soft = h.how === 'fist' || h.how === 'foot' || h.how === 'body', bx = clamp((h.x-p.x)*p.nz-(h.z-p.z)*p.nx, -p.w*.92, p.w*.92), by = clamp(h.y-p.y, -p.h*.92, p.h*.92);
    if (old && this.gone(p, S, bx, by)) return { mat:'glass', broke:false, open:true }; let lv = old; S.e += h.E/(soft ? G.soft : G.hard);
    if (G.how === 1) { if (shot || S.e >= 1) lv = 1; } else if (G.how === 2) { if (shot) lv = Math.min(.74, Math.max(old, .14)+.07); else if (S.e >= .2) lv = clamp(.18+.24*S.e, old, 1); } else if (shot) lv = old ? Math.min(.88, old+.24) : .17; else if (S.e >= 1) lv = clamp(.60+.10*S.e, old+.06, .90); else if (S.e >= G.crack) lv = Math.max(old, .10);
    if (lv-old < .012) { this.panes.set(p.key, S); return { mat:'glass', broke:false, open:false }; } if (!old) { S.bx = bx; S.by = by; S.seed = R()*90; S.t = g.time; } S.lv = lv; this.show(S); const gone = lv > .5, broke = gone && old <= .5, up = lv-old, F = g.particles, k = clamp(.35+area*.18), wide = h.how === 'car' || h.how === 'lorry';
    const sp = h.how === 'blast' ? 5 : shot ? 1.7 : wide ? 2.6 : 1.1, n = G.how === 1 ? broke ? Math.min(130, 14+22*area) : 5 : G.how === 0 ? broke ? 9+9*area : 3+14*up*area : 5+14*up; const X = broke ? p.x : p.x+p.nz*bx, Y = broke ? p.y : p.y+by, Z = broke ? p.z : p.z-p.nx*bx; this.bits.burst(G.how ? 'crumb' : 'glass', n, X, Y, Z, p.nx, p.ny, p.nz, broke ? p.w*1.9 : .16, broke ? p.h*1.8 : .16, sp, [.62,.70,.69], { vx:h.dx*(shot ? .2 : .6), vz:h.dz*(shot ? .2 : .6), up:.3 });
    F.emit('glass', X, Y, Z, broke ? 14 : 5, [p.nx*sp, .8, p.nz*sp], 1.4, { w:p.w, h:p.h, fall:p.h+.8 }); if (broke) g.sound.event(area > 1.5 ? 'glass.shatter' : 'glass.break', { x:p.x, y:p.y, z:p.z, k }); else if (!shot) g.sound.event('bullet.glass', { x:X, y:Y, z:Z, k:.5 });
    if (broke) { const f = this.bits.below(p.x+p.nx*.5, p.y, p.z+p.nz*.5); if (f < 40) g.after(Math.sqrt(2*f/9.81)*.9, () => this.spill(p.x+p.nx*.45, p.y-f, p.z+p.nz*.45, .45+.33*Math.sqrt(area), 0)); if (p.lamp && R() < .7) g.after(.1+R()*.5, () => { if (S.lv > .5) this.lamp(p.B, p.lamp, false); }); }
    if (broke || !old) { const u = p.what === 'shopfront' && p.B ? this.shopAt(p.B, p.x, p.z) : null; S.log = this.note({ what:p.what, mat:'glass', x:p.x, y:p.y, z:p.z, nx:p.nx, nz:p.nz, k:broke ? clamp(.38+area*.07) : .22, r:broke ? 26+area*3 : 12, value:Math.round(PRICE[p.g]*area*(broke ? 1 : .6)), B:p.B, shop:u, by:h.by, how:h.how, kind:broke ? 'pane' : 'crack', w:p.w, h:p.h, pane:S }, S.log); if (broke && u) this.alarm(u, p.x, p.y+1, p.z); }
    return { mat:'glass', broke:true, open:shot || gone };
  }
  /** draws what is left of a pane, takes the whole one of the kit out of its frame and opens the way */
  show(S) {
    const g = this.g, p = S.p, G = GLASS[p.g], gone = S.lv > .5, m = QU.relief && !p.part && p.d > .05 ? .07 : 0; if (p.part && !S.sc) { const e = g.facades.E.get(p.B.id), a = e?.D?.G[p.part[0]]?.a, o = p.part[1]*S9; S.sc = a ? [a[o+5], a[o+6], a[o+7]] : [1,1,1]; } this.panes.set(p.key, S);
    if (this.marks.ok(S.m)) this.marks.set(S.m, S.lv); else S.m = this.marks.add(MK.glass, { x:p.x, y:p.y, z:p.z, nx:p.nx, ny:p.ny, nz:p.nz, w:p.w+m, h:p.h+m, level:S.lv, p:[S.bx, S.by, p.air ? -1 : p.part ? 0 : p.d, G.how], seed:S.seed, B:p.part ? p.B : null, house:p.B, q:p.part ? p.back : m, col:[1,1,1], pin:true, own:S });
    if (gone && p.part) { this.unglaze(p); if (G.how !== 2 || S.lv > .8) this.way(p); }
  }
  /** takes the whole panes of a kit part out where they are broken */
  unglaze(p) { const [g, i, b] = p.part, B = p.B, L = B.gone?.get(g*4096+i); if (L === 1) return; const q = [b[0]-.03, b[1]-.03, b[2]-.05, b[3]+.03, b[4]+.03, b[5]+.05]; this.g.facades.hide(B, g, i, Array.isArray(L) ? [...L, ...q] : q); }
  /** the pane is whole again (repair, or its mark had to make room) */
  whole(S) { const p = S.p; S.lv = S.e = 0; S.m = 0; this.panes.delete(p.key); if (p.part) { const [g, i] = p.part; let q = []; for (const s of this.panes.values()) if (s.p.part && s.p.B === p.B && s.p.part[0] === g && s.p.part[1] === i && s.lv > .5) { const b = s.p.part[2]; q.push(b[0]-.03, b[1]-.03, b[2]-.05, b[3]+.03, b[4]+.03, b[5]+.05); } if (!this.front(p.B, g, i)?.hurt) this.g.facades.hide(p.B, g, i, q.length ? q : 0); } if (p.lamp) this.lamp(p.B, p.lamp, true); }
  front(B, g, i) { for (const G of this.gates.get(B.id) || EMPTY) { const a = this.g.facades.front(G); if (a && a[0] === g && a[1] === i) return G; } return null; }
  /** a low pane is gone and a real room stands behind it: its glass does not hold anybody any more, only the sill does */
  way(p) {
    const G = this.front(p.B, p.part[0], p.part[1]), Q = G?.room, P = this.g.phys; if (!Q?.up || !Q.cols || p.y-p.h > Q.y+1.1) return; const k = Q.p.holes.findIndex(q => q.G === G), a = Q.in ? this.local(Q, p.x, p.z) : null; if (k < 0 || !a) return;
    Q.m.hits.forEach((q, i) => { const c = Q.cols[i]; if (q.front !== k || q.mat !== 'glass' || !c?.isEnabled() || Math.abs(q.x-a) > q.hx+p.w*.5) return; c.setEnabled(false); const s = p.y-p.h-Q.y; if (s > .16) { const w = this.at(Q, q.x, q.z), b = P.box(w[0], Q.y+s/2, w[1], q.hx, s/2, q.hz, Q.yaw, { tag:'room' }); b.room = Q; b.mat = 'metal'; Q.cols.push(b); } });
  }
  local(Q, x, z) { return (x-Q.x)*Math.cos(Q.yaw)-(z-Q.z)*Math.sin(Q.yaw); }
  at(Q, u, v) { const c = Math.cos(Q.yaw), s = Math.sin(Q.yaw); return [Q.x+u*c+v*s, Q.z-u*s+v*c]; }
  /** a real room appears behind a front that is broken already, or goes */
  room(Q, up) { for (const { G } of Q.p.holes) if (G.hurt) { if (up) { this.unshell(G); this.unlock(G); this.ramp(G, (G.hurt.x0+G.hurt.x1)/2*(G.o.sx || 1), (G.hurt.x1-G.hurt.x0)/2*(G.o.sx || 1)); } else if (this.gates.has(G.B.id) && !G.hurt.shut2) { this.g.buildings.gate(G, true); this.shell(G); } } else if (up) for (const S of this.panes.values()) if (S.lv > .5 && S.p.part && S.p.B === Q.B) this.way(S.p); }
  /** glass, frame and door of a real room are out where the front is out; what stands beside the opening stays */
  unlock(G) {
    const Q = G.room, k = Q?.p.holes.findIndex(q => q.G === G), H = G.hurt, sx = G.o.sx || 1, P = this.g.phys; if (!Q?.cols || k < 0 || !H) return; const m = (H.x0+H.x1)/2*sx, w = (H.x1-H.x0)/2*sx, a = this.local(Q, G.x+G.nz*m, G.z-G.nx*m), l = a-w, r = a+w;
    Q.m.hits.forEach((q, i) => { const c = Q.cols[i]; if (q.front !== k || !c?.isEnabled() || q.x+q.hx < l+.02 || q.x-q.hx > r-.02) return; c.setEnabled(false); for (const [u, v] of [[q.x-q.hx, l], [r, q.x+q.hx]]) if (v-u > .06) { const o = this.at(Q, (u+v)/2, q.z), b = P.box(o[0], Q.y+q.y, o[1], (v-u)/2, q.hy, q.hz, Q.yaw, { tag:'room' }); b.room = Q; b.mat = q.mat; Q.cols.push(b); } });
    Q.doors.forEach((d, i) => { if (Math.abs(d.z) > .7 || d.lift || d.flap || d.b < l || d.a > r) return; d.out = d.lift = true; Q.bolts?.[i]?.setEnabled(false); });
  }
  /** 0 whole, 1 cracked, 2 gone */
  state(x, y, z) { let b = null, d = .5; for (const S of this.panes.values()) { const q = Math.hypot(S.p.x-x, S.p.y-y, S.p.z-z); if (S.lv && q < d+S.p.w*.4) { d = q; b = S; } } return !b ? 0 : b.lv > .5 ? 2 : 1; }
  /** light of one bay on or off: a single point of the layout texture. l = [side, number of the bay in it] */
  lamp(B, [f, i], on) { const b = this.g.buildings, t = b.lut, w = t.image.width, k = f.at0+i, d = f.cells.subarray(i*4, i*4+4); if (d[3] < 16 || !b.stands(B)) return; const gl = this.g.R.r.getContext(); sub(this.g.R.r, t, k%w, Math.floor(k/w), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, on ? new Uint8Array(d) : new Uint8Array([d[0], d[1], d[2], d[3]&15])); }
  /** crumbs (0) or rubble (1) on the ground */
  spill(x, y, z, r, kind, col) { const h = this.g.phys.castN(x, y+.6, z, 0, -1, 0, 2.5), n = h?.normal; if (!h || n.y < .8) return; this.floor = this.floor.filter(f => this.marks.ok(f.m)); for (const f of this.floor) if (f.kind === kind && Math.hypot(f.x-x, f.z-z) < r*.5) return; const m = this.marks.add(MK.spill, { x, y:y+.6-h.timeOfImpact, z, nx:n.x, ny:n.y, nz:n.z, w:r*1.25, h:r, roll:R()*6.28, level:.5+R()*.3, p:[kind,0,0,0], col:col || [.62,.70,.69] }); this.floor.push({ m, x, z, r, kind }); }
  // ------------------------------------------------------------------------------------------ small hard blows on something solid
  /** blows on the same spot add up. at = { x,y,z, nx,ny,nz } */
  chip(h, at, name, o) {
    const g = this.g, M = MAT[name] || MAT.plaster, F = g.particles, shot = h.how === 'bullet', j = h.E*(M[h.how] ?? .2), x = at.x, y = at.y, z = at.z, nx = at.nx, ny = at.ny || 0, nz = at.nz, soft = name === 'metal' || name === 'shutter'; if (h.thing && h.how === 'thing') this.stain(h, at, o);
    let c = null; for (const q of this.chips) if (q.M === M && Math.abs(q.x-x)+Math.abs(q.y-y)+Math.abs(q.z-z) < q.r*1.3+.05 && this.marks.ok(q.m)) { c = q; break; } const w = j+(c ? c.w : 0);
    if (M.dust && (shot || j > 3)) F.emit('dust', x+nx*.05, y, z+nz*.05, shot ? 4 : 2, [nx*1.1, .3, nz*1.1], .6, { c:M.dust, size:shot ? .42 : .3, life:.6 }); if (j < M.min*.6 && !c) return { mat:name, broke:false, open:false };
    let r = crater(M, w), kind = MK.wall, layer = pick(LAYER.flake), p = [9, 9, 999, 0], s = 1.6, col = this.spot.body(M, o), lv = .12, roll = R()*6.28;
    if (soft) { if (shot) { kind = MK.hole; r = clamp(.007+h.E*3e-6, .008, .016); layer = pick(LAYER.bullet); p = [9, 9, 999, 6]; s = 2.1; } else { kind = MK.dent; layer = LAYER.dent; r = clamp(.05+.012*Math.sqrt(w), .06, .42); p = [Math.min(.09, .0042*Math.sqrt(w)), h.how === 'thing' ? .8 : 0, 0, 0]; s = 1.35; roll = 0; } }
    else if (name === 'plastic') { kind = shot ? MK.hole : MK.crack; layer = shot ? pick(LAYER.bullet) : LAYER.star; r = shot ? .016 : clamp(.03+.007*Math.sqrt(w), .04, .16); lv = shot ? .12 : .8; s = shot ? 2 : 1.3; }
    else if (name === 'wood') { layer = LAYER.wood; s = 2; roll = rnd(-.15, .15); kind = MK.wall; if (shot) { kind = MK.hole; layer = pick(LAYER.bullet); r *= .55; } }
    else { const bare = r > M.skin*1.15; p = [bare ? clamp(.42-r*1.6, .14, .5) : 9, 9, 999, this.spot.core(name, o?.B)]; if (shot) { kind = MK.hole; layer = pick(LAYER.bullet); s = 1.9; lv = .1; } }
    const q = { x:x+nx*.001, y, z:z+nz*.001, nx, ny, nz, w:r*s, h:r*s, roll, level:lv, layer, p, col, house:o?.B }; if (c && r*s < c.r*1.08) { c.w = w; } else { if (c) { q.x = c.x; q.y = c.y; q.z = c.z; q.roll = c.roll; this.marks.fade(c.m, true); } const m = this.marks.add(kind, q); if (c) { c.m = m; c.w = w; c.r = r*s; } else { this.chips.push({ x:q.x, y, z:q.z, M, w, r:r*s, m, roll, B:o?.B || null }); if (this.chips.length > 24) this.chips.shift(); } }
    if (!soft || j > 60) this.bits.burst(M.bit, soft ? 2 : clamp(2+r*70, 2, 14), x, y, z, nx, ny, nz, r, r, shot ? 2.2 : 1.1, soft ? [.6,.6,.6] : col, { size:clamp(r*16, .35, 1.1) }); if (soft && (shot || j > 40)) F.emit('spark', x+nx*.03, y, z+nz*.03, shot ? 5 : 3, [nx*1.6, .6, nz*1.6], 1.6);
    if (j > M.min*4) this.note({ what:'wall', mat:name, x, y, z, nx, nz, k:clamp(.05+r*1.6, .06, .3), r:8, value:Math.round(40+r*r*9000), B:o?.B || null, by:h.by, how:h.how, kind:'chip', quiet:true }); return { mat:name, broke:true, open:false };
  }
  /** what was in the bottle or the cup */
  stain(h, at, o) { const t = String(h.thing), c = /wine/.test(t) ? [.16,.018,.022] : /beer|bottle/.test(t) ? [.36,.25,.10] : /cup|coffee|mug/.test(t) ? [.13,.07,.035] : /tomato/.test(t) ? [.42,.035,.015] : /egg/.test(t) ? [.75,.55,.12] : /can|juice|cola/.test(t) ? [.18,.09,.04] : /water/.test(t) ? [.16,.15,.14] : null; if (!c || h.E < 8) return; const s = rnd(.26, .38); this.marks.add(MK.stain, { x:at.x+at.nx*.002, y:at.y-.05, z:at.z+at.nz*.002, nx:at.nx, ny:at.ny || 0, nz:at.nz, w:s, h:s*1.15, col:c, level:1, layer:pick(LAYER.splash), p:[0,0,0,0], house:o?.B }); }
  /** a real part of the house was hit */
  part(h, e, r) {
    const g = this.g, B = e.B; if (r.clear) return r.j < 0 ? null : this.glass(this.spot.partPane(e, r.g, r.i, r.j), { ...h, x:r.x, y:r.y, z:r.z });
    if (r.l === 206 || r.l === 205) { this.bits.burst(pick(['splinter','plastic']), 5, r.x, r.y, r.z, r.nx, r.ny, r.nz, .1, .1, 1.4, pick(GOODS)); return { mat:'wood', broke:true, open:false }; }   // goods and shelves behind a broken pane
    const m = PART.find(q => q[0].test(r.name))?.[1] || (r.l > 199 ? 'metal' : B.stone ? 'stone' : 'plaster'), n = r.l < 32 && m !== 'wood' ? B.stone ? 'stone' : 'plaster' : m; if (n === 'leaf') { g.particles.emit('leaf', r.x, r.y, r.z, 7, [r.nx*.8, .4, r.nz*.8], 1, { w:.3, fall:3 }); return { mat:'wood', broke:true, open:true }; }
    if (n === 'cloth' || /^shop_/.test(r.name) && r.lz > .35 && r.ly > 1.95) { if (h.E*(h.how === 'bullet' ? 0 : 1) > PARTS.awning[0]) this.sag(B, r.g, r.i, h.E/PARTS.awning[1], r.lx > 0 ? 1 : -1, h.by); return { mat:'paper', broke:false, open:h.how === 'bullet' }; }
    if (Math.abs(r.ny) > .8) return { mat:n, broke:false, open:false }; return this.chip(h, r, n, { B, paint:0 });
  }
  // ------------------------------------------------------------------------------------------ parts that bend
  /** an awning gives way: k = 0..1 how far, s = the side that comes down */
  sag(B, g, i, k, s = 1, by) { const L = B.warp ||= new Map(), key = g*4096+i, w = L.get(key) || { a:0, s }; if (k < .05 || w.a >= 1) return; w.a = clamp(Math.max(w.a, .12)+k*.8); L.set(key, w); const e = this.g.facades.E.get(B.id), a = e?.D?.G[g].a, o = i*S9; if (!a) return; for (const M of [e.near, e.far]) if (M?.tab) this.press(M, e.D, g, i, w); const x = a[o+1], y = a[o+2]+2.6, z = a[o+3]; this.g.sound.event('impact.car.metal', { x, y, z, k:clamp(.2+k*.5) }); this.g.particles.emit('dust', x, y, z, 5, [0, -.2, 0], .7, { w:1.2, size:.5 }); this.note({ what:'awning', mat:'cloth', x, y, z, nx:Math.sin(a[o+4]), nz:Math.cos(a[o+4]), k:.12+.3*w.a, r:16, value:Math.round(PRICE.awning*w.a), B, shop:this.shopAt(B, x, z), by, kind:'part' }); }
  /** moves the corners of one part of the kit where they lie on the graphics card; whatever stands less than 12 cm in front of the wall or below 1.9 m of a shop front stays */
  press(M, D, g, i, w) {
    const G = D.G[g], T = M.tab, r = G.row+i*5; if (T[r] === 0xffffffff) return; const q = G.a, o = i*S9, id = q[o], F = this.g.facades, L = F.lv[id*2+M.lod], K = L.K || F.K, shop = F.names[id].startsWith('shop'), A = M.geo.attributes.position, fresh = A.array && A.array !== M.pa, P = fresh ? A.array : M.pa ||= new Float32Array(A.count*3), v0 = T[r+2], cy = Math.cos(q[o+4]), sy = Math.sin(q[o+4]), b = this.spot.bounds(id) || [-1.5,0,0,1.5,3,1], W = Math.max(.3, (b[3]-b[0])/2), top = shop ? 1.9 : b[1]-1; let Y = -9;
    for (let v = 0; v < L.v; v++) { const j = (L.v0+v)*3, y = K.p[j+1]*.001, z = K.p[j+2]*.001; if (z < .2 && y > top && y > Y) Y = y; } if (Y < 0) Y = b[4];
    for (let v = 0; v < L.v; v++) { const j = (L.v0+v)*3; let x = K.p[j]*.001, y = K.p[j+1]*.001, z = K.p[j+2]*.001; if (z > .12 && y > top) { const a = w.a*(.35+.95*clamp(.5+.5*w.s*x/W)), e = (z-.12), c = Math.cos(a), s = Math.sin(a), d = y-Y; y = Y+d*c-e*s; z = .12+e*c+d*s*.3; x += w.s*e*.10*w.a; } x *= q[o+5]; y *= q[o+6]; z *= q[o+7]; const n = (v0+v)*3; P[n] = x*cy+z*sy+q[o+1]; P[n+1] = y+q[o+2]; P[n+2] = z*cy-x*sy+q[o+3]; }
    if (!fresh) { A.array = P; A.addUpdateRange(v0*3, L.v*3); A.needsUpdate = true; }
  }
  /** facades.js made the mesh M of a house (again): what hung down hangs down, what was broken before it was last seen is broken */
  dress(D, M) { const B = D.B; this.after?.dress(B); if (B.warp) for (const [k, w] of B.warp) this.press(M, D, k >> 12, k & 4095, w); }
  // ------------------------------------------------------------------------------------------ broad blows: cars, lorries, a steel ball, pressure
  /** before every physics step for each fast car (breakables.js): remembers how fast it was and opens shop fronts it is about to go through, so that they do not stop it like a rock */
  sweep(c) {
    const v = c.v, H = c.hist ||= new Float32Array(32), i = c.hi = ((c.hi || 0)+2)&31; H[i] = v.vx; H[i+1] = v.vz; if (v.speed < 3.4) return; const b = this.g.buildings, L = b.gc?.get(Math.floor(v.x/64)*4096+Math.floor(v.z/64)); if (L) this.ram(c, L.l); const x = v.x+v.vx*.2, z = v.z+v.vz*.2, k = Math.floor(x/64)*4096+Math.floor(z/64), M = b.gc?.get(k); if (M && M !== L) this.ram(c, M.l);
  }
  ram(c, L) {
    const v = c.v, m = v.model; for (const G of L) { const dx = v.x-G.x, dz = v.z-G.z, R1 = G.w/2+5; if (dx*dx+dz*dz > R1*R1) continue; if (G.open && !G.room) continue; const vn = -(v.vx*G.nx+v.vz*G.nz); if (vn < 3.2) continue; const d = dx*G.nx+dz*G.nz, a = Math.abs(v.fx*G.nx+v.fz*G.nz), s = Math.abs(v.rx*G.nx+v.rz*G.nz), u = dx*G.nz-dz*G.nx, gap = d-(a*m.len/2+s*m.wid/2), hw = (a*m.wid+s*m.len)/2; if (gap > vn*.018+.05 || gap < -m.len || Math.abs(u) > G.w/2+hw*.5 || Math.abs(v.y-G.y) > 1.6) continue; if (G.hurt && u > G.hurt.x0 && u < G.hurt.x1) continue;
      const E = .5*v.mass*vn*vn, need = this.need(G); if (E < need) continue; const v2 = Math.sqrt(vn*vn-need*.9/v.mass), J = v.mass*(vn-v2); v.body.applyImpulse({ x:G.nx*J, y:0, z:G.nz*J }, true); (this.g.cars.ev ||= []).push({ c, dv:Math.max(1.2, vn-v2), x:v.x, y:v.y+.5, z:v.z, px:v.x-G.nx*m.len*.5, py:v.y+.6, pz:v.z-G.nz*m.len*.5, l:[0, .55, (v.fx*G.nx+v.fz*G.nz < 0 ? 1 : -1)*m.len/2] }); this.burst(G, u, hw, { E, how:v.mass > 3500 ? 'lorry' : 'car', vx:v.vx*.35, vz:v.vz*.35, by:c === this.g.player.car ? 'player' : c }); }
  }
  /** joules that go through this front */
  need(G) { const n = G.o.name; return PARTS[/shutter|garage/.test(n) ? 'shutter' : FRONT[n]?.wood || n === 'shop_wood' ? 'wood' : 'front'][1]; }
  /** which piece of a front comes out when something of half width hw goes in at u: whole openings, metres of the module */
  span(G, u, hw) { const F = FRONT[G.o.name], W = G.w/2; if (!F?.place) return [-W, W]; const q = front(G.o.name), a = u/G.o.sx-hw, b = u/G.o.sx+hw; let x0 = Math.max(-W, a), x1 = Math.min(W, b); for (const o of q.open) if (o.x1 > a+.12 && o.x0 < b-.12) { x0 = Math.min(x0, o.x0-.01); x1 = Math.max(x1, o.x1+.01); } for (const w of F.walls) if (w[2] > a && w[0] < b && w[2]-w[0] < .9) { x0 = Math.min(x0, w[0]-.01); x1 = Math.max(x1, w[2]+.01); } return [Math.max(-W-.03, x0), Math.min(W+.03, x1)]; }
  /** something goes through a shop front at u metres from its middle (seen from the street to the right). h = { E, how, by, vx, vz }; quiet: only put back what was broken before */
  burst(G, u, hw, h = {}, quiet) {
    const g = this.g, B = G.B, name = G.o.name, shut = /shutter|garage/.test(name), F = FRONT[name], place = F?.place, H = G.hurt, y = G.y+G.h/2, sx = G.o.sx || 1; let [x0, x1] = this.span(G, u, hw); if (H) { x0 = Math.min(x0, H.x0); x1 = Math.max(x1, H.x1); }
    const rec = G.hurt = H || { G, B, f:G.f.k, c:G.o.c, name, day:0 }; rec.x0 = x0; rec.x1 = x1; rec.shut = shut; const mid = (x0+x1)/2*sx, wid = (x1-x0)*sx, X = G.x+G.nz*mid, Z = G.z-G.nx*mid; if (!quiet) this.panesOut(G, x0, x1, h); g.buildings.gate(G, true); this.strip(G); if (G.room?.cols) { this.unlock(G); if (!G.solid) this.ramp(G, mid, wid/2); } else this.shell(G); if (quiet) return rec;
    const vx = h.vx || 0, vz = h.vz || 0, b = this.bits, P = g.particles, metal = shut ? [.62,.63,.64] : [.42,.43,.44]; b.burst('metal', 9, X, y, Z, G.nx, 0, G.nz, wid*.9, G.h*.8, 2.4, metal, { size:1.9, vx, vz, real:true }); if (!shut || G.o.name.startsWith('shop')) { b.burst('splinter', 10, X, G.y+.7, Z, G.nx, 0, G.nz, wid*.8, 1, 2.6, [.55,.40,.25], { size:1.5, vx, vz }); b.burst('plastic', 8, X, G.y+.8, Z, G.nx, 0, G.nz, wid*.7, 1.2, 2.4, pick([[.7,.12,.08],[.12,.3,.55],[.85,.8,.7]]), { size:1.4, vx, vz }); }
    b.burst('plaster', 14, X, G.y+.5, Z, G.nx, 0, G.nz, wid*1.1, 1, 2, MAT.plaster.col, { size:1.6 }); P.emit('dust', X+G.nx*.4, G.y+.7, Z+G.nz*.4, 16, [G.nx*1.5, .7, G.nz*1.5], 1.5, { w:wid*.8, h:1, size:1.1, c:MAT.plaster.dust }); P.emit('paper', X, y, Z, 14, [G.nx*2, 1.5, G.nz*2], 2.4, { w:1.6, fall:y-G.y }); this.jambs(G); this.hang(G, X, Z, h);
    g.sound.event(shut ? 'impact.car.metal' : 'glass.shatter', { x:X, y:G.y+1, z:Z, k:1 }); const s = this.shopAt(B, X, Z); this.alarm(s, X, G.y+2, Z); rec.log = this.note({ what:shut && !s ? 'garage' : 'shopfront', mat:shut ? 'metal' : 'glass', x:X, y:G.y+1.2, z:Z, nx:G.nx, nz:G.nz, k:1, r:60, value:PRICE.front, B, shop:s, by:h.by ?? null, kind:'front', w:wid/2, h:G.h/2, gate:G }, rec.log); return rec;
  }
  /** glass and doors of the front fly before the frame goes */
  panesOut(G, x0, x1, h) { const g = this.g, at = g.facades.front(G); if (!at || /shutter|garage/.test(G.o.name)) return; const e = g.facades.E.get(G.B.id), a = e.D.G[at[0]].a, o = at[1]*S9; this.spot.glassOf(a[o]).forEach((b, j) => { if (b[3] < x0-.05 || b[0] > x1+.05) return; this.glass(this.spot.partPane(e, at[0], at[1], j), { x:G.x+G.nz*(x0+x1)/2, y:G.y+.8, z:G.z-G.nx*(x0+x1)/2, dx:-G.nx, dy:0, dz:-G.nz, E:2e4, how:h.how || 'car', by:h.by }); }); }
  /** takes frame, doors and goods in the way out of the picture; walls and lid of the painted room stay */
  strip(G) {
    const F = this.g.facades, at = F.front(G), H = G.hurt; if (!at || !H) return; const q = FRONT[G.o.name], shut = H.shut, x0 = H.x0-.02, x1 = H.x1+.02, top = (q?.H || 2.62)+.02, zb = (q?.z ?? -.128)-.04, W = G.w/2/(G.o.sx || 1); const box = [x0,-.03,zb, x1,top,q?.place ? .16 : .12]; if (!shut) box.push(Math.max(x0, -W+.05),.02,-2.1, Math.min(x1, W-.05),2.4,zb+.03);
    for (const [k, S] of this.panes) { const p = S.p; if (p.B !== G.B || p.part?.[0] !== at[0] || p.part[1] !== at[1]) continue; const b = p.part[2], m = (b[0]+b[3])/2; if (m > x0 && m < x1) { this.marks.fade(S.m, true); this.panes.delete(k); } else if (S.lv > .5) box.push(b[0]-.03, b[1]-.03, b[2]-.05, b[3]+.03, b[4]+.03, b[5]+.05); } F.hide(G.B, at[0], at[1], box);
  }
  /** plaster is off beside the opening */
  jambs(G) { const H = G.hurt; H.m ||= []; if (H.m.length) return; const B = G.B; for (const s of [-1, 1]) { if (s < 0 ? H.x0 > -G.w/2+.3 : H.x1 < G.w/2-.3) continue; const t = s < 0 ? G.o.a-.12 : G.o.b+.12, p = on(G.f, clamp(t, .1, G.f.L-.1)); H.m.push(this.marks.add(MK.wall, { x:p[0], y:G.y+rnd(.4, .9), z:p[1], nx:p[2], nz:p[3], w:rnd(.22, .36), h:rnd(.4, .6), roll:rnd(-.3, .3), level:.1, layer:pick(LAYER.flake), p:[.2, 9, 999, this.spot.core('plaster', B)], col:this.spot.body(MAT.plaster, { B, paint:0 }), house:B })); } }
  /** awning above it comes down on the side of the blow */
  hang(G, x, z, h) { const F = this.g.facades, e = F.E.get(G.B.id); if (!e?.D) return; const G0 = e.D.G; for (let g = 0; g < G0.length; g++) { const q = G0[g], a = q.a; if (q.f?.k !== G.f.k) continue; for (let i = 0; i < q.n; i++) { const o = i*S9, n = F.names[a[o]]; if (n.startsWith('awning') ? Math.abs((a[o+1]-x)*G.nz-(a[o+3]-z)*G.nx) < G.w/2+.3 && a[o+2] < G.y+4 : F.front(G)?.[0] === g && F.front(G)[1] === i && FRONT[G.o.name]?.place) this.sag(G.B, g, i, rnd(.5, 1), ((x-a[o+1])*G.nz-(z-a[o+3])*G.nx) > 0 ? 1 : -1, h?.by); } } }
  /** floor, back and sides of the opening behind a front that is out, and what still stands beside it */
  shell(G) {
    const P = this.g.phys, H = G.hurt, yaw = Math.atan2(G.nx, G.nz), sx = G.o.sx || 1, d = H.shut ? 1.3 : 2.5, a = H.x0*sx, b = H.x1*sx, m = (a+b)/2, w = (b-a)/2; this.unshell(G); const C = G.solid = [], at = (o, u, y, hx, hy, hz) => { const c = P.box(G.x-G.nx*o+G.nz*u, G.y+y, G.z-G.nz*o-G.nx*u, hx, hy, hz, yaw, { friction:.7 }); c.tag = 'building'; c.gate = G; C.push(c); };
    at(d/2, m, -.09, w+.1, .11, d/2); this.ramp(G, m, w); at(d+.1, m, 1.4, w+.1, 1.4, .1); for (const s of [-1, 1]) at(d/2, m+s*(w+.08), 1.4, .08, 1.4, d/2); const W = G.w/2; if (a > -W+.2) at(.06, (a-W)/2, 1.3, (a+W)/2, 1.3, .06); if (b < W-.2) at(.06, (b+W)/2, 1.3, (W-b)/2, 1.3, .06);
  }
  /** what fell out of it lies on the step, so that wheels and feet come over it */
  ramp(G, m, w) { const P = this.g.phys, L = Math.min(1.5, .5+4*Math.max(0, G.y-this.g.city.T(G.x+G.nx*.8, G.z+G.nz*.8))), V = []; for (const s of [-1, 1]) for (const [o, dy] of [[L, 0], [.02, .02], [-.35, .02]]) { const u = m+s*w, x = G.x+G.nx*o+G.nz*u, z = G.z+G.nz*o-G.nx*u; V.push(x, o === L ? (P.floor(x, z, G.y+.3, 1.6) ?? G.y-.2)-.02 : G.y+dy, z); } if (G.y-V[1] < .03 && G.y-V[10] < .03) return; const c = P.mesh(Float32Array.from(V), Uint32Array.from([0,3,1, 1,3,4, 1,4,2, 2,4,5]), { tag:'building', friction:.6 }); c.gate = G; (G.solid ||= []).push(c); }
  unshell(G) { for (const c of G.solid || []) this.g.phys.w.removeCollider(c, false); G.solid = null; }
  /** a front is whole again: glass, frame, door, collider */
  mend(G) { const H = G.hurt, F = this.g.facades, at = F.front(G); if (!H) return; G.hurt = null; for (const m of H.m || []) this.marks.fade(m); this.unshell(G); if (!G.room) this.g.buildings.gate(G, false); for (const [k, S] of this.panes) if (S.p.B === G.B && at && S.p.part?.[0] === at[0] && S.p.part[1] === at[1]) { this.marks.fade(S.m, true); this.panes.delete(k); } if (at) F.hide(G.B, at[0], at[1], 0); if (at && G.B.warp?.delete(at[0]*4096+at[1])) this.redo(G.B); }
  /** a house is made anew from its plan (something that was bent is straight again) */
  redo(B) { const F = this.g.facades, e = F.E.get(B.id); if (!e) return; for (const M of [e.near, e.far]) F.drop(M); e.near = e.far = null; F.last = null; }
  /** contact of a vehicle with a wall or a pillar */
  crash(c, e) {
    const g = this.g, v = c.v, col = e.o, post = col?.item && this.posts.has(col.item) ? col.item : null; if (!v || col?.tag !== 'building' && !post || e.dv < .5 || col.gate) return; const dx = e.px-v.x, dz = e.pz-v.z, l = Math.hypot(dx, dz)||1, by = c === g.player.car ? 'player' : c, y = clamp(e.py, v.y+.1, v.y+1.6); let nx = -dx/l, nz = -dz/l;
    if (post) [nx, nz] = this.side(post, e.px, e.pz, v.x, v.z); else { const o = this.spot.place(e.px, y, e.pz, nx, nz); if (!o.f) return; const n = on(o.f, o.t); nx = n[2]; nz = n[3]; }
    let vn = 0; const H = c.hist; if (H) for (let i = 0; i < 32; i += 2) vn = Math.max(vn, -(H[i]*nx+H[i+1]*nz)); const now = -(v.vx*nx+v.vz*nz), dv = Math.max(e.dv*.8, vn-Math.max(0, now)), vt = Math.abs(v.vx*nz-v.vz*nx); if (dv < 1.1 && vt < 3) return; const m = v.model, a = Math.abs(v.fx*nx+v.fz*nz), wide = clamp(m.wid*a+m.len*.55*Math.sqrt(Math.max(0, 1-a*a)), .8, 2.6);
    this.hit(e.px, y, e.pz, nx, 0, nz, { E:.5*v.mass*dv*dv, r:wide/2, how:v.mass > 3500 ? 'lorry' : 'car', by, c, dv, vt, base:v.y, col, paint:c.c1 });
  }
  /** a broad blow on a wall. h.E joules, h.r half its width; with a car also h.dv m/s, h.vt = speed along the wall, h.base = height of the ground under it */
  wide(o, h) {
    const { B, f } = o, n = on(f, o.t), nx = n[2], nz = n[3], K = HOW[h.how] || HOW.car, lorry = h.how === 'lorry', car = h.how === 'car' || lorry, wide = clamp(h.r*2, .5, 3.2), high = car ? lorry ? .9 : NOSE : wide, base = car ? (h.base ?? h.y-.5)-B.y0 : o.y-high/2-.1, dv = h.dv ?? Math.sqrt(2*h.E/(lorry ? 7600 : 1400)), q = h.E*(h.share ?? K[1])/(wide*high), G = car || o.y < 3 ? this.gateOf(o) || this.gateOf(Object.assign({}, o, { y:.5 })) : null;
    if (G && (!G.open || G.room && !this.through(G, h))) { const u = (h.x-G.x)*G.nz-(h.z-G.z)*G.nx; if (h.E*(car ? 1 : 2) >= this.need(G) && h.how !== 'blast') { this.burst(G, u, h.r, h); return { mat:'glass', broke:true, open:true }; } this.dentFront(G, dv, h.E, h); return { mat:'glass', broke:dv > 2, open:false }; } if (G) return null;
    // windows that reach down to the bonnet
    let lim = 1.5; if (o.tile >= 0 && car) for (let t = o.t-wide/2; t <= o.t+wide/2+.01; t += wide/4) { const s = Object.assign({}, o, { t:clamp(t, .02, f.L-.02), y:Math.max(.05, base+.5) }); this.spot.bay(s); if (s.k) continue; const L = this.spot.rects(s); for (let j = 0; j < L.length; j++) { const r = L[j], y0 = r[1]*s.vs-base; if (r[3]-r[1] < .1 || (s.u < r[0] || s.u > r[2])) continue; if (y0 < 1.15 && dv > 2 || y0 < 2 && dv > 7) this.glass(this.spot.paneOf(s, r, j), { ...h, y:B.y0+s.y1+(r[1]*.7+r[3]*.3)*s.vs, dx:-nx, dy:0, dz:-nz, E:Math.min(h.E*.06, 900) }); lim = Math.min(lim, Math.max(.35, y0-.04)); } }
    const s = this.tear(o, { ...h, dv, q, wide, high, lim, base, vt:h.vt || 0, lorry }); return s ? { mat:s.name, broke:s.st > 1, open:s.st > 4, st:s.st } : { mat:'plaster', broke:false, open:false };
  }
  through(G, h) { const H = G.hurt, u = ((h.x-G.x)*G.nz-(h.z-G.z)*G.nx)/(G.o.sx || 1); return H && u > H.x0 && u < H.x1; }
  /** a front that held: cracked panes, dents in the shutter */
  dentFront(G, dv, E, h) {
    const g = this.g, at = g.facades.front(G), k = (h.x-G.x)*G.nx+(h.z-G.z)*G.nz, x = h.x-G.nx*k, z = h.z-G.nz*k, y = h.base === undefined ? h.y : h.base+.55; if (!at || dv < 1.2) return; const e = g.facades.E.get(G.B.id);
    if (/shutter|garage/.test(G.o.name)) { const o = { B:G.B, paint:0 }; this.chip({ x, y, z, E:Math.min(E*.05, 2400), how:'thing', by:h.by }, { x:x-G.nx*.03, y, z:z-G.nz*.03, nx:G.nx, ny:0, nz:G.nz }, 'shutter', o); if (E > PARTS.shutter[0]) this.note({ what:'shutter', mat:'metal', x:G.x, y:G.y+1, z:G.z, nx:G.nx, nz:G.nz, k:.4, r:24, value:PRICE.shutter, B:G.B, shop:this.shopAt(G.B, G.x, G.z), by:h.by, kind:'dent' }); return; }
    this.spot.glassOf(e.D.G[at[0]].a[at[1]*S9]).forEach((b, j) => { const p = this.spot.partPane(e, at[0], at[1], j), u = Math.abs((p.x-x)*G.nz-(p.z-z)*G.nx); if (u < p.w+h.r*.9 && p.y-p.h < y+.6) this.glass(p, { ...h, x, y:y+.15, z, dx:-G.nx, dy:0, dz:-G.nz, E:Math.min(1200, E*.05) }); });
  }
  /** plaster off, core bare, blocks out. Returns { name, st }, null when nothing is to be seen */
  tear(o, h) {
    const { B, f } = o, { q, wide, lim, base, vt, dv } = h, spot = this.spot; let name; if (o.tile < 0 || o.v > 3) name = spot.matter(o); else { const y = o.y; o.y = Math.max(.02, base+.3); spot.bay(o); name = spot.pane(o) ? FINISH[B.fin] || 'plaster' : spot.matter(o); o.y = y; spot.bay(o); }
    const M = MAT[name] || MAT.plaster, st = stage(M, q); if (!st) return null; const t = o.t, p = on(f, t), nx = p[2], nz = p[3], col = spot.body(M, o), hw = clamp(wide/2, .3, 1.25), hh = Math.min(h.lorry ? 1 : .72, lim*.56), y = B.y0+base+Math.min(h.lorry ? .95 : .60, lim*.5), F = this.g.particles, soft = name === 'metal' || name === 'shutter';
    // it scrapes along: paint of the car on the wall
    if (h.c && (vt > 1.5 || st < 3)) { const L = clamp(vt*.12+hw*.8, .5, 2.2), c = h.c, last = c.scr; if (!last || dist2(last[0], last[1], p[0], p[1]) > .5 || this.g.time-last[2] > 2) { c.scr = [p[0], p[1], this.g.time]; this.marks.add(MK.scrape, { x:p[0], y:y-.05, z:p[1], nx, ny:0, nz, w:L, h:.17, col:h.paint || [.5,.5,.5], level:clamp(.45+st*.12), layer:LAYER.scrape, p:[...col, 0], house:B }); } }
    const dust = M.dust; let T = this.tears.find(T => T.B === B && T.f === f.k && Math.abs(T.t-t) < .9 && Math.abs(T.y-y) < 1.4); if (T && T.st >= st) { if (dv > 2) { this.bits.burst(M.bit, 5, p[0], y, p[1], nx, 0, nz, hw, .5, 1.4, col); if (dust) F.emit('dust', p[0]+nx*.2, y, p[1]+nz*.2, 5, [nx, .4, nz], .9, { c:dust, size:.6, w:.8 }); } return { name, st:1 }; }
    if (T) for (const m of T.m) this.marks.fade(m, true); else if (st > 1) { this.tears.push(T = { B, f:f.k, m:[] }); if (this.tears.length > 60) this.tears.shift(); } if (!T) return { name, st }; Object.assign(T, { t, y, st, name, hw, hh, lim, seed:Math.floor(R()*1e6), col, core:spot.core(name, B), day:0, state:0 }); this.scar(T, f);
    if (soft) { this.bits.burst('metal', 3+st, p[0], y, p[1], nx, 0, nz, hw, .4, 1.6, [.5,.5,.5]); F.emit('spark', p[0]+nx*.05, y, p[1]+nz*.05, 6+st*3, [nx*2, 1, nz*2], 2.4); }
    else { const n = [0, 3, 13, 24, 34, 40][st]; this.bits.burst(M.bit, n, p[0], y, p[1], nx, 0, nz, hw*1.7, hh*1.6, 1.2+st*.4, col, { size:1+st*.22 }); if (st > 2) this.bits.burst('brick', st > 3 ? 9 : 2, p[0], y, p[1], nx, 0, nz, hw*1.2, hh, 1.3, CORE[T.core].c, { size:st > 3 ? 1 : .6, real:true }); F.emit('dust', p[0]+nx*.35, y, p[1]+nz*.35, 3+st*6, [nx*1.4, .5, nz*1.4], .8+st*.25, { c:dust, size:.6+st*.16, w:hw*1.4, h:.8, life:1+st*.25, o:1.1 }); if (name === 'stone' && st > 2) for (const q of T.plate || []) this.bits.one('stone', q[0]+nx*.08, q[1], q[2]+nz*.08, nx*rnd(.4, 1.6), rnd(-.2, .6), nz*rnd(.4, 1.6), q[3]*rnd(.5, 1), q[4]*rnd(.6, 1), .03, [.78,.72,.61], this.bits.below(q[0]+nx*.4, q[1], q[2]+nz*.4), true); if (h.c) this.g.after(.45, () => this.spill(p[0]+nx*.55, B.y0+base+.1, p[1]+nz*.55, .35+st*.22, 1, col)); }
    T.log = this.note({ what:'wall', mat:name, x:p[0], y, z:p[1], nx, nz, k:[0,.1,.3,.55,.8,1][st], r:10+st*12, value:Math.round(PRICE[name]*hw*hh*4*[0,.3,1,2.2,5,9][st]+st*90), B, shop:this.shopAt(B, p[0], p[1]), by:h.by, kind:'tear', st, w:hw, h:hh, tear:T }, T.log); return { name, st, T };
  }
  /** the marks of a torn wall, always the same for the same numbers (they come back with the quarter) */
  scar(T, f) {
    const { B, st, t, y, hw, hh, lim, name, core, col } = T, p = on(f, t), nx = p[2], nz = p[3], soft = name === 'metal' || name === 'shutter'; let n = 0; const r = (a, b) => a+(b-a)*hash(T.seed, ++n), one = a => a[Math.floor(hash(T.seed, ++n)*a.length)]; T.m = []; T.plate = null;
    const put = (kind, u, h, w, k, rest) => { const s = on(f, clamp(t+u, 0, f.L)); T.m.push(this.marks.add(kind, { x:s[0], y:y+h, z:s[1], nx:s[2], ny:0, nz:s[3], w, h:k, col, house:B, seed:r(0, 90), ...rest })); }; if (soft) { if (st > 1) put(MK.dent, 0, 0, hw*1.2, Math.min(.8, hh*1.3), { layer:LAYER.dent, p:[.03+.02*st, 1, 0, 0] }); return; }
    const cb = f.cols ? Math.round(t/f.W)*f.W : 1e4, cx = Math.abs(cb-t) < hw*1.1 ? on(f, cb) : null, colX = cx ? cx[0]*nz-cx[1]*nx : 999;
    if (st === 2) for (let i = 0; i < 3; i++) put(MK.wall, r(-hw, hw)*.8, r(-.2, .2), r(.26, .46), Math.min(lim*.5, r(.24, .4)), { roll:r(-.5, .5), level:.1, layer:LAYER.flake[i], p:[name === 'plaster' ? .42 : 9, 9, colX, core] });
    if (st > 2) { if (name === 'stone') this.plates(T, f); put(MK.wall, 0, 0, hw*1.12, hh, { level:.05, layer:one(LAYER.breach), p:[st > 3 ? .09 : .17, st > 3 ? .40 : 9, colX, core], pin:true }); for (let i = 0; i < 2; i++) put(MK.wall, (i ? 1 : -1)*hw*r(.8, 1.15), r(-.1, .4)*lim, r(.18, .30), r(.18, .28), { roll:r(0, 6), level:.12, layer:LAYER.flake[i+1], p:[.4, 9, 999, core] }); }
    if (st > 1) for (let i = 0; i < st-1; i++) { const s = r(.5, .85)+st*.08; put(MK.crack, (i%2 ? 1 : -1)*hw*r(.35, .9), hh*.6+s*.55, s, s, { roll:Math.PI/2+r(-.45, .45)+(i%2 ? -.25 : .25), level:.35+st*.13, layer:LAYER.long }); }
  }
  /** stone plates come off their mortar along the joints of the facade shader */
  plates(T, f) {
    const { B, st, hw, col, t } = T, y = T.y-B.y0, p = on(f, t), nx = p[2], nz = p[3], big = B.seed%2 === 0, sx = big ? .8 : .6, sy = big ? .4 : .3, half = B.seed%3 !== 0, X0 = p[0]*nz-p[1]*nx; let n = 0; T.plate = []; for (let j = Math.floor((y-.5)/sy); j <= Math.floor((y+.55+st*.12)/sy); j++) { if (j < 0) continue; const off = half ? .5*(((j%2)+2)%2) : 0; for (let i = Math.floor((X0-hw)/sx+off); i <= Math.floor((X0+hw)/sx+off); i++) { const cx = (i-off+.5)*sx, d = Math.hypot((cx-X0)/hw, ((j+.5)*sy-y)/.7); if (d > .62+hash(T.seed, i*31+j)*.5 || n > 8) continue; n++; const u = cx-X0, x = p[0]+nz*u, z = p[1]-nx*u, Y = B.y0+(j+.5)*sy; T.m.push(this.marks.add(MK.plate, { x, y:Y, z, nx, ny:0, nz, w:sx/2, h:sy/2, level:0, p:[.02, 9, 999, 5], col, house:B })); T.plate.push([x, Y, z, sx, sy]); } }
  }
  // ------------------------------------------------------------------------------------------ pillars of an arcade
  /** outward direction of the side of a box collider that looks to (vx, vz) */
  side(e, x, z, vx, vz) { const c = Math.cos(e.yaw), s = Math.sin(e.yaw), dx = vx-e.a[0], dz = vz-e.a[2], u = dx*c-dz*s, w = dx*s+dz*c; return Math.abs(u)/e.a[3] > Math.abs(w)/e.a[5] ? [Math.sign(u)*c, -Math.sign(u)*s] : [Math.sign(w)*s, Math.sign(w)*c]; }
  /** h = blow like in wide(): chips off its edge, bare bars, at last it gives way (fx/breach.js decides what comes down then) */
  pillar(e, h) {
    const g = this.g, [nx, nz] = this.side(e, h.x, h.z, h.x+h.nx*2, h.z+h.nz*2), c = Math.cos(e.yaw), s = Math.sin(e.yaw), flat = Math.abs(nx*c-nz*s) > .7, half = flat ? e.a[5] : e.a[3], deep = flat ? e.a[3] : e.a[5], K = HOW[h.how] || HOW.car, high = h.how === 'lorry' ? .9 : NOSE, M = MAT.column, q = h.E*(h.share ?? K[1])/(Math.min(2*h.r, 2*half)*high), st = stage(M, q), x = e.a[0]+nx*deep, z = e.a[2]+nz*deep, y = h.base === undefined ? h.y : h.base+(h.how === 'lorry' ? .8 : .52); if (!st) return { mat:'column', broke:false, open:false };
    let T = this.tears.find(T => T.post === e); if (T && T.st >= st) { this.bits.burst('concrete', 4, x, y, z, nx, 0, nz, half, .4, 1.3, M.col); return { mat:'column', broke:false, open:false }; } if (T) for (const m of T.m) this.marks.fade(m, true); else this.tears.push(T = { post:e, B:this.under(e), m:[] }); Object.assign(T, { st, y, nx, nz, name:'column', seed:Math.floor(R()*1e6), day:0, state:0 }); this.chipPost(T);
    this.bits.burst('concrete', [0,3,10,20,30,30][st], x, y, z, nx, 0, nz, half*1.6, .8, 1.2+st*.4, M.col, { size:1+st*.25 }); if (st > 2) this.bits.burst('concrete', 3, x, y, z, nx, 0, nz, half, .5, 1.4, M.col, { size:2.6, real:true }); g.particles.emit('dust', x+nx*.3, y, z+nz*.3, 3+st*5, [nx*1.3, .5, nz*1.3], .8+st*.2, { c:M.dust, size:.6+st*.14, w:.6, h:.8, life:1+st*.2 }); if (st > 1) g.after(.4, () => this.spill(x+nx*.5, y-.4, z+nz*.5, .3+st*.14, 1, M.col));
    if (st > 1) T.log = this.note({ what:'pillar', mat:'concrete', x, y, z, nx, nz, k:[0,.1,.25,.45,.75,1][st], r:10+st*12, value:Math.round(PRICE.column*[0,.05,.2,.8,2.4,6][st]), B:T.B, shop:null, by:h.by, kind:'pillar', st, w:half, h:.5, tear:T }, T.log); if (st > 4) g.emit('pillar', e, T); return { mat:'column', broke:st > 1, open:false, st };
  }
  under(e) { const b = this.g.buildings, [x, , z] = e.a; for (const r of [0, .8, 1.6]) for (let i = 0; i < 8; i++) { const B = b.at(x+Math.cos(i*.785)*r, z+Math.sin(i*.785)*r); if (B?.arc) return B; } return b.at(x, z) || null; }
  /** marks on the pillar: the edge is off first, then the bars show */
  chipPost(T) {
    const { post:e, st, y, nx, nz } = T; let n = 0; const r = (a, b) => a+(b-a)*hash(T.seed, ++n), M = MAT.column, c = Math.cos(e.yaw), s = Math.sin(e.yaw), flat = Math.abs(nx*c-nz*s) > .7, half = flat ? e.a[5] : e.a[3], deep = flat ? e.a[3] : e.a[5], round = e.kind === 'cyl', X = e.a[0]+nx*(deep+.004), Z = e.a[2]+nz*(deep+.004), axis = X*nz-Z*nx, low = e.a[1]-e.a[4]; T.m = [];
    const put = (kind, u, h, w, k, rest) => { const v = Math.max(low+k*.8, y+h); T.m.push(this.marks.add(kind, { x:X+nz*u, y:v, z:Z-nx*u, nx, ny:0, nz, w, h:k, col:M.col, house:T.B, seed:r(0, 90), ...rest })); };
    if (st === 1) put(MK.wall, (r(0, 1) < .5 ? -1 : 1)*half*.7, r(-.1, .2), .10, .14, { level:.14, layer:LAYER.flake[1], p:[9, 9, 999, 2], roll:r(0, 6) }); if (st > 1) { const w = Math.min(half*1.05, .16+st*.05), h = .16+st*.11; put(MK.wall, half-w*.86, 0, w, h, { level:.08, layer:LAYER.breach[0], p:[st > 2 ? .10 : .3, 9, axis, 2], pin:true }); if (st > 2) put(MK.wall, -half+w*.86, r(-.1, .15), w, h*r(.8, 1), { level:.08, layer:LAYER.breach[1], p:[.12, 9, axis, 2], pin:true }); for (let i = 0; i < st-1; i++) put(MK.crack, r(-.5, .5)*half, h+r(.05, .3), Math.min(half*.95, .3), r(.3, .5), { roll:Math.PI/2+r(-.3, .3), level:.4+st*.1, layer:LAYER.long }); } if (round) for (const m of T.m) this.marks.set(m, .2);
  }
  // ------------------------------------------------------------------------------------------ pressure
  /** a pressure wave of E joules at a point: panes and fronts around it break, nearest first; walls close by take what is left (breach.js opens them when it is enough) */
  blast(x, y, z, r, E, by) {
    const g = this.g, L = [], S = this.spot, at = d => E*.2/(12.566*(d*d+1)), I = GLASS.old, box = B => Math.hypot(Math.max(B.bb[0]-x, 0, x-B.bb[2]), Math.max(B.bb[1]-z, 0, z-B.bb[3])); while (r > 4 && at(r)*3 < I.hard*I.crack) r -= 2;
    for (const e of g.facades.near) { const B = e.B; if (box(B) > r) continue; const D = S.plan(B); for (const f of D.F) { if (!f.cols) continue; for (let c = 0; c < f.cols; c++) { const p = on(f, (c+.5)*f.W), d2 = dist2(p[0], p[1], x, z); if (d2 > r*r || (x-p[0])*p[2]+(z-p[1])*p[3] < 0) continue; for (let k = 0; k < f.cells.length/4/f.cols; k++) { const yk = k ? B.gf+(k-1)*B.fh : 0, d = Math.sqrt(d2+(B.y0+yk+1.5-y)**2); if (d > r) break; if (S.stands(D, f, (c+.5)*f.W, yk+1.4)) L.push([d, B, f, c, k, yk]); } } } }
    L.sort((a, b) => a[0]-b[0]); let n = 0; for (const [d, B, f, c, k, yk] of L) { const j = at(d); if (n > (this.low ? 14 : 30)) break; const o = { B, f, t:(c+.5)*f.W, y:yk+1.4 }; S.bay(o); if (o.tile < 0 || !k && this.gateOf(o)) continue; S.rects(o).slice().forEach((q, i) => { if (q[3]-q[1] < .1) return; const p = S.paneOf(o, q, i); n++; this.glass(p, { x:p.x, y:p.y, z:p.z, dx:0, dy:0, dz:0, E:j*4*p.w*p.h, how:'blast', by }); }); }
    for (const l of this.gates.values()) for (const G of l) { const dx = x-G.x, dz = z-G.z, d = Math.hypot(dx, dz); if (d < r && (!G.open || G.room && !G.hurt) && dx*G.nx+dz*G.nz > -.5) this.dentFront(G, 3, 24*at(d)*G.w*G.h, { x:G.x, y:G.y+1.2, z:G.z, r:G.w/2, how:'blast', by }); }
    g.emit('wave', x, y, z, r, E, by);
  }
  // ------------------------------------------------------------------------------------------ what it leads to
  alarm(u, x, y, z) { const g = this.g, key = 'dmg'+(u?.u?.id ?? Math.round(x)); if (!u || this.bells.has(key) || this.bells.size > 2) return; this.bells.set(key, 1); g.sound.event('alarm', { key, on:true, x, y, z, k:.7 }); g.after(26+R()*16, () => { g.sound.event('alarm', { key, on:false }); this.bells.delete(key); }); }
  /** keeps a damage for the day and tells the others once. o.kind: pane crack chip tear dent front part pillar fence kiosk hole fall */
  note(o, was) {
    const g = this.g; o.by ??= null; let L = was; if (L) { L.k = Math.max(L.k, o.k); L.value = Math.max(L.value, o.value); Object.assign(L, { what:o.what, kind:o.kind, st:o.st }); } else if (!o.quiet) { L = { ...o, id:++this.n, t:g.time, state:'fresh' }; this.log.push(L); if (this.log.length > 160) this.log.shift(); g.emit('damage', L); }
    const P = this.pend.find(P => P.by === o.by && dist2(P.x, P.z, o.x, o.z) < 49); if (P) { P.value += o.value; if (o.k > P.k) Object.assign(P, { what:o.what, mat:o.mat, k:o.k, r:Math.max(P.r, o.r), shop:o.shop || P.shop, B:o.B, x:o.x, y:o.y, z:o.z, id:L?.id }); } else this.pend.push({ what:o.what, mat:o.mat, x:o.x, y:o.y, z:o.z, k:o.k, r:o.r, value:o.value, B:o.B, shop:o.shop, by:o.by, how:o.how, id:L?.id, at:g.time+.22 }); return L;
  }
  /** one message for everything that broke at one place in the same moment. A car is told by the crash already (life/ears.js) */
  flush() {
    const g = this.g; for (let i = 0; i < this.pend.length; i++) { const P = this.pend[i]; if (g.time < P.at) continue; this.pend.splice(i--, 1); if (P.k < .12 && g.time < (this.quiet || 0)) continue; this.quiet = g.time+2; const who = P.by, me = who === 'player';
      g.emit('event', { kind:'broken', x:P.x, y:P.y, z:P.z, k:P.k, r:P.r, who:who?.v ? null : who, to:null, what:P.what, tags:P.mat+(P.shop ? ' shop' : ''), old:true, mat:P.mat, value:P.value, B:P.B, shop:P.shop || null, id:P.id }); if (P.k > .2) g.people?.stim('crash', P.x, P.z, P.r, me ? g.player : null, P.k*3); if (me && P.value > 200) g.emit('crime', { kind:'vandal', x:P.x, z:P.z, by:'player', value:P.value }); }
  }
  /** open damages around a point, nearest first: { what, kind, state:'fresh|taped|boarded', shop, value, t, x, y, z, k } */
  near(x, z, r = 8) { return this.log.filter(q => dist2(q.x, q.z, x, z) < r*r).sort((a, b) => dist2(a.x, a.z, x, z)-dist2(b.x, b.z, x, z)); }
  clean(x, z, r = 3) { let n = this.bits.sweep(x, z, r); this.floor = this.floor.filter(f => { if (dist2(f.x, f.z, x, z) > r*r) return true; if (this.marks.ok(f.m)) { this.marks.fade(f.m); n += 12; } return false; }); return n; }
  update(dt) { this.marks.update(dt); this.bits.update(dt); if (this.pend.length) this.flush(); this.after.update(dt); }
}
