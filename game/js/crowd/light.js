// Light of an evening that comes from a side: the stage, the big screens, telephones. Used by the people nearby (bodies.js), their pictures (far.js) and the flags. The street lamps are in render/shared.js.
import { THREE } from '../render/shared.js';
const V4 = () => ({ value:new THREE.Vector4() }), V3 = () => ({ value:new THREE.Vector3() });
/** the show of an evening: uStg stage (place, strength) and its colour, uScr the big screen next to the camera (place, strength) and its colour, uTor how many hold up a torch (0..1) */
export const SHOW = { uStg:V4(), uStgC:V3(), uScr:V4(), uScrC:V3(), uTor:{ value:0 } };
export const SIDE_FS = /* glsl */`
uniform vec4 uStg,uScr; uniform vec3 uStgC,uScrC; uniform float uTor;
vec3 sideLight(vec3 p,vec3 n){
  vec3 E=vec3(0.); float h=p.y-terH(p.xz),up=n.y*.5+.5;
  float head=smoothstep(.7,1.55,h);
  if(uStg.w>0.){ vec3 s=uStg.xyz-p; float q=dot(s,s); E+=uStgC*uStg.w*smoothstep(1.,12.,s.x)*head*max(dot(n,s)*inversesqrt(q)*.9+.1,0.)/(1.+q*.0011); }
  if(uScr.w>0.){ vec3 s=uScr.xyz-p; float q=dot(s,s); E+=uScrC*uScr.w*smoothstep(0.,5.,s.x)*mix(.35,1.,head)*max(dot(n,s)*inversesqrt(q)*.9+.1,0.)/(1.+q*.012); }
  return E+vec3(.80,.90,1.)*(uTor*head*(.35+.65*up)*.30);
}
`;
/** goes where a material adds its own light; `if` = a condition in GLSL, e.g. for people indoors */
export const side = (cond = '') => `${cond ? `if(${cond}) ` : ''}totalEmissiveRadiance+=diffuseColor.rgb*sideLight(cameraPosition-vViewPosition*mat3(viewMatrix),normalize(normal*mat3(viewMatrix)));`;
