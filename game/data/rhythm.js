// The rhythm of the city: how many people and cars there are, where, on which day and at which hour, who they are and where they go. Read by js/town/. Sources and what is measured or estimated: docs/TOWN.md.
// ------------------------------------------------------------------ places
/** is = character (KINDS). line = middle of a street in map metres (x east, y north), w = how far it reaches to both sides; at + r = a square or a building. k = more or less than the character says; night, day = the same only at night (21-5) or by day; add = another character mixed in [name, share] */
export const AREAS = [
  { id:'diz_square', is:'night', he:'כיכר דיזנגוף', en:'Dizengoff Square', at:[-1121,566], r:72, k:1.15 },
  { id:'dizengoff', is:'night', he:'דיזנגוף', en:'Dizengoff Street', line:[-905,204,-1010,360,-1119,515,-1140,760,-1163,1041], w:30 },
  { id:'diz_center', is:'mall', he:'דיזנגוף סנטר', en:'Dizengoff Center', at:[-935,215], r:86, k:1.1, add:['night', .4] },
  { id:'diz_east', is:'shops', he:'דיזנגוף מזרח', en:'Dizengoff Street, east', line:[-560,118,-639,141,-905,204], w:26, k:.85, add:['night', .35] },
  { id:'habima', is:'square', he:'כיכר הבימה', en:'Habima Square', at:[-601,-26], r:74 },
  { id:'rabin', is:'square', he:'כיכר רבין', en:'Rabin Square', at:[-522,870], r:98, k:.75 },
  { id:'rothschild', is:'boule', he:'שדרות רוטשילד', en:'Rothschild Boulevard', line:[-662,-80,-690,-171,-706,-330,-758,-430,-793,-568], w:34 },
  { id:'gabirol_s', is:'food', he:'אבן גבירול דרום', en:'Ibn Gabirol, south', line:[-405,-40,-415,51,-426,196,-431,278], w:30, k:1.05 },
  { id:'gabirol_n', is:'food', he:'אבן גבירול', en:'Ibn Gabirol', line:[-431,278,-447,530,-463,791,-468,1028], w:30 },
  { id:'kaplan', is:'gov', he:'קפלן', en:'Kaplan', line:[-380,82,-293,70,-121,65,41,73,251,70], w:30, k:1.2 },
  { id:'sarona', is:'mall', he:'שרונה', en:'Sarona', at:[97,-74], r:132 },
  { id:'azrieli', is:'office', he:'מגדלי עזריאלי והשלום', en:'Azrieli towers and HaShalom', at:[355,55], r:120, k:1.1, add:['mall', .5] },
  { id:'hashalom_st', is:'station', he:'תחנת השלום', en:'HaShalom station', line:[470,52,585,30,654,3,745,-18], w:34 },
  { id:'begin_s', is:'office', he:'דרך בגין דרום', en:'Begin Road, south', line:[-94,-615,-10,-520,110,-407], w:32, k:.8, add:['road', .4] },
  { id:'yehudit_st', is:'station', he:'תחנת יהודית', en:'Yehudit station', at:[209,-291], r:58, k:.55, add:['office', .5] },
  { id:'begin_m', is:'office', he:'דרך בגין', en:'Begin Road', line:[110,-407,270,-110,472,259], w:34, k:.9, add:['road', .5] },
  { id:'shaul_st', is:'station', he:'תחנת שאול המלך', en:'Shaul HaMelech station', at:[544,420], r:56, k:.5, add:['office', .4] },
  { id:'begin_n', is:'road', he:'דרך בגין צפון', en:'Begin Road, north', line:[472,259,640,510,798,756,959,869], w:34, add:['office', .25] },
  { id:'yigal', is:'office', he:'יגאל אלון', en:'Yigal Alon', line:[641,-571,753,-196,830,40,908,301,967,466], w:34 },
  { id:'shlosha', is:'old', he:'דרך השלושה', en:'HaShlosha Road', line:[760,-420,860,-430,980,-440], w:34, add:['office', .5] },
  { id:'mozes', is:'road', he:'דרך מוזס', en:'Mozes Road', line:[536,406,744,340,855,302], w:32 },
  { id:'namir', is:'road', he:'דרך נמיר', en:'Namir Road', line:[686,719,746,877,785,1082], w:32 },
  { id:'hashalom', is:'road', he:'דרך השלום', en:'HaShalom Road', line:[795,-45,948,-102,1053,-139], w:32, add:['office', .3] },
  { id:'ichilov', is:'hosp', he:'איכילוב', en:'Ichilov hospital', at:[335,800], r:140 },
  { id:'weizmann', is:'hosp', he:'ויצמן', en:'Weizmann Street', line:[243,490,214,615,229,710,228,811], w:28, k:.7, add:['food', .3] },
  { id:'opera', is:'square', he:'המשכן והמוזיאון', en:'Opera and art museum', at:[-150,345], r:92, k:.8 },
  { id:'shaul', is:'gov', he:'שאול המלך', en:'Shaul HaMelech Boulevard', line:[-429,299,-220,318,-59,334,272,479,530,565], w:32 },
  { id:'arbaa', is:'night', he:'הארבעה', en:'HaArba’a Street', line:[-300,-265,-141,-266,78,-275], w:26, k:.55, add:['office', .55] },
  { id:'cinema', is:'square', he:'הסינמטק', en:'The Cinematheque', at:[-306,-255], r:46, k:.75 },
  { id:'carlebach', is:'old', he:'קרליבך', en:'Carlebach Street', line:[-374,-218,-314,-358,-277,-555], w:28, k:1.25, add:['night', .22] },
  { id:'hashmonaim', is:'old', he:'החשמונאים', en:'HaHashmonaim Street', line:[-851,-213,-700,-255,-334,-358,-25,-385,104,-396], w:26, k:.85 },
  { id:'halevi', is:'old', he:'יהודה הלוי', en:'Yehuda HaLevi Street', line:[-414,-210,-484,-340,-606,-589], w:26, k:1.1, add:['night', .15] },
  { id:'yehudit', is:'old', he:'יד חרוצים ושדרות יהודית', en:'Yehudit Boulevard', line:[259,-283,429,-316,551,-323], w:30, k:.9 },
  { id:'leonardo', is:'gov', he:'ליאונרדו דה וינצ׳י', en:'Leonardo da Vinci Street', line:[-129,-253,-135,72,-172,317,-200,672], w:24, k:.55, add:['home', .7] },
  { id:'dubnov', is:'park', he:'גן דובנוב', en:'Dubnov garden', line:[-245,124,-255,245,-268,400], w:44 },
  { id:'chen', is:'green', he:'שדרות ח״ן', en:'Chen Boulevard', line:[-603,129,-580,227,-571,360,-593,473,-574,589], w:28 },
  { id:'bengurion', is:'green', he:'שדרות בן גוריון', en:'Ben Gurion Boulevard', line:[-760,1083,-670,1012,-461,965], w:28, k:1.25 },
  { id:'david', is:'green', he:'שדרות דוד המלך', en:'King David Boulevard', line:[-458,833,-73,799,229,774], w:28, k:.9 },
  { id:'benzion', is:'boule', he:'שדרות בן ציון', en:'Ben Zion Boulevard', line:[-764,-37,-908,52,-1021,136], w:28, k:.75 },
  { id:'george', is:'shops', he:'המלך ג׳ורג׳', en:'King George Street', line:[-1157,-55,-1060,85,-995,179,-844,436,-775,539], w:26, k:1.05 },
  { id:'shenkin', is:'shops', he:'שינקין', en:'Shenkin Street', line:[-1178,-402,-878,-481,-616,-553], w:26, k:1.15 },
  { id:'ahad', is:'old', he:'אחד העם', en:'Ahad Ha’am Street', line:[-864,-558,-820,-380,-773,-211], w:22, k:.9, add:['home', .5] },
  { id:'masaryk', is:'food', he:'כיכר מסריק', en:'Masaryk Square', line:[-652,729,-690,660,-718,609], w:44, k:.8 },
  { id:'frishman', is:'shops', he:'פרישמן', en:'Frishman Street', line:[-1186,768,-932,759,-627,744], w:24, k:.62, add:['home', .6] },
  { id:'shlomo', is:'home', he:'שלמה המלך', en:'Shlomo HaMelech Street', line:[-778,1080,-846,812,-912,504], w:22, k:1.45 },
  { id:'malkhei', is:'home', he:'מלכי ישראל', en:'Malkhei Israel Street', line:[-581,745,-592,970], w:22, k:1.4 },
  { id:'arlozorov', is:'home', he:'ארלוזורוב', en:'Arlozorov Street', line:[-760,1062,-460,1048,-60,1010,330,975,680,930], w:26, k:1.5, add:['road', .5] },
];
/** what a street is that nobody has described: by the number of [shops, bars and restaurants, offices] within 48 m; the first row that fits */
export const PLAIN = [['night', 0, 6, 0], ['shops', 9, 0, 0], ['food', 0, 4, 0], ['old', 0, 0, 5], ['home', 0, 0, 0]];
// ------------------------------------------------------------------ curves
/** One sign per hour from 0 to 23, 0-9 a-z = 0-35. Days of the calendar: one in the morning on a Friday stands in the row `fri` and is the end of Thursday evening. w = Sunday to Wednesday, t = Thursday.
 *  walk = people on foot, z = 35 on 100 m of pavement · stand = people who stand (they talk, smoke, wait, look), the same measure · sit = share of the benches and steps taken, z = all · car = how full the lanes are, z = a jam. The numbers grow faster than the signs (GROW in js/town/rhythm.js): 2 is one person on 140 m, k about 16 on 100 m */
export const KINDS = {
  night:{ walk:{ w:'85321125999acdccehjkkjgc', t:'96321125999acdccfilnprtu', f:'vuog84359ekpsrnhcabdegkn', s:'omhb63359ejnonlkllkmnmje' }, stand:{ w:'321000012223444345788753', t:'3210000122234443468adfgg', f:'ggd8310135789976545679bc', s:'da8410001355555556899764' },
    sit:{ w:'642100025679bcbbdfhhgfc8', t:'743100025679bcbbdfikmmkj', f:'kj94100259ejnnkgc99bcdee', s:'ga5210026chkkjijkjiiheb8' }, car:{ w:'7521112689888999abbaaa98', t:'8521112689888999abbbccdd', f:'dca5211259bdddb86567789a', s:'98632111245677777789a976' } },
  boule:{ walk:{ w:'42111138gfbbhiecdhhfdca7', t:'53111138gfbbhjfdejjjjkkj', f:'igb63247aeikjheb97789bde', s:'ec842248chlnmkiijiffec96' }, stand:{ w:'211000013433564334454432', t:'2110000134335643355679a9', f:'98521012355665433334567a', s:'875210012345555444555432' },
    sit:{ w:'3210000369789cedaabbba97', t:'4210000369789cedabdeffed', f:'dc52001369eijjifc9889abb', s:'a94100137chklkjjkjihgd96' }, car:{ w:'421111369a99a99aabb98765', t:'521111369a99a99aabbaaa99', f:'986211135799987443456778', s:'765321111234555555567654' } },
  food:{ walk:{ w:'53111249dbbcghfdehiihfb8', t:'63211249dbbcgifefikkkkig', f:'fc852248cgkmmkfb97789abb', s:'a85311369dghhgedefgijhd9' }, stand:{ w:'211000023323443333555432', t:'321000023323443334678875', f:'754210123567754333345566', s:'543100012344444334567643' },
    sit:{ w:'321000024567bcaa9bdedb86', t:'421000024567bcaa9cfhhgec', f:'c953001369dhkjgb9778889a', s:'864100137bfhigfeffghhda7' }, car:{ w:'6321125bcaaabbbbdeec9876', t:'7321125bcaaabbbbdeedccba', f:'b975212469cdddb965556677', s:'765321111234666667789a86' } },
  square:{ walk:{ w:'421111369889bcbbdfgkjeh9', t:'421111369889bcbcehjolhkf', f:'ca6311369dimmlheb8789aba', s:'86321137cimonljjkjhijgd7' }, stand:{ w:'210000012222333345598784', t:'2100000122223333467ba9a7', f:'542100012489987544456776', s:'43210001258aaa9877678753' },
    sit:{ w:'32100003578abcbbdffghfc7', t:'42100003578abcbbdfghihgd', f:'c842001369hmonkhd9889aa8', s:'853100148gmqrponoljihea6' }, car:{ w:'42111248988888899aba9875', t:'4211124898888889abcbbba9', f:'986321235799986445556677', s:'654211111234555555678754' } },
  office:{ walk:{ w:'1100013amj99ijcadkib6432', t:'1100013amj99ikcbflga7765', f:'321001123345543221111111', s:'110000111222222222233321' }, stand:{ w:'000000024333554334321100', t:'000000024333554344322111', f:'110000001111211000000000', s:'000000000000000000001100' },
    sit:{ w:'000000013445aca776532110', t:'000000013445aca776543221', f:'100000001233332110000000', s:'000000000111111111111100' }, car:{ w:'4211138efcaaabbdghfa7654', t:'4211138efcaaabbdhhgca987', f:'765321234678876543333333', s:'332111111222333333456543' } },
  gov:{ walk:{ w:'21100138hfa9gibadhfa7532', t:'21100138hfa9gjcbegfb9976', f:'643211123577664333333332', s:'332111112345555555567643' }, stand:{ w:'110000014333444333322111', t:'110000014333444334433222', f:'211000001222222111111111', s:'110000000111111111222211' },
    sit:{ w:'110000013444898776544221', t:'110000013444898776555443', f:'321000001233432211111111', s:'211000001234444444444321' }, car:{ w:'4211138fgcaaabbdhjga8654', t:'4211138fgcaaabbdiihdba98', f:'875321235789987544445555', s:'543211112233444444679875' } },
  mall:{ walk:{ w:'21000126bbbdjkgegjkkie95', t:'21000126bbbdjkhghlnonlhc', f:'742101248dhkkjeb96667886', s:'431001247bgjjiiijjjllhb6' }, stand:{ w:'100000012334787666888742', t:'100000012334787678abbb95', f:'421000013579997433334443', s:'211000013688877788998643' },
    sit:{ w:'10000001346adfa99bdedb63', t:'10000001346adfa9abehhgd8', f:'6310000148dhkjga75344554', s:'321000025bhmnmllmmlkjf84' }, car:{ w:'4211125aba99aaabdedca865', t:'4211125aba99aaabdeeddcb9', f:'975321235799986543334455', s:'433211111234555555678864' } },
  station:{ walk:{ w:'100003apwnfefghjpwuleb85', t:'100003apwnfehjmprxvokhd9', f:'5310026bfhijjga421111111', s:'21100001122333333334dgc7' }, stand:{ w:'000001498654456679864432', t:'0000014986545678adca8764', f:'210001245667753100000000', s:'000000000000000000018a74' },
    sit:{ w:'000000367555666789975442', t:'000000367555678abba87654', f:'210000134567753100000000', s:'000000001111111111112985' }, car:{ w:'4211139ghdaaabcfijhb8754', t:'4211139ghdaaabcfjjiecba9', f:'875321235789987543333333', s:'332111112222333333689975' } },
  hosp:{ walk:{ w:'3222237ehhgggghhfedb9765', t:'3222237ehhgggghhfedb9765', f:'32222358aabbcba988776654', s:'3222223568abbaaaa9988654' }, stand:{ w:'222112355555555555443333', t:'222112355555555555443333', f:'222112234444444433333332', s:'222111223344444444333322' },
    sit:{ w:'2111113699aabcbaa9876543', t:'2111113699aabcbaa9876543', f:'211111246778998766554432', s:'211111234678888888765433' }, car:{ w:'4222236baaa999aabba86543', t:'4222236baaa999aabba86544', f:'432222346677766554444443', s:'322211122344444444455432' } },
  shops:{ walk:{ w:'32111137abdeggffhjjhda75', t:'32111137abdehhghjlligfda', f:'86422137gnstrme965567887', s:'75321124689abbaa9abccb97' }, stand:{ w:'110000012334444445554321', t:'110000012334444456666554', f:'432100026acccb8532222333', s:'321000012233333333455432' },
    sit:{ w:'2100000145678876789a8532', t:'21000001456788778abbba86', f:'531000149ekllkfa75444444', s:'421000124689aa9988999642' }, car:{ w:'421112379999aaaabcca8765', t:'421112379999aaaabccba998', f:'864211249cddcb8644445566', s:'543211111233444444567643' } },
  old:{ walk:{ w:'110001369877aa889ba75432', t:'110001369877aa88abb98776', f:'532101124567764322222222', s:'221000111233333333444321' }, stand:{ w:'100000023322332223211100', t:'100000023322332233222222', f:'210000011222221100000000', s:'100000000000000000111110' },
    sit:{ w:'100000012223454333322110', t:'100000012223454333333332', f:'210000011223321111111111', s:'110000000111111111122211' }, car:{ w:'3211137dbaa9aaabdeb85543', t:'3211137dbaa9aaabdec98776', f:'643211235788875433333333', s:'332111111222222222345532' } },
  home:{ walk:{ w:'110001256433344456665432', t:'110001256433344456676654', f:'432101234677765443333333', s:'321100123456555455555432' }, stand:{ w:'000000001111111111111100', t:'000000001111111111111111', f:'111000001122221111111111', s:'110000001112221111111110' },
    sit:{ w:'110000012222222233333221', t:'110000012222222233333332', f:'211000012344443332222222', s:'211000012345555444333221' }, car:{ w:'210001354322233345543211', t:'210001354322233345554332', f:'321000123445543222222222', s:'211000011222222222223321' } },
  green:{ walk:{ w:'3211126baaa9aaabdfeca864', t:'3211126baaa9aaabdfedcba8', f:'86422258cgjjigec98888876', s:'543212359ejlljhghihfeca6' }, stand:{ w:'100000022223333344332111', t:'100000022223333344333222', f:'321000023455543333222222', s:'211000023456655555433221' },
    sit:{ w:'21000003789abbabcddb8642', t:'21000003789abbabcddcba87', f:'642100149ejlljhda8766554', s:'43100126bhmonmklljgdb753' }, car:{ w:'321112477666777789976543', t:'321112477666777789987665', f:'653211235788765433344444', s:'432211111223333333445432' } },
  park:{ walk:{ w:'110001255556667abba65432', t:'110001255556667abba66543', f:'321012469cdeedcb97544333', s:'21111247cgjjiijkjf976532' }, stand:{ w:'000000112222222345543211', t:'000000112222222345543322', f:'110000123455543333222211', s:'100000124677777777543211' },
    sit:{ w:'2110001345667789cedb8532', t:'2110001345667789cedca865', f:'532100148dhjjigeb8765554', s:'32100015dkprrqqqsqkd9643' }, car:{ w:'210001243332333344432211', t:'210001243332333344433222', f:'321000123444432222222222', s:'211000111222222222222211' } },
  road:{ walk:{ w:'110001368544455478653221', t:'110001368544455578654433', f:'221001234444433222222222', s:'111000112222222222233321' }, stand:{ w:'000000112111111122211000', t:'000000112111111122211111', f:'000000001111111000000000', s:'000000000000000000001100' },
    sit:{ w:'000000011111111112211100', t:'000000011111111112211110', f:'100000001111111100000000', s:'000000000111111111111100' }, car:{ w:'632225eknjedcddgkppjec97', t:'632225eknjedcdehmqpmihfd', f:'da6432579dfgfecb87666777', s:'653211123456777778bdca86' } },
};
/** share of the tables taken in front of a bar, a cafe (also bakeries and sweets) and every other place to eat, z = all */
export const TABLES = {
  bar:{ w:'pg9200000000111126cjqtts', t:'pg9200000000111129govyzz', f:'zxqf400000028cc9768elrvw', s:'vri81000000058889cgmrsql' }, cafe:{ w:'2000004cjoqonnlmoomjihb5', t:'2000004cjoqonnlmoomkllhb', f:'a520003bktyzzyunga8acca6', s:'84100005frxzzxvvwuqnmjc5' }, food:{ w:'510000000138ntkcadkswume', t:'620000000138nuldbfowzzwq', f:'qj93000004ajswtmd9bkstog', s:'g930000005emvxvpihmuxtkb' },
};
/** The same everywhere, times the share the place has of it. run, dog = on 1000 m of pavement; bike, scooter, rider (deliveries) = on 1000 m of street; taxi = how many of 35 moving cars are taxis; bus = buses an hour on a big street; line = the free weekend lines (none by day on Friday, none on workdays) */
export const COMMON = {
  run:{ w:'000024984222112246763200', t:'000024984222112246652100', f:'000013799753211123221000', s:'00001269b875321124653100' },
  dog:{ w:'421124aca52233346aa99863', t:'421124aca52233346aa99864', f:'5311237abb97654699876655', s:'53111259cca8654579a98764' },
  bike:{ w:'2100025cga777778bfgc9753', t:'2100025cga777778bfgcaa98', f:'653211358bdeca7644456666', s:'5432111247bdddccba987643' },
  scooter:{ w:'4210025djb88899adihebb86', t:'5210025djb88899adihfeded', f:'c96311359cdedba8777899aa', s:'a7421112489aaaaaabcdcb86' },
  rider:{ w:'53211125778bihb89cklkgc8', t:'63211125778bihb89cllkhea', f:'a7531112469cedcabdghgeca', s:'875311112479deedcehkkgb7' },
  taxi:{ w:'ihggea433333333333457bdg', t:'jihgea43333333333457adfh', f:'jkkkhb7543333345778899ab', s:'bcdcba988888888888876789' },
  bus:{ w:'2100006ghgecbbbcegihc975', t:'2100006ghgecbbbcegihdba8', f:'5210004accba974100000000', s:'000000000000000000026985' },
  line:{ w:'000000000000000000000000', t:'000000000000000000000000', f:'000000000000000000444444', s:'440000000244444442000000' },
};
/** what drives, in signs like above, times the usual share of the kind (data/traffic.js, z = 2 times as many): vans and lorries bring the goods before the shops open, shared taxis also on Shabbat. Taxis, buses and scooters follow COMMON */
export const WHEELS = {
  van:{ w:'523259rxzwqmkjigdb976543', t:'523259rxzwqmkjigdb976543', f:'51235aqvyvpjd97654443333', s:'221112222222222222222334' }, truck:{ w:'0023avzywsnjgfdb63211100', t:'0023avzywsnjgfdb63211100', f:'0022atyxsmf9420000000000', s:'000000000000000000000000' },
  sherut:{ w:'864247eijigffffgijjigeca', t:'a64247eijigffffgijjihhgf', f:'d95347eghihhgfeccdefgffe', s:'da5432358bdefffffeefhgeb' }, sport:{ w:'c9643347aaaabbcccdefghge', t:'c9643347aaaabbcccefhijkk', f:'klie8445aceggfedccefhijk', s:'kkfb7434aceggfedccefhhge' },
};
/** share of a character in COMMON (1 = as the curve says) */
export const SHARE = {
  night:{ run:.6, dog:1.1, bike:1, scooter:1.3, rider:1.6, bus:1 }, boule:{ run:2, dog:2, bike:2.4, scooter:2.2, rider:1.4, bus:.2 }, food:{ run:.6, dog:1, bike:1.2, scooter:1.4, rider:1.6, bus:1 }, square:{ run:1.2, dog:2, bike:1.6, scooter:1.6, rider:.8, bus:0 },
  office:{ run:.4, dog:.1, bike:1, scooter:1.6, rider:1.4, bus:.9 }, gov:{ run:.6, dog:.3, bike:1, scooter:1.3, rider:.8, bus:1 }, mall:{ run:.6, dog:.8, bike:.8, scooter:1, rider:1.2, bus:.3 }, station:{ run:.2, dog:.1, bike:1, scooter:2, rider:.6, bus:1 }, hosp:{ run:.2, dog:.1, bike:.6, scooter:.8, rider:1, bus:1 },
  shops:{ run:.4, dog:.9, bike:1.1, scooter:1.4, rider:1.2, bus:.8 }, old:{ run:.4, dog:.4, bike:.9, scooter:1.2, rider:1, bus:.5 }, home:{ run:.7, dog:1.6, bike:.8, scooter:.7, rider:.9, bus:.1 }, green:{ run:2.4, dog:2.6, bike:2, scooter:1.5, rider:.8, bus:.2 }, park:{ run:4, dog:4, bike:.8, scooter:.4, rider:.1, bus:0 }, road:{ run:.3, dog:.1, bike:.6, scooter:.7, rider:.6, bus:1.4 },
};
// ------------------------------------------------------------------ who
/** Kinds of people. fig = figures by group (GROUPS) with weight; way = names of data/gaits.js WAYS with weight; co = share who are not alone, tie = names of data/company.js TIES; to = where they go (GOALS) with weight; v = faster or slower; has = things with them [name, place, weight]; olive, white, dark = clothes that tell who it is */
export const TYPES = {
  office:{ fig:'biz:5 plain:4 young:2', way:'brisk:5 hurry:3 coffee:2.4 caller:2.4 texting:2.4 strap:2 plain:4 heels:2 model:1', co:.2, tie:'colleagues:5 boss:1', to:'office:6 cafe:1.5 stop:1', v:1.06 },
  leave:{ fig:'biz:5 plain:4 young:2', way:'plain:4 tired:3 texting:3 caller:3 brisk:3 strap:2 load_r:1 hurry:1', co:.25, tie:'colleagues:5 friends:1', to:'station:3 stop:3 home:2 shop:1.4 bar:.6 gym:.5' },
  lunch:{ fig:'biz:4 plain:4 young:4', way:'plain:5 amble:2 texting:2 pockets:1 folded:1', co:.68, tie:'colleagues:8 friends:2 boss:.6', to:'food:5 cafe:3 office:4', v:.95 },
  tech:{ fig:'young:6 plain:3 biz:1', way:'texting:3 coffee:2.4 cool:2 plain:4 strap:2 hiker:1.4 pockets:2', co:.35, tie:'colleagues:5 friends:2', to:'office:5 cafe:3 food:2' },
  worker:{ fig:'work:5 male:3', way:'boots:4 tired:3 plain:2 load:1', co:.3, tie:'colleagues:5', to:'work:4 stop:3 kiosk:2' },
  clean:{ fig:'hand:6 older:1.5', way:'tired:4 plain:2 load_l:1', co:.12, tie:'colleagues:3 friends:1', to:'office:3 stop:3 shop:1', v:.9 },
  home:{ fig:'plain:5 young:4 older:1.6', way:'plain:6 amble:2.4 load:2 load_r:1.4 market:.5 texting:2 caller:1.4 pockets:2 flipflop:.8', co:.3, tie:'couple:3 friends:2 neighbours:2 flatmates:2 parent:1.4 best:1', to:'home:5 shop:4 cafe:1.4 kiosk:1' },
  old:{ fig:'older:1', way:'aged:5 cane:3 hands_back:2.4 amble:2 market:3 load_l:1', co:.34, tie:'couple_old:4 carer:3 neighbours:2 parent:1.4', to:'park:3 shop:3 cafe:2 home:3 clinic:1.6', v:.95 },
  shop:{ fig:'plain:5 young:4 older:1.4', way:'load:3 load_l:2 load_r:2 plain:4 amble:2 heels:1 texting:1', co:.45, tie:'friends:3 best:2 couple:3 sisters:2 parent:2', to:'shop:7 cafe:2 stop:1 home:1', v:.93 },
  food:{ fig:'plain:4 young:5 older:1', way:'plain:5 amble:3 cool:1 heels:1.4 in_love:.6 pockets:1.4', co:.78, tie:'friends:4 couple:4 best:2 couple_new:1.4 couple_old:1 colleagues:1', to:'food:7 bar:2 cafe:2 home:1', v:.92 },
  night:{ fig:'young:8 plain:2.4', way:'plain:4 cool:3 swagger:1.4 heels:3 model:1.4 texting:1.4 caller:1 tipsy:.8 pockets:2 dancer:.5 in_love:.6', co:.74, tie:'friends:5 best:3 couple_new:2 date:1.4 flatmates:1.4 army:1.4 study:1 band:.4 couple_cross:.5', to:'bar:8 kiosk:1 falafel:1.6 home:1.6 stop:.6', v:.95 },
  late:{ fig:'young:8 plain:2', way:'tipsy:3 plain:4 tired:2 cool:1.4 texting:2 in_love:1 swagger:1', co:.66, tie:'friends:5 best:3 couple_new:2 couple_cross:1 flatmates:2 army:1', to:'home:5 falafel:3 bar:2.4 stop:1', v:.92 },
  date:{ fig:'young:5 plain:4', way:'in_love:2 amble:3 plain:3 heels:1', co:1, tie:'couple_new:3 couple:3 date:2.4 couple_cross:.5', to:'bar:3 food:3 gelato:1.6 park:1.4 home:1', v:.88 },
  tour:{ fig:'plain:5 young:3 older:2', way:'tourist:7 amble:2 hiker:1', co:.75, tie:'tourists:6 couple:3 couple_old:1', to:'sight:5 hotel:1.4 food:2 cafe:2 shop:2', v:.86 },
  arrive:{ fig:'plain:5 young:4 biz:1', way:'trolley:1', co:.3, tie:'tourists:3 couple:2', to:'hotel:3 station:4 home:1.4 stop:1' },
  run:{ fig:'sport:5 young:1', way:'puffed:2 plain:3', run:1, co:.16, tie:'running:1', to:'park:4 home:1 green:3', v:1 },
  dog:{ fig:'plain:5 young:4 older:2', way:'amble:4 plain:3 texting:2 hands_back:1 flipflop:1', dog:1, co:.14, tie:'couple:2 neighbours:2 friends:1', to:'park:4 green:4 home:3', v:.84 },
  pray:{ fig:'pious:5 older:2', way:'plain:5 amble:3 hands_back:2 aged:1.4', kip:1, white:.8, bare:1, co:.42, tie:'brothers:3 parent:2 neighbours:3 couple:2 couple_old:1.4', to:'synagogue:8 home:2', v:.94 },
  culture:{ fig:'older:3 plain:4 biz:1.6 young:2', way:'plain:5 amble:3 heels:2 aged:1 hands_back:1', co:.82, tie:'couple:4 couple_old:3 best:3 friends:2 parent:1', to:'theatre:8 cafe:1.4 food:1.4', v:.9 },
  sold:{ fig:'army:1', way:'hiker:4 strap:2 texting:2 plain:2 tired:1.4', olive:1, co:.4, tie:'army:1', to:'station:6 stop:3 home:2 food:1', has:[['duffel','back',1]] },
  med:{ fig:'med:5 plain:3', way:'tired:3 brisk:3 coffee:1.4 plain:2', co:.25, tie:'colleagues:1', to:'hospital:6 stop:2 cafe:2' },
  visit:{ fig:'plain:5 older:4 young:2', way:'plain:4 load_r:2 sad:1 tired:1.4 aged:2 cane:1', co:.5, tie:'parent:4 couple:2 couple_old:3 carer:2 sisters:1 brothers:1', to:'hospital:7 stop:2 cafe:1', v:.92 },
  stud:{ fig:'young:1', way:'texting:4 hiker:2.4 cool:2 plain:3 strap:2 pockets:1', co:.42, tie:'study:4 friends:3 best:2', to:'college:3 cafe:3 stop:2 home:1' },
  sun:{ fig:'plain:5 young:4 older:2', way:'amble:5 plain:4 in_love:1 load_r:.6 flipflop:.6', co:.72, tie:'couple:4 friends:3 couple_old:1.4 sisters:1 brothers:1 parent:2 best:2', to:'park:4 cafe:4 sight:3 green:2 food:1.4', v:.84 },
};
/** who walks there: from-to then kinds of people with weights. w = Sunday to Thursday, f = Friday, s = Shabbat; rows are read one after the other, the first whose hours fit */
export const WHO = {
  night:{ w:'5-7 clean:3 run:2 dog:2 worker:3 home:1|7-10 office:5 home:3 dog:2 run:1 stud:1 old:1 worker:1|10-17 shop:5 home:3 tour:2 old:2 lunch:2 stud:1 dog:.6|17-20 home:4 shop:3 food:3 date:1 leave:2 dog:2 tour:1 run:.6|20-24 night:5 food:3 date:2 home:1 dog:1 tour:.6|0-5 late:6 night:3 date:1', f:'0-5 night:6 late:5 date:1.4|5-8 clean:2 late:2 run:3 dog:3 home:1|8-16 shop:4 food:5 sun:3 home:2 tour:2 dog:1.4 date:1 old:1|16-19 home:3 dog:3 pray:1.4 tour:1 date:1 sun:1|19-24 night:5 food:3 date:3 home:1 dog:.6', s:'0-5 night:5 late:6 date:1|5-9 run:4 dog:5 pray:2 old:2 late:1|9-18 sun:7 food:3 tour:3 dog:2 old:1.4 date:1.4 run:.6 pray:.4|18-24 food:4 night:3 date:3 sun:2 home:1' },
  boule:{ w:'5-7 run:4 dog:3 clean:3 worker:2|7-11 tech:5 office:6 dog:1.6 run:1 stud:1 old:.6|11-15 lunch:7 tech:3 tour:2 old:.6 sun:.6|15-19 leave:5 tech:3 tour:1.4 dog:1.4 run:1 date:1|19-24 food:4 night:3 date:3 dog:1.4 tour:1 run:.6|0-5 late:6 night:3', f:'0-5 night:6 late:5|5-8 run:5 dog:4 clean:1 late:1|8-16 sun:6 food:4 tour:3 dog:2 run:1 old:1|16-24 food:3 date:3 night:3 dog:2 tour:1 pray:.6', s:'0-5 night:5 late:6|5-9 run:6 dog:6 pray:1.4 old:1.4|9-18 sun:8 tour:3 dog:3 run:1.4 old:1.4 food:1.4 pray:.4|18-24 food:3 date:3 sun:2 dog:2 night:1.4' },
  food:{ w:'5-7 clean:3 worker:3 run:2 dog:2 home:1|7-10 office:5 home:4 dog:1.6 stud:1 old:1.4 worker:1 run:.6|10-12 home:4 shop:4 old:4 office:1|12-15 lunch:5 shop:3 old:2 home:2|15-19 leave:4 shop:3 home:4 old:1.4 dog:1 stud:1|19-24 food:6 date:2 home:3 dog:1.4 night:1.4 culture:1|0-5 late:4 night:2 home:1', f:'0-5 late:5 night:4|5-8 dog:3 run:3 home:2 clean:1|8-16 shop:6 food:5 home:4 old:2 sun:2 dog:1|16-19 home:3 dog:3 pray:2 old:1|19-24 food:5 date:3 night:3 home:1', s:'0-5 late:5 night:3|5-9 dog:5 run:4 pray:3 old:2|9-18 sun:7 food:4 dog:2 old:2 tour:1 pray:.6|18-24 food:5 date:2 sun:2 home:2 night:1' },
  square:{ w:'5-8 run:4 dog:4 clean:3 worker:1|8-11 dog:3 old:3 office:3 stud:2 tour:1|11-16 tour:3 old:2 lunch:3 stud:2 sun:2|16-19 sun:3 dog:3 stud:2 date:1 culture:1|19-21 culture:8 date:1.4 food:1|21-24 culture:6 date:2 night:2 dog:1|0-5 late:4 night:2', f:'0-5 late:5 night:4|5-9 run:4 dog:5 old:2|9-16 sun:7 dog:2 tour:2 old:2 food:2 culture:1|16-19 dog:3 pray:2 sun:2 date:1|19-24 date:3 night:3 culture:2 dog:1', s:'0-5 late:5 night:3|5-8 run:5 dog:6 pray:1|8-12 sun:7 dog:4 tour:2 old:2 run:1.4 pray:2|12-18 sun:8 tour:3 dog:2.4 old:2 date:1|18-24 culture:3 date:3 sun:2 dog:1.4 night:1.4' },
  office:{ w:'5-7 clean:4 worker:3 office:2|7-11 office:9 tech:3 worker:.6 med:.2|11-15 lunch:8 office:2 worker:.6|15-20 leave:9 tech:1.4 clean:.6|20-24 leave:3 clean:2 food:2 home:1|0-5 worker:2 clean:2 late:1', f:'0-5 late:3 night:2|5-24 home:2 worker:1.4 dog:1 shop:1 run:1', s:'0-24 dog:2 run:2 home:2 sun:1.4 tour:1' },
  gov:{ w:'5-7 clean:4 worker:3 sold:2 run:1|7-11 office:7 sold:3 worker:1|11-15 lunch:6 sold:2 office:2 home:.6|15-20 leave:7 sold:3 home:1 run:.6 dog:.4|20-24 leave:2 food:2 home:2 dog:1|0-5 late:2 worker:1 sold:.6', f:'0-5 late:4 night:2|5-24 home:2 shop:2 dog:1.4 sun:1.4 run:1 sold:.6', s:'0-5 late:3|5-18 sun:4 dog:3 run:3 home:1 pray:.6|18-24 home:2 food:2 date:1 sold:1' },
  mall:{ w:'5-8 clean:4 worker:3 office:2|8-11 shop:4 office:3 old:1.4 worker:.6|11-15 lunch:6 shop:5 tour:1|15-19 shop:7 leave:3 stud:1.4 sun:1|19-24 food:6 shop:3 date:2 night:1|0-5 late:3 clean:1', f:'0-5 night:3 late:4|5-9 clean:2 dog:1 run:1|9-16 shop:6 food:4 sun:3 tour:1|16-24 sun:2 date:2 food:3 dog:1', s:'0-5 late:4|5-9 dog:3 run:3|9-18 sun:7 food:3 tour:2 shop:1|18-24 food:4 shop:4 date:2 sun:1' },
  station:{ w:'5-7 worker:5 office:3 sold:2 clean:2|7-11 office:8 stud:2 sold:2 arrive:1 worker:.6|11-15 stud:3 home:3 arrive:2 sold:1.4 lunch:1|15-20 leave:9 stud:2 sold:2 arrive:1|20-24 leave:3 stud:2 arrive:1.4 night:1 home:2|0-5 late:3 worker:1', f:'0-5 late:4 night:1|5-15 arrive:3 sold:4 stud:2 shop:2 home:3|15-24 home:1 dog:1', s:'0-18 dog:1 home:1 sun:1|18-24 sold:4 arrive:4 stud:3 home:2' },
  hosp:{ w:'0-6 med:4 visit:2|6-9 med:5 visit:3 office:2 worker:.6|9-20 visit:7 med:3 old:2|20-24 visit:4 med:4', f:'0-6 med:4 visit:2|6-24 visit:6 med:3 old:1', s:'0-6 med:4 visit:2|6-24 visit:7 med:3 old:.6 pray:.4' },
  shops:{ w:'5-8 clean:3 worker:3 dog:2 run:1.4 home:1|8-10 office:4 home:4 stud:2 old:1.4 dog:1|10-17 shop:7 home:2 old:2 tour:1.4 stud:1.4 lunch:1.4|17-20 shop:6 home:3 leave:2 stud:1 date:.6|20-24 food:3 home:3 night:2 dog:1.4 date:1|0-5 late:4 home:1', f:'0-5 late:5 night:3|5-8 dog:3 run:2 home:2|8-17 shop:7 sun:4 food:3 tour:2 home:1.4|17-24 home:2 date:2 dog:2 night:2 pray:1', s:'0-5 late:4 night:2|5-9 dog:5 run:3 pray:3|9-18 sun:6 dog:2 food:2 tour:2 home:1.4 pray:.6|18-24 food:3 home:2 date:2 shop:1' },
  old:{ w:'5-8 worker:6 clean:3 office:1|8-11 office:5 worker:4 home:1 clean:.6|11-15 lunch:5 worker:3 office:2|15-19 leave:6 worker:3 home:2|19-24 home:3 dog:1.4 food:1.4 night:1 leave:1|0-5 late:2 worker:1.4 home:1', f:'0-5 late:5 night:3|5-24 home:3 dog:2 worker:1.4 shop:1 run:.6 pray:.6', s:'0-5 late:4 night:1|5-24 home:3 dog:3 run:1 sun:1.4 pray:1' },
  home:{ w:'5-8 dog:4 run:2 worker:2 clean:1.4 home:2|8-10 home:5 office:4 dog:3 stud:1.4 old:1|10-16 home:5 old:3 dog:1.4 worker:1|16-20 home:7 dog:3 leave:3 old:1 run:1|20-24 home:5 dog:3 date:1 food:1.4|0-5 late:3 home:2', f:'0-5 late:5 home:1|5-9 dog:5 run:2 home:2|9-16 home:6 shop:3 dog:2 old:2|16-19 pray:4 home:3 dog:3|19-24 home:3 date:2 food:2 dog:1.4 night:1', s:'0-5 late:4 home:1|5-8 dog:5 run:3 pray:2|8-12 pray:4 dog:4 sun:3 home:2 old:1.4|12-16 sun:4 dog:3 home:3|16-19 pray:3 sun:3 dog:3 home:2|19-24 home:4 food:2 date:2 dog:2' },
  green:{ w:'5-8 run:6 dog:6 clean:1|8-11 office:3 dog:4 old:3 run:1.4 home:2 stud:1|11-16 old:4 home:3 dog:2 sun:2 stud:1|16-20 dog:4 home:3 leave:2 run:3 sun:1.4|20-24 dog:3 home:2 date:2 run:1.4 food:1|0-5 late:3 dog:.6', f:'0-5 late:5|5-9 run:6 dog:6|9-16 sun:7 dog:3 food:1.4 old:1.4 run:1|16-24 dog:3 pray:2 home:2 date:2 sun:1', s:'0-5 late:4|5-9 run:6 dog:7 pray:2|9-18 sun:8 dog:3 run:1.4 old:1.4 pray:.6 tour:1|18-24 dog:3 date:2 home:2 sun:1' },
  park:{ w:'5-8 run:6 dog:7|8-16 old:5 dog:4 home:2 sun:2 lunch:2 run:1|16-20 dog:5 sun:3 run:3 home:2 stud:1|20-24 dog:3 date:3 run:1|0-5 late:2', f:'0-5 late:3|5-9 run:6 dog:7|9-16 sun:8 dog:3 run:1|16-24 dog:4 date:2 sun:1 pray:.6', s:'0-5 late:3|5-9 run:6 dog:7|9-18 sun:9 dog:3 run:1 old:1|18-24 dog:3 date:2' },
  road:{ w:'5-8 worker:5 office:3 clean:2|8-11 office:6 worker:1 stud:1|11-15 lunch:3 home:2 worker:2|15-20 leave:6 run:1 stud:1|20-24 home:2 leave:2 night:1|0-5 late:3', f:'0-5 late:4|5-24 home:2 run:1 dog:1 shop:1', s:'0-24 run:2 dog:1 home:1 sun:1' },
};
/** figures by group: tags or beginnings of the id */
export const GROUPS = {
  biz:'business_female_02 business_male_04 business_male_06 male_adult_08 female_adult_05 male_adult_03',
  plain:'female_adult_05 female_adult_12 female_adult_13 female_adult_15 female_adult_17 male_adult_04 male_adult_05 male_adult_08 male_adult_09 male_adult_11 male_adult_12 male_adult_16 female_adult_04 female_adult_08 female_adult_06',
  young:'female_adult_01 female_adult_04 female_adult_08 female_adult_12 female_adult_15 female_adult_17 male_adult_01 male_adult_04 male_adult_06 male_adult_09 male_adult_11 male_adult_12 male_adult_16 male_adult_17 male_adult_18 male_adult_20',
  older:'female_adult_13 female_adult_06 male_adult_03 male_adult_05 male_adult_14 business_male_04 business_female_02', male:'male_adult_04 male_adult_09 male_adult_12 male_adult_17 male_adult_20 male_adult_16',
  work:'construction_male_07 male_adult_16 male_adult_09', hand:'male_adult_16 male_adult_09 female_adult_08 female_adult_17 female_adult_12', army:'male_adult_14 male_adult_08 female_adult_01', sport:'sports_male_04 male_adult_16 male_adult_09 female_adult_08 female_adult_17 female_adult_12', med:'medical_male_02', pious:'male_adult_08 male_adult_03 male_adult_05 male_adult_09 male_adult_11 male_adult_04 female_adult_15 female_adult_13 female_adult_05',
};
/** where people go. shops, houses, inst = kinds of data/shops.js, of the houses (flat, office, tower, hotel) and of data/institutions.js; at = places of their own [x, y]; far = how far somebody walks for it (metres), n = how many are known at a time around the player, stay = seconds one stays there in the street; whoever has no `stay` goes in. open = hours (above 24 = after midnight; a day that is missing is like w) */
export const GOALS = {
  office:{ houses:'office tower', far:900, n:5 }, work:{ houses:'office tower flat', far:900, n:3 }, home:{ houses:'flat', far:480, n:9 }, hotel:{ houses:'hotel', far:900, n:1 },
  shop:{ shops:'clothes shoes sport cosmetics jewels books electro bakery market street home toys bags optic print flowers pharm health butcher greens fish deli wineshop pets music gallery bank', far:420, n:9, open:{ w:[9,20], t:[9,21], f:[8.5,15], s:null } }, kiosk:{ shops:'kiosk market street juice', far:300, n:3 }, gelato:{ shops:'gelato sweet juice', far:420, n:2, open:{ w:[11,24], s:[11,24] } }, gym:{ shops:'gym', far:600, n:1, open:{ w:[6,22], f:[7,16], s:[9,17] } },
  cafe:{ shops:'cafe bakery', far:380, n:5, open:{ w:[6.5,22.5], f:[6.5,23], s:[8,23] } }, food:{ shops:'rest italian asian burger pizza grill fish hummus shawarma falafel deli', far:480, n:6, open:{ w:[11,24], t:[11,25], f:[10.5,25], s:[11,24.5] } }, falafel:{ shops:'falafel shawarma pizza burger street', far:500, n:3, open:{ w:[11,26], t:[11,28], f:[11,28], s:[11,27] } }, bar:{ shops:'bar wine', far:480, n:7, open:{ w:[17.5,27], t:[17.5,28], f:[18,28], s:[17.5,27] } },
  synagogue:{ inst:'synagogue', far:700, n:3 }, theatre:{ inst:'theatre cinema museum culture', far:600, n:2, open:{ w:[9.5,20.9], f:[9.5,21], s:[10,20.9] } }, hospital:{ inst:'hospital clinic healthfund', far:600, n:2 }, clinic:{ inst:'healthfund clinic pharmacy', far:500, n:2, open:{ w:[7.5,19], f:[8,13], s:null } }, college:{ inst:'college library school', far:700, n:2, open:{ w:[8,20], f:null, s:null } },
  station:{ at:[[647,59],[209,-291],[544,420],[971,970],[-327,-600]], far:1100, n:2, open:{ w:[5,25], f:[5,15.5], s:[18.5,25] } }, stop:{ stops:1, far:420, n:4, stay:[40,200], open:{ w:[5.3,24.5], f:[5.3,24.5], s:[9,25] } },
  park:{ at:[[-262,250],[-262,390],[97,-90],[60,-20],[-601,-26],[-522,850],[-1121,566]], far:800, n:3, stay:[30,160] }, green:{ at:[[-580,300],[-590,480],[-640,1000],[-250,815],[60,790],[-700,-250],[-770,-480],[-960,90]], far:800, n:3, stay:[15,60] }, sight:{ at:[[-1121,566],[-601,-26],[-522,870],[97,-74],[-735,-380],[-690,-160],[-150,345],[355,55]], far:1000, n:3, stay:[25,90] },
};
// ------------------------------------------------------------------ what changes the numbers
/** factors on the curves: walk, stand, sit, run, dog, bike, scooter, rider, car, taxi. rain from g.sky.rain (full at 1); alarm = the minutes of a rocket alarm; match = a football evening while they play, after = the hour after it; holiday = on top of the row of Shabbat; rally = streets around it while people come and go; winter (2026) and summer (2023) by [day, evening, night] */
export const MODS = {
  rain:{ walk:.48, stand:.3, sit:.04, run:.3, dog:.55, bike:.35, scooter:.4, rider:1.25, car:1.18, taxi:1.4 }, alarm:{ walk:.06, stand:.02, sit:0, run:0, dog:.1, bike:.1, scooter:.1, rider:.2, car:.25, taxi:1 },
  match:{ walk:.6, stand:1.5, sit:1.3, car:.6, rider:1.6 }, after:{ walk:1.5, stand:1.6, car:1.5 }, holiday:{ walk:.85, stand:.9, sit:1, run:1, dog:1, car:.6, bus:0 }, rally:{ walk:1.7, stand:1.6, car:1.3 },
  winter:{ walk:[1, .92, .88], stand:[1, .88, .8], sit:[1, .62, .45], table:[1, .85, .75] }, summer:{ walk:[.88, 1.12, 1.2], stand:[.85, 1.15, 1.25], sit:[.8, 1.2, 1.3], table:[.8, 1.1, 1.15] },
};
/** what only some days have, drawn from the number of the day in the diary (game.rally.cal): no two Mondays are the same. noise = by how much a place is fuller or emptier than usual; hot = one or two places are full for no reason one could name;
 *  match = an evening of football (chance by day of the week, from Sunday; from, to, hours of noise afterwards); rally = people on their way to it, r = metres round the place, before and after it by hours */
export const DAYS = { noise:.24, hot:{ n:[1, 2], k:1.5 }, match:{ p:[.25, .3, .3, .3, .12, 0, .4], at:[20.4, 22.3], after:1.1 }, rally:{ at:[-60, 66], r:760, before:2.2, late:1.6 } };
/** Sunday differs from the other workdays: [hour from, to, factor on walk]: everybody is late, with coffee; soldiers go back; the evening is quiet */
export const SUNDAY = { walk:[[7, 10, 1.15], [18, 24, .82]], sold:[[6, 11, 5]] }, THURSDAY = { sold:[[13, 20, 4]] };
/** by quality: r = how far people exist (m), all = most of them, k = share of the numbers above, pic = from here on they are pictures (m), whole = up to here they are whole persons with a life of their own (m), figs = most figures in between; cars = moving cars with a driver on rails, wheels = bicycles, scooters and riders */
export const LEVELS = {
  low:{ r:215, all:900, k:.8, pic:46, whole:22, figs:110, cars:34, wheels:16 }, medium:{ r:250, all:1600, k:1, pic:62, whole:26, figs:220, cars:56, wheels:28 }, high:{ r:290, all:2600, k:1.15, pic:85, whole:32, figs:420, cars:84, wheels:44 }, ultra:{ r:330, all:3600, k:1.3, pic:110, whole:38, figs:700, cars:110, wheels:60 },
};
