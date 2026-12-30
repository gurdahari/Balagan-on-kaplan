// Light that comes from a side: street lamps, the stage, the big screens, telephones. The map of the street light (nightlights.js) only knows how bright a spot is; its slope tells
// where the lamp stands, so a face turned to the lamp is bright and the back of the same head dark. Used by the people nearby (bodies.js), their pictures (far.js) and the flags.
import { THREE } from '../render/shared.js';
const V4 = () => ({ value:new THREE.Vector4() }), V3 = () => ({ value:new THREE.Vector3() });
/** the show of an evening: uStg stage (place, strength) and its colour, uScr the big screen next to the camera (place, strength) and its colour, uTor how many hold up a torch (0..1) */
export const SHOW = { uStg:V4(), uStgC:V3(), uScr:V4(), uScrC:V3(), uTor:{ value:0 } };
// the fall with the height (and below the street, on the Ayalon) is the one of the lamp light in shared.js: what is added there is taken away here
export const SIDE_FS = /* glsl */`
uniform vec4 uStg,uScr; uniform vec3 uStgC,uScrC; uniform float uTor;
vec3 sideLight(vec3 p,vec3 n){
  vec3 E=vec3(0.); float h=p.y-terH(p.xz),up=n.y*.5+.5;
  if(uLampK>.001){ vec2 m=(p.xz-uMapR.xy)*uMapR.zw,e=3.*uMapR.zw; vec3 L=texture2D(uLight,m).rgb,w=vec3(.34); float c=dot(L,w)+.03;
    vec2 g=vec2(dot(texture2D(uLight,m+vec2(e.x,0.)).rgb-texture2D(uLight,m-vec2(e.x,0.)).rgb,w),dot(texture2D(uLight,m+vec2(0.,e.y)).rgb-texture2D(uLight,m-vec2(0.,e.y)).rgb,w))/c; float l=length(g); g*=min(1.,1.5/max(l,1e-4));
    vec3 d=normalize(vec3(g.x,1.,g.y)); float k=max(dot(n,d)*.8+.2,0.)/max(d.y,.5); E+=L*L*uLampK*exp(-max(h-1.,0.)*.16)*mix(1.,.25,smoothstep(1.6,3.,-h))*(.17+.13*up+.70*min(k,1.9)-(.45+.55*up)); }
  float head=smoothstep(.7,1.55,h);
  if(uStg.w>0.){ vec3 s=uStg.xyz-p; float q=dot(s,s); E+=uStgC*uStg.w*smoothstep(1.,12.,s.x)*head*max(dot(n,s)*inversesqrt(q)*.9+.1,0.)/(1.+q*.0011); }
  if(uScr.w>0.){ vec3 s=uScr.xyz-p; float q=dot(s,s); E+=uScrC*uScr.w*smoothstep(0.,5.,s.x)*mix(.35,1.,head)*max(dot(n,s)*inversesqrt(q)*.9+.1,0.)/(1.+q*.012); }
  return E+vec3(.80,.90,1.)*(uTor*head*(.35+.65*up)*.30);
}
`;
/** goes where a material adds its own light; `if` = a condition in GLSL, e.g. for people indoors */
export const side = (cond = '') => `${cond ? `if(${cond}) ` : ''}totalEmissiveRadiance+=diffuseColor.rgb*sideLight(cameraPosition-vViewPosition*mat3(viewMatrix),normalize(normal*mat3(viewMatrix)));`;
