# Fronts from recipes (game/js/world/places.js)

Every shop of a street has a front of its own since 31 Dec 2026: a real place gets the one its recipe describes, every other shop one of 23 kinds that suits its trade.
Owner of the code: look. Owners of the recipes: the makers of `docs/orders/real.md` (gabirol, dizengoff, east).

## The parts
| File | What |
|---|---|
| `game/data/places/index.js` | finds a recipe by the names of a business (same normalising as the brands); `at:[x, y]` or `[x, y, r]` in map metres limits it to one branch |
| `game/data/places/look.js gabirol.js dizengoff.js east.js` | recipes of real places, one object `key:{ ... }` each. Source, date and how sure (`src seen sure`) belong to every one |
| `game/data/places/kinds.js` | `KIND` = 23 functions that write a recipe for a width and a height, `BY` = which kinds a trade likes, `AGE` = what suits the house more |
| `game/js/world/places.js` | words of a recipe (list at the top of the file), `front(name)` = the recipe fitted to its place, `part(name)` = its geometry in two levels, `dress()` = boards, letters, awnings and the far version, made in the worker |

## How it works
- One front = one part of the facade kit that is computed when a house near the camera is dressed: `facades.extra(name)` knows the name, `need()` makes its two levels one per step when a house is baked. No file, no draw call of its own; the arrays of streets left behind are thrown away (about 400 levels are kept).
- The name says everything, so worker and page compute the same without sending anything: `shop_pl_<key>_<trade>__<W cm>_<H cm>_<D dm>` and `shop_k_<kind>_<trade>_<number>[x<colour of the chain>]_<W>_<H>_<D>`. D = depth of the painted room: 26, 13 or 3 when the house is too thin.
- `buildings.fronts()` gives every shop one front over all its bays. Order: real places, the `side` of a corner place on the other street (an invented shop there makes room, a real one stays), then the kinds; a kind is never the same as that of the last shops beside it.
- `buildings.roomy()` and `allot()` give a real place as many bays as its recipe is wide (`w`): first from invented shops beside it, then from a doubtful business, which moves to another front of the house.
- Fitting (`fit`): positions stretch with the width, doors keep theirs, what stood close to a door stays close. Heights above 1.1 m shrink when the ground floor is lower than the recipe.
- Rooms: `FRONT[name]` in `rooms/plan.js` answers for these names too (doors, panes, frames, `walls` = solid pieces, `free` = open front without a leaf). A front without a door has no room behind it, only the painted one.
- The painted room behind the panes follows the trade (`STAGE`): kitchen counter, cafe, bar, clothes, mirrors and chairs of a hairdresser, washing machines, gym, desks, pictures, crates, shelves. The real room takes its place when it is there (`facades.mask`).
- A door never opens behind a tree, a lamp or a container of the map: `standing()` knows them while the houses are made, `behind()` asks, and an ordinary front is tried up to nine ways round (`u.v`, on the page `B.vary`). Things of the next quarter are not known there: such shops stand in `TURN` (`kinds.js`), `walk.mjs` names them. Recipes of real places are never turned.
- Tables, chairs, parasols, heaters, menu boards and planters of `out` are laid by `dining.laid()`: people sit there. Everything else of `out` is geometry of the front.
- Signs: `sign` left out = the board the business has anyway (chain or sheet of logos). An ordinary front shows the mark of a chain, the invented board of an invented shop, or the plain name of a real shop in the way the kind has (light box, letters on the wall, painted board, neon ...).
- Joints of tiles, boards, mosaic and ribbed metal are drawn by the shader of the facades (layers 210-216), 64+i = texture i of the city in any colour.

## Look at it
`node tools/places/draw.mjs out.png gdb miznonkg@9.4 steel:cafe` draws fronts in two seconds without a browser (`*` = every recipe, nothing = all kinds, `-far` = the level for the distance): the way to work on a recipe. Signs are bars instead of letters there.
`node tools/rooms/walk.mjs` walks through every door without a browser (`-all` also invented shops, `-near=-425,150,60` only the quarters around a point of the map: five seconds, `-v` + number of a shop: what stands in the way). In the game: `game.buildings.units.filter(q => q.u.own)`, `game.facades.own`.
