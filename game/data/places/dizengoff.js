// Fronts of real places: Dizengoff, the square, King George, Bograshov, Frishman, Sheinkin. Format: docs/orders/real.md and world/places.js; at = metres of the map (x east, y north).
// Written from pictures of the place itself (src); what no picture shows is left plain. Year of the picture in the line above the entry: a front may have changed since.
const T = (c = '#2a211b') => (x, d) => ['table', x, d, 0, c], C = c => (x, d, a) => ['chair', x, d, a, c];
/** a table for two or four: tb, ch = makers above, x and metres from the wall */
const set = (tb, ch, x, d, four) => [tb(x, d), ch(x-.62, d, 90), ch(x+.62, d, -90), ...four ? [ch(x, d+.62, 180), ch(x, d-.62, 0)] : []];
const lime = C('#8fc31f'), black = T('#22201e');
export default {
  // pictures 2017 and 2025: dark brown fascia with golden letters, black awning with a white light at its edge, cream pillars, all open, golden rail, long tables of light wood, mesh rail, bowls of tomatoes
  hakosem:{ he:['הקוסם', 'פלאפל הקוסם', 'הקוסם | שלמה המלך'], en:['HaKosem', 'Hakosem Falafel', 'Falafel Hakosem'], at:[-893, 398], addr:'Shlomo HaMelech 1', src:['https://asif.org/en/restaurants/hakosem/', 'https://eatintlv.com/listing/hakosem/'], seen:'2026-12-31', sure:'photo', w:8.6,
    skin:['plaster', '#e3d8b0'], base:['#3a342c', .12],
    open:[ { t:'window', x:-2.85, w:2.6, y:.95, h:1.7, frame:'#1b1816', fold:1, bar:['steel', .16, '#c9a042'] }, { t:'door', x:-.65, w:1.2, h:2.6, frame:'#1b1816', leaf:'none' }, { t:'window', x:2.2, w:3.8, y:.95, h:1.7, frame:'#1b1816', fold:1, bar:['steel', .16, '#c9a042'] } ],
    sign:{ t:'letters', x:0, y:3.02, w:8.4, h:.74, board:'#2b1c16', ink:'#dcb44e', text:'הקוסם', font:'miriam' },
    awning:{ t:'drop', x:0, w:8.4, y:2.95, d:2.2, c:'#262322' }, lamps:[ ['tube', 0, 2.72, 8.0] ],
    rail:{ w:5.6, d:3.3, h:.85, t:'mesh', c:'#1c1b1b' },
    out:[ ['hightable', -.1, 2.1, 0, '#c8a24e'], ['stool', -.8, 1.55, 0, '#5a3524'], ['stool', .6, 1.55, 0, '#5a3524'], ['stool', -.8, 2.65, 180, '#5a3524'], ['stool', .6, 2.65, 180, '#5a3524'], ['hightable', 2.6, 2.1, 0, '#c8a24e'], ['stool', 1.95, 2.65, 180, '#5a3524'], ['stool', 3.2, 2.65, 180, '#5a3524'], ['planter', -1.9, 1.2, 0, '#3a2a20'], ['planter', 3.9, .7, 0, '#3a2a20'] ],
    in:{ floor:['tile', '#6c6a66'], wall:'#efece4', counter:'steel', light:'warm', what:['open kitchen in steel', 'shawarma spit', 'bowls of tomatoes', 'cooks in white shirts and black aprons with the golden name'] } },
  // picture about 2017: two counters under one roof, white light box with an arabesque in green and orange, a hand as mark, "Warning: the Ministry of Health finds the sabich at Frishman addictive"
  sabichfrishman:{ he:['סביח פרישמן'], en:['Sabich Frishman', 'SABICH FRISHMAN'], at:[-1178, 770], addr:'Frishman 42', src:['https://eatintlv.com/listing/sabih-frishman/', 'https://hungryintelaviv.blogspot.com/2009/07/sabbich-frishman.html'], seen:'2026-12-31', sure:'photo', w:4.2,
    skin:['plaster', '#e8e7e1'],
    open:[ { t:'door', x:-.75, w:2.5, h:2.5, frame:'#e6e6e2', leaf:'none' } ],
    sign:[ { t:'box', x:0, y:3.02, w:4.1, h:.62, board:'#e9b583', ink:'#ffffff', text:' ' }, { t:'painted', x:-.1, y:3.15, w:2.3, h:.32, board:'#77797b', ink:'#ffffff', text:'סביח פרישמן', font:'heebo' }, { t:'painted', x:-.1, y:3.03, w:2.3, h:.11, board:'#1c1b1b', ink:'#ffffff', text:'אזהרה: משרד הבריאות קובע כי הסביח בפרישמן ממכר!', font:'heebo' } ],
    awning:{ t:'drop', x:0, w:4.1, y:2.92, d:2.1, c:'#c9ccd0' },
    out:[ ['planter', 1.35, 2.0, 0, '#7a3f2a'], ['planter', 1.35, 3.0, 0, '#7a3f2a'], ...set(T('#e9e8e2'), C('#b99a72'), -.6, 2.4) ],
    in:{ floor:['tile', '#4a4845'], wall:'#b8a99a', counter:'tile', light:'white', what:['counter with an orange arabesque', 'high black stools along the wall'] } },
  falafelfrishman:{ he:['פלאפל פרישמן', 'פלאפל (רח׳ פרישמן 42, פינת דיזנגוף'], en:['Falafel Frishman', 'FALAFEL FRISHMAN'], at:[-1178, 770], addr:'Frishman 42', src:['https://eatintlv.com/listing/falafel-frishman/', 'https://hungryintelaviv.blogspot.com/2009/07/sabbich-frishman.html'], seen:'2026-12-31', sure:'photo', w:4.4,
    skin:['plaster', '#e8e7e1'],
    open:[ { t:'door', x:.5, w:2.6, h:2.5, frame:'#e6e6e2', leaf:'none' } ],
    sign:[ { t:'box', x:0, y:3.02, w:4.3, h:.62, board:'#a9cf6b', ink:'#ffffff', text:' ' }, { t:'painted', x:.2, y:3.15, w:2.3, h:.32, board:'#77797b', ink:'#ffffff', text:'פלאפל פרישמן', font:'heebo' }, { t:'painted', x:.2, y:3.03, w:2.3, h:.11, board:'#1c1b1b', ink:'#ffffff', text:'אזהרה: משרד הבריאות קובע כי הפלאפל בפרישמן ממכר!', font:'heebo' } ],
    awning:{ t:'drop', x:0, w:4.3, y:2.92, d:2.1, c:'#a3c67a' },
    out:[ ...set(T('#e9e8e2'), C('#b99a72'), -1.2, 2.3, 1), ...set(T('#e9e8e2'), C('#b99a72'), 1.1, 2.7, 1) ],
    in:{ floor:['tile', '#4a4845'], wall:'#efe9da', counter:'tile', light:'white', what:['counter with a green arabesque and a hand as mark', 'trays of salads under glass', 'green menu board'] } },
  // own picture of the shop: grey frame of concrete, one big pane with the name in Hebrew on the glass and in metal letters on the lintel, blue-grey steel door with bars, globe lamps and shelves of books behind
  bauhaus:{ he:['באוהאוס', 'מרכז באוהאוס תל אביב', 'מרכז באוהאוס'], en:['Bauhaus Center', 'Bauhaus Center Tel-Aviv', 'Bauhaus Center Tel Aviv'], at:[-1111, 420], addr:'Dizengoff 77', src:['https://bauhaus-center.com/about/'], seen:'2026-12-31', sure:'photo', w:7.4,
    skin:['concrete', '#8b8e95'], base:['#a3a8b0', .1],
    open:[ { t:'window', x:.95, w:4.9, y:.5, h:2.25, frame:'#9aa1ab', grid:[3, 1] }, { t:'door', x:-2.75, w:1.05, h:2.35, frame:'#7f8da3', lc:'#8fa0ba', leaf:'glass', grid:[2, 5] } ],
    sign:[ { t:'letters', x:.95, y:2.8, w:4.9, h:.42, board:'#8f939a', ink:'#3b434f', text:'Bauhaus Center Tel - Aviv', font:'fredoka' }, { t:'painted', x:.95, y:3.24, w:4.9, h:.42, board:'#f0dfb8', ink:'#24262a', text:'מרכז באוהאוס תל אביב', font:'fredoka' } ],
    in:{ floor:['tile', '#b9b2a4'], wall:'#f3f0e8', counter:'#f1efe9', light:'warm', what:['white shelves with books and design things', 'round white globe lamps', 'black stairs up to the gallery on the right', 'ceiling fan'] } },
  // picture 2018, at night: dark concrete house, two wide openings folded away, light tubes over them, vines hanging down, the name in black on a green light at the top right, chairs of pale wood
  miznonkg:{ he:['המזנון', 'מזנון', 'המזנון קינג ג\'ורג\''], en:['Miznon', 'HaMiznon', 'Miznon King George'], at:[-1147, -60], addr:'King George 30', src:['https://www.timeout.com/israel/restaurants/miznon-king-george', 'https://eatintlv.com/listing/miznon-king-george/'], seen:'2026-12-31', sure:'photo', w:9.4,
    skin:['concrete', '#4c4a45'],
    open:[ { t:'window', x:-2.35, w:3.9, y:.06, h:2.6, frame:'#23221f', fold:1 }, { t:'window', x:2.45, w:4.1, y:.06, h:2.6, frame:'#23221f', fold:1 } ],
    sign:{ t:'box', x:2.6, y:3.12, w:1.5, h:.42, board:'#2f9e58', ink:'#0c140e', text:'המזנון', font:'gveret' },
    lamps:[ ['tube', -2.4, 2.78, 2.0], ['tube', 2.5, 2.78, 2.0] ], wall:[ ['vine', -4.1, 2.3, 1.0, 1.1], ['vine', -1.2, 2.75, 1.5, .6], ['vine', .3, 2.4, .8, .9], ['poster', -4.45, 1.2, .45, .65, '#d8d4c8'] ],
    out:[ ...set(black, C('#d3a84e'), -3.4, 1.5, 1), ...set(black, C('#d3a84e'), -1.1, 1.6), ...set(black, C('#d3a84e'), 1.9, 1.5), ...set(black, C('#d3a84e'), 3.7, 1.6, 1), ['hightable', .15, .75, 0, '#20201e'] ],
    in:{ floor:['tile', '#9a9184'], wall:'#e6cdb4', counter:'#a9b8b8', light:'warm', what:['kitchen counter with whole cauliflowers and a bowl of tomatoes', 'green chalk boards with handwriting', 'enamel lamps', 'steel stairs'] } },
  // pictures 2016 to 2018: raised terrace of stone with steps under a big ficus, cream awning with a striped edge and bulbs, black walls between cream pillars. The record shop beside it moves to Kikar Michaelis in December 2026, the club stays
  ozenbar:{ he:['אוזן בר', 'אוזןבר', 'האוזן השלישית', 'אוזן בר, תא"'], en:['Ozen Bar', 'OzenBar', 'OZEN BAR', 'Third Ear'], at:[-988, 163, 120], addr:'King George 48', src:['https://eatintlv.com/listing/ozen-bar/', 'https://www.timeout.com/israel/things-to-do/killin-it-on-king-george-where-to-hang-out-along-tel-avivs-bohemian-street'], seen:'2026-12-31', sure:'photo', w:10.4,
    skin:['paint', '#1d1c1c'], base:['#6a6966', .16, 'stone'],
    open:[ { t:'hatch', x:-3.7, w:2.3, y:1.05, h:1.45, frame:'#161515', bar:['wood', .4, '#2a2522'] }, { t:'door', x:-1.2, w:1.7, h:2.35, frame:'#8a8c8c', leaf:'glass', double:1 }, { t:'window', x:3.4, w:2.7, y:.7, h:1.8, frame:'#161515', grid:[3, 1] } ],
    sign:[ { t:'panel', x:-1.2, y:2.5, w:2.1, h:.46, board:'#c9cac6', ink:'#141414', text:'האוזן השלישית', font:'heebo' }, { t:'painted', x:1.05, y:1.85, w:1.45, h:.62, board:'#141414', ink:'#f2f0ea', text:['OZENBAR', 'אוזןבר Café'], font:'frank' } ],
    awning:{ t:'drop', x:0, w:10.2, y:3.05, d:2.4, c:'#e6dcc2', stripes:'#8f8676' }, lamps:[ ['string', -4.6, 2.75, 4.6] ],
    wall:[ ['poster', -1.6, .5, .3, .45, '#e3b51e'], ['poster', -.8, .5, .3, .45, '#d6452a'], ['poster', -1.6, 1.1, .3, .45, '#2f8f5a'] ],
    deck:{ w:10.2, d:3.4, c:'#77756f' }, rail:{ w:6.4, d:3.3, h:.95, t:'bars', c:'#1a1a1a', x:1.9 },
    out:[ ['chalk', -4.6, 3.0, 0], ...set(black, C('#1d1c1c'), .9, 1.6), ...set(black, C('#1d1c1c'), 3.0, 1.7), ['hightable', 2.0, 2.9, 0, '#2a2725'], ['stool', 1.5, 2.6, 0, '#9a6a3c'], ['stool', 2.6, 2.6, 0, '#9a6a3c'], ['stool', -3.9, .75, 0, '#b4552c'], ['stool', -3.1, .75, 0, '#b4552c'] ],
    in:{ floor:['wood', '#7a5a3c'], wall:'#2a1f22', counter:'wood', light:'dim', what:['bar with hexagon shelves of bottles', 'chandelier', 'posters of concerts', 'stage in the back'] } },
  // pictures 2017 and 2020: white corner with the name in thin black letters (Latin left, Hebrew with the green leaf right), tall panes with thin white bars over dark panels, terrace behind a fence of light wood with grasses, grey parasols
  anastasia:{ he:['אנסטסיה', 'המעדניה של אנסטסיה'], en:['Anastasia', 'Cafe Anastasia'], at:[-1060, 751], addr:'Frishman 54', src:['https://www.gillespudlowski.com/249338/restaurants/tel-aviv-vegan-comme-anastasia', 'https://eatintlv.com/listing/anastasia/'], seen:'2026-12-31', sure:'photo', w:9.6,
    skin:['plaster', '#f1efe9'],
    open:[ { t:'window', x:-1.5, w:6.2, y:.85, h:2.15, frame:'#e9e8e4', grid:[6, 2] }, { t:'door', x:3.1, w:1.6, h:2.95, frame:'#e9e8e4', leaf:'glass', double:1 } ],
    wall:[ ['tiles', -1.5, .08, 6.2, .75, '#3b4046'] ],
    sign:[ { t:'letters', x:-2.9, y:3.15, w:2.1, h:.42, board:null, ink:'#1b1b1b', text:'anastasia', font:'gveret' }, { t:'letters', x:2.9, y:3.1, w:2.0, h:.55, board:null, ink:'#1b1b1b', logo:'anastasia', text:'אנסטסיה' } ],
    deck:{ w:9.4, d:4.2, c:'#8d6a45' }, rail:{ w:9.4, d:4.2, h:.85, t:'boards', c:'#b98a52', green:1 },
    out:[ ...set(T('#efeeea'), C('#1f2021'), -3.6, 1.6, 1), ...set(T('#efeeea'), C('#1f2021'), -1.2, 1.7, 1), ...set(T('#efeeea'), C('#1f2021'), 1.2, 1.6, 1), ...set(T('#efeeea'), C('#1f2021'), -2.4, 3.2), ...set(T('#efeeea'), C('#1f2021'), .2, 3.2), ['umbrella', -2.4, 2.4, 0, '#8f8a80'], ['umbrella', 1.0, 2.5, 0, '#8f8a80'], ['heater', 2.6, 3.3, 0] ],
    in:{ floor:['wood', '#a27c52'], wall:'#efece4', counter:'wood', light:'warm', what:['open shelves with jars', 'wooden counter along the panes', 'deli fridge with plant cheeses'] } },
  // pictures 2017 and 2022: black steel with a rounded upper corner, white tiles and glass lamps behind, low wooden sill; people stand in line at the counter and sit on small wooden benches
  gaterie:{ he:['לה גאטרי', 'לה גטרי'], en:['La Gaterie', 'La Gaterie King George'], at:[-825, 487], addr:'King George 97', src:['https://eatintlv.com/listing/la-gaterie-king-george/', 'https://www.gillespudlowski.com/318074/rendez-vous/tel-aviv-un-cafe-et-plus-chez-gaterie'], seen:'2026-12-31', sure:'photo', w:5.0,
    skin:['paint', '#1a1a1a'],
    open:[ { t:'window', x:.85, w:2.9, y:.5, h:2.3, frame:'#121212', grid:[2, 1], arch:.5 }, { t:'door', x:-1.6, w:1.15, h:2.7, frame:'#121212', leaf:'none', arch:.4 } ],
    sign:{ t:'painted', x:.85, y:2.95, w:1.9, h:.36, board:'#f1e7cf', ink:'#3a3228', text:'La Gaterie', font:'bellefair' },
    out:[ ['bench', .9, .35, 0, '#a9743f'], ...set(black, C('#1d1c1c'), -.6, 2.0), ...set(black, C('#1d1c1c'), 1.6, 2.1), ['planter', -2.35, .6, 0, '#2a2a28'] ],
    in:{ floor:['mosaic', '#8f8c86'], wall:'#f2f0ea', counter:'#1d1c1b', light:'warm', what:['white tiles up to the ceiling', 'glass lamps and round globes', 'crates of croissants', 'cream sign La Gaterie', 'wooden shelf up to the ceiling'] } },
  // picture 2017: wide awning in green, yellow and red with white lines, the name in green on its white edge and again on a cream board, everything dark behind it
  abudabi:{ he:['חומוס אבו דאבי', 'חומוס אבו-דאבי'], en:['Hummus Abu Dhabi', 'Hummus Abu Dabi'], at:[-914, 352], addr:'King George 81', src:['https://eatintlv.com/listing/hummus-abu-dhabi/'], seen:'2026-12-31', sure:'photo', w:6.6,
    skin:['paint', '#26211d'], base:['#1b1816', .12],
    open:[ { t:'window', x:-1.35, w:3.4, y:.5, h:2.1, frame:'#151312', fold:1 }, { t:'door', x:1.4, w:1.3, h:2.6, frame:'#151312', leaf:'none' } ],
    sign:{ t:'painted', x:.4, y:2.72, w:5.6, h:.42, board:'#e9e3cf', ink:'#1f6b3a', text:'חומוס אבו-דאבי', font:'heebo' },
    awning:[ { t:'drop', x:-2.17, w:2.17, y:3.35, d:2.6, c:'#2c9447' }, { t:'drop', x:0, w:2.17, y:3.35, d:2.6, c:'#f0a02c', text:'חומוס אבו-דאבי', ink:'#1f7a3d' }, { t:'drop', x:2.17, w:2.17, y:3.35, d:2.6, c:'#d8352c' } ],
    lamps:[ ['string', .2, 2.5, 2.6] ],
    out:[ ...set(T('#efeee9'), C('#1d1c1c'), -2.4, 1.8), ...set(T('#efeee9'), C('#1d1c1c'), -.4, 1.9), ['planter', 2.7, 1.6, 0, '#3c3a36'], ['planter', -3.1, 2.8, 0, '#3c3a36'] ], rail:{ w:2.4, d:2.8, h:.95, t:'bars', c:'#e8e8e4', x:-2.0 },
    in:{ floor:['tile', '#6f665a'], wall:'#2a2420', counter:'wood', light:'dim', what:['a big old fan on the wall', 'reggae colours', 'photographs on the walls'] } },
  // picture about 2017: white light box with raised green letters in Latin and Hebrew, black roller awnings, black steel panes, lime chairs on the left, a dark bar table with white stools on the right
  yashka:{ he:['יאשקה'], en:['Yashka', 'Yashka Shawarma'], at:[-1174, 777], addr:'Dizengoff 105', src:['https://eatintlv.com/listing/yashka-shawarma/', 'https://wolt.com/he/isr/tel-aviv/restaurant/yashka-dizengoff'], seen:'2026-12-31', sure:'photo', w:8.4,
    skin:['paint', '#d6c9ac'], base:['#2a2826', .10],
    open:[ { t:'window', x:-2.2, w:3.7, y:.12, h:2.6, frame:'#191817', grid:[4, 3] }, { t:'door', x:1.35, w:1.5, h:2.62, frame:'#191817', leaf:'none' }, { t:'window', x:3.12, w:1.95, y:.12, h:2.6, frame:'#191817', grid:[2, 3] } ],
    sign:[ { t:'box', x:-2.1, y:3.0, w:4.2, h:.72, board:'#f3f3f1', ink:'#5cb81c', text:'Yashka', font:'frank' }, { t:'box', x:2.1, y:3.0, w:4.2, h:.72, board:'#f3f3f1', ink:'#5cb81c', text:'יאשקה', font:'miriam', text2:'כשר · Shawarma & Grill', ink2:'#77797b' } ],
    awning:[ { t:'drop', x:-2.12, w:4.1, y:2.9, d:1.0, c:'#1b1a19' }, { t:'drop', x:2.12, w:4.1, y:2.9, d:1.0, c:'#1b1a19' } ],
    out:[ ...set(black, lime, -3.3, 1.5, 1), ...set(black, lime, -1.3, 1.5, 1), ['hightable', 2.0, 1.3, 0, '#2b2320'], ['hightable', 3.1, 1.3, 0, '#2b2320'], ['stool', 1.7, 1.9, 0, '#e9e8e4'], ['stool', 2.4, 1.9, 0, '#e9e8e4'], ['stool', 3.1, 1.9, 0, '#e9e8e4'], ['stool', 3.7, 1.9, 0, '#e9e8e4'] ],
    in:{ floor:['tile', '#5a5854'], wall:'#d9cdb6', counter:'steel', light:'white', what:['shawarma spit', 'long grill with skewers', 'steel trays of salads'] } }
};
