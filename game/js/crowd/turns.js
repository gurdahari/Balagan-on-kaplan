// The programme of one Saturday, so that no evening is like the last one: the host opens and leads into the song, three of nine speakers come between. They climb the stairs behind the wall and walk to the lectern while the street
// claps; the host stays up there. Between two speeches something happens (data/stage.js): things that were lost, one half of the street against the other, a power cut that only the telephones light up ...
import { store } from '../core/i18n.js';
import { damp, dampAngle } from '../core/util.js';
import { GUESTS, TURNS } from '../../data/stage.js';
const rnd = Math.random, some = L => L[Math.floor(rnd()*L.length)], mix = L => { for (let i = L.length-1; i > 0; i--) { const j = Math.floor(rnd()*(i+1)); [L[i], L[j]] = [L[j], L[i]]; } return L; };
/** ways on the stage in its own metres (x to the right seen from behind, z to the street): up from the stairs to the lectern, and down again half a metre beside it */
const UP = [[-6.1,-3.9], [-5.5,-2.5], [-1.3,2.1], [0,3.05]], DOWN = [[-.4,1.7], [-4.8,-2.9], [-5.7,-3.9]], PACE = 1.35;
/** what the host does while others speak, for every mood of the street */
const HOST = { clap:'clap_1', cheer:'cheer_1', chant:'chant_fist', jump:'chant_fist', light:'phone_light', sing:'sway', laugh:'clap_1' };
export class Turns {
  constructor(r) { this.r = r; this.g = r.g; this.L = []; this.now = this.host = this.guest = null; this.out = []; this.kit = null; }
  /** who speaks tonight and what happens between: whoever was up there on the last evenings stays at home. plain = always the same five and nothing else (evenings of a mission) */
  async plan(R, plain) {
    const A = R.fixed ||= R.program.map((s, i) => ({ ...s, id:i })), e = R.era; this.cut(); this.L = []; if (plain) { R.program = A; return; }
    const M = store.get('stage', {})[e] || { who:[], turn:[] }, all = [...A.slice(1, -1), ...GUESTS[e].map((s, i) => ({ ...s, id:'g'+i }))], P = M.who.length ? mix(all.filter(s => !M.who.includes(s.id))).slice(0, 3) : A.slice(1, -1); R.program = [A[0], ...P, A[A.length-1]];
    const K = mix(Object.keys(TURNS).filter(k => !M.turn.includes(k))).slice(0, 3), at = mix([1, 2, 3]).slice(0, 2+(rnd() < .4)); this.L = at.map((s, i) => { const T = TURNS[K[i]], v = Math.floor(rnd()*T.length); return { at:s, kind:K[i], v, L:T[v] }; });
    store.set('stage', { ...store.get('stage', {}), [e]:{ who:[...M.who, ...P.map(s => s.id)].slice(-4), turn:this.L.map(q => q.kind) } }); if (this.L.some(q => q.kind === 'dark')) this.kit ||= await import('../missions/kit.js');
  }
  /** the speaker `seg` has finished: does something happen before the next one comes? */
  next(seg) { const r = this.r, q = this.L.find(q => q.at === seg && !q.done); if (!q || r.bare || r.tag || this.g.missions?.run) return false; q.done = true; this.now = { kind:q.kind, v:q.v || 0, L:q.L, i:0, re:null }; r.act = 'turn'; r.wait = .6; if (q.kind !== 'dark') r.bring(r.R.program[0]); return true; }
  /** the next line of the host, then what the street says to it */
  step() {
    const r = this.r, C = r.crowd, q = this.now; if (!q || this.g.missions?.run) { this.cut(); r.act = 'gap'; r.wait = 1; return; } if (q.re) { const re = q.re; q.re = null; this.answer(re); return; }
    const L = q.L[q.i++]; if (!L) { this.now = null; r.act = 'gap'; r.wait = 1.2+rnd()*1.5; r.reaction = null; C.set('calm'); r.show('', 'מוצאי שבת בקפלן', true); r.say('gap'); return; }
    if (L[1] === 'dark') { this.dark(q); return; } if (q.i > 1) C.set('listen'); if (q.kind === 'squeal' && q.i === 1) this.g.sound?.play?.('megaphone_squeal', { vol:.5*r.street0 }); q.re = L[1]; r.wait = r.pa([L[0], L[2] || L[0]], `turn_${q.kind}${q.v}_${q.i}`)+.2; r.say('turn', { kind:q.kind, text:L[0] });
  }
  answer(re) {
    const r = this.r, C = r.crowd, near = this.g.player.pos.x > 60, half = /left|right/.test(re); if (r.g.event) r.g.event.speech = null; r.reaction = re;
    if (half) { const mine = (re === 'left') === near; C.halves(re === 'left' ? 'cheer' : 'listen', re === 'left' ? 'listen' : 'cheer', mine); r.once('crowd_cheer_1', mine ? 1 : .35); r.wait = 3.2; } else if (re === 'both') { C.set('cheer'); r.once('crowd_cheer_1', 1); r.once('crowd_cheer_2', 1, .4); r.wait = 5; }
    else { C.set(re); r.once(re === 'laugh' ? 'crowd_laugh_1' : 'crowd_cheer_1', .8); r.wait = re === 'hands' ? 4.5 : re === 'cheer' ? 4 : 3.2; } r.say('react');
  }
  /** the generator gives up: no loudspeakers, no screens, no light but the telephones; the street helps itself */
  dark(q) {
    const r = this.r, C = r.crowd; q.k = (q.k || 0)+1;
    if (q.k === 1) { q.i--; this.off = true; this.kit?.power(this.g, false); r.bring(r.R.program[0]); C.set('calm'); r.wait = 2.2; r.say('turn', { kind:'dark', text:'' }); } else if (q.k === 2) { q.i--; C.set('light'); r.wait = 4.5; } else if (q.k === 3) { q.i--; r.shout(some(r.heard()), 1, r.caller(true)); } else { this.off = false; this.kit?.power(this.g, true); r.led.key = ''; C.set('cheer'); r.once('crowd_cheer_1', 1); r.wait = 3.4; }
  }
  /** something else is more important now */
  cut() { this.now = null; if (this.off && this.r.dead) this.kit?.power(this.g, true); this.off = false; }
  // ------------------------------------------------------------------ the people up there
  put(s, kind, way) {
    const r = this.r, g = this.g, B = g.bodies, av = B.av[s.av]?.slots ? B.av[s.av] : B.ready.find(a => a.sex === s.sex); if (!av) return null; const sp = r.stage.it.spots.find(q => q.kind === kind), p = g.people.add(av, { state:'sit' }), q = way ? { x:way[0][0], y:sp.y, z:way[0][1] } : sp; [p.x, p.y, p.z] = r.stage.at(q.x, q.y, q.z); p.yaw = r.stage.yaw+(sp.yaw || 0); p.keep = true; p.onStage = true; p.wear.length = 0; p.line0 = s;
    p.brain = (p, dt) => { if (p.state !== 'sit') { p.brain = null; p.keep = false; p.way = null; if (p === this.host) this.host = null; if (p === this.guest) this.guest = null; if (p === r.speaker) { this.cut(); r.act = 'gap'; r.wait = 12; r.crowd.set('calm'); } return; } if (p.way) this.walk(p, dt); else p.v = 0; }; if (way) this.send(p, way, () => { p.yaw0 = r.stage.yaw; p.act(s.clip, { fade:.3 }); }); else p.act(s.clip); return p;
  }
  send(p, L, end) { p.way = { L, i:1, end }; p.act(null, { fade:.25 }); }
  walk(p, dt) { const w = p.way, q = w.L[w.i], S = this.r.stage, [x, , z] = S.at(q[0], 0, q[1]), dx = x-p.x, dz = z-p.z, d = Math.hypot(dx, dz); if (d < .1) { if (++w.i >= w.L.length) { p.way = null; p.v = 0; w.end(); } return; } const v = Math.min(PACE, .5+d*1.6), k = Math.min(1, v*dt/d); p.x += dx*k; p.z += dz*k; p.v = damp(p.v, v, 8, dt); p.yaw = dampAngle(p.yaw, Math.atan2(dx, dz), 7, dt); }
  /** s speaks next (the host or a guest); nothing = the stage is empty. Returns the seconds until he stands at the microphone */
  bring(s) {
    const r = this.r, P = this.g.people; if (r.bare) return 1.6; if (this.guest) { const p = this.guest; this.guest = null; this.out.push(p); this.send(p, [[0, 3.05], ...DOWN], () => { P.remove(p); this.out.splice(this.out.indexOf(p), 1); }); } if (!s) { this.away(this.host); this.host = r.speaker = null; return 1.6; }
    const h = this.host ||= this.put(r.R.program[0], 'host'); this.mood = ''; if (s.clip === 'host_hype') { r.speaker = h; h?.act('host_hype', { fade:.3 }); return 1.6; } this.guest = r.speaker = this.put(s, 'speaker', UP); return this.guest ? 6.2 : 1.6;
  }
  away(p) { if (p && !p.gone) this.g.people.remove(p); }
  /** the guest turns to the street when he has arrived, the host listens and claps with it */
  update(dt) { const r = this.r, p = this.guest, h = this.host, m = r.crowd.mode; if (p && !p.way && p.yaw0 !== undefined) p.yaw = dampAngle(p.yaw, p.yaw0, 6, dt); if (h && h !== r.speaker && m !== this.mood) { this.mood = m; h.act(HOST[m] || 'listen', { fade:.3 }); } }
  clear() { this.cut(); this.away(this.host); this.away(this.guest); for (const p of this.out) this.away(p); this.out.length = 0; this.host = this.guest = this.r.speaker = null; }
}
