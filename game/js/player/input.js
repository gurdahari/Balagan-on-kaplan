// Keyboard, mouse, gamepad and touch mapped to game actions.
import { clamp } from '../core/util.js';
export const DEFAULT_KEYS = { fwd:['KeyW','ArrowUp'], back:['KeyS','ArrowDown'], left:['KeyA','ArrowLeft'], right:['KeyD','ArrowRight'], run:['ShiftLeft','ShiftRight'], jump:['Space'], use:['KeyE'], enter:['KeyF','Enter'], cam:['KeyC'], lookBack:['KeyB'], horn:['KeyH'], lights:['KeyL'], radio:['KeyR'], phone:['KeyT','ArrowUp_'], map:['KeyM'], crouch:['KeyX'], hit:['KeyJ','KeyZ'], kick:['KeyQ','KeyK'], guard:['KeyL'], dodge:['KeyU'], weapon:['Tab'], drop:['KeyG'], reload:['KeyR'], holster:['KeyH'], pause:['Escape','KeyP'], reset:['Backspace'], photo:['KeyV'], next:['KeyN'], hand:['Space'], act1:['Digit1'], act2:['Digit2'], act3:['Digit3'], act4:['Digit4'], act5:['Digit5'], act6:['Digit6'], act7:['Digit7'] };
DEFAULT_KEYS.grab = ['KeyI'];
/** only with a gun in the hand: into and out of cover, focus, the other shoulder, the next target. Whoever uses such a press eats it (Input.eat), so that it does not kick, grab or open a door as well */
Object.assign(DEFAULT_KEYS, { cover:['KeyQ'], focus:['KeyF'], shoulder:['KeyC','KeyB'], aimnext:['KeyE'] });
/** who walks with the arrow keys has the left hand free: W A S D then fight */
const ARROWS = { hit:'KeyA', kick:'KeyS', guard:'KeyD', dodge:'KeyW', grab:'KeyQ' }, WALK = { KeyW:'fwd', KeyA:'left', KeyS:'back', KeyD:'right' };
/** actions of the mouse buttons */
const MOUSE = { hit:0, guard:2 };
export class Input {
  constructor(el) {
    this.el = el; this.keys = {}; this.map = structuredClone(DEFAULT_KEYS); this.down = new Set(); this.hit = new Set(); this.up = new Set(); this.mx = this.my = 0; this.wheel = 0; this.mb = [0,0,0]; this.mbHit = [0,0,0]; this.locked = false; this.enabled = true; this.pad = null; this.sens = 1; this.touch = { x:0, y:0, on:false }; this.text = false; this.device = 'kb'; this.padPrev = []; this.lastMove = 0;
    addEventListener('keydown', e => { if (this.text || e.ctrlKey || e.metaKey) return; this.style(e.code); if (['Space','Tab','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Backspace'].includes(e.code)) e.preventDefault(); if (!this.down.has(e.code)) this.hit.add(e.code); this.down.add(e.code); this.device = 'kb'; });
    addEventListener('keyup', e => { this.down.delete(e.code); this.up.add(e.code); }); addEventListener('blur', () => this.down.clear());
    el.addEventListener('mousedown', e => { this.mb[e.button] = 1; this.mbHit[e.button] = 1; if (this.wantLock && !this.locked) this.lock(); }); addEventListener('mouseup', e => { this.mb[e.button] = 0; }); el.addEventListener('contextmenu', e => e.preventDefault());
    addEventListener('mousemove', e => { if (this.locked || this.drag && (e.buttons & 3)) { this.mx += clamp(e.movementX, -180, 180); this.my += clamp(e.movementY, -180, 180); this.lastMove = performance.now(); } }); el.addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY); e.preventDefault(); }, { passive:false });
    document.addEventListener('pointerlockchange', () => { this.locked = document.pointerLockElement === el; this.onLock?.(this.locked); }); document.addEventListener('pointerlockerror', () => { this.drag = true; });
  }
  lock() { if (this.glass) return; try { const p = this.el.requestPointerLock({ unadjustedMovement:false }); p?.catch?.(() => { this.drag = true; }); } catch { this.drag = true; } }
  unlock() { try { document.exitPointerLock(); } catch {} }
  /** which hand walks? The other one fights. Changes only when the keys of the other group have been at rest for some seconds */
  style(c) {
    const a = c.startsWith('Arrow'), T = performance.now(); if (!a && !(c in WALK)) return; if (a) this.arrT = T; else if (!this.arrows) this.wasT = T; const held = L => L.some(k => this.down.has(k));
    const to = this.arrows ? !(!a && T-(this.arrT ?? -9e9) > 6000 && !held(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'])) : a && T-(this.wasT ?? -9e9) > 4000 && !held(Object.keys(WALK)); if (to === !!this.arrows) return; this.arrows = to; if (!to) this.wasT = T;
    const M = this.map, D = DEFAULT_KEYS; for (const k in WALK) { const n = WALK[k]; M[n] = to ? D[n].filter(q => q !== k) : [...D[n]]; } for (const n in ARROWS) M[n] = to ? [ARROWS[n], ...D[n].filter(q => q !== 'KeyQ')] : [...D[n]];
  }
  /** is the mouse in the hands of the game? */
  get aims() { return this.locked || !!this.drag; }
  is(a) { const m = MOUSE[a]; return this.enabled && ((this.map[a] || []).some(k => this.down.has(k)) || m !== undefined && this.aims && !!this.mb[m]) || !!this.pb?.[a] || !!this.tb?.[a]; }
  /** a short press from code: a button on the glass, a hint that was tapped */
  tap(c) { this.hit.add(c); this.down.add(c); setTimeout(() => { this.down.delete(c); this.up.add(c); }, 110); }
  press(a) { const m = MOUSE[a]; return this.enabled && ((this.map[a] || []).some(k => this.hit.has(k)) || m !== undefined && this.aims && !!this.mbHit[m]) || !!this.ph?.[a]; }
  key(c) { return this.hit.has(c); }
  /** a press that has been used up: nobody else sees it */
  eat(...L) { for (const a of L) { for (const k of this.map[a] || []) this.hit.delete(k); if (this.ph?.[a]) this.ph[a] = 0; } }
  poll() { // gamepad: standard mapping
    const g = (navigator.getGamepads?.() || []).find(p => p && p.connected && p.axes.length >= 4); this.pb = {}; this.ph = {}; this.ax = [0,0,0,0]; this.trig = [0,0]; if (!g) return; const dz = v => Math.abs(v) < .14 ? 0 : (v - Math.sign(v)*.14)/.86, B = i => g.buttons[i]?.value || 0; this.ax = [dz(g.axes[0]), dz(g.axes[1]), dz(g.axes[2]), dz(g.axes[3])]; this.trig = [B(6), B(7)]; if (this.ax.some(v => v) || g.buttons.some(b => b.pressed)) this.device = 'pad';
    const M = { jump:0, enter:3, use:2, run:0, crouch:10, phone:12, map:8, pause:9, weapon:4, horn:10, hand:5, cam:13, radio:14, reload:2, holster:5, lights:15, drop:15, kick:1, lookBack:11, hit:7, guard:6, cover:1, focus:3, shoulder:11, aimnext:14 }, on = i => (g.buttons[i]?.value || 0) > (i === 6 || i === 7 ? .35 : .5); for (const a in M) { const p = on(M[a]); if (p) this.pb[a] = 1; if (p && !this.padPrev[M[a]]) this.ph[a] = 1; } this.padPrev = g.buttons.map((b, i) => on(i));
  }
  // movement vector (right, forward) and driving axes
  move() { let x = (this.is('right') ? 1 : 0) - (this.is('left') ? 1 : 0) + (this.ax?.[0] || 0) + this.touch.x, y = (this.is('fwd') ? 1 : 0) - (this.is('back') ? 1 : 0) - (this.ax?.[1] || 0) + this.touch.y; const l = Math.hypot(x, y); return l > 1 ? [x/l, y/l] : [x, y]; }
  drive() { const m = this.touch; return { fwd:clamp((this.is('fwd') ? 1 : 0) + (this.trig?.[1] || 0) + (m.gas || 0)), back:clamp((this.is('back') ? 1 : 0) + (this.trig?.[0] || 0) + (m.brake || 0)), steer:clamp((this.is('left') ? 1 : 0) - (this.is('right') ? 1 : 0) - (this.ax?.[0] || 0)*Math.abs(this.ax?.[0] || 0) - m.x, -1, 1), hand:this.is('hand') || m.hand ? 1 : 0, analog:!!(this.ax?.[0]) }; }
  look(dt) { let x = this.mx * .0022 * this.sens, y = this.my * .0020 * this.sens; if (this.ax) { x += this.ax[2]*Math.abs(this.ax[2])*3.4*dt; y += this.ax[3]*Math.abs(this.ax[3])*2.3*dt; if (this.ax[2] || this.ax[3]) this.lastMove = performance.now(); } this.mx = this.my = 0; return [x, y]; }
  end() { this.hit.clear(); this.up.clear(); this.mbHit = [0,0,0]; this.wheel = 0; }
}
