// All lines of the street scenes (data/scenes) for the recordings. Written there, not here: this file only hands them over.
import { SCENES } from '../scenes/index.js';
import { lines } from '../../js/life/script.js';
export const LINES = lines(SCENES);
