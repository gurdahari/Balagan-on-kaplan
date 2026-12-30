// The Saturday-evening rallies on Kaplan: where they stand, who comes, what is said on the stage. Edit freely; the crowd follows.
// Speakers and hosts are invented. What they say sums up arguments that were heard in public at that time, both sides in the same tone: no insults, no calls for violence.
/** the closed street (metres; x grows towards Azrieli, z towards the south) */
export const PLACE = {
  x0:-404, x1:334, z0:-88, z1:-41, stage:{ x:349, z:-62, yaw:-Math.PI/2 },
  towers:[270, 190, 104, 20, -64, -160, -236, -322],               // screens and loudspeakers along the street
  density:[[0, 3.2], [40, 3.0], [90, 2.3], [150, 2.1], [300, 1.6], [500, 1.0], [740, .6]],   // people per square metre by distance from the stage
  // the junction with Begin behind the stage: full in the middle, thinning out into Begin and onto the bridge; share of everybody, two more masts with screens that look east
  square:{ x0:364, x1:474, z0:-150, z1:34, x:404, z:-60, share:.18, density:[[0, 1.8], [28, 1.5], [52, .9], [78, .38], [104, .10], [130, 0]], towers:[[371,-88],[371,-36]] },
};
/** the chants. One voice calls, the street answers (answer '' = it repeats the call); beat = the syllables of one bar of four beats, 125 beats a minute, "|" between the beats, first the call, then the answer. bars = length of call and answer,
    [0, 1] = everybody shouts all the time. A round has four bars (7.68 s), shorter ones are repeated in it. All but `kaplan` and `oh` were documented by the press (slogans.js, CHANTS); none names a person */
export const SHOUTS = {
  chant_demokratya:{ call:'דמוקרטיה!', answer:'', en:'Democracy!', bars:[1,1], beat:['de|mo|krat|ya'] },
  chant_busha:{ call:'בושה! בושה!', answer:'', en:'Shame! Shame!', bars:[0,1], beat:['bu|SHA|bu|SHA'] },
  chant_kaplan:{ call:'קפלן! קפלן!', answer:'', en:'Kaplan! Kaplan!', bars:[1,1], beat:['KAP|lan|KAP|lan'] },
  chant_tshuva:{ call:'מה התשובה לדיקטטורה?', answer:'דמוקרטיה!', en:'What is the answer to dictatorship? Democracy!', bars:[1,1], beat:['MA hat|shu VA|le dik ta|TU ra','de|mo|krat|ya'] },
  chant_dor:{ call:'נפלתם על הדור', answer:'הלא נכון!', en:'You picked the wrong generation!', bars:[1,1], beat:['ne fal|TEM|al ha|DOR','ha LO|-|na CHON|-'] },
  chant_mefachadim:{ call:'אנחנו לא מפחדים!', answer:'', en:'We are not afraid!', bars:[1,1], beat:['a NACH|nu LO|me fa cha|DIM'] },
  chant_yehudit:{ call:'מדינה יהודית!', answer:'', en:'A Jewish state!', bars:[1,1], beat:['me di|NA|ye hu|DIT'] },
  chant_bchirot:{ call:'בחירות!', answer:'עכשיו!', en:'Elections! Now!', bars:[.5,.5], beat:['bchi|ROT','ach|SHAV'] },
  chant_rov:{ call:'אנחנו הרוב!', answer:'חוסמים את איילון!', en:'We are the majority, we are blocking the Ayalon!', bars:[1,1], beat:['a NACH|nu ha|ROV|-','chos MIM|et|a ya|LON'] },
  chant_eifo:{ call:'איפה הייתם', answer:'בקפלן?!', en:'Where were you at Kaplan?!', bars:[1,1], beat:['EI fo|ha yi|TEM|-','be|KAP|lan|-'] },
  chant_reforma:{ call:'העם דורש', answer:'רפורמה משפטית!', en:'The people demand judicial reform!', bars:[1,1], beat:['ha AM|-|do RESH|-','re FOR|ma|mish pa|TIT'] },
  chant_pshara:{ call:'לא רוצים פשרה!', answer:'', en:'We want no compromise!', bars:[1,1], beat:['LO|ro TSIM|psha|RA'] },
  chant_ayalon:{ call:'איפה הייתם', answer:'באיילון?!', en:'Where were you on the Ayalon?!', bars:[1,1], beat:['EI fo|ha yi|TEM|-','ba|a ya|LON|-'] },
  chant_nilachem:{ call:'נילחם, נילחם', answer:'על הדמוקרטיה!', en:'We will fight for democracy!', bars:[1,1], beat:['ni la|CHEM|ni la|CHEM','al ha de|mo|krat|ya'] },
  chant_lonevater:{ call:'לא נוותר!', answer:'', en:'We will not give up!', bars:[1,1], beat:['LO|ne va|TER|-'] },
  chant_shutafut:{ call:'בשותפות, בשוויון', answer:'מחליפים את השלטון!', en:'In partnership, in equality, we change the government!', bars:[1,1], beat:['be shu ta|FUT|be shiv|YON','mach li|FIM et|ha shil|TON'] },
  chant_oh:{ call:'או־או־או!', answer:'', en:'Oh-oh-oh!', bars:[0,4], beat:[], sung:true },
};
/** the words of a chant as they are written on the screens, or in English */
export const word = (id, en) => { const q = SHOUTS[id]; return !q ? '' : en ? q.en : q.answer ? q.call+' '+q.answer : q.call; };
/** people in the picture at once, by quality preset */
export const SIZE = { low:25000, medium:33000, high:44000, ultra:56000 };
/** who can look how old: how well a figure suits people up to 25, people in between and people from 55 on. With grey hair and a little more round the middle many of them are twenty years older */
export const AGES = {
  young:{ male_adult_20:1.2, male_adult_18:1, male_adult_17:1, male_adult_04:.9, sports_male_04:1, delivery_male_01:.8, male_adult_06:.8, male_adult_16:.8, male_adult_01:.8, male_adult_09:.5, male_adult_12:.6, female_adult_12:1.5, female_adult_01:1.2, female_adult_04:1, female_adult_15:.8, female_adult_08:.7, female_adult_17:.6 },
  mid:{ male_adult_08:1, male_adult_11:1, male_adult_09:1, male_adult_16:.8, male_adult_01:.8, male_adult_06:1, male_adult_12:1, male_adult_04:.7, male_adult_17:.5, male_adult_05:.4, male_adult_14:.3, business_male_06:1, business_male_04:.4, delivery_male_01:.5, female_adult_05:1.2, female_adult_17:1, female_adult_08:1, female_adult_01:.9, female_adult_15:1, female_adult_04:1, female_adult_12:.4, female_adult_13:.4, female_adult_06:.8, business_female_02:.7 },
  old:{ male_adult_14:1.6, male_adult_05:1.4, male_adult_03:1.2, business_male_04:1, male_adult_08:1.2, male_adult_11:.8, male_adult_09:.6, female_adult_13:1.9, business_female_02:1.3, female_adult_05:1, female_adult_17:.8, female_adult_08:.8, female_adult_15:.6, female_adult_06:.8 },
};
export const HOURS = { from:19, full:19.75, end:23 };
const IL = 0, PRIDE = 1, PINK = 2, BLACK = 3, BLUE = 4, WHITE = 5;
export const FLAGS = { IL, PRIDE, PINK, BLACK, BLUE, WHITE };
export const RALLIES = {
  2023:{
    era:2023, camp:'against', year:'2023', he:'מוצ״ש בקפלן, 2023', en:'Saturday night on Kaplan, 2023', sub:{ he:'ההפגנה נגד המהפכה המשפטית', en:'The protest against the judicial overhaul' },
    stage:{ bg:'#12357e', fg:'#ffffff', header:{ he:'שומרים על הדמוקרטיה', en:'' }, skirt:'קפלן  •  מוצאי שבת  •  קפלן  •  מוצאי שבת  •  קפלן', lectern:'קפלן', wing:'ביחד' },
    // who comes (docs/PROTEST_PEOPLE.md): share who look 55 or older and up to 25; how they come (share of the people who come with friends or in a big group, the others alone or as a couple); how hot the evening is, 0 calm to 1 riot; share who ever take part in trouble
    age:{ old:.45, young:.12 }, come:{ friends:.45, big:.10 }, temperature:.35, trouble:.01,
    flags:.17, signs:.085, film:.055, mix:{ [IL]:.86, [PRIDE]:.05, [PINK]:.04, [BLACK]:.03, [WHITE]:.02 }, kippa:.05, hat:0, warm:true,
    shirts:[[5,236,236,234],[2,34,60,120],[2,24,24,28],[1,196,70,120]],
    figures:{ police_female_01:0, police_male_01:0, police_male_07:0, medical_male_02:0, construction_male_07:0, female_adult_01:1.3, female_adult_08:1.2, female_adult_17:1.2, female_adult_13:1.4, female_adult_05:1.1, female_adult_12:.9, female_adult_15:.5, female_adult_04:.3, business_female_02:.6, female_adult_06:.12, male_adult_14:1.5, male_adult_05:.9, male_adult_03:.35, business_male_04:.4, male_adult_08:1.1, male_adult_11:1.3, male_adult_09:1.3, male_adult_16:1.1, male_adult_01:1.2, male_adult_06:.5, business_male_06:.4, sports_male_04:.5, male_adult_12:.3, male_adult_20:.4, male_adult_17:.1, male_adult_04:.1, delivery_male_01:.1, male_adult_18:.05 },
    chants:['chant_demokratya','chant_busha','chant_kaplan','chant_tshuva','chant_dor','chant_mefachadim','chant_oh'], road:['chant_dor','chant_mefachadim','chant_demokratya'], other:['chant_reforma','chant_pshara','chant_ayalon'],
    say:['אני פה כל מוצ״ש. הילדים כבר חושבים שזה חוג.','הבאתי תוף, הבאתי סנדוויץ׳, הבאתי את אמא שלי.','קפלן בשבת בערב, אין חניה עד חדרה.','תרימו את הדגל, לא רואים כלום מאחור!','דמוקרטיה! ומי לקח לי את הבקבוק מים?','יש לכם במקרה טוש? השלט שלי דהה.','אני לא צועק, זה הקול שלי.','מי שם לב שכבר חצי שנה אנחנו עומדים באותו מקום?','תשמרו לי מקום, אני קופץ לשירותים בעזריאלי.','סליחה! סליחה! עוברת עם אופניים! באמצע ההפגנה, כן!'],
    program:[
      { who:{ he:'המנחה, ליאת', en:'Liat, host' }, sex:'f', av:'female_adult_05', clip:'host_hype', lines:[['ערב טוב קפלן!!!','cheer','Good evening Kaplan!!!'],['תסתכלו ימינה, תסתכלו שמאלה. אין מטר פנוי עד אבן גבירול!','cheer','Look to your right, look to your left. There is not a free metre as far as Ibn Gabirol!'],['מה אנחנו רוצים?','chant_demokratya','What do we want?']] },
      { who:{ he:'פרופ׳ נורית ברגר, משפטנית', en:'Prof. Nurit Berger, jurist' }, sex:'f', av:'female_adult_13', clip:'speech_calm', lines:[['ארבעים שנה אני מלמדת סטודנטים דבר אחד: לכוח צריך גבול.','clap','For forty years I have taught students one thing: power needs a limit.'],['רוב הוא דבר חשוב. אבל רוב בלי בלמים הוא לא דמוקרטיה, הוא מכונית בלי ברקס.','cheer','A majority matters. But a majority without brakes is not democracy, it is a car going downhill.'],['בית משפט עצמאי שומר גם על מי שהצביע אחרת ממני.','clap','An independent court also protects those who voted differently from me.'],['לא באנו לנצח אף אחד. באנו לשמור על הבית של כולנו.','chant_demokratya','We did not come to beat anybody. We came to look after the home we all share.']] },
      { who:{ he:'סא״ל במיל׳ דורון שקד', en:'Lt. Col. (res.) Doron Shaked' }, sex:'m', av:'male_adult_05', clip:'speech_fire', lines:[['שלושים שנה אני עושה מילואים. נשבעתי למדינה יהודית ודמוקרטית.','clap','Thirty years I have done reserve duty. I swore an oath to a Jewish and democratic state.'],['שתי המילים. לא אחת מהן.','cheer','Both words. Not just one of them.'],['מי שמפלג את העם, מתבייש היום בבית. ומה אנחנו אומרים לו?','chant_busha','Whoever divides the people is sitting at home ashamed tonight. And what do we say to him?'],['ביקשו ממני לא לדבר פה הערב. אז הנה, אני מדבר.','chant_mefachadim','They asked me not to speak here tonight. Well, here I am, speaking.']] },
      { who:{ he:'תמר, סטודנטית', en:'Tamar, student' }, sex:'f', av:'female_adult_12', clip:'speech_wave', lines:[['אני בת עשרים ושתיים, וזאת הפעם הראשונה שלי על במה. אז תסלחו לי אם אני צועקת!','cheer','I am twenty-two, and this is my first time on a stage. So forgive me if I shout!'],['אנחנו נחיה עם ההחלטות האלה הכי הרבה זמן. אז תקשיבו גם לנו.','clap','We will live with these decisions the longest. So listen to us as well.'],['קפלן, אני לא שומעת אתכם!','chant_kaplan','Kaplan, I can\'t hear you!'],['ולמי שהיה בטוח שהדור שלי יישאר על הספה?','chant_dor','And to those who were sure my generation would stay on the sofa?']] },
      { who:{ he:'המנחה, ליאת', en:'Liat, host' }, sex:'f', av:'female_adult_05', clip:'host_hype', lines:[['לפני השיר יש לי רק שאלה אחת לרחוב הזה.','chant_tshuva','Before the song I have just one question for this street.'],['תוציאו את הטלפונים. עכשיו. תדליקו את הפנסים.','light','Take out your phones. Now. Switch on the lights.'],['ככה נראה עם שלא נרדם.','light','This is what a people looks like that has not fallen asleep.'],['ועכשיו שרים ביחד!','sing','And now we all sing together!']] },
    ],
  },
  2026:{
    era:2026, camp:'against', year:'2026', he:'מוצ״ש בקפלן, דצמבר 2026', en:'Saturday night on Kaplan, December 2026', sub:{ he:'ההפגנה נגד ממשלת איזנקוט', en:'The protest against the Eisenkot government' },
    stage:{ bg:'#0c1f57', fg:'#ffffff', header:{ he:'נלחמים על הבית', en:'' }, skirt:'קפלן  •  מוצאי שבת  •  קפלן  •  מוצאי שבת  •  קפלן', lectern:'קפלן', wing:'עם ישראל חי' },
    age:{ old:.20, young:.38 }, come:{ friends:.45, big:.30 }, temperature:.80, trouble:.03,
    flags:.18, signs:.075, film:.06, mix:{ [IL]:.88, [BLUE]:.07, [WHITE]:.05 }, kippa:.46, hat:.11,
    shirts:[[4,232,232,228],[3,38,52,92],[3,30,31,36],[2,104,108,116],[2,74,80,62],[1.2,92,34,42],[1,58,96,150],[.8,150,124,92],[.4,196,150,58]],
    figures:{ police_female_01:0, police_male_01:0, police_male_07:0, medical_male_02:0, construction_male_07:0, sports_male_04:0, female_adult_04:1.7, female_adult_15:1.7, female_adult_05:1.2, business_female_02:1.1, female_adult_12:1, female_adult_08:.4, female_adult_13:1, female_adult_01:.4, female_adult_17:.1, female_adult_06:.2, male_adult_20:1.4, male_adult_04:1.4, male_adult_12:1.3, male_adult_17:1.3, male_adult_06:1.3, male_adult_08:1.1, delivery_male_01:1, male_adult_18:.8, male_adult_03:.7, business_male_06:.5, male_adult_14:.8, business_male_04:.6, male_adult_05:.9, male_adult_16:.15, male_adult_11:.1, male_adult_09:.1, male_adult_01:.05 },
    chants:['chant_yehudit','chant_busha','chant_kaplan','chant_bchirot','chant_rov','chant_eifo','chant_oh'], road:['chant_rov','chant_bchirot','chant_yehudit'], other:['chant_nilachem','chant_lonevater','chant_shutafut'],
    say:['נהוראי! נהוראי! תרים את הדגל שיראו אותנו בטלוויזיה!','באנו מבית שמש, שלוש שעות בפקק, היה שווה.','אחי, זה קפלן של השמאלנים או שלנו עכשיו?','סבא שלי הפגין, אבא שלי הפגין, ועכשיו גם לי כואבות הרגליים.','יש פה מניין לערבית ליד הדוכן של התירס!','תן שוופה, תן! שישמעו אותך בירושלים!','מי מביא דגל של שלושה מטר ועומד בשורה הראשונה?','הבאתי בורקס לכולם, גם לשוטרים.','פעם ראשונה שלי בתל אביב שלא חיפשתי חניה. באתי ברכבת.','אמא, אני בסדר! אני בקפלן! לא, לא מפגין נגדך!'],
    program:[
      { who:{ he:'המנחה, איציק', en:'Itzik, host' }, sex:'m', av:'male_adult_12', clip:'host_hype', lines:[['קפלן!!! מישהו פה אמר שלא נמלא את הרחוב הזה?','cheer','Kaplan!!! Did somebody say we wouldn\'t fill this street?'],['מהבימה ועד עזריאלי, לא רואים את האספלט!','cheer','From Habima to Azrieli you can\'t see the asphalt!'],['יאללה, שישמעו אותנו!','chant_kaplan','Come on, let them hear us!']] },
      { who:{ he:'עו״ד אפרת אדלר', en:'Efrat Adler, lawyer' }, sex:'f', av:'business_female_02', clip:'speech_calm', lines:[['שלוש שנים אמרו לנו שהרחוב הזה הוא הלב של הדמוקרטיה.','clap','For three years they told us this street is the heart of democracy.'],['אז הנה באנו. גם אנחנו העם, וגם הקול שלנו נספר.','cheer','Well, here we are. We are the people too, and our voice counts too.'],['מחנה שלם מרגיש שלא רואים אותו. מהיום רואים.','clap','A whole camp feels that nobody sees it. From today they see it.'],['שלוש שנים שאלו אותנו למה אנחנו לא יוצאים לרחוב. עכשיו תורנו לשאול.','chant_eifo','For three years they asked us why we don\'t take to the streets. Now it is our turn to ask.'],['אנחנו לא נגד אחים שלנו. אנחנו נגד הדרך של הממשלה הזאת.','chant_busha','We are not against our brothers. We are against the way of this government.']] },
      { who:{ he:'רס״ן במיל׳ אלעד מזוז', en:'Maj. (res.) Elad Mazuz' }, sex:'m', av:'male_adult_04', clip:'speech_fire', lines:[['ארבע מאות ימי מילואים. חזרתי הביתה, ואני עוד לא מוכן לנוח.','clap','Four hundred days of reserve duty. I came home, and I am not ready to rest yet.'],['הביטחון של הדרום ושל הצפון הוא לא נייר שחותמים עליו בלילה.','cheer','The security of the south and the north is not a paper you sign at night.'],['אמרו לי שבאים לפה שלושה וחצי אנשים. תסתכלו סביב!','chant_rov','They told me three and a half people would turn up. Look around you!'],['מי שחושב שנתעייף, לא מכיר אותנו!','chant_oh','Whoever thinks we will get tired doesn\'t know us!']] },
      { who:{ he:'שירה, מורה מנתיבות', en:'Shira, teacher from Netivot' }, sex:'f', av:'female_adult_15', clip:'speech_wave', lines:[['התלמידים שלי שאלו אותי אם מותר להתווכח עם ממשלה.','clap','My pupils asked me whether one may argue with a government.'],['אמרתי להם: מותר, צריך, ובנימוס. אבל בקול רם!','cheer','I told them: you may, you should, and politely. But out loud!'],['אז בקול רם, קפלן: מה אנחנו דורשים?','chant_bchirot','So out loud, Kaplan: what do we demand?']] },
      { who:{ he:'המנחה, איציק', en:'Itzik, host' }, sex:'m', av:'male_adult_12', clip:'host_hype', lines:[['לפני השיר, בשביל מי שיושב בבית עם החלון סגור.','chant_yehudit','Before the song, for everybody sitting at home with the window shut.'],['כולם, טלפונים למעלה! שיראו אותנו מהמסוק!','light','Everybody, phones up! Let them see us from the helicopter!'],['תראו איזה יופי. עם שלם.','light','Look how beautiful. A whole people.'],['ועכשיו שרים!','sing','And now we sing!']] },
    ],
  },
};
/** wool caps: knitted, black, white, blue */
export const KIPPOT = [[.23,.27,.42],[.03,.03,.035],[.86,.85,.80],[.10,.22,.52],[.42,.30,.20],[.20,.36,.28]];
/** knitted hats for cold evenings: black, grey, wine red */
export const BEANIES = [[.09,.09,.10],[.40,.41,.43],[.36,.11,.14]];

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
  keys:[['לצעוק','Chant'],['למחוא כפיים','Clap'],['לקפוץ','Jump'],['פנס','Light'],['דגל','Flag'],['להתגרות','Heckle']], more:['עוד…','More…'], back:['חזרה','Back'],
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
/** what the police say through the megaphone. The same words for every camp and every year ([Hebrew, English]) */
export const ORDERS = {
  aside:[['כאן המשטרה. לפנות מעבר בבקשה. לאט, בלי לדחוף.','This is the police. Please open a lane. Slowly, no pushing.'],['לפנות מעבר לכוחות. תודה על הסבלנות.','Make way for the officers. Thank you for your patience.']],
  weapon:[['נשק! כולם להתרחק! לזוז לצדדים!','Weapon! Everybody back! Move to the sides!'],['להניח את הנשק על הרצפה! עכשיו!','Put the weapon on the ground! Now!']],
  fight:[['מספיק! להפריד! כל אחד לצד שלו!','Enough! Break it up! Everybody to their own side!'],['אלימות זה הקו האדום. מי שמרים יד הולך איתנו.','Violence is the red line. Whoever raises a hand comes with us.']],
  car:[['לעצור את הרכב! לכבות מנוע!','Stop the car! Switch off the engine!'],['לצאת מהרכב, ידיים למעלה!','Get out of the car, hands up!']],
  road:[['ערב טוב, כאן המשטרה. אישור ההפגנה הסתיים. נא לפנות את הכביש.','Good evening, this is the police. The permit for this rally has ended. Please clear the road.'],['כאן המשטרה. הכביש נפתח בעוד עשר דקות. נא לעלות על המדרכה.','This is the police. The road opens in ten minutes. Please move to the pavement.'],['מבקשים בפעם האחרונה: לקום ולפנות את הכביש.','We ask for the last time: get up and clear the road.']],
  water:[['אזהרה! בעוד דקה יופעל מכתז. לפנות את הכביש!','Warning! The water cannon will be used in one minute. Clear the road!'],['מי שלא רוצה להירטב, זה הזמן לזוז הצידה.','If you do not want to get wet, now is the time to step aside.']],
  thanks:[['תודה על שיתוף הפעולה. לכו הביתה בשלום.','Thank you for your cooperation. Get home safely.']],
};
/** how the crowd answers the megaphone */
export const RETORT = [['אנחנו פה עד שהקול נגמר, וזה עוד לא קרה!','We stay until our voices are gone, and that has not happened yet!'],['השעון שלכם ממהר!','Your watch is fast!'],['בו־שה! בו־שה!','Shame! Shame!'],['אפשר עוד חמש דקות? אנחנו באמצע שיר.','Five more minutes? We are in the middle of a song.'],['גם לכם יש אמא בבית. לכו לנוח.','You have a mother at home too. Go and get some rest.'],['אנחנו לא זזים, הבלוק הזה קר ונוח.','We are not moving, this road is cool and comfortable.'],['המגאפון שלכם יותר טוב משלנו. איפה קונים?','Your megaphone is better than ours. Where does one buy it?'],['תגידו בבקשה גם פעם אחת "ערב טוב" בלי "לפנות"!','Say "good evening" without "clear the road" for once!']];
/** officers of the patrol unit while they work, and those who stand by when somebody is led away */
export const UNIT = [['זוז, זוז, זוז! לפנות!','Move, move, move! Make way!'],['אחורה! לתת מקום!','Back! Give us room!'],['הכול בשליטה. להתרחק.','Under control. Keep back.'],['אין מה לראות פה. ממשיכים.','Nothing to see here. Move along.']];
export const LED = [['מה הוא עשה? מה הוא עשה?!','What was that for? What for?!'],['בעדינות! בן אדם פה!','Gently! That is a human being!'],['אני מצלמת הכול!','I am filming all of it!'],['תגידו את השם! נדאג לעורך דין!','Say your name! We will get a lawyer!'],['לא נורא, תוך שעה בחוץ.','Never mind, out again in an hour.']];
export const BUST = { he:'הערב הזה נגמר מוקדם', en:'This evening ended early', sub:{ he:'השוטרים מלווים אותך אל מחוץ לעצרת. הרכב נשאר אצלם.', en:'The officers walk you out of the rally. The car stays with them.' }, foot:{ he:'השוטרים מלווים אותך אל מחוץ לעצרת.', en:'The officers walk you out of the rally.' } };
/** the parts of the evening: from hour, to hour, seconds of play; `at` = where a player begins who joins at this time (x, z, yaw) */
export const COURSE = {
  arrive:{ from:19, to:20, s:210, at:[-604,-127,1.45] }, stage:{ from:20.05, to:21.1, s:330, at:[268,-57,1.571] }, march:{ from:21.1, to:21.6, s:300, at:[322,-79,1.571] },
  sit:{ from:21.6, to:22.3, s:200, at:[667,-256,2.9] }, clear:{ from:22.3, to:23.05, s:230, at:[667,-256,-.15] }, home:{ from:23.05, to:23.5, s:130, at:[120,-57,-1.571] }, after:{ from:23.5, to:24.2, s:200, at:[250,-60,-1.571] },
};
/** outside the barriers: circles of friends who wait, take a breath or have not decided yet [x, z, people]; portable toilets with a queue; a coach in Leonardo da Vinci street that takes people home (door = where they get on) */
export const CORNERS = [[-121,-10,4],[-144.5,-13,3],[-128.2,-117,4],[-147,-122,3],[-234.6,-117,3],[-238.6,-13,3],[-421.6,-59.9,5],[367.3,106.3,5],[491.1,-64.1,4],[380.3,-147.8,4],[463.4,-155.4,4],[565,-81.5,4],[593,-81,3],[648,-39.5,4]];
export const CABINS = { at:[[-123.9,-101.4],[-122.6,-101.4],[-121.3,-101.4],[-120,-101.4]], yaw:0 }, STALLS = [['flags',504,-92.6,0]] /* on the way from the station */, COACH = { x:-135.9, z:-31, yaw:0, door:[-136.4,-26.7] };
/** what the host says while the street fills, and what is called out on the way ([Hebrew, English]) */
export const WARM = [['בדיקה, בדיקה. שומעים אותי באבן גבירול? תרימו יד מי ששומע!','Check, check. Can you hear me on Ibn Gabirol? Hands up whoever can hear!'],['ערב טוב למגיעים! מי שיורד מהבימה, להמשיך ישר, יש מקום לכולם!','Good evening to everybody arriving! Coming from Habima, keep going, there is room for all!'],['רבע שעה מתחילים. לשתות מים, למצוא חברים, להרים דגלים!','We start in fifteen minutes. Drink some water, find your friends, raise your flags!'],['מי שמצא מפתחות של מאזדה, הבמה מחכה. וגם בעל המאזדה.','Whoever found the keys of a Mazda, the stage is waiting. So is the owner of the Mazda.'],['נא להשאיר מעבר לעגלות ולכיסאות גלגלים. תודה, אתם אלופים!','Please keep a lane for wheelchairs. Thank you, you are champions!']];
export const MARCH = { host:['ועכשיו צועדים! כולם לאיילון, לאט, ביחד, בלי לדחוף!','And now we march! Everybody to the Ayalon, slowly, together, no pushing!'], title:{ he:'צועדים לאיילון', en:'The march to the Ayalon' }, sub:{ he:'ההמון יוצא ממזרח לבמה ויורד ברמפה', en:'The crowd leaves east of the stage and goes down the ramp' },
  say:[['עד איפה הולכים? עד שהנעליים מוותרות!','How far are we walking? Until the shoes give up!'],['מי הביא מפה? אה, הולכים אחרי התוף.','Who has a map? Ah, we just follow the drum.'],['פעם ראשונה שאני באיילון בלי פקק!','My first time on the Ayalon without a traffic jam!'],['להישאר ביחד, לא לרוץ!','Stay together, no running!'],['ברגל לאיילון, ועדיין יותר מהר מברכב.','On foot to the Ayalon, and still faster than by car.']] };
export const SIT = { title:{ he:'האיילון חסום', en:'The Ayalon is blocked' }, sub:{ he:'יושבים על האספלט, ליד המדורה', en:'People sit down on the asphalt around a small fire' },
  say:[['לשבת, לשבת! האספלט עוד חם מהיום!','Sit down, sit down! The asphalt is still warm from the day!'],['מי הביא מרשמלו? סתם, זה רק קרשים.','Who brought marshmallows? Just kidding, it is only planks.'],['שמישהו ינגן משהו שכולם יודעים!','Somebody play something everybody knows!'],['אבא שלי שונא את הכביש הזה. היום הוא יושב עליו.','My father hates this road. Tonight he is sitting on it.'],['לשלב ידיים, השוטרים מגיעים.','Link arms, the officers are coming.'],['הנהגים שם מצפצפים בקצב, שמעת?','The drivers over there are honking on the beat, did you hear?']],
  drivers:[['חברים, אשתי בדרך ללדת! טוב, לא באמת, אבל בבקשה!','Friends, my wife is in labour! Fine, not really, but please!'],['שעה אני פה! שעה! לפחות תביאו תירס!','I have been here for an hour! An hour! Bring me some corn at least!'],['אני בכלל איתכם! תנו לעבור!','I am even on your side! Let me through!']] };
export const OVER = { title:{ he:'הכביש נפתח', en:'The road opens' }, sub:{ he:'הערב נגמר. הולכים הביתה', en:'The evening is over. People go home' }, say:[['נתראה בשבת הבאה!','See you next Saturday!'],['איבדתי את הקול. שווה.','I lost my voice. Worth it.'],['מי בא לחומוס?','Who is up for hummus?'],['איפה חנינו? לא, ברצינות, איפה חנינו?','Where did we park? No, seriously, where did we park?'],['הרגליים שלי מגישות תלונה.','My feet are filing a complaint.'],['לא לשכוח לזרוק את השלטים לפח.','Do not forget to put the signs in the bin.']], clean:[['כל שבת אותו סיפור. אבל כוסות הם יודעים להשאיר!','Every Saturday the same story. But leaving cups, that they can do!'],['אותי אף אחד לא שואל, אבל לי יש עמדה: פח.','Nobody asks me, but I do have a position: bin.'],['מצאתי שלושה תופים וצופר אחד. למישהו חסר?','I found three drums and one horn. Is anybody missing them?']] };
/** how much of the temperature of a rally (`temperature` above) each part of the evening lets out */
export const WARMTH = { arrive:.35, stage:.6, march:.8, sit:1, clear:1.1, home:.6, after:.2 };
/** what happens near the player when it gets hot (js/crowd/heat.js): from which heat on, in which parts of the evening, how often against the others (w), seconds until the same may happen again, most times an evening.
 *  2023 never gets above .39, so it stays with quarrels, one flare and a plastic bottle or two; 2026 reaches .88 */
export const HEAT = {
  quarrel:{ from:.10, in:'arrive stage march sit home', w:5, rest:34, max:99 }, flare:{ from:.12, in:'stage sit clear', w:1.6, rest:50, max:8 }, push:{ from:.38, in:'stage march', w:2, rest:110, max:3 },
  bottle:{ from:.36, in:'stage march sit clear', w:3, rest:34, max:8 }, rocket:{ from:.42, in:'stage march sit clear', w:2.4, rest:30, max:10 }, stones:{ from:.60, in:'sit clear', w:7, rest:34, max:5 }, burn:{ from:.62, in:'march sit clear', w:9, rest:1e9, max:1 },
};
/** what the player can do about it, and what is said afterwards by people of every kind */
export const PEACE = {
  pair:['שניים שרבים','Two people quarrelling'], part:['להיכנס ביניהם','Step in between'], led:['מי שהפריד ביניהם','The one who made peace'], witness:['להגיד לשוטרים מי הפריד','Tell the officers who made peace'],
  thanks:[['הפרדת ביניהם. מסביב מוחאים כפיים, משני צידי הוויכוח.','You got between them. People clap, on both sides of the argument.'],['נגמר לפני שהתחיל. מישהו מגיש לך יד, ומישהו אחר בקבוק מים.','Over before it began. Somebody shakes your hand, somebody else hands you water.'],['״סוף סוף מישהו עם שכל.״ את זה אמרו שניהם.','"Finally, somebody with sense." Both of them said it.']],
  freed:[['השוטרים הקשיבו, בדקו ושחררו. מגיע לך תודה מכולם.','The officers listened, checked and let go. Everybody owes you a thank-you.'],['עדות אחת הספיקה. האזיקים ירדו.','One witness was enough. The handcuffs came off.']],
};
