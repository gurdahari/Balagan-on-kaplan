// Entry point: keeps the page alive with a clear message if the graphics cannot start.
import { Game } from './main.js';
const g = window.game = new Game(document.getElementById('view'));
g.start().catch(e => { console.error(e); g.fail?.(e); });
