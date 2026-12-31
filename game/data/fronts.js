// Signs of real single places (no chain): one line per place. World: signs.js (look). Chains are in brands.js, everything else gets a sign after its trade (LOOK in shops.js).
// names (as in the list of places, ;) | sign | board | letters | font | colour of the shop front | what the sign says | small line under it | more: cloth=#.. awning, stripes=#.., ink2=#.., icon=.., h=height
// sign: box letters halo neon panel (see brands.js). Colours and lettering are from memory and from the trade of the place, not from a photo, except the lines with "seen".
const T = `
המזנון;Miznon;HaMiznon;מזנון|panel|#f3efe4|#141414|amatic|#17181a|המזנון|
האחים;HaAchim|letters|#cfc9bd|#141414|miriam|#2a2b2c|האחים|מסעדה
Frank;פרנק|box|#c8161d|#ffffff|fredoka|#8f1016|Frank|HOT DOGS
טוסט מונטנה;Toast Montana|box|#d21f1b|#ffe14d|secular|#3a2a20|טוסט מונטנה|TOAST MONTANA|ink2=#ffffff
מפגש הסטייק|box|#ffd21a|#c4161c|rubik|#5a3a22|מפגש הסטייק|על האש
בורקס עמיקם;Burekas Amikam|box|#f6c515|#c4161c|secular|#5a3a22|בורקס עמיקם|AMIKAM
עד העצם אקספרס|letters|#17130f|#f4e8d2|karantina|#17130f|עד העצם|אקספרס|ink2=#e4571b
Holstein Burger;הולשטיין בורגר|box|#ffffff|#111111|rubik|#17181a|HOLSTEIN|BURGER
דיינר 95;Diner 95|neon|#14161b|#ff3528|karantina|#8a8f94|DINER 95|BURGERS - SHAKES
Pino Bar;פינו בר|neon|#1c1416|#ffb347|solitreo|#3a1f1a|Pino|
Mucha|letters|#1d2f29|#e2bd72|bellefair|#1d2f29|MUCHA|PIZZA - VINO
בית מרקחת הקריה|box|#ffffff|#0b8a4a|heebo|#cfd6d2|בית מרקחת הקריה|PHARMACY|icon=local_pharmacy
Golden delights|panel|#fbeef0|#a8543c|solitreo|#e9d9d2|Golden Delights|
קיוסק דל פסטה|panel|#f2e7cf|#b5281e|suez|#7a2b1e|קיוסק דל פסטה|PASTA FRESCA|cloth=#b5281e,stripes=#f6efe0
שווארמה סטריט פתח תקווה|box|#d21f1b|#ffffff|secular|#8d8f90|שווארמה סטריט|פתח תקווה|ink2=#ffd21a
Masala;מסאלה|letters|#7a2140|#f4b73f|solitreo|#4a1a2a|Masala|INDIAN KITCHEN
The Local|letters|#1b2a38|#f1e6cc|frank|#1b2a38|THE LOCAL|
מחסני הסלולר|box|#1552a5|#ffffff|heebo|#9aa0a4|מחסני הסלולר|
ג'אנגל טי;Jungle Tea|box|#1f7a3d|#ffe14d|fredoka|#1f5a33|Jungle Tea|BUBBLE TEA
Melt Room;מלט רום|letters|#161616|#ffc21a|rubik|#161616|MELT ROOM|GRILLED CHEESE
פיצה סרט|neon|#17130f|#ff4a2e|secular|#2a1a14|פיצה סרט|
אש טבק|box|#151515|#ff7a1a|secular|#6d6f70|אש טבק|TOBACCO|icon=smoking_rooms
Shuli Lutsi|neon|#1a1420|#ff5fa8|solitreo|#241a2a|Shuli Lutsi|
רוזנבאום;Rosenbaum|panel|#e9e1d2|#7a2b1e|frank|#5a3324|רוזנבאום|
T House Saloon & Garden|panel|#4a2d1a|#f2d9a2|suez|#4a2d1a|T HOUSE|SALOON & GARDEN
תומא|neon|#17191c|#8fd6ff|miriam|#17191c|תומא|
קומדי בר;Comedy Bar|neon|#1a1012|#ff3b30|karantina|#1a1012|קומדי בר|סטנד אפ
Dok;דוק|letters|#e6e0d3|#1f3a30|miriam|#1f3a30|דוק|מישראל בלבד
Optical Center;אופטיקל סנטר|box|#ffffff|#c8102e|heebo|#c9cdd0|OPTICAL CENTER|OPTIQUE
BABU;באבו|neon|#171418|#ffcf3f|karantina|#171418|BABU|
גריי;Gray;גריי גסטרו-בר|halo|#8d9092|#f7f6f2|assistant|#3a3c3e|GRAY|
הגלגל של שרדר|box|#1a1a1a|#ffb01f|secular|#1a1a1a|הגלגל של שרדר|שווארמה
ניו יורק-ניו יורק;New York-New York|letters|#14223f|#ffffff|karantina|#14223f|NEW YORK NEW YORK|
תחנת לחם|panel|#efe4cf|#3a2417|suez|#5a3a22|תחנת לחם|
ארו-אסיה|letters|#ffffff|#b5121b|heebo|#e2e2df|ארו-אסיה|
גלידת ארי|box|#ffffff|#e5397b|fredoka|#ffffff|גלידת ארי|GELATO
Benz Brothers;Benz Brothers Burger|letters|#131313|#f0c14b|karantina|#131313|BENZ BROTHERS|BURGERS
טנקה|letters|#b3211c|#fff4df|karantina|#241614|טנקה|THAI
קונטיינר;Container|letters|#2f5f78|#ffffff|karantina|#2f5f78|קונטיינר|
סילביה באמפר|neon|#201418|#ff4fa0|solitreo|#201418|Sylvia Bumper|
השופטים|panel|#1f3a30|#f1e6cc|frank|#1f3a30|השופטים|בר שכונתי
דסקלידס;Daskalides|letters|#4f1722|#e9cf98|bellefair|#4f1722|DASKALIDES|CHOCOLATIER
ויטרינה;Vitrina|neon|#16171a|#ff3528|heebo|#16171a|ויטרינה|
קפה נונה;Cafe Nona;Nona|panel|#f1eadb|#20362c|frank|#20362c|קפה נונה|CAFE NONA|cloth=#20362c
שטינר אותופדיקה|box|#ffffff|#1356a8|heebo|#c9cdd0|שטיינר|אורתופדיה
Cafe Chablis|panel|#22312a|#ecdcb4|bellefair|#22312a|Chablis|CAFE
Chocolala|letters|#3a2017|#f6d6b0|solitreo|#3a2017|Chocolala|
Amigo Coffee|letters|#f4efe4|#1b1b1d|rubik|#1b1b1d|AMIGO|COFFEE
Ossi Shoes|letters|#ffffff|#141414|assistant|#e2e2df|OSSI|SHOES
Bretonne;La Bretonne|panel|#14294b|#ffffff|bellefair|#14294b|La Bretonne|CREPERIE|cloth=#14294b,stripes=#f3f1ea
לחם ארז;Lehem Erez;Erez|letters|#2a1b12|#f3e3c4|frank|#2a1b12|לחם ארז|EREZ
סולטנה;Sultana|letters|#15171a|#e0ab45|suez|#15171a|סולטנה|
האטליז|panel|#7a1518|#ffffff|suez|#e9e9e6|האטליז|
Amapola Alfajores|panel|#f7e3e0|#b5281e|solitreo|#e8c9c2|Amapola|ALFAJORES
Bello|panel|#f3efe4|#1f3a30|bellefair|#1f3a30|Bello|
Mi Cocina|box|#c8281e|#ffd95a|fredoka|#6b2a1a|Mi Cocina|
סו סושי;Su Sushi|box|#b5121b|#ffffff|rubik|#1a1a1a|SU SUSHI|סו סושי
שוקא|box|#0f7a3d|#ffffff|secular|#5a3a22|שוקא|פירות וירקות
ניצת הדובדבן;Nitzat HaDuvdevan|box|#2f8f3e|#ffffff|varela|#dfe6da|ניצת הדובדבן|מוצרי טבע|ink2=#ffe9e9
קרדינל שוקולטרי|letters|#2b1710|#e9cf98|bellefair|#2b1710|CARDINAL|CHOCOLATERIE
Waffle Bar;וופל בר|letters|#3a2015|#fbf1df|fredoka|#3a2015|Waffle Bar|וופל בר
בית הפנקייק;Pancake House|box|#c8102e|#ffffff|fredoka|#8a1016|בית הפנקייק|PANCAKE HOUSE|ink2=#ffd21a
בריאבאלי|box|#5fae2e|#ffffff|fredoka|#dfe6da|בריאבאלי|
ספייס;Space|letters|#111214|#ff6a13|rubik|#111214|SPACE|מועדון כושר|ink2=#ffffff
גלידריה סיציליאנית|panel|#f7f2e4|#1f7a3d|bellefair|#f0ece0|Siciliana|גלידריה|cloth=#1f7a3d,stripes=#f7f2e4
דבוש שווארמה;Dabush;שווארמה דבוש|box|#b5121b|#ffffff|suez|#8d8f90|דבוש|שווארמה|ink2=#ffd21a
Wok a way|box|#141414|#ff5a1f|karantina|#141414|WOK A WAY|
מג'יק בורגר|box|#d21f1b|#ffd21a|fredoka|#8f1016|מג'יק בורגר|MAGIC BURGER|ink2=#ffffff
סביח פרישמן;Sabich Frishman|box|#f6c515|#5a1a5e|secular|#8d8f90|סביח פרישמן|
רינגו;Ringo|box|#1f2a55|#ffd21a|fredoka|#1f2a55|רינגו|
סו בינג|box|#f3b6cf|#ffffff|fredoka|#f0dfe6|SO BING|ICE
סנדוויצ'ים 65|panel|#141414|#ffd95a|amatic|#141414|סנדוויצ'ים 65|
המוסד|letters|#1f2a22|#ffffff|karantina|#1f2a22|המוסד|
מיטבר בורגר|letters|#17130f|#e8452f|rubik|#17130f|MEATBAR|BURGER|ink2=#ffffff
קפטן בורגר|box|#1552a5|#ffd21a|fredoka|#123f7d|קפטן בורגר|
BreadClub|panel|#f4f0e8|#1a1a1a|rubik|#1a1a1a|BreadClub|
בראסרי;Brasserie;Brasserie M&R|panel|#3f1216|#ecd39a|bellefair|#2c1a14|BRASSERIE|M & R|cloth=#3f1216
אוטו|halo|#1d1f22|#ffffff|miriam|#1d1f22|אוטו|
יאלה כנאפה|box|#f08a1d|#ffffff|secular|#8a4a14|יאלה כנאפה|
בר גוריון|letters|#1a1a1a|#ffffff|karantina|#5a3a22|בר גוריון|
בר גוריון אקספרס|letters|#1a1a1a|#ffffff|karantina|#5a3a22|בר גוריון|אקספרס
נקניקס|box|#d21f1b|#ffffff|fredoka|#8f1016|נקניקס|
La Goffre|panel|#f0d3c4|#4a2417|solitreo|#e8c9b8|La Goffre|
Milis|halo|#2b1c22|#f4e3cf|bellefair|#2b1c22|Milis|VINO
Pastavezeu|panel|#f7f2e4|#1f7a3d|suez|#7a2b1e|PASTAVEZEU|
Denita|box|#f59a1b|#ffffff|fredoka|#dfe6da|Denita|JUICE
Mr. Donuts|box|#f3a3c4|#ffffff|fredoka|#f0dfe6|Mr. Donuts|
פיצה עגבניה;Agvania;עגבניה|box|#d8121c|#ffffff|fredoka|#8f1016|עגבניה|פיצה
חדר קריאה|panel|#2b3a44|#f0ece2|frank|#2b3a44|חדר קריאה|ספרים
Giraffe;ג'ירף;ג'ירף נודל בר|letters|#1b1512|#f7a01c|varela|#1b1512|giraffe|NOODLE BAR
Onami;אונאמי|halo|#15161a|#ffffff|assistant|#15161a|ONAMI|
Tony Vespa;טוני וספה|letters|#17181a|#ffffff|karantina|#17181a|TONY VESPA|PIZZA|ink2=#e8452f
פורטר אנד סאנס;Porter & Sons|panel|#16291f|#d9b45b|frank|#16291f|PORTER & SONS|BEER RESTAURANT
Oban Koban;אובן קובן|letters|#16171a|#ff4a2e|rubik|#16171a|OBAN KOBAN|
Schnitzel Company|box|#f6c515|#1a1a1a|karantina|#1a1a1a|SCHNITZEL|COMPANY
סורסטו|panel|#2b1c22|#f4e3cf|bellefair|#2b1c22|SORSETTO|VINO
המסעדה|letters|#e6e0d3|#1a1a1a|miriam|#2a2b2c|המסעדה|
כרמי ורנר קפה|panel|#e9dfcc|#3a2a20|frank|#3a2a20|כרמי ורנר|קפה
יין בשוק|panel|#4a1a24|#f4e3cf|suez|#4a1a24|יין בשוק|
מסעדת קלארו במתחם;Claro;קלארו|halo|#d8cdb6|#3a2a20|bellefair|#3a4a40|CLARO|
רביבה וסיליה;Reviva and Celia|panel|#f6f2ea|#5a5650|bellefair|#e9e4da|רביבה וסיליה|
רפאל בר לחמים הארבעה|panel|#f3ece0|#2a211b|frank|#3a2a20|רפאל|בר לחמים
דלי קרים;Deli Cream|box|#ffffff|#1552a5|fredoka|#ffffff|דלי קרים|גלידה
בוטרה|box|#d21f1b|#ffd21a|suez|#8d8f90|בוטרה|שווארמה
פייק ניוז|neon|#14161b|#ff3528|karantina|#14161b|FAKE NEWS|
ללה בר ישראלי|neon|#1b1420|#ffd95a|gveret|#1b1420|ללה|בר ישראלי
השכנה|neon|#17191c|#ff8ac2|gveret|#17191c|השכנה|
שפרינצק|letters|#20362c|#f1e6cc|miriam|#20362c|שפרינצק|
לה בוהם בר;La Boheme|halo|#2b1418|#ffe1b8|solitreo|#2b1418|La Boheme|
האוזן השלישית;Third Ear|letters|#141414|#f4d01c|rubik|#141414|האוזן השלישית|THE THIRD EAR
אוזן בר;Ozen Bar|neon|#141414|#ffcf3f|rubik|#141414|אוזן בר|
אמסטרדם פרייז|box|#ff7a14|#ffffff|rubik|#1a1a1a|AMSTERDAM FRIES|
Cafe Columbus|panel|#f1eadb|#1b2a4a|frank|#1b2a4a|Columbus|CAFE
Goodness;גודנס|panel|#dfe8d6|#20342c|varela|#dfe6da|goodness|
הביגודית-ויצו;ויצו;WIZO|box|#ffffff|#1356a8|heebo|#dfe3e6|הביגודית|ויצו
Pollak Books;פולק|panel|#20362c|#ecdcb4|frank|#20362c|M. POLLAK|BOOKS - SINCE 1899
Hamaafia;המאפייה|panel|#e8d3ab|#4a2417|suez|#5a3a22|המאפייה|
פלאפל בלגי קינג ג'ורג|box|#f6c515|#c4161c|secular|#8d8f90|פלאפל בלגי|
דוקטור סעדיה|box|#0f7a3d|#ffffff|secular|#8d8f90|דוקטור סעדיה|פלאפל|ink2=#ffd21a
Calabria Trattoria del;Calabria|panel|#f3ece0|#b5281e|bellefair|#1f3a30|Calabria|TRATTORIA|cloth=#1f5a33,stripes=#f3ece0
גרינר מוצרי טבע|box|#ffffff|#2f8f3e|varela|#dfe6da|גרינר|מוצרי טבע
שלומפי|box|#ffd21a|#1552a5|fredoka|#d9dde0|שלומפי|צעצועים
טורק לחמג'ון אקספרס|box|#c4161c|#ffffff|secular|#8d8f90|טורק לחמג'ון|אקספרס
חומוס פלאפל חלים|box|#ffffff|#0f7a3d|suez|#8d8f90|חלים|חומוס פלאפל|ink2=#c4161c
עמינח;Aminach|box|#ffffff|#123a8c|heebo|#dfe3e6|עמינח|AMINACH
Lilush;לילוש|panel|#f3ece0|#7a1518|solitreo|#7a1518|Lilush|BISTRO|cloth=#7a1518
Brooklyn Pizza|letters|#1a1a1a|#ff3b30|karantina|#1a1a1a|BROOKLYN|PIZZA|ink2=#ffffff
ביאטריס מעדניה הולנדית|panel|#f07a1a|#ffffff|bellefair|#e9e4da|Beatrice|מעדנייה הולנדית
וייס הקונדטוריה|panel|#f6f2ea|#5b2331|bellefair|#e9e4da|וייס|הקונדיטוריה
La Gaterie|letters|#141414|#f4d9c4|bellefair|#141414|La Gaterie|CROISSANTERIE
Kley Zemer;כלי זמר|letters|#ddd6c8|#ff5a1f|solitreo|#2a2b2c|כלי זמר|
Golf&Co;גולף אנד קו|letters|#ffffff|#141414|bellefair|#e9e9e6|GOLF & CO|
Vardinon;ורדינון|letters|#ffffff|#5b2a6e|bellefair|#e9e9e6|ורדינון|
Call It Spring|letters|#ffffff|#141414|varela|#e9e9e6|call it spring|
DMO|box|#ffffff|#e4571b|rubik|#c9cdd0|DMO|
Bigsize-men.com|letters|#141414|#ffffff|rubik|#141414|BIG SIZE|MEN
באוהאוס;Bauhaus Center|letters|#ffffff|#c8161d|miriam|#e9e9e6|BAUHAUS CENTER|TEL AVIV|ink2=#141414
נעלי אנזו|letters|#1a1a1a|#ffffff|bellefair|#1a1a1a|ENZO|נעליים
הסביח;HaSabich|box|#f6c515|#c4161c|secular|#8d8f90|הסביח|
חומוס אבו גוש|box|#ffffff|#0b6b3a|suez|#8d8f90|אבו גוש|חומוס
שווארמה טורו|box|#c4161c|#ffe14d|secular|#8d8f90|טורו|שווארמה
Aperitif Wine Shop;אפריטיף יין|panel|#2b1c22|#f4c98a|bellefair|#2b1c22|Aperitif|WINE SHOP
קפה 99|letters|#f4efe4|#1b1b1d|rubik|#1b1b1d|CAFE 99|
Yashka;יאשקה|box|#ffd21a|#c4161c|rubik|#8d8f90|יאשקה|
קפה רוזה|panel|#f3d8d3|#7a2b3e|solitreo|#7a2b3e|Cafe Rosa|
ג'אפו|letters|#1a1a1a|#ff4a2e|karantina|#1a1a1a|GIAPPO|
Arale Pizza|box|#d8121c|#ffffff|fredoka|#8f1016|אראלה פיצה|
The Little Burger Shop|letters|#17130f|#ffffff|karantina|#17130f|LITTLE BURGER|SHOP
אניצ'ה;Anitse|halo|#1f2a30|#f6efe0|bellefair|#1f2a30|Anitse|
Palais des Thes;פאלה דה תה|letters|#0f3b2e|#d9b45b|bellefair|#0f3b2e|PALAIS DES THES|
Pankina;פנקינה|panel|#7a1518|#f6e7cf|bellefair|#3a2417|PANKINA|RISTORANTE
Boston Deli|box|#0f3b2e|#ffffff|karantina|#0f3b2e|BOSTON DELI|
Molecule Perfume|halo|#f3f0ea|#2a2b2c|assistant|#e9e9e6|MOLECULE|PERFUME
דנה עטים|panel|#1d2f4a|#e9cf98|bellefair|#1d2f4a|דנה עטים|
Market Vegan Restaurant|panel|#dfe8d6|#1f5a33|varela|#1f5a33|MARKET VEGAN|
דלישר;Delicatessen|panel|#1a1a1a|#f4efe4|miriam|#1a1a1a|דלישר|
Olivery|panel|#4d5a34|#f3efe0|bellefair|#4d5a34|OLIVERY|
קפה תיאטרון|letters|#7a1518|#ffe9c4|frank|#3a1a1c|קפה תיאטרון|
קוקון|halo|#2b2420|#ffe1b8|miriam|#2b2420|קוקון|
Meatos;מיטוס|halo|#1a1614|#f2e6d0|bellefair|#1a1614|MEATOS|GRILL
סואי סושי|letters|#17181a|#ff4a2e|rubik|#17181a|SOI SUSHI|
טנדורי;Tandoori|letters|#5a1420|#e8b64a|bellefair|#3a1218|TANDOORI|טנדורי
ספייסהאוס;Spicehaus|panel|#1d2a24|#d9b36a|bellefair|#1d2a24|SPICEHAUS|
דיזי פרישדון;Dizzy Frishdon|neon|#15161a|#ffd54a|karantina|#15161a|DIZZY FRISHDON|
שופרא;Shoofra|letters|#f4f2ee|#111111|varela|#d6d3ce|shoofra|
Story|letters|#f1efea|#111111|heebo|#17181a|STORY|
Scoop Shoes|letters|#f4f2ee|#111111|heebo|#cfcbc4|SCOOP|SHOES
Casa de acai|box|#4a1a63|#ffffff|fredoka|#4a1a63|CASA DE ACAI|
טבע קסטל;Teva Castel|box|#ffffff|#2f8a3a|varela|#d5dad2|טבע קסטל|טבע ובריאות|icon=eco
Diesel|box|#c4121a|#ffffff|heebo|#17181a|DIESEL|
Pinko Boutique;Pinko|letters|#f2efec|#111111|heebo|#d9d6d2|PINKO|
בורגרים קרליבך;Burgerim Carlebach|box|#17181a|#ffffff|karantina|#17181a|BURGERIM|בורגרים|ink2=#e0342c
מלביהו;Malabiyahu|panel|#f4f1ec|#c2185b|gveret|#d8d3cc|מלביהו|MALABI
שבלול ג'אז;Shablul Jazz|neon|#15151a|#ffb84a|solitreo|#15151a|שבלול ג'אז|JAZZ CLUB
אולימפוס;Olympus|panel|#f3f4f4|#1c56a8|bellefair|#1c56a8|OLYMPUS|אולימפוס|cloth=#1c56a8,stripes=#ffffff
לחם וחברים|letters|#17181a|#f3ead8|gveret|#17181a|לחם וחברים|
זר פור יו;zer4u|box|#ffffff|#d0103a|varela|#d8d3cc|zer4u|זר פור יו|icon=local_florist
`;
const norm = s => (s || '').toLowerCase().replace(/['"\u05f3\u05f4`\u2019\u2018.]/g, '').replace(/[^0-9a-z\u05d0-\u05ea]+/g, ' ').trim(), M = new Map();
for (const l of T.trim().split('\n')) { const [n, sign, board, ink, font, frame, word, word2, more] = l.split('|'), r = { single:true, sign, board, ink, font, frame, word }; if (word2) r.word2 = word2; for (const m of (more || '').split(',')) { const [k, v] = m.split('='); if (v) r[k] = k === 'h' ? +v : v; } for (const k of n.split(';')) M.set(norm(k), r); }
/** only lines that somebody has compared with a picture (option seen=<date>) are used: the others come from memory, their shops get the plain name (docs/orders/real.md) */
export const FRONTS = { of(he, en) { const f = M.get(norm(he)) || M.get(norm(en)); return f?.seen ? f : null; }, size:M.size };
