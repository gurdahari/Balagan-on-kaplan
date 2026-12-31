# Handover: signs and shop fronts (`look`, 31 December 2026)

What stands on a front, where it comes from and how to change it. Rules about brands: `docs/orders/brands.md`.

## Where things are

| what | file |
|---|---|
| table of the real brands and known single places: kind of sign, colours, mark, frame, inside | `tools/map/brands.tsv` -> `game/data/brands.js` (`today`; never edit the .js by hand) |
| marks | `tools/map/logos/*` -> `game/assets/tex/brands.webp` + `brands.json`; one cell per mark: colours, and in alpha the distance to the edge (`tools/signs/mark.py`, .5 = edge, 6 px margin) |
| drawing of signs | `game/js/world/signs.js` |
| which shop gets which front, where the board hangs | `game/js/world/buildings.js`: `fronts()`, `shopSigns()`, `around()`; fronts from recipes and the 23 ordinary kinds: `docs/handover/places.md` (`INSIDE`, `BRANDED` = only where such a front has no room) |
| fronts of the kit | `tools/facades/kit_door.py`: `shop_glass_a` things for the house, `_b` clothes, `_f` food over a counter, `_m` white shelves (market, pharmacy, phones), `shop_wood` small cafe |
| opening hours, notices, large words on the glass | `game/data/windows.js`; the hours come from `HOURS` in `data/rooms.js`, so the sticker and the door agree |
| logo files without a browser | `tools/signs/svg.py` (`draw(file, width, {'': colour})`) |

## How a sign is made

`look(u)` gives the row of the table for a shop `u = { he, en, real }` or null. With a row `Signs.brand()` draws it, without one `Signs.shop()` picks board, font and kind of sign by the number of the shop, as before. `BRANDS.real = false` switches every brand to its invented name (`plain`) and to the old way of drawing.

Kinds of sign (`sign`): `box` light box (the ground shines at night, frame of aluminium), `letters` single raised letters that shine, `halo` dark letters with light behind, `panel` painted board with lamps, `neon`, `awning` cloth in the colour of the board with the mark on its edge, `glass` only film on the window. Optional fields: `font`, `cloth` (awning besides the board), `stripes`, `h` (height of the board, normal .95 m), `blade` (small box across the pavement with the symbol), `mono` (mark of one colour, takes `ink`), `sub` (mark is only the symbol, `word` stands beside it).

A board of a brand may reach .5 m over the ceiling of the ground floor when no balcony is above it. A shop at the corner of a house has its sign on both walls (`around()`), if the second wall is free.

## Names on houses, works of art, own fronts (31 December)

* `game/data/wallsigns.js` (`WALLS`): names of houses along the edge of the roof: London Ministore (both streets), Beit Sokolov, Beit Lessin, ZOA house, Cinema Hotel. Key = municipal number of the building.
* `game/js/world/sculptures.js`: works of art that everybody knows, at their point of the map (`REAL`); so far the fountain of Yaacov Agam on Dizengoff Square. The other points of the kind `artwork` get an abstract sculpture.
* `game/data/fronts.js`: since 31 December only lines with `seen=<date>` count (somebody compared them with a picture). The other lines were written from memory: their shops carry their plain name until a logo sheet or a recipe has them.
* Real colours for about 95 of them could come from the shops' own pages, but the network settings of these sessions refuse the hosts (31 December, 403 from the proxy). List of street, number, name, trade, host: `tools/signs/own_pages.tsv`. With access: front page, `theme-color`, logo, then one line in `fronts.js` with "seen".

## Readable from far, calm in motion (31 December)

* Letters and marks (outdoors) on low and medium are not part of the small picture of the world: `Renderer.over()` draws them afterwards on the finished picture at its full size (layer 5, `Q.crisp`). The shader looks up the depth of the world itself (`seen()`), and `GRADE` in `shared.js` gives them the same exposure and colours as the rest. So signs stay sharp however small `adapt()` makes the picture. On high and ultra they are drawn with the world as before.
* `grow()` (called after everything on a board has been written): the farther away, the larger the name, until it fills the board (up to 1.7 times); a line much smaller than the largest one fades out below about 4 pixels. Per letter 4 numbers `iG`: place on the board, how much it may grow (0 = small line), height in metres. `text()`, `rect()`, `logo()` write 20 numbers per letter, boards 16.
* Small letters: nine points of the pixel in a finer mipmap = the true cover of the pixel. Print on the glass disappears below about 2 pixels instead of making specks.

Measured on McDonald's in the London Ministore, slow walk from 27 m, low, 960 x 540: change from frame to frame 6.1 -> 1.4 of 255 by day, 6.6 -> 1.9 at night; pixels that jump by more than 25: 5.6 % -> 0.4 %. The name can be read at 45 m.

Everything is instances: boards are one draw call per quarter, letters and marks together another one (style + 16 = mark, read from the second atlas in the same shader), the small print on the glass a third that is only drawn in the quarters around the player.

For other files: `new Signs()` then `.board()`, `.text()`, `.logo(P, id, u, v, H, max, style, tint)`, `.rect()`, `.build(room)`; `room = 1` for letters under the lamps of a building.
