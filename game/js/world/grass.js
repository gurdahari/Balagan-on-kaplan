// Real grass on every lawn of the city: blades that stand up from the ground, lean, sway in the wind and give way to feet.
// Where it may grow is seen from above: the ground around the eye is drawn once into a small picture (kind of surface, height), again after a few metres. So every lawn has blades,
// also those of hand-made places, and none grows through a path, a wall or a bench. The blades themselves stand on a grid that moves along with the eye and are placed by the graphics card:
// rings of tufts, dense and small near the feet, wider and fewer further out, where the picture of the ground takes over (LAWN gives both the same colour).
import { THREE, U, GLSL_BASE, GLSL_CSM } from '../render/shared.js';
import { hash } from '../core/util.js';
/** colour and wear of a lawn at u = (x, -z) in metres; used by the ground (ground.js) and by the blades. xyz: colour against the brightness of the picture, w: bare soil */
export const LAWN = /* glsl */`vec4 lawn(vec2 u){ float a=fbm(u*.043),b=vnoise(u*.31),m=vnoise(u*1.3+5.),dry=smoothstep(.40,.78,fbm(u*.075+11.)*.72+m*.18+b*.14); return vec4(mix(vec3(.88,1.08,.42),vec3(1.34,1.14,.66),dry)*(.66+.34*a+.22*b+.30*m),smoothstep(.70,.86,b*.5+m*.3+a*.32)); }
`;
// per ring: metres between tufts, inner and outer radius, cards per tuft, height and width of a card in metres. A card carries a picture of a small tuft
const RINGS = {
  low:   [[.15, 0, 4.6, 5, .050, .105], [.30, 3.6, 13, 6, .060, .20]],
  medium:[[.13, 0, 6, 5, .050, .100], [.27, 4.8, 21, 6, .060, .19]],
  high:  [[.115, 0, 7.5, 6, .050, .095], [.24, 6, 24, 7, .060, .17], [.52, 21, 46, 8, .074, .36]],
  ultra: [[.10, 0, 9, 6, .050, .090], [.21, 7.5, 28, 7, .060, .16], [.46, 25, 60, 8, .074, .32]],
};
/** four small tufts side by side: blades that come out of one spot and spread, most are short, some bend over, some are dry; colour against the mean of the lawn (128 = the same) */
function blades() {
  const W = 512, H = 64, c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), R = i => hash(i*17+3, i*5+11); x.clearRect(0, 0, W, H);
  for (let k = 0; k < 4; k++) for (let i = 0; i < 17; i++) { const n = k*40+i, a = R(n)*2-1, X = k*128+64+a*30, top = X+a*24+(R(n+300)-.5)*26, h = H*(.36+.60*R(n+400)**1.2)*(1-.30*a*a), w = 3.4+2.6*R(n+800), f = .80+.42*R(n+1600), dry = R(n+2000) > .88, C = (dry ? [1.70, 1.30, 1.05] : [1+.24*(R(n+2400)-.5), 1, .9+.3*R(n+2800)]).map(v => v*f*122);
    const g = x.createLinearGradient(0, H, 0, H-h); g.addColorStop(0, `rgb(${C.map(v => Math.min(255, v*.84)|0)})`); g.addColorStop(1, `rgb(${C.map(v => Math.min(255, v*1.16)|0)})`); x.fillStyle = g; const T = Math.max(k*128+3, Math.min(k*128+125, top)), m = X+(T-X)*.32; x.beginPath(); x.moveTo(X-w/2, H+2); x.quadraticCurveTo(m-w*.45, H-h*.58, T, H-h); x.quadraticCurveTo(m+w*.45, H-h*.58, X+w/2, H+2); x.fill(); }
  // the colour of the blades goes on beyond their edges, so smaller copies do not get dark rims
  const d = x.getImageData(0, 0, W, H), D = d.data; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = (j*W+i)*4; if (D[o+3] < 250) { let r = 0, g = 0, b = 0, n = 0; for (let k = 1; k < 9 && n < 3; k++) for (const q of [-k, k]) { const e = (j*W+Math.min(W-1, Math.max(0, i+q)))*4; if (D[e+3] > 250) { r += D[e]; g += D[e+1]; b += D[e+2]; n++; } } if (n) { D[o] = r/n; D[o+1] = g/n; D[o+2] = b/n; } else { D[o] = 118; D[o+1] = 120; D[o+2] = 114; } } }
  const t = new THREE.DataTexture(new Uint8Array(D.buffer.slice(0)), W, H, THREE.RGBAFormat); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 2; t.needsUpdate = true; return t;
}
const VS = GLSL_BASE+GLSL_CSM+LAWN+/* glsl */`
uniform sampler2D uMask; uniform vec4 uMk; uniform vec4 uRg; uniform vec4 uBl; uniform vec2 uAt,uRes; uniform vec4 uFeet[4]; uniform float uGust; attribute vec3 aB; varying vec3 vC,vU;
float sunV(vec3 w){ vec3 c=(csmM[0]*vec4(w,1.)).xyz,q=abs(c-.5); if(max(q.x,q.y)<.485&&c.z<1.) return texture(csm0,c);
 #if CASCADES>1
 c=(csmM[1]*vec4(w,1.)).xyz; q=abs(c-.5); if(max(q.x,q.y)<.49&&c.z<1.) return texture(csm1,c);
 #endif
 return 1.; }
void main(){
  float n=uRg.y,id=float(gl_InstanceID); vec2 c=uAt+vec2(mod(id,n),floor(id/n)); vec3 h=hash32(c+.5); vec2 p=(c+.5+(h.xy-.5)*.98)*uRg.x,to=p-cameraPosition.xz; float D=length(to); gl_Position=vec4(2.,2.,2.,1.); vC=vU=vec3(0.);
  float k=smoothstep(uRg.w,uRg.w*.70,D+h.z*uRg.w*.12)*(uRg.z>0.?smoothstep(uRg.z*.82,uRg.z*1.05,D+(h.x-.5)*.6):1.); if(k<.03) return;
  vec3 bh=hash32(c*7.31+aB.x*3.7+1.7); float a=bh.x*6.2832; vec2 dir=vec2(cos(a),sin(a)); p+=vec2(cos(a*2.3+4.),sin(a*2.3+4.))*uRg.x*.52*sqrt(bh.y);
  vec4 m=textureLod(uMask,vec2(p.x-uMk.x,uMk.y-p.y)*uMk.z+.5,0.); if(m.r<.3) return; vec2 u=vec2(p.x,-p.y); vec4 L=lawn(u); float soil=smoothstep(.95,.62,m.r);
  if(h.y<max(L.w*.92,soil*.90)) return;
  float tall=.62+.75*bh.z+.55*smoothstep(.55,.85,vnoise(u*.55+9.))+soil*.6,H=uBl.x*tall*k*(1.-.35*L.w),t=aB.z; vec3 w=vec3(p.x,m.g+uMk.w-.012,p.y);
  float fl=0.; vec2 ps=vec2(0.); for(int i=0;i<4;i++){ vec2 q=p-uFeet[i].xy; float l=length(q),f=(1.-smoothstep(uFeet[i].z*.35,uFeet[i].z,l))*uFeet[i].w; fl=max(fl,f); ps+=q/max(l,.02)*f; } H*=1.-.72*fl;
  float g=(.35+.65*uGust)*(.55+.45*vnoise(p*.10-uTime*vec2(.9,.35))),sw=(sin(uTime*2.1+dot(p,vec2(1.3,.8)))+.5*sin(uTime*4.3+dot(p,vec2(-2.1,2.7))+h.x*4.))*g; vec2 ln=dir*(.25+.75*bh.y)*.62+vec2(.8,.35)*sw*.24+ps*1.1;
  // a card stands across its tuft, leans over and turns a little towards the eye the further away it is
  vec3 V=normalize(cameraPosition-w); vec2 sd=normalize(vec2(-V.z,V.x)*(.25+smoothstep(2.,9.,D))+dir*1.1*(1.-.7*smoothstep(3.,9.,D))); ln+=vec2(-sd.y,sd.x)*(bh.y-.5)*1.5; w.xz+=ln*H*t+sd*(aB.y-.5)*uBl.y*(.8+.4*bh.z); w.y+=H*t*(1.-.24*min(dot(ln,ln),1.4));
  vU=vec3((floor(bh.x*3.999)+(bh.z>.5?aB.y:1.-aB.y)*.96+.02)*.25,t,D);
  vec3 N=normalize(vec3(ln.x*-.45,1.,ln.y*-.45)+V*.10); float sh=sunV(vec3(p.x,w.y+.03,p.y)); vec2 mu=(p-uMapR.xy)*uMapR.zw; float vis=textureLod(uAO,mu,0.).r; vis=mix(vis*.85+.02,1.,vis*vis);
  // the mean colour of the lawn as the ground paints it (ground.js); darker at the foot, where the others stand around it
  vec3 al=.114*(L.rgb*.713+vec3(.381,.455,.138))*(.90+.24*bh.x); al=mix(al,vec3(.27,.215,.145)*.62,soil*.45); al*=mix(.80,1.22,t);
  float nl=max(dot(N,uSun),0.),bk=pow(max(dot(-V,normalize(uSun*vec3(1.,.35,1.))),0.),3.); vec3 col=al*uSunCol*.3183*sh*(nl*.90+.06+t*.08)+al*vec3(1.25,1.28,.45)*uSunCol*.3183*sh*t*(.06+.60*bk*smoothstep(0.,.25,uSun.y)); col+=al*skyE(N)*vis*mix(.60,1.08,t)+vec3(.020)*skyE(vec3(0.,1.,0.))*vis*t*t*.5;
  if(uLampK>.001){ vec3 l=textureLod(uLight,mu,0.).rgb; col+=al*l*l*uLampK*mix(.4,1.,t)*.95; } col*=1.-.35*uWet*(1.-t);
  vC=fogApply(col,w); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
}`;
export class Grass {
  constructor(g) {
    this.g = g; const R = g.R, p = R.preset, N = p === 'low' || p === 'medium' ? 512 : 1024, L = RINGS[p] || RINGS.low; this.half = L[L.length-1][2]+6; this.at = null; this.n = -1; this.t = 0; this.some = true;
    this.rt = new THREE.WebGLRenderTarget(N, N, { type:THREE.HalfFloatType, minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter, depthBuffer:true, generateMipmaps:false }); const h = this.half, c = this.cam = new THREE.OrthographicCamera(-h, h, h, -h, 1, 190); c.down = true; c.up.set(0, 0, -1);
    this.uY = { value:0 }; const mat = new THREE.ShaderMaterial({ side:THREE.DoubleSide, fog:false, uniforms:{ uY:this.uY }, vertexShader:'attribute float aL; attribute vec4 color; flat varying float vK; varying float vY,vF; uniform float uY; void main(){ vec4 w=modelMatrix*vec4(position,1.); vK=aL; vF=1.-color.a; vY=w.y-uY; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader:'flat varying float vK; varying float vY,vF; void main(){ int L=int(vK+.5); gl_FragColor=vec4(L==6?1.-.5*smoothstep(.15,.7,vF):L==7?.5:0.,vY,0.,1.); }' });
    this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.mat = mat; this.seen = new Map();
    // blades of one tuft: corners (blade, side, height share)
    this.group = new THREE.Group(); this.group.name = 'grass'; const mk = { value:new THREE.Vector4() }, feet = this.feet = [0,1,2,3].map(() => new THREE.Vector4(0, 0, 1, 0)); this.gust = { value:.3 };
    const pic = { value:blades() }, cov = R.q.msaa > 0; this.rings = L.map(([s, r0, r1, cards, H, W], i) => { const P = []; for (let b = 0; b < cards; b++) P.push(b,0,0, b,1,0, b,1,1, b,0,0, b,1,1, b,0,1);
      const side = Math.ceil(r1*(i ? 1.52 : 1.7)/s), geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('aB', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(P.length), 3)); geo.instanceCount = side*side;
      const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ side:THREE.DoubleSide, fog:false, defines:{ CASCADES:Math.min(2, R.q.cascades) }, uniforms:{ ...U, uMask:{ value:this.rt.texture }, uMk:mk, uRg:{ value:new THREE.Vector4(s, side, r0, r1) }, uBl:{ value:new THREE.Vector2(H, W) }, uAt:{ value:new THREE.Vector2() }, uFeet:{ value:feet }, uGust:this.gust, uPic:pic }, vertexShader:VS.replace('uniform vec4 uBl', 'uniform vec2 uBl'), alphaToCoverage:cov, fragmentShader:`uniform sampler2D uPic; varying vec3 vC,vU; void main(){ vec4 t=texture2D(uPic,vec2(vU.x,1.-vU.y),-.7); ${cov ? 'float al=clamp((t.a-.42)/max(fwidth(t.a),1e-3)+.5,0.,1.); if(al<.03) discard;' : 'float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); if(t.a<mix(.42,.16+.62*n,smoothstep(2.5,8.,vU.z))) discard; float al=1.;'} gl_FragColor=vec4(vC*t.rgb*2.,al); }` })); m.frustumCulled = false; m.matrixAutoUpdate = false; m.name = 'grass '+i; m.renderOrder = 1; this.group.add(m); return { m, s, side, r1 }; });
    this.mk = mk.value; this.group.visible = false; R.scene.add(this.group);
  }
  /** the pools that hold ground: the streets and the hand-made places */
  pools() { const g = this.g, L = [g.ground.pools.ground, g.ground.pools.solid]; for (const k in g.landmarks.pools) if (g.landmarks.pools[k].outside) L.push(g.landmarks.pools[k]); return L; }
  /** draws the ground around the eye from above */
  look(x, y, z) {
    const g = this.g, r = g.R.r, c = this.cam, st = this.half*2/this.rt.width; x = Math.round(x/st)*st; z = Math.round(z/st)*st; let n = 0; for (const p of this.pools()) { n += p.blocks.length; if (!this.seen.has(p)) { const m = new THREE.Mesh(p.geo, this.mat); m.multi = p; m.frustumCulled = false; m.matrixAutoUpdate = false; this.seen.set(p, m); this.scene.add(m); } } this.n = n;
    c.position.set(x, y+90, z); c.lookAt(x, y, z); c.updateMatrixWorld(); c.updateProjectionMatrix(); this.uY.value = y; const rt = r.getRenderTarget(), al = r.getClearAlpha(), col = r.getClearColor(new THREE.Color()), au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false; r.setRenderTarget(this.rt); r.setClearColor(0, 0); r.clear(); r.render(this.scene, c); r.setRenderTarget(rt); r.setClearColor(col, al); r.shadowMap.autoUpdate = au;
    this.at = [x, y, z]; this.mk.set(x, z, .5/this.half, y); this.t = 0;
  }
  update(dt) {
    const g = this.g, c = g.R.cam, e = c.matrixWorld.elements, x = c.position.x, y = c.position.y, z = c.position.z; this.t += dt || .016; let n = 0; for (const p of this.pools()) n += p.blocks.length;
    const T = g.city.T(x, z), high = y-T > 40; this.group.visible = !high; if (high) return; const a = this.at, fx = -e[8], fz = -e[10], l = Math.hypot(fx, fz) || 1;
    if (!a || Math.hypot(x-a[0], z-a[2]) > 5 || n !== this.n && this.t > .3 || this.t > 6) this.look(x, T, z);
    for (const q of this.rings) { const o = q.r1*.62, u = q.m.material.uniforms.uAt.value; u.set(Math.floor((x+fx/l*o)/q.s-q.side/2), Math.floor((z+fz/l*o)/q.s-q.side/2)); }
    const F = this.feet, p = g.player; for (const f of F) f.w = 0; if (p?.car) { const b = p.car.v || p.car, X = b.x ?? p.pos.x, Z = b.z ?? p.pos.z; F[0].set(X, Z, 1.5, 1); } else if (p?.pos) F[0].set(p.pos.x, p.pos.z, .42, 1);
    let k = 1; const L = g.people?.list || []; for (let i = 0; i < L.length && k < 4; i++) { const q = L[i], X = q.x ?? q.pos?.x, Z = q.z ?? q.pos?.z; if (X === undefined || (X-x)**2+(Z-z)**2 > 64) continue; F[k++].set(X, Z, .40, 1); }
    this.gust.value = .30+.25*Math.sin(U.uTime.value*.23)+.6*(g.sky?.rain || 0);
  }
}
