// What people say to and about things: animals, cars, houses, street furniture, what lies around, and what they do all alone (verbs of data/life.js).
// {a|b} = a man | a woman speaks, <a|b> = said to a man | a woman. Format: docs/DIALOGUE.md.
export const LINES = {
  // ------------------------------------------------------------------ animals
  l_pet: [
    ['mpt_1', 'מי פה מתוק? מי? ... לא אני. טוב, אולי קצת.', "Who is the sweet one here? Who? ... Not me. Well, maybe a little.", { tags:['animals'] }],
    ['mpt_2', 'איזו פרווה. ... אצל מי מסתפרים פה?', "What fur. ... Who does your hair?", { tags:['animals'] }],
    ['mpt_3', 'ככה. ... מאחורי האוזן. ... גם אצלי זה עובד.', "Like that. ... Behind the ear. ... It works on me too.", { tags:['animals'] }],
    ['mpt_4', 'סוף סוף מישהו ברחוב הזה שלא מדבר.', "At last somebody in this street who doesn't talk.", { tags:['animals'] }],
  ],
  l_feed: [
    ['mfd_1', 'הנה. ... לאט! ... טוב, לא לאט.', "Here you are. ... Slowly! ... All right, not slowly.", { tags:['animals','food'] }],
    ['mfd_2', 'זה עלה שלושים שקל, שתדעו. ... לא מעניין אותך, אה.', "That cost thirty shekels, just so you know. ... You don't care, do you.", { tags:['animals','food'], to:'any' }],
    ['mfd_3', 'חצי לי, חצי לך. ... לקחת את שני החצאים.', "Half for me, half for you. ... You took both halves.", { tags:['animals','food'] }],
  ],
  l_come: [
    ['mcm_1', 'פסס פסס פסס! ... בוא, בוא, בוא.', "Pss pss pss! ... Come, come, come.", { tags:['animals'], to:'any' }],
    ['mcm_2', 'היי, חבר! ... לפה!', "Hey, friend! ... Over here!", { tags:['animals'], to:'any' }],
    ['mcm_3', 'יש לי אוכל! ... אין לי אוכל. אבל לבוא אפשר.', "I've got food! ... I haven't got food. But you may come anyway.", { tags:['animals'] }],
  ],
  l_play: [
    ['mpl_1', 'איפה הכדור? ... אין כדור. ... אבל איזו התלהבות!', "Where's the ball? ... There is no ball. ... But what enthusiasm!", { tags:['animals'] }],
    ['mpl_2', 'תפסת אותי! ... לא, אני אותך! ... בסדר, תפסת.', "You caught me! ... No, I caught you! ... All right, you win.", { tags:['animals'] }],
    ['lzb_74', 'קדימה! ... לא, בכיוון השני! ... גם טוב!', "Go! ... No, the other way! ... That works too!"],
  ],
  l_talkto: [
    ['mtk_1', 'מה אומרים? ... גם אני {חושב|חושבת} ככה.', "What do you say? ... I think so too.", { tags:['animals'] }],
    ['mtk_2', 'תגיד, גם אצלכם העלו את שכר הדירה?', "Tell me, did they raise your rent as well?", { tags:['animals','rent'], to:'any' }],
    ['mtk_3', 'שתיקה זה גם תשובה. ... תשובה טובה, אפילו.', "Silence is an answer too. ... A good one, even.", { tags:['animals'] }],
  ],
  l_shoo: [
    ['msh_1', 'קישטה! ... בבקשה. ... קישטה, בבקשה.', "Shoo! ... Please. ... Shoo, please.", { tags:['animals'] }],
    ['msh_2', 'יאללה, יאללה, יש לך רחוב שלם.', "Off you go, you have a whole street.", { tags:['animals'] }],
    ['lzb_75', 'אין פה אוכל. ... טוב, יש, אבל לא בשבילך.', "There's no food here. ... All right, there is, but not for you."],
  ],
  // ------------------------------------------------------------------ cars
  l_peek: [
    ['mpk_1', 'כיסא תינוק, שלושה מטריות, כפכף אחד. ... איפה השני?', "A baby seat, three umbrellas, one flip-flop. ... Where's the other one?"],
    ['mpk_2', 'קבלות של חניון. ... ועוד קבלות. ... אפשר לקנות מזה אוטו.', "Car park receipts. ... More receipts. ... One could have bought a car for that.", { tags:['parking','money'] }],
    ['mpk_3', 'מישהו שכח פה אוגוסט שלם של חול.', "Somebody left a whole August of sand in there.", { tags:['sea'] }],
    ['mpk_4', 'נקי מדי. ... מי נוסע באוטו נקי בעיר הזאת? בלש.', "Too clean. ... Who drives a clean car in this city? A detective."],
  ],
  l_knock: [
    ['mkn_1', 'הלו? יש פה מישהו?', "Hello? Anybody there?"],
    ['mkn_2', 'תוק תוק. ... אף פעם לא שואלים ״מי שם״. חבל.', "Knock knock. ... Nobody ever asks who is there. A pity."],
    ['mkn_3', 'סליחה! רק שאלה קטנה!', "Excuse me! Just a small question!"],
  ],
  l_window_down: [
    ['mwd_1', 'כן? ... אני לא {יוצא|יוצאת} מהחניה, אם זה מה שרצית לשאול.', "Yes? ... I'm not leaving this parking space, if that's what you wanted to ask.", { tags:['parking'] }],
    ['mwd_2', 'מה? ירוק? ... לא ירוק. ... מה?', "What? Is it green? ... It isn't green. ... What?", { tags:['traffic'] }],
    ['mwd_3', 'לא קונה כלום. ... מה מוכרים?', "I'm not buying anything. ... What are you selling?"],
    ['mwd_4', 'אם זה על הווינקר, אני {יודע|יודעת}. הוא ככה משנת אלפיים ותשע.', "If it's about the indicator, I know. It has been like that since 2009.", { tags:['traffic'] }],
  ],
  l_write: [
    ['mwr_1', '״נא לשטוף״. ... קלאסי.', "\"Please wash me.\" ... A classic."],
    ['mwr_2', '״גם פה מישהו גר״. ... יפה. עמוק.', "\"Somebody lives here too.\" ... Nice. Deep."],
    ['mwr_3', 'חתול. ... עם שפם. ... זה עקום, אבל זה יפה.', "A cat. ... With whiskers. ... It's crooked, but it's nice."],
  ],
  l_note: [
    ['mnt_1', '״חנית כל כך יפה שחיכיתי לראות אותך״. ... שיישברו להם הראש.', "\"You parked so well that I waited to see you.\" ... Let them wonder.", { tags:['parking'] }],
    ['mnt_2', '״סליחה על השריטה״. ... אין שריטה. שיחפשו.', "\"Sorry about the scratch.\" ... There is no scratch. Let them look for it."],
    ['mnt_3', '״ראיתי. שתקתי״. ... זה יעבוד על כל אחד.', "\"I saw. I kept quiet.\" ... That works on anybody."],
  ],
  l_lift: [
    ['mlf_1', 'לכיוון הים? ... או לכל כיוון שיש בו מזגן?', "Towards the sea? ... Or any direction with air conditioning?", { tags:['way'] }],
    ['mlf_2', 'אפשר טרמפ? אני {שותק|שותקת} כל הדרך. ... כמעט.', "Could I get a lift? I'll be quiet all the way. ... Almost.", { tags:['way'] }],
    ['lzb_76', 'אני רק עד הרמזור. ... או עד סוף הפקק, מה שבא קודם.', "Only as far as the lights. ... Or to the end of the jam, whichever comes first."],
  ],
  l_lift_yes: [
    ['mly_1', 'הייתי {לוקח|לוקחת}, אבל אני {עומד|עומדת} פה כבר עשרים דקות. ברגל זה יותר מהר.', "I would, but I've been standing here for twenty minutes. It's faster on foot.", { tags:['traffic'] }],
    ['mly_2', 'בכיף! ... רגע, האוטו מלא בקרטונים. אני {עובר|עוברת} דירה. שוב.', "With pleasure! ... Wait, the car is full of boxes. I'm moving. Again.", { tags:['home'] }],
    ['lzb_77', '<עלה|עלי>! ... המזגן לא עובד, אבל השיחה טובה.', "Get in! ... The air conditioning is broken, but the conversation's good."],
  ],
  l_lift_no: [
    ['mlx_1', 'טרמפ? באלפיים עשרים ושש? ... יש אפליקציה לזה. יש שמונה.', "A lift? In 2026? ... There's an app for that. There are eight.", { era:2026, tags:['refusal'] }],
    ['mlx_2', 'אין מקום. ... אלה התיקים של הילדים. ... אין ילדים, רק התיקים.', "No room. ... Those are the kids' bags. ... No kids, only the bags.", { tags:['refusal'] }],
    ['mlx_3', 'אמא שלי ראתה סדרה על זה. ... סליחה.', "My mother saw a series about that. ... Sorry.", { tags:['refusal'] }],
    ['mlx_4', 'אני רק {מחפש|מחפשת} חניה. אין לי כיוון. אין לי כבר שום כיוון.', "I'm only looking for a parking space. I have no direction. I have no direction left at all.", { tags:['parking'] }],
  ],
  // ------------------------------------------------------------------ houses, doors, shops
  l_shut: [
    ['msu_1', 'סגור. ... השלט אומר ״חוזר מיד״. השלט דהוי.', "Closed. ... The sign says \"back in a minute\". The sign has faded."],
    ['msu_2', 'אף אחד. ... יש שם אור, אבל אף אחד.', "Nobody. ... There's a light on, but nobody."],
    ['msu_3', 'סגור. ... בעיר שלא ישנה. ... היא מנמנמת.', "Closed. ... In the city that never sleeps. ... It naps."],
  ],
  l_door: [
    ['mdr_1', 'לא בבית!', "Not at home!", { mood:.3 }],
    ['mdr_2', 'יש אינטרקום! בשביל מה יש אינטרקום?', "There's an intercom! What do you think the intercom is for?", { mood:.5 }],
    ['mdr_3', 'השליח? תשאיר למטה! ... איפה שנעלם תמיד!', "The courier? Leave it downstairs! ... Where it always disappears!", { mood:.3, to:'any' }],
  ],
  l_wc: [
    ['mwc_1', 'תפוס!', "Occupied!", { mood:.5 }],
    ['mwc_2', 'עוד רגע! ... יש פה טלפון תקוע!', "One moment! ... There's a phone stuck in here!", { mood:.5 }],
    ['mwc_3', 'יש תור! ... מבפנים!', "There's a queue! ... On the inside!", { mood:.4 }],
  ],
  l_shelter: [
    ['mst_1', 'הסיסמה? ... סתם. זה החדר של התופים. ... שלוש, ארבע...', "The password? ... Just kidding. This is the drum room. ... Three, four...", { mood:.2 }],
    ['mst_2', 'מקלט, מחסן, ומועדון ברידג׳. בסדר הזה. ... <תחזור|תחזרי> ביום שלישי.', "Shelter, storeroom and bridge club. In that order. ... Come back on Tuesday.", { mood:.2 }],
    ['mst_3', '... מי שדופק, שיביא נורה!', "... Whoever is knocking, bring a light bulb!", { mood:.3 }],
  ],
  l_names: [
    ['mnm_1', 'שמונה שמות ושלוש כוסות של קפה. ... בניין עם אופי.', "Eight names and three coffee cups. ... A house with character."],
    ['mnm_2', 'כולם פה עם שם משפחה כפול. אין פלא שאין מקום.', "Everybody here has a double surname. No wonder there's no room."],
    ['lzb_78', '״משפחת לוי״, ״לוי״, ו״לוי, לא קשור״.', "\"The Levi family\", \"Levi\", and \"Levi, no relation\"."],
    ['lzb_79', 'שם אחד בערבית, אחד ברוסית, אחד בצרפתית. ... והפתק על הרעש, בעברית.', "One name in Arabic, one in Russian, one in French. ... And the note about the noise in Hebrew."],
  ],
  l_nobody: [
    ['mnb_1', 'אין תשובה. ... גם זה עונה על משהו.', "No answer. ... That answers something too."],
    ['mnb_2', 'כלום. ... אולי הם רואים אותי ומחכים שאלך.', "Nothing. ... Maybe they can see me and are waiting for me to go."],
    ['lzb_80', 'אני {שומע|שומעת} טלוויזיה. ... והנה היא נעשתה חלשה יותר.', "I can hear a television. ... And there it goes, a little quieter."],
  ],
  l_listen: [
    ['mls_1', 'מישהו מזיז רהיטים. ... או מחנך כלב. ... או שניהם.', "Somebody's moving furniture. ... Or training a dog. ... Or both.", { tags:['neighbours'] }],
    ['mls_2', 'חדשות. ... עכשיו צעקות. ... לא, עדיין חדשות.', "The news. ... Now shouting. ... No, still the news.", { tags:['neighbours'] }],
    ['mls_3', 'פסנתר. ... אותם שלושה צלילים. ... אנשים אמיצים, השכנים.', "A piano. ... The same three notes. ... Brave people, the neighbours.", { tags:['neighbours','music'] }],
  ],
  l_listen_tree: [
    ['mlt_1', 'שלוש מאות ציפורים, ואף אחת לא מקשיבה לשנייה. ... כמו הכנסת.', "Three hundred birds and not one listens to another. ... Like parliament.", { tags:['animals','politics'] }],
    ['mlt_2', 'עטלפים. ... או מזגן. ... בעיר הזאת קשה לדעת.', "Bats. ... Or an air conditioner. ... Hard to tell in this city.", { tags:['animals'] }],
    ['lzb_81', 'הרוח, אוטובוס, רוח, אוטובוס. ... מדיטציה מקומית.', "Wind, bus, wind, bus. ... Local meditation."],
  ],
  l_window: [
    ['mwn_1', 'יפה. ... ועכשיו המחיר. ... פחות יפה.', "Nice. ... And now the price. ... Less nice.", { tags:['money'] }],
    ['mwn_2', '״החל מ״. ... שתי המילים הכי יקרות בעברית.', "\"Starting from\". ... The two most expensive words in the language.", { tags:['money'] }],
    ['mwn_3', 'את זה אני קונה כשאהיה בן אדם מסודר.', "That one I'll buy when I'm a person with a tidy life."],
    ['mwn_4', 'מבצע אחרון. ... גם בשנה שעברה זה היה האחרון.', "Final sale. ... It was final last year too.", { tags:['money'] }],
  ],
  l_price: [
    ['mpr_1', 'סליחה, כמה זה עולה? ... לא, רק {שואל|שואלת}. בשביל הסקרנות.', "Excuse me, how much is this? ... No, only asking. Out of curiosity.", { tags:['money'] }],
    ['mpr_2', 'זה שבחלון, כמה? ... ובלי החלון?', "The one in the window, how much? ... And without the window?", { tags:['money'] }],
    ['lzb_82', 'זה המחיר, או מספר הטלפון?', "Is that the price, or the phone number?"],
    ['lzb_83', 'כמה? ... אה, רק שאלתי. ... אני עוד {נושם|נושמת}.', "How much? ... Oh, just asking. ... I'm still breathing."],
  ],
  l_keeper: [
    ['mkp_1', 'בשבילך? ... אותו מחיר. אבל עם חיוך.', "For you? ... The same price. But with a smile.", { tags:['money','service'] }],
    ['mkp_2', 'כמה יש לך? ... אז קצת יותר.', "How much have you got? ... Then a little more than that.", { tags:['money','service'] }],
    ['mkp_3', 'זה לא מחיר, זאת השקעה. ... ככה אמרו לי כשאני קניתי.', "It isn't a price, it's an investment. ... That's what they told me when I bought it.", { tags:['money','service'] }],
    ['mkp_4', 'את האמת? יש אותו דבר ליד, בחצי. ... אבל שם אין מזגן.', "The truth? Next door has the same for half. ... But they have no air conditioning.", { tags:['money','service'] }],
  ],
  // ------------------------------------------------------------------ street furniture and trees
  l_full: [
    ['mfl_1', 'אין מקום. ... גם לשבת כבר תופסים בעיר הזאת מראש.', "No room. ... In this city one has to book even a bench."],
    ['mfl_2', 'תפוס. ... נעמוד. עמידה זה בריא, אומרים אלה שיושבים.', "Taken. ... I'll stand. Standing is healthy, say those who sit."],
    ['lzb_84', 'אין איפה להתיישב. ... טוב, הרגליים בחינם.', "Nowhere to sit. ... Well, legs are free."],
  ],
  l_lie: [
    ['mli_1', 'חמש דקות. ... רק חמש. ... מי מכבה את השמש?', "Five minutes. ... Only five. ... Who turns the sun off?", { hour:'day' }],
    ['mli_2', 'תקרה גבוהה, אוורור טוב, בלי מתווך. ... לוקחים.', "High ceiling, good ventilation, no agent. ... I'll take it.", { tags:['rent'] }],
    ['mli_3', 'כוכבים. ... שניים. ... אחד מהם מטוס.', "Stars. ... Two. ... One of them is a plane.", { hour:'night' }],
  ],
  l_tidy: [
    ['mty_1', 'ככה. ... כאילו לא קרה כלום.', "There. ... As if nothing had happened."],
    ['mty_2', 'מישהו צריך. ... היום זה אני.', "Somebody has to. ... Today it's me."],
    ['mty_3', 'קדימה, לעמוד ישר. ... גם אני {משתדל|משתדלת}.', "Come on, stand straight. ... I'm trying too."],
  ],
  l_clean: [
    ['mcl_1', 'יש תחת זה צבע! ... מי ידע?', "There's paint under this! ... Who knew?"],
    ['mcl_2', 'שלוש דקות עבודה, ואף ציפור לא ראתה. ... עוד לא.', "Three minutes of work, and no bird has seen it. ... Yet."],
  ],
  l_rummage_yes: [
    ['mru_1', 'רגע... ... יש פה משהו!', "Wait... ... There's something in here!"],
    ['mru_2', 'מה שזורקים בעיר הזאת. ... זה עוד טוב!', "The things people throw away in this city. ... This is still good!"],
    ['lzb_85', 'וואלה. ... מישהו זורק ומישהו מוצא. ... כלכלה.', "Well, well. ... One throws it out, one finds it. ... Economics."],
  ],
  l_rummage_none: [
    ['mrn_1', 'קבלות, קליפות וחלומות. ... שום דבר.', "Receipts, peels and dreams. ... Nothing."],
    ['mrn_2', 'מישהו כבר היה פה. ... חתול, לפי הריח.', "Somebody has already been here. ... A cat, by the smell.", { tags:['animals'] }],
    ['mrn_3', 'טוב. עכשיו אני {צריך|צריכה} לשטוף ידיים. לשבוע.', "Well. Now I have to wash my hands. For a week."],
  ],
  l_bin: [
    ['mbn_1', 'שלוש נקודות! ... אף אחד לא ראה. ... שתי נקודות.', "Three points! ... Nobody saw it. ... Two points."],
    ['mbn_2', 'הפח הנכון? ... יש פה ארבעה צבעים ואין שמש.', "The right bin? ... There are four colours and no light."],
    ['lzb_86', 'הופ. ... העיר נקייה יותר באפס נקודה אפס אפס אחד אחוז.', "There. ... The city is zero point zero zero one per cent cleaner."],
  ],
  l_drink: [
    ['mdk_1', 'אהה. ... מים בחינם. ... לא לספר לאף אחד.', "Ahh. ... Free water. ... Don't tell anybody."],
    ['mdk_2', 'קר! ... קר, טוב, וקצת על החולצה.', "Cold! ... Cold, good, and a bit on the shirt."],
    ['lzb_87', 'לחץ של מים כמו במקלחת שלי. ... כלומר, אין.', "Water pressure like in my shower. ... That is, none."],
  ],
  l_scribble: [
    ['msc_1', '״צריך לדבר״. בלי שם. ... שכל הבניין יילחץ.', "\"We need to talk.\" No name. ... Let the whole building panic."],
    ['msc_2', '״כן, אבל למה?״. ... זה מתאים לכל מודעה פה.', "\"Yes, but why?\" ... It fits every notice here."],
    ['lzb_88', '״השכן מקומה שלוש שר יפה״. ... שיהיה לו יום טוב.', "\"The neighbour on the third floor sings beautifully.\" ... Let him have a good day."],
  ],
  l_climb: [
    ['mcb_1', 'מפה רואים... ... עוד מנוף. ובכל זאת.', "From up here one can see... ... another crane. And yet."],
    ['mcb_2', 'שמעתי שיש פה נוף לים. ... שמעתי גם שיש פה חניה.', "I heard there was a sea view here. ... I also heard there was parking."],
    ['lzb_89', 'כל הרחוב קטן יותר מפה. ... חוץ מהמחירים.', "The whole street's smaller from up here. ... Except for the prices."],
  ],
  l_climb_no: [
    ['mcx_1', 'איי. ... בגיל עשר זה עבד.', "Ow. ... At ten this worked."],
    ['mcx_2', 'אף אחד לא ראה. ... למה מוחאים כפיים?', "Nobody saw that. ... Why are they clapping?"],
    ['lzb_90', 'הרגל אמרה כן. ... היד אמרה: על מה חשבת?', "The leg said yes. ... The arm said: what were you thinking?"],
  ],
  l_ouch: [
    ['mou_1', 'איי! הבוהן! ... הבוהן!!', "Ow! My toe! ... My toe!!", { mood:.5 }],
    ['mou_2', 'זה מתכת. ... זה בהחלט מתכת.', "That's metal. ... That is definitely metal.", { mood:.4 }],
    ['mou_3', 'הוא התחיל.', "It started it.", { mood:.4 }],
  ],
  l_hugit: [
    ['mhg_1', 'אתה היחיד שלא זז מפה כבר שמונים שנה. ... תודה.', "You're the only one who hasn't moved in eighty years. ... Thank you.", { to:'any' }],
    ['mhg_2', 'במקומות אחרים משלמים על זה סדנה.', "Elsewhere one pays for a workshop to do this."],
    ['mhg_3', 'קשה, קר, ולא שואל שאלות. ... בדיוק מה שצריך היום.', "Hard, cold and asks no questions. ... Just what I need today."],
  ],
  l_smell: [
    ['msm_1', 'מממ. ... קצת פרח, קצת אוטובוס.', "Mmm. ... A bit of flower, a bit of bus."],
    ['msm_2', 'ככה מריח דצמבר בתל אביב. ... כמו אפריל במקום אחר.', "This is what December smells like in Tel Aviv. ... Like April elsewhere."],
    ['msm_3', 'אפצ׳י! ... יפה, אבל אפצ׳י.', "Achoo! ... Lovely, but achoo."],
  ],
  l_pick: [
    ['mpi_1', 'רק אחד. ... העירייה לא סופרת. ... אולי סופרת.', "Only one. ... The city doesn't count them. ... Maybe it does."],
    ['mpi_2', 'למישהו. ... עוד לא {יודע|יודעת} למי.', "For somebody. ... I don't know who yet."],
    ['lzb_91', 'ריח של ילדות. ... ושל קצת אגזוז.', "Smells of childhood. ... And a little exhaust."],
  ],
  l_pullups: [
    ['mpu_1', 'אחת... ... אחת וחצי... ... מספיק להיום.', "One... ... One and a half... ... That'll do for today.", { tags:['sport'] }],
    ['mpu_2', 'פעם עשיתי עשרים. ... פעם גם הייתה פה חניה.', "I used to do twenty. ... There used to be parking here too.", { tags:['sport'] }],
    ['lzb_92', 'שתיים! ... שתיים וקצת! ... מי סופר?', "Two! ... Two and a bit! ... Who's counting?"],
  ],
  l_warm: [
    ['mwm_1', 'שמונה־עשרה מעלות. ... קפאתי.', "Eighteen degrees. ... I'm frozen.", { tags:['weather'] }],
    ['mwm_2', 'אהה. ... החורף הזה יעבור. ... ביום שלישי, אמרו.', "Ahh. ... This winter will pass. ... On Tuesday, they said.", { tags:['weather'] }],
    ['lzb_93', 'חמים. ... אפשר לחשוב שאנחנו בשלג. ... שמונה־עשרה מעלות בחוץ.', "Nice and warm. ... You'd think we were in the snow. ... It's eighteen degrees out."],
  ],
  l_waitbus: [
    ['mbs_1', 'שתי דקות. ... השלט אומר שתי דקות. ... הוא אומר את זה כבר רבע שעה.', "Two minutes. ... The sign says two minutes. ... It has been saying so for a quarter of an hour."],
    ['mbs_2', 'אם אני {מדליק|מדליקה} סיגריה, הוא בא. ... ואני אפילו לא {מעשן|מעשנת}.', "If I lit a cigarette it would come. ... And I don't even smoke."],
    ['lzb_94', 'עבר אחד. ... מלא. ... עבר עוד אחד. ... ״לא בשירות״.', "One went by. ... Full. ... Another one. ... \"Not in service.\""],
  ],
  l_press: [
    ['mps_1', 'לחצתי. ... לחצתי שוב. זה בטח עוזר.', "Pressed. ... Pressed again. That surely helps.", { tags:['traffic'] }],
    ['mps_2', 'הכפתור הזה מחובר למשהו? ... פעם? ... בכלל?', "Is this button connected to anything? ... Ever? ... At all?", { tags:['traffic'] }],
    ['lzb_95', 'אני {לוחץ|לוחצת}, וכולם לוחצים אחריי. ... אף פעם לא סומכים.', "I press it, and everybody presses it after me. ... Nobody ever trusts anybody."],
  ],
  l_cash: [
    ['mcs_1', 'קוד סודי. ... יום ההולדת של אמא. ... לא אמרתי כלום.', "Secret code. ... My mother's birthday. ... I said nothing.", { tags:['money'] }],
    ['mcs_2', 'עמלה של שבעה שקלים, כדי לראות כמה אין לי.', "A fee of seven shekels to see how much I haven't got.", { tags:['money'] }],
    ['lzb_96', '״האם תרצו קבלה?״ ... לא. לא תודה. ... עדיף לא לדעת.', "\"Would you like a receipt?\" ... No. No, thank you. ... Better not to know."],
  ],
  l_greetit: [
    ['mgr_1', 'שלום. ... אני {מדבר|מדברת} עם חפצים. זה שלב.', "Hello. ... I'm talking to objects. It's a phase."],
    ['mgr_2', 'גם אצלך יום ארוך, אה?', "You've had a long day too, eh?"],
    ['mgr_3', 'תודה שהקשבת. ... באמת. ... רוב האנשים קוטעים.', "Thank you for listening. ... Really. ... Most people interrupt.", { to:'any' }],
  ],
  // ------------------------------------------------------------------ things on the ground, and all alone
  l_found: [
    ['mfo_1', 'מישהו איבד את זה. ... מישהו עכשיו הופך את הבית.', "Somebody lost this. ... Somebody is turning their flat upside down right now."],
    ['mfo_2', 'של מי זה? ... שאלה טובה. ... שאלה לא נוחה.', "Whose is this? ... A good question. ... An awkward question."],
    ['lzb_97', 'מישהו חוזר עכשיו על כל הצעדים שלו מהבוקר. ... וזה פה.', "Somebody is retracing every step since this morning. ... And it's right here."],
  ],
  l_found_near: [
    ['mfn_1', 'רגע! נפל למישהו משהו! ... של מי זה?', "Wait! Somebody dropped something! ... Whose is it?"],
    ['mfn_2', 'סליחה! ... זה שלך?', "Excuse me! ... Is this yours?"],
    ['lzb_98', 'היי! ... מישהו פה חסר לו משהו? ... חוץ משינה?', "Hey! ... Is anybody here missing something? ... Apart from sleep?"],
  ],
  l_sing: [
    ['msi_1', 'לה לה לה... ... ומפה אני לא {זוכר|זוכרת}. ... לה לה!', "La la la... ... and I don't remember the rest. ... La la!", { mood:.2 }],
    ['msi_2', 'הרחוב שלי, הרחוב שלי, מי חנה שוב ברחוב שלי...', "My little street, my little street, who has parked again in my little street...", { mood:.2 }],
    ['msi_3', 'אני {שר|שרה}, השכנים שרים. ... הם צועקים. גם זה קצב.', "I sing, the neighbours sing. ... They're shouting. That's a rhythm too.", { mood:.2 }],
  ],
  l_pointup: [
    ['mpo_1', 'תראו! ... שם! ... לא, גבוה יותר!', "Look! ... There! ... No, higher!", { to:'any' }],
    ['mpo_2', 'וואו. ... רואים את זה? ... אתם רואים את זה?!', "Wow. ... Do you see that? ... Do you see that?!", { to:'any' }],
    ['lzb_99', 'הנה! ... שם, ליד המנוף! ... לא, המנוף השני!', "There! ... Up there, next to the crane! ... No, the other crane!"],
  ],
  l_pointed: [
    ['mpd_1', 'אין שם כלום. ... והם עדיין מסתכלים. ... יפה.', "There's nothing up there. ... And they're still looking. ... Beautiful."],
    ['mpd_2', 'ככה מתחילות דתות.', "That's how religions begin."],
    ['lzb_100', 'גם אני לא רואה כלום. ... אבל עכשיו אני {חייב|חייבת} לדעת.', "I can't see anything either. ... But now I have to know."],
  ],
  l_stretch: [
    ['msr_1', 'אאאה. ... משהו פה עשה קנאק. ... משהו שצריך.', "Aaah. ... Something went crack. ... Something I need.", { tags:['health'] }],
    ['msr_2', 'ידיים למעלה, בטן פנימה, חשבונות בחוץ.', "Arms up, belly in, bills out.", { tags:['health'] }],
    ['lzb_101', 'שלושים שנות מחשב, חמש שניות מתיחה. ... מאוזן.', "Thirty years at a computer, five seconds of stretching. ... Balanced."],
  ],
  l_selfie1: [
    ['mse_1', 'חיוך. ... לא, זה חיוך של דרכון. ... עוד פעם.', "Smile. ... No, that's a passport smile. ... Again."],
    ['mse_2', 'רק השמיים בפריים. ... ושני מנופים. ... ואני, קטנטן.', "Just the sky in the picture. ... And two cranes. ... And me, tiny.", { to:'any' }],
    ['lzb_102', 'זווית מלמעלה. ... לא, גבוה מדי, רואים את המחשבות.', "From above. ... No, too high, one can see my thoughts."],
  ],
  // ------------------------------------------------------------------ answers to a shout
  l_name_one: [
    ['mna_1', 'כן? ... מי קרא לי?', "Yes? ... Who called me?"],
    ['mna_2', 'מה? זה אני! ... אנחנו מכירים?', "What? That's me! ... Do we know each other?"],
    ['lzb_103', 'מי?! ... אני? ... מה עשיתי?', "Who?! ... Me? ... What did I do?"],
  ],
  l_name_two: [
    ['mnc_1', 'גם אני! ... לאיזה מאיתנו התכוונת?', "Me too! ... Which of us did you mean?"],
    ['mnc_2', 'לא קוראים לי ככה, אבל הסתובבתי. ... מה זה אומר?', "That's not my name, but I turned round. ... What does that mean?"],
    ['lzb_104', 'פעם שלישית היום. ... שם נפוץ, חיים קשים.', "Third time today. ... Common name, hard life."],
  ],
  l_free: [
    ['mfr_1', 'מה חינם? איפה חינם? ... אני לא {צריך|צריכה}, אבל איפה?', "What's free? Where's free? ... I don't need any, but where?", { tags:['money'] }],
    ['mfr_2', 'יש תור? ... אני אחרי מי?', "Is there a queue? ... Who am I behind?"],
    ['mfr_3', 'כמה מקבלים לאחד? ... ואם יש לי שכן?', "How many per person? ... And if I have a neighbour?"],
  ],
  l_police_where: [
    ['mpw_1', 'איפה?! ... מה קרה?!', "Where?! ... What happened?!", { mood:.5 }],
    ['mpw_2', 'משטרה? ... אני כבר מזיז את האוטו!', "Police? ... I'm moving the car already!", { mood:.5, sex:'m', tags:['parking'] }],
    ['lzb_105', 'רגע, אני רק {עומד|עומדת} פה! ... חוקי לגמרי!', "Wait, I'm only standing here! ... Perfectly legal!"],
  ],
  l_ask_all: [
    ['mak_1', '<תשאל|תשאלי>! ... כולנו פה.', "Go ahead! ... We're all here."],
    ['mak_2', 'אם זה איפה יש חניה, אז לא.', "If it's where to park, then no.", { tags:['parking'] }],
    ['mak_3', 'התשובה היא חומוס. ... מה הייתה השאלה?', "The answer is hummus. ... What was the question?", { tags:['food'] }],
  ],
  l_quiet_yes: [
    ['mqy_1', '... שלוש שניות. ... שיא של הרחוב הזה.', "... Three seconds. ... A record for this street."],
    ['mqy_2', 'מי צועק ״שקט״?!', "Who is shouting \"quiet\"?!", { mood:.5 }],
    ['lzb_106', 'ששש! ... מישהו ביקש שקט! ... יפה, אה?', "Shhh! ... Somebody asked for quiet! ... Lovely, isn't it?", { mood:.4 }],
  ],
  l_goal: [
    ['mgo_1', 'גול?! מי שיחק?! ... מי?!', "Goal?! Who's playing?! ... Who?!", { mood:.4, tags:['sport'] }],
    ['mgo_2', 'יש! יש! ... רגע, נגד מי?', "Yes! Yes! ... Wait, against whom?", { mood:.3, tags:['sport'] }],
    ['lzb_107', 'גול?! ... ידעתי שלא הייתי {צריך|צריכה} לצאת מהבית!', "A goal?! ... I knew I shouldn't have left the house!", { mood:.7 }],
  ],
  l_love_city: [
    ['mlo_1', 'גם היא אוהבת אותך! ... ביום ראשון עד רביעי.', "It loves you too! ... Sunday to Wednesday.", { tags:['city'], to:'any' }],
    ['mlo_2', '<תגיד|תגידי> לה את זה גם בקיץ.', "Tell it that in summer as well.", { tags:['city','weather'] }],
    ['mlo_3', 'כולנו! ... ולכן שכר הדירה.', "So do we all! ... Hence the rent.", { tags:['city','rent'] }],
  ],
  // ------------------------------------------------------------------ a closer look: thoughts of whoever looks
  l_look: [
    ['mlk_1', 'מקרוב זה נראה אותו דבר. ... רק קרוב יותר.', "From close up it looks the same. ... Only closer."],
    ['mlk_2', 'כל יום עוברים ליד זה ולא רואים.', "One walks past this every day and never sees it."],
    ['mlk_3', 'יש פה מדבקה על מדבקה על מדבקה. ... זה כבר ארכאולוגיה.', "A sticker on a sticker on a sticker. ... That's archaeology by now."],
    ['lzb_1', 'מישהו השקיע בזה פעם. ... מישהו אחר עבר לידו עם קורקינט.', "Somebody once put work into this. ... Somebody else rode past it on a scooter."],
    ['lzb_2', 'אם זה היה בחו״ל, היו מצלמים את זה.', "If this were abroad, people would take pictures of it."],
  ],
  l_look_person: [
    ['mlp_1', 'שקית של סופר, אוזניות, ומבט של מי שהשאיר משהו על הגז.', "A supermarket bag, earphones, and the look of somebody who left the gas on."],
    ['mlp_2', 'קצב הליכה של מי שמחפש חניה גם ברגל.', "Walks like somebody who is looking for a parking space even on foot."],
    ['mlp_3', 'פרצוף מוכר. ... כל הפרצופים פה מוכרים.', "A familiar face. ... All faces here are familiar."],
    ['mlp_4', 'משקפי שמש על הראש. ... עדיין. ... בכל מזג אוויר.', "Sunglasses on the head. ... Still. ... In any weather."],
    ['mlp_5', 'בטח יש פה סיפור. ... תמיד יש סיפור.', "There's surely a story here. ... There always is."],
    ['lzb_3', 'תיק גב, תיק צד, תיק ביד. ... מישהו פה עובר דירה בתשלומים.', "Backpack, shoulder bag, hand bag. ... Somebody is moving house in instalments."],
    ['lzb_4', 'הולכים לאט ומדברים מהר. ... מקומיים.', "Walks slowly, talks fast. ... A local."],
    ['lzb_5', 'בגדים של יום ראשון. ... עיניים של יום חמישי.', "Dressed for a Sunday. ... Eyes of a Thursday."],
    ['lzb_6', 'נעלי ריצה. ... נקיות לגמרי.', "Running shoes. ... Perfectly clean."],
    ['lzb_7', 'מכירים את ההליכה הזאת. ... זאת הליכה של ״שכחתי למה יצאתי״.', "I know that walk. ... It's the walk of \"I forgot why I went out\"."],
  ],
  l_look_happy: [
    ['mlh_1', 'מישהו פה במצב רוח טוב. ... חשוד.', "Somebody's in a good mood. ... Suspicious."],
    ['mlh_2', 'חיוך אמיתי. כזה שלא יודע שמסתכלים עליו.', "A real smile. The kind that doesn't know it's being watched."],
    ['lzb_8', 'שורקים. ... באמצע השבוע.', "Whistling. ... In the middle of the week."],
  ],
  l_look_sad: [
    ['mls_a', 'עיניים של אחרי טלפון לא טוב.', "The eyes of somebody after a bad phone call."],
    ['mls_b', 'יום קשה, רואים. ... אולי מילה טובה תעזור.', "A hard day, one can see it. ... Maybe a kind word would help."],
    ['lzb_9', 'נושמים עמוק ומסתכלים לשמיים. ... אין שם תשובה, אבל יש עורבים.', "A deep breath and a look at the sky. ... No answers up there, but there are crows."],
  ],
  l_look_angry: [
    ['mla_1', 'הלסת נעולה, הטלפון ביד כמו פטיש. ... לא עכשיו.', "Jaw locked, phone held like a hammer. ... Not now."],
    ['mla_2', 'עוד מילה אחת והרחוב הזה רועד.', "One more word and this street will shake."],
    ['lzb_10', 'מדברים לבד, עם שתי הידיים. ... הצד השני מפסיד בוויכוח.', "Talking to nobody, with both hands. ... The other side is losing the argument."],
  ],
  l_look_afraid: [
    ['mlf_a', 'מבט לצדדים, כל שנייה. ... משהו קרה פה.', "Looks around every second. ... Something happened here."],
    ['mlf_b', 'ידיים קרובות לגוף. ... עדיף לדבר בשקט.', "Arms held close. ... Better to speak quietly."],
    ['lzb_11', 'קופצים מכל צפירה. ... ופה יש הרבה צפירות.', "Jumps at every horn. ... And there are a lot of horns here."],
  ],
  l_look_phone: [
    ['mlq_1', 'הראש בטלפון, עד הצוואר. ... העמוד הזה כבר מחכה.', "Neck-deep in the phone. ... That lamp post is waiting."],
    ['mlq_2', 'גלילה, גלילה, גלילה. ... אפילו לא קריאה. גלילה.', "Scrolling, scrolling, scrolling. ... Not even reading. Scrolling."],
    ['lzb_12', 'מקליטים הודעה, מוחקים, מקליטים שוב. ... בסוף יכתבו ״אוקיי״.', "Recording a message, deleting it, recording again. ... In the end it'll be \"okay\"."],
  ],
  l_look_animal: [
    ['mlz_1', 'מסתכל עליי. אני {מסתכל|מסתכלת} עליו. ... הוא מנצח.', "It looks at me. I look at it. ... It's winning.", { tags:['animals'] }],
    ['mlz_2', 'יש לו כתובת, שלוש משפחות ואף חשבון ארנונה.', "It has an address, three families and no council tax.", { tags:['animals'] }],
    ['lzb_13', 'הולך פה כאילו הוא משלם שכר דירה.', "Walks around here as if it paid the rent."],
    ['lzb_14', 'הזנב אומר הכול. ... אני רק לא {מבין|מבינה} את השפה.', "The tail says it all. ... I just don't speak the language."],
  ],
  l_look_vehicle: [
    ['mlv_1', 'שלוש שריטות, כל אחת מצד אחר. ... אוטו תל אביבי.', "Three scratches, each from another side. ... A Tel Aviv car.", { tags:['traffic'] }],
    ['mlv_2', 'חונה חצי על המדרכה. ... חצי מצפון.', "Parked half on the pavement. ... Half a conscience.", { tags:['parking'] }],
    ['mlv_3', 'תו חניה של אזור אחר, ופתק: ״חזרתי תכף״.', "A permit for another zone, and a note: \"Back in a moment\".", { tags:['parking'] }],
    ['lzb_15', 'האבק על השמשה כבר נחשב גינה.', "The dust on the windscreen already counts as a garden."],
    ['lzb_16', 'מראה מחוברת בסלוטייפ. ... הנדסה מקומית.', "A mirror held on with sticky tape. ... Local engineering."],
    ['lzb_17', 'מי שיצא מהחניה הזאת פשוט ויתר על הכול.', "Whoever leaves this parking space has simply given up on everything."],
    ['lzb_18', 'הרמקול שלו גדול מהמנוע.', "Its speaker is bigger than its engine."],
  ],
  l_look_bikes: [
    ['mlb_1', 'שלושה מנעולים. ... על אופניים בלי גלגל.', "Three locks. ... On a bicycle without a wheel."],
    ['mlb_2', 'חונים איך שנופלים. ... נופלים איך שחונים.', "They park the way they fall. ... They fall the way they park."],
    ['lzb_19', 'הפעמון עוד עובד. ... המושב כבר לא פה.', "The bell still works. ... The saddle is long gone."],
    ['lzb_20', 'שרשרת בעובי של יד. ... ומנעול של צעצוע.', "A chain as thick as an arm. ... And a toy padlock."],
  ],
  l_look_tree: [
    ['mlt_a', 'הוא פה מלפני כולם. ... והוא לא מתלונן.', "It was here before all of us. ... And it doesn't complain.", { tags:['city'] }],
    ['mlt_b', 'השורשים הרימו את המדרכה. ... מישהו פה מנצח את העירייה.', "The roots have lifted the pavement. ... Somebody is beating the city council.", { tags:['city'] }],
    ['mlt_c', 'מישהו חרט פה לב. ... רק אות אחת. ... עצוב.', "Somebody carved a heart here. ... Only one letter. ... Sad.", { tags:['love'] }],
    ['lzb_21', 'מתחתיו קריר בחמש מעלות. ... המזגן היחיד בעיר בלי חשבון.', "Five degrees cooler underneath. ... The only air conditioner in town without a bill."],
    ['lzb_22', 'העלים על המדרכה, הפירות על המכוניות. ... חלוקת עבודה.', "Leaves on the pavement, fruit on the cars. ... Division of labour."],
    ['lzb_23', 'יש לו מספר. ... גם לעצים פה יש תור.', "It has a number. ... Even the trees here are in a queue."],
  ],
  l_look_palm: [
    ['mlm_1', 'גבוה, רזה, בלי צל. ... כמו הדוגמנים בפרסומות.', "Tall, thin, no shade. ... Like the models in adverts."],
    ['mlm_2', 'תוכים. ירוקים. ... גם הם היגרו לפה ומרעישים.', "Parakeets. Green ones. ... They moved here too, and they're loud.", { tags:['animals'] }],
    ['lzb_24', 'מישהו טיפס פעם עד למעלה. ... ואז ביקש הוראות.', "Somebody climbed to the top once. ... And then asked for directions."],
  ],
  l_look_flower: [
    ['mlw_1', 'ורוד כזה בדצמבר. ... מישהו פה לא קרא את התחזית.', "Such a pink in December. ... Somebody hasn't read the forecast."],
    ['mlw_2', 'דבורה אחת. ... עובדת גם בשבת.', "One bee. ... Works on Saturdays too.", { tags:['animals'] }],
    ['lzb_25', 'צומח מסדק בבטון. ... תקציב: אפס.', "Growing out of a crack in the concrete. ... Budget: zero."],
    ['lzb_26', '״נא לא לקטוף״. ... עכשיו דווקא בא לי.', "\"Please do not pick.\" ... Now I actually want to."],
  ],
  l_look_bin: [
    ['mlc_1', 'מלא. ... אבל מישהו השאיר למעלה בורקס שלם, לכבוד החתולים.', "Full. ... But somebody left a whole boureka on top, in honour of the cats.", { tags:['animals','food'] }],
    ['mlc_2', 'ליד הפח יש יותר מאשר בפח.', "There's more beside the bin than in it."],
    ['lzb_27', 'שלוש כוסות קפה, אחת עוד חמה. ... מישהו ממש מיהר.', "Three coffee cups, one still warm. ... Somebody was in a real hurry."],
    ['lzb_28', 'קרטון של טלוויזיה ענקית. ... עכשיו כל הרחוב יודע איפה רואים את הגמר.', "The box of an enormous television. ... Now the whole street knows where to watch the final."],
  ],
  l_look_seat: [
    ['mld_1', '״צבע טרי״. ... הצבע מאלפיים ועשרים. השלט נשאר.', "\"Wet paint\". ... The paint is from 2020. The sign stayed."],
    ['mld_2', 'פה כבר ישבו כל הזוגות של השכונה. ... בתורות.', "Every couple of the neighbourhood has sat here. ... In turns.", { tags:['love'] }],
    ['lzb_29', 'לב חרוט, שני שמות ותאריך. ... שם אחד נמחק.', "A carved heart, two names and a date. ... One name has been scratched out."],
    ['lzb_30', 'הצד עם הצל תמיד תפוס. ... גם כשאין אף אחד.', "The shady side is always taken. ... Even when nobody's there."],
  ],
  l_look_pole: [
    ['mle_1', 'מודעות, מסקינג טייפ, ועוד מודעות. ... מתחת אולי יש עמוד.', "Notices, tape, more notices. ... There may be a pole underneath."],
    ['mle_2', 'הנורה מהבהבת. ... גם היא עייפה.', "The light is flickering. ... It's tired too."],
    ['lzb_31', '״נמצאו מפתחות״. ... מתחת: ״אבדו מפתחות״. ... מישהו פה צריך להכיר מישהו.', "\"Keys found.\" ... Below it: \"Keys lost.\" ... Somebody here needs to meet somebody."],
    ['lzb_32', '״שיעורי גיטרה״. ... כל הפתקיות עם הטלפון עוד במקום.', "\"Guitar lessons.\" ... All the little strips with the phone number are still there."],
    ['lzb_33', 'מודעה לדירת חדר. ... מישהו מחק את המחיר. ... מרוב בושה.', "An ad for a studio flat. ... Somebody crossed out the price. ... Out of shame."],
  ],
  l_look_metal: [
    ['mlg_1', 'חם בשמש, קר בלילה, ותמיד בדרך.', "Hot in the sun, cold at night, and always in the way."],
    ['mlg_2', 'מישהו צייר עליו עיניים. ... עכשיו קשה לעבור בלי להגיד שלום.', "Somebody has painted eyes on it. ... Now it's hard to walk past without a hello."],
    ['lzb_34', 'חלוד מלמטה, חדש מלמעלה. ... כמו רוב הבניינים פה.', "Rusty below, new on top. ... Like most of the buildings here."],
  ],
  l_look_electric: [
    ['mln_1', 'מזמזם. ... לא במנגינה, אבל מזמזם.', "It hums. ... No tune, but it hums."],
    ['mln_2', '״סכנה, מתח גבוה״. ... כמו בכל ארוחת שישי.', "\"Danger, high voltage.\" ... Like every Friday dinner.", { tags:['family'] }],
    ['lzb_35', 'מישהו כתב עליו ״אני אוהב את דנה״. ... ומתחת, בעט אחר: ״איזו דנה?״', "Somebody wrote \"I love Dana\" on it. ... And underneath, in another pen: \"Which Dana?\""],
  ],
  l_look_bus_stop: [
    ['mlo_a', 'קו חמש, קו חמש, קו חמש. ... והוא לא אחד מהם.', "Line five, line five, line five. ... And none of them is mine."],
    ['mlo_b', 'הספסל קטן, הפרסומת ענקית. ... מישהו עשה חשבון.', "The bench is tiny, the advert is huge. ... Somebody did the sums."],
    ['lzb_36', '״מגיע בעוד שתי דקות״. ... כתוב את זה כבר עשר דקות.', "\"Arriving in two minutes.\" ... It has said so for ten."],
    ['lzb_37', 'כולם מסתכלים שמאלה. ... עכשיו גם אני.', "Everybody's looking left. ... Now I am too."],
  ],
  l_look_table: [
    ['mlt_d', 'שולחן לשניים, רגל אחת קצרה. ... מפית מקופלת הצילה פה זוגיות.', "A table for two, one leg too short. ... A folded napkin has saved a relationship here.", { tags:['food'] }],
    ['mlt_e', 'פירורים, קבלה, ושתי כפיות. ... היה פה דייט.', "Crumbs, a bill and two spoons. ... Somebody had a date here.", { tags:['love','food'] }],
    ['lzb_38', 'פתק על השולחן: ״שמור״. ... למי? ... אף אחד לא יודע.', "A note on the table: \"Reserved\". ... For whom? ... Nobody knows."],
  ],
  l_look_art: [
    ['mlr_1', 'אמנות. ... או שהקבלן הלך הביתה.', "Art. ... Or the builder went home.", { tags:['art'] }],
    ['mlr_2', 'מהצד הזה זו ציפור. מהצד ההוא זו ועדה.', "From this side it's a bird. From that side it's a committee.", { tags:['art'] }],
    ['lzb_39', 'תייר מצלם, מקומי קושר לזה אופניים.', "A tourist takes a picture, a local ties a bike to it."],
  ],
  l_look_wall: [
    ['mlu_1', 'שלוש שכבות של צבע ומתחתן חמישים שנה של ים.', "Three coats of paint and underneath fifty years of sea air.", { tags:['city'] }],
    ['mlu_2', 'סדק קטן. ... הסדק הזה שווה פינוי־בינוי.', "A small crack. ... That crack is worth a redevelopment.", { tags:['home'] }],
    ['lzb_40', 'מזגן, מזגן, מזגן, חלון, מזגן. ... אדריכלות.', "Air conditioner, air conditioner, air conditioner, window, air conditioner. ... Architecture."],
    ['lzb_41', 'פעם זה היה לבן. ... פעם הכול פה היה לבן.', "This used to be white. ... Everything here used to be white."],
  ],
  l_look_door: [
    ['mlj_1', 'הלובי: עציץ אחד, מראה אחת, שתי עגלות וריב על שתיהן.', "The lobby: one plant, one mirror, two prams and a quarrel about both.", { tags:['neighbours'] }],
    ['mlj_2', '״נא לסגור את הדלת״. ארבע פעמים. בארבעה כתבי יד.', "\"Please close the door.\" Four times. In four handwritings.", { tags:['neighbours'] }],
    ['lzb_42', 'עשרים ושלושה פעמונים, שנים עשר שמות. ... השאר בשכירות משנה.', "Twenty-three bells, twelve names. ... The rest are subletting."],
    ['lzb_43', 'חבילה בכניסה, כבר שבוע. ... אף אחד לא לקח. ... אולי יש תקווה.', "A parcel by the door, a week now. ... Nobody has taken it. ... Perhaps there's hope."],
  ],
  l_look_shop: [
    ['mlx_a', 'שני עובדים, אפס לקוחות, מוזיקה מצוינת.', "Two staff, no customers, excellent music."],
    ['mlx_b', '״מחפשים עובדים״. ... גם אני {מחפש|מחפשת}, אבל לא עבודה.', "\"Staff wanted.\" ... I'm looking for something too, but not for work.", { tags:['work'] }],
    ['lzb_44', '״חיסול מלאי״. ... כבר שמונה שנים.', "\"Closing-down sale.\" ... For eight years now."],
    ['lzb_45', 'בפעם הקודמת היה פה משהו אחר. ... גם בפעם הבאה יהיה.', "Last time there was something else here. ... Next time there will be, too."],
  ],
  l_look_thing: [
    ['mly_a', 'זה היה של מישהו.', "This belonged to somebody."],
    ['mly_b', 'קטן. ... אבל מישהו יחפש את זה כל היום.', "Small. ... But somebody will be looking for it all day."],
    ['lzb_46', 'נפל, או הונח? ... הכול שאלה של זווית.', "Dropped, or put down? ... It all depends on the angle."],
  ],
  l_lean: [
    ['mlea_1', 'רגע. ... רק רגע. ... העיר יכולה לחכות.', "One moment. ... Just one moment. ... The city can wait."],
    ['mlea_2', 'להישען זה גם ספורט. ... פה בטח יש לזה סטודיו.', "Leaning is a sport too. ... There's surely a studio for it here.", { tags:['sport'] }],
    ['lzb_47', 'מי פה {מחזיק|מחזיקה} את מי?', "Who's holding up whom here?"],
    ['lzb_48', 'דקה של כלום. ... פה זה מותרות.', "A minute of nothing. ... Around here that's a luxury."],
  ],
  l_photo_thing: [
    ['mpho_1', 'יפה. ... בלי האופנוע. ... ובלי הפח. ... יפה.', "Nice. ... Without the motorbike. ... And without the bin. ... Nice."],
    ['mpho_2', 'אף אחד לא יבין למה צילמתי את זה. ... גם אני לא.', "Nobody will understand why I took this. ... Neither do I."],
    ['lzb_49', 'שלושת אלפים תמונות בטלפון. ... מתוכן שתיים טובות. ... עכשיו שלוש.', "Three thousand photos on the phone. ... Two of them good. ... Now three."],
    ['lzb_50', 'יצא מטושטש. ... נגיד שזה בכוונה.', "It came out blurred. ... Let's say that was on purpose."],
  ],
  // ------------------------------------------------------------------ whoever holds the leash
  l_owner_pet: [
    ['mown_1', 'אפשר, אפשר, הוא חי בשביל זה.', "Go on, go on, that's what it lives for.", { tags:['animals'] }],
    ['mown_2', 'זהו, עכשיו לא נזוז מפה עד הערב.', "That's it, now we won't move from here till evening.", { tags:['animals'] }],
    ['mown_3', 'אליי הוא לא מתרגש ככה. ... ואני משלם על האוכל.', "Never this excited about me. ... And I pay for the food.", { sex:'m', tags:['animals'] }],
    ['mown_4', 'שימו לב, הוא מלקק. ... בעיקר קרם הגנה.', "Careful, licking is a hobby here. ... Mostly sunscreen.", { tags:['animals'] }],
    ['mown_5', 'שלושה אנשים ביום עוצרים בגללו. בגללי, אפס.', "Three people a day stop for the dog. For me, zero.", { tags:['animals','love'] }],
  ],
  l_owner_feed: [
    ['mown_6', 'רק שלא יתרגל! ... אוף, הוא כבר התרגל.', "As long as it doesn't become a habit! ... Too late, it has.", { tags:['animals','food'] }],
    ['mown_7', 'בבית יש אוכל רפואי במאה שמונים שקל, והעיניים האלה על מאפה.', "At home there's medical food for a hundred and eighty shekels, and these eyes are for a pastry.", { tags:['animals','money'] }],
    ['lzb_108', 'הוא אכל לפני שעה. ... הוא שכח. ... גם אני הייתי {שוכח|שוכחת}.', "He ate an hour ago. ... He's forgotten. ... I'd forget, too."],
  ],
  l_owner_talk: [
    ['mown_8', 'הוא מבין הכול. ... חוץ מ״בוא״, ״שב״ ו״לא״.', "It understands everything. ... Except \"come\", \"sit\" and \"no\".", { tags:['animals'] }],
    ['mown_9', 'גם אני {מדבר|מדברת} איתו. ... הוא היחיד בבניין שמקשיב.', "I talk to the dog too. ... The only one in the building who listens.", { tags:['animals','neighbours'] }],
    ['lzb_109', 'הוא מקשיב לך! ... לי הוא אף פעם לא עושה את הפרצוף הזה.', "He's listening to you! ... He never makes that face for me."],
  ],
  l_owner_shoo: [
    ['mown_10', 'היי! מה הוא עשה לך? ... הוא רק עומד!', "Hey! What did it do to you? ... It's just standing there!", { mood:.7, tags:['animals'] }],
    ['mown_11', 'בוא, חמוד. ... יש אנשים שלא יצאו היום לטיול.', "Come, sweetie. ... Some people haven't had their walk today.", { mood:.5, tags:['animals'] }],
    ['mown_12', '״קישטה״ תגיד לתור בקופת חולים, לא לכלב שלי.', "Say \"shoo\" to the queue at the clinic, not to my dog.", { mood:.6, to:'m', tags:['animals'] }],
  ],
  l_sold: [
    ['msold_1', 'תתחדשו! ... גם על דברים קטנים אומרים תתחדשו.', "Enjoy it! ... One says that for small things too.", { tags:['service'] }],
    ['msold_2', 'שקית? ... עשר אגורות. ... נו, סתם, <קח|קחי>.', "A bag? ... Ten agorot. ... Just kidding, take it.", { tags:['service','money'] }],
    ['msold_3', 'יש כרטיס מועדון? ... לא? ... חבל. ... גם לנו אין.', "Got a member's card? ... No? ... Pity. ... Neither have we.", { tags:['service'] }],
    ['msold_4', 'אחרון! ... אמרתי את זה גם לקודם, אבל עכשיו זה נכון.', "The last one! ... I said that to the one before too, but now it's true.", { tags:['service'] }],
    ['lzb_51', 'בבקשה! ... אם משהו לא טוב, אני פה. ... גם אם טוב.', "Here you go! ... If anything's wrong, I'm here. ... Also if it's right."],
    ['lzb_52', 'זה המחיר לחברים. ... כולם חברים.', "That's the price for friends. ... Everybody's a friend."],
    ['lzb_53', 'תודה, נשמה! ... <תספר|תספרי> לחברים. ... לא לכולם, המקום קטן.', "Thanks, dear! ... Tell your friends. ... Not all of them, the place is small."],
  ],
  l_shop_thief: [
    ['mthf_1', 'היי! ... היי היי היי! זה לא טעימות!', "Hey! ... Hey hey hey! Those aren't free samples!", { mood:.8, shout:1, tags:['money'] }],
    ['mthf_2', 'המצלמה רואה! ... היא לא מחוברת, אבל אני רואה!', "The camera can see it! ... It isn't connected, but I can!", { mood:.8, shout:1 }],
    ['mthf_3', '<תחזיר|תחזירי>! ... אני {זוכר|זוכרת} פרצופים! שמות לא, פרצופים כן!', "Bring that back! ... I remember faces! Not names, but faces!", { mood:.85, shout:1 }],
    ['lzb_54', 'מה, ככה? ... בלי שלום, בלי קבלה?', "What, just like that? ... No hello, no receipt?", { mood:.7 }],
    ['lzb_55', 'יש פה אנשים שעובדים! ... אני, למשל!', "Some people work here! ... Me, for instance!", { mood:.7 }],
  ],
};
