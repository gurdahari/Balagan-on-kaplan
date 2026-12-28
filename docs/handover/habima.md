# Habima quarter: handover (28 Dec 2026, 20:30 UTC)

Task: theatre, concert hall, Helena Rubinstein pavilion, Habima Square. Pack format and quality bar: docs/LANDMARKS.md.

## State
| pack (game/assets/landmarks) | script (tools/landmarks) | triangles | spots | state |
|---|---|---|---|---|
| habima.pack.json 4.16 MB | habima.py, habima_in.py | 118,893 | 407, walk 101/103 | outside and inside done |
| habima_square.pack.json 4.73 MB | habima_square.py | 97,467 | 696, walk 26/24 | done; close to the 5 MB limit |
| heichal.pack.json 0.98 MB | habima_heichal.py | 23,430 | 1, no walk graph | outside plus simple foyers; heights in doubt, hall missing |
| helena.pack.json | not written | - | - | OPEN, only facts below |

`habima_kit.py` is the shared kit (copy of kit.py with additions). index.json holds habima, heichal, habima_square; add `helena` with `index_add('helena')`.
Square spots: 536 crowd, 110 seat, 28 gather, 4 pa, 3 vendor, 2 screen, 1 speaker, 1 stage, plus views, lifts, doors, keeper, customer.

## Rebuild
    PY=<python with numpy, shapely, pillow, mapbox_earcut>
    cd tools/landmarks && $PY habima.py && $PY habima_square.py && $PY habima_heichal.py      # each writes its pack, under a minute
- `tools/map/terrain.py` reads `terrain.pkl` from the scratch folder (path `W` in that file). A copy is in `tools/landmarks/habima_tools/terrain.pkl`; put it back at `W` if scratch is gone.
- `sources.py`, `gis.py` need the municipal GIS cache (`GISDATA`, scratch `gis/`). Aerial tiles are fetched again on demand by `aerial.py` and `air.py`.
- Reference photos are not kept (scratch only, by rule). `fetchq.py` lists the Commons file names; Commons answered 429 from 20:05 on.
- Preview: `node tools/test/live.mjs 8795 'manual&q=medium&id=habima'`. Helpers in `tools/landmarks/habima_tools/`: `model.sh <id>` (model viewer, cuts the holes), `quad.py` (contact sheet), `lightmap.js` (test of `lights`), `air.py`, `prof.py` (shadow widths). `air.py` and `model.sh` contain scratch paths.

## Needed from other files (not done by me)
1. **nightlights.js**: the square's paving stays almost black at night without this. At the end of `map()`, before the texture is made:
   `for (const L of this.g.landmarks?.list || []) for (const q of L.meta.lights || []) put(blob(q.r, q.c), L.x+q.x, L.z+q.z);`
   Meta `lights` = `[{x,y,z,r,c:[r,g,b]}]`, model metres, 80 entries. Tried by script in the running page: works.
2. **City pack**: meta `cut` of habima_square = 6 polygons `{k,r,z}` to cut out of the ground exactly on the line, no margin; paving stays at terrain+0.14. Remove the blocks with municipal ids 43569, 43568, 36633 and the 13 generated trees, bins and signs inside the cuts (the pack brings 12 small trees at the lower level). Agreed with the city build agent; 43569 was still standing at 20:23.
   The helena pack must bring floors over the footprints 43568 and 36633, 3 cm above terrain+0.14. **Until it exists, keep those two blocks**, otherwise there are holes.

## Known faults
- Theatre: last fixes not looked at again (triangular ceiling hole in the east foyer at u 38-42, v 3-5; collision over the west terrace stair; new window light by day). Upper white walls stay dark at night.
- Square: spot plan not redrawn after the last move of gather points, screen 2 and vendor 1. Leaf tufts of the garden trees look coarse from below.
- Concert hall: `banner()` stacks layers 6 mm apart; positions are stored in whole cm, so they flicker. Cut the lower shapes out so that all lie in one plane.
- Concert hall heights (unresolved). Model: slab 3.2-4.0, roof 8.45-9.75 all round, above H0=1.45. The 2026 aerial shows one continuous roof over front, west wing, north strip and link, no step. Shadow widths: link 1.66 m, north strip 1.83 m, west wing 2.23 m, which puts the wings near 8.4-8.7 m absolute (about z 7-7.3), if the link's photo-measured roof (5.95 over its floor at 2.42) is right. Simple scaling of the frontal photo gives slab about 2.5-3.3 and roof top 8.7-9.1. The two do not agree yet: solve the camera again before changing anything.
  Pixels for that, frontal photo 960x720 (columns at a=4.5+9.17i): column x 149.25, 298, 445, 593, 744, 896.75; column base y 474.5, 474.25, 475.5, 476.5, 477.5 (from the second); slab y 421-431.6; roof band y 344 to 325.7 left, 342.6 to 323.9 right; top corners of the stone wall (210.5,300.5) (313,291) (442.5,285.5) (580,285.5) (710,290.5) (811,301); pool corners far right (501,491), near right (512,525).

## Open: concert hall interior
Frame O=(-630.2,33.3), axis -13.308 deg; fan centre C0=(36.85,107.1), seats r 47-80, about 34 rows / 2,400 low-poly seats, side terraces with wooden parapets, warm dark timber walls, dark slatted ceiling with small spots, white faceted reflector over the stage, stage b 62-74 with chairs, music stands, grand piano, podium. Entry by side corridors at z 4.0, doors at b about 41. Also bars, cloakroom, ticket desks, guards, clerk, usher, seats, doors, lifts, views, zones, walk graph, baked light, evening light.

## Open: pavilion, link and pergola (new habima_helena.py)
`replaces=['helena',36633,43568,'gan_yaakov']`. Frame O=(-670.07,101.97), axis -13.64 deg, a east, b north, H0=2.42 (entrance floor).
- Footprint 31185: (0,0) (-.03,.67) (2.16,.83) (2.12,7.9) (.05,7.89) (-.04,24.28) (38.59,24.29) (38.65,8.03) (19.38,7.98) (19.41,.06): porch 2.1 m deep in the west front under the upper box.
- Ground (absolute): west 2.50 to 2.80, north 2.80 to 2.16, entrance (19.4,4.5) 2.30, (30,4) 2.14, (49,4) 1.82, (57,0) 1.69, (57,24) 1.74.
- Entrance glass in the wall a=19.4: height 5.35, transom 2.95, posts at b 1.25 2.48 3.46 5.44 6.58 8.0, dark steel. Passage a 19.4-49.6: beams 5.35-5.95 every 1.87 m, outer beam b 1.0 on .42 m columns at a=21.1+7.48i, black ceiling b 2.77-6.62, exposed concrete floor.
- South wall b=8: vertical travertine slabs z 1.6-5.35, low windows between white fins below, black louvre slot a 33.2-33.8, full-height travertine pier a 33.9-38.6.
- Roof about 7.35, two rows of 18 sloping skylights (pitch 1.8, a 2.6-35, b 8.6-15.7 and 16.1-23.2) up to 8.1, 4 large fans in the east band, plant over the south-west block (5.9).
- Inside: lobby z 0 (a 2.6-19, b .65-8), two steps to the ground gallery z .35, stair a 22.8-26 to the east platform z 1.95, stair b 20.4-23.6 to the west gallery z 3.55 (a .5-15.5), void a 15.5-26, luminous ceiling between white beams, about 34 original abstract pictures, invented exhibition title, ticket desk, bookshop.
- Link 36633: roof 5.35-5.95, main part a 49.6-59.6, b .1-20.3; street strip a 38.65-65.8, b 20.3-24.9; planted court a 38.65-49.5, b 8.6-20.3; small court a 59.6-64.3, b 3.1-14.7.
- Pergola 43568, map ring: (-621.9,55.6) (-627.5,39.2) (-635,40.7) (-679.4,49.8) (-674.8,69.1) (-674.3,71) (-624.4,59.2) (-622.8,59) (-620.9,58.6) (-621,58.3); roof strips at z 4.3 on the west, north, north-east and along the south to the hall, white trellis grid 1.87 m between them, small roof (-670..-662, 55..59).

After that: strict review by day and night, far versions near 8k triangles, no flicker, packs under 5 MB.
