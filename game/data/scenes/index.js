// All scenes of the street. One file per subject, how to write one: docs/SCENES.md. The director (js/life/director.js) plays them, dialogue/scenes.js hands their lines to the recordings.
import love from './love.js'; import quarrels from './quarrels.js'; import work from './work.js'; import trouble from './trouble.js'; import joy from './joy.js'; import absurd from './absurd.js'; import rally from './rally.js'; import kaplan from './kaplan.js';
export const SCENES = [...love, ...quarrels, ...work, ...trouble, ...joy, ...absurd, ...rally, ...kaplan];
