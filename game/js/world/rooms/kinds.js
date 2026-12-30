// What stands where: one layout per kind of business, varied by size and seed. m = the room that is being built (make.js), the pieces come from kit.js.
import { S } from './shape.js';
import * as K from './kit.js';
/** wall that is farther from the doors, for the till */
const calm = m => { const [a, b] = m.way(); return a-m.x0 > m.x1-b+.05 ? 'L' : m.x1-b > a-m.x0+.05 ? 'R' : m.r() < .5 ? 'L' : 'R'; }, other = s => s === 'L' ? 'R' : 'L';
/** rows of ceiling lamps over the whole room: f(x, z) puts one */
const rows = (m, dx, dz, f) => { const nx = Math.max(1, Math.round(m.w/dx)), nz = Math.max(1, Math.round((m.d-.4)/dz)); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) f(m.x0+(i+.5)*m.w/nx, -.3-(j+.5)*(m.d-.4)/nz, i, j); };
/** fills a stretch of a wall with pieces: [[length, build, weight], ...], build(m, length) */
function *run(m, side, from, to, L) { let a = Math.min(from, to); const b = Math.max(from, to); let last = -1; while (b-a > .5) { const fit = L.map((q, i) => [q, i]).filter(([q, i]) => q[0] <= b-a+.02 && (i !== last || L.length < 2)); if (!fit.length) { const q = L.find(q => q[3]); if (q && b-a > .6) { m.on(side, (a+b)/2, 0); q[1](m, b-a-.02); m.up(); } break; } let t = m.r()*fit.reduce((s, q) => s+(q[0][2] || 1), 0), k = fit[0]; for (const q of fit) if ((t -= q[0][2] || 1) <= 0) { k = q; break; } let len = k[0][0]; if (k[0][3] && b-a-len < .7) len = b-a; m.on(side, a+len/2, 0); k[0][1](m, len-.02); m.up(); a += len; last = k[1]; yield; } }
/** counter with till along a side wall; returns [z from, z to] of what it takes */
function till(m, side, z, len, o = {}) { const D = .54, keep = o.keep || .74; m.on(side, z-len/2, keep+D/2); K.counter(m, len, { d:D, ...o }); const s = side === 'L' ? 1 : -1; K.register(m, s*(len/2-.42), .98, -.04, { side:.33 }); m.spot('keep', s*(len/2-.42), -D/2-.34, 0); m.spot('till', s*(len/2-.42), D/2+.42, Math.PI); if (o.more) o.more(m, len, D, s); m.up(); return [z-len-.62, z]; }
export const KIND = {
  /** grocer's, open late: till at the window, fridges, shelves to the ceiling, bread, vegetables, ice cream */
  *market(m) {
    const { w, d, r } = m, side = calm(m), opp = other(side), wide = w > 4.9, [wa, wb] = m.way(), clear = side === 'L' ? wa-m.x0 > 1.45 : m.x1-wb > 1.45, z = clear ? -.42 : -1.30, trim = m.pick(['#1f5fa8','#c8202a','#1c7a4a','#e07a1c']);
    m.shell({ floor:m.pick([[S.terrazzo,'#c9c4b8'],[S.tiles,'#cfc9bd'],[S.tiles,'#b9b7b0']]), wall:[S.plaster,m.pick(['#f1efe8','#ece9df','#eef0ee'])], ceil:m.pick([[S.panels,'#eeeeea'],[S.plaster,'#efeee9']]), skirt:'#77756f' }); yield; m.lampCol = [.74,.755,.74];
    rows(m, 3.1, 1.9, (x, z) => K.tube(m, x, z, 1.25, { yaw:Math.PI/2, k:1.05 })); const zb = m.z0;
    const len = Math.min(1.7, d*.3), [t1] = till(m, side, z, len, { h:.96, front:[S.satin,'#e9e6de'], top:[S.satin,'#d9d5cb'], more:(m, L, D, s) => { m.at(s*(-L/2+.52), 0, D/2+.03); K.sweets(m, .92); m.up(); K.pic(m, 'gum', -s*(L/2-.22), 1.09, D/2-.05, .30, .19); m.g.use('#e8b81c', S.satin).box(-s*(L/2-.22)-.15, .96, D/2-.2, -s*(L/2-.22)+.15, 1.185, D/2-.052, 'y'); K.pic(m, 'cards', s*(L/2-.42), .80, D/2+.0315, .22, .07); } });
    // behind the till: closed cabinet for tobacco as the law wants it, spirits above
    m.on(side, z-len/2, 0); m.g.use('#8e9294', S.satin).box(-len/2, .95, 0, len/2, 1.62, .20, 'z'); for (let i = 0; i < 4; i++) m.g.use('#a7abad').box(-len/2+.02+i*len/4, .97, .20, -len/2-.02+(i+1)*len/4, 1.60, .206, 'z'); m.text('אסור למכור לקטינים', 0, 1.30, .209, .055, { col:'#ffffff' }); for (const y of [1.64, 1.98]) { m.g.use('#d9d6cd', S.satin).box(-len/2, y-.02, 0, len/2, y, .24, 'z'); K.stock(m, y < 1.7 ? ['spirit'] : ['wine'], -len/2+.02, len/2-.02, y, .22, .33, { run:3, gap:.12 }); yield; } m.g.use('#e4e1d8', S.satin).box(-len/2, .10, 0, len/2, .93, .22, 'zy'); m.up();
    // the opposite wall: fridges first, then shelves; the wall of the till: shelves to the back
    const F = n => [n*.64+.08, (m) => K.fridge(m, n, { col:'#cfd3d5', head:trim }), 1], food = [['pet','clean'],['dry','can'],['can','dry'],['cereal','dry'],['snack','cereal'],['cereal','snack']], sweet = [['snack'],['snack'],['bar','small'],['bar','small'],['snack','dry'],['cereal']], house = [['clean'],['clean'],['cream','clean'],['cream','med'],['small','cream'],['cream']], sh = (g, name) => [1.2, (m, l) => K.shelf(m, l, { goods:g, top:trim, name, what:'shelf' }), 1, true];
    const a = opp === 'R' ? (m.x1-wb < .8 ? -1.35 : -.35) : (wa-m.x0 < .8 ? -1.35 : -.35), fr = Math.min(3, Math.floor((d+a-1.2)/.64)); let q = a; if (fr > 0) { const L = fr*.64+.08; m.on(opp, a-L/2, 0); K.fridge(m, fr, { col:'#cfd3d5', head:trim, name:m.pick(['שתייה קרה','קר פה בפנים','הכי קר בשכונה']) }); m.up(); q = a-L-.04; yield; }
    yield* run(m, opp, q, zb+.02, [sh(food, 'יבשים ושימורים'), sh(sweet, 'חטיפים ומתוקים')]); yield* run(m, side, t1, zb+.02, [sh(sweet, 'חטיפים'), sh(house, 'ניקיון וטיפוח'), sh(food, 'בישול')]);
    if (wide) { const x0 = side === 'L' ? .75 : -.45-.3, zz0 = -2.55, zz1 = zb+1.35, L = zz0-zz1; if (L > 1.4) for (const x of w > 6 ? [-w*.12, w*.17] : [w*.03]) { m.at(x, 0, (zz0+zz1)/2, Math.PI/2); K.gondola(m, L, { goods:m.pick([food, sweet, house]) }); m.up(); yield; } m.on('F', side === 'L' ? .15 : -.9, 0); m.up(); }
    // back wall
    const dx = side === 'L' ? m.x1-.98 : m.x0+.98; m.on('B', dx, 0); K.backdoor(m, 0, 'yard'); m.up(); const s0 = side === 'L' ? m.x0+.45 : dx+.62, s1 = side === 'L' ? dx-.62 : m.x1-.45; if (s1-s0 > .8) { m.on('B', (s0+s1)/2, 0); K.shelf(m, s1-s0, { goods:[['clean'],['dry'],['cereal']], boards:[.14,.60,1.05,1.48], h:1.9 }); m.up(); }
    // near the door
    const free = side === 'L' ? [wb, m.x1] : [m.x0, wa]; if (clear && m.z1-t1 > 1 && free[1]-free[0] < .8) { m.on(opp, -1.0, .02); m.up(); }
    if (wide) { const [ga, gb] = m.way(0); m.at((ga+gb)/2 > 0 ? m.x0+1 : 0, 0, 0); m.up(); const gx = (m.way(0)[1]+m.way(1)[0])/2; if (m.way(1)[0]-m.way(0)[1] > 1.4) { m.at(gx, 0, m.z1-.05, Math.PI); K.greens(m, 3); m.up(); } }
    K.mat(m, (wa+wb)/2, -.62, Math.min(1.3, wb-wa)); K.camera(m, side === 'L' ? m.x1-.2 : m.x0+.2, m.h, zb+.3); K.cooler; m.on(opp, -.62, 0); K.cooler(m, 0, m.h-.42); m.up(); m.on('B', dx+(side === 'L' ? -.68 : .68), 0); m.up();
  }
};
