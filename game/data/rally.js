// The Saturday-evening rallies on Kaplan: where they stand, who comes, what is said on the stage. Edit freely; the crowd follows.
// Speakers and hosts are invented. What they say sums up arguments that were heard in public at that time, both sides in the same tone: no insults, no calls for violence.
/** the closed street (metres; x grows towards Azrieli, z towards the south) */
export const PLACE = {
  x0:-404, x1:334, z0:-88, z1:-41, stage:{ x:349, z:-62, yaw:-Math.PI/2 },
  towers:[270, 190, 104, 20, -64, -160, -236, -322],               // screens and loudspeakers along the street
  density:[[0, 3.2], [40, 3.0], [90, 2.3], [150, 2.1], [300, 1.6], [500, 1.0], [740, .6]],   // people per square metre by distance from the stage
};
/** people in the picture at once, by quality preset */
export const SIZE = { low:16000, medium:26000, high:38000, ultra:50000 };
export const HOURS = { from:19, full:19.75, end:23 };
const IL = 0, PRIDE = 1, PINK = 2, BLACK = 3, BLUE = 4, WHITE = 5;
export const FLAGS = { IL, PRIDE, PINK, BLACK, BLUE, WHITE };
export const RALLIES = {
  2023:{
    era:2023, camp:'against', year:'2023', he:'מוצ״ש בקפלן, 2023', en:'Saturday night on Kaplan, 2023', sub:{ he:'ההפגנה נגד המהפכה המשפטית', en:'The protest against the judicial overhaul' },
    stage:{ bg:'#12357e', fg:'#ffffff', header:{ he:'שומרים על הדמוקרטיה', en:'' }, skirt:'קפלן  •  מוצאי שבת  •  קפלן  •  מוצאי שבת  •  קפלן', lectern:'קפלן', wing:'ביחד' },
    flags:.17, signs:.085, film:.055, mix:{ [IL]:.86, [PRIDE]:.05, [PINK]:.04, [BLACK]:.03, [WHITE]:.02 }, kippa:.05, hat:.0,
    shirts:[[5,236,236,234],[2,34,60,120],[2,24,24,28],[1,196,70,120]],
    figures:{ police_female_01:0, police_male_01:0, police_male_07:0, medical_male_02:0, construction_male_07:.1, delivery_male_01:.5, female_adult_06:.22, male_adult_18:.5, business_male_04:.9, business_male_06:.8, business_female_02:1.2, male_adult_03:1.2, male_adult_05:1.3, male_adult_14:1.4, female_adult_13:1.4 },
    chants:['chant_demokratya','chant_busha','chant_kaplan','chant_oh'],
    words:{ chant_demokratya:'ד־מו־קרט־יה!', chant_busha:'בו־שה! בו־שה!', chant_kaplan:'קפלן! קפלן!', chant_oh:'או־או־או!', chant_bchirot:'בחי־רות! עכשיו!' },
    say:['אני פה כל מוצ״ש. הילדים כבר חושבים שזה חוג.','הבאתי תוף, הבאתי סנדוויץ׳, הבאתי את אמא שלי.','קפלן בשבת בערב, אין חניה עד חדרה.','תרימו את הדגל, לא רואים כלום מאחור!','דמוקרטיה! ומי לקח לי את הבקבוק מים?','יש לכם במקרה טוש? השלט שלי דהה.','אני לא צועק, זה הקול שלי.','מי שם לב שכבר חצי שנה אנחנו עומדים באותו מקום?','תשמרו לי מקום, אני קופץ לשירותים בעזריאלי.','סליחה! סליחה! עוברת עם אופניים! באמצע ההפגנה, כן!'],
    program:[
      { who:{ he:'המנחה, ליאת', en:'Liat, host' }, sex:'f', av:'female_adult_05', clip:'host_hype', lines:[['ערב טוב קפלן!!!','cheer'],['תסתכלו ימינה, תסתכלו שמאלה. אין מטר פנוי עד אבן גבירול!','cheer'],['מה אנחנו רוצים?','chant_demokratya']] },
      { who:{ he:'פרופ׳ נורית ברגר, משפטנית', en:'Prof. Nurit Berger, jurist' }, sex:'f', av:'female_adult_13', clip:'speech_calm', lines:[['ארבעים שנה אני מלמדת סטודנטים דבר אחד: לכוח צריך גבול.','clap'],['רוב הוא דבר חשוב. אבל רוב בלי בלמים הוא לא דמוקרטיה, הוא מכונית בלי ברקס.','cheer'],['בית משפט עצמאי שומר גם על מי שהצביע אחרת ממני.','clap'],['לא באנו לנצח אף אחד. באנו לשמור על הבית של כולנו.','chant_demokratya']] },
      { who:{ he:'סא״ל במיל׳ דורון שקד', en:'Lt. Col. (res.) Doron Shaked' }, sex:'m', av:'male_adult_05', clip:'speech_fire', lines:[['שלושים שנה אני עושה מילואים. נשבעתי למדינה יהודית ודמוקרטית.','clap'],['שתי המילים. לא אחת מהן.','cheer'],['מי שמפלג את העם, מתבייש היום בבית. ומה אנחנו אומרים לו?','chant_busha']] },
      { who:{ he:'תמר, סטודנטית', en:'Tamar, student' }, sex:'f', av:'female_adult_12', clip:'speech_wave', lines:[['אני בת עשרים ושתיים, וזאת הפעם הראשונה שלי על במה. אז תסלחו לי אם אני צועקת!','cheer'],['אנחנו נחיה עם ההחלטות האלה הכי הרבה זמן. אז תקשיבו גם לנו.','clap'],['קפלן, אני לא שומעת אתכם!','chant_kaplan']] },
      { who:{ he:'המנחה, ליאת', en:'Liat, host' }, sex:'f', av:'female_adult_05', clip:'host_hype', lines:[['תוציאו את הטלפונים. עכשיו. תדליקו את הפנסים.','light'],['ככה נראה עם שלא נרדם.','light'],['ועכשיו שרים ביחד!','sing']] },
    ],
  },
  2026:{
    era:2026, camp:'against', year:'2026', he:'מוצ״ש בקפלן, דצמבר 2026', en:'Saturday night on Kaplan, December 2026', sub:{ he:'ההפגנה נגד ממשלת איזנקוט', en:'The protest against the Eisenkot government' },
    stage:{ bg:'#0c1f57', fg:'#ffffff', header:{ he:'נלחמים על הבית', en:'' }, skirt:'קפלן  •  מוצאי שבת  •  קפלן  •  מוצאי שבת  •  קפלן', lectern:'קפלן', wing:'עם ישראל חי' },
    flags:.18, signs:.075, film:.06, mix:{ [IL]:.88, [BLUE]:.07, [WHITE]:.05 }, kippa:.46, hat:.05,
    shirts:[[6,238,238,236],[2,40,78,150],[2,26,26,30],[1,214,120,50],[1,196,168,60]],
    figures:{ police_female_01:0, police_male_01:0, police_male_07:0, medical_male_02:0, construction_male_07:.25, delivery_male_01:1.1, female_adult_06:.14, male_adult_18:.8, business_male_04:.8, business_male_06:.7, business_female_02:.8, male_adult_03:.9, male_adult_04:1.4, male_adult_05:1.2, male_adult_14:1.3, male_adult_17:1.7, male_adult_20:1.4, sports_male_04:1.3 },
    chants:['chant_busha','chant_bchirot','chant_kaplan','chant_oh'],
    words:{ chant_demokratya:'ד־מו־קרט־יה!', chant_busha:'בו־שה! בו־שה!', chant_kaplan:'קפלן! קפלן!', chant_oh:'או־או־או!', chant_bchirot:'בחי־רות! עכשיו!' },
    say:['נהוראי! נהוראי! תרים את הדגל שיראו אותנו בטלוויזיה!','באנו מבית שמש, שלוש שעות בפקק, היה שווה.','אחי, זה קפלן של השמאלנים או שלנו עכשיו?','סבא שלי הפגין, אבא שלי הפגין, ועכשיו גם לי כואבות הרגליים.','יש פה מניין לערבית ליד הדוכן של התירס!','תן שוופה, תן! שישמעו אותך בירושלים!','מי מביא דגל של שלושה מטר ועומד בשורה הראשונה?','הבאתי בורקס לכולם, גם לשוטרים.','פעם ראשונה שלי בתל אביב שלא חיפשתי חניה. באתי ברכבת.','אמא, אני בסדר! אני בקפלן! לא, לא מפגין נגדך!'],
    program:[
      { who:{ he:'המנחה, איציק', en:'Itzik, host' }, sex:'m', av:'male_adult_12', clip:'host_hype', lines:[['קפלן!!! מישהו פה אמר שלא נמלא את הרחוב הזה?','cheer'],['מהבימה ועד עזריאלי, לא רואים את האספלט!','cheer'],['יאללה, שישמעו אותנו!','chant_kaplan']] },
      { who:{ he:'עו״ד אפרת אדלר', en:'Efrat Adler, lawyer' }, sex:'f', av:'business_female_02', clip:'speech_calm', lines:[['שלוש שנים אמרו לנו שהרחוב הזה הוא הלב של הדמוקרטיה.','clap'],['אז הנה באנו. גם אנחנו העם, וגם הקול שלנו נספר.','cheer'],['מחנה שלם מרגיש שלא רואים אותו. מהיום רואים.','clap'],['אנחנו לא נגד אחים שלנו. אנחנו נגד הדרך של הממשלה הזאת.','chant_busha']] },
      { who:{ he:'רס״ן במיל׳ אלעד מזוז', en:'Maj. (res.) Elad Mazuz' }, sex:'m', av:'male_adult_04', clip:'speech_fire', lines:[['ארבע מאות ימי מילואים. חזרתי הביתה, ואני עוד לא מוכן לנוח.','clap'],['הביטחון של הדרום ושל הצפון הוא לא נייר שחותמים עליו בלילה.','cheer'],['מי שחושב שנתעייף, לא מכיר אותנו!','chant_oh']] },
      { who:{ he:'שירה, מורה מנתיבות', en:'Shira, teacher from Netivot' }, sex:'f', av:'female_adult_15', clip:'speech_wave', lines:[['התלמידים שלי שאלו אותי אם מותר להתווכח עם ממשלה.','clap'],['אמרתי להם: מותר, צריך, ובנימוס. אבל בקול רם!','cheer'],['אז בקול רם, קפלן: מה אנחנו דורשים?','chant_bchirot']] },
      { who:{ he:'המנחה, איציק', en:'Itzik, host' }, sex:'m', av:'male_adult_12', clip:'host_hype', lines:[['כולם, טלפונים למעלה! שיראו אותנו מהמסוק!','light'],['תראו איזה יופי. עם שלם.','light'],['ועכשיו שרים!','sing']] },
    ],
  },
};
/** wool caps: knitted, black, white, blue */
export const KIPPOT = [[.23,.27,.42],[.03,.03,.035],[.86,.85,.80],[.10,.22,.52],[.42,.30,.20],[.20,.36,.28]];

/** when somebody squeezes past */
export const SHOVES = ['לאט לאט, אחי, אין לאן לברוח.','סליחה? יש פה תור!','תעבור, תעבור. רק לא על הרגל.','מה אתה דוחף, יא אח?!','אל תדחוף, אני מחזיק פה דגל!','איי! זאת הייתה הבוהן שלי!','רוצה לקדימה? היית צריך לבוא בארבע.','בזהירות, יש פה קפה רותח!','לאן אתה ממהר? הנאומים עד אחת־עשרה.','אח שלי, תבקש יפה ותעבור.'];

/** what sellers shout */
export const SELL = {
  corn:['תירס חם! תירס! עם מלח, בלי מלח, מה שבא לך!','תירס, עשרה שקל! הבטן לא מפגינה לבד!','חם חם חם! מי צועק צריך לאכול!','תירס לשמאל, תירס לימין, אצלי כולם באותו סיר!'],
  flags:['דגלים! דגלים! עשרים שקל דגל!','דגל גדול, דגל קטן, דגל לאוטו! יש הכול!','בלי דגל לא רואים אותך בטלוויזיה!','אחי, אני פה כל מוצ״ש. הממשלות מתחלפות, הדגל אותו דגל.'],
  drinks:['מים קרים! קולה! בירה למי שמעל שמונה־עשרה!','מים, מים קרים! צעקתם שעתיים, תשתו משהו!','חמישה שקל מים! אצל השכן שמונה!','מי רוצה קרח? יש לי פה חצי החרמון!'],
};
/** reporters on the air */
export const LIVE = ['אנחנו בשידור חי מקפלן, והרחוב מלא. באמת מלא.','מאחוריי אלפי אנשים. כן, גם זה עם השופר.','הנתונים שנויים במחלוקת: המארגנים אומרים הרבה, המשטרה אומרת קצת פחות.','נחזור לאולפן, ואם לא שומעים אותי זה בגלל התופים!','תשאלו אותי מה מזג האוויר פה? אלפי אנשים ואין אוויר.','רגע, מישהו עומד לי על הכבל! סליחה! אדוני!'];
/** officers at the barriers when somebody comes close */
export const COPS = ['ערב טוב. עוברים פה ברגל, בלי רכב.','תתקדם, תתקדם, לא לעמוד במעבר.','קפלן סגור עד חצות. נסה דרך בגין. בהצלחה.','יש לך תיק? תפתח בבקשה. תודה, תעבור.','משמרת חמישית השבוע. שאלת אם אני עייף?','הכול בסדר פה? יופי. שיישאר ככה.'];

/** the player in the crowd: names of the keys 1-6, and what people say about it */
export const JOIN = {
  keys:[['לצעוק','Chant'],['למחוא כפיים','Clap'],['לקפוץ','Jump'],['פנס','Light'],['דגל','Flag'],['להתגרות','Heckle']],
  all:['כל הרחוב איתך! {n} איש צועקים אותו דבר','זה התחיל ממך. {n} איש, רחוב אחד','קפלן עונה לך. {n} קולות!'],
  lights:['ים של אורות, והראשון היה שלך','{n} איש הרימו טלפון אחריך'],
  some:'{n} הצטרפו. אחד מהם בטעות.',
  none:['אף אחד לא הצטרף. מביך.','שקט. מישהו השתעל.','רק אישה אחת מהקצה הסתובבה. גם היא חיפשה חניה.'],
  shush:['ששש! נותנים לדבר!','רגע, רגע, אחרי הנאום!','לא עכשיו, אחי, יש מישהו על הבמה!','יאללה חכה לתור שלך!'],
  heckle:['מה אתם צועקים? אנשים פה מנסים לישון!','באתי בשביל התירס, לא בשביל הנאומים!','מי בכלל בחר את הפלייליסט הזה?','אני בעד! בעד מה? לא יודע! אבל בעד!','שבע בערב בקפלן, ואין איפה לשבת!','תגידו, מה עם ההפגנה של השכנים? שם יש בורקס!'],
  answer:['מי זה הקוקו הזה?','לך הביתה, חמוד.','תביאו לו תירס, שיירגע.','שתול! יש פה שתול!','אחי, מה הסיפור שלך?','תנו לו מגבר, שישמע את עצמו.'],
  angry:['יא מצחיק, בוא תגיד לי את זה בפנים!','סתום כבר, יא חתיכת קרציה!','עוד מילה אחת ואני מזיז אותך מפה!','יא מניאק, אנשים פה עומדים שלוש שעות!','מי הביא לפה את המטומטם הזה?'],
};

/** rings of drummers: metres from the stage along the street, and the row */
export const BANDS = [[-34,-57],[-96,-74],[-185,-56],[-300,-75],[-450,-56]];

/** a vehicle in the middle of the crowd ([Hebrew, English]) */
export const CARS = {
  slow:[['הלו! זה כביש סגור!','Hello! This road is closed!'],['יש פה אנשים, לא שיחים!','These are people, not bushes!'],['לאט! הרגל שלי פה!','Slowly! That is my foot!'],['מי נתן לרכב הזה להיכנס?','Who let this car in?'],['עם אוטו להפגנה. עוד לא ראיתי.','By car to a rally. Now I have seen everything.'],['רוורס! רוורס! רוורס!','Reverse! Reverse! Reverse!'],['זה לא דרייב־אין!','This is not a drive-in!'],['הניווט אמר לעבור פה? שהניווט יבוא להפגין!','The satnav said this way? Then let the satnav protest!'],['עוברים פה ברגל, כמו כולם!','One comes through here on foot, like everybody else!']],
  stand:[['יפה. עכשיו זה גם חניון.','Lovely. Now it is a car park too.'],['אפשר לשים על הגג את התוף?','Can I put the drum on the roof?'],['ככה נתקעים עד אחת־עשרה.','That is how one gets stuck until eleven.'],['לכבות מנוע! נחנקים פה!','Switch the engine off! We are choking here!'],['שמישהו יקרא לשוטרים.','Somebody call the officers.'],['רגע, סלפי עם האוטו האבוד.','One second, a selfie with the lost car.'],['שעה חיפשתי חניה, ואיפה היא הייתה? באמצע ההפגנה.','An hour I looked for parking, and where was it? In the middle of the rally.']],
  horn:[['צפצוף? פה כולם מצפצפים!','Honking? Everybody honks here!'],['בקצב! לפחות לצפצף בקצב!','On the beat! At least honk on the beat!'],['גם לי יש צופר! הנה!','I have a horn too! Listen!'],['די עם הצופר, מישהי מדברת על הבמה!','Enough with the horn, somebody is speaking on the stage!']],
  after:[['מה זה היה?! מה זה היה?!','What was that?! What was that?!'],['צריך חובש! מהר!','We need a medic! Quickly!'],['לעצור את הרכב הזה! לעצור!','Stop that car! Stop it!'],['תתקשרו למאה ואחת!','Somebody call an ambulance!'],['להתרחק! כולם להתרחק!','Get back! Everybody back!'],['המספר! מישהו צילם את המספר?','The plate! Did anybody film the plate?'],['יש פה אנשים על הרצפה!','There are people on the ground here!']],
};
/** those who kneel down beside somebody who has fallen */
export const AID = [['חובש! צריך פה חובש!','Medic! We need a medic here!'],['לתת אוויר! לתת אוויר!','Give us some air! Some air!'],['לא להזיז! מחכים לחובש.','Do not move anybody! We wait for the medic.'],['אנחנו פה איתך. לנשום לאט.','We are here with you. Breathe slowly.'],['מים! מי הביא מים?','Water! Who has water?'],['העזרה בדרך. עוד רגע.','Help is on the way. Just a moment.']];
/** what the host says from the stage when something bad has happened, and when it is over */
export const CALM = { stop:[['חברים, רגע, לעצור הכול. לפנות מקום, יש שם אדם על הכביש.','Friends, stop everything for a moment. Make room, somebody is lying on the road.'],['לא לרוץ! לעמוד במקום ולעזור למי שנפל.','Do not run! Stay where you are and help whoever has fallen.'],['החובשים בדרך. לפתוח להם מעבר, בבקשה.','The medics are on their way. Open a lane for them, please.']], go:[['תודה. ככה נראים אנשים טובים. ממשיכים.','Thank you. That is what good people look like. We go on.'],['הכול בטיפול. לשתות מים, לנשום, וממשיכים.','Everything is taken care of. Drink some water, breathe, and we go on.']] };
