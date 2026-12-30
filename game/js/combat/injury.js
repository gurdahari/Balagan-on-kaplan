// Injuries: a blow, a fall, a crash, fire or glass becomes something that hurts at one place, changes how somebody walks and holds, is seen, is treated and passes, or stays the evening.
// Rows, limits and words: data/injuries.js. The pose: ail() in body.js. What is seen: marks.js. Who comes to help: help.js.
import { B } from '../actors/anim.js';
import { clamp, damp, dist2, hash } from '../core/util.js';
import { ROWS, ROW, RIDE, CARE, PART, WORDS, SIDE } from '../../data/injuries.js';
import { Marks, WORN, wearables } from './marks.js';
import { Figure } from './figure.js';
import { tr } from './status.js';
const H = 1/120, BY = {}, V = { x:0, y:0, z:0 }, OUT = [0,0,0]; ROWS.forEach((r, i) => { r.i = i; r.mk = r.mk ? r.mk.split(' ') : []; r.care = r.care ? r.care.split(' ') : []; for (const p of r.part) (BY[p] ||= []).push(r); });
const LIMB = /shoulder|arm|elbow|fore|wrist|hand/, LEG = /hip|thigh|knee|shin|ankle|foot/, HEAD = /head|brow|eye|nose|mouth|ear|mind/, other = s => s === 'l' ? 'r' : 'l';
/** effects of somebody who is well */
const well = () => ({ limp:0, hop:0, bend:0, sway:0, shake:0, sling:null, eyes:0, armL:0, armR:0, hold:null, w:1, top:99, run:1, lie:0, sit:0, stand:1, mute:0, cough:0, lvl:0, need:0, stiff:0, deaf:0, blur:0, out:0, crutch:0, n:0 });
/** The hero is himself again within seconds, whatever has happened to him, and it never takes the game out of the player's hands (the owner, 30 Dec 2026). Seconds by severity 1 to 4; what is seen of it: a short limp, a hand on the sore place, a stain */
const SOON = [3, 4, 6, 7, 8], ease = A => { A.lie = A.sit = A.hop = A.out = A.mute = A.crutch = A.stiff = 0; A.sling = null; A.stand = 1; A.top = 99; A.w = Math.max(.88, A.w); A.run = Math.max(.9, A.run); A.limp = clamp(A.limp, -.3, .3); for (const c of ['armL','armR','blur','shake','deaf','eyes','cough']) A[c] = Math.min(.3, A[c]); A.sway = Math.min(.12, A.sway); A.bend = Math.min(.12, A.bend); };
export class Injuries {
  constructor(C) { this.C = C; const g = this.g = C.g; this.list = new Set(); this.t = 0; this.fig = new Figure(this); g.on('smash', (kind, x, z) => this.glass(kind, x, z)); g.on('panic', e => this.fear(e?.x, e?.z, e?.r)); }
  get marks() { if (!this.mk) { this.mk = new Marks(this.g.bodies); wearables(this.g.bodies); } return this.mk; }
  // ------------------------------------------------------------------ from force to injury
  /** how much this person bears at this place: 1 = as in the table */
  bears(w, r) { const me = w === this.g.player, u = hash((w.id || 7)*31+r.i, 5); let k = (.84+.44*u)*(me ? 1.28 : 1); if (r.old && w.av?.tags.includes('older')) k *= .60; if (r.helm && this.helmet(w)) k *= 2.7; return k; }
  helmet(w) { const L = w.hero ? w.hero.wear : w.wear; return !!(L?.some(q => /helmet|hard_hat|i_helm/.test(q[0])) || w.av?.tags.includes('helmet')); }
  /** the worst row this force reaches at this part, and a second one of another tissue */
  judge(w, part, how, J) {
    let a = null, b = null; for (const L of [BY[part], how === 'slide' && /wrist|hand|knee/.test(part) ? null : BY.any]) if (L) for (const r of L) { if (!r.how.includes(how)) continue; const m = this.bears(w, r); if (J < r.from*m) continue; const s = r.from-(r.to && J > r.to*m*1.15 ? 900 : 0); if (!a || s > a.s) { if (a && a.r.g !== r.g && (!b || a.s > b.s)) b = a; a = { r, s, J:J/m }; } else if (r.g !== a.r.g && s > 0 && (!b || s > b.s)) b = { r, s, J:J/m }; }
    return a ? b && b.r.g !== a.r.g && hash((w.id || 7)*7+a.r.i, b.r.i) < .55 ? [a, b] : [a] : null;
  }
  /** one force on one part. side 'l' | 'r' (their own left), o: by, quiet. Returns what came of it */
  hit(w, part, side, how, J, o = {}) { const L = this.judge(w, part, how, J), out = []; if (L) for (const q of L) out.push(this.add(w, q.r, part, side, q.J, o)); return out; }
  add(w, r, part, side = 'l', J, o = {}) {
    if (typeof r === 'string') r = ROW[r]; if (!r) return null; J ??= r.from*1.15; if (PART[part] === undefined) part = r.part[0]; const L = w.inj ||= [], k = clamp(.62+.38*(J-r.from)/(r.from*1.2), .62, 1); let e = L.find(q => q.r === r && (q.side === side || HEAD.test(part))); if (e) { e.k = Math.min(1, e.k+.2); e.t = Math.max(0, e.t-60); e.s = 0; } else {
      const same = L.findIndex(q => q.r.g === r.g && q.part === part && q.side === side && q.r.from < r.from); if (same >= 0) L.splice(same, 1); L.push(e = { r, part, side, k, t:0, s:0, hop:r.hop && !w.hero ? 7 : 0, care:null, by:o.by || null }); if (L.length > 7) L.splice(L.reduce((m, q, i) => q.r.lvl*100+q.r.from < L[m].r.lvl*100+L[m].r.from ? i : m, 0), 1); }
    this.list.add(w); this.sum(w); if (!o.quiet) this.tell(w, e, o); return e;
  }
  /** the message for everybody who can see it: one for each blow, the worst counts */
  tell(w, e, o) {
    const g = this.g, me = w === g.player, T = g.time; if (w.toldAt > T-.9 && w.toldL >= e.r.lvl) return; w.toldAt = T; w.toldL = e.r.lvl; const x = me ? w.pos.x : w.x, z = me ? w.pos.z : w.z; if (me) this.fig.flash(e); if (!me && e.r.drop && (e.side === 'r' || HEAD.test(e.part))) this.C.arms.empty(w);
    if (e.r.lvl > 1) g.emit('event', { kind:'injury', x, z, k:clamp(.2+.2*e.r.lvl), who:e.by, to:me ? 'player' : w, what:e.r.id, part:e.part, side:e.side, tags:['hurt', 'lvl'+e.r.lvl], r:7+6*e.r.lvl, taken:!!w.own || !!w.mission });
  }
  // ------------------------------------------------------------------ what all of it together does
  /** adds up what somebody has: effects for the pose, for the pace, for what he can still do */
  sum(w) {
    const g = this.g, L = w.inj || [], A = w.ail ||= well(), Z = well(); for (const k in Z) A[k] = Z[k]; let l = 0, r = 0, hp = 0; const pill = w.pill > g.time ? .3 : 1;
    for (const e of L) {
      const q = e.r, m = e.k*(e.care ? e.rest : 1)*(e.fade ?? 1), p = m*pill, s = e.side; A.n++; if (!e.care) A.lvl = Math.max(A.lvl, q.lvl); A.need = Math.max(A.need, e.ok ? 0 : q.lvl); if (q.limp) { const c = q.limp > 1.5 ? e.care ? 1.1 : 2 : q.limp*p; if (s === 'l') l = Math.max(l, c); else r = Math.max(r, c); if (e.hop > 0 && !e.care) A.hop = Math.max(A.hop, Math.min(1, e.hop)); }
      if (q.w) A.w *= 1-(1-q.w)*Math.min(1, p*1.1); if (q.run !== undefined) A.run *= 1-(1-q.run)*Math.min(1, p*1.25); if (q.arm) { const c = 'arm' + (s === 'l' ? 'L' : 'R'); A[c] = Math.max(A[c], q.arm*(q.arm > .9 ? 1 : p)); } A.bend = Math.max(A.bend, (q.bend || 0)*p); for (const c of ['sway','shake','blur','mute','cough','eyes','stiff']) if (q[c]) A[c] = Math.max(A[c], q[c]*(c === 'mute' || c === 'eyes' ? e.care ? 0 : 1 : p)); if (q.deaf && e.t < q.deaf) A.deaf = Math.max(A.deaf, 1-e.t/q.deaf); if (q.lie && !e.ok) A.lie = 1; if (q.sit && e.t < 90) A.sit = 1; if (q.out && !e.care && e.t < q.out) A.out = Math.max(A.out, q.out-e.t);
      if (e.worn) for (const c of e.worn) { if (c === 'sling') A.sling = s === 'l' ? 'L' : 'R'; if (c === 'crutch') A.crutch = 1; } if (q.hold) { const h = q.hold*p*(.4+.2*q.lvl)*(e.t < 40 || q.lvl > 2 ? 1 : .35); if (h > hp && h > .22) { hp = h; const arm = LIMB.test(e.part); A.hold = { part:e.part, side:s, hand:(arm ? other(s) : s) === 'l' ? 'L' : 'R', k:Math.min(1, .5+h) }; } } }
    if (A.hold) { const h = A.hold, bad = h.hand === 'L' ? A.armL : A.armR; if (bad > .5 || A.sling === h.hand) { h.hand = h.hand === 'L' ? 'R' : 'L'; if ((h.hand === 'L' ? A.armL : A.armR) > .5 || A.sling === h.hand || LIMB.test(h.part) && (h.side === 'l') === (h.hand === 'L')) A.hold = null; } }
    A.stand = Math.max(l, r) < 1.5 || A.crutch ? 1 : 0; A.limp = clamp(l-r, -1.2, 1.2); if (l > .2 && r > .2) A.w *= .7; A.w *= 1-.34*Math.min(1.2, Math.max(l, r)); A.w = Math.max(.3, A.w); A.top = A.run > .97 ? 99 : A.run < .06 ? 1.75*A.w : 1.7+4.2*A.run; if (w.hero) ease(A); const an = w.hero ? w.hero.an : w.an, sick = L.length > 0; if (an) an.ail = sick ? A : null; if (!sick) { this.list.delete(w); w.ail = null; }
    this.show(w); return A;
  }
  /** marks on skin and clothes, worn things */
  show(w) {
    const me = !!w.hero, L = w.inj || [], M = [], sk = me ? w.hero.sk : w.sk, x = me ? w.pos.x : w.x, z = me ? w.pos.z : w.z, wear = me ? w.hero.wear : w.wear; if (!this.g.bodies.un) return; for (const e of [...L].sort((a, b) => b.r.lvl-a.r.lvl)) { const c = e.worn || []; for (const k of c) if (k === 'plaster' || k === 'cast') M.push([k, e.part, e.side, 1]); else if (k === 'band' || k === 'gel' || k === 'splint') M.push(['band', e.part, e.side, 1]); else if (k === 'patch' || k === 'chin') M.push(['band', k === 'patch' ? 'eye' : 'head', e.side, 1]); else if (k === 'nose') M.push(['plaster', 'nose', e.side, 1]); for (const k of e.r.mk) if (!(e.care && k === 'stain' && c.length) && !(e.care && k === 'graze')) M.push([k, e.part, e.side, e.k*(k === 'bruise' ? clamp(.3+e.t/90) : 1)]); }
    if (w.dirt && !(w.dirt.t < this.g.time)) for (const d of w.dirt) M.push(['dirt', ...d]); this.marks.paint(w, sk, M.slice(0, 6), x, z); for (let i = wear.length-1; i >= 0; i--) if (wear[i].inj) wear.splice(i, 1); const put = (n, at, off, cell) => { const q = [n, at, off, undefined, cell]; q.inj = true; wear.push(q); }, had = new Set(); for (const e of L) for (const k of e.worn || []) { const n = k === 'sling' ? 'sling'+(e.side === 'l' ? 'L' : 'R') : k, q = WORN[n]; if (q && !had.has(n)) { had.add(n); put(...q); } if (k === 'crutch' && !had.has('crutch')) { had.add('crutch'); const a = w.ail; if (!a || a.armL < .5 && a.sling !== 'L') put('i_crutch', 'handL', [0, 0, 0]); if (!a || a.armR < .5 && a.sling !== 'R') put('i_crutch', 'handR', [0, 0, 0]); } if (k === 'ice' && e.t < 240 && w.ail?.hold?.part === e.part) put('i_ice', 'hand'+w.ail.hold.hand, [0, 0, .02]); if (k === 'tissue' && w.ail?.hold?.part === e.part) put('i_tissue', 'hand'+w.ail.hold.hand, [0, 0, .03]); }
  }
  // ------------------------------------------------------------------ where a force lands
  /** contact forces of one step of the physics: what the pieces of falling bodies feel */
  felt(hits) {
    for (const h of hits) for (let i = 0; i < 2; i++) { const u = h[i].parent()?.userData, R = u?.rag; if (!R || !u.part) continue; const o = h[1-i], b = o.parent(), q = b?.userData; if (q?.rag) continue; const T = R.hit ||= {}, e = T[u.part] ||= { J:0, max:0, t:-1, car:null, x:0, y:0, z:0, low:'' }, J = h[2]*H; if (R.t-e.t > .05) e.J = 0; e.J += J; e.t = R.t; if (e.J <= e.max) continue; e.max = e.J; if (R.judged && e.J > 34) R.judged = false;
      // which side of the piece it was: towards the ground, towards the car, in the direction of the fall
      const d = h[3], p = h[i].parent().translation(), car = q?.car; let x = d.x, y = d.y, z = d.z; const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l; const w = car ? (car.v.x-p.x)*x+(car.v.y+.7-p.y)*y+(car.v.z-p.z)*z : Math.abs(y) > .5 ? -y : (R.v0x || 0)*x+(R.v0z || 0)*z; if (w < 0) { x = -x; y = -y; z = -z; } R.local(u.part, x, y, z, OUT); e.x = OUT[0]; e.y = OUT[1]; e.z = OUT[2]; e.car = car || null; e.item = o.item || null; e.low = R.lower(u.part); e.h = car ? p.y-car.v.y : 0; if (R.first === undefined) R.first = R.t; }
  }
  /** piece of the ragdoll -> part of the body, side, kind of force */
  where(n, e) {
    const s = /R$/.test(n) ? 'r' : /L$/.test(n) ? 'l' : e.x > 0 ? 'l' : 'r', how = e.car ? 'blunt' : 'fall'; if (n === 'head') { if (e.z > .5) return [e.y > .3 ? 'brow' : e.y < -.3 ? 'mouth' : Math.abs(e.x) < .33 ? 'nose' : 'eye', s, how]; return ['head', s, how]; }
    if (n === 'chest') return [Math.abs(e.x) > .62 || e.y > .7 ? hash(e.max*97|0, 3) < .6 ? 'shoulder' : 'rib' : e.z < -.4 ? 'back' : 'chest', s, how]; if (n === 'pelvis') return [Math.abs(e.x) > .55 ? 'hip' : e.z < -.3 ? 'tail' : 'belly', s, how];
    if (/^arm/.test(n)) return [e.low === 'end' ? 'elbow' : e.low === 'start' ? 'shoulder' : 'arm', s, how]; if (/^fore/.test(n)) return [e.low === 'end' ? 'wrist' : e.low === 'start' ? 'elbow' : 'fore', s, how]; if (/^thigh/.test(n)) return [e.low === 'end' ? 'knee' : e.low === 'start' ? 'hip' : 'thigh', s, how]; return [e.low === 'end' ? 'ankle' : e.low === 'start' ? 'knee' : 'shin', s, how];
  }
  /** a body has come to rest: every piece is judged, the worst two or three places count */
  /** the street stays on the clothes where a body has touched it */
  dust(w, R) { const L = []; for (const n in R.hit || {}) { const e = R.hit[n]; if (e.car || n === 'head') continue; const [part, side] = this.where(n, e); if (!L.some(q => q[0] === part && q[1] === side)) L.push([part, side, clamp(.35+e.max/60+(R.slide || 0)*.12), e.max]); } if (!L.length) return; L.sort((a, b) => b[3]-a[3]); w.dirt = L.slice(0, 3).map(q => q.slice(0, 3)); w.dirt.t = this.g.time+420; }
  landed(w, R) {
    this.dust(w, R);
    R.judged = true; const L = [], seen = w.landed0 = [], T = R.hit || {}; for (const [part, side, how, J] of R.pre || []) { const q = this.judge(w, part, how, J); if (q) for (const c of q) L.push([c.r.lvl*1000+c.r.from, c, part, side]); }
    for (const n in T) { const e = T[n], [part, side, how] = this.where(n, e); seen.push([part, side, Math.round(e.max), e.car ? 'car' : 'ground']); const q = this.judge(w, part, how, e.max); if (q) for (const c of q) L.push([c.r.lvl*1000+c.r.from, c, part, side]); if (e.car && e.max > 26 && e.h > .85) { const c = this.judge(w, part, 'glass', 1+e.max/30); if (c) L.push([2000, c[0], part, side]); } if (e.item && e.max > 14) { const c = this.judge(w, part, 'edge', e.max*.8); if (c) L.push([c[0].r.lvl*1000, c[0], part, side]); } }
    if (R.slide > 1) { const low = T.foreL && (!T.foreR || T.foreL.max > T.foreR.max) ? 'l' : 'r', c = this.judge(w, R.slide > 2.6 ? 'fore' : 'wrist', 'slide', R.slide); if (c) L.push([c[0].r.lvl*1000, c[0], R.slide > 2.6 ? 'fore' : 'wrist', low]); if (R.slide > 1.6) { const k = this.judge(w, 'knee', 'slide', 5); if (k) L.push([900, k[0], 'knee', other(low)]); } }
    L.sort((a, b) => b[0]-a[0]); const at = new Set(), rows = new Set(), max = L[0]?.[0] > 3000 ? 3 : 2; let n = 0; for (const [, c, part, side] of L) { const K = PART[part].f+side; if (at.has(K+c.r.g) || rows.has(c.r.id) || n >= max) continue; at.add(K+c.r.g); rows.add(c.r.id); n++; this.add(w, c.r, part, side, c.J, { by:R.by || null }); } R.hit = null; R.pre = null; if (!n) this.show(w); return n;
  }
  /** a vehicle runs into somebody on foot: the bumper finds the leg before the body flies */
  bumped(w, c, R, x, z, yaw) { const v = c.v, sp = v.speed, dx = v.x-x, dz = v.z-z, lx = dx*Math.cos(yaw)-dz*Math.sin(yaw), s = lx > 0 ? 'l' : 'r', big = v.model.hei > 1.62, bike = v.bike; if (!R) return; const u = hash((w.id || 7)*5+(sp*9|0), 2), part = bike ? 'shin' : big ? u < .5 ? 'thigh' : 'hip' : u < .5 ? 'shin' : u < .85 ? 'knee' : 'thigh', m = bike ? Math.min(7, v.mass*.05+1.5) : 12; (R.pre ||= []).push([part, s, 'blunt', m*sp]); if (sp > 6 && !bike) R.pre.push([part === 'hip' ? 'thigh' : part, other(s), 'blunt', m*sp*.55]); R.by = c; this.C.crash.knock(w, c); }
  /** a blow with fist, foot or a thing: k = capsule, H = the point in the body and the point of what struck, lx lz = direction seen by the one who is hit */
  blow(V7, k, H7, lx, lz, d, how, foot, point) {
    const w = V7.me ? this.g.player : V7.o, C = V7.C7, o = k*7, y = V7.at.yaw || 0, c = Math.cos(y), s = Math.sin(y); let ux = H7[3]-H7[0], uy = H7[4]-H7[1], uz = H7[5]-H7[2]; const l = Math.hypot(ux, uy, uz); if (l < .01) { ux = -lx*c-lz*s; uz = lx*s-lz*c; uy = 0; } else { ux /= l; uy /= l; uz /= l; } const X = ux*c-uz*s, Z = ux*s+uz*c, L = Math.hypot(C[o+3]-C[o], C[o+4]-C[o+1], C[o+5]-C[o+2]) || 1, at = clamp(Math.hypot(H7[0]-C[o], H7[1]-C[o+1], H7[2]-C[o+2])/L); let side = X > 0 ? 'l' : 'r', part;
    if (k === 0) part = Z > .45 ? at < .52 ? 'mouth' : at < .70 ? Math.abs(X) < .30 ? 'nose' : 'eye' : at < .86 ? 'brow' : 'head' : Math.abs(X) > .75 && at < .7 && how === 'fist' ? 'ear' : 'head'; else if (k === 1) part = Z < -.35 ? 'back' : Math.abs(X) > .6 ? at > .7 ? 'shoulder' : 'rib' : at > .62 ? 'chest' : 'rib'; else if (k === 2) part = Z < -.35 ? 'back' : Math.abs(X) > .62 ? 'hip' : 'belly'; else { side = k === 3 || k === 4 || k === 7 || k === 8 ? 'l' : 'r'; part = k === 3 || k === 5 ? at < .3 ? 'shoulder' : 'arm' : k === 4 || k === 6 ? at > .85 ? 'hand' : at < .12 ? 'elbow' : 'fore' : k === 7 || k === 9 ? at > .8 ? 'knee' : at < .2 ? 'hip' : 'thigh' : at < .16 ? 'knee' : at > .86 ? 'ankle' : 'shin'; }
    if (part === 'mouth' && how === 'fist' && Math.abs(X) > .5) part = 'mouth'; const blade = how === 'blade', J = blade ? d*(point ? .9 : .7) : d*(how === 'fist' ? foot ? 2.05 : 1.32 : how === 'throw' ? 1.5 : 1.75); return this.hit(w, part, side, blade ? point ? 'point' : 'edge' : part === 'ear' ? 'slap' : 'blunt', J, { by:V7.by });
  }
  /** people inside a vehicle: change of speed (m/s) and from where: front, back, side (s = which side), roll */
  inside(w, dir, dv, s = 'l', o = {}) { const out = [], L = RIDE[dir] || RIDE.front; for (const [part, how, m, from] of L) { if (dv < from) continue; const q = this.judge(w, part === 'any' ? 'fore' : part, how, m*dv*(o.belt === 0 && how !== 'belt' ? 1.7 : 1)); if (q) out.push([q[0].r.lvl*1000+q[0].r.from, q[0], part === 'any' ? 'fore' : part]); } out.sort((a, b) => b[0]-a[0]); const had = []; for (const [, c, part] of out.slice(0, dv > 9 ? 3 : dv > 5 ? 2 : 1)) had.push(this.add(w, c.r, part, HEAD.test(part) || part === 'chest' ? s : hash((w.id || 7)*3, c.r.i) < .5 ? 'l' : 'r', c.J, o)); return had; }
  /** heat, smoke, gas, water, noise, current, bite, claw: k = dose, 1 = just enough */
  dose(w, how, k, part, side) { const P = { smoke:'lungs', gas:'eyes', water:'body', noise:'ears', current:'hand', bite:'shin', claw:'hand', heat:'fore', fear:'mind', faint:'mind', dry:'mind', sun:'mind', hunger:'mind', strain:'thigh' }; part ||= P[how] || 'fore'; if (w.inj?.some(e => e.r.how.includes(how) && e.t < 30)) return []; return this.hit(w, part, side || (Math.random() < .5 ? 'l' : 'r'), how, k); }
  /** a pane breaks beside somebody */
  glass(kind, x, z) { if (!/glass|stop|kiosk|box|pane|window/.test(kind || '')) return; for (const p of this.g.people.near) if (p.alive && !p.rag && !p.duty && dist2(p.x, p.z, x, z) < 1.5) this.hit(p, hash(p.id, 9) < .6 ? 'hand' : 'brow', hash(p.id, 4) < .5 ? 'l' : 'r', 'glass', 2.5); }
  /** great fright: most run, a few cannot breathe, an old heart may complain */
  fear(x, z, r = 30) { if (!Number.isFinite(x)) return; let n = 0; for (const p of this.g.people.near) { if (n > 1 || !p.alive || p.rag || p.duty || p.own || p.mission || p.crowd !== undefined || dist2(p.x, p.z, x, z) > r*r*.5) continue; const u = hash(p.id, 77), old = p.av.tags.includes('older'); if (old && u < .05) { this.hit(p, 'heart', 'l', 'fear', 2); n++; } else if (u > .96 && p.courage < .5) { this.hit(p, 'mind', 'l', 'fear', 2); n++; } } }
  // ------------------------------------------------------------------ getting better
  /** by = 1 first-aid kit, 2 pharmacy, nurse, medic, 3 hospital. Returns [names of what was put on] */
  treat(w, by) { const out = []; for (const e of w.inj || []) { if (e.r.lvl === 1 && !e.r.care.length) { e.fade = .4; continue; } if (e.care >= by) continue; let k = 1, n = 0; for (const c of e.r.care) { const q = CARE[c]; if (q.by > by) continue; (e.worn ||= []).includes(c) || e.worn.push(c); k = Math.min(k, q.k); n++; out.push(c); } if (n || by === 3) { e.care = by; e.rest = by === 3 ? Math.min(k, .55) : k; e.hop = 0; if (by >= e.r.lvl || by === 3) e.ok = true; } } if (w.inj) this.sum(w); return [...new Set(out)]; }
  /** everything is over */
  /** from the pharmacy: a pill hides the pain for ten minutes, plasters and a bandage are put on at once, the kit goes into the bag */
  bought(G) { const P = this.g.player, F = this.fig; if (G.fix === 'pill') { P.pill = this.g.time+600; this.sum(P); F.say(tr(WORDS.pills)); return; } if (G.fix === 'kit') { P.kits = (P.kits || 0)+1; return; } this.g.after(1.2, () => { const L = this.treat(P, G.fix === 'wrap' ? 2 : 1); if (L.length) F.say(tr(WORDS.done, { n:L.map(c => tr(CARE[c])).join(', ') })); }); }
  heal(w) { const d = w.dirt; w.dirt = null; if (!w.inj?.length) { if (d) this.show(w); return; } w.inj.length = 0; this.sum(w); }
  /** after the hospital: what cannot heal in an evening is dressed, the rest is gone */
  discharge(w) { const L = w.inj; if (!L) return; if (w.hero) return this.heal(w); for (let i = L.length-1; i >= 0; i--) { const e = L[i]; if (e.r.lvl < 2 || e.r.lvl === 4 && !e.r.care.length || e.r.g === 'air') L.splice(i, 1); else e.t += 120; } this.treat(w, 3); for (const e of L) { e.rest = Math.min(e.rest ?? 1, .4); if (e.worn) e.worn = e.worn.filter(c => c !== 'ice' && c !== 'tissue' && c !== 'mask' && c !== 'foil'); } this.sum(w); }
  names(w) { return (w.inj || []).map(e => tr(e.r)).join(', '); }
  worst(w) { let b = null; for (const e of w.inj || []) if (!b || e.r.lvl*100+e.r.from > b.r.lvl*100+b.r.from) b = e; return b; }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    const g = this.g, P = g.player, T = g.city; if (dt > 0) { for (const p of g.people.rags) this.ragged(p, p.rag, dt); if (P.hero.rag) this.ragged(P, P.hero.rag, dt); }
    if (dt > 0 && (this.t -= dt) <= 0) { const h = .25; this.t = h; for (const w of this.list) { if (w.gone) { this.list.delete(w); this.marks.free(w); continue; } const L = w.inj; let ch = false; for (let i = L.length-1; i >= 0; i--) { const e = L[i], q = e.r, was = e.t; e.t += h; if (w === P) { const life = SOON[q.lvl], left = life-(e.s += h), f = clamp(left/(life*.6)); if (left <= 0) { L.splice(i, 1); ch = true; } else if (Math.abs((e.fade ?? 1)-f) > .1) { e.fade = f; ch = true; } continue; } if (e.hop > 0) { e.hop -= h; ch ||= e.hop < 1.2; } if (q.t) { const left = q.t*(e.care ? .6 : 1)-e.t; if (left <= 0) { L.splice(i, 1); ch = true; if (w === P && q.lvl > 1) this.fig.better(e); continue; } const f = clamp(left/(q.t*.3)); if (f < 1 && Math.abs((e.fade ?? 1)-f) > .08) { e.fade = f; ch = true; } } if (q.deaf && was < q.deaf) ch = true; if (was < 40 && e.t >= 40 || was < 90 && e.t >= 90) ch = true; } if (w.pill && w.pill < g.time) { w.pill = 0; ch = true; } if (ch) this.sum(w); if (w !== P && w.an && w.an.ail !== w.ail) w.an.ail = w.ail; } }
    this.fig.update(dt);
  }
  ragged(w, R, dt) { if (!R) return; const h = R.y-this.g.city.T(R.x, R.z), sp = R.speed || 0; if (h < .45 && sp > 1.1) R.slide = (R.slide || 0)+sp*dt; if (!R.judged && R.t > .75 && (R.hit || R.pre) && (R.still > .18 || R.t > 3.2)) this.landed(w, R); }
}
