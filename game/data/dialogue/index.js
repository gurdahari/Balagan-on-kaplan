// Everything people say in the game, in one place: one import per file of this folder (tools/dialogue/check.mjs makes sure that none is missing).
import * as road from './road.js';
import * as fight from './fight.js';
import * as police from './police.js';
import * as hero from './hero.js';
import * as protest from './protest.js';
import * as groups from './groups.js';
import * as life from './life.js';
import * as life2 from './life_things.js';
import * as scenes from './scenes.js';
import * as deeds from './deeds.js';
import * as minds from './minds.js';
import * as citylife from './citylife.js';
import * as table from './table.js';
import * as crash from './crash.js';
import * as home from './home.js';
import * as tv from './tv.js';
import * as passing from './passing.js';
import * as company from './company.js';
import * as present from './present.js';
import * as place from './place.js';
import * as fame from './fame.js';
import * as talkback from './talkback.js';
import * as whims from './whims.js';
import * as kerb from './kerb.js';
import * as thMinds from './threads_minds.js';
import * as thPlaces from './threads_places.js';
import * as pulse from './pulse.js';
import * as types from './types.js';
import * as thSaw from './threads_saw.js';
import * as sea from './sea.js';
import { ALL as T1 } from './talk1.js'; // the writers keep their own lists there
import { ALL as T2 } from './talk2.js';
const ALL = [
  road,
  crash,
  fight,
  police,
  hero,
  protest,
  groups,
  life,
  life2,
  scenes,
  deeds,
  minds,
  citylife,
  table,
  home,
  tv,
  passing,
  company,
  present,
  place, fame, talkback, whims, kerb,
  thMinds,
  thPlaces,
  pulse,
  types,
  thSaw, sea,
  ...T1,
  ...T2,
], map = k => Object.assign({}, ...ALL.map(m => m[k] || {})), list = k => ALL.flatMap(m => m[k] || []);
export { CAST, TAGS } from './cast.js';
export const LINES = map('LINES'), REPLY = map('REPLY'), TALKS = list('TALKS'), PHONE = list('PHONE'), THREADS = list('THREADS');
