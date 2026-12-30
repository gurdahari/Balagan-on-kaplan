// Something stays behind: on the bench, beside the table, out of a pocket on the way. After a while they notice, turn round and search. Whoever has picked it up meanwhile can give it back (verb `give`; the engine of life
// knows the owner), and then the street tells that story too (overheard.js). C.lost belongs to a company (company.js), which asks it five times a second. Rows: LOSE in data/company.js, words: lost_* in data/dialogue/company.js
import { LOSE } from '../../data/company.js';
import { Visit } from './visit.js';
import { dist2 } from '../core/util.js';
const R = Math.random, NEAR = 32, EVERY = 110;

export class Lost {
  /** p leaves something at x, y, z; at most one in EVERY seconds in the whole city, and only where the player can see it */
  static drop(C, p, x, y, z, id) {
    const K = C.K, L = K.g.life, T = C.T; if (!L || C.lost || C.m.length < 2 || !id && (K.lostT || 0) > T || p.d2 > NEAR*NEAR || K.g.missions?.busy) return null; let n = R()*LOSE.reduce((a, q) => a+q[1], 0); const q = LOSE.find(q => id ? q[0] === id : (n -= q[1]) <= 0) || LOSE[0], h = L.drop(q[0], x, y, z, { owner:p }); if (!h) return null; h.keep = true; K.lostT = T+EVERY; K.stats.lostthings = (K.stats.lostthings || 0)+1; return C.lost = new Lost(C, p, h, q);
  }
  constructor(C, p, h, q) { this.C = C; this.p = p; this.h = h; this.q = q; this.k = 0; this.t = C.T+13+R()*16; }
  get g() { return this.C.K.g; }
  lies() { return !this.h.held && this.g.life.loose.includes(this.h); }
  over() { if (this.C.lost === this) this.C.lost = null; if (this.h) this.h.keep = false; }
  /** a word between two sentences of their talk, or by itself */
  say(p, kind) { const C = this.C, V = this.g.converse; if (V.loud === C && C.conv?.on) V.aside_(C, p, kind); else if (C.near < 200) V.kind(C, p, kind); }
  check(T) {
    const C = this.C, p = this.p, h = this.h; if (p.gone || !C.m.includes(p) || !p.alive) { this.over(); return; } if (!h.owner) { this.back(T); return; } if (T < this.t || C.visit || C.out || C.care) return;
    const o = C.m.find(q => q !== p); switch (this.k) {
      case 0: if (C.state === 'sit' || C.near > 45*45) { if (C.near > 45*45) this.over(); return; } this.k = 1; this.t = T+6.4; C.stand(7); this.say(p, 'lost_now'); this.g.after(.5, () => { if (!C.over && !p.rag) this.g.converse.stage(C, C.conv, p, 'bag', 3); }); this.g.after(3, () => { if (!C.over && !p.gone && this.k === 1) this.say(o, 'lost_where'); }); return;
      case 1: { this.k = 2; this.t = T+.5; const G = { kind:'lost', x:h.x, z:h.z, verb:'pickup', t:h, eye:h, walk:true, on:true, done:() => this.there() }; if (C.state !== 'walk') C.walkOn(); if (Math.cos(Math.atan2(h.x-p.x, h.z-p.z)-p.yaw) < .2) C.back(); C.go(); C.goal = G; C.visit = new Visit(C, G, { who:p }); C.visit.end = T+75; this.end = T+80; return; }
      case 2: if (T > this.end) this.over(); return; // never got there
      case 3: this.g.converse.stage(C, C.conv, p, R() < .5 ? 'call' : 'bag', 4); this.g.converse.phone(C, p, 'call_lost call_mid call_end'); this.k = 4; this.t = T+300; C.stand(10); return;
      case 4: this.over(); }
  }
  /** they stand where it was */
  there() {
    const C = this.C, p = this.p, g = this.g, L = g.life, h = this.h; if (!h.owner) return; if (this.lies()) { p.act('pickup', { once:true, next:'loco', fade:.2 }); g.after(.8, () => { if (p.gone || !this.lies()) return; L.take(p, h); this.say(p, 'lost_found'); }); g.after(3.2, () => { if (h.held && h.held.o === p && !/umbrella|book/.test(h.id)) L.hands.lose(h); }); C.stand(5); this.over(); return; }
    this.k = 3; this.t = C.T+15; C.stand(16); this.say(p, 'lost_none'); g.after(2.2, () => { if (!C.over && !p.rag) g.converse.stage(C, C.conv, p, 'bag', 3); }); g.after(5.4, () => { const P = g.player; if (C.over || p.gone || p.rag || !h.owner || P.car) return; if (dist2(P.pos.x, P.pos.z, p.x, p.z) < 100) L.say(p, h.held === L.me ? 'lost_mine' : 'lost_ask', 0, 'player'); });
  }
  /** somebody has given it back */
  back(T) { const C = this.C, p = this.p, g = this.g, n = p.name; this.over(); if (this.done) return; this.done = true; C.stand(8); C.visit?.drop(); C.known.add('returned'); C.K.stats.returned = (C.K.stats.returned || 0)+1; const o = C.m.find(q => q !== p); if (o) g.after(4.2, () => { if (!C.over && !o.gone) this.say(o, 'lost_thanks'); }); g.after(5, () => { const h = this.h; if (h.held && h.held.o === p && !/umbrella|book/.test(h.id)) g.life.hands.lose(h); }); if (n) g.overheard?.deed('return', C, p, this.q); }
}
