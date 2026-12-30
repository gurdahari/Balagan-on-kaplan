// Short films inside the game: cameras that cut or glide, spoken lines, conversations over the shoulder. Everything can be skipped with N.
import { THREE } from '../render/shared.js';
import { t } from '../core/i18n.js';
import { clamp, damp, dampAngle, smooth, lerp } from '../core/util.js';
import { CAST } from '../../data/missions/cast.js';
const A = new THREE.Vector3(), B = new THREE.Vector3();
/** seconds a line stays readable */
export const span = s => clamp(.95+s.length*.060, 1.7, 9);
/** spoken lines one after the other, with subtitles; the game goes on meanwhile */
export class Talk {
  constructor(ms) { this.ms = ms; this.q = []; this.t = 0; this.cur = null; }
  get busy() { return !!this.cur || this.q.length > 0; }
  /** lines: [[who, he, en], ...] */
  say(L, then) { for (const l of L) this.q.push({ l }); if (this.q.length) this.q.at(-1).then = then; else then?.(); if (!this.cur) this.next(); }
  next() { const c = this.cur; this.cur = null; c?.then?.(); if (this.cur) return; const q = this.q.shift(), g = this.ms.g; if (!q) { g.hud.subtitle(); return; } const [who, he, en] = q.l, C = CAST[who] || CAST.extra, text = t({ he, en }); this.cur = q; q.who = who; q.t = Math.max(span(text), (g.scape.secs?.(text) || 0)+.25); this.said = (this.said || 0)+1;
    const a = this.ms.actor(who), P = g.player, d = a?.p && !a.p.gone && !a.car && !this.ms.scene ? Math.hypot(a.x-P.pos.x, a.z-P.pos.z) : 0, far = d > 9, free = d && !a.o.fixed && a.mode === 'stand';
    const show = () => { if (this.cur !== q) return; g.hud.subtitle(far || C.phone && !a ? t(C)+' ('+t('m_byphone')+')' : t(C), text); const n = g.hud.sub.firstChild; if (n && n.tagName === 'B') n.style.color = C.col; if (C.sex) g.scape.say({ d2:0, sex:C.sex, id:C.sex === 'f' ? 4 : 7, r:clamp(C.pitch || 1, 0, 1)-.6, temper:.25 }, text); if (a) { if (free && far) a.act('phone_talk'); else a.talk(q.t); } else if (who === 'me' && !P.car) P.hero.an.layer('gest', 'talk_neutral_1', { once:true, mask:'upper', w:.8 }); };
    // outside a scene: whoever stands near turns to the player first and then speaks (the gate for words, life/present.js), whoever is far away is on the phone
    if (free && !far && g.present?.word) { a.face(P.pos); q.t = g.present.word(a.p, 'player', q.t, show, { must:true, loose:true })+.1; } else { if (d && !far) a.p.lookAt?.(P.pos.x, P.pos.y+1.6, P.pos.z, q.t); show(); } }
  skip() { if (this.cur) { this.ms.g.scape.hush(); this.next(); } }
  stop() { this.q.length = 0; this.cur = null; this.ms.g.hud.subtitle(); this.ms.g.scape.hush(); }
  update(dt) { if (this.cur && (this.cur.t -= dt) <= 0) this.next(); }
}
/** shots: [{ cam:[x,h,z] | on:name, off:[right,up,front], look:name|[x,h,z], to:[x,h,z], lookTo, fov, zoom, t, say:[...], do, two:[a,b] }] */
export class Scene {
  constructor(ms, shots, then) { this.ms = ms; this.L = shots; this.then = then; this.i = -1; this.p = new THREE.Vector3(); this.l = new THREE.Vector3(); this.fov = 45; const g = ms.g; g.player.vx = g.player.vz = 0; ms.noask(); ms.panel.bars(true, true); ms.talk.stop(); this.cut(); }
  pos(r, h = 1.55, out) { const m = this.ms.run, c = this.ms.g.city; if (Array.isArray(r)) return out.set(r[0], (r[3] ? 0 : c.T(r[0], r[2]))+r[1], r[2]); const q = r === 'me' ? this.me() : m.at(r); return out.set(q.x, q.head !== undefined ? q.head-.06 : (q.y ?? c.T(q.x, q.z))+h, q.z); }
  me() { const P = this.ms.g.player, p = P.pos; return { x:p.x, y:p.y, z:p.z, head:P.car ? p.y+1.5 : p.y+(P.sit ? 1.25 : 1.68), yaw:P.car ? Math.atan2(p.fx, p.fz) : P.yaw }; }
  cut() { const s = this.s = this.L[++this.i]; if (!s) return this.end(); this.t = 0; this.fresh = true; if (s.if && !s.if(this.ms.run)) return this.cut(); s.do?.(this.ms.run); this.said = !s.say; this.sp = this.W = null; if (s.say) this.ms.talk.say(typeof s.say === 'function' ? s.say(this.ms.run) : s.say, () => { this.said = true; }); if (s.pick) { this.said = false; const m = this.ms.run, P = (typeof s.pick === 'function' ? s.pick(m) : s.pick).filter(o => !o.if || o.if(m)); this.ms.panel.choose(P.map(o => t(o.t)), i => { const o = P[i]; if (o.set) Object.assign(m.F, o.set); o.f?.(m); if (o.lines) this.ms.talk.say(o.lines, () => { this.said = true; }); else this.said = true; }, s.ask && t(s.ask), { time:s.time }); } }
  skip() { if (this.ms.panel.P || this.t < .25 && this.i === 0) return; const s = this.s; if ((s?.say || s?.pick) && !this.said) { this.ms.talk.skip(); if (!this.said) return; } if (s && s.hard && this.t < s.t) return; this.cut(); }
  end() { this.over = true; const ms = this.ms; ms.panel.bars(false); ms.talk.stop(); ms.scene = null; const g = ms.g; g.rig.cut(); g.rig.fov = g.rig.baseFov; this.then?.(); }
  update(dt) { this.t += dt; const s = this.s; if (!s) return; if (s.two) { const m = this.ms.run, P = this.ms.g.player, o = m.at(s.two.find(k => k !== 'me')); if (!P.car && !P.sit && s.two.includes('me')) P.yaw = dampAngle(P.yaw, Math.atan2(o.x-P.x, o.z-P.z), 7, dt); } if (this.said && this.t >= (s.t || .3)) this.cut(); }
  /** last word about the camera in this frame */
  cam(c, dt) {
    const s = this.s; if (!s) return; const k = smooth(0, 1, clamp(this.t/(s.t || 3))), P = this.p, L = this.l; let fov = s.fov || 45;
    if (s.two) { const who = this.ms.talk.cur?.who, [a, b] = s.two; if (who && who !== this.sp && (who === a || who === b)) { this.sp = who; this.fresh = true; this.side = -(this.side || 1); } const S = this.sp === b ? b : a, O = S === a ? b : a; this.pos(S, 1.6, A); this.pos(O, 1.6, B); const dx = A.x-B.x, dz = A.z-B.z, d = Math.hypot(dx, dz) || 1, ux = dx/d, uz = dz/d, W = this.W || [1.22,.68,34], try1 = q => { P.set(B.x-ux*W[0]+uz*q*W[1], Math.max(A.y, B.y)*.5+B.y*.5+.10, B.z-uz*W[0]-ux*q*W[1]); const vx = P.x-A.x, vy = P.y-A.y, vz = P.z-A.z, l = Math.hypot(vx, vy, vz); for (const e of [0, .3, -.3]) if (this.ms.g.phys.cast(A.x+uz*e, A.y, A.z-ux*e, vx/l, vy/l, vz/l, l+.2) !== Infinity) return false; return true; }; const sd = this.one ? this.side = Math.abs(this.side || 1) : this.side || 1; if (this.fresh && !try1(sd)) { this.side = -sd; if (!try1(-sd) && W[0] > 1) { this.W = [.78,.52,40]; W[0] = .78; W[1] = .52; if (!try1(-sd)) { this.side = sd; if (!try1(sd)) { this.side = -sd; try1(-sd); } } } } else if (!this.fresh) try1(this.side || 1); L.copy(A).addScaledVector(A.clone().sub(B).normalize(), .1); L.y -= .05; fov = this.W ? 40 : 34; }
    else if (s.on) { const q = s.on === 'me' ? this.me() : this.ms.run.at(s.on), y = q.yaw || 0, o = s.off || [1.6,1.6,3], f = s.offTo ? k : 0, r = lerp(o[0], s.offTo?.[0] ?? o[0], f), u = lerp(o[1], s.offTo?.[1] ?? o[1], f), w = lerp(o[2], s.offTo?.[2] ?? o[2], f); P.set(q.x-Math.cos(y)*r+Math.sin(y)*w, (q.y ?? this.ms.g.city.T(q.x, q.z))+u, q.z+Math.sin(y)*r+Math.cos(y)*w); this.pos(s.look || s.on, s.lh ?? 1.4, L); }
    else { this.pos(s.cam, 1.6, P); if (s.to) P.lerp(this.pos(s.to, 1.6, A), k); this.pos(s.look, s.lh ?? 1.4, L); if (s.lookTo) L.lerp(this.pos(s.lookTo, s.lh ?? 1.4, A), k); }
    if (s.zoom) fov = lerp(fov, s.zoom, k); if (P.distanceToSquared(L) < .01) L.z += 1; c.up.set(0,1,0); c.position.copy(P); const f = Math.sin(this.t*.9)*.006; c.position.y += f; c.lookAt(L); if (Math.abs(c.fov-fov) > .01) { c.fov = fov; c.updateProjectionMatrix(); } if (this.fresh) { this.ms.g.R.first = true; this.fresh = false; }
  }
}
