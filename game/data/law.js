// Hospital, police and arrest: every word and every number of it.
export const WORDS = {
  wasted:{ he:'הלך עליך', en:'DOWN AND OUT' }, busted:{ he:'עוכבת לחקירה', en:'TAKEN IN' }, icu:{ he:'איכילוב, מיון', en:'Ichilov, emergency room' }, station:{ he:'השתחררת בערבות', en:'Out on bail' }, low:{ he:'כדאי לאכול משהו. בכל קיוסק יש.', en:'Eat something. Every kiosk has food.' },
};
/** what the hospital takes: share of the purse, at least, at most */
export const BILL = { share:.12, min:140, max:2400 };
export const BILLS = [
  { he:'מיון באיכילוב: {n} ₪ השתתפות עצמית. בלי טופס 17 לא מדברים.', en:'Ichilov emergency room: ₪{n} co-payment. Nobody talks to you without Form 17.' },
  { he:'תפרו, חבשו, החתימו על שישה טפסים. {n} ₪.', en:'Stitched, bandaged, six forms signed. ₪{n}.' },
  { he:'ארבע שעות במסדרון ואקמול אחד. {n} ₪, כולל חניה.', en:'Four hours in the corridor and one paracetamol. ₪{n}, parking included.' },
  { he:'הרופאה אמרה לנוח. גם הארנק צריך לנוח: {n} ₪.', en:'The doctor says you need rest. So does your wallet: ₪{n}.' },
  { he:'האחות אמרה: ״שוב?״. {n} ₪.', en:'The nurse said: "You again?" ₪{n}.' },
];
export const BROKE = { he:'אין כסף בארנק? נרשם חוב. {n} ₪ בתשלומים.', en:'Nothing in your wallet? It goes on the tab: ₪{n} in instalments.' };
/** where one wakes up: x, z, direction */
export const PLACES = { hospital:[272, -862, -1.35], station:[442, -92, -1.5] };
/** what the crew of the ambulance says */
export const CREW = {
  come:[{ he:'מד״א! לפנות מקום בבקשה!', en:'Ambulance! Make room, please!' }, { he:'זוזו רגע, תנו לעבוד!', en:'Step back, let us work!' }, { he:'מי ראה מה קרה פה?', en:'Who saw what happened here?' }],
  aid:[{ he:'שומעים אותי? לא לזוז.', en:'Can you hear me? Do not move.' }, { he:'יש דופק. חבישת לחץ, מהר.', en:'There is a pulse. Pressure bandage, quick.' }, { he:'איך קוראים לך? איזה יום היום?', en:'What is your name? What day is it?' }, { he:'נושמים איתי. יופי. עוד פעם.', en:'Breathe with me. Good. Once more.' }],
  dead:[{ he:'אין דופק. שעת מוות, תרשום.', en:'No pulse. Write down the time.' }, { he:'איחרנו. מצטערים.', en:'We were too late. We are sorry.' }],
  go:[{ he:'לאיכילוב. תודיע שאנחנו בדרך.', en:'To Ichilov. Tell them we are on our way.' }, { he:'על שלוש. אחת, שתיים...', en:'On three. One, two...' }],
};
/** wanted points at which the next of the five lights goes on */
export const LEVELS = [0, 7, 26, 48, 70, 92];
/** points for a deed. head = share when the other one began, cop = more when it is an officer, max = how much one person can add */
export const DEED = { fist:5, throw:6, paint:2, gas:5, taser:8, flare:4, bat:11, blade:19, gun:26, car:12, fall:0, dead:30, cop:15, carjack:14, theft:9, vandal:2, weapon:7, gunout:28, shot:14, blast:30, cophit:9, head:.3, max:26 };
/** seconds without being seen until the search ends, and the size of the searched area in metres, by level */
export const COOL = [0, 16, 26, 38, 52, 70], AREA = [0, 45, 70, 95, 125, 160];
/** who comes. cars at the same time, their types, top speed in m/s, seconds between two of them, what the crew wears, tools: t taser, p pistol, r rifle; ram = they push a fleeing car */
export const SQUAD = [
  null,
  { n:1, cars:['police'], top:16, gap:9, kit:'patrol', tools:'' },
  { n:2, cars:['police','police'], top:21, gap:7, kit:'patrol', tools:'t' },
  { n:3, cars:['policebike','police','policebike'], top:25, gap:6, kit:'unit', tools:'t', ram:.5 },
  { n:4, cars:['police','policebike','police','policebike'], top:28, gap:5, kit:'unit', tools:'tp', ram:.8 },
  { n:5, cars:['police','police','policebike','police','policebike'], top:31, gap:4, kit:'unit', tools:'pr', ram:1 },
];
/** what an officer has on: name of the thing, place */
export const KIT = { patrol:[['police_cap','head']], unit:[['helmet_riot','head']] };
/** officers on foot at the same time, by strength of the computer */
export const MEN = { low:6, medium:8, high:10, ultra:12 };
/** bail: at least, share of the purse, at most, by level; the first level is a ticket on the spot */
export const BAIL = [null, { min:250, share:0, max:250 }, { min:600, share:.06, max:3000 }, { min:1400, share:.10, max:7000 }, { min:2800, share:.14, max:16000 }, { min:5000, share:.18, max:30000 }];
/** what somebody says into the phone while it is still ringing in the control room; who reaches them in time is not reported */
export const CALLS = {
  fight:[
    { he:'משטרה? יש פה קטטה ברחוב. לא, לא מצלמים סדרה.', en:'Police? There is a fight in the street. No, nobody is filming a series.' },
    { he:'שלום, מאה? כן, ממתינים. ... עדיין ממתינים.', en:'Hello, police? Yes, holding. ... Still holding.' },
    { he:'הולכים פה מכות ליד הקיוסק. איזה קיוסק? הקיוסק!', en:'They are fighting next to the kiosk. Which kiosk? The kiosk!' },
    { he:'משטרה? תשלחו מישהו. ושיביא גם קרח.', en:'Police? Send somebody. And have them bring ice.' },
    { he:'לא מתערבים, רק מדווחים. כן, תרשום: מכות.', en:'We are not getting involved, only reporting. Yes, write down: a brawl.' },
  ],
  car:[
    { he:'משטרה? דרסו פה מישהו! לא, לא חניה! דרסו!', en:'Police? Somebody has been run over! No, not parking! Run over!' },
    { he:'פגיעה וברח! הצלחתי לראות חצי מספר. החצי השני זה ניחוש.', en:'Hit and run! I got half the number plate. The other half is a guess.' },
  ],
  gun:[
    { he:'משטרה? {st}, אקדח שלוף. {look}. לא, לא צילומים!', en:'Police? {st}, a gun in the hand. {look}. No, not a film!' },
    { he:'יש פה מישהו עם אקדח, {st}. {look}. כן, אני מאחורי עץ. עץ דק.', en:'There is somebody with a gun, {st}. {look}. Yes, I am behind a tree. A thin tree.' },
    { he:'מאה? {st}. נשק ביד. {look}. בלי לעצור לקפה בדרך.', en:'Police? {st}. A weapon in the hand. {look}. And no coffee stop on the way.' },
  ],
  shot:[
    { he:'ירו פה! {st}! {look}! מהר!', en:'Somebody fired a shot! {st}! {look}! Quick!' },
    { he:'שמעתי ירייה, {st}. לא, לא חתונה. ירייה!', en:'I heard a shot, {st}. No, not a wedding. A shot!' },
    { he:'משטרה! יריות! {st}! כולם רצים! {look}!', en:'Police! Shots! {st}! Everybody is running! {look}!' },
  ],
  weapon:[
    { he:'יש פה מישהו עם נשק! תביאו את כולם!', en:'There is somebody with a weapon here! Send everybody!' },
    { he:'משטרה, מהר! לא, אי אפשר לדבר בקול!', en:'Police, quick! No, I cannot speak up!' },
  ],
  theft:[
    { he:'גנבו פה אוטו! מתחת לאף! כן, האף שלי!', en:'A car has just been stolen! From under my nose! Yes, mine!' },
    { he:'משטרה? גניבה. כן, עכשיו. כן, מול כולם. כן, צילמו.', en:'Police? A theft. Yes, now. Yes, in front of everybody. Yes, they filmed it.' },
  ],
  dead:[
    { he:'משטרה ומד״א! הוא לא זז! מהר!', en:'Police and an ambulance! He is not moving! Hurry!' },
    { he:'תבואו עכשיו. עכשיו! יש פה הרוג.', en:'Come now. Now! Somebody has been killed.' },
  ],
};
/** the police against a gun: far = metres at which they act, ring = the distance they keep, then seconds of calling, seconds after the shot into the air, seconds at the legs; hurry = the clock when he aims at one of them, miss = how badly they aim (radians) */
export const FORCE = { far:48, ring:12, call:5, air:4.5, legs:8, hurry:1.7, miss:.045 };
export const SHOUT = {
  drop:[{ he:'עצור, משטרה! לזרוק את האקדח!', en:'Stop, police! Drop the gun!' }, { he:'אקדח על הרצפה! ידיים למעלה!', en:'Gun on the ground! Hands up!' }, { he:'משטרה! לא לזוז! לזרוק את הנשק!', en:'Police! Do not move! Drop the weapon!' }],
  air:[{ he:'פעם אחרונה! יורים באוויר!', en:'Last time! Firing into the air!' }], legs:[{ he:'יורים לרגליים!', en:'Firing at the legs!' }, { he:'לרגליים! רק לרגליים!', en:'The legs! Only the legs!' }],
  hands:[{ he:'ידיים למעלה! שיראו אותן!', en:'Hands up! Where we can see them!' }, { he:'ידיים! לאט! לאט!', en:'Hands! Slowly! Slowly!' }], good:[{ he:'יופי. לא לזוז. אף אחד לא נפגע היום.', en:'Good. Do not move. Nobody gets hurt today.' }],
};
export const NOTE = {
  crowd:{ he:'אלפי אנשים שם קדימה. אקדח ביד = הערב נגמר לכולם. {key} = להחזיר למקום.', en:'Thousands of people ahead. A gun in the hand = the evening is over for everybody. {key} = put it away.' }, sure:{ he:'פה? בין אלפי אנשים? לחיצה נוספת = הערב נגמר.', en:'Here? Among thousands of people? Press again = the evening is over.' },
  hands:{ he:'{key} = לזרוק את האקדח ולהרים ידיים. אז לא יורים.', en:'{key} = drop the gun and raise the hands. Then nobody shoots.' }, kept:{ he:'האקדח נשאר אצל המשטרה. גם הקבלה.', en:'The gun stayed with the police. So did the receipt.' },
  called:{ he:'מישהו הזמין משטרה', en:'Somebody has called the police' }, cut:{ he:'השיחה נותקה. אף אחד לא בא.', en:'The call was cut off. Nobody is coming.' }, cool:{ he:'ירדו ממך. בינתיים.', en:'They have lost you. For now.' },
  freeze:{ he:'לעמוד במקום = הולכים איתם בשקט', en:'Stand still = go along quietly' }, taken:{ he:'הכלים נשארו בתחנה, לראיות.', en:'Your tools stay at the station, as evidence.' },
};
/** the ticket on the spot */
export const TICKETS = [
  { he:'דו״ח על התקהלות אסורה של אגרופים: {n} ₪.', en:'Ticket for unlawful assembly of fists: ₪{n}.' },
  { he:'הפרת הסדר הציבורי: {n} ₪. ערעור בטופס, הטופס באתר, האתר נפל.', en:'Disturbing the peace: ₪{n}. Appeals by form, the form is on the website, the website is down.' },
  { he:'{n} ₪ וזהו. ״היום יום טוב שלי״, אמרו במשטרה.', en:'₪{n} and that is it. "I am having a good day", said the police.' },
];
/** after the station */
export const FINES = [
  { he:'ערבות: {n} ₪. ארבע שעות, שישה קפה שחור, אפס סוכר.', en:'Bail: ₪{n}. Four hours, six black coffees, no sugar.' },
  { he:'נחקרת, צולמת, חתמת. {n} ₪ ועוד שיחה עם פקידת מעצרים.', en:'Questioned, photographed, signed. ₪{n} and a talk with the custody clerk.' },
  { he:'{n} ₪ בערבות. בתחנה שמרו לך את הכיסא.', en:'₪{n} bail. The station is keeping your chair.' },
  { he:'השופטת אמרה ״שוב?״, הפרקליט אמר ״לא שוב״. {n} ₪.', en:'The judge said "again?", your lawyer said "not again". ₪{n}.' },
];
