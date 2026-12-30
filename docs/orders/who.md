# Who is at work (30 Dec, 13:02; at most ten at the same time)
**At work:** speed, protest, minds, rooms, missions, today, people, city, indoor, voices (and `main`).
**Asleep, woken in this order when a place is free:** pulse (new: scan of the whole city, workshops, classes, groups), life (everyday scenes), town, ride, things, combat, look (walls in the shade, ground, window frames), scenes (balconies, next sixty), talk1, damage, talk2, sea, sound, dialogue. Do not write to them, a message would wake them.

# Who is who (address for SendMessage = agent id)
| name | area | agent id |
|---|---|---|
| protest | protest evening, crowd, police at the rally | - |
| combat | fighting, weapons, health, police heat, people.js, player | - |
| people | avatars, motions, bodies.js, anim.js | - |
| things | objects, weapons, event kit, later trucks | - |
| city | map build, landmarks, graph.js, nightlights lights line | - |
| speed | draw calls, triangles, buildings.js, facades.js, props.js, quality presets | - |
| look | trees, light, ground, post-processing, shared.js | - |
| sound | everything heard, sound.js, radio | - |
| dialogue | texts in game/data/dialogue | - |
| missions | missions, phone, large map, saving | - |
| main | coordinator: merges, tests the whole, publishes | main |
| voices | recorded Hebrew voices, chants of the crowd | - |
| life | map of Tel Aviv life, engine for all actions (E, wheel), street scenes; game/js/life | - |
| ride | motorbikes, bicycles, scooters, locks, thieves | - |
| indoor | eating out, hero's home, television | - |
| damage | walls, glass, street furniture break; breakables.js | - |
| talk1 | 200 street conversations: home, money, work, transport, body, animals | - |
| talk2 | 200 street conversations: love, family, nights, food, culture, religion, politics | - |
| scenes | director for random scenes + sixty dramatic scenes; game/js/life/director.js, game/data/scenes | - |
| minds | traits, mood, memory of every person; chains of events; later talking | - |
| rooms | every shop front can be entered: openings in the wall, rooms by kind, stairs, roofs, shelters, stations; game/js/world/rooms, game/data/rooms.js | - |
| sea | sea strip Hilton - Charles Clore: water, beaches, promenade, landmarks, people of the beach | - |
| town | full streets by hour and weekday, traffic, cars.js, buses | - |
| today | which shops, restaurants, offices and institutions are really there in December 2026; places_fix.json, tenants.js | - |
| pulse | the whole of Tel Aviv scanned field by field: workshops, classes, events, groups, posts; docs/PULSE.md, game/data/pulse.js, game/js/life/pulse.js | (new) |

## 30 Dec 13:36 UTC: usage limit about to end, renews 16:00 UTC (18:00 in Israel)
All ten at work were told to commit, push and write docs/handover/<name>.md. After 16:00 UTC: wake the same ten
(speed, protest, rooms, missions, today, people, city, indoor, minds, voices) with SendMessage, then the queue:
1. pulse (new) 2. combat 3. talk1, talk2 4. town 5. life, ride, things, look, scenes, damage, sea, sound, dialogue.
