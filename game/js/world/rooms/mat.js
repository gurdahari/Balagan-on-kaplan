// Materials of the rooms behind the shop fronts. One draw call for everything solid: the light of the lamps and of the window is baked into the corners (shape.js),
// the picture adds the soft corners of the room, the feet of people on the floor and what shiny things mirror: the room itself, its lamps and its window.
// No sun, no shadow maps, no lights of three.js: a room costs a quarter of what the same surface costs outside.
import { THREE, U } from '../../render/shared.js';
import { loadJSON, loadBitmap } from '../../core/util.js';
export const LAMPS = 8, FEET = 8;
export let GOODS = { cells:{}, sets:{} };
let pic = null;
export const goodsPicture = () => pic || white();
/** pictures of goods, posters and screens (tools/rooms/goods.py) */
export const goodsReady = Promise.all([loadJSON('assets/tex/goods.json'), loadBitmap('assets/tex/goods.webp')]).then(([j, b]) => { GOODS = j; const c = document.createElement('canvas'); c.width = b.width; c.height = b.height; c.getContext('2d').drawImage(b, 0, 0); b.close?.(); pic = new THREE.CanvasTexture(c); pic.flipY = false; pic.colorSpace = THREE.SRGBColorSpace; pic.anisotropy = 4; pic.generateMipmaps = true; pic.minFilter = THREE.LinearMipmapLinearFilter; pic.onUpdate = () => { c.width = c.height = 1; pic.onUpdate = null; }; }).catch(e => console.warn('goods', e.message));
const VS = /* glsl */`
attribute vec4 color,aK; uniform vec4 uDoor[10],uCr,uR; varying vec3 vP,vN,vC; varying vec2 vI,vT; varying float vA; flat varying int vL; flat varying float vX; flat varying vec3 vE;
void main(){ vec3 p=position,n=normal; vL=int(aK.x+.5); vX=aK.w;
 if(vL<50&&vX>.5&&vX<10.5){ vec4 d=uDoor[int(vX-.5)]; float s=sin(d.z),c=cos(d.z); vec2 q=p.xz-d.xy; p.xz=vec2(q.x*c+q.y*s,q.y*c-q.x*s)+d.xy; p.x+=d.w; n.xz=vec2(n.x*c+n.z*s,n.z*c-n.x*s); }
 // what a car has flattened behind the front (fx/damage.js): from x to y along the street, z metres deep; piers, sills, frame and glass of the front are gone. w = how deep the front itself is in cm*10 + height up to which it is gone
 if(uCr.w>.5&&p.z<-.02){ float kx=min(p.x-uCr.x,uCr.y-p.x),kz=p.z+uCr.z; if(kx>0.&&p.z>-floor(uCr.w*.1)*.01&&vL!=45&&vL<60&&max(max(abs(n.x),abs(n.y)),abs(n.z))>.99) p.y=max(p.y,mod(uCr.w,10.));
  else if(kx>-.4&&kz>-.4&&p.y>.05&&p.y<2.2&&abs(p.x)<uR.x-.14){ float k=smoothstep(-.4,0.,kx)*smoothstep(-.4,0.,kz); vec3 h=fract(sin(vec3(dot(floor(p*5.),vec3(12.99,78.23,37.72)),dot(floor(p*5.),vec3(39.35,11.13,83.16)),dot(floor(p*5.),vec3(73.16,52.24,9.15))))*43758.55); p.y=mix(p.y,.02+p.y*.09+h.x*h.x*.30,k); p.x+=(h.y-.5)*.34*k; p.z-=h.z*.2*k; n=normalize(n+(h-.5)*1.4*k); } }
 vP=p; vN=n; vC=pow(color.rgb,vec3(2.2)); vA=color.a; vI=vec2(aK.y/128.,aK.z/255.); vT=uv; vE=(cameraPosition-modelMatrix[3].xyz)*mat3(modelMatrix); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`;
const ROOM = /* glsl */`
precision mediump sampler2DArray;
uniform vec4 uR,uWin; uniform vec3 uRW,uRF,uRC,uLc,uFogCol; uniform vec3 uLp[${LAMPS}],uFt[${FEET}]; uniform float uNight,uTime,uSkyK; uniform vec2 uMo;
// evening light of bars and restaurants (uMo.x 0..1, uMo.y = 1/how bright the room is on the whole): the room goes down to less than half, what lies right under a lamp or on the shelf of the bar stays, the ceiling is dark
float lamp(float l,float up){ return mix(l,.41*pow(l*uMo.y,1.8)*(up<-.5?.5:1.)+.012,uMo.x); }
varying vec3 vP,vN,vC; varying vec2 vI,vT; varying float vA; flat varying int vL; flat varying float vX; flat varying vec3 vE;
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
// what is seen from p in direction r inside the empty room; b = blur 0..1
vec3 around(vec3 p,vec3 r,float b){
 vec3 hi=vec3(uR.x,uR.y,0.),lo=vec3(-uR.x,0.,-uR.z); p=clamp(p,lo+.01,hi-.01); r+=vec3(1e-5); vec3 t3=(mix(lo,hi,step(vec3(0.),r))-p)/r; float t=min(t3.x,min(t3.y,t3.z)); vec3 q=p+r*t; float lv=(.12+.88*uR.w)*(1.-.62*uMo.x); vec3 e;
 if(t==t3.y){ if(r.y>0.){ e=uRC*uLc*lv*.34; float w=.012+b*b*1.6; for(int i=0;i<${LAMPS};i++){ vec2 d=q.xz-uLp[i].xy; e+=uLc*uR.w*uLp[i].z*exp(-dot(d,d)/w)*(3.2/(1.+b*22.)); } } else e=uRF*(uLc*lv*.62+uFogCol*uSkyK*.35*exp(q.z*.45)); }
 else if(t==t3.z&&r.z>0.){ float s=.02+b*.5,k=smoothstep(uWin.x-s,uWin.x+s,q.x)*smoothstep(uWin.y+s,uWin.y-s,q.x)*smoothstep(uWin.z-s,uWin.z+s,q.y)*smoothstep(uWin.w+s,uWin.w-s,q.y); e=mix(uRW*uLc*lv*.4,uFogCol*mix(.45,1.05,smoothstep(.6,2.2,q.y)),k); }
 else e=uRW*(uLc*lv*(.36+.24*smoothstep(0.,1.6,q.y))+uFogCol*uSkyK*.22*exp(q.z*.4)); return e; }
vec3 dayl(){ return uFogCol*vec3(1.22,1.13,1.)*uSkyK; }
// what lies right under a lamp or at the window stays below white: above the light of the room it rises ever slower, to 1.25 times at most
vec3 soft(vec3 l){ float a=dot(l,vec3(.3,.6,.1)),m=dot(uLc,vec3(.3,.6,.1))*.9; return a>m?l*(m+(a-m)/(1.+(a-m)/(m*.38)))/a:l; }
`;
const FS = ROOM + /* glsl */`
uniform sampler2DArray mC; uniform sampler2D tG; uniform float mS[32]; uniform vec3 uMe;
// a door leaf right before the lens, or between the lens and the hero (uMe = where he stands, z = 1 when he is here), thins out
void leaf(){ float k=smoothstep(.5,2.1,distance(vP,vE)); if(uMe.z>.5){ vec3 m=vec3(uMe.x,1.1,uMe.y)-vE; float t=dot(vP-vE,m)/dot(m,m); if(t>0.&&t<.96) k=min(k,.1+.9*smoothstep(.5,1.2,distance(vP,vE+m*t))); } if(k<.99&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>k) discard; }
void main(){ if(vL<50&&vX>.5) leaf();
 vec3 N=normalize(vN); if(!gl_FrontFacing) N=-N; vec3 A=abs(N),c=vC; float gl=0.,bl=.5,me=0.; vec2 q=A.y>.55?vP.xz:A.x>A.z?vec2(vP.z,vP.y):vP.xy; vec3 V=normalize(vE-vP);
 if(vL==50){ gl_FragColor=vec4(c*vX*.0314*(.02+.98*uR.w),1.); return; } if(vL==51){ gl_FragColor=vec4(c*vX*.0314,1.); return; }
 if(vL<32){ float l=float(vL); vec2 u=q*mS[vL]; vec3 t=texture(mC,vec3(u.x,-u.y,l)).rgb,m=textureLod(mC,vec3(.5,.5,l),12.).rgb; c*=mix(vec3(1.),min(t/max(m,vec3(.02)),vec3(2.6)),vL==9?.30:vL==17?.55:.92); float w=vn(q*.9)*.6+vn(q*3.7)*.4; c*=.93+.14*w; 
  if(vL==13||vL==14||vL==27){ gl=vL==13?.55:.9; bl=vL==13?.22:.10; } else if(vL==15||vL==30){ gl=.42; bl=.34; } else if(vL==29){ gl=.8; bl=.12; } else if(vL==26){ me=.75; bl=.30; } else if(vL==8){ gl=.22; bl=.5; } else if(vL==25) gl=.12; bl*=.75+.5*w; }
 else if(vL<40){ vec2 z=vL==32?vec2(.10):vL==33?vec2(.20,.075):vL==34?vec2(.026):vL==35?vec2(.45):vL==36?vec2(.12,40.):vL==37?vec2(.045,40.):vec2(.20),k=q/z; if(vL==33) k.x+=.5*mod(floor(k.y),2.); vec2 e=(.5-abs(fract(k)-.5))*z; float s=min(z.x,z.y),px=length(fwidth(q)),fa=1.-smoothstep(.12,.45,px/s),j=(1.-smoothstep(s*.012+.0012,s*.012+.0012+max(px,s*.02),min(e.x,e.y)))*fa,h=h12(floor(k))-.5,lu=dot(c,vec3(.3,.6,.1));
  if(vL==37){ c*=1.+.34*fa*sin(k.x*6.2832); me=.30; bl=.34; } else { if(vL==38){ vec2 p=fract(k)-.5; float r=length(p),a=atan(p.y,p.x),f=smoothstep(.03,.0,r-.20-.13*cos(a*8.)),d=smoothstep(.03,.0,.62-length(abs(p)-vec2(.0))-.0)*.8; c=mix(c,vec3(.78,.72,.64),max(f,d)*fa+.45*(1.-fa)); c=mix(c,vec3(.42,.05,.04),smoothstep(.02,.0,r-.085)*fa); }
   c*=1.+h*(vL==34?.34:vL==36?.16:.09); c=mix(c,lu>.30?c*.60:mix(c,vec3(.30,.29,.27),.30),j); gl=vL==36?.18:vL==35?.42:vL==38?.35:.95; bl=vL==35||vL==38?.24:vL==36?.45:.09; } }
 else if(vL>=60){ vec4 t=texture(tG,vT); c*=t.rgb; if(vL==61){ float f=.90+.10*sin(uTime*2.+vP.x); gl_FragColor=vec4(c*vX*.0314*f+c*.02,1.); return; } if(vL==62){ gl=.6; bl=.12; } else { gl=.10; bl=.5; } }
 else if(vL==40){ c*=.94+.12*vn(q*2.3); } else if(vL==41){ gl=.40; bl=.32; } else if(vL==42){ gl=1.; bl=.07; } else if(vL==43){ me=.8; bl=.26; } else if(vL==44){ me=1.; bl=.03; } else if(vL==45){ c*=.86+.22*vn(q*31.)+.06*vn(q*4.); float f=1.-max(dot(N,V),0.); c*=1.+.35*f*f; } else if(vL==46){ gl=.25; bl=.4; } else if(vL==47){ gl_FragColor=vec4(around(vP,reflect(-V,N),0.)*vec3(.90,.94,.93),1.); return; }
 // soft corners: how near are the other sides of the room
 vec3 a=vec3(uR.x-abs(vP.x),min(vP.y,uR.y-vP.y),min(-vP.z,uR.z+vP.z)); a=mix(max(a,0.),vec3(9.),step(.5,A)); vec3 k=1.-vec3(.34,.40,.34)*exp(-a*4.6); float ao=k.x*k.y*k.z;
 if(N.y>.9&&vP.y<.09) for(int i=0;i<${FEET};i++){ vec2 d=vP.xz-uFt[i].xy; float l=dot(d,d); ao*=1.-uFt[i].z*(.62*exp(-l*26.)+.30*exp(-l*4.6)); }
 vec3 li=soft(uLc*lamp(vI.x,N.y)*uR.w+dayl()*vI.y+vec3(.010,.011,.013)),o=c*li*ao*(1.-.85*me);
 if(gl+me>.01){ vec3 r=reflect(-V,N); float nv=clamp(dot(N,V),0.,1.),f=pow(1.-nv,5.),oc=vA*(.35+.65*ao); vec3 e=around(vP,r,bl); o+=e*oc*(gl*(.035+.62*f*(1.-bl))+me*mix(c,vec3(1.),f*.5)*1.25); }
 gl_FragColor=vec4(o,1.); }`;
const GLASS = ROOM + /* glsl */`
void main(){ vec3 N=normalize(vN),V=normalize(vE-vP); if(dot(N,V)<0.) N=-N; float f=pow(1.-clamp(dot(N,V),0.,1.),5.); vec3 e=around(vP,reflect(-V,N),0.); float t=vA; vec3 li=uLc*lamp(vI.x,0.)*uR.w+dayl()*vI.y;
 float s=.05+.90*f; gl_FragColor=vec4(e*s+vC*li*t,min(1.,t+s*.55)); }`;
/** the two materials of one place in the pool: they share the program, every place has values of its own */
export function roomMaterials(g) {
  const T = g.ground.tex, m = roomMaterials.m ||= (() => { const m = new Float32Array(32); T.info.forEach(k => m[k.i] = 1/k.metres); return m; })(), v = (n, k) => Array.from({ length:n }, () => k === 4 ? new THREE.Vector4() : new THREE.Vector3(0, 0, 0));
  const u = { uR:{value:new THREE.Vector4(2,3,8,1)}, uWin:{value:new THREE.Vector4(-1.4,1.4,.3,2.5)}, uRW:{value:new THREE.Color(.6,.58,.54)}, uRF:{value:new THREE.Color(.3,.28,.25)}, uRC:{value:new THREE.Color(.7,.7,.68)}, uLc:{value:new THREE.Color(1.5,1.36,1.16)}, uSkyK:{value:1}, uMo:{value:new THREE.Vector2(0, 1)}, uLp:{value:v(LAMPS)}, uFt:{value:v(FEET)}, uDoor:{value:v(10, 4)}, uCr:{value:new THREE.Vector4()}, uMe:{value:new THREE.Vector3()}, uFogCol:U.uFogCol, uNight:U.uNight, uTime:U.uTime, mC:{value:T.c}, mS:{value:m}, tG:{value:pic || white()} };
  const solid = new THREE.ShaderMaterial({ uniforms:u, vertexShader:VS, fragmentShader:FS, side:THREE.FrontSide }), glass = new THREE.ShaderMaterial({ uniforms:u, vertexShader:VS, fragmentShader:GLASS, transparent:true, depthWrite:false, side:THREE.DoubleSide, blending:THREE.CustomBlending, blendSrc:THREE.OneFactor, blendDst:THREE.OneMinusSrcAlphaFactor }); solid.name = 'room'; glass.name = 'roomglass'; return { u, solid, glass };
}
// soft light around bulbs: points without a picture, one draw call for a room; size in metres, the same from near and far
const HV = /* glsl */`attribute vec4 aC; uniform float uMo,uOn; uniform vec2 uRes; varying vec3 vC; void main(){ vec4 p=modelViewMatrix*vec4(position,1.); float z=max(.2,-p.z); p.z+=.07; gl_Position=projectionMatrix*p; gl_PointSize=min(700.,aC.w*uRes.y*.5*projectionMatrix[1][1]/z); vC=aC.rgb*uOn*(.45+.55*uMo)*smoothstep(.2,1.,z); }`, HF = /* glsl */`varying vec3 vC; void main(){ vec2 d=gl_PointCoord*2.-1.; float r=dot(d,d); if(r>1.) discard; gl_FragColor=vec4(vC*(exp(-r*4.2)*.72+exp(-r*34.)*.6)*(1.-r),1.); }`;
export const haloMaterial = () => new THREE.ShaderMaterial({ uniforms:{ uRes:U.uRes, uMo:{value:0}, uOn:{value:1} }, vertexShader:HV, fragmentShader:HF, transparent:true, depthWrite:false, blending:THREE.CustomBlending, blendSrc:THREE.OneFactor, blendDst:THREE.OneFactor });
let W1 = null; const white = () => { if (!W1) { W1 = new THREE.DataTexture(new Uint8Array([255,255,255,255]), 1, 1); W1.colorSpace = THREE.SRGBColorSpace; W1.needsUpdate = true; } return W1; };
export const lin = h => { const v = parseInt(h.slice(1), 16); return [v>>16&255, v>>8&255, v&255].map(c => Math.pow(c/255, 2.2)); };
