// Somebody lies on the ground: those who stand close kneel down beside, call for help and keep the others away; medics come running.
import { AID } from '../../data/rally.js';
import { lang } from '../core/i18n.js';
import { FS } from './far.js';
import { OFF, RUN } from './flow.js';
import { CAMP } from './crowd.js';
import { MV } from './moves.js';
const rnd = Math.random;
export class Aid {
  constructor(r) { this.r = r; this.g = r.g; this.L = []; this.t = 0; this.Q = { i:new Int32Array(512), d:new Float32Array(512) }; this.g.on('harm', e => { const p = e.p; if (r.on && (p.rag || p.state === 'down') && r.crowd.near2(p.x, p.z)) this.add(p); }); }
  clear() { this.L.length = 0; }
  add(p) { for (const q of this.L) if (q.p === p) return; if (this.L.length < 5) this.L.push({ p, t:this.r.crowd.t, who:[], med:0, say:0, x:0, z:0 }); }
  /** the nearest free person of a camp who is not busy */
  pick(x, z, r, ok) { const C = this.r.crowd, Q = this.Q, n = C.find(x, z, r, Q); let b = -1, bd = 1e9; for (let i = 0; i < n; i++) { const a = Q.i[i]; if (C.busy[a] > C.t || C.st[a] === OFF || C.st[a] === RUN && Q.d[i] > 9 || !ok(a)) continue; const w = Q.d[i]+C.F[a*FS+10]*3; if (w < bd) { bd = w; b = a; } } return b; }
  /** the nearest medic, wherever that is */
  medic(x, z) { const C = this.r.crowd; let b = -1, bd = 1e9; for (let a = C.n0; a < C.n; a++) if (C.camp[a] === CAMP.HELP && C.st[a] !== OFF && !(C.busy[a] > C.t)) { const d = (C.px(a)-x)**2+(C.pz(a)-z)**2; if (d < bd) { bd = d; b = a; } } return bd < 260*260 ? b : -1; }
  update(dt) {
    if (!this.L.length || (this.t -= dt) > 0) return; this.t = .25; const C = this.r.crowd, g = this.g, T = C.t; for (let i = this.L.length-1; i >= 0; i--) {
      const q = this.L[i], p = q.p, age = T-q.t; if (p.gone || p.state !== 'down' && age > 3 || age > 90) { for (const a of q.who) { C.busy[a] = 0; C.flow.home(a); } this.L.splice(i, 1); continue; } const x = p.x, z = p.z;
      if (age > 1.3 && q.who.length < 3 && rnd() < .5) { const a = this.pick(x, z, 9, a => C.camp[a] < 2); if (a >= 0) { const k = q.who.length, w = k*2.1+q.t, X = x+Math.sin(w)*.66, Z = z+Math.cos(w)*.66; q.who.push(a); C.drop(a); C.flow.send(a, X, Z, Math.atan2(x-X, z-Z), MV.kneel+1, 70-age, true); } }
      if (age > 5 && q.med < 2) { const a = this.medic(x, z); if (a >= 0) { const w = q.t+1.05+q.med*3.1, X = x+Math.sin(w)*.72, Z = z+Math.cos(w)*.72; q.med++; q.who.push(a); C.flow.send(a, X, Z, Math.atan2(x-X, z-Z), MV.kneel+1, 45, true); } else q.med = 9; }
      if (T > q.say) for (const f of C.full) if (q.who.includes(f.crowd) && f.say < g.people.time) { q.say = T+3.5+rnd()*4; const L = AID[Math.floor(rnd()*AID.length)]; f.speak(L[lang() === 'en' ? 1 : 0]); break; }
      if (age > 50 && p.alive && p.state === 'down' && p.frozen) { p.hp = Math.max(p.hp, 40); g.people.rise(p); p.wound = false; }
    }
  }
}
