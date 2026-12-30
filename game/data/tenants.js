// Who sits in the office buildings of the area, 30 Dec 2026. Made by tools/map/tenants.py from tools/map/inputs/tenants.txt (sources there), do not edit by hand.
// b = building numbers of the city (bid in city.pack), x east, y north (z = -y in the game), use: office | homes | state | hotel | site (not open yet).
// t: k = kind of work place (WORK in citylogic.js), w = what it is [he, en], fl = floors, st: ok | old (older report, may have moved) | soon (contract signed, comes later) | leaving | listed (only in the open map data); src = numbers of SRC.
// Names in plain letters are for the board in the lobby and for talk; what happens inside is invented (docs/CITY_LOGIC.md).
export const SRC = {
 1:["Globes, Wiz leases 13 floors in Tel Aviv tower (names the tenants of tower A)","2026-03"],
 2:["Calcalist CTech, new tenants of Landmark tower A with floors","2025"],
 3:["ice.co.il 1111644 and Calcalist, 15 floors of tower B to a venture fund (Cyberstarts) and its companies","2026-04"],
 4:["Calcalist CTech, five new leases in the space Meta left in Azrieli Sarona","2026"],
 5:["Globes 1001566422, Oak moves from Landmark to floor 18 of Azrieli Sarona","2026-12"],
 6:["Calcalist and nadlancenter, anchor tenants of the Electra Tower","2025"],
 7:["Chambers, addresses of law firms","2026"],
 8:["WeWork, its own list of locations","2026-12"],
 9:["Calcalist, EY buys 21 floors of Midtown; nadlancenter, EY moved in","2018"],
 10:["Globes, Samsung, WeWork and PwC in Azrieli Town","2019"],
 11:["Globes, FBC leaves Azrieli Town for Givatayim","2023"],
 12:["ynet and Globes, Rapyd leases 15 floors in the triangular and the spiral tower","2021-04"],
 13:["Globes 1001514845, Naschitz Brandes Amir takes 5 floors of the spiral tower","2025"],
 14:["Deloitte, its own list of offices: 1 Azrieli Center","2026-12"],
 15:["KPMG Israel, its own page: 17 HaArbaa","2026-12"],
 16:["Wikipedia, tenants of ToHa tower 1","2025"],
 17:["Calcalist CTech and Globes, tenants of ToHa tower 2, first ones move in from January 2027","2026"],
 18:["Jerusalem Post, Check Point plans a new campus, head office stays until then","2025-05"],
 19:["Globes 1001503536, Wiz takes a whole five-storey house in Arania street","2025-02"],
 20:["Calcalist, ironSource moves to Azrieli Sarona","2017"],
 21:["city building map and Overture","2026"],
 22:["office-hub, Regus and Spaces locations","2025"],
 23:["Overture Maps places, release of December 2026, address compared with the city's address list","2026-12"],
 24:["Dan Hotels, Link hotel and hub, Shaul HaMelech 39; israstar and wolt on the pizzeria Zutt","2025-12"],
 25:["Time Out Tel Aviv and ias.co.il, Isrotel opens the hotel Dizengoff 99 with 122 rooms","2026-07"],
};
export const TOWERS = [
 {"b":[68715],"he":"מגדל לנדמרק A","en":"Landmark Tower A","a":"אליאב אריה לובה 22","ae":"Lova Eliav 22","use":"office","st":"ok","note":"41 floors, fully let, about 40 per cent cyber companies","x":-99.3,"y":-184.0,"floors":41, t:[
  {"k":"office_tech","he":"מטא","en":"Meta","w":["רשת חברתית","social networks"],"st":"ok","src":[1]},
  {"k":"office_tech","he":"קייטו נטוורקס","en":"Cato Networks","w":["סייבר","cyber security"],"st":"ok","src":[1],"note":"six floors; gave up the plan to take the Farmers' House on Kaplan"},
  {"k":"office_tech","he":"אקס אם סייבר","en":"XM Cyber","w":["סייבר","cyber security"],"st":"ok","src":[1]},
  {"k":"office_tech","he":"סיירה","en":"Cyera","w":["סייבר","cyber security"],"fl":"8-11","st":"ok","src":[1,2]},
  {"k":"office_tech","he":"וורקדיי","en":"Workday","w":["תוכנה","software"],"fl":"11-12","st":"ok","src":[2]},
  {"k":"office_tech","he":"טנאבל","en":"Tenable","w":["סייבר","cyber security"],"fl":"13-14","st":"ok","src":[1,2]},
  {"k":"accountants","he":"החברה לישראל","en":"Israel Corporation","w":["חברת אחזקות","holding company"],"fl":"26","st":"ok","src":[1,2]},
  {"k":"startup","he":"פיקסלוט","en":"Pixellot","w":["צילום ספורט אוטומטי","automatic sports filming"],"fl":"27","st":"ok","src":[2]},
  {"k":"startup","he":"סנטרה","en":"Sentra","w":["סייבר","cyber security"],"fl":"31","st":"ok","src":[2]},
  {"k":"startup","he":"ויולה","en":"Viola","w":["קרן הון סיכון","venture fund"],"fl":"32","st":"ok","src":[1,2]},
  {"k":"startup","he":"פיטנגו","en":"Pitango","w":["קרן הון סיכון","venture fund"],"st":"ok","src":[1]},
  {"k":"office_tech","he":"וולמארט ישראל","en":"Walmart Israel","w":["טכנולוגיה למסחר","retail technology"],"st":"ok","src":[1]},
  {"k":"insurance","he":"ג'יי.פי מורגן","en":"J.P. Morgan","w":["בנק השקעות","investment bank"],"st":"ok","src":[1]},
  {"k":"insurance","he":"איי.סי.אל","en":"ICL","w":["מטה חברת כימיקלים","head office, chemicals"],"st":"ok","src":[1]},
  {"k":"startup","he":"אוק","en":"Oak","w":["סייבר","cyber security"],"st":"leaving","src":[5],"note":"moves to Azrieli Sarona, floor 18"}] },
 {"b":[68714],"he":"מגדל לנדמרק B","en":"Landmark Tower B","a":"אליאב אריה לובה 20","ae":"Lova Eliav 20","use":"site","st":"soon","note":"finished about now, offices move in during 2027","x":-43.7,"y":-227.4,"floors":42, t:[
  {"k":"office_tech","he":"וויז","en":"Wiz","w":["סייבר","cyber security"],"st":"soon","src":[1],"note":"13 floors from 2027"},
  {"k":"startup","he":"סייברסטארטס","en":"Cyberstarts","w":["קרן הון סיכון וחברות שלה","venture fund and its companies"],"st":"soon","src":[3],"note":"15 floors from 2027"}] },
 {"b":[65447],"he":"מגדל עזריאלי שרונה","en":"Azrieli Sarona Tower","a":"בגין מנחם 121","ae":"Menachem Begin 121","use":"office","st":"ok","note":"Meta moved out in April 2025, its floors are let again","x":259.5,"y":-71.2,"floors":61, t:[
  {"k":"startup","he":"וונדרפול","en":"Wonderful","w":["בינה מלאכותית לשירות לקוחות","artificial intelligence for customer service"],"st":"ok","src":[4],"note":"one floor"},
  {"k":"startup","he":"איאון","en":"Eon","w":["גיבוי בענן","cloud backup"],"st":"ok","src":[4]},
  {"k":"startup","he":"סקיילאופס","en":"ScaleOps","w":["תוכנת ענן","cloud software"],"st":"ok","src":[4]},
  {"k":"office_tech","he":"אוקטה","en":"Okta","w":["ניהול זהויות","identity software"],"st":"ok","src":[4]},
  {"k":"startup","he":"ג'ין","en":"Jeen.ai","w":["בינה מלאכותית","artificial intelligence"],"st":"ok","src":[4]},
  {"k":"startup","he":"אוק","en":"Oak","w":["סייבר","cyber security"],"fl":"18","st":"soon","src":[5]},
  {"k":"office_tech","he":"איירון סורס","en":"ironSource","w":["פרסום באפליקציות","advertising in apps"],"st":"old","src":[20]}] },
 {"b":[43834],"he":"מגדל אלקטרה","en":"Electra Tower","a":"אלון יגאל 98","ae":"Yigal Alon 98","use":"office","st":"ok","note":"fully let","x":751.9,"y":-308.5,"floors":50, t:[
  {"k":"office_tech","he":"גוגל","en":"Google","w":["חיפוש ותוכנה","search and software"],"st":"leaving","src":[6,17],"note":"moves to ToHa 2 during 2027"},
  {"k":"office_tech","he":"פייפאל","en":"PayPal","w":["תשלומים","payments"],"st":"ok","src":[6]},
  {"k":"law","he":"גולדפרב גרוס זליגמן","en":"Goldfarb Gross Seligman","w":["משרד עורכי דין","law firm"],"st":"ok","src":[6,7],"note":"contract until 2037"},
  {"k":"law","he":"אגמון עם טולצ'ינסקי","en":"Agmon with Tulchinsky","w":["משרד עורכי דין","law firm"],"fl":"46-47","st":"ok","src":[7]},
  {"k":"cowork","he":"ריג'ס","en":"Regus","w":["חללי עבודה","co-working"],"st":"old","src":[22]}] },
 {"b":[69090],"he":"עזריאלי טאון","en":"Azrieli Town","a":"בגין מנחם 146","ae":"Menachem Begin 146","use":"office","st":"ok","note":"36 office floors, let since 2021","x":777.9,"y":574.8,"floors":52, t:[
  {"k":"cowork","he":"וויוורק","en":"WeWork","w":["חללי עבודה","co-working"],"st":"ok","src":[8,10],"note":"nine floors in 2019"},
  {"k":"accountants","he":"פי.דבליו.סי ישראל","en":"PwC Israel","w":["רואי חשבון","accountants"],"st":"old","src":[10]},
  {"k":"office_tech","he":"סמסונג","en":"Samsung","w":["מרכז פיתוח","development centre"],"st":"old","src":[10],"note":"six floors in 2019"},
  {"k":"law","he":"פישר FBC","en":"FBC Fischer","w":["משרד עורכי דין","law firm"],"st":"leaving","src":[11],"note":"signed for Givatayim, whether it has moved is unknown"}] },
 {"b":[63118],"he":"מגדל מידטאון","en":"Midtown Tower","a":"בגין מנחם 144","ae":"Menachem Begin 144","use":"office","st":"ok","note":"50 floors","x":673.9,"y":502.9,"floors":58, t:[
  {"k":"accountants","he":"אי.ווי ישראל","en":"EY Israel","w":["רואי חשבון","accountants"],"st":"ok","src":[9],"note":"21 floors of its own, own entrance and six lifts"},
  {"k":"cowork","he":"וויוורק","en":"WeWork","w":["חללי עבודה","co-working"],"st":"ok","src":[8],"note":"top floors"},
  {"k":"hotel","he":"פליי מידטאון","en":"Play Midtown","w":["מלון","hotel"],"st":"listed","src":[23],"note":"address Begin 144a, tower not certain"}] },
 {"b":[68235,15640],"he":"מגדלי המגורים מידטאון","en":"Midtown Residences","a":"בגין מנחם 144","ae":"Menachem Begin 144","use":"homes","st":"ok","x":684.9,"y":574.7,"floors":54},
 {"b":[19141],"he":"המגדל המשולש","en":"Azrieli Triangular Tower","a":"בגין מנחם 132","ae":"Menachem Begin 132","use":"office","st":"ok","x":524.1,"y":114.5,"floors":46, t:[
  {"k":"office_tech","he":"ראפיד","en":"Rapyd","w":["תשלומים","payments"],"st":"old","src":[12],"note":"eight floors by the contract of 2021"},
  {"k":"law","he":"גולדפרב גרוס זליגמן","en":"Goldfarb Gross Seligman","w":["משרד עורכי דין","law firm"],"fl":"43","st":"ok","src":[7],"note":"second office"}] },
 {"b":[19166],"he":"המגדל העגול","en":"Azrieli Round Tower","a":"בגין מנחם 132","ae":"Menachem Begin 132","use":"office","st":"ok","note":"floor 49: a steakhouse is announced, see handover","x":508.9,"y":186.5,"floors":49, t:[
  {"k":"accountants","he":"דלויט ישראל","en":"Deloitte Israel","w":["רואי חשבון","accountants"],"st":"ok","src":[14]},
  {"k":"law","he":"ארנון, תדמור-לוי","en":"Arnon, Tadmor-Levy","w":["משרד עורכי דין","law firm"],"st":"ok","src":[7],"note":"tower not named in the source"}] },
 {"b":[19165],"he":"המגדל המרובע","en":"Azrieli Square Tower","a":"בגין מנחם 132","ae":"Menachem Begin 132","use":"office","st":"ok","note":"no list of tenants of the offices found","x":580.7,"y":193.1,"floors":42, t:[
  {"k":"hotel","he":"קראון פלזה","en":"Crowne Plaza","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[15625],"he":"מגדל הספירלה","en":"Azrieli Spiral Tower","a":"בגין מנחם 138","ae":"Menachem Begin 138","use":"site","st":"soon","note":"91 floors planned: shops, offices, flats, hotel; still a building site","x":581.8,"y":346.2,"floors":50, t:[
  {"k":"office_tech","he":"ראפיד","en":"Rapyd","w":["תשלומים","payments"],"st":"soon","src":[12],"note":"seven floors by the contract of 2021"},
  {"k":"law","he":"נשיץ ברנדס אמיר","en":"Naschitz Brandes Amir","w":["משרד עורכי דין","law firm"],"st":"soon","src":[13],"note":"five floors"}] },
 {"b":[5599],"he":"מגדל המילניום","en":"Millennium Tower","a":"הארבעה 17","ae":"HaArbaa 17","use":"office","st":"ok","x":13.2,"y":-238.5,"floors":40, t:[
  {"k":"accountants","he":"קיי.פי.אם.ג'י סומך חייקין","en":"KPMG Somekh Chaikin","w":["רואי חשבון","accountants"],"st":"ok","src":[15]}] },
 {"b":[5571],"he":"בית פלטינום","en":"Platinum House","a":"הארבעה 21","ae":"HaArbaa 21","use":"office","st":"ok","note":"no list of tenants found","x":101.3,"y":-240.7,"floors":40},
 {"b":[44261,64718],"he":"מגדלי הארבעה","en":"HaArbaa Towers","a":"הארבעה 28","ae":"HaArbaa 28","use":"office","st":"ok","note":"no list of tenants found; restaurants on floor 14 of both","x":34.4,"y":-297.0,"floors":50},
 {"b":[65475],"he":"מגדל המוזיאון","en":"Museum Tower","a":"ברקוביץ 4","ae":"Berkovich 4","use":"office","st":"ok","x":79.2,"y":648.0,"floors":25, t:[
  {"k":"law","he":"שבולת","en":"Shibolet","w":["משרד עורכי דין","law firm"],"st":"ok","src":[7]}] },
 {"b":[24256],"he":"בית אמריקה","en":"America House","a":"שאול המלך 35","ae":"Shaul HaMelech 35","use":"office","st":"ok","note":"13 floors","x":347.0,"y":541.6,"floors":14, t:[
  {"k":"cowork","he":"וויוורק","en":"WeWork","w":["חללי עבודה","co-working"],"st":"ok","src":[8]}] },
 {"b":[9596],"he":"תוהא 1","en":"ToHa 1","a":"תוצרת הארץ","ae":"Totzeret HaAretz","use":"office","st":"ok","note":"about 30 floors","x":925.8,"y":-9.8,"floors":29, t:[
  {"k":"cowork","he":"וויוורק","en":"WeWork","w":["חללי עבודה","co-working"],"st":"ok","src":[8]},
  {"k":"office_tech","he":"נטורל אינטליג'נס","en":"Natural Intelligence","w":["השוואת מוצרים ברשת","product comparison sites"],"st":"old","src":[16]},
  {"k":"office_tech","he":"טופין","en":"Tufin","w":["סייבר","cyber security"],"st":"old","src":[16]},
  {"k":"office_tech","he":"דיינמיק ילד","en":"Dynamic Yield","w":["התאמה אישית לאתרים","website software"],"st":"old","src":[16]},
  {"k":"accountants","he":"דיסקונט השקעות","en":"Discount Investment","w":["חברת אחזקות","holding company"],"st":"old","src":[16]}] },
 {"b":[9650],"he":"תוהא 2","en":"ToHa 2","a":"אלון יגאל 114","ae":"Yigal Alon 114","use":"site","st":"soon","note":"77 floors, structure finished, first tenants from January 2027; our map shows ten floors","x":873.7,"y":43.9,"floors":10, t:[
  {"k":"office_tech","he":"גוגל","en":"Google","w":["חיפוש ותוכנה","search and software"],"st":"soon","src":[17],"note":"20 floors"},
  {"k":"office_tech","he":"סיילספורס","en":"Salesforce","w":["תוכנה","software"],"st":"soon","src":[17],"note":"five floors"},
  {"k":"cowork","he":"וויוורק","en":"WeWork","w":["חללי עבודה, בהם טרנסמיט סקיוריטי, דרייבנטס ונאבאן","co-working, among others for Transmit Security, DriveNets and Navan"],"st":"soon","src":[17]}] },
 {"b":[65097,65072],"he":"מגדלי סנטרל פארק","en":"Central Park Towers","a":"ההשכלה 17","ae":"HaHaskala 17","use":"homes","st":"ok","note":"flats; kindergartens and shops on the ground floor","x":863.0,"y":-463.4,"floors":30},
 {"b":[63992],"he":"קריית הממשלה","en":"Government Tower","a":"בגין מנחם 125","ae":"Menachem Begin 125","use":"state","st":"ok","x":300.0,"y":14.9,"floors":42, t:[
  {"k":"ministry","he":"רשות האוכלוסין וההגירה","en":"Population and Immigration Authority","w":["דרכונים ותעודות זהות","passports and identity cards"],"st":"ok","src":[21]},
  {"k":"ministry","he":"רשות המסים","en":"Tax Authority","w":["מס הכנסה ומע\"מ","income tax and VAT"],"st":"ok","src":[21]},
  {"k":"ministry","he":"שירות התעסוקה","en":"Employment Service","w":["לשכת עבודה","employment office"],"st":"ok","src":[21]}] },
 {"b":[52215],"he":"בית צ'ק פוינט","en":"Check Point House","a":"הסוללים 5","ae":"HaSolelim 5","use":"office","st":"ok","x":897.9,"y":-354.3,"floors":7, t:[
  {"k":"office_tech","he":"צ'ק פוינט","en":"Check Point","w":["סייבר, מטה עולמי","cyber security, head office"],"st":"ok","src":[18]}] },
 {"b":[69483],"he":"בית וויז","en":"Wiz House","a":"ארניה אוסוולדו 30","ae":"Arania 30","use":"site","st":"soon","note":"five storeys, being fitted out for one tenant; which house of the street is not certain","x":-22.7,"y":-290.5,"floors":6, t:[
  {"k":"office_tech","he":"וויז","en":"Wiz","w":["סייבר","cyber security"],"fl":"0-5","st":"soon","src":[19]}] },
 {"b":[24260],"he":"מלון לינק","en":"Link Hotel & Hub","a":"שאול המלך 39","ae":"Shaul HaMelech 39","use":"hotel","st":"ok","note":"pizzeria Zutt one level below the lobby","x":421.8,"y":567.2,"floors":12, t:[
  {"k":"hotel","he":"מלון לינק","en":"Link Hotel & Hub","w":["מלון","hotel"],"st":"ok","src":[24]},
  {"k":"kitchen","he":"צוט","en":"Zutt","w":["פיצרייה מתחת ללובי","pizzeria below the lobby"],"fl":"-1","st":"ok","src":[24],"note":"since December 2025"}] },
 {"b":[24920],"he":"דיזנגוף 99","en":"Dizengoff 99","a":"דיזנגוף 99","ae":"Dizengoff 99","use":"hotel","st":"ok","note":"open since July 2026, 122 rooms on seven floors, restaurant on the ground floor","x":-1184.3,"y":712.3,"floors":8, t:[
  {"k":"hotel","he":"דיזנגוף 99","en":"Dizengoff 99","w":["מלון","hotel"],"st":"ok","src":[25]}] },
 {"b":[31676],"he":"מלון סינמה","en":"Cinema Hotel","a":"זמנהוף 1","ae":"Zamenhof 1","use":"hotel","st":"listed","x":-1074.3,"y":594.2,"floors":5, t:[
  {"k":"hotel","he":"מלון סינמה","en":"Cinema Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[31080],"he":"סנטר שיק","en":"Center Chic Hotel","a":"זמנהוף 2","ae":"Zamenhof 2","use":"hotel","st":"listed","x":-1072.2,"y":549.1,"floors":5, t:[
  {"k":"hotel","he":"סנטר שיק","en":"Center Chic Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[31192],"he":"קוקו","en":"CUCU Hotel","a":"דיזנגוף 83","ae":"Dizengoff 83","use":"hotel","st":"listed","x":-1138.9,"y":484.4,"floors":3, t:[
  {"k":"hotel","he":"קוקו","en":"CUCU Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[24919],"he":"הבית הלבן","en":"The White House Hotel","a":"דיזנגוף 89","ae":"Dizengoff 89","use":"hotel","st":"listed","x":-1162.6,"y":628.2,"floors":4, t:[
  {"k":"hotel","he":"הבית הלבן","en":"The White House Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[31233],"he":"מאייר האוס","en":"Mayer House","a":"דיזנגוף 98","ae":"Dizengoff 98","use":"hotel","st":"listed","x":-1134.4,"y":677.6,"floors":6, t:[
  {"k":"hotel","he":"מאייר האוס","en":"Mayer House","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[25262],"he":"דיזנגוף אווניו","en":"Dizengoff Avenue Hotel","a":"דיזנגוף 133","ae":"Dizengoff 133","use":"hotel","st":"listed","x":-1185.6,"y":1033.8,"floors":4, t:[
  {"k":"hotel","he":"דיזנגוף אווניו","en":"Dizengoff Avenue Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[31340],"he":"פיקסל","en":"Pixel Hotel","a":"ריינס 6","ae":"Reines 6","use":"hotel","st":"listed","note":"works without a reception desk","x":-1056.4,"y":633.5,"floors":4, t:[
  {"k":"hotel","he":"פיקסל","en":"Pixel Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[31460],"he":"וילה לבנה","en":"White Villa","a":"בן ציון 25","ae":"Ben Zion 25","use":"hotel","st":"listed","x":-788.7,"y":24.5,"floors":2, t:[
  {"k":"hotel","he":"וילה לבנה","en":"White Villa","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[32814],"he":"מלון בי ברדיצ'בסקי","en":"Hotel B Berdichevsky","a":"ברדיצ'בסקי 14","ae":"Berdyczewski 14","use":"hotel","st":"listed","x":-556.0,"y":-209.2,"floors":6, t:[
  {"k":"hotel","he":"מלון בי ברדיצ'בסקי","en":"Hotel B Berdichevsky","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[11614],"he":"הרמס ספא","en":"HermeSpa Hotel","a":"בגין מנחם 94","ae":"Menachem Begin 94","use":"hotel","st":"listed","x":92.5,"y":-460.6,"floors":1, t:[
  {"k":"hotel","he":"הרמס ספא","en":"HermeSpa Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[43698],"he":"מלון ויטל","en":"Vital Hotel","a":"ויצמן 14","ae":"Weizmann 14","use":"hotel","st":"listed","x":331.4,"y":964.8,"floors":3, t:[
  {"k":"hotel","he":"מלון ויטל","en":"Vital Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
 {"b":[31110],"he":"מלון אופיר","en":"Ophir Hotel","a":"דיזנגוף 43","ae":"Dizengoff 43","use":"hotel","st":"listed","x":-959.3,"y":202.1,"floors":4, t:[
  {"k":"hotel","he":"מלון אופיר","en":"Ophir Hotel","w":["מלון","hotel"],"st":"listed","src":[23]}] },
];
export const TOWER = Object.fromEntries(TOWERS.flatMap(t => t.b.map(b => [b, t])));   // by building number
