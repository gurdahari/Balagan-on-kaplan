// What one does at home: post, doors, sofa, kitchen, bed, clothes, letters and bills, plants, washing, a cat on the balcony, whoever rings at the intercom, and the neighbour below who hears everything.
// The rooms are in world/home.js and world/flat.js, the texts in data/home.js, the lines in data/dialogue/home.js, the television in ui/tv.js. Everything that lasts is kept in the saved game under d.home.
import { U } from '../render/shared.js';
import { damp, dampAngle, wrap } from '../core/util.js';
import { lang, t as tr } from '../core/i18n.js';
import { gender } from '../audio/lines.js';
import { lookOf } from '../actors/looks.js';
import { bar, SONGS, buzz, beep, water } from '../audio/tune.js';
import { LINES } from '../../data/dialogue/home.js';
import { TX, HELLO, FACES, LETTERS, OUTFITS, ADS, BOOKS, RING, SMS, SIGNS } from '../../data/home.js';
const R = Math.random, any = a => a[R()*a.length|0], PI = Math.PI, ils = n => '₪'+Math.round(n).toLocaleString('en-US'), HERO = { d2:0, sex:'m', id:3, r:.3, temper:.4 };
const fresh = () => ({ day:-1, food:5, bag:0, dry:.25, dryB:.2, mail:[{ k:'house', v:0, n:120, at:0 }, { k:'ad', v:0, at:0 }], box:[{ k:'rent', v:0, n:420, at:0 }, { k:'news', v:0, at:0 }], q:[], wash:0, washT:0, tub:0, bowl:0, cat:0, fit:0, boil:-99, broke:0, charge:0, card:0, good:0, been:0, soup:0, loud:0, at:null });
/** where the light on the stairs, the neighbours and the flat are, in the numbers of the house: [x, floor, z] */
const FOOD = /super|market|grocer|green|fruit|kiosk|baker|butcher|cheese|fish|deli|spice|nuts|makolet|minimarket|organic|convenience/;
/** people.js leaves the height of somebody with a home alone */
const HOST = { flee() {}, chase() {} };
export class AtHome {
  constructor(H) {
    const g = this.g = H.g; this.H = H; this.guests = []; this.L0 = []; this.at0 = null; this.L = null; this.tk = this.sec = 0; this.last = {}; this.own = fresh(); this.ringT = 60+R()*50; this.V = { x:0, y:0, z:0, o:{ h:.18, dist:.3 } }; this.near = true; this.auto = {}; this.stairT = 0; this.floor = 0; this.home0 = -1e9; this.noise = 0; this.quietT = 0; // the view: the rig looks .18 below the height it is given
    g.life?.first.unshift(this); g.on('event', e => this.heard(e)); g.on('respawn', e => this.after(e));
    g.missions?.phone?.add?.({ k:'home', color:'#2f7a6a', icon:'M4 11l8-7 8 7M6 10v10h12V10M10 20v-6h4v6', t:TX.pin, f:() => this.route(), n:() => this.d.box.length });
  }
  get d() { const s = this.g.missions?.save; if (!s) return this.own; const d = s.d.home ||= {}; if (d.food === undefined) Object.assign(d, { ...fresh(), ...d }); return d; }
  get now() { return this.g.eat.now; }
  get hour() { return this.g.sky.hours; }
  get night() { const h = this.hour; return h >= 22.5 || h < 6; }
  get dark() { const h = this.hour; return U.uNight.value > .3 || h < 6.6 || h > 16.7; }
  /** the entrance, for the map and the way there */
  get door() { const q = this.H.pt(.2, 0, 1.6); return { x:q[0], z:q[2] }; }
  /** names for the map */
  get names() { return TX; }
  state() { const d = this.d; return { dry:d.dry, food:d.food, mail:d.mail.map(q => LETTERS[q.k].k), charge:d.charge, zap:this.H.tv?.on ? 1 : 0, play:!!this.play, card:d.card }; }
  balcony() { const d = this.d; return { dry:d.dryB, wash:d.wash, bowl:d.bowl > 0 ? 1 : 0 }; }
  // ------------------------------------------------------------------ words
  line(kind, f) { let L = LINES[kind] || []; const n = this.night || this.hour > 20 ? 'night' : 'day', M = L.filter(q => (!q[3]?.hour || q[3].hour === n) && (!f || f(q))); L = M.length ? M : f ? [] : L; if (!L.length) return null; let i = R()*L.length|0; if (L.length > 1 && L[i][0] === this.last[kind]) i = (i+1)%L.length; this.last[kind] = L[i][0]; return L[i]; }
  say(p, kind, f) { const l = Array.isArray(kind) ? kind : this.line(kind, f); return l ? this.g.eat.say(p, l) : 0; }
  /** the hero answers whoever is at the door; to himself he says nothing (the owner, 30 Dec 2026) */
  me(kind, f) { return Array.isArray(kind) || /^(hm_who|v[a-z]_me)$/.test(kind) ? this.say('me', kind, f) : 0; }
  /** a voice without a body: behind a door, from below, out of the intercom */
  voice(kind, name, at, sex, fx) { const g = this.g, l = this.line(kind); if (!l) return 0; const sx = l[3]?.sex || sex || 'f', s = gender(lang() === 'en' ? l[2] : l[1], sx, 'm'), ms = 1300+s.length*62, P = g.player, d = at ? Math.hypot(at[0]-P.x, at[2]-P.z) : 0; g.hud.subtitle(name ? tr(name) : '', s, ms); const o = at ? { x:at[0], y:at[1]-1, z:at[2], d2:d*d } : { d2:0 }; g.scape?.say({ ...o, sex:sx, id:sx === 'f' ? 6 : 9, temper:.6, r:.4 }, s, { id:l[0], ...(fx ? { fx:'mega', flat:true, vol:.6 } : null) }); g.eat.hush = g.time+ms/1000+1.2; return ms/1000; }
  toast(k, o) { this.g.hud.toast(typeof k === 'string' ? tr(TX[k], o) : tr(k, o)); }
  ask(title, L, sub) { return this.g.eat.ask(title, L, sub); }
  ev(kind, o) { this.g.eat.ev(kind, { tags:'home', ...o }); }
  play1(clip, o = {}) { this.g.player.hero.an.play(clip, { fade:.2, next:'loco', ...o }); }
  look3(x, z) { const P = this.g.player; P.yaw = Math.atan2(x-P.x, z-P.z); }
  things() { this.H.things(); } garden() { this.H.garden(); }
  // ------------------------------------------------------------------ everything that can be used, with its place in the world
  list() {
    const H = this.H, C = H.C, L = this.L0, s = (H.out ? 1 : 0)+(C.stairs ? 2 : 0)+(C.bath ? 4 : 0); if (this.sig === s) return L; this.sig = s; L.length = 0; const add = (k, q, r, o) => L.push({ k, x:q[0], y:q[1], z:q[2], r, ...o }), Y = H.Y;
    if (H.out) { add('gate', H.pt(.24, Y[0], -.93), 1.35); add('boxes', H.pt(-.95, Y[0], -.75), .95); }
    if (C.stairs) { for (const q of C.stairs.m.spots) add(q.name, H.of('stairs', q.x, q.y, q.z), q.r); add('button', H.pt(-.56, Y[0], -1.2), .7); for (let k = 1; k < 5; k++) { add('button', H.pt(1.13, Y[k], -.40), .85); for (const e of [-1, 1]) { const i = (k-1)*2+(e > 0 ? 1 : 0); if (i !== 5 && i !== 6) add('nb', H.pt(e*1.28, Y[k], -1.5), .8, { i }); } } add('flat', H.pt(1.42, Y[3], -1.41), 1.2); }
    if (C.bath) { for (const n of ['living','bed','bath']) for (const q of C[n].m.spots) if (q.do !== 'sofa') add(q.do || q.name, H.of(n, q.x+Math.sin(q.yaw)*.42, 0, q.z+Math.cos(q.yaw)*.42), q.r+.3); for (const k of ['slide','room','bathd']) { const w = H.doorAt(k === 'bathd' ? 'bath' : k); add(k, [w[0], H.p.y+H.fy, w[2]], k === 'slide' ? 1.25 : .85); } add('bed', H.of('bed', -1.035, 0, -1.9), 1.35); const y = H.fy; add('rail', H.pt(6.2, y, 1.22), .75); add('chair', H.pt(H.seat[0], y, H.seat[2]), .8); add('pots', H.pt(5.4, y, 1.0), .8); add('bowl', H.pt(5.24, y, .34), .6); add('rack', H.pt(7.95, y, .56), .75); }
    return L;
  }
  look() {
    const g = this.g, H = this.H, P = g.player; this.at0 = this.L = null; if (P.car || !P.alive || P.seq || P.sit || P.hero.rag || !H.a || !H.in && Math.hypot(H.a[0], H.a[2]) > 4.5 || g.eat.card.on) return; let best = 1e9; const fx = Math.sin(P.yaw), fz = Math.cos(P.yaw), S = H.spot;
    for (const q of this.list()) { if (Math.abs(q.y-P.y) > 1) continue; const dx = q.x-P.x, dz = q.z-P.z, d = Math.hypot(dx, dz); if (d > q.r) continue; const w = d-(dx*fx+dz*fz)/(d || 1)*.5+(this.lure === q.k ? -.8 : 0); if (w < best) { best = w; this.at0 = q; } }
    if (this.at0) this.L = this.opts(this.at0.k, this.at0, S).filter(Boolean); if (!this.L?.length) this.at0 = this.L = null;
  }
  /** what can be done there; the first one is the tap */
  opts(k, q, S) {
    const H = this.H, d = this.d, T = TX, D = H.doors, lamp = [T.lamp, () => this.lamp()];
    switch (k) {
      case 'gate': return [[D.gate.open ? T.close : S === 'stairs' ? T.gateIn : T.gate, () => this.open('gate')]];
      case 'boxes': return [d.box.length ? [T.post, () => this.take()] : [T.nopost, () => this.toast('empty')]];
      case 'button': return [[T.light, () => { this.play1('use'); this.stairs(); }]];
      case 'board': return [[T.board, () => this.board()]];
      case 'bikes': return [[T.bikes, () => { this.play1('g_count'); this.toast('bikesIs'); }]];
      case 'nb': return [[T.knock, () => this.knock(q)]];
      case 'flat': return S === 'stairs' ? [D.flat.open ? null : [T.flatIn, () => this.open('flat')]] : [[D.flat.open ? T.shut : T.flatOut, () => this.open('flat')]];
      case 'slide': return [[S === 'balcony' ? D.slide.open ? T.slideShut : T.slideIn : D.slide.open ? T.slideShut : T.slide, () => this.open('slide')]];
      case 'room': case 'bathd': { const n = k === 'room' ? 'room' : 'bath'; return [[D[n].open ? T.close : T.door, () => this.open(n)]]; }
      case 'coffee': return this.pan ? [[this.pan.done ? T.eat : T.cook, () => this.serve()]] : [[T.coffee, () => this.coffee()], [T.cook, () => this.cook()], [T.water, () => this.glass()]];
      case 'fridge': return [[T.fridge, () => this.fridge()]];
      case 'table': return [[T.table, () => this.table()], [d.charge ? T.uncharge : T.charge, () => this.charge()]];
      case 'intercom': return this.ring?.st === 'ring' ? [[T.intercom, () => this.answer()], lamp] : [lamp, [T.listen, () => this.listen()]];
      case 'guitar': return this.play ? [[T.chord, () => { this.play.k++; this.play.t = 0; }], [T.stopg, () => this.stopGuitar()]] : [[T.guitar, () => this.guitar()]];
      case 'sofa': case 'zap': return [[T.tv, () => this.sit()]];
      case 'window': return [[T.window, () => this.window()]];
      case 'books': return [[T.books, () => this.books()], [T.pots, () => this.pour('dry')]];
      case 'bed': return [[T.bed, () => this.bed()], lamp];
      case 'wardrobe': return [[T.wardrobe, () => this.wardrobe()]];
      case 'desk': return [[T.desk, () => this.desk()]];
      case 'shower': return [[T.shower, () => this.shower()], [this.now-d.boil < 4 && d.boil > 0 ? T.boilerOff : T.boiler, () => this.boiler()]];
      case 'mirror': return [[T.mirror, () => this.mirror()], [T.water, () => this.glass(true)]];
      case 'washer': return [[d.tub === 0 ? T.washer : d.tub === 1 ? T.washing : T.take, () => this.washer()]];
      case 'rail': return [[T.rail, () => this.rail()]];
      case 'chair': return [[T.chair, () => this.sitOut()]];
      case 'pots': return [[T.pots, () => this.pour('dryB')]];
      case 'bowl': return [[T.bowl, () => this.bowl()]];
      case 'rack': return d.wash ? [[T.rack, () => this.fold()]] : [];
    } return [];
  }
  // ------------------------------------------------------------------ the key E and the wheel
  sits() { return !!this.g.player.sit?.s.home; }
  title() { return this.g.player.sit?.s.home === 'sofa' ? { he:'טלוויזיה', en:'Television' } : TX.pin; }
  hint() {
    const g = this.g, P = g.player; if (g.eat.card.on) return null; const s = P.sit?.s; if (s?.home === 'sofa') { const v = this.H.tv, L = v.on ? [['E', tr(TX.next)], ['C', tr(TX.look)]] : [['E', tr(TX.tvOn)]]; if (v.on && !g.touch?.on) L.splice(1, 0, ['1-9', '']); L.push(['W', tr(TX.stand)]); if (this.ring?.st === 'ring') L.push(['', tr(TX.rings)]); return L; } if (s?.home) return [['E', tr(TX.stand)]];
    if (!this.L) return null; const L = [['E', tr(this.L[0][0])]]; if (this.L.length > 1 && (g.life.reach_.known || 0) < 7) L.push(['', g.life.reach_.text('more')]); return L;
  }
  acts() {
    const s = this.g.player.sit?.s, V = this.vis, A = (id, x, f, best) => ({ id:'home'+id, he:x.he, en:x.en, do:f, ...(best ? { best } : null) }); let L = []; if (s?.home === 'sofa') { const v = this.H.tv; L = v.on ? [[TX.next, () => v.step(1)], [TX.prev, () => v.step(-1)], [TX.list, () => this.channels()], [TX.argue, () => v.argue()], [TX.louder, () => v.louder(1)], [TX.softer, () => v.louder(-1)], [TX.tvOff, () => v.power(false)]] : [[TX.tvOn, () => v.power(true)], [TX.nap, () => this.sleep(1, true)]]; if (V?.st === 'in') L.push([TX.talk, () => this.chat()], [TX.bye, () => this.bye()]); } else if (this.L && !s) L = this.L; return L.map(([x, f], i) => A(i, x, f));
  }
  input(I) {
    const g = this.g, P = g.player, s = P.sit?.s; if (g.eat.card.on) return false; if (s?.home === 'sofa') return this.watch(I); if (s?.home || P.car || P.seq || !P.alive || !this.at0 || !this.L) return false;
    if (!I.press('use')) return false; if (this.busy > g.time) return true; const f = this.L[0][1]; this.tk = 0; f(); this.L = null; this.tk = .25; return true;
  }
  // ------------------------------------------------------------------ doors
  open(k) { const D = this.H.doors[k], to = !D.open; if (k === 'flat' && to && this.H.spot === 'stairs') { if (!this.H.C.living) { this.H.want = true; this.wait = 'flat'; return; } this.g.sound.play('bolt_rack', { vol:.22, rate:1.25 }); this.play1('use'); } else this.play1('door_open', { rate:1.3 }); this.H.door(k, to); this.auto[k] = this.g.time; if (k === 'flat' && to) this.toDoor(); }
  /** the entrance and the door of the flat fall shut by themselves */
  shut() { const g = this.g, P = g.player; for (const k of ['flat','gate']) { const D = this.H.doors[k]; if (!D.open || g.time-(this.auto[k] || 0) < 1.8) continue; const q = this.H.doorAt(k), v = this.vis?.p; if (Math.hypot(P.x-q[0], P.z-q[2]) > 1.25 && !(v && Math.hypot(v.x-q[0], v.z-q[2]) < 1.5 && Math.abs(v.y-(q[1]-1.1)) < 1)) this.H.door(k, false); } }
  // ------------------------------------------------------------------ stairs
  /** the light on the stairs: one minute; by = a visitor has pressed the switch on his way up */
  stairs(by) { this.H.light('stairs', 1); this.stairT = this.g.time+60; this.low = 99; this.tick(by || this.g.player, .7); }
  tick(p, rate) { this.g.sound.play('ui_click', { vol:.4, rate, x:p.x, y:p.y+1.2, z:p.z }); }
  /** nobody climbs three floors in the dark: whoever has gone up a few steps without light finds the switch; after a minute it clicks and is dark again */
  minute() {
    const g = this.g, H = this.H, v = this.vis?.p, me = H.spot === 'stairs', way = !!v?.way?.length && v.y-H.p.y < H.Y[3]-.4;
    if (H.lamp.stairs) {
      if (g.time < this.stairT) return; H.light('stairs', 0); if (me || way) this.tick(me ? g.player : v, .55); if (!this.dark) return;
      g.after(.5, () => { if (H.lamp.stairs) return; if (H.spot === 'stairs') this.me('hm_dark'); else if (way && this.vis?.p === v) this.voice('vs_dark', { he:v.name, en:v.name }, [v.x, v.y+1.6, v.z], v.sex); }); if (way) this.nap = g.time+4; return;
    }
    if (!me) this.low = 99; if (!this.dark) return; if (me) { this.low = Math.min(this.low ?? 99, H.a[1]); if (H.a[1]-this.low > 1.1) this.stairs(); } if (way && g.time > (this.nap || 0)) this.stairs(v);
  }
  take() { const d = this.d, L = d.box.splice(0); this.play1('use'); this.g.sound.play('cloth_2', { vol:.4 }); d.mail.unshift(...L); while (d.mail.length > 6) { const i = d.mail.findLastIndex(q => !q.n); d.mail.splice(i < 0 ? d.mail.length-1 : i, 1); } this.g.hud.toast(tr(TX.got)+L.map(q => tr(LETTERS[q.k].t)).join(', ')); this.things(); this.save(); }
  board() { this.g.eat.card.open({ cls:'bill', title:tr({ he:'לוח המודעות', en:'Notice board' }), list:SIGNS.board.map(b => ({ t:b.t[0], s:b.t.slice(1).join(' '), f:() => this.g.eat.card.close() })) }); }
  knock(q) { const g = this.g, at = [q.x, q.y, q.z], S = SIGNS.doors[q.i]; this.look3(q.x, q.z); this.play1('use'); for (let i = 0; i < 3; i++) g.after(.25+i*.2, () => g.sound.play('hit_wood_1', { vol:.35, x:q.x, y:q.y+1.2, z:q.z })); this.busy = g.time+3; const kind = ['nb_peled','nb_doctor','nb_mates','nb_door','nb_opposite','','','nb_top'][q.i]; g.after(1.4, () => { if (R() < .22 && q.i !== 3) this.toast('nobody'); else this.voice(kind, { he:S.name.split(' · ')[0], en:q.i === 3 ? 'Jacqueline' : 'Behind the door' }, at); }); }
  // ------------------------------------------------------------------ kitchen
  coffee() { const g = this.g; this.busy = g.time+5; this.play1('use'); g.sound.play('coffee_machine', { vol:.5 }); g.after(3.6, () => { if (this.H.spot !== 'flat') return; g.inside.take({ how:'drink', hold:'mug', hp:6 }); g.after(3, () => this.me('hm_coffee')); }); }
  glass(tap) { const g = this.g, off = water(g.sound, 'tap', .12); this.busy = g.time+2; this.play1(tap ? 'wipe_face' : 'use'); g.after(1.3, off); if (!tap) g.after(1.4, () => g.inside.take({ how:'drink', hold:'cup', hp:2 })); }
  cook() { const g = this.g, d = this.d; if (d.food < 2) { this.toast('noeggs'); return; } d.food -= 2; this.things(); this.play1('work_counter', { next:'loco' }); this.me('hm_cook'); this.pan = { t:g.time, s:g.sound.loop('grill_loop', { vol:.2 }), done:false }; g.after(4, () => { if (this.g.player.hero.an.mode === 'clip') this.g.player.hero.an.loco(.3); }); }
  serve() { const g = this.g, p = this.pan; if (!p) return; if (!p.done) { this.play1('work_counter'); g.after(2, () => g.player.hero.an.loco(.3)); return; } p.s.stop(.3); this.pan = null; if (p.burnt) { this.me('hm_burnt'); g.after(3.5, () => { if (this.H.in) this.voice('nb_smell', TX.jacq, this.H.pt(5, this.H.Y[2]+1.6, -2)); }); return; } g.inside.take({ how:'eat', hold:'bun', hp:35 }); this.ev('eat', { k:.1 }); }
  fridge() {
    const g = this.g, d = this.d; this.H.door('fridge', true); this.play1('use'); const shut = () => g.after(.3, () => this.H.door('fridge', false)), n = d.food, L = []; if (d.bag) L.push([TX.fill, () => { d.food = Math.min(12, d.food+d.bag); d.bag = 0; g.player.hero.wear = g.player.hero.wear.filter(w => !w.got); this.things(); this.toast('filled'); this.me('hm_fill'); this.save(); shut(); }]);
    if (n) L.push([TX.eat, () => { d.food--; this.things(); g.inside.take({ how:'eat', hold:'bun', hp:14 }); this.save(); shut(); }]); if (n > 1) L.push([TX.drink, () => { d.food--; this.things(); g.inside.take({ how:'drink', hold:'cup', hp:6 }); shut(); }]); L.push([TX.stare, () => { this.me(n ? 'hm_fridge' : 'hm_fridge_empty'); if (!n && !d.bag) g.after(4, () => this.toast('buyhint')); g.after(2.4, shut); }]); this.ask(TX.fridgeT, L, n ? tr(TX.left, { n }) : tr(TX.none));
  }
  // ------------------------------------------------------------------ letters
  table() {
    const d = this.d; if (!d.mail.length) { this.toast('notable'); return; } const day = Math.floor(this.now/24); this.ask(TX.tableT, [...d.mail.map(q => { const l = LETTERS[q.k]; return [l.t, () => this.letter(q), { r:q.n ? ils(q.n) : undefined, s:q.n && day-q.at > 2 ? tr(TX.over) : undefined }]; }), [TX.later, null]]);
  }
  letter(q) {
    const g = this.g, d = this.d, l = LETTERS[q.k], C = g.eat.card, drop = () => { const i = d.mail.indexOf(q); if (i >= 0) d.mail.splice(i, 1); C.close(); this.things(); this.save(); }, L = []; g.sound.play('cloth_1', { vol:.35 });
    if (q.n) L.push({ t:tr(TX.pay), r:ils(q.n), big:true, f:() => { if ((g.player.money || 0) < q.n) { this.toast('poor'); return; } g.eat.money(-q.n, l.t); drop(); this.toast('paid'); if (q.k === 'open') delete g.eat.d.debts[q.u]; if (q.k === 'rent' && !d.mail.concat(d.box).some(e => e.k === 'rent')) { d.broke = 0; g.after(9, () => this.sms(TX.landlord, SMS.paid)); } g.after(1.5, () => this.me('hm_bill', e => e[0] === 'hmj_2')); } }); if (q.k === 'thanks') L.push({ t:tr(TX.hang), big:true, f:() => { d.card = 1; drop(); this.me('hm_card'); } });
    L.push({ t:tr(TX.later), f:() => C.close() }); if (!q.n || q.k === 'fine') L.push({ t:tr(TX.throw), f:() => { drop(); g.sound.play('plastic_drop_1', { vol:.3 }); if (q.k === 'fine') { d.q.push({ k:'fine', v:q.v, n:Math.round(q.n*1.5) }); } } }); C.open({ cls:'bill', title:tr(l.t), sub:tr(l.s[Math.min(l.s.length-1, q.v || 0)]), list:L }); if (q.k === 'fine' && !q.seen) { q.seen = 1; this.me('hm_fine'); } else if (q.k === 'power' && !q.seen) { q.seen = 1; this.me('hm_bill', e => e[0] === 'hmj_1'); }
  }
  /** every morning at seven */
  post(day) {
    const g = this.g, d = this.d, B = d.box, add = (k, o = {}) => { if (B.length < 6) B.push({ k, v:0, at:day, ...(LETTERS[k].n ? { n:LETTERS[k].n } : null), ...o }); }, have = k => [...B, ...d.mail].filter(q => q.k === k); const n = day-(d.first ??= day);
    if (n && n%6 === 0) { const o = have('rent').length; add('rent', { v:Math.min(2, o) }); if (o > 1) d.broke = 1; } if (n%6 === 2) add('power'); if (n%6 === 4) add(n%12 < 6 ? 'town' : 'water'); if (n && n%5 === 3) add('house'); for (const q of d.q.splice(0)) add(q.k, q); const D = g.eat.d.debts; for (const u in D) if (![...B, ...d.mail].some(q => q.u === u)) add('open', { n:D[u], u }); if (d.good > 1) { d.good -= 2; add('thanks', { v:day%3 }); } if (R() < .45) add('ad', { v:R()*3|0 }); if (R() < .3) add('news');
    const late = have('rent').find(q => day-q.at > 2); if (late && !late.told) { late.told = 1; const i = Math.min(2, late.v+(d.broke ? 1 : 0)); g.after(12, () => this.sms(TX.landlord, SMS.rent[i])); }
  }
  sms(who, text) { this.g.missions?.sms?.(who, text); }
  charge() { const d = this.d; d.charge = d.charge ? 0 : 1; this.play1('use'); if (d.charge) { this.toast('charged'); this.g.sound.play('ui_confirm', { vol:.25 }); } this.things(); }
  // ------------------------------------------------------------------ the intercom and whoever comes
  /** somebody rings; k = one of data/home.js RING */
  bell(k) {
    const g = this.g, d = this.d; if (this.ring || this.vis || g.missions?.run) return false; let L = RING.filter(q => (q.k !== 'scene' || d.scene) && (q.k !== 'soup' || d.soup > 0) && (q.k !== 'friend' || this.hour > 9) && (q.k === 'soup' || !this.night)); if (this.last.ring) L = L.filter(q => q.k !== this.last.ring); if (k) L = RING.filter(q => q.k === k && (k !== 'scene' || d.scene)); if (!L.length) return false; let w = L.reduce((s, q) => s+q.w, 0)*R(), Q = L[0]; for (const q of L) if ((w -= q.w) <= 0) { Q = q; break; } this.last.ring = Q.k; const sex = Q.sex || (Q.k === 'scene' ? d.scene.sex : R() < .5 ? 'f' : 'm');
    if (Q.door) { this.comes(Q, sex, 0); return true; } this.ring = { Q, sex, st:'ring', t:g.time+24, n:0 }; this.sound(); this.toast('rings'); return true;
  }
  sound() { const r = this.ring; if (!r || r.st !== 'ring') return; buzz(this.g.sound); if (++r.n < 3) this.g.after(7, () => this.ring === r && this.sound()); }
  answer() {
    const g = this.g, r = this.ring; if (!r) return; r.st = 'talk'; this.play1('phone_listen'); const t = this.me('hm_who'); g.after(t+.1, () => { if (this.ring !== r) return; const s = this.voice('ic_'+r.Q.k, TX.ring, null, r.sex, true); g.after(Math.min(2.2, s*.7), () => { if (this.ring !== r) return; const no = () => { this.ring = null; this.voice('ic_no', TX.ring, null, r.sex, true); }; this.ask(TX.ring, [[TX.let, () => this.let()], [r.Q.up ? TX.notnow : TX.ignore, no]]); }); });
  }
  let() { const g = this.g, r = this.ring; this.ring = null; if (!r) return; beep(g.sound, 420, 3, .05); this.H.door('gate', true); this.auto.gate = g.time+3; if (r.Q.up) { this.comes(r.Q, r.sex, r.Q.k === 'friend' ? 5 : 8); return; } g.after(1.2, () => this.voice('ic_thanks', TX.ring, null, r.sex, true)); if (r.Q.k === 'survey') this.ringT = 40; }
  /** a person on the way up; stands at the door after s seconds */
  comes(Q, sex, s) {
    const g = this.g, P = g.people, H = this.H, v = this.vis = { Q, sex, st:'way', t:g.time }, L = (P.B.ready || []).filter(a => a.sex === sex && !/police|medical|construction|sports|business/.test(a.id)); const F = FACES[Q.k], av = F && L.find(a => a.id === F.av) || any(L); if (!av) { this.vis = null; return; }
    for (let i = 0; i < 8; i++) g.after(s*.3+i*.55, () => { if (this.vis === v && H.in) { const q = H.pt(.6, H.Y[1]+(H.Y[3]-H.Y[1])*i/8, -3); g.sound.play('step_tile_'+(1+i%3), { vol:.35, x:q[0], y:q[1], z:q[2] }); } });
    g.after(s, () => { if (this.vis !== v) return; if (!H.in || !H.C.stairs) { this.vis = null; return; } const y = (H.Y[2]+H.Y[3])/2, a = H.pt(.7, y, -4.7), p = v.p = P.add(av, { state:'post', keep:true, own:'life' }); p.x = a[0]; p.y = a[1]; p.z = a[2]; p.k = { ...p.k, room:1, tint:Q.k === 'friend' ? [.10,.30,.34,1] : Q.k === 'committee' ? [.24,.26,.20,1] : p.k.tint, ...(F && lookOf(P.B, av, F)) }; p.name = tr({ friend:TX.friend, committee:TX.shmulik, soup:TX.jacq }[Q.k] || TX.someone); p.home = HOST; p.brain = (q, dt) => this.drive(q, dt); if (Q.k === 'soup') p.wear = [['pot','handL']]; else if (Q.k === 'committee') p.wear = [['book','handR'],['glasses','head']]; this.go(p, [[.7, H.Y[3], -2.15], [.72, H.Y[3], -1.41]], () => { v.st = 'door'; v.t = g.time; p.face = H.pt(3, 0, -1.41); this.bang(v, 0); }); });
  }
  bang(v, n) { const g = this.g; if (this.vis !== v || v.st !== 'door') return; if (this.H.doors.flat.open) { this.toDoor(); return; } const q = this.H.doorAt('flat'); v.p.act('use', { once:true, fade:.15, next:'idle_neutral_1' }); for (let i = 0; i < 3; i++) g.after(i*.21, () => g.sound.play('hit_wood_2', { vol:.55, x:q[0], y:q[1], z:q[2] })); if (!n) this.toast('atdoor'); this.lure = 'flat'; if (n > 3) { this.leave(v, 'vc_no'); return; } g.after(7, () => this.bang(v, n+1)); }
  /** walks along points of the house; f = there */
  go(p, W, f) { p.way = W.map(w => this.H.pt(...w)); p.then = f; p.face = null; p.state = 'walk'; p.act(null); }
  drive(p, dt) {
    const w = p.way?.[0], P = this.g.player; if (w) { const dx = w[0]-p.x, dz = w[2]-p.z, d = Math.hypot(dx, dz), blocked = Math.hypot(P.x-p.x-dx/(d || 1)*.5, P.z-p.z-dz/(d || 1)*.5) < .42 && Math.abs(P.y-p.y) < 1 && !P.sit; if (d < .1) { p.way.shift(); if (!p.way.length) { p.v = 0; p.y = w[1]; const f = p.then; p.then = null; f?.(); } return; } p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 9, dt); p.bl = blocked ? (p.bl || 0)+dt : Math.max(0, (p.bl || 0)-dt*.5); p.v = damp(p.v, blocked && p.bl < .9 ? 0 : 1.15, 7, dt); const s = Math.min(d, p.v*dt); p.x += dx/d*s; p.z += dz/d*s; p.y += (w[1]-p.y)*Math.min(1, s/d); return; } p.v = 0; if (p.sat) return; const f = p.face || P; p.yaw = dampAngle(p.yaw, Math.atan2(f.x === undefined ? f[0]-p.x : P.x-p.x, f.z === undefined ? f[2]-p.z : P.z-p.z), 6, dt);
  }
  /** the door is open and somebody stands there */
  toDoor() {
    const g = this.g, v = this.vis, d = this.d; if (!v || v.st !== 'door' || v.met) return; v.met = true; this.lure = null; const p = v.p; p.face = null; this.busy = g.time+1.5; const k = v.Q.k, L8 = (s, f) => g.after(s, () => { if (this.vis === v && !p.gone) f(); });
    if (k === 'friend') L8(.5, () => { const t = this.say(p, 'vf_hi'); L8(1.1, () => this.inside(v)); L8(t+1.2, () => this.me('vf_me')); });
    else if (k === 'committee') L8(.5, () => { const t = this.say(p, 'vc_hi'); L8(t, () => this.ask(TX.shmulik, [[TX.give, () => { if ((g.player.money || 0) < 120) { this.toast('poor'); this.leave(v, 'vc_no'); return; } g.eat.money(-120, LETTERS.house.t); const i = d.mail.findIndex(q => q.k === 'house'); if (i >= 0) { d.mail.splice(i, 1); this.things(); } this.leave(v, 'vc_paid'); }], [TX.notnow, () => this.leave(v, 'vc_no')]])); });
    else if (k === 'soup') L8(.5, () => { const quiet = d.quiet; const t = this.say(p, quiet ? 'nb_quiet' : 'nb_soup'); d.quiet = 0; L8(t, () => { p.wear = []; d.soup = 0; d.food = Math.min(12, d.food+3); this.things(); this.toast('soup'); this.me('vn_me'); L8(3, () => this.leave(v, 'vn_hi')); }); });
    else L8(.5, () => { const t = this.say(p, 'vs_hi'); L8(t, () => { d.scene = null; d.food = Math.min(12, d.food+2); this.things(); this.toast('cookies'); this.me('vs_me'); L8(3.4, () => this.ask(TX.someone, [[TX.offer, () => this.inside(v)], [TX.bye, () => this.leave(v)]])); }); });
  }
  inside(v) { const H = this.H, p = v.p, C = H.C.living, s = C?.m.spots.filter(q => q.do === 'sofa')[1]; if (!s) return; v.st = 'in'; v.t = this.g.time; v.chat = this.g.time+14; const f = H.fy, sx = 4.86+s.x, sz = -.18+s.z; this.go(p, [[1.85, f, -1.41], [3.6, f, -1.15], [5.35, f, -1.35], [sx+.28, f, sz]], () => { p.sat = true; p.yaw = C.p.yaw+s.yaw; const q = H.of('living', s.x+.03, s.h-.55, s.z); p.x = q[0]; p.y = q[1]; p.z = q[2]; p.act('sit_chair', { fade:.4 }); }); }
  chat() { const v = this.vis; if (v?.st !== 'in' || !v.p.sat) return; v.chat = this.g.time+26+R()*20; const t = this.say(v.p, 'vf_chat'); this.g.after(t+.3, () => { if (this.vis === v && R() < .6) this.me('vf_me', q => q[0] === 'vfm_3'); }); }
  bye() { const v = this.vis; if (v?.st === 'in') this.leave(v, v.Q.k === 'friend' ? 'vf_bye' : null); }
  leave(v, kind) {
    const g = this.g, H = this.H, p = v.p; if (!p || p.gone) { this.vis = null; return; } const t = kind ? this.say(p, kind) : 0, sat = p.sat; v.st = 'go'; this.lure = null; g.after(t*.8+.2, () => { if (p.gone) return; p.sat = false; p.y = H.p.y+(sat ? H.fy : H.Y[3]); const f = H.fy, y = (H.Y[2]+H.Y[3])/2; if (sat) this.H.door('flat', true); this.auto.flat = g.time+4; this.go(p, [...(sat ? [[5.35, f, -1.35], [3.6, f, -1.15], [1.85, f, -1.41]] : []), [.72, H.Y[3], -1.45], [.7, H.Y[3], -2.15], [.7, y, -4.9]], () => { g.people.remove(p); if (this.vis === v) this.vis = null; }); }); this.ringT = 150+R()*150;
  }
  listen() { this.play1('phone_listen'); this.g.sound.play('radio_static', { vol:.12 }); this.g.after(1.2, () => this.me('hm_street')); }
  lamp() { const n = this.room(), H = this.H; H.light(n); this.man = true; this.g.sound.play('ui_click', { vol:.3, rate:.8 }); }
  // ------------------------------------------------------------------ sofa and television
  sit(i = 0) {
    const g = this.g, H = this.H, C = H.C.living, P = g.player; if (!C) return; const S = C.m.spots.filter(s => s.do === 'sofa'), q = S[this.vis?.st === 'in' ? 0 : i] || S[0], w = H.of('living', q.x-.06, 0, q.z); this.seat = { x:w[0], z:w[2], y:w[1], yaw:C.p.yaw+q.yaw, top:w[1]+q.h, h:q.h, occ:0, view:this.V, home:'sofa', q }; P.sitDown(this.seat); g.after(.5, () => { if (P.sit?.s === this.seat) P.hero.an.play('sit_relaxed', { fade:.7 }); }); g.rig.yaw = this.seat.yaw; g.rig.pitch = .03; this.view(0, true); this.things(); if (!H.tv.on) g.after(.7, () => { if (P.sit?.s === this.seat) H.tv.power(true); });
  }
  /** the eye leans towards the screen (near) or stays behind the sofa, between the two seats: heads left and right, the set in the middle */
  view(dt, cut) { const C = this.H.C.living, v = this.V, y = this.g.rig.yaw, near = this.near && this.H.tv.on, t = C.m.tv, a = near ? this.H.of('living', t.x-.56, .81, t.z) : this.H.of('living', this.seat.q.x+.1, 1.22, t.z), q = this.g.rig.side ?? .36, x = a[0]+Math.cos(y)*q, z = a[2]-Math.sin(y)*q, k = cut ? 1 : 1-Math.exp(-4*dt); v.x += (x-v.x)*k; v.y += (a[1]-v.y)*k; v.z += (z-v.z)*k; v.o.dist = near ? .3 : 1.35; v.o.fov = near ? 60 : 37; if (cut) this.g.rig.cut(); }
  watch(I) {
    const v = this.H.tv, T = v.on; for (let i = 1; i <= 9; i++) if (I.key('Digit'+i)) { I.hit.delete('Digit'+i); if (!T) v.power(true); v.go(i-1); return true; } if (T && I.press('cam')) { this.near = !this.near; return true; } if (T && (I.wheel > 0 || I.wheel < 0)) { v.step(I.wheel > 0 ? 1 : -1); I.wheel = 0; return true; } if (I.press('use')) { T ? v.step(1) : v.power(true); return true; } return false;
  }
  channels() { const v = this.H.tv; this.g.eat.card.open({ cls:'pick', title:tr(TX.list), i:v.n, list:v.names().map((q, i) => ({ t:q.t, s:q.s, f:() => { this.g.eat.card.close(true); v.go(i); } })), close:() => {} }); }
  // ------------------------------------------------------------------ guitar, books, window
  guitar() { const P = this.g.player; this.play = { k:0, i:0, t:.2, n:0, S:any(SONGS) }; P.hero.wear = [...P.hero.wear.filter(w => w[0] !== 'guitar_play'), ['guitar_play','chest']]; P.hero.an.play('guitar', { fade:.3 }); this.things(); this.ev('music', { k:.3, r:10 }); }
  stopGuitar() { const P = this.g.player; if (!this.play) return; const n = this.play.n; this.play = null; P.hero.wear = P.hero.wear.filter(w => w[0] !== 'guitar_play'); if (P.hero.an.mode === 'clip') P.hero.an.loco(.3); this.things(); if (n > 3) this.me('hm_guitar'); }
  books() { this.ask(TX.booksT, [...BOOKS.map(b => [b[0], () => { const P = this.g.player; this.busy = this.g.time+4; P.hero.wear = [...P.hero.wear.filter(w => w[0] !== 'book'), ['book','handR']]; P.hero.an.play('read_book', { fade:.3 }); this.g.hud.subtitle('', tr(b[1]), 5200); this.g.after(4.6, () => { P.hero.wear = P.hero.wear.filter(w => w[0] !== 'book'); if (P.hero.an.mode === 'clip') P.hero.an.loco(.3); }); }]), [TX.later, null]]); }
  window() { const g = this.g; this.play1('lean_wall', { next:undefined }); this.me(g.sky.weather === 'rain' ? this.d.wash === 2 ? 'hm_rain' : 'hm_rain' : g.rally?.on ? 'hm_rally' : 'hm_window'); }
  rail() { const g = this.g, P = g.player, q = this.H.pt(this.H.a[0], this.H.fy, 1.05); P.place(q[0], q[2], this.H.p.yaw, q[1]); P.hero.an.play('lean_rail', { fade:.4 }); if (R() < .7) g.after(1.2, () => this.me(g.rally?.on ? 'hm_rally' : 'hm_window')); }
  sitOut() { const g = this.g, H = this.H, s = H.seat, w = H.pt(s[0], H.fy, s[2]), yaw = H.p.yaw+.5; g.player.sitDown({ x:w[0], z:w[2], y:w[1], yaw, top:w[1]+.45, h:.45, occ:0, home:'chair' }); g.rig.yaw = yaw; g.rig.pitch = .05; }
  pour(k) { const g = this.g, d = this.d, was = d[k], off = water(g.sound, 'can', .09); this.busy = g.time+2.4; this.play1('spray', { rate:.8 }); g.after(1.9, off); g.after(2, () => { d[k] = 0; k === 'dry' ? this.things() : this.garden(); this.me(was > .55 ? 'hm_dry' : 'hm_wet'); if (g.player.hero.an.mode === 'clip') g.player.hero.an.loco(.3); this.save(); }); }
  // ------------------------------------------------------------------ bedroom and bathroom
  bed() {
    const g = this.g, h = this.hour; if (g.missions?.run || g.heat?.level > 0) { this.toast('nosleep'); return; } const din = g.rally?.on, till = to => (to-h+24)%24, hm = v => String(Math.floor(v)).padStart(2, '0')+':'+String(Math.round(v%1*60)).padStart(2, '0'); this.ask(TX.bedT, [[TX.morning, () => this.sleep(till(7.5)), { r:'07:30' }], din ? null : [TX.hour, () => this.sleep(1), { r:hm((h+1)%24) }], h > 6 && !din && h < 17.5 ? [TX.evening, () => this.sleep(till(18.5)), { r:'18:30' }] : null, din ? null : (d => d*24+16-h > 1.5 ? [TX.saturday, () => this.sleep(d*24+16-h), { r:'16:00' }] : null)((6-(g.life?.day ?? 6)+7)%7), [TX.save, () => { this.keep(); this.toast('saved'); }]].filter(Boolean), din ? tr(TX.noisy) : undefined);
  }
  /** lies down, time passes, the game is saved; sofa = a nap in front of the television */
  sleep(h, sofa) {
    const g = this.g, H = this.H, P = g.player, C = H.C.bed; this.busy = g.time+4; if (sofa) { g.inside.fade(() => { g.eat.skip(h); this.age(); P.health = Math.min(100, P.health+12); }); g.after(1.4, () => this.me('hm_nap')); return; } const q = C.m.bed, w = H.of('bed', -1.14, 0, -1.80), v = H.of('bed', -1.18, .62, -1.43); P.sitDown({ x:w[0], z:w[2], y:w[1], yaw:C.p.yaw+PI, top:w[1]+.53+.55, h:.5, occ:0, home:'bed', hold:true, view:{ x:v[0], y:v[1], z:v[2], o:{ h:.18, dist:2.1, fov:52 } } }); g.rig.yaw = C.p.yaw-PI/2+.5; g.rig.pitch = .42; g.rig.cut(); P.hero.an.play('sleep_side', { fade:.6 }); this.me('hm_sleep'); g.sound.play('cloth_1', { vol:.4 });
    g.after(2.6, () => g.inside.fade(() => { H.tv.power(false, true); for (const k of ['living','bed','bath']) H.light(k, 0); this.man = false; if (g.rally?.on && h > 4) g.rally.stop(); /* the town goes home while the hero sleeps */ g.eat.skip(h); this.age(); P.health = h > 4 ? 100 : Math.min(100, P.health+20*h); g.eat.sober?.(1); P.standUp(); const o = H.of('bed', q.x+.1, 0, q.z-.45); P.place(o[0], o[2], H.p.yaw, o[1]); g.rig.yaw = H.p.yaw+.4; g.rig.cut(); this.keep(); this.ev('sleep', { k:.1, r:3 }); if (h > 4) { P.hero.an.play('fid_stretch', { fade:.1, next:'loco' }); g.after(1.4, () => this.me('hm_wake')); if (this.d.loud) { this.d.loud = 0; this.d.soup = R() < .5 ? 1 : 0; } } }));
  }
  keep() { this.g.missions?.save.write({ home:true }); } save() { this.g.missions?.save.write(this.H.in ? { home:true } : false); }
  wardrobe() { const g = this.g, d = this.d, H = this.H; H.door('robeL', true); H.door('robeR', true); g.eat.card.open({ cls:'pick', title:tr(TX.wardrobeT), i:d.fit, list:OUTFITS.map((o, i) => ({ t:tr(o.t), s:tr(o.s), r:i === d.fit ? tr(TX.wearing) : undefined, f:() => { g.eat.card.close(true); this.busy = g.time+2; this.play1('fid_hair'); g.sound.play('cloth_2', { vol:.5 }); g.inside.fade(() => { this.dress(i); H.door('robeL', false); H.door('robeR', false); }); g.after(1.5, () => this.me('hm_clothes')); this.save(); } })), close:() => { H.door('robeL', false); H.door('robeR', false); } }); }
  /** the jacket changes its colour, glasses and bag come and go */
  dress(i) { const h = this.g.player.hero, o = OUTFITS[i] || OUTFITS[0], all = new Set(OUTFITS.flatMap(q => (q.w || []).map(w => w[0]))); this.d.fit = i; h.k.tint = o.c || null; h.wear = [...h.wear.filter(w => w.got || !all.has(w[0])), ...(o.w || []).map(w => [...w])]; }
  desk() { this.play1('use'); this.ask(TX.deskT, [...ADS.map(a => [a[0], () => { this.g.hud.subtitle('', tr(a[2]), 4600); this.g.after(3.6, () => this.me('hm_flat')); }, { r:ils(a[1]) }]), [TX.bin, null]]); }
  mirror() { this.play1('fid_face'); this.me(this.g.player.health < 45 ? 'hm_mirror_hurt' : 'hm_mirror'); }
  boiler() { const d = this.d, on = this.now-d.boil < 4 && d.boil > 0; d.boil = on ? -99 : this.now || .01; this.g.sound.play('ui_click', { vol:.4, rate:.7 }); if (!on) this.toast('boils'); }
  shower() { const g = this.g, d = this.d, P = g.player, t = this.now-d.boil, hot = !d.broke && t > .45 && t < 4 && d.boil > 0; this.busy = g.time+4; const off = water(g.sound, 'shower', .22); g.inside.fade(() => { g.eat.skip(.15); }); g.after(.8, () => { if (!hot) g.sound.play('gasp', { vol:.5 }); this.me(hot ? 'hm_hot' : 'hm_cold'); }); g.after(3.4, () => { off(); P.health = Math.min(100, P.health+(hot ? 25 : 8)); this.play1('wipe_face'); if (hot) d.boil = Math.min(d.boil, this.now-3); }); }
  // ------------------------------------------------------------------ washing, cat
  washer() { const g = this.g, d = this.d; if (d.tub === 0) { if (d.wash) { this.toast('nothing'); return; } d.tub = 1; d.washT = this.now+.9; this.play1('use'); g.sound.play('car_door_close', { vol:.3, rate:1.5 }); beep(g.sound, 1400, 1); this.toast('washing'); } else if (d.tub === 1) this.toast('washing'); else { d.tub = 0; d.wash = 1; d.dryT = this.now+4; this.play1('pickup'); this.garden(); this.toast('hangs'); this.save(); } }
  fold() { const d = this.d; if (d.wash === 1) { this.toast('damp'); return; } d.wash = 0; this.garden(); this.play1('use'); this.toast('folded'); this.g.after(1, () => this.me('hm_clothes', q => q[0] === 'hma_3')); this.save(); }
  bowl() { const d = this.d; if (d.bowl) { this.toast('bowlIs'); return; } if (!d.food) { this.toast('nofood'); return; } d.food--; d.bowl = 1; this.catT = this.g.time+25+R()*30; this.play1('pickup'); this.garden(); this.things(); this.toast('bowlIs'); this.save(); }
  /** comes when nobody looks, eats, washes itself and goes again; after a few visits it lies on the rug */
  stray(dt) {
    const g = this.g, H = this.H, d = this.d, S = g.life?.pets, a = this.cat; if (a) { if (a.gone) { this.cat = null; return; } a.T = 1e9; if (g.time > this.catEat && d.bowl && !a.in) { d.bowl = 0; this.garden(); a.rest('groom', 1e9); } if (g.time > this.catGo && H.spot !== 'balcony' && !(a.in && H.spot === 'flat')) { S.drop(a); this.cat = null; } return; }
    if (!S || !H.in || !H.C.bath || g.time < (this.catT ?? 0)) return; const inside = d.cat > 2 && H.spot === 'stairs' && R() < .02; if (!(d.bowl && H.spot !== 'balcony') && !inside) return; const q = inside ? H.of('living', .95, 0, -3.2) : H.pt(5.36, H.fy, .56), c = this.cat = S.put('cat', q[0], q[2], { who:d.catWho ??= R()*4|0, y:q[1], yaw:H.p.yaw+(inside ? 1 : -2.4), keep:true, st:inside ? 'lie' : 'sit' }); c.y = c.ty = q[1]; c.in = inside; c.T = 1e9; c.flee = () => { if (this.cat === c) { S.drop(c); this.cat = null; } }; c.go = () => {}; c.walkOff = () => {}; if (!inside) d.cat++; this.catEat = g.time+16; this.catGo = g.time+150; this.catT = g.time+240; g.sound.play('cat_meow_'+(1+(R()*3|0)), { vol:.5, x:q[0], y:q[1], z:q[2] }); if (H.spot === 'flat') this.toast('catIs'); g.after(6, () => { if (this.cat === c && H.spot === 'balcony') this.me('hm_cat'); });
  }
  // ------------------------------------------------------------------ time
  /** plants, washing and post follow the clock of the game, also while the player is away */
  age() {
    const g = this.g, d = this.d, t = this.now, h = Math.max(0, Math.min(200, t-(d.at ?? t))); d.at = t; const wet = g.sky.weather === 'rain'; let G = false, a = d.dry, b = d.dryB; d.dry = Math.min(1, d.dry+h/60); d.dryB = wet ? Math.max(0, d.dryB-h/2) : Math.min(1, d.dryB+h/40); if (Math.floor(a*4) !== Math.floor(d.dry*4) && this.H.C.living) this.things(); if (Math.floor(b*4) !== Math.floor(d.dryB*4)) G = true;
    if (d.tub === 1 && t > d.washT) { d.tub = 2; if (this.H.spot === 'flat') { beep(g.sound, 2100, 4); this.toast('washed'); } } if (d.wash === 1 && !wet && t > d.dryT) { d.wash = 2; G = true; } if (d.wash && wet && !this.wetT) { if (d.wash === 2 && this.H.in) { this.toast('rainy'); this.me('hm_rain', q => q[0] === 'hmx_2'); } d.wash = 1; d.dryT = t+5; this.wetT = 1; G = true; } if (!wet) this.wetT = 0; if (G && this.H.out) this.garden();
    const day = Math.floor((t-7)/24); if (d.day !== day) { if (d.day >= 0 || day > 0) this.post(day); d.day = day; }
  }
  /** what the player does in town comes back as a letter or a visitor */
  heard(e) {
    const g = this.g, d = this.d, me = e.who === 'player' || e.who === g.player, to = e.to === 'player' || e.to === g.player, k = e.kind, T = String(e.tags || ''); if (me && (k === 'buy' || k === 'theft') && FOOD.test(T)) { d.bag = Math.min(8, d.bag+3); return; } if (me && /^(help|return|gift|lend|calm)$/.test(k) && !/table|home/.test(T)) { d.good++; if (e.to?.sex) d.scene = { sex:e.to.sex, k }; return; } if (me && /^(shove|insult|shout)$/.test(k) && e.to?.sex && R() < .2) d.scene = { sex:e.to.sex, k }; if ((k === 'fine' || k === 'arrest') && (to || me) && !d.q.some(q => q.k === 'fine')) d.q.push({ k:'fine', v:k === 'arrest' ? 1 : 0 });
  }
  cross(was, now) {
    const g = this.g, H = this.H, d = this.d; if (now === 'flat' && was !== 'balcony') { this.man = false; if (this.dark) H.light('living', 1); this.age(); if (g.time-this.home0 > 400 && was) { this.home0 = g.time; g.after(1.1, () => { if (H.spot === 'flat') this.me(g.rally?.on ? 'hm_rally' : this.night ? 'hm_night' : 'hm_in'); }); } d.been = 1; this.ringT = Math.max(this.ringT, 25); } if (was === 'flat' && now === 'stairs') { this.stopGuitar(); g.after(2, () => { if (H.spot !== 'flat' && H.spot !== 'balcony') for (const k of ['living','bed','bath']) H.light(k, 0); }); H.tv.on && !this.vis && H.tv.power(false); }
    if (now === 'stairs' && !was) { this.floor = 0; if (this.dark) this.stairs(); this.age(); } if (!now) { this.lure = null; if (H.lamp.stairs) this.stairT = g.time+8; if (was === 'flat' || was === 'balcony') { this.stopGuitar(); H.tv.power(false, true); } }
  }
  moved() {}
  room() { const a = this.H.a; return a[2] > -5.3 ? 'living' : a[0] < 3.9 ? 'bath' : 'bed'; }
  // ------------------------------------------------------------------ waking up here
  /** the game starts and was saved at home */
  spawn(S) { this.dress(this.d.fit || 0); if (S?.home) this.back = { t:this.g.time, how:'load' }; }
  /** after hospital or police the hero wakes up at home next morning, once the home is known */
  after(e) { const g = this.g; if (!this.d.been || g.missions?.run || g.rally?.on || e?.why !== 'wasted' && e?.why !== 'busted') return; g.after(5.5, () => { if (g.missions?.run || g.rally?.on || g.player.car || !g.player.alive || g.heat?.level > 0) return; this.back = { t:g.time, how:'down' }; }); }
  /** runs before everything else, also while the house is not near */
  wake() {
    const b = this.back, H = this.H, g = this.g; if (!b) return; if (!H.C.bath) { H.want = H.fast = true; if (!H.ready || !g.people?.ok && g.time-b.t < 6) return; return; } if (b.on) return; b.on = true; g.inside.fade(() => { const P = g.player; if (P.car) P.leaveNow?.(); if (P.sit) P.standUp(); if (b.how === 'down') { g.eat.skip((8-this.hour+24)%24); P.health = 100; } const q = H.C.bed.m.bed, w = H.of('bed', q.x+.1, 0, q.z-.45); P.place(w[0], w[2], H.p.yaw, w[1]); g.rig.yaw = H.p.yaw+.4; g.rig.pitch = .1; g.rig.cut(); g.phys.focus?.([P.pos]); this.back = null; H.want = H.fast = false; this.age(); if (this.dark) H.light('bed', 1); g.after(1, () => this.me(b.how === 'down' ? 'hm_mirror_hurt' : 'hm_wake', b.how === 'down' ? q => q[0] === 'hmh_2' : null)); this.keep(); });
  }
  /** the pin on the map and the page of the phone lead here */
  route() { const M = this.g.missions, q = this.door; if (!M?.run) M?.lead(q, 'home'); this.g.missions?.phone?.close?.(); this.toast('route'); }
  hello() { const d = this.d, g = this.g; if (d.hello || !g.started || g.missions?.run || g.rally?.on || g.time < 150) return; d.hello = 1; this.sms(TX.friend, HELLO); }
  // ------------------------------------------------------------------ every frame, while the house is near
  update(dt) {
    const g = this.g, H = this.H, P = g.player, d = this.d; if (P.sit?.s.home === 'sofa') { this.view(dt); const t = H.C.living.m.tv, w = H.of('living', t.x, 0, t.z); P.lookYaw = H.tv.on ? Math.atan2(w[0]-P.x, w[2]-P.z) : undefined; P.lookPitch = H.tv.on ? .34 : undefined; this.eyes = 1; } else if (this.eyes) { this.eyes = 0; P.lookYaw = P.lookPitch = undefined; } if ((this.tk -= dt) <= 0) { this.tk = .12; this.look(); } if (this.play) this.strum(dt); if (P.sit?.s.home !== 'sofa' && this.seat && !P.sit) this.seat = null; this.guests.length = 0; if (this.vis?.p && !this.vis.p.gone) this.guests.push(this.vis.p); if (this.cat && !this.cat.gone) this.guests.push(this.cat);
    if (this.wait === 'flat' && H.C.bath) { this.wait = null; H.want = false; if (H.spot === 'stairs') this.open('flat'); } if ((this.sec -= dt) > 0) return; this.sec = .5; this.shut(); this.stray(.5); this.minute();
    if (H.spot === 'stairs') { const f = H.Y.findLastIndex(y => H.a[1] > y+.1); if (f > this.floor && f < 4) { this.floor = f; if (f && (this.last.st ??= 0) < 3) { this.last.st++; this.me('hm_stairs', q => q[0] === 'hms_'+f); } } } if (H.spot !== 'flat' && H.spot !== 'balcony') return; this.age();
    const n = H.spot === 'flat' ? this.room() : 'living'; if (!this.man) { if (this.dark) H.light('living', 1); H.light('bed', n === 'bed' && this.dark ? 1 : 0); } H.light('bath', n === 'bath' ? 1 : 0); if (P.health < 100) P.health = Math.min(100, P.health+.12); if (this.pan) { const p = this.pan, t = g.time-p.t; if (!p.done && t > 11) { p.done = true; beep(g.sound, 1700, 2); } if (p.done && !p.burnt && t > 40) { p.burnt = true; p.s.vol(.34); g.sound.play('smoke_hiss_loop', { vol:.2 }); this.me('hm_burnt'); } if (t > 90) { p.s.stop(.3); this.pan = null; } }
    if (!g.missions?.run) { if (this.ring) { if (this.ring.st === 'ring' && g.time > this.ring.t) { this.ring = null; this.toast('missed'); this.ringT = 60+R()*60; } else if (this.ring.st === 'talk' && g.time > this.ring.t+30) this.ring = null; } else if (!this.vis && (this.ringT -= .5) < 0) { this.ringT = 130+R()*170; this.bell(); } } const v = this.vis; if (v?.st === 'in' && v.p.sat) { if (g.time > v.chat && g.time > g.eat.hush && !g.eat.card.on) this.chat(); if (g.time-v.t > 260) this.bye(); }
    // the neighbour below
    const loud = this.night && (this.play || H.tv.on && H.tv.vol > 1); this.noise = loud ? this.noise+.5 : Math.max(0, this.noise-.25); if (this.noise > 22 && g.time > this.quietT) { this.quietT = g.time+45; const q = H.pt(5, H.fy-.2, -2.5); for (let i = 0; i < 4; i++) g.after(i*.28, () => g.sound.play('hit_wood_1', { vol:.6, rate:.6, x:q[0], y:q[1], z:q[2] })); g.after(1.4, () => this.voice('nb_noise', TX.jacq, q, 'f')); d.loud = 1; this.noise = 0; } else if (d.loud && !loud && this.quietT-g.time < 10 && this.quietT) { d.quiet = 1; d.soup = 1; this.quietT = 0; }
  }
  strum(dt) { const p = this.play, P = this.g.player; if (P.speed > .7 || !this.H.in || P.car) { this.stopGuitar(); return; } if ((p.t -= dt) > 0) return; p.t = 2; bar(this.g.sound, p.S[p.i%p.S.length], (p.k+(p.i>>2))%3, .26); p.i++; p.n++; if (P.hero.an.mode !== 'clip') P.hero.an.play('guitar', { fade:.3 }); }
}
