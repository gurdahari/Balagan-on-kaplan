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
  ],
  l_talkto: [
    ['mtk_1', 'מה אומרים? ... גם אני {חושב|חושבת} ככה.', "What do you say? ... I think so too.", { tags:['animals'] }],
    ['mtk_2', 'תגיד, גם אצלכם העלו את שכר הדירה?', "Tell me, did they raise your rent as well?", { tags:['animals','rent'], to:'any' }],
    ['mtk_3', 'שתיקה זה גם תשובה. ... תשובה טובה, אפילו.', "Silence is an answer too. ... A good one, even.", { tags:['animals'] }],
  ],
  l_shoo: [
    ['msh_1', 'קישטה! ... בבקשה. ... קישטה, בבקשה.', "Shoo! ... Please. ... Shoo, please.", { tags:['animals'] }],
    ['msh_2', 'יאללה, יאללה, יש לך רחוב שלם.', "Off you go, you have a whole street.", { tags:['animals'] }],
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
  ],
  l_lift_yes: [
    ['mly_1', 'הייתי {לוקח|לוקחת}, אבל אני {עומד|עומדת} פה כבר עשרים דקות. ברגל זה יותר מהר.', "I would, but I've been standing here for twenty minutes. It's faster on foot.", { tags:['traffic'] }],
    ['mly_2', 'בכיף! ... רגע, האוטו מלא בקרטונים. אני {עובר|עוברת} דירה. שוב.', "With pleasure! ... Wait, the car is full of boxes. I'm moving. Again.", { tags:['home'] }],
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
  ],
  l_nobody: [
    ['mnb_1', 'אין תשובה. ... גם זה עונה על משהו.', "No answer. ... That answers something too."],
    ['mnb_2', 'כלום. ... אולי הם רואים אותי ומחכים שאלך.', "Nothing. ... Maybe they can see me and are waiting for me to go."],
  ],
  l_listen: [
    ['mls_1', 'מישהו מזיז רהיטים. ... או מחנך כלב. ... או שניהם.', "Somebody's moving furniture. ... Or training a dog. ... Or both.", { tags:['neighbours'] }],
    ['mls_2', 'חדשות. ... עכשיו צעקות. ... לא, עדיין חדשות.', "The news. ... Now shouting. ... No, still the news.", { tags:['neighbours'] }],
    ['mls_3', 'פסנתר. ... אותם שלושה צלילים. ... אנשים אמיצים, השכנים.', "A piano. ... The same three notes. ... Brave people, the neighbours.", { tags:['neighbours','music'] }],
  ],
  l_listen_tree: [
    ['mlt_1', 'שלוש מאות ציפורים, ואף אחת לא מקשיבה לשנייה. ... כמו הכנסת.', "Three hundred birds and not one listens to another. ... Like parliament.", { tags:['animals','politics'] }],
    ['mlt_2', 'עטלפים. ... או מזגן. ... בעיר הזאת קשה לדעת.', "Bats. ... Or an air conditioner. ... Hard to tell in this city.", { tags:['animals'] }],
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
  ],
  l_rummage_none: [
    ['mrn_1', 'קבלות, קליפות וחלומות. ... שום דבר.', "Receipts, peels and dreams. ... Nothing."],
    ['mrn_2', 'מישהו כבר היה פה. ... חתול, לפי הריח.', "Somebody has already been here. ... A cat, by the smell.", { tags:['animals'] }],
    ['mrn_3', 'טוב. עכשיו אני {צריך|צריכה} לשטוף ידיים. לשבוע.', "Well. Now I have to wash my hands. For a week."],
  ],
  l_bin: [
    ['mbn_1', 'שלוש נקודות! ... אף אחד לא ראה. ... שתי נקודות.', "Three points! ... Nobody saw it. ... Two points."],
    ['mbn_2', 'הפח הנכון? ... יש פה ארבעה צבעים ואין שמש.', "The right bin? ... There are four colours and no light."],
  ],
  l_drink: [
    ['mdk_1', 'אהה. ... מים בחינם. ... לא לספר לאף אחד.', "Ahh. ... Free water. ... Don't tell anybody."],
    ['mdk_2', 'קר! ... קר, טוב, וקצת על החולצה.', "Cold! ... Cold, good, and a bit on the shirt."],
  ],
  l_scribble: [
    ['msc_1', '״צריך לדבר״. בלי שם. ... שכל הבניין יילחץ.', "\"We need to talk.\" No name. ... Let the whole building panic."],
    ['msc_2', '״כן, אבל למה?״. ... זה מתאים לכל מודעה פה.', "\"Yes, but why?\" ... It fits every notice here."],
  ],
  l_climb: [
    ['mcb_1', 'מפה רואים... ... עוד מנוף. ובכל זאת.', "From up here one can see... ... another crane. And yet."],
    ['mcb_2', 'שמעתי שיש פה נוף לים. ... שמעתי גם שיש פה חניה.', "I heard there was a sea view here. ... I also heard there was parking."],
  ],
  l_climb_no: [
    ['mcx_1', 'איי. ... בגיל עשר זה עבד.', "Ow. ... At ten this worked."],
    ['mcx_2', 'אף אחד לא ראה. ... למה מוחאים כפיים?', "Nobody saw that. ... Why are they clapping?"],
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
  ],
  l_pullups: [
    ['mpu_1', 'אחת... ... אחת וחצי... ... מספיק להיום.', "One... ... One and a half... ... That'll do for today.", { tags:['sport'] }],
    ['mpu_2', 'פעם עשיתי עשרים. ... פעם גם הייתה פה חניה.', "I used to do twenty. ... There used to be parking here too.", { tags:['sport'] }],
  ],
  l_warm: [
    ['mwm_1', 'שמונה־עשרה מעלות. ... קפאתי.', "Eighteen degrees. ... I'm frozen.", { tags:['weather'] }],
    ['mwm_2', 'אהה. ... החורף הזה יעבור. ... ביום שלישי, אמרו.', "Ahh. ... This winter will pass. ... On Tuesday, they said.", { tags:['weather'] }],
  ],
  l_waitbus: [
    ['mbs_1', 'שתי דקות. ... השלט אומר שתי דקות. ... הוא אומר את זה כבר רבע שעה.', "Two minutes. ... The sign says two minutes. ... It has been saying so for a quarter of an hour."],
    ['mbs_2', 'אם אני {מדליק|מדליקה} סיגריה, הוא בא. ... ואני אפילו לא {מעשן|מעשנת}.', "If I lit a cigarette it would come. ... And I don't even smoke."],
  ],
  l_press: [
    ['mps_1', 'לחצתי. ... לחצתי שוב. זה בטח עוזר.', "Pressed. ... Pressed again. That surely helps.", { tags:['traffic'] }],
    ['mps_2', 'הכפתור הזה מחובר למשהו? ... פעם? ... בכלל?', "Is this button connected to anything? ... Ever? ... At all?", { tags:['traffic'] }],
  ],
  l_cash: [
    ['mcs_1', 'קוד סודי. ... יום ההולדת של אמא. ... לא אמרתי כלום.', "Secret code. ... My mother's birthday. ... I said nothing.", { tags:['money'] }],
    ['mcs_2', 'עמלה של שבעה שקלים, כדי לראות כמה אין לי.', "A fee of seven shekels to see how much I haven't got.", { tags:['money'] }],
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
  ],
  l_found_near: [
    ['mfn_1', 'רגע! נפל למישהו משהו! ... של מי זה?', "Wait! Somebody dropped something! ... Whose is it?"],
    ['mfn_2', 'סליחה! ... זה שלך?', "Excuse me! ... Is this yours?"],
  ],
  l_sing: [
    ['msi_1', 'לה לה לה... ... ומפה אני לא {זוכר|זוכרת}. ... לה לה!', "La la la... ... and I don't remember the rest. ... La la!", { mood:.2 }],
    ['msi_2', 'הרחוב שלי, הרחוב שלי, מי חנה שוב ברחוב שלי...', "My little street, my little street, who has parked again in my little street...", { mood:.2 }],
    ['msi_3', 'אני {שר|שרה}, השכנים שרים. ... הם צועקים. גם זה קצב.', "I sing, the neighbours sing. ... They're shouting. That's a rhythm too.", { mood:.2 }],
  ],
  l_pointup: [
    ['mpo_1', 'תראו! ... שם! ... לא, גבוה יותר!', "Look! ... There! ... No, higher!", { to:'any' }],
    ['mpo_2', 'וואו. ... רואים את זה? ... אתם רואים את זה?!', "Wow. ... Do you see that? ... Do you see that?!", { to:'any' }],
  ],
  l_pointed: [
    ['mpd_1', 'אין שם כלום. ... והם עדיין מסתכלים. ... יפה.', "There's nothing up there. ... And they're still looking. ... Beautiful."],
    ['mpd_2', 'ככה מתחילות דתות.', "That's how religions begin."],
  ],
  l_stretch: [
    ['msr_1', 'אאאה. ... משהו פה עשה קנאק. ... משהו שצריך.', "Aaah. ... Something went crack. ... Something I need.", { tags:['health'] }],
    ['msr_2', 'ידיים למעלה, בטן פנימה, חשבונות בחוץ.', "Arms up, belly in, bills out.", { tags:['health'] }],
  ],
  l_selfie1: [
    ['mse_1', 'חיוך. ... לא, זה חיוך של דרכון. ... עוד פעם.', "Smile. ... No, that's a passport smile. ... Again."],
    ['mse_2', 'רק השמיים בפריים. ... ושני מנופים. ... ואני, קטנטן.', "Just the sky in the picture. ... And two cranes. ... And me, tiny.", { to:'any' }],
  ],
  // ------------------------------------------------------------------ answers to a shout
  l_name_one: [
    ['mna_1', 'כן? ... מי קרא לי?', "Yes? ... Who called me?"],
    ['mna_2', 'מה? זה אני! ... אנחנו מכירים?', "What? That's me! ... Do we know each other?"],
  ],
  l_name_two: [
    ['mnc_1', 'גם אני! ... לאיזה מאיתנו התכוונת?', "Me too! ... Which of us did you mean?"],
    ['mnc_2', 'לא קוראים לי ככה, אבל הסתובבתי. ... מה זה אומר?', "That's not my name, but I turned round. ... What does that mean?"],
  ],
  l_free: [
    ['mfr_1', 'מה חינם? איפה חינם? ... אני לא {צריך|צריכה}, אבל איפה?', "What's free? Where's free? ... I don't need any, but where?", { tags:['money'] }],
    ['mfr_2', 'יש תור? ... אני אחרי מי?', "Is there a queue? ... Who am I behind?"],
    ['mfr_3', 'כמה מקבלים לאחד? ... ואם יש לי שכן?', "How many per person? ... And if I have a neighbour?"],
  ],
  l_police_where: [
    ['mpw_1', 'איפה?! ... מה קרה?!', "Where?! ... What happened?!", { mood:.5 }],
    ['mpw_2', 'משטרה? ... אני כבר מזיז את האוטו!', "Police? ... I'm moving the car already!", { mood:.5, sex:'m', tags:['parking'] }],
  ],
  l_ask_all: [
    ['mak_1', '<תשאל|תשאלי>! ... כולנו פה.', "Go ahead! ... We're all here."],
    ['mak_2', 'אם זה איפה יש חניה, אז לא.', "If it's where to park, then no.", { tags:['parking'] }],
    ['mak_3', 'התשובה היא חומוס. ... מה הייתה השאלה?', "The answer is hummus. ... What was the question?", { tags:['food'] }],
  ],
  l_quiet_yes: [
    ['mqy_1', '... שלוש שניות. ... שיא של הרחוב הזה.', "... Three seconds. ... A record for this street."],
    ['mqy_2', 'מי צועק ״שקט״?!', "Who is shouting \"quiet\"?!", { mood:.5 }],
  ],
  l_goal: [
    ['mgo_1', 'גול?! מי שיחק?! ... מי?!', "Goal?! Who's playing?! ... Who?!", { mood:.4, tags:['sport'] }],
    ['mgo_2', 'יש! יש! ... רגע, נגד מי?', "Yes! Yes! ... Wait, against whom?", { mood:.3, tags:['sport'] }],
  ],
  l_love_city: [
    ['mlo_1', 'גם היא אוהבת אותך! ... ביום ראשון עד רביעי.', "It loves you too! ... Sunday to Wednesday.", { tags:['city'], to:'any' }],
    ['mlo_2', '<תגיד|תגידי> לה את זה גם בקיץ.', "Tell it that in summer as well.", { tags:['city','weather'] }],
    ['mlo_3', 'כולנו! ... ולכן שכר הדירה.', "So do we all! ... Hence the rent.", { tags:['city','rent'] }],
  ],
};
