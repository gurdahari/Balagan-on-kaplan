// What happens to people in a crowd: rows for data/minds.js that only make sense at a rally, and who the known faces of a Saturday evening are for the rules.
// Trouble belongs to single people who lose their temper, never to a camp: the word "rival" (the other camp) is only used for deeds that bring people together. Format: docs/MINDS.md
export const KINDS = {
  flagface:['pain .12 rude .2 fun .3 show .25', 8, '{הכניס|הכניסה} ל%t דגל לפנים', 'hit %t in the face with a flag'],
  foot:['pain .3 rude .22 show .08', 5, '{דרך|דרכה} ל%t על הרגל', "trod on %t's foot"],
  block:['rude .34 show .12', 7, '{הסתיר|הסתירה} ל%t את הבמה', "blocked %t's view of the stage"],
  drumming:['noise .62 rude .28 fun .2 show .3', 12, '{תופף|תופפה} ל%t ישר לתוך האוזן', "drummed straight into %t's ear"],
  shells:['mess .45 rude .42', 6, '{ירק|ירקה} קליפות גרעינים על הנעליים של %t', "spat sunflower shells on %t's shoes"],
  flagfall:['loss .25 rude .3 show .3', 8, '{דרך|דרכה} בטעות על דגל שנפל', 'stepped on a flag that had fallen'],
  strayed:['show .55 fun .2 risk .1 need .2', 11, '{הגיע|הגיעה} עם השלט של הצד השני ישר לאמצע הקהל', "walked into the middle of the crowd with the other side's sign"],
  lostone:['need .75 loss .3 show .25', 10, '{חיפש|חיפשה} את אמא {שלו|שלה} בין הדגלים', 'was looking for {his|her} mother among the flags'],
  battery:['need .68 loss .2 show .2', 7, '{נשאר|נשארה} בלי סוללה ובלי החברים', 'was left without a battery and without {his|her} friends'],
  offbeat:['fun .55 show .5 noise .25', 15, '{התחיל|התחילה} קריאה שאף אחד לא הצטרף אליה', 'started a chant and nobody joined in'],
  argue:['rude .3 show .35 noise .25', 11, '{התווכח|התווכחה} עם %t על פוליטיקה', 'got into politics with %t'],
  photobomb:['fun .5 show .35 rude .15', 8, '{נדחף|נדחפה} לסלפי של %t', "squeezed into %t's selfie"],
  misplaced:['loss .35 loot .8 need .35', 7, '{איבד|איבדה} את %W בתוך הקהל', 'lost {his|her} %o in the crowd'],
  boo:['rude .35 noise .35 show .4', 16, '{שרק|שרקה} ל%t בוז', 'booed %t'],
  swap:['warm .25 good .35 fun .35 show .25', 10, '{החליף|החליפה} מדבקות עם %t', 'swapped stickers with %t'],
};
/** new deeds; heat = how hot the evening is (0 in every other street) */
export const DEEDS = {
  holdback:{ kind:'calm', at:'who', on:'shove blow threat insult shout argue boo hurl splash', if:'!mine !did t:person t:mate', w:'tie 1.1 brave .4 kind .4 lawful .2 anger -.5 fear -.4 shy -.3', b:.1, min:.5, k:.4, s:3, far:1.2, max:1, does:'anger-.55', he:'{תפס|תפסה} את %t ו{הרחיק|הרחיקה} <אותו|אותה> הצידה', en:'took hold of %t and pulled <him|her> away' },
  escort:{ kind:'help', at:'who', on:'strayed', if:'!did t:person', w:'kind 1 brave .4 joy .4 lawful .4 curious .2 need .3 anger -1 shy -.4 hurry -.5', b:.12, min:.42, k:.5, s:4, far:1.3, max:1, does:'tie+.35 fear-.3 joy+.2', he:'{ליווה|ליוותה} את %t בחזרה לצד השני', en:'walked %t back to the other side' },
  swap:{ at:'who', on:'strayed argue joke truce accept forgive', if:'!did t:person rival', w:'funny .9 joy .8 kind .5 tie .4 curious .4 anger -1.1 proud -.4 shy -.4', b:.2, min:.5, k:.45, s:3, far:1.2, max:1, does:'tie+.3 joy+.25 anger-.25 fear-.2' },
  makeroom:{ kind:'help', at:'to', on:'block foot flagface lostone faint battery fall shells', if:'!did !mine t:person', w:'kind 1 need .5 tieto .4 rude .4 joy .2 proud -.4 hurry -.2 anger -.3', b:.05, min:.34, k:.42, s:2.6, far:1.8, max:1, does:'tie+.25 joy+.2 anger-.2', he:'{פינה|פינתה} ל%t מקום מקדימה', en:'made room for %t at the front' },
  page:{ kind:'call', at:'who', on:'lostone', if:'!did i:caller t:person', w:'kind .8 proud .3 need .6 shy -.5', b:.3, min:.35, k:.5, s:4, far:14, max:1, does:'sad-.2 joy+.1 page', he:'{קרא|קראה} במגפון לאמא של %t', en:'called over the megaphone for the mother of %t' },
  search:{ kind:'help', at:'who', on:'lostone', if:'!did t:person', w:'need 1 kind 1 curious .4 brave .1 hurry -.6 shy -.3', min:.6, k:.5, s:4, far:1.5, max:2, does:'tie+.3 sad-.3 seek', he:'{יצא|יצאה} לחפש יחד עם %t', en:'went looking together with %t' },
  reunite:{ kind:'hug', at:'who', on:'arrive', if:'t:mate t:person', w:'tie 1 joy .4 sad .5 love .3 anger -.4', b:.1, min:.62, k:.5, s:3, far:1, max:1, does:'sad-.6 joy+.4 fear-.3', he:'{רץ|רצה} לחבק את %t', en:'ran to hug %t' },
  boo:{ at:'who', on:'argue offbeat threat shells flagfall', if:'!did seen t:person !t:old !t:mate', w:'anger 1 hot .4 funny .5 crowd .3 heat .3 kind -.9 shy -.5 lawful -.2', min:.72, k:.4, s:2, far:9, max:1, does:'my:anger-.15' },
  outsing:{ kind:'sing', at:'crowd', on:'argue boo insult shout', if:'!did !mine i:camp', w:'joy .6 funny .6 proud .3 crowd .5 heat .2 anger -.3 shy -.8', b:.05, min:.6, k:.42, s:6, far:12, max:1, does:'my:joy+.2 anger-.1', he:'{התחיל|התחילה} לשיר חזק יותר מהריב', en:'started to sing louder than the quarrel' },
  joinin:{ kind:'sing', at:'who', on:'offbeat', if:'!did t:person', w:'kind .7 joy .6 funny .5 tie .5 shy -.7 hurry -.3', b:.1, min:.5, k:.42, s:4, far:5, max:1, does:'tie+.3 joy+.3', say:'joinin', he:'{הצטרף|הצטרפה} לקריאה של %t, {הראשון והיחיד|הראשונה והיחידה}', en:"joined in %t's chant, the first and only one" },
  ringit:{ kind:'help', at:'who', on:'misplaced', if:'!did has:phone t:person e:need', w:'kind 1 curious .5 need .6 hurry -.4 shy -.4 greedy -.4', b:.1, min:.5, k:.42, s:4, far:4, max:1, does:'tie+.2 sad-.15', he:'{התקשר|התקשרה} לטלפון של %t כדי לשמוע איפה הוא', en:"rang %t's phone to hear where it was" },
  steward:{ kind:'settle', at:'who', on:'shove blow threat insult shout argue boo', if:'i:marshal !did t:person', w:'rude .5 pain .5 lawful .4 kind .3 fear -.5', b:.3, min:.36, k:.42, s:4, far:1.6, max:1, does:'anger-.4' },
  flagup:{ kind:'clean', at:'self', on:'flagfall', w:'lawful .6 proud .4 kind .4 did .4 hurry -.4', b:.2, min:.42, k:.35, s:3, max:1, does:'my:guilt-.3', say:'flagup', he:'{הרים|הרימה} את הדגל {וניער|וניערה} אותו', en:'picked the flag up and shook it clean' },
};
/** deeds everybody knows already also answer these */
export const ALSO = {
  tease:'flagface offbeat strayed photobomb', complain:'drumming block foot shells flagface offbeat argue boo', leave:'argue boo', calm:'argue boo', defend:'argue boo', gift:'foot lostone battery', lend:'battery', comfort:'lostone', thanks:'swap', truce:'swap argue', compliment:'offbeat photobomb swap',
  share:'argue swap strayed chant lostone battery', flirt:'foot flagface battery photobomb swap argue strayed lostone', invite:'swap', laughoff:'flagface foot photobomb drumming block', joke:'argue offbeat strayed drumming block foot shells boo', five:'swap offbeat', dance:'drumming', film:'argue strayed offbeat boo', bet:'argue',
  accuse:'misplaced', cry:'misplaced',
  ask:'lostone strayed battery argue misplaced', gossip:'strayed argue swap', advice:'lostone battery argue drumming misplaced', warn:'drumming block shells foot flagface photobomb flagfall', callmum:'lostone', pocket:'argue chant strayed sing', sell:'lostone battery chant argue', settle:'argue boo', threat:'foot argue boo', mimic:'argue offbeat boo drumming', posing:'photobomb',
};
/** some quarrel sooner on a hot evening */
export const HOT = { insult:.22, shout:.28, shove:.24, blow:.2, threat:.1, calm:.1 };
/** how it begins there. at = only at a rally; who, to, w, does: like STARTS in minds.js; stray = somebody with a sign of the other camp comes walking */
export const STARTS = [
  { kind:'flagface', who:'has:flag', to:'person !has:flag', acc:1, w:3 }, { kind:'foot', who:'person', to:'person', acc:1, w:2.6 }, { kind:'block', who:'has:sign', to:'person !has:sign', acc:1, w:2.2 }, { kind:'drumming', who:'has:drum', to:'person !has:drum', w:2.4 }, { kind:'strayed', who:'camp !fig', does:'stray', w:2 },
  { kind:'lostone', who:'person !old !police !fig', w:1.7 }, { kind:'battery', who:'person !police', w:1.5 }, { kind:'offbeat', who:'camp', w:1.7 }, { kind:'shells', who:'person !police', to:'person', w:1.3 }, { kind:'flagfall', who:'person !police', acc:1, w:.8 }, { kind:'argue', who:'camp', to:'person !police', w:2.6 }, { kind:'photobomb', who:'person !police', to:'person has:phone', w:1.6 },
  { kind:'misplaced', who:'person !police has:phone', w:2, does:'dropit' }, { kind:'theft', who:'person single !police !fig', to:'person has:loot !old !police', w:.9, does:'take unseen' }, { kind:'flirt', who:'single !police', to:'single !police', w:1 }, { kind:'cry', who:'person !old !police', w:.4 },
].map(s => ({ ...s, at:'rally' }));
/** beginnings of the street that make no sense in a crowd */
export const NOT = new Set(['jam','fine','crash','litter','rain','wind','topple','cutin','propose','roll','snatch','loose','pee','music','lost']);
export const GOODS = { flag:['flag','דגל|הדגל','a flag'], sign:['sign','שלט|השלט','a sign'], mega:['mega','מגפון|המגפון','a megaphone'], charger:['lend','מטען נייד|המטען הנייד','a power bank','battery lostone'] };
export const ROLES = {
  signer:['הבחור עם השלט|הבחורה עם השלט', 'the man with the sign|the woman with the sign', 'camp single', 'proud .15 shy -.2', 'phone sign ?water'],
  caller:['הבחור עם המגפון|הבחורה עם המגפון', 'the man with the megaphone|the woman with the megaphone', 'camp caller single', 'proud .2 shy -.5', 'phone mega'],
  marshal:['הסדרן באפוד הצהוב|הסדרנית באפוד הצהוב', 'the steward in the yellow vest', 'camp marshal', 'lawful .3 kind .15 brave .2', 'phone water'],
};
/** the known faces (data/figures.js) for the rules: [one of them, he man|woman, en, tags, what is special, things]; old = the same for somebody of the older ones */
export const FIGS = {
  squadron:['אחד מהטייסת של שבעים ושלוש|', 'one of the squadron of seventy-three', 'old camp', 'proud .3 brave .3 funny .1', 'coffee seeds'],
  ruth:['|ד״ר רות מרמת אביב', '|Dr. Ruth of Ramat Aviv', 'old camp', 'lawful .3 proud .3 shy -.4 kind .1', 'tissue phone'],
  kibbutz:['חבר הקיבוץ עם הסנדלים|חברת הקיבוץ עם התפוזים', 'the kibbutz man in sandals|the kibbutz woman with the oranges', 'old camp', 'kind .25 funny .1', 'clementines water'],
  startup:['הבחור מהסטארט־אפ|הבחורה מהסטארט־אפ', 'the man from the start-up|the woman from the start-up', 'camp single', 'curious .2 hurry .2', 'charger phone coffee'],
  reserve:['המילואימניק עם התוף|', 'the reservist with the drum', 'camp musician single', 'brave .35 hot .15 shy -.2', 'drum water phone'],
  drums:['|אחת המתופפות', '|one of the drummers', 'camp musician', 'shy -.4 funny .15', 'drum water phone'],
  accountant:['רואה החשבון מחולון|', 'the accountant from Holon', 'camp caller', 'lawful .35 shy -.35', 'mega papers phone'],
  pink:['|הסטודנטית בוורוד', '|the student in pink', 'camp single', 'brave .2 shy -.3 funny .1', 'phone water'],
  neighbour:['השכן המקצועי|', 'the professional neighbour', 'old', 'tired .5 lawful .3 hot .2 shy -.2', 'keys phone'],
  tycoon:['הטייקון למען השוויון|', 'the tycoon for equality', 'camp', 'greedy .35 proud .4 shy -.2', 'wallet phone'],
  flare:['החמום עם האבוקה|', 'the hothead with the flare', 'camp single', 'hot .45 brave .3 lawful -.4', 'water phone'],
  fire:['הבחור מוועדת המדורה|', 'the man from the bonfire committee', 'camp', 'funny .2 curious .2', 'pita phone'],
  professor:['הפרופסור|', 'the professor', 'old camp', 'proud .3 shy -.4 curious .2', 'seeds phone'],
  shelo:['אחד האחים שלו|', 'one of the brothers Shelo', '', 'brave .4 proud .3 hot .15 lawful -.2', 'phone keys'],
  shalev:['בן דוד ממשפחת שלו|דודה ממשפחת שלו', 'a cousin of the Shalev family|an aunt of the Shalev family', 'camp', 'kind .25 shy -.3 funny .15', 'burekas pita phone'],
  van:['אחד האחים עם הרמקול|', 'one of the brothers with the loudspeaker', 'camp musician single', 'funny .25 shy -.4', 'speaker juice phone'],
  branch:['חבר סניף מאתיים וארבע עשרה|', 'branch member 214', 'old camp', 'proud .35 shy -.3', 'papers phone'],
  yeshiva:['בחור מהישיבה|', 'one of the friends from the yeshiva', 'camp', 'kind .15 funny .15 brave .1', 'water seeds phone'],
  lawyer:['עורך הדין מפתח תקווה|', 'the lawyer from Petah Tikva', 'camp', 'proud .35 shy -.4 greedy .2', 'phone papers'],
  hill:['|אחת מנשות ההסעות', '|one of the women of the four hundred rides', 'camp', 'lawful .2 kind .2 brave .2', 'papers phone water'],
  druze:['אחד מהמשלחת מהגליל|', 'one of the delegation from Galilee', 'old camp', 'kind .3 proud .25', 'coffee phone'],
  chess:['אלוף השחמט|', 'the chess player', 'old', 'curious .2 funny .15 hot .1', 'phone'],
  macher:['המאכער|', 'the macher', 'camp', 'greedy .4 proud .4 shy -.5', 'phone wallet'],
  zero:['בחור מיציע אפס|', 'a lad from Stand Zero', 'camp single', 'hot .35 brave .35 lawful -.3 funny .2', 'drum beer phone'],
};
export const OLD = { pink:['|הסבתא של הסטודנטית', "|the student's grandmother", 'old camp', 'proud .3 shy -.4 funny .2', 'tissue water'] };
/** people of a simulated rally: how many of whom, how hot, whose faces */
export const PLACES = {
  rally23:{ he:'בקפלן, במוצאי שבת,', en:'on Kaplan, on a Saturday night', road:0, heat:.21, camp:'against', people:'flagman 5 signer 3 drummer 1.4 caller .6 passer 4 grandma 1.4 grandpa 1 police 1 nurse .5 lover 1 student 1.6 techie 2 lawyer .5 kiosk .4 influencer .4 tourist .4', figs:'squadron ruth kibbutz startup reserve drums accountant pink neighbour tycoon flare fire professor shelo', things:'bin chairs' },
  rally26:{ he:'בקפלן, במוצאי שבת,', en:'on Kaplan, on a Saturday night', road:0, heat:.62, camp:'against', people:'flagman 6 signer 3 drummer 1.2 caller .6 passer 5 grandma 1 grandpa 1.2 police 1.4 nurse .5 lover .8 student 1.4 techie 1 courier .4 soldier .6 kiosk .4 taxi 0 barber .4 greengrocer .4', figs:'shalev van branch yeshiva lawyer hill professor druze chess macher zero zero shelo', things:'bin chairs' },
};
/** two lines for the fault of others: ">" = said by the one it happens to */
export const OOPS = { flagface:'>dm_myeye', foot:'>dm_myfoot', block:'>dm_myview', drumming:'>dm_myear', shells:'>dm_myshoes', photobomb:'', theft:'', argue:'' };
/** how the deeds and beginnings look: like MOVES in mindmoves.js */
export const MOVES = {
  holdback:['','stop_hand','g'], escort:['','talk_relaxed','g'], swap:['','give','a'], makeroom:['','talk_relaxed','g'], page:['','shout','g'], search:['','talk_what','g'], reunite:['hug','hug','d'], boo:['','shout','g'], outsing:['','speech_calm','l'], joinin:['','shout','g'], flagup:['','pickup','a'], ringit:['','phone_talk','h'], steward:['','stop_hand','g'], misplaced:['','facepalm','g'],
  flagface:['','',''], foot:['','stumble','a'], block:['','',''], drumming:['','',''], shells:['','talk_neutral_1','g'], flagfall:['','stumble','a'], strayed:['','talk_what','g'], lostone:['','shout','g'], battery:['','facepalm','g'], offbeat:['','shout','g'], argue:['','talk_angry','g'], photobomb:['','selfie','a'],
};
