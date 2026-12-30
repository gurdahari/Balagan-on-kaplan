# GTA TEL AVIV (until 29 Dec 2026: BALAGAN ON KAPLAN / בלגן בקפלן): plan and state

This file is the hand-over for whoever continues (a new session, another person). Notes of every part are in `docs/handover/`.
Game in the browser: https://claude.ai/artifact/WS1YT7YD42AhkMj7F3pAWT (artifact slug `ee56f316-5f86-4add-bdaa-c2f4f40d1ba8`, title "GTA TEL AVIV"). The owner wants it open to everybody: only the owner can switch that on (Share menu of the page, "Anyone with the link").

Open link to send to anybody: https://gurdahari.github.io/gta-tel-aviv/ . It is served by GitHub Pages from the main branch of the separate repository `gurdahari/gta-tel-aviv`, which holds only the finished page (this repository stays private). The owner opened it on 29 Dec 2026 (public repository, Pages from branch main); it was played through the link that day, on a computer and on an emulated phone, without errors. Whatever is pushed to its main branch is public within a minute or two. **Closed again for now by the owner's wish the same day:** main holds only a "closed for now" page (commit 199a986), the game is in the commit before it (7a15424). Do not open it again without being asked. To open: `site.sh` into the clone, test, commit, push; the repository has to be public for Pages on a free account (only the owner can change that). To update it: `tools/publish/site.sh <clone of gta-tel-aviv>`, test it under `/gta-tel-aviv/`, commit and push there. Words and picture for shared links, icon and home-screen file are in `tools/publish/site/`.
The name was chosen by the owner on 29 Dec 2026. GTA is a trademark of Take-Two Interactive, so the home screen, `CREDITS.md` and the films say "unofficial fan game"; no logo, lettering, character, map or music of the real series may be used. The name stands in `game/data/text.js` (`title`, `fan`) and `game/index.html`.

## State on 30 Dec 2026
Twenty-one helpers work side by side, see `docs/TEAM.md` (parts, branches, shared brief, how to go on after a stop). `main` = joined and tested version; the public page stays closed until the owner asks; the artifact is shared with invited people only.
**New wishes of the owner today:** a map of everything typical for Tel Aviv and every possible interaction (city groups, good-natured stereotypes, Pilates, foreign workers, Arabs, politics such as giant banners); buildings that take damage; the hero's home with television and politics; the Ayalon; better motorbikes, bicycles with locks, thieves; restaurants with booking, sitting, ordering; everything up to date for 2026; thousands of sentences and whole dialogues of random people as one reads them in the city's groups; lots of random scenes (quarrels, somebody stood up by somebody); **chains of events that arise by themselves, so that the space of situations grows without being written in the code**.
**Voices:** the owner listened to ZONOS3-Mini (rejected) and ElevenLabs v4 (approved, "excellent"), paid for the Starter plan. The key is a network secret of the cloud environment "GTA Tel Aviv" for `api.elevenlabs.io`: never print, store or ask for it. `eleven_v4` costs 0.4 credits per character, Turbo half; tools in `tools/audio/speech/`, purse with a hard limit. No political names in recorded voices (use policy of the service), signs only.
**Loads of places one can enter** (owner, 30 Dec): every real shop front, then stairs, flats, roofs, shelters, stations (helper `rooms`).
**Larger map: the owner said yes on 30 Dec 2026 to the sea strip**, as soon as the loading by quarter works (helpers `city`, `speed`, `sea`); south and Jaffa afterwards, ask first. Numbers: now 3.75 km2 and 3,541 municipal buildings. Sea strip Hilton to Charles Clore 5.8 km2 / 5,206; Florentin, Levinsky, Neve Sha'anan 4.4 / 6,968; Jaffa 2.9 / 3,448; Ayalon south to La Guardia 1.0 / 1,338; Ayalon north 1.8 / 993. Condition: loading by quarter. Order proposed: Ayalon inside the present map, loading by quarter, sea strip, south, Jaffa.

## Older state (28 Dec 2026), parts of it are done since
Everything is in this repo (private, github.com/gurdahari/Balagan-on-kaplan); the playable version is in the artifact (see its latest version there). The artifact may be shared with friends by link, and everybody who opens it can read all its files: never put the source backup or other private files into it. Its owner shares it from the page's Share menu; a shared artifact needs `shared_live` on every update.
**Built area: x -1190..1040, north -610..1070.**
| Part | State | Next step | Notes |
|---|---|---|---|
| Restaurants and shops | real names on the fronts of the built area (`tools/map/places.py` -> `places.json`), matching windows, terraces with tables, parasols and seated guests who eat, talk, flee and shout | player sits down and orders, waiters, icons on the map, arcades of Ibn Gabirol | `game/js/world/dining.js`, `signs.js`, `game/data/shops.js` |
| Wreckage | tables, chairs, parasols, planters, mopeds fly, a car is never held or flipped by them | bent lamp posts, broken shop windows | `game/js/fx/breakables.js` |
| Traffic | lanes that do not lie on asphalt are closed at start (322 of 1,502) | repair them in the city rebuild | `cars.js` `lanes()` |
| Street sound, radio | ambience by hour, terraces, nearby engines, horns, 5 radio stations (key R), lines spoken where the computer has a Hebrew voice | recorded Hebrew voices, crowd, the rest of the plan | `scape.js`, `radio.js`, handover/sound_system.md |
| Films | `node tools/test/film.mjs <scene.js> <out>` records a scripted scene with its sound; music is muted there and is added in the edit | - | first film: `tools/test/film/0_habima ... 7_lights.js`, second: `a_market ... h_2026.js`, edit: `tools/test/scripts/edit2.py` |
| Driving | gas + turn is sharp now (90 degrees in about 1.6 s at 75 km/h), two-wheelers keep the front wheel down | motorbike above 90 km/h still turns wide, lean up to 55 degrees is a bit much | `tools/test/scripts/pad.js` |
| **Protest evening** | plays: home and pause menu "מוצ״ש בקפלן 2026 / 2023", 15,800 people (low), 35,000 (high, counted), 50,000 planned (ultra) in the street, chants, applause, jumping, phone lights, flags and signs of each era, stage with speakers, LED walls, beams, police barriers and patrol cars at the closed streets, officers, ambulance, sellers, news crews; "סיום ההפגנה" opens the street again; a scare makes the people near it run and come back; the player chants, claps, jumps, lifts a light or a flag, heckles (keys 1-6) and can carry the street along; rings of drummers with a megaphone leader | car driving into the crowd, police reaction, arriving on foot from Habima, march and end of the evening, counter rally, speed on weak computers | `game/js/crowd/` (`crowd.js`, `far.js`, `atlas.js`, `banners.js`, `rally.js` = stage and programme, `edge.js` = what stands around, `join.js` = the player's own actions), texts `game/data/rally.js`, `slogans.js`, `press.js` |
| Characters | 339 clips: protest motions 1-19 and 29 and 55 melee motions are in the pack, never tried in the running game | protest 20-28 and 30 (`clips_street.py`), combat A, D-H, throws, hero rebuild, look at 33 rebuilt avatars in `tools/characters/next_avatars/` | handover/characters.md |
| Vehicles | 20 types with helicopter and pickup | trains into the pack, shopping cart, falafel truck | handover/vehicles.md |
| Things (weapons, bottles) | 25 of 160 | the other 135 | handover/things.md |
| Event kit | big stage; barriers and seller stands are built in `edge.js`, screen masts in `rally.js` | second stage (counter rally), light mast, generator, then the second list | handover/event_kit.md |
| City map | unchanged; corrections collected in `tools/map/fixes.py`; ground traces of Kaplan, Habima, Sarona finished | plug in heights, Habima cuts, traces, rebuild, then `dna.py pack` | handover/city_build.md, trace_kaplan.md |
| Facades | night windows in, medium works | Kaplan budget 60 draw calls / 250k triangles, holes behind shop doors, high and ultra | handover/facade_system.md, facade_kit.md |
| **Life indoors** | Azrieli mall, Sarona market and garden shops, Habima theatre and square: moving stairs, lifts, lit rooms, sellers, guards, ushers, guests at tables, strollers with friends, a comedy on the stage; buy food, talk, sit, lift, cash machine (key E); a fight brings the guards | mall at night, roof, the other entrances, rooms of the Sarona garden shops, being beaten down inside | `game/js/world/inside.js`, texts and prices in `game/data/mall.js`, LANDMARKS.md |
| **Phones and tablets** | stick on the left, looking around on the right, buttons, hints that can be tapped; starts in the lowest quality; tried on an emulated phone only | try on real phones (memory, frames per second), protest on a phone | `game/js/ui/touch.js`, end of `game.css` |
| Spiral | built, listed, not looked at in the full game | look | handover/azrieli.md |
| Habima | theatre, square, concert hall outside | pavilion, concert hall inside, `lights` line in nightlights.js | handover/habima.md |
| Sound files | 162, with 28 gun sounds | 91 combat sounds coded, not rendered; Hebrew voices (ZONOS3-Mini) and songs (ACE-Step 1.5) not started; host us.aws.cdn.hf.co is allowed | handover/audio.md |
| Dialogues | `road.js` first draft (177 lines) | files 2-11 and the check script | handover/dialogue.md, DIALOGUE.md |

## What the owner asked for (reply in Hebrew, short, gender-neutral)
- GTA-style open world on the real Kaplan Street / Habima area of Tel Aviv, as realistic as possible, up to date, no commercial use. Their computer is weak and cannot run Unreal, so: WebGL (three.js) in the browser, later also installers for Windows and Mac.
- **Heart of the game: the weekend-evening protests on Kaplan, tens of thousands of NPCs at once.** Two eras: 2023 (against the Netanyahu government) and December 2026 (right-wing rallies against the Eisenkot government). Crowd mix differs per rally, plus people in between.
- Everything GTA has: every action possible on everything, with a reaction; complete combat (fists, any object, guns, movement physics); fun varied missions; real events and speeches (spoken by invented characters); police that look Israeli; security guards; news crews; real protest stickers and signs in their real design (no incitement); shops and the Azrieli mall open; many buildings enterable; scooters (invented brand instead of a real one), homeless people as real characters, cats, everything that is Tel Aviv.
- NPC brains: talk to people nearby and provoke them, light AI with knowledge per character and political position.
- Loads of crazy Hebrew dialogues and curses, talking when one comes close, curses when something happens, crowd voices, a complete sound system, Israeli Mediterranean pop / English rap on the radio.
- Main player: assets the owner will supply (stand-in hero until then).
- Very high quality in graphics, physics and driving; trees and buildings super realistic, also the other ~6,000 buildings.
- One repo with the game and all build tools, easy to edit.

## Fixed limits
- Original characters, brands, music and art; only the name refers to the GTA series (owner's wish, see top). No real people as characters. No copyrighted songs or voices of real singers; the owner's own music files can be played by the player ("My Radio").
- Politically neutral, both camps equal, no hate slogans, no children, no reward for hurting somebody for an opinion, 7 October with respect and never as gameplay, no memorial or hostage stickers as decoration, rough sleepers and animals never mission targets, no political content on ordinary house fronts. A drawn weapon in a crowd brings panic and police within seconds.
- Aerial photos and street photos are only looked at, never stored in the repo or the game. Municipal layer 925 holds personal data: never request it. Attribution: © OpenStreetMap contributors (ODbL), Overture Maps Foundation, Tel Aviv-Yafo municipality, Microsoft Rocketbox avatars (MIT); full list in `CREDITS.md`.

## Where things are
- `game/` the game (plain ES modules, no build step; run any static server in `game/`). `game/data/` everything that is easy to edit.
- `tools/` generators: `map/` (city from open and municipal data, `build_all.sh`), `characters/`, `vehicles/`, `facades/`, `landmarks`, `audio/`, `publish/` (`stage.sh` makes the web version, `squeeze.py` compresses packs), `test/live.mjs` (test browser with `/shot`, `/js`, `/reload`).
- `docs/` formats and rules (ASSET_FORMATS, TRACE_FORMAT, ATMOSPHERE, INTERACTIONS, LANDMARKS, FACADES, DIALOGUE, SOUND, EVENT_KIT).
- Coordinates: map x east, y north in metres, origin 32.0728 N 34.7862 E; three.js X = x, Y up, Z = -y; vehicles and people look along +Z, +X is their left.

## Order of work
1. **Protest evening** (task 18): runs, see the table above. Done since: the player's own actions (`game/js/crowd/join.js`, keys 1-6: chant, clap, jump, phone light, flag, heckle; enough neighbours joining makes the whole street follow), rings of drummers with a megaphone leader (`crowd.band`), flags in front of the player turn see-through. Next: a car in the crowd, police reaction, the course of the evening (coming from Habima, march, end), the news crew up close, performance.
2. Combat system as motions, sounds and things arrive.
3. City fixes (tower heights, Habima, traces), night look, frame rate on weak computers.
4. Basics: hospital respawn after `wasted`, health in the HUD, hints, police reaction, ambulance.
5. Voices and sound system, radio.
6. Interaction engine, atmosphere, mall and interiors, missions, phone, map, save, NPC brains.
7. Desktop installers (Electron: Windows x64, macOS arm64 + Intel).

## Protest evening: design
**Place** (map coordinates): Kaplan runs along x from -400 (Ibn Gabirol) to +350 (Begin / Azrieli), building lines y 42 and 86. South pavement and cycle path y 42-50, south roadway 50-62, green strip with trees 62-70 (x -120..345), north roadway 64-82, north pavement 78-86. Cross streets at x -418, -243, -135..-109, -12, 178, 350+. Large island x -400..-310, y 60-77. Stage at (349, 62) facing west with the Azrieli towers behind; loudspeaker and screen towers at x 270, 190, 110, 30, -60, -150, -240, -330; police and water cannon at the Begin junction. Remove parked cars in the zone.
**Density** per square metre: 3.2 in the first 40 m, 2.2 to 150 m, 1.6 to 300 m, 1.0 to 500 m, 0.6 to 740 m: about 38,000. Presets as built: low 16k, medium 26k, high 38k, ultra 50k (`SIZE` in `game/data/rally.js`).
**Three tiers:** full `Person` objects within ~4.5 m (promote 4.5, demote 6.5, same look); light agents drawn with `Bodies.push` up to ~25 m (LOD0 < 3.5 m, LOD1 < 8 m, then LOD2, about 600k triangles); pictures beyond (`far.js`), one instanced draw per ~40 m of street. The same tier rule in JS and GLSL. (Built: figures within 13/17/23/28 m by preset, whole persons within about 4 m.)
**Agents** in typed arrays: position, heading, velocity + start time (the shader extrapolates), role, figure, clothes colour, size, seed. `far.js` layout: x y z yaw | vx vz since role | layer size seed lum; tint buffer 8 bytes.
**Flags and signs:** 14 % flags (mostly Israeli in both camps), 8 % signs, 6 % filming; sign sheet 8x8 drawn from `SLOGANS[].look` (`game/data/slogans.js`).
**Programme** by a director: listen, chant on the beat (125 bpm, 0.48 s), applause, boo, jump, sea of phone lights, sing, silence, panic; hash per person decides who joins; reactions travel from the stage as a wave. Same function in GLSL and JS (`PICK` in far.js).
**Light:** light map over the zone (`uEvt`, next to `uLight` in shared.js) for stage, screens, masts, police lights, flares, bonfires; crowd density darkens the ground; beams, smoke, LED screens with live picture. No sun shadow passes at night. Street lamps on Kaplan are white LED: the night picture is too dark and too red now.
**Evening:** start Saturday; people come from Habima from 19:00, full 19:45, speeches 20:00-21:00, march to Begin / Ayalon, bonfires, police clear the road 22:30-00:00 (time runs faster).
**Interfaces promised to the sound system:** `game.crowd.hear = { dir:Float32Array(8), near, all, heat, mode, chant, t0 }`, `game.event = { pa:[{x,y,z,dirx,dirz}], speech }`.

## Known faults and to-do in the code
- Driving: strong grip under gas and automatic easing in held turns are in (`vehicle.js`: `cs`, `ease`, `cut`, `refY`); test script idea: flat pad at height 300 m, 90 degrees from 75 km/h in about 1.6 s. Two-wheelers: front wheel is kept down (`keepDown`).
- `renderer.js` `adapt()` ignores frames over 95 ms, so very slow computers never get a smaller picture: count slow frames in a row instead; add detail levels (shadow cascades, distances, people, cars) below the smallest picture size.
- `nightlights.js` `map()`: add `for (const L of this.g.landmarks?.list || []) for (const q of L.meta.lights || []) put(blob(q.r, q.c), L.x+q.x, L.z+q.z);` before the texture is made (landmark packs carry `meta.lights`).
- `input.js`: `crouch` is ControlLeft (Ctrl+W closes the tab): change to KeyX.
- No handler for `wasted` yet (respawn at the hospital "איכילוב", x 349, z -854).
- Not tested: entering a bus, driving bus/truck, pause and settings screens, gamepad, touch, rain, high and ultra with facades.

## Combat design
Data in `game/data/weapons.js`: kinds fist, melee, throw, gun, spray, tool. LMB use, RMB hold = aim / arc / guard, Space while aiming = roll, E pick up or grab, wheel and digits = weapon, Tab = wheel, R reload (radio in the car), X crouch, Q cover, G talk or drop. Melee sweeps the real hand or weapon through body capsules (per-zone damage), springs on bones for flinching, ragdoll with local impulse. Guns: hitscan, spread, recoil, fall-off, sparks by surface, bullet holes, glass, tyres, car fire. Generic original gun designs without real names; no fire bomb.

## Story
Cast (invented): Savta Mazal (falafel kiosk), Dubi Flash (old press photographer), Rita Sirena (garage and tow truck), Inspector Gabi, Moti "Megaphone" (sound contractor for both camps), the Tender Brothers, Nati Live (live-stream troll), a viral young woman with a megaphone, drummer, flag seller, stage host. Missions: First Shift, Sound Check, No Sides Just Frames, Generator Chase, Ayalon Ambulance Escort, Kaplan Switches Sides, Water Cannon / Kiosk Rescue, Two Rallies, Heat, Helicopter Photo, Last Siren.

## Real events for the archive (neutral, with sources)
2023: 7 Jan first protest at Habima; 14 Jan about 80,000 (police) in the rain; weekly on Kaplan; 11 Mar organisers 500,000 nationwide; 26-27 Mar thousands block the Ayalon after the dismissal of Gallant was announced; 23 Jul rally for the reform on Kaplan, about 200,000 reported; ended 7 Oct with the war. 2026: election 27 Oct; 10 Dec Eisenkot sworn in; 12 Dec first right-wing Kaplan rally and a counter rally, Ayalon blocked about 5 hours, 32 arrests; 19 Dec bigger rally, about 45 arrests; 26 Dec tens of thousands, about 100 arrests, sources differ on injuries. Sources: Wikipedia (2023 Israeli judicial reform protests), Times of Israel, Al Jazeera, JNS, Jerusalem Post, Haaretz, Maariv, Davar, France 24.

## Notes on traffic lights

`link.stop` is the place of the stop line measured from the START of the lane. Until 2026-12-28 drivers and lamp posts read it as the distance from the end: cars waited at the start of the street and ran the red light at the junction. Fixed in `actors/cars.js` (`wish`) and `world/signals.js` (`kerb` looks for the pavement beside the stop line). 11 short lanes inside big junctions (ids 361, 365, 402, 875, 998, 1027, 1028, 1138, 1279, 1289, 1344) have no pavement near and therefore no lamp; drivers obey there all the same.
