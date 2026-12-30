# Handover: minds (30 Dec 2026, 22:35 UTC)
Document of the area: `docs/MINDS.md`. Rule behind it: `docs/SENSE.md`, last orders: `docs/orders/minds.md` and the section "New from the owner, 30 Dec 21:40" of RULES.md.

**Done:** companies (`js/life/company.js`), conversations with conclusions (`converse.js`, 73 threads), visits, lost things, overhearing, people met again, what they have just seen (`SAW`, nine threads `th_saw_*`), the presence gate (`present.js`), companies stay together, the quiet street: who is heard, who follows hears it to the end, one unasked word in 2 to 3.5 minutes, looks and nods.

**Tools** (all work with `nogl.mjs` too, no browser needed): `tools/test/sense.mjs PORT 150 [street]` counts who breaks the eight sentences and how much is said within nine metres of the player; `tools/dialogue/threads.mjs`, `play.mjs`, `need.mjs` for the texts. My own helpers lie in `$S/agents/minds/`: `fol.js` (the player follows a pair: when he hears them, share of words, holes), `gaps.js` (how far apart they get), `sawt.js`, `two.js`; `run.py file.js seconds '{"arg":1}'` runs them on port 8817.

**Numbers of the quiet street** (30 Dec, `nogl.mjs`, three streets of 150 s each, the player strolls and does nothing). "Words" = share of the time with words within nine metres of him.

| | words: אבן גבירול / קרליבך / רוטשילד | two at once | to him unasked | hero by himself |
|---|---|---|---|---|
| first try | 8 / 29 / 12 % | 7 | 0 | 0 |
| one voice at a time near him, `TELL.company` .34 | 12 / 12 / 4 % | 0 | 0 | 0 |
| as it is now, `TELL.company` .45 | 0 / 11 / 15 % | 1 | 1 | 0 |

The last two rows together: 9 % on average, below the 15 to 30 % that were asked for; single runs of 150 s differ a lot. What to turn: `TELL` and `calm()` in `js/audio/talk.js`, `calm(6, 20)` in `choose()` of `converse.js`.
**The player follows a pair** (`fol.js`, two pairs x 100 s, final state): heard after 3 and 8 s, words 71 and 59 % of the time, the longest silences 17 s (they went to look into a shop) and 12 s (they had seen an accident).
**Staying together** (`gaps.js`, ten pairs x 100 s, before the last change in `crash.js`): nine at most 1.5 m apart, one 8.3 m for 41 s, because one of them kept watch at an accident. `near_` (bring back who is on another stretch) never had to act in 30 pairs, so whether it cures the 12.2 m that were seen in the browser is not proven.

**For the recordings:** no long thread has a recorded line. Of the 163 short talks 60 are recorded, and only ten of these fit people who are out together (the others belong to drivers, sellers, strangers, the rally), so nearly everything companies say is text to be read. All 73 threads together are 88,000 characters; the twelve I would record first (16,300): th_umbrella th_car th_shaul th_manual th_contact (friends), th_july th_kosher th_yes (couples), th_profile th_aunt (dates), th_cat (neighbours), th_closet (brother and sister).

**Not tested:** everything of this evening in a real browser, also how the looks and nods (`signs`), the hands without words (`SILENT`) and the silent bubbles look; the pause between two subjects of a followed pair beyond 100 s; ten pairs after the change in `crash.js`; hello.mjs after the gate for unasked words; what shops, waiters, rooms and the rally say to the player without `must` (they pass by `duty`, `home`, `scene`, `mission`; anybody without one of these is now silent unless it is his turn).

**Next:**
1. Bring the words in an ordinary street to 15 to 30 % (longer runs, several streets), then `hello.mjs`.
1. A look with the browser: a couple followed from the first word to the deed, the pause, the next subject.
2. `sense.mjs` ten minutes for each of the three streets, numbers near zero, table into `docs/MINDS.md`.
3. Second threads for what they have just seen (one more for injuries), gossip, videos and news that come back later.
