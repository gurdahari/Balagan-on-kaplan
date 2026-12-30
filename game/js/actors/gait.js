// Motions that grow out of others while the game loads: a clip of the pack and a row of numbers (game/data/gaits.js) make another way to walk, run, stand or sit, or the mirror image. Nothing to download, no work per frame.
import { ROWS, MIRRORS } from '../../data/gaits.js';
const { sin, cos, abs, min, max, sqrt, atan2, hypot, PI } = Math, RAD = PI/180, TAU = 2*PI, NB = 23, NQ = NB*4, PELVIS = 1, CHEST = 4;
const LEG = [[15,16,17,18,1], [19,20,21,22,-1]], ARM = [[7,8,9,10,1], [11,12,13,14,-1]];                             // left, right; +x is the left of a person, +z where he looks
const qm = (a, b) => [a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1], a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0], a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3], a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]], cj = a => [-a[0],-a[1],-a[2],a[3]];
const rv = v => { const a = hypot(v[0], v[1], v[2]), s = a < 1e-6 ? .5 : sin(a/2)/a; return [v[0]*s, v[1]*s, v[2]*s, cos(a/2)]; }, lg = q => { const s = q[3] < 0 ? -1 : 1, v = hypot(q[0], q[1], q[2]), k = v < 1e-7 ? 2*s : 2*atan2(v, q[3]*s)/v*s; return [q[0]*k, q[1]*k, q[2]*k]; };
const tr = (q, v) => { const [x,y,z,w] = q, a = 2*(y*v[2]-z*v[1]), b = 2*(z*v[0]-x*v[2]), c = 2*(x*v[1]-y*v[0]); return [v[0]+w*a+y*c-z*b, v[1]+w*b+z*a-x*c, v[2]+w*c+x*b-y*a]; };
const ad = (a, b, k = 1) => [a[0]+b[0]*k, a[1]+b[1]*k, a[2]+b[2]*k], dt = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2], cr = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]], ln = a => hypot(a[0], a[1], a[2]), un = a => { const l = ln(a) || 1; return [a[0]/l, a[1]/l, a[2]/l]; }, pp = (a, d) => ad(a, d, -dt(a, d));
const arc = (a, b) => { const c = cr(a, b), d = dt(a, b); if (d < -.9999) return [1,0,0,0]; const l = 1/hypot(c[0], c[1], c[2], 1+d); return [c[0]*l, c[1]*l, c[2]*l, (1+d)*l]; };
/** the turn that brings direction d0 with its elbow or knee side p0 to d1 with p1 */
const bring = (d0, p0, d1, p1) => { const q = arc(d0, d1), a = un(pp(tr(q, p0), d1)), b = un(pp(p1, d1)), t = atan2(dt(cr(a, b), d1), dt(a, b)); return qm(rv([d1[0]*t, d1[1]*t, d1[2]*t]), q); };
const ease = x => x*x*(3-2*x), key = (K, t, i) => { let a = K[0]; for (const b of K) { if (b[0] >= t) return a[0] === b[0] ? b[i] : a[i]+(b[i]-a[i])*ease((t-a[0])/(b[0]-a[0])); a = b; } return a[i]; };
const rest = sk => sk.rs ||= { R:Array.from({ length:NB }, (_, b) => qa(sk.bind, b)), X:Array.from({ length:NB }, (_, b) => xa(sk.bind, b)) };
// poses are flat: 4 numbers a bone for local turns, 7 for globals (turn, place)
const qa = (G, b) => { const o = b*7; return [G[o], G[o+1], G[o+2], G[o+3]]; }, xa = (G, b) => { const o = b*7+4; return [G[o], G[o+1], G[o+2]]; }, qs = (G, b, q) => { const o = b*7; G[o] = q[0]; G[o+1] = q[1]; G[o+2] = q[2]; G[o+3] = q[3]; }, ql = (T, b) => { const o = b*4; return [T[o], T[o+1], T[o+2], T[o+3]]; }, qp = (T, b, q) => { const o = b*4; T[o] = q[0]; T[o+1] = q[1]; T[o+2] = q[2]; T[o+3] = q[3]; };
const unit = T => { for (let k = 0; k < NQ; k += 4) { const l = 1/(hypot(T[k], T[k+1], T[k+2], T[k+3]) || 1); T[k] *= l; T[k+1] *= l; T[k+2] *= l; T[k+3] *= l; } return T; };
/** the pose around which a motion swings */
export const middle = (L, b) => { if (b.mean) return b.mean; const T = TA, S = new Float64Array(NQ+3), n = 24; for (let i = 0; i < n; i++) { L.sample(b, b.dur*i/n, T); for (let k = 0; k < NQ; k += 4) { const s = S[k]*T[k]+S[k+1]*T[k+1]+S[k+2]*T[k+2]+S[k+3]*T[k+3] < 0 ? -1 : 1; for (let j = 0; j < 4; j++) S[k+j] += T[k+j]*s; } for (let j = 0; j < 3; j++) S[NQ+j] += T[NQ+j]/n; } for (let k = 0; k < NQ; k += 4) { const l = 1/(hypot(S[k], S[k+1], S[k+2], S[k+3]) || 1); for (let j = 0; j < 4; j++) S[k+j] *= l; } return b.mean = Float32Array.from(S); };
/** 1 at c, 0 at c-w and c+w, in cycles */
const bump = (f, c, w) => { let d = (f-c)%1; if (d > .5) d--; if (d < -.5) d++; d = abs(d)/w; return d < 1 ? .5+.5*cos(PI*d) : 0; };
/** adds the new motions to the list of clips; `at` = first free frame. Returns the first frame after them */
export function plan(L, at) {
  const add = (name, base, o, sex) => { const go = base.speed > .05, bc = base.cyc || 1, cy = go ? o.n || 1 : 1, rate = o.rate || 1, one = base.dur/bc/rate, dur = one*(go ? cy : o.rep || 1), fps = o.mir ? base.fps*rate : o.fps && !go ? o.fps : go ? Math.round(24/one) > 36 ? 32 : 24/one : min(base.fps, 10), n = o.mir ? base.frames-1 : max(4, Math.round(dur*fps)), c = { ...(o.mir ? other(base, o.mir) : {}), name, sex, start:at, frames:n+1, fps:n/dur, loop:base.loop, speed:(base.speed || 0)*(o.step ?? 1)*rate, base, row:o, sk:L.skel[sex] || base.sk, mean:null }; if (cy > 1) c.cyc = cy; c.dur = n/c.fps; at += n+1; (L.by[name] ||= {})[sex] = c; L.list.push(c); };
  for (const name in ROWS) { const o = ROWS[name]; for (const sex of o.sex || 'mf') { const b = L.get(Array.isArray(o.c) ? o.c[sex === 'f' ? 1 : 0] : o.c || 'walk_neutral_1', sex); if (b && b.name !== name) add(name, b, sex === 'f' && o.f ? { ...o, ...o.f } : o, sex); } }
  for (const [name, from, rate] of MIRRORS) { const e = L.by[from]; if (e && !L.by[name]) for (const sex in e) add(name, e[sex], { mir:rate ? 2 : 1, rate }, sex); }
  return at;
}
/** what the game knows about a clip, seen in the mirror (1) or backwards (2) */
const other = (b, m) => { const o = { ...b }, T = b.dur, e = b.path?.at(-1); for (const k of ['prop','props','hit','to','mate','base','row','ready','mean','busy']) delete o[k]; if (m === 1) { if (o.move) o.move = [-o.move[0], o.move[1], o.move[2]]; if (o.path) o.path = o.path.map(([t,x,z]) => [t,-x,z]); if (o.turn) o.turn = o.turn.map(([t,d]) => [t,-d]); if (o.side) o.side = -o.side; } else { if (o.move) o.move = o.move.map(v => -v); if (o.path) o.path = o.path.map(([t,x,z]) => [T-t,x-e[1],z-e[2]]).reverse(); if (o.climb) o.climb = -o.climb; } return o; };
/** left becomes right */
const SWAP = Array.from({ length:NB }, (_, b) => b < 7 ? b : b < 11 ? b+4 : b < 15 ? b-4 : b < 19 ? b+4 : b-4), T = new Float32Array(NQ+3), TA = new Float32Array(NQ+3), G0 = new Float32Array(NB*7), GM = new Float32Array(NB*7), OF = [0,0,0], HELP = { sin, cos, TAU, ease };
/** globals and shift of the hips -> frame i of the new motion */
const put = (L, c, i, G, p) => { const par = c.sk.par, w = (c.start+i)*NQ, R = L.R, k1 = 1000/c.sk.scale; for (let b = 0; b < NB; b++) { const o = b*7, n = w+b*4; let x = G[o], y = G[o+1], z = G[o+2], q = G[o+3]; if (b) { const a = par[b]*7, X = -G[a], Y = -G[a+1], Z = -G[a+2], W = G[a+3], x1 = W*x+X*q+Y*z-Z*y, y1 = W*y-X*z+Y*q+Z*x, z1 = W*z+X*y-Y*x+Z*q; q = W*q-X*x-Y*y-Z*z; x = x1; y = y1; z = z1; } let l = 32767/(sqrt(x*x+y*y+z*z+q*q) || 1); if (i && R[n-NQ]*x+R[n-NQ+1]*y+R[n-NQ+2]*z+R[n-NQ+3]*q < 0) l = -l; R[n] = x*l; R[n+1] = y*l; R[n+2] = z*l; R[n+3] = q*l; } const s = (c.start+i)*3; for (let k = 0; k < 3; k++) L.P[s+k] = Math.round(p[k]*k1); };
function mirror(L, c) { const sk = c.sk, W = rest(sk), C = W.R.map(cj); for (let i = 0; i < c.frames; i++) { unit(L.sample(c.base, i/c.base.fps, T)); OF[0] = T[NQ]; OF[1] = T[NQ+1]; OF[2] = T[NQ+2]; sk.fk(T, OF, null, G0); for (let b = 0; b < NB; b++) { const q = qm(qa(G0, b), C[b]); qs(GM, SWAP[b], qm([q[0],-q[1],-q[2],q[3]], W.R[SWAP[b]])); } put(L, c, i, GM, [-T[NQ],T[NQ+1],T[NQ+2]]); } }
const backwards = (L, c) => { for (let i = 0, n = c.frames; i < n; i++) { const a = c.start+i, b = c.base.start+n-1-i; L.R.copyWithin(a*NQ, b*NQ, (b+1)*NQ); L.P.copyWithin(a*3, b*3, (b+1)*3); } };
/** fills the frames of one new motion */
export function make(L, c) {
  const o = c.row, sk = c.sk, b = c.base, n = c.frames-1; if (o.mir) return o.mir === 2 ? backwards(L, c) : mirror(L, c);
  const W = rest(sk), RT = sk.T, bone = k => [RT[k*3], RT[k*3+1], RT[k*3+2]], go = b.speed > .05, F = n/(c.cyc || 1), M = middle(L, b), S = [], step = o.step ?? 1, lift = o.lift ?? 1, sit = !!o.sit, arm = [].concat(o.arm ?? 1), ab = [].concat(o.ab || 0), elb = [].concat(o.elb || 0), fw = [].concat(o.fw || 0), stiff = o.stiff || [0,0], limp = o.limp || 0, fc = limp > 0 ? .8 : .3, sho = o.sho ?? 1, dt3 = v => sqrt(dt(v, v));
  const sole = LEG.map(([, , f, t]) => { const x = W.X[f], y = W.X[t], q = cj(W.R[f]); return [tr(q, [0,-x[1],-.058]), tr(q, [y[0]-x[0],-x[1],y[2]-x[2]]), tr(cj(W.R[t]), [0,-y[1],.068]), bone(t), cj(W.R[f]), qm(cj(W.R[f]), W.R[t])]; }), len = LEG.map(([, k, f]) => [dt3(bone(k)), dt3(bone(f))]), alen = ARM.map(([, , k, f]) => [dt3(bone(k)), dt3(bone(f))]);
  const low = (j, Rf, y, Rt) => { const s = sole[j]; return min(y+tr(Rf, s[0])[1], y+tr(Rf, s[1])[1], y+tr(Rf, s[3])[1]+tr(Rt, s[2])[1]); }, way = i => (o.weave || 0)*sin(TAU*i), A2 = o.arms && L.get(o.arms, c.sex), cm0 = cj(qm(ql(M, 0), ql(M, 1)));
  const grow = (k, f) => { if (f === 1) return; const m = ql(M, k), v = lg(qm(cj(m), ql(T, k))); qp(T, k, qm(m, rv([v[0]*f, v[1]*f, v[2]*f]))); }; let up = 0, uw = 0;
  for (let i = 0; i < n; i++) {
    const f = i/F, u = i/n; unit(go ? L.phase(b, f+abs(limp)/TAU*sin(TAU*(f-fc)), T) : L.sample(b, u*b.dur*(o.rep || 1), T)); const p = [T[NQ],T[NQ+1],T[NQ+2]]; sk.fk(T, p, null, G0);
    const ev = {}, tn = (k, x, y = 0, z = 0) => { const e = ev[k] ||= [0,0,0]; e[0] += x*RAD; e[1] += y*RAD; e[2] += z*RAD; }, on = limp ? bump(f, fc, .36)*abs(limp)/.35 : 0, sd = limp > 0 ? 1 : -1;
    // hips: how far they swing, and the chest stays quiet above them
    const gp = qa(G0, 1), d = lg(qm(gp, cm0)), e = [0, d[1]*((o.turn ?? 1)-1), d[2]*((o.hip ?? 1)-1)]; for (let j = 0; j < 2; j++) if (stiff[j]) { const h = G0[LEG[j][2]*7+5], sw = ease(min(1, max(0, (h-W.X[LEG[j][2]][1]-.03)/.06))); e[2] += LEG[j][4]*7*RAD*stiff[j]*sw; } qp(T, 1, qm(cj(ql(T, 0)), qm(rv(ad(d, e)), cj(cm0)))); ev[2] = [0, -e[1]*.8, -e[2]*.7];
    for (let k = 2; k < 5; k++) grow(k, sho); for (let j = 0; j < 2; j++) { grow(ARM[j][1], arm[j] ?? arm[0]); grow(ARM[j][2], arm[j] ?? arm[0]); }
    // back and head
    const lean = (o.lean || 0)+on*3, bend = o.bend || 0, side = (o.side || 0)-(o.roll || 0)*cos(TAU*(f-.3))*(go ? 1 : 0)+on*7*sd+(o.sway ? o.sway*sin(TAU*u*(o.sn || 1)) : 0), ly = o.look ? key(o.look, u, 1) : 0, lp = o.look ? key(o.look, u, 2) : 0, hd = (o.head || 0)-.8*(lean+bend)+lp+(o.nod || 0)*cos(TAU*f*2), yw = (o.yaw || 0)/3;
    tn(1, lean*.3); tn(2, lean*.4, yw, side/3); tn(3, lean*.3+bend*.35, yw, side/3); tn(4, bend*.65+(o.breath ? o.breath*sin(TAU*u*(o.bn || 2)) : 0), ly*.15+yw, side/3); tn(5, hd*.4, ly*.35, (o.tilt || 0)*.4-side*.3); tn(6, hd*.6, ly*.5, (o.tilt || 0)*.6-side*.3);
    for (let j = 0; j < 2; j++) { const g = ARM[j][4]; if (o.rnd || o.shr) tn(ARM[j][0], 0, -g*(o.rnd || 0), g*(o.shr || 0)); const a = ab[j] ?? ab[0], w = fw[j] ?? fw[0], l = elb[j] ?? elb[0]; if (a || w) tn(ARM[j][1], -w, 0, g*a); if (l) tn(ARM[j][2], -l); }
    p[1] = M[NQ+1]+(p[1]-M[NQ+1])*(o.bob ?? 1)+(o.py || 0); p[0] = M[NQ]+(p[0]-M[NQ])*(o.hip ?? 1)+(o.px || 0)+way(u)+(o.shift ? o.shift*sin(TAU*u*(o.sn || 1)) : 0); p[2] += o.pz || 0;
    if (A2) { L.sample(A2, u*A2.dur*max(1, Math.round(c.dur/A2.dur)), TA); for (let k = 28; k < 60; k++) T[k] = TA[k]; unit(T); }
    const E = []; for (const k in ev) E[k] = rv(ev[k]); const G = sk.fk(T, p, E, new Float32Array(NB*7)), foot = [];
    for (let j = 0; j < 2; j++) {
      const [th, kn, an, to, g] = LEG[j], a = xa(G0, an), h = xa(G0, th), kp = xa(G0, kn), Ra = qa(G0, an), Rt0 = qa(G0, to), fx = o.feet?.[j], h0 = low(j, Ra, a[1], Rt0), sw = ease(min(1, max(0, h0/.03))), st = stiff[j], dv = qm(Ra, sole[j][4]), D = lg(dv), pk = go ? step ** .8 : 1, tl = qm(cj(Ra), Rt0);
      let R = qm(rv([D[0]*pk+(fx?.[4] || 0)*RAD, D[1]*(fx ? 0 : 1)+(fx ? fx[3] : (o.out || 0))*g*RAD, D[2]*(fx ? 0 : 1)+(fx?.[5] || 0)*g*RAD]), W.R[an]), Rt = tl, x; if (pk !== 1) { const m = sole[j][5], v = lg(qm(cj(m), tl)); Rt = qm(m, rv([v[0]*pk, v[1]*pk, v[2]*pk])); } Rt = qm(R, Rt);
      if (fx) { x = [fx[0], fx[1], fx[2]]; if (fx[1] <= 0) x[1] = -low(j, R, 0, Rt); }
      else { let wx = 0; if (o.weave) { const s = f-(j ? .5 : 0), k = Math.floor(s), r = s-k, at = v => way((v+.28+(j ? .5 : 0))/(c.cyc || 1)); wx = r < .6 ? at(k) : at(k)+(at(k+1)-at(k))*ease((r-.6)/.4); } x = [a[0]+g*(o.wide || 0)+wx+g*.07*st*sw, 0, a[2]*step+(o.fz || 0)]; x[1] = h0*lift*(1-.55*st)-low(j, R, 0, Rt); }
      if (o.tap && j) { const k = max(0, sin(TAU*u*(o.tn || 8)))*o.tap; R = qm(rv([-k*RAD, 0, 0]), R); Rt = qm(R, tl); const l = low(j, R, x[1], Rt); if (l < 0) x[1] -= l; }
      const L0 = len[j][0]+len[j][1], ha = ad(a, h, -1), H = xa(G, th), dd = (x[0]-H[0])**2+(x[2]-H[2])**2; if (!sit) { const k = 1-sw, ext = min(.999, ln(ha)/L0); up += k*(x[1]+sqrt(max(.04, (ext*L0)**2-dd))-H[1]); uw += k; }
      const hk = ad(kp, h, -1), ph = un(ad(pp(hk, un(ha)), tr(dv, [0,0,1]), .02)); foot.push({ x, R, Rt, ph, L0, d0:un(hk), e0:un(ad(a, kp, -1)), Rh:qa(G0, th), Rk:qa(G0, kn) });
    }
    S.push({ G, foot, p, f, u, on });
  }
  const raise = sit ? 0 : up/(uw || 1)-(o.low || 0), ring = (A, fn) => A.map((_, i) => fn(A[(i+n-1)%n], A[i], A[(i+1)%n])), soft = (a, b, c) => (a+2*b+c)/4;
  const drop = ring(ring(ring(S.map(({ G, foot, on }) => { let r = on*.022; if (!sit) for (let j = 0; j < 2; j++) { const o = LEG[j][0]*7+4, x = foot[j].x; r = max(r, G[o+1]+raise-x[1]-sqrt(max(.04, (foot[j].L0*.995)**2-(x[0]-G[o])**2-(x[2]-G[o+2])**2))); } return r; }), max), soft), soft), surge = limp ? b.speed*b.dur/(b.cyc || 1)*step*abs(limp)/TAU : 0;
  for (let i = 0; i < n; i++) {
    const { G, foot, p, f, u } = S[i], dy = raise-drop[i], X = b => { const o = b*7+4; return [G[o], G[o+1]+dy, G[o+2]]; }; let knees;
    for (let j = 0; j < 2; j++) {
      const [th, kn, an, to, g] = LEG[j], { x, R:Rf, Rt, ph, d0, e0, Rh, Rk } = foot[j], H = X(th), [a, l] = len[j], fx = o.feet?.[j], yw = fx ? fx[3]*g : (o.out || 0)*g*.7, pole = o.knee?.[j] ? un(o.knee[j]) : yw ? tr(rv([0, yw*RAD, 0]), ph) : ph, v = ad(x, H, -1), D = min(ln(v), (a+l)*.9995), di = un(v), k = (a*a-l*l+D*D)/(2*D), K = ad(ad(H, di, k), un(pp(pole, di)), sqrt(max(0, a*a-k*k))), A = ad(H, di, D);
      qs(G, th, qm(bring(d0, ph, un(ad(K, H, -1)), pole), Rh)); qs(G, kn, qm(bring(e0, ph, un(ad(A, K, -1)), pole), Rk)); qs(G, an, Rf); qs(G, to, Rt); (knees ||= []).push(K);
    }
    for (let j = 0; j < 2; j++) { const h = o.hands?.[j]; if (!h) continue; let P = h.at, ax = h.ax, fd1 = h.fd; const g = ARM[j][4], [, ar, fo, ha] = ARM[j];
      if (h.fn) [P, ax = ax, fd1 = fd1] = h.fn({ ...HELP, f, u, len:c.speed*c.dur/(c.cyc || 1), knee:knees }); const on = h.on ?? 'hips', q = on === 'ground' ? null : on === 'chest' ? CHEST : on === 'head' ? 6 : PELVIS, dq = q && qm(qa(G, q), cj(W.R[q])); if (q && c.sex === 'f') P = [P[0]*.84, P[1]*.97, P[2]*.92]; const t = q ? ad(X(q), tr(dq, P)) : P, sh = X(ar), pole = un(q ? tr(dq, h.el || [g*.6,-.5,-.6]) : h.el || [g*.6,-.5,-.6]);
      const R0 = qa(G, ar), F0 = qa(G, fo), H0 = qa(G, ha), v0 = tr(R0, bone(fo)), v1 = tr(F0, bone(ha)), p0 = un(ad(pp(v0, un(ad(v0, v1))), [0,-.2,-1], .03)), [a, l] = alen[j], v = ad(t, sh, -1), D = min(ln(v), (a+l)*.998), di = un(v), k = (a*a-l*l+D*D)/(2*D), E = ad(ad(sh, di, k), un(pp(pole, di)), sqrt(max(0, a*a-k*k))), A = ad(sh, di, D), fd = un(ad(A, E, -1));
      qs(G, ar, qm(bring(un(v0), p0, un(ad(E, sh, -1)), pole), R0)); const tw = (h.tw || 0)*RAD, Bf = qm(rv([fd[0]*tw*.6, fd[1]*tw*.6, fd[2]*tw*.6]), bring(un(v1), p0, fd, pole)); qs(G, fo, qm(Bf, F0)); let Rh = qm(rv([fd[0]*tw*.4, fd[1]*tw*.4, fd[2]*tw*.4]), qm(Bf, H0));
      const to = v => un(q ? tr(dq, v) : v); if (ax || fd1) { const y = un(L.grip(c.sex, j)), z = un(pp([1,0,0], y)); if (fd1) { const d = to(fd1); Rh = qm(arc(tr(Rh, z), d), Rh); if (ax) Rh = qm(bring(d, tr(Rh, y), d, to(ax)), Rh); } else Rh = qm(arc(tr(Rh, y), to(ax)), Rh); } // the thing in the hand points where it should
      else if (h.wr) { const s = un(cr(fd, pole)), r = h.wr*RAD; Rh = qm(rv([s[0]*r, s[1]*r, s[2]*r]), Rh); } qs(G, ha, Rh); }
    put(L, c, i, G, [p[0], p[1]+dy, p[2]+surge*sin(TAU*(f-fc))]);
  }
  const w = c.start; for (let k = 0; k < NQ; k++) L.R[(w+n)*NQ+k] = L.R[w*NQ+k]; for (let k = 0; k < 3; k++) L.P[(w+n)*3+k] = L.P[w*3+k];
}
