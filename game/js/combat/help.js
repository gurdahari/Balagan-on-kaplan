// Help on the street. Somebody who is hurt sits up, limps to the kerb or has to stay where he lies; whoever belongs to him kneels beside him, strangers with courage come too,
// one calls 101, one waves the ambulance in, and when it is over they say goodbye. Used after falls, blows and accidents alike.
import { clamp, damp, dampAngle, dist2, hash, wrap } from '../core/util.js';
import { goTo } from './brains.js';
const R = Math.random, any = L => L[R()*L.length|0], P2 = { x:0, z:0 };
/** what somebody says about his injury: by part of the body and kind of tissue */
const WORD = e => { const p = e.part, g = e.r.g; return g === 'heart' ? 'i_heart' : g === 'air' ? 'i_breath' : g === 'eye' ? 'i_eyes' : /panic|faint|dry|sugar|heatstroke/.test(e.r.id) ? 'i_weak' : /head|brow|ear/.test(p) ? 'i_head' : /eye|nose|mouth/.test(p) ? 'i_face' : /neck|back|tail/.test(p) ? 'i_back' : /chest|rib|belly/.test(p) ? 'i_trunk' : /shoulder|arm|elbow|fore|wrist|hand/.test(p) ? 'i_arm' : 'i_leg'; };
export class Help {
  constructor(C) { this.C = C; this.g = C.g; this.L = []; this.t = 0; }
  say(p, q, to) { return this.g.life?.say?.(p, q, 0, to) || 0; }
  // ------------------------------------------------------------------ the place
  /** on the roadway? */
  road(x, z) { const G = this.g.graph; for (const l of G.near(x, z, 16)) { const p = G.project(l, x, z); if (Math.abs(p.o-l.mid) < l.w/2-.05 && p.s > 0 && p.s < l.len) return true; } return false; }
  /** the nearest point where people walk */
  pavement(x, z, out = {}) { const f = { x, z, r:.5, y:this.g.city.T(x, z), id:0 }; try { this.g.people.attach(f); } catch (e) { return null; } const E = f.edge; if (!E) return null; const s = clamp((x-E.x)*E.dx+(z-E.z)*E.dz, 0, E.len); out.x = E.x+E.dx*s; out.z = E.z+E.dz*s; return out; }
  // ------------------------------------------------------------------ somebody who is hurt
  /** may this person get up like after any fall? false = this module has taken over */
  wake(p) {
    const A = p.ail; if (!A || p.crowd !== undefined || p.mission) return false; const w = this.C.injury.worst(p); if (!w || w.r.lvl < 2 && A.stand && !A.sit) return false; const flat = A.lie || w.r.still; if (flat) { p.wound = true; return p.sore ? true : false; }
    this.C.g.people.rise(p, 'sit_hurt'); p.busy = 0; p.state = 'sore'; p.pose = 'sit_hurt'; p.brain = this.victim; p.own ||= 'scene'; p.sore = { k:'sit', t:0, say:1.2+R()*2, w, x0:p.x, z0:p.z, n:0 }; if (w.r.lvl > 2) p.wound = true; p.onRoad = this.road(p.x, p.z); return true;
  }
  /** sits down where he stands and waits for help */
  settle(p) { const w = this.C.injury.worst(p); p.own = 'scene'; p.state = 'sore'; p.brain = this.victim; p.v = 0; p.sore = { k:'sit', t:0, say:1+R()*2, w, x0:p.x, z0:p.z, n:0 }; p.act('sit_hurt', { fade:.7 }); if (p.ail?.lvl > 2) p.wound = true; p.onRoad = this.road(p.x, p.z); }
  /** whoever walks with him walks as slowly as he does */
  slow(p) { const C = p.co, A = p.ail; if (!C || !A) return; const v = Math.min(p.v0*A.w, A.top); if (v < C.v0) { C.v0 = v; C.way = 'side'; } }
  /** what somebody hurt does, once per frame */
  victim = (p, dt) => {
    const S = p.sore, A = p.ail; if (!S) { p.brain = null; p.state = 'walk'; return; } S.t += dt; if ((S.say -= dt) <= 0) { S.say = 6+R()*7; const by = p.case?.H.find(h => h.k === 'kneel' && h.down), q = A && this.C.injury.worst(p); if (S.n++ < 7) this.say(p, q && (S.n < 3 || R() < .6) ? WORD(q) : 'i_wait i_fine', by?.p); }
    switch (S.k) {
      case 'sit': p.v = 0; if (!A) { this.up(p); return; } if (p.aid) return; if (A.lvl < 3 && A.stand) { if (S.t > 4+4*p.r+(A.sit ? 14 : 0) && !p.held2) this.up(p); } else if (p.onRoad && S.t > 7 && !A.lie && !p.tended && !p.case?.H.length) { const q = this.pavement(p.x, p.z, {}); if (q && dist2(q.x, q.z, p.x, p.z) < 8*8) { S.k = A.stand ? 'walk' : 'crawl'; S.t = 0; S.x = q.x; S.z = q.z; p.act(A.stand ? null : 'crawl', { fade:.6 }); } else S.t = 0; } else if (S.t > 260) this.done(p); return;
      case 'crawl': if (goTo(this.C, p, S.x, S.z, .42, dt, .5) || S.t > 24) { S.k = 'sit'; S.t = 0; p.onRoad = this.road(p.x, p.z); p.act('sit_hurt', { fade:.7 }); } return;
      case 'up': p.v = 0; if (S.t > S.d) { S.k = 'walk'; S.t = 0; const q = this.pavement(p.x, p.z, {}); S.x = q ? q.x : p.x; S.z = q ? q.z : p.z; p.act(null); } return;
      case 'walk': if (goTo(this.C, p, S.x, S.z, Math.min(1.25*(A?.w ?? 1)+.1, 1.3), dt, .45) || S.t > 16) { p.onRoad = false; if (A && (A.lvl > 2 || A.sit || p.r < .55 && !S.rested)) { S.k = 'kerb'; S.t = 0; S.rested = true; S.d = 14+22*p.r; p.act(A.nosit ? 'hold_arm' : 'sit_ground', { fade:.5 }); } else this.done(p); } return;
      case 'kerb': p.v = 0; if (p.aid) return; if (S.t > S.d && !(A?.need > 2 && S.t < 240)) { p.act(null, { fade:.6 }); this.done(p); } return;
    }
  };
  up(p) { const S = p.sore; S.k = 'up'; S.t = 0; S.d = p.act('helped_up', { once:true, fade:.45, next:'loco' })*.9 || 1.4; }
  /** back into the ordinary life, limping if need be */
  done(p) { if (p.gone) return; p.sore = null; p.brain = null; p.wound = false; p.onRoad = false; p.hp = Math.max(p.hp, 46); if (p.own === 'scene') p.own = null; p.act(null); p.state = 'walk'; p.edge = null; p.until = 0; this.slow(p); }
  // ------------------------------------------------------------------ those who come
  /** a case for everybody who needs somebody: v = victim */
  open(v) {
    const g = this.g, c = { v, t:0, H:[], called:false, k:'come', told:0, wait:.8+R()*1.2, ex:0 }; v.case = c; this.L.push(c); for (const q of v.mates || []) if (q !== v && !q.gone && q.alive && !q.rag && (!q.own || q.own === 'co') && !q.mission && dist2(q.x, q.z, v.x, v.z) < 26*26) this.join(c, q, true); v.mates = null; return c;
  }
  /** role: kneel beside, telephone, or stand by. mate = belongs to the victim */
  join(c, p, mate, role) {
    const n = k => c.H.filter(h => h.k === k).length; role ||= n('kneel') < (mate ? 2 : 1) ? 'kneel' : !n('phone') ? 'phone' : mate ? 'stand' : null; if (!role) return null; const P = p.P; P.calm(p); if (p.spot) { if (p.spot.tb) p.spot.tb.shut = P.time+120; p.spot.occ--; p.spot = null; } p.group = null; p.hold(null); p.arms = null; p.armsEnd = 0; p.act(null); p.own = 'scene'; p.state = 'help'; p.leap = null; const h = { p, k:role, mate, t:0, down:false, say:.4+R(), n:0, side:c.H.length%2 ? -1 : 1 }; p.helper = h; p.brain = (q, dt) => this.helper(c, h, dt); c.H.push(h); return h;
  }
  /** a stranger with a heart nearby */
  passer(c) { const g = this.g, v = c.v; let b = null, bs = 1e9; for (const p of g.people.near) { if (p === v || !/^(walk|watch|chat|flee)$/.test(p.state) || p.own || p.mission || p.keep && p.duty || p.duty || p.crowd !== undefined || p.home || !p.alive || p.rag || p.foe || p.ail?.lvl > 1) continue; const d = Math.sqrt(dist2(p.x, p.z, v.x, v.z)); if (d > 26 || Math.abs((p.y ?? 0)-(v.y ?? v.y0 ?? 0)) > 2) continue; const s = d*(1.6-p.courage)+(p.helped0 ? 30 : 0); if (p.courage > .28 && s < bs) { bs = s; b = p; } } return b; }
  spot(c, h, out) { // beside the chest for the first, beside the hip for the second, the others a few steps away
    const v = c.v, G = v.G, lie = !!(v.frozen || v.rag), s = v.s; let a, x = v.x, z = v.z; if (lie && G) { a = Math.atan2(G[6*7+4]-G[7+4], G[6*7+6]-G[7+6]); const b = (h.k === 'kneel' && h === c.H.find(q => q.k === 'kneel') ? 4 : 1)*7; x += G[b+4]*s; z += G[b+6]*s; } else a = v.yaw+Math.PI/2; if (h.k === 'kneel') { out.x = x+Math.cos(a)*h.side*.60; out.z = z-Math.sin(a)*h.side*.60; } else { const q = a+h.side*(1.1+.6*h.p.r)+(h.k === 'phone' ? Math.PI : 0), d = h.k === 'phone' ? 2.4 : 1.7; out.x = x+Math.sin(q)*d; out.z = z+Math.cos(q)*d; } out.fx = x; out.fz = z; return out;
  }
  helper(c, h, dt) {
    const p = h.p, v = c.v, g = this.g, q = this.spot(c, h, P2); h.t += dt; if (h.k === 'go') { this.free(c, h); return; } const back = v.aid && (g.combat.rescue.job?.k === 'aid' || h.back); if (back && !h.back) { h.back = true; h.down = false; h.t = 0; p.act(null, { fade:.4 }); p.hold(null); if (h.mate) this.say(p, 'c_mate'); }
    if (h.back) { const a = Math.atan2(p.x-v.x, p.z-v.z), X = v.x+Math.sin(a)*2.3, Z = v.z+Math.cos(a)*2.3; if (dist2(p.x, p.z, v.x, v.z) < 2*2) goTo(this.C, p, X, Z, 1.2, dt, .15); else p.v = damp(p.v, 0, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(v.x-p.x, v.z-p.z), 5, dt); return; }
    if (!h.down) { if (goTo(this.C, p, q.x, q.z, h.mate ? 3.6 : 2.5, dt, .22) || h.t > 9 && dist2(p.x, p.z, q.x, q.z) < 1.6 || h.t > 16) { h.down = true; h.t = 0; p.v = 0; if (h.k === 'kneel') p.act('kneel_help', { fade:.5 }); else if (h.k === 'phone') { p.hold('phone_talk', 'upper'); this.call(c, p); } else p.act('comfort', { fade:.4 }); } return; }
    p.v = 0; p.yaw = dampAngle(p.yaw, Math.atan2(q.fx-p.x, q.fz-p.z), 6, dt); if (h.k === 'kneel' && (Math.abs(q.x-p.x)+Math.abs(q.z-p.z) > .9)) { h.down = false; h.t = 0; p.act(null); return; }
    if ((h.say -= dt) <= 0) { h.say = 7+R()*8; const out = v.frozen && (v.out || !v.alive || v.ail?.out); if (h.n++ < 5) this.say(p, h.k === 'phone' ? h.n > 1 ? 'c_calm' : 'c_101' : h.n === 1 ? h.mate ? 'c_mate' : out ? 'c_wake' : 'c_ask' : out ? 'c_wake' : R() < .5 ? 'c_calm' : 'c_still', h.k === 'phone' ? undefined : v); if (h.k === 'kneel' && h.n === 2) p.act(out ? 'check_pulse' : 'comfort', { fade:.4 }); }
  }
  /** 101 has been told */
  call(c, p) { if (c.called) return; c.called = true; c.v.called = true; this.g.emit('event', { kind:'call101', x:c.v.x, z:c.v.z, k:.3, who:p, to:c.v, what:'ambulance', tags:['hurt'], r:9, taken:true }); }
  /** whoever belongs to him goes along in the ambulance; van = Driver */
  ride(v, van) { const c = v.case, h = c?.H.find(q => q.mate && !q.p.gone && q.p.alive && !q.p.rag && q.p.state === 'help'); if (!h) return null; const p = h.p, q = van.door(1, {}); c.H.splice(c.H.indexOf(h), 1); p.helper = null; p.hold(null); p.arms = null; p.act(null, { fade:.4 }); p.brain = () => {}; p.kx = q.x; p.kz = q.z; if (p.co) p.co.end(); return p; }
  let(p) { if (p.gone) return; p.brain = null; if (p.own === 'scene') p.own = null; p.state = 'walk'; p.edge = null; }
  /** a helper goes his way again */
  free(c, h) { const p = h.p, i = c.H.indexOf(h); if (i >= 0) c.H.splice(i, 1); p.helper = null; if (p.gone) return; p.brain = null; p.hold(null); p.arms = null; p.act(null, { fade:.4 }); p.helped0 = true; if (p.own === 'scene') p.own = null; if (p.state === 'help') { p.state = 'walk'; p.edge = null; } p.until = 0; }
  close(c) { const v = c.v; for (const h of [...c.H]) { if (R() < .7 && !h.p.gone && !v.gone && v.alive) this.say(h.p, 'c_bye', v); this.free(c, h); } v.case = null; const i = this.L.indexOf(c); if (i >= 0) this.L.splice(i, 1); }
  // ------------------------------------------------------------------ every frame
  update(dt) {
    if (dt <= 0) return; const g = this.g, P = g.people; if ((this.t -= dt) <= 0) { this.t = .5; if (this.L.length < 5) for (const p of P.near) if (!p.case && !p.gone && p.alive && (p.wound || p.out || p.sore || p.state === 'down' && p.ail?.lvl > 1) && !p.carry && p.crowd === undefined && !p.mission && p.state !== 'carried' && !p.home) { this.open(p); if (this.L.length > 4) break; } }
    for (let i = this.L.length-1; i >= 0; i--) { const c = this.L[i], v = c.v; if (!c) continue; c.t += dt; for (let j = c.H.length-1; j >= 0; j--) { const h = c.H[j], p = h.p; if (p.gone || p.rag || !p.alive || p.state !== 'help') { c.H.splice(j, 1); p.helper = null; if (!p.gone && p.own === 'scene') p.own = null; if (!p.gone && p.brain && !p.rag) p.brain = null; } }
      if (v.gone || v.state === 'carried' && v.loaded || !(v.wound || v.out || v.sore || v.state === 'down' || v.state === 'carried')) { this.close(c); continue; } if (v.state === 'carried') continue;
      const need = v.ail?.need || 0, bad = need > 2 || v.wound || !v.alive; if (c.t > c.wait && !v.aid) { c.wait = c.t+1.4+R()*2; const k = c.H.filter(h => h.k === 'kneel').length, f = c.H.some(h => h.k === 'phone'); if (k < (bad ? 2 : 1) || bad && !f) { const p = this.passer(c); if (p) this.join(c, p, false, k < 1 || f ? 'kneel' : 'phone'); } if (bad && !c.called && c.t > 14) { const h = c.H.find(q => q.down); if (h && h.k !== 'phone') { h.p.gesture('phone_talk', { mask:'upper' }); this.say(h.p, 'c_101'); this.call(c, h.p); } else if (c.t > 24) this.call(c, v); } }
      // a hand for somebody who can walk
      if (v.sore?.k === 'sit' && v.ail && v.ail.lvl < 3 && v.ail.stand) { const h = c.H.find(q => q.k === 'kneel' && q.down); v.held2 = !!h && h.t < 6; if (h && h.t >= 6 && !h.up) { h.up = true; h.p.act('help_up', { once:true, fade:.3, next:'loco' }); this.up(v); } }
      if (v.sore && /walk|kerb/.test(v.sore.k) && c.H.length && !(v.wound && v.ail?.need > 2)) { for (const h of [...c.H]) if (!h.mate) { if (R() < .6) this.say(h.p, 'c_bye', v); this.free(c, h); } else if (h.down) { h.down = false; h.k = 'stand'; h.t = 0; h.p.act(null); } } }
  }
}
