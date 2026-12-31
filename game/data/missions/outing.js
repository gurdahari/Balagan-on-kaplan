// Going out with a friend: a bench, sunflower seeds and whoever walks by. The rules: js/missions/outing.js. Said about what people do, never about how they look (docs/VIBE.md).
export const OUTING = { id:'bench', job:true, soft:true, cars:1, title:{ he:'ספסל וגרעינים', en:'A Bench and Sunflower Seeds' }, sub:{ he:'לשבת. זה הכול', en:'Sitting. That is all of it' } };
/** when one arrives, and when it is time to go: per friend, else ANYBODY */
export const HELLO = {
  mazal:['לשבת. הבאתי גרעינים, מים וסוודר. הסוודר לא בשבילי.', 'Sit down. I brought seeds, water and a sweater. The sweater is not for me.'], rita:['עשר דקות. הגרר על הכביש. זה בסדר, הוא שלי.', 'Ten minutes. The tow truck is standing in the road. That is all right, it is mine.'],
  moti:['שקט פה. ...זה לא תלונה. אני רק בודק את האקוסטיקה.', 'Quiet here. ...Not a complaint. I am only testing the acoustics.'], dubi:['אני לא מצלם. אני רק מסתכל. ...המצלמה פתוחה, במקרה.', 'I am not taking pictures. I am only looking. ...The camera is on, by chance.'],
  gabi:['אני לא במשמרת. אני רק יושב עם הפנים לרחוב.', 'I am not on duty. I just sit facing the street.'], nati:['בלי שידור! ...טוב, בלי קול.', 'No broadcast! ...All right, without sound.'], shira:['הקול שלי בחופש. האוזניים עובדות.', 'My voice is on holiday. My ears are working.'],
  yair:['הבאתי את התוף. סתם. ...הוא בתיק.', 'I brought the drum. Just kidding. ...It is in the bag.'], gadi:['אם זה בגלל המתכון, אני כבר הולך.', 'If this is about the recipe, I am leaving already.'], albert:['ארבע קומות ירדתי בשביל הספסל הזה. עכשיו הוא חייב להיות טוב.', 'I came down four floors for this bench. Now it had better be good.'], boy:['גם לספסל הזה צריך שלושה ערבים?', 'Does this bench need three guarantors, too?'],
  eli:['ישיבה בלי סדר יום. לא ידעתי שיש דבר כזה.', 'A meeting without an agenda. I did not know there was such a thing.'], mika:['הטלפון בתיק. התיק סגור. ...התיק רוטט.', 'The phone is in the bag. The bag is closed. ...The bag is vibrating.'], margalit:['הבאתי כיסא. ליתר ביטחון.', 'I brought a chair. Just to be safe.'],
  roni:['אם מישהו נופל, אני לא פה. ...טוב, אני פה.', 'If somebody falls, I am not here. ...All right, I am here.'],
};
export const BYE = [['טוב. הגב נגמר לפני הגרעינים.', 'Right. The back gave up before the seeds did.'], ['היה טוב. לא קרה כלום. בדיוק ככה.', 'That was good. Nothing happened. Exactly like that.'], ['אותו ספסל, בשבוע הבא? הוא לא הולך לשום מקום.', 'The same bench next week? It is not going anywhere.']];
/** k: what the passer-by does (phone, run, pair, dog, car) or any */
export const SAY = [
  { k:'phone', l:['״אני כבר פה ליד״, אומרים שם. זה אומר רמת גן.', '"I am just round the corner", they say there. That means Ramat Gan.'] }, { k:'phone', l:['שיחה ארוכה. הצד השני ניתק מזמן. זה לא משנה.', 'A long call. The other side hung up long ago. It does not matter.'] },
  { k:'run', l:['בורחים ממישהו? לא. סתם רצים. בחינם.', 'Running away from somebody? No. Just running. For nothing.'] }, { k:'run', l:['דופק מאה שישים, בשביל להגיע לאותו מקום.', 'A pulse of a hundred and sixty, to arrive at the same place.'] },
  { k:'pair', l:['דייט שלישי. עוד מסכימים על הכול.', 'Third date. They still agree on everything.'] }, { k:'pair', l:['הם לא רבים. ככה פה מסכימים.', 'They are not quarrelling. That is how one agrees here.'] },
  { k:'dog', l:['הכלב יודע לאן. זה כבר משהו.', 'The dog knows where to. That is something.'] }, { k:'car', l:['הרכב הזה עבר פה ארבע פעמים. עוד אחת, והוא בן משפחה.', 'That car has come by four times. Once more and it is family.'] },
  { k:'any', l:['הולכים מהר. עוד לא יודעים לאן, אבל מהר.', 'Walking fast. No idea where to yet, but fast.'] }, { k:'any', l:['ההליכה של מי שאמר ״יוצאים עוד חמש דקות״ לפני שעה.', 'The walk of somebody who said "leaving in five minutes" an hour ago.'] },
  { k:'any', l:['נעליים חדשות. עוד שלוש פינות זה כבר לא יהיה נחמד.', 'New shoes. Three more corners and it will not be nice any more.'] }, { k:'any', l:['עבר פה גם קודם, לכיוון השני. שכחו איפה הרכב.', 'Came by before, the other way. Forgot where the car is.'] },
  { k:'any', l:['נראה כמו מישהו מהטלוויזיה. פה כולם. אף אחד לא זוכר מי.', 'Looks like somebody from television. Everybody here does. Nobody remembers who.'] }, { k:'any', l:['אמרו שלום. ...לא לנו.', 'They said hello. ...Not to us.'] },
  { k:'rest', l:['לאמא שלי היה ספסל כזה. פחות נוף, יותר סבלנות.', 'My mother had a bench like this. Less of a view, more patience.'] }, { k:'rest', l:['שמעת? ...גם אני לא. שתי שניות שלמות.', 'Did you hear that? ...Me neither. Two whole seconds.'] }, { k:'rest', l:['טוב לשבת בשניים. לבד זה סתם לשבת.', 'It is good to sit with somebody. Alone it is merely sitting.'] },
];
/** what one can answer, and what comes back */
export const BACK = [
  { t:{ he:'אולי זה סתם מישהו.', en:'Perhaps it is just somebody.' }, l:['״סתם מישהו״. בתל אביב?', '"Just somebody". In Tel Aviv?'] }, { t:{ he:'גם אני הלכתי ככה אתמול.', en:'I walked like that yesterday, too.' }, l:['ראו. לא היה נעים להגיד.', 'People saw. It did not seem polite to say so.'] }, { t:{ he:'שקט, שומעים.', en:'Quiet, they can hear us.' }, l:['שישמעו. זה בחינם.', 'Let them. It is free.'] },
  { t:{ he:'ומה אומרים עלינו?', en:'And what do they say about us?' }, l:['״שניים על ספסל״. בלי עין הרע.', '"Two on a bench." Touch wood.'] }, { t:{ he:'צריך לעזור?', en:'Should we help?' }, l:['אנחנו עוזרים. אנחנו מסתכלים.', 'We are helping. We are watching.'] }, { t:{ he:'לא נכון.', en:'Not true.' }, l:['נכון. אבל יפה.', 'Right. But it sounds good.'] },
];
/** shells on the pavement: number → line */
export const SEEDS = { 12:['לאט. זאת לא תחרות.', 'Slowly. This is not a competition.'], 30:['זאת כן תחרות.', 'It is a competition.'], 60:['עכשיו העירייה תצטרך לפתוח תיק.', 'Now the city will have to open a file.'] };
