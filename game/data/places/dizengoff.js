// Fronts of real places: Dizengoff, the square, King George, Bograshov, Frishman, Sheinkin. Format: docs/orders/real.md and world/places.js; at = metres of the map (x east, y north).
// Written from pictures of the place itself (src); the line above an entry says what they show and when they were taken. What no picture shows is left plain.
const T = (c = '#2a211b') => (x, d) => ['table', x, d, 0, c], C = c => (x, d, a) => ['chair', x, d, a, c], P = 'https://www.gillespudlowski.com/', E = 'https://eatintlv.com/listing/', seen = '2026-12-31', sure = 'photo';
/** a table for two or four: tb, ch = makers above, x and metres from the wall */
const set = (tb, ch, x, d, four) => [tb(x, d), ch(x-.62, d, 90), ch(x+.62, d, -90), ...four ? [ch(x, d+.62, 180), ch(x, d-.62, 0)] : []];
/** a high table with stools at its sides */
const high = (x, d, c, s) => [['hightable', x, d, 0, c], ['stool', x-.55, d, 0, s], ['stool', x+.55, d, 0, s]];
/** a small line of text on a board that belongs to a longer one beside it */
const thin = s => ['', s, ''];
const black = T('#22201e'), white = T('#efeeea'), marble = T('#dcd7cc'), oak = T('#c9904e'), cB = C('#1f2021'), cW = C('#c08a4e'), cD = C('#5a3622'), linen = T('#f4f3ef'), check = T('#d3625c');
export default {
  // ---------------------------------------------------------------- King George and Shlomo HaMelech
  // 2025, June and August 2026: dark board over the whole front, the name in thin golden letters with a light above it, dark awning with a white edge, all open below it, white tiled kitchen, white tables with wooden chairs, high tables with black stools
  hakosem:{ he:['הקוסם', 'פלאפל הקוסם', 'הקוסם | שלמה המלך'], en:['HaKosem', 'Hakosem Falafel', 'Falafel Hakosem'], at:[-893, 398], addr:'Shlomo HaMelech 1', src:[P+'433458/restaurants/tel-aviv-retour-chez-le-magicien-du-houmous', 'https://asif.org/en/restaurants/hakosem/', E+'hakosem/'], seen, sure, w:9.2,
    skin:['plaster', '#e6dcbb'], base:['#3a342c', .12],
    open:[ { t:'window', x:-3.0, w:2.8, y:.95, h:1.65, frame:'#1b1816', fold:1, bar:['steel', .14, '#b98f3c'] }, { t:'door', x:-.75, w:1.5, h:2.6, frame:'#1b1816', leaf:'none' }, { t:'window', x:2.25, w:4.2, y:.95, h:1.65, frame:'#1b1816', fold:1, bar:['steel', .14, '#b98f3c'] } ],
    sign:{ t:'letters', x:0, y:3.0, w:9.0, h:.72, board:'#2a211c', ink:'#d3ab45', text:'הקוסם', font:'miriam' },
    awning:{ t:'drop', x:0, w:9.0, y:2.95, d:2.2, c:'#2d2c2b' }, lamps:[ ['tube', 0, 2.72, 8.4] ],
    out:[ ...high(-3.2, 1.6, '#c8a24e', '#22201e'), ...high(-1.9, 2.7, '#c8a24e', '#22201e'), ...set(white, cW, 1.0, 1.6, 1), ...set(white, cW, 3.0, 1.6, 1), ...set(white, cW, 2.0, 3.1, 1), ['planter', 4.3, .7, 0, '#3a2a20'] ],
    in:{ floor:['tile', '#6c6a66'], wall:'#efece4', counter:'steel', light:'white', what:['open kitchen in steel and white tiles', 'shawarma spit', 'bowls of tomatoes', 'cooks in white shirts and black aprons with the golden name'] } },
  // August 2026: ground floor of a white round house, cream pillars with long brass lamps, small dark letters on a pillar, big panes in thin white frames, wide cream parasols, round marble tables, black chairs and stools, a bench of light wood
  cafe38:{ he:['קפה 38'], en:['Cafe 38', 'Café 38'], at:[-854, 746], addr:'Shlomo HaMelech 38', src:[P+'433395/restaurants/tel-aviv-retour-au-cafe-38'], seen, sure, w:9.6,
    skin:['plaster', '#f0e7d6'],
    open:[ { t:'window', x:-2.9, w:3.1, y:.35, h:2.35, frame:'#e8e4da', grid:[3, 1] }, { t:'door', x:.35, w:1.7, h:2.7, frame:'#e8e4da', leaf:'glass', double:1 }, { t:'window', x:3.35, w:2.5, y:.35, h:2.35, frame:'#e8e4da', grid:[2, 1] } ],
    sign:{ t:'letters', x:1.65, y:1.5, w:.86, h:.24, board:null, ink:'#4d4238', text:'CAFÉ 38', font:'bellefair' }, lamps:[ ['lantern', 1.65, 2.0], ['lantern', -.95, 2.0], ['lantern', -4.6, 2.0] ],
    out:[ ...set(marble, cB, -3.4, 1.5, 1), ...set(marble, cB, -1.5, 1.6), ...set(marble, cB, 2.0, 1.6, 1), ...set(marble, cB, 3.9, 1.6), ...set(marble, cB, -2.6, 3.4), ...set(marble, cB, 3.0, 3.4), ['bench', 0, 3.2, 0, '#b98d5a'], ['umbrella', -2.6, 2.6, 0, '#eadfc6'], ['umbrella', 2.9, 2.6, 0, '#eadfc6'] ],
    side:{ w:6.6, open:[ { t:'window', x:-1.6, w:2.9, y:.35, h:2.35, frame:'#e8e4da', grid:[3, 1] }, { t:'window', x:1.6, w:2.9, y:.35, h:2.35, frame:'#e8e4da', grid:[3, 1] } ], lamps:[ ['lantern', 0, 2.0] ], out:[ ...set(marble, cB, -1.7, 1.5), ...set(marble, cB, 1.7, 1.5), ['umbrella', 0, 2.4, 0, '#eadfc6'] ] },
    in:{ floor:['wood', '#4a3626'], wall:'#e6dcc8', counter:'wood', light:'warm', what:['bar with stools', 'dark wooden floor', 'vases with sunflowers'] } },
  // August 2026: white rough wall with a white light board in a dark frame, dark red narrow letters, black steel door and panes, a strip of glass above; beside it the new part, dark blue under a blue awning, with bottles behind the panes; red and white checked cloths, old school chairs
  kapara:{ he:['קפארה מיו', 'כפרה מיו'], en:['Kapara mio', 'Kapara Mio', 'Kapara Mio Trattoria'], at:[-777, 559], addr:'King George 105a', src:[P+'433116/restaurants/tel-aviv-kapara-mio-les-pates-du-bonheur-en-famille'], seen, sure, w:9.0,
    skin:['plaster', '#e9e7e1'],
    open:[ { t:'door', x:-3.0, w:1.7, h:2.3, frame:'#1d1e1f', leaf:'none' }, { t:'window', x:-1.15, w:1.8, y:.12, h:2.18, frame:'#1d1e1f', grid:[1, 3] }, { t:'window', x:1.55, w:2.1, y:.35, h:2.1, frame:'#22252c', grid:[3, 3] }, { t:'door', x:3.4, w:1.4, h:2.45, frame:'#22252c', leaf:'none' } ],
    sign:[ { t:'box', x:-2.2, y:2.62, w:2.9, h:.52, board:'#f6e8e1', ink:'#4b2627', text:'KAPARA MIO TRATTORIA', font:'karantina' }, { t:'painted', x:2.3, y:2.56, w:4.3, h:.9, board:'#232f63', ink:'#232f63', text:' ' } ],
    awning:{ t:'drop', x:2.3, w:4.3, y:3.35, d:2.6, c:'#26336b' }, lamps:[ ['spot', -3.95, 1.9] ],
    out:[ ...set(check, cW, -3.6, 2.1), ...set(check, cW, -1.5, 1.5, 1), ...set(check, cW, 1.0, 1.6, 1), ...set(check, cW, 3.0, 1.7, 1), ...set(check, cW, .2, 3.3), ...set(check, cW, 2.2, 3.3) ],
    in:{ floor:['tile', '#8a4a35'], wall:'#e9e2d2', counter:'#1b1b1b', light:'warm', what:['black counter', 'plates on the wall', 'shelves of wine bottles', 'red plate "Roma"'] } },
  // night of August 2026: raised terrace behind a big ficus wound with lights, dark blue awning with the name in small white letters, cream walls, black steel windows, dark blue cloths, black chairs
  calabria:{ he:['קלבריה'], en:['Calabria Trattoria del', 'Calabria Trattoria del Sud', 'Calabria'], at:[-983, 173], addr:'Ben Zion Blvd 1, King George', src:[P+'433799/restaurants/tel-aviv-bentzi-arbel-fait-chanter-litalie-du-sud'], seen, sure, w:10,
    skin:['plaster', '#f1e3c6'],
    open:[ { t:'window', x:-.9, w:2.4, y:.75, h:1.85, frame:'#26262a', grid:[4, 2] }, { t:'door', x:1.6, w:1.8, h:2.6, frame:'#26262a', leaf:'none' }, { t:'window', x:3.7, w:1.9, y:.75, h:1.85, frame:'#26262a', grid:[3, 2] } ],
    sign:{ t:'none' }, awning:{ t:'drop', x:0, w:9.8, y:3.25, d:3.0, c:'#1f2442', text:'CALABRIA.  trattoria del sud', ink:'#f3f1ea', font:'rubik' },
    lamps:[ ['string', -4.7, 2.75, 4.7, 1.4], ['globe', -2.6, 2.0], ['globe', 2.6, 2.0] ], wall:[ ['poster', -3.7, 1.3, 1.1, 1.0, '#f7f2e6'] ],
    deck:{ w:9.8, d:3.4, c:'#8a4a35' }, rail:{ w:9.8, d:3.4, h:.95, t:'bars', c:'#1b1b1c', gap:[.6, 2.6] },
    out:[ ...set(T('#1f2a50'), cB, -3.8, 1.4, 1), ...set(T('#1f2a50'), cB, -1.7, 1.4, 1), ...set(T('#1f2a50'), cB, 3.7, 1.5, 1), ...set(T('#1f2a50'), cB, -2.8, 2.9), ...set(T('#1f2a50'), cB, 3.0, 2.9) ],
    in:{ floor:['tile', '#8a4a35'], wall:'#efe2c4', counter:'marble', light:'warm', what:['kitchen behind panes in black steel'] } },
  // 2017 and 2022: black steel with a rounded upper corner, white tiles and glass lamps behind it, low wooden sill to sit on, small black tables
  gaterie:{ he:['לה גאטרי', 'לה גטרי'], en:['La Gaterie', 'La Gaterie King George'], at:[-825, 487], addr:'King George 97', src:[P+'318074/rendez-vous/tel-aviv-un-cafe-et-plus-chez-gaterie', E+'la-gaterie-king-george/'], seen, sure, w:5.0,
    skin:['paint', '#1a1a1a'],
    open:[ { t:'window', x:.85, w:2.9, y:.5, h:2.3, frame:'#121212', grid:[2, 1], arch:.5 }, { t:'door', x:-1.6, w:1.15, h:2.7, frame:'#121212', leaf:'none', arch:.4 } ],
    sign:{ t:'painted', x:.85, y:2.95, w:1.9, h:.36, board:'#f1e7cf', ink:'#3a3228', text:'La Gaterie', font:'bellefair' },
    out:[ ['bench', .9, .35, 0, '#a9743f'], ...set(black, cB, -.6, 2.0), ...set(black, cB, 1.6, 2.1), ['planter', -2.35, .6, 0, '#2a2a28'] ],
    in:{ floor:['mosaic', '#8f8c86'], wall:'#f2f0ea', counter:'#1d1c1b', light:'warm', what:['white tiles up to the ceiling', 'glass lamps and round globes', 'dark cupboards', 'cream plate La Gaterie'] } },
  // about 2017: wide awning in green, yellow and red with the name in green on its white edge and again on a cream board, everything dark behind it, white tables
  abudabi:{ he:['חומוס אבו דאבי', 'חומוס אבו-דאבי'], en:['Hummus Abu Dhabi', 'Hummus Abu Dabi'], at:[-914, 352], addr:'King George 81', src:[E+'hummus-abu-dhabi/'], seen, sure, w:6.6,
    skin:['paint', '#26211d'], base:['#1b1816', .12],
    open:[ { t:'window', x:-1.35, w:3.4, y:.5, h:2.1, frame:'#151312', fold:1 }, { t:'door', x:1.4, w:1.3, h:2.6, frame:'#151312', leaf:'none' } ],
    sign:{ t:'painted', x:.4, y:2.72, w:5.6, h:.42, board:'#e9e3cf', ink:'#1f6b3a', text:'חומוס אבו-דאבי', font:'heebo' },
    awning:[ { t:'drop', x:-2.17, w:2.17, y:3.35, d:2.6, c:'#2c9447' }, { t:'drop', x:0, w:2.17, y:3.35, d:2.6, c:'#f0a02c', text:'חומוס אבו-דאבי', ink:'#1f7a3d' }, { t:'drop', x:2.17, w:2.17, y:3.35, d:2.6, c:'#d8352c' } ],
    lamps:[ ['string', .2, 2.5, 2.6] ],
    out:[ ...set(white, cB, -2.4, 1.8), ...set(white, cB, -.4, 1.9), ['planter', 2.7, 1.6, 0, '#3c3a36'], ['planter', -3.1, 2.8, 0, '#3c3a36'] ],
    in:{ floor:['tile', '#6f665a'], wall:'#2a2420', counter:'wood', light:'dim', what:['small warm lamps', 'reggae and African music'] } },
  // night of 2018: dark concrete, two wide openings folded away, light tubes over them, vines hanging down, the name in black on a green light at the top right, chairs of pale wood
  miznonkg:{ he:['המזנון', 'מזנון', 'המזנון קינג ג\'ורג\''], en:['Miznon', 'HaMiznon', 'Miznon King George'], at:[-1147, -60], addr:'King George 30', src:['https://www.timeout.com/israel/restaurants/miznon-king-george', E+'miznon-king-george/'], seen, sure, w:9.4,
    skin:['concrete', '#4c4a45'],
    open:[ { t:'window', x:-2.35, w:3.9, y:.06, h:2.6, frame:'#23221f', fold:1 }, { t:'door', x:.95, w:1.2, h:2.66, frame:'#23221f', leaf:'none' }, { t:'window', x:3.0, w:2.9, y:.06, h:2.6, frame:'#23221f', fold:1 } ],
    sign:{ t:'box', x:2.6, y:3.12, w:1.5, h:.42, board:'#2f9e58', ink:'#0c140e', text:'המזנון', font:'gveret' },
    lamps:[ ['tube', -2.4, 2.78, 2.0], ['tube', 2.5, 2.78, 2.0] ], wall:[ ['vine', -4.1, 2.3, 1.0, 1.1], ['vine', -1.2, 2.75, 1.5, .6], ['vine', .1, 2.4, .6, .9], ['poster', -4.45, 1.2, .3, .65, '#d8d4c8'] ],
    out:[ ...set(black, C('#d3a84e'), -3.4, 1.5, 1), ...set(black, C('#d3a84e'), -1.1, 1.6), ...set(black, C('#d3a84e'), 2.6, 1.5), ...set(black, C('#d3a84e'), 4.1, 1.6), ['hightable', -.05, .75, 0, '#20201e'] ],
    in:{ floor:['tile', '#9a9184'], wall:'#e6cdb4', counter:'#a9b8b8', light:'warm', what:['kitchen counter with whole cauliflowers and a bowl of tomatoes', 'green chalk boards with handwriting', 'enamel lamps', 'steel stairs'] } },
  // 2016 to 2018: raised terrace of stone under a big ficus, cream awning with a striped edge and bulbs, black walls. The record shop beside it was to move to Kikar Michaelis in December 2026, the club stays
  ozenbar:{ he:['אוזן בר', 'אוזןבר', 'אוזן בר, תא"'], en:['Ozen Bar', 'OzenBar', 'OZEN BAR'], at:[-988, 163], addr:'King George 48', src:[E+'ozen-bar/', 'https://www.timeout.com/israel/things-to-do/killin-it-on-king-george-where-to-hang-out-along-tel-avivs-bohemian-street'], seen, sure, w:6.0,
    skin:['paint', '#1d1c1c'], base:['#6a6966', .16, 'stone'],
    open:[ { t:'hatch', x:-1.7, w:2.1, y:1.05, h:1.45, frame:'#161515', bar:['wood', .4, '#2a2522'] }, { t:'door', x:1.75, w:1.5, h:2.35, frame:'#161515', leaf:'glass', double:1 } ],
    sign:{ t:'painted', x:.2, y:1.6, w:1.5, h:.62, board:'#141414', ink:'#f2f0ea', text:['OZENBAR', 'אוזןבר Café'], font:'frank' },
    awning:{ t:'drop', x:0, w:5.9, y:3.05, d:2.4, c:'#e6dcc2' }, lamps:[ ['string', -2.9, 2.75, 2.9] ], deck:{ w:5.9, d:3.4, c:'#77756f' }, rail:{ w:5.9, d:3.3, h:.95, t:'bars', c:'#1a1a1a', gap:[.9, 2.6] },
    out:[ ['chalk', -2.6, 3.0, 0], ...set(black, cB, -.6, 2.4), ...high(1.4, 2.7, '#2a2725', '#9a6a3c'), ['stool', -2.1, .75, 0, '#b4552c'], ['stool', -1.3, .75, 0, '#b4552c'] ],
    in:{ floor:['wood', '#7a5a3c'], wall:'#2a1f22', counter:'wood', light:'dim', what:['bar with hexagon shelves of bottles', 'chandelier', 'television over the bar', 'stage on the upper floor'] } },
  ozenshop:{ he:['האוזן השלישית'], en:['Third Ear', 'The Third Ear'], at:[-988, 163], addr:'King George 48', src:[E+'ozen-bar/'], seen, sure, w:4.4,
    skin:['paint', '#1d1c1c'], base:['#6a6966', .16, 'stone'],
    open:[ { t:'door', x:-.9, w:1.7, h:2.35, frame:'#8a8c8c', leaf:'glass', double:1 }, { t:'window', x:1.15, w:1.8, y:.7, h:1.7, frame:'#161515', grid:[2, 1] } ],
    sign:{ t:'panel', x:-.9, y:2.5, w:2.1, h:.46, board:'#c9cac6', ink:'#141414', text:'האוזן השלישית', font:'heebo' }, awning:{ t:'drop', x:0, w:4.3, y:3.05, d:2.4, c:'#e6dcc2' }, lamps:[ ['string', -2.1, 2.75, 2.1] ],
    wall:[ ['poster', -1.95, .9, .3, .42, '#e3b51e'], ['poster', -1.95, 1.4, .3, .42, '#d6452a'], ['poster', .1, .9, .26, .42, '#2f8f5a'] ], deck:{ w:4.3, d:3.4, c:'#77756f' },
    out:[ ...set(black, cB, 1.2, 1.7) ],
    in:{ floor:['wood', '#7a5a3c'], wall:'#c9c2b4', counter:'wood', light:'warm', what:['records'] } },

  // ---------------------------------------------------------------- Dizengoff and the square
  // June 2026: black band over the whole front with big golden letters, dark awning with a white bar, black steel, the name in white on the big pane, white wall below it, globe lamps and shelves of bread
  roladin:{ he:['רולדין'], en:['Roladin'], at:[-1011, 241], addr:'Dizengoff 49', src:[P+'427329/produits/roladin-la-machine-bien-huilee-du-sucre-a-dizengoff'], seen, sure, w:9.0,
    skin:['stone', '#cbbfa6', { s:.6 }], base:['#e9e6df', .46],
    open:[ { t:'door', x:-2.9, w:1.9, h:2.45, frame:'#141516', leaf:'glass', double:1 }, { t:'window', x:1.35, w:5.8, y:.46, h:2.1, frame:'#141516', grid:[2, 1] } ],
    sign:[ { t:'letters', x:0, y:3.0, w:8.8, h:.95, board:'#23262d', ink:'#ecd694', text:'ROLADIN', font:'bellefair' }, { t:'painted', glass:1, x:1.5, y:1.55, w:1.9, h:.62, board:null, ink:'#ffffff', text:['ROLADIN', 'Dizengoff'], font:'bellefair' } ],
    awning:{ t:'drop', x:0, w:8.8, y:2.95, d:1.3, c:'#38393c' },
    out:[ ...set(white, cB, -.6, 1.3), ...set(white, cB, 1.5, 1.3), ...set(white, cB, 3.5, 1.3) ],
    in:{ floor:['tile', '#c9c2b4'], wall:'#6b4a30', counter:'glass', light:'warm', what:['wooden shelves with bread behind the door', 'long glass counter with cakes', 'round paper lamps', 'bags of coffee and gift tins in the window'] } },
  // own picture of the shop, no year: grey frame of concrete, one big pane, metal letters on the lintel, the Hebrew name on the glass above, blue-grey steel door with bars, globe lamps and shelves of books
  bauhaus:{ he:['באוהאוס', 'מרכז באוהאוס תל אביב', 'מרכז באוהאוס'], en:['Bauhaus Center', 'Bauhaus Center Tel-Aviv', 'Bauhaus Center Tel Aviv'], at:[-1111, 420], addr:'Dizengoff 77', src:['https://bauhaus-center.com/about/'], seen, sure, w:7.4,
    skin:['concrete', '#8b8e95'], base:['#a3a8b0', .1],
    open:[ { t:'window', x:.95, w:4.9, y:.5, h:2.25, frame:'#9aa1ab', grid:[3, 1] }, { t:'door', x:-2.75, w:1.05, h:2.35, frame:'#7f8da3', lc:'#8fa0ba', leaf:'glass', grid:[2, 5] } ],
    sign:[ { t:'letters', x:.95, y:2.8, w:4.9, h:.42, board:'#8f939a', ink:'#3b434f', text:'Bauhaus Center Tel - Aviv', font:'fredoka' }, { t:'painted', x:.95, y:3.24, w:4.9, h:.42, board:'#f0dfb8', ink:'#24262a', text:'מרכז באוהאוס תל אביב', font:'fredoka' } ],
    in:{ floor:['tile', '#b9b2a4'], wall:'#f3f0e8', counter:'#f1efe9', light:'warm', what:['white shelves with books and design things', 'round white globe lamps', 'black stairs up to the gallery on the right', 'ceiling fan'] } },
  // June 2026 (and 2017): dark open front with a bar of bottles and bulbs, a dark green band under white balconies, brass lamps on the pillars, round marble tables, dark bentwood chairs, wide parasols in sand and orange
  cucu:{ he:['קפה קוקו'], en:['Cafe CUCU', 'Cafe Cucu', 'Café Cucu'], at:[-1125, 484], addr:'Dizengoff 83', src:[P+'427342/restaurants/tel-aviv-retour-en-demi-teinte-au-cafe-cucu', E+'cafe-cucu/'], seen, sure, w:9.0,
    skin:['plaster', '#d9d6cc'],
    open:[ { t:'window', x:-2.75, w:3.0, y:.06, h:2.6, frame:'#1c1d1e', fold:1 }, { t:'door', x:-.1, w:1.9, h:2.66, frame:'#1c1d1e', leaf:'none' }, { t:'window', x:2.75, w:3.2, y:.45, h:2.2, frame:'#1c1d1e', fold:1 } ],
    sign:{ t:'painted', x:0, y:2.85, w:8.8, h:.46, board:'#25564d', ink:'#e9e4d4', text:'cucu', font:'rubik' }, lamps:[ ['lantern', 1.0, 2.05], ['lantern', -4.36, 2.05], ['lantern', 4.42, 2.05] ],
    out:[ ...set(marble, cD, -3.2, 1.4, 1), ...set(marble, cD, -1.6, 2.7, 1), ...set(marble, cD, 2.2, 1.5, 1), ...set(marble, cD, 3.6, 2.8, 1), ['umbrella', -2.4, 2.4, 0, '#dccdb0'], ['umbrella', 2.9, 2.4, 0, '#dba35e'], ['planter', -4.3, 3.2, 0, '#e6e3db'] ],
    in:{ floor:['tile', '#3f4541'], wall:'#3a2c22', counter:'wood', light:'warm', what:['long bar with bottles up to the ceiling', 'many warm bulbs', 'brown leather stools', 'host desk of old wood'] } },
  // June 2026: green awning with the name in black, black steel front with a door in it, white words on the panes, bulbs on a line, folding chairs in the green of the awning, round black tables
  bakery:{ he:['בייקרי', 'בייקרי צינה'], en:['Bakery', 'Bakery TLV', 'Bakery Dizengoff Square'], at:[-1100, 545, 90], addr:'Dizengoff Square 6', src:[P+'427254/produits/tel-aviv-bakery-la-modeste-de-la-place-dizengoff'], seen, sure, w:6.4,
    skin:['plaster', '#ece8df'], base:['#22231f', .6],
    open:[ { t:'window', x:-1.95, w:2.0, y:.62, h:2.28, frame:'#1b1c1a', grid:[2, 3] }, { t:'door', x:-.4, w:1.1, h:2.9, frame:'#1b1c1a', leaf:'glass' }, { t:'window', x:1.55, w:2.8, y:.62, h:2.28, frame:'#1b1c1a', grid:[2, 3] } ],
    sign:[ { t:'painted', glass:1, x:.9, y:1.35, w:.95, h:.62, board:null, ink:'#ffffff', text:['BAKED', 'GOODS'], font:'karantina' }, { t:'painted', glass:1, x:-1.95, y:1.55, w:.95, h:.52, board:null, ink:'#ffffff', text:['Breads', '& Rolls'], font:'bellefair' }, { t:'painted', glass:1, x:2.3, y:1.75, w:.8, h:.24, board:null, ink:'#ffffff', text:'PIZZA', font:'karantina' } ],
    awning:{ t:'drop', x:0, w:6.3, y:3.3, d:1.0, c:'#93a883', text:'Bakery', ink:'#23251f', font:'bellefair' }, lamps:[ ['string', -3.1, 2.85, 3.1, .8] ],
    out:[ ...set(black, C('#a3b893'), -2.2, 1.4), ...set(black, C('#a3b893'), 1.2, 1.5), ...set(black, C('#a3b893'), 2.7, 1.6), ...set(black, C('#a3b893'), -1.2, 3.0), ...set(black, C('#a3b893'), 1.0, 3.0) ],
    in:{ floor:['concrete', '#8d8a84'], wall:'#b9a98c', counter:'wood', light:'warm', what:['shelves with loaves, challah and focaccia', 'black sign PIZZA at the back', 'cakes behind the pane'] } },
  // June 2026: orange awning with the name in black, black steel panes and a black door between white pillars, dark floor, white seats at the front, under round white balconies
  kayser:{ he:['מייזון קייזר'], en:['Maison Kayser'], at:[-1100, 628], addr:'Reines 1, Dizengoff Square', src:[P+'426676/produits/tel-aviv-maison-kayser-sur-dizengoff'], seen, sure, w:7.6,
    skin:['plaster', '#e7e3db'], base:['#3a3634', .12],
    open:[ { t:'door', x:-2.2, w:1.2, h:2.6, frame:'#1b1b1c', leaf:'glass' }, { t:'window', x:1.35, w:4.6, y:.4, h:2.3, frame:'#1b1b1c', grid:[4, 1] } ],
    sign:{ t:'none' }, awning:{ t:'drop', x:.5, w:6.4, y:3.1, d:2.2, c:'#e4581f', text:'MAISON KAYSER  PARIS', ink:'#17110e', font:'frank' },
    out:[ ['bench', .2, .5, 0, '#e8e6e0'], ['bench', 1.9, .5, 0, '#e8e6e0'], ...set(white, C('#e8e6e0'), 3.0, 1.5), ...set(white, C('#e8e6e0'), 1.0, 1.7) ],
    in:{ floor:['tile', '#4a4644'], wall:'#c9b596', counter:'wood', light:'warm', what:['croissants, cheesecake, quiches and macarons behind glass'] } },
  // 2021 (the old Esther cinema): white house with a round corner on round pillars, black letters of the thirties over the entrance, cream stone, glass doors in brass, old film posters in show cases
  hotelcinema:{ he:['מלון סינמה', 'סינמה', 'מלון סינמה תל אביב'], en:['Cinema Hotel', 'Hotel Cinema', 'Cinema Hotel Tel Aviv'], at:[-1165, 590, 90], addr:'Zamenhof 1', src:[P+'287159/voyages/tel-aviv-les-nuits-de-lhotel-cinema'], seen, sure, w:11,
    skin:['stone', '#e9d9b4', { s:.6 }], base:['#3c4038', .14],
    open:[ { t:'window', x:-2.2, w:1.5, y:.1, h:2.6, frame:'#1f1d1a', grid:[1, 1] }, { t:'door', x:-.1, w:2.3, h:2.75, frame:'#8a6a34', leaf:'glass', double:1 }, { t:'window', x:-4.6, w:1.5, y:.1, h:2.6, frame:'#1f1d1a', grid:[1, 1] } ],
    sign:{ t:'letters', x:0, y:2.95, w:10.8, h:.62, board:'#f4f1ea', ink:'#17171a', text:'HOTEL CINEMA', font:'bellefair' }, wall:[ ['poster', 2.6, 1.15, 1.6, .5, '#7f8f86'], ['poster', 4.4, 1.15, .9, .5, '#8c7a5c'] ],
    in:{ floor:['terrazzo', '#cdbf9e'], wall:'#efe4c8', counter:'wood', light:'warm', what:['old film projectors and cameras', 'film posters and photographs', 'popcorn at the desk'] } },
  // the branch at Dizengoff 107 itself was not found; this is the look of the chain as built at Dizengoff 245 (2021): cream front, white steel panes with half circles, golden light round the entrance, golden name on a glowing pill, white bentwood chairs, marble tables, white boxes with big leaves
  golda:{ he:['גולדה', 'גולדה | דיזינגוף'], en:['Golda', 'Golda Dizengoff'], at:[-1180, 808], addr:'Dizengoff 107', src:[P+'287193/produits/tel-aviv-une-glace-chez-gloria'], seen, sure:'text', w:7.0,
    skin:['paint', '#f0eadb'],
    open:[ { t:'window', x:-2.3, w:1.9, y:.35, h:2.3, frame:'#f6f3ea', grid:[2, 2] }, { t:'door', x:-.45, w:1.5, h:2.6, frame:'#d2a35c', leaf:'none' }, { t:'window', x:1.95, w:2.7, y:.35, h:2.3, frame:'#f6f3ea', grid:[3, 2] } ],
    sign:{ t:'halo', x:-.45, y:2.85, w:2.0, h:.5, board:'#f3cfa4', ink:'#b98737', text:'GOLDA', font:'bellefair' },
    out:[ ...set(marble, C('#f1f0ec'), -2.2, 1.5, 1), ...set(marble, C('#f1f0ec'), 1.6, 1.5, 1), ...set(marble, C('#f1f0ec'), 2.9, 1.6), ['planter', -2.6, 3.0, 0, '#f1f0ec'], ['planter', 0, 3.0, 0, '#f1f0ec'], ['planter', 2.6, 3.0, 0, '#f1f0ec'] ],
    in:{ floor:['terrazzo', '#e2dccf'], wall:'#f3ecdd', counter:'marble', light:'warm', what:['pistachio, limoncello, praline with pretzel, malabi, lotus cheesecake'] } },
  // December 2026: ground floor of the new hotel: glass from floor to ceiling behind wooden blinds, a row of small globe lamps on a wooden bar, dark stone above, black parasols, white cloths, steel chairs with wooden slats
  diz99:{ he:['אינוצ\'י', 'דיזנגוף 99', 'מלון דיזנגוף 99'], en:['Inochi', 'Dizengoff 99', 'Dizengoff 99 Hotel'], at:[-1175, 700, 45], addr:'Dizengoff 99', src:[P+'444963/restaurants/tel-aviv-dizengoff-99-breakfast-chez-haim', P+'444979/voyages/tel-aviv-dizengoff-99-le-nouvel-hotel-dans-le-vent'], seen, sure, w:12,
    skin:['marble', '#4a4540'],
    open:[ { t:'window', x:-3.3, w:4.9, y:.12, h:2.75, frame:'#8f9296', grid:[3, 1], film:['#c39a5c', .72, 1] }, { t:'door', x:.35, w:1.5, h:2.85, frame:'#8f9296', leaf:'glass' }, { t:'window', x:3.7, w:4.3, y:.12, h:2.75, frame:'#8f9296', grid:[3, 1], film:['#c39a5c', .72, 1] } ],
    sign:{ t:'letters', x:0, y:3.0, w:5.2, h:.42, board:null, ink:'#f1eee6', text:'DIZENGOFF 99 דיזנגוף', font:'heebo' }, lamps:[ ['globe', -5.2, 1.15], ['globe', -4.2, 1.15], ['globe', -3.2, 1.15], ['globe', -2.2, 1.15], ['globe', -1.2, 1.15], ['globe', 2.0, 1.15], ['globe', 3.2, 1.15], ['globe', 4.4, 1.15] ],
    out:[ ...set(linen, cW, -4.3, 1.8, 1), ...set(linen, cW, -2.2, 1.8, 1), ...set(linen, cW, 2.6, 1.8, 1), ...set(linen, cW, 4.6, 1.8, 1), ...set(linen, cW, -3.2, 3.6, 1), ...set(linen, cW, 3.6, 3.6, 1), ['umbrella', -3.2, 2.7, 0, '#3b3b3d'], ['umbrella', 3.6, 2.7, 0, '#3b3b3d'] ],
    in:{ floor:['terrazzo', '#cfcabf'], wall:'#4a4038', counter:'steel', light:'warm', what:['long bar with bottles on glass shelves', 'wooden high table behind the pane with a row of globe lamps', 'steel stools', 'glass cupboard with bottles'] } },
  // June 2026: wide green band, dark green square with the name in white, "nature reserve in the heart of the city" below it, black sliding doors between panes with a list in turquoise
  tevacastel:{ he:['טבע קסטל'], en:['Teva Castel'], at:[-1149, 754, 45], addr:'Dizengoff 101', src:[P+'426844/produits/tel-aviv-teva-castel-lepicerie-modele'], seen, sure, w:6.6,
    skin:['metal', '#2a2b2b'],
    open:[ { t:'window', x:-2.2, w:2.0, y:.1, h:2.5, frame:'#1a1b1b' }, { t:'door', x:0, w:2.2, h:2.6, frame:'#1a1b1b', leaf:'none' }, { t:'window', x:2.2, w:2.0, y:.1, h:2.5, frame:'#1a1b1b' } ],
    sign:[ { t:'box', x:-1.95, y:2.75, w:2.7, h:1.1, board:'#5c8224', ink:'#5c8224', text:' ' }, { t:'box', x:1.95, y:2.75, w:2.7, h:1.1, board:'#5c8224', ink:'#5c8224', text:' ' }, { t:'box', x:0, y:2.98, w:1.2, h:.87, board:'#1c4531', ink:'#ffffff', text:['טבע', 'קסטל'], font:'secular' }, { t:'box', x:0, y:2.75, w:1.2, h:.23, board:'#5c8224', ink:'#ffffff', text:'שמורת טבע בלב העיר', font:'heebo' }, { t:'painted', glass:1, x:-2.2, y:1.05, w:1.7, h:1.1, board:null, ink:'#2fb7a0', text:['פירות וירקות אורגניים', 'גבינות ולחמים', 'תוספי תזונה', 'קוסמטיקה טבעית'], font:'heebo' } ],
    in:{ floor:['wood', '#9a7a55'], wall:'#c9b38c', counter:'wood', light:'white', what:['crates of fruit and vegetables on a black stand', 'shelves of jars and bottles', 'long light tubes', 'green baskets'] } },
  // April 2023 (the green light box of 2017 is gone): white band of rough concrete round the corner with big dark letters, pillar of small white tiles, black steel openings with top lights, long lamps under the slab, wooden tables, black chairs
  yashka:{ he:['יאשקה'], en:['Yashka', 'Yashka Shawarma'], at:[-1174, 777], addr:'Dizengoff 105', src:[P+'343252/restaurants/tel-aviv-yashka-shawarma-et-bruits-de-la-rue', E+'yashka-shawarma/'], seen, sure, w:8.6,
    skin:['tile', '#ebeae5', { s:.1 }],
    open:[ { t:'window', x:-2.55, w:3.0, y:.06, h:2.55, frame:'#17181a', grid:[4, 3] }, { t:'door', x:.95, w:1.7, h:2.62, frame:'#17181a', leaf:'none' }, { t:'hatch', x:2.95, w:2.1, y:.98, h:1.63, frame:'#17181a', bar:['steel', .4] } ],
    sign:[ { t:'letters', x:-.95, y:2.85, w:6.5, h:1.0, board:'#e8e6e0', ink:'#20242a', text:'YASHKA', font:'heebo' }, { t:'letters', x:3.25, y:2.85, w:1.9, h:1.0, board:'#e8e6e0', ink:'#20242a', text:['', 'Shawarma', '& Grill', ''], font:'frank' } ],
    side:{ w:4.6, open:[ { t:'window', x:0, w:3.8, y:.06, h:2.55, frame:'#17181a', grid:[5, 3] } ], sign:{ t:'letters', x:0, y:2.85, w:4.5, h:1.0, board:'#e8e6e0', ink:'#20242a', text:['', 'Shawarma & Grill', ''], font:'frank' } },
    lamps:[ ['tube', -2.55, 2.74, 2.6], ['tube', 1.9, 2.74, 2.8], ['spot', -.42, 2.1] ],
    out:[ ...set(oak, cB, -3.0, 1.5, 1), ...set(oak, cB, -1.0, 1.6, 1), ...set(oak, cB, 1.9, 1.9), ...set(oak, cB, 3.6, 1.9), ...set(oak, cB, -2.0, 3.2, 1), ...set(oak, cB, 2.8, 3.4, 1) ],
    in:{ floor:['tile', '#5a5854'], wall:'#ddd9cf', counter:'steel', light:'white', what:['shawarma spit', 'grill'] } },
  // pictures 2021 and 2024: awning in broad stripes of white and yellow-orange with a wavy edge, cream parasols, round wooden tables, light green wooden chairs, boxes with plants, brick and a wooden bar inside
  lashuk:{ he:['לה שוק'], en:['La Shuk'], at:[-1107, 513], addr:'Dizengoff 92', src:[P+'371403/restaurants/tel-aviv-la-belle-decontraction-de-la-shuk', P+'287067/restaurants/tel-aviv-en-terrasse-a-la-shuk'], seen, sure, w:9.0,
    skin:['brick', '#a0674a'],
    open:[ { t:'window', x:-2.6, w:3.2, y:.5, h:2.1, frame:'#2a211a', fold:1 }, { t:'door', x:.1, w:1.6, h:2.6, frame:'#2a211a', leaf:'none' }, { t:'window', x:2.8, w:3.0, y:.5, h:2.1, frame:'#2a211a', fold:1 } ],
    sign:{ t:'painted', x:0, y:2.72, w:3.4, h:.5, board:'#f3e6c8', ink:'#2a211a', logo:'lashuk', text:'LA SHUK' }, awning:{ t:'drop', x:0, w:8.8, y:3.3, d:2.4, c:'#eda52b', stripes:1 },
    out:[ ...set(T('#a9743f'), C('#b5c59a'), -3.2, 1.6, 1), ...set(T('#a9743f'), C('#b5c59a'), -1.3, 1.7), ...set(T('#a9743f'), C('#b5c59a'), 2.0, 1.6), ...set(T('#a9743f'), C('#b5c59a'), 3.6, 1.7, 1), ...set(T('#a9743f'), C('#b5c59a'), -2.2, 3.4, 1), ...set(T('#a9743f'), C('#b5c59a'), 2.6, 3.4, 1), ['umbrella', -2.2, 3.3, 0, '#efe5cf'], ['umbrella', 2.6, 3.3, 0, '#efe5cf'], ['planter', 4.2, 2.6, 0, '#7a5a3c'] ],
    in:{ floor:['tile', '#8a7a66'], wall:'#9a6248', counter:'wood', light:'warm', what:['brick wall', 'wooden bar with bottles', 'yellow lamps'] } },

  // April 2024: glass pavilion on the pavement in front of the shop: pale grey frames over a low wall, a yellow band all round with dark letters, everything warm and lit inside. The name itself is not on the picture, it stands here in plain letters
  shake:{ he:['שייק שאק'], en:['Shake Shack'], at:[-1106, 377], addr:'Dizengoff 69', src:[P+'371422/restaurants/tel-aviv-shake-shack-comme-a-brooklynrooklyn'], seen, sure, w:9.0,
    skin:['paint', '#d9dbd8'], base:['#cdd0cd', .72],
    open:[ { t:'window', x:-2.75, w:3.3, y:.72, h:1.8, frame:'#dcdedb', grid:[3, 1] }, { t:'door', x:-.2, w:1.5, h:2.45, frame:'#dcdedb', leaf:'glass', double:1 }, { t:'window', x:2.6, w:3.6, y:.72, h:1.8, frame:'#dcdedb', grid:[3, 1] } ],
    sign:[ { t:'panel', x:0, y:2.6, w:8.9, h:.36, board:'#e5bd45', ink:'#41331a', text:'FLOATS CONES SODA BEER WINE BURGERS', font:'assistant' }, { t:'letters', x:0, y:3.05, w:3.4, h:.5, board:null, ink:'#2a2c2a', text:'SHAKE SHACK', font:'rubik' } ],
    side:{ w:6.4, open:[ { t:'window', x:-1.6, w:3.0, y:.72, h:1.8, frame:'#dcdedb', grid:[3, 1] }, { t:'window', x:1.6, w:3.0, y:.72, h:1.8, frame:'#dcdedb', grid:[3, 1] } ], sign:{ t:'panel', x:0, y:2.6, w:6.3, h:.36, board:'#e5bd45', ink:'#41331a', text:'BEER WINE BURGERS', font:'assistant' } },
    in:{ floor:['wood', '#8a6a48'], wall:'#c9a873', counter:'wood', light:'warm', what:['long wooden tables', 'rows of round lamps under a wooden ceiling'] } },
  // June 2022: two long white light boxes over a hanging slab with round lamps, black letters of an old print, a bottle that pours; below dark wood, wine up to the ceiling, crates in the window, a small wooden sign over the open door
  aperitif:{ he:['אפריטיף', 'אפריטיף בוטיק יינות'], en:['Aperitif Wine Shop', 'Aperitif'], at:[-1163, 674], addr:'Dizengoff 93', src:[P+'317829/produits/tel-aviv-shopping-vins-chez-aperitif'], seen, sure, w:6.9,
    skin:['wood', '#3c2c20', { s:.16 }], base:['#3a2a1e', .2],
    open:[ { t:'window', x:-1.65, w:2.3, y:.2, h:2.2, frame:'#33251a', grid:[2, 1] }, { t:'door', x:.35, w:1.4, h:2.4, frame:'#33251a', leaf:'none' }, { t:'window', x:2.2, w:1.9, y:.2, h:2.2, frame:'#33251a' } ],
    sign:[ { t:'box', x:-1.72, y:2.95, w:3.4, h:.95, board:'#f4f4f1', ink:'#1d1f22', text:'APERITIF WINE SHOP', font:'bellefair' }, { t:'box', x:1.72, y:2.95, w:3.4, h:.95, board:'#f4f4f1', ink:'#2b3340', text:['אפריטיף בוטיק יינות', 'דיזנגוף 93'], font:'frank' }, { t:'painted', x:.35, y:2.5, w:1.3, h:.32, board:'#8c653d', ink:'#1d1612', text:'APERITIF', font:'bellefair' } ],
    lamps:[ ['spot', -2.3, 2.82], ['spot', -1.0, 2.82], ['spot', 1.7, 2.82], ['spot', 2.8, 2.82] ], out:[ ['crate', 2.6, .4, 0, '#2b3f7a'] ],
    in:{ floor:['wood', '#8f683f'], wall:'#5a3d28', counter:'wood', light:'warm', what:['wine bottles on shelves up to the ceiling', 'crates and boxes of wine in the window'] } },
  // June 2021: black awning with the name in big white letters, once more in copper on a black board over the door, black steel, white pillar, bistro chairs woven in black and white
  pinoli:{ he:['פינולי'], en:['Pinoli Gelato', 'Pinoli'], at:[-1091, 545], addr:'Dizengoff Square 6', src:[P+'287089/produits/tel-aviv-une-glace-chez-pinoli'], seen, sure, w:5.4,
    skin:['plaster', '#eae8e3'],
    open:[ { t:'door', x:-.85, w:1.2, h:2.4, frame:'#17181a', leaf:'none' }, { t:'window', x:1.2, w:2.8, y:.3, h:2.1, frame:'#17181a', grid:[2, 1] } ],
    sign:{ t:'panel', x:.45, y:2.5, w:3.6, h:.5, board:'#1c1c1e', ink:'#b07a50', text:'PINOLI', font:'bellefair' }, awning:{ t:'drop', x:0, w:5.3, y:3.4, d:1.6, c:'#232326', text:'PINOLI', ink:'#ffffff', font:'bellefair' }, lamps:[ ['spot', -1.8, 2.2] ],
    out:[ ...set(black, C('#3a3b3e'), .9, 1.5), ...set(black, C('#3a3b3e'), 2.1, 1.6), ...set(black, C('#3a3b3e'), .4, 3.0, 1) ],
    in:{ floor:['terrazzo', '#d8d2c6'], wall:'#3f6f70', counter:'marble', light:'warm', what:['teal wall over pale tiles', 'gelato'] } },
  // June and August 2026: white rough wall, small dark red plate with a frame of white dots and the name in white, a leaf below it, frames and sliding door of light oak, bread on racks and tables right behind it, round white tables outside
  lehamim:{ he:['מאפיית לחמים', 'לחמים'], en:['Lehamim', 'Lehamim Bakery'], at:[-1154, 1018], addr:'Dizengoff 134', src:[P+'426532/produits/tel-aviv-beurek-et-rugelach-chez-lehamim', P+'433496/produits/tel-aviv-une-valeur-sure-nommee-lehamim'], seen, sure, w:6.6,
    skin:['plaster', '#eff0ee'],
    open:[ { t:'window', x:-2.0, w:1.8, y:.55, h:1.8, frame:'#a06a3c', film:['#dbe6ec', 0, 1] }, { t:'door', x:0, w:1.6, h:2.4, frame:'#a06a3c', leaf:'none' }, { t:'window', x:2.0, w:1.8, y:.75, h:1.6, frame:'#a06a3c' } ],
    sign:{ t:'panel', x:.1, y:2.72, w:1.9, h:.5, board:'#9c1c30', ink:'#ffffff', text:'מאפיית לחמים', font:'assistant' },
    out:[ ...set(white, cB, -2.1, 1.4), ...set(white, cB, 2.1, 1.4) ],
    in:{ floor:['terrazzo', '#d6cfc0'], wall:'#f2efe8', counter:'wood', light:'white', what:['racks on wheels with trays of bread', 'wooden tables with pastries', 'flour sieves on the wall', 'thin line of light in the ceiling'] } },
  // August 2026: hotel in a white house of the thirties, black letters on the wall over a recessed door between pale tiles, dark double door with brass, round bushes in pots, low wall of blue tiles
  backstage:{ he:['בקסטייג', 'מלון בקסטייג\''], en:['The Backstage', 'Backstage Hotel', 'The Backstage Hotel'], at:[-1075, 470, 120], addr:'Beilinson 6', src:[P+'433333/voyages/tel-aviv-the-backstage-le-boutique-hotel-qui-joue-les-vedettes-discretes'], seen, sure, w:8.0,
    skin:['plaster', '#eee5d5'],
    open:[ { t:'door', x:0, w:2.0, h:2.5, frame:'#2b241b', leaf:'glass', double:1, grid:[3, 1] } ], wall:[ ['tiles', -1.35, .02, .6, 2.6, '#dddbd3'], ['tiles', 1.35, .02, .6, 2.6, '#dddbd3'] ],
    sign:{ t:'letters', x:0, y:2.95, w:2.8, h:.68, board:null, ink:'#1a1a1c', text:['THE BACKSTAGE', 'by Atlas Hotels'], font:'rubik' }, lamps:[ ['globe', -1.35, 2.7], ['globe', 1.35, 2.7] ],
    out:[ ['tree', -1.8, .7, 0, '#5a5c5a'], ['tree', 1.8, .7, 0, '#5a5c5a'], ['planter', -3.1, .7, 0, '#2c4f86'] ],
    in:{ floor:['tile', '#8d8a84'], wall:'#e9e0cf', counter:'wood', light:'warm', what:[] } },

  // Pictures of about 2017 (the place is open in 2026, now with pizza and pasta): a floor above the pavement, folding windows of dark wood in white frames, below them RAMA in big turquoise letters set with bulbs, dark green glazed tiles at the foot,
  // turquoise room behind, coloured bulbs, everybody sits on the pavement at low wooden tables; white wooden steps at the right
  rama:{ he:['ראמה', 'ראמה פיצה & פסטה'], en:['Rama'], at:[-1073, 13], addr:'King George 38', src:[E+'rama/'], seen, sure, w:7.0,
    skin:['paint', '#e6e6e0'], base:['#2f4030', 1.0, 'tile'],
    open:[ { t:'window', x:-2.55, w:1.5, y:1.95, h:1.25, frame:'#33211a', grid:[2, 1], fold:1 }, { t:'hatch', x:-.95, w:1.6, y:1.95, h:1.25, frame:'#33211a' }, { t:'window', x:.65, w:1.5, y:1.95, h:1.25, frame:'#33211a', grid:[2, 1], fold:1 }, { t:'door', x:2.65, w:1.1, h:2.3, frame:'#e9e9e4', leaf:'none' } ],
    sign:{ t:'letters', x:-.85, y:1.1, w:3.4, h:.72, board:'#cfd8d3', ink:'#1f8f8a', text:'RAMA', font:'rubik' }, lamps:[ ['string', -3.3, 3.15, 3.3] ],
    out:[ ['table', -2.4, 1.2, 0, '#c08a4e'], ['stool', -3.0, 1.1, 0, '#c08a4e'], ['stool', -1.8, 1.3, 0, '#c08a4e'], ['bench', -.8, .4, 0, '#7a5232'], ['table', .6, 1.4, 0, '#c08a4e'], ['stool', 1.2, 1.5, 0, '#c08a4e'] ],
    in:{ floor:['wood', '#5a4030'], wall:'#1f7d78', counter:'wood', light:'warm', what:['turquoise walls', 'record player at the window'] } },
  // About 2017: navy, nearly black wood with panels and mouldings, name and frying pan in plum with a cream edge, orange line below it, thin black glass front, a goose-neck lamp on the panel, counter of tiles in all colours right behind the glass
  ohmama:{ he:['הו מאמא'], en:['Oh Mama'], at:[-1178, -88], addr:'King George 26 (HaHashmonaim 2)', src:[E+'oh-mama-king-george/'], seen, sure, w:7.0,
    skin:['paint', '#1a1f31'], base:['#12151f', .16], trim:[ [-3.5, 2.5, 3.5, 2.58, .07, 'paint', '#11141f'], [-3.5, 3.28, 3.5, 3.38, .1, 'paint', '#232a40'], [.98, .2, 1.72, 2.2, .04, 'paint', '#11141f'], [1.08, .3, 1.62, 1.05, .06, 'paint', '#1f253a'], [1.08, 1.15, 1.62, 2.1, .06, 'paint', '#1f253a'] ],
    open:[ { t:'window', x:-2.45, w:1.8, y:.16, h:2.25, frame:'#0f1118', grid:[2, 1] }, { t:'door', x:-.95, w:1.1, h:2.4, frame:'#0f1118', leaf:'none' }, { t:'window', x:.3, w:1.1, y:.16, h:2.25, frame:'#0f1118' }, { t:'window', x:2.6, w:1.7, y:.16, h:2.25, frame:'#0f1118', grid:[3, 2] } ],
    sign:[ { t:'halo', x:.1, y:2.78, w:2.3, h:.48, board:null, ink:'#efdcb8', text:'OH MAMA', font:'suez' }, { t:'letters', x:.3, y:2.58, w:1.5, h:.17, board:null, ink:'#e8622f', text:'יש אוכל בבית', font:'heebo' } ], lamps:[ ['goose', 1.35, 2.15, '#e9e2d2'] ],
    in:{ floor:['concrete', '#b9ad98'], wall:'#e9dcc0', counter:'tile', light:'warm', what:['counter of tiles in red, yellow, green and blue', 'enamel lamps over the counter', 'wooden chairs'] } },
  // About 2017: the white corner house of Sheinkin: door in the cut corner under a round balcony, small white board with the name by brush, red awnings with a white wedge over every window, black iron fence along the side
  agvania:{ he:['פיצה עגבנייה', 'פיצה עגבניה', 'עגבניה'], en:['Pizza Agvania', 'Agvania'], at:[-1185, -395, 60], addr:'Sheinkin 21', src:[E+'agvania-pizza-shenkin/'], seen, sure, w:6.4,
    skin:['plaster', '#eef0f2'], trim:[ [-1.02, 0, -.64, 2.6, .06, 'stone', '#cfd2d4'], [.64, 0, 1.02, 2.6, .06, 'stone', '#cfd2d4'] ],
    open:[ { t:'window', x:-2.2, w:1.05, y:.85, h:1.4, frame:'#f6f6f4', grid:[2, 2] }, { t:'door', x:0, w:1.2, h:2.5, frame:'#e6e7e8', leaf:'none' }, { t:'window', x:2.2, w:1.05, y:.85, h:1.4, frame:'#f6f6f4', grid:[2, 2] } ],
    sign:{ t:'panel', x:0, y:2.66, w:1.7, h:.46, board:'#fbfbfa', ink:'#1b1b1b', text:'עגבניה', font:'gveret' },
    awning:[ { t:'drop', x:-2.2, w:1.5, y:2.78, d:.8, c:'#cf1f35', stripes:1 }, { t:'drop', x:2.2, w:1.5, y:2.78, d:.8, c:'#cf1f35', stripes:1 } ],
    side:{ w:5.0, open:[ { t:'window', x:-1.4, w:1.05, y:.85, h:1.4, frame:'#f6f6f4', grid:[2, 2] }, { t:'window', x:1.4, w:1.05, y:.85, h:1.4, frame:'#f6f6f4', grid:[2, 2] } ], awning:[ { t:'drop', x:-1.4, w:1.5, y:2.78, d:.8, c:'#cf1f35', stripes:1 }, { t:'drop', x:1.4, w:1.5, y:2.78, d:.8, c:'#cf1f35', stripes:1 } ], rail:{ w:4.8, d:1.0, h:.8, t:'bars', c:'#1a1a1c' } },
    in:{ wall:'#f0ede6', counter:'metal', light:'white', what:['pizza'] } },
  // About 2017: open corner under a concrete slab on square white pillars, blue canvas with the name in white handwriting, the name in black stencil three times on the pillar, dark room with a lit cold counter, tables and chairs of black and aluminium between the pillars
  akram:{ he:['חומוס אכרם', 'אכרם חומוס'], en:['Akram Hummus'], at:[-834, -487], addr:'Sheinkin 59', src:[E+'acram-hummus/'], seen, sure, w:6.0,
    skin:['concrete', '#9c9588'], trim:[ [-3.0, 0, -2.5, 2.75, .3, 'paint', '#e4e1da'], [2.5, 0, 3.0, 2.75, .3, 'paint', '#e4e1da'] ],
    open:[ { t:'door', x:-.9, w:3.1, h:2.6, frame:'#5b5850', leaf:'none' }, { t:'hatch', x:1.6, w:1.7, y:1.0, h:1.6, frame:'#5b5850', bar:['metal', .35, '#b9bcbd'] } ],
    sign:[ { t:'painted', x:-2.75, y:1.2, w:.42, h:.6, board:null, ink:'#1b1b1d', text:['אכרם', 'אכרם', 'אכרם'], font:'karantina' }, { t:'painted', x:.2, y:2.62, w:4.2, h:.36, board:'#1f6fc0', ink:'#ffffff', text:'אכרם חומוס', font:'gveret' } ], awning:{ t:'drop', x:0, w:5.6, y:3.25, d:.7, c:'#1f6fc0' },
    out:[ ...set(T('#2a2a2c'), C('#2a2b2d'), -1.5, 1.2), ...set(T('#2a2a2c'), C('#2a2b2d'), .8, 1.4), ...set(T('#2a2a2c'), C('#2a2b2d'), -.4, 2.7) ],
    in:{ floor:['tile', '#8c877c'], wall:'#4a4742', counter:'metal', light:'white', what:['lit cold counter'] } },

  // ---------------------------------------------------------------- Frishman
  // About 2017, in the evening: open arcade on pale square pillars, long brick-red canvas with Gusto in white script, a terrace behind boxes of bushes on a fence of frosted glass in dark steel, old street lanterns between the tables, bright open kitchen with white tiles
  gusto:{ he:['גוסטו'], en:['Gusto'], at:[-606, 727], addr:'Frishman 90', src:[E+'gusto/'], seen, sure, w:9.4,
    skin:['plaster', '#d9d6c8'], trim:[ [-4.7, 0, -4.2, 3.2, .3, 'plaster', '#cfd6c9'], [-.35, 0, .1, 3.2, .3, 'plaster', '#cfd6c9'], [4.2, 0, 4.7, 3.2, .3, 'plaster', '#cfd6c9'] ],
    open:[ { t:'hatch', x:-2.3, w:3.4, y:1.0, h:1.7, frame:'#4a463f', bar:['stone', .3, '#c9c4b8'] }, { t:'door', x:.85, w:1.2, h:2.6, frame:'#3b3833', leaf:'none' }, { t:'window', x:2.8, w:2.3, y:.5, h:2.1, frame:'#3b3833', grid:[2, 1] } ],
    sign:{ t:'painted', x:.6, y:2.82, w:1.7, h:.42, board:null, ink:'#7e2f1f', text:'Gusto', font:'solitreo' }, awning:{ t:'drop', x:0, w:9.4, y:3.45, d:1.9, c:'#8b3322', text:'Gusto', ink:'#ffffff', font:'solitreo' },
    lamps:[ ['lantern', -3.9, 1.95], ['lantern', -.12, 1.95], ['lantern', 4.0, 1.95] ], rail:{ w:9.2, d:3.4, h:.9, t:'planter', c:'#59625f', gap:[.1, 1.7] },
    out:[ ...set(oak, cW, -3.2, 1.2, 1), ...set(oak, cW, -1.3, 1.3, 1), ...set(oak, cW, 3.1, 1.2, 1), ...set(oak, cW, -2.4, 2.6), ...set(oak, cW, 2.7, 2.6) ],
    in:{ floor:['tile', '#a49c8d'], wall:'#efece2', counter:'stone', light:'warm', what:['open kitchen with white tiles'] } },
  // August 2026: one shop for both now, grey plaster, long white light box with black letters, dark awning with the same in white, black steel panes that fold, counter of corrugated metal, the name once more in small black letters on the wall
  frishman:{ he:['סביח פרישמן', 'סביח פלאפל פרישמן', 'פלאפל פרישמן'], en:['Sabich Frishman', 'Falafel Frishman'], at:[-1178, 773], addr:'Frishman 42', src:[P+'433719/restaurants/tel-aviv-le-sabich-selon-frishman'], seen, sure, w:6.4,
    skin:['plaster', '#9da0a3'],
    open:[ { t:'window', x:-2.2, w:1.0, y:.10, h:2.3, frame:'#1c1d1e', grid:[1, 3] }, { t:'door', x:-1.0, w:1.3, h:2.42, frame:'#1c1d1e', leaf:'none' }, { t:'window', x:.4, w:1.4, y:.10, h:2.3, frame:'#1c1d1e', grid:[2, 3] } ],
    sign:[ { t:'box', x:-.3, y:3.05, w:2.9, h:.78, board:'#f5f5f3', ink:'#141414', text:'פרישמן', font:'heebo' }, { t:'box', x:-2.4, y:3.05, w:1.3, h:.78, board:'#f5f5f3', ink:'#141414', text:thin('פלאפל'), font:'heebo' }, { t:'box', x:1.75, y:3.05, w:1.2, h:.78, board:'#f5f5f3', ink:'#141414', text:thin('סביח'), font:'heebo' }, { t:'painted', x:2.15, y:1.45, w:1.35, h:.5, board:null, ink:'#141414', text:['SABICH', 'FRISHMAN', 'FALAFEL'], font:'heebo' } ],
    awning:{ t:'drop', x:-.35, w:5.6, y:2.95, d:1.6, c:'#3b3a39', text:'סביח    פרישמן    פלאפל', ink:'#ffffff' }, lamps:[ ['spot', 1.8, 2.35], ['spot', 2.5, 2.35] ],
    out:[ ...high(-2.4, 1.6, '#2b2a29', '#22201e') ],
    in:{ floor:['tile', '#4a4845'], wall:'#2e2d2c', counter:'steel', light:'white', what:['counter of white corrugated metal', 'yellow and red notes on the pane'] } },
  // August 2026: big pane over a wall of upright wooden boards, thin red frame, oval cream sign with the name in handwriting hanging at the side, white tables with dots, black chairs, boxes of light wood with green
  zomer:{ he:['זומר בייקרי', 'מאפיית זומר בייקרי', 'זומר'], en:['Zomer Bakery'], at:[-1190, 776, 90], addr:'Frishman 39', src:[P+'433000/rendez-vous/tel-aviv-zomer-bakery-le-bon-reveil-de-frishman'], seen, sure, w:5.6,
    skin:['wood', '#97774f', { s:.14 }],
    open:[ { t:'window', x:-.95, w:3.3, y:.95, h:1.85, frame:'#b0453f' }, { t:'door', x:1.75, w:1.1, h:2.8, frame:'#b0453f', leaf:'glass' } ],
    sign:{ t:'painted', x:0, y:2.95, w:5.5, h:.42, board:'#e6e6e3', ink:'#e6e6e3', text:' ' }, blade:{ x:-2.6, y:2.15, w:.92, h:.5, board:'#ecd6a4', text:'זומר', font:'solitreo', ink:'#2a1f18' },
    out:[ ...set(marble, cB, -1.7, 1.3), ...set(marble, cB, .2, 1.3), ...set(marble, cB, -.8, 2.8), ['planter', -2.6, 2.3, 0, '#c79a5c'], ['planter', 1.6, 2.9, 0, '#c79a5c'] ],
    in:{ floor:['tile', '#b9b0a0'], wall:'#d9c9a8', counter:'wood', light:'warm', what:['pizza and rolls behind the pane', 'paper bags'] } },
  // 2017 and 2020: white corner with the name in thin black letters (Latin left, Hebrew with a green leaf right), tall panes with thin white bars over dark panels, terrace behind a fence of light wood with grasses, grey parasols
  anastasia:{ he:['אנסטסיה', 'המעדניה של אנסטסיה'], en:['Anastasia', 'Cafe Anastasia'], at:[-1060, 751], addr:'Frishman 54', src:[P+'249338/restaurants/tel-aviv-vegan-comme-anastasia', E+'anastasia/'], seen, sure, w:9.6,
    skin:['plaster', '#f1efe9'], base:['#3b4046', .84],
    open:[ { t:'window', x:-1.5, w:6.2, y:.85, h:2.15, frame:'#e9e8e4', grid:[6, 2] }, { t:'door', x:3.1, w:1.6, h:2.95, frame:'#e9e8e4', leaf:'glass', double:1 } ],
    sign:[ { t:'letters', x:-2.9, y:3.15, w:2.1, h:.42, board:null, ink:'#1b1b1b', text:'anastasia', font:'gveret' }, { t:'letters', x:2.9, y:3.1, w:2.0, h:.55, board:null, ink:'#1b1b1b', text:'אנסטסיה', font:'gveret' } ],
    deck:{ w:9.4, d:4.2, c:'#8d6a45' }, rail:{ w:9.4, d:4.2, h:.85, t:'planter', c:'#b98a52', gap:[2.2, 4.0] },
    out:[ ...set(white, cB, -3.6, 1.6, 1), ...set(white, cB, -1.2, 1.7, 1), ...set(white, cB, 1.2, 1.6, 1), ...set(white, cB, -2.4, 3.2), ...set(white, cB, .2, 3.2), ['umbrella', -2.4, 2.4, 0, '#8f8a80'], ['umbrella', 1.0, 2.5, 0, '#8f8a80'], ['heater', 2.6, 3.3, 0] ],
    in:{ floor:['wood', '#a27c52'], wall:'#efece4', counter:'wood', light:'warm', what:[] } },

  // ---------------------------------------------------------------- Bograshov, Masaryk, Sheinkin
  // June 2026: green striped awning with a wavy edge, black front with golden letters, black steel panes open to the street, round marble tables on iron feet, wooden folding chairs
  moulin:{ he:['לה מולן', 'לה מולאן'], en:['Le Moulin', 'Le Moulin Boulangerie'], at:[-1175, 30, 120], addr:'Bograshov 72', src:[P+'426899/rendez-vous/tel-aviv-pains-sourires-et-viennoiserieses-avec-le-sourire'], seen, sure, w:7.0,
    skin:['paint', '#1f1f1d'],
    open:[ { t:'window', x:-2.0, w:2.4, y:.4, h:2.1, frame:'#141413', grid:[2, 1] }, { t:'door', x:.1, w:1.5, h:2.5, frame:'#141413', leaf:'none' }, { t:'window', x:2.15, w:2.3, y:.4, h:2.1, frame:'#141413', fold:1 } ],
    sign:{ t:'letters', x:-.6, y:2.6, w:4.4, h:.5, board:'#1f1f1d', ink:'#e3c882', text:'LE MOULIN', font:'bellefair' }, awning:{ t:'drop', x:0, w:6.8, y:3.4, d:1.5, c:'#a3bd3d', stripes:1 }, lamps:[ ['spot', .9, 3.12], ['spot', 2.6, 3.12] ],
    out:[ ...set(marble, C('#8a5a34'), -2.3, 1.4), ...set(marble, C('#8a5a34'), 1.6, 1.5, 1), ...set(marble, C('#8a5a34'), -.9, 2.8) ],
    in:{ floor:['tile', '#6a5a48'], wall:'#d8c9ab', counter:'wood', light:'warm', what:['wicker lamps', 'high wooden chairs at the counter', 'loaves, croissants, muffins, bagels and sandwiches'] } },
  // August 2026: foot of a white round house, wooden doors and windows, yellow letters on a wooden board bent round the corner, tiles in a pattern of flowers, round cream tables, dark bentwood chairs, brown parasols
  gelalucci:{ he:['ג\'לאלוצ\'י', 'גלאלוצ\'י'], en:['Gelalucci'], at:[-783, 585], addr:'Masaryk Square 1', src:[P+'433138/produits/tel-aviv-gelalucci-le-gout-de-litalie-glacee'], seen, sure, w:5.2,
    skin:['plaster', '#f1efe9'],
    open:[ { t:'window', x:-1.7, w:1.2, y:.95, h:1.4, frame:'#8d5a2b', grid:[1, 1] }, { t:'door', x:.05, w:1.9, h:2.4, frame:'#8d5a2b', leaf:'glass', double:1, lc:'#8d5a2b' }, { t:'window', x:1.75, w:1.1, y:.1, h:2.25, frame:'#8d5a2b', grid:[1, 2] } ],
    sign:{ t:'letters', x:.1, y:2.5, w:2.9, h:.46, board:'#7d4e26', ink:'#f7cd45', text:'Gelalucci', font:'fredoka' },
    out:[ ...set(T('#efe5cd'), cD, -1.9, 1.4), ...set(T('#efe5cd'), cD, 1.9, 1.7), ...set(T('#efe5cd'), cD, 1.6, 3.2, 1), ['umbrella', 3.4, 2.9, 0, '#5b4d45'] ],
    in:{ floor:['mosaic', '#d3a58c'], wall:'#e9ddc6', counter:'wood', light:'warm', what:['shelves of wood up to the ceiling', 'three round lamps', 'floor with a pattern of flowers in white and red'] } },
  // December 2026, at night: cream wall, wide cream awning with the name in green, high black steel double door, globe lamps, red clay floor, wooden shelves and a counter of red tiles inside, steel tables, black folding chairs, bench
  adina:{ he:['עדינה'], en:['Adina'], at:[-1035, -425, 60], addr:'Sheinkin 43', src:[P+'445613/produits/tel-aviv-le-fromage-a-son-royaume-chez-adina'], seen, sure, w:6.2,
    skin:['plaster', '#e8dfc4'],
    open:[ { t:'door', x:-1.4, w:1.6, h:2.9, frame:'#1c1c1b', leaf:'glass', double:1, grid:[1, 3] }, { t:'window', x:1.0, w:1.4, y:.8, h:2.0, frame:'#1c1c1b', grid:[1, 2] } ],
    sign:{ t:'painted', glass:1, x:1.0, y:2.1, w:1.1, h:.34, board:null, ink:'#ffffff', text:'ADINA', font:'assistant' }, awning:{ t:'drop', x:0, w:6.0, y:3.4, d:2.3, c:'#efe5d0', text:'ADINA', ink:'#2c6a45', font:'assistant' }, lamps:[ ['globe', -.1, 2.15], ['globe', 2.3, 2.15] ],
    out:[ ['bench', 1.3, .4, 0, '#7a5232'], ...set(T('#b4b6b7'), cB, 1.2, 1.4), ...set(T('#b4b6b7'), cB, 2.6, 1.5), ['heater', 2.9, 2.6, 0] ],
    in:{ floor:['tile', '#a8583c'], wall:'#c98e5e', counter:'#8a3a2a', light:'warm', what:['round wooden shelf up to the ceiling with tins and jars', 'counter of dark red tiles', 'fridges with cheese'] } },
  // December 2026, at night: one big pane in a black frame over a sill of rough stone, "Greek Yogurt Frozen, all natural" in blue handwriting with an orange arch above, lace curtain in the lower third, white room with straw lamps, blue chairs with straw seats, round white tables with a blue edge
  caterina:{ he:['קאסה קטרינה', 'קאזה קתרינה'], en:['Casa Katrina', 'Casa Caterina'], at:[-975, -464, 60], addr:'Sheinkin 52', src:[P+'445604/rendez-vous/tel-aviv-le-yaourt-grec-prend-ses-quartiers-glaces-chez-casa-caterina'], seen, sure, w:5.0,
    skin:['paint', '#1f2021'], base:['#a8936a', .45, 'rough'],
    open:[ { t:'window', x:.6, w:3.3, y:.47, h:2.35, frame:'#141516', film:['#e6e2d8', 0, .3] }, { t:'door', x:-1.8, w:1.0, h:2.8, frame:'#141516', leaf:'glass' } ],
    sign:[ { t:'painted', glass:1, x:.6, y:1.35, w:2.4, h:.72, board:null, ink:'#22307a', text:['Greek Yogurt', 'Frozen'], font:'gveret' }, { t:'painted', glass:1, x:.6, y:2.12, w:1.5, h:.2, board:null, ink:'#e2572b', text:'CASA CATERINA', font:'assistant' } ],
    out:[ ...set(white, C('#27407f'), -.4, 1.2), ...set(white, C('#27407f'), 1.6, 1.3) ],
    in:{ floor:['tile', '#d9d2c4'], wall:'#f6f4ee', counter:'#f1efe9', light:'white', what:['white walls and beams like on an island', 'lamps of straw', 'blue arched door', 'vases with hydrangeas'] } }
};
