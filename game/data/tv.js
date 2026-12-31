// Television of the hero's home: channels, who appears where, what is written on the screen. The spoken lines are in data/dialogue/tv.js (id = show _ round _ number + letter of the speaker), the picture is made in ui/tvstage.js.
// Everybody here is invented. Real events only from the archive in docs/PLAN.md: with date, without a side, names only as text.
const L = (he, en) => ({ he, en });
/** set = where it plays; talk = lines of the show; c = colours; seat = everybody sits */
export const CHANS = [
  { id:'dk', kind:'news', ...L('ערוץ הדקל', 'Palm Channel'), now:L('חדשות', 'News'), c:['#0f5c4a','#f0d9a2'], set:'palm', bug:'הדקל' },
  { id:'sd', kind:'news', ...L('טלוויזיית השדרה', 'Boulevard TV'), now:L('הרגע!', 'This moment!'), c:['#3c1450','#c8f04a'], set:'flash', bug:'השדרה' },
  { id:'pn', kind:'talk', ...L('ערוץ הוויכוח', 'Argument Channel'), now:L('כולם מדברים', 'Everybody Talks'), c:['#16284a','#e8703a'], set:'panel', bug:'ויכוח', talk:{ 2023:'tv_p23', 2026:'tv_p26' }, sub:{ 2023:L('שבועות הרפורמה', 'The weeks of the reform'), 2026:L('מיוחד: אחרי הבחירות', 'Special: after the election') } },
  { id:'ck', kind:'talk', ...L('ערוץ הסיר', 'The Pot Channel'), now:L('מי שרף?', 'Who Burnt It?'), c:['#a8321e','#ffd86a'], set:'kitchen', bug:'הסיר', talk:'tv_ck' },
  { id:'rl', kind:'talk', ...L('ריאליטי בית', 'Reality Home'), now:L('דירה לחמישה', 'Flat for Five'), c:['#d8307a','#ffe14a'], set:'five', bug:'ריאליטי', talk:'tv_rl' },
  { id:'fb', kind:'talk', ...L('ספורט תשעים', 'Sport Ninety'), now:L('דקה תשעים ושבע', 'Minute Ninety-Seven'), c:['#0c3a1c','#f4f4ea'], set:'pitch', bug:'ספורט 90', talk:'tv_fb' },
  { id:'nt', kind:'talk', ...L('טבע עירוני', 'Urban Nature'), now:L('חיות העיר', 'Animals of the City'), c:['#24452c','#f2e6c0'], set:'street', bug:'טבע', talk:'tv_nt' },
  { id:'sh', kind:'talk', ...L('קנייה חיה', 'Live Shopping'), now:L('רק הלילה!', 'Tonight Only!'), c:['#c8102e','#ffe600'], set:'shop', bug:'קנייה', talk:'tv_sh' },
  { id:'mu', kind:'talk', ...L('ערוץ העיר', 'City Channel'), now:L('שירות לתושבים', 'Service for residents'), c:['#0a4a7a','#e8f2f6'], set:'board', bug:'העיר', talk:'tv_mu' },
  { id:'dr', kind:'talk', ...L('קולנוע לילה', 'Night Cinema'), now:L('הגשם של אתמול, 1958', 'Yesterday\'s Rain, 1958'), c:['#1a1a1a','#e6e6e6'], set:'noir', bug:'קולנוע', talk:'tv_dr', bw:1 },
  { id:'sq', kind:'live', ...L('הצומת', 'The Junction'), now:L('שידור חי מקפלן', 'Live from Kaplan'), c:['#1c1c1c','#ff3b30'], set:'live', bug:'הצומת' },
];
/** speakers: av = figure, at = place in the set, n = name, r = what is written below, tint = clothes, look = hair, beard, age ... (names of actors/looks.js), wear = worn or held (names of actors/bodies.js), body = clips while silent */
export const WHO = {
  dk:{ a:{ av:'business_female_02', at:'desk', n:L('נורית ברוש', 'Nurit Brosh'), look:{ hair:'chestnut', age:.15 }, r:L('חדשות הדקל', 'Palm News') }, r:{ av:'male_adult_08', at:'field', n:L('אורן שקדי', 'Oren Shkedi'), look:{ beard:'short' }, r:L('כתבנו בשטח', 'Our reporter in the field'), mic:1 } },
  sd:{ a:{ av:'business_male_06', at:'desk', n:L('זיו סופה', 'Ziv Sufa'), look:{ vol:2, sides:1 }, r:L('הרגע!', 'This moment!'), tint:[92,28,120], hot:1 }, r:{ av:'female_adult_05', at:'field', n:L('שחר בזק', 'Shahar Bazak'), r:L('בלב האירוע', 'In the heart of it'), mic:1, hot:1 } },
  pn:{ h:{ av:'female_adult_13', at:'p2', n:L('דפנה שקט', 'Dafna Sheket'), look:{ hair:'pepper', age:.35 }, r:L('מנחה', 'Host') },
    l:{ av:'male_adult_11', at:'p0', n:L('יואב סבג', 'Yoav Sabag'), look:{ hair:'dark', beard:'full', age:.3 }, r:{ 2023:L('ממארגני המחאה', 'One of the organisers of the protest'), 2026:L('הצביע לקואליציה החדשה', 'Voted for the new coalition') }, hot:1 },
    m:{ av:'female_adult_04', at:'p1', n:L('מיכל הדר', 'Michal Hadar'), look:{ hair:'ginger' }, r:{ 2023:L('נגד הרפורמה', 'Against the reform'), 2026:L('פעילת מחאה לשעבר', 'Former protest activist') }, hot:1 },
    r:{ av:'male_adult_14', at:'p3', n:L('אלי רוזן', 'Eli Rosen'), look:{ hair:'dark', beard:'short', grey:1, age:.45 }, r:{ 2023:L('בעד הרפורמה', 'For the reform'), 2026:L('ממארגני הפגנות הימין', 'One of the organisers of the right-wing rallies') }, hot:1 },
    s:{ av:'female_adult_17', at:'p4', n:L('אורלי הדס', 'Orly Hadas'), look:{ hair:'blond', age:.3 }, r:{ 2023:L('פרשנית, בעד הרפורמה', 'Commentator, for the reform'), 2026:L('נגד הממשלה החדשה', 'Against the new government') }, hot:1 } },
  ck:{ h:{ av:'female_adult_08', at:'host', n:L('רותם פלד', 'Rotem Peled'), r:L('מנחה', 'Host'), tint:[214,60,46] }, a:{ av:'female_adult_13', at:'left', n:L('מירי', 'Miri'), look:{ hair:'wine', age:.55, belly:.5 }, r:L('נהגת אוטובוס', 'Bus driver'), tint:[60,96,140], idle:['work_counter','work_mid'] }, b:{ av:'business_male_04', at:'right', n:L('גיא', 'Guy'), look:{ beard:'stubble' }, r:L('רואה חשבון', 'Accountant'), idle:['work_counter','g_count'] }, c:{ av:'male_adult_05', at:'judge', n:L('שף ברנז׳ה', 'Chef Branja'), look:{ hair:'pepper', beard:'moustache', belly:.9, heavy:.8, age:.4 }, r:L('שופט', 'Judge'), tint:[236,234,226] } },
  rl:{ a:{ av:'female_adult_12', at:'booth', n:L('ליאת', 'Liat'), look:{ hair:'blond' }, r:L('מאלפת כלבים', 'Dog trainer'), sit:1, tint:[236,120,70] }, b:{ av:'male_adult_16', at:'booth', n:L('נדב', 'Nadav'), look:{ hair:'dark', beard:'full' }, r:L('מוזיקאי, בקרוב', 'Musician, soon'), sit:1, tint:[70,120,200] }, c:{ av:'female_adult_15', at:'booth', n:L('סתיו', 'Stav'), look:{ hair:'pink' }, r:L('רוחנית, בדרך', 'Spiritual, on the way'), sit:1, tint:[120,190,150] } },
  fb:{ h:{ av:'male_adult_08', at:'desk', n:L('מוקי אבן', 'Moki Even'), look:{ hair:'pepper', sides:1, beard:'stubble', age:.35 }, r:L('מנחה', 'Host'), tint:[40,60,96] }, a:{ av:'male_adult_14', at:'left', n:L('אבנר קרן', 'Avner Keren'), look:{ hair:'grey', beard:'moustache', grey:1, age:.85, belly:.8, heavy:.6 }, r:L('פרשן, 212 הופעות', 'Pundit, 212 caps'), hot:1 }, b:{ av:'business_male_04', at:'right', n:L('שוקי נבדל', 'Shuki Nivdal'), look:{ beard:'goatee', grey:1, age:.5 }, r:L('פרשן, 3 הופעות', 'Pundit, 3 caps') } },
  nt:{},
  sh:{ a:{ av:'female_adult_05', at:'left', n:L('פאני', 'Fanny'), look:{ hair:'platinum', vol:2, age:.3 }, r:L('רק הלילה!', 'Tonight only!'), tint:[230,40,110], hot:1 }, b:{ av:'male_adult_03', at:'right', n:L('ז׳קי', 'Jackie'), look:{ beard:'moustache', belly:.7 }, r:L('מבין בזה', 'Knows about it'), hot:1 } },
  mu:{},
  dr:{ m:{ av:'male_adult_03', at:'man', n:L('הוא', 'He'), look:{ hair:'black', beard:'moustache' }, r:L('', ''), body:['idle_pockets'] }, w:{ av:'female_adult_15', at:'woman', n:L('היא', 'She'), look:{ hair:'black', vol:2 }, r:L('', '') } },
};
/** extras of the nature film and of the flat for five: figures without lines, by round of the show; walk = [from x, to x, seconds] */
export const EXTRA = {
  nt_1:[{ av:'male_adult_12', at:'walker', clip:['walk_slow','search_pockets','look_watch','fid_look_1','facepalm'], walk:[-2.4, 1.0, 9] }],
  nt_3:[{ av:'female_adult_13', at:'granny', look:{ hair:'white', age:1, stoop:.7, belly:.5 }, clip:['shake_head','g_enough','idle_angry'] }],
  nt_4:[{ av:'male_adult_06', at:'t0', clip:['sit_table','sit_table_look'] }, { av:'female_adult_08', at:'t1', clip:['sit_table','sit_coffee'] }, { av:'male_adult_20', at:'t2', clip:['sit_table','sit_phone'] }, { av:'female_adult_05', at:'waitress', clip:['walk_slow','idle_waiting','g_what'], walk:[2.6, 1.2, 4], tint:[30,30,34] }],
  rl_x:[{ av:'female_adult_12', at:'sofa0', look:{ hair:'blond' }, clip:['sit_relaxed','sit_look','sit_phone'], tint:[236,120,70] }, { av:'male_adult_16', at:'fridge', look:{ hair:'dark', beard:'full' }, clip:['eat','fid_look_1','idle_neutral_2'], tint:[70,120,200] }, { av:'female_adult_15', at:'room', look:{ hair:'pink' }, clip:['think','talk_sad','g_heaven'], tint:[120,190,150] }],
};
/** what the city hall shows while the voice speaks: icon, title, small lines */
export const SLIDES = {
  mu_1:[ 'works', L('עבודות ברחובכם', 'Works in your street'), [L('יסתיימו: במועדן', 'End: on schedule'), L('המועד: בסיום', 'Schedule: at the end')] ],
  mu_2:[ 'bus', L('קו 142: שינוי מסלול', 'Line 142: new route'), [L('עובר ברחוב המקביל', 'Through the parallel street'), L('או בזה שאחריו', 'or the one after that')] ],
  mu_3:[ 'park', L('איפה מותר לחנות', 'Where one may park'), [L('כחול־לבן: עם תו', 'Blue and white: with a permit'), L('אדום־לבן: לא', 'Red and white: no')] ],
  mu_4:[ 'cat', L('השכנים ההולכים על ארבע', 'Neighbours on four legs'), [L('מחוסנים, מסורסים', 'Vaccinated, neutered'), L('ומודעים לזכויותיהם', 'and aware of their rights')] ],
  mu_5:[ 'rain', L('מוכנים לחורף', 'Ready for winter'), [L('הניקוז נוקה', 'Drains cleaned'), L('סירות: מוקד 106', 'Boats: call 106')] ],
};
/** goods of the shopping channel, by round: name, old price, new price */
export const GOODS = {
  sh_1:[L('שכנית, המחצלת שמדברת', 'Neighbourina, the talking mat'), 399, 149], sh_2:[L('סכין לכל החיים', 'A knife for a lifetime'), 289, 99], sh_3:[L('כורסת 32 התוכניות', 'The armchair of 32 programmes'), 8990, 3990], sh_4:[L('קרם אתמול', 'Yesterday Cream'), 450, 119],
};
/** commercials: brand, ground and ink, line below, mark in assets/tex/marks.webp */
export const ADS = {
  ad_1:['וולט', 'WOLT', '#00c2e8', '#ffffff', L('כי מגיע לך', 'Because you deserve it'), 'wolt'], ad_2:['קוקה־קולה', 'COCA-COLA', '#e61a27', '#ffffff', L('שלוש שניות שמחה', 'Three seconds of joy'), 'cocacola'], ad_3:['בנק לאומי', 'BANK LEUMI', '#0a6fc2', '#ffffff', L('הכסף שלכם. הקפה עלינו', 'Your money. Coffee on us')], ad_4:['גט', 'GETT', '#ffc800', '#111111', L('ארבע דקות', 'Four minutes'), 'gett'], ad_5:['נביעות', 'NEVIOT', '#ffffff', '#1560ac', L('יש בזה מים', 'There is water in it'), 'neviot'],
};
/** archive cards: day, place */
export const ARCHIVE = {
  y0107:['7.1.2023', L('הבימה', 'Habima')], y0114:['14.1.2023', L('תל אביב', 'Tel Aviv')], y0311:['11.3.2023', L('ברחבי הארץ', 'Across the country')], y0326:['26.3.2023', L('נתיבי איילון', 'Ayalon Highway')], y0723:['23.7.2023', L('קפלן', 'Kaplan')],
  z1027:['27.10.2026', L('יום הבחירות', 'Election day')], z1210:['10.12.2026', L('הכנסת: גדי איזנקוט הושבע', 'Knesset: Gadi Eisenkot sworn in')], z1212:['12.12.2026', L('קפלן ואיילון', 'Kaplan and Ayalon')], z1219:['19.12.2026', L('קפלן', 'Kaplan')], z1226:['26.12.2026', L('קפלן', 'Kaplan')],
};
/** story of the news = lines (dk_<k>_…, sd_<k>_…) and headline of data/press.js; w = weight, from the event kinds of data/minds.js */
export const STORY = {
  rally:{ h:'protest_big', w:9 }, block:{ h:'traffic_jam', w:8 }, death:{ h:'death', w:10, sober:2 }, hit:{ h:'hit', w:8, sober:1 }, chase:{ h:'chase', w:7 }, crash:{ h:'crash', w:5 }, fire:{ h:'fire', w:6 }, theft:{ h:'theft', w:4 }, good:{ h:'kindness', w:6 }, jam:{ h:'traffic_jam', w:2 }, power:{ h:'power_cut', w:4 }, arrest:{ h:'arrest', w:5 }, dance:{ h:'dance', w:4 }, shots:{ h:'shots', w:8, sober:1 }, row:{ h:'row', w:3 }, love:{ h:'love', w:5 },
};
/** headlines that data/press.js does not have; same slots */
export const HEADS = {
  hit:[L('נפגע אחד בתאונה ב{street}. הנסיבות נבדקות', 'One person hurt in a road accident near {street}. The circumstances are being checked')],
  shots:[L('דיווח על ירי ב{street}. האזור סגור', 'Report of shots near {street}. The area is closed'), L('ירי ב{street}. המשטרה במקום', 'Shots near {street}. Police at the scene')],
  row:[L('ויכוח ב{street} נמשך {count} דקות. הנושא: מי התחיל', 'Argument near {street} lasts {count} minutes. Subject: who started it'), L('צעקות ב{street}. הסיבה נשכחה, העיקרון נשאר', 'Shouting near {street}. The reason is forgotten, the principle remains'), L('ריב ב{street}: {count} צדדים, כולם צודקים', 'Quarrel near {street}: {count} sides, all of them right')],
  love:[L('נשיקה ב{street} עצרה מדרכה שלמה. אף אחד לא התלונן', 'A kiss near {street} stops a whole pavement. Nobody complained'), L('רומנטיקה ב{street}: {count} אנשים צילמו, אחד בכה', 'Romance near {street}: {count} people filmed, one cried')],
};
/** things to put into {thing} of a headline */
export const THINGS = [L('עמוד תאורה', 'a lamp post'), L('ספסל', 'a bench'), L('פח ירוק', 'a green bin'), L('קורקינט', 'a scooter')];
/** running text between the stories */
export const TICKER = {
  any:[L('קו 142: עיכובים. גם המידע על העיכובים מתעכב', 'Line 142: delays. News about the delays is delayed'), L('חניה: לא', 'Parking: no'), L('נמצא מפתח ליד הבימה. הדלת עדיין מחפשת', 'A key was found near Habima. The door is still looking'), L('סקר: 104% לא מאמינים לסקרים', 'Survey: 104% do not believe surveys'), L('חתול נראה בכיכר הבימה. הוא לא הגיב', 'A cat was seen on Habima Square. It did not comment')],
  2023:[L('ועדת החוקה דנה גם הלילה', 'The constitution committee sits tonight as well'), L('מוצ״ש: הפגנות בקפלן ובעוד מוקדים', 'Saturday night: protests on Kaplan and elsewhere')],
  2026:[L('הממשלה החדשה: שבועות ראשונים', 'The new government: first weeks'), L('מוצ״ש: עצרת ימין בקפלן, הפגנת נגד ממול', 'Saturday night: right-wing rally on Kaplan, counter rally opposite'), L('הקו הסגול: נסיעות ניסיון', 'Purple Line: test runs')],
};
/** the hero's remarks by channel: ids of tv_me */
export const REMARK = { dk:'dk', sd:'sd', pn:'pn', ck:'ck', rl:'rl', fb:'fb', nt:'nt', sh:'sh', mu:'mu', dr:'dr', sq:'sq' };
/** words of the screen itself */
export const TT = {
  live:L('שידור חי', 'LIVE'), rec:L('ארכיון', 'ARCHIVE'), again:L('שידור חוזר', 'REPEAT'), now:L('הרגע', 'NOW'), pic:L('צילום: צופה', 'Picture: a viewer'), police:L('לפי המשטרה', 'according to the police'), people:L('משתתפים', 'participants'), about:L('כ־{n}', 'about {n}'), call:L('חייגו: 1-700-מאוחר', 'Call 1-700-TOO-LATE'), instead:L('במקום', 'instead of'), left:L('נשארו', 'left'), weather:L('תחזית', 'Forecast'), tonight:L('הלילה', 'Tonight'), tomorrow:L('מחר', 'Tomorrow'), wind:L('רוח', 'wind'), humid:L('לחות', 'humidity'), time:L('נותרו', 'time left'), cam:L('מצלמה', 'CAMERA'), day:L('יום 41', 'DAY 41'), booth:L('חדר הווידויים', 'Confession room'), ad:L('פרסומת', 'ADVERTISEMENT'), map:L('מיקום האירוע', 'Where it happened'), film:L('הגשם של אתמול', 'Yesterday\'s Rain'), test:L('השידורים יתחדשו. או שלא', 'Programmes will resume. Or not'),
};
/** places on the weather map: name, position 0..1 */
export const TOWNS = [[L('חיפה', 'Haifa'), .43, .24, -1], [L('תל אביב', 'Tel Aviv'), .36, .47, 0], [L('ירושלים', 'Jerusalem'), .57, .56, -5], [L('באר שבע', 'Beersheba'), .40, .72, 0], [L('אילת', 'Eilat'), .50, .90, 4]];
