// The saved game: one small record in the storage of the browser. When storage is blocked everything still works until the page is closed.
import { store } from '../core/i18n.js';
const FRESH = () => ({ v:2, done:{}, jobs:{}, msgs:[], bank:[], stats:{ time:0, km:0, passed:0, failed:0, photos:0, earned:0 }, seen:{}, mark:null, at:null, hours:null, weather:null, money:null, health:100 });
export class Save {
  constructor(g) { this.g = g; this.d = FRESH(); const s = store.get('save', null); this.had = s?.v === 2 && !!s.at; if (s?.v === 2) { const f = FRESH(); this.d = { ...f, ...s, stats:{ ...f.stats, ...s.stats } }; } const p = store.get('pics', []); this.pics = Array.isArray(p) ? p : []; this.t = 0; }
  /** place: true = where the player stands now (only while no mission runs, so a loaded game always starts from a sensible place), false = keep the old place, an object = the same with notes such as { home:true }.
   *  Other systems keep their own plain data under a key of their own in `d` (d.indoor); unknown keys survive loading. After a start main.js emits 'spawn' with d.at */
  write(place = true) {
    const g = this.g, d = this.d, p = g.player; if (!g.started) return; if (place) { const q = !p.car && g.rooms?.door() || p.pos, v = p.car?.v; d.at = { x:+q.x.toFixed(1), z:+q.z.toFixed(1), yaw:+(v ? Math.atan2(v.fx, v.fz) : p.yaw).toFixed(2), car:p.car?.mission ? null : p.car?.type || null, c1:p.car?.c1?.map(v => +v.toFixed(3)), ...(g.home?.in ? { home:true } : null), ...(typeof place === 'object' ? place : null) }; }
    d.hours = +g.sky.hours.toFixed(2); d.weather = g.sky.weather || 'clear'; d.money = Math.round(p.money); d.health = Math.max(35, Math.round(p.health)); store.set('save', d);
  }
  photo(url, cap) { this.pics.unshift({ url, cap }); this.pics.length = Math.min(this.pics.length, 9); store.set('pics', this.pics); }
  /** a new story; settings and the photo album stay */
  reset() { this.d = FRESH(); this.had = false; store.set('save', null); }
}
