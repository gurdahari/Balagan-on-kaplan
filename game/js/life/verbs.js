// What the verbs do beyond motion, words and the event. Called when the motion takes effect: (L, a = who does it, t = target, e = event, v = verb).
// Returns false (it did not work), seconds (it keeps the actor busy that long) or nothing. e.taken = true: no further answer; e.none = true: no event.
import { THREE } from '../render/shared.js';
import { clamp, dist2, hash } from '../core/util.js';
import { BRK } from '../fx/breakables.js';
import { READ, LOOT, INTERCOM } from '../../data/lifetexts.js';
import { SHOUTS, ITEMS, GOODS } from '../../data/life.js';
import { say2 } from './engine.js';
const R = Math.random, any = L => L[Math.floor(R()*L.length)];
/** a voice without a body: behind a door, in a car, in a shelter */
class Voice { constructor(t, sex, id) { this.x = t.x; this.y = t.y+.1; this.z = t.z; this.sex = sex; this.id = id; this.height = 1.5; this.temper = .5; this.mood = .3; this.say = 0; this.role = 'neutral'; this.alive = true; this.d2 = 9; } }
const voice = (t, n = 0) => t.voice ||= new Voice(t, hash(Math.round(t.x*3), Math.round(t.z*3)+n) < .5 ? 'm' : 'f', 7000+Math.floor(hash(Math.round(t.x), Math.round(t.z)+n)*900));
/** a text that is read, not spoken */
const card = (L, q, ms = 5200) => L.g.hud.toast(say2(q), ms, 'read');
const later = (L, s, f) => L.g.after(s, f);
/** somebody behind it answers after a moment */
const inside = (L, t, kind, s = 1.2) => later(L, s, () => { const q = voice(t); L.say(q, kind, 0, 'player'); });
/** an alarm goes off for some seconds */
export function alarm(L, t, s = 9) { const c = t.o; if ((t.alarmT || 0) > L.time) return; t.alarmT = L.time+s; L.mark(t, 'alarm', s); const S = L.g.sound, on = q => S.event?.('car.alarm', { x:t.x, y:t.y+.8, z:t.z, key:c.id, on:q }); let n = 0; const f = () => { if (c.gone || L.time > t.alarmT || c.v?.speed > 3) { on(false); c.blink = 0; return; } on(true); c.blink = n++%2 ? 3 : 0; later(L, .45, f); }; f(); L.event('alarm', t.x, t.z, { y:t.y, k:.45, r:22, to:null, what:c.type }); }
/** a push by hand for things that give way to cars: they fall over instead of flying */
export function tip(L, a, t, sp = 1.7) {
  const q = t.o, e = q.e, k = BRK[e?.o.brk]; if (!e || !k || e.off || k[1] > 70) return false; const dx = t.x-a.x, dz = t.z-a.z, l = Math.hypot(dx, dz) || 1, B = L.g.breakables, ux = dx/l, uz = dz/l; B.smash(e, { x:a.x, y:a.y, z:a.z, vx:ux*sp, vy:0, vz:uz*sp, speed:sp, mass:80, fx:ux, fz:uz, rx:uz, rz:-ux, vlong:sp, model:{ wid:.5, len:.4 }, body:{ applyImpulse() {} }, car:null }, k); L.mark(t, 'fallen'); return true;
}
/** stands it up again where it was */
export function restore(L, t) { const q = t.o, e = q.e, B = L.g.breakables; if (!e?.off) return false; const i = B.live.findIndex(d => d.e === e); if (i >= 0) { B.kill(B.live[i]); B.live.splice(i, 1); } t.x = e.a[0]; t.z = e.a[2]; t.y = q.it.y; e.off = false; e.col = null; L.g.fields.hide(q.K, q.i, 0); const c = L.g.phys.scells.get(Math.floor(e.a[0]/64)*4096+Math.floor(e.a[2]/64)); if (c?.on) L.g.phys.make(e); L.unmark(t, 'fallen'); return true; }
/** a free place on a bench, a chair, the edge of a planter; null when it is taken */
export function seat(L, t, a) {
  const o = t.o, it = o.it, yaw = t.yaw, s = Math.sin(yaw), c = Math.cos(yaw), P = L.g.people, taken = (x, z) => P.near.some(p => p !== a.o && p.state === 'sit' && dist2(p.x, p.z, x, z) < .2) || a !== L.me && L.g.player.sit && dist2(L.me.x, L.me.z, x, z) < .2, at = (lx, lz, y, w = yaw) => ({ x:it.x+lx*c+lz*s, z:it.z-lx*s+lz*c, yaw:w, top:it.y+y });
  const Q = o.kind === 'bench' ? [-.55, 0, .55].map(x => at(x, .02, .47)) : o.kind === 'planter' ? [[-.6,1],[0,1],[.6,1],[-.6,-1],[0,-1],[.6,-1]].map(([x, k]) => at(x, .30*k, .635, k > 0 ? yaw : yaw+Math.PI)) : o.kind === 'busstop' ? [-.8, 0, .8].map(x => at(x, -.38, .47)) : o.kind === 'stool' ? [at(0, 0, .75)] : /^chair/.test(o.kind) ? [at(0, 0, o.kind === 'chairP' ? .44 : .46)] : []; let b = null, bd = 9; for (const q of Q) { const d = Math.hypot(q.x-a.x, q.z-a.z); if (d < bd && !taken(q.x, q.z)) { bd = d; b = q; } } return b;
}
/** the player sits down (or lies) with another motion than on a chair */
function rest(L, s, clip) { const P = L.g.player; P.sitDown(s); if (clip) P.hero.an.play(clip, { fade:.5 }); return .5; }
/** somebody walks over to a seat */
function sitNpc(L, a, s, t) { const p = a.o; if (p.state === 'sit' || p.brain) return false; p.act(null); p.hold(null); p.arms = null; p.state = 'sit'; p.edge = null; p.group = null; const it = t.o.it; it.occ = (it.occ || 0)+1; p.spot = it; p.x = s.x; p.z = s.z; p.y = s.top-.55; p.yaw = s.yaw; p.act('sit_chair', { fade:.5 }); return 1; }
const inHand = (L, a) => L.held.get(a.o) || null;
/** what happens to a thing somebody was given */
function use(L, t, h) { const p = t.o; if (p === L.g.player) return; if (h.has('edible')) { const c = h.has('drink') ? 'drink' : 'eat'; later(L, .8, () => { if (p.gone || h.held !== t) return; if (p.state === 'walk' || p.state === 'watch' || p.state === 'stand') { p.hold(c, 'upper'); p.armsEnd = p.P.time+8; } later(L, 8, () => { if (h.held === t) L.hands.lose(h); }); }); } else later(L, h.has('gift') ? 40 : 2.4, () => { if (h.held === t) L.hands.lose(h); }); }

/** whoever holds the leash has a word to say */
function owner(L, a, t, kinds, p = .75) { const o = t.o.owner; if (o && !o.gone && o !== a.o && R() < p) later(L, 1.5, () => { if (o.gone || t.o.gone) return; L.stay(o, 4, a); L.say(o, kinds, 0, a); }); }
const SEEN = ['bikes','bin','seat','bus_stop','art','table','pole','electric','metal'];
/** kinds of lines for a closer look, best first */
function seen(L, t) {
  const T = L.tags(t); if (t.k === 'person') { const p = t.o, m = L.g.minds?.of?.(p); return (T.has('angry') || m?.anger > .5 || !m && p.mood > .72 ? 'l_look_angry' : m?.fear > .5 ? 'l_look_afraid' : m?.sad > .5 ? 'l_look_sad' : m?.joy > .6 || !m && p.mood < .15 ? 'l_look_happy' : T.has('phone') ? 'l_look_phone' : 'l_look_person')+' l_look_person'; }
  if (t.k === 'tree') return T.has('palm') ? 'l_look_palm' : T.has('flower') ? 'l_look_flower' : 'l_look_tree'; if (t.k === 'vehicle') return T.has('bike') ? 'l_look_bikes' : 'l_look_vehicle'; if (t.k !== 'prop') return `l_look_${t.k} l_look`; return (T.has('plant') ? 'l_look_flower' : 'l_look_'+(SEEN.find(k => T.has(k)) || 'thing'))+' l_look';
}
export const DO = {
  /** a closer look: what one sees at this moment, by mood, state and kind */
  look(L, a, t) { if (a === L.me) L.say('player', seen(L, t)); else { a.o.lookAt?.(t.x, t.y+(t.k === 'person' ? 1.6 : .8), t.z, 3); L.move(a.o, R() < .5 ? 'idle_look_around' : 'point', { arms:1, s:2 }); } },
  photo(L, a, t) { if (a === L.me && t.k !== 'person' && R() < .6) later(L, .7, () => L.say('player', t.k === 'animal' ? 'l_talkto' : 'l_photo_thing')); }, lean(L, a) { if (a === L.me && R() < .5) later(L, 1, () => L.say('player', 'l_lean')); },
  // ---- people
  give(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; if (h.owner && h.owner === t.o) { e.kind = 'return'; e.k = .6; e.ok = true; h.owner = null; L.like(t.o, a === L.me ? .5 : 0); t.o.helped = (t.o.P?.time || 0)+30; e.taken = !!L.say(t, 'l_return', 0, a); if (a === L.me && h.nis > 60 && R() < .5) later(L, 2.4, () => { L.earn(20); L.say(t, 'l_finder', 0, a); }); } if (!e.ok) return; h.gift = t; L.take(t, h); use(L, t, h); },
  coin(L, a, t, e) { e.what = 'coin'; if (e.ok && a === L.me && !L.pay(5)) return false; },
  pocket(L, a, t, e) {
    const p = t.o, P = p.P, T = L.tags(t), back = Math.cos(p.yaw-a.yaw) > .3, ok = R() < .42+(back ? .26 : -.1)+(T.has('phone') || T.has('chat') || T.has('crowd') ? .16 : 0)-(p.pocketed ? .5 : 0)-(L.g.player.speed > 1.5 && a === L.me ? .15 : 0); p.pocketed = true; if (!ok) { e.ok = p.courage > .4; L.g.emit('crime', { kind:'pocket', x:p.x, z:p.z, p, caught:true }); return; }
    const h = L.thing(R() < .6 ? 'wallet' : 'phone', { owner:p }); e.ok = true; e.taken = true; e.what = h.id; e.k = .35; e.r = 4; L.take(a, h); later(L, 7+R()*9, () => { if (p.gone || !p.alive || p.rag || !h.owner) return; L.stay(p, 5, a); L.move(p, 'idle_look_around', { s:3 }); L.say(p, 'l_pocket_late'); L.event('theft', p.x, p.z, { y:p.y, k:.5, r:14, who:null, to:p, what:h.id, by:e }); });
  },
  hit(L, a, t, e) { return blow(L, a, t, e, 'light'); }, shove(L, a, t, e) { return blow(L, a, t, e, 'shove'); }, trip(L, a, t, e) { return blow(L, a, t, e, 'trip'); },
  help(L, a, t) { const p = t.o; if (!p.P || !p.alive) return false; p.out = 0; p.wound = false; p.hp = Math.max(p.hp, 46); if (p.state === 'down') p.P.rise(p); p.helped = p.P.time+30; p.grudge = null; p.mood = .2; },
  ambulance(L, a, t) { const p = t.o; if (p.medicT) return; p.medicT = L.time; later(L, 26, () => { if (p.gone || !p.alive || p.state !== 'down') return; p.wound = false; p.hp = Math.max(p.hp, 50); p.P.rise(p); }); },
  wake(L, a, t) { const p = t.o; p.asleep = false; L.unmark(t, 'asleep'); p.life?.woken?.(L, a); if (p.pose === 'sleep_side') p.act('sit_chair', { fade:.6 }); },
  mimic(L, a, t) { const p = t.o, c = p.pose || (p.arms ? p.arms : any(['walk_cool', 'talk_excited', 'idle_waiting', 'phone_text'])); L.move(a.o === L.g.player ? 'player' : a.o, c, { s:3 }); },
  follow(L, a, t, e) { e.taken = true; e.none = true; L.tail = { p:t.o, t:0, e }; },
  selfie(L, a, t) { L.photo?.(t); },
  // ---- animals
  pet(L, a, t) { t.o.on?.('pet', a); owner(L, a, t, 'l_owner_pet'); }, feed(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; L.hands.lose(h); t.o.on?.('feed', a); owner(L, a, t, 'l_owner_feed', 1); }, come(L, a, t) { t.o.on?.('come', a); }, play(L, a, t) { t.o.on?.('play', a); owner(L, a, t, 'l_owner_pet'); }, talkto(L, a, t) { t.o.on?.('talk', a); owner(L, a, t, 'l_owner_talk'); }, shoo(L, a, t) { t.o.on?.('shoo', a); owner(L, a, t, 'l_owner_shoo', 1); },
  // ---- vehicles
  knock(L, a, t, e) { if (t.k === 'vehicle') { inside(L, t, 'l_window_down', .7); } else if (t.o.kind === 'wc') inside(L, t, 'l_wc'); else if (t.o.kind === 'shelter') { inside(L, t, 'l_shelter', 1.4); } else if (t.k === 'door') { if (R() < .6) inside(L, t, 'l_door'); } else if (t.k === 'shop') later(L, 1.4, () => L.say(a.o, 'l_shut')); },
  rock(L, a, t) { if (t.k === 'vehicle') { if (R() < .45) later(L, .4, () => alarm(L, t)); return; } const p = L.g.particles, S = t.o.it?.s || 1; p?.emit('leaf', t.x, t.y+2.6*S, t.z, 16, [0, -.4, 0], 1.6, { w:1.2, fall:2 }); if (t.k === 'tree' && R() < .4) L.g.sound.event?.('pigeons', { x:t.x, y:t.y+4, z:t.z }); if (t.k === 'tree' && R() < .16) later(L, .6, () => L.drop(any(['paper', 'cup', 'keys']), t.x+(R()-.5), t.y+3, t.z+(R()-.5), {})); },
  siton(L, a, t) { const c = t.o, m = L.g.look.model(c.type), s = Math.sin(t.yaw), k = Math.cos(t.yaw), z = m.len/2-.45; if (a !== L.me) return false; rest(L, { x:t.x+s*z, z:t.z+k*z, yaw:t.yaw, top:t.y+Math.min(1.02, m.hei*.62) }); if (R() < .3) later(L, 1.2, () => alarm(L, t, 6)); },
  kick(L, a, t, e) {
    if (t.k === 'vehicle') { t.o.dirt = Math.min(1, (t.o.dirt || 0)+.02); if (R() < .6) later(L, .3, () => alarm(L, t)); return; } if (t.k === 'thing') { const h = t; L.hands.drop(h, h.x, h.y+.12, h.z, [Math.sin(a.yaw)*4.5, 2.2, Math.cos(a.yaw)*4.5]); return; }
    if (L.tags(t).has('light') && tip(L, a, t, 2.4)) { e.kind = 'spill'; return; } L.g.damage?.hit?.({ x:t.x, y:a.y+.7, z:t.z, dx:Math.sin(a.yaw), dy:0, dz:Math.cos(a.yaw), nx:-Math.sin(a.yaw), ny:0, nz:-Math.cos(a.yaw), e:55, kind:'blow', by:e.who, thing:null }); if (a === L.me && !L.tags(t).has('bin')) later(L, .5, () => { L.say('player', 'l_ouch'); L.move('player', 'hit_react', { arms:1 }); });
  },
  // ---- street objects and houses
  sit(L, a, t) { const s = seat(L, t, a); if (!s) { L.mark(t, 'taken', 6); if (a === L.me) L.say('player', 'l_full'); return false; } return a === L.me ? rest(L, s) : sitNpc(L, a, s, t); },
  lie(L, a, t) { const it = t.o.it; rest(L, { x:it.x, z:it.z, yaw:t.yaw, top:it.y+1.02 }, 'sleep_side'); later(L, 2, () => L.say('player', 'l_lie')); },
  ground(L, a) { rest(L, { x:a.x, z:a.z, yaw:a.yaw, top:a.y+.55 }, 'sit_ground'); }, liedown(L, a) { rest(L, { x:a.x, z:a.z, yaw:a.yaw, top:a.y+.55 }, 'lie_road'); later(L, 2.4, () => L.say('player', 'l_lie')); },
  topple(L, a, t) { return tip(L, a, t) ? undefined : false; },
  tidy(L, a, t) { if (t.k === 'thing') { L.hands.lose(t); return; } if (L.tags(t).has('fallen')) return restore(L, t) ? undefined : false; L.unmark(t, 'mess'); L.g.damage?.clean?.(t.x, t.z, 2); },
  clean(L, a, t) { for (const k of ['painted', 'wet', 'dirty']) L.unmark(t, k); if (t.k === 'vehicle') { t.o.dirt = 0; L.g.cars.redo = true; t.due = -1; } },
  rummage(L, a, t) { if (t.emptied > L.time) { L.say(a.o, 'l_rummage_none'); return; } t.emptied = L.time+240; let r = R(), n = 0; for (const [w, id] of LOOT) if ((r -= w) < 0) { if (id) L.take(a, id); n = id; break; } L.say(a.o, n ? 'l_rummage_yes' : 'l_rummage_none'); },
  bin(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; L.hands.lose(h); }, drink(L, a) { if (a === L.me) L.g.player.health = Math.min(100, L.g.player.health+4); },
  read(L, a, t) { const own = L.g.lying?.text(t.o.kind, t.o.it, hash(Math.round(t.x*7), Math.round(t.z*7))); if (own) { if (a === L.me) card(L, own); return; } const k = t.o.kind || t.id, T = READ[k] || READ[t.k] || READ.board; if (a === L.me) card(L, T[(t.page = ((t.page ?? Math.floor(hash(Math.round(t.x*7), Math.round(t.z*7))*T.length))+1)%T.length)]); },
  tear(L, a, t) { L.take(a, 'paper'); if (a === L.me) card(L, any(READ.strip)); },
  ring(L, a, t, e) { const D = INTERCOM[Math.floor(R()*INTERCOM.length)], n = t.did?.get('ring') || 1; if (R() < .2 && n < 3) { later(L, 2, () => a === L.me && L.say('player', 'l_nobody')); return 2.4; } if (a !== L.me) return 2; const q = voice(t, n); t.voice = null; e.taken = true; L.talk(D.map(([w, he, en], i) => [w ? 'me' : q, he, en, { wait:i ? .3 : .1 }])); return 2.6; },
  names(L, a, t) { if (a === L.me) card(L, any(READ.names)); },
  listen(L, a, t) { const T = L.g.scape?.talk.L.talks.filter(q => /home|window/.test(q.where || '') && !q.era) || [], q = T.length && t.k !== 'tree' && R() < .7 ? any(T) : null; if (a !== L.me) return; if (!q) { L.say('player', t.k === 'tree' ? 'l_listen_tree' : 'l_listen'); return; } const A = [voice(t, 1)]; t.voice = null; A.push(voice(t, 2)); t.voice = null; if (A[0].sex === A[1].sex) A[1].sex = A[0].sex === 'm' ? 'f' : 'm'; L.talk(q.lines.slice(0, 5).map(l => [A[l[0]%2], l[1], l[2], {}])); return 5; },
  /** something small from the front of a shop: the player chooses, everybody else just takes something */
  buy(L, a, t, e) {
    const G = GOODS[t.o.u.kind].split(' '), got = id => { e.what = id; L.take(a, id); L.sound('coins', t); const q = voice(t, 4); q.y = t.y; later(L, .8, () => L.say(q, 'l_sold', 0, a)); const h = inHand(L, a); if (h) use(L, a, h); }; if (a !== L.me) { got(any(G)); return; }
    const F = L.g.fame?.deal(t.o.u); if (F) { const q = voice(t, 4); q.y = t.y; L.g.fame.why(q, 'deal_'+F); if (F === 'no') { e.none = true; return; } if (F === 'gift') { got(any(G)); return; } } /* what the shop remembers of him: life/fame.js */
    e.none = true; L.ask([t.o.u.he, t.o.u.en || t.o.u.he], [...G.map(id => ({ he:`${ITEMS[id].he}, ${ITEMS[id].nis} ₪`, en:`${ITEMS[id].en}, ₪${ITEMS[id].nis}`, run:() => { if (!L.pay(ITEMS[id].nis)) return; got(id); e.none = false; L.g.emit('event', e); } })), { he:'לא, תודה', en:'No, thank you', run:() => {} }], { s:9 });
  },
  steal(L, a, t, e) { const id = any(GOODS[t.o.u.kind].split(' ')), seen = R() < .55+(a === L.me && L.g.player.speed > 1.5 ? .2 : 0); e.what = id; L.take(a, L.thing(id, { from:t })); if (!seen) { e.k = .12; e.r = 3; e.ok = true; return; } e.caught = true; const q = voice(t, 4); q.y = t.y; later(L, .7, () => L.say(q, 'l_shop_thief', 0, a)); L.g.emit('crime', { kind:'theft', x:t.x, z:t.z, caught:true }); },
  price(L, a, t) { const q = voice(t, 4); q.y = t.y; L.g.after(1.6, () => L.say(q, 'l_keeper', 0, a)); },
  climb(L, a, t) { if (a !== L.me) return; if (R() < .4) { const P = L.g.player; P.fall([-Math.sin(a.yaw)*1.2, .6, -Math.cos(a.yaw)*1.2], 1); later(L, 2.2, () => L.say('player', 'l_climb_no')); } else later(L, .3, () => L.say('player', 'l_climb')); },
  pick(L, a, t, e) { if (L.tags(t).has('fruit')) { L.take(a, 'orange'); e.what = 'orange'; } else { L.take(a, L.thing('flower', { tint:t.k === 'tree' ? t.name[1] === 'Bougainvillea' ? [.86,.16,.52] : [.92,.34,.44] : any([[.95,.75,.2], [.9,.3,.4], [.95,.95,.92], [.62,.35,.75]]) })); e.what = 'flower'; } L.mark(t, 'picked', 500); },
  cash(L, a) { if (a === L.me) later(L, .3, () => card(L, [READ.atm[0].replace('{n}', Math.round(L.g.player.money || 0)), READ.atm[1].replace('{n}', Math.round(L.g.player.money || 0))])); },
  throwat(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; const d = Math.hypot(t.x-a.x, t.z-a.z), s = .25+d*.06, y = a.y+1.5, ty = t.y+(t.k === 'person' ? 1.2 : 1.1); L.hands.drop(h, a.x, y, a.z, [(t.x-a.x)/s, (ty-y)/s+4.9*s, (t.z-a.z)/s]); later(L, s, () => { if (h.v) { h.v[0] *= -.15; h.v[2] *= -.15; h.v[1] = .4; } if (t.k === 'person') { if (t.o.react) t.o.react(); t.o.gesture?.('hit_react', { mask:'upper' }); } else L.g.damage?.hit?.({ x:t.x, y:ty, z:t.z, dx:(t.x-a.x)/d, dy:0, dz:(t.z-a.z)/d, nx:-(t.x-a.x)/d, ny:0, nz:-(t.z-a.z)/d, e:h.has('glass') ? 60 : 18, kind:'throw', by:e.who, thing:h.id }); if (t.k === 'vehicle' && R() < .5) alarm(L, t); }); },
  // ---- things and oneself
  pickup(L, a, t, e) { e.what = t.id; if (t.v) return false; if (t.has('money')) { L.hands.lose(t); if (a === L.me) L.earn(t.nis); return; } const o = t.owner, near = o && !o.gone && o.alive && o !== a.o && dist2(o.x, o.z, t.x, t.z) < 36; L.take(a, t); if (near) { e.to = o; L.stay(o, 3, a); } if (a === L.me && o && !o.gone) later(L, .6, () => L.say('player', near ? 'l_found_near' : 'l_found')); },
  consume(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; const c = h.has('drink') ? 'drink' : 'eat'; if (a === L.me) { L.g.player.hero.an.layer('food', c, { mask:'arms', fade:.25 }); later(L, 3.4, () => { L.g.player.hero.an.layer('food', null); if (h.held !== a) return; if (h.has('drink')) L.g.eat?.drink?.(h.id === 'beer' ? .3 : 0); L.g.player.health = Math.min(100, L.g.player.health+(h.has('food') ? 18 : 6)); const left = h.id === 'beer' ? 'bottle' : /coffee/.test(h.id) ? 'cup' : null; L.hands.lose(h); if (left) L.take(a, left); }); } else use(L, a, h); },
  drop(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; if (!h.has('mess')) e.k = .05; L.hands.drop(h, a.x+Math.sin(a.yaw)*.45, a.y, a.z+Math.cos(a.yaw)*.45); if (h.owner && h.owner.P) h.keep = true; },
  toss(L, a, t, e) { const h = inHand(L, a); if (!h) return false; e.what = h.id; L.hands.drop(h, a.x+Math.sin(a.yaw)*.4, a.y+1.5, a.z+Math.cos(a.yaw)*.4, [Math.sin(a.yaw)*6.5, 3, Math.cos(a.yaw)*6.5], q => { if (q.has('glass')) { L.g.sound.event?.('break.bottle', q); L.hands.lose(q); L.event('broken', q.x, q.z, { y:q.y, k:.4, r:14, who:e.who, what:q.id, by:e }); } else L.g.sound.event?.('impact.plastic', { x:q.x, y:q.y, z:q.z, k:.3 }); }); },
  whistle(L, a) { for (const q of L.animals) if (dist2(q.x, q.z, a.x, a.z) < 400) q.on?.('come', a); },
  shout(L, a, t, e) { if (a !== L.me) { L.say(a.o, any(SHOUTS)); return; } e.none = true; const S = [...SHOUTS].sort(() => R()-.5).slice(0, 5); L.ask(null, S.map(q => ({ he:q[0], en:q[1], run:() => cry(L, a, q, e) })), { s:7 }); },
  dancealone(L, a, t, e) { crowd(L, a, e, 6.5); }, sing(L, a, t, e) { crowd(L, a, e, 5); },
  pointup(L, a, t, e) { e.seen = true; let n = 0; for (const p of L.g.people.near) if (n < 9 && dist2(p.x, p.z, a.x, a.z) < 200 && R() < .5+p.curious*.5 && !p.rag && p.alive) { n++; later(L, .3+R()*1.8, () => { if (p.gone || p.rag) return; L.stay(p, 4+R()*3, a); p.lookAt(p.x+Math.sin(a.yaw)*4, p.y+9, p.z+Math.cos(a.yaw)*4, 5); if (R() < .3) L.say(p, 'l_see_point'); }); } if (n > 4) later(L, 7, () => L.say('player', 'l_pointed')); },
  selfie1(L) { L.g.missions?.panel?.flash?.(); },
};
/** the real blow of the fighting system; the event tells the people around what it was */
function blow(L, a, t, e, k) { const C = L.g.combat, A = C.of(a === L.me ? 'player' : a.o), B = C.of(t.o === L.g.player ? 'player' : t.o); if (a === L.me) { L.g.player.hero.an.loco(.1); C.begin({ k:k === 'trip' ? 'kick' : k, F:B }, 0, a.yaw); } else { A.tense = Math.max(A.tense, 1.2); A.go(k === 'light' ? any(['jab_l', 'cross_r', 'hook_r']) : k === 'trip' ? 'kick_low' : 'shove', B, {}); } return .7; }
/** those who watch somebody dance or sing: a few stop, some clap, now and then there is a coin */
function crowd(L, a, e, s) { const N = L.g.people.near.filter(p => dist2(p.x, p.z, a.x, a.z) < 90 && p.alive && !p.rag && /walk|watch|stand/.test(p.state) && p.curious > .35).slice(0, 4); for (const p of N) later(L, .6+R()*2, () => { if (p.gone || p.rag) return; L.stay(p, s, a); later(L, s-1.4, () => { if (p.gone || p.rag) return; if (p.mood < .6) L.move(p, 'clap_1', { arms:1 }); }); }); if (a === L.me && N.length > 1 && R() < .5) later(L, s+.6, () => { const p = N[0]; if (p.gone || p.rag) return; L.meet(a, L.target(p), 1.1); L.move(p, 'give', { s:1.6 }); L.say(p, 'l_busk'); later(L, .8, () => { L.earn(5); L.event('gift', p.x, p.z, { y:p.y, k:.35, r:7, who:p, to:'player', what:'coin', by:e }); }); }); }
/** the shout of the player and what comes back */
function cry(L, a, q, e) {
  L.say('player', q); L.move('player', 'shout', { arms:1 }); const P = L.g.people, N = P.near.filter(p => p.alive && !p.rag && dist2(p.x, p.z, a.x, a.z) < 32*32).sort((x, y) => x.d2-y.d2), k = q[2]; e.what = k; e.kind = 'shout'; const come = (p, s) => later(L, .4+R(), () => { if (!p.gone && !p.rag) L.stay(p, s, a); });
  if (k === 'name_f' || k === 'name_m') { const M = N.filter(p => p.sex === (k === 'name_f' ? 'f' : 'm')).slice(0, 5).filter(() => R() < .55); M.forEach((p, i) => { come(p, 4); if (i < 2) later(L, 1.3+i*1.4, () => L.say(p, i ? 'l_name_two' : 'l_name_one', 0, a)); }); if (!M.length) later(L, 2, () => L.say('player', 'l_nobody')); }
  else if (k === 'free') { N.slice(0, 8).forEach((p, i) => { if (/walk|watch|stand/.test(p.state)) { come(p, 7); if (i < 5) later(L, .8, () => { if (!p.gone && !p.rag && !p.brain && p.state === 'watch') L.lead(p, a, 1.6+i*.35); }); } }); if (N[0]) later(L, 2.2, () => L.say(N[0], 'l_free', 0, a)); }
  else if (k === 'police') { e.k = .7; N.slice(0, 10).forEach(p => { if (R() < .25 && p.state === 'walk') P.flee(p, a, 6); else come(p, 3); }); if (N[0]) later(L, 1.2, () => L.say(N[0], 'l_police_where', 0, a)); }
  else { const w = { ask:'l_ask_all', quiet:'l_quiet_yes', sport:'l_goal', love:'l_love_city' }[k]; N.slice(0, 5).forEach((p, i) => { come(p, 3.5); if (i < (k === 'quiet' ? 1 : 2)) later(L, 1.4+i*1.5, () => L.say(p, w, 0, a)); }); }
  e.none = false; L.g.emit('event', e);
}
