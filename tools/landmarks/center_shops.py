"""The shops of Dizengoff Center in December 2026, read from the public list of the Center itself (www.dizengof-center.co.il/shops, 31 Dec 2026: 284 entries; three shops for adults are not in the game: 62076, 80200 and 62085, in whose place stands a dark shop without a name, shut1). One line per shop:
key | item | building and floor (A1 = building A, floor 1; A-1 = below the street; S = own door to the street) | place | kind of room (game/data/rooms.js) | size | sign | name he | name en | board, letters | times
item: number of the shop in that list; its picture there is the real logo, cell c<item> of game/assets/tex/logos_center (tools/signs/sheet.py).  123=456 or 123=key: the logo of that shop or of game/data/brands.js.  141486 (Quiksilver) and 141491 (Shani Jacobi, whose own page names the stand opposite Zara) come from the pages of the brands.  123p: the picture shows the front, board and letters like there.  123-: no picture, plain name in black on white.
size: k stall in the corridor, s 4 m, m 6 m, l 9 m, x a big one.   place: gate or neighbour as the Center itself writes it, empty = no hint, then the place in the plan is ours.
sign: he / en / both = what stands over the door where there is no logo.  board = ground of the logo picture (white under a dark mark without ground, black under a light one).  times: Sunday to Thursday (five values when the days differ) / Friday / Saturday as the shop gives them, x = closed, 17.9 = half an hour after the end of Shabbat at the end of December; empty = the hours of the house."""
import os, csv
T = '''
leia|62026|A-1||clothes|s|en|ליה לונדון|Leia London|#ffffff #111111|10-21.5/10-15
mac|62029|A-1||cosmetics|s|en|מאק|MAC|#000000 #ffffff|10-21.5/9-16
megasport|62031|A-1||sport|x|both|מגה ספורט|Mega Sport|#ffffff #111111|9.5-21.5/9-15/18.4-23
magnolia|62032|A-1||jewels|s|en|מגנוליה|Magnolia|#ffffff #111111|9.5-21.5/9.5-15.5
miniso|62036|A-1||home|m|en|מיניסו|MINISO|#ffffff #111111|9.5-21.5/9-15.5/x
samsung|62073|A-1||electro|m|en|סמסונג|SAMSUNG|#ffffff #111111|9.5-21.5/9-14.5
kravitz|62127|A-1||print|m|both|קרביץ|Kravitz|#ffffff #111111|9.5-21.5/9.5-15
carrefour|81160|A-1||market|x|both|קרפור מרקט|Carrefour market|#ffffff #111111|8-21,8-21,8-21,8-22,8-22/7-16.5/x
rebar|62135|A-1|by Tamnoon|juice|s|en|ריבר|rebar|#ffffff #111111|8-22/8-15/15-22
renuar|62137|A-1||clothes|m|both|רנואר|RENUAR|#0d140c #ffffff|10-22/9-16.5
tamnoon|92278|A-1|by Rebar|clothes|m|both|תמנון|Tamnoon|#000000 #ffffff|9-21.5/9-15
shakoof|61916|A-1||optic|s|he|אופטיקה רואים שקוף|Shakoof|#111111 #ffffff|9.75-19.5/9.75-14.5
urbanica|128302|A-1||clothes|m|en|אורבניקה|URBANICA|#ffffff #111111|10-21/0-15
oshioshi|84684|A-1||asian|s|both|אושי אושי|Oshi Oshi|#000000 #ffffff|10-21/10-15
ing|83606|A-1||sport|s|en|אי אן ג׳י|ING|#ffffff #111111|9-21/9-15
bug|61941|A-1||electro|m|en|באג|Bug|#ffffff #111111|9-22/9-15
buydigital|129084|A-1||electro|m|en|ביי דיגיטל|Buy Digital|#ebe6dc #5f78f0|10-20/10-15
delta|61979|A-1||clothes|m|both|דלתא|Delta|#6eb43f #111111|9-22/9-14/17.9-23
daniel|61981|A-1||bags|m|he|דניאל, ארנקים, תיקים, מזוודות|Daniel|#000000 #ffffff|10-20.5/9.5-13.5
holmes|61988|A-1||gym|x|en|הולמס פלייס|Holmes Place|#cf371f #ffffff|6-23/7-19/9-22
hummuseliyahu|69713|A-1||hummus|s|he|חומוס אליהו|Hummus Eliyahu|#111111 #ffffff|10-21/9-16
yummy|122427|A-1|by Hummus Eliyahu|gelato|s|en|יאמי יאמי|Yummy Yummy|#ffffff #111111|10-22/9-15
bloom|77289|A-1|by Carrefour|flowers|s|both|בלום|Bloom|#ffffff #111111|10-20/9-15/x
vardinon|128965|A-1||home|m|both|ורדינון|VARDINON|#ffffff #111111|9-21.5/9.5-14.5
outsiders|122428|A-1||sport|s|en|אאוטסיידרס|Outsiders|#ffffff #111111|9.5-21/9-14.5
yifrat|141488-|A1||jewels|s|he|יפרט תכשיטים|Yifrat|#ffffff #111111|
laline|141485=laline|A1||cosmetics|s|both|ללין|Laline|#ffffff #111111|
mobicell|96476|A1||electro|k|en|מובי סל|Mobi Cell|#ffffff #111111|9.5-21.5/8.75-16/17.9-23
pais|62043|A1||kiosk|k|he|מפעל הפיס|Pais|#ffffff #111111|9-21/9-15
ruthie|62053|A1||tailor|s|he|מתפרת רותי שופ|Ruthie Shop Seamstress|#ffffff #111111|10-20,10-20,10-20.33,10-20,10-20/10-15
noxou|69724|A1||electro|k|en|נוקסו|Noxou|#ffffff #111111|10-21/9-16
newera|62056|A1||clothes|s|en|ניו ארה|NEW ERA|#ffffff #111111|9.5-21/9-15
nike|62062|A1|also floor 2|sport|x|en|נייקי|NIKE|#ffffff #111111|9.5-22/9-15/10-23
grassshoes|61969|A1||shoes|s|en|נעלי גראס|Grass Fashion Shoes|#ffffff #111111|9-20/9-15
sunglasshut|69722|A1||optic|s|en|סאנגלאס האט|Sunglass Hut|#ffffff #111111|10-21/9-16
softcookies|69692|A1|gate 3|sweet|s|en|סופט קוקיז|Soft Cookies|#ffffff #111111|10-21/9-16
hafif|61927|A1|by Zara|hair|s|he|סטודיו חפיף|Studio Hafif|#ffffff #111111|9-19,x,9-19,9-19,9-19/8.5-15
celio|84419|A1||clothes|s|en|סליו|celio*|#ffffff #111111|9.5-22/9-14.5/18.4-23
adis|62078|A1|gate 1|pizza|s|he|עדיז פיצה|Adi's Pizza|#fff9eb #111111|10-21/9-16
candyworld|62080|A1||sweet|m|he|עולם הממתקים|Candy World|#ffffff #111111|9-22/9-15
footlocker|62087|A1||shoes|m|en|פוט לוקר|Foot Locker|#231f20 #ffffff|9.5-22/9-15.5
fox|62090|A1||clothes|l|en|פוקס|FOX|#ffffff #111111|9.5-21.5/9.5-14/17.9-22
fix|62097|A1||clothes|s|en|פיקס|FIX|#000000 #ffffff|9.5-22/9.5-16
tiger|80495|A1|gate 3|home|m|en|פליינג טייגר|Flying Tiger Copenhagen|#ffffff #111111|9.5-22/9-16/18.4-23
femina|62102|A1||clothes|s|both|פמינה|Femina|#ffffff #111111|9.5-21.5/9.5-15.5
partner|62104|A1||electro|k|both|פרטנר|partner|#2dd5c4 #111111|9.5-21/9-15
franco|62107|A1||shoes|s|both|פרנקו נעליים|Franco Shoes|#ffffff #111111|9.5-20/9.5-15
quiksilver|141486|A1||clothes|s|en|קוויק סילבר|Quiksilver|#ffffff #111111|
cookandbake|62118|A1||home|s|both|קוק אנד בייק|Cook and Bake|#ffffff #111111|10-20/10-15
kiehls|62120|A1||cosmetics|s|en|קילס|Kiehl's|#ffffff #111111|10-21/9.5-15
castrow|62123|A1|King George corner, gate 7|clothes|x|en|קסטרו נשים וילדים|Castro Women & Kids|#ffffff #111111|9.5-22/9-15/17.9-23
kaktus|141487-|A1||flowers|k|he|קקטוס|Kaktus|#ffffff #111111|
lemke|62129|A1||optic|m|en|קרולינה למקה ברלין|CAROLINA LEMKE BERLIN|#231f20 #ffffff|9.5-21.5/9-15/17.9-23
carters|62130|A1||clothes|m|en|קרטרס|carter's|#ffffff #111111|10-22/9-15.5
rubybay|141483-|A1||clothes|s|he|רובי ביי|Ruby Bay|#ffffff #111111|
shaniyaakobi|141491|A1|opposite Zara|jewels|k|en|שני יעקובי|Shani Jacobi|#ffffff #111111|
tikhatikim|141484-|A1||bags|s|he|תיק התיקים|Tik HaTikim|#ffffff #111111|
adidas|61912|A1||sport|l|en|אדידס|adidas|#ffffff #111111|10-21/10-15/17.9-22
allmobile|141492-|A1||electro|k|both|אול מובייל|All Mobile|#ffffff #111111|
halperin|61914|A1||optic|m|both|אופטיקה הלפרין|Optica Halperin|#ffffff #111111|9-21/9-15.5
halperiny|61915|A1||optic|s|he|אופטיקה הלפרין לצעירים|Optica Halperin|#ffffff #111111|10-21/10-14
opatra|69715|A1||cosmetics|s|en|אופטרה|OPATRA|#111111 #ffffff|10-21/9-16
eyeconic|61972|A1||gallery|s|en|אייקוניק|Eyeconic|#ffffff #111111|10-20.5/10-15
ilmakiage|61922|A1||cosmetics|s|en|איל מקיאג׳|IL MAKIAGE|#ffffff #111111|9.5-21/9.5-15
intima|61923|A1||clothes|s|both|אינטימה|Intima|#ffffff #111111|9.5-21/9.5-16
erroca|61925|A1|gate 5|optic|m|en|אירוקה|ERROCA|#000000 #ffffff|9.5-21/9-14
itay|125243|A1||clothes|s|en|איתי ברנדס|ITAY BRANDS|#ffffff #111111|10-21/9.5-14.5
alice|141489-|A1||jewels|s|both|אליס בוטיק פירסינג|Alice Boutique Piercing|#ffffff #111111|
americaneagle|61929|A1||clothes|l|en|אמריקן איגל|AMERICAN EAGLE|#ffffff #111111|9.5-22/9.5-16
swear|61932|A1||clothes|s|en|אס וור|S.Wear|#ffffff #111111|9.5-21.5/9.5-14/18.4-22.5
assaftomer|61933|A1||jewels|s|he|אסף ותומר|Assaf & Tomer|#ffffff #111111|9-22/9-16
afrodita|61934|A1||clothes|s|both|אפרודיטה|Afrodita|#ffffff #111111|9-21.5/9-15
xray|61937|A1||optic|s|en|אקס ריי|X-RAY|#ffffff #111111|10.5-22/10-15
aroma|61938|A1||cafe|m|both|ארומה|aroma espresso bar|#ffffff #111111|8-21/8-15/x
aerie|70050|A1||clothes|s|en|ארי|aerie|#ffffff #111111|9-22/9-16
beverly|122429|A1||clothes|s|en|בוורלי הילס פולו קלאב|Beverly Hills Polo Club|#000000 #ffffff|10-22/9-15
boarderline|61945|A1||sport|s|en|בורדר ליין|BoarderLine|#ffffff #111111|10-22/10-15.5
bfresh|61946|A1||juice|s|en|בי פרש|B Fresh|#ffffff #111111|9-22/9-16
billabong|61948|A1||clothes|s|en|בילבונג|BILLABONG|#ffffff #111111|10-21.5/9-15
brownies|61956|A1|by Zara|clinic|s|en|בראוניז|Brownies|#ffffff #111111|10-20/10-15
bathbody|96483|A1||cosmetics|m|en|בת׳ אנד באדי וורקס|Bath & Body Works|#ffffff #111111|9.5-21.5/9-15
joya|61959|A1||jewels|s|en|ג׳ויה תכשיטים|Joya Jewellery|#ffffff #111111|10-19/10-14
gentleman|61961|A1||bags|s|en|ג׳נטלמן|Gentleman|#96c0e7 #111111|9.5-21.5/9.5-15.5
grass|61951|A1|gate 5|jewels|s|en|גראס|Grass|#ffffff #111111|9-20/9-14.5
dickies|61978|A1||clothes|s|en|דיקיס|Dickies|#ffffff #111111|10-21/9.5-15
hoodies|61986|A1|gate 3|clothes|m|en|הודיס|HOODIES|#87b340 #111111|9.5-21.5/9-14.5
vans|61994|A1||shoes|m|en|ואנס|VANS|#ffffff #111111|10-21/9.5-15
werubel|61997|A1||optic|s|he|ורובל אופטיק בוטיק|Werubel|#ffffff #111111|10-19/9.5-14
zara|61999|A1|by the north bridge|clothes|x|en|זארה|ZARA|#ffffff #111111|10-21.5/10-15
havaya|141493-|A1||toys|k|he|חוויה|Havaya|#ffffff #111111|
tailorexpress|62001|A1|gate 1|tailor|s|he|חייט אקספרס|Tailor Express|#ffffff #111111|10-20/11-16/x
tailordavid|62002|A1||tailor|s|he|חייט דויד|Tailor David|#252161 #ffffff|9.5-20/8.5-16
xiaomi|62139|A1|gate 7|electro|m|en|חנות שיאומי הרשמית|Xiaomi|#ffffff #111111|11-18/9-14.5
topten|69718|A1||bags|m|en|טופ טן|TOP TEN|#ffffff #111111|10-21/9-16
traffic|62009|A1||clothes|s|en|טראפיק|TRAFFIC|#ffffff #111111|11-20.5/9.5-16
sgi|62012|A1||jewels|s|he|יהלומי ש.ג.י|S.G.I Diamonds|#ffffff #111111|10-20/10-14.5
yogo|62014|A2||gelato|k|both|יוגו|Yogo|#ffffff #111111|9.5-21.5/9-16
uniqa|62015|A2||clothes|s|both|יוניקה בגדי ים|Uniqa Swimwear|#fb0a75 #ffffff|
lego|62023|A2||toys|m|en|לגו|LEGO|#000000 #ffffff|10-21/10-15
lagalleria|128304|A2||clothes|s|en|לה גלריה|LA GALLERIA|#ffffff #111111|10-20/10-15
michaels|62059|A2||home|s|en|מיכאלס גיפטס|Michael's gifts|#ffffff #111111|10.5-21/10.5-16
daisy|62046|A2||home|m|he|מרכז המתנות דיזי שופס|Daisy Gifts Center|#2a1a14 #ff5a30|9.5-19/9.5-15
mishkafashim|62051|A2||optic|s|he|משקפשים|Mishkafashim|#ffffff #111111|10-19.75/9.5-14
newlab|62058|A2||electro|s|en|ניו לאב מעבדת מחשבים|New Lab|#d8202a #ffffff|10-20/10-15
nailscollege|62060|A2||cosmetics|s|en|ניילס קולג׳|Nails College|#ffffff #111111|11.5-19/x/x
nimrod|62063|A2||shoes|s|both|נימרוד|Nimrod|#ffffff #111111|9.5-21/9-15
sweettime|70367|A2||sweet|s|en|סוויט טיים|Sweet Time|#ce3381 #ffffff|9-22/9-16/17.4-22
thai|82848|A2||clinic|s|both|עיסוי תאילנדי|Nuad Thai massage|#74262c #ffffff|10-20/10-17
pullbear|62089|A2|by the north bridge|clothes|x|en|פול אנד בר|PULL&BEAR|#ffffff #111111|10-21.5/9.5-15
foxhome|62091|A2||home|l|en|פוקס הום|FOX HOME|#ffffff #111111|9-21.5/9-14
fetish|62094|A2||hair|s|en|פטיש קעקועים|Fetish Tattoo|#ffffff #111111|11-20/10-15
agvania|62096|A2|by Carolina Lemke|pizza|m|he|פיצה עגבניה|Pizza Agvania|#111111 #ffffff|10-23/10-16/18.4-23
fixmobile|62098|A2||electro|s|en|פיקס מובייל|Fix Mobile|#0f6a34 #49e06a|10-21/10-15
freakshow|62106|A2||hair|s|en|פריק שואו|Freak Show|#652d92 #ffffff|11-20/10.5-15.33
camera|62121|A2||electro|m|both|קאמרה|Camera|#ffffff #111111|10-22/10-14
castrom|62122|A2|King George corner|clothes|x|en|קסטרו גברים וילדים|Castro Men & Kids|#ffffff #111111|9.5-22/9-15/17.9-23
lemkeopt|62128|A2|between Brurya and Pizza Agvania|optic|s|en|קרולינה למקה אופטומטריסט|Carolina Lemke|#ffffff #111111|9.5-21.5/9-15
tomer|61968|A2||gallery|s|he|תומר פוסטרים|Tomer Posters|#000000 #ffffff|10.5-20/10-15/x
temi|87996|A2||jewels|s|both|תמי|TEMI|#ffffff #111111|10-21/9.5-14
ninetofive|125246|A2||optic|s|en|תשע עד חמש|9to5|#3f4040 #ffffff|10-21/10-15
yves|80280|A2||cosmetics|s|en|איב רושה|YVES ROCHER|#8c9333 #111111|9.5-21,9.5-21,9-21.5,9-21.5,9-21.5/9.5-15.5
idigital|61920|A2||electro|m|en|איי דיגיטל|iDigital|#ffffff #111111|9.5-21.5/9.5-14.5/18.4-22.5
alto|61926|A2||shoes|s|en|אלטו איטליה|Alto Italia|#ffffff #111111|12-20/10-15
bigsize|61947|A2||clothes|s|both|ביג סייז|Big Size|#ffffff #111111|10-20/10-15
bentime|61950|A2||jewels|s|both|בן טיים|Ben Time|#000000 #ffffff|10-21/9-15.5
discount|69723|A2||bank|m|both|בנק דיסקונט|Discount Bank|#ffffff #111111|x,8.5-15,8.5-15,8.5-15,8.5-15/8.5-12.5
mizrahi|61954|A2||bank|m|he|בנק מזרחי־טפחות|Mizrahi-Tefahot Bank|#ffffff #111111|9-14,9-14+16-18,9-14,9-14+16-18,9-14
brurya|61958|A2|by Carolina Lemke|clothes|m|he|ברוריה|Brurya|#ffffff #111111|9.5-21/9.5-14.25
dimsum|61975|A2||asian|s|en|דים סאם שופ|DIM SUM SHOP|#111111 #ffffff|10-22/9-15.5
discenter|61977|A2||music|m|he|דיסק סנטר|Disc Center|#ffffff #111111|10-19/10-14
mashbir|61991|A2||clothes|x|he|המשביר לצרכן|Mashbir|#ffffff #111111|10-20.5/9.5-15
weshoes|61995|A2||shoes|m|en|ווישוז|WeShoes|#000000 #ffffff|10-21/9-15
vet|62033|A2||clinic|s|he|וטרינר בסנטר|Medical Vet|#ffffff #111111|10-13+18-19/10-13
purplebeard|62147|A2||clothes|s|en|זקן סגול|PURPLE BEARD|#ffffff #111111|
tonyvespa|62005|A2||pizza|s|en|טוני וספה|TONY VESPA|#ffffff #111111|12-22/11-17/16-22
ahava|61913|A2||cosmetics|s|en|אהבה|AHAVA|#ffffff #111111|10-20/10-15
kitan|62018|A3||home|m|he|כיתן|Kitan|#ffffff #111111|9.5-21.5/9.5-15
lametayel|62028|A3||sport|l|he|למטייל, מרכז לטיולים|Lametayel|#f7483e #ffffff|10-21/10-14.5
mcdonalds|62045|A3||burger|l|en|מקדונלד׳ס|McDonald's|#004312 #ffffff|11-22/10.5-16/15-22
kayamut|69693|A3|left of Shilav|library|m|he|מרכז קיימות עירוני|City Sustainability Centre|#ffffff #111111|10-21/9-16
nintendo|62064|A3||toys|m|en|נינטנדו|Nintendo|#e70012 #ffffff|10-21/10-15
soho|62067|A3||home|l|en|סוהו|SOHO|#ffffff #111111|10-21/10-15.5
speedo|62075|A3||sport|s|en|ספידו|speedo|#ef2e24 #ffffff|10-22/10-16
fixmobiles|62099|A3||electro|k|en|פיקס מובייל|Fix Mobile|#ffffff #2f9a46|10-21/10-15
parcelhome|80349|A3|by SOHO|kiosk|s|en|פרסל הום|Parcel Home|#0261f6 #ffffff|10-20/9-15/x
booknet|62111|A3||books|m|he|צומת ספרים|Booknet|#111111 #ffffff|9-21/9-15
change|62110|A3||bank|s|en|צ׳יינג׳|CHANGE|#ffffff #111111|10-18/10-14
levcinema|62116|A3|above Castro|cinema|x|en|קולנוע לב|Lev Cinema|#ffffff #111111|11.5-22/11.5-22/11.5-22
crocs|78420|A3||shoes|m|en|קרוקס|crocs|#111111 #ffffff|9-21/9-14.5/x
shilav|62140|A3||toys|m|he|שילב|Shilav|#ffffff #111111|10-20/9-14
opticana|61917|A3||optic|m|both|אופטיקנה|Opticana|#c4c931 #111111|9-20/9-14.5
amlaser|61930|A3||clinic|s|en|אמריקן לייזר|American Laser|#ffffff #111111|8.5-20.5/8.5-14
georges|141482-|A3||clothes|s|he|גורג׳ס|Georges|#ffffff #111111|
gali|61967|A3||shoes|m|he|גלי|Gali|#ffffff #111111|9.5-21.5/9-15
drgav|61973|A3||home|m|both|דוקטור גב|Dr Gav|#ffffff #111111|9.5-21/9-14
decada|61982|A3||electro|s|both|דקדה סנטר|Decada Center|#04050e #ffffff|10-19.75/10-14.5
trekmarket|116226|A3||sport|s|both|טרק מרקט|Trek Market|#ffffff #111111|10-21/9-15
yakyak|116842|A3||sport|s|en|יאקיאק|YakYak Sport Collection|#f1ebdb #111111|10-20/10-14.5
icc|62143|A3||clinic|m|he|המרכז הישראלי לקוסמטיקה מקצועית|ICC|#ffffff #111111|9-19/9-14
outline|92315|A3||clothes|s|en|אאוטליין|OUTLINE|#ffffff #111111|9.5-20/9.5-14.5
laryna|89983|A2|corridor by Brurya|clinic|s|both|לרינה בוטיק|Laryna boutique|#db968f #111111|
chase|92308|A1|gate 7|toys|s|en|צ׳ייס|Chase|#180f41 #ffffff|10-21/10-14.5
triumph|83604|A1|gate 7|clothes|s|en|טריומף|Triumph|#ffffff #111111|10-21/10-14.5
nursery|62052|AS|gate 7, King George|flowers|s|he|משתלה אורבנית|Urban Nursery|#ffffff #111111|10-19.5/9.5-16
newdeli|62057|AS|gate 7, King George|street|s|both|ניו דלי|New Deli|#ffffff #111111|11-22/11-15
sacara|89982|AS|Dizengoff|cosmetics|m|en|סקארה|Sacara|#000000 #ffffff|9.5-20/9-14.5
photocenter|62088|AS|Dizengoff|print|s|he|פוטו סנטר|Photo Center|#9e3a3a #ffffff|9.5-19/9.5-15
chihuahua|80267|AS|gate 1, outside|pets|s|both|צ׳יוואווה|Chihuahua|#f8b534 #111111|9-20/9-14.5/x
roladin|62132|AS|Dizengoff|bakery|m|both|רולדין|Roladin|#ffffff #111111|7-21.5/7-16
april|61935|AS|Dizengoff|cosmetics|m|both|אפריל|APRIL|#ffffff #111111|9.5-21/9.5-15
twentyfour|86476|AS|Dizengoff, by the south bridge|clothes|m|en|טוונטי פור סבן|TWENTYFOURSEVEN|#000000 #ffffff|9.5-22/9-15.5/17.9-23
goodpharm|84648|AS|Dizengoff, between gates 5 and 3|pharm|m|both|גוד פארם|Good Pharm|#fdcf24 #111111|8.5-22/8-15
golbary|116840|AS|Dizengoff, gate 3|clothes|m|en|גולברי|GOLBARY|#ffffff #111111|9.5-21/9.5-15
dynamica|61976|AS|Dizengoff, gate 3|electro|s|both|דינמיקה סלולר|Dynamica|#000000 #ffffff|9.5-18.5/9-13
usbeva|141478-|B-1||home|s|he|יו סבן|U Seven|#ffffff #111111|
minigood|128303|B-1||home|s|en|מיני גוד|MINI GOOD|#e5312e #ffffff|10-21/10-15
naturapil|62054|B-1||clinic|s|both|נאטורפיל|Naturapil|#ffffff #111111|9-21/9-14
naaman|130430|B-1||home|m|both|נעמן|Naaman|#ffffff #111111|9.5-21/9-15
superpharm|62068|B-1|opposite Golf Kids|pharm|x|en|סופר פארם|SUPER-PHARM|#ffffff #111111|8-21.5/8-16.5/19-21.5
sancenter|62074|B-1||electro|s|both|סנסנטר|SanCenter|#ec1c24 #ffffff|10-20/10-15
puzzleland|62083|B-1||toys|s|both|פאזלנד|Puzzleland|#ffffff #111111|10-21/9.5-15.5
pangea|69698|B-1||clothes|s|both|פנגאה|Pangea|#f0e3d0 #111111|10.5-20/10-15
frid|62105|B-1||home|m|he|פריד|Frid|#ffffff #111111|10-21/9-15
kirsh|141480-|B-1|the round floor|cafe|m|both|קפה קירש|Kirsh Cafe|#ffffff #111111|
romeo|128552|B-1||cafe|s|en|קפה רומיאו|Romeo Coffee|#111111 #ffffff|8-20/8-15.5
kerenor|141479-|B-1||clothes|s|he|קרן אור|Keren Or|#ffffff #111111|
oshri|69727p|B-1||greens|m|he|אושרי פירות וירקות|Oshri|#ffffff #111111|10-21/9-16
bose|61943|B-1||electro|s|en|בוס סנטר|BOSE|#ffffff #111111|10-19/10-14
bostondeli|61944|B-1||deli|s|both|בוסטון דלי|Boston Deli|#ffffff #111111|10-20/10.5-15
beautycare|80278|B-1||cosmetics|s|both|ביוטיקר|BeautyCare|#0c0c0c #ffffff|10-21/10-14.5
goldi|61962|B-1||rest|s|he|גולדי ועדי|Goldi & Adi|#ffffff #111111|12-17.5
golf|61963|B-1||clothes|m|en|גולף|GOLF|#ffffff #111111|10-21.5/9.5-15.5
golfco|61964|B-1||home|m|en|גולף אנד קו|GOLF & CO|#ffffff #111111|10-21.5/9-14.5
golfkids|96480|B-1|opposite Super-Pharm|clothes|s|en|גולף קידס|GOLF kids|#ffffff #111111|10-21/9.5-14.5
homecenter|61989|B-1||home|x|he|הום סנטר|Home Center|#ffffff #111111|9.5-21.5/9.5-14.5
lohesh|141481-|B-1||rest|s|he|הלוחש לסירים|HaLochesh LaSirim|#ffffff #111111|
zamsh|62000|B-1||shoes|s|he|זמש|Zamsh|#ffffff #111111|9-21/9-15
avivit|61911|B-1||jewels|s|he|אביבית|Avivit|#111927 #ffffff|11-20/10.5-16
mesudarot|62042|BS|Dizengoff|clinic|s|he|מסודרות|Mesudarot|#ffffff #111111|9-22/8-16
robotika|69725|B0|entrance floor|toys|s|both|רובוטיקה|Robotika|#ffffff #111111|10-21/9-16
yaarfeyot|62016|B1||toys|s|he|יער הפיות|Yaar HaFeyot|#ffffff #111111|10-21/10-16
kleyzemer|62019|B1|north corner, gate 2|music|l|he|כלי זמר|Kley Zemer|#ffffff #111111|10.5-20/10-14.5
loccitane|62021|B1||cosmetics|s|en|ל׳אוקסיטן|L'OCCITANE|#ffffff #111111|9-21/9-15
lumiere|83563|B1|gate 4|clinic|s|both|לומייר|Lumière|#ffffff #111111|10-20/10-15
lyra|62145|B1||toys|s|both|ליירה, דברים קסומים|Lyra|#d5f2fa #111111|10-21/9.5-15.5
missunshine|82205|B1||clothes|s|en|מיס סנשיין|Miss Sunshine|#c488fd #111111|11-19/11-16
sothys|62038|B1||clinic|s|en|מכון יופי סוטיס|Sothys|#4d5965 #ffffff|9.5-19/9.5-13
petbuy|62092|B1||pets|s|both|פט ביי|PetBuy|#ffffff #111111|9-21/9-15.5
freaktlv|69721|B1||toys|s|en|פריק תל אביב|FREAK TLV|#111111 #ffffff|10-21/10-14
zipipaf|141477-|B1||hair|s|he|ציפי פאף|Zipi Paf|#ffffff #111111|
kumatoys|62144|B1||toys|s|en|קומה טויס|Kuma Toys|#ffffff #111111|10-21/9-16/x
ksp|62119|B1||electro|l|en|קיי אס פי מחשבים|KSP|#ffffff #111111|11-20/9.5-14
shiraz|69712|B1|by Kley Zemer|jewels|s|he|שיראז|Shiraz|#ffffff #111111|10-21/9-16
ivory|61921|B1||electro|m|both|אייבורי מחשבים|Ivory|#ffffff #111111|9.5-19/9-14
ayelet|141474-|B1||hair|s|both|איילת ביוטי|Ayelet Beauty|#ffffff #111111|
aniplay|141476-|B1||toys|s|he|אני פליי|Ani Play|#ffffff #111111|
be|86263|B1|gate 4|pharm|l|en|בי|Be|#ffffff #111111|9-22/9-16/10-22
onlywang|96795|B1|gate 2|home|s|en|דה אונלי וואנג|The Only Wang|#571425 #ffffff|10.5-20.5/9.5-15.5
tevanaot|62003|B1||shoes|m|both|טבע נאות|Teva Naot|#ffffff #111111|9.5-21/9.5-15
triangleo|141475=81601|B1||clothes|s|en|טרייאנגל אאוטלט|Triangle Outlet|#ffffff #111111|
chao|137814|B1|gate 2|electro|s|en|צ׳או מובייל|Chao Mobile|#ffffff #111111|10-19.5/10-15
dmo|62142|B1||electro|s|en|די. אם. או|D.M.O|#111111 #ffffff|10-19/10-15
tlvpiercing|141473-|B1||hair|s|both|TLV פירסינג|TLV Piercing|#ffffff #111111|
mooz|62034|B2||clothes|s|both|מוז|Mooz|#ffffff #111111|10.5-20.5/10.5-16
shut1||B2||toys|s|he|||#2b2b2b #ffffff|x/x/x
myst|62037|B2||toys|s|en|מיסט|THE MYST|#111111 #ffffff|10-20/9-15
nataly|62055|B2||jewels|s|he|נטלי תכשיטים עתיקים|Nataly antique jewelry|#ffffff #111111|12-18/10-14
stereo|82852|B2||electro|s|both|סטריאו וקולנוע ביתי|Stereo Scope|#514c49 #ffffff|11-17
sidequest|123095|B2||toys|s|en|סייד קווסט|SIDE QUEST|#ffffff #111111|10-21/10-15
fashion21|62084|B2||clothes|s|en|פאשן 21|Fashion 21|#ffffff #111111|12-19/11-15
petcenter|62093|B2||pets|m|both|פט סנטר|Pet Center|#c6d22a #111111|10.5-21/10.5-16
pizzacards|126990|B2||toys|s|en|פיצה קארד|PIZZA CARDS|#efc83f #111111|10.5-20/11-16
planet|62100|B2||hair|s|en|פלאנט טאטו|Planet Tattoo|#000000 #ffffff|11-21/11-15.5
psycho|62103|B2||hair|s|en|פסיכו קעקועים|Psycho Tattoo|#000000 #ffffff|11-20/10-16
perfect|62108|B2||clinic|s|he|פרפקט אסתטיקס|Perfect Aesthetics|#9f7279 #111111|10-18,10-20,10-18,10-20,x/x/x
booknetlib|62112|B2||books|m|he|צומת ספרים הספרייה|Booknet|#111111 #ffffff|9-21/9-15
coolioo|62114|B2||toys|s|en|קוליו|Coolioo|#ffffff #111111|11-21/11-15
comicaza|62117|B2||books|m|both|קומיקאזה|Comicaza|#ffffff #111111|10-20/9-15
caligo|62141|B2||hair|s|en|קליגו פירסינג|Caligo piercing|#ffffff #111111|12.5-20,x,15.5-20,12.5-20,12.5-20/11.5-15.5/x
greg|62125|B2|by Roshem|cafe|m|both|קפה גרג|Greg Cafe|#ffffff #111111|9-20/9-15
circus|62131|B2||clothes|s|both|קרקס|Circus|#ffffff #111111|11-21/10-15
romano|62133|B2||gallery|s|he|רומנו, בית מכירות בולים|Romano stamps|#ffffff #111111|10-19/10-15
ronphone|62134|B2||electro|s|both|רון פון|Ron Phone|#ffffff #111111|10-21/10-15.5
retrogame|116841|B2||toys|s|en|רטרו גיים סנטר|Retro Game Center|#ffffff #111111|10-20/9-15
ats|61928|B2||print|s|en|אמסטרדם אספקת ציוד לקעקועים|ATS Tattoo Supply|#ffffff #111111|10-18/10-14
anime|82850|B2||toys|s|en|אנימה שופ|ANIME SHOP|#ffffff #111111|10-21/10-16
artcenter|61939|B2|opposite Top Deck|print|m|both|ארט סנטר|Art Center|#ffffff #111111|9-21/9-15
arcadia|61940|B2||toys|s|both|ארקדיה|Arcadia|#ffffff #111111|10-21/10-15.5
geekshelter|61966|B2||toys|s|en|גיק שלטר|GEEK SHELTER|#ffffff #111111|11-20/11-15
dental|61980|B2||clinic|s|he|דנטל קליניק, מרפאת שיניים|Dental Clinic|#111111 #ffffff|7-21/7-16
dani|61983|B2||deli|s|he|דני מעדניה|Dani Delicatessen|#ffffff #111111|10-21/8.5-14.5
dryclean|61984|B2||laundry|s|en|דריי קלין אקספרס|Dry Clean Express|#111111 #ffffff|9-20/9-15
holyfoot|141472-|B2||shoes|s|he|הולי פוט|Holy Foot|#ffffff #111111|
seasun|62071|B2||clinic|s|both|המרכז לשיזוף, סי סאן|Sea Sun|#ffffff #111111|10-22/10-17
topdeck|96482|B2|opposite Art Center|toys|m|en|טופ דק|TOP DECK|#ffffff #111111|10.5-21/10-15
tipatshemen|62008|B2||home|s|he|טיפת שמן|Tipat Shemen|#ffffff #111111|10-20/9.5-16
tribal|62010|B2||hair|s|en|טרייבל טאטו|Tribal Tattoo|#000000 #ffffff|10-21.5/10-16
dtb|141470-|B2||clothes|s|en|DTB|DTB|#ffffff #111111|
hsn|141471-|B2||clinic|s|both|HSN מרפאת שיניים|HSN|#ffffff #111111|
mdc|62151|B2||clinic|s|he|M.D.C דנטל קליניק, מרפאת שיניים|M.D.C|#ffffff #111111|
clalit|141468-|B3||clinic|m|both|כללית אסתטיקה|Clalit Aesthetics|#ffffff #111111|
memez|80292|B3||toys|s|he|מימז|Memez|#8d9398 #ffffff|10-21/9-15
roshem|92317|B3|by Greg|hair|m|he|מספרת ראשם|Roshem|#ffffff #111111|
chi|62109|B3||clinic|s|both|צ׳י, מרכז בריאות סיני|chi|#ffffff #111111|8-19,x,8-19,x,8-19/x
dollar|61990|B3||home|m|he|הכל בדולר|Everything in dollar|#ffffff #111111|10-20.5/10-15.5
hamezion|62044|B3|gate 14|clothes|l|he|המציאון|HaMezion|#ffffff #111111|10-20/10-15
opticjunior|61998|B3||optic|s|en|ורובל אופטיק ג׳וניור|Optic Junior|#ffffff #111111|15-19/9.5-14
escaperoom|80263|B3||toys|m|he|חדר בריחה|Escape Room|#ffffff #111111|10-24/10-24/10-24
wclinic|141469-|B3||clinic|s|en|Wclinic|Wclinic|#ffffff #111111|
israelbody|62017|BS|Dizengoff|health|s|both|ישראל בודי|IsraelBody|#000000 #ffffff|10-23/10-16
steimatzky|62070|BS|Dizengoff|books|m|he|סטימצקי|Steimatzky|#ffffff #111111|9-21/9-15
aminach|62082|BS|King George|home|l|he|עמינח|Aminach|#ffffff #111111|10-20/9.5-14
pingpong|141490-|BS|street|toys|s|both|פינג פונג|Ping Pong|#ffffff #111111|
luzz|81134|BS|King George|nuts|s|he|פיצוחי לוז|Luzz Nuts|#ffffff #111111|9-22/9-15.3
campy|125152|BS|Dizengoff|clothes|s|en|קמפי|CAMPY|#ffffff #111111|10-22/9.5-15/18.5-23
ricochet|62136|BS|Dizengoff, between gates 2 and 4|sport|m|both|ריקושט|Ricochet|#bfd630 #111111|9.5-20/9.5-14
hapoalim|61952|BS|Dizengoff, gate 2|bank|m|he|בנק הפועלים|Bank Hapoalim|#ffffff #111111|9-14,9-13+16-18.5,9-14,9-13+16-18.5,9-14
leumi|61953|BS|Dizengoff|bank|m|he|בנק לאומי|Bank Leumi|#0097f0 #111111|8.5-14,8.5-13+16-18.25,8.5-14,8.5-14,8.5-13+16-18.25
gomobile|61965|BS|gate 4|electro|s|en|גומובייל|Go Mobile|#ffffff #111111|11-19.5/9-13
happyhour|61992|BS|King George|clinic|s|both|הפי האואר|Happy Hour|#ffffff #111111|8-23/8-16
tabac|69706|BS|gate 6, outside|kiosk|s|both|טבק סנטר|Tabac Center|#111111 #ffffff|0-7.5/0-7.5/0-12
triangle|81601|BS|King George, gate 6|clothes|m|en|טריאנגל|Triangle|#ffffff #111111|10.5-20.5/10-16/x
'''
KEYS = ('key', 'item', 'lvl', 'near', 'kind', 'size', 'sign', 'he', 'en', 'col', 'times')
SHUT = {'perfect', 'hsn', 'mdc', 'dental', 'wclinic', 'icc', 'amlaser', 'sothys', 'escaperoom', 'shut1'}      # treatment rooms and the like: a lit window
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
