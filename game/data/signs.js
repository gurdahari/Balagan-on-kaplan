// Invented shop names (no real businesses). he = Hebrew line, en = small line below, bg/fg = colours.
const S = (he, en, bg, fg = '#fff', wt) => ({ he, en, bg, fg, wt });
export const SIGNS = [
  S('קפה השדרה', 'BOULEVARD COFFEE', '#2b2a28', '#f3e7d0'), S('פלאפל סבתא מזל', 'since forever', '#c8372d', '#fff4d6'), S('מכולת שכונתית', 'MINI MARKET', '#1e7a46'), S('אופטיקה עין טובה', 'GOOD EYE OPTICS', '#12355b'),
  S('ספרים ושטויות', 'BOOKS & NONSENSE', '#5b3a29', '#f6e3c5'), S('סלון אופירה', 'HAIR STUDIO', '#d95d86'), S('שווארמה בול פגיעה', 'BULLSEYE SHAWARMA', '#e0a526', '#2a1a08'), S('פיצריה חצי לירה', 'PIZZA BY THE SLICE', '#0f6b3c', '#ffe9b8'),
  S('הסנדלר הזריז', 'SHOE REPAIR', '#394150'), S('בית מרקחת מרפא', 'PHARMACY', '#f4f6f5', '#0a8a5b'), S('נעלי דוגרי', 'STRAIGHT-UP SHOES', '#101114', '#ffd23f'), S('פרחי שישי', 'FRIDAY FLOWERS', '#7d3c70', '#fbe6f4'),
  S('מאפיית לחם חם', 'HOT BREAD BAKERY', '#a5662b', '#fff3dc'), S('בר המרפסת', 'BALCONY BAR', '#0d2236', '#ff9c5b'), S('תיקוני טלפונים', 'PHONE FIX', '#0074b8'), S('חומוס אמא של יוסי', "YOSSI'S MUM'S HUMMUS", '#e8dcc0', '#7a3414'),
  S('סטודיו נשימה', 'YOGA & BREATH', '#dfe8df', '#2f5941'), S('אופניים בקטנה', 'BIKES, NO BIG DEAL', '#f05a28'), S('ירקניית השוק', 'GREENGROCER', '#2f8f3a', '#fdf7c9'), S('גלידת לבנדר', 'LAVENDER GELATO', '#b7a4d8', '#34204f'),
  S('קפה ראשון', 'FIRST COFFEE', '#efe6d6', '#2a2320'), S('בגדי יד שנייה', 'SECOND HAND', '#c9543b'), S('מיצים טבעיים', 'FRESH JUICE', '#ff8a1f', '#fffbe8'), S('נדל"ן בלב העיר', 'CITY HEART HOMES', '#183a5a', '#f1d37a'),
  S('מאפה ופה', 'BAKED HERE', '#f3e3c2', '#8b2f1c'), S('סושי דיזנגוף', 'SUSHI', '#1a1a1c', '#ff5545'), S('חיות הבית של נעמי', "NAOMI'S PETS", '#3aa6a0'), S('צילום ודפוס מהיר', 'PRINT & COPY', '#ffcc00', '#111'),
  S('מספרת הגברים', 'BARBER', '#20242c', '#e7e2d6'), S('טבק ועיתונים', 'KIOSK', '#8a1f1f', '#ffe6b0'), S('יין ועוד', 'WINE ETC.', '#4a1027', '#f3d9b1'), S('מעדני המשביר הקטן', 'DELI', '#f7f2e6', '#234f32'),
  S('כלי בית זול', 'HOMEWARE', '#d11f3a', '#fff'), S('קליניקה לשיניים', 'DENTAL', '#e9f5fb', '#0b6f9e'), S('גלריה קיר לבן', 'WHITE WALL GALLERY', '#fafafa', '#111'), S('תכשיטי רימון', 'POMEGRANATE JEWELS', '#6b1430', '#ffdca8'),
  S('מועדון המרתף', 'BASEMENT CLUB', '#0a0a0f', '#8f6bff'), S('בורקס אבאל\'ה', 'BOUREKAS', '#ffb52e', '#5b1f05'), S('שניצל בחלה', 'SCHNITZEL IN CHALLAH', '#d2482a', '#ffeccb'), S('מכון כושר זיעה', 'SWEAT GYM', '#16181d', '#c6ff3d'),
  S('אלקטרוניקה 220', 'ELECTRONICS', '#1746a2', '#fff'), S('הדפסת חולצות', 'T-SHIRTS', '#eb5b9c', '#fff'), S('קפה קטן גדול', 'SMALL BIG COFFEE', '#31493c', '#f0e8d2'), S('מתנות מהלב', 'GIFTS', '#ef476f', '#fff'),
  S('תה וזנגוויל', 'TEA & GINGER', '#7d8f4e', '#fdf7e3'), S('מנעולן 24', 'LOCKSMITH', '#f2c300', '#1b1b1b'), S('טוסט מהסרטים', 'EPIC TOAST', '#ff6b35', '#2b0f04'), S('חנות התקליטים', 'RECORD SHOP', '#2d2350', '#ffd166'),
  S('פיצוחיית הלילה', 'NUTS ALL NIGHT', '#8c5a1b', '#fff1cf'), S('ניקוי יבש ברק', 'DRY CLEANING', '#dff1ff', '#1d5fa8'), S('קצבייה של פעם', 'BUTCHER', '#7a1518', '#fff'), S('בית קפה לחתולים', 'CAT CAFE', '#f6c6c6', '#5a2f3a'),
  S('סוכנות נסיעות עננים', 'CLOUD TRAVEL', '#2fa4e7', '#fff'), S('צעצועים של סבא', "GRANDPA'S TOYS", '#e63946', '#fff8d6'), S('חייט האלגנט', 'TAILOR', '#2f3b34', '#e8d8b0'), S('מתחת לגשר', 'UNDER THE BRIDGE', '#3f3f46', '#f97316'),
  S('שף רחוב', 'STREET CHEF', '#111827', '#f59e0b'), S('סביח המתוק', 'SABICH', '#6b2d73', '#ffe38a'), S('מצלמות ועדשות', 'CAMERAS', '#1f2937', '#e5e7eb'), S('להשכרה', 'FOR RENT', '#ffffff', '#c1121f'),
  S('עיצוב ונוי', 'INTERIORS', '#cbb89d', '#3a2d1c'), S('קונדיטוריה מתוקה', 'PATISSERIE', '#fbe4ea', '#a2325a'), S('הבית של הג׳חנון', 'JACHNUN HOUSE', '#b5651d', '#fff2d4'), S('פאב הפינה', 'CORNER PUB', '#14342b', '#f1c40f'),
];
