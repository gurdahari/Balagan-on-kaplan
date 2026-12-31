// Houses of the strip that are built by hand after photographs: white fronts with bands of windows, curved glass, balconies with clear rails, pavilions (places and floors in data/beach_houses.js).
// Every house is a few parts; a part is a ring of corners and a pile of floors. Edges named in `e` are the front and get the floors as they are, the others get plain walls or walls with windows.
import { THREE, Geo, std } from '../render/shared.js';
import { hash } from '../core/util.js';
import { uv2map } from '../../data/beach.js';
const PL = 62, CO = 8, WD = 12, HE = 21, WHITE = [.87,.86,.83], INK = [.05,.052,.055], AXIS = Math.atan2(-.30650, .95186);
const at = (u, v) => { const [x, y] = uv2map(u, v); return [x, -y]; }, area = r => r.reduce((s, a, i) => { const b = r[(i+1)%r.length]; return s+a[0]*b[1]-b[0]*a[1]; }, 0)/2;
/** clear glass of railings; light that falls out of the windows by night */
export const clearMat = () => std({ vertexColors:true, transparent:true, opacity:.24, depthWrite:false, side:THREE.DoubleSide, roughness:.05 }, { key:'beachclear' });
/** panes: the room behind them (lamps, back wall, floor) under the sky they mirror; colour = light in the room, a number of the room, height of the pane / 8, uv = metres along and up */
export const paneMat = () => std({ vertexColors:true, roughness:.07 }, { key:'beachpane', vs:'varying vec2 vL;', vmain:'vL=uv;', fs:'varying vec2 vL; vec3 gG=vec3(0.);', map:`{ vec3 wp=cameraPosition-vViewPosition*mat3(viewMatrix),I=normalize(wp-cameraPosition),N=normalize(vNormal)*mat3(viewMatrix),S=normalize(vec3(N.z,0.,-N.x)); float lit=vColor.r,sd=floor(vColor.g*255.+.5),H=max(.3,vColor.b*8.),dx=dot(I,S),dz=max(.03,-dot(I,N)),dist=length(vViewPosition),fine=smoothstep(70.,22.,dist);
 float D=4.6,tb=D/dz,tc=I.y>.001?(H+.25-vL.y)/I.y:1e3,tf=I.y<-.001?(vL.y+.12)/-I.y:1e3,t=min(tb,min(tc,tf)); vec2 q=vec2(vL.x+dx*t+sd*3.7,vL.y+I.y*t); float w=dz*t; vec3 c;
 if(t==tb){ vec2 e=vec2(q.x/1.35,q.y/.52),f=fract(e); float r=fract(sin(dot(floor(e),vec2(12.99,78.23)))*43758.5); c=vec3(.33,.28,.23)*mix(1.,.75+.5*r,step(.06,f.x)*step(.10,f.y)*step(.45,r)*fine)*(.7+.3*smoothstep(0.,1.1,q.y)); }
 else if(t==tc){ vec2 f=fract(vec2(q.x/1.7,w/1.5))-.5; c=vec3(.34,.32,.29)+vec3(9.,6.4,3.8)*min(1.,lit*1.6)*smoothstep(.16,.09,length(f*vec2(1.7,1.5)))*fine; } else c=vec3(.16,.12,.09)*(.7+.6*step(.5,fract(q.x/1.1+floor(w/1.1)*.5)));
 vec3 day=vec3(.10)*(1.-uNight)*uAmb,warm=vec3(1.,.74,.46)*lit*(.10+.62*uNight); c*=(day+warm)*mix(1.,.55,w/D); vec3 R=reflect(I,N); float up=R.y,sk=.05+.09*vnoise(vec2(atan(R.x,R.z)*9.,3.)); vec3 sky=mix(uFogCol,uFogCol*vec3(.50,.66,.92),smoothstep(0.,.65,up)); sky=mix(sky,uFogCol*1.12,.55*smoothstep(.45,.75,vnoise(R.xz/max(.12,up)*1.3+7.))*smoothstep(.02,.2,up)); sky=mix(uFogCol*.20,sky,smoothstep(sk-.02,sk+.03,up));
 float fr=.13+.87*pow(1.-clamp(dz,0.,1.),4.); gG=mix(c,sky*.92,fr); diffuseColor=vec4(vec3(.012),1.); }`, emissive:'totalEmissiveRadiance+=gG;' });
const up = (g, a, b, c, col, l, down) => { const n = (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]); (n > 0) !== !!down ? g.tri(a, b, c, col, l) : g.tri(a, c, b, col, l); }, flat = (g, q, col, l, down) => { up(g, q[0], q[1], q[2], col, l, down); up(g, q[0], q[2], q[3], col, l, down); };
/** outward shift at every corner of a ring that runs anticlockwise (u to the right, v up) */
const shifts = r => { const n = r.length, out = i => { const a = r[(i+n)%n], b = r[(i+1)%n], L = Math.hypot(b[0]-a[0], b[1]-a[1]) || 1; return [(b[1]-a[1])/L, -(b[0]-a[0])/L]; }; return r.map((_, i) => { const a = out(i-1+n), b = out(i), m = Math.max(.5, 1+a[0]*b[0]+a[1]*b[1]); return [(a[0]+b[0])/m, (a[1]+b[1])/m]; }); };
class Seg {
  constructor(B, r, N, i, on) { const n = r.length, j = (i+1)%n; this.B = B; this.a = r[i]; this.b = r[j]; this.p = N[i]; this.q0 = N[j]; this.L = Math.hypot(this.b[0]-this.a[0], this.b[1]-this.a[1]); this.first = !on((i+n-1)%n); this.last = !on(j); this.yaw = AXIS+Math.atan2(this.b[1]-this.a[1], this.b[0]-this.a[0]); this.i = i; }
  pt(t, o, y) { const k = t/this.L, u0 = this.a[0]+this.p[0]*o, v0 = this.a[1]+this.p[1]*o, u1 = this.b[0]+this.q0[0]*o, v1 = this.b[1]+this.q0[1]*o, [x, z] = at(u0+(u1-u0)*k, v0+(v1-v0)*k); return [x, y, z]; }
  q(g, t0, t1, y0, y1, o, c, l, uv) { g.quad(this.pt(t0, o, y0), this.pt(t1, o, y0), this.pt(t1, o, y1), this.pt(t0, o, y1), c, l, uv || [0, 0, Math.max(.01, t1-t0), Math.max(.01, y1-y0)]); }
  h(t0, t1, o0, o1, y, c, l, down) { flat(this.B.G, [this.pt(t0, o0, y), this.pt(t1, o0, y), this.pt(t1, o1, y), this.pt(t0, o1, y)], c, l, down); }
  jamb(t, o0, o1, y0, y1, c, l, back) { const q = [this.pt(t, o0, y0), this.pt(t, o1, y0), this.pt(t, o1, y1), this.pt(t, o0, y1)]; if (back) q.reverse(); this.B.G.quad(...q, c, l); }
  post(t, o, y, h, w, d, c, l = PL) { const p = this.pt(t, o, y); this.B.G.box(p[0], y, p[2], w, h, d, c, l, this.yaw, 15); }
  bar(t0, t1, o, y, r, c) { this.B.G.bar(this.pt(t0, o, y), this.pt(t1, o, y), r, c, PL, 4); }
  /** a pane; lit 0..1 = how bright the room behind it is */
  pane(t0, t1, y0, y1, o, lit = 0) { this.q(this.B.P ||= new Geo(), t0, t1, y0, y1, o, [lit, ((this.i*37+Math.round(y0*7))%200+20)/255, Math.min(1, (y1-y0)/8)], 0, [t0, 0, t1, y1-y0]); }
  /** which way the wall looks */
  get face() { const { a, b, L } = this, m = [(a[0]+b[0])/2, (a[1]+b[1])/2], p = at(...m), q = at(m[0]+(b[1]-a[1])/L, m[1]-(b[0]-a[0])/L); return Math.atan2(q[0]-p[0], q[1]-p[1]); }
}
/** floors of a front: (segment, height of its foot, height, options, colour of the wall) */
const FLOOR = {
  wall(s, y, h, o, c) { s.q(s.B.G, 0, s.L, y, y+h, 0, o.c || c, o.l || PL); },
  band(s, y, h, o, c) {
    const G = s.B.G, lo = o.lo ?? .85, hi = o.hi ?? h-.70, m0 = s.first ? o.m ?? .6 : 0, m1 = s.last ? o.m ?? .6 : 0, d = o.d ?? .26, a = m0, b = s.L-m1, f = o.f || [.80,.80,.78]; s.q(G, 0, s.L, y, y+lo, 0, c, PL); s.q(G, 0, s.L, y+hi, y+h, 0, c, PL); if (m0) { s.q(G, 0, a, y+lo, y+hi, 0, c, PL); s.jamb(a, 0, -d, y+lo, y+hi, c, PL); } if (m1) { s.q(G, b, s.L, y+lo, y+hi, 0, c, PL); s.jamb(b, 0, -d, y+lo, y+hi, c, PL, true); }
    s.h(a, b, -d, 0, y+lo, c, PL); s.h(a, b, -d, 0, y+hi, c.map(v => v*.8), PL, true); s.pane(a, b, y+lo, y+hi, -d, o.lit ?? .5); const n = Math.max(1, Math.round((b-a)/(o.w ?? 2.4))); for (let k = m0 ? 0 : 1; k <= (m1 ? n : n-1); k++) s.post(a+(b-a)*k/n, -d+.04, y+lo, hi-lo, .07, .08, f); if (o.shade) for (let k = 0; k < n; k++) if (hash(s.i, k, 5) < .8) s.q(G, a+(b-a)*k/n+.05, a+(b-a)*(k+1)/n-.05, y+hi-(hi-lo)*(.25+.35*hash(s.i, k)), y+hi, -d+.03, [.62,.74,.76], PL);
  },
  shop(s, y, h, o, c) {
    const G = s.B.G, hi = h-(o.top ?? .5), f = o.f || INK; s.pane(0, s.L, y+.14, y+hi, -.12, o.lit ?? .9); s.q(G, 0, s.L, y, y+.14, -.08, f, PL); s.q(G, 0, s.L, y+hi, y+h, 0, o.c || c, PL); s.h(0, s.L, -.12, 0, y+hi, f, PL, true); const n = Math.max(1, Math.round(s.L/(o.w ?? 2.2))); for (let k = 0; k <= n; k++) if (k && k < n || s.first || s.last) s.post(Math.min(s.L-.04, Math.max(.04, s.L*k/n)), -.07, y, hi, .08, .10, f);
    if (o.door && s.i === o.door[0]) { const t = o.door[1]; s.post(t+.55, -.05, y+.06, 2.25, .06, .08, f); s.q(G, t, t+1.1, y+2.25, y+2.34, -.03, f, PL); s.post(t+.42, .03, y+.85, .5, .03, .04, [.72,.73,.74]); }
  },
  belt(s, y, h, o, c) { const G = s.B.G, d = o.d ?? .24, k = o.c || c; s.q(G, 0, s.L, y, y+h, d, k, PL); s.h(0, s.L, -.1, d, y+h, k, PL); s.h(0, s.L, -.1, d, y, k.map(v => v*.75), PL, true); if (s.first) s.jamb(0, -.1, d, y, y+h, k, PL, false); if (s.last) s.jamb(s.L, -.1, d, y, y+h, k, PL, true); },
  balc(s, y, h, o, c) {
    const G = s.B.G, d = o.d ?? 1.35, th = o.th ?? .32, k = o.c || c; s.q(G, 0, s.L, y, y+th, d, k, PL); s.h(0, s.L, -.05, d, y+th, [.60,.58,.54], CO); s.h(0, s.L, -.05, d, y, k.map(v => v*.82), PL, true); if (s.first) s.jamb(0, -.05, d, y, y+th, k, PL); if (s.last) s.jamb(s.L, -.05, d, y, y+th, k, PL, true);
    const A = s.B.A ||= new Geo(), tint = [.70,.86,.88]; s.q(A, 0, s.L, y+th, y+th+.98, d-.08, tint, 0); s.bar(0, s.L, d-.08, y+th+1.0, .025, [.72,.73,.74]); for (const [e, t] of [[s.first, 0], [s.last, s.L]]) if (e) A.quad(s.pt(t, 0, y+th), s.pt(t, d-.08, y+th), s.pt(t, d-.08, y+th+.98), s.pt(t, 0, y+th+.98), tint, 0);
    s.pane(0, s.L, y+th, y+h, -.05, (o.lit ?? .45)*(hash(s.i, y) < .7 ? 1 : .15)); const n = Math.max(1, Math.round(s.L/(o.w ?? 1.9))); for (let i = 0; i <= n; i++) if (i && i < n || s.first || s.last) s.post(Math.min(s.L-.04, Math.max(.04, s.L*i/n)), 0, y+th, h-th, .07, .09, o.f || [.20,.21,.22]);
  },
  grid(s, y, h, o) { const f = o.f || [.86,.86,.84], n = Math.max(1, Math.round(s.L/(o.w ?? 1.55))); s.pane(0, s.L, y, y+h, -.10, o.lit ?? .35); for (let k = 0; k <= n; k++) s.post(Math.min(s.L-.05, Math.max(.05, s.L*k/n)), -.04, y, h, .09, .14, f); for (const e of [.04, .52, .97]) { const a = s.pt(s.L/2, -.03, y+h*e); s.B.G.box(a[0], a[1], a[2], s.L, .08, .12, f, PL, s.yaw); } },
  wins(s, y, h, o, c) { s.q(s.B.G, 0, s.L, y, y+h, 0, c, PL); const n = Math.floor(s.L/3); for (let k = 0; k < n; k++) { const t = s.L*(k+.5)/n, K = t/s.L; if (s.B.y(s.a[0]+(s.b[0]-s.a[0])*K, s.a[1]+(s.b[1]-s.a[1])*K)[1] > y+.5) continue; s.pane(t-.75, t+.75, y+.9, y+Math.min(h-.4, 2.3), .015, hash(s.i, k, y) < .4 ? .5 : 0); } },
};
/** boxes that carry and stop: strips along v */
function hard(B, r, y0, y1) { if (r.length === 4) { const [a, b, c, d] = r, m = [(a[0]+b[0]+c[0]+d[0])/4, (a[1]+b[1]+c[1]+d[1])/4], [x, z] = at(...m); B.box([x, (y0+y1)/2, z], Math.hypot(b[0]-a[0], b[1]-a[1])/2, (y1-y0)/2, Math.hypot(c[0]-b[0], c[1]-b[1])/2, AXIS+Math.atan2(b[1]-a[1], b[0]-a[0])); return; } const V = r.map(p => p[1]), v0 = Math.min(...V), v1 = Math.max(...V), n = Math.ceil((v1-v0)/1.2), h = (v1-v0)/n; for (let i = 0; i < n; i++) { const v = v0+(i+.5)*h, X = []; r.forEach((a, j) => { const b = r[(j+1)%r.length]; if ((a[1] > v) !== (b[1] > v)) X.push(a[0]+(b[0]-a[0])*(v-a[1])/(b[1]-a[1])); }); X.sort((a, b) => a-b); for (let j = 0; j+1 < X.length; j += 2) { const [x, z] = at((X[j]+X[j+1])/2, v); B.box([x, (y0+y1)/2, z], (X[j+1]-X[j])/2, (y1-y0)/2, h/2); } } }
/** one house; B = a Build of world/beach.js */
export function house(B, H) {
  const base = H.y ?? Math.min(...H.parts[0].r.map(p => B.y(...p)[1])), ends = [];
  for (const P of H.parts) {
    const r = area(P.r) > 0 ? P.r : [...P.r].reverse(), n = r.length, N = shifts(r), y0 = base+(P.y || 0), c = P.c || H.c || WHITE, E = P.e || [], on = i => E.includes(i), segs = r.map((_, i) => new Seg(B, r, N, i, on(i) ? on : () => false)); let y = y0;
    for (const s of segs) if (!(P.y > 2)) s.q(B.G, 0, s.L, y0-1.6, y0, 0, H.foot || [.42,.41,.39], CO);
    for (const [k, h, o = {}] of P.f) { for (const s of segs) if (on(s.i)) FLOOR[k](s, y, h, o, c); else FLOOR[k === 'belt' ? 'wall' : P.side || 'wall'](s, y, h, {}, P.c2 || c); y += h; }
    const top = y, R = P.roof || {}, V = r.map(p => new THREE.Vector2(p[0], p[1])); for (const t of THREE.ShapeUtils.triangulateShape(V, [])) up(B.G, ...t.map(i => { const [x, z] = at(...r[i]); return [x, top-.01, z]; }), R.c || [.60,.59,.56], R.l || CO);
    if (R.ribs) { const [a, b, d, e] = r, m = R.ribs; for (let i = 0; i < m; i += 2) { const f = t => [[a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t], [e[0]+(d[0]-e[0])*t, e[1]+(d[1]-e[1])*t]], [p, q] = f(i/m), [s, t] = f((i+1)/m); flat(B.G, [p, s, t, q].map(w => { const [x, z] = at(...w); return [x, top+.02, z]; }), (R.c || [.6,.6,.5]).map(v => v*.80), PL); } }
    const rail = R.rail, open = R.open || []; for (const s of segs) { if (open.includes(s.i)) continue; if (rail === 'glass') { s.q(B.A ||= new Geo(), 0, s.L, top, top+1.05, -.10, [.70,.86,.88], 0); s.bar(0, s.L, -.10, top+1.07, .025, [.72,.73,.74]); } else if (rail !== 'none') { const h = R.h ?? .45; s.q(B.G, 0, s.L, top, top+h, 0, c, PL); s.h(0, s.L, -.2, 0, top+h, c, PL); B.G.quad(s.pt(s.L, -.2, top), s.pt(0, -.2, top), s.pt(0, -.2, top+h), s.pt(s.L, -.2, top+h), c.map(v => v*.9), PL); } if (rail === 'glass' || rail !== 'none') { const p = s.pt(s.L/2, -.1, 0); B.box([p[0], top+.5, p[2]], s.L/2, .5, .1, s.yaw); } }
    hard(B, r, y0-1, top); ends.push({ segs, y0, top });
  }
  // flat things on the roofs: lawn, water, boards
  for (const [k, r, y] of H.flat || []) {
    if (k === 'boards' || k === 'yard') { const [a, , c] = r, n = Math.ceil((c[0]-a[0])/1.5), m = Math.ceil((c[1]-a[1])/1.5), P = (i, j) => B.y(a[0]+(c[0]-a[0])*i/n, a[1]+(c[1]-a[1])*j/m, y); for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) flat(B.G, [P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)], k === 'yard' ? [.62,.61,.58] : [.22,.16,.12], k === 'yard' ? CO : WD); continue; }
    const q = r.map(p => { const [x, z] = at(...p); return [x, base+y, z]; }); if (k === 'pool') { const W = B.W ||= new Geo(), o = W.count; q.forEach((p, i) => W.v(p[0], p[1], p[2], 0, 1, 0, 500+r[i][0], r[i][1], [0,0,0], 0)); const f = (q[1][2]-q[0][2])*(q[2][0]-q[0][0])-(q[1][0]-q[0][0])*(q[2][2]-q[0][2]) > 0; W.i.push(...(f ? [o,o+1,o+2,o,o+2,o+3] : [o,o+2,o+1,o,o+3,o+2])); } else flat(B.G, q, ...{ lawn:[[.15,.42,.12], HE], deck:[[.34,.24,.17], WD], tile:[[.74,.72,.66], CO], dark:[[.16,.16,.165], CO] }[k]); }
  // awnings: from the wall down to the front, with a hem
  for (const [p, i, t0, t1, y, d, c, c2] of H.awn || []) { const s = ends[p].segs[i], Y = base+y, n = Math.max(1, Math.round((t1-t0)/.42)), G = B.G; for (let k = 0; k < n; k++) { const a = t0+(t1-t0)*k/n, b = t0+(t1-t0)*(k+1)/n, m = c2 && k%2 ? c2 : c; G.quad(s.pt(a, d, Y-.55), s.pt(b, d, Y-.55), s.pt(b, .02, Y), s.pt(a, .02, Y), m, PL); G.quad(s.pt(b, d, Y-.57), s.pt(a, d, Y-.57), s.pt(a, .02, Y-.02), s.pt(b, .02, Y-.02), m.map(v => v*.6), PL); s.q(G, a, b, Y-.78, Y-.55, d, m, PL); } for (const t of [t0+.05, t1-.05]) G.bar(s.pt(t, .02, Y-.05), s.pt(t, d, Y-.55), .02, [.7,.7,.7], PL, 4); }
  if (B.S) for (const [p, i, t, y, k, a, ...o] of H.signs || []) {
    const s = ends[p].segs[i], L = s.L, off = o.at(-1)?.d ?? .06, Y = base+y, c = s.pt(t, off, Y), yaw = s.face, W = [c[0], Y, c[2], yaw, 0]; if (k === 'board') B.S.board(c[0], Y, c[2], yaw, a, o[0], .06, o[1], o[2] ?? 1); else if (k === 'logo') B.S.logo(W, a, 0, 0, o[0], o[1] ?? 9, o[2] ?? 4, [1,1,1]); else B.S.text(W, k, a, 0, 0, o[0], o[1] ?? L, o[2], o[3] ?? 1);
  }
}
