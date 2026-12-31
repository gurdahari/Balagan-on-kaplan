# Dizengoff Center

Two houses on both sides of Dizengoff Street, Dizengoff 50, opened 1977 (architects Yitzhak Yashar and Aliza Toledo), as they are in December 2026.
Plan and shops as data: `tools/landmarks/center_plan.py`, `center_shops.py`. Outside: `center.py` (with `center_top.py` for bridges, towers and roofs, `center_garden.py` for the roof garden), inside: `center_in.py`. In the game: `game/data/center.js` (all shops), `game/js/world/center.js` (boards, painted shops), `game/js/world/centerin.js` (life inside).

## How the house works
- **Building A** (south-west side): between Tchernichovsky, Dizengoff, King George and the service street at the back. Office tower with 15 floors of blue glass on its roof.
- **Building B** (north-east side): between Dizengoff and King George. The round tower of flats (26 floors, balconies like teeth) stands in the middle.
- **Both are spirals.** The gallery round the hall climbs one storey per turn, so one can walk from the cellar to floor 3 without a single step, and that is why people get lost.
  Building A: the curved gallery beside Dizengoff rises 0.4 m from north to south, the end by gate 5 0.3 m, the straight gallery at the back 3.75 m, the north end is level. Building B: outer gallery 0.75 m, south-east end 0.15 m, inner gallery 2.9 m, north end 0.65 m. So the climb of a turn lies in one gallery (slope 1 in 9 to 1 in 11): with an even climb the last turn hangs in the headroom of the turn below.
  The last turn (floor 3) is nearly level and ends early: in A four steps into the straight gallery (McDonald's), in B at the beginning of the inner gallery. Nothing of the inside reaches the roof deck (A 12.9, B 13.2).
- One storey = 4.45 m. Floors -1, 1, 2, 3, car park on both roofs, four car park cellars under the houses (not built). Floor 1 = Dizengoff Street at the north end; building B has a half level (0) at the foot of the big stair.
- **Bridges** over Dizengoff Street: north and south, each with two glazed galleries above each other (floors 2 and 3), the north one with the car road on its roof. The upper gallery of the south bridge is the "elephant bridge" with the slide and the smokers' balcony.
- **Under the street** two passages on floor -1, below the two bridges.
- Halls: A a fan between the galleries under a blue shade roof, B an arc round the tower, high white wall with three slanted windows, floor in dark red and black bands.

## Gates
| Gate | House | Where | |
|---|---|---|---|
| 1 | A | Tchernichovsky, under the car ramp | |
| 2 | B | Dizengoff, north end, by Kley Zemer | level, open till 23:00 after Shabbat |
| 3 | A | Dizengoff, middle | level |
| 4 | B | Dizengoff, south end, by Be | |
| 5 | A | Dizengoff, by the south bridge | level, Sun-Thu 06-24, Fri 06-01, Sat 09-01 |
| 6 | B | King George | |
| 7 | A | King George | level |
| 10 | B | roof car park, stair hut by the garden | leads down to floor 3 |
| 12, 14, 15 | B | roof car park, terrace of floor 3 (14 by HaMezion) | not built |
| 11 | A | roof car park | |

Shops Sun-Thu 10-22, Fri 9-15, Saturday night till 01. Shabbat shut, only the passage from gate 5 stays open.

## Inside, how it is made
- **Packs:** `center` (outside, roofs, garden), `center_a`, `center_b` (inside, each loaded when somebody is near). `center_plan.py` holds the plan: two loops (`LA`, `LB`) of galleries, corridors (`WA`, `WB`), `edges()` = every border by name, `ORDER` = which shops follow each other along a border (a number is a gap in metres). `center_in.py` builds floors, ceilings, parapets, stairs, moving stairs, lifts, gates, stands and closes every border that has no shop with a wall.
- **The ground is open** under the houses (`game/data/cellars.js`, used by `world/ground.js`), otherwise floor -1 would lie inside the street.
- **Shops:** far away every shop is one painted instance (`world/center.js`). Near the player every open shop becomes a real room of `world/rooms` (`CenterIn` gives each of them as an entry with `e.mall`), with keeper, goods and till. Closed shops and `lit window` shops stay painted and have a solid front. All shops marked `open` can be entered.
- **What a shop sells** (`game/data/ware.js`): one row per shop, `key | back wall | side walls | painted look | room | more sets`, after what the shop writes on its own page in the list of the Center (the pages of all 281 shops read on 31 Dec 2026). The sets are pictures of `tools/rooms/ware.py` (68 sets, 556 pictures, one row of the sheet per set) and `goods.py`; both sheets are put together into one texture of 2048 x 4096 (`rooms/mat.js`), which is full: a new set has to replace an old one. The painted fronts step through a set in the shader (`uSet` in `center.js`), the rooms take the same sets (`rooms/kinds_ware.js`: `ware(m)`); behind the till hangs the logo of the shop on its own ground (`logowall`). A page that names no goods: the plain kind.
- **Signs:** only the logo out of the list of the Center (`logos_center.webp`, cell `c<item>`, made by `tools/signs/sheet.py center`), on the ground of that picture; six shops with a photo of their front instead of a logo have a sign drawn after the photo (`tools/signs/center_signs.py`: Fix Mobile twice, Buy Digital, New Lab, Daisy, Memez); without any picture the plain name in black on white.
- **Not in the game:** three shops for adults of the list; where one of them stood is a dark shop without a name (`shut1`), always shut. The tobacco shop and the lottery stand have plain letters, no logo (`BANNED` in `tools/signs/sheet.py`). So the game has 281 shops. **Trade not known** (newest shops, the page has only the name, nothing found elsewhere, kind after the name): Kaktus, Havaya, Georges, U Seven, Keren Or, Zipi Paf, Ani Play, Holy Foot, DTB, Ping Pong.
- **Hours** (`CenterIn.busy/shut/night/duty`): people by the hour, 0 on Shabbat; grilles (`GRILLES`) close the galleries behind the gates when the house is shut, a second set closes gate 5 and the way to gate 7 at night only. Friday the house stays open until 17:24 because the food market runs until 17.
- **Guards** at gates 1, 3, 5, 7 of A and at the gates of B; at gates 3 and 5 a detector arch and a table: `E` = open the bag.
- **Food market** (`House.fair`, `CenterIn.market`): eight stands in the hall of building B, floor -1, Thursday 12-20 and Friday 10-17, with sellers and food one can buy. A mesh of its own, hidden and without colliders on other days.
- **Roof garden** (`center_garden.py`): eight beds, greenhouse with the learning farm in water, five beehives behind a fence, insect hotel, compost, young trees, two benches. Way up: door in the outer gallery of B on floor 3, or by car over the ramp and the north bridge.

- **Elephant bridge** (end of `center_garden.py`): elephant with a slide as its trunk on the upper gallery of the south bridge.
- **Cinema:** foyer of Lev (building A, floor 3) is the room kind `cinema` in `world/rooms/kinds_eat.js`: popcorn, what runs tonight, doors to the halls. The halls themselves are not built.
- **Needle triangles:** the borders of the plan carry points closer together than a finger; cut into triangles they gave 16,000 triangles without area on which a body got caught. `House.__init__` smooths every floor first (`clean`), `tidy()` throws away the rest, `sweep()` takes ways for people out of walls and from under moving stairs.

### Build and test
```
cd tools/landmarks
python center_data.py            # after a change of the plan: game/data/center.js, cellars.js
python center.py                 # outside, 4 s
python center_in.py A B          # inside with baked light, 13 s (-dark without light)
python center_plan.py -write     # shop table of this file
node far.mjs                     # after every new pack
python ../rooms/ware.py <fonts>  # goods of single shops -> assets/tex/ware.webp, ware.json
python ../signs/center_signs.py <fonts> <logos>; python ../signs/sheet.py center <logos> --pre c --px 12800    # signs and logos of the shops
node center_flood.mjs [A|B] -v   # 20 s without the game: does water find a hole, a fall, a place out of reach?
node ../test/center.mjs [A|B] -v -shops    # with the real player: all ways, bridges, passages, all gates, the hours, every shop (100 s)
```
A step of 0.8 m down from a planter in the hall is the only fall that may be reported.

## Sources, and what is ours
Official pages of the Center (shops with floor and neighbour, gates, hours, parking, events, history), city data (footprints 31607, 36119, 36122, 30957 with heights), aerial photograph 2026, six photographs on Wikimedia Commons (only looked at), press on the history.
**Not told by any source, so ours:** the exact place of a shop along its corridor when the Center writes only the floor, the width of the shops, the run of the corridors round the office tower, the car park cellars, where in the house the food market stands (the Center names only its days, hours and cuisines), which wall of floor 3 holds the way to the roof, how the garden is laid out in detail.

## Shops
`open` = one can walk in, `counter` = sold over the counter at the front, `window` = lit window, `stall` = stand in the open.

<!-- shops -->

**Building A, floor -1**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| Carrefour market | קרפור מרקט | market | by the office tower, west side |  | open |
| Mega Sport | מגה ספורט | sport | by the office tower, west side |  | open |
| Holmes Place | הולמס פלייס | gym | by the office tower, west side |  | open |
| Hummus Eliyahu | חומוס אליהו | hummus | by the office tower, side of Dizengoff |  | open |
| Yummy Yummy | יאמי יאמי | gelato | by the office tower, side of Dizengoff | by Hummus Eliyahu | open |
| Oshi Oshi | אושי אושי | asian | by the office tower, side of Dizengoff |  | open |
| MINISO | מיניסו | home | by the office tower, side of Dizengoff |  | open |
| Tamnoon | תמנון | clothes | square by the big stair | by Rebar | open |
| rebar | ריבר | juice | curved gallery, side of Dizengoff | by Tamnoon | open |
| Buy Digital | ביי דיגיטל | electro | curved gallery, side of Dizengoff |  | open |
| SAMSUNG | סמסונג | electro | curved gallery, side of Dizengoff |  | open |
| Bug | באג | electro | curved gallery, side of Dizengoff |  | open |
| Shakoof | אופטיקה רואים שקוף | optic | curved gallery, side of Dizengoff |  | open |
| MAC | מאק | cosmetics | curved gallery, side of Dizengoff |  | open |
| Leia London | ליה לונדון | clothes | curved gallery, side of Dizengoff |  | open |
| Delta | דלתא | clothes | straight gallery, back side |  | open |
| RENUAR | רנואר | clothes | straight gallery, back side |  | open |
| URBANICA | אורבניקה | clothes | straight gallery, back side |  | open |
| VARDINON | ורדינון | home | straight gallery, back side |  | open |
| Daniel | דניאל, ארנקים, תיקים, מזוודות | bags | straight gallery, back side |  | open |
| Kravitz | קרביץ | print | straight gallery, back side |  | open |
| ING | אי אן ג׳י | sport | corridor of gate 7 |  | open |
| Outsiders | אאוטסיידרס | sport | corridor of gate 7 |  | open |
| Magnolia | מגנוליה | jewels | corridor of gate 7 |  | open |
| Bloom | בלום | flowers | square by the big stair | by Carrefour | counter at the front |

**Building A, floor 1**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| TWENTYFOURSEVEN | טוונטי פור סבן | clothes | door to Dizengoff Street | Dizengoff, by the south bridge | open |
| Good Pharm | גוד פארם | pharm | door to Dizengoff Street | Dizengoff, between gates 5 and 3 | open |
| Roladin | רולדין | bakery | door to Dizengoff Street | Dizengoff | open |
| APRIL | אפריל | cosmetics | door to Dizengoff Street | Dizengoff | open |
| GOLBARY | גולברי | clothes | door to Dizengoff Street | Dizengoff, gate 3 | open |
| Dynamica | דינמיקה סלולר | electro | door to Dizengoff Street | Dizengoff, gate 3 | open |
| Photo Center | פוטו סנטר | print | door to Dizengoff Street | Dizengoff | open |
| Sacara | סקארה | cosmetics | door to Dizengoff Street | Dizengoff | open |
| Urban Nursery | משתלה אורבנית | flowers | door to King George Street | gate 7, King George | open |
| New Deli | ניו דלי | street | door to King George Street | gate 7, King George | open |
| Chihuahua | צ׳יוואווה | pets | door to Tchernichovsky Street | gate 1, outside | open |
| Tailor David | חייט דויד | tailor | by the office tower, side of Dizengoff |  | open |
| Studio Hafif | סטודיו חפיף | hair | by the office tower, side of Dizengoff | by Zara | open |
| ZARA | זארה | clothes | by the office tower, side of Dizengoff | by the north bridge | open |
| Brownies | בראוניז | clinic | by the office tower, side of Dizengoff | by Zara | open |
| ERROCA | אירוקה | optic | corridor of gate 7 | gate 5 | open |
| Grass | גראס | jewels | corridor of gate 7 | gate 5 | open |
| Triumph | טריומף | clothes | corridor of gate 7 | gate 7 | open |
| Castro Women & Kids | קסטרו נשים וילדים | clothes | corridor of gate 7 | King George corner, gate 7 | open |
| TRAFFIC | טראפיק | clothes | by the office tower, west side |  | open |
| Femina | פמינה | clothes | by the office tower, west side |  | open |
| NIKE | נייקי | sport | by the office tower, west side | also floor 2 | open |
| FIX | פיקס | clothes | by the office tower, west side |  | open |
| Intima | אינטימה | clothes | by the office tower, west side |  | open |
| S.Wear | אס וור | clothes | by the office tower, west side |  | open |
| Afrodita | אפרודיטה | clothes | by the office tower, west side |  | open |
| Candy World | עולם הממתקים | sweet | by the office tower, west side |  | open |
| Optica Halperin | אופטיקה הלפרין | optic | straight gallery, back side |  | open |
| CAROLINA LEMKE BERLIN | קרולינה למקה ברלין | optic | straight gallery, back side |  | open |
| Optica Halperin | אופטיקה הלפרין לצעירים | optic | straight gallery, back side |  | open |
| FOX | פוקס | clothes | straight gallery, back side |  | open |
| adidas | אדידס | sport | straight gallery, back side |  | open |
| AMERICAN EAGLE | אמריקן איגל | clothes | straight gallery, back side |  | open |
| TOP TEN | טופ טן | bags | straight gallery, back side |  | open |
| celio* | סליו | clothes | straight gallery, back side |  | open |
| Beverly Hills Polo Club | בוורלי הילס פולו קלאב | clothes | straight gallery, back side |  | open |
| BILLABONG | בילבונג | clothes | straight gallery, back side |  | open |
| BoarderLine | בורדר ליין | sport | straight gallery, back side |  | open |
| aroma espresso bar | ארומה | cafe | square by the big stair |  | open |
| Soft Cookies | סופט קוקיז | sweet | curved gallery, side of Dizengoff | gate 3 | counter at the front |
| HOODIES | הודיס | clothes | curved gallery, side of Dizengoff | gate 3 | open |
| Flying Tiger Copenhagen | פליינג טייגר | home | curved gallery, side of Dizengoff | gate 3 | open |
| VANS | ואנס | shoes | curved gallery, side of Dizengoff |  | open |
| Foot Locker | פוט לוקר | shoes | curved gallery, side of Dizengoff |  | open |
| aerie | ארי | clothes | curved gallery, side of Dizengoff |  | open |
| Laline | ללין | cosmetics | curved gallery, side of Dizengoff |  | counter at the front |
| Kiehl's | קילס | cosmetics | curved gallery, side of Dizengoff |  | counter at the front |
| Xiaomi | חנות שיאומי הרשמית | electro | corridor of gate 7 | gate 7 | open |
| Chase | צ׳ייס | toys | corridor of gate 7 | gate 7 | open |
| Dickies | דיקיס | clothes | corridor of gate 7 |  | open |
| Quiksilver | קוויק סילבר | clothes | corridor of gate 7 |  | open |
| NEW ERA | ניו ארה | clothes | corridor of gate 7 |  | open |
| Cook and Bake | קוק אנד בייק | home | corridor of gate 7 |  | open |
| Bath & Body Works | בת׳ אנד באדי וורקס | cosmetics | corridor of gate 7 |  | open |
| carter's | קרטרס | clothes | square by the big stair |  | open |
| Ruthie Shop Seamstress | מתפרת רותי שופ | tailor | corridor of gate 1 |  | counter at the front |
| Tailor Express | חייט אקספרס | tailor | corridor of gate 1 | gate 1 | open |
| Adi's Pizza | עדיז פיצה | pizza | corridor of gate 1 | gate 1 | open |
| B Fresh | בי פרש | juice | corridor of gate 1 |  | open |
| Sunglass Hut | סאנגלאס האט | optic | round the foot of the office tower |  | open |
| IL MAKIAGE | איל מקיאג׳ | cosmetics | round the foot of the office tower |  | open |
| OPATRA | אופטרה | cosmetics | round the foot of the office tower |  | open |
| Joya Jewellery | ג׳ויה תכשיטים | jewels | round the foot of the office tower |  | open |
| Yifrat | יפרט תכשיטים | jewels | round the foot of the office tower |  | open |
| S.G.I Diamonds | יהלומי ש.ג.י | jewels | round the foot of the office tower |  | open |
| Assaf & Tomer | אסף ותומר | jewels | round the foot of the office tower |  | open |
| Ruby Bay | רובי ביי | clothes | round the foot of the office tower |  | open |
| Alice Boutique Piercing | אליס בוטיק פירסינג | jewels | round the foot of the office tower |  | open |
| Eyeconic | אייקוניק | gallery | round the foot of the office tower |  | open |
| Gentleman | ג׳נטלמן | bags | round the foot of the office tower |  | open |
| Tik HaTikim | תיק התיקים | bags | round the foot of the office tower |  | open |
| X-RAY | אקס ריי | optic | round the foot of the office tower |  | open |
| Werubel | ורובל אופטיק בוטיק | optic | round the foot of the office tower |  | open |
| Grass Fashion Shoes | נעלי גראס | shoes | round the foot of the office tower |  | open |
| Franco Shoes | פרנקו נעליים | shoes | round the foot of the office tower |  | open |
| ITAY BRANDS | איתי ברנדס | clothes | round the foot of the office tower |  | open |
| Mobi Cell | מובי סל | electro | stall in the open |  | stall |
| Pais | מפעל הפיס | kiosk | stall in the open |  | stall |
| Noxou | נוקסו | electro | stall in the open |  | stall |
| partner | פרטנר | electro | stall in the open |  | stall |
| Kaktus | קקטוס | flowers | stall in the open |  | stall |
| Shani Jacobi | שני יעקובי | jewels | stall in the open | opposite Zara | stall |
| All Mobile | אול מובייל | electro | stall in the open |  | stall |
| Havaya | חוויה | toys | stall in the open |  | stall |

**Building A, floor 2**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| PULL&BEAR | פול אנד בר | clothes | by the office tower, side of Dizengoff | by the north bridge | open |
| LA GALLERIA | לה גלריה | clothes | by the office tower, side of Dizengoff |  | open |
| Castro Men & Kids | קסטרו גברים וילדים | clothes | corridor of gate 7 | King George corner | open |
| Daisy Gifts Center | מרכז המתנות דיזי שופס | home | corridor of gate 7 |  | open |
| Mashbir | המשביר לצרכן | clothes | by the office tower, west side |  | open |
| FOX HOME | פוקס הום | home | by the office tower, west side |  | open |
| LEGO | לגו | toys | square by the big stair |  | open |
| YVES ROCHER | איב רושה | cosmetics | curved gallery, side of Dizengoff |  | open |
| DIM SUM SHOP | דים סאם שופ | asian | curved gallery, side of Dizengoff |  | open |
| WeShoes | ווישוז | shoes | curved gallery, side of Dizengoff |  | open |
| iDigital | איי דיגיטל | electro | curved gallery, side of Dizengoff |  | open |
| AHAVA | אהבה | cosmetics | curved gallery, side of Dizengoff |  | open |
| Alto Italia | אלטו איטליה | shoes | curved gallery, side of Dizengoff |  | open |
| TEMI | תמי | jewels | curved gallery, side of Dizengoff |  | open |
| Uniqa Swimwear | יוניקה בגדי ים | clothes | curved gallery, side of Dizengoff |  | open |
| 9to5 | תשע עד חמש | optic | corridor of gate 7 |  | open |
| Mizrahi-Tefahot Bank | בנק מזרחי־טפחות | bank | corridor of gate 7 |  | open |
| Discount Bank | בנק דיסקונט | bank | corridor of gate 7 |  | open |
| Camera | קאמרה | electro | straight gallery, back side |  | open |
| PURPLE BEARD | זקן סגול | clothes | straight gallery, back side |  | open |
| Pizza Agvania | פיצה עגבניה | pizza | straight gallery, back side | by Carolina Lemke | open |
| Carolina Lemke | קרולינה למקה אופטומטריסט | optic | straight gallery, back side | between Brurya and Pizza Agvania | open |
| Brurya | ברוריה | clothes | straight gallery, back side | by Carolina Lemke | open |
| Laryna boutique | לרינה בוטיק | clinic | straight gallery, back side | corridor by Brurya | open |
| TONY VESPA | טוני וספה | pizza | straight gallery, back side |  | open |
| Disc Center | דיסק סנטר | music | straight gallery, back side |  | open |
| Big Size | ביג סייז | clothes | straight gallery, back side |  | open |
| Ben Time | בן טיים | jewels | straight gallery, back side |  | open |
| Nimrod | נימרוד | shoes | round the foot of the office tower |  | open |
| Sweet Time | סוויט טיים | sweet | round the foot of the office tower |  | open |
| Michael's gifts | מיכאלס גיפטס | home | round the foot of the office tower |  | open |
| Mishkafashim | משקפשים | optic | round the foot of the office tower |  | open |
| New Lab | ניו לאב מעבדת מחשבים | electro | round the foot of the office tower |  | open |
| Tomer Posters | תומר פוסטרים | gallery | round the foot of the office tower |  | open |
| Fix Mobile | פיקס מובייל | electro | round the foot of the office tower |  | open |
| Fetish Tattoo | פטיש קעקועים | hair | round the foot of the office tower |  | open |
| Freak Show | פריק שואו | hair | round the foot of the office tower |  | open |
| Nails College | ניילס קולג׳ | cosmetics | round the foot of the office tower |  | open |
| Nuad Thai massage | עיסוי תאילנדי | clinic | round the foot of the office tower |  | open |
| Medical Vet | וטרינר בסנטר | clinic | round the foot of the office tower |  | open |
| Yogo | יוגו | gelato | stall in the open |  | stall |

**Building A, floor 3**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| Lev Cinema | קולנוע לב | cinema | corridor of gate 7 | above Castro | open |
| speedo | ספידו | sport | curved gallery, side of Dizengoff |  | open |
| Shilav | שילב | toys | curved gallery, side of Dizengoff |  | open |
| City Sustainability Centre | מרכז קיימות עירוני | library | curved gallery, side of Dizengoff | left of Shilav | open |
| CHANGE | צ׳יינג׳ | bank | curved gallery, side of Dizengoff |  | open |
| Parcel Home | פרסל הום | kiosk | curved gallery, side of Dizengoff | by SOHO | open |
| SOHO | סוהו | home | curved gallery, side of Dizengoff |  | open |
| McDonald's | מקדונלד׳ס | burger | straight gallery, back side |  | open |
| Lametayel | למטייל, מרכז לטיולים | sport | by the office tower, west side |  | open |
| YakYak Sport Collection | יאקיאק | sport | by the office tower, west side |  | open |
| Decada Center | דקדה סנטר | electro | by the office tower, west side |  | open |
| Booknet | צומת ספרים | books | by the office tower, west side |  | open |
| Gali | גלי | shoes | by the office tower, west side |  | open |
| Nintendo | נינטנדו | toys | by the office tower, side of Dizengoff |  | open |
| Kitan | כיתן | home | by the office tower, side of Dizengoff |  | open |
| Dr Gav | דוקטור גב | home | by the office tower, side of Dizengoff |  | open |
| crocs | קרוקס | shoes | square by the big stair |  | open |
| Opticana | אופטיקנה | optic | corridor of gate 7 |  | open |
| OUTLINE | אאוטליין | clothes | round the foot of the office tower |  | open |
| Georges | גורג׳ס | clothes | round the foot of the office tower |  | open |
| American Laser | אמריקן לייזר | clinic | round the foot of the office tower |  | lit window |
| ICC | המרכז הישראלי לקוסמטיקה מקצועית | clinic | round the foot of the office tower |  | lit window |
| Trek Market | טרק מרקט | sport | square by the big stair |  | open |
| Fix Mobile | פיקס מובייל | electro | stall in the open |  | stall |

**Building B, floor -1**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| Home Center | הום סנטר | home | towards the south bridge |  | open |
| SUPER-PHARM | סופר פארם | pharm | towards the south bridge | opposite Golf Kids | open |
| GOLF kids | גולף קידס | clothes | towards the south bridge | opposite Super-Pharm | open |
| Oshri | אושרי פירות וירקות | greens | towards the south bridge |  | open |
| GOLF | גולף | clothes | outer gallery round the hall |  | open |
| GOLF & CO | גולף אנד קו | home | outer gallery round the hall |  | open |
| Naaman | נעמן | home | outer gallery round the hall |  | open |
| Frid | פריד | home | outer gallery round the hall |  | open |
| SanCenter | סנסנטר | electro | outer gallery round the hall |  | open |
| Puzzleland | פאזלנד | toys | outer gallery round the hall |  | open |
| MINI GOOD | מיני גוד | home | outer gallery round the hall |  | open |
| Romeo Coffee | קפה רומיאו | cafe | towards the north bridge |  | open |
| Keren Or | קרן אור | clothes | towards the north bridge |  | open |
| U Seven | יו סבן | home | towards the north bridge |  | open |
| Zamsh | זמש | shoes | towards the north bridge |  | open |
| Avivit | אביבית | jewels | inner gallery, foot of the flats tower |  | open |
| BOSE | בוס סנטר | electro | inner gallery, foot of the flats tower |  | open |
| BeautyCare | ביוטיקר | cosmetics | inner gallery, foot of the flats tower |  | open |
| Pangea | פנגאה | clothes | towards the south bridge |  | open |
| Goldi & Adi | גולדי ועדי | rest | towards the south bridge |  | open |
| Boston Deli | בוסטון דלי | deli | towards the south bridge |  | open |
| HaLochesh LaSirim | הלוחש לסירים | rest | towards the south bridge |  | open |
| Naturapil | נאטורפיל | clinic | towards the south bridge |  | open |
| Kirsh Cafe | קפה קירש | cafe | stall in the open | the round floor | stall |

**Building B, floor 1**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| Kley Zemer | כלי זמר | music | door to Dizengoff Street | north corner, gate 2 | open |
| Bank Hapoalim | בנק הפועלים | bank | door to Dizengoff Street | Dizengoff, gate 2 | open |
| IsraelBody | ישראל בודי | health | door to Dizengoff Street | Dizengoff | open |
| CAMPY | קמפי | clothes | door to Dizengoff Street | Dizengoff | open |
| Ricochet | ריקושט | sport | door to Dizengoff Street | Dizengoff, between gates 2 and 4 | open |
| Mesudarot | מסודרות | clinic | door to Dizengoff Street | Dizengoff | open |
| Steimatzky | סטימצקי | books | door to Dizengoff Street | Dizengoff | open |
| Bank Leumi | בנק לאומי | bank | door to Dizengoff Street | Dizengoff | open |
| Go Mobile | גומובייל | electro | door to Dizengoff Street | gate 4 | open |
| Be | בי | pharm | door to Dizengoff Street | gate 4 | open |
| Happy Hour | הפי האואר | clinic | door to King George Street | King George | open |
| Luzz Nuts | פיצוחי לוז | nuts | door to King George Street | King George | open |
| Ping Pong | פינג פונג | toys | door to King George Street | street | open |
| Tabac Center | טבק סנטר | kiosk | door to King George Street | gate 6, outside | open |
| Triangle | טריאנגל | clothes | door to King George Street | King George, gate 6 | open |
| Aminach | עמינח | home | door to King George Street | King George | open |
| KSP | קיי אס פי מחשבים | electro | corridor of gate 6 |  | open |
| Lyra | ליירה, דברים קסומים | toys | outer gallery round the hall |  | open |
| Kuma Toys | קומה טויס | toys | outer gallery round the hall |  | open |
| Robotika | רובוטיקה | toys | outer gallery round the hall | entrance floor | open |
| FREAK TLV | פריק תל אביב | toys | outer gallery round the hall |  | open |
| Ani Play | אני פליי | toys | outer gallery round the hall |  | open |
| Ivory | אייבורי מחשבים | electro | outer gallery round the hall |  | open |
| PetBuy | פט ביי | pets | outer gallery round the hall |  | open |
| Yaar HaFeyot | יער הפיות | toys | outer gallery round the hall |  | open |
| Teva Naot | טבע נאות | shoes | corridor of gate 4 |  | open |
| The Only Wang | דה אונלי וואנג | home | corridor of gate 2 | gate 2 | open |
| Chao Mobile | צ׳או מובייל | electro | corridor of gate 2 | gate 2 | counter at the front |
| Shiraz | שיראז | jewels | corridor of gate 2 | by Kley Zemer | open |
| L'OCCITANE | ל׳אוקסיטן | cosmetics | inner gallery, foot of the flats tower |  | open |
| Sothys | מכון יופי סוטיס | clinic | inner gallery, foot of the flats tower |  | lit window |
| Miss Sunshine | מיס סנשיין | clothes | inner gallery, foot of the flats tower |  | open |
| TLV Piercing | TLV פירסינג | hair | inner gallery, foot of the flats tower |  | open |
| Zipi Paf | ציפי פאף | hair | inner gallery, foot of the flats tower |  | open |
| Ayelet Beauty | איילת ביוטי | hair | inner gallery, foot of the flats tower |  | open |
| Triangle Outlet | טרייאנגל אאוטלט | clothes | corridor of gate 6 |  | open |
| D.M.O | די. אם. או | electro | corridor of gate 4 |  | open |
| Lumière | לומייר | clinic | corridor of gate 4 | gate 4 | open |

**Building B, floor 2**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| Pet Center | פט סנטר | pets | towards the north bridge |  | open |
| Fashion 21 | פאשן 21 | clothes | towards the north bridge |  | open |
| HSN | HSN מרפאת שיניים | clinic | towards the north bridge |  | lit window |
| Comicaza | קומיקאזה | books | outer gallery round the hall |  | open |
| Coolioo | קוליו | toys | outer gallery round the hall |  | open |
| ANIME SHOP | אנימה שופ | toys | outer gallery round the hall |  | open |
| GEEK SHELTER | גיק שלטר | toys | outer gallery round the hall |  | open |
| Arcadia | ארקדיה | toys | outer gallery round the hall |  | open |
| Retro Game Center | רטרו גיים סנטר | toys | outer gallery round the hall |  | open |
| SIDE QUEST | סייד קווסט | toys | outer gallery round the hall |  | open |
| THE MYST | מיסט | toys | outer gallery round the hall |  | open |
| Greg Cafe | קפה גרג | cafe | east corridor | by Roshem | open |
| Art Center | ארט סנטר | print | east corridor | opposite Top Deck | open |
| TOP DECK | טופ דק | toys | east corridor | opposite Art Center | open |
| Nataly antique jewelry | נטלי תכשיטים עתיקים | jewels | towards the south bridge |  | open |
| Booknet | צומת ספרים הספרייה | books | towards the south bridge |  | open |
| Stereo Scope | סטריאו וקולנוע ביתי | electro | towards the south bridge |  | open |
| Romano stamps | רומנו, בית מכירות בולים | gallery | towards the south bridge |  | open |
| Dani Delicatessen | דני מעדניה | deli | towards the south bridge |  | open |
| M.D.C | M.D.C דנטל קליניק, מרפאת שיניים | clinic | towards the south bridge |  | lit window |
| Ron Phone | רון פון | electro | towards the north bridge |  | open |
| Mooz | מוז | clothes | towards the north bridge |  | open |
| Circus | קרקס | clothes | towards the north bridge |  | open |
| Caligo piercing | קליגו פירסינג | hair | inner gallery, foot of the flats tower |  | open |
| Psycho Tattoo | פסיכו קעקועים | hair | inner gallery, foot of the flats tower |  | open |
| Planet Tattoo | פלאנט טאטו | hair | inner gallery, foot of the flats tower |  | open |
| Tribal Tattoo | טרייבל טאטו | hair | inner gallery, foot of the flats tower |  | open |
| ATS Tattoo Supply | אמסטרדם אספקת ציוד לקעקועים | print | inner gallery, foot of the flats tower |  | open |
| PIZZA CARDS | פיצה קארד | toys | inner gallery, foot of the flats tower |  | open |
| Dry Clean Express | דריי קלין אקספרס | laundry | towards the south bridge |  | open |
| Tipat Shemen | טיפת שמן | home | towards the south bridge |  | open |
| Sea Sun | המרכז לשיזוף, סי סאן | clinic | towards the south bridge |  | open |
| Dental Clinic | דנטל קליניק, מרפאת שיניים | clinic | towards the south bridge |  | lit window |
| Perfect Aesthetics | פרפקט אסתטיקס | clinic | towards the south bridge |  | lit window |
| DTB | DTB | clothes | towards the south bridge |  | open |
| Holy Foot | הולי פוט | shoes | towards the south bridge |  | open |

**Building B, floor 3**

| Shop | Name | Kind | Where | Hint of the Center | In the game |
|---|---|---|---|---|---|
| HaMezion | המציאון | clothes | east corridor | gate 14 | open |
| Clalit Aesthetics | כללית אסתטיקה | clinic | towards the north bridge |  | open |
| Optic Junior | ורובל אופטיק ג׳וניור | optic | towards the north bridge |  | open |
| Roshem | מספרת ראשם | hair | east corridor | by Greg | open |
| Everything in dollar | הכל בדולר | home | east corridor |  | open |
| Escape Room | חדר בריחה | toys | towards the south bridge |  | lit window |
| Memez | מימז | toys | towards the north bridge |  | open |
| chi | צ׳י, מרכז בריאות סיני | clinic | towards the south bridge |  | open |
| Wclinic | Wclinic | clinic | towards the south bridge |  | lit window |
