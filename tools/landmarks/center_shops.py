"""The shops of Dizengoff Center in December 2026, read from the public list of the Center itself (www.dizengof-center.co.il/shops, 31 Dec 2026: 284 entries, two shops for adults left out). One line per shop:
key | item | building and floor (A1 = building A, floor 1; A-1 = below the street; S = own door to the street) | place | kind of room (game/data/rooms.js) | size | sign | name he | name en | board, letters
item: number of the shop in that list; its picture there is the real logo, cell c<item> of game/assets/tex/logos_center (tools/signs/sheet.py).  123=456 or 123=key: the logo of that shop or of game/data/brands.js.  141486 (Quiksilver) and 141491 (Shani Jacobi, whose own page names the stand opposite Zara) come from the pages of the brands.  123p: the picture shows the front, board and letters like there.  123-: no picture, plain name in black on white.
size: k stall in the corridor, s 4 m, m 6 m, l 9 m, x a big one.   place: gate or neighbour as the Center itself writes it, empty = no hint, then the place in the plan is ours.
sign: he / en / both = what stands over the door where there is no logo.  board = ground of the logo picture (white under a dark mark without ground, black under a light one).  state: shut = lit window, one cannot go in."""
import os, csv
T = '''
leia|62026|A-1||clothes|s|en|ליה לונדון|Leia London|#ffffff #111111
mac|62029|A-1||cosmetics|s|en|מאק|MAC|#000000 #ffffff
megasport|62031|A-1||sport|x|both|מגה ספורט|Mega Sport|#ffffff #111111
magnolia|62032|A-1||jewels|s|en|מגנוליה|Magnolia|#ffffff #111111
miniso|62036|A-1||home|m|en|מיניסו|MINISO|#ffffff #111111
samsung|62073|A-1||electro|m|en|סמסונג|SAMSUNG|#ffffff #111111
kravitz|62127|A-1||print|m|both|קרביץ|Kravitz|#ffffff #111111
carrefour|81160|A-1||market|x|both|קרפור מרקט|Carrefour market|#ffffff #111111
rebar|62135|A-1|by Tamnoon|juice|s|en|ריבר|rebar|#ffffff #111111
renuar|62137|A-1||clothes|m|both|רנואר|RENUAR|#0d140c #ffffff
tamnoon|92278|A-1|by Rebar|clothes|m|both|תמנון|Tamnoon|#000000 #ffffff
shakoof|61916|A-1||optic|s|he|אופטיקה רואים שקוף|Shakoof|#111111 #ffffff
urbanica|128302|A-1||clothes|m|en|אורבניקה|URBANICA|#ffffff #111111
oshioshi|84684|A-1||asian|s|both|אושי אושי|Oshi Oshi|#000000 #ffffff
ing|83606|A-1||sport|s|en|אי אן ג׳י|ING|#ffffff #111111
bug|61941|A-1||electro|m|en|באג|Bug|#ffffff #111111
buydigital|129084p|A-1||electro|m|en|ביי דיגיטל|Buy Digital|#ebe6dc #5f78f0
delta|61979|A-1||clothes|m|both|דלתא|Delta|#6eb43f #111111
daniel|61981|A-1||bags|m|he|דניאל, ארנקים, תיקים, מזוודות|Daniel|#000000 #ffffff
holmes|61988|A-1||gym|x|en|הולמס פלייס|Holmes Place|#cf371f #ffffff
hummuseliyahu|69713|A-1||hummus|s|he|חומוס אליהו|Hummus Eliyahu|#111111 #ffffff
yummy|122427|A-1|by Hummus Eliyahu|asian|s|en|יאמי יאמי|Yummy Yummy|#ffffff #111111
bloom|77289|A-1|by Carrefour|flowers|s|both|בלום|Bloom|#ffffff #111111
vardinon|128965|A-1||home|m|both|ורדינון|VARDINON|#ffffff #111111
outsiders|122428|A-1||sport|s|en|אאוטסיידרס|Outsiders|#ffffff #111111
yifrat|141488-|A1||jewels|s|he|יפרט תכשיטים|Yifrat|#ffffff #111111
laline|141485=laline|A1||cosmetics|s|both|ללין|Laline|#ffffff #111111
mobicell|96476|A1||electro|k|en|מובי סל|Mobi Cell|#ffffff #111111
pais|62043|A1||kiosk|k|he|מפעל הפיס|Pais|#ffffff #111111
ruthie|62053|A1||tailor|s|he|מתפרת רותי שופ|Ruthie Shop Seamstress|#ffffff #111111
noxou|69724|A1||sweet|k|en|נוקסו|Noxou|#ffffff #111111
newera|62056|A1||clothes|s|en|ניו ארה|NEW ERA|#ffffff #111111
nike|62062|A1|also floor 2|sport|x|en|נייקי|NIKE|#ffffff #111111
grassshoes|61969|A1||shoes|s|en|נעלי גראס|Grass Fashion Shoes|#ffffff #111111
sunglasshut|69722|A1||optic|s|en|סאנגלאס האט|Sunglass Hut|#ffffff #111111
softcookies|69692|A1|gate 3|sweet|s|en|סופט קוקיז|Soft Cookies|#ffffff #111111
hafif|61927|A1|by Zara|hair|s|he|סטודיו חפיף|Studio Hafif|#ffffff #111111
celio|84419|A1||clothes|s|en|סליו|celio*|#ffffff #111111
adis|62078|A1|gate 1|pizza|s|he|עדיז פיצה|Adi's Pizza|#fff9eb #111111
candyworld|62080|A1||sweet|m|he|עולם הממתקים|Candy World|#ffffff #111111
footlocker|62087|A1||shoes|m|en|פוט לוקר|Foot Locker|#231f20 #ffffff
fox|62090|A1||clothes|l|en|פוקס|FOX|#ffffff #111111
fix|62097|A1||clothes|s|en|פיקס|FIX|#000000 #ffffff
tiger|80495|A1|gate 3|home|m|en|פליינג טייגר|Flying Tiger Copenhagen|#ffffff #111111
femina|62102|A1||clothes|s|both|פמינה|Femina|#ffffff #111111
partner|62104|A1||electro|k|both|פרטנר|partner|#2dd5c4 #111111
franco|62107|A1||shoes|s|both|פרנקו נעליים|Franco Shoes|#ffffff #111111
quiksilver|141486|A1||clothes|s|en|קוויק סילבר|Quiksilver|#ffffff #111111
cookandbake|62118|A1||home|s|both|קוק אנד בייק|Cook and Bake|#ffffff #111111
kiehls|62120|A1||cosmetics|s|en|קילס|Kiehl's|#ffffff #111111
castrow|62123|A1|King George corner, gate 7|clothes|x|en|קסטרו נשים וילדים|Castro Women & Kids|#ffffff #111111
kaktus|141487-|A1||flowers|k|he|קקטוס|Kaktus|#ffffff #111111
lemke|62129|A1||optic|m|en|קרולינה למקה ברלין|CAROLINA LEMKE BERLIN|#231f20 #ffffff
carters|62130|A1||toys|m|en|קרטרס|carter's|#ffffff #111111
rubybay|141483-|A1||jewels|s|he|רובי ביי|Ruby Bay|#ffffff #111111
shaniyaakobi|141491|A1|opposite Zara|jewels|k|en|שני יעקובי|Shani Jacobi|#ffffff #111111
tikhatikim|141484-|A1||bags|s|he|תיק התיקים|Tik HaTikim|#ffffff #111111
adidas|61912|A1||sport|l|en|אדידס|adidas|#ffffff #111111
allmobile|141492-|A1||electro|k|both|אול מובייל|All Mobile|#ffffff #111111
halperin|61914|A1||optic|m|both|אופטיקה הלפרין|Optica Halperin|#ffffff #111111
halperiny|61915|A1||optic|s|he|אופטיקה הלפרין לצעירים|Optica Halperin|#ffffff #111111
opatra|69715|A1||cosmetics|s|en|אופטרה|OPATRA|#111111 #ffffff
eyeconic|61972|A1||home|s|en|אייקוניק|Eyeconic|#ffffff #111111
ilmakiage|61922|A1||cosmetics|s|en|איל מקיאג׳|IL MAKIAGE|#ffffff #111111
intima|61923|A1||clothes|s|both|אינטימה|Intima|#ffffff #111111
erroca|61925|A1|gate 5|optic|m|en|אירוקה|ERROCA|#000000 #ffffff
itay|125243|A1||clothes|s|en|איתי ברנדס|ITAY BRANDS|#ffffff #111111
alice|141489-|A1||jewels|s|both|אליס בוטיק פירסינג|Alice Boutique Piercing|#ffffff #111111
americaneagle|61929|A1||clothes|l|en|אמריקן איגל|AMERICAN EAGLE|#ffffff #111111
swear|61932|A1||clothes|s|en|אס וור|S.Wear|#ffffff #111111
assaftomer|61933|A1||jewels|s|he|אסף ותומר|Assaf & Tomer|#ffffff #111111
afrodita|61934|A1||clothes|s|both|אפרודיטה|Afrodita|#ffffff #111111
xray|61937|A1||optic|s|en|אקס ריי|X-RAY|#ffffff #111111
aroma|61938|A1||cafe|m|both|ארומה|aroma espresso bar|#ffffff #111111
aerie|70050|A1||clothes|s|en|ארי|aerie|#ffffff #111111
beverly|122429|A1||clothes|s|en|בוורלי הילס פולו קלאב|Beverly Hills Polo Club|#000000 #ffffff
boarderline|61945|A1||sport|s|en|בורדר ליין|BoarderLine|#ffffff #111111
bfresh|61946|A1||juice|s|en|בי פרש|B Fresh|#ffffff #111111
billabong|61948|A1||clothes|s|en|בילבונג|BILLABONG|#ffffff #111111
brownies|61956|A1|by Zara|health|s|en|בראוניז|Brownies|#ffffff #111111
bathbody|96483|A1||cosmetics|m|en|בת׳ אנד באדי וורקס|Bath & Body Works|#ffffff #111111
joya|61959|A1||jewels|s|en|ג׳ויה תכשיטים|Joya Jewellery|#ffffff #111111
gentleman|61961|A1||bags|s|en|ג׳נטלמן|Gentleman|#96c0e7 #111111
grass|61951|A1|gate 5|jewels|s|en|גראס|Grass|#ffffff #111111
dickies|61978|A1||clothes|s|en|דיקיס|Dickies|#ffffff #111111
hoodies|61986|A1|gate 3|clothes|m|en|הודיס|HOODIES|#87b340 #111111
vans|61994|A1||shoes|m|en|ואנס|VANS|#ffffff #111111
werubel|61997|A1||optic|s|he|ורובל אופטיק בוטיק|Werubel|#ffffff #111111
zara|61999|A1|by the north bridge|clothes|x|en|זארה|ZARA|#ffffff #111111
havaya|141493-|A1||toys|k|he|חוויה|Havaya|#ffffff #111111
tailorexpress|62001|A1|gate 1|tailor|s|he|חייט אקספרס|Tailor Express|#ffffff #111111
tailordavid|62002|A1||tailor|s|he|חייט דויד|Tailor David|#252161 #ffffff
xiaomi|62139|A1|gate 7|electro|m|en|חנות שיאומי הרשמית|Xiaomi|#ffffff #111111
topten|69718|A1||bags|m|en|טופ טן|TOP TEN|#ffffff #111111
traffic|62009|A1||clothes|s|en|טראפיק|TRAFFIC|#ffffff #111111
sgi|62012|A1||jewels|s|he|יהלומי ש.ג.י|S.G.I Diamonds|#ffffff #111111
yogo|62014|A2||gelato|k|both|יוגו|Yogo|#ffffff #111111
uniqa|62015|A2||clothes|s|both|יוניקה בגדי ים|Uniqa Swimwear|#fb0a75 #ffffff
lego|62023|A2||toys|m|en|לגו|LEGO|#000000 #ffffff
lagalleria|128304|A2||clothes|s|en|לה גלריה|LA GALLERIA|#ffffff #111111
michaels|62059|A2||home|s|en|מיכאלס גיפטס|Michael's gifts|#ffffff #111111
daisy|62046p|A2||home|m|he|מרכז המתנות דיזי שופס|Daisy Gifts Center|#2a1a14 #ff5a30
mishkafashim|62051|A2||optic|s|he|משקפשים|Mishkafashim|#ffffff #111111
newlab|62058p|A2||electro|s|en|ניו לאב מעבדת מחשבים|New Lab|#d8202a #ffffff
nailscollege|62060|A2||hair|s|en|ניילס קולג׳|Nails College|#ffffff #111111
nimrod|62063|A2||shoes|s|both|נימרוד|Nimrod|#ffffff #111111
sweettime|70367|A2||sweet|s|en|סוויט טיים|Sweet Time|#ce3381 #ffffff
thai|82848|A2||health|s|both|עיסוי תאילנדי|Nuad Thai massage|#74262c #ffffff
pullbear|62089|A2|by the north bridge|clothes|x|en|פול אנד בר|PULL&BEAR|#ffffff #111111
foxhome|62091|A2||home|l|en|פוקס הום|FOX HOME|#ffffff #111111
fetish|62094|A2||hair|s|en|פטיש קעקועים|Fetish Tattoo|#ffffff #111111
agvania|62096|A2|by Carolina Lemke|pizza|m|he|פיצה עגבניה|Pizza Agvania|#111111 #ffffff
fixmobile|62098p|A2||electro|s|en|פיקס מובייל|Fix Mobile|#0f6a34 #49e06a
freakshow|62106|A2||hair|s|en|פריק שואו|Freak Show|#652d92 #ffffff
camera|62121|A2||electro|m|both|קאמרה|Camera|#ffffff #111111
castrom|62122|A2|King George corner|clothes|x|en|קסטרו גברים וילדים|Castro Men & Kids|#ffffff #111111
lemkeopt|62128|A2|between Brurya and Pizza Agvania|optic|s|en|קרולינה למקה אופטומטריסט|Carolina Lemke|#ffffff #111111
tomer|61968|A2||gallery|s|he|תומר פוסטרים|Tomer Posters|#000000 #ffffff
temi|87996|A2||jewels|s|both|תמי|TEMI|#ffffff #111111
ninetofive|125246|A2||optic|s|en|תשע עד חמש|9to5|#3f4040 #ffffff
yves|80280|A2||cosmetics|s|en|איב רושה|YVES ROCHER|#8c9333 #111111
idigital|61920|A2||electro|m|en|איי דיגיטל|iDigital|#ffffff #111111
alto|61926|A2||shoes|s|en|אלטו איטליה|Alto Italia|#ffffff #111111
bigsize|61947|A2||clothes|s|both|ביג סייז|Big Size|#ffffff #111111
bentime|61950|A2||jewels|s|both|בן טיים|Ben Time|#000000 #ffffff
discount|69723|A2||bank|m|both|בנק דיסקונט|Discount Bank|#ffffff #111111
mizrahi|61954|A2||bank|m|he|בנק מזרחי־טפחות|Mizrahi-Tefahot Bank|#ffffff #111111
brurya|61958|A2|by Carolina Lemke|home|m|he|ברוריה|Brurya|#ffffff #111111
dimsum|61975|A2||asian|s|en|דים סאם שופ|DIM SUM SHOP|#111111 #ffffff
discenter|61977|A2||music|m|he|דיסק סנטר|Disc Center|#ffffff #111111
mashbir|61991|A2||clothes|x|he|המשביר לצרכן|Mashbir|#ffffff #111111
weshoes|61995|A2||shoes|m|en|ווישוז|WeShoes|#000000 #ffffff
vet|62033|A2||clinic|s|he|וטרינר בסנטר|Medical Vet|#ffffff #111111
purplebeard|62147|A2||clothes|s|en|זקן סגול|PURPLE BEARD|#ffffff #111111
tonyvespa|62005|A2||pizza|s|en|טוני וספה|TONY VESPA|#ffffff #111111
ahava|61913|A2||cosmetics|s|en|אהבה|AHAVA|#ffffff #111111
kitan|62018|A3||home|m|he|כיתן|Kitan|#ffffff #111111
lametayel|62028|A3||sport|l|he|למטייל, מרכז לטיולים|Lametayel|#f7483e #ffffff
mcdonalds|62045|A3||burger|l|en|מקדונלד׳ס|McDonald's|#004312 #ffffff
kayamut|69693|A3|left of Shilav|library|m|he|מרכז קיימות עירוני|City Sustainability Centre|#ffffff #111111
nintendo|62064|A3||toys|m|en|נינטנדו|Nintendo|#e70012 #ffffff
soho|62067|A3||home|l|en|סוהו|SOHO|#ffffff #111111
speedo|62075|A3||sport|s|en|ספידו|speedo|#ef2e24 #ffffff
fixmobiles|62099p|A3||electro|k|en|פיקס מובייל|Fix Mobile|#ffffff #2f9a46
parcelhome|80349|A3|by SOHO|kiosk|s|en|פרסל הום|Parcel Home|#0261f6 #ffffff
booknet|62111|A3||books|m|he|צומת ספרים|Booknet|#111111 #ffffff
change|62110|A3||bank|s|en|צ׳יינג׳|CHANGE|#ffffff #111111
levcinema|62116|A3|above Castro|cinema|x|en|קולנוע לב|Lev Cinema|#ffffff #111111
crocs|78420|A3||shoes|m|en|קרוקס|crocs|#111111 #ffffff
shilav|62140|A3||toys|m|he|שילב|Shilav|#ffffff #111111
opticana|61917|A3||optic|m|both|אופטיקנה|Opticana|#c4c931 #111111
amlaser|61930|A3||health|s|en|אמריקן לייזר|American Laser|#ffffff #111111
georges|141482-|A3||clothes|s|he|גורג׳ס|Georges|#ffffff #111111
gali|61967|A3||shoes|m|he|גלי|Gali|#ffffff #111111
drgav|61973|A3||home|m|both|דוקטור גב|Dr Gav|#ffffff #111111
decada|61982|A3||electro|s|both|דקדה סנטר|Decada Center|#04050e #ffffff
trekmarket|116226|A3||sport|s|both|טרק מרקט|Trek Market|#ffffff #111111
yakyak|116842|A3||sport|s|en|יאקיאק|YakYak Sport Collection|#f1ebdb #111111
icc|62143|A3||clinic|m|he|המרכז הישראלי לקוסמטיקה מקצועית|ICC|#ffffff #111111
outline|92315|A3||clothes|s|en|אאוטליין|OUTLINE|#ffffff #111111
laryna|89983|A2|corridor by Brurya|cosmetics|s|both|לרינה בוטיק|Laryna boutique|#db968f #111111
chase|92308|A1|gate 7|toys|s|en|צ׳ייס|Chase|#180f41 #ffffff
triumph|83604|A1|gate 7|clothes|s|en|טריומף|Triumph|#ffffff #111111
nursery|62052|AS|gate 7, King George|flowers|s|he|משתלה אורבנית|Urban Nursery|#ffffff #111111
newdeli|62057|AS|gate 7, King George|deli|s|both|ניו דלי|New Deli|#ffffff #111111
sacara|89982|AS|Dizengoff|cosmetics|m|en|סקארה|Sacara|#000000 #ffffff
photocenter|62088|AS|Dizengoff|print|s|he|פוטו סנטר|Photo Center|#9e3a3a #ffffff
chihuahua|80267|AS|gate 1, outside|rest|s|both|צ׳יוואווה|Chihuahua|#f8b534 #111111
roladin|62132|AS|Dizengoff|bakery|m|both|רולדין|Roladin|#ffffff #111111
april|61935|AS|Dizengoff|cosmetics|m|both|אפריל|APRIL|#ffffff #111111
twentyfour|86476|AS|Dizengoff, by the south bridge|clothes|m|en|טוונטי פור סבן|TWENTYFOURSEVEN|#000000 #ffffff
goodpharm|84648|AS|Dizengoff, between gates 5 and 3|pharm|m|both|גוד פארם|Good Pharm|#fdcf24 #111111
golbary|116840|AS|Dizengoff, gate 3|clothes|m|en|גולברי|GOLBARY|#ffffff #111111
dynamica|61976|AS|Dizengoff, gate 3|electro|s|both|דינמיקה סלולר|Dynamica|#000000 #ffffff
usbeva|141478-|B-1||home|s|he|יו סבן|U Seven|#ffffff #111111
minigood|128303|B-1||home|s|en|מיני גוד|MINI GOOD|#e5312e #ffffff
naturapil|62054|B-1||health|s|both|נאטורפיל|Naturapil|#ffffff #111111
naaman|130430|B-1||home|m|both|נעמן|Naaman|#ffffff #111111
superpharm|62068|B-1|opposite Golf Kids|pharm|x|en|סופר פארם|SUPER-PHARM|#ffffff #111111
sancenter|62074|B-1||electro|s|both|סנסנטר|SanCenter|#ec1c24 #ffffff
puzzleland|62083|B-1||toys|s|both|פאזלנד|Puzzleland|#ffffff #111111
pangea|69698|B-1||clothes|s|both|פנגאה|Pangea|#f0e3d0 #111111
frid|62105|B-1||home|m|he|פריד|Frid|#ffffff #111111
kirsh|141480-|B-1|the round floor|cafe|m|both|קפה קירש|Kirsh Cafe|#ffffff #111111
romeo|128552|B-1||cafe|s|en|קפה רומיאו|Romeo Coffee|#111111 #ffffff
kerenor|141479-|B-1||clothes|s|he|קרן אור|Keren Or|#ffffff #111111
oshri|69727p|B-1||greens|m|he|אושרי פירות וירקות|Oshri|#ffffff #111111
bose|61943|B-1||electro|s|en|בוס סנטר|BOSE|#ffffff #111111
bostondeli|61944|B-1||deli|s|both|בוסטון דלי|Boston Deli|#ffffff #111111
beautycare|80278|B-1||cosmetics|s|both|ביוטיקר|BeautyCare|#0c0c0c #ffffff
goldi|61962|B-1||rest|s|he|גולדי ועדי|Goldi & Adi|#ffffff #111111
golf|61963|B-1||clothes|m|en|גולף|GOLF|#ffffff #111111
golfco|61964|B-1||home|m|en|גולף אנד קו|GOLF & CO|#ffffff #111111
golfkids|96480|B-1|opposite Super-Pharm|clothes|s|en|גולף קידס|GOLF kids|#ffffff #111111
homecenter|61989|B-1||home|x|he|הום סנטר|Home Center|#ffffff #111111
lohesh|141481-|B-1||rest|s|he|הלוחש לסירים|HaLochesh LaSirim|#ffffff #111111
zamsh|62000|B-1||shoes|s|he|זמש|Zamsh|#ffffff #111111
avivit|61911|B-1||jewels|s|he|אביבית|Avivit|#111927 #ffffff
mesudarot|62042|BS|Dizengoff|cosmetics|s|he|מסודרות|Mesudarot|#ffffff #111111
robotika|69725|B0|entrance floor|toys|s|both|רובוטיקה|Robotika|#ffffff #111111
yaarfeyot|62016|B1||toys|s|he|יער הפיות|Yaar HaFeyot|#ffffff #111111
kleyzemer|62019|B1|north corner, gate 2|music|l|he|כלי זמר|Kley Zemer|#ffffff #111111
loccitane|62021|B1||cosmetics|s|en|ל׳אוקסיטן|L'OCCITANE|#ffffff #111111
lumiere|83563|B1|gate 4|cosmetics|s|both|לומייר|Lumière|#ffffff #111111
lyra|62145|B1||toys|s|both|ליירה, דברים קסומים|Lyra|#d5f2fa #111111
missunshine|82205|B1||clothes|s|en|מיס סנשיין|Miss Sunshine|#c488fd #111111
sothys|62038|B1||health|s|en|מכון יופי סוטיס|Sothys|#4d5965 #ffffff
petbuy|62092|B1||pets|s|both|פט ביי|PetBuy|#ffffff #111111
freaktlv|69721|B1||toys|s|en|פריק תל אביב|FREAK TLV|#111111 #ffffff
zipipaf|141477-|B1||hair|s|he|ציפי פאף|Zipi Paf|#ffffff #111111
kumatoys|62144|B1||toys|s|en|קומה טויס|Kuma Toys|#ffffff #111111
ksp|62119|B1||electro|l|en|קיי אס פי מחשבים|KSP|#ffffff #111111
shiraz|69712|B1|by Kley Zemer|jewels|s|he|שיראז|Shiraz|#ffffff #111111
ivory|61921|B1||electro|m|both|אייבורי מחשבים|Ivory|#ffffff #111111
ayelet|141474-|B1||hair|s|both|איילת ביוטי|Ayelet Beauty|#ffffff #111111
aniplay|141476-|B1||toys|s|he|אני פליי|Ani Play|#ffffff #111111
be|86263|B1|gate 4|pharm|l|en|בי|Be|#ffffff #111111
onlywang|96795|B1|gate 2|home|s|en|דה אונלי וואנג|The Only Wang|#571425 #ffffff
tevanaot|62003|B1||shoes|m|both|טבע נאות|Teva Naot|#ffffff #111111
triangleo|141475=81601|B1||clothes|s|en|טרייאנגל אאוטלט|Triangle Outlet|#ffffff #111111
chao|137814|B1|gate 2|electro|s|en|צ׳או מובייל|Chao Mobile|#ffffff #111111
dmo|62142|B1||electro|s|en|די. אם. או|D.M.O|#111111 #ffffff
tlvpiercing|141473-|B1||hair|s|both|TLV פירסינג|TLV Piercing|#ffffff #111111
mooz|62034|B2||clothes|s|both|מוז|Mooz|#ffffff #111111
myst|62037|B2||toys|s|en|מיסט|THE MYST|#111111 #ffffff
nataly|62055|B2||jewels|s|he|נטלי תכשיטים עתיקים|Nataly antique jewelry|#ffffff #111111
stereo|82852|B2||electro|s|both|סטריאו וקולנוע ביתי|Stereo Scope|#514c49 #ffffff
sidequest|123095|B2||toys|s|en|סייד קווסט|SIDE QUEST|#ffffff #111111
funtoys|62085|B2||toys|s|both|פאן טויס|Fun Toys|#ffffff #111111
fashion21|62084|B2||clothes|s|en|פאשן 21|Fashion 21|#ffffff #111111
petcenter|62093|B2||pets|m|both|פט סנטר|Pet Center|#c6d22a #111111
pizzacards|126990|B2||toys|s|en|פיצה קארד|PIZZA CARDS|#efc83f #111111
planet|62100|B2||hair|s|en|פלאנט טאטו|Planet Tattoo|#000000 #ffffff
psycho|62103|B2||hair|s|en|פסיכו קעקועים|Psycho Tattoo|#000000 #ffffff
perfect|62108|B2||clinic|s|he|פרפקט אסתטיקס|Perfect Aesthetics|#9f7279 #111111
booknetlib|62112|B2||books|m|he|צומת ספרים הספרייה|Booknet|#111111 #ffffff
coolioo|62114|B2||toys|s|en|קוליו|Coolioo|#ffffff #111111
comicaza|62117|B2||books|m|both|קומיקאזה|Comicaza|#ffffff #111111
caligo|62141|B2||hair|s|en|קליגו פירסינג|Caligo piercing|#ffffff #111111
greg|62125|B2|by Roshem|cafe|m|both|קפה גרג|Greg Cafe|#ffffff #111111
circus|62131|B2||clothes|s|both|קרקס|Circus|#ffffff #111111
romano|62133|B2||print|s|he|רומנו, בית מכירות בולים|Romano stamps|#ffffff #111111
ronphone|62134|B2||electro|s|both|רון פון|Ron Phone|#ffffff #111111
retrogame|116841|B2||toys|s|en|רטרו גיים סנטר|Retro Game Center|#ffffff #111111
ats|61928|B2||print|s|en|אמסטרדם אספקת ציוד לקעקועים|ATS Tattoo Supply|#ffffff #111111
anime|82850|B2||toys|s|en|אנימה שופ|ANIME SHOP|#ffffff #111111
artcenter|61939|B2|opposite Top Deck|print|m|both|ארט סנטר|Art Center|#ffffff #111111
arcadia|61940|B2||toys|s|both|ארקדיה|Arcadia|#ffffff #111111
geekshelter|61966|B2||toys|s|en|גיק שלטר|GEEK SHELTER|#ffffff #111111
dental|61980|B2||clinic|s|he|דנטל קליניק, מרפאת שיניים|Dental Clinic|#111111 #ffffff
dani|61983|B2||deli|s|he|דני מעדניה|Dani Delicatessen|#ffffff #111111
dryclean|61984|B2||laundry|s|en|דריי קלין אקספרס|Dry Clean Express|#111111 #ffffff
holyfoot|141472-|B2||shoes|s|he|הולי פוט|Holy Foot|#ffffff #111111
seasun|62071|B2||health|s|both|המרכז לשיזוף, סי סאן|Sea Sun|#ffffff #111111
topdeck|96482|B2|opposite Art Center|toys|m|en|טופ דק|TOP DECK|#ffffff #111111
tipatshemen|62008|B2||health|s|he|טיפת שמן|Tipat Shemen|#ffffff #111111
tribal|62010|B2||hair|s|en|טרייבל טאטו|Tribal Tattoo|#000000 #ffffff
dtb|141470-|B2||clothes|s|en|DTB|DTB|#ffffff #111111
hsn|141471-|B2||clinic|s|both|HSN מרפאת שיניים|HSN|#ffffff #111111
mdc|62151|B2||clinic|s|he|M.D.C דנטל קליניק, מרפאת שיניים|M.D.C|#ffffff #111111
clalit|141468-|B3||clinic|m|both|כללית אסתטיקה|Clalit Aesthetics|#ffffff #111111
memez|80292p|B3||toys|s|he|מימז|Memez|#8d9398 #ffffff
roshem|92317|B3|by Greg|hair|m|he|מספרת ראשם|Roshem|#ffffff #111111
chi|62109|B3||health|s|both|צ׳י, מרכז בריאות סיני|chi|#ffffff #111111
dollar|61990|B3||home|m|he|הכל בדולר|Everything in dollar|#ffffff #111111
hamezion|62044|B3|gate 14|clothes|l|he|המציאון|HaMezion|#ffffff #111111
opticjunior|61998|B3||optic|s|en|ורובל אופטיק ג׳וניור|Optic Junior|#ffffff #111111
escaperoom|80263|B3||toys|m|he|חדר בריחה|Escape Room|#ffffff #111111
wclinic|141469-|B3||clinic|s|en|Wclinic|Wclinic|#ffffff #111111
israelbody|62017|BS|Dizengoff|health|s|both|ישראל בודי|IsraelBody|#000000 #ffffff
steimatzky|62070|BS|Dizengoff|books|m|he|סטימצקי|Steimatzky|#ffffff #111111
aminach|62082|BS|King George|home|l|he|עמינח|Aminach|#ffffff #111111
pingpong|141490-|BS|street|toys|s|both|פינג פונג|Ping Pong|#ffffff #111111
luzz|81134|BS|King George|nuts|s|he|פיצוחי לוז|Luzz Nuts|#ffffff #111111
campy|125152|BS|Dizengoff|clothes|s|en|קמפי|CAMPY|#ffffff #111111
ricochet|62136|BS|Dizengoff, between gates 2 and 4|bikes|m|both|ריקושט|Ricochet|#bfd630 #111111
hapoalim|61952|BS|Dizengoff, gate 2|bank|m|he|בנק הפועלים|Bank Hapoalim|#ffffff #111111
leumi|61953|BS|Dizengoff|bank|m|he|בנק לאומי|Bank Leumi|#0097f0 #111111
gomobile|61965|BS|gate 4|electro|s|en|גומובייל|Go Mobile|#ffffff #111111
happyhour|61992|BS|King George|cosmetics|s|both|הפי האואר|Happy Hour|#ffffff #111111
tabac|69706|BS|gate 6, outside|kiosk|s|both|טבק סנטר|Tabac Center|#111111 #ffffff
triangle|81601|BS|King George, gate 6|clothes|m|en|טריאנגל|Triangle|#ffffff #111111
'''
KEYS = ('key', 'item', 'lvl', 'near', 'kind', 'size', 'sign', 'he', 'en', 'col')
SHUT = {'perfect', 'hsn', 'mdc', 'dental', 'wclinic', 'icc', 'amlaser', 'sothys', 'escaperoom'}      # treatment rooms and the like: a lit window
def shops():
    L = []
    for r in T.strip().split('\n'):
        d = dict(zip(KEYS, r.split('|'))); d['bg'], d['fg'] = d.pop('col').split(); d['b'], d['f'] = d['lvl'][0], d['lvl'][1:]; d['open'] = d['key'] not in SHUT; L.append(d)
    return L
if __name__ == '__main__':
    import sys, collections; L = shops(); print(len(L), 'shops', len({d['key'] for d in L})); print(collections.Counter(d['lvl'] for d in L)); print(collections.Counter(d['kind'] for d in L))
    src = sys.argv[1] if len(sys.argv) > 1 else None
    if src:
        R = list(csv.DictReader(open(src, encoding='utf8'), delimiter='\t')); H = {d['he'].replace('׳', "'") for d in L}
        print('not matched', [r['he'] or r['en'] for r in R if not any((r['he'] or r['en'])[:6].replace('׳', "'") in h or h[:6] in (r['he'] or r['en']) for h in H)])
