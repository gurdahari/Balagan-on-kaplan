// Fronts of real places, see docs/orders/real.md and world/places.js. East: Habima, Ben Zion, Marmorek, HaArba'a, Carlebach, HaHashmonaim, Begin, Weizmann
const seats = (x, d, c, k, n = 2) => n < 3 ? [['table', x, d, 0, c], ['chair', x-.6, d, 90, k], ['chair', x+.6, d, -90, k]] : [['table', x, d, 0, c], ['chair', x-.6, d, 90, k], ['chair', x+.6, d, -90, k], ['chair', x, d+.62, 180, k]];
/** painted hop cone and leaf for wall:[['draw', ...]]: x, y = middle of the upper edge, w, h in 0..1 of the picture */
const hop = (x, y, w, h, a = '#8f9a35', b = '#2b2b28') => { const L = []; for (let r = 5; r >= 0; r--) { const v = y-h*(r+1)/6.4, k = w*(r === 0 ? .55 : [0, .9, 1, .86, .62, .34][r])/2, n = r === 5 ? 1 : 2; for (let i = 0; i < n; i++) { const c = x+(n === 1 ? 0 : (i-.5)*k*.95), s = k*(n === 1 ? .8 : .62), d = h/4.2; for (const [q, g, z] of [[b, 1.14, 1], [a, .94, 2]]) L.push([q, c, v-d*.55*g, c+s*g, v+d*.12, c, v+d*.62*g, c-s*g, v+d*.12, z+(5-r)*2]); } } return L; };
const leaf = (x, y, w, h, b, a) => [[b, 1.06, 0], [a, .94, 1]].flatMap(([c, g, z]) => [[-.5, -.35], [0, -.6], [.5, -.35]].map(([u, v]) => [c, x-.02, y, x+w*g*(u*.55-.16), y+h*g*v*.55, x+w*g*u, y+h*g*v*1.5, x+w*g*(u*.55+.16), y+h*g*v*.55, z]));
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
    sign:[ { t:'painted', x:-1.75, y:.75, w:1.5, h:1.5, board:null, ink:'#d9a93a', text:'Peacock', font:'frank' }, { t:'panel', x:.05, y:2.70, w:.70, h:.70, board:'#141416', ink:'#ffffff', logo:'peacock', text:'Peacock' } ],
    out:[ ['hightable', 1.7, .9, 0, '#33221a'], ['stool', 1.2, 1.2, 0, '#33221a'], ['stool', 2.2, 1.2, 0, '#33221a'], ...seats(-1.8, 1.5, '#33221a', '#33221a') ],
    in:{ floor:['tile', '#4a4038'], wall:'#d9a21f', counter:'wood', light:'warm', what:['yellow walls and beams', 'blackboards with the menu', 'globes of milk glass', 'white tiles behind the bar', 'dark wooden tables'] } },
  // Bakery opposite the theatre: white walls, dark polished stone floor, concrete counters, shelves of thin olive metal, tables of yellow-green metal and plywood, wide sliding doors of dark glass to the tables that look at the square; logo black Hebrew letters with vowel points
  lachmanina:{ he:['לחמנינה'], en:['Lachmanina'], src:['https://eatintlv.com/listing/lachmanina-habima/', 'https://www.timeout.com/israel/restaurants/lachmanina', 'https://www.secrettelaviv.com/best/lachmanina-habima'], seen:'2026-12-31', sure:'photo', w:5.9,
    skin:['plaster', '#f0eeea'],
    open:[ { t:'window', x:-1.75, w:2.2, y:.05, h:2.55, frame:'#33373a', grid:[2, 1] }, { t:'door', x:.15, w:1.4, h:2.6, frame:'#33373a', leaf:'glass', double:1 }, { t:'window', x:1.95, w:1.9, y:.05, h:2.55, frame:'#33373a', grid:[2, 1] } ],
    sign:{ t:'letters', x:0, y:2.78, w:2.5, h:.62, board:null, ink:'#101010', logo:'lachmanina', text:'לחמנינה' },
    out:[ ...seats(-2.2, 1.3, '#2d3032', '#8a8f55'), ...seats(2.2, 1.3, '#2d3032', '#8a8f55'), ...seats(-2.2, 3.0, '#2d3032', '#8a8f55') ],
    in:{ floor:['stone', '#3b3632'], wall:'#f2f0ec', counter:'concrete', light:'warm', what:['long counter of light concrete with bread and pastry', 'wall shelves of thin olive metal', 'tables of yellow-green metal with cakes', 'plywood cupboards', 'bare air duct'] } },
  // Israeli craft beers across from the theatre (picture of 2016): wall of brown boards with the heart of the mark cut out of wood, bottles on black shelves up to the ceiling, prices on green wooden slats, thick wooden counter outside, climber on the right, high tables made of planks
  beerbazaar:{ he:['ביר בזאר'], en:['Beerbazaar', 'Beer Bazaar', 'BeerBazaar'], src:['https://cityrattelaviv.wordpress.com/2016/07/18/'], seen:'2026-12-31', sure:'photo', w:3.4,
    skin:['wood', '#6b4428'],
    open:[ { t:'door', x:-1.0, w:.98, h:2.4, frame:'#1b1b1a', leaf:'glass' }, { t:'hatch', x:.52, w:1.72, y:1.06, h:1.30, frame:'#1b1b1a', bar:['wood', .42, '#4a2f1c'] } ],
    sign:{ t:'letters', x:.2, y:2.62, w:2.7, h:.34, board:null, ink:'#e8c67a', logo:'beerbazaar', mono:1, text:'BEERBAZAAR' }, lamps:[ ['string', -1.6, 2.92, 1.6, .9] ],
    wall:[ ['vine', 1.56, 1.1, .30, 2.0], ...[0,1,2,3].map(i => ['poster', -.38+.02*(i%2), 1.30+i*.24, .22, .17, '#2f5a45']) ],
    out:[ ['hightable', .9, 1.6, 0, '#5a3820'], ['stool', .4, 1.6, 0, '#b98a4c'], ['stool', 1.4, 1.6, 0, '#4f8f8a'], ['hightable', -1.4, 2.9, 0, '#5a3820'], ['stool', -1.9, 2.9, 0, '#b98a4c'], ['stool', -.9, 2.9, 0, '#b98a4c'], ['hightable', 1.4, 3.1, 0, '#5a3820'], ['stool', .9, 3.1, 0, '#4f8f8a'], ['stool', 1.9, 3.1, 0, '#b98a4c'] ],
    in:{ floor:['concrete', '#6a655d'], wall:'#6b4428', counter:'wood', light:'warm', what:['shelves with a hundred kinds of Israeli beer', 'fridge with bottles', 'green slats with the prices', 'crates and barrels'] } },
  // Bar named after the actress, across from the theatre: seen are the terrace and the bar, not the board: dark canopy with amber glass lamps on cords, palms in tubs, worn black wooden bar chairs, heaters, reddish light; inside cream walls, dark wooden bar with a pipe of fourteen taps, bottles to the ceiling
  robina:{ he:['רובינא', 'רובינה'], en:['Robina'], src:['https://cityrattelaviv.wordpress.com/2025/12/29/peacock/', 'https://cityrattelaviv.wordpress.com/2015/12/03/', 'https://robina.co.il/'], seen:'2026-12-31', sure:'photo', w:6.8,
    skin:['smooth', '#5b1620'], base:['#3c0f16', .4],
    open:[ { t:'window', x:-1.9, w:2.5, y:.5, h:2.0, frame:'#1d1513', grid:[3, 1], fold:1 }, { t:'door', x:.05, w:1.2, h:2.5, frame:'#1d1513', leaf:'glass', double:1 }, { t:'window', x:2.0, w:2.5, y:.5, h:2.0, frame:'#1d1513', grid:[3, 1], fold:1 } ],
    sign:{ t:'letters', x:0, y:2.98, w:2.1, h:.46, board:null, ink:'#efe4cf', logo:'robina', text:'Robina', font:'solitreo' }, awning:{ t:'drop', x:0, w:6.7, y:2.92, d:2.0, c:'#241d1b' },
    lamps:[ ['paper', -2.6, 2.28, .22, '#d98a35'], ['paper', -1.5, 2.20, .22, '#d98a35'], ['paper', 1.5, 2.28, .22, '#d98a35'], ['paper', 2.6, 2.20, .22, '#d98a35'] ],
    out:[ ['planter', -3.3, 1.2], ['planter', 3.3, 1.2], ['hightable', -1.9, 1.3, 0, '#3a2a20'], ['stool', -2.4, 1.3, 0, '#1b1715'], ['stool', -1.4, 1.3, 0, '#1b1715'], ['hightable', 1.9, 1.3, 0, '#3a2a20'], ['stool', 1.4, 1.3, 0, '#1b1715'], ['stool', 2.4, 1.3, 0, '#1b1715'], ['hightable', -1.9, 3.3, 0, '#3a2a20'], ['stool', -2.4, 3.3, 0, '#1b1715'], ['stool', -1.4, 3.3, 0, '#1b1715'], ['hightable', 1.9, 3.3, 0, '#3a2a20'], ['stool', 1.4, 3.3, 0, '#1b1715'], ['stool', 2.4, 3.3, 0, '#1b1715'], ['heater', 0, 3.4] ],
    in:{ floor:['tile', '#6a4a3a'], wall:'#e3d6bd', counter:'wood', light:'warm', what:['dark wooden bar with a steel pipe of fourteen taps', 'shelves with bottles up to the ceiling', 'small framed pictures', 'bulbs over the bar'] } },
  // House of the painter and film maker Joseph Bau: rough sand-coloured plaster, window with a broad pale sill between brown louvred shutters, titles of his books and films as painted boards on the shutters, yellow room full of posters behind it, banner beside it. The door was not in the picture
  joseph_bau:{ he:['בית יוסף באו'], en:['Joseph Bau House', 'Joseph Bau House Museum'], src:['https://www.enjoyingisrael.com/attractions/29766/joseph-bau-house', 'https://www.josephbau.org/en/home/'], seen:'2026-12-31', sure:'photo', w:7.0,
    skin:['rough', '#cdb78f'], base:null,
    open:[ { t:'window', x:-.9, w:1.35, y:.98, h:1.72, frame:'#5a2a1e' }, { t:'door', x:2.45, w:1.0, h:2.3, frame:'#5a2a1e', leaf:'wood', lc:'#6b3324' } ],
    trim:[ [-2.42, .98, -1.62, 2.70, .05, 'ribbed', '#7a3a2a'], [-.18, .98, .62, 2.70, .05, 'ribbed', '#7a3a2a'], [-2.6, .84, .8, .98, .14, 'stone', '#ded8ca'] ],
    sign:[ { t:'panel', x:-2.02, y:1.86, w:.66, h:.50, board:'#efeae0', ink:'#1b1b1b', text:'יוסף באו' }, { t:'panel', x:-2.02, y:1.12, w:.66, h:.48, board:'#1d2740', ink:'#f2efe6', text:['שנות', 'תרצ״ח'] }, { t:'panel', x:.22, y:1.86, w:.66, h:.52, board:'#efe9dc', ink:'#c8281c', text:['ברית', 'מלה'] }, { t:'panel', x:.22, y:1.12, w:.66, h:.48, board:'#2f6fae', ink:'#f3d23a', text:'מנגינות' }, { t:'panel', x:1.34, y:.62, w:.78, h:1.85, board:'#f4f2ee', ink:'#b5261c', text:['בית', 'יוסף באו', 'Joseph', 'Bau\'s House'] } ], out:[],
    in:{ floor:['tile', '#8c8577'], wall:'#e2c65a', counter:'wood', light:'warm', what:['yellow walls covered with film titles and posters', 'wooden shelves with books', 'home-made film projector and camera', 'desk of the painter'] } },
  // Cocktail bar in the lobby of the hotel Berdichevsky: ground floor of dark grey steel with tall panes under sand-coloured plaster, narrow scalloped black awning, above it a steel beam with golden letters, barn lamps on arms. No sign of the bar itself is to be seen
  bellboy:{ he:['בלבוי'], en:['Bellboy'], src:['https://www.hotelbtlv.co.il/en/', 'https://www.hotelbtlv.co.il/en/bellboy-bar/', 'https://www.timeout.com/israel/bars/bellboy'], seen:'2026-12-31', sure:'photo', w:3.9,
    skin:['metal', '#33363a'],
    open:[ { t:'window', x:-.98, w:1.7, y:.42, h:1.90, frame:'#26282b' }, { t:'door', x:.92, w:1.62, h:2.32, frame:'#26282b', leaf:'glass', double:1 } ],
    sign:{ t:'letters', x:0, y:2.50, w:3.7, h:.36, board:'#2c2e31', ink:'#e0b545', text:'HOTEL BERDICHEVSKY' }, awning:{ t:'drop', x:0, w:3.86, y:2.46, d:.6, c:'#1c1d1f' }, lamps:[ ['goose', -1.55, 2.30], ['goose', 1.75, 2.30] ],
    in:{ floor:['wood', '#5a3a22'], wall:'#3a2b22', counter:'wood', light:'warm', what:['bar of carved dark wood with a marble top', 'row of bare bulbs', 'round stools with green velvet', 'gold-green pressed ceiling', 'old telephone, brass still and jars', 'oil paintings and heavy curtains'] } },
  butler:{ he:['באטלר'], en:['Butler'], src:['https://www.hotelbtlv.co.il/en/', 'https://www.timeout.com/israel/bars/bellboy'], seen:'2026-12-31', sure:'text', w:3.9,
    skin:['metal', '#33363a'],
    open:[ { t:'window', x:-.70, w:2.3, y:.42, h:2.0, frame:'#26282b', grid:[2, 1], cur:'#5a1f24' }, { t:'door', x:1.22, w:.98, h:2.42, frame:'#26282b', leaf:'metal', lc:'#26282b' } ],
    sign:{ t:'none' }, awning:{ t:'drop', x:0, w:3.86, y:2.80, d:.7, c:'#1c1d1f' }, lamps:[ ['goose', 0, 2.46] ],
    in:{ floor:['wood', '#5a3a22'], wall:'#31403a', counter:'wood', light:'warm', what:['a dozen seats at one small bar', 'gold-green wallpaper with leaves', 'leather stools with brass nails'] } },
  // The branch at the square: only its place and its mark are sure, sign as on HaArba'a
  tony_vespa_rothschild:{ he:['טוני וספה', 'טוני וספה פיצה'], en:['Tony Vespa'], at:[-645, -142], src:['https://eatintlv.com/listing/tony-vespa-rothschild/'], seen:'2026-12-31', sure:'trade', w:4.0,
    skin:['metal', '#a9adad'],
    open:[ { t:'window', x:-.85, w:2.0, y:.05, h:2.6, frame:'#b7bbbb', grid:[2, 1] }, { t:'door', x:1.05, w:1.3, h:2.65, frame:'#b7bbbb', leaf:'glass' } ],
    sign:{ t:'box', x:0, y:2.62, w:2.5, h:.78, board:'#f6f5f0', ink:'#4a4a38', logo:'tony_vespa', text:'Tony Vespa' },
    out:[ ['hightable', -1.0, .9, 0, '#6b6f70'], ['stool', -1.5, .9, 0, '#c08a4c'], ['stool', -.5, .9, 0, '#c08a4c'] ],
    in:{ floor:['wood', '#7b5a3c'], wall:'#d8c9a8', counter:'wood', light:'warm', what:['trays with square pizza behind glass', 'bar shelf along the window with wooden stools', 'red fridge with drinks'] } },
  // ---------------------------------------------------------------- HaArba'a
  // Square pizza by the slice in the passage of the towers: silver aluminium glazing from the floor to the canopy with a row of upper lights, white light box over the middle with the olive pill logo; bar shelf with stools behind the glass on the left, weathered grey-green steel column, two leaves of the door on the right, red fridge with drinks
  tony_vespa:{ he:['טוני וספה', 'טוני וספה פיצה'], en:['Tony Vespa'], at:[-252, -273], src:['https://eatintlv.com/listing/tony-vespa-haarbaa/', 'https://eatintlv.com/listing/tony-vespa-rothschild/'], seen:'2026-12-31', sure:'photo', w:6.2,
    skin:['metal', '#a9adad'],
    open:[ { t:'window', x:-1.75, w:2.6, y:.05, h:2.9, frame:'#b7bbbb', grid:[2, 1] }, { t:'window', x:-.05, w:.72, y:.05, h:2.9, frame:'#b7bbbb' }, { t:'door', x:.92, w:1.1, h:2.95, frame:'#b7bbbb', leaf:'glass' }, { t:'window', x:2.25, w:1.4, y:.05, h:2.9, frame:'#b7bbbb' } ],
    sign:{ t:'box', x:.35, y:2.62, w:2.5, h:.78, board:'#f6f5f0', ink:'#4a4a38', logo:'tony_vespa', text:'Tony Vespa' },
    out:[ ['table', -2.0, 1.2, 0, '#6b6f70'], ['stool', -2.6, 1.2, 0, '#c08a4c'], ['stool', -1.4, 1.2, 0, '#c08a4c'] ],
    in:{ floor:['wood', '#7b5a3c'], wall:'#d8c9a8', counter:'wood', light:'warm', what:['trays with square pizza behind glass', 'bar shelf along the window with wooden stools', 'red fridge with drinks', 'posters and frames on the wall', 'weathered steel column'] } },
  // Brewery on the inner square (Givon): bare grey concrete, black window frames, long dark grey cloth with a white edge, upright light box with the name on a pillar; the bar opens to the square under a steel shutter and a black board "Fine ales and soul food", over it a lit row of beer cards in yellow, pink and blue, below it a black studded counter; rows of honey-coloured stools at dark wooden tables
  schnitt:{ he:['שניט'], en:['Schnitt'], src:['https://cityrattelaviv.wordpress.com/2023/08/15/schnitt-lauter/', 'https://www.secrettelaviv.com/best/tags/bars-and-clubs/schnitt-brewing-company-tel-aviv', 'https://schnitt.co.il/'], seen:'2026-12-31', sure:'photo', w:3.0,
    skin:['concrete', '#8f8a80'], base:null,
    open:[ { t:'door', x:-.62, w:.84, h:2.34, frame:'#121314', leaf:'glass' }, { t:'hatch', x:.66, w:1.56, y:1.04, h:1.30, frame:'#121314', bar:['wood', .30, '#1b1b1b'], roll:.10, rc:'#8d9092' } ],
    trim:[ [-.12, .02, 1.45, 1.0, .05, 'ribbed', '#141414'], ...['#f4d646', '#f0a7c4', '#f6b23c', '#8fc7e6', '#bfe08a', '#f4d646', '#f2efe2'].map((c, i) => [-.10+i*.22, 2.02, .10+i*.22, 2.20, .03, 'paint', c]) ],
    sign:[ { t:'box', x:.66, y:2.42, w:1.72, h:.32, board:'#141414', ink:'#f4f1e8', text:'FINE ALES AND SOUL FOOD', font:'amatic' }, { t:'box', x:-1.26, y:1.50, w:.36, h:.56, board:'#f0dc98', ink:'#22281c', logo:'schnitt', text:'SCHNITT' } ],
    awning:{ t:'drop', x:0, w:2.96, y:3.12, d:1.6, c:'#4b4c4e' }, lamps:[ ['string', -1.45, 2.80, 1.45, .8] ],
    out:[ ['hightable', 1.0, 1.7, 0, '#3f2c1e'], ['stool', .5, 1.7, 0, '#d8922e'], ['stool', 1.5, 1.7, 0, '#d8922e'], ['table', -.6, 3.0, 0, '#3f2c1e', 'long'], ['stool', -.95, 3.66, 0, '#d8922e'], ['stool', -.25, 3.66, 0, '#d8922e'], ['stool', -.95, 2.34, 0, '#d8922e'], ['stool', -.25, 2.34, 0, '#d8922e'], ['hightable', 1.6, 3.3, 0, '#3f2c1e'], ['stool', 1.1, 3.3, 0, '#d8922e'], ['stool', 2.1, 3.3, 0, '#d8922e'], ['hightable', -2.6, 3.4, 0, '#3f2c1e'], ['stool', -3.1, 3.4, 0, '#d8922e'], ['stool', -2.1, 3.4, 0, '#d8922e'] ],
    in:{ floor:['concrete', '#5c5a56'], wall:'#1d1c1b', counter:'#1b1b1b', light:'warm', what:['row of taps on a black wall', 'blue screen with the beers', 'lit cards in yellow and pink', 'bulbs on black arms', 'wooden tables with benches'] } },
  // Beer bar at the corner of the square: cream wall painted with olive green hops and leaves in black line, blue base with the white can of the logo, window with a wooden shelf in a black steel frame; bar open to the square under a turquoise cloth, blue school chairs along the wall, high metal stools in white and yellow
  lauter:{ he:['לאוטר'], en:['Lauter'], src:['https://cityrattelaviv.wordpress.com/2023/08/15/schnitt-lauter/', 'https://www.timeout.com/israel/bars/beer-lovers-pay-attention-weve-found-your-new-home'], seen:'2026-12-31', sure:'photo', w:3.1,
    skin:['smooth', '#e6e1d0'], base:['#2759a5', 1.28, 'paint'],
    open:[ { t:'door', x:.64, w:1.66, h:2.46, frame:'#16181a', leaf:'none', roll:.10, rc:'#17191b' } ],
    sign:{ t:'panel', x:-.88, y:.34, w:1.22, h:.70, board:'#f1f1ec', ink:'#2759a5', logo:'lauter', text:'LAUTER', font:'suez' }, awning:{ t:'drop', x:.6, w:1.9, y:2.94, d:1.5, c:'#1f9db0' },
    wall:[ ['draw', -.88, 1.34, 1.24, 1.5, '', [...leaf(.62, .98, .42, .46, '#2b2b28', '#e6e1d0'), ...hop(.26, .60, .20, .36), ...hop(.62, .42, .22, .40), ...hop(.40, .30, .18, .32)]] ],
    out:[ ...[-1.2, -2.3].flatMap(x => [['table', x, .75, 0, '#3f2c1e'], ['chair', x-.55, .75, 90, '#3f6fb8'], ['chair', x+.55, .75, -90, '#3f6fb8']]), ['hightable', 1.5, 2.4, 0, '#3f2c1e'], ['stool', 1.0, 2.4, 0, '#f2f2ee'], ['stool', 2.0, 2.4, 0, '#e8b61c'], ['hightable', -.6, 2.7, 0, '#3f2c1e'], ['stool', -1.1, 2.7, 0, '#e8b61c'], ['stool', -.1, 2.7, 0, '#f2f2ee'], ['umbrella', -2.4, 3.2, 0, '#d9d0bd'] ],
    in:{ floor:['concrete', '#5a5856'], wall:'#2a2624', counter:'wood', light:'warm', what:['sixteen taps on a dark wall', 'fridges with bottles and cans', 'lit shelves with glasses', 'wooden shelf along the window'] } },
  // English pub with some fifty taps: seen are the rooms and the two marks of the house, the front is made in their manner: dark wood, sand-coloured brick
  porter:{ he:['פורטר אנד סאנס'], en:['Porter & Sons'], src:['https://eatintlv.com/listing/porter-and-sons/', 'https://porterandsons.co.il/', 'https://schnitt.co.il/'], seen:'2026-12-31', sure:'trade', w:6.2,
    skin:['brick', '#b89a72'], base:['#2b1d15', .55, 'smooth'],
    open:[ { t:'window', x:-1.9, w:2.1, y:.72, h:1.82, frame:'#2b1d15', grid:[3, 1], tr:.42 }, { t:'door', x:0, w:1.3, h:2.54, frame:'#2b1d15', leaf:'wood', lc:'#3a261a', double:1 }, { t:'window', x:1.9, w:2.1, y:.72, h:1.82, frame:'#2b1d15', grid:[3, 1], tr:.42 } ],
    sign:{ t:'box', x:0, y:2.66, w:4.2, h:.66, board:'#1c1512', ink:'#e9dcc3', logo:'porter_sons', text:'PORTER & SONS' }, lamps:[ ['goose', -1.6, 3.34], ['goose', 0, 3.34], ['goose', 1.6, 3.34] ],
    out:[ ['hightable', -1.9, 1.0, 0, '#3a261a'], ['stool', -2.4, 1.0, 0, '#3a261a'], ['stool', -1.4, 1.0, 0, '#3a261a'], ['barrel', 1.2, .5], ['hightable', 2.2, 1.0, 0, '#3a261a'], ['stool', 1.7, 1.0, 0, '#3a261a'], ['stool', 2.7, 1.0, 0, '#3a261a'] ],
    in:{ floor:['wood', '#5a3d28'], wall:'#b89a72', counter:'wood', light:'warm', what:['wall of sand-coloured brick with fifty black tap handles in a brass rail', 'blackboards with the beers', 'very long dark bar', 'globes of milk glass'] } },
  // Corner of the arcade at the Cinematheque: white painted concrete pillars, between them red boards with the name in white letters (every second one was an advert), dark shop windows behind, red upright strip with the name at the corner of the glass
  dabush:{ he:['דבוש', 'דבוש שווארמה'], en:['Dabush'], at:[-308, -278, 90], src:['https://eatintlv.com/listing/dabush-carlebach/'], seen:'2026-12-31', sure:'photo', w:6.5,
    skin:['smooth', '#ecebe6'],
    open:[ { t:'window', x:-2.05, w:1.55, y:.22, h:2.26, frame:'#17181a' }, { t:'door', x:-.72, w:1.02, h:2.48, frame:'#17181a', leaf:'glass' }, { t:'window', x:1.52, w:2.62, y:.22, h:2.26, frame:'#17181a', grid:[2, 1] } ],
    trim:[ [-3.25, 0, -2.86, 3.3, .30, 'smooth', '#f0efea'], [-.19, 0, .19, 3.3, .30, 'smooth', '#f0efea'], [2.86, 0, 3.25, 3.3, .30, 'smooth', '#f0efea'] ],
    sign:[ { t:'box', x:-1.52, y:2.56, w:2.62, h:.70, board:'#d8261c', ink:'#ffffff', text:'דבוש', font:'secular' }, { t:'box', x:1.52, y:2.56, w:2.62, h:.70, board:'#d8261c', ink:'#ffffff', logo:'dabush', text:'DABUSH' }, { t:'panel', x:.40, y:.45, w:.30, h:1.80, board:'#d8261c', ink:'#ffffff', text:['D','A','B','U','S','H'] } ],
    in:{ floor:['stone', '#cfc6b4'], wall:'#efece4', counter:'steel', light:'cold', what:['two spits with shawarma behind the counter', 'salads in steel trays', 'wooden bar along the window with stools', 'white tiles'] } },
  // Large Asian kitchen: dark steel front with tall panes over a dark parapet and a pair of glass doors, silver factory lamps, plank wall with a hanging garden, long tables with benches
  minna_tomei:{ he:['מינה טומיי', 'מינה טומיי מרקט'], en:['Minna Tomei', 'Minna Tomei Market'], src:['https://eatintlv.com/listing/minna-tomei/', 'https://www.minna-tomei.co.il/en/'], seen:'2026-12-31', sure:'photo', w:6.4,
    skin:['metal', '#2a2725'],
    open:[ { t:'window', x:-1.72, w:2.8, y:.88, h:1.84, frame:'#1f1d1b', grid:[2, 1] }, { t:'door', x:.62, w:1.55, h:2.72, frame:'#c9b38c', leaf:'glass', double:1 }, { t:'window', x:2.28, w:1.55, y:.88, h:1.84, frame:'#1f1d1b' } ],
    sign:{ t:'panel', x:.62, y:2.80, w:1.5, h:.66, board:'#ffffff', ink:'#1a1a1a', logo:'minna_tomei_market', text:'minna tomei' }, lamps:[ ['pendant', -2.3, 2.2, '#c9cbc8', -.7], ['pendant', -1.1, 2.2, '#c9cbc8', -.7], ['pendant', 2.3, 2.2, '#c9cbc8', -.7] ],
    in:{ floor:['concrete', '#5b554d'], wall:'#8a6844', counter:'wood', light:'warm', what:['wall of old planks with a hanging garden of ferns', 'open kitchen with black and white diamond tiles', 'long wooden tables with benches', 'big silver factory lamps', 'black ceiling with wooden battens'] } },
  // Japanese street bar: kitchen and bar behind a frame of dark wooden posts, under a slope of wooden beams with rows of cream paper lanterns (black and red letters); red lanterns and lamps with red shades inside, bottles on hanging shelves
  oban_koban:{ he:['אובן קובן'], en:['Oban Koban'], src:['https://www.obankoban.co.il/', 'https://eatintlv.com/listing/oban-koban/', 'https://www.israel.com/he/businesses/tel-aviv/restaurants/oban-koban'], seen:'2026-12-31', sure:'photo', w:6.7,
    skin:['wood', '#33241a'], base:['#1d1713', .4],
    open:[ { t:'window', x:-2.05, w:2.2, y:.95, h:1.65, frame:'#3a281c', grid:[2, 1] }, { t:'door', x:-.2, w:1.2, h:2.6, frame:'#3a281c', leaf:'glass' }, { t:'window', x:1.95, w:2.5, y:.95, h:1.65, frame:'#3a281c', grid:[3, 1], fold:1 } ],
    sign:{ t:'letters', x:-.2, y:2.78, w:1.9, h:.34, board:null, ink:'#f3ead6', text:'OBAN KOBAN', font:'varela' }, blade:{ x:.62, y:1.55, w:.52, h:.72, board:'#de572a', logo:'oban_koban', text:'OBAN KOBAN' },
    lamps:[ ['paper', -3.00, 2.62, .36, '#e3b878'], ['paper', -2.62, 2.62, .36, '#e3b878'], ['paper', -2.24, 2.62, .36, '#e3b878'], ['paper', -1.86, 2.62, .36, '#e3b878'], ['paper', 1.00, 2.62, .36, '#e3b878'], ['paper', 1.38, 2.62, .36, '#e3b878'], ['paper', 1.76, 2.62, .36, '#e3b878'], ['paper', 2.14, 2.62, .36, '#e3b878'], ['paper', 2.52, 2.62, .36, '#e3b878'], ['paper', 2.90, 2.62, .36, '#e3b878'] ],
    out:[ ...seats(-2.2, 1.2, '#33241a', '#33241a'), ...seats(2.1, 1.2, '#33241a', '#33241a') ],
    in:{ floor:['tile', '#3a3633'], wall:'#4a3526', counter:'wood', light:'warm', what:['rows of paper lanterns under sloping beams', 'open kitchen behind glass', 'bottles on hanging shelves', 'lamps with red shades', 'wall full of Japanese pictures and prints'] } },
  // The big noodle house at the Landmark: black steel frames with tall panes from floor to lintel, black sign with the thin white letters, fluorescent tubes, black and white enamel lamps, concrete pillars; which of the branches the pictures show is not said
  giraffe:{ he:['ג\'ירף', 'ג׳ירף'], en:['Giraffe'], src:['https://www.giraffe.co.il/'], seen:'2026-12-31', sure:'photo', w:6.4,
    skin:['concrete', '#8d8a84'],
    open:[ { t:'window', x:-1.95, w:2.3, y:.04, h:2.66, frame:'#141414', grid:[2, 1] }, { t:'door', x:.02, w:1.5, h:2.7, frame:'#141414', leaf:'glass', double:1 }, { t:'window', x:1.98, w:2.3, y:.04, h:2.66, frame:'#141414', grid:[2, 1] } ],
    sign:{ t:'box', x:0, y:2.80, w:2.3, h:.62, board:'#101010', ink:'#ffffff', logo:'giraffe', text:'GIRAFFE' },
    lamps:[ ['pendant', -2.0, 2.15, '#151515', -.8], ['pendant', 2.0, 2.15, '#e9e7e0', -.8] ],
    out:[ ...seats(-2.1, 1.1, '#5b3a22', '#1a1a1a'), ...seats(2.1, 1.1, '#5b3a22', '#1a1a1a'), ...seats(-2.1, 3.2, '#5b3a22', '#1a1a1a'), ...seats(2.1, 3.2, '#5b3a22', '#1a1a1a') ],
    in:{ floor:['concrete', '#4c4a47'], wall:'#6d6a64', counter:'steel', light:'warm', what:['open kitchen, cooks with white paper caps', 'shelves full of bottles', 'long wooden tables', 'black enamel lamps and fluorescent tubes', 'bare concrete pillars'] } },
  // ---------------------------------------------------------------- Carlebach
  // Hummus from Galilee: open to the street, light blue walls, ochre ceiling, the name in black stencil letters, Hebrew and Arabic, with blue strokes; blue plastered pillar with the menu, long wooden tables with red plastic chairs on the pavement
  abu_adham:{ he:['אבו אדהם', 'חומוס אבו אדהם'], en:['Abu Adham', 'Hummus Abu Adham'], src:['https://eatintlv.com/listing/abu-adham/', 'https://humus101.com/24'], seen:'2026-12-31', sure:'photo', w:3.3,
    skin:['plaster', '#4b7592'],
    open:[ { t:'door', x:0, w:2.5, h:2.7, frame:'#8a8f92', leaf:'none' } ],
    sign:{ t:'panel', x:0, y:2.74, w:3.0, h:.80, board:'#f0fbff', ink:'#15181a', logo:'hummus_abu_adham', text:'חומוס אבו-אדהם' },
    wall:[ ['menu', -1.48, 1.35, .26, .5, '#f2f2ee'] ],
    out:[ ...seats(-1.50, 0.90, '#b07a3f', '#c81f1f'), ...seats(-1.30, 3.60, '#b07a3f', '#c81f1f'), ...seats(1.30, 3.60, '#b07a3f', '#c81f1f'), ...seats(-3.20, 3.60, '#b07a3f', '#c81f1f') ],
    in:{ floor:['tile', '#a5a49d'], wall:'#a9cbd8', counter:'wood', light:'cold', what:['light blue walls and an ochre ceiling', 'counter of plywood panels with glass and steel pots', 'juice machine on the fridge with tubs of hummus', 'dark green tables and wooden chairs', 'framed newspaper articles', 'the name in stencil letters on the wall'] } },
  // ---------------------------------------------------------------- HaHashmonaim
  // Bakery: the room of the house is seen, the front follows the branch on Dizengoff: white plaster, light wooden frames, red board with the white name in a dotted border; long wooden counter with red tills, dark green wall with white writing, steel shelves of bread
  lehamim:{ he:['מאפיית לחמים', 'לחמים'], en:['Lehamim'], at:[-170, -332], src:['https://eatintlv.com/listing/lehamim/', 'https://www.lehamim.co.il/'], seen:'2026-12-31', sure:'text', w:6.5,
    skin:['rough', '#f1efea'],
    open:[ { t:'window', x:-1.75, w:2.6, y:.5, h:2.08, frame:'#c39a68', grid:[2, 1] }, { t:'door', x:.45, w:1.2, h:2.58, frame:'#c39a68', leaf:'glass' }, { t:'window', x:2.15, w:1.7, y:.5, h:2.08, frame:'#c39a68' } ],
    sign:{ t:'box', x:0, y:2.74, w:3.1, h:.60, board:'#c4271f', ink:'#ffffff', logo:'lehamim', text:'מאפיית לחמים' },
    out:[ ['bench', -1.8, .5, 0, '#c39a68'], ['crate', 2.3, .5] ],
    in:{ floor:['concrete', '#b9b5ac'], wall:'#2f5a4c', counter:'wood', light:'warm', what:['dark green wall with the prices in white', 'steel shelves with loaves', 'counter of plywood with a steel top and red tills', 'white pillar with the name and a wheat ear in relief', 'bottles of oil in wire baskets'] } },
  // ---------------------------------------------------------------- Menachem Begin road
  // Fine dining at the foot of Midtown: tall panes of milky glass with thin black joints, glass door in a frame of brushed steel, beside it only a small oak plate with the name cut into it; behind the glass a wall of oak lattice, some fields closed, some open to the light
  hiba:{ he:['היבה'], en:['HIBA Restaurant', 'Hiba'], src:['https://bigsee.eu/hiba-restaurant/', 'https://eatintlv.com/listing/hiba-restaurant/', 'https://odedbenyehuda.co.il/hiba/', 'https://interiordesign.net/projects/hiba-restaurant-fine-dining-by-pitsou-kedem-architects/'], seen:'2026-12-31', sure:'photo', w:6.3,
    skin:['smooth', '#c4c6c3'],
    open:[ { t:'window', x:-1.12, w:3.9, y:.04, h:2.9, frame:'#1c1d1e', grid:[3, 1], film:['#a9b2b0', 0, .74] }, { t:'door', x:1.95, w:1.9, h:2.9, frame:'#b4b7b8', leaf:'glass', double:1 } ],
    sign:{ t:'panel', x:.52, y:1.42, w:.60, h:.24, board:'#b98a5a', ink:'#5d3c22', text:'HIBA', font:'bellefair' }, out:[],
    in:{ floor:['concrete', '#77787a'], wall:'#b08d66', counter:'stone', light:'warm', what:['wall of oak lattice towards the street', 'block of rough black granite as counter', 'ceiling of oak grid', 'round oak tables with woven seats', 'black shelf with blue bowls', 'panels of oak and grey-green plaster'] } },
};
