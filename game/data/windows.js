// What is stuck on the shop windows of the city. Opening hours are not here: they come from HOURS (data/rooms.js), so that the sticker tells the truth. Everything is picked by the number of the shop.
/** sheets of paper: [big line, small line] */
export const PAPER = [
  ['דרושים/ות', 'עובדים/ות למשמרות'], ['המזגן עובד', 'נא לסגור את הדלת'], ['אין עודף מ-200', 'תודה על ההבנה'], ['תכף אשוב', '(הפעם באמת)'], ['דרוש/ה ברמן/ית', 'סבלנות: חובה'], ['הדלת נדבקת', 'לדחוף באהבה'],
  ['אשראי מ-20 ש"ח', 'גם אנחנו משלמים עמלות'], ['נא לא להישען', 'על החלון'], ['אבד חתול ג\'ינג\'י', 'עונה לשם שקשוקה'], ['שותף/ה לדירה', '3,900 ש"ח, חלון חלקי'], ['כלבים: ברוכים הבאים', 'בעלים: בתיאום'], ['שירותים ללקוחות', 'המפתח על הכף הגדולה']
];
/** large words on the glass, by kind */
const SALE = ['SALE', '50%-', '1+1', 'קולקציה חדשה', 'סוף עונה', 'NEW IN'];
export const BIG = {
  clothes:SALE, shoes:SALE, bags:SALE, sport:['SALE', '1+1', 'סוף עונה'], jewels:['טבעות אירוסין', 'קונים זהב'], cosmetics:['NEW IN', '1+1'], cafe:['קפה לדרך', 'בוקר טוב', 'קפה ומאפה'], bakery:['חלות לשבת', 'חם מהתנור', 'לחם מחמצת'], sweet:['עוגות לשבת'], gelato:['גלידה', 'שני כדורים'],
  juice:['סחוט במקום'], pizza:['משולש ושתייה', 'פיצה'], burger:['BURGERS'], street:['אוכלים פה', 'קח ולך'], falafel:['חם חם חם'], shawarma:['הכול בפיתה'], hummus:['חומוס'], bar:['HAPPY HOUR', 'צ\'ייסר'], wine:['WINE BAR'], wineshop:['יין. אלכוהול.'], nuts:['קלוי במקום'], greens:['טרי מהבוקר'],
  market:['משלוחים'], kiosk:['לוטו', 'קר! קר! קר!'], flowers:['זרים לשבת'], optic:['בדיקת ראייה'], electro:['תיקון מסכים', 'מגנים וכיסויים'], books:['4 ב-100'], toys:['מתנות'], home:['הכול לבית'], pets:['מזון ופינוקים'], print:['צילום מסמכים', 'הדפסה מהטלפון'], bikes:['תיקון פנצ\'רים'],
  hair:['בלי תור', 'גבר: 60'], laundry:['כביסה וייבוש'], gym:['שיעור ניסיון'], estate:['למכירה', 'להשכרה'], health:['ויטמינים'], pharm:['מרשמים'], music:['תקליטים'], tailor:['מכפלות עד מחר']
};
export const WORD = { hours:'שעות פתיחה', week:'א\'-ה\'', fri:'ו\'', sat:'שבת', closed:'סגור', all:'כל השבוע', always:'פתוח 24/7', eve:'מוצ"ש', open:'פתוח' };
/** kinds with a glowing "open" sign in the window */
export const GLOW = /^(kiosk|market|street|falafel|shawarma|pizza|burger|bar|wineshop|nuts|gym|electro|laundry)$/;
