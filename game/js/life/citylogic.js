// Who everybody is: a place of work or none, a home, a purse, a day, and what happened to them today or this week. All of it comes from one number, so the same person always has the same life,
// and it is chosen so that it fits the place and the hour somebody is met at. The rows are in data/citylogic.js; nothing here knows a story or a picture. Explained in docs/MINDS.md
import { WORK, JOBS, TROUBLES, PRIVATE, HOMES, RIDES, AFTER, OUT, FIRMS, FLOORS, CALLED } from '../../data/citylogic.js';
import { clamp, hash, rng } from '../core/util.js';
const street = s => /^(שדר|דרך|כיכר|סמט|רחוב|גשר|טיילת|נמל)/.test(s) ? s : 'רחוב '+s, words = s => s ? s.split(' ') : [], pairs = o => Object.entries(o), draw = (L, r) => { let n = 0; for (const q of L) n += q[1]; if (n <= 0) return null; n *= r(); for (const q of L) if ((n -= q[1]) <= 0) return q[0]; return L[L.length-1][0]; }, code = s => { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h, 31)+s.charCodeAt(i)|0; return h>>>0; };
/** kind of a real business -> its row; kinds that are only a word on a sign (offices) have none */
export const ROW = {}; for (const k in WORK) for (const s of words(WORK[k].of)) ROW[s] = k;
/** everything that can happen to somebody: at work or not */
export const LOTS = { ...TROUBLES, ...PRIVATE };
const pick = (L, w, r) => { let n = 0; for (const q of L) n += w(q); if (n <= 0) return null; n *= r(); for (const q of L) if ((n -= w(q)) <= 0) return q; return L[L.length-1]; };
const COMMON = pairs(WORK).filter(([, W]) => W.n > 0 && !W.of && !/tower|office|flat/.test(W.in)).map(([k, W]) => [k, W.n]), NOWORK = pairs(JOBS).filter(([, J]) => J.free).map(([k, J]) => [k, J.free]), HAS = {}; for (const k in WORK) for (const j in WORK[k].roles) (HAS[j] ||= []).push([k, Math.max(.05, WORK[k].n*(WORK[k].roles[j] >= 1 ? .3 : WORK[k].roles[j]))]);
const OWN = pairs(PRIVATE).map(([k, q]) => [k, q[4].p ?? 1]), half = (a, i) => { const [m, f = m] = a.split('|'); return i ? f : m; };
/** how good or bad something was, from its meaning */
const taste = {}; for (const k in LOTS) { const v = {}, w = words(LOTS[k][0]), o = LOTS[k][4], f = {}; for (let i = 0; i < w.length; i += 2) v[w[i]] = +w[i+1]; const q = words(o.mood); for (let i = 0; i < q.length; i += 2) f[q[i]] = +q[i+1]; const bad = (f.sad || 0)+(f.anger || 0)+(f.fear || 0)*.6+(f.guilt || 0)*.7, joy = f.joy || 0; taste[k] = { bad, joy, k:joy > bad && joy > .1 ? 'goodnews' : bad > .1 && !(v.fun >= .4) ? 'badnews' : (v.fun || 0) >= .3 ? 'funnynews' : (v.good || 0)+(v.warm || 0) > .6 ? 'goodnews' : 'badnews', w:.12+bad*1.6+joy*1.3+(v.fun || 0)*.45+(v.show || 0)*.2+(v.need || 0)*.15 }; }
export const tasteOf = id => taste[id];
/** the city of the running game: all its real businesses and houses (not only the loaded ones, or a life would change with the way one came) and the names of its streets */
export function cityOf(g) {
  const D = g.city, G = g.graph, b = D?.buf, Z = g.biz; if (!b?.wp || !G || !Z) return null; const shops = [], houses = [], streets = [], had = new Set(); for (const [x, y, k] of Z.list) if (ROW[Z.kinds[k]]) shops.push([x, -y, Z.kinds[k]]);
  { const S = D.meta.q; let i = 0; D.meta.quarters.forEach(([a, c], n) => { for (const e = i+b.wn[n]; i < e; i++) houses.push([a*S+b.wp[i*2]/20, -c*S-b.wp[i*2+1]/20, b.wi[i], ['flat', 'office', 'tower', 'hotel'][b.wk[i]]]); }); }     // all of them, whether their quarter is loaded or not
  for (const l of G.links || []) { const n = G.names[l.name]; if (!n?.[0] || had.has(n[0])) continue; had.add(n[0]); const p = l.P[l.P.length>>1]; streets.push([n[0], n[1], p[0], p[2]]); } const near = (x, z) => { const S = G.streetAt(x, z); if (S?.[0]) return S; const n = G.nearest(x, z, undefined, 140, l => G.names[l.name][0]); return n ? G.names[n.l.name] : null; }; return new City({ shops, houses, streets, street:near });
}

export class City {
  /** shops: [x, z, kind] of the real businesses · houses: [x, z, id, tower|office|flat|hotel] · streets: [he, en, x, z] · street(x, z) -> [he, en] */
  constructor({ shops = [], houses = [], streets = [], street = null } = {}) { this.shops = shops.filter(s => ROW[s[2]]).map((s, i) => ({ x:s[0], z:s[1], kind:s[2], row:ROW[s[2]], id:'s'+i })); this.houses = houses; this.streets = streets.filter(s => s[0]); this.street = street || (() => null); this.F = new Map(); this.L = new Map(); this.N = new Map(); }
  /** shops or houses round a place, kept by squares of 128 m */
  round(A, o, d, n) { if (o.x === undefined) return A; const i = Math.round(o.x/128), j = Math.round(o.z/128), k = n+i+','+j; let L = this.N.get(k); if (!L) { if (this.N.size > 80) this.N.clear(); this.N.set(k, L = A.filter(q => Math.abs((q.x ?? q[0])-i*128)+Math.abs((q.z ?? q[1])-j*128) < d)); } return L; }
  /** the row of a real business */
  workAt(kind) { return ROW[kind] ? WORK[ROW[kind]] : null; }
  /** who sits in a house, floor by floor: always the same for the same house */
  floorsOf(id, type = 'office', n = type === 'tower' ? 6 : type === 'office' ? 3 : 1) {
    const c = type+id+':'+n; let L = this.F.get(c); if (L) return L; const r = rng(code(c)), had = new Set(); L = []; if (type === 'hotel') { this.F.set(c, L = [{ kind:'hotel', firm:FIRMS.hotel[r()*FIRMS.hotel.length|0], floor:0 }]); return L; }
    for (let i = 0, f = 1; i < n; i++) { let k, q = null, s = 0; do { k = draw(pairs(FLOORS[type] || FLOORS.office), r); const N = FIRMS[k] || []; q = N[r()*N.length|0] || null; } while (q && had.has(q) && ++s < 8); had.add(q); f += 1+(r()*(type === 'tower' ? 5 : 2)|0); L.push({ kind:k, firm:q, floor:f }); } this.F.set(c, L); return L;
  }
  /** what happens in one place on one day, or null: the same for everybody who works there */
  lotOf(key, kind, day) {
    const c = key+':'+day; let q = this.L.get(c); if (q !== undefined) return q; if (this.L.size > 1500) this.L.clear(); const W = WORK[kind], r = rng(code(c)), H = hoursOf(W, day%7); q = null;
    if (H && r() < .75) { const id = draw(words(W.trouble).filter(k => TROUBLES[k]).map(k => [k, TROUBLES[k][4].p ?? 1]), r); if (id) { const o = TROUBLES[id][4], [a, b] = o.at || [H[0]+.7, Math.max(H[0]+1.2, Math.min(H[1], H[0]+14)-.8)]; q = { id, h:+(a+(b-a)*r()).toFixed(2), day, work:true }; } } this.L.set(c, q); return q;
  }
  // ---------------------------------------------------------------- one life
  /** o: sex, old, job (words of JOBS, one is drawn), x, z, day (running number, day%7 = 0 on a Sunday), h (hour), out (is in the street now), at ({ key, kind, x, z }: works there) */
  life(seed, o = {}) { let L = null; if (o.h !== undefined && o.h < 4.5) o = { ...o, h:o.h+24, day:o.day-1 }; for (let k = 0; k < (o.out && !o.rally ? 7 : 1); k++) { L = this.make(k ? Math.imul(seed+k*613, 1640531527)>>>0 : seed, o); const s = o.h === undefined ? null : this.at(L, o.h); if (!o.out || s?.out) { L.now = s; break; } } if (o.rally) { const q = AFTER.kaplan; L.plan.push(L.now = { a:o.h-1, b:o.h+2, id:'kaplan', out:true, place:'rally', to:q, from:'home' }); L.plan.sort((p, q) => p.a-q.a); } else if (o.out && !L.now?.out) this.caught(L, o.h); L.id = seed; return L; }
  /** met in the street although the day says something else: there is always a small reason */
  caught(L, h) {
    const S = L.shift, wd = L.day%7, u = hash(L.seed%9973, Math.floor(h)), ok = (q, k) => h > q[2]-.3 && h < q[3] && (!q[6] || q[6].includes(wd)) && k; let q, from = 'home', id, to; if (S && h < S[0]) { id = 'towork'; to = HOMEWARD.work; } else if (S && h > S[1]) { id = 'homeward'; to = HOMEWARD.home; from = 'work'; } else { const A = S ? ['meeting', 'parcel', 'coffee', 'gift', 'bankrun', 'air'] : L.old ? ['bench', 'walk', 'super', 'parcel', 'doctor'] : h > 21 || h < 7 ? ['walk', 'dog', 'parking'] : ['walk', 'dog', 'super', 'parcel', 'plant', 'gift', 'keys', 'phone', 'haircut', 'coffee']; for (let i = 0; i < A.length && !q; i++) { id = A[Math.floor(u*A.length+i)%A.length]; const c = OUT[id] || AFTER[id]; if (ok(c, true)) q = c; } if (!q) { id = 'walk'; q = OUT.walk; } to = q; from = S ? 'work' : 'home'; }
    const a = Math.max(h-.25, 0); L.plan.push(L.now = { a, b:a+.9, id, out:true, place:q ? q[5] : 'corner', to, from }); L.plan.sort((p, n) => p.a-n.a);
  }
  make(seed, o) {
    const r = rng((seed*48271+11)>>>0), old = !!o.old, f = o.sex === 'f' ? 1 : 0, L = { seed, sex:o.sex || 'm', old, f, day:o.day ?? 4, job:null, J:null, work:null, home:null, love:null, plan:null, lots:[], tags:new Set(), now:null };
    if (o.at) { const P = o.at, W = WORK[P.kind]; L.job = o.job ? draw(words(o.job).map(j => [j, 1]), r) : role(W, r); L.work = this.placeOf(P.kind, P); } else if (o.job) { L.job = draw(words(o.job).map(j => [j, 1]), r); L.work = this.placeFor(L.job, r, o); } else if (old ? r() < .74 : r() < .2) { L.job = old ? 'pension' : draw(NOWORK.filter(q => !JOBS[q[0]].old), r); L.work = this.placeFor(L.job, r, o); } else this.trade(L, r, o);
    const J = L.J = JOBS[L.job], live = J.home, C = draw(HOMES.filter(h => h[5].includes(live)).map(h => [h, h[2]*(live === 'house' && h[3] > 25 ? 1.6 : 1)]), r) || HOMES[1], S = C[0] === '%s' && this.streets.length ? this.streets[r()*this.streets.length|0] : null, how = C[4] === 'foot' ? r() < .75 ? 'foot' : 'bike' : live === 'house' && r() < .6 || r() < .12 ? 'car' : C[4];
    L.home = { he:S ? street(S[0]) : C[0] === '%s' ? 'מרכז העיר' : C[0], en:S ? S[1] : C[0] === '%s' ? 'the middle of town' : C[1], x:S ? S[2] : null, z:S ? S[3] : null, min:S ? 4+(r()*11|0) : Math.round(C[3]*(.8+r()*.5)), how, live, cost:live === 'parents' ? C[6]*.25 : live === 'shared' ? C[6]*.62 : C[6] };
    L.love = r() < (old ? .6 : live === 'house' ? .8 : live === 'flat' ? .52 : .34) ? 'couple' : 'single'; this.fate(L); if (L.gone) { L.was = { job:L.job, J, work:L.work }; L.job = 'jobless'; L.J = JOBS.jobless; L.work = null; }
    const pay = J.earns*.72; L.broke = clamp(.3-(pay-L.home.cost-60)/520, 0, .85); L.purse = Math.round((20+pay*.35)*(.3+r()*1.5)*(1-L.broke*.7)); this.days(L, r); return L;
  }
  /** a place of work and what one does there */
  trade(L, r, o) {
    const u = r();
    if (u < .44) { const N = this.round(this.houses, o, 1100, 'h'), h = pick(N, q => q[3] === 'tower' ? 4 : q[3] === 'office' ? 1.2 : q[3] === 'hotel' ? 2 : .12, r); if (h) { const F = this.floorsOf(h[2], h[3]), q = F[r()*F.length|0]; L.job = role(WORK[q.kind], r); L.work = this.placeOf(q.kind, { key:h[3][0]+h[2]+'.'+q.floor, x:h[0], z:h[1], firm:q.firm, floor:q.floor, tower:h[3] === 'tower' }); return; } }
    if (u < .76) { const N = this.round(this.shops, o, 700, 's'), s = N[r()*N.length|0]; if (s) { L.job = role(WORK[s.row], r); L.work = this.placeOf(s.row, { key:s.id, x:s.x, z:s.z, shop:s.kind }); return; } }
    const k = draw(COMMON, r); L.job = role(WORK[k], r); L.work = this.placeOf(k, { key:k+(r()*9|0) });
  }
  /** somewhere where this job is done */
  placeFor(job, r, o = {}) {
    const J = JOBS[job]; if (J.free && !J.at) return null; const k = J.at || draw((HAS[job] || []).filter(q => q[1] > 0), r); if (!k) return null; const W = WORK[k];
    if (W.of) { const N = this.round(this.shops, o, 900, 'r').filter(s => s.row === k), s = N[r()*N.length|0]; if (s) return this.placeOf(k, { key:s.id, x:s.x, z:s.z, shop:s.kind }); }
    if (/tower|office|flat/.test(W.in) && !/state/.test(W.in)) { const N = this.round(this.houses, o, 1300, 'o'); for (let i = 0; i < 24 && N.length; i++) { const h = N[r()*N.length|0], q = W.in.includes(h[3]) && this.floorsOf(h[2], h[3]).find(q => q.kind === k); if (q) return this.placeOf(k, { key:h[3][0]+h[2]+'.'+q.floor, x:h[0], z:h[1], firm:q.firm, floor:q.floor, tower:h[3] === 'tower' }); } }
    return this.placeOf(k, { key:k+(r()*9|0) });
  }
  /** what a place is called: a real business only by its kind and street, an office by its invented company */
  placeOf(kind, q) { const W = WORK[kind], S = q.x !== undefined ? this.street(q.x, q.z) : null, C = CALLED[q.shop] || [W.he, W.en], firm = q.firm || (FIRMS[kind] && !q.shop ? FIRMS[kind][code(q.key)%FIRMS[kind].length] : null); return { kind, key:q.key, x:q.x, z:q.z, shop:q.shop, firm, floor:q.floor || 0, tower:!!q.tower, he:C[0]+(S ? ' ב'+street(S[0]) : ''), en:C[1]+(S ? ' on '+S[1] : ''), what:C }; }
  /** what happened: at work the same for everybody who was there, at home everybody has his own. Strong things stay for days */
  fate(L) {
    const W = L.work, D = L.day, s = L.seed, add = (id, h, ago, work) => { if (L.lots.some(q => q.id === id)) return; const q = LOTS[id], o = q[4]; L.lots.push({ id, h, ago, work, q, o, ...taste[id] }); if (o.tag && !(o.tag === 'free' && ago > 1)) L.tags.add(o.tag); };
    if (W && L.job !== 'student' && L.job !== 'newcomer') for (let k = 0; k < 9; k++) { const q = this.lotOf(W.key, W.kind, D-k); if (!q) continue; const o = TROUBLES[q.id][4]; if ((o.days || 1) <= k) continue; const S = shiftOf(W.kind, s, D-k, L.job); if (!S || q.h < S[0]-.2 || q.h > S[1]) continue; if (hash(s%99991, D-k+3) >= (o.hits || .4)) continue; add(q.id, q.h, k, true); if (q.id === 'layoff' && k > 0) { L.gone = k; L.lots = L.lots.filter(q => q.ago >= k); } }
    for (let k = 0; k < 9; k++) { const u = rng((s*31+(D-k)*101)>>>0); if (u() > .2) continue; const id = draw(OWN.filter(([id]) => { const w = PRIVATE[id][4].only; return !w || (w === 'couple' || w === 'single' ? L.love === w : w === 'old' ? L.old : w === 'young' ? !L.old : L.job === w); }), u); if (id && (PRIVATE[id][4].days || 1) > k) add(id, 6+u()*2.4, k, false); }
    if (L.tags.has('inlove') && L.love === 'single' && hash(s, 9) < .5) L.love = 'new'; L.lots.sort((a, b) => b.w/(1+b.ago*.35)-a.w/(1+a.ago*.35));
  }
  // ---------------------------------------------------------------- one day
  /** what somebody does from morning to night: [{ a, b, id, out, place, to, from }], out = is in the street or can be met there */
  days(L, r) {
    const P = L.plan = [], wd = L.day%7, W = L.work, ride = L.home.min/60, S = L.shift = W ? shiftOf(W.kind, L.seed, L.day, L.job) : null, push = (a, b, id, q) => { if (b-a > .04) P.push({ a, b, id, ...q }); return Math.max(a, b); }, fit = (A, id, t) => { const q = A[id]; return !!q && t > q[2]-.6 && t < q[3] && (!q[6] || q[6].includes(wd)) && (q[7] !== 'single' || L.love !== 'couple') && !(L.old && /^(bar|gym|date|second|rehearsal|course)$/.test(id)); };
    const late = L.lots.some(q => q.id === 'locked_out' && !q.ago) ? .6 : r() < RIDES[L.home.how][2] ? .2+r()*.4 : 0; let t;
    if (S) {
      const go = Math.max(4, S[0]-ride-.08); push(0, go, 'home', { place:'home' }); t = S[0]+late; const last = Math.min(.34, t-go); push(go, t-last, 'ride', { place:'far', to:HOMEWARD.work, from:'home', late }); push(t-last, t, 'towork', { out:true, place:STREET[r()*4|0], to:HOMEWARD.work, from:'home', late:late > 0 }); L.late = late;
      const O = [], len = S[1]-t; if (t < 12.4 && S[1] > 14 && r() < .8) O.push(['lunch', 12+r()*1.3]); else if (t < 18.5 && S[1] > 21 && r() < .5) O.push(['coffee', 16.5+r()*1.6]); for (const k of ['coffee', 'air', 'meeting', 'parcel', 'gift', 'plant', 'bankrun', 'phone']) if (O.length < 4 && r() < (k === 'air' ? .42 : k === 'coffee' ? .3 : .09)) O.push([k, t+.8+r()*Math.max(.2, len-1.8)]); const quit = L.lots.find(q => !q.ago && q.work && /^(layoff|quit|strike|antiquities)$/.test(q.id)), end = quit ? Math.min(S[1], quit.h+.4) : S[1];
      O.sort((a, b) => a[1]-b[1]); for (const [id, h] of O) { if (h < t+.4 || h > end-.5 || !fit(OUT, id, h) && id !== 'air') continue; t = push(t, h, 'work', { place:'work' }); const q = OUT[id]; t = push(t, h+q[4]*(.8+r()*.5), id, { out:true, place:id === 'air' && W.tower ? 'entrance' : q[5], to:q, from:'work' }); } t = push(t, end, 'work', { place:'work' }); if (quit && end < 17) { const q = r() < .6 ? OUT.bench : OUT.walk; t = push(t, t+1+r(), q === OUT.bench ? 'bench' : 'walk', { out:true, place:q[5], to:q, from:'work' }); if (r() < .7) t = push(t, t+1+r()*.8, 'lunch', { out:true, place:'terrace', to:OUT.lunch, from:'street' }); } this.evening(L, r, t, 'work', fit, push);
    } else {
      const old = L.old || L.job === 'pension', night = W && shiftOf(W.kind, L.seed, L.day-1, L.job), up = night && night[1] > 24.5 ? 11+r()*1.5 : old ? 6.3+r()*1.4 : L.job === 'parent' ? 6+r() : 7.6+r()*2.6; t = push(0, up, 'home', { place:'home' }); const pool = old ? ['bench', 'walk', 'super', 'market_', 'doctor', 'cards', 'parcel', 'keys'] : L.job === 'jobless' ? ['interview', 'walk', 'beach', 'bench', 'super', 'parcel'] : L.job === 'parent' ? ['walk', 'super', 'doctor', 'bench', 'lunch', 'market_'] : ['lunch', 'beach', 'market_', 'walk', 'gym', 'super', 'haircut', 'gift', 'plant', 'phone', 'dog', 'keys', 'coffee'];
      let from = 'home', n = old ? 2+(r()*3|0) : 2+(r()*2.6|0); for (let i = 0; i < 7 && n > 0 && t < 17.5 && pool.length; i++) { const id = pool.splice(r()*pool.length|0, 1)[0], q = AFTER[id] || OUT[id], h = Math.max(t, (q ? q[2] : 8)-.2)+.15+r()*1.1; if (!q || !fit(AFTER[id] ? AFTER : OUT, id, h)) continue; if (h-t > .5) { t = push(t, h, 'home', { place:'home' }); from = 'home'; } else t = h; t = this.visit(id, q, t, from, r, push); from = 'street'; n--; if (r() < .45) { t = push(t, t+.25, 'homeward', { out:true, place:STREET[r()*4|0], to:HOMEWARD.home, from }); from = 'home'; } } if (from === 'home' || t < 17.5) { t = push(t, Math.max(t+.5, 17.6+r()*1.5), 'home', { place:'home' }); from = 'home'; } this.evening(L, r, t, from, fit, push);
    }
    for (let i = P.length-1; i > 0; i--) if (P[i].id === P[i-1].id && !P[i].out) { P[i-1].b = P[i].b; P.splice(i, 1); }
  }
  /** one errand: the way there is always in the street, being there not always */
  visit(id, q, t, from, r, push) { const inside = /inside|far|home/.test(q[5]); if (!inside) return push(t, t+q[4]*(.75+r()*.6), id, { out:true, place:q[5], to:q, from }); t = push(t, t+.22, 'to_'+id, { out:true, place:STREET[r()*4|0], to:q, from }); return push(t, t+q[4]*(.8+r()*.4), id, { place:q[5], to:q, from }); }
  evening(L, r, t, from, fit, push) {
    const wd = L.day%7, home = () => { t = push(t, t+Math.min(.34, L.home.min/60), 'homeward', { out:true, place:STREET[r()*4|0], to:HOMEWARD.home, from }); if (L.home.min > 22) t = push(t, t+L.home.min/60-.34, 'ride', { place:'far', to:HOMEWARD.home, from }); push(t, 32, 'home', { place:'home' }); };
    const A = words(L.J.after).filter(k => k !== 'home' && k !== 'sleep'); if (L.tags.has('date')) A.unshift('date'); if (wd === 5 && r() < .6) A.unshift('parents'); if (wd === 6 && r() < (L.gone || L.lots.some(q => q.bad > .3) ? .55 : .3)) A.unshift('kaplan'); if ((wd === 4 || wd === 5) && !A.includes('bar')) A.push('bar'); const n = L.old || t > 22 ? 1 : 1+(r() < .4), go = L.job === 'pension' ? .5 : /sleep/.test(L.J.after) ? .35 : .68; let i = 0;
    for (const id of A) { if (i >= n || t > 25.5) break; const q = AFTER[id]; if (!q || id !== 'kaplan' && id !== 'date' && r() > go) continue; const h = Math.max(t, q[2]+r()*.6); if (!fit(AFTER, id, h) || id === 'date' && L.love === 'couple') continue; if (h-t > .7) { if (h-t > 1.6 && from === 'work' && L.home.min > 26) continue; t = push(t, h, 'home', { place:'home' }); from = 'home'; } t = this.visit(id, q, Math.max(t, h), from, r, push); from = 'street'; i++; }
    if (from === 'home') push(t, 32, 'home', { place:'home' }); else home();
  }
  at(L, h) { for (const s of L.plan) if (h >= s.a && h < s.b) return s; return null; }
  /** where to and where from, in words: [he, en] */
  to(L, s = L.now) { if (!s) return null; if (s.to === HOMEWARD.work) return HOMEWARD.work; if (s.to === HOMEWARD.home) return L.home.x !== null ? HOMEWARD.home : [`הביתה, ל${L.home.he.replace(/^הצפון/, 'צפון')}`, 'home to '+L.home.en]; return s.to ? [s.to[0], s.to[1]] : null; }
  from(L, s = L.now) { return !s ? null : s.from === 'work' && (L.work || L.was) ? ['מהעבודה', 'from work'] : s.from === 'home' ? ['מהבית', 'from home'] : null; }
}
const HOMEWARD = { work:['לעבודה', 'to work'], home:['הביתה', 'home'] }, STREET = ['corner', 'boulevard', 'entrance', 'corner'];
/** somebody of this kind of place: the few who are always there and the many */
function role(W, r) { const L = pairs(W.roles); let s = 0; for (const [, n] of L) s += n >= 1 ? .07*n : n; s *= r(); for (const [k, n] of L) if ((s -= n >= 1 ? .07*n : n) <= 0) return k; return L[L.length-1][0]; }
const hoursOf = (W, wd) => wd === 5 ? W.fri : wd === 6 ? W.shabbat : W.hours;
/** the working hours of one person on one day, or null = a day off */
export function shiftOf(kind, seed, day, job) {
  const W = WORK[kind], wd = ((day%7)+7)%7, H = hoursOf(W, wd); if (!H || W.only) return null; const [a, b] = H, u = hash(seed%9973, 41), T = W.turns || 1, week = Math.floor(day/7); if (job === 'student' || job === 'newcomer') { if (hash(seed%9973, wd+60) > .62) return null; const s = job === 'newcomer' ? 8.5 : 9+Math.floor(hash(seed%997, wd+70)*4); return [s, s+(job === 'newcomer' ? 4 : 3+hash(seed%997, wd+80)*3)]; }
  if (hash(seed%9973, wd+50) > (T > 1 || W.shabbat ? .72 : .95)) return null; if (T === 1) { const n = Math.min(b-a, 8.2+hash(seed%997, 42)*1.4), s = a+u*Math.max(0, Math.min(1.4, b-a-n)); return [s, s+n]; }
  const k = Math.floor(hash(seed%9973, week+43)*T), n = (b-a)/T; if (b-a >= 24) return [7+k*8, 15+k*8]; return [a+n*k-(k ? .2 : 0), a+n*(k+1)+(k < T-1 ? .2 : 0)];
}
// -------------------------------------------------------------------- into the head
/** a person says about himself: 'אני מתכנתת' / 'a programmer' */
export const jobName = (L, en) => half(L.J[en ? 'en' : 'he'], L.f);
/** how others call him: 'המתכנתת', 'עורכת הדין', 'העובד הסוציאלי' */
export function calledBy(L, en) { const J = L.J; if (en) return half(J.en, L.f).replace(/^(an?|the) /, 'the '); if (J.the) return half(J.the, L.f); const w = half(J.he, L.f).split(' '); return J.star ? w.map(q => 'ה'+q).join(' ') : w.length > 1 ? w[0]+' ה'+w.slice(1).join(' ') : 'ה'+w[0]; }
/** what happened as words after 'who' or 'that': 'פוטרה מהעבודה' */
export const lotText = (q, f, en) => q.q[en ? 3 : 2].replace(/\{([^|}]*)\|([^}]*)\}/g, (_, a, b) => f ? b : a);
/** a life in one line */
export function whoIs(L, en) { const W = L.work, w = W ? en ? ` at ${W.firm ? W.firm[1]+', ' : ''}${W.en}` : W.firm ? ` ב״${W.firm[0]}״, ${W.he}` : ` ב${W.he}` : ''; return en ? `${jobName(L, 1)}${w}, lives in ${L.home.en}` : `${jobName(L, 0)}${w}, ${L.f ? 'גרה' : 'גר'} ב${L.home.he.replace(/^הצפון/, 'צפון')}`; }
const FEELS = { anger:0, fear:1, joy:2, sad:3, guilt:4, love:5, wonder:6 }, BOSS = /^(boss|kiosk|florist|greengrocer|baker|foreman)$/;
/** gives a mind its life: needs by the hour, the mood of the day, what is in the hands, what there is to tell */
export function put(m, L, h) {
  m.life = L; const J = L.J, s = L.now, bend = (t, k = 1) => { const w = words(t); for (let i = 0; i < w.length; i += 2) m.bend(w[i], +w[i+1]*k); }; bend(J.mind, .8); if (J.tag) m.tags.add(J.tag); if (L.love === 'couple') { if (!m.partner) m.tags.delete('single'); } else if (!m.partner) m.tags.add('single'); m.N[4] = clamp(m.N[4]*.3+L.broke); const up = L.plan[0]?.b ?? 7, since = clamp((h-up)/16); m.N[2] = clamp(m.N[2]*.5+since*.5+(h > 23 ? .15 : 0)); const eat = h < 9.5 ? .35 : h < 12 ? .15+(h-9.5)*.12 : h < 14.5 ? .45 : h < 18 ? .1+(h-14.5)*.07 : h < 21 ? .45 : .2; m.N[1] = clamp(m.N[1]*.5+eat); if (s?.late) m.N[0] = clamp(m.N[0]+.45); else if (s?.id === 'towork') m.N[0] = clamp(m.N[0]+.2); else if (s?.from !== 'work' && s?.out) m.N[0] = clamp(m.N[0]-.15);
  let low = null; const know = []; for (const q of L.lots) { if (!q.ago && q.h > h) continue; const f = q.ago ? Math.max(.3, 1-q.ago*.16) : 1; bend(q.o.bend, f); const w = words(q.o.mood); for (let i = 0; i < w.length; i += 2) { low ||= new Float32Array(7); const k = FEELS[w[i]]; low[k] = Math.max(low[k], +w[i+1]*f); } know.push(q); } m.low = low; if (low) for (let i = 0; i < 7; i++) if (m.E[i] < low[i]) m.E[i] = low[i];
  m.news = know.find(q => q.w > .2) || null; for (const t of L.tags) if (t !== 'free') m.tags.add(t); if (m.news) m.tags.add('news'); if (low && low[3] > .24) m.tags.add('low'); if (low && low[0] > .11) m.tags.add('cross'); if (low && low[2] > .3) m.tags.add('glad'); if (J.earns >= 430 && L.broke < .35 || L.old || /^(nurse|orderly|social|teacher|police|soldier|carer|librarian)$/.test(L.job)) m.tags.add('honest'); if (BOSS.test(L.job) && hash(L.seed%997, 5) < .6) m.tags.add('hiring'); return m;
}
