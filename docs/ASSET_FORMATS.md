# Balagan on Kaplan - asset contracts

Original open-world browser game (WebGL2 / three.js r180, Rapier physics). Real street geometry of
Kaplan-Habima, Tel Aviv; characters, vehicles, music and art are ORIGINAL.
Restaurants and shops carry their real names and marks (`game/data/brands.js`, `assets/tex/brands.webp`) on their real fronts (open place data, `game/assets/city/places.json`, wish of the owner); where nothing is known the name is invented. Real marks only through the table with its switch; no real weapon brands, no copies of other games' assets, no real people.

Target: runs in a browser on an ordinary laptop. Total download of all assets must stay under ~55 MB.
The hosting page serves only: .html .js .css .json .webp .png .jpg .mp3 .wav .woff2 .txt (NOT .bin / .glb).

## Conventions
* metres, three.js space: Y up, right-handed. Characters and vehicles face **+Z**; their right side is **-X**.
* Origin: characters = ground point between the feet. Vehicles = ground plane, x=0 centre line, z=0 midway between axles.
* Pack container (`*.pack.json`): `{"format":"balagan-pack-1","meta":{...},"buffers":{"name":{"dtype":"f32|i16|u16|i8|u8|u32","shape":[..],"b64":"..."}}}`
  little-endian raw data, base64. Python helper: `tools/pack.py` (`write_pack(path, meta, {name: ndarray})`, `read_pack(path)`).
* Build scripts live in `tools/<topic>/`, are deterministic (fixed seeds), and can rebuild the assets from scratch.
  Big downloaded sources stay out of the repo (scratch folder), scripts say where they come from + licence.

## Characters -> game/assets/chars/
Source: Microsoft Rocketbox (MIT). Reduced skeleton, 23 bones, this order (parents first):
root, pelvis, spine, spine1, spine2, neck, head, clavL, armL, foreL, handL, clavR, armR, foreR, handR,
thighL, calfL, footL, toeL, thighR, calfR, footR, toeR
* `clips.pack.json` meta: `bones`, `parents`, `clips:[{name,sex:'m'|'f'|'a',start,frames,fps,loop,speed}]`;
  buffers `rot` i16 [F,23,4] local quaternions xyzw/32767, `pos` i16 [F,3] pelvis offset from rest, in mm (scaled for a 1.78 m body).
  Walk/run clips are in place, `speed` = natural ground speed in m/s. Looping clips loop seamlessly.
* `av_<id>.pack.json` meta: `id,sex,height,restT:[23][3],restR:[23][4]` (local rest transforms, same bone axes as the clips),
  `lods:[{v,t}]`; buffers per LOD i: `p<i>` i16x3 mm, `n<i>` i8x3, `uv<i>` u16x2 (/65535, v up = three.js convention with flipY=false documented in meta.uvFlip),
  `ji<i>` u8x4, `jw<i>` u8x4 (sum 255), `ix<i>` u16. LOD0 about 3-5k tris, LOD1 about 1-1.5k, LOD2 about 400-500.
* `av_<id>.webp` 1024x512 RGBA atlas: left half body, right half head/hair/extras. Alpha: <0.35 = cut out (hair cards),
  0.5..1.0 = clothing tint mask (0.5 = fully recolourable cloth, 1.0 = never recolour: skin, hair, shoes).
* `hero.pack.json` + `hero_*.webp`: the stand-in player, high detail with normal maps.

## Vehicles -> game/assets/vehicles/
* `vehicles.pack.json` meta.types.<type>: `{len,wid,hei,wheelbase,mass,topKmh,class,
   wheels:[{x,y,z,r,w,steer,drive}], seats:[{x,y,z}] (hip points, driver first), doors:[{x,y,z,side}] (stand-here points),
   headlights:[[x,y,z]..], taillights:[..], exhaust:[x,y,z], sirens:[..], cam:{dist,height},
   meshes:{body,glass,wheel,doorL,doorR,lod} -> {v0,v,i0,i, pivot?}}`
  buffers: `p` i16x3 mm, `n` i8x3, `uv` u16x2, `m` u8 material id, `ix` u32 (indices are relative to each mesh's v0).
* Material ids: 0 paint (per-instance colour) 1 paint2 (secondary colour) 2 dark plastic 3 chrome 4 rubber 5 headlight 6 taillight
  7 indicator 8 siren red 9 siren blue 10 interior 11 decal (sample `veh_decals.webp` with uv) 12 bare metal 13 seat fabric 14 white plastic 15 glass (opaque, used in lod)
* `body` contains everything opaque except wheels and front doors; `lod` is one merged low-poly mesh including wheels and opaque glass.

## Textures -> game/assets/tex/
* `facade_c.webp`, `facade_n.webp`, `facade_m.webp`: 4096x4096, 8x8 grid of 512 px tiles, tile index = row*8+col from top-left.
  A tile = one window bay, 3.2 m wide x 3.2 m high, neighbours must join seamlessly left/right and up/down for the same style.
  c = albedo with ambient occlusion and dirt baked in (no directional light). n = R,G tangent normal (OpenGL, +Y up), B roughness.
  m = R glass mask, G wall-paint mask (multiplied by the building's colour; albedo there is near-white), B window-light mask (what glows at night).
  `facade.json` describes every tile: `{i,name,style,kind}`.
* `mat_c.webp`, `mat_n.webp`: 4096x2048, 8x4 grid of 512 px *tileable* materials, same channel meaning (n.B roughness). `mat.json`: `{i,name,metres}`.
* `leaves.webp` 2048x2048 RGBA leaf-cluster cards + `leaves.json` rectangles.

## Audio -> game/assets/audio/
mp3 only, `audio.json` index `{name:{file,loop,gain,kind}}`. All original / synthesised.
