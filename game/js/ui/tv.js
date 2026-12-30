import { THREE } from '../render/shared.js';
export class TV { constructor(H) { this.H = H; this.g = H.g; this.on = false; this.vol = 1; this.n = 0; this.lum = 0; this.tint = new THREE.Color(.3,.35,.45); } update() {} power(on) { this.on = on; this.lum = on ? .5 : 0; } step() {} go() {} names() { return []; } argue() {} louder() {} }
