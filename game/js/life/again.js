// Meeting again: ten people whom the player helped, paid back, robbed or hit go on living. Same face, same name, same work and home; minutes or days later one of them comes along, most likely round the place where it happened or
// where he works, knows the player and says so; what he feels decides what follows. Saved in save.d.met: a small record each, no more. Rows: MEET in data/company.js, words: ag_* in data/dialogue/company.js
import { goTo } from '../combat/brains.js';
import { MEET } from '../../data/company.js';
import { clamp, dist2 } from '../core/util.js';
const R = Math.random, MAX = 10, WAIT = 400, PAUSE = 260, now = () => Math.round(Date.now()/1000), num = (v, n = 3) => typeof v === 'number' ? +v.toFixed(n) : Array.isArray(v) ? v.map(q => num(q, n)) : v ?? null;

export class Again {
  constructor(g) { this.g = g; g.again = this; this.L = null; this.p = null; this.wt = 0; this.free = 120; this.step = (p, dt) => this.come(p, dt); this.stats = { kept:0, met:0, said:0 }; g.on('event', e => { if (e.who === 'player' && MEET[e.kind] && e.to && e.to !== 'player') this.keep(e.kind, e.to); }); }
  get T() { return this.g.people.time; }
  /** the records are part of the saved game */
  get list() { const d = this.g.missions?.save?.d; if (!d) return this.L ||= []; if (d.met !== this.L) this.L = Array.isArray(d.met) ? d.met : d.met = []; return this.L; }
  // ------------------------------------------------------------------ who is remembered
  keep(kind, p) {
    if (!p.av || !p.k || p.mission || p.scene || p.job || p.crowd !== undefined || p.home) return; const w = MEET[kind][0], L = this.list, id = p.cid ?? p.id; let r = p.rec || null; if (!p.alive) { const i = L.indexOf(r); if (i >= 0) L.splice(i, 1); return; } if (!r && Math.abs(w) < .35) return;
    if (!r) { const m = this.g.minds?.of(p)?.life; r = p.rec = { cid:id, av:p.av.id, k:{ girth:num(p.k.girth, 4), tone:num(p.k.tone), tint:num(p.k.tint), seed:num(p.k.seed, 5) }, s:num(p.s), n:p.name, tm:[num(p.temper), num(p.courage), num(p.curious)], w:0, kind, wx:num(m?.work?.x, 0), wz:num(m?.work?.z, 0), c:0 }; L.unshift(r); this.stats.kept++; if (L.length > MAX) { let j = 1; for (let i = 1; i < L.length; i++) if (Math.abs(L[i].w) <= Math.abs(L[j].w)) j = i; L.splice(j, 1); } }
    if (Math.abs(w) >= Math.abs(MEET[r.kind]?.[0] || 0)*.8 || Math.sign(w) !== Math.sign(r.w)) r.kind = kind; r.w = num(clamp(r.w+w, -1, 1)); r.x = Math.round(p.x); r.z = Math.round(p.z); r.t = now(); r.c++;
  }
  // ------------------------------------------------------------------ he comes along
  /** people.js asks when it puts somebody into the street who walks alone: { av, o } or null */
  next(x, z) {
    if (this.p || this.T < this.free || this.g.missions?.busy || !this.list.length) return null; const t = now(), P = this.g.people; let b = null, bs = .55; for (const r of this.L) { if (t-r.t < WAIT || r.on) continue; const d = Math.min(dist2(r.x, r.z, x, z), r.wx === null ? 1e9 : dist2(r.wx, r.wz, x, z)), s = (d < 500*500 ? 1 : .35)*(.4+R())*(.5+Math.abs(r.w)); if (s > bs) { bs = s; b = r; } } if (!b) { this.free = this.T+20; return null; }
    const av = P.B.ready?.find(a => a.id === b.av); if (!av) { this.free = this.T+20; return null; } const me = this.g.player, o = { k:{ ...b.k }, s:b.s, name:b.n, temper:b.tm[0], courage:b.tm[1], curious:b.tm[2], cid:b.cid, rec:b, likes:b.w*.8, goal:{ get x() { return me.pos.x; }, get z() { return me.pos.z; }, on:true } }; return { av, o };
  }
  born(p) { this.p = p; this.at = 0; this.t0 = this.T; this.stats.met++; }
  // ------------------------------------------------------------------ and says so
  update(dt) {
    if ((this.wt -= dt) > 0) return; this.wt = .25; const p = this.p, T = this.T; if (!p) return; const g = this.g, W = g.present, P = g.player, r = p.rec; if (p.gone || !p.alive || p.rag || T-this.t0 > 200) { this.done(p); return; } if (p.brain && p.brain !== this.step || p.busy > T || P.car || !P.alive || g.missions?.busy || !W) return;
    const d = Math.sqrt(p.d2); if (this.at === 0 && d < 16 && this.sees(p)) { this.at = 1; p.lookAt(P.pos.x, P.pos.y+1.5, P.pos.z, 2.5); } if (this.at !== 1 || !(p.meT > W.T) && !W.may(p, 90)) return; const shy = r.w < -.3 && p.courage < .4; if (!shy && d > 2.3 && !p.brain && p.state === 'walk' && !p.edge?.t && this.sees(p)) { p.own = 'again'; p.brain = this.step; p.state = 'watch'; p.until = 1e9; this.ct = T+13; return; } if (d > (shy ? 8 : p.brain ? 2.3 : 4.3) || !this.sees(p)) return; this.back(p); if (shy) { this.say(p, r, true); g.after(1.4, () => { if (!p.gone && !p.rag && p.alive) g.people.flee(p, P.pos, 3.5); }); return; } W.turn(p, W.me, 3); if (W.face(p, W.me) < .95) this.say(p, r);
  }
  /** the last steps he leaves his way and comes over; if the other one is gone, he goes on */
  come(p, dt) { const P = this.g.player; if (this.p !== p || p.rag || P.car || p.d2 > 400 || this.T > this.ct) { this.back(p); return; } goTo(this.g.combat, p, P.pos.x, P.pos.z, Math.max(1.15, p.v0)*1.15, dt, 1.7); }
  back(p) { if (p.brain !== this.step) return; p.brain = p.own = null; p.edge = p.nxE = null; if (p.state === 'watch') { p.state = 'walk'; p.until = 0; } }
  sees(p) { const W = this.g.present; return W.face(p, W.me) < 1.25 || Math.sqrt(p.d2) < 2.4; }
  say(p, r, shy) {
    const g = this.g, L = g.life, W = g.present, k = MEET[r.kind]?.[1] || 'ag_good', s = shy ? L.say(p, k, 0, 'player') : W.tell(p, 'player', k); if (!s) return; this.stats.said++; W.bind(p, s+7, false); const good = r.w > 0; p.goal = null; this.done(p); r.t = now(); r.met = (r.met || 0)+1;
    if (!shy) g.after(s*.4, () => { if (!p.gone && !p.rag && p.state !== 'flee') p.gesture(good ? 'wave_1' : 'point', { mask:'upper', fade:.25, once:true }); }); if (!good && !shy && p.temper > .55) g.after(s+2.5, () => { if (!p.gone && !p.rag && !p.brain && p.alive && p.d2 < 40) L.act(p, p.temper > .8 ? 'insult' : 'complain', 'player'); }); else if (good && r.w > .75 && p.courage > .45) g.after(s+1.4, () => { if (!p.gone && !p.rag && !p.brain && p.d2 < 9) L.act(p, 'thank', 'player'); });
  }
  done(p) { this.back(p); if (p.goal?.on) p.goal = null; this.p = null; this.free = this.T+PAUSE; }
}
