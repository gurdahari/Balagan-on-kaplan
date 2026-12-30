// Events: turns names like 'hit.bat.glass' into sound with the table in data/sound.js. Also hears the physics, steps and the events of the game.
import { clamp } from '../core/util.js';
import { EVENTS, GROUND, MADE } from '../../data/sound.js';
const FAST = 1/340, SOFT = { grass:1, gravel:1 };
export class Events {
  constructor(A) { this.A = A; this.memo = new Map(); this.st = new Map(); this.keyed = new Map(); this.miss = new Set(); this.pair = new Map(); }
  /** entry for a name; unknown last parts are dropped until something fits */
  find(name) { let e = this.memo.get(name); if (e !== undefined) return e; let n = name; while (!(e = EVENTS[n])) { const i = n.lastIndexOf('.'); if (i < 0) { e = null; if (!this.miss.has(name)) { this.miss.add(name); console.warn('sound event without entry:', name); } break; } n = n.slice(0, i); } if (e) e.n ??= n; this.memo.set(name, e); return e; }
  state(e) { let s = this.st.get(e.n); if (!s) this.st.set(e.n, s = { t:-9, last:-1, on:0 }); return s; }
  pick(e, s, L) { let i = Math.floor(Math.random()*L.length); if (L.length > 1 && i === s.last) i = (i+1)%L.length; s.last = i; return L[i]; }
  /** o: x,y,z (left out = at the player's ear), k 0..1, vol, rate, delay, sex, id; running sounds: key, on */
  fire(name, o = {}, deep = 0) {
    const A = this.A; if (!A.ready || A.asleep) return; const e = this.find(name); if (!e) return; if (e.loop) { this.run(e, name, o); return; } const S = this.state(e), now = A.ctx.currentTime; if (e.gap && now+(o.delay || 0)-S.t < e.gap || e.max && S.on >= e.max) return;
    const k = clamp(o.k ?? 1), P = A.space, here = o.x === undefined, d = here ? 0 : P.dist(o.x, o.y ?? P.y, o.z); let L = e.s || (o.sex === 'f' ? e.f : e.m) || e.m, vol = (e.v ?? 1)*(e.kv === undefined ? 1 : e.kv+(1-e.kv)*k)*(o.vol ?? 1), ref = e.d || 5, far = false; if (!L) return;
    if (e.far && d > e.far[1]) { L = e.far[0]; ref *= 1.5; far = true; } const n = o.id !== undefined && !e.s ? L[Math.abs(o.id*7+(S.last = S.last+1 & 1))%L.length] : this.pick(e, S, L), loud = here ? vol : vol*P.fall(o.x, o.y ?? P.y, o.z, ref, e.r || 1.1); if (loud < .004) return; if (!here && d > 9) { const q = P.look(o.x, o.y ?? P.y, o.z); vol *= q.dim; }
    S.t = now+(o.delay || 0); S.on++; const rate = (o.rate || 1)*(1+(e.kp || 0)*k)*(1+(Math.random()*2-1)*(e.p || 0)), late = here || d < 26 ? 0 : Math.min(1.6, d*FAST);
    A.play(n, { vol, rate, x:o.x, y:o.y ?? P.y, z:o.z, ref, roll:e.r || 1.1, delay:(o.delay || 0)+late, bus:e.bus || 'world', echo:e.echo || 0, pri:e.pri ?? 4, ev:n, end:() => { S.on--; } });
    if (e.and && deep < 2 && !far && d < 45) for (const [m, v, t] of e.and) this.fire(m, { ...o, vol:(o.vol ?? 1)*v, delay:(o.delay || 0)+t }, deep+1); if (e.duck && loud > .12) A.duck(e.duck[0]*clamp(loud*1.4), e.duck[1], e.bus || 'world'); if (e.ears && d < e.ears) A.ears((1-d/e.ears)*.95);
  }
  /** running sounds: one per key */
  run(e, name, o) {
    const A = this.A, id = name+'|'+(typeof o.key === 'object' && o.key ? (o.key.sid ??= ++this.sid) : o.key ?? ''), q = this.keyed.get(id), k = clamp(o.k ?? 1); if (o.on === false) { if (q) { q.h.stop(.25); q.h2?.stop(.25); this.keyed.delete(id); } return; } const v = (e.v ?? 1)*(o.vol ?? 1), a = e.mix ? v*Math.sqrt(1-k) : v*(e.kv === undefined ? k : e.kv+(1-e.kv)*k), r = (o.rate || 1)*(e.kr ? e.kr[0]+(e.kr[1]-e.kr[0])*k : 1);
    if (!q || q.h.dead) { const S = this.state(e), at = { x:o.x, y:o.y ?? A.space.y, z:o.z, ref:e.d || 5, roll:e.r || 1.1, bus:e.bus || 'world', echo:e.echo || 0, rate:r, fade:.05, offset:o.x === undefined || /taser|heart|alarm/.test(name) ? A.idx[e.s[0]]?.loopStart || 0 : undefined }; this.keyed.set(id, { t:A.ctx.currentTime, h:A.loop(this.pick(e, S, e.s), { ...at, vol:a }), h2:e.mix ? A.loop(e.mix, { ...at, vol:v*Math.sqrt(k) }) : null }); return; }
    q.t = A.ctx.currentTime; q.h.vol(a); q.h2?.vol(v*Math.sqrt(k)); if (o.x !== undefined) { q.h.at(o.x, o.y ?? q.h.y, o.z); q.h2?.at(o.x, o.y ?? q.h.y, o.z); } if (o.rate || e.kr) q.h.rate(r);
  }
  sid = 0;
  /** ends every running event (new game, home screen) */
  hush() { for (const q of this.keyed.values()) { q.h.stop(.2); q.h2?.stop(.2); } this.keyed.clear(); }

  // ------------------------------------------------------------------ the game
  attach(g) {
    this.g = g; g.phys.heard = h => this.heard(h); const on = (e, f) => g.on(e, f), at = (n, x, z, y = 1, k, o) => this.fire(n, { x, y:g.city.T(x, z)+y, z, k, ...o });
    on('crash', (c, e) => this.crash(c, e)); on('smash', (kind, x, z, v) => { this.last = { x, z, t:g.time }; });
    on('stun', e => this.fire('boom.stun', { ...e, y:e.y ?? g.city.T(e.x, e.z)+.3 })); on('jet', e => this.fire('jet', { ...e, key:e.id ?? 'jet' })); on('fire', e => this.fire('fire', { ...e, key:e.id ?? 'fire' })); on('bang', e => this.fire('bang', e));
    on('hurt', d => { if (d > 6) this.fire('voice.pain', { sex:'m', id:3, k:clamp(d/40), vol:.7 }); });
  }
  /** a vehicle has hit something hard; e.dv = change of speed in m/s, e.o = the other collider */
  crash(c, e) {
    const o = e.o?.parent?.()?.userData, what = o?.car ? 'car' : o?.rag || o?.player ? 'body' : e.o?.item ? this.stuff(e.o.item) : 'stone', big = e.dv > 5.2, k = clamp((e.dv-.35)/(big ? 12 : 5)); if (e.dv < .45) return;
    this.fire(e.dv < 1.5 && what !== 'body' ? 'impact.car.light' : `impact.car.${what === 'metal' && big ? 'stone' : what}${big && what !== 'body' ? '.big' : ''}`, { x:e.px ?? e.x, y:e.py ?? e.y, z:e.pz ?? e.z, k });
    if (e.dv > 7) this.fire('glass.break', { x:e.x, y:e.y+.6, z:e.z, k:clamp(e.dv/14), delay:.05 }); if (e.dv > 8 && c.v?.model && !(c.alarmT > this.g.time) && c !== this.g.player.car && !c.ai && Math.random() < .5) this.alarm(c);
  }
  /** parked cars cry for a while */
  alarm(c, s = 14) { c.alarmT = this.g.time+s; this.fire('alarm', { key:c, on:true, x:c.x, y:c.y+.8, z:c.z }); this.g.after(s, () => this.fire('alarm', { key:c, on:false })); }
  stuff(it) { const n = String(typeof it === 'string' ? it : it?.o?.brk || it?.o?.K?.name || it?.brk || it?.name || it?.kind || ''); if (MADE[n]) return MADE[n]; for (const k in MADE) if (n.toLowerCase().includes(k)) return MADE[k]; return 'stone'; }
  /** contacts of loose things and falling bodies; vehicles come through crash(). Bodies say what they are made of in userData.mat */
  heard(hits) {
    if (!hits.length || !this.A.ready) return; const now = this.A.ctx.currentTime; let n = 0;
    for (const [a, b, f] of hits) {
      const A = a.parent(), B = b.parent(), u = A?.userData, w = B?.userData; if (u?.car || w?.car) continue; const M = this.mat(u), N = this.mat(w); if (!M && !N) continue; const P = M ? A : B, m = Math.max(.4, P.mass()), dv = f/120/m; if (dv < .7 || n > 3) continue; const id = P.handle; if (now-(this.pair.get(id) || -9) < .11) continue; if (this.pair.size > 200) this.pair.clear(); this.pair.set(id, now); n++;
      const p = P.translation(); this.fire(M && N ? `impact.${M}.${N}` : `impact.${M || N}`, { x:p.x, y:p.y, z:p.z, k:clamp(dv/7)*clamp(.45+m/30) });
    }
  }
  mat(u) { return !u || u.player ? null : u.rag ? 'body' : u.mat || (u.kind ? (this.kinds[u.kind] ??= this.stuff(u.kind)) : null); }
  kinds = {};
  /** one step of a person or of the hero; run 0..1 */
  step(x, y, z, run, own) {
    const g = this.g, s = g.ground.surface(x, z); let n = GROUND[s] || 'asphalt'; if (own && g.inside?.k > .5) n = 'tile'; const wet = g.sky.wet > .35 && n !== 'grass' && !(g.inside?.k > .5);
    this.fire(`step.${n}${run > .5 ? '.run' : ''}`, { x, y:y+.05, z, vol:own ? 1 : .8 }); if (wet) this.fire(`step.wet${run > .5 ? '.run' : ''}`, { x, y:y+.05, z, vol:clamp(g.sky.wet)*(own ? 1 : .8) }); if (own && run > .5) this.fire('cloth', { vol:.5 });
  }
  /** steps of the nearest people, from the phase of their walk */
  steps() {
    const g = this.g; if (!g.people || g.player.car) return; let n = 0; const L = g.people.near, lim = g.R.preset === 'low' ? 3 : 6;
    for (let i = 0; i < L.length; i++) { const p = L[i]; if (!(p.d2 < 110) || p.ph === undefined) continue; const h = Math.floor(p.ph*2); if (h === p.sph) continue; const first = p.sph === undefined; p.sph = h; const v = p.v ?? 0; if (first || v < .5 || n >= lim || p.alive === false) continue; n++; this.step(p.x, p.y, p.z, v > 2.8 ? 1 : 0, false); }
  }
}
