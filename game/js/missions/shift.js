// The endless job of the blue bag. An offer in the corner, a real restaurant, a real house without a visible entrance, a bell, a customer, a verdict; then the next one.
// Every order is turned into a few steps of a mission that never runs out (jobs.js, SHIFT); people and words come from data/missions/orders.js.
import { dist2 } from '../core/util.js';
import { t } from '../core/i18n.js';
import { KIND } from './steps.js';
import { arm, bag, kerb } from './city.js';
import { Well } from './well.js';
import { beep } from '../audio/tune.js';
import { CAST } from '../../data/missions/cast.js';
import { WHO, BELLS, WRONG, READY, TWO, GOT, NO, COLD, LOST, CLOSED } from '../../data/missions/orders.js';
const R = Math.random, any = L => L[Math.floor(R()*L.length)], T = q => ({ he:q[0], en:q[1] }), PI = Math.PI;
const EAT = new Set(['asian','bakery','burger','cafe','deli','falafel','grill','hummus','italian','juice','pizza','rest','shawarma','street','sweet','gelato']);
for (const w of WHO) CAST['w_'+w.id] = { ...T(w.n), av:w.av, sex:w.s, look:w.look, col:'#8fd8ff', s:.97 };
CAST.wolt = { he:'Wolt', en:'Wolt', col:'#00a5e5' };
/** what the bag remembers */
export const book = ms => ms.save.d.wolt ||= { n:0, sum:0, cash:0, rev:[], seen:[], best:0 };
export const stars = W => W.n ? (W.sum/W.n) : 5;
const line = n => '★★★★★'.slice(0, n)+'☆☆☆☆☆'.slice(n), mix = L => { const a = [...L]; for (let i = a.length-1; i > 0; i--) { const j = Math.floor(R()*(i+1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
/** more money in the rain, in the evening, at night */
export function bonus(g) { const h = g.sky.hours, L = []; if (g.sky.rain > .25) L.push(['m_rain', 6]); if (h >= 18 && h < 23) L.push(['m_evening', 4]); else if (h >= 23 || h < 5) L.push(['m_night', 9]); return L; }
/** a restaurant that is open now, near x, z */
function kitchen(g, x, z, last) { const K = g.biz.kinds, L = []; for (const p of g.biz.list) { const k = K[p[2]], d = Math.hypot(p[0]-x, -p[1]-z); if (!EAT.has(k) || d < 25 || d > 420 || !g.city.inPlay(p[0], -p[1], -20) || last.includes(p[4] || p[3]) || g.rooms?.opens && !g.rooms.opens(k)) continue; L.push([d+R()*160, p, k]); } L.sort((a, b) => a[0]-b[0]); const q = L[Math.floor(R()*Math.min(7, L.length))]; return q && { x:q[1][0], z:-q[1][1], shop:q[1][4] || q[1][3], name:{ he:q[1][3] || q[1][4], en:q[1][4] || q[1][3] }, kind:q[2] }; }
/** a house with an address and a door that can be reached, not too far from there */
function house(g, x, z, min) {
  const b = g.buildings, B0 = b.constructor, S = b.streets, L = b.list.filter(B => B.adr?.length && B.f >= min && B.f < 8 && !B.lm && !B.site && B.rings?.[0] && (d => d > 90*90 && d < 430*430)(dist2(B.rings[0][0][0], B.rings[0][0][1], x, z)));
  for (let i = 0; i < 26 && L.length; i++) { const B = L.splice(Math.floor(R()*L.length), 1)[0]; let D; try { D = b.design(B).door; } catch { continue; } if (!D || D.f.role > 3) continue; const [px, pz, nx, nz] = B0.on(D.f, D.t), k = kerb(g, px, pz); if (!k.yaw && k.yaw !== 0 || Math.hypot(k.x-px, k.z-pz) > 26 || !g.city.inPlay(px, pz, -30)) continue; const n = S[B.adr[0].s], A = Array.isArray(n) ? n : [n, n]; return { x:px, z:pz, nx, nz, no:B.adr[0].no, he:A[0]+' '+B.adr[0].no, en:B.adr[0].no+' '+(A[1] || A[0]), floors:B.f, kerb:k }; }
}
/** the next order: who, from where, where to, how much */
export function order(ms) {
  const g = ms.g, p = g.player.pos, W = book(ms), S = kitchen(g, p.x, p.z, W.shops ||= []); if (!S) return null; let L = WHO.filter(w => !W.seen.includes(w.id)); if (!L.length) { W.seen = W.seen.slice(-4); L = WHO.filter(w => !W.seen.includes(w.id)); }
  const w = any(L), H = house(g, S.x, S.z, w.way === 'up' ? (w.floor || 2)+1 : w.way === 'basket' ? 3 : 2); if (!H) return null; const d = Math.hypot(S.x-p.x, S.z-p.z)*.4+Math.hypot(H.x-S.x, H.z-S.z), B = bonus(g), up = w.way === 'up' ? w.floor*2 : 0; return { w, S, H, d, fee:Math.round(13+d*.03)+up, B, sum:Math.round(13+d*.03)+up+B.reduce((a, q) => a+q[1], 0) };
}
/** beside the lane, where a scooter may stand */
const park = k => ({ x:k.x-Math.cos(k.yaw)*1.9, z:k.z+Math.sin(k.yaw)*1.9, yaw:k.yaw });
/** the scooter has to be of use: burnt out, dead or fallen where nobody gets it up. Whoever stands beside it for three seconds and is not offered it gets the next one, at the kerb */
const care = (m, dt) => { const P = m.g.player, a = m.A.bike, c = a?.c; if (!c || P.car || P.seq || P.hero.rag || P.near === c && !c.burnt || dist2(c.x, c.z, P.x, P.z) > 1.9*1.9) { m.bt = 0; return; } if ((m.bt = (m.bt || 0)+dt) < 1.2) return; if (P.near && m.own !== 'bike') { m.own = 'bike'; /* another car is nearer: F means the scooter from now on */ return; } if (m.bt < 3) return; m.bt = 0; m.F.bikes = (m.F.bikes || 0)+1; m.drop('bike'); m.spawn(wheels(m)); m.g.hud.toast(t('m_newbike'), 3800); };
const wheels = m => { const p = m.g.player.pos, a = m.A.bike; if (a && !a.gone_ && !a.c.gone && !a.c.burnt && dist2(a.x, a.z, p.x, p.z) < 140*140 || m.g.player.car) return {}; const k = kerb(m.g, p.x, p.z), q = k.yaw === undefined ? { x:p.x+2, z:p.z, yaw:0 } : park(k); return { bike:{ car:'scooter', firm:'wolt', at:[q.x, q.z, q.yaw], c1:[.92,.93,.95], c2:[.0,.335,.745], name:{ he:'הקטנוע', en:'the scooter' } } }; };
/** one order as steps of a mission */
function steps(m, O) {
  const { w, S, H } = O, g = m.g, P = g.player, who = 'w_'+w.id, D = [H.x+H.nx*1.1, H.z+H.nz*1.1, Math.atan2(-H.nx, -H.nz)], no = 100+Math.floor(R()*899), mode = R(), L = [], a = R()*6.28, zone = { x:H.kerb.x*.5+H.x*.5+Math.sin(a)*8, z:H.kerb.z*.5+H.z*.5+Math.cos(a)*8 };
  const say = L => L.map(q => [w.way === 'basket' ? who : who, q[0], q[1]]), bell = { t:T(w.bell), ok:1, lines:w.in.map(q => [who, q[0], q[1]]) }, others = mix(BELLS).slice(0, H.floors > 3 ? 5 : 3), lost = mix(WRONG), names = mix([bell, ...others.map((q, i) => ({ t:T(q), lines:[['door', ...lost[i]]] }))]);
  // the kitchen: ready, two more minutes, or numbers are called
  const N = () => { let q; do q = 100+Math.floor(R()*899); while (q === no); return q; }, calls = mix([no, N(), N(), N()]).map(q => [q+'!', q+'!', q === no ? 1 : 0]); if (calls[0][2]) calls.push(calls.shift());
  L.push({ k:'counter', cp:{ at:[P.pos.x, P.pos.z, P.yaw || 0] }, spawn:wheels, bg:care, fx:m => bag(m), at:[S.x, S.z], shop:S.shop, goal:{ he:'לאסוף הזמנה: '+S.name.he, en:'Collect an order: '+S.name.en }, goal2:{ he:'ההזמנה שלך: '+no, en:'Your order: '+no }, ...(mode < .4 ? { ask:any(READY).map(q => ['kitchen', ...q]) } : mode < .7 ? { ask:any(TWO).map(q => ['kitchen', ...q]), wait:5+R()*5 } : { ask:[['kitchen', no+'? עוד שתי דקות. קוראים בקול.', no+'? Two more minutes. We call it out.']], calls }), no:NO, got:any(GOT).map(q => ['kitchen', ...q]) });
  L.push({ k:'hunt', cp:{ at:[S.x, S.z, 0] }, spawn:wheels, bg:care, fx:m => bag(m), to:zone, door:D, meter:{ heat:{ label:{ he:'חום המנה', en:'Heat of the meal' }, v:1, rate:-1/(95+O.d*.30) } }, goal:{ he:`למצוא את ${H.he}. המספרים על הבתים`, en:`Find ${H.en}. The numbers are on the houses` } });
  L.push({ k:'buzz', at:D, goal:{ he:H.he+': לצלצל בפעמון הנכון', en:H.en+': ring the right bell' }, head:{ he:H.he, en:H.en }, note:T(w.note), names, wrong:m => { m.F.miss = (m.F.miss || 0)+1; } });
  const side = [H.nz, -H.nx], out = [H.x+H.nx*1.5+side[0]*.4, H.z+H.nz*1.5+side[1]*.4, Math.atan2(H.nx, H.nz)], pick = w.pick?.map(q => ({ t:T(q[0]), lines:say([q[1]]), f:m => { m.F.tip = q[2]; if (q[3]) { P.health = 100; m.g.hud.toast(t('m_shared'), 3600); } } }));
  if (w.way === 'door') L.push({ k:'lay', at:D, thing:'togo' });
  if (w.way === 'down') L.push({ k:'wait', t:2.5+R()*4, goal:{ he:w.n[0]+(w.s === 'f' ? ' יורדת...' : ' יורד...'), en:w.n[1]+' is coming down...' }, after:(m, quiet) => quiet || m.g.sound.play('car_door_open', { x:H.x, y:P.pos.y+1, z:H.z, vol:.5, rate:.8 }) }, { k:'talk', who, r:2.6, spawn:{ [who]:{ at:out, pose:w.pose || 'idle_waiting' } }, goal:{ he:'למסור את ההזמנה', en:'Hand over the order' }, lines:say(w.say), pick });
  if (w.way === 'up') {
    const doors = Array.from({ length:8 }, (_, i) => ({ name:t(T(BELLS[(i*5+no)%BELLS.length])), col:['#6d7f86','#7a5230','#8a9a7a','#6a3f26','#a8b4a8','#8a5a34'][(i+no)%6], paint:i%2 === 0, mat:['#3a4a54','#a8502a','#7a2a34','#4a5a6a'][(i+no)%4], ...(i%3 === 0 ? { shoes:'#c8202a' } : i%3 === 1 ? { plant:'#b8674a' } : {}) })), f = w.floor || 2; doors[(f-1)*2+1] = { name:t(T(w.bell)).split(/[.(]/)[0].trim(), col:'#6a3f26', mat:'#a8502a', plant:'#e8e0cc' };
    L.push({ k:'into', D:H, doors, dark:w.dark, who, floor:f, pose:w.pose }, { k:'climb', home:m => m.get('well'), floor:f, goal:{ he:'לעלות לקומה '+f, en:'Climb to floor '+f }, on:w.bark ? { [f-.5]:m => { const q = m.A[who]; for (const s of [.1, .7, 1.1]) g.after(s, () => q && g.sound.play('dog_bark_'+(1+Math.round(R())), { x:q.x, y:q.y+1, z:q.z, vol:.6 })); } } : {} }, { k:'talk', who, r:2.4, goal:{ he:'למסור את ההזמנה', en:'Hand over the order' }, lines:say(w.say), pick }, { k:'outside' });
  }
  if (w.way === 'basket') L.push({ k:'basket', at:[H.x+H.nx*1.1+side[0]*2.1, H.z+H.nz*1.1+side[1]*2.1], top:Math.min(H.floors, 3)*3+.6, goal:{ he:'לשים את ההזמנה בסל', en:'Put the order into the basket' }, lines:say(w.say) });
  L.push({ k:'verdict', O }, { k:'offer' }); return L;
}
Object.assign(KIND, {
  /** waits for an order; answers stand at the side while the player moves about freely */
  offer:{
    start(m) { bag(m); m.film = null; m.wt = m.F.n ? 3+R()*4 : 1.4; for (const k of Object.keys(m.A)) if (k.startsWith('w_') || k === 'rope' || k === 'bask') m.free(k); m.goal('m_waiting'); }, stop(m) { if (m.ms.panel.P?.free) m.ms.panel.shut(); },
    tick(m, s, dt) {
      const ms = m.ms, g = m.g; if (m.film === 'done') return true; if (ms.panel.P || ms.phone.on || ms.talk.busy || (m.wt -= dt) > 0) return false; const O = order(ms); if (!O) { m.wt = 9; g.hud.toast(t(T(CLOSED)), 5200); if (++m.dry > 2) m.film = 'done'; return false; } m.dry = 0;
      beep(g.sound, 1320, 2, .06); const km = d => d < 950 ? Math.round(d/10)*10+' '+t('m_metre') : (d/1000).toFixed(1)+' '+t('m_km');
      ms.panel.choose([t('m_accept', { n:O.sum }), t('m_skip1'), t('m_offline')], i => {
        if (m.over || m.s !== s) return; if (i === 0) { const L = steps(m, O), W = book(ms); W.seen.push(O.w.id); W.shops.push(O.S.shop); if (W.shops.length > 5) W.shops.shift(); m.F = { n:m.F.n || 0, cash:m.F.cash || 0, sum:m.F.sum || 0 }; m.M.steps = [s, ...L]; m.i = m.cp = 0; m.film = 'done'; } else if (i === 2) { m.M.steps = [s]; m.i = m.cp = 0; m.film = 'done'; } else m.wt = 2.5+R()*4;
      }, t(O.S.name), { free:true, time:24, cls:'card', sub:t(O.H)+' · '+km(O.d)+(O.B.length ? '\n'+O.B.map(b => t(b[0])+' +₪'+b[1]).join(' · ') : '')+'\n״'+t(T(O.w.note))+'״' }); return false;
    },
  },
  /** the pin is somewhere near, the door has to be found by the numbers on the houses; after a while it shows itself */
  hunt:{ start(m) { m.hu = 0; }, stop(m) { m.ms.marks.clear('r:goal'); }, tick(m, s, dt) { const P = m.g.player, a = { x:s.door[0], z:s.door[1] }, d = m.dist(a), c = m.dist(s.to); if (c < 34) m.hu += dt; const on = m.hu > 26 || d < 7; m.ring(on ? a : s.to, on ? { r:1.1, h:1.4 } : { r:20, h:.5 }); m.way(on ? a : s.to); if (P.car) { if (c < 26 && P.car.v?.speed < 4) m.tip = [['F', t('m_out')]]; return false; } return d < (m.hu > 34 ? Math.min(7, 2.6+(m.hu-34)*.16) : 2.6); } },
  /** the bag is put down at the door */
  lay:{ tick(m, s) { const P = m.g.player; m.goal('m_atdoor'); m.ring(s.at, { r:1, h:1 }); if (m.dist(s.at) > arm(m, 1.9, 14) || P.car) return false; m.tip = [['E', t('m_lay')]]; if (!m.use()) return false; P.hero.an.play('pickup', { fade:.12, rate:1.4, next:'loco' }); m.g.sound.play('cloth_2', { vol:.5 }); m.spawn({ w_bag:{ thing:s.thing, at:[s.at[0]+Math.sin(s.at[2])*.55, s.at[1]+Math.cos(s.at[2])*.55, s.at[2]] } }); m.ms.panel.flash(); return true; } },
  /** into a stairwell behind the door, and out again */
  into:{ start(m, s) { m.film = null; m.ms.cover(() => { if (m.over || m.s !== s) return; const w = m.with('well', new Well(m.g, s.D, { doors:s.doors, dark:s.dark })), a = w.pt(.25, w.Y[0], -1.9), d = w.door(s.floor, 1, .75); m.spawn({ [s.who]:{ at:[d.x, d.z, d.yaw, d.y], fixed:1, pose:s.pose || 'idle_waiting' } }); m.ms.stand(a[0], a[2], w.p.yaw+PI, a[1]); m.film = 'done'; }); }, tick(m) { return m.film === 'done'; } },
  outside:{ start(m, s) { m.film = null; m.ms.cover(() => { if (m.over || m.s !== s) return; for (const k of Object.keys(m.A)) if (k.startsWith('w_')) m.drop(k); const o = m.get('well')?.out; m.without('well'); if (o) m.ms.stand(o.x, o.z, o.yaw); m.film = 'done'; }); }, tick(m) { return m.film === 'done'; } },
  /** a basket on a rope from a balcony */
  basket:{
    start(m, s) { m.film = null; m.by = s.top; m.spawn({ bask:{ thing:'basket', at:[...s.at, 0] }, rope:{ thing:'rope', at:[...s.at, 0] } }); this.at(m, s); m.g.sound.play('metal_clang', { vol:.15, rate:1.6 }); },
    at(m, s) { const b = m.A.bask, r = m.A.rope; if (!b || !r) return; b.o.position.y = b.y+m.by; r.o.position.y = b.y+m.by+.3; r.o.scale.y = Math.max(.2, s.top+1-m.by); },
    tick(m, s, dt) { const P = m.g.player, sway = Math.sin(m.t*2.1)*.03; if (m.A.bask) m.A.bask.o.rotation.z = sway; if (m.film === 'up') { m.by = Math.min(s.top, m.by+dt*1.5); this.at(m, s); return m.by >= s.top && !m.ms.talk.busy; } if (m.by > .75) { m.by = Math.max(.75, m.by-dt*1.7); this.at(m, s); } m.ring(s.at, { r:1, h:1 }); if (m.dist(s.at) > arm(m, 1.9, 14) || P.car || m.by > .8) return false; m.tip = [['E', t('m_basket')]]; if (!m.use()) return false; P.hero.an.play('pickup', { fade:.12, rate:1.4, next:'loco' }); m.g.sound.play('cloth_2', { vol:.5 }); m.film = 'up'; m.ms.marks.clear('r:goal'); m.ms.talk.say(s.lines); return false; },
  },
  /** stars, a sentence, money */
  verdict:{
    start(m, s) {
      const { w, sum } = s.O, ms = m.ms, W = book(ms), h = m.X.get('heat')?.v ?? 1, miss = m.F.miss || 0; m.unmeter('heat'); let n = (w.stars || 5)-(h < .22 ? 1 : 0)-(h <= .01 ? 1 : 0)-(miss > 2 ? 1 : 0); n = Math.max(1, n); const tip = n > 3 ? m.F.tip ?? w.tip ?? 3 : 0, q = h <= .01 ? any(COLD) : miss > 2 ? any(LOST) : w.rev;
      W.n++; W.sum += n; W.cash += sum+tip; W.rev.unshift({ s:n, t:q, w:w.n }); W.rev.length = Math.min(8, W.rev.length); W.best = Math.max(W.best || 0, m.F.n = (m.F.n || 0)+1); m.F.sum = (m.F.sum || 0)+n; m.F.cash = (m.F.cash || 0)+sum+tip; ms.pay(sum+tip, { he:'משלוח: '+w.n[0], en:'Delivery: '+w.n[1] }); m.cost = [sum, tip];
      ms.phone.note('wolt', { he:`${line(n)}  ״${q[0]}״ · ₪${sum}${tip ? ' + טיפ ₪'+tip : ''}`, en:`${line(n)}  "${q[1]}" · ₪${sum}${tip ? ' + tip ₪'+tip : ''}` }); ms.save.write(false);
    }, tick(m) { return m.t > 2.4; },
  },
});
/** the application in the phone */
export function app(ms) { return { k:'wolt', color:'#009de0', icon:'W', t:{ he:'Wolt', en:'Wolt' }, f:p => {
  const W = book(ms), on = ms.run?.M.id === 'shift', B = bonus(ms.g), L = []; if (!ms.save.d.done.door) { p.push({ title:'Wolt', text:t('m_nobag'), list:[] }); return; }
  if (on) L.push({ t:t('m_offline'), col:'#ff6a4d', f:() => { p.close(); ms.panel.shut(); ms.win(); } }); else if (!ms.run) L.push({ t:t('m_online'), col:'#009de0', f:() => { p.close(); ms.start('shift'); } }); else L.push({ t:t('ph_now'), s:t(ms.run.M.title), col:'#ffb52e' });
  L.push({ t:t('m_extra'), s:B.length ? B.map(b => t(b[0])+' +₪'+b[1]).join(' · ') : t('m_noextra') }); for (const r of W.rev) L.push({ t:line(r.s), s:'״'+t(T(r.t))+'״ '+t(T(r.w)) }); p.push({ title:'Wolt', sub:`${stars(W).toFixed(1)} ★ · ${W.n} ${t('m_rides')} · ₪${W.cash}`, list:L });
} }; }
