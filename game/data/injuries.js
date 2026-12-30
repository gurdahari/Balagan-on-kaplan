// Injuries. Nothing here is drawn by lot: js/combat/injury.js knows which part was hit, how and how hard, and takes the worst row whose limit was passed.
// from / to = impulse in newton seconds at that part of the body (a jab about 14, the head on asphalt out of a standing fall about 22, a stretched hand in a fall about 60,
// a leg against a bumper at 30 km/h about 100). For heat, smoke, gas, noise and current the measure is the dose (1 = just enough). A person's age, helmet, clothes and luck move the limits a little.
// Shown by how somebody moves, holds and sounds, by a stain and a bandage. Never an open wound.
//
// What follows (all may be left out): limp 0..1 (2 = cannot stand on it), w walking speed, run running allowed (0..1), arm how useless the arm is, hold the healthy hand goes there,
// bend trunk leans forward (rad), sway giddy, blur the picture swims (player), deaf seconds of dull hearing, out seconds unconscious, lie stays down, sit has to sit down, drop lets go of what is held,
// cough, eyes rubs the eyes, mute cannot speak, hop first hops on the other leg, shake. lvl 1 heals by itself, 2 plaster and pharmacy, 3 ambulance and hospital, 4 intensive care. t = seconds until it is over (0 = stays the evening).
// g = kind of tissue: two injuries of one blow are never of the same kind. mk = what is seen, care = what is put on it.
const r = (id, part, how, from, to, he, en, o) => ({ id, part:part.split(' '), how:how.split(' '), from, to, he, en, lvl:1, t:300, g:'soft', ...o });
export const ROWS = [
  // ---- head and face
  r('bump', 'head', 'blunt fall', 6, 24, 'בליטה בראש', 'bump on the head', { t:260, hold:1, care:'ice', mk:'bruise', helm:1 }),
  r('brow', 'brow head', 'edge glass fall', 9, 60, 'חתך מעל הגבה', 'cut over the eyebrow', { g:'skin', lvl:2, t:0, mk:'stain', care:'plaster', helm:1 }),
  r('concussion', 'head brow', 'blunt fall', 24, 42, 'זעזוע מוח', 'concussion', { g:'brain', lvl:3, t:700, sway:.7, blur:.8, deaf:14, w:.62, run:0, sit:1, hold:1, care:'collar', helm:1 }),
  r('out', 'head brow nose mouth', 'blunt fall', 36, 62, 'איבוד הכרה', 'knocked unconscious', { g:'brain', lvl:3, t:900, out:26, sway:1, blur:1, deaf:22, w:.55, run:0, sit:1, care:'collar', helm:1 }),
  r('skull', 'head brow', 'blunt fall crush', 62, 0, 'חבלת ראש קשה', 'severe head injury', { g:'brain', lvl:4, t:0, lie:1, out:999, care:'collar', mk:'stain', helm:1 }),
  r('lip', 'mouth', 'blunt fall edge', 6, 18, 'שפה חתוכה', 'split lip', { g:'skin', t:400, mk:'stain', hold:.4, care:'tissue' }),
  r('tooth', 'mouth', 'blunt fall edge', 16, 30, 'שן שבורה', 'broken tooth', { g:'bone', lvl:2, t:0, mk:'stain', hold:1, care:'ice' }),
  r('jaw', 'mouth', 'blunt fall crush', 28, 0, 'לסת שבורה', 'broken jaw', { g:'bone', lvl:3, t:0, mk:'bruise', hold:1, mute:1, care:'chin', old:1 }),
  r('nosebleed', 'nose', 'blunt fall air', 7, 19, 'דם מהאף', 'nosebleed', { g:'skin', t:150, mk:'stain', hold:1, bend:.16, care:'tissue' }),
  r('nose', 'nose', 'blunt fall edge', 18, 0, 'אף שבור', 'broken nose', { g:'bone', lvl:2, t:0, mk:'stain bruise', hold:1, bend:.12, blur:.25, care:'nose' }),
  r('blackeye', 'eye', 'blunt fall air', 8, 24, 'פנס בעין', 'black eye', { t:0, mk:'bruise', care:'ice', hold:.5 }),
  r('eyeshut', 'eye', 'blunt fall', 24, 0, 'עין נפוחה וסגורה', 'eye swollen shut', { lvl:2, t:0, mk:'bruise', blur:.35, hold:1, care:'patch' }),
  r('ear', 'ear head', 'slap bang', 6, 22, 'צפצוף באוזן', 'ringing ear', { g:'nerve', t:40, deaf:18, hold:.7 }),
  r('whiplash', 'neck', 'twist', 13, 0, 'צליפת שוט', 'whiplash', { g:'joint', lvl:2, t:0, hold:1, stiff:1, run:.6, care:'collar' }),
  r('choked', 'neck', 'choke', 1, 0, 'מחנק', 'choked', { g:'air', t:40, cough:1, hold:1, bend:.3, w:.6, run:0 }),
  // ---- shoulder, arm, hand
  r('shoulder', 'shoulder', 'blunt fall', 14, 60, 'מכה בכתף', 'bruised shoulder', { t:700, arm:.3, hold:.6, mk:'dirt', care:'ice' }),
  r('dislocated', 'shoulder', 'fall twist', 52, 150, 'כתף פרוקה', 'dislocated shoulder', { g:'joint', lvl:3, t:0, arm:1, hold:1, drop:1, run:.6, care:'sling' }),
  r('collarbone', 'shoulder', 'fall crush belt', 66, 0, 'עצם הבריח שבורה', 'broken collarbone', { g:'bone', lvl:3, t:0, arm:1, hold:1, drop:1, run:.5, care:'sling', old:1 }),
  r('armblue', 'arm fore', 'blunt fall', 7, 40, 'סימן כחול ביד', 'bruised arm', { t:900, mk:'bruise', arm:.15 }),
  r('elbow', 'elbow', 'blunt fall edge', 8, 60, 'מכה במרפק', 'knock on the elbow', { g:'nerve', t:35, arm:.7, drop:1, hold:1 }),
  r('elbowbreak', 'elbow arm', 'fall crush', 72, 0, 'מרפק שבור', 'broken elbow', { g:'bone', lvl:3, t:0, arm:1, hold:1, drop:1, run:.5, care:'cast sling', old:1 }),
  r('forearm', 'fore', 'blunt edge crush fall', 44, 0, 'אמה שבורה', 'broken forearm', { g:'bone', lvl:3, t:0, arm:1, hold:1, drop:1, run:.5, care:'cast sling', old:1 }),
  r('wristsprain', 'wrist', 'fall twist', 22, 58, 'נקע בשורש כף היד', 'sprained wrist', { g:'joint', lvl:2, t:0, arm:.55, hold:1, drop:1, care:'band' }),
  r('wrist', 'wrist', 'fall crush', 56, 0, 'שורש כף יד שבור', 'broken wrist', { g:'bone', lvl:3, t:0, arm:.95, hold:1, drop:1, run:.6, care:'cast sling', old:1 }),
  r('finger', 'hand', 'blunt fall twist', 9, 32, 'אצבע נקועה', 'jammed finger', { g:'joint', lvl:2, t:900, arm:.3, drop:1, hold:.8, care:'plaster' }),
  r('fingerbreak', 'hand', 'blunt crush edge', 30, 0, 'אצבע שבורה', 'broken finger', { g:'bone', lvl:3, t:0, arm:.6, drop:1, hold:1, care:'band', old:1 }),
  r('palms', 'wrist hand', 'slide', 1, 0, 'כפות ידיים משופשפות', 'grazed palms', { g:'skin', t:600, mk:'graze', care:'plaster' }),
  // ---- trunk
  r('wind', 'chest belly', 'blunt fall', 15, 80, 'נעתקה הנשימה', 'wind knocked out', { g:'air', t:16, bend:.55, hold:1, w:.4, run:0, mute:1 }),
  r('belt', 'chest', 'belt', 20, 90, 'סימן של חגורת הבטיחות', 'seat belt bruise', { t:0, mk:'bruise', hold:.7, run:.8 }),
  r('rib', 'rib chest', 'blunt fall belt', 25, 60, 'צלע חבולה', 'bruised rib', { t:0, hold:1, bend:.10, run:.6, care:'ice', mk:'dirt' }),
  r('ribbreak', 'rib chest', 'blunt fall crush belt', 56, 140, 'צלע שבורה', 'broken rib', { g:'bone', lvl:3, t:0, hold:1, bend:.24, w:.7, run:0, old:1 }),
  r('lung', 'rib chest', 'blunt fall crush belt', 140, 0, 'פגיעה קשה בבית החזה', 'severe chest injury', { g:'air', lvl:4, t:0, lie:1, hold:1, mute:1, old:1 }),
  r('stitch', 'belly', 'blunt crush belt', 24, 78, 'מכה בבטן', 'blow to the belly', { t:60, hold:1, bend:.4, w:.7, run:0 }),
  r('inner', 'belly', 'blunt crush fall belt', 78, 0, 'חשש לדימום פנימי', 'suspected internal bleeding', { g:'bone', lvl:4, t:0, lie:1, hold:1 }),
  r('backpull', 'back', 'twist fall lift blunt', 20, 90, 'גב תפוס', 'pulled back', { g:'joint', lvl:2, t:0, bend:.34, hold:1, w:.7, run:0 }),
  r('spine', 'back', 'fall crush', 118, 0, 'חשש לפגיעה בעמוד השדרה', 'suspected spinal injury', { g:'bone', lvl:4, t:0, lie:1, care:'collar', still:1, old:1 }),
  r('tail', 'tail', 'fall', 24, 120, 'מכה בעצם הזנב', 'bruised tailbone', { g:'bone', t:0, w:.8, run:.4, hold:1, nosit:1, mk:'dirt' }),
  // ---- hip and leg
  r('hip', 'hip', 'blunt fall', 22, 110, 'מכה באגן', 'bruised hip', { t:900, limp:.38, run:.5, hold:.5, mk:'dirt' }),
  r('hipbreak', 'hip', 'blunt fall crush', 100, 0, 'שבר בצוואר הירך', 'broken hip', { g:'bone', lvl:3, t:0, limp:2, lie:1, hold:1, old:1 }),
  r('deadleg', 'thigh', 'blunt fall', 10, 90, 'שריר ירך תפוס', 'dead leg', { t:120, limp:.5, run:0, hold:1 }),
  r('thighbreak', 'thigh', 'blunt crush', 130, 0, 'עצם הירך שבורה', 'broken thigh bone', { g:'bone', lvl:4, t:0, limp:2, lie:1, hold:1, care:'splint', old:1 }),
  r('kneegraze', 'knee', 'slide fall edge', 4, 0, 'ברך משופשפת', 'grazed knee', { g:'skin', t:900, mk:'graze stain', limp:.12, care:'plaster' }),
  r('knee', 'knee', 'twist fall blunt', 34, 92, 'ברך מסובבת', 'twisted knee', { g:'joint', lvl:2, t:0, limp:.65, run:0, hold:.6, care:'band' }),
  r('ligament', 'knee', 'twist blunt crush', 92, 0, 'רצועה קרועה בברך', 'torn knee ligament', { g:'joint', lvl:3, t:0, limp:1, w:.6, run:0, hold:1, care:'band crutch' }),
  r('shin', 'shin', 'blunt fall edge', 9, 84, 'מכה בשוק', 'bruised shin', { t:240, limp:.28, run:.5, hop:1, mk:'dirt', care:'ice' }),
  r('leg', 'shin', 'blunt crush', 82, 0, 'רגל שבורה', 'broken leg', { g:'bone', lvl:3, t:0, limp:2, hold:1, care:'cast crutch', old:1 }),
  r('ankle', 'ankle', 'fall twist', 15, 70, 'קרסול נקוע', 'sprained ankle', { g:'joint', lvl:2, t:0, limp:.6, run:0, hop:1, care:'band' }),
  r('anklebreak', 'ankle', 'fall twist crush', 68, 0, 'קרסול שבור', 'broken ankle', { g:'bone', lvl:3, t:0, limp:2, care:'cast crutch', old:1 }),
  r('foot', 'foot', 'crush', 8, 0, 'כף רגל מעוכה', 'crushed foot', { g:'bone', lvl:3, t:0, limp:1.3, w:.5, run:0, hop:1, care:'cast crutch' }),
  r('toe', 'foot', 'blunt', 6, 0, 'בוהן חבולה', 'stubbed toe', { t:70, limp:.35, run:.4, hop:1 }),
  r('muscle', 'thigh shin', 'strain', 1, 0, 'שריר קרוע', 'torn muscle', { lvl:2, t:0, limp:.8, w:.7, run:0, hold:1, care:'band' }),
  // ---- skin, anywhere
  r('graze', 'any', 'slide', 2, 0, 'שפשופים מהכביש', 'road rash', { g:'skin', lvl:2, t:0, mk:'graze', care:'band' }),
  r('splinters', 'any', 'glass', 1, 7, 'רסיסי זכוכית', 'glass splinters', { g:'skin', lvl:2, t:600, mk:'stain', care:'plaster' }),
  r('cut', 'any', 'edge glass', 6, 0, 'חתך', 'cut', { g:'skin', lvl:2, t:0, mk:'stain', hold:1, care:'band' }),
  r('stab', 'any', 'point', 7, 0, 'דקירה', 'stab wound', { g:'skin', lvl:4, t:0, mk:'stain', hold:1, bend:.4, w:.45, run:0, lie:1, care:'band' }),
  r('nick', 'any', 'bullet', .4, 1.4, 'שריטה מכדור', 'grazed by a bullet', { g:'skin', lvl:2, t:0, mk:'stain', hold:1, care:'band' }),
  r('shotlimb', 'arm fore hand thigh shin knee foot', 'bullet', 1.4, 0, 'פצע ירי', 'gunshot wound', { g:'bone', lvl:3, t:0, mk:'stain', hold:1, arm:1, limp:2, drop:1, care:'band' }),
  r('shotbody', 'chest rib belly back hip head shoulder', 'bullet', 1.4, 0, 'פצע ירי בגוף', 'gunshot wound to the body', { g:'bone', lvl:4, t:0, mk:'stain', hold:1, lie:1, care:'band' }),
  // ---- fire, smoke, gas, water, current, noise, animals
  r('burn', 'any', 'heat', 1, 3, 'כוויה קלה', 'light burn', { g:'skin', lvl:2, t:900, mk:'red', hold:.5, shake:1, care:'gel' }),
  r('burnbad', 'any', 'heat', 3, 0, 'כוויה קשה', 'serious burn', { g:'skin', lvl:3, t:0, mk:'red soot', hold:1, w:.7, run:0, care:'band' }),
  r('smoke', 'lungs', 'smoke', 1, 0, 'שאיפת עשן', 'smoke inhalation', { g:'air', lvl:2, t:240, cough:1, bend:.25, w:.6, run:0, mk:'soot', care:'mask' }),
  r('gas', 'eyes', 'gas', 1, 0, 'עיניים שורפות מגז', 'tear gas in the eyes', { g:'eye', t:70, eyes:1, cough:1, blur:.7, w:.5, run:0, care:'wash' }),
  r('soaked', 'body', 'water', 1, 0, 'הירטבות עד העצם', 'soaked to the skin', { g:'wet', t:500, mk:'wet', shake:.6 }),
  r('ears', 'ears', 'noise', 1, 0, 'צפצוף באוזניים', 'ringing ears', { g:'nerve', t:45, deaf:26, sway:.3, hold:1 }),
  r('current', 'hand', 'current', 1, 0, 'מכת חשמל', 'electric shock', { g:'nerve', lvl:2, t:90, drop:1, shake:1, arm:.6, sway:.4, sit:1 }),
  r('dogbite', 'shin hand fore thigh', 'bite', 1, 0, 'נשיכת כלב', 'dog bite', { g:'skin', lvl:2, t:0, mk:'stain', limp:.25, hold:1, care:'band' }),
  r('scratch', 'hand fore', 'claw', 1, 0, 'שריטה של חתול', 'cat scratch', { g:'skin', t:600, mk:'graze', care:'plaster' }),
  // ---- from inside
  r('faint', 'mind', 'faint', 1, 0, 'עילפון', 'fainting', { g:'brain', lvl:2, t:120, out:14, sway:.6, w:.6, run:0, sit:1 }),
  r('dry', 'mind', 'dry', 1, 0, 'התייבשות', 'dehydration', { g:'brain', lvl:2, t:300, sway:.5, w:.6, run:0, sit:1, blur:.4, care:'water' }),
  r('heatstroke', 'mind', 'sun', 1, 0, 'מכת חום', 'heat stroke', { g:'brain', lvl:3, t:0, sway:.8, w:.5, run:0, sit:1, blur:.6, care:'water' }),
  r('panic', 'mind', 'fear', 1, 0, 'התקף חרדה', 'panic attack', { g:'brain', lvl:2, t:150, shake:1, sit:1, hold:1, w:.7, run:0, care:'foil' }),
  r('heart', 'heart', 'fear strain current', 1, 0, 'כאבים בחזה', 'chest pain', { g:'heart', lvl:4, t:0, sit:1, hold:1, bend:.3, w:.45, run:0, care:'mask' }),
  r('asthma', 'lungs', 'smoke strain fear', 1.6, 0, 'התקף אסתמה', 'asthma attack', { g:'air', lvl:2, t:140, cough:1, sit:1, hold:1, bend:.3, w:.5, run:0, care:'mask' }),
  r('sugar', 'mind', 'hunger', 1, 0, 'נפילת סוכר', 'low blood sugar', { g:'brain', lvl:2, t:200, sway:.7, shake:.6, sit:1, blur:.4, w:.6, run:0, care:'juice' }),
];
export const ROW = Object.fromEntries(ROWS.map(q => [q.id, q]));
/** masses in kg that stand behind a part when somebody is thrown against the inside of a car or runs into something, and how much of it a belt or an airbag takes away */
export const RIDE = { // from the front, from the side, from behind, rolled over: [part, how, kg, from which change of speed (m/s)]
  front:[['chest','belt',6.2,3], ['neck','twist',3.2,3.4], ['nose','air',1.5,5.5], ['eye','air',1.4,6], ['wrist','fall',4.6,7], ['knee','blunt',5.2,6], ['shoulder','belt',7.2,8], ['shin','blunt',6.4,10], ['head','blunt',2.3,9.5], ['any','glass',.35,7]],
  side:[['head','blunt',3.5,4], ['shoulder','blunt',6,3], ['rib','blunt',6.6,4.5], ['hip','blunt',9,6], ['neck','twist',3.4,3.6], ['any','glass',.5,4.5], ['ear','bang',1.2,6]],
  back:[['neck','twist',5.4,2.4], ['back','twist',5,4.5], ['head','blunt',1.6,7]],
  roll:[['head','fall',2.4,3], ['shoulder','fall',7,3], ['neck','twist',4,3], ['any','glass',.6,3], ['hand','fall',2.5,4]],
};
/** what is put on, by whom it can be done (1 with a first-aid kit, 2 pharmacy, nurse, medic, 3 hospital), how long it takes and how much of the pain stays */
export const CARE = {
  plaster:{ he:'פלסטר', en:'plaster', by:1, s:2.2, k:.5 }, band:{ he:'תחבושת', en:'bandage', by:1, s:3.4, k:.5 }, ice:{ he:'קרח', en:'ice pack', by:1, s:1.4, k:.6 }, tissue:{ he:'ממחטות', en:'tissues', by:1, s:1, k:.6 },
  sling:{ he:'מתלה לזרוע', en:'sling', by:2, s:4, k:.45 }, cast:{ he:'גבס', en:'plaster cast', by:3, s:0, k:.3 }, splint:{ he:'קיבוע', en:'splint', by:2, s:5, k:.5 }, collar:{ he:'צווארון', en:'neck collar', by:2, s:3.2, k:.6 }, crutch:{ he:'קביים', en:'crutches', by:3, s:0, k:.5 },
  gel:{ he:'משחה לכוויות', en:'burn gel', by:1, s:2, k:.5 }, nose:{ he:'קיבוע לאף', en:'nose splint', by:2, s:2.4, k:.5 }, patch:{ he:'רטייה', en:'eye patch', by:1, s:2, k:.6 }, chin:{ he:'חבישת ראש', en:'head bandage', by:2, s:3, k:.5 },
  mask:{ he:'מסכת חמצן', en:'oxygen mask', by:2, s:4, k:.3 }, wash:{ he:'שטיפת עיניים', en:'eye wash', by:1, s:2.6, k:.2 }, foil:{ he:'שמיכת מילוט', en:'foil blanket', by:2, s:2, k:.4 }, water:{ he:'מים', en:'water', by:1, s:2, k:.4 }, juice:{ he:'משהו מתוק', en:'something sweet', by:1, s:2, k:.2 },
};
export const SIDE = { l:{ he:'שמאל', en:'left' }, r:{ he:'ימין', en:'right' } };
/** the small figure on the glass and the ways to get better */
export const WORDS = {
  hurt:{ he:'נפגעת: {n}', en:'You are hurt: {n}' }, kit:{ he:'חבישה מערכת עזרה ראשונה', en:'Use the first-aid kit' }, kitcar:{ he:'ערכת עזרה ראשונה מהרכב', en:'First-aid kit from the car' }, done:{ he:'חבישה: {n}', en:'Treated: {n}' }, pills:{ he:'משכך כאבים. עשר דקות של שקט.', en:'Painkiller. Ten quiet minutes.' },
  hospital:{ he:'זה כבר לא לפלסטר. צריך מיון.', en:'A plaster will not do. This needs the emergency room.' }, better:{ he:'עבר: {n}', en:'Better: {n}' }, call:{ he:'להזמין אמבולנס', en:'Call an ambulance' }, limp:{ he:'אי אפשר לרוץ ככה', en:'You cannot run like this' }, arm:{ he:'היד לא מחזיקה', en:'That arm will not hold' },
};
/** where a part is, for hand, stain and bandage: two bones and how far between them, then offset in metres (x outward, y up, z to the front) in the rest pose; r = radius of a band, f = place in the figure */
export const PART = {
  head:{ a:'head', b:'head', k:0, o:[.055, .13, .02], r:.13, f:'head' }, brow:{ a:'head', b:'head', k:0, o:[.034, .092, .098], r:.13, f:'head' }, eye:{ a:'head', b:'head', k:0, o:[.034, .066, .092], r:.13, f:'head' }, nose:{ a:'head', b:'head', k:0, o:[0, .03, .115], r:.13, f:'head' }, mouth:{ a:'head', b:'head', k:0, o:[.008, .004, .105], r:.13, f:'head' }, ear:{ a:'head', b:'head', k:0, o:[.078, .06, .01], r:.13, f:'head' }, neck:{ a:'neck', b:'head', k:.45, o:[.03, 0, -.045], r:.08, f:'neck' },
  shoulder:{ a:'arm', b:'fore', k:.06, o:[.02, .035, 0], r:.09, f:'arm' }, arm:{ a:'arm', b:'fore', k:.55, o:[0, 0, 0], r:.075, f:'arm' }, elbow:{ a:'fore', b:'hand', k:.02, o:[0, 0, -.03], r:.07, f:'arm' }, fore:{ a:'fore', b:'hand', k:.55, o:[0, 0, 0], r:.065, f:'fore' }, wrist:{ a:'fore', b:'hand', k:.94, o:[0, 0, 0], r:.055, f:'fore' }, hand:{ a:'hand', b:'hand', k:0, o:[.05, -.03, 0], r:.08, f:'hand' },
  chest:{ a:'spine2', b:'neck', k:.1, o:[.03, -.02, .135], r:.2, f:'chest' }, rib:{ a:'spine1', b:'spine2', k:.5, o:[.125, 0, .05], r:.2, f:'chest' }, belly:{ a:'spine', b:'spine1', k:.2, o:[.02, 0, .13], r:.2, f:'belly' }, back:{ a:'spine', b:'spine1', k:.4, o:[.04, 0, -.12], r:.2, f:'belly' }, tail:{ a:'pelvis', b:'pelvis', k:0, o:[.03, -.02, -.13], r:.2, f:'belly' },
  hip:{ a:'thigh', b:'calf', k:.05, o:[.08, .03, 0], r:.12, f:'thigh' }, thigh:{ a:'thigh', b:'calf', k:.5, o:[.03, 0, .06], r:.11, f:'thigh' }, knee:{ a:'thigh', b:'calf', k:1, o:[0, .01, .055], r:.09, f:'knee' }, shin:{ a:'calf', b:'foot', k:.5, o:[0, 0, .05], r:.08, f:'calf' }, ankle:{ a:'calf', b:'foot', k:.94, o:[.02, 0, .02], r:.07, f:'calf' }, foot:{ a:'foot', b:'toe', k:.6, o:[0, .02, 0], r:.07, f:'foot' },
};
PART.eyes = PART.eye; PART.ears = PART.ear; PART.lungs = PART.heart = { ...PART.chest, o:[.05, -.02, .13] }; PART.mind = PART.head; PART.body = PART.belly;
