# The strip along the sea, Hilton to Charles Clore (helper `sea`)

Order: docs/orders/sea.md. Rule: nothing invented; what has no source stays plain.
Places are written in the frame of the strip: u = metres inland, v = metres north along the coast (v 0 = Allenby Street); map = (-2166 + .95186 u + .30650 v, -.30650 u + .95186 v). `uv2map`, `map2uv` in `game/data/beach.js`.

## Files
| file | what |
|---|---|
| `game/data/beach.js` | every thing with its place: `THINGS` (kind -> [u, v, degrees, shape]), `DECKS`, `SAILS`, `TENTS`, `SEATS`, `BEDS` (loungers for rent), `RINGS`, `WALK`, `RAILS`, `EDGE` (where the sand ends inland), `BEACHES`, `GONE` (houses of the map that are none) |
| `game/js/world/beachkit.js` | the shapes, near and far (`KIT[name](g, q, v, lit, pictures)`) |
| `game/js/world/beach.js` | user `beach` of the quarters: Fields for what stands alone, one mesh per quarter for decks, sails, walks, rings, rails, nets; colliders; letters |
| `game/data/beach_signs.js`, `game/assets/sea/signs.webp` | boards and murals, drawn by `tools/beach/sheet.py` (own drawings, nothing copied) |
| `tools/beach/draw.mjs` | looks at the strip without a browser: `node tools/beach/draw.mjs out.png view 103 868 2.6 60 880 1.2 66` or `... kit hex hut` |
| `game/data/beach_houses.js`, `game/js/world/beachhouse.js` | houses of the strip built by hand: rings of corners and floors (`shop`, `band`, `grid`, `balc`, `belt`, `wins`), signs, awnings, terraces; `TAKEN` = shops the map has in the wrong house |
| `game/js/world/beachfar.js` | the far version (from 420 m, up to the horizon): boats, parasols, roofs, decks, sails of the park, basins, houses as plain faces in their colours |
| `game/data/marina.js`, `game/js/world/marina.js`, `marinakit.js`, `game/js/life/shorepool.js` | marina, yard, pier, Gordon pool; boats as shapes; swimmers, the desk of the pool |
| `game/data/park.js`, `game/js/world/park.js`, `parkview.js`, `beachtrees.js` | Charles Clore. `kind(u, v)` = ground at a place, `lifter` = height of the promenade on its wall, `park(tile)` cuts the park out of a tile of the map and puts it in anew, `clear(quarter)` drops walls, fences, lamps of the map there, `stones` = wall and borders; `parkview` = sails, gym, playground, basins, arena, round house. `beachtrees` = which trees stand on the strip, asked by plants (page) and feet.js (worker) |
| `game/data/beach_people.js`, `game/js/life/shorebase.js`, `shore.js`, `shoreball.js`, `shoresea.js` | who comes when (`GROUPS`), clothes, words; groups: circle, volley, matkot, dance, gym, sun, dusk, surf, fish, dogs, pool, yoga, drums, guard. A new group = one line in `GROUPS` (`w:1`: the first number counts from the water) |
| `game/data/dialogue/sea.js` | what they say |
| `tools/test/shore.mjs` | the test: `--only=built,all,day,join,harm,gun`, `-v`; about 75 s in all |

`g.beach.deck(u, v)` gives the height of a wooden deck, or null. A new thing: one line in `THINGS`; a new shape: one function in `KIT` and a line in `SHAPES`, `REACH`, `SOLID`.
City's ground is lower under the decks and rises in their middle; the boards follow it there.

## Where it comes from
| key | source | date |
|---|---|---|
| A | aerial view of the municipality, looked at only (gisn.tel-aviv.gov.il, "2026"), turned into the frame above, 5 to 6.6 pixels per metre; positions within about 1 m | 2026 |
| P | photographs on tlvbeaches.com: /hilton-beach/ /tel-aviv-marina/ /gordon-beach/ /frishman-beach/ /bograshov-beach/ /trumpeldor-beach/ /jerusalem-beach-geulah-beach/ /banana-beach/ /charles-clore-beach-park/ /beach-volleyball-tel-aviv/ /lockers-storage/ /tayelet-boardwalk/ | pictures of Oct 2026 (some Feb and May 2025), pages of 26 and 27 Dec 2026 |
| M | municipal layers (gisn.tel-aviv.gov.il/arcgis/rest/services/IView2/MapServer): 579 beaches, 968 activities, 420 beach sport, 943 courts, 834 gyms, 466 table tennis, 586 dog parks, 696 playgrounds, 606 sculptures, 662 toilets, 580 hotels, 577 cycle paths | read 31 Dec 2026 |
| L | landezine-award.com/tel-avivs-central-promenade-renewal and mayslits-kassif (archdaily) for the decks, seat steps, paving with rings, mushrooms | 2018, 2019 |
| G | gov.il, Ministry of the Interior: stations of the lifeguards and hours in winter; israel.com 27 Dec 2026 | Dec 2026 |
| T | atarim.gov.il, list of the businesses on the beaches | 29 Aug 2024 |
| W | food.walla.co.il/item/3852882 and prtfl.co.il/archives/253944 (Melach Mayim in place of Greco) | June 2026 |
| Y | ynet r1uowegm11x, tlvonline.co.il (Manta Ray and Alma Beach closed) | 2026 |
| H | telavivguides.com, itraveltelaviv.com/lobby/events, harokdim.org (drummers, dancing, prices) | Jan to July 2026 |

## What stands where
| stretch (v) | what, and source |
|---|---|
| Hilton 1700..2175 | hut 8 (-63, 2047) with rescue boat; 11 shade huts with cloth in rainbow colours and 8 plain ones (A, P); restaurant BAYZ with about 70 pale parasols u -31..3 v 1983..2009 (A; name on its gate, P); two volleyball courts; steel rail with a broad wooden top along the wall (P); boards of the surf clubs (24, 1931) (M: clubs at map (-1553, 1936), (-1572, 1776)); dogs in the north, bathing in the middle, surf in the south (M 968) |
| Marina, Gordon pool 1380..1700 | pier, quay, 182 boats at their berths, yard with boats on stands, hut and tent roofs in part; Gordon pool: big basin with 8 lanes, children's and toddlers' basin, steps, desk with prices (A, P, pool sources below) |
| Gordon 985..1410 | hut 7 (37, 1133); 25 shade huts; 15 volleyball courts u 50..82 v 1246..1350 and one at v 1062; three long shade benches (97.7, 1297..1343); wooden deck with white steel umbrellas (79, 1160), under it La La Land (T, P); small football pitch v 1031..1047; swing, ship, bars; Aroma and Golda on the promenade (P) |
| Frishman 735..985 | hut 6 with painted wall (44, 871); 19 huts; brown deck (90, 928), under it Melach Mayim (W); 4 courts; log swings; the statue on its head (73, 926); stone of the Altalena under the shade roof (104, 798) |
| Bograshov 540..735 | hut 5 (33, 589); 24 huts; 4 courts; dark deck (105, 592), under it La Mer (T, P); climbing net, swings, bars v 616..651; painted van of the tourist information under a roof (115, 708) (P); piles of loungers under grey covers |
| Trumpeldor 280..540 | 10 huts; 4 courts with flood lights on wooden poles; bars v 398..417; four shade roofs |
| Jerusalem -20..280 | hut 4 (40, 107); 38 huts; 8 courts north of it; gym machines on light blue rubber under cream sails u 100..110 v 85..115; black deck (98, 45), under it Gazoz Beach (T, P); stone with the name in yellow flowers (112, 44) (P) |
| Geula -250..-20 | hut 3 (68, -143); 12 huts; 5 courts; three white sails v -67..-91; grey deck (105, -230) and Banana Beach with about 60 cream parasols u 64..80 v -207..-247 (A, T, P) |
| Aviv -560..-250 | 10 huts; one court; Beach Club with about 45 parasols in black and white u 64..86 v -406..-440 (A, T); two courts with blue posts v -495..-505; drummers on Fridays (H) |
| Charles Clore -1690..-598 | promenade with great waves in grey and beige on a wall of four courses of blocks, broad stairs v -1337, narrow stairs v -1291 and -1527, ramp v -1372; paths with stones, lawns, bare earth; roofs of sails (70..107, -622..-706) and (127..115, -992..-1004), blue fan (74, -797); open-air gym (123, -808); playground (120, -967), no children in the game; round basins (46, -1044), (74, -1056), arena (67, -1091); 278 trees and palms, 250 lamps of the register; round restaurant (98, -1310) and white house (99, -1275), both empty since 2025 (Y); hut 2 (48, -1387) with 9 canopies (A, P, M) |
| Houses | Aroma and eddy under the pool deck (117, 1311); McDonald's (165, 604); SIMO (151, 416); Villa Mare and Supermarket America (150, 545); Golda (117, 1435) (A, P, S) |

Hours: lifeguards in December 2026 from 7:00 to 15:00 only at Charles Clore, Jerusalem and Frishman (of our stations); Gordon again from 1 April, all from 14 April 2027 (G). Toilets 7 to 19 in winter, 7 to 23 in summer (M). Chair or umbrella 12, lounger 22, locker 10 shekels (P, Oct 2026). Surf lesson 150 to 250, board about 60 an hour, Gordon pool 69 or 79 a day (H).
Dancing in the open at Gordon: Saturdays 11 to 15 in winter, 19 to 23 in summer (H). Drummers: Fridays from about 15 until after sunset at the south end of Banana Beach (H).

## Wrong in the lists of others
`tools/map/regions/beach/places_list.tsv` (helper `today`/`city`): Manta Ray (closed), Calypso and Coco Thai at (-1797, 860), "Banana Beach Bar" at (-1818, 857), the second La La Land (-1726, 961), Kum Kum (-1727, 956), two copies of La Mer. Greco is Melach Mayim since June 2026.

## Not known
The long low pavilion with a blue stripe at map (-1753, 981) stays a plain house. The fourth court at Frishman is read off shadows only.


## People: who, when, from where
| who | hours in the game | source |
|---|---|---|
| dancing at Gordon, floor u 105.6..117 v 1277..1303 | Saturday 11 until a little after sunset; June to September also 19 to 23 | itraveltelaviv.com/events/israeli-folk-dancing-beach (from 11, summer 19 to 23), tel-aviv.gov.il/Visitors/Beaches/Pages/Gordon.aspx (weekends), beinharimtours.com/dance-in-israel, lonelyplanet.com/pois/1443640. **No source says that they still dance on a Saturday at 16:06 in December: extended by order of the coordinator, because the story begins then.** Salsa: no source, left out |
| volleyball | Gordon busiest at the weekend | tlvbeaches.com/beach-volleyball-tel-aviv (15 courts at Gordon), A |
| ball over the net with feet and head | courts 14, 17 | jpost.com article-857268, article-859530 |
| ball in a circle | afternoons, weekends | the owner of the game, 31 Dec 2026 |
| matkot | all day near the water | tlvbeaches.com (constant at Trumpeldor, Bograshov, Gordon) |
| surfers at the Hilton | all year, first light to dusk | tlvbeaches.com/hilton-beach |
| drums at Banana Beach | Friday from about 15 to after sunset | H, embassies.gov.il "Drummers Beach" |
| yoga | Banana Beach Friday and Saturday morning; lawn of Charles Clore the same days | tlvbeaches.com; airial.travel, page "Charles Clore Park (2026)": yoga on weekend mornings, sunset from the lawn, joggers, ball games |
| dogs without a leash | Hilton; south of the bathing beach of Charles Clore | M 586; tlvbeaches.com/charles-clore-beach-park |
| lifeguards | December 7 to 15 at huts 2, 4, 6; January and February only hut 4 | G |
| Gordon pool | Sunday 13:30 to 21, Monday to Thursday 6 to 21, Friday 6 to 19, Saturday 7 to 18 | timeout.com/israel/attractions/gordon-pool, d.co.il/Article10910 (30.07.2022, 69 and 79 shekels); basins, 24 degrees, ground water: tel-aviv.gov.il/Residents/CommunityAndSports/Pages/GordonPool.aspx, read 31 Dec 2026. No source for special winter hours |

More sources: **S** = ynetnews.com/food/article/bki0acnazg (SIMO, Herbert Samuel 78, the former Yotvata; pictures of 31 Oct 2026). Park: municipal layers 628 trees, 543 lamps, 606 sculptures, asked once each for the park on 31 Dec 2026; aerial view 2026; seven photographs on tlvbeaches.com/charles-clore-beach-park (October 2026).

## Lines in files of others
`world/city.js` (`lift`, `T0` = height of the map alone, `T` = with the promenade of the park) · `world/ground.js` (`clear`, `park`, `bare`, `mine` in `decode`, kinds 52 wall and 53 light earth, waves of the promenade in the shader) · `world/feet.js` (`pit` exported) · `world/buildings.js` (houses that go, shops in the wrong house) · `world/dining.js` (terraces on sand and decks) · `world/plants.js` (`skip`) · `actors/people.js` (counts the people of the beach) · `actors/anim.js` (late clips) · `life/house.js` (one condition) · `main.js` (Beach, Shore) · `data/dialogue/index.js`.

## Cost, measured 31 Dec 2026, 12:28, Saturday 16:06, picture 1100 x 620
| place | low: calls, triangles, scripts per frame (all / beach + shore) | high |
|---|---|---|
| Gordon | 83, 325k, 2.0 / 0.03 ms | 225, 2.03M, 3.1 / 0.05 ms |
| Bograshov | 203, 583k, 2.4 / 0.03 ms (without the meshes of the beach 177, 585k) | 368, 2.66M, 7.6 / 0.10 ms |
| Charles Clore | 67, 334k, 1.7 / 0.02 ms | 138, 1.80M, 2.1 / 0.02 ms |

A quarter with the park is made in 0.15 to 0.3 s in the worker, its stones are placed in pieces of at most 5 ms. Distance levels in use (LEV): 350 to 386 of 640.

## Left to do
1. **Gym**: the machines and bars are only looked at; the player cannot train there. The point "gym" of the map at (76, -1106) is out of date and left out.
2. **Stones without colliders**: the boulders of the breakwaters at the Hilton and at the marina (world/sand.js) can be walked through. The wall of blocks and the stones of the park are solid.
3. **Summer 2023** (the chapter at Kaplan): the strip shows December 2026. Then Manta Ray (98, -1310) was open, Melach Mayim was still Greco, SIMO was the Yotvata before (year of the change not known); lifeguards were at all huts (`GUARDS` knows the months). The fronts do not ask `g.year` yet.
4. **`assets/city/far.webp`** still shows the old ground of the park and the old breakwaters.
5. **Fronts of the hotels** (Dan, Opera Tower, Sheraton, Kempinski, Royal Beach and the like): the coordinator builds them.
6. Marina: tent roof of the cafe (17.7, 1504.6), Stolero (17..31, 1482..1500), floating docks (-40..-24, 1448..1492), tent roofs of the yard (-30..16, 1417..1475), office tower (23, 1656), hut of the Sea Center Club, map board, anchor on its rock, sign "no bathing".
7. Houses: glass balconies north of eddy, garland lamps and blue posts at the Aroma; slatted side walls and banners at Golda; thin canopy and ramp at SIMO; round logo of Supermarket America. Name boards of BAYZ and Beach Club.
8. Colours to correct after the photographs of October 2026: white square parasols at Jerusalem beach, red and white striped ones at Banana Beach. Small steel shades v -518..-574 and (122, -574), round plaza at Aviv (100, -422), blue mats, flower strip (110..113, 25..65).
9. Park: trees of the map east of the park's border are its guess; no seat wall (58..82, -674..-684), picnic tables (113..124, -1095..-1114), low white wall (103..108, -1343..-1380) yet.
10. What the player cannot do yet: swim, lie on a lounger, dance along, ride a wave, shower. Runners and cyclists on the promenade are missing.
11. Known faults: striped shadow on tent and hut roofs; swimmers wear flip-flops; surfers walk home without their board; a thin line in the wet sand near v -1240 (step of the map).
12. Not tested: guests at Golda, McDonald's, SIMO, Villa Mare; the park in the rain and by night. The whole of `shore.mjs` was right on 31 Dec at 12:32, `check.mjs` 15801 texts without an error.
13. Slips with the aerial view: one crop reached about 30 m beyond the allowed box in the south (y -1,750, x -2,753), one general tile was loaded with the wrong zoom; both were only looked at, nothing of them is in the repository.
