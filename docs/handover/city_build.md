# Building the map (state of 31 Dec 2026)
Two regions: 0 = centre (`game/assets/city/`), 1 = strip along the sea, Hilton to Charles Clore (`tools/map/regions/beach/`). Metres, x east, y north; game level 0 = 20 m above the sea, seam at x = -1184. How the finished packs are cut into quarters: `quarters.md`.

## Commands (in `tools/map`, python with shapely, numpy, pyarrow, pillow, mapbox_earcut)
| | centre | strip (`REGION=1`) |
|---|---|---|
| stages | `./build_all.sh 1 4` = `build_ground` (levels, surfaces), `build_city` (mesh, streets, signals, kerbs), `build_city2` (houses, trees, furniture, bays, walking net), `build_city3` (packs) | the same four scripts one by one |
| facts per house | `dna.py pack` | same |
| businesses | `places.py` (needs the Overture extract of `today`; do not run it without `MAPDATA`) | same |
| places with outlines | - | `sites.py` |
| both | `both.sh [first stage of the centre] [first stage of the strip]` does all of this and then `join_graph.py` (one street graph, one walking net), `yards.py` (`game/data/yards.js`), `quarters.py`, `node ../rooms/settle.mjs`, `quarters.py` again, `node ../landmarks/far.mjs`; `both.sh 5 5` = only the joint part. It clears `WORK`, `CITYOUT`, `REGION`, `GISDATA`, `MAPDATA` itself: give it nothing but `PY` and `PLACES=1`. 2.5 minutes for `4 4` with `PLACES=1`, 10 for `1 1` | |
| check | `check.py`: lanes, things in the way, doors, walking net, holes. Look at it after every build | same |
`region.py` holds limits, folders and special rules; `WORK` = pickles between the stages, `CITYOUT` = where the packs go. The municipal layers lie in `$S/gis` and `$S/agents/city/r1/gis`, the small ones the centre needs also in `inputs/`. **Never run `fetch_gis.py` without layer numbers, never ask for layer 925 (personal data).**

## What happens in which file
- `keep.py`: the centre stays as it was where the ground did not change (reference in `inputs/*_b.pkl.xz`), else every new street would shuffle all shops, shrubs and cars. The strip has no reference.
- `fixes.py`: heights, split houses, outlines that are no houses (`NOT_THERE`: a wrong outline in a street makes a pit there, the asphalt is cut out under it), houses under hand-made places. `landcut.py`: holes for landmark packs.
- `lanes.py`: lanes lie where the asphalt is (`recut`, `fit`, `patch`, `centre`); `shut` lists the lanes the game keeps empty; `NOCAR` in `quarters.py` does the same by hand for alleys with a corner of a house in the lane.
- `clear.py`: last pass over everything loose: nothing on asphalt, in a lane, in a wall, before a door (`inputs/doors.json`, `doors1.json`, exported from the running game: house, x, y, direction, shop) or in a parked car; bays 5.6 m apart.
- `walk.py`: walking net along kerbs, over zebras, along paths, through yard gates; never through a fence.
- `yards.py` + `inputs/yards.json` + `game/js/world/yards.js`: yards of `game/data/institutions.js`: fence, gate, booth, courts, shade roofs, scouts' gate and tower, steps of the city hall, names in plain letters. Courts, roofs and things are read from the aerial view by hand; the rest follows from the outline and the kind. Houses with `full:1` have no shops (`yards.FULL`), except real, confirmed food places (`yards.stays`): Pastel stays in the museum.
- `coast.py` + `inputs/coast.json`: beaches, promenade, steps, cliff, breakwaters, marina, deck of Kikar Atarim, sea bed; `coast_mesh.py` makes their ground. Under the deck runs a street 5 m lower (`lower`): houses that stand on the deck carry the mark 2048 (`B.deck` in `buildings.js`) so that their walls end on the deck; walls between deck and land are left out under a house. Ground kinds 38 sand, 39 sea bed, 40 rock; fine heights every 4 m in `tx`, `tf`.
- `place_kinds.py`: kinds of businesses for both regions.

## The sea (`game/js/world/sea.js`), and what is left for `sea`
One surface at level -20, one draw call, drawn only within 900 m of the strip or from 22 m up: colour by depth (`city.T` read into a texture of 4 m when somebody comes near), small waves, breakers and foam on the beach, wet sand (`ground.js`), flat hazy land beyond the border of the map. Nobody wades deeper than 1.25 m (`shallows`, an invisible wall in the water), who gets under water stands on the beach again. Hotels carry their names on the roof (`ROOFS` in `game/data/yards.js`). Invented shops on the promenade are cafés, kiosks and the like (`SHORE` in `buildings.js`). Still missing: umbrellas and beach chairs, lifeguard huts, boats, pontoons, swimmers and surfers, splashes, the sound of the sea, the Opera Tower and the hotels as landmarks.
The sea bed (39) falls from -19.9 to -28.3, the sand (38) lies at -19.9 to -17.8, the promenade about 4 m above the water. Stand on `city.T(x, z)+.14`; steps and ramps are part of the ground. `tools/map/regions/beach/sites.json` holds 51 places with outlines (`ring`, map metres) and, for houses, `house` (municipal number) and height:
- beach: Hilton Beach (חוף הילטון, -1593 1932), Hilton Beach (חוף הילטון, -1594 1623), Gordon Beach (חוף גורדון, -1752 1144), Frishman Beach (חוף פרישמן, -1840 859), Bograshov Beach (חוף בוגרשוב, -1920 564), Jerusalem Beach (חוף ירושלים, -2031 208), Geula Beach (חוף גאולה, -2124 -78), Aviv Beach (חוף אביב, -2210 -356), Charles Clore Beach (חוף צ'רלס קלור, -2578 -1380)
- park: Independence Park (גן העצמאות, -1366 2069), Charles Clore Park (פארק צ'ארלס קלור, -2439 -1098)
- square: Atarim Square (כיכר אתרים, -1571 1406), Knesset Square (כיכר הכנסת, -1952 89)
- marina: Tel Aviv Marina (מרינה תל אביב, -1790 1507)
- pier: pier (מזח, -1760 1498)
- house: Hilton Hotel (מלון הילטון, -1452 1815), Carlton Hotel (מלון קרלטון, -1567 1523), Leonardo Hotel (מלון לאונרדו, -1553 1462), Herods Hotel (מלון הרודס, -1607 1305), Crowne Plaza Hotel (מלון קראון פלאזה, -1630 1224), Renaissance Hotel (מלון רנסנס, -1658 1143), Sheraton Hotel (מלון שרתון, -1714 936), Dan Hotel (מלון דן, -1771 739), King David Tower (מגדל המלך דוד, -1761 671), Orchid Hotel (מלון אורכידאה, -1829 503), former US embassy (שגרירות ארצות הברית לשעבר, -1838 425), Sea Tower (סי טאואר, -1769 431), Kempinski Hotel (מלון קמפינסקי, -1896 190), Opera Tower (מגדל האופרה, -1915 141), Royal Beach Hotel (מלון רויאל ביץ׳, -2060 -267)
- rock: 11 breakwaters and rocks; water: marina basin and 9 pools
Not in the approved rectangle: Metzitzim and Nordau beaches (north of y 2,070).

## Known and left
- The relief picture of the centre was read with a frame up to 199 m off (deviation 1.87 m instead of 1.40 m, see `region.py`); a new terrain would move every house, so it stays. The strip uses the right frame.
- Small houses on the sand (kiosks, lifeguards) look like white dwellings. Old map kinds without a mark: the stub lanes at HaZayit and HaGefen and the U-turn on Sha'ul HaMelekh stay closed, there is no asphalt for them.
- Not started, needs an order: canopies and small things along Begin and Kaplan, 15733 as building site, Helena Rubinstein pavilion, south and Jaffa.
