"""The shops of Dizengoff Center in December 2026, read from the public list of the Center (283 entries, two shops for adults left out). One line per shop:
key | building and floor (A1 = building A, floor 1; A-1 = below the street; S = own door to the street) | place | kind of room (game/data/rooms.js) | size | sign | name he | name en | board, letters
size: k stall in the corridor, s 4 m, m 6 m, l 9 m, x a big one.   place: gate or neighbour as the Center itself writes it, empty = no hint, then the place in the plan is ours.
sign: he / en / both = what stands over the door.  board, letters = colours until the logo comes (tools/map/brands.tsv).  state: shut = lit window, one cannot go in."""
import os, csv
T = '''
leia|A-1||clothes|s|en|ליה לונדון|Leia London|#f4efe9 #2a2422
mac|A-1||cosmetics|s|en|מאק|MAC|#101010 #ffffff
megasport|A-1||sport|x|both|מגה ספורט|Mega Sport|#d81f2a #ffffff
magnolia|A-1||jewels|s|en|מגנוליה|Magnolia|#f6f1ec #6b4a52
miniso|A-1||home|m|en|מיניסו|MINISO|#d4121a #ffffff
minene|A-1||toys|s|en|מיננה|Minene|#f3ede4 #7d6a58
samsung|A-1||electro|m|en|סמסונג|SAMSUNG|#111317 #ffffff
kravitz|A-1||print|m|both|קרביץ|Kravitz|#f7b500 #1d1d1b
carrefour|A-1||market|x|both|קרפור מרקט|Carrefour market|#ffffff #1e5bb8
rebar|A-1|by Tamnoon|juice|s|en|ריבר|rebar|#8dc63f #ffffff
renuar|A-1||clothes|m|both|רנואר|RENUAR|#ffffff #111111
tamnoon|A-1|by Rebar|clothes|m|both|תמנון|Tamnoon|#ffffff #e2001a
shakoof|A-1||optic|s|he|אופטיקה רואים שקוף|Shakoof|#0a7fc2 #ffffff
urbanica|A-1||clothes|m|en|אורבניקה|URBANICA|#ffffff #111111
oshioshi|A-1||asian|s|both|אושי אושי|Oshi Oshi|#17181a #e6322b
ing|A-1||sport|s|en|אי אן ג׳י|ING|#101114 #f4f4f4
bug|A-1||electro|m|en|באג|Bug|#e4002b #ffffff
buydigital|A-1||electro|m|both|ביי דיגיטל|Buy Digital|#1f1f24 #37a6ff
delta|A-1||clothes|m|both|דלתא|Delta|#ffffff #d6001c
daniel|A-1||bags|m|he|דניאל, ארנקים תיקים מזוודות|Daniel|#5a2a1a #f3e2c0
holmes|A-1||gym|x|en|הולמס פלייס|Holmes Place|#17242c #ffffff
hummuseliyahu|A-1||hummus|s|he|חומוס אליהו|Hummus Eliyahu|#f5c518 #1c1c1c
yummy|A-1|by Hummus Eliyahu|asian|s|en|יאמי יאמי|Yummy Yummy|#e8472b #fff2d8
bloom|A-1|by Carrefour|flowers|s|both|בלום|Bloom|#20402e #f3e9d8
vardinon|A-1||home|m|both|ורדינון|VARDINON|#f5f2ec #7b2038
outsiders|A-1||sport|s|en|אאוטסיידרס|Outsiders|#1b1c1e #f28c1c
yifrat|A1||jewels|s|he|יפרט תכשיטים|Yifrat|#f7f3ec #8a6a30
laline|A1||cosmetics|s|both|ללין|Laline|#f8f6f2 #7a6a58
mobicell|A1||electro|k|en|מובי סל|Mobi Cell|#1a4f9c #ffffff
pais|A1||kiosk|k|he|מפעל הפיס|Pais|#e30613 #ffffff
ruthie|A1||tailor|s|he|מתפרת רותי שופ|Ruthie Shop Seamstress|#7a3c5e #fff4e6
noxou|A1||sweet|k|en|נוקסו|Noxou|#2a1b16 #f2c94c
newera|A1||clothes|s|en|ניו ארה|NEW ERA|#111111 #ffffff
nike|A1|also floor 2|sport|x|en|נייקי|NIKE|#111111 #ffffff
grassshoes|A1||shoes|s|en|נעלי גראס|Grass Fashion Shoes|#ffffff #1e1e1e
sunglasshut|A1||optic|s|en|סאנגלאס האט|Sunglass Hut|#111111 #ffffff
softcookies|A1|gate 3|sweet|s|en|סופט קוקיז|Soft Cookies|#f6d6d6 #6a3420
hafif|A1|by Zara|hair|s|he|סטודיו חפיף|Studio Hafif|#1a1a1a #e8d9c0
celio|A1||clothes|s|en|סליו|celio*|#ffffff #1d1d1b
adis|A1|gate 1|pizza|s|he|עדיז פיצה|Adi's Pizza|#c4161c #ffe9b8
candyworld|A1||sweet|m|he|עולם הממתקים|Candy World|#ff5fa2 #ffffff
footlocker|A1||shoes|m|en|פוט לוקר|Foot Locker|#111111 #ffffff
fox|A1||clothes|l|en|פוקס|FOX|#ffffff #e30613
fix|A1||clothes|s|en|פיקס|FIX|#ffffff #ee3a80
tiger|A1|gate 3|home|m|en|פליינג טייגר|Flying Tiger Copenhagen|#ffffff #111111
femina|A1||clothes|s|both|פמינה|Femina|#f7eeee #b0486a
partner|A1||electro|k|both|פרטנר|partner|#ffffff #00a6b2
franco|A1||shoes|s|both|פרנקו נעליים|Franco Shoes|#efe6da #3a2a20
quiksilver|A1||clothes|s|en|קוויק סילבר|Quiksilver|#ffffff #111111
cookandbake|A1||home|s|both|קוק אנד בייק|Cook and Bake|#ffffff #d4442a
kiehls|A1||cosmetics|s|en|קילס|Kiehl's|#ffffff #1c1c1c
castrow|A1|King George corner, gate 7|clothes|x|en|קסטרו נשים וילדים|CASTRO|#141414 #b9bcc0
kaktus|A1||flowers|k|he|קקטוס|Kaktus|#2f7a4a #ffffff
lemke|A1||optic|m|en|קרולינה למקה ברלין|CAROLINA LEMKE BERLIN|#0c0c0c #ffffff
carters|A1||toys|m|en|קרטרס|carter's|#ffffff #1b75bc
rubybay|A1||jewels|s|both|רובי ביי|Ruby Bay|#7a1030 #ffffff
shaniyaakobi|A1||jewels|k|he|שני יעקבי|Shani Yaakobi|#efe3d6 #5a3a2a
tikhatikim|A1||bags|s|he|תיק התיקים|Tik HaTikim|#8a5a34 #ffffff
adidas|A1||sport|l|en|אדידס|adidas|#111111 #ffffff
allmobile|A1||electro|k|en|אול מובייל|All Mobile|#e2432a #ffffff
halperin|A1||optic|m|both|אופטיקה הלפרין|Halperin|#ffffff #1b5fae
halperiny|A1||optic|s|he|הלפרין לצעירים|Halperin young|#1b5fae #ffffff
opatra|A1||cosmetics|s|en|אופטרה|OPATRA|#1a1a1e #d9b36a
eyeconic|A1||home|s|en|אייקוניק|Eyeconic|#fff2cc #2a2a2a
ilmakiage|A1||cosmetics|s|en|איל מקיאג׳|IL MAKIAGE|#0d0d0d #ffffff
intima|A1||clothes|s|both|אינטימה|Intima|#f8ecec #a02048
erroca|A1|gate 5|optic|m|en|אירוקה|ERROCA|#101010 #f2f2f2
itay|A1||clothes|s|en|איתי ברנדס|ITAY BRANDS|#17181c #ffffff
alice|A1||jewels|s|en|אליס בוטיק פירסינג|Alice Boutique Piercing|#f3d9e4 #3a2030
americaneagle|A1||clothes|l|en|אמריקן איגל|AMERICAN EAGLE|#ffffff #1a2f5a
swear|A1||clothes|s|en|אס וור|S.Wear|#ffffff #222222
assaftomer|A1||jewels|s|he|אסף ותומר|Assaf & Tomer|#111111 #e6c97a
afrodita|A1||clothes|s|both|אפרודיטה|Afrodita|#ffffff #b01e6a
xray|A1||optic|s|en|אקס ריי|X-RAY|#141414 #e4e4e4
aroma|A1||cafe|m|both|ארומה|aroma espresso bar|#1a1a1a #e30b17
aerie|A1||clothes|s|en|ארי|aerie|#ffffff #1f3a5a
beverly|A1||clothes|s|en|בוורלי הילס פולו קלאב|Beverly Hills Polo Club|#12284a #ffffff
boarderline|A1||sport|s|en|בורדר ליין|BoarderLine|#17181a #ffffff
bfresh|A1||juice|s|en|בי פרש|B Fresh|#f28c1c #ffffff
billabong|A1||clothes|s|en|בילבונג|BILLABONG|#ffffff #111111
brownies|A1|by Zara|clothes|s|en|בראוניז|Brownies|#f1e4d3 #5a3420
bathbody|A1||cosmetics|m|en|בת׳ אנד באדי וורקס|Bath & Body Works|#ffffff #1f3f8a
joya|A1||jewels|s|en|ג׳ויה תכשיטים|JOYA|#f6f1ea #8a6d3b
gentleman|A1||bags|s|en|ג׳נטלמן|Gentleman|#1d2a3a #e8dcc0
grass|A1|gate 5|jewels|s|en|גראס|Grass|#e9efe4 #2f5a36
dickies|A1||clothes|s|en|דיקיס|Dickies|#1c2b4f #ffffff
hoodies|A1|gate 3|clothes|m|en|הודיס|HOODIES|#ffffff #111111
vans|A1||shoes|m|en|ואנס|VANS|#111111 #ffffff
werubel|A1||optic|s|he|ורובל אופטיק בוטיק|Werubel|#17181a #ffffff
zara|A1|by the north bridge|clothes|x|en|זארה|ZARA|#111111 #ffffff
havaya|A1||toys|k|he|חוויה|Havaya|#5a3a9a #ffffff
tailorexpress|A1|gate 1|tailor|s|he|חייט אקספרס|Tailor Express|#1f4f8a #ffffff
tailordavid|A1||tailor|s|he|חייט דויד|Tailor David|#ffffff #1a1a1a
xiaomi|A1|gate 7|electro|m|en|שיאומי|xiaomi|#ff6900 #ffffff
topten|A1||bags|m|en|טופ טן|TOP TEN|#111111 #ff3fa4
traffic|A1||clothes|s|en|טראפיק|TRAFFIC|#ffffff #d81e2a
sgi|A1||jewels|s|he|יהלומי ש.ג.י|S.G.I Diamonds|#101820 #d7b56d
yogo|A2||gelato|k|both|יוגו|Yogo|#f6f7f2 #d3468a
uniqa|A2||clothes|s|both|יוניקה בגדי ים|Uniqa Swimwear|#dff1f4 #0f6a86
lego|A2||toys|m|en|לגו|LEGO|#e3000b #ffffff
lagalleria|A2||clothes|s|en|לה גלריה|LA GALLERIA|#1c1a1a #e9dcc8
michaels|A2||home|s|en|מיכאלס גיפטס|Michael's gifts|#20406a #ffe08a
daisy|A2||home|m|he|מרכז המתנות דיזי שופס|Daisy Gifts Center|#ffcf3a #3a2a6a
mishkafashim|A2||optic|s|he|משקפשים|Mishkafashim|#e94e77 #ffffff
newlab|A2||electro|s|both|ניו לאב מעבדת מחשבים|New Lab|#12385a #7fd6ff
nailscollege|A2||hair|s|en|ניילס קולג׳|Nails College|#f6e0e8 #b0205a
nimrod|A2||shoes|s|both|נימרוד|Nimrod|#f3ede2 #7a2f1c
sweettime|A2||sweet|s|en|סוויט טיים|Sweet Time|#ff7bb0 #fff7d6
thai|A2||health|s|both|עיסוי תאילנדי|Thai Massage|#5a2a62 #f3d48a
pullbear|A2|by the north bridge|clothes|x|en|פול אנד בר|PULL&BEAR|#151515 #ffffff
foxhome|A2||home|l|en|פוקס הום|FOX HOME|#ffffff #111111
fetish|A2||hair|s|en|פטיש קעקועים|Fetish Tattoo|#101010 #d8202a
agvania|A2|by Carolina Lemke|pizza|m|he|פיצה עגבניה|Pizza Agvania|#c9201f #ffffff
fixmobile|A2||electro|s|en|פיקס מובייל|Fix Mobile|#0f8a5f #ffffff
freakshow|A2||hair|s|en|פריק שואו|Freak Show|#2a0f3a #ff4fd8
camera|A2||electro|m|both|קאמרה|Camera|#ffffff #f07f1a
castrom|A2|King George corner|clothes|x|en|קסטרו גברים וילדים|CASTRO|#141414 #b9bcc0
lemkeopt|A2|between Brurya and Pizza Agvania|optic|s|en|קרולינה למקה אופטומטריסט|CAROLINA LEMKE|#0c0c0c #ffffff
tomer|A2||gallery|s|he|תומר פוסטרים|Tomer Posters|#f4c20d #1a1a1a
temi|A2||jewels|s|both|תמי|TEMI|#f7f2ea #5a4632
ninetofive|A2||optic|s|en|תשע עד חמש|9to5|#e8f0ea #1f4a3a
yves|A2||cosmetics|s|en|איב רושה|YVES ROCHER|#ffffff #0b7a3b
idigital|A2||electro|m|en|איי דיגיטל|iDigital|#f5f5f7 #1d1d1f
alto|A2||shoes|s|en|אלטו איטליה|Alto Italia|#1a1a1a #cfae6a
bigsize|A2||clothes|s|both|ביג סייז|Big Size|#17335a #ffffff
bentime|A2||jewels|s|both|בן טיים|Ben Time|#0f1f3a #e6d3a0
discount|A2||bank|m|both|בנק דיסקונט|Discount Bank|#008f5a #ffffff
mizrahi|A2||bank|m|he|בנק מזרחי טפחות|Mizrahi Tefahot|#ffffff #f58220
brurya|A2|by Carolina Lemke|home|m|he|ברוריה|Brurya|#f6c9d0 #8a1a3a
dimsum|A2||asian|s|en|דים סאם שופ|DIM SUM SHOP|#111111 #ffffff
discenter|A2||music|m|he|דיסק סנטר|Disc Center|#111111 #ffe000
mashbir|A2||clothes|x|he|המשביר לצרכן|HaMashbir|#ffffff #b0122a
weshoes|A2||shoes|m|en|ווישוז|WeShoes|#ffffff #111111
vet|A2||clinic|s|he|וטרינר בסנטר|Medical Vet|#e8f6f4 #0f7a78
purplebeard|A2||clothes|s|en|זקן סגול|PURPLE BEARD|#2a1238 #c08cff
tonyvespa|A2||pizza|s|en|טוני וספה|TONY VESPA|#d21f2a #ffffff
ahava|A2||cosmetics|s|en|אהבה|AHAVA|#ffffff #2a4a6a
kitan|A3||home|m|he|כיתן|Kitan|#ffffff #1f3a6a
lametayel|A3||sport|l|he|למטייל|LaMetayel|#0f5a3c #ffffff
mcdonalds|A3||burger|l|en|מקדונלד׳ס|McDonald's|#7a1418 #ffffff
kayamut|A3|left of Shilav|library|m|he|מרכז קיימות עירוני|City Sustainability Centre|#3a7a3c #f3f6e4
nintendo|A3||toys|m|en|נינטנדו|Nintendo|#e60012 #ffffff
soho|A3||home|l|en|סוהו|SOHO|#ffffff #111111
speedo|A3||sport|s|en|ספידו|speedo|#ffffff #e2001a
fixmobiles|A3||electro|k|en|פיקס מובייל|Fix Mobile|#0f8a5f #ffffff
parcelhome|A3|by SOHO|kiosk|s|en|פרסל הום|Parcel Home|#ffb400 #1a1a1a
booknet|A3||books|m|he|צומת ספרים|Tzomet Sfarim|#e4002b #ffffff
change|A3||bank|s|en|צ׳יינג׳|CHANGE|#0f3a6a #ffe04a
levcinema|A3|above Castro|cinema|x|en|קולנוע לב|lev TEL AVIV|#ece4d6 #d81e28
crocs|A3||shoes|m|en|קרוקס|crocs|#ffffff #1c8a3c
shilav|A3||toys|m|he|שילב|Shilav|#ffffff #1a8ac0
opticana|A3||optic|m|both|אופטיקנה|Opticana|#ffffff #d8232a
amlaser|A3||health|s|en|אמריקן לייזר|American Laser|#ffffff #d0307a
georges|A3||clothes|s|he|ג׳ורג׳ס|Georges|#1c1c1c #e8dcc8
gali|A3||shoes|m|he|גלי|Gali|#f58220 #ffffff
drgav|A3||home|m|both|דוקטור גב|Dr Gav|#0f4a8a #ffffff
decada|A3||electro|s|both|דקדה סנטר|Decada Center|#1c1c1c #ff9a2a
trekmarket|A3||sport|s|both|טרק מרקט|Trek Market|#c8481c #ffffff
yakyak|A3||sport|s|en|יאקיאק|YakYak|#1f7ab0 #ffffff
icc|A3||clinic|m|he|המרכז הישראלי לקוסמטיקה מקצועית|ICC|#f4f0ea #6a4a7a
outline|A3||clothes|s|en|אאוטליין|OUTLINE|#101010 #ffffff
laryna|A2|corridor by Brurya|cosmetics|s|both|לרינה בוטיק|Laryna boutique|#efdfe6 #5a2a4a
chase|A1|gate 7|toys|s|en|צ׳ייס|Chase|#141a2a #ffd02a
triumph|A1|gate 7|clothes|s|en|טריומף|Triumph|#ffffff #c8102e
nursery|AS|gate 7, King George|flowers|s|he|משתלה אורבנית|Urban Nursery|#2f5a34 #f3ead6
newdeli|AS|gate 7, King George|deli|s|both|ניו דלי|New Deli|#e9b62a #1a1a1a
sacara|AS|Dizengoff|cosmetics|m|en|סקארה|Sacara|#0c0c0c #ffffff
photocenter|AS|Dizengoff|print|s|he|פוטו סנטר|Photo Center|#ffd400 #d8121c
chihuahua|AS|gate 1, outside|rest|s|both|צ׳יוואווה|Chihuahua|#1f7a5a #ffd9a0
roladin|AS|Dizengoff|bakery|m|both|רולדין|Roladin|#1c1c1c #e8c98a
april|AS|Dizengoff|cosmetics|m|both|אפריל|APRIL|#e6007e #ffffff
twentyfour|AS|Dizengoff, by the south bridge|clothes|m|en|טוונטי פור סבן|TWENTYFOURSEVEN|#0e0e0e #dfe2e4
goodpharm|AS|Dizengoff, between gates 5 and 3|pharm|m|both|גוד פארם|Good Pharm|#e4002b #ffffff
golbary|AS|Dizengoff, gate 3|clothes|m|en|גולברי|GOLBARY|#ffffff #111111
dynamica|AS|Dizengoff, gate 3|electro|s|both|דינמיקה סלולר|Dynamica|#f47a1f #ffffff
usbeva|B-1||home|s|he|יו סבן|U Seven|#1f1f1f #ffffff
minigood|B-1||home|s|en|מיני גוד|MINI GOOD|#ff5a4a #ffffff
naturapil|B-1||health|s|both|נאטורפיל|Naturapil|#e9f3e2 #2f7a3a
naaman|B-1||home|m|both|נעמן|Naaman|#ffffff #1a2f5a
superpharm|B-1|opposite Golf Kids|pharm|x|en|סופר פארם|SUPER-PHARM|#ffffff #0f58b0
sancenter|B-1||electro|s|both|סנסנטר|SanCenter|#2a2a30 #ffb02a
puzzleland|B-1||toys|s|both|פאזלנד|Puzzleland|#5a2a8a #ffd42a
pangea|B-1||clothes|s|both|פנגאה|Pangea|#c9a878 #2a1a12
frid|B-1||home|m|he|פריד|Frid|#ffffff #2a3ab0
kirsh|B-1|the round floor|cafe|m|he|קפה קירש|Kirsh Cafe|#7a1420 #ffe9c8
romeo|B-1||cafe|s|en|קפה רומיאו|Romeo Coffee|#1a1a1a #e8a0a0
kerenor|B-1||clothes|s|he|קרן אור|Keren Or|#fff0c0 #a0601a
oshri|B-1||greens|m|he|אושרי פירות וירקות|Oshri|#2f8a34 #ffffff
bose|B-1||electro|s|en|בוס סנטר|BOSE|#111111 #ffffff
bostondeli|B-1||deli|s|both|בוסטון דלי|Boston Deli|#14305a #ffffff
beautycare|B-1||cosmetics|s|both|ביוטיקר|BeautyCare|#ffffff #d0307a
goldi|B-1||nuts|s|he|גולדי ועדי|Goldi & Adi|#f0b41c #5a1a10
golf|B-1||clothes|m|en|גולף|GOLF|#ffffff #111111
golfco|B-1||home|m|en|גולף אנד קו|GOLF & CO|#ffffff #111111
golfkids|B-1|opposite Super-Pharm|clothes|s|en|גולף קידס|GOLF kids|#ffffff #1f8ac0
homecenter|B-1||home|x|he|הום סנטר|Home Center|#f58220 #ffffff
lohesh|B-1||rest|s|he|הלוחש לסירים|HaLochesh LaSirim|#3a5a2a #f6ecd2
zamsh|B-1||shoes|s|he|זמש|Zamsh|#6a3a20 #f3e4c8
avivit|B-1||jewels|s|he|אביבית|Avivit|#f2d8e2 #7a2040
mesudarot|BS|Dizengoff|cosmetics|s|he|מסודרות|Mesudarot|#f6c8c8 #a01a3a
robotika|B0|entrance floor|toys|s|both|רובוטיקה|Robotika|#1f5fa8 #ffffff
yaarfeyot|B1||toys|s|he|יער הפיות|Yaar HaFeyot|#5a3a8a #f8e2ff
kleyzemer|B1|north corner, gate 2|music|l|he|כלי זמר|Kley Zemer|#1c1a19 #ff7a1c
loccitane|B1||cosmetics|s|en|ל׳אוקסיטן|L'OCCITANE|#f4c21c #16284a
lumiere|B1|gate 4|cosmetics|s|both|לומייר|Lumière|#f2ece2 #6a5030
lyra|B1||toys|s|both|ליירה, דברים קסומים|Lyra|#1a1438 #e8c86a
missunshine|B1||clothes|s|en|מיס סנשיין|Miss Sunshine|#ffd23a #d8307a
sothys|B1||health|s|en|מכון יופי סוטיס|Sothys|#ffffff #1a2a4a
petbuy|B1||pets|s|both|פט ביי|PetBuy|#ff8a1c #ffffff
freaktlv|B1||toys|s|en|פריק תל אביב|FREAK TLV|#101010 #7aff3a
zipipaf|B1||hair|s|he|ציפי פאף|Zipi Paf|#ffd6e8 #8a1a5a
kumatoys|B1||toys|s|en|קומה טויס|Kuma Toys|#ffcc33 #5a2a10
ksp|B1||electro|l|en|קיי אס פי מחשבים|KSP|#e30613 #ffffff
shiraz|B1|by Kley Zemer|jewels|s|he|שיראז|Shiraz|#6a1030 #f3d9a0
ivory|B1||electro|m|both|אייבורי מחשבים|Ivory|#0f4a9a #ffffff
ayelet|B1||hair|s|he|איילת ביוטי|Ayelet Beauty|#f7e6ea #a03a5a
aniplay|B1||toys|s|he|אני פליי|Ani Play|#1fb0c8 #fff04a
be|B1|gate 4|pharm|l|en|בי|Be|#ffffff #7a2a8a
onlywang|B1|gate 2|home|s|en|דה אונלי וואנג|The Only Wang|#c8102e #ffe08a
tevanaot|B1||shoes|m|both|טבע נאות|Teva Naot|#ffffff #6a7a2a
triangleo|B1||clothes|s|en|טרייאנגל אאוטלט|Triangle Outlet|#111111 #f04a2a
chao|B1|gate 2|electro|s|en|צ׳או מובייל|Chao Mobile|#1a1a3a #4adcff
dmo|B1||electro|s|en|די. אם. או|D.M.O|#1a1a1a #ff5a1c
tlvpiercing|B1||hair|s|en|TLV פירסינג|TLV Piercing|#141414 #ffffff
mooz|B2||home|s|both|מוז|Mooz|#ffe14a #1a1a1a
myst|B2||toys|s|en|מיסט|THE MYST|#1a0f2a #b98cff
nataly|B2||jewels|s|he|נטלי תכשיטים עתיקים|Nataly antique jewelry|#3a2418 #e8c98a
stereo|B2||electro|s|both|סטריאו וקולנוע ביתי|Stereo Scope|#15181c #e8e8e8
sidequest|B2||toys|s|en|סייד קווסט|SIDE QUEST|#1f2a4a #7affc0
funtoys|B2||toys|s|both|פאן טויס|Fun Toys|#ff4a4a #fff04a
fashion21|B2||clothes|s|en|פאשן 21|Fashion 21|#ffffff #111111
petcenter|B2||pets|m|both|פט סנטר|Pet Center|#0f6ab0 #ffffff
pizzacards|B2||toys|s|en|פיצה קארד|PIZZA CARDS|#d8202a #ffd23a
planet|B2||hair|s|en|פלאנט טאטו|Planet Tattoo|#101418 #58c8ff
psycho|B2||hair|s|en|פסיכו קעקועים|Psycho Tattoo|#141414 #ff3a3a
perfect|B2||clinic|s|he|פרפקט אסתטיקס|Perfect Aesthetics|#ffffff #8a6a9a
booknetlib|B2||books|m|he|צומת ספרים, הספרייה|Tzomet Sfarim Library|#e4002b #ffffff
coolioo|B2||toys|s|en|קוליו|Coolioo|#2ad0c8 #1a1a3a
comicaza|B2||books|m|both|קומיקאזה|COMIKAZA|#ffd400 #d8121c
caligo|B2||hair|s|en|קליגו פירסינג|Caligo piercing|#1a1418 #e0b0ff
greg|B2|by Roshem|cafe|m|both|קפה גרג|Greg Cafe|#3a1a12 #f0e0c8
circus|B2||clothes|s|both|קרקס|Circus|#d81e3a #ffe9a0
romano|B2||print|s|he|רומנו, בית מכירות בולים|Romano stamps|#1f3a2a #e8d8a8
ronphone|B2||electro|s|both|רון פון|Ron Phone|#ffffff #1a1a1a
retrogame|B2||toys|s|en|רטרו גיים סנטר|Retro Game Center|#20104a #ff5ad0
ats|B2||print|s|en|אמסטרדם ציוד לקעקועים|ATS Tattoo Supply|#141414 #f0f0f0
anime|B2||toys|s|en|אנימה שופ|ANIME SHOP|#ff6aa8 #ffffff
artcenter|B2|opposite Top Deck|print|m|both|ארט סנטר|Art Center|#ffffff #d8202a
arcadia|B2||toys|s|both|ארקדיה|Arcadia|#2a1a5a #ffd24a
geekshelter|B2||toys|s|en|גיק שלטר|GEEK SHELTER|#2a3a1a #d8ff5a
dental|B2||clinic|s|he|דנטל קליניק, מרפאת שיניים|Dental Clinic|#ffffff #1f8ab0
dani|B2||deli|s|he|דני מעדניה|Dani Delicatessen|#a01a20 #ffe8b0
dryclean|B2||laundry|s|en|דריי קלין אקספרס|Dry Clean Express|#1f6ab8 #ffffff
holyfoot|B2||shoes|s|en|הולי פוט|Holy Foot|#1a1a1a #ffffff
seasun|B2||health|s|both|סי סאן, המרכז לשיזוף|Sea Sun|#ff9a1c #ffffff
topdeck|B2|opposite Art Center|toys|m|en|טופ דק|TOP DECK|#12203a #ffb02a
tipatshemen|B2||health|s|he|טיפת שמן|Tipat Shemen|#efe7d2 #6a4a1a
tribal|B2||hair|s|en|טרייבל טאטו|Tribal Tattoo|#101010 #e8c040
dtb|B2||clothes|s|en|DTB|DTB|#1a1a1a #ffffff
hsn|B2||clinic|s|he|מרפאת שיניים HSN|HSN|#ffffff #1a5a9a
mdc|B2||clinic|s|he|דנטל קליניק M.D.C|M.D.C|#eaf4fa #1a4a7a
clalit|B3||clinic|m|he|כללית אסתטיקה|Clalit Aesthetics|#ffffff #00a0c8
memez|B3||toys|s|both|מימז|Memez|#ffe04a #1a1a1a
roshem|B3|by Greg|hair|m|he|מספרת ראשם|Roshem|#1a1a1a #f0f0f0
chi|B3||health|s|both|chi מרכז בריאות סיני|chi|#f0ebe0 #9a1a1a
dollar|B3||home|m|he|הכל בדולר|Everything in dollar|#ffde2a #c8121c
hamezion|B3|gate 14|clothes|l|he|המציאון|HaMezion|#e8e2d2 #2a5a3a
opticjunior|B3||optic|s|en|ורובל אופטיק ג׳וניור|Optic Junior|#ff8a3a #ffffff
escaperoom|B3||toys|m|he|חדר בריחה|Escape Room|#141014 #ffb01c
wclinic|B3||clinic|s|en|Wclinic|Wclinic|#f7f3ee #7a5a4a
israelbody|BS|Dizengoff|health|s|both|ישראל בודי|IsraelBody|#1a1a1a #e8202a
steimatzky|BS|Dizengoff|books|m|he|סטימצקי|Steimatzky|#ffffff #c8102e
aminach|BS|King George|home|l|he|עמינח|Aminach|#ffffff #0f3f8a
pingpong|BS|street|toys|s|both|פינג פונג|Ping Pong|#ff5a2a #ffffff
luzz|BS|King George|nuts|s|he|פיצוחי לוז|Luzz Nuts|#8a4a1a #ffe6b0
campy|BS|Dizengoff|clothes|s|en|קמפי|CAMPY|#f2eee4 #1a1a1a
ricochet|BS|Dizengoff, between gates 2 and 4|bikes|m|both|ריקושט|Ricochet|#d8202a #ffffff
hapoalim|BS|Dizengoff, gate 2|bank|m|he|בנק הפועלים|Bank Hapoalim|#ffffff #e4002b
leumi|BS|Dizengoff|bank|m|he|בנק לאומי|Leumi|#0b3a8a #ffffff
gomobile|BS|gate 4|electro|s|en|גומובייל|Go Mobile|#1a1a1a #3affc0
happyhour|BS|King George|cosmetics|s|both|הפי האואר|Happy Hour|#5a1a4a #ffc0f0
tabac|BS|gate 6, outside|kiosk|s|both|טבק סנטר|Tabac Center|#2a4a2a #ffffff
triangle|BS|King George, gate 6|clothes|m|en|טריאנגל|Triangle|#111111 #f04a2a
'''
KEYS = ('key', 'lvl', 'near', 'kind', 'size', 'sign', 'he', 'en', 'col')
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
