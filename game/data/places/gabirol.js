// Ibn Gabirol from Marmorek to Gan Ha'ir: fronts of real places after pictures of the real ones, see docs/orders/real.md and world/places.js
/** a table for two: x along the wall, z metres from it, colour of the top, colour and kind of the chairs */
const table = (x, z, top, c, k) => [['table', x, z, 0, top], ['chair', x-.60, z, 90, c, k], ['chair', x+.60, z, -90, c, k]];
export default {
  // Ibn Gabirol 22, under the white arcade. Left a wall of black steel windows, WE LIKE YOU, TOO by hand all over the black panes above, steak and chips in Hebrew all over the glass below, the kitchen between them; right the window where one orders,
  // black boards above it. The black canvas at the street is written over too, warm bulbs under it, wire lamps in the arcade, school chairs of brown plywood close together
  gdb:{ he:['GDB'], en:['GDB', 'GDB Burger'], src:['https://wlyt.co.il/ (group of the place: front at dusk, logo)', 'https://eatintlv.com/listing/gdb/ (seen from the kitchen)', 'https://www.atly.com/location/GDB.md'], seen:'2022-09', sure:'photo', w:3.7, arc:1,
    skin:['paint', '#e2dccf'], base:['#8f8a80', .10], trim:[ [-1.80, .02, .98, 1.02, .03, 'paint', '#131415'] ],
    open:[ { t:'hatch', x:-.41, w:2.62, y:1.04, h:1.18, frame:'#0d0d0e', bar:['steel', .34] }, { t:'door', x:1.40, w:.74, h:2.26, frame:'#0d0d0e', leaf:'metal' } ],
    sign:[ { t:'box', x:-1.36, y:2.32, w:.74, h:.74, board:'#121315', ink:'#ffffff', logo:'gdb', text:'GDB', font:'suez' }, { t:'panel', x:.16, y:2.32, w:2.16, h:.66, board:'#1a1f21', ink:'#e6eaea', font:'gveret', text:['CLASSIC BURGER · CLASSIC MEAL', "BUTCHER'S SPECIALS", 'FRIES'] } ],
    awning:{ t:'drop', x:0, w:3.7, y:3.30, d:1.5, c:'#141517', rows:'WE LIKE YOU, TOO', ink:'#f1efe8' }, lamps:[ ['string', -1.8, 2.92, 1.8, 1.38], ['pendant', -.4, 2.95, '#6e4a38', .95] ],
    side:{ w:4.0, arc:1, open:[ { t:'window', x:0, w:3.6, y:.16, h:.88, grid:[3, 1], frame:'#0d0d0e' }, { t:'window', x:0, w:3.6, y:1.05, h:1.16, grid:[3, 1], frame:'#0d0d0e' }, { t:'window', x:0, w:3.6, y:2.22, h:.80, grid:[3, 1], frame:'#0d0d0e', film:['#15171a', 0, 1] } ],
      sign:[ { t:'painted', glass:1, x:0, y:2.28, w:3.44, h:.68, board:null, ink:'#efeee8', text:'WE LIKE YOU, TOO', font:'amatic', repeat:.15 }, { t:'painted', glass:1, x:0, y:.22, w:3.44, h:.74, board:null, ink:'#efeee8', text:"סטייק וצ'יפס", repeat:.2 } ],
      awning:{ t:'drop', x:0, w:4.0, y:3.30, d:1.5, c:'#141517', rows:'WE LIKE YOU, TOO', ink:'#f1efe8' }, lamps:[ ['string', -1.9, 2.92, 1.9, 1.38], ['pendant', -1.0, 2.95, '#6e4a38', .95], ['pendant', 1.0, 2.95, '#6e4a38', .95] ] },
    out:[ ...table(-5.3, .95, '#26201c', '#4a2f22'), ...table(-3.6, .95, '#26201c', '#4a2f22'), ...table(-6.0, 3.1, '#7a5236', '#4a2f22'), ...table(-4.35, 3.1, '#26201c', '#4a2f22'), ...table(-2.7, 3.1, '#26201c', '#4a2f22'), ...table(-1.05, 3.1, '#7a5236', '#4a2f22'), ...table(.9, 3.15, '#26201c', '#4a2f22') ],
    in:{ floor:['tile', '#55585a'], wall:'#e4e8e6', counter:'steel', light:'warm', what:['open kitchen', 'white tiles', 'menu written on glass', 'steel trays'] } },
  // Ibn Gabirol 23: grey wall with the name in moss green, a beam of dark wood around one wide opening, glass leaves folded away to the left, tomatoes on the counter at the right
  miznon:{ he:['המזנון', 'מזנון'], en:['Miznon', 'HaMiznon'], at:[-431, 111], src:['https://www.gillespudlowski.com/165059/', 'https://www.gillespudlowski.com/371549/', 'https://eatintlv.com/listing/miznon-ibn-gabirol/'], seen:'2024', sure:'photo', w:7.0, arc:1,
    skin:['concrete', '#b4b9b4'],
    open:[ { t:'window', x:-2.95, w:.62, y:.03, h:2.42, fold:1, frame:'#7f9a8c', fw:.03 }, { t:'door', x:-.45, w:4.2, h:2.42, leaf:'none', frame:'#4b3425', fm:'smooth', fw:.10 }, { t:'hatch', x:2.45, w:1.45, y:1.05, h:1.40, frame:'#4b3425', fm:'smooth', fw:.10, bar:['marble', .16, '#aab4ae'] } ],
    sign:[ { t:'painted', x:-1.55, y:2.98, w:1.5, h:.74, board:'#a3a8ab', ink:'#4b6a2b', text:'מזנון', font:'frank' }, { t:'painted', x:2.75, y:2.92, w:.36, h:.34, board:null, ink:'#4b6a2b', text:'23', font:'frank' } ],
    trim:[ [-3.46, 2.46, 3.46, 2.74, .05, 'smooth', '#4b3425'], [1.72, .02, 3.18, 1.03, .03, 'smooth', '#7c4f2a'] ], wall:[ ['pipe', -3.42, 0, .05, 3.3, '#d9dad5'] ],
    lamps:[ ['string', -3.2, 2.9, 3.2, 2.2] ],
    out:[ ...table(-2.7, 3.25, '#e9e6de', '#1c1d1f'), ...table(-1.0, 3.25, '#e9e6de', '#1c1d1f'), ...table(.7, 3.3, '#e9e6de', '#1c1d1f'), ...table(2.5, 3.45, '#e9e6de', '#1c1d1f'), ['crate', 3.1, .40, 0, '#8a6238'] ],
    in:{ floor:['concrete', '#6f6d68'], wall:'#ded8cc', counter:'marble', light:'warm', what:['blackboard over the open kitchen', 'enamel lamps', 'bowls of tomatoes', 'dark green tiles'] } },
  // Ibn Gabirol 26, yard of the ZOA house: pale concrete pillars, cloth in ochre and white hangs in waves over the tables, green table tops, black folding chairs, plants climb above
  achim:{ he:['האחים'], en:['HaAchim', 'Ha\'achim'], at:[-397, 185], src:['https://haachim.co.il/', 'https://www.gillespudlowski.com/ (April 2024)', 'https://food.walla.co.il/item/3450831'], seen:'2024-04', sure:'photo', w:9.0,
    skin:['concrete', '#d8d2c4'],
    open:[ { t:'door', x:0, w:5.2, h:2.75, leaf:'none', frame:'#cbc4b4', fm:'concrete', fw:.22 }, { t:'window', x:-3.55, w:1.5, y:.85, h:1.75, grid:[2, 2], frame:'#a7c39a' }, { t:'window', x:3.55, w:1.5, y:.85, h:1.75, grid:[2, 2], frame:'#a7c39a' } ],
    sign:{ t:'painted', x:-3.5, y:2.78, w:1.3, h:.42, board:null, ink:'#3c3a34', text:'האחים' },
    awning:{ t:'drop', x:0, w:6.0, y:3.25, d:2.4, c:'#d58f2c', stripes:1 }, wall:[ ['vine', -2.75, 2.1, .7, 1.2], ['vine', 2.75, 1.9, .7, 1.4] ],
    lamps:[ ['string', -2.9, 2.9, 0, 1.2], ['string', 0, 2.9, 2.9, 1.2], ['string', -2.9, 2.75, 0, 2.2], ['string', 0, 2.75, 2.9, 2.2] ],
    out:[ ...table(-3.3, 1.5, '#2f5a46', '#17181a'), ...table(3.3, 1.5, '#2f5a46', '#17181a'), ...table(-3.3, 3.2, '#2f5a46', '#17181a'), ...table(-1.5, 3.2, '#2f5a46', '#17181a'), ...table(1.5, 3.2, '#2f5a46', '#17181a'), ...table(3.3, 3.2, '#2f5a46', '#17181a'), ...table(-2.4, 4.9, '#2f5a46', '#17181a'), ...table(-.6, 4.9, '#2f5a46', '#17181a'), ...table(1.2, 4.9, '#2f5a46', '#17181a'), ['umbrella', 3.4, 5.1, 0, '#efe9dc'], ['planter', -4.3, .7], ['planter', 4.3, .7], ['planter', -4.3, 2.4], ['planter', 4.3, 2.4] ],
    in:{ floor:['stone', '#9a8f7c'], wall:'#d9d2c2', counter:'wood', light:'warm', what:['long bar with director chairs', 'steel shelves with bottles and plants', 'black swing lamps'] } },
  // Ibn Gabirol 63: black board with raised cream letters on the white wall of the arcade, black frames, everything glass, a tall lit fridge with cakes beside the door, floor woven of black and white tiles
  siciliana:{ he:['גלידריה סיציליאנית', 'סיציליאנה'], en:['Gelateria Siciliana', 'Siciliana'], at:[-476, 674], src:['https://www.gillespudlowski.com/445158/', 'https://www.gillespudlowski.com/343319/'], seen:'2026-12', sure:'photo', w:5.6, arc:1,
    skin:['paint', '#ece2d0'],
    open:[ { t:'window', x:-1.75, w:1.7, y:.10, h:2.38, frame:'#111112' }, { t:'door', x:-.05, w:1.6, h:2.42, leaf:'glass', double:1, frame:'#111112' }, { t:'window', x:1.72, w:1.7, y:.10, h:2.38, frame:'#111112' } ],
    sign:[ { t:'letters', x:-.15, y:2.58, w:2.05, h:.80, board:'#1d1a1c', ink:'#f3e8d2', text:'SICILIANA', text2:'Gelateria & co.', ink2:'#c9a45c', font:'karantina' }, { t:'painted', glass:1, x:-1.75, y:1.72, w:1.4, h:.22, board:null, ink:'#f2efe6', text:'ALL YOU NEED IS', font:'amatic' } ],
    out:[ ['fridge', 1.75, .36, 0, '#101113'], ...table(-2.05, .85, '#f1ede3', '#efe6cf'), ...table(.9, 5.6, '#f1ede3', '#17181a'), ...table(-.8, 5.6, '#f1ede3', '#efe6cf') ],
    in:{ floor:['tile', '#d9d3c4'], wall:'#e6dfd2', counter:'steel', light:'bright', what:['steel counter with ice cream', 'black column with the names of the kinds', 'spots in the ceiling', 'biscuits under glass'] } }
};
