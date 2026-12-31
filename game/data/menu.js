// Eating out: what the kitchens of the city usually serve, prices of December 2026, and what is said at the table. No menu here belongs to a real restaurant.
// D: id:[he, en, shekels, picture in js/life/dishes.js, health, { v: variant, alc: how strong, up: wakes up }]
export const D = {
  // to begin with
  focaccia:['פוקצ׳ה חמה, שמן זית ומלח', "Warm focaccia, olive oil, salt", 34, 'bread', 10, { v:0 }], bread:['לחם מחמצת, חמאה וטחינה', "Sourdough bread, butter, tahini", 32, 'bread', 10, { v:1 }], cauli:['כרובית שלמה בתנור עם טחינה', "Whole roasted cauliflower with tahini", 58, 'cauli', 18], ceviche:['סביצ׳ה של דג היום', "Ceviche of today's fish", 74, 'ceviche', 16], tomato:['סלט עגבניות, בצל סגול וצ׳ילי', "Tomatoes, red onion, chilli", 54, 'greens', 14, { v:1 }], aubergine:['חציל שרוף עם טחינה', "Charred aubergine with tahini", 52, 'hummus', 16, { v:4 }], caprese:['קפרזה', "Caprese", 62, 'greens', 14, { v:2 }], carpaccio:['קרפצ׳יו בקר ופרמזן', "Beef carpaccio, parmesan", 68, 'ceviche', 16, { v:1 }], ikra:['איקרה ולחם קלוי', "Ikra and toast", 38, 'bread', 12, { v:2 }], olives:['זיתים וחמוצים', "Olives and pickles", 24, 'bowl', 4, { v:0 }], nuts:['שקדים קלויים', "Roasted almonds", 24, 'bowl', 5, { v:1 }], edamame:['אדממה עם מלח גס', "Edamame, coarse salt", 28, 'bowl', 7, { v:2 }], gyoza:['גיוזה עוף, שש יחידות', "Chicken gyoza, six pieces", 46, 'gyoza', 14], bao:['באן רך עם פטריות', "Soft buns with mushrooms", 44, 'bao', 14], salads:['פתיחת סלטים', "A table full of small salads", 39, 'meze', 14],
  // from the kitchen
  pargit:['פרגית על הגריל עם פירה', "Grilled chicken thigh with mash", 94, 'steak', 34, { v:1 }], butcher:['נתח קצבים, 250 גרם', "Butcher's cut, 250 g", 132, 'steak', 42], entrecote:['אנטריקוט, 300 גרם', "Entrecote, 300 g", 172, 'steak', 45, { v:2 }], bream:['פילה דניס עם ירקות שורש', "Sea bream fillet, root vegetables", 124, 'fillet', 36], salmon:['סלמון על הפלנצ׳ה', "Salmon from the plancha", 112, 'fillet', 34, { v:1 }], wholefish:['דג שלם בתנור', "Whole fish from the oven", 138, 'fish', 40], risotto:['ריזוטו פטריות', "Mushroom risotto", 84, 'pasta', 30, { v:3 }], gnocchi:['ניוקי בחמאה ומרווה', "Gnocchi, butter, sage", 82, 'pasta', 30, { v:4 }], fishkebab:['קבב דגים ביוגורט', "Fish kebab in yoghurt", 86, 'balls', 30, { v:1 }], calamari:['קלמרי מטוגן', "Fried calamari", 82, 'rings', 26, { v:1 }], shrimp:['שרימפס בחמאה ושום', "Shrimps, butter, garlic", 96, 'shrimp', 28], fishchips:['פיש אנד צ׳יפס', "Fish and chips", 86, 'schnitzel', 34, { v:1 }],
  pomodoro:['ספגטי עגבניות ובזיליקום', "Spaghetti, tomato, basil", 64, 'pasta', 28, { v:0 }], cream:['פטוצ׳יני שמנת פטריות', "Fettuccine, cream, mushrooms", 78, 'pasta', 32, { v:1 }], seapasta:['לינגוויני פירות ים', "Linguine with seafood", 108, 'pasta', 34, { v:2 }], lasagna:['לזניה של שלוש שעות', "Three-hour lasagna", 82, 'lasagna', 36], margherita:['פיצה מרגריטה', "Pizza margherita", 66, 'pizza', 36, { v:0 }], pizolives:['פיצה זיתים ובצל', "Pizza with olives and onion", 72, 'pizza', 36, { v:1 }], pizmush:['פיצה פטריות', "Pizza with mushrooms", 74, 'pizza', 36, { v:2 }], slice:['משולש ביד', "A slice in the hand", 19, 'slice', 12],
  burger:['המבורגר, 220 גרם, עם צ׳יפס', "Burger, 220 g, with chips", 72, 'burger', 40, { v:0 }], cheeseb:['צ׳יזבורגר עם צ׳יפס', "Cheeseburger with chips", 78, 'burger', 42, { v:1 }], doubleb:['כפול, למי שאין פגישה אחרי', "Double, for people without a meeting afterwards", 96, 'burger', 50, { v:2 }], veganb:['המבורגר טבעוני', "Vegan burger", 74, 'burger', 36, { v:3 }], fries:['צ׳יפס', "Chips", 28, 'fries', 10], onion:['טבעות בצל', "Onion rings", 32, 'rings', 10, { v:0 }], wings:['כנפיים ברוטב חריף', "Wings in hot sauce", 58, 'balls', 24, { v:3 }], nachos:['נאצ׳וס עם גבינה', "Nachos with cheese", 48, 'nachos', 16],
  kebab:['שיפודי קבב', "Kebab skewers", 78, 'skewers', 34, { v:0 }], skewers:['שיפודי פרגית', "Chicken skewers", 84, 'skewers', 34, { v:1 }], schnitzel:['שניצל עם צ׳יפס', "Schnitzel with chips", 74, 'schnitzel', 36, { v:0 }],
  padthai:['פאד תאי', "Pad thai", 68, 'noodles', 32], ramen:['ראמן עם ביצה רכה', "Ramen with a soft egg", 66, 'ramen', 34], curry:['קארי ירוק ואורז', "Green curry and rice", 72, 'curry', 34], sushi:['סושי, שמונה יחידות', "Sushi, eight pieces", 78, 'sushi', 30],
  sabich:['סביח בפיתה', "Sabich in a pita", 34, 'pitaf', 28, { v:1 }], schpita:['שניצל בחלה', "Schnitzel in challah", 48, 'challah', 32], toast:['טוסט גבינה צהובה', "Toasted cheese sandwich", 38, 'toast', 20, { v:0 }], falpita:['פלאפל בפיתה, עם הכול', "Falafel in a pita, with everything", 25, 'pitaf', 28, { v:0 }], falhalf:['חצי מנה', "Half a portion", 17, 'pitaf', 15, { v:2 }], falplate:['צלחת פלאפל', "Plate of falafel", 44, 'balls', 30, { v:0 }], falfive:['חמישה כדורים', "Five balls", 18, 'balls', 12, { v:2 }],
  hummus:['חומוס גרגרים', "Hummus with chickpeas", 38, 'hummus', 32, { v:0 }], hummusful:['חומוס, פול וביצה', "Hummus, broad beans, egg", 43, 'hummus', 36, { v:1 }], masabacha:['מסבחה חמה', "Warm masabacha", 42, 'hummus', 34, { v:2 }], hummushr:['חומוס פטריות', "Hummus with mushrooms", 46, 'hummus', 36, { v:3 }], pita:['עוד פיתה', "One more pita", 4, 'pitas', 5],
  shpita:['שווארמה בפיתה', "Shawarma in a pita", 46, 'pitaf', 34, { v:3 }], laffa:['שווארמה בלאפה', "Shawarma in a laffa", 58, 'laffa', 44], shplate:['צלחת שווארמה', "Plate of shawarma", 74, 'shawarma', 44],
  breakfast:['ארוחת בוקר, גם בערב', "Breakfast, in the evening too", 78, 'breakfast', 36], shakshuka:['שקשוקה וסלט קטן', "Shakshuka and a small salad", 62, 'shakshuka', 34], sandwich:['כריך טונה בלחם מחמצת', "Tuna sandwich on sourdough", 48, 'toast', 24, { v:1 }], quiche:['קיש בצל וסלט', "Onion quiche and salad", 54, 'quiche', 24], greens:['סלט בולגרית וחמוציות', "Salad, white cheese, cranberries", 58, 'greens', 20, { v:0 }], chopped:['סלט ישראלי קצוץ', "Chopped Israeli salad", 36, 'chopped', 14], granola:['גרנולה, יוגורט ופירות', "Granola, yoghurt, fruit", 46, 'acai', 20, { v:1 }], acai:['קערת אסאי', "Açaí bowl", 52, 'acai', 22, { v:0 }],
  croissant:['קרואסון חמאה', "Butter croissant", 17, 'pastry', 12, { v:0 }], almond:['קרואסון שקדים', "Almond croissant", 23, 'pastry', 14, { v:1 }], cinnamon:['שבלול קינמון', "Cinnamon roll", 21, 'pastry', 14, { v:2 }], burekas:['בורקס גבינה', "Cheese burekas", 18, 'pastry', 14, { v:3 }],
  cheeses:['קרש גבינות', "Cheese board", 88, 'board', 22, { v:0 }], meats:['קרש נקניקים', "Cold cuts", 86, 'board', 24, { v:1 }], antipasti:['אנטיפסטי', "Antipasti", 52, 'meze', 16],
  // sweet
  malabi:['מלבי עם סירופ ורדים', "Malabi with rose syrup", 34, 'malabi', 10], cheesecake:['עוגת גבינה', "Cheesecake", 42, 'cake', 14, { v:0 }], choco:['עוגת שוקולד חמה', "Warm chocolate cake", 48, 'cake', 14, { v:1 }], tiramisu:['טירמיסו', "Tiramisu", 46, 'cake', 14, { v:2 }], knafeh:['כנאפה', "Knafeh", 52, 'knafeh', 16], baklava:['בקלאווה', "Baklava", 26, 'baklava', 10], waffle:['וופל בלגי', "Belgian waffle", 52, 'waffle', 16], gelato:['גלידה, שני כדורים', "Ice cream, two scoops", 28, 'gelato', 10, { v:0 }], gelato3:['גלידה, שלושה כדורים', "Ice cream, three scoops", 34, 'gelato', 13, { v:1 }], sorbet:['סורבה מנגו', "Mango sorbet", 26, 'gelato', 9, { v:2 }], mochi:['מוצ׳י', "Mochi", 28, 'mochi', 8],
  // to drink
  water:['מים מהברז', "Tap water", 0, 'water', 4], soda:['סודה', "Soda water", 14, 'glass', 4, { v:0 }], cola:['קוקה־קולה', "Coca-Cola", 15, 'glass', 6, { v:1 }], lemonade:['לימונדה עם נענע', "Lemonade with mint", 19, 'glass', 7, { v:2 }], juice:['מיץ תפוזים סחוט', "Fresh orange juice", 23, 'glass', 9, { v:3 }], carrot:['גזר וג׳ינג׳ר', "Carrot and ginger", 24, 'glass', 9, { v:4 }], shake:['שייק פירות', "Fruit shake", 28, 'glass', 12, { v:5 }], milkshake:['מילקשייק וניל', "Vanilla milkshake", 32, 'glass', 12, { v:6 }], icecoffee:['קפה קר', "Iced coffee", 22, 'glass', 8, { v:7, up:1 }],
  hafuch:['הפוך', "Cappuccino", 16, 'cup', 8, { v:0, up:1 }], espresso:['אספרסו', "Espresso", 11, 'cup', 6, { v:1, up:1 }], black:['קפה שחור', "Black coffee", 10, 'cup', 6, { v:2, up:1 }], tea:['תה עם נענע', "Tea with mint", 14, 'cup', 6, { v:3 }], greentea:['תה ירוק', "Green tea", 14, 'cup', 6, { v:4 }],
  beer:['חצי ליטר גולדסטאר מהחבית', "Half a litre of Goldstar on tap", 35, 'beer', 6, { v:0, alc:.13 }], beer3:['שליש גולדסטאר', "A third of Goldstar", 28, 'beer', 4, { v:1, alc:.09 }], arak:['ערק עלית עם קרח', "Elite Arak on ice", 26, 'arak', 3, { alc:.17 }], shot:['צ׳ייסר', "A chaser", 24, 'shot', 1, { alc:.15 }], red:['כוס יין אדום', "Glass of red", 48, 'wine', 4, { v:0, alc:.13 }], white:['כוס יין לבן', "Glass of white", 46, 'wine', 4, { v:1, alc:.13 }], orange:['כוס יין כתום', "Glass of orange wine", 52, 'wine', 4, { v:2, alc:.13 }], bubbles:['כוס יין מבעבע', "Glass of sparkling wine", 52, 'wine', 4, { v:3, alc:.12 }], cocktail:['קוקטייל הבית', "House cocktail", 54, 'cocktail', 4, { v:0, alc:.17 }], bitter:['קוקטייל מריר עם תפוז', "Bitter cocktail with orange", 56, 'cocktail', 4, { v:1, alc:.19 }], mocktail:['קוקטייל בלי אלכוהול', "Cocktail without alcohol", 38, 'cocktail', 6, { v:2 }], sake:['סאקה חם', "Warm sake", 32, 'shot', 3, { v:2, alc:.12 }], limoncello:['לימונצ׳לו', "Limoncello", 26, 'shot', 1, { v:1, alc:.13 }],
};
const T = { start:['להתחלה','To begin with'], main:['מהמטבח','From the kitchen'], sweet:['לסיום','To finish'], drink:['לשתות','To drink'], more:['ליד','On the side'], glass:['בכוס','By the glass'], hot:['חם','Hot'], cold:['קר','Cold'], bite:['לנשנש','Something to nibble'] };
/** what is on the menu, by kind of kitchen (KINDS in shops.js): [heading, dishes ...]; the first dish of a list is what the waiter recommends */
export const MENU = {
  rest:[[T.start,'cauli','bread','tomato','ceviche','aubergine'],[T.main,'bream','pargit','butcher','risotto','gnocchi'],[T.sweet,'malabi','choco','cheesecake'],[T.drink,'white','red','beer','arak','lemonade','water','espresso']],
  italian:[[T.start,'focaccia','caprese','carpaccio'],[T.main,'cream','pomodoro','lasagna','seapasta','margherita'],[T.sweet,'tiramisu','gelato'],[T.drink,'red','white','limoncello','lemonade','water','espresso']],
  pizza:[[T.main,'margherita','pizolives','pizmush','slice'],[T.more,'greens','focaccia'],[T.drink,'beer','cola','lemonade','soda','water']],
  burger:[[T.main,'burger','cheeseb','doubleb','veganb'],[T.more,'fries','onion','wings'],[T.drink,'beer','milkshake','cola','soda','water']],
  grill:[[T.start,'salads','hummus','chopped'],[T.main,'skewers','kebab','entrecote','schnitzel','fries'],[T.sweet,'baklava','malabi'],[T.drink,'arak','beer','lemonade','cola','water','black']],
  fish:[[T.start,'ikra','ceviche','chopped'],[T.main,'wholefish','bream','salmon','fishkebab','calamari','shrimp','fishchips'],[T.sweet,'malabi','cheesecake'],[T.drink,'white','arak','beer','lemonade','water','black']],
  asian:[[T.start,'gyoza','edamame','bao'],[T.main,'ramen','padthai','curry','sushi'],[T.sweet,'mochi'],[T.drink,'beer','sake','greentea','lemonade','soda','water']],
  street:[[T.main,'schpita','sabich','toast'],[T.more,'fries','chopped'],[T.drink,'beer3','cola','lemonade','water']],
  falafel:[[T.main,'falpita','falhalf','falplate','sabich'],[T.more,'fries','chopped','pita'],[T.drink,'cola','lemonade','soda','water','black']],
  hummus:[[T.main,'hummus','masabacha','hummusful','hummushr'],[T.more,'falfive','chopped','pita'],[T.sweet,'malabi'],[T.drink,'lemonade','cola','soda','water','black']],
  shawarma:[[T.main,'laffa','shpita','shplate'],[T.more,'fries','chopped','olives'],[T.drink,'cola','beer3','lemonade','water']],
  cafe:[[T.main,'breakfast','shakshuka','sandwich','quiche','greens'],[T.sweet,'cheesecake','almond','croissant','choco'],[T.hot,'hafuch','espresso','black','tea'],[T.cold,'icecoffee','juice','lemonade','water']],
  bakery:[[T.main,'croissant','burekas','cinnamon','almond','sandwich'],[T.sweet,'cheesecake','choco'],[T.drink,'hafuch','espresso','tea','juice','water']],
  sweet:[[T.sweet,'waffle','knafeh','choco','cheesecake','malabi'],[T.drink,'hafuch','espresso','tea','icecoffee','water']],
  gelato:[[T.sweet,'gelato','gelato3','sorbet','waffle'],[T.drink,'espresso','icecoffee','soda','water']],
  juice:[[T.drink,'juice','carrot','shake','lemonade','water'],[T.more,'acai','granola']],
  deli:[[T.start,'cheeses','antipasti','olives'],[T.main,'sandwich','greens','quiche'],[T.drink,'red','white','lemonade','espresso','water']],
  bar:[[T.drink,'beer','beer3','arak','shot','cocktail','bitter','mocktail','soda','water'],[T.bite,'fries','nachos','wings','olives']],
  wine:[[T.glass,'red','white','orange','bubbles','mocktail','water'],[T.bite,'cheeses','meats','olives','nuts','focaccia'],[T.sweet,'cheesecake','choco']],
};
/** in one press at the window: what one takes along, by kind; the thing in the hand, price and health come from GOODS in mall.js */
export const TOGO = { cafe:'cafe', bakery:'bakery', falafel:'falafel', shawarma:'shawarma', street:'schnitzel', juice:'juice', gelato:'icecream', kiosk:'kiosk', pizza:'pizza', sweet:'donuts', hummus:'hummus', burger:'burger', deli:'bread' };

/** short texts on the screen */
export const TX = {
  ask:{ he:'לבקש שולחן', en:'Ask for a table' }, seat:{ he:'לשבת', en:'Take a seat' }, togo:{ he:'לקחת: ', en:'To go: ' }, up:{ he:'לקום', en:'Get up' }, bite:{ he:'ביס', en:'Eat' }, sip:{ he:'לגימה', en:'Drink' }, menu:{ he:'תפריט', en:'Menu' }, call:{ he:'לקרוא למלצר', en:'Call the waiter' }, bill:{ he:'חשבון', en:'The bill' }, talk:{ he:'לשולחן ליד', en:'The next table' }, plate:{ he:'עוד', en:'More' }, order:{ he:'להזמין', en:'Order' }, close:{ he:'לסגור', en:'Close' }, sum:{ he:'סך הכול', en:'Total' }, less:{ he:'פחות', en:'Less' }, comes:{ he:'בדרך מהמטבח', en:'On its way from the kitchen' },
  note:{ he:'תפריט כמו שמקובל במקומות כאלה. לא התפריט של המקום הזה.', en:'What such places usually serve. Not the menu of this very place.' }, lunch:{ he:'עסקית עד חמש: ראשונה כלולה עם העיקרית', en:'Business lunch until five: a starter comes with the main' },
  full:{ he:'אין שולחן פנוי. מה עושים?', en:'No free table. What now?' }, w_bar:{ he:'לחכות ליד הבר', en:'Wait at the bar' }, w_slip:{ he:'לדחוף שטר למארח', en:'Slip the host a note' }, w_book:{ he:'להזמין לשעה אחרת', en:'Book for later' }, w_go:{ he:'לוותר', en:'Leave it' }, w_other:{ he:'להצטרף לשולחן של אחרים', en:'Join somebody else’s table' },
  waiting:{ he:'מחכים לשולחן', en:'Waiting for a table' }, minutes:{ he:'דק׳', en:'min' }, barsip:{ he:'משהו לשתות בינתיים', en:'Something to drink meanwhile' },
  phone:{ he:'שולחנות', en:'Tables' }, phonesub:{ he:'הזמנת מקום במסעדות בסביבה', en:'Book a table around here' }, people:{ he:'לכמה?', en:'For how many?' }, when:{ he:'מתי?', en:'When?' }, none:{ he:'אין פה מסעדות. זה קורה. לא הרבה.', en:'No restaurants here. It happens. Not often.' }, today:{ he:'היום', en:'today' }, tomorrow:{ he:'מחר', en:'tomorrow' }, booked:{ he:'שמור לך שולחן: ', en:'A table is yours: ' }, mine:{ he:'ההזמנות שלי', en:'My bookings' }, cancel:{ he:'לבטל את ההזמנה', en:'Cancel this booking' }, cancelled:{ he:'בוטל. מישהו עכשיו מאושר.', en:'Cancelled. Somebody is very happy now.' }, late:{ he:'השולחן לא חיכה: ', en:'The table did not wait: ' }, near:{ he:'השולחן מחכה לך: ', en:'Your table is ready: ' }, way:{ he:'להראות את הדרך', en:'Show me the way' }, nofree:{ he:'אין מקום', en:'Nothing free' },
  billhead:{ he:'חשבון', en:'Bill' }, tipq:{ he:'השירות לא כלול', en:'Service is not included' }, tip:{ he:'טיפ', en:'Tip' }, pay:{ he:'לשלם', en:'Pay' }, notip:{ he:'בלי טיפ', en:'No tip' }, paid:{ he:'שולם', en:'Paid' }, short:{ he:'אין מספיק כסף. הכיור במטבח פנוי.', en:'Not enough money. The sink in the kitchen is free.' }, wash:{ he:'לשטוף כלים', en:'Wash the dishes' }, washed:{ he:'שטפת מאה וארבע צלחות. החשבון סגור.', en:'You washed a hundred and four plates. The bill is settled.' }, unpaid:{ he:'החשבון עוד לא שולם. עוד צעד וזה בריחה.', en:'The bill is not paid yet. One more step and you are running.' }, settle:{ he:'לשלם למלצר, עם התנצלות', en:'Pay the waiter, with an apology' }, owe:{ he:'החוב במסעדה', en:'What you owe' }, split:{ he:'חצי חצי עם שקד', en:'Fifty-fifty with Shaked' }, included:{ he:'כלול בעסקית', en:'part of the lunch' },
  p_back:{ he:'להחזיר למטבח', en:'Send it back' }, p_moan:{ he:'להתלונן על ההמתנה', en:'Complain about the wait' }, p_share:{ he:'להציע לשולחן ליד', en:'Offer some to the next table' }, choose:{ he:'לבחור', en:'Choose' }, metres:{ he:' מ׳', en:' m' }, w_come:{ he:'רגע, כבר באים', en:'One moment, somebody is coming' }, w_hi:{ he:'למלצר', en:'To the waiter' }, w_rec:{ he:'מה מומלץ?', en:'What do you recommend?' }, w_shift:{ he:'איך המשמרת?', en:"How's the shift?" }, w_call:{ he:'לקרוא למלצר', en:'Call the waiter' }, w_door:{ he:'להזמין מקום לאחר כך', en:'Book for later' }, w_table:{ he:'השולחן מתפנה', en:'The table is getting ready' }, treat:{ he:'הכול עליי, שקד', en:'All on me, Shaked' }, f_call:{ he:'לקרוא לשקד', en:'Call Shaked over' }, f_way:{ he:'שקד בדרך', en:'Shaked is on the way' }, sitdown:{ he:'השולחן מחכה: לשבת', en:'The table is waiting: sit down' }, alone:{ he:'אין אף אחד בשולחן ליד', en:'Nobody at the next table' }, run:{ he:'להמשיך לרוץ', en:'Keep running' }, next:{ he:'השולחן ליד', en:'The next table' }, p_praise:{ he:'מחמאה לשף', en:'Praise the chef' }, p_photo:{ he:'לצלם את האוכל', en:'Take a picture of the food' }, p_bag:{ he:'לארוז את מה שנשאר', en:'Have the rest packed' },
  n_hi:{ he:'מה טוב פה?', en:"What's good here?" }, n_taste:{ he:'אפשר לטעום?', en:'May I taste that?' }, n_cheers:{ he:'לחיים!', en:'Cheers!' }, n_pol:{ he:'אז... מה אומרים על המצב?', en:'So... what do you say about the situation?' }, a_yes:{ he:'להסכים', en:'Agree' }, a_no:{ he:'להתווכח', en:'Argue' }, a_food:{ he:'להחזיר את השיחה לאוכל', en:'Turn the talk back to the food' },
  drunk:{ he:'הראש מסתובב. לאט, לאט.', en:'Your head is spinning. Slowly, slowly.' }, sober:{ he:'העולם שוב עומד במקום.', en:'The world stands still again.' }, enough:{ he:'מספיק לשתות להערב', en:'That was enough for tonight' }, packed:{ he:'ארוז. מחר זה יהיה עוד יותר טעים.', en:'Packed. It will taste even better tomorrow.' }, photoed:{ he:'צולם. האוכל בינתיים התקרר.', en:'Photographed. The food got cold meanwhile.' }, shut:{ he:'המקום סגור עכשיו', en:'Closed at the moment' }, poor:{ he:'חסר כסף', en:'Not enough money' }, friend:{ he:'שקד', en:'Shaked' }, host:{ he:'המארחת', en:'The host' }, waiter:{ he:'המלצר', en:'The waiter' }, line:{ he:'על הקו', en:'On the line' },
};

/** spoken lines, format of docs/DIALOGUE.md. The guest (the player) is addressed without gender */
export const LINES = {
  // ------------------------------------------------------------ at the door
  eat_free: [
    ['efr_01', 'ערב טוב! שולחן? יש בדיוק אחד. לשבת מהר, לפני שמישהו רואה.', "Good evening! A table? There's exactly one. Sit down fast, before anybody sees.", { mood:.2 }],
    ['efr_02', 'בחוץ או בפנים? ... בפנים מלא. אז בחוץ.', "Outside or inside? ... Inside is full. So, outside.", { mood:.1 }],
    ['efr_03', 'ברוכים הבאים! איפה שנוח, חוץ מאיפה ששמור.', "Welcome! Wherever you like, except where it's reserved.", { mood:.1 }],
    ['efr_04', 'יש מקום! לא לספר לאף אחד, יעשו מזה כתבה.', "There's room! Don't tell anyone, they'll write an article about it.", { mood:.2 }],
    ['efr_05', 'השולחן הזה התפנה ברגע זה. הכיסא עוד חם.', "That table opened up this very second. The chair's still warm.", { mood:.1 }],
  ],
  eat_full: [
    ['efu_01', 'יש הזמנה? ... אין הזמנה. ... יש סבלנות?', "Do we have a booking? ... No booking. ... Do we have patience?", { mood:.2 }],
    ['efu_02', 'הכול מלא. ארבעים דקות. ... ארבעים דקות של מסעדה.', "We're full. Forty minutes. ... Forty restaurant minutes.", { mood:.2 }],
    ['efu_03', 'השולחן ההוא? שמור. ... וההוא? גם. ... הכיסא הזה? הכיסא הזה שלי.', "That table? Reserved. ... That one? Reserved too. ... This chair? This chair's mine.", { mood:.3 }],
    ['efu_04', 'כל העיר פה הערב. חצי מהם אמרו שהם לא יוצאים.', "The whole city's here tonight. Half of them said they weren't going out.", { mood:.2 }],
    ['efu_05', 'אפשר לחכות על הבר. הבר שמח. השולחנות פחות.', "You can wait at the bar. The bar's happy. The tables, less so.", { mood:.1 }],
  ],
  eat_shut: [
    ['esh_01', 'המטבח סגור. השף כבר עם פיג׳מה.', "The kitchen's closed. The chef's already in pyjamas.", { mood:.2 }],
    ['esh_02', 'סגרנו. אפשר מחר, באותו חיוך.', "We're closed. Come tomorrow, same smile.", { mood:.1 }],
  ],
  eat_slip_yes: [
    ['esy_01', 'אהה. ... עכשיו שאני {חושב|חושבת} על זה, דווקא בוטלה הזמנה.', "Aha. ... Now that I think of it, somebody did cancel.", { mood:.1 }],
    ['esy_02', 'ששש. אחריי. כאילו תמיד היה פה מקום.', "Shhh. After me. As if there'd always been a table here.", { mood:.1 }],
    ['esy_03', 'אה, משפחה! למה לא אומרים? בטח שיש שולחן.', "Ah, family! Why didn't anybody say so? Of course there's a table.", { mood:.2 }],
  ],
  eat_slip_no: [
    ['esn_01', 'חמישים שקל? בעיר הזאת? זה לחם וחמאה.', "Fifty shekels? In this city? That's bread and butter.", { mood:.3 }],
    ['esn_02', 'זה יפה, אבל לא. ... זה הולך לקופת הטיפים. תודה מכולם.', "That's sweet, but no. ... It goes into the tip jar. Everybody says thanks.", { mood:.2 }],
    ['esn_03', 'השולחן לא זז בשביל כסף. ... הוא מוברג לרצפה.', "The table doesn't move for money. ... It's screwed to the floor.", { mood:.1 }],
  ],
  eat_ready: [
    ['erd_01', 'השולחן מוכן! איזו סבלנות. צריך ללמד את זה בבית ספר לנהיגה.', "Your table's ready! Such patience. They should teach that in driving school.", { mood:.1 }],
    ['erd_02', 'בבקשה, השולחן פנוי. הם נפרדו. ... מהשולחן.', "Here we are, the table's free. They broke up. ... With the table.", { mood:.1 }],
  ],
  eat_booked: [
    ['ebk_01', 'יש הזמנה! רואים? תכנון. ככה בונים מדינה. בבקשה.', "A booking! See? Planning. That's how you build a country. This way.", { mood:.1 }],
    ['ebk_02', 'השם על הרשימה. עם כוכבית. אין לי מושג למה כוכבית.', "The name's on the list. With a star. No idea why there's a star.", { mood:.1 }],
  ],
  eat_late: [
    ['elt_01', 'ההזמנה הייתה מזמן. השולחן כבר התחתן.', "That booking was ages ago. The table got married since.", { mood:.3 }],
    ['elt_02', 'איחור של שעה? פה קוראים לזה אתמול.', "An hour late? Around here we call that yesterday.", { mood:.3 }],
  ],
  eat_phone: [
    ['eph_01', 'מסעדה, ערב טוב, רגע. ... כן. ... רגע. ... כן?', "Restaurant, good evening, hold on. ... Yes. ... Hold on. ... Yes?", { mood:.2 }],
    ['eph_02', 'רשמתי! לבוא בזמן. רבע שעה, ואנחנו נותנים את השולחן לצלם אוכל.', "Got it! Come on time. Fifteen minutes, and the table goes to a food photographer.", { mood:.2 }],
    ['eph_03', 'יש! ליד המזגן, ליד השירותים, או ליד שניהם?', "We do! Next to the air conditioner, next to the toilets, or next to both?", { mood:.1 }],
  ],
  eat_phone_no: [
    ['epn_01', 'באותה שעה? מלא. ... גם בשעה שאחרי. ... גם אנחנו לא מבינים איך.', "At that time? Full. ... The hour after, too. ... We don't understand it either.", { mood:.2 }],
  ],
  // ------------------------------------------------------------ the waiter
  wt_menu: [
    ['wmn_01', 'תפריט! והמים עליי. כל השאר לא.', "The menu! And the water's on me. The rest isn't.", { mood:.1 }],
    ['wmn_02', 'פעם ראשונה פה? אז הקונספט: מזמינים, אוכלים, משלמים.', "First time here? So, the concept: you order, you eat, you pay.", { mood:.1 }],
    ['wmn_03', 'הכול למרכז השולחן. גם כשיושבים לבד.', "Everything's for sharing. Even if you're alone.", { mood:.1 }],
    ['wmn_04', 'הספיישלים נגמרו. ... אז התפריט הוא הספיישל.', "The specials are gone. ... So the menu is the special.", { mood:.2 }],
    ['wmn_05', 'היי! בערב {אני מלצר|אני מלצרית}. ... בבוקר {אני סטודנט|אני סטודנטית}. ... בצהריים {אני ישן|אני ישנה}.', "Hi! In the evening I'm a waiter. ... In the morning I'm a student. ... At noon I'm asleep.", { mood:.1 }],
  ],
  wt_order: [
    ['wor_01', 'בחירה מצוינת. גם אני הייתי {לוקח|לוקחת}, אם היו נותנים לי לשבת.', "Excellent choice. I'd have that too, if they ever let me sit.", { mood:.1 }],
    ['wor_02', 'רשמתי. ... לא רשמתי. {אני זוכר|אני זוכרת}. ... נראה לי.', "I wrote that down. ... I didn't. I'll remember. ... I think.", { mood:.2 }],
    ['wor_03', 'יוצא תוך עשר דקות. עשר דקות של מטבח, לא של שעון.', "Out in ten minutes. Kitchen minutes, not clock minutes.", { mood:.1 }],
    ['wor_04', 'רק זה? ... יופי. רק זה. גם הארנק אומר תודה.', "Just that? ... Lovely. Just that. The wallet says thanks too.", { mood:.1 }],
  ],
  wt_drink: [
    ['wdr_01', 'השתייה! זהירות, השולחן מתנדנד. זה מהמדרכה.', "Drinks! Careful, the table wobbles. That's the pavement's fault.", { mood:.1 }],
    ['wdr_02', 'קר קר קר. כמו שצריך.', "Cold, cold, cold. The way it should be.", { mood:.1 }],
  ],
  wt_food: [
    ['wfd_01', 'הצלחת לוהטת, לא לגעת! ... כולם נוגעים.', "The plate's burning hot, don't touch! ... Everybody touches it.", { mood:.1 }],
    ['wfd_02', 'השף אומר שזה לא חריף. ... השף בוכה עכשיו במטבח.', "The chef says it isn't spicy. ... The chef's crying in the kitchen right now.", { mood:.1 }],
    ['wfd_03', 'בתיאבון! עוד משהו? לחם? לימון? עצה?', "Enjoy! Anything else? Bread? Lemon? Advice?", { mood:.1 }],
    ['wfd_04', 'הנה. חם, טרי, ובדיוק כמו בתמונה. כמעט.', "Here. Hot, fresh and just like the picture. Nearly.", { mood:.1 }],
  ],
  wt_check: [
    ['wck_01', 'הכול טעים? ... {אני תמיד שואל|אני תמיד שואלת} כשהפה מלא. זה בכוונה.', "Everything good? ... I always ask when the mouth's full. It's on purpose.", { mood:.1 }],
    ['wck_02', 'נשאר מקום לקינוח? לקינוח תמיד יש מקום. זה מדע.', "Any room for dessert? There's always room for dessert. That's science.", { mood:.1 }],
  ],
  wt_water: [
    ['wwt_01', '{אני מביא|אני מביאה} מים. הרבה מים. ואולי קפה.', "I'm bringing water. Lots of water. And maybe coffee.", { mood:.2 }],
    ['wwt_02', 'עוד אחד? ... הבר אומר כן, {אני אומר|אני אומרת} פיתה.', "Another one? ... The bar says yes, I say pita.", { mood:.2 }],
  ],
  wt_sorry: [
    ['wsr_01', 'סליחה על זה! מחליפים. בלי שאלות, בלי טפסים.', "Sorry about that! We'll replace it. No questions, no forms.", { mood:.2 }],
    ['wsr_02', 'קר? ... טוב, לחמם. השף יגיד משהו, אבל רק לי.', "It's cold? ... Right, I'll have it heated. The chef will say something, but only to me.", { mood:.3 }],
    ['wsr_03', 'שערה?! ... השף קירח. ... נחליף, ואז אפתח חקירה.', "A hair?! ... The chef's bald. ... We'll replace it, and then I'll open an inquiry.", { mood:.3 }],
  ],
  wt_wait: [
    ['wwa_01', 'המטבח מתנצל. {אני מתנצל|אני מתנצלת}. גם התנור מתנצל. הנה זיתים.', "The kitchen's sorry. I'm sorry. The oven's sorry too. Here are some olives.", { mood:.3 }],
    ['wwa_02', 'עוד שתי דקות! ... כן, אמרתי את זה גם קודם. הייתה לי אמונה.', "Two more minutes! ... Yes, I said that before. I had faith.", { mood:.3 }],
  ],
  wt_refuse: [
    ['wrf_01', 'להחזיר? ... הצלחת ריקה.', "Send it back? ... The plate's empty.", { mood:.4 }],
    ['wrf_02', 'עוד פעם? השף כבר מסתכל מהחלון.', "Again? The chef's already looking out of the window.", { mood:.5 }],
  ],
  wt_praise: [
    ['wpr_01', '{אני מוסר|אני מוסרת}! השף יבכה. ... הוא גם ככה בוכה, מהבצל.', "I'll pass it on! The chef will cry. ... He's crying anyway, it's the onions.", { mood:.1 }],
    ['wpr_02', 'מילה טובה? פה? ... רגע, {אני מצלם|אני מצלמת}.', "A kind word? Here? ... Hold on, I'm filming this.", { mood:.1 }],
  ],
  wt_spill: [
    ['wsp_01', 'לא נורא! השולחן הזה שתה כבר יותר ממני.', "Never mind! This table's had more to drink than I ever have.", { mood:.2 }],
    ['wsp_02', 'מפיות! הרבה מפיות! ... לא קרה כלום. קרה, אבל לא נורא.', "Napkins! Lots of napkins! ... Nothing happened. It did, but never mind.", { mood:.3 }],
  ],
  wt_rec: [
    ['wrc_01', 'מה הכי טוב? מה שהשולחן ליד לא מפסיק לצלם.', "What's best? Whatever the next table can't stop photographing.", { mood:.1 }],
    ['wrc_02', '{אני אוכל|אני אוכלת} פה כל יום. ... את מה שחוזר מהשולחנות.', "I eat here every day. ... Whatever comes back from the tables.", { mood:.1 }],
    ['wrc_03', 'הכול טרי. חוץ מהבדיחות של השף.', "Everything's fresh. Except the chef's jokes.", { mood:.1 }],
    ['wrc_04', '{אני ממליץ|אני ממליצה} על הראשון בתפריט. לשאר עוד לא הגעתי.', "I recommend the first one on the menu. I haven't got to the rest yet.", { mood:.1 }],
    ['wrc_05', 'יש מנה אחת שאנשים בוכים ממנה. ... בעיקר מהמחיר.', "There's one dish that makes people cry. ... Mostly the price.", { mood:.1 }],
  ],
  wt_shift: [
    ['wsf_01', 'ביום {אני שחקן|אני שחקנית}. בערב {אני משחק מלצר|אני משחקת מלצרית}. פה לפחות יש קהל.', "By day I'm an actor. In the evening I play a waiter. Here at least there's an audience.", { mood:.1 }],
    ['wsf_02', 'שתים־עשרה שעות על הרגליים. הרגליים כבר לקחו עורך דין.', "Twelve hours on my feet. My feet have hired a lawyer.", { mood:.3 }],
    ['wsf_03', 'הטיפים הולכים לשכירות. השכירות הולכת לבעל הבית. בעל הבית אוכל פה. ... בלי טיפ.', "The tips go to the rent. The rent goes to the landlord. The landlord eats here. ... No tip.", { mood:.3 }],
    ['wsf_04', 'אתמול ישבו פה בדייט ראשון. עד הקינוח כבר חילקו רכוש.', "There was a first date here yesterday. By dessert they were dividing the furniture.", { mood:.1 }],
    ['wsf_05', '{אני לומד|אני לומדת} פסיכולוגיה. כל שולחן פה זה תואר שני.', "I'm studying psychology. Every table here is a master's degree.", { mood:.1 }],
    ['wsf_06', 'בשבת בערב חצי באים עם דגל. החצי השני עם דעה. ... בעצם לכולם יש דעה.', "On Saturday nights half of them come with a flag. The other half with an opinion. ... Actually they all have an opinion.", { mood:.2 }],
  ],
  wt_clear: [
    ['wcl_01', 'אפשר לפנות? ... וואו. את זה כבר לא צריך לשטוף.', "May I take that? ... Wow. No need to wash this one.", { mood:.1 }],
    ['wcl_02', 'לפנות? הצלחת מבקשת רחמים.', "Shall I take it? The plate's begging for mercy.", { mood:.1 }],
  ],
  eat_wait: [
    ['ewt_01', 'רגע אחד. השולחן הזה בדיוק קם.', "One moment. That table's just getting up.", { mood:.2 }],
    ['ewt_02', 'דקה. מנגבים, ואז אפשר לשבת.', "One minute. A quick wipe, and then it's free.", { mood:.2 }],
  ],
  eat_when: [
    ['ewn_01', 'היומן פתוח. לאיזו שעה?', "The book's open. What time?", { mood:.1 }],
  ],
  gs_order: [
    ['gso_01', 'לי סלט. בלי בצל, בלי רוטב, ובלי מבטים.', "A salad for me. No onion, no dressing, and no looks.", { mood:.1 }],
    ['gso_02', '{אני לא רעב|אני לא רעבה}. {אני רק טועם|אני רק טועמת} מכולם.', "I'm not hungry. I'll just taste everybody else's.", { mood:.1 }],
    ['gso_03', 'אפשר את זה, בלי הדבר הזה, ועם ההוא במקום?', "Can I have this one, without that thing, and with the other thing instead?", { mood:.2 }],
    ['gso_04', 'חניתי על אדום־לבן. מה הכי מהיר במטבח?', "I'm parked on red and white. What's the fastest thing in the kitchen?", { mood:.4 }],
    ['gso_05', 'קודם מים. אחר כך נחליט. אחר כך נתחרט.', "Water first. Then we'll decide. Then we'll regret it.", { mood:.1 }],
    ['gso_06', '{אני טבעוני|אני טבעונית}. ... עד שמגיע הבשר.', "I'm vegan. ... Until the meat arrives.", { mood:.1 }],
    ['gso_07', 'מה שמומלץ. ... לא, לא את זה.', "Whatever you recommend. ... No, not that one.", { mood:.2 }],
    ['gso_08', 'זה גדול? קטן? אפשר לראות צלחת של מישהו?', "Is it big? Small? Can I see somebody's plate?", { mood:.2 }],
  ],
  gs_wait: [
    ['gst_01', 'הזמנו לפני חצי שעה. ... טוב, חמש דקות. אבל דקות רעבות.', "We ordered half an hour ago. ... All right, five minutes. But hungry ones.", { mood:.4 }],
    ['gst_02', 'כל פעם שהדלת נפתחת הלב שלי קופץ. ... לא, זה לא בשבילנו.', "Every time that door opens my heart jumps. ... No, not for us.", { mood:.3 }],
    ['gst_03', 'הלחם פה בחינם? ... אז למה אכלת אותו?', "Is the bread free here? ... Then why did you eat it?", { mood:.3 }],
  ],
  gs_who: [
    ['gsw_01', 'זה שלי! ... לא, זה שלך. ... נחליף באמצע.', "That's mine! ... No, that's yours. ... We'll swap halfway.", { mood:.1 }],
    ['gsw_02', 'רגע, לא לגעת! צילום. ... עוד אחד. ... טוב, התקרר.', "Wait, nobody touch it! Photo. ... One more. ... Fine, it's cold.", { mood:.1 }],
    ['gsw_03', 'וואו, זה בדיוק כמו בתמונה. ... חצי מהתמונה.', "Wow, it's exactly like the picture. ... Half the picture.", { mood:.2 }],
    ['gsw_04', 'ביס אחד מהצלחת שלך, ו{אני מפסיק|אני מפסיקה}.', "One bite off your plate and I'll stop.", { mood:.1 }],
  ],
  gs_bill: [
    ['gsb_01', 'עליי. נגמר הסיפור.', "On me. End of story.", { mood:.3 }],
    ['gsb_02', 'מאוחר מדי! הכרטיס שלי כבר אצל המלצר!', "Too late! The waiter's already got my card!", { mood:.4 }],
    ['gsb_03', 'חצי חצי? שלוש כוסות יין על השולחן, ואף אחת לא שלי.', "Fifty-fifty? Three glasses of wine on this table, and none of them mine.", { mood:.4 }],
    ['gsb_04', 'נעביר בטלפון. שבעים ושלוש וחצי כל אחד. ... כולל החצי.', "We'll transfer by phone. Seventy-three and a half each. ... Including the half.", { mood:.2 }],
  ],
  gs_billno: [
    ['gsn_01', 'מה פתאום! שילמת בפעם הקודמת!', "No way! You paid last time!", { mood:.4 }],
    ['gsn_02', 'אין סיכוי! {אני נעלב|אני נעלבת} בקלות!', "Not a chance! I'm easily offended!", { mood:.4 }],
    ['gsn_03', 'טוב, אם מתעקשים. ... לא התעקשת מספיק.', "All right, if you insist. ... You could've insisted harder.", { mood:.2 }],
  ],
  gs_bye: [
    ['gsy_01', 'היה טעים. היה יקר. היה תל אביב.', "It was tasty. It was expensive. It was Tel Aviv.", { mood:.1 }],
    ['gsy_02', 'הולכים ברגל? זה רק שעתיים במכונית.', "Shall we walk? It's only two hours by car.", { mood:.1 }],
    ['gsy_03', '{אני מפוצץ|אני מפוצצת}. ... גלידה?', "I'm stuffed. ... Ice cream?", { mood:.1 }],
    ['gsy_04', 'יאללה, קמים. מסתכלים לנו על הכיסאות כבר חצי שעה.', "Come on, up we get. They've been eyeing our chairs for half an hour.", { mood:.2 }],
  ],
  wt_bill: [
    ['wbl_01', 'החשבון. השירות לא כלול. {אני רק אומר|אני רק אומרת}. בחיוך.', "The bill. Service isn't included. I'm just saying. With a smile.", { mood:.1 }],
    ['wbl_02', 'מזומן, כרטיס, או אפליקציה? רק לא בדמעות.', "Cash, card or app? Anything but tears.", { mood:.1 }],
    ['wbl_03', 'הנה. לנשום לפני שפותחים.', "Here. Breathe before you open it.", { mood:.1 }],
  ],
  wt_tip_none: [
    ['wtn_01', 'אפס. ... אפס עגול. ... לא, לא, הכול בסדר.', "Zero. ... A nice round zero. ... No, no, it's fine.", { mood:.6 }],
    ['wtn_02', 'לא נורא. שכר הדירה גם ככה בדיחה.', "Never mind. The rent's a joke anyway.", { mood:.5 }],
  ],
  wt_tip_ok: [
    ['wtk_01', 'תודה רבה! ערב מקסים, ולא לשכוח את המעיל.', "Thank you so much! Lovely evening, and don't forget the coat.", { mood:.1 }],
    ['wtk_02', 'תודה! זה סמסטר. ... טוב, זה רבע מחברת.', "Thanks! That's a semester. ... All right, that's a quarter of a notebook.", { mood:.1 }],
  ],
  wt_tip_big: [
    ['wtb_01', 'וואו. ... רגע, זה בטעות? ... לא משנה, לא לענות!', "Wow. ... Wait, is that a mistake? ... Never mind, don't answer!", { mood:.1 }],
    ['wtb_02', 'מהיום יש פה שולחן קבוע. עם שלט. {אני כותב|אני כותבת} אותו עכשיו.', "From today there's a regular table here. With a sign. I'm writing it now.", { mood:.1 }],
  ],
  wt_dash: [
    ['wds_01', 'הלו! הלו! החשבון! החשבון!!', "Hello! Hello! The bill! The bill!!", { mood:.9, shout:true }],
    ['wds_02', 'יש לי רגליים של מלצר! ככה כל הלילה!', "I've got waiter's legs! I can do this all night!", { mood:.8, shout:true }],
    ['wds_03', 'זה יורד לי מהמשכורת! שמישהו יעצור את זה!', "That comes out of my pay! Somebody stop that!", { mood:.9, shout:true }],
    ['wds_04', 'לפחות את הכוס להחזיר!', "At least give the glass back!", { mood:.7, shout:true }],
  ],
  wt_caught: [
    ['wct_01', 'רגע. ... שנייה. ... אוויר. ... עכשיו החשבון.', "Wait. ... One second. ... Air. ... Now, the bill.", { mood:.5 }],
    ['wct_02', 'נשאר משהו על השולחן. התשלום.', "Something was left on the table. The payment.", { mood:.4 }],
  ],
  wt_lost: [
    ['wls_01', 'לא משנה! ... הצילום מהמצלמה כבר על הקיר!', "Never mind! ... The picture from the camera's already on the wall!", { mood:.7, shout:true }],
    ['wls_02', 'שיהיה לבריאות! ... ושיהיה כאב בטן קטן!', "Good health to you! ... And a small stomach ache!", { mood:.7, shout:true }],
  ],
  wt_known: [
    ['wkn_01', 'אה. ... הפנים האלה תלויות אצלנו ליד הקופה. קודם החוב.', "Ah. ... That face hangs next to our till. First, the debt.", { mood:.5 }],
  ],
  wt_wash: [
    ['wwh_01', 'אין כסף? אין בעיה. הכיור שם, הכפפות שם, המוזיקה שלי.', "No money? No problem. The sink's there, the gloves are there, the music's mine.", { mood:.2 }],
  ],
  togo: [
    ['tgo_01', 'לדרך! המכסה סתם, הוא תמיד נפתח.', "To go! The lid's just for show, it always opens.", { mood:.1 }],
    ['tgo_02', 'חם, זהירות. ... אמרתי זהירות.', "Hot, careful. ... I said careful.", { mood:.1 }],
    ['tgo_03', 'שם על הכוס? לא שמעתי, אז כתבתי משהו יפה.', "A name for the cup? I didn't catch it, so I wrote something nice.", { mood:.1 }],
    ['tgo_04', 'שיהיה לבריאות! מפיות שם, עצות פה.', "Enjoy! Napkins over there, advice over here.", { mood:.1 }],
  ],
  // ------------------------------------------------------------ the next table
  nb_good: [
    ['ngd_01', 'את הכרובית. כולם מזמינים את הכרובית. אף אחד לא זוכר למה.', "The cauliflower. Everybody orders the cauliflower. Nobody remembers why.", { mood:.1 }],
    ['ngd_02', 'תלוי. {אני אוכל|אני אוכלת} פה אחת עשרה שנה ועוד לא היה לי טעים. ... המקום קרוב לבית.', "Depends. I've been eating here for eleven years and it's never been good. ... It's close to home.", { mood:.2 }],
    ['ngd_03', 'הכול טוב פה, חוץ מהמחיר ומהכיסאות.', "Everything's good here except the price and the chairs.", { mood:.1 }],
    ['ngd_04', 'מה שיש לי בצלחת. ... לא, לא מהצלחת שלי!', "What's on my plate. ... No, not from my plate!", { mood:.2 }],
  ],
  nb_taste: [
    ['nts_01', 'בטח, בטח. ... לא את הביס הזה. ... טוב, גם את הביס הזה.', "Sure, sure. ... Not that bite. ... All right, that bite too.", { mood:.2 }],
    ['nts_02', 'קחו, קחו. אמא שלי חינכה אותי. בצער.', "Take it, take it. My mother raised me well. Sadly.", { mood:.1 }],
  ],
  nb_tasteno: [
    ['ntx_01', 'צ׳יפס לא חולקים. סלט, בבקשה, כמה שבא.', "Chips aren't shared. Salad, please, as much as you like.", { mood:.3 }],
    ['ntx_02', 'התור היה ארבעים דקות. הביס הזה שלי.', "The queue was forty minutes. This bite's mine.", { mood:.3 }],
  ],
  nb_cheers: [
    ['nch_01', 'לחיים! על מה? ... על זה שמצאנו שולחן.', "Cheers! What to? ... To finding a table.", { mood:.1 }],
    ['nch_02', 'לחיים! שנחיה, שנחנה, שיהיה מזגן.', "Cheers! May we live, may we park, may there be air conditioning.", { mood:.1 }],
  ],
  nb_offer: [
    ['nof_01', 'באמת? ... תודה! ... רגע, מה לא בסדר עם זה?', "Really? ... Thanks! ... Wait, what's wrong with it?", { mood:.1 }],
    ['nof_02', 'איזה יופי! ... ככה מתחילות חתונות.', "How lovely! ... That's how weddings start.", { mood:.1 }],
  ],
  nb_join: [
    ['njn_01', 'בטח, יש מקום. מזיזים את התיק. התיק לא אוכל.', "Sure, there's room. We'll move the bag. The bag isn't eating.", { mood:.1 }],
    ['njn_02', 'לשבת, לשבת! גם ככה נגמר לנו על מה לדבר.', "Sit, sit! We'd run out of things to talk about anyway.", { mood:.1 }],
  ],
  nb_joinno: [
    ['njx_01', 'סליחה, זה דייט ראשון. ... או אחרון. ... עוד רגע נדע.', "Sorry, it's a first date. ... Or the last one. ... We'll know in a minute.", { mood:.2 }],
  ],
  // politics over the plates. Two camps, the same number of lines, nobody wins
  pol_open: [
    ['pop_01', 'סוף סוף ממשלה שאני לא {קורא|קוראת} עליה בשלוש בלילה.', "At last a government I don't have to read about at three in the morning.", { camp:'for', era:2026, mood:.3 }],
    ['pop_02', 'תנו להם מאה יום. לחומוס הזה נתנו חמישים שנה.', "Give them a hundred days. We gave this hummus fifty years.", { camp:'for', era:2026, mood:.3 }],
    ['pop_03', 'שלוש שנים עמדתי על האיילון. עכשיו אני שוב {עומד|עומדת} עליו. עם אוטו.', "Three years I stood on the Ayalon. Now I'm still standing on it. In a car.", { camp:'for', era:2026, mood:.3 }],
    ['pop_04', 'הייתי בקפלן בשבת. כן, גם אנחנו יודעים לתופף. ... אפילו בקצב.', "I was on Kaplan on Saturday. Yes, we can drum too. ... Even in time.", { camp:'against', era:2026, mood:.3 }],
    ['pop_05', 'חצי מהעם לא בחר בהם. החצי הזה גם אוכל פה.', "Half the people didn't choose them. That half eats here too.", { camp:'against', era:2026, mood:.3 }],
    ['pop_06', 'כשהם חסמו את האיילון, קראו לזה דמוקרטיה. כשאנחנו חוסמים, קוראים לזה פקק.', "When they blocked the Ayalon, it was called democracy. When we do it, it's called a traffic jam.", { camp:'against', era:2026, mood:.4 }],
    ['pop_07', 'בשבת {אני הולך|אני הולכת} לקפלן. הנעליים כבר מכירות את הדרך לבד.', "On Saturday I'm going to Kaplan. By now the shoes know the way on their own.", { camp:'against', era:2023, mood:.3 }],
    ['pop_08', 'בלי בית משפט חזק, מי ישמור עליי? ... השוטר? הוא שומר על הדוח.', "Without a strong court, who'll look after me? ... The policeman? He's looking after the ticket.", { camp:'against', era:2023, mood:.4 }],
    ['pop_09', 'הצבעתי, ניצחנו, ועכשיו מסבירים לי שלא התכוונתי.', "I voted, we won, and now they explain to me that I didn't mean it.", { camp:'for', era:2023, mood:.4 }],
    ['pop_10', 'שופטים בוחרים שופטים? אצלנו בוועד הבית גם ניסו. ... הגג עדיין דולף.', "Judges choosing judges? They tried that in our house committee too. ... The roof still leaks.", { camp:'for', era:2023, mood:.4 }],
    ['pop_11', 'הבטחתי לעצמי לא לדבר פוליטיקה עד הקינוח. ... איפה הקינוח?', "I promised myself no politics before dessert. ... Where's dessert?", { mood:.2 }],
    ['pop_12', 'בשולחן הזה יש שלוש דעות וארבעה כיסאות.', "This table has three opinions and four chairs.", { mood:.2 }],
  ],
  pol_agree: [
    ['pag_01', 'סוף סוף מישהו עם שכל. ... ועם טחינה על הסנטר.', "At last somebody with sense. ... And with tahini on the chin.", { mood:.1 }],
    ['pag_02', 'רואים? זה לא היה קשה. ... למה זה תמיד קשה?', "See? That wasn't hard. ... Why's it always hard?", { mood:.1 }],
  ],
  pol_argue: [
    ['prg_01', '{אני לא מסכים|אני לא מסכימה} עם אף מילה. אבל הפיתה באמצע, לקחת.', "I don't agree with a word. But the pita's in the middle, take some.", { mood:.4 }],
    ['prg_02', 'רגע, רגע, רגע. ... לבלוע, ואז נמשיך לריב.', "Wait, wait, wait. ... Swallow first, then we'll go on fighting.", { mood:.4 }],
    ['prg_03', 'אחותי חושבת אותו דבר. גם איתה {אני אוכל|אני אוכלת} כל שישי.', "My sister thinks the same. I eat with her every Friday, too.", { mood:.3 }],
    ['prg_04', 'טוב. לפחות על הבצל אנחנו מסכימים.', "Fine. At least we agree about the onion.", { mood:.2 }],
  ],
  pol_hot: [
    ['pht_01', 'די! בגלל שיחה כזאת לא דיברתי עם הגיס שלי שנתיים! ... היו שנתיים טובות.', "Enough! After a talk like this I didn't speak to my brother-in-law for two years! ... Good years.", { mood:.8 }],
    ['pht_02', 'חשבון! ... לא, לא בגללכם. ... כן, בגללכם.', "The bill! ... No, not because of you. ... Yes, because of you.", { mood:.7 }],
  ],
  pol_food: [
    ['pfy_01', 'עם בצל. ברור שעם בצל. ... הנה, על זה אפשר להקים מפלגה.', "With onion. Obviously with onion. ... There, you could found a party on that.", { mood:.1 }],
    ['pfy_02', 'נכון. החומוס מתקרר, המדינה תחכה.', "True. The hummus is getting cold, the country can wait.", { mood:.1 }],
  ],
  // ------------------------------------------------------------ the player
  me_agree: [
    ['mag_01', 'מילה במילה. רק עם יותר טחינה.', "Word for word. Just with more tahini.", { mood:.1 }],
    ['mag_02', 'זה בדיוק מה שאני {אומר|אומרת} לטלוויזיה בבית.', "That's exactly what I tell the television at home.", { mood:.2 }],
  ],
  me_argue: [
    ['mar_01', 'עם כל הכבוד, לא. ... ועם כל החומוס, עדיין לא.', "With all due respect, no. ... And with all due hummus, still no.", { mood:.4 }],
    ['mar_02', 'אני רואה את זה הפוך. ... לא, לא קפה. ... טוב, גם קפה.', "I see it the other way round. ... No, that wasn't a coffee order. ... All right, a coffee too.", { mood:.4 }],
  ],
  me_food: [
    ['mfo_01', 'רגע. השאלה האמיתית: עם בצל או בלי בצל?', "Hold on. The real question: with onion or without?", { mood:.1 }],
    ['mfo_02', 'יפה. ועכשיו נושא רציני: מי סיים את החמוצים?', "Nice. And now a serious subject: who finished the pickles?", { mood:.1 }],
  ],
  me_eat: [
    ['met_01', 'אוי, זה טוב. זה טוב ברמה של לא לענות לטלפון.', "Oh, that's good. That's don't-answer-the-phone good.", { mood:.1 }],
    ['met_02', 'כל ביס, שישה שקלים. ... ללעוס לאט.', "Every bite, six shekels. ... Chew slowly.", { mood:.1 }],
    ['met_03', 'חריף. ... חריף! ... מים!', "Spicy. ... Spicy! ... Water!", { mood:.4 }],
    ['met_04', 'סבתא עושה את זה יותר טוב. ... שרק לא תדע שהייתי פה.', "Grandma makes it better. ... She must never know I was here.", { mood:.1 }],
  ],
  me_rec: [
    ['mrc_01', 'מה מומלץ פה? ... בכנות.', "What's good here? ... Honestly.", { mood:.1 }],
    ['mrc_02', 'ואם אמא שלך הייתה יושבת פה, מה היא הייתה מקבלת?', "And if your mother sat here, what would she get?", { mood:.1 }],
  ],
  me_shift: [
    ['msh_01', 'איך המשמרת? ... נראית כמו משמרת של שנתיים.', "How's the shift? ... It looks about two years long.", { mood:.1 }],
    ['msh_02', 'יום ארוך? החיוך כבר עובד שעות נוספות.', "Long day? That smile's on overtime.", { mood:.1 }],
  ],
  me_praise: [
    ['mpr_01', 'תמסרו לשף נשיקה. ... טוב, לחיצת יד.', "Give the chef a kiss from me. ... All right, a handshake.", { mood:.1 }],
    ['mpr_02', 'בשביל מנה כזאת אני {מוכן|מוכנה} לסלוח על המחיר. ... כמעט.', "For a dish like that I forgive the price. ... Nearly.", { mood:.1 }],
  ],
  me_moan: [
    ['mmo_01', 'סליחה, האוכל שלי יצא לדרך? ... מחיפה?', "Excuse me, is my food on its way? ... From Haifa?", { mood:.4 }],
    ['mmo_02', 'זה קר. ... לא קריר. קר. כמו חשבון חשמל בינואר.', "This is cold. ... Not cool. Cold. Like the electricity bill in January.", { mood:.4 }],
  ],
  me_spill: [
    ['msp_01', 'אופס. ... זה היה ככה כשהגעתי.', "Oops. ... It was like that when I got here.", { mood:.2 }],
  ],
  me_drunk: [
    ['mdk_01', 'הרחוב הזה תמיד היה בשיפוע?', "Has this street always been sloping?", { mood:.2 }],
    ['mdk_02', 'הכול בסדר גמור. ... מי שם פה מדרכה?', "Everything's perfectly fine. ... Who put a pavement here?", { mood:.2 }],
    ['mdk_03', 'ערק זה חבר. ... הוא אומר את האמת רק מחר בבוקר.', "Arak's a friend. ... He only tells you the truth tomorrow morning.", { mood:.1 }],
    ['mdk_04', 'שני קורקינטים. ... לא. ... אחד. ... הוא זז.', "Two scooters. ... No. ... One. ... It's moving.", { mood:.2 }],
  ],
  // ------------------------------------------------------------ Shaked, the friend who comes along when the table is for two
  fr_hi: [
    ['frh_01', 'סליחה על האיחור! {אני מחפש|אני מחפשת} חניה מאז יום שלישי.', "Sorry I'm late! I've been looking for parking since Tuesday.", { mood:.1 }],
    ['frh_02', 'כבר הזמנת? לא? מעולה. ... למה לא?', "Did you order yet? No? Great. ... Why not?", { mood:.2 }],
  ],
  fr_chat: [
    ['frc_01', 'אז העלו לי שוב את השכירות. ביקשתי שיפוץ, קיבלתי עציץ.', "So they raised my rent again. I asked for repairs, I got a plant.", { mood:.3 }],
    ['frc_02', 'שלושה דייטים ראשונים השבוע. אותו בית קפה, אותו מלצר. ... הוא כבר מזמין בשבילי.', "Three first dates this week. Same café, same waiter. ... By now he orders for me.", { mood:.2 }],
    ['frc_03', 'התחלתי פילאטיס. שלוש מאות שקל כדי לשכב על הגב ולסבול.', "I've started Pilates. Three hundred shekels to lie on my back and suffer.", { mood:.2 }],
    ['frc_04', 'הערב אף מילה על העבודה. ... טוב, אז בעבודה...', "Not a word about work tonight. ... All right, so, at work...", { mood:.1 }],
    ['frc_05', 'אתמול הלכתי לישון מוקדם. ... בארבע בבוקר. זה הכי מוקדם שיש.', "I went to bed early yesterday. ... Four in the morning. It doesn't get earlier than that.", { mood:.1 }],
  ],
  fr_split: [
    ['frs_01', 'חצי חצי? ... שתיתי מים.', "Fifty-fifty? ... I had water.", { mood:.2 }],
    ['frs_02', 'סבבה, חצי חצי. ... גם את מה שנשפך?', "Fine, fifty-fifty. ... The spilt part too?", { mood:.1 }],
  ],
  fr_treat: [
    ['frt_01', 'הכול עליך? תמיד אמרתי: לב גדול. ... בלי קשר לחשבון.', "It's all on you? I've always said it: a big heart. ... Nothing to do with the bill.", { mood:.1 }],
  ],
  fr_bye: [
    ['fry_01', 'היה מושלם. פעם הבאה עליי. ... חצי עליי.', "That was perfect. Next time's on me. ... Half on me.", { mood:.1 }],
  ],
};
export const REPLY = {};
