// Where guns come from, second part: a robbery in a quiet street at night, against the player or somebody else, and the small case a guard forgets on a bench. Words and numbers are in data/deal.js. Nobody is paid for hurting anybody: what is left is the gun on the ground, the own money and a thank you.
import { THREE } from '../render/shared.js';
import { clamp, damp, dampAngle } from '../core/util.js';
import { goTo } from './brains.js';
import { HARD } from './aim.js';
import { tr } from './status.js';
import { HOLDUP as H, CASE as B0 } from '../../data/deal.js';
const R = Math.random, any = L => L[R()*L.length|0], QT = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), two = o => [o.he, o.en], dist = (a, b) => Math.hypot(a.x-b.x, a.z-b.z);
export class Holdup {
  constructor(C) { this.C = C; this.g = C.g; this.t = 0; this.A = null; this.B = null; this.last = null; C.g.on('harm', e => this.hurt(e)); }
  get due() { return this.C.deals.save.holdup ||= { at:0, box:0 }; }
  /** somebody of the street who may play a part */
  free(p) { return p.alive && p.state === 'walk' && !(p.own || p.brain || p.home || p.mission || p.duty || p.squad || p.foe || p.rag || p.co || p.group || p.dog || p.life || p.gone || p.load) && p.crowd === undefined && p.age !== 2 && !/police|medical|construction|delivery/.test(p.av.id); }
  seize(p, f, life) { p.own = 'scene'; p.keep = true; p.act(null); p.hold(null); p.state = 'stand'; p.brain = f; p.life = life ? { name:life, tags:'scene', acts:[] } : null; }
  release(p, run) { if (!p || p.gone) return; p.brain = p.own = p.life = null; p.keep = p.fixed = false; if (p.f?.gs) this.C.guns.lower(p.f); if (!p.alive || p.rag || p.foe) return; p.act(null); if (run) { const P = this.g.player.pos; this.g.people.flee(p, { x:P.x, z:P.z }, 22); } else { p.state = 'walk'; p.edge = null; this.g.people.attach(p); } }
  say(p, k, L = H.say) { if (p && !p.gone && p.alive && !p.rag) this.C.tell(p, tr(any(L[k])), true); }
  cash(o, n) { return { he:o.he.replace('{n}', n), en:o.en.replace('{n}', n) }; }
  police(r) { const g = this.g, P = g.player; return g.people.near.some(p => (p.duty || p.squad) && p.alive && dist(p, P) < r); }
  update(dt) {
    if (dt <= 0) return; if (this.A) this.watch(this.A, dt); if (this.B) this.box(this.B, dt); if ((this.t -= dt) > 0) return; this.t = 1; const g = this.g, D = this.C.deals, d = D.save, P = g.player; if (!d || !g.started || g.state !== 'play' || P.car || !P.alive || P.hero.rag || P.sit || g.inside?.at || !D.calm) return;
    const T = d.stats.time, q = this.due; if (!this.A && D.open(H) && T > Math.max(H.after, q.at) && R() < .04) this.rob(); if (!this.B && D.open(B0) && T > Math.max(B0.after, q.box) && R() < .05) this.forget();
  }
  // ------------------------------------------------------------------ the robbery
  /** kind: 'me' the player, 'other' a passer-by, nothing = what fits. False when nobody is there for it */
  rob(kind) {
    const g = this.g, P = g.player, near = g.people.near, L = near.filter(p => this.free(p)).map(p => [p, dist(p, P)]).filter(q => q[1] > 10 && q[1] < 34).sort((a, b) => a[1]-b[1]); if (!L.length || this.police(60) || near.filter(p => p.alive && !p.home && dist(p, P) < 16).length > 7) return false; /* those in shops and flats do not see it */
    const pay = P.money >= H.min*2; let p = L.find(q => q[0].sex === 'm')?.[0] || L[0][0], v = kind === 'me' ? null : L.find(q => q[0] !== p && dist(q[0], p) < 16)?.[0] || null; if (kind === 'other' && !v) return false; if (!kind && v && pay && R() < .5) v = null; if (!v && !pay) return false;
    const G = any(H.guns), A = this.A = { p, v, k:'come', t:0, T:0, w:this.C.arms.thing(G[0], { mag:G[1]+(R()*(G[2]-G[1]+1)|0), am:0 }), nerve:.35+R()*.5+p.courage*.2, aim:0, near:0, d0:9 }; this.due.at = this.C.deals.save.stats.time+H.every[0]+R()*(H.every[1]-H.every[0]); p.began = true; this.seize(p, (_, dt) => this.rogue(A, dt)); if (v) this.seize(v, (_, dt) => this.prey(A, dt)); return true;
  }
  get sum() { const m = this.g.player.money || 0; return Math.min(m, clamp(Math.round(m*H.share/10)*10, H.min, H.max)); }
  /** everything about him that has to hold in every frame, also when he lies on the ground */
  watch(A, dt) { const p = A.p; A.T += dt; if (p.gone || !p.alive || p.rag || A.T > 75) { if (p.rag || !p.alive) this.beaten(A); else this.end(A); } }
  end(A, run) { if (this.A !== A) return; this.A = null; const g = this.g, R0 = g.life?.reach_; if (R0?.q?.o.at === A.p) R0.answer(-1); this.last = { p:A.p, n:A.n || 0, w:A.gun ? null : A.w, till:g.time+45, v:A.v }; if (!A.p.gone) { if (this.C.of(A.p).item === A.w) this.C.arms.hold(A.p, null); this.release(A.p, run); } if (A.v) { this.release(A.v, run && !A.saved); } }
  rogue(A, dt) {
    const g = this.g, C = this.C, P = g.player, p = A.p, f = C.of(p), me = !A.v || A.med, X = me ? P.pos : A.v, D = Math.hypot(X.x-p.x, X.z-p.z), DP = dist(p, P.pos); A.t += dt; const turn = () => { p.v = damp(p.v, 0, 12, dt); p.yaw = dampAngle(p.yaw, Math.atan2(X.x-p.x, X.z-p.z), 9, dt); }, point = () => { turn(); const y = (me ? P.pos.y : p.y ?? 0)+1.18; return C.guns.level(f, A.w, X.x, y, X.z, dt); };
    if (A.k !== 'come' && A.k !== 'gone' && !A.gun) { const G = C.guns; if (G.on && G.T?.V?.o === p && DP < 25 && C.arms.cur?.D.look !== 'toy') { if ((A.aim += dt) > .3+(1-A.nerve)*.5) { A.nerve < .78 ? this.drop(A) : this.legs(A); return; } } else A.aim = Math.max(0, A.aim-dt); }
    switch (A.k) {
      case 'come': { if (A.t > 18 || me && (P.car || !P.alive)) { this.end(A); return; } const there = goTo(C, p, X.x, X.z, A.t > 4 ? 2.2 : 1.6, dt, A.v ? 1.9 : 2.6); if (!A.hi && D < 6.5 && !A.v) { A.hi = 1; this.say(p, 'come'); } if (there) { A.k = 'pull'; A.t = 0; } return; }
      case 'pull': turn(); if (!A.out && A.t > .25) { A.out = 1; f.an.layer('hand', 'draw', { mask:'armR', once:true, fade:.08, restart:true, rate:1.25 }); C.arms.hold(p, A.w); p.life = { name:H.name, tags:'scene', acts:[] }; this.say(p, A.v ? 'him' : 'pull'); g.people.stim('gun', p.x, p.z, 11, p); } if (A.t > .8) { A.k = 'wait'; A.t = 0; A.d0 = D; if (!A.v) this.demand(A); } return;
      case 'wait': {
        if (!point()) return; if (A.v && !A.med) { if (DP < 5.5) { A.med = 1; A.t = 0; A.d0 = DP; g.life.ask(two(H.meddle), [{ ...H.stop, run:() => this.answer(A, 'stop') }, { ...H.back, run:() => this.answer(A, 'back') }], { s:8, at:p, no:() => this.answer(A, 'none') }); } else if (A.t > 8) this.takes(A, 0); return; }
        const swing = P.f?.mv && P.f.foe === f, close = D < 1.75 && (D < A.d0-.5 || swing); if (close) { if ((A.near += dt) > (.42+(1-A.nerve)*.6)*(C.lv.slow || 1)) this.legs(A); } else A.near = Math.max(0, A.near-dt*.5); if (D > 9) { if (A.v) { A.med = 0; A.t = 3; } else if (R() < .25) this.air(A); else { this.say(p, 'go'); this.end(A); } } return;
      }
      case 'take': if (D > 5) { this.demand(A, true); A.k = 'wait'; return; } if (goTo(C, p, X.x, X.z, 1.7, dt, 1.15) || A.t > 2.6) { if (!A.v) { g.life.earn(-A.n); g.hud.toast(tr(H.gone, { n:A.n }), 3600); } p.gesture('take_hand', { w:.8 }); this.say(p, 'took'); this.end(A, true); } return;
      case 'air': if (C.guns.level(f, A.w, p.x+Math.sin(p.yaw)*2, (p.y ?? 0)+6, p.z+Math.cos(p.yaw)*2, dt) && A.t > .35) { C.guns.shoot(f, A.w, { x:p.x+Math.sin(p.yaw)*3, y:(p.y ?? 0)+9, z:p.z+Math.cos(p.yaw)*3 }); this.end(A, true); } return;
      case 'legs': { turn(); const a = p.yaw, y = P.pos.y+.42, ok = C.guns.level(f, A.w, X.x+Math.cos(a)*.1, y, X.z-Math.sin(a)*.1, dt); if (ok && A.t > .22) { if (g.phys.cast(p.x, (p.y ?? 0)+1.2, p.z, (X.x-p.x)/D, 0, (X.z-p.z)/D, D-.3, HARD) >= D-.35) C.guns.shoot(f, A.w, { x:X.x+Math.cos(a)*.1, y, z:X.z-Math.sin(a)*.1 }); this.end(A, true); } return; }
      case 'up': p.v = 0; turn(); if (A.t > 1.5) this.end(A, true); return;
    }
  }
  /** what he wants, as a question; the keys to walk, to hit and to draw stay with the player */
  demand(A, again) { const n = this.sum, B = [{ ...this.cash(H.give, n), run:() => this.takes(A, n) }]; if (!A.talked) B.push({ ...H.talk, run:() => this.talk(A) }); B.push({ ...H.no, run:() => this.refuse(A) }); this.g.life.ask(two(again ? H.again : H.ask), B, { s:again ? 7 : 11, at:A.p, no:() => this.refuse(A) }); }
  takes(A, n) { if (this.A !== A || A.k === 'legs') return; A.n = n; A.k = 'take'; A.t = 0; if (!A.v) this.C.me.act?.('give', { rate:.9 }); else A.v.gesture?.('give', { w:.95 }); }
  talk(A) { if (this.A !== A) return; A.talked = 1; const r = R()+(A.nerve-.6)*.4; if (r < .45) { this.say(A.p, 'soft'); this.end(A); } else if (r < .75) { this.say(A.p, 'half'); this.takes(A, Math.round(this.sum/20)*10); } else { this.say(A.p, 'hard'); this.g.after(1.6, () => { if (this.A === A && A.k === 'wait') this.demand(A, true); }); } }
  refuse(A) { if (this.A !== A || A.k !== 'wait') return; if (!A.again && R() < .5) { A.again = 1; this.demand(A, true); return; } if (R() < .35+A.nerve*.3) this.air(A); else { this.say(A.p, 'go'); this.end(A); } }
  answer(A, k) { if (this.A !== A || A.k !== 'wait') return; if (k === 'stop' && R() < .72-A.nerve*.35) { this.say(A.p, 'go'); A.saved = 1; this.thanks(A.v); this.end(A, true); } else if (k === 'back') { A.v && (A.t = 2); A.quiet = 1; } else this.air(A); }
  air(A) { A.k = 'air'; A.t = 0; this.g.heat.deed('shot', 15, A.p.x, A.p.z, null, A.p); }
  legs(A) { A.k = 'legs'; A.t = 0; this.g.heat.deed('shot', 15, A.p.x, A.p.z, null, A.p); }
  drop(A) { const p = A.p; A.gun = 1; this.C.guns.lower(this.C.of(p)); this.C.arms.empty(p, true); this.say(p, 'drop'); p.act('hands_up', { fade:.15 }); A.k = 'up'; A.t = 0; this.g.hud.toast(tr(H.gun), 4500); if (A.v) { A.saved = 1; this.thanks(A.v); } }
  /** he got a blow, was thrown or run over: the gun flies out of his hand */
  beaten(A) { const p = A.p, C = this.C; if (!A.gun) { A.gun = 1; if (C.of(p).item === A.w) C.arms.empty(p, true); else if (!A.out) C.arms.fling(p, A.w, 1); this.g.hud.toast(tr(H.gun), 4500); } C.guns.lower(C.of(p)); this.say(p, 'lost'); if (A.v) { A.saved = 1; this.thanks(A.v); } this.end(A); }
  thanks(v) { const g = this.g; if (!v || v.gone || !v.alive) return; g.after(1.4, () => { if (v.gone || !v.alive || v.rag) return; this.C.tell(v, tr(any(H.say.thanks)), true); v.gesture('point', { w:.6 }); g.emit('event', { kind:'help', x:v.x, z:v.z, k:.5, r:14, who:'player', to:v, tags:['brave'] }); }); }
  /** the passer-by: hands up, gives the bag, calls when it is over */
  prey(A, dt) { const v = A.v, p = A.p; v.v = damp(v.v, 0, 9, dt); if (dist(v, p) < 7) v.yaw = dampAngle(v.yaw, Math.atan2(p.x-v.x, p.z-v.z), 7, dt); if (A.out && !A.scared) { A.scared = 1; v.act('hands_up', { fade:.2 }); this.g.after(1.2, () => { if (this.A === A) this.say(v, 'victim'); }); } }
  hurt(e) {
    const g = this.g, A = this.A, L = this.last; if (A && e.p === A.p) { this.beaten(A); return; } if (A?.v && e.p === A.v) { this.end(A, true); return; }
    if (L && e.p === L.p && g.time < L.till && e.by === 'player') { this.last = null; if (L.n) { g.life.earn(L.n); g.hud.toast(tr(H.cash, { n:L.n }), 3600); } if (L.w && !e.p.gone) { this.C.arms.fling(e.p, L.w, 1); g.after(.6, () => g.hud.toast(tr(H.gun), 4500)); } }
  }
  // ------------------------------------------------------------------ the case on the bench
  forget() {
    const g = this.g, P = g.player, near = g.people.near, L = g.props.all('bench').map(b => [b, dist(b, P.pos)]).filter(q => q[1] > 15 && q[1] < 40 && Math.abs((q[0].y ?? P.pos.y)-P.pos.y) < 4 && !near.some(p => dist(p, q[0]) < 1.6)).sort((a, b) => a[1]-b[1]); if (!L.length) return false; const b = L[0][0], yaw = b.yaw ?? b.r ?? 0, s = Math.sin(yaw), c = Math.cos(yaw), y = g.phys.floor(b.x+s*.75, b.z+c*.75, (b.y ?? g.city.T(b.x, b.z))+1.2, 3) ?? g.city.T(b.x, b.z), p = this.C.deals.person('male_adult_17', { x:b.x+s*.04, y, z:b.z+c*.04 }, yaw, { courage:.7 }); if (!p) return false;
    p.k.tint = B0.tint; p.wear.push(['cap', 'head']); p.state = 'sit'; p.fixed = true; p.life = { name:B0.name, tags:'guard', acts:[] }; p.brain = () => {}; p.act('sit_phone'); this.B = { p, b, y, k:'sit', t:0, x:b.x+c*.52, z:b.z-s*.52, h:y+.47, yaw }; this.due.box = this.C.deals.save.stats.time+B0.every; return true;
  }
  shut(B) { this.B = null; B.spot?.end(); const p = B.p; if (!p.gone && p.own === 'scene') this.release(p); }
  /** the guard gets up and goes, the player calls after him or takes the case, and the guard comes back for it */
  box(B, dt) {
    const g = this.g, C = this.C, P = g.player, p = B.p, D = Math.hypot(B.x-P.pos.x, B.z-P.pos.z), w = C.arms.cur, mine = w === B.w && !!B.w; B.t += dt; if (p.gone || !p.alive || D > 130 || p.foe && B.k !== 'sit') { this.shut(B); return; } if (B.here) { const I = g.things.item('gun_case'); if (I) { QT.setFromAxisAngle(UP, B.yaw+.25); g.things.put('gun_case', B.x, B.h-I.box[1], B.z, QT); } }
    const walk = (x, z, v, near) => { let there = false; p.fixed = false; if (p.state !== 'stand') p.state = 'stand'; if (B.run !== v) { B.run = v; p.act(null, { fade:.2 }); } B.go = [x, z, v, near]; return Math.hypot(x-p.x, z-p.z) < near+.25; };
    if (!B.brain) { B.brain = 1; p.brain = (_, dt) => { if (B.go) goTo(C, p, B.go[0], B.go[1], B.go[2], dt, B.go[3]); else p.v = 0; }; }
    switch (B.k) {
      case 'sit': if (D < 12 || B.t > 45) { this.say(p, 'phone', B0.say); p.hold('phone_talk', 'upper'); p.act('stand_up', { once:true, next:'loco', fade:.2 }); B.k = 'rise'; B.t = 0; } return;
      case 'rise': if (B.t < 1.5) return; p.fixed = false; p.state = 'stand'; B.here = true; B.spot = g.life.spot({ x:B.x, y:B.h-.4, z:B.z, r:1.35, pull:1.7, tags:'case', name:two(B0.thing), acts:() => B.here ? [{ id:'case_call', he:B0.call.he, en:B0.call.en, best:97, kind:'help', k:.3, run:() => { this.call(B); return 1; } }, { id:'case_take', he:B0.take.he, en:B0.take.en, best:60, kind:'steal', k:.2, run:() => { this.grab(B); return .8; } }] : [] }); { const a = Math.atan2(p.x-P.pos.x, p.z-P.pos.z); B.far = [p.x+Math.sin(a)*70, p.z+Math.cos(a)*70]; } B.k = 'off'; B.t = 0; return;
      case 'off': walk(B.far[0], B.far[1], 1.5, 2); if (B.t > 6) p.hold(null); if (B.t > 32) { B.k = 'back'; B.t = 0; } return;
      case 'called': if (walk(B.x+Math.sin(B.yaw)*.8, B.z+Math.cos(B.yaw)*.8, 2.4, .7) || B.t > 25) { B.here = false; p.act('pickup', { once:true, next:'loco' }); this.gift(B); } return;
      case 'back': if (walk(B.x+Math.sin(B.yaw)*.8, B.z+Math.cos(B.yaw)*.8, B.here ? 1.6 : 2.3, .7)) { if (B.here) { B.here = false; p.act('pickup', { once:true, next:'loco' }); B.k = 'end'; B.t = 0; return; } this.say(p, 'where', B0.say); p.act('idle_look_around', { once:true, next:'loco' }); B.k = 'look'; B.t = 0; } return;
      case 'look': p.v = 0; if (mine && this.sees(p) || B.took && B.t > 1.5 && this.sees(p)) { this.say(p, 'mine', B0.say); p.gesture('point', { w:.95 }); g.heat.deed('theft', 14, P.pos.x, P.pos.z, p); if (!g.heat.level) g.heat.add(10, 'theft', P.pos.x, P.pos.z); B.k = 'end'; B.t = -4; return; } if (B.t > 5) { this.say(p, 'report', B0.say); p.hold('phone_talk', 'upper'); if (B.seen) g.after(5, () => g.heat.add(8, 'theft', B.x, B.z)); B.k = 'end'; B.t = -5; } return;
      case 'end': B.go = null; if (B.t > 2) this.shut(B); return;
    }
  }
  sees(p) { const P = this.g.player.pos, d = dist(p, P); return d < 28 && this.g.phys.cast(p.x, (p.y ?? 0)+1.5, p.z, (P.x-p.x)/(d || 1), 0, (P.z-p.z)/(d || 1), d-.3, HARD) >= d-.35; }
  call(B) { const p = B.p; B.k = 'called'; B.t = 0; this.C.me.act?.('hail', { rate:1.2 }); p.hold(null); }
  gift(B) { const g = this.g, C = this.C; B.k = 'end'; B.t = -3.2; B.p.lookAt(g.player.pos.x, g.player.pos.y+1.5, g.player.pos.z, 4); g.after(.7, () => { this.say(B.p, 'thanks', B0.say); B.p.gesture('give', { w:.9 }); g.emit('event', { kind:'returnit', x:B.p.x, z:B.p.z, k:.4, r:9, who:'player', to:B.p, tags:['honest'] }); }); g.after(1.8, () => { const w = C.arms.bag.special.find(q => q.n === 'pepper_spray'); if (w) w.am = Math.min(w.D.max, w.am+60); else C.arms.give(C.arms.thing('pepper_spray', { mag:60, am:0 }), true); C.play('ui.pickup', null, .6); C.status.arm(); }); }
  /** the player takes it: a small heavy thing in the hand, and a decision */
  grab(B) {
    const g = this.g, C = this.C; if (!B.here) return; B.here = false; B.took = true; B.seen = g.people.near.some(p => p !== B.p && p.alive && !p.rag && dist(p, B) < 18); g.emit('event', { kind:'steal', x:B.x, z:B.z, k:.3, r:12, who:'player', to:B.p, what:'gun_case', tags:['secret'] }); B.w = C.arms.thing('gun_case'); C.arms.give(B.w); C.play('ui.pickup', null, .6); if (B.k === 'off') B.t = Math.max(B.t, 32-22);
    g.after(2.2, () => { if (C.arms.cur !== B.w) return; g.life.ask(two(B0.ask), [{ ...B0.open, run:() => this.pry(B) }, { ...B0.bring, run:() => { if (this.B === B && !B.p.gone) { B.k = 'called'; B.t = 0; this.C.me.act?.('hail', { rate:1.2 }); B.w.q = 0; C.arms.forget(B.w); B.here = true; B.x = g.player.pos.x; B.z = g.player.pos.z; B.h = g.player.pos.y+.02; } } }, { ...B0.leave, run:() => { if (C.arms.cur === B.w) C.arms.drop(); } }], { s:14 }); });
  }
  pry(B) { const g = this.g, C = this.C; if (C.arms.cur !== B.w) return; C.me.act?.('search_pockets', { rate:1 }); C.play('impact.metal', C.me, .4); g.after(1.4, () => { if (C.arms.cur !== B.w || !g.player.alive) return; C.arms.drop(); C.arms.give(C.arms.thing('pistol', { mag:B0.rounds, am:0 }), true); C.play('ui.pickup', null, .7); g.hud.toast(tr(B0.got, { k:B0.rounds }), 5500); this.C.deals.keep(); }); }
}
