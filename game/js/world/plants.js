// Trees and shrubs. The plants themselves are grown by tools/textures/trees.mjs, the foliage pictures and barks come from plants.py and bark.py.
// All kinds share one data texture (4 texels per corner) and the same number of faces per level, so every level is one draw call for the whole city:
//   near = wood + sprays + dark core, middle = boughs + core + thin wood, far = pictures of the near model, taken at start-up from four sides.
// A spray shrinks away at its own distance while the bough that replaces it grows, so nothing pops. Light: how many leaves lie between a place in the crown
// and the sun is known per corner (t = c0 + c.d); near, middle and far use the same leafLight(), so a tree keeps its colour when one walks up to it.
import { Rack } from '../render/multi.js';
import { THREE, U, Q, GLSL_PARS, GLSL_BASE, GLSL_CSM } from '../render/shared.js';
import { rng, clamp, hash, loadBitmap, loadJSON, loadPack } from '../core/util.js';
import { footing } from './feet.js';
const LV = ['W0','S','M','K','W1','W2','L'], W2 = 2048, D3 = 4.6, DS = 1.6;   // distances where a level ends, as multiples of the first (DS: shadows)
const LOD = { low:17, medium:22, high:27, ultra:34 }, TILE = { low:88, medium:128, high:128, ultra:160 };
// what the map calls a tree: [plants with their crown radius on the map, share]; R0 = crown radius the map means at scale 1
const R0 = [5.2, 4.6, 5.4, 3.4, 3.2, 1.7, 2.4, 1.0, 1.2, 1.3, 4.2, 3.6], BIG = { ficus:'ficus_y', sissoo:'sissoo_y', poinciana:'poin_y', brachy:'brachy_y' };
const MIX = [[['ficus',1]], [['sissoo',1]], [['tipuana',1]], [['pine',1]], [['date',1]], [['washi',1]], [['olive',.42],['citrus',.24],['bauhinia',.34]], [['bush',.68],['hibiscus',.32]], [['bougain',.55],['oleander',.30],['hibiscus',.15],['pot_ball',0],['pot_tree',0],['pot_bush',0],['pot_flow',0]], [['cypress',1]], [['jacaranda',.58],['poinciana',.42]], [['brachy',.70],['eucalypt',.18],['bauhinia',.12]]];
// barks (tools/textures/photo.py): how many metres of trunk one picture goes around, and its relief as a share of that
const BARK = [1.2, 1.0, 1.5, 1.5, 1.1, 1.2, 1.1, 1.0, 1.0], RELIEF = [.020, .036, .034, .034, .034, .018, .012, .055, .020];
// how a trunk widens where it enters the ground: all around, along its roots, how high (metres at a trunk of 30 cm half width)
const FOOT = { ficus:[.18, .95, .30], sissoo:[.14, .85, .26], tipuana:[.14, .95, .30], pine:[.12, .60, .22], olive:[.22, .90, .24], citrus:[.10, .60, .20], bauhinia:[.10, .65, .20], cypress:[.12, .45, .20], jacaranda:[.14, .80, .24], poinciana:[.16, 1.0, .34], poin:[.10, .60, .2], brachy:[.20, .45, .30], eucalypt:[.18, .65, .30], date:[.30, .05, .16], washi:[.34, .04, .22] }, FY = [[-.30, 0, .06, .16, .34, .62, 1], [-.30, 0, .13, .40, 1], [-.30, 0, .28, 1]];
const FIT = '2.5', TRANS = '.34', SCAT = '.045', BEND = '.42';   // light through a leaf, light that wanders on inside the crown, how much a leaf takes the direction of the crown's surface
const VPARS = GLSL_BASE + GLSL_CSM + /* glsl */`
float csmV(vec3 w){ vec3 c=(csmM[0]*vec4(w,1.)).xyz,q=abs(c-.5); if(max(q.x,q.y)<.485&&c.z<1.) return texture(csm0,c);
 #if CASCADES>1
 c=(csmM[1]*vec4(w,1.)).xyz; q=abs(c-.5); if(max(q.x,q.y)<.49&&c.z<1.) return texture(csm1,c);
 #endif
 #if CASCADES>2
 c=(csmM[2]*vec4(w,1.)).xyz; q=abs(c-.5); if(max(q.x,q.y)<.495&&c.z<1.) return texture(csm2,c);
 #endif
 return 1.; }`;
const HEAD = /* glsl */`
uniform highp usampler2D tV; uniform vec4 uMod[NM*2]; uniform vec3 uEye; uniform vec2 uLod; uniform float uGust; attribute vec4 aP,aQ;
flat varying vec2 vK; varying vec4 vU,vA,vB,vC,vD,vE,vF; varying vec3 vW;
vec3 octD(vec2 e){ vec3 v=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y); float t=max(-v.y,0.); v.x+=v.x>=0.?-t:t; v.z+=v.z>=0.?-t:t; return normalize(v); }
vec2 b2(uint v){ return vec2(float(v>>8),float(v&255u))/255.; }
vec3 pt(uvec3 u){ return vec3(u)*(20./65535.)-vec3(10.,1.5,10.); }
float rise(float a,float b,float x){ return clamp((x-a)/(b-a),0.,1.); }
float skyVis(vec3 w,out vec3 lamp){ // how much sky the houses leave open here, and the light of the lamps: they hang as high as the crowns, only the tops stay dark
  vec2 m=(w.xz-uMapR.xy)*uMapR.zw; float v0=textureLod(uAO,m,0.).r,gH=w.y-terH(w.xz),hk=clamp(gH/34.,0.,1.),vis=mix(v0,1.,hk*(2.-hk)*.9); lamp=vec3(0.);
  if(uLampK>.001){ vec3 L=textureLod(uLight,m,0.).rgb; lamp=L*L*uLampK*mix(.52,.22,smoothstep(5.,13.,gH)); } return mix(vis*.85+.02,1.,vis*vis); }`;
// ------------------------------------------------ near and middle: every corner comes from the data texture
const VS = /* glsl */`
// a leaf card seen edge-on turns around its twig towards the eye (at most 31 degrees) and is gone at the moment it flips: no flat strokes in the crown
void face(inout vec3 p,vec3 o,inout vec3 N,vec3 D,vec3 v){ vec3 W=cross(D,N),q=p-o; float c=dot(N,v),w=dot(W,v),l=sqrt(c*c+w*w)+1e-4,a=abs(c)/l,f=.55*(1.-a)*(1.-a)*sign(c*w),cs=cos(f),sn=sin(f); vec3 n=N*cs+W*sn;
  p=o+(D*dot(q,D)+(W*cs-N*sn)*dot(q,W)+n*dot(q,N))*rise(.02,.14,a)*rise(.08,.3,l); N=n; }
void main(){
 #ifdef BAKE
  int m=int(aM); float tone=.5,s=1.,rho=.2; mat3 R=mat3(1.); vec3 O=vec3(0.);
 #elif defined(USE_INSTANCING)
  int m=int(aI.w); float tone=fract(aI.w), s=length(instanceMatrix[0].xyz); mat3 R=mat3(instanceMatrix)/s; vec3 O=instanceMatrix[3].xyz; float rho=.2;
 #else
  int m=int(aQ.z); float tone=fract(aQ.z), s=aP.w; mat3 R=mat3(aQ.x,0.,-aQ.y,0.,1.,0.,aQ.y,0.,aQ.x); vec3 O=aP.xyz; float rho=aQ.w;
 #endif
  vec4 M0=uMod[m*2],M1=uMod[m*2+1];
  #if !defined(USE_INSTANCING)&&!defined(BAKE)
  rho=distance(uEye,O+vec3(0.,M0.w*s*.6,0.))/(uLod.x*M1.x*mix(1.,s,.7));
  #endif
  int id=(int(M0.x)+gl_VertexID)*4; ivec2 q=ivec2(id&2047,id>>11); uvec4 a=texelFetch(tV,q,0),b=texelFetch(tV,q+ivec2(1,0),0),c=texelFetch(tV,q+ivec2(2,0),0),d=texelFetch(tV,q+ivec2(3,0),0);
  int fl=int(a.w),ty=fl&3,lv=(fl>>2)&7; float th=float(fl>>8)/255.; vec2 t2=b2(b.w),nk; vec3 p=pt(a.xyz); float k=1.;
  float e1=.80+.20*th,e3=${D3.toFixed(1)}*(.84+.16*th);
  #if defined(BAKE)
   k=lv==2?0.:1.;
  #elif defined(SHADOW)
   // a shadow needs less: boughs near by, larger ones further away
   { float e=${DS.toFixed(1)}*(.80+.20*t2.x); k=ty==3?(lv==2?step(rho,${DS.toFixed(1)}):lv==6?step(${DS.toFixed(1)},rho):0.):lv==2?1.-rise(e-.25,e,rho):lv==6?rise(e-.40,e-.15,rho):lv==5||rho<${DS.toFixed(1)}?1.:0.; }
  #else
   if(ty==3) k=lv==1?step(rho,e1):lv==2?step(e1,rho)*(1.-rise(e3*.93,e3,rho)):0.;
   else if(lv==1) k=1.-rise(e1-.12,e1,rho); else if(lv==2) k=rise(e1-.17,e1-.05,rho)*(1.-rise(e3*.93,e3,rho)); else if(lv==3) k=1.-rise(e3*.90,e3*.97,rho); else if(lv==6) k=0.; else if(lv>3) k=rho<${(D3*.96).toFixed(2)}?1.:0.;
  #endif
  if(k<.004){ gl_Position=vec4(2.,2.,2.,1.); return; }
  vec2 mi=b2(d.w); vec3 N=octD(b2(c.x)*2.-1.),D=octD(b2(c.y)*2.-1.);
  if(ty==2){ vec3 o=pt(b.xyz); p=o+(p-o)*k;
  #if defined(BAKE)
   face(p,o,N,D,vec3(aP.x,0.,aP.y));
  #elif !defined(SHADOW)
   vec3 v=cameraPosition-O-R*(o+D*.3)*s; float l=length(v); face(p,o,N,D,(v/l)*R); p=o+(p-o)*rise(.3,1.2,l);
  #endif
  }
  vec3 n0=N; N=R*N; D=R*D; vec3 wp=O+R*p*s; float h=p.y*s;
  // wind: the whole tree leans, limbs swing, leaves flutter
  float out1=clamp(length(p.xz)*.3+max(p.y-M0.z,0.)*.08,0.,1.),g=1.+uGust,ph=O.x*.35+O.z*.27; vec3 sw=vec3(sin(uTime*1.15+ph)+.4*sin(uTime*2.7+ph*2.1),0.,cos(uTime*.97+ph*1.3)+.4*sin(uTime*3.1+ph))*(h*h*.0004*g)+vec3(sin(uTime*1.7+wp.x*.8+wp.z*.6),.7*sin(uTime*2.1+wp.x*.5-wp.z*.9),cos(uTime*1.5+wp.z*.8+wp.y*.7))*(out1*.020*g); wp+=sw;
  if(ty>1) wp+=N*sin(uTime*(3.6+3.*t2.y)+t2.y*40.+mi.y*2.5)*mi.y*.018*g*s;
  vec3 V=normalize(cameraPosition-wp); float x=0.; vU=vec4(vec2(c.z,c.w)/65535.,1.,1.);
  if(ty==1){ x=(fl&32)!=0?1.:-1.; float r=float(b.x)*(1./20000.)*s; vec3 S=cross(D,V); S/=max(length(S),.02); 
   #ifndef SHADOW
    { float px=distance(cameraPosition,wp)*uLod.y; r=max(r,px*.52)*smoothstep(.10,.30,r/px); } // twigs thinner than a third of a pixel are left out
   #endif
   wp+=S*x*r; N=V; D=S; }
  gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.); vW=wp; vK=vec2(ty>1?0.:float(ty)+1.,floor(mi.x*255.+.5));
 #ifdef SHADOW
  vB=vec4(0.,0.,0.,.42);
 #elif defined(BAKE)
  { vec2 f0=b2(d.x),f1=b2(d.y); vec3 cc=vec3(f0.y,f1)*2.-1.; float r=0.; vec3 to=vec3(aP.x,0.,aP.y),rt=vec3(to.z,0.,-to.x); vec3 T=octD(b2(c.y)*2.-1.); N=n0;
    if(ty==1){ r=max(float(b.x)/20000.,M1.y/TS*.12); vec3 S=normalize(cross(T,to)+1e-4); p+=S*x*r; N=to; vB.xyz=S; } else vB.xyz=cross(T,N)*((fl&64)!=0?-1.:1.);
    vec2 u=vec2(dot(p,rt)/M1.y*.5+.5,(p.y+.15)/M1.z); vA=vec4(N,f0.x); vB.w=0.; vC=vec4(T,x); vD=vec4(0.,0.,0.,ty>1?(fl&128)!=0?-1.:.80+.36*mi.x:.95); vE=vec4(cc,0.); vF=vec4(to,0.); vU.z=b2(d.z).x; gl_Position=vec4((aQ.xy+u*aQ.zw)*2.-1.,-dot(p,to)*.05,1.); }
 #else
  vec2 f0=b2(d.x),f1=b2(d.y),sg=b2(d.z); vec3 cc=(vec3(f0.y,f1)*2.-1.)*6.,L=uSun*R; float tau=clamp(f0.x*6.+dot(cc,L),0.,8.); if(lv==2){ tau*=.48; sg.x=pow(sg.x,.55); }   // a bough stands for the sprays around it, most of them lie further out
  // the shadow of houses and of the neighbours is looked up where the ray to the sun leaves the crown
  vec3 ax=vec3(M0.y*1.16,(M0.w-M0.z)*.55+.3,M0.y*1.16),e=(p-vec3(0.,(M0.w+M0.z)*.5,0.))/ax,l=L/ax; float A=dot(l,l),B=dot(e,l),C=dot(e,e)-1.,di=B*B-A*C,far=di>0.?max(0.,(-B+sqrt(di))/A):0.;
  float nd=dot(N,V); if(ty>1&&lv<6) far+=.2; float sh=csmV(wp+uSun*(far*s+.25));
  vec3 X=ty==1?D:cross(D,N)*((fl&64)!=0?-1.:1.); vA=vec4(N,tau); vB=vec4(X,mix(1.05,.42,rise(.08,.36,abs(nd)))); if(ty==3) vB.w=.40; vC=vec4(ty==1?R*octD(b2(c.y)*2.-1.):D,ty==1?x:sh);
  vE.w=skyVis(wp,vD.xyz);
 #ifndef USE_INSTANCING
  if(aQ.w>.5){ vE.w=0.; vD.xyz=uIndoorCol*1.05; sh=0.; } // stands in a room
 #endif
  vE.xyz=R*cc; vU.z=ty>1?sg.x:mix(1.,sg.x*.8+.2,rise(M0.z-3.,M0.z,p.y)); vU.w=(ty>1?exp(-max(f0.x*6.-cc.y,0.)*.6):.5)*mix(.15,1.,sh);
  vD.w=ty>1?(fl&128)!=0?-1.:(.80+.36*mi.x)*mix(.86,1.12,tone):(h<.6?.66+.34*rise(-.05,.5,h):1.)*mix(.9,1.1,tone); if(ty==1) vB.w=sh*exp(-tau*.8);
  vec3 f=fogApply(vec3(0.),wp); vF=vec4(f,fogApply(vec3(1.),wp).g-f.g);
 #endif
}`;
const LEAFLIGHT = /* glsl */`
#define RECIPROCAL_PI .31830989
/* light on leaves, the same near and far. a colour; m mean normal, shorter where a pixel holds many leaves; lit share of them in the sun; tau how many lie between here and the sun; k how far a leaf lies on top of its neighbours (mean 1) */
vec3 ambient(vec3 n,float open,float vis,float gnd,vec3 lamp){ vec3 s=max(uSky[0]+uSky[1]*n.x+uSky[2]*n.y+uSky[3]*n.z,vec3(0.))*vis*open+uGround*uSunCol*min(uSun.y*1.4,1.)*(.25+.75*vis)*gnd*(.10-.06*n.y)*${FIT};
  // FIT: next to sunlit ground walls get far more light from below than a path tracer gives them (shared.js), crowns follow them; 1. = what the path tracer says
  return (s*mix(vec3(1.),vec3(1.2,1.5,1.2),uNight*step(.001,vis))+lamp*(.16+.84*open)*(.78-.36*n.y)*vec3(.92,1.14,.95))*mix(1.,1.25,uNight); } // night: the glow of the city keeps crowns dark green, lamps light them from below
// .036: the waxy leaf mirrors some sky, that makes crowns look dusty in the shade
vec3 leafLight(vec3 a,vec3 m,float lit,float tau,float sh,vec3 amb,float k){
  float d=dot(m,uSun),e=sqrt(d*d+.25*max(1.-dot(m,m),0.)); vec3 tr=a*vec3(1.30,1.32,.55)*smoothstep(.97,1.08,a.g/max(a.r,1e-4)); // bark lets nothing through
  return uSunCol*(sh*RECIPROCAL_PI)*(lit*(a*(e+d)*.5+tr*(e-d)*${TRANS})+tr*exp(-tau*.55)*${SCAT})+(a+.036-.018*uNight)*amb*k;
}`;
/** no leaves inside the room the camera is in (world/rooms, Rooms.shear): middle of the front and direction, half width, depth, on */
const INDOORS = 'uniform vec4 uRoom[2]; bool indoors(vec3 w){ vec2 q=w.xz-uRoom[0].xy; float b=q.x*uRoom[0].w+q.y*uRoom[0].z; return abs(q.x*uRoom[0].z-q.y*uRoom[0].w)<uRoom[1].x&&b<-.05&&b>-uRoom[1].y; }\n';
const FS = INDOORS+/* glsl */`
uniform sampler2D tC,tN; uniform highp sampler2DArray tB; uniform float uDep[9]; uniform vec2 uTs;
flat varying vec2 vK; varying vec4 vU,vA,vB,vC,vD,vE,vF; varying vec3 vW;
${LEAFLIGHT}
float level(){ vec2 d=max(abs(dFdx(vU.xy)),abs(dFdy(vU.xy)))*uTs; return max(0.,log2(max(d.x,d.y))); }
vec3 leafN(vec3 m,vec3 V){ vec2 q=m.rb*2.-1.; vec3 N=normalize(vA.xyz),n=normalize(vB.xyz)*q.x+normalize(vC.xyz)*q.y+N*sqrt(max(1.-dot(q,q),.06)); n*=dot(N,V)<0.?-1.:1.; return normalize(mix(normalize(n),-vE.xyz/max(length(vE.xyz),.01),${BEND})); }
vec3 leafC(vec3 a){ return vD.w<0.?dot(a,vec3(.35,.5,.15))*vec3(1.55,1.12,.70):a*vD.w; }
void main(){
 #if !defined(SHADOW) && !defined(BAKE)
  if(uRoom[1].x>0.&&indoors(vW)) discard;
 #endif
  if(vK.x<.5){ // leaf
    vec4 t=texture2D(tC,vU.xy,-.6); float al=t.a;
   #ifdef SHADOW
    // where a leaf is smaller than a point of the shadow map, the share of light that gets through decides by chance, point by point: spots of sun instead of a closed slab
    float L=level(); vec2 h=floor(vU.xy*uTs*exp2(-floor(L+.5))); if(al<mix(.42,.10+.80*fract(sin(dot(h,vec2(12.9898,78.233)))*43758.5453),clamp(L*.6-.6,0.,1.))) discard; gl_FragColor=vec4(1.);
   #elif defined(BAKE)
    if(al<.42) discard; vec3 n=leafN(texture2D(tN,vU.xy).rgb,vF.xyz),rt=vec3(vF.z,0.,-vF.x); gl_FragColor=vec4(sqrt(leafC(t.rgb)),1.); gB=vec4(dot(n,rt)*.5+.5,n.y*.5+.5,dot(n,vF.xyz)*.5+.5,vU.z); gC=vec4(dot(vE.xyz,rt)*.5+.5,vE.y*.5+.5,dot(vE.xyz,vF.xyz)*.5+.5,vA.w);
   #else
    #ifdef A2C
     al=clamp((al-vB.w)/max(fwidth(al),1e-3)+.5,0.,1.); if(al<.03) discard;
    #else
     if(al<vB.w) discard; al=1.;
    #endif
    vec3 m=texture2D(tN,vU.xy).rgb,V=normalize(cameraPosition-vW),n=leafN(m,V),a=leafC(t.rgb); float lv=clamp(level()*.36,0.,1.),tau=max(vA.w,0.),p=exp(-tau),w=min(mix(.15,.5,lv),min(p,1.-p)+.02),lit=clamp((m.g-1.+p)/(2.*w)+.5,0.,1.);
    vec3 amb=ambient(n,vU.z,vE.w,vU.w,vD.rgb),c=leafLight(a,n*(1.-.42*lv),lit,tau,vC.w,amb,.45+1.1*m.g);
    float nv=max(dot(n,V),0.),gl=1.-lv; vec3 H=normalize(uSun+V); c+=uSunCol*(vC.w*lit*gl*step(0.,dot(n,uSun))*pow(max(dot(n,H),0.),30.)*.05)+amb*(.02+.16*pow(1.-nv,4.))*gl*m.g; // waxy leaves shine a little
    gl_FragColor=vec4(c*vF.w+vF.rgb,al);
   #endif
  } else { // wood
   #ifdef SHADOW
    gl_FragColor=vec4(1.);
   #else
    float ly=vK.y; vec2 u=vU.xy*vec2(16.,32.); vec4 t=texture(tB,vec3(u,ly));
   #ifdef BAKE
    vec3 N=normalize(vA.xyz),n=vK.x>1.5?normalize(N+normalize(vB.xyz)*vC.w*.9):N,rt=vec3(vF.z,0.,-vF.x); if(dot(n,vF.xyz)<0.) n=-n; gl_FragColor=vec4(sqrt(t.rgb*vD.w),1.); gB=vec4(dot(n,rt)*.5+.5,n.y*.5+.5,dot(n,vF.xyz)*.5+.5,vU.z*.8+.2); gC=vec4(dot(vE.xyz,rt)*.5+.5,vE.y*.5+.5,dot(vE.xyz,vF.xyz)*.5+.5,vA.w);
   #else
    vec3 V=normalize(cameraPosition-vW),N=normalize(vA.xyz),D=normalize(vC.xyz),X; float sh=1.;
    if(vK.x>1.5){ X=normalize(vB.xyz); float x=clamp(vC.w,-1.,1.); N=normalize(X*x+N*sqrt(max(1.-x*x,.02))); sh=vB.w; } else X=cross(N,D);
    vec3 n=N; if(vK.x<1.5){ float e=1./384.,z=uDep[int(ly)]; vec2 g=vec2(texture(tB,vec3(u+vec2(e,0.),ly)).a,texture(tB,vec3(u+vec2(0.,e),ly)).a)-t.a; n=normalize(N-(X*g.x+D*g.y)*z/e*.9); sh=dot(N,uSun)>-.2?csmShadow(vW,N):0.; }
    float nl=max(dot(n,uSun),0.); vec3 a=t.rgb*vD.w; gl_FragColor=vec4(a*(uSunCol*RECIPROCAL_PI*sh*nl+ambient(n,vU.z,vE.w,vU.w,vD.rgb)*(.55+.45*t.a))*vF.w+vF.rgb,1.);
   #endif
   #endif
  }
}`;
// ------------------------------------------------ far: two pictures from the nearest directions, melted into each other
const VFAR = /* glsl */`
varying vec4 vT; varying vec2 vG; varying vec3 vX,vZ;
void main(){
  int m=int(aQ.z); float tone=fract(aQ.z),s=aP.w; vec4 M0=uMod[m*2],M1=uMod[m*2+1]; vec3 O=aP.xyz; vec2 q=vec2(gl_VertexID==1||gl_VertexID==2?1.:0.,gl_VertexID>1?1.:0.);
 #ifdef SHADOW
  vec3 to=normalize(vec3(uSun.x,0.,uSun.z)+vec3(1e-4,0.,0.)),up=vec3(0.,1.,0.);
 #else
  vec3 to=cameraPosition-O; to.y=0.; to=normalize(to+vec3(1e-4,0.,0.));
 #endif
  vec3 rt=vec3(to.z,0.,-to.x),w=O+rt*((q.x*2.-1.)*M1.y*s);
 #ifdef SHADOW
  // upper picture half = crown, seen as the ellipse the sun sees; lower part = trunk, upright
  float y=q.y,yc=(M0.z+M0.w)*.5,hh=(M0.w-M0.z)*.5,se=uSun.y,ce=sqrt(max(1.-se*se,0.)); if(gl_VertexID>3){ int c=gl_VertexID-4; q=vec2(c==1||c==2?1.:0.,c>1?1.:0.); w=O+rt*((q.x*2.-1.)*M1.y*s); y=mix(-.15,M0.z,q.y); w.y+=y*s; } else { y=mix(M0.z-.2,M1.z-.15,q.y); vec3 u=normalize(cross(uSun,rt)); if(u.y<0.) u=-u; w+=vec3(0.,yc*s,0.)+u*((y-yc)/hh*sqrt(hh*hh*ce*ce+M0.y*M0.y*se*se)*s); } q.y=(y+.15)/M1.z;
 #else
  float rho=distance(uEye,O+vec3(0.,M0.w*s*.6,0.))/(uLod.x*M1.x*mix(1.,s,.7)); w.y+=(q.y*M1.z-.15)*s; float h=q.y*M1.z*s,ph=O.x*.35+O.z*.27; w.xz+=vec2(sin(uTime*1.15+ph),cos(uTime*.97+ph*1.3))*h*h*.0004*(1.+uGust);
 #endif
  vec3 lt=vec3(aQ.x*to.x-aQ.y*to.z,0.,aQ.y*to.x+aQ.x*to.z); float f=atan(lt.x,lt.z)/0.78539816+8.,j=floor(f),b=f-j; int j0=int(j)&7,j1=(j0+1)&7;
  float t0=M1.w+float(j0&3),t1=M1.w+float(j1&3); vec2 u0=vec2(j0>3?1.-q.x:q.x,q.y),u1=vec2(j1>3?1.-q.x:q.x,q.y),pad=vec2(.5/TS); u0=mix(pad,1.-pad,u0); u1=mix(pad,1.-pad,u1);
  vT=vec4((vec2(mod(t0,16.),floor(t0/16.))+u0)*uLodF,(vec2(mod(t1,16.),floor(t1/16.))+u1)*uLodF); vK=vec2(j0>3?-1.:1.,j1>3?-1.:1.); vG=vec2(b,1.); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); vW=w; vX=rt; vZ=to;
 #ifndef SHADOW
  vG.y=rise(${(D3*.80).toFixed(2)},${(D3*.95).toFixed(2)},rho); vec3 o=O+vec3(0.,max(q.y*M1.z-.15,M0.z*.8)*s,0.); vA=vec4(csmV(o+uSun*(M0.y*1.3*s+1.)),skyVis(w,vD.xyz),0.,0.); if(aQ.w>.5){ vA.x=vA.y=0.; vD.xyz=uIndoorCol*1.05; } vD.w=mix(.86,1.12,tone); vec3 f0=fogApply(vec3(0.),w); vF=vec4(f0,fogApply(vec3(1.),w).g-f0.g);
 #endif
}`;
const FFAR = INDOORS+/* glsl */`
uniform sampler2D tC,tN,tG; flat varying vec2 vK; varying vec4 vT,vA,vD,vF; varying vec2 vG; varying vec3 vX,vZ,vW;
${LEAFLIGHT}
void main(){
  vec4 a=texture2D(tC,vT.xy),b=texture2D(tC,vT.zw); float al=mix(a.a,b.a,vG.x);
 #ifdef SHADOW
  if(al<.38) discard; gl_FragColor=vec4(1.);
 #else
  if(uRoom[1].x>0.&&indoors(vW)) discard;
  float ia=1./max(al,.04); al=smoothstep(.12,.72,al)*vG.y; if(al<.06) discard; vec3 c=mix(a.rgb,b.rgb,vG.x)*ia; c*=c*vD.w;
  // both pictures hold sums over the leaves of a pixel; the side that is shown mirrored turns its x around
  vec4 p=texture2D(tN,vT.xy),q=texture2D(tN,vT.zw),g=texture2D(tG,vT.xy),h=texture2D(tG,vT.zw); if(vK.x<0.){ p.x=a.a-p.x; g.x=a.a-g.x; } if(vK.y<0.){ q.x=b.a-q.x; h.x=b.a-h.x; }
  p=mix(p,q,vG.x)*ia; g=mix(g,h,vG.x)*ia; vec3 m=p.xyz*2.-1.,e=(g.xyz*2.-1.)*6.; m=vX*m.x+vec3(0.,m.y,0.)+vZ*m.z; e=vX*e.x+vec3(0.,e.y,0.)+vZ*e.z; float tau=max(g.w*6.+dot(e,uSun),0.);
  vec3 o=leafLight(c,m,exp(-tau),tau,vA.x,ambient(m,p.w,vA.y,exp(-max(g.w*6.-e.y,0.)*.6)*mix(.15,1.,vA.x),vD.rgb),1.); gl_FragColor=vec4(o*vF.w+vF.rgb,al);
 #endif
}`;
const ROOM = 24576;                                                          // plants that stand at the same time at most
export class Plants {
  static async load() { const p = new Plants(); [p.bmp, p.nrm, p.bark, p.cards, p.pack] = await Promise.all([loadBitmap('assets/tex/leaves.webp'), loadBitmap('assets/tex/leaves_n.webp'), loadBitmap('assets/tex/bark.webp'), loadJSON('assets/tex/leaves.json'), loadPack('assets/tex/trees.pack.json')]); return p; }
  rect(n) { const r = this.cards.find(q => q.name === n) || this.cards[0]; return [r.x/2048, r.y/2048, (r.x+r.w)/2048, (r.y+r.h)/2048]; }
  /** lms: landmarks; their meta.trees = [x, y, z, kind or name of a species, size, turn] in metres from the origin */
  build(city, tex, R, fields, lms = []) {
    this.R = R; this.fields = fields; const low = R.preset === 'low', q = R.q; this.lod = LOD[R.preset] || 20; this.models = this.pack.meta.models; this.gust = { value:0 };
    const T = (bmp, o) => { const t = new THREE.Texture(bmp); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(4, q.aniso); Object.assign(t, o); t.needsUpdate = true; return t; };
    const half = (b, k) => { const c = document.createElement('canvas'); c.width = b.width*k; c.height = b.height*k; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, c.width, c.height); return c; };
    const lv = foliage(this.bmp, this.cards); this.tx = T(low ? lv[1] : this.bmp, { colorSpace:THREE.SRGBColorSpace, generateMipmaps:false, mipmaps:low ? lv.slice(1) : lv }); const ts = low ? 1024 : 2048; this.tn = T(low ? half(this.nrm, .5) : this.nrm, { colorSpace:THREE.NoColorSpace }); this.tb = barkArray(this.bark, 512, q.aniso);
    this.expand(); const NM = this.models.length, cov = q.msaa > 0, u = this.u = { tV:{value:this.tv}, uMod:{value:this.mod}, uEye:{value:new THREE.Vector3()}, uLod:{value:new THREE.Vector2(this.lod, .002)}, uGust:this.gust, tC:{value:this.tx}, tN:{value:this.tn}, tB:{value:this.tb}, uTs:{value:new THREE.Vector2(ts, ts)}, uRoom:{value:[new THREE.Vector4(), new THREE.Vector4()]}, uDep:{value:RELIEF}, ...U };
    this.TS = TILE[R.preset] || 128; this.rows = Math.ceil(NM*4/16); const def = { NM, CASCADES:Q.cascades, TS:this.TS.toFixed(1), uLodF:`vec2(1./16.,1./${this.rows.toFixed(1)})` }, mk = (vs, fs, o = {}, d = {}) => new THREE.ShaderMaterial({ uniforms:o.uniforms || u, defines:{ ...def, ...d }, side:THREE.DoubleSide, vertexShader:VPARS+'\n#ifdef USE_INSTANCING\nattribute vec4 aI;\n#endif\n#ifdef BAKE\nattribute float aM;\n#endif\n'+HEAD+vs, fragmentShader:GLSL_PARS+(d.BAKE ? 'layout(location = 1) out highp vec4 gB;\nlayout(location = 2) out highp vec4 gC;\n' : '')+fs, ...o });
    this.mat = mk(VS, FS, { alphaToCoverage:cov }, cov ? { A2C:1 } : {}); this.depth = mk(VS, FS, {}, { SHADOW:1 }); this.shoot(R, mk(VS, FS, {}, { BAKE:1 }));
    const [t0, t1, t2] = this.rt.textures, fu = { ...u, tC:{value:t0}, tN:{value:t1}, tG:{value:t2} }; this.far = mk(VFAR, FFAR, { uniforms:fu, transparent:true }); this.farDepth = mk(VFAR, FFAR, { uniforms:fu }, { SHADOW:1 });
    this.city = city; this.meshes(R); for (const { meta:m } of lms) for (const [x, y, z, k, s, , inside] of m.trees || []) (this.lms ||= []).push([m.origin[0]+x, z-m.origin[1], k, s, -1, m.origin[2]+y, inside]); this.bmp.close?.(); this.pack = null;
  }
  // ---------------------------------------------- which plant stands where
  /** the plants of a quarter, out of the base pack and out of the hand-made places in it: they are seen from further away than houses, so they do not wait for the quarter's own pack */
  *load(q) {
    const city = this.city, b = city.buf, items = R0.map(() => []), idx = this.idx ||= this.models.reduce((o, m, i) => ((o[m.name.replace(/\d$/, '')] ||= []).push(i), o), {});
    const add = (x, z, k, s0, id, y, inside = 0) => { let n = k; const named = typeof k === 'string', r = rng(Math.round(x*9)*7919+Math.round(z*9)); if (named) k = Math.max(0, MIX.findIndex(q => q.some(e => e[0] === n))); else { if (!MIX[k]) return; let h = hash(Math.floor(x/55), Math.floor(z/55))*.7+r()*.3; n = MIX[k][0][0]; for (const [q, w] of MIX[k]) if ((h -= w) < 0) { n = q; break; } }
      const want = R0[k]*s0, S = this.models[idx[n][0]]; if (!named && BIG[n] && want < S.R*.72 && idx[BIG[n]]) n = BIG[n]; const L = idx[n], m = L[Math.floor(r()*L.length)], M = this.models[m], s = named || k === 5 || k === 4 ? s0*r.range(.92, 1.08) : clamp(want/M.R, .55, 1.45)*r.range(.93, 1.07); items[k].push({ x, z, y:y ?? city.T(x, z)+(id >= 0 ? footing(b.tu?.[id], b.th?.[id], k === 7 || k === 8) : .02), yaw:r()*6.283, s, v:m+.02+r()*.96, m, id, inside }); };
    for (let i = q.t0; i < q.t0+q.tn; i++) { const x = q.x0+b.tp[i*2]/20, z = q.z1-b.tp[i*2+1]/20; if (!this.skip?.(x, z)) add(x, z, b.tk[i], b.ts[i]/1000, i); }
    for (const t of this.lms || []) if (t[0] >= q.x0 && t[0] < q.x1 && t[1] >= q.z0 && t[1] < q.z1) add(...t);
    yield; const own = { K:[], S:[], q }; for (let k = 0; k < items.length; k++) {
      const it = items[k], n = it.length; if (!n) continue; let o = this.rack.take(n); if (o < 0) { console.warn('plants: no room'); continue; } const K = this.fields.add('tree'+k, it, this.lv[k], { rad:R0[k]*1.2, top:8 }); K.sort = k; own.K.push(K); this.kinds.push({ k, K }); own.S.push([o, n]);
      it.forEach((t, i) => { const M = this.models[t.m], a = o+i; this.A.set([t.x, t.y, t.z, t.s, Math.cos(t.yaw), Math.sin(t.yaw), t.v, t.inside], a*8); this.sh[a] = M.kind === 'shrub' ? 1 : 0; this.cy[a] = t.y+M.H*t.s*.6; this.ls[a] = 1/(M.far*(1+(t.s-1)*.7)); this.rr[a] = M.R*t.s*1.35; });
      this.hideOf.push([K, o, n]); this.fields.rev = (this.fields.rev || 0)+1; this.fresh = true; yield; } return own;
  }
  /** trunks stop cars; only small trees break */
  trunks(own, phys) { const E = []; for (const K of own.K) if (K.sort !== 7 && K.sort !== 8) K.items.forEach((t, i) => E.push(phys.prop('cyl', [t.x, t.y+1.1, t.z, Math.min(Math.max(.07, ...this.models[t.m].solid.map(q => Math.hypot(q[0], q[1])*.8+q[2]))*t.s, .75), 1.3], 0, { K, i, brk:K.sort === 6 ? 'tree6' : null }))); return E; }
  free(own) { for (const K of own.K) this.fields.drop(K); for (const [o, n] of own.S) this.rack.give(o, n); this.hideOf = this.hideOf.filter(q => !own.K.includes(q[0])); this.kinds = this.kinds.filter(q => !own.K.includes(q.K)); this.fresh = true; }
  // ---------------------------------------------- draw lists
  meshes(R) {
    this.A = new Float32Array(ROOM*8); this.hideOf = []; this.kinds = []; this.sh = new Uint8Array(ROOM); this.cy = new Float32Array(ROOM); this.ls = new Float32Array(ROOM); this.rr = new Float32Array(ROOM); this.rack = new Rack(ROOM); this.lv = R0.map(() => []);
    const B = this.bud, n = this.n = ROOM, idx = new THREE.BufferAttribute(quads(B.tree.end), 1), G = (cap, a, b, own) => { const g = new THREE.InstancedBufferGeometry(); g.setIndex(own || idx); g.setDrawRange(a*6, (b-a)*6); g.instanceCount = 0; const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(cap*8), 8).setUsage(THREE.DynamicDrawUsage); g.setAttribute('aP', new THREE.InterleavedBufferAttribute(buf, 4, 0)); g.setAttribute('aQ', new THREE.InterleavedBufferAttribute(buf, 4, 4)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); return { g, buf, a:buf.array, n:0, cap }; };
    const M = (L, mat, name) => { const m = new THREE.Mesh(L.g, mat); m.frustumCulled = false; m.name = name; m.matrixAutoUpdate = false; R.scene.add(m); L.m = m; return L; }, t = B.tree, s = B.shrub;
    this.L = { t0:M(G(500, 0, t.W1), this.mat, 'plants near'), t1:M(G(1600, t.M, t.L), this.mat, 'plants middle'), s0:M(G(500, 0, s.W1), this.mat, 'shrubs near'), s1:M(G(1800, s.M, s.L), this.mat, 'shrubs'), far:M(G(n, 0, 1), this.far, 'plants far') }; this.L.far.m.renderOrder = 2; this.fi = new Uint32Array(n); this.fd = new Uint8Array(n); this.fc = new Uint32Array(257);
    // things that only cast a shadow live on layer 1, which the camera opens for the shadow pass alone
    const sm = R.r.shadowMap, all = this; if (!sm.wrapped) { const f = sm.render; sm.wrapped = true; sm.render = function (l, sc, c) { all.casters(); c.layers.enable(1); f.call(this, l, sc, c); c.layers.disable(1); }; } const S = (L, dm, name, cascade) => { M(L, this.shadowOnly ||= new THREE.MeshBasicMaterial({ side:THREE.DoubleSide }), name); L.m.layers.set(1); L.m.castShadow = true; L.m.customDepthMaterial = dm; L.m.onBeforeShadow = (r, o, c, sc, g) => { g.instanceCount = R.sun[cascade]?.shadow.camera === sc ? L.n : 0; }; return L; };
    const two = new THREE.BufferAttribute(quads(2), 1); this.C = { t:S(G(500, t.M, t.L), this.depth, 'plants shadow', 0), u:S(G(900, t.W2, t.end), this.depth, 'plants shadow 2', 0), s:S(G(500, s.M, s.L), this.depth, 'shrubs shadow', 0), v:S(G(900, s.L, s.end), this.depth, 'shrubs shadow 2', 0), b:S(G(n, 0, 2, two), this.farDepth, 'plants far shadow', 1), a:R.sun.length > 2 ? S(G(n, 0, 2, two), this.farDepth, 'plants all shadow', 2) : null };
    // a small tree that a car knocks over: breakables.js takes this part and moves it itself
    const g = new THREE.BufferGeometry(); g.setIndex(new THREE.BufferAttribute(quads(B.tree.W1), 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); this.lv[6].rec = [{ d2:0, n:0, cap:0, meshes:[{ geometry:g, material:this.mat, castShadow:true, customDepthMaterial:this.depth }], attrM:DUMMY, attrA:DUMMY }];
  }
  update(cam, detail = 1, force) {
    const p = cam.position, e = cam.matrixWorld.elements, dx = -e[8], dy = -e[9], dz = -e[10], fov = cam.fov*Math.PI/360, zoom = Math.max(1, .52/Math.tan(fov)); this.u.uEye.value.copy(p); this.u.uLod.value.set(this.lod*zoom, 2*Math.tan(fov)/U.uRes.value.y);
    if (!force && this.rev === this.fields.rev && this.zoom === zoom && Math.hypot(p.x-this.px, p.y-this.py, p.z-this.pz) < 1.5 && dx*this.dx+dy*this.dy+dz*this.dz > .9965) return; this.rev = this.fields.rev; this.zoom = zoom; this.px = p.x; this.py = p.y; this.pz = p.z; this.dx = dx; this.dy = dy; this.dz = dz;
    const { A, sh, cy, ls, rr, L } = this, k0 = 1/(this.lod*zoom), view = this.R.q.view, half = Math.atan(Math.tan(fov)*Math.hypot(1, cam.aspect))+.16, ch = Math.cos(half), sn = Math.sin(half); for (const k in L) L[k].n = 0; let nf = 0, at = 0; const fc = this.fc; fc.fill(0);
    for (const [K, from, cnt] of this.hideOf) { const hide = K.hide; for (let j = 0; j < cnt; j++) { if (hide[j]) continue; const i = from+j, o = i*8, S = sh[i], vx = A[o]-p.x, vy = cy[i]-p.y, vz = A[o+2]-p.z, d = Math.sqrt(vx*vx+vy*vy+vz*vz);
      if (d > view) continue; const r = rr[i]+2.5, al = vx*dx+vy*dy+vz*dz; if (d > r+6) { const side = Math.sqrt(Math.max(0, d*d-al*al)); if (side*ch-al*sn > r) continue; }   // outside the cone of view
      const rho = d*k0*ls[i], mg = 1.6*k0*ls[i]; if (rho < 1+mg) this.put(S ? L.s0 : L.t0, o); else if (rho < D3+mg) this.put(S ? L.s1 : L.t1, o); if (rho > D3*.8-mg) { this.fi[nf] = o; fc[this.fd[nf++] = Math.min(255, d/view*256|0)]++; } } }
    // the far pictures have soft edges, so they are drawn from back to front
    for (let q = 255; q >= 0; q--) { const v = fc[q]; fc[q] = at; at += v; } L.far.n = nf; for (let i = 0; i < nf; i++) this.set(L.far, fc[this.fd[i]]++, this.fi[i]);
    for (const k in L) { const l = L[k]; this.send(l); l.g.instanceCount = l.n; l.m.visible = l.n > 0; }
  }
  put(l, o) { if (l.n < l.cap) this.set(l, l.n++, o); }
  set(l, k, o) { const a = l.a, A = this.A, q = k*8; a[q] = A[o]; a[q+1] = A[o+1]; a[q+2] = A[o+2]; a[q+3] = A[o+3]; a[q+4] = A[o+4]; a[q+5] = A[o+5]; a[q+6] = A[o+6]; a[q+7] = A[o+7]; }
  send(l) { l.buf.clearUpdateRanges(); l.buf.addUpdateRange(0, l.n*8); if (l.n) l.buf.needsUpdate = true; }
  /** who stands in the squares of the sun maps; called when the maps are about to be drawn */
  casters() {
    const R = this.R, C = this.C, a = R.last[0], b = R.last[1], { A, sh, cy, ls, rr, hideOf } = this, p = this.u.uEye.value, k0 = 1/this.u.uLod.value.x;
    if (a && (this.crev !== this.fields.rev || !this.c0 || a.c.distanceToSquared(this.c0.c) > 9 || a.d.dot(this.c0.d) < .9995)) {
      this.crev = this.fields.rev; this.c0 = a; const m = U.csmM.value[0].elements, h = R.half[0]*2; for (const l of [C.t, C.u, C.s, C.v]) l.n = 0;
      for (const [K, from, cnt] of hideOf) { const hide = K.hide; for (let j = 0; j < cnt; j++) { if (hide[j]) continue; const i = from+j, o = i*8, x = A[o], y = cy[i], z = A[o+2], g = .5+(rr[i]+4)/h; if (Math.abs(m[0]*x+m[4]*y+m[8]*z+m[12]-.5) > g || Math.abs(m[1]*x+m[5]*y+m[9]*z+m[13]-.5) > g) continue;
        const rho = Math.hypot(x-p.x, y-p.y, z-p.z)*k0*ls[i], mg = 4.5*k0*ls[i]; if (rho < DS+mg) this.put(sh[i] ? C.s : C.t, o); if (rho > DS*.55-mg) this.put(sh[i] ? C.v : C.u, o); } }
      for (const l of [C.t, C.u, C.s, C.v]) this.send(l);
    }
    const fr = this.fresh; this.fresh = false; if (C.a && fr) { let k = 0; const a = C.a; for (const [, from, cnt] of hideOf) for (let i = from; i < from+cnt; i++) if (!sh[i]) { a.a.set(A.subarray(i*8, i*8+8), k*8); k++; } a.n = k; this.send(a); }
    if (b && (b !== this.c1 || fr)) {
      this.c1 = b; const m = U.csmM.value[1].elements, h = R.half[1]*2, l = C.b; l.n = 0;
      for (const [K, from, cnt] of hideOf) { const hide = K.hide; for (let j = 0; j < cnt; j++) { const i = from+j; if (hide[j] || sh[i]) continue; const o = i*8, x = A[o], y = cy[i], z = A[o+2], g = .5+rr[i]/h; if (Math.abs(m[0]*x+m[4]*y+m[8]*z+m[12]-.5) < g && Math.abs(m[1]*x+m[5]*y+m[9]*z+m[13]-.5) < g) this.put(l, o); } }
      this.send(l);
    }
  }
  expand() {
    const { meta, buf:b } = this.pack, bud = this.bud = {}, room = {}; for (const k in meta.budget) room[k] = { ...meta.budget[k] };
    // the feet of the trunks are added here: they need more faces than the grown model has
    for (const M of meta.models) if (M.kind === 'tree') ['W0','W1'].forEach((lv, li) => { const [w0, wn] = M.wood[li], R = this.roots(M, li); let n = 0; for (let i = w0; i < w0+wn; i++) { const seg = b.wk[i*3+1]; n += (b.wk[i*3]-1)*(seg || 1); if (R && b.wk[i*3+2] && seg) n += (R.length-1)*seg*(li ? 1 : 2); } room.tree[lv] = Math.max(room.tree[lv], n); });
    for (const k in room) { let o = 0; bud[k] = {}; for (const l of LV) { bud[k][l] = o; o += room[k][l]; } bud[k].end = o; } const total = meta.models.reduce((a, m) => a+bud[m.kind].end*4, 0), H = Math.ceil(total*4/W2), D = new Uint16Array(W2*H*4), mod = this.mod = [], [gx, gy, gz] = meta.grid, F = new Float32Array(8); let base = 0;
    const q16 = (v, o) => clamp(Math.round((v+o)*65535/20), 0, 65535), sg = v => (v > 127 ? v-256 : v)/127, oct = (x, y, z) => { const e = Math.abs(x)+Math.abs(y)+Math.abs(z) || 1; let u = x/e, v = z/e; if (y < 0) { const a = (1-Math.abs(v))*(u < 0 ? -1 : 1); v = (1-Math.abs(u))*(v < 0 ? -1 : 1); u = a; } return Math.round((u*.5+.5)*255)<<8|Math.round((v*.5+.5)*255); };
    meta.models.forEach((M, mi) => {
      const B = bud[M.kind], box = M.box, at = { ...B }, O = base*4*4;
      const field = (x, y, z) => { const a = clamp((x-box[0])/(box[3]-box[0]))*(gx-1), c = clamp((y-box[1])/(box[4]-box[1]))*(gy-1), e = clamp((z-box[2])/(box[5]-box[2]))*(gz-1), i = Math.min(gx-2, a|0), j = Math.min(gy-2, c|0), k = Math.min(gz-2, e|0), fx = a-i, fy = c-j, fz = e-k; for (let n = 0; n < 6; n++) F[n] = 0; for (let n = 0; n < 8; n++) { const w = (n&1 ? fx : 1-fx)*(n&2 ? fy : 1-fy)*(n&4 ? fz : 1-fz), o = (M.lf+((j+(n>>1&1))*gz+k+(n>>2&1))*gx+i+(n&1))*8; for (let l = 0; l < 6; l++) F[l] += b.lf[o+l]*w; } };
      const put = (lv, c, p, pv, fl, w7, N, T, u, v, a, z) => { const o = O+(at[lv]*4+c)*16; field(p[0], p[1], p[2]); D[o] = q16(p[0], 10); D[o+1] = q16(p[1], 1.5); D[o+2] = q16(p[2], 10); D[o+3] = fl; D[o+4] = pv[0]; D[o+5] = pv[1]; D[o+6] = pv[2]; D[o+7] = w7; D[o+8] = N; D[o+9] = T; D[o+10] = u; D[o+11] = v; D[o+12] = Math.round(F[0])<<8|Math.round(F[1]); D[o+13] = Math.round(F[2])<<8|Math.round(F[3]); D[o+14] = Math.round(F[4])<<8|Math.round(F[5]); D[o+15] = a<<8|z; };
      let far = 0, top = 0; const see = p => { far = Math.max(far, Math.hypot(p[0], p[2])); top = Math.max(top, p[1]); };
      ['S','M','L','K'].forEach((lv, li) => { const L = LV.indexOf(lv), [c0, cn] = M.cards[li]; for (let i = c0; i < c0+cn; i++) { const o = i*14, cb = b.cb, P = [b.ci[i*3]/1000, b.ci[i*3+1]/1000, b.ci[i*3+2]/1000], d = [sg(cb[o]), sg(cb[o+1]), sg(cb[o+2])], n = [sg(cb[o+3]), sg(cb[o+4]), sg(cb[o+5])], w = cb[o+6]/255*4, R = this.cards[cb[o+7]], bend = sg(cb[o+12])*w, flip = cb[o+13]&1, X = [d[1]*n[2]-d[2]*n[1], d[2]*n[0]-d[0]*n[2], d[0]*n[1]-d[1]*n[0]], pv = [q16(P[0], 10), q16(P[1], 1.5), q16(P[2], 10)], fl = 2|L<<2|(flip ? 64 : 0)|cb[o+9]<<8, N = oct(...n), T = oct(...d), mir = flip ? -1 : 1, K = 65535/2048, tw = .07*w*(cb[o+11]&1 ? 1 : -1);
        for (let c = 0; c < 4; c++) { const a = (c === 1 || c === 2 ? .5 : -.5)*w, v = c > 1 ? 1 : 0, f = v ? bend+(a > 0 ? tw : -tw) : 0, p = [0,1,2].map(j => P[j]+X[j]*a*mir+d[j]*w*v+n[j]*f); see(p); put(lv, c, p, pv, fl, cb[o+10]<<8|cb[o+11], N, T, Math.round((R.x+(a > 0 ? R.w-.5 : .5))*K), Math.round((R.y+(v ? .5 : R.h-.5))*K), cb[o+8], v ? 255 : 40); } at[lv]++; } });
      ['S','M','L'].forEach((lv, li) => { const L = LV.indexOf(lv), [s0, sn] = M.strips[li]; let no = 0; for (let i = 0; i < s0; i++) no += b.sk[i*6]; for (let i = s0; i < s0+sn; i++) { const k = b.sk, o = i*6, cnt = k[o], R = this.cards[k[o+1]], w = k[o+2]/100, fan = R.w === R.h, fl = 3|L<<2|(k[o+4] === 0 ? 128 : 0)|k[o+3]<<8, K = 65535/2048;
        const node = j => { const a = (no+j)*3, e = (no+j)*7; return { p:[b.si[a]/1000, b.si[a+1]/1000, b.si[a+2]/1000], s:[sg(b.sb[e]), sg(b.sb[e+1]), sg(b.sb[e+2])], n:[sg(b.sb[e+3]), sg(b.sb[e+4]), sg(b.sb[e+5])], u:b.sb[e+6]/255 }; };
        for (let j = 0; j < cnt-1; j++) { const A = node(j), Z = node(j+1), T = oct(Z.p[0]-A.p[0], Z.p[1]-A.p[1], Z.p[2]-A.p[2]); for (const side of [-1, 1]) { const dr = fan ? .20 : .34, nn = q => oct(q.n[0]+q.s[0]*side*dr, q.n[1]+q.s[1]*side*dr, q.n[2]+q.s[2]*side*dr); [[A,0],[Z,0],[Z,1],[A,1]].forEach(([q, e], c) => { const p = [0,1,2].map(l => q.p[l]+q.s[l]*side*w*e-q.n[l]*w*dr*e); see(p); const along = q.u, across = .5+side*.5*e, U0 = fan ? R.x+.5+(R.w-1)*across : R.x+.5+(R.w-1)*along, V0 = fan ? R.y+R.h-.5-(R.h-1)*along : R.y+.5+(R.h-1)*across; put(lv, c, p, [0,0,0], fl, 0x8000|k[o+5], nn(q), T, Math.round(U0*K), Math.round(V0*K), k[o+4], Math.round(q.u*200*(.4+.6*e))); }); at[lv]++; } } no += cnt; } });
      ['W0','W1','W2'].forEach((lv, li) => { const L = LV.indexOf(lv), [w0, wn] = M.wood[li]; let no = 0; for (let i = 0; i < w0; i++) no += b.wk[i*3]; for (let i = w0; i < w0+wn; i++) { const cnt = b.wk[i*3], seg = b.wk[i*3+1], root = b.wk[i*3+2], P = [], r = []; for (let j = 0; j < cnt; j++) { const o = (no+j)*4; P.push([b.wi[o]/1000, b.wi[o+1]/1000, b.wi[o+2]/1000]); r.push(b.wi[o+3]/20000); } no += cnt;
        const rep = Math.max(1, Math.round(r[0]*6.283/BARK[M.bark])), tw = 1/Math.max(.12, r[0]*6.283/rep), fy = root && seg ? this.roots(M, li) : null, B0 = P[0], b0 = r[0]; let v = root ? 0 : (i*.37)%1;
        if (fy) { const top = Math.min(P[1][1]*.92, 1.15*clamp(r[0]/.3, .5, 1.2)), k = (top-B0[1])/(P[1][1]-B0[1]); P[0] = B0.map((q, l) => q+(P[1][l]-q)*k); r[0] += (r[1]-r[0])*k; v = (top-B0[1])*tw; }     // the trunk begins above its foot
        const V = [], T = P.map((p, j) => { const a = P[Math.max(0, j-1)], c = P[Math.min(cnt-1, j+1)], t = [c[0]-a[0], c[1]-a[1], c[2]-a[2]], m = Math.hypot(...t) || 1; return t.map(v => v/m); }); P.forEach((p, j) => { if (j) v += Math.hypot(p[0]-P[j-1][0], p[1]-P[j-1][1], p[2]-P[j-1][2])*tw; V.push(v); });
        if (!seg) { for (let j = 0; j < cnt-1; j++) { [[j,0],[j,1],[j+1,1],[j+1,0]].forEach(([e, side], c) => { see(P[e]); put(lv, c, P[e], [Math.round(r[e]*20000), 0, 0], 1|L<<2|(side ? 32 : 0), 0, 0, oct(...T[e]), Math.round((side ? .5 : 0)*rep*4096), Math.round(((V[j]%15)+V[e]-V[j])*2048), M.bark, 0); }); at[lv]++; } continue; }
        const flute = (a, y) => root ? M.flute*(.25+Math.exp(-Math.max(y, 0)*2.6))*Math.sin(a*3+i*2.1)*Math.sin(a*2+y*.7+i) : 0;
        let S = Math.abs(T[0][1]) > .9 ? [1,0,0] : [0,1,0], S0, Z0; const ring = P.map((p, j) => { const t = T[j], k = S[0]*t[0]+S[1]*t[1]+S[2]*t[2]; S = S.map((q, l) => q-t[l]*k); const m = Math.hypot(...S) || 1; S = S.map(q => q/m); const Z = [S[1]*t[2]-S[2]*t[1], S[2]*t[0]-S[0]*t[2], S[0]*t[1]-S[1]*t[0]]; if (!j) { S0 = S; Z0 = Z; } return Array.from({ length:seg+1 }, (_, s) => { const a = s/seg*6.28318, n = [0,1,2].map(l => S[l]*Math.cos(a)+Z[l]*Math.sin(a)), R = r[j]*(1+flute(a, p[1])); return [[p[0]+n[0]*R, p[1]+n[1]*R, p[2]+n[2]*R], oct(...n)]; }); });
        const tube = (G, W, N) => { for (let j = 0; j < G.length-1; j++) for (let s = 0; s < N; s++) { [[j,s],[j,s+1],[j+1,s+1],[j+1,s]].forEach(([e, q], c) => { const [p, n] = G[e][q]; see(p); put(lv, c, p, [0,0,0], L<<2, 0, n, oct(...T[G === ring ? e : 0]), Math.round(q/N*rep*4096), Math.round(((W[j]%15)+W[e]-W[j])*2048), M.bark, 0); }); at[lv]++; } }; tube(ring, V, seg);
        if (fy) { // the foot: ridges run down into the roots, the trunk gets wider and goes into the earth. Its uppermost ring lies on the corners and edges of the trunk
          const N = seg*(li ? 1 : 2), top = P[0][1], [A0, A1, H] = FOOT[/^[a-z]+/.exec(M.name)[0]] || FOOT.sissoo, h = H*clamp(b0/.3, .45, 1.4), rn = rng(mi*31+(i-w0)*7+5), nl = 4+Math.floor(rn()*3), lobes = Array.from({ length:nl }, (_, k) => [Math.round((k+rn()*.6)/nl*seg*2)/(seg*2)*6.28318, .5+.5*rn(), .30+.14*rn(), .7+.7*rn()]), smooth = x => { x = clamp(x); return x*x*(3-2*x); };
          const spot = (y, a) => { const f = clamp((y-B0[1])/(top-B0[1])), e = Math.max(y, 0), w = 1-smooth((y/top-.45)/.55); let g = 0; for (const [c, m, d, t] of lobes) { let q = Math.abs(a-c)%6.28318; q = Math.min(q, 6.28318-q); g = Math.max(g, m*Math.exp(-(q/d)*(q/d))*Math.exp(-e/(h*t))); } const R = (b0+(r[0]-b0)*f)*(1+flute(a, y)+w*(A0*Math.exp(-e/h)+A1*g)), n = [0,1,2].map(l => S0[l]*Math.cos(a)+Z0[l]*Math.sin(a)); n[1] *= f; const m = Math.hypot(...n); return [0,1,2].map(l => B0[l]+(P[0][l]-B0[l])*f+n[l]/m*R); };
          const G = fy.map((q, j) => { const y = j ? q*top : q, last = j === fy.length-1; return Array.from({ length:N+1 }, (_, s) => { const a = s/N*6.28318; if (last) { const k = s*seg/N, u = ring[0][Math.floor(k)], w = ring[0][Math.ceil(k)]; return [u[0].map((p, l) => (p+w[0][l])/2), oct(...[0,1,2].map(l => S0[l]*Math.cos(a)+Z0[l]*Math.sin(a)))]; } const p = spot(y, a), p0 = spot(y, a-.08), p1 = spot(y, a+.08), q0 = spot(y-.02, a), q1 = spot(y+.02, a), A = [0,1,2].map(l => p1[l]-p0[l]), C = [0,1,2].map(l => q1[l]-q0[l]), n = [A[1]*C[2]-A[2]*C[1], A[2]*C[0]-A[0]*C[2], A[0]*C[1]-A[1]*C[0]], o = n[0]*Math.cos(a)*S0[0]+n[0]*Math.sin(a)*Z0[0]+n[2]*Math.cos(a)*S0[2]+n[2]*Math.sin(a)*Z0[2] < 0 ? -1 : 1; return [p, oct(n[0]*o, n[1]*o, n[2]*o)]; }); });
          tube(G, fy.map((q, j) => ((j ? q*top : q)-B0[1])*tw), N);
        } } });
      const y0 = Math.max(.1, box[1]+.35); mod.push(new THREE.Vector4(base, Math.max(M.R, (box[3]-box[0]+box[5]-box[2])*.21), y0, box[4]-.2), new THREE.Vector4(M.far = M.kind === 'shrub' ? .62 : M.strips[0][1] ? 1.9 : 1, far*1.02, top+.25, mi*4)); base += B.end*4; });
    const t = this.tv = new THREE.DataTexture(D, W2, H, THREE.RGBAIntegerFormat, THREE.UnsignedShortType); t.internalFormat = 'RGBA16UI'; t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.unpackAlignment = 2; t.needsUpdate = true;
  }
  /** heights of the rings of a trunk's foot (share of the foot, the first in metres); a tree of several stems gets fewer */
  roots(M, li) { if (M.kind !== 'tree' || li > 1) return null; let n = 0; const [w0, wn] = M.wood[li], k = this.pack.buf.wk; for (let i = w0; i < w0+wn; i++) if (k[i*3+2] && k[i*3+1]) n++; return n ? li ? FY[2] : FY[n > 1 ? 1 : 0] : null; }
  /** takes four pictures of every plant, drawn large and averaged down: colour + cover, mean leaf normal + open sky, field of the leaves in the way */
  shoot(R, mat) {
    const r = R.r, NM = this.models.length, T = this.TS, ss = T > 100 ? 3 : 4, o = { count:3, generateMipmaps:false, minFilter:THREE.NearestFilter, magFilter:THREE.NearestFilter }, big = new THREE.WebGLRenderTarget(16*T*ss, T*ss, o), rt = this.rt = new THREE.WebGLRenderTarget(16*T, this.rows*T, { ...o, generateMipmaps:true, minFilter:THREE.LinearMipmapLinearFilter, magFilter:THREE.LinearFilter, anisotropy:2, depthBuffer:false }), sc = new THREE.Scene(), s2 = new THREE.Scene(), cam = new THREE.Camera(); sc.matrixWorldAutoUpdate = false;
    const old = r.getClearColor(new THREE.Color()), oa = r.getClearAlpha(), ot = r.getRenderTarget(), sm = r.shadowMap.enabled, ac = r.autoClear, pick = [0,1,2].map(i => `s${i}+=texelFetch(t${i},q,0);`).join(' '); r.shadowMap.enabled = false; r.autoClear = false; r.setClearColor(0, 0);
    const down = new THREE.ShaderMaterial({ depthTest:false, depthWrite:false, uniforms:{ t0:{value:big.textures[0]}, t1:{value:big.textures[1]}, t2:{value:big.textures[2]}, uY:{value:0} }, vertexShader:'void main(){ gl_Position=vec4(position.xy,0.,1.); }', fragmentShader:`uniform sampler2D t0,t1,t2; uniform float uY; layout(location=1) out highp vec4 gB; layout(location=2) out highp vec4 gC;
      void main(){ ivec2 b=(ivec2(gl_FragCoord.xy)-ivec2(0,int(uY)))*${ss}; vec4 s0=vec4(0.),s1=s0,s2=s0; for(int i=0;i<${ss*ss};i++){ ivec2 q=b+ivec2(i%${ss},i/${ss}); if(texelFetch(t0,q,0).a>.5){ ${pick} } } float k=1./${(ss*ss).toFixed(1)}; gl_FragColor=s0*k; gB=s1*k; gC=s2*k; }` }), full = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), down); full.frustumCulled = false; s2.add(full);
    r.setRenderTarget(rt); r.clear();
    for (let y = 0; y < this.rows; y++) {
      r.setRenderTarget(big); r.clear(); for (const kind of ['tree','shrub']) { const list = this.models.flatMap((m, i) => m.kind === kind && (i>>2) === y ? [0,1,2,3].map(v => [i, v]) : []), B = this.bud[kind]; if (!list.length) continue; const g = new THREE.InstancedBufferGeometry(), P = new Float32Array(list.length*4), Qv = new Float32Array(list.length*4), Mi = new Float32Array(list.length); g.setIndex(new THREE.BufferAttribute(quads(B.W1), 1)); list.forEach(([m, v], i) => { const a = v*Math.PI/4; P.set([Math.sin(a), Math.cos(a), 1, 1], i*4); Qv.set([((m*4+v)%16)/16, 0, 1/16, 1], i*4); Mi[i] = m; }); g.setAttribute('aP', new THREE.InstancedBufferAttribute(P, 4)); g.setAttribute('aQ', new THREE.InstancedBufferAttribute(Qv, 4)); g.setAttribute('aM', new THREE.InstancedBufferAttribute(Mi, 1)); g.instanceCount = list.length; const o = new THREE.Mesh(g, mat); o.frustumCulled = false; sc.clear(); sc.add(o); r.render(sc, cam); g.dispose(); }
      down.uniforms.uY.value = y*T; rt.viewport.set(0, y*T, 16*T, T); r.setRenderTarget(rt); r.render(s2, cam);
    }
    rt.viewport.set(0, 0, 16*T, this.rows*T); r.setClearColor(old, oa); r.autoClear = ac; r.setRenderTarget(ot); r.shadowMap.enabled = sm; mat.dispose(); down.dispose(); full.geometry.dispose(); big.dispose();
  }
}
/** smaller copies of the foliage picture. Plain averages would close the gaps between the leaves, so every plant gets its own cut in every size: the share of air stays */
function foliage(bmp, cards) {
  const W = bmp.width, cv = document.createElement('canvas'); cv.width = cv.height = W; const x = cv.getContext('2d', { willReadFrequently:true }); x.drawImage(bmp, 0, 0); const d = x.getImageData(0, 0, W, W).data, P = []; let n = W/2, A = new Float32Array(n*n*4);
  for (let j = 0, o = 0; j < n; j++) for (let i = 0; i < n; i++, o += 4) { let r = 0, g = 0, b = 0, a = 0; for (let k = 0; k < 4; k++) { const q = ((j*2+(k>>1))*W+i*2+(k&1))*4, w = d[q+3]; r += d[q]*w; g += d[q+1]*w; b += d[q+2]*w; a += w; } A[o] = r/1020; A[o+1] = g/1020; A[o+2] = b/1020; A[o+3] = a/4; } P.push([n, A]);
  while (n > 1) { const m = n/2, B = new Float32Array(m*m*4); for (let j = 0, o = 0; j < m; j++) for (let i = 0; i < m; i++, o += 4) { const q = (j*2*n+i*2)*4, w = n*4; for (let k = 0; k < 4; k++) B[o+k] = (A[q+k]+A[q+4+k]+A[q+w+k]+A[q+w+4+k])/4; } P.push([m, B]); n = m; A = B; }
  const out = [bmp], h = new Uint32Array(256); let up = null; const img = P.map(([n]) => new ImageData(n, n));
  for (let l = P.length-1; l >= 0; l--) { const [n, B] = P[l], D = img[l].data; for (let j = 0, o = 0; j < n; j++) for (let i = 0; i < n; i++, o += 4) { const a = B[o+3], f = Math.min(1, a/40), q = up ? ((j>>1)*(n>>1)+(i>>1))*4 : 0; for (let k = 0; k < 3; k++) { const c = a > .01 ? B[o+k]*255/a : 0; D[o+k] = up ? c*f+up[q+k]*(1-f) : c; } D[o+3] = a; } up = D; }
  for (let l = 0; l < 5; l++) { const [n, B] = P[l], s = 2<<l, D = img[l].data; for (const c of cards) { const x0 = Math.floor(c.x/s), y0 = Math.floor(c.y/s), x1 = Math.floor((c.x+c.w)/s), y1 = Math.floor((c.y+c.h)/s); h.fill(0); for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) h[B[(j*n+i)*4+3]|0]++; let need = c.cover*(x1-x0)*(y1-y0), t = 255; while (t > 8 && (need -= h[t]) > 0) t--; const g = 1.25+l*.55; for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) { const o = (j*n+i)*4+3; D[o] = B[o] < 2 ? 0 : 112+(B[o]-t)*g; } } }
  return [...out, ...img];
}
const DUMMY = { clearUpdateRanges() {}, addUpdateRange() {}, needsUpdate:false };
const quads = n => { const a = new (n*4 > 65535 ? Uint32Array : Uint16Array)(n*6); for (let i = 0, o = 0; i < n; i++, o += 6) { const v = i*4; a[o] = v; a[o+1] = v+1; a[o+2] = v+2; a[o+3] = v; a[o+4] = v+2; a[o+5] = v+3; } return a; };
function barkArray(bmp, size, aniso) { const n = Math.round(bmp.height/bmp.width), cv = document.createElement('canvas'); cv.width = cv.height = size; const x = cv.getContext('2d', { willReadFrequently:true }), d = new Uint8Array(size*size*4*n); for (let i = 0; i < n; i++) { x.clearRect(0, 0, size, size); x.drawImage(bmp, 0, i*bmp.width, bmp.width, bmp.width, 0, 0, size, size); d.set(x.getImageData(0, 0, size, size).data, i*size*size*4); } const t = new THREE.DataArrayTexture(d, size, size, n); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = Math.min(4, aniso); t.needsUpdate = true; return t; }
