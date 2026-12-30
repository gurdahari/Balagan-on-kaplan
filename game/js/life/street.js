// A street as numbers only: people with places, ties and things, without a body. The test uses it, and the game for everything that happens where the player is not.
import { Mind, tie } from './minds.js';
import { PLACES, STARTS, FURNITURE, GOODS, LOOKS, DOGS, ROLES } from '../../data/minds.js';
import { NOT } from '../../data/kaplan.js';
for (const f in FURNITURE) FURNITURE[f].set = new Set(FURNITURE[f][0].split(' '));
const LONG = 30, WIDE = 8, two = s => { const w = s.split(' '), L = []; for (let i = 0; i+1 < w.length; i += 2) L.push([w[i], +w[i+1]]); return L; };
/** what can begin in a street, and what in the middle of a rally */
const AWAY = STARTS.filter(s => !s.at), HERE = STARTS.filter(s => s.at === 'rally').concat(STARTS.filter(s => !s.at && !NOT.has(s.kind)).map(s => ({ ...s, w:s.w*.4 })));
let made = 0; const LIKE = /flagman|lover|driver|student|techie|tourist|neighbour/;
/** something that stands or lies somewhere */
export const stuff = (what, x, z, o) => ({ thing:true, id:'s'+(++made), what, x, z, gone:false, tags:(FURNITURE[what] || GOODS[what]).set, owner:null, ...o });

export class Street {
  constructor(id, r) {
    this.P = PLACES[id]; this.id = id; this.r = r; this.m = []; this.stuff = []; this.t = 0; this.ends = []; const P = this.P, seen = {}, looks = LOOKS.slice();
    for (const [role, n] of two(P.people)) for (let i = 0, k = Math.floor(n)+(r() < n%1 ? 1 : 0); i < k; i++) this.add(role, seen, looks);
    if (P.camp) { const F = P.figs.split(' '); for (let i = 0; i < 6; i++) { const f = F.splice(r()*F.length|0, 1)[0], old = ROLES['fig_'+f+'_old'] && r() < .5; this.add('fig_'+f+(old ? '_old' : ''), seen); } for (const m of this.m) if (!m.tags.has('police') && !m.tags.has('animal')) { const home = m.tags.has('camp') || r() < .7; if (home) m.tags.add('camp'); m.tags.add(home || r() < .7 ? P.camp : P.camp === 'for' ? 'against' : 'for'); } }
    for (const s of P.things.split(' ')) this.stuff.push(stuff(s, r()*LONG, r()*WIDE)); this.bind();
  }
  add(role, seen = {}, looks) {
    const r = this.r, he = ROLES[role]?.[0] || '', only = he[0] === '|' ? 'f' : he.endsWith('|') ? 'm' : null, m = new Mind(role, only || (r() < .5 ? 'm' : 'f'), r, { x:r()*LONG, z:r()*WIDE }); const n = seen[role] = (seen[role] || 0)+1; if ((role === 'passer' || n > 1 && LIKE.test(role)) && looks?.length) m.name = looks.splice(r()*looks.length|0, 1)[0]; else if (n > 1) m.nth = n; this.m.push(m);
    if (role === 'dogs') { const d = new Mind('dog', r() < .5 ? 'm' : 'f', r, { x:m.x+.8, z:m.z }), n = DOGS[r()*DOGS.length|0]; d.name = [n[0], n[1]]; d.owner = m; tie(m, d, 'pet'); this.m.push(d); } return m;
  }
  bind() {
    const r = this.r, by = k => this.m.filter(m => m.role === k), near = (a, b) => { b.x = a.x+.7+r()*.5; b.z = a.z+(r()-.5)*.6; }, L = [...by('lover'), ...by('bride')]; for (let i = 0; i+1 < L.length; i += 2) { const [a, b] = [L[i], L[i+1]]; if (a.sex === b.sex && r() < .8) b.sex = a.sex === 'm' ? 'f' : 'm'; tie(a, b, 'couple'); near(a, b); a.tags.delete('single'); b.tags.delete('single'); }
    const free = this.m.filter(m => /passer|student|techie|flagman|soldier|runner|pilates/.test(m.role)); for (let i = 0; i < 5 && free.length > 1; i++) { const a = free.splice(r()*free.length|0, 1)[0], b = free.splice(r()*free.length|0, 1)[0]; tie(a, b, i === 4 ? 'couple' : i === 3 ? 'family' : 'friend'); near(a, b); if (i === 4 && a.sex === b.sex && r() < .8) b.sex = a.sex === 'm' ? 'f' : 'm'; }
    const W = by('waiter'); if (W.length > 1) tie(W[0], W[1], 'colleague'); const C = by('carer'), G = by('grandpa'); if (C.length && G.length) { tie(C[0], G[0], 'family', .6); near(C[0], G[0]); }
    // not all strangers are strangers: some know each other by sight
    for (let i = 0; i < 6; i++) { const a = this.m[r()*this.m.length|0], b = this.m[r()*this.m.length|0]; if (a !== b && !a.ties.has(b.id)) { const v = (r()-.35)*.6; a.like(b, v); b.like(a, v); } }
  }
  // ---- what the minds ask of the world
  all(x, z, r, f) { for (let i = 0; i < this.m.length; i++) { const m = this.m[i]; if (m.out) continue; const d = Math.hypot(m.px-x, m.pz-z); if (d <= r) f(m, d); } }
  thing(x, z, r, m, tag) { let b = null, bd = r; for (const s of this.stuff) { if (s.gone || s.fallen && tag === 'topple' || tag && !s.tags.has(tag) || !tag && s.owner === m) continue; const d = Math.hypot(s.x-x, s.z-z); if (d < bd) { bd = d; b = s; } } return b; }
  free(m) { return !m.out && !(m.down > this.t); }
  road() { return this.P.road; }
  heatAt() { return this.P.heat || 0; }
  go(A) { const { m, d, to } = A; let s = d.s; if (to && to !== m && to.x !== undefined) { const dx = to.x-m.x, dz = to.z-m.z, D = Math.hypot(dx, dz); if (D > d.far) { const k = (D-d.far*.8)/D; m.px += dx*k; m.pz += dz*k; s += (D-d.far)/(d.run ? 3.4 : 1.7); } } else if (d.id === 'flee') { m.px += this.r() < .5 ? -7 : 7; } return s; }
  come(role, m) { const n = this.add(role === 'mum' ? 'mum' : role); n.px = m.x+2; n.pz = m.z+1; return n; }
  drop(m, g) { if (!g) return null; m.lose(g); const s = stuff(g, m.x, m.z, { owner:m, own:true, tags:new Set([...GOODS[g].set, 'dropped']) }); this.stuff.push(s); return s; }
  gone(s) { s.gone = true; }
  exit(m) { if (!m.goes) { m.goes = this.t+7; this.ends.push(m); } }
  update(t) { this.t = t; for (let i = this.ends.length-1; i >= 0; i--) if (this.ends[i].goes <= t) { this.ends[i].out = true; this.ends.splice(i, 1); } }
  // ---- how something begins
  pick(L, not, f) { const c = this.m.filter(m => m !== not && this.fits(m, L, not) && (!f || f(m))); return c.length ? c[this.r()*c.length|0] : null; }
  fits(m, L, o) { for (const s of L.split(' ')) { const no = s[0] === '!', w = no ? s.slice(1) : s, y = w === 'person' ? !m.tags.has('animal') : w === 'couple' ? m.partner === o : w === 'date' ? m.tags.has('date') && !!m.partner : w.startsWith('has:') ? !!m.holds(w.slice(4)) : m.tags.has(w); if (y === no) return false; } return true; }
  /** a beginning by chance: an event for the minds, or null if this street has nobody for it */
  start(M, q = null) {
    const r = this.r; if (!q) { const L = this.P.camp ? HERE : AWAY; let n = 0; for (const s of L) n += s.w; n *= r(); for (const s of L) if ((n -= s.w) <= 0) { q = s; break; } q ||= L[0]; } const told = q.news !== undefined ? m => m.news && (!q.news || m.news.k === q.news) : null, who = q.who ? this.pick(q.who, null, told) : null; if (q.who && !who) return null; const to = q.to ? this.pick(q.to, who) : null; if (q.to && !to) return null;
    let what = q.thing ? this.thing(who.x, who.z, 40, null, q.thing) : null; const m = to || who; if (who && to && who.partner !== to) { who.px = to.px+.8; who.pz = to.pz; } else if (what && who) { who.px = what.x+.6; who.pz = what.z; } const has = /has:(\w+)/.exec(q.to || '') || /has:(\w+)/.exec(q.who || ''), giver = q.to && /has:/.test(q.to) ? to : who; if (!what && has) what = giver.holds(has[1]); if (q.kind === 'music') what = who.holds('music'); if (q.thing && !what || what && what === q.not) return null;
    const e = { kind:q.kind, x:m ? m.x : LONG/2, z:m ? m.z : WIDE/2, k:(q.k || .5)*(.8+r()*.45), who, to, what, acc:!!q.acc }; for (const f of (q.does || '').split(' ')) switch (f) { case 'spend': giver?.lose(what); break; case 'wet': if (to) to.wet = this.t+90; break; case 'mydown': who.down = this.t+12; break; case 'free': who.tags.delete('leash'); break; case 'give': who.lose(what); to.has.push(what); break; case 'dropit': e.what = this.drop(m, what); if (!who) e.what.x += 5; break; case 'unseen': e.tags = new Set(['unseen']); break; case 'stray': { const a = who.tags.has('for') ? 'for' : 'against'; who.tags.delete(a); who.tags.add(a === 'for' ? 'against' : 'for'); if (!who.has.includes('sign')) who.has.push('sign'); break; } case 'take': to.lose(what); who.has.push(what); if (!who.tags.has('animal')) who.found = { thing:true, what, owner:to, own:true, tags:GOODS[what].set, id:'g'+who.id }; break; }
    if (told) { e.news = who.news; e.k = .45+Math.min(.25, who.news.w*.2); who.tags.delete('news'); }
    return M.event(e);
  }
}
/** a street with its minds, run in time until everything is quiet again */
export function play(M, S, max = 260, dt = .2) { for (let t = 0; t < max && (t < 1 || M.chains.length); t += dt) { S.update(M.t+dt); M.update(M.t+dt); } }
