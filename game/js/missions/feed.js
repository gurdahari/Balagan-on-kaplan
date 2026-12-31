// "Balcony", the feed in the phone: the street films what the player does. A ring of small pictures runs along all the time; whatever is worth it becomes a clip of six seconds with a sentence above it and comments that arrive one after the other.
// The pictures are cut out of the drawn game around the player, as if somebody followed him with a phone. The last CLIPS clips stay in memory, texts and one still picture each are saved. Texts: data/missions/feed.js.
import { THREE } from '../render/shared.js';
import { t } from '../core/i18n.js';
import { clamp } from '../core/util.js';
import { DEEDS } from '../life/fame.js';
import { el } from '../ui/hud.js';
import { WHO, POSTS, ANY, SEEN } from '../../data/missions/feed.js';
const W = 160, H = 200, N = 30, COLS = 6, STEP = .2, TAIL = 2.2, CLIPS = 6, KEEP = 9, DUE = [5, 35, 100, 230, 420], V = new THREE.Vector3(), any = L => L[Math.floor(Math.random()*L.length)], cell = i => [i%COLS*W, Math.floor(i/COLS)*H];
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, sheet = () => canvas(W*COLS, H*N/COLS), tl = a => t({ he:a[0], en:a[1] }), mix = L => { for (let i = L.length-1; i > 0; i--) { const j = Math.floor(Math.random()*(i+1)); [L[i], L[j]] = [L[j], L[i]]; } return L; };
/** word of the city's memory (life/fame.js) → kind of post */
const KIND = { dance:'dance', sing:'sing', shout:'shout', rude:'rude', fight:'fight', climb:'climb', weird:'weird', horn:'horn', help:'help', gift:'gift', clean:'clean', mess:'mess' };
export class Feed {
  constructor(ms) {
    this.ms = ms; this.g = ms.g; this.clips = new Map(); this.ring = null; this.n = 0; this.next = 0; this.step = STEP; this.cost = 0; this.x = this.y = 0; this.want = null; this.last = -60; this.S = { t:0, fast:0, roof:0 }; this.tell = null;
    const g = this.g; g.on('event', e => { if (e.who === 'player' || e.who === g.player) this.saw(e.kind === 'splash' || e.verb === 'splash' ? 'splash' : KIND[DEEDS[e.verb] || DEEDS[e.kind]]); }); g.on('crash', (c, e) => { if (c === g.player.car && e?.dv > 4.5) this.saw('crash'); }); g.on('busted', () => this.saw('busted', { sure:1 }));
    g.on('mission', e => { const M = e.ok && ms.mission(e.id); if (M?.tale) this.saw('mission', { sure:1, cap:M.tale[0], c:(M.fame || []).slice(0, 3).map((l, i) => [['mul','day3','haifa'][i], ...l]) }); });
    ms.phone.add({ k:'feed', color:'#e8553a', icon:'M5 3h14v8H5zM3 13h18v2H3zM5 15v6M9.5 15v6M14.5 15v6M19 15v6M3 21h18v1H3z', t:{ he:'מרפסת', en:'Balcony' }, n:() => this.fresh, f:p => this.page(p) });
  }
  get L() { return this.ms.save.d.feed ||= []; }
  /** seconds of play */
  get now() { return this.ms.save.d.stats.time; }
  /** clips with something new since the last look */
  get fresh() { return this.L.filter(q => this.shown(q).length > (q.seen ?? -1)).length; }
  shown(q) { const a = this.now-q.at; return q.c.filter((c, i) => a > DUE[i]*(q.own ? 1.6 : 1)); }
  views(q) { return Math.round(3+q.v*(1-Math.exp(-Math.max(0, this.now-q.at)/170))); }
  // ---- what is worth a clip
  /** o: sure, cap [he, en], c: [[who, he, en]] */
  saw(k, o = {}) {
    const g = this.g, D = POSTS[k]; if (!D || !g.started || g.state !== 'play' || this.ms.dark || this.off) return false; const w = D.w/(1+this.L.filter(q => q.k === k && this.now-q.at < 1200).length*.7), T = g.time; if (this.want) { if (w > this.want.w+.4 || o.sure) Object.assign(this.want, { k, w, ...o }); return true; }
    if (!o.sure && (g.rooms?.at || this.ms.scene || T-this.last < 40+110/w || Math.random() > w*.45)) return false; this.want = { k, w, end:T+(k === 'mission' ? .2 : TAIL), ...o }; return true;
  }
  /** what no other system announces: jumps, a car on its roof, speed, a car left in the road, a chase */
  update(dt) {
    const g = this.g, P = g.player, S = this.S, ms = this.ms; if ((S.t -= dt) > 0 || !(dt > 0)) return; S.t = .1; const v = P.car?.v;
    if (v) { if (v.airT > .85 && !S.air) { S.air = true; this.saw('jump'); } else if (!v.airT) S.air = false; S.roof = v.uy < .1 && v.speed < 4 ? S.roof+.1 : 0; if (S.roof > 1 && S.roof < 1.15) this.saw('roll'); S.fast = v.speed > 29 ? S.fast+.1 : 0; if (S.fast > 1.3 && S.fast < 1.45) this.saw('fast'); }
    else if (S.car && !ms.run && P.alive && !P.hero.rag && !S.car.gone) { const c = S.car.v || S.car, n = g.graph.nearest(c.x, c.z, undefined, 5); if (n && !S.car.v?.bike) for (const o of n.l.off) { const q = g.graph.at(n.l, n.s, o); if (Math.hypot(q.x-c.x, q.z-c.z) < 1.1) { this.saw('park'); break; } } } S.car = P.car || null;
    const lv = g.heat?.level || 0; if (lv > 1 && !S.cop) this.saw('cop'); S.cop = lv > 1;
    if (this.tell && g.time > this.tell.t && !ms.run?.load && !ms.scene && !ms.talk.busy && !ms.dark && !ms.wait4 && !ms.phone.call && !ms.phone.on) { const q = this.tell; this.tell = null; ms.phone.note({ he:'מרפסת', en:'Balcony' }, { he:`צילמו אותך: ״${q.cap[0]}״`, en:`You were filmed: "${q.cap[1]}"` }); if (!ms.save.d.fame && q.k !== 'mission' && q.v > 500) ms.save.d.fame = { L:SEEN, i:0 }; }
  }
  // ---- pictures
  /** right after the picture has been drawn: every fifth of a second a small cut around the player goes into the ring. Where that is slow it happens less often */
  draw() {
    const g = this.g, T = g.time; if (this.off || g.state !== 'play' || !g.started || T < this.next && T > this.next-2) return; this.next = T+this.step; const P = g.player, s = g.R.r.domElement, v = P.car?.v, p = P.rp || P.pos; if (!s?.width) return; V.set(v ? v.x : p.x, (v ? v.y+.5 : (p.y ?? P.y)+1), v ? v.z : p.z).project(g.R.cam); const on = V.z < 1 && Math.abs(V.x) < 1.3 && Math.abs(V.y) < 1.3;
    this.x += ((on ? V.x : 0)-this.x)*.5+(Math.random()-.5)*.012; this.y += ((on ? V.y : 0)-this.y)*.5+(Math.random()-.5)*.012; const h = s.height*(v ? .82 : .64), w = Math.min(s.width, h*W/H), x = clamp((this.x*.5+.5)*s.width-w/2, 0, s.width-w), y = clamp((.5-this.y*.5)*s.height-h/2, 0, s.height-h), [a, b] = cell(this.n%N), t0 = performance.now();
    try { this.ring ||= sheet(); this.ring.getContext('2d').drawImage(s, x, y, w, h, a, b, W, H); } catch (e) { this.off = true; return; } this.n++; const d = performance.now()-t0; this.cost += (d-this.cost)*.2; if (this.n%10 === 0 && this.cost > 2.5 && !this.force) this.step = Math.min(1.2, this.step*1.7); if (this.want && T >= this.want.end) this.post();
  }
  /** the last six seconds become a clip */
  post() {
    const q = this.want, g = this.g, D = POSTS[q.k], n = Math.min(N, this.n), S = { c:sheet(), n }, x = S.c.getContext('2d'); this.want = null; if (!n) return null; this.last = g.time; for (let i = 0; i < n; i++) { const [a, b] = cell((this.n-n+i)%N), [u, v] = cell(i); x.drawImage(this.ring, a, b, W, H, u, v, W, H); }
    // two or three who fit the case, one or two who always say something; nobody twice in a row
    const own = mix([...(q.c?.length ? q.c : D.c)]).slice(0, 3), L = own.concat(mix([...ANY]).slice(0, own.length > 2 ? 1 : 2)), C = []; while (L.length) { const i = Math.max(0, L.findIndex(c => c[0] !== C.at(-1)?.[0])); C.push(L.splice(i, 1)[0]); }
    const w = this.ms.where().split(' '), e = { id:Math.floor(Math.random()*1e9), k:q.k, t:q.cap || any(D.cap), c:C, w:w.slice(0, -1).join(' '), h:w.at(-1), at:this.now, v:Math.round((90+Math.random()*700)*D.w), own:q.k === 'self' ? 1 : 0 }; this.clips.set(e.id, S); while (this.clips.size > CLIPS) this.clips.delete(this.clips.keys().next().value); this.L.unshift(e); this.L.length = Math.min(this.L.length, KEEP); if (!e.own) this.tell = { k:e.k, v:e.v, cap:e.t, t:g.time+4 };
    const m = canvas(W, H), [a, b] = cell(Math.floor(n*.62)); m.getContext('2d').drawImage(S.c, a, b, W, H, 0, 0, W, H); m.toBlob?.(B => { if (!B || typeof FileReader === 'undefined') return; const r = new FileReader(); r.onload = () => { e.pic = r.result; this.ms.save.write(false); }; r.readAsDataURL(B); }, 'image/jpeg', .62); return e;
  }
  // ---- the pages in the phone
  page(p) {
    const f = q => () => { q.seen = this.shown(q).length; p.push({ title:tl(q.t), sub:[q.w, q.h].filter(Boolean).join(' · '), clip:b => this.play(b, q), list:this.shown(q).map(c => ({ t:t(WHO[c[0]] || WHO.day3), s:tl([c[1], c[2]]), col:(WHO[c[0]] || WHO.day3).col })), none:t('ph_nocomment') }); }; const list = () => [{ t:t('ph_post'), s:t('ph_posts'), col:'#d2572b', f:() => { this.want = { k:'self', w:1, end:-1 }; if (!this.n || this.off) { this.want = null; return; } const e = this.post(); if (e) { p.stack.pop(); this.page(p); } } }, ...this.L.map(q => ({ t:tl(q.t), s:`${this.views(q).toLocaleString('en-US')} ${t('ph_views')} · ♥ ${Math.round(this.views(q)*.07)}`, dot:(q.seen ?? -1) < this.shown(q).length, th:q.pic, f:f(q) }))];
    p.push({ title:t({ he:'מרפסת', en:'Balcony' }), sub:t('ph_feed'), foot:this.L.length ? '' : t('ph_nofeed'), list:list() });
  }
  /** the clip runs as long as the page is open */
  play(b, q) {
    const o = el('clip', b), S = this.clips.get(q.id); if (!S) { if (q.pic) el('', o, 'img').src = q.pic; } else { const c = el('', o, 'canvas'), x = c.getContext('2d'), t0 = performance.now(); let k = -1; c.width = W; c.height = H; const f = () => { if (k >= 0 && !c.isConnected) return; const i = Math.floor((performance.now()-t0)/190)%(S.n+3); if (i !== k && i < S.n) { k = i; const [u, v] = cell(i); x.drawImage(S.c, u, v, W, H, 0, 0, W, H); } requestAnimationFrame(f); }; f(); }
    const r = el('', o, 'b'); r.dir = 'auto'; r.textContent = `♥ ${Math.round(this.views(q)*.07)}   ${this.views(q).toLocaleString('en-US')} ${t('ph_views')}`;
  }
}
