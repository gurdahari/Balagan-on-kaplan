// Houses that answer to blows. A fist, a bat, a stone, a bullet, a blast or a car: how many joules reach which material decides what is left (numbers: data/materials.js, look: fx/marks.js).
//   hit({ x,y,z, nx,ny,nz, dx,dy,dz, e, kind:'blow|bat|throw|shot|blast', by, thing, col }) -> null: nothing drawn here | { mat, broke, open }   open = it goes on behind (a shot through a pane)
//   crash(car, e) and sweep(car): vehicles. near(x, z, r): what is broken there. clean(x, z, r): sweeps the splinters away. state(x, y, z): 0 whole, 1 cracked, 2 gone, for the pane at a point
// Every break sends one g.emit('event', { kind:'break', x,y,z, k, r, who, to, what, tags, by, mat, value, B, shop, id }); it stays for the day, see `log`.
import { THREE, Q as QU } from '../render/shared.js';
import { GR } from '../phys/world.js';
import { Buildings } from '../world/buildings.js';
import { clamp, dist2, hash } from '../core/util.js';
import { MAT, GLASS, CORE, PRICE, WALL, NOSE, coreOf, crater, stage } from '../../data/materials.js';
import { Marks, Bits, MK, LAYER } from './marks.js';
const on = Buildings.on, R = Math.random, pick = a => a[Math.floor(R()*a.length)], rnd = (a, b) => a+(b-a)*R(), S9 = 10;
// walls of the facade atlas that are not plaster, and what fills an opening that has no pane at that spot
const WALLS = {}, FILL = { 4:'plastic', 12:'plastic', 18:'wood', 21:'metal', 37:'wood', 38:'wood', 45:'shutter', 46:'shutter', 49:'shutter' }; [['concrete', 22,26,33,34,39,40,56,61], ['stone', 23,24,35,36,37,38,54,60], ['metal', 25,27,28,29,30,31,32,41,42,43,44,51,53,57,58,59]].forEach(([m, ...l]) => l.forEach(i => WALLS[i] = m));
const FIN = ['', 'plaster', 'stone', 'tiles', 'concrete', 'plaster'];
/** parts of the facade kit by name: [what they are made of]; layers of the kit: 0..31 plaster and stone, 200 201 paint, 202 203 metal, 204 glass, 205 206 lamps and rooms */
const PART = [[/^(shop_shutter|garage)/, 'shutter'], [/^(shutter_wood|pergola|shop_wood|door_wood|door_service)/, 'wood'], [/^(ac_|roof_|electric|meter|gas_|satdish|vent|heater|antenna|water|pipe|cable|camera|mail|intercom|bars_|bal_bars|bal_french|scaffold|shop_glass|door_)/, 'metal'], [/^(plants|flowerbox|bougain)/, 'leaf'], [/^(awning|laundry)/, 'cloth']];
const hash12 = (x, y) => { const f = v => v-Math.floor(v); let a = f(x*.1031), b = f(y*.1031), c = a; const d = a*(b+33.33)+b*(c+33.33)+c*(a+33.33); a += d; b += d; c += d; return f((a+b)*c); };
export class Damage {
  constructor(g) {
    this.g = g; this.low = g.R.q.detail < .7; this.marks = new Marks(g); this.bits = new Bits(g); this.O = {}; this.plans = new Map(); this.panes = new Map(); this.chips = []; this.log = []; this.n = 0; this.pend = []; this.tears = []; this.gl = new Map(); this.box = new Map(); this.px = new THREE.DataTexture(new Uint8Array(4), 1, 1); this.at = new THREE.Vector2();
    this.marks.lost = S => this.whole(S); g.on('crash', (c, e) => this.crash(c, e)); this.shops = new Map(); for (const u of g.buildings.units) { const k = u.B.id; (this.shops.get(k) || this.shops.set(k, []).get(k)).push(u); }
  }
  // ------------------------------------------------------------------------------------------ which house, which bay, which pane
  /** the design of a house once more; at0 = first bay of each side in the layout texture, air = it stands on columns, no walls at the ground */
  plan(B) { let D = this.plans.get(B.id); if (D) return D; D = this.g.buildings.design(B); let b = B.lay0 ?? -1e9; for (const f of D.F) if (f.cols) { f.at0 = b; b += f.cells.length/4; } D.air = B.pil && B.f > 1 && (B.on ? Math.max(B.mh, B.host-1.2) : B.mh) < .5 && !B.shops && !B.open.length && !B.stone && B.play && !!D.main?.cols; if (this.plans.size > 40) this.plans.delete(this.plans.keys().next().value); this.plans.set(B.id, D); return D; }
  /** o = { B, f side, t metres along it, y above the door, out metres in front, k storey, c bay, tile, mir, u v place on the tile in metres, us vs its scale, i texel of the bay }; f = null when there is no wall */
  place(x, y, z, nx, nz) {
    const b = this.g.buildings, o = this.O, B = b.at(x-nx*.3, z-nz*.3) || b.at(x-nx*.9, z-nz*.9); o.B = B; o.f = null; o.tile = -1; if (!B || B.skip) return o; let d0 = .9; o.y = y-B.y0;
    const D = this.plan(B), air = D.air && o.y < B.gf-.42; for (const f of D.F) if (!air || f.ri) for (const s of f.S) { if (s.nx*nx+s.nz*nz < .35) continue; const dx = x-s.a[0], dz = z-s.a[1], t = dx*s.ux+dz*s.uz, d = dx*s.nx+dz*s.nz; if (t < -.3 || t > s.L+.3 || Math.abs(d) > d0) continue; d0 = Math.abs(d); o.f = f; o.t = clamp(s.t+t, 0, f.L); o.out = d; }
    if (o.f) this.bay(o); return o;
  }
  bay(o) {
    const { B, f, t, y } = o, n = f.cols; o.tile = -1; o.k = 0; if (!n || y < 0 || y > (B.f > 1 ? B.h-B.par : B.gf)) return o; const rows = f.cells.length/4/n, k = o.k = y < B.gf ? 0 : Math.min(1+Math.floor((y-B.gf)/B.fh), Math.max(rows-1, 1)), W = f.W, c = o.c = clamp(Math.floor(t/W), 0, n-1), i = (k*n+c)*4; if (i >= f.cells.length) return o;
    o.i = f.at0+i/4; o.tile = f.cells[i]&63; o.mir = !!(f.cells[i]&64); o.paint = f.cells[i+3]&3; o.dr = (f.cells[i+1]&15)/15; o.us = W/3.2; o.vs = (k ? B.fh : Math.min(B.gf, 3.2))/3.2; o.y1 = k ? B.gf+(k-1)*B.fh : 0; const u = (t/W-c)*3.2; o.u = o.mir ? 3.2-u : u; o.v = (y-o.y1)/o.vs; return o;
  }
  /** panes of a bay: [x0, y0, x1, y1, depth, top of the opening] in metres of the tile; what a roller shutter covers is not in it */
  rects(o) {
    const X = this.g.facades.open[o.tile]?.open || [], I = this.ti ||= this.g.buildings.tileInfo().image.data, q = o.tile*4, L = this.R4 ||= []; L.length = 0; if (o.tile < 0) return L;
    if (I[q+2] > 0) { const x0 = I[q]*3.2, x1 = I[q+1]*3.2, top = I[q+2]*3.2, s = I[256+q]*3.2, sh = I[257+q]*3.2, bot = I[259+q]*3.2, sd = o.B.seed, d2 = o.dr > .03 ? (o.dr*1.7+hash12(o.c+sd*1.3, o.k+sd*1.3)*.9)%1 : 0, gd = X[0]?.gd ?? .14; L.push([x0, bot, Math.min(x1, s), top+(bot-top)*o.dr, gd, top]); if (s < 3.2) L.push([x0+sh, bot, x1+sh, top+(bot-top)*(o.mir ? o.dr : d2), gd, top]); }
    else for (const r of X) if (r.g) L.push([...r.g, r.gd || 0, r.g[3]]); return L;
  }
  pane(o) { const L = this.rects(o); for (let j = 0; j < L.length; j++) { const r = L[j]; if (r[3]-r[1] > .1 && o.u > r[0]-.03 && o.u < r[2]+.03 && o.v > r[1]-.03 && o.v < r[3]+.02) return this.paneOf(o, r, j); } return null; }
  paneOf(o, r, j) { const { B, f } = o, um = (r[0]+r[2])/6.4, p = on(f, (o.c+(o.mir ? 1-um : um))*f.W); return { key:`${B.id}|${f.k}|${o.k}|${o.c}|${j}`, g:this.kindOf(B, o.tile), x:p[0], y:B.y0+o.y1+(r[1]+r[3])/2*o.vs, z:p[1], nx:p[2], ny:0, nz:p[3], w:(r[2]-r[0])/2*o.us, h:(r[3]-r[1])/2*o.vs, d:r[4], B, lamp:o.i, what:o.tile > 41 && o.tile < 55 && !o.k ? 'shopfront' : 'window' }; }
  kindOf(B, tile) { if (tile > 24 && tile < 32 && tile !== 26 || tile === 41) return 'tower'; if (tile > 41 && tile < 55) return hash(B.id, 71) < .6 ? 'safe' : 'web'; if (tile > 21) return B.year && B.year < 1990 || B.wear > .45 ? 'old' : 'safe'; return B.fam === 'C' || B.reno ? 'safe' : 'old'; }
  /** material of the wall at a place that is no pane */
  matter(o) {
    const B = o.B; if (o.tile < 0) return B.stone ? 'stone' : B.house || B.era === 'shed' ? 'plaster' : 'concrete'; const X = this.g.facades.open[o.tile]?.open || [];
    for (const { r } of X) if (o.u > r[0] && o.u < r[2] && o.v > r[1] && o.v < r[3]) { if (FILL[o.tile]) return FILL[o.tile]; for (const p of this.rects(o)) if (o.u > p[0] && o.u < p[2] && o.v >= p[3]) return 'plastic'; return 'metal'; }
    return WALLS[o.tile] || (o.paint ? 'plaster' : FIN[B.fin] || 'plaster');
  }
  /** colour of the paint there, as light as it looks */
  paint(o) { const B = o.B, c = o.paint === 1 ? B.col2 : o.paint === 2 ? [1.04,1.03,1] : o.paint === 3 ? [.60,.585,.56] : B.col; return [c[0]*.8, c[1]*.8, c[2]*.78]; }
  /** the wall of a material with the colour of its house: what shows where the paint is gone */
  body(M, o) { const p = o?.B ? this.paint(o) : M.col, k = M === MAT.plaster ? .35 : M === MAT.stone || M === MAT.tiles ? .6 : .2; return [0,1,2].map(i => M.col[i]*(1-k)+p[i]*k); }
  /** panes of a module of the kit: [x0,y0,z0,x1,y1,z1] in its metres */
  glassOf(id) {
    let L = this.gl.get(id); if (L) return L; const F = this.g.facades, q = F.lv[id*2], { p, ix } = F.K; L = []; if (q.clear) for (let x = q.i0+q.g; x < q.i0+q.i; x += 3) { const b = [9,9,9,-9,-9,-9]; for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) { const w = p[(ix[x+c]+q.v0)*3+k]*.001; b[k] = Math.min(b[k], w); b[k+3] = Math.max(b[k+3], w); }
      const s = b[3]-b[0] < .05, m = L.find(m => s ? Math.abs(m[0]-b[0]) < .06 && m[3]-m[0] < .06 && b[2] < m[5]-.02 && b[5] > m[2]+.02 : m[3]-m[0] > .06 && Math.abs(m[2]-b[2]) < .06 && b[0] < m[3]-.02 && b[3] > m[0]+.02 && b[1] < m[4]-.02 && b[4] > m[1]+.02); if (m) for (let k = 0; k < 3; k++) { m[k] = Math.min(m[k], b[k]); m[k+3] = Math.max(m[k+3], b[k+3]); } else L.push(b); }
    this.gl.set(id, L); return L;
  }
  bounds(id) { let b = this.box.get(id); if (b) return b; const F = this.g.facades, q = F.lv[id*2], p = F.K.p; b = [9,9,9,-9,-9,-9]; for (let v = q.v0; v < q.v0+q.v; v++) for (let k = 0; k < 3; k++) { const w = p[v*3+k]*.001; b[k] = Math.min(b[k], w); b[k+3] = Math.max(b[k+3], w); } this.box.set(id, b); return b; }
  /** the first real part of a house (cooler, awning, shop pane ...) on a line; e = its entry in facades.E */
  ray(e, x, y, z, dx, dy, dz, max) {
    const F = this.g.facades, { p, ix, l } = F.K, G = e.D.G, B = e.B; let best = max, H = null;
    for (let g = 0; g < G.length; g++) { const q = G[g], a = q.a; if (!q.roof && !q.bent && q.nx*dx+q.nz*dz > .35) continue; for (let i = 0; i < q.n; i++) { const o = i*S9, X = x-a[o+1], Z = z-a[o+3]; if (X*dx+Z*dz > 5 || X*X+Z*Z > 160) continue; const key = g*4096+i, how = B.gone?.get(key), msk = B.mask?.get(key); if (how === 1 || msk === 1) continue;
      const id = a[o], yw = a[o+4], c = Math.cos(yw), s = Math.sin(yw), sx = 1/a[o+5], sy = 1/a[o+6], sz = 1/a[o+7], ox = (X*c-Z*s)*sx, oy = (y-a[o+2])*sy, oz = (X*s+Z*c)*sz, ex = (dx*c-dz*s)*sx, ey = dy*sy, ez = (dx*s+dz*c)*sz, b = this.bounds(id); let t0 = 0, t1 = best;
      for (let k = 0; k < 3; k++) { const O = k ? k > 1 ? oz : oy : ox, D = k ? k > 1 ? ez : ey : ex; if (Math.abs(D) < 1e-7) { if (O < b[k]-.004 || O > b[k+3]+.004) t1 = -1; continue; } let u = (b[k]-.004-O)/D, w = (b[k+3]+.004-O)/D; if (u > w) { const m = u; u = w; w = m; } if (u > t0) t0 = u; if (w < t1) t1 = w; } if (t0 > t1) continue;
      const L = F.lv[id*2], solid = L.i0+(L.clear ? L.g : L.i), box = Array.isArray(how) ? how : null, off = Array.isArray(msk) ? msk : null; for (let n = L.i0; n < L.i0+L.i; n += 3) { const A = (ix[n]+L.v0)*3, U = (ix[n+1]+L.v0)*3, V = (ix[n+2]+L.v0)*3, ax = p[A]*.001, ay = p[A+1]*.001, az = p[A+2]*.001, ux = p[U]*.001-ax, uy = p[U+1]*.001-ay, uz = p[U+2]*.001-az, vx = p[V]*.001-ax, vy = p[V+1]*.001-ay, vz = p[V+2]*.001-az, px = ey*vz-ez*vy, py = ez*vx-ex*vz, pz = ex*vy-ey*vx, det = ux*px+uy*py+uz*pz; if (Math.abs(det) < 1e-9) continue; const f = 1/det, tx = ox-ax, ty = oy-ay, tz = oz-az, u = (tx*px+ty*py+tz*pz)*f; if (u < 0 || u > 1) continue; const qx = ty*uz-tz*uy, qy = tz*ux-tx*uz, qz = tx*uy-ty*ux, v = (ex*qx+ey*qy+ez*qz)*f; if (v < 0 || u+v > 1) continue; const t = (vx*qx+vy*qy+vz*qz)*f; if (t < 0 || t >= best) continue;
        const clear = n >= solid, lx = ox+ex*t, ly = oy+ey*t, lz = oz+ez*t; let j = -1; if (off && this.inBox(off, lx, ly, lz)) continue; if (clear) { if (how === 2) continue; j = this.glassOf(id).findIndex(m => lx > m[0]-.02 && lx < m[3]+.02 && ly > m[1]-.02 && ly < m[4]+.02 && lz > m[2]-.05 && lz < m[5]+.05); const S = j >= 0 && this.panes.get(this.partKey(B, g, i, j)); if (S && this.goneAt(S, lx, ly, lz)) continue; } else if (box && this.inBox(box, lx, ly, lz)) continue;
        let nx = uy*vz-uz*vy, ny = uz*vx-ux*vz, nz = ux*vy-uy*vx; nx *= sx; ny *= sy; nz *= sz; const m = 1/(Math.hypot(nx, ny, nz)||1), Nx = (nx*c+nz*s)*m, Ny = ny*m, Nz = (nz*c-nx*s)*m, k = Nx*dx+Ny*dy+Nz*dz > 0 ? -1 : 1; best = t; H = { g, i, j, id, name:F.names[id], t, clear, l:l[ix[n]+L.v0], lx, ly, lz, nx:Nx*k, ny:Ny*k, nz:Nz*k }; } } }
    if (H) { H.x = x+dx*H.t; H.y = y+dy*H.t; H.z = z+dz*H.t; } return H;
  }
  inBox(b, x, y, z) { for (let i = 0; i < b.length; i += 6) if (x > b[i] && x < b[i+3] && y > b[i+1] && y < b[i+4] && z > b[i+2] && z < b[i+5]) return true; return false; }
  partKey(B, g, i, j) { return `${B.id}|p${g}|${i}|${j}`; }
  /** the pane j of part i on side g as a pane like the others */
  partPane(e, g, i, j) {
    const F = this.g.facades, B = e.B, a = e.D.G[g].a, o = i*S9, id = a[o], b = this.glassOf(id)[j], yaw = a[o+4], c = Math.cos(yaw), s = Math.sin(yaw), side = b[3]-b[0] < .06, lx = (b[0]+b[3])/2*a[o+5], ly = (b[1]+b[4])/2*a[o+6], lz = (b[2]+b[5])/2*a[o+7], name = F.names[id], k = lx > 0 ? 1 : -1, shop = name.startsWith('shop'), air = name.startsWith('bal');
    return { key:this.partKey(B, g, i, j), g:shop ? hash(B.id+i, 71) < .6 ? 'safe' : 'web' : air || name === 'door_office' || name === 'door_modern' ? 'safe' : 'old', x:a[o+1]+lx*c+lz*s, y:a[o+2]+ly, z:a[o+3]+lz*c-lx*s, nx:side ? c*k : s, ny:0, nz:side ? -s*k : c, w:(side ? (b[5]-b[2])*a[o+7] : (b[3]-b[0])*a[o+5])/2, h:(b[4]-b[1])*a[o+6]/2, d:0, B, lamp:-1, part:[g, i, b], back:-lz, air, what:shop ? 'shopfront' : air ? 'balcony' : 'door' };
  }
  shopAt(B, x, z) { let r = null, d = 16; for (const u of this.shops.get(B.id) || []) { const q = dist2(u.x, u.z, x, z)-((u.b-u.a)/2)**2; if (q < d) { d = q; r = u; } } return r; }
  // ------------------------------------------------------------------------------------------ a blow
  hit(h) {
    if (h.ny > .6 || h.ny < -.75) return null; const g = this.g, l = 1/(Math.hypot(h.dx, h.dy, h.dz)||1), dx = h.dx*l, dy = h.dy*l, dz = h.dz*l, rp = g.rooms?.pane?.(h.x, h.y, h.z); if (rp && (rp.own || rp.door)) return this.glass(this.roomPane(rp), h);
    const o = this.place(h.x, h.y, h.z, h.nx, h.nz), B = o.B; if (h.col?.item) return this.item(h);
    if (B) { const e = g.facades.E.get(B.id); if (e?.on && e.D) { const back = h.kind === 'shot' ? 3 : h.kind === 'throw' ? .9 : .5, r = this.ray(e, h.x-dx*back, h.y-dy*back, h.z-dz*back, dx, dy, dz, back+.4); if (r) return this.part(h, e, r); const q = !o.f || o.k ? null : this.openAt(o); if (q) { const s = this.ray(e, h.x, h.y, h.z, dx, dy, dz, 3.4); return s ? this.part(h, e, s) : { mat:'glass', broke:false, open:true }; } } }
    if (!o.f || Math.abs(o.out) > .3) return this.chip(h, h, B ? B.house ? 'plaster' : 'concrete' : 'concrete', o.f ? o : null);
    const p = this.pane(o); if (p) return this.glass(p, h); return this.chip(h, h, this.matter(o), o);
  }
  /** a shop opening whose front is out at this place of a side */
  openAt(o) { const G = this.gateOf(o); return G && G.open ? G : null; }
  gateOf(o) { if (o.k || !o.f || o.tile < 0) return null; const x = o.f, L = this.g.buildings.gates; this.gateMap ||= L.reduce((m, G) => { (m.get(G.B.id) || m.set(G.B.id, []).get(G.B.id)).push(G); return m; }, new Map()); for (const G of this.gateMap.get(o.B.id) || []) if (G.f.k === x.k && o.t > G.o.a-.02 && o.t < G.o.b+.02 && o.y < G.h) return G; return null; }
  /** posts, trunks and other small fixed things: only trees answer here, the rest breaks in breakables.js */
  item(h) { return null; }
  roomPane(p) { return { key:p, room:p, g:p.glass || (hash(Math.round(p.x*4), Math.round(p.z*4)) < .6 ? 'safe' : 'web'), x:p.x, y:p.y, z:p.z, nx:p.nx, ny:0, nz:p.nz, w:p.w/2, h:p.h/2, d:0, back:0, lamp:-1, B:this.g.buildings.at(p.x-p.nx*.4, p.z-p.nz*.4), what:'shopfront' }; }
  // ------------------------------------------------------------------------------------------ glass
  goneAt(S, lx, ly, lz) { const b = S.p.part[2], a = S.sc, side = b[3]-b[0] < .06, u = side ? (lz-(b[2]+b[5])/2)*a[2] : (lx-(b[0]+b[3])/2)*a[0]; return this.gone(S.p, S, u, (ly-(b[1]+b[4])/2)*a[1]); }
  /** is there no glass left at a point (metres from the middle)? the same sums as in the shader */
  gone(p, S, x, y) { const how = GLASS[p.g].how, lv = S.lv; if (how === 1) return lv > .5; if (how === 2) return lv > .75 && Math.hypot(x-S.bx, y-S.by) < p.h*(.10+.9*(lv-.75)); return .31+1.5*Math.min(p.w-Math.abs(x), p.h-y, (y+p.h)*.55)/p.h > 1.6-lv*1.65; }
  /** a blow on a pane. S.lv = how far it is gone, S.e = share of the energy it can take that it got so far */
  glass(p, h) {
    const g = this.g, G = GLASS[p.g], S = this.panes.get(p.key) || { p, lv:0, e:0, m:0, bx:0, by:0, sc:null, t:g.time }, area = 4*p.w*p.h, old = S.lv, shot = h.kind === 'shot', bx = clamp((h.x-p.x)*p.nz-(h.z-p.z)*p.nx, -p.w*.92, p.w*.92), by = clamp(h.y-p.y, -p.h*.92, p.h*.92);
    if (old && this.gone(p, S, bx, by)) return { mat:'glass', broke:false, open:true }; let lv = old; S.e += h.e/(h.kind === 'blow' ? G.soft : G.hard);
    if (G.how === 1) { if (shot || S.e >= 1) lv = 1; } else if (G.how === 2) { if (shot) lv = Math.min(.74, Math.max(old, .14)+.07); else if (S.e >= .2) lv = clamp(.18+.24*S.e, old, 1); } else if (shot) lv = old ? Math.min(.88, old+.24) : .17; else if (S.e >= 1) lv = clamp(.60+.10*S.e, old+.06, .90); else if (S.e >= G.crack) lv = Math.max(old, .10);
    if (lv-old < .012) { this.panes.set(p.key, S); return { mat:'glass', broke:false, open:false }; } S.lv = lv; if (!old) { S.bx = bx; S.by = by; S.seed = R()*90; S.t = g.time; if (p.part) { const a = g.facades.E.get(p.B.id).D.G[p.part[0]].a, o = p.part[1]*S9; S.sc = [a[o+5], a[o+6], a[o+7]]; } } this.panes.set(p.key, S);
    const m = QU.relief && !p.part && !p.room && p.d > .05 ? .07 : 0; if (this.marks.ok(S.m)) this.marks.set(S.m, lv); else S.m = this.marks.add(MK.glass, { x:p.x, y:p.y, z:p.z, nx:p.nx, ny:p.ny, nz:p.nz, w:p.w+m, h:p.h+m, level:lv, p:[S.bx, S.by, p.air || p.room ? -1 : p.part ? 0 : p.d, G.how], seed:S.seed, B:p.part ? p.B : null, q:p.part ? p.back : m, col:[1,1,1], pin:true, own:S });
    const gone = lv > .5, broke = gone && old <= .5, up = lv-old, F = g.particles, k = clamp(.35+area*.18); if (gone && p.part) this.unglaze(p); { const q = p.room || p.what === 'shopfront' && g.rooms?.pane?.(p.x, p.y, p.z); if (q) q.set(gone && G.how !== 2 || lv > .8 ? 2 : 1); }
    const sp = h.kind === 'blast' ? 5 : shot ? 1.7 : h.car ? 2.6 : 1.1, n = G.how === 1 ? broke ? Math.min(130, 14+22*area) : 5 : G.how === 0 ? broke ? 9+9*area : 3+14*up*area : 5+14*up; const X = broke ? p.x : p.x+p.nz*bx, Y = broke ? p.y : p.y+by, Z = broke ? p.z : p.z-p.nx*bx; this.bits.burst(G.how ? 'crumb' : 'glass', n, X, Y, Z, p.nx, p.ny, p.nz, broke ? p.w*1.9 : .16, broke ? p.h*1.8 : .16, sp, [.62,.70,.69], { vx:(h.dx || 0)*(shot ? .2 : .6), vz:(h.dz || 0)*(shot ? .2 : .6), up:.3 });
    F.emit('glass', X, Y, Z, broke ? 14 : 5, [p.nx*sp, .8, p.nz*sp], 1.4, { w:p.w, h:p.h, fall:p.h+.8 }); if (broke) g.sound.event(area > 1.5 ? 'glass.shatter' : 'glass.break', { x:p.x, y:p.y, z:p.z, k }); else if (!shot) g.sound.event('bullet.glass', { x:X, y:Y, z:Z, k:.5 });
    if (broke) { const f = this.bits.below(p.x+p.nx*.5, p.y, p.z+p.nz*.5); if (f < 40) g.after(Math.sqrt(2*f/9.81)*.9, () => this.spill(p.x+p.nx*.45, p.y-f, p.z+p.nz*.45, .45+.33*Math.sqrt(area), 0)); if (p.lamp >= 0 && R() < .7) g.after(.1+R()*.5, () => this.lamp(p.lamp, false)); }
    if (broke || !old) { const u = p.what === 'shopfront' && p.B ? this.shopAt(p.B, p.x, p.z) : null; S.log = this.note({ what:p.what, mat:'glass', x:p.x, y:p.y, z:p.z, nx:p.nx, nz:p.nz, k:broke ? clamp(.38+area*.07) : .22, r:broke ? 26+area*3 : 12, value:Math.round(PRICE[p.g]*area*(broke ? 1 : .6)), B:p.B, shop:u, by:h.by, cause:h.cause, kind:broke ? 'pane' : 'crack', w:p.w, h:p.h, pane:S }, S.log); if (broke && u && (u.open === false || R() < .5)) this.alarm(u, p.x, p.y+1, p.z); }
    return { mat:'glass', broke:true, open:shot || gone };
  }
  /** takes the whole panes of a kit part out where they are broken */
  unglaze(p) { const [g, i, b] = p.part, B = p.B, L = B.gone?.get(g*4096+i); if (L === 1) return; const q = [b[0]-.03, b[1]-.03, b[2]-.05, b[3]+.03, b[4]+.03, b[5]+.05]; this.g.facades.hide(B, g, i, Array.isArray(L) ? [...L, ...q] : q); }
  /** the pane is whole again (repair, or its mark had to make room) */
  whole(S) { const p = S.p; S.lv = S.e = 0; S.m = 0; this.panes.delete(p.key); (p.room || this.g.rooms?.pane?.(p.x, p.y, p.z))?.set(0); if (p.part) { const [g, i] = p.part; let q = []; for (const s of this.panes.values()) if (s.p.part && s.p.B === p.B && s.p.part[0] === g && s.p.part[1] === i && s.lv > .5) { const b = s.p.part[2]; q.push(b[0]-.03, b[1]-.03, b[2]-.05, b[3]+.03, b[4]+.03, b[5]+.05); } if (!this.front(p.B, g, i)?.open) this.g.facades.hide(p.B, g, i, q.length ? q : 0); } if (p.lamp >= 0) this.lamp(p.lamp, true); }
  front(B, g, i) { for (const G of this.gateMap?.get(B.id) || []) if (G.part?.at[0] === g && G.part.at[1] === i) return G; return null; }
  /** 0 whole, 1 cracked, 2 gone */
  state(x, y, z) { let b = null, d = .5; for (const S of this.panes.values()) { const q = Math.hypot(S.p.x-x, S.p.y-y, S.p.z-z); if (S.lv && q < d+S.p.w*.4) { d = q; b = S; } } return !b ? 0 : b.lv > .5 ? 2 : 1; }
  /** light of one bay on or off: a single texel of the layout texture */
  lamp(i, on) { const t = this.g.buildings.lut, d = t.image.data, o = i*4, was = this.lit ||= new Map(); if (on) { if (!was.has(i)) return; d[o+3] = was.get(i); was.delete(i); } else { if (d[o+3] < 16 || was.has(i)) return; was.set(i, d[o+3]); d[o+3] &= 15; } this.px.image.data.set(d.subarray(o, o+4)); this.px.needsUpdate = true; this.g.R.r.copyTextureToTexture(this.px, t, null, this.at.set(i%t.image.width, Math.floor(i/t.image.width))); }
  /** crumbs (0) or rubble (1) on the ground */
  spill(x, y, z, r, kind, col) { const h = this.g.phys.castN(x, y+.6, z, 0, -1, 0, 2.5), n = h?.normal; if (!h || n.y < .8) return; for (const s of this.log) if (s.floor && Math.hypot(s.x-x, s.z-z) < r*.5 && s.floor.kind === kind && this.marks.ok(s.floor.m)) return; const m = this.marks.add(MK.spill, { x, y:y+.6-h.timeOfImpact, z, nx:n.x, ny:n.y, nz:n.z, w:r*1.25, h:r, roll:R()*6.28, level:.5+R()*.3, p:[kind,0,0,0], col:col || [.62,.70,.69] }); (this.floor ||= []).push({ m, x, z, r }); }
  // ------------------------------------------------------------------------------------------ walls
  /** a small hard blow on something solid. Blows on the same spot add up. at = { x,y,z, nx,ny,nz } */
  chip(h, at, name, o) {
    const g = this.g, M = MAT[name] || MAT.plaster, F = g.particles, shot = h.kind === 'shot', j = h.e*(M[h.kind] ?? .2), x = at.x, y = at.y, z = at.z, nx = at.nx, ny = at.ny || 0, nz = at.nz, soft = name === 'metal' || name === 'shutter'; if (h.thing && h.kind === 'throw') this.stain(h, at);
    let c = null; for (const q of this.chips) if (q.M === M && Math.abs(q.x-x)+Math.abs(q.y-y)+Math.abs(q.z-z) < q.r*1.3+.05 && this.marks.ok(q.m)) { c = q; break; } const w = j+(c ? c.w : 0);
    if (M.dust && (shot || j > 3)) F.emit('dust', x+nx*.05, y, z+nz*.05, shot ? 4 : 2, [nx*1.1, .3, nz*1.1], .6, { c:M.dust, size:shot ? .42 : .3, life:.6 }); if (j < M.min*.6 && !c) return { mat:name, broke:false, open:false };
    let r = crater(M, w), kind = MK.wall, layer = pick(LAYER.flake), p = [9, 9, 999, 0], s = 1.6, col = this.body(M, o), lv = .12, roll = R()*6.28;
    if (soft) { if (shot) { kind = MK.hole; r = clamp(.007+h.e*3e-6, .008, .016); layer = pick(LAYER.bullet); p = [9, 9, 999, 6]; s = 2.1; } else { kind = MK.dent; layer = LAYER.dent; r = clamp(.05+.012*Math.sqrt(w), .06, .42); p = [Math.min(.09, .0042*Math.sqrt(w)), h.kind === 'blow' ? 0 : .8, 0, 0]; s = 1.35; roll = 0; } }
    else if (name === 'plastic') { kind = shot ? MK.hole : MK.crack; layer = shot ? pick(LAYER.bullet) : LAYER.star; r = shot ? .016 : clamp(.03+.007*Math.sqrt(w), .04, .16); lv = shot ? .12 : .8; s = shot ? 2 : 1.3; }
    else if (name === 'wood') { layer = LAYER.wood; s = 2; roll = rnd(-.15, .15); kind = MK.wall; if (shot) { kind = MK.hole; layer = pick(LAYER.bullet); r *= .55; } }
    else { const bare = r > M.skin*1.15; p = [bare ? clamp(.42-r*1.6, .14, .5) : 9, 9, 999, o?.B ? name === 'stone' || name === 'tiles' ? 5 : name === 'concrete' ? 2 : coreOf(o.B) : 2]; if (shot) { kind = MK.hole; layer = pick(LAYER.bullet); s = 1.9; lv = .1; } }
    const q = { x:x+nx*.001, y, z:z+nz*.001, nx, ny, nz, w:r*s, h:r*s, roll, level:lv, layer, p, col }; if (c && r*s < c.r*1.08) { c.w = w; } else { if (c) { q.x = c.x; q.y = c.y; q.z = c.z; q.roll = c.roll; this.marks.fade(c.m, true); } const m = this.marks.add(kind, q); if (c) { c.m = m; c.w = w; c.r = r*s; } else { this.chips.push({ x:q.x, y, z:q.z, M, w, r:r*s, m, roll }); if (this.chips.length > 24) this.chips.shift(); } }
    if (!soft || j > 60) this.bits.burst(M.bit, soft ? 2 : clamp(2+r*70, 2, 14), x, y, z, nx, ny, nz, r, r, shot ? 2.2 : 1.1, soft ? [.6,.6,.6] : col, { size:clamp(r*16, .35, 1.1) }); if (soft && (shot || j > 40)) F.emit('spark', x+nx*.03, y, z+nz*.03, shot ? 5 : 3, [nx*1.6, .6, nz*1.6], 1.6);
    if (j > M.min*4) this.note({ what:'wall', mat:name, x, y, z, nx, nz, k:clamp(.05+r*1.6, .06, .3), r:8, value:Math.round(40+r*r*9000), B:o?.B || null, by:h.by, cause:h.cause, kind:'chip', quiet:true }); return { mat:name, broke:true, open:false };
  }
  /** what was in the bottle or the cup */
  stain(h, at) { const t = String(h.thing), c = /wine/.test(t) ? [.16,.018,.022] : /beer|bottle/.test(t) ? [.36,.25,.10] : /cup|coffee|mug/.test(t) ? [.13,.07,.035] : /tomato/.test(t) ? [.42,.035,.015] : /egg/.test(t) ? [.75,.55,.12] : /can|juice|cola/.test(t) ? [.18,.09,.04] : /water/.test(t) ? [.16,.15,.14] : null; if (!c || h.e < 8) return; const s = rnd(.26, .38); this.marks.add(MK.stain, { x:at.x+at.nx*.002, y:at.y-.05, z:at.z+at.nz*.002, nx:at.nx, ny:at.ny || 0, nz:at.nz, w:s, h:s*1.15, col:c, level:1, layer:pick(LAYER.splash), p:[0,0,0,0] }); }
  /** a real part of the house was hit */
  part(h, e, r) {
    const g = this.g, B = e.B; if (r.clear) return r.j < 0 ? null : this.glass(this.partPane(e, r.g, r.i, r.j), { ...h, x:r.x, y:r.y, z:r.z });
    if (r.l === 206 || r.l === 205) { const c = pick([[.55,.30,.16],[.75,.72,.64],[.16,.28,.42],[.45,.08,.06]]); this.bits.burst(pick(['splinter','plastic']), 5, r.x, r.y, r.z, r.nx, r.ny, r.nz, .1, .1, 1.4, c); return { mat:'wood', broke:true, open:false }; }   // goods and shelves behind a broken pane
    const m = PART.find(q => q[0].test(r.name))?.[1] || (r.l > 199 ? 'metal' : B.stone ? 'stone' : 'plaster'), n = r.l < 32 && m !== 'wood' ? B.stone ? 'stone' : 'plaster' : m; if (n === 'leaf') { g.particles.emit('leaf', r.x, r.y, r.z, 7, [r.nx*.8, .4, r.nz*.8], 1, { w:.3, fall:3 }); return { mat:'wood', broke:true, open:true }; } if (n === 'cloth') return { mat:'paper', broke:false, open:h.kind === 'shot' };
    if (Math.abs(r.ny) > .8) return { mat:n, broke:false, open:false }; return this.chip(h, r, n, { B, paint:0 });
  }
  // ------------------------------------------------------------------------------------------ cars
  /** before every physics step, for awake cars: remembers how fast it was and opens what cannot hold it */
  sweep(c) {
    const v = c.v, H = c.hist ||= new Float32Array(32), i = c.hi = ((c.hi || 0)+2)&31; H[i] = v.vx; H[i+1] = v.vz; if (v.speed < 3.4) return; const b = this.g.buildings, L = b.gc?.get(Math.floor(v.x/64)*4096+Math.floor(v.z/64)); if (L) this.ram(c, L.l); const x = v.x+v.vx*.2, z = v.z+v.vz*.2, k = Math.floor(x/64)*4096+Math.floor(z/64), M = b.gc?.get(k); if (M && M !== L) this.ram(c, M.l);
  }
  ram(c, L) {
    const v = c.v, m = v.model; for (const G of L) { const dx = v.x-G.x, dz = v.z-G.z; if (dx*dx+dz*dz > 40) continue; if (G.hurt || G.open && !G.room) continue; const vn = -(v.vx*G.nx+v.vz*G.nz); if (vn < 3.2) continue; const d = dx*G.nx+dz*G.nz, a = Math.abs(v.fx*G.nx+v.fz*G.nz), s = Math.abs(v.rx*G.nx+v.rz*G.nz), u = Math.abs(dx*G.nz-dz*G.nx), gap = d-(a*m.len/2+s*m.wid/2); if (gap > vn*.018+.05 || gap < -m.len || u > G.w/2+(a*m.wid+s*m.len)*.25 || Math.abs(v.y-G.y) > 1.6) continue; this.burst(G, c, vn); }
  }
  /** a car goes through a shop front, if it is fast and heavy enough */
  burst(G, c, vn) {
    const g = this.g, v = c.v, B = G.B, name = G.o.name, shut = /shutter|garage/.test(name), E = .5*v.mass*vn*vn, need = shut ? 48e3 : name === 'shop_wood' ? 19e3 : 15e3; if (E < need) return false; const v2 = Math.sqrt(vn*vn-need*.9/v.mass), J = v.mass*(vn-v2), F = g.particles, by = c === g.player.car ? 'player' : c, y = G.y+G.h/2;
    v.body.applyImpulse({ x:G.nx*J, y:0, z:G.nz*J }, true); (g.cars.ev ||= []).push({ c, dv:Math.max(1.2, vn-v2), x:v.x, y:v.y+.5, z:v.z, px:v.x-G.nx*v.model.len*.5, py:v.y+.6, pz:v.z-G.nz*v.model.len*.5, l:[0, .55, (v.fx*G.nx+v.fz*G.nz < 0 ? 1 : -1)*v.model.len/2] });
    for (const p of G.room?.panes || []) if (p.door && p.state !== 2) this.glass(this.roomPane(p), { x:p.x, y:p.y, z:p.z, dx:-G.nx, dy:0, dz:-G.nz, e:9e3, kind:'bat', by, car:true });
    { const at = g.facades.front(G); if (at && !shut) { const e = g.facades.E.get(B.id), id = e.D.G[at[0]].a[at[1]*S9]; this.glassOf(id).forEach((_, j) => this.glass(this.partPane(e, at[0], at[1], j), { x:v.x, y, z:v.z, dx:-G.nx, dy:0, dz:-G.nz, e:2e4, kind:'bat', by, car:true })); } g.buildings.gate(G, true); if (at) g.facades.hide(B, at[0], at[1], shut ? [-1.52,-.02,-.17, 1.52,2.64,.12] : [-1.52,-.02,-.17, 1.52,2.64,.12, -1.47,.03,-2.1, 1.47,2.4,-.1]); if (!G.room) this.shell(G, shut); }
    const vx = v.vx*.35, vz = v.vz*.35, metal = [.42,.43,.44]; this.bits.burst('metal', 9, G.x, y, G.z, G.nx, 0, G.nz, G.w*.9, G.h*.8, 2.4, metal, { size:1.9, vx, vz, real:true }); this.bits.burst('splinter', 10, G.x, G.y+.7, G.z, G.nx, 0, G.nz, G.w*.8, 1, 2.6, [.55,.40,.25], { size:1.5, vx, vz }); this.bits.burst('plastic', 8, G.x, G.y+.8, G.z, G.nx, 0, G.nz, G.w*.7, 1.2, 2.4, pick([[.7,.12,.08],[.12,.3,.55],[.85,.8,.7]]), { size:1.4, vx, vz }); this.bits.burst('plaster', 14, G.x, G.y+.5, G.z, G.nx, 0, G.nz, G.w*1.1, 1, 2, MAT.plaster.col, { size:1.6 }); F.emit('dust', G.x+G.nx*.4, G.y+.7, G.z+G.nz*.4, 16, [G.nx*1.5, .7, G.nz*1.5], 1.5, { w:G.w*.8, h:1, size:1.1, c:MAT.plaster.dust }); F.emit('paper', G.x, y, G.z, 14, [G.nx*2, 1.5, G.nz*2], 2.4, { w:1.6, fall:y-G.y });
    for (const s of [-1, 1]) { const t = s < 0 ? G.o.a-.12 : G.o.b+.12, p = on(G.f, clamp(t, .1, G.f.L-.1)); this.marks.add(MK.wall, { x:p[0], y:G.y+rnd(.4, .9), z:p[1], nx:p[2], nz:p[3], w:rnd(.22, .36), h:rnd(.4, .6), roll:rnd(-.3, .3), level:.1, layer:pick(LAYER.flake), p:[.2, 9, 999, coreOf(B)], col:this.body(MAT.plaster, { B, paint:0 }) }); }
    g.sound.event(shut ? 'impact.car.metal' : 'glass.shatter', { x:G.x, y:G.y+1, z:G.z, k:1 }); const u = this.shopAt(B, G.x, G.z); this.alarm(u, G.x, G.y+2, G.z); G.hurt = this.note({ what:'shopfront', mat:shut ? 'metal' : 'glass', x:G.x, y:G.y+1.2, z:G.z, nx:G.nx, nz:G.nz, k:1, r:60, value:PRICE.front, B, shop:u, by, kind:'front', w:G.w/2, h:G.h/2, gate:G }, G.hurt); return true;
  }
  /** floor, back and sides of the room behind an open front */
  shell(G, shut) { const P = this.g.phys, yaw = Math.atan2(G.nx, G.nz), d = shut ? 1.3 : 2.5, C = G.solid = [], at = (o, u, y, hx, hy, hz) => { const c = P.box(G.x-G.nx*o+G.nz*u, G.y+y, G.z-G.nz*o-G.nx*u, hx, hy, hz, yaw, { friction:.7 }); c.tag = 'room'; c.gate = G; C.push(c); }; at(d/2, 0, -.09, G.w/2+.1, .11, d/2); at(d+.1, 0, 1.4, G.w/2+.1, 1.4, .1); for (const s of [-1, 1]) at(d/2, s*(G.w/2+.08), 1.4, .08, 1.4, d/2); }
  /** what a wall looks like after a car */
  crash(c, e) {
    const g = this.g, v = c.v, col = e.o; if (!v || col?.tag !== 'building' || e.dv < .5) return; let dx = e.px-v.x, dz = e.pz-v.z, l = Math.hypot(dx, dz)||1; const o = this.place(e.px, clamp(e.py, v.y+.1, v.y+1.6), e.pz, -dx/l, -dz/l), B = o.B; if (!o.f) return; const n = on(o.f, o.t), nx = n[2], nz = n[3], H = c.hist; let vn = 0; if (H) for (let i = 0; i < 32; i += 2) vn = Math.max(vn, -(H[i]*nx+H[i+1]*nz)); const now = -(v.vx*nx+v.vz*nz), dv = Math.max(e.dv*.8, vn-Math.max(0, now)), vt = Math.abs(v.vx*nz-v.vz*nx), by = c === g.player.car ? 'player' : c; if (dv < 1.1 && vt < 3) return;
    const m = v.model, a = Math.abs(v.fx*nx+v.fz*nz), wide = clamp(m.wid*a+m.len*.55*Math.sqrt(Math.max(0, 1-a*a)), .8, 2.6), E = .5*v.mass*dv*dv, q = E*WALL/(wide*NOSE), base = v.y-B.y0, G = this.gateOf(o) || this.gateOf(Object.assign({}, o, { y:.5 }));
    if (G && !G.open) { this.dentFront(G, dv, E, by, c); return; }
    // windows that reach down to the bonnet
    let lim = 1.5; if (o.tile >= 0) for (let t = o.t-wide/2; t <= o.t+wide/2+.01; t += wide/4) { const s = Object.assign({}, o, { t:clamp(t, .02, o.f.L-.02), y:Math.max(.05, base+.5) }); this.bay(s); if (s.k) continue; const L = this.rects(s); for (let j = 0; j < L.length; j++) { const r = L[j], y0 = r[1]*s.vs-base; if (r[3]-r[1] < .1 || (s.u < r[0] || s.u > r[2])) continue; if (y0 < 1.15 && dv > 2 || y0 < 2 && dv > 7) this.glass(this.paneOf(s, r, j), { x:e.px, y:B.y0+s.y1+(r[1]*.7+r[3]*.3)*s.vs, z:e.pz, dx:-nx, dy:0, dz:-nz, e:Math.min(E*.06, 900), kind:'bat', by, car:true }); lim = Math.min(lim, Math.max(.35, y0-.04)); } }
    this.tear(o, dv, q, wide, lim, base, vt, c, by);
  }
  /** a front that held: cracked panes, dents in the shutter */
  dentFront(G, dv, E, by, c) {
    const g = this.g, at = g.facades.front(G), v = c.v, x = v.x-G.nx*((v.x-G.x)*G.nx+(v.z-G.z)*G.nz), z = v.z-G.nz*((v.x-G.x)*G.nx+(v.z-G.z)*G.nz); if (!at || dv < 1.2) return; const e = g.facades.E.get(G.B.id), id = e.D.G[at[0]].a[at[1]*S9];
    if (/shutter|garage/.test(G.o.name)) { this.chip({ x, y:v.y+.55, z, e:E*.05, kind:'bat', by }, { x:x-G.nx*.03, y:v.y+.55, z:z-G.nz*.03, nx:G.nx, ny:0, nz:G.nz }, 'shutter', { B:G.B, paint:0 }); this.note({ what:'shutter', mat:'metal', x:G.x, y:G.y+1, z:G.z, nx:G.nx, nz:G.nz, k:.4, r:24, value:PRICE.shutter, B:G.B, shop:this.shopAt(G.B, G.x, G.z), by, kind:'dent' }); return; }
    this.glassOf(id).forEach((b, j) => { const p = this.partPane(e, at[0], at[1], j), u = Math.abs((p.x-x)*G.nz-(p.z-z)*G.nx); if (u < p.w+v.model.wid*.45 && p.y-p.h < v.y+1.1) this.glass(p, { x, y:v.y+.7, z, dx:-G.nx, dy:0, dz:-G.nz, e:Math.min(1200, E*.05), kind:'bat', by, car:true }); });
  }
  tear(o, dv, q, wide, lim, base, vt, c, by) {
    const g = this.g, { B, f } = o, name = o.tile < 0 || o.v > 3 ? this.matter(o) : (o.y = Math.max(.02, base+.3), this.bay(o), this.pane(o) ? 'plaster' : this.matter(o)), M = MAT[name] || MAT.plaster, st = stage(M, q); if (!st) return; const t = o.t, p = on(f, t), nx = p[2], nz = p[3], col = this.body(M, o), core = name === 'concrete' ? 2 : name === 'stone' || name === 'tiles' ? 5 : coreOf(B), hw = clamp(wide/2, .5, 1.25), hh = Math.min(.72, lim*.56), y = B.y0+base+Math.min(.60, lim*.5), F = g.particles, soft = name === 'metal' || name === 'shutter', car = c.c1 || [.5,.5,.5];
    const put = (kind, u, h, w, k, rest) => { const s = on(f, clamp(t+u, 0, f.L)); return this.marks.add(kind, { x:s[0], y:y+h, z:s[1], nx:s[2], ny:0, nz:s[3], w, h:k, col, ...rest }); };
    // it scrapes along: paint of the car on the wall
    if (vt > 1.5 || st < 3) { const L = clamp(vt*.12+hw*.8, .5, 2.2), last = c.scr; if (!last || dist2(last[0], last[1], p[0], p[1]) > .5 || g.time-last[2] > 2) { c.scr = [p[0], p[1], g.time]; put(MK.scrape, 0, -.05, L, .17, { col:car, level:clamp(.45+st*.12), layer:LAYER.scrape, p:[...col, 0] }); } }
    let T = this.tears.find(T => T.B === B && T.f === f.k && Math.abs(T.t-t) < .9); const F0 = MAT[name].dust; if (T && T.st >= st) { if (dv > 2) { this.bits.burst(M.bit, 5, p[0], y, p[1], nx, 0, nz, hw, .5, 1.4, col); if (F0) F.emit('dust', p[0]+nx*.2, y, p[1]+nz*.2, 5, [nx, .4, nz], .9, { c:F0, size:.6, w:.8 }); } return; } if (T) T.m.forEach(m => this.marks.fade(m, true)); else { this.tears.push(T = { B, f:f.k, t, m:[] }); if (this.tears.length > 60) this.tears.shift(); } T.st = st; T.t = t; T.m = [];
    if (soft) { if (st > 1) { T.m.push(put(MK.dent, 0, 0, hw*1.2, Math.min(.8, hh*1.3), { layer:LAYER.dent, p:[.03+.02*st, 1, 0, 0] })); this.bits.burst('metal', 3+st, p[0], y, p[1], nx, 0, nz, hw, .4, 1.6, [.5,.5,.5]); } F.emit('spark', p[0]+nx*.05, y, p[1]+nz*.05, 6+st*3, [nx*2, 1, nz*2], 2.4); }
    else {
      const cb = Math.round(t/f.W)*f.W, cx = f.cols && Math.abs(cb-t) < hw*1.1 ? on(f, cb) : null, colX = cx ? cx[0]*nz-cx[1]*nx : 999;
      if (st === 2) for (let i = 0; i < 3; i++) T.m.push(put(MK.wall, rnd(-hw, hw)*.8, rnd(-.2, .2), rnd(.26, .46), Math.min(lim*.5, rnd(.24, .4)), { roll:rnd(-.5, .5), level:.1, layer:LAYER.flake[i], p:[name === 'plaster' ? .42 : 9, 9, colX, core] }));
      if (st > 2) { if (name === 'stone') this.plates(o, st, hw, y-B.y0, T, col); T.m.push(put(MK.wall, 0, 0, hw*1.12, hh, { level:.05, layer:pick(LAYER.breach), p:[st > 3 ? .09 : .17, st > 3 ? .40 : 9, colX, core], pin:true })); for (let i = 0; i < 2; i++) T.m.push(put(MK.wall, (i ? 1 : -1)*hw*rnd(.8, 1.15), rnd(-.1, .4)*lim, rnd(.18, .30), rnd(.18, .28), { roll:R()*6, level:.12, layer:LAYER.flake[i+1], p:[.4, 9, 999, core] })); }
      if (st > 1) for (let i = 0; i < st-1; i++) { const s = rnd(.5, .85)+st*.08; T.m.push(put(MK.crack, (i%2 ? 1 : -1)*hw*rnd(.35, .9), hh*.6+s*.55, s, s, { roll:Math.PI/2+rnd(-.45, .45)+(i%2 ? -.25 : .25), level:.35+st*.13, layer:LAYER.long })); }
      const n = [0, 3, 13, 24, 34][st]; this.bits.burst(M.bit, n, p[0], y, p[1], nx, 0, nz, hw*1.7, hh*1.6, 1.2+st*.4, col, { size:1+st*.22 }); if (st > 2) this.bits.burst('brick', st > 3 ? 9 : 2, p[0], y, p[1], nx, 0, nz, hw*1.2, hh, 1.3, CORE[core].c, { size:st > 3 ? 1 : .6, real:true }); F.emit('dust', p[0]+nx*.35, y, p[1]+nz*.35, 3+st*6, [nx*1.4, .5, nz*1.4], .8+st*.25, { c:F0, size:.6+st*.16, w:hw*1.4, h:.8, life:1+st*.25, o:1.1 }); if (st > 1) g.after(.45, () => this.spill(p[0]+nx*.55, B.y0+base+.1, p[1]+nz*.55, .35+st*.22, 1, col));
    }
    if (st > 1) T.log = this.note({ what:'wall', mat:name, x:p[0], y, z:p[1], nx, nz, k:[0,.1,.3,.55,.8][st], r:10+st*12, value:Math.round(PRICE[name]*hw*hh*4*[0,.3,1,2.2,5][st]+st*90), B, shop:this.shopAt(B, p[0], p[1]), by, kind:'tear', st, w:hw, h:hh, tear:T }, T.log);
  }
  /** stone plates come off their mortar along the joints of the facade shader */
  plates(o, st, hw, y, T, col) {
    const { B, f, t } = o, p = on(f, t), nx = p[2], nz = p[3], big = B.seed%2 === 0, sx = big ? .8 : .6, sy = big ? .4 : .3, half = B.seed%3 !== 0, X0 = p[0]*nz-p[1]*nx; let n = 0; for (let j = Math.floor((y-.5)/sy); j <= Math.floor((y+.55+st*.12)/sy); j++) { if (j < 0) continue; const off = half ? .5*(((j%2)+2)%2) : 0; for (let i = Math.floor((X0-hw)/sx+off); i <= Math.floor((X0+hw)/sx+off); i++) { const cx = (i-off+.5)*sx, d = Math.hypot((cx-X0)/hw, ((j+.5)*sy-y)/.7); if (d > .62+R()*.5 || n > 8) continue; n++; const u = cx-X0, x = p[0]+nz*u, z = p[1]-nx*u, Y = B.y0+(j+.5)*sy; T.m.push(this.marks.add(MK.plate, { x, y:Y, z, nx, ny:0, nz, w:sx/2, h:sy/2, level:0, p:[.02, 9, 999, 5], col })); this.bits.one('stone', x+nx*.08, Y, z+nz*.08, nx*rnd(.4, 1.6), rnd(-.2, .6), nz*rnd(.4, 1.6), sx*rnd(.5, 1), sy*rnd(.6, 1), .03, [.78,.72,.61], this.bits.below(x+nx*.4, Y, z+nz*.4), true); } }
  }
  /** a pressure wave: panes around break, nearest first */
  blast(x, y, z, r, e, by) {
    const g = this.g, L = []; for (const E of g.facades.near) { const B = E.B; if (Math.hypot(Math.max(B.bb[0]-x, 0, x-B.bb[2]), Math.max(B.bb[1]-z, 0, z-B.bb[3])) > r) continue; for (const f of this.plan(B).F) { if (!f.cols) continue; for (let c = 0; c < f.cols; c++) { const p = on(f, (c+.5)*f.W), d2 = dist2(p[0], p[1], x, z); if (d2 > r*r || (x-p[0])*p[2]+(z-p[1])*p[3] < 0) continue; for (let k = 0; k < f.cells.length/4/f.cols; k++) { const yk = k ? B.gf+(k-1)*B.fh : 0, d = Math.sqrt(d2+(B.y0+yk+1.5-y)**2); if (d > r) break; L.push([d, B, f, c, k, yk]); } } } }
    L.sort((a, b) => a[0]-b[0]); let n = 0; for (const [d, B, f, c, k, yk] of L) { const j = e/(d*d+1); if (j < 6 || n > (this.low ? 14 : 30)) break; const o = { B, f, t:(c+.5)*f.W, y:yk+1.4 }; this.bay(o); if (o.tile < 0 || !k && this.gateOf(o)) continue; this.rects(o).slice().forEach((q, i) => { if (q[3]-q[1] < .1) return; const p = this.paneOf(o, q, i); n++; this.glass(p, { x:p.x, y:p.y, z:p.z, dx:0, dy:0, dz:0, e:j*4*p.w*p.h, kind:'blast', by }); }); }
    for (const G of g.buildings.gates) { const d = Math.sqrt(dist2(G.x, G.z, x, z)); if (d < r && !G.open) this.dentFront(G, 3, 24*e/(d*d+1), by, { v:{ x:G.x, y:G.y, z:G.z, model:{ wid:3 } } }); }
  }
  // ------------------------------------------------------------------------------------------ what it leads to
  alarm(u, x, y, z) { const g = this.g, key = 'dmg'+(u?.u?.id ?? Math.round(x)); this.bells ||= new Map(); if (this.bells.has(key) || this.bells.size > 2) return; this.bells.set(key, 1); g.sound.event('alarm', { key, on:true, x, y, z, k:.7 }); g.after(26+R()*16, () => { g.sound.event('alarm', { key, on:false }); this.bells.delete(key); }); }
  /** keeps a damage for the day and tells the others once. o.kind: pane crack chip tear dent front part */
  note(o, was) {
    const g = this.g; o.by ??= null; let L = was; if (L) { L.k = Math.max(L.k, o.k); L.value = Math.max(L.value, o.value); Object.assign(L, { what:o.what, kind:o.kind, st:o.st }); } else if (!o.quiet) { L = { ...o, id:++this.n, t:g.time, state:'fresh' }; this.log.push(L); if (this.log.length > 160) this.log.shift(); }
    const P = this.pend.find(P => P.by === o.by && dist2(P.x, P.z, o.x, o.z) < 49); if (P) { P.value += o.value; if (o.k > P.k) Object.assign(P, { what:o.what, mat:o.mat, k:o.k, r:Math.max(P.r, o.r), shop:o.shop || P.shop, B:o.B, x:o.x, y:o.y, z:o.z, id:L?.id }); } else this.pend.push({ what:o.what, mat:o.mat, x:o.x, y:o.y, z:o.z, k:o.k, r:o.r, value:o.value, B:o.B, shop:o.shop, by:o.by, cause:o.cause, id:L?.id, at:g.time+.22 }); return L;
  }
  flush() {
    const g = this.g; for (let i = 0; i < this.pend.length; i++) { const P = this.pend[i]; if (g.time < P.at) continue; this.pend.splice(i--, 1); if (P.what === 'wall' && P.k < .12 && g.time < (this.quiet || 0)) continue; this.quiet = g.time+2; const who = P.by === undefined ? null : P.by;
      g.emit('event', { kind:'break', x:P.x, y:P.y, z:P.z, k:P.k, r:P.r, who, to:null, what:P.what, tags:['broken', P.mat, ...(P.shop ? ['shop'] : [])], by:P.cause || null, mat:P.mat, value:P.value, B:P.B, shop:P.shop || null, id:P.id }); if (P.k > .2) g.people?.stim('crash', P.x, P.z, P.r, who === 'player' ? g.player : null, P.k*3); if (who === 'player' && P.value > 200) g.emit('crime', { kind:'vandal', x:P.x, z:P.z, by:'player', value:P.value }); }
  }
  /** open damages around a point, nearest first: { what, state:'fresh|taped|boarded', shop, value, t, x, y, z, k } */
  near(x, z, r = 8) { return this.log.filter(q => dist2(q.x, q.z, x, z) < r*r).sort((a, b) => dist2(a.x, a.z, x, z)-dist2(b.x, b.z, x, z)); }
  clean(x, z, r = 3) { let n = this.bits.sweep(x, z, r); this.floor = (this.floor || []).filter(f => { if (dist2(f.x, f.z, x, z) > r*r) return true; if (this.marks.ok(f.m)) { this.marks.fade(f.m); n += 12; } return false; }); return n; }
  update(dt) { this.marks.update(dt); this.bits.update(dt); if (this.pend.length) this.flush(); }
}
