# Handover: today (which businesses really stand where)

State of 2026-12-31, about 08:00 UTC. Done: the 1,392 businesses of the centre against today's lists, their logos, the institutions,
the tenants of the office towers, real brands, **the Azrieli mall and Sarona Market with their real shops, boards on the houses
of Sarona and at Habima, no invented shop names in the streets any more**. "What is hot this month" has not been started.

## Files

- `tools/map/places_fix.json`: **the table to edit by hand.** One row per line; the columns are described in `tables`, the
  pages in `sources` (key -> address, date of the page, what it is). Tables: `closed moved rename new open upper unknown`.
- `tools/map/places.py`: puts the Overture businesses on their houses, then applies the table. A row that fits nothing is
  printed with `!`, so read its output. Two such notes are normal (the municipality has no HaHashmonaim 94 and Carlebach 6).
- `tools/map/places_list.tsv`: the result as a table to read (state, floor, by whom, when). Generated, do not edit.
- `tools/map/malls.tsv`: shops of Azrieli mall, Azrieli Sarona, Sarona Market and TLV Mall with floor, for the rooms.
  All four come from the malls' own pages. Kind `food` = exact kind not known.
- `tools/map/fresh.py [days] [--street NAME] [--n 40] [--all]`: what was never checked or not for 60 days, nearest to
  Habima first. Start the next round with it.

## The register against today's lists, and the real logos (31 Dec, order `docs/orders/real.md`)

**Where a business is written down.** `tools/map/places_list.tsv` (generated) is the register of the streets: street, number, kind, name in
Hebrew and English, state, day and source of the last check, metres, `slug` (page at Wolt; `+` in front = the row exists only because of
that list). The strip along the sea has its own in `tools/map/regions/beach/places_list.tsv`: 31 of its names are open, 3 listed, **1,547 come from
the open map data and nobody has checked them** (state empty). `tools/map/malls.tsv` is the same for the malls, `tools/signs/logos.tsv` (generated) has one row per business name with the
address of the picture its logo comes from.

| File | What it does |
|---|---|
| `tools/map/wolt.py` + `inputs/wolt_fix.txt` | the 604 public records of Wolt -> `inputs/wolt.tsv`: which row of the register each one is, which are kitchens and stores without a shop (`use=no`), which stand in a mall |
| `tools/map/inputs/seen.tsv` | what the other businesses show of themselves: own site, directory, city guide, with the day. Whoever is in none of them gets the state `unseen` |
| `tools/map/places.py` | lays both over the map data; a business of the Wolt list gets that address and those metres. Run it for the centre, then with `REGION=1` for the strip: at the seam (x = -1184, west side of Dizengoff) the house of the address decides, and what the list of the centre has is left out of the other |
| `tools/map/malls.py <stores.html> <day>` | the 120 shops of the TLV Mall with floor and logo, from the mall's own page |
| `tools/signs/logos.py rows / get / next / look / table` | names -> places where a logo may be -> pictures -> contact sheets -> `logos.tsv` |
| `tools/signs/logos_fix.txt` | what was decided by eye: `photo:` (not a logo) `field:` (fills the board) `drop:` (belongs to somebody else) `ban:` (its own logo, but the game does not show it) `same: a = b` `bad:` (address sold to somebody else) and `key \| picture=... \| crop=...` |

The pictures lie outside the repo (`$S/agents/logos/street/<key>.<ext>`); `tools/signs/street.py` makes the sheets of the game from them.
**Every picture was looked at on a contact sheet, all of them once more on 31 December, 07:40 UTC.** New ones: `rows`, `get`, `look` with the new keys, write what is wrong into `logos_fix.txt`, `table`.

**States now:** `open` = a dated page, the list of the mall or chain, Wolt or a booking page of this week · `listed` = directory or guide without a date ·
`unseen` = looked for at Wolt, on its own site, at rest.co.il, secrettelaviv.com and eatintlv.com, found nowhere: the name comes from the open map data alone and may be years
old, so it must not get a look of its own · `upper` = on a higher floor, no sign on the street.

| Street | | businesses | open | listed | unseen | with their real logo | name in plain letters |
|---|---|---|---|---|---|---|---|
| Dizengoff | דיזנגוף | 220 | 52 | 62 | 105 | 109 | 111 |
| Ibn Gabirol | אבן גבירול | 145 | 70 | 39 | 36 | 78 | 67 |
| King George | המלך ג'ורג' | 86 | 35 | 20 | 31 | 37 | 49 |
| Menachem Begin | בגין מנחם | 81 | 58 | 11 | 12 | 55 | 26 |
| HaHashmonaim | החשמונאים | 74 | 48 | 8 | 17 | 44 | 30 |
| Sheinkin | שינקין מנחם | 60 | 26 | 10 | 24 | 29 | 31 |
| Carlebach | קרליבך | 52 | 33 | 9 | 10 | 38 | 14 |
| HaArbaa | הארבעה | 38 | 13 | 9 | 15 | 15 | 23 |
| Weizmann | ויצמן | 35 | 21 | 7 | 7 | 27 | 8 |
| Yigal Alon | אלון יגאל | 33 | 18 | 4 | 10 | 15 | 18 |
| Frishman | פרישמן | 29 | 9 | 3 | 17 | 8 | 21 |
| Malkhei Israel, Rabin Square | מלכי ישראל | 22 | 10 | 5 | 7 | 9 | 13 |
| Dizengoff Square | צינה דיזנגוף | 21 | 5 | 8 | 8 | 12 | 9 |
| Shaul HaMelech | שאול המלך | 21 | 11 | 4 | 6 | 13 | 8 |
| Sarona: Kalman Magen | מגן קלמן אלוף | 18 | 18 | 0 | 0 | 15 | 3 |
| Yehudit | יהודית | 16 | 7 | 5 | 4 | 9 | 7 |
| Sarona: David Elazar | אלעזר דוד | 13 | 4 | 5 | 4 | 7 | 6 |
| Masaryk | מסריק | 13 | 2 | 3 | 8 | 5 | 8 |
| Lova Eliav | אליאב אריה לובה | 12 | 4 | 2 | 6 | 7 | 5 |
| Ben Zion | בן ציון | 12 | 5 | 1 | 6 | 6 | 6 |
| Givon | גבעון | 12 | 4 | 3 | 5 | 4 | 8 |
| HaShalom | השלום | 12 | 2 | 1 | 9 | 5 | 7 |
| Dahlia Ravikovitch | רביקוביץ' דליה | 12 | 8 | 1 | 3 | 9 | 3 |
| Reines | ריינס | 12 | 4 | 5 | 3 | 3 | 9 |
| Shlomo HaMelech | שלמה המלך | 12 | 4 | 2 | 6 | 3 | 9 |
| Ben Shemen | בן שמן | 11 | 2 | 2 | 7 | 2 | 9 |
| 94 other streets | | 320 | 127 | 68 | 123 | 162 | 158 |
| **all** | | 1392 | 600 | 297 | 489 | 726 | 666 |

| House | shops | with logo |
|---|---|---|
| Azrieli mall | 156 | 153 |
| Azrieli Sarona | 18 | 18 |
| Sarona Market | 53 | 37 |
| TLV Mall | 120 | 119 |

Chains with a mark in `tools/map/brands.tsv` count as with logo. Dizengoff Center has its own list (post `center`).

**Names without their logo on purpose** (`ban:`; plain letters, no sheet may hold them): tobacco, vape and cannabis goods Tabac Center (King George 61, gate 6 of the
Center), Tabak Abudi (Ibn Gabirol 68), Four Twenty & Co (Dizengoff 106), Puffiz (Reines 1), Puff Roll, Esh Tabak, Tabak-Bar, HaTabakiya, Smoking; lottery: Mifal HaPais
(`pais`, stalls in the Azrieli mall and in the Center). No party is among the logos. Esther (Zamenhof 1) has plain letters because the
address of its old site belongs to a gambling page today and no other source shows its logo.

**Adult shops: read what a shop says of itself.** Two stood in the game as toy shops until 31 December, with harmless names and the harmless kind "toys" in the map
data: Fun Toys (Center, building B, floor 2; the Center's own page: "חנות למגוון אביזרי מין") and Sisters (Yehudit 7, never confirmed at that address). Both are out, Sisters
through `drop` in `places_fix.json`. Also left out, **not proven**, because of their names: Temptation (Allenby 35) and בורדל (Nahalat Binyamin 52). Searched for adult,
smoking and gambling goods: what the Center writes about its 282 shops, the list of the Azrieli mall, the text of 646 shop sites; read by eye: the names of Sarona Market and
the TLV Mall. Of the 1,547 unchecked names of the strip only name and category were looked at, so one more may hide there. 19 smoking shops and hookah bars stay in the
streets with plain letters.

**Traps.** Many addresses of shops that closed were bought by gambling and spam sites (`bad:` line): open the picture before you believe the name
(Esther carried the sign of a slot site in the sheets until 31 December). On sites with several brands the first pictures are the sister brands or the goods.
`unseen` is not `closed`: some have only moved, and their own page says where to. The same for names that are common words
(Bello, Light, Diesel): the site belongs to somebody else more often than not. A logo on a booking page is square and clean, a picture at Wolt may be a dish.

## Places from articles: where they stand, may they be shown

| Place | Address | metres | shown | Source |
|---|---|---|---|---|
| Bakery | Dizengoff Square 6 | -1090, 546 | yes | Wolt; pudlo 427254, June 2026 |
| Le Moulin | Bograshov 72 | -1254, 266 (strip) | yes, since the strip is in the map | pudlo 426899, 7 June 2026 |
| Adina | Sheinkin 43 | -998, -444 | yes | pudlo 445613, December 2026 |
| Casa Caterina | Sheinkin 52 | -975, -464 | yes | Wolt; pudlo 445604, December 2026 |
| Dizengoff 99, hotel with Haim Cohen's kitchen | Dizengoff 99 | -1172, 726 | yes, as Inochi: that is its page at Wolt (`asian-by-haim-cohen`) | Wolt; pudlo 444963 and 444979, 6 December 2026 |
| Cinema Hotel | Zamenhof 1 | -1074, 574 | yes, beside Esther | atlas.co.il, read on 31 December; pudlo 287159 |
| Golda | Dizengoff 107 | -1180, 808 | yes | Wolt |
| The Backstage | Beilinson 6 | -1232, 558 (strip) | yes | atlas.co.il, hours of its cafe, read on 31 December |
| Dabush, Carlebach | Carlebach 1 | -272, -720 | **no**, 70 m beyond the southern border | dabush.co.il, degrees of the branch |
| Masala, The Local | Ibn Gabirol 22 | -402, 109 | **no**, gone | masala.co.il has Ramat Gan only; no dated page for The Local |

pudlo = `www.gillespudlowski.com/<number>`. In `game/data/places/dizengoff.js` the `at` of `hotelcinema`, `backstage` and `moulin` missed the house by 92 to 249 m (corrected).
The front `dabush` in `east.js` has no business any more.

## Real shops in the houses made by hand (31 Dec)

- `tools/landmarks/real_shops.py`: `AZRIELI` (unit of the mall -> brand or name), `MARKET` (stall of Sarona Market), `ROOMS` (the six
  rooms of the Sarona houses and the kiosk), `TENANTS` (boards on the houses of Sarona that stay shut: door number and name).
  After a change: `python azrieli.py` (36 s) | `sarona_market.py` (12 s) | `sarona.py` (6 s) in `tools/landmarks`, then **always**
  `node tools/landmarks/far.mjs`: the game reads names, doors and signs of all places from `far.pack.json`.
- `game/data/wallsigns.js`: boards without a model: `WALLS` on houses of the city, `LM` on hand-made ones (Babka at Habima,
  CROÛTE at Tarsat 4). World: `inside.js` (constructor of `Inside`).
- Sarona, not certain: who sits in Kaplan 22, 24, 30 and Mendler 3 (only what the room is stands there: restaurant, visitor centre,
  Heritage Sites Council, design studio); the visitor centre is really at Mendler 14, a house without a room.

## Offices on the boards in the lobbies (31 Dec)

- `tools/map/inputs/tenants.txt` -> `python tenants.py` (needs `MAPDATA`) -> `game/data/tenants.js`: `TOWERS` (rows `T`) and `OFFICES` (rows
  `H`: 29 ordinary houses with a lobby, 45 firms from the open map data, chosen by eye: companies only, no law firms, no names of
  persons, no embassies, no authorities). Field `m` = mark on the board (`MARK` in `tenants.py`); 20 marks, 64 px high, in `brands.webp`
  (`OFFICE` in `brands.py`, sources in `tools/map/logos/src.json`).
- World: `rooms/firms.js` (which floor), `directory()` in `rooms/kit_desk.js` (board: floor, name, white plate with the mark), name of the
  tower on the front desk (`kinds_desk.js`). The name also stands in the list of the lift and on the wall of the floor; people and
  events there are invented. Law firms keep invented names everywhere.
- A mark on a white plate needs `col:'#9c9c9c'` in `m.logo`: the light of the rooms bleaches it otherwise.
- To look at a board: `$S/agents/today/py/lob.js` (`LOB(<id_binyan>)` puts the player into the lobby and prints where the board hangs).
- Towers without a lobby in the game: Azrieli (three towers), Azrieli Sarona, Spiral, Millennium, Platinum House, America House.
  No list of tenants found for: Azrieli Square and Round Tower, Platinum House, Museum Tower (only a law firm). Da Vinci: flats.

## Boards on the podiums south of Sarona

`LM.kaplan_towers` in `wallsigns.js`: 14 boards on Aluf Kalman Magen 3, 5, 7 and Lova Eliav 5 (Benedict, Fishop, Fiori, Super-Pharm ...).
The tenants are real, which bay belongs to whom is a guess. Without a board: Samarkand and Crossfit (Government Tower), Nike, AllSaints,
Shoofra and Arcaffe on the street side of Azrieli Sarona. The painted panel of a bay lies .27 m behind the outer wall, its middle 2.5 m
above the pavement: a board must hang .22 m behind the outer wall (measure that with `game.phys.cast`), otherwise the front hides it.

## Fronts of which nobody knows who is there

`MADE` in `game/data/shops.js` holds plain trades only (barber, grocery, laundry, keys cut ...), no invented names, no bars and
restaurants; `VACANT` (12 %) stands for rent, `SHUTTERED` (12 %) has the shutter down. Open for the post `look`: hairdressers, laundries, vets and gyms have no room of their own behind the glass
(`INSIDE` in `buildings.js` gives them the phone shop or the supermarket). Table `take` in `places_fix.json`: hairdressers,
beauty, tattoo, yoga, dance, vets, music schools, clubs of the open map data, chosen by eye (no single doctors, no adult venues).
`python places.py --lost` lists businesses that find no house front (most sit inside Azrieli, Dizengoff Center, Gan HaIr).

Count of 31 Dec: 4,182 fronts, 1,052 with their real tenant, 3,130 without (426 of them for rent; `SHUTTERED` closes another 12 %, not counted).

## Marks of the chains and of the offices: only with a licence

(The logos of the shops follow `docs/orders/real.md`: small cells of a sheet, see `CREDITS.md`.)

Take files only from collections with a licence (`src.json` names each one, `CREDITS.md` too). `zenmoney/banks` and `home-assistant/brands`
have none, so Hapoalim, Leumi, Mizrahi, First International, Israel Railways, Pazgas and Tami4 are now drawn by hand (`marks.py`). The label
sheet of the things (`tools/things/labels.py`, gas bottles) still shows the old Pazgas picture until its next build.

## Changing a sign

    ["אבן גבירול", 27, "Il Pastaio", "closed on 15 May 2015", "pastaio", "2026-12-30"]          a row in "closed"
    ["הארבעה", 16, "סורסטו", "Sorsetto", "italian", "2025-01", "sorsetto", "2026-12-30"]         a row in "new"

Street, number and name must be written as in `places_list.tsv` (part of the name is enough). Then, in this order:

    MAPDATA=<folder with place.parquet>/ python tools/map/places.py        # needs pyarrow, shapely, numpy; keep the last slash
    python tools/map/quarters.py                                            # 25 s, same MAPDATA
    node tools/rooms/settle.mjs                                             # once fronts.json is in main: keys carry names and numbers

## What the states mean

- `open` (evidence a): a page with a date, or the own list of the mall, market or chain.
- `listed` (evidence b): a directory, order or booking page without a date shows it at this address. **Weak:** Japanika on
  HaArbaa is still listed although another restaurant took over its rooms in 2022. Prefer a dated page where there is one.
- `unknown`: searched for, nothing usable found. The sign stays. No state at all: nobody has looked yet.
- `upper`: exists, but on a higher floor, so no sign on the street; for the rooms.

Compare every row with the text of its source once more before it is saved. That check found nine wrong or unproved rows.

14 of the 61 rows in `closed` are double entries, 2 were never a shop (Apple Store on Bograshov, the hotel Play Midtown),
the other 45 are businesses that are gone.

## Things to know

- A corner house has two addresses and the municipality keeps one: Dizengoff 2 = Ibn Gabirol 23, Lova Eliav 9 = HaArbaa 17,
  Arnia 27 = HaArbaa 28 and 30, King George 26 = HaHashmonaim 2. The column `address` has the one the business uses.
- No sign possible from this table: Babka (Tarsat 2, a hand-made house), Cafe Nimrod (David Elazar 12) and HaKnufia
  (Ibn Gabirol 31, no free bay). They are in the table and need a front in the game.
- Culture Hall: Landwer has left, both signs are gone. The new operator announced a café there "in the coming weeks" (Time Out,
  15 December 2026) and a restaurant for 2027. Look again in January.
- Higher floors for the rooms: Cappella (HaArbaa 28, floor 14), Pop & Pope (HaArbaa 30, floor 14), Qumran (HaArbaa 21,
  floor 2). Azrieli floor 49: 2C closed early in 2026, a steakhouse is announced, its opening is not confirmed.
- Announced, not done yet: Third Ear (King George 48) is said to move at the end of 2026, not confirmed; the Converse shop in Azrieli Sarona closes (ice.co.il, article 1142854).
- Rooms with an unknown tenant: HaArbaa 10 (Japanika and its successor are gone) and HaArbaa 20 (Angus is gone, the booking
  page of the brasserie that followed says it closed for good).

## Sources

- The network is open to public sites since 31 December, 04:02 UTC. Which ones are good and which are closed for programs stands in
  `docs/orders/real.md` ("Sources"); that list goes before anything written here. A refusal (403, bot check) is final.
- Good for whole lists in one go: `www.tlvmall.com/stores/`, `www.azrielimalls.co.il`, `saronamarket.co.il` (shops with logos), `ontopo.com/he/il/tel-aviv`
  (booking pages: name, address, degrees, square logo; not `/api/`), `eatintlv.com/recently-opened/` (new places, each checked before it was added; its
  older pages keep places that closed long ago), `www.rest.co.il` (directory, no dates).
- `overpass-api.de` dropped every connection, on 30 and on 31 December; nothing here comes from OpenStreetMap.
- Never use layer 925 of the municipal map service, nor a saved copy of it (personal data). Layer 964 (registry of businesses
  with a licence) was not touched either: it may hold names of licence holders. Ask the owner first.
- No phone numbers, no names of private persons, no adult venues: `places.py` strips numbers, `dropWords` and `drop` do the rest.

## Next round

1. The strip along the sea: 1,547 names from the open map data that nobody checked. First the public list of Wolt for its streets (the way of `wolt.py`), then own sites and directories.
2. The 489 `unseen` of the centre: look at the own sites once more (moved?), take out who is gone.
3. Read the lists of the malls again after 60 days and compare them with `malls.tsv`.

## Institutions (schools, scouts, synagogues, embassies ...), state 30 Dec 2026
**Files.** `game/data/institutions.js` (for the game: `LIST`, `KINDS`, `WHO`) and `tools/map/institutions.tsv` (the same for people, with "our map shows" and "for") are made by `tools/map/institutions.py build` from `inputs/institutions.json.xz` (29 public lists of the city, fetched 30 Dec 2026) and `inputs/institutions_fix.txt` (by hand: names on the sign in both languages, what the lists lack, corrections). Never edit the two results.

    cd tools/map; $S/work/venv/bin/python institutions.py build        # 15 s; needs the raw city files; FRONTS=<file> compares with the shop fronts of the game

**A record:** `b` building numbers (= `bid` of the pack), `full` = the houses belong to it alone, `g` gate [x, y, outward x, y], `yard` outline, `in` = lies inside that other one, `n` kindergarten groups, `hall` / `court`, `h` real hours (prayer times), `st:'unknown'` = only an undated entry. `KINDS[k]`: usual hours `d f s` (Sunday-Thursday, Friday, Shabbat), `who` [weekday, evening, Shabbat], `fence`, `things` for the yard. y is north: in the game z = -y.

**Numbers:** 272 places in the play area (16 schools, 18 kindergartens, 4 youth, 35 synagogues, 23 embassies, 22 organisations, 6 health funds, 18 pharmacies, 7 hospital houses and clinics of the hospital, 8 theatres, 6 museums, 4 community centres, 7 memorials, 50 shelters ...), 274 in the sea strip.

**For `city`:** (1) none of the 33 yards has a fence or a gate: `yard`, `g`, `KINDS.fence`; (2) houses with `full:1` must not carry invented shop fronts: Tel Aviv Museum (45 now), Performing Arts Center with Opera and Cameri (63), Givon School (6), Zeitlin High School (6), Dubnov 8 kindergarten (4, one is a bar), National Insurance (5), Sanitas (8), Jabotinsky house (3), Ichilov (2), Kehilat Sinai (2); (3) 27 `full` houses are drawn as ordinary houses (city hall, scouts, 11 synagogues, yeshivot, kindergartens); the pack style `public` fits all of them; (4) heights: building 23862 in front of the city hall is its raised terrace with the broad steps (6,041 m2, one storey, about 7 m), our map makes a five-storey Bauhaus house of it that hides the city hall from Rabin Square (its record carries the height of the tower); 68460, Bikurim School (Heftman 6), has six stepped storeys with yards on the roofs, not nine (Dezeen 3 Apr 2020, edutour.tel-aviv.gov.il); **9650 (x 874, y 44) is ToHa 2: 77 floors, 298 m, finished in 2026, the third tallest tower of the country (Skyscraper Center; the city's map says 77 too), ours stands there with ten floors and 37 m**; 65515 (Graziani 1, x 23, y -422) has 40 floors in the city's map and six in ours: look at the aerial photo.
**For `rooms`:** 185 places have an inside worth entering ("rooms" in the column `for`); places without `full` take one front of the ground floor or stand on an upper floor (embassies, organisations). Kindergartens: house and fence only. No pupils, no children anywhere: at a school guard, teachers, caretaker, evening classes, ball players after hours, polling station on election day; at the scouts leaders and alumni, log structures, ropes, flag, shed.

**The scouts near Melchett** = Kehilat HaTzofim, HaHashmonaim 25. The public lot (box -956..-916 / -182..-135) has two houses: 32352 in the south is the scouts' house (2 floors, 1967), 36836 in the north (2 floors, 1969) the synagogue Nahalat Avot, Borochov 24. The yard is the 284 m2 round the southern one, gate to HaHashmonaim. No picture or page about the yard was found: what stands in it is typical, not measured.

**Not certain** (`unknown`): post offices, Goethe and Cervantes institutes, Romanian and Czech centres, BPM college, absorption ministry, Kehilat Sinai, Beit Tefilah Israeli, Da Vinci 14 (list point and address disagree). `old` = name from the city's building map without a date. Party houses other than Metzudat Ze'ev, police and MDA stations: none found in the area.
**Left out on purpose:** two drug-treatment centres, telephone numbers, names of persons on memorials and of pharmacists.

## Third round of the shops (evening of 30 Dec)
- **Pharmacies:** the city's own list (layer 564 of its open map, already in `inputs/institutions.json.xz`) settled 16 signs, 9 of them new; `Be Pharm` = what the list still calls New-Pharm. The one on King George 61 is not on that list.
- **Shenkin 57 (Cafe Tamar, Cafe Rega)** was pulled down in 2021. The chain name Mega is gone since 2023. Four One Six closed in October 2023, Quattro by 2021.
- **New:** Shushu on Rabin Square (Malkhei Israel 8, February 2026), Maison Kayser on Dizengoff Square (Reines 1), Karl Studio in Midtown (May 2026), hotel Dizengoff 99 (July 2026, in `tenants.js`).
- **Will change soon:** the record shop Ozen HaShlishit (King George 48) moves a few dozen metres to the Street Center on Ben Zion Boulevard "at the end of the year"; whether it has moved is unknown, the old sign stays. Laila Bistro (corner Shenkin and Nafcha, autumn 2026) has no confirmed house number and no sign yet.
- **For the step "what is hot":** a Japanese food festival runs in Dizengoff Center on Thursdays and Fridays from 24 December for eight weekends (ice.co.il 1142402).

## Tenants of the office towers, state 30 Dec 2026
`game/data/tenants.js` (`TOWERS`, `TOWER[building number]`, `SRC`) is made by `tools/map/tenants.py` from `tools/map/inputs/tenants.txt`: 36 buildings (22 towers and houses with offices, flats or ministries, 14 hotels), 74 entries with the kind of work place from `citylogic.js`, floors where a source names them, state (`ok` 39, `old` 9, `soon` 9, `leaving` 3, `listed` 14 = only in the open map data) and sources. Names are for the board in the lobby and for talk, the inside is invented.
- `k` is the nearest kind of work place (a holding company or head office stands as `accountants` or `insurance`). The names of the law firms are company names made of surnames; leave them off the board if the rule "no names of private persons" is read strictly.
- Nvidia sits in the Rubinstein Twin Towers, Yitzhak Sadeh / Begin (18 of 34 floors, end of 2025), just south of the play area: for talk, not for a door.
- Google still sits in the Electra Tower and moves to ToHa 2 during 2027; Wiz takes 13 floors of Landmark B in 2027; Meta left Azrieli Sarona in April 2025 and is in Landmark A.
- No list found: Azrieli Square Tower, HaArbaa Towers, Platinum House, Alon Towers, Weizmann 2 and 14, Dubnov tower, Begin 154-158. Embassies, organisations and clinics in towers stand in `institutions.js`.
