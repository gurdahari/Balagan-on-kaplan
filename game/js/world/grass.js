// Real grass on every lawn of the city: blades that stand up from the ground, lean, sway in the wind and give way to feet.
// Where they may grow is seen from above: the ground around the eye is drawn once into a small picture (kind of surface, height), again after a few metres. So every lawn has blades,
// also those of hand-made places, and none grows through a path, a wall or a bench. The blades themselves stand on a grid that moves along with the eye and are placed by the graphics card:
// rings of tufts, dense and small near the feet, wider and fewer further out, where the picture of the ground takes over (LAWN gives both the same colour).
import { THREE, U, GLSL_BASE, GLSL_CSM } from '../render/shared.js';
/** colour and wear of a lawn at u = (x, -z) in metres; used by the ground (ground.js) and by the blades. xyz: colour against the brightness of the picture, w: bare soil */
export const LAWN = /* glsl */`vec4 lawn(vec2 u){ float a=fbm(u*.043),b=vnoise(u*.31),m=vnoise(u*1.3+5.),dry=smoothstep(.40,.78,fbm(u*.075+11.)*.72+m*.18+b*.14); return vec4(mix(vec3(.74,1.12,.36),vec3(1.38,1.17,.62),dry)*(.66+.34*a+.22*b+.30*m),smoothstep(.70,.86,b*.5+m*.3+a*.32)); }
`;
// per ring: metres between tufts, inner and outer radius, blades per tuft, pieces per blade, height and width of a blade in metres
const RINGS = {
  low:   [[.15, 0, 4.4, 5, 1, .070, .0060], [.30, 3.4, 13, 6, 1, .080, .010]],
  medium:[[.13, 0, 6, 6, 1, .070, .0055], [.27, 4.8, 21, 7, 1, .082, .010]],
  high:  [[.115, 0, 7.5, 7, 2, .070, .0050], [.24, 6, 24, 7, 1, .082, .009], [.52, 21, 46, 8, 1, .095, .020]],
  ultra: [[.10, 0, 9, 8, 2, .070, .0048], [.21, 7.5, 28, 8, 1, .082, .009], [.46, 25, 60, 8, 1, .095, .020]],
};
const VS = GLSL_BASE+GLSL_CSM+LAWN+/* glsl */`
uniform sampler2D uMask; uniform vec4 uMk; uniform vec4 uRg; uniform vec4 uBl; uniform vec2 uAt,uRes; uniform vec4 uFeet[4]; uniform float uGust; attribute vec3 aB; varying vec3 vC;
float sunV(vec3 w){ vec3 c=(csmM[0]*vec4(w,1.)).xyz,q=abs(c-.5); if(max(q.x,q.y)<.485&&c.z<1.) return texture(csm0,c);
 #if CASCADES>1
 c=(csmM[1]*vec4(w,1.)).xyz; q=abs(c-.5); if(max(q.x,q.y)<.49&&c.z<1.) return texture(csm1,c);
 #endif
 return 1.; }
void main(){
  float n=uRg.y,id=float(gl_InstanceID); vec2 c=uAt+vec2(mod(id,n),floor(id/n)); vec3 h=hash32(c+.5); vec2 p=(c+.5+(h.xy-.5)*.98)*uRg.x,to=p-cameraPosition.xz; float D=length(to); gl_Position=vec4(2.,2.,2.,1.); vC=vec3(0.);
  float k=smoothstep(uRg.w,uRg.w*.70,D+h.z*uRg.w*.12)*(uRg.z>0.?smoothstep(uRg.z*.82,uRg.z*1.05,D+(h.x-.5)*.6):1.); if(k<.03) return;
  vec3 bh=hash32(c*7.31+aB.x*3.7+1.7); float a=bh.x*6.2832; vec2 dir=vec2(cos(a),sin(a)); p+=vec2(cos(a*2.3+4.),sin(a*2.3+4.))*uRg.x*.52*sqrt(bh.y);
  vec4 m=textureLod(uMask,vec2(p.x-uMk.x,uMk.y-p.y)*uMk.z+.5,0.); if(m.r<.3) return; vec2 u=vec2(p.x,-p.y); vec4 L=lawn(u); float soil=step(m.r,.7);
  if(h.y<max(L.w*.92,soil*.86)) return;
  float tall=.62+.75*bh.z+.55*smoothstep(.55,.85,vnoise(u*.55+9.))+soil*.6,H=uBl.x*tall*k*(1.-.35*L.w),t=aB.z; vec3 w=vec3(p.x,m.g+uMk.w-.012,p.y);
  float fl=0.; vec2 ps=vec2(0.); for(int i=0;i<4;i++){ vec2 q=p-uFeet[i].xy; float l=length(q),f=(1.-smoothstep(uFeet[i].z*.35,uFeet[i].z,l))*uFeet[i].w; fl=max(fl,f); ps+=q/max(l,.02)*f; } H*=1.-.72*fl;
  float g=(.35+.65*uGust)*(.55+.45*vnoise(p*.10-uTime*vec2(.9,.35))),sw=(sin(uTime*2.1+dot(p,vec2(1.3,.8)))+.5*sin(uTime*4.3+dot(p,vec2(-2.1,2.7))+h.x*4.))*g; vec2 ln=dir*(.25+.75*bh.y)*.62+vec2(.8,.35)*sw*.24+ps*1.1;
  vec3 V=normalize(cameraPosition-w); vec2 sd=normalize(vec2(-V.z,V.x)+dir*.55*(1.-smoothstep(3.,8.,D))); float px=D*2./(projectionMatrix[1][1]*uRes.y),wd=max(uBl.y*(.75+.6*bh.z),px*.62);
  w.xz+=ln*H*t*t+sd*aB.y*wd*(1.-t*t)*.5; w.y+=H*t*(1.-.30*dot(ln,ln)*t);
  vec3 N=normalize(vec3(-ln.x*t*.8,1.,-ln.y*t*.8)+V*.12); float sh=sunV(vec3(p.x,w.y+.03,p.y)); vec2 mu=(p-uMapR.xy)*uMapR.zw; float vis=textureLod(uAO,mu,0.).r; vis=mix(vis*.85+.02,1.,vis*vis);
  // a green blade, some straw between; dark at the foot, where the others stand around it
  vec3 al=.100*L.rgb*(.72+.62*bh.x)*mix(vec3(1.),vec3(.92,1.10,.80),h.z); al=mix(al,vec3(.27,.215,.105)*(.7+.6*bh.y),step(.91,bh.z)*.8); al*=mix(.34,1.30,t);
  float nl=max(dot(N,uSun),0.),bk=pow(max(dot(-V,normalize(uSun*vec3(1.,.35,1.))),0.),3.); vec3 col=al*uSunCol*.3183*sh*(nl*.86+.10+t*.10)+al*vec3(1.25,1.28,.45)*uSunCol*.3183*sh*t*(.10+.75*bk*smoothstep(0.,.25,uSun.y)); col+=al*skyE(N)*vis*mix(.45,1.05,t)+vec3(.030)*skyE(vec3(0.,1.,0.))*vis*t*t*.5;
  if(uLampK>.001){ vec3 l=textureLod(uLight,mu,0.).rgb; col+=al*l*l*uLampK*mix(.4,1.,t)*.95; } col*=1.-.35*uWet*(1.-t);
  vC=fogApply(col,w); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
}`;
export class Grass {
  constructor(g) {
    this.g = g; const R = g.R, p = R.preset, N = p === 'low' || p === 'medium' ? 512 : 1024, L = RINGS[p] || RINGS.low; this.half = L[L.length-1][2]+6; this.at = null; this.n = -1; this.t = 0; this.some = true;
    this.rt = new THREE.WebGLRenderTarget(N, N, { type:THREE.HalfFloatType, minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter, depthBuffer:true, generateMipmaps:false }); const h = this.half, c = this.cam = new THREE.OrthographicCamera(-h, h, h, -h, 1, 190); c.down = true; c.up.set(0, 0, -1);
    this.uY = { value:0 }; const mat = new THREE.ShaderMaterial({ side:THREE.DoubleSide, fog:false, uniforms:{ uY:this.uY }, vertexShader:'attribute float aL; flat varying float vK; varying float vY; uniform float uY; void main(){ vec4 w=modelMatrix*vec4(position,1.); vK=aL; vY=w.y-uY; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader:'flat varying float vK; varying float vY; void main(){ int L=int(vK+.5); gl_FragColor=vec4(L==6?1.:L==7?.5:0.,vY,0.,1.); }' });
    this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.mat = mat; this.seen = new Map();
    // blades of one tuft: corners (blade, side, height share)
    this.group = new THREE.Group(); this.group.name = 'grass'; const mk = { value:new THREE.Vector4() }, feet = this.feet = [0,1,2,3].map(() => new THREE.Vector4(0, 0, 1, 0)); this.gust = { value:.3 };
    this.rings = L.map(([s, r0, r1, blades, cuts, H, W], i) => { const P = []; for (let b = 0; b < blades; b++) for (let j = 0; j < cuts; j++) { const a = j/cuts, e = (j+1)/cuts; if (j === cuts-1) P.push(b,-1,a, b,1,a, b,0,e); else P.push(b,-1,a, b,1,a, b,1,e, b,-1,a, b,1,e, b,-1,e); }
      const side = Math.ceil(r1*(i ? 1.52 : 1.7)/s), geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('aB', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(P.length), 3)); geo.instanceCount = side*side;
      const m = new THREE.Mesh(geo, new THREE.ShaderMaterial({ side:THREE.DoubleSide, fog:false, defines:{ CASCADES:Math.min(2, R.q.cascades) }, uniforms:{ ...U, uMask:{ value:this.rt.texture }, uMk:mk, uRg:{ value:new THREE.Vector4(s, side, r0, r1) }, uBl:{ value:new THREE.Vector2(H, W) }, uAt:{ value:new THREE.Vector2() }, uFeet:{ value:feet }, uGust:this.gust }, vertexShader:VS.replace('uniform vec4 uBl', 'uniform vec2 uBl'), fragmentShader:'varying vec3 vC; void main(){ gl_FragColor=vec4(vC,1.); }' })); m.frustumCulled = false; m.matrixAutoUpdate = false; m.name = 'grass '+i; m.renderOrder = 1; this.group.add(m); return { m, s, side, r1 }; });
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
