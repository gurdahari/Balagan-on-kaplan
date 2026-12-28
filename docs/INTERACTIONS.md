# Everything can be done to everything
One rule engine instead of scripted cases. Three parts, all data in `game/data/`:

1. **Things** - every person, animal, vehicle, prop, door, shop item, sign, tree and puddle has *tags* (`person cat dog bird vehicle glass metal wood paper
   cloth food drink hot wet electric loud plant door seat climb carry owned:<who> fragile painted lit money phone camera uniform authority sleeping ...`)
   and *state* (health, owner, open/closed, mood, dirt, paint, fire, power).
2. **Verbs** - look, talk, compliment, provoke, ask, help, give, feed, pet, hug, high-five, pay, haggle, buy, take, steal, pick up, carry, throw, push, trip,
   punch, kick, grab, spray, paint, sticker, photograph, film, record, call, wave, honk, sit, lie down, climb, enter, ride, drive, tow, lock, unlock, break,
   repair, clean, open, switch on/off, play (instrument), dance, chant, shout, whistle, aim, shoot, warn, chase, block, hide, wait.
   A verb finds its handler by tags, most specific first: `pet+cat`, `pet+animal`, `pet+person`, `pet+*`. There is always a `*` handler, so no combination
   does "nothing" (petting a parking meter gets a look from a passer-by and one line from the hero).
3. **Stimuli** - every result emits what others can see, hear or smell (`loud`, `violence`, `kindness`, `theft`, `weird`, `music`, `food`, `gun`, `fire`,
   `camera`) with place, strength and who did it to whom. Everyone near perceives it, their brain (rules offline, the language model when available)
   picks an action from the same verb list, and that can set off the next one. Witnesses remember; neighbourhoods have a mood; police heat follows reports.

**Consequences, not walls.** Lives can be lost, and then they are gone: the person's place stays empty, flowers and candles appear, friends remember, police
come in force. A weapon drawn in a crowd means panic and the special patrol unit within seconds. Limits that stay: no children in the world, no real people,
no reward for hurting anyone for who they are or what they think, rough sleepers and animals are never targets of missions.
