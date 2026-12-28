# Event kit (rally on Kaplan)

File `game/assets/event/event.pack.json`, built by `python tools/event/build.py` (numpy, shapely, mapbox_earcut). Same container as `docs/LANDMARKS.md`, but a set of ITEMS that the game places many times.

* `meta.unit` = 0.005: positions `p` (i16) are in half centimetres. Origin of an item = its middle on the ground (stage: middle of the deck), front = +Z, +X = right as seen by the audience, metres. `ix` is u16, relative to the part's `v0`.
* `meta.items[name]` = `{box:[x0,y0,z0,x1,y1,z1], lods:[{far, parts:[{kind,v0,v,i0,i,name?,aspect?}]}], col:[{c,h,yaw?,pitch?}], spots:[{kind,x,y,z,yaw,role?}], lights:[{p,d,kind,col,cone}], screens:[{name,c,yaw,w,h}], tris}`. Draw the first level whose `far` is larger than the distance.
* Kinds `world`, `plain`, `glow`, `glass` as for landmarks (draw them double-sided: thin bars are flat bands on the farther levels). `world` is mapped in world space: only used in things that do not move.
* `screen` (LED wall) and `print` (cloth, board): uv in buffer `f` (i16x2, 16384 = 1, v = 0 at the bottom, readable from the front), `aspect` = width / height, one part per surface; `f` only covers these parts, they come first in the buffers. Flags of one item share one part `flag`.
* `col`: boxes, half sizes `h`, turned by `yaw` and then `pitch` (three.js Euler `(pitch, yaw, 0, 'YXZ')`; positive pitch = the +Z end goes down). Boxes with `pitch` are the ramps of stairs and their railings. `Phys.box` only knows yaw today, so pitch has to be added there.
* `lights`: `p` lens, `d` unit direction at rest, `col` 0..1, `cone` = full angle in degrees, kinds `beam`, `wash`, `flood`, `work`, `blinder`, `lamp`.
* `spots`: `speaker`, `host`, `interpreter`, `band` (role drums/keys/voice/guitar), `guard`, `photographer`, `guest`. yaw 0 looks towards +Z.

Surfaces of `stage_a`: screen `main` 9 x 4.5 m; prints `skirt` 14 x 1.55, `header` 8 x .8, `wingL`, `wingR` 2.5 x 2.5, `lectern`.

Look at it: `W=1000 H=600 PAGE=ev/event.html node tools/event/view/view.mjs 8792 'manual&q=high'`, then
`curl localhost:8792/js -d "(async()=>{const g=window.game;await g.start(g);g.ev.put('stage_a',0,0,0,0,0,{beams:1})})()"` and `curl 'localhost:8792/shot?out=/abs/a.jpg&cam=4,1.7,26,0,4,0,52,15,clear'`. `put(name,x,y,z,yaw,level,{beams,col,spots})`; stop with `/quit`. Judge in the high preset: low and medium use FXAA, which bites thin bars.
