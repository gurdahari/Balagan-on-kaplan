// The television: eleven channels that go on by themselves, the remote control, and the news, which know what the player did today.
// Pictures: ui/tvstage.js, sets: ui/tvsets.js, boards and lettering: ui/tvboard.js, cast and words on the screen: data/tv.js, spoken lines: data/dialogue/tv.js. Nothing runs while the set is off, except that the news desk takes notes.
import { THREE } from '../render/shared.js';
import { lang, t as tr } from '../core/i18n.js';
import { gendered } from '../actors/people.js';
import { LINES } from '../../data/dialogue/tv.js';
import { CHANS, WHO, EXTRA, SLIDES, GOODS, ADS, ARCHIVE, STORY, HEADS, THINGS, TICKER, TT } from '../../data/tv.js';
import { HEADLINES } from '../../data/press.js';
import { Stage, W, H } from './tvstage.js';
import { SETS } from './tvsets.js';
import { BOARD, lettering, strip, BAND, ROW } from './tvboard.js';
import { tune } from '../audio/tune.js';
const R = Math.random, pick = a => a[Math.floor(R()*a.length)], PI = Math.PI, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** SHOWS[show][round] = lines in order, each { id, k: who speaks, he, en, o }; HERO[channel] = his remarks */
const SHOWS = {}, HERO = {}; for (const kind in LINES) for (const [id, he, en, o] of LINES[kind]) { if (kind === 'tv_me') { (HERO[id.split('_')[1]] ||= []).push([id, he, en, o]); continue; } const m = /^([a-z0-9]+)_(.+)_(\d+)([a-z])$/.exec(id), S = SHOWS[m[1]] ||= {}; (S[m[2]] ||= []).push({ id, k:m[4], n:+m[3], he, en, o }); }
const TALK = { calm:['talk_neutral_1','talk_neutral_3','talk_neutral_5','talk_relaxed','talk_neutral_2'], hot:['talk_excited','talk_excited_2','talk_sure','argue','talk_sure_2'], angry:['talk_angry','argue','talk_angry_2','talk_excited_2'], sad:['talk_sad','talk_nervous','talk_relaxed_2'], sit:['sit_look','sit_relaxed','sit_think'], mic:['mic_talk'] }, HEAR = ['listen','listen_2','listen_3','listen_4','arms_crossed','idle_neutral_1'], REACT = ['shake_head','g_what','g_enough','wave_off','listen_no','facepalm','g_soso','shrug','laugh_low'];
/** signature tunes, all our own: notes [midi, beat, length, loudness] */
const TUNES = { dk:[[[55,0,3],[62,1,3],[67,2,3],[71,3,4],[74,5,5]], { type:'bell', beat:.17 }], sd:[[[64,0,1],[64,1,1],[67,2,1],[71,3,1],[76,4,1],[79,5,1],[83,6,3]], { type:'sawtooth', beat:.09, cut:1800 }], pn:[[[50,0,2],[57,2,1],[58,3,1],[57,4,2],[62,6,4]], { type:'triangle', beat:.13 }], ck:[[[72,0,1],[76,1,1],[79,2,1],[76,3,1],[84,4,2]], { beat:.12 }], rl:[[[69,0,1],[73,1,1],[76,2,1],[81,3,1],[80,4,1],[81,5,3]], { type:'square', beat:.10, cut:1500 }], fb:[[[60,0,1],[60,1,1],[67,2,2],[65,4,1],[67,5,1],[72,6,4]], { type:'sawtooth', beat:.13, cut:1500 }], nt:[[[57,0,6],[64,2,6],[69,5,6],[71,8,8]], { type:'sine', beat:.24 }], sh:[[[76,0,1],[79,1,1],[83,2,1],[88,3,1],[83,4,1],[88,5,3]], { type:'bell', beat:.08 }], mu:[[[67,0,2],[71,2,2],[74,4,4]], { type:'sine', beat:.17 }], dr:[[[57,0,4],[60,2,4],[64,4,4],[63,7,6],[57,11,7]], { type:'bell', beat:.22 }], sq:[[[60,0,1],[67,1,3]], { beat:.14 }], ad:[[[72,0,1],[74,1,1],[76,2,1],[79,3,2]], { type:'bell', beat:.09 }] };
// ---------------------------------------------------------------- the news desk
/** kinds of events (data/minds.js) that make a story, with the least strength */
const FROM = { crash:['crash', .3], theft:['theft', 0], rob:['theft', 0], fire:['fire', .1], arrest:['arrest', 0], death:['death', 0], dance:['dance', .2], jam:['jam', .3], power:['power', 0], help:['good', 0], heal:['good', 0], gift:['good', 0], returnit:['good', 0], return:['good', 0], comfort:['good', 0], shot:['shots', 0], blow:['row', .4], shove:['row', .5], accuse:['row', .5], insult:['row', .6], shout:['row', .6], breakup:['row', .3], propose:['love', 0], kiss:['love', .2] }, PLACE = { he:'מרכז העיר', en:'the city centre' };
export class Desk {
  constructor(tv) { this.tv = tv; this.g = tv.g; this.want = null; this.L = []; this.t = 5; const g = this.g; g.on('event', e => this.heard(e)); g.on('shot', e => this.heard({ kind:'shot', x:e?.x, z:e?.z, who:'player' })); g.on('busted', () => this.heard({ kind:'arrest', who:'player' })); g.on('wasted', () => { this.want = null; }); }
  get now() { return this.g.eat?.now ?? this.g.time/60; }
  heard(e) {
    const hit = e.kind === 'crash' && (e.to === 'player' || e.to?.av), f = hit ? ['hit', .45] : FROM[e.kind]; if (!f || (e.k ?? 1) < f[1] || !this.g.player?.pos) return; const P = this.g.player.pos, me = e.who === 'player' || e.who === this.g.player, x = e.x ?? P.x, z = e.z ?? P.z; if (!me && !(f[0] === 'fire' || f[0] === 'power' || f[0] === 'death' || (e.k ?? 0) > .6)) return; if (Math.hypot(x-P.x, z-P.z) > 90 || this.tv.H.spot === 'flat' || /home|table/.test(e.tags || '')) return; this.story(f[0], x, z, me, e.kind !== 'crash' ? e.what : e.to || e.what === 'car' ? 'car' : 'wall');
  }
  /** a new story, or more of one that just happened */
  story(k, x, z, me, what) {
    const g = this.g, now = this.now; if (k === 'death') this.L = this.L.filter(q => q.k !== 'hit' || now-q.at > 1); let s = this.L.find(q => q.k === k && now-q.at < (k === 'rally' ? 9 : 2.5)); if (s) { s.n++; s.at = now; if (me) s.me = 1; this.keep(); if (now-s.pt > .7 || k === 'rally') this.shoot(s); return s; } const n = g.graph?.streetAt(x, z), st = n?.[0] ? { he:n[0], en:n[1] || n[0] } : PLACE; s = { k, x, z, at:now, pt:-9, me:me ? 1 : 0, n:1, used:0, pic:-1, st, h:g.sky.hours }; this.head(s, what); this.L.push(s); while (this.L.length > 10) this.L.splice(this.L.reduce((b, q, i, L) => i < L.length-1 && this.worth(q) < this.worth(L[b]) ? i : b, 0), 1); this.keep(); this.shoot(s); return s;
  }
  head(s, what) { const k = STORY[s.k].h, over = s.over = s.k === 'rally' && !this.running(), L = (HEADLINES[k] || HEADS[k]).filter(q => s.k === 'rally' ? /הסתיימ/.test(q.he) === over : s.k !== 'crash' || /\{thing\}/.test(q.he) === (what === 'wall')), thing = Array.isArray(what) ? { he:what[0], en:what[1] } : what?.he ? what : null, ok = L.filter(q => (!/\{thing\}/.test(q.he) || thing || s.k !== 'theft') && !(s.k === 'death' && /\{count\}/.test(q.he)) && !(s.k === 'good' && /\{count\}/.test(q.he))), q = pick(ok.length ? ok : L), c = s.k === 'rally' ? this.crowd() : s.k === 'crash' ? 2 : 2+Math.floor(R()*4), t = thing || pick(THINGS), f = l => q[l].replace('{street}', s.st[l]).replace('{count}', c).replace('{thing}', t[l]); s.he = f('he'); s.en = f('en'); }
  /** people at the rally, rounded up the way organisers do */
  crowd() { const r = this.g.rally, n = r?.on ? this.peak = Math.max(this.peak || 0, r.crowd?.n || 0, 1000) : this.peak || 20000, q = n > 8000 ? 5000 : 1000; return (Math.ceil(n/q)*q).toLocaleString('en-US'); }
  /** is the rally still on? */
  running() { const r = this.g.rally; return !!r?.on && !/^(home|after|end|clear)$/.test(r.phase || ''); }
  worth(s) { return STORY[s.k].w*(s.me ? 1.5 : 1)/(1+s.used*.9)-Math.max(0, this.now-s.at)*.22+(s.pic >= 0 ? 1 : 0); }
  top(n) { for (const s of this.L) if (s.k === 'rally' && s.over !== !this.running()) this.head(s); const L = this.L.filter(s => this.now-s.at < 26).sort((a, b) => this.worth(b)-this.worth(a)).slice(0, n), d = L.findIndex(s => STORY[s.k].sober); if (d > 0) L.unshift(L.splice(d, 1)[0]); return L; }
  /** asks for a photograph of the next pictures; never while the machine is busy, and of others only when the camera looks that way */
  shoot(s) { if (STORY[s.k].sober) return; const e = this.g.R.cam?.matrixWorld.elements; if (!s.me && e) { const x = s.x-e[12], z = s.z-e[14], d = Math.hypot(x, z) || 1; if (d > 45 || -(x*e[8]+z*e[10])/d < .62) return; } this.want = { s, at:this.g.time+(s.k === 'chase' ? .9 : .3), late:this.g.time+2.5 }; }
  update(dt) {
    const w = this.want, g = this.g; if (w && g.time >= w.at && (dt < .045 || g.time > w.late)) { this.want = null; if (this.tv.H.spot !== 'flat' && !g.menu?.on && g.state === 'play') { w.s.pic = this.tv.stage.snap(); w.s.pt = this.now; } }
    if ((this.t -= dt) > 0) return; this.t = 2; const P = g.player.pos, r = g.rally; if (this.tv.H.spot === 'flat') return; if ((g.heat?.level || 0) >= 1.6 && !this.run) { this.run = 1; this.story('chase', P.x, P.z, 1); } else if ((g.heat?.level || 0) < .3) this.run = 0;
    if (r?.on && !/^(end|after)$/.test(r.phase || '')) { const S = r.course?.S || r.R, near = P.x > -470 && P.x < 430 && P.z > -190 && P.z < 60; if (near && g.time > (this.rt || 0)) { this.rt = g.time+70; this.story(r.phase === 'sit' ? 'block' : 'rally', P.x, P.z, 1); } }
  }
  keep() { const d = this.tv.H.at?.d; if (d) d.news = this.save(); }
  save() { return this.L.map(s => ({ k:s.k, x:Math.round(s.x), z:Math.round(s.z), at:s.at, me:s.me, n:s.n, used:s.used, st:s.st, h:s.h, he:s.he, en:s.en })); }
  load(L) { this.L = (L || []).filter(s => STORY[s.k]).map(s => ({ ...s, pic:-1, pt:-9 })); }
}
// ---------------------------------------------------------------- one channel
export class Chan {
  constructor(tv, c, i) { this.tv = tv; this.c = c; this.i = i; this.q = []; this.b = null; this.t = 0; this.last = 0; this.bag = []; this.k = 0; }
  get era() { const r = this.tv.g.rally; return r?.on ? r.R.era : 2026; }
  /** the next thing out of a list, everything once before anything comes again */
  draw(key, L) { const B = this.bags ||= {}; let b = B[key]; if (!b?.length || !L.includes(b[0])) { b = [...L].sort(() => R()-.5); if (b[0] === this['l'+key] && b.length > 1) b.push(b.shift()); B[key] = b; } return this['l'+key] = b.shift(); }
  line(l, o = {}) { const s = gendered(lang() === 'en' ? l.en : l.he, l.o.sex || 'm'), P = this.tv.voiceOf(this.c.id, l.k, l.o.sex), d = this.tv.g.scape?.voices?.length(s, l.id, P) ?? .75+s.length*.072; return { kind:'line', id:l.id, k:l.k, text:s, mood:l.o.mood ?? .4, d:d+(o.gap ?? .45), say:d, ...o }; }
  rounds(show, p) { const S = SHOWS[show], e = this.era; return Object.keys(S).filter(r => (!p || p.test(r)) && S[r].some(l => !l.o.era || l.o.era === e)); }
  round(show, r, o = {}) { const L = (SHOWS[show]?.[r] || []).filter(l => !l.o.era || l.o.era === this.era).sort((a, b) => a.n-b.n); L.forEach((l, i) => this.q.push(this.line(l, { show, r, i, of:L.length, ...o }))); return L.length; }
  /** fills the queue with the next part of the programme */
  plan() {
    const id = this.c.id, q = this.q, era = this.era; if (this.c.kind === 'news') { this.bulletin(id); return; } if (this.c.kind === 'live') { const on = this.tv.g.rally?.on; q.push(this.line(pick(SHOWS.sq[on ? 'on' : 'off']), { gap:on ? 9 : 14, show:'sq', r:on ? 'on' : 'off' })); return; }
    const show = typeof this.c.talk === 'string' ? this.c.talk.slice(3) : 'p'+(era === 2023 ? 23 : 26); if (this.k%4 === 0) q.push({ kind:'title', d:3.4 }); else if (this.k%4 === 2 && id !== 'dr' && id !== 'mu') { this.ad(); } const r = this.draw(show, this.rounds(show)); if (id === 'dr') q.push({ kind:'quiet', d:2.2, show, r }); this.round(show, r, id === 'nt' ? { gap:1.6 } : id === 'dr' ? { gap:1.3 } : id === 'mu' ? { gap:1.1 } : {}); if (id === 'pn' && this.k%2) { const L = [...SHOWS.pal[1]], h = L.filter(l => l.k === 'h'), x = L.filter(l => l.k === 'x').sort(() => R()-.5).slice(0, 4), who = ['l','r','m','s'].sort(() => R()-.5); x.forEach((l, i) => q.push(this.line({ ...l, k:/\{|תני/.test(l.he) ? 'l' : who[i], o:{ ...l.o, sex:'lr'.includes(who[i]) ? 'm' : 'f' } }, { gap:-.35, show, r:'all', i, of:5, loud:1 }))); q.push(this.line(pick(h), { show, r:'all', i:4, of:5 })); } this.k++;
  }
  ad() { const r = this.draw('ad', Object.keys(SHOWS.ad)); this.q.push(this.line(SHOWS.ad[r][0], { kind:'ad', show:'ad', r, gap:1.6 })); }
  bulletin(id) {
    const q = this.q, tv = this.tv, S = tv.desk.top(3), era = this.era, all = SHOWS[id], keys = p => this.rounds(id, p); q.push({ kind:'title', d:3.6 }); const g = tv.g; if (g.rally?.on && !S.some(s => s.k === 'rally') && !/^(end|after)$/.test(g.rally.phase || '')) { const s = { k:'rally', x:120, z:-64, at:tv.desk.now, me:0, n:1, used:0, pic:-1, st:{ he:'קפלן', en:'Kaplan' }, h:g.sky.hours, live:1 }; tv.desk.head(s); S.unshift(s); S.length = Math.min(3, S.length); }
    const sad = Math.max(0, ...S.map(s => STORY[s.k].sober || 0)); /* 2 = somebody died: nothing funny next to it */ if (!sad) q.push(this.line(pick(all.open), { show:id, r:'open' })); for (const s of S) { if (sad > 1 && !STORY[s.k].sober) continue; s.used++; this.round(id, all[s.k] ? s.k : 'jam', { story:s }); if (s.k === 'rally' && s.live && all.block && R() < .5) this.round(id, 'block', { story:s }); if (STORY[s.k].sober) q.push({ kind:'quiet', d:3 }); } if (!S.length) this.round(id, 'quiet');
    if (sad < 2) this.round(id, this.draw('city', keys(/^c\d$/))); const A = keys(era === 2023 ? /^y\d/ : /^z\d/); for (let i = 0; i < Math.min(2, A.length); i++) this.round(id, this.draw('old', A)); const w = g.sky.weather; this.round(id, w === 'rain' ? 'wrain' : /cloud|fair|haze/.test(w) ? 'wcloud' : 'wclear', { sky:1, gap:3.2 }); if (all.close && !sad) q.push(this.line(pick(all.close), { show:id, r:'close' })); if (!sad) { this.ad(); this.ad(); }
  }
  next() { for (let i = 0; i < 9 && !this.q.length; i++) this.plan(); this.b = this.q.shift(); this.b.no = this.no = (this.no || 0)+1; this.t = 0; }
  /** the programme goes on although nobody looks */
  run(now, hold) { const d = hold ? 0 : clamp(now-this.last, 0, 240); this.last = now; if (!this.b) { this.next(); this.t = R()*this.b.d*.5; } this.t += d; for (let n = 0; this.t >= this.b.d; n++) { const r = this.t-this.b.d; this.next(); this.t = n > 60 ? 0 : r; } }
}
// ---------------------------------------------------------------- the set in the living room
export class TV {
  constructor(H) {
    this.H = H; const g = this.g = H.g; this.on = false; this.vol = 1; this.n = 0; this.lum = 0; this.tint = new THREE.Color(.3, .35, .45); this.people = {}; this.fx = 0; this.hold = 0; this.note = 22; this.key = this.bkey = ''; this.cut = null; this.k = 0; this.T = 0;
    this.desk = new Desk(this); g.on('spawn', () => this.desk.load(H.at.d?.news)); this.ch = CHANS.map((c, i) => new Chan(this, c, i));
  }
  get stage() { return this.st ||= new Stage(this.g); }
  get c() { return this.ch[this.n]; }
  /** where the sound comes from; one lasting voice per speaker */
  voiceOf(ch, k, sex) { const n = ch+k, p = this.people[n] ||= { id:900+Object.keys(this.people).length*7, x:0, y:0, z:0, sex:sex || WHO[ch]?.[k]?.sex || 'm', d2:4 }; return p; }
  place() { const C = this.H.C.living; if (!C) return null; const t = C.m.tv; return this.H.of('living', t.x, t.y, t.z); }
  // ------------------------------------------------------------------ remote control
  power(on, quiet) { if (this.on === on) return; this.on = on; this.fx = on ? 1 : 0; if (on) { this.prepare(); const c = this.c; c.run(this.g.time); this.b = null; this.lum = .4; if (!quiet) { this.click(); if (R() < .4) this.remark('on', 1.6); } } else { this.lum = 0; this.b = null; this.hush(); if (!quiet) { this.click(); if (R() < .3) this.remark('off', .8); } } }
  step(d) { this.go((this.n+d+CHANS.length)%CHANS.length); }
  go(i) { if (i < 0 || i >= CHANS.length) return; if (!this.on) { this.n = i; this.power(true); return; } if (i === this.n && this.b) { this.click(); return; } this.zaps = (this.zaps || 0)+1; this.hush(); this.n = i; this.fx = 1; this.b = null; this.key = this.bkey = ''; this.click(); this.T = 0; this.lt = 0; const c = this.c; c.run(this.g.time); if (c.b && c.t > 1) { if (c.t < c.b.d*.55) c.t = 0; else c.next(); } this.note = Math.min(this.note, 14); if (this.zaps%14 === 0) this.remark('zap', .8); }
  names() { return CHANS.map((c, i) => ({ t:`${i+1}. ${tr(c)}`, s:tr(c.now) })); }
  louder(d) { this.vol = clamp(this.vol+d*.5, 0, 2); this.g.hud.toast('▮'.repeat(Math.round(this.vol*4)) || '—'); this.click(); if (!this.vol) this.hush(); }
  click() { const p = this.place(); if (p) this.g.sound.play('ui_click', { vol:.25, rate:1.4, x:p[0], y:p[1], z:p[2] }); }
  /** the hero argues with the screen; the panel answers as if it had heard */
  argue() { const c = this.c, d = this.remark(HERO[c.c.id] ? c.c.id : 'zap', 0); if (d && c.c.id === 'pn') { const l = SHOWS.pal[1].filter(l => l.k === 'x')[1+Math.floor(R()*4)], k = pick(['l','r']); c.q.unshift(c.line({ ...l, k, o:{ ...l.o, sex:'m' } }, { show:'pn', r:'all', loud:1 })); c.t = c.b.d; } }
  remark(k, wait = 0) { const L = HERO[k]; if (!L) return 0; const l = L.length > 1 ? pick(L.filter(q => q !== this.lr)) : L[0], s = lang() === 'en' ? l[2] : l[1], d = 1.3+s.length*.062; this.lr = l; this.note = 38+R()*40; const f = () => { if (!this.on && k !== 'off') return; this.hold = d+.3; this.H.at.me(l); }; if (wait) this.g.after(wait, f); else f(); return d; }
  hush() { if (this.g.player.sit?.s?.home === 'sofa') this.g.hud.subtitle(); const V = this.g.scape?.voices; if (V?.on && this.spk) for (const q of V.on) if (q.p === this.spk) V.drop(q); this.spk = null; this.bed(null); }
  // ------------------------------------------------------------------ pictures
  prepare() {
    const u = this.H.tvMat.uniforms, S = this.stage; if (!this.cv) { const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.generateMipmaps = false; t.minFilter = t.magFilter = THREE.LinearFilter; return { x:c.getContext('2d'), t }; }; this.cv = { o:mk(W, H), b:mk(W, H), k:mk(W, 4*ROW) }; } u.tV.value = S.tex; u.tO.value = this.cv.o.t; u.tK.value = this.cv.k.t; this.key = this.bkey = this.tkey = '';
  }
  /** draws a board when something on it has changed; returns its texture */
  board(name, key, o) { const k = name+key+lang(); if (this.bkey !== k) { this.bkey = k; const b = this.cv.b; b.x.save(); BOARD[name](b.x, o); b.x.restore(); b.t.needsUpdate = true; } return this.cv.b.t; }
  sky(c) { const g = this.g, w = g.sky.weather, h = g.sky.hours, rain = w === 'rain'; return this.board('weather', w+Math.floor(h), { k:rain ? 'rain' : /cloud|fair|haze/.test(w) ? 'cloud' : 'clear', n:rain ? 'cloud' : (Math.floor(g.eat?.now/24 || 0)%3 === 1) ? 'rain' : 'clear', t:15+4*Math.sin((h-9)/24*PI*2), h:rain ? 88 : 64 }); }
  /** picture of a story: photograph, live camera, archive or the map */
  picture(s) { const S = this.stage, p = S.photo(s.pic); if (p) return p; if (s.live && this.g.rally?.on) return this.lens(); const M = this.g.map; if (!M?.cv) return null; const [x, y] = M.px(s.x, s.z); return this.board('map', s.at+s.k, { m:M.cv, x, y, s:s.st }); }
  /** second camera above the stage on Kaplan, four pictures a second; hdr picture */
  lens() { const t = this.T; if (!this.lt || t-this.lt > (this.g.R.preset === 'low' ? .5 : .25)) { this.lt = t; const a = t*.035; this.ltex = this.stage.outside([338, 17+2*Math.sin(a), -62+16*Math.sin(a*.7), 150, 3, -64+22*Math.sin(a), 46]); } return this.ltex; }
  /** a new thing begins on the channel that is seen */
  begin(c, b) {
    this.b = b; this.cut = null; this.cutT = 0; this.shot = R(); this.lum = .36+.16*R(); const col = c.c.c[0], v = parseInt(col.slice(1), 16); this.tint.setRGB(.25+.5*(v >> 16)/255, .30+.45*(v >> 8 & 255)/255, .38+.5*(v & 255)/255); if (c.c.bw) this.tint.setRGB(.42, .43, .46);
    const T = b.kind === 'title' ? TUNES[c.c.id] : b.kind === 'ad' ? TUNES.ad : null, S = this.g.sound, v0 = this.vol*this.near(); if (T && v0 > .02) tune(S, T[0], .085*v0, { ...T[1], bus:'body' }); this.bed(b.kind === 'line' || b.kind === 'quiet' ? c.c.id : null); if (b.id) this.speak(c, b);
  }
  /** how loud the set is where the player stands */
  near() { const p = this.place(), P = this.g.player.pos; if (!p) return 0; const d = Math.hypot(P.x-p[0], P.z-p[2]); return clamp(1.25-d*.16, 0, 1)*(Math.abs(P.y-p[1]) < 2.4 ? 1 : .1); }
  speak(c, b) {
    const g = this.g, p = this.place(), P = g.player.pos, w = WHO[c.c.id]?.[b.k]; if (!p) return; const sit = g.player.sit?.s?.home === 'sofa'; if (sit) g.hud.subtitle(w?.n && !c.c.bw ? tr(w.n) : '', b.text, b.say*1000+500); if (!this.vol || g.eat.card.on) return; const q = this.voiceOf(c.c.id, b.k, w ? undefined : 'm'); q.x = p[0]; q.y = p[1]-1.6; q.z = p[2]; q.d2 = (P.x-q.x)**2+(P.z-q.z)**2; this.spk = q; g.scape?.say(q, b.text, { id:b.id, vol:.62*this.vol, shout:false });
  }
  /** quiet sound below a programme: applause, birds, rain, a stadium */
  bed(id) { const L = { ck:['crowd_murmur_loop', .05], pn:['crowd_murmur_loop', .04], fb:['crowd_roar_loop', .035], dr:['rain_loop', .12], sq:['crowd_roar_loop', .05], nt:['amb_street_day', .05] }[id], on = L && this.vol*this.near() > .05 && !(id === 'sq' && !this.g.rally?.on) ? L[0] : null; if (on === this.bedN) { return; } this.bedS?.stop(.4); this.bedS = null; this.bedN = on; if (on && this.g.sound.idx?.[on]) this.bedS = this.g.sound.loop(on, { vol:L[1]*this.vol*this.near() }); }
  // ------------------------------------------------------------------ the director
  /** people of a channel at their places */
  cast(c, keys, era) { const w = WHO[c.id], S = SETS[c.set]; return keys.map(k => { const q = w[k], a = S.at[q.at]; return { key:c.id+k, k, av:q.av, tint:q.tint, look:q.look, mic:q.mic ? [1, 3, 5].map(i => parseInt(c.c[0].slice(i, i+2), 16)/255*1.6) : null, x:a[0], z:a[1], yaw:a[2], clip:q.sit ? 'sit_relaxed' : pick(HEAR) }; }); }
  extras(L, set) { const S = SETS[set]; return (L || []).map((q, i) => { const a = S.at[q.at]; return { key:q.at+i+q.av, av:q.av, tint:q.tint, look:q.look, x:a[0], z:a[1], yaw:a[2], clip:q.clip[0], ex:q }; }); }
  /** camera in front of somebody: d = distance, h = height looked at, f = angle, s = from the side */
  at(f, d, h, fov, s = 0, up = .06) { const a = f.yaw+s, y = f.y; return [f.x+Math.sin(a)*d, y+h+up, f.z+Math.cos(a)*d, f.x, y+h, f.z, fov]; }
  push(c, p, k = .06) { const q = c.slice(); for (let i = 0; i < 3; i++) q[i] += (c[i+3]-c[i])*k*p; return q; }
  /** who acts how */
  act(figs, c, b, t) {
    const now = this.T, sp = b.kind === 'line' ? b.k : null; for (const f of figs) { const q = f.src, me = q.k && q.k === sp, W1 = q.k ? WHO[c.c.id][q.k] : null; let clip = null; if (q.ex) { const e = q.ex; if (e.walk) { const u = clamp(t/e.walk[2], 0, 1); f.x = q.x+e.walk[0]+(e.walk[1]-e.walk[0])*u; if (u < 1) { if (!/^walk/.test(f.name)) f.play(e.clip[0]); f.jaw = 0; continue; } } if (now > (f.next || 0) || f.done) { f.next = now+3+R()*4; f.play(pick(e.walk ? e.clip.slice(1) : e.clip)); } f.jaw = 0; continue; }
      if (f.role !== (me ? 1 : 0)+'/'+b.no) { f.role = (me ? 1 : 0)+'/'+b.no; const h = W1.hot ? b.mood > .72 || b.loud ? 'angry' : 'hot' : b.mood < .3 && c.c.id === 'dr' ? 'sad' : 'calm'; clip = me ? W1.mic ? 'mic_talk' : W1.sit ? pick(TALK.sit) : c.c.id === 'dr' ? pick(TALK.sad) : pick(TALK[h]) : W1.sit ? 'sit_relaxed' : b.loud ? pick(TALK.angry) : W1.idle && R() < .8 ? pick(W1.idle) : R() < .3 && c.c.id !== 'dk' && b.i > 0 && !q.mic ? pick(REACT) : pick(W1.body || HEAR); } else if (f.done) clip = me ? pick(TALK.calm) : pick(W1.body || HEAR); if (clip) f.play(clip);
      // the jaw follows the letters
      if (me && t < b.say) { const n = b.text.length, ch = b.text[Math.floor(t/b.say*n)] || ' ', o = /[ .,?!…:]/.test(ch) ? 0 : /[אהויעaeiou]/i.test(ch) ? 1 : .42; f.jaw += (o-f.jaw)*.75; } else f.jaw *= .4; }
  }
  /** what the picture shows at this moment: a flat picture [texture, part, x, y, hdr] or a set with a camera */
  direct(c) {
    const S = this.stage, C = c.c, b = c.b, t = c.t, p = clamp(t/b.d, 0, 1), id = C.id, era = c.era, s = b.story, L = { bug:C.bug, c:C.c, bw:C.bw }; let set = C.set, n = 0, cast = null, cam = null, wall = null, flat = null; const W1 = b.k && WHO[id]?.[b.k], hdr = tx => tx && tx === this.ltex ? 1.5 : 0, name = until => { if (W1?.n && t > .5 && t < until) { L.name = tr(W1.n); const r = W1.r; L.role = tr(r?.[era] || (r?.he !== undefined ? r : '')); } };
    if (b.kind === 'title') return { L:{ c:C.c }, flat:[id === 'dr' ? this.board('film', 0) : this.board('title', id+era, { c:C.c, t:C.now, s:C.sub?.[era], b:C }), 1-.05*p] }; if (b.kind === 'ad') return { L:{ c:C.c }, flat:[this.board('ad', b.r+Math.floor(p*16), { a:ADS['ad_'+b.r], p }), 1] };
    if (C.kind === 'news') {
      L.tick = 1; L.time = this.clock(); const r = b.r || ''; if (b.kind === 'quiet') return { L, set, cast:[], cam:this.push(SETS[set].wide, p), wall:null }; if (b.k === 'r') { cast = ['r']; L.live = 1; name(4); wall = s ? this.picture(s) : null; cam = f => this.push(this.at(f[0], 2.35, 1.38, 29, 0, 0), p, .05); }
      else { cast = ['a']; const A = ARCHIVE[r]; if (b.sky) { if (t > 1.6) flat = [this.sky(C), 1-.06*p]; } else if (A) { const tx = this.board('archive', r, { d:A[0], p:A[1] }); L.rec = 1; if (p > .42) flat = [tx, 1-.05*p]; else wall = tx; } else if (s) { wall = this.picture(s); L.head = tr(s); L.tag = id === 'sd' ? tr(TT.now) : null; if (s.live) L.live = 1; if (p > .5 && b.i === 0 && wall) flat = [wall, .92-.12*p, .5, .5, hdr(wall)]; } if (r === 'open') { name(4.5); cam = this.push(SETS[set].wide, p, .30); } else cam = [-.26, 1.50, 2.05+.12*(1-p), -.26, 1.42, -.62, 33]; if (id === 'sd' && !flat) { cam = cam.slice(); cam[7] = .035*Math.sin(this.T*.9); cam[6] -= 2.5*Math.max(0, Math.sin(t*2.2))**6; } }
      if (this.night()) L.again = !L.live && !L.rec;
    } else if (C.kind === 'live') { L.live = 1; L.corner = null; const on = this.g.rally?.on; flat = [this.lens(), 1, .5, .5, on ? 1.5 : 1.7]; L.name = tr(C.now); L.role = this.clock(); }
    else if (id === 'pn') { cast = ['h','l','m','r','s']; wall = this.board('skyline', era, { c:C.c, t:C.now, s:C.sub[era] }); name(3.4); const i = cast.indexOf(b.k), k = b.loud ? (p > .5 ? 2 : 1) : b.i === 0 && p < .55 ? 0 : p > .62 && b.d > 4 ? 2 : 1; cam = k === 0 ? this.push(SETS[set].wide, p, .22) : f => k === 1 ? this.push(this.at(f[i], 2.05, 1.46, 25, -f[i].yaw*.45), p, .07) : this.shot < .5 ? this.push(this.at(f[(i+1+Math.floor(this.shot*8)%4)%5], 2.0, 1.47, 24, 0), p, .05) : this.push([SETS[set].wide[0]+(this.shot-.75)*5, 1.7, 3.3, (this.shot-.75)*-1.5, 1.2, -1, 36], p, .1); }
    else if (id === 'ck') { cast = ['h','a','b','c']; const left = 1500-((this.g.time*1.0)%1500); wall = this.board('timer', Math.floor(left%180), { n:left%180 }); name(3.2); const i = cast.indexOf(b.k); cam = b.i === 0 && p < .5 ? this.push(SETS[set].wide, p, .2) : f => this.push(this.at(f[i], 2.1, 1.42, 27, b.k === 'h' ? .25 : 0, .12), p, .07); }
    else if (id === 'fb') { cast = ['h','a','b']; const sc = b.r === '1' && b.i > 2, i = cast.indexOf(b.k); wall = this.board('tactics', Math.floor(t*4)%40, { p:(t*.12)%1 }); if (b.r === '1' && b.i === 0) wall = this.board('score', 0, { a:lang() === 'en' ? 'Boulevard Lions' : 'אריות השדרה', b:lang() === 'en' ? 'Harbour Tigers' : 'נמרי הנמל', s:'0 : 0', t:"97'" }); name(3.2); if ((sc || b.r === '2' && b.i === 5) && p > .45) flat = [wall, 1-.12*p]; cam = b.i === 0 && p < .6 ? this.push(SETS[set].wide, p, .2) : f => this.push(this.at(f[i], 2.1, 1.46, 26, 0), p, .06); }
    else if (id === 'sh') { cast = ['a','b']; set = 'shop'; n = +b.r || 1; const G = GOODS['sh_'+n], left = Math.max(1, 40-Math.floor((c.no*7+t)%37)), P1 = this.board('price', n+'/'+left, { g:G, left }); wall = P1; L.corner = tr(TT.live); name(2.6); if (b.i === 2 && p > .35) flat = [P1, 1]; const i = cast.indexOf(b.k); cam = b.i === 0 ? this.push(SETS[set].wide, p, .25) : p > .5 ? this.push(SETS[set].goods, p, .2) : f => this.push(this.at(f[i], 1.9, 1.46, 26, 0), p, .08); if (!flat && t > 1) { L.head = tr(G[0])+'  '+G[2]+' ₪'; L.name = null; } }
    else if (id === 'mu') { const q = SLIDES['mu_'+b.r] || SLIDES.mu_1; L.bug = null; flat = [this.board('slide', b.r, { k:q[0], t:q[1], l:q[2] }), 1-.03*p]; }
    else if (id === 'rl') { if (b.k === 'n') { const w = SETS[set]; return { L:{ ...L, corner:`${tr(TT.cam)} ${1+Math.floor(this.shot*5)}  •  ${tr(TT.day)}` }, set, extra:EXTRA.rl_x, wall:null, cam:this.shot < .5 ? this.push([-3.4, 2.5, 2.0, .6, .8, -1.6, 48], p, .06) : this.push(w.wide, p, .16) }; } cast = [b.k]; name(3.6); L.corner = tr(TT.booth); cam = this.push(SETS[set].booth, p, .10); }
    else if (id === 'nt') { const w = SETS[set], E1 = EXTRA['nt_'+b.r], k = b.i || 0; cam = b.r === '1' ? k === 0 ? w.wide : k === 1 ? f => this.at(f[0], 3.4, 1.35, 24, -.9) : k === 2 ? f => this.at(f[0], 2.2, 1.5, 22, -1.2) : w.cars : b.r === '2' ? [w.cat, w.cat2, w.cat][k%3] : b.r === '3' ? k === 1 ? f => this.at(f[0], 2.4, 1.3, 26, .2) : k ? w.herd2 : w.herd : [w.cafe, w.cafe2, f => this.at(f[3], 2.6, 1.3, 28, .8)][k%3]; const q = cam; cam = typeof q === 'function' ? f => this.push(q(f), p, .05) : this.push(q, p, .07); return { L, set, extra:E1 || [], wall:null, cam }; }
    else if (id === 'dr') { cast = ['m','w']; const w = SETS[set], i = cast.indexOf(b.k); if (b.kind === 'quiet' || i < 0) cam = this.push(b.r === '3' && b.i > 3 ? w.ficus : b.r === '4' && b.i > 1 ? w.phone : w.wide, p, .12); else cam = p > .7 && this.shot < .4 ? f => this.push(this.at(f[1-i], 1.7, 1.50, 23, .15), p, .04) : f => { const q = this.push(this.at(f[i], 1.75, 1.50, 23, i ? .30 : -.30, -.10), p, .05); q[7] = i ? .05 : -.04; return q; }; }
    return { L, set, n, cast, wall, cam, flat };
  }
  night() { const h = this.g.sky.hours; return h >= 1 && h < 5.5; }
  clock() { const h = this.g.sky.hours; return String(Math.floor(h)).padStart(2, '0')+':'+String(Math.floor(h%1*60)).padStart(2, '0'); }
  picturise(c, dt) {
    const S = this.stage, D = this.direct(c), C = c.c; if (D.flat) { const [t, k, x, y, h] = D.flat; S.show(t, k, x, y, h || 0); } else {
      const L = D.cast ? this.cast(C, D.cast, c.era) : this.extras(D.extra, D.set), key = D.set+(D.n || '')+L.map(q => q.key).join(); if (this.castK !== key) { this.castK = key; this.figs = S.stage(D.set, D.n, C.c, L); this.figs.forEach((f, i) => { f.src = L[i]; f.role = null; f.next = 0; }); } const f = this.figs; S.screen(D.wall, 1); if (D.wall && D.wall === this.ltex) S.hot(1.5); else S.hot(0); this.act(f, c, c.b, c.t); S.film(typeof D.cam === 'function' ? D.cam(f) : D.cam, dt, this.T);
    }
    const o = D.L, q = [o.bug, o.live, o.rec, o.again, o.name, o.role, o.head, o.tag, o.time, o.tick, o.corner, C.id].join('|'); if (q !== this.key) { this.key = q; lettering(this.cv.o.x, o); this.cv.o.t.needsUpdate = true; } this.tickOn = o.tick;
    if (o.tick) { const e = c.era, k = C.id+e+lang()+this.desk.L.map(s => s.at).join(); if (k !== this.tkey) { this.tkey = k; const sad = this.desk.L.some(s => STORY[s.k].sober && this.desk.now-s.at < 6), T = this.desk.top(4).map(s => tr(s)); this.tlen = strip(this.cv.k.x, sad ? [...T, ...TICKER[e].map(t => tr(t))] : [...T, ...TICKER[e].map(t => tr(t)), ...[...TICKER.any].sort(() => R()-.5).slice(0, 3).map(t => tr(t))], '#ffffff'); this.cv.k.t.needsUpdate = true; } }
  }
  /** each frame; flat = the room with the set is drawn */
  update(dt, flat) {
    if (!this.on) { if (this.st?.now && !flat && !this.H.in) { this.st.close(); this.castK = null; } return; } const g = this.g, c = this.c, u = this.H.tvMat?.uniforms; if (!flat || !u || !this.cv) return; this.T += dt; this.hold = Math.max(0, this.hold-dt); this.fx = Math.max(0, this.fx-dt*2.6);
    const sit = g.player.sit?.s?.home === 'sofa'; c.run(g.time, this.hold > 0 && c.b && c.t+dt >= c.b.d); if (c.b !== this.b) { if (sit && this.note < 0 && !this.hold && !g.eat.card.on && this.b && !(c.b.story && STORY[c.b.story.k].sober)) { this.note = 40; const s = this.b.story; this.remark(s?.me && R() < .7 ? 'self' : c.c.id); } if (!this.hold) this.begin(c, c.b); } else this.note -= sit ? dt : 0;
    if ((this.k -= dt) <= 0) { const q = Math.min(.25, Math.max(1/12, 1/12-this.k)); this.k = Math.max(0, this.k+1/12); this.picturise(c, q); }
    u.uFx.value = this.fx*this.fx; u.uTv.value = this.T%64; u.uBw.value = c.c.bw ? 1 : 0; u.tLu.value = g.R.lum[0].texture; u.uExp.value = g.R.exposure; u.uEye.value = g.R.eye; const he = lang() !== 'en', len = this.tlen || 0, X = len ? (this.T*(c.c.id === 'sd' ? 82 : 52))%(len+W) : 0; u.uTk.value.set(he ? 4*W-X : X-W, 0, c.c.kind === 'news' ? 62/W : 0, this.tickOn && len ? 1 : 0);
  }
}
