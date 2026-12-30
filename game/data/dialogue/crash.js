// Accidents, injuries and everybody who comes: drivers, the hurt, helpers, medics, police, fire brigade, tow truck, sweeper. Format: docs/DIALOGUE.md.
// Used by js/combat/help.js (i_ c_), js/combat/crash.js (cr_) and js/combat/crew.js (md_ cp_ fr_ tw_ sw_).
export const LINES = {
  // ================================================================== the one who is hurt
  i_head: [
    ['ihd_01', 'רגע... ... למה יש שניים ממך?', "Hang on... why are there two of you?", { mood:.4 }],
    ['ihd_02', 'הראש... ... הראש שלי עושה דינג דונג.', "My head... my head's going ding dong.", { mood:.4 }],
    ['ihd_03', 'איזה יום היום? לא, <אל תגיד|אל תגידי>, {אני יודע|אני יודעת}. ... איזה יום היום?', "What day is it? No, don't tell me, I know. ... What day is it?", { mood:.3 }],
    ['ihd_04', 'הכול מסתובב. ... גם <אתה|את>.', "Everything's spinning. So are you.", { mood:.3 }],
    ['ihd_05', 'שמעתי את זה. את הבום של הראש. מבפנים.', "I heard it. The boom of my own head. From the inside.", { mood:.5 }],
  ],
  i_face: [
    ['ifc_01', 'יש לי משהו על הפנים? ... יש. אני רואה לפי הפרצוף שלך.', "Have I got something on my face? ... I have. I can tell by yours.", { mood:.4 }],
    ['ifc_02', 'האף שלי עוד באמצע? רק <תגיד|תגידי> לי שהוא באמצע.', "Is my nose still in the middle? Just tell me it's in the middle.", { mood:.5 }],
    ['ifc_03', 'ממחטה. למישהו יש ממחטה? לא הלחות.', "A tissue. Has anyone got a tissue? Not the wet ones.", { mood:.4 }],
    ['ifc_04', 'ויש לי תמונת מחזור מחר. מצוין.', "And I've got a group photo tomorrow. Excellent.", { mood:.3 }],
  ],
  i_arm: [
    ['iar_01', 'היד... ... לא לגעת. לא לגעת ביד.', "My arm... don't touch it. Don't touch the arm.", { mood:.6 }],
    ['iar_02', '{אני לא מצליח|אני לא מצליחה} לסגור את האצבעות. זה נורמלי?', "I can't close my fingers. Is that normal?", { mood:.5 }],
    ['iar_03', 'שמעתי קליק. ידיים לא אמורות לעשות קליק.', "I heard a click. Arms aren't supposed to click.", { mood:.5 }],
    ['iar_04', 'שמתי יד כדי להציל את עצמי. ... עכשיו מישהו צריך להציל את היד.', "I put my hand out to save myself. Now somebody has to save the hand.", { mood:.4 }],
    ['iar_05', 'זאת היד שאני {כותב|כותבת} איתה. זאת גם היד שאני {אוכל|אוכלת} איתה!', "That's the hand I write with. It's also the hand I eat with!", { mood:.5 }],
  ],
  i_leg: [
    ['ilg_01', 'הרגל. ... {אני לא מרגיש|אני לא מרגישה} אותה, ואז {אני מרגיש|אני מרגישה} אותה מאוד.', "My leg. I can't feel it, and then I feel it very much.", { mood:.5 }],
    ['ilg_02', 'לא, לא, {אני לא יכול|אני לא יכולה} לדרוך על זה.', "No, no, I can't put weight on it.", { mood:.5 }],
    ['ilg_03', 'הקרסול. בדיוק הקרסול של הכדורגל. אותו אחד. הוא מחפש אותי.', "The ankle. Exactly the football ankle. The same one. It's got it in for me.", { mood:.4, sex:'m' }],
    ['ilg_04', 'שנייה... ... עוד שנייה ואני {קם|קמה}. ... עוד הרבה שניות.', "One second... one more second and I'm up. ... Many more seconds.", { mood:.3 }],
    ['ilg_05', 'שילמתי שנה לחדר כושר בשביל הברך הזאת!', "I paid a year of gym membership for this knee!", { mood:.5 }],
  ],
  i_trunk: [
    ['itr_01', 'כואב לי כשאני {נושם|נושמת}. אז {אני לא נושם|אני לא נושמת}.', "It hurts when I breathe. So I'm not breathing.", { mood:.4 }],
    ['itr_02', 'הצלעות... ... לא להצחיק אותי. בבקשה.', "My ribs... don't make me laugh. Please.", { mood:.4 }],
    ['itr_03', 'החגורה. החגורה תפסה אותי חזק. ... תודה לה.', "The belt. The belt caught me hard. ... God bless it.", { mood:.3 }],
    ['itr_04', 'רגע, רגע, האוויר יצא לי. הוא חוזר. הוא תמיד חוזר.', "Wait, wait, the air went out of me. It's coming back. It always comes back.", { mood:.4 }],
  ],
  i_back: [
    ['ibk_01', 'הצוואר נתקע. אני {יכול|יכולה} להסתכל רק ימינה. ... יופי של נוף.', "My neck's locked. I can only look right. ... Lovely view.", { mood:.3 }],
    ['ibk_02', 'הגב. ... {אני לא זז|אני לא זזה}. <תקבל אותי|תקבלי אותי> ככה.', "My back. I'm not moving. You'll have to take me like this.", { mood:.4 }],
    ['ibk_03', 'צליפת שוט. {אני יודע|אני יודעת} איך זה נגמר: שנתיים עם ועדות.', "Whiplash. I know how this ends: two years of medical boards.", { mood:.4 }],
    ['ibk_04', 'נפלתי על הדבר היחיד שאני {יושב|יושבת} עליו.', "I landed on the only thing I sit on.", { mood:.3 }],
  ],
  i_breath: [
    ['ibr_01', '... ... רגע. ... ... אוויר.', "... wait. ... air.", { mood:.5 }],
    ['ibr_02', 'המשאף. בתיק. בכיס הקטן. לא בזה. בקטן יותר.', "My inhaler. In the bag. The small pocket. Not that one. The smaller one.", { mood:.6 }],
    ['ibr_03', 'הגרון שורף לי. מים. ... לא בגזים.', "My throat's burning. Water. ... Not sparkling.", { mood:.4 }],
  ],
  i_eyes: [
    ['iey_01', 'אני לא רואה כלום! מי זה? מי נגע בי?!', "I can't see a thing! Who is that? Who touched me?!", { mood:.7, shout:true }],
    ['iey_02', 'לא לשפשף, לא לשפשף, לא... ... שפשפתי.', "Don't rub, don't rub, don't... I rubbed.", { mood:.4 }],
  ],
  i_weak: [
    ['iwk_01', 'רגע, אני {צריך|צריכה} לשבת. ... הרצפה זה בסדר. הרצפה מצוינת.', "Hold on, I need to sit. The floor's fine. The floor is excellent.", { mood:.2 }],
    ['iwk_03', 'לא אכלתי מהבוקר. ... טוב, קפה. קפה זה לא אוכל, {אני יודע|אני יודעת}.', "I haven't eaten since morning. Well, coffee. Coffee isn't food, I know.", { mood:.3 }],
    ['iwk_04', 'הלב שלי רץ ואני {עומד|עומדת}. ... <תדבר איתי|תדברי איתי>. על משהו. על כל דבר.', "My heart's running and I'm standing still. Talk to me. About something. Anything.", { mood:.6 }],
    ['iwk_05', 'זה עובר. זה תמיד עובר. ... למה זה לא עובר?', "It passes. It always passes. ... Why isn't it passing?", { mood:.6 }],
  ],
  i_heart: [
    ['ihr_01', 'לוחץ לי פה. ... כאילו מישהו יושב לי על החזה.', "It's tight here. Like somebody's sitting on my chest.", { mood:.5 }],
    ['ihr_02', 'אשתי אמרה לי לא לבוא. ... לא להגיד לה שצדקה.', "My wife told me not to come. Don't tell her she was right.", { mood:.3, sex:'m' }],
    ['ihr_03', 'היד השמאלית נרדמה לי. ... זה סתם, נכון?', "My left arm's gone to sleep. That's nothing, right?", { mood:.5 }],
  ],
  i_wait: [
    ['iwt_01', 'מישהו הזמין אמבולנס? לא בשבילי. ... טוב, כן בשבילי.', "Did somebody call an ambulance? Not for me. ... All right, yes, for me.", { mood:.3 }],
    ['iwt_02', 'כמה אנשים מסתכלים? ... <תגיד|תגידי> להם שהכול בסדר.', "How many people are looking? Tell them it's all fine.", { mood:.3 }],
    ['iwt_03', 'קר לי. ... סליחה על הבלגן.', "I'm cold. ... Sorry about the mess.", { mood:.2 }],
    ['iwt_04', 'הנעל שלי. ... מישהו רואה נעל?', "My shoe. ... Can anybody see a shoe?", { mood:.3 }],
    ['iwt_05', 'רק לא להתקשר לאמא שלי. היא תגיע לפני האמבולנס.', "Just don't ring my mother. She'll get here before the ambulance.", { mood:.3, age:'young' }],
  ],
  i_fine: [
    ['ifn_01', 'אני בסדר. אני בסדר. ... מי שם פה כביש?', "I'm fine. I'm fine. ... Who put a road here?", { mood:.3 }],
    ['ifn_02', 'לא קרה כלום. ... רק שנייה. קרה קצת.', "Nothing happened. ... One second. A bit happened.", { mood:.3 }],
    ['ifn_03', '{אני קם|אני קמה}. <תראה|תראי>, {אני קם|אני קמה}. ... עוד לא.', "I'm getting up. Look, I'm getting up. ... Not yet.", { mood:.3 }],
    ['ifn_04', 'שילכו כולם, אין מה לראות. ... <אתה|את> <תישאר|תישארי>.', "Everybody can go, nothing to see. ... You stay.", { mood:.3 }],
  ],
  // ================================================================== those who kneel beside, and the one on the telephone
  c_ask: [
    ['cas_01', '<אתה שומע|את שומעת> אותי? <תסתכל|תסתכלי> עליי. לא על הכביש, עליי.', "Can you hear me? Look at me. Not at the road, at me.", { mood:.4 }],
    ['cas_02', 'איפה כואב? <תראה|תראי> לי עם האצבע.', "Where does it hurt? Show me with your finger.", { mood:.3 }],
    ['cas_03', 'לא לקום. {אני לא רופא|אני לא רופאה}, אבל ראיתי מספיק סדרות.', "Don't get up. I'm no doctor, but I've watched enough series.", { mood:.2 }],
    ['cas_04', 'היי, היי. אני פה. איך קוראים לך?', "Hey, hey. I'm here. What's your name?", { mood:.2 }],
    ['cas_05', '<אתה יכול|את יכולה> להזיז את האצבעות? יופי. ועכשיו ברגליים.', "Can you move your fingers? Good. And now your toes.", { mood:.2 }],
    ['cas_06', 'שנייה, אני {חובש|חובשת} במילואים. לא לזוז.', "One second, I'm a reserve medic. Don't move.", { mood:.3 }],
  ],
  c_calm: [
    ['ccl_01', 'הם כבר בדרך. לנשום. איתי. פנימה... ... החוצה.', "They're on their way. Breathe. With me. In... out.", { mood:.1 }],
    ['ccl_02', 'הכול בסדר. ... חוץ ממה שלא. גם זה יהיה בסדר.', "It's all fine. Except what isn't. That will be fine too.", { mood:.1 }],
    ['ccl_03', '<אתה מחזיק|את מחזיקה> מעמד יפה. אני הייתי כבר {צורח|צורחת}.', "You're doing well. I'd have been screaming by now.", { mood:.2 }],
    ['ccl_04', 'רוצים לדבר על משהו? מה אוכלים אצלכם בשישי?', "Want to talk about something? What do you have for Friday dinner?", { mood:.1 }],
    ['ccl_05', '{אני לא הולך|אני לא הולכת} לשום מקום. גם ככה פספסתי את האוטובוס.', "I'm not going anywhere. I've missed my bus anyway.", { mood:.1 }],
  ],
  c_still: [
    ['cst_01', 'לא להזיז את הצוואר. ככה. ... מצוין.', "Don't move your neck. Like that. ... Excellent.", { mood:.2 }],
    ['cst_02', 'תנו אוויר! לא כולם ביחד! מי שלא עוזר, אחורה!', "Give them air! Not all at once! If you're not helping, back!", { mood:.7, shout:true }],
    ['cst_03', 'מישהו עם ז׳קט? <שים|שימי> לו מתחת לראש. ... לא את החדש, בסדר, את החדש.', "Anyone got a jacket? Put it under the head. Not the new one. Fine, the new one.", { mood:.3 }],
    ['cst_04', 'תפסיקו לצלם ותביאו מים!', "Stop filming and bring water!", { mood:.8, shout:true }],
  ],
  c_wake: [
    ['cwk_01', 'היי! היי! לפתוח עיניים! ... נושם. יש נשימה.', "Hey! Hey! Open your eyes! ... Breathing. There's breath.", { mood:.7, shout:true }],
    ['cwk_02', 'הדופק פה. ... לא פה. ... פה. יש דופק!', "The pulse is here. Not here. ... Here. There's a pulse!", { mood:.6 }],
    ['cwk_03', 'להישאר איתי. שומעים? איתי!', "Stay with me. You hear? With me!", { mood:.7, shout:true }],
    ['cwk_04', 'לסובב על הצד. בעדינות. אחת, שתיים...', "Onto the side. Gently. One, two...", { mood:.4 }],
  ],
  c_mate: [
    ['cmt_01', 'אנחנו ביחד. אני {נוסע|נוסעת} איתכם.', "We're together. I'm coming with you.", { mood:.5, to:'any' }],
    ['cmt_02', 'אמרתי לך לא לרוץ. ... לא משנה. לא משנה. אני פה.', "I told you not to run. Never mind. Never mind. I'm here.", { mood:.5 }],
    ['cmt_03', 'שתי דקות הסתכלתי בטלפון. שתי דקות!', "I looked at my phone for two minutes. Two minutes!", { mood:.6 }],
    ['cmt_04', '<תחזיק|תחזיקי> לי את היד. חזק. ... לא כזה חזק.', "Hold my hand. Tight. ... Not that tight.", { mood:.3 }],
    ['cmt_05', 'הולכים הביתה, <שומע|שומעת>? עם גבס, בלי גבס, הולכים הביתה.', "We're going home, you hear? With a cast, without a cast, we're going home.", { mood:.3 }],
  ],
  c_101: [
    ['c11_01', 'מאה ואחת? יש פה פגיעה. ... כן, אני ממש ליד. ... כן, יש תגובה.', "One-oh-one? There's somebody hurt here. ... Yes, I'm right beside. ... Yes, talking to me.", { mood:.5 }],
    ['c11_02', 'שלום, צריך אמבולנס. ... איפה? רגע, אני {מחפש|מחפשת} שלט. ... <תחפש|תחפשי> את כל האנשים שעומדים ומסתכלים. שם.', "Hello, we need an ambulance. ... Where? Hang on, I'm looking for a sign. ... Look for all the people standing and staring. There.", { mood:.5 }],
    ['c11_03', 'לא, לא קשה. ... רגע. ... כן קשה. תשלחו.', "No, not serious. ... Wait. ... Yes, serious. Send them.", { mood:.5 }],
    ['c11_04', 'כן, ברמקול, {אני שומע|אני שומעת}. ... לא להזיז. הבנתי. לא מזיזים.', "Yes, you're on speaker, I can hear. ... Don't move them. Got it. Nobody's moving anybody.", { mood:.4 }],
    ['c11_05', 'כמה זמן? ... שש דקות? יש פה מישהו על הכביש, <אתה מבין|את מבינה>? ... בסדר. בסדר. מחכים.', "How long? ... Six minutes? There's a person on the road, you understand? ... All right. All right. We're waiting.", { mood:.6 }],
  ],
  c_100: [
    ['c10_01', 'מאה? יש פה תאונה. ... לא, כולם עומדים. ... כן, וצועקים. כן, אלה הם.', "Police? There's been an accident. ... No, everybody's on their feet. ... Yes, and shouting. Yes, that's them.", { mood:.4 }],
    ['c10_02', 'שלום, שתי מכוניות, אחת בתוך השנייה. ... לא, אף אחד לא זז. ... גם הפקק לא.', "Hello, two cars, one inside the other. ... No, nobody's moving. ... Neither is the traffic jam.", { mood:.4 }],
    ['c10_03', 'צריך פה ניידת ומשולש. ... משולש דווקא יש. אז רק ניידת.', "We need a patrol car and a triangle. ... Actually we have a triangle. Just the patrol car, then.", { mood:.3 }],
    ['c10_04', 'תגידו, תאונה זה אצלכם? ... יופי. אז יש לכם אחת.', "Tell me, do you do accidents? ... Lovely. Then you've got one.", { mood:.3 }],
  ],
  c_bye: [
    ['cby_01', 'רפואה שלמה. ... ולהסתכל לשני הצדדים.', "Get well. ... And look both ways.", { mood:.1 }],
    ['cby_02', 'טוב, אז... אני אמשיך. ... להרגיש טוב.', "Right, so... I'll be off. Feel better.", { mood:.1 }],
    ['cby_03', 'אם צריך עדות, יש לך אותי. ... בעצם, אין לך את המספר שלי. לא משנה. הכול יהיה בסדר.', "If you need a witness, you've got me. ... Actually you haven't got my number. Never mind. It'll be fine.", { mood:.1 }],
    ['cby_04', 'לשתות משהו מתוק. ... עצה של סבתא שלי. היא חיה עד תשעים ושבע.', "Drink something sweet. My grandmother's advice. She lived to ninety-seven.", { mood:.1 }],
  ],
  // ================================================================== drivers after the bang
  cr_ok: [
    ['cok_01', '<אתה בסדר|את בסדר>? קודם כול <אתה בסדר|את בסדר>? ... האוטו אחר כך.', "Are you all right? First of all, are you all right? The car comes later.", { mood:.4 }],
    ['cok_02', 'הכול שלם? ידיים? רגליים? ... יופי. עכשיו אפשר לצעוק.', "Everything in one piece? Arms? Legs? ... Good. Now we can shout.", { mood:.3 }],
    ['cok_03', 'סליחה, סליחה, נפגעת? {אני רועד|אני רועדת}. <תראה|תראי>, {אני רועד|אני רועדת}.', "Sorry, sorry, are you hurt? I'm shaking. Look, I'm shaking.", { mood:.6 }],
    ['cok_04', 'יש עוד מישהו ברכב? ... יש חגורה? ... ברוך השם.', "Anyone else in the car? ... Belt on? ... Thank God.", { mood:.4 }],
    ['cok_05', 'לשבת. קודם לשבת. גם אם לא כואב. זה מגיע אחר כך.', "Sit down. Sit first. Even if it doesn't hurt. It comes later.", { mood:.3 }],
  ],
  cr_okre: [
    ['cor_01', 'אני בסדר. ... נראה לי. ... <תשאל|תשאלי> אותי עוד שעה.', "I'm fine. ... I think. ... Ask me in an hour.", { mood:.4 }],
    ['cor_02', 'הלב שלי דופק כמו דרבוקה, אבל כן. {שלם|שלמה}.', "My heart's going like a darbuka, but yes. In one piece.", { mood:.4 }],
    ['cor_04', 'הצוואר קצת. ... לא, לא, {אני עומד|אני עומדת}, זה סימן טוב.', "My neck, a bit. ... No, no, I'm standing, that's a good sign.", { mood:.3 }],
    ['cor_05', 'תודה ששאלת. רוב האנשים מתחילים מהפגוש.', "Thanks for asking. Most people start with the bumper.", { mood:.2 }],
  ],
  cr_angry: [
    ['cag_01', 'איפה היית עם העיניים?! איפה?!', "Where were your eyes?! Where?!", { mood:.9, shout:true }],
    ['cag_02', 'יש לזה ברקס! פדל באמצע! ניסית פעם?!', "It's got a brake! The one in the middle! Ever tried it?!", { mood:.9, shout:true }],
    ['cag_03', 'שבוע! שבוע האוטו הזה אצלי! עוד יש ניילון על הכיסאות!', "A week! I've had this car for a week! There's still plastic on the seats!", { mood:.9, shout:true }],
    ['cag_04', 'מי נתן לך רישיון, משרד התחבורה או הגרלה?', "Who gave you a licence, the Ministry or a raffle?", { mood:.8 }],
    ['cag_05', 'לא, לא, לא. <אל תגיד|אל תגידי> לי ״לא ראיתי״. אני אוטו! אני גדול!', "No, no, no. Don't you say 'I didn't see'. I'm a car! I'm big!", { mood:.9, shout:true }],
    ['cag_06', 'אישה בהריון יכלה להיות פה! ... אין פה, אבל יכלה!', "There could've been a pregnant woman here! There isn't, but there could've been!", { mood:.8, shout:true }],
    ['cag_07', '{אני רגוע|אני רגועה}. {אני הכי רגוע|אני הכי רגועה} שיש! <אל תגיד|אל תגידי> לי להירגע!', "I'm calm. I'm as calm as it gets! Don't tell me to calm down!", { mood:.9, shout:true }],
    ['cag_08', 'ארבעים שנה {אני נוהג|אני נוהגת}, אף שריטה! ... ואז הגעת.', "Forty years I've been driving, not a scratch! ... And then you came along.", { mood:.8, age:'old' }],
  ],
  cr_deny: [
    ['cdn_01', 'אני?! <אתה עצרת|את עצרת> באמצע החיים!', "Me?! You stopped in the middle of life!", { mood:.8, shout:true }],
    ['cdn_02', 'היה לי ירוק. ... היה לי ירוק־צהוב. ... היה לי.', "I had green. ... I had greenish yellow. ... I had it.", { mood:.5 }],
    ['cdn_03', 'שיבואו המצלמות. אני רוצה מצלמות! ... רגע, איפה יש פה מצלמות?', "Let's see the cameras. I want cameras! ... Hang on, where are there cameras here?", { mood:.6 }],
    ['cdn_04', '<אתה זזת|את זזת> אליי. גם הכביש זז אליי. כולם זזו חוץ ממני.', "You moved into me. The road moved into me too. Everybody moved except me.", { mood:.6 }],
    ['cdn_05', '<בוא|בואי> נגיד חמישים־חמישים. ... בסדר, שישים.', "Let's say fifty-fifty. ... Fine, sixty.", { mood:.4 }],
  ],
  cr_sorry: [
    ['csr_01', 'אשמתי. ... כן. {אני אומר|אני אומרת} את זה בקול. אשמתי.', "My fault. ... Yes. I'm saying it out loud. My fault.", { mood:.3 }],
    ['csr_02', 'שנייה אחת לא הסתכלתי. שנייה אחת. ... סליחה.', "I didn't look for one second. One second. ... I'm sorry.", { mood:.4 }],
    ['csr_03', 'סליחה. סליחה. הביטוח שלי, הטלפון שלי, מה <שאתה צריך|שאת צריכה>.', "Sorry. Sorry. My insurance, my number, whatever you need.", { mood:.3 }],
    ['csr_04', '{אני לא יודע|אני לא יודעת} מה להגיד. ... {אני לא ישן|אני לא ישנה} כבר יומיים. זה לא תירוץ.', "I don't know what to say. I haven't slept for two days. That's no excuse.", { mood:.3 }],
  ],
  cr_papers: [
    ['cpp_01', 'רישיון, רישיון רכב, תעודת ביטוח. {אני מצלם|אני מצלמת}, <תצלם|תצלמי> גם, ונגמר יפה.', "Licence, registration, insurance. I take a picture, you take a picture, and it ends nicely.", { mood:.2 }],
    ['cpp_02', '<תן|תני> לי את המספר, אני {מצלצל|מצלצלת} עכשיו, שיהיה לך. ... הנה. ככה זה אמיתי.', "Give me your number, I'll ring you now so you have mine. ... There. That's how you know it's real.", { mood:.2 }],
    ['cpp_03', 'בלי ביטוח? יש לי פחח בפלורנטין, יוצא לשנינו בזול.', "Without the insurance? I've got a panel beater in Florentin, comes out cheap for both of us.", { mood:.2 }],
    ['cpp_04', 'עוד תמונה. גם מהצד. ... חוקר הביטוח שלי אוהב מהצד.', "One more picture. From the side too. My insurance man likes the side.", { mood:.1 }],
    ['cpp_05', 'איך כותבים את השם שלך? עם אל״ף? ... סליחה. היד שלי עוד רועדת.', "How do you spell your name? With an aleph? ... Sorry. My hand's still shaking.", { mood:.2 }],
  ],
  cr_car: [
    ['cca_01', '<תראה|תראי> מה עשו לך, נשמה שלי. ... אני {מדבר|מדברת} עם האוטו.', "Look what they did to you, sweetheart. ... I'm talking to the car.", { mood:.4 }],
    ['cca_02', 'הפנס בחוץ, הפגוש בפנים, והרדיו ממשיך לנגן. גרמנים.', "The light's out, the bumper's in, and the radio's still playing. Germans.", { mood:.3 }],
    ['cca_03', 'זה פח. זה רק פח. ... זה פח שעוד לא גמרתי לשלם.', "It's metal. It's only metal. ... It's metal I haven't finished paying for.", { mood:.4 }],
    ['cca_04', 'הוא עוד מניע? <תקשיב|תקשיבי>. ... זה לא היה הצליל שלו.', "Does it still start? Listen. ... That was not its sound.", { mood:.4 }],
    ['cca_05', 'זה של אבא שלי. ... עדיף היה שאיפגע אני.', "It's my dad's. ... Better if it had been me.", { mood:.6, age:'young' }],
  ],
  cr_shaken: [
    ['csh_01', 'רגע. רגע. ... הידיים שלי לא מפסיקות.', "Wait. Wait. ... My hands won't stop.", { mood:.6 }],
    ['csh_02', '{אני צריך|אני צריכה} להתקשר למישהו. ... {אני לא זוכר|אני לא זוכרת} אף מספר בעל פה.', "I need to ring somebody. ... I don't know a single number by heart.", { mood:.5 }],
    ['csh_03', 'שמעתם את הרעש הזה? ... זה היה אנחנו?', "Did you hear that noise? ... Was that us?", { mood:.5 }],
    ['csh_04', 'חשבתי על הילדים. בחצי שנייה. על שניהם.', "I thought of my kids. In half a second. Both of them.", { mood:.5 }],
  ],
  cr_small: [
    ['csm_01', 'זה כלום. זה שפתון. ... תמשיכו, חיים שלי, אני {מאחר|מאחרת} לחתונה.', "It's nothing. It's lipstick. Carry on, my dear, I'm late for a wedding.", { mood:.1 }],
    ['csm_02', 'פגוש בשביל זה הוא פגוש. ... יום טוב.', "That's what a bumper's for. ... Have a good day.", { mood:.1 }],
    ['csm_03', 'נו, נשיקה. ככה מכירים אנשים בתל אביב.', "Well, a kiss. That's how you meet people in Tel Aviv.", { mood:.1 }],
  ],
  // ================================================================== what it was: the one who caused it
  cr_phone: [
    ['cph_01', 'רק הסתכלתי שנייה בוויז! הוא אמר ״המשך ישר״!', "I only glanced at the navigation! It said 'go straight on'!", { mood:.5 }],
    ['cph_02', 'אמא, רגע, אני אחזור לשיחה. ... עשיתי תאונה. ... לא, אמא. ... אמא, לא עכשיו.', "Mum, I'll call you back. ... I've had an accident. ... No, Mum. ... Mum, not now.", { mood:.4 }],
    ['cph_03', 'זה היה הודעה קולית. הקשבתי. עם האוזניים, לא עם העיניים! ... טוב, גם.', "It was a voice message. I was listening. With my ears, not my eyes! ... Fine, those too.", { mood:.5 }],
  ],
  cr_red: [
    ['crd_01', 'זה היה כתום! ... כתום כהה. ... מאוד כהה.', "It was amber! ... Dark amber. ... Very dark.", { mood:.5 }],
    ['crd_02', 'חשבתי שאני {מספיק|מספיקה}. כל החיים {אני חושב|אני חושבת} שאני {מספיק|מספיקה}.', "I thought I'd make it. All my life I've thought I'd make it.", { mood:.3 }],
    ['crd_03', 'עברת באדום! באדום, מול כולם! יש פה שלושים איש שראו!', "You ran a red! A red, in front of everybody! Thirty people saw it!", { mood:.9, shout:true, to:'any' }],
  ],
  cr_old: [
    ['col_01', 'לחצתי על הברקס! ... הוא האיץ. ... אולי זה לא היה הברקס.', "I pressed the brake! ... It sped up. ... Perhaps it wasn't the brake.", { mood:.4, age:'old' }],
    ['col_02', 'חמישים ושתיים שנה, והדוושות החליפו מקומות. ביום אחד.', "Fifty-two years, and the pedals have changed places. In one day.", { mood:.3 }],
    ['col_03', 'הבת שלי אמרה לי: אבא, תן את המפתחות. ... היא לא צריכה לדעת מזה.', "My daughter said: Dad, hand over the keys. ... She doesn't need to hear about this.", { mood:.3, sex:'m', to:'any' }],
  ],
  cr_door: [
    ['cdo_01', 'פתחתי דלת! דלת! אנשים פותחים דלתות!', "I opened a door! A door! People open doors!", { mood:.6 }],
    ['cdo_02', 'מראה! יש מראה! שתי שניות להסתכל במראה!', "Mirror! There's a mirror! Two seconds to look in the mirror!", { mood:.9, shout:true }],
    ['cdo_03', 'אוי, לא ראיתי אותך. ... הסתכלתי. לא מספיק. סליחה.', "Oh, I didn't see you. ... I looked. Not enough. I'm sorry.", { mood:.4 }],
  ],
  cr_taxi: [
    ['ctx_01', 'הרים יד, עצרתי! זה המקצוע! מונית עוצרת!', "He raised his hand, I stopped! That's the trade! A taxi stops!", { mood:.7, shout:true }],
    ['ctx_02', 'שלושים שנה אני עוצר באמצע הכביש ואף אחד לא התלונן. ... התלוננו. לא נכנסו בי.', "Thirty years I've stopped in the middle of the road and nobody complained. ... They complained. They didn't hit me.", { mood:.5 }],
    ['ctx_03', 'והנוסע ברח! תשעה־עשר שקל על המונה, והוא ברח!', "And the passenger ran off! Nineteen shekels on the meter, and he ran off!", { mood:.8, shout:true }],
  ],
  cr_rain: [
    ['crn_01', 'זה הגשם! גשם ראשון, שמן על הכביש, זה קרח! ... זה גם אני.', "It's the rain! First rain, oil on the road, it's ice! ... It's also me.", { mood:.5 }],
    ['crn_02', 'לחצתי על הברקס והאוטו המשיך לחלום.', "I hit the brake and the car went on dreaming.", { mood:.3 }],
    ['crn_03', 'כל שנה גשם, וכל שנה מופתעים. גם אני.', "Rain every year, and every year we're surprised. Me too.", { mood:.2 }],
  ],
  cr_cat: [
    ['cct_01', 'חתול! היה חתול! {אני נשבע|אני נשבעת}, אפור, עם מבט!', "A cat! There was a cat! I swear, a grey one, with a look!", { mood:.5 }],
    ['cct_02', 'הוא בסדר? החתול? ... <תראה|תראי> אותו, יושב ומתלקק. אנחנו פה מעוכים והוא מתלקק.', "Is he all right? The cat? ... Look at him, sitting there washing. We're squashed here and he's washing.", { mood:.4 }],
    ['cct_03', 'מה {הייתי צריך|הייתי צריכה} לעשות, לדרוס אותו? <תגיד|תגידי> לי בפנים.', "What was I supposed to do, run him over? Tell me to my face.", { mood:.6 }],
  ],
  cr_scooter: [
    ['csc_01', 'נסעתי נגד הכיוון, אבל נסעתי לאט!', "I was going the wrong way, but I was going slowly!", { mood:.4 }],
    ['csc_02', 'השביל נגמר! הוא פשוט נגמר! באמצע! איפה {אני אמור|אני אמורה} להיות?!', "The lane ended! It just ends! In the middle! Where am I supposed to be?!", { mood:.8, shout:true }],
    ['csc_03', 'הקסדה בבית. ... {אני יודע|אני יודעת}. {אני יודע|אני יודעת}.', "The helmet's at home. ... I know. I know.", { mood:.3 }],
  ],
  cr_rider: [
    ['crr_01', 'המשלוח! <תבדוק|תבדקי> את המרק! ... הרגל אחר כך, קודם המרק!', "The delivery! Check the soup! ... The leg later, first the soup!", { mood:.7, shout:true }],
    ['crr_02', 'שלוש דקות היו לי. שלוש. ... עכשיו אין לי כלום.', "I had three minutes. Three. ... Now I've got nothing.", { mood:.4 }],
    ['crr_03', 'הלקוח מתקשר. ... <תענה|תעני> לו. <תגיד|תגידי> שהפיצה עברה תאונה.', "The customer's ringing. ... You answer. Tell him the pizza's been in an accident.", { mood:.3 }],
  ],
  cr_walk: [
    ['cwl_01', 'מעבר חציה! פסים! לבן, שחור, לבן! מה לא ברור?!', "Zebra crossing! Stripes! White, black, white! What's unclear?!", { mood:.9, shout:true }],
    ['cwl_02', 'ירדת לכביש עם הראש בטלפון! ... {אני עוד רועד|אני עוד רועדת}.', "You stepped into the road with your head in your phone! ... I'm still shaking.", { mood:.7 }],
  ],
  // ================================================================== everybody around
  cr_saw: [
    ['csw_01', 'ראיתי הכול. הכול! ... מהאמצע.', "I saw everything. Everything! ... From the middle.", { mood:.4 }],
    ['csw_02', 'אני {עד|עדה}! {אני כותב|אני כותבת} את השעה! ... למישהו יש עט?', "I'm a witness! I'm writing down the time! ... Has anyone got a pen?", { mood:.5 }],
    ['csw_03', 'הלבן אשם. לא, הכהה. ... מאיפה בא השלישי?', "The white one's to blame. No, the dark one. ... Where did the third one come from?", { mood:.3 }],
    ['csw_04', 'אני {גר|גרה} פה בקומה שלישית. כל שבוע. כל שבוע! כתבתי לעירייה!', "I live here on the third floor. Every week. Every week! I wrote to the council!", { mood:.6 }],
    ['csw_05', 'יש לי את זה בווידאו. ... רק הסוף. אבל סוף חזק.', "I've got it on video. ... Only the end. But it's a strong end.", { mood:.3 }],
    ['csw_06', 'שמעתי ברקסים, אמרתי: אחת, שתיים... בום. {אני תמיד צודק|אני תמיד צודקת}.', "I heard brakes, I said: one, two... boom. I'm always right.", { mood:.3 }],
  ],
  cr_look: [
    ['clk_01', 'נו, מה, אין הרוגים? ... ברוך השם. ... נשאר עוד קצת.', "Well, nobody dead? ... Thank God. ... I'll stay a bit.", { mood:.2 }],
    ['clk_02', 'פחחות וצבע, אלף שמונה מאות. ... {אני רק אומר|אני רק אומרת}.', "Panels and paint, one thousand eight hundred. ... I'm just saying.", { mood:.1 }],
    ['clk_03', 'ככה זה כשסוגרים נתיב בשביל רכבת קלה שמגיעה בעוד עשר שנים.', "That's what you get for closing a lane for a light rail that's ten years away.", { mood:.4 }],
    ['clk_04', 'העיקר הבריאות. הפח מתיישר.', "Health comes first. Metal can be straightened.", { mood:.1 }],
    ['clk_05', 'הייתי שם כיכר. אמרתי את זה עוד לפני שבנו את הצומת.', "I'd have put a roundabout. I said so before they built the junction.", { mood:.2 }],
    ['clk_06', 'מישהו צריך מים? יש לי קרים. ... חינם, כן, לא להתרגל.', "Anyone need water? I've got cold ones. ... Free, yes, don't get used to it.", { mood:.1 }],
  ],
  cr_jam: [
    ['cjm_01', 'מה קרה שם? ... תאונה? ... יופי. ארבעים דקות אני פה בלי סיבה, עכשיו יש סיבה.', "What happened up there? ... An accident? ... Great. Forty minutes here for no reason, now there's a reason.", { mood:.5 }],
    ['cjm_02', 'תזיזו לצד! אפשר לריב גם בצד!', "Move it to the side! You can argue at the side too!", { mood:.8, shout:true }],
    ['cjm_03', 'כולם מאטים להסתכל! מה יש להסתכל?! ... וואו. טוב, כן.', "Everybody slows down to look! What's there to look at?! ... Wow. All right, yes.", { mood:.6 }],
    ['cjm_04', 'שמאל, ימין, מרכז, לא מעניין אותי, רק שהנתיב הזה ייפתח!', "Left, right, centre, I don't care, as long as this lane opens!", { mood:.7, shout:true }],
    ['cjm_05', '{אני סוגר|אני סוגרת} מנוע. {פותח|פותחת} בוטנים. ... מישהו רוצה בוטנים?', "I'm switching off the engine. Opening the peanuts. ... Anyone want peanuts?", { mood:.1 }],
  ],
  cr_direct: [
    ['cdr_01', '<סע, סע, סע|סעי, סעי, סעי>! מה <אתה מסתכל|את מסתכלת>, זה לא מוזיאון!', "Go, go, go! What are you looking at, it's not a museum!", { mood:.7, shout:true }],
    ['cdr_02', 'רגע! הלבן עומד! ... עכשיו הכחול! לא זה, הכחול!', "Wait! White one, stop! ... Now the blue one! Not that one, the blue one!", { mood:.7, shout:true }],
    ['cdr_03', 'לאט! יש זכוכיות! לאט אמרתי!', "Slowly! There's glass! Slowly, I said!", { mood:.7, shout:true }],
    ['cdr_04', 'אחד־אחד, כמו מסטיקים! ... יופי. כולם נהגים מצוינים כשמישהו עומד להם מול הפנים.', "One by one, like chewing gum! ... Lovely. Everybody drives well with somebody standing in front of their face.", { mood:.4 }],
  ],
  cr_after: [
    ['caf_01', 'טוב. ... נדבר מחר. בלי עורכי דין. ... בתקווה.', "Right. ... We'll talk tomorrow. Without lawyers. ... Hopefully.", { mood:.1 }],
    ['caf_02', 'נו, יש צד טוב: הכרתי אותך. ... לא, אין צד טוב.', "Well, there's a bright side: I met you. ... No, there's no bright side.", { mood:.2 }],
    ['caf_03', 'לנסוע לאט. שנינו.', "Drive slowly. Both of us.", { mood:.1 }],
    ['caf_04', 'סליחה שצעקתי. ... זה הפחד צעק.', "Sorry I shouted. ... It was the fright shouting.", { mood:.1 }],
  ],
  // ================================================================== the medics
  md_first: [
    ['mdf_01', '״שתי דקות״, מתנדבים! ... היו שלוש. היה פקק.', "'Two Minutes', volunteers! ... It was three. There was traffic.", { mood:.3 }],
    ['mdf_02', 'שלום שלום, אני החובש. מי פה החולה ומי פה המומחים?', "Hello, hello, I'm the medic. Who's the patient here and who are the experts?", { mood:.2 }],
    ['mdf_03', 'לפנות לי שני מטר. תודה. ... שני מטר, לא שני סנטימטר.', "Clear me two metres. Thank you. ... Two metres, not two centimetres.", { mood:.4 }],
    ['mdf_04', 'עזבתי צ׳ולנט על האש בשביל הברך שלך. אז <בוא|בואי> נראה.', "I left a stew on the stove for that knee of yours. So let's have a look.", { mood:.1 }],
  ],
  md_check: [
    ['mdc_01', '<תסתכל|תסתכלי> על האצבע שלי. ... לא על הטלפון. על האצבע.', "Look at my finger. ... Not at the phone. At the finger.", { mood:.1 }],
    ['mdc_02', 'כואב כשאני {לוחץ|לוחצת} פה? ... ופה? ... ובארנק?', "Does it hurt when I press here? ... And here? ... And in the wallet?", { mood:.1 }],
    ['mdc_03', 'דופק טוב, לחץ דם של אחרי כביש. נורמלי.', "Good pulse, blood pressure of somebody just off the road. Normal.", { mood:.1 }],
    ['mdc_04', '<תגיד|תגידי> לי שם, איזה יום, ומי זכה באירוויזיון. ... שתיים מתוך שלוש, מצוין.', "Tell me your name, what day it is and who won Eurovision. ... Two out of three, excellent.", { mood:.1 }],
    ['mdc_05', '{אני חובש|אני חובשת} את זה עכשיו. יעקצץ. ... שיקרתי. ישרוף.', "I'm dressing this now. It'll tingle. ... I lied. It'll burn.", { mood:.1 }],
  ],
  md_go: [
    ['mdg_01', 'לוקחים לאיכילוב. ... כן, יש שם חניה. לנו.', "We're taking you to Ichilov. ... Yes, there's parking. For us.", { mood:.1 }],
    ['mdg_02', 'שלוש, שתיים, אחת, הרמה. ... <אתה קל|את קלה>, תודה.', "Three, two, one, lift. ... You're light, thank you.", { mood:.1 }],
    ['mdg_03', 'מי נוסע איתנו? אחד. ... לא כל השכונה, אחד.', "Who's riding with us? One. ... Not the whole neighbourhood, one.", { mood:.2 }],
    ['mdg_04', 'תפנו נתיב! עוברים עם מיטה!', "Clear a lane! Stretcher coming through!", { mood:.6, shout:true }],
  ],
  md_home: [
    ['mdh_01', 'לא צריך בית חולים. צריך תה, ספה, ומישהו שיקשיב לסיפור.', "No hospital needed. You need tea, a sofa and somebody to listen to the story.", { mood:.1 }],
    ['mdh_02', 'קרח עשרים דקות, רגל למעלה, ולא לשחק גיבורים. ... שמעתי את זה גם מאשתי.', "Ice for twenty minutes, leg up, and no playing hero. ... My wife tells me the same.", { mood:.1, sex:'m' }],
    ['mdh_03', 'אם <אתה מקיא|את מקיאה> או רואה כפול, מיון. אם <אתה רואה|את רואה> חשבון חשמל כפול, זה כבר לא אצלי.', "If you vomit or see double, emergency room. If you see your electricity bill double, that's not my department.", { mood:.1 }],
  ],
  md_icu: [
    ['mdi_01', 'נט״ן במקום. מי ראה מה קרה? משפט אחד!', "Intensive care on the scene. Who saw what happened? One sentence!", { mood:.5 }],
    ['mdi_02', 'צווארון, לוח גב, ולאט. ... לאט זה הכי מהר.', "Collar, backboard, and slowly. ... Slowly is fastest.", { mood:.3 }],
    ['mdi_03', 'להישאר איתי. <אתה עושה|את עושה> עבודה מצוינת. רק לנשום.', "Stay with me. You're doing an excellent job. Just breathe.", { mood:.2 }],
  ],
  // ================================================================== the police of the road
  cp_come: [
    ['cpc_01', 'שלום לכולם. מי הנהגים? ... אחד־אחד. מי שצועק ראשון מדבר אחרון.', "Hello, everybody. Who are the drivers? ... One at a time. Whoever shouts first talks last.", { mood:.4 }],
    ['cpc_02', 'קודם כול, יש נפגעים? ... יופי. עכשיו נעבור לסיפורים.', "First of all, anybody hurt? ... Good. Now let's get to the stories.", { mood:.3 }],
    ['cpc_03', 'לא נוגעים ברכבים. לא נוגעים אחד בשני. מצוין.', "Nobody touches the cars. Nobody touches each other. Excellent.", { mood:.4 }],
  ],
  cp_what: [
    ['cpw_01', 'מהתחלה. לא מהגן. מהרמזור.', "From the beginning. Not kindergarten. The traffic light.", { mood:.3 }],
    ['cpw_02', '<אתה אומר|את אומרת> ״פתאום״. בכל דוח שלי יש ״פתאום״.', "You say 'suddenly'. Every report of mine has a 'suddenly' in it.", { mood:.2 }],
    ['cpw_03', 'כמה נסעת? ... חמישים. כולם פה תמיד חמישים.', "How fast were you going? ... Fifty. Everybody here is always doing fifty.", { mood:.3 }],
    ['cpw_04', '{אני רושם|אני רושמת}. ... לאט. היד שלי בת שש־עשרה שעות.', "I'm writing it down. ... Slowly. My hand's sixteen hours old.", { mood:.2 }],
  ],
  cp_tell: [
    ['cpt_01', 'נסעתי רגיל, ואז פתאום הוא היה שם.', "I was driving normally, and then suddenly there he was.", { mood:.5 }],
    ['cpt_02', 'השוטר, {אני אומר|אני אומרת} את האמת: הסתכלתי על השעון.', "Officer, I'll tell you the truth: I was looking at my watch.", { mood:.3 }],
    ['cpt_03', 'מאיפה להתחיל? ... הבוקר התחיל כבר לא טוב.', "Where do I start? ... The morning already began badly.", { mood:.4 }],
    ['cpt_04', 'אני רוצה שיירשם שאני בירוק. באותיות גדולות.', "I want it on record that I had green. In capital letters.", { mood:.5 }],
  ],
  cp_breath: [
    ['cpb_01', 'לנשוף. חזק. עוד, עוד, עוד... ... להפסיק. לנשום.', "Blow. Hard. More, more, more... stop. Breathe.", { mood:.3 }],
    ['cpb_02', 'ינשוף. ... לא, זה לא כינוי. זה המכשיר.', "The owl. ... No, it's not a nickname. It's the device.", { mood:.2 }],
  ],
  cp_clean: [
    ['cpn_01', 'אפס. ... כל הכבוד. רק תה עם נענע.', "Zero. ... Well done. Only mint tea.", { mood:.1 }],
    ['cpn_02', 'נקי. אז זה סתם נהיגה. ... גם על זה יש סעיף.', "Clean. So it's just the driving. ... There's a section for that too.", { mood:.2 }],
  ],
  cp_drunk: [
    ['cpd_01', 'ארבע מאות ועשרים. ... זה לא ציון. המפתחות אליי.', "Four hundred and twenty. ... That's not a mark. Keys to me.", { mood:.5 }],
    ['cpd_02', '״רק בירה אחת״. ... באיזה גודל, אמבטיה?', "'Just one beer.' ... What size, a bathtub?", { mood:.4 }],
  ],
  cp_end: [
    ['cpe_01', 'זהו, לפתוח את הכביש. ... ותתקשרו למי שאתם אוהבים. זה לא נוהל, זה עצה.', "That's it, open the road. ... And ring somebody you love. That's not procedure, that's advice.", { mood:.1 }],
    ['cpe_02', 'קיבלתם מספר אירוע. לשמור. הביטוח יאהב אתכם.', "You've got your case number. Keep it. The insurance will love you.", { mood:.1 }],
    ['cpe_03', 'דוח לך, זימון לך, ולי ארבעה עמודים. ... כולם הפסידו היום.', "A fine for you, a summons for you, and four pages for me. ... Everybody lost today.", { mood:.2 }],
  ],
  // ================================================================== fire brigade, tow truck, sweeper
  fr_come: [
    ['frb_01', 'כולם אחורה, חמישה מטר! מי בפנים?', "Everybody back, five metres! Who's inside?", { mood:.6, shout:true }],
    ['frb_02', 'דלת תקועה. ... נדבר איתה יפה, ואם לא, יש לי מספריים.', "Door's stuck. ... We'll talk to it nicely, and if not, I've got scissors.", { mood:.3 }],
    ['frb_03', 'שלום שם בפנים! {אני חותך|אני חותכת} את האוטו, לא אותך. לעצום עיניים!', "Hello in there! I'm cutting the car, not you. Close your eyes!", { mood:.4, shout:true }],
  ],
  fr_out: [
    ['fro_01', 'יצא! ... לאט, לאט. ... הדלת לא תחזור לעבוד.', "It's out! ... Slowly, slowly. ... The door won't be coming back to work.", { mood:.2 }],
    ['fro_02', 'חילוץ נקי. ... מי שרוצה את הדלת, למזכרת.', "Clean rescue. ... If anyone wants the door as a souvenir.", { mood:.1 }],
    ['fro_03', 'כיביתי. ... לא לפתוח מכסה מנוע. אף פעם. שמישהו ירשום את זה.', "It's out. ... Don't open the bonnet. Ever. Somebody write that down.", { mood:.3 }],
  ],
  tw_come: [
    ['twc_01', 'מי הזמין גרר? ... אף פעם אף אחד לא שמח לראות אותי.', "Who ordered a tow truck? ... Nobody's ever happy to see me.", { mood:.2 }],
    ['twc_02', 'לאן? למוסך של הביטוח או למוסך של בן דוד שלי? ... זה אותו מוסך.', "Where to? The insurance's garage or my cousin's garage? ... It's the same garage.", { mood:.1 }],
    ['twc_03', 'להוציא דברים אישיים! ארנק, סנדוויץ׳, אמא־שלי־מתקשרת! עולים!', "Take out your personal things! Wallet, sandwich, whatever! Going up!", { mood:.3 }],
  ],
  tw_load: [
    ['twl_01', 'יאללה, בובה, לאט, לאט... ... מקום ראשון.', "Come on, doll, slowly, slowly... first class.", { mood:.1 }],
    ['twl_02', 'קשור כמו סלמי. ... חתימה פה, פה, ופה ליתר ביטחון.', "Tied up like a salami. ... Signature here, here, and here to be safe.", { mood:.1 }],
  ],
  sw_come: [
    ['swc_01', 'זכוכיות, שמן, מחזיר אור. ... כל תאונה אותו מתכון.', "Glass, oil, a reflector. ... Every accident's the same recipe.", { mood:.1 }],
    ['swc_02', 'עוד מטר, עוד מטר... ... {אני מטאטא|אני מטאטאת}, אתם נוסעים. ככה זה עובד.', "One more metre, one more... I sweep, you drive. That's how it works.", { mood:.1 }],
    ['swc_03', 'חול על השמן, שלום על ישראל.', "Sand on the oil, peace upon Israel.", { mood:.1 }],
  ],
  // ================================================================== the player in it
  cr_you: [ // the other driver to the player
    ['cyu_01', '<תגיד|תגידי>, <אתה רציני|את רצינית>?! לצאת מהאוטו! ... בבקשה!', "Are you for real?! Get out of the car! ... Please!", { mood:.8, shout:true }],
    ['cyu_02', 'קודם כול, נפגעת? ... לא? אז עכשיו: מה זה היה?!', "First of all, are you hurt? ... No? Then now: what was that?!", { mood:.7 }],
    ['cyu_03', 'היי! היי! לא נוסעים! מחליפים פרטים!', "Hey! Hey! Nobody drives off! We swap details!", { mood:.8, shout:true }],
    ['cyu_04', 'יופי. יופי! יש לי פגישה בעוד עשר דקות ואוטו בצורת אקורדיון.', "Great. Great! I've got a meeting in ten minutes and a car shaped like an accordion.", { mood:.7 }],
  ],
  cr_paid: [
    ['cpa_01', 'במזומן? ... <אתה יודע|את יודעת> מה, על הפרצוף שלך, סגרנו.', "Cash? ... You know what, for that face of yours, done.", { mood:.1 }],
    ['cpa_02', 'זה מכסה את הפגוש. את הלב לא. ... שיהיה.', "That covers the bumper. Not the heart. ... Fine.", { mood:.2 }],
  ],
  cr_fled: [
    ['cfl_01', 'ברחו! תאונה וברחו! מישהו ראה מספר?!', "They ran! Hit and run! Did anyone get the number?!", { mood:1, shout:true }],
    ['cfl_02', 'שתיים, שבע, אחת, משהו... ... צילמתי! יש לי את הלוחית!', "Two, seven, one, something... I filmed it! I've got the plate!", { mood:.8, shout:true }],
  ],
  cr_calm: [
    ['ccm_01', 'בסדר. ... בסדר. נשמתי. ... פרטים?', "All right. ... All right. I've breathed. ... Details?", { mood:.2 }],
    ['ccm_02', 'אמרת סליחה. ... לא {הייתי מוכן|הייתי מוכנה} לזה. ... טוב. פגוש, לא נורא.', "You said sorry. ... I wasn't ready for that. ... Fine. A bumper, no big deal.", { mood:.1 }],
  ],
};
