# Handover: rooms (`g.rooms`), 30 Dec 2026, 13:36 UTC
How it works, tools, tests and all kinds: `docs/ROOMS.md`.

**Done**: 976 of the 1,080 real businesses have a room behind their door (76 stand in landmarks, 28 have no free front, most of them around Dizengoff Center). `node tools/rooms/walk.mjs` (no browser, real walls, trees, posts and tables): 976 of 976 in and out. Every shop at the level of its pavement, doorsteps, things of the street moved out of the lanes (`rooms/lanes.js`), other layouts tried until everything can be reached, cooks with aprons, an error closes only its own shop, closed fronts answer with a sentence, deeds of a room in the wheel.

**In the running game** (`tools/test/scripts/shopdoors.js`): 405 of 976 tried before the pause, 404 good. Bad: 226873 falafel, stuck inside at 1.0 -1.2 on the way to 1.1 -3.4 (passes without a browser, so probably a customer stands in the narrow way). State and runner: `$S/agents/rooms/doors.json`, `alldoors.sh` (goes on where it stopped).

**Open**: the other 571 doors in the browser; budget at low measured once more (one bakery with 11 people: 174 calls, 367 k triangles for the whole picture); street in the shade looks dark beside the lit shops at noon.

**Next step** (order of the coordinator): work at a desk, then the kind "class". Plan: `door_office` fronts (360 office houses have one) get a gate and a lobby room like a shop (sliding leaves = `uDoor.w` in `mat.js`); lift = cabin inside the room, doors close, the floor is built meanwhile, player and camera are moved with the same place in the cabin of the new floor, so no black screen; floor with its window side at z = 0; rows from `game/data/citylogic.js` (branch work/minds: WORK, FIRMS, FLOORS, `floorsOf`). `reach.ask()` is the list of floors.
