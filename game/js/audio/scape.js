// Everything that is heard without somebody calling for it: traffic, the air of the place, talk, the rally, radio and music. One object, updated once a frame.
import { OPEN } from './engine.js';
import { Traffic } from './traffic.js';
import { Ambience } from './ambience.js';
import { Voices } from './voices.js';
import { Lines } from './lines.js';
import { Talk } from './talk.js';
import { Mass } from './mass.js';
import { Radio } from './radio.js';
import { Score } from './music.js';
export class Scape {
  constructor(g) {
    this.g = g; const A = this.A = g.sound; A.attach(g); this.voices = new Voices(g); this.lines = new Lines(); this.talk = new Talk(g, this.voices, this.lines); this.traffic = new Traffic(g); this.air = new Ambience(g); this.mass = new Mass(g, this.voices, this.lines); this.radio = new Radio(g); this.score = new Score(g); A.crowd = this.mass;
    g.on('enter', c => this.radio.enter(c)); g.on('exit', () => this.radio.exit());
    // the first click or key wakes the sound, so that the home screen has its music
    const f = () => { A.start(); if (A.ctx?.state === 'running' || A.ready) for (const e of ['pointerdown','keydown','touchend']) removeEventListener(e, f, true); }; for (const e of ['pointerdown','keydown','touchend']) addEventListener(e, f, true);
  }
  /** a person says a text; o.id = line of data/dialogue, else it is looked up */
  say(p, text, o = {}) { this.voices.say(p, text, { id:this.lines.id(text), ...o }); }
  /** a short remark for a moment (near, bump, horn, crash ...); false = nothing fits */
  bark(p, kind) { return this.talk.bark(p, kind); }
  /** loudspeakers: the stage of a rally, or the voice of a mall */
  announce(text, sex, near) { if (this.g.event) { Promise.resolve().then(() => { const q = this.g.event?.speech; this.mass.say(q?.text === text ? q : { text, sex, length:1.5+text.length*.072 }); }); return; } this.voices.say({ d2:(1-near)**2*160, sex, id:sex === 'f' ? 4 : 7, temper:.3 }, text, { id:this.lines.id(text), flat:true, vol:.55+.45*near, rate:.96 }); }
  /** seconds of the recording of a text, 0 = none */
  /** the sound that belongs to a gesture */
  gest(p, clip) { this.talk?.gest(p, clip); }
  secs(text) { return this.voices.lasts(this.lines.id(text)); }
  /** silence: everybody at once, or one person in the middle of his line (softly, within s seconds). The text above his head is not touched */
  hush(p, s = .35) { if (p) return this.voices.cease(p, s); this.voices.hush(); this.talk.clear(); }
  /** the game stands still or goes on */
  pause(on) { this.A.pause(on); this.radio.hold(on); if (on) this.hush(); }
  /** dt = time that passes in the world, 0 while the game stands still; real = time of the clock on the wall */
  update(dt, real = dt) {
    const A = this.A; if (!A.ready) return; A.update(real); this.score.update(); if (!(dt > 0) || A.asleep) return; const T = performance.now(); this.radio.update(dt); this.traffic.update(dt); this.air.update(dt); A.ev.steps(); this.talk.update(dt); this.voices.update(dt); this.mass.update(dt); this.ms = (this.ms || 0)*.98+(performance.now()-T)*.02;
  }
}
export { OPEN };
