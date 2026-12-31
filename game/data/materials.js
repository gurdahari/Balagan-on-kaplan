// What houses, windows and street things are made of and how much it takes to break them. Joules, metres, kilograms. One rule for everything: energy of the hit against strength of the material.
// Small hard blows (radius below WIDE): S = work that breaks one cubic metre out (J/m3), skin = thickness of the outer layer, min = joules below which only dust falls,
//   fist foot thing bullet blast = share of the blow that goes into the wall (soft and slow ones hardly any). bit = what breaks off (fx/marks.js, BIT), dust = colour of the cloud.
// Broad ones (nose of a car, lorry, wrecking ball, pressure wave): nose = [scratches, flakes and cracks, bare core, blocks knocked out, hole right through] in J per square metre of the wall.
export const MAT = {
  plaster:{ S:5e6, skin:.022, min:9, fist:.02, foot:.02, thing:.38, bullet:1, blast:.02, col:[.60,.57,.51], bit:'plaster', dust:[.74,.71,.65], nose:[250,2000,7800,24000,52000], name:{ he:'טיח', en:'plaster' } },
  block:{ S:8e6, skin:.03, min:12, fist:.01, foot:.01, thing:.30, bullet:1, blast:.02, col:[.47,.465,.45], bit:'concrete', dust:[.62,.61,.58], nose:[400,2400,7800,24000,52000], name:{ he:'קיר בלוקים', en:'block wall' } },
  concrete:{ S:4.5e7, skin:.03, min:25, fist:.004, foot:.004, thing:.22, bullet:1, blast:.012, col:[.50,.49,.47], bit:'concrete', dust:[.66,.65,.62], nose:[250,9000,30000,2.2e5,9e5], name:{ he:'בטון', en:'concrete' } },
  column:{ S:4.5e7, skin:.03, min:25, fist:.004, foot:.004, thing:.22, bullet:1, blast:.012, col:[.56,.55,.52], bit:'concrete', dust:[.68,.67,.63], nose:[2e3,2.5e4,1.1e5,4.5e5,2.4e6], name:{ he:'עמוד', en:'column' } },
  slab:{ S:4.5e7, skin:.03, min:25, fist:.004, foot:.004, thing:.22, bullet:1, blast:.012, col:[.56,.55,.52], bit:'concrete', dust:[.66,.65,.62], nose:[250,6000,18000,38000,60000], name:{ he:'מרפסת', en:'balcony slab' } },
  stone:{ S:3e7, skin:.03, min:20, fist:.004, foot:.004, thing:.25, bullet:1, blast:.015, col:[.72,.67,.57], bit:'stone', dust:[.80,.76,.67], nose:[300,3000,7000,30000,70000], name:{ he:'חיפוי אבן', en:'stone cladding' } },
  tiles:{ S:1.5e7, skin:.008, min:12, fist:.01, foot:.01, thing:.33, bullet:1, blast:.02, col:[.55,.54,.51], bit:'stone', dust:[.72,.70,.66], nose:[250,1800,6000,26000,55000], name:{ he:'פסיפס', en:'mosaic tiles' } },
  metal:{ S:6e8, skin:.001, min:30, fist:.03, foot:.05, thing:.40, bullet:1, blast:.05, col:[.62,.63,.64], bit:'metal', dust:null, nose:[120,900,5000,20000,40000], name:{ he:'פח', en:'sheet metal' } },
  shutter:{ S:6e8, skin:.001, min:25, fist:.03, foot:.06, thing:.42, bullet:1, blast:.06, col:[.62,.63,.64], bit:'metal', dust:null, nose:[80,500,2500,9000,22000], name:{ he:'תריס גלילה', en:'roller shutter' } },
  wood:{ S:9e6, skin:.04, min:30, fist:.03, foot:.03, thing:.35, bullet:1, blast:.04, col:[.66,.49,.30], bit:'splinter', dust:[.60,.50,.38], nose:[200,1500,5000,14000,20000], name:{ he:'עץ', en:'wood' } },
  plastic:{ S:1.2e7, skin:.003, min:18, fist:.04, foot:.05, thing:.42, bullet:1, blast:.05, col:[.86,.85,.81], bit:'plastic', dust:null, nose:[100,600,2000,6000,9000], name:{ he:'פלסטיק', en:'plastic' } },
};
/** things that hang on a house or stand by themselves: J that bend them, J that take them off or push them over, their mass, what they are made of */
export const PARTS = { awning:[250,1800,28,'metal'], shutter:[2500,75e3,60,'shutter'], front:[900,45e3,140,'metal'], wood:[900,55e3,110,'wood'], rail:[900,6e3,55,'metal'], cooler:[300,2200,36,'metal'], sign:[200,1500,22,'metal'], fence:[4e3,16e3,160,'metal'], wall:[9e3,30e3,900,'block'], kiosk:[9e3,34e3,700,'metal'] };
/** what stands at the edge of a plot, by the kinds of world/ground.js: 0 garden wall of blocks, 1 the same with a hedge, 2 railing on a low wall, 3 hedge, 4 hoarding of corrugated sheets. need = J that bring a car through, m = kg per metre that it pushes along, mat, value in shekels per metre */
export const FENCES = [{ need:45e3, m:230, mat:'block', value:900 }, { need:48e3, m:240, mat:'block', value:1000 }, { need:30e3, m:95, mat:'metal', value:1100 }, { need:5e3, m:35, mat:'leaf', value:300 }, { need:9e3, m:28, mat:'metal', value:350 }];
/** radius of the hit when nobody gives one (m), and which share of a broad one the wall gets: the rest folds the car */
export const HOW = { fist:[.04,0], foot:[.06,0], body:[.2,0], thing:[.04,.7], bullet:[.005,0], car:[.55,.25], lorry:[.9,.35], blast:[.9,.30] }, WIDE = .25;
/** a pressure wave (fx/blast.js), joules per square metre at the place: ears ring, light things fly, cars are pushed, plaster comes off, people are thrown over. behind = share that comes round a wall, glass = share a pane has to take, max = panes that break at once (weak computers less) */
export const WAVE = { ears:160, thing:400, car:1500, wall:2000, knock:3000, behind:.12, glass:.1, max:[60, 25] };
/** what can go up by an accident, joules of its wave: the vapour in the tank of a burning car, a gas bottle of 12 kg */
export const GAS = { tank:5e5, bottle:2e7 };
/** panes. hard / soft = joules of a hard thing or of a fist that break it, crack = share of that which leaves the first cracks; mm thick; how: 0 long shards, 1 crumbles at once, 2 stays in its frame as a web */
export const GLASS = {
  old:{ hard:12, soft:60, crack:.55, mm:4, how:0 }, safe:{ hard:120, soft:420, crack:.9, mm:10, how:1 }, web:{ hard:900, soft:2600, crack:.05, mm:9, how:2 }, tower:{ hard:320, soft:1500, crack:.5, mm:16, how:1 }, car:{ hard:22, soft:170, crack:.8, mm:4, how:1 }, wind:{ hard:260, soft:900, crack:.05, mm:6, how:2 }, stop:{ hard:90, soft:330, crack:.9, mm:8, how:1 },
};
/** what stands behind the plaster: 0 silicate brick (1930s), 1 hollow concrete block, 2 concrete, 3 light white block, 4 kurkar stone, 5 mortar bed behind stone plates. size of one block and its colour */
export const CORE = [{ w:.255, h:.077, c:[.70,.68,.62] }, { w:.41, h:.21, c:[.47,.465,.45] }, { w:2.4, h:1.2, c:[.47,.46,.44] }, { w:.61, h:.26, c:[.80,.80,.77] }, { w:.52, h:.27, c:[.70,.58,.40] }, { w:9, h:9, c:[.53,.52,.49] }];
export const coreOf = B => B.stone || B.era === 'eclectic' ? 4 : B.fam === 'A' ? 0 : B.era === 'new' || B.era === 'b90' ? 3 : B.house || B.era === 'shed' ? 1 : 2;
/** crater of a small hard thing: volume = work / strength; first a bowl, then it runs along the skin. Returns its radius */
export const crater = (m, w) => { const V = w/m.S; return Math.max(Math.min(Math.cbrt(3*V/6.2832), m.skin), Math.sqrt(V/(3.1416*m.skin))); };
/** openings (fx/breach.js). ease = how much easier it gets once blocks are out (area = (energy / strength of a square metre) ^ ease), person and ball = square metres from which a car or something round leaves a real one, pass = joules into the wall from which a car is asked whether it goes right through, glass = J per square metre for a front of glass that is only drawn, max = metres; rows and slots = size of the list in the wall shader */
export const HOLE = { ease:1.4, person:1.36, ball:.55, pass:24e3, glass:6e3, max:4.3, rows:36, slots:32 };
/** height of the nose of a car on the wall */
export const NOSE = .52;
/** what a broad hit does: 0 nothing, 1 scratched, 2 flakes and cracks, 3 bare core, 4 blocks knocked out, 5 a hole right through */
export const stage = (m, j) => { let s = 0; for (const e of m.nose) if (j >= e) s++; return s; };
/** public and real houses (kinds in data/institutions.js): their glass breaks and their plaster gets marks, nobody drives in and no wall opens */
export const KEEP = /^(synagogue|mosque|religious|mikveh|school|kindergarten|youth|hospital|clinic|babyclinic|seniorshome|embassy|court|gov|cityhall|party|org|memorial|shelter)$/;
/** days of the game until something is done about it: [tape or boards, patched, whole again] */
export const DAYS = { pane:[1, 3, 3], crack:[9, 5, 5], front:[1, 4, 4], dent:[9, 6, 6], tear:[9, 2, 5], pillar:[1, 3, 6], part:[9, 4, 4], fence:[1, 3, 3], kiosk:[1, 4, 4], hole:[1, 4, 7], fall:[1, 9, 14] };
/** what it costs in shekels: pane per square metre, wall per square metre, things */
export const PRICE = { old:420, safe:900, web:1500, tower:2600, car:700, wind:1600, stop:1100, plaster:350, block:300, concrete:500, column:2600, slab:4200, stone:1300, tiles:700, metal:400, shutter:1900, wood:600, plastic:250, front:14000, ac:2600, awning:2200, sign:5200, heater:3900, thing:600 };
/** what people say about it. shop = keeper of the shop, home = from a window or in front of the house, see = passers-by, after = later, at the boarded window */
export const SAY = {
  shop:[{ he:'החלון שלי! מי עשה את זה?', en:'My window! Who did this?' }, { he:'רק אתמול ניקיתי את הזכוכית הזאת', en:'I cleaned that glass only yesterday' }, { he:'הכול מצולם, יש פה מצלמות!', en:'It is all on camera!' }, { he:'שלושים שנה אני פה, דבר כזה עוד לא ראיתי', en:'Thirty years here and I have never seen this' }, { he:'מי משלם על זה עכשיו? מי?', en:'Who is paying for this now? Who?' }, { he:'אל תיגעו בכלום, השמאי צריך לראות', en:'Touch nothing, the assessor has to see it' }],
  car:[{ he:'יש פה חניון, לא חייבים בתוך החנות', en:'There is a car park. It does not have to be inside the shop' }, { he:'דרייב־אין זה בארצות הברית', en:'Drive-ins are an American thing' }, { he:'לפחות תקנו משהו', en:'At least buy something' }, { he:'כולם בסדר? זה הכי חשוב. ועכשיו — מי משלם?', en:'Is everyone all right? That comes first. And now: who pays?' }],
  home:[{ he:'מה זה הרעש הזה? אנשים ישנים!', en:'What is that noise? People are sleeping!' }, { he:'זה בניין לשימור, אתם יודעים כמה זה עולה?', en:'This is a listed building, any idea what that costs?' }, { he:'ועד הבית לא מאמין מה קורה פה', en:'The house committee will not believe this' }, { he:'רק סיימנו שיפוץ!', en:'We only just finished renovating!' }],
  see:[{ he:'צילמת? תשלחו לי', en:'Did you get that? Send it to me' }, { he:'זה הולך ישר לקבוצה', en:'That is going straight to the group chat' }, { he:'יש ביטוח על דבר כזה?', en:'Is there insurance for that?' }, { he:'הביטוח יגיד שזה כוח עליון', en:'The insurance will call it an act of God' }, { he:'תגידו תודה שזה רק זכוכית', en:'Be glad it is only glass' }, { he:'תיזהרו, יש פה שברים', en:'Careful, there is glass everywhere' }, { he:'ככה זה תל אביב', en:'That is Tel Aviv for you' }, { he:'כולם בסדר?', en:'Is everyone all right?' }],
  after:[{ he:'השמאי אמר שיחזור אליי. ככה הם תמיד אומרים', en:'The assessor said he would get back to me. They always say that' }, { he:'ביטוח מכסה שבר זכוכית, אבל יש השתתפות עצמית', en:'The insurance covers the glass, but there is an excess' }, { he:'הזגג בא מחר בבוקר. מחר בבוקר, הוא אמר', en:'The glazier comes tomorrow morning. Tomorrow morning, he said' }, { he:'בינתיים לוח עץ. אומרים שזה מעוצב', en:'A wooden board for now. They say it is a design statement' }],
};
