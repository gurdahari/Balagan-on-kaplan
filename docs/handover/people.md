# people: where the work stands (30 Dec 2026, before the pause at 16:00 UTC)

**Done:** hair, brows and beard are one thing in the pictures (mask in the alpha of the head, part 7) and take one colour, also in the far crowd; 22 more heads, folds of age, bald, beard, belly, bent back (`game/js/actors/looks.js`, `docs/handover/characters.md`). Seen: rally 2023 by night from 2, 10 and 35 m, a row of 18 men and 18 women by day.
**Open:** 10 of 33 figures have the new pictures; the others keep their own hair and head until they are built. The queue runs in the session scratchpad: `agents/people/work.sh` takes names from `todo.txt`, finished ones stand in `done.txt`, `cpav.sh` copies them into the game and writes `chars.json`. After the last one run `hb.sh` once (heads take their painted eyes from the figures).
**Not checked yet:** evening 2026 after the merge of main, a street at 11:00, people walking, download size.
**Next step:** finish the figures, one report; then `agents/people/MOTIONS.md` (ways of walking first: `game/data/gaits.js`, then climbing and crawling, blows, two people, small life), push after each group.
