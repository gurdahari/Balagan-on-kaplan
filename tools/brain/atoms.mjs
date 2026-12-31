// What a situation can be made of: id | group | weight | Hebrew | English. The words are only for the sentence model (tools/brain/build.sh); the game knows the ids and the numbers that come out of them.
// weight: how much it pulls when it is true. 0 = only a fact that a line may need (it draws nothing towards itself). Events come from game/data/minds.js (KINDS) and are added as e:<kind>.
import { readFileSync } from 'node:fs';
const EAR = f => readFileSync(new URL('ear/'+f, import.meta.url), 'utf8').trim().split('\n').map(l => l.split('|'));
const T = `
dawn|when|.4|חמש בבוקר, זריחה, העיר עוד ישנה|five in the morning, sunrise, the city is still asleep
morning|when|.3|בוקר, קפה ראשון, בדרך לעבודה|morning, the first coffee, on the way to work
noon|when|.3|צהריים, הפסקת צהריים, ארוחת צהריים|noon, lunch break, eating lunch
afternoon|when|.12|אחר הצהריים, חוזרים מהעבודה|late afternoon, coming home from work
evening|when|.3|ערב, יוצאים לבלות, הערב|evening, going out tonight
night|when|.4|לילה, חושך, מאוחר, השכנים ישנים|night, dark, late, the neighbours are asleep
late|when|.7|שלוש לפנות בוקר, לא נרדמים, כולם ישנים חוץ ממני|three in the morning, cannot sleep, everybody is asleep but me
day|when|0||
dark|when|0||
work|when|.15|שעות העבודה, משרד, ישיבות, בוס|working hours, the office, meetings, the boss
sunday|when|.4|יום ראשון בבוקר, תחילת השבוע, חזרה לעבודה|Sunday morning, the week begins, back to work
weekday|when|0||
midweek|when|.1|אמצע השבוע, יום רביעי|the middle of the week, Wednesday
tuesday|when|0||
wednesday|when|0||
thursday|when|.45|יום חמישי בערב, סוף השבוע מתחיל|Thursday evening, the weekend begins
friday|when|.7|יום שישי בצהריים, קניות לשבת, חלה, פרחים, הכול נסגר|Friday noon, shopping before Shabbat, challah, flowers, everything is closing
fridayeve|when|.7|ליל שבת, ארוחת שישי אצל ההורים, קידוש|Friday night, dinner at my parents, blessing over the wine
shabbat|when|.6|שבת, הכול סגור, אין אוטובוסים, מנוחה|Shabbat, everything is closed, no buses, a day of rest
satnight|when|.5|מוצאי שבת, השבת יצאה, הפגנה|Saturday night, Shabbat is over, the rally
weekend|when|0||
december|when|0||
winter|when|.12|חורף תל אביבי, מעיל, סוודר|winter in Tel Aviv, coat, jumper
summer|when|.2|קיץ, חום, לחות, מזגן, זיעה|summer, heat, humidity, air conditioning, sweat
y2023|when|0||
y2026|when|0||
rain|weather|1|גשם, מטרייה, נרטבים, שלוליות, הצפה|rain, umbrella, getting wet, puddles, flooding
wetground|weather|.5|שלוליות אחרי הגשם, מדרכה רטובה|puddles after the rain, wet pavement
sunny|weather|.3|שמש, יום יפה, שמיים כחולים, משקפי שמש|sunshine, a beautiful day, blue sky, sunglasses
clearnight|weather|.25|ירח, כוכבים, לילה בהיר|the moon, the stars, a clear night
cloudy|weather|.12|עננים, שמיים אפורים, עוד מעט גשם|clouds, grey sky, it is about to rain
cold|weather|.4|קר, קפוא, רועדים, מעיל|cold, freezing, shivering, coat
hot|weather|.4|חם, מזיעים, מזגן, מים קרים|hot, sweating, air conditioning, cold water
wind|weather|.5|רוח חזקה, הכול עף|strong wind, everything is flying away
kaplan|street|.4|רחוב קפלן, הפגנה, הצומת|Kaplan street, protest, the junction
azrieli|street|.4|מגדלי עזריאלי, קניון, רכבת השלום|the Azrieli towers, the mall, the train station
habima|street|.4|כיכר הבימה, תיאטרון, כיכר|Habima square, the theatre
dizengoff|street|.4|דיזנגוף, המזרקה, בתי קפה, חנויות|Dizengoff, the fountain, cafes and shops
ibngabirol|street|.4|אבן גבירול, הרכבת הקלה, חפירות|Ibn Gabirol, the light rail, digging up the road
rothschild|street|.4|שדרות רוטשילד, השדרה, הייטק, עצים|Rothschild boulevard, trees, high-tech, benches
sarona|street|.4|שרונה, בתי הטמפלרים, דשא, שוק אוכל|Sarona, the old Templar houses, lawns, food market
ayalon|street|.6|נתיבי איילון, כביש מהיר, פקק|the Ayalon motorway, traffic jam
boulevard|street|.25|שדרה, עצים, ספסלים, נתיב אופניים|a boulevard with trees and benches and a bike lane
sidestreet|street|.15|רחוב קטן ושקט, בתים, שכנים, מרפסות|a small quiet street, houses, neighbours, balconies
bigroad|street|.12|כביש סואן, אוטובוסים, רעש|a busy road, buses, noise
square|street|.2|כיכר, מזרקה, אנשים יושבים|a square with a fountain, people sitting
indoors|street|.3|בפנים, מזגן, מתחת לגג|inside, under a roof, air conditioning
hall|street|.4|קניון, מדרגות נעות, חנויות, אוכל|a mall, escalators, shops, food court
yard|street|.2|חצר אחורית, פחים, חתולים|a back yard, bins, cats
cafe|near|.8|בית קפה, אספרסו, הפוך, עוגה, מלצר|a cafe, espresso, latte, cake, waiter
bakery|near|.9|מאפייה, ריח של לחם, בורקס, חלה|a bakery, the smell of bread, burekas, challah
pizza|near|.9|פיצה, משולש, גבינה, זיתים|pizza, a slice, cheese, olives
falafel|near|.9|פלאפל, שווארמה, חומוס, פיתה, טחינה|falafel, shawarma, hummus, pitta, tahini
burger|near|.8|המבורגר, צ׳יפס, על האש|a burger, chips, the grill
restaurant|near|.8|מסעדה, תפריט, שולחן, מנה, חשבון|a restaurant, menu, table, dish, the bill
sweet|near|.9|גלידה, קינוח, שוקולד, עוגות|ice cream, dessert, chocolate, cakes
juice|near|.8|מיץ סחוט, פירות, שייק|fresh juice, fruit, a shake
bar|near|.8|בר, בירה, כוס יין, לחיים, מוזיקה|a bar, beer, a glass of wine, cheers, music
market|near|.8|מכולת, קניות, שקיות, חלב, עגבניות|a grocery, shopping, bags, milk, tomatoes
greens|near|.9|ירקן, פירות וירקות, מלפפונים, קלמנטינות|a greengrocer, fruit and vegetables, cucumbers, clementines
kiosk|near|.8|קיוסק, סיגריות, עיתון, פיצוחים, לוטו|a kiosk, cigarettes, newspaper, sunflower seeds, lottery
wineshop|near|.8|חנות יינות, בקבוק יין|a wine shop, a bottle of wine
clothes|near|.8|חנות בגדים, חלון ראווה, חולצה, מידה, מבצע|a clothes shop, the window, a shirt, a size, sale
shoes|near|.9|חנות נעליים, סנדלים, מידה|a shoe shop, sandals, size
jewels|near|.9|תכשיטים, טבעת, יהלום|jewellery, a ring, a diamond
pharm|near|.8|בית מרקחת, תרופות, אקמול, מרשם|a pharmacy, medicine, painkillers, prescription
flowers|near|.9|חנות פרחים, זר, ורדים|a flower shop, a bouquet, roses
electro|near|.8|חנות סלולר, מטען, מסך שבור|a phone shop, a charger, a broken screen
bikeshop|near|.8|חנות אופניים, פנצ׳ר|a bicycle shop, a flat tyre
homeware|near|.8|כלי בית, רהיטים, כריות|homeware, furniture, cushions
books|near|.9|חנות ספרים, ספר, סופר|a bookshop, a book, a writer
pets|near|.9|חנות חיות, אוכל לכלבים|a pet shop, dog food
optic|near|.9|משקפיים, אופטיקה, לא רואה כלום|glasses, optician, cannot see a thing
toys|near|.9|צעצועים, מתנה לילד|toys, a present for a child
musicshop|near|.9|כלי נגינה, גיטרה, תוף|musical instruments, a guitar, a drum
gallery|near|.9|גלריה, ציור, אמנות|a gallery, a painting, art
bank|near|.9|בנק, מינוס, משכנתה, עמלה|a bank, overdraft, mortgage, fees
cosmetics|near|.8|קוסמטיקה, איפור, ציפורניים|cosmetics, make-up, nails
gym|near|.9|חדר כושר, משקולות, מנוי, שרירים|a gym, weights, membership, muscles
print|near|.8|בית דפוס, שלטים, הדפסות|a print shop, signs, copies
hair|near|.9|מספרה, תספורת, ספר|a hairdresser, a haircut, a barber
laundry|near|.9|מכבסה, כביסה, גרביים|a laundry, washing, socks
estate|near|1|תיווך, דירה, שכר דירה, מחירים|an estate agent, a flat, rent, prices
locks|near|.8|מנעולן, מפתחות, דלת|a locksmith, keys, a door
tailor|near|.8|תופרת, תיקוני בגדים, מכנסיים|a tailor, mending clothes, trousers
office|near|.3|בניין משרדים, לובי, שומר|an office building, lobby, guard
clinic|near|.9|מרפאת שיניים, רופא, תור|a dentist, a doctor, an appointment
forrent|near|1|חנות ריקה, להשכרה, נסגר עסק|an empty shop, for rent, a business that closed
health|near|.8|חנות טבע, אורגני, ויטמינים|a health shop, organic, vitamins
shop|near|0||
shopshut|near|.5|סגור, תריס מורד, לא הספקתי|closed, the shutter is down, I came too late
food|near|0||
stop|near|.8|תחנת אוטובוס, מחכים לאוטובוס, קו חמש|a bus stop, waiting for the bus, line five
crossing|near|.4|מעבר חצייה, רמזור להולכי רגל, לחצות|a zebra crossing, a pedestrian light, crossing the road
oncrossing|me|0||
lights|near|.4|רמזור, אדום, ירוק|a traffic light, red, green
bench|near|.5|ספסל, לשבת, לנוח|a bench, to sit down, to rest
tree|near|.35|עץ, פיקוס, צל, ענפים|a tree, a ficus, shade, branches
palm|near|.4|דקל|a palm tree
flowerbed|near|.4|אדנית, צמחים, פרחים|a planter, plants, flowers
bin|near|.5|פח אשפה, זבל, ריח|a rubbish bin, rubbish, a smell
works|near|.9|אתר בנייה, קידוחים, פועלים, רעש, אבק|a building site, drilling, workers, noise, dust
crane|near|.8|מנוף, מגדל חדש, עגורן|a crane, a new tower
bikelane|near|.4|נתיב אופניים, צלצול, רוכבים|a bike lane, a bell, cyclists
parked|near|.25|מכוניות חונות, חניה, כחול לבן, דוח|parked cars, parking, a parking ticket
board|near|.7|לוח מודעות, פתקים, דירה להשכרה|a notice board, notes, flat to let
table|near|0||
bikes|near|.5|קורקינטים, אופניים להשכרה, נעול|scooters and bikes for hire, locked
scooterlying|near|.9|קורקינט זרוק על המדרכה, נתקעים בו|a scooter lying on the pavement, in the way
atm|near|.9|כספומט, מזומן, יתרה|a cash machine, cash, balance
pole|near|.2|עמוד, תאורה|a lamp post, a pole
fountain|near|.8|ברזייה, מים קרים, צמא|a drinking fountain, cold water, thirsty
wc|near|.9|שירותים ציבוריים|a public toilet
shelter|near|.5|מקלט ציבורי|a public shelter
outgym|near|.7|מתקני כושר, מתח|outdoor gym, pull-ups
playground|near|.6|גן שעשועים, נדנדה, מגלשה|a playground, a swing, a slide
art|near|.7|פסל, אמנות ברחוב|a sculpture, art in the street
motos|near|.4|קטנועים, אופנועים חונים|mopeds, parked motorcycles
hydrant|near|0||
door|near|.2|כניסה לבניין, אינטרקום, לובי|the entrance of a house, the intercom
cat|see|.9|חתול רחוב, חתולה, מיאו|a street cat, miaow
dog|see|.8|כלב, רצועה, גור|a dog, a leash, a puppy
birds|see|.4|יונים, עורבים, ציפורים|pigeons, crows, birds
police|see|.6|שוטר, משטרה, ניידת|a police officer, police, a patrol car
ambulance|see|.9|אמבולנס, סירנה, חובשים|an ambulance, siren, paramedics
policecar|see|.8|ניידת עם סירנה, מרדף|a police car with a siren, a chase
firetruck|see|.9|כבאית, כבאים, סולם|a fire engine, firefighters, ladder
siren|see|0||
rally|see|.9|הפגנה, דגלים, שלטים, מגפון, סיסמאות|a protest, flags, signs, megaphone, chants
rallynear|see|.6|שומעים תופים וקריאות מרחוק, ההפגנה בקפלן|drums and shouting from far away, the protest on Kaplan
drums|see|.5|תופים, רעש, קצב|drums, noise, rhythm
party|see|.7|חוגגים ברחוב, הקבוצה של השכונה עלתה ליגה, שירים וצעיפים|a party in the street, the neighbourhood football team went up a league, songs and scarves
vigil|see|.8|שורה שקטה עם נרות, עומדים בשקט וזוכרים|a silent row of people with candles, standing quietly, remembering
crowd|see|.4|המון אנשים, צפוף, דוחפים|a crowd, packed, pushing
queue|see|.9|תור, מי אחרון, מחכים|a queue, who is last, waiting
empty|see|.5|רחוב ריק, אין אף אחד, שקט|an empty street, nobody here, silence
people|see|0||
tower|see|.2|מגדל, גורד שחקים, דירות יוקרה|a tower, skyscraper, luxury flats
scooterriding|see|.8|קורקינט חשמלי דוהר על המדרכה|an electric scooter speeding along the pavement
bikeriding|see|.6|רוכב אופניים חולף, פעמון|a cyclist passing, a bell
bus|see|.3|אוטובוס עובר|a bus passing
runner|see|.5|מישהו עושה ריצה, אימון|somebody is out running, training
busker|see|.9|נגן רחוב, גיטרה, סקסופון, מטבעות|a street musician, guitar, saxophone, coins
filming|see|.8|מצלמים, סלפי, סטורי, משפיענית|filming, selfie, story, influencer
couple|see|.5|זוג מתנשק, אוהבים|a couple kissing, in love
smoke|see|.9|עשן, מדורה, שריפה|smoke, a bonfire, fire
heli|see|.7|מסוק מעל הראש|a helicopter overhead
jam|traffic|.9|פקק, עומדים, לא זז|a traffic jam, standing still, nothing moves
redlight|traffic|.6|רמזור אדום, מחכים לירוק|a red light, waiting for green
greenlight|traffic|.4|ירוק, סע כבר|green, go already
speeding|traffic|.6|נוסעים מהר מדי|driving too fast
nojam|traffic|0||
wheel|me|0||
outside|me|0||
inside|me|0||
passenger|me|0||
riding|me|.4|אני על קורקינט, אופניים, קסדה|I am riding a scooter, a bike, a helmet
walking|me|0||
standing|me|0||
sitting|me|.15|יושבים, שולחן, כיסא|sitting, a chair, a table
attable|me|0||
waiting|me|.4|מחכים, כמה זמן אפשר לחכות|waiting, how long can one wait
running|me|.4|רץ, מתנשף, ממהר|running, out of breath
phone|me|.4|טלפון, סוללה, הודעה, שיחה|a phone, battery, message, call
coffee|me|.6|כוס קפה ביד|a cup of coffee in the hand
drink|me|.5|משהו לשתות ביד|something to drink in the hand
eating|me|.6|אוכל ביד, פיתה, ביס|food in the hand, a bite
umbrella|me|.4|מטרייה ביד|an umbrella in the hand
bag|me|.4|שקיות, קניות, סחבתי|bags, shopping, carrying
sign|me|.5|שלט ביד|a sign in the hand
flag|me|.5|דגל ביד|a flag in the hand
instrument|me|.7|כלי נגינה, אני מנגן|a musical instrument, I play
wet|me|1|אני רטוב כולי, שפכו עליי|I am soaking wet, somebody spilt on me
hurt|me|1|כואב לי, דם, פצוע|it hurts, blood, wounded
mydog|me|.7|הכלב שלי, הטיול של הכלב|my dog, walking the dog
partner|me|.4|בן הזוג, בת הזוג, אנחנו ביחד|my partner, we are together
friends|me|.2|חברים, חבורה|friends, the group
alone|me|0||
single|me|0||
kids|me|.2|הילדים, גן, בייביסיטר|the children, kindergarten, babysitter
renter|me|.2|שכר דירה, בעל הבית, שותפים|rent, landlord, flatmates
flatmates|me|.1|שותפים בדירה, כלים בכיור|flatmates, dishes in the sink
old|me|.2|בגיל שלי, הנכדים, הגב, פעם|at my age, the grandchildren, my back, in the old days
young|me|.1|סטודנט, מבחנים, אין כסף|student, exams, no money
techie|me|.3|הייטק, סטארטאפ, ספרינט, אקזיט|high-tech, start-up, sprint, exit
student|me|.3|סטודנט, מבחן, מרצה|a student, an exam, a lecturer
officejob|me|.15|משרד, בוס, ישיבה|the office, the boss, a meeting
courier|me|.4|שליח, משלוח, כתובת, קומה רביעית|a courier, a delivery, an address, fourth floor
waiter|me|.4|מלצר, משמרת, טיפ|a waiter, a shift, tips
keeper|me|.5|החנות שלי, לקוחות, קופה|my shop, customers, the till
builder|me|.4|פועל בניין, פיגום, קסדה|a builder, scaffolding, helmet
nurse|me|.4|אחות, בית חולים, משמרת לילה|a nurse, the hospital, night shift
soldier|me|.4|חייל, בסיס, חופשה|a soldier, the base, on leave
cop|me|.4|אני שוטר, משמרת, דוח|I am a police officer, the shift, a report
guard|me|.4|שומר, תיקים, שלושים שקל לשעה|a guard, bags, thirty shekels an hour
cleaner|me|.4|מנקה, מטאטא, הרחוב נקי|a cleaner, a broom, the street is clean
tourist|me|.5|תייר, מפה, איפה הים|a tourist, a map, where is the sea
doctor|me|.2|רופאה, חולים, מיון|a doctor, patients, emergency room
teacher|me|.2|מורה, תלמידים, בית ספר|a teacher, pupils, school
lawyer|me|.2|עורכת דין, תביעה, בית משפט|a lawyer, a lawsuit, the court
taxidriver|me|.4|נהג מונית, מונה, נוסעים|a taxi driver, the meter, passengers
busdriver|me|.4|נהג אוטובוס, תחנה, נוסעים|a bus driver, a stop, passengers
sherutdriver|me|0||
truckdriver|me|.3|משאית, פריקה, רוורס|a truck, unloading, reversing
scooterer|me|0||
farmer|me|0||
religious|me|0||
towork|me|.3|בדרך לעבודה, מאחרים|on the way to work, late
fromwork|me|.3|סוף יום, הביתה, עייפים|the end of the day, going home, tired
angry|mood|.5|עצבים, נמאס לי, כועס|angry, I have had enough
happy|mood|.35|מצב רוח טוב, שמח, איזה כיף|a good mood, happy, what fun
sad|mood|.45|עצוב, לב שבור, לבד|sad, a broken heart, alone
afraid|mood|.5|פחד, רועדים, סכנה|fear, trembling, danger
ashamed|mood|.4|מתבייש, סליחה, אשמתי|ashamed, sorry, my fault
inlove|mood|.4|מאוהב, דייט, לב|in love, a date, heart
curious|mood|.2|סקרן, מה קרה פה|curious, what happened here
hungry|need|.4|רעב, לא אכלתי כלום|hungry, I have not eaten anything
tired|need|.4|עייף, לא ישנתי|tired, I have not slept
hurry|need|.4|ממהר, מאחר, אין זמן|in a hurry, late, no time
broke|need|.35|אין כסף, מינוס, יקר|no money, overdraft, expensive
lonely|need|.3|בודד, אין עם מי לדבר|lonely, nobody to talk to
you|you|0||
youhero|you|0||
youknown|you|.4|אנחנו מכירים, שוב אתה|we know each other, you again
youfriend|you|.4|חבר שלי, מה נשמע אחי|my friend, how are you, brother
youpartner|you|.4|אהוב שלי, מתוקה|my love, sweetheart
youold|you|.3|סבתא, סבא, בגילך|grandma, grandpa, at your age
youwheel|you|0||
youcar|you|0||
youbus|you|0||
youtaxi|you|0||
youpolicecar|you|0||
youwalk|you|0||
youstand|you|0||
youphone|you|.5|אתה בטלפון, תרים את הראש|you are on the phone, look up
yousign|you|.5|השלט שלך|your sign
youwet|you|.8|אתה רטוב כולך, קח מגבת|you are soaking wet, take a towel
youhurt|you|.9|אתה פצוע, יש לך דם, תשב|you are hurt, you are bleeding, sit down
youarmed|you|1|יש לו נשק ביד|he has a weapon in his hand
yourunning|you|.5|לאן אתה רץ|where are you running to
youdog|you|.5|הכלב שלך|your dog
youclose|you|.4|אתה קרוב מדי, תתרחק|you are too close, step back
youstare|you|.5|מה אתה מסתכל|what are you looking at
youcarry|you|.3|מה יש לך ביד|what is that in your hand
youpolice|you|.5|השוטר, אדוני השוטר|officer
youbad|you|.8|ראיתי מה עשית, תתבייש|I saw what you did, shame on you
youkind|you|.6|איזה מלאך, כל הכבוד לך|what an angel, well done
youscooter|you|.4|אתה על קורקינט|you are on a scooter
youkeeper|you|0||
youangry|you|.3|תירגע, למה אתה צועק|calm down, why are you shouting
yousad|you|.4|למה אתה עצוב|why are you sad
mine|event|0||
his|event|0||
mycar|event|0||
mytaxi|event|0||
mybus|event|0||
myscooter|event|0||
bystanders|event|0||
never|event|0||
now_dance|you|.8|אתה רוקד פה באמצע|you are dancing here in the middle of everything
once_dance|you|.8|בפעם הקודמת אתה רוקד פה באמצע|last time you are dancing here in the middle of everything
now_sing|you|.8|אתה שר פה בקול|you are singing here out loud
once_sing|you|.8|בפעם הקודמת אתה שר פה בקול|last time you are singing here out loud
now_shout|you|.7|למה אתה צועק פה|why are you shouting here
once_shout|you|.7|בפעם הקודמת למה אתה צועק פה|last time why are you shouting here
now_rude|you|.7|קיללת מישהו פה|you insulted somebody here
once_rude|you|.7|בפעם הקודמת קיללת מישהו פה|last time you insulted somebody here
now_fight|you|1|הרבצת פה למישהו|you hit somebody here
once_fight|you|1|בפעם הקודמת הרבצת פה למישהו|last time you hit somebody here
now_theft|you|1|גנבת פה|you stole something here
once_theft|you|1|בפעם הקודמת גנבת פה|last time you stole something here
now_gift|you|.7|נתת פה מתנה למישהו|you gave somebody a present here
once_gift|you|.7|בפעם הקודמת נתת פה מתנה למישהו|last time you gave somebody a present here
now_help|you|.8|עזרת פה למישהו|you helped somebody here
once_help|you|.8|בפעם הקודמת עזרת פה למישהו|last time you helped somebody here
now_charm|you|.5|החמאת פה למישהו|you paid somebody a compliment here
once_charm|you|.5|בפעם הקודמת החמאת פה למישהו|last time you paid somebody a compliment here
now_joke|you|.6|סיפרת פה בדיחה|you told a joke here
once_joke|you|.6|בפעם הקודמת סיפרת פה בדיחה|last time you told a joke here
now_mess|you|.8|עשית פה בלגן, שברת, שפכת|you made a mess here, you broke and spilled things
once_mess|you|.8|בפעם הקודמת עשית פה בלגן, שברת, שפכת|last time you made a mess here, you broke and spilled things
now_gun|you|1|שלפת פה נשק|you pulled out a weapon here
once_gun|you|1|בפעם הקודמת שלפת פה נשק|last time you pulled out a weapon here
now_crash|you|1|התנגשת פה עם רכב|you crashed a car here
once_crash|you|1|בפעם הקודמת התנגשת פה עם רכב|last time you crashed a car here
now_sleep|you|.9|שכבת פה וישנת|you lay down and slept here
once_sleep|you|.9|בפעם הקודמת שכבת פה וישנת|last time you lay down and slept here
now_ground|you|.6|ישבת פה על הרצפה|you sat on the floor here
once_ground|you|.6|בפעם הקודמת ישבת פה על הרצפה|last time you sat on the floor here
now_film|you|.7|צילמת פה אנשים|you filmed people here
once_film|you|.7|בפעם הקודמת צילמת פה אנשים|last time you filmed people here
now_weird|you|.8|דיברת פה עם חפצים|you talked to things here, you behaved strangely
once_weird|you|.8|בפעם הקודמת דיברת פה עם חפצים|last time you talked to things here, you behaved strangely
now_horn|you|.8|צפרת פה|you honked here
once_horn|you|.8|בפעם הקודמת צפרת פה|last time you honked here
now_climb|you|.8|טיפסת פה על דברים|you climbed on things here
once_climb|you|.8|בפעם הקודמת טיפסת פה על דברים|last time you climbed on things here
now_beg|you|.6|ביקשת פה כסף|you asked people for money here
once_beg|you|.6|בפעם הקודמת ביקשת פה כסף|last time you asked people for money here
now_buy|you|.3|קנית פה|you bought something here
once_buy|you|.3|בפעם הקודמת קנית פה|last time you bought something here
now_clean|you|.7|ניקית פה|you cleaned up here
once_clean|you|.7|בפעם הקודמת ניקית פה|last time you cleaned up here
again|you|.3|חזרת אלינו שוב|you are back here again
longago|you|.2|לא ראינו אותך זמן רב|we have not seen you for a long time
pro|me|0||
contra|me|0||
fedup|me|0||
regular|you|.4|אתה כבר לקוח קבוע פה|you are a regular here by now
told|you|.3|סיפרו לי עליך|people told me about you
floor|where|.5|משרד, קומת משרדים, ישיבות ומקרר משותף|an office, desks, meetings and a shared fridge
lobby|where|.5|לובי של בניין, שומר, מעלית|the lobby of a tower, a guard, a lift
techfloor|where|.6|חברת הייטק, מסכים, ספרינט, מתכנתים|a high-tech company, screens, sprints, programmers
lawfloor|where|.6|משרד עורכי דין, תיקים, חוזים|a law firm, files, contracts
adfloor|where|.5|סטודיו לעיצוב, רעיונות, דדליין|a creative agency, ideas, deadlines
cityfloor|where|.6|משרד ממשלתי, תור, טפסים, חותמת|a government office, a queue, forms, a stamp
callfloor|where|.5|מוקד שירות, אוזניות, שיחה מוקלטת|a call centre, headsets, this call is recorded
synagogue|where|.7|בית כנסת, תפילה, שקט|a synagogue, prayer, quiet
post|where|.6|סניף דואר, תור, חבילות|a post office, a queue, parcels
library|where|.6|ספרייה, שקט, ספרים|a library, silence, books
theatre|where|.5|תיאטרון, הצגה|a theatre, a play
museum|where|.6|מוזיאון, מוצגים, לא לגעת|a museum, exhibits, do not touch
school|where|.4|בית ספר, מסדרון|a school, a corridor
youth|where|.3|מועדון נוער|a youth club
community|where|.4|מרכז קהילתי, חוגים|a community centre, evening classes
bureau|where|.6|לשכה, פקידים, תור|an office of the authorities, clerks, a queue`;
export const ATOMS = T.trim().split('\n').map(l => { const [id, group, w, he, en] = l.split('|'); return { id, group, w:+w, he, en }; });
// what the hero writes to somebody (tools/brain/ear): t_<subject> and i_<question> are facts as long as the answer is chosen
for (const [id, he, , en] of EAR('topics.txt')) ATOMS.push({ id:'t_'+id, group:'you', w:1, he:he.split(',').slice(0, 3).join(', '), en }); for (const [id, he, , en] of EAR('intents.txt')) ATOMS.push({ id:'i_'+id, group:'you', w:.35, he:he.split(';').slice(0, 2).join(', ').replace(/\{.\}/g, ''), en });
/** everything that can happen, from the table of the minds: the harder it is the more it pulls */
export const events = KINDS => Object.entries(KINDS).map(([k, v]) => { const t = (s, f) => s.replace(/\[([^|\]]*)(\|[^\]]*)?\]/g, '$1').replace(/\{([^|}]*)\|([^}]*)\}/g, '$1').replace(/%t/g, f[0]).replace(/%w|%W|%o/g, f[1]).replace(/%n/g, f[2]).trim(); return { id:'e:'+k, group:'event', w:1, he:t(v[2], ['מישהו', 'משהו', 'חדשות']), en:'somebody '+t(v[3], ['somebody', 'something', 'had news']) }; });
