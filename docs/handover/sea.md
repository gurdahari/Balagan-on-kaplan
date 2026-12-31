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
| Marina, Gordon pool 1380..1700 | boats and boards on the sand (A). Pool, marina and pier: still to come |
| Gordon 985..1410 | hut 7 (37, 1133); 25 shade huts; 15 volleyball courts u 50..82 v 1246..1350 and one at v 1062; three long shade benches (97.7, 1297..1343); wooden deck with white steel umbrellas (79, 1160), under it La La Land (T, P); small football pitch v 1031..1047; swing, ship, bars; Aroma and Golda on the promenade (P) |
| Frishman 735..985 | hut 6 with painted wall (44, 871); 19 huts; brown deck (90, 928), under it Melach Mayim (W); 4 courts; log swings; the statue on its head (73, 926); stone of the Altalena under the shade roof (104, 798) |
| Bograshov 540..735 | hut 5 (33, 589); 24 huts; 4 courts; dark deck (105, 592), under it La Mer (T, P); climbing net, swings, bars v 616..651; painted van of the tourist information under a roof (115, 708) (P); piles of loungers under grey covers |
| Trumpeldor 280..540 | 10 huts; 4 courts with flood lights on wooden poles; bars v 398..417; four shade roofs |
| Jerusalem -20..280 | hut 4 (40, 107); 38 huts; 8 courts north of it; gym machines on light blue rubber under cream sails u 100..110 v 85..115; black deck (98, 45), under it Gazoz Beach (T, P); stone with the name in yellow flowers (112, 44) (P) |
| Geula -250..-20 | hut 3 (68, -143); 12 huts; 5 courts; three white sails v -67..-91; grey deck (105, -230) and Banana Beach with about 60 cream parasols u 64..80 v -207..-247 (A, T, P) |
| Aviv -560..-250 | 10 huts; one court; Beach Club with about 45 parasols in black and white u 64..86 v -406..-440 (A, T); two courts with blue posts v -495..-505; drummers on Fridays (H) |
| Charles Clore -1720..-560 | hut 2 (48, -1387), 9 huts, station boats. Manta Ray stands empty (Y). Park, pools, gym, sails, terraces: still to come |

Hours: lifeguards in December 2026 from 7:00 to 15:00 only at Charles Clore, Jerusalem and Frishman (of our stations); Gordon again from 1 April, all from 14 April 2027 (G). Toilets 7 to 19 in winter, 7 to 23 in summer (M). Chair or umbrella 12, lounger 22, locker 10 shekels (P, Oct 2026). Surf lesson 150 to 250, board about 60 an hour, Gordon pool 69 or 79 a day (H).
Dancing in the open at Gordon: Saturdays 11 to 15 in winter, 19 to 23 in summer (H). Drummers: Fridays from about 15 until after sunset at the south end of Banana Beach (H).

## Wrong in the lists of others
`tools/map/regions/beach/places_list.tsv` (helper `today`/`city`): Manta Ray (closed), Calypso and Coco Thai at (-1797, 860), "Banana Beach Bar" at (-1818, 857), the second La La Land (-1726, 961), Kum Kum (-1727, 956), two copies of La Mer. Greco is Melach Mayim since June 2026.

## Not known
The long low pavilion with a blue stripe at map (-1753, 981) stays a plain house. The fourth court at Frishman is read off shadows only.
