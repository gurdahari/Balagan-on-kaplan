// The diary of the city: which small gatherings stand where today, the Saturday evening on Kaplan, days of strike, a tent camp, a feast. It draws a plan once a day, keeps it when the game is closed, tells the phone and
// puts people where they belong: small ones through small.js, the rally only when the player comes near (nobody walks for nobody). Rows, places and texts: data/calendar.js. In tests (?manual) it sleeps until cal.on = true.
import { clamp, rng, dist2, idle } from '../core/util.js';
import { store, t } from '../core/i18n.js';
import { MARCHES, SPOTS, ROWS, COUNT, SPECIAL, SATURDAY, FROM, NEWS, PAGE } from '../../data/calendar.js';
import { GROUPS } from '../../data/groups.js';
import { PLACE, COURSE } from '../../data/rally.js';
const rnd = Math.random, any = (L, r = rnd) => L[Math.floor(r()*L.length)], hm = h => String(Math.floor(h%24)).padStart(2, '0')+':'+String(Math.floor(h%1*60)).padStart(2, '0'), NEAR = 430, FAR = 950;
const ICON = 'M4 6h16v14H4z M4 10h16 M8 3v4 M16 3v4 M8 14h3 M13 14h3 M8 17h3';
export class Calendar {
  constructor(r) { this.r = r; this.g = r.g; this.S = store.get('calendar', null) || { n:0, wd:-1, news:.5, side:0, last:{}, plan:[], seed:Math.floor(rnd()*1e6) }; for (const q of this.S.plan) if (q.s === 1) q.s = 0; /* the game was closed while they stood there */ this.run = new Map(); this.t = 0; this.far = 0; this.mine = null; this.after = -99; this.on = !/[?&]manual\b/.test(location.search); }
  get wd() { return this.g.life?.day ?? 4; }
  /** hours since the first day of this diary */
  get now() { return this.S.n*24+this.g.sky.hours; }
  save() { store.set('calendar', this.S); }
  /** a new story begins on a Saturday afternoon, with an empty diary: three minutes later people walk to Kaplan */
  fresh() { const g = this.g; if (this.r.on) this.r.stop(); g.sky.set(16.1, 'clear'); if (g.life) { g.life.day = 6; store.set('day', 6); } this.S = { n:0, wd:-1, news:.5, side:0, last:{}, plan:[], seed:Math.floor(rnd()*1e6) }; this.run.clear(); this.mine = null; this.save(); }
  // ------------------------------------------------------------------ the plan of a day
  /** a new day: the news of the season go up and down, and what is on is drawn. Whatever still runs from yesterday stays */
  draw(wd) {
    const S = this.S; S.n++; S.wd = wd; const r = rng(S.seed+S.n*7919), A = S.n*24, D = S.n; S.news = clamp(.5+(S.news-.5)*.82+(r()-.5)*.4, .08, 1); S.plan = S.plan.filter(q => q.a1 > A && q.s < 2); const L = S.plan, used = new Set(L.map(q => q.spot)), types = new Set(L.map(q => q.type));
    const add = (type, spot, at, len, o) => { const G = GROUPS[type], P = SPOTS[spot]; if (!G || !P || used.has(spot)) return null; used.add(spot); types.add(type); const n = Math.min(P.max, Math.round((G.n[0]+r()*(G.n[1]-G.n[0]))*(G.camp ? .75+S.news*.6 : 1))); if (G.camp) S.side += G.camp === 'for' ? 1 : -1; const q = { k:'small', type, spot, a0:A+at, a1:A+at+len, n, seed:Math.floor(r()*1e6), s:0, ...o }; L.push(q); return q; }, news = (k, at, o) => L.push({ k:'news', id:k, a0:A+at, a1:A+at+5, s:0, i:Math.floor(r()*NEWS[k].length), ...o });
    const special = k => { const q = SPECIAL[k]; if (!q.days.includes(wd) || D-(S.last[k] ?? -99) < q.gap || r() > q.p*(.6+.8*S.news)) return false; S.last[k] = D; return true; };
    if (special('strike')) { news('strike', 8); add('teachers', 'cityhall', 10, 6, { n:50 }); add('doctors', 'hospital', 10.5, 6, { n:34 }); add('taxi', 'sarona', 10, 5, { n:28 }); }
    if (special('camp')) { const q = SPECIAL.camp.last, d = q[0]+Math.floor(r()*(q[1]-q[0]+1)); news('camp', 9); add('tenants', 'rothschild', 9, d*24+8, { n:22 }); }
    if (special('block')) { const q = SPECIAL.block.at, h = q[0]+r()*(q[1]-q[0]); news('block', h+.05); L.push({ k:'block', a0:A+h, a1:A+h+4, s:0 }); }
    if (special('party')) { const q = SPECIAL.party.at, h = q[0]+r()*(q[1]-q[0]); news('party', h-1.5); add('party', 'rabin', h, 3.4, { n:58 }); }
    if (!L.some(q => q.k === 'block') && special('march')) { const [a, b] = any(MARCHES.ways, r), L = MARCHES.types.filter(t => { const c = GROUPS[t].camp; return !c || (c === 'for' ? S.side < 1 : S.side > -1); }), h = SPECIAL.march.at[0]+r()*(SPECIAL.march.at[1]-SPECIAL.march.at[0]), n = MARCHES.n; if (add(any(L, r), a, h, 20, { to:b, n:Math.round(n[0]+r()*(n[1]-n[0])) })) { used.add(b); used.add('habima'); news('march', h-.9); } }
    if (wd === 6) this.saturday(r, A, news, add);
    if (wd === 5 && r() < .85) { add('friday_l', 'corner_l', 10.6+r()*.3, 3.4); add('friday_r', 'corner_r', 10.6+r()*.3, 3.4); }
    for (let i = 0, k = 0; i < COUNT[wd] && k < 20; k++) {
      const Q = ROWS.filter(q => q[2].includes(wd) && !types.has(q[0]) && !/friday/.test(q[0]) && q[1].some(s => !used.has(s))), w = q => { const c = GROUPS[q[0]].camp; return q[6]*(c ? clamp(1-(c === 'for' ? 1 : -1)*S.side*.4, .1, 2.4) : 1); }; if (!Q.length) break; let u = r()*Q.reduce((s, q) => s+w(q), 0), q = Q[0]; for (const c of Q) if ((u -= w(c)) <= 0) { q = c; break; }
      const at = q[3]+r()*(q[4]-q[3]); if (add(q[0], any(q[1].filter(s => !used.has(s)), r), at, q[5]*(.8+r()*.5))) i++;
    }
    L.sort((a, b) => a.a0-b.a0); this.save();
  }
  /** every Saturday evening Kaplan is full, one week the right, the next week the left: how full follows the news; now and then it rains */
  saturday(r, A, news, add) {
    const S = this.S, Q = SATURDAY, first = !S.sat, h = this.g.sky.hours; S.sat = (S.sat || 0)+1;
    const right = S.era !== 2026, era = S.era = right ? 2026 : 2023, size = first ? 1 : clamp(.42+S.news*.72, .45, 1.12), rain = !first && r() < Q.rain;
    news(rain ? 'rain' : size < .68 ? 'small' : right ? 'right' : 'rally', S.n === 1 && h > 10 ? Math.min(18.2, h+.8) : 11, { a1:A+Q.from }); if (S.n > 1 || h < Q.build) news('shut', Q.build); S.plan.push({ k:'rally', era, b0:A+Q.build, a0:A+Q.from, a1:A+Q.to, size:+size.toFixed(2), rain, s:0 });
    if (r() < Q.counter) add(any(Q.types[era], r), any(Q.spots, r), 19+r()*.6, 3, { n:Math.round(24+r()*30) });
  }
  // ------------------------------------------------------------------ day by day
  update(dt) {
    if (!this.on || !(dt > 0) || (this.t -= dt) > 0) return; this.t = .7; const g = this.g, S = this.S; if (!g.started || !g.life || g.state !== 'play') return; if (!this.app) { this.app = true; g.missions?.phone?.add({ k:'on', color:'#7a4fa3', icon:ICON, t:PAGE.t, f:p => this.page(p) }); } if (S.wd !== this.wd) this.draw(this.wd);
    const A = this.now, m = g.missions?.run; if (!this.r.on && !this.r.busy) g.sky.speed = (m && !m.M?.rally && S.plan.some(q => q.k === 'rally' && !q.s && A > q.a0-3.5 && A < q.a0+1) ? .2 : 1)/60; /* whoever is busy on a Saturday afternoon does not miss the evening */
    for (const q of S.plan) { if (q.k === 'news') { if (!q.s && A >= q.a0) { q.s = 2; if (A < q.a1) this.tell(q.id, q.i); this.save(); } } else if (q.k === 'small') this.small(q, A, m); else this.rally(q, A, m); }
  }
  /** a small gathering begins where nobody is looking, and goes home when its time is over */
  small(q, A, m) {
    const g = this.g, R = this.r.small, P = SPOTS[q.spot]; let s = this.run.get(q); if (s?.phase === 'over') { this.run.delete(q); q.s = 2; this.save(); return; } if (s) { if (A > q.a1) { s.end(); q.s = 2; } else if (A < q.a0-.6) { s.clear(); this.run.delete(q); q.s = 0; } return; }
    if (q.s || A < q.a0 || A > q.a1-.4) { if (!q.s && A > q.a1) q.s = 2; return; } const [x, z] = P.at, p = g.player.pos, d = Math.sqrt(dist2(x, z, p.x, p.z)); if (m && d < 260 || this.r.course.seen(x, z, 75)) return; s = R.put({ type:q.type, at:P.at, n:q.n, seed:q.seed, secs:q.to ? 150 : 1e9, now:A > q.a0+.8 || d > 260, ...(q.to ? { march:{ to:SPOTS[q.to].at, shape:SPOTS[q.to].shape, after:MARCHES.wait } } : null), ...(P.shape ? { shape:P.shape } : null) }); if (s) { q.s = 1; this.run.set(q, s); this.save(); }
  }
  /** the rally on Kaplan, or (block) a few thousand who sit down on the Ayalon at short notice. It is built when the player comes near, in the part of the evening that belongs to the hour, and taken down when he is far away for a while */
  rally(q, A, m) {
    const g = this.g, r = this.r, h = g.sky.hours, p = g.player.pos, dx = Math.max(PLACE.x0-p.x, 0, p.x-PLACE.x1), dz = Math.max(PLACE.z0-p.z, 0, p.z-PLACE.z1), d = Math.min(Math.hypot(dx, dz), Math.hypot(p.x-667, p.z+256)); if (q.rain && !this.wet && A > q.a0-.6 && A < q.a1) { this.wet = true; g.sky.set(undefined, 'rain'); }
    const U = r.setup; if (q.k === 'rally') { // the stage goes up from half past two on, whenever somebody is near enough to see it
      if (U.on) { U.gone = d > FAR ? (U.gone || 0)+.7 : 0; if (m && !m.M?.rally || A < q.b0-.1 || q.s === 2 && !r.on && !r.busy || U.gone > 40) U.clear(); } else if (!U.busy && !m && !q.s && q.b0 && A >= q.b0 && A < q.a0-.35 && d < NEAR && !r.on && !r.busy) U.begin(q); }
    if (this.mine === q) { this.shut = false; if (!r.on && !r.busy) { this.mine = null; q.s = 2; if (q.k === 'rally') { this.after = A; this.dry(); if (d < 700) this.tell('open'); } this.save(); return; } if (m && !m.M?.rally && r.on) { r.stop(); this.mine = null; return; } this.far = d > FAR ? this.far+.7 : 0; if (this.far > 40 && r.on) { r.stop(); this.mine = null; } return; }
    if (q.k === 'rally' && !r.on && !r.busy) { const w = q.s < 2 && A > (q.b0 ?? q.a0-.5) && A < q.a1 && !(m && !m.M?.rally) /* a mission needs its streets */; if (w !== !!this.shut) { this.shut = w; r.drain(w); } } if (q.s === 2) return; if (r.on && A > q.a0 && A < q.a1) { q.s = 2; return; } if (q.k === 'block') { const e = A-q.a0; if (e > 3) { q.s = 2; return; } if (e < 0 || m || r.on || r.busy || d > NEAR || r.street0 > 0 || dist2(p.x, p.z, 667, -256) < 150*150) return; this.mine = q; this.far = 0; r.start(2026, { phase:e < .8 ? 'march' : e < 1.9 ? 'sit' : 'clear', size:.2+.12*this.S.news, bare:true }); return; } if (A > q.a1-.6) { q.s = 2; this.after = q.a1; this.dry(); return; } if (A < q.a0-(U.on ? .3 : 0) || m || r.on || r.busy || d > NEAR || !g.player.alive || g.player.seq && !U.on) return; const F = Object.keys(COURSE).find(k => h >= COURSE[k].from-.06 && h < COURSE[k].to) || 'arrive'; this.mine = q; this.far = 0;
    const era = q.era || 2023; if (U.on) { r.start(era, { phase:'arrive', size:q.size, soft:true, step:idle }).then(() => { if (r.on && r.street0 > 0) g.hud?.title(t(r.R), t(r.R.sub), 5200); }); return; } // the stage stands: people simply come, nothing is loaded in front of the player
    if (r.street0 > 0) { if (g.player.car && h < 18.6) { this.mine = null; return; } g.evening(era, { phase:F, hours:h, size:q.size, at:[p.x, p.z, g.player.yaw], weather:q.rain ? 'rain' : undefined }); } else r.start(era, { phase:F, size:q.size });
  }
  dry() { if (this.wet) { this.wet = false; if (this.g.sky.weather === 'rain') this.g.sky.set(undefined, 'clear'); } }
  // ------------------------------------------------------------------ what others want to know
  /** a message on the phone, or a news flash while the car radio plays */
  tell(k, i) {
    const g = this.g, q = NEWS[k], [w, he, en] = q[i ?? Math.floor(rnd()*q.length)], R = g.scape?.radio, s = { he, en }; if (w !== 'group' && g.player.car && R?.d && !R.quiet && !R.out) { const d = R.d, ms = 2200+t(s).length*70, v = d.g?.gain.value; R.rustle(); R.show(t(R.st), t(PAGE.flash)); g.hud?.subtitle(t(PAGE.voice), t(s), ms); if (v) { d.g.gain.setTargetAtTime(v*.3, R.now, .12); g.after(ms/1000, () => { if (R.d === d) d.g.gain.setTargetAtTime(v, R.now, .4); }); } return; } g.missions?.sms(FROM[w], s);
  }
  /** how many more people than usual look for a table here: after a rally everybody around Kaplan is hungry */
  hungry(x, z) { const d = this.now-this.after; return d > 0 && d < 2.4 || this.r.on && this.r.phase === 'home' ? Math.hypot(Math.max(PLACE.x0-x, 0, x-PLACE.x1), Math.max(PLACE.z0-z, 0, z-PLACE.z1)) < 420 ? 2.1 : 1 : 1; }
  /** the page on the phone: what is on today and where; the way there is shown for the small ones only, Kaplan on a Saturday evening finds everybody by itself */
  page(ph) {
    const g = this.g, A = this.now, S = this.S, a = S.n*24, L = S.plan.filter(q => q.k !== 'news' && q.a0 < a+24 && q.a1 > a).map(q => { const P = SPOTS[q.spot], now = this.run.get(q), [x, z] = now ? [now.x, now.z] : q.k === 'rally' ? [-120, -46] : q.k === 'block' ? [360, -84] : P.at, on = A >= q.a0 && A < q.a1 && q.s < 2, G = GROUPS[q.type]; return { t:PAGE[q.k] ? t(PAGE[q.era === 2026 ? 'right' : q.k]) : t({ he:G.name[0], en:G.name[1] }), s:q.to ? t({ he:P.he+' אל '+SPOTS[q.to].he, en:P.en+' to '+SPOTS[q.to].en }) : P ? t(P) : '', r:q.s === 2 || A > q.a1 ? t(PAGE.done) : on ? t(PAGE.now) : q.b0 && A >= q.b0 ? t(PAGE.build) : hm(q.k === 'rally' ? q.a0+1 : q.a0), col:!G ? '#e0a33a' : G.camp === 'for' ? '#7a4fa3' : G.camp ? '#3f6fb5' : '#5f9e6e', ...(q.k === 'rally' ? null : { f:() => { g.missions.lead({ x, z, y:g.city.T(x, z) }, 'cal'); ph.close(); g.hud.toast(t(PAGE.led), 2600); } }) }; }); ph.push({ title:t(PAGE.t), none:t(PAGE.none), list:L });
  }
}
