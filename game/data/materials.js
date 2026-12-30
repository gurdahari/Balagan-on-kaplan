// What houses, windows and street things are made of and how much it takes to damage them. Joules, metres, kilograms.
// S = work needed to break one cubic metre out (J/m3), skin = thickness of the outer layer. The share of a blow that goes into the wall: blow (fist, foot: soft and slow),
// bat (swung bar), throw (stone, bottle), shot, blast. min = joules below which only dust falls. tile = marks used (fx/marks.js), bit = what breaks off (fx/marks.js, BIT),
// dust = colour of the cloud, car = [scratches, flakes, bare core, blocks knocked out] in J per square metre of the wall under the car.
export const MAT = {
  plaster:{ S:5e6, skin:.022, min:9, blow:.02, bat:.30, throw:.45, shot:1, blast:.02, col:[.60,.57,.51], bit:'plaster', dust:[.74,.71,.65], car:[250,2000,7800,24000], snd:'stone', name:{ he:'טיח', en:'plaster' } },
  concrete:{ S:4.5e7, skin:.03, min:25, blow:.004, bat:.14, throw:.30, shot:1, blast:.012, col:[.50,.49,.47], bit:'concrete', dust:[.66,.65,.62], car:[250,9000,30000,1e9], snd:'stone', name:{ he:'בטון', en:'concrete' } },
  stone:{ S:3e7, skin:.03, min:20, blow:.004, bat:.16, throw:.32, shot:1, blast:.015, col:[.72,.67,.57], bit:'stone', dust:[.80,.76,.67], car:[300,3000,7000,60000], snd:'stone', name:{ he:'חיפוי אבן', en:'stone cladding' } },
  tiles:{ S:1.5e7, skin:.008, min:12, blow:.01, bat:.25, throw:.40, shot:1, blast:.02, col:[.55,.54,.51], bit:'stone', dust:[.72,.70,.66], car:[250,1800,6000,30000], snd:'stone', name:{ he:'פסיפס', en:'mosaic tiles' } },
  metal:{ S:6e8, skin:.001, min:30, blow:.10, bat:.45, throw:.35, shot:1, blast:.05, col:[.62,.63,.64], bit:'metal', dust:null, car:[120,900,5000,20000], snd:'metal', name:{ he:'פח', en:'sheet metal' } },
  shutter:{ S:6e8, skin:.001, min:25, blow:.14, bat:.50, throw:.35, shot:1, blast:.06, col:[.62,.63,.64], bit:'metal', dust:null, car:[80,500,2500,9000], snd:'metal', name:{ he:'תריס גלילה', en:'roller shutter' } },
  wood:{ S:9e6, skin:.04, min:30, blow:.03, bat:.35, throw:.35, shot:1, blast:.04, col:[.66,.49,.30], bit:'splinter', dust:[.60,.50,.38], car:[200,1500,5000,14000], snd:'wood', name:{ he:'עץ', en:'wood' } },
  plastic:{ S:1.2e7, skin:.003, min:18, blow:.10, bat:.45, throw:.40, shot:1, blast:.05, col:[.86,.85,.81], bit:'plastic', dust:null, car:[100,600,2000,6000], snd:'plastic', name:{ he:'פלסטיק', en:'plastic' } },
};
/** panes. hard / soft = joules of a hard thing or of a fist that break it, crack = share of that which leaves the first cracks; mm thick; how: 0 long shards, 1 crumbles at once, 2 stays in its frame as a web */
export const GLASS = {
  old:{ hard:12, soft:60, crack:.55, mm:4, how:0 }, safe:{ hard:120, soft:420, crack:.9, mm:10, how:1 }, web:{ hard:900, soft:2600, crack:.05, mm:9, how:2 }, tower:{ hard:320, soft:1500, crack:.5, mm:16, how:1 }, car:{ hard:22, soft:170, crack:.8, mm:4, how:1 }, wind:{ hard:260, soft:900, crack:.05, mm:6, how:2 }, stop:{ hard:90, soft:330, crack:.9, mm:8, how:1 },
};
/** what stands behind the plaster: 0 silicate brick (1930s), 1 hollow concrete block, 2 concrete, 3 light white block, 4 kurkar stone, 5 mortar bed behind stone plates. size of one block and its colour */
export const CORE = [{ w:.255, h:.077, c:[.70,.68,.62] }, { w:.41, h:.21, c:[.47,.465,.45] }, { w:2.4, h:1.2, c:[.47,.46,.44] }, { w:.61, h:.26, c:[.80,.80,.77] }, { w:.52, h:.27, c:[.70,.58,.40] }, { w:9, h:9, c:[.53,.52,.49] }];
export const coreOf = B => B.stone || B.era === 'eclectic' ? 4 : B.fam === 'A' ? 0 : B.era === 'new' || B.era === 'b90' ? 3 : B.house || B.era === 'shed' ? 1 : 2;
/** crater of a small hard thing: volume = work / strength; first a bowl, then it runs along the skin. Returns its radius */
export const crater = (m, w) => { const V = w/m.S; return Math.max(Math.min(Math.cbrt(3*V/6.2832), m.skin), Math.sqrt(V/(3.1416*m.skin))); };
/** share of the crash energy that the wall takes (the rest folds the car) and the area under its nose */
export const WALL = .25, NOSE = .52;
/** stage of the wall behind a car: 0 nothing, 1 scratched, 2 flakes and cracks, 3 bare core, 4 blocks knocked out */
export const stage = (m, j) => { let s = 0; for (const e of m.car) if (j >= e) s++; return s; };
/** what it costs in shekels: pane per square metre, wall per square metre, things */
export const PRICE = { old:420, safe:900, web:1500, tower:2600, car:700, wind:1600, stop:1100, plaster:350, concrete:500, stone:1300, tiles:700, metal:400, shutter:1900, wood:600, plastic:250, front:14000, ac:2600, awning:2200, sign:5200, heater:3900, thing:600 };
/** what people say about it. shop = keeper of the shop, home = from a window or in front of the house, see = passers-by, after = later, at the boarded window */
export const SAY = {
  shop:[{ he:'החלון שלי! מי עשה את זה?', en:'My window! Who did this?' }, { he:'רק אתמול ניקיתי את הזכוכית הזאת', en:'I cleaned that glass only yesterday' }, { he:'הכול מצולם, יש פה מצלמות!', en:'It is all on camera!' }, { he:'שלושים שנה אני פה, דבר כזה עוד לא ראיתי', en:'Thirty years here and I have never seen this' }, { he:'מי משלם על זה עכשיו? מי?', en:'Who is paying for this now? Who?' }, { he:'אל תיגעו בכלום, השמאי צריך לראות', en:'Touch nothing, the assessor has to see it' }],
  car:[{ he:'יש פה חניון, לא חייבים בתוך החנות', en:'There is a car park. It does not have to be inside the shop' }, { he:'דרייב־אין זה בארצות הברית', en:'Drive-ins are an American thing' }, { he:'לפחות תקנו משהו', en:'At least buy something' }, { he:'כולם בסדר? זה הכי חשוב. ועכשיו — מי משלם?', en:'Is everyone all right? That comes first. And now: who pays?' }],
  home:[{ he:'מה זה הרעש הזה? אנשים ישנים!', en:'What is that noise? People are sleeping!' }, { he:'זה בניין לשימור, אתם יודעים כמה זה עולה?', en:'This is a listed building, any idea what that costs?' }, { he:'ועד הבית לא מאמין מה קורה פה', en:'The house committee will not believe this' }, { he:'רק סיימנו שיפוץ!', en:'We only just finished renovating!' }],
  see:[{ he:'צילמת? תשלחו לי', en:'Did you get that? Send it to me' }, { he:'זה הולך ישר לקבוצה', en:'That is going straight to the group chat' }, { he:'יש ביטוח על דבר כזה?', en:'Is there insurance for that?' }, { he:'הביטוח יגיד שזה כוח עליון', en:'The insurance will call it an act of God' }, { he:'תגידו תודה שזה רק זכוכית', en:'Be glad it is only glass' }, { he:'תיזהרו, יש פה שברים', en:'Careful, there is glass everywhere' }, { he:'ככה זה תל אביב', en:'That is Tel Aviv for you' }, { he:'כולם בסדר?', en:'Is everyone all right?' }],
  after:[{ he:'השמאי אמר שיחזור אליי. ככה הם תמיד אומרים', en:'The assessor said he would get back to me. They always say that' }, { he:'ביטוח מכסה שבר זכוכית, אבל יש השתתפות עצמית', en:'The insurance covers the glass, but there is an excess' }, { he:'הזגג בא מחר בבוקר. מחר בבוקר, הוא אמר', en:'The glazier comes tomorrow morning. Tomorrow morning, he said' }, { he:'בינתיים לוח עץ. אומרים שזה מעוצב', en:'A wooden board for now. They say it is a design statement' }],
};
