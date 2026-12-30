// One person of a scene. A passer-by (people.js) whose brain is lent to the director: walks, sits down, turns, acts, speaks, hands things over; given back to the street afterwards.
import { clamp, damp, dampAngle, wrap, dist2, smooth } from '../core/util.js';
import { walk } from '../missions/nav.js';
import { heardBy } from './script.js';
const R = Math.random, any = L => L[Math.floor(R()*L.length)];
/** value of a track [[t, a, b]..] at the time t */
const at = (L, t, k) => { let i = 1; while (i < L.length-1 && L[i][0] < t) i++; const a = L[i-1], b = L[i] || a, f = b[0] > a[0] ? clamp((t-a[0])/(b[0]-a[0])) : 0; return a[k]+(b[k]-a[k])*f; };
/** what is played while a motion does not exist (yet) */
const ALT = { cry_sit:'sit_hurt', cry_stand:'facepalm', hug_long:'hug', rega:'stop_hand', shrug:'fid_shrug', wave_off:'wave_2', propose:'kneel_help', hands_mouth:'cover_nose', throw_drink:'throw_low', wipe_face:'facepalm', search_pockets:'fid_look_1', look_watch:'fid_scratch', kiss:'hug', hug_lift:'hug', arm_shoulder:null, shake_head:'fid_neck', tug:'push', air_guitar:'dance_cool', sit_down:null, stand_up:null };
/** motions of the whole body that are made for a seat; everything else only moves the arms of somebody who sits */
const SEAT = /^(sit_|cry_sit)/, HANDS = /^(phone_|drink|eat|smoke|film|give|read_book|clap|take_picture|selfie|cry|facepalm|cover_nose|hands_mouth|rega|shrug|fid_shrug|wave|point|talk_|laugh|listen|arms_crossed|shake_head|look_watch|stop_hand)/;
const TALK = [['talk_neutral_1','talk_neutral_2','talk_neutral_3','talk_neutral_4','talk_neutral_5','talk_relaxed','talk_relaxed_2','talk_cool','talk_sure'], ['talk_excited','talk_excited_2','talk_sure_2','talk_nervous','talk_neutral_2'], ['talk_angry','talk_angry_2','talk_stressed','argue']];
const HEAR = [['listen','listen_2','listen_3','listen_4'], ['listen','listen_excited','listen_no'], ['listen_angry','listen_no']];
/** hands that say the same as the words: first fitting one */
const HANDS_OF = [[/נשבע/, 'g_swear'], [/בבקשה|תעשה טובה/, 'g_beg'], [/משוגע|נורמלי|הזוי/, 'g_crazy'], [/מעבר לפינה|שם למעלה|מהרחוב|לכיוון/, 'g_there'], [/\b(אחת|שתיים|שניים|שלוש|שלושה|ארבע|ארבעה|חמש|עשר)\b|פעמיים/, 'g_count'], [/די[.!]|מספיק|נמאס/, 'g_enough'], [/^(אוי|וואי)/, 'g_oy'], [/^(רגע|חכ[הי])/, 'rega'], [/ענק|גדול/, 'g_big'], [/טעים|מושלם|יופי/, 'g_tasty'], [/ככה ככה|בערך/, 'g_soso'], [/^(בוא|בואי|תבוא)/, 'g_come'], [/^אני .*[.!]$/, 'g_me'], [/^(מה|למה|איך|מי|איפה|כמה)\b.*\?/, 'g_what'], [/^(כן|ברור|נכון|בטח)/, 'g_nod'], [/!$/, 'g_chop']];
export class Actor {
  constructor(S, id, spec, p) {
    this.S = S; this.g = S.g; this.id = id; this.q = spec; this.p = p; this.st = 'scene'; this.path = null; this.goal = null; this.till = 0; this.seat = null; this.base = null; this.turn = undefined; this.limit = 0; this.had = p.wear.length; this.kept = { mood:p.mood };
    if (p.group) { p.group.m = p.group.m.filter(q => q !== p); p.group = null; } p.keep = true; p.own = 'scene'; p.scene = S; p.edge = null; p.nxE = null; p.state = 'scene'; p.mood = spec.mood ?? .3; if (spec.who) p.role = spec.who; if (spec.name) p.name = spec.name; if (p.arms) { p.hold(null); p.arms = null; } if (p.pose) p.act(null); p.brain = (_, dt, near) => this.step(dt, near);
  }
  get x() { return this.p.x; } get z() { return this.p.z; } get y() { return this.p.y ?? this.g.city.T(this.p.x, this.p.z)+.14; } get T() { return this.g.people.time; } get ok() { const p = this.p; return !this.over && !p.gone && p.alive && p.state === this.st; } get moving() { return !!(this.path || this.goal || this.slide); } get head() { return this.y+(this.seat ? 1.24 : this.p.height*.93); }
  /** the name of a motion that this body has */
  clip(n) { const L = this.g.people.lib, s = this.p.sex; if (!n || n === '-') return null; if (L.get(n, s)) return n; const a = ALT[n]; return a && L.get(a, s) ? a : null; }
  info(n) { return this.g.people.lib.get(n, this.p.sex); }
  // ------------------------------------------------------------------ motions
  /** what the body does when nothing else is asked for */
  pose(n) { this.base = this.clip(n); const d = this.base && !this.seat && !this.moving && this.clip(n+'_down'); if (d) { this.p.act(d, { once:true, next:this.base, fade:.25 }); this.till = this.T+this.info(d).dur; return this.info(d).dur; } if (!this.till && !this.moving) this.rest(.35); return 0; }
  rest(fade = .35) { const p = this.p; if (this.seat) { const b = this.base; if (b && SEAT.test(b)) { p.act(b, { fade }); if (p.arms) this.arms(null); } else { p.act(this.sitting, { fade }); this.arms(b); } } else { p.act(this.base && !this.moving ? this.base : null, { fade }); if (this.lay && !this.moving) this.arms(null); } }
  arms(n, mask = 'arms') { const p = this.p; if (this.down) return; n = this.clip(n); if (p.arms === n) return; p.hold(n, n ? mask : undefined); if (!n) p.arms = null; this.lay = !!n; }
  /** plays a motion; loops last `s` seconds. Returns the seconds it takes */
  act(n, s) {
    n = this.clip(n); if (!n || this.down) return s || .3; const c = this.info(n), p = this.p, d = c.loop ? s || 3 : c.dur; if (this.seat) { if (SEAT.test(n)) p.act(n, { fade:.35 }); else if (c.loop) this.arms(n); else p.gesture(n, { mask:'upper', w:1, fade:.25 }); } else if (this.moving) { if (c.loop) this.arms(n, 'upper'); else p.gesture(n, { mask:'upper', w:1, fade:.2 }); } else { if (this.lay) this.arms(null); p.act(n, c.loop ? { fade:.35 } : { once:true, next:'loco', fade:.25 }); if (c.path || c.turn) this.along(c); }
    this.till = this.T+d-(c.loop ? 0 : .22); return d;
  }
  /** a short motion on top of whatever the body does */
  sign(n) { n = this.clip(n); if (!n || this.down) return 0; const c = this.info(n); if (c.loop) return this.act(n, 2.4); this.p.gesture(n, { mask:'upper', w:.95, fade:.2 }); return c.dur; }
  look(o, s = 3) { if (o) this.p.lookAt(o.x, o.head ?? (o.y ?? 0)+1.6, o.z, s); }
  face(o) { if (o && !this.seat) this.turn = Math.atan2(o.x-this.p.x, o.z-this.p.z); }
  // ------------------------------------------------------------------ speaking
  /** one line [id, he, en, options]; returns its length */
  say(q, o = {}, you) {
    const p = this.p, to = you || this.S.who(heardBy(this.S.def, this.id, o)), m = o.mood ?? this.q.mood ?? .3; p.mood = o.shout ? .9 : m; p.say = 0; if (to) { this.look(to, 6); if (!this.moving && !this.seat && to !== this && Math.abs(wrap(Math.atan2(to.x-p.x, to.z-p.z)-p.yaw)) > .5 && !o.stay) this.face(to); }
    const s = this.g.scape.talk.line(p, o.shout ? [q[0], q[1], q[2], { ...q[3], shout:true }] : q, to ? to.sex || to.p?.sex || 'm' : 'm', to && !to.off ? to.p || to : null, { must:true }); this.S.hush(s); if (o.do) this.act(o.do, s); else if (!this.till || this.T > this.till-.3) { const L = TALK[m > .72 || o.shout ? 2 : m > .45 ? 1 : 0].filter(n => this.clip(n)), n = any(L), h = !this.seat && !this.moving && R() < .55 && !this.held() && HANDS_OF.find(w => w[0].test(q[1]))?.[1]; if (n) this.act(n, s+.2); if (h && this.clip(h)) this.g.after(.12, () => { if (this.ok && !this.seat) this.sign(h); }); } return s;
  }
  get sex() { return this.p.sex; }
  /** somebody else speaks: a listening body, now and then */
  hear(o, s) { this.look(o, s+.4); if (this.seat || this.moving || this.till || this.base || this.lay || this.held() || R() > .6) return; const m = this.p.mood, L = HEAR[m > .62 ? 2 : m > .45 ? 1 : 0].filter(n => this.clip(n)); if (L.length) this.act(any(L), s+.5); }
  // ------------------------------------------------------------------ things in the hands
  /** wear: { head:'beanie', back:'backpack' } */
  dress(w) { for (const at in w) { const n = this.S.D.item(w[at]); if (n && !this.p.wear.some(q => q[1] === at)) { const q = [n, at, null, null]; q.on = true; this.p.wear.push(q); } } }
  has(n) { return this.p.wear.some(w => w.sc && (!n || w.n === n)); }
  take(n, hand = 'handR') { const item = this.S.D.item(n); if (!item) return false; this.lose(hand); const w = [item, hand, this.S.D.grip(n), null]; w.sc = true; w.n = n; this.p.wear.push(w); return true; }
  held(n) { return this.p.wear.find(w => w.sc && (!n || w.n === n || w[1] === n)); }
  lose(n) { const w = this.held(n), L = this.p.wear; if (w) L.splice(L.indexOf(w), 1); return w; }
  // ------------------------------------------------------------------ seats
  sitting = 'sit_chair';
  /** the body follows the way that belongs to a motion: c.path = [[t, left, ahead]..], c.turn = [[t, degrees to the left]..] */
  along(c, o = {}) { const p = this.p; this.slide = { c, t:0, d:c.dur, x:p.x, z:p.z, y0:this.y, y1:o.y ?? this.y, yaw:o.yaw ?? p.yaw, k:o.k ?? 1, then:o.then }; }
  /** to a point within some tenths of a second, then what comes next */
  shift(b, yaw, d, then, v = 0) { const p = this.p; this.slide = { a:[p.x, this.y, p.z], b, yaw, t:0, d:Math.max(.05, d), v, then }; }
  /** puts the person on a seat at once (nobody looks) or lets them sit down */
  sit(s, now) {
    const p = this.p, y = s.bench ? s.y : s.y+s.h-.55, f = [Math.sin(s.yaw), Math.cos(s.yaw)], at = [s.x+f[0]*.03, y, s.z+f[1]*.03]; this.seat = s; this.path = this.goal = null; if (s.bench) { s.bench.occ = (s.bench.occ || 0)+1; p.spot = s.bench; } else p.spot = s; s.occ = s.bench ? 1 : (s.occ || 0)+1; this.st = p.state = 'sit'; p.v = 0; this.sitting = s.tb && s.h < .6 ? any(['sit_table','sit_chair']) : 'sit_chair'; this.turn = undefined; const end = () => { [p.x, p.y, p.z] = at; p.yaw = s.yaw; p.v = 0; this.rest(now ? 0 : .3); };
    if (now) { end(); return 0; } const c = this.clip('sit_down') && this.info('sit_down'), k = s.tb ? .5 : 1; if (!c) { p.act(this.sitting, { fade:.6 }); this.shift(at, s.yaw, .75, end); return .85; }
    const F = [at[0]+f[0]*.4*k, this.g.city.T(at[0], at[2])+.14, at[2]+f[1]*.4*k], d = Math.hypot(F[0]-p.x, F[2]-p.z), t = Math.max(.3, d/1.05); this.shift(F, s.yaw, t, () => { p.yaw = s.yaw; p.act('sit_down', { once:true, next:this.sitting, fade:.16 }); this.along(c, { k, y, then:end }); }, d/t); return t+c.dur;
  }
  /** a free spot beside the seat where one stands up and sits down */
  side(s) { const S = this.g.scenes.stage, f = [Math.sin(s.yaw), Math.cos(s.yaw)], l = [f[1], -f[0]]; for (const [a, b] of s.bench ? [[0, .55], [.1, .75]] : [[.62, -.08], [-.62, -.08], [0, -.72], [.55, -.6], [-.55, -.6]]) { const x = s.x+l[0]*a+f[0]*b, z = s.z+l[1]*a+f[1]*b; if (S.free(x, z, .24)) return [x, z]; } return [s.x-f[0]*.7, s.z-f[1]*.7]; }
  rise() {
    const s = this.seat, p = this.p; if (!s) return 0; const [x, z] = this.side(s), y = this.g.city.T(x, z)+.14, c = this.clip('stand_up') && this.info('stand_up'); this.leaveSeat(); this.arms(null); this.st = p.state = 'scene'; p.y = p.y ?? y; this.till = 0; const off = () => { if (this.path || this.goal) p.act(null, { fade:.2 }); }; if (!c) { p.act(null, { fade:.45 }); this.shift([x, y, z], p.yaw, .7, off); return .75; }
    p.act('stand_up', { once:true, next:'loco', fade:.15 }); if (s.bench) { this.along(c, { y, then:off }); return c.dur; } this.along(c, { y, k:.45, then:() => { const d = Math.hypot(x-p.x, z-p.z), t = Math.max(.25, d/1.1); this.shift([x, y, z], p.yaw, t, off, d/t); } }); return c.dur+.55;
  }
  leaveSeat() { const s = this.seat, p = this.p; if (!s) return; if (p.spot) { p.spot.occ = Math.max(0, (p.spot.occ || 1)-1); p.spot = null; } if (s.bench) s.occ = 0; this.seat = null; }
  // ------------------------------------------------------------------ walking
  /** o: run, v (metres per second), gap = stop that far away, yaw = look that way at the end, sit = seat to take there */
  go(x, z, o = {}) {
    let d0 = 0; if (this.seat) d0 = this.rise(); const p = this.p, d = Math.hypot(x-p.x, z-p.z), g = this.g; this.goal = null; this.o = o; this.path = d > 24 ? walk(g, p.x, p.z, x, z).slice(1).map(q => [q[0], q[2]]) : [[x, z]]; this.speed(o); let L = 0, a = [p.x, p.z]; for (const q of this.path) { L += Math.hypot(q[0]-a[0], q[1]-a[1]); a = q; } this.limit = this.T+L/this.top*1.45+3.5+d0; this.till = 0; this.turn = undefined; if (!this.slide) { p.act(null, { fade:.25 }); } if (this.lay && !o.arms) this.arms(null); return L/this.top;
  }
  speed(o) { this.top = o.run ? 3.3+this.p.r*.7 : o.v || clamp(this.p.v0, 1.05, 1.5); }
  /** walks up to somebody who may move */
  to(w, gap = 1.1, o = {}) { const d0 = this.seat ? this.rise() : 0, d = Math.hypot(w.x-this.p.x, w.z-this.p.z); if (d < gap+.12 && !o.keep) { this.face(w); this.look(w); return 0; } this.go(w.x, w.z, o); this.goal = w; this.gap = gap; this.keepUp = !!o.keep; this.limit = this.T+d/this.top*1.6+4+d0; return d/this.top; }
  /** comes nearer and waits for the cue, that many metres before the point */
  near(x, z, gap) { this.go(x, z, { v:1.6, wait:true }); const L = [[this.p.x, this.p.z], ...(this.path || [])]; let s = gap; for (let i = L.length-1; i > 0; i--) { const a = L[i-1], b = L[i], d = Math.hypot(b[0]-a[0], b[1]-a[1]); if (d >= s) { const k = 1-s/d; L.length = i; L.push([a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k]); this.path = L.slice(1); return; } s -= d; } this.halt(); }
  halt() { this.path = this.goal = null; this.keepUp = false; if (!this.slide) this.rest(.3); }
  arrive() { const o = this.o || {}, w = this.goal; this.path = this.goal = null; if (o.then) { this.rest(.2); return o.then(); } if (w) { this.face(w); this.look(w); } else if (o.yaw !== undefined) this.turn = o.yaw; if (o.sit && !o.sit.occ) { this.sit(o.sit); return; } if (o.wait && !this.p.wear.some(w => w.sc)) { this.act('phone_text', 40); return; } this.rest(.3); }
  /** thirty small decisions a second: which way, how fast, around what */
  step(dt, near) {
    const p = this.p, T = this.T, g = this.g; if (p.state !== this.st) { if (this.down) { if (p.state !== 'walk') return; this.down = false; p.state = this.st = 'scene'; p.edge = null; this.rest(.3); } else { this.S.lost(this); return; } }
    const s = this.slide; if (s) { this.glide(s, p, dt); return; }
    if (this.till && T > this.till) { this.till = 0; if (!this.moving) this.rest(.4); else if (this.lay) this.arms(null); } if (this.seat) { p.v = 0; return; }
    if ((this.path || this.goal) && T > (this.eyeT || 0)) { const P = g.player.pos; this.eyeT = T+.45; this.unseen = (p.x-P.x)**2+(p.z-P.z)**2 > 200 && !this.S.D.stage.seen(p.x, p.y, p.z); } const top = this.unseen ? Math.max(this.top, 3.4) : this.top; // out of sight nobody dawdles
    let tx, tz, want = 0; const w = this.goal; if (w) { const d = Math.hypot(w.x-p.x, w.z-p.z); if (d < this.gap+(this.keepUp ? .1 : 0)) { if (!this.keepUp) { this.arrive(); } } else { if (d > 26 && !(this.pt > T)) { this.pt = T+2.5; this.path = walk(g, p.x, p.z, w.x, w.z).slice(1, -1).map(q => [q[0], q[2]]); } else if (d < 22) this.path = null; if (!this.path?.length) { tx = w.x; tz = w.z; want = Math.min(top, (d-this.gap)*1.7+.45); } } }
    if (this.path?.length) { const q = this.path[0], d = Math.hypot(q[0]-p.x, q[1]-p.z), last = this.path.length === 1; if (d < (last ? .16 : .9)) { this.path.shift(); if (!this.path.length && !this.goal) { this.path = null; this.arrive(); } } else { tx = q[0]; tz = q[1]; want = last ? Math.min(top, .4+d*1.9) : top; } }
    if (tx !== undefined && want > 0) this.walk(p, tx, tz, want, dt, near); else { p.v = damp(p.v, 0, 9, dt); if (p.v < .1) p.v = 0; if (this.turn !== undefined) { p.yaw = dampAngle(p.yaw, this.turn, 6.5, dt); if (Math.abs(wrap(p.yaw-this.turn)) < .03) this.turn = undefined; } }
  }
  glide(s, p, dt) {
    s.t += dt; if (s.c) { const t = Math.min(s.t, s.d), P = s.c.path, A = s.c.turn, sn = Math.sin(s.yaw), cs = Math.cos(s.yaw), l = P ? at(P, t, 1)*s.k : 0, f = P ? at(P, t, 2)*s.k : 0; p.x = s.x+cs*l+sn*f; p.z = s.z-sn*l+cs*f; p.y = s.y0+(s.y1-s.y0)*smooth(.2, .95, t); p.yaw = s.yaw+(A ? at(A, t, 1)*Math.PI/180 : 0); p.v = 0; }
    else { const k = s.v ? clamp(s.t/s.d) : smooth(0, 1, s.t/s.d); p.x = s.a[0]+(s.b[0]-s.a[0])*k; p.z = s.a[2]+(s.b[2]-s.a[2])*k; p.y = s.a[1]+(s.b[1]-s.a[1])*k; p.yaw = dampAngle(p.yaw, s.yaw, 9, dt); p.v = s.v; }
    if (s.t >= s.d) { this.slide = null; if (!s.c) { [p.x, p.y, p.z] = s.b; p.v = 0; } s.then?.(); }
  }
  walk(p, tx, tz, want, dt, near) {
    const g = this.g, T = this.T; let a = Math.atan2(tx-p.x, tz-p.z); const d = Math.hypot(tx-p.x, tz-p.z); if (T > this.limit) { this.ghost = T+1; if (T > this.limit+14 && !this.S.D.stage.seen(p.x, p.y, p.z)) { p.x = tx; p.z = tz; } }
    if (near && !(this.ghost > T) && d > .5) { if (!(this.ft > T)) { this.ft = T+.13; const y = this.y+.45, ray = b => g.phys.cast(p.x, y, p.z, Math.sin(b), 0, Math.cos(b), Math.min(.95, d)) === Infinity; if (ray(a)) this.off = 0; else { const s = this.off < 0 ? -1 : 1; this.off = [.5*s, -.5*s, .95*s, -.95*s, 1.45*s, -1.45*s, 2.1*s].find(o => ray(a+o)) ?? 0; } if (this.px === undefined || Math.hypot(p.x-this.px, p.z-this.pz) > .35) { this.px = p.x; this.pz = p.z; this.pt2 = T; } else if (T-this.pt2 > 1.6) { this.ghost = T+1.1; this.pt2 = T; } } a += this.off || 0; }
    p.yaw = dampAngle(p.yaw, a, 8, dt); p.v = damp(p.v, want, 5, dt); let sx = 0, sz = 0; for (const q of g.people.cell(p)) if (q !== p && !q.rag && q.state !== 'sit') { const dx = p.x-q.x, dz = p.z-q.z, e = dx*dx+dz*dz; if (e < .7 && e > .0001) { const f = .25/e; sx += dx*f; sz += dz*f; } } const P = g.player; if (!P.car && this.goal !== this.S.me) { const dx = p.x-P.x, dz = p.z-P.z, e = dx*dx+dz*dz; if (e < .8 && e > .0001) { sx += dx/e*.35; sz += dz/e*.35; } }
    p.x += (Math.sin(p.yaw)*p.v+clamp(sx, -.8, .8))*dt; p.z += (Math.cos(p.yaw)*p.v+clamp(sz, -.8, .8))*dt;
  }
  // ------------------------------------------------------------------ the end of the part
  /** back to the street: walks on, or stays at the table */
  free(o = {}) {
    if (this.over) return; this.over = true; const p = this.p; p.brain = null; p.own = null; p.scene = null; p.life = undefined; p.keep = false; if (p.gone) return; p.mood = Math.min(.6, this.kept.mood); p.wear = p.wear.filter(w => !w.sc || o.things !== false && w.n !== undefined && !/ring/.test(w.n)); if (/down|up|fight|flee/.test(p.state) && p.state !== this.st) return;
    if (this.slide) { const s = this.slide; this.slide = null; if (this.seat) { const q = this.seat; p.x = q.x; p.z = q.z; p.y = q.bench ? q.y : q.y+q.h-.55; p.yaw = q.yaw; } else if (s.b) [p.x, p.y, p.z] = s.b; } if (this.seat) { p.state = 'sit'; p.act(this.sitting, { fade:.4 }); if (!p.arms) p.hold('phone_text', 'arms'); return; } p.from = { x:this.S.x, z:this.S.z }; p.state = 'walk'; p.edge = null; p.nxE = null; p.act(null, { fade:.3 }); if (p.arms) { p.hold(null); p.arms = null; } if (this.q.run) { p.state = 'flee'; p.until = this.T+4; }
  }
}
