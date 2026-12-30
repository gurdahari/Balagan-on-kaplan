// All scenes of the street. One file per subject, how to write one: docs/SCENES.md. The director (js/life/director.js) plays them, dialogue/scenes.js hands their lines to the recordings.
import love from './love.js'; import quarrels from './quarrels.js';
export const SCENES = [...love, ...quarrels];
