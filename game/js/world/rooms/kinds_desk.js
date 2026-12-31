// Houses where people work: the lobby behind the glass doors and the floors one reaches with the lift. What is on which floor comes from firms.js, the furniture from kit_desk.js.
import { S } from './shape.js';
import * as K from './kits.js';
import { PI, calm, other, back, rows, hang, STYLE } from './lay.js';
import { CAB, liftcore, turnstiles, frontdesk, directory, letterboxes, glasswall, whiteboard, scribble, meeting, kitchenette, racks, booth, alarm, beanbag, pingpong, model, bigscreen } from './kit_desk.js';
import { work } from './firms.js';
import { BOARD } from '../../../data/desk.js';
import { hash, clamp } from '../../core/util.js';
const put = (m, side, c, f, out = 0) => m.put(() => { m.on(side, c, out); f(m); m.up(); });
/** looks of a lobby: towers and good houses, plain office houses, houses with flats */
const LOBBY = {
  tower:[{ floor:[S.marble,'#cfcbc2'], wall:[S.plaster,'#eeebe4'], back:[S.marble,'#b8b0a2'], ceil:[S.plaster,'#f2f0ea'], wood:'#8a6242', dark:'#26282b', accent:'#c8a25a' }, { floor:[S.terrazzo,'#a9a8a4'], wall:[S.concrete,'#c6c3bc'], back:[S.veneer,'#8a6242'], ceil:[S.concrete,'#b4b1aa'], wood:'#8a6242', dark:'#1e2022', accent:'#e0a02c' }, { floor:[S.stone,'#8d8a84'], wall:[S.plaster,'#e4e6e6'], back:[S.stone,'#6d6a66'], ceil:[S.panels,'#eff0ee'], wood:'#c9b08a', dark:'#2a2d31', accent:'#2f8a9a' }],
  office:[{ floor:[S.terrazzo,'#c4bfb2'], wall:[S.plaster,'#ece8de'], back:[S.tiles,'#7a9a94'], ceil:[S.panels,'#eeeeea'], wood:'#a87a4a', dark:'#3a3c40', accent:'#1f7a6a' }, { floor:[S.tiles,'#b9b5ac'], wall:[S.plaster,'#e6e2d8'], back:[S.stone,'#a89c88'], ceil:[S.plaster,'#eeebe3'], wood:'#8a6242', dark:'#2f3134', accent:'#b8502c' }, { floor:[S.terrazzo,'#d2cdc0'], wall:[S.plaster,'#f0eee8'], back:[S.panels,'#9a7a54'], ceil:[S.panels,'#f0f0ec'], wood:'#9a7a54', dark:'#33363a', accent:'#1f5fa8' }],
  flat:[{ floor:[S.terrazzo,'#cdc7ba'], wall:[S.plaster,'#f0ece2'], back:[S.stone,'#c9b99a'], ceil:[S.plaster,'#f2efe8'], wood:'#a87a4a', dark:'#4a4238', accent:'#8a6a48' }, { floor:[S.marble,'#d8d2c6'], wall:[S.plaster,'#e8ece8'], back:[S.veneer,'#a87a4a'], ceil:[S.plaster,'#f1f2ee'], wood:'#a87a4a', dark:'#3a3c3e', accent:'#4a7a5a' }],
};
/** entrance hall: guard, gate, lift, stairs, who is on which floor */
function *lobby(m) {
  const B = m.e.B, W = work(B), r = m.r, s = m.pick(LOBBY[W.type] || LOBBY.tower), zb = m.z0, side = calm(m), opp = other(side), X = back(side), xs = side === 'L' ? m.x0 : m.x1, xo = -xs, wide = m.w > 4.9, F = CAB.F; m.lampCol = [.80,.75,.66];
  m.shell({ floor:s.floor, wall:s.wall, ceil:s.ceil, skirt:s.dark, sides:{ B:s.back } }); yield; const H = m.h, zd = zb+F, deep = m.d-F;
  // light: a line over the way to the lift, small lamps beside it
  if (W.type === 'tower') { const n = Math.max(2, Math.round((m.d-F-1)/1.5)); for (const x of wide ? [-m.w*.28, 0, m.w*.28] : [0]) { m.g.use('#fff3df', S.glow, .5).box(x-.045, H-.012, zd+.4, x+.045, H, -.5, 'Y'); for (let i = 0; i < n; i++) m.lamp(x, H-.12, -.7-(i+.5)*(deep-1.1)/n, wide ? .72 : .95, 1); } } else rows(m, 2.6, 2.1, (x, z) => { if (z > zd+.2) K.panel(m, x, z, .58); }); yield;
  // lift: at the back, in the middle of a wide hall, else on the side of the guard
  const lx = wide ? (W.floors.length ? 0 : xs+X*1.05) : clamp(xs+X*1.02, m.x0+1.01, m.x1-1.01), CW = liftcore(m, lx, { wall:s.back, cab:s.wood }); yield; const free = [[m.x0, lx-CW], [lx+CW, m.x1]].filter(q => q[1]-q[0] > .98).sort((a, b) => (b[1]-b[0])-(a[1]-a[0]));
  if (free[0]) m.put(() => { m.on('B', free[0][0]+Math.min(.62, (free[0][1]-free[0][0])/2)+(free[0][1]-free[0][0] > 1.3 ? .1 : 0), 0); K.backdoor(m, 0, 'staff', { col:s.wood }); m.up(); }); const q = free[1] || (free[0] && free[0][1]-free[0][0] > 2.3 ? [free[0][0]+1.25, free[0][1]] : null); if (q) m.put(() => { m.on('B', q[1]-.62, 0); K.backdoor(m, 0, 'wc', { col:s.wood }); m.up(); }); yield;
  // the firms of the house, beside the lift or on the wall
  const rowsOf = W.floors.map(f => [f.n, (f.board || f.firm)[0], f.mark]).reverse(); let zList = 99; if (rowsOf.length) { let ok = wide && put(m, 'B', lx-1.9, m => directory(m, 0, 1.62, rowsOf)); if (!ok) for (const z of [zd+1.0, zd+1.7, -2.2]) { if (z < -.9 && put(m, opp, z, m => directory(m, 0, 1.62, rowsOf))) { ok = true; zList = z; break; } } } yield;
  if (W.guard && deep > 3.4) {
    const n = m.w < 3.4 ? 1 : m.w < 5.4 ? 2 : 3, zt = zd+1.75, gate = deep > 4.9 && m.put(() => turnstiles(m, m.x0, m.x1, zt, n)), z1 = gate ? zt+.75 : zd+1.5; yield; const L = clamp((wide ? m.w*.34 : 1.7), 1.5, 2.8), o = { col:s.wood, l:s.back[0] === S.veneer ? S.marble : S.veneer, top:'#dcd8ce', tint:[.10,.12,.17], sweets:true, clips:['guard_idle','phone_text','arms_crossed','idle_waiting'], name:W.name?.he };
    const zc = clamp((z1-1.3)/2, z1+L/2, -1.25-L/2); if (wide) m.put(() => frontdesk(m, xs+X*(L/2+.55), Math.min(-2.6, z1+1.35), 0, L, o)) || put(m, side, zc, m => frontdesk(m, 0, 1.15, 0, L, o)) || put(m, opp, zc, m => frontdesk(m, 0, 1.15, 0, Math.min(L, 1.6), o)); else for (const [z, l] of [[zc, L], [zc, 1.5], [zc+.25, 1.35], [zc-.25, 1.35]]) if (put(m, side, z, m => frontdesk(m, 0, 1.12, 0, l, o))) break; yield;
    if (gate) put(m, opp, Math.abs(zList-zd-.65) < .8 ? zList+.80 : zd+.62, m => alarm(m, 0));
  } else {
    for (const z of [-1.9, -2.6, zd+1.2]) if (put(m, side, z, m => letterboxes(m, 0, 5, 4, m.pick(['#8a8d90','#a8a49a','#5a5e62'])))) break; m.spot('till', lx, zd+.9, PI, { do:'board' }); put(m, opp, Math.abs(zList-zd-.65) < .8 ? zList+.80 : zd+.7, m => alarm(m, 0));
  } yield;
  // somewhere to wait, plants, pictures
  const seat = m.pick(['#2f4a4a','#7a5a42','#3a3f46','#a8502c']); if (wide || m.d > 8.5) for (const z of [-2.4, -3.4, -4.4]) { if (z < zd+2.6) break; if (put(m, opp, z, m => { K.sofa(m, wide ? 1.9 : 1.4, seat); }, .02)) { if (wide) m.put(() => { m.g.use(s.dark, S.metal).lathe(xo-X*1.35, 0, z, [[.26, 0], [.03, .03], [.03, .38]], 14); m.g.use('#d8d2c4', S.marble).lathe(xo-X*1.35, .38, z, [[.32, 0], [.32, .03], [.001, .031]], 20); m.hit(xo-X*1.35-.3, 0, z-.3, xo-X*1.35+.3, .42, z+.3, 'wood'); }); break; } }
  yield; for (const [sd, z] of [[opp, -1.0], [side, zd+.55], [opp, zd+.9]]) if (sd !== opp || Math.abs(z-zList) > .95) put(m, sd, z, m => K.plant(m, 0, .34, 1.55, m.pick(['#e6e0d4','#3a3c3f','#b8674a']))); if (m.h > 3) hang(m, opp, zd+2.5, -1.4, { step:2.2 }); m.on(side, -1.0, 0); K.clock(m, 0, Math.min(H-.5, 2.45), .19, 9.2); m.up(); const [wa, wb] = m.way(); K.mat(m, (wa+wb)/2, -.95, Math.min(1.7, wb-wa+.2), .9, '#2f3032'); K.camera(m, m.x0+.16, H, zd+.3); K.camera(m, m.x1-.16, H, -.6);
}
export const DESKS = { lobby };
