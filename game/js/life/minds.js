// The mind of everybody in the street: a handful of plain numbers. A happening is judged by them (is it about me, mine, my people, what I believe in; how near, how strong), that changes the
// feelings, and out of the feelings somebody chooses what to do. What he does is a happening again. Nothing here knows a story; all rules are rows in data/minds.js.
// This file knows nothing of the picture: the street around is a small interface (W), in the game minds_body.js, for the test and for everything far away street.js.
import { FEEL, TRAITS, NEEDS, DIMS, KINDS, SAME, DEEDS, WORLD, GOODS, ROLES, TIES } from '../../data/minds.js';
import { SAW } from '../../data/company.js';
const EXTRA = ['tie','tieto','mine','did','close','crowd','old','night','wet','again','cleaner','heat'], NAMES = [...FEEL, ...TRAITS, ...NEEDS, ...DIMS, ...EXTRA], AT = Object.fromEntries(NAMES.map((n, i) => [n, i])), NF = FEEL.length, NT = TRAITS.length, NN = NEEDS.length, ND = DIMS.length, OT = NF, ON = OT+NT, OD = ON+NN, OX = OD+ND;
const [ANGER, FEAR, JOY, SAD, GUILT, LOVE, WONDER] = [0,1,2,3,4,5,6], [BRAVE, SOFT, HOT, CURIOUS, GREEDY, LAWFUL, PROUD, FUNNY, SHY] = [0,1,2,3,4,5,6,7,8], D = Object.fromEntries(DIMS.map((n, i) => [n, i])), LONELY = NEEDS.indexOf('lonely');
/** how fast a feeling fades, in seconds */
const FADE = [34, 16, 40, 60, 70, 90, 12];
/** what one does not try again after a no */
const ASKS = new Set(['flirt','invite','hug','kiss','five','comfort','sell','share','bet','accept']);
/** what can have been somebody else */
const SECRET = new Set(['theft','topple','broken','spill','roll','litter','splash','paint','unpaid']);
/** limits of one chain: it has to end, and the street has other things to do */
export const LIMIT = { acts:26, actors:10, secs:170, step:18, wide:3 };
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, words = s => s ? s.split(' ') : [], EMPTY = new Float32Array(ND);
const vec = s => { const v = new Float32Array(ND), w = words(s); for (let i = 0; i+1 < w.length; i += 2) v[D[w[i]]] = +w[i+1]; return v; };

// ------------------------------------------------------------------ the rows, made ready
/** kind -> { v: meaning, r: metres, he, en } */
export const KIND = {}; for (const k in KINDS) KIND[k] = { id:k, v:vec(KINDS[k][0]), r:KINDS[k][1], he:KINDS[k][2], en:KINDS[k][3] };
export const kindOf = k => KIND[k] ? k : SAME[k] || null;
const TEST = { '>':(a, b) => a > b, '<':(a, b) => a < b };
/** what the short words behind `if` ask. m = who decides, e = the happening, t = the target, X = all numbers, Q = the engine */
const ASK = {
  mine:(m, e) => e.to === m || e.kind === 'loose' && e.who?.owner === m || e.what?.owner === m || e.own === m, forme:(m, e) => e.to === m || e.deed === 'defend' && e.by?.to === m, reach:(m, e, t) => !m.tags.has('leash') || !m.owner || !t || Math.hypot(m.owner.x-t.x, m.owner.z-t.z) < 2.4, road:(m, e, t, X, Q) => !!Q.W.road?.(m.x, m.z), same:(m, e, t) => !!m.news && !!t?.news && m.news.k === 'badnews' && t.news.k === 'badnews' && m.news !== t.news, rival:(m, e, t) => !!t?.tags && (m.tags.has('for') && t.tags.has('against') || m.tags.has('against') && t.tags.has('for')),
  feud:(m, e, t) => !!e.chain?.harm.some(h => !h.over && (h.by === m && h.to === t || h.by === t && h.to === m)), 't:dropped':(m, e, t) => !!t?.tags?.has('dropped') && !t.gone && t.owner !== m, 't:mate':(m, e, t) => !!t?.mind && m.tie(t) > .35, 't:chem':(m, e, t) => m.chem(t) > .35, did:(m, e) => e.who === m, seen:(m, e, t, X, Q) => Q.knows(m, e), found:m => !!m.found && m.found.owner !== m, guilty:(m, e, t, X, Q) => Q.guilty(m, e), tocouple:(m, e) => !!e.to && m.partner === e.to, bad:(m, e) => { const v = e.v; return v[D.pain]+v[D.loss]+v[D.rude]+v[D.law]+v[D.mess]+v[D.noise]+v[D.risk] > .08; },
  't:person':(m, e, t) => !!t?.mind && !t.tags.has('animal'), 't:couple':(m, e, t) => !!t && m.partner === t, 't:single':(m, e, t) => !!t?.mind && t.tags.has('single') && !t.partner, 'i:single':m => m.tags.has('single') && !m.partner,
  't:lover':(m, e, t, X, Q) => !!t?.mind && !(m.fresh > Q.t-120) && (m.partner === t || !m.partner && !t.partner && t.tags.has('single') && m.tags.has('single') && m.E[LOVE] > .62 && t.E[LOVE] > .5 && m.tie(t) > .45), 't:down':(m, e, t, X, Q) => t?.down > Q.t,
};
function cond(s) {
  const no = s[0] === '!'; if (no) s = s.slice(1); let f = ASK[s], q; if (!f && (q = /^(\w+)([<>])(-?[\d.]+)$/.exec(s))) { const i = AT[q[1]], c = TEST[q[2]], v = +q[3]; if (i === undefined) throw new Error('minds: unknown word '+s); f = (m, e, t, X) => c(X[i], v); }
  if (!f && s.startsWith('t:has:')) { const g = s.slice(6); f = (m, e, t) => !!t?.holds?.(g); } if (!f && s.startsWith('has:')) { const g = s.slice(4); f = (m, e) => !!m.holds(g, e?.kind); } if (!f && s.startsWith('i:')) { const g = s.slice(2); f = m => m.tags.has(g); } if (!f && s.startsWith('t:')) { const g = s.slice(2); f = (m, e, t) => !!t?.tags?.has(g); }
  if (!f && s.startsWith('e:')) { const g = s.slice(2), i = D[g]; f = i !== undefined ? (m, e) => e.v[i] > .05 : (m, e) => !!e.tags?.has(g); } if (!f) throw new Error('minds: unknown word '+s); return no ? (m, e, t, X, Q) => !f(m, e, t, X, Q) : f;
}
/** one row of DEEDS, ready to use */
export function deed(id, q) {
  const w = words(q.w), W = new Float32Array(NAMES.length), I = []; for (let i = 0; i+1 < w.length; i += 2) { const n = AT[w[i]]; if (n === undefined) throw new Error(`minds: unknown word ${w[i]} in ${id}`); W[n] = +w[i+1]; I.push(n); }
  return { id, at:q.at, kind:q.kind || id, on:q.on ? new Set(words(q.on)) : null, if:words(q.if).map(cond), I, W, b:q.b || 0, min:q.min, k:q.k, s:q.s, far:q.far || 3, max:q.max || 2, beast:/(^| )i:(dog|animal|cat|bird)\b/.test(q.if || ''), want:q.at === 'thing' ? (/(?:^| )t:(\w+)/.exec(q.if || '') || [])[1] : null, run:q.run || 0, say:q.say || q.kind || id, does:words(q.does).map(effect), once:/(^| )(leave|mydown)( |$)/.test(q.does || '') };
}
const effect = s => { const q = /^(my:)?(\w+)([+-][\d.]+)$/.exec(s); return q ? { op:'feel', my:!!q[1], n:q[2], v:+q[3] } : { op:s.split(':')[0], v:s.split(':')[1] }; };
const rule = q => ({ ...q, after:new Set(words(q.after)), to:q.to ? words(q.to) : null });

// ------------------------------------------------------------------ one mind
/** whoever has done this to somebody does not say no to him afterwards */
const GAVE = ['pay','apology','accept','forgive','truce','hug','kiss'];
export class Mind {
  static n = 0;
  /** o: x, z, or p = the Person of the game */
  constructor(role, sex, r = Math.random, o = {}) {
    this.mind = true; this.id = ++Mind.n; this.role = role; this.sex = sex; this.p = null; this.px = o.x || 0; this.pz = o.z || 0; this.T = new Float32Array(NT); this.N = new Float32Array(NN); this.E = new Float32Array(NF); this.tE = 0; this.ties = new Map(); this.mem = []; this.seen = null; this.seenT = -99; this.seenW = 0; this.has = []; this.tags = new Set(); this.no = null; this.partner = null; this.owner = null; this.act = null; this.into = r() < .88 ? sex === 'm' ? 'f' : 'm' : r() < .7 ? sex : 'mf'; this.found = null; this.down = this.wet = this.shut = 0; this.life = this.news = this.low = null; this.cool = 0; this.out = false; this.name = null;
    for (let i = 0; i < NT; i++) this.T[i] = clamp((r()+r()-1)*.62, -.5, .5); for (let i = 0; i < NN; i++) this.N[i] = r()*r()*.6; const R = ROLES[role]; if (R) this.dress(R, r); if (o.p) this.p = o.p;
  }
  dress(R, r) { for (const t of words(R[2])) this.tags.add(t); const w = words(R[3]); for (let i = 0; i+1 < w.length; i += 2) this.bend(w[i], +w[i+1]); for (let g of words(R[4])) { if (g[0] === '?') { if (r() < .5) continue; g = g.slice(1); } const L = g.split('|'); g = L[r()*L.length|0]; if (GOODS[g]) this.has.push(g); } }
  bend(n, v) { let i = TRAITS.indexOf(n); if (i >= 0) { this.T[i] = clamp(this.T[i]+v, -.5, .5); return; } i = NEEDS.indexOf(n); if (i >= 0) { this.N[i] = clamp(this.N[i]+v); return; } i = FEEL.indexOf(n); if (i >= 0) this.E[i] = clamp(this.E[i]+v); }
  get x() { return this.p ? this.p.x : this.px; } get z() { return this.p ? this.p.z : this.pz; } set x(v) { this.px = v; } set z(v) { this.pz = v; }
  /** the first thing I carry with this tag (that makes sense after such a happening) */
  holds(tag, after) { for (const g of this.has) { const q = GOODS[g]; if (q?.set.has(tag) && !(after && q.only && !q.only.has(after))) return g; } return null; }
  lose(g) { const i = this.has.indexOf(g); if (i >= 0) this.has.splice(i, 1); }
  tie(o) { return o ? this.ties.get(o.id)?.v ?? 0 : 0; }
  like(o, v, k) { let q = this.ties.get(o.id); if (!q) this.ties.set(o.id, q = { v:0, k:'met', o }); q.v = clamp(q.v+v, -1, 1); if (k) q.k = k; return q.v; }
  /** 0..1: is there anything between us? The same for both, for ever, and nothing for most */
  chem(o) { if (!o?.mind || o === this || this.tags.has('animal') || o.tags.has('animal') || !this.into.includes(o.sex) || !o.into.includes(this.sex) || this.tags.has('old') !== o.tags.has('old')) return 0; if (this.partner === o) return 1; const a = Math.min(this.id, o.id), b = Math.max(this.id, o.id); let h = (a*374761393+b*668265263)|0; h = Math.imul(h^h>>>13, 1274126177); return ((h^h>>>16)>>>0)/4294967296; }
  /** what happens to somebody matters to me by this much */
  care(o) { if (o === this) return 1; const q = this.ties.get(o.id), base = o.tags?.has('animal') ? .3+this.T[SOFT]*.4 : .15+this.T[SOFT]*.3; return q ? clamp(q.v+base*.5, -1, 1) : base; }
  /** feelings fade by themselves */
  settle(t) { const dt = t-this.tE; if (dt <= 0) return; this.tE = t; const E = this.E, L = this.low; for (let i = 0; i < NF; i++) { const f = L ? L[i] : 0; if (E[i] > f+.001) E[i] = f+(E[i]-f)*Math.exp(-dt/FADE[i]); else E[i] = f; } }
  feel(n, v) { const i = FEEL.indexOf(n); if (i >= 0) this.E[i] = clamp(this.E[i]+v, 0, 1.2); }
  /** -1 (awful) .. 1 (wonderful) */
  get mood() { const E = this.E; return clamp(E[JOY]+E[LOVE]*.5-E[ANGER]-E[SAD]*.8-E[FEAR]*.6, -1, 1); }
  remember(q) { const l = this.mem[this.mem.length-1]; if (l && l.kind === q.kind && l.who === q.who && l.to === q.to && q.t-l.t < 3) { l.t = q.t; return; } this.mem.push(q); if (this.mem.length > 6) this.mem.shift(); }
}
for (const g in GOODS) { GOODS[g].set = new Set(words(GOODS[g][0])); GOODS[g].only = GOODS[g][3] ? new Set(words(GOODS[g][3])) : null; } // only = makes sense after these happenings
TRAITS.forEach((n, i) => Object.defineProperty(Mind.prototype, n, { get() { return this.T[i]+.5; } })); FEEL.forEach((n, i) => Object.defineProperty(Mind.prototype, n, { get() { return this.E[i]; } })); NEEDS.forEach((n, i) => Object.defineProperty(Mind.prototype, n, { get() { return this.N[i]; } }));
/** brings two people together: couple, family, friend, colleague, pet */
export function tie(a, b, k, v = TIES[k] ?? .5) { for (const [p, q] of [[a, b], [b, a]]) { const c = p.ties.get(q.id); if (c) { c.v = v; c.k = k; } else p.ties.set(q.id, { v, k, o:q }); } if (k === 'couple') { a.partner = b; b.partner = a; } }

// ------------------------------------------------------------------ one chain
class Chain { constructor(id, t, e) { this.id = id; this.t0 = t; this.x = e.x; this.z = e.z; this.first = e; this.n = 0; this.log = []; this.who = new Map(); this.done = new Set(); this.count = {}; this.harm = []; this.known = new Set(); this.open = 0; this.peak = null; this.end = null; this.hot = 0; } }

export class Minds {
  /** W: all(x, z, r, f(mind, metres)) · things(x, z, r, f(thing, metres)) · go(act) -> seconds until it is done, or -1 = the body calls done(act) · come(role, for whom) -> a mind that arrives · room(x, z) -> may a chain live here · told(what, act) */
  constructor(W, r = Math.random) { this.W = W; this.r = r; this.t = 0; this.q = []; this.chains = []; this.n = 0; this.night = 0; this.heat = 0; this.X = new Float32Array(NAMES.length); this.L = []; this.S = []; this.near = []; this.load(DEEDS, WORLD); this.stats = { events:0, acts:0, chains:0 }; }
  /** the rows can be changed for a test */
  load(deeds, world) { const C = Minds.read; if (C && C.a === deeds && C.b === world) { this.deeds = C.deeds; this.by = C.by; this.rules = C.rules; this.duty = C.duty; return; } this.deeds = Object.entries(deeds).map(([id, q]) => deed(id, q)); this.by = Object.fromEntries(this.deeds.map(d => [d.id, d])); this.rules = world.map(rule); this.duty = {}; for (const d of this.deeds) for (const f of words(deeds[d.id].if)) if (/^i:(police|medic|inspector|shop|trader|cleaner|driver|dog|animal|caller|marshal)$/.test(f)) (this.duty[f.slice(2)] ||= []).push(d); Minds.read = { a:deeds, b:world, deeds:this.deeds, by:this.by, rules:this.rules, duty:this.duty }; }
  // ---------------------------------------------------------------- something happens
  /** e: { kind, x, z, k, r, who, to, what, tags, by, acc }. who and to are minds here */
  event(e) {
    let kd = kindOf(e.kind); if (!kd) return null; this.heat = this.W.heatAt?.(e.x, e.z) || 0; if (kd === 'lost' && this.heat > .05) kd = 'misplaced'; const K = KIND[kd]; e.kind = kd; e.v = e.news ? K.v.map((x, i) => Math.min(1, x+KIND[e.news.id].v[i]*.45)) : K.v; e.k ??= .45; e.r ??= K.r*(this.W.wide || 1); e.t = this.t; this.stats.events++; let c = e.by?.chain; if (!c || c.end) { if (e.k < .1) return null; c = new Chain(++this.n, this.t, e); this.chains.push(c); this.stats.chains++; e.step = 0; e.by = null; } else e.step = Math.max(e.by.step || 0, e.late || 0)+1; e.chain = c;
    if (kd === 'topple' && e.what?.thing) e.what.fallen = true; if (e.tags && !(e.tags instanceof Set)) e.tags = new Set(Array.isArray(e.tags) ? e.tags : words(e.tags)); if (e.who?.mind) { this.enter(c, e.who); c.done.add(e.who.id+kd+(e.to?.id ?? e.what?.id ?? '')); if (kd === 'leave' || kd === 'flee') c.done.add(e.who.id+kd); } if (e.to?.mind) this.enter(c, e.to); c.log.push(e); c.n++; const w = e.v[D.pain]+e.v[D.loss]+e.v[D.rude]+e.v[D.law], boss = e.who?.owner;  if (e.who && w > .3 && (!c.peak || w*e.k > c.peak.w)) { c.peak = { w:w*e.k, e }; } if (e.who?.mind && e.to?.mind && e.who !== e.to && w > .2) c.harm.push({ by:boss?.mind && boss !== e.to ? boss : e.who, to:e.to, e, sorry:false }); this.judge(e, c); this.nature(e, c); this.W.told?.(e); return e;
  }
  enter(c, m) { if (!c.who.has(m)) c.who.set(m, c.who.size); }
  /** did I see who it was? */
  knows(m, e) { return !!e.who && (!e.tags?.has('unseen') || e.who === m) && (e.chain?.known.has(m) || e.to === m || !e.sneak); }
  guilty(m, e) { const c = e.chain; return !!c && c.harm.some(h => h.e.who === m && !h.sorry && !h.over && SECRET.has(h.e.kind)); }
  /** what one happening does to one person at a distance d; f = how much of it (told afterwards: less). Returns how much it moves him */
  touch(m, d, e, f = 1) {
    m.settle(this.t); const V = e.v, E = m.E, T = m.T, me = m === e.to, my = m === e.who, boss = !!e.who?.owner && e.who.owner === m && !me, near = me || my ? 1 : 1-.7*clamp(d/e.r), a = clamp(e.k/.5, 0, 1.6)*near*f, harm = V[D.pain]+V[D.loss]*.8+V[D.rude]*.6, good = V[D.good]+V[D.warm]*.25, will = e.acc || e.who?.tags.has('animal') ? .45 : 1; let s = 0;
    if (my || boss) { // I did it, or my dog
      if (e.to && !me && e.to !== m && harm > .1) { const g = a*harm*(e.acc || boss ? 1.05 : .5)*(.62+T[SOFT]*.8+T[LAWFUL]*.4)*(m.tie(e.to) > .3 ? 1.3 : 1); E[GUILT] = clamp(E[GUILT]+g, 0, 1.2); s = e.acc || boss ? .5+g*.8 : 0; } else if (!e.to && (e.acc || boss && V[D.mess] > .2)) { s = .4; E[GUILT] = clamp(E[GUILT]+a*(harm+V[D.mess]*.4)*.4, 0, 1.2); } else if (!e.to) s = e.kind === 'fall' || e.kind === 'lost' || e.kind === 'cry' ? 0 : .1;
      if (boss && e.kind === 'loose') { E[FEAR] = clamp(E[FEAR]+a*.15, 0, 1.2); s = 1; } if (my) return s; if (boss) return s;
    }
    const sT = e.to ? m.care(e.to) : 0, sW = e.who ? m.care(e.who) : 0, pT = Math.max(0, sT), soft = 1-.55*Math.max(0, m.tie(e.who)), nerve = (1+m.N[0]*.6+m.N[2]*.4+m.N[1]*.3)*(1+this.heat*.45);
    const dA = a*(harm+(me ? V[D.mess]*.35 : 0))*pT*will*(.62+T[HOT]*.9)*nerve*soft+a*V[D.law]*(.34+T[LAWFUL]*.7)*.4+a*V[D.mess]*Math.max(0, T[LAWFUL])*.5+a*V[D.noise]*Math.max(0, .34+T[HOT]*.5-T[SOFT]*.3+m.N[2]*.35-V[D.fun]*.6)*.55, dF = a*V[D.risk]*Math.max(0, .85-T[BRAVE])+(me ? a*V[D.pain]*(.4-T[BRAVE]*.5) : 0), dJ = a*(good*pT*.7+V[D.fun]*(.36+T[FUNNY]*.8)*(me ? .55-T[PROUD]*.9 : 1)+V[D.warm]*Math.max(0, Math.max(m.tie(e.to), m.tie(e.who)))*.4);
    const dS = a*(V[D.loss]*.6+V[D.pain]*.5+V[D.rude]*.2)*pT*(.65-T[HOT]*.4), dL = me && e.who?.mind ? a*(V[D.warm]*(.6+m.N[LONELY]*.6)+good*.3)*m.chem(e.who)*(m.partner && m.partner !== e.who ? .2 : 1)*(sW < 0 ? .2 : 1) : 0, dW = a*V[D.show]*(.72+T[CURIOUS]*.9);
    E[ANGER] = clamp(E[ANGER]+dA, 0, 1.2); E[FEAR] = clamp(E[FEAR]+dF, 0, 1.2); E[JOY] = clamp(E[JOY]+dJ, 0, 1.2); E[SAD] = clamp(E[SAD]+dS, 0, 1.2); E[LOVE] = clamp(E[LOVE]+dL, 0, 1.2); E[WONDER] = clamp(E[WONDER]+dW, 0, 1.2);
    if (e.who?.mind) { const q = (good*pT*.45-harm*pT*will*.42)*a; if (me || Math.abs(q) > .05 || m.ties.has(e.who.id)) m.like(e.who, q); }
    const saw = me ? 0 : a > .25 && SAW[e.kind]?.w || 0; if (saw && (saw >= m.seenW || this.t-m.seenT > 25)) { m.seen = e; m.seenT = this.t; m.seenW = saw; } /* what one speaks about afterwards */
    s = dA+dF+dJ*.8+dS+dL+dW*.55; if (me || Math.abs(harm*pT)+good*pT > .25) m.remember({ kind:e.kind, who:e.who, to:e.to, what:e.what, t:this.t, v:(good-harm*will)*pT, k:e.k*f }); return s;
  }
  /** everybody who notices it feels something; the most concerned will answer */
  judge(e, c) {
    const V = e.v, all = e.kind === 'rain' || e.kind === 'power' || e.kind === 'music' || e.kind === 'panic', S = this.S; S.length = 0; let n = 0;
    this.W.all(e.x, e.z, e.r, (m, d) => {
      if (m.out) return; n++; const me = m === e.to, my = m === e.who; let s = this.touch(m, d, e);
      if (me) s += .85; else if (!my) { const t = Math.max(Math.abs(m.tie(e.to)), Math.abs(m.tie(e.who))); s += t*.35+(V[D.need]+V[D.good]*.2)*.3*(.6+m.T[SOFT])+V[D.loot]*.5; for (const g of m.tags) if (this.duty[g]?.some(q => !q.on || q.on.has(e.kind))) { s += .45; break; } s += (this.r()-.5)*.4+(all ? .3 : 0)-.06*(c.who.has(m) ? 0 : c.who.size); }
      if (s > .3 && !m.tags.has('me') && this.W.free(m, e)) S.push(m, s); else if (s > .1 && !my) this.W.look?.(m, e, s);
    });
    this.crowd = n; if (c.n >= LIMIT.acts || this.t-c.t0 > LIMIT.secs || e.step >= LIMIT.step) { c.stop = 'limit'; return; }
    // the one it was done to first, then those who are moved most; never the whole street
    let left = LIMIT.wide+(e.k > .6 ? 1 : 0)-(c.open > 3 ? 1 : 0)-(e.step > 8 ? 1 : 0), t = this.t+(e.wait || 0)+.4+this.r()*.8; while (left > 0 && S.length) { let b = 0; for (let i = 2; i < S.length; i += 2) if (S[i+1] > S[b+1]) b = i; const m = S[b], s = S[b+1]; S[b] = S[S.length-2]; S[b+1] = S[S.length-1]; S.length -= 2; if (!c.who.has(m) && c.who.size >= LIMIT.actors) continue; if (m !== e.to && m !== e.who && this.r() > .4+s*.6+((this.W.wide || 1)-1)*.7) { this.W.look?.(m, e, s); continue; } this.later(t, { m, e, c }); t += .9+this.r()*1.5; left--; }
    for (let i = 0; i < S.length; i += 2) this.W.look?.(S[i], e, S[i+1]);
  }
  later(t, q) { q.t = t; q.c.open++; const Q = this.q; let i = Q.length; while (i > 0 && Q[i-1].t > t) i--; Q.splice(i, 0, q); }
  // ---------------------------------------------------------------- the clock
  update(t) {
    this.t = t; const Q = this.q; while (Q.length && Q[0].t <= t) { const q = Q.shift(); q.c.open--; if (q.act) this.done(q.act); else if (q.rule) this.nature2(q); else if (q.come) this.arrive(q); else this.answer(q); }
    for (let i = this.chains.length-1; i >= 0; i--) { const c = this.chains[i]; if (c.open <= 0 || t-c.t0 > LIMIT.secs+60 && (c.stop = 'limit')) { c.end = c.stop || 'self'; c.t1 = t; this.chains.splice(i, 1); this.W.ended?.(c); } }
  }
  // ---------------------------------------------------------------- somebody decides
  answer(q) {
    const { m, e, c } = q; this.heat = this.W.heatAt?.(m.x, m.z) || 0; if (m.out || c.stop || m.left === c.id && e.to !== m) return; if (m.act || !this.W.free(m, e)) { if (!q.again) { q.again = 1; this.later(this.t+1.5+this.r(), q); } return; } const b = this.choose(m, e, c); if (!b) { this.W.silent?.(m, e); this.W.look?.(m, e, .3); return; } this.begin(m, b, e, c);
  }
  /** all numbers this decision can look at */
  see(m, e, c) {
    m.settle(this.t); const X = this.X, me = e.to === m || e.what?.owner === m, my = e.who === m, kk = clamp(e.k/.5, 0, 1.35), d = Math.hypot(m.x-e.x, m.z-e.z), near = me || my ? 1 : 1-.6*clamp(d/e.r); X.set(m.E, 0); X.set(m.T, OT); X.set(m.N, ON); for (let i = 0; i < ND; i++) X[OD+i] = e.v[i]*kk*near;
    X[AT.tie] = 0; X[AT.tieto] = e.to ? m.care(e.to) : 0; X[AT.mine] = me ? 1 : 0; X[AT.did] = my ? 1 : 0; X[AT.close] = 1-clamp(d/12); X[AT.crowd] = clamp((this.crowd || 0)/16); X[AT.old] = m.tags.has('old') ? 1 : 0; X[AT.night] = this.night; X[AT.heat] = this.heat; X[AT.wet] = m.wet > this.t ? 1 : 0; X[AT.cleaner] = m.tags.has('cleaner') ? 1 : 0; let n = 0; for (const l of c.log) if (l.who === m) n++; X[AT.again] = clamp(n/4); return X;
  }
  /** the most useful of everything one could do now, with a little chance in it */
  choose(m, e, c) {
    const X = this.see(m, e, c), tired = e.step*.03+c.n*.012; let best = null, bs = 0;
    const beast = m.tags.has('animal'); for (const d of this.deeds) {
      if (d.beast !== beast || d.on && !d.on.has(e.kind) || (c.count[d.id] || 0) >= d.max) continue; let u = d.b; for (const i of d.I) u += d.W[i]*X[i]; if (u+d.W[AT.tie]+.3 < d.min+tired+bs) continue; // even a friend would not change it
      const L = this.targets(d.at, m, e, c, d); for (let i = 0; i < L.length; i++) { const t = L[i]; if (t === m && d.at !== 'self') continue; const key = m.id+d.kind+(t && !d.once ? t.id : ''); if (c.done.has(key) || t?.mind && (t.out || ASKS.has(d.id) && t.no?.has(m.id) || d.id === 'refuse' && GAVE.some(k => c.done.has(m.id+k+t.id)))) continue; X[AT.tie] = t?.mind ? m.tie(t) : 0; let ok = true; for (const f of d.if) if (!f(m, e, t, X, this)) { ok = false; break; } if (!ok || this.W.can && !this.W.can(m, d, t)) continue;
        const s = u+d.W[AT.tie]*X[AT.tie]-d.min-tired-(c.count[d.id] || 0)*.1+(this.r()+this.r()-1)*.26; if (s > bs) { bs = s; best = { d, t, s, key }; } break; }
    }
    return best;
  }
  /** whom it could be done to, the likeliest first */
  targets(at, m, e, c, d) {
    const L = this.L; L.length = 0; switch (at) {
      case 'who': if (e.who) { L.push(e.who); if (e.who.owner?.mind) L.push(e.who.owner); } break; case 'to': if (e.to) L.push(e.to); else if (e.kind === 'rain') { const q = this.find(m, 6, p => !p.holds('lend') && !p.tags.has('animal')); if (q) L.push(q); } else if (e.who && (e.kind === 'fall' || e.kind === 'cry' || e.kind === 'lost' || e.kind === 'faint' || e.kind === 'loose' || e.kind === 'weird' || e.v[D.need] > .3)) L.push(e.who); break;
      case 'self': L.push(m); break; case 'crowd': case 'cousin': case 'mum': L.push(null); break; case 'owner': if (m.found?.owner && !m.found.owner.out) L.push(m.found.owner); break;
      case 'hurt': for (let i = c.harm.length-1; i >= 0; i--) { const h = c.harm[i]; if (h.by === m && !h.sorry && !h.over && !h.to.out) { L.push(h.to); break; } } break;
      case 'cop': L.push(this.find(m, 30, q => q.tags.has('police'))); break; case 'thing': if (e.what?.thing && !e.what.gone && !(e.what.fallen && d.want === 'topple') && (!d.want || e.what.tags.has(d.want))) L.push(e.what); else { const q = this.W.thing(m.x, m.z, d.far+4, m, d.want); if (q) L.push(q); } break;
      case 'mate': { const t = this.find(m, 9, q => q !== e.who && q !== e.to && m.tie(q) > .3 && !q.tags.has('animal')) || (this.r() < .4 ? this.find(m, 5, q => q !== e.who && q !== e.to && !q.tags.has('animal')) : null); if (t) L.push(t); break; }
      case 'any': { const N = this.near; N.length = 0; this.W.all(m.x, m.z, Math.max(d.far, 4), (q, r) => { if (q !== m && q !== e.to && q !== e.who && !q.out) N.push(q, r); }); for (let k = 0; k < 6 && N.length; k++) { let b = 0; for (let i = 2; i < N.length; i += 2) if (N[i+1] < N[b+1]) b = i; L.push(N[b]); N[b] = N[N.length-2]; N[b+1] = N[N.length-1]; N.length -= 2; } if (d.at === 'any' && d.id === 'grabfood' && e.to?.has.length) L.unshift(e.to); break; }
    } return L;
  }
  find(m, r, f) { let b = null, bd = r; this.W.all(m.x, m.z, r, (q, d) => { if (q !== m && !q.out && d < bd && f(q)) { bd = d; b = q; } }); return b; }
  // ---------------------------------------------------------------- and does it
  begin(m, b, e, c) {
    const { d, t } = b, A = { m, d, to:t, e, c, k:0, what:null, s:0 }; c.done.add(b.key); c.count[d.id] = (c.count[d.id] || 0)+1; this.enter(c, m); let k = d.k*(.78+.5*clamp(b.s))*Math.pow(.965, e.step); if (this.r() < .03) { k *= 1.5; c.hot++; } A.k = clamp(k, .1, .95); A.what = this.tool(d, m, t, e); m.act = A; this.stats.acts++;
    const s = this.W.go(A); if (s >= 0) { A.s = s; this.later(this.t+s, { act:A, c }); } else c.open++; return A;
  }
  /** the body has finished (or could not reach the target) */
  finish(A, ok = true) { if (A.over) return; if (A.start) { A.over = true; if (A.m.act === A) A.m.act = null; if (ok) { A.start.go?.(); this.event(A.start); } return; } if (!A.c) { A.over = true; if (A.m.act === A) A.m.act = null; return; } A.c.open--; this.done(A, ok); }
  /** the thing that plays a part in it */
  tool(d, m, t, e) { for (const f of d.does) { if (f.op === 'take') return t?.holds('food') && m.tags.has('animal') ? t.holds('food') : t?.holds('loot') || t?.holds('food'); if (f.op === 'keep') return t; } switch (d.id) { case 'splash': return m.holds('drink'); case 'hurl': return m.holds('soft'); case 'gift': return m.holds('gift'); case 'lend': return m.holds('lend', e?.kind); case 'share': return m.holds('food'); case 'play': return m.holds('music'); case 'sell': case 'treat': return m.has.find(g => GOODS[g].set.has('gift') || GOODS[g].set.has('food') || GOODS[g].set.has('lend')) || 'water'; case 'returnit': return m.found; } return t?.thing ? t : null; }
  done(A, ok = true) {
    if (A.over) return; A.over = true; const { m, d, e, c } = A; let t = A.to; if (m.act === A) m.act = null; if (!ok || m.out || t?.mind && t.out) return; const ev = { kind:d.kind, x:m.x, z:m.z, k:A.k, who:m, to:t?.mind && t !== m ? t : null, what:A.what, by:d.id === 'returnit' && m.found?.ev || e.origin || e, deed:d.id, act:A, late:e.origin ? e.step : 0 }; if (c.stop) return;
    for (const f of d.does) if (this.apply(f, A, ev) === false) return; m.cool = this.t+1.2; if (d.kind === 'forgive' || d.kind === 'truce' || d.kind === 'kiss' || d.id === 'laughoff') for (const h of c.harm) if (h.by === m && h.to === t || h.by === t && h.to === m) h.over = true; this.W.did?.(A, ev); this.event(ev);
  }
  // ---------------------------------------------------------------- what a deed changes
  apply(f, A, ev) {
    const { m, d, e, c } = A, t = A.to, T = this.t, M = t?.mind ? t : null; switch (f.op) {
      case 'feel': { const L = f.my ? m : M; if (!L) { if (d.at === 'crowd' && !f.my) this.W.all(m.x, m.z, 9, q => { if (q !== m) { q.settle(T); q.feel(f.n, f.v); } }); break; } if (f.n === 'tie') { L.like(m, f.v); if (f.v > 0) m.like(L, f.v*.6); } else { L.settle(T); L.feel(f.n, f.v); } if (d.kind === 'apology' && f.n === 'anger') for (const h of c.harm) if (h.by === m && h.to === t) h.sorry = true; break; }
      case 'down': if (M) { M.down = T+7; this.W.fell?.(M, A); } break; case 'mydown': m.down = T+14; this.W.fell?.(m, A); break; case 'up': if (M) M.down = 0; break; case 'wet': if (M) M.wet = T+90; break;
      case 'spend': if (A.what) { m.lose(A.what); this.W.spent?.(m, A.what); } break; case 'give': { const g = A.what; if (!g || !M) break; if (g.thing) { m.found = null; if (g.own) M.has.push(g.what); this.W.gone?.(g); } else { m.lose(g); M.has.push(g); } break; }
      case 'take': { const g = A.what; if (!g || !M) return false; M.lose(g); m.has.push(g); ev.own = M; ev.good = g; if (!m.tags.has('animal')) m.found = { thing:true, what:g, owner:M, own:true, tags:GOODS[g].set, id:'g'+m.id }; break; }
      case 'keep': { const g = t; if (!g?.thing || g.gone) return false; m.found = g; g.ev = ev; g.gone = true; this.W.gone?.(g); ev.what = g; if (d.id === 'steal') { ev.own = g.owner; ev.to = g.owner?.mind && !g.owner.out && Math.hypot(g.owner.x-m.x, g.owner.z-m.z) < 14 ? g.owner : null; } else if (g.owner && !g.owner.out) this.later(T+1.5+this.r()*3, { m, e:Object.assign(ev, { v:KIND.found.v, r:6, step:e.step+1, chain:c }), c }); break; }
      case 'unseen': (ev.tags ||= new Set()).add('unseen'); break; case 'no': if (M) (m.no ||= new Set()).add(M.id); break; case 'for': if (e.to?.mind) { e.to.settle(T); e.to.feel('joy', .2); e.to.feel('fear', -.2); e.to.like(m, .3); } break;
      case 'miss': if (M && this.r() < .4) { const q = this.find(M, 3.5, p => p !== m && !p.tags.has('animal') && !p.tags.has('old')); if (q) { ev.to = q; ev.acc = true; A.missed = M; this.enter(c, q); } } break;
      case 'leave': this.exit(m, c); break; case 'out': if (M) this.exit(M, c); break; case 'free': m.tags.delete('leash'); break; case 'close': m.shut = 1; this.W.closed?.(m); break; case 'clean': this.W.cleaned?.(m); break;
      case 'together': if (M && e.kind !== 'propose') { if (m.chem(M) > .35 && !m.partner && !M.partner && m.tags.has('single') && M.tags.has('single')) { tie(m, M, 'couple', .6); m.fresh = M.fresh = this.r() < .1 ? 0 : T; } else if (!m.partner || m.partner !== M) tie(m, M, 'friend', Math.max(.5, m.tie(M))); this.W.pair?.(m, M, c); if (this.r() < .75) { this.exit(m, c); this.exit(M, c); } } break; case 'catch': { const g = M?.found; if (M && g?.own && this.r() < .55+m.T[BRAVE]*.4) { M.found = null; M.lose(g.what); g.owner.has.push(g.what); ev.caught = true; } if (M?.tags.has('dog')) { M.tags.add('leash'); this.W.caught?.(m, M); } break; }
      case 'call': if (!c.come?.has(f.v) && !(m.of && f.v !== 'police')) { (c.come ||= new Set()).add(f.v); this.later(T+(f.v === 'police' ? 14 : 9)+this.r()*14, { come:f.v, m, e, c }); } break; case 'page': case 'seek': if (M && !M.tags.has('old') && !c.come?.has('mum') && (f.op === 'page' || this.r() < .55)) { (c.come ||= new Set()).add('mum'); this.later(T+8+this.r()*10, { come:'mum', m:M, e, c }); } break; case 'hired': if (M) { M.tags.delete('sacked'); M.tags.delete('low'); M.tags.add('glad'); M.news = null; M.low = null; if (M.life) M.life.hired = m.life?.work || true; } break; case 'story': { const w = c.peak?.e || c.first; if (M && !c.known.has(M) && w.who !== M && w.to !== M) { c.known.add(M); this.touch(M, 0, w, .55); this.later(T+2+this.r()*3, { m:M, e:this.told(w, e.step+1, M, c), c }); } this.W.story?.(A, ev); break; } case 'clip': case 'money': case 'collect': this.W[f.op]?.(A, ev); break;
    }
  }
  /** a happening of before, for somebody who only hears of it now */
  told(w, step, m, c) { const e = Object.create(w); e.step = step; e.x = m.x; e.z = m.z; e.chain = c; e.by = w.by; e.origin = w; return e; }
  /** goes away and is not part of this any more */
  exit(m, c) { m.left = c.id; this.W.exit?.(m); }
  /** the cousin, the mother or the police turn up and hear what it was about */
  arrive(q) { const { m, c, come } = q; if (c.stop || m.out && come !== 'police') return; const n = this.W.come(come, m, p => { c.open--; if (p && !c.stop) this.here(q, p); }); if (n) this.here(q, n); else c.open++; }
  here(q, n) { const { m, c, come, e } = q; if (come !== 'police') { n.of = m; n.tags.add('called'); n.like(m, .8, 'family'); m.like(n, .8, 'family'); } this.enter(c, n); const a = this.event({ kind:'arrive', x:m.x, z:m.z, k:.4, who:n, to:null, by:e }), w = c.peak?.e || e; if (a) { this.touch(n, 0, w, 1.1); this.later(this.t+1.5+this.r()*2, { m:n, e:this.told(w, a.step, n, c), c }); } }
  // ---------------------------------------------------------------- what nobody wanted
  nature(e, c) {
    if (c.stop) return; for (const R of this.rules) { if (!R.after.has(e.kind) || this.r() > R.p*clamp(e.k/.45, .5, 1.3)) continue; if (R.road && !this.W.road?.(e.x, e.z)) continue; const key = 'n'+R.gives; if ((c.count[key] || 0) >= 2) continue; c.count[key] = (c.count[key] || 0)+1; this.later(this.t+R.s[0]+this.r()*(R.s[1]-R.s[0]), { rule:R, e, c }); }
  }
  nature2(q) {
    const { rule:R, e, c } = q; if (c.stop) return; const x = e.who?.mind && !e.who.out ? e.who.x : e.x, z = e.who?.mind && !e.who.out ? e.who.z : e.z; let t = null, thing = null; if (R.thing) { thing = this.W.thing(x, z, R.near, null, R.thing); if (!thing) return; }
    if (R.to) { if (R.of === 'who') { if (e.who?.mind && this.fits(e.who, R.to)) t = e.who; } else { let bd = R.near; this.W.all(x, z, R.near, (m, d) => { if (m !== e.who && d+this.r()*2 < bd && !m.out && this.fits(m, R.to)) { bd = d; t = m; } }); } if (!t) return; }
    if (R.to && t.act && !R.self) return; const once = (R.self ? t.id : e.who?.id || '')+R.gives; if (c.done.has('~'+once) || c.done.has(once+(!R.self && t ? t.id : thing ? thing.id : ''))) return; c.done.add('~'+once); const g = R.to && R.to.find(s => s.startsWith('has:')), what = thing || (g ? t.holds(g.slice(4)) : null), ev = { kind:R.gives, x:t ? t.x : x, z:t ? t.z : z, k:R.k*(.85+this.r()*.3), who:R.self ? t : R.by === 'none' ? null : e.who, to:R.self ? null : t, what, by:e, acc:true };
    for (const w of words(R.does)) { if (w === 'spend' && what && !what.thing) { t.lose(what); this.W.spent?.(t, what); } else if (w === 'wet' && t) t.wet = this.t+90; else if (w === 'down') { t.down = this.t+5; this.W.fell?.(t, ev); } else if (w === 'free') t.tags.delete('leash'); else if (w === 'dropit') { ev.what = this.W.drop(t, what); if (!ev.what) return; } } this.event(ev);
  }
  fits(m, L) { for (const s of L) { const no = s[0] === '!', w = no ? s.slice(1) : s, y = w === 'person' ? !m.tags.has('animal') : w === 'down' ? m.down > this.t : w === 'couple' ? !!m.partner : w === 'single' ? m.tags.has('single') && !m.partner : w.startsWith('has:') ? !!m.holds(w.slice(4)) : m.tags.has(w); if (y === no) return false; } return true; }
}
