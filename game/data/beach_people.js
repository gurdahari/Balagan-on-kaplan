// Who does what where on the beach, on which days, at which hours and in which weather. Read by js/life/shore.js. Where each row comes from: docs/handover/sea.md ("People and hours"). One row more = one group more. Edit freely.
//   kind   pool = swimmers and guests of the Gordon pool, circle = a ball kept in the air, volley = two against two at a real court, matkot = paddle ball, dance = folk dancing, gym = at the bars, sun = on towels and loungers, dusk = people who watch the sun go down, surf, fish, dogs, guard, yoga, drums
//   at     [metres inland, metres north] along the coast (frame of data/beach.js); w:1 = the first number counts from the water line; map:1 = [x, y] of the city map
//   d      days, 0 = Sunday ... 6 = Shabbat      h  from, to; 'dusk' = sunset, 'dusk+1' = an hour later, 'dawn'
//   n      [least, most] people      p  how often it is there at all (0 ... 1, decided anew every day)      mo  months (left out = all year)      wet:1 = also in the rain      row  what comes first when there is no room for all (small = first)
const all = '0123456', end = '56', AFT = [15, 'dusk+.3'];
/** hour of the sunset in Tel Aviv, one number per month (clock time, summer time included) */
export const SUNSET = [16.9, 17.4, 17.8, 19.1, 19.5, 19.8, 19.8, 19.4, 18.7, 18.1, 16.7, 16.6];
/** [day, from, to, share of the courts that are taken] by beach; the first that fits counts */
export const COURTS = {
  gordon:[['6', 8, 'dusk+.4', .8], ['5', 9, 'dusk+.4', .65], [all, 15, 'dusk+.4', .4], [all, 7, 15, .12]], frishman:[['56', 9, 'dusk+.4', .7], [all, 15, 'dusk+.4', .35]],
  bograshov:[['56', 10, 'dusk+.3', .5], [all, 15.5, 'dusk+.3', .25]], trumpeldor:[['56', 10, 'dusk+.3', .5], [all, 15.5, 'dusk+.3', .25]], jerusalem:[['56', 10, 'dusk+.3', .5], [all, 15.5, 'dusk+.3', .2]], geula:[['56', 10, 'dusk+.3', .55], [all, 15.5, 'dusk+.3', .25]], aviv:[['56', 10, 'dusk+.3', .5], [all, 15.5, 'dusk+.3', .2]], hilton:[['56', 10, 'dusk', .4]],
};
/** courts (numbers in THINGS.vpost) where the ball goes over the net with feet, chest and head: the first club at Gordon, the league of the beach at Frishman */
export const FOOT = [14, 17];
export const GROUPS = [
  // the dance floor at Gordon: the light rectangle with the painted orange rings on the promenade, opposite the nets
  { id:'dance', kind:'dance', at:[110.5, 1288.5], d:'6', h:[11, 'dusk+.6'], n:[14, 26], row:0 },
  { id:'dance_s', kind:'dance', at:[110.5, 1288.5], d:'6', h:[19, 23], mo:[6,7,8,9], n:[16, 28], row:0 },
  // a football that must not touch the sand
  { id:'keep_gordon', kind:'circle', at:[17, 1212], w:1, d:end, h:[10, 'dusk+.3'], n:[4, 6], row:1 }, { id:'keep_gordon2', kind:'circle', at:[13, 1172], w:1, d:all, h:AFT, n:[4, 5], p:.8, row:3 },
  { id:'keep_frish', kind:'circle', at:[14, 905], w:1, d:end, h:[10, 'dusk+.3'], n:[4, 6], row:1 }, { id:'keep_frish2', kind:'circle', at:[13, 786], w:1, d:all, h:AFT, n:[4, 5], p:.6, row:3 }, { id:'keep_bogra', kind:'circle', at:[14, 648], w:1, d:end, h:[11, 'dusk+.3'], n:[4, 6], row:2 },
  { id:'keep_trump', kind:'circle', at:[12, 402], w:1, d:end, h:[11, 'dusk+.2'], n:[4, 5], p:.8, row:2 }, { id:'keep_jeru', kind:'circle', at:[14, 158], w:1, d:end, h:[11, 'dusk+.3'], n:[4, 6], row:2 }, { id:'keep_geula', kind:'circle', at:[14, -78], w:1, d:end, h:[11, 'dusk+.3'], n:[4, 5], p:.8, row:2 }, { id:'keep_aviv', kind:'circle', at:[14, -318], w:1, d:all, h:AFT, n:[4, 5], p:.7, row:2 },
  // matkot: on the firm sand near the water, not in front of the swimmers
  ...[['gordon', 1148, 1], ['gordon2', 1232, 2], ['frish', 938, 1], ['frish2', 832, 3], ['bogra', 700, 2], ['bogra2', 606, 1], ['trump', 468, 1], ['trump2', 372, 2], ['trump3', 330, 3], ['jeru', 226, 1], ['jeru2', 92, 2], ['geula', -118, 1], ['geula2', -200, 3], ['aviv', -285, 2]].map(([k, v, row]) => ({ id:'mat_'+k, kind:'matkot', at:[5.5, v], w:1, d:row < 3 ? all : end, h:row < 3 ? [9, 'dusk+.3'] : [10, 'dusk'], p:row < 2 ? .95 : .7, n:[2, 2], row })),
  // the bars of the open-air gyms
  { id:'gym_gordon', kind:'gym', at:[70, 1004.5], d:all, h:[6, 22], n:[2, 5], wet:0, row:2 }, { id:'gym_bogra', kind:'gym', at:[105.5, 640], d:all, h:[6, 22], n:[1, 4], row:3 }, { id:'gym_trump', kind:'gym', at:[103, 414], d:all, h:[6, 22], n:[1, 3], p:.8, row:3 }, { id:'gym_jeru', kind:'gym', at:[92, 85], d:all, h:[6, 22], n:[2, 5], row:3 },
  // towels on the sand; how many of them come out is a question of month, hour and weather
  ...[['gordon', 22, 1192, 34], ['gordon2', 26, 1258, 30], ['frish', 24, 906, 40], ['frish2', 24, 842, 30], ['bogra', 24, 650, 36], ['trump', 20, 430, 30], ['trump2', 18, 356, 30], ['jeru', 22, 196, 34], ['jeru2', 24, 62, 30], ['geula', 24, -92, 36], ['geula2', 26, -168, 28], ['aviv', 26, -345, 40]].map(([k, u, v, w], i) => ({ id:'sun_'+k, kind:'sun', at:[u, v], w:1, wide:w, d:all, h:[9, 'dusk'], n:[2, 12], row:3+i%2 })),
  // the last hour of light
  ...[['gordon', 34, 1222], ['frish', 36, 880], ['bogra', 38, 668], ['trump', 30, 446], ['jeru', 34, 128], ['geula', 38, -60], ['aviv', 40, -300]].map(([k, u, v]) => ({ id:'dusk_'+k, kind:'dusk', at:[u, v], w:1, wide:46, d:all, h:['dusk-1.1', 'dusk+.35'], n:[3, 11], row:1 })),
  // surfers: the reef break south of the breakwater of the Hilton, all year, most of them early and late
  { id:'surf_hilton', kind:'surf', at:[-1609, 1835], map:1, d:all, h:['dawn', 'dusk+.2'], n:[4, 8], wet:1, row:0 },
  { id:'fish', kind:'fish', at:[-1709, 2001], map:1, d:all, h:[5.5, 22], n:[2, 4], wet:0, row:2 },
  { id:'dogs', kind:'dogs', at:[-1454, 2107], map:1, d:all, h:[6, 'dusk+1.5'], n:[2, 5], row:1 },
  // the Gordon pool: open all year, the water always has 24 degrees
  ...[['0', 13.5, 21], ['1234', 6, 21], ['5', 6, 19], ['6', 7, 18]].map(([d, a, b]) => ({ id:'pool'+d, kind:'pool', at:[43, 1558], d, h:[a, b], n:[8, 17], wet:1, row:0 })),
  { id:'yoga', kind:'yoga', at:[30, -232], w:1, d:'56', h:[7, 9.5], n:[6, 10], row:2 },
  { id:'drums', kind:'drums', at:[34, -238], w:1, d:'5', h:['dusk-1.7', 'dusk+1'], n:[9, 16], row:0 },  // Charles Clore: towels between the grey canopies, the gym under the sails, yoga on the lawn on the mornings of the weekend, the sunset from the lawn and from the sand, dogs that run free south of the bathing beach
  { id:'sun_clore', kind:'sun', at:[20, -1352], w:1, wide:36, d:all, h:[9, 'dusk'], n:[3, 12], row:2 }, { id:'sun_clore2', kind:'sun', at:[17, -1412], w:1, wide:26, d:all, h:[9, 'dusk'], n:[2, 9], row:3 },
  { id:'gym_clore', kind:'gym', at:[123.4, -808.4], d:all, h:[6, 22], n:[1, 4], row:2 }, { id:'yoga_clore', kind:'yoga', at:[65, -931], d:'56', h:[8, 10], n:[6, 10], row:2 },
  { id:'dusk_clore', kind:'dusk', at:[26, -1372], w:1, wide:40, d:all, h:['dusk-1.1', 'dusk+.35'], n:[3, 9], row:1 }, { id:'dusk_clore2', kind:'dusk', at:[56, -905], wide:30, d:all, h:['dusk-1.2', 'dusk+.35'], n:[3, 9], row:1 },
  { id:'dogs_clore', kind:'dogs', at:[4, -1572], d:all, h:[6, 'dusk+1.5'], n:[2, 4], row:2 },
];
/** the lifeguards are on duty only here and then: [number of the hut in THINGS.hut, months, from, to]. December 2026: Frishman, Jerusalem, Charles Clore, 7 to 15; January and February 2027 only Jerusalem; summer everywhere */
export const GUARDS = [[2, [12], 7, 15], [4, [12, 1, 2], 7, 15], [6, [12], 7, 15], ...[0, 1, 2, 3, 4, 5, 6].map(i => [i, [5, 6, 7, 8, 9, 10], 7, 17.75])];
/** share of the towels that are out by month, before the hour and the weather are asked */
export const SUNNY = [.18, .22, .35, .5, .75, .95, 1, 1, .95, .8, .5, .25];
// ------------------------------------------------------------------ clothes: fields as in KINDS of data/street.js; ordinary beach and sports wear, everybody is grown up
const HAIR = 'curls short wild fade full crop', FIT = { male_adult_16:3, male_adult_09:2.6, sports_male_04:1.8, male_adult_17:1 }, FIF = { female_adult_17:3, female_adult_12:2 }, BEARD = [.24,.36,.05,.05,.18,.12,0], SKIN = [1,3,6,5,3,1,.6];
export const LOOKS = {
  ballm:{ id:'ballm', sex:'m', on:FIT, age:[5,5,.3], top:'beach', tank:.4, ink:.35, pants:'black navy olive sand grey rust', legs:'shorts shorts short', shoes:'flops', cut:HAIR, print:[.22,[4,5,3,13]], beard:BEARD, skin:SKIN }, ballf:{ id:'ballf', sex:'f', on:FIF, age:[5,5,.1], top:'sport', tank:.6, wig:'sport', pants:'black black navy wine coal', legs:'short shorts leggings', shoes:'flops', skin:SKIN },
  matm:{ id:'matm', sex:'m', on:{ ...FIT, male_adult_01:1.4, male_adult_12:1 }, age:[2,6,4], top:'beach', tank:.45, ink:.2, pants:'black navy olive sand grey rust denim', legs:'shorts shorts short', shoes:'flops', cut:HAIR+' thin crown', beard:BEARD, skin:SKIN, wear:[['cap','head',.35],['sunglasses','head',.3,'sun']] }, matf:{ id:'matf', sex:'f', on:FIF, age:[3,6,2], top:'beach', tank:.5, wig:'sport', pants:'black denim navy olive', legs:'shorts short leggings', shoes:'flops', skin:SKIN, wear:[['sunglasses','head',.3,'sun']] },
  gymm:{ id:'gymm', sex:'m', on:FIT, age:[5,5,.2], top:'sport', tank:.6, ink:.4, pants:'black black coal navy grey', legs:'shorts shorts pads', shoes:'white grey black', cut:'fade fade crop short undercut', beard:BEARD, skin:SKIN }, gymf:{ id:'gymf', sex:'f', on:FIF, age:[5,5,.1], top:'sport', tank:.6, wig:'sport', pants:'black black coal wine', legs:'leggings', shoes:'white grey red', skin:SKIN },
  sunm:{ id:'sunm', sex:'m', on:{ ...FIT, male_adult_01:1.6, male_adult_06:1 }, age:[4,5,1.4], top:'beach', tank:.3, ink:.3, pants:'black navy olive sand grey rust denim', legs:'shorts short shorts slim', shoes:'flops', cut:HAIR, print:[.25,[4,5,3,13,32]], beard:BEARD, skin:SKIN, wear:[['sunglasses','head',.4,'sun'],['cap','head',.14],['hat_straw','head',.1,'sun']] }, sunf:{ id:'sunf', sex:'f', on:{ ...FIF, female_adult_15:.8 }, age:[5,5,1], top:'beach', tank:.5, pants:'light denim white sand black', legs:'short shorts crop', shoes:'flops', skin:SKIN, print:[.2,[5,4,15]], wear:[['sunglasses','head',.5,'sun'],['hat_straw','head',.2,'sun']] },
  coolm:{ id:'coolm', sex:'m', on:{ male_adult_16:3, male_adult_09:2, male_adult_06:1.4, male_adult_20:1.4, male_adult_04:1 }, age:[4,5,1.4], top:'city', pants:'denim denim black coal olive grey', legs:'slim own wide', shoes:'white black grey', cut:HAIR, beard:BEARD, skin:SKIN }, coolf:{ id:'coolf', sex:'f', on:{ female_adult_17:2.4, female_adult_12:1.4, female_adult_13:1.4, female_adult_01:1, female_adult_04:.6 }, age:[5,5,1.2], top:'women', pants:'denim black light coal olive', legs:'slim leggings wide', shoes:'white black grey', skin:SKIN },
  folkm:{ id:'folkm', sex:'m', on:{ male_adult_11:2, male_adult_14:2, male_adult_03:1.4, male_adult_05:1.2, male_adult_06:1.4, male_adult_09:1, male_adult_16:.8 }, age:[.6,3,6], top:['old','city','beach'], pants:'denim black grey navy beige', legs:'slim own wide', shoes:'white grey black', cut:'short thin crown full crop', beard:BEARD, skin:SKIN }, folkf:{ id:'folkf', sex:'f', on:{ female_adult_13:2.4, female_adult_05:1.4, female_adult_01:1.4, female_adult_15:1.4, female_adult_08:1.4, female_adult_17:1 }, age:[.6,3,6], top:['oldf','women','beach'], pants:'black denim navy grey wine', legs:'slim leggings wide own', shoes:'white grey black', skin:SKIN },
  wetm:{ id:'wetm', sex:'m', on:{ sports_male_04:2, male_adult_16:2, male_adult_09:1.4 }, age:[5,5,.3], top:'black', pants:'black', legs:'leggings', shoes:'flops', cut:HAIR, beard:BEARD, skin:SKIN }, wetf:{ id:'wetf', sex:'f', on:{ female_adult_17:3, female_adult_12:1 }, age:[5,5,.1], top:'black', wig:'sport', pants:'black', legs:'leggings', shoes:'flops', skin:SKIN },
  swimm:{ id:'swimm', sex:'m', on:{ ...FIT, male_adult_01:1.2, male_adult_11:.8 }, age:[2,5,5], top:'sport', tank:.7, ink:.15, pants:'black navy coal wine', legs:'short short shorts', shoes:'flops', cut:'crop short fade thin', beard:BEARD, skin:SKIN }, swimf:{ id:'swimf', sex:'f', on:{ ...FIF, female_adult_13:1 }, age:[2,5,5], top:'sport', tank:.8, wig:'sport', pants:'black navy wine coal', legs:'short shorts leggings', shoes:'flops', skin:SKIN },
  fishm:{ id:'fishm', sex:'m', on:{ male_adult_11:2, male_adult_14:2, male_adult_12:1.4, male_adult_06:1.4, male_adult_01:1 }, age:[.4,4,6], top:['old','city'], pants:'olive grey denim black', legs:'own slim wide', shoes:'grey black sandals', cut:'short thin crown', beard:BEARD, skin:SKIN, wear:[['cap','head',.6]] },
  guardm:{ id:'guardm', sex:'m', on:{ male_adult_16:2, male_adult_09:2, male_adult_01:1 }, age:[1,6,3], top:'beach', tank:.6, pants:'red navy', legs:'shorts', shoes:'flops', cut:'short thin crop curls', beard:BEARD, skin:[0,1,5,6,4,1,.4], wear:[['sunglasses','head',.8,'sun'],['cap','head',.5]] },
};
/** which of them go where, [men, women, share of women] */
export const CAST = { circle:['ballm', 'ballf', .28], volley:['ballm', 'ballf', .4], matkot:['matm', 'matf', .36], gym:['gymm', 'gymf', .3], sun:['sunm', 'sunf', .55], dusk:['coolm', 'coolf', .52], dance:['folkm', 'folkf', .62], surf:['wetm', 'wetf', .25], pool:['swimm', 'swimf', .45], fish:['fishm', 'fishm', 0], dogs:['coolm', 'coolf', .5], yoga:['gymm', 'gymf', .75], drums:['sunm', 'coolf', .35], guard:['guardm', 'guardm', 0] };
/** words on the screen: [Hebrew, English] */
export const WORDS = {
  circle:['המעגל עם הכדור', 'The circle with the ball'], matkot:['משחק מטקות', 'A game of matkot'], volley:['משחק כדורעף', 'A game of volleyball'], dance:['רחבת הריקודים', 'The dance floor'], gym:['המתח', 'The pull-up bars'], pool:['הקופה של הבריכה', 'The desk of the pool'], pool_ask:['לשאול כמה עולה', 'Ask for the price'],
  join_circle:['להצטרף למעגל', 'Join the circle'], join_matkot:['לקחת מטקה', 'Take a paddle'], join_dance:['להצטרף למעגל', 'Join the circle'],
  how:['ללחוץ E, רווח או עכבר כשהטבעות נפגשות · הליכה = יציאה', 'Press E, space or the mouse when the rings meet · walking = leave'], touch:['לגעת כשהטבעות נפגשות', 'Touch when the rings meet'], row:['ברצף', 'in a row'], best:['השיא של היום', 'Best of the day'], full:['המעגל כבר מלא', 'The circle is full'],
};
/** how the others count aloud, [touches, Hebrew, English] */
export const COUNT = [[5,'חמש!','Five!'],[10,'עשר!','Ten!'],[15,'חמש עשרה!','Fifteen!'],[20,'עשרים! אף אחד לא נושם!','Twenty! Nobody breathe!'],[30,'שלושים! מישהו מצלם?','Thirty! Is anybody filming this?'],[40,'ארבעים! תתקשרו לגינס!','Forty! Call Guinness!'],[50,'חמישים! אני עוזב הכול ועובר לגור במעגל!','Fifty! That is it, I am moving into this circle!']];
