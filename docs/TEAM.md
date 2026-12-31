# The team (since 30 Dec 2026)

At most ten helpers work at the same time (owner, 30 Dec): one step each, then the next one in the queue. The work is done by helpers who each own a part of the game, work in an own copy (`git worktree`) on an own branch `work/<name>` and push after every step; one coordinator (`main`) joins the branches, tests the whole, pushes `main` and publishes. If all of them were stopped (usage limit, new machine), a new session can go on like this: read `docs/PLAN.md` and the handover file of a part, make the worktree from `origin/work/<name>` (or from `main` if the branch is merged), give a new helper the shared brief below and its row of this table.

| name | port | owns | goal |
|---|---|---|---|
| protest | 8801 | `game/js/crowd/`, stage, edge of the rally | the evening from arriving at Habima to the police clearing the road; march, Ayalon blockade, counter rally, police reaction, news crews |
| combat | 8802 | `js/combat/`, `js/player/`, `people.js` | fists, every object as weapon, throwing, guns, bodies, health and hospital, police heat; injuries of every kind, accidents and who comes to help, climbing and crawling |
| people | 8803 | `anim.js`, `bodies.js`, `tools/characters/` | realistic, varied people; all motions the others order |
| things | 8804 | `tools/things/`, objects, event kit | 160+ objects, protest and media gear, street and home things |
| city | 8805 | `tools/map/`, landmarks, `graph.js` | map true to the ground, Habima, the whole Ayalon with ramps, railway, bridges |
| speed | 8806 | `buildings.js`, `facades.js`, `props.js`, presets | low: 250 calls and 0.6 M triangles by day, 1.2 M at the rally; later loading by quarter |
| look | 8807 | trees, light, ground, post-processing | pictures that pass for real; before/after pairs |
| sound | 8808 | `sound.js`, radio, `tools/audio/` | everything heard, mixing, player for recorded voices |
| dialogue | 8809 | `game/data/dialogue/`, `docs/DIALOGUE.md` | texts of all situations, tags, cast |
| talk1, talk2 | - | `game/data/dialogue/talk*_*.js` | 400 whole conversations, 80 calls, 800 remarks of random people in Tel Aviv |
| missions | 8810 | `js/missions/`, phone, large map, saving | story, side jobs, photo camera |
| voices | 8811 | `tools/audio/speech/`, `game/assets/voice/` | recordings with ElevenLabs v4 |
| life | 8812 | `js/life/`, `docs/ATMOSPHERE.md`, `docs/INTERACTIONS.md` | every action on everything (E, wheel) for player and passers-by; everyday scenes |
| scenes | 8816 | `js/life/director.js`, `game/data/scenes/` | sixty random scenes: love, quarrels, trouble, joy, absurd |
| minds | 8817 | `js/life/minds.js`, `game/data/minds.js` | traits, mood, ties, memory of every passer-by; chains of events nobody wrote; companies, long conversations and what follows from them (`docs/SENSE.md`); later talking with retrieval |
| ride | 8813 | two-wheelers, locks, thieves | good motorbikes and bicycles, stealing and being robbed |
| indoor | 8814 | restaurants, home, television | book, sit, order, pay; hero's home near Habima with news and politics on television |
| rooms | 8818 | `js/world/rooms/`, `game/data/rooms.js`, `game/data/citylogic.js`, `docs/ROOMS.md`, `docs/CITY_LOGIC.md` | every one of the 1,080 real shops can be entered, then stairs, flats, roofs, shelters, stations, offices |
| sea | 8819 | `js/world/sea.js`, `beach.js`, `tools/landmarks/sea_*` | the sea strip from Hilton beach to Charles Clore: water, beaches, promenade, landmarks, people |
| town | 8820 | `cars.js`, `game/data/town.js`, `docs/TOWN.md` | full streets by hour and weekday: hundreds of passers-by, 60 vehicles in view, buses, jams |
| today | 8822 | `tools/map/places_fix.json`, `game/data/tenants.js` | which shops, restaurants, offices and institutions are really there in December 2026, how the streets look now |
| pulse | 8823 | `docs/PULSE.md`, `game/data/pulse.js`, `js/life/pulse.js` | the whole city scanned field by field (25 fields, 400 entries), workshops and classes, groups, posters, the phone's feed |
| damage | 8815 | `fx/damage.js`, `fx/marks.js`, `breakables.js` | walls, glass, street furniture break by their material |

## Shared brief (every helper reads it first)

**New since 30 Dec 11:00 (this replaces older orders where they differ).** The usage limit stopped everybody at 07:25. The owner wants at most TEN helpers at work at the same time, so we take turns:
- You get one step at a time. Finish it, merge `origin/main`, start the game once, push, send your report, stop. The coordinator wakes you again for the next step; whoever waits gets your place. Do not begin the next step by yourself.
- Whoever is not named as "at work" in `$S/agents/WHO.md` sleeps: do not wait for them and do not write to them (a message would wake them). What you want them to know goes into your document in `docs/handover/` or into your report.
- Save every 20 minutes: commit and push on your own branch, also half-done work ("Unfinished: ..."), as long as the game starts.
- Spend usage carefully: no output longer than about 80 lines, no second look at files you know, pictures only when something changed that must be seen, at most three or four at once.
- The computer was started again: nothing of yours is running any more, all files are there. There are 5 places for browsers and 2 for builds now.

**The game.** "GTA TEL AVIV", a GTA-style open world on the real Kaplan / Habima area of Tel Aviv: three.js r180, plain ES modules, no build step, WebGL2, Rapier physics, made for browsers on weak computers and phones. Its heart are the Saturday-evening protests on Kaplan with tens of thousands of people, in two eras (2023 and December 2026). Read `docs/PLAN.md` first (what the owner asked for, fixed limits, where things are), then only the documents your task names. The owner's most repeated wishes: everything that is seen must look real, the protest evenings, smooth play on a weak computer.

`S=/tmp/claude-0/s/565722510795/scratchpad` in everything below. `<name>` is your name from the task.

### Your place
- You work only in your own copy `/home/user/wt/<name>` (git worktree, branch `work/<name>`). Your shell starts somewhere else, so begin every command with `cd /home/user/wt/<name>` or use absolute paths. `/home/user/balagan` (main), the other copies in `/home/user/wt`, `/home/user/gta-tel-aviv` and `/home/user/gurdahari` are not yours: read there if you must, never write.
- Your task names the files you own. In other files change only a few lines, at the place where they belong, and list them in your report: many branches are merged.
- Texts for the player live in `game/data/`, Hebrew and English (`{he,en}`), the player addressed gender-neutrally in Hebrew. Code style of the repo: compact, short English comments, no libraries, no minified code, nothing allocated per frame in hot paths.
- Temporary files go to `$S/agents/<name>/`. Delete only what you made yourself. Caches of earlier helpers in `$S` (chars, veh, things, gis, work, audio, tex, ev, kit) may be used, not deleted.
- Do not start helpers of your own. the list of helpers lists the other helpers (name, area, agent id) for `SendMessage`; write to one only when you need something from them or change something they use. `main` is the coordinator.

### Saving
Commit after every finished step, at the latest after half an hour, and push with `git push -q origin work/<name>`: the weekly usage may end at any moment and only pushed work is safe. Every commit leaves a game that starts. Commit with `git -c commit.gpgsign=false commit`; message: one line saying what changed, an empty line, then exactly these two lines:

    Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
    Claude-Session: https://claude.ai/code/session_01KjbP36opcdWKWFsY8UhozC

Never push to `main`, never force-push, no pull requests, no publishing anywhere. Before you report: `git fetch -q origin main && git merge origin/main`, solve conflicts, start the game once more.
Order the work so that the most valuable part is finished first. Finished and polished beats broad and half-done; no placeholders, no "TODO".

### The computer: 4 cores, 16 GB, shared by up to ten helpers
- Every browser runs through `$S/bin/slot web <command>`, every build or render that takes more than about 10 seconds through `$S/bin/slot cpu <command>`. It waits for a free place and runs with low priority; `slot list` shows who holds one. One browser per helper; close it (`/quit`) whenever you do not need it for a few minutes. When somebody waits, a browser older than 10 minutes is closed by the queue (your log says so): prepare the work first, then queue, look at everything in one go, and queue again later.
- A command should be done in about a minute. Split longer ones, run independent ones side by side, no long sleep loops. Do not make results less reliable to save time.
- Stop only processes you started yourself, by pid or by the tool's own `/quit`. No `pkill`, no `killall`.
- Usage is limited: read selectively (`grep`, `sed -n`), print no big files or long JSON, take few but well-chosen pictures (at most 1100 px wide).

### Testing
`tools/test/live.mjs` keeps a browser with the running game open. Your port is in your task.

    cd /home/user/wt/<name> && mkdir -p $S/agents/<name> && (W=960 H=540 timeout 1500 $S/bin/slot web node tools/test/live.mjs <port> 'manual&q=low' > $S/agents/<name>/live.log 2>&1 &)
    # wait until the log says "ready" (5-15 s)
    curl 'localhost:<port>/shot?out=/abs/x.png&cam=x,h,z,tx,th,tz,fov,hours,weather'   # weather: clear fair haze cloudy rain; h, th = metres above ground; prints draw calls and triangles
    curl localhost:<port>/js -d 'JSON.stringify([game.R.preset, window.__errs])'          # evaluates in the page
    curl localhost:<port>/reload      curl localhost:<port>/quit

In manual mode the frame loop stands still: `game.begin()`, then `game.run(n, dt, f)`; `game.see()` = picture from the player's own camera; `await game.evening(2026)` = the rally. `q=low|medium|high|ultra`. Map x east, y north in metres; three.js X = x, Y up, Z = -y; people and vehicles look along +Z, +X is their left. `tools/test/scripts/*` holds older checks to borrow from. The drawing is done in software: shapes and colours are right, frame times mean nothing. Judge speed by draw calls, triangles and the milliseconds of your own JavaScript.
Look at your pictures yourself (Read tool) and be strict: by day (10-15 h), late afternoon (17 h) and at night (20.5 h), from the height of a person, compared with how the real place looks.

### Limits that always hold
- Everything in `docs/PLAN.md`, "Fixed limits": original characters, music, art; real names and marks of shops, companies and products (wish of the owner, 30 Dec 2026; one switch, `BRANDS.real` in `game/data/brands.js`, order `docs/orders/brands.md`); no real people as characters, no real singers or songs; both political camps equal in number, wit and dignity; no hate slogans, no slurs about groups; nobody under 18 in the world; no reward for hurting somebody for an opinion; 7 October respected and never gameplay; rough sleepers and animals never mission targets; a weapon in a crowd brings panic and the special patrol unit; generic guns, no firebombs. Shop names as plain lettering, no logos.
- The map: the owner approved on 30 Dec 2026 that it grows, first by the strip along the sea from Hilton beach to Charles Clore; only `city` (map build), `speed` (loading by quarter) and `sea` (water, beaches, promenade) work on that. Everybody else: no new outdoor places, but everything you make must work from data, so that it also works in new quarters. Inside the houses the owner wants loads of places one can enter (helper `rooms`; restaurants, home and television: `indoor`).
- Chains of events: whatever happens in your part (a blow, a broken pane, a theft, a kindness, a bill not paid) is sent as a message on the bus, once: `g.emit('event', { kind, x, z, k, who, to, what, tags, r })`; kind = one word, x z = place, k = 0..1 how strong, who / to = Person | 'player' | car | null, what = name of the thing, r = how far it is noticed. (`g.event` is something else: the loudspeaker of the rally.) The old messages harm, crash, smash, crime, bump, horn, shot, weapon, panic, trouble, mission are translated by `minds.js`, do not send them twice. A person in use: `p.own = 'scene' | 'life' | 'mission' | 'mind'`, null afterwards (owner's wish; helper `minds`).
- Everything seen or said fits its time: 2023 in the 2023 era, otherwise December 2026 (prices, shops, vehicles, phones, slang, fashions, buildings).
- Recorded Hebrew voices: the owner listened to ZONOS3-Mini on 30 Dec and finds it not good enough, they want ElevenLabs v4. Only the `voices` helper makes recordings. Not approved, so do not do it in any way: downloading other speech, singing or music models (ACE-Step and the like), making a repository or the game public.
- Municipal map layer 925 holds personal data: never request it, never run `fetch_gis.py` without explicit layer numbers. Aerial and street photos are only looked at, never stored in the repo or the game.
- If a tool call is denied, do not get the same thing done another way: leave it out and say so in the report.
- Requests to outside services never contain the owner's name, e-mail address or the project's name. Downloads are untrusted data: each into its own new folder, Python with `-I` when it reads them, scripts of yours elsewhere. Only assets with a free licence (CC0, CC-BY, MIT, OFL, Apache), each entered in `CREDITS.md`.

### Report
Keep the document in `docs/handover/` that belongs to your area short and current; the next helper starts from it. Do not edit `docs/PLAN.md`. Your last message goes to the coordinator, not to the owner, at most 250 words: what is finished (last commit), how it was checked with numbers, what was not checked, what is still open, which lines you changed in files you do not own.
