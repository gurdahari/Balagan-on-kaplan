// Word lists for check.mjs: what a line may be tagged with, and what must never stand in one. One place to edit both.
const w = s => s.trim().split(/\s+/);

// ---------------------------------------------------------------- options a row may carry
export const OPTIONS = w('mood who sex age to camp era hour place shout reply tags say');
export const PLACES = w('kaplan ayalon habima azrieli sarona boulevard mall cafe bus beach stage');
export const AGES = w('young adult old');
export const WHERE = w('street car taxi bus shop cafe bench queue rally stage radio');
/** the 25 people of replies.js: each of them answers the player */
export const PERSONAS = w('neutral tel_aviv_hipster hitech grandma grandpa taxi trader religious_zionist haredi student soldier_on_leave activist_against activist_for police guard tourist olim_fr olim_ru olim_en arab_israeli ethiopian_israeli thug influencer homeless delivery');
/** jobs and passing roles: they speak lines of their own, but have no replies */
export const ROLES = w(`hero pedestrian passenger driver scooter_rider cyclist wheelchair truck bus_driver sherut ambulance medic busker dog_walker neighbour waiter
  falafel falafel_rival sabich shawarma kiosk cashier barista baker clothes phone_repair barber pharmacist parking_attendant garage seller customer builder
  yasam detective dispatcher inspector rider_police organiser water_volunteer drummer flag_seller corn_seller photographer reporter resident passer first_timer veteran cleaner host speaker caller stage_hand`);
/** kinds that hold a sensitive scene: nobody young may be named in these files */
export const ADULT_FILES = ['fight.js', 'police.js'];

// ---------------------------------------------------------------- never, in no file. Hebrew words are matched whole, with or without the prefixes ו ה ב ל מ ש כ
export const BAD_HE = {
  'slur about a group': w(`ערס ערסים ערסית ערסיות פרחה פרחות צ׳חצ׳ח צ׳חצ׳חים אשכנוזי אשכנוזים אשכנוזית כושי כושית כושים כושון ערבוש ערבושים ערבושית רוסקי פולניה פולנייה צפונבונים צפונבוני גוי גויים גויה
    דוס דוסים דוסית שחורים צהובים עמלק עמלקי עמלקים בבון בבונים הומו הומואים קוקסינל מתרומם מתרוממים אוחצ׳ה לסבית שרמוטה שרמוטות כלבה פוסטמה פרענק`),
  'disability as an insult': w('מפגר מפגרת מפגרים מונגולואיד אוטיסט אוטיסטית נכה חירש גמד עיוור עיוורת עיוורים'),
  'Holocaust or Nazi comparison': w('נאצי נאצים נאצית היטלר שואה קאפו גסטפו אושוויץ יודנראט אייכמן'),
  'death or illness wish': w('תמות שתמות שימות שתמותי תמותי שימותו סרטן שיישרף שתישרף תישרף שיישרפו ימח להרוג אהרוג נהרוג יהרוג לרצוח ארצח נרצח תיחנק חולירע'),
  'hate slogan': w('בוגד בוגדת בוגדים בוגדנים בוגדנות פשיסט פשיסטים פשיסטית גזען גזענים'),
  'war, terror, the fallen': w('חטוף חטופה חטופים חטופות מחבל מחבלים טרור טרוריסט טרוריסטים פיגוע פיגועים חמאס חיזבאללה נוח׳בה שכול שכולים חללים אוקטובר יתום יתומים'),
  'real person': w(`נתניהו ביבי איזנקוט בנט לפיד גנץ סמוטריץ רוטמן דרעי ליברמן מיארה חיות הרצוג גלנט טראמפ ביידן גולדה רבין פרס שרון ברק אולמרט הליכוד ליכוד ליכודניק
    ארגוב איינשטיין קירל שלמה`).filter(x => !['פרס', 'שרון', 'ברק', 'שלמה', 'חיות'].includes(x)),
  'real brand': w(`ווייז וייז גוגל וואטסאפ ווטסאפ אינסטגרם פייסבוק טיקטוק טוויטר טלגרם יוטיוב ספוטיפיי נטפליקס אמזון עליאקספרס איקאה שופרסל ויקטורי ארומה קפולסקי מקדונלדס מקדונלד בורגרים קולה־קולה קוקה פפסי במבה ביסלי תנובה
    שטראוס עלית אוסם גולדסטאר מכבי הפועל סלקום פרטנר פלאפון פנגו סלופארק פייבוקס גט יאנגו אובר וולט בירד טסלה טויוטה מאזדה יונדאי קיה סקודה סובארו סוזוקי פיאט פולקסווגן מרצדס אאודי טופי
    אייפון סמסונג אפל מיקרוסופט רב־קו אגד מטרופולין כתר נייקי אדידס זארה קסטרו פוקס גולף לוטו פיס טוטו`).filter(x => !['גט', 'כתר', 'אפל', 'פיס', 'פוקס', 'גולף', 'מכבי', 'הפועל', 'עלית'].includes(x)),
};
/** harmless words that only look like one of the above with a prefix */
export const FINE_HE = w('לחטוף מבזק המבזק');
/** the same as pieces of text, for things of more than one word */
export const BAD_HE_TEXT = {
  'hate slogan': ['מוות ל', 'שייצאו מהארץ', 'לכו לעזה', 'שמאלנים בוגדים'], 'war, terror, the fallen': ['שבעה באוקטובר', 'שביעי באוקטובר'], 'death or illness wish': ['לך תמות', 'לכי תמותי', 'שתחטוף מחלה', 'הלוואי עליך סרטן', 'חולה נפש'],
  'real person': ['בן גביר ', 'בן גביר,', 'בן גביר.', 'יאיר גולן', 'עומר אדם', 'אייל גולן', 'נועה קירל', 'זוהר ארגוב', 'אריק איינשטיין', 'שרית חדד', 'משה פרץ', 'יריב לוין'], 'real brand': ['קוקה קולה', 'רמי לוי', 'סופר פארם', 'סופר־פארם', 'יד שתיים דוט', 'בנק הפועלים', 'בנק לאומי', 'דואר ישראל', 'חברת החשמל', 'מגן דוד אדום', 'איחוד הצלה', 'מפעל הפיס'],
};
export const BAD_EN = {
  'slur about a group': w('nigger nigga kike yid paki wog raghead towelhead gyppo gypsy chink spic fag faggot poof dyke tranny whore whores slut sluts cunt cunts goy goyim'),
  'disability as an insult': w('retard retarded spastic spaz mongoloid cripple midget autistic blind deaf'),
  'Holocaust or Nazi comparison': w('nazi nazis hitler holocaust gestapo auschwitz kapo'),
  'death or illness wish': w('cancer aids'),
  'hate slogan': w('traitor traitors fascist fascists racist racists amalek'),
  'war, terror, the fallen': w('hostage hostages terrorist terrorists terror hamas hezbollah october'),
  'real person': w('netanyahu bibi eisenkot bennett lapid gantz smotrich rothman deri liberman herzog gallant trump biden golda rabin'),
  'real brand': w('waze google whatsapp instagram facebook tiktok twitter telegram youtube spotify netflix amazon ikea uber gett wolt lime bird tesla toyota mazda hyundai kia skoda subaru suzuki fiat volkswagen mercedes audi iphone samsung microsoft mcdonalds coke pepsi nike adidas zara starbucks red-bull lego').filter(x => !['lime', 'bird', 'coke'].includes(x)),
};
export const BAD_EN_TEXT = {
  'death or illness wish': ['hope you die', 'go and die', 'go die', 'drop dead', "i'll kill you", 'i will kill you', 'mentally ill'], 'real person': ['ben gvir', 'ben-gvir', 'yair golan', 'yariv levin'], 'hate slogan': ['death to'],
};
/** allowed only as part of these phrases: curses in the general style, not aimed at anybody's group */
export const ONLY_AS = [['זונה', /(בן|בת|\|בת>|<בן) זונה|<בן\|בת> זונה/g], ['זונות', /(בני|בנות) זונות/g], ['bitch', /son of a bitch|sons of bitches/gi]];
/** nobody under 18 in a scene of violence or arrest */
export const YOUNG_HE = w('ילד ילדה ילדים ילדות ילדון ילדי נער נערה נערים נערות נוער תינוק תינוקת תינוקות תלמיד תלמידה תלמידים קטין קטינה קטינים בייבי פעוט גנון כיתה');
export const YOUNG_EN = w('child children kid kids boy boys girl girls teen teens teenager baby babies toddler minor schoolboy schoolgirl infant underage');

// ---------------------------------------------------------------- Hebrew forms that need brackets, because they are only right for a man or only for a woman
/** what somebody says about himself after אני: [man, woman] */
export const SELF = w(`צריך/צריכה יודע/יודעת חושב/חושבת עומד/עומדת הולך/הולכת נשבע/נשבעת מכיר/מכירה אוהב/אוהבת מבין/מבינה זוכר/זוכרת שומע/שומעת יכול/יכולה מת/מתה חי/חיה בטוח/בטוחה עייף/עייפה רעב/רעבה צמא/צמאה גר/גרה עובד/עובדת משלם/משלמת מחפש/מחפשת
  מתחיל/מתחילה מצטער/מצטערת חייב/חייבת מדבר/מדברת נוסע/נוסעת יושב/יושבת אומר/אומרת שואל/שואלת מתקשר/מתקשרת מבקש/מבקשת מוכן/מוכנה יוצא/יוצאת נכנס/נכנסת חוזר/חוזרת מאמין/מאמינה מקווה/מקווה פוחד/פוחדת מפחד/מפחדת אוכל/אוכלת ישן/ישנה קם/קמה שמח/שמחה
  עצבני/עצבנית מצלם/מצלמת מרגיש/מרגישה נותן/נותנת לוקח/לוקחת סוגר/סוגרת פותח/פותחת מתגעגע/מתגעגעת מפסיד/מפסידה מנצח/מנצחת שונא/שונאת נוהג/נוהגת מודה/מודה כותב/כותבת לומד/לומדת נשאר/נשארת מזמין/מזמינה מגיע/מגיעה עוזר/עוזרת מוכר/מוכרת צועק/צועקת מחזיק/מחזיקה סופר/סופרת
  מתנצל/מתנצלת מתבייש/מתביישת לבד/לבד רגוע/רגועה שבור/שבורה גמור/גמורה רטוב/רטובה קפוא/קפואה אבוד/אבודה מאוהב/מאוהבת זז/זזה תקוע/תקועה מאחר/מאחרת ממהר/ממהרת מסתכל/מסתכלת סולח/סולחת`).map(x => x.split('/')).filter(x => x[0] !== x[1]);
/** what one says to a single man; the woman's form is another word */
export const TO_MAN = w(`אתה בוא תגיד תשמע תראה תסתכל קח תן שים סע זוז עזוב לך_מפה סתום תסתום תפסיק תעשה תביא תחזיר תוריד תזיז תעצור עצור תירגע תחזיק תנשום תבוא תיכנס תעבור תעוף תצא צא תקשיב תשב שב תקום קום תרים תזרוק תתקשר תשלם תשאיר תמכור תכתוב תדבר תחכה חכה תצלם תאכל
  תשתה תלבש תסגור תפתח תבחר תלך תנסה תבדוק תספור תשאל תענה תזוז אליך עליך אותך_גבר אחי`).filter(x => !x.includes('_'));
export const TO_WOMAN = w(`בואי תגידי תשמעי תראי תסתכלי קחי תני שימי סעי זוזי עזבי סתמי תסתמי תפסיקי תעשי תביאי תחזירי תורידי תזיזי תעצרי עצרי תירגעי תחזיקי תנשמי תבואי תיכנסי תעברי תעופי תצאי צאי תקשיבי תשבי שבי תקומי קומי תרימי תזרקי תתקשרי תשלמי תשאירי תמכרי תכתבי
  תדברי תחכי חכי תצלמי תאכלי תשתי תלבשי תסגרי תפתחי תבחרי תלכי תנסי תבדקי תספרי תשאלי תעני תזוזי אלייך עלייך אחותי`);
