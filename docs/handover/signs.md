# Handover: signs and shop fronts (`look`, 30 December 2026)

What stands on a front, where it comes from and how to change it. Rules about brands: `docs/orders/brands.md`.

## Where things are

| what | file |
|---|---|
| table of the real brands and known single places: kind of sign, colours, mark, frame, inside | `tools/map/brands.tsv` -> `game/data/brands.js` (`today`; never edit the .js by hand) |
| marks | `tools/map/logos/*` -> `game/assets/tex/brands.webp` + `brands.json`; one cell per mark: colours, and in alpha the distance to the edge (`tools/signs/mark.py`, .5 = edge, 6 px margin) |
| drawing of signs | `game/js/world/signs.js` |
| which shop gets which front of glass, where the board hangs | `game/js/world/buildings.js`: `INSIDE`, `BRANDED`, `shopSigns()`, `around()` |
| fronts of the kit | `tools/facades/kit_door.py`: `shop_glass_a` things for the house, `_b` clothes, `_f` food over a counter, `_m` white shelves (market, pharmacy, phones), `shop_wood` small cafe |
| opening hours, notices, large words on the glass | `game/data/windows.js`; the hours come from `HOURS` in `data/rooms.js`, so the sticker and the door agree |
| logo files without a browser | `tools/signs/svg.py` (`draw(file, width, {'': colour})`) |

## How a sign is made

`look(u)` gives the row of the table for a shop `u = { he, en, real }` or null. With a row `Signs.brand()` draws it, without one `Signs.shop()` picks board, font and kind of sign by the number of the shop, as before. `BRANDS.real = false` switches every brand to its invented name (`plain`) and to the old way of drawing.

Kinds of sign (`sign`): `box` light box (the ground shines at night, frame of aluminium), `letters` single raised letters that shine, `halo` dark letters with light behind, `panel` painted board with lamps, `neon`, `awning` cloth in the colour of the board with the mark on its edge, `glass` only film on the window. Optional fields: `font`, `cloth` (awning besides the board), `stripes`, `h` (height of the board, normal .95 m), `blade` (small box across the pavement with the symbol), `mono` (mark of one colour, takes `ink`), `sub` (mark is only the symbol, `word` stands beside it).

A board of a brand may reach .5 m over the ceiling of the ground floor when no balcony is above it. A shop at the corner of a house has its sign on both walls (`around()`), if the second wall is free.

Everything is instances: boards are one draw call per quarter, letters and marks together another one (style + 16 = mark, read from the second atlas in the same shader), the small print on the glass a third that is only drawn in the quarters around the player.

For other files: `new Signs()` then `.board()`, `.text()`, `.logo(P, id, u, v, H, max, style, tint)`, `.rect()`, `.build(room)`; `room = 1` for letters under the lamps of a building.
