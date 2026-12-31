// When and where somebody stands up for something: small gatherings by weekday and hour, the Saturday evening on Kaplan, and the days that are different from the others (played by js/crowd/calendar.js).
// Days: 0 = Sunday ... 5 = Friday, 6 = Saturday. Both sides get the same number of rows and the same weight; what is drawn today makes the other side more likely tomorrow.
const PI = Math.PI;
/** places: at = [x, z, where the front looks]; shape = how they stand there (nothing: as the group likes it); max = people who find room */
export const SPOTS = {
  habima:{ he:'כיכר הבימה', en:'Habima Square', at:[-601,26.4,2.7], max:60 },
  rabin:{ he:'כיכר רבין', en:'Rabin Square', at:[-529,-880,PI/2], max:60 },
  cityhall:{ he:'רחבת העירייה', en:'the City Hall plaza', at:[-535,-914,0], max:60 },
  dizengoff:{ he:'כיכר דיזנגוף', en:'Dizengoff Square', at:[-1121,-566,.7], max:34 },
  cinema:{ he:'רחבת הסינמטק', en:'the Cinematheque plaza', at:[-306,255,-1.2], max:40 },
  carlebach:{ he:'תחנת קרליבך', en:'Carlebach station', at:[-180,312,PI/2], max:44 },
  court:{ he:'פינת בית המשפט', en:'the corner of the courthouse', at:[189,-634,.7], max:34 },
  hospital:{ he:'הכניסה לבית החולים', en:'the hospital entrance', at:[240,-863,PI/2], max:26 },
  corner_l:{ he:'קפלן פינת אבן גבירול', en:'the corner of Kaplan and Ibn Gabirol', at:[-400.6,-37,-PI/2], shape:'row', max:16 },
  corner_r:{ he:'אבן גבירול פינת קפלן', en:'the corner of Ibn Gabirol and Kaplan', at:[-391,-85.6,0], shape:'row', max:16 },
  sarona:{ he:'שדרת שרונה', en:'the avenue of Sarona', at:[97,74,PI/2], max:30 },
  rothschild:{ he:'שדרות רוטשילד', en:'Rothschild Boulevard', at:[-739,385,.35], max:26 },
  benzion:{ he:'שדרות בן ציון', en:'Ben Zion Boulevard', at:[-899.5,-52,1], max:22 },
  bridge:{ he:'גשר קפלן', en:'the Kaplan bridge', at:[642,1.4,-.34], shape:'rail', max:14 },
  // where a march begins and where it ends
  square:{ he:'כיכר הבימה', en:'Habima Square', at:[-581,9,PI/2], max:46 },
  kaplan:{ he:'קפלן', en:'Kaplan Street', at:[-366,-66,PI], max:46 },
};
/** rows: [group of groups.js, places, days, earliest hour, latest hour to begin, hours it lasts, weight] */
const WEEK = [0,1,2,3,4];
export const ROWS = [
  // for the government of the year
  ['purple', ['habima','dizengoff','cinema'], [...WEEK, 6], 16, 18, 4, 3], ['white', ['habima','rothschild','benzion'], [2,5], 10, 12, 4, 2], ['reserve_l', ['dizengoff','rothschild','cinema'], WEEK, 16, 18, 4, 2],
  ['friday_l', ['corner_l'], [5], 10.5, 11, 4, 6], ['bridge_l', ['bridge'], [4,5,6], 9, 16, 4, 2],
  // against it
  ['youth', ['dizengoff','habima','cinema'], [...WEEK, 6], 16, 18, 4, 3], ['mothers', ['rabin','cityhall','court'], [2,3,5], 10, 16, 4, 2], ['reserve_r', ['carlebach','rothschild','rabin'], WEEK, 16, 18, 4, 2],
  ['friday_r', ['corner_r'], [5], 10.5, 11, 4, 6], ['bridge_r', ['bridge'], [3,4,5], 9, 16, 4, 2],
  // about something else
  ['teachers', ['cityhall','rabin'], WEEK, 13, 16, 4, 1.4], ['doctors', ['hospital'], WEEK, 11, 16, 5, 1.6], ['taxi', ['sarona','cityhall'], WEEK, 9, 12, 4, 1.2], ['tenants', ['rothschild','cityhall'], WEEK, 16, 18, 5, 1.2],
  ['animals', ['dizengoff','rabin'], [5,6], 9, 12, 5, 1.6], ['climate', ['rabin','sarona','carlebach'], [4,5], 10, 14, 4, 1.4], ['rail_for', ['carlebach'], WEEK, 8, 16, 4, 1], ['rail_against', ['benzion','carlebach'], WEEK, 8, 16, 4, 1], ['candles', ['habima','rabin','cinema'], [...WEEK, 6], 18.5, 19.5, 3, 1.2],
];
/** how many of them on a day of the week, without the special ones */
export const COUNT = [2, 2, 3, 3, 3, 4, 2];
/** days that are different: p = how likely on a day, days = on which ones, gap = days that lie at least between two of them */
/** marches: from where to where (names of SPOTS), who walks, how many */
export const MARCHES = { ways:[['square','kaplan']], types:['purple','youth','reserve_l','reserve_r','white','mothers','teachers','climate'], n:[32,46], wait:75 };
export const SPECIAL = {
  march:{ days:[0,1,2,3,4], p:.14, gap:4, at:[16.5, 18.5] },
  strike:{ days:[0,1,2,3], p:.07, gap:12 }, camp:{ days:[0,1,2,3,4], p:.06, gap:14, last:[3,5] }, block:{ days:[0,1,2,3,4], p:.07, gap:8, at:[16.5, 17.5] }, party:{ days:[1,2,3,4], p:.06, gap:11, at:[19.5, 20.5] },
};
/** the Saturday evening: none = no rally at all, alarm = share of those because of the Home Front Command, right = how often it is the right (2026) and not the left (2023), counter = the other side stands two corners away, rain = it rains */
export const SATURDAY = { from:19, to:24, shut:18.5, none:.07, alarm:.4, right:.34, counter:.55, rain:.16, spots:['habima','cinema'], types:{ 2023:['youth','reserve_r','mothers'], 2026:['purple','reserve_l','white'] } };
/** who writes to the phone, and what */
export const FROM = { city:{ he:'מוקד העירייה', en:'City hotline', col:'#5fb4c9' }, road:{ he:'עדכוני תנועה', en:'Traffic news', col:'#e0a33a' }, group:{ he:'הקבוצה של הבניין', en:'The group of the building', col:'#9ec46a' } };
export const NEWS = {
  rally:[['road','הערב ב־19:00 הפגנה גדולה בקפלן. הרחוב נסגר ב־18:30, ומי שחונה שם, חונה שם עד חצות.','Tonight at 19:00 a big demonstration on Kaplan. The street closes at 18:30, and whoever parks there parks there until midnight.'],['road','הפגנה בקפלן הערב. מומלץ להגיע ברכבת, באוטובוס או ברגליים, בסדר הזה.','A demonstration on Kaplan tonight. Best come by train, bus or on foot, in that order.'],['group','מישהו הולך הערב לקפלן? יש לי שני כיסאות מתקפלים וסיר מרק.','Is anybody going to Kaplan tonight? I have two folding chairs and a pot of soup.']],
  right:[['road','הערב ב־19:00 הימין מפגין בקפלן. הרחוב נסגר ב־18:30, בדיוק כמו בשבוע שעבר, רק שהשלטים התחלפו.','Tonight at 19:00 the right demonstrates on Kaplan. The street closes at 18:30, exactly like last week, only the signs have changed.'],['group','הערב בקפלן הפגנה של הצד השני. החניה, מתברר, תפוסה גם בלי קשר לדעות.','Tonight on Kaplan the other side demonstrates. The parking spaces, it turns out, are taken whatever the opinion.']],
  small:[['road','הערב הפגנה בקפלן, קטנה מהרגיל. הרחוב נסגר בכל זאת, כי ככה זה רחוב.','A demonstration on Kaplan tonight, smaller than usual. The street closes all the same, that is what streets do.']],
  rain:[['road','הערב הפגנה בקפלן, ולפי התחזית גם גשם. למטריות אין דעה פוליטית, תביאו.','A demonstration on Kaplan tonight, and rain by the forecast. Umbrellas have no political opinion, bring one.']],
  none:[['city','הערב אין הפגנה בקפלן. המארגנים הודיעו שגם הם צריכים פעם לישון.','No demonstration on Kaplan tonight. The organisers say they too have to sleep some time.'],['group','אין הפגנה היום. קפלן פתוח. אני לא יודע מה לעשות עם עצמי.','No demonstration today. Kaplan is open. I do not know what to do with myself.']],
  alarm:[['city','ההתקהלות הערב בקפלן בוטלה לפי הנחיות פיקוד העורף. לשהות ליד מרחב מוגן ולשמור זה על זה.','The gathering on Kaplan tonight is cancelled on the instructions of the Home Front Command. Stay near a shelter and look after each other.']],
  shut:[['road','קפלן נסגר עכשיו לתנועה, מאבן גבירול עד בגין. עוקפים דרך קרליבך, או מוותרים.','Kaplan is closing to traffic now, from Ibn Gabirol to Begin. Go round by Carlebach, or give up.']],
  open:[['road','קפלן פתוח לתנועה. מצא חניה: אף אחד.','Kaplan is open to traffic. Number of people who found a parking space: none.']],
  strike:[['city','היום שביתה: מורים, מתמחים ונהגי מוניות עומדים ברחוב. המעלית בעירייה, כרגיל, שובתת בלי קשר.','Strike today: teachers, junior doctors and taxi drivers are in the street. The lift at City Hall is on strike as usual, for no reason.']],
  camp:[['group','הקימו אוהלים בשדרות רוטשילד. מישהו כבר שאל כמה עולה אוהל שני חדרים.','Tents have gone up on Rothschild Boulevard. Somebody has already asked what a two-room tent costs.']],
  march:[['road','צעדה יוצאת עוד מעט מהבימה לקפלן. מי שנוהג מאחוריה, נוהג בקצב של תוף.','A march is about to set off from Habima to Kaplan. Whoever drives behind it drives at the pace of a drum.'],['group','יש צעדה מהבימה לקפלן. הולכים באמצע הכביש, זה המקום היחיד בעיר שאין בו קורקינטים.',"There's a march from Habima to Kaplan. They walk in the middle of the road, the only place in the city without scooters."]],
  block:[['road','איילון דרום חסום ליד מחלף השלום, מפגינים על הכביש. הזמן המשוער: כן.','Ayalon south is blocked near the HaShalom junction, demonstrators are on the road. Estimated time: yes.']],
  party:[['group','הקבוצה של השכונה עלתה ליגה! כולם לכיכר רבין, מי שיש לו תוף, שיביא. מי שאין לו, גם סיר טוב.','The team of the neighbourhood went up a league! Everybody to Rabin Square, bring a drum. If you have none, a pot will do.']],
};
/** the page on the phone */
export const PAGE = { t:{ he:'מה קורה', en:"What's on" }, flash:{ he:'מבזק', en:'News flash' }, voice:{ he:'הרדיו', en:'The radio' }, none:{ he:'היום אף אחד לא עומד בשום מקום. גם זה קורה.', en:'Nobody stands anywhere today. That happens too.' }, now:{ he:'עכשיו', en:'now' }, done:{ he:'נגמר', en:'over' }, rally:{ he:'מחאת השמאל בקפלן', en:'The left on Kaplan' }, right:{ he:'מחאת הימין בקפלן', en:'The right on Kaplan' }, block:{ he:'איילון חסום', en:'The Ayalon is blocked' }, led:{ he:'הדרך מסומנת במפה', en:'The way is on the map' } };
