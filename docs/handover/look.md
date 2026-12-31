# Trees, light, ground marks (helper `look`)

## Picture on low and medium (`renderer.js`, `mTaa`)
The world is drawn at .72 / .9 of the size, every frame shifted by a part of a pixel (`shift()`, Halton row, `V.uJit`), and gathered in `hist` at full size: smooth edges, no specks along frames and boards, no flicker, for about the price of the old edge smoothing (some 24 reads per pixel instead of 17). Where a point was before comes from its depth; within 14 m also the same place on the screen is tried (hero, own car), the better one wins. What does not fit the colours around it is cut (box 1.15 times the spread, 2.2 when nothing moves). `uN` = how many frames count (12, 4 in rain). A cut (`R.first`) starts anew.
Test pictures (`game.shot`, `game.see`) draw 5 frames (`R.stills`), so they take about three times as long as before. High and ultra keep MSAA.
Walk of 14 frames, low: change from frame to frame 8.2 -> 3.4 of 255 by day, 6.0 -> 2.5 at night.
Not checked: real graphics cards, rain in motion, long drives at 20 frames per second.

## Plants: from leaf to picture
1. `tools/textures/plants.py` (Blender's `bpy`) models twigs leaf by leaf and renders each as a picture card: `_a`, `_b` ordinary twigs, `_c` long thin shoots for the edge of the crown, `_m` whole bough for the middle distance; colour, mean normal, cover. One name re-renders one species: `TEX_WORK=<dir> python plants.py ficus`.
2. `leaves_pack.py` puts all cards into one atlas (`game/assets/tex/leaves.webp`, normals in `leaves_n.webp`). `LEAF` = measured mean colour of a leaf per species (linear): change the green here, not in the shader.
3. `trees.mjs` (node, 4 s) grows every plant of `SPECIES`: stems, limbs, twigs, cards on the outer shell, dark core, and writes `trees.pack.json`. Run it after every change of the atlas. `tree` and `shrub` hold the budgets of the levels: W0/S near, W1/M middle, K dark core, L large boughs that only throw shadows. `std` = single stem in a pot.
4. `game/js/world/plants.js` draws all kinds with one instanced call per level (near, middle, far, the same for shrubs), vertices are pulled from one data texture. The far picture of each plant is taken at start from the near model, so near and far have the same shape and light. Levels change card by card, nothing pops.

Light in a crown: every plant carries a field "how much leaf lies between here and there" along the sun and along the sky; `leafLight()` turns it into lit share, light through leaves and depth of shade. `ambient()` holds sky, ground, lamps from below. It was set against path traced pictures of the same plants under the same sun, so change numbers only with such a comparison. Ficus, 10:30, mean colour of the crown in the picture: sunny side 67,74,46 (path traced 69,76,43), shady side 58,64,41 (48,56,32). On top of that `FIT` = 2.5 lifts the light that comes from sunlit ground, because walls get far too much of it (`shared.js`); set it back to 1 together with the light step.

Leaf cards seen edge-on turn around their twig towards the eye (`face()` in plants.js), otherwise crowns fill with flat strokes. `LOD` = metres of the near level per preset, middle up to 4.6 times that, then the far picture. At night crowns get the glow of the city from above and the lamps from below (`ambient()`).

Plants in landmarks: `meta.trees` of a landmark pack = `[x, y, z, species name or map kind, size, turn, indoors]`, metres from the origin of the pack. `furn_sarona.grown()` writes them (pots, planters, beds). Species for pots: `pot_ball`, `pot_tree`, `pot_bush`, `pot_flow`. `indoors = 1` takes the light of the room instead of sun and sky.

## Road marks (`ground.js`, `marks()`, `arrows()`)
Kinds: 0 line, 1 dashed, 2 double, 3 stop line, 4 zebra, 5 yellow, 6 cycle crossing, 7 yellow dashed, 8/9 arrow white/yellow. Wear and pattern fade with distance, a thin line gets paler instead of thinner than a pixel. Arrow types 0-6 (6 = diamond), +8 = yellow.

## Stairwells in `facades.js`
Layer codes 207/208 (bar and pane of `stair_glass`) and 41/209 (bar and dark back of the far `brise_soleil`): bar and background melt into one tone where the bar gets narrower than a pixel. The same trick fits window frames and other thin parts.

## Open, in this order
1. Light: the bounce from the ground in `shared.js` (`vec3 bounce=...`) ignores the height of the sun (plants already use `min(uSun.y*1.4,1.)`) and is about twice too strong, the sky light counts the lower half of the sphere too: walls in the shade are flat, and warm in the late afternoon; white walls burn out at noon in high; shade in Sarona at 17 h is too dark.
2. Ground: bare brown soil in medians and corner beds (corner of Ibn Gabirol and Kaplan), grass is a flat carpet, stone paving without dirt at the edges.
3. Rain on low and medium: short streaks are averaged; `sky.js` sets `R.rain`, so fewer frames count when it rains. Look at it in motion.
4. Walls at two metres.

## Cost on low
Plants, picture and shadows together, low, 10:00: 7 to 10 calls and 41,000 (Habima) to 139,000 triangles (Sarona garden); Kaplan 64,000, Ibn Gabirol 85,000. Levels change without a jump: picture steps of 0.75 m from 14 to 21 m and of 3 m from 63 to 87 m differ evenly (3.6 to 5.7 of 255).
