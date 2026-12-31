// Fronts of real places, see docs/orders/real.md and world/places.js. East: Habima, Ben Zion, Marmorek, HaArba'a, Carlebach, HaHashmonaim, Begin, Weizmann
const seats = (x, d, c, k, n = 2) => n < 3 ? [['table', x, d, 0, c], ['chair', x-.6, d, 90, k], ['chair', x+.6, d, -90, k]] : [['table', x, d, 0, c], ['chair', x-.6, d, 90, k], ['chair', x+.6, d, -90, k], ['chair', x, d+.62, 180, k]];
export default {
  // ---------------------------------------------------------------- Habima, Ben Zion, Marmorek
  // Kiosk on the boulevard: white glazed bricks, deep dark fascia with ivy on it, wide hatch with a steel counter and warm wood behind, glass case with sandwiches at the corner, small dark tables and folding chairs under a white parasol. Place of the logo not seen
  cafe_habima:{ he:['קפה הבימה'], en:['We Like You Too', 'Cafe Habima'], at:[-745, -17], src:['https://wlyt.co.il/', 'https://wlyt.co.il/gallery', 'https://eatintlv.com/listing/cafe-habima/'], seen:'2026-12-31', sure:'photo', w:3.8,
    skin:['tile', '#eeebe4', { s:.10 }],
    open:[ { t:'hatch', x:-.42, w:1.95, y:1.04, h:1.36, frame:'#7a4e2c', bar:['steel', .34] }, { t:'window', x:1.25, w:.92, y:.66, h:1.74, frame:'#b4b8ba' } ],
    awning:{ t:'box', x:0, w:3.76, y:2.50, d:1.0, h:.46, c:'#2b2a29', logo:'cafe_habima', text:'קפה הבימה', ink:'#f1eee6' }, lamps:[ ['tube', -.42, 2.44, 1.5] ],
    wall:[ ['vine', -1.62, 2.42, .4, .5] ],
    out:[ ['umbrella', -3.4, 2.7, 0, '#ece9e2'], ...seats(-2.7, 1.2, '#3b2b21', '#6d4a31'), ...seats(-4.2, 3.0, '#3b2b21', '#6d4a31'), ...seats(-2.5, 3.6, '#3b2b21', '#6d4a31') ],
    in:{ floor:['tile', '#6b6a66'], wall:'#8a5a34', counter:'steel', light:'warm', what:['steel coffee urns and espresso machine', 'wooden shelves', 'glass case with sandwiches and bottles of juice'] } },
  // Wine bar: the front is black steel folding doors with small panes, open in the evening; floor of grey, blue and sand tiles runs out to the tables, folding chairs of slats, warm upright wall lamps, black racks of bottles above the bar
  gazzetta:{ he:['גאזטה'], en:['Gazzetta'], src:['https://eatintlv.com/listing/gazzetta/', 'https://www.israel.com/businesses/tel-aviv/bars/gazzetta'], seen:'2026-12-31', sure:'photo', w:6.3,
    skin:['plaster', '#e6dfd2'],
    open:[ { t:'window', x:-1.90, w:2.4, y:.03, h:2.62, frame:'#141516', grid:[6, 5] }, { t:'door', x:0, w:1.3, h:2.62, frame:'#141516', leaf:'glass', double:1, grid:[2, 5] }, { t:'window', x:1.90, w:2.4, y:.03, h:2.62, frame:'#141516', grid:[6, 5], fold:1 } ],
    sign:{ t:'letters', x:0, y:2.84, w:2.4, h:.40, board:null, ink:'#141516', logo:'gazzetta', text:'Gazzetta' },
    lamps:[ ['string', -2.9, 2.75, 2.9] ],
    out:[ ...seats(-2.3, .62, '#2c2a28', '#b08a58'), ...seats(2.3, .62, '#2c2a28', '#b08a58'), ...seats(-1.6, 2.4, '#8d9290', '#b08a58'), ...seats(1.6, 2.4, '#8d9290', '#b08a58') ],
    in:{ floor:['tile', '#8b938f'], wall:'#efe8dc', counter:'#4f6058', light:'warm', what:['black racks with crossed boards for bottles above the bar', 'oak shelves with glasses', 'bar stools of bent oak on black legs', 'tiles in grey, blue and sand', 'upright wooden wall lamps'] } },
  // Neighbourhood bar: dark wood and big panes, on the glass the golden peacock drawn in one line with the name; inside yellow walls, blackboards, globes of milk glass, white tiles
  peacock:{ he:['פיקוק'], en:['Peacock'], src:['https://www.secrettelaviv.com/best/peacock', 'https://eatintlv.com/listing/peacock/'], seen:'2026-12-31', sure:'photo', w:6.0,
    skin:['smooth', '#33221a'], base:['#241812', .30],
    open:[ { t:'window', x:-1.75, w:2.2, y:.42, h:2.2, frame:'#2b1c14' }, { t:'door', x:.05, w:1.0, h:2.62, frame:'#2b1c14', leaf:'glass', grid:[2, 4] }, { t:'window', x:1.8, w:2.1, y:.42, h:2.2, frame:'#2b1c14', grid:[3, 4], fold:1 } ],
    sign:[ { t:'painted', x:-1.75, y:.75, w:1.5, h:1.5, board:null, ink:'#d9a93a', text:'Peacock', font:'frank' }, { t:'letters', x:0, y:2.78, w:2.2, h:.34, board:null, ink:'#d9a93a', text:'Peacock', font:'frank' } ],
    out:[ ['hightable', 1.7, .9, 0, '#33221a'], ['stool', 1.2, 1.2, 0, '#33221a'], ['stool', 2.2, 1.2, 0, '#33221a'], ...seats(-1.8, 1.5, '#33221a', '#33221a') ],
    in:{ floor:['tile', '#4a4038'], wall:'#d9a21f', counter:'wood', light:'warm', what:['yellow walls and beams', 'blackboards with the menu', 'globes of milk glass', 'white tiles behind the bar', 'dark wooden tables'] } },
  // Bakery opposite the theatre: white walls, dark polished stone floor, concrete counters, shelves of thin olive metal, tables of yellow-green metal and plywood, wide sliding doors of dark glass to the tables that look at the square; logo black Hebrew letters with vowel points
  lachmanina:{ he:['לחמנינה'], en:['Lachmanina'], at:[-621, -129], src:['https://eatintlv.com/listing/lachmanina-habima/', 'https://www.timeout.com/israel/restaurants/lachmanina', 'https://www.secrettelaviv.com/best/lachmanina-habima'], seen:'2026-12-31', sure:'photo', w:5.9,
    skin:['plaster', '#f0eeea'],
    open:[ { t:'window', x:-1.75, w:2.2, y:.05, h:2.55, frame:'#33373a', grid:[2, 1] }, { t:'door', x:.15, w:1.4, h:2.6, frame:'#33373a', leaf:'glass', double:1 }, { t:'window', x:1.95, w:1.9, y:.05, h:2.55, frame:'#33373a', grid:[2, 1] } ],
    sign:{ t:'letters', x:0, y:2.78, w:2.5, h:.62, board:null, ink:'#101010', logo:'lachmanina', text:'לחמנינה' },
    out:[ ...seats(-2.2, 1.3, '#2d3032', '#8a8f55'), ...seats(2.2, 1.3, '#2d3032', '#8a8f55'), ...seats(-2.2, 3.0, '#2d3032', '#8a8f55') ],
    in:{ floor:['stone', '#3b3632'], wall:'#f2f0ec', counter:'concrete', light:'warm', what:['long counter of light concrete with bread and pastry', 'wall shelves of thin olive metal', 'tables of yellow-green metal with cakes', 'plywood cupboards', 'bare air duct'] } },
  // ---------------------------------------------------------------- HaArba'a
  // Square pizza by the slice in the passage of the towers: silver aluminium glazing from the floor to the canopy with a row of upper lights, white light box over the middle with the olive pill logo; bar shelf with stools behind the glass on the left, weathered grey-green steel column, two leaves of the door on the right, red fridge with drinks
  tony_vespa:{ he:['טוני וספה'], en:['Tony Vespa'], at:[-250, -273], src:['https://eatintlv.com/listing/tony-vespa-haarbaa/', 'https://eatintlv.com/listing/tony-vespa-rothschild/'], seen:'2026-12-31', sure:'photo', w:6.2,
    skin:['metal', '#a9adad'],
    open:[ { t:'window', x:-1.75, w:2.6, y:.05, h:2.9, frame:'#b7bbbb', grid:[2, 1] }, { t:'window', x:-.05, w:.72, y:.05, h:2.9, frame:'#b7bbbb' }, { t:'door', x:.92, w:1.1, h:2.95, frame:'#b7bbbb', leaf:'glass' }, { t:'window', x:2.25, w:1.4, y:.05, h:2.9, frame:'#b7bbbb' } ],
    sign:{ t:'box', x:.35, y:2.62, w:2.5, h:.78, board:'#f6f5f0', ink:'#4a4a38', logo:'tony_vespa', text:'Tony Vespa' },
    out:[ ['table', -2.0, 1.2, 0, '#6b6f70'], ['stool', -2.6, 1.2, 0, '#c08a4c'], ['stool', -1.4, 1.2, 0, '#c08a4c'] ],
    in:{ floor:['wood', '#7b5a3c'], wall:'#d8c9a8', counter:'wood', light:'warm', what:['trays with square pizza behind glass', 'bar shelf along the window with wooden stools', 'red fridge with drinks', 'posters and frames on the wall', 'weathered steel column'] } },
  // Brewery on the inner square (Givon): light plastered pillars, black window frames, grey and white awning, strings of bulbs, upright light box, long wooden tables and high stools; the bar opens to the square under a steel shutter with a lit row of yellow beer cards, cream board with the food menu, black studded counter, a barrel
  schnitt:{ he:['שניט'], en:['Schnitt'], src:['https://schnitt.co.il/', 'https://www.secrettelaviv.com/best/tags/bars-and-clubs/schnitt-brewing-company-tel-aviv'], seen:'2026-12-31', sure:'photo', w:3.0,
    skin:['stone', '#c3b69c'], base:['#7f7768', .35],
    open:[ { t:'door', x:-.88, w:.86, h:2.3, frame:'#121314', leaf:'glass' }, { t:'hatch', x:.62, w:1.56, y:1.02, h:1.34, frame:'#121314', bar:['wood', .34, '#1b1b1b'] } ],
    sign:{ t:'box', x:.62, y:2.44, w:1.72, h:.40, board:'#f3b72f', ink:'#1a1614', logo:'schnitt', text:'SCHNITT' }, blade:{ x:-1.42, y:1.75, w:.5, h:.7, board:'#f0dfb0', ink:'#1a1614', logo:'schnitt', text:'SCHNITT' },
    awning:{ t:'drop', x:0, w:2.96, y:3.05, d:1.4, c:'#cfcbc2', stripes:1 }, lamps:[ ['string', -1.45, 2.78, 1.45, .9] ],
    out:[ ['barrel', -.30, .45], ['hightable', 1.0, 1.7, 0, '#a8743f'], ['stool', .5, 1.7, 0, '#d79a4c'], ['stool', 1.5, 1.7, 0, '#d79a4c'], ['table', -.6, 3.0, 0, '#7a4e2c', 'long'], ['stool', -.95, 3.66, 0, '#d79a4c'], ['stool', -.25, 3.66, 0, '#d79a4c'], ['stool', -.95, 2.34, 0, '#d79a4c'], ['stool', -.25, 2.34, 0, '#d79a4c'], ['hightable', 1.6, 3.3, 0, '#a8743f'], ['stool', 1.1, 3.3, 0, '#d79a4c'], ['stool', 2.1, 3.3, 0, '#d79a4c'], ['hightable', -2.6, 3.4, 0, '#a8743f'], ['stool', -3.1, 3.4, 0, '#d79a4c'], ['stool', -2.1, 3.4, 0, '#d79a4c'] ],
    in:{ floor:['concrete', '#5c5a56'], wall:'#1d1c1b', counter:'#1b1b1b', light:'warm', what:['steel brewing tanks behind glass', 'row of taps', 'lit cards with the beers in yellow and pink', 'bulbs on black arms'] } },
  // Japanese street bar: kitchen and bar behind a frame of dark wooden posts, under a slope of wooden beams with rows of cream paper lanterns (black and red letters); red lanterns and lamps with red shades inside, bottles on hanging shelves
  oban_koban:{ he:['אובן קובן'], en:['Oban Koban'], src:['https://www.obankoban.co.il/', 'https://eatintlv.com/listing/oban-koban/', 'https://www.israel.com/he/businesses/tel-aviv/restaurants/oban-koban'], seen:'2026-12-31', sure:'photo', w:6.7,
    skin:['wood', '#33241a'], base:['#1d1713', .4],
    open:[ { t:'window', x:-2.05, w:2.2, y:.95, h:1.65, frame:'#3a281c', grid:[2, 1] }, { t:'door', x:-.2, w:1.2, h:2.6, frame:'#3a281c', leaf:'glass' }, { t:'window', x:1.95, w:2.5, y:.95, h:1.65, frame:'#3a281c', grid:[3, 1], fold:1 } ],
    sign:{ t:'box', x:-.2, y:2.76, w:2.0, h:.5, board:'#17120f', ink:'#f3ead6', logo:'oban_koban', text:'OBAN KOBAN' },
    lamps:[ ['paper', -3.00, 2.62, .36, '#e3b878'], ['paper', -2.62, 2.62, .36, '#e3b878'], ['paper', -2.24, 2.62, .36, '#e3b878'], ['paper', -1.86, 2.62, .36, '#e3b878'], ['paper', 1.00, 2.62, .36, '#e3b878'], ['paper', 1.38, 2.62, .36, '#e3b878'], ['paper', 1.76, 2.62, .36, '#e3b878'], ['paper', 2.14, 2.62, .36, '#e3b878'], ['paper', 2.52, 2.62, .36, '#e3b878'], ['paper', 2.90, 2.62, .36, '#e3b878'] ],
    out:[ ...seats(-2.2, 1.2, '#33241a', '#33241a'), ...seats(2.1, 1.2, '#33241a', '#33241a') ],
    in:{ floor:['tile', '#3a3633'], wall:'#4a3526', counter:'wood', light:'warm', what:['rows of paper lanterns under sloping beams', 'open kitchen behind glass', 'bottles on hanging shelves', 'lamps with red shades', 'wall full of Japanese pictures and prints'] } },
  // ---------------------------------------------------------------- Carlebach
  // Hummus from Galilee: open to the street, light blue walls, ochre ceiling, the name in black stencil letters, Hebrew and Arabic (the sign fonts have no Arabic), with three blue strokes; blue plastered pillar with the menu, long wooden tables with red plastic chairs on the pavement
  abu_adham:{ he:['אבו אדהם', 'חומוס אבו אדהם'], en:['Abu Adham', 'Hummus Abu Adham'], src:['https://eatintlv.com/listing/abu-adham/', 'https://humus101.com/24'], seen:'2026-12-31', sure:'photo', w:3.3,
    skin:['plaster', '#4b7592'],
    open:[ { t:'door', x:0, w:2.5, h:2.7, frame:'#8a8f92', leaf:'none' } ],
    sign:{ t:'panel', x:0, y:2.78, w:3.0, h:.62, board:'#a9cbd8', ink:'#15181a', text:'חומוס אבו-אדהם' },
    wall:[ ['menu', -1.48, 1.35, .26, .5, '#f2f2ee'] ],
    out:[ ...seats(-1.50, 0.90, '#b07a3f', '#c81f1f'), ...seats(-1.30, 3.60, '#b07a3f', '#c81f1f'), ...seats(1.30, 3.60, '#b07a3f', '#c81f1f'), ...seats(-3.20, 3.60, '#b07a3f', '#c81f1f') ],
    in:{ floor:['tile', '#a5a49d'], wall:'#a9cbd8', counter:'wood', light:'cold', what:['light blue walls and an ochre ceiling', 'counter of plywood panels with glass and steel pots', 'juice machine on the fridge with tubs of hummus', 'dark green tables and wooden chairs', 'framed newspaper articles', 'the name in stencil letters on the wall'] } },
  // ---------------------------------------------------------------- Menachem Begin road
  // Fine dining at the foot of Midtown: tall panes of milky glass with thin black joints, glass door in a frame of brushed steel, beside it only a small oak plate with the name cut into it; behind the glass a wall of oak lattice, some fields closed, some open to the light
  hiba:{ he:['היבה'], en:['HIBA Restaurant', 'Hiba'], src:['https://bigsee.eu/hiba-restaurant/', 'https://eatintlv.com/listing/hiba-restaurant/', 'https://odedbenyehuda.co.il/hiba/', 'https://interiordesign.net/projects/hiba-restaurant-fine-dining-by-pitsou-kedem-architects/'], seen:'2026-12-31', sure:'photo', w:6.3,
    skin:['smooth', '#c4c6c3'],
    open:[ { t:'window', x:-1.12, w:3.9, y:.04, h:2.9, frame:'#1c1d1e', grid:[3, 1], film:['#a9b2b0', 0, .74] }, { t:'door', x:1.95, w:1.9, h:2.9, frame:'#b4b7b8', leaf:'glass', double:1 } ],
    sign:{ t:'panel', x:.52, y:1.42, w:.60, h:.24, board:'#b98a5a', ink:'#5d3c22', text:'HIBA', font:'bellefair' }, out:[],
    in:{ floor:['concrete', '#77787a'], wall:'#b08d66', counter:'stone', light:'warm', what:['wall of oak lattice towards the street', 'block of rough black granite as counter', 'ceiling of oak grid', 'round oak tables with woven seats', 'black shelf with blue bowls', 'panels of oak and grey-green plaster'] } },
};
