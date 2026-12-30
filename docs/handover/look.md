# Trees, light, ground marks (helper `look`)

## Plants: from leaf to picture
1. `tools/textures/plants.py` (Blender's `bpy`) models twigs leaf by leaf and renders each as a picture card: `_a`, `_b` ordinary twigs, `_c` long thin shoots for the edge of the crown, `_m` whole bough for the middle distance; colour, mean normal, cover. One name re-renders one species: `TEX_WORK=<dir> python plants.py ficus`.
2. `leaves_pack.py` puts all cards into one atlas (`game/assets/tex/leaves.webp`, normals in `leaves_n.webp`). `LEAF` = measured mean colour of a leaf per species (linear): change the green here, not in the shader.
3. `trees.mjs` (node, 4 s) grows every plant of `SPECIES`: stems, limbs, twigs, cards on the outer shell, dark core, and writes `trees.pack.json`. Run it after every change of the atlas. `tree` and `shrub` hold the budgets of the levels: W0/S near, W1/M middle, K dark core, L large boughs that only throw shadows. `std` = single stem in a pot.
4. `game/js/world/plants.js` draws all kinds with one instanced call per level (near, middle, far, the same for shrubs), vertices are pulled from one data texture. The far picture of each plant is taken at start from the near model, so near and far have the same shape and light. Levels change card by card, nothing pops.

Light in a crown: every plant carries a field "how much leaf lies between here and there" along the sun and along the sky; `leafLight()` turns it into lit share, light through leaves and depth of shade. `ambient()` holds sky, ground, lamps from below. It was set against path traced pictures of the same plants under the same sun, so change numbers only with such a comparison.

Plants in landmarks: `meta.trees` of a landmark pack = `[x, y, z, species name or map kind, size, turn, indoors]`, metres from the origin of the pack. `furn_sarona.grown()` writes them (pots, planters, beds). Species for pots: `pot_ball`, `pot_tree`, `pot_bush`, `pot_flow`. `indoors = 1` takes the light of the room instead of sun and sky.

## Road marks (`ground.js`, `marks()`, `arrows()`)
Kinds: 0 line, 1 dashed, 2 double, 3 stop line, 4 zebra, 5 yellow, 6 cycle crossing, 7 yellow dashed, 8/9 arrow white/yellow. Wear and pattern fade with distance, a thin line gets paler instead of thinner than a pixel. Arrow types 0-6 (6 = diamond), +8 = yellow.

## Cost on low
See the report of the step; `R.renderer.info` split by mesh name `tree*` gives calls and triangles of the plants.
