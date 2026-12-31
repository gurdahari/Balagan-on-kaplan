// Shops that are only a hole in the wall, and the last resort when a kind does not fit into its room: a counter from side to side, somebody behind it, goods up to the ceiling.
import { clamp } from '../../core/util.js';
import { GOODS } from '../../../data/rooms.js';
import * as K from './kits.js';
import { S } from './shape.js';
import { PI, dress, lights, calm, back, card } from './lay.js';
import { sells, kindOf } from './brand.js';
const OF = { market:'snack', kiosk:'tobacco', rest:'meal', italian:'meal', grill:'meal' };
/** what stands on the boards of the back wall (groups of goods.json) */
const WALL = { market:'dry can snack soda', kiosk:'snack bar mag soda', cafe:'lid dry', bakery:'dry carton', juice:'carton pet', sweet:'snack lid', gelato:'lid tub', street:'can soda', falafel:'can soda', shawarma:'can soda', hummus:'can soda', pizza:'can soda', burger:'can soda', rest:'can wine', italian:'can wine', asian:'can soda', grill:'can beer', bar:'spirit beer', wine:'wine', nuts:'snack tub', wineshop:'wine spirit', greens:'can dry', deli:'can lid', butcher:'can lid', fish:'can lid', clothes:'fabric', shoes:'shoebox', sport:'shoebox ebox', bags:'fabric', jewels:'small', cosmetics:'cream small', optic:'small', electro:'phone ebox', home:'lid tub', books:'spine book', toys:'ebox snack', music:'record', pets:'pet_food can', flowers:'lid', pharm:'med cream', health:'med tub', gallery:'art', bikes:'ebox', print:'mag', gym:'pet tub', hair:'cream clean', laundry:'clean carton', estate:'mag', locks:'small ebox', tailor:'fabric', office:'spine', clinic:'med', rent:'mag', bank:'mag' };
const FOOD = /^(cafe|bakery|juice|sweet|gelato|street|falafel|shawarma|hummus|pizza|burger|rest|italian|asian|grill|bar|wine)$/;
export function *tiny(m) {
  const kind = kindOf(m.e), of = sells(m, OF[kind] || (GOODS[kind] ? kind : null)), s = dress(m, ['white','wood','tiles','green']), side = calm(m), X = back(side); yield; lights(m, FOOD.test(kind) ? 'bulb' : 'panel'); yield;
  // in a deep room a wall stands behind the counter
  const zb = Math.max(m.z0, -3.2), d = -zb; if (zb > m.z0+.05) { m.wall = zb; m.g.use(...s.wall.slice().reverse()).box(m.x0, 0, zb-.08, m.x1, m.h, zb, 'z'); m.hit(m.x0, 0, m.z0, m.x1, m.h, zb, 'stone'); }
  const D = clamp(d*.17, .36, .50), keep = clamp(d-D-1.16, .50, .80), len = m.w-.64, x = (side === 'L' ? m.x0 : m.x1)+X*len/2, h = .98; m.at(x, 0, zb+keep+D/2); K.counter(m, len, { d:D, front:m.pick([[S.veneer, s.wood],[S.satin, s.accent],[S.tilesP, s.accent]]), top:[S.satin,'#e4e0d6'] }); K.register(m, 0, h, -.03, {}); m.spot('keep', 0, -D/2-.27, 0, { clips:['work_counter','arms_crossed','phone_text'] }); m.spot('till', 0, D/2+.40, PI, { of }); m.up(); yield;
  m.at(x, 0, zb); K.backshelf(m, len, { goods:(WALL[kind] || 'dry can').split(' '), d:.14, Y:m.h > 2.75 ? [1.14,1.46,1.78,2.10] : [1.14,1.46,1.78], wood:true, col:s.wood }); m.up(); yield;
  if (FOOD.test(kind) && of) { m.on(side === 'L' ? 'R' : 'L', Math.max(-1.0, zb/2), 0); K.menu(m, 0, Math.min(m.h-.55, 2.35), Math.min(1.2, d-.6), .8, 'תפריט', card(of, 4).map(q => [q.he, q.nis]), {}); m.up(); } const [a, b] = m.way(); K.mat(m, (a+b)/2, -.50, Math.min(1.3, b-a), .5, '#3b3a38');
}
