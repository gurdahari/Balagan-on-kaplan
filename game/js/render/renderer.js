// WebGL renderer, sun shadow cascades and the post-processing chain (AO, bloom, motion blur, tone mapping, grading, FXAA/sharpen).
import { THREE, U, Q, V, GRADE } from './shared.js';
import { multi } from './multi.js';
import { clamp } from '../core/util.js';
export const PRESETS = {
  low:    { scale:.72, msaa:0, taa:1, shadow:[1024,1024,1024], cascades:3, ao:1, bloom:1, mblur:0, aniso:2, tex:512, texN:256, crowd:260, traffic:16, view:1300, detail:.55, grass:0, interiors:false, relief:0, sharpen:.35, near:34 },
  medium: { scale:.9,  msaa:0, taa:1, shadow:[1536,1536,1024], cascades:3, ao:1, bloom:1, mblur:0, aniso:4, tex:512, crowd:600, traffic:26, view:1900, detail:.8, grass:.5, interiors:true, relief:10, sharpen:.3, near:42 },
  high:   { scale:1,   msaa:4, shadow:[2048,2048,2048], cascades:3, ao:1, bloom:1, mblur:1, aniso:8, tex:512, crowd:1200, traffic:36, view:2600, detail:1, grass:1, interiors:true, relief:14, sharpen:.2, near:48 },
  ultra:  { scale:1.25,msaa:4, shadow:[4096,3072,2048], cascades:3, ao:2, bloom:1, mblur:1, aniso:16, tex:512, crowd:2400, traffic:48, view:3200, detail:1.3, grass:1.4, interiors:true, relief:22, sharpen:.15, near:56 },
};
const VS = `out vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
const pass = (fs, uniforms, defines) => new THREE.RawShaderMaterial({ glslVersion:THREE.GLSL3, vertexShader:`precision highp float; in vec3 position; in vec2 uv; ${VS}`, fragmentShader:`precision highp float; precision highp sampler2D; in vec2 vUv; out vec4 o; ${fs}`, uniforms, defines, depthTest:false, depthWrite:false });
const DEPTH = `uniform sampler2D tDepth; uniform vec4 uProj; uniform vec2 uNF; float lin(vec2 u){ float z=texture(tDepth,u).r; return uNF.x*uNF.y/(uNF.y-z*(uNF.y-uNF.x)); } vec3 vpos(vec2 u){ float z=lin(u); return vec3((u*2.-1.)*uProj.xy*z,-z); }`;
export class Renderer {
  constructor(canvas, preset, over = {}) {
    this.canvas = canvas; this.q = { ...PRESETS[preset], ...over }; this.preset = preset; Q.cascades = this.q.cascades; Q.interiors = this.q.interiors; Q.relief = this.q.relief; Q.crisp = !this.q.msaa; Q.fine = preset === 'low' ? 0 : 1;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias:false, powerPreference:'high-performance', stencil:false, alpha:false }); r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.BasicShadowMap; r.shadowMap.autoUpdate = true; r.info.autoReset = false; r.setPixelRatio(1);
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(60, 1, .12, 5200); this.scene.add(this.cam); this.scene.fog = new THREE.FogExp2(0xaabbcc, .0004);
    this.dyn = 1; this.fsCam = new THREE.OrthographicCamera(-1,1,1,-1,0,1); this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2,2)); this.quad.frustumCulled = false; this.fsScene = new THREE.Scene(); this.fsScene.add(this.quad);
    // sun: one light per cascade, only the first one shines
    this.sun = []; const res = this.q.shadow; for (let i = 0; i < this.q.cascades; i++) { const l = new THREE.DirectionalLight(0xffffff, i ? 0 : 3); l.castShadow = true; const s = l.shadow, n = res[i]; s.mapSize.set(n, n); s.autoUpdate = false; s.bias = 0; const tex = new THREE.DepthTexture(n, n, THREE.UnsignedIntType); tex.compareFunction = THREE.LessEqualCompare; tex.minFilter = tex.magFilter = THREE.LinearFilter; s.map = new THREE.WebGLRenderTarget(n, n, { minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter, depthTexture:tex, generateMipmaps:false }); s.map.texture.name = 'sun' + i; U['csm'+i].value = tex; U.csmT.value.setComponent(i, 1/n); this.scene.add(l, l.target); this.sun.push(l); }
    this.half = [this.q.near, 210, 1500]; this.last = [null, null, null]; this.frame = 0;
    U.csmB.value.set(this.half[0]*2/res[0]*1.6, this.half[1]*2/res[1]*1.5, res[2] ? this.half[2]*2/res[2]*1.6 : 1);
    this.spot = new THREE.SpotLight(0xfff2dd, 0, 62, .62, .55, 1.4); this.scene.add(this.spot, this.spot.target); this.points = [0,1].map(() => { const p = new THREE.PointLight(0xffffff, 0, 26, 1.8); this.scene.add(p); return p; });
    this.exposure = 1; this.fade = 0; this.blurAmt = 0; this.grade = { sat:1.08, con:1.03, warm:0, vig:.16, hurt:0, drunk:0, mono:0 }; this.prevVP = new THREE.Matrix4(); this.curVP = new THREE.Matrix4(); this.first = true;
    multi(this); this.build(); this.resize();
  }
  build() {
    const D = { tDepth:V.tDepth, uProj:{value:new THREE.Vector4()}, uNF:V.uNF }; this.D = D;
    this.mAO = pass(`${DEPTH} uniform vec2 uPx; uniform float uT; 
      float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
      void main(){ float z0=lin(vUv); if(z0>260.){o=vec4(1.,z0,0.,1.);return;} vec3 p=vpos(vUv); vec3 dx=dFdx(p),dy=dFdy(p); vec3 a=vpos(vUv+vec2(uPx.x,0.))-p,b=p-vpos(vUv-vec2(uPx.x,0.)),c=vpos(vUv+vec2(0.,uPx.y))-p,d=p-vpos(vUv-vec2(0.,uPx.y)); vec3 ex=abs(a.z)<abs(b.z)?a:b,ey=abs(c.z)<abs(d.z)?c:d; vec3 n=normalize(cross(ex,ey)); 
       float R=.85+z0*.012; float rs=R/(z0*uProj.y)*.5; rs=min(rs,.16); float ph=ign(gl_FragCoord.xy+uT*5.588238)*6.283; float occ=0.; 
       for(int i=0;i<N;i++){ float t=(float(i)+.5)/float(N); float an=ph+float(i)*2.39996; vec2 u=vUv+vec2(cos(an)*uProj.y/uProj.x,sin(an))*rs*sqrt(t); vec3 q=vpos(u)-p; float l2=dot(q,q); float v=dot(q,n)/sqrt(l2+1e-5); occ+=max(0.,v-.06-.0006*z0)*clamp(1.-l2/(R*R*1.6),0.,1.); }
       occ=1.-clamp(occ*STR/float(N),0.,1.); o=vec4(mix(occ,1.,smoothstep(140.,260.,z0)),z0,0.,1.); }`, { ...D, uPx:{value:new THREE.Vector2()}, uT:{value:0} }, { N: this.q.ao > 1 ? 16 : this.preset === 'low' ? 6 : 9, STR:'2.8' });
    this.mAOb = pass(`uniform sampler2D t; uniform vec2 d; void main(){ vec2 c=texture(t,vUv).rg; float s=c.r,w=1.; for(int i=1;i<4;i++){ for(int k=-1;k<2;k+=2){ vec2 q=texture(t,vUv+d*float(i*k)).rg; float g=exp(-abs(q.g-c.g)*3./(1.+c.g*.12))*(1.-float(i)*.2); s+=q.r*g; w+=g; } } o=vec4(s/w,c.g,0.,1.); }`, { t:{value:null}, d:{value:new THREE.Vector2()} });
    this.mDown = pass(`uniform sampler2D t; uniform vec2 px; uniform float th; void main(){ vec3 a=texture(t,vUv+px*vec2(-1.,-1.)).rgb,b=texture(t,vUv+px*vec2(1.,-1.)).rgb,c=texture(t,vUv+px*vec2(-1.,1.)).rgb,d=texture(t,vUv+px*vec2(1.,1.)).rgb,e=texture(t,vUv).rgb; vec3 s=(e*4.+a+b+c+d)/8.; if(th>0.){ float m=max(s.r,max(s.g,s.b)); s=min(s,vec3(24.)); s*=smoothstep(th*.7,th*1.8,m); } o=vec4(s,1.); }`, { t:{value:null}, px:{value:new THREE.Vector2()}, th:{value:0} });
    this.mUp = pass(`uniform sampler2D t,hi; uniform vec2 px; uniform float k; void main(){ vec3 s=texture(t,vUv+vec2(-2.,0.)*px).rgb+texture(t,vUv+vec2(2.,0.)*px).rgb+texture(t,vUv+vec2(0.,2.)*px).rgb+texture(t,vUv+vec2(0.,-2.)*px).rgb; s+=2.*(texture(t,vUv+px).rgb+texture(t,vUv-px).rgb+texture(t,vUv+vec2(px.x,-px.y)).rgb+texture(t,vUv+vec2(-px.x,px.y)).rgb); o=vec4(texture(hi,vUv).rgb+s/12.*k,1.); }`, { t:{value:null}, hi:{value:null}, px:{value:new THREE.Vector2()}, k:{value:1} });
    // the eye gets used to the light: average brightness of the picture (the sky counts less), kept in one pixel
    this.mLum = pass(`uniform sampler2D t,old; uniform float k,sd; void main(){ float s=0.,w=0.; for(int i=0;i<72;i++){ vec2 q=fract(vec2(.7548777,.5698403)*(float(i)+sd)); float g=mix(1.,.16,smoothstep(.55,.95,q.y))*mix(1.,.55,smoothstep(.2,.5,abs(q.x-.5))); vec3 c=min(texture(t,q).rgb,vec3(6.)); s+=log(max(dot(c,vec3(.2126,.7152,.0722)),1e-4))*g; w+=g; } float n=s/w; o=vec4(mix(texture(old,vec2(.5)).r,n,k),0.,0.,1.); }`, { t:{value:null}, old:{value:null}, k:{value:1}, sd:{value:0} });
    const L1 = () => new THREE.WebGLRenderTarget(1, 1, { type:THREE.HalfFloatType, minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter, depthBuffer:false, generateMipmaps:false }); this.lum = [L1(), L1()]; this.eye = V.uEye.value; // key, lowest, highest, strength
    this.mFinal = pass(`uniform sampler2D tC,tAO,tB; ${DEPTH} ${GRADE} uniform float uAOk,uBloom,uTm,uMB; uniform mat4 uRe;
      void main(){ vec2 u=vUv; if(uG2.y>0.){ u+=vec2(sin(u.y*9.+uTm*1.7),cos(u.x*8.+uTm*1.3))*.006*uG2.y; }
       vec3 c=texture(tC,u).rgb; 
       #ifdef MB
       if(uMB>.001){ float z=texture(tDepth,u).r; vec4 q=uRe*vec4(vec3(u,z)*2.-1.,1.); vec2 pu=q.xy/q.w*.5+.5; vec2 vel=(u-pu)*uMB; float vl=length(vel); vel*=min(1.,.045/max(vl,1e-5)); float zz=lin(u); vel*=smoothstep(4.,11.,zz); if(vl>.0008){ float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5; for(int i=1;i<7;i++){ vec2 w=u-vel*(float(i)+j)/6.; c+=texture(tC,w).rgb; } c/=7.; } }
       #endif
       #ifdef AO
       c*=mix(1.,texture(tAO,u).r,uAOk);
       #endif
       c+=texture(tB,u).rgb*uBloom; c=grade(c,vUv); c+=(fract(sin(dot(gl_FragCoord.xy+uTm*61.,vec2(12.9898,78.233)))*43758.5453)-.5)*.006; o=vec4(c,1.); }`,
      { ...D, tLu:V.tLu, uEye:V.uEye, uExp:V.uExp, uFade:V.uFade, uG:V.uG, uG2:V.uG2, tC:{value:null}, tAO:{value:null}, tB:{value:null}, uAOk:{value:.9}, uBloom:{value:.06}, uTm:{value:0}, uMB:{value:0}, uRe:{value:new THREE.Matrix4()} }, { ...(this.q.ao ? { AO:1 } : {}), ...(this.q.mblur ? { MB:1 } : {}) });
    // Small presets: the picture is drawn at a lower size, each time shifted by a part of a pixel, and the frames are gathered into one picture of full size (`hist`): smooth edges, no specks, no flicker.
    // Where a point was in the last picture comes from the depth (the world stands still) or, close to the eye, from the same place on the screen (the hero, the car one sits in); what no longer fits its surroundings is thrown away.
    this.mTaa = this.q.taa ? pass(`uniform sampler2D t,h,tDepth; uniform vec4 uS; uniform vec2 uJ,uO,uNF; uniform mat4 uRe; uniform float uN;
      vec3 yc(vec3 c){ return vec3(dot(c,vec3(.25,.5,.25)),.5*(c.r-c.b),dot(c,vec3(-.25,.5,-.25))); } vec3 rgb(vec3 c){ float a=c.x-c.z; return vec3(a+c.y,c.x+c.z,a-c.y); }
      vec4 cr(vec2 u){ vec2 p=u/uO,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,m=(c+w2/w)*uO,a=(c-1.)*uO,b=(c+2.)*uO; float k=w.x*w0.y,l=w0.x*w.y,n=w.x*w.y,q=w3.x*w.y,r=w.x*w3.y; vec4 M=texture(h,m); return vec4(max((texture(h,vec2(m.x,a.y)).rgb*k+texture(h,vec2(a.x,m.y)).rgb*l+M.rgb*n+texture(h,vec2(b.x,m.y)).rgb*q+texture(h,vec2(m.x,b.y)).rgb*r)/(k+l+n+q+r),0.),M.a); }
      void main(){ vec2 q=vUv*uS.xy-uJ,c=floor(q)+.5,zc=c; ivec2 g0=ivec2(c),m=ivec2(uS.xy)-1; vec3 a=vec3(0.),b=a,s=a; float ws=0.,z=1.;
       for(int i=0;i<9;i++){ ivec2 g=ivec2(i%3-1,i/3-1),k=clamp(g0+g,ivec2(0),m); vec3 v=yc(texelFetch(t,k,0).rgb); vec2 d=c+vec2(g)-q; float w=exp(-2.6*dot(d,d)),y=texelFetch(tDepth,k,0).r; s+=v*w; ws+=w; a+=v; b+=v*v; if(y<z){ z=y; zc=c+vec2(g); } }
       s/=ws; a/=9.; b=sqrt(max(b/9.-a*a,0.)); vec2 d=(c-q)/(uO*uS.xy); float wc=exp(-1.1*dot(d,d));   // how near this frame hit the middle of the pixel
       vec2 uz=(zc+uJ)*uS.zw; vec4 r=uRe*vec4(vec3(uz,z)*2.-1.,1.); vec2 v=uz-(r.xy/r.w*.5+.5),u=vUv-v; float mv=length(v/uO);
       vec4 H=cr(u); vec3 y=yc(H.rgb); float n=u.x<0.||u.y<0.||u.x>1.||u.y>1.?0.:H.a;
       if(mv>.3&&uNF.x*uNF.y/(uNF.y-z*(uNF.y-uNF.x))<14.){ vec4 G=texture(h,vUv); vec3 k=yc(G.rgb); if(dot(abs(k-a),vec3(1.))*1.4+.008<dot(abs(y-a),vec3(1.))){ y=k; n=G.a; mv=0.; } }
       vec3 e=b*mix(2.2,1.15,clamp(mv*.7,0.,1.))+.003,o1=y-a,k=abs(o1)/e; float f=max(k.x,max(k.y,k.z)); if(f>1.){ vec3 w=a+o1/f; n/=1.+length(y-w)*14.; y=w; }
       o=vec4(rgb((y*n+s*wc)/(n+wc)),min(n+wc,uN)); }`, { t:{value:null}, h:{value:null}, tDepth:V.tDepth, uNF:V.uNF, uS:{value:new THREE.Vector4()}, uJ:V.uJit, uO:{value:new THREE.Vector2()}, uRe:this.mFinal.uniforms.uRe, uN:{value:12} }) : null;
    this.mOut = pass(`uniform sampler2D t; uniform vec2 px; uniform float sh;
      void main(){ vec3 m=texture(t,vUv).rgb,n=texture(t,vUv+vec2(0.,-px.y)).rgb,s=texture(t,vUv+vec2(0.,px.y)).rgb,w=texture(t,vUv+vec2(-px.x,0.)).rgb,e=texture(t,vUv+vec2(px.x,0.)).rgb,lo=min(m,min(min(n,s),min(w,e))),hi=max(m,max(max(n,s),max(w,e)));
       o=vec4(clamp(m+(m*4.-n-s-w-e)*sh,lo-.02,hi+.02),1.); }`, { t:{value:null}, px:{value:new THREE.Vector2()}, sh:{value:.2} });
  }
  resize() {
    const w = Math.max(2, this.canvas.clientWidth || innerWidth), h = Math.max(2, this.canvas.clientHeight || innerHeight), dpr = Math.min(window.devicePixelRatio || 1, 2), cap = Math.min(1, 1440 / (h * dpr)); this.cw = w; this.ch = h;
    const ow = Math.round(w * dpr * cap), oh = Math.round(h * dpr * cap); if (this.ow !== ow || this.oh !== oh) { this.r.setSize(ow, oh, false); this.hist?.forEach(t => t.dispose()); this.hist = this.q.taa ? [0,1].map(() => new THREE.WebGLRenderTarget(ow, oh, { type:THREE.HalfFloatType, minFilter:THREE.LinearFilter, magFilter:THREE.LinearFilter, depthBuffer:false, generateMipmaps:false })) : null; this.first = true; } this.ow = ow; this.oh = oh; const k = Math.min(1.5, this.q.scale) * this.dyn, W = Math.max(64, Math.round(ow * k)), H = Math.max(64, Math.round(oh * k)); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); if (this.W === W && this.H === H) return; this.W = W; this.H = H; U.uRes.value.set(W, H);
    for (const k2 of ['rt','ao1','ao2','ldr']) this[k2]?.dispose(); this.bl?.forEach(b => b.dispose());
    const HF = THREE.HalfFloatType, o = { type:HF, minFilter:THREE.LinearFilter, magFilter:THREE.LinearFilter, depthBuffer:false, generateMipmaps:false };
    const d = new THREE.DepthTexture(W, H, THREE.UnsignedIntType); d.minFilter = d.magFilter = THREE.NearestFilter; this.rt = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer:true, depthTexture:d, samples:this.q.msaa });
    if (this.q.ao) { const a = { ...o, format:THREE.RGFormat, minFilter:THREE.NearestFilter, magFilter:THREE.LinearFilter }; this.ao1 = new THREE.WebGLRenderTarget(W>>1, H>>1, a); this.ao2 = new THREE.WebGLRenderTarget(W>>1, H>>1, a); }
    this.bl = []; let bw = W >> 1, bh = H >> 1; for (let i = 0; i < 6 && bh > 8; i++) { this.bl.push(new THREE.WebGLRenderTarget(bw, bh, o), new THREE.WebGLRenderTarget(bw, bh, o)); bw >>= 1; bh >>= 1; }
    this.ldr = new THREE.WebGLRenderTarget(W, H, { ...o, type:THREE.UnsignedByteType });
  }
  setSun(dir, col, k) { this.sunDir = dir.clone().normalize(); U.uSun.value.copy(this.sunDir); this.sun[0].color.copy(col); this.sun[0].intensity = k; U.uSunCol.value.set(col.r*k, col.g*k, col.b*k); }
  updateShadows(focus, force) {
    this.frame++; const dir = this.sunDir, up = Math.abs(dir.y) > .99 ? new THREE.Vector3(1,0,0) : new THREE.Vector3(0,1,0), m = new THREE.Matrix4().lookAt(new THREE.Vector3(), dir.clone().negate(), up), inv = m.clone().invert(), f = this.fwd || (this.fwd = new THREE.Vector3());
    this.cam.getWorldDirection(f);
    for (let i = 0; i < this.sun.length; i++) {
      const l = this.sun[i], s = l.shadow, h = this.half[i], L = this.last[i], c = i === 2 ? new THREE.Vector3(Math.round(focus.x/256)*256, 0, Math.round(focus.z/256)*256) : new THREE.Vector3(focus.x + f.x*h*(i ? .55 : .62), Math.max(focus.y, i ? 0 : -8), focus.z + f.z*h*(i ? .55 : .62));
      const turned = L && L.d.dot(dir) < (i === 2 ? .99995 : .99999), moved = L ? L.c.distanceTo(c) : 1e9;
      const every = i === 0 ? 1 : i === 1 ? 12 : 1e9; if (this.deep && L && !force) continue; if (!(force || !L || i === 0 || (i === 1 && (moved > h*.18 || this.frame % every === 0)) || (i === 2 && (turned || moved > 255 || this.stale) && this.frame % 90 === 7))) continue;
      const t = h*2/s.mapSize.x, q = c.clone().applyMatrix4(inv); q.x = Math.round(q.x/t)*t; q.y = Math.round(q.y/t)*t; q.applyMatrix4(m); const far = i === 0 ? 420 : 1500; l.target.position.copy(q); l.position.copy(q).addScaledVector(dir, far); l.updateMatrixWorld(); l.target.updateMatrixWorld();
      const sc = s.camera; sc.left = sc.bottom = -h; sc.right = sc.top = h; sc.near = 1; sc.far = far + h * 1.6 + 60; sc.updateProjectionMatrix(); s.updateMatrices(l); U.csmM.value[i].copy(s.matrix); s.needsUpdate = true; this.last[i] = { c, d:dir.clone() }; if (i === 2) this.stale = false;
    }
  }
  /** average brightness the eye sees now, for tests */
  get seen() { const b = new Uint16Array(4); this.r.readRenderTargetPixels(this.lum[0], 0, 0, 1, 1, b); return Math.exp(THREE.DataUtils.fromHalfFloat(b[0])); }
  fs(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.fsScene, this.fsCam); }
  render(dt, time, focus) {
    const r = this.r, cam = this.cam; r.info.reset(); this.pieces = 0; this.tick = (this.tick || 0)+1; cam.updateMatrixWorld(); this.updateShadows(focus || cam.position, this.first); U.uCam.value.copy(cam.position); this.scene.fog.color.setRGB(...U.uFogCol.value.toArray()); this.scene.fog.density = U.uFogD.value;
    r.shadowMap.enabled = true; r.setRenderTarget(this.rt); r.clear(); this.shift(cam, 1); r.render(this.scene, cam); this.shift(cam, 0); r.shadowMap.enabled = false; this.calls = r.info.render.calls; this.tris = r.info.render.triangles;
    const D = this.D, t = Math.tan(cam.fov*Math.PI/360); D.tDepth.value = this.rt.depthTexture; D.uProj.value.set(t*cam.aspect, t, 0, 0); D.uNF.value.set(cam.near, cam.far);
    if (this.q.ao) { this.mAO.uniforms.uPx.value.set(1/this.W, 1/this.H); this.mAO.uniforms.uT.value = this.mTaa ? this.tick%16 : 0;     // frames that are gathered see other points each time
      this.fs(this.mAO, this.ao1); this.mAOb.uniforms.t.value = this.ao1.texture; this.mAOb.uniforms.d.value.set(2/this.W, 0); this.fs(this.mAOb, this.ao2); this.mAOb.uniforms.t.value = this.ao2.texture; this.mAOb.uniforms.d.value.set(0, 2/this.H); this.fs(this.mAOb, this.ao1); }
    let src = this.rt.texture, sw = this.W, sh = this.H; const n = this.bl.length / 2; for (let i = 0; i < n; i++) { const d = this.bl[i*2], u = this.mDown.uniforms; u.t.value = src; u.px.value.set(1/sw, 1/sh); u.th.value = i ? 0 : 1.15 / this.exposure; this.fs(this.mDown, d); src = d.texture; sw = d.width; sh = d.height; }
    let up = this.bl[(n-1)*2]; for (let i = n - 2; i >= 0; i--) { const d = this.bl[i*2+1], u = this.mUp.uniforms; u.t.value = up.texture; u.hi.value = this.bl[i*2].texture; u.px.value.set(.5/up.width, .5/up.height); u.k.value = .85; this.fs(this.mUp, d); up = d; }
    { const q = this.mLum.uniforms; this.lum.reverse(); q.t.value = this.rt.texture; q.old.value = this.lum[1].texture; q.k.value = this.first ? 1 : 1-Math.exp(-Math.min(dt, .1)*1.5); q.sd.value = this.first ? 0 : (this.frame*72)%4096; this.fs(this.mLum, this.lum[0]); }
    const u = this.mFinal.uniforms, g = this.grade; u.tLu.value = this.lum[0].texture; this.curVP.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); u.tC.value = this.rt.texture; u.tAO.value = this.ao1?.texture; u.tB.value = up.texture; u.uExp.value = this.exposure; u.uTm.value = time % 100; u.uFade.value = this.fade; u.uG.value.set(g.sat, g.con, g.warm, g.vig); u.uG2.value.set(g.hurt, g.drunk, g.mono, 0); u.uRe.value.copy(this.curVP).invert().premultiply(this.first ? this.curVP : this.prevVP); u.uMB.value = this.first || this.noBlur ? 0 : clamp(.022 / Math.max(dt, .004), 0, 1.6) * this.q.mblur * (this.blurK ?? 1); this.prevVP.copy(this.curVP);
    this.fs(this.mFinal, this.ldr); let pic = this.ldr, pw = this.W, ph = this.H;
    if (this.mTaa) { const T = this.mTaa.uniforms, [a, b] = this.hist.reverse(); T.t.value = this.ldr.texture; T.h.value = b.texture; T.uS.value.set(this.W, this.H, 1/this.W, 1/this.H); T.uO.value.set(1/this.ow, 1/this.oh); T.uN.value = 12-8*Math.min(1, (this.rain || 0)*3); if (this.first) { r.setRenderTarget(b); r.clear(); } this.fs(this.mTaa, a); pic = a; pw = this.ow; ph = this.oh; }
    this.mOut.uniforms.t.value = pic.texture; this.mOut.uniforms.px.value.set(1/pw, 1/ph); this.mOut.uniforms.sh.value = this.q.sharpen; this.fs(this.mOut, null); if (Q.crisp) this.over(); this.first = false;
  }
  /** shifts the picture by a part of a pixel, another one each frame (Halton 2, 3); the longer the row, the smaller the picture is drawn */
  shift(cam, on) {
    const j = V.uJit.value; if (!this.mTaa) return; const e = cam.projectionMatrix.elements; if (!on) { [e[8], e[9]] = this.e89; return; } this.e89 = [e[8], e[9]]; const n = clamp(Math.round(8*(this.oh/this.H)**2), 8, 32), H = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f*(i%b); i = Math.floor(i/b); } return r; }, i = this.tick%n+1;
    j.set(H(i, 2)-.5, H(i, 3)-.5); e[8] += 2*j.x/this.W; e[9] += 2*j.y/this.H;
  }
  /** letters of signs: drawn on the finished picture at its full size, however small the picture of the world is drawn (layer 5, `crisp` in signs.js); hidden by what the depth of the world says */
  over() {
    const r = this.r, s = this.scene, c = this.cam, i = r.info.render, n = i.calls, t = i.triangles; if (this.noOver) return; V.uOut.value.set(this.W, this.H, 1/this.ow, 1/this.oh); for (const l of [...this.sun, this.spot, ...this.points]) l.layers.enable(5);
    r.autoClear = false; s.matrixWorldAutoUpdate = false; c.layers.set(5); r.render(s, c); c.layers.set(0); s.matrixWorldAutoUpdate = true; r.autoClear = true; this.calls += i.calls-n; this.tris += i.triangles-t;
  }
  /** one picture for tests: as many frames as it takes to gather it */
  still(time, at) { this.first = true; for (let i = 0; i < (this.mTaa ? this.stills || 5 : 1); i++) this.render(i ? .001 : .016, time, at); }
  /** keep the frame rate: draw at a slightly lower resolution when the graphics card cannot follow, go back up when there is room.
   *  A step up that turned out too heavy is not tried again for a while. */
  adapt(ms, target) {
    if (ms > 95) return; this.avg = (this.avg || ms)*.94+ms*.06; this.hold = (this.hold || 60)-1; if (this.hold > 0) return; const min = .5; if (!this.swift) target = this.dyn > .77 ? target : this.dyn > .62 ? Math.max(target, 27) : Math.max(target, 34);
    if (this.avg > target*1.12 && this.dyn > min) { if (this.rose) { this.cap = Math.max(min, this.dyn-.04); this.capT = 2400; } this.rose = false; { const n = this.dyn*clamp(target/this.avg, .78, .95); this.dyn = Math.max(min, !this.swift && this.dyn > .77 && n < .76 ? .76 : n); } this.hold = 40; this.resize(); }
    else if (this.avg < target*.93 && this.dyn < Math.min(1, this.capT > 0 ? this.cap : 1)) { this.dyn = Math.min(1, this.dyn+.05); this.rose = true; this.hold = 150; this.resize(); } if (this.capT > 0) this.capT -= 1;
  }
  get gpu() { if (this._gpu) return this._gpu; let n = ''; try { const c = this.r.getContext(), e = c.getExtension('WEBGL_debug_renderer_info'); n = String(e ? c.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''); } catch {} return this._gpu = n.replace(/^ANGLE \((.*)\)$/, '$1').split(',').slice(0, 2).pop().replace(/\s*(Direct3D|OpenGL|\(0x).*$/, '').trim().slice(0, 44); }
}
