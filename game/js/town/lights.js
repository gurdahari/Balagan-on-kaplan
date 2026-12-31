// What follows from the traffic lights: the player drives through red and a patrol car or a camera sees it; somebody crosses at red and is told off by those who wait; the light of the next junction on the small map.
import { FINE, TEXT, NEXT } from '../../data/signals.js';
import { dist2 } from '../core/util.js';
const R = Math.random, any = L => L[Math.floor(R()*L.length)], A = {}, COL = ['#23d16a', '#ffae1f', '#ff3b30'];
export class Lights {
  constructor(g) { this.g = g; this.t = this.tp = 0; this.l = null; this.s = 0; this.red = 0; this.done = 0; this.last = -999; this.told = 0; this.foot = 0; this.fast = 0; this.next = null; }
  /** the street the player drives on, in his direction, and the next light straight ahead */
  find(c) {
    const G = this.g.graph, v = c.v; let b = null, bd = 9, bs = 0; for (const l of G.near(c.x, c.z, 24)) { const p = G.project(l, c.x, c.z); if (p.d > l.w/2+Math.abs(l.mid)+1.5 || Math.abs(p.y-c.y) > 3) continue; const a = G.at(l, p.s, 0, A), al = a.dx*v.fx+a.dz*v.fz; if (al < .5) continue; const d = Math.abs(p.o-l.mid)+(1-al)*8; if (d < bd) { bd = d; b = l; bs = p.s; } }
    if (b !== this.l) { this.l = b; this.s = 1e9; this.red = 0; } let l = b, way = b ? b.len-bs : 0; for (let k = 0; k < 9 && l && l.sig < 0 && way < NEXT.far; k++) { const e = G.at(l, l.len, 0, A), y = e.yaw; let n = null, w = .7; for (const q of l.next) { const d = Math.abs(Math.atan2(Math.sin(G.at(q, 1, 0, A).yaw-y), Math.cos(A.yaw-y))); if (d < w) { w = d; n = q; } } l = n; if (l) way += l.len; } this.next = l && l.sig >= 0 && way < NEXT.far ? l : null;
  }
  update(dt) {
    const g = this.g, P = g.player, c = P?.car, G = g.graph; if (!P || dt <= 0) return; if ((this.tp -= dt) <= 0) { this.tp = .35; this.kerb(c); }
    if (!c?.v) { this.l = this.next = null; return; } if ((this.t -= dt) <= 0) { this.t = .2; this.find(c); } const l = this.l; if (!l || l.sig < 0) return;
    if (c.v.speed > l.v+FINE.over && !c.siren && !/bicycle/.test(c.type)) { if ((this.fast += dt) > 1.2) { this.fast = -20; if (g.police?.watch(c.x, c.z)) this.offence(l, c, true); } } else this.fast = Math.min(0, this.fast+dt);
    this.red = G.light(l) === 2 ? this.red+dt : 0; const line = (l.stop || l.len-3)+2.5, s = G.project(l, c.x, c.z).s+c.v.model.len/2, was = this.s; this.s = s; if (was < line && s >= line && was > line-6 && this.red > .8 && c.v.speed > 1.5 && !c.siren) this.offence(l, c);
  }
  /** through red, or much too fast. A camera takes a picture, a patrol car writes a fine; whoever does it again under their eyes is followed */
  offence(l, c, speed) {
    const g = this.g, G = g.graph, T = g.time, name = G.names[l.name], again = T-this.last < FINE.again; if (T-this.done < 6 || g.missions?.quiet) return; this.done = T; g.emit('event', { kind:speed ? 'speeding' : 'redlight', x:c.x, z:c.z, who:'player', k:.5, r:24, tags:['traffic'] });
    if (g.police?.watch(c.x, c.z)) { this.last = T; if (again || g.heat.level || c.v.speed > FINE.fast) { g.heat.add(FINE.heat, speed ? 'speed' : 'red', c.x, c.z); return; } this.fine(speed ? TEXT.speed : TEXT.cop, name); return; }
    if (!G.sig[l.sig].cam || /bicycle|ebike|escooter/.test(c.type)) return; g.sound.play('camera_shutter', { vol:.55 }); g.missions?.panel?.flash?.(); g.after(.35, () => g.sound.play('camera_shutter', { vol:.45, rate:1.1 })); this.fine(TEXT.red, name);
  }
  fine(L, name) { const g = this.g, [he, en] = any(L), f = (s, n) => s.replace('{street}', n || ''); g.after(FINE.wait[0]+R()*(FINE.wait[1]-FINE.wait[0]), () => { g.missions?.pay?.(-Math.min(g.player.money || 0, FINE.red), TEXT.what); g.missions?.sms?.(TEXT.from, { he:f(he, name?.[0]), en:f(en, name?.[1] || name?.[0]) }); }); }
  // ------------------------------------------------------------------ at the kerb
  /** who crosses at red? One of those who wait says something, the other one has an answer */
  kerb(c) {
    const g = this.g, G = g.graph, T = g.time, L = g.people.near, P = g.player.pos; for (const p of L) { const E = p.edge; if (!E?.t || E === p.seenE) continue; p.seenE = E; if (!(E.s >= 0) || G.canWalk(E.src) || p.state === 'flee' || p.own || (p.x-E.x)*E.dx+(p.z-E.z)*E.dz > 3) continue; if (T < this.told || p.d2 > 20*20 || R() > .6) continue; const q = this.waits(p.x, p.z, p); if (!q) continue; this.told = T+24; q.lookAt?.(p.x, (p.y ?? 0)+1.4, p.z, 2.6); if (q.bark('jay') && R() < .6) g.after(2.4, () => { if (p.alive && !p.gone && !p.rag) p.bark('jay_back'); }); }
    if (c || !g.signals?.cross) { this.foot = 0; return; } const on = this.crossing(P.x, P.z); if (!on) { this.foot = 0; return; } if (this.foot === on) return; this.foot = on; if (G.man(on.sig, on.ph === 0 ? 1 : 2) !== 0 || T < this.told || R() > .55) return; const q = this.waits(P.x, P.z, null); if (!q) return; this.told = T+40; q.lookAt?.(P.x, P.y+1.5, P.z, 3); q.bark('jay');
  }
  /** somebody within earshot who stands at the kerb and is not in the same company */
  waits(x, z, p) { let b = null, bd = 9*9; for (const q of this.g.people.near) { if (q === p || !(q.wait > .4) || q.go || q.own || p?.co && q.co === p.co || q.state === 'flee' || !q.alive) continue; const d = dist2(q.x, q.z, x, z); if (d < bd) { bd = d; b = q; } } return b; }
  /** the crossing with lights on which somebody at (x, z) stands on the road */
  crossing(x, z) { const G = this.g.graph; for (const c of this.g.signals.cross) { const a = G.pn[c.a]; if (dist2(a.x, a.z, x, z) > 40*40) continue; const b = G.pn[c.b], L = Math.hypot(b.x-a.x, b.z-a.z) || 1, ux = (b.x-a.x)/L, uz = (b.z-a.z)/L, s = (x-a.x)*ux+(z-a.z)*uz; if (s > 1.6 && s < L-1.6 && Math.abs((x-a.x)*uz-(z-a.z)*ux) < 2.4) return c; } return null; }
  // ------------------------------------------------------------------ small map
  /** a small light at the next junction, as the driver will see it */
  draw(x, at, W, H) {
    const l = this.next; if (!l) return; const G = this.g.graph, e = G.at(l, l.len, 0, A), [X, Y] = at(e.x, e.z); if (X < 14 || X > W-14 || Y < 22 || Y > H-22) return; const s = G.signal(l), on = Math.floor(G.time*2)%2 === 0, lit = [s === 0 || s === 3 && on, s === 1 || s === 4, s === 2 || s === 4];
    x.fillStyle = '#14110d'; x.strokeStyle = '#fff'; x.lineWidth = 2; x.beginPath(); x.roundRect(X-8, Y-20, 16, 40, 5); x.fill(); x.stroke(); for (let i = 0; i < 3; i++) { x.fillStyle = lit[i] ? COL[i] : '#3a3732'; x.beginPath(); x.arc(X, Y+12-i*12, lit[i] ? 5.4 : 4, 0, 7); x.fill(); }
  }
}
