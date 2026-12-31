// The hero's home: where it is, what hangs in the stairwell, letters, visitors, what the things say. Everything is made up; no address, no name of the owner.
// {a|b} = said by a man | by a woman. The player is addressed without gender.
/** the house, found by its middle; T = metres along its front to the middle of the entrance, BACK = where the rear wall starts seen from there; door = the middle of the entrance [x, height, z, direction x, z], gf, fh = heights of the floors, measured at the house: the home is on the map before its quarter is loaded */
export const HOUSE = { x:-630.65, z:-157.2, T:11.69, BACK:10.37, front:0, rear:10, door:[-637.0788, 2.0312, -153.7384, -.23196, .97273], gf:3.4, fh:3.0025 };
/** gap in the hedge of the front garden, so that a straight path leads to the entrance; w = half its width */
export const WAY = { x:-638.04, z:-149.70, w:1.15 };
// ways from two doors to the street across a garden wall that belongs to the next quarter: x, z, direction (all others are found in world/maker.js)
export const LANES = [[-878.08, -768.42, -.218, .976], [1008.83, -48.13, -.327, .945]];
/** heights of the floors from the pavement: entrance hall, first to fourth floor */
export const floors = (gf, fh) => [.15, gf, gf+fh, gf+2*fh, gf+3*fh];
/** openings in the walls [side, from, to, low, high, open = one can walk through], metres along the side and above the pavement */
export function openings(B) {
  const Y = floors(B.gf, B.fh), T = HOUSE.T, H = (f, x0, x1, u, v, open) => ({ f, a:x0, b:x1, u, v, open }), F = (x0, x1, u, v, o) => H(HOUSE.front, T+x0, T+x1, u, v, o);
  return [F(-1.5, 1.5, 0, 2.62, true), ...[1,2,3,4].map(k => F(-.94, .94, Y[k]+.14, Y[k]+2.66)), F(2.505, 4.20, Y[3]+.94, Y[3]+2.03), F(5.39, 7.56, Y[3]+.02, Y[3]+2.31, true), H(HOUSE.rear, HOUSE.BACK-6.305, HOUSE.BACK-4.65, Y[3]+.94, Y[3]+2.03)];
}
export const SIGNS = {
  /** next to the stairs, one per floor */
  stairs:[
    { k:1, at:.93, t:['נא לא להשאיר','אופניים במדרגות.','תודה, ועד הבית'], w:.36, h:.26 },
    { k:2, at:-.93, t:['מי שלוקח לי את העיתון:','לפחות להחזיר','את התשבץ. קומה 2'], w:.38, h:.26, col:'#fff3b8' },
    { k:3, at:.93, t:['כאן אין מעלית.','זה לא כושר,','זה שכר דירה.'], w:.34, h:.25, col:'#dff0ea' },
  ],
  /** doors of the neighbours: two per floor from the first floor on, left and right */
  doors:[
    { name:'פלד', col:'#6d7f86', paint:true, mat:'#3a4a54', shoes:'#e8e4da' }, { name:'ד״ר ארבל · נא לצלצל', col:'#7a5230', mat:'#5a3a2a' },
    { name:'השותפים', col:'#8a9a7a', paint:true, mat:'#a8502a', shoes:'#c8202a', bag:true }, { name:'ז׳קלין', col:'#6a3f26', mat:'#7a2a34', plant:'#b8674a' },
    { name:'כאן גר גם חתול', col:'#a8b4a8', paint:true, mat:'#4a5a6a', plant:'#e8e0cc' }, { name:'', col:'#8a5a34' },
    { name:'גג. לא לעלות', col:'#8d9291', paint:true }, { name:'משפחת ביטון־וייס', col:'#7a5230', mat:'#3a3a44', shoes:'#2f5a8a' },
  ],
  /** the board of the house committee: x, y = middle of the note on the board (.84 x .62 m) */
  board:[
    { x:.20, y:.44, w:.32, h:.27, a:.03, t:['ועד הבית','החודש: מאה עשרים','לשלם עד העשירי.','כן, גם קומה שלוש'] },
    { x:.58, y:.46, w:.34, h:.24, a:-.02, col:'#ffe98a', t:['אסיפת דיירים','נושא: מעלית. שוב.','יום ד׳ בשמונה, במדרגות'] },
    { x:.20, y:.14, w:.30, h:.18, a:-.04, col:'#cfe8f0', t:['הפסקת מים','יום ג׳, עשר עד אחת'] },
    { x:.50, y:.15, w:.22, h:.20, a:.05, col:'#f6c8c0', t:['נמצאה גרב.','ירוקה. שמאל.'] },
    { x:.74, y:.16, w:.17, h:.22, a:-.03, t:['שיעורי','פילאטיס','במרפסת','שמולי'] },
  ],
};
const x = (he, en) => ({ he, en });
/** names of what can be done, and short notes */
export const TX = {
  gate:x('לפתוח את הדלת', 'Open the entrance'), gateIn:x('לצאת לרחוב', 'Go out to the street'), post:x('לקחת את הדואר', 'Take the post'), nopost:x('להציץ בתיבת הדואר', 'Peek into the letter box'), empty:x('תיבת הדואר ריקה. גם זה סוג של חדשות.', 'The letter box is empty. That is news too.'), got:x('בדואר: ', 'In the post: '), up:x('למעלה, קומה שלישית', 'Up, third floor'),
  board:x('לקרוא את לוח הוועד', 'Read the notice board'), bikes:x('להציץ באופניים', 'Look at the bicycles'), bikesIs:x('שלושה אופניים, ארבעה מנעולים, אף אחד לא זוכר את הקוד.', 'Three bicycles, four locks, nobody remembers the code.'), light:x('אור במדרגות', 'Light on the stairs'), knock:x('לדפוק בדלת', 'Knock on the door'), nobody:x('אין תשובה. מישהו מציץ מהעינית.', 'No answer. Somebody looks through the peephole.'),
  flatIn:x('להיכנס הביתה', 'Go in'), flatOut:x('לפתוח את הדלת', 'Open the door'), shut:x('לסגור את הדלת', 'Close the door'), door:x('לפתוח', 'Open'), close:x('לסגור', 'Close'), slide:x('לצאת למרפסת', 'Out to the balcony'), slideIn:x('להיכנס פנימה', 'Go inside'), slideShut:x('לסגור את המרפסת', 'Close the balcony door'),
  sofa:x('לשבת על הספה', 'Sit on the sofa'), tv:x('לשבת ולראות טלוויזיה', 'Sit and watch television'), tvOn:x('להדליק טלוויזיה', 'Turn the television on'), tvOff:x('לכבות את הטלוויזיה', 'Turn the television off'), next:x('ערוץ הבא', 'Next channel'), prev:x('ערוץ קודם', 'Previous channel'), list:x('רשימת הערוצים', 'All channels'), argue:x('להתווכח עם המסך', 'Argue with the screen'), nearer:x('להתקרב למסך', 'Lean closer'), farther:x('להתרווח', 'Lean back'), nap:x('לנמנם שעה', 'Nap for an hour'), stand:x('לקום', 'Get up'), louder:x('להגביר', 'Louder'), softer:x('להנמיך', 'Quieter'), mute:x('להשתיק', 'Mute'), look:x('קרוב/רחוק', 'Near/far'),
  coffee:x('להכין קפה', 'Make coffee'), water:x('כוס מים', 'A glass of water'), cook:x('לבשל שקשוקה', 'Cook shakshuka'), noeggs:x('אין מה לבשל. המקרר ריק.', 'Nothing to cook. The fridge is empty.'),
  fridge:x('לפתוח את המקרר', 'Open the fridge'), fridgeT:x('המקרר', 'The fridge'), eat:x('לאכול משהו', 'Eat something'), drink:x('משהו קר', 'Something cold'), fill:x('לסדר את הקניות', 'Put the shopping away'), stare:x('רק להסתכל', 'Just look'), left:x('נשארו {n} דברים', '{n} things left'), none:x('ריק', 'empty'), filled:x('הקניות במקרר.', 'The shopping is in the fridge.'), buyhint:x('המקרר ריק. בסופר ובמכולת יש שקיות.', 'The fridge is empty. The grocer has bags.'),
  table:x('לעבור על הדואר', 'Go through the letters'), tableT:x('על השולחן', 'On the table'), notable:x('השולחן ריק. רגע נדיר.', 'The table is empty. A rare moment.'), pay:x('לשלם', 'Pay'), later:x('אחר כך', 'Later'), throw:x('לפח', 'Throw away'), hang:x('לתלות על המקרר', 'Hang it on the fridge'), poor:x('אין מספיק כסף.', 'Not enough money.'), paid:x('שולם.', 'Paid.'), over:x('באיחור', 'overdue'),
  intercom:x('לענות לאינטרקום', 'Answer the intercom'), listen:x('להקשיב לרחוב', 'Listen to the street'), rings:x('מצלצלים למטה', 'Somebody rings downstairs'), let:x('לפתוח', 'Open'), who:x('מי זה?', 'Who is it?'), ignore:x('לא בבית', 'Not at home'), ring:x('אינטרקום', 'Intercom'), atdoor:x('דופקים בדלת', 'Somebody knocks'), lamp:x('אור', 'Light'), missed:x('הפעמון השתתק.', 'The bell went quiet.'),
  guitar:x('לנגן בגיטרה', 'Play the guitar'), chord:x('לחלץ עוד אקורד', 'Find another chord'), stopg:x('להניח', 'Put it down'), books:x('לקרוא משהו', 'Read something'), booksT:x('על המדף', 'On the shelf'), window:x('להביט מהחלון', 'Look out of the window'), pots:x('להשקות', 'Water the plants'), wet:x('האדמה רטובה.', 'The soil is wet.'),
  bed:x('לישון', 'Sleep'), bedT:x('עד מתי?', 'Until when?'), morning:x('עד הבוקר', 'Until the morning'), hour:x('שעה אחת', 'One hour'), evening:x('עד הערב', 'Until the evening'), saturday:x('עד שבת אחר הצהריים', 'Until Saturday afternoon'), save:x('רק לשמור', 'Only save'), saved:x('נשמר. תמיד אפשר לחזור לפה.', 'Saved. One can always come back here.'), nosleep:x('לא עכשיו. יש משהו באמצע.', 'Not now. Something is going on.'), noisy:x('רועש בחוץ. עד הבוקר זה ייגמר.', 'Noisy outside. It will be over by morning.'),
  wardrobe:x('להחליף בגדים', 'Change clothes'), wardrobeT:x('הארון', 'The wardrobe'), wearing:x('עכשיו', 'now'), desk:x('לחפש דירה אחרת', 'Look for another flat'), deskT:x('דירות להשכרה · מרכז העיר', 'Flats to let · city centre'), bin:x('לסגור את המחשב', 'Close the laptop'),
  mirror:x('להסתכל במראה', 'Look in the mirror'), shower:x('להתקלח', 'Take a shower'), boiler:x('להדליק את הדוד', 'Switch the boiler on'), boilerOff:x('לכבות את הדוד', 'Switch the boiler off'), boils:x('הדוד דולק. עוד חצי שעה.', 'The boiler is on. Half an hour to go.'), hot:x('יש מים חמים.', 'There is hot water.'), washer:x('להפעיל מכונה', 'Start a wash'), washing:x('המכונה עובדת', 'The machine is running'), take:x('להוציא ולתלות', 'Take it out and hang it up'), hangs:x('הכביסה נתלתה במרפסת.', 'The washing hangs on the balcony.'), washed:x('המכונה סיימה.', 'The machine has finished.'), nothing:x('אין מה לכבס.', 'Nothing to wash.'),
  rack:x('להוריד כביסה', 'Take the washing in'), damp:x('עוד רטוב.', 'Still wet.'), folded:x('מקופל. בערך.', 'Folded. More or less.'), rainy:x('גשם על הכביסה!', 'Rain on the washing!'), bowl:x('לשים אוכל לחתול', 'Put food out for the cat'), bowlIs:x('הקערה מלאה. עכשיו מחכים.', 'The bowl is full. Now one waits.'), nofood:x('אין מה לשים. גם אין מה לאכול.', 'Nothing to put out. Nothing to eat either.'), catIs:x('חתול במרפסת.', 'A cat on the balcony.'), rail:x('להישען על המעקה', 'Lean on the railing'), chair:x('לשבת במרפסת', 'Sit on the balcony'),
  charge:x('להטעין את הטלפון', 'Charge the phone'), uncharge:x('לנתק מהמטען', 'Unplug the phone'), charged:x('הטלפון נטען.', 'The phone is charging.'), offer:x('להציע קפה', 'Offer a coffee'), talk:x('לדבר', 'Talk'), bye:x('להיפרד', 'Say goodbye'), give:x('לתת מאה עשרים', 'Give a hundred and twenty'), notnow:x('בפעם הבאה', 'Next time'), thanks:x('להודות', 'Say thank you'), quiet:x('להנמיך', 'Turn it down'),
  pin:x('הבית', 'Home'), pinS:x('קומה שלישית, בלי מעלית', 'Third floor, no lift'), route:x('הדרך הביתה מסומנת במפה.', 'The way home is marked on the map.'), friend:x('שקד', 'Shaked'), shmulik:x('שמוליק מהוועד', 'Shmulik from the committee'), jacq:x('ז׳קלין', 'Jacqueline'), landlord:x('בעל הבית', 'The landlord'), someone:x('מישהו מהרחוב', 'Somebody from the street'), soup:x('מרק עדשים. חם.', 'Lentil soup. Hot.'), cookies:x('עוגיות, עדיין חמות.', 'Biscuits, still warm.'), hangup:x('לנתק', 'Hang up'), wake:x('בוקר. הבית.', 'Morning. Home.'), more:x('עוד', 'more'),
};
/** first message about the home; no mission, just a key */
export const HELLO = x('המפתח של הדירה אצלך בכיס, נכון? סימנתי לך את ״הבית״ במפה. קומה שלישית, בלי מעלית. יש טלוויזיה, ספה, ומקרר שמחכה לקניות. שקד', "You do have the key to the flat in your pocket, right? I marked \"Home\" on your map. Third floor, no lift. There's a television, a sofa and a fridge that waits for shopping. Shaked");
/** letters: k = look on the table, n = to pay, t = title, s = text; v = other wording for a second or third letter */
export const LETTERS = {
  rent:{ k:'rent', n:420, t:x('שכר דירה', 'Rent'), s:[x('שלום. זה השבוע של השכירות. אני לא לוחץ, אני רק כותב. בכתב גדול.', "Hello. It's rent week. I am not pushing, I am only writing. In large letters."), x('שוב שלום. אולי המכתב הקודם הלך לאיבוד בדרך מהדלת לשולחן.', 'Hello again. Perhaps the last letter got lost on the way from the door to the table.'), x('הדוד הישן יתוקן ביום שבו השכירות תיכנס. שניהם חמים, שניהם חסרים.', 'The old boiler will be repaired the day the rent arrives. Both warm, both missing.')] },
  power:{ k:'bill', n:180, t:x('חברת החשמל: חשבון', 'Israel Electric: bill'), s:[x('לתקופה שבה, לפי הנתונים, המזגן גר לבד.', 'For the period in which, according to our data, the air conditioner lived alone.')] },
  town:{ k:'bill', n:240, t:x('עיריית תל אביב־יפו: ארנונה', 'Tel Aviv-Yafo Municipality: city rates'), s:[x('תודה על המגורים בעיר שלא ישנה. כמעט ארבעים מטר, כולל המרפסת, כולל העציצים.', 'Thank you for living in the city that never sleeps. Almost forty square metres, balcony included, plants included.')] },
  water:{ k:'bill', n:95, t:x('מי אביבים: חשבון מים', 'Mei Avivim: water bill'), s:[x('ארבע דקות מקלחת זה מספיק. אנחנו יודעים.', 'Four minutes of shower are enough. We know.')] },
  house:{ k:'bill', n:120, t:x('ועד הבית', 'House committee'), s:[x('מאה עשרים. בשביל זה יש אור במדרגות, דקה שלמה.', 'One hundred and twenty. For that there is light on the stairs, for a whole minute.')] },
  fine:{ k:'fine', n:250, t:x('הודעת קנס', 'Notice of a fine'), s:[x('נהיגה שלא תאמה את הרחוב. מצורפת תמונה. הצד הזה פחות מחמיא.', 'Driving that did not suit the street. Photo enclosed. Not the best side.'), x('הפרעה לסדר הציבורי. הסדר הציבורי נפגע ומבקש התנצלות.', 'Disturbing the public order. The public order is hurt and asks for an apology.')] },
  open:{ k:'bill', t:x('תזכורת מהמסעדה', 'Reminder from the restaurant'), s:[x('יצאת מהר, והחשבון נשאר לשבת. הוא עוד פה.', 'You left in a hurry and the bill stayed at the table. It is still here.')] },
  thanks:{ k:'card', t:x('גלויית תודה', 'A thank-you card'), s:[x('עצרת כשכולם המשיכו ללכת. לא ידעתי איך קוראים לך, אז כתבתי ״קומה שלוש״. תודה.', 'You stopped when everybody walked on. I did not know your name, so I wrote "third floor". Thank you.'), x('היה לי יום רע, ואז היה לי יום פחות רע. החלק השני זה בזכותך.', 'I had a bad day, and then a less bad one. The second part is thanks to you.'), x('סבתא שלי אומרת שאנשים טובים יש רק בשכונה שלה. אמרתי לה שיש עוד אחת.', 'My grandmother says good people live only in her neighbourhood. I told her there is one more.')] },
  ad:{ k:'mail', t:x('עלון פרסום', 'A leaflet'), s:[x('קונים דירות במזומן! גם בלי דירה!', 'We buy flats for cash! Even without a flat!'), x('פילאטיס, סאונה, ואדם שיגיד לך לנשום. חודש ראשון חינם.', 'Pilates, sauna, and a person who tells you to breathe. First month free.'), x('תמ״א? פינוי? בינוי? או סתם ריח של צבע? אסיפה ביום חמישי.', 'Reinforce? Rebuild? Or just the smell of paint? Meeting on Thursday.')] },
  news:{ k:'news', t:x('״ידיעות״ של ז׳קלין', "Jacqueline's copy of Yedioth"), s:[x('התשבץ כבר פתור. בעט. בכל המשבצות כתוב ״לא״.', 'The crossword is solved. In pen. Every square says "no".')] },
};
/** real clothes: colour of the top [r, g, b, strength] and what is worn with it */
export const OUTFITS = [
  { t:x('המעיל הכחול־לבן', 'The blue and white jacket'), s:x('מזוהה בכל העיר', 'Known all over town') },
  { t:x('שחור', 'Black'), s:x('כמו כולם', 'Like everybody'), c:[.030,.030,.036,1] },
  { t:x('לבן של שישי', 'Friday white'), s:x('עד הכתם הראשון', 'Until the first stain'), c:[.64,.63,.60,1] },
  { t:x('כתום של חוף, עם משקפי שמש', 'Beach orange, with sunglasses'), s:x('גם בלילה', 'Even at night'), c:[.80,.25,.07,1], w:[['sunglasses','head']] },
  { t:x('תכלת של ראיון עבודה', 'Job interview blue'), s:x('ומשקפיים, בשביל השכל', 'And glasses, for the brains'), c:[.24,.38,.58,1], w:[['glasses','head']] },
  { t:x('אימונית ירוקה ואוזניות', 'Green tracksuit and headphones'), s:x('רצים. לאוטובוס', 'Running. For the bus'), c:[.035,.20,.10,1], w:[['headphones_on','head']] },
  { t:x('ורוד של פילאטיס', 'Pilates pink'), s:x('הליבה מחזיקה, הכביסה לא', 'The core holds, the washing does not'), c:[.74,.27,.36,1] },
  { t:x('זית ותיק גב', 'Olive with a backpack'), s:x('הכול בפנים, חוץ מתוכנית', 'Everything in it except a plan'), c:[.16,.17,.08,1], w:[['backpack','back']] },
];
/** adverts on the laptop: [title, price a month, small print] */
export const ADS = [
  [x('חדר מדרגות מרווח, ליד הבימה', 'Spacious stairwell near Habima'), 4900, x('תאורה: דקה. שכנים: כל הזמן.', 'Light: one minute. Neighbours: always.')],
  [x('סטודיו 14 מ״ר, ״כמעט ים״', 'Studio, 14 square metres, "almost sea"'), 6200, x('רואים את הים מהגג של השכן ממול, אם הוא מסכים.', 'One sees the sea from the roof of the neighbour opposite, if he agrees.')],
  [x('מרפסת סגורה בפלורנטין', 'Closed balcony in Florentin'), 5400, x('שותפים: שלושה, גיטרה: אחת, כיור: בקרוב.', 'Flatmates: three, guitar: one, sink: soon.')],
  [x('״וינטג׳״. שני חדרים, בלי מעלית', '"Vintage". Two rooms, no lift'), 8100, x('הצנרת מקורית. גם הבעלים.', 'Original pipes. Original owner.')],
  [x('ממ״ד מעוצב, כניסה מיידית', 'Designer safe room, move in now'), 5800, x('אין חלון, אבל יש אווירה.', 'No window, but there is atmosphere.')],
  [x('מיטה בחדר של הייטקיסט', "Bed in a tech worker's room"), 3900, x('הוא בעבודה עד עשר. גם בשבת.', 'He is at work until ten. On Saturdays too.')],
];
/** the shelf: [title, one sentence of it] */
export const BOOKS = [
  [x('״החניה״, רומן בשלושה כרכים', '"The Parking Space", a novel in three volumes'), x('״בכרך הראשון הוא מחפש. בשני הוא מוצא. בשלישי יש שם מונית.״', '"In the first volume he searches. In the second he finds. In the third a taxi stands there."')],
  [x('״שתיקה בקומה שנייה״', '"Silence on the Second Floor"'), x('״היא ידעה שהוא בבית. הוא ידע שהיא יודעת. המרק התקרר.״', '"She knew he was at home. He knew she knew. The soup went cold."')],
  [x('״איך להפסיק לדחות״', '"How to Stop Putting Things Off"'), x('הסימנייה בעמוד שתיים.', 'The bookmark is on page two.')],
  [x('״ציפורי העיר, מדריך שדה״', '"Birds of the City, a Field Guide"'), x('״העורבני: יפה, רועש, בטוח שהרחוב שלו. גם הדייר.״', '"The jay: handsome, loud, sure that the street is his. So is the tenant."')],
];
/** who stays the same person at every visit: figure, hair, beard, age ... in the words of actors/looks.js */
export const FACES = { friend:{ av:'female_adult_01', hair:'dark' }, committee:{ av:'male_adult_14', hair:'white', beard:'moustache', grey:2, age:.85, belly:.7, stoop:.3 }, soup:{ av:'female_adult_13', hair:'wine', age:.95, stoop:.5, belly:.4 } };
/** who rings: k = lines, w = how often, up = comes to the door */
export const RING = [
  { k:'delivery', sex:'m', w:3 }, { k:'committee', sex:'m', w:2, up:1 }, { k:'friend', sex:'f', w:4, up:1 }, { k:'wrong', w:1.4 }, { k:'survey', sex:'f', w:1.2 }, { k:'flyer', sex:'m', w:1.2 }, { k:'scene', w:3, up:1 }, { k:'soup', sex:'f', w:2, up:1, door:1 },
];
/** the neighbour sees everything: what she says about yesterday goes to the phone */
export const SMS = {
  rent:[x('היי, תזכורת קטנה לשכירות. סמיילי. בלי סמיילי.', 'Hi, a small reminder about the rent. Smiley. No smiley.'), x('ראיתי אותך בחדשות. אם יש זמן לחדשות, יש זמן להעברה בנקאית.', 'I saw you on the news. If there is time for the news there is time for a bank transfer.'), x('הדוד? איזה דוד? דברו איתי אחרי השכירות.', 'The boiler? What boiler? Talk to me after the rent.')],
  paid:x('נכנס. הטכנאי יגיע לדוד. מתי? בין שמונה לשמונה.', 'It arrived. The technician will come for the boiler. When? Between eight and eight.'),
};
